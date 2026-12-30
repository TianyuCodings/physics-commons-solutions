#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-001893 (revised submission):
  "Mechanism of pressure-induced metallization in crystalline and fluid dense hydrogen"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no external files).
Reproduces every quantitative estimate, three-scale pressure comparison (A10, A06, E23),
Eremets et al. (2023) Fig. 4b Source Data comparison, KK + TMM optical-transport bridge
and wide layer-thickness sensitivity sweep, solid-H2/D2 anharmonic & volume-collapse
calculations, fluid-hydrogen finite-size extrapolation sensitivity analysis, 3-phase
Clausius-Clapeyron Jacobian, Bernoulli isotope scaling, and Zaghoo (2018) energy audit
reported in SOLUTION.md and CHANGES.md. Exits 0 if all assertions pass.
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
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
# PILLAR 1: Three-Scale Diamond-Raman Comparison (A10, A06, E23), Direct Audit
#           of Eremets et al. (2023) Fig. 4b Source Data, and Full Absolute vs.
#           Inter-Laboratory Differential Uncertainty Analysis
#   - Akahama & Kawamura, J. Phys.: Conf. Ser. 215, 012195 (2010), Eqs. (1)-(2)
#   - Eremets et al., Nat. Phys. 15, 1246 (2019) [arXiv:1708.05217] -> uses A10
#   - Loubeyre et al., Nature 577, 631 (2020) [arXiv:1906.05634]    -> uses A06
#   - Eremets et al., Nat. Commun. 14, 907 (2023) [doi:10.1038/s41467-023-36429-9] -> E23
# =============================================================================
print("=" * 78)
print("PILLAR 1: THREE-SCALE DIAMOND-RAMAN COMPARISON (A10, A06, E23) & EREMETS 2023")
print("=" * 78)

# Akahama 2006 (A06) & Akahama 2010 (A10)
OMEGA0_A06 = 1334.0
A06_A, A06_A_ERR = 547.0, 11.0
A06_B, A06_B_ERR = 3.75, 0.20
A10_C0, A10_C0_ERR = 3141.0, 3.0
A10_C1, A10_C1_ERR = -4.157, 0.020
A10_C2, A10_C2_ERR = 1.429e-3, 0.012e-3
EDGE_ERR_AK = 3.0  # cm^-1 (Akahama & Kawamura 2010, minimum of dI/dw)

# Eremets et al. 2023 (E23): P = A*(dw/w0) + B*(dw/w0)^2, w0 = 1332.5 cm^-1
OMEGA0_E23 = 1332.5
E23_A, E23_A_ERR = 517.0, 5.0
E23_B, E23_B_ERR = 764.0, 14.0
EDGE_ERR_E23_HI = 6.0  # cm^-1 (Eremets 2023 Methods: 2-6 cm^-1 <=400 GPa, 6-10 cm^-1 >400 GPa)


def P_A06(w, A=A06_A, B=A06_B):
    dw = (w - OMEGA0_A06) / OMEGA0_A06
    return A * dw * (1.0 + 0.5 * (B - 1.0) * dw)


def dP_A06_dw(w, A=A06_A, B=A06_B):
    dw = (w - OMEGA0_A06) / OMEGA0_A06
    return (A / OMEGA0_A06) * (1.0 + (B - 1.0) * dw)


def dP_A06_dA(w, A=A06_A, B=A06_B):
    return P_A06(w, A, B) / A


def dP_A06_dB(w, A=A06_A):
    dw = (w - OMEGA0_A06) / OMEGA0_A06
    return 0.5 * A * dw**2


def P_A10(w, c0=A10_C0, c1=A10_C1, c2=A10_C2):
    return c0 + c1 * w + c2 * w**2


def dP_A10_dw(w, c1=A10_C1, c2=A10_C2):
    return c1 + 2.0 * c2 * w


def P_E23(w, A=E23_A, B=E23_B):
    dw = (w - OMEGA0_E23) / OMEGA0_E23
    return A * dw + B * dw**2


def dP_E23_dw(w, A=E23_A, B=E23_B):
    dw = (w - OMEGA0_E23) / OMEGA0_E23
    return (A + 2.0 * B * dw) / OMEGA0_E23


def w_from_P_A10(P):
    disc = A10_C1**2 - 4.0 * A10_C2 * (A10_C0 - P)
    return (-A10_C1 + np.sqrt(disc)) / (2.0 * A10_C2)


def w_from_P_A06(P, A=A06_A, B=A06_B):
    a = 0.5 * (B - 1.0)
    dw = (-1.0 + np.sqrt(1.0 + 4.0 * a * P / A)) / (2.0 * a)
    return OMEGA0_A06 * (1.0 + dw)


def w_from_P_E23(P, A=E23_A, B=E23_B):
    dw = (-A + np.sqrt(A**2 + 4.0 * B * P)) / (2.0 * B)
    return OMEGA0_E23 * (1.0 + dw)


# Analytical inverses & derivatives verified against numerical root-finding & central FD
for p_test in [250.0, 352.0, 440.0, 482.93]:
    w_ana = w_from_P_A10(p_test)
    w_num = optimize.brentq(lambda w: P_A10(w) - p_test, 1600.0, 2200.0, xtol=1e-14)
    assert abs(w_ana - w_num) < 1e-11
    assert abs(w_from_P_A06(P_A06(w_ana)) - w_ana) < 1e-11
    assert abs(w_from_P_E23(P_E23(w_ana)) - w_ana) < 1e-11
    eps_w, eps_ab = 1.0, 1e-2
    assert abs((P_A06(w_ana + eps_w) - P_A06(w_ana - eps_w)) / (2.0 * eps_w) - dP_A06_dw(w_ana)) < 1e-11
    assert abs((P_A10(w_ana + eps_w) - P_A10(w_ana - eps_w)) / (2.0 * eps_w) - dP_A10_dw(w_ana)) < 1e-11
    assert abs((P_E23(w_ana + eps_w) - P_E23(w_ana - eps_w)) / (2.0 * eps_w) - dP_E23_dw(w_ana)) < 1e-11
    assert abs((P_A06(w_ana, A=A06_A + eps_ab) - P_A06(w_ana, A=A06_A - eps_ab)) / (2.0 * eps_ab) - dP_A06_dA(w_ana)) < 1e-11
    assert abs((P_A06(w_ana, B=A06_B + eps_ab) - P_A06(w_ana, B=A06_B - eps_ab)) / (2.0 * eps_ab) - dP_A06_dB(w_ana)) < 1e-11

# Key diamond Raman edges across A10, A06, E23
w_akahama_max = 1907.0   # Akahama 2010 Table 1 (408 +- 9 GPa Pt EOS)
w_eremets_max = 1960.0   # Eremets 2019 Fig. 2c ("480-485 GPa")
w_loubeyre_col = 1965.0  # Loubeyre 2020 Fig. 1c inset ("427 GPa")
w_erem23_max = 2026.0    # Eremets 2023 run 1 max (477 +- 21 GPa Au XRD)

P06_erem_max, P10_erem_max, P23_erem_max = P_A06(w_eremets_max), P_A10(w_eremets_max), P_E23(w_eremets_max)
P06_loub_col, P10_loub_col, P23_loub_col = P_A06(w_loubeyre_col), P_A10(w_loubeyre_col), P_E23(w_loubeyre_col)
assert abs(P06_loub_col - 427.02) < 0.05
assert abs(P23_loub_col - 417.54) < 0.05
assert abs(P10_erem_max - 482.93) < 0.05
assert abs(P06_erem_max - 422.31) < 0.05
assert abs(P23_erem_max - 412.89) < 0.05
assert abs(P_E23(w_erem23_max) - 476.02) < 0.1

# Full absolute vs idealized same-gauge differential uncertainty propagation on A06
sig_edge_E = dP_A06_dw(w_eremets_max) * EDGE_ERR_AK
sig_edge_L = dP_A06_dw(w_loubeyre_col) * EDGE_ERR_AK
sig_A_L, sig_B_L = dP_A06_dA(w_loubeyre_col) * A06_A_ERR, dP_A06_dB(w_loubeyre_col) * A06_B_ERR
sig_A_E, sig_B_E = dP_A06_dA(w_eremets_max) * A06_A_ERR, dP_A06_dB(w_eremets_max) * A06_B_ERR
sig_AB_L_uncorr = math.hypot(sig_A_L, sig_B_L)
sig_AB_E_uncorr = math.hypot(sig_A_E, sig_B_E)
sig_abs_L_uncorr = math.hypot(sig_edge_L, sig_AB_L_uncorr)
sig_abs_E_uncorr = math.hypot(sig_edge_E, sig_AB_E_uncorr)
sig_abs_L_3pct = math.hypot(sig_edge_L, 0.03 * P06_loub_col)
sig_abs_E_3pct = math.hypot(sig_edge_E, 0.03 * P06_erem_max)

dP06_gap = P06_loub_col - P06_erem_max
dP23_gap = P23_loub_col - P23_erem_max
sig_edge_diff06 = math.hypot(sig_edge_L, sig_edge_E)
sig_A_diff06 = (dP_A06_dA(w_loubeyre_col) - dP_A06_dA(w_eremets_max)) * A06_A_ERR
sig_B_diff06 = (dP_A06_dB(w_loubeyre_col) - dP_A06_dB(w_eremets_max)) * A06_B_ERR
sig_AB_diff06 = math.hypot(sig_A_diff06, sig_B_diff06)
sig_tot_diff06 = math.hypot(sig_edge_diff06, sig_AB_diff06)
cancel_A = sig_A_L / sig_A_diff06
cancel_B = sig_B_L / sig_B_diff06
assert cancel_A > 90.0 and cancel_B > 63.0

# Same-gauge differential on E23 (edge +-3 cm^-1 vs Eremets 2023 +-6 cm^-1)
sig_edge_diff23_3 = math.hypot(dP_E23_dw(w_loubeyre_col) * EDGE_ERR_AK, dP_E23_dw(w_eremets_max) * EDGE_ERR_AK)
sig_edge_diff23_6 = math.hypot(dP_E23_dw(w_loubeyre_col) * EDGE_ERR_E23_HI, dP_E23_dw(w_eremets_max) * EDGE_ERR_E23_HI)

# Same-gauge differential on A10
dP10_gap = P10_loub_col - P10_erem_max
sig_edge_diff10 = math.hypot(dP_A10_dw(w_loubeyre_col) * EDGE_ERR_AK, dP_A10_dw(w_eremets_max) * EDGE_ERR_AK)
sig_c12_diff10 = math.hypot((w_loubeyre_col - w_eremets_max) * A10_C1_ERR,
                            (w_loubeyre_col**2 - w_eremets_max**2) * A10_C2_ERR)
sig_tot_diff10 = math.hypot(sig_edge_diff10, sig_c12_diff10)
sig_A10_abs_2pct = math.hypot(dP_A10_dw(w_eremets_max) * EDGE_ERR_AK, 0.02 * P10_erem_max)

# Joint Monte Carlo check on A06 (N = 20k vs 100k)
rng = np.random.default_rng(20261227)
mc_stats = {}
for n_mc in [20000, 100000]:
    A_s = rng.normal(A06_A, A06_A_ERR, n_mc)
    B_s = rng.normal(A06_B, A06_B_ERR, n_mc)
    wE_s = rng.normal(w_eremets_max, EDGE_ERR_AK, n_mc)
    wL_s = rng.normal(w_loubeyre_col, EDGE_ERR_AK, n_mc)
    PL_s = P_A06(wL_s, A_s, B_s)
    PE_s = P_A06(wE_s, A_s, B_s)
    diff_s = PL_s - PE_s
    mc_stats[n_mc] = (float(np.mean(PL_s)), float(np.std(PL_s)),
                      float(np.mean(diff_s)), float(np.std(diff_s)), float(np.mean(diff_s > 0.0)))
assert abs(mc_stats[100000][1] - sig_abs_L_uncorr) < 0.25
assert abs(mc_stats[100000][3] - sig_tot_diff06) < 0.1

# Realistic inter-laboratory differential uncertainties (Loubeyre +-10 GPa random;
# Eremets 2023 Supp Table 1 edge +-5.6 GPa at 1965 cm^-1, or +-10 GPa including deviatoric/edge systematics)
sig_interlab_lo = math.hypot(10.0, 5.6)   # 11.46 GPa
sig_interlab_hi = math.hypot(10.0, 10.0)  # 14.14 GPa

# Raman-loss vs IR-collapse brackets (1) from Eremets 2019 Fig 2b & Loubeyre 2020; (2) from Eremets 2023 Fig 4b Source Data
w_439 = w_from_P_A10(439.0)
w_440 = w_from_P_A10(440.0)
w_460 = w_from_P_A10(460.0)
w_475 = w_from_P_A10(475.0)
w_415L = w_from_P_A06(415.0)

ram_mid_A06 = 0.5 * (P_A06(w_439) + P_A06(w_460))
ir_mid_A06 = 0.5 * (415.0 + P06_loub_col)
gap_ram_ir_A06 = ir_mid_A06 - ram_mid_A06

ram_mid_E23 = 0.5 * (P_E23(w_439) + P_E23(w_460))
ir_mid_E23 = 0.5 * (P_E23(w_415L) + P23_loub_col)
gap_ram_ir_E23 = ir_mid_E23 - ram_mid_E23

# Exact Eremets 2023 Fig. 4b Source Data (MOESM2 sheet "Figure 4", on E23 scale)
erem23_4b_raman_last_vis = 385.0   # GPa (E23), signal=6.0
erem23_4b_raman_first_0 = 404.0    # GPa (E23), signal=0.0 (w=1950.4 cm^-1 -> 469.2 GPa A10)
erem23_4b_raman_max = 409.0        # GPa (E23), signal=0.0 (caption: 475 GPa A10)
erem23_4b_ir_last_pre = 403.9      # GPa (E23), signal=41.20 (49% of 84.01)
erem23_4b_ir_first_col = 415.4     # GPa (E23), signal=0.02
ram_mid_4b = 0.5 * (erem23_4b_raman_last_vis + erem23_4b_raman_first_0)
ir_mid_4b = 0.5 * (erem23_4b_ir_last_pre + erem23_4b_ir_first_col)
gap_mid_4b = ir_mid_4b - ram_mid_4b
gap_zero_col_4b = erem23_4b_ir_first_col - erem23_4b_raman_first_0
gap_max_col_4b = erem23_4b_ir_first_col - erem23_4b_raman_max

# Transport ceiling gap (Eremets max DC transport 440 A10 vs Loubeyre collapse)
P06_440, P23_440 = P_A06(w_440), P_E23(w_440)
gap_440_A06 = P06_loub_col - P06_440
gap_440_E23 = P23_loub_col - P23_440
gap_440_E23_4b = erem23_4b_ir_first_col - P23_440
sig_edge_440 = math.hypot(sig_edge_L, dP_A06_dw(w_440) * EDGE_ERR_AK)
sig_AB_440 = math.hypot((dP_A06_dA(w_loubeyre_col) - dP_A06_dA(w_440)) * A06_A_ERR,
                        (dP_A06_dB(w_loubeyre_col) - dP_A06_dB(w_440)) * A06_B_ERR)
sig_tot_440_ideal = math.hypot(sig_edge_440, sig_AB_440)

assert abs(gap_ram_ir_A06 - 20.74) < 0.1 and abs(gap_ram_ir_E23 - 20.49) < 0.1
assert abs(gap_mid_4b - 15.15) < 0.1 and abs(gap_zero_col_4b - 11.4) < 0.1
assert abs(gap_440_A06 - 33.09) < 0.05 and abs(gap_440_E23 - 32.68) < 0.05

print("  Three-scale calibration check at key diamond Raman edges:")
print(f"    Akahama 2010 max (1907 cm^-1): A10={P_A10(w_akahama_max):.2f} | A06={P_A06(w_akahama_max):.2f} | E23={P_E23(w_akahama_max):.2f} GPa (E23-A06={P_E23(w_akahama_max)-P_A06(w_akahama_max):+.2f})")
print(f"    Eremets 2019 max (1960 cm^-1): A10={P10_erem_max:.2f} (+-{sig_A10_abs_2pct:.1f}) | A06={P06_erem_max:.2f} (+-{sig_abs_E_uncorr:.1f} uncorr / +-{sig_abs_E_3pct:.1f} 3% corr) | E23={P23_erem_max:.2f} GPa")
print(f"    Loubeyre 2020    (1965 cm^-1): A10={P10_loub_col:.2f} | A06={P06_loub_col:.2f} (+-{sig_abs_L_uncorr:.1f} uncorr / +-{sig_abs_L_3pct:.1f} 3% corr) | E23={P23_loub_col:.2f} (E23-A06={P23_loub_col-P06_loub_col:+.2f}, E23-A10={P23_loub_col-P10_loub_col:+.2f}; Supp T1: 417.2+-17.3 GPa)")
print(f"    Eremets 2023 max (2026 cm^-1): A10={P_A10(w_erem23_max):.2f} | A06={P_A06(w_erem23_max):.2f} | E23={P_E23(w_erem23_max):.2f} (Supp T1: 476.7+-23.6 GPa)")
print("  Same-gauge differential (1965 vs 1960 cm^-1) — idealized edge-only vs inter-lab:")
print(f"    A06: {dP06_gap:+.2f} +- {sig_tot_diff06:.2f} GPa (ideal edge+AB, A cancels {cancel_A:.1f}x, B {cancel_B:.1f}x; MC 100k: {mc_stats[100000][2]:+.2f}+-{mc_stats[100000][3]:.2f}, P>0={100*mc_stats[100000][4]:.1f}%)")
print(f"    E23: {dP23_gap:+.2f} +- {sig_edge_diff23_3:.2f} GPa (+-3 cm^-1) / +-{sig_edge_diff23_6:.2f} GPa (+-6 cm^-1); A10: {dP10_gap:+.2f} +- {sig_tot_diff10:.2f} GPa")
print(f"    Under realistic inter-lab differential uncertainty (+-{sig_interlab_lo:.1f} to +-{sig_interlab_hi:.1f} GPa): 1965-1960 is {dP23_gap/sig_interlab_hi:.2f}-{dP23_gap/sig_interlab_lo:.2f} sigma (not distinct).")
print("  Raman-loss vs IR-collapse comparison (Edge-for-edge vs Eremets 2023 Fig. 4b Source Data):")
print(f"    From Eremets 2019 Fig 2b (439-460 A10) vs Loubeyre 2020 (415-427 A06):")
print(f"      A06: Raman [{P_A06(w_439):.1f}, {P_A06(w_460):.1f}] (mid {ram_mid_A06:.1f}) vs IR [415.0, {P06_loub_col:.1f}] (mid {ir_mid_A06:.1f}) -> offset {gap_ram_ir_A06:.1f} GPa ({gap_ram_ir_A06/sig_interlab_hi:.2f}-{gap_ram_ir_A06/sig_interlab_lo:.2f} sigma inter-lab)")
print(f"      E23: Raman [{P_E23(w_439):.1f}, {P_E23(w_460):.1f}] (mid {ram_mid_E23:.1f}) vs IR [{P_E23(w_415L):.1f}, {P23_loub_col:.1f}] (mid {ir_mid_E23:.1f}) -> offset {gap_ram_ir_E23:.1f} GPa ({gap_ram_ir_E23/sig_interlab_hi:.2f}-{gap_ram_ir_E23/sig_interlab_lo:.2f} sigma inter-lab)")
print(f"    Directly in Eremets 2023 Fig. 4b Source Data (E23):")
print(f"      Raman [385.0, 404.0] (mid {ram_mid_4b:.1f}, max 409.0) vs IR [403.9, 415.4] (mid {ir_mid_4b:.1f}) -> mid offset {gap_mid_4b:.1f} GPa ({gap_mid_4b/sig_interlab_hi:.2f}-{gap_mid_4b/sig_interlab_lo:.2f} sigma),")
print(f"      first-zero Raman to collapsed IR = {gap_zero_col_4b:.1f} GPa ({gap_zero_col_4b/sig_interlab_hi:.2f}-{gap_zero_col_4b/sig_interlab_lo:.2f} sigma), max Raman to collapsed IR = {gap_max_col_4b:.1f} GPa")
print(f"  Max DC transport ceiling (440 A10 -> {P06_440:.2f} A06 / {P23_440:.2f} E23) vs IR collapse:")
print(f"    A06 gap = {gap_440_A06:.2f} GPa (+-{sig_tot_440_ideal:.2f} ideal; {gap_440_A06/sig_interlab_hi:.2f}-{gap_440_A06/sig_interlab_lo:.2f} sigma inter-lab)")
print(f"    E23 gap = {gap_440_E23:.2f} GPa vs 1965 cm^-1 ({gap_440_E23_4b:.2f} GPa vs Fig 4b 415.4 GPa; {gap_440_E23_4b/sig_interlab_hi:.2f}-{gap_440_E23_4b/sig_interlab_lo:.2f} sigma inter-lab)")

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
    ("Fig. 4b first zero Raman (404 E23)", P_A10(w_from_P_E23(404.0))),
    ("Loubeyre last pre-collapse IR (415 A06)", P_A10(w_415L)),
    ("Max Raman Fig 4b caption (475 A10)", 475.0),
    ("Max Raman diamond edge (1960 cm^-1)", P10_erem_max),
    ("Loubeyre IR collapse onset (425 A06)", P_A10(w_from_P_A06(425.0))),
    ("Loubeyre IR collapse (1965 cm^-1)", P10_loub_col),
]
print("  Three-scale recalibration landmark table (A10 -> w -> A06 / E23):")
for name, p10 in landmarks:
    w = w_from_P_A10(p10)
    print(f"    {name:42s}: {p10:6.2f} (A10) -> {w:7.2f} cm^-1 -> {P_A06(w):6.2f} (A06) / {P_E23(w):6.2f} (E23)")

# Vibron slope flattening check on Loubeyre 2020 Extended Data Table 1 (compression)
P_loub_up = np.array([370.0, 378.0, 386.0, 394.0, 400.0, 406.0, 415.0])
vib_loub_up = np.array([3894.0, 3877.0, 3856.0, 3836.0, 3821.0, 3806.0, 3785.0])
gap_loub_up = np.array([1.05, 0.95, 0.92, 0.87, 0.80, 0.73, 0.62])
P_loub_A10 = np.array([P_A10(w_from_P_A06(p)) for p in P_loub_up])
P_loub_E23 = np.array([P_E23(w_from_P_A06(p)) for p in P_loub_up])
s_vib_06 = stats.linregress(P_loub_up, vib_loub_up).slope
s_vib_23 = stats.linregress(P_loub_E23, vib_loub_up).slope
s_vib_10 = stats.linregress(P_loub_A10, vib_loub_up).slope
flatten_ratio = s_vib_06 / s_vib_10
assert abs(s_vib_06 - (-2.457)) < 0.01 and abs(flatten_ratio - 1.482) < 0.01
print(f"  Vibron slope (370-415 GPa A06): {s_vib_06:.3f} (A06), {s_vib_23:.3f} (E23), {s_vib_10:.3f} cm^-1/GPa (A10 -> {flatten_ratio:.3f}x flattening)")
print("  [PASS] Pillar 1 verified.\n")

# =============================================================================
# PILLAR 2: Optical-Model-Dependent KK + TMM Bridge on BOTH A06 and E23 Scales,
#           Wide Layer-Thickness Sensitivity Sweep, Spectral-Slope hbar*gamma
#           Estimates, and Model-Dependent Estimates for the 427/417 GPa State
# =============================================================================
print("=" * 78)
print("PILLAR 2: KK + TMM OPTICAL-TRANSPORT BRIDGE (A06 & E23) & THICKNESS SENSITIVITY")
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


Vm_427, Vm_417 = V_mol_from_P(427.0), V_mol_from_P(P23_loub_col)
V_atom_427 = (Vm_427 * 1e24) / (2.0 * NA)
n_e_427 = 2.0 * NA / (Vm_427 * 1e-6)
rs_427 = (3.0 / (4.0 * np.pi * n_e_427))**(1.0 / 3.0) / A0_M
wp_427, wp_417 = wp_tot_eV(427.0), wp_tot_eV(P23_loub_col)
assert abs(1.0 / Vm_427 - 0.6310) < 0.002 and abs(wp_427 - 32.372) < 0.01 and abs(wp_417 - 32.202) < 0.01
print(f"  Vinet EOS at 427.0 GPa (A06): Vm={Vm_427:.4f} cm^3/mol (rho={1/Vm_427:.4f}), V_atom={V_atom_427:.4f} A^3, r_s={rs_427:.4f}, hbar*wp_tot={wp_427:.3f} eV")
print(f"  Vinet EOS at {P23_loub_col:.1f} GPa (E23): Vm={Vm_417:.4f} cm^3/mol, hbar*wp_tot={wp_417:.3f} eV")


def kk_eps1_inter(omega_arr, Eg, wp_tot, E_Penn_eff, n_quad=120, A_edge=7.0, W_edge=4.0):
    """KK real permittivity below Eg satisfying the valence f-sum rule identically."""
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

# Calibrate E_Penn_eff(P) to Monacelli 2021 (tb09.pdf) static indices: n(260)=2.68, n(355)=3.62
wp_260, wp_355 = wp_tot_eV(260.0), wp_tot_eV(355.0)
E_Penn_260 = optimize.brentq(
    lambda Ep: np.sqrt(kk_eps1_inter(np.array([0.0]), 2.30, wp_260, Ep)[0]) - 2.68, 4.0, 30.0, xtol=1e-12
)
E_Penn_355 = optimize.brentq(
    lambda Ep: np.sqrt(kk_eps1_inter(np.array([0.0]), 1.25, wp_355, Ep)[0]) - 3.62, 4.0, 30.0, xtol=1e-12
)


def E_Penn_of_P(P):
    return E_Penn_260 + (E_Penn_355 - E_Penn_260) * (P - 260.0) / (355.0 - 260.0)


def drude_eps(omega_eV, sigma0_Scm, gamma_eV):
    sigma0_Sm = sigma0_Scm * 100.0
    w_rad = omega_eV * E_C / HBAR_J_S
    g_rad = gamma_eV * E_C / HBAR_J_S
    sigma_w = sigma0_Sm / (1.0 - 1j * w_rad / g_rad)
    return 1j * sigma_w / (EPS0 * w_rad)


def tmm_slab(omega_eV, eps_H, d_m=1.5e-6, n_d=2.33):
    """Normal-incidence coherent TMM & analytical phase-averaged incoherent transmittance."""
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


# Verify exact analytical phase-averaged T_incoh against 256-point Fabry-Perot integral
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

# Linear fits to Loubeyre 2020 Extended Data Table 1 direct gap on A06 & E23
g_fit = stats.linregress(P_loub_up, gap_loub_up)
g_fit_E23 = stats.linregress(P_loub_E23, gap_loub_up)

# Eremets 2019 SI Fig. 3a-d DC conductivities at T=80 K (nominal t_vdP=0.10 um)
erem_P10 = np.array([360.0, 380.0, 407.0, 440.0])
erem_w = np.array([w_from_P_A10(p) for p in erem_P10])
erem_P06 = np.array([P_A06(w) for w in erem_w])
erem_PE23 = np.array([P_E23(w) for w in erem_w])
erem_rho_80K = np.array([0.036, 2.3e-3, 1.07e-3, 4.6e-4])  # Ohm m (407 GPa extrap from 100 K, Ea=5.6 meV)
erem_sig_80K = 1.0 / (erem_rho_80K * 100.0)                # S/cm
log_fit_3pt = np.polyfit(erem_P06[1:], np.log(erem_sig_80K[1:]), 1)
log_fit_3pt_E23 = np.polyfit(erem_PE23[1:], np.log(erem_sig_80K[1:]), 1)

# Spectral convergence check on 800-2000 cm^-1 average (200 vs 800 points)
w_eV_200 = np.linspace(800.0, 2000.0, 200) * CM1_TO_EV
w_eV_800 = np.linspace(800.0, 2000.0, 800) * CM1_TO_EV
eps_test_200 = kk_eps1_inter(w_eV_200, 0.84, wp_tot_eV(394.0), E_Penn_of_P(394.0)) + drude_eps(w_eV_200, 21.74, 0.30)
eps_test_800 = kk_eps1_inter(w_eV_800, 0.84, wp_tot_eV(394.0), E_Penn_of_P(394.0)) + drude_eps(w_eV_800, 21.74, 0.30)
Tc200, Ti200, _ = tmm_slab(w_eV_200, eps_test_200)
Tc800, Ti800, _ = tmm_slab(w_eV_800, eps_test_800)
assert abs(np.mean(Ti200) - np.mean(Ti800)) < 1e-4 and abs(np.mean(Tc200) - np.mean(Tc800)) < 2e-3

# (A) Bridge on A06 scale (Loubeyre Fig. 2d)
w_eV = w_eV_800
P_2d = np.array([334.0, 351.0, 370.0, 394.0, 415.0])
I_2d_obs = np.array([83.5, 77.5, 68.5, 57.5, 41.0])
T_2d_obs = I_2d_obs / I_2d_obs[0]
sig_2d = np.array([0.0, erem_sig_80K[1], erem_sig_80K[2], erem_sig_80K[3], float(np.exp(np.polyval(log_fit_3pt, 415.0)))])
sig_427_ext = float(np.exp(np.polyval(log_fit_3pt, 427.0)))

eps1_2d = [kk_eps1_inter(w_eV, g_fit.intercept + g_fit.slope * p, wp_tot_eV(p), E_Penn_of_P(p)) for p in P_2d]
eps1_427 = kk_eps1_inter(w_eV, g_fit.intercept + g_fit.slope * 427.0, wp_427, E_Penn_of_P(427.0))
Tc_ref, Ti_ref, _ = tmm_slab(w_eV, eps1_2d[0])
Tc_ref_m, Ti_ref_m = float(np.mean(Tc_ref)), float(np.mean(Ti_ref))

print(f"  Calibrated 2-band KK Penn gap: E_Penn(260)={E_Penn_260:.2f} eV, E_Penn(355)={E_Penn_355:.2f} eV")
print("  (A) KK+TMM estimate on A06 scale (nominal d=1.5 um, t_vdP=0.10 um, hbar*gamma=0.30 eV):")
T_noD_list, T_D_incoh_list, T_D_coh_list = [], [], []
for p, tobs, sig, eps1 in zip(P_2d, T_2d_obs, sig_2d, eps1_2d):
    _, Ti0, _ = tmm_slab(w_eV, eps1)
    TcD, TiD, _ = tmm_slab(w_eV, eps1 + drude_eps(w_eV, sig, 0.30))
    _, Ti_half, _ = tmm_slab(w_eV, eps1 + drude_eps(w_eV, 0.5 * sig, 0.30))
    _, Ti_dbl, _ = tmm_slab(w_eV, eps1 + drude_eps(w_eV, 2.0 * sig, 0.30))
    r_noD = float(np.mean(Ti0)) / Ti_ref_m
    r_incoh = float(np.mean(TiD)) / Ti_ref_m
    r_coh = float(np.mean(TcD)) / Tc_ref_m
    T_noD_list.append(r_noD)
    T_D_incoh_list.append(r_incoh)
    T_D_coh_list.append(r_coh)
    print(f"    P_A06={p:5.1f} (sig={sig:5.1f} S/cm): Obs={tobs:.3f} | KK-only={r_noD:.3f} | "
          f"KK+Drude={r_incoh:.3f} (coh {r_coh:.3f}) [t_vdP 0.05-0.20: {float(np.mean(Ti_dbl))/Ti_ref_m:.3f}-{float(np.mean(Ti_half))/Ti_ref_m:.3f}]")

# Constant-E_Penn(355) check at 415 GPa A06
eps1_415_const = kk_eps1_inter(w_eV, g_fit.intercept + g_fit.slope * 415.0, wp_tot_eV(415.0), E_Penn_355)
eps1_334_const = kk_eps1_inter(w_eV, g_fit.intercept + g_fit.slope * 334.0, wp_tot_eV(334.0), E_Penn_355)
_, Ti_ref_c, _ = tmm_slab(w_eV, eps1_334_const)
_, Ti_415_noD_c, _ = tmm_slab(w_eV, eps1_415_const)
_, Ti_415_D_c, _ = tmm_slab(w_eV, eps1_415_const + drude_eps(w_eV, sig_2d[-1], 0.30))
print(f"  Constant-E_Penn(355) check at 415 GPa A06: KK-only={np.mean(Ti_415_noD_c)/np.mean(Ti_ref_c):.3f}, "
      f"KK+Drude={np.mean(Ti_415_D_c)/np.mean(Ti_ref_c):.3f} (Obs=0.491)")

Tc_427_ext, Ti_427_ext, _ = tmm_slab(w_eV, eps1_427 + drude_eps(w_eV, sig_427_ext, 0.30))
T_rel_427_ext = float(np.mean(Ti_427_ext)) / Ti_ref_m
T_rel_427_coh = float(np.mean(Tc_427_ext)) / Tc_ref_m
rms_noD = float(np.sqrt(np.mean((np.array(T_noD_list) - T_2d_obs)**2)))
rms_Drude = float(np.sqrt(np.mean((np.array(T_D_incoh_list) - T_2d_obs)**2)))
assert rms_Drude < 0.04 and rms_noD > 0.15 and T_rel_427_ext > 0.35
print(f"  Nominal A06 RMS vs Fig. 2d: KK-only={rms_noD:.3f} vs KK+Drude(0.30 eV)={rms_Drude:.3f} ({rms_noD/rms_Drude:.1f}x); "
      f"smooth extrap T_rel(427)={T_rel_427_ext:.3f} (coh {T_rel_427_coh:.3f})")

# (B) Bridge directly on E23 scale using all 9 pre-collapse IR points from Eremets 2023 Fig. 4b Source Data!
P_4b_E23 = np.array([324.4, 340.3, 353.0, 359.5, 367.0, 375.4, 382.3, 393.7, 403.9])
I_4b_E23 = np.array([84.01, 78.06, 72.81, 66.86, 64.87, 64.31, 56.73, 50.97, 41.20])
T_4b_obs = I_4b_E23 / I_4b_E23[0]
w_grid = w_eV_200
eps1_4b = [kk_eps1_inter(w_grid, g_fit_E23.intercept + g_fit_E23.slope * p, wp_tot_eV(p), E_Penn_of_P(p)) for p in P_4b_E23]
Tref_4b = float(np.mean(tmm_slab(w_grid, eps1_4b[0], d_m=1.5e-6)[1]))
sig_4b = np.array([0.0] + [float(np.exp(np.polyval(log_fit_3pt_E23, p))) for p in P_4b_E23[1:]])
pred_noD_4b = [float(np.mean(tmm_slab(w_grid, e1, d_m=1.5e-6)[1])) / Tref_4b for e1 in eps1_4b]
pred_D_4b_03 = [float(np.mean(tmm_slab(w_grid, e1 + drude_eps(w_grid, s, 0.30), d_m=1.5e-6)[1])) / Tref_4b for e1, s in zip(eps1_4b, sig_4b)]
pred_D_4b_05 = [float(np.mean(tmm_slab(w_grid, e1 + drude_eps(w_grid, s, 0.50), d_m=1.5e-6)[1])) / Tref_4b for e1, s in zip(eps1_4b, sig_4b)]
rms_noD_4b = float(np.sqrt(np.mean((np.array(pred_noD_4b) - T_4b_obs)**2)))
rms_D_4b_03 = float(np.sqrt(np.mean((np.array(pred_D_4b_03) - T_4b_obs)**2)))
rms_D_4b_05 = float(np.sqrt(np.mean((np.array(pred_D_4b_05) - T_4b_obs)**2)))
sig_415_E23 = float(np.exp(np.polyval(log_fit_3pt_E23, 415.4)))
e1_415_E23 = kk_eps1_inter(w_grid, g_fit_E23.intercept + g_fit_E23.slope * 415.4, wp_tot_eV(415.4), E_Penn_of_P(415.4))
T_415_ext_E23 = float(np.mean(tmm_slab(w_grid, e1_415_E23 + drude_eps(w_grid, sig_415_E23, 0.30), d_m=1.5e-6)[1])) / Tref_4b
assert rms_D_4b_03 < 0.055 and rms_D_4b_05 < 0.035 and T_415_ext_E23 > 0.40
print(f"  (B) KK+TMM estimate directly on E23 scale (9 pre-collapse points from Eremets 2023 Fig. 4b Source Data):")
print(f"      9-pt RMS: KK-only={rms_noD_4b:.3f} | KK+Drude(0.30 eV)={rms_D_4b_03:.3f} ({rms_noD_4b/rms_D_4b_03:.1f}x) | "
      f"KK+Drude(0.50 eV)={rms_D_4b_05:.3f} ({rms_noD_4b/rms_D_4b_05:.1f}x); smooth T_rel(415.4 E23)={T_415_ext_E23:.3f}")

# (C) Wide layer-thickness sensitivity sweep on A06 (d in [0.5, 3.0] um x t_vdP in [0.05, 0.20] um)
eps1_2d_g = [kk_eps1_inter(w_grid, g_fit.intercept + g_fit.slope * p, wp_tot_eV(p), E_Penn_of_P(p)) for p in P_2d]
eps1_427_g = kk_eps1_inter(w_grid, g_fit.intercept + g_fit.slope * 427.0, wp_427, E_Penn_of_P(427.0))

print("  (C) Layer-thickness sensitivity table on A06 (hbar*gamma=0.30 eV, d in [0.5, 3.0] um x t_vdP in [0.05, 0.20] um):")
wide_T415, wide_T427 = [], []
for d_um in [0.5, 1.0, 1.5, 2.0, 3.0]:
    _, Tref_d, _ = tmm_slab(w_grid, eps1_2d_g[0], d_m=d_um * 1e-6)
    Tref_dm = float(np.mean(Tref_d))
    parts = []
    for t_um in [0.05, 0.10, 0.20]:
        sc = 0.10 / t_um
        preds = [float(np.mean(tmm_slab(w_grid, e1 + drude_eps(w_grid, s * sc, 0.30), d_m=d_um * 1e-6)[1])) / Tref_dm
                 for e1, s in zip(eps1_2d_g, sig_2d)]
        rms_v = float(np.sqrt(np.mean((np.array(preds) - T_2d_obs)**2)))
        t427_v = float(np.mean(tmm_slab(w_grid, eps1_427_g + drude_eps(w_grid, sig_427_ext * sc, 0.30), d_m=d_um * 1e-6)[1])) / Tref_dm
        wide_T415.append(preds[-1])
        wide_T427.append(t427_v)
        parts.append(f"t={t_um:.2f}: T415={preds[-1]:.3f}, T427={t427_v:.3f}, RMS={rms_v:.3f}")
    print(f"    d={d_um:3.1f} um | " + " | ".join(parts))
print(f"    Wide thickness envelope (d in [0.5,3.0], t_vdP in [0.05,0.20] um): T415 in [{min(wide_T415):.3f}, {max(wide_T415):.3f}], T427 in [{min(wide_T427):.3f}, {max(wide_T427):.3f}]")

# (D) Spectral-slope estimate for hbar*gamma (Drude model, independent of t_vdP)
w_slope = np.array([800.0, 1050.0, 1500.0, 1800.0]) * CM1_TO_EV
eps1_s_334 = kk_eps1_inter(w_slope, g_fit.intercept + g_fit.slope * 334.0, wp_tot_eV(334.0), E_Penn_of_P(334.0))
eps1_s_415 = kk_eps1_inter(w_slope, g_fit.intercept + g_fit.slope * 415.0, wp_tot_eV(415.0), E_Penn_of_P(415.0))
_, T_ref_s, _ = tmm_slab(w_slope, eps1_s_334, d_m=1.5e-6)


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
    print(f"    hbar*gamma={g_val:4.2f} eV (matched sig0={sig_m:5.1f} S/cm): T(800)/T(1800)={r800_1800:.3f}, T(1050)/T(1500)={r1050_1500:.3f}")

gamma_lb_60 = optimize.brentq(lambda g: spectral_ratio_matched(g)[0] - 0.60, 0.05, 1.0, xtol=1e-5)
gamma_lb_80 = optimize.brentq(lambda g: spectral_ratio_matched(g)[0] - 0.80, 0.05, 1.0, xtol=1e-5)
gamma_lb_90_lobe = optimize.brentq(lambda g: spectral_ratio_matched(g)[2] - 0.90, 0.05, 1.0, xtol=1e-5)
assert 0.14 < gamma_lb_60 < 0.16 and 0.26 < gamma_lb_80 < 0.29 and 0.26 < gamma_lb_90_lobe < 0.29
print(f"  (D) Drude-model spectral-slope lower-bound estimates on hbar*gamma (415 GPa A06): "
      f">= {gamma_lb_60:.2f} eV [T(800)/T(1800)>=0.60], >= {gamma_lb_80:.2f} eV [>=0.80], >= {gamma_lb_90_lobe:.2f} eV [T(1050)/T(1500)>=0.90]")

# A_edge invariance check across [3.5, 7.0, 14.0] eV^1.5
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
print(f"  A_edge invariance (3.5/7.0/14.0 eV^1.5): RMS = {rms_Aedge[0]:.3f}/{rms_Aedge[1]:.3f}/{rms_Aedge[2]:.3f} (variation < 0.002)")

# Diamond refractive-index sensitivity check across n_d in [2.33, 2.42] (nominal A06)
nd_T415, nd_rms = [], []
for nd_v in [2.33, 2.38, 2.40, 2.42]:
    tref_nd = float(np.mean(tmm_slab(w_grid, eps1_2d_g[0], d_m=1.5e-6, n_d=nd_v)[1]))
    preds_nd = [float(np.mean(tmm_slab(w_grid, e1 + drude_eps(w_grid, s, 0.30), d_m=1.5e-6, n_d=nd_v)[1])) / tref_nd
                for e1, s in zip(eps1_2d_g, sig_2d)]
    nd_T415.append(preds_nd[-1])
    nd_rms.append(float(np.sqrt(np.mean((np.array(preds_nd) - T_2d_obs)**2))))
assert max(nd_T415) - min(nd_T415) < 0.01 and max(nd_rms) - min(nd_rms) < 0.005
print(f"  Diamond n_d sensitivity (2.33..2.42): T_rel(415)={min(nd_T415):.3f}-{max(nd_T415):.3f}, RMS={min(nd_rms):.3f}-{max(nd_rms):.3f}")

# (E) 45-point nominal sensitivity grid (gamma in [0.1,1.0] x d in [1.0,2.0] x t_vdP in [0.05,0.20])
grid_results = []
for g in [0.10, 0.20, 0.30, 0.50, 1.00]:
    for d_um in [1.0, 1.5, 2.0]:
        _, Tref_d, _ = tmm_slab(w_grid, eps1_2d_g[0], d_m=d_um * 1e-6)
        Tref_dm = float(np.mean(Tref_d))
        for t_um in [0.05, 0.10, 0.20]:
            scale = 0.10 / t_um
            preds = [float(np.mean(tmm_slab(w_grid, e1 + drude_eps(w_grid, s * scale, g), d_m=d_um * 1e-6)[1])) / Tref_dm
                     for e1, s in zip(eps1_2d_g, sig_2d)]
            rms_g = float(np.sqrt(np.mean((np.array(preds) - T_2d_obs)**2)))
            t427_g = float(np.mean(tmm_slab(w_grid, eps1_427_g + drude_eps(w_grid, sig_427_ext * scale, g), d_m=d_um * 1e-6)[1])) / Tref_dm
            grid_results.append((rms_g, g, d_um, t_um, preds[-1], t427_g))
n_beat_kk = sum(1 for r in grid_results if r[0] < rms_noD)
n_above_06 = sum(1 for r in grid_results if r[5] > 0.06)
rms_nom_050 = [r[0] for r in grid_results if r[1] == 0.50 and r[2] == 1.5 and r[3] == 0.10][0]
rms_nom_100 = [r[0] for r in grid_results if r[1] == 1.00 and r[2] == 1.5 and r[3] == 0.10][0]
assert n_beat_kk == 44 and n_above_06 == 45 and rms_nom_050 < 0.015
print(f"  (E) 45-pt nominal grid (d in [1.0,2.0], t_vdP in [0.05,0.20], gamma in [0.1,1.0]): "
      f"{n_beat_kk}/45 beat KK-only; nominal RMS={rms_Drude:.3f} (0.30 eV), {rms_nom_050:.3f} (0.50 eV), {rms_nom_100:.3f} (1.0 eV); "
      f"T_rel(427) in [{min(r[5] for r in grid_results):.3f}, {max(r[5] for r in grid_results):.3f}] ({n_above_06}/45 > 0.06)")

# (F) Optical-model-dependent bounds on the collapsed state (427 GPa A06 / 417.5 GPa E23)
min_sig_06_15, max_sig_06_15 = 1e9, 0.0
min_sig_06_12, max_sig_06_12 = 1e9, 0.0
min_sig_06_053, max_sig_06_053 = 1e9, 0.0
min_wp_06_all, max_wp_45_all = 1e9, 0.0
min_R_fe_427, max_R_fe_427 = 1.0, 0.0
min_R_fe_417, max_R_fe_417 = 1.0, 0.0
for eps_bg in [12.0, 16.0, 20.0]:
    for gamma_eV in [0.1, 0.3, 0.5, 1.0, 2.0]:
        def f_T(sig, thr, d_m_val):
            _, Ti, _ = tmm_slab(w_grid, eps_bg + drude_eps(w_grid, sig, gamma_eV), d_m=d_m_val, n_d=2.33)
            return float(np.mean(Ti)) / Ti_ref_m - thr
        sig_15 = optimize.brentq(f_T, 1.0, 5e4, args=(0.06, 1.5e-6), xtol=1e-6)
        sig_10 = optimize.brentq(f_T, 1.0, 5e4, args=(0.06, 1.0e-6), xtol=1e-6)
        sig_20 = optimize.brentq(f_T, 1.0, 5e4, args=(0.06, 2.0e-6), xtol=1e-6)
        sig_05 = optimize.brentq(f_T, 1.0, 5e4, args=(0.06, 0.5e-6), xtol=1e-6)
        sig_30 = optimize.brentq(f_T, 1.0, 5e4, args=(0.06, 3.0e-6), xtol=1e-6)
        sig_15_02 = optimize.brentq(f_T, 1.0, 5e4, args=(0.02, 1.5e-6), xtol=1e-6)
        wp_lb06 = HBAR_EV_S * np.sqrt((sig_15 * 100.0) * (gamma_eV * E_C / HBAR_J_S) / EPS0)

        def f_R(wp_val, R_max):
            w_vis = np.array([2.0])
            eps_v = eps_bg - (wp_val**2) / (w_vis**2 + 1j * w_vis * gamma_eV)
            _, _, R = tmm_slab(w_vis, eps_v, d_m=1.5e-6, n_d=2.40)
            return float(R[0]) - R_max
        wp_ub30 = optimize.brentq(f_R, 1.0, 35.0, args=(0.30,), xtol=1e-6)
        wp_ub45 = optimize.brentq(f_R, 1.0, 35.0, args=(0.45,), xtol=1e-6)

        R_fe_427 = float(tmm_slab(np.array([2.0]), np.array([1.0 - (wp_427**2) / (4.0 + 2j * gamma_eV)]), d_m=1.5e-6, n_d=2.40)[2][0])
        R_fe_417 = float(tmm_slab(np.array([2.0]), np.array([1.0 - (wp_417**2) / (4.0 + 2j * gamma_eV)]), d_m=1.5e-6, n_d=2.40)[2][0])
        if eps_bg == 16.0:
            print(f"      [eps_bg=16, g={gamma_eV:3.1f} eV]: T<=6%/2% sig>={sig_15:4.0f}/{sig_15_02:4.0f} S/cm (wp>={wp_lb06:.2f}) | "
                  f"R<=0.30/0.45 wp<={wp_ub30:.1f}/{wp_ub45:.1f} eV | R_FE={R_fe_427:.3f}/{R_fe_417:.3f}")

        min_sig_06_15, max_sig_06_15 = min(min_sig_06_15, sig_15), max(max_sig_06_15, sig_15)
        min_sig_06_12, max_sig_06_12 = min(min_sig_06_12, sig_20), max(max_sig_06_12, sig_10)
        min_sig_06_053, max_sig_06_053 = min(min_sig_06_053, sig_30), max(max_sig_06_053, sig_05)
        min_wp_06_all, max_wp_45_all = min(min_wp_06_all, wp_lb06), max(max_wp_45_all, wp_ub45)
        min_R_fe_427, max_R_fe_427 = min(min_R_fe_427, R_fe_427), max(max_R_fe_427, R_fe_427)
        min_R_fe_417, max_R_fe_417 = min(min_R_fe_417, R_fe_417), max(max_R_fe_417, R_fe_417)

assert min_sig_06_15 > 160.0 and max_wp_45_all < 18.5 and min_R_fe_417 > 0.75
print(f"  (F) Drude+KK model estimates for collapsed state (eps_bg in [12,20], gamma in [0.1,2.0] eV):")
print(f"      Lower bound (T<=6%): d=1.5 um -> sig_DC >= {min_sig_06_15:.0f}-{max_sig_06_15:.0f} S/cm | "
      f"d in [1.0,2.0] um -> {min_sig_06_12:.0f}-{max_sig_06_12:.0f} S/cm | d in [0.5,3.0] um -> {min_sig_06_053:.0f}-{max_sig_06_053:.0f} S/cm")
print(f"      Drude plasma window (R_vis<=0.45): hbar*wp in [{min_wp_06_all:.2f}, {max_wp_45_all:.1f}] eV vs free-electron atomic "
      f"R_FE={min_R_fe_427:.3f}-{max_R_fe_427:.3f} (A06) / {min_R_fe_417:.3f}-{max_R_fe_417:.3f} (E23)")
print("  [PASS] Pillar 2 verified.\n")

# =============================================================================
# PILLAR 3: Anharmonic Isotope-Shift & Volume-Collapse Audit (Solid H2 vs D2)
#   Monacelli et al. 2021 (arXiv:1912.05514, tb09.pdf) & 2023 (arXiv:2202.05740)
#   Loubeyre et al. 2022 (PRL 129, 035501; summarized in Bonitz et al. 2024 arXiv:2405.10627)
# =============================================================================
print("=" * 78)
print("PILLAR 3: ANHARMONIC ISOTOPE-SHIFT & VOLUME-COLLAPSE AUDIT (SOLID H2 vs D2)")
print("=" * 78)

Eg_stat_raw, Eg_D_raw, Eg_H_raw = 5.025, 2.773, 1.462
dZPM_H_raw, dZPM_D_raw, dEg_DH_raw = Eg_stat_raw - Eg_H_raw, Eg_stat_raw - Eg_D_raw, Eg_D_raw - Eg_H_raw
alpha_raw = -np.log(dZPM_D_raw / dZPM_H_raw) / np.log(2.0)

Eg_stat_355, Eg_D_355, Eg_H_355 = 4.972, 2.707, 1.462
dZPM_H_355, dZPM_D_355, dEg_DH_355 = Eg_stat_355 - Eg_H_355, Eg_stat_355 - Eg_D_355, Eg_D_355 - Eg_H_355
alpha_355 = -np.log(dZPM_D_355 / dZPM_H_355) / np.log(2.0)

dEg_DH_exp = 0.45  # eV (corresponding to ~1.5 eV harmonic ZPM extrapolation cited in Bonitz 2024)
dZPM_H_harm = dEg_DH_exp / (1.0 - 2.0**(-0.5))
dZPM_H_anharm_raw = dEg_DH_exp / (1.0 - 2.0**(-alpha_raw))
dZPM_H_anharm_355 = dEg_DH_exp / (1.0 - 2.0**(-alpha_355))
wl_overest_raw = dEg_DH_raw / dEg_DH_exp
wl_overest_355 = dEg_DH_355 / dEg_DH_exp
E_vib_425 = (4814.0 - 2.48 * 425.0) * CM1_TO_EV

assert 0.62 < alpha_355 < 0.65 and 0.65 < alpha_raw < 0.67 and abs(dZPM_H_harm - 1.536) < 0.005

V_atom_425 = (V_mol_from_P(425.0) * 1e24) / (2.0 * NA)
V_atom_577 = (V_mol_from_P(577.0) * 1e24) / (2.0 * NA)
dH_dP_III_VI = 0.04154   # meV/(atom GPa) from Monacelli 2023 FullPD.pdf
dH_dP_VI_at = 0.15493    # meV/(atom GPa)
dV_III_VI = dH_dP_III_VI * 1e-3 / GPA_A3_TO_EV
dV_VI_at = dH_dP_VI_at * 1e-3 / GPA_A3_TO_EV
vol_ratio = dV_VI_at / dV_III_VI
pct_III_VI = 100.0 * dV_III_VI / V_atom_425
pct_VI_at = 100.0 * dV_VI_at / V_atom_577
assert abs(pct_III_VI - 0.50) < 0.03 and abs(pct_VI_at - 2.18) < 0.05 and abs(vol_ratio - 3.73) < 0.05

print(f"  Monacelli 2021 (tb09.pdf d): raw dEg={dEg_DH_raw:.3f} eV (alpha={alpha_raw:.4f}, {wl_overest_raw:.2f}x); "
      f"const-P 355 GPa dEg={dEg_DH_355:.3f} eV (alpha={alpha_355:.4f}, {wl_overest_355:.2f}x)")
print(f"  ZPM bounds from dEg=0.45 eV (~1.5 eV harmonic in Bonitz 2024): harmonic<={dZPM_H_harm:.3f} eV, anharmonic={dZPM_H_anharm_raw:.3f}-{dZPM_H_anharm_355:.3f} eV; hbar*w_vib(425)={E_vib_425:.3f} eV")
print(f"  Monacelli 2023 volume jumps: III->VI |dV|={dV_III_VI:.5f} A^3/at ({pct_III_VI:.2f}%) vs VI->Cs-IV |dV|={dV_VI_at:.5f} A^3/at ({pct_VI_at:.2f}%, {vol_ratio:.2f}x larger)")
print("  [PASS] Pillar 3 verified.\n")

# =============================================================================
# PILLAR 4: Fluid-Hydrogen Finite-Size Extrapolation Sensitivity & Table S3
#           Isothermal V*dP Audit of arXiv:2611.25178
#   Note: 2100 K lies +0.56 sigma inside 2095 +- 9 K (NOT a contradiction);
#         4-pt linear WLS p-value straddles 0.05 across exponent sets & error
#         bars read from critical_point.pdf -> presented strictly as an
#         extrapolation sensitivity analysis!
# =============================================================================
print("=" * 78)
print("PILLAR 4: FLUID-HYDROGEN FSS EXTRAPOLATION SENSITIVITY & V*dP AUDIT (2611.25178)")
print("=" * 78)

# Vector-extracted plotted points & error bars from critical_point.pdf Fig. 5(b,c)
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

# Check 2100 K vs published 2095 +- 9 K (and plotted 2095.22 +- 9.63 K)
z_2100_tab3 = (2100.0 - 2095.0) / 9.0
z_2100_fig5 = (2100.0 - 2095.22) / 9.63
assert abs(z_2100_tab3 - 0.556) < 0.01 and abs(z_2100_fig5 - 0.496) < 0.01
print(f"  2100 K vs Table 3 (2095 +- 9 K): +5.0 K = +{z_2100_tab3:.2f} sigma (vs plotted 2095.22+-9.63 K: +{z_2100_fig5:.2f} sigma) -> NOT a contradiction.")


def wls_fit(X, y, sigma):
    """Exact WLS with propagated covariance (absolute_sigma=True), chi2, dof, and p-value."""
    W = np.diag(1.0 / sigma**2)
    cov = np.linalg.inv(X.T @ W @ X)
    beta = cov @ (X.T @ W @ y)
    resid = y - X @ beta
    chi2 = float(np.sum((resid / sigma)**2))
    dof = len(y) - X.shape[1]
    pval = float(stats.chi2.sf(chi2, dof)) if dof > 0 else float("nan")
    se_stat = np.sqrt(np.diag(cov))
    return beta, se_stat, chi2, dof, pval, resid


wls_summary = {}
for label, p_exp, nu_val in [
    ("Wilding (theta=0.54, nu=0.629)", (0.54 + 1.0) / 0.629, 0.629),
    ("Bootstrap (omega=0.82968, nu=0.629971)", 0.82968 + 1.0 / 0.629971, 0.629971),
]:
    x4 = N_m29**(-p_exp / 3.0)
    b4, se4, c4, d4, p4, r4 = wls_fit(np.column_stack([np.ones(4), x4]), T_m29, s_m29)
    b3, se3, c3, d3, p3, r3 = wls_fit(np.column_stack([np.ones(3), x4[1:]]), T_m29[1:], s_m29[1:])
    x_2nu = N_m29**(-2.0 / (3.0 * nu_val))
    b_sub1, se_sub1, c_sub1, _, p_sub1, _ = wls_fit(np.column_stack([np.ones(4), x4, x_2nu]), T_m29, s_m29)
    p_2om = 1.0 / nu_val + 2.0 * (p_exp - 1.0 / nu_val)
    x_2om = N_m29**(-p_2om / 3.0)
    b_sub2, se_sub2, c_sub2, _, p_sub2, _ = wls_fit(np.column_stack([np.ones(4), x4, x_2om]), T_m29, s_m29)
    b_sub3, se_sub3, c_sub3, _, p_sub3, _ = wls_fit(np.column_stack([np.ones(4), x4, x4**2]), T_m29, s_m29)
    Pc3 = float(stats.linregress(x4[1:], Pc_m29[1:]).intercept)

    xd = N_d25**(-p_exp / 3.0)
    bd3, sed3, cd3, _, pd3, rd3 = wls_fit(np.column_stack([np.ones(3), xd]), T_d25, s_d25)
    slope_d2 = (T_d25[2] - T_d25[1]) / (xd[2] - xd[1])
    Tc_d2 = float(T_d25[2] - slope_d2 * xd[2])
    se_d2 = float(math.hypot((-xd[2] / (xd[2] - xd[1])) * s_d25[1], (xd[1] / (xd[2] - xd[1])) * s_d25[2]))

    wls_summary[label] = (b4[0], se4[0], c4, p4, b3[0], se3[0], c3, p3, b_sub1[0], se_sub1[0], c_sub1, b_sub3[0], se_sub3[0], bd3[0], Tc_d2)
    print(f"  [{label}, p_lead={p_exp:.4f}]:")
    print(f"    (i)   4-pt linear WLS (dof=2): Tc={b4[0]:.2f}+-{se4[0]:.2f} K | chi2={c4:.2f}, p={p4:.4f} | resid={np.round(r4,1)}")
    print(f"    (ii)  3-pt N>=576 WLS (dof=1): Tc={b3[0]:.2f}+-{se3[0]:.2f} K | chi2={c3:.3f}, p={p3:.4f} | Pc={Pc3:.2f} GPa")
    print(f"    (iii) 4-pt + subleading (dof=1): +L^(-2/nu)={b_sub1[0]:.1f}+-{se_sub1[0]:.1f} (chi2={c_sub1:.3f}, dchi2={c4-c_sub1:.2f}), "
          f"+L^(-(1/nu+2om))={b_sub2[0]:.1f}+-{se_sub2[0]:.1f} (chi2={c_sub2:.3f}), +x^2={b_sub3[0]:.1f}+-{se_sub3[0]:.1f} (chi2={c_sub3:.3f}, dchi2={c4-c_sub3:.2f})")
    print(f"    D2508 3-pt WLS={bd3[0]:.2f}+-{sed3[0]:.2f} K (chi2={cd3:.2f}, p={pd3:.4f}) | 2-pt(576,1200)={Tc_d2:.2f}+-{se_d2:.2f} K ({Tc_d2-bd3[0]:+.1f} K)")

w_res = wls_summary["Wilding (theta=0.54, nu=0.629)"]
b_res = wls_summary["Bootstrap (omega=0.82968, nu=0.629971)"]
assert abs(w_res[0] - 2095.22) < 0.05 and abs(w_res[3] - 0.0460) < 0.001
assert abs(b_res[3] - 0.0542) < 0.001 and b_res[3] > 0.05  # Explicitly verify p > 0.05 under bootstrap!

# Sensitivity of 4-pt linear fit across theta = 0.54 +- 0.05 and figure-read error-bar perturbations
print("  Sensitivity of 4-pt linear WLS goodness-of-fit to exponent theta & figure-read error bars:")
tc_th4, tc_th3 = [], []
for th in [0.49, 0.54, 0.59]:
    x_th = N_m29**(-((th + 1.0) / 0.629) / 3.0)
    bt, set_, c2t, _, pt, _ = wls_fit(np.column_stack([np.ones(4), x_th]), T_m29, s_m29)
    bt3, _, _, _, _, _ = wls_fit(np.column_stack([np.ones(3), x_th[1:]]), T_m29[1:], s_m29[1:])
    tc_th4.append(float(bt[0]))
    tc_th3.append(float(bt3[0]))
    print(f"    theta={th:.2f}: 4-pt Tc={bt[0]:.2f}+-{set_[0]:.2f} K (chi2={c2t:.2f}, p={pt:.4f}) | 3-pt N>=576 Tc={bt3[0]:.2f} K")
dT_theta_half = 0.5 * (tc_th4[0] - tc_th4[2])
se_comb_tab3 = math.hypot(w_res[1], dT_theta_half)
assert abs(se_comb_tab3 - 8.84) < 0.1
print(f"    Combined WLS stat (+-{w_res[1]:.2f} K) + theta=0.54+-0.05 (+-{dT_theta_half:.2f} K) = +-{se_comb_tab3:.2f} K (~Table 3 +-9 K)")

x_w4 = N_m29**(-((0.54 + 1.0) / 0.629) / 3.0)
x_b4 = N_m29**(-(0.82968 + 1.0 / 0.629971) / 3.0)
for sc in [1.0, 1.1, 1.2]:
    _, _, cw, _, pw, _ = wls_fit(np.column_stack([np.ones(4), x_w4]), T_m29, s_m29 * sc)
    _, _, cb, _, pb, _ = wls_fit(np.column_stack([np.ones(4), x_b4]), T_m29, s_m29 * sc)
    print(f"    Figure error-bar scale {sc:.1f}x: Wilding chi2={cw:.2f} (p={pw:.4f}) | Bootstrap chi2={cb:.2f} (p={pb:.4f})")
s_mod1200 = s_m29.copy()
s_mod1200[2] = 4.5
bw12, _, cw12, _, pw12, _ = wls_fit(np.column_stack([np.ones(4), x_w4]), T_m29, s_mod1200)
bb12, _, cb12, _, pb12, _ = wls_fit(np.column_stack([np.ones(4), x_b4]), T_m29, s_mod1200)
assert pw12 > 0.05 and pb12 > 0.05
print(f"    Relaxing s(1200) from 3.52 -> 4.50 K: Wilding Tc={bw12[0]:.2f} K (p={pw12:.4f}) | Bootstrap Tc={bb12[0]:.2f} K (p={pb12:.4f}) (both > 0.05)")

# M29 Quantum H 2-point extrapolation & propagated error bar audit
p_wild = (0.54 + 1.0) / 0.629
xq = N_m29_q**(-p_wild / 3.0)
slope_q = (T_m29_q[1] - T_m29_q[0]) / (xq[1] - xq[0])
Tc_q_2pt = float(T_m29_q[0] - slope_q * xq[0])
se_q_2pt = float(math.hypot((-xq[1] / (xq[0] - xq[1])) * s_m29_q[0], (xq[0] / (xq[0] - xq[1])) * s_m29_q[1]))
Tc_c_360_576 = float(T_m29[0] - ((T_m29[1] - T_m29[0]) / (xq[1] - xq[0])) * xq[0])
x3_w = N_m29[1:]**(-p_wild / 3.0)
b3_w, _, _, _, _, _ = wls_fit(np.column_stack([np.ones(3), x3_w]), T_m29[1:], s_m29[1:])
cov3_w = np.linalg.inv(np.column_stack([np.ones(3), x3_w]).T @ np.diag(1.0 / s_m29[1:]**2) @ np.column_stack([np.ones(3), x3_w]))
Tc_q_asymp_slope = float(T_m29_q[1] - b3_w[1] * xq[1])
se_q_asymp_slope = float(math.hypot(s_m29_q[1], xq[1] * math.sqrt(cov3_w[1, 1])))
assert abs(Tc_q_2pt - 2031.2) < 0.2 and abs(se_q_2pt - 69.5) < 0.5
print(f"  M29 Quantum H 2-pt (N=360,576) audit: Tc={Tc_q_2pt:.2f} +- {se_q_2pt:.1f} K (unconstrained 2-pt vs quoted +-20 K); "
      f"classical N>=576 slope transfer -> {Tc_q_asymp_slope:.1f} +- {se_q_asymp_slope:.1f} K")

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
print("  Table S3 Clausius-Clapeyron + V*dP audit (Fig. S5 1800 K P rises 184.0->184.9-185.0 GPa):")
for i in range(4):
    print(f"    T={T_s3[i]:.0f} K: Q_CC={Q_CC_s3[i]:.4f} eV, Q_S3={Q_s3[i]:.4f} eV (excess {excess_pct[i]:+.1f}%, dP_eff={dP_eff_s3[i]:.2f} GPa)")

# 3D Ising order-parameter scaling on finite-N=2592 Table S3 values (1800, 2000, 2100 K)
BETA_ISING = 0.326419
Tc_ising_list = []
for name, vals in [("drho (A^-3)", drho_s3[1:]), ("Q_CC (eV)", Q_CC_s3[1:]),
                   ("Q_S3 (eV)", Q_s3[1:]), ("T*dS2 (eV)", TdS2_s3[1:])]:
    popt, pcov = optimize.curve_fit(lambda T, B, Tc: B * (1.0 - T / Tc)**BETA_ISING, T_s3[1:], vals, p0=[vals[0] * 2.0, 2130.0])
    Tc_ising_list.append(float(popt[1]))
    print(f"    3D Ising finite-N=2592 fit [{name:11s}]: Tc = {popt[1]:.1f} +- {np.sqrt(pcov[1, 1]):.1f} K")
assert min(Tc_ising_list) > 2125.0 and max(Tc_ising_list) < 2145.0
print("  [PASS] Pillar 4 verified.\n")

# =============================================================================
# PILLAR 5: 3-Phase Clausius-Clapeyron Closure & 2x2 Triple-Point Jacobian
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

T_llpt_H = np.array([1600.0, 1700.0, 1800.0, 2000.0])
P_llpt_H = np.array([174.5, 167.9, 161.1, 149.1])
poly_llpt_H = np.polyfit(T_llpt_H, P_llpt_H, 2)
dP_dT_llpt_H = float(np.polyval(np.polyder(poly_llpt_H), T3_H))
s_MLAL = 1.0 / dP_dT_llpt_H

rho_ML_H = 0.5080 - 0.0242 / 2.0
rho_AL_H = 0.5080 + 0.0242 / 2.0
dV_AL_ML = 1.0 / rho_AL_H - 1.0 / rho_ML_H
dS_AL_ML_kB = (dV_AL_ML * GPA_A3_TO_EV / KB_EV_K) / s_MLAL

dV_ML_S = dV_AL_ML * (s_SAL_tab / s_MLAL - 1.0) / (1.0 - s_SAL_tab / s_SML)
dS_ML_S_kB = (dV_ML_S * GPA_A3_TO_EV / KB_EV_K) / s_SML

dS_ML_S_G25_kB = 10000.0 / (2.0 * R_GAS * 1548.0)  # 0.3885 k_B/atom
dV_ML_S_G25 = dS_ML_S_G25_kB * KB_EV_K * s_SML / GPA_A3_TO_EV
s_SAL_from_G25 = (dV_ML_S_G25 + dV_AL_ML) / ((dS_ML_S_G25_kB + dS_AL_ML_kB) * KB_EV_K / GPA_A3_TO_EV)
assert abs(s_SAL_from_G25 - s_SAL_tab) / abs(s_SAL_tab) < 0.06

dS1, dV1 = dS_ML_S_kB * KB_EV_K, dV_ML_S * GPA_A3_TO_EV
dS2, dV2 = dS_AL_ML_kB * KB_EV_K, dV_AL_ML * GPA_A3_TO_EV
J_inv = np.linalg.inv(np.array([[-dS1, dV1], [-dS2, dV2]]))
S_mat = np.array([[J_inv[0, 0] * 1e-3, -J_inv[0, 1] * 1e-3],
                  [J_inv[1, 0] * 1e-3, -J_inv[1, 1] * 1e-3]])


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

dS1_g, dV1_g = dS_ML_S_G25_kB * KB_EV_K, dV_ML_S_G25 * GPA_A3_TO_EV
J_inv_g = np.linalg.inv(np.array([[-dS1_g, dV1_g], [-dS2, dV2]]))
S_mat_g = np.array([[J_inv_g[0, 0] * 1e-3, -J_inv_g[0, 1] * 1e-3],
                    [J_inv_g[1, 0] * 1e-3, -J_inv_g[1, 1] * 1e-3]])

du_H = np.linalg.solve(S_mat, np.array([1558.0 - 1678.0, 186.0 - 169.4]))
du_C = np.linalg.solve(S_mat, np.array([1673.0 - 1805.0, 204.0 - 184.0]))
du_submerge_raw = (2031.0 - 1678.0) / S_mat[0, 0]
du_submerge_g25 = (2031.0 - 1678.0) / S_mat_g[0, 0]
du_submerge_fss = (Tc_q_asymp_slope - 1678.0) / S_mat[0, 0]
du_luo_600K = 600.0 / abs(S_mat[0, 0])
du_luo_constP = dS1 * 600.0 * 1e3
assert abs(S_mat[0, 0] - (-26.11)) < 0.1 and abs(du_H[0] - 5.53) < 0.1

print(f"  Slopes at M29 H triple point (1678 K, 169.4 GPa): S-ML={s_SML:+.3f}, ML-AL={s_MLAL:+.3f}, S-AL={s_SAL_tab:+.3f} K/GPa (G25 check: {s_SAL_from_G25:+.3f}, {100*abs(s_SAL_from_G25-s_SAL_tab)/abs(s_SAL_tab):.1f}%)")
print(f"  2x2 Jacobian: dT3/du(S-ML)={S_mat[0,0]:+.2f}/{S_mat_g[0,0]:+.2f} K/meV, dP3/du(S-ML)={S_mat[1,0]:+.3f}/{S_mat_g[1,0]:+.3f} GPa/meV")
print(f"                dT3/du(AL-ML)={S_mat[0,1]:+.2f}/{S_mat_g[0,1]:+.2f} K/meV, dP3/du(AL-ML)={S_mat[1,1]:+.3f}/{S_mat_g[1,1]:+.3f} GPa/meV")
print(f"  Implied D2508-M29 bias: H du(S-ML)={du_H[0]:+.2f}, du(AL-ML)={du_H[1]:+.2f} meV/at (clas: {du_C[0]:+.2f}, {du_C[1]:+.2f})")
print(f"  LLPT-submersion threshold: {du_submerge_raw:+.2f} to {du_submerge_g25:+.2f} meV/at [or {du_submerge_fss:+.2f} if Tc^H={Tc_q_asymp_slope:.0f} K]; Luo 600 K gap: {du_luo_constP:.1f}-{du_luo_600K:.1f} meV/at")

nif_P = np.array([194.0, 204.0, 209.0, 221.0])
nif_T = np.array([1640.0, 1450.0, 1130.0, 1080.0])
nif_Terr = np.array([250.0, 260.0, 170.0, 240.0])
print("  NIF Deuterium (Celliers 2018) vs M29 Table S2 Deuterium melting curve:")
for p, t, te in zip(nif_P, nif_T, nif_Terr):
    tm_D = T_quad(p, 3296.22, -11.769, 0.0164)
    print(f"    P={p:5.1f} GPa: T_NIF={t:5.0f}+-{te:3.0f} K | Tm_D={tm_D:6.1f} K | T_NIF-Tm_D={t-tm_D:+6.1f} K ({(t-tm_D)/te:+.2f} sigma)")
print("  [PASS] Pillar 5 verified.\n")

# =============================================================================
# PILLAR 6: Bernoulli-Cumulant Mass Scaling, Unreported Deuterium Endpoints,
#           and Two-Stage Free-Energy Decomposition of Zaghoo (2018)
# =============================================================================
print("=" * 78)
print("PILLAR 6: BERNOULLI MASS SCALING, D ENDPOINTS & ZAGHOO (2018) ENERGY AUDIT")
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


r_tabS1 = [
    (1507.6 - 1494.0) / (1507.6 - 1481.0),
    (1650.2 - 1626.0) / (1650.2 - 1606.0),
    (1720.2 - 1597.0) / (1720.2 - 1480.0),
    (1613.8 - 1478.0) / (1613.8 - 1350.0),
]
r_figS7 = [
    (193.32 - 180.60) / (193.32 - 168.15),
    (184.09 - 171.56) / (184.09 - 161.39),
    (168.19 - 159.35) / (168.19 - 149.12),
]
assert all(0.50 < r < 0.56 for r in r_tabS1) and 0.49 < np.mean(r_figS7) < 0.53
print(f"  Bernoulli r_(D/H) at 1500-2500 K: {r_DH_exact(1500):.4f}-{r_DH_exact(2500):.4f} (80 K: {r_DH_exact(80):.4f}); "
      f"Table S1 mean={np.mean(r_tabS1):.4f}, Fig S7 mean={np.mean(r_figS7):.4f}")


def pred_D(Xc, Xh, r_nom):
    val = Xc - r_nom * (Xc - Xh)
    lo = min(Xc - 0.50 * (Xc - Xh), Xc - 0.56 * (Xc - Xh))
    hi = max(Xc - 0.50 * (Xc - Xh), Xc - 0.56 * (Xc - Xh))
    return val, lo, hi


r_m29_c, r_d25_c, r_d25_3 = r_DH_exact(2060.0), r_DH_exact(2474.0), r_DH_exact(1615.0)
dT_fss_boot = b_res[4] - 2095.22
TcD_m29_raw, PcD_m29_raw = pred_D(2095.0, 2031.0, r_m29_c), pred_D(160.0, 145.0, r_m29_c)
TcD_m29_fss, PcD_m29_fss = pred_D(2095.0 + dT_fss_boot, 2031.0 + dT_fss_boot, r_m29_c), pred_D(159.3, 144.3, r_m29_c)
TcD_d25, PcD_d25 = pred_D(2478.0, 2470.0, r_d25_c), pred_D(143.0, 127.0, r_d25_c)
T3D_d25, P3D_d25 = pred_D(1673.0, 1558.0, r_d25_3), pred_D(204.0, 186.0, r_d25_3)

print(f"  M29 D critical point (raw Table 3 base): Tc={TcD_m29_raw[0]:.1f} K [{TcD_m29_raw[1]:.1f},{TcD_m29_raw[2]:.1f}], Pc={PcD_m29_raw[0]:.1f} GPa [{PcD_m29_raw[1]:.1f},{PcD_m29_raw[2]:.1f}]")
print(f"  M29 D critical point (+{dT_fss_boot:.1f} K FSS):   Tc={TcD_m29_fss[0]:.1f} K [{TcD_m29_fss[1]:.1f},{TcD_m29_fss[2]:.1f}], Pc={PcD_m29_fss[0]:.1f} GPa [{PcD_m29_fss[1]:.1f},{PcD_m29_fss[2]:.1f}]")
print(f"  D2508 D critical point:                  Tc={TcD_d25[0]:.1f} K [{TcD_d25[1]:.1f},{TcD_d25[2]:.1f}], Pc={PcD_d25[0]:.1f} GPa [{PcD_d25[1]:.1f},{PcD_d25[2]:.1f}]")
print(f"  D2508 D triple point (blank in Table 3): T3={T3D_d25[0]:.1f} K [{T3D_d25[1]:.1f},{T3D_d25[2]:.1f}], P3={P3D_d25[0]:.1f} GPa [{P3D_d25[1]:.1f},{P3D_d25[2]:.1f}]")

# Zaghoo (2018) ~700 K fluid isotope-shift two-stage energy audit at 1700 K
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
print(f"  Zaghoo (2018) audit (1700 K): dP_eq={dP_DH_1700:.2f} GPa -> dT_eq={dT_eq_1700:.1f} K (~3.8x smaller than ~700 K)")
print(f"    Free-energy stages: T=0 ZPE {dF_iso_T0_meV:.2f} -> T=1700 K harmonic {dF_iso_1700_meV:.2f} ({100*thermal_red_frac:.1f}% thermal) -> "
      f"QMC-MLIP eq {dF_eq_meV:.2f} meV/at ({100*atomic_cancel_frac:.1f}% atomic cancellation; {100*total_cancel_frac:.1f}% combined)")
print("  [PASS] Pillar 6 verified.\n")

elapsed = time.perf_counter() - t0
print("=" * 78)
print(f"ALL 6 PILLARS & SENSITIVITY CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
sys.exit(0)
