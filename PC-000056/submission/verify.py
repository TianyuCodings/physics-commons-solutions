#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000056 (PC-56):
Molecular carriers of the diffuse interstellar absorption bands.

Quantitative spectroscopic, radiative-collisional-chemical, cross-survey
statistical, elemental-budget, and astrochemical audit of two 2025 small-molecule
DIB carrier proposals:
  Part I:  Ebenbichler et al. (2025, A&A 695, A212, arXiv:2502.06386, EDIBLES X)
           small linear/diatomic paradigm for the 6196, 6440, 6623 A DIBs, plus
           a new deconvolved large-molecule rotational-contour constraint on 6196 A.
  Part II: Krasnokutski et al. (2025, ApJ 982, 34, arXiv:2503.15725)
           cyclic C4+ carrier proposal for the broad 5039 A feature.

Dependencies: Python 3 stdlib + numpy + scipy only. Zero file I/O, zero network.
"""

import math
import time
import numpy as np
from scipy import stats

t0 = time.perf_counter()

# ==============================================================================
# Physical constants (CODATA 2018 / CGS & SI exact definitions)
# ==============================================================================
H_CGS = 6.62607015e-27       # erg s
C_CGS = 2.99792458e10        # cm s^-1
C_KMS = 2.99792458e5         # km s^-1
KB_CGS = 1.380649e-16        # erg K^-1
HC_OVER_KB = H_CGS * C_CGS / KB_CGS  # 1.4387768775 cm K
E_CHARGE_CGS = 4.803204712570263e-10  # statC (esu)
M_E_CGS = 9.1093837015e-28   # g
AMU_CGS = 1.66053906660e-24  # g
DEBYE_CGS = 1.0e-18          # statC cm
EV_TO_NM = 1239.8419843320026  # h c / e in eV nm
T_CMB = 2.7255               # K (Fixsen 2009, ApJ 707, 916; Ebenbichler+ 2025 uses 2.7260)

# Curve-of-growth prefactor: N * f = (m_e c^2 / (pi e^2)) * W_lambda / lambda^2
# With W_lambda and lambda in Angstrom (1 A = 1e-8 cm), factor in cm^-2 is:
COG_PREF_ANG = (M_E_CGS * C_CGS**2 / (math.pi * E_CHARGE_CGS**2)) * 1.0e8  # 1.1296e20 cm^-2 A

print("=" * 78)
print("PC-000056 VERIFICATION SUITE")
print("=" * 78)

# ==============================================================================
# MODULE 1: Exact Ritz Combination Principle & Hund's Case (a) / Hill-Van Vleck
#           Inversion for EDIBLES X (Ebenbichler et al. 2025, Table 1-4, 6)
# ==============================================================================
print("\n[MODULE 1] EXACT RITZ COMBINATION & OPEN-SHELL HUND'S CASE (a) INVERSION")
print("-" * 78)

# Ebenbichler et al. (2025) Table 1 measurements (cm^-1 and relative intensities)
edibles_x_t1 = {
    "6196": {
        "nu_main": (16135.2, 0.1),
        "dR": (3.2, 0.1),    # nu(6195) - nu(6196)
        "dQ": (-7.8, 0.1),   # nu(6199) - nu(6196)
        "I_plus": (0.15, 0.04),
        "I_main": (1.00, 0.06),
        "I_minus": (0.05, 0.03),
    },
    "6623": {
        "nu_main": (15095.2, 0.1),
        "dR": (2.8, 0.2),    # nu(6622) - nu(6623)
        "dQ": (-6.7, 0.2),   # nu(6626) - nu(6623)
        "I_plus": (0.06, 0.03),
        "I_main": (0.13, 0.02),
        "I_minus": (0.05, 0.01),
    },
    "6440": {
        "nu_main": (15524.8, 0.2),
        "dR": (3.4, 0.2),    # nu(6438) - nu(6440)
        "dQ": (-6.9, 0.2),   # nu(6442) - nu(6440)
        "I_plus": (0.04, 0.03),
        "I_main": (0.18, 0.10),
        "I_minus": (0.04, 0.08),
    },
}

def honl_london_delta_omega_plus1(J, Omega):
    """Exact Hund's case (a) Honl-London factors for Delta_Omega = +1 (Omega -> Omega+1).
    Normalization: S_R + S_Q + S_P = (2J + 1) / 2.
    """
    S_R = (J + Omega + 1.0) * (J + Omega + 2.0) / (4.0 * (J + 1.0))
    S_Q = 0.0 if J == 0.0 else (J - Omega) * (J + Omega + 1.0) * (2.0 * J + 1.0) / (4.0 * J * (J + 1.0))
    S_P = 0.0 if J == 0.0 else (J - Omega - 1.0) * (J - Omega) / (4.0 * J)
    return S_P, S_Q, S_R

def honl_london_delta_omega_0(J, Omega):
    """Exact Hund's case (a) Honl-London factors for Delta_Omega = 0 (Omega -> Omega).
    Normalization: S_R + S_Q + S_P = 2J + 1.
    """
    S_R = ((J + 1.0)**2 - Omega**2) / (J + 1.0)
    S_Q = 0.0 if J == 0.0 else (Omega**2 * (2.0 * J + 1.0)) / (J * (J + 1.0))
    S_P = 0.0 if J == 0.0 else (J**2 - Omega**2) / J
    return S_P, S_Q, S_R

def honl_london_delta_omega_minus1(J, Omega):
    """Exact Hund's case (a) Honl-London factors for Delta_Omega = -1 (Omega -> Omega-1).
    Normalization: S_R + S_Q + S_P = (2J + 1) / 2.
    """
    S_R = (J - Omega + 1.0) * (J - Omega + 2.0) / (4.0 * (J + 1.0))
    S_Q = 0.0 if J == 0.0 else (J + Omega) * (J - Omega + 1.0) * (2.0 * J + 1.0) / (4.0 * J * (J + 1.0))
    S_P = 0.0 if J == 0.0 else (J + Omega - 1.0) * (J + Omega) / (4.0 * J)
    return S_P, S_Q, S_R

# Verify exact Honl-London sum rules across integer and half-integer J, Omega
for Omega in [0.0, 0.5, 1.0, 1.5, 2.0]:
    for step in range(8):
        J = Omega + step
        sp, sq, sr = honl_london_delta_omega_plus1(J, Omega)
        assert abs((sp + sq + sr) - 0.5 * (2.0 * J + 1.0)) < 1e-13
        sp0, sq0, sr0 = honl_london_delta_omega_0(J, Omega)
        assert abs((sp0 + sq0 + sr0) - (2.0 * J + 1.0)) < 1e-13
        if Omega >= 1.0:
            spm, sqm, srm = honl_london_delta_omega_minus1(J, Omega)
            assert abs((spm + sqm + srm) - 0.5 * (2.0 * J + 1.0)) < 1e-13

# Check exclusion of Delta_Omega = 0 (Omega >= 1) and Delta_Omega = -1 from ground level J = Omega
for Omega in [0.5, 1.0, 1.5]:
    sp0, sq0, sr0 = honl_london_delta_omega_0(Omega, Omega)
    assert abs(sq0 / sr0 - Omega) < 1e-13  # Two strong T-independent lines from J0!
for Omega in [1.0, 1.5, 2.0]:
    spm, sqm, srm = honl_london_delta_omega_minus1(Omega, Omega)
    assert spm > 0 and sqm > 0 and srm > 0  # Three T-independent lines from J0!

# Check Sigma -> Sigma (J0=0) for 6196: reproduces Ebenbichler Table 2 & sub-CMB T_rot
dR_6196, s_dR_6196 = edibles_x_t1["6196"]["dR"]
abs_dQ_6196, s_dQ_6196 = abs(edibles_x_t1["6196"]["dQ"][0]), edibles_x_t1["6196"]["dQ"][1]
B_p_ss = (dR_6196 + abs_dQ_6196) / 6.0
B_pp_ss = abs_dQ_6196 / 2.0 - B_p_ss
T_star_ss = 2.0 * B_pp_ss * HC_OVER_KB
# S_R(1)/S_R(0) = 2 in Sigma->Sigma
T_rot_ss = T_star_ss / math.log(2.0 / 0.15)
print(f"6196 Sigma->Sigma check: B''={B_pp_ss:.3f}, B'={B_p_ss:.3f} cm^-1, "
      f"T*={T_star_ss:.2f} K, T_rot(I+/I0=0.15)={T_rot_ss:.2f} K < T_CMB={T_CMB:.4f} K")
assert abs(B_pp_ss - 2.067) < 0.01 and abs(B_p_ss - 1.833) < 0.01
assert T_rot_ss < T_CMB

# Exact Ritz combination frequencies for all three systems under ANY Delta_Omega = +1
print("\nModel-independent Ritz ground-state rotational splitting (ANY Delta_Omega=+1, ANY J0):")
ritz_results = {}
for name, d in edibles_x_t1.items():
    abs_dQ = abs(d["dQ"][0])
    sig_dQ = d["dQ"][1]
    nu_ghz = abs_dQ * C_CGS / 1.0e9
    sig_nu_ghz = sig_dQ * C_CGS / 1.0e9
    T_star = abs_dQ * HC_OVER_KB
    sig_T_star = sig_dQ * HC_OVER_KB
    ritz_results[name] = (abs_dQ, sig_dQ, nu_ghz, sig_nu_ghz, T_star, sig_T_star)
    print(f"  DIB {name}: |dQ| = {abs_dQ:.2f} +/- {sig_dQ:.2f} cm^-1  |  "
          f"nu_rot = {nu_ghz:.2f} +/- {sig_nu_ghz:.2f} GHz  |  "
          f"dE/k_B = {T_star:.3f} +/- {sig_T_star:.3f} K")

# Full Hund's case (a) inversion table for 6196 A across J0 = 0, 1/2, 1, 3/2, 2
print("\nExact Hund's case (a) Delta_Omega=+1 inversion for 6196 A (all J0):")
print(f"  {'J0':>4s} {'Transition':>18s} {'B\" (cm^-1)':>16s} {'B\' (cm^-1)':>16s} "
      f"{'S_Q/S_R':>8s} {'S_R1/S_R0':>10s} {'T_rot (K)':>10s}")
I_ratio_6196 = edibles_x_t1["6196"]["I_plus"][0] / edibles_x_t1["6196"]["I_main"][0]
T_rots_6196 = {}
B_pp_table = {}
labels_J0 = {
    0.0: "1Sigma -> 1Pi",
    0.5: "2Pi_1/2 -> 2Delta_3/2",
    1.0: "1Pi -> 1Delta (EDIBLES X)",
    1.5: "2Pi_3/2 -> 2Delta_5/2",
    2.0: "1Delta -> 1Phi",
}
for J0 in [0.0, 0.5, 1.0, 1.5, 2.0]:
    Bpp = abs_dQ_6196 / (2.0 * (J0 + 1.0))
    sig_Bpp = s_dQ_6196 / (2.0 * (J0 + 1.0))
    Bp = (dR_6196 + abs_dQ_6196) / (2.0 * (J0 + 2.0))
    sig_Bp = math.hypot(s_dR_6196, s_dQ_6196) / (2.0 * (J0 + 2.0))
    _, _, sr0 = honl_london_delta_omega_plus1(J0, J0)
    _, sq1, sr1 = honl_london_delta_omega_plus1(J0 + 1.0, J0)
    ratio_QR = sq1 / sr1
    assert abs(ratio_QR - 1.0 / (J0 + 1.0)) < 1e-13
    ratio_R1R0 = sr1 / sr0
    assert abs(ratio_R1R0 - (J0 + 1.0) * (2.0 * J0 + 3.0) / ((J0 + 2.0) * (2.0 * J0 + 1.0))) < 1e-13
    T_rot = (abs_dQ_6196 * HC_OVER_KB) / math.log(ratio_R1R0 / I_ratio_6196)
    T_rots_6196[J0] = T_rot
    B_pp_table[J0] = (Bpp, sig_Bpp, Bp, sig_Bp)
    print(f"  {J0:4.1f} {labels_J0[J0]:>25s} {Bpp:7.3f}+/-{sig_Bpp:.3f} "
          f"{Bp:7.3f}+/-{sig_Bp:.3f} {ratio_QR:8.4f} {ratio_R1R0:10.4f} {T_rot:10.3f}")

T_rot_inf = (abs_dQ_6196 * HC_OVER_KB) / math.log(1.0 / I_ratio_6196)
print(f"  Inf  {'High-J limit':>25s} {'-> 0':>16s} {'-> 0':>16s} {'0.0000':>8s} {'1.0000':>10s} {T_rot_inf:10.3f}")
assert 4.86 < T_rots_6196[0.0] < 4.89
assert 5.90 < T_rot_inf < 5.93
assert abs(B_pp_table[1.0][0] - 1.950) < 1e-6  # Matches EDIBLES X Table 2 (1.94+/-0.05)
assert abs(B_pp_table[1.5][0] - 1.560) < 1e-6  # Inverted 2Pi_3/2 shift!

# Exact Hill-Van Vleck 2Pi intermediate-coupling check for HFHe+ (X 2Pi)
# NIST ASD F I (2p^5 2P^o): E(2P_1/2) - E(2P_3/2) = 404.141 +/- 0.002 cm^-1 => zeta_2p(F) = 269.427 cm^-1.
# In HF+ (X 2Pi), A_0 ~ -293 cm^-1; we bracket A in [-293, -270] cm^-1.
def hill_van_vleck_2pi(J, B, A):
    """Exact Hill-Van Vleck eigenvalues for a 2Pi state (inverted if A < 0)."""
    Y = A / B
    disc = math.sqrt(4.0 * (J + 0.5)**2 + Y * (Y - 4.0))
    # Lower manifold (F1: 2Pi_3/2 for A < 0, 2Pi_1/2 for A > 0)
    E_low = B * ((J + 0.5)**2 - 1.0 - 0.5 * disc)
    E_high = B * ((J + 0.5)**2 - 1.0 + 0.5 * disc)
    return E_low, E_high

# For HFHe+ with CCSD(T) B'' = 1.94 cm^-1 (EDIBLES X Table 5) and A = -290 cm^-1 (also check -270):
print("\nExact Hill-Van Vleck 2Pi audit of HFHe+ (B''_CCSD(T) = 1.94 cm^-1):")
for A_test in [-293.0, -270.0, -0.45]:
    # Inverted 2Pi_3/2 starts at J=3/2 for |A| >> B; for A=-0.45 (Ebenbichler Fig. 5), J=1/2 exists
    E_32, E_32_hi = hill_van_vleck_2pi(1.5, 1.94, A_test)
    E_52, _ = hill_van_vleck_2pi(2.5, 1.94, A_test)
    dE_52_32 = E_52 - E_32
    SO_gap = E_32_hi - E_32
    # Invert exact B'' that reproduces |dQ| = 7.8 cm^-1 for J=5/2 - J=3/2
    from scipy.optimize import brentq
    B_inv = brentq(lambda b: (hill_van_vleck_2pi(2.5, b, A_test)[0]
                              - hill_van_vleck_2pi(1.5, b, A_test)[0]) - abs_dQ_6196,
                   0.5, 3.0)
    sig_dE = abs(dE_52_32 - abs_dQ_6196) / s_dQ_6196
    print(f"  A = {A_test:7.2f} cm^-1 (Y={A_test/1.94:7.1f}): "
          f"dE(5/2-3/2)={dE_52_32:.3f} cm^-1 (offset {sig_dE:.1f} sigma from 7.8), "
          f"SO gap={SO_gap:.1f} cm^-1 ({SO_gap*HC_OVER_KB:.0f} K), B''_inv={B_inv:.4f} cm^-1")

# Verify exact 18+ sigma discrepancy for true F-atom spin-orbit coupling A = -293 to -270 cm^-1
dE_hfhe_293 = hill_van_vleck_2pi(2.5, 1.94, -293.0)[0] - hill_van_vleck_2pi(1.5, 1.94, -293.0)[0]
dE_hfhe_270 = hill_van_vleck_2pi(2.5, 1.94, -270.0)[0] - hill_van_vleck_2pi(1.5, 1.94, -270.0)[0]
B_inv_293 = brentq(lambda b: (hill_van_vleck_2pi(2.5, b, -293.0)[0]
                              - hill_van_vleck_2pi(1.5, b, -293.0)[0]) - abs_dQ_6196, 0.5, 3.0)
assert abs(dE_hfhe_293 - abs_dQ_6196) / s_dQ_6196 > 18.0
assert abs(dE_hfhe_270 - abs_dQ_6196) / s_dQ_6196 > 18.0
assert abs(B_inv_293 - 1.568) < 0.005
# Upper 2Pi_1/2 population at T = 5.86 K and T = 70 K
pop_so_6K = math.exp(-293.0 * HC_OVER_KB / 5.86)
pop_so_70K = math.exp(-293.0 * HC_OVER_KB / 70.0)
print(f"  Boltzmann pop of 2Pi_1/2 (dE=293 cm^-1): {pop_so_6K:.2e} at 5.86 K, {pop_so_70K:.2e} at 70 K")
assert pop_so_6K < 1e-25 and pop_so_70K < 3e-3

# Check 6623 and 6440 Sigma->Pi constants against EDIBLES X Table 2
for name, bpp_lit, bp_lit in [("6623", 3.36, 2.38), ("6440", 3.47, 2.57)]:
    dR_v, sdR = edibles_x_t1[name]["dR"]
    adQ_v, sdQ = abs(edibles_x_t1[name]["dQ"][0]), edibles_x_t1[name]["dQ"][1]
    bpp = adQ_v / 2.0
    bp = (dR_v + adQ_v) / 4.0
    print(f"  DIB {name} Sigma->Pi check: B''={bpp:.3f} (lit {bpp_lit}), B'={bp:.3f} (lit {bp_lit})")
    assert abs(bpp - bpp_lit) < 0.03 and abs(bp - bp_lit) < 0.02

# ==============================================================================
# MODULE 2: Multi-Level Radiative-Collisional-Chemical Statistical Equilibrium
#           Benchmarked to Goldsmith & Kauffmann (2017) & Ritchey et al. (2011)
# ==============================================================================
print("\n[MODULE 2] MULTI-LEVEL RADIATIVE-COLLISIONAL-CHEMICAL EQUILIBRIUM (201-234 GHz)")
print("-" * 78)

def einstein_A_rot(J_u, Omega, nu_hz, mu_debye):
    """Exact Hund's case (a) pure-rotational Einstein A_{J_u -> J_u - 1} in s^-1.
    Line strength factor S_{J_u, J_u-1} / g_u = (J_u^2 - Omega^2) / (J_u (2 J_u + 1)).
    """
    mu_cgs = mu_debye * DEBYE_CGS
    line_fac = (J_u**2 - Omega**2) / (J_u * (2.0 * J_u + 1.0))
    return (64.0 * math.pi**4 * nu_hz**3 / (3.0 * H_CGS * C_CGS**3)) * mu_cgs**2 * line_fac

# Benchmark Einstein A against CN (mu=1.45 D, nu=113.491 GHz) and CO (mu=0.110 D, nu=115.271 GHz)
A10_CN = einstein_A_rot(1.0, 0.0, 113.491e9, 1.45)
A21_CN = einstein_A_rot(2.0, 0.0, 226.875e9, 1.45)
A10_CO = einstein_A_rot(1.0, 0.0, 115.271e9, 0.110)
A10_HCN = einstein_A_rot(1.0, 0.0, 88.632e9, 2.985)
A10_HCOp = einstein_A_rot(1.0, 0.0, 89.189e9, 3.90)
A10_CS = einstein_A_rot(1.0, 0.0, 48.991e9, 1.958)
print(f"Benchmark Einstein A_10: CN={A10_CN:.3e}, CO={A10_CO:.3e}, "
      f"HCN={A10_HCN:.3e}, HCO+={A10_HCOp:.3e}, CS={A10_CS:.3e} s^-1")
assert abs(A10_CN / 1.19e-5 - 1.0) < 0.03
assert abs(A10_CO / 7.20e-8 - 1.0) < 0.03

# Benchmark electron critical densities against Goldsmith & Kauffmann (2017, Table 2, T=20 K)
# Exact dipolar scaling: k_e(J->J-1) = C_e * mu^2 * (S/g_u) * T^-0.5 * L_e
# => n_c(e-) = A_ul / k_e = (64 pi^4 nu^3 / 3 h c^3) * T^0.5 / (C_e * L_e)
# Independent of mu and line strength S/g_u!
# From Goldsmith & Kauffmann (2017) Table 2 at T = 20 K:
#   HCN (88.63 GHz): n_c(e-) = 6.5 cm^-3, n_c(H2) = 6.5e5 cm^-3
#   HCO+ (89.19 GHz, ion): n_c(e-) = 4.5 cm^-3, n_c(H2) = 1.2e5 cm^-3
#   CS (48.99 GHz): n_c(e-) = 1.8 cm^-3, n_c(H2) = 2.3e4 cm^-3
#   CN (113.49 GHz): n_c(e-) = 21 cm^-3, n_c(H2) = 1.7e6 cm^-3
nc_e_ion_234_20K = 4.5 * (233.84 / 89.189)**3
nc_e_ion_234_70K = nc_e_ion_234_20K * math.sqrt(70.0 / 20.0)
nc_e_neut_234_70K = 21.0 * (233.84 / 113.491)**3 * math.sqrt(70.0 / 20.0)
nc_e_ion_201_70K = 4.5 * (200.86 / 89.189)**3 * math.sqrt(70.0 / 20.0)
print(f"Scaled electron critical density n_c(e-) (independent of mu!):")
print(f"  233.8 GHz (6196): ion={nc_e_ion_234_20K:.1f} cm^-3 (20 K), "
      f"{nc_e_ion_234_70K:.1f} cm^-3 (70 K); neutral (CN-scaled)={nc_e_neut_234_70K:.1f} cm^-3 (70 K)")
print(f"  200.9 GHz (6623): ion={nc_e_ion_201_70K:.1f} cm^-3 (70 K)")
assert nc_e_ion_234_70K > 140.0 and nc_e_ion_201_70K > 90.0

# Direct comparison on the 3 shared sightlines between Ritchey et al. (2011, Table 9) CN
# and Ebenbichler et al. (2025, Table 3) 6196 A!
shared_cn = [
    # (Star, CN T01, err, CN T12, err, 6196 Trot, err)
    ("HD 24398 (zeta Per)", 2.723, 0.031, 2.931, 0.411, 5.86, 0.13),
    ("HD 149757 (zeta Oph)", 2.702, 0.042, None, None, 5.27, 0.23),
    ("HD 170740",            2.672, 0.011, 2.989, 0.123, 5.24, 0.07),
]
print("\nDirect shared-sightline confrontation: CN (Ritchey+ 2011 T9) vs 6196 (EDIBLES X T3):")
for star, t01, e01, t12, e12, t61, e61 in shared_cn:
    z_cmb = (t61 - T_CMB) / e61
    if t12 is not None:
        z_t12 = (t61 - t12) / math.hypot(e61, e12)
        print(f"  {star:22s}: CN T01={t01:.3f}+/-{e01:.3f} K, CN T12(227 GHz)={t12:.3f}+/-{e12:.3f} K "
              f"| 6196(234 GHz)={t61:.2f}+/-{e61:.2f} K ({z_cmb:.1f} sig > CMB, {z_t12:.1f} sig > CN T12)")
    else:
        print(f"  {star:22s}: CN T01={t01:.3f}+/-{e01:.3f} K                       "
              f"| 6196(234 GHz)={t61:.2f}+/-{e61:.2f} K ({z_cmb:.1f} sig > CMB)")

def solve_multilevel_rotor(B_cm, Omega, mu_debye, n_H, n_e, T_kin,
                           k_H_down=1.0e-10, ion_electron_boost=True,
                           Gamma_dest=0.0, T_form=100.0, R_opt=0.0, n_levels=15):
    """Exact steady-state multi-level statistical equilibrium for a Hund's case (a)
    linear rotor (J = Omega, Omega+1, ..., Omega + n_levels - 1).
    Includes:
      - Spontaneous emission A_{J, J-1} and CMB absorption/stimulated emission (T_CMB=2.7255 K)
      - Neutral (H/H2) collisional excitation/deexcitation (Delta J = +-1, +-2)
      - Electron dipolar collisions (Delta J = +-1), calibrated to Goldsmith & Kauffmann (2017)
      - Optional optical ISRF pumping R_opt (excites Delta J = +-1 redistribution)
      - Optional chemical formation (Boltzmann at T_form) & uniform destruction Gamma_dest
    Returns: (populations, T_ex_lowest_pair, A_10_lowest)
    """
    Js = np.array([Omega + i for i in range(n_levels)], dtype=float)
    gs = 2.0 * Js + 1.0
    Es_cm = B_cm * Js * (Js + 1.0)
    Es_cm -= Es_cm[0]

    # Calibrate electron dipolar deexcitation constant from Goldsmith & Kauffmann (2017) Table 2:
    # For HCO+ (ion) at 20 K, 89.189 GHz: n_c(e-) = 4.5 cm^-3 => k_e / A = 1 / n_c(e-)
    # For CN (neutral) at 20 K, 113.491 GHz: n_c(e-) = 21 cm^-3
    if ion_electron_boost:
        nc_ref, nu_ref = 4.5, 89.189e9
    else:
        nc_ref, nu_ref = 21.0, 113.491e9

    M = np.zeros((n_levels, n_levels), dtype=float)
    A_lowest = 0.0

    for u in range(1, n_levels):
        l = u - 1
        dE_cm = Es_cm[u] - Es_cm[l]
        nu_hz = dE_cm * C_CGS
        T_star = dE_cm * HC_OVER_KB
        A_ul = einstein_A_rot(Js[u], Omega, nu_hz, mu_debye)
        if u == 1:
            A_lowest = A_ul
        n_gam = 1.0 / (math.exp(T_star / T_CMB) - 1.0)
        # Radiative rates
        R_ul = A_ul * (1.0 + n_gam)
        R_lu = (gs[u] / gs[l]) * A_ul * n_gam

        # Electron dipolar rate (exact mu-independent n_c(e-) scaling)
        if mu_debye > 0.0:
            nc_e = nc_ref * (nu_hz / nu_ref)**3 * math.sqrt(T_kin / 20.0)
            C_ul_e = n_e * (A_ul / nc_e)
        else:
            C_ul_e = 0.0
        C_lu_e = C_ul_e * (gs[u] / gs[l]) * math.exp(-T_star / T_kin)

        # Neutral H/H2 collisions (Delta J = 1)
        C_ul_H = n_H * k_H_down
        C_lu_H = C_ul_H * (gs[u] / gs[l]) * math.exp(-T_star / T_kin)

        # Optical ISRF pumping approximation (symmetric redistribution Delta J = +-1)
        P_lu = R_opt * (gs[u] / (gs[u] + gs[l]))
        P_ul = R_opt * (gs[l] / (gs[u] + gs[l]))

        tot_ul = R_ul + C_ul_e + C_ul_H + P_ul
        tot_lu = R_lu + C_lu_e + C_lu_H + P_lu

        M[l, u] += tot_ul
        M[u, u] -= tot_ul
        M[u, l] += tot_lu
        M[l, l] -= tot_lu

    # Also include Delta J = 2 neutral collisions (typically ~0.5 * k_H_down)
    for u in range(2, n_levels):
        l = u - 2
        T_star = (Es_cm[u] - Es_cm[l]) * HC_OVER_KB
        C_ul_H2 = n_H * 0.5 * k_H_down
        C_lu_H2 = C_ul_H2 * (gs[u] / gs[l]) * math.exp(-T_star / T_kin)
        M[l, u] += C_ul_H2
        M[u, u] -= C_ul_H2
        M[u, l] += C_lu_H2
        M[l, l] -= C_lu_H2

    if Gamma_dest > 0.0:
        # Steady state: M x - Gamma_dest x + Gamma_dest f_form = 0 (since sum(x)=1, R_form = Gamma_dest)
        f_form = gs * np.exp(-Es_cm * HC_OVER_KB / T_form)
        f_form /= np.sum(f_form)
        A_sys = M - Gamma_dest * np.eye(n_levels)
        rhs = -Gamma_dest * f_form
        x = np.linalg.solve(A_sys, rhs)
        x = np.maximum(x, 1e-300)
        x /= np.sum(x)
    else:
        # Homogeneous system M x = 0 with sum(x) = 1
        A_sys = M.copy()
        A_sys[-1, :] = 1.0
        rhs = np.zeros(n_levels)
        rhs[-1] = 1.0
        x = np.linalg.solve(A_sys, rhs)

    T_star_10 = (Es_cm[1] - Es_cm[0]) * HC_OVER_KB
    ratio = (x[1] / gs[1]) / (x[0] / gs[0])
    T_ex = -T_star_10 / math.log(ratio)
    return x, T_ex, A_lowest

# Benchmark solver on CN in typical diffuse cloud (n_H=100 cm^-3, n_e=0.02 cm^-3, T=70 K)
# Goldsmith & Kauffmann Table 2: CN n_c(H2)=1.7e6 => k_H2 ~ 1.19e-5 / 1.7e6 = 7e-12 cm^3 s^-1
_, T_CN_pred, _ = solve_multilevel_rotor(
    1.891, 0.0, 1.45, n_H=100.0, n_e=0.02, T_kin=70.0, k_H_down=1.0e-11, ion_electron_boost=False
)
# Also benchmark CO (mu=0.11 D, k_H2~5e-11) in zeta Oph-like cloud (n_H=200 cm^-3, T=70 K)
_, T_CO_pred, _ = solve_multilevel_rotor(
    1.9225, 0.0, 0.110, n_H=200.0, n_e=0.03, T_kin=70.0, k_H_down=5.0e-11, ion_electron_boost=False
)
print(f"\nSolver validation on diffuse ISM diatomics:")
print(f"  CN (113.5 GHz, mu=1.45 D, n_H=100, n_e=0.02): predicted T_01 = {T_CN_pred:.4f} K (obs ~2.70-2.75 K)")
print(f"  CO (115.3 GHz, mu=0.11 D, n_H=200, T=70 K):   predicted T_01 = {T_CO_pred:.3f} K (obs ~4 K in zeta Oph)")
assert 2.725 < T_CN_pred < 2.76
assert 3.3 < T_CO_pred < 5.5

# Now compute exact dipole upper limit mu_max (for T_rot >= 5.24 K, HD 170740) and
# lower limit mu_min (for T_rot <= 7.0 K) for 6196 A (233.8 GHz) across physical regimes!
print("\nExact collisional dipole window [mu_min(T<=7K), mu_max(T>=5.24K)] for 6196 A (233.8 GHz):")
regimes = [
    ("Standard diffuse neutral (n_H=100, n_e=0.02, T=70K, k=1e-10)", 100.0, 0.02, 70.0, 1.0e-10, False),
    ("Dense diffuse ion (n_H=100, n_e=0.02, T=70K, k=3.5e-10 [HCO+])", 100.0, 0.02, 70.0, 3.5e-10, True),
    ("Langevin ceiling ion (n_H=100, n_e=0.05, T=70K, k=1.5e-9)", 100.0, 0.05, 70.0, 1.5e-9, True),
    ("CH+ hot gas (Bhatt+25/Godard+23: n_H=10, n_e=0.002, T=3000K, k=1.5e-9)", 10.0, 0.002, 3000.0, 1.5e-9, True),
    ("Extreme dense cloud (n_H=1000, n_e=0.1, T=70K, k=1.5e-9)", 1000.0, 0.1, 70.0, 1.5e-9, True),
]
mu_bounds_6196 = {}
for label, nH, ne, Tk, kH, is_ion in regimes:
    def f_tex(mu, target_T):
        _, tex, _ = solve_multilevel_rotor(1.95, 1.0, mu, nH, ne, Tk, k_H_down=kH, ion_electron_boost=is_ion)
        return tex - target_T
    mu_max = brentq(lambda m: f_tex(m, 5.24), 1e-4, 10.0)
    mu_min = brentq(lambda m: f_tex(m, 7.00), 1e-4, 10.0)
    _, tex_15D, _ = solve_multilevel_rotor(1.95, 1.0, 1.5, nH, ne, Tk, k_H_down=kH, ion_electron_boost=is_ion)
    mu_bounds_6196[label] = (mu_min, mu_max, tex_15D)
    print(f"  {label}:")
    print(f"    mu in [{mu_min:.4f}, {mu_max:.4f}] D  |  at mu=1.5 D: T_rot = {tex_15D:.4f} K")

# Verify even at Langevin ceiling (n_H=100, k=1.5e-9), mu_max < 0.25 D and T_rot(1.5 D) < 2.85 K!
assert mu_bounds_6196[regimes[0][0]][1] < 0.06
assert mu_bounds_6196[regimes[1][0]][1] < 0.11
assert mu_bounds_6196[regimes[2][0]][1] < 0.25
assert mu_bounds_6196[regimes[3][0]][1] < 0.10
assert mu_bounds_6196[regimes[2][0]][2] < 2.85

# Also check 6623 A (200.9 GHz, Sigma->Pi, J0=0, median T_rot = 6.09 K in EDIBLES X Table 4)
_, tex_6623_15D, _ = solve_multilevel_rotor(3.35, 0.0, 1.5, 100.0, 0.05, 70.0, k_H_down=1.5e-9, ion_electron_boost=True)
mu_max_6623_lang = brentq(
    lambda m: solve_multilevel_rotor(3.35, 0.0, m, 100.0, 0.05, 70.0, k_H_down=1.5e-9, ion_electron_boost=True)[1] - 6.09,
    1e-4, 10.0
)
print(f"  DIB 6623 A (200.9 GHz, Sigma->Pi, T_rot=6.09 K) Langevin ceiling ion (n_H=100): "
      f"mu_max = {mu_max_6623_lang:.4f} D  |  at mu=1.5 D: T_rot = {tex_6623_15D:.4f} K")
assert mu_max_6623_lang < 0.25 and tex_6623_15D < 2.85

# Check optical pumping in mean Galactic ISRF at 6196 A
# Mathis+ 1983 / Draine: u_lambda(6200 A) ~ 1e-16 erg cm^-3 A^-1 (conservative upper value; 5e-17 -> 1e-16)
# R_opt = (pi e^2 / (m_e c^2)) * (lambda^3 / h) * f * u_lambda_cm
lam_6196_cm = 6196.0e-8
u_lam_6196_cgs = 1.0e-16 / 1.0e-8  # 1e-8 erg cm^-4 (Mathis+ 1983 mean ISRF at 6200 A: lam*u_lam ~ 0.39 eV cm^-3)
R_opt_f1 = (math.pi * E_CHARGE_CGS**2 / (M_E_CGS * C_CGS**2)) * (lam_6196_cm**3 / H_CGS) * u_lam_6196_cgs
R_opt_f001 = 0.01 * R_opt_f1
A_6196_15D = einstein_A_rot(2.0, 1.0, 233.84e9, 1.5)
_, tex_opt_f1, _ = solve_multilevel_rotor(1.95, 1.0, 1.5, 100.0, 0.02, 70.0,
                                          k_H_down=1.0e-10, ion_electron_boost=True, R_opt=R_opt_f1)
print(f"\nOptical ISRF pumping check at 6196 A (u_lambda=1e-16 erg cm^-3 A^-1):")
print(f"  R_opt(f=1)    = {R_opt_f1:.3e} s^-1 vs A_21(1.5 D) = {A_6196_15D:.3e} s^-1 "
      f"(ratio = {R_opt_f1/A_6196_15D:.2e}) => T_rot(mu=1.5 D, f=1) = {tex_opt_f1:.4f} K")
print(f"  R_opt(f=0.01) = {R_opt_f001:.3e} s^-1 (ratio = {R_opt_f001/A_6196_15D:.2e})")
assert R_opt_f1 / A_6196_15D < 5e-3
assert tex_opt_f1 < 2.80

# Exact Chemical Formation-Pumping Theorem (analytical bound + 15-level numerical check)
print("\nExact Chemical Formation-Pumping Wall (6196 A, 233.8 GHz, T_rot = 5.50 K):")
T_star_6196 = 7.8 * HC_OVER_KB
n_gam_6196 = 1.0 / (math.exp(T_star_6196 / T_CMB) - 1.0)
r_CMB_J1 = (5.0 / 3.0) * math.exp(-T_star_6196 / T_CMB)
r_obs_J1 = (5.0 / 3.0) * math.exp(-T_star_6196 / 5.50)
# Exact analytical lower bound on Gamma_dest = 1/tau_chem (valid for optimal f_u=1 cascade):
# R_form >= n_u A_ul (1 + n_gam) (1 - r_CMB/r_obs)  =>  Gamma_dest >= (n_u/n_tot) A_ul (1+n_gam) (1 - r_CMB/r_obs)
f_u_obs = r_obs_J1 / (1.0 + r_obs_J1)
pref_gamma = f_u_obs * (1.0 + n_gam_6196) * (1.0 - r_CMB_J1 / r_obs_J1)

# Observed N*f per mag E(B-V) from Friedman et al. (2011, Table 4):
# E(B-V) = (-5.07e-2) + (2.11 +/- 0.02)e-2 * W_lambda(mA)  =>  W_lambda/E(B-V) = 47.39 mA/mag = 0.04739 A/mag
W_6196_per_ebv_A = 1.0 / (2.11e-2 * 1000.0)  # 0.047393 A/mag
Nf_6196_per_ebv = COG_PREF_ANG * W_6196_per_ebv_A / (6196.0**2)  # cm^-2 mag^-1
N_H_per_ebv = 5.8e21  # Bohlin et al. (1978) cm^-2 mag^-1
Nf_over_NH_6196 = Nf_6196_per_ebv / N_H_per_ebv

for mu_test in [0.5, 1.0, 1.5, 2.0, 3.0]:
    A_ul = einstein_A_rot(2.0, 1.0, 233.84e9, mu_test)
    Gamma_min_ana = pref_gamma * A_ul
    # Solve exact 15-level numerical Gamma_dest using pole-free population ratio x[1]/x[0] = r_obs_J1
    def pop_ratio_residual(G, T_f):
        xs, _, _ = solve_multilevel_rotor(1.95, 1.0, mu_test, 100.0, 0.02, 70.0,
                                          k_H_down=1.0e-10, Gamma_dest=G, T_form=T_f)
        return (xs[1] / xs[0]) - r_obs_J1
    Gamma_num_100 = brentq(lambda G: pop_ratio_residual(G, 100.0), 1e-10, 1e-1)
    Gamma_num_1000 = brentq(lambda G: pop_ratio_residual(G, 1000.0), 1e-10, 1e-1)
    tau_max_hr = 1.0 / (Gamma_min_ana * 3600.0)
    Ndot_min_f01 = (Nf_6196_per_ebv / 0.1) * Gamma_min_ana  # cm^-2 s^-1 mag^-1 at f=0.1
    print(f"  mu={mu_test:.1f} D: A_21={A_ul:.2e} s^-1 | Gamma_min(ana)={Gamma_min_ana:.2e} "
          f"(num 100K={Gamma_num_100:.2e}, 1000K={Gamma_num_1000:.2e}) | "
          f"tau_max={tau_max_hr:.1f} hr | Ndot_min(f=0.1)={Ndot_min_f01:.2e}")
    assert Gamma_num_100 >= Gamma_min_ana
    assert Gamma_num_1000 >= Gamma_min_ana

# Compare against HF + He+ -> HFHe+ formation rate (Ebenbichler+ 2025 Sec. 5.3)
# Solar F/H = 10^(4.40 - 12) = 2.51e-8 (Asplund+ 2021 Table 2); N(F) <= 1.46e14 cm^-2 mag^-1
# Cosmic-ray He+ abundance in diffuse ISM: n(He+) <= 1e-6 cm^-3 (zeta_CR ~ 1e-16 s^-1, He+ destroyed by H2/e-)
N_F_solar_per_ebv = 10.0**(4.40 - 12.0) * N_H_per_ebv
Ndot_HFHe_max = 2.0e-9 * 1.0e-6 * N_F_solar_per_ebv  # cm^-2 s^-1 mag^-1
Gamma_min_15D = pref_gamma * einstein_A_rot(2.0, 1.0, 233.84e9, 1.5)
Ndot_req_f1 = Nf_6196_per_ebv * Gamma_min_15D
deficit_HFHe_pump = Ndot_req_f1 / Ndot_HFHe_max
print(f"  HF + He+ -> HFHe+ max column formation rate = {Ndot_HFHe_max:.2e} cm^-2 s^-1 mag^-1 "
      f"vs required {Ndot_req_f1:.2e} (f=1) => deficit = {deficit_HFHe_pump:.2e}x!")
assert deficit_HFHe_pump > 1.0e6

# ==============================================================================
# MODULE 3: Identical-Sightline Cross-Survey Falsification (EDIBLES V + IX + X)
#           & Large-Molecule Rotational-Contour Constraint for 6196 A
# ==============================================================================
print("\n[MODULE 3] 12-SIGHTLINE CROSS-SURVEY FALSIFICATION & 6196 A ROTATIONAL-CONTOUR BOUND")
print("-" * 78)

# Exact published values on the identical 12 EDIBLES single-cloud sightlines:
# Columns: (HD, dnu6614, e6614, dnu5797, e5797, dnu6379, e6379,   [MacIsaac+ 2022 Table 2]
#           T6614, eT6614, s6614_kms, es6614, bKI, ebKI, bCHp, ebCHp,  [Bhatt+ 2025 Table 4]
#           T6196, eT6196, s6196_kms, es6196)                     [Ebenbichler+ 2025 Table 3]
edibles_12 = [
    ("HD23180",  1.27, 0.09, 0.60, 0.10, 0.38, 0.04,  81,  7, 3.2, 0.1, 1.7, 0.2, 2.8, 0.1,  4.96, 0.15, 7.71, 0.10),
    ("HD24398",  1.34, 0.05, 0.68, 0.05, 0.44, 0.06,  87,  7, 3.5, 0.1, 0.7, 1.2, 2.4, 0.2,  5.86, 0.13, 7.45, 0.08),
    ("HD144470", 1.39, 0.06, 0.70, 0.10, 0.46, 0.05,  90,  8, 3.3, 0.1, 2.9, 0.4, 2.4, 0.1,  4.55, 0.21, 8.79, 0.14),
    ("HD147165", 1.38, 0.06, 0.77, 0.07, 0.68, 0.05,  92, 10, 3.2, 0.3, 0.3, 2.1, 2.1, 0.1,  4.05, 0.34, 9.86, 0.24),
    ("HD147683", 1.30, 0.09, 0.62, 0.08, 0.54, 0.06,  87,  7, 3.9, 0.2, 4.4, 0.4, 5.6, 0.3,  5.27, 0.21, 8.02, 0.14),
    ("HD149757", 1.36, 0.05, 0.80, 0.05, 0.50, 0.08,  88,  9, 2.8, 0.1, 0.6, 1.6, 2.4, 0.1,  5.27, 0.23, 9.63, 0.18),
    ("HD166937", 1.46, 0.07, 0.76, 0.05, 0.58, 0.02,  90,  8, 3.0, 0.1, 0.4, 1.3, 2.3, 0.1,  4.46, 0.13, 7.68, 0.08),
    ("HD170740", 1.33, 0.03, 0.69, 0.03, 0.51, 0.04,  84,  7, 3.4, 0.1, 2.0, 0.1, 3.7, 0.07, 5.24, 0.07, 7.16, 0.04),
    ("HD184915", 1.37, 0.05, 0.64, 0.05, 0.49, 0.04,  85,  7, 3.5, 0.1, 0.3, 0.9, 2.8, 0.1,  5.38, 0.15, 6.88, 0.09),
    ("HD185418", 1.27, 0.03, 0.58, 0.06, 0.44, 0.05,  83,  7, 3.9, 0.1, 2.4, 0.2, 4.9, 0.2,  5.83, 0.12, 6.95, 0.07),
    ("HD185859", 1.27, 0.05, 0.67, 0.05, 0.44, 0.03,  87,  7, 4.2, 0.1, 0.7, 0.1, 3.3, 0.1,  5.62, 0.09, 6.48, 0.05),
    ("HD203532", 1.29, 0.07, 0.70, 0.10, 0.46, 0.04,  83,  8, 3.3, 0.2, 1.4, 0.1, 2.9, 0.1,  4.52, 0.16, 7.27, 0.09),
]

arr = lambda idx: np.array([row[idx] for row in edibles_12], dtype=float)
dnu6614, ednu6614 = arr(1), arr(2)
dnu5797, ednu5797 = arr(3), arr(4)
dnu6379, ednu6379 = arr(5), arr(6)
T6614, eT6614     = arr(7), arr(8)
s6614, es6614     = arr(9), arr(10)
bKI, ebKI         = arr(11), arr(12)
bCHp, ebCHp       = arr(13), arr(14)
T6196, eT6196     = arr(15), arr(16)
s6196, es6196     = arr(17), arr(18)

# Verify Bhatt+ 2025 claimed benchmark correlation r(s6614, bCHp) = +0.66
r_bhatt, p_bhatt = stats.pearsonr(s6614, bCHp)
print(f"Benchmark check (Bhatt+ 2025 Fig. 7): r(sigma_6614, b_CH+) = {r_bhatt:+.3f} (p={p_bhatt:.4f}, lit +0.66)")
assert abs(r_bhatt - 0.66) < 0.03

# Width ratios
b6196 = math.sqrt(2.0) * s6196
ratio_b_CHp = b6196 / bCHp
ratio_s_6614 = s6196 / s6614
print(f"b_6196 = sqrt(2)*sigma_6196 range: [{b6196.min():.2f}, {b6196.max():.2f}] km/s")
print(f"b_6196 / b(CH+) range: [{ratio_b_CHp.min():.2f}, {ratio_b_CHp.max():.2f}], mean = {ratio_b_CHp.mean():.2f}")
print(f"sigma_6196 / sigma_6614 range: [{ratio_s_6614.min():.2f}, {ratio_s_6614.max():.2f}], mean = {ratio_s_6614.mean():.2f}")
assert ratio_b_CHp.min() > 2.0 and ratio_s_6614.min() > 1.5

# Thermal Doppler temperature floor T_kin = m * sigma^2 / k_B
for name_sp, mass_amu in [("HFHe+ (24 amu)", 24.0), ("NO2+ (30 amu)", 30.0), ("CrH+ (53 amu)", 53.0)]:
    T_th_min = (mass_amu * AMU_CGS) * (s6196.min() * 1e5)**2 / KB_CGS
    T_th_max = (mass_amu * AMU_CGS) * (s6196.max() * 1e5)**2 / KB_CGS
    print(f"  Pure thermal T_kin for {name_sp:15s}: [{T_th_min/1e5:.2f}, {T_th_max/1e5:.2f}] x 10^5 K")
    assert T_th_min > 1.2e5

# Deconvolved intrinsic rotational width of 6196 A
# UVES red arm R ~ 100,000 => FWHM_inst = 3.0 km/s => sigma_inst = 3.0 / 2.35482 = 1.274 km/s
sigma_inst_kms = (C_KMS / 100000.0) / (2.0 * math.sqrt(2.0 * math.log(2.0)))
sigma_turb_CHp = bCHp / math.sqrt(2.0)  # Gaussian sigma equivalent of CH+ Doppler b
s6196_rot_kms = np.sqrt(s6196**2 - sigma_turb_CHp**2 - sigma_inst_kms**2)
# Also test deconvolving Bhatt+'s sigma_6614 directly (which already combines turbulence + inst!)
s6196_rot_vs6614_kms = np.sqrt(s6196**2 - s6614**2)

nu_6196 = 16135.2  # cm^-1
s6196_rot_cm = s6196_rot_kms * nu_6196 / C_KMS
fwhm6196_rot_cm = s6196_rot_cm * (2.0 * math.sqrt(2.0 * math.log(2.0)))
print(f"\nDeconvolved 6196 A rotational Gaussian width (removing CH+ b/sqrt(2) & R=100k):")
print(f"  sigma_rot = [{s6196_rot_kms.min():.2f}, {s6196_rot_kms.max():.2f}] km/s "
      f"= [{s6196_rot_cm.min():.4f}, {s6196_rot_cm.max():.4f}] cm^-1 "
      f"(FWHM_rot = [{fwhm6196_rot_cm.min():.3f}, {fwhm6196_rot_cm.max():.3f}] cm^-1)")
T_ratio_6196 = (s6196_rot_cm.max() / s6196_rot_cm.min())**2
T_ratio_6196_vs6614 = (s6196_rot_vs6614_kms.max() / s6196_rot_vs6614_kms.min())**2
print(f"  Implied T_max/T_min (6196) = {T_ratio_6196:.2f} (CH+ deconv) | {T_ratio_6196_vs6614:.2f} (6614 deconv)")
assert 2.3 < T_ratio_6196 < 3.0 and 2.5 < T_ratio_6196_vs6614 < 3.8

# Correlations + deterministic Monte Carlo uncertainty propagation (N=20,000)
rng = np.random.default_rng(42)
N_MC = 20000

def corr_report(label, x, ex, y, ey):
    r, pr = stats.pearsonr(x, y)
    rho, prho = stats.spearmanr(x, y)
    # Propagate measurement errors
    xm = x[None, :] + rng.normal(0.0, 1.0, (N_MC, len(x))) * ex[None, :]
    ym = y[None, :] + rng.normal(0.0, 1.0, (N_MC, len(y))) * ey[None, :]
    xm_c = xm - xm.mean(axis=1, keepdims=True)
    ym_c = ym - ym.mean(axis=1, keepdims=True)
    rmc = np.sum(xm_c * ym_c, axis=1) / np.sqrt(np.sum(xm_c**2, axis=1) * np.sum(ym_c**2, axis=1))
    r_med = np.median(rmc)
    r_lo, r_hi = np.percentile(rmc, [16, 84])
    frac_same_sign = np.mean(rmc < 0) if r < 0 else np.mean(rmc > 0)
    print(f"  {label:38s}: r={r:+.3f} (p={pr:.4f}), rho={rho:+.3f} (p={prho:.4f}) | "
          f"MC r={r_med:+.3f} [{r_lo:+.3f},{r_hi:+.3f}], P(sign)={100*frac_same_sign:.1f}%")
    return r, pr, rho, prho

es6196_rot = np.sqrt((s6196 * es6196)**2 + (0.5 * bCHp * ebCHp)**2) / s6196_rot_kms

print("\nCross-survey correlation matrix (12 identical EDIBLES single-cloud sightlines):")
r_s61_s66, p_s61_s66, rho_s61_s66, prho_s61_s66 = corr_report("sigma_6196 vs sigma_6614", s6196, es6196, s6614, es6614)
r_s61_CHp, p_s61_CHp, rho_s61_CHp, _ = corr_report("sigma_6196 vs b(CH+)", s6196, es6196, bCHp, ebCHp)
r_s61_T66, p_s61_T66, _, _ = corr_report("sigma_6196 vs T_rot(6614)", s6196, es6196, T6614, eT6614)
r_s61_5797, p_s61_5797, _, _ = corr_report("sigma_6196 vs dnu_PR(5797)", s6196, es6196, dnu5797, ednu5797)
r_s61_6379, p_s61_6379, _, _ = corr_report("sigma_6196 vs dnu_PR(6379)", s6196, es6196, dnu6379, ednu6379)
r_rot_5797, p_rot_5797, rho_rot_5797, prho_rot_5797 = corr_report(
    "sigma_rot(6196) vs dnu_PR(5797)", s6196_rot_kms, es6196_rot, dnu5797, ednu5797)
r_rot_T66, p_rot_T66, _, _ = corr_report("sigma_rot(6196) vs T_rot(6614)", s6196_rot_kms, es6196_rot, T6614, eT6614)
r_rot_6379, p_rot_6379, _, _ = corr_report("sigma_rot(6196) vs dnu_PR(6379)", s6196_rot_kms, es6196_rot, dnu6379, ednu6379)
es6196_rot66 = np.sqrt((s6196 * es6196)**2 + (s6614 * es6614)**2) / s6196_rot_vs6614_kms
r_r66_5797, p_r66_5797, rho_r66_5797, prho_r66_5797 = corr_report(
    "sigma_rot(6196,-s6614) vs dnu_PR(5797)", s6196_rot_vs6614_kms, es6196_rot66, dnu5797, ednu5797)
r_r66_T66, p_r66_T66, _, _ = corr_report(
    "sigma_rot(6196,-s6614) vs T_rot(6614)", s6196_rot_vs6614_kms, es6196_rot66, T6614, eT6614)
r_T61_6379, p_T61_6379, _, _ = corr_report("T_rot(6196,side) vs dnu_PR(6379)", T6196, eT6196, dnu6379, ednu6379)
r_T61_5797, p_T61_5797, rho_T61_5797, prho_T61_5797 = corr_report(
    "T_rot(6196,side) vs dnu_PR(5797)", T6196, eT6196, dnu5797, ednu5797)
r_T61_s61, p_T61_s61, _, _ = corr_report("T_rot(6196,side) vs sigma_6196", T6196, eT6196, s6196, es6196)

# Sensitivity check: HD 144470 b(CH+) = 2.9 km/s (Bhatt+ Fig. 6) vs 2.4 km/s (Table 4)
bCHp_fig6 = bCHp.copy()
bCHp_fig6[2] = 2.9
s6196_rot_fig6 = np.sqrt(s6196**2 - 0.5 * bCHp_fig6**2 - sigma_inst_kms**2)
r_sens_CHp, _ = stats.pearsonr(s6196, bCHp_fig6)
r_sens_5797, p_sens_5797 = stats.pearsonr(s6196_rot_fig6, dnu5797)
print(f"  Sensitivity (HD144470 b_CH+=2.9 Fig.6): r(s6196,bCH+)={r_sens_CHp:+.3f}, "
      f"r(s_rot,5797)={r_sens_5797:+.3f} (p={p_sens_5797:.4f})")

assert r_s61_s66 < -0.60 and p_s61_s66 < 0.03
assert rho_s61_s66 < -0.65 and prho_s61_s66 < 0.02
assert r_rot_5797 > 0.72 and p_rot_5797 < 0.01
assert r_r66_5797 > 0.65 and p_r66_5797 < 0.02
assert r_T61_6379 < -0.55 and p_T61_6379 < 0.05

# Exact numerical rotational-contour variance & size calibration for 6196 A
# Compute exact stick-spectrum second moment sigma_rot / sqrt(B * T_rot) for:
# (a) Linear parallel band (Sigma->Sigma, P+R),
# (b) Linear perpendicular band (Sigma->Pi, P+Q+R),
# (c) Spherical top (fullerene cage, g_J = (2J+1)^2, P+Q+R equal weight 1/3 each),
# (d) Oblate symmetric top (planar PAH, B = 2C, perpendicular transition Delta K = +-1, Bhatt+ 2025 Eq. 1-9).
def contour_sigma_coeff(model_type, B_test=0.0025, T_test=85.0):
    """Return exact c_model = sigma_cm / sqrt(B * T_rot) from full stick-spectrum second moment."""
    J_max = int(min(400, 12.0 * math.sqrt(T_test / (HC_OVER_KB * B_test)) + 30))
    Js = np.arange(0, J_max + 1, dtype=float)
    if model_type == "linear_parallel":
        # E(J)=B J(J+1), R(J) at +2B(J+1) with S_R=J+1, P(J) at -2BJ with S_P=J
        w_boltz = np.exp(-HC_OVER_KB * B_test * Js * (Js + 1.0) / T_test)
        nu_R = 2.0 * B_test * (Js + 1.0); I_R = (Js + 1.0) * w_boltz
        nu_P = -2.0 * B_test * Js[1:];    I_P = Js[1:] * w_boltz[1:]
        nus = np.concatenate([nu_P, nu_R]); Is = np.concatenate([I_P, I_R])
    elif model_type == "linear_perp":
        # Sigma->Pi: S_R=(J+2)/4, S_Q=(2J+1)/4 (J>=1), S_P=(J-1)/4 (J>=2)
        w_boltz = np.exp(-HC_OVER_KB * B_test * Js * (Js + 1.0) / T_test)
        nu_R = 2.0 * B_test * (Js + 1.0); I_R = 0.25 * (Js + 2.0) * w_boltz
        nu_Q = np.zeros_like(Js[1:]);     I_Q = 0.25 * (2.0 * Js[1:] + 1.0) * w_boltz[1:]
        nu_P = -2.0 * B_test * Js[2:];    I_P = 0.25 * (Js[2:] - 1.0) * w_boltz[2:]
        nus = np.concatenate([nu_P, nu_Q, nu_R]); Is = np.concatenate([I_P, I_Q, I_R])
    elif model_type == "spherical_top_pqr":
        # Spherical top T1u <- A1g (e.g. C60): g_J = (2J+1)^2, P/Q/R branch weights (2J-1),(2J+1),(2J+3)
        w_boltz = (2.0 * Js + 1.0) * np.exp(-HC_OVER_KB * B_test * Js * (Js + 1.0) / T_test)
        nu_R = 2.0 * B_test * (Js + 1.0); I_R = (2.0 * Js + 3.0) * w_boltz
        nu_Q = np.zeros_like(Js[1:]);     I_Q = (2.0 * Js[1:] + 1.0) * w_boltz[1:]
        nu_P = -2.0 * B_test * Js[1:];    I_P = (2.0 * Js[1:] - 1.0) * w_boltz[1:]
        nus = np.concatenate([nu_P, nu_Q, nu_R]); Is = np.concatenate([I_P, I_Q, I_R])
    elif model_type == "oblate_top_perp":
        # Planar oblate top B = 2C, E(J,K) = B J(J+1) - (B/2) K^2, Delta K = +-1 (Bhatt+ 2025 Eq. 1-8)
        C_test = 0.5 * B_test
        J_max_ob = min(200, int(9.0 * math.sqrt(T_test / (HC_OVER_KB * B_test)) + 20))
        num_var, den_I, num_mean = 0.0, 0.0, 0.0
        for J in range(0, J_max_ob + 1):
            Ks = np.arange(-J, J + 1, dtype=float)
            w = (2.0 * J + 1.0) * np.exp(-HC_OVER_KB * (B_test * J * (J + 1.0) + (C_test - B_test) * Ks**2) / T_test)
            for dK in (+1.0, -1.0):
                # R (dJ=+1), Q (dJ=0), P (dJ=-1)
                dE_K = (C_test - B_test) * (2.0 * dK * Ks + 1.0)
                # R:
                A_R = (J + 2.0 + dK * Ks) * (J + 1.0 + dK * Ks) / ((J + 1.0) * (2.0 * J + 1.0))
                nu_R = 2.0 * B_test * (J + 1.0) + dE_K
                IR = np.maximum(A_R, 0.0) * w
                # Q:
                if J >= 1:
                    A_Q = (J + 1.0 + dK * Ks) * (J - dK * Ks) / (J * (J + 1.0))
                    nu_Q = dE_K
                    IQ = np.maximum(A_Q, 0.0) * w
                else:
                    nu_Q, IQ = np.zeros(1), np.zeros(1)
                # P:
                if J >= 1:
                    A_P = (J - 1.0 - dK * Ks) * (J - dK * Ks) / (J * (2.0 * J + 1.0))
                    nu_P = -2.0 * B_test * J + dE_K
                    IP = np.maximum(A_P, 0.0) * w
                else:
                    nu_P, IP = np.zeros(1), np.zeros(1)
                for nu_b, Ib in [(nu_R, IR), (nu_Q, IQ), (nu_P, IP)]:
                    den_I += np.sum(Ib)
                    num_mean += np.sum(Ib * nu_b)
                    num_var += np.sum(Ib * nu_b**2)
        mean_nu = num_mean / den_I
        sigma_cm = math.sqrt(num_var / den_I - mean_nu**2)
        return sigma_cm / math.sqrt(B_test * T_test)
    mean_nu = np.sum(Is * nus) / np.sum(Is)
    sigma_cm = math.sqrt(np.sum(Is * (nus - mean_nu)**2) / np.sum(Is))
    return sigma_cm / math.sqrt(B_test * T_test)

print("\nExact synthetic rotational-contour calibration for 6196 A (median sigma_rot = "
      f"{np.median(s6196_rot_cm):.4f} cm^-1, range [{s6196_rot_cm.min():.4f}, {s6196_rot_cm.max():.4f}] cm^-1):")
s_rot_med = float(np.median(s6196_rot_cm))
s_rot_max = float(np.max(s6196_rot_cm))
# Analytical continuum limits check: linear_parallel = 2/sqrt(HC_OVER_KB), linear_perp = sqrt(2/HC_OVER_KB)
c_lp_ana = 2.0 / math.sqrt(HC_OVER_KB)
c_lperp_ana = math.sqrt(2.0 / HC_OVER_KB)
assert abs(contour_sigma_coeff("linear_parallel") / c_lp_ana - 1.0) < 0.01
assert abs(contour_sigma_coeff("linear_perp") / c_lperp_ana - 1.0) < 0.01
for mtype in ["linear_parallel", "linear_perp", "spherical_top_pqr", "oblate_top_perp"]:
    c_m = contour_sigma_coeff(mtype)
    BT_med = (s_rot_med / c_m)**2
    B_85K = BT_med / 85.0
    B_20K = BT_med / 20.0
    B_cmb_med = BT_med / T_CMB
    B_cmb_max = (s_rot_max / c_m)**2 / T_CMB
    print(f"  {mtype:18s}: c={c_m:.4f} cm^-1/(cm^-1 K)^0.5 | B*T_med={BT_med:.4f} cm^-1 K | "
          f"B(85K)={B_85K*1e3:.2f}e-3, B(20K)={B_20K*1e3:.2f}e-3, "
          f"B_med(T_CMB)={B_cmb_med:.4f}, B_max(T_CMB)={B_cmb_max:.4f} cm^-1")
    assert B_cmb_med < 0.06 and B_cmb_max < 0.11  # >=18x smaller than EDIBLES X B'' = 1.94 cm^-1 even at T_CMB!

# Size estimates for 6196 A at B = B(85 K) and B(20 K):
# - Compact planar PAH (coronene C24H12 B=0.0111 cm^-1, circumcoronene C54H18 B=0.0022 cm^-1; Bhatt+ 2025):
#   B_PAH ~ 0.0111 * (24 / N_C)^2  =>  N_C ~ 24 * sqrt(0.0111 / B)  (check C54: 24*sqrt(0.0111/0.0022)=53.9!)
# - Fullerene cage (C60 B = 0.0028 cm^-1; B ~ 0.0028 * (60 / N_C)^2  =>  N_C ~ 60 * sqrt(0.0028 / B))
# - Linear carbon chain C_n (r_CC = 1.28 A => I = (1/12) m_C N_C (N_C^2 - 1) r_CC^2, B = h/(8 pi^2 c I))
c_obl = contour_sigma_coeff("oblate_top_perp")
c_sph = contour_sigma_coeff("spherical_top_pqr")
c_lin = contour_sigma_coeff("linear_parallel")
B_6196_obl_85 = (s_rot_med / c_obl)**2 / 85.0
B_6196_sph_85 = (s_rot_med / c_sph)**2 / 85.0
B_6196_lin_20 = (s_rot_med / c_lin)**2 / 20.0
NC_pah_85 = 24.0 * math.sqrt(0.0111 / B_6196_obl_85)
NC_cage_85 = 60.0 * math.sqrt(0.0028 / B_6196_sph_85)
# Linear C_n: B(N_C) = h / (8 pi^2 c * (1/12) * 12*AMU * N_C*(N_C^2-1) * (1.28e-8)^2)
B_lin_chain = lambda n: H_CGS / (8.0 * math.pi**2 * C_CGS * (AMU_CGS * n * (n**2 - 1.0) * (1.28e-8)**2))
NC_lin_20 = brentq(lambda n: B_lin_chain(n) - B_6196_lin_20, 3.0, 50.0)
print(f"  Implied 6196 A carrier size: planar PAH (85 K) ~ {NC_pah_85:.0f} C atoms "
      f"(B={B_6196_obl_85*1e3:.2f}e-3 cm^-1); fullerene cage (85 K) ~ {NC_cage_85:.0f} C atoms; "
      f"linear C_n (20 K) ~ {NC_lin_20:.1f} C atoms")

# ==============================================================================
# MODULE 4: Cosmic Abundance, Depletion & Photodetachment Audit (EDIBLES X T5/T8)
# ==============================================================================
print("\n[MODULE 4] ELEMENTAL ABUNDANCE, DEPLETION & STABILITY AUDIT (EDIBLES X TABLES 5 & 8)")
print("-" * 78)

# Required (N / N_H) * f from Friedman+ (2011) Table 4 (6196) & Ebenbichler+ (2025) Table 1 ratios
# Scale W_lambda(6440) and W_lambda(6623) using Table 1 intensity ratios I(6440)=0.18, I(6623)=0.13
# (matching similar profile width sigma ~ 7 km/s):
Nf_NH_6196 = Nf_over_NH_6196
Nf_NH_6440 = Nf_NH_6196 * 0.18 * (6196.0 / 6439.5)**2
Nf_NH_6623 = Nf_NH_6196 * 0.13 * (6196.0 / 6622.8)**2
print(f"Required (N/N_H)*f: 6196 A = {Nf_NH_6196:.3e}, 6440 A = {Nf_NH_6440:.3e}, 6623 A = {Nf_NH_6623:.3e}")

# Asplund et al. (2021, A&A 653, A141, Table 2) solar photospheric log10(X/H) + 12
solar_A21 = {
    "C":  8.46, "N": 7.83, "O": 8.69, "F": 4.40,
    "K":  5.07, "Ca": 6.30, "Cr": 5.62, "Sr": 2.83,
}
# Jenkins (2009, ApJ 700, 1299, Table 4) exact depletion formula:
# [X_gas/H] = B_X + A_X * (F_* - z_X)
# For EDIBLES X single-cloud stars in Jenkins (2009):
#   HD23180 (0.84), HD24398 (0.88), HD144470 (0.81), HD147165 (0.76),
#   HD149757 (1.05), HD170740 (1.02), HD184915 (0.88), HD185418 (0.79) => median F_* = 0.86
F_star_edibles = np.array([0.84, 0.88, 0.81, 0.76, 1.05, 1.02, 0.88, 0.79])
F_med = float(np.median(F_star_edibles))
# Jenkins 2009 Table 4 for Cr: A_Cr = -1.447, B_Cr = -1.508, z_Cr = 0.470
depl_Cr_med = -1.508 + (-1.447) * (F_med - 0.470)  # dex
depl_Cr_zOph = -1.508 + (-1.447) * (1.05 - 0.470)  # dex
Cr_gas_med = 10.0**(solar_A21["Cr"] - 12.0 + depl_Cr_med)
Cr_gas_zOph = 10.0**(solar_A21["Cr"] - 12.0 + depl_Cr_zOph)
# Snow et al. (2007, ApJ 655, 285, Table 5) interstellar F I depletion: median ~ -0.34 dex (range -0.59 to +0.08)
F_gas_solar = 10.0**(solar_A21["F"] - 12.0)
F_gas_depl = F_gas_solar * 10.0**(-0.34)
Sr_solar = 10.0**(solar_A21["Sr"] - 12.0)
K_solar = 10.0**(solar_A21["K"] - 12.0)
Ca_solar = 10.0**(solar_A21["Ca"] - 12.0)

print(f"Jenkins (2009) F_* across 8 EDIBLES X sightlines: [{F_star_edibles.min():.2f}, {F_star_edibles.max():.2f}], "
      f"median F_* = {F_med:.2f}")
print(f"  Cr gas-phase abundance: depl = {depl_Cr_med:.2f} dex (median) / {depl_Cr_zOph:.2f} dex (zeta Oph) "
      f"=> Cr_gas/H = {Cr_gas_med:.2e} / {Cr_gas_zOph:.2e}")
print(f"  CrH+ (6623 A): requires {100*Nf_NH_6623/(0.01*Cr_gas_med):.1f}% of ALL gas-phase Cr at f=0.01 "
      f"({100*Nf_NH_6623/(0.01*Cr_gas_zOph):.1f}% in zeta Oph)!")
print(f"  SrH- (6623 A): solar Sr/H = {Sr_solar:.2e} (UNDEPLETED!) => requires {100*Nf_NH_6623/(0.01*Sr_solar):.1f}% "
      f"of ALL solar Sr at f=0.01 BEFORE dust depletion & anion photodetachment!")
print(f"  HFHe+ (6196 A): F_gas/H = {F_gas_depl:.2e} (Snow+07 -0.34 dex) => requires "
      f"{100*Nf_NH_6196/(0.01*F_gas_depl):.1f}% of ALL gas-phase F at f=0.01; "
      f"even at f=1, steady-state [HFHe+]/[HF] <= k_L n(He+)/(alpha_DR n_e) ~ 2e-7 => deficit > 10^4x!")
# Diatomic hydride anion photodetachment vs REA benchmark (NIST SRD 69 + UMIST RATE22):
# NIST SRD 69: EA(CaH) = 0.930 +/- 0.050 eV => lambda_th = 1333 nm (1.33 um)
# UMIST RATE22: PH(H-, EA=0.754 eV) = 1.52e-7 exp(-1.24 A_V) s^-1; PH(CH-, EA=1.24 eV) = 1.45e-8 exp(-1.5 A_V) s^-1
# UMIST RATE22: REA(C2) = 2.00e-15 (T/300)^-0.5; REA(CN) = 7.00e-16 cm^3 s^-1
ea_CaH_eV = 0.930
lam_th_CaH_nm = EV_TO_NM / ea_CaH_eV
k_rea_diat_70 = 2.00e-15 * (70.0 / 300.0)**(-0.5)
Gamma_pd_hydride_Av1 = 1.45e-8 * math.exp(-1.5 * 1.0)  # conservative CH- (higher EA=1.24 eV) at A_V=1
anion_frac_diat = k_rea_diat_70 * 0.02 / Gamma_pd_hydride_Av1
print(f"  Anions (CaH-, KH-, SrH-): NIST EA(CaH)={ea_CaH_eV:.3f} eV (lam_th={lam_th_CaH_nm:.0f} nm); "
      f"UMIST RATE22 diatomic REA/PH at n_e=0.02, A_V=1 => [XH-]/[XH] ~ {anion_frac_diat:.2e}")
assert anion_frac_diat < 1e-7
# Deuterides (Table 8): cosmic D/H ~ 2e-5
DH_cosmic = 2.0e-5
print(f"  Deuterides (Table 8, e.g. SrD- for 6196 A): solar Sr*(D/H) = {Sr_solar*DH_cosmic:.2e} vs "
      f"(N/N_H)*f = {Nf_NH_6196:.2e} => deficit {Nf_NH_6196/(Sr_solar*DH_cosmic):.0f}x even at f=1, zero depletion!")
assert Nf_NH_6623 / (0.01 * Cr_gas_zOph) > 0.10
assert Nf_NH_6623 / (0.01 * Sr_solar) > 0.35
assert Nf_NH_6196 / (0.01 * F_gas_depl) > 0.20

# ==============================================================================
# MODULE 5: Spectroscopic & Astrochemical Audit of Cyclic C4+ for 5039 A
#           (Krasnokutski et al. 2025, ApJ 982, 34, arXiv:2503.15725)
# ==============================================================================
print("\n[MODULE 5] CYCLIC C4+ AUDIT (KRASNOKUTSKI ET AL. 2025, ApJ 982, 34)")
print("-" * 78)

# 5A. Exact Table A1 audit (p. 15 of arXiv:2503.15725): cyclic C4+ (D_2h, ground state 2B_3u)
c4p_cyclic_tA1 = [
    # (State_sym, spin_mult, E_eV, printed_nm)
    ("2B3u", 2, 0.00, None),
    ("4B1u", 4, 0.49, 1569),
    ("2B2g", 2, 0.79, 1181),
    ("2Ag",  2, 1.05,  620),
    ("2B1u", 2, 2.00,  475),
    ("4Au",  4, 2.61,  437),
    ("2B1u", 2, 2.84,  434),
    ("2Au",  2, 2.86,  380),
    ("4B1u", 4, 3.26,  377),
    ("2Ag",  2, 3.29,  331),
    ("2B3g", 2, 3.75,  329),
    ("2B2u", 2, 3.77,  325),
    ("4B1g", 4, 3.81,  320),
    ("2B1g", 2, 3.88,  308),
    ("4B1g", 4, 4.03,  306),
]

# Exact D_2h character table (irreps as 8-element vectors over {E, C2z, C2y, C2x, i, s_xy, s_xz, s_yz})
D2h_chars = {
    "Ag":  np.array([1,  1,  1,  1,  1,  1,  1,  1]),
    "B1g": np.array([1,  1, -1, -1,  1,  1, -1, -1]),
    "B2g": np.array([1, -1,  1, -1,  1, -1,  1, -1]),
    "B3g": np.array([1, -1, -1,  1,  1, -1, -1,  1]),
    "Au":  np.array([1,  1,  1,  1, -1, -1, -1, -1]),
    "B1u": np.array([1,  1, -1, -1, -1, -1,  1,  1]),
    "B2u": np.array([1, -1,  1, -1, -1,  1, -1,  1]),
    "B3u": np.array([1, -1, -1,  1, -1,  1,  1, -1]),
}
# Dipole operator in D_2h transforms as B3u (x), B2u (y), B1u (z)
dipole_irreps = ["B3u", "B2u", "B1u"]

def is_d2h_dipole_allowed(irrep_g, spin_g, irrep_e, spin_e):
    if spin_g != spin_e:
        return False, "spin-forbidden"
    prod = D2h_chars[irrep_g] * D2h_chars[irrep_e]
    for dip in dipole_irreps:
        if np.array_equal(prod, D2h_chars[dip]):
            return True, f"allowed ({dip})"
    if irrep_e.endswith("u") == irrep_g.endswith("u"):
        return False, "Laporte (u<->u) forbidden"
    return False, "symmetry-forbidden"

print("Table A1 cyclic C4+ (D_2h, ground 2B3u) exact wavelength & selection-rule audit:")
print(f"  {'State':>6s} {'E(eV)':>6s} {'Exact nm':>9s} {'Printed nm':>11s} {'Next-row nm':>12s} {'Selection rule':>26s}")
shifted_matches = 0
visible_allowed = 0
for idx in range(1, len(c4p_cyclic_tA1)):
    st, mult, E_ev, pr_nm = c4p_cyclic_tA1[idx]
    irrep = st[1:]
    ex_nm = EV_TO_NM / E_ev
    allowed, reason = is_d2h_dipole_allowed("B3u", 2, irrep, mult)
    if 380.0 <= ex_nm <= 750.0 and allowed:
        visible_allowed += 1
    next_exact = EV_TO_NM / c4p_cyclic_tA1[idx + 1][2] if idx + 1 < len(c4p_cyclic_tA1) else float("nan")
    if idx + 1 < len(c4p_cyclic_tA1) and abs(pr_nm - round(next_exact)) <= 1:
        shifted_matches += 1
    print(f"  {st:>6s} {E_ev:6.2f} {ex_nm:9.1f} {pr_nm:11d} {next_exact:12.1f} {reason:>26s}")

print(f"  Table A1 1-row upward shift verified on {shifted_matches}/13 adjacent rows (last row 4.03->308 vs 306 nm).")
print(f"  Electric-dipole allowed transitions in visible window [380, 750] nm for D_2h cyclic C4+: {visible_allowed}")
assert shifted_matches == 13
assert visible_allowed == 0

# Verify linear C4+ column in Table A1 has NO shift (sample check)
for E_lin, pr_lin in [(0.17, 7293), (0.35, 3542), (1.24, 1000), (2.39, 519), (2.89, 429), (3.77, 329)]:
    assert abs(round(EV_TO_NM / E_lin) - pr_lin) <= 1

# 5B. Exact Astrochemical Steady-State Bounds Toward HD 183143 (UMIST RATE22 + Oka+ 2003)
W_5039_A = 0.38   # A (Krasnokutski+ 2025 p. 8, citing Jenniskens & Desert 1994)
lam_5039_A = 5039.6
f_5039 = 0.01
N_C4p_req = COG_PREF_ANG * W_5039_A / (lam_5039_A**2 * f_5039)
print(f"\nHD 183143 required N(C4+) (W=0.38 A, f=0.01, lam=5039.6 A): {N_C4p_req:.3e} cm^-2 (paper: 1.7e14)")
assert abs(N_C4p_req / 1.7e14 - 1.0) < 0.01

# Oka et al. (2003, ApJ 582, 823, Table 2 fn. a) 3-sigma C3 non-detection toward HD 183143:
# W_lambda(Q-pileup) < 3.0 mA at 4051.6 A, f = 0.016, factor 2 for Q-branch half-band (Oka+ Eq. p. 826)
N_C3_lim_183143 = 2.0 * COG_PREF_ANG * 3.0e-3 / (4051.6**2 * 0.016)
N_C3_204827 = 1.04e13  # Oka+ 2003 Table 2: (10.4 +/- 0.5)e12 cm^-2
print(f"Oka+ (2003) HD 183143 3-sigma limit N(C3) < {N_C3_lim_183143:.3e} cm^-2 (paper: 2.6e12); "
      f"HD 204827 = {N_C3_204827:.2e} cm^-2")
assert abs(N_C3_lim_183143 / 2.6e12 - 1.0) < 0.02

# Official UMIST RATE22 (Millar et al. 2024, A&A 682, A109, rate22_final.rates):
#   #1348 DR: C4+ + e- -> C2 + C2 : 1.20e-7 (T/300)^-0.50
#   #1349 DR: C4+ + e- -> C3 + C  : 1.80e-7 (T/300)^-0.50  => alpha_DR_tot = 3.00e-7 (T/300)^-0.50
#   #8567 RA: C+ + C3  -> C4+ + hv: 1.00e-13 (T/300)^-1.00
#   #2109 IN: C+ + C3H -> C4+ + H : 1.00e-9 (T/300)^-0.50
#   #3224 IN: H2 + C4+ -> C4H+ + H: 3.00e-10
#   #1316 DR: C3+ + e- -> C2 + C  : 3.00e-7 (T/300)^-0.50
#   #8111 PH: C3 + hv  -> C3+ + e-: 1.40e-10 exp(-4.03 A_V) s^-1 (Heays+ 2017)
#   #8110 PH: C3 + hv  -> C2 + C  : 4.97e-9  exp(-2.39 A_V) s^-1
#   #8121+#8122 PH: C4 + hv -> frags: 8.50e-9 exp(-2.22 A_V) s^-1
T_diff = 70.0
alpha_DR_C4p_70 = 3.00e-7 * (T_diff / 300.0)**(-0.50)
k_RA_C3_70 = 1.00e-13 * (T_diff / 300.0)**(-1.00)
k_IN_C3H_70 = 1.00e-9 * (T_diff / 300.0)**(-0.50)

# Density-independent steady-state bounds (granting k_H2 = 0 AND n(C+)/n(e-) <= 1):
ratio_RA = k_RA_C3_70 / alpha_DR_C4p_70
N_C4p_max_RA = ratio_RA * N_C3_lim_183143

# Strictly temperature- AND density-independent ceiling for ion-dipole formation (#2109 / #1348+#1349):
ratio_IN_exact = 1.00e-9 / 3.00e-7  # (T/300)^-0.5 cancels identically!
N_C4p_max_IN_1x = ratio_IN_exact * N_C3_lim_183143
N_C4p_max_IN_10x = ratio_IN_exact * (10.0 * N_C3_lim_183143)

# Ionization fraction test: refuting "C60+-like high ionization fraction"
n_e_typ = 0.02  # cm^-3 (diffuse cloud n_H ~ 100 cm^-3, x_e ~ 2e-4)
ion_frac_C3_Av0 = 1.40e-10 / (alpha_DR_C4p_70 * n_e_typ)
ion_frac_C3_Av1 = (1.40e-10 * math.exp(-4.03 * 1.0)) / (alpha_DR_C4p_70 * n_e_typ)
# Generous C4 photoionization ceiling: 1e-9 exp(-3 A_V) s^-1, with Maier+ (2002) N(C4) < 1e13 cm^-2
ion_frac_C4_Av0 = 1.0e-9 / (alpha_DR_C4p_70 * n_e_typ)
ion_frac_C4_Av1 = (1.0e-9 * math.exp(-3.0 * 1.0)) / (alpha_DR_C4p_70 * n_e_typ)
N_C4p_pi_Av0 = ion_frac_C4_Av0 * 1.0e13
N_C4p_pi_Av1 = ion_frac_C4_Av1 * 1.0e13

print(f"\nUMIST RATE22 steady-state bounds for C4+ toward HD 183143 (k_H2=0 best case, T=70 K):")
print(f"  alpha_DR(C4+, 70 K) = {alpha_DR_C4p_70:.3e} cm^3 s^-1 (tau_DR = {1/(alpha_DR_C4p_70*n_e_typ*3.1557e7):.2f} yr at n_e=0.02)")
print(f"  1) C3 + C+ RA (#8567):    N(C4+)/N(C3) <= {ratio_RA:.2e} => N(C4+) < {N_C4p_max_RA:.2e} cm^-2 "
      f"(deficit {N_C4p_req/N_C4p_max_RA:.2e}x)")
print(f"  2) C3H + C+ IN (#2109):   N(C4+)/N_prec <= {ratio_IN_exact:.5f} (EXACT, T- & n-independent!)")
print(f"     - N_prec = N(C3) < 2.6e12:    N(C4+) < {N_C4p_max_IN_1x:.2e} cm^-2 (deficit {N_C4p_req/N_C4p_max_IN_1x:.0f}x)")
print(f"     - N_prec = 10*N(C3) < 2.6e13: N(C4+) < {N_C4p_max_IN_10x:.2e} cm^-2 (deficit {N_C4p_req/N_C4p_max_IN_10x:.0f}x)")
print(f"  3) C3 photoionization (UMIST #8111, n_e=0.02): n(C3+)/n(C3) = {ion_frac_C3_Av0:.4f} (A_V=0), "
      f"{ion_frac_C3_Av1:.2e} (A_V=1)")
print(f"  4) C4 photoionization ceiling (zeta_pi=1e-9 e^-3Av, N(C4)<1e13): "
      f"N(C4+) < {N_C4p_pi_Av0:.2e} (A_V=0, deficit {N_C4p_req/N_C4p_pi_Av0:.0f}x), "
      f"< {N_C4p_pi_Av1:.2e} (A_V=1, deficit {N_C4p_req/N_C4p_pi_Av1:.0f}x)")

assert N_C4p_req / N_C4p_max_RA > 5e7
assert N_C4p_req / N_C4p_max_IN_1x > 1.5e4
assert N_C4p_req / N_C4p_max_IN_10x > 1.5e3
assert N_C4p_req / N_C4p_pi_Av0 > 200.0
assert N_C4p_req / N_C4p_pi_Av1 > 4000.0

elapsed = time.perf_counter() - t0
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED IN {elapsed:.2f} s.")
print("=" * 78)
