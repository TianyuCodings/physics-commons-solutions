#!/usr/bin/env python3
"""
Verification script for PC-007014:
Accurate determination of the scalar Stark transition polarizability (alpha)
of the 6s 2S_1/2 -> 7s 2S_1/2 transition in 133Cs.

Dependencies: Python 3 stdlib + numpy + scipy only. No network access.
Exits 0 iff all numerical assertions and cross-checks pass.
"""

import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import math
import numpy as np
from scipy.optimize import least_squares
from scipy.stats import chi2

# =============================================================================
# 0. EXACT PHYSICAL CONSTANTS (CODATA 2018) & 133Cs NIST LEVEL ENERGIES
# =============================================================================
HARTREE_CM = 219474.63136320        # 1 E_h in cm^-1
ALPHA_FS = 1.0 / 137.035999084      # fine-structure constant
C_AU = 1.0 / ALPHA_FS               # speed of light in a.u.
AU_TIME_NS = 2.4188843265857e-8     # 1 a.u. of time in ns
BOHR_ANG = 0.529177210903           # a_0 in Angstrom
BOHR3_ANG3 = BOHR_ANG ** 3
# Static polarizability conversion: (4 pi eps0 a0^3 / h) in Hz/(V/cm)^2
# 1 a.u. = 1.64877727436e-41 C m^2 / V; h = 6.62607015e-34 J s
POL_AU_TO_HZ_VCM2 = (1.64877727436e-41 / 6.62607015e-34) * 1.0e4
# Note: 1 / (2 * POL_AU_TO_HZ_VCM2) * 2 = 4018.7782 (V/cm)^2 / Hz (matches Toh thesis App. B!)
HZ_VCM2_TO_AU = 1.0 / POL_AU_TO_HZ_VCM2

# NIST ASD energy levels of 133Cs relative to 6s 2S_1/2 (cm^-1)
E_CM = {
    "6s":    0.0,
    "7s":    18535.5286,
    "8s":    24317.1494,
    "6p1/2": 11178.26816,
    "6p3/2": 11732.30710,
    "7p1/2": 21765.348,
    "7p3/2": 21946.397,
    "8p1/2": 25708.835,
    "8p3/2": 25791.508,
    "9p1/2": 27636.997,
    "9p3/2": 27681.678,
    "10p1/2": 28726.812,
    "10p3/2": 28753.677,
    "11p1/2": 29403.423,
    "11p3/2": 29420.824,
    "12p1/2": 29852.68,
    "12p3/2": 29864.54,
    "5d3/2": 14499.2568,
    "5d5/2": 14596.8423,
    "6d3/2": 22588.821,
    "6d5/2": 22631.686,
}
E = {k: v / HARTREE_CM for k, v in E_CM.items()}


def ab_coeffs(n, j_str):
    """
    Exact coefficients (a_c, b_c) such that the intermediate np_J contribution to
    (alpha, beta) is (a_c, b_c) * |<7s||r||np_J>| * |<np_J||r||6s>|, using the
    standard sign convention of Toh+2019 (1905.02768) / Tran Tan+2023 (2306.09573):
      alpha = (1/6) sum_n [ <7s||r||np1/2><np1/2||r||6s> (1/(E7s-Enp1/2)+1/(E6s-Enp1/2))
                          - <7s||r||np3/2><np3/2||r||6s> (1/(E7s-Enp3/2)+1/(E6s-Enp3/2)) ]
      beta  = (1/6) sum_n [ <7s||r||np1/2><np1/2||r||6s> (1/(E7s-Enp1/2)-1/(E6s-Enp1/2))
                      + (1/2)<7s||r||np3/2><np3/2||r||6s> (1/(E7s-Enp3/2)-1/(E6s-Enp3/2)) ]
    Signs of reduced matrix elements:
      <7s||r||6pJ> < 0, <7s||r||npJ> > 0 (n>=7);
      <np1/2||r||6s> > 0, <np3/2||r||6s> < 0 (all n>=6).
    """
    key = f"{n}p{j_str}"
    dE7 = E["7s"] - E[key]
    dE6 = E["6s"] - E[key]
    S = 1.0 / dE7 + 1.0 / dE6
    D = 1.0 / dE7 - 1.0 / dE6
    if n == 6:
        prod_sign = -1.0 if j_str == "1/2" else +1.0
    else:
        prod_sign = +1.0 if j_str == "1/2" else -1.0
    if j_str == "1/2":
        ac = (1.0 / 6.0) * prod_sign * S
        bc = (1.0 / 6.0) * prod_sign * D
    else:
        ac = -(1.0 / 6.0) * prod_sign * S
        bc = +(1.0 / 12.0) * prod_sign * D
    return ac, bc


def K_decay_ns(up_state, lo_state, j_up):
    """Spontaneous E1 decay rate coefficient K (ns^-1 a_0^-2): Gamma = K * d^2."""
    w = E[up_state] - E[lo_state]
    return (4.0 / 3.0) * ((w / C_AU) ** 3) / (2.0 * j_up + 1.0) / AU_TIME_NS


# Exact static scalar polarizability coefficients for 6s and 7s:
# alpha_0(ns) = (1/3) sum_k |<k||r||ns>|^2 / (E_k - E_ns) + alpha_core + alpha_vc(ns)
C61_6S = 1.0 / (3.0 * (E["6p1/2"] - E["6s"]))
C63_6S = 1.0 / (3.0 * (E["6p3/2"] - E["6s"]))
C71_6S = 1.0 / (3.0 * (E["7p1/2"] - E["6s"]))
C73_6S = 1.0 / (3.0 * (E["7p3/2"] - E["6s"]))

C61_7S = 1.0 / (3.0 * (E["6p1/2"] - E["7s"]))
C63_7S = 1.0 / (3.0 * (E["6p3/2"] - E["7s"]))
C71_7S = 1.0 / (3.0 * (E["7p1/2"] - E["7s"]))
C73_7S = 1.0 / (3.0 * (E["7p3/2"] - E["7s"]))

# Exact n = 8..12 matrix elements from Tran Tan & Derevianko (2023, 2303.03721 Tables 4-7):
# tuple: ((6s-np1/2, err), (6s-np3/2, err), (7s-np1/2, err), (7s-np3/2, err))
TAN_8_12 = {
    8:  ((0.0753,  0.0010),  (0.2097,  0.0010),  (0.9263,  0.0028),  (1.6355,  0.0025)),
    9:  ((0.03077, 0.00061), (0.11332, 0.00072), (0.3414,  0.0014),  (0.6703,  0.0014)),
    10: ((0.01529, 0.00042), (0.07297, 0.00041), (0.18475, 0.00088), (0.38755, 0.00073)),
    11: ((0.00875, 0.00038), (0.05256, 0.00047), (0.12002, 0.00074), (0.26346, 0.00081)),
    12: ((0.00524, 0.00027), (0.04014, 0.00038), (0.08583, 0.00052), (0.19519, 0.00063)),
}
A_8_12 = sum(
    ab_coeffs(n, "1/2")[0] * v[0][0] * v[2][0] + ab_coeffs(n, "3/2")[0] * v[1][0] * v[3][0]
    for n, v in TAN_8_12.items()
)
B_8_12 = sum(
    ab_coeffs(n, "1/2")[1] * v[0][0] * v[2][0] + ab_coeffs(n, "3/2")[1] * v[1][0] * v[3][0]
    for n, v in TAN_8_12.items()
)
EA_8_12 = np.sqrt(sum(
    (ab_coeffs(n, "1/2")[0] * v[0][0] * v[2][0] * np.hypot(v[0][1]/v[0][0], v[2][1]/v[2][0]))**2 +
    (ab_coeffs(n, "3/2")[0] * v[1][0] * v[3][0] * np.hypot(v[1][1]/v[1][0], v[3][1]/v[3][0]))**2
    for n, v in TAN_8_12.items()
))
EB_8_12 = np.sqrt(sum(
    (ab_coeffs(n, "1/2")[1] * v[0][0] * v[2][0] * np.hypot(v[0][1]/v[0][0], v[2][1]/v[2][0]))**2 +
    (ab_coeffs(n, "3/2")[1] * v[1][0] * v[3][0] * np.hypot(v[1][1]/v[1][0], v[3][1]/v[3][0]))**2
    for n, v in TAN_8_12.items()
))
# Core-valence (+0.40(10), +0.003(1)) & tail n>12 (-0.32(9), +0.024(18)) from Tran Tan+2023 (2306.09573 Table 2):
A_REST = A_8_12 + 0.40 - 0.32
EA_REST = np.sqrt(EA_8_12**2 + 0.10**2 + 0.09**2)
B_REST = B_8_12 + 0.003 + 0.024
EB_REST = np.sqrt(EB_8_12**2 + 0.001**2 + 0.018**2)

# Direct 6p_J lifetime weighted averages (Patterson+2015, Young+1994, Rafac+1999; Sell+2011 superseded):
_t6p3_vals = np.array([30.462, 30.41, 30.57])
_t6p3_errs = np.array([0.046,  0.10,  0.07])
TAU_6P3_DIR = float(np.sum(_t6p3_vals / _t6p3_errs**2) / np.sum(1.0 / _t6p3_errs**2))
ETAU_6P3_DIR = float(1.0 / np.sqrt(np.sum(1.0 / _t6p3_errs**2)))
_t6p1_vals = np.array([34.75, 35.07])
_t6p1_errs = np.array([0.07,  0.10])
TAU_6P1_DIR = float(np.sum(_t6p1_vals / _t6p1_errs**2) / np.sum(1.0 / _t6p1_errs**2))
ETAU_6P1_DIR = float(1.0 / np.sqrt(np.sum(1.0 / _t6p1_errs**2)))

# Exact n >= 8 valence contributions to alpha_0(7s) and alpha_0(6s) using Tran Tan+2023 (2303.03721):
A7S_8_12 = sum(
    (v[2][0]**2) / (3.0 * (E[f"{n}p1/2"] - E["7s"])) +
    (v[3][0]**2) / (3.0 * (E[f"{n}p3/2"] - E["7s"]))
    for n, v in TAN_8_12.items()
)
# n=13,14 + tail n>14 from Quirk Thesis Table 5.3: (0.03+0.02) + (0.16+0.10) + (0.02+0.10) = 0.43 a_0^3
A7S_GE8 = A7S_8_12 + 0.43
EA7S_GE8 = 0.25  # conservative theory error on n>=8 in alpha_0(7s) (Quirk T5.3 has 0.17)

A6S_8_12 = sum(
    (v[0][0]**2) / (3.0 * (E[f"{n}p1/2"] - E["6s"])) +
    (v[1][0]**2) / (3.0 * (E[f"{n}p3/2"] - E["6s"]))
    for n, v in TAN_8_12.items()
)
A6S_GE8 = A6S_8_12 + 0.16  # n>12 tail = 0.16(16) from Ratkata+2021 Table II (2110.00043)
EA6S_GE8 = 0.08            # static n>=8 uncertainty for 6s (static tail ~0.08, half of 880nm 0.16)

# =============================================================================
# SECTION 1: REPRODUCTION OF THE THREE PUBLISHED EVALUATIONS OF ALPHA
# =============================================================================
print("=" * 88)
print("SECTION 1: EXACT REPRODUCTION OF PUBLISHED ALPHA EVALUATIONS (2019, 2023, 2025)")
print("=" * 88)

AC61, BC61 = ab_coeffs(6, "1/2")
AC63, BC63 = ab_coeffs(6, "3/2")
AC71, BC71 = ab_coeffs(7, "1/2")
AC73, BC73 = ab_coeffs(7, "3/2")


def eval_ab(d61, d63, d761, d763, d771, d773, d671, d673, a_r, b_r):
    a = AC61*d61*d761 + AC63*d63*d763 + AC71*d671*d771 + AC73*d673*d773 + a_r
    b = BC61*d61*d761 + BC63*d63*d763 + BC71*d671*d771 + BC73*d673*d773 + b_r
    return a, b


# 1a. Toh et al. (2019, PRL 123, 073002; 1905.02768 & Toh Thesis Table 8.3):
# Uses Safronova+2016 n=8-12 (-3.85), alpha_n>12=-0.30(15), alpha_vc=+0.20(10) => a_rest=-3.95
a_toh19, b_toh19 = eval_ab(4.5057, 6.3398, 4.249, 6.489, 10.325, 14.344, 0.27810, 0.57417, -3.951, 0.526)
# 1b. Tran Tan, Xiao & Derevianko (2023, PRA 108, 022808; 2306.09573):
a_tan23, b_tan23 = eval_ab(4.4966, 6.3288, 4.2446, 6.4824, 10.292, 14.297, 0.2752, 0.5704, A_REST, B_REST)
# 1c. Quirk (2025 Purdue PhD Thesis Table 5.5, incorporating Quirk+2024 PRL 132, 233201):
a_quirk25, b_quirk25 = eval_ab(4.5057, 6.3398, 4.249, 6.489, 10.303, 14.311, 0.27810, 0.57417, A_REST, B_REST)
# 1d. Roberts, Fairhall & Ginges (2023, PRA 107, 052812; 2211.11134 AMPSCI):
a_rob23, b_rob23 = eval_ab(4.5052, 6.3402, 4.239, 6.474, 10.297, 14.303, 0.2776, 0.5741, A_REST, B_REST)

print(f"  Toh+2019 (1905.02768):      reproduced alpha = {a_toh19:.3f} (published -268.82(30)), beta_SoS = {b_toh19:.3f}")
print(f"  Tran Tan+2023 (2306.09573): reproduced alpha = {a_tan23:.3f} (published -266.31(23)), beta_SoS = {b_tan23:.4f} (pub 27.023)")
print(f"  Quirk 2025 (Thesis T5.5):   reproduced alpha = {a_quirk25:.3f} (published -267.86(20)), beta_SoS = {b_quirk25:.4f}")
print(f"  Roberts+2023 (2211.11134):  reproduced alpha = {a_rob23:.3f}, beta_SoS = {b_rob23:.4f}")
assert abs(a_toh19 - (-268.82)) < 0.015
assert abs(a_tan23 - (-266.31)) < 0.015
assert abs(a_quirk25 - (-267.86)) < 0.015
assert abs(b_tan23 - 27.023) < 0.005

# Exact published tension between Quirk 2025 (-267.86(20)) and Tran Tan 2023 (-266.31(23)):
t_pub_qt = abs(-267.86 - (-266.31)) / np.hypot(0.20, 0.23)
print(f"  Published Quirk25 vs TranTan23 tension = {t_pub_qt:.2f} sigma (Delta = {-267.86 - (-266.31):+.2f} a_0^3)")

# =============================================================================
# SECTION 2: DISCOVERY 1 — OMISSION OF Cs+ CORE POLARIZABILITY (alpha_core)
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 2: OMISSION OF Cs+ IONIC CORE POLARIZABILITY IN TOH+2019 & QUIRK+2024/2025")
print("=" * 88)

# 2a. Verify Safronova+2016 Table 4 (alpha_0(7s) = 6237(42)) explicitly includes alpha_core = 15.84
# (using Safronova+2016 Table 1 n=8..12 matrix elements -> A7S_GE8_SAF = 23.09 + 0.43 = 23.52):
a7s_saf_val = C61_7S*4.243**2 + C63_7S*6.480**2 + C71_7S*10.310**2 + C73_7S*14.323**2 + (A7S_GE8 - 0.47)
print(f"  Safronova+2016 check: alpha_val(7s) = {a7s_saf_val:.2f}, + alpha_core(15.84) = {a7s_saf_val+15.84:.2f} [Table 4: 6237(42)]")
assert abs((a7s_saf_val + 15.84) - 6237.0) < 2.0

# 2b. Reproduce Toh+2019 (Bennett+1999 k=0.7262(8)) and Quirk+2024 (k=0.72246(29)) WITHOUT alpha_core:
k_ben, ek_ben = 0.7262, 0.0008
k_q24, ek_q24 = 0.72246, 0.00029
da_ben, eda_ben = 2.0 * k_ben * HZ_VCM2_TO_AU, 2.0 * ek_ben * HZ_VCM2_TO_AU
da_q24, eda_q24 = 2.0 * k_q24 * HZ_VCM2_TO_AU, 2.0 * ek_q24 * HZ_VCM2_TO_AU
a6s_exp, ea6s_exp = 401.1, 0.5  # weighted average of Amini+2003 401.0(6) and Gregoire+2015 401.2(7)

a7s_ben_tot, ea7s_ben_tot = da_ben + a6s_exp, np.hypot(eda_ben, ea6s_exp)
a7s_q24_tot, ea7s_q24_tot = da_q24 + a6s_exp, np.hypot(eda_q24, ea6s_exp)
print(f"  Bennett+1999: Delta_alpha = {da_ben:.2f}({eda_ben:.2f}) => alpha_0(7s) = {a7s_ben_tot:.1f}({ea7s_ben_tot:.1f}) [Toh Thesis T8.1: 6238.0(64)]")
print(f"  Quirk+2024:   Delta_alpha = {da_q24:.2f}({eda_q24:.2f}) => alpha_0(7s) = {a7s_q24_tot:.2f}({ea7s_q24_tot:.2f}) [Quirk PRL: 6207.9(2.4)]")
assert abs(a7s_q24_tot - 6207.9) < 0.05

# 7s-6p contribution to alpha_val(7s) from Toh+2018/2019 (4.249(4), 6.489(5)):
a7s_n6 = C61_7S * 4.249**2 + C63_7S * 6.489**2
a7s_nneq7 = a7s_n6 + A7S_GE8
ea7s_nneq7 = 0.79  # Quirk Thesis Table 5.3 error on n!=7 sum (-589.34(79))
R77, eR77 = 1.38913, 0.00017  # Roberts+2023 Table IV (also 1.3891(2) in Tan+2023 / Quirk+2024)
K77 = C71_7S + C73_7S * R77**2


def extract_7s7p(a7s_val_tot, ea7s_val_tot, a_core_net, ea_core_net, R_ratio=R77, eR_ratio=eR77):
    a7p = a7s_val_tot - a7s_nneq7 - a_core_net
    ea7p = np.sqrt(ea7s_val_tot**2 + ea7s_nneq7**2 + ea_core_net**2)
    K = C71_7S + C73_7S * R_ratio**2
    d1 = np.sqrt(a7p / K)
    ed1 = d1 * np.hypot(0.5 * ea7p / a7p, (C73_7S * R_ratio**2 / K) * (eR_ratio / R_ratio))
    d3 = d1 * R_ratio
    ed3 = d3 * np.hypot(0.5 * ea7p / a7p, (C71_7S / K) * (eR_ratio / R_ratio))
    return d1, ed1, d3, ed3


# Check exact reproduction of Toh+2019 and Quirk+2024 raw (alpha_core = 0):
d1_toh_raw, ed1_toh_raw, d3_toh_raw, ed3_toh_raw = extract_7s7p(a7s_ben_tot, ea7s_ben_tot, 0.0, 0.0, 1.3892, 0.0003)
d1_q24_raw, ed1_q24_raw, d3_q24_raw, ed3_q24_raw = extract_7s7p(a7s_q24_tot, ea7s_q24_tot, 0.0, 0.0, 1.3891, 0.0002)
print(f"  Toh+2019 raw (core=0):    d7s7p1={d1_toh_raw:.4f}({ed1_toh_raw*1e4:.0f}) [pub 10.325(5)], d7s7p3={d3_toh_raw:.4f}({ed3_toh_raw*1e4:.0f}) [pub 14.344(7)]")
print(f"  Quirk+2024 raw (core=0):  d7s7p1={d1_q24_raw:.4f}({ed1_q24_raw*1e4:.0f}) [pub 10.303(3)], d7s7p3={d3_q24_raw:.4f}({ed3_q24_raw*1e4:.0f}) [pub 14.311(3)]")
assert abs(d1_toh_raw - 10.325) < 0.001 and abs(d3_toh_raw - 14.344) < 0.001
assert abs(d1_q24_raw - 10.303) < 0.001 and abs(d3_q24_raw - 14.311) < 0.001

# Route A: Allinson+2025 experimental Cs+ core dipole polarizability = 15.729(18) a_0^3 (2502.20961, PRA 111, 062802)
# Pauli-blocking counter-term alpha_vc(7s): scaled from alpha_vc(6s) = -0.673(200) (Safronova+2016)
# by (A_7s/A_6s) * (E_6s - E_5p)/(E_7s - E_5p) ~ 0.2375 * 0.826 ~ 0.196 => -0.13(10) a_0^3.
ALPHA_CORE_EXP, E_ALPHA_CORE_EXP = 15.729, 0.018
ALPHA_VC_6S, E_ALPHA_VC_6S = -0.673, 0.200
ALPHA_VC_7S, E_ALPHA_VC_7S = -0.13, 0.10
A_CORE_NET_7S = ALPHA_CORE_EXP + ALPHA_VC_7S      # 15.599 a_0^3
EA_CORE_NET_7S = np.hypot(E_ALPHA_CORE_EXP, E_ALPHA_VC_7S)
# Consistent 6s non-(6p,7p) residual using the SAME experimental alpha_core (so alpha_core cancels identically in da76):
A6S_RES_CONSIST = ALPHA_CORE_EXP + ALPHA_VC_6S + A6S_GE8
EA6S_RES_CONSIST = np.sqrt(E_ALPHA_CORE_EXP**2 + E_ALPHA_VC_6S**2 + EA6S_GE8**2)

d1_corr, ed1_corr, d3_corr, ed3_corr = extract_7s7p(a7s_q24_tot, ea7s_q24_tot, A_CORE_NET_7S, EA_CORE_NET_7S)
d1_rpa,  ed1_rpa,  d3_rpa,  ed3_rpa  = extract_7s7p(a7s_q24_tot, ea7s_q24_tot, 15.84 + ALPHA_VC_7S, np.hypot(0.16, E_ALPHA_VC_7S))
d1_vc0,  ed1_vc0,  d3_vc0,  ed3_vc0  = extract_7s7p(a7s_q24_tot, ea7s_q24_tot, ALPHA_CORE_EXP, E_ALPHA_CORE_EXP)
d1_vc30, _,        d3_vc30, _        = extract_7s7p(a7s_q24_tot, ea7s_q24_tot, ALPHA_CORE_EXP - 0.30, E_ALPHA_CORE_EXP)

# Route B: Core-free differential identity!
a_val_6s_from_exp = a6s_exp - ALPHA_CORE_EXP - ALPHA_VC_6S
a_val_7s_routeB = da_q24 + a_val_6s_from_exp + (ALPHA_VC_6S - ALPHA_VC_7S)
a_val_7s_routeA = a7s_q24_tot - ALPHA_CORE_EXP - ALPHA_VC_7S
assert abs(a_val_7s_routeA - a_val_7s_routeB) < 1e-12
d63_lt = np.sqrt(1.0 / (TAU_6P3_DIR * K_decay_ns("6p3/2", "6s", 1.5)))
d61_lt = d63_lt / np.sqrt(1.9808)
a_val_6s_lt = C61_6S*d61_lt**2 + C63_6S*d63_lt**2 + C71_6S*0.2781**2 + C73_6S*0.5742**2 + A6S_GE8
a_val_7s_routeB_lt = da_q24 + a_val_6s_lt + (ALPHA_VC_6S - ALPHA_VC_7S)
d1_lt_corefree, _, d3_lt_corefree, _ = extract_7s7p(a_val_7s_routeB_lt, np.hypot(eda_q24, 0.50), 0.0, 0.0)

shift_q1_sig = (d1_corr - 10.303) / 0.003
shift_q3_sig = (d3_corr - 14.311) / 0.003
t_tan1_raw = (10.303 - 10.292) / np.hypot(0.003, 0.006)
t_tan3_raw = (14.311 - 14.297) / np.hypot(0.003, 0.010)
t_tan1_cor = (d1_corr - 10.292) / np.hypot(ed1_corr, 0.006)
t_tan3_cor = (d3_corr - 14.297) / np.hypot(ed3_corr, 0.010)
t_rob1_cor = (d1_corr - 10.297) / np.hypot(ed1_corr, 0.023)
t_rob3_cor = (d3_corr - 14.303) / np.hypot(ed3_corr, 0.033)

print(f"  Route A (Allinson+2025 core 15.729(18) + vc -0.13(10)):")
print(f"    d7s7p1 = {d1_corr:.4f}({ed1_corr*1e4:.0f})  [{shift_q1_sig:+.2f}s vs Quirk raw; {t_tan1_cor:+.2f}s vs Tan23 (was {t_tan1_raw:+.2f}s); {t_rob1_cor:+.2f}s vs Rob23]")
print(f"    d7s7p3 = {d3_corr:.4f}({ed3_corr*1e4:.0f})  [{shift_q3_sig:+.2f}s vs Quirk raw; {t_tan3_cor:+.2f}s vs Tan23 (was {t_tan3_raw:+.2f}s); {t_rob3_cor:+.2f}s vs Rob23]")
print(f"  Route A (Safronova+2016 RPA core 15.84):  d7s7p1 = {d1_rpa:.4f}, d7s7p3 = {d3_rpa:.4f}")
print(f"  Route B (core-free, direct 6p lifetimes tau={TAU_6P3_DIR:.3f} ns): alpha_val(7s) = {a_val_7s_routeB_lt:.2f} => d7s7p1 = {d1_lt_corefree:.4f}, d7s7p3 = {d3_lt_corefree:.4f}")
da_core_shift = AC71 * 0.27810 * (d1_corr - d1_q24_raw) + AC73 * 0.57417 * (d3_corr - d3_q24_raw)
da_vc_span = abs((AC71 * 0.27810 * (d1_vc0 - d1_vc30)) + (AC73 * 0.57417 * (d3_vc0 - d3_vc30)))
vc_ratio = abs(da_core_shift) / (0.5 * da_vc_span)
print(f"  Shift in alpha(6s->7s) from restoring alpha_core+vc(7s): {da_core_shift:+.4f} a_0^3")
print(f"  Max sensitivity of alpha(6s->7s) over alpha_vc(7s) in [-0.30, 0.00]: +/- {0.5*da_vc_span:.4f} a_0^3 ({vc_ratio:.0f}x smaller!)")
assert abs(da_core_shift - 0.160) < 0.005
assert da_vc_span < 0.004

# Downstream check (Toh+2019 PRA 100, 052507):
K1_6s = K_decay_ns("7p1/2", "6s", 0.5)
K1_7s = K_decay_ns("7p1/2", "7s", 0.5)
K1_5d3 = K_decay_ns("7p1/2", "5d3/2", 0.5)
d5d_toh_raw = np.sqrt((1.0/165.21 - K1_6s*0.27810**2 - K1_7s*10.325**2) / K1_5d3)
d5d_cor = np.sqrt((1.0/165.21 - K1_6s*0.27810**2 - K1_7s*d1_corr**2) / K1_5d3)
print(f"  Downstream check (Toh+2019 PRA 100, 052507): d(7p1/2-5d3/2) shifts {d5d_toh_raw:.4f} [pub 2.033(5)] -> {d5d_cor:.4f} (+{(d5d_cor-d5d_toh_raw)/0.005:.1f} sigma!)")

# =============================================================================
# SECTION 3: FULL-COVARIANCE SEMI-EMPIRICAL RE-EVALUATION OF QUIRK (2025)
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 3: FULL-COVARIANCE RE-EVALUATION OF QUIRK (2025) (+ CORE FIX + RATKATA21)")
print("=" * 88)

K_TAU7S_1 = K_decay_ns("7s", "6p1/2", 0.5)
K_TAU7S_3 = K_decay_ns("7s", "6p3/2", 0.5)

# Experimental alpha/beta: Cho+1997 (-9.905(11)) + Quirk+2024 (-9.902(9))
w_cho, w_q24 = 1.0 / 0.011**2, 1.0 / 0.009**2
AB_EXP_RAW = (-9.905 * w_cho + -9.902 * w_q24) / (w_cho + w_q24)
EAB_EXP = 1.0 / np.sqrt(w_cho + w_q24)

# Exact Wigner 3j verification of Xiao, Tran Tan & Derevianko (2023, PRA 108, 032805; 2307.04272) Eq. (40)-(44)
# for BOTH Cho+1997 and Quirk+2024 (2404.05660) F=3, M=+/-3 -> F'=3, M'=+/-3 geometries:
def _fact(n):
    return math.factorial(int(round(n)))

def _wigner3j(j1, j2, j3, m1, m2, m3):
    if abs(m1 + m2 + m3) > 1e-9 or not (abs(j1 - j2) <= j3 <= j1 + j2) or abs(m1) > j1 or abs(m2) > j2 or abs(m3) > j3:
        return 0.0
    tri = math.sqrt(_fact(j1+j2-j3)*_fact(j1-j2+j3)*_fact(-j1+j2+j3)/_fact(j1+j2+j3+1))
    pref = ((-1)**int(round(j1 - j2 - m3))) * tri * math.sqrt(
        _fact(j1+m1)*_fact(j1-m1)*_fact(j2+m2)*_fact(j2-m2)*_fact(j3+m3)*_fact(j3-m3)
    )
    kmin = max(0, int(round(j2 - j3 - m1)), int(round(j1 - j3 + m2)))
    kmax = min(int(round(j1 + j2 - j3)), int(round(j1 - m1)), int(round(j2 + m2)))
    return pref * sum(
        ((-1)**k) / (_fact(k)*_fact(j1+j2-j3-k)*_fact(j1-m1-k)*_fact(j2+m2-k)*_fact(j3-j2+m1+k)*_fact(j3-j1-m2+k))
        for k in range(kmin, kmax + 1)
    )

def _cg(j1, j2, J, m1, m2, M):
    return ((-1)**int(round(j1 - j2 + M))) * math.sqrt(2*J + 1) * _wigner3j(j1, j2, J, m1, m2, -M)

def _wQ(eps, e, Q, F, M):
    def _sph(v):
        return {0: v[2], 1: -(v[0] + 1j*v[1])/np.sqrt(2.0), -1: (v[0] - 1j*v[1])/np.sqrt(2.0)}
    es, ee = _sph(eps), _sph(e)
    tQ0 = sum(_cg(1, 1, Q, mu, -mu, 0) * es[mu] * ee[-mu] for mu in (-1, 0, 1))
    return ((-1)**Q) * ((-1)**int(round(F - M))) * _wigner3j(F, Q, F, -M, 0, M) * tQ0

# Verify Quirk+2024 (B || z, eps = y, e = y for alpha and e = x for beta, F=3, M=+/-3) has exact K = 35/sqrt(2) and w2(y,x)=0:
_K_xiao = 35.0 / np.sqrt(2.0)
for _M in (3, -3):
    _K_q = ((-42.0 * np.sqrt(35.0)) * _wQ([0, 1, 0], [0, 1, 0], 2, 3, _M)) / (-np.sqrt(21.0) * _wQ([0, 1, 0], [0, 1, 0], 0, 3, _M))
    assert abs(_K_q.real - _K_xiao) < 1e-12 and abs(_K_q.imag) < 1e-12
    assert abs(_wQ([0, 1, 0], [1, 0, 0], 2, 3, _M)) < 1e-12

# Evaluate Xiao+2023 Eq. (44) directly from their Table I (F=3->3 semi-emp) and Eq. (10):
# delta_alpha = -7.315e-3, delta_beta = +2.735e-3, gamma = -1.145e-5, alpha^[2] = -266.31, beta^[2] = +26.912
# Exact: 1 - da/a - K*g/a + db/b = 1 - 2.747e-5 - 0.106e-5 + 10.163e-5 = 1 + 7.310e-5
# (Note: Xiao+2023 text printed 1 + 1.3e-4 = 1 + 2.75e-5 + 0.11e-5 + 10.16e-5, dropping the minus sign on alpha^[2] = -266.31.)
HFI_CORR_EXACT = -(-7.315e-3)/(-266.31) - (_K_xiao * (-1.145e-5))/(-266.31) + (2.735e-3)/26.912
HFI_CORR_XIAO_TXT = 1.3e-4
AB_EXP_HFI = AB_EXP_RAW * (1.0 + HFI_CORR_EXACT)
AB_EXP_HFI_TXT = AB_EXP_RAW * (1.0 + HFI_CORR_XIAO_TXT)
print(f"  Combined exp alpha/beta: raw = {AB_EXP_RAW:.4f}({EAB_EXP*1e4:.0f}), "
      f"exact Xiao Eq.(44) (+{HFI_CORR_EXACT*1e4:.2f}e-4) = {AB_EXP_HFI:.4f}({EAB_EXP*1e4:.0f}) "
      f"[Xiao text +1.3e-4: {AB_EXP_HFI_TXT:.4f}]")
assert abs(AB_EXP_RAW - (-9.9032)) < 0.0001 and abs(EAB_EXP - 0.0070) < 0.0001
assert abs(HFI_CORR_EXACT - 7.31e-5) < 1e-7


def se_forward(d61, R66_or_d63, tau7s, R76, k7s, a6s, a_core_7s, a7s_ge8, R77_in, R1_dam, R2_dam, a_r, b_r, use_d63=False):
    d63 = R66_or_d63 if use_d63 else d61 * R66_or_d63
    d761 = np.sqrt(1.0 / (tau7s * (K_TAU7S_1 + K_TAU7S_3 * R76**2)))
    d763 = d761 * R76
    a7s_t = 2.0 * k7s * HZ_VCM2_TO_AU + a6s
    a7s_6p = C61_7S * d761**2 + C63_7S * d763**2
    a7p_rem = a7s_t - a7s_6p - a7s_ge8 - a_core_7s
    d771 = np.sqrt(a7p_rem / (C71_7S + C73_7S * R77_in**2))
    d773 = d771 * R77_in
    d673 = d61 / R1_dam
    d671 = d673 / R2_dam
    a, b = eval_ab(d61, d63, d761, d763, d771, d773, d671, d673, a_r, b_r)
    return np.array([a, b, a / b, d771, d773])


# Ratkata+2021 (2110.00043) 880nm tune-out: R66^2 = 1.9808(2) => R66 = 1.407409(71)
R66_RAT, ER66_RAT = np.sqrt(1.9808), 0.0002 / (2.0 * np.sqrt(1.9808))

se_results = {}
for tag, d61_in, e61_in, p2_in, ep2_in, use_d63, ac_in, eac_in in [
    ("Quirk25_raw_ind6p",   4.5057, 0.0016, 6.3398,        0.0022,  True,  0.0,            0.0),
    ("Quirk25_raw_cor6p",   4.5057, 0.0016, 6.3398/4.5057, 0.0,     False, 0.0,            0.0),
    ("Quirk25_core_only",   4.5057, 0.0016, 6.3398,        0.0022,  True,  A_CORE_NET_7S,  EA_CORE_NET_7S),
    ("Quirk25_core_Rat21",  4.5057, 0.0016, R66_RAT,       ER66_RAT,False, A_CORE_NET_7S,  EA_CORE_NET_7S),
    ("ExpAvg_Amiot_Rat21",  4.5035, 0.0014, R66_RAT,       ER66_RAT,False, A_CORE_NET_7S,  EA_CORE_NET_7S),
]:
    pars = [
        ("d6s6p1",      d61_in,  e61_in),
        ("d63_or_R66",  p2_in,   ep2_in),
        ("tau7s",       48.28,   0.07),
        ("R76",         1.5272,  0.0017),
        ("k7s",         0.72246, 0.00029),
        ("a6s",         401.1,   0.5),
        ("a_core_7s",   ac_in,   eac_in),
        ("a7s_ge8",     A7S_GE8, EA7S_GE8),
        ("R77",         R77,     eR77),
        ("R1_Damitz",   7.8474,  0.0072),
        ("R2_Damitz",   2.0646,  0.0026),
        ("a_rest",      A_REST,  EA_REST),
        ("b_rest",      B_REST,  EB_REST),
    ]
    v0 = np.array([p[1] for p in pars])
    out0 = se_forward(*v0, use_d63=use_d63)
    cov = np.zeros((3, 3))
    for i, (nm, val, err) in enumerate(pars):
        if err == 0.0:
            continue
        eps = max(abs(val) * 1e-6, 1e-9)
        vp = v0.copy(); vp[i] += eps
        vm = v0.copy(); vm[i] -= eps
        g = (se_forward(*vp, use_d63=use_d63)[:3] - se_forward(*vm, use_d63=use_d63)[:3]) / (2.0 * eps)
        cov += np.outer(g, g) * err**2
    sa, sb, sr = np.sqrt(np.diag(cov))
    ba_hfi = out0[0] / AB_EXP_HFI
    eba_hfi = abs(ba_hfi) * np.hypot(sa / abs(out0[0]), EAB_EXP / abs(AB_EXP_HFI))
    t_bM1 = (ba_hfi - 26.957) / np.hypot(eba_hfi, 0.051)
    se_results[tag] = (out0[0], sa, out0[1], sb, out0[2], sr, ba_hfi, eba_hfi)
    print(f"  {tag:20s}: alpha={out0[0]:.4f}({sa*1e4:.0f}) [sigma={sa:.4f}], beta_SoS={out0[1]:.4f}({sb*1e4:.0f}), "
          f"(a/b)_SoS={out0[2]:.4f}({sr*1e4:.0f}), beta_alpha(HFI)={ba_hfi:.4f}({eba_hfi*1e4:.0f}) [{t_bM1:+.2f}s vs b_M1]")

assert abs(se_results["Quirk25_raw_ind6p"][1] - 0.2289) < 0.002
assert abs(se_results["Quirk25_raw_cor6p"][1] - 0.2376) < 0.002
assert abs(se_results["Quirk25_core_Rat21"][0] - (-267.71)) < 0.015
assert abs(se_results["Quirk25_core_Rat21"][1] - 0.2375) < 0.002
assert abs(se_results["Quirk25_core_Rat21"][4] - (-9.908)) < 0.005

# =============================================================================
# SECTION 4: TRAN TAN+2023 (2306.09573) CORRELATION-SENSITIVITY AUDIT
#            & MULTI-OBSERVABLE CONSISTENCY CHECK
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 4: TRAN TAN+2023 (2306.09573) ERROR-CORRELATION SENSITIVITY & OBSERVABLE AUDIT")
print("=" * 88)

# Complete tables for n=6..12 across ALL approximations from Tran Tan & Derevianko (2023, 2303.03721 Tables 4-7):
T4_6S_P1 = {
    "DHF":      [5.2777, 3.7174e-1, 1.3262e-1, 7.1742e-2, 4.6735e-2, 3.3731e-2, 2.5952e-2],
    "RPA(DHF)": [4.9744, 2.3872e-1, 0.4983e-1, 1.3121e-2, 0.2197e-2, 0.1679e-2, 0.3118e-2],
    "BO":       [4.7250, 4.4414e-1, 1.8142e-1, 10.601e-2, 7.2457e-2, 5.3975e-2, 4.2430e-2],
    "RPA(BO)":  [4.3909, 3.0269e-1, 0.9402e-1, 4.4344e-2, 2.5708e-2, 1.6871e-2, 1.2019e-2],
    "SD":       [4.4806, 2.9655e-1, 0.9060e-1, 4.2257e-2, 2.4291e-2, 1.5841e-2, 1.1240e-2],
    "CCSD":     [4.5535, 3.0274e-1, 0.9285e-1, 4.3478e-2, 2.5079e-2, 1.6395e-2, 1.1645e-2],
    "CCSDpT":   [4.5480, 3.0299e-1, 0.9301e-1, 4.3587e-2, 2.5157e-2, 1.6455e-2, 1.1693e-2],
    "CCSDvT":   [4.5098, 2.7138e-1, 0.7314e-1, 2.9477e-2, 1.4421e-2, 0.7912e-2, 0.4678e-2],
    "CCSDpTvT": [4.5042, 2.7163e-1, 0.7330e-1, 2.9583e-2, 1.4498e-2, 0.7971e-2, 0.4725e-2],
    "Scaling":  [-0.0101, 0.0280e-1, 0.0155e-1, 0.0858e-2, 0.0547e-2, 0.0580e-2, 0.0361e-2],
    "Dressing": [ 0.0017, 0.0065e-1, 0.0040e-1, 0.0277e-2, 0.0210e-2, 0.0167e-2, 0.0137e-2],
    "Breit":    [-0.0010, 0.0189e-1, 0.0107e-1, 0.0712e-2, 0.0523e-2, 0.0407e-2, 0.0328e-2],
    "QED":      [ 0.0035,-0.0225e-1,-0.0131e-1,-0.0882e-2,-0.0652e-2,-0.0509e-2,-0.0413e-2],
    "Basis":    [-0.0017, 0.0050e-1, 0.0032e-1, 0.0221e-2, 0.0165e-2, 0.0130e-2, 0.0106e-2],
    "Final":    [4.4966, 2.752e-1,  0.753e-1,  3.077e-2,  1.529e-2,  0.875e-2,  0.524e-2],
    "Err":      [0.0052, 0.018e-1,  0.010e-1,  0.061e-2,  0.042e-2,  0.038e-2,  0.027e-2],
}
T5_6S_P3 = {
    "DHF":      [7.4264, 6.9474e-1, 2.8323e-1, 1.6582e-1, 11.359e-2, 8.4797e-2, 6.6791e-2],
    "RPA(DHF)": [7.0131, 5.0875e-1, 1.6648e-1, 0.8280e-1, 5.0362e-2, 3.4443e-2, 2.5408e-2],
    "BO":       [6.6251, 8.0698e-1, 3.6037e-1, 2.2047e-1, 15.480e-2, 11.731e-2, 9.3300e-2],
    "RPA(BO)":  [6.1740, 6.0914e-1, 2.3686e-1, 1.3289e-1, 8.8212e-2, 6.4364e-2, 4.9843e-2],
    "SD":       [6.3026, 6.0083e-1, 2.3174e-1, 1.2960e-1, 8.5908e-2, 6.2645e-2, 4.8510e-2],
    "CCSD":     [6.4045, 6.1071e-1, 2.3565e-1, 1.3185e-1, 8.7425e-2, 6.3754e-2, 4.9358e-2],
    "CCSDpT":   [6.3966, 6.1098e-1, 2.3580e-1, 1.3195e-1, 8.7495e-2, 6.3807e-2, 4.9400e-2],
    "CCSDvT":   [6.3476, 5.6727e-1, 2.0802e-1, 1.1212e-1, 7.2360e-2, 5.1742e-2, 3.9480e-2],
    "CCSDpTvT": [6.3394, 5.6740e-1, 2.0814e-1, 1.1220e-1, 7.2419e-2, 5.1786e-2, 3.9516e-2],
    "Scaling":  [-0.0146, 0.0355e-1, 0.0184e-1, 0.013e-1, 0.0686e-2, 0.0871e-2, 0.0702e-2],
    "Dressing": [ 0.0023, 0.0096e-1, 0.0059e-1, 0.0042e-1, 0.0319e-2, 0.0254e-2, 0.0209e-2],
    "Breit":    [-0.0011, 0.0051e-1, 0.0029e-1, 0.0019e-1, 0.0138e-2, 0.0107e-2, 0.0086e-2],
    "QED":      [ 0.0052,-0.0251e-1,-0.0152e-1,-0.0104e-1,-0.0776e-2,-0.0609e-2,-0.0495e-2],
    "Basis":    [-0.0024, 0.0052e-1, 0.0035e-1, 0.0025e-1, 0.0188e-2, 0.0149e-2, 0.0122e-2],
    "Final":    [6.3288, 5.704e-1,  2.097e-1,  1.1332e-1, 7.297e-2,  5.256e-2,  4.014e-2],
    "Err":      [0.0075, 0.019e-1,  0.010e-1,  0.0072e-1, 0.041e-2,  0.047e-2,  0.038e-2],
}
T6_7S_P1 = {
    "DHF":      [4.4131, 1.1009e1, 9.2117e-1, 3.3720e-1, 1.8332e-1, 1.1944e-1, 8.6149e-2],
    "RPA(DHF)": [4.4494, 1.0921e1, 8.6912e-1, 3.0076e-1, 1.5576e-1, 0.9758e-1, 6.8225e-2],
    "BO":       [4.1945, 1.0263e1, 10.080e-1, 3.9870e-1, 2.2756e-1, 1.5320e-1, 11.303e-2],
    "RPA(BO)":  [4.2232, 1.0175e1, 9.5622e-1, 3.6260e-1, 2.0034e-1, 1.3166e-1, 9.5406e-2],
    "SD":       [4.1952, 1.0253e1, 9.2901e-1, 3.4658e-1, 1.8956e-1, 1.2374e-1, 8.9261e-2],
    "CCSD":     [4.2502, 1.0298e1, 9.4069e-1, 3.5176e-1, 1.9263e-1, 1.2582e-1, 9.0782e-2],
    "CCSDpT":   [4.2497, 1.0292e1, 9.4155e-1, 3.5228e-1, 1.9299e-1, 1.2608e-1, 9.0988e-2],
    "CCSDvT":   [4.2527, 1.0308e1, 9.2122e-1, 3.3906e-1, 1.8342e-1, 1.1870e-1, 8.5035e-2],
    "CCSDpTvT": [4.2522, 1.0302e1, 9.2210e-1, 3.3960e-1, 1.8379e-1, 1.1897e-1, 8.5246e-2],
    "Scaling":  [-0.0081,-0.0011e1, 0.0383e-1, 0.0150e-1, 0.0078e-1, 0.0090e-1, 0.0471e-2],
    "Dressing": [ 0.0000, 0.0000e1, 0.0033e-1, 0.0023e-1, 0.0017e-1, 0.0014e-1, 0.0111e-2],
    "Breit":    [ 0.0049,-0.0003e1, 0.0342e-1, 0.0195e-1, 0.0131e-1, 0.0096e-1, 0.0754e-2],
    "QED":      [-0.0045, 0.0007e1,-0.0423e-1,-0.0244e-1,-0.0165e-1,-0.0122e-1,-0.0957e-2],
    "Basis":    [ 0.0001,-0.0003e1, 0.0083e-1, 0.0051e-1, 0.0035e-1, 0.0026e-1, 0.0207e-2],
    "Final":    [4.2446, 1.0292e1, 9.263e-1,  3.414e-1,  1.8475e-1, 1.2002e-1, 8.583e-2],
    "Err":      [0.0049, 0.0006e1, 0.028e-1,  0.014e-1,  0.0088e-1, 0.0074e-1, 0.052e-2],
}
T7_7S_P3 = {
    "DHF":      [6.6710, 1.5345e1, 1.6049, 6.4748e-1, 3.7372e-1, 2.5345e-1, 1.8800e-1],
    "RPA(DHF)": [6.7122, 1.5227e1, 1.5340, 5.9752e-1, 3.3579e-1, 2.2328e-1, 1.6321e-1],
    "BO":       [6.4422, 1.4234e1, 1.7498, 7.5067e-1, 4.4817e-1, 3.1033e-1, 2.3333e-1],
    "RPA(BO)":  [6.4699, 1.4118e1, 1.6799, 7.0160e-1, 4.1100e-1, 2.8083e-1, 2.0914e-1],
    "SD":       [6.4235, 1.4237e1, 1.6439, 6.7941e-1, 3.9582e-1, 2.6957e-1, 2.0036e-1],
    "CCSD":     [6.4975, 1.4299e1, 1.6584, 6.8588e-1, 3.9967e-1, 2.7220e-1, 2.0228e-1],
    "CCSDpT":   [6.4972, 1.4290e1, 1.6595, 6.8662e-1, 4.0018e-1, 2.7258e-1, 2.0258e-1],
    "CCSDvT":   [6.4973, 1.4318e1, 1.6325, 6.6860e-1, 3.8704e-1, 2.6239e-1, 1.9435e-1],
    "CCSDpTvT": [6.4969, 1.4309e1, 1.6336, 6.6935e-1, 3.8755e-1, 2.6277e-1, 1.9465e-1],
    "Scaling":  [-0.0106,-0.0018e1, 0.0043, 0.0234e-1, 0.0094e-1, 0.0139e-1, 0.0108e-1],
    "Dressing": [ 0.0001, 0.0001e1, 0.0005, 0.0032e-1, 0.0024e-1, 0.0019e-1, 0.0016e-1],
    "Breit":    [ 0.0015,-0.0001e1, 0.0010, 0.0056e-1, 0.0038e-1, 0.0028e-1, 0.0022e-1],
    "QED":      [-0.0054, 0.0010e1,-0.0047,-0.0284e-1,-0.0195e-1,-0.0146e-1,-0.0115e-1],
    "Basis":    [-0.0001,-0.0004e1, 0.0008, 0.0055e-1, 0.0039e-1, 0.0029e-1, 0.0023e-1],
    "Final":    [6.4824, 1.4297e1, 1.6355, 6.703e-1,  3.8755e-1, 2.6346e-1, 1.9519e-1],
    "Err":      [0.0055, 0.0010e1, 0.0025, 0.014e-1,  0.0073e-1, 0.0081e-1, 0.0063e-1],
}
TAN_TABLES = [("6s_p1", T4_6S_P1), ("6s_p3", T5_6S_P3), ("7s_p1", T6_7S_P1), ("7s_p3", T7_7S_P3)]


def tan_state(stage):
    out = {}
    for k, rows in TAN_TABLES:
        if stage in rows:
            out[k] = np.array(rows[stage], dtype=float)
        elif stage == "CCSDpTvT(scaled)":
            out[k] = np.array(rows["CCSDpTvT"], dtype=float) + np.array(rows["Scaling"], dtype=float)
        elif stage == "CCSDpTvT+Dress":
            out[k] = np.array(rows["CCSDpTvT"], dtype=float) + np.array(rows["Dressing"], dtype=float)
        elif stage == "CCSDpTvT(scaled+Dress)":
            out[k] = np.array(rows["CCSDpTvT"], dtype=float) + np.array(rows["Scaling"], dtype=float) + np.array(rows["Dressing"], dtype=float)
    return out


def eval_tan_main(st):
    a_n = {}
    b_tot = 0.0
    for idx, n in enumerate(range(6, 13)):
        ac1, bc1 = ab_coeffs(n, "1/2")
        ac3, bc3 = ab_coeffs(n, "3/2")
        a_n[n] = ac1 * st["6s_p1"][idx] * st["7s_p1"][idx] + ac3 * st["6s_p3"][idx] * st["7s_p3"][idx]
        b_tot += bc1 * st["6s_p1"][idx] * st["7s_p1"][idx] + bc3 * st["6s_p3"][idx] * st["7s_p3"][idx]
    a6, a7 = a_n[6], a_n[7]
    a812 = sum(a_n[n] for n in range(8, 13))
    return a6, a7, a812, a6 + a7 + a812, b_tot


# 4a. Exact reproduction of ALL six CC rows of 2306.09573 Table 2 (both alpha_main and beta_main):
print("  Exact reproduction of 2306.09573 Table 2 (CC sequence for alpha_main and beta_main):")
t2_check = [
    ("SD",               -272.81, 26.907),
    ("CCSD",             -279.63, 27.187),
    ("CCSDvT",           -266.12, 27.343),
    ("CCSDpTvT",         -265.93, 27.297),
    ("CCSDpTvT(scaled)", -266.31, 27.200),
    ("Final",            -266.39, 26.996),
]
t2_evals = {}
for stg, pub_a, pub_b in t2_check:
    t2_evals[stg] = eval_tan_main(tan_state(stg))
    print(f"    {stg:18s}: a_main = {t2_evals[stg][3]:8.4f} (pub {pub_a:7.2f}) | b_main = {t2_evals[stg][4]:7.4f} (pub {pub_b:6.3f})")
    assert abs(t2_evals[stg][3] - pub_a) < 0.006
    assert abs(t2_evals[stg][4] - pub_b) < 0.001

# Verify Tran Tan et al.'s published sum-level error recipe (Model 1):
sig_cc_sum = 0.5 * abs(t2_evals["CCSDpTvT(scaled)"][3] - t2_evals["CCSDpTvT"][3])
sig_bqb_sum = 0.5 * abs(t2_evals["Final"][3] - t2_evals["CCSDpTvT(scaled)"][3])
sig_main_sum = np.hypot(sig_cc_sum, sig_bqb_sum)
sig_tot_sum_unrounded = np.sqrt(sig_main_sum**2 + 0.10**2 + 0.09**2)
sig_tot_sum_rounded = np.sqrt(0.20**2 + 0.10**2 + 0.09**2)
# Exact unrounded cv & tail rules from 2306.09573 text (0.5*(0.40-0.21)=0.095, 0.5*(0.39-0.24)=0.075):
sig_tot_sum_exact_rule = np.sqrt(sig_main_sum**2 + 0.095**2 + 0.075**2)
sig_tan_pub = 0.23
print(f"  Model 1 (2306.09573 published sum-level correlated recipe):")
print(f"    sigma_CC = {sig_cc_sum:.4f} (pub 0.19), sigma_B+Q+B = {sig_bqb_sum:.4f} (pub 0.04) => "
      f"sigma_main = {sig_main_sum:.4f} (pub 0.20), sigma_tot = {sig_tot_sum_rounded:.4f} [rounded 0.20,0.10,0.09] / "
      f"{sig_tot_sum_unrounded:.4f} [unrounded main] / {sig_tot_sum_exact_rule:.4f} [unrounded cv/tail rule] (pub {sig_tan_pub:.2f})")
assert abs(sig_cc_sum - 0.1933) < 0.002 and abs(sig_bqb_sum - 0.0358) < 0.002
assert abs(sig_tot_sum_exact_rule - 0.2309) < 0.001


def split_strong_weak(st1, st2):
    def e67(st):
        return (AC61*st["6s_p1"][0]*st["7s_p1"][0] + AC63*st["6s_p3"][0]*st["7s_p3"][0] +
                AC71*st["6s_p1"][1]*st["7s_p1"][1] + AC73*st["6s_p3"][1]*st["7s_p3"][1])
    st_s6 = {k: v.copy() for k, v in st1.items()}
    st_s6["6s_p1"][0] = st2["6s_p1"][0]; st_s6["6s_p3"][0] = st2["6s_p3"][0]
    st_s6["7s_p1"][0] = st2["7s_p1"][0]; st_s6["7s_p3"][0] = st2["7s_p3"][0]
    st_s6["7s_p1"][1] = st2["7s_p1"][1]; st_s6["7s_p3"][1] = st2["7s_p3"][1]
    st_w2 = {k: v.copy() for k, v in st1.items()}
    st_w2["6s_p1"][1] = st2["6s_p1"][1]; st_w2["6s_p3"][1] = st2["6s_p3"][1]
    r1, r2 = eval_tan_main(st1), eval_tan_main(st2)
    return r2[0]-r1[0], r2[1]-r1[1], e67(st_s6)-e67(st1), e67(st_w2)-e67(st1), r2[2]-r1[2], r2[3]-r1[3]


# 4b. Complete 11-step correlation audit across ALL MBPT/CC and relativistic/basis stages:
st_scaled = tan_state("CCSDpTvT(scaled)")
all_step_defs = [
    ("DHF -> BO",          tan_state("DHF"),      tan_state("BO")),
    ("BO -> RPA(BO)",      tan_state("BO"),       tan_state("RPA(BO)")),
    ("RPA(BO) -> SD",      tan_state("RPA(BO)"),  tan_state("SD")),
    ("SD -> CCSD",         tan_state("SD"),       tan_state("CCSD")),
    ("CCSD -> CCSDvT",     tan_state("CCSD"),     tan_state("CCSDvT")),
    ("CCSDvT -> CCSDpTvT", tan_state("CCSDvT"),   tan_state("CCSDpTvT")),
    ("Scaling (pure)",     tan_state("CCSDpTvT"), st_scaled),
    ("Dressing",           st_scaled, {k: st_scaled[k]+np.array(r["Dressing"]) for k, r in TAN_TABLES}),
    ("Breit",              st_scaled, {k: st_scaled[k]+np.array(r["Breit"])    for k, r in TAN_TABLES}),
    ("QED",                st_scaled, {k: st_scaled[k]+np.array(r["QED"])      for k, r in TAN_TABLES}),
    ("Basis",              st_scaled, {k: st_scaled[k]+np.array(r["Basis"])    for k, r in TAN_TABLES}),
]
print("\n  Complete 11-step decomposition of alpha_main shifts (2303.03721 Tables 4-7):")
print("    Step                |   d_6p   |   d_7p   | d_Strong6 |  d_Weak2  | d_8..12 |  d_main  | Canc(S6,W2)")
print("    --------------------+----------+----------+-----------+-----------+---------+----------+------------")
step_records = {}
for nm, st1, st2 in all_step_defs:
    d6, d7, ds6, dw2, d812, dmain = split_strong_weak(st1, st2)
    canc_sw = 100.0 * min(abs(ds6), abs(dw2)) / max(abs(ds6), abs(dw2)) if ds6 * dw2 < 0 else 0.0
    step_records[nm] = (d6, d7, ds6, dw2, d812, dmain, canc_sw)
    print(f"    {nm:19s} | {d6:+8.4f} | {d7:+8.4f} | {ds6:+9.4f} | {dw2:+9.4f} | {d812:+7.4f} | {dmain:+8.4f} | {canc_sw:6.1f}%")

# Sign-pattern check: non-self-energy correlation steps shift (6p,7p) and (S6,W2) in the SAME direction (0% canc.)
for _st in ("BO -> RPA(BO)", "SD -> CCSD", "CCSD -> CCSDvT", "Dressing"):
    assert step_records[_st][0] * step_records[_st][1] > 0 and step_records[_st][2] * step_records[_st][3] > 0
assert abs(step_records["Scaling (pure)"][2] - 0.6660) < 0.005
assert abs(step_records["Scaling (pure)"][3] - (-1.0046)) < 0.005
assert step_records["DHF -> BO"][2] * step_records["DHF -> BO"][3] < 0            # Opposite sign in BO!

# 4c. Model 1b: Mechanism-separated sum-level correlation (100% transition correlation within each physical mechanism,
# using 2303.03721's own weights 50% Scaling, 50% Breit, 25% QED, 50% Basis in quadrature):
da_sc_m = step_records["Scaling (pure)"][5]
da_dr_m = step_records["Dressing"][5]
da_br_m = step_records["Breit"][5]
da_qd_m = step_records["QED"][5]
da_bs_m = step_records["Basis"][5]
da_bqb_only = da_br_m + da_qd_m + da_bs_m
da_all4_lin = da_dr_m + da_bqb_only
da_fin_minus_sc = t2_evals["Final"][3] - t2_evals["CCSDpTvT(scaled)"][3]
canc_db_qed = 100.0 * min(abs(da_dr_m + da_br_m), abs(da_qd_m)) / max(abs(da_dr_m + da_br_m), abs(da_qd_m))
sig_main_mech = np.sqrt((0.5*da_sc_m)**2 + (0.5*da_br_m)**2 + (0.25*da_qd_m)**2 + (0.5*da_bs_m)**2)
sig_tan_mech  = np.sqrt(sig_main_mech**2 + 0.10**2 + 0.09**2)
sig_tan_mech_unr = np.sqrt(sig_main_mech**2 + 0.095**2 + 0.075**2)
sig_tan_mech_dr = np.sqrt(sig_main_mech**2 + (0.5*da_dr_m)**2 + 0.10**2 + 0.09**2)
print(f"\n  Model 1b (Mechanism-separated sum-level; 100% inter-transition correlation within each mechanism):")
print(f"    Inside Final - Scaled ({da_fin_minus_sc:+.4f}, linear 4-sum={da_all4_lin:+.4f}; Breit+QED+Basis alone={da_bqb_only:+.4f}, half={0.5*abs(da_bqb_only):.4f}):")
print(f"      Dressing({da_dr_m:+.3f}) + Breit({da_br_m:+.3f}) = {da_dr_m+da_br_m:+.3f} vs QED({da_qd_m:+.3f}) [{canc_db_qed:.1f}% canc.], Basis({da_bs_m:+.3f})")
print(f"    0.5*Scal={0.5*abs(da_sc_m):.4f}, 0.5*Breit={0.5*abs(da_br_m):.4f}, 0.25*QED={0.25*abs(da_qd_m):.4f}, 0.5*Basis={0.5*abs(da_bs_m):.4f} (Dressing absorbed in Scal per 2303.03721 Sec.III)")
print(f"    => sigma_main(mech-sep) = {sig_main_mech:.4f}, sigma_tot(mech-sep) = {sig_tan_mech:.4f} a_0^3 [unrounded cv/tail: {sig_tan_mech_unr:.4f}; +0.5*Dress: {sig_tan_mech_dr:.4f}]")
assert abs(sig_tan_mech - 0.352) < 0.003

# 4d. Model 2 (Alternative uncorrelated / doublet-correlated error propagation from 2303.03721 Tables 4-7):
st_fin = tan_state("Final")
tan_da = {
    "6s6p1": AC61 * st_fin["7s_p1"][0] * T4_6S_P1["Err"][0],
    "6s6p3": AC63 * st_fin["7s_p3"][0] * T5_6S_P3["Err"][0],
    "7s6p1": AC61 * st_fin["6s_p1"][0] * T6_7S_P1["Err"][0],
    "7s6p3": AC63 * st_fin["6s_p3"][0] * T7_7S_P3["Err"][0],
    "7s7p1": AC71 * st_fin["6s_p1"][1] * T6_7S_P1["Err"][1],
    "7s7p3": AC73 * st_fin["6s_p3"][1] * T7_7S_P3["Err"][1],
    "6s7p1": AC71 * st_fin["7s_p1"][1] * T4_6S_P1["Err"][1],
    "6s7p3": AC73 * st_fin["7s_p3"][1] * T5_6S_P3["Err"][1],
}
sig_tan_uncorr = np.sqrt(sum(v**2 for v in tan_da.values()) + EA_REST**2)
sig_tan_pair   = np.sqrt(
    (tan_da["6s6p1"] + tan_da["6s6p3"])**2 +
    (tan_da["7s6p1"] + tan_da["7s6p3"])**2 +
    (tan_da["7s7p1"] + tan_da["7s7p3"])**2 +
    (tan_da["6s7p1"] + tan_da["6s7p3"])**2 + EA_REST**2
)
# Deterministic rho = -1 sum-level cancellation vs rho = 0 quadrature in pure 0.5*Scaling (including n=8..12):
s6_sc_half = 0.5 * abs(step_records["Scaling (pure)"][2])
w2plus_sc_half = 0.5 * abs(step_records["Scaling (pure)"][3] + step_records["Scaling (pure)"][4])
p6_sc_half = 0.5 * abs(step_records["Scaling (pure)"][0])
p7plus_sc_half = 0.5 * abs(step_records["Scaling (pure)"][1] + step_records["Scaling (pure)"][4])
sig_sc_sw_rho0 = float(np.hypot(s6_sc_half, w2plus_sc_half))
sig_sc_67_rho0 = float(np.hypot(p6_sc_half, p7plus_sc_half))
# Full-internal-corr Err minimum at rho=-1 between Strong-6 and Weak-2:
s6_err_full = sum(abs(tan_da[k]) for k in ["6s6p1", "6s6p3", "7s6p1", "7s6p3", "7s7p1", "7s7p3"])
w2_err_full = abs(tan_da["6s7p1"]) + abs(tan_da["6s7p3"])
min_main_err_anticorr = abs(w2_err_full - s6_err_full)
max_scal_inphase = s6_sc_half + w2plus_sc_half

print(f"\n  Model 2 (Alternative correlation assumptions from 2303.03721 Tables 4-7):")
print(f"    Model 2a (uncorrelated across per-element errors): +/- {sig_tan_uncorr:.4f} a_0^3")
print(f"    Model 2b (doublet-correlated, independent pairs):  +/- {sig_tan_pair:.4f} a_0^3")
print(f"    Pure 0.5*Scaling exact rho=-1 cancellation: |{p6_sc_half:.4f} (6p) - {p7plus_sc_half:.4f} (7p+8..12)| = {abs(p6_sc_half-p7plus_sc_half):.4f} (rho=0 => {sig_sc_67_rho0:.4f})")
print(f"    Pure 0.5*Scaling exact rho=-1 (S6 vs W2+8..12): |{s6_sc_half:.4f} - {w2plus_sc_half:.4f}| = {abs(s6_sc_half-w2plus_sc_half):.4f} (rho=0 => {sig_sc_sw_rho0:.4f})")
print(f"    Same-sign (rho=+1) 0.5*Scaling upper envelope:     +/- {max_scal_inphase:.4f} a_0^3 (main only)")
print(f"    Min sigma_main from 2303.03721 Err even at rho=-1: +/- {min_main_err_anticorr:.4f} a_0^3")
assert abs(sig_tan_uncorr - 0.465) < 0.005
assert abs(sig_tan_pair - 0.629) < 0.005
assert abs(abs(p6_sc_half - p7plus_sc_half) - sig_cc_sum) < 1e-12

# Breakdown of remaining gap between core+Ratkata-fixed Quirk25 (-267.71(24)) and Tran Tan+2023 (-266.31):
a_q_corr, sa_q_corr = se_results["Quirk25_core_Rat21"][0], se_results["Quirk25_core_Rat21"][1]
d_q_corr = {
    "6s6p1": 4.5057, "6s6p3": 4.5057*R66_RAT,
    "7s6p1": 4.249,  "7s6p3": 6.489,
    "7s7p1": d1_corr, "7s7p3": d3_corr,
    "6s7p1": 0.27810, "6s7p3": 0.57417,
}
d_scal = {
    "6s6p1": T4_6S_P1["Final"][0], "6s6p3": T5_6S_P3["Final"][0],
    "7s6p1": T6_7S_P1["Final"][0], "7s6p3": T7_7S_P3["Final"][0],
    "7s7p1": T6_7S_P1["Final"][1], "7s7p3": T7_7S_P3["Final"][1],
    "6s7p1": T4_6S_P1["Final"][1], "6s7p3": T5_6S_P3["Final"][1],
}
gap_tot = a_tan23 - a_q_corr
gap_6s6p = AC61*d_q_corr["7s6p1"]*(d_scal["6s6p1"]-d_q_corr["6s6p1"]) + AC63*d_q_corr["7s6p3"]*(d_scal["6s6p3"]-d_q_corr["6s6p3"])
gap_7s6p = AC61*d_q_corr["6s6p1"]*(d_scal["7s6p1"]-d_q_corr["7s6p1"]) + AC63*d_q_corr["6s6p3"]*(d_scal["7s6p3"]-d_q_corr["7s6p3"])
gap_7s7p = AC71*d_q_corr["6s7p1"]*(d_scal["7s7p1"]-d_q_corr["7s7p1"]) + AC73*d_q_corr["6s7p3"]*(d_scal["7s7p3"]-d_q_corr["7s7p3"])
gap_6s7p = AC71*d_q_corr["7s7p1"]*(d_scal["6s7p1"]-d_q_corr["6s7p1"]) + AC73*d_q_corr["7s7p3"]*(d_scal["6s7p3"]-d_q_corr["6s7p3"])

t_new_pub    = abs(gap_tot) / np.hypot(sa_q_corr, sig_tan_pub)
t_new_mech   = abs(gap_tot) / np.hypot(sa_q_corr, sig_tan_mech)
t_new_uncorr = abs(gap_tot) / np.hypot(sa_q_corr, sig_tan_uncorr)
t_new_pair   = abs(gap_tot) / np.hypot(sa_q_corr, sig_tan_pair)

print(f"\n  Reconciled Quirk25(corr) vs TranTan23 gap = {gap_tot:+.4f} a_0^3:")
print(f"    6s-7p_J (disputed):       {gap_6s7p:+.4f} ({100*gap_6s7p/gap_tot:.1f}%)")
print(f"    6s-6p_J (Tan overshoot):  {gap_6s6p:+.4f} ({100*gap_6s6p/gap_tot:.1f}%)")
print(f"    7s-6p_J:                  {gap_7s6p:+.4f} ({100*gap_7s6p/gap_tot:.1f}%)")
print(f"    7s-7p_J (RESOLVED!):      {gap_7s7p:+.4f} ({100*gap_7s7p/gap_tot:.1f}%)")
print(f"  Tension vs raw published {t_pub_qt:.2f} sigma:")
print(f"    Model 1  (published correlated sum-level 0.23)  : {t_new_pub:.2f} sigma  [primary benchmark]")
print(f"    Model 1b (mechanism-separated sum-level 0.352)  : {t_new_mech:.2f} sigma")
print(f"    Model 2a (alt. uncorrelated per-element 0.465)  : {t_new_uncorr:.2f} sigma")
print(f"    Model 2b (alt. doublet-correlated 0.629)        : {t_new_pair:.2f} sigma")
assert abs(gap_7s7p) < 0.025
assert abs(t_new_pub - 4.25) < 0.02
assert abs(t_new_mech - 3.31) < 0.02
assert abs(t_new_uncorr - 2.69) < 0.02
assert abs(t_new_pair - 2.09) < 0.02

# Multi-observable audit against 7 clean, independent non-6s7p observables
# (using consistent Allinson+2025 alpha_core in both a6s_p and a7s_p so alpha_core cancels identically in da76_p):
EA6S_AUD = float(np.sqrt(0.5**2 + EA6S_RES_CONSIST**2))
EDA76_AUD = float(np.sqrt(eda_q24**2 + EA7S_GE8**2 + E_ALPHA_VC_6S**2 + E_ALPHA_VC_7S**2 + EA6S_GE8**2))

obs_audit = [
    ("alpha_0(6s)",       401.1,        EA6S_AUD),
    ("tau_6p3/2 (dir)",   TAU_6P3_DIR,  ETAU_6P3_DIR),
    ("R_6s6p^2 (880nm)",  1.9808,       0.0002),
    ("tau_7s",            48.28,        0.07),
    ("R_7s6p",            1.5272,       0.0017),
    ("alpha_7s-alpha_6s", da_q24,       EDA76_AUD),
    ("(alpha/beta)_HFI",  AB_EXP_HFI,   EAB_EXP),
]

print(f"\n  Multi-observable point-prediction pulls (in exp sigma; direct tau_6p3/2 = {TAU_6P3_DIR:.3f}({ETAU_6P3_DIR*1e3:.0f}) ns):")
me_sets = [
    ("Toh 2019",              {"6s6p1": 4.5057, "6s6p3": 6.3398, "7s6p1": 4.249, "7s6p3": 6.489, "7s7p1": 10.325, "7s7p3": 14.344, "6s7p1": 0.27810, "6s7p3": 0.57417, "a_r": -3.951, "b_r": 0.526}),
    ("Quirk 2025 (raw)",      {"6s6p1": 4.5057, "6s6p3": 6.3398, "7s6p1": 4.249, "7s6p3": 6.489, "7s7p1": 10.303, "7s7p3": 14.311, "6s7p1": 0.27810, "6s7p3": 0.57417, "a_r": A_REST, "b_r": B_REST}),
    ("Quirk 2025 (cor+Rat21)", {"6s6p1": 4.5057, "6s6p3": 4.5057*R66_RAT, "7s6p1": 4.249, "7s6p3": 6.489, "7s7p1": d1_corr, "7s7p3": d3_corr, "6s7p1": 0.27810, "6s7p3": 0.57417, "a_r": A_REST, "b_r": B_REST}),
    ("Tran Tan 2023 (final)", {"6s6p1": 4.4966, "6s6p3": 6.3288, "7s6p1": 4.2446,"7s6p3": 6.4824,"7s7p1": 10.292, "7s7p3": 14.297, "6s7p1": 0.2752,  "6s7p3": 0.5704,  "a_r": A_REST, "b_r": B_REST}),
    ("Roberts 2023 (AMPSCI)", {"6s6p1": 4.5052, "6s6p3": 6.3402, "7s6p1": 4.239, "7s6p3": 6.474, "7s7p1": 10.297, "7s7p3": 14.303, "6s7p1": 0.2776,  "6s7p3": 0.5741,  "a_r": A_REST, "b_r": B_REST}),
]
for nm, s in me_sets:
    a6s_p = C61_6S*s["6s6p1"]**2 + C63_6S*s["6s6p3"]**2 + C71_6S*s["6s7p1"]**2 + C73_6S*s["6s7p3"]**2 + A6S_RES_CONSIST
    t6p3_p = 1.0 / (K_decay_ns("6p3/2", "6s", 1.5) * s["6s6p3"]**2)
    R66sq_p = (s["6s6p3"] / s["6s6p1"])**2
    t7s_p = 1.0 / (K_TAU7S_1*s["7s6p1"]**2 + K_TAU7S_3*s["7s6p3"]**2)
    R76_p = s["7s6p3"] / s["7s6p1"]
    a7s_p = C61_7S*s["7s6p1"]**2 + C63_7S*s["7s6p3"]**2 + C71_7S*s["7s7p1"]**2 + C73_7S*s["7s7p3"]**2 + A7S_GE8 + A_CORE_NET_7S
    da76_p = a7s_p - a6s_p
    a_p, b_p = eval_ab(s["6s6p1"], s["6s6p3"], s["7s6p1"], s["7s6p3"], s["7s7p1"], s["7s7p3"], s["6s7p1"], s["6s7p3"], s["a_r"], s["b_r"])
    ab_p = a_p / b_p
    preds = [a6s_p, t6p3_p, R66sq_p, t7s_p, R76_p, da76_p, ab_p]
    pulls = [(p - o[1]) / o[2] for p, o in zip(preds, obs_audit)]
    c2_6 = sum(z**2 for z in pulls[:6])
    c2_7 = sum(z**2 for z in pulls)
    print(f"    {nm:23s}: a6s={pulls[0]:+5.2f}s, t6p3={pulls[1]:+5.2f}s, R66^2={pulls[2]:+5.2f}s, "
          f"t7s={pulls[3]:+5.2f}s, R76={pulls[4]:+5.2f}s, da76={pulls[5]:+6.2f}s, (a/b)={pulls[6]:+5.2f}s | chi2(6)={c2_6:6.2f}, chi2(7)={c2_7:6.2f}")

a6s_tan = C61_6S*4.4966**2 + C63_6S*6.3288**2 + C71_6S*0.2752**2 + C73_6S*0.5704**2 + A6S_RES_CONSIST
ea6s_tan_th = 2.0 * (C61_6S*4.4966*0.0052 + C63_6S*6.3288*0.0075)
print(f"  Tran Tan 2023 alpha_0(6s) = {a6s_tan:.2f}({ea6s_tan_th:.2f})_th vs exp 401.1(5): "
      f"{(a6s_tan - 401.1)/EA6S_AUD:+.2f} sigma_exp+core/tail ({(a6s_tan - 401.1)/0.5:+.2f} vs pure 0.5; {(a6s_tan - 401.1)/np.hypot(EA6S_AUD, ea6s_tan_th):+.2f} sigma_tot)")

# =============================================================================
# SECTION 5: NON-CIRCULAR DETERMINATIONS OF ALPHA (WITHOUT DISPUTED 6s-7p MEs)
#            & EXCLUSION VERDICT ON THE THREE PUBLISHED VALUES
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 5: NON-CIRCULAR DETERMINATIONS OF ALPHA & EXCLUSION VERDICT")
print("=" * 88)

# 5a. ROUTE 1 (Strictly E1-free): alpha_M1 = (alpha/beta)_exp * beta_M1
BETA_M1, EBETA_M1 = 26.957, 0.051
alpha_M1_hfi = AB_EXP_HFI * BETA_M1
ealpha_M1 = abs(alpha_M1_hfi) * np.hypot(EAB_EXP / abs(AB_EXP_HFI), EBETA_M1 / BETA_M1)
alpha_M1_raw = AB_EXP_RAW * BETA_M1
da_M1_A7s = alpha_M1_hfi * 0.5 * (545.818 - 545.9) / 545.9

print(f"  Route 1 (Strictly E1-free, M1_hf/beta + alpha/beta):")
print(f"    With exact Xiao Eq.(44) HFI shift: alpha_M1 = {alpha_M1_hfi:.3f}({ealpha_M1*1e3:.0f}) a_0^3 ({100*ealpha_M1/abs(alpha_M1_hfi):.3f}%)")
print(f"    Without HFI shift:                 alpha_M1 = {alpha_M1_raw:.3f}({ealpha_M1*1e3:.0f}) a_0^3; Xiao text (+1.3e-4): {AB_EXP_HFI_TXT*BETA_M1:.3f}; A_7s update = {da_M1_A7s:+.4f}")
assert abs(alpha_M1_hfi - (-266.98)) < 0.01 and abs(ealpha_M1 - 0.54) < 0.005

for lbl, a_p, ea_p in [
    ("Toh 2019 (-268.82(30))",                     -268.82, 0.30),
    ("Quirk 2025 raw (-267.86(20))",               -267.86, 0.20),
    ("Quirk 2025 core+Rat21 (-267.71(24))",         a_q_corr, sa_q_corr),
    ("Tran Tan 2023 published (-266.31(23))",      -266.31, sig_tan_pub),
    ("Tran Tan 2023 mech-sep (-266.31(35))",       -266.31, sig_tan_mech),
    ("Tran Tan 2023 alt. uncorr (-266.31(47))",    -266.31, sig_tan_uncorr),
    ("Tran Tan 2023 alt. dbl-corr (-266.31(63))",  -266.31, sig_tan_pair),
]:
    z_hfi = (alpha_M1_hfi - a_p) / np.hypot(ealpha_M1, ea_p)
    z_raw = (alpha_M1_raw - a_p) / np.hypot(ealpha_M1, ea_p)
    print(f"    vs {lbl:44s}: {z_hfi:+.2f} sigma (HFI), {z_raw:+.2f} sigma (unshifted)")

# 5b. ROUTE 2 (Absorption-free, M1_hf-free): 7p-lifetime 5d-scale elimination!
K3_6s = K_decay_ns("7p3/2", "6s", 1.5)
K3_7s = K_decay_ns("7p3/2", "7s", 1.5)
K3_5d3 = K_decay_ns("7p3/2", "5d3/2", 1.5)
K3_5d5 = K_decay_ns("7p3/2", "5d5/2", 1.5)

TAU_7P1, ETAU_7P1 = 165.21, 0.19
TAU_7P3, ETAU_7P3 = 137.54, 0.16
R5A, ER5A = 2.535, 0.020
R5B, ER5B = 3.1222, 0.0092
R2_TAN, ER2_TAN = np.sqrt(2.0) * 1.4656, np.sqrt(2.0) * 0.0055
R2_ROB, ER2_ROB = 2.070, 0.035

def _a6_eval(d61, R66_in, tau7s, R76):
    d63 = d61 * R66_in
    d761 = np.sqrt(1.0 / (tau7s * (K_TAU7S_1 + K_TAU7S_3 * R76**2)))
    d763 = d761 * R76
    return AC61*d61*d761 + AC63*d63*d763

_p_a6 = [(4.5057, 0.0016), (R66_RAT, ER66_RAT), (48.28, 0.07), (1.5272, 0.0017)]
_v_a6 = np.array([q[0] for q in _p_a6])
a6_core_rat = _a6_eval(*_v_a6)
_var_a6 = 0.0
for _i, (_val, _err) in enumerate(_p_a6):
    _eps = _val * 1e-6
    _vp, _vm = _v_a6.copy(), _v_a6.copy(); _vp[_i] += _eps; _vm[_i] -= _eps
    _var_a6 += ((_a6_eval(*_vp) - _a6_eval(*_vm)) / (2.0 * _eps) * _err)**2
ea6_core_rat = float(np.sqrt(_var_a6))  # exact 0.1022 a_0^3 propagated from (d6s6p1, R66, tau7s, R76)


def route2_7p_lifetimes(t1, t3, d771, d773, r5a, r5b, R2_in):
    rho = (K3_5d3 + K3_5d5 * r5b**2) / (K1_5d3 * r5a**2)
    rhs = (1.0/t3 - K3_7s*d773**2) - rho * (1.0/t1 - K1_7s*d771**2)
    d673 = np.sqrt(rhs / (K3_6s - rho * K1_6s / R2_in**2))
    d671 = d673 / R2_in
    alpha_val = a6_core_rat + AC71*d671*d771 + AC73*d673*d773 + A_REST
    return np.array([d673, d671, alpha_val, rho])


p2 = [("tau_7p1/2", TAU_7P1, ETAU_7P1), ("tau_7p3/2", TAU_7P3, ETAU_7P3),
      ("d7s7p1_val", d1_corr, ed1_corr), ("R77", R77, eR77),
      ("R5a", R5A, ER5A), ("R5b", R5B, ER5B), ("R2_th", R2_TAN, ER2_TAN)]
x20 = np.array([q[1] for q in p2])
f2 = lambda x: route2_7p_lifetimes(x[0], x[1], x[2], x[2]*x[3], x[4], x[5], x[6])
y20 = f2(x20)
var2 = np.zeros(4)
for i, (_, v, e) in enumerate(p2):
    eps = v * 1e-6
    xp = x20.copy(); xp[i] += eps
    xm = x20.copy(); xm[i] -= eps
    g = (f2(xp) - f2(xm)) / (2.0 * eps)
    var2 += (g * e)**2
var2[2] += ea6_core_rat**2 + EA_REST**2
se2 = np.sqrt(var2)
print(f"\n  Route 2 (Absorption-free, M1_hf-free 7p-lifetime 5d-scale elimination; rho={y20[3]:.5f}):")
print(f"    d(6s-7p3/2) = {y20[0]:.4f}({se2[0]*1e4:.0f}) [Damitz: 0.5742(6), Tan23: 0.5704(19)]")
print(f"    d(6s-7p1/2) = {y20[1]:.4f}({se2[1]*1e4:.0f}) [Damitz: 0.2781(5), Tan23: 0.2752(18)]")
print(f"    alpha_tau7p = {y20[2]:.2f} +/- {se2[2]:.2f} a_0^3 ({100*se2[2]/abs(y20[2]):.2f}%)")
assert abs(y20[0] - 0.5678) < 0.001 and abs(se2[0] - 0.0072) < 0.0005

# 5c. ROUTE 3 (Exact algebraic alpha/beta elimination of 7p):
c61, c63, c71, c73 = BC61/AC61, BC63/AC63, BC71/AC71, BC73/AC73


def route3_alg(d61, R66_in, tau7s, R76, R2_in, R77_in, ab_in, a_r, b_r):
    d63 = d61 * R66_in
    d761 = np.sqrt(1.0 / (tau7s * (K_TAU7S_1 + K_TAU7S_3 * R76**2)))
    d763 = d761 * R76
    a6 = AC61*d61*d761 + AC63*d63*d763
    b6 = BC61*d61*d761 + BC63*d63*d763
    r6 = b6 / a6
    r7 = (BC71 + BC73 * R2_in * R77_in) / (AC71 + AC73 * R2_in * R77_in)
    alpha_alg = ((r6 - r7) * a6 + (b_r - r7 * a_r)) / (1.0 / ab_in - r7)
    return np.array([alpha_alg, r6, r7])


p3 = [("d6s6p1", 4.5057, 0.0016), ("R66", R66_RAT, ER66_RAT), ("tau7s", 48.28, 0.07),
      ("R76", 1.5272, 0.0017), ("R2_th", R2_TAN, ER2_TAN), ("R77", R77, eR77),
      ("ab_exp", AB_EXP_HFI, EAB_EXP), ("a_rest", A_REST, EA_REST), ("b_rest", B_REST, EB_REST)]
x30 = np.array([q[1] for q in p3])
y30 = route3_alg(*x30)
var3 = 0.0
da_R76 = 0.0
for i, (nm, v, e) in enumerate(p3):
    eps = max(abs(v)*1e-6, 1e-9)
    xp = x30.copy(); xp[i] += eps
    xm = x30.copy(); xm[i] -= eps
    da = (route3_alg(*xp)[0] - route3_alg(*xm)[0]) / (2.0 * eps) * e
    var3 += da**2
    if nm == "R76":
        da_R76 = abs(da)
sa3 = np.sqrt(var3)
print(f"\n  Route 3 (Exact algebraic 7p elimination via alpha/beta):")
print(f"    c_nj = beta_nj/alpha_nj: c61={c61:+.4f}, c63={c63:+.4f}, c71={c71:+.4f}, c73={c73:+.4f}")
print(f"    r_6 = {y30[1]:+.5f}, r_7 = {y30[2]:+.5f} => alpha_alg = {y30[0]:.2f} +/- {sa3:.2f} a_0^3 (R76 alone: +/- {da_R76:.2f} a_0^3)")
assert abs(y30[0] - (-271.16)) < 0.2 and abs(sa3 - 6.96) < 0.2

# =============================================================================
# SECTION 6: GLOBAL NONLINEAR WLS FIT (NON-ABSORPTION) & EXACT CRAMER-RAO BOUND
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 6: GLOBAL NONLINEAR WLS (ALL NON-6s7p-ABSORPTION OBS) & CRAMER-RAO BOUND")
print("=" * 88)

# Exact 7p static scalar & tensor polarizability coefficients (verified via direct Wigner 3j & Safronova+2016 Eq. (2)):
# For J_v = 1/2: alpha_0 coeff = +1/3.
# For J_v = 3/2: alpha_0 coeff = +1/6; alpha_2 coeff = -1/6 (J_k=1/2: 6s, 7s), +2/15 (J_k=3/2: 5d3/2), -1/30 (J_k=5/2: 5d5/2).
C6S_A0_7P1  = +1.0 / (3.0 * (E["6s"]    - E["7p1/2"]))
C7S_A0_7P1  = +1.0 / (3.0 * (E["7s"]    - E["7p1/2"]))
C5D3_A0_7P1 = +1.0 / (3.0 * (E["5d3/2"] - E["7p1/2"]))

C6S_A0_7P3  = +1.0 / (6.0 * (E["6s"]    - E["7p3/2"]))
C7S_A0_7P3  = +1.0 / (6.0 * (E["7s"]    - E["7p3/2"]))
C5D3_A0_7P3 = +1.0 / (6.0 * (E["5d3/2"] - E["7p3/2"]))
C5D5_A0_7P3 = +1.0 / (6.0 * (E["5d5/2"] - E["7p3/2"]))

C6S_A2_7P3  = -1.0 / (6.0 * (E["6s"]    - E["7p3/2"]))
C7S_A2_7P3  = -1.0 / (6.0 * (E["7s"]    - E["7p3/2"]))
C5D3_A2_7P3 = +2.0 / (15.0 * (E["5d3/2"] - E["7p3/2"]))
C5D5_A2_7P3 = -1.0 / (30.0 * (E["5d5/2"] - E["7p3/2"]))

# Genuine NON-CIRCULAR theoretical priors for external (6d, 8s, 7d, 9s, ..., core) 7p polarizabilities
# taken directly from Safronova, Safronova & Clark (2016, 1605.05210, Table 4: 29880(160), 37510(170), -4408(50))
# minus Safronova+2016 Table 1's own (6s, 7s, 5d) matrix elements (0.298, 0.601; 10.310(40), 14.323(61); 2.3(4), 0.9(2), 2.8(5)),
# with Safronova+2016's 7s and 5d errors subtracted in quadrature so they are not double-counted:
EXT_A0_7P1_SAF = 29880.0 - (C6S_A0_7P1*0.298**2 + C7S_A0_7P1*10.310**2 + C5D3_A0_7P1*2.3**2)
EXT_A0_7P3_SAF = 37510.0 - (C6S_A0_7P3*0.601**2 + C7S_A0_7P3*14.323**2 + C5D3_A0_7P3*0.9**2 + C5D5_A0_7P3*2.8**2)
EXT_A2_7P3_SAF = -4408.0 - (C6S_A2_7P3*0.601**2 + C7S_A2_7P3*14.323**2 + C5D3_A2_7P3*0.9**2 + C5D5_A2_7P3*2.8**2)
E_EXT_A0_7P1_SAF = float(np.sqrt(160.0**2 - (2*C7S_A0_7P1*10.310*0.040)**2 - (2*C5D3_A0_7P1*2.3*0.4)**2))
E_EXT_A0_7P3_SAF = float(np.sqrt(170.0**2 - (2*C7S_A0_7P3*14.323*0.061)**2 - (2*C5D3_A0_7P3*0.9*0.2)**2 - (2*C5D5_A0_7P3*2.8*0.5)**2))
E_EXT_A2_7P3_SAF = float(np.sqrt(50.0**2  - (2*C7S_A2_7P3*14.323*0.061)**2 - (2*C5D3_A2_7P3*0.9*0.2)**2 - (2*C5D5_A2_7P3*2.8*0.5)**2))

THETA0 = np.array([
    4.5057, 4.5057 * R66_RAT, 4.249, 6.489, d1_corr, d3_corr, 0.27810, 0.57417,
    2.03, 0.799, 2.49,
    EXT_A0_7P1_SAF, EXT_A0_7P3_SAF, EXT_A2_7P3_SAF,
    A_REST, B_REST
])


def alpha_th(th):
    return AC61*th[0]*th[2] + AC63*th[1]*th[3] + AC71*th[6]*th[4] + AC73*th[7]*th[5] + th[14]


def beta_th(th):
    return BC61*th[0]*th[2] + BC63*th[1]*th[3] + BC71*th[6]*th[4] + BC73*th[7]*th[5] + th[15]


def grad_alpha_exact(th):
    g = np.zeros_like(th)
    g[0] = AC61 * th[2]; g[2] = AC61 * th[0]
    g[1] = AC63 * th[3]; g[3] = AC63 * th[1]
    g[4] = AC71 * th[6]; g[6] = AC71 * th[4]
    g[5] = AC73 * th[7]; g[7] = AC73 * th[5]
    g[14] = 1.0
    return g


def grad_beta_exact(th):
    g = np.zeros_like(th)
    g[0] = BC61 * th[2]; g[2] = BC61 * th[0]
    g[1] = BC63 * th[3]; g[3] = BC63 * th[1]
    g[4] = BC71 * th[6]; g[6] = BC71 * th[4]
    g[5] = BC73 * th[7]; g[7] = BC73 * th[5]
    g[15] = 1.0
    return g


def obs_pred(th):
    a = alpha_th(th)
    b = beta_th(th)
    o_a6s = C61_6S*th[0]**2 + C63_6S*th[1]**2 + C71_6S*th[6]**2 + C73_6S*th[7]**2 + A6S_RES_CONSIST
    o_R66sq = (th[1] / th[0])**2
    o_t6p3 = 1.0 / (K_decay_ns("6p3/2", "6s", 1.5) * th[1]**2)
    o_t6p1 = 1.0 / (K_decay_ns("6p1/2", "6s", 0.5) * th[0]**2)
    o_am = th[1]
    o_t7s = 1.0 / (K_TAU7S_1*th[2]**2 + K_TAU7S_3*th[3]**2)
    o_R76 = th[3] / th[2]
    o_a7s = C61_7S*th[2]**2 + C63_7S*th[3]**2 + C71_7S*th[4]**2 + C73_7S*th[5]**2 + A7S_GE8 + A_CORE_NET_7S
    o_da76 = o_a7s - o_a6s  # alpha_core cancels identically!
    o_R77 = th[5] / th[4]
    o_t7p1 = 1.0 / (K1_6s*th[6]**2 + K1_7s*th[4]**2 + K1_5d3*th[8]**2)
    o_t7p3 = 1.0 / (K3_6s*th[7]**2 + K3_7s*th[5]**2 + K3_5d3*th[9]**2 + K3_5d5*th[10]**2)
    o_R5a = th[8] / th[9]
    o_R5b = th[10] / th[9]
    o_a7p1 = C6S_A0_7P1*th[6]**2 + C7S_A0_7P1*th[4]**2 + C5D3_A0_7P1*th[8]**2 + th[11]
    o_a7p3 = C6S_A0_7P3*th[7]**2 + C7S_A0_7P3*th[5]**2 + C5D3_A0_7P3*th[9]**2 + C5D5_A0_7P3*th[10]**2 + th[12]
    o_a2_7p3 = C6S_A2_7P3*th[7]**2 + C7S_A2_7P3*th[5]**2 + C5D3_A2_7P3*th[9]**2 + C5D5_A2_7P3*th[10]**2 + th[13]
    o_ab = a / b
    o_bM1 = b
    o_R1 = th[0] / th[7]
    o_R2 = th[7] / th[6]
    o_R2th = th[7] / th[6]
    return np.array([
        o_a6s, o_R66sq, o_t6p3, o_t6p1, o_am, o_t7s, o_R76, o_da76, o_R77,
        o_t7p1, o_t7p3, o_R5a, o_R5b, o_a7p1, o_a7p3, o_a2_7p3, o_ab, o_bM1,
        o_R1, o_R2, o_R2th,
        th[8], th[9], th[10], th[11], th[12], th[13], th[14], th[15]
    ])


OBS_VALS = np.array([
    401.1, 1.9808, TAU_6P3_DIR, TAU_6P1_DIR, 6.3350, 48.28, 1.5272, da_q24, R77,
    TAU_7P1, TAU_7P3, R5A, R5B, 29660.0, 37280.0, -4413.0, AB_EXP_HFI, BETA_M1,
    7.8474, 2.0646, R2_TAN,
    2.03, 0.799, 2.49, EXT_A0_7P1_SAF, EXT_A0_7P3_SAF, EXT_A2_7P3_SAF,
    A_REST, B_REST
])
OBS_SIGS = np.array([
    EA6S_AUD, 0.0002, ETAU_6P3_DIR, ETAU_6P1_DIR, 0.0006, 0.07, 0.0017,
    EDA76_AUD, eR77,
    ETAU_7P1, ETAU_7P3, ER5A, ER5B, 50.0, 70.0, 29.0, EAB_EXP, EBETA_M1,
    0.0072, 0.0026, ER2_TAN,
    0.15, 0.064, 0.20, E_EXT_A0_7P1_SAF, E_EXT_A0_7P3_SAF, E_EXT_A2_7P3_SAF, EA_REST, EB_REST
])


def jacobian_obs(th):
    n_o, n_p = len(OBS_VALS), len(th)
    J = np.zeros((n_o, n_p))
    for j in range(n_p):
        eps = max(abs(th[j]) * 1e-7, 1e-10)
        tp = th.copy(); tp[j] += eps
        tm = th.copy(); tm[j] -= eps
        J[:, j] = (obs_pred(tp) - obs_pred(tm)) / (2.0 * eps)
    a, b = alpha_th(th), beta_th(th)
    ga, gb = grad_alpha_exact(th), grad_beta_exact(th)
    J_ab_exact = (ga * b - a * gb) / (b**2)
    assert np.max(np.abs(J[16, :] - J_ab_exact)) / np.max(np.abs(J_ab_exact)) < 1e-8
    assert np.max(np.abs(J[17, :] - gb)) / np.max(np.abs(gb)) < 1e-8
    J[16, :] = J_ab_exact
    J[17, :] = gb
    return J


# Avoid triple-counting Roberts+2023 AMPSCI 7p-5d radial-scale prior: when R5a, R5b ([11,12]) are included,
# keep ONE overall 5d scale prior ([21]: 2.03(15)) rather than three independent 5d elements ([21,22,23]).
NUIS_PRIORS_NO5DR = [21, 22, 23, 24, 25, 26, 27, 28]
NUIS_PRIORS_1SCALE = [21, 24, 25, 26, 27, 28]
MASK_NONABS_NO_M1 = [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 20] + NUIS_PRIORS_1SCALE
MASK_NONABS_WITH_M1 = [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 20] + NUIS_PRIORS_1SCALE


def run_wls(mask, label):
    res = least_squares(lambda th: (obs_pred(th)[mask] - OBS_VALS[mask]) / OBS_SIGS[mask], THETA0, ftol=1e-13, xtol=1e-13, gtol=1e-13)
    assert res.success
    th_hat = res.x
    chi2_val = float(np.sum(res.fun**2))
    dof = len(mask) - len(th_hat)
    J_hat = jacobian_obs(th_hat)[mask, :]
    F_hat = J_hat.T @ np.diag(1.0 / OBS_SIGS[mask]**2) @ J_hat
    cov_hat = np.linalg.inv(F_hat)
    ga = grad_alpha_exact(th_hat)
    a_hat = alpha_th(th_hat)
    sa_hat = float(np.sqrt(ga @ cov_hat @ ga))
    print(f"  WLS [{label}]:")
    print(f"    alpha = {a_hat:.4f} +/- {sa_hat:.4f} a_0^3 ({100*sa_hat/abs(a_hat):.3f}%), "
          f"d6s7p3 = {th_hat[7]:.4f}({np.sqrt(cov_hat[7,7])*1e4:.0f}), d6s7p1 = {th_hat[6]:.4f}({np.sqrt(cov_hat[6,6])*1e4:.0f}), "
          f"chi2/dof = {chi2_val:.2f}/{dof} (p={chi2.sf(chi2_val, dof):.3f})")
    return a_hat, sa_hat, th_hat, cov_hat


a_wls_noM1, sa_wls_noM1, _, _ = run_wls(MASK_NONABS_NO_M1, "ALL non-abs obs WITHOUT M1_hf/beta (incl. R5a, R5b, R2_th)")
a_wls_M1,   sa_wls_M1,   th_wls_M1, cov_wls_M1 = run_wls(MASK_NONABS_WITH_M1, "ALL non-abs obs WITH M1_hf/beta (incl. R5a, R5b, R2_th)")

for lbl, a_p, ea_p in [
    ("Toh 2019 (-268.82(30))",                     -268.82, 0.30),
    ("Sahoo & Das 2020 (-268.65(27))",             -268.65, 0.27),
    ("Quirk 2025 raw (-267.86(20))",               -267.86, 0.20),
    ("Quirk 2025 core+Rat21 (-267.71(24))",         a_q_corr, sa_q_corr),
    ("Tran Tan 2023 published (-266.31(23))",      -266.31, sig_tan_pub),
    ("Tran Tan 2023 mech-sep (-266.31(35))",       -266.31, sig_tan_mech),
    ("Tran Tan 2023 alt. uncorr (-266.31(47))",    -266.31, sig_tan_uncorr),
    ("Tran Tan 2023 alt. dbl-corr (-266.31(63))",  -266.31, sig_tan_pair),
]:
    z = (a_wls_M1 - a_p) / np.hypot(sa_wls_M1, ea_p)
    print(f"    Global non-abs WLS vs {lbl:44s}: {z:+.2f} sigma")

# Implied beta and Q_W shift relative to Ginges & Borschevsky (2026, 2611.07997: beta=27.048(26) => Q_W=-72.83(26)_exp(33)_th):
gb_wls = grad_beta_exact(th_wls_M1)
b_wls_M1 = beta_th(th_wls_M1)
eb_wls_M1 = float(np.sqrt(gb_wls @ cov_wls_M1 @ gb_wls))
qw_q_cor = -72.83 * (se_results["Quirk25_core_Rat21"][6] / 27.048)
qw_wls = -72.83 * (b_wls_M1 / 27.048)
print(f"  Implied beta & Q_W vs 2611.07997 (beta=27.048(26) -> Q_W=-72.83, SM=-73.23):")
print(f"    Quirk25 core+Rat21: beta={se_results['Quirk25_core_Rat21'][6]:.3f}({se_results['Quirk25_core_Rat21'][7]*1e3:.0f}) -> Q_W={qw_q_cor:.2f} (Delta Q_W={qw_q_cor+73.23:+.2f})")
print(f"    Global non-abs WLS: beta={b_wls_M1:.3f}({eb_wls_M1*1e3:.0f}) -> Q_W={qw_wls:.2f} (Delta Q_W={qw_wls+73.23:+.2f})")

# 6b. Exact Fisher-Information / Cramer-Rao Lower Bounds evaluated at the non-absorption WLS optimum th_wls_M1:
print("\n  Exact Fisher-Information / Cramer-Rao Lower Bounds sigma_min(alpha) [target = 0.27 a_0^3 (0.10%)]:")
J0 = jacobian_obs(th_wls_M1)
ga0 = grad_alpha_exact(th_wls_M1)


def eval_crlb(mask, sig_vec, label):
    Jm = J0[mask, :]
    sm = sig_vec[mask]
    F = Jm.T @ np.diag(1.0 / sm**2) @ Jm
    vals, vecs = np.linalg.eigh(F)
    if len(mask) < F.shape[0] or vals[0] <= 1e-14 * max(vals[-1], 1.0):
        tol = max(vals[-1], 1.0) * 1e-14
        keep = vals > tol
        null_proj = np.linalg.norm(vecs[:, ~keep].T @ ga0)
        assert null_proj < 1e-10, f"Unexpected non-zero null projection {null_proj} for {label}"
        cov = vecs[:, keep] @ np.diag(1.0 / vals[keep]) @ vecs[:, keep].T
    else:
        cov = np.linalg.inv(F)
    sa = float(np.sqrt(ga0 @ cov @ ga0))
    print(f"    {label:66s}: {sa:7.4f} a_0^3 ({100*sa/abs(a_wls_M1):.3f}%)  [{sa/0.27:.2f}x target]")
    return sa


s_S0   = eval_crlb([16, 17], OBS_SIGS, "S0  : Pure E1-free (ONLY alpha/beta + M1_hf/beta)")
s_S1a  = eval_crlb([0,1,2,3,5,6,7,8,9,10,13,14,15,16] + NUIS_PRIORS_NO5DR, OBS_SIGS, "S1a : Non-abs, NO M1_hf, NO R5d ratios, NO R2_th")
s_S1b  = eval_crlb([0,1,2,3,5,6,7,8,9,10,13,14,15,16,20] + NUIS_PRIORS_NO5DR, OBS_SIGS, "S1b : Non-abs, NO M1_hf, NO R5d ratios, + R2_th")
s_S1c  = eval_crlb(MASK_NONABS_NO_M1, OBS_SIGS, "S1c : Non-abs, NO M1_hf, + Roberts23 R5d ratios + R2_th")
s_S2a  = eval_crlb([0,1,2,3,5,6,7,8,9,10,13,14,15,16,17] + NUIS_PRIORS_NO5DR, OBS_SIGS, "S2a : Non-abs + M1_hf, NO R5d ratios, NO R2_th")
s_S2b  = eval_crlb(MASK_NONABS_WITH_M1, OBS_SIGS, "S2b : Non-abs + M1_hf + Roberts23 R5d ratios + R2_th")
s_S2c  = eval_crlb(MASK_NONABS_WITH_M1 + [4], OBS_SIGS, "S2c : S2b + Amiot+2002 photoassociation C3")
s_S3a  = eval_crlb([0,1,2,3,5,6,7,8,9,10,11,12,13,14,15,16,18,19] + NUIS_PRIORS_1SCALE, OBS_SIGS, "S3a : Restoring Damitz19 (NO M1_hf, NO Amiot02) [benchmark]")
s_S3b  = eval_crlb([0,1,2,3,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19] + NUIS_PRIORS_1SCALE, OBS_SIGS, "S3b : Restoring Damitz19 + M1_hf [benchmark]")

sig_ideal = OBS_SIGS.copy()
sig_ideal[11] = 1e-5
sig_ideal[12] = 1e-5
sig_ideal[20] = 1e-5
sig_ideal[24:27] = 0.1
s_S1_ideal = eval_crlb(MASK_NONABS_NO_M1, sig_ideal, "S1* : Zero error on R5a, R5b, R2_th, 7p_ext (5d scale free, NO M1)")
s_S2_ideal = eval_crlb(MASK_NONABS_WITH_M1, sig_ideal, "S2* : Zero error on R5a, R5b, R2_th, 7p_ext (5d scale free, + M1)")
sig_ideal_all5d = sig_ideal.copy()
sig_ideal_all5d[21] = 1e-4
s_S1_all5d = eval_crlb(MASK_NONABS_NO_M1, sig_ideal_all5d, "S1**: Zero error on ALL 7p-5d, 6d, 8s theory (NO M1_hf)")
s_S2_all5d = eval_crlb(MASK_NONABS_WITH_M1, sig_ideal_all5d, "S2**: Zero error on ALL 7p-5d, 6d, 8s theory (+ M1_hf)")

assert abs(s_S0 - 0.539) < 0.005
assert s_S1c > 1.55
assert s_S2b > 0.50 and s_S2c > 0.50
assert s_S2_ideal > 0.40 and s_S2_all5d > 0.27
assert s_S3a < 0.25

# =============================================================================
# SECTION 7: QUANTITATIVE EXPERIMENTAL ROADMAP TO <= 0.1% (0.27 a_0^3)
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 7: QUANTITATIVE EXPERIMENTAL REQUIREMENTS TO REACH <= 0.10% (0.27 a_0^3)")
print("=" * 88)

frac_ab = EAB_EXP / abs(AB_EXP_HFI)
frac_m1_req = np.sqrt(0.0010**2 - frac_ab**2)
print(f"  Path 1 (Strictly E1-free M1_hf/beta): given current alpha/beta err {100*frac_ab:.3f}%,")
print(f"    need total beta_M1 err <= {100*frac_m1_req:.3f}% (e.g. <= 0.05% exp M1_hf/beta + <= 0.05% theory M1_hf).")


def alpha_6s_dyn(w_cm, d671, d673, d61=4.5057, R66_in=R66_RAT, acore=ALPHA_CORE_EXP, avc=ALPHA_VC_6S, dyn_core=False):
    w = w_cm / HARTREE_CM
    d63 = d61 * R66_in
    a6 = (d61**2 * E["6p1/2"] / (E["6p1/2"]**2 - w**2) + d63**2 * E["6p3/2"] / (E["6p3/2"]**2 - w**2)) / 3.0
    a7 = (d671**2 * E["7p1/2"] / (E["7p1/2"]**2 - w**2) + d673**2 * E["7p3/2"] / (E["7p3/2"]**2 - w**2)) / 3.0
    ahi = sum(
        (v[0][0]**2 * E[f"{n}p1/2"] / (E[f"{n}p1/2"]**2 - w**2) +
         v[1][0]**2 * E[f"{n}p3/2"] / (E[f"{n}p3/2"]**2 - w**2)) / 3.0
        for n, v in TAN_8_12.items()
    )
    ac_eff = acore / (1.0 - (w / 0.55)**2) if dyn_core else acore
    tail_eff = 0.16 * (1.0 - (11360.0 / 30700.0)**2) / (1.0 - (w_cm / 30700.0)**2) if dyn_core else 0.16
    return a6 + a7 + ahi + ac_eff + avc + tail_eff


def find_tuneout(lo_cm, hi_cm, d671, d673, **kwargs):
    lo, hi = lo_cm, hi_cm
    assert alpha_6s_dyn(lo, d671, d673, **kwargs) < 0 and alpha_6s_dyn(hi, d671, d673, **kwargs) > 0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if alpha_6s_dyn(mid, d671, d673, **kwargs) > 0:
            hi = mid
        else:
            lo = mid
    return 1.0e7 / (0.5 * (lo + hi))


lam1_dam = find_tuneout(21600.0, 21765.2, 0.27810, 0.57417)
lam1_tan = find_tuneout(21600.0, 21765.2, 0.2752,  0.5704)
lam2_dam = find_tuneout(21765.5, 21946.2, 0.27810, 0.57417)
lam2_tan = find_tuneout(21765.5, 21946.2, 0.2752,  0.5704)
lam1_dam_dc = find_tuneout(21600.0, 21765.2, 0.27810, 0.57417, dyn_core=True)
lam1_tan_dc = find_tuneout(21600.0, 21765.2, 0.2752,  0.5704,  dyn_core=True)
lam2_dam_dc = find_tuneout(21765.5, 21946.2, 0.27810, 0.57417, dyn_core=True)
lam2_tan_dc = find_tuneout(21765.5, 21946.2, 0.2752,  0.5704,  dyn_core=True)
bg_457 = alpha_6s_dyn(1e7/lam2_dam, 0.0, 0.0)
ebg_457 = np.sqrt((2.0 * (0.0016/4.5057) * abs(bg_457 - 15.0))**2 + E_ALPHA_CORE_EXP**2 + E_ALPHA_VC_6S**2 + 0.16**2)
frac_d_to = 0.5 * ebg_457 / abs(bg_457)
bg_457_dc = alpha_6s_dyn(1e7/lam2_dam_dc, 0.0, 0.0, dyn_core=True)
ebg_457_dc = np.sqrt((2.0 * (0.0016/4.5057) * abs(bg_457_dc - 15.6))**2 + E_ALPHA_CORE_EXP**2 + E_ALPHA_VC_6S**2 + 0.28**2 + 0.15**2)
frac_d_to_dc = 0.5 * ebg_457_dc / abs(bg_457_dc)

# Exact full-covariance propagation for Path 2 (blue tune-out, incl. 0.4 pm wavelength error) and Path 3 (0.25% branching ratio):
def _prop_alpha_direct_6s7p(frac_d673, corr_R2=True):
    # Parameterize d673 directly (independent of d61) and d671 = d673/R2 (or independent if corr_R2=False)
    def _f(x):
        d61, R66_v, tau7s, R76, k7s, a6s, ac7, a7g8, R77_v, d673, d671_or_R2, ar = x
        d63 = d61 * R66_v
        d761 = np.sqrt(1.0 / (tau7s * (K_TAU7S_1 + K_TAU7S_3 * R76**2)))
        d763 = d761 * R76
        a7p_rem = 2.0 * k7s * HZ_VCM2_TO_AU + a6s - (C61_7S*d761**2 + C63_7S*d763**2) - a7g8 - ac7
        d771 = np.sqrt(a7p_rem / (C71_7S + C73_7S * R77_v**2))
        d773 = d771 * R77_v
        d671 = d673 / d671_or_R2 if corr_R2 else d671_or_R2
        return eval_ab(d61, d63, d761, d763, d771, d773, d671, d673, ar, 0.0)[0]
    p_list = [
        (4.5057, 0.0016), (R66_RAT, ER66_RAT), (48.28, 0.07), (1.5272, 0.0017),
        (0.72246, 0.00029), (401.1, 0.5), (A_CORE_NET_7S, EA_CORE_NET_7S), (A7S_GE8, EA7S_GE8),
        (R77, eR77), (0.57417, 0.57417 * frac_d673),
        (2.0646, 0.0026) if corr_R2 else (0.27810, 0.27810 * frac_d673), (A_REST, EA_REST)
    ]
    x0 = np.array([q[0] for q in p_list])
    var = 0.0
    for i, (val, err) in enumerate(p_list):
        eps = max(abs(val)*1e-6, 1e-9)
        xp, xm = x0.copy(), x0.copy(); xp[i] += eps; xm[i] -= eps
        var += (((_f(xp) - _f(xm)) / (2.0 * eps)) * err)**2
    return float(np.sqrt(var))

# Wavelength sensitivity at 457.2 nm: 0.4 pm / (2*(lam2_dam - 455.66 nm)) ~ 0.013% in d (negligible vs bg floor)
frac_lam_457 = 0.5 * (0.4e-3) / abs(lam2_dam - 1e7/E_CM["7p3/2"])
sig_a_to = _prop_alpha_direct_6s7p(np.hypot(frac_d_to, frac_lam_457), corr_R2=True)
sig_a_to_dc = _prop_alpha_direct_6s7p(np.hypot(frac_d_to_dc, frac_lam_457), corr_R2=True)
print(f"  Path 2 (Vapor-density-free Cs 6s blue tune-out wavelengths, vacuum fine-structure centroids):")
print(f"    Near 7p1/2: lambda_TO^(1) = {lam1_dam:.5f} nm (Damitz19) vs {lam1_tan:.5f} nm (Tan23) -> Delta = {(lam1_dam-lam1_tan)*1e3:+.1f} pm [dyn-core: {(lam1_dam_dc-lam1_tan_dc)*1e3:+.1f} pm]")
print(f"    Near 7p3/2: lambda_TO^(2) = {lam2_dam:.5f} nm (Damitz19) vs {lam2_tan:.5f} nm (Tan23) -> Delta = {(lam2_dam-lam2_tan)*1e3:+.1f} pm [dyn-core: {(lam2_dam_dc-lam2_tan_dc)*1e3:+.1f} pm]")
print(f"    Static-core bg at 457.2 nm: {bg_457:.2f} +/- {ebg_457:.2f} a_0^3 ({100*ebg_457/abs(bg_457):.2f}%) => floor d = {100*frac_d_to:.3f}% => full-cov sigma(alpha) = {sig_a_to:.3f} a_0^3")
print(f"    Dynamic-core+tail bg check: {bg_457_dc:.2f} +/- {ebg_457_dc:.2f} a_0^3 ({100*ebg_457_dc/abs(bg_457_dc):.2f}%) => floor d = {100*frac_d_to_dc:.3f}% => full-cov sigma(alpha) = {sig_a_to_dc:.3f} a_0^3")
assert abs((lam1_dam - lam1_tan)*1e3 - 20.1) < 0.3
assert abs((lam2_dam - lam2_tan)*1e3 - 13.6) < 0.3

sig_a_br_cor = _prop_alpha_direct_6s7p(0.00125, corr_R2=True)
sig_a_br_ind = _prop_alpha_direct_6s7p(0.00125, corr_R2=False)
print(f"  Path 3 (7p_J -> 6s / 7p_J -> 7s branching ratio <= 0.25%): full-cov sigma(alpha) = {sig_a_br_cor:.3f} (corr) / {sig_a_br_ind:.3f} (indep) a_0^3 (< 0.27 a_0^3)!")
assert sig_a_br_cor < 0.27 and sig_a_br_ind < 0.27

print("\nALL CHECKS PASSED SUCCESSFULLY (EXIT 0).")
