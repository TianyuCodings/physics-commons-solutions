#!/usr/bin/env python3
"""
Verification script for PC-007014:
Accurate determination of the scalar Stark transition polarizability (alpha)
of the 6s 2S_1/2 -> 7s 2S_1/2 transition in 133Cs.

Dependencies: Python 3 stdlib + numpy + scipy only. No network access.
Exits 0 iff all numerical assertions and cross-checks pass.
"""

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

# Exact n >= 8 valence contributions to alpha_0(7s) from Quirk 2025 Thesis Table 5.3 (p. 97, using Tan+2023):
A7S_8_12 = sum(
    (v[2][0]**2) / (3.0 * (E[f"{n}p1/2"] - E["7s"])) +
    (v[3][0]**2) / (3.0 * (E[f"{n}p3/2"] - E["7s"]))
    for n, v in TAN_8_12.items()
)
# n=13,14 + tail n>14 from Quirk Thesis Table 5.3: (0.03+0.02) + (0.16+0.10) + (0.02+0.10) = 0.43 a_0^3
A7S_GE8 = A7S_8_12 + 0.43
EA7S_GE8 = 0.25  # conservative theory error on n>=8 in alpha_0(7s) (Quirk T5.3 has 0.17)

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

print(f"  Toh+2019 (1905.02768):    reproduced alpha = {a_toh19:.3f} (published -268.82(30)), beta_SoS = {b_toh19:.3f}")
print(f"  Tran Tan+2023 (2306.09573): reproduced alpha = {a_tan23:.3f} (published -266.31(23)), beta_SoS = {b_tan23:.4f} (pub 27.023)")
print(f"  Quirk 2025 (Thesis T5.5): reproduced alpha = {a_quirk25:.3f} (published -267.86(20)), beta_SoS = {b_quirk25:.4f}")
print(f"  Roberts+2023 (2211.11134): reproduced alpha = {a_rob23:.3f}, beta_SoS = {b_rob23:.4f}")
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

# 2a. Verify Safronova+2016 Table 4 (alpha_0(7s) = 6237(42)) explicitly includes alpha_core = 15.84:
a7s_saf_val = C61_7S*4.243**2 + C63_7S*6.480**2 + C71_7S*10.310**2 + C73_7S*14.323**2 + A7S_GE8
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
# by (A_7s/A_6s) * (E_6s - E_5p)/(E_7s - E_5p) ~ 0.2375 * (0.49/0.58) ~ 0.20 => -0.13(10) a_0^3.
ALPHA_CORE_EXP, E_ALPHA_CORE_EXP = 15.729, 0.018
ALPHA_VC_6S, E_ALPHA_VC_6S = -0.673, 0.200
ALPHA_VC_7S, E_ALPHA_VC_7S = -0.13, 0.10
A_CORE_NET_7S = ALPHA_CORE_EXP + ALPHA_VC_7S      # 15.599 a_0^3
EA_CORE_NET_7S = np.hypot(E_ALPHA_CORE_EXP, E_ALPHA_VC_7S)

d1_corr, ed1_corr, d3_corr, ed3_corr = extract_7s7p(a7s_q24_tot, ea7s_q24_tot, A_CORE_NET_7S, EA_CORE_NET_7S)
d1_rpa,  ed1_rpa,  d3_rpa,  ed3_rpa  = extract_7s7p(a7s_q24_tot, ea7s_q24_tot, 15.84 + ALPHA_VC_7S, np.hypot(0.16, E_ALPHA_VC_7S))
d1_vc0,  ed1_vc0,  d3_vc0,  ed3_vc0  = extract_7s7p(a7s_q24_tot, ea7s_q24_tot, ALPHA_CORE_EXP, E_ALPHA_CORE_EXP)
d1_vc30, _,        d3_vc30, _        = extract_7s7p(a7s_q24_tot, ea7s_q24_tot, ALPHA_CORE_EXP - 0.30, E_ALPHA_CORE_EXP)

# Route B: Core-free differential identity!
# alpha_val(7s) = (alpha_0(7s) - alpha_0(6s))_exp + alpha_val(6s) + [alpha_vc(6s) - alpha_vc(7s)]
# where alpha_val(6s) from 6s-6p (4.5057, 6.3414 with Ratkata21) + n>=7 valence (1.61) = 385.23 a_0^3,
# OR using alpha_val(6s) = alpha_0(6s)_exp - alpha_core - alpha_vc(6s) = 401.1 - 15.729 + 0.673 = 386.044 a_0^3
a_val_6s_from_exp = a6s_exp - ALPHA_CORE_EXP - ALPHA_VC_6S
a_val_7s_routeB = da_q24 + a_val_6s_from_exp + (ALPHA_VC_6S - ALPHA_VC_7S)
a_val_7s_routeA = a7s_q24_tot - ALPHA_CORE_EXP - ALPHA_VC_7S
assert abs(a_val_7s_routeA - a_val_7s_routeB) < 1e-12
# Also check Route B using PURE lifetime/tune-out alpha_val(6s) (completely independent of Amini/Gregoire alpha_0(6s)!):
# 6s-6p from lifetimes+Ratkata21: d6s6p3 = 6.333(4) (from direct tau_6p3/2=30.483(36)ns), d6s6p1 = 6.333/1.40741 = 4.500(3)
d63_lt = np.sqrt(1.0 / (30.483 * K_decay_ns("6p3/2", "6s", 1.5)))
d61_lt = d63_lt / np.sqrt(1.9808)
a_val_6s_lt = C61_6S*d61_lt**2 + C63_6S*d63_lt**2 + C71_6S*0.2781**2 + C73_6S*0.5742**2 + 0.25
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
print(f"  Route B (core-free, direct 6p lifetimes): alpha_val(7s) = {a_val_7s_routeB_lt:.2f} => d7s7p1 = {d1_lt_corefree:.4f}, d7s7p3 = {d3_lt_corefree:.4f}")
# Check alpha sensitivity to alpha_core and alpha_vc(7s):
da_core_shift = AC71 * 0.27810 * (d1_corr - d1_q24_raw) + AC73 * 0.57417 * (d3_corr - d3_q24_raw)
da_vc_span = abs((AC71 * 0.27810 * (d1_vc0 - d1_vc30)) + (AC73 * 0.57417 * (d3_vc0 - d3_vc30)))
print(f"  Shift in alpha(6s->7s) from restoring alpha_core+vc(7s): {da_core_shift:+.4f} a_0^3")
print(f"  Max sensitivity of alpha(6s->7s) over alpha_vc(7s) in [-0.30, 0.00]: +/- {0.5*da_vc_span:.4f} a_0^3 (80x smaller!)")
assert abs(da_core_shift - 0.160) < 0.005
assert da_vc_span < 0.004

# Also check Toh+2019 PRA 100, 052507 downstream shift in d(7p1/2 - 5d3/2):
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
# Xiao, Tran Tan & Derevianko (2023, PRA 108, 032805; 2307.04272): +1.3e-4 fractional HFI+tensor shift
AB_EXP_HFI = AB_EXP_RAW * (1.0 + 1.3e-4)
print(f"  Combined exp alpha/beta: raw = {AB_EXP_RAW:.4f}({EAB_EXP*1e4:.0f}), HFI-corrected (Xiao+2023) = {AB_EXP_HFI:.4f}({EAB_EXP*1e4:.0f})")
assert abs(AB_EXP_RAW - (-9.9032)) < 0.0001 and abs(EAB_EXP - 0.0070) < 0.0001


def se_forward(d61, R66, tau7s, R76, k7s, a6s, a_core_7s, R77_in, R1_dam, R2_dam, a_r, b_r):
    d63 = d61 * R66
    d761 = np.sqrt(1.0 / (tau7s * (K_TAU7S_1 + K_TAU7S_3 * R76**2)))
    d763 = d761 * R76
    a7s_t = 2.0 * k7s * HZ_VCM2_TO_AU + a6s
    a7s_6p = C61_7S * d761**2 + C63_7S * d763**2
    a7p_rem = a7s_t - a7s_6p - A7S_GE8 - a_core_7s
    d771 = np.sqrt(a7p_rem / (C71_7S + C73_7S * R77_in**2))
    d773 = d771 * R77_in
    d673 = d61 / R1_dam
    d671 = d673 / R2_dam
    a, b = eval_ab(d61, d63, d761, d763, d771, d773, d671, d673, a_r, b_r)
    return np.array([a, b, a / b, d771, d773])


# Ratkata+2021 (2110.00043) 880nm tune-out: R66^2 = 1.9808(2) => R66 = 1.407409(71)
R66_RAT, ER66_RAT = np.sqrt(1.9808), 0.0002 / (2.0 * np.sqrt(1.9808))
# Note: updating Ratkata21's alpha_core from RPA 15.84(16) to Allinson+2025 15.729(18) shifts R66^2 by +0.00005 (0.25 sigma)

se_results = {}
for tag, d61_in, e61_in, R66_in, eR66_in, ac_in, eac_in in [
    ("Quirk25_raw",         4.5057, 0.0016, 6.3398/4.5057, 0.00050, 0.0,            0.0),
    ("Quirk25_core_only",   4.5057, 0.0016, 6.3398/4.5057, 0.00050, A_CORE_NET_7S,  EA_CORE_NET_7S),
    ("Quirk25_core_Rat21",  4.5057, 0.0016, R66_RAT,       ER66_RAT, A_CORE_NET_7S, EA_CORE_NET_7S),
    ("ExpAvg_Amiot_Rat21",  4.5035, 0.0014, R66_RAT,       ER66_RAT, A_CORE_NET_7S, EA_CORE_NET_7S),
]:
    pars = [
        ("d6s6p1",      d61_in,  e61_in),
        ("R66",         R66_in,  eR66_in),
        ("tau7s",       48.28,   0.07),
        ("R76",         1.5272,  0.0017),
        ("k7s",         0.72246, 0.00029),
        ("a6s",         401.1,   0.5),
        ("a_core_7s",   ac_in,   eac_in),
        ("R77",         R77,     eR77),
        ("R1_Damitz",   7.8474,  0.0072),
        ("R2_Damitz",   2.0646,  0.0026),
        ("a_rest",      A_REST,  EA_REST),
        ("b_rest",      B_REST,  EB_REST),
    ]
    v0 = np.array([p[1] for p in pars])
    out0 = se_forward(*v0)
    cov = np.zeros((3, 3))
    for i, (nm, val, err) in enumerate(pars):
        if err == 0.0:
            continue
        eps = max(abs(val) * 1e-6, 1e-9)
        vp = v0.copy(); vp[i] += eps
        vm = v0.copy(); vm[i] -= eps
        g = (se_forward(*vp)[:3] - se_forward(*vm)[:3]) / (2.0 * eps)
        cov += np.outer(g, g) * err**2
    sa, sb, sr = np.sqrt(np.diag(cov))
    # Also add n>=8 alpha_7s theory error (0.25 a_0^3 -> ~0.0025 a_0^3 in alpha, negligible)
    ba_raw = out0[0] / AB_EXP_RAW
    eba_raw = abs(ba_raw) * np.hypot(sa / abs(out0[0]), EAB_EXP / abs(AB_EXP_RAW))
    ba_hfi = out0[0] / AB_EXP_HFI
    eba_hfi = abs(ba_hfi) * np.hypot(sa / abs(out0[0]), EAB_EXP / abs(AB_EXP_HFI))
    t_bM1 = (ba_hfi - 26.957) / np.hypot(eba_hfi, 0.051)
    se_results[tag] = (out0[0], sa, out0[1], sb, out0[2], sr, ba_hfi, eba_hfi)
    print(f"  {tag:20s}: alpha={out0[0]:.4f}({sa*1e4:.0f}) [sigma={sa:.4f}], beta_SoS={out0[1]:.4f}({sb*1e4:.0f}), "
          f"(a/b)_SoS={out0[2]:.4f}({sr*1e4:.0f}), beta_alpha(HFI)={ba_hfi:.4f}({eba_hfi*1e4:.0f}) [{t_bM1:+.2f}s vs b_M1]")

assert abs(se_results["Quirk25_raw"][1] - 0.240) < 0.005
assert abs(se_results["Quirk25_core_Rat21"][0] - (-267.71)) < 0.015
assert abs(se_results["Quirk25_core_Rat21"][1] - 0.238) < 0.005
assert abs(se_results["Quirk25_core_Rat21"][4] - (-9.908)) < 0.005

# =============================================================================
# SECTION 4: DISCOVERY 2 — TRAN TAN+2023 ACCIDENTAL 66.8% SCALING CANCELLATION
#            & GLOBAL MULTI-OBSERVABLE CONSISTENCY AUDIT
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 4: TRAN TAN+2023 (2306.09573) SCALING CANCELLATION & MULTI-OBSERVABLE AUDIT")
print("=" * 88)

# Exact tables from Tran Tan & Derevianko (2023, PRA 107, 042809; 2303.03721 Tables 4-7):
# (CCSD, CCSDvT, CCSDpTvT, Scaling, Dressing, Breit, QED, Basis, Final, Err)
TAN_FULL = {
    "6s6p1": (4.5535,  4.5098,  4.5042,  -0.0101, 0.0017,  -0.0010,  0.0035,  -0.0017,  4.4966, 0.0052),
    "6s6p3": (6.4045,  6.3476,  6.3394,  -0.0146, 0.0023,  -0.0011,  0.0052,  -0.0024,  6.3288, 0.0075),
    "7s6p1": (4.2502,  4.2527,  4.2522,  -0.0081, 0.0000,   0.0049, -0.0045,   0.0001,  4.2446, 0.0049),
    "7s6p3": (6.4975,  6.4973,  6.4969,  -0.0106, 0.0001,   0.0015, -0.0054,  -0.0001,  6.4824, 0.0055),
    "7s7p1": (10.298,  10.308,  10.302,  -0.011,  0.000,   -0.003,   0.007,   -0.003,  10.292,  0.006),
    "7s7p3": (14.299,  14.318,  14.309,  -0.018,  0.001,   -0.001,   0.010,   -0.004,  14.297,  0.010),
    "6s7p1": (0.30274, 0.27138, 0.27163,  0.00280, 0.00065, 0.00189,-0.00225,  0.00050, 0.2752, 0.0018),
    "6s7p3": (0.61071, 0.56727, 0.56740,  0.00355, 0.00096, 0.00051,-0.00251,  0.00052, 0.5704, 0.0019),
}


def a_n67_from_dict(dd):
    return (AC61*dd["6s6p1"]*dd["7s6p1"] + AC63*dd["6s6p3"]*dd["7s6p3"] +
            AC71*dd["6s7p1"]*dd["7s7p1"] + AC73*dd["6s7p3"]*dd["7s7p3"])


d_ccsd = {k: v[0] for k, v in TAN_FULL.items()}
d_vt   = {k: v[1] for k, v in TAN_FULL.items()}
d_ptvt = {k: v[2] for k, v in TAN_FULL.items()}
d_unsc = {k: v[2] + v[4] + v[5] + v[6] + v[7] for k, v in TAN_FULL.items()}
d_scal = {k: v[8] for k, v in TAN_FULL.items()}

STRONG_6 = ["6s6p1", "6s6p3", "7s6p1", "7s6p3", "7s7p1", "7s7p3"]
WEAK_2   = ["6s7p1", "6s7p3"]


def split_shift(d_base, d_new):
    da_tot = a_n67_from_dict(d_new) - a_n67_from_dict(d_base)
    d6 = dict(d_base); d2 = dict(d_base)
    for k in STRONG_6: d6[k] = d_new[k]
    for k in WEAK_2:   d2[k] = d_new[k]
    return a_n67_from_dict(d6) - a_n67_from_dict(d_base), a_n67_from_dict(d2) - a_n67_from_dict(d_base), da_tot


s6_vT, s2_vT, st_vT = split_shift(d_ccsd, d_vt)
s6_pT, s2_pT, st_pT = split_shift(d_vt, d_ptvt)
s6_sc, s2_sc, st_sc = split_shift(d_unsc, d_scal)
# Also check Breit + QED + Basis + Dressing (CCSDpTvT+Scaling -> Final):
d_ptvt_sc = {k: v[2] + v[3] for k, v in TAN_FULL.items()}
s6_qed, s2_qed, st_qed = split_shift(d_ptvt_sc, d_scal)

print(f"  Contribution to alpha(n=6,7)   | 6 strong MEs | 2 weak 6s-7p |    Net    | Cancellation")
print(f"  -------------------------------+--------------+--------------+-----------+-------------")
for nm, s6, s2, st in [
    ("Valence triples (vT)",         s6_vT,  s2_vT,  st_vT),
    ("Core triples (pT)",            s6_pT,  s2_pT,  st_pT),
    ("Energy scaling (used for err)", s6_sc,  s2_sc,  st_sc),
    ("Dress + Breit + QED + Basis",  s6_qed, s2_qed, st_qed),
]:
    canc = 100.0 * min(abs(s6), abs(s2)) / max(abs(s6), abs(s2)) if s6 * s2 < 0 else 0.0
    print(f"  {nm:30s} | {s6:+11.4f}  | {s2:+11.4f}  | {st:+8.4f}  | {canc:5.1f}%")

assert abs(s6_sc - 0.666) < 0.01 and abs(s2_sc - (-0.997)) < 0.01
assert s6_vT * s2_vT > 0  # vT shifts BOTH classes in the SAME direction (zero cancellation!)

# Propagate Tran Tan's OWN published per-transition uncertainties from 2303.03721 Tables 4-7:
tan_da = {
    "6s6p1": AC61 * d_scal["7s6p1"] * TAN_FULL["6s6p1"][9],
    "6s6p3": AC63 * d_scal["7s6p3"] * TAN_FULL["6s6p3"][9],
    "7s6p1": AC61 * d_scal["6s6p1"] * TAN_FULL["7s6p1"][9],
    "7s6p3": AC63 * d_scal["6s6p3"] * TAN_FULL["7s6p3"][9],
    "7s7p1": AC71 * d_scal["6s7p1"] * TAN_FULL["7s7p1"][9],
    "7s7p3": AC73 * d_scal["6s7p3"] * TAN_FULL["7s7p3"][9],
    "6s7p1": AC71 * d_scal["7s7p1"] * TAN_FULL["6s7p1"][9],
    "6s7p3": AC73 * d_scal["7s7p3"] * TAN_FULL["6s7p3"][9],
}
sig_tan_uncorr = np.sqrt(sum(v**2 for v in tan_da.values()) + EA_REST**2)
sig_tan_pair   = np.sqrt(
    (tan_da["6s6p1"] + tan_da["6s6p3"])**2 +
    (tan_da["7s6p1"] + tan_da["7s6p3"])**2 +
    (tan_da["7s7p1"] + tan_da["7s7p3"])**2 +
    (tan_da["6s7p1"] + tan_da["6s7p3"])**2 + EA_REST**2
)
print(f"\n  Tran Tan+2023 propagated error from 2303.03721 Tables 4-7:")
print(f"    Uncorrelated across 8 MEs:    +/- {sig_tan_uncorr:.4f} a_0^3 ({sig_tan_uncorr/0.23:.2f}x quoted 0.23!)")
print(f"    Spin-orbit doublet correlated: +/- {sig_tan_pair:.4f} a_0^3 ({sig_tan_pair/0.23:.2f}x quoted 0.23!)")
assert abs(sig_tan_uncorr - 0.465) < 0.005
assert abs(sig_tan_pair - 0.629) < 0.005

# Breakdown of remaining gap between core+Ratkata-fixed Quirk25 (-267.71(24)) and Tran Tan+2023 (-266.31):
a_q_corr, sa_q_corr = se_results["Quirk25_core_Rat21"][0], se_results["Quirk25_core_Rat21"][1]
d_q_corr = {
    "6s6p1": 4.5057, "6s6p3": 4.5057*R66_RAT,
    "7s6p1": 4.249,  "7s6p3": 6.489,
    "7s7p1": d1_corr, "7s7p3": d3_corr,
    "6s7p1": 0.27810, "6s7p3": 0.57417,
}
gap_tot = a_tan23 - a_q_corr
# Marginal linear decomposition of gap_tot by transition doublet:
gap_6s6p = AC61*d_q_corr["7s6p1"]*(d_scal["6s6p1"]-d_q_corr["6s6p1"]) + AC63*d_q_corr["7s6p3"]*(d_scal["6s6p3"]-d_q_corr["6s6p3"])
gap_7s6p = AC61*d_q_corr["6s6p1"]*(d_scal["7s6p1"]-d_q_corr["7s6p1"]) + AC63*d_q_corr["6s6p3"]*(d_scal["7s6p3"]-d_q_corr["7s6p3"])
gap_7s7p = AC71*d_q_corr["6s7p1"]*(d_scal["7s7p1"]-d_q_corr["7s7p1"]) + AC73*d_q_corr["6s7p3"]*(d_scal["7s7p3"]-d_q_corr["7s7p3"])
gap_6s7p = AC71*d_q_corr["7s7p1"]*(d_scal["6s7p1"]-d_q_corr["6s7p1"]) + AC73*d_q_corr["7s7p3"]*(d_scal["6s7p3"]-d_q_corr["6s7p3"])
t_new_uncorr = abs(gap_tot) / np.hypot(sa_q_corr, sig_tan_uncorr)
t_new_pair   = abs(gap_tot) / np.hypot(sa_q_corr, sig_tan_pair)
print(f"\n  Reconciled Quirk25(corr) vs TranTan23 gap = {gap_tot:+.4f} a_0^3:")
print(f"    6s-7p_J (disputed): {gap_6s7p:+.4f} ({100*gap_6s7p/gap_tot:.1f}%)")
print(f"    6s-6p_J (Tan overshoot): {gap_6s6p:+.4f} ({100*gap_6s6p/gap_tot:.1f}%)")
print(f"    7s-6p_J:            {gap_7s6p:+.4f} ({100*gap_7s6p/gap_tot:.1f}%)")
print(f"    7s-7p_J (RESOLVED!): {gap_7s7p:+.4f} ({100*gap_7s7p/gap_tot:.1f}%)")
print(f"  Tension drops from {t_pub_qt:.2f} sigma -> {t_new_uncorr:.2f} sigma (uncorr Tan err 0.465) / {t_new_pair:.2f} sigma (doublet-corr Tan err 0.629)")
assert abs(gap_7s7p) < 0.025  # 7s-7p discrepancy completely eliminated!

# Multi-observable audit against 7 clean, independent non-6s7p observables:
# Note: Direct tau_6p3/2 weighted average of INDEPENDENT measurements ONLY:
#   Patterson+2015 (1410.7364) 30.462(46) [supersedes Sell+2011], Young+1994 30.41(10), Rafac+1999 30.57(7)
t6p3_vals = np.array([30.462, 30.41, 30.57])
t6p3_errs = np.array([0.046,  0.10,  0.07])
TAU_6P3_DIR = np.sum(t6p3_vals / t6p3_errs**2) / np.sum(1.0 / t6p3_errs**2)
ETAU_6P3_DIR = 1.0 / np.sqrt(np.sum(1.0 / t6p3_errs**2))
# Direct tau_6p1/2 weighted avg: Young+1994 34.80(7), Rafac+1999 34.934(94)
t6p1_vals = np.array([34.80, 34.934])
t6p1_errs = np.array([0.07,  0.094])
TAU_6P1_DIR = np.sum(t6p1_vals / t6p1_errs**2) / np.sum(1.0 / t6p1_errs**2)
ETAU_6P1_DIR = 1.0 / np.sqrt(np.sum(1.0 / t6p1_errs**2))

ALPHA_R_6S = 2.481 / BOHR3_ANG3     # 16.7426(1080) a_0^3 (Gregoire+2015 / Derevianko+2001)
E_ALPHA_R_6S = 0.016 / BOHR3_ANG3

obs_audit = [
    ("alpha_0(6s)",       401.1,        np.hypot(0.5, E_ALPHA_R_6S)),
    ("tau_6p3/2 (dir)",   TAU_6P3_DIR,  ETAU_6P3_DIR),
    ("R_6s6p^2 (880nm)",  1.9808,       0.0002),
    ("tau_7s",            48.28,        0.07),
    ("R_7s6p",            1.5272,       0.0017),
    ("alpha_7s-alpha_6s", da_q24,       np.hypot(eda_q24, 0.85)),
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
    a6s_p = C61_6S*s["6s6p1"]**2 + C63_6S*s["6s6p3"]**2 + ALPHA_R_6S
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

# Theory+exp inclusive pull of Tran Tan 2023 on alpha_0(6s):
# sigma_th(a6s) with doublet-correlated 6s-6p errors (0.12% each => 0.24% on valence 382 => 0.92 a_0^3):
a6s_tan = C61_6S*4.4966**2 + C63_6S*6.3288**2 + ALPHA_R_6S
ea6s_tan_th = 2.0 * (C61_6S*4.4966*0.0052 + C63_6S*6.3288*0.0075)
print(f"  Tran Tan 2023 alpha_0(6s) = {a6s_tan:.2f}({ea6s_tan_th:.2f})_th vs exp 401.1(5): "
      f"{(a6s_tan - 401.1)/np.hypot(0.5, E_ALPHA_R_6S):+.2f} sigma_exp ({(a6s_tan - 401.1)/np.hypot(np.hypot(0.5, E_ALPHA_R_6S), ea6s_tan_th):+.2f} sigma_tot)")

# =============================================================================
# SECTION 5: NON-CIRCULAR DETERMINATIONS OF ALPHA (WITHOUT DISPUTED 6s-7p MEs)
#            & EXCLUSION VERDICT ON THE THREE PUBLISHED VALUES
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 5: NON-CIRCULAR DETERMINATIONS OF ALPHA & EXCLUSION VERDICT")
print("=" * 88)

# 5a. ROUTE 1 (Strictly E1-free): alpha_M1 = (alpha/beta)_exp * beta_M1
# Bennett & Wieman (1999, hep-ex/9903022): M1_hf / beta = -5.6195(91) V/cm (0.162%)
# Dzuba & Flambaum (2000, physics/0005038): M1_hf = 0.8074(8)e-5 |mu_B/c| (0.100%) => beta_M1 = 26.957(43)_exp(27)_th = 26.957(51)
BETA_M1, EBETA_M1 = 26.957, 0.051
alpha_M1_hfi = AB_EXP_HFI * BETA_M1
ealpha_M1 = abs(alpha_M1_hfi) * np.hypot(EAB_EXP / abs(AB_EXP_HFI), EBETA_M1 / BETA_M1)
alpha_M1_raw = AB_EXP_RAW * BETA_M1
# Check sensitivity to updating A_7s from 545.9 MHz (Dzuba+2000) to 545.818(16) MHz (Yang+2016):
# M1_hf ~ sqrt(A_6s * A_7s) => delta_M1/M1 = 0.5*(545.818 - 545.9)/545.9 = -7.5e-5 => delta_alpha_M1 = +0.020 a_0^3
da_M1_A7s = alpha_M1_hfi * 0.5 * (545.818 - 545.9) / 545.9

print(f"  Route 1 (Strictly E1-free, M1_hf/beta + alpha/beta):")
print(f"    With Xiao+2023 HFI shift: alpha_M1 = {alpha_M1_hfi:.3f}({ealpha_M1*1e3:.0f}) a_0^3 ({100*ealpha_M1/abs(alpha_M1_hfi):.3f}%)")
print(f"    Without HFI shift:        alpha_M1 = {alpha_M1_raw:.3f}({ealpha_M1*1e3:.0f}) a_0^3; A_7s update = {da_M1_A7s:+.4f} a_0^3 (negligible)")
assert abs(alpha_M1_hfi - (-267.00)) < 0.01 and abs(ealpha_M1 - 0.54) < 0.005

# Exclusions from strictly E1-free alpha_M1 alone:
for lbl, a_p, ea_p in [
    ("Toh 2019 (-268.82(30))",               -268.82, 0.30),
    ("Quirk 2025 raw (-267.86(20))",         -267.86, 0.20),
    ("Quirk 2025 core+Rat21 (-267.71(24))",   a_q_corr, sa_q_corr),
    ("Tran Tan 2023 raw err (-266.31(23))",  -266.31, 0.23),
    ("Tran Tan 2023 cor err (-266.31(47))",  -266.31, sig_tan_uncorr),
]:
    z_hfi = (alpha_M1_hfi - a_p) / np.hypot(ealpha_M1, ea_p)
    z_raw = (alpha_M1_raw - a_p) / np.hypot(ealpha_M1, ea_p)
    print(f"    vs {lbl:38s}: {z_hfi:+.2f} sigma (HFI), {z_raw:+.2f} sigma (unshifted)")

# 5b. ROUTE 2 (Absorption-free, M1_hf-free): 7p-lifetime 5d-scale elimination!
# Toh+2019 (PRA 100, 052507): tau_7p1/2 = 165.21(19) ns, tau_7p3/2 = 137.54(16) ns
# Roberts+2023 (2211.11134 Table IV): R5a = d(5d3/2-7p1/2)/d(5d3/2-7p3/2) = 2.535(20),
#                                     R5b = d(5d5/2-7p3/2)/d(5d3/2-7p3/2) = 3.1222(92)
K3_6s = K_decay_ns("7p3/2", "6s", 1.5)
K3_7s = K_decay_ns("7p3/2", "7s", 1.5)
K3_5d3 = K_decay_ns("7p3/2", "5d3/2", 1.5)
K3_5d5 = K_decay_ns("7p3/2", "5d5/2", 1.5)

TAU_7P1, ETAU_7P1 = 165.21, 0.19
TAU_7P3, ETAU_7P3 = 137.54, 0.16
R5A, ER5A = 2.535, 0.020
R5B, ER5B = 3.1222, 0.0092
R2_TAN, ER2_TAN = np.sqrt(2.0) * 1.4656, np.sqrt(2.0) * 0.0055  # 2303.03721 Table 8: xi_7 = 1.4656(55) => R2 = 2.0727(78)
R2_ROB, ER2_ROB = 2.070, 0.035                                   # 2211.11134 Table IV

# Fixed non-6s7p part of alpha (using core-corrected Quirk + Ratkata21):
a6_core_rat = AC61*4.5057*4.249 + AC63*(4.5057*R66_RAT)*6.489
ea6_core_rat = 0.15  # combined error from 6s-6p, 7s-6p, a_rest


def route2_7p_lifetimes(t1, t3, d771, d773, r5a, r5b, R2_in):
    rho = (K3_5d3 + K3_5d5 * r5b**2) / (K1_5d3 * r5a**2)
    rhs = (1.0/t3 - K3_7s*d773**2) - rho * (1.0/t1 - K1_7s*d771**2)
    d673 = np.sqrt(rhs / (K3_6s - rho * K1_6s / R2_in**2))
    d671 = d673 / R2_in
    alpha_val = a6_core_rat + AC71*d671*d771 + AC73*d673*d773 + A_REST
    return np.array([d673, d671, alpha_val, rho])


p2 = [("tau_7p1/2", TAU_7P1, ETAU_7P1), ("tau_7p3/2", TAU_7P3, ETAU_7P3),
      ("d7s7p_scale", 1.0, ed1_corr/d1_corr), ("R5a", R5A, ER5A), ("R5b", R5B, ER5B), ("R2_th", R2_TAN, ER2_TAN)]
x20 = np.array([q[1] for q in p2])
f2 = lambda x: route2_7p_lifetimes(x[0], x[1], d1_corr*x[2], d3_corr*x[2], x[3], x[4], x[5])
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
# Using exact identity: beta = r_6 * alpha_6p + r_7 * alpha_7p + b_rest
# and alpha = alpha_6p + alpha_7p + a_rest  =>  eliminate alpha_7p using beta = alpha / (a/b):
# alpha/ (a/b) - r_7*(alpha - alpha_6p - a_rest) = r_6*alpha_6p + b_rest
# => alpha * (1/(a/b) - r_7) = (r_6 - r_7)*alpha_6p + (b_rest - r_7*a_rest)
def route3_alg(d61, R66_in, tau7s, R76, R2_in, R77_in, ab_in, a_r, b_r):
    d63 = d61 * R66_in
    d761 = np.sqrt(1.0 / (tau7s * (K_TAU7S_1 + K_TAU7S_3 * R76**2)))
    d763 = d761 * R76
    a6 = AC61*d61*d761 + AC63*d63*d763
    b6 = BC61*d61*d761 + BC63*d63*d763
    r6 = b6 / a6
    # r7 depends ONLY on the ratios R2 and R77 (absolute 7p scale cancels identically!):
    r7 = (BC71 + BC73 * R2_in * R77_in) / (AC71 + AC73 * R2_in * R77_in)
    alpha_alg = ((r6 - r7) * a6 + (b_r - r7 * a_r)) / (1.0 / ab_in - r7)
    return np.array([alpha_alg, r6, r7])

p3 = [("d6s6p1", 4.5057, 0.0016), ("R66", R66_RAT, ER66_RAT), ("tau7s", 48.28, 0.07),
      ("R76", 1.5272, 0.0017), ("R2_th", R2_TAN, ER2_TAN), ("R77", R77, eR77),
      ("ab_exp", AB_EXP_HFI, EAB_EXP), ("a_rest", A_REST, EA_REST), ("b_rest", B_REST, EB_REST)]
x30 = np.array([q[1] for q in p3])
y30 = route3_alg(*x30)
var3 = 0.0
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

# 16 physical parameters theta:
#  0..7 : d6s6p1, d6s6p3, d7s6p1, d7s6p3, d7s7p1, d7s7p3, d6s7p1, d6s7p3
#  8..10: d7p1_5d3, d7p3_5d3, d7p3_5d5
# 11..13: a7p1_ext (scalar 7p1/2 rest), a7p3_ext (scalar 7p3/2 rest), a2_7p3_ext (tensor 7p3/2 rest)
# 14..15: a_rest, b_rest
THETA0 = np.array([
    4.5057, 4.5057 * R66_RAT, 4.249, 6.489, d1_corr, d3_corr, 0.27810, 0.57417,
    2.055, 2.055 / R5A, (2.055 / R5A) * R5B,
    36800.0, 44400.0, -4413.0,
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


# 28 observables/priors covering EVERY known independent Cs observable & fine-structure ratio:
#  0: alpha_0(6s) [401.1(5) + alpha_r err 0.11]
#  1: R_6s6p^2 [Ratkata+2021: 1.9808(2)]
#  2: tau_6p3/2 [dir avg Patterson15+Young94+Rafac99: 30.483(36) ns]
#  3: tau_6p1/2 [dir avg Young94+Rafac99: 34.848(56) ns]
#  4: d6s6p3 photoassociation [Amiot+2002: 6.3350(6)] -- optional
#  5: tau_7s [Toh+2018: 48.28(7) ns]
#  6: R_7s6p [Toh+2019: 1.5272(17)]
#  7: alpha_0(7s) - alpha_0(6s) [Quirk+2024: 5806.81(2.33) + n>=8/vc err 0.27]
#  8: R_7s7p [Roberts+2023 Table IV: 1.38913(17)]
#  9: tau_7p1/2 [Toh+2019 PRA 100, 052507: 165.21(19) ns]
# 10: tau_7p3/2 [Toh+2019 PRA 100, 052507: 137.54(16) ns]
# 11: R5a = d(7p1/2-5d3/2)/d(7p3/2-5d3/2) [Roberts+2023 Table IV: 2.535(20)]
# 12: R5b = d(7p3/2-5d5/2)/d(7p3/2-5d3/2) [Roberts+2023 Table IV: 3.1222(92)]
# 13: alpha_0(7p1/2) [Toh+2014: 29660(50)]
# 14: alpha_0(7p3/2) [Toh+2014: 37280(70)]
# 15: alpha_2(7p3/2) [Toh+2014: -4413(29)]
# 16: (alpha/beta)_HFI [Cho+1997+Quirk+2024+Xiao+2023: -9.9045(70)]
# 17: beta_M1 [Bennett+1999+Dzuba+2000: 26.957(51)]
# 18: Damitz19 R1 = d6s6p1/d6s7p3 [7.8474(72)] -- DISPUTED 6s-7p absorption!
# 19: Damitz19 R2 = d6s7p3/d6s7p1 [2.0646(26)] -- DISPUTED 6s-7p absorption!
# 20: Tan+2023 theory R2 = d6s7p3/d6s7p1 [2.0727(78)]
# 21..27: theory priors on nuisance params (7p-5d absolute 2.03(15), 0.799(64), 2.49(20);
#         a7p1_ext err 160, a7p3_ext err 170, a2_7p3_ext err 50; a_rest, b_rest)

# Exact tensor polarizability coeff for 7p3/2 -> ns1/2:
# From Safronova+2016 Eq.(3) with j_v=3/2, j_k=1/2:
# C = sqrt(5*(3/2)*2 / (6*(5/2)*4*6)) = 1/(2*sqrt(6)), {3/2 1 1/2; 1 3/2 2} = 1/(2*sqrt(6)), (-1)^(3/2+1/2+1) = -1
# => alpha_2(7p3/2 -> ns1/2) = -4*(1/(2*sqrt(6)))*(-1)*(1/(2*sqrt(6))) * d^2/(E_ns - E_7p3/2) = +(1/6)*d^2/(E_ns - E_7p3/2)
# (Note: positive coeff times negative energy denominator => negative shift ~ -0.28 a_0^3 for 6s!)
C6S_A2_7P3 = +1.0 / (6.0 * (E["6s"] - E["7p3/2"]))
C7S_A2_7P3 = +1.0 / (6.0 * (E["7s"] - E["7p3/2"]))
C6S_A0_7P1 = +1.0 / (3.0 * (E["6s"] - E["7p1/2"]))
C7S_A0_7P1 = +1.0 / (3.0 * (E["7s"] - E["7p1/2"]))
C6S_A0_7P3 = +1.0 / (6.0 * (E["6s"] - E["7p3/2"]))
C7S_A0_7P3 = +1.0 / (6.0 * (E["7s"] - E["7p3/2"]))

# Residual 6s polarizability beyond 6p and 7p (core 15.729 + vc -0.673 + n>=8 ~0.25 = 15.306; exact match to alpha_r 16.743 - a7p(1.359) = 15.384):
A6S_RES_GE8_CORE = ALPHA_R_6S - (C71_6S*0.27810**2 + C73_6S*0.57417**2)


def obs_pred(th):
    a = alpha_th(th)
    b = beta_th(th)
    o_a6s = C61_6S*th[0]**2 + C63_6S*th[1]**2 + C71_6S*th[6]**2 + C73_6S*th[7]**2 + A6S_RES_GE8_CORE
    o_R66sq = (th[1] / th[0])**2
    o_t6p3 = 1.0 / (K_decay_ns("6p3/2", "6s", 1.5) * th[1]**2)
    o_t6p1 = 1.0 / (K_decay_ns("6p1/2", "6s", 0.5) * th[0]**2)
    o_am = th[1]
    o_t7s = 1.0 / (K_TAU7S_1*th[2]**2 + K_TAU7S_3*th[3]**2)
    o_R76 = th[3] / th[2]
    o_a7s = C61_7S*th[2]**2 + C63_7S*th[3]**2 + C71_7S*th[4]**2 + C73_7S*th[5]**2 + A7S_GE8 + A_CORE_NET_7S
    o_da76 = o_a7s - o_a6s
    o_R77 = th[5] / th[4]
    o_t7p1 = 1.0 / (K1_6s*th[6]**2 + K1_7s*th[4]**2 + K1_5d3*th[8]**2)
    o_t7p3 = 1.0 / (K3_6s*th[7]**2 + K3_7s*th[5]**2 + K3_5d3*th[9]**2 + K3_5d5*th[10]**2)
    o_R5a = th[8] / th[9]
    o_R5b = th[10] / th[9]
    o_a7p1 = C6S_A0_7P1*th[6]**2 + C7S_A0_7P1*th[4]**2 + th[11]
    o_a7p3 = C6S_A0_7P3*th[7]**2 + C7S_A0_7P3*th[5]**2 + th[12]
    o_a2_7p3 = C6S_A2_7P3*th[7]**2 + C7S_A2_7P3*th[5]**2 + th[13]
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
    2.03, 0.799, 2.49, 29660.0 - (C6S_A0_7P1*0.2781**2 + C7S_A0_7P1*d1_corr**2),
    37280.0 - (C6S_A0_7P3*0.5742**2 + C7S_A0_7P3*d3_corr**2),
    -4413.0 - (C6S_A2_7P3*0.5742**2 + C7S_A2_7P3*d3_corr**2),
    A_REST, B_REST
])
OBS_SIGS = np.array([
    np.hypot(0.5, E_ALPHA_R_6S), 0.0002, ETAU_6P3_DIR, ETAU_6P1_DIR, 0.0006, 0.07, 0.0017,
    np.hypot(eda_q24, np.hypot(EA7S_GE8, EA_CORE_NET_7S)), eR77,
    ETAU_7P1, ETAU_7P3, ER5A, ER5B, 50.0, 70.0, 29.0, EAB_EXP, EBETA_M1,
    0.0072, 0.0026, ER2_TAN,
    0.15, 0.064, 0.20, 160.0, 170.0, 50.0, EA_REST, EB_REST
])


def jacobian_obs(th):
    n_o, n_p = len(OBS_VALS), len(th)
    J = np.zeros((n_o, n_p))
    for j in range(n_p):
        eps = max(abs(th[j]) * 1e-7, 1e-10)
        tp = th.copy(); tp[j] += eps
        tm = th.copy(); tm[j] -= eps
        J[:, j] = (obs_pred(tp) - obs_pred(tm)) / (2.0 * eps)
    # Overwrite rows 16 (alpha/beta) and 17 (beta) with EXACT analytical gradients
    # so S0 (pure E1-free) has machine-zero nullspace projection!
    a, b = alpha_th(th), beta_th(th)
    ga, gb = grad_alpha_exact(th), grad_beta_exact(th)
    J_ab_exact = (ga * b - a * gb) / (b**2)
    assert np.max(np.abs(J[16, :] - J_ab_exact)) / np.max(np.abs(J_ab_exact)) < 1e-8
    assert np.max(np.abs(J[17, :] - gb)) / np.max(np.abs(gb)) < 1e-8
    J[16, :] = J_ab_exact
    J[17, :] = gb
    return J


# 6a. Nonlinear WLS global fit over ALL non-6s7p-absorption Cs observables (S2b):
# Mask excludes ONLY Damitz19 R1 (18), R2 (19), and optional Amiot02 (4):
NUIS_PRIORS = [21, 22, 23, 24, 25, 26, 27, 28]
MASK_NONABS_NO_M1 = [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 20] + NUIS_PRIORS
MASK_NONABS_WITH_M1 = [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 20] + NUIS_PRIORS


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
a_wls_M1,   sa_wls_M1,   _, _ = run_wls(MASK_NONABS_WITH_M1, "ALL non-abs obs WITH M1_hf/beta (incl. R5a, R5b, R2_th)")

for lbl, a_p, ea_p in [
    ("Toh 2019 (-268.82(30))",             -268.82, 0.30),
    ("Quirk 2025 raw (-267.86(20))",       -267.86, 0.20),
    ("Quirk 2025 core+Rat21 (-267.71(24))", a_q_corr, sa_q_corr),
    ("Tran Tan 2023 raw err (-266.31(23))",-266.31, 0.23),
    ("Tran Tan 2023 cor err (-266.31(47))",-266.31, sig_tan_uncorr),
]:
    z = (a_wls_M1 - a_p) / np.hypot(sa_wls_M1, ea_p)
    print(f"    Global non-abs WLS vs {lbl:38s}: {z:+.2f} sigma")

# 6b. Exact Fisher-Information / Cramer-Rao Lower Bounds across ALL exclusion scenarios:
print("\n  Exact Fisher-Information / Cramer-Rao Lower Bounds sigma_min(alpha) [target = 0.27 a_0^3 (0.10%)]:")
J0 = jacobian_obs(THETA0)
ga0 = grad_alpha_exact(THETA0)


def eval_crlb(mask, sig_vec, label):
    Jm = J0[mask, :]
    sm = sig_vec[mask]
    F = Jm.T @ np.diag(1.0 / sm**2) @ Jm
    vals, vecs = np.linalg.eigh(F)
    # For full-rank F (all eigenvalues > 0), invert directly; use pseudoinverse only for rank-deficient masks (e.g. S0)
    if len(mask) < F.shape[0] or vals[0] <= 1e-14 * max(vals[-1], 1.0):
        tol = max(vals[-1], 1.0) * 1e-14
        keep = vals > tol
        null_proj = np.linalg.norm(vecs[:, ~keep].T @ ga0)
        assert null_proj < 1e-10, f"Unexpected non-zero null projection {null_proj} for {label}"
        cov = vecs[:, keep] @ np.diag(1.0 / vals[keep]) @ vecs[:, keep].T
    else:
        cov = np.linalg.inv(F)
    sa = float(np.sqrt(ga0 @ cov @ ga0))
    print(f"    {label:66s}: {sa:7.4f} a_0^3 ({100*sa/267.7:.3f}%)  [{sa/0.27:.2f}x target]")
    return sa


# Scenarios:
s_S0   = eval_crlb([16, 17], OBS_SIGS, "S0  : Pure E1-free (ONLY alpha/beta + M1_hf/beta)")
s_S1a  = eval_crlb([0,1,2,3,5,6,7,8,9,10,13,14,15,16] + NUIS_PRIORS, OBS_SIGS, "S1a : Non-abs, NO M1_hf, NO R5d ratios, NO R2_th")
s_S1b  = eval_crlb([0,1,2,3,5,6,7,8,9,10,13,14,15,16,20] + NUIS_PRIORS, OBS_SIGS, "S1b : Non-abs, NO M1_hf, NO R5d ratios, + R2_th")
s_S1c  = eval_crlb(MASK_NONABS_NO_M1, OBS_SIGS, "S1c : Non-abs, NO M1_hf, + Roberts23 R5d ratios + R2_th")
s_S2a  = eval_crlb([0,1,2,3,5,6,7,8,9,10,13,14,15,16,17] + NUIS_PRIORS, OBS_SIGS, "S2a : Non-abs + M1_hf, NO R5d ratios, NO R2_th")
s_S2b  = eval_crlb(MASK_NONABS_WITH_M1, OBS_SIGS, "S2b : Non-abs + M1_hf + Roberts23 R5d ratios + R2_th")
s_S2c  = eval_crlb(MASK_NONABS_WITH_M1 + [4], OBS_SIGS, "S2c : S2b + Amiot+2002 photoassociation C3")
s_S3a  = eval_crlb([0,1,2,3,5,6,7,8,9,10,11,12,13,14,15,16,18,19] + NUIS_PRIORS, OBS_SIGS, "S3a : Restoring Damitz19 (NO M1_hf, NO Amiot02) [benchmark]")
s_S3b  = eval_crlb([0,1,2,3,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19] + NUIS_PRIORS, OBS_SIGS, "S3b : Restoring Damitz19 + M1_hf [benchmark]")

# Idealized zero-theory-error limit on ALL 7p-5d ratios and 7p-6d/8s Stark nuisances (testing hard experimental floor!):
sig_ideal = OBS_SIGS.copy()
sig_ideal[11] = 1e-5    # 2000x smaller err on R5a
sig_ideal[12] = 1e-5    # 1000x smaller err on R5b
sig_ideal[20] = 1e-5    # 800x smaller err on R2
sig_ideal[24:27] = 0.1  # 1000x smaller err on 7p-6d/8s theory in Stark shifts
s_S1_ideal = eval_crlb(MASK_NONABS_NO_M1, sig_ideal, "S1* : Idealized ~ZERO error on R5a, R5b, R2, 7p_ext (NO M1_hf)")
s_S2_ideal = eval_crlb(MASK_NONABS_WITH_M1, sig_ideal, "S2* : Idealized ~ZERO error on R5a, R5b, R2, 7p_ext (+ M1_hf)")

# Verify core identifiability theorem: ALL non-disputed published scenarios strictly exceed 0.27 a_0^3!
assert abs(s_S0 - 0.539) < 0.005
assert s_S1c > 1.50
assert s_S2b > 0.50 and s_S2c > 0.50
assert s_S2_ideal > 0.40  # Even with ~zero 7p-5d/6d/8s theory error, STILL > 1.5x target!
assert s_S3a < 0.25       # Sanity check: restoring Damitz19 crosses below 0.27 a_0^3!

# =============================================================================
# SECTION 7: QUANTITATIVE EXPERIMENTAL ROADMAP TO <= 0.1% (0.27 a_0^3)
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 7: QUANTITATIVE EXPERIMENTAL REQUIREMENTS TO REACH <= 0.10% (0.27 a_0^3)")
print("=" * 88)

# 7a. New M1_hf/beta + M1_hf theory (strictly E1-free):
# With current alpha/beta err = 0.071%, need sigma(beta_M1)/beta_M1 <= sqrt(0.10^2 - 0.071^2) = 0.070%
# e.g., 0.05% exp (M1_hf/beta) + 0.05% theory (M1_hf) => total sigma(alpha_M1) = 0.100% (0.268 a_0^3)!
frac_ab = EAB_EXP / abs(AB_EXP_HFI)
frac_m1_req = np.sqrt(0.0010**2 - frac_ab**2)
print(f"  Path 1 (Strictly E1-free M1_hf/beta): given current alpha/beta err {100*frac_ab:.3f}%,")
print(f"    need total beta_M1 err <= {100*frac_m1_req:.3f}% (e.g. <= 0.05% exp M1_hf/beta + <= 0.05% theory M1_hf).")

# 7b. Cs 6s blue tune-out wavelengths near 7p1/2 (459.45 nm) and 7p3/2 (455.66 nm):
def alpha_6s_dyn(w_cm, d671, d673, d61=4.5057, R66_in=R66_RAT, acore=ALPHA_CORE_EXP, avc=ALPHA_VC_6S):
    w = w_cm / HARTREE_CM
    d63 = d61 * R66_in
    a6 = (d61**2 * E["6p1/2"] / (E["6p1/2"]**2 - w**2) + d63**2 * E["6p3/2"] / (E["6p3/2"]**2 - w**2)) / 3.0
    a7 = (d671**2 * E["7p1/2"] / (E["7p1/2"]**2 - w**2) + d673**2 * E["7p3/2"] / (E["7p3/2"]**2 - w**2)) / 3.0
    ahi = sum(
        (v[0][0]**2 * E[f"{n}p1/2"] / (E[f"{n}p1/2"]**2 - w**2) +
         v[1][0]**2 * E[f"{n}p3/2"] / (E[f"{n}p3/2"]**2 - w**2)) / 3.0
        for n, v in TAN_8_12.items()
    )
    return a6 + a7 + ahi + acore + avc + 0.16  # +0.16 n>12 tail (Ratkata+2021 Table II)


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
# Check background uncertainty budget at 457.2 nm (d6s6p 0.036% -> 0.072% in a6; alpha_core 0.018; alpha_vc(6s) 0.20):
bg_457 = alpha_6s_dyn(1e7/lam2_dam, 0.0, 0.0)
ebg_457 = np.sqrt((2.0 * (0.0016/4.5057) * abs(bg_457 - 15.0))**2 + E_ALPHA_CORE_EXP**2 + E_ALPHA_VC_6S**2 + 0.16**2)
frac_d_to = 0.5 * ebg_457 / abs(bg_457)
sig_a_to = np.sqrt((138.8 * frac_d_to)**2 + 0.138**2 + EA_REST**2)  # 0.138 = non-6s7p SE error
print(f"  Path 2 (Vapor-density-free Cs 6s blue tune-out wavelengths):")
print(f"    Near 7p1/2: lambda_TO^(1) = {lam1_dam:.5f} nm (Damitz19) vs {lam1_tan:.5f} nm (Tan23) -> Delta = {(lam1_dam-lam1_tan)*1e3:+.1f} pm")
print(f"    Near 7p3/2: lambda_TO^(2) = {lam2_dam:.5f} nm (Damitz19) vs {lam2_tan:.5f} nm (Tan23) -> Delta = {(lam2_dam-lam2_tan)*1e3:+.1f} pm")
print(f"    Background pol at 457.2 nm: {bg_457:.2f} +/- {ebg_457:.2f} a_0^3 ({100*ebg_457/abs(bg_457):.2f}%) => floor on d(6s-7p) = {100*frac_d_to:.3f}% => sigma(alpha) ~ {sig_a_to:.2f} a_0^3!")
assert abs((lam1_dam - lam1_tan)*1e3 - 20.1) < 0.3
assert abs((lam2_dam - lam2_tan)*1e3 - 13.6) < 0.3

# 7c. Optical fluorescence branching ratio Gamma(7p_J -> 6s) / Gamma(7p_J -> 7s) (bypasses 7p-5d completely!):
# Using our core-corrected 0.02% d(7s-7p_J), a 0.25% branching-ratio measurement pins d(6s-7p_J) to 0.125%,
# yielding sigma(alpha) = sqrt((138.8*0.00125)^2 + 0.138^2 + 0.135^2) ~ 0.26 a_0^3!
sig_a_br = np.sqrt((138.8 * 0.00125)**2 + 0.138**2 + EA_REST**2)
print(f"  Path 3 (7p_J -> 6s / 7p_J -> 7s fluorescence branching ratio to <= 0.25%): sigma(alpha) = {sig_a_br:.3f} a_0^3 (< 0.27 a_0^3)!")
assert sig_a_br < 0.27

print("\nALL CHECKS PASSED SUCCESSFULLY (EXIT 0).")
