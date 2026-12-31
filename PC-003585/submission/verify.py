#!/usr/bin/env python3
"""
Verification script for PC-3585 (PC-003585, Revision Round 2):
Origin of the residual specific heat and suppressed thermal transport
in spin-gapped kappa-(BEDT-TTF)2Cu2(CN)3.

Uses only Python stdlib, numpy, and scipy (no numba, no network calls).
Reproduces and asserts every quantitative claim in SOLUTION.md and CHANGES.md:
  0. Fundamental constants (CODATA 2018) & Jeschke et al. (2012) 5 K structure.
  1. Bulk 2D gapped triplon lower bound on the T -> 0 spin gap Delta_0.
  2. Primary SQUID/NMR susceptibility benchmarks & explicit ESR-to-emu/mol
     calibration from Miksch et al. (2021) Figs. S2A, S5 & Pustogow (2022) Fig. 3d,
     extracting TOTAL (main + defect) ESR susceptibility for Sample #1 alongside
     Sample #2 total main-line ESR and Sample #1 shifted-defect-line-only diagnostics.
  3. Independent AF S=1/2 pairs + free spins: entropy sum rule, exact Mellin
     Wilson-ratio identity, single-point kernel bound, and six analytically
     certified 4-point dual witnesses (T_chi = 1.90, 2.00, 2.34, 3.80, 3.83, 4.50 K).
  4. Two-tier multi-field (B in {0,2,4,6,8} T) linear program over independent
     AF S=1/2 pairs + free spins:
       - Tier 1 (SQUID): Shimizu 2.90e-4 allows 61.2%-63.0% (explicit >60% construction).
       - Tier 2 (Total ESR): Sample #1 total main+defect at 3.80-3.83 K (~2.04e-4)
         caps independent pairs at 51%-60% (0 T witness) / 39%-46% (multi-field LP,
         with explicit multi-T feasible construction proving higher-T points do not
         tighten the bound); Sample #2 total main-line ESR at 2.34 K (0.495e-4) caps
         them at 10%-12%. Shifted-line-only Sample #1 subpopulation diagnostics are
         segregated explicitly.
  5. Model-class boundary: isolated anisotropic/higher-spin dimers vs. exact
     diagonalization of interacting N_c = 4, 6 Heisenberg clusters (showing
     R_W < 2.6822 and an explicit S=0 -> S=0 plaquette TLS at B = 8 T).
  6. 1D S=1/2 Heisenberg VBS domain walls (two-tier SQUID and total-ESR caps +
     bulk-destruction, 8 T saturation, and thermal-transport constraints).
  7. Non-magnetic (S = 0) localized TLS density & STM elastic-coupling window
     across Lambda_cal in {1, 5, 10} and S=0 fractions f_TLS in {0.4, 0.6, 0.9, 1.0}.
  8. Gapped S = 0 hiding minimax LP on [0.075, 1.5] K.
  9. Exact two-site 63/65Cu NQR (Kobayashi et al. 2020), protonated vs.
     deuterated nuclear Zeeman Schottky, and defect-spin sub-0.3 K upturn.
"""

import math
import sys
import numpy as np
from scipy import integrate, optimize, special

# =============================================================================
# 0. Fundamental Physical Constants (CODATA 2018) & Crystal Parameters (5 K)
# =============================================================================
kB = 1.380649e-23            # J K^-1
h_planck = 6.62607015e-34    # J s
hbar = h_planck / (2.0 * math.pi)
NA = 6.02214076e23           # mol^-1
R = NA * kB                  # 8.314462618 J mol^-1 K^-1
muB = 9.2740100783e-24       # J T^-1
muB_cgs = 9.2740100783e-21   # erg G^-1
kB_cgs = 1.380649e-16        # erg K^-1
eV_J = 1.602176634e-19       # J eV^-1
g_spin = 2.0023              # organic BEDT-TTF radical g-factor

# Derived magnetic constants
C_curie = NA * (g_spin * muB_cgs) ** 2 / (4.0 * kB_cgs)  # emu K mol^-1 for S=1/2
# Wilson-ratio conversion chi/gamma at R_W = 1 (1 mJ = 1e4 erg):
#   R_W = (4 pi^2 kB^2) / (3 (g muB)^2) * (chi / gamma)
chi_over_gamma_RW1 = (3.0 * (g_spin * muB_cgs) ** 2 / (4.0 * math.pi ** 2 * kB_cgs ** 2)) * 1e4
h_per_T = g_spin * muB / kB  # K / T
h_8T = 8.0 * h_per_T         # K at B = 8 T

# Monoclinic P2_1/c (Z = 2 formula units/cell) 5 K lattice parameters
# Jeschke et al., PRB 85, 035125 (2012), arXiv:1111.4999, Table I
a_lat = 16.062e-10
b_lat = 8.544e-10
c_lat = 13.271e-10
beta_deg = 115.093
beta_rad = math.radians(beta_deg)
V_cell = a_lat * b_lat * c_lat * math.sin(beta_rad)
V_fu = V_cell / 2.0
V_mol = NA * V_fu            # m^3 mol^-1
d_perp = a_lat * math.sin(beta_rad)
A_dimer = (b_lat * c_lat) / 2.0
a_tri = math.sqrt((2.0 / math.sqrt(3.0)) * A_dimer)
M_mol = (
    2 * (10 * 12.011 + 8 * 1.008 + 8 * 32.06)
    + 2 * 63.546
    + 3 * (12.011 + 14.007)
)  # g mol^-1 (C23 H16 S16 Cu2 N3, 60 atoms/f.u.)
rho_mass = (M_mol * 1e-3) / V_mol  # kg m^-3

# Experimental benchmarks
gamma_exp = 12.6             # mJ K^-2 mol^-1 (S. Yamashita et al. 2008; cited 12-15)
gamma_hi = 15.0              # mJ K^-2 mol^-1
J_exch = 250.0               # K (Shimizu et al., PRL 91, 107001, 2003)
n_Cu2_low_dimer = 2 * 88e-6  # 0.0176% per dimer (Komatsu et al. 1996: 88-1200 ppm/Cu)
n_Cu2_hi_dimer = 2 * 1200e-6 # 0.2400% per dimer

print("=== 0. Fundamental Constants & 5 K Crystal Structure (Jeschke et al. 2012) ===")
print(f"R = {R:.6f} J/(mol K), R ln 2 = {R * math.log(2):.6f} J/(mol K)")
print(f"V_cell = {V_cell * 1e30:.2f} A^3, V_fu = {V_fu * 1e30:.2f} A^3, V_mol = {V_mol * 1e6:.2f} cm^3/mol")
print(f"M_mol = {M_mol:.2f} g/mol, rho = {rho_mass:.2f} kg/m^3, d_perp = {d_perp * 1e10:.2f} A, a_tri = {a_tri * 1e10:.2f} A")
print(f"g*muB/kB = {h_per_T:.5f} K/T -> h(8 T) = {h_8T:.4f} K")
print(f"C_curie = {C_curie:.5f} emu K/mol, chi/gamma(R_W=1) = {chi_over_gamma_RW1:.5e} emu K^2/mJ")
assert abs(R * math.log(2) - 5.76314) < 1e-4
assert abs(h_8T - 10.760) < 0.01
assert abs(V_cell * 1e30 - 1649.34) < 0.05
assert abs(V_mol * 1e6 - 496.63) < 0.05
assert abs(rho_mass - 1962.13) < 0.1


# =============================================================================
# 1. Bulk 2D Gapped Triplons: Lower Bound on T -> 0 Spin Gap Delta_0
# =============================================================================
print("\n=== 1. Bulk 2D Gapped Triplons at B = 0 and B = 8 T ===")

def C_triplon_parabolic(T, Delta0, B, W=J_exch):
    hB = h_per_T * B
    tot = 0.0
    for m in (-1, 0, 1):
        Dm = Delta0 - m * hB
        if Dm <= 0.0:
            return float("nan")
        def integr(E):
            x = E / T
            if x > 500.0:
                return 0.0
            ex = math.exp(-x)
            return x * x * ex / ((1.0 - ex) ** 2)
        val, _ = integrate.quad(integr, Dm, Dm + W, epsabs=1e-14, epsrel=1e-10)
        tot += 0.5 * R * val / W
    return tot * 1e3  # mJ/(mol K)

kx = np.linspace(0.0, 2.0 * math.pi, 200, endpoint=False)
KX, KY = np.meshgrid(kx, kx)
eps_tri_norm = (3.0 - (np.cos(KX) + np.cos(KY) + np.cos(KX - KY))) / 4.5

def C_triplon_cosine(T, Delta0, B, W=J_exch):
    hB = h_per_T * B
    tot = 0.0
    for m in (-1, 0, 1):
        E = Delta0 + W * eps_tri_norm - m * hB
        if np.min(E) <= 0.0:
            return float("nan")
        x = E / T
        ex = np.exp(-np.clip(x, 0.0, 700.0))
        tot += 0.5 * R * float(np.mean(x * x * ex / ((1.0 - ex) ** 2)))
    return tot * 1e3  # mJ/(mol K)

def C_triplon_relativistic(T, Delta0, B, W=J_exch):
    hB = h_per_T * B
    tot = 0.0
    E_max = math.sqrt(Delta0 ** 2 + W ** 2)
    for m in (-1, 0, 1):
        if Delta0 - m * hB <= 0.0:
            return float("nan")
        def integr(E0):
            x = (E0 - m * hB) / T
            if x > 500.0:
                return 0.0
            ex = math.exp(-x)
            return (2.0 * E0 / (W ** 2)) * x * x * ex / ((1.0 - ex) ** 2)
        val, _ = integrate.quad(integr, Delta0, E_max, epsabs=1e-14, epsrel=1e-10)
        tot += 0.5 * R * val
    return tot * 1e3  # mJ/(mol K)

for Delta0 in (12.0, 15.0, 20.0, 25.0, 30.0):
    cp0_1 = C_triplon_parabolic(1.0, Delta0, 0.0)
    cp8_1 = C_triplon_parabolic(1.0, Delta0, 8.0)
    cc0_1 = C_triplon_cosine(1.0, Delta0, 0.0)
    cc8_1 = C_triplon_cosine(1.0, Delta0, 8.0)
    cr0_1 = C_triplon_relativistic(1.0, Delta0, 0.0)
    cr8_1 = C_triplon_relativistic(1.0, Delta0, 8.0)
    cp8_15 = C_triplon_parabolic(1.5, Delta0, 8.0) / 1.5
    cc8_15 = C_triplon_cosine(1.5, Delta0, 8.0) / 1.5
    cr8_15 = C_triplon_relativistic(1.5, Delta0, 8.0) / 1.5
    print(
        f"  Delta0={Delta0:4.1f} K: "
        f"Par(1K) 0T={cp0_1:6.3f} 8T={cp8_1:6.3f} (1.5K,8T={cp8_15:6.3f}) | "
        f"Cos(1K) 0T={cc0_1:6.3f} 8T={cc8_1:6.3f} (1.5K,8T={cc8_15:6.3f}) | "
        f"Rel(1K) 0T={cr0_1:6.3f} 8T={cr8_1:6.3f} (1.5K,8T={cr8_15:6.3f}) mJ/(mol K^2)"
    )

assert C_triplon_parabolic(1.0, 12.0, 8.0) > 30.0
assert C_triplon_cosine(1.0, 12.0, 8.0) > 14.0
assert C_triplon_relativistic(1.0, 12.0, 8.0) > 3.5
assert C_triplon_parabolic(1.5, 25.0, 8.0) / 1.5 < 0.14
assert C_triplon_parabolic(1.5, 30.0, 8.0) / 1.5 < 0.01


# =============================================================================
# 2. Primary Susceptibility Data & Explicit ESR-to-emu/mol Calibration
# =============================================================================
print("\n=== 2. Primary SQUID/NMR Benchmarks & Explicit ESR-to-emu/mol Calibration ===")

# 2A. Static SQUID benchmarks (core diamagnetism -4.37e-4 emu/mol subtracted)
# Shimizu et al., PRL 91, 107001 (2003), arXiv:cond-mat/0307483 (0.32 T):
chi_squid_shimizu_1p9K = 2.90e-4   # emu/mol at T = 1.9 K
chi_squid_shimizu_10K = 4.441e-4   # emu/mol at T = 10.13 K (replotted in Saito 2018)
chi_squid_shimizu_300K = 4.85e-4   # emu/mol (~4.72-5.00e-4 across 278-295 K)

# Saito et al., PRB 98, 205141 (2018), arXiv:1603.02043 (2 T, vector susceptibility.eps):
chi_squid_saito_2p06K = 2.612e-4   # emu/mol at T = 2.06 K
chi_squid_saito_6p05K = 3.620e-4   # emu/mol at T = 6.05 K
chi_squid_saito_10p05K = 4.737e-4  # emu/mol at T = 10.05 K
chi_squid_saito_300K = 4.912e-4    # emu/mol at T = 300 K

# Saito et al. (2018) single-crystal 13C NMR Knight shift bound (B || a*, outer site):
#   A_{||a*,out} = 1.59 kOe/mu_B, chemical shift sigma = 117 +- 10 ppm, K(<=3-4 K) = 0 +- 10 ppm
A_hf_13C_Oe = 1590.0  # Oe / mu_B
K_over_chi_13C = A_hf_13C_Oe / (NA * muB_cgs)  # mol / emu
chi_nmr_bulk_ub = 10e-6 / K_over_chi_13C        # emu / mol
print(f"Static SQUID: Shimizu (2003) chi(1.9 K) = {chi_squid_shimizu_1p9K*1e4:.2f}e-4, "
      f"chi(10.1 K) = {chi_squid_shimizu_10K*1e4:.2f}e-4, chi(300 K) ~ {chi_squid_shimizu_300K*1e4:.2f}e-4 emu/mol")
print(f"Static SQUID: Saito   (2018) chi(2.06 K) = {chi_squid_saito_2p06K*1e4:.3f}e-4, "
      f"chi(10.05 K) = {chi_squid_saito_10p05K*1e4:.3f}e-4, chi(300 K) = {chi_squid_saito_300K*1e4:.3f}e-4 emu/mol")
print(f"13C NMR Knight shift (Saito 2018): K/chi = {K_over_chi_13C:.4f} mol/emu -> "
      f"K(<=3-4 K) = 0 +- 10 ppm bounds uniform chi_bulk <= {chi_nmr_bulk_ub*1e4:.3f}e-4 emu/mol")
assert abs(K_over_chi_13C - 0.2847) < 0.001
assert abs(chi_nmr_bulk_ub - 0.351e-4) < 0.005e-4

# 2B. Exact ESR absolute calibration from Miksch et al., Science 372, 276 (2021), arXiv:2010.16155
# Relative ESR spin susceptibility r(T) = chi_S(T)/chi_S(300 K) in Fig. S2A (S2_ESR_Parameters.eps)
# is converted to absolute emu/mol in Fig. S5 (S5_SpinGap.eps) by matching T > T* = 6 K (10-300 K)
# to the Elstner-Singh-Young (1993) [7/7] Pade approximant of the S=1/2 triangular AFH (J = 250 K).
# Matched Sample #1 (B || a*) points from vector EPS sources (in exact OriginLab row order):
s2_main = np.array([
    0.3074, 0.3277, 0.3311, 0.3514, 0.3615, 0.3514, 0.4054,
    0.4020, 0.4561, 0.5676, 0.6689, 0.7230, 0.7736, 0.8007
])
s5_main = np.array([
    1.438, 1.531, 1.550, 1.655, 1.693, 1.649, 1.910,
    1.891, 2.140, 2.674, 3.146, 3.401, 3.637, 3.755
]) * 1e-4  # emu/mol

# Paired two-Lorentzian fits for Sample #1 (B || a*, T = 3.83-6.71 K) in exact row order:
# First 3 entries are the 3 paired replicates at T = 3.83 K:
#   Run 1: 1.438 + 0.621 = 2.059e-4
#   Run 2: 1.531 + 0.491 = 2.022e-4
#   Run 3: 1.550 + 0.478 = 2.028e-4
T_s1_paired = np.array([
    3.826, 3.826, 3.826, 4.199, 4.402,
    4.605, 4.808, 5.045, 5.316, 5.858,
    6.712, 6.712
])
s5_main_paired = np.array([
    1.438, 1.531, 1.550, 1.655, 1.693,
    1.649, 1.910, 1.891, 2.140, 2.674,
    3.146, 3.401
]) * 1e-4  # emu/mol
s5_def_paired = np.array([
    0.621, 0.491, 0.478, 0.429, 0.491,
    0.733, 0.373, 0.509, 0.478, 0.217,
    0.081, 0.062
]) * 1e-4  # emu/mol
s5_tot_paired = s5_main_paired + s5_def_paired

s2_def = np.array([
    0.1318, 0.1047, 0.1014, 0.0912, 0.1047,
    0.1554, 0.0777, 0.1081, 0.1014, 0.0473
])
T_def_s1 = T_s1_paired[:10]
s5_def = s5_def_paired[:10]

ratios_main = s5_main / s2_main
ratios_def = s5_def / s2_def
chi_300K_esr = float(np.mean(ratios_main))
chi_300K_esr_std = float(np.std(ratios_main))
chi_10K_esr = 4.08e-4  # Miksch Fig. S5 at T = 10 K (4.096e-4 at 10.51 K #1, 4.102e-4 at 9.94 K #2)

# Independent cross-check against Miksch SM Eqs. (S2) Arrhenius and (S3) Bulaevskii in S5_SpinGap.eps:
arr_pts = [(2.099, 0.317e-4), (3.115, 0.981e-4), (4.131, 1.745e-4), (5.147, 2.466e-4), (6.163, 3.118e-4)]
arr_diffs = [abs(1.02e-3 * math.exp(-7.3 / T) - chi_v) for T, chi_v in arr_pts]
bul_pts = [(2.302, 0.304e-4), (3.996, 1.621e-4), (5.689, 2.820e-4), (7.483, 3.584e-4), (9.786, 4.006e-4)]
Gamma_bul = 4.0 * C_curie  # 1.5040 emu K/mol (Miksch SM text prints 15012 = 10^4 * 1.5012 for g=2)
bul_diffs = [abs(9.0e-3 * Gamma_bul / T * math.exp(-12.1 / T) - chi_v) for T, chi_v in bul_pts]
assert max(arr_diffs) < 0.01e-4
assert max(bul_diffs) < 0.025e-4

# Calibration spread between Miksch Pade scale and SQUID benchmarks:
cal_spread_300K_shimizu = chi_squid_shimizu_300K / chi_300K_esr - 1.0
cal_spread_300K_saito = chi_squid_saito_300K / chi_300K_esr - 1.0
cal_spread_10K_shimizu = chi_squid_shimizu_10K / chi_10K_esr - 1.0
cal_spread_10K_saito = chi_squid_saito_10p05K / chi_10K_esr - 1.0
cal_unc_frac = 0.15  # conservative +-15% absolute calibration uncertainty

# -----------------------------------------------------------------------------
# Direct TOTAL (main + defect) ESR susceptibilities (NO Curie extrapolation):
# Required for Sample #1 because Miksch et al. (main text p. 278; SM Sec. S2.F)
# explicitly note that broken-singlet / VBS domain-wall spins away from a Cu2+
# local moment remain unshifted at B_main (directly seen in Figs. 3B & S13 at 25-50 mK).
# -----------------------------------------------------------------------------
# Sample #1 B || a* at 3.83 K (3 paired replicates: 2.059, 2.022, 2.028 e-4):
chi_s1_tot_3p83K_reps = s5_tot_paired[:3]
chi_s1_tot_3p83K_mean = float(np.mean(chi_s1_tot_3p83K_reps))
chi_s1_tot_3p83K_std = float(np.std(chi_s1_tot_3p83K_reps))
chi_s1_tot_3p83K_max = float(np.max(chi_s1_tot_3p83K_reps))
chi_s1_tot_3p83K_cal15 = chi_s1_tot_3p83K_mean * (1.0 + cal_unc_frac)
chi_s1_tot_3p83K_max_cal15 = chi_s1_tot_3p83K_max * (1.0 + cal_unc_frac)
# Cross-check with unpaired 4th duplicate main point (1.531e-4) included in main mean:
chi_s1_tot_3p83K_4m3d = float(np.mean([1.438e-4, 1.531e-4, 1.550e-4, 1.531e-4]) + np.mean(s5_def_paired[:3]))
assert abs(chi_s1_tot_3p83K_4m3d / chi_s1_tot_3p83K_mean - 1.0) < 0.004

# Sample #1 other axes TOTAL (main + defect) from S2_ESR_Parameters.eps * chi_300K_esr:
#   B || b at 3.80 K: r_main = 0.3277, r_def = 0.1014 -> r_tot = 0.4291
#   B || c at 4.50 K: r_main = 0.3412, r_def = 0.1892 -> r_tot = 0.5304
chi_s1_b_main_3p80K = 0.3277 * chi_300K_esr
chi_s1_b_def_3p80K = 0.1014 * chi_300K_esr
chi_s1_b_tot_3p80K = chi_s1_b_main_3p80K + chi_s1_b_def_3p80K
chi_s1_b_tot_3p80K_cal15 = chi_s1_b_tot_3p80K * (1.0 + cal_unc_frac)

chi_s1_c_main_4p50K = 0.3412 * chi_300K_esr
chi_s1_c_def_4p50K = 0.1892 * chi_300K_esr
chi_s1_c_tot_4p50K = chi_s1_c_main_4p50K + chi_s1_c_def_4p50K
chi_s1_c_tot_4p50K_cal15 = chi_s1_c_tot_4p50K * (1.0 + cal_unc_frac)

# Sample #2 (Tokyo/Kanoda, B || b and B || c, single-line TOTAL main-line (BEDT-TTF)_2 ESR):
# Includes both bulk thermal tail and ALL unshifted broken-singlet / domain-wall spins at B_main;
# any shifted Cu2+-adjacent line is below detection threshold (Miksch SM Sec. S2.A).
T_s2_b, chi_s2_b = 2.286, 0.525e-4
T_s2_c, chi_s2_c = 2.387, 0.466e-4
T_s2_mean = 0.5 * (T_s2_b + T_s2_c)
chi_s2_mean = 0.5 * (chi_s2_b + chi_s2_c)
chi_s2_upper = chi_s2_mean * (1.0 + cal_unc_frac)

# -----------------------------------------------------------------------------
# Shifted-defect-line-only subpopulation diagnostics for Sample #1
# (bounds ONLY Cu2+-adjacent shifted defects, NOT unshifted main-line pairs!):
# -----------------------------------------------------------------------------
chi_s1_def_3p83K_mean = float(np.mean(s5_def[:3]))
chi_s1_def_scatter_min = float(np.min(s5_def[:9]))
chi_s1_def_scatter_max = float(np.max(s5_def[:9]))
chi_s1_def_3p83K_upper = chi_s1_def_scatter_max * (1.0 + cal_unc_frac)

# Pustogow (2022) Solids 3, Fig. 3d Curie 1/T extrapolation through Sample #1 shifted defect points:
# Exact vector fit of dashed curve: chi_def(T) / chi(10 K) = 0.500 / T
C_def_s1_nom = 0.500 * chi_10K_esr              # 2.040e-4 emu K/mol
n_def_s1_nom = C_def_s1_nom / C_curie           # 0.0543% per dimer
n_def_s1_pts = (T_def_s1[:9] * s5_def[:9]) / C_curie
chi_s1_curie_2K_nom = C_def_s1_nom / 2.0        # 1.020e-4 emu/mol
chi_s1_curie_2K_shimizu = (0.500 * chi_squid_shimizu_10K) / 2.0
chi_s1_curie_2K_saito = (0.500 * chi_squid_saito_10p05K) / 2.0
chi_s1_curie_2K_min = float(np.min(T_def_s1[:9] * s5_def[:9])) / 2.0
chi_s1_curie_2K_max = float(np.max(T_def_s1[:9] * s5_def[:9])) / 2.0
chi_s1_curie_2K_lo_cal = chi_s1_curie_2K_min * (1.0 - cal_unc_frac)
chi_s1_curie_2K_hi_cal = chi_s1_curie_2K_max * (1.0 + cal_unc_frac)

print("Miksch Fig. S2A -> Fig. S5 exact scale factor:")
print(f"  chi_S(300 K) = ({chi_300K_esr*1e4:.4f} +- {chi_300K_esr_std*1e4:.4f})e-4 emu/mol (14 main pts); "
      f"({np.mean(ratios_def)*1e4:.4f} +- {np.std(ratios_def)*1e4:.4f})e-4 (10 defect pts)")
print(f"  Cross-check vs SM Eq. (S2) Arrhenius max diff = {max(arr_diffs)*1e4:.4f}e-4, "
      f"Eq. (S3) Bulaevskii max diff = {max(bul_diffs)*1e4:.4f}e-4 emu/mol")
print(f"  Scale spread vs SQUID: 300 K (+{cal_spread_300K_shimizu*100:.1f}%, +{cal_spread_300K_saito*100:.1f}%); "
      f"10 K (+{cal_spread_10K_shimizu*100:.1f}%, +{cal_spread_10K_saito*100:.1f}%) -> propagate +-15% cal unc.")
print("Direct TOTAL (main + defect) ESR susceptibilities (NO Curie extrapolation):")
print(f"  Sample #1 (B||a*, 3.83 K, 3 paired fits): {np.round(chi_s1_tot_3p83K_reps*1e4, 3)}e-4 -> "
      f"mean = {chi_s1_tot_3p83K_mean*1e4:.3f}e-4 (+- {chi_s1_tot_3p83K_std*1e4:.3f}e-4; "
      f"ratio to chi(10 K) = {chi_s1_tot_3p83K_mean/chi_10K_esr:.3f}, matching Pustogow Fig. 3d open squares)")
print(f"    mean+15% cal = {chi_s1_tot_3p83K_cal15*1e4:.3f}e-4, max rep = {chi_s1_tot_3p83K_max*1e4:.3f}e-4, "
      f"max+15% cal = {chi_s1_tot_3p83K_max_cal15*1e4:.3f}e-4 emu/mol (4m+3d check: {chi_s1_tot_3p83K_4m3d*1e4:.3f}e-4)")
print(f"  Sample #1 (B||b, 3.80 K): main={chi_s1_b_main_3p80K*1e4:.3f} + def={chi_s1_b_def_3p80K*1e4:.3f} = "
      f"{chi_s1_b_tot_3p80K*1e4:.3f}e-4 (+15% cal: {chi_s1_b_tot_3p80K_cal15*1e4:.3f}e-4) emu/mol")
print(f"  Sample #1 (B||c, 4.50 K): main={chi_s1_c_main_4p50K*1e4:.3f} + def={chi_s1_c_def_4p50K*1e4:.3f} = "
      f"{chi_s1_c_tot_4p50K*1e4:.3f}e-4 (+15% cal: {chi_s1_c_tot_4p50K_cal15*1e4:.3f}e-4) emu/mol")
print(f"  Sample #2 (B||b,c, {T_s2_mean:.2f} K TOTAL main-line ET ESR): mean = {chi_s2_mean*1e4:.3f}e-4, "
      f"+15% cal = {chi_s2_upper*1e4:.3f}e-4 emu/mol (Bulaevskii intrinsic tail at 2.30 K = 0.304e-4)")
print("Shifted-defect-line-only subpopulation diagnostics (Sample #1; Cu2+-adjacent only, NOT unshifted main-line pairs):")
print(f"  Direct 3.83 K shifted defect line: mean = {chi_s1_def_3p83K_mean*1e4:.3f}e-4, "
      f"3.83-5.32 K scatter = [{chi_s1_def_scatter_min*1e4:.3f}, {chi_s1_def_scatter_max*1e4:.3f}]e-4, "
      f"max+15% cal = {chi_s1_def_3p83K_upper*1e4:.3f}e-4 emu/mol")
print(f"  Pustogow Fig. 3d Curie extrap. (2.0 K): C_def = {C_def_s1_nom*1e4:.3f}e-4 emu K/mol "
      f"(n_def = {n_def_s1_nom*100:.4f}%, pt range {np.min(n_def_s1_pts)*100:.4f}%-{np.max(n_def_s1_pts)*100:.4f}%), "
      f"chi_def^Curie(2.0 K) = {chi_s1_curie_2K_nom*1e4:.3f}e-4 "
      f"(scatter +-15% cal: [{chi_s1_curie_2K_lo_cal*1e4:.3f}, {chi_s1_curie_2K_hi_cal*1e4:.3f}]e-4)")

assert abs(chi_300K_esr - 4.695e-4) < 0.01e-4
assert abs(chi_s1_tot_3p83K_mean - 2.0363e-4) < 0.005e-4
assert abs(chi_s1_b_tot_3p80K - 2.015e-4) < 0.005e-4
assert abs(chi_s1_c_tot_4p50K - 2.490e-4) < 0.005e-4
assert abs(chi_s2_mean - 0.4955e-4) < 0.005e-4
assert abs(chi_s1_def_3p83K_mean - 0.530e-4) < 0.005e-4
assert abs(chi_s1_curie_2K_nom - 1.020e-4) < 0.005e-4


# =============================================================================
# 3. Independent AF S=1/2 Pairs + Free Spins: Sum Rule, Mellin & 6 Witnesses
# =============================================================================
print("\n=== 3. Independent AF S=1/2 Pairs + Free Spins: Analytical Bounds ===")

# 3A. Model-independent entropy sum rule
S_Rln2 = R * math.log(2.0) * 1e3  # 5763.14 mJ/(mol K)
print("Entropy sum rule (for any ensemble of localized S=1/2 spins):")
for label, dT in [("[0.3, 1.5] K", 1.2), ("[0, 1.5] K", 1.5), ("[0, 2.0] K", 2.0), ("[0, 4.0] K", 4.0)]:
    n_min_126 = (gamma_exp * dT) / S_Rln2
    n_min_150 = (gamma_hi * dT) / S_Rln2
    print(f"  Window {label:12s}: n_def >= {n_min_126*100:.3f}% (gamma=12.6), >= {n_min_150*100:.3f}% (gamma=15.0)")
assert (gamma_exp * 1.2) / S_Rln2 > n_Cu2_hi_dimer  # > 0.240% Komatsu range
assert (gamma_exp * 1.5) / S_Rln2 > 0.00270          # > 0.270% Miksch max 1350 ppm/Cu

# 3B. Exact Mellin Wilson-ratio identity for independent AF S=1/2 pairs + free spins
I0_num, _ = integrate.quad(lambda x: 3.0 * x * x * math.exp(-x) / ((1.0 + 3.0 * math.exp(-x)) ** 2), 0.0, np.inf)
I0_exact = -2.0 * float(special.spence(4.0))  # scipy.special.spence(z) = Li_2(1 - z), so Li_2(-3) = spence(4)
K0_exact = (4.0 / 3.0) * math.log(2.0)
IB_exact = (math.pi ** 2) / 3.0
RW_RS_0 = (4.0 * math.pi ** 2 / 3.0) * (K0_exact / I0_exact)
print(f"Exact Mellin identity: I0 = {I0_num:.12f}, -2 Li_2(-3) = {I0_exact:.12f}, diff = {abs(I0_num - I0_exact):.2e}")
print(f"  K0 = 4/3 ln 2 = {K0_exact:.12f}, IB = pi^2/3 = {IB_exact:.12f}, IB/I0 = {IB_exact/I0_exact:.6f}")
print(f"  R_W^pair(s=0) = {RW_RS_0:.6f} -> flat-rho chi(gamma=12.6) = {RW_RS_0 * chi_over_gamma_RW1 * gamma_exp * 1e4:.3f}e-4 emu/mol")
assert abs(I0_num - I0_exact) < 1e-12
assert abs(RW_RS_0 - 3.135529) < 1e-5

RW_prev = 0.0
print("  Power-law P(J) ~ J^{-alpha} Mellin R_W^pair(alpha):")
for alpha in (-0.5, 0.0, 0.2, 0.4, 0.5, 0.6, 0.7):
    MC, _ = integrate.quad(lambda u: (u ** (2.0 - alpha)) * 3.0 * math.exp(-u) / ((1.0 + 3.0 * math.exp(-u)) ** 2), 0.0, np.inf)
    Mchi, _ = integrate.quad(lambda u: (u ** (-alpha)) * 2.0 * math.exp(-u) / (1.0 + 3.0 * math.exp(-u)), 0.0, np.inf)
    RW_a = (4.0 * math.pi ** 2 / 3.0) * (Mchi / MC)
    print(f"    alpha={alpha:+.1f}: R_W = {RW_a:.4f}")
    assert RW_a > RW_prev
    RW_prev = RW_a

# 3C. Single-temperature pointwise kernel bound
def min_RW_pointwise(lam):
    def f(x):
        if x < 1e-7:
            return 1e12
        return (
            (4.0 * math.pi ** 2 / 3.0)
            * (2.0 / (3.0 * lam))
            * ((1.0 + 3.0 * math.exp(-x)) ** 2 * math.exp(x * (1.0 - 1.0 / lam)))
            / (x * x * (1.0 + 3.0 * math.exp(-x / lam)))
        )
    xs = np.geomspace(1e-3, 80.0, 4000)
    vals = [f(float(x)) for x in xs]
    idx = int(np.argmin(vals))
    res = optimize.minimize_scalar(f, bounds=(xs[max(0, idx - 5)], xs[min(len(xs) - 1, idx + 5)]), method="bounded")
    return float(res.fun), float(res.x)

RW_lam2, x_lam2 = min_RW_pointwise(2.0)
res_lam = optimize.minimize_scalar(lambda l: -min_RW_pointwise(l)[0], bounds=(1.5, 3.0), method="bounded")
lam_opt = float(res_lam.x)
RW_lam_opt, x_lam_opt = min_RW_pointwise(lam_opt)
print(f"Single-point kernel bound: lambda=2.0 -> R_W^min={RW_lam2:.4f} (x*={x_lam2:.4f}), "
      f"optimal lambda*={lam_opt:.4f} -> R_W^min={RW_lam_opt:.4f} (x*={x_lam_opt:.4f})")
assert abs(RW_lam2 - 1.5964) < 0.001
assert abs(RW_lam_opt - 1.6203) < 0.001

# 3D. Analytically certified 4-point dual witnesses at T_chi = 1.90, 2.00, 2.34, 3.80, 3.83, 4.50 K
def c_dimer_0_mJ(J, T):
    x = np.asarray(J, dtype=float) / T
    ex = np.exp(-np.clip(x, 0.0, 700.0))
    return (R * 1e3 / T) * 3.0 * (x ** 2) * ex / ((1.0 + 3.0 * ex) ** 2)

def chi_dimer_emu(J, T):
    x = np.asarray(J, dtype=float) / T
    ex = np.exp(-np.clip(x, 0.0, 700.0))
    return (4.0 * C_curie / T) * (2.0 * ex / (1.0 + 3.0 * ex))

def certify_witness(T_chi, T_wit, w_wit, J_tail, n_grid=1500001):
    """
    Certify R(J) = sum_k w_k [c_dimer(J, T_k, 0)/T_k] / chi_dimer(J, T_chi) < 1
    for ALL J in [0, inf) using:
      (i) closed-form analytical global Lipschitz constant L_ana on [0, J_tail]
          evaluated on a uniform grid of n_grid points,
      (ii) exact monotone analytical upper bound on [J_tail, inf).
    """
    T_wit = np.asarray(T_wit, dtype=float)
    w_wit = np.asarray(w_wit, dtype=float)
    a_rates = 1.0 / T_wit - 1.0 / T_chi
    assert np.all(a_rates > 0.0)
    c_pref = (w_wit * 3.0 * R * 1e3 / (T_wit ** 3)) / (8.0 * C_curie / T_chi)
    J_chk = 2.5
    r_direct = float(sum(w_wit[k] * c_dimer_0_mJ(J_chk, T_wit[k]) for k in range(len(T_wit))) / chi_dimer_emu(J_chk, T_chi))
    r_alg = float(np.sum(
        c_pref * (J_chk ** 2)
        * ((1.0 + 3.0 * math.exp(-J_chk / T_chi)) / ((1.0 + 3.0 * np.exp(-J_chk / T_wit)) ** 2))
        * np.exp(-a_rates * J_chk)
    ))
    assert abs(r_direct - r_alg) < 1e-12

    assert np.all(2.0 / a_rates < J_tail)
    tail_ub = (1.0 + 3.0 * math.exp(-J_tail / T_chi)) * float(
        np.sum(c_pref * (J_tail ** 2) * np.exp(-a_rates * J_tail))
    )
    assert tail_ub < 1.0

    L_ana = float(np.sum(
        c_pref * 4.0 * (
            2.0 / (math.e * a_rates)
            + (a_rates + 3.0 / (4.0 * T_chi) + 3.0 / (2.0 * T_wit)) * 4.0 / ((math.e ** 2) * (a_rates ** 2))
        )
    ))

    J_unif = np.linspace(0.0, J_tail, n_grid)
    dJ = float(J_unif[1] - J_unif[0])
    r_unif = sum(w_wit[k] * c_dimer_0_mJ(J_unif, T_wit[k]) for k in range(len(T_wit))) / chi_dimer_emu(J_unif, T_chi)
    max_r = float(np.max(r_unif))
    J_max = float(J_unif[int(np.argmax(r_unif))])
    lip_ub = max_r + 0.5 * dJ * L_ana
    assert lip_ub < 1.0

    sum_w = float(np.sum(w_wit))
    RW_wit = sum_w / chi_over_gamma_RW1
    return {
        "sum_w": sum_w, "RW_wit": RW_wit, "L_ana": L_ana, "dJ": dJ,
        "max_r": max_r, "J_max": J_max, "lip_ub": lip_ub,
        "tail_ub": tail_ub, "J_tail": J_tail, "a_min": float(np.min(a_rates)),
    }

T_wit_std = np.array([0.3, 0.6, 1.0, 1.5])
witness_specs = [
    ("Shimizu SQUID T=1.90 K",   1.90, np.array([0.783, 0.971, 1.181, 0.720]) * 1e-5, 35.6),
    ("Reference T=2.00 K",       2.00, np.array([0.728, 0.977, 1.076, 0.906]) * 1e-5, 30.0),
    ("Miksch #2 T=2.34 K",       2.34, np.array([0.605, 0.927, 0.757, 1.393]) * 1e-5, 30.0),
    ("Miksch #1 B||b T=3.80 K",  3.80, np.array([0.364, 0.715, 0.000, 2.072]) * 1e-5, 30.0),
    ("Miksch #1 B||a* T=3.83 K", 3.83, np.array([0.362, 0.709, 0.000, 2.067]) * 1e-5, 30.0),
    ("Miksch #1 B||c T=4.50 K",  4.50, np.array([0.318, 0.596, 0.000, 1.928]) * 1e-5, 30.0),
]
witness_res = {}
print("Analytically certified 4-point dual witnesses (independent AF S=1/2 pairs + free spins):")
for label, T_chi, w_vec, J_tail in witness_specs:
    res = certify_witness(T_chi, T_wit_std, w_vec, J_tail)
    witness_res[T_chi] = res
    print(f"  [{label:24s}] sum_w={res['sum_w']:.5e} (R_W^wit={res['RW_wit']:.4f}), "
          f"L_ana={res['L_ana']:.2f} K^-1, max_r={res['max_r']:.6f} @ J={res['J_max']:.4f} K, "
          f"lip_ub={res['lip_ub']:.6f} < 1, tail_ub(J>={J_tail} K)={res['tail_ub']:.4f} < 1")

w190 = witness_res[1.90]["sum_w"]
w200 = witness_res[2.00]["sum_w"]
w234 = witness_res[2.34]["sum_w"]
w380 = witness_res[3.80]["sum_w"]
w383 = witness_res[3.83]["sum_w"]
w450 = witness_res[4.50]["sum_w"]

print("Two-tier dual-witness caps on independent AF S=1/2 pairs + free spins:")
caps_witness = [
    (f"Tier 1a: Shimizu SQUID (1.90 K, {chi_squid_shimizu_1p9K*1e4:.3f}e-4)",            chi_squid_shimizu_1p9K,    w190),
    (f"Tier 1b: Shimizu SQUID (2.00 K wit, {chi_squid_shimizu_1p9K*1e4:.3f}e-4)",        chi_squid_shimizu_1p9K,    w200),
    (f"Tier 1c: Saito SQUID   (2.00 K wit, {chi_squid_saito_2p06K*1e4:.3f}e-4)",         chi_squid_saito_2p06K,     w200),
    (f"Tier 2a: Miksch #1 TOTAL B||a* (3.83 K mean, {chi_s1_tot_3p83K_mean*1e4:.3f}e-4)",chi_s1_tot_3p83K_mean,     w383),
    (f"Tier 2a': Miksch #1 TOTAL B||a* (3.83 K max, {chi_s1_tot_3p83K_max*1e4:.3f}e-4)", chi_s1_tot_3p83K_max,      w383),
    (f"Tier 2b: Miksch #1 TOTAL B||a* (+15% cal, {chi_s1_tot_3p83K_cal15*1e4:.3f}e-4)",  chi_s1_tot_3p83K_cal15,    w383),
    (f"Tier 2b': Miksch #1 TOTAL B||a* (max+15%, {chi_s1_tot_3p83K_max_cal15*1e4:.3f}e-4)", chi_s1_tot_3p83K_max_cal15, w383),
    (f"Tier 2c: Miksch #1 TOTAL B||b (3.80 K, {chi_s1_b_tot_3p80K*1e4:.3f}e-4)",         chi_s1_b_tot_3p80K,        w380),
    (f"Tier 2c': Miksch #1 TOTAL B||b (+15% cal, {chi_s1_b_tot_3p80K_cal15*1e4:.3f}e-4)",chi_s1_b_tot_3p80K_cal15,  w380),
    (f"Tier 2d: Miksch #1 TOTAL B||c (4.50 K, {chi_s1_c_tot_4p50K*1e4:.3f}e-4)",         chi_s1_c_tot_4p50K,        w450),
    (f"Tier 2d': Miksch #1 TOTAL B||c (+15% cal, {chi_s1_c_tot_4p50K_cal15*1e4:.3f}e-4)",chi_s1_c_tot_4p50K_cal15,  w450),
    (f"Tier 2e: Miksch #2 TOTAL main (2.34 K mean, {chi_s2_mean*1e4:.3f}e-4)",           chi_s2_mean,               w234),
    (f"Tier 2f: Miksch #2 TOTAL main (2.34 K+15%, {chi_s2_upper*1e4:.3f}e-4)",           chi_s2_upper,              w234),
    (f"Sub-2s1: Miksch #1 shifted ONLY (3.83 K mean, {chi_s1_def_3p83K_mean*1e4:.3f}e-4)",   chi_s1_def_3p83K_mean, w383),
    (f"Sub-2s1': Miksch #1 shifted ONLY (max+15%, {chi_s1_def_3p83K_upper*1e4:.3f}e-4)",     chi_s1_def_3p83K_upper,w383),
    (f"Sub-2s2: Miksch #1 shifted Curie (2.00 K nom, {chi_s1_curie_2K_nom*1e4:.3f}e-4)",     chi_s1_curie_2K_nom,   w200),
    (f"Sub-2s2': Miksch #1 shifted Curie (max+15%, {chi_s1_curie_2K_hi_cal*1e4:.3f}e-4)",    chi_s1_curie_2K_hi_cal,w200),
]
for name, chi_cap, sw in caps_witness:
    g_cap = chi_cap / sw
    print(f"  {name:62s}: gamma_pair <= {g_cap:5.2f} mJ/(mol K^2) ({g_cap/gamma_exp*100:5.1f}% of 12.6)")

# Verify Tier-1 SQUID check: Shimizu 2.90e-4 allows > 62% of 12.6
assert 7.90 < chi_squid_shimizu_1p9K / w190 < 7.96
assert 7.85 < chi_squid_shimizu_1p9K / w200 < 7.89
# Verify Round 2 Sample #1 TOTAL witness (~51.5% at 2.036e-4, ~59.2% at +15% cal):
assert 6.45 < chi_s1_tot_3p83K_mean / w383 < 6.53
assert 0.51 < (chi_s1_tot_3p83K_mean / w383) / gamma_exp < 0.525
assert 7.42 < chi_s1_tot_3p83K_cal15 / w383 < 7.50
# Verify Sample #2 TOTAL main-line witness (~10.7%-12.3%):
assert 1.33 < chi_s2_mean / w234 < 1.37
assert 1.53 < chi_s2_upper / w234 < 1.58


# =============================================================================
# 4. Two-Tier Multi-Field LP (B in {0, 2, 4, 6, 8} T, T in [0.3, 1.5] K)
# =============================================================================
print("\n=== 4. Two-Tier Multi-Field LP over Independent AF S=1/2 Pairs + Free Spins ===")

def c_dimer_B_mJ(J, T, B):
    x = J / T
    y = h_per_T * B / T
    E = np.array([0.0, x - y, x, x + y])
    dE = E - np.min(E)
    w = np.exp(-np.clip(dE, 0.0, 700.0))
    Z = np.sum(w)
    e1 = np.sum(w * dE) / Z
    e2 = np.sum(w * dE * dE) / Z
    return (R * 1e3 / T) * float(e2 - e1 * e1)

# Grid of pair couplings J (J = 0 represents decoupled pairs / free spins since chi_dimer(0, T) = 2*C_curie/T)
J_lp = np.concatenate([[0.0], np.linspace(0.01, 25.0, 400), np.geomspace(25.5, 100.0, 80)])
nJ = len(J_lp)
T_lp = np.linspace(0.3, 1.5, 19)
Bs_lp = [0.0, 2.0, 4.0, 6.0, 8.0]
A_CB = {B: np.array([[c_dimer_B_mJ(float(J), float(T), B) for J in J_lp] for T in T_lp]) for B in Bs_lp}
c_chi = {T_c: chi_dimer_emu(J_lp, T_c) for T_c in (1.90, 2.00, 2.06, 2.34, 3.80, 3.83, 4.50, 6.00)}

# 4A. Forward LP: matching 100% of gamma = 12.6 +- tol (with physical spin conservation 2*sum(rho) <= 1)
print("4A. Forward LP (100% of gamma = 12.6 +- tol, 2*sum(rho) <= 1):")
for tol in (0.05, 0.15):
    A_ub0 = np.vstack([A_CB[0.0], -A_CB[0.0], 2.0 * np.ones((1, nJ))])
    b_ub0 = np.concatenate([
        (1.0 + tol) * gamma_exp * np.ones(len(T_lp)),
        -(1.0 - tol) * gamma_exp * np.ones(len(T_lp)),
        [1.0],
    ])
    res_chi = optimize.linprog(c_chi[1.90], A_ub=A_ub0, b_ub=b_ub0, bounds=(0, None), method="highs")
    res_n = optimize.linprog(2.0 * np.ones(nJ), A_ub=A_ub0, b_ub=b_ub0, bounds=(0, None), method="highs")
    assert res_chi.success and res_n.success
    c8_ratio = (A_CB[8.0] @ res_chi.x) / (A_CB[0.0] @ res_chi.x)
    print(f"  B=0 only, tol=+-{tol*100:2.0f}%: min chi(1.9K)={res_chi.fun*1e4:.3f}e-4 "
          f"(chi(2.0K)={(c_chi[2.00]@res_chi.x)*1e4:.3f}e-4), min n_spin={res_n.fun*100:.3f}%, "
          f"C(8T)/C(0T) min={c8_ratio.min():.4f}")
    assert c8_ratio.min() < 0.01

for tol in (0.10, 0.20, 0.30):
    A_ub = np.vstack([M for B in Bs_lp for M in (A_CB[B], -A_CB[B])] + [2.0 * np.ones((1, nJ))])
    b_ub = np.concatenate([
        v for _ in Bs_lp for v in (
            (1.0 + tol) * gamma_exp * np.ones(len(T_lp)),
            -(1.0 - tol) * gamma_exp * np.ones(len(T_lp)),
        )
    ] + [[1.0]])
    res_chi19 = optimize.linprog(c_chi[1.90], A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")
    res_chi20 = optimize.linprog(c_chi[2.00], A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")
    res_n = optimize.linprog(2.0 * np.ones(nJ), A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")
    assert res_chi19.success and res_chi20.success and res_n.success
    print(f"  Multi-field B=0..8T, tol=+-{tol*100:2.0f}%: min chi(1.9K)={res_chi19.fun*1e4:.3f}e-4, "
          f"min chi(2.0K)={res_chi20.fun*1e4:.3f}e-4 (chi(6K)={(c_chi[6.00]@res_chi20.x)*1e4:.3f}e-4), "
          f"min n_spin={res_n.fun*100:.3f}%")
    assert res_chi19.fun > 3.30e-4
    assert res_chi20.fun > 3.34e-4
    assert res_n.fun > 0.0095

# 4B. Inverse Multi-Field LP: maximize uniform floor g_min <= C(T, B)/T across ALL T in [0.3, 1.5] K, B in {0..8} T
print("4B. Inverse Multi-Field LP (max uniform floor g_min across [0.3, 1.5] K & 0..8 T, 2*sum(rho) <= 1):")
A_stack_all = np.vstack([A_CB[B] for B in Bs_lp])
n_rows = A_stack_all.shape[0]

def solve_max_floor_lp(T_chi, chi_cap, flat_ratio=None, extra_chi_cons=None):
    """
    Maximize g_min s.t. C(T,B)/T >= g_min (all T, B),
    optional C(T,B)/T <= flat_ratio * g_min,
    chi(T_chi) <= chi_cap, optional extra (T_k, chi_k) constraints, and 2*sum(rho) <= 1.
    """
    c_obj = np.zeros(nJ + 1)
    c_obj[-1] = -1.0  # maximize g_min
    rows = [
        np.hstack([-A_stack_all, np.ones((n_rows, 1))]),
        np.hstack([chi_dimer_emu(J_lp, T_chi)[None, :], np.zeros((1, 1))]),
        np.hstack([2.0 * np.ones((1, nJ)), np.zeros((1, 1))]),
    ]
    rhs = [np.zeros(n_rows), np.array([chi_cap]), np.array([1.0])]
    if extra_chi_cons:
        for Tk, ck in extra_chi_cons:
            rows.append(np.hstack([chi_dimer_emu(J_lp, Tk)[None, :], np.zeros((1, 1))]))
            rhs.append(np.array([ck]))
    if flat_ratio is not None:
        rows.append(np.hstack([A_stack_all, -flat_ratio * np.ones((n_rows, 1))]))
        rhs.append(np.zeros(n_rows))
    res = optimize.linprog(c_obj, A_ub=np.vstack(rows), b_ub=np.concatenate(rhs), bounds=(0, None), method="highs")
    assert res.success
    rho = res.x[:nJ]
    g_min = float(res.x[-1])
    vals = A_stack_all @ rho
    return g_min, float(vals.max()), float(2.0 * np.sum(rho)), float(c_chi[6.00] @ rho), rho

inv_cases = [
    ("Tier 1a: Shimizu SQUID (1.90 K, 2.900e-4)",               1.90, chi_squid_shimizu_1p9K),
    ("Tier 1b: Shimizu SQUID (2.00 K, 2.900e-4)",               2.00, chi_squid_shimizu_1p9K),
    ("Tier 1c: Saito SQUID   (2.06 K, 2.612e-4)",               2.06, chi_squid_saito_2p06K),
    ("Tier 2a: Miksch #1 TOTAL B||a* (3.83 K mean, 2.036e-4)",  3.83, chi_s1_tot_3p83K_mean),
    ("Tier 2a': Miksch #1 TOTAL B||a* (3.83 K max, 2.059e-4)",  3.83, chi_s1_tot_3p83K_max),
    ("Tier 2b: Miksch #1 TOTAL B||a* (+15% cal, 2.342e-4)",     3.83, chi_s1_tot_3p83K_cal15),
    ("Tier 2b': Miksch #1 TOTAL B||a* (max+15%, 2.368e-4)",     3.83, chi_s1_tot_3p83K_max_cal15),
    ("Tier 2c: Miksch #1 TOTAL B||b (3.80 K, 2.015e-4)",        3.80, chi_s1_b_tot_3p80K),
    ("Tier 2c': Miksch #1 TOTAL B||b (+15% cal, 2.317e-4)",     3.80, chi_s1_b_tot_3p80K_cal15),
    ("Tier 2d: Miksch #1 TOTAL B||c (4.50 K, 2.490e-4)",        4.50, chi_s1_c_tot_4p50K),
    ("Tier 2d': Miksch #1 TOTAL B||c (+15% cal, 2.864e-4)",     4.50, chi_s1_c_tot_4p50K_cal15),
    ("Tier 2e: Miksch #2 TOTAL main (2.34 K mean, 0.495e-4)",   2.34, chi_s2_mean),
    ("Tier 2f: Miksch #2 TOTAL main (2.34 K+15%, 0.570e-4)",    2.34, chi_s2_upper),
    ("Sub-2s1: Miksch #1 shifted ONLY (3.83 K mean, 0.530e-4)", 3.83, chi_s1_def_3p83K_mean),
    ("Sub-2s1': Miksch #1 shifted ONLY (max+15%, 0.843e-4)",    3.83, chi_s1_def_3p83K_upper),
    ("Sub-2s2: Miksch #1 shifted Curie (2.00 K nom, 1.020e-4)", 2.00, chi_s1_curie_2K_nom),
    ("Sub-2s2': Miksch #1 shifted Curie (max+15%, 1.941e-4)",   2.00, chi_s1_curie_2K_hi_cal),
]
inv_results = {}
for idx_case, (name, T_c, cap) in enumerate(inv_cases):
    g_min, g_max, n_sp, chi6, rho = solve_max_floor_lp(T_c, cap, flat_ratio=None)
    inv_results[idx_case] = (g_min, g_max, n_sp, chi6, rho)
    print(f"  {name:58s}: max g_min={g_min:5.2f} ({g_min/gamma_exp*100:5.1f}%), "
          f"max C/T={g_max:5.2f}, n_spin={n_sp*100:.2f}%, chi(6K)={chi6*1e4:.2f}e-4")

# Multi-T check on Sample #1 B || a* TOTAL curve across ALL 9 temperatures (3.83-6.71 K)
# AND flat (+-10% band, flat_ratio = 1.2222) explicit feasible solution under Sample #1 total ESR:
s1_higher_T_cons = [
    (float(T_s1_paired[k]), float(s5_tot_paired[k])) for k in range(3, 11)
]
g_s1_multiT, gmax_s1_mT, nsp_s1_mT, chi6_s1_mT, rho_s1_mT = solve_max_floor_lp(
    3.83, chi_s1_tot_3p83K_mean, flat_ratio=None, extra_chi_cons=s1_higher_T_cons
)
g_s1_flat, gmax_s1_fl, nsp_s1_fl, chi6_s1_fl, rho_s1_fl = solve_max_floor_lp(
    3.83, chi_s1_tot_3p83K_mean, flat_ratio=1.2222, extra_chi_cons=s1_higher_T_cons
)
chi19_s1_fl = float(c_chi[1.90] @ rho_s1_fl)
print(f"  Sample #1 multi-T (3.83-6.71 K) check: max g_min={g_s1_multiT:.3f} ({g_s1_multiT/gamma_exp*100:.2f}%), "
      f"unchanged from single-T 3.83 K ({inv_results[3][0]:.3f})")
print(f"  Sample #1 explicit flat (+-10%) multi-T feasible: C/T in [{g_s1_flat:.2f}, {gmax_s1_fl:.2f}] "
      f"({g_s1_flat/gamma_exp*100:.1f}%-{gmax_s1_fl/gamma_exp*100:.1f}%), n_spin={nsp_s1_fl*100:.3f}%, "
      f"chi(1.9K)={chi19_s1_fl*1e4:.3f}e-4, chi(3.83K)={float(c_chi[3.83]@rho_s1_fl)*1e4:.3f}e-4, "
      f"chi(6K)={chi6_s1_fl*1e4:.3f}e-4")
assert abs(g_s1_multiT - inv_results[3][0]) < 1e-6
assert g_s1_flat / gamma_exp > 0.39 and nsp_s1_fl < 0.006 and chi19_s1_fl < chi_squid_shimizu_1p9K

# Explicit dilute (minimum-n_spin) feasible distributions achieving >= 60.0% of 12.6 under Shimizu SQUID:
g_60 = 0.60 * gamma_exp  # 7.56 mJ/(mol K^2)
sparse_fe = {}
for Tc in (1.90, 2.00):
    rows_sp = [-A_stack_all, A_stack_all, c_chi[Tc][None, :], c_chi[6.00][None, :]]
    rhs_sp = [
        -g_60 * np.ones(n_rows),
        (1.2222 * g_60) * np.ones(n_rows),
        np.array([chi_squid_shimizu_1p9K]),
        np.array([chi_squid_saito_6p05K]),
    ]
    res_sp = optimize.linprog(2.0 * np.ones(nJ), A_ub=np.vstack(rows_sp), b_ub=np.concatenate(rhs_sp), bounds=(0, None), method="highs")
    assert res_sp.success
    rho_sp = res_sp.x
    vals_sp = A_stack_all @ rho_sp
    n_sp_val = float(2.0 * np.sum(rho_sp))
    chi_tc_val = float(c_chi[Tc] @ rho_sp)
    chi_6k_val = float(c_chi[6.00] @ rho_sp)
    sparse_fe[Tc] = (vals_sp.min(), vals_sp.max(), n_sp_val, chi_tc_val, chi_6k_val)
    print(f"  Explicit dilute feasible @ T_chi={Tc:.2f} K (<=2.90e-4, >=60%): C/T in [{vals_sp.min():.2f}, {vals_sp.max():.2f}] "
          f"({vals_sp.min()/gamma_exp*100:.1f}%-{vals_sp.max()/gamma_exp*100:.1f}%), n_spin={n_sp_val*100:.3f}%, "
          f"chi({Tc:.1f}K)={chi_tc_val*1e4:.3f}e-4, chi(6K)={chi_6k_val*1e4:.3f}e-4")

# Assert Tier-1 SQUID findings:
assert inv_results[0][0] / gamma_exp > 0.61 and inv_results[0][0] / gamma_exp < 0.62
assert inv_results[1][0] / gamma_exp > 0.60
assert sparse_fe[1.90][0] >= g_60 - 1e-6 and sparse_fe[1.90][2] < 0.009 and sparse_fe[1.90][4] < chi_squid_saito_6p05K
assert sparse_fe[2.00][0] >= g_60 - 1e-6 and sparse_fe[2.00][2] < 0.009 and sparse_fe[2.00][4] < chi_squid_saito_6p05K
# Assert Round 2 Tier-2 Sample #1 TOTAL multi-field LP caps (~39.3%-45.7% for B||a*, 38.9%-44.8% for B||b, 48.3%-55.5% for B||c):
assert 0.39 < inv_results[3][0] / gamma_exp < 0.40   # Tier 2a Sample #1 B||a* total mean
assert 0.45 < inv_results[5][0] / gamma_exp < 0.46   # Tier 2b Sample #1 B||a* total +15% cal
assert 0.385 < inv_results[7][0] / gamma_exp < 0.395 # Tier 2c Sample #1 B||b total
assert 0.48 < inv_results[9][0] / gamma_exp < 0.49   # Tier 2d Sample #1 B||c total
# Assert Tier-2 Sample #2 TOTAL main-line caps (~10.1%-11.6%):
assert 0.10 < inv_results[11][0] / gamma_exp < 0.105 # Tier 2e Sample #2 2.34 K mean
assert 0.11 < inv_results[12][0] / gamma_exp < 0.12  # Tier 2f Sample #2 2.34 K +15% cal


# =============================================================================
# 5. Model-Class Boundary: Isolated Dimers vs. Interacting N_c = 4, 6 Clusters
# =============================================================================
print("\n=== 5. Isolated Dimers vs. Exact Diagonalization of Interacting Even-Spin Clusters ===")

# 5A. Isolated higher-spin / DM / anisotropic dimers (all obey R_W > 2.9)
for S in (1, 2, 3):
    gS = 2 * S + 1
    Sz2 = S * (S + 1) / 3.0
    I_S, _ = integrate.quad(lambda x: x * x * gS * math.exp(-x) / ((1.0 + gS * math.exp(-x)) ** 2), 0.0, np.inf)
    K_S, _ = integrate.quad(lambda x: gS * Sz2 * math.exp(-x) / (1.0 + gS * math.exp(-x)), 0.0, np.inf)
    RW_S = (4.0 * math.pi ** 2 / 3.0) * (K_S / I_S)
    print(f"  Isolated Singlet -> Spin-{S} flat distribution: R_W = {RW_S:.4f}")
    assert RW_S >= RW_RS_0 - 1e-4

sx = np.array([[0, 0.5], [0.5, 0]], dtype=complex)
sy = np.array([[0, -0.5j], [0.5j, 0]], dtype=complex)
sz = np.array([[0.5, 0], [0, -0.5]], dtype=complex)
I2 = np.eye(2, dtype=complex)
S1x, S2x = np.kron(sx, I2), np.kron(I2, sx)
S1y, S2y = np.kron(sy, I2), np.kron(I2, sy)
S1z, S2z = np.kron(sz, I2), np.kron(I2, sz)
H_heis = S1x @ S2x + S1y @ S2y + S1z @ S2z
H_dm_z = S1x @ S2y - S1y @ S2x
Stotz, Stotx = S1z + S2z, S1x + S2x

def dimer_matrix_c_chi(H0, T=1.0, eps=1e-4):
    ev = np.linalg.eigvalsh(H0)
    dE = (ev - ev.min()) / T
    w = np.exp(-np.clip(dE, 0.0, 700.0))
    Z = np.sum(w)
    e1 = np.sum(w * dE) / Z
    e2 = np.sum(w * dE * dE) / Z
    c_val = float(e2 - e1 * e1)
    def chi_op(Op):
        def lnZ(h):
            e = np.linalg.eigvalsh(H0 - h * Op)
            e0 = e.min()
            return float(-e0 / T + np.log(np.sum(np.exp(-np.clip((e - e0) / T, 0.0, 700.0)))))
        return T * (lnZ(eps) - 2.0 * lnZ(0.0) + lnZ(-eps)) / (eps ** 2)
    czz = chi_op(Stotz)
    cxx = chi_op(Stotx)
    return c_val, czz, (czz + 2.0 * cxx) / 3.0

Js_dm = np.geomspace(1e-4, 30.0, 1000)
for label, H_unit in [
    ("Heisenberg (D/J=0)", H_heis),
    ("Heis + DM (D/J=0.10)", H_heis + 0.10 * H_dm_z),
    ("Heis + DM (D/J=0.20)", H_heis + 0.20 * H_dm_z),
    ("XXZ (Jxy/Jz=0.50)", 0.50 * (S1x @ S2x + S1y @ S2y) + S1z @ S2z),
    ("XY (Jz=0)", S1x @ S2x + S1y @ S2y),
]:
    vals = [dimer_matrix_c_chi(float(J) * H_unit, T=1.0) for J in Js_dm]
    Ic = float(np.trapezoid([v[0] for v in vals], Js_dm))
    Kzz = float(np.trapezoid([v[1] for v in vals], Js_dm))
    Kiso = float(np.trapezoid([v[2] for v in vals], Js_dm))
    RW_iso = (4.0 * math.pi ** 2 / 3.0) * Kiso / Ic
    RW_zz = (4.0 * math.pi ** 2 / 3.0) * Kzz / Ic
    print(f"  Isolated dimer {label:22s}: R_W(powder) = {RW_iso:.4f}, R_W(zz) = {RW_zz:.4f}")
    assert RW_iso > 2.90

# 5B. Exact diagonalization of interacting even-spin S=1/2 Heisenberg clusters (N_c = 2, 4, 6)
def ed_heisenberg_cluster_RW(N, bonds):
    dim = 1 << N
    sectors = {}
    for st in range(dim):
        nup = st.bit_count()
        sectors.setdefault(nup, []).append(st)

    all_E = []
    all_M2 = []
    for nup, basis in sectors.items():
        M = nup - 0.5 * N
        idx_map = {st: k for k, st in enumerate(basis)}
        nb = len(basis)
        H_sec = np.zeros((nb, nb), dtype=float)
        for k, st in enumerate(basis):
            for i, j, Jij in bonds:
                bi = (st >> i) & 1
                bj = (st >> j) & 1
                if bi == bj:
                    H_sec[k, k] += 0.25 * Jij
                else:
                    H_sec[k, k] -= 0.25 * Jij
                    flipped = st ^ ((1 << i) | (1 << j))
                    H_sec[idx_map[flipped], k] += 0.5 * Jij
        ev = np.linalg.eigvalsh(H_sec)
        all_E.append(ev)
        all_M2.append(np.full(nb, M * M))

    E = np.concatenate(all_E)
    M2 = np.concatenate(all_M2)
    E = E - np.min(E)
    assert np.all(M2[E < 1e-10] < 1e-12)

    def c_of_u(u):
        x = u * E
        w = np.exp(-np.clip(x, 0.0, 700.0))
        Z = np.sum(w)
        e1 = np.sum(w * x) / Z
        e2 = np.sum(w * x * x) / Z
        return float(e2 - e1 * e1)

    def chi_of_u(u):
        w = np.exp(-np.clip(u * E, 0.0, 700.0))
        return float(np.sum(w * M2) / np.sum(w))

    Ic1, _ = integrate.quad(c_of_u, 0.0, 5.0, epsabs=1e-11, epsrel=1e-9, limit=100)
    Ic2, _ = integrate.quad(c_of_u, 5.0, 200.0, epsabs=1e-11, epsrel=1e-9, limit=100)
    Ic3, _ = integrate.quad(c_of_u, 200.0, np.inf, epsabs=1e-11, epsrel=1e-9, limit=100)
    K1, _ = integrate.quad(chi_of_u, 0.0, 5.0, epsabs=1e-11, epsrel=1e-9, limit=100)
    K2, _ = integrate.quad(chi_of_u, 5.0, 200.0, epsabs=1e-11, epsrel=1e-9, limit=100)
    K3, _ = integrate.quad(chi_of_u, 200.0, np.inf, epsabs=1e-11, epsrel=1e-9, limit=100)
    Ic = Ic1 + Ic2 + Ic3
    Kchi = K1 + K2 + K3
    RW = (4.0 * math.pi ** 2 / 3.0) * (Kchi / Ic)

    exc_mask = E > 1e-8
    E1 = float(np.min(E[exc_mask]))
    E1_M2 = M2[np.abs(E - E1) < 1e-7]
    g1 = len(E1_M2)
    is_singlet_exc = bool(np.all(E1_M2 < 1e-12))
    return RW, Ic, Kchi, E1, g1, is_singlet_exc, E, M2

cluster_specs = [
    ("N=2 AF dimer (benchmark)", 2, [(0, 1, 1.0)]),
    ("N=4 unfrustrated square", 4, [(0, 1, 1.0), (1, 2, 1.0), (2, 3, 1.0), (3, 0, 1.0)]),
    ("N=4 open chain", 4, [(0, 1, 1.0), (1, 2, 1.0), (2, 3, 1.0)]),
    ("N=4 tetrahedron (all-to-all)", 4, [(i, j, 1.0) for i in range(4) for j in range(i + 1, 4)]),
    ("N=4 frustrated plaquette (J2/J1=0.50)", 4,
     [(0, 1, 1.0), (1, 2, 1.0), (2, 3, 1.0), (3, 0, 1.0), (0, 2, 0.50), (1, 3, 0.50)]),
    ("N=4 frustrated plaquette (J2/J1=0.80)", 4,
     [(0, 1, 1.0), (1, 2, 1.0), (2, 3, 1.0), (3, 0, 1.0), (0, 2, 0.80), (1, 3, 0.80)]),
    ("N=4 frustrated plaquette (J2/J1=0.95)", 4,
     [(0, 1, 1.0), (1, 2, 1.0), (2, 3, 1.0), (3, 0, 1.0), (0, 2, 0.95), (1, 3, 0.95)]),
    ("N=6 uniform hexagon ring", 6, [(i, (i + 1) % 6, 1.0) for i in range(6)]),
    ("N=6 triangular cluster (2 tri + bridge)", 6,
     [(0, 1, 1.0), (1, 2, 1.0), (2, 0, 1.0), (3, 4, 1.0), (4, 5, 1.0), (5, 3, 1.0),
      (1, 3, 1.0), (2, 3, 1.0), (2, 4, 1.0)]),
    ("N=6 frustrated J1-J2 ring (J2/J1=0.45)", 6,
     [(i, (i + 1) % 6, 1.0) for i in range(6)] + [(i, (i + 2) % 6, 0.45) for i in range(6)]),
]

print("Exact diagonalization of interacting even-spin S=1/2 Heisenberg clusters (flat-J0 R_W):")
ed_RWs = {}
for name, N_c, bonds in cluster_specs:
    RW, Ic, Kchi, E1, g1, is_s0, E_spec, M2_spec = ed_heisenberg_cluster_RW(N_c, bonds)
    ed_RWs[name] = RW
    tag = "S=0 singlet" if is_s0 else "S!=0 magnetic"
    print(f"  {name:42s}: R_W = {RW:.4f} (Ic={Ic:6.3f}, K={Kchi:.3f}) | E1={E1:.3f} (g={g1}, {tag})")

assert abs(ed_RWs["N=2 AF dimer (benchmark)"] - RW_RS_0) < 1e-6
assert ed_RWs["N=6 triangular cluster (2 tri + bridge)"] < 2.50
assert ed_RWs["N=4 frustrated plaquette (J2/J1=0.50)"] < 2.58
assert ed_RWs["N=4 frustrated plaquette (J2/J1=0.80)"] < 1.93
assert ed_RWs["N=4 frustrated plaquette (J2/J1=0.95)"] < 0.85
assert ed_RWs["N=6 frustrated J1-J2 ring (J2/J1=0.45)"] < 1.38

# Explicit microscopic S=0 -> S=0 VBS plaquette TLS check at B = 8 T:
J1_pl, J2_pl = 40.0, 39.5
_, _, _, _, _, _, E_pl_unit, M2_pl = ed_heisenberg_cluster_RW(
    4, [(0, 1, 1.0), (1, 2, 1.0), (2, 3, 1.0), (3, 0, 1.0), (0, 2, J2_pl / J1_pl), (1, 3, J2_pl / J1_pl)]
)
E_pl = J1_pl * E_pl_unit
levels_pl = []
for SA in (0, 1):
    for SB in (0, 1):
        for St in range(abs(SA - SB), SA + SB + 1):
            E_lvl = 0.5 * J1_pl * (St * (St + 1) - SA * (SA + 1) - SB * (SB + 1)) + 0.5 * J2_pl * (SA * (SA + 1) + SB * (SB + 1) - 3.0)
            for m in range(-St, St + 1):
                levels_pl.append((E_lvl, m))
E_pl_an = np.array([lv[0] for lv in levels_pl])
M_pl_an = np.array([lv[1] for lv in levels_pl])
assert np.max(np.abs(np.sort(E_pl_an - E_pl_an.min()) - np.sort(E_pl))) < 1e-11

def c_plaquette(T, B):
    Eb = E_pl_an - h_per_T * B * M_pl_an
    dE = (Eb - np.min(Eb)) / T
    w = np.exp(-np.clip(dE, 0.0, 700.0))
    Z = np.sum(w)
    e1 = np.sum(w * dE) / Z
    e2 = np.sum(w * dE * dE) / Z
    return float(e2 - e1 * e1)

c_pl_0T = c_plaquette(1.0, 0.0)
c_pl_8T = c_plaquette(1.0, 8.0)
rel_shift_pl = abs(c_pl_8T - c_pl_0T) / c_pl_0T
print("  Microscopic S=0->S=0 plaquette TLS (J1=40 K, J2=39.5 K -> Delta_SS=1.0 K, Delta_ST=40.0 K):")
print(f"    C(1 K, 0 T) = {c_pl_0T:.10f} kB, C(1 K, 8 T) = {c_pl_8T:.10f} kB, rel shift = {rel_shift_pl:.2e}")
assert rel_shift_pl < 2e-9


# =============================================================================
# 6. 1D Spin-1/2 Heisenberg VBS Domain Walls
# =============================================================================
print("\n=== 6. 1D Spin-1/2 Heisenberg VBS Domain Walls ===")
RW_1D = (4.0 * math.pi ** 2 / 3.0) * (1.0 / (math.pi ** 2)) / (2.0 / 3.0)
assert abs(RW_1D - 2.0) < 1e-12
chi_1D_126 = RW_1D * chi_over_gamma_RW1 * gamma_exp  # emu/mol
chi_1D_150 = RW_1D * chi_over_gamma_RW1 * gamma_hi
gamma_1D_shimizu = chi_squid_shimizu_1p9K / (RW_1D * chi_over_gamma_RW1)
gamma_1D_saito = chi_squid_saito_2p06K / (RW_1D * chi_over_gamma_RW1)
gamma_1D_s1_tot = chi_s1_tot_3p83K_mean / (RW_1D * chi_over_gamma_RW1)
gamma_1D_s1_tot_cal15 = chi_s1_tot_3p83K_cal15 / (RW_1D * chi_over_gamma_RW1)
gamma_1D_s2_tot = chi_s2_mean / (RW_1D * chi_over_gamma_RW1)
gamma_1D_s2_tot_cal15 = chi_s2_upper / (RW_1D * chi_over_gamma_RW1)
G_Q = (math.pi ** 2 * kB ** 2) / (3.0 * h_planck)  # W K^-2

print(f"Exact 1D AFH Wilson ratio R_W^1D = {RW_1D:.6f}")
print(f"Forced Pauli chi_1D for 100% of gamma: {chi_1D_126*1e4:.3f}e-4 (gamma=12.6), {chi_1D_150*1e4:.3f}e-4 emu/mol (gamma=15.0)")
print(f"Inverted 1D chain caps (total susceptibility, since unshifted domain walls stay at B_main):")
print(f"  Shimizu SQUID  (2.900e-4): <= {gamma_1D_shimizu:5.2f} ({gamma_1D_shimizu/gamma_exp*100:5.1f}%)")
print(f"  Saito SQUID    (2.612e-4): <= {gamma_1D_saito:5.2f} ({gamma_1D_saito/gamma_exp*100:5.1f}%)")
print(f"  Miksch #1 tot  (2.036e-4): <= {gamma_1D_s1_tot:5.2f} ({gamma_1D_s1_tot/gamma_exp*100:5.1f}%) "
      f"[+15% cal 2.342e-4: <= {gamma_1D_s1_tot_cal15:5.2f} ({gamma_1D_s1_tot_cal15/gamma_exp*100:5.1f}%)]")
print(f"  Miksch #2 tot  (0.495e-4): <= {gamma_1D_s2_tot:5.2f} ({gamma_1D_s2_tot/gamma_exp*100:5.1f}%) "
      f"[+15% cal 0.570e-4: <= {gamma_1D_s2_tot_cal15:5.2f} ({gamma_1D_s2_tot_cal15/gamma_exp*100:5.1f}%)]")
for J_dw in (250.0, 100.0, 50.0, 25.0, 12.0, 5.38):
    f_dw = (gamma_exp * 1e-3) * (3.0 * J_dw) / (2.0 * R)
    xi_a = 2.0 / f_dw
    h_ratio = h_8T / (2.0 * J_dw)
    k_per_la_mW_cm = 0.5 * G_Q * f_dw * (a_tri ** 2) / V_fu * 10.0
    print(f"  J_dw={J_dw:6.2f} K: f_dw={f_dw*100:5.2f}%, xi/a={xi_a:5.1f}, "
          f"h(8T)/h_sat={h_ratio:.2f}, kappa_dw/T = {k_per_la_mW_cm:.5f} * (l_dw/a) mW/(K^2 cm)")

assert chi_1D_126 > chi_squid_shimizu_1p9K
assert abs(gamma_1D_shimizu - 10.55) < 0.05
assert abs(gamma_1D_s1_tot - 7.41) < 0.05
assert abs(gamma_1D_s2_tot - 1.80) < 0.05
assert abs((gamma_exp * 1e-3) * (3.0 * 250.0) / (2.0 * R) - 0.5683) < 0.001


# =============================================================================
# 7. Non-Magnetic (S = 0) Localized TLS & STM Phonon-Scattering Constraint
# =============================================================================
print("\n=== 7. Non-Magnetic (S = 0) TLS Density, Sound Velocity & Phonon Scattering ===")
c_vol = (gamma_exp * 1e-3) / V_mol            # J m^-3 K^-2
c_mass_uJ = (gamma_exp * 1e-3) / (M_mol * 1e-3) * 1e3  # uJ g^-1 K^-2
n0_SH = 6.0 * c_vol / (math.pi ** 2 * kB ** 2)  # J^-1 m^-3
n0_SH_fu_K = n0_SH * V_fu * kB                  # TLS per f.u. per K

print(f"At 100% S=0 (gamma=12.6): c_vol = {c_vol:.2f} J/(m^3 K^2), c_mass = {c_mass_uJ:.2f} uJ/(g K^2)")
print(f"  n0^SH = {n0_SH:.3e} J^-1 m^-3 = {n0_SH_fu_K:.4e} TLS/(f.u. * K)")
print(f"  Active S=0 fraction f_S0 = {n0_SH_fu_K*6.0*100:.2f}% (W=6 K), "
      f"{n0_SH_fu_K*12.0*100:.2f}% (W=12 K), {n0_SH_fu_K*30.0*100:.2f}% (W=30 K)")
assert abs(n0_SH - 8.091e46) < 0.02e46

beta_ref = 14.0e-3  # J/(mol K^4)
vs_ref = ((2.0 * math.pi ** 2 / 5.0) * (kB ** 4) * V_mol / ((hbar ** 3) * beta_ref)) ** (1.0 / 3.0)
E_mod_ref = rho_mass * (vs_ref ** 2)  # Pa
Theta_D_fu = ((12.0 * math.pi ** 4 / 5.0) * R / beta_ref) ** (1.0 / 3.0)
Theta_D_atom = (60.0 ** (1.0 / 3.0)) * Theta_D_fu
print(f"At beta=14 mJ/(mol K^4): v_s = {vs_ref:.1f} m/s, rho*v_s^2 = {E_mod_ref/1e9:.2f} GPa, "
      f"Theta_D(60 atoms/fu) = {Theta_D_atom:.1f} K")
assert abs(vs_ref - 1631.0) < 1.0
assert abs(Theta_D_atom - 202.7) < 0.5

I_STM, _ = integrate.quad(
    lambda x: (x ** 3) * math.exp(x) * (math.exp(x) + 1.0) / ((math.exp(x) - 1.0) ** 3) if x > 1e-4 else 2.0,
    0.0,
    100.0,
)
assert abs(I_STM - math.pi ** 2) < 1e-8
print(f"Exact STM phonon integral = {I_STM:.8f} (pi^2 = {math.pi**2:.8f})")

print("Baseline (f_TLS = 1.0, Lambda_cal = 1):")
for gam_eV in (0.02, 0.03, 0.05, 0.10, 0.50, 1.00):
    gam_J = gam_eV * eV_J
    C_TLS = n0_SH * (gam_J ** 2) / E_mod_ref
    l_over_lam = 1.0 / (2.0 * math.pi ** 2 * C_TLS * math.tanh(1.9))
    k_T2_W_m = (kB ** 3) / (2.0 * math.pi * (hbar ** 2) * vs_ref * C_TLS)
    print(f"  gamma_el={gam_eV:4.2f} eV: C_TLS={C_TLS:.2e}, l_ph/lambda_ph={l_over_lam:6.1f}, "
          f"kappa_TLS/T(0.1K)={k_T2_W_m*0.1*10:.4f}, (1K)={k_T2_W_m*1.0*10:.4f} mW/(K^2 cm)")
    if gam_eV >= 0.50:
        assert l_over_lam < 1.0

print("STM sensitivity across Lambda_cal in {1, 5, 10} and S=0 share f_TLS in {0.4, 0.6, 0.9, 1.0}:")
for f_tls in (1.0, 0.9, 0.6, 0.4):
    for lam_cal in (1.0, 5.0, 10.0):
        P_ac = f_tls * n0_SH / lam_cal
        gam_lo = math.sqrt(1e-4 * E_mod_ref / P_ac) / eV_J
        gam_hi = math.sqrt(1e-3 * E_mod_ref / P_ac) / eV_J
        C_1eV = P_ac * (eV_J ** 2) / E_mod_ref
        l_1eV = 1.0 / (2.0 * math.pi ** 2 * C_1eV * math.tanh(1.9))
        print(f"  f_TLS={f_tls:.1f}, Lambda_cal={lam_cal:4.1f}: glassy gamma_el in [{gam_lo:.3f}, {gam_hi:.3f}] eV, "
              f"at 1.0 eV: C_TLS={C_1eV:.3e} (l/lam={l_1eV:.2f})")
        assert C_1eV > 0.015


# =============================================================================
# 8. Gapped-Hiding Minimax LP on [0.075, 1.5] K
# =============================================================================
print("\n=== 8. Gapped S=0 Hiding Test on [0.075, 1.5] K ===")
def c_tls_mJ(E, T):
    x = E / T
    ex = np.exp(-np.clip(x, 0.0, 700.0))
    return (R * 1e3 / T) * (x ** 2) * ex / ((1.0 + ex) ** 2)

T_hide = np.geomspace(0.075, 1.5, 40)
A_0, beta_0 = 0.25, 14.0
Cp_T_ref = A_0 / (T_hide ** 3) + gamma_exp + beta_0 * (T_hide ** 2)

err_046, err_100 = None, None
for E_min in (0.46, 0.70, 1.00, 1.20, 1.50):
    E_grid = np.linspace(E_min, 6.0, 200)
    nE = len(E_grid)
    M_tls = np.array([[c_tls_mJ(float(E), float(T)) for E in E_grid] for T in T_hide])
    col_A = (1.0 / (T_hide ** 3))[:, None]
    col_t = Cp_T_ref[:, None]
    y_tar = Cp_T_ref - beta_0 * (T_hide ** 2)
    M_base = np.hstack([M_tls, col_A])
    A_ub = np.vstack([np.hstack([M_base, -col_t]), np.hstack([-M_base, -col_t])])
    b_ub = np.concatenate([y_tar, -y_tar])
    c_obj = np.zeros(nE + 2)
    c_obj[-1] = 1.0
    res = optimize.linprog(c_obj, A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")
    assert res.success
    t_err = float(res.x[-1])
    A_fit = float(res.x[nE])
    f_tls = float(np.sum(res.x[:nE]))
    print(f"  E_min={E_min:4.2f} K (fixed beta=14.0): max rel err = {t_err*100:5.2f}%, A_fit={A_fit:.3f}, f_TLS={f_tls*100:.3f}%")
    if abs(E_min - 0.46) < 1e-6:
        err_046 = t_err
    if abs(E_min - 1.00) < 1e-6:
        err_100 = t_err

assert err_046 < 0.005
assert err_100 < 0.05


# =============================================================================
# 9. Exact Two-Site 63/65Cu NQR (Kobayashi 2020), h8 vs d8 Schottky & Defect Upturn
# =============================================================================
print("\n=== 9. Exact Two-Site 63/65Cu NQR, h8 vs d8 Nuclear Schottky & Defect Upturn ===")
gam_H = 42.577478518  # MHz/T, I=1/2
gam_D = 6.53590       # MHz/T, I=1
gam_63Cu = 11.285     # MHz/T, I=3/2
gam_65Cu = 12.089     # MHz/T, I=3/2
gam_14N = 3.077       # MHz/T, I=1

nu_63_1, nu_63_2 = 40.70e6, 41.95e6  # Hz
nu_65_1, nu_65_2 = 37.68e6, 38.82e6  # Hz
A_NQR_mJ = (R / 4.0) * (
    0.6917 * ((h_planck * nu_63_1 / kB) ** 2 + (h_planck * nu_63_2 / kB) ** 2)
    + 0.3083 * ((h_planck * nu_65_1 / kB) ** 2 + (h_planck * nu_65_2 / kB) ** 2)
) * 1e3  # mJ K / mol (exact for 1 Cu1 + 1 Cu2 per formula unit)

def A_nuc_mJ(B, deuterated=False):
    if not deuterated:
        th_HD = h_planck * (gam_H * 1e6 * B) / kB
        A_HD = 16.0 * R * (0.5 * 1.5 / 3.0) * (th_HD ** 2) * 1e3
    else:
        th_HD = h_planck * (gam_D * 1e6 * B) / kB
        A_HD = 16.0 * R * (1.0 * 2.0 / 3.0) * (th_HD ** 2) * 1e3
    th_63 = h_planck * (gam_63Cu * 1e6 * B) / kB
    th_65 = h_planck * (gam_65Cu * 1e6 * B) / kB
    th_N = h_planck * (gam_14N * 1e6 * B) / kB
    A_Cu = 2.0 * R * (1.5 * 2.5 / 3.0) * (0.6917 * th_63 ** 2 + 0.3083 * th_65 ** 2) * 1e3
    A_N = 3.0 * R * (1.0 * 2.0 / 3.0) * (th_N ** 2) * 1e3
    return A_NQR_mJ + A_HD + A_Cu + A_N

print(f"Exact 2-site 63/65Cu NQR (Kobayashi 2020): A_NQR = {A_NQR_mJ:.5f} mJ K/mol -> "
      f"C_NQR/T(0.3 K) = {A_NQR_mJ / 0.3**3:.3f} mJ/(mol K^2), T_cross = {(A_NQR_mJ/gamma_exp)**(1/3)*1e3:.1f} mK")
for B in (0.0, 4.0, 8.0):
    Ah = A_nuc_mJ(B, False)
    Ad = A_nuc_mJ(B, True)
    Th = (Ah / gamma_exp) ** (1.0 / 3.0)
    Td = (Ad / gamma_exp) ** (1.0 / 3.0)
    print(f"  B={B:.0f} T: h8 A_tot={Ah:.4f} mJ K/mol (T_cross={Th*1e3:5.1f} mK) | "
          f"d8 A_tot={Ad:.4f} mJ K/mol (T_cross={Td*1e3:5.1f} mK) | reduction={Ah/Ad:.2f}x")

assert abs(A_NQR_mJ - 0.01563) < 1e-4
assert abs(A_nuc_mJ(8.0, False) - 9.3343) < 0.01
assert abs(A_nuc_mJ(8.0, False) / A_nuc_mJ(8.0, True) - 9.29) < 0.05

# Sample-dependent magnetic defect upturn (n_def spanning Miksch #1 shifted 0.054% and Komatsu 0.0176%-0.240%)
res_ct = optimize.minimize_scalar(
    lambda x: -(x ** 3 * math.exp(-x) / ((1.0 + math.exp(-x)) ** 2)),
    bounds=(1.0, 6.0),
    method="bounded",
)
x_CT_peak = float(res_ct.x)
val_CT_peak = float(-res_ct.fun)
T_CT_peak = h_8T / x_CT_peak
assert abs(T_CT_peak - 3.317) < 0.01
for n_def in (n_Cu2_low_dimer, n_def_s1_nom, 0.001, n_Cu2_hi_dimer):
    c01 = (n_def / 2.0) * float(c_dimer_0_mJ(0.20, 0.10))
    c02 = (n_def / 2.0) * float(c_dimer_0_mJ(0.20, 0.20))
    c03 = (n_def / 2.0) * float(c_dimer_0_mJ(0.20, 0.30))
    c_at_Cpeak_8T = n_def * R * 1e3 * 0.439229 / (0.41678 * h_8T)
    c_CT_peak_8T = n_def * R * 1e3 * val_CT_peak / h_8T
    print(f"  n_def={n_def*100:.4f}% (J_eff=0.20 K): B=0 C/T(0.1,0.2,0.3 K)=({c01:.2f}, {c02:.2f}, {c03:.2f}) | "
          f"B=8T C/T peak@{T_CT_peak:.2f}K={c_CT_peak_8T:.2f} (at C-peak 4.49K: {c_at_Cpeak_8T:.2f}) mJ/(mol K^2)")

print("\nALL VERIFICATION CHECKS PASSED SUCCESSFULLY!")
sys.exit(0)
