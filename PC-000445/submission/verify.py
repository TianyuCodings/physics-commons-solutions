#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000445 (PC-445):
Microscopic order parameter of URu2Si2 at 17.5 K (Revision 2).

Dependencies: Python 3 standard library, numpy, scipy only (no network).

Verifies all theorems, algebraic identities, full nonlinear Monte Carlo forward
uncertainty propagations across ALL THREE A1g elastic moduli ((c11+c12)/2, c13,
c33), condition numbers, joint 2D consistency tests, channel-selective shear
bounds (with explicit sample/RRR qualification and residual distortion ceilings
for Ghosh et al. S1/S2 and Wang et al.), Clausius-Clapeyron bounds, spinorial
vs composite-vector hastatic elastic theorems (including comparison with
Kornjaca & Flint arXiv:2012.08511 Sec. D), and exhaustive 40-irrep magnetic
space-group verification of Kambe et al. (JPSJ 96, 014702) and stress-free
discriminants.
"""

import math
import numpy as np
from scipy.linalg import expm
from scipy.optimize import minimize
from scipy.stats import chi2


# =============================================================================
# 0. PUBLISHED EXPERIMENTAL CONSTANTS (all directly verified from opened sources)
# =============================================================================
# Lattice parameters and density:
#   a = 4.123 A, c = 9.58 A at 3 K (Choi et al., PRB 98, 241113(R) (2018), arXiv:1901.02494; RRR = 100-500)
#     (Choi Fig. S2 shows [a(17.5 K) - a(3 K)]/a ~ +4e-5, negligible for V_m at T_HO.)
#   a(300 K) = 4.1327(3) A, c(300 K) = 9.5839(6) A (Matsuda et al., JPSJ 80, 114710 (2011), cited in Wang et al. 2020)
#   a_O = 5.8290 A, b_O = 5.8281 A at 9.5 K (Tonegawa et al., Nat. Commun. 5, 4188 (2014), arXiv:1406.5040; RRR ~ 670)
#   a_Tabata ~ 4.125 A at low T (Tabata et al. 2014, as plotted in Choi et al. 2018 Fig. 4)
#   rho = 10.01 g/cm^3 (Yanagisawa et al., PRB 97, 155137 (2018), arXiv:1804.01244; low-T M/V_m = 10.12 g/cm^3)
A_LAT = 4.123e-10       # m (Choi et al. 2018, 3 K ambient; consistent low-T V_m)
C_LAT = 9.58e-10        # m (Choi et al. 2018, 3 K ambient)
A_MATSUDA_300K = 4.1327e-10  # m (Matsuda et al. 2011 room-T 300 K, quoted by Wang et al. 2020)
A_CHOI_3K = 4.123e-10   # m (Choi et al. 2018, 3 K ambient)
A_TABATA_LOWT = 4.125e-10  # m (Tabata et al. 2014, low-T ambient per Choi Fig. 4)
A_O_TON = 5.8290e-10    # m (Tonegawa et al. 2014, Fig. 2b, 9.5 K)
B_O_TON = 5.8281e-10    # m (Tonegawa et al. 2014, Fig. 2b, 9.5 K)
N_A = 6.02214076e23     # mol^-1
V_M = (A_LAT**2 * C_LAT / 2.0) * N_A  # m^3/mol (Z = 2 formula units per conv. cell, low-T)
RHO = 10010.0           # kg/m^3 (Yanagisawa et al. 2018)

# Elastic moduli at ~20 K (Ghosh et al., Sci. Adv. 6, eaaz4074 (2020), arXiv:1903.00552, Fig. 2 caption)
# Sample S1: 3.0 x 2.8 x 2.6 mm^3, T_HO = 17.25 K (SI) / 17.26 K (Fig. 4a), bulk RRR ~ 10-20.
# Sample S2: electrorefined, irregular shape, T_HO = 17.52 K (R(T)), bulk RRR ~ 13 (10-20), ab-flakes RRR = 100-500.
T_HO_S1 = 17.25         # K (Ghosh et al. 2020, Sample S1)
C_A1 = 218.0e9          # (c11 + c12)/2 [Pa]
C_33 = 307.4e9          # c33 [Pa]
C_13 = 112.8e9          # c13 = c23 [Pa]
C_B1 = 65.2e9           # (c11 - c12)/2 [Pa]
C_66 = 140.6e9          # c66 (B2g) [Pa]
C_44 = 101.8e9          # c44 (Eg) [Pa]
C_11 = C_A1 + C_B1      # 283.2 GPa
C_12 = C_A1 - C_B1      # 152.8 GPa

# RUS relative jumps at T_HO in Sample S1 (Ghosh et al., 2020, Fig. 2d; softening dC = C(T_HO^-) - C(T_HO^+) < 0)
# Pixel-calibrated from arXiv:1903.00552 fig2_v5.png (panel d plots -dC/C in units of 1e-5):
DC_A1_OBS, DC_A1_ERR = -4.99e-5, 0.21e-5
DC_13_OBS, DC_13_ERR = -1.05e-5, 0.21e-5
DC_33_OBS, DC_33_ERR = +0.08e-5, 0.20e-5
DC_B1_OBS, DC_B1_ERR = +0.17e-5, 0.20e-5
DC_44_OBS, DC_44_ERR = +0.02e-5, 0.20e-5
DC_66_OBS, DC_66_ERR = -0.16e-5, 0.20e-5

# Specific heat & thermal expansion (Wang et al., PRL 124, 257601 (2020), arXiv:2005.01189; typical RRR ~ 100)
# Vector-extracted directly from Fig1_Cp.pdf, Fig2_Alpha.pdf, Fig3.pdf:
T_HO = 17.49            # K (text; vertical dotted line in Fig. 1 inset at 17.483 K)
DT_WIDTH = 0.015        # K (text: transition width)
# Fig. 1 inset dotted lines (verified against both inset ticks and main panel):
#   horizontal baseline = 0.2747 (data mean [17.7, 18.0] K = 0.2726 +/- 0.0002),
#   sloped mean-field line evaluates to 0.6189 at T_MF = 17.483 K and 0.6202 at 17.49 K
#   -> dC_MF/T = 0.3442-0.3476, adopted as 0.346 +/- 0.006 J/(mol K^2).
C_PLUS_T, C_PLUS_T_ERR = 0.274, 0.002       # J/(mol K^2)
DC_MF_T, DC_MF_T_ERR = 0.346, 0.006         # J/(mol K^2)
DC_PEAK_T = 0.408                           # J/(mol K^2) (sharp fluctuation peak 0.6809 - 0.2726)
DS_FLUC_EXACT_MOL = 0.00639                 # J/(mol K) (exact piecewise positive excess above Wang dotted MF line at 17.483 K)
DS_FLUC_CONS_MOL = 0.00800                  # J/(mol K) (conservative upper bound, +25% above exact positive excess)

# Fig. 2a linear-extrapolated normal-state baselines [17.8, 22.0] K -> T_HO = 17.49 K:
#   alpha_100+(17.49) = +5.032 +/- 0.029e-6 (slope +0.077e-6/K)
#   alpha_110+(17.49) = +5.169 +/- 0.032e-6 (slope +0.065e-6/K)
#   alpha_001+(17.49) = -1.737 +/- 0.018e-6 (slope +0.101e-6/K)
ALPHA_A_PLUS, ALPHA_A_PLUS_ERR = +5.10e-6, 0.08e-6   # K^-1 (includes [100]-[110] half-diff 0.069e-6)
ALPHA_C_PLUS, ALPHA_C_PLUS_ERR = -1.74e-6, 0.04e-6   # K^-1 (fit se 0.018 + window sys 0.03)
# Thermal-expansion jumps (peak vs lin/quad extrapolations to 17.49 K):
#   alpha_100: peak +5.066, lin +4.871, quad +5.273
#   alpha_110: peak +5.181, lin +5.035, quad +5.517
#   alpha_001: peak -1.466, lin -1.445, quad -1.519
DALPHA_A, DALPHA_A_STAT, DALPHA_A_TOT = +5.12e-6, 0.10e-6, 0.22e-6  # K^-1
DALPHA_C, DALPHA_C_STAT, DALPHA_C_TOT = -1.47e-6, 0.06e-6, 0.10e-6  # K^-1

# Unextrapolated [17.7, 19.0] K mean baseline kept for explicit baseline-sensitivity comparison:
UNEXTRAP_C_PLUS_T, UNEXTRAP_DC_MF_T = 0.273, 0.347
UNEXTRAP_ALPHA_A_PLUS, UNEXTRAP_ALPHA_C_PLUS = +5.16e-6, -1.65e-6
UNEXTRAP_DALPHA_A, UNEXTRAP_DALPHA_C = +5.06e-6, -1.55e-6

# Three-point bending Young's modulus dip (Wang Fig. 3 left inset)
DY100_OBS = -0.82e-3

# Thermal conductivity near 17.5 K (Behnia et al., PRL 94, 156405 (2005), arXiv:cond-mat/0412619, Fig. 1)
KAPPA_17P5 = 7.3  # W/(m K)

# Competing nematic claims:
#   Riggs et al., Nat. Commun. 6, 6425 (2015), arXiv:1405.7403:
#     Sample 3 ([1-10], RRR = 170, T_HO = 17.15 K): +/- 100 mK for +/- 1e-3 strain -> 100 K
#   Tonegawa et al., Nat. Commun. 5, 4188 (2014), arXiv:1406.5040:
#     ultraclean crystal (RRR ~ 670, ~70x50x30 um^3, T_HO = 17.5 K): delta = 6.2e-5 at 10 K
#     (no significant change observed in their RRR ~ 10 crystal)
RIGGS_DT_DEPS = 100.0   # K
TONEGAWA_DELTA = 6.2e-5
WANG_STRESS_PA = 3.0e6  # Pa (3 MPa hard-spring dilatometer stress)
WANG_DT_DIFF_MAX = 0.05 # K (alpha_110 vs alpha_100 peak coincidence)


def section(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# 1. DYNAMIC & THERMOELASTIC REGIME VERIFICATION (RUS vs 3-POINT BENDING)
# =============================================================================
def verify_regimes():
    section("1. ACOUSTIC DIFFUSION & LANDAU-KHALATNIKOV REGIME VERIFICATION")
    c_p_plus = (C_PLUS_T * T_HO) / V_M
    dc_p = (DC_MF_T * T_HO) / V_M
    c_p_minus = c_p_plus + dc_p

    D_th_plus = KAPPA_17P5 / c_p_plus
    D_th_minus = KAPPA_17P5 / c_p_minus

    # 1 MHz RUS (Ghosh 2020: 0.5 - 1.6 MHz, sample S1: 3.0 x 2.8 x 2.6 mm^3)
    f_rus = 1.0e6
    omega_rus = 2.0 * math.pi * f_rus
    v_L = math.sqrt(C_11 / RHO)
    v_S = math.sqrt(C_B1 / RHO)
    lam_half_L = v_L / (2.0 * f_rus)
    ell_th_plus = math.sqrt(2.0 * D_th_plus / omega_rus)
    ell_th_minus = math.sqrt(2.0 * D_th_minus / omega_rus)
    dimless_L = D_th_plus * omega_rus / (v_L**2)
    dimless_S = D_th_plus * (2.0 * math.pi * 1.6e6) / (v_S**2)

    # Thermoelastic attenuation above T_HO for [100] longitudinal wave (v_L = sqrt(c11/rho)):
    #   c11^S - c11^T = cA1^S - cA1^T (since cB1^S = cB1^T), so (c11^S - c11^T)/c11^S = (cA1/c11)*(cA1^S - cA1^T)/cA1^S.
    C_A1_mat = np.array([[C_A1, C_13], [C_13, C_33]])
    a_plus = np.array([2.0 * ALPHA_A_PLUS, ALPHA_C_PLUS])
    S_S_plus = np.linalg.inv(C_A1_mat)
    S_T_plus = S_S_plus + (T_HO / c_p_plus) * np.outer(a_plus, a_plus)
    C_T_plus = np.linalg.inv(S_T_plus)
    frac_ST_A1 = (C_A1 - C_T_plus[0, 0]) / C_A1
    frac_ST_11 = (C_A1 - C_T_plus[0, 0]) / C_11
    Q_inv_thermoelastic = frac_ST_11 * dimless_L

    # Wang 2020 3-point bending (h = 75 um thick bar, Zener thermoelastic relaxation time)
    h_bar = 75.0e-6
    tau_zener_plus = h_bar**2 / (math.pi**2 * D_th_plus)
    tau_zener_minus = h_bar**2 / (math.pi**2 * D_th_minus)

    # Landau-Khalatnikov freeze-out test (using Wang-only isothermal dC_A1^T/c_A1, no circularity):
    da_vec = np.array([2.0 * DALPHA_A, DALPHA_C])
    dS_T = (T_HO / dc_p) * np.outer(da_vec, da_vec)
    dC_T = np.linalg.inv(S_T_plus + dS_T) - C_T_plus
    dC_A1_T_wang = abs(dC_T[0, 0] / C_T_plus[0, 0])
    dC_A1_obs_mag = abs(DC_A1_OBS)
    omega_tau_req = math.sqrt(dC_A1_T_wang / dC_A1_obs_mag - 1.0)
    Q_inv_LK_at_THO = dC_A1_obs_mag * omega_tau_req
    Q_inv_LK_peak = 0.5 * dC_A1_T_wang
    Q_inv_obs_S2d = 5.0e-7  # Ghosh SI Fig. S2d (0.04-0.06 x 1e-5)

    # TDGL amplitude relaxation estimate below T_HO at Delta T = 0.05 K:
    #   tau_>(T) = tau_0 / |1 - T/T_c|, tau_<(T) = tau_0 / [2*(1 - T/T_c)] (since F''(eta_0) = 2 a0 (T_c - T)).
    hbar = 1.054571817e-34
    k_B = 1.380649e-23
    tau_0_TDGL = (math.pi * hbar) / (8.0 * k_B * T_HO)
    tau_OP_50mK = tau_0_TDGL / (2.0 * (0.05 / T_HO))
    omega_tau_TDGL_1p5MHz = (2.0 * math.pi * 1.5e6) * tau_OP_50mK

    print(f"Molar volume V_m (3K lattice) = {V_M*1e6:.4f} cm^3/mol")
    print(f"Volumetric heat capacities    : c_p+ = {c_p_plus:.1f}, dc_p = {dc_p:.1f}, c_p- = {c_p_minus:.1f} J/(m^3 K)")
    print(f"Thermal diffusivity           : D_th+ = {D_th_plus:.3e} m^2/s, D_th- = {D_th_minus:.3e} m^2/s")
    print(f"Sound velocities              : v_L = {v_L:.1f} m/s, v_S(B1g) = {v_S:.1f} m/s")
    print(f"1 MHz RUS thermal length      : ell_th+ = {ell_th_plus*1e6:.2f} um, ell_th- = {ell_th_minus*1e6:.2f} um (vs lambda/2 = {lam_half_L*1e3:.2f} mm)")
    print(f"RUS adiabaticity parameter    : D_th*k^2/omega (L, 1 MHz) = {dimless_L:.3e} << 1; (S, 1.6 MHz) = {dimless_S:.3e} << 1")
    print(f"Thermoelastic attenuation     : (c^S-c^T)/c^S: A1g={frac_ST_A1:.3e}, c11={frac_ST_11:.3e} -> Q_th^-1(L) = {Q_inv_thermoelastic:.3e}")
    print(f"3-pt bending Zener time (75um): tau_Z+ = {tau_zener_plus*1e6:.2f} us, tau_Z- = {tau_zener_minus*1e6:.2f} us << tau_meas (~1-100 s)")
    print(f"LK freeze-out falsification   : against Wang isothermal |dC_A1^T/C| = {dC_A1_T_wang:.3e},")
    print(f"                                requires omega*tau = {omega_tau_req:.2f}, dQ^-1(T_HO) = {Q_inv_LK_at_THO:.2e},")
    print(f"                                peak dQ^-1(T_*) = {Q_inv_LK_peak:.2e} (exceeds Ghosh Fig. S2d ~{Q_inv_obs_S2d:.1e} by {Q_inv_LK_peak/Q_inv_obs_S2d:.0f}x)")
    print(f"TDGL OP relaxation (50 mK)    : tau_0 = {tau_0_TDGL:.2e} s, tau_<(50 mK) = {tau_OP_50mK:.2e} s -> omega*tau(1.5 MHz) = {omega_tau_TDGL_1p5MHz:.2e} << 1")

    assert dimless_L < 1e-4 and dimless_S < 1e-3
    assert tau_zener_minus < 1e-4
    assert Q_inv_LK_peak / Q_inv_obs_S2d > 2500.0
    assert omega_tau_TDGL_1p5MHz < 1e-2


# =============================================================================
# 2. ADIABATIC VS ISOTHERMAL EHRENFEST TENSOR, FULL FORWARD PROPAGATION & INVERSION
# =============================================================================
def forward_model(daa, dac, aap, acp, CpT, dCT, cA1=C_A1, c13=C_13, c33=C_33, cB1=C_B1, c66=C_66, T=T_HO):
    c_p_p = CpT * T / V_M
    dc_p = dCT * T / V_M
    c_p_m = c_p_p + dc_p
    C_S = np.array([[cA1, c13], [c13, c33]])
    S_S = np.linalg.inv(C_S)
    ap = np.array([2.0 * aap, acp])
    da = np.array([2.0 * daa, dac])

    ST_p = S_S + (T / c_p_p) * np.outer(ap, ap)
    CT_p = np.linalg.inv(ST_p)
    dS_T = (T / dc_p) * np.outer(da, da)
    CT_m = np.linalg.inv(ST_p + dS_T)
    dC_T = CT_m - CT_p

    dG = da / dc_p - ap / c_p_p
    kap = T * c_p_p * dc_p / c_p_m
    dS_S = kap * np.outer(dG, dG)
    w = C_S @ dG
    dC_S = -kap * np.outer(w, w) / (1.0 + kap * float(dG @ w))

    c11, c12 = cA1 + cB1, cA1 - cB1
    C3 = np.array([[c11, c12, c13], [c12, c11, c13], [c13, c13, c33]])
    S3_S = np.linalg.inv(C3)
    ap3 = np.array([aap, aap, acp])
    da3 = np.array([daa, daa, dac])
    S3_T = S3_S + (T / c_p_p) * np.outer(ap3, ap3)
    dS3_T = (T / dc_p) * np.outer(da3, da3)
    Y100_p = 1.0 / S3_T[0, 0]
    Y100_m = 1.0 / (S3_T[0, 0] + dS3_T[0, 0])
    dY100_rel = (Y100_m - Y100_p) / Y100_p

    # Exact Y_110 verification: S'_11 = (S11 + S12)/2 + S66/4 = 1/(4*gamma) + 1/(4*c66)
    gamma_val = cA1 - c13**2 / c33
    Y110_exact = 1.0 / (0.5 * (S3_S[0, 0] + S3_S[0, 1]) + 1.0 / (4.0 * c66))
    Y110_formula = 4.0 / (1.0 / c66 + 1.0 / gamma_val)
    assert abs(Y110_exact - Y110_formula) / Y110_exact < 1e-12

    dTdp = V_M * (2.0 * daa + dac) / dCT * 1e9  # K/GPa

    am = ap + da
    c_eps_p = c_p_p - T * float(ap @ CT_p @ ap)
    c_eps_m = c_p_m - T * float(am @ CT_m @ am)
    dc_eps = c_eps_m - c_eps_p
    # Exact strain-space Ehrenfest vector: dT_c/d_eps = -(T_c/dc_eps) * (CT_m @ am - CT_p @ ap)
    # satisfying exact tensor identity dC_T = -(dc_eps/T_c) * outer(g_eps, g_eps) to machine precision.
    g_eps_mag = T * (CT_m @ am - CT_p @ ap) / dc_eps
    assert np.allclose(dC_T, -(dc_eps / T) * np.outer(g_eps_mag, g_eps_mag), rtol=1e-11, atol=1e-6)
    dT_deps_A1 = float(g_eps_mag[0])
    dT_deps_zz = float(g_eps_mag[1])

    return {
        'dC_T_rel': (dC_T[0, 0] / CT_p[0, 0], dC_T[0, 1] / CT_p[0, 1], dC_T[1, 1] / CT_p[1, 1]),
        'dC_T_abs': (dC_T[0, 0], dC_T[0, 1], dC_T[1, 1]),
        'dC_S_rel': (dC_S[0, 0] / cA1, dC_S[0, 1] / c13, dC_S[1, 1] / c33),
        'dY100_T_rel': dY100_rel,
        'Y100_GPa': Y100_p * 1e-9,
        'Y110_GPa': Y110_exact * 1e-9,
        'dTdp': dTdp,
        'R_A1': dC_S[0, 0] / dC_T[0, 0],
        'R_13': dC_S[0, 1] / dC_T[0, 1],
        'R_33': dC_S[1, 1] / dC_T[1, 1],
        'dT_deps_A1': dT_deps_A1,
        'dT_deps_zz': dT_deps_zz,
        'c_eps_p': c_eps_p,
        'c_eps_m': c_eps_m,
        'dc_eps': dc_eps,
        'R_cond_C': c_eps_p / c_eps_m,
        'R_cond_S': c_p_p / c_p_m,
    }


def forward_model_batch(daa, dac, aap, acp, CpT, dCT, cA1, c13, c33, cB1=C_B1, T=T_HO):
    """Vectorized exact 2x2 A1g + 3x3 Y_100 forward model (verified vs scalar to <1e-12)."""
    c_p_p = CpT * T / V_M
    dc_p = dCT * T / V_M
    c_p_m = c_p_p + dc_p

    detS = cA1 * c33 - c13**2
    S00, S01, S11 = c33 / detS, -c13 / detS, cA1 / detS
    ap0, ap1 = 2.0 * aap, acp
    da0, da1 = 2.0 * daa, dac

    ST00 = S00 + (T / c_p_p) * ap0 * ap0
    ST01 = S01 + (T / c_p_p) * ap0 * ap1
    ST11 = S11 + (T / c_p_p) * ap1 * ap1
    detTp = ST00 * ST11 - ST01**2
    CTp00, CTp01, CTp11 = ST11 / detTp, -ST01 / detTp, ST00 / detTp

    STm00 = ST00 + (T / dc_p) * da0 * da0
    STm01 = ST01 + (T / dc_p) * da0 * da1
    STm11 = ST11 + (T / dc_p) * da1 * da1
    detTm = STm00 * STm11 - STm01**2
    CTm00, CTm01, CTm11 = STm11 / detTm, -STm01 / detTm, STm00 / detTm

    dCT00, dCT01, dCT11 = CTm00 - CTp00, CTm01 - CTp01, CTm11 - CTp11

    dG0 = da0 / dc_p - ap0 / c_p_p
    dG1 = da1 / dc_p - ap1 / c_p_p
    kap = T * c_p_p * dc_p / c_p_m
    w0 = cA1 * dG0 + c13 * dG1
    w1 = c13 * dG0 + c33 * dG1
    denom = 1.0 + kap * (dG0 * w0 + dG1 * w1)
    dCS00 = -kap * w0 * w0 / denom
    dCS01 = -kap * w0 * w1 / denom
    dCS11 = -kap * w1 * w1 / denom

    S11_S = 0.25 * S00 + 0.25 / cB1
    S11_Tp = S11_S + (T / c_p_p) * aap * aap
    S11_Tm = S11_Tp + (T / dc_p) * daa * daa
    dY100_rel = S11_Tp / S11_Tm - 1.0

    dTdp = V_M * (2.0 * daa + dac) / dCT * 1e9

    am0, am1 = ap0 + da0, ap1 + da1
    c_eps_p = c_p_p - T * (ap0 * (CTp00 * ap0 + CTp01 * ap1) + ap1 * (CTp01 * ap0 + CTp11 * ap1))
    c_eps_m = c_p_m - T * (am0 * (CTm00 * am0 + CTm01 * am1) + am1 * (CTm01 * am0 + CTm11 * am1))
    dc_eps = c_eps_m - c_eps_p
    dT_deps_A1 = T * ((CTm00 * am0 + CTm01 * am1) - (CTp00 * ap0 + CTp01 * ap1)) / dc_eps

    return (
        np.column_stack([dCS00 / cA1, dCS01 / c13, dCS11 / c33]),
        np.column_stack([dCT00 / CTp00, dCT01 / CTp01, dCT11 / CTp11]),
        dCS00 / dCT00,
        dY100_rel,
        dTdp,
        dT_deps_A1,
    )


def invert_rus_batch(dCA1_rel, dC13_rel, aap, acp, CpT, dCT, cA1, c13, c33, T=T_HO):
    """Vectorized exact rank-1 adiabatic inversion (physical branch r_a < r_C)."""
    c_p_p = CpT * T / V_M
    dc_p = dCT * T / V_M
    c_p_m = c_p_p + dc_p
    d11 = dCA1_rel * cA1
    d12 = dC13_rel * c13
    d22 = (d12**2) / d11

    det0 = cA1 * c33 - c13**2
    S00, S01, S11 = c33 / det0, -c13 / det0, cA1 / det0
    m00, m01, m11 = cA1 + d11, c13 + d12, c33 + d22
    det1 = m00 * m11 - m01**2
    dS00 = m11 / det1 - S00
    dS01 = -m01 / det1 - S01
    dS11 = m00 / det1 - S11

    kap = T * c_p_p * dc_p / c_p_m
    dG0 = -np.sqrt(np.maximum(dS00, 0.0) / kap)
    sgn01 = np.where(dS01 >= 0.0, 1.0, -1.0)
    dG1 = -sgn01 * np.sqrt(np.maximum(dS11, 0.0) / kap)
    da0 = dc_p * (2.0 * aap / c_p_p + dG0)
    da1 = dc_p * (acp / c_p_p + dG1)
    return 0.5 * da0, da1, d22 / c33


def invert_rus(dCA1_rel, dC13_rel, aap, acp, CpT, dCT, cA1=C_A1, c13=C_13, c33=C_33, branch=+1, T=T_HO):
    c_p_p = CpT * T / V_M
    dc_p = dCT * T / V_M
    c_p_m = c_p_p + dc_p
    C_S = np.array([[cA1, c13], [c13, c33]])
    S_S = np.linalg.inv(C_S)
    ap = np.array([2.0 * aap, acp])
    d11 = dCA1_rel * cA1
    d12 = dC13_rel * c13
    d22 = (d12**2) / d11  # rank-1 identity (already used in Ghosh et al. SI "Lack of c33 jump")
    dC_mat = np.array([[d11, d12], [d12, d22]])
    dS_obs = np.linalg.inv(C_S + dC_mat) - S_S
    evals, evecs = np.linalg.eigh(dS_obs)
    kap = T * c_p_p * dc_p / c_p_m
    v = evecs[:, 1]
    if v[0] > 0:
        v = -v
    dG = branch * math.sqrt(max(evals[1], 0.0) / kap) * v
    da = dc_p * (ap / c_p_p + dG)
    daa, dac = da[0] / 2.0, da[1]
    fwd = forward_model(daa, dac, aap, acp, CpT, dCT, cA1, c13, c33, T=T)
    return daa, dac, dG, fwd


def verify_ehrenfest_and_reconciliation():
    section("2. ADIABATIC EHRENFEST TENSOR, FULL 3-MODULUS FORWARD PROPAGATION & INVERSION")
    c_p_plus = (C_PLUS_T * T_HO) / V_M
    dc_p = (DC_MF_T * T_HO) / V_M
    c_p_minus = c_p_plus + dc_p
    C_A1_S = np.array([[C_A1, C_13], [C_13, C_33]])
    S_A1_S = np.linalg.inv(C_A1_S)
    a_plus = np.array([2.0 * ALPHA_A_PLUS, ALPHA_C_PLUS])

    # 2a. Exact algebraic identity & Sherman-Morrison rank-1 verification (<1e-13)
    for daa_test, dac_test in [(DALPHA_A, DALPHA_C), (5.374e-6, -1.531e-6)]:
        da = np.array([2.0 * daa_test, dac_test])
        dS_T = (T_HO / dc_p) * np.outer(da, da)
        dS_S_direct = (dS_T
                       - (T_HO / c_p_minus) * np.outer(a_plus + da, a_plus + da)
                       + (T_HO / c_p_plus) * np.outer(a_plus, a_plus))
        dGamma = da / dc_p - a_plus / c_p_plus
        kappa = T_HO * c_p_plus * dc_p / c_p_minus
        dS_S_closed = kappa * np.outer(dGamma, dGamma)
        assert np.allclose(dS_S_direct, dS_S_closed, rtol=1e-13, atol=1e-30)

        w = C_A1_S @ dGamma
        dC_S_SM = -kappa * np.outer(w, w) / (1.0 + kappa * float(dGamma @ w))
        assert np.allclose((C_A1_S + dC_S_SM) @ (S_A1_S + dS_S_closed), np.eye(2), atol=1e-14)
        det_rel = abs(np.linalg.det(dC_S_SM)) / (abs(dC_S_SM[0, 0] * dC_S_SM[1, 1]) + 1e-30)
        assert det_rel < 1e-13

    print("Exact identity dS^S = (T_c c_p+ dc_p / c_p-) dGamma dGamma^T and rank-1 Sherman-Morrison verified (<1e-13).")

    # 2b. Local logarithmic sensitivities (condition numbers) explaining forward ill-conditioning
    p0 = [DALPHA_A, DALPHA_C, ALPHA_A_PLUS, ALPHA_C_PLUS, C_PLUS_T, DC_MF_T]
    pnames = ['d_alpha_a', 'd_alpha_c', 'alpha_a+', 'alpha_c+', 'C+/T', 'dC_MF/T']
    r0 = forward_model(*p0)
    print("\nLocal logarithmic sensitivities (d ln |y| / d ln |x|) at linearly-extrapolated Wang baseline:")
    print(f"  {'Parameter':12s} | {'dC_A1^S':>8s} {'dC_13^S':>8s} {'dC_33^S':>8s} | {'dC_A1^T':>8s} {'dT/deA1':>8s}")
    for k, nm in enumerate(pnames):
        dp = p0[k] * 1e-4
        pp = p0.copy(); pp[k] += dp
        pm = p0.copy(); pm[k] -= dp
        rp, rm = forward_model(*pp), forward_model(*pm)
        sA1S = ((rp['dC_S_rel'][0] - rm['dC_S_rel'][0]) / (2 * dp)) * (p0[k] / r0['dC_S_rel'][0])
        s13S = ((rp['dC_S_rel'][1] - rm['dC_S_rel'][1]) / (2 * dp)) * (p0[k] / r0['dC_S_rel'][1])
        s33S = ((rp['dC_S_rel'][2] - rm['dC_S_rel'][2]) / (2 * dp)) * (p0[k] / r0['dC_S_rel'][2])
        sA1T = ((rp['dC_T_rel'][0] - rm['dC_T_rel'][0]) / (2 * dp)) * (p0[k] / r0['dC_T_rel'][0])
        sTg  = ((rp['dT_deps_A1']  - rm['dT_deps_A1'])  / (2 * dp)) * (p0[k] / r0['dT_deps_A1'])
        print(f"  {nm:12s} | {sA1S:+8.2f} {s13S:+8.2f} {s33S:+8.2f} | {sA1T:+8.2f} {sTg:+8.2f}")

    # 2c. Full Monte Carlo forward propagation across ALL THREE A1g moduli
    rng = np.random.default_rng(20260445)
    N_mc = 30000

    configs = [
        ("A1. Extrap bg @ 17.49K (stat+sys, +2% C_ij)",
         (DALPHA_A, DALPHA_C, ALPHA_A_PLUS, ALPHA_C_PLUS, C_PLUS_T, DC_MF_T),
         (DALPHA_A_TOT, DALPHA_C_TOT, ALPHA_A_PLUS_ERR, ALPHA_C_PLUS_ERR, C_PLUS_T_ERR, DC_MF_T_ERR), True),
        ("A2. Extrap bg @ 17.49K (stat-only)",
         (DALPHA_A, DALPHA_C, ALPHA_A_PLUS, ALPHA_C_PLUS, C_PLUS_T, DC_MF_T),
         (DALPHA_A_STAT, DALPHA_C_STAT, 0.08e-6, 0.04e-6, 0.002, 0.004), False),
        ("B1. Unextrap [17.7,19]K mean bg (stat+sys)",
         (UNEXTRAP_DALPHA_A, UNEXTRAP_DALPHA_C, UNEXTRAP_ALPHA_A_PLUS, UNEXTRAP_ALPHA_C_PLUS, UNEXTRAP_C_PLUS_T, UNEXTRAP_DC_MF_T),
         (0.25e-6, 0.12e-6, 0.12e-6, 0.09e-6, 0.003, 0.010), False),
        ("B2. Unextrap [17.7,19]K mean bg (stat-only)",
         (UNEXTRAP_DALPHA_A, UNEXTRAP_DALPHA_C, UNEXTRAP_ALPHA_A_PLUS, UNEXTRAP_ALPHA_C_PLUS, UNEXTRAP_C_PLUS_T, UNEXTRAP_DC_MF_T),
         (0.10e-6, 0.07e-6, 0.10e-6, 0.07e-6, 0.002, 0.005), False),
    ]

    # Cross-check vectorized batch functions against scalar functions to <1e-12:
    b_cS, b_cT, b_RA1, b_dY, b_dTdp, b_gA1 = forward_model_batch(
        np.array([DALPHA_A]), np.array([DALPHA_C]), np.array([ALPHA_A_PLUS]), np.array([ALPHA_C_PLUS]),
        np.array([C_PLUS_T]), np.array([DC_MF_T]), np.array([C_A1]), np.array([C_13]), np.array([C_33]))
    assert np.allclose(b_cS[0], r0['dC_S_rel'], rtol=1e-12)
    assert np.allclose(b_cT[0], r0['dC_T_rel'], rtol=1e-12)
    assert abs(b_dY[0] - r0['dY100_T_rel']) < 1e-12
    assert abs(b_gA1[0] - r0['dT_deps_A1']) < 1e-10
    daa_s, dac_s, _, _ = invert_rus(DC_A1_OBS, DC_13_OBS, ALPHA_A_PLUS, ALPHA_C_PLUS, C_PLUS_T, DC_MF_T)
    daa_b, dac_b, _ = invert_rus_batch(
        np.array([DC_A1_OBS]), np.array([DC_13_OBS]), np.array([ALPHA_A_PLUS]), np.array([ALPHA_C_PLUS]),
        np.array([C_PLUS_T]), np.array([DC_MF_T]), np.array([C_A1]), np.array([C_13]), np.array([C_33]))
    assert abs(daa_b[0] - daa_s) < 1e-14 and abs(dac_b[0] - dac_s) < 1e-14

    wang_main_stats = None
    for label, mu, sig, vary_C in configs:
        pt = forward_model(*mu)
        s = np.array([rng.normal(m, sg, N_mc) for m, sg in zip(mu, sig)])
        scA1 = rng.normal(C_A1, 0.02 * C_A1, N_mc) if vary_C else np.full(N_mc, C_A1)
        sc13 = rng.normal(C_13, 0.02 * C_13, N_mc) if vary_C else np.full(N_mc, C_13)
        sc33 = rng.normal(C_33, 0.02 * C_33, N_mc) if vary_C else np.full(N_mc, C_33)
        g1 = rng.normal(DC_A1_OBS, DC_A1_ERR, N_mc)
        g2 = rng.normal(DC_13_OBS, DC_13_ERR, N_mc)

        cS_arr, cT_arr, RA1_arr, dY_arr, dTdp_arr, gA1_arr = forward_model_batch(
            s[0], s[1], s[2], s[3], s[4], s[5], scA1, sc13, sc33)
        invR_arr = 1.0 / RA1_arr
        empR_arr = np.abs(cT_arr[:, 0]) / np.abs(g1)

        m_ok = (g1 < 0) & (g2 < 0)
        daa_i, dac_i, _ = invert_rus_batch(
            g1[m_ok], g2[m_ok], s[2, m_ok], s[3, m_ok], s[4, m_ok], s[5, m_ok], scA1[m_ok], sc13[m_ok], sc33[m_ok])
        diffs_da = np.column_stack([daa_i - s[0, m_ok], dac_i - s[1, m_ok]])
        cov_da = np.cov(diffs_da.T)
        mean_da = diffs_da.mean(axis=0)
        chi2_da = float(mean_da @ np.linalg.inv(cov_da) @ mean_da)
        p_da = 1.0 - chi2.cdf(chi2_da, df=2)

        print(f"\n--- {label} ---")
        print(f"  Point pred (S): dC_A1/C = {pt['dC_S_rel'][0]:+.3e}, dC_13/C = {pt['dC_S_rel'][1]:+.3e}, dC_33/C = {pt['dC_S_rel'][2]:+.3e}  (1/R_A1 = {1/pt['R_A1']:.1f}x)")
        print(f"  Point pred (T): dC_A1/C = {pt['dC_T_rel'][0]:+.3e} +/- {cT_arr[:,0].std():.2e}, dC_13/C = {pt['dC_T_rel'][1]:+.3e} +/- {cT_arr[:,1].std():.2e}, dC_33/C = {pt['dC_T_rel'][2]:+.3e} +/- {cT_arr[:,2].std():.2e}")
        print(f"                  dY100 = {pt['dY100_T_rel']:+.3e} +/- {dY_arr.std():.2e} (Y110={pt['Y110_GPa']:.1f} GPa), dT/dp = {pt['dTdp']:+.2f} +/- {dTdp_arr.std():.2f} K/GPa")
        for idx, nm, gobs, gerr in [(0, 'dC_A1^S/C', DC_A1_OBS, DC_A1_ERR),
                                    (1, 'dC_13^S/C', DC_13_OBS, DC_13_ERR),
                                    (2, 'dC_33^S/C', DC_33_OBS, DC_33_ERR)]:
            q16, q50, q84 = np.percentile(cS_arr[:, idx], [15.865, 50.0, 84.135])
            q2p5, q97p5 = np.percentile(cS_arr[:, idx], [2.5, 97.5])
            print(f"  {nm:9s} MC: med={q50:+.2e}, 68%=[{q16:+.2e}, {q84:+.2e}], 95%=[{q2p5:+.2e}, {q97p5:+.2e}]  (Ghosh: {gobs:+.2e} +/- {gerr:.2e})")
        q16R, q50R, q84R = np.percentile(invR_arr, [15.865, 50.0, 84.135])
        q2p5R, q97p5R = np.percentile(invR_arr, [2.5, 97.5])
        print(f"  Forward 1/R_A1: med={q50R:.1f}x, 68%=[{q16R:.1f}x, {q84R:.1f}x], 95%=[{q2p5R:.1f}x, {q97p5R:.1f}x]")
        print(f"  Empirical |dC_A1^T(Wang)/dC_A1^S(Ghosh)| = {empR_arr.mean():.1f} +/- {empR_arr.std():.1f}x")
        print(f"  Joint 2D consistency (Ghosh inv vs Wang): chi2 = {chi2_da:.2f} (df=2, p = {p_da:.3f}); "
              f"z(daa)={mean_da[0]/math.sqrt(cov_da[0,0]):+.2f}, z(dac)={mean_da[1]/math.sqrt(cov_da[1,1]):+.2f}")

        if label.startswith("A1."):
            wang_main_stats = {
                'pt': pt,
                'dC_A1_T_mu': cT_arr[:, 0].mean(), 'dC_A1_T_sd': cT_arr[:, 0].std(),
                'dC_13_T_mu': cT_arr[:, 1].mean(), 'dC_13_T_sd': cT_arr[:, 1].std(),
                'dC_33_T_mu': cT_arr[:, 2].mean(), 'dC_33_T_sd': cT_arr[:, 2].std(),
                'dY100_mu': dY_arr.mean(), 'dY100_sd': dY_arr.std(),
                'dTdp_mu': dTdp_arr.mean(), 'dTdp_sd': dTdp_arr.std(),
                'gA1_mu': gA1_arr.mean(), 'gA1_sd': gA1_arr.std(),
                'empR_mu': empR_arr.mean(), 'empR_sd': empR_arr.std(),
                'p_da': p_da,
            }
            assert p_da > 0.30, f"Expected consistent extrapolated-bg fit, got p={p_da}"

    # Peak dC sensitivity check
    pt_pk = forward_model(DALPHA_A, DALPHA_C, ALPHA_A_PLUS, ALPHA_C_PLUS, C_PLUS_T, DC_PEAK_T)
    print(f"\nSensitivity check (mismatched peak dC_peak/T = {DC_PEAK_T}): "
          f"dC_A1^S/C = {pt_pk['dC_S_rel'][0]:+.2e}, dC_13^S/C = {pt_pk['dC_S_rel'][1]:+.2e}, dC_33^S/C = {pt_pk['dC_S_rel'][2]:+.2e}")

    # 2d. Conditional inversion of Ghosh 2020 RUS jumps (using extrapolated Wang backgrounds)
    daa_inv, dac_inv, dG_inv, fwd_inv = invert_rus(DC_A1_OBS, DC_13_OBS, ALPHA_A_PLUS, ALPHA_C_PLUS, C_PLUS_T, DC_MF_T, branch=+1)
    daa_unp, dac_unp, _, fwd_unp = invert_rus(DC_A1_OBS, DC_13_OBS, ALPHA_A_PLUS, ALPHA_C_PLUS, C_PLUS_T, DC_MF_T, branch=-1)
    assert abs(fwd_inv['dC_S_rel'][0] - DC_A1_OBS) < 1e-10
    assert abs(fwd_inv['dC_S_rel'][1] - DC_13_OBS) < 1e-10
    # Ghosh et al. SI ("Lack of c33 jump") rank-1 algebraic estimate:
    dC33_ghosh_SI = (DC_13_OBS * C_13)**2 / (DC_A1_OBS * C_A1 * C_33)
    assert abs(fwd_inv['dC_S_rel'][2] - dC33_ghosh_SI) < 1e-12

    s_g1 = rng.normal(DC_A1_OBS, DC_A1_ERR, N_mc)
    s_g2 = rng.normal(DC_13_OBS, DC_13_ERR, N_mc)
    s_aap = rng.normal(ALPHA_A_PLUS, ALPHA_A_PLUS_ERR, N_mc)
    s_acp = rng.normal(ALPHA_C_PLUS, ALPHA_C_PLUS_ERR, N_mc)
    s_Cp = rng.normal(C_PLUS_T, C_PLUS_T_ERR, N_mc)
    s_dC = rng.normal(DC_MF_T, DC_MF_T_ERR, N_mc)
    m_ok = (s_g1 < 0) & (s_g2 < 0)
    daai, daci, d33i = invert_rus_batch(
        s_g1[m_ok], s_g2[m_ok], s_aap[m_ok], s_acp[m_ok], s_Cp[m_ok], s_dC[m_ok],
        np.full(m_ok.sum(), C_A1), np.full(m_ok.sum(), C_13), np.full(m_ok.sum(), C_33))
    cSi, cTi, RA1i, dYi, dTdpi, gA1i = forward_model_batch(
        daai, daci, s_aap[m_ok], s_acp[m_ok], s_Cp[m_ok], s_dC[m_ok],
        np.full(m_ok.sum(), C_A1), np.full(m_ok.sum(), C_13), np.full(m_ok.sum(), C_33))
    mc_inv = np.column_stack([daai, daci, dTdpi, dYi, 1.0 / RA1i, d33i, gA1i])

    print("\nConditional adiabatic inversion of Ghosh 2020 RUS jumps (assuming Wang extrap backgrounds apply to S1):")
    print(f"  d_alpha_a      = {daa_inv*1e6:+.3f} +/- {mc_inv[:,0].std()*1e6:.3f} x 10^-6 K^-1  (Wang extrap: {DALPHA_A*1e6:+.2f} +/- {DALPHA_A_TOT*1e6:.2f})")
    print(f"  d_alpha_c      = {dac_inv*1e6:+.3f} +/- {mc_inv[:,1].std()*1e6:.3f} x 10^-6 K^-1  (Wang extrap: {DALPHA_C*1e6:+.2f} +/- {DALPHA_C_TOT*1e6:.2f})")
    print(f"  dT_HO/dp       = {fwd_inv['dTdp']:+.3f} +/- {mc_inv[:,2].std():.3f} K/GPa")
    print(f"  Implied dY100^T/Y = {fwd_inv['dY100_T_rel']:+.3e} +/- {mc_inv[:,3].std():.2e}  (Wang Fig. 3 inset: {DY100_OBS:+.2e})")
    print(f"  Conditional 1/R_A1 = {1/fwd_inv['R_A1']:.1f} +/- {mc_inv[:,4].std():.1f}x")
    print(f"  Rank-1 dC_33^S/C   = {fwd_inv['dC_S_rel'][2]:+.3e} +/- {mc_inv[:,5].std():.2e}  (reproducing Ghosh et al. SI prior ~-4e-7)")
    print(f"  Conditional |dT/deA1| = {fwd_inv['dT_deps_A1']:.1f} +/- {mc_inv[:,6].std():.1f} K")
    print(f"  (Unphysical branch: d_alpha_a={daa_unp*1e6:+.2f}e-6, d_alpha_c={dac_unp*1e6:+.2f}e-6, dY100^T/Y={fwd_unp['dY100_T_rel']:+.3e}, excluded by Wang Figs. 2-3)")

    assert abs(fwd_inv['dC_S_rel'][2] - (-4.195e-7)) < 1e-8
    return wang_main_stats, fwd_inv


# =============================================================================
# 3. CHANNEL-SELECTIVE SHEAR THEOREM, SAMPLE-QUALIFIED & CLAUSIUS BOUNDS
# =============================================================================
def verify_shear_theorem_and_bounds(wang_stats, fwd_inv):
    section("3. CHANNEL-SELECTIVE SHEAR THEOREM, SAMPLE-QUALIFIED & CLAUSIUS BOUNDS")

    # 3a. Direct numerical Landau free-energy check of R_cond^(C), R_trans, R_chiral
    T_c = T_HO
    c0_bg = wang_stats['pt']['c_eps_p']
    dc_eps_ref = wang_stats['pt']['dc_eps']
    a0 = 1.0e5
    b = (a0**2 * T_c) / (2.0 * dc_eps_ref)
    bp = 0.4 * b
    cA1_m, cB1_m, c66_m = C_A1, C_B1, C_66
    gA1_m, gB1_m, gB2_m = 3.0e7, 1.5e7, 1.8e7
    A0 = 0.85 * (gA1_m * a0 / (2.0 * b)) * (c0_bg / dc_eps_ref)

    def solve_real_E11(T, eA1, eB1, eB2):
        def F(v):
            nx, ny = v
            r2 = nx*nx + ny*ny
            d2 = nx*nx - ny*ny
            return (0.5*a0*(T - T_c)*r2 + 0.25*b*r2*r2 + 0.25*bp*d2*d2
                    + 0.5*cA1_m*eA1**2 + 0.5*cB1_m*eB1**2 + 0.5*c66_m*eB2**2
                    - A0*(T - T_c)*eA1
                    + 0.5*gA1_m*eA1*r2 + 0.5*gB1_m*eB1*d2 + gB2_m*eB2*nx*ny)
        if T >= T_c:
            return F([0.0, 0.0])
        eta0 = math.sqrt(a0 * (T_c - T) / b)
        res = minimize(F, [eta0/math.sqrt(2), eta0/math.sqrt(2)], method='BFGS', tol=1e-14)
        return res.fun

    c_eps_m_minus = c0_bg + dc_eps_ref
    T_eval, h_e, h_T = T_c - 0.1, 1e-6, 1e-4
    F0 = solve_real_E11(T_eval, 0, 0, 0)
    dC_B2_T_num = (solve_real_E11(T_eval, 0, 0, h_e) - 2*F0 + solve_real_E11(T_eval, 0, 0, -h_e)) / h_e**2 - c66_m
    dC_B1_T_num = (solve_real_E11(T_eval, 0, h_e, 0) - 2*F0 + solve_real_E11(T_eval, 0, -h_e, 0)) / h_e**2 - cB1_m
    dS_B2_num = -(solve_real_E11(T_eval+h_T, 0, 0, h_e) - solve_real_E11(T_eval+h_T, 0, 0, -h_e)
                  - solve_real_E11(T_eval-h_T, 0, 0, h_e) + solve_real_E11(T_eval-h_T, 0, 0, -h_e)) / (4*h_T*h_e)
    dS_B1_num = -(solve_real_E11(T_eval+h_T, 0, h_e, 0) - solve_real_E11(T_eval+h_T, 0, -h_e, 0)
                  - solve_real_E11(T_eval-h_T, 0, h_e, 0) + solve_real_E11(T_eval-h_T, 0, -h_e, 0)) / (4*h_T*h_e)
    dC_B2_S_num = dC_B2_T_num + (T_c / c_eps_m_minus) * dS_B2_num**2
    dC_B1_S_num = dC_B1_T_num + (T_c / c_eps_m_minus) * dS_B1_num**2
    assert abs(dC_B2_S_num / dC_B2_T_num - c0_bg / c_eps_m_minus) < 1e-4
    assert abs(dC_B1_S_num / dC_B1_T_num - 1.0) < 1e-4

    # Chiral 2D E(1, i)
    b1_c, b2_c, b3_c = 5.0e6, 2.0e6, 2.5e6
    def solve_chiral_E1i(T, eB1, eB2):
        def F(v):
            nx = v[0] + 1j*v[1]
            ny = v[2] + 1j*v[3]
            r2 = abs(nx)**2 + abs(ny)**2
            d2 = abs(nx)**2 - abs(ny)**2
            m2 = abs(nx*nx + ny*ny)**2
            xy = (nx.conjugate()*ny + ny.conjugate()*nx).real
            return (0.5*a0*(T - T_c)*r2 + 0.25*b1_c*r2**2 + 0.25*b2_c*m2 + 0.25*b3_c*d2**2
                    + 0.5*cB1_m*eB1**2 + 0.5*c66_m*eB2**2
                    + 0.5*gB1_m*eB1*d2 + 0.5*gB2_m*eB2*xy)
        eta0 = math.sqrt(a0 * (T_c - T) / b1_c)
        return minimize(F, [eta0/math.sqrt(2), 0.0, 0.0, eta0/math.sqrt(2)], method='BFGS', tol=1e-14).fun

    Fc0 = solve_chiral_E1i(T_eval, 0, 0)
    dC_B1_ch_T = (solve_chiral_E1i(T_eval, h_e, 0) - 2*Fc0 + solve_chiral_E1i(T_eval, -h_e, 0)) / h_e**2 - cB1_m
    dC_B2_ch_T = (solve_chiral_E1i(T_eval, 0, h_e) - 2*Fc0 + solve_chiral_E1i(T_eval, 0, -h_e)) / h_e**2 - c66_m
    dS_B1_ch = -(solve_chiral_E1i(T_eval+h_T, h_e, 0) - solve_chiral_E1i(T_eval+h_T, -h_e, 0)
                 - solve_chiral_E1i(T_eval-h_T, h_e, 0) + solve_chiral_E1i(T_eval-h_T, -h_e, 0)) / (4*h_T*h_e)
    dS_B2_ch = -(solve_chiral_E1i(T_eval+h_T, 0, h_e) - solve_chiral_E1i(T_eval+h_T, 0, -h_e)
                 - solve_chiral_E1i(T_eval-h_T, 0, h_e) + solve_chiral_E1i(T_eval-h_T, 0, -h_e)) / (4*h_T*h_e)
    assert abs(dC_B1_ch_T - (-gB1_m**2 / (2.0 * (b2_c + b3_c)))) / abs(dC_B1_ch_T) < 1e-4
    assert abs(dC_B2_ch_T - (-gB2_m**2 / (2.0 * b2_c))) / abs(dC_B2_ch_T) < 1e-4
    assert abs(dS_B1_ch / dS_B2_num) < 1e-8 and abs(dS_B2_ch / dS_B2_num) < 1e-8
    print("Numerical Landau verification passed:")
    print(f"  Real 2D E(1,1)  : R_cond^(C) = {dC_B2_S_num/dC_B2_T_num:.5f} (exact c_eps+/c_eps- = {c0_bg/c_eps_m_minus:.5f}); R_trans = {dC_B1_S_num/dC_B1_T_num:.5f}")
    print(f"  Chiral 2D E(1,i): |dS/deB1|/|dS_cond| = {abs(dS_B1_ch/dS_B2_num):.2e}, |dS/deB2|/|dS_cond| = {abs(dS_B2_ch/dS_B2_num):.2e} -> R_chiral = 1.00000")

    # 3b. Quantitative domain-independent absolute shear bounds (INDEPENDENT of R_A1 and dilatometry!)
    dc_p = (DC_MF_T * T_HO) / V_M
    R_cond_S = wang_stats['pt']['R_cond_S']
    R_cond_C = wang_stats['pt']['R_cond_C']
    dc_eps = wang_stats['pt']['dc_eps']

    # Check insensitivity to evaluating at Ghosh S1's T_HO = 17.25 K vs Wang's T_HO = 17.49 K (fixed C/T):
    pt_s1_T = forward_model(DALPHA_A, DALPHA_C, ALPHA_A_PLUS, ALPHA_C_PLUS, C_PLUS_T, DC_MF_T, T=T_HO_S1)
    dT_B2_ref = math.sqrt(((-DC_66_OBS) + 2.0 * DC_66_ERR) * T_HO * C_66 / (R_cond_C * dc_eps))
    dT_B2_s1T = math.sqrt(((-DC_66_OBS) + 2.0 * DC_66_ERR) * T_HO_S1 * C_66 / (pt_s1_T['R_cond_C'] * pt_s1_T['dc_eps']))
    assert abs(dT_B2_s1T - dT_B2_ref) / dT_B2_ref < 2e-4

    # Well-conditioned isothermal |dT_HO/deps_A1| from Wang dilatometry directly (NO Ghosh inversion required!):
    gA1_wang_mu = wang_stats['gA1_mu']
    gA1_wang_sd = wang_stats['gA1_sd']
    gA1_wang_cons = gA1_wang_mu - gA1_wang_sd
    gA1_inv = fwd_inv['dT_deps_A1']

    print(f"\nShear-channel suppression factors (independent of A1g Gruneisen cancellation):")
    print(f"  R_cond^(S) = c_p+/c_p-     = {R_cond_S:.5f} ({1/R_cond_S:.2f}x)")
    print(f"  R_cond^(C) = c_eps+/c_eps- = {R_cond_C:.5f} ({1/R_cond_C:.2f}x; c_eps+={wang_stats['pt']['c_eps_p']:.1f}, dc_eps={dc_eps:.1f} J/(m^3 K))")
    print(f"  T_HO-invariance check (17.49 K vs S1 17.25 K at fixed C/T): |dT/deB2g| shifts by {abs(dT_B2_s1T-dT_B2_ref)/dT_B2_ref*100:.4f}% (<0.02%)")
    print(f"  Cancellation-free Wang isothermal |dT_HO/deps_A1| = {gA1_wang_mu:.1f} +/- {gA1_wang_sd:.1f} K (cons -1s: {gA1_wang_cons:.1f} K; Ghosh-inv: {gA1_inv:.1f} K)")

    shear_channels = [
        ("B2g (c66)",          C_66, -DC_66_OBS, DC_66_ERR),
        ("B1g ((c11-c12)/2)",  C_B1, -DC_B1_OBS, DC_B1_ERR),
        ("Eg (c44)",           C_44, -DC_44_OBS, DC_44_ERR),
    ]
    print("\nDomain-independent 2-sigma upper bounds from Ghosh 2020 RUS Sample S1 (bulk RRR ~ 10-20, T_HO = 17.25 K):")
    ub_map = {}
    for nm, cmod, soft_mu, soft_err in shear_channels:
        ub = max(soft_mu, 0.0) + 2.0 * soft_err
        dT_ub = math.sqrt(ub * T_HO * cmod / (R_cond_C * dc_eps))
        da_ub = math.sqrt(ub * dc_p / (R_cond_S * T_HO * cmod))
        g_wang = dT_ub / gA1_wang_mu
        g_wang_cons = dT_ub / gA1_wang_cons
        g_inv = dT_ub / gA1_inv
        g_naive = math.sqrt((cmod / C_A1) * (ub / abs(DC_A1_OBS)))
        ub_map[nm] = (ub, dT_ub, da_ub, g_wang, g_wang_cons, g_naive)
        print(f"  {nm:18s}: soft_UB = {ub:.2e} -> |dT/deps| <= {dT_ub:5.2f} K, |d_alpha_eng| <= {da_ub*1e6:.3f}e-6 K^-1")
        print(f"                      |g/g_A1| <= {g_wang:.4f} (cons -1s Wang: {g_wang_cons:.4f}; Ghosh-inv: {g_inv:.4f}; naive: {g_naive:.4f}, {g_naive/g_wang:.2f}x tighter)")

    # 3c. Sample-specific residual orthorhombicity ceilings & Tonegawa/Riggs tests
    ub_B2, _, da_B2_ub, _, _, _ = ub_map["B2g (c66)"]
    dC66_riggs_S = R_cond_C * (dc_eps / (T_HO * C_66)) * RIGGS_DT_DEPS**2
    dC66_riggs_T = (dc_eps / (T_HO * C_66)) * RIGGS_DT_DEPS**2

    da_ton_10K = 2.0 * TONEGAWA_DELTA / (T_HO - 10.0)
    da_ton_0K = 2.0 * TONEGAWA_DELTA / T_HO
    dC66_ton_10K_S = R_cond_S * (T_HO * C_66 / dc_p) * da_ton_10K**2
    dC66_ton_10K_T = (T_HO * C_66 / dc_p) * da_ton_10K**2
    dC66_ton_0K_S = R_cond_S * (T_HO * C_66 / dc_p) * da_ton_0K**2
    dC66_ton_0K_T = (T_HO * C_66 / dc_p) * da_ton_0K**2

    # Residual continuous delta_max allowed inside Ghosh S1 without assuming equivalence to RRR ~ 670:
    delta_max_RUS_10K_S = 0.5 * da_B2_ub * (T_HO - 10.0)
    delta_max_RUS_0K_S = 0.5 * da_B2_ub * T_HO
    delta_max_RUS_10K_micro = delta_max_RUS_10K_S * math.sqrt(R_cond_S)
    delta_max_RUS_0K_micro = delta_max_RUS_0K_S * math.sqrt(R_cond_S)

    # Clausius-Clapeyron corollary in Wang et al. (RRR ~ 100, T_HO = 17.49 K, width 0.015 K, 3 MPa):
    ds_exact = DS_FLUC_EXACT_MOL / V_M
    ds_width = (DC_MF_T * DT_WIDTH) / V_M
    ds_cons = DS_FLUC_CONS_MOL / V_M
    dT_dsig_exact = TONEGAWA_DELTA / ds_exact * 1e6  # K/MPa
    dT_dsig_width = TONEGAWA_DELTA / ds_width * 1e6  # K/MPa
    dT_dsig_cons = TONEGAWA_DELTA / ds_cons * 1e6    # K/MPa

    # Residual weakly first-order delta_max allowed inside Wang et al. (RRR ~ 100) from |dT_HO| < 0.05 K at 3 MPa:
    delta_max_CC_exact = (WANG_DT_DIFF_MAX / WANG_STRESS_PA) * ds_exact
    delta_max_CC_width = (WANG_DT_DIFF_MAX / WANG_STRESS_PA) * ds_width
    delta_max_CC_cons = (WANG_DT_DIFF_MAX / WANG_STRESS_PA) * ds_cons

    # Low-T lattice-constant comparison (Tonegawa 9.5 K vs Choi 3 K vs Tabata low-T; Matsuda/Wang 4.1327 A is 300 K!):
    a_T_ton_9p5K = 0.5 * (A_O_TON + B_O_TON) / math.sqrt(2.0)
    delta_ton_9p5K_1D = (A_O_TON - B_O_TON) / (A_O_TON + B_O_TON)
    da_rel_ton_vs_choi = (a_T_ton_9p5K - A_CHOI_3K) / A_CHOI_3K
    da_rel_ton_vs_tab = (a_T_ton_9p5K - A_TABATA_LOWT) / A_TABATA_LOWT

    print("\nSample & crystal-quality audit across primary datasets:")
    print("  Tonegawa 2014 (XRD)       : RRR ~ 670 (~70x50x30 um^3, T_HO=17.5 K, Fmmm delta=6.2e-5) vs RRR ~ 10 (no splitting)")
    print(f"                              9.5 K mean tetragonal a_T = (a_O+b_O)/(2*sqrt(2)) = {a_T_ton_9p5K*1e10:.4f} A (1D delta={delta_ton_9p5K_1D:.2e}; {da_rel_ton_vs_choi*1e3:+.2f} per mille vs Choi 3K, {da_rel_ton_vs_tab*1e3:+.2f} per mille vs Tabata low-T)")
    print(f"  Choi 2018 (100 keV XRD)   : RRR = 100-500 (1x1x1 mm^3, T_HO=17.5 K, a(3K)={A_CHOI_3K*1e10:.3f} A, mosaicity 9''); NO splitting for p < 3 kbar")
    print(f"  Wang 2020 (dilat/bend/Cp) : RRR ~ 100 (2.0x1.8x2.0 mm^3 & 75 um bars, T_HO=17.49 K, width 0.015 K; quotes Matsuda 300 K a={A_MATSUDA_300K*1e10:.4f} A)")
    print("  Ghosh 2020 (RUS)          : S1 bulk RRR ~ 10-20 (3.0x2.8x2.6 mm^3, T_HO=17.25 K, all 6 moduli); S2 bulk RRR ~ 13 (10-20), ab-flakes RRR=100-500 (T_HO=17.52 K, ANN 89.7%)")
    print("  Riggs 2015 (elastoresist) : S1 [100] RRR=87, S2 [100] RRR=81, S3 [1-10] RRR=170 (T_HO=17.15 K, |dT/deB2g|~100 K)")

    print("\nSample-specific residual orthorhombicity ceilings (NO sample-equivalence assumption to RRR ~ 670 required):")
    print(f"  Ghosh S1 (continuous B2g) : delta_max <= {delta_max_RUS_10K_S:.2e} (10K MF, {TONEGAWA_DELTA/delta_max_RUS_10K_S:.1f}x < 6.2e-5) to {delta_max_RUS_0K_S:.2e} (0K lin, {TONEGAWA_DELTA/delta_max_RUS_0K_S:.2f}x < 6.2e-5)")
    print(f"                              micro-domain (d_dom << 4.88 um): <= {delta_max_RUS_10K_micro:.2e} to {delta_max_RUS_0K_micro:.2e} ({TONEGAWA_DELTA/delta_max_RUS_0K_micro:.1f}x-{TONEGAWA_DELTA/delta_max_RUS_10K_micro:.1f}x < 6.2e-5)")
    print(f"  Wang RRR~100 (1st-order CC): delta_max < {delta_max_CC_exact:.2e} (exact fluc, {TONEGAWA_DELTA/delta_max_CC_exact:.1f}x < 6.2e-5), {delta_max_CC_width:.2e} (0.015K width, {TONEGAWA_DELTA/delta_max_CC_width:.1f}x), {delta_max_CC_cons:.2e} (cons, {TONEGAWA_DELTA/delta_max_CC_cons:.1f}x)")

    print("\nQuantitative tests of nematic claims (under bulk-order / sample-equivalence assumption; independent of A1g cancellation):")
    print(f"  Riggs 2015 (|dT/deps_B2g|=100 K) : |dC66^S/c66| = {dC66_riggs_S:.3e} ({dC66_riggs_S/ub_B2:.1f}x > 2s UB); micro-domain = {dC66_riggs_T:.3e} ({dC66_riggs_T/ub_B2:.1f}x)")
    print(f"  Tonegawa 2014 cont. (10K MF)     : |d_alpha_B2g| = {da_ton_10K*1e6:.2f}e-6 -> |dC66^S/c66| = {dC66_ton_10K_S:.3e} ({dC66_ton_10K_S/ub_B2:.1f}x > 2s UB; micro-domain {dC66_ton_10K_T/ub_B2:.1f}x)")
    print(f"  Tonegawa 2014 cont. (0K lin)     : |d_alpha_B2g| = {da_ton_0K*1e6:.2f}e-6 -> |dC66^S/c66| = {dC66_ton_0K_S:.3e} ({dC66_ton_0K_S/ub_B2:.1f}x > 2s UB; micro-domain {dC66_ton_0K_T/ub_B2:.1f}x)")
    print(f"  Tonegawa 2014 weakly 1st-order (Clausius-Clapeyron in Wang RRR~100):")
    print(f"    Exact dotted-MF fluc excess ({DS_FLUC_EXACT_MOL:.5f} J/mol K): ds <= {ds_exact:.1f} J/(m^3 K) -> |dT/dsig_[110]| >= {dT_dsig_exact:.3f} K/MPa -> >= {3*dT_dsig_exact:.2f} K at 3 MPa")
    print(f"    0.015 K width bound         ({DC_MF_T*DT_WIDTH:.5f} J/mol K): ds <= {ds_width:.1f} J/(m^3 K) -> |dT/dsig_[110]| >= {dT_dsig_width:.3f} K/MPa -> >= {3*dT_dsig_width:.2f} K at 3 MPa")
    print(f"    Conservative bound          ({DS_FLUC_CONS_MOL:.5f} J/mol K): ds <= {ds_cons:.1f} J/(m^3 K) -> |dT/dsig_[110]| >= {dT_dsig_cons:.3f} K/MPa -> >= {3*dT_dsig_cons:.2f} K at 3 MPa")

    assert dC66_riggs_S / ub_B2 > 35.0
    assert dC66_ton_0K_S / ub_B2 > 75.0
    assert 3.0 * dT_dsig_cons > 1.10
    assert abs(a_T_ton_9p5K * 1e10 - 4.1214) < 5e-4
    assert delta_max_CC_cons < 3.0e-6


# =============================================================================
# 4. HASTATIC SPINOR E_{3/2,g} ELASTIC THEOREM & KORNJACA-FLINT SEC. D COMPARISON
# =============================================================================
def verify_hastatic_spinor(wang_stats):
    section("4. SPINORIAL HASTATIC ORDER E_{3/2,g} & KORNJACA-FLINT (arXiv:2012.08511 SEC. D)")
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    I2 = np.eye(2, dtype=complex)

    U_C4 = np.diag([np.exp(-1j * 3 * np.pi / 4), np.exp(+1j * 3 * np.pi / 4)])
    U_C2x = -1j * sx
    U_T = 1j * sy

    assert np.allclose(np.linalg.matrix_power(U_C4, 4), -I2)
    assert np.allclose(U_C2x @ U_C2x, -I2)
    assert np.allclose(U_C2x @ U_C4 @ U_C2x.conj().T, U_C4.conj().T)
    assert np.allclose(U_T @ U_T.conj(), -I2)

    rng = np.random.default_rng(7)
    psi = rng.normal(size=2) + 1j * rng.normal(size=2)
    psi_T, psi_C4, psi_C2x = U_T @ psi.conj(), U_C4 @ psi, U_C2x @ psi

    def bil(p, M):
        return float((p.conj() @ M @ p).real)

    assert abs(bil(psi_T, I2) - bil(psi, I2)) < 1e-12
    assert abs(bil(psi_T, sz) + bil(psi, sz)) < 1e-12
    assert abs(bil(psi_T, sx) + bil(psi, sx)) < 1e-12
    assert abs(bil(psi_T, sy) + bil(psi, sy)) < 1e-12
    assert abs(bil(psi_C4, sz) - bil(psi, sz)) < 1e-12
    assert abs(bil(psi_C2x, sz) + bil(psi, sz)) < 1e-12
    assert abs(bil(psi_C4, sx) - bil(psi, sy)) < 1e-12
    assert abs(bil(psi_C4, sy) + bil(psi, sx)) < 1e-12
    assert abs(bil(psi_C2x, sx) - bil(psi, sx)) < 1e-12
    assert abs(bil(psi_C2x, sy) + bil(psi, sy)) < 1e-12

    print("Exact E_{3/2,g} (Gamma_7+) Hermitian bilinear decomposition verified:")
    print("  Psi^dag I  Psi -> A1g+ (T-even); Psi^dag sz Psi -> A2g- (T-odd); Psi^dag (sx,sy) Psi -> Eg- (T-odd)")
    print("  => O(Psi^2 * eps_Eg) STRICTLY FORBIDDEN by T even at q = 0 (refuting Ghosh SI q=0 c44 claim;")
    print("     Ghosh SI also noted finite-q bilinears give no bilinear-strain jumps, whereas O(Psi^4 * eps) = O(N^2 * eps) IS q=0!).")

    # 4b. Bare spinor mean-field expansion (rho = |Psi|^2 ~ t):
    b0, bz_abs, c8 = 1.0, 0.7, 0.4
    lamB1, lamB2, lamE = 0.25, 0.30, 0.35
    c_bg = 10.0

    print("\nBare large-N spinor expansion (N || [110], b_z > 0, c_8 > 0):")
    for t in [0.2, 0.1, 0.05]:
        rho0 = t / b0
        dC44_xz_an = -0.5 * (lamE**2 / bz_abs) * rho0**2
        dC66_an = -(4.0 * lamB2**2 / b0) * rho0**2
        dCB1_an = -(lamB1**2 / c8)

        def F_and_grad_basal(q, eB1, eB2, eE1):
            rho, th, ph = q
            st, ct = math.sin(th), math.cos(th)
            cp, sp = math.cos(ph), math.sin(ph)
            c2p, s2p = math.cos(2.0 * ph), math.sin(2.0 * ph)
            Fval = (-t*rho + 0.5*b0*rho**2 + 0.5*bz_abs*(rho*ct)**2
                    + 0.5*c8*(rho**2 * st**2 * c2p)**2
                    + 0.5*c_bg*(eB1**2 + eB2**2 + eE1**2)
                    + lamB1*eB1*(rho**2 * st**2 * c2p)
                    + lamB2*eB2*(rho**2 * st**2 * s2p)
                    + lamE*eE1*(rho**2 * st * ct * cp))
            g_rho = (-t + b0*rho + bz_abs*rho*ct**2 + 2.0*c8*rho**3 * st**4 * c2p**2
                     + 2.0*lamB1*eB1*rho*st**2*c2p + 2.0*lamB2*eB2*rho*st**2*s2p
                     + 2.0*lamE*eE1*rho*st*ct*cp)
            g_th = (-bz_abs*rho**2*ct*st + 2.0*c8*rho**4*st**3*ct*c2p**2
                    + 2.0*lamB1*eB1*rho**2*st*ct*c2p + 2.0*lamB2*eB2*rho**2*st*ct*s2p
                    + lamE*eE1*rho**2*(ct**2 - st**2)*cp)
            g_ph = (-2.0*c8*rho**4*st**4*c2p*s2p
                    - 2.0*lamB1*eB1*rho**2*st**2*s2p + 2.0*lamB2*eB2*rho**2*st**2*c2p
                    - lamE*eE1*rho**2*st*ct*sp)
            return Fval, np.array([g_rho, g_th, g_ph])

        def F_min_basal(eB1, eB2, eE1):
            return minimize(lambda q: F_and_grad_basal(q, eB1, eB2, eE1),
                            [rho0, math.pi/2, math.pi/4], jac=True, method='BFGS',
                            options={'gtol': 1e-15}).fun

        h_E, h_B2, h_B1 = 1e-3, 1e-3, 1e-3 * rho0**2
        F0 = F_min_basal(0, 0, 0)
        dC44_num = (F_min_basal(0, 0, h_E) - 2*F0 + F_min_basal(0, 0, -h_E)) / h_E**2 - c_bg
        dC66_num = (F_min_basal(0, h_B2, 0) - 2*F0 + F_min_basal(0, -h_B2, 0)) / h_B2**2 - c_bg
        dCB1_num = (F_min_basal(h_B1, 0, 0) - 2*F0 + F_min_basal(-h_B1, 0, 0)) / h_B1**2 - c_bg
        assert abs(dC44_num - dC44_xz_an) / abs(dC44_xz_an) < 1e-4
        assert abs(dC66_num - dC66_an) / abs(dC66_an) < 1e-4
        assert abs(dCB1_num - dCB1_an) / abs(dCB1_an) < 1e-4
        print(f"  t={t:.2f}: dC44(e_xz)={dC44_num:+.4e} (~t^2->0), dC66={dC66_num:+.4e} (~t^2->0), dCB1={dCB1_num:+.4e} (= -lamB1^2/c8; magnitude undetermined by symmetry)")

    print("\nBare large-N spinor expansion (c-axis N || [001], b_z < 0):")
    for t in [0.2, 0.1, 0.05]:
        rho0 = t / (b0 - bz_abs)
        dC44_an = -(lamE**2 / bz_abs) * rho0**2

        def F_and_grad_caxis(q, eE1):
            rho, th = q
            st, ct = math.sin(th), math.cos(th)
            Fval = (-t*rho + 0.5*b0*rho**2 - 0.5*bz_abs*(rho*ct)**2
                    + 0.5*c_bg*eE1**2 + lamE*eE1*(rho**2 * st * ct))
            g_rho = -t + b0*rho - bz_abs*rho*ct**2 + 2.0*lamE*eE1*rho*st*ct
            g_th = bz_abs*rho**2*ct*st + lamE*eE1*rho**2*(ct**2 - st**2)
            return Fval, np.array([g_rho, g_th])

        def F_min_caxis(eE1):
            return minimize(lambda q: F_and_grad_caxis(q, eE1),
                            [rho0, 0.0], jac=True, method='BFGS', options={'gtol': 1e-15}).fun

        h = 1e-3
        F0 = F_min_caxis(0)
        dC44_num = (F_min_caxis(h) - 2*F0 + F_min_caxis(-h)) / h**2 - c_bg
        assert abs(dC44_num - dC44_an) / abs(dC44_an) < 1e-4
        print(f"  t={t:.2f}: dC44={dC44_num:+.4e} (exact {dC44_an:+.4e}, ~t^2->0; dCB1=dC66=0)")

    # 4c. Comparison with Kornjaca & Flint (arXiv:2012.08511, SI Sec. D) composite-vector Landau theory
    u_kf, v1_kf = 4.0, 0.04
    g1_kf, g3_kf, g4_kf = 1.0, 0.1, 0.1
    t_kf = 0.5
    p0_kf = math.sqrt(t_kf / (4.0 * (u_kf - v1_kf)))
    def F_kf_min(eA1, eB1, eB2):
        def F_and_g(v):
            px, py = v
            r2 = px*px + py*py
            d2 = px*px - py*py
            p4 = 2.0 * px * py
            Fval = (-t_kf*r2 + u_kf*r2**2 - v1_kf*p4**2
                    + 0.5*c_bg*(eA1**2 + eB1**2 + eB2**2)
                    + g1_kf*eA1*r2 + g3_kf*eB1*d2 + g4_kf*eB2*p4)
            gx = -2*t_kf*px + 4*u_kf*r2*px - 8*v1_kf*px*py**2 + 2*g1_kf*eA1*px + 2*g3_kf*eB1*px + 2*g4_kf*eB2*py
            gy = -2*t_kf*py + 4*u_kf*r2*py - 8*v1_kf*py*px**2 + 2*g1_kf*eA1*py - 2*g3_kf*eB1*py + 2*g4_kf*eB2*px
            return Fval, np.array([gx, gy])
        return minimize(F_and_g, [p0_kf, p0_kf], jac=True, method='BFGS', options={'gtol': 1e-15}).fun

    Fk0 = F_kf_min(0, 0, 0)
    h = 1e-3
    dCA1_kf = (F_kf_min(h, 0, 0) - 2*Fk0 + F_kf_min(-h, 0, 0)) / h**2 - c_bg
    dCB1_kf = (F_kf_min(0, h, 0) - 2*Fk0 + F_kf_min(0, -h, 0)) / h**2 - c_bg
    dCB2_kf = (F_kf_min(0, 0, h) - 2*Fk0 + F_kf_min(0, 0, -h)) / h**2 - c_bg
    assert abs(dCA1_kf - (-g1_kf**2 / (2.0 * (u_kf - v1_kf)))) / abs(dCA1_kf) < 1e-5
    assert abs(dCB1_kf - (-g3_kf**2 / (2.0 * v1_kf))) / abs(dCB1_kf) < 1e-5
    assert abs(dCB2_kf - (-g4_kf**2 / (2.0 * (u_kf - v1_kf)))) / abs(dCB2_kf) < 1e-5

    # Adiabatic revision of Kornjaca & Flint's numerical RUS estimate (using exact |dC_A1^T|):
    dC_A1_T_GPa = abs(wang_stats['pt']['dC_T_abs'][0]) * 1e-9
    dC_A1_S_GPa = abs(DC_A1_OBS) * C_A1 * 1e-9
    rescale_factor = (C_A1 / C_B1) * (dC_A1_T_GPa / dC_A1_S_GPa)
    print("\nComparison with Kornjaca & Flint (arXiv:2012.08511, SI Sec. D):")
    print(f"  Composite-vector jumps verified: dC_A1=-g1^2/[2(u-v1)], dC_B1=-g3^2/(2*v1), dC_B2=-g4^2/[2(u-v1)].")
    print(f"  Adiabatic vs isothermal revision: |dC_A1^T(Wang)| = {dC_A1_T_GPa:.3f} GPa vs |dC_A1^S(Ghosh)| = {dC_A1_S_GPa:.4f} GPa ({dC_A1_T_GPa/dC_A1_S_GPa:.1f}x);")
    print(f"  with c_A1/c_B1g = {C_A1/C_B1:.2f} and R_trans = 1, Kornjaca-Flint (T_HO/D)^2 estimate rescales upward by {rescale_factor:.0f}x:")
    for ratio in [0.01, 0.02, 1.0 / 30.0]:
        dCB1_rel = (ratio**2) * (dC_A1_T_GPa / (C_B1 * 1e-9))
        dCB1_kf_adiab = (ratio**2) * abs(DC_A1_OBS)
        print(f"    T_HO/D = {ratio:.4f} ((T_HO/D)^2 = {ratio**2:.2e}): |dC_B1g^S/c_B1g| ~ {dCB1_rel:.2e} (df/f ~ {0.5*dCB1_rel:.2e}; vs KF adiabatic-ref |dC/C| ~ {dCB1_kf_adiab:.2e})")
    assert 150.0 < rescale_factor < 220.0


# =============================================================================
# 5. EXHAUSTIVE 40-IRREP MAGNETIC SPACE-GROUP ENGINE & MULTIPOLE THEOREMS
# =============================================================================
def verify_40_irrep_classification_and_multipoles():
    section("5. EXHAUSTIVE 40-IRREP MSG VERIFICATION, RAMAN NO-GO & MULTIPOLES")

    def rot_z(ang):
        c, s = math.cos(ang), math.sin(ang)
        return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])

    proper = [
        ('E',    np.eye(3)),
        ('C4',   rot_z(math.pi / 2)),
        ('C2z',  rot_z(math.pi)),
        ('C4i',  rot_z(-math.pi / 2)),
        ('C2x',  np.diag([1.0, -1.0, -1.0])),
        ('C2y',  np.diag([-1.0, 1.0, -1.0])),
        ('C2d1', np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, -1.0]])),
        ('C2d2', np.array([[0.0, -1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, -1.0]])),
    ]
    D4h = [(nm, R, 0) for nm, R in proper]
    inv_map = {'E': 'I', 'C4': 'S4i', 'C2z': 'sh', 'C4i': 'S4',
               'C2x': 'sx', 'C2y': 'sy', 'C2d1': 'sd2', 'C2d2': 'sd1'}
    for nm, R in proper:
        D4h.append((inv_map[nm], -R, 1))
    assert len(D4h) == 16

    for _, R1, _ in D4h:
        for _, R2, _ in D4h:
            assert any(np.allclose(R1 @ R2, R3) for _, R3, _ in D4h)

    def make_1d(c4, c2x, cI):
        base = {'E': 1, 'C4': c4, 'C2z': 1, 'C4i': c4,
                'C2x': c2x, 'C2y': c2x, 'C2d1': c4 * c2x, 'C2d2': c4 * c2x}
        out = {}
        for nm, R, imp in D4h:
            if imp == 0:
                out[nm] = base[nm]
            else:
                pnm = [pn for pn, pR, pimp in D4h if pimp == 0 and np.allclose(pR, -R)][0]
                out[nm] = cI * base[pnm]
        return out

    irreps_1d = {
        'A1g': make_1d(+1, +1, +1), 'A2g': make_1d(+1, -1, +1),
        'B1g': make_1d(-1, +1, +1), 'B2g': make_1d(-1, -1, +1),
        'A1u': make_1d(+1, +1, -1), 'A2u': make_1d(+1, -1, -1),
        'B1u': make_1d(-1, +1, -1), 'B2u': make_1d(-1, -1, -1),
    }
    for n1, ch1 in irreps_1d.items():
        for n2, ch2 in irreps_1d.items():
            assert sum(ch1[g] * ch2[g] for g, _, _ in D4h) == (16 if n1 == n2 else 0)
        for g1, R1, _ in D4h:
            for g2, R2, _ in D4h:
                g3 = [g for g, R, _ in D4h if np.allclose(R, R1 @ R2)][0]
                assert ch1[g1] * ch1[g2] == ch1[g3]

    irreps_2d = {}
    for nm, is_g in [('Eg', True), ('Eu', False)]:
        mats = {g: ((np.linalg.det(R) if is_g else 1.0) * R[:2, :2]) for g, R, _ in D4h}
        for g1, R1, _ in D4h:
            for g2, R2, _ in D4h:
                g3 = [g for g, R, _ in D4h if np.allclose(R, R1 @ R2)][0]
                assert np.allclose(mats[g1] @ mats[g2], mats[g3])
        irreps_2d[nm] = mats

    t_vec = np.array([0.5, 0.5, 0.5])
    z_Si = 0.371
    sites = {
        'U':  np.array([[0.0, 0.0, 0.0], [0.5, 0.5, 0.5]]),
        'Ru': np.array([[0.0, 0.5, 0.25], [0.5, 0.0, 0.25], [0.5, 0.0, 0.75], [0.0, 0.5, 0.75]]),
        'Si': np.array([[0.0, 0.0, z_Si], [0.0, 0.0, 1.0 - z_Si],
                        [0.5, 0.5, 0.5 + z_Si], [0.5, 0.5, 0.5 - z_Si]]),
    }

    def mod1(v):
        w = v - np.floor(v + 1e-9)
        w[np.abs(w - 1.0) < 1e-8] = 0.0
        w[np.abs(w) < 1e-8] = 0.0
        return w

    def stabilizer(elems, pos):
        return [(n, R, s, tau) for n, R, s, tau in elems
                if np.allclose(mod1(R @ pos + s * t_vec), mod1(pos), atol=1e-7)]

    def filter_ext(elems, kind):
        out = []
        for n, R, s, tau in elems:
            det = np.linalg.det(R)
            if kind == 's100':
                T = np.diag([1.0, -1.0, 0.0])
                ok = np.allclose(R @ T @ R.T, T, atol=1e-7)
            elif kind == 's110':
                T = np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
                ok = np.allclose(R @ T @ R.T, T, atol=1e-7)
            elif kind == 'Hz':
                ok = abs(((-1)**tau) * det * R[2, 2] - 1.0) < 1e-7
            elif kind == 'Hx':
                ok = abs(((-1)**tau) * det * R[0, 0] - 1.0) < 1e-7
            elif kind == 'Ez':
                ok = abs(R[2, 2] - 1.0) < 1e-7
            if ok:
                out.append((n, R, s, tau))
        return out

    def analyze_group(elems):
        efg4, B0 = {}, {}
        B_nonax = [
            np.diag([1.0, -1.0, 0.0]),
            np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]], float),
            np.array([[0, 0, 1], [0, 0, 0], [1, 0, 0]], float),
            np.array([[0, 0, 0], [0, 0, 1], [0, 1, 0]], float),
        ]
        for sp, arr in sites.items():
            # Verify ALL sites in the Wyckoff orbit (not just arr[0])
            efg_all, B0_all = [], []
            for pos in arr:
                st = stabilizer(elems, pos)
                nonax = sum(np.linalg.norm(sum(R @ M @ R.T for _, R, _, _ in st) / len(st)) for M in B_nonax)
                efg_all.append(bool(nonax < 1e-8))
                MB = sum(((-1)**tau) * np.linalg.det(R) * R for _, R, _, tau in st) / len(st)
                B0_all.append(bool(np.linalg.norm(MB) > 1e-8))
            efg4[sp] = all(efg_all)
            B0[sp] = any(B0_all)

        Mz_avg = sum(((-1)**tau) * np.linalg.det(R) * R[2, 2] for _, R, _, tau in elems) / len(elems)
        kerr = bool(abs(Mz_avg) > 1e-8)

        unitary_Rs = []
        has_inv = False
        for _, R, _, tau in elems:
            if tau == 0:
                if np.allclose(R, -np.eye(3)):
                    has_inv = True
                if not any(np.allclose(R, U) for U in unitary_Rs):
                    unitary_Rs.append(R)

        def has_comp(elems_sub, sp, comp_idx):
            for pos in sites[sp]:
                st = stabilizer(elems_sub, pos)
                MB = sum(((-1)**tau) * np.linalg.det(R) * R for _, R, _, tau in st) / len(st)
                if abs(MB[comp_idx, comp_idx]) > 1e-8:
                    return True
            return False

        def ru_efg_xy_x2(elems_sub):
            st = stabilizer(elems_sub, sites['Ru'][0])
            Vxy = np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]], float)
            Vx2 = np.diag([1.0, -1.0, 0.0])
            a_xy = sum(R @ Vxy @ R.T for _, R, _, _ in st) / len(st)
            a_x2 = sum(R @ Vx2 @ R.T for _, R, _, _ in st) / len(st)
            return (np.linalg.norm(a_xy) > 1e-8, np.linalg.norm(a_x2) > 1e-8)

        e_s110 = filter_ext(elems, 's110')
        e_s100 = filter_ext(elems, 's100')
        e_Hz = filter_ext(elems, 'Hz')
        e_Hx = filter_ext(elems, 'Hx')
        e_Ez = filter_ext(elems, 'Ez')
        Mz_s110 = sum(((-1)**tau) * np.linalg.det(R) * R[2, 2] for _, R, _, tau in e_s110) / len(e_s110)

        return {
            'order': len(elems),
            'unitary_pg': len(unitary_Rs),
            'has_inv': has_inv,
            'efg4': (efg4['U'], efg4['Ru'], efg4['Si']),
            'B0': (B0['U'], B0['Ru'], B0['Si']),
            'kerr': kerr,
            's110_Bz_Ru': has_comp(e_s110, 'Ru', 2),
            's110_Bz_Si': has_comp(e_s110, 'Si', 2),
            's100_Bz_Ru': has_comp(e_s100, 'Ru', 2),
            's110_piezomag_Mz': abs(Mz_s110) > 1e-8,
            'zero_Ru_Vxy_Vx2': ru_efg_xy_x2(elems),
            'Hz_Ru_Vxy_Vx2': ru_efg_xy_x2(e_Hz),
            'Ez_Ru_Vxy_Vx2': ru_efg_xy_x2(e_Ez),
            'Hx_By': (has_comp(e_Hx, 'U', 1), has_comp(e_Hx, 'Ru', 1), has_comp(e_Hx, 'Si', 1)),
        }

    pm_elems = [(n, R, s, tau) for n, R, _ in D4h for s in (0, 1) for tau in (0, 1)]
    pm = analyze_group(pm_elems)
    assert pm['efg4'] == (True, True, True) and pm['B0'] == (False, False, False)
    assert pm['Hz_Ru_Vxy_Vx2'] == (False, False) and pm['Ez_Ru_Vxy_Vx2'] == (False, True)

    q0_zero_stress_survivors = []
    kambe_1d = []
    a1g_minus_q0_elems = None
    for Qname, qs in [('Q=0', +1), ('Q0', -1)]:
        for ir in ['A1g', 'A2g', 'B1g', 'B2g', 'A1u', 'A2u', 'B1u', 'B2u']:
            for tn, ts in [('+', +1), ('-', -1)]:
                elems = [(n, R, s, tau) for n, R, _ in D4h for s in (0, 1) for tau in (0, 1)
                         if irreps_1d[ir][n] * (qs if s == 1 else 1) * (ts if tau == 1 else 1) == 1]
                obs = analyze_group(elems)
                lbl = f"{ir}{tn}({Qname})"
                if Qname == 'Q0':
                    assert obs['unitary_pg'] == 16
                if lbl == 'A1g-(Q0)':
                    a1g_minus_q0_elems = elems
                if Qname == 'Q0' and obs['efg4'] == (True, True, True) and obs['B0'] == (False, False, False) and not obs['kerr']:
                    q0_zero_stress_survivors.append((lbl, obs))
                if (obs['efg4'] == (True, True, True) and obs['B0'] == (False, False, False) and not obs['kerr']
                        and obs['s110_Bz_Ru'] and not obs['s110_Bz_Si'] and not obs['s100_Bz_Ru']):
                    kambe_1d.append((lbl, obs))

    kambe_2d, q0_2d_zero_stress = [], []
    for Qname, qs in [('Q=0', +1), ('Q0', -1)]:
        for ir in ['Eg', 'Eu']:
            for tn, ts in [('+', +1), ('-', -1)]:
                for pname, vec, proj in [
                    ('(1,0)', np.array([1.0, 0.0], complex), False),
                    ('(1,1)', np.array([1.0, 1.0], complex) / math.sqrt(2), False),
                    ('(1,i)_strict', np.array([1.0, 1.0j], complex) / math.sqrt(2), False),
                    ('(1,i)_U1', np.array([1.0, 1.0j], complex) / math.sqrt(2), True),
                ]:
                    elems = []
                    for n, R, _ in D4h:
                        M = irreps_2d[ir][n]
                        for s in (0, 1):
                            cs = qs if s == 1 else 1
                            for tau in (0, 1):
                                ct = ts if tau == 1 else 1
                                vin = vec.conj() if tau == 1 else vec
                                vout = (cs * ct) * (M @ vin)
                                ok = (abs(abs(np.vdot(vec, vout)) - 1.0) < 1e-8) if proj else np.allclose(vout, vec, atol=1e-8)
                                if ok:
                                    elems.append((n, R, s, tau))
                    obs = analyze_group(elems)
                    lbl = f"{ir}{tn}({Qname}){pname}"
                    if pname in ('(1,0)', '(1,1)'):
                        assert obs['efg4'] == (False, False, False)
                    else:
                        assert obs['kerr'] is True and obs['B0'] == (True, True, True)
                    if Qname == 'Q0' and obs['efg4'] == (True, True, True) and obs['B0'] == (False, False, False) and not obs['kerr']:
                        q0_2d_zero_stress.append(lbl)
                    if (obs['efg4'] == (True, True, True) and obs['B0'] == (False, False, False) and not obs['kerr']
                            and obs['s110_Bz_Ru'] and not obs['s110_Bz_Si'] and not obs['s100_Bz_Ru']):
                        kambe_2d.append(lbl)

    assert len(q0_2d_zero_stress) == 0 and len(kambe_2d) == 0
    assert [x[0] for x in kambe_1d] == ['A2u-(Q=0)', 'A1g-(Q0)']
    assert [x[0] for x in q0_zero_stress_survivors] == ['A1g-(Q0)', 'B1g-(Q0)', 'A1u+(Q0)', 'A2u+(Q0)', 'A2u-(Q0)', 'B1u-(Q0)', 'B2u-(Q0)']

    e_s110_a1gm = filter_ext(a1g_minus_q0_elems, 's110')
    ru_signs = []
    for k in range(4):
        p0, pk = sites['Ru'][0], sites['Ru'][k]
        found = None
        for n, R, s, tau in e_s110_a1gm:
            if np.allclose(mod1(R @ p0 + s * t_vec), mod1(pk), atol=1e-7):
                sgn = int(round(((-1)**tau) * np.linalg.det(R) * R[2, 2]))
                if found is None:
                    found = sgn
                else:
                    assert found == sgn
        assert found in (+1, -1)
        ru_signs.append(found)
    assert ru_signs == [+1, -1, -1, +1] and sum(ru_signs) == 0

    # Verify staggered (+1, -1, -1, +1) Ru1..Ru4 V_xy EFG sign pattern under H_z || [001] in P_I 4/mmm:
    e_Hz_a1gm = filter_ext(a1g_minus_q0_elems, 'Hz')
    Vxy_mat = np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
    ru_vxy_signs = []
    for k in range(4):
        p0, pk = sites['Ru'][0], sites['Ru'][k]
        found = None
        for n, R, s, tau in e_Hz_a1gm:
            if np.allclose(mod1(R @ p0 + s * t_vec), mod1(pk), atol=1e-7):
                sgn = int(round((R @ Vxy_mat @ R.T)[0, 1]))
                if found is None:
                    found = sgn
                else:
                    assert found == sgn
        assert found in (+1, -1)
        ru_vxy_signs.append(found)
    assert ru_vxy_signs == [+1, -1, -1, +1]

    print("Bulk Raman A2g<->A1g No-Go Theorem verified: ALL 16 1D irreps at Q0=(0,0,1) have unitary |PG| = 16 (full D4h).")
    print("  (Note: A2g+(Q0) P4/mnc1' and A1g+(Q0) P4/mmm1' break 4-fold EFG at Ru already at zero stress.)")
    print("2D irreps (all 8 irreps x 4 phases = 32 ordered states): 0 preserve exact zero-stress EFG4+B0=0+Kerr=0; 0 match Kambe et al.")
    msg_bns = {
        'A1g-(Q0)': 'P_I 4/mmm',   'B1g-(Q0)': 'P_I 4_2/mmc',
        'A1u+(Q0)': "P4/nnc1'",    'A2u+(Q0)': "P4/nmm1'",
        'A2u-(Q0)': 'P_I 4/nmm',   'B1u-(Q0)': 'P_I 4_2/nnm',
        'B2u-(Q0)': 'P_I 4_2/nmc',
    }
    print("All 7 zero-stress Q0=(0,0,1) 1D survivors (EFG4=TTT, B0=FFF, Kerr=0):")
    print(f"  {'Irrep':10s} {'MSG (BNS)':12s} {'s110(Ru,Si)':12s} {'s100(Ru)':9s} {'Hz->Vxy(Ru)':12s} {'Ez->Vxy(Ru)':12s} {'Hx->By(U,Ru,Si)':15s}")
    for lbl, obs in q0_zero_stress_survivors:
        hz_ind = obs['Hz_Ru_Vxy_Vx2'][0] and not obs['zero_Ru_Vxy_Vx2'][0]
        ez_ind = obs['Ez_Ru_Vxy_Vx2'][0] and not obs['zero_Ru_Vxy_Vx2'][0]
        print(f"  {lbl:10s} {msg_bns[lbl]:12s} ({int(obs['s110_Bz_Ru'])},{int(obs['s110_Bz_Si'])})        "
              f"{int(obs['s100_Bz_Ru'])}         {int(hz_ind)}            {int(ez_ind)}            "
              f"{''.join('1' if x else '0' for x in obs['Hx_By'])}")
    print(f"Exhaustive check of Kambe et al. (JPSJ 96, 014702) stress-NMR pattern across all 40 irreps: {[x[0] for x in kambe_1d]}")
    print(f"  -> Independently confirms Kambe et al.'s Q0=(0,0,1) assignment A1g-(Q0) (P_I 4/mmm) as unique among Q0 irreps;")
    print(f"     exact Ru1..Ru4 Bz sign pattern under sigma_[110]: {ru_signs} (sum = {sum(ru_signs)}, zero net piezomagnetism);")
    print(f"     exact Ru1..Ru4 Vxy EFG sign pattern under H_z || [001]: {ru_vxy_signs} (uniform |eta_EFG| propto |H_z D_4|).")

    print("\nQ0=(0,0,1) J_z (A2g-) Raman folding for key Q0 1D irreps (R_A2g couples to A2g- at O(w^0) and A2g+ at O(w)):")
    for ir, tn in [('A1g', '-'), ('A1g', '+'), ('A1u', '+'), ('A2g', '+'), ('B1u', '-'), ('B2u', '-')]:
        prod_ch = {g: irreps_1d['A2g'][g] * irreps_1d[ir][g] for g, _, _ in D4h}
        prod_ir = [nm for nm, ch in irreps_1d.items() if ch == prod_ch][0]
        prod_t = '+' if tn == '-' else '-'
        raman_note = ("A2g Raman-active (T-even, O(w))" if (prod_ir == 'A2g' and prod_t == '+') else
                      "A2g Raman-active (T-odd, O(w^0)); EXCLUDED by Ru EFG4=F & no XRD superlattice" if (prod_ir == 'A2g' and prod_t == '-') else
                      "Odd parity -> bulk Raman-FORBIDDEN" if prod_ir.endswith('u') else
                      f"Folds to {prod_ir}{prod_t} (NOT A2g)")
        print(f"  HO = {ir}{tn}(Q0) -> J_z(Q0) x HO = {prod_ir}{prod_t}(Q=0): {raman_note}")

    classes = [
        ('E', 1, 0.0, +1), ('C4', 2, math.pi/2, +1), ('C2z', 1, math.pi, +1),
        ("C2'", 2, math.pi, +1), ("C2''", 2, math.pi, +1),
        ('I', 1, 0.0, -1), ('S4', 2, math.pi/2, -1), ('sh', 1, math.pi, -1),
        ('sv', 2, math.pi, -1), ('sd', 2, math.pi, -1),
    ]
    chi_A1g = [1] * 10
    def chi_SO3(l, phi):
        return (2*l + 1.0) if abs(phi) < 1e-12 else math.sin((l + 0.5)*phi) / math.sin(0.5*phi)

    mult_M_A1g = []
    for l in range(6):
        ip = (-1)**(l + 1)
        chis = [chi_SO3(l, phi) * (1 if det == 1 else ip) for _, _, phi, det in classes]
        mult_M_A1g.append(int(round(sum(sz * chis[i] * chi_A1g[i] for i, (_, sz, _, _) in enumerate(classes)) / 16.0)))
    assert mult_M_A1g == [0, 0, 0, 0, 0, 1]

    def build_J(J):
        dim = int(round(2*J + 1))
        ms = np.arange(J, -J - 1, -1)
        Jz = np.diag(ms).astype(complex)
        Jp = np.zeros((dim, dim), dtype=complex)
        for i in range(dim - 1):
            m = ms[i + 1]
            Jp[i, i + 1] = math.sqrt(J*(J + 1) - m*(m + 1))
        Jm = Jp.conj().T
        return 0.5*(Jp + Jm), -0.5j*(Jp - Jm), Jz

    def comm(A, B):
        return A @ B - B @ A

    print("\nAtomic multipole minimal-rank verification:")
    print(f"  Magnetic M_l -> A1g- multiplicities (l=0..5): {mult_M_A1g} (lowest magnetic rank = 5, requires J >= 5/2)")
    for J in [1.5, 2.0, 2.5, 4.0]:
        Jx, Jy, Jz = build_J(J)
        Jp, Jm = Jx + 1j*Jy, Jx - 1j*Jy
        Jp4, Jm4 = np.linalg.matrix_power(Jp, 4), np.linalg.matrix_power(Jm, 4)
        D4 = (-1j / 8.0) * ((Jp4 - Jm4) @ Jz + Jz @ (Jp4 - Jm4))
        norm = np.linalg.norm(D4)
        if J <= 2.0:
            assert norm < 1e-12
            print(f"  J={J:.1f}: ||D4||_F = {norm:.2e} (identically zero: A1g- impossible in single-J shell for J <= 2)")
        else:
            assert norm > 1.0 and np.allclose(D4, D4.conj().T, atol=1e-12)
            for U in [expm(-1j*(math.pi/2)*Jz), expm(-1j*math.pi*Jx), expm(-1j*math.pi*(Jx+Jy)/math.sqrt(2))]:
                assert np.allclose(U @ D4 @ U.conj().T, D4, atol=1e-12)
            U_T = expm(-1j*math.pi*Jy)
            assert np.allclose(U_T @ D4.conj() @ U_T.conj().T, -D4, atol=1e-12)
            cas = comm(Jx, comm(Jx, D4)) + comm(Jy, comm(Jy, D4)) + comm(Jz, comm(Jz, D4))
            assert np.allclose(cas, 30.0 * D4, atol=1e-11)
            print(f"  J={J:.1f}: ||D4||_F = {norm:.4f}, Hermitian, exact A1g^-, pure rank l=5 (Casimir = 30.000)")


def main():
    print("PC-000445 Verification Suite (Revision 2): URu2Si2 Hidden Order (17.5 K)")
    verify_regimes()
    wang_stats, fwd_inv = verify_ehrenfest_and_reconciliation()
    verify_shear_theorem_and_bounds(wang_stats, fwd_inv)
    verify_hastatic_spinor(wang_stats)
    verify_40_irrep_classification_and_multipoles()
    section("ALL CHECKS PASSED (EXIT 0)")


if __name__ == "__main__":
    main()
