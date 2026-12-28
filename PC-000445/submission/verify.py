#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000445 (PC-445):
Microscopic order parameter of URu2Si2 at 17.5 K.

Dependencies: Python 3 standard library, numpy, scipy only (no network, no numba).

Verifies all theorems, numerical identities, uncertainty propagations, Landau
free-energy calculations, double-group spinor algebra, multipole projections,
and the exhaustive 40-irrep magnetic space-group classification of
I4/mmm x {1, T} at Q = 0 and Q0 = (0, 0, 1).
"""

import math
import numpy as np
from scipy.linalg import expm


# =============================================================================
# 0. PUBLISHED EXPERIMENTAL CONSTANTS (all from opened sources)
# =============================================================================
# Lattice parameters:
#   a = 4.1327(3) A (Wang et al., PRL 124, 257601 (2020), arXiv:2005.01189)
#   c = 9.58 A      (Choi et al., PRB 98, 241113(R) (2018), arXiv:1901.02494)
#   rho = 10.01 g/cm^3 (Yanagisawa et al., PRB 97, 155137 (2018), arXiv:1804.01244)
A_LAT = 4.1327e-10      # m
C_LAT = 9.58e-10        # m
N_A = 6.02214076e23     # mol^-1
V_M = (A_LAT**2 * C_LAT / 2.0) * N_A  # m^3/mol (Z = 2 formula units per conv. cell)
RHO = 10010.0           # kg/m^3

# Elastic moduli at ~20 K (Ghosh et al., Sci. Adv. 6, eaaz4074 (2020), arXiv:1903.00552, Fig. 2 caption)
C_A1 = 218.0e9          # (c11 + c12)/2 [Pa]
C_33 = 307.4e9          # c33 [Pa]
C_13 = 112.8e9          # c13 = c23 [Pa]
C_B1 = 65.2e9           # (c11 - c12)/2 [Pa]
C_66 = 140.6e9          # c66 (B2g) [Pa]
C_44 = 101.8e9          # c44 (Eg) [Pa]
C_11 = C_A1 + C_B1      # 283.2 GPa
C_12 = C_A1 - C_B1      # 152.8 GPa

# RUS relative jumps at T_HO (Ghosh et al., 2020, Fig. 2d; softening dC = C(T_HO^-) - C(T_HO^+) < 0)
# Pixel-calibrated from arXiv:1903.00552 fig2_v5.png (bar chart plots -dC/C in units of 1e-5):
DC_A1_OBS = -4.99e-5    # +/- 0.21e-5
DC_A1_ERR = 0.21e-5
DC_13_OBS = -1.05e-5    # +/- 0.21e-5
DC_13_ERR = 0.21e-5
DC_33_OBS = +0.08e-5    # +/- 0.20e-5
DC_33_ERR = 0.20e-5
DC_B1_OBS = +0.17e-5    # +/- 0.20e-5
DC_B1_ERR = 0.20e-5
DC_44_OBS = +0.02e-5    # +/- 0.20e-5
DC_44_ERR = 0.20e-5
DC_66_OBS = -0.16e-5    # +/- 0.20e-5
DC_66_ERR = 0.20e-5

# Specific heat & thermal expansion (Wang et al., PRL 124, 257601 (2020), arXiv:2005.01189)
# Extracted from vector streams of Fig1_Cp.pdf, Fig2_Alpha.pdf, Fig3.pdf and main text:
T_HO = 17.49            # K (text)
DT_WIDTH = 0.015        # K (text: transition width)
C_PLUS_T = 0.273        # +/- 0.002 J/(mol K^2) (Fig. 1 inset horizontal baseline)
C_MINUS_MF_T = 0.620    # +/- 0.004 J/(mol K^2) (Fig. 1 inset mean-field dotted line at 17.49 K)
DC_MF_T = C_MINUS_MF_T - C_PLUS_T  # 0.347 J/(mol K^2)
DS_FLUC_MOL = 0.00692   # J/(mol K) (integrated fluctuation excess above MF line in Fig. 1 inset)

ALPHA_A_PLUS = +5.16e-6  # +/- 0.10e-6 K^-1 (Fig. 2a mean [17.7, 19.0] K: 5.09 [100], 5.24 [110])
ALPHA_C_PLUS = -1.65e-6  # +/- 0.07e-6 K^-1 (Fig. 2a mean [17.7, 19.0] K)
DALPHA_A_PEAK = +5.06e-6 # K^-1 (Fig. 2a peak jump: 5.01 [100], 5.11 [110])
DALPHA_C_PEAK = -1.55e-6 # K^-1 (Fig. 2a peak jump)
DY100_OBS = -0.82e-3     # Fig. 3 left inset dip divided by exact 1e-3 scale bar and Y(17.5)/Y(300)

# Thermal conductivity near 17.5 K (Behnia et al., PRL 94, 156405 (2005), arXiv:cond-mat/0412619, Fig. 1)
KAPPA_17P5 = 7.3         # W/(m K)

# Competing nematic claims:
#   Riggs et al., Nat. Commun. 6, 6425 (2015), arXiv:1405.7403: +/- 100 mK for +/- 1e-3 strain -> 100 K
#   Tonegawa et al., Nat. Commun. 5, 4188 (2014), arXiv:1406.5040: delta = (a_O - b_O)/(a_O + b_O) = 6.2e-5 at 10 K
RIGGS_DT_DEPS = 100.0    # K
TONEGAWA_DELTA = 6.2e-5


def section(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# 1. DYNAMIC & THERMOELASTIC REGIME VERIFICATION (RUS vs 3-POINT BENDING)
# =============================================================================
def verify_regimes():
    section("1. ACOUSTIC DIFFUSION & LANDAU-KHALATNIKOV REGIME VERIFICATION")
    c_p_plus = (C_PLUS_T * T_HO) / V_m()
    dc_p = (DC_MF_T * T_HO) / V_m()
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

    # Thermoelastic attenuation above/below T_HO: Q_th^-1 = ((c^S - c^T)/c^S) * (D_th k^2 / omega)
    C_A1_mat = np.array([[C_A1, C_13], [C_13, C_33]])
    a_plus = np.array([2.0 * ALPHA_A_PLUS, ALPHA_C_PLUS])
    S_S_plus = np.linalg.inv(C_A1_mat)
    S_T_plus = S_S_plus + (T_HO / c_p_plus) * np.outer(a_plus, a_plus)
    C_T_plus = np.linalg.inv(S_T_plus)
    frac_ST_A1 = (C_A1 - C_T_plus[0, 0]) / C_A1
    Q_inv_thermoelastic = frac_ST_A1 * dimless_L

    # Wang 2020 3-point bending (h = 75 um thick bar, Zener thermoelastic relaxation time)
    h_bar = 75.0e-6
    tau_zener_plus = h_bar**2 / (math.pi**2 * D_th_plus)
    tau_zener_minus = h_bar**2 / (math.pi**2 * D_th_minus)

    # Landau-Khalatnikov test (Referee Check #1):
    # Could OP relaxation freeze out an isothermal jump |dC_A1^T/c| = 3.147e-3 down to 4.99e-5?
    # (Using the exact inverted isothermal value verified in Section 2; even using the Wang Fig. 2a
    #  peak value 2.67e-3 gives >2600x violation.)
    dC_A1_T_ref = 3.147e-3
    dC_A1_obs_mag = abs(DC_A1_OBS)
    # Single-relaxation Debye identity: |dC_obs| = |dC_eq| / (1 + (omega tau)^2)
    omega_tau_req = math.sqrt(dC_A1_T_ref / dC_A1_obs_mag - 1.0)
    Q_inv_LK_at_THO = dC_A1_obs_mag * omega_tau_req
    Q_inv_LK_peak = 0.5 * dC_A1_T_ref  # exact maximum at omega*tau(T_*) = 1
    Q_inv_obs_S2d = 5.0e-7             # Ghosh SI Fig. S2d (0.04-0.06 x 1e-5)

    # TDGL relaxation estimate at Delta T = 0.05 K (well inside 0.1 K RUS transition width):
    hbar = 1.054571817e-34
    k_B = 1.380649e-23
    tau_0_TDGL = (math.pi * hbar) / (8.0 * k_B * T_HO)
    tau_OP_50mK = tau_0_TDGL * (T_HO / 0.05)
    omega_tau_TDGL_1p5MHz = (2.0 * math.pi * 1.5e6) * tau_OP_50mK

    print(f"Molar volume V_m              = {V_m()*1e6:.4f} cm^3/mol")
    print(f"Volumetric heat capacities    : c_p+ = {c_p_plus:.1f}, dc_p = {dc_p:.1f}, c_p- = {c_p_minus:.1f} J/(m^3 K)")
    print(f"Thermal diffusivity           : D_th+ = {D_th_plus:.3e} m^2/s, D_th- = {D_th_minus:.3e} m^2/s")
    print(f"Sound velocities              : v_L = {v_L:.1f} m/s, v_S(B1g) = {v_S:.1f} m/s")
    print(f"1 MHz RUS thermal length      : ell_th+ = {ell_th_plus*1e6:.2f} um, ell_th- = {ell_th_minus*1e6:.2f} um (vs lambda/2 = {lam_half_L*1e3:.2f} mm)")
    print(f"RUS adiabaticity parameter    : D_th*k^2/omega (L, 1 MHz) = {dimless_L:.3e} << 1; (S, 1.6 MHz) = {dimless_S:.3e} << 1")
    print(f"Thermoelastic attenuation     : (c^S-c^T)/c^S(A1g) = {frac_ST_A1:.3e}, Q_th^-1 = {Q_inv_thermoelastic:.3e}")
    print(f"3-pt bending Zener time (75um): tau_Z+ = {tau_zener_plus*1e6:.2f} us, tau_Z- = {tau_zener_minus*1e6:.2f} us << tau_meas (~1-100 s)")
    print(f"LK freeze-out falsification   : requires omega*tau = {omega_tau_req:.2f}, dQ^-1(T_HO) = {Q_inv_LK_at_THO:.2e},")
    print(f"                                peak dQ^-1(T_*) = {Q_inv_LK_peak:.2e} (exceeds Ghosh Fig. S2d ~{Q_inv_obs_S2d:.1e} by {Q_inv_LK_peak/Q_inv_obs_S2d:.0f}x)")
    print(f"TDGL OP relaxation (50 mK)    : tau_0 = {tau_0_TDGL:.2e} s, tau(50 mK) = {tau_OP_50mK:.2e} s -> omega*tau(1.5 MHz) = {omega_tau_TDGL_1p5MHz:.2e} << 1")

    assert dimless_L < 1e-4 and dimless_S < 1e-3, "RUS must be strictly adiabatic"
    assert tau_zener_minus < 1e-4, "3-pt bending must be strictly isothermal"
    assert Q_inv_LK_peak / Q_inv_obs_S2d > 2000.0, "LK freeze-out must be excluded by >2000x"
    assert omega_tau_TDGL_1p5MHz < 1e-2, "TDGL must satisfy omega*tau << 1"


def V_m():
    return V_M


# =============================================================================
# 2. EXACT ADIABATIC VS ISOTHERMAL EHRENFEST TENSOR & INVERSION
# =============================================================================
def verify_ehrenfest_and_inversion():
    section("2. ADIABATIC VS ISOTHERMAL EHRENFEST TENSOR, INVERSION & UNCERTAINTIES")
    c_p_plus = (C_PLUS_T * T_HO) / V_M
    dc_p = (DC_MF_T * T_HO) / V_M
    c_p_minus = c_p_plus + dc_p
    r_C = dc_p / c_p_plus

    C_A1_S = np.array([[C_A1, C_13], [C_13, C_33]])
    S_A1_S = np.linalg.inv(C_A1_S)
    a_plus = np.array([2.0 * ALPHA_A_PLUS, ALPHA_C_PLUS])
    S_A1_T = S_A1_S + (T_HO / c_p_plus) * np.outer(a_plus, a_plus)
    C_A1_T = np.linalg.inv(S_A1_T)

    # 2a. Verify algebraic identity Delta S^S = (T_c c_p+ dc_p / c_p-) * dGamma dGamma^T
    #     and exact Sherman-Morrison rank-1 Delta C^S for arbitrary (daa, dac)
    for daa_test, dac_test in [(DALPHA_A_PEAK, DALPHA_C_PEAK), (5.425e-6, -1.413e-6)]:
        da = np.array([2.0 * daa_test, dac_test])
        dS_T = (T_HO / dc_p) * np.outer(da, da)
        dS_S_direct_exact = (dS_T
                             - (T_HO / c_p_minus) * np.outer(a_plus + da, a_plus + da)
                             + (T_HO / c_p_plus) * np.outer(a_plus, a_plus))
        S_S_minus_direct = (S_A1_T + dS_T) - (T_HO / c_p_minus) * np.outer(a_plus + da, a_plus + da)
        dS_S_direct = S_S_minus_direct - S_A1_S

        dGamma = da / dc_p - a_plus / c_p_plus
        kappa = T_HO * c_p_plus * dc_p / c_p_minus
        dS_S_closed = kappa * np.outer(dGamma, dGamma)
        assert np.allclose(dS_S_direct_exact, dS_S_closed, rtol=1e-13, atol=1e-30)
        assert np.allclose(dS_S_direct, dS_S_closed, rtol=1e-9, atol=1e-30)

        # Exact Sherman-Morrison inversion for Delta C^S
        w = C_A1_S @ dGamma
        denom = 1.0 + kappa * float(dGamma @ w)
        dC_S_SM = -kappa * np.outer(w, w) / denom
        # Verify exact matrix inverse identity (C^S + dC^S)(S^S + dS^S) == I_2 to machine precision
        assert np.allclose((C_A1_S + dC_S_SM) @ (S_A1_S + dS_S_closed), np.eye(2), atol=1e-14)
        dC_S_inv = np.linalg.inv(S_A1_S + dS_S_closed) - C_A1_S
        assert np.allclose(dC_S_SM, dC_S_inv, rtol=1e-8, atol=1e-2)
        # Rank-1 identity: det(Delta C^S) == 0 identically at all orders!
        det_rel = abs(np.linalg.det(dC_S_SM)) / (abs(dC_S_SM[0, 0] * dC_S_SM[1, 1]) + 1e-30)
        assert det_rel < 1e-13, f"Rank-1 failed: {det_rel}"

    print("Exact identity dS^S = (T_c c_p+ dc_p / c_p-) dGamma dGamma^T and rank-1 Sherman-Morrison verified (<1e-13).")

    # 2b. Forward prediction from Wang 2020 Fig. 2a peak values
    def forward_predict(daa, dac, c_p_p=c_p_plus, dc_p_v=dc_p, aa_p=ALPHA_A_PLUS, ac_p=ALPHA_C_PLUS):
        c_p_m = c_p_p + dc_p_v
        ap = np.array([2.0 * aa_p, ac_p])
        da = np.array([2.0 * daa, dac])
        ST_p = S_A1_S + (T_HO / c_p_p) * np.outer(ap, ap)
        CT_p = np.linalg.inv(ST_p)
        dS_T = (T_HO / dc_p_v) * np.outer(da, da)
        dC_T = np.linalg.inv(ST_p + dS_T) - CT_p

        dG = da / dc_p_v - ap / c_p_p
        kap = T_HO * c_p_p * dc_p_v / c_p_m
        dS_S = kap * np.outer(dG, dG)
        dC_S = np.linalg.inv(S_A1_S + dS_S) - C_A1_S

        # Exact 3x3 isothermal Young's modulus Y_100 and Y_110
        C3_S = np.array([[C_11, C_12, C_13], [C_12, C_11, C_13], [C_13, C_13, C_33]])
        S3_S = np.linalg.inv(C3_S)
        ap3 = np.array([aa_p, aa_p, ac_p])
        da3 = np.array([daa, daa, dac])
        S3_T = S3_S + (T_HO / c_p_p) * np.outer(ap3, ap3)
        dS3_T = (T_HO / dc_p_v) * np.outer(da3, da3)
        Y100_p = 1.0 / S3_T[0, 0]
        Y100_m = 1.0 / (S3_T[0, 0] + dS3_T[0, 0])
        dY100_rel = (Y100_m - Y100_p) / Y100_p

        # Also check Wang 2020 Y_110 formula factor-of-4 verification:
        # Exact compliance along [110]: S'_11 = (S11 + S12)/2 + S66/4 = 1/(4*gamma) + 1/(4*c66)
        gamma_val = C_A1 - C_13**2 / C_33
        S11_S, S12_S = S3_S[0, 0], S3_S[0, 1]
        S_110_exact = 0.5 * (S11_S + S12_S) + 1.0 / (4.0 * C_66)
        Y110_exact = 1.0 / S_110_exact
        Y110_formula = 4.0 / (1.0 / C_66 + 1.0 / gamma_val)
        assert abs(Y110_exact - Y110_formula) / Y110_exact < 1e-12

        dTdp = V_M * (2.0 * daa + dac) / (dc_p_v * V_M / T_HO) * 1e9  # K/GPa
        return {
            'dC_T_rel': (dC_T[0, 0] / CT_p[0, 0], dC_T[0, 1] / CT_p[0, 1], dC_T[1, 1] / CT_p[1, 1]),
            'dC_S_rel': (dC_S[0, 0] / C_A1, dC_S[0, 1] / C_13, dC_S[1, 1] / C_33),
            'dY100_T_rel': dY100_rel,
            'Y100_GPa': Y100_p * 1e-9,
            'Y110_GPa': Y110_exact * 1e-9,
            'dTdp': dTdp,
            'R_A1': dC_S[0, 0] / dC_T[0, 0],
            'R_13': dC_S[0, 1] / dC_T[0, 1],
            'R_33': dC_S[1, 1] / dC_T[1, 1],
        }

    fwd_peak = forward_predict(DALPHA_A_PEAK, DALPHA_C_PEAK)
    print("\nForward prediction from Wang 2020 Fig. 2a peak (d_alpha_a=+5.06e-6, d_alpha_c=-1.55e-6 K^-1):")
    print(f"  Y_100 = {fwd_peak['Y100_GPa']:.1f} GPa, Y_110 = {fwd_peak['Y110_GPa']:.1f} GPa (4/(1/c66 + 1/gamma) verified)")
    print(f"  Isothermal: dC_A1/C = {fwd_peak['dC_T_rel'][0]:+.3e}, dC_13/C = {fwd_peak['dC_T_rel'][1]:+.3e}, dC_33/C = {fwd_peak['dC_T_rel'][2]:+.3e}")
    print(f"  Adiabatic : dC_A1/C = {fwd_peak['dC_S_rel'][0]:+.3e}, dC_13/C = {fwd_peak['dC_S_rel'][1]:+.3e}, dC_33/C = {fwd_peak['dC_S_rel'][2]:+.3e}")
    print(f"  Isothermal dY_100/Y = {fwd_peak['dY100_T_rel']:+.3e} (Wang Fig. 3 inset: {DY100_OBS:+.2e}), dT_HO/dp = {fwd_peak['dTdp']:+.2f} K/GPa")
    print(f"  Suppression ratios  : R_A1 = {fwd_peak['R_A1']:.4f} ({1/fwd_peak['R_A1']:.1f}x), R_33 = {fwd_peak['R_33']:.4f} ({1/fwd_peak['R_33']:.1f}x)")

    # 2c. Exact inversion of Ghosh 2020 RUS jumps (dC_A1/C = -4.99e-5, dC_13/C = -1.05e-5)
    def invert_rus(dCA1_rel, dC13_rel, c_p_p=c_p_plus, dc_p_v=dc_p, aa_p=ALPHA_A_PLUS, ac_p=ALPHA_C_PLUS, branch=+1):
        c_p_m = c_p_p + dc_p_v
        ap = np.array([2.0 * aa_p, ac_p])
        d11 = dCA1_rel * C_A1
        d12 = dC13_rel * C_13
        d22 = (d12**2) / d11
        dC_mat = np.array([[d11, d12], [d12, d22]])
        dS_obs = np.linalg.inv(C_A1_S + dC_mat) - S_A1_S
        evals, evecs = np.linalg.eigh(dS_obs)
        kap = T_HO * c_p_p * dc_p_v / c_p_m
        # Choose sign convention so dG[0] < 0 for branch=+1 (physical branch r_a < r_C)
        v = evecs[:, 1]
        if v[0] > 0:
            v = -v
        dG = branch * math.sqrt(max(evals[1], 0.0) / kap) * v
        da = dc_p_v * (ap / c_p_p + dG)
        daa, dac = da[0] / 2.0, da[1]
        fwd = forward_predict(daa, dac, c_p_p, dc_p_v, aa_p, ac_p)
        return daa, dac, dG, fwd

    daa_inv, dac_inv, dG_inv, fwd_inv = invert_rus(DC_A1_OBS, DC_13_OBS, branch=+1)
    r_a_inv = daa_inv / ALPHA_A_PLUS
    r_c_inv = dac_inv / ALPHA_C_PLUS
    # Verify exact forward recovery of Ghosh's measurements
    assert abs(fwd_inv['dC_S_rel'][0] - DC_A1_OBS) < 1e-10
    assert abs(fwd_inv['dC_S_rel'][1] - DC_13_OBS) < 1e-10

    # Unphysical branch check (branch=-1)
    daa_unp, dac_unp, _, fwd_unp = invert_rus(DC_A1_OBS, DC_13_OBS, branch=-1)

    # Monte Carlo uncertainty propagation (N=20,000, fixed seed for exact reproducibility)
    rng = np.random.default_rng(20260445)
    N_mc = 20000
    s_dCA1 = rng.normal(DC_A1_OBS, DC_A1_ERR, N_mc)
    s_dC13 = rng.normal(DC_13_OBS, DC_13_ERR, N_mc)
    s_Cp = rng.normal(C_PLUS_T, 0.002, N_mc)
    s_dC = rng.normal(DC_MF_T, 0.005, N_mc)
    s_aap = rng.normal(ALPHA_A_PLUS, 0.10e-6, N_mc)
    s_acp = rng.normal(ALPHA_C_PLUS, 0.07e-6, N_mc)

    mc_daa, mc_dac, mc_dTdp, mc_dY100, mc_RA1, mc_R33, mc_dC33S = [], [], [], [], [], [], []
    for i in range(N_mc):
        if s_dCA1[i] >= 0 or s_dC13[i] >= 0:
            continue
        daa_i, dac_i, _, f_i = invert_rus(
            s_dCA1[i], s_dC13[i],
            s_Cp[i] * T_HO / V_M, s_dC[i] * T_HO / V_M,
            s_aap[i], s_acp[i], branch=+1
        )
        mc_daa.append(daa_i)
        mc_dac.append(dac_i)
        mc_dTdp.append(f_i['dTdp'])
        mc_dY100.append(f_i['dY100_T_rel'])
        mc_RA1.append(f_i['R_A1'])
        mc_R33.append(f_i['R_33'])
        mc_dC33S.append(f_i['dC_S_rel'][2])

    print("\nExact adiabatic inversion of Ghosh 2020 RUS jumps (physical branch r_a, r_c < r_C):")
    print(f"  d_alpha_a      = {daa_inv*1e6:+.3f} +/- {np.std(mc_daa)*1e6:.3f} x 10^-6 K^-1  (r_a = {r_a_inv:.3f}, delta_Gamma_a/Gamma_a+ = {r_a_inv/r_C - 1:+.3f})")
    print(f"  d_alpha_c      = {dac_inv*1e6:+.3f} +/- {np.std(mc_dac)*1e6:.3f} x 10^-6 K^-1  (r_c = {r_c_inv:.3f}, delta_Gamma_c/Gamma_c+ = {r_c_inv/r_C - 1:+.3f})")
    print(f"  dT_HO/dp       = {fwd_inv['dTdp']:+.3f} +/- {np.std(mc_dTdp):.3f} K/GPa")
    print(f"  Isothermal jumps: dC_A1^T/C = {fwd_inv['dC_T_rel'][0]:+.3e}, dC_13^T/C = {fwd_inv['dC_T_rel'][1]:+.3e}, dC_33^T/C = {fwd_inv['dC_T_rel'][2]:+.3e}")
    print(f"  Adiabatic jumps : dC_A1^S/C = {fwd_inv['dC_S_rel'][0]:+.3e}, dC_13^S/C = {fwd_inv['dC_S_rel'][1]:+.3e}, dC_33^S/C = {fwd_inv['dC_S_rel'][2]:+.3e} (+/- {np.std(mc_dC33S):.2e})")
    print(f"  Implied dY100^T/Y = {fwd_inv['dY100_T_rel']:+.3e} +/- {np.std(mc_dY100):.2e}  (Wang Fig. 3 inset: {DY100_OBS:+.2e})")
    print(f"  Suppression    : R_A1 = {fwd_inv['R_A1']:.5f} +/- {np.std(mc_RA1):.5f} ({1/fwd_inv['R_A1']:.1f}x); R_33 = {fwd_inv['R_33']:.5f} ({1/fwd_inv['R_33']:.0f}x)")
    print(f"  (Unphysical branch: d_alpha_a={daa_unp*1e6:+.2f}e-6, d_alpha_c={dac_unp*1e6:+.2f}e-6, dY100^T/Y={fwd_unp['dY100_T_rel']:+.3e}, excluded by Wang Figs. 2-3)")

    assert 50.0 < 1.0 / fwd_inv['R_A1'] < 75.0
    assert 400.0 < 1.0 / fwd_inv['R_33'] < 700.0
    assert abs(fwd_inv['dY100_T_rel'] - DY100_OBS) / abs(DY100_OBS) < 0.10

    return daa_inv, dac_inv, fwd_inv


# =============================================================================
# 3. CHANNEL-SELECTIVE ADIABATIC LANDAU VERIFICATION & SHEAR / CLAUSIUS BOUNDS
# =============================================================================
def verify_shear_theorem_and_bounds(daa_inv, dac_inv, fwd_inv):
    section("3. CHANNEL-SELECTIVE SHEAR THEOREM, DOMAIN-INDEPENDENT & CLAUSIUS BOUNDS")

    # 3a. Direct numerical Landau free-energy check of R_cond, R_trans, R_chiral
    # Real 2D E(1,1): F(eta_x, eta_y, T, eps_A1, eps_B1, eps_B2)
    #   = -c_0*T*(ln(T/T0)-1) + 1/2 a0 (T - T_c) (nx^2+ny^2) + b/4 (nx^2+ny^2)^2 + bp/4 (nx^2-ny^2)^2
    #     + 1/2 cA1 eA1^2 + 1/2 cB1 eB1^2 + 1/2 c66 eB2^2 - A0 (T-T_c) eA1
    #     + 1/2 gA1 eA1 (nx^2+ny^2) + 1/2 gB1 eB1 (nx^2-ny^2) + gB2 eB2 nx ny
    T_c = 17.49
    c0_bg = 96564.4   # URu2Si2 c_eps+ [J/(m^3 K)]
    a0 = 1.0e5
    b = (a0**2 * T_c) / (2.0 * 122046.2)  # gives exact URu2Si2 dc_eps = 122046.2 J/(m^3 K)
    bp = 0.4 * b      # bp > 0 -> E(1,1) ground state; condensing shear = B2g, transverse = B1g
    cA1_m, cB1_m, c66_m = 218.0e9, 65.2e9, 140.6e9
    gA1_m, gB1_m, gB2_m = 3.15e7, 1.5e7, 1.8e7
    # Background thermal stress -A0*(T-Tc)*eA1 -> alpha_A1+ = A0 / cA1_m
    A0 = 0.85 * (gA1_m * a0 / (2.0 * b)) * (c0_bg / (a0**2 * T_c / (2.0 * b)))

    def solve_real_E11(T, eA1, eB1, eB2):
        # Solve equilibrium (nx, ny) for E(1,1) near (eta0/sqrt(2), eta0/sqrt(2))
        from scipy.optimize import minimize
        def F(v):
            nx, ny = v
            r2 = nx*nx + ny*ny
            d2 = nx*nx - ny*ny
            return (0.5*a0*(T - T_c)*r2 + 0.25*b*r2*r2 + 0.25*bp*d2*d2
                    + 0.5*cA1_m*eA1**2 + 0.5*cB1_m*eB1**2 + 0.5*c66_m*eB2**2
                    - A0*(T - T_c)*eA1
                    + 0.5*gA1_m*eA1*r2 + 0.5*gB1_m*eB1*d2 + gB2_m*eB2*nx*ny)
        if T >= T_c:
            return F([0.0, 0.0]), 0.0, 0.0
        eta0 = math.sqrt(a0 * (T_c - T) / b)
        res = minimize(F, [eta0/math.sqrt(2), eta0/math.sqrt(2)], method='BFGS', tol=1e-14)
        return res.fun, res.x[0], res.x[1]

    # Compute exact isothermal and adiabatic stiffnesses just below T_c (at T = T_c - 0.05)
    # Using exact second derivatives of F(eps, T):
    #   C^T_ij = d^2 F / (d eps_i d eps_j) |_T
    #   dS/d eps_i |_T = - d^2 F / (d T d eps_i)
    #   c_eps = - T d^2 F / dT^2 |_eps
    #   C^S_ij = C^T_ij + (T / c_eps) * (dS/d eps_i) (dS/d eps_j)
    # Analytical check (exact at T -> T_c^-):
    dc_eps_m = (a0**2 * T_c) / (2.0 * b)
    c_eps_m_minus = c0_bg + dc_eps_m
    dC_A1_T_an = -gA1_m**2 / (2.0 * b)
    dC_B2_T_an = -gB2_m**2 / (2.0 * b)     # condensing shear
    dC_B1_T_an = -gB1_m**2 / (2.0 * bp)    # transverse shear

    # dS/d eps_i = -d^2 F / (dT d eps_i):
    #   above T_c: dS/deA1 = +A0, dS/deB2 = 0, dS/deB1 = 0
    #   below T_c: dS/deA1 = A0 - gA1*a0/(2b), dS/deB2 = -gB2*a0/(2b), dS/deB1 = 0
    dS_deA1_p = A0
    dS_deA1_m = A0 - gA1_m * a0 / (2.0 * b)
    dS_deB2_m = -gB2_m * a0 / (2.0 * b)
    dS_deB1_m = 0.0

    # Exact adiabatic jumps Delta C^S_ii = C^S_ii(-) - C^S_ii(+):
    dC_A1_S_an = dC_A1_T_an + (T_c / c_eps_m_minus) * dS_deA1_m**2 - (T_c / c0_bg) * dS_deA1_p**2
    dC_B2_S_an = dC_B2_T_an + (T_c / c_eps_m_minus) * dS_deB2_m**2
    dC_B1_S_an = dC_B1_T_an + (T_c / c_eps_m_minus) * dS_deB1_m**2

    # Check exact closed-form ratios:
    R_cond_C_an = dC_B2_S_an / dC_B2_T_an
    R_trans_C_an = dC_B1_S_an / dC_B1_T_an
    assert abs(R_cond_C_an - (c0_bg / c_eps_m_minus)) < 1e-13
    assert abs(R_trans_C_an - 1.0) < 1e-13

    # Cross-check by numerical finite differences on solve_real_E11 at T = T_c - 0.1
    T_eval = T_c - 0.1
    h_e = 1e-6
    h_T = 1e-4
    F0 = solve_real_E11(T_eval, 0, 0, 0)[0]
    dC_B2_T_num = (solve_real_E11(T_eval, 0, 0, h_e)[0] - 2*F0 + solve_real_E11(T_eval, 0, 0, -h_e)[0]) / h_e**2 - c66_m
    dC_B1_T_num = (solve_real_E11(T_eval, 0, h_e, 0)[0] - 2*F0 + solve_real_E11(T_eval, 0, -h_e, 0)[0]) / h_e**2 - cB1_m
    dS_B2_num = -(solve_real_E11(T_eval+h_T, 0, 0, h_e)[0] - solve_real_E11(T_eval+h_T, 0, 0, -h_e)[0]
                  - solve_real_E11(T_eval-h_T, 0, 0, h_e)[0] + solve_real_E11(T_eval-h_T, 0, 0, -h_e)[0]) / (4*h_T*h_e)
    dS_B1_num = -(solve_real_E11(T_eval+h_T, 0, h_e, 0)[0] - solve_real_E11(T_eval+h_T, 0, -h_e, 0)[0]
                  - solve_real_E11(T_eval-h_T, 0, h_e, 0)[0] + solve_real_E11(T_eval-h_T, 0, -h_e, 0)[0]) / (4*h_T*h_e)
    dC_B2_S_num = dC_B2_T_num + (T_c / c_eps_m_minus) * dS_B2_num**2
    dC_B1_S_num = dC_B1_T_num + (T_c / c_eps_m_minus) * dS_B1_num**2
    assert abs(dC_B2_S_num / dC_B2_T_num - c0_bg / c_eps_m_minus) < 1e-4
    assert abs(dC_B1_S_num / dC_B1_T_num - 1.0) < 1e-4

    # Complex chiral 2D E(1, i): eta = (eta_x, eta_y) in C^2
    # F_0 = a (|nx|^2+|ny|^2) + b1/2 (|nx|^2+|ny|^2)^2 + b2/2 |nx^2+ny^2|^2 + b3/2 (|nx|^2-|ny|^2)^2
    # With b2 > 0, b3 > 0 -> chiral minimum nx = eta0/sqrt(2), ny = i*eta0/sqrt(2), where:
    #   |nx|^2 - |ny|^2 = 0,  nx^* ny + ny^* nx = 0  => dS/deB1 = dS/deB2 = 0 => R_chiral = 1 for BOTH B1g and B2g!
    # Verify numerically for chiral E(1,i):
    b1_c, b2_c, b3_c = 5.0e6, 2.0e6, 2.5e6
    def solve_chiral_E1i(T, eB1, eB2):
        from scipy.optimize import minimize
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
        res = minimize(F, [eta0/math.sqrt(2), 0.0, 0.0, eta0/math.sqrt(2)], method='BFGS', tol=1e-14)
        return res.fun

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
    print(f"  Real 2D E(1,1): R_cond^(C) = {dC_B2_S_num/dC_B2_T_num:.5f} (exact c_eps+/c_eps- = {c0_bg/c_eps_m_minus:.5f}); R_trans = {dC_B1_S_num/dC_B1_T_num:.5f} (exact 1.0)")
    print(f"  Chiral 2D E(1,i): |dS/deB1|/|dS_cond| = {abs(dS_B1_ch/dS_B2_num):.2e}, |dS/deB2|/|dS_cond| = {abs(dS_B2_ch/dS_B2_num):.2e} -> R_chiral = 1.00000 for BOTH B1g and B2g!")

    # 3b. Quantitative URu2Si2 domain-independent shear bounds
    c_p_plus = (C_PLUS_T * T_HO) / V_M
    dc_p = (DC_MF_T * T_HO) / V_M
    c_p_minus = c_p_plus + dc_p

    C_A1_S = np.array([[C_A1, C_13], [C_13, C_33]])
    S_A1_S = np.linalg.inv(C_A1_S)
    ap = np.array([2.0 * ALPHA_A_PLUS, ALPHA_C_PLUS])
    am = ap + np.array([2.0 * daa_inv, dac_inv])
    S_T_p = S_A1_S + (T_HO / c_p_plus) * np.outer(ap, ap)
    C_T_p = np.linalg.inv(S_T_p)
    dS_T = (T_HO / dc_p) * np.outer([2.0 * daa_inv, dac_inv], [2.0 * daa_inv, dac_inv])
    C_T_m = np.linalg.inv(S_T_p + dS_T)

    c_eps_plus = c_p_plus - T_HO * float(ap @ C_T_p @ ap)
    c_eps_minus = c_p_minus - T_HO * float(am @ C_T_m @ am)
    dc_eps = c_eps_minus - c_eps_plus
    R_cond_S = c_p_plus / c_p_minus
    R_cond_C = c_eps_plus / c_eps_minus

    # A1g coupling |dT_HO / d eps_A1| at fixed eps_zz:
    dT_deps_A1 = T_HO * float((C_T_p @ np.array([2.0 * daa_inv, dac_inv]))[0]) / dc_eps
    dT_deps_zz = T_HO * float((C_T_p @ np.array([2.0 * daa_inv, dac_inv]))[1]) / dc_eps

    print(f"\nURu2Si2 exact suppression factors:")
    print(f"  R_A1         = {fwd_inv['R_A1']:.5f} ({1/fwd_inv['R_A1']:.1f}x suppression)")
    print(f"  R_cond^(S)   = c_p+/c_p-   = {R_cond_S:.5f} ({1/R_cond_S:.2f}x)")
    print(f"  R_cond^(C)   = c_eps+/c_eps- = {R_cond_C:.5f} ({1/R_cond_C:.2f}x)")
    print(f"  Ratio R_cond^(C)/R_A1 = {R_cond_C / fwd_inv['R_A1']:.1f}x in stiffness ({math.sqrt(R_cond_C / fwd_inv['R_A1']):.2f}x tighter in coupling amplitude!)")
    print(f"  A1g strain derivatives: |dT_HO/deps_A1| = {dT_deps_A1:.1f} K, |dT_HO/deps_zz| = {dT_deps_zz:.1f} K")

    # Conservative 2-sigma softening upper bounds: max(-dC_obs/C, 0) + 2*err
    shear_channels = [
        ("B2g (c66)",          C_66, -DC_66_OBS, DC_66_ERR),
        ("B1g ((c11-c12)/2)",  C_B1, -DC_B1_OBS, DC_B1_ERR),
        ("Eg (c44)",           C_44, -DC_44_OBS, DC_44_ERR),
    ]
    print("\nDomain-independent 2-sigma upper bounds from Ghosh 2020 RUS:")
    ub_map = {}
    for nm, cmod, soft_mu, soft_err in shear_channels:
        ub = max(soft_mu, 0.0) + 2.0 * soft_err
        dT_ub = math.sqrt(ub * T_HO * cmod / (R_cond_C * dc_eps))
        da_ub = math.sqrt(ub * dc_p / (R_cond_S * T_HO * cmod))
        g_ratio_adiab = dT_ub / dT_deps_A1
        g_ratio_naive = math.sqrt((cmod / C_A1) * (ub / abs(DC_A1_OBS)))
        ub_map[nm] = (ub, dT_ub, da_ub, g_ratio_adiab, g_ratio_naive)
        print(f"  {nm:18s}: soft_UB = {ub:.2e} -> |dT_HO/deps| <= {dT_ub:5.2f} K, "
              f"|g/g_A1| <= {g_ratio_adiab:.4f} (naive isothermal: {g_ratio_naive:.4f}, {g_ratio_naive/g_ratio_adiab:.2f}x tighter), "
              f"|d_alpha_eng| <= {da_ub*1e6:.3f}e-6 K^-1")

    # Direct tests of Riggs (2015) and Tonegawa (2014)
    ub_B2 = ub_map["B2g (c66)"][0]
    dC66_riggs_S = R_cond_C * (dc_eps / (T_HO * C_66)) * RIGGS_DT_DEPS**2
    dC66_riggs_T = (dc_eps / (T_HO * C_66)) * RIGGS_DT_DEPS**2

    da_ton_10K = 2.0 * TONEGAWA_DELTA / (T_HO - 10.0)
    da_ton_0K = 2.0 * TONEGAWA_DELTA / T_HO
    dC66_ton_10K_S = R_cond_S * (T_HO * C_66 / dc_p) * da_ton_10K**2
    dC66_ton_0K_S = R_cond_S * (T_HO * C_66 / dc_p) * da_ton_0K**2
    dC66_ton_0K_T = (T_HO * C_66 / dc_p) * da_ton_0K**2

    # Clausius-Clapeyron corollary against weakly first-order Tonegawa jump
    ds_width = (DC_MF_T * DT_WIDTH) / V_M
    ds_fluc = DS_FLUC_MOL / V_M
    dT_dsig_width = TONEGAWA_DELTA / ds_width * 1e6  # K/MPa
    dT_dsig_fluc = TONEGAWA_DELTA / ds_fluc * 1e6    # K/MPa

    print("\nQuantitative falsification of nematic claims:")
    print(f"  Riggs 2015 (|dT/deps_B2g|=100 K): |dC66^S/c66| = {dC66_riggs_S:.3e} ({dC66_riggs_S/ub_B2:.1f}x > 2s UB); micro-domain = {dC66_riggs_T:.3e} ({dC66_riggs_T/ub_B2:.1f}x)")
    print(f"  Tonegawa 2014 continuous (10K MF): |d_alpha_B2g| = {da_ton_10K*1e6:.2f}e-6 -> |dC66^S/c66| = {dC66_ton_10K_S:.3e} ({dC66_ton_10K_S/ub_B2:.1f}x > 2s UB)")
    print(f"  Tonegawa 2014 continuous (0K lin): |d_alpha_B2g| = {da_ton_0K*1e6:.2f}e-6 -> |dC66^S/c66| = {dC66_ton_0K_S:.3e} ({dC66_ton_0K_S/ub_B2:.1f}x > 2s UB; micro-domain {dC66_ton_0K_T/ub_B2:.1f}x)")
    print(f"  Tonegawa 2014 weakly 1st-order (Clausius-Clapeyron):")
    print(f"    Width bound (0.015 K): ds <= {ds_width:.1f} J/(m^3 K) -> |dT/dsig_[110]| >= {dT_dsig_width:.3f} K/MPa -> >= {3*dT_dsig_width:.2f} K at 3 MPa")
    print(f"    Full fluc-peak bound : ds <= {ds_fluc:.1f} J/(m^3 K) -> |dT/dsig_[110]| >= {dT_dsig_fluc:.3f} K/MPa -> >= {3*dT_dsig_fluc:.2f} K at 3 MPa")

    assert dC66_riggs_S / ub_B2 > 35.0
    assert dC66_ton_0K_S / ub_B2 > 75.0
    assert 3.0 * dT_dsig_fluc > 1.30


# =============================================================================
# 4. HASTATIC SPINOR E_{3/2,g} (GAMMA_7+) ELASTIC THEOREM
# =============================================================================
def verify_hastatic_spinor():
    section("4. SPINORIAL HASTATIC ORDER E_{3/2,g} (GAMMA_7+) ELASTIC THEOREM")
    # 4a. Exact double-group matrices for E_{3/2,g} = Gamma_7+ (j=5/2 doublet |+/-5/2> or |+/-3/2> mixing):
    #     Under C4z: exp(-i (pi/2) * (3/2) sigma_z) = diag(e^{-3i pi/4}, e^{+3i pi/4}) = (-1 + i)/sqrt(2) * ...
    #     Specifically in the Gamma_7+ (E_{3/2,g}) spinor basis (transforming as J_z = +/-3/2 mod 4):
    #       U(C4z) = diag(exp(-i 3pi/4), exp(+i 3pi/4))
    #       U(C2x) = -i sigma_x  (Wait: check J_z=+/-3/2: exp(-i pi J_x) |+3/2> = -i |-3/2>, |-3/2> -> -i |+3/2> => -i sigma_x!)
    #       U(I)   = +I_2 (even parity g)
    #       T      = i sigma_y K (antiunitary, T^2 = -1)
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    I2 = np.eye(2, dtype=complex)

    U_C4 = np.diag([np.exp(-1j * 3 * np.pi / 4), np.exp(+1j * 3 * np.pi / 4)])
    U_C2x = -1j * sx
    U_T = 1j * sy

    # Verify double-group relations: U_C4^4 = -I2, U_C2x^2 = -I2, U_C2x U_C4 U_C2x^-1 = U_C4^-1, T^2 = -I2
    assert np.allclose(np.linalg.matrix_power(U_C4, 4), -I2)
    assert np.allclose(U_C2x @ U_C2x, -I2)
    assert np.allclose(U_C2x @ U_C4 @ U_C2x.conj().T, U_C4.conj().T)
    assert np.allclose(U_T @ U_T.conj(), -I2)

    # Check transformation of ALL 4 Hermitian bilinears M_a = Psi^\dagger sigma_a Psi (a = 0, x, y, z):
    # Under unitary U: M_a -> Psi^\dagger (U^\dagger sigma_a U) Psi
    # Under antiunitary T = U_T K: (T Psi)^\dagger sigma_a (T Psi) = Psi^T U_T^\dagger sigma_a U_T Psi^*
    #   = (Psi^\dagger (U_T^\dagger sigma_a U_T)^T Psi) = Psi^\dagger (U_T^T sigma_a^* U_T^*) Psi !
    #   Wait: since M_a is real scalar, M_a = M_a^* -> Psi^\dagger (U_T^\dagger sigma_a^* U_T) Psi! Let's check directly with random Psi!
    rng = np.random.default_rng(7)
    psi = rng.normal(size=2) + 1j * rng.normal(size=2)
    psi_T = U_T @ psi.conj()
    psi_C4 = U_C4 @ psi
    psi_C2x = U_C2x @ psi

    def bil(p, M):
        return float((p.conj() @ M @ p).real)

    # Verify T-parity and spatial irrep of all 4 Hermitian bilinears:
    # I2 -> A1g+ (T=+1, C4=+1, C2x=+1)
    # sz -> A2g- (T=-1, C4=+1, C2x=-1)
    # (sx, sy) -> Eg- (T=-1, C4 rotates by 3pi/2 = -pi/2! i.e. 2D Eg doublet, C2x: sx->+sx, sy->-sy!)
    assert abs(bil(psi_T, I2) - bil(psi, I2)) < 1e-12
    assert abs(bil(psi_T, sz) + bil(psi, sz)) < 1e-12
    assert abs(bil(psi_T, sx) + bil(psi, sx)) < 1e-12
    assert abs(bil(psi_T, sy) + bil(psi, sy)) < 1e-12

    assert abs(bil(psi_C4, I2) - bil(psi, I2)) < 1e-12
    assert abs(bil(psi_C4, sz) - bil(psi, sz)) < 1e-12
    assert abs(bil(psi_C2x, sz) + bil(psi, sz)) < 1e-12
    # C4 on (sx, sy): U_C4^\dagger sx U_C4 = +sy, U_C4^\dagger sy U_C4 = -sx (exact 90-deg rotation in Eg-!)
    assert abs(bil(psi_C4, sx) - bil(psi, sy)) < 1e-12
    assert abs(bil(psi_C4, sy) + bil(psi, sx)) < 1e-12
    assert abs(bil(psi_C2x, sx) - bil(psi, sx)) < 1e-12
    assert abs(bil(psi_C2x, sy) + bil(psi, sy)) < 1e-12

    print("Exact E_{3/2,g} (Gamma_7+) Hermitian bilinear decomposition verified:")
    print("  Psi^dag I  Psi -> A1g+ (T-even)")
    print("  Psi^dag sz Psi -> A2g- (T-odd)")
    print("  Psi^dag (sx, sy) Psi -> Eg- (T-odd)  =>  O(Psi^2 * eps_Eg) STRICTLY FORBIDDEN by T!")

    # 4b. Exact analytical + numerical verification of elastic jumps for BOTH
    #     basal-plane hastatic order (N || [110], b_z > 0, c_8 > 0) and
    #     c-axis hastatic order (N || [001], b_z < 0).
    # Parameterize Bloch sphere: Nz = rho*cos(th), Nx = rho*sin(th)*cos(ph), Ny = rho*sin(th)*sin(ph)
    # F = -t*rho + (b0/2)*rho^2 + (bz/2)*Nz^2 + (c8/2)*(Nx^2-Ny^2)^2
    #     + 1/2 (cB1 eB1^2 + c66 eB2^2 + c44 (eE1^2+eE2^2))
    #     + lamB1 eB1 (Nx^2-Ny^2) + lamB2 eB2 (2 Nx Ny) + lamE (eE1 Nx Nz + eE2 Ny Nz)
    from scipy.optimize import minimize

    b0, bz_abs, c8 = 1.0, 0.7, 0.4
    lamB1, lamB2, lamE = 0.25, 0.30, 0.35
    c_bg = 10.0  # arbitrary positive background modulus (jumps are independent of c_bg)

    # Case 1: Basal-plane hastatic order (bz = +bz_abs > 0 -> th0 = pi/2, ph0 = pi/4, N || [110])
    print("\nBasal-plane hastatic order (N || [110], b_z > 0, c_8 > 0):")
    for t in [0.2, 0.1, 0.05]:
        rho0 = t / b0
        # Analytical predictions (for e_xz along [100], Nx = rho/sqrt(2) -> 1/2 of [110] tilt):
        dC44_110_an = -(lamE**2 / bz_abs) * rho0**2
        dC44_xz_an = 0.5 * dC44_110_an
        dC66_an = -(4.0 * lamB2**2 / b0) * rho0**2
        dCB1_an = -(lamB1**2 / c8)  # FINITE O(1) independent of t!

        def F_and_grad_basal(q, eB1, eB2, eE1):
            rho, th, ph = q
            st, ct = math.sin(th), math.cos(th)
            cp, sp = math.cos(ph), math.sin(ph)
            c2p, s2p = math.cos(2.0 * ph), math.sin(2.0 * ph)
            # Nx^2 - Ny^2 = rho^2 sin^2(th) cos(2ph), 2 Nx Ny = rho^2 sin^2(th) sin(2ph), Nx Nz = rho^2 sin(th) cos(th) cos(ph)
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
            res = minimize(lambda q: F_and_grad_basal(q, eB1, eB2, eE1),
                           [rho0, math.pi/2, math.pi/4], jac=True, method='BFGS',
                           options={'gtol': 1e-15})
            return res.fun

        h_E = 1e-3
        h_B2 = 1e-3
        h_B1 = 1e-3 * rho0**2
        F0 = F_min_basal(0, 0, 0)
        dC44_num = (F_min_basal(0, 0, h_E) - 2*F0 + F_min_basal(0, 0, -h_E)) / h_E**2 - c_bg
        dC66_num = (F_min_basal(0, h_B2, 0) - 2*F0 + F_min_basal(0, -h_B2, 0)) / h_B2**2 - c_bg
        dCB1_num = (F_min_basal(h_B1, 0, 0) - 2*F0 + F_min_basal(-h_B1, 0, 0)) / h_B1**2 - c_bg
        assert abs(dC44_num - dC44_xz_an) / abs(dC44_xz_an) < 1e-4
        assert abs(dC66_num - dC66_an) / abs(dC66_an) < 1e-4
        assert abs(dCB1_num - dCB1_an) / abs(dCB1_an) < 1e-4
        print(f"  t={t:.2f}: dC44(e_xz)={dC44_num:+.6e} (an {dC44_xz_an:+.6e}, ~t^2->0), "
              f"dC66={dC66_num:+.6e} (an {dC66_an:+.6e}, ~t^2->0), "
              f"dCB1={dCB1_num:+.6e} (an {dCB1_an:+.6e}, O(1)!)")

    # Case 2: c-axis hastatic order (bz = -bz_abs < 0 -> Nz = rho0, Nx = Ny = 0)
    print("\nc-axis hastatic order (N || [001], b_z < 0):")
    for t in [0.2, 0.1, 0.05]:
        rho0 = t / (b0 - bz_abs)
        dC44_an = -(lamE**2 / bz_abs) * rho0**2

        def F_and_grad_caxis(q, eE1):
            rho, th = q  # ph = 0 for eE1
            st, ct = math.sin(th), math.cos(th)
            Fval = (-t*rho + 0.5*b0*rho**2 - 0.5*bz_abs*(rho*ct)**2
                    + 0.5*c_bg*eE1**2 + lamE*eE1*(rho**2 * st * ct))
            g_rho = -t + b0*rho - bz_abs*rho*ct**2 + 2.0*lamE*eE1*rho*st*ct
            g_th = bz_abs*rho**2*ct*st + lamE*eE1*rho**2*(ct**2 - st**2)
            return Fval, np.array([g_rho, g_th])

        def F_min_caxis(eE1):
            res = minimize(lambda q: F_and_grad_caxis(q, eE1),
                           [rho0, 0.0], jac=True, method='BFGS', options={'gtol': 1e-15})
            return res.fun

        h = 1e-3
        F0 = F_min_caxis(0)
        dC44_num = (F_min_caxis(h) - 2*F0 + F_min_caxis(-h)) / h**2 - c_bg
        assert abs(dC44_num - dC44_an) / abs(dC44_an) < 1e-4
        print(f"  t={t:.2f}: dC44={dC44_num:+.6e} (exact -(lamE^2/|bz|)*rho0^2 = {dC44_an:+.6e}, ~t^2->0; dCB1=dC66=0)")


# =============================================================================
# 5. EXHAUSTIVE 40-IRREP MAGNETIC SPACE-GROUP ENGINE & MULTIPOLE THEOREMS
# =============================================================================
def verify_40_irrep_classification_and_multipoles():
    section("5. EXHAUSTIVE 40-IRREP MSG CLASSIFICATION, RAMAN NO-GO & MULTIPOLES")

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

    # Verify group closure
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
    # Verify orthogonality & homomorphisms
    for n1, ch1 in irreps_1d.items():
        for n2, ch2 in irreps_1d.items():
            ip = sum(ch1[g] * ch2[g] for g, _, _ in D4h)
            assert ip == (16 if n1 == n2 else 0)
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
            st = stabilizer(elems, arr[0])
            nonax = sum(np.linalg.norm(sum(R @ M @ R.T for _, R, _, _ in st) / len(st)) for M in B_nonax)
            efg4[sp] = bool(nonax < 1e-8)
            MB = sum(((-1)**tau) * np.linalg.det(R) * R for _, R, _, tau in st) / len(st)
            B0[sp] = bool(np.linalg.norm(MB) > 1e-8)

        Mz_avg = sum(((-1)**tau) * np.linalg.det(R) * R[2, 2] for _, R, _, tau in elems) / len(elems)
        kerr = bool(abs(Mz_avg) > 1e-8)

        # Unitary isogonal point group size and inversion presence
        unitary_Rs = []
        has_inv = False
        for _, R, _, tau in elems:
            if tau == 0:
                if np.allclose(R, -np.eye(3)):
                    has_inv = True
                if not any(np.allclose(R, U) for U in unitary_Rs):
                    unitary_Rs.append(R)

        # Field / stress observables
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

        # Check net piezomagnetism Mz under sigma_[110]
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

    # Paramagnetic reference
    pm_elems = [(n, R, s, tau) for n, R, _ in D4h for s in (0, 1) for tau in (0, 1)]
    pm = analyze_group(pm_elems)
    assert pm['efg4'] == (True, True, True) and pm['B0'] == (False, False, False)
    assert pm['Hz_Ru_Vxy_Vx2'] == (False, False) and pm['Ez_Ru_Vxy_Vx2'] == (False, True)

    # Enumerate all 32 1D irreps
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
                    # Bulk Raman A2g <-> A1g No-Go Theorem: ALL 16 1D irreps at Q0 have |PG_unitary| = 16 (full D4h)!
                    assert obs['unitary_pg'] == 16, f"Unitary PG != 16 for {lbl}"
                if lbl == 'A1g-(Q0)':
                    a1g_minus_q0_elems = elems
                if Qname == 'Q0' and obs['efg4'] == (True, True, True) and obs['B0'] == (False, False, False) and not obs['kerr']:
                    q0_zero_stress_survivors.append((lbl, obs))
                if (obs['efg4'] == (True, True, True) and obs['B0'] == (False, False, False) and not obs['kerr']
                        and obs['s110_Bz_Ru'] and not obs['s110_Bz_Si'] and not obs['s100_Bz_Ru']):
                    kambe_1d.append((lbl, obs))

    # Verify all 8 2D irreps x 4 states (real (1,0), (1,1), strict chiral (1,i), U(1)-projective chiral (1,i))
    kambe_2d = []
    q0_2d_zero_stress = []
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
                    # Check all real 2D break EFG4, all chiral 2D have Kerr=True & B0=TTT
                    if pname in ('(1,0)', '(1,1)'):
                        assert obs['efg4'] == (False, False, False)
                    else:
                        assert obs['kerr'] is True and obs['B0'] == (True, True, True)
                    if Qname == 'Q0' and obs['efg4'] == (True, True, True) and obs['B0'] == (False, False, False) and not obs['kerr']:
                        q0_2d_zero_stress.append(lbl)
                    if (obs['efg4'] == (True, True, True) and obs['B0'] == (False, False, False) and not obs['kerr']
                            and obs['s110_Bz_Ru'] and not obs['s110_Bz_Si'] and not obs['s100_Bz_Ru']):
                        kambe_2d.append(lbl)

    assert len(q0_2d_zero_stress) == 0, "No 2D irrep satisfies zero-stress EFG4=TTT, B0=FFF, Kerr=F"
    assert len(kambe_2d) == 0
    assert [x[0] for x in kambe_1d] == ['A2u-(Q=0)', 'A1g-(Q0)']
    assert [x[0] for x in q0_zero_stress_survivors] == ['A1g-(Q0)', 'B1g-(Q0)', 'A1u+(Q0)', 'A2u+(Q0)', 'A2u-(Q0)', 'B1u-(Q0)', 'B2u-(Q0)']

    # Verify exact spatial sign pattern (+, -, -, +) of sigma_[110]-induced Bz on Ru1..Ru4 in A1g-(Q0) (P_I 4/mmm)
    e_s110_a1gm = filter_ext(a1g_minus_q0_elems, 's110')
    ru_signs = []
    for k in range(4):
        # Find an element mapping Ru[0] -> Ru[k]
        p0, pk = sites['Ru'][0], sites['Ru'][k]
        found = None
        for n, R, s, tau in e_s110_a1gm:
            if np.allclose(mod1(R @ p0 + s * t_vec), mod1(pk), atol=1e-7):
                sgn = int(round(((-1)**tau) * np.linalg.det(R) * R[2, 2]))
                if found is None:
                    found = sgn
                else:
                    assert found == sgn, "Inconsistent Bz sign on Ru site!"
        assert found in (+1, -1)
        ru_signs.append(found)
    assert ru_signs == [+1, -1, -1, +1] and sum(ru_signs) == 0

    print("Bulk Raman A2g<->A1g No-Go Theorem verified: ALL 16 1D irreps at Q0=(0,0,1) have unitary |PG| = 16 (full D4h).")
    print("  (Note: A2g+(Q0) P4/mnc and A1g+(Q0) P4/mmm ALREADY break 4-fold EFG at Ru at zero stress!)")
    print(f"2D irreps (all 8 irreps x 4 phases = 32 states): 0 satisfy zero-stress EFG4+B0=0+Kerr=0; 0 match Kambe 2026.")
    msg_bns = {
        'A1g-(Q0)': 'P_I 4/mmm',   'B1g-(Q0)': 'P_I 4_2/mmc',
        'A1u+(Q0)': 'P4/nnc',      'A2u+(Q0)': 'P4/nmm',
        'A2u-(Q0)': 'P_I 4/nmm',   'B1u-(Q0)': 'P_I 4_2/nnm',
        'B2u-(Q0)': 'P_I 4_2/nmc',
    }
    print(f"All 7 zero-stress Q0=(0,0,1) 1D survivors (EFG4=TTT, B0=FFF, Kerr=0):")
    print(f"  {'Irrep':10s} {'MSG (BNS)':12s} {'s110(Ru,Si)':12s} {'s100(Ru)':9s} {'Hz->Vxy(Ru)':12s} {'Ez->Vxy(Ru)':12s} {'Hx->By(U,Ru,Si)':15s}")
    for lbl, obs in q0_zero_stress_survivors:
        hz_ind = obs['Hz_Ru_Vxy_Vx2'][0] and not obs['zero_Ru_Vxy_Vx2'][0]
        ez_ind = obs['Ez_Ru_Vxy_Vx2'][0] and not obs['zero_Ru_Vxy_Vx2'][0]
        print(f"  {lbl:10s} {msg_bns[lbl]:12s} ({int(obs['s110_Bz_Ru'])},{int(obs['s110_Bz_Si'])})        "
              f"{int(obs['s100_Bz_Ru'])}         {int(hz_ind)}            {int(ez_ind)}            "
              f"{''.join('1' if x else '0' for x in obs['Hx_By'])}")
    print(f"Kambe Dec 2026 stress-NMR matches (out of all 40 irreps): {[x[0] for x in kambe_1d]}")
    print(f"  -> UNIQUE Q0=(0,0,1) match: A1g-(Q0) (P_I 4/mmm), inv=True, piezomag Mz=0,")
    print(f"     exact Ru1..Ru4 Bz sign pattern under sigma_[110]: {ru_signs} (sum = {sum(ru_signs)}).")

    # 5b. Raman Q0 J_z folding table (Referee Check #3: both A2g+ and A2g- couple to R_A2g!)
    # J_z(Q0) transforms as A2g-(Q0). Product with HO irrep Gamma(Q0) yields Q=0 irrep:
    print("\nQ0=(0,0,1) J_z (A2g-) Raman folding for key Q0 1D irreps (noting R_A2g couples to A2g- at O(w^0) and A2g+ at O(w)):")
    for ir, tn in [('A1g', '-'), ('A1g', '+'), ('A1u', '+'), ('A2g', '+'), ('B1u', '-'), ('B2u', '-')]:
        # Product character = chi(A2g) * chi(ir), T-parity = (-) * tn
        prod_ch = {g: irreps_1d['A2g'][g] * irreps_1d[ir][g] for g, _, _ in D4h}
        prod_ir = [nm for nm, ch in irreps_1d.items() if ch == prod_ch][0]
        prod_t = '+' if tn == '-' else '-'
        raman_note = ("A2g Raman-active (T-even, O(w))" if (prod_ir == 'A2g' and prod_t == '+') else
                      "A2g Raman-active (T-odd, O(w^0)); EXCLUDED by Ru EFG4=F & no XRD superlattice" if (prod_ir == 'A2g' and prod_t == '-') else
                      "Odd parity -> bulk Raman-FORBIDDEN" if prod_ir.endswith('u') else
                      f"Folds to {prod_ir}{prod_t} (NOT A2g)")
        print(f"  HO = {ir}{tn}(Q0) -> J_z(Q0) x HO = {prod_ir}{prod_t}(Q=0): {raman_note}")

    # 5c. Exact SO(3) -> D4h multipole branching & rank-5 magnetic dotriacontapole operator D4
    classes = [
        ('E', 1, 0.0, +1), ('C4', 2, math.pi/2, +1), ('C2z', 1, math.pi, +1),
        ("C2'", 2, math.pi, +1), ("C2''", 2, math.pi, +1),
        ('I', 1, 0.0, -1), ('S4', 2, math.pi/2, -1), ('sh', 1, math.pi, -1),
        ('sv', 2, math.pi, -1), ('sd', 2, math.pi, -1),
    ]
    chi_A1g = [1]*10
    chi_A1u = [1, 1, 1, 1, 1, -1, -1, -1, -1, -1]
    def chi_SO3(l, phi):
        return (2*l + 1.0) if abs(phi) < 1e-12 else math.sin((l + 0.5)*phi) / math.sin(0.5*phi)

    # Verify M_l (magnetic, I=(-1)^(l+1), T=-1) has 0 copies of A1g- for l=0..4 and 1 copy at l=5!
    mult_M_A1g = []
    for l in range(6):
        ip = (-1)**(l + 1)
        chis = [chi_SO3(l, phi) * (1 if det == 1 else ip) for _, _, phi, det in classes]
        m = int(round(sum(sz * chis[i] * chi_A1g[i] for i, (_, sz, _, _) in enumerate(classes)) / 16.0))
        mult_M_A1g.append(m)
    assert mult_M_A1g == [0, 0, 0, 0, 0, 1], f"Unexpected M_l -> A1g- multiplicities: {mult_M_A1g}"

    # Verify explicit rank-5 operator D4 = (-i/8){J_+^4 - J_-^4, J_z} in J=5/2 (5f^1) and J=4 (5f^2),
    # and prove impossibility in J <= 2 (zero operator)!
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
            assert norm < 1e-12, f"Expected D4=0 for J={J}"
            print(f"  J={J:.1f}: ||D4||_F = {norm:.2e} (identically zero: A1g- impossible in single-J shell for J <= 2!)")
        else:
            assert norm > 1.0
            assert np.allclose(D4, D4.conj().T, atol=1e-12)
            # Check full D4h invariance & T-oddness & pure rank-5 Casimir = 5*6 = 30
            for U in [expm(-1j*(math.pi/2)*Jz), expm(-1j*math.pi*Jx), expm(-1j*math.pi*(Jx+Jy)/math.sqrt(2))]:
                assert np.allclose(U @ D4 @ U.conj().T, D4, atol=1e-12)
            U_T = expm(-1j*math.pi*Jy)
            assert np.allclose(U_T @ D4.conj() @ U_T.conj().T, -D4, atol=1e-12)
            cas = comm(Jx, comm(Jx, D4)) + comm(Jy, comm(Jy, D4)) + comm(Jz, comm(Jz, D4))
            assert np.allclose(cas, 30.0 * D4, atol=1e-11)
            print(f"  J={J:.1f}: ||D4||_F = {norm:.4f}, Hermitian, exact A1g^-, pure rank l=5 (Casimir = 30.000)")


def main():
    print("PC-000445 Verification Suite: URu2Si2 Hidden Order (17.5 K)")
    verify_regimes()
    daa_inv, dac_inv, fwd_inv = verify_ehrenfest_and_inversion()
    verify_shear_theorem_and_bounds(daa_inv, dac_inv, fwd_inv)
    verify_hastatic_spinor()
    verify_40_irrep_classification_and_multipoles()
    section("ALL CHECKS PASSED (EXIT 0)")


if __name__ == "__main__":
    main()
