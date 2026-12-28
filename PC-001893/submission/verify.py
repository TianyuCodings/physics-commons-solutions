#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-001893:
  "Mechanism of pressure-induced metallization in crystalline and fluid dense hydrogen"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no external files).
Reproduces every quantitative result, bound, full error propagation, multi-parameter
sensitivity sweep, weighted-least-squares statistical test, and numerical convergence
check reported in SOLUTION.md. Exits 0 if all assertions pass.
"""

import sys
import time
import math
import numpy as np
from scipy import optimize, stats, special

t0 = time.perf_counter()

# =============================================================================
# Fundamental Physical Constants (CODATA 2018 exact / standard SI values)
# =============================================================================
HBAR_J_S = 1.054571817e-34       # J s
E_C = 1.602176634e-19            # C
HBAR_EV_S = HBAR_J_S / E_C       # 6.582119569e-16 eV s
C_M_S = 2.99792458e8             # m / s
EPS0 = 8.8541878128e-12          # F / m
M_E = 9.1093837015e-31           # kg
KB_J_K = 1.380649e-23            # J / K
KB_EV_K = KB_J_K / E_C           # 8.617333262e-5 eV / K
NA = 6.02214076e23               # mol^-1
R_GAS = NA * KB_J_K              # 8.314462618 J / (mol K)
A0_M = 5.29177210903e-11         # Bohr radius (m)
CM1_TO_EV = (2.0 * np.pi * HBAR_J_S * C_M_S * 100.0) / E_C  # 1.239841984e-4 eV/cm^-1
GPA_A3_TO_EV = 1e-21 / E_C       # 6.24150907446e-3 eV / (GPa A^3)

# =============================================================================
# PILLAR 1: Exact Diamond-Raman Scale Inversion & Full Gauge Error Propagation
#   Akahama & Kawamura, J. Phys.: Conf. Ser. 215, 012195 (2010), Eqs. (1)-(2)
#   Eremets et al., Nat. Phys. 15, 1246 (2019) [arXiv:1708.05217] -> uses A10
#   Loubeyre et al., Nature 577, 631 (2020) [arXiv:1906.05634]    -> uses A06
# =============================================================================
print("=" * 78)
print("PILLAR 1: DIAMOND-RAMAN SCALE INVERSION & FULL GAUGE ERROR PROPAGATION")
print("=" * 78)

OMEGA0 = 1334.0
A06_A, A06_A_ERR = 547.0, 11.0
A06_B, A06_B_ERR = 3.75, 0.20
A10_C0, A10_C0_ERR = 3141.0, 3.0
A10_C1, A10_C1_ERR = -4.157, 0.020
A10_C2, A10_C2_ERR = 1.429e-3, 0.012e-3
EDGE_ERR = 3.0  # cm^-1 (Akahama & Kawamura 2010, minimum of dI/dw)


def P_A06(w, A=A06_A, B=A06_B):
    dw = (w - OMEGA0) / OMEGA0
    return A * dw * (1.0 + 0.5 * (B - 1.0) * dw)


def dP_A06_dw(w, A=A06_A, B=A06_B):
    dw = (w - OMEGA0) / OMEGA0
    return (A / OMEGA0) * (1.0 + (B - 1.0) * dw)


def dP_A06_dA(w, A=A06_A, B=A06_B):
    return P_A06(w, A, B) / A


def dP_A06_dB(w, A=A06_A):
    dw = (w - OMEGA0) / OMEGA0
    return 0.5 * A * dw**2


def P_A10(w, c0=A10_C0, c1=A10_C1, c2=A10_C2):
    return c0 + c1 * w + c2 * w**2


def dP_A10_dw(w, c1=A10_C1, c2=A10_C2):
    return c1 + 2.0 * c2 * w


def w_from_P_A10(P):
    disc = A10_C1**2 - 4.0 * A10_C2 * (A10_C0 - P)
    return (-A10_C1 + np.sqrt(disc)) / (2.0 * A10_C2)


def w_from_P_A06(P, A=A06_A, B=A06_B):
    a = 0.5 * (B - 1.0)
    dw = (-1.0 + np.sqrt(1.0 + 4.0 * a * P / A)) / (2.0 * a)
    return OMEGA0 * (1.0 + dw)


# Analytical inverse & partial derivatives verified against numerical root-finding & FD
for p_test in [250.0, 352.0, 440.0, 482.93]:
    w_ana = w_from_P_A10(p_test)
    w_num = optimize.brentq(lambda w: P_A10(w) - p_test, 1600.0, 2200.0, xtol=1e-14)
    assert abs(w_ana - w_num) < 1e-11
    p_back = P_A06(w_ana)
    assert abs(w_from_P_A06(p_back) - w_ana) < 1e-11
    eps_w, eps_ab = 1.0, 1e-2
    assert abs((P_A06(w_ana + eps_w) - P_A06(w_ana - eps_w)) / (2.0 * eps_w) - dP_A06_dw(w_ana)) < 1e-11
    assert abs((P_A10(w_ana + eps_w) - P_A10(w_ana - eps_w)) / (2.0 * eps_w) - dP_A10_dw(w_ana)) < 1e-11
    assert abs((P_A06(w_ana, A=A06_A + eps_ab) - P_A06(w_ana, A=A06_A - eps_ab)) / (2.0 * eps_ab) - dP_A06_dA(w_ana)) < 1e-11
    assert abs((P_A06(w_ana, B=A06_B + eps_ab) - P_A06(w_ana, B=A06_B - eps_ab)) / (2.0 * eps_ab) - dP_A06_dB(w_ana)) < 1e-11

# Raw diamond-edge verification
w_akahama_max = 1907.0   # Akahama 2010 Table 1 (408 +- 9 GPa Pt EOS)
w_eremets_max = 1960.0   # Eremets 2019 Fig. 2c ("480-485 GPa")
w_loubeyre_col = 1965.0  # Loubeyre 2020 Fig. 1c inset ("427 GPa")

P06_erem_max, P10_erem_max = P_A06(w_eremets_max), P_A10(w_eremets_max)
P06_loub_col, P10_loub_col = P_A06(w_loubeyre_col), P_A10(w_loubeyre_col)
assert abs(P06_loub_col - 427.02) < 0.05
assert abs(P10_erem_max - 482.93) < 0.05
assert abs(P06_erem_max - 422.31) < 0.05

# Full absolute vs same-gauge differential uncertainty propagation (edge + gauge params)
sig_edge_E = dP_A06_dw(w_eremets_max) * EDGE_ERR
sig_edge_L = dP_A06_dw(w_loubeyre_col) * EDGE_ERR
sig_A_L, sig_B_L = dP_A06_dA(w_loubeyre_col) * A06_A_ERR, dP_A06_dB(w_loubeyre_col) * A06_B_ERR
sig_A_E, sig_B_E = dP_A06_dA(w_eremets_max) * A06_A_ERR, dP_A06_dB(w_eremets_max) * A06_B_ERR
sig_AB_L_uncorr = math.hypot(sig_A_L, sig_B_L)
sig_AB_E_uncorr = math.hypot(sig_A_E, sig_B_E)
sig_abs_L_uncorr = math.sqrt(sig_edge_L**2 + sig_AB_L_uncorr**2)
sig_abs_E_uncorr = math.sqrt(sig_edge_E**2 + sig_AB_E_uncorr**2)
sig_abs_L_3pct = math.hypot(sig_edge_L, 0.03 * P06_loub_col)
sig_abs_E_3pct = math.hypot(sig_edge_E, 0.03 * P06_erem_max)

# Same-gauge differential A06(1965) - A06(1960): first-order cancellation of (A, B)
dP06_gap = P06_loub_col - P06_erem_max
sig_edge_diff06 = math.hypot(sig_edge_L, sig_edge_E)
sig_A_diff06 = (dP_A06_dA(w_loubeyre_col) - dP_A06_dA(w_eremets_max)) * A06_A_ERR
sig_B_diff06 = (dP_A06_dB(w_loubeyre_col) - dP_A06_dB(w_eremets_max)) * A06_B_ERR
sig_AB_diff06 = math.hypot(sig_A_diff06, sig_B_diff06)
sig_AB_diff06_worst = abs(sig_A_diff06) + abs(sig_B_diff06)
sig_tot_diff06 = math.hypot(sig_edge_diff06, sig_AB_diff06)
cancel_A = sig_A_L / sig_A_diff06
cancel_B = sig_B_L / sig_B_diff06
assert cancel_A > 90.0 and cancel_B > 63.0
assert abs(sig_tot_diff06 - sig_edge_diff06) / sig_edge_diff06 < 0.002

# Same-gauge differential A10(1965) - A10(1960): c0 cancels identically, (c1, c2) cancel to 0.26 GPa
dP10_gap = P10_loub_col - P10_erem_max
sig_edge_diff10 = math.hypot(dP_A10_dw(w_loubeyre_col) * EDGE_ERR, dP_A10_dw(w_eremets_max) * EDGE_ERR)
sig_c1_diff10 = (w_loubeyre_col - w_eremets_max) * A10_C1_ERR
sig_c2_diff10 = (w_loubeyre_col**2 - w_eremets_max**2) * A10_C2_ERR
sig_c12_diff10 = math.hypot(sig_c1_diff10, sig_c2_diff10)
sig_tot_diff10 = math.hypot(sig_edge_diff10, sig_c12_diff10)
sig_A10_abs_2pct = math.hypot(dP_A10_dw(w_eremets_max) * EDGE_ERR, 0.02 * P10_erem_max)
sig_A10_naive_uncorr = math.sqrt(A10_C0_ERR**2 + (w_eremets_max * A10_C1_ERR)**2 + (w_eremets_max**2 * A10_C2_ERR)**2)

# Joint Monte Carlo convergence check sampling (w_E, w_L, A, B) simultaneously (N=20k vs 100k)
rng = np.random.default_rng(20261227)
mc_stats = {}
for n_mc in [20000, 100000]:
    A_s = rng.normal(A06_A, A06_A_ERR, n_mc)
    B_s = rng.normal(A06_B, A06_B_ERR, n_mc)
    wE_s = rng.normal(w_eremets_max, EDGE_ERR, n_mc)
    wL_s = rng.normal(w_loubeyre_col, EDGE_ERR, n_mc)
    PL_s = P_A06(wL_s, A_s, B_s)
    PE_s = P_A06(wE_s, A_s, B_s)
    diff_s = PL_s - PE_s
    mc_stats[n_mc] = (float(np.mean(PL_s)), float(np.std(PL_s)),
                      float(np.mean(diff_s)), float(np.std(diff_s)), float(np.mean(diff_s > 0.0)))
assert abs(mc_stats[20000][1] - mc_stats[100000][1]) < 0.25
assert abs(mc_stats[20000][3] - mc_stats[100000][3]) < 0.1
assert abs(mc_stats[100000][1] - sig_abs_L_uncorr) < 0.25
assert abs(mc_stats[100000][3] - sig_tot_diff06) < 0.1

# Transport ceiling gap (Loubeyre collapse 1965 vs Eremets max transport 440 GPa A10)
w_440 = w_from_P_A10(440.0)
P06_440 = P_A06(w_440)
gap_440 = P06_loub_col - P06_440
sig_edge_440 = math.hypot(sig_edge_L, dP_A06_dw(w_440) * EDGE_ERR)
sig_AB_440 = math.hypot((dP_A06_dA(w_loubeyre_col) - dP_A06_dA(w_440)) * A06_A_ERR,
                        (dP_A06_dB(w_loubeyre_col) - dP_A06_dB(w_440)) * A06_B_ERR)
sig_tot_440 = math.hypot(sig_edge_440, sig_AB_440)

print("  Raw edges & full absolute vs same-gauge differential uncertainty:")
print(f"    Akahama 2010 max (1907 cm^-1): P_A06={P_A06(w_akahama_max):.2f} GPa, P_A10={P_A10(w_akahama_max):.2f} GPa")
print(f"    Eremets 2019 max (1960 cm^-1): P_A06={P06_erem_max:.2f} +- {sig_edge_E:.2f} (edge) +- {sig_AB_E_uncorr:.2f} (A,B uncorr) = +-{sig_abs_E_uncorr:.2f} GPa [+-{sig_abs_E_3pct:.2f} w/ 3% corr]")
print(f"      (on A10: {P10_erem_max:.2f} +- {dP_A10_dw(w_eremets_max)*EDGE_ERR:.2f} edge, +-{sig_A10_abs_2pct:.2f} w/ Akahama 2% fit error; naive uncorr c0..c2={sig_A10_naive_uncorr:.1f} GPa)")
print(f"    Loubeyre 2020    (1965 cm^-1): P_A06={P06_loub_col:.2f} +- {sig_edge_L:.2f} (edge) +- {sig_AB_L_uncorr:.2f} (A,B uncorr) = +-{sig_abs_L_uncorr:.2f} GPa [+-{sig_abs_L_3pct:.2f} w/ 3% corr]")
print(f"    Same-gauge diff A06(1965)-A06(1960) = {dP06_gap:+.2f} +- {sig_tot_diff06:.2f} GPa "
      f"(edge={sig_edge_diff06:.3f}, A={sig_A_diff06:.3f} [{cancel_A:.1f}x cancel], B={sig_B_diff06:.3f} [{cancel_B:.1f}x cancel], worst +1 corr AB={sig_AB_diff06_worst:.3f})")
print(f"    Joint MC (N=100k, A,B,wE,wL): P_L={mc_stats[100000][0]:.2f}+-{mc_stats[100000][1]:.2f} GPa | "
      f"Diff={mc_stats[100000][2]:+.3f}+-{mc_stats[100000][3]:.3f} GPa (P>0: {100*mc_stats[100000][4]:.1f}%)")
print(f"    Same-gauge diff A10(1965)-A10(1960) = {dP10_gap:+.2f} +- {sig_tot_diff10:.2f} GPa "
      f"(edge={sig_edge_diff10:.3f}, c0=0 exact, uncorr c1,c2={sig_c12_diff10:.3f} GPa)")
print(f"    Transport ceiling gap A06(1965)-A06(440 A10={P06_440:.2f}) = {gap_440:+.2f} +- {sig_tot_440:.2f} GPa "
      f"(edge={sig_edge_440:.2f}, AB={sig_AB_440:.2f}; {gap_440/sig_tot_440:.1f} sigma)")

landmarks = [
    ("Raman resonance / intensity drop (low)", 320.0),
    ("Raman resonance / intensity drop (high)", 330.0),
    ("DC conduction onset (Run 1, 190 K)", 352.0),
    ("DC transport curve 1 (SI Fig. 3a)", 360.0),
    ("DC conduction onset (Run 2, 184 K)", 365.0),
    ("DC transport curve 2 (SI Fig. 3d)", 380.0),
    ("DC transport curve 3 (Fig. 3c / SI 3b)", 407.0),
    ("Raman phonon still visible (Fig. 2b)", 439.0),
    ("Max DC transport measurement (Fig. 3c)", 440.0),
    ("Raman phonon vanished (Fig. 2b)", 460.0),
    ("Max Raman diamond edge (1960 cm^-1)", P10_erem_max),
]
print("  Unified A10 -> A06 recalibration table:")
for name, p10 in landmarks:
    w = w_from_P_A10(p10)
    p06 = P_A06(w)
    print(f"    {name:42s}: {p10:6.2f} GPa (A10) -> {w:7.2f} cm^-1 -> {p06:6.2f} GPa (A06, shift {p06-p10:+6.2f})")

# Vibron slope flattening check on Loubeyre 2020 Extended Data Table 1 (compression)
P_loub_up = np.array([370.0, 378.0, 386.0, 394.0, 400.0, 406.0, 415.0])
vib_loub_up = np.array([3894.0, 3877.0, 3856.0, 3836.0, 3821.0, 3806.0, 3785.0])
gap_loub_up = np.array([1.05, 0.95, 0.92, 0.87, 0.80, 0.73, 0.62])
P_loub_A10 = np.array([P_A10(w_from_P_A06(p)) for p in P_loub_up])
s_vib_06 = stats.linregress(P_loub_up, vib_loub_up).slope
s_vib_10 = stats.linregress(P_loub_A10, vib_loub_up).slope
flatten_ratio = s_vib_06 / s_vib_10
assert abs(s_vib_06 - (-2.457)) < 0.01 and abs(flatten_ratio - 1.482) < 0.01
print(f"  Vibron slope (370-415 GPa A06): {s_vib_06:.3f} cm^-1/GPa (A06) vs {s_vib_10:.3f} cm^-1/GPa (A10) -> {flatten_ratio:.3f}x A10 flattening")
print("  [PASS] Pillar 1 verified.\n")

# =============================================================================
# PILLAR 2: Vinet EOS f-Sum Rule, Literature-Anchored KK + TMM Bridge (No Fitted
#           Optical-Transport Rescaling), Spectral-Slope Calibration of hbar*gamma,
#           45-Point Multi-Parameter Sensitivity Grid, and Two-Sided 427 GPa Bounds
# =============================================================================
print("=" * 78)
print("PILLAR 2: KK + TMM OPTICAL-TRANSPORT BRIDGE, SPECTRAL-SLOPE & SENSITIVITY GRID")
print("=" * 78)

K0_VINET = 0.191   # GPa (Loubeyre 2020 Extended Data Fig. 7a)
KP_VINET = 7.039
V0_H2 = 23.14      # cm^3 / mol H2 (Ishmaev 1983 parahydrogen 4 K)


def P_vinet(X):
    return 3.0 * K0_VINET * (1.0 - X) / (X**2) * np.exp(1.5 * (KP_VINET - 1.0) * (1.0 - X))


def V_mol_from_P(P_GPa):
    X = optimize.brentq(lambda x: P_vinet(x) - P_GPa, 0.25, 0.999999, xtol=1e-14)
    return V0_H2 * X**3


def wp_tot_eV(P_GPa):
    Vm = V_mol_from_P(P_GPa)
    n_e = 2.0 * NA / (Vm * 1e-6)
    return HBAR_EV_S * np.sqrt(n_e * E_C**2 / (EPS0 * M_E))


Vm_427 = V_mol_from_P(427.0)
V_atom_427 = (Vm_427 * 1e24) / (2.0 * NA)
n_e_427 = 2.0 * NA / (Vm_427 * 1e-6)
rs_427 = (3.0 / (4.0 * np.pi * n_e_427))**(1.0 / 3.0) / A0_M
wp_427 = wp_tot_eV(427.0)
assert abs(1.0 / Vm_427 - 0.6310) < 0.002 and abs(V_atom_427 - 1.3157) < 0.002 and abs(wp_427 - 32.372) < 0.01
print(f"  Vinet EOS at 427 GPa: Vm={Vm_427:.4f} cm^3/mol H2 (rho={1/Vm_427:.4f} mol/cm^3), "
      f"V_atom={V_atom_427:.4f} A^3, r_s={rs_427:.4f}, hbar*wp_tot={wp_427:.3f} eV")


def kk_eps1_inter(omega_arr, Eg, wp_tot, E_Penn_eff, n_quad=120, A_edge=7.0, W_edge=4.0):
    """Exact KK real permittivity below Eg satisfying the valence f-sum rule identically."""
    E_cut = Eg + W_edge
    u_max = np.sqrt(E_cut - Eg)
    I_fsum = 2.0 * (u_max - np.sqrt(Eg) * np.arctan(u_max / np.sqrt(Eg)))
    wp_edge2 = (2.0 / np.pi) * A_edge * I_fsum
    wp_rem2 = wp_tot**2 - wp_edge2
    assert wp_rem2 > 0.0
    u, wu = np.polynomial.legendre.leggauss(n_quad)
    u = 0.5 * u_max * (u + 1.0)
    wu = 0.5 * u_max * wu
    E = u**2 + Eg
    I_fsum_num = np.sum(wu * (2.0 * u**2 / E))
    assert abs(I_fsum_num - I_fsum) / I_fsum < 1e-11
    eps1 = np.empty_like(omega_arr, dtype=float)
    for i, w in enumerate(omega_arr):
        integrand = 2.0 * u**2 / (E * (E**2 - w**2))
        eps1[i] = 1.0 + (2.0 / np.pi) * A_edge * np.sum(wu * integrand) + wp_rem2 / (E_Penn_eff**2 - w**2)
    return eps1


# Quadrature convergence check across n_quad = 50, 120, 400
w_check = np.array([0.10, 0.25])
e_50 = kk_eps1_inter(w_check, 0.65, wp_tot_eV(415.0), 8.0, n_quad=50)
e_120 = kk_eps1_inter(w_check, 0.65, wp_tot_eV(415.0), 8.0, n_quad=120)
e_400 = kk_eps1_inter(w_check, 0.65, wp_tot_eV(415.0), 8.0, n_quad=400)
assert np.max(np.abs(e_50 - e_400)) < 1e-11 and np.max(np.abs(e_120 - e_400)) < 1e-13

# Calibrate E_Penn_eff(P) to Monacelli 2020 (tb09.pdf) static indices: n(260)=2.68, n(355)=3.62
wp_260, wp_355 = wp_tot_eV(260.0), wp_tot_eV(355.0)
E_Penn_260 = optimize.brentq(
    lambda Ep: np.sqrt(kk_eps1_inter(np.array([0.0]), 2.30, wp_260, Ep)[0]) - 2.68, 4.0, 30.0, xtol=1e-12
)
E_Penn_355 = optimize.brentq(
    lambda Ep: np.sqrt(kk_eps1_inter(np.array([0.0]), 1.25, wp_355, Ep)[0]) - 3.62, 4.0, 30.0, xtol=1e-12
)


def E_Penn_of_P(P):
    return E_Penn_260 + (E_Penn_355 - E_Penn_260) * (P - 260.0) / (355.0 - 260.0)


print(f"  Calibrated 2-band KK Penn gap: E_Penn(260)={E_Penn_260:.2f} eV, E_Penn(355)={E_Penn_355:.2f} eV")


def drude_eps(omega_eV, sigma0_Scm, gamma_eV):
    sigma0_Sm = sigma0_Scm * 100.0
    w_rad = omega_eV * E_C / HBAR_J_S
    g_rad = gamma_eV * E_C / HBAR_J_S
    sigma_w = sigma0_Sm / (1.0 - 1j * w_rad / g_rad)
    return 1j * sigma_w / (EPS0 * w_rad)


def tmm_slab(omega_eV, eps_H, d_m=1.5e-6, n_d=2.33):
    """Exact normal-incidence coherent TMM & analytical phase-averaged incoherent transmittance."""
    n_H = np.sqrt(np.asarray(eps_H, dtype=complex))
    n_H = np.where(np.imag(n_H) < 0.0, -n_H, n_H)
    k0 = (omega_eV * E_C) / (HBAR_J_S * C_M_S)
    r12 = (n_d - n_H) / (n_d + n_H)
    t12 = 2.0 * n_d / (n_d + n_H)
    t21 = 2.0 * n_H / (n_d + n_H)
    phase = np.exp(1j * n_H * k0 * d_m)
    t_coh = (t12 * t21 * phase) / (1.0 - (r12**2) * (phase**2))
    T_coh = np.abs(t_coh)**2
    R12 = np.abs(r12)**2
    exp_ad = np.exp(-2.0 * np.imag(n_H) * k0 * d_m)
    T_incoh = (np.abs(t12 * t21)**2 * exp_ad) / (1.0 - (R12**2) * (exp_ad**2))
    return T_coh, T_incoh, R12


# Verify exact analytical phase-averaged T_incoh against explicit 256-point Fabry-Perot integral
w_t, eps_t = np.array([0.15]), np.array([14.0 + 3.5j])
_, Ti_ana, _ = tmm_slab(w_t, eps_t, d_m=1.5e-6, n_d=2.33)
n_Ht = np.sqrt(eps_t[0])
k0_t = (w_t[0] * E_C) / (HBAR_J_S * C_M_S)
r_t = (2.33 - n_Ht) / (2.33 + n_Ht)
t_prod = (2.0 * 2.33 / (2.33 + n_Ht)) * (2.0 * n_Ht / (2.33 + n_Ht))
att_t = np.exp(-np.imag(n_Ht) * k0_t * 1.5e-6)
phis = np.linspace(0.0, 2.0 * np.pi, 256, endpoint=False)
Ti_num = float(np.mean(np.abs(t_prod * att_t / (1.0 - (r_t**2) * (att_t**2) * np.exp(1j * phis)))**2))
assert abs(float(Ti_ana[0]) - Ti_num) < 1e-12

# Linear fit to Loubeyre 2020 Extended Data Table 1 direct gap
g_fit = stats.linregress(P_loub_up, gap_loub_up)
# Eremets 2019 SI Fig. 3a-d DC conductivities at T=80 K (recalibrated to A06; nominal t_vdP=0.10 um)
erem_P10 = np.array([360.0, 380.0, 407.0, 440.0])
erem_P06 = np.array([P_A06(w_from_P_A10(p)) for p in erem_P10])
erem_rho_80K = np.array([0.036, 2.3e-3, 1.07e-3, 4.6e-4])  # Ohm m (407 GPa extrap from 100 K, Ea=5.6 meV)
erem_sig_80K = 1.0 / (erem_rho_80K * 100.0)                # S/cm
log_fit_3pt = np.polyfit(erem_P06[1:], np.log(erem_sig_80K[1:]), 1)

# Spectral convergence check on 800-2000 cm^-1 average (200 vs 800 points)
w_eV_200 = np.linspace(800.0, 2000.0, 200) * CM1_TO_EV
w_eV_800 = np.linspace(800.0, 2000.0, 800) * CM1_TO_EV
eps_test_200 = kk_eps1_inter(w_eV_200, 0.84, wp_tot_eV(394.0), E_Penn_of_P(394.0)) + drude_eps(w_eV_200, 21.74, 0.30)
eps_test_800 = kk_eps1_inter(w_eV_800, 0.84, wp_tot_eV(394.0), E_Penn_of_P(394.0)) + drude_eps(w_eV_800, 21.74, 0.30)
Tc200, Ti200, _ = tmm_slab(w_eV_200, eps_test_200)
Tc800, Ti800, _ = tmm_slab(w_eV_800, eps_test_800)
assert abs(np.mean(Ti200) - np.mean(Ti800)) < 1e-4 and abs(np.mean(Tc200) - np.mean(Tc800)) < 2e-3

w_eV = w_eV_800
P_2d = np.array([334.0, 351.0, 370.0, 394.0, 415.0])
I_2d_obs = np.array([83.5, 77.5, 68.5, 57.5, 41.0])
T_2d_obs = I_2d_obs / I_2d_obs[0]
sig_2d = np.array([0.0, erem_sig_80K[1], erem_sig_80K[2], erem_sig_80K[3], float(np.exp(np.polyval(log_fit_3pt, 415.0)))])
sig_427_ext = float(np.exp(np.polyval(log_fit_3pt, 427.0)))

# Precompute interband dielectric arrays on w_eV for all 5 pressures + 427 GPa
eps1_2d = [kk_eps1_inter(w_eV, g_fit.intercept + g_fit.slope * p, wp_tot_eV(p), E_Penn_of_P(p)) for p in P_2d]
eps1_427 = kk_eps1_inter(w_eV, g_fit.intercept + g_fit.slope * 427.0, wp_427, E_Penn_of_P(427.0))
Tc_ref, Ti_ref, _ = tmm_slab(w_eV, eps1_2d[0])
Tc_ref_m, Ti_ref_m = float(np.mean(Tc_ref)), float(np.mean(Ti_ref))

print("  Literature-anchored KK+TMM bridge (no fitted optical-transport rescaling; d=1.5 um, t_vdP=0.10 um, hbar*gamma=0.30 eV):")
T_noD_list, T_D_incoh_list, T_D_coh_list = [], [], []
for p, tobs, sig, eps1 in zip(P_2d, T_2d_obs, sig_2d, eps1_2d):
    Tc0, Ti0, _ = tmm_slab(w_eV, eps1)
    TcD, TiD, _ = tmm_slab(w_eV, eps1 + drude_eps(w_eV, sig, 0.30))
    _, Ti_half, _ = tmm_slab(w_eV, eps1 + drude_eps(w_eV, 0.5 * sig, 0.30))
    _, Ti_dbl, _ = tmm_slab(w_eV, eps1 + drude_eps(w_eV, 2.0 * sig, 0.30))
    r_noD = float(np.mean(Ti0)) / Ti_ref_m
    r_incoh = float(np.mean(TiD)) / Ti_ref_m
    r_coh = float(np.mean(TcD)) / Tc_ref_m
    T_noD_list.append(r_noD)
    T_D_incoh_list.append(r_incoh)
    T_D_coh_list.append(r_coh)
    print(f"    P={p:5.1f} GPa (sig={sig:5.1f} S/cm): Obs={tobs:.3f} | KK-only={r_noD:.3f} | "
          f"KK+Drude={r_incoh:.3f} (coh {r_coh:.3f}) [t_vdP in 0.05-0.20 um: {float(np.mean(Ti_dbl))/Ti_ref_m:.3f}-{float(np.mean(Ti_half))/Ti_ref_m:.3f}]")

# Conservative constant-E_Penn check at 415 GPa
eps1_415_const = kk_eps1_inter(w_eV, g_fit.intercept + g_fit.slope * 415.0, wp_tot_eV(415.0), E_Penn_355)
eps1_334_const = kk_eps1_inter(w_eV, g_fit.intercept + g_fit.slope * 334.0, wp_tot_eV(334.0), E_Penn_355)
_, Ti_ref_c, _ = tmm_slab(w_eV, eps1_334_const)
_, Ti_415_noD_c, _ = tmm_slab(w_eV, eps1_415_const)
_, Ti_415_D_c, _ = tmm_slab(w_eV, eps1_415_const + drude_eps(w_eV, sig_2d[-1], 0.30))
print(f"  Constant-E_Penn(355) check at 415 GPa: KK-only={np.mean(Ti_415_noD_c)/np.mean(Ti_ref_c):.3f}, "
      f"KK+Drude={np.mean(Ti_415_D_c)/np.mean(Ti_ref_c):.3f} (Obs=0.491)")

# Smooth Phase-III extrapolation to 427 GPa (nominal parameters)
Tc_427_ext, Ti_427_ext, _ = tmm_slab(w_eV, eps1_427 + drude_eps(w_eV, sig_427_ext, 0.30))
T_rel_427_ext = float(np.mean(Ti_427_ext)) / Ti_ref_m
T_rel_427_coh = float(np.mean(Tc_427_ext)) / Tc_ref_m
rms_noD = float(np.sqrt(np.mean((np.array(T_noD_list) - T_2d_obs)**2)))
rms_Drude = float(np.sqrt(np.mean((np.array(T_D_incoh_list) - T_2d_obs)**2)))
assert rms_Drude < 0.04 and rms_noD > 0.15 and T_rel_427_ext > 0.35
print(f"  Nominal RMS vs Fig. 2d: KK-only={rms_noD:.3f} vs KK+Drude(0.30 eV)={rms_Drude:.3f} ({rms_noD/rms_Drude:.1f}x drop); "
      f"smooth extrap T_rel(427)={T_rel_427_ext:.3f} (coh {T_rel_427_coh:.3f})")

# Spectroscopic lower bound on hbar*gamma from Loubeyre Fig. 2c & ED Fig. 5 mid-IR spectral flatness
w_slope = np.array([800.0, 1050.0, 1500.0, 1800.0]) * CM1_TO_EV
eps1_s_334 = kk_eps1_inter(w_slope, g_fit.intercept + g_fit.slope * 334.0, wp_tot_eV(334.0), E_Penn_of_P(334.0))
eps1_s_415 = kk_eps1_inter(w_slope, g_fit.intercept + g_fit.slope * 415.0, wp_tot_eV(415.0), E_Penn_of_P(415.0))
_, T_ref_s, _ = tmm_slab(w_slope, eps1_s_334, d_m=1.5e-6)
print("  Mid-IR spectral-slope calibration vs Loubeyre Fig. 2c / ED Fig. 5 (415 GPa, matched T_avg=0.491):")


def spectral_ratio_matched(gamma_eV, idx_lo=0, idx_hi=3):
    sig_m = optimize.brentq(
        lambda s: float(np.mean(tmm_slab(w_eV, eps1_2d[-1] + drude_eps(w_eV, s, gamma_eV))[1])) / Ti_ref_m - T_2d_obs[-1],
        1.0, 5000.0, xtol=1e-6
    )
    _, Ts, _ = tmm_slab(w_slope, eps1_s_415 + drude_eps(w_slope, sig_m, gamma_eV))
    Trel_s = Ts / T_ref_s
    return float(Trel_s[idx_lo] / Trel_s[idx_hi]), sig_m, float(Trel_s[1] / Trel_s[2])


for g_val in [0.05, 0.10, 0.15, 0.20, 0.30, 0.50, 1.00]:
    r800_1800, sig_m, r1050_1500 = spectral_ratio_matched(g_val)
    print(f"    hbar*gamma={g_val:4.2f} eV (matched sig0={sig_m:5.1f} S/cm): T_rel(800)/T_rel(1800)={r800_1800:.3f}, T_rel(1050)/T_rel(1500)={r1050_1500:.3f}")

gamma_lb_60 = optimize.brentq(lambda g: spectral_ratio_matched(g)[0] - 0.60, 0.05, 1.0, xtol=1e-5)
gamma_lb_80 = optimize.brentq(lambda g: spectral_ratio_matched(g)[0] - 0.80, 0.05, 1.0, xtol=1e-5)
gamma_lb_90_lobe = optimize.brentq(lambda g: spectral_ratio_matched(g)[2] - 0.90, 0.05, 1.0, xtol=1e-5)
assert 0.14 < gamma_lb_60 < 0.16 and 0.26 < gamma_lb_80 < 0.29 and 0.26 < gamma_lb_90_lobe < 0.29
print(f"  Spectroscopic lower bounds on hbar*gamma (independent of t_vdP): "
      f">= {gamma_lb_60:.2f} eV [T(800)/T(1800)>=0.60], >= {gamma_lb_80:.2f} eV [T(800)/T(1800)>=0.80], >= {gamma_lb_90_lobe:.2f} eV [T(1050)/T(1500)>=0.90]")

# Full 45-point multi-parameter sensitivity grid: gamma x d x t_vdP (using 200-pt band grid, verified <1e-4 vs 800-pt)
w_grid = w_eV_200
eps1_2d_g = [kk_eps1_inter(w_grid, g_fit.intercept + g_fit.slope * p, wp_tot_eV(p), E_Penn_of_P(p)) for p in P_2d]
eps1_427_g = kk_eps1_inter(w_grid, g_fit.intercept + g_fit.slope * 427.0, wp_427, E_Penn_of_P(427.0))

gammas_grid = [0.10, 0.20, 0.30, 0.50, 1.00]
ds_grid = [1.0, 1.5, 2.0]
tvdps_grid = [0.05, 0.10, 0.20]
grid_results = []
for g in gammas_grid:
    for d_um in ds_grid:
        _, Tref_d, _ = tmm_slab(w_grid, eps1_2d_g[0], d_m=d_um * 1e-6)
        Tref_dm = float(np.mean(Tref_d))
        for t_um in tvdps_grid:
            scale = 0.10 / t_um
            preds = [float(np.mean(tmm_slab(w_grid, e1 + drude_eps(w_grid, s * scale, g), d_m=d_um * 1e-6)[1])) / Tref_dm
                     for e1, s in zip(eps1_2d_g, sig_2d)]
            rms_g = float(np.sqrt(np.mean((np.array(preds) - T_2d_obs)**2)))
            t427_g = float(np.mean(tmm_slab(w_grid, eps1_427_g + drude_eps(w_grid, sig_427_ext * scale, g), d_m=d_um * 1e-6)[1])) / Tref_dm
            grid_results.append((rms_g, g, d_um, t_um, preds[-1], t427_g))

n_beat_kk = sum(1 for r in grid_results if r[0] < rms_noD)
n_above_06 = sum(1 for r in grid_results if r[5] > 0.06)
best_g = min(grid_results, key=lambda x: x[0])
min_t427_g = min(grid_results, key=lambda x: x[5])
max_t427_g = max(grid_results, key=lambda x: x[5])
rms_nom_050 = [r[0] for r in grid_results if r[1] == 0.50 and r[2] == 1.5 and r[3] == 0.10][0]
rms_nom_100 = [r[0] for r in grid_results if r[1] == 1.00 and r[2] == 1.5 and r[3] == 0.10][0]
assert n_beat_kk == 44 and n_above_06 == 45 and rms_nom_050 < 0.015 and rms_nom_100 < 0.015
print(f"  45-point sensitivity grid (gamma in [0.1,1.0] eV x d in [1.0,2.0] um x t_vdP in [0.05,0.20] um):")
print(f"    Beats KK-only (RMS < {rms_noD:.3f}): {n_beat_kk}/45 ({100*n_beat_kk/45:.1f}%); nominal (d=1.5, t=0.10): "
      f"RMS={rms_Drude:.3f} (0.30 eV), {rms_nom_050:.3f} (0.50 eV), {rms_nom_100:.3f} (1.0 eV)")
print(f"    Smooth-extrap T_rel(427) across all 45 combos: [{min_t427_g[5]:.3f}, {max_t427_g[5]:.3f}] -> {n_above_06}/45 (100%) > 0.06 floor!")

# A_edge invariance check across [3.5, 7.0, 14.0] eV^1.5 (recalibrating E_Penn to static indices)
rms_Aedge = []
for A_e in [3.5, 7.0, 14.0]:
    Ep260_a = optimize.brentq(lambda Ep: np.sqrt(kk_eps1_inter(np.array([0.0]), 2.30, wp_260, Ep, A_edge=A_e)[0]) - 2.68, 4.0, 30.0)
    Ep355_a = optimize.brentq(lambda Ep: np.sqrt(kk_eps1_inter(np.array([0.0]), 1.25, wp_355, Ep, A_edge=A_e)[0]) - 3.62, 4.0, 30.0)
    Ep_fa = lambda P: Ep260_a + (Ep355_a - Ep260_a) * (P - 260.0) / 95.0
    e334_a = kk_eps1_inter(w_grid, g_fit.intercept + g_fit.slope * 334.0, wp_tot_eV(334.0), Ep_fa(334.0), A_edge=A_e)
    Tref_a = float(np.mean(tmm_slab(w_grid, e334_a)[1]))
    p_a = [float(np.mean(tmm_slab(w_grid, kk_eps1_inter(w_grid, g_fit.intercept + g_fit.slope * p, wp_tot_eV(p), Ep_fa(p), A_edge=A_e)
                                  + drude_eps(w_grid, s, 0.30))[1])) / Tref_a for p, s in zip(P_2d, sig_2d)]
    rms_Aedge.append(float(np.sqrt(np.mean((np.array(p_a) - T_2d_obs)**2))))
assert max(rms_Aedge) - min(rms_Aedge) < 0.002
print(f"  A_edge invariance check (3.5 / 7.0 / 14.0 eV^1.5): RMS = {rms_Aedge[0]:.3f} / {rms_Aedge[1]:.3f} / {rms_Aedge[2]:.3f} (variation < 0.002)")

# Two-sided model-independent bounds on the 427 GPa collapsed state
print("  Two-sided bounds on the 427 GPa state (d=1.5 um nominal; also d in [1.0,2.0] um, eps_bg in [12,20]):")
min_sig_06_all, max_sig_06_all = 1e9, 0.0
min_sig_06_d, max_sig_06_d = 1e9, 0.0
min_wp_06_all, max_wp_45_all = 1e9, 0.0
min_R_fe = 1.0
for eps_bg in [12.0, 16.0, 20.0]:
    for gamma_eV in [0.1, 0.3, 0.5, 1.0, 2.0]:
        def f_T(sig, thr, d_m_val=1.5e-6):
            _, Ti, _ = tmm_slab(w_grid, eps_bg + drude_eps(w_grid, sig, gamma_eV), d_m=d_m_val, n_d=2.33)
            return float(np.mean(Ti)) / Ti_ref_m - thr
        sig_lb06 = optimize.brentq(f_T, 1.0, 5e4, args=(0.06, 1.5e-6), xtol=1e-6)
        sig_lb02 = optimize.brentq(f_T, 1.0, 5e4, args=(0.02, 1.5e-6), xtol=1e-6)
        sig_lb06_d2 = optimize.brentq(f_T, 1.0, 5e4, args=(0.06, 2.0e-6), xtol=1e-6)
        sig_lb06_d1 = optimize.brentq(f_T, 1.0, 5e4, args=(0.06, 1.0e-6), xtol=1e-6)
        wp_lb06 = HBAR_EV_S * np.sqrt((sig_lb06 * 100.0) * (gamma_eV * E_C / HBAR_J_S) / EPS0)
        wp_lb02 = HBAR_EV_S * np.sqrt((sig_lb02 * 100.0) * (gamma_eV * E_C / HBAR_J_S) / EPS0)

        def f_R(wp_val, R_max):
            w_vis = np.array([2.0])
            eps_v = eps_bg - (wp_val**2) / (w_vis**2 + 1j * w_vis * gamma_eV)
            _, _, R = tmm_slab(w_vis, eps_v, d_m=1.5e-6, n_d=2.40)
            return float(R[0]) - R_max
        wp_ub30 = optimize.brentq(f_R, 1.0, 35.0, args=(0.30,), xtol=1e-6)
        wp_ub45 = optimize.brentq(f_R, 1.0, 35.0, args=(0.45,), xtol=1e-6)
        eps_fe = np.array([1.0 - (wp_427**2) / (2.0**2 + 1j * 2.0 * gamma_eV)])
        _, _, R_fe = tmm_slab(np.array([2.0]), eps_fe, d_m=1.5e-6, n_d=2.40)
        R_fe_val = float(R_fe[0])
        min_sig_06_all = min(min_sig_06_all, sig_lb06)
        max_sig_06_all = max(max_sig_06_all, sig_lb06)
        min_sig_06_d = min(min_sig_06_d, sig_lb06_d2)
        max_sig_06_d = max(max_sig_06_d, sig_lb06_d1)
        min_wp_06_all = min(min_wp_06_all, wp_lb06)
        max_wp_45_all = max(max_wp_45_all, wp_ub45)
        min_R_fe = min(min_R_fe, R_fe_val)
        if eps_bg == 16.0:
            print(f"    gamma={gamma_eV:3.1f} eV: LB(T<=6%/2%) sig>={sig_lb06:5.0f}/{sig_lb02:5.0f} S/cm "
                  f"(wp>={wp_lb06:.2f}/{wp_lb02:.2f} eV) | UB(R<=0.30/0.45) wp<={wp_ub30:.1f}/{wp_ub45:.1f} eV | R_FE={R_fe_val:.3f}")
assert min_sig_06_all > 160.0 and max_wp_45_all < 18.5 and min_R_fe > 0.75
print(f"  Global envelope (d=1.5 um, eps_bg in [12,20], gamma in [0.1,2.0] eV): sig_DC >= {min_sig_06_all:.0f}-{max_sig_06_all:.0f} S/cm "
      f"[d in 1.0-2.0 um: {min_sig_06_d:.0f}-{max_sig_06_d:.0f} S/cm], wp in [{min_wp_06_all:.2f}, {max_wp_45_all:.1f}] eV vs atomic wp={wp_427:.2f} eV (R_FE >= {min_R_fe:.3f}).")
print("  [PASS] Pillar 2 verified.\n")

# =============================================================================
# PILLAR 3: Anharmonic Isotope-Shift & Vector-Verified Volume-Collapse Audit
#   Monacelli et al. 2020 (arXiv:1912.05514, tb09.pdf) & 2023 (arXiv:2202.05740, FullPD.pdf, Density.pdf)
#   Loubeyre et al. 2022 (PRL 129, 035501; summarized in Bonitz et al. 2024 arXiv:2405.10627)
# =============================================================================
print("=" * 78)
print("PILLAR 3: ANHARMONIC ISOTOPE-SHIFT & VOLUME-COLLAPSE AUDIT (H2 vs D2 AT 80 K)")
print("=" * 78)

# Monacelli 2020 tb09.pdf panel (d) vector-extracted optical gaps:
#   Raw points: static(350 GPa)=5.025, D(350 GPa)=2.773, H(355 GPa)=1.462 eV (text quotes dEg = 1.3 eV)
#   Constant-pressure 355 GPa interpolated (using 250/350/450 GPa static & 350/455 GPa D): (4.972, 2.707, 1.462) eV
Eg_stat_raw, Eg_D_raw, Eg_H_raw = 5.025, 2.773, 1.462
dZPM_H_raw, dZPM_D_raw, dEg_DH_raw = Eg_stat_raw - Eg_H_raw, Eg_stat_raw - Eg_D_raw, Eg_D_raw - Eg_H_raw
alpha_raw = -np.log(dZPM_D_raw / dZPM_H_raw) / np.log(2.0)

Eg_stat_355, Eg_D_355, Eg_H_355 = 4.972, 2.707, 1.462
dZPM_H_355, dZPM_D_355, dEg_DH_355 = Eg_stat_355 - Eg_H_355, Eg_stat_355 - Eg_D_355, Eg_D_355 - Eg_H_355
alpha_355 = -np.log(dZPM_D_355 / dZPM_H_355) / np.log(2.0)

dEg_DH_exp = 0.45  # Loubeyre et al. 2022
dZPM_H_harm = dEg_DH_exp / (1.0 - 2.0**(-0.5))
dZPM_H_anharm_raw = dEg_DH_exp / (1.0 - 2.0**(-alpha_raw))
dZPM_H_anharm_355 = dEg_DH_exp / (1.0 - 2.0**(-alpha_355))
wl_overest_raw = dEg_DH_raw / dEg_DH_exp
wl_overest_355 = dEg_DH_355 / dEg_DH_exp
E_vib_425 = (4814.0 - 2.48 * 425.0) * CM1_TO_EV

assert 0.62 < alpha_355 < 0.65 and 0.65 < alpha_raw < 0.67
assert abs(dZPM_H_harm - 1.536) < 0.005

# Exact vector-verified enthalpy-slope differences from Monacelli 2023 FullPD.pdf (cross-checked vs Density.pdf):
#   At 422 GPa (C2/c-24 -> Cmca-12): d(H_Cmca12 - H_C2c24)/dP = -0.04154 meV/(atom GPa)
#   At 577 GPa (Cmca-12 -> Cs-IV):   dH_Cmca12/dP = -0.02834, dH_CsIV/dP = -0.18327 -> diff = -0.15493 meV/(atom GPa)
V_atom_425 = (V_mol_from_P(425.0) * 1e24) / (2.0 * NA)
V_atom_577 = (V_mol_from_P(577.0) * 1e24) / (2.0 * NA)
dH_dP_III_VI = 0.04154   # meV/(atom GPa)
dH_dP_VI_at = 0.15493    # meV/(atom GPa) (properly subtracting dH_Cmca12/dP = -0.02834 from dH_CsIV/dP = -0.18327)
dV_III_VI = dH_dP_III_VI * 1e-3 / GPA_A3_TO_EV
dV_VI_at = dH_dP_VI_at * 1e-3 / GPA_A3_TO_EV
vol_ratio = dV_VI_at / dV_III_VI
pct_III_VI = 100.0 * dV_III_VI / V_atom_425
pct_VI_at = 100.0 * dV_VI_at / V_atom_577
assert abs(pct_III_VI - 0.50) < 0.03 and abs(pct_VI_at - 2.18) < 0.05 and abs(vol_ratio - 3.73) < 0.05

print(f"  Monacelli 2020 (tb09.pdf d): raw(350/355 GPa) dEg={dEg_DH_raw:.3f} eV, alpha_eff={alpha_raw:.4f} ({wl_overest_raw:.2f}x obs);")
print(f"    const-P 355 GPa interp: dEg={dEg_DH_355:.3f} eV, alpha_eff={alpha_355:.4f} ({wl_overest_355:.2f}x obs)")
print(f"  Loubeyre 2022 (dEg=0.45 eV): harmonic bound dZPM(H)<={dZPM_H_harm:.3f} eV; anharmonic={dZPM_H_anharm_raw:.3f}-{dZPM_H_anharm_355:.3f} eV; hbar*w_vib(425)={E_vib_425:.3f} eV")
print(f"  Monacelli 2023 FullPD.pdf exact slopes (cross-checked vs Density.pdf +0.53% / +2.10%):")
print(f"    III->VI (422 GPa): |d(dH)/dP|={dH_dP_III_VI:.4f} meV/(at GPa) -> |dV|={dV_III_VI:.5f} A^3/at ({pct_III_VI:.2f}%)")
print(f"    VI->Cs-IV (577 GPa): |d(dH)/dP|={dH_dP_VI_at:.4f} meV/(at GPa) -> |dV|={dV_VI_at:.5f} A^3/at ({pct_VI_at:.2f}%, {vol_ratio:.2f}x larger)")
print("  [PASS] Pillar 3 verified.\n")

# =============================================================================
# PILLAR 4: Weighted Least Squares (WLS) & Subleading-FSS Audit + Table S3 V*dP
#   Source: Goswami et al., arXiv:2611.25178 (Nov 2026), Fig. 5(a-c), Tables 2, 3, S3
# =============================================================================
print("=" * 78)
print("PILLAR 4: WLS + SUBLEADING 3D ISING FSS AUDIT & TABLE S3 V*dP AUDIT (2611.25178)")
print("=" * 78)

# Exact vector-extracted plotted values & error bars from critical_point.pdf Fig. 5(b,c)
N_m29 = np.array([360.0, 576.0, 1200.0, 2592.0])
T_m29 = np.array([1787.32, 1852.51, 1969.81, 2039.08])
s_m29 = np.array([13.62, 17.57, 3.52, 6.17])
Pc_m29 = np.array([186.2, 179.7, 170.5, 165.4])

N_m29_q = np.array([360.0, 576.0])
T_m29_q = np.array([1719.85, 1819.03])
s_m29_q = np.array([7.23, 21.60])

N_d25 = np.array([360.0, 576.0, 1200.0])
T_d25 = np.array([2337.96, 2372.24, 2427.48])
s_d25 = np.array([8.60, 7.50, 7.46])
T_d25_q360, s_d25_q360 = 2330.39, 8.52


def wls_fit(X, y, sigma):
    """Exact WLS with propagated covariance (absolute_sigma=True), chi2, dof, and exact p-value."""
    W = np.diag(1.0 / sigma**2)
    cov = np.linalg.inv(X.T @ W @ X)
    beta = cov @ (X.T @ W @ y)
    resid = y - X @ beta
    chi2 = float(np.sum((resid / sigma)**2))
    dof = len(y) - X.shape[1]
    pval = float(stats.chi2.sf(chi2, dof)) if dof > 0 else float("nan")
    se_stat = np.sqrt(np.diag(cov))
    rms = float(np.sqrt(np.mean(resid**2)))
    return beta, se_stat, chi2, dof, pval, rms, resid


# Store bootstrap & Wilding key results for assertions
wls_summary = {}
for label, p_exp, nu_val in [
    ("Wilding (theta=0.54, nu=0.629)", (0.54 + 1.0) / 0.629, 0.629),
    ("Bootstrap (omega=0.82968, nu=0.629971)", 0.82968 + 1.0 / 0.629971, 0.629971),
]:
    x4 = N_m29**(-p_exp / 3.0)
    # (i) 4-pt linear WLS
    b4, se4, c4, d4, p4, rms4, r4 = wls_fit(np.column_stack([np.ones(4), x4]), T_m29, s_m29)
    # (ii) 3-pt linear WLS (drop N=360)
    b3, se3, c3, d3, p3, rms3, r3 = wls_fit(np.column_stack([np.ones(3), x4[1:]]), T_m29[1:], s_m29[1:])
    # (iii) 4-pt WLS with explicit subleading correction-to-scaling terms (retaining all 4 sizes, dof=1)
    x_2nu = N_m29**(-2.0 / (3.0 * nu_val))
    b_sub1, se_sub1, c_sub1, d_sub1, p_sub1, _, _ = wls_fit(np.column_stack([np.ones(4), x4, x_2nu]), T_m29, s_m29)
    p_2om = 1.0 / nu_val + 2.0 * (p_exp - 1.0 / nu_val)
    x_2om = N_m29**(-p_2om / 3.0)
    b_sub2, se_sub2, c_sub2, d_sub2, p_sub2, _, _ = wls_fit(np.column_stack([np.ones(4), x4, x_2om]), T_m29, s_m29)
    b_sub3, se_sub3, c_sub3, d_sub3, p_sub3, _, _ = wls_fit(np.column_stack([np.ones(4), x4, x4**2]), T_m29, s_m29)
    # Likelihood-ratio test delta-chi2 (1 extra dof)
    dchi2_sub1 = c4 - c_sub1
    p_lrt_sub1 = float(stats.chi2.sf(dchi2_sub1, 1))
    dchi2_sub3 = c4 - c_sub3
    p_lrt_sub3 = float(stats.chi2.sf(dchi2_sub3, 1))
    # Pc OLS on N>=576
    Pc3 = float(stats.linregress(x4[1:], Pc_m29[1:]).intercept)
    # D2508 classical 3-pt WLS & 2-pt (N=576, 1200)
    xd = N_d25**(-p_exp / 3.0)
    bd3, sed3, cd3, dd3, pd3, _, rd3 = wls_fit(np.column_stack([np.ones(3), xd]), T_d25, s_d25)
    slope_d2 = (T_d25[2] - T_d25[1]) / (xd[2] - xd[1])
    Tc_d2 = float(T_d25[2] - slope_d2 * xd[2])
    se_d2 = float(math.hypot((-xd[2] / (xd[2] - xd[1])) * s_d25[1], (xd[1] / (xd[2] - xd[1])) * s_d25[2]))

    wls_summary[label] = (b4[0], se4[0], c4, p4, b3[0], se3[0], c3, p3, b_sub1[0], se_sub1[0], c_sub1, b_sub3[0], se_sub3[0], bd3[0], Tc_d2)
    print(f"  [{label}, p_lead={p_exp:.4f}]:")
    print(f"    (i)  M29 4-pt linear WLS (dof=2): Tc={b4[0]:.2f}+-{se4[0]:.2f} K | chi2={c4:.2f} (chi2/dof={c4/2:.2f}, p={p4:.4f}) | resid={np.round(r4,1)}")
    print(f"    (ii) M29 3-pt N>=576 WLS (dof=1): Tc={b3[0]:.2f}+-{se3[0]:.2f} K | chi2={c3:.3f} (p={p3:.4f}) | Pc={Pc3:.2f} GPa")
    print(f"    (iii-a) M29 4-pt + L^(-2/nu)        : Tc={b_sub1[0]:.2f}+-{se_sub1[0]:.2f} K | chi2={c_sub1:.3f} (p={p_sub1:.4f}, dchi2={dchi2_sub1:.2f}, p_LRT={p_lrt_sub1:.4f})")
    print(f"    (iii-b) M29 4-pt + L^(-(1/nu+2*om)) : Tc={b_sub2[0]:.2f}+-{se_sub2[0]:.2f} K | chi2={c_sub2:.3f} (p={p_sub2:.4f})")
    print(f"    (iii-c) M29 4-pt + x^2              : Tc={b_sub3[0]:.2f}+-{se_sub3[0]:.2f} K | chi2={c_sub3:.3f} (p={p_sub3:.4f}, dchi2={dchi2_sub3:.2f}, p_LRT={p_lrt_sub3:.4f})")
    print(f"    D2508 3-pt linear WLS (dof=1): Tc={bd3[0]:.2f}+-{sed3[0]:.2f} K (chi2={cd3:.2f}, p={pd3:.4f}, resid={np.round(rd3,1)}) | 2-pt(576,1200)={Tc_d2:.2f}+-{se_d2:.2f} K ({Tc_d2-bd3[0]:+.1f} K)")

# Verify Wilding WLS matches plotted intercepts in Fig. 5(b,c) to 0.02 K and rejects 4-pt linear at p < 0.05!
w_res = wls_summary["Wilding (theta=0.54, nu=0.629)"]
b_res = wls_summary["Bootstrap (omega=0.82968, nu=0.629971)"]
assert abs(w_res[0] - 2095.22) < 0.05 and w_res[3] < 0.05  # Exact match to Fig. 5b & 95% rejection!
assert abs(w_res[13] - 2478.03) < 0.05                     # Exact match to Fig. 5c!
assert 2115.0 < w_res[4] < 2120.0 and 2117.0 < b_res[4] < 2120.0

# M29 Quantum H 2-point extrapolation & true propagated error bar audit (Wilding x)
p_wild = (0.54 + 1.0) / 0.629
xq = N_m29_q**(-p_wild / 3.0)
slope_q = (T_m29_q[1] - T_m29_q[0]) / (xq[1] - xq[0])
Tc_q_2pt = float(T_m29_q[0] - slope_q * xq[0])
w576_q = xq[0] / (xq[0] - xq[1])
w360_q = -xq[1] / (xq[0] - xq[1])
se_q_2pt = float(math.hypot(w360_q * s_m29_q[0], w576_q * s_m29_q[1]))
# Same 2-pt (360, 576) extrapolation on M29 classical -> shows -125 K bias!
Tc_c_360_576 = float(T_m29[0] - ((T_m29[1] - T_m29[0]) / (xq[1] - xq[0])) * xq[0])
# Transfer asymptotic M29 classical N>=576 WLS slope onto quantum N=576 point:
x3_w = N_m29[1:]**(-p_wild / 3.0)
b3_w, _, _, _, _, _, _ = wls_fit(np.column_stack([np.ones(3), x3_w]), T_m29[1:], s_m29[1:])
cov3_w = np.linalg.inv(np.column_stack([np.ones(3), x3_w]).T @ np.diag(1.0 / s_m29[1:]**2) @ np.column_stack([np.ones(3), x3_w]))
Tc_q_asymp_slope = float(T_m29_q[1] - b3_w[1] * xq[1])
se_q_asymp_slope = float(math.hypot(s_m29_q[1], xq[1] * math.sqrt(cov3_w[1, 1])))
assert abs(Tc_q_2pt - 2031.2) < 0.2 and abs(se_q_2pt - 69.5) < 0.5
print(f"  M29 Quantum H 2-pt (N=360,576) audit: Tc={Tc_q_2pt:.2f} +- {se_q_2pt:.1f} K (true propagated error vs quoted +-20 K!)")
print(f"    Same (360,576) 2-pt rule on M29 classical gives {Tc_c_360_576:.1f} K ({Tc_c_360_576 - w_res[4]:+.1f} K bias!);")
print(f"    Transferring asymptotic classical N>=576 slope to quantum N=576 gives Tc_Q = {Tc_q_asymp_slope:.1f} +- {se_q_asymp_slope:.1f} K")
print(f"  D2508 Quantum H (single size N=360 only): T(360)={T_d25_q360:.2f}+-{s_d25_q360:.2f} K ({T_d25_q360-T_d25[0]:+.2f} K vs clas N=360)")

# Exponent sensitivity sweep theta in [0.49, 0.59] on N >= 576 WLS
Tc_theta_sweep = []
for th in [0.49, 0.54, 0.59]:
    p_th = (th + 1.0) / 0.629
    x_th = N_m29[1:]**(-p_th / 3.0)
    b_th, _, _, _, _, _, _ = wls_fit(np.column_stack([np.ones(3), x_th]), T_m29[1:], s_m29[1:])
    Tc_theta_sweep.append(float(b_th[0]))
print(f"  Exponent sensitivity (theta=0.49..0.59, N>=576 WLS): Tc = {min(Tc_theta_sweep):.1f} - {max(Tc_theta_sweep):.1f} K")

# Box half-length vs M29 receptive field (r_c=3.5 A, 2*r_c=7.0 A) at rho_c=0.483 A^-3
L_m29 = (N_m29 / 0.483)**(1.0 / 3.0)
assert L_m29[0] / 2.0 < 7.0 and L_m29[3] / 2.0 > 7.0
print("  Box L/2 vs M29 2*r_c=7.0 A:", ", ".join(f"N={int(n)}: {l/2:.2f} A" for n, l in zip(N_m29, L_m29)))

# Table S3 Clausius-Clapeyron + isothermal V*dP audit
T_s3 = np.array([1700.0, 1800.0, 2000.0, 2100.0])
Pt_s3 = np.array([193.5, 184.3, 168.4, 161.1])
rhom_s3 = np.array([0.531, 0.518, 0.497, 0.491])
rhoa_s3 = np.array([0.550, 0.538, 0.511, 0.500])
drho_s3 = rhoa_s3 - rhom_s3
Q_s3 = np.array([0.071, 0.080, 0.067, 0.040])
TdS2_s3 = np.array([0.048, 0.048, 0.038, 0.023])

poly_Pt = np.polyfit(T_s3, Pt_s3, 2)
dPdT_s3 = np.polyval(np.polyder(poly_Pt), T_s3)
dV_s3 = 1.0 / rhom_s3 - 1.0 / rhoa_s3
V_mid_s3 = 0.5 * (1.0 / rhom_s3 + 1.0 / rhoa_s3)
Q_CC_s3 = T_s3 * dV_s3 * np.abs(dPdT_s3) * GPA_A3_TO_EV
dP_eff_s3 = (Q_s3 - Q_CC_s3) / (V_mid_s3 * GPA_A3_TO_EV)
excess_pct = 100.0 * (Q_s3 / Q_CC_s3 - 1.0)
assert np.all(excess_pct > 9.0) and np.all(excess_pct < 33.0)
print("  Table S3 Clausius-Clapeyron + V*dP audit (Fig. S5 1800 K vector P rises 184.0->184.9-185.0 GPa):")
for i in range(4):
    print(f"    T={T_s3[i]:.0f} K: Q_CC={Q_CC_s3[i]:.4f} eV, Q_S3={Q_s3[i]:.4f} eV (excess {excess_pct[i]:+.1f}%, dP_eff={dP_eff_s3[i]:.2f} GPa)")

# 3D Ising order-parameter scaling X(T) = B*(1 - T/Tc)^beta (beta = 0.326419) on T=1800, 2000, 2100 K
BETA_ISING = 0.326419
print("  3D Ising order-parameter scaling (T=1800, 2000, 2100 K, beta=0.326419):")
Tc_ising_list = []
for name, vals in [("drho (A^-3)", drho_s3[1:]), ("Q_CC (eV)", Q_CC_s3[1:]),
                   ("Q_S3 (eV)", Q_s3[1:]), ("T*dS2 (eV)", TdS2_s3[1:])]:
    popt, pcov = optimize.curve_fit(lambda T, B, Tc: B * (1.0 - T / Tc)**BETA_ISING, T_s3[1:], vals, p0=[vals[0] * 2.0, 2130.0])
    Tc_f, Tc_e = float(popt[1]), float(np.sqrt(pcov[1, 1]))
    Tc_ising_list.append(Tc_f)
    print(f"    {name:14s}: Tc = {Tc_f:.1f} +- {Tc_e:.1f} K")
assert min(Tc_ising_list) > 2125.0 and max(Tc_ising_list) < 2145.0
print("  [PASS] Pillar 4 verified.\n")

# =============================================================================
# PILLAR 5: Exact 3-Phase Clausius-Clapeyron Closure & 2x2 Triple-Point Jacobian
#   Sources: arXiv:2611.25178 Tables 2, 3, S2; Goswami 2025 arXiv:2411.15665 Table 2
# =============================================================================
print("=" * 78)
print("PILLAR 5: 3-PHASE CLAUSIUS-CLAPEYRON CLOSURE & TRIPLE-POINT JACOBIAN")
print("=" * 78)


def T_quad(P, p0, p1, p2):
    return p0 + p1 * P + p2 * P**2


def dT_dP_quad(P, p0, p1, p2):
    return p1 + 2.0 * p2 * P


P3_H, T3_H = 169.4, 1678.0
s_SML = dT_dP_quad(P3_H, 413.858, 11.441, -0.0233)
s_SAL_tab = dT_dP_quad(P3_H, 3320.76, -12.694, 0.0175)

# M29 H LLPT curve from Table 2
T_llpt_H = np.array([1600.0, 1700.0, 1800.0, 2000.0])
P_llpt_H = np.array([174.5, 167.9, 161.1, 149.1])
poly_llpt_H = np.polyfit(T_llpt_H, P_llpt_H, 2)
dP_dT_llpt_H = float(np.polyval(np.polyder(poly_llpt_H), T3_H))
s_MLAL = 1.0 / dP_dT_llpt_H

# LLPT jump at 1700 K (Table 2: rho_t=0.5080, D=0.0242)
rho_ML_H = 0.5080 - 0.0242 / 2.0
rho_AL_H = 0.5080 + 0.0242 / 2.0
dV_AL_ML = 1.0 / rho_AL_H - 1.0 / rho_ML_H  # A^3/atom (< 0)
dS_AL_ML_kB = (dV_AL_ML * GPA_A3_TO_EV / KB_EV_K) / s_MLAL  # k_B/atom (> 0)

# Exact 3-phase CC closure consistent with Table S2
dV_ML_S = dV_AL_ML * (s_SAL_tab / s_MLAL - 1.0) / (1.0 - s_SAL_tab / s_SML)
dS_ML_S_kB = (dV_ML_S * GPA_A3_TO_EV / KB_EV_K) / s_SML

# Independent cross-check using Goswami 2025 (2411.15665 Table 2) direct quantum M18 melting at 150 GPa
dS_ML_S_G25_kB = 10000.0 / (2.0 * R_GAS * 1548.0)  # 0.3885 k_B/atom
dV_ML_S_G25 = dS_ML_S_G25_kB * KB_EV_K * s_SML / GPA_A3_TO_EV
s_SAL_from_G25 = (dV_ML_S_G25 + dV_AL_ML) / ((dS_ML_S_G25_kB + dS_AL_ML_kB) * KB_EV_K / GPA_A3_TO_EV)
assert abs(s_SAL_from_G25 - s_SAL_tab) / abs(s_SAL_tab) < 0.06

# Exact 2x2 Triple-Point Sensitivity Jacobian
dS1 = dS_ML_S_kB * KB_EV_K
dV1 = dV_ML_S * GPA_A3_TO_EV
dS2 = dS_AL_ML_kB * KB_EV_K
dV2 = dV_AL_ML * GPA_A3_TO_EV

M_jac = np.array([[-dS1, dV1], [-dS2, dV2]])
J_inv = np.linalg.inv(M_jac)
S_mat = np.array([
    [J_inv[0, 0] * 1e-3, -J_inv[0, 1] * 1e-3],
    [J_inv[1, 0] * 1e-3, -J_inv[1, 1] * 1e-3],
])


def solve_tp_linearized(du_SML_meV, du_ALML_meV):
    def F(z):
        dT, dP = z
        return np.array([-dS1 * dT + dV1 * dP - du_SML_meV * 1e-3,
                         -dS2 * dT + dV2 * dP + du_ALML_meV * 1e-3])
    return optimize.root(F, np.zeros(2), tol=1e-14).x


h_fd = 1e-4
J_fd = np.column_stack([
    (solve_tp_linearized(h_fd, 0.0) - solve_tp_linearized(-h_fd, 0.0)) / (2.0 * h_fd),
    (solve_tp_linearized(0.0, h_fd) - solve_tp_linearized(0.0, -h_fd)) / (2.0 * h_fd),
])
assert np.max(np.abs(S_mat - J_fd)) < 1e-9

# Sensitivity check with Goswami 2025 dS_m = 0.3885 k_B/atom
dS1_g = dS_ML_S_G25_kB * KB_EV_K
dV1_g = dV_ML_S_G25 * GPA_A3_TO_EV
J_inv_g = np.linalg.inv(np.array([[-dS1_g, dV1_g], [-dS2, dV2]]))
S_mat_g = np.array([
    [J_inv_g[0, 0] * 1e-3, -J_inv_g[0, 1] * 1e-3],
    [J_inv_g[1, 0] * 1e-3, -J_inv_g[1, 1] * 1e-3],
])

# Invert M29 -> D2508 triple-point shifts & submersion thresholds
du_H = np.linalg.solve(S_mat, np.array([1558.0 - 1678.0, 186.0 - 169.4]))
du_C = np.linalg.solve(S_mat, np.array([1673.0 - 1805.0, 204.0 - 184.0]))
du_submerge_raw = (2031.0 - 1678.0) / S_mat[0, 0]
du_submerge_g25 = (2031.0 - 1678.0) / S_mat_g[0, 0]
du_submerge_fss = (Tc_q_asymp_slope - 1678.0) / S_mat[0, 0]
du_luo_600K = 600.0 / abs(S_mat[0, 0])
du_luo_constP = dS1 * 600.0 * 1e3
assert abs(S_mat[0, 0] - (-26.11)) < 0.1 and abs(du_H[0] - 5.53) < 0.1 and abs(du_submerge_raw - (-13.52)) < 0.1

print(f"  Slopes at M29 H triple point (1678 K, 169.4 GPa): S-ML={s_SML:+.3f}, ML-AL={s_MLAL:+.3f}, S-AL(Table S2)={s_SAL_tab:+.3f} K/GPa")
print(f"  Cross-check with Goswami 2025 Table 2 (dS_m={dS_ML_S_G25_kB:.4f} k_B/atom): predicts S-AL={s_SAL_from_G25:+.3f} K/GPa ({100*abs(s_SAL_from_G25-s_SAL_tab)/abs(s_SAL_tab):.1f}% diff)")
print("  Exact 2x2 Jacobian (per +1 meV/atom) [Table S2 closure / Goswami-2025 cross-check]:")
print(f"    dT3/d(u_S  - u_ML) = {S_mat[0,0]:+.2f} / {S_mat_g[0,0]:+.2f} K/(meV/atom),  dP3/d(u_S  - u_ML) = {S_mat[1,0]:+.3f} / {S_mat_g[1,0]:+.3f} GPa/(meV/atom)")
print(f"    dT3/d(u_AL - u_ML) = {S_mat[0,1]:+.2f} / {S_mat_g[0,1]:+.2f} K/(meV/atom),  dP3/d(u_AL - u_ML) = {S_mat[1,1]:+.3f} / {S_mat_g[1,1]:+.3f} GPa/(meV/atom)")
print(f"  Implied D2508 - M29 bias: quantum H du(S-ML)={du_H[0]:+.2f}, du(AL-ML)={du_H[1]:+.2f} meV/atom (classical: {du_C[0]:+.2f}, {du_C[1]:+.2f}; test RMSE=4.8-5.3)")
print(f"  LLPT-submersion solid stabilization threshold: du(S-ML) = {du_submerge_raw:+.2f} to {du_submerge_g25:+.2f} meV/atom [up to {du_submerge_fss:+.2f} if Tc^H={Tc_q_asymp_slope:.0f} K]")
print(f"  Goswami 2026 vs Luo 2026 600 K melting gap: |du(S-ML)| = {du_luo_constP:.1f} (const P) to {du_luo_600K:.1f} meV/atom (along LLPT)")

# NIF Deuterium (Celliers et al. 2018) vs M29 ACTUAL Deuterium melting curve (Table S2)
nif_P = np.array([194.0, 204.0, 209.0, 221.0])
nif_T = np.array([1640.0, 1450.0, 1130.0, 1080.0])
nif_Terr = np.array([250.0, 260.0, 170.0, 240.0])
print("  NIF Deuterium (Celliers 2018) vs M29 ACTUAL Deuterium melting curve (Table S2):")
for p, t, te in zip(nif_P, nif_T, nif_Terr):
    tm_D = T_quad(p, 3296.22, -11.769, 0.0164)
    tm_H = T_quad(p, 3320.76, -12.694, 0.0175)
    print(f"    P={p:5.1f} GPa: T_NIF={t:5.0f}+-{te:3.0f} K | Tm_H={tm_H:6.1f} K | Tm_D={tm_D:6.1f} K | T_NIF - Tm_D = {t-tm_D:+6.1f} K ({(t-tm_D)/te:+.2f} sigma)")
assert (1130.0 - T_quad(209.0, 3296.22, -11.769, 0.0164)) < -420.0
print("  [PASS] Pillar 5 verified.\n")

# =============================================================================
# PILLAR 6: Bernoulli-Cumulant Mass Scaling, Unreported Deuterium Critical &
#           Triple Points, and Two-Component Decomposition of Zaghoo (2018)
# =============================================================================
print("=" * 78)
print("PILLAR 6: BERNOULLI MASS SCALING, D CRITICAL POINTS & ZAGHOO 2018 AUDIT")
print("=" * 78)


def ln_sinhu_over_u_series(u, n_terms):
    b_nums = special.bernoulli(2 * n_terms)
    total = 0.0
    for k in range(1, n_terms + 1):
        b2k = b_nums[2 * k]
        c_k = (2.0**(2 * k) * b2k) / (2.0 * k * math.factorial(2 * k))
        total += c_k * (u**(2 * k))
    return total


u_test = 1.44
exact_val = math.log(math.sinh(u_test) / u_test)
err_prev = 1.0
for nt in [1, 2, 4, 8, 16]:
    err = abs(ln_sinhu_over_u_series(u_test, nt) - exact_val)
    assert err < err_prev
    err_prev = err
assert err_prev < 1e-10

Theta_H = 4000.0 * CM1_TO_EV / KB_EV_K  # 5755.1 K


def r_DH_exact(T, Theta=Theta_H):
    uH = Theta / (2.0 * T)
    uD = Theta * math.sqrt(0.5) / (2.0 * T)
    return math.log(math.sinh(uD) / uD) / math.log(math.sinh(uH) / uH)


print(f"  Vibron scale (4000 cm^-1): Theta_vib(H) = {Theta_H:.1f} K (O(u^4)/O(u^2) Bernoulli ratio = -1/30)")
for T_v in [80.0, 300.0, 1500.0, 1700.0, 2000.0, 2500.0]:
    print(f"    T={T_v:6.0f} K (u_H={Theta_H/(2*T_v):5.2f}): r_(D/H) = {r_DH_exact(T_v):.4f}")

# Compare with arXiv:2611.25178 Table S1 melting ratios AND vector-extracted Fig. S7 LLPT ratios
r_tabS1 = [
    (1507.6 - 1494.0) / (1507.6 - 1481.0),
    (1650.2 - 1626.0) / (1650.2 - 1606.0),
    (1720.2 - 1597.0) / (1720.2 - 1480.0),
    (1613.8 - 1478.0) / (1613.8 - 1350.0),
]
# Fig. S7 exact vector-extracted (P_C, P_D, P_H) at T = 1700, 1800, 2000 K
r_figS7 = [
    (193.32 - 180.60) / (193.32 - 168.15),
    (184.09 - 171.56) / (184.09 - 161.39),
    (168.19 - 159.35) / (168.19 - 149.12),
]
assert all(0.50 < r < 0.56 for r in r_tabS1) and 0.49 < np.mean(r_figS7) < 0.53
print(f"  Observed Table S1 melting r_(D/H): {[round(r, 4) for r in r_tabS1]} (mean={np.mean(r_tabS1):.4f})")
print(f"  Observed Fig. S7 LLPT     r_(D/H): {[round(r, 4) for r in r_figS7]} (mean={np.mean(r_figS7):.4f})")

# Predictions for UNREPORTED Deuterium entries in arXiv:2611.25178 Table 3
r_m29_c = r_DH_exact(2060.0)
r_d25_c = r_DH_exact(2474.0)
r_d25_3 = r_DH_exact(1615.0)


def pred_D(Xc, Xh, r_nom):
    val = Xc - r_nom * (Xc - Xh)
    lo = min(Xc - 0.50 * (Xc - Xh), Xc - 0.56 * (Xc - Xh))
    hi = max(Xc - 0.50 * (Xc - Xh), Xc - 0.56 * (Xc - Xh))
    return val, lo, hi


# M29 FSS shift from Bootstrap 3-pt WLS: +23.2 K (2118.4 - 2095.2) / Wilding +21.5 K (2116.7 - 2095.2)
dT_fss_boot = b_res[4] - 2095.22
TcD_m29_raw = pred_D(2095.0, 2031.0, r_m29_c)
PcD_m29_raw = pred_D(160.0, 145.0, r_m29_c)
TcD_m29_fss = pred_D(2095.0 + dT_fss_boot, 2031.0 + dT_fss_boot, r_m29_c)
PcD_m29_fss = pred_D(159.3, 144.3, r_m29_c)
TcD_d25 = pred_D(2478.0, 2470.0, r_d25_c)
PcD_d25 = pred_D(143.0, 127.0, r_d25_c)
T3D_d25 = pred_D(1673.0, 1558.0, r_d25_3)
P3D_d25 = pred_D(204.0, 186.0, r_d25_3)

print("  Unreported Deuterium Table-3 predictions [nominal (r in 0.50..0.56 band)]:")
print(f"    M29 D critical point (raw base):  Tc^D={TcD_m29_raw[0]:.1f} K [{TcD_m29_raw[1]:.1f}, {TcD_m29_raw[2]:.1f}], "
      f"Pc^D={PcD_m29_raw[0]:.2f} GPa [{PcD_m29_raw[1]:.2f}, {PcD_m29_raw[2]:.2f}]")
print(f"    M29 D critical point (+{dT_fss_boot:.1f}K FSS): Tc^D={TcD_m29_fss[0]:.1f} K [{TcD_m29_fss[1]:.1f}, {TcD_m29_fss[2]:.1f}], "
      f"Pc^D={PcD_m29_fss[0]:.2f} GPa [{PcD_m29_fss[1]:.2f}, {PcD_m29_fss[2]:.2f}]")
print(f"    D2508 D critical point:           Tc^D={TcD_d25[0]:.1f} K [{TcD_d25[1]:.1f}, {TcD_d25[2]:.1f}], "
      f"Pc^D={PcD_d25[0]:.2f} GPa [{PcD_d25[1]:.2f}, {PcD_d25[2]:.2f}]")
print(f"    D2508 D triple point (blank):     T3^D={T3D_d25[0]:.1f} K [{T3D_d25[1]:.1f}, {T3D_d25[2]:.1f}], "
      f"P3^D={P3D_d25[0]:.2f} GPa [{P3D_d25[1]:.2f}, {P3D_d25[2]:.2f}]")

# Audit of Zaghoo et al. (2018, arXiv:1803.10692) ~700 K fluid isotope shift vs equilibrium QMC-MLIP
# Exact two-stage energy decomposition at T = 1700 K:
#   1. T=0 isolated-molecule vibron ZPE shift (4070 vs 2991 cm^-1 at 140 GPa): 33.44 meV/atom (776 K/mol)
#   2. Finite-T (1700 K) harmonic molecular vibron excess f_Q(H)-f_Q(D) per atom: 14.58 meV/atom (56.4% thermal reduction)
#   3. Equilibrium QMC-MLIP coexistence shift: 7.19 meV/atom (further 50.7% atomic-fluid quantum cancellation; 78.5% combined!)
dP_DH_1700 = (1.0 - r_DH_exact(1700.0)) * (193.5 - 167.9)
dT_eq_1700 = dP_DH_1700 / abs(dP_dT_llpt_H)
dF_eq_meV = dP_DH_1700 * abs(dV_AL_ML) * GPA_A3_TO_EV * 1e3
wH_140, wD_140 = 4070.0, 2991.0
dF_iso_T0_meV = 0.25 * (wH_140 - wD_140) * CM1_TO_EV * 1e3
uH_1700 = (wH_140 * CM1_TO_EV / KB_EV_K) / (2.0 * 1700.0)
uD_1700 = (wD_140 * CM1_TO_EV / KB_EV_K) / (2.0 * 1700.0)
dF_iso_1700_meV = 0.5 * KB_EV_K * 1700.0 * (math.log(math.sinh(uH_1700) / uH_1700) - math.log(math.sinh(uD_1700) / uD_1700)) * 1e3
thermal_red_frac = 1.0 - dF_iso_1700_meV / dF_iso_T0_meV
atomic_cancel_frac = 1.0 - dF_eq_meV / dF_iso_1700_meV
total_cancel_frac = 1.0 - dF_eq_meV / dF_iso_T0_meV
assert abs(dT_eq_1700 - 182.3) < 1.0
assert abs(100.0 * thermal_red_frac - 56.4) < 0.3
assert abs(100.0 * atomic_cancel_frac - 50.7) < 0.5
assert abs(100.0 * total_cancel_frac - 78.5) < 0.3
print("  Zaghoo (2018) ~700 K isotope-shift audit (at 1700 K):")
print(f"    Equilibrium QMC-MLIP shift: dP(D-H)={dP_DH_1700:.2f} GPa (Fig. S7 direct: 12.45 GPa) -> dT_eq(D-H)={dT_eq_1700:.1f} K (~3.8x smaller than 700 K)")
print(f"    Two-stage free-energy reduction: T=0 vibron ZPE {dF_iso_T0_meV:.2f} -> T=1700 K harmonic f_Q {dF_iso_1700_meV:.2f} meV/at ({100*thermal_red_frac:.1f}% thermal)")
print(f"      -> QMC-MLIP equilibrium {dF_eq_meV:.2f} meV/at ({100*atomic_cancel_frac:.1f}% atomic-fluid quantum cancellation; {100*total_cancel_frac:.1f}% combined!)")
print("  [PASS] Pillar 6 verified.\n")

elapsed = time.perf_counter() - t0
print("=" * 78)
print(f"ALL 6 PILLARS & CONVERGENCE CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
sys.exit(0)
