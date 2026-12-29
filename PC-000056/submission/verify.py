#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000056 (PC-56):
Molecular carriers of the diffuse interstellar absorption bands.

Quantitative spectroscopic, radiative-collisional-chemical, cross-survey
statistical, elemental-budget, and astrochemical audit of two 2025 small-molecule
DIB carrier proposals, plus conditional rotational-contour size estimates for
the 6196 A DIB carrier:
  Part I:  Ebenbichler et al. (2025, A&A 695, A212, arXiv:2502.06386, EDIBLES X)
           small linear/diatomic carrier analysis for 6196, 6440, 6623 A:
             - Module 1: Ritz combination, open-shell Hund's case (a) inversion,
               conditional rigid-rotor Hill-Van Vleck audit of metastable HFHe+,
               and benchmark/model-uncertainty propagation against Dhont et al.
               (2004, J. Chem. Phys. 120, 103, doi:10.1063/1.1629672) He-HF+.
             - Module 2: 15-level radiative-collisional-chemical equilibrium
               (showing both the strongly polar exclusion and the weakly polar
               diffuse-cloud dipole window ~0.04-0.20 D).
             - Module 3: 12-sightline cross-survey test of CH+-like Doppler
               broadening (EDIBLES V + IX + X), verification of Kazmierczak et al.
               (2009, arXiv:1009.5192; 2010, arXiv:1009.5194), and conditional
               rotational-contour B_6196 and N_C estimates across geometries
               and rotational temperatures (16-129 C atoms).
             - Module 4: Complete species-by-species audit of all 7 Table 5 and
               all 25 Table 8 candidates (32 total), separating already-ruled-out
               ('f') species, hard elemental-budget violations, unfractionated
               cosmic D/H limits, and model-dependent chemical/stability limits
               (including explicit NO^2+, CrH+, HFHe+, hydride anions, and all
               25 deuterides).
  Part II: Krasnokutski et al. (2025, ApJ 982, 34, arXiv:2503.15725)
             - Module 5: Table A1 row-shift erratum, D_2h Laporte selection rules,
               and UMIST RATE22 + Oka et al. (2003) steady-state bounds for C4+.

Dependencies: Python 3 stdlib + numpy + scipy only. Zero file I/O, zero network.
"""

import math
import time
import numpy as np
from scipy import stats
from scipy.optimize import brentq

t0 = time.perf_counter()

# ==============================================================================
# Physical constants (CODATA 2018 / CGS & SI definitions)
# ==============================================================================
H_CGS = 6.62607015e-27                 # erg s
C_CGS = 2.99792458e10                  # cm s^-1
C_KMS = 2.99792458e5                   # km s^-1
KB_CGS = 1.380649e-16                  # erg K^-1
HC_OVER_KB = H_CGS * C_CGS / KB_CGS    # 1.4387768775 cm K
E_CHARGE_CGS = 4.803204712570263e-10   # statC (esu)
M_E_CGS = 9.1093837015e-28             # g
AMU_CGS = 1.66053906660e-24            # g
DEBYE_CGS = 1.0e-18                    # statC cm
EV_TO_NM = 1239.8419843320026          # h c / e in eV nm
EV_TO_K = 11604.51812                  # e / k_B in K eV^-1
T_CMB = 2.7255                         # K (Fixsen 2009, ApJ 707, 916)
HBAR2_OVER_2_AMU_A2_CM = H_CGS / (8.0 * math.pi**2 * C_CGS * AMU_CGS * 1.0e-16)  # 16.85763 cm^-1 u A^2

# Curve-of-growth prefactor: N * f = (m_e c^2 / (pi e^2)) * W_lambda / lambda^2
# With W_lambda and lambda in Angstrom (1 A = 1e-8 cm):
COG_PREF_ANG = (M_E_CGS * C_CGS**2 / (math.pi * E_CHARGE_CGS**2)) * 1.0e8  # 1.1296e20 cm^-2 A

print("=" * 80)
print("PC-000056 VERIFICATION SUITE (REVISED)")
print("=" * 80)

# ==============================================================================
# MODULE 1: Ritz Combination, Hund's Case (a) Inversion, HFHe+ Conditional Audit
#           & Dhont et al. (2004, doi:10.1063/1.1629672) He-HF+ Benchmark
# ==============================================================================
print("\n[MODULE 1] RITZ COMBINATION, HUND'S CASE (a) INVERSION & He-HF+/HFHe+ AUDIT")
print("-" * 80)

# Ebenbichler et al. (2025, EDIBLES X) Table 1 measurements (cm^-1 and relative intensities)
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
    """Hund's case (a) Honl-London factors for Delta_Omega = +1 (sum = (2J+1)/2)."""
    S_R = (J + Omega + 1.0) * (J + Omega + 2.0) / (4.0 * (J + 1.0))
    S_Q = 0.0 if J == 0.0 else (J - Omega) * (J + Omega + 1.0) * (2.0 * J + 1.0) / (4.0 * J * (J + 1.0))
    S_P = 0.0 if J == 0.0 else (J - Omega - 1.0) * (J - Omega) / (4.0 * J)
    return S_P, S_Q, S_R

def honl_london_delta_omega_0(J, Omega):
    """Hund's case (a) Honl-London factors for Delta_Omega = 0 (sum = 2J+1)."""
    S_R = ((J + 1.0)**2 - Omega**2) / (J + 1.0)
    S_Q = 0.0 if J == 0.0 else (Omega**2 * (2.0 * J + 1.0)) / (J * (J + 1.0))
    S_P = 0.0 if J == 0.0 else (J**2 - Omega**2) / J
    return S_P, S_Q, S_R

def honl_london_delta_omega_minus1(J, Omega):
    """Hund's case (a) Honl-London factors for Delta_Omega = -1 (sum = (2J+1)/2)."""
    S_R = (J - Omega + 1.0) * (J - Omega + 2.0) / (4.0 * (J + 1.0))
    S_Q = 0.0 if J == 0.0 else (J + Omega) * (J - Omega + 1.0) * (2.0 * J + 1.0) / (4.0 * J * (J + 1.0))
    S_P = 0.0 if J == 0.0 else (J + Omega - 1.0) * (J + Omega) / (4.0 * J)
    return S_P, S_Q, S_R

# Verify algebraic Honl-London sum rules across integer and half-integer J, Omega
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

for Omega in [0.5, 1.0, 1.5]:
    _, sq0, sr0 = honl_london_delta_omega_0(Omega, Omega)
    assert abs(sq0 / sr0 - Omega) < 1e-13
for Omega in [1.0, 1.5, 2.0]:
    spm, sqm, srm = honl_london_delta_omega_minus1(Omega, Omega)
    assert spm > 0 and sqm > 0 and srm > 0

# Check Sigma -> Sigma (J0=0) for 6196: reproduces Ebenbichler Table 2 & sub-CMB T_rot
dR_6196, s_dR_6196 = edibles_x_t1["6196"]["dR"]
abs_dQ_6196, s_dQ_6196 = abs(edibles_x_t1["6196"]["dQ"][0]), edibles_x_t1["6196"]["dQ"][1]
B_p_ss = (dR_6196 + abs_dQ_6196) / 6.0
B_pp_ss = abs_dQ_6196 / 2.0 - B_p_ss
T_star_ss = 2.0 * B_pp_ss * HC_OVER_KB
T_rot_ss = T_star_ss / math.log(2.0 / 0.15)
print(f"6196 Sigma->Sigma check: B''={B_pp_ss:.3f}, B'={B_p_ss:.3f} cm^-1, "
      f"T*={T_star_ss:.2f} K, T_rot(I+/I0=0.15)={T_rot_ss:.2f} K < T_CMB={T_CMB:.4f} K")
assert abs(B_pp_ss - 2.067) < 0.01 and abs(B_p_ss - 1.833) < 0.01 and T_rot_ss < T_CMB

# Ritz combination frequencies for all three systems under any Delta_Omega = +1 assignment
print("\nRitz ground-state rotational splitting (any Hund's case (a) Delta_Omega=+1):")
for name, d in edibles_x_t1.items():
    abs_dQ, sig_dQ = abs(d["dQ"][0]), d["dQ"][1]
    nu_ghz, sig_nu_ghz = abs_dQ * C_CGS / 1.0e9, sig_dQ * C_CGS / 1.0e9
    T_star, sig_T_star = abs_dQ * HC_OVER_KB, sig_dQ * HC_OVER_KB
    print(f"  DIB {name}: |dQ| = {abs_dQ:.2f} +/- {sig_dQ:.2f} cm^-1  |  "
          f"nu_rot = {nu_ghz:.2f} +/- {sig_nu_ghz:.2f} GHz  |  "
          f"dE/k_B = {T_star:.3f} +/- {sig_T_star:.3f} K")

# Full Hund's case (a) inversion table for 6196 A across J0 = 0, 1/2, 1, 3/2, 2
print("\nHund's case (a) Delta_Omega=+1 rigid-rotor inversion for 6196 A:")
print(f"  {'J0':>4s} {'Transition':>26s} {'B\" (cm^-1)':>16s} {'B\' (cm^-1)':>16s} "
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
    ratio_R1R0 = sr1 / sr0
    assert abs(ratio_QR - 1.0 / (J0 + 1.0)) < 1e-13
    assert abs(ratio_R1R0 - (J0 + 1.0) * (2.0 * J0 + 3.0) / ((J0 + 2.0) * (2.0 * J0 + 1.0))) < 1e-13
    T_rot = (abs_dQ_6196 * HC_OVER_KB) / math.log(ratio_R1R0 / I_ratio_6196)
    T_rots_6196[J0] = T_rot
    B_pp_table[J0] = (Bpp, sig_Bpp, Bp, sig_Bp)
    print(f"  {J0:4.1f} {labels_J0[J0]:>26s} {Bpp:7.3f}+/-{sig_Bpp:.3f} "
          f"{Bp:7.3f}+/-{sig_Bp:.3f} {ratio_QR:8.4f} {ratio_R1R0:10.4f} {T_rot:10.3f}")

T_rot_inf = (abs_dQ_6196 * HC_OVER_KB) / math.log(1.0 / I_ratio_6196)
print(f"  Inf  {'High-J limit':>26s} {'-> 0':>16s} {'-> 0':>16s} {'0.0000':>8s} {'1.0000':>10s} {T_rot_inf:10.3f}")
assert 4.86 < T_rots_6196[0.0] < 4.89 and 5.90 < T_rot_inf < 5.93
assert abs(B_pp_table[1.0][0] - 1.950) < 1e-6 and abs(B_pp_table[1.5][0] - 1.560) < 1e-6

# Benchmark against published full coupled-diabatic rovibronic calculations of He-HF+
# Lotrich et al. (2004, J. Chem. Phys. 120, 93, doi:10.1063/1.1629671) &
# Dhont et al. (2004, J. Chem. Phys. 120, 103, doi:10.1063/1.1629672)
mu_hehf = 3.3353        # u (Dhont+ Sec. II)
Re_hehf = 2.240         # A (global linear minimum He-H-F+, theta=0 deg, r_e=1.0011 A)
B0_HFp = 17.5779        # cm^-1 (HF+ monomer, Dhont+ Eq. 1)
A_HFp = -293.14         # cm^-1 (HF+ monomer, Dhont+ Eq. 1)
B_end_hehf = HBAR2_OVER_2_AMU_A2_CM / (mu_hehf * Re_hehf**2)
B_e_lin_hehf = 1.0 / (1.0 / B_end_hehf + 1.0 / B0_HFp)
# Dhont+ Table III (2Pi_3/2(0,0), parity e) & Table VI fitted constants:
E_dhont_32, E_dhont_52 = -1125.6274, -1121.1001
E_dhont_2Pi12_32, E_dhont_2Pi12_12 = -860.0766, -862.7696
dE_dhont_rot = E_dhont_52 - E_dhont_32           # 4.5273 cm^-1
SO_dhont_J32 = E_dhont_2Pi12_32 - E_dhont_32     # 265.55 cm^-1 (382.1 K)
B0_dhont = 0.9057                                # cm^-1 (Table VI, 2Pi_3/2(0,0))
B_stretch1_dhont = 0.8328                        # cm^-1 (Table VI, 2Pi_3/2(1,0))
B_stretch2_dhont = 0.7832                        # cm^-1 (Table VI, 2Pi_3/2(2,0))
shift_B0_vs_Be = 100.0 * (B0_dhont / B_e_lin_hehf - 1.0)
shift_B0_vs_Bend = 100.0 * (B0_dhont / B_end_hehf - 1.0)
shift_vs2_vs_Be = 100.0 * (B_stretch2_dhont / B_e_lin_hehf - 1.0)
print("\nPublished He-HF+ coupled-diabatic rovibronic benchmark (Dhont+ 2004, doi:10.1063/1.1629672):")
print(f"  Global minimum (linear He-H-F+): B_end(R_e)={B_end_hehf:.4f}, B_e(linear)={B_e_lin_hehf:.4f} cm^-1")
print(f"  Full rovibronic 2Pi_3/2(0,0): B_0={B0_dhont:.4f} cm^-1 ({shift_B0_vs_Be:+.2f}% vs B_e, {shift_B0_vs_Bend:+.2f}% vs B_end)")
print(f"  Table III spacing E(5/2)-E(3/2)={dE_dhont_rot:.4f} cm^-1 (far below 7.80 cm^-1); "
      f"SO gap={SO_dhont_J32:.2f} cm^-1 ({SO_dhont_J32*HC_OVER_KB:.1f} K)")
print(f"  Vibrational excitations: v_s=1 B={B_stretch1_dhont:.4f}, v_s=2 B={B_stretch2_dhont:.4f} cm^-1 ({shift_vs2_vs_Be:+.2f}% vs B_e)")
assert abs(dE_dhont_rot - 4.5273) < 1e-4 and abs(SO_dhont_J32 - 265.55) < 0.05
assert -5.5 < shift_B0_vs_Be < -4.5 and -10.5 < shift_B0_vs_Bend < -9.5

# Hill-Van Vleck 2Pi audit for EDIBLES X's single metastable candidate (HFHe+, B''=1.94 cm^-1)
# Explicitly separate conditional rigid-rotor significance (obs error only) from
# model-uncertainty-propagated significance (5-10% bending/rovibronic B'' uncertainty).
def hill_van_vleck_2pi(J, B, A):
    """Hill-Van Vleck rigid-rotor eigenvalues for a 2Pi state (inverted for A < 0)."""
    Y = A / B
    disc = math.sqrt(4.0 * (J + 0.5)**2 + Y * (Y - 4.0))
    return (B * ((J + 0.5)**2 - 1.0 - 0.5 * disc),
            B * ((J + 0.5)**2 - 1.0 + 0.5 * disc))

print("\nHill-Van Vleck 2Pi audit of one candidate (HFHe+, EDIBLES X B''_CCSD(T) = 1.94 cm^-1):")
for A_test in [-293.14, -270.0, -0.45]:
    E_32, E_32_hi = hill_van_vleck_2pi(1.5, 1.94, A_test)
    E_52, _ = hill_van_vleck_2pi(2.5, 1.94, A_test)
    dE_52_32 = E_52 - E_32
    SO_gap = E_32_hi - E_32
    B_inv = brentq(lambda b: (hill_van_vleck_2pi(2.5, b, A_test)[0]
                              - hill_van_vleck_2pi(1.5, b, A_test)[0]) - abs_dQ_6196, 0.5, 3.0)
    eps = 1e-4
    ddE_dB = ((hill_van_vleck_2pi(2.5, 1.94 + eps, A_test)[0] - hill_van_vleck_2pi(1.5, 1.94 + eps, A_test)[0])
              - (hill_van_vleck_2pi(2.5, 1.94 - eps, A_test)[0] - hill_van_vleck_2pi(1.5, 1.94 - eps, A_test)[0])) / (2.0 * eps)
    z_cond = abs(dE_52_32 - abs_dQ_6196) / s_dQ_6196
    z_5pct = abs(dE_52_32 - abs_dQ_6196) / math.hypot(s_dQ_6196, abs(ddE_dB) * 0.05 * 1.94)
    z_10pct = abs(dE_52_32 - abs_dQ_6196) / math.hypot(s_dQ_6196, abs(ddE_dB) * 0.10 * 1.94)
    print(f"  A={A_test:7.2f} cm^-1 (Y={A_test/1.94:7.1f}): dE(5/2-3/2)={dE_52_32:.3f} cm^-1, B''_inv={B_inv:.4f} cm^-1, "
          f"SO={SO_gap:.1f} cm^-1 ({SO_gap*HC_OVER_KB:.0f} K)")
    if A_test < -100.0:
        print(f"    Significance: {z_cond:.2f} sigma (CONDITIONAL: rigid rotor, obs err only) | "
              f"{z_5pct:.2f} sigma (5% B'' model unc.) | {z_10pct:.2f} sigma (10% B'' model unc.)")
        assert 18.2 < z_cond < 18.5
        assert 3.6 < z_5pct < 3.9
        assert 1.8 < z_10pct < 2.0

pop_so_6K = math.exp(-293.14 * HC_OVER_KB / 5.86)
pop_so_70K = math.exp(-293.14 * HC_OVER_KB / 70.0)
print(f"  Boltzmann pop of 2Pi_1/2 (dE=293.14 cm^-1): {pop_so_6K:.2e} at 5.86 K, {pop_so_70K:.2e} at 70 K")
assert pop_so_6K < 1e-25 and pop_so_70K < 3e-3

for name, bpp_lit, bp_lit in [("6623", 3.36, 2.38), ("6440", 3.47, 2.57)]:
    dR_v = edibles_x_t1[name]["dR"][0]
    adQ_v = abs(edibles_x_t1[name]["dQ"][0])
    bpp, bp = adQ_v / 2.0, (dR_v + adQ_v) / 4.0
    print(f"  DIB {name} Sigma->Pi check: B''={bpp:.3f} (lit {bpp_lit}), B'={bp:.3f} (lit {bp_lit})")
    assert abs(bpp - bpp_lit) < 0.03 and abs(bp - bp_lit) < 0.02

# ==============================================================================
# MODULE 2: Multi-Level Radiative-Collisional-Chemical Statistical Equilibrium
#           (Highlighting both the strongly polar exclusion AND the weakly polar
#            diffuse-cloud dipole window ~0.04-0.20 D)
# ==============================================================================
print("\n[MODULE 2] MULTI-LEVEL RADIATIVE-COLLISIONAL-CHEMICAL EQUILIBRIUM (201-234 GHz)")
print("-" * 80)

def einstein_A_rot(J_u, Omega, nu_hz, mu_debye):
    """Hund's case (a) pure-rotational Einstein A_{J_u -> J_u - 1} in s^-1."""
    mu_cgs = mu_debye * DEBYE_CGS
    line_fac = (J_u**2 - Omega**2) / (J_u * (2.0 * J_u + 1.0))
    return (64.0 * math.pi**4 * nu_hz**3 / (3.0 * H_CGS * C_CGS**3)) * mu_cgs**2 * line_fac

A10_CN = einstein_A_rot(1.0, 0.0, 113.491e9, 1.45)
A10_CO = einstein_A_rot(1.0, 0.0, 115.271e9, 0.110)
A10_HCN = einstein_A_rot(1.0, 0.0, 88.632e9, 2.985)
A10_HCOp = einstein_A_rot(1.0, 0.0, 89.189e9, 3.90)
A10_CS = einstein_A_rot(1.0, 0.0, 48.991e9, 1.958)
print(f"Benchmark Einstein A_10: CN={A10_CN:.3e}, CO={A10_CO:.3e}, "
      f"HCN={A10_HCN:.3e}, HCO+={A10_HCOp:.3e}, CS={A10_CS:.3e} s^-1")
assert abs(A10_CN / 1.19e-5 - 1.0) < 0.03 and abs(A10_CO / 7.20e-8 - 1.0) < 0.03

# Scaled electron critical density (Goldsmith & Kauffmann 2017, Table 2, T=20 K)
nc_e_ion_234_20K = 4.5 * (233.84 / 89.189)**3
nc_e_ion_234_70K = nc_e_ion_234_20K * math.sqrt(70.0 / 20.0)
nc_e_neut_234_70K = 21.0 * (233.84 / 113.491)**3 * math.sqrt(70.0 / 20.0)
nc_e_ion_201_70K = 4.5 * (200.86 / 89.189)**3 * math.sqrt(70.0 / 20.0)
print(f"Scaled electron critical density n_c(e-) (independent of mu):")
print(f"  233.8 GHz (6196): ion={nc_e_ion_234_20K:.1f} cm^-3 (20 K), "
      f"{nc_e_ion_234_70K:.1f} cm^-3 (70 K); neutral={nc_e_neut_234_70K:.1f} cm^-3 (70 K)")
print(f"  200.9 GHz (6623): ion={nc_e_ion_201_70K:.1f} cm^-3 (70 K)")
assert nc_e_ion_234_70K > 140.0 and nc_e_ion_201_70K > 90.0

# Shared sightlines: Ritchey et al. (2011, Table 9) CN vs EDIBLES X (Table 3) 6196
shared_cn = [
    ("HD 24398 (zeta Per)", 2.723, 0.031, 2.931, 0.411, 5.86, 0.13),
    ("HD 149757 (zeta Oph)", 2.702, 0.042, None, None, 5.27, 0.23),
    ("HD 170740",            2.672, 0.011, 2.989, 0.123, 5.24, 0.07),
]
print("\nShared-sightline comparison: CN (Ritchey+ 2011 T9) vs 6196 (EDIBLES X T3):")
for star, t01, e01, t12, e12, t61, e61 in shared_cn:
    z_cmb = (t61 - T_CMB) / e61
    if t12 is not None:
        z_t12 = (t61 - t12) / math.hypot(e61, e12)
        print(f"  {star:22s}: CN T01={t01:.3f}+/-{e01:.3f} K, CN T12={t12:.3f}+/-{e12:.3f} K "
              f"| 6196={t61:.2f}+/-{e61:.2f} K ({z_cmb:.1f} sig > CMB, {z_t12:.1f} sig > CN T12)")
    else:
        print(f"  {star:22s}: CN T01={t01:.3f}+/-{e01:.3f} K                       "
              f"| 6196={t61:.2f}+/-{e61:.2f} K ({z_cmb:.1f} sig > CMB)")

def solve_multilevel_rotor(B_cm, Omega, mu_debye, n_H, n_e, T_kin,
                           k_H_down=1.0e-10, ion_electron_boost=True,
                           Gamma_dest=0.0, T_form=100.0, R_opt=0.0, n_levels=15):
    """15-level steady-state radiative-collisional-chemical equilibrium for a linear rotor."""
    Js = np.array([Omega + i for i in range(n_levels)], dtype=float)
    gs = 2.0 * Js + 1.0
    Es_cm = B_cm * Js * (Js + 1.0)
    Es_cm -= Es_cm[0]
    nc_ref, nu_ref = (4.5, 89.189e9) if ion_electron_boost else (21.0, 113.491e9)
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
        R_ul = A_ul * (1.0 + n_gam)
        R_lu = (gs[u] / gs[l]) * A_ul * n_gam
        if mu_debye > 0.0:
            nc_e = nc_ref * (nu_hz / nu_ref)**3 * math.sqrt(T_kin / 20.0)
            C_ul_e = n_e * (A_ul / nc_e)
        else:
            C_ul_e = 0.0
        C_lu_e = C_ul_e * (gs[u] / gs[l]) * math.exp(-T_star / T_kin)
        C_ul_H = n_H * k_H_down
        C_lu_H = C_ul_H * (gs[u] / gs[l]) * math.exp(-T_star / T_kin)
        P_lu = R_opt * (gs[u] / (gs[u] + gs[l]))
        P_ul = R_opt * (gs[l] / (gs[u] + gs[l]))
        tot_ul = R_ul + C_ul_e + C_ul_H + P_ul
        tot_lu = R_lu + C_lu_e + C_lu_H + P_lu
        M[l, u] += tot_ul; M[u, u] -= tot_ul
        M[u, l] += tot_lu; M[l, l] -= tot_lu
    for u in range(2, n_levels):
        l = u - 2
        T_star = (Es_cm[u] - Es_cm[l]) * HC_OVER_KB
        C_ul_H2 = n_H * 0.5 * k_H_down
        C_lu_H2 = C_ul_H2 * (gs[u] / gs[l]) * math.exp(-T_star / T_kin)
        M[l, u] += C_ul_H2; M[u, u] -= C_ul_H2
        M[u, l] += C_lu_H2; M[l, l] -= C_lu_H2
    if Gamma_dest > 0.0:
        f_form = gs * np.exp(-Es_cm * HC_OVER_KB / T_form)
        f_form /= np.sum(f_form)
        x = np.linalg.solve(M - Gamma_dest * np.eye(n_levels), -Gamma_dest * f_form)
        x = np.maximum(x, 1e-300); x /= np.sum(x)
    else:
        A_sys = M.copy(); A_sys[-1, :] = 1.0
        rhs = np.zeros(n_levels); rhs[-1] = 1.0
        x = np.linalg.solve(A_sys, rhs)
    T_star_10 = (Es_cm[1] - Es_cm[0]) * HC_OVER_KB
    T_ex = -T_star_10 / math.log((x[1] / gs[1]) / (x[0] / gs[0]))
    return x, T_ex, A_lowest

_, T_CN_pred, _ = solve_multilevel_rotor(1.891, 0.0, 1.45, 100.0, 0.02, 70.0, 1.0e-11, False)
_, T_CO_pred, _ = solve_multilevel_rotor(1.9225, 0.0, 0.110, 200.0, 0.03, 70.0, 5.0e-11, False)
print(f"\nSolver validation: CN T_01={T_CN_pred:.4f} K (obs ~2.70-2.75 K), CO T_01={T_CO_pred:.3f} K (obs ~4 K)")
assert 2.725 < T_CN_pred < 2.76 and 3.3 < T_CO_pred < 5.5

# Collisional dipole windows [mu_min(T<=7K), mu_max(T>=5.24K)] for 6196 A (233.8 GHz)
# Weakly polar linear carriers inside these windows (~0.04-0.20 D) ARE compatible with T_rot!
print("\nModel-dependent collisional dipole windows [mu_min(T<=7K), mu_max(T>=5.24K)] for 6196 A:")
regimes = [
    ("Standard diffuse neutral (n_H=100, n_e=0.02, T=70K, k=1e-10)", 100.0, 0.02, 70.0, 1.0e-10, False),
    ("Diffuse ion (n_H=100, n_e=0.02, T=70K, k=3.5e-10 [HCO+])",     100.0, 0.02, 70.0, 3.5e-10, True),
    ("Langevin ceiling ion (n_H=100, n_e=0.05, T=70K, k=1.5e-9)",    100.0, 0.05, 70.0, 1.5e-9, True),
    ("CH+ hot gas (n_H=10, n_e=0.002, T=3000K, k=1.5e-9)",            10.0, 0.002, 3000.0, 1.5e-9, True),
    ("Dense translucent cloud (n_H=1000, n_e=0.1, T=70K, k=1.5e-9)", 1000.0, 0.1, 70.0, 1.5e-9, True),
]
mu_bounds_6196 = {}
for label, nH, ne, Tk, kH, is_ion in regimes:
    mu_max = brentq(lambda m: solve_multilevel_rotor(1.95, 1.0, m, nH, ne, Tk, kH, is_ion)[1] - 5.24, 1e-4, 10.0)
    mu_min = brentq(lambda m: solve_multilevel_rotor(1.95, 1.0, m, nH, ne, Tk, kH, is_ion)[1] - 7.00, 1e-4, 10.0)
    _, tex_15D, _ = solve_multilevel_rotor(1.95, 1.0, 1.5, nH, ne, Tk, kH, is_ion)
    mu_bounds_6196[label] = (mu_min, mu_max, tex_15D)
    print(f"  {label}:")
    print(f"    ALLOWED weakly polar window mu in [{mu_min:.4f}, {mu_max:.4f}] D | T_rot(1.5 D)={tex_15D:.4f} K")

assert 0.03 < mu_bounds_6196[regimes[0][0]][0] < 0.04 and 0.05 < mu_bounds_6196[regimes[0][0]][1] < 0.06
assert 0.19 < mu_bounds_6196[regimes[2][0]][1] < 0.21 and mu_bounds_6196[regimes[2][0]][2] < 2.85

_, tex_6623_15D, _ = solve_multilevel_rotor(3.35, 0.0, 1.5, 100.0, 0.05, 70.0, 1.5e-9, True)
mu_max_6623_lang = brentq(
    lambda m: solve_multilevel_rotor(3.35, 0.0, m, 100.0, 0.05, 70.0, 1.5e-9, True)[1] - 6.09, 1e-4, 10.0
)
print(f"  DIB 6623 A (200.9 GHz, T_rot=6.09 K) Langevin ion (n_H=100): mu_max={mu_max_6623_lang:.4f} D | T(1.5D)={tex_6623_15D:.4f} K")
assert 0.17 < mu_max_6623_lang < 0.19

# Optical ISRF pumping at 6196 A
lam_6196_cm = 6196.0e-8
u_lam_6196_cgs = 1.0e-16 / 1.0e-8
R_opt_f1 = (math.pi * E_CHARGE_CGS**2 / (M_E_CGS * C_CGS**2)) * (lam_6196_cm**3 / H_CGS) * u_lam_6196_cgs
A_6196_15D = einstein_A_rot(2.0, 1.0, 233.84e9, 1.5)
_, tex_opt_f1, _ = solve_multilevel_rotor(1.95, 1.0, 1.5, 100.0, 0.02, 70.0, 1.0e-10, True, R_opt=R_opt_f1)
print(f"\nOptical ISRF pumping (6196 A): R_opt(f=1)={R_opt_f1:.3e} s^-1, ratio/A_21(1.5D)={R_opt_f1/A_6196_15D:.2e}, T_rot={tex_opt_f1:.4f} K")
assert R_opt_f1 / A_6196_15D < 5e-3 and tex_opt_f1 < 2.80

# Chemical formation-pumping bound (6196 A, 233.8 GHz, T_rot = 5.50 K)
T_star_6196 = 7.8 * HC_OVER_KB
n_gam_6196 = 1.0 / (math.exp(T_star_6196 / T_CMB) - 1.0)
r_CMB_J1 = (5.0 / 3.0) * math.exp(-T_star_6196 / T_CMB)
r_obs_J1 = (5.0 / 3.0) * math.exp(-T_star_6196 / 5.50)
f_u_obs = r_obs_J1 / (1.0 + r_obs_J1)
pref_gamma = f_u_obs * (1.0 + n_gam_6196) * (1.0 - r_CMB_J1 / r_obs_J1)

W_6196_per_ebv_A = 1.0 / (2.11e-2 * 1000.0)   # Friedman+ 2011 Table 4: 47.39 mA/mag
Nf_6196_per_ebv = COG_PREF_ANG * W_6196_per_ebv_A / (6196.0**2)
N_H_per_ebv = 5.8e21
Nf_over_NH_6196 = Nf_6196_per_ebv / N_H_per_ebv

print("\nChemical formation-pumping bound (6196 A, 233.8 GHz, T_rot = 5.50 K):")
for mu_test in [0.5, 1.0, 1.5, 2.0, 3.0]:
    A_ul = einstein_A_rot(2.0, 1.0, 233.84e9, mu_test)
    Gamma_min_ana = pref_gamma * A_ul
    Gamma_num_100 = brentq(lambda G: (solve_multilevel_rotor(1.95, 1.0, mu_test, 100.0, 0.02, 70.0, 1.0e-10, True, G, 100.0)[0][1]
                                      / solve_multilevel_rotor(1.95, 1.0, mu_test, 100.0, 0.02, 70.0, 1.0e-10, True, G, 100.0)[0][0]) - r_obs_J1, 1e-10, 1e-1)
    Gamma_num_1000 = brentq(lambda G: (solve_multilevel_rotor(1.95, 1.0, mu_test, 100.0, 0.02, 70.0, 1.0e-10, True, G, 1000.0)[0][1]
                                       / solve_multilevel_rotor(1.95, 1.0, mu_test, 100.0, 0.02, 70.0, 1.0e-10, True, G, 1000.0)[0][0]) - r_obs_J1, 1e-10, 1e-1)
    tau_max_hr = 1.0 / (Gamma_min_ana * 3600.0)
    print(f"  mu={mu_test:.1f} D: Gamma_min={Gamma_min_ana:.2e} s^-1 (num 100K={Gamma_num_100:.2e}, 1000K={Gamma_num_1000:.2e}) | tau_max={tau_max_hr:.1f} hr")
    assert Gamma_num_100 >= Gamma_min_ana and Gamma_num_1000 >= Gamma_min_ana

N_F_solar_per_ebv = 10.0**(4.40 - 12.0) * N_H_per_ebv
Ndot_HFHe_max = 2.0e-9 * 1.0e-6 * N_F_solar_per_ebv
Gamma_min_15D = pref_gamma * einstein_A_rot(2.0, 1.0, 233.84e9, 1.5)
Ndot_req_f1 = Nf_6196_per_ebv * Gamma_min_15D
deficit_HFHe_pump = Ndot_req_f1 / Ndot_HFHe_max
print(f"  HF + He+ -> HFHe+ max rate={Ndot_HFHe_max:.2e} vs required {Ndot_req_f1:.2e} f^-1 => deficit={deficit_HFHe_pump:.2e} f^-1")
assert deficit_HFHe_pump > 7.0e6

# ==============================================================================
# MODULE 3: 12-Sightline Test of CH+-Like Doppler Broadening (EDIBLES V+IX+X),
#           Kazmierczak et al. (2009, 2010) Verification & Conditional
#           Rotational-Contour Size Estimates for 6196 A
# ==============================================================================
print("\n[MODULE 3] CH+-DOPPLER TEST, KAZMIERCZAK+ (2009/2010) & CONDITIONAL 6196 SIZE ESTIMATES")
print("-" * 80)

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
bCHp, ebCHp       = arr(13), arr(14)
T6196, eT6196     = arr(15), arr(16)
s6196, es6196     = arr(17), arr(18)

r_bhatt, p_bhatt = stats.pearsonr(s6614, bCHp)
print(f"Benchmark (Bhatt+ 2025 Fig. 7): r(sigma_6614, b_CH+) = {r_bhatt:+.3f} (p={p_bhatt:.4f}, lit +0.66)")
assert abs(r_bhatt - 0.66) < 0.03

b6196 = math.sqrt(2.0) * s6196
ratio_b_CHp = b6196 / bCHp
ratio_s_6614 = s6196 / s6614
print(f"b_6196/b(CH+) = [{ratio_b_CHp.min():.2f}, {ratio_b_CHp.max():.2f}] (mean {ratio_b_CHp.mean():.2f}); "
      f"sigma_6196/sigma_6614 = [{ratio_s_6614.min():.2f}, {ratio_s_6614.max():.2f}] (mean {ratio_s_6614.mean():.2f})")
assert ratio_b_CHp.min() > 2.0 and ratio_s_6614.min() > 1.5

for name_sp, mass_amu in [("HFHe+ (24 amu)", 24.0), ("NO^2+ (30 amu)", 30.0), ("CrH+ (53 amu)", 53.0)]:
    T_th_min = (mass_amu * AMU_CGS) * (s6196.min() * 1e5)**2 / KB_CGS
    T_th_max = (mass_amu * AMU_CGS) * (s6196.max() * 1e5)**2 / KB_CGS
    print(f"  Pure thermal T_kin for {name_sp:15s}: [{T_th_min/1e5:.2f}, {T_th_max/1e5:.2f}] x 10^5 K")
    assert T_th_min > 1.2e5

sigma_inst_kms = (C_KMS / 100000.0) / (2.0 * math.sqrt(2.0 * math.log(2.0)))
s6196_rot_kms = np.sqrt(s6196**2 - 0.5 * bCHp**2 - sigma_inst_kms**2)
s6196_rot_vs6614_kms = np.sqrt(s6196**2 - s6614**2)
nu_6196 = 16135.2
s6196_rot_cm = s6196_rot_kms * nu_6196 / C_KMS
fwhm6196_rot_cm = s6196_rot_cm * (2.0 * math.sqrt(2.0 * math.log(2.0)))
T_ratio_6196 = (s6196_rot_cm.max() / s6196_rot_cm.min())**2
T_ratio_6196_vs6614 = (s6196_rot_vs6614_kms.max() / s6196_rot_vs6614_kms.min())**2
print(f"Deconvolved 6196 A width: sigma_rot=[{s6196_rot_cm.min():.4f}, {s6196_rot_cm.max():.4f}] cm^-1 "
      f"(median {np.median(s6196_rot_cm):.4f}), FWHM_rot=[{fwhm6196_rot_cm.min():.3f}, {fwhm6196_rot_cm.max():.3f}] cm^-1")
print(f"  Implied T_max/T_min = {T_ratio_6196:.2f} (CH+ deconv) | {T_ratio_6196_vs6614:.2f} (6614 deconv)")
assert 2.6 < T_ratio_6196 < 2.8 and 3.5 < T_ratio_6196_vs6614 < 3.65

rng = np.random.default_rng(42)
N_MC = 20000
def corr_report(label, x, ex, y, ey):
    r, pr = stats.pearsonr(x, y)
    rho, prho = stats.spearmanr(x, y)
    xm = x[None, :] + rng.normal(0.0, 1.0, (N_MC, len(x))) * ex[None, :]
    ym = y[None, :] + rng.normal(0.0, 1.0, (N_MC, len(y))) * ey[None, :]
    xm_c = xm - xm.mean(axis=1, keepdims=True)
    ym_c = ym - ym.mean(axis=1, keepdims=True)
    rmc = np.sum(xm_c * ym_c, axis=1) / np.sqrt(np.sum(xm_c**2, axis=1) * np.sum(ym_c**2, axis=1))
    r_med = np.median(rmc)
    r_lo, r_hi = np.percentile(rmc, [16, 84])
    frac_same = np.mean(rmc < 0) if r < 0 else np.mean(rmc > 0)
    print(f"  {label:38s}: r={r:+.3f} (p={pr:.4f}), rho={rho:+.3f} (p={prho:.4f}) | "
          f"MC {r_med:+.3f} [{r_lo:+.3f},{r_hi:+.3f}], P={100*frac_same:.1f}%")
    return r, pr, rho, prho

es6196_rot = np.sqrt((s6196 * es6196)**2 + (0.5 * bCHp * ebCHp)**2) / s6196_rot_kms
es6196_rot66 = np.sqrt((s6196 * es6196)**2 + (s6614 * es6614)**2) / s6196_rot_vs6614_kms
print("\nCross-survey correlations on 12 identical EDIBLES sightlines (testing CH+-like Doppler broadening):")
r_s61_s66, p_s61_s66, rho_s61_s66, prho_s61_s66 = corr_report("sigma_6196 vs sigma_6614", s6196, es6196, s6614, es6614)
corr_report("sigma_6196 vs b(CH+)", s6196, es6196, bCHp, ebCHp)
corr_report("sigma_6196 vs dnu_PR(5797)", s6196, es6196, dnu5797, ednu5797)
corr_report("sigma_6196 vs T_rot(6614)", s6196, es6196, T6614, eT6614)
r_rot_5797, p_rot_5797, rho_rot_5797, prho_rot_5797 = corr_report("sigma_rot(6196) vs dnu_PR(5797)", s6196_rot_kms, es6196_rot, dnu5797, ednu5797)
r_r66_5797, p_r66_5797, _, _ = corr_report("sigma_rot(6196,-s6614) vs dnu_PR(5797)", s6196_rot_vs6614_kms, es6196_rot66, dnu5797, ednu5797)
corr_report("sigma_rot(6196) vs T_rot(6614)", s6196_rot_kms, es6196_rot, T6614, eT6614)
r_T61_6379, p_T61_6379, _, _ = corr_report("T_rot(6196,side) vs dnu_PR(6379)", T6196, eT6196, dnu6379, ednu6379)
corr_report("T_rot(6196,side) vs dnu_PR(5797)", T6196, eT6196, dnu5797, ednu5797)
corr_report("T_rot(6196,side) vs sigma_6196", T6196, eT6196, s6196, es6196)

bCHp_fig6 = bCHp.copy(); bCHp_fig6[2] = 2.9
s6196_rot_fig6 = np.sqrt(s6196**2 - 0.5 * bCHp_fig6**2 - sigma_inst_kms**2)
r_sens_CHp, _ = stats.pearsonr(s6196, bCHp_fig6)
r_sens_5797, p_sens_5797 = stats.pearsonr(s6196_rot_fig6, dnu5797)
print(f"  Sensitivity (HD144470 b_CH+=2.9 Fig.6): r(s6196,bCH+)={r_sens_CHp:+.3f}, r(s_rot,5797)={r_sens_5797:+.3f} (p={p_sens_5797:.4f})")
assert r_s61_s66 < -0.60 and p_s61_s66 < 0.03 and r_rot_5797 > 0.72 and p_rot_5797 < 0.01 and r_T61_6379 < -0.55

# Direct verification of Kazmierczak et al. (2009, arXiv:1009.5192, Table 2, N=11)
# and Kazmierczak et al. (2010, arXiv:1009.5194, Table 6, N=18)
kaz09 = [
    ("HD23180",  0.41, 20, 35, 56,   0.095, False),
    ("HD110432", 0.38, 13, 27, None, 0.120, False),
    ("HD147888", 0.51, 38, 66, None, 0.101, True),
    ("HD147889", 0.52, 40, 60, 69,   0.079, False),
    ("HD148184", 0.55, 40, 62, 67,   0.067, False),
    ("HD149757", 0.49, 36, 74, None, 0.058, False),
    ("HD154368", 0.42, 24, 38, 52,   0.076, False),
    ("HD163800", 0.39, 25, 66, 56,   0.066, False),
    ("HD169454", 0.42, 21, 29, 40,   0.082, False),
    ("HD179406", 0.34, 21, 51, 54,   0.081, False),
    ("HD204827", 0.38, 34, 42, 45,   0.146, True),
]
kaz10 = [
    ("HD23180",  0.41, 0.66, 0.65, 0.78, 20,   35, None),
    ("HD24534",  0.41, 0.71, 0.57, 0.79, None, 72, 45),
    ("HD110432", 0.38, 0.63, 0.57, 0.84, 13,   27, None),
    ("HD115842", 0.52, 0.86, 0.53, 0.78, 22,   86, 53),
    ("HD147888", 0.51, 0.77, 0.56, 0.79, 38,   66, None),
    ("HD147889", 0.52, 0.71, 0.59, 0.78, 49,   62, 39),
    ("HD148184", 0.55, 0.77, 0.57, 0.75, 82,   65, 45),
    ("HD149757", 0.49, 0.78, 0.51, 0.84, 42,   99, 43),
    ("HD151932", 0.41, 0.82, 0.61, 0.82, 28,   55, 33),
    ("HD152236", 0.42, 0.82, 0.60, 0.86, 26,   43, 27),
    ("HD154368", 0.42, 0.66, 0.60, 0.83, 39,   47, 30),
    ("HD154445", 0.35, 0.65, 0.54, 0.75, 33,   48, 18),
    ("HD163800", 0.39, 0.63, 0.59, 0.81, 24,   66, 38),
    ("HD169454", 0.42, 0.84, 0.61, 0.85, 23,   31, 19),
    ("HD179406", 0.34, 0.60, 0.55, 0.71, 38,   59, 38),
    ("HD204827", 0.38, 0.69, 0.56, 0.79, 34,   42, None),
    ("HD207538", 0.43, 0.74, None, 0.81, None, 62, 35),
    ("HD210839", 0.33, 0.63, 0.55, 0.85, 16,   47, None),
]
f61_09 = np.array([r[1] for r in kaz09])
t02_09 = np.array([r[2] for r in kaz09], dtype=float)
t04_09 = np.array([r[3] for r in kaz09], dtype=float)
ch_09_raw = np.array([r[5] for r in kaz09])
ch_09_corr = np.array([r[5] / 1.76 if r[6] else r[5] for r in kaz09])
r_k09_t02, p_k09_t02 = stats.pearsonr(f61_09, t02_09)
rho_k09_t02, prho_k09_t02 = stats.spearmanr(f61_09, t02_09)
r_k09_t04, p_k09_t04 = stats.pearsonr(f61_09, t04_09)
r_k09_ch, p_k09_ch = stats.pearsonr(ch_09_raw, t02_09)
r_k09_chc, p_k09_chc = stats.pearsonr(ch_09_corr, t02_09)

f61_10 = np.array([r[1] for r in kaz10])
f57_10 = np.array([r[2] for r in kaz10])
t04_10 = np.array([r[6] for r in kaz10], dtype=float)
m_kin = [r for r in kaz10 if r[7] is not None]
f61_kin = np.array([r[1] for r in m_kin])
tkin_10 = np.array([r[7] for r in m_kin], dtype=float)
r_k10_t04, p_k10_t04 = stats.pearsonr(f61_10, t04_10)
r_k10_tkin, p_k10_tkin = stats.pearsonr(f61_kin, tkin_10)
r_k10_5797, p_k10_5797 = stats.pearsonr(f61_10, f57_10)
rho_k10_5797, prho_k10_5797 = stats.spearmanr(f61_10, f57_10)
Tkin_med_k10 = float(np.median(tkin_10))   # 38.0 K
T04_med_k10 = float(np.median(t04_10))     # 57.0 K

print("\nLiterature comparison — Kazmierczak et al. (2009 arXiv:1009.5192; 2010 arXiv:1009.5194):")
print(f"  2009 (N=11): FWHM(6196) vs T02(C2) r={r_k09_t02:+.3f} (p={p_k09_t02:.4f}), rho={rho_k09_t02:+.3f} (p={prho_k09_t02:.4f}); "
      f"vs T04 r={r_k09_t04:+.3f} (p={p_k09_t04:.4f})")
print(f"  2009 (N=11): FWHM(CH 4300) vs T02(C2) r={r_k09_ch:+.3f} raw (p={p_k09_ch:.4f}), {r_k09_chc:+.3f} res-corr (p={p_k09_chc:.4f})")
print(f"  2010 (N=18): FWHM(6196) vs T04(C2) r={r_k10_t04:+.3f} (p={p_k10_t04:.4f}, lit +0.55); "
      f"T04 median={T04_med_k10:.1f} K (ratio {t04_10.max()/t04_10.min():.2f})")
print(f"  2010 (N=13): FWHM(6196) vs Tkin    r={r_k10_tkin:+.3f} (p={p_k10_tkin:.4f}, lit +0.59); "
      f"Tkin median={Tkin_med_k10:.1f} K (ratio {tkin_10.max()/tkin_10.min():.2f})")
print(f"  2010 (N=18): FWHM(6196) vs FWHM(5797) r={r_k10_5797:+.3f} (p={p_k10_5797:.4f}), rho={rho_k10_5797:+.3f} (p={prho_k10_5797:.4f})")
assert abs(r_k09_t02 - 0.805) < 0.005 and abs(r_k10_t04 - 0.547) < 0.005 and abs(r_k10_tkin - 0.589) < 0.005
assert abs(Tkin_med_k10 - 38.0) < 0.1 and abs(T04_med_k10 - 57.0) < 0.1

# Conditional rotational-contour B_6196 and N_C estimates across geometries and temperatures
def contour_sigma_coeff(model_type, B_test=0.0025, T_test=85.0):
    """Stick-spectrum second moment c_model = sigma_cm / sqrt(B * T_rot)."""
    J_max = int(min(400, 12.0 * math.sqrt(T_test / (HC_OVER_KB * B_test)) + 30))
    Js = np.arange(0, J_max + 1, dtype=float)
    if model_type == "linear_parallel":
        w = np.exp(-HC_OVER_KB * B_test * Js * (Js + 1.0) / T_test)
        nus = np.concatenate([-2.0 * B_test * Js[1:], 2.0 * B_test * (Js + 1.0)])
        Is = np.concatenate([Js[1:] * w[1:], (Js + 1.0) * w])
    elif model_type == "linear_perp":
        w = np.exp(-HC_OVER_KB * B_test * Js * (Js + 1.0) / T_test)
        nus = np.concatenate([-2.0 * B_test * Js[2:], np.zeros_like(Js[1:]), 2.0 * B_test * (Js + 1.0)])
        Is = np.concatenate([0.25 * (Js[2:] - 1.0) * w[2:], 0.25 * (2.0 * Js[1:] + 1.0) * w[1:], 0.25 * (Js + 2.0) * w])
    elif model_type == "spherical_top_pqr":
        w = (2.0 * Js + 1.0) * np.exp(-HC_OVER_KB * B_test * Js * (Js + 1.0) / T_test)
        nus = np.concatenate([-2.0 * B_test * Js[1:], np.zeros_like(Js[1:]), 2.0 * B_test * (Js + 1.0)])
        Is = np.concatenate([(2.0 * Js[1:] - 1.0) * w[1:], (2.0 * Js[1:] + 1.0) * w[1:], (2.0 * Js + 3.0) * w])
    elif model_type == "oblate_top_perp":
        C_test = 0.5 * B_test
        J_max_ob = min(200, int(9.0 * math.sqrt(T_test / (HC_OVER_KB * B_test)) + 20))
        num_var, den_I, num_mean = 0.0, 0.0, 0.0
        for J in range(0, J_max_ob + 1):
            Ks = np.arange(-J, J + 1, dtype=float)
            w = (2.0 * J + 1.0) * np.exp(-HC_OVER_KB * (B_test * J * (J + 1.0) + (C_test - B_test) * Ks**2) / T_test)
            for dK in (+1.0, -1.0):
                dE_K = (C_test - B_test) * (2.0 * dK * Ks + 1.0)
                A_R = (J + 2.0 + dK * Ks) * (J + 1.0 + dK * Ks) / ((J + 1.0) * (2.0 * J + 1.0))
                nu_R = 2.0 * B_test * (J + 1.0) + dE_K; IR = np.maximum(A_R, 0.0) * w
                if J >= 1:
                    A_Q = (J + 1.0 + dK * Ks) * (J - dK * Ks) / (J * (J + 1.0))
                    nu_Q = dE_K; IQ = np.maximum(A_Q, 0.0) * w
                    A_P = (J - 1.0 - dK * Ks) * (J - dK * Ks) / (J * (2.0 * J + 1.0))
                    nu_P = -2.0 * B_test * J + dE_K; IP = np.maximum(A_P, 0.0) * w
                else:
                    nu_Q, IQ, nu_P, IP = np.zeros(1), np.zeros(1), np.zeros(1), np.zeros(1)
                for nu_b, Ib in [(nu_R, IR), (nu_Q, IQ), (nu_P, IP)]:
                    den_I += np.sum(Ib); num_mean += np.sum(Ib * nu_b); num_var += np.sum(Ib * nu_b**2)
        mean_nu = num_mean / den_I
        return math.sqrt(num_var / den_I - mean_nu**2) / math.sqrt(B_test * T_test)
    mean_nu = np.sum(Is * nus) / np.sum(Is)
    return math.sqrt(np.sum(Is * (nus - mean_nu)**2) / np.sum(Is)) / math.sqrt(B_test * T_test)

s_rot_med = float(np.median(s6196_rot_cm))
s_rot_max = float(np.max(s6196_rot_cm))
c_lp = contour_sigma_coeff("linear_parallel")
c_lperp = contour_sigma_coeff("linear_perp")
c_sph = contour_sigma_coeff("spherical_top_pqr")
c_obl = contour_sigma_coeff("oblate_top_perp")
assert abs(c_lp / (2.0 / math.sqrt(HC_OVER_KB)) - 1.0) < 0.01
assert abs(c_lperp / math.sqrt(2.0 / HC_OVER_KB) - 1.0) < 0.01

print(f"\nConditional rotational-contour calibration for 6196 A (median sigma_rot={s_rot_med:.4f} cm^-1):")
for lbl, cm in [("linear_parallel", c_lp), ("linear_perp", c_lperp),
                ("spherical_top_pqr", c_sph), ("oblate_top_perp", c_obl)]:
    BT_med = (s_rot_med / cm)**2
    print(f"  {lbl:18s}: c={cm:.4f} | B*T_med={BT_med:.4f} cm^-1 K | "
          f"B_med(T_CMB)={BT_med/T_CMB:.4f}, B_max(T_CMB)={(s_rot_max/cm)**2/T_CMB:.4f} cm^-1")
    assert BT_med / T_CMB < 0.06 and (s_rot_max / cm)**2 / T_CMB < 0.11

B_lin_chain = lambda n: H_CGS / (8.0 * math.pi**2 * C_CGS * (AMU_CGS * n * (n**2 - 1.0) * (1.28e-8)**2))
print("\nConditional N_C estimates across geometries and rotational temperatures (NOT a model-independent bound):")
print(f"  {'T_rot (K)':10s} {'Oblate B(1e-3)':15s} {'PAH N_C':9s} {'Sph B(1e-3)':13s} {'Cage N_C':9s} {'LinPar B(1e-3)':15s} {'Lin C_n':8s}")
nc_all = []
for T_val, T_tag in [(20.0, "cold C2 T02"), (38.0, "Kaz10 med Tkin"), (57.0, "Kaz10 med T04"), (85.0, "Bhatt+25 6614")]:
    B_o = (s_rot_med / c_obl)**2 / T_val
    B_s = (s_rot_med / c_sph)**2 / T_val
    B_l = (s_rot_med / c_lp)**2 / T_val
    nc_pah = 24.0 * math.sqrt(0.0111 / B_o)
    nc_cage = 60.0 * math.sqrt(0.0028 / B_s)
    nc_lin = brentq(lambda n: B_lin_chain(n) - B_l, 3.0, 100.0)
    nc_all.extend([nc_pah, nc_cage, nc_lin])
    print(f"  {T_val:4.0f} ({T_tag:14s}) {B_o*1e3:9.3f} {nc_pah:9.1f} {B_s*1e3:13.3f} {nc_cage:9.1f} {B_l*1e3:15.3f} {nc_lin:8.1f}")
print(f"  Full conditional span across assumed geometry & T_rot in [20, 85] K: N_C = {min(nc_all):.1f} to {max(nc_all):.1f} C atoms")
assert 15.5 < min(nc_all) < 16.5 and 127.5 < max(nc_all) < 130.0

# ==============================================================================
# MODULE 4: Complete Species-by-Species Audit of ALL 32 EDIBLES X Candidates
#           (Table 5: 7 non-deuterated; Table 8: 25 deuterated)
# ==============================================================================
print("\n[MODULE 4] COMPLETE AUDIT OF ALL 32 EDIBLES X TABLE 5 & TABLE 8 CANDIDATES")
print("-" * 80)

Nf_NH_6196 = Nf_over_NH_6196
Nf_NH_6440 = Nf_NH_6196 * 0.18 * (6196.0 / 6439.5)**2
Nf_NH_6623 = Nf_NH_6196 * 0.13 * (6196.0 / 6622.8)**2
print(f"Required (N/N_H)*f: 6196 A={Nf_NH_6196:.3e}, 6440 A={Nf_NH_6440:.3e}, 6623 A={Nf_NH_6623:.3e}")

# Asplund et al. (2021, A&A 653, A141, Table 2) solar photospheric log10(X/H) + 12
solar_A21 = {
    "C": 8.46, "N": 7.83, "O": 8.69, "F": 4.40,
    "Na": 6.22, "Mg": 7.55, "K": 5.07, "Ca": 6.30,
    "Ti": 4.97, "Cr": 5.62, "Fe": 7.46, "Co": 4.94,
    "Cu": 4.18, "Zn": 4.56, "Ga": 3.02, "Sr": 2.83,
    "Y": 2.21, "Zr": 2.59, "Mo": 1.88, "Ru": 1.75,
    "Rh": 0.78, "Pd": 1.57,
}
# Jenkins (2009, ApJ 700, 1299, Table 4): (A_X, B_X, z_X, log_X_J09)
jenkins_t4 = {
    "N":  ( 0.000, -0.109, 0.550, 7.90),
    "O":  (-0.225, -0.145, 0.598, 8.76),
    "Mg": (-0.997, -0.800, 0.531, 7.62),
    "Ti": (-2.048, -1.957, 0.430, 5.00),
    "Cr": (-1.447, -1.508, 0.470, 5.72),
    "Fe": (-1.285, -1.513, 0.437, 7.54),
    "Cu": (-0.710, -1.102, 0.711, 4.34),
    "Zn": (-0.610, -0.279, 0.555, 4.70),
}
F_star_edibles = np.array([0.84, 0.88, 0.81, 0.76, 1.05, 1.02, 0.88, 0.79])
F_med = float(np.median(F_star_edibles))  # 0.86
F_zOph = 1.05

def gas_abund(el, F_star=F_med, use_j09_ref=False):
    if el in jenkins_t4:
        Ax, Bx, zx, ref_j09 = jenkins_t4[el]
        depl = Bx + Ax * (F_star - zx)
        base = ref_j09 if use_j09_ref else solar_A21[el]
        return 10.0**(base - 12.0 + depl), depl
    if el == "F":
        return 10.0**(solar_A21["F"] - 12.0 - 0.34), -0.34  # Snow+ 2007 Table 5 median
    return 10.0**(solar_A21[el] - 12.0), 0.0  # Conservative undepleted solar ceiling

# Complete list of all 7 Table 5 + all 25 Table 8 candidates
# (Table, Band, Species, El, Bpp, Term, Lit, Charge, IsDeut)
all_candidates = [
    # Table 5 (7 non-deuterated)
    ("T5", "6196", "(NO^2+)", "N",  1.93, "2Sigma+",     "o", +2, False),
    ("T5", "6196", "(HFHe+)", "F",  1.94, "2Pi",         ".", +1, False),
    ("T5", "6623", "KH-",     "K",  2.99, "2Sigma+",     ".", -1, False),
    ("T5", "6623", "SrH-",    "Sr", 3.31, "1Sigma+",     ".", -1, False),
    ("T5", "6623", "SrH",     "Sr", 3.66, "2Sigma+",     "f",  0, False),
    ("T5", "6623", "(CrH+)",  "Cr", 3.74, "7Sigma+",     "o", +1, False),
    ("T5", "6623", "CaH-",    "Ca", 3.85, "1Sigma+",     ".", -1, False),
    # Table 8 (9 deuterated for 6196 A)
    ("T8", "6196", "SrD-",    "Sr", 1.66, "1Sigma+",     ".", -1, True),
    ("T8", "6196", "KD",      "K",  1.74, "1Sigma+",     ".",  0, True),
    ("T8", "6196", "SrD",     "Sr", 1.85, "2Sigma+",     "f",  0, True),
    ("T8", "6196", "CaD-",    "Ca", 1.97, "1Sigma+",     ".", -1, True),
    ("T8", "6196", "YD-",     "Y",  2.12, "2Sigma+/2Pi", ".", -1, True),
    ("T8", "6196", "CaD",     "Ca", 2.18, "2Sigma+",     "f",  0, True),
    ("T8", "6196", "NaD-",    "Na", 2.26, "2Sigma+",     ".", -1, True),
    ("T8", "6196", "ZrD-",    "Zr", 2.27, "3Pi",         ".", -1, True),
    ("T8", "6196", "YD",      "Y",  2.32, "1Sigma+",     ".",  0, True),
    # Table 8 (16 deuterated for 6440/6623 A; conservative 6623 requirement)
    ("T8", "6623", "MoD",     "Mo", 2.91, "6Sigma+",     ".",  0, True),
    ("T8", "6623", "TiD+",    "Ti", 3.01, "3Pi/3Sigma-", ".", +1, True),
    ("T8", "6623", "CrD-",    "Cr", 3.01, "5Sigma+",     ".", -1, True),
    ("T8", "6623", "MgD",     "Mg", 3.06, "2Sigma+",     "f",  0, True),
    ("T8", "6623", "GaD",     "Ga", 3.17, "1Sigma+",     "f",  0, True),
    ("T8", "6623", "CrD",     "Cr", 3.26, "6Sigma+",     "f",  0, True),
    ("T8", "6623", "(RhD+)",  "Rh", 3.40, "4Sigma-/4Pi", ".", +1, True),
    ("T8", "6623", "RuD",     "Ru", 3.43, "4Sigma-",     ".",  0, True),
    ("T8", "6623", "RuD-",    "Ru", 3.46, "3Sigma-",     ".", -1, True),
    ("T8", "6623", "ZnD",     "Zn", 3.49, "2Sigma+",     "f",  0, True),
    ("T8", "6623", "FeD+",    "Fe", 3.61, "5Sigma+",     ".", +1, True),
    ("T8", "6623", "(RuD+)",  "Ru", 3.66, "3Sigma-/3Pi", ".", +1, True),
    ("T8", "6623", "CuD-",    "Cu", 3.70, "2Sigma+",     ".", -1, True),
    ("T8", "6623", "CoD+",    "Co", 3.81, "4Pi/4Sigma-", ".", +1, True),
    ("T8", "6623", "PdD-",    "Pd", 3.91, "1Sigma+",     ".", -1, True),
    ("T8", "6623", "PdD+",    "Pd", 3.97, "1Sigma+",     ".", +1, True),
]
assert len(all_candidates) == 32
assert sum(1 for c in all_candidates if c[0] == "T5") == 7
assert sum(1 for c in all_candidates if c[0] == "T8") == 25
assert sum(1 for c in all_candidates if c[6] == "f") == 7

DH_ISM = 2.0e-5  # Prodanovic+ (2010) undepleted ISM D/H >= (2.0 +/- 0.1)e-5

# Hydride-anion steady-state fraction (NIST SRD 69 + UMIST RATE22)
# Verified NIST EAs: CaH 0.930, CrH 0.563, CuH 0.444, FeH 0.934, CoH 0.671 eV (all < 1.0 eV!)
nist_ea_eV = {"CaH": 0.930, "CrH": 0.563, "CuH": 0.4440, "FeH": 0.934, "CoH": 0.671}
k_rea_diat_70 = 2.00e-15 * (70.0 / 300.0)**(-0.5)            # UMIST #8720 C2 REA
Gamma_pd_hydride_Av1 = 1.45e-8 * math.exp(-1.5 * 1.0)        # UMIST #8194 CH- (EA=1.24 eV, conservative!)
anion_frac_diat = k_rea_diat_70 * 0.02 / Gamma_pd_hydride_Av1  # 2.56e-8
assert anion_frac_diat < 3.0e-8

print(f"\n{'Tab':3s} {'Band':4s} {'Species':8s} {'El':2s} {'Lit':3s} {'Depl':6s} {'X_gas/H':9s} "
      f"{'Req/X(1)':9s} {'Req/X(.01)':10s} {'Req/(X*DH,1)':12s} {'Req/(X*DH,.01)':14s}")
n_elem_viol_f1, n_elem_viol_f001 = 0, 0
n_dh_viol_f1, n_dh_viol_f001 = 0, 0
sigma_6196_deut = 0
for tab, band, sp, el, bpp, term, lit, chg, isd in all_candidates:
    req1 = Nf_NH_6196 if band == "6196" else Nf_NH_6623
    req01 = req1 / 0.01
    xgas, depl = gas_abund(el, F_med)
    r1, r01 = req1 / xgas, req01 / xgas
    if r1 > 1.0: n_elem_viol_f1 += 1
    if r01 > 1.0: n_elem_viol_f001 += 1
    if isd:
        rdh1, rdh01 = req1 / (xgas * DH_ISM), req01 / (xgas * DH_ISM)
        if rdh1 > 1.0: n_dh_viol_f1 += 1
        if rdh01 > 1.0: n_dh_viol_f001 += 1
        sd1, sd01 = f"{rdh1:12.2e}", f"{rdh01:14.2e}"
        if band == "6196" and ("Sigma" in term and "Pi" not in term):
            sigma_6196_deut += 1
    else:
        sd1, sd01 = "         ---", "           ---"
    print(f"{tab:3s} {band:4s} {sp:8s} {el:2s} {lit:3s} {depl:6.2f} {xgas:9.2e} "
          f"{r1:9.2e} {r01:10.2e} {sd1} {sd01}")

print(f"\nElemental & D/H counts across all 32 candidates:")
print(f"  Already spectroscopically ruled out ('f') in EDIBLES X: 7 (1 in T5, 6 in T8)")
print(f"  Hard elemental-budget violations (ignoring D/H & chemistry): {n_elem_viol_f1}/32 at f=1; {n_elem_viol_f001}/32 at f=0.01")
print(f"  Deuterides exceeding unfractionated cosmic D/H=2.0e-5: {n_dh_viol_f1}/25 at f=1; {n_dh_viol_f001}/25 at f=0.01")
print(f"  Table 8 6196 deuterides with pure Sigma ground terms (incompatible with Pi->Delta): {sigma_6196_deut}/9")
assert n_elem_viol_f1 == 0 and n_elem_viol_f001 == 13
assert n_dh_viol_f1 == 20 and n_dh_viol_f001 == 25 and sigma_6196_deut == 7

# Explicit species-level chemical/stability audits for Table 5 non-'f' candidates:
# 1) NO^2+ (6196 A): Dawber+ (1994) IE(NO->NO2+)=38.476 eV, NIST IE(NO)=9.2642 eV => IE2=29.212 eV >> 13.6 eV
N_gas_med, _ = gas_abund("N", F_med)
IE_NO_double, IE_NO_1 = 38.476, 9.2642
zeta_CR_NO2p = 1.0e-16      # generous upper limit (UMIST #822/#831/#832 single CR ionization = 2.7-3.9e-17 s^-1)
Gamma_CT_NO2p = 2.0e-9 * 100.0
alpha_DR_NOp_70 = 4.30e-7 * (70.0 / 300.0)**(-0.37)  # UMIST #1726
Gamma_DR_NO2p = 2.0 * alpha_DR_NOp_70 * 0.02
NO2p_frac_max = zeta_CR_NO2p / (Gamma_CT_NO2p + Gamma_DR_NO2p)
NO2p_H_allN = N_gas_med * NO2p_frac_max
NO2p_H_realNO = 1.0e-9 * NO2p_frac_max
def_NO2p_allN_f1 = Nf_NH_6196 / NO2p_H_allN
def_NO2p_real_f1 = Nf_NH_6196 / NO2p_H_realNO
print(f"\n1) NO^2+ (Table 5, 6196 A): NOT an elemental violation (req/N_gas={Nf_NH_6196/N_gas_med:.2e} at f=1).")
print(f"   IE(NO->NO2+)={IE_NO_double:.3f} eV (IE2={IE_NO_double-IE_NO_1:.3f} eV >> 13.6 eV H I limit) => zero UV photoionization.")
print(f"   Steady-state CR vs CT+DR: [NO2+]/[NO or NO+] <= {NO2p_frac_max:.2e}")
print(f"   Deficit: {def_NO2p_allN_f1:.0f}x (f=1) / {100*def_NO2p_allN_f1:.2e}x (f=0.01) even if 100% of N were NO;")
print(f"            {def_NO2p_real_f1:.2e}x (f=1) / {100*def_NO2p_real_f1:.2e}x (f=0.01) for diffuse-cloud NO/H <= 1e-9.")
assert def_NO2p_allN_f1 > 1000.0 and def_NO2p_real_f1 > 5e7

# 2) CrH+ (Table 5, 6623/6440 A): NOT an elemental violation at f>=0.01!
Cr_gas_med, depl_Cr_med = gas_abund("Cr", F_med, False)
Cr_gas_zOph, depl_Cr_zOph = gas_abund("Cr", F_zOph, False)
Cr_gas_med_j09, _ = gas_abund("Cr", F_med, True)
Cr_gas_zOph_j09, _ = gas_abund("Cr", F_zOph, True)
frac_Cr_med_f001 = Nf_NH_6623 / (0.01 * Cr_gas_med)
frac_Cr_zOph_f001 = Nf_NH_6623 / (0.01 * Cr_gas_zOph)
# Elkind & Armentrout (1987, doi:10.1063/1.452138): D0(CrH+) = 1.37 +/- 0.09 eV
dE_endo_CrHp = 4.478 - 1.37  # 3.108 eV (36,067 K)
k_RA_CrHp = 1.0e-15          # upper-envelope diatomic ion-atom radiative association
alpha_DR_CrHp_70 = 1.5e-7 * (70.0 / 300.0)**(-0.5)  # Romero+ 2022 confirm DR dissociation
CrHp_over_Crp = (k_RA_CrHp * 100.0) / (alpha_DR_CrHp_70 * 0.02)
def_CrHp_med_f1 = Nf_NH_6623 / (Cr_gas_med * CrHp_over_Crp)
def_CrHp_zOph_f1 = Nf_NH_6623 / (Cr_gas_zOph * CrHp_over_Crp)
print(f"\n2) CrH+ (Table 5, 6623 A): NOT an elemental violation at f>=0.01!")
print(f"   Gas-phase Cr budget (depl {depl_Cr_med:.2f} to {depl_Cr_zOph:.2f} dex): needs {100*frac_Cr_med_f001:.1f}-{100*frac_Cr_zOph_f001:.1f}% "
      f"of gas-phase Cr at f=0.01 ({100*Nf_NH_6623/(0.01*Cr_gas_med_j09):.1f}-{100*Nf_NH_6623/(0.01*Cr_gas_zOph_j09):.1f}% with J09 ref Cr=5.72).")
print(f"   Thermochemistry (Elkind & Armentrout 1987): D0(CrH+)=1.37+/-0.09 eV => Cr+ + H2 endothermic by {dE_endo_CrHp:.2f} eV ({dE_endo_CrHp*EV_TO_K:.0f} K).")
print(f"   Model steady-state RA vs DR: [CrH+]/[Cr+] <= {CrHp_over_Crp:.2e} => model deficit {def_CrHp_med_f1:.0f}-{def_CrHp_zOph_f1:.0f}x (f=1), "
      f"{100*def_CrHp_med_f1:.2e}-{100*def_CrHp_zOph_f1:.2e}x (f=0.01), before ^7Sigma+ (~1 eV) metastability.")
assert 0.075 < frac_Cr_med_f001 < 0.080 and 0.140 < frac_Cr_zOph_f001 < 0.150
assert def_CrHp_med_f1 > 45.0 and 100 * def_CrHp_zOph_f1 > 8000.0

# 3) HFHe+ (Table 5, 6196 A):
F_gas_depl, _ = gas_abund("F", F_med)
alpha_DR_HFp_70 = 2.00e-7 * (70.0 / 300.0)**(-0.5)  # UMIST #1674 HF+ DR benchmark
HFHe_frac_max = (2.0e-9 * 1.0e-6) / (alpha_DR_HFp_70 * 0.02)
def_HFHe_chem_f1 = Nf_NH_6196 / (F_gas_depl * HFHe_frac_max)
print(f"\n3) HFHe+ (Table 5, 6196 A): needs {100*Nf_NH_6196/(0.01*F_gas_depl):.1f}% of gas-phase F at f=0.01 (not elemental violation at f>=0.01);")
print(f"   Steady-state HF + He+ vs DR (UMIST #1674): [HFHe+]/[HF] <= {HFHe_frac_max:.2e} => deficit {def_HFHe_chem_f1:.2e}x (f=1), {100*def_HFHe_chem_f1:.2e}x (f=0.01).")
assert def_HFHe_chem_f1 > 8000.0

# 4) Hydride anions KH-, SrH-, CaH- (Table 5, 6623 A):
print(f"\n4) Hydride anions (Table 5, 6623 A; NIST EAs < 1.0 eV, UMIST REA/PH [XH-]/[XH] ~ {anion_frac_diat:.2e}):")
for sp_a, el_a in [("KH-", "K"), ("SrH-", "Sr"), ("CaH-", "Ca")]:
    xg, _ = gas_abund(el_a, F_med)
    def_a_f1 = Nf_NH_6623 / (xg * anion_frac_diat)
    print(f"   {sp_a:5s} (undepleted {el_a}/H={xg:.2e}): bare req/X(f=0.01)={100*Nf_NH_6623/(0.01*xg):.2f}% | "
          f"with anion frac: deficit {def_a_f1:.2e}x (f=1), {100*def_a_f1:.2e}x (f=0.01)")
    assert def_a_f1 > 50.0

# 5) Explicit chemical/photodetachment check for the 3 non-'f' deuterides surviving unfractionated D/H at f=1:
#    CaD- (6196, anion), NaD- (6196, anion), FeD+ (6623, cation)
print("\n5) Model-dependent chemical limits for the 3 non-'f' deuterides below X_gas*(D/H) at f=1:")
for sp_d, band_d, el_d, frac_d, mech_d in [
    ("CaD-", "6196", "Ca", anion_frac_diat, "REA/photodetachment"),
    ("NaD-", "6196", "Na", anion_frac_diat, "REA/photodetachment"),
    ("FeD+", "6623", "Fe", CrHp_over_Crp,   "RA vs DR (endothermic M++HD)"),
]:
    req_d = Nf_NH_6196 if band_d == "6196" else Nf_NH_6623
    xg_d, _ = gas_abund(el_d, F_med)
    def_d_f1 = req_d / (xg_d * DH_ISM * frac_d)
    print(f"   {sp_d:5s} ({band_d}, {mech_d}): req/(X_gas*DH*frac) = {def_d_f1:.2e}x (f=1), {100*def_d_f1:.2e}x (f=0.01)")
    assert def_d_f1 > 3.0e4

# 6) Deuteride sensitivity across D/H in [1.5e-5, 2.31e-5] (Linsky+ 2006, Prodanovic+ 2010):
print("\n6) Deuteride sensitivity across D/H = 1.5e-5 (gas) / 2.0e-5 (Prodanovic+10) / 2.31e-5 (Linsky+06):")
for dh_v in (1.5e-5, 2.0e-5, 2.31e-5):
    n1 = sum(1 for c in all_candidates if c[8] and (Nf_NH_6196 if c[1] == "6196" else Nf_NH_6623) / (gas_abund(c[3], F_med)[0] * dh_v) > 1.0)
    n01 = sum(1 for c in all_candidates if c[8] and (Nf_NH_6196 if c[1] == "6196" else Nf_NH_6623) / (0.01 * gas_abund(c[3], F_med)[0] * dh_v) > 1.0)
    print(f"   D/H = {dh_v:.2e}: {n1}/25 exceed X_gas*(D/H) at f=1; {n01}/25 exceed at f=0.01")
    assert n1 == 20 and n01 == 25

# ==============================================================================
# MODULE 5: Spectroscopic & Astrochemical Audit of Cyclic C4+ for 5039 A
#           (Krasnokutski et al. 2025, ApJ 982, 34, arXiv:2503.15725)
# ==============================================================================
print("\n[MODULE 5] CYCLIC C4+ AUDIT (KRASNOKUTSKI ET AL. 2025, ApJ 982, 34)")
print("-" * 80)

c4p_cyclic_tA1 = [
    ("2B3u", 2, 0.00, None), ("4B1u", 4, 0.49, 1569), ("2B2g", 2, 0.79, 1181),
    ("2Ag",  2, 1.05,  620), ("2B1u", 2, 2.00,  475), ("4Au",  4, 2.61,  437),
    ("2B1u", 2, 2.84,  434), ("2Au",  2, 2.86,  380), ("4B1u", 4, 3.26,  377),
    ("2Ag",  2, 3.29,  331), ("2B3g", 2, 3.75,  329), ("2B2u", 2, 3.77,  325),
    ("4B1g", 4, 3.81,  320), ("2B1g", 2, 3.88,  308), ("4B1g", 4, 4.03,  306),
]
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
dipole_irreps = ["B3u", "B2u", "B1u"]

def is_d2h_dipole_allowed(irrep_g, spin_g, irrep_e, spin_e):
    if spin_g != spin_e:
        return False, "spin-forbidden"
    prod = D2h_chars[irrep_g] * D2h_chars[irrep_e]
    for dip in dipole_irreps:
        if np.array_equal(prod, D2h_chars[dip]):
            return True, f"allowed ({dip})"
    return False, "Laporte (u<->u) forbidden" if irrep_e.endswith("u") == irrep_g.endswith("u") else "symmetry-forbidden"

shifted_matches, visible_allowed = 0, 0
for idx in range(1, len(c4p_cyclic_tA1)):
    st, mult, E_ev, pr_nm = c4p_cyclic_tA1[idx]
    ex_nm = EV_TO_NM / E_ev
    allowed, reason = is_d2h_dipole_allowed("B3u", 2, st[1:], mult)
    if 380.0 <= ex_nm <= 750.0 and allowed:
        visible_allowed += 1
    if idx + 1 < len(c4p_cyclic_tA1) and abs(pr_nm - round(EV_TO_NM / c4p_cyclic_tA1[idx + 1][2])) <= 1:
        shifted_matches += 1
print(f"Table A1 cyclic C4+ upward 1-row shift verified on {shifted_matches}/13 adjacent rows; "
      f"visible [380,750] nm allowed transitions = {visible_allowed}")
assert shifted_matches == 13 and visible_allowed == 0
for E_lin, pr_lin in [(0.17, 7293), (0.35, 3542), (1.24, 1000), (2.39, 519), (2.89, 429), (3.77, 329)]:
    assert abs(round(EV_TO_NM / E_lin) - pr_lin) <= 1

W_5039_A, lam_5039_A, f_5039 = 0.38, 5039.6, 0.01
N_C4p_req = COG_PREF_ANG * W_5039_A / (lam_5039_A**2 * f_5039)
N_C3_lim_183143 = 2.0 * COG_PREF_ANG * 3.0e-3 / (4051.6**2 * 0.016)  # Oka+ 2003 Table 2 fn. a
T_diff, n_e_typ = 70.0, 0.02
alpha_DR_C4p_70 = 3.00e-7 * (T_diff / 300.0)**(-0.50)    # UMIST #1348+#1349
k_RA_C3_70 = 1.00e-13 * (T_diff / 300.0)**(-1.00)        # UMIST #8567
ratio_RA = k_RA_C3_70 / alpha_DR_C4p_70
N_C4p_max_RA = ratio_RA * N_C3_lim_183143
ratio_IN_exact = 1.00e-9 / 3.00e-7                       # UMIST #2109 / (#1348+#1349), T- & n-independent
N_C4p_max_IN_1x = ratio_IN_exact * N_C3_lim_183143
N_C4p_max_IN_10x = ratio_IN_exact * (10.0 * N_C3_lim_183143)
ion_frac_C3_Av0 = 1.40e-10 / (alpha_DR_C4p_70 * n_e_typ)
ion_frac_C3_Av1 = (1.40e-10 * math.exp(-4.03)) / (alpha_DR_C4p_70 * n_e_typ)
N_C4p_pi_Av0 = (1.0e-9 / (alpha_DR_C4p_70 * n_e_typ)) * 1.0e13
N_C4p_pi_Av1 = (1.0e-9 * math.exp(-3.0) / (alpha_DR_C4p_70 * n_e_typ)) * 1.0e13

print(f"HD 183143: N(C4+)_req={N_C4p_req:.3e}, N(C3)<{N_C3_lim_183143:.3e} cm^-2, "
      f"tau_DR={1/(alpha_DR_C4p_70*n_e_typ*3.1557e7):.2f} yr")
print(f"  C3+C+ RA (#8567): N(C4+)<{N_C4p_max_RA:.2e} (deficit {N_C4p_req/N_C4p_max_RA:.2e}x)")
print(f"  C3H+C+ IN (#2109): N(C4+)/N_prec<=1/300 => <{N_C4p_max_IN_1x:.2e} (1x, deficit {N_C4p_req/N_C4p_max_IN_1x:.0f}x), "
      f"<{N_C4p_max_IN_10x:.2e} (10x, deficit {N_C4p_req/N_C4p_max_IN_10x:.0f}x)")
print(f"  Photoionization: C3+/C3={ion_frac_C3_Av0:.4f} (A_V=0), {ion_frac_C3_Av1:.2e} (A_V=1); "
      f"C4+ deficit {N_C4p_req/N_C4p_pi_Av0:.0f}x (A_V=0) to {N_C4p_req/N_C4p_pi_Av1:.0f}x (A_V=1)")
assert N_C4p_req / N_C4p_max_RA > 9.0e7 and N_C4p_req / N_C4p_max_IN_1x > 1.9e4
assert N_C4p_req / N_C4p_max_IN_10x > 1.9e3 and N_C4p_req / N_C4p_pi_Av0 > 200.0 and N_C4p_req / N_C4p_pi_Av1 > 4000.0

elapsed = time.perf_counter() - t0
print("\n" + "=" * 80)
print(f"ALL ASSERTIONS PASSED IN {elapsed:.2f} s.")
print("=" * 80)
