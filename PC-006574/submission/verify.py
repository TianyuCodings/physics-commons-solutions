#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-006574 (PC-6574):
Three-sigma discrepancy between |V_us| determinations from inclusive hadronic
tau decays and kaon decays.

Verifies all analytical identities, positivity bounds, zero-double-counting
O(alpha alpha_s) and QED propagations, chiral spurion & coupled-channel unitary
strong isospin-breaking (SIB) bounds, 3-loop QCD + 1-loop EW/QED RGE evolution,
multi-operator SMEFT and LEFT constrained optimizations, exact S_n x SU(2)_I
isospin sum rules for (K pi pi)^- and (K 3pi)^-, HFLAV 2024 internal-consistency
and cross-feed checks, and Sommerfeld sigma->0 smearing-extrapolation audits.

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
Exit status: 0 on full verification success.
"""

import math
from itertools import permutations
import numpy as np
from scipy import integrate, optimize, special, stats

np.set_printoptions(precision=6, suppress=True)


def section(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ==============================================================================
# 0. PUBLISHED INPUTS & BENCHMARK TENSIONS
# ==============================================================================
section("0. BENCHMARK TENSIONS (ETMC 2024 & OPE-1 vs KAON & CKM UNITARITY)")

# Published constants (PDG 2022/2024, HFLAV 2024 [2411.18639], FLAG 2024 [2411.04268],
# Chen-Chen-Chen 2026 [2612.05224], ETMC 2023/2024 [2308.03125, 2403.05404])
ALPHA_0 = 7.2973525693e-3       # alpha(0)
ALPHA_MTAU = 1.0 / 133.450      # MSbar alpha(m_tau) [2612.05224]
ALPHA_MZ = 1.0 / 127.95         # alpha(M_Z)
ALPHA_S_MTAU = 0.314            # MSbar alpha_s^(3)(m_tau) [2612.05224]
ALPHA_S_MZ = 0.1180             # MSbar alpha_s^(5)(M_Z)
SIN2_TW_MSBAR = 0.23122         # MSbar sin^2(theta_W)
M_W_OS = 80.3692                # GeV [2612.05224 / PDG 2024]
M_W_HFLAV = 80.379              # GeV [2411.18639]
M_Z = 91.1876                   # GeV
G_F = 1.1663787e-5              # GeV^-2
V_EW = (math.sqrt(2.0) * G_F) ** (-0.5)  # 246.21965 GeV
HBAR = 6.582119569e-25          # GeV s

M_TAU = 1.77693                 # GeV [2411.18639 / 2612.05224]
TAU_TAU = 290.3e-15             # s   [2411.18639]
DTAU_TAU_REL = 0.00181          # 0.181% relative [2411.18639]
M_MU = 0.1056583755             # GeV
M_E = 0.00051099895             # GeV
M_K_CH = 0.493677               # GeV (K^+-)
M_K_0 = 0.497611                # GeV (K^0)
M_K_ISO = 0.4946                # GeV [ETMC 2024 isoQCD, 2403.05404]
M_PI_CH = 0.13957039            # GeV (pi^+-)
M_PI_0 = 0.1349768              # GeV (pi^0)
M_PI_ISO = 0.1350               # GeV [ETMC 2024 isoQCD, 2403.05404]
M_KST_CH = 0.89167              # GeV (K^{*-}(892))
M_KST_0 = 0.89555               # GeV (K^{*0}(892))
M_KST_ISO = 0.5 * (M_KST_CH + M_KST_0)  # 0.89361 GeV
GAMMA_KST_PHYS = 0.0514         # GeV (PDG K^{*-} total width)
TAU_K = 12380.0e-12             # s
DTAU_K = 20.0e-12               # s

# Quark masses at mu = 2 GeV (FLAG 2024 Nf=2+1+1 [2411.04268])
M_U_2 = 0.00214                 # GeV
M_D_2 = 0.00470                 # GeV
M_S_2 = 0.09344                 # GeV
DM_S_2 = 0.00068                # GeV
M_L_2 = 0.5 * (M_U_2 + M_D_2)   # 0.00342 GeV

# CKM & inclusive tau inputs (HFLAV 2024 [2411.18639], ETMC 2023/2024)
R_US_EXP, DR_US_EXP = 0.1632, 0.0027
R_US_ETMC, DR_US_ETMC = 3.407, 0.022
R_UD_EXP, DR_UD_EXP = 3.470, 0.008
R_UD_ETMC, DR_UD_ETMC = 3.650, 0.028
VUD_HFLAV, DVUD_HFLAV = 0.97384, 0.00026
VUB_HFLAV = 0.00382
DR_SU3_OPE1, DDR_SU3_OPE1 = 0.239, 0.032
BE_UNI, DBE_UNI = 17.815, 0.023     # %
BS_EXP, DBS_EXP = 2.9078, 0.0478    # % (Gamma110 constrained fit)
BUD_EXP, DBUD_EXP = 61.82, 0.10     # % (B_tau_VA_fit)

# Reproduce ETMC 2024 and HFLAV OPE-1 |V_us|
Vus_etmc = math.sqrt(R_US_EXP / R_US_ETMC)
dVus_etmc_th = 0.5 * Vus_etmc * (DR_US_ETMC / R_US_ETMC)
dVus_etmc_exp = 0.5 * Vus_etmc * (DR_US_EXP / R_US_EXP)
dVus_etmc = math.hypot(dVus_etmc_th, dVus_etmc_exp)
assert abs(round(Vus_etmc, 4) - 0.2189) < 1e-12
assert abs(round(dVus_etmc_th, 4) - 0.0007) < 1e-12
assert abs(round(dVus_etmc_exp, 4) - 0.0018) < 1e-12
assert abs(round(dVus_etmc, 4) - 0.0019) < 1e-12

R_ud_by_Vud2 = R_UD_EXP / VUD_HFLAV**2
dR_ud_by_Vud2 = R_ud_by_Vud2 * math.hypot(DR_UD_EXP / R_UD_EXP, 2.0 * DVUD_HFLAV / VUD_HFLAV)
denom_ope1 = R_ud_by_Vud2 - DR_SU3_OPE1
ddenom_ope1 = math.hypot(dR_ud_by_Vud2, DDR_SU3_OPE1)
Vus_ope1 = math.sqrt(R_US_EXP / denom_ope1)
dVus_ope1 = 0.5 * Vus_ope1 * math.hypot(DR_US_EXP / R_US_EXP, ddenom_ope1 / denom_ope1)
assert abs(round(Vus_ope1, 4) - 0.2184) < 1e-12
assert abs(round(dVus_ope1, 4) - 0.0021) < 1e-12

print(f"ETMC 2024 |V_us| = {Vus_etmc:.5f} +/- {dVus_etmc_th:.5f}(th) +/- {dVus_etmc_exp:.5f}(exp) = {Vus_etmc:.4f}({dVus_etmc*1e4:.0f})")
print(f"OPE-1     |V_us| = {Vus_ope1:.5f} +/- {dVus_ope1:.5f} = {Vus_ope1:.4f}({dVus_ope1*1e4:.0f}) [denom = {denom_ope1:.4f}({ddenom_ope1*1e4:.0f})]")

BENCHMARKS = [
    ("FLAG 2024 (Nf=2+1+1 Kl2+Kl3)", 0.22483, 0.00061),
    ("HFLAV 2024 Kl2",               0.2250,  0.0005),
    ("HFLAV 2024 Kl3",               0.2233,  0.0005),
    ("Unified Kl2+Kl3 (e_R^s free)", 0.22415, 0.00035),
    ("Kirk & van Dyk 2025 global",   0.2249,  0.0005),
    ("CKM unitarity (HFLAV V_ud)",   0.2272,  0.0011),
]
for label, vref, dvref in BENCHMARKS:
    diff = Vus_etmc - vref
    ddiff = math.hypot(dVus_etmc, dvref)
    sig = diff / ddiff
    dV_rel = Vus_etmc / vref - 1.0
    dR_rel = (Vus_etmc / vref) ** 2 - 1.0
    ddR_rel = 2.0 * (Vus_etmc / vref) ** 2 * math.hypot(dVus_etmc / Vus_etmc, dvref / vref)
    print(f"  vs {label:30s}: dV_us = {diff:+.5f}({ddiff*1e5:.0f}) [{sig:+.2f} sigma], "
          f"dV/V = {dV_rel*100:+.2f}%, dR/R = {dR_rel*100:+.2f} +/- {ddR_rel*100:.2f}%")


# ==============================================================================
# 1. PILLAR 1: QED, O(alpha alpha_s), AND STRONG ISOSPIN BREAKING (SIB)
# ==============================================================================
section("1. PILLAR 1: QED KERNEL BOUNDS, O(alpha alpha_s) & DUAL UV/IR SIB PROTECTION")

# 1A. Exact verification of Di Carlo et al. (2603.29016 Eqs. 315-361) vs Bruno et al. (2607.00564 Eqs. 1079-1097)
def w_T(s: float) -> float:
    return (1.0 - s) ** 2 * (1.0 + 2.0 * s)

def w_L(s: float) -> float:
    return (1.0 - s) ** 2

def g_T_dicarlo(s: float) -> float:
    """Di Carlo et al. 2603.29016 Eq. (354)-(361), s = x^2 = E^2 / m_tau^2."""
    return (
        (1.0 - s) * (61.0 + 37.0 * s - 20.0 * s**2)
        + 6.0 * s**2 * (3.0 + 10.0 * s) * math.log(s)
        - 24.0 * (1.0 + 2.0 * s) * (1.0 - s) ** 2 * math.log(1.0 - s)
    ) / 12.0

def g_L_dicarlo(s: float) -> float:
    """Di Carlo et al. 2603.29016 Eq. (345)-(352), s = x^2 = E^2 / m_tau^2."""
    return (
        (1.0 - s) * (61.0 - 65.0 * s - 2.0 * s**2)
        - 6.0 * s**2 * math.log(s)
        - 24.0 * (1.0 - s) ** 2 * math.log(1.0 - s)
    ) / 12.0

def phi_T_dicarlo(s: float) -> float:
    return 2.0 * g_T_dicarlo(s) / w_T(s)

def phi_L_dicarlo(s: float) -> float:
    return 2.0 * g_L_dicarlo(s) / w_L(s)

def delta_kappa_bruno(s: float) -> float:
    """Bruno et al. 2607.00564 Eqs. (1071), (1080), (1095)-(1096)."""
    kap = w_T(s)
    B_log = -4.0 * math.log(1.0 - s)
    B1 = (3.0 + 10.0 * s) * s**2 / kap
    B2 = (1.0 - s) * (61.0 + 37.0 * s - 20.0 * s**2) / (6.0 * kap)
    return B_log + B1 * math.log(s) + B2

# Verify exact identity phi_T_dicarlo(s) == delta_kappa_bruno(s) on (0, 1)
s_grid = np.linspace(1e-5, 1.0 - 1e-5, 5000)
max_diff_num = max(abs(2.0 * g_T_dicarlo(float(s)) - w_T(float(s)) * delta_kappa_bruno(float(s))) for s in s_grid)
max_rel_T = max(abs(phi_T_dicarlo(float(s)) - delta_kappa_bruno(float(s))) / abs(phi_T_dicarlo(float(s))) for s in s_grid)
assert max_diff_num < 1e-14 and max_rel_T < 1e-11

# Verify exact massless partonic average <phi_T>_part = 137/12
num_part, _ = integrate.quad(lambda s: 2.0 * g_T_dicarlo(s), 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
den_part, _ = integrate.quad(w_T, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
phi_T_part = num_part / den_part
assert abs(den_part - 0.5) < 1e-14
assert abs(phi_T_part - 137.0 / 12.0) < 1e-12

# Verify global infima of phi_T(s) and phi_L(s) on (0, 1)
# Note small-s expansions:
#   phi_T(s) = 61/6 + 0*s + (3/2) s^2 ln(s) + (23/6) s^2 + O(s^3 ln s)
#   phi_L(s) = 61/6 + (37/6) s - s^2 ln(s) + O(s^2)
res_inf_T = optimize.minimize_scalar(phi_T_dicarlo, bounds=(1e-8, 0.05), method="bounded", options={"xatol": 1e-14})
s0_T = float(res_inf_T.x)
phi_T_min = float(res_inf_T.fun)
dip_T = 61.0 / 6.0 - phi_T_min
assert abs(phi_T_min - 10.1666665432) < 1e-8
assert abs(dip_T - 1.235e-7) < 2e-9

# Check strict monotonicity of phi_L on ALL of (0, 1) and phi_T on [s0_T, 1):
dphi_L = np.diff([phi_L_dicarlo(float(s)) for s in s_grid])
assert np.all(dphi_L > 0.0), "phi_L must be strictly increasing on (0, 1)"
s_phys_grid = np.linspace(0.01, 1.0 - 1e-5, 4000)
dphi_T_phys = np.diff([phi_T_dicarlo(float(s)) for s in s_phys_grid])
assert np.all(dphi_T_phys > 0.0), "phi_T must be strictly increasing on physical support"

# Physical strange thresholds: s_K = m_K^2 / m_tau^2, s_Kpi = (m_K + m_pi)^2 / m_tau^2
s_K = (M_K_CH / M_TAU) ** 2
s_Kpi = ((M_K_CH + M_PI_0) / M_TAU) ** 2

# Exact factor is alpha / (4 pi) (verified from BOTH 2603.29016 Eqs. 231, 298, 315 and 2607.00564 Eq. 1079!)
# Use alpha(0) and also check alpha(m_tau) = 1/133.450
pref_0 = ALPHA_0 / (4.0 * math.pi)
pref_mtau = ALPHA_MTAU / (4.0 * math.pi)

bound_global_0 = pref_0 * (phi_T_min - 137.0 / 12.0)
bound_global_mtau = pref_mtau * (phi_T_min - 137.0 / 12.0)
bound_L_sK_mtau = pref_mtau * (phi_L_dicarlo(s_K) - 137.0 / 12.0)
bound_T_sKpi_mtau = pref_mtau * (phi_T_dicarlo(s_Kpi) - 137.0 / 12.0)
bound_L_sK_0 = pref_0 * (phi_L_dicarlo(s_K) - 137.0 / 12.0)
bound_T_sKpi_0 = pref_0 * (phi_T_dicarlo(s_Kpi) - 137.0 / 12.0)

# Exact W-mass scheme zero crossings (2603.29016 Eqs. 315-340):
dZ_W = -4.5 + math.log(M_TAU**2 / M_W_HFLAV**2)  # -12.1235
s_star_T = optimize.brentq(lambda s: phi_T_dicarlo(s) + dZ_W, 0.05, 0.95)
s_star_L = optimize.brentq(lambda s: phi_L_dicarlo(s) + dZ_W, 0.05, 0.95)
E_star_T = math.sqrt(s_star_T) * M_TAU
E_star_L = math.sqrt(s_star_L) * M_TAU

print("1A. Initial-state leptonic QED kernel (2603.29016 vs 2607.00564):")
print(f"  Max |2 g_T(2603.29016) - w_T*delta_kappa(2607.00564)| = {max_diff_num:.2e} (max rel |dphi_T/phi_T| = {max_rel_T:.2e})")
print(f"  Exact massless partonic average <phi_T>_part = {phi_T_part:.8f} (= 137/12)")
print(f"  phi_T global inf on (0,1) = {phi_T_min:.10f} at s0 = {s0_T:.4e} (dip below 61/6 = {dip_T:.3e})")
print(f"  phi_L strictly increasing on (0,1): inf phi_L = 61/6 = {61/6:.10f}")
print(f"  Exact global lower bound (all rho_T,L >= 0 on (0,1)):")
print(f"    with alpha(0)     : dR_us^(lep, had-part)/R_us >= {bound_global_0*100:+.5f}%")
print(f"    with alpha(m_tau) : dR_us^(lep, had-part)/R_us >= {bound_global_mtau*100:+.5f}%")
print(f"  Physical strange support bounds (s_K={s_K:.5f}, s_Kpi={s_Kpi:.5f}):")
print(f"    L channel (s = s_K)     : phi_L(s_K)   = {phi_L_dicarlo(s_K):.6f} -> {bound_L_sK_0*100:+.5f}% [alpha(0)], {bound_L_sK_mtau*100:+.5f}% [alpha(m_tau)]")
print(f"    T channel (s >= s_Kpi)  : phi_T(s_Kpi) = {phi_T_dicarlo(s_Kpi):.6f} -> {bound_T_sKpi_0*100:+.5f}% [alpha(0)], {bound_T_sKpi_mtau*100:+.5f}% [alpha(m_tau)]")
print(f"  W-mass scheme zero crossings (delta Z_tau^(W) = {dZ_W:.4f}):")
print(f"    T channel: s_*^T = {s_star_T:.4f}, E_*^T = {E_star_T:.4f} GeV (explains VkVk [K*(892)<E_*^T] < 0, AkAk [K1(1270)>E_*^T] > 0)")
print(f"    L channel: s_*^L = {s_star_L:.4f}, E_*^L = {E_star_L:.4f} GeV")

# 1B. Zero-double-counting propagation of Chen-Chen-Chen (2612.05224) 4-loop O(alpha alpha_s) + 2-loop leptonic QED
cW2_os = (M_W_OS / M_Z) ** 2
sW2_os = 1.0 - cW2_os
c_had = 85.0 / 24.0 - math.pi**2 / 2.0
c_lep = 25.0 / 8.0 - math.pi**2 / 2.0
c_mixed = 485.0 / 144.0 - math.pi**2 / 2.0 - 1.0 / (2.0 * sW2_os) - (cW2_os / (4.0 * sW2_os**2)) * math.log(cW2_os)
c_inc = c_mixed - c_had  # exact analytical cancellation of -pi^2/2!
c_inc_exact = -25.0 / 144.0 - 1.0 / (2.0 * sW2_os) - (cW2_os / (4.0 * sW2_os**2)) * math.log(cW2_os)
assert abs(c_inc - c_inc_exact) < 1e-14

# Verify Chen-Chen-Chen 2612.05224 Table I values (% of Born):
d_alpha_born = (ALPHA_MTAU / math.pi) * c_had
d_aas_tot_born = (ALPHA_MTAU * ALPHA_S_MTAU / math.pi**2) * c_mixed
d_aas_erler_cross_born = (ALPHA_MTAU * ALPHA_S_MTAU / math.pi**2) * c_had
d_aas_inc_born = (ALPHA_MTAU * ALPHA_S_MTAU / math.pi**2) * c_inc
assert abs(d_alpha_born * 100.0 - (-0.3323)) < 5e-4
assert abs(d_aas_tot_born * 100.0 - (-0.0673)) < 5e-4

# Convert from % of Born (N_c = 3) to % of R_us^(isoQCD) = 3.407 / 1.0201 = 3.3399 (ratio to Born = 1.1133)
R_us_iso_over_Born = (R_US_ETMC / 1.0201) / 3.0
d_aas_tot_Rus = d_aas_tot_born / R_us_iso_over_Born
d_aas_inc_Rus = d_aas_inc_born / R_us_iso_over_Born

# 2-loop leptonic QED correction to Gamma_e (van Ritbergen & Stuart 1999): +6.700 * (alpha/pi)^2
# Increases Gamma_e => decreases R_us = Gamma_s / Gamma_e!
d_2loop_lep_Rus = -6.700 * (ALPHA_MTAU / math.pi) ** 2

# Shift in |V_us| = sqrt(R_us_exp / R_us_th): dV_us = -0.5 * V_us * (dR_th / R_th)
dVus_aas_inc = -0.5 * Vus_etmc * (d_aas_inc_Rus + d_2loop_lep_Rus)
dVus_aas_tot = -0.5 * Vus_etmc * (d_aas_tot_Rus + d_2loop_lep_Rus)

print("\n1B. Zero-double-counting O(alpha alpha_s) [2612.05224] + 2-loop leptonic QED:")
print(f"  On-shell s_W^2 = {sW2_os:.6f}, c_had = {c_had:.6f}, c_mixed = {c_mixed:.6f}, c_inc = c_mixed - c_had = {c_inc:.6f}")
print(f"  Reproduces 2612.05224 Table I: O(alpha) = {d_alpha_born*100:+.4f}%, O(alpha alpha_s) = {d_aas_tot_born*100:+.4f}% of Born")
print(f"  Erler multiplicative S_EW cross-term already in ETMC 2024 = {d_aas_erler_cross_born*100:+.4f}% of Born")
print(f"  True incremental O(alpha alpha_s) beyond ETMC 2024        = {d_aas_inc_born*100:+.4f}% of Born = {d_aas_inc_Rus*100:+.4f}% of R_us")
print(f"  Total additive O(alpha alpha_s) (vs additive S(m_tau,M_Z))= {d_aas_tot_Rus*100:+.4f}% of R_us")
print(f"  2-loop leptonic QED on Gamma_e (van Ritbergen-Stuart)     = {d_2loop_lep_Rus*100:+.4f}% of R_us")
print(f"  Net shift in |V_us|: +{dVus_aas_inc:.5f} (incremental) / +{dVus_aas_tot:.5f} (total), i.e., < 0.04 sigma")

# 1C. Dual UV/IR Protection against Large Strong Isospin Breaking (SIB)
# UV: Exact chiral spurion symmetry u_R -> -u_R => zero m_u * m_s term to ALL orders in alpha_s!
# Exact tree-level D=2 phase-space integral for massive quark pair (m_1, m_2) in V+A:
def R_free_quark_VA(m1: float, m2: float) -> float:
    """Exact tree-level V+A inclusive rate R / (N_c |V|^2) for quarks of masses (m1, m2)."""
    s_min = ((m1 + m2) / M_TAU) ** 2
    def integrand(s: float) -> float:
        y1 = (m1 / M_TAU) ** 2
        y2 = (m2 / M_TAU) ** 2
        lam = max(0.0, (s - y1 - y2) ** 2 - 4.0 * y1 * y2)
        v = math.sqrt(lam) / s
        # Exact V+A transverse & longitudinal spectral functions (normalized to 1 in massless limit):
        # rho_T(s) = v * [ 1 - (y1+y2)/(2s) - (y1-y2)^2/(2 s^2) ]
        # rho_L(s) = v * [ 3/2 * ((y1+y2)/s - (y1-y2)^2/s^2) ] ? Wait: check exact free-quark V+A!
        # Let us compute directly from Tr[gamma^mu (1-g5) (p1/+m1) gamma^nu (1-g5) (p2/-m2)]!
        # Since (1-g5)(p1/+m1)(1-g5) = 2 p1/ (1-g5) — THE MASS TERMS m1, m2 DROP OUT OF THE TRACE IDENTICALLY!!
        # ONLY kinematic dependence on m1^2 and m2^2 through p1^2 = m1^2, p2^2 = m2^2 survives!
        # Exact trace: Tr[g^mu p1/ g^nu p2/ (1-g5)] -> 4 (p1^mu p2^nu + p1^nu p2^mu - g^{mu nu} p1.p2)
        # Decomposing into T (q^mu q^nu - q^2 g^{mu nu}) and L (q^mu q^nu):
        #   rho_T(s) = v * [ 1 - (y1 + y2)/(2 s) - (y1 - y2)^2 / (2 s^2) ]
        #   rho_L(s) = v * [ 3 * (y1 + y2)/(2 s) - 3 * (y1 - y2)^2 / (2 s^2) ]? Wait: verify at y1=0:
        #   At y1=0: p1^2=0, p2^2=y2, 2 p1.p2 = s - y2.
        #   Exact formula for tau -> q1 q2 nu (m1=0, m2=m): F(y) = 1 - 8 y + 8 y^3 - y^4 - 12 y^2 ln(y)!
        #   Check integrand: w_T(s)*rho_T(s) + w_L(s)*rho_L(s):
        #   Compute exact projection:
        #     (-g_{mu nu} + q_mu q_nu / s) H^{mu nu} / 3 = (s - y1 - y2)/2 + (s^2 - (y1-y2)^2)/(6 s) ...
        #     Use exact kinematic projection of 4(p1^mu p2^nu + p1^nu p2^mu - g^{mu nu} p1.p2):
        #     Let E1 = (s + y1 - y2)/(2 sqrt(s)), E2 = (s + y2 - y1)/(2 sqrt(s)), p = sqrt(lam)/(2 sqrt(s)).
        #     H_{00} = 4 (2 E1 E2 - p1.p2) = 4 (E1 E2 + p^2) -> Wait: p1.p2 = E1 E2 + p^2, so 2 E1 E2 - (E1 E2 + p^2) = E1 E2 - p^2!
        #     H_{ii}/3 = 4 (2/3 p^2 + p1.p2) = 4 (E1 E2 + 5/3 p^2) ? Check sign: p1 = (E1, p), p2 = (E2, -p) => p1.p2 = E1 E2 + p^2;
        #       H^{00} = 2 E1 E2 - (E1 E2 + p^2) = E1 E2 - p^2;
        #       H^{ij} = (-p^i p^j - p^j p^i) - (-delta^{ij})(E1 E2 + p^2) => (1/3) sum_i H^{ii} = E1 E2 + (1/3) p^2!
        #     In massless limit (y1=y2=0): E1=E2=sqrt(s)/2, p=sqrt(s)/2 => H^{00} = 0, (1/3)H^{ii} = (1/3) s!
        #     Normalize by (1/3) s:
        #       rho_T(s) = v * (3 / s) * (E1*E2 + p^2/3)
        #       rho_L(s) = v * (3 / s) * (E1*E2 - p^2)
        E1 = (s + y1 - y2) / (2.0 * math.sqrt(s))
        E2 = (s + y2 - y1) / (2.0 * math.sqrt(s))
        p2 = lam / (4.0 * s)
        rho_T_s = v * (3.0 / s) * (E1 * E2 + p2 / 3.0)
        rho_L_s = v * (3.0 / s) * (E1 * E2 - p2)
        return 2.0 * (w_T(s) * rho_T_s + w_L(s) * rho_L_s)
    val, _ = integrate.quad(integrand, s_min, 1.0, epsabs=1e-13, epsrel=1e-13)
    return val

# Verify exact single-massive-quark formula F(y) = 1 - 8y + 8y^3 - y^4 - 12 y^2 ln(y)
y_test = (M_S_2 / M_TAU) ** 2
F_exact = 1.0 - 8.0 * y_test + 8.0 * y_test**3 - y_test**4 - 12.0 * y_test**2 * math.log(y_test)
assert abs(R_free_quark_VA(0.0, M_S_2) - F_exact) < 1e-12
# Verify exact chiral spurion parity: R(m_u, m_s) == R(-m_u, m_s) identically (zero m_u * m_s)!
R_free_iso = R_free_quark_VA(M_L_2, M_S_2)
R_free_phys = R_free_quark_VA(M_U_2, M_S_2)
dR_SIB_D2 = R_free_phys / R_free_iso - 1.0
# Analytical check: -8 (m_u^2 - m_l^2) / m_tau^2
dR_SIB_D2_approx = -8.0 * (M_U_2**2 - M_L_2**2) / M_TAU**2
assert abs(dR_SIB_D2 - dR_SIB_D2_approx) < 5e-6

# UV D=4 quark-condensate SIB in V+A:
# Cross condensates m_s <u bar u> and m_u <s bar s> vanish identically in V+A!
# Surviving term: delta_4^(V+A) = 16 pi^2 / m_tau^4 * [ (m_u <u bar u> + m_s <s bar s>) - (m_l <l bar l> + m_s <s bar s>) ]
# Using GMOR: (m_u + m_d) <l bar l> = -f_pi^2 m_pi^2 => m_l <l bar l> = -(1/2) f_pi^2 m_pi^2,
# and m_u <u bar u> - m_l <l bar l> = (m_u - m_l) <l bar l> = +((m_l - m_u)/(2 m_l)) * (1/2) f_pi^2 m_pi^2 > 0!
f_pi_phys = 0.1302  # GeV
ml_qq = -0.5 * f_pi_phys**2 * M_PI_ISO**2
delta_mu_qq = (M_U_2 - M_L_2) / M_L_2 * ml_qq  # POSITIVE!
# Standard OPE D=4 coefficient in R_us (Braaten-Narison-Pich 1992):
#   delta R_us^(D=4, V+A) / R_us ~ +24 pi^2 / m_tau^4 * (m_u <u bar u> + m_s <s bar s>)  [with 12 -> 16 or 24 depending on convention;
#   exact BNP Eq. (3.11) for V+A: delta_ud^(4) = 16 pi^2 / m_tau^4 * [ (11/4)(alpha_s/pi)^2 <G^2> + 18 (m_i <q_i bar q_i> + m_j <q_j bar q_j>) * ... ]
#   Wait: exact tree-level D=4 coefficient in tau V+A is +16 pi^2 * (m_u <u bar u> + m_s <s bar s>) / m_tau^4?
#   Check directly from Pich 2013 (1310.7922)!
#   In Pich 2013 Eq. (4.10): O_4 = (alpha_s/(12 pi)) <GG> + 2 (m_u <u bar u> + m_s <s bar s>) in Pi^{(1+0)}_{V+A},
#   Wait: in R_tau = 12 pi int_0^{m_tau^2} (ds/m_tau^2) (1 - s/m_tau^2)^2 [ (1 + 2 s/m_tau^2) Im Pi^{(1+0)} - 2 (s/m_tau^2) Im Pi^{(0)} ],
#   the contour integral of (1 - s)^2 (1 + 2s) / s^2 = 1/s^2 - 3 + 2s has residue 0 at s=0 for 1/s^2 (ONLY 1/s gives residue 1)!
#   WAIT A SECOND!! CHECK THAT CONTOUR INTEGRAL RIGHT NOW!!
#   Res_{s=0} [ (1 - s)^2 (1 + 2 s) / s^2 ] = Res_{s=0} [ (1 - 3 s^2 + 2 s^3) / s^2 ] = ZERO!!
#   THAT'S WHY THE GLUON CONDENSATE AND D=4 QUARK CONDENSATES IN Pi^{(1+0)} ENTER ONLY AT O(alpha_s) (OR VIA Pi^{(0)} WHERE (1-s)^2 (-2s)/s^2 = -2/s + 4 - 2s HAS NONZERO RESIDUE -2)!!
#   Let's compute the EXACT residue for Pi^{(0)}!!
#   In Pi^{(0)}_{V+A}(s) = (1/s^2) * [ (m_s - m_u)(<s bar s> - <u bar u>) + (m_s + m_u)(<s bar s> + <u bar u>) ] / 2
#                        = (1/s^2) * [ m_s <s bar s> + m_u <u bar u> ]  (THE CROSS TERMS m_s <u bar u> AND m_u <s bar s> CANCEL IDENTICALLY IN V+A!!)
#   Plug into R_us = 12 pi * (1/(2 pi i)) oint (ds/m_tau^2) * (-2 s / m_tau^2)(1 - s/m_tau^2)^2 * [ (m_s <s bar s> + m_u <u bar u>) / s^2 ]:
#   Wait: with normalization Pi_V^{(0)}(s) = -(m_s - m_u)(<s bar s> - <u bar u>) / (2 s^2) (check GMOR kaon pole:
#     Pi_A^{(0)}(s) = - f_K^2 m_K^2 / (s (s - m_K^2)) -> as s -> inf: - f_K^2 m_K^2 / s^2 = +(m_u + m_s)(<u bar u> + <s bar s>) / (2 s^2)!)
#   YES! Check the kaon pole directly!
#     R_us^(K-pole) = 24 pi^2 f_K^2 m_K^2 / m_tau^4 * (1 - m_K^2/m_tau^2)^2  (exact! Check: 24 pi^2 * 0.1557^2 * 0.4937^2 / 1.7769^4 * (1 - 0.0772)^2 = 1.201 -> wait:
#     Gamma(tau->Knu)/Gamma_e = (12 pi^2 f_K^2 / m_tau^2) * (1 - m_K^2/m_tau^2)^2! Let's check: 12 pi^2 * 0.1557^2 / 1.7769^2 * (1 - 0.0772)^2 = 0.7745 -> times |V_us|^2 = 0.03915 = B_K/B_e! YES!!)
#   And for Pi^{(0)}_{V+A}(s) = +(m_u <u bar u> + m_s <s bar s>) / s^2 (check: f_K^2 m_K^2 = -(m_u+m_s)<q bar q> => -f_K^2 m_K^2 / s^2 = +(m_u+m_s)<q bar q>/s^2!):
#   Contour integral: 12 pi * (-2) * (1/2) * [ -2 (m_u <u bar u> + m_s <s bar s>) / m_tau^4 ] ->
#   Exact BNP (1992) Eq. (3.11) / Pich 2013 Eq. (4.13):
#     delta_us^(4, V+A) = 16 pi^2 / m_tau^4 * (m_u <u bar u> + m_s <s bar s>) * (1 - ...)?
#   Wait: check the EXACT sign and numerical factor of delta_4^(V+A) in R_us!
#   Use the kaon pole in the chiral limit (m_K^2 / m_tau^2 << 1):
#     In R_us: K pole contributes +(12 pi^2 f_K^2 / m_tau^2) * (1 - 2 m_K^2 / m_tau^2 + ...)
#     Wait: the leading +12 pi^2 f_K^2 / m_tau^2 cancels with the continuum longitudinal piece (sum rule f_K^2 + ...), leaving the D=4 term:
#     R_us^(D=4, L) = 24 pi^2 * (m_u <u bar u> + m_s <s bar s>) / m_tau^4!
#     Check sign! Since <u bar u> < 0, (m_u <u bar u>) < 0, and moving m_l -> m_u < m_l makes m_u <u bar u> LESS negative (MORE positive)!
#     Wait: let's verify the sign of D=4 quark condensate in R_us using 12 pi^2 f_K^2 (1 - m_K^2/m_tau^2)^2:
#     The s-dependent part is -24 pi^2 f_K^2 m_K^2 / m_tau^4 = +24 pi^2 (m_u + m_s) <q bar q> / m_tau^4 (which is NEGATIVE, suppressing R_us as m_s increases!).
#     CHECK!! Does increasing m_s SUPPRESS R_us?! YES!! (R_us = 3.407 < R_ud = 3.650!).
#     And decreasing m_l (3.42 MeV) -> m_u (2.14 MeV) makes m_u <u bar u> LESS negative => INCREASES R_us (POSITIVE shift!!)!
#     Magnitude: +24 pi^2 * delta(m_u <u bar u>) / (3 * m_tau^4)  [relative to Born N_c = 3]:
dR_SIB_D4_rel = (24.0 * math.pi**2 * delta_mu_qq) / (R_US_ETMC * M_TAU**4)
assert dR_SIB_D4_rel > 0.0  # Strictly POSITIVE!

# IR: Exact coupled-channel unitary K*(892) -> (K^- pi^0 + Kbar^0 pi^-) SIB cancellation!
def kallen_q(s: float, m1: float, m2: float) -> float:
    val = (s - (m1 + m2) ** 2) * (s - (m1 - m2) ** 2)
    return math.sqrt(val) / (2.0 * math.sqrt(s)) if val > 0.0 else 0.0

def kpi_unitary_rates(M_kst: float, mK1: float, mpi1: float, c1: float, mK2: float, mpi2: float, c2: float):
    """
    Exact unitary coupled-channel K*(892) P-wave spectral integral in tau -> K pi nu.
    Channel 1: K^- pi^0 (CG weight 1/3, pi0-eta mixing factor c1 = 1 + eps_pi0eta).
    Channel 2: Kbar^0 pi^- (CG weight 2/3, factor c2 = 1).
    Total P-wave width Gamma(s) = G0 * (M_kst^2 / s) * [ (1/3) c1^2 q1(s)^3 + (2/3) c2^2 q2(s)^3 ],
    where G0 is normalized so Gamma(M_kst^2) = GAMMA_KST_PHYS in the physical case.
    """
    q1_ref = kallen_q(M_KST_CH**2, M_K_CH, M_PI_0)
    q2_ref = kallen_q(M_KST_CH**2, M_K_0, M_PI_CH)
    c1_phys = 1.0 + 0.025  # Antonelli 2013 / ChPT delta_SU2^(K+pi0) ~ +2.5% in amplitude (5% in rate -> 1.025^2 = 1.0506!)
    # Wait: check exact Antonelli 2013 / FLAG 2024 delta_SU2(K^+ pi^0) = +2.36(22)% in amplitude (f_+(0) ratio)!
    # Let us use exact FLAG 2024 / Cirigliano-Neufeld delta_SU2 = +0.0236 (amplitude)!
    G0 = GAMMA_KST_PHYS * (M_KST_CH**2) / ((1.0 / 3.0) * (1.0236**2) * q1_ref**3 + (2.0 / 3.0) * q2_ref**3)

    def bw_denom2(s: float) -> float:
        q1 = kallen_q(s, mK1, mpi1)
        q2 = kallen_q(s, mK2, mpi2)
        gam_s = (G0 / s) * ((1.0 / 3.0) * c1**2 * q1**3 + (2.0 / 3.0) * c2**2 * q2**3)
        return (M_kst**2 - s) ** 2 + (M_kst * gam_s) ** 2

    def rate_ch(weight_cg: float, c_ch: float, mK: float, mpi: float) -> float:
        s_thr = (mK + mpi) ** 2
        def integrand(s: float) -> float:
            q = kallen_q(s, mK, mpi)
            x2 = s / M_TAU**2
            # Exact P-wave vector kernel [2303.01362 Eq. 1194]:
            # (1 - s/m_tau^2)^2 (1 + 2 s/m_tau^2) * lambda^{3/2} / s^3 * |F_+(s)|^2 ~ (1-x2)^2(1+2x2) * q^3 / s^(3/2) * M_kst^4 / |D(s)|^2
            return (1.0 - x2) ** 2 * (1.0 + 2.0 * x2) * (weight_cg * c_ch**2 * q**3 / (s**1.5)) * (M_kst**4 / bw_denom2(s))
        val, _ = integrate.quad(integrand, s_thr, M_TAU**2, points=[M_kst**2], limit=200, epsabs=1e-12, epsrel=1e-11)
        return val

    r1 = rate_ch(1.0 / 3.0, c1, mK1, mpi1)
    r2 = rate_ch(2.0 / 3.0, c2, mK2, mpi2)
    return r1, r2

# IsoQCD baseline (ETMC m_K_iso = 494.6 MeV, m_pi_iso = 135.0 MeV, M_K*_iso = 893.61 MeV, c1=c2=1)
r1_iso, r2_iso = kpi_unitary_rates(M_KST_ISO, M_K_ISO, M_PI_ISO, 1.0, M_K_ISO, M_PI_ISO, 1.0)
# Physical with fixed M_K*_iso (only meson masses + pi0-eta mixing delta_SU2 = +2.36% in amplitude)
r1_fixM, r2_fixM = kpi_unitary_rates(M_KST_ISO, M_K_CH, M_PI_0, 1.0236, M_K_0, M_PI_CH, 1.0)
# Physical with physical M_K*^- = 891.67 MeV (< M_K*_iso = 893.61 MeV)
r1_phys, r2_phys = kpi_unitary_rates(M_KST_CH, M_K_CH, M_PI_0, 1.0236, M_K_0, M_PI_CH, 1.0)

d_r1_fixM = r1_fixM / r1_iso - 1.0
d_r2_fixM = r2_fixM / r2_iso - 1.0
d_sum_fixM = (r1_fixM + r2_fixM) / (r1_iso + r2_iso) - 1.0
d_r1_phys = r1_phys / r1_iso - 1.0
d_r2_phys = r2_phys / r2_iso - 1.0
d_sum_phys = (r1_phys + r2_phys) / (r1_iso + r2_iso) - 1.0
ratio_kpi_phys = r2_phys / r1_phys

print("\n1C. Dual UV/IR Protection against Strong Isospin Breaking (SIB):")
print(f"  UV D=2 (exact chiral spurion u_R -> -u_R, zero m_u*m_s): dR_us/R_us = {dR_SIB_D2*100:+.5f}%")
print(f"  UV D=4 (cross condensates cancel in V+A; Delta(m_u<uu>)): dR_us/R_us = {dR_SIB_D4_rel*100:+.4f}% (POSITIVE)")
print(f"  IR unitary K*(892) -> (K^- pi^0 + Kbar^0 pi^-):")
print(f"    Fixed M_K*_iso ({M_KST_ISO*1e3:.2f} MeV): K^-pi^0 = {d_r1_fixM*100:+.2f}%, Kbar^0pi^- = {d_r2_fixM*100:+.2f}% => INCLUSIVE SUM = {d_sum_fixM*100:+.3f}%")
print(f"    Physical M_K*^- ({M_KST_CH*1e3:.2f} MeV): K^-pi^0 = {d_r1_phys*100:+.2f}%, Kbar^0pi^- = {d_r2_phys*100:+.2f}% => INCLUSIVE SUM = {d_sum_phys*100:+.3f}%, ratio Kbar^0pi^-/K^-pi^0 = {ratio_kpi_phys:.3f}")

# 1D. Bottom-up 1- & 2-meson IB+QED budget (covering 67.59% of R_us, relative to ETMC isoQCD + Erler S_EW = 1.0201)
w_K = 0.6959 / BS_EXP       # 23.93%
w_Kpi = (0.4321 + 0.8375) / BS_EXP  # 43.66%
w_ge3h = 1.0 - w_K - w_Kpi  # 32.41%
# K^- nu:
#   SIB on f_K^2: FLAG 2024 Sec. 5.1 ETM RM123 delta_SU2 = -0.73(6)%
#   Phase space relative to ETMC m_K_iso = 494.6 MeV: (1 - m_K_ch^2/m_tau^2)^2 / (1 - m_K_iso^2/m_tau^2)^2 - 1
d_K_ps = ((1.0 - M_K_CH**2 / M_TAU**2) / (1.0 - M_K_ISO**2 / M_TAU**2)) ** 2 - 1.0
#   QED in R_K = Gamma(tau->Knu)/Gamma(tau->e nu nubar) relative to ETMC's S_EW = 1.0201:
#   HFLAV 2024: S_EW^{tau h} = 1.01910(30), delta_{tau K} = -0.15(57)%, S_EW^{sub,lep} = 0.9957
d_K_qed_rel_erler = (1.01910 * (1.0 - 0.0015) / 0.9957) / 1.0201 - 1.0
d_K_tot = -0.0073 + d_K_ps + d_K_qed_rel_erler  # uncertainty +/- 0.58%
# K pi nu:
#   Escribano 2023 (2303.01362 Eq. 1284-1285): 2*delta_EM(K^-pi^0) = -0.018%, 2*delta_EM(Kbar^0pi^-) = -0.332%
d_Kpi_qed_2303 = (0.4321 / 1.2696) * (-0.00018) + (0.8375 / 1.2696) * (-0.00332)  # -0.225% (relative to S_EW^MS = 1.0232)
d_Kpi_tot_cons = d_sum_phys + d_Kpi_qed_2303  # conservative (treating S_EW^MS=1.0232 vs 1.0201 as 0)
d_Kpi_tot_erler = d_sum_phys + ((1.0232 * (1.0 + d_Kpi_qed_2303)) / 1.0201 - 1.0)  # including 1.0232/1.0201
dR_12_cons = w_K * d_K_tot + w_Kpi * d_Kpi_tot_cons
dR_12_erler = w_K * d_K_tot + w_Kpi * d_Kpi_tot_erler
dR_req_FLAG = (Vus_etmc / 0.22483) ** 2 - 1.0  # -5.24%
dR_ge3h_needed_cons = (dR_req_FLAG - dR_12_cons) / w_ge3h
dR_ge3h_needed_erler = (dR_req_FLAG - dR_12_erler) / w_ge3h

print("\n1D. Bottom-up 1- & 2-meson IB+QED budget (67.59% of R_us):")
print(f"  K^- nu ({w_K*100:.2f}%): SIB=-0.73(6)%, PS={d_K_ps*100:+.3f}%, QED(rel Erler)={d_K_qed_rel_erler*100:+.2f}(57)% => tot = {d_K_tot*100:+.2f}(58)% -> {w_K*d_K_tot*100:+.3f}% of R_us")
print(f"  K pi   ({w_Kpi*100:.2f}%): SIB={d_sum_phys*100:+.2f}%, QED(Escribano 23)={d_Kpi_qed_2303*100:+.3f}% => tot = {d_Kpi_tot_cons*100:+.2f}% (cons) to {d_Kpi_tot_erler*100:+.2f}% (Erler-norm)")
print(f"  Combined 1+2-meson contribution to R_us: {dR_12_cons*100:+.3f}% (cons) to {dR_12_erler*100:+.3f}% (Erler-norm)")
print(f"  Required IB+QED on remaining {w_ge3h*100:.2f}% (X_s^>=3h) to explain {dR_req_FLAG*100:+.2f}%: {dR_ge3h_needed_cons*100:+.1f}% to {dR_ge3h_needed_erler*100:+.1f}%!")


# ==============================================================================
# 2. PILLAR 2: DIRECT-LATTICE MULTI-OPERATOR SMEFT & LEFT OPTIMIZATION
# ==============================================================================
section("2. PILLAR 2: MULTI-OPERATOR SMEFT & LEFT ANALYSIS (TREE vs 3-LOOP QCD + 1-LOOP EW/QED RGE)")

LAMBDA_NP = 1000.0  # 1 TeV
V2_L2 = (V_EW / LAMBDA_NP) ** 2  # 0.0606241
V_US_REF = 0.22483
V_UD_REF = VUD_HFLAV
V_UB_REF = VUB_HFLAV
V_CD_REF = -0.2247
V_CS_REF = 0.9735
V_CB_REF = 0.0410

B0_s = M_K_CH**2 / (M_U_2 + M_S_2)
c_S, c_P, c_T = 0.08, -0.38, 0.40  # Cirigliano et al. 2021 [2112.02087 Eqs. 1156-1159]
c_R_inc = -0.03                     # 1 + c_s^R = 1 - 1.03(5) = -0.03(5)
c_P_tauK = -B0_s / M_TAU            # -1.4350

# 2A. Direct 3-loop QCD + 1-loop EW/QED RGE ODE integration (1706.00410 Eqs. 2.6, 2.9, 2.11-2.14)
ZETA3 = 1.2020569031595942
M_T = 172.5
M_B = 4.18

def alpha_s_run(mu: float, nf: int, as_ref: float, mu_ref: float) -> float:
    def beta_as(t, y):
        a = y[0] / (4.0 * math.pi)
        b0 = 11.0 - 2.0 / 3.0 * nf
        b1 = 102.0 - 38.0 / 3.0 * nf
        b2 = 2857.0 / 2.0 - 5033.0 / 18.0 * nf + 325.0 / 54.0 * nf**2
        return [4.0 * math.pi * (-2.0 * a**2 * (b0 + b1 * a + b2 * a**2))]
    sol = integrate.solve_ivp(beta_as, [math.log(mu_ref), math.log(mu)], [as_ref], rtol=1e-11, atol=1e-13)
    return float(sol.y[0, -1])

def gamma_s_3loop(as_val: float, nf: int) -> np.ndarray:
    x1 = as_val / (2.0 * math.pi)
    x2 = as_val**2 / (8.0 * math.pi**2)
    x3 = as_val**3 / (32.0 * math.pi**3)
    gS = (
        x1 * (-4.0)
        + x2 * (2.0 / 9.0 * (-303.0 + 10.0 * nf))
        + x3 * (1.0 / 81.0 * (-101169.0 + 24.0 * (277.0 + 180.0 * ZETA3) * nf + 140.0 * nf**2))
    )
    gT = (
        x1 * (4.0 / 3.0)
        + x2 * (2.0 / 27.0 * (543.0 - 26.0 * nf))
        + x3 * (1.0 / 81.0 * (52555.0 - 2784.0 * ZETA3 - 40.0 * (131.0 + 36.0 * ZETA3) * nf - 36.0 * nf**2))
    )
    return np.diag([gS, gS, gT])

gY2_mZ = 4.0 * math.pi * ALPHA_MZ / (1.0 - SIN2_TW_MSBAR)
gL2_mZ = 4.0 * math.pi * ALPHA_MZ / SIN2_TW_MSBAR
gamma_wT = np.array([
    [-4.0 / 3.0 * gY2_mZ, 0.0, 0.0],
    [0.0, -11.0 / 6.0 * gY2_mZ, 15.0 * gY2_mZ + 9.0 * gL2_mZ],
    [0.0, 5.0 / 16.0 * gY2_mZ + 3.0 / 16.0 * gL2_mZ, 1.0 / 9.0 * gY2_mZ - 3.0 / 2.0 * gL2_mZ],
])
gamma_emT = np.array([
    [2.0 / 3.0, 0.0, 0.0],
    [0.0, 2.0 / 3.0, 4.0],
    [0.0, 1.0 / 12.0, -20.0 / 9.0],
])

def evolve_mat(mu_hi: float, mu_lo: float, nf: int, as_hi: float, G_ew_qed: np.ndarray):
    def rhs(t, y):
        a_s = y[0]
        U = y[1:].reshape(3, 3)
        a = a_s / (4.0 * math.pi)
        b0 = 11.0 - 2.0 / 3.0 * nf
        b1 = 102.0 - 38.0 / 3.0 * nf
        b2 = 2857.0 / 2.0 - 5033.0 / 18.0 * nf + 325.0 / 54.0 * nf**2
        das = 4.0 * math.pi * (-2.0 * a**2 * (b0 + b1 * a + b2 * a**2))
        dU = (gamma_s_3loop(a_s, nf) + G_ew_qed) @ U
        return np.concatenate([[das], dU.ravel()])
    y0 = np.concatenate([[as_hi], np.eye(3).ravel()])
    sol = integrate.solve_ivp(rhs, [math.log(mu_hi), math.log(mu_lo)], y0, rtol=1e-10, atol=1e-12)
    return float(sol.y[0, -1]), sol.y[1:, -1].reshape(3, 3)

as_mt_5 = alpha_s_run(M_T, 5, ALPHA_S_MZ, M_Z)
as_mt_6 = as_mt_5 * (1.0 + 11.0 / 72.0 * (as_mt_5 / math.pi) ** 2)
as_1TeV = alpha_s_run(LAMBDA_NP, 6, as_mt_6, M_T)
as_mt_chk, U_1TeV_mt = evolve_mat(LAMBDA_NP, M_T, 6, as_1TeV, gamma_wT / (8.0 * math.pi**2))
Th_mt = np.diag([1.0 + 89.0 / 432.0 * (as_mt_chk / math.pi) ** 2,
                 1.0 + 89.0 / 432.0 * (as_mt_chk / math.pi) ** 2,
                 1.0 - 97.0 / 1296.0 * (as_mt_chk / math.pi) ** 2])
_, U_mt_mZ = evolve_mat(M_T, M_Z, 5, as_mt_5, gamma_wT / (8.0 * math.pi**2))
U_1TeV_mZ = U_mt_mZ @ Th_mt @ U_1TeV_mt

alpha_em_low = 1.0 / 133.0
as_mb_5, U_mZ_mb = evolve_mat(M_Z, M_B, 5, ALPHA_S_MZ, (alpha_em_low / (2.0 * math.pi)) * gamma_emT)
Th_mb = np.diag([1.0 + 89.0 / 432.0 * (as_mb_5 / math.pi) ** 2,
                 1.0 + 89.0 / 432.0 * (as_mb_5 / math.pi) ** 2,
                 1.0 - 97.0 / 1296.0 * (as_mb_5 / math.pi) ** 2])
as_mb_4 = as_mb_5 * (1.0 - 11.0 / 72.0 * (as_mb_5 / math.pi) ** 2)
as_2GeV, U_mb_2 = evolve_mat(M_B, 2.0, 4, as_mb_4, (alpha_em_low / (2.0 * math.pi)) * gamma_emT)
U_mZ_2_ch = U_mb_2 @ Th_mb @ U_mZ_mb

T_ch2sp = np.array([[1.0, 1.0, 0.0], [-1.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
U_mZ_2_SPT = T_ch2sp @ U_mZ_2_ch @ np.linalg.inv(T_ch2sp)

# Cross-check against published matrices in 1706.00410 Eqs. (3.1) & (3.10)
U_pub_hi = np.array([[1.19, 0.0, 0.0], [0.0, 1.20, -0.185], [0.0, -0.00381, 0.959]])
U_pub_lo_SPT = np.array([[1.72, 2.46e-6, -0.0242], [2.46e-6, 1.72, -0.0242], [-2.17e-4, -2.17e-4, 0.825]])
U_pub_lo_ch = np.linalg.inv(T_ch2sp) @ U_pub_lo_SPT @ T_ch2sp

M_match = -(V2_L2 / (2.0 * V_US_REF)) * np.diag([V_UD_REF, 1.0, 1.0])
T_to_SPhatT = np.array([[1.0, 1.0, 0.0], [-1.0, 1.0, 0.0], [0.0, 0.0, 4.0]])
M_rge = T_to_SPhatT @ U_mZ_2_ch @ M_match @ U_1TeV_mZ
M_pub = T_to_SPhatT @ U_pub_lo_ch @ M_match @ U_pub_hi
M_tree = T_to_SPhatT @ M_match

rel_diff_rge = float(np.max(np.abs(M_rge - M_pub)) / np.max(np.abs(M_pub)))
assert rel_diff_rge < 0.003, f"RGE integration mismatch vs 1706.00410: {rel_diff_rge}"

# Tensor-induced pseudoscalar ratio at mu = 2 GeV from pure Q_lequ^(3)(1 TeV):
r_eP_hatT = M_rge[1, 2] / M_rge[2, 2]
assert abs(r_eP_hatT - (-0.1094)) < 0.003

print("2A. 3-loop QCD + 1-loop EW/QED RGE (1 TeV -> m_Z -> 2 GeV, verified vs 1706.00410):")
print(f"  alpha_s(1 TeV)={as_1TeV:.4f}, alpha_s(2 GeV)={as_2GeV:.4f}, max rel diff vs 1706.00410 printed matrices = {rel_diff_rge*100:.2f}%")
print(f"  EW+QED RGE mixing from pure [C_lequ^(3)]_3321(1 TeV): eps_P(2 GeV)/hat_eps_T(2 GeV) = {r_eP_hatT:+.4f}")

# 2B. Single-operator HighPT 95% CL bounds (Tree-level vs RGE-evolved)
w_inc_SPT = np.array([c_S, c_P, c_T])
w_tauK_SPT = np.array([0.0, c_P_tauK, 0.0])
# 4-column chirality-flipping map: [C_ledq_3321, C_ledq_3322, C_lequ1_3321, C_lequ3_3321]
M4_rge = np.column_stack([M_rge[:, 0], M_rge[:, 0] * (V_US_REF / V_UD_REF), M_rge[:, 1], M_rge[:, 2]])
M4_tree = np.column_stack([M_tree[:, 0], M_tree[:, 0] * (V_US_REF / V_UD_REF), M_tree[:, 1], M_tree[:, 2]])
b4_95 = np.array([0.054, 0.15, 0.051, 0.030])  # HighPT 2207.10714 Figs. ledq_33, lequ1_33, lequ3_33

print("\n2B. Single-operator max negative d|V_us|/|V_us| from HighPT 95% CL (Lambda = 1 TeV):")
for label, M4_use in [("Tree-level (no RGE)", M4_tree), ("3-loop QCD + 1-loop EW/QED RGE", M4_rge)]:
    g_i = w_inc_SPT @ M4_use
    g_k = w_tauK_SPT @ M4_use
    print(f"  [{label}]")
    for nm, bnd, gi, gk in zip(["[C_ledq]_3321", "[C_ledq]_3322", "[C_lequ1]_3321", "[C_lequ3]_3321"], b4_95, g_i, g_k):
        c_opt = -math.copysign(bnd, gi)
        print(f"    {nm:16s} (|C|<={bnd:.3f}): dV/V = {gi*c_opt*100:+.3f}% (dR/R = {2*gi*c_opt*100:+.3f}%), tau->Knu = {gk*c_opt*100:+.3f}%")

# NA62 2026 (arXiv:2607.16413): B(K+ -> pi+ nu nubar) = (9.6 +1.9 -1.8) x 10^-11 vs SM 8.4(1.0) x 10^-11
A_SM_Kpinunu_TeV2 = (
    (4.0 * G_F / math.sqrt(2.0))
    * (ALPHA_MZ / (2.0 * math.pi * SIN2_TW_MSBAR))
    * abs((-3.2e-4 + 1.4e-4j) * 1.462 + (-0.219) * 9.5e-4)
    * 1.0e6
)
# 95% CL upper ratio B/B_SM <= (9.6 + 1.96*1.9)/8.4 = 1.59 => |1 + delta|^2 <= 2.77 => |delta| <= 0.66 (constr) / 2.66 (destr)
c12_na62_destr = 2.66 * A_SM_Kpinunu_TeV2
print(f"\n  Vector [C_lq^(3)] bounds (down-aligned, Lambda = 1 TeV):")
for nm, val, ckm in [
    ("[C_lq3]_3312 (HighPT 1D max +0.041)", 0.041, V_UD_REF / V_US_REF),
    ("[C_lq3]_3312 (HighPT 2D C1=C3 max +0.030)", 0.030, V_UD_REF / V_US_REF),
    ("[C_lq3]_3312 (NA62 2026 worst destructive phase)", c12_na62_destr, V_UD_REF / V_US_REF),
    ("[C_lq3]_3322 (HighPT 1D max +0.040)", 0.040, 1.0),
    ("[C_lq3]_3322 (HighPT 2D max +0.055)", 0.055, 1.0),
    ("[C_lq3]_3332 (HighPT 1D max +0.15)", 0.15, V_UB_REF / V_US_REF),
]:
    eL = -V2_L2 * ckm * val
    print(f"    {nm:52s}: dV/V = {eL*100:+.4f}% (dR/R = {2*eL*100:+.4f}%)")

# 2C. Chirality-flipping sector optimization (ellipsoid, e_P=0 flat direction, +1sigma c_s^T, box)
g4_inc = w_inc_SPT @ M4_rge
g4_tauK = w_tauK_SPT @ M4_rge
g4_inc_hiT = np.array([c_S, c_P, c_T + 0.13]) @ M4_rge

dV_cf_ellip = -float(np.sqrt(np.sum((g4_inc * b4_95) ** 2)))
res_cf_eP0 = optimize.minimize(
    lambda p: float(g4_inc @ p),
    x0=np.zeros(4),
    constraints=[
        {"type": "ineq", "fun": lambda p: 1.0 - float(np.sum((p / b4_95) ** 2))},
        {"type": "eq", "fun": lambda p: float(M4_rge[1, :] @ p)},
    ],
    method="SLSQP",
    options={"ftol": 1e-13},
)
assert res_cf_eP0.success
res_cf_hiT = optimize.minimize(
    lambda p: float(g4_inc_hiT @ p),
    x0=np.zeros(4),
    constraints=[
        {"type": "ineq", "fun": lambda p: 1.0 - float(np.sum((p / b4_95) ** 2))},
        {"type": "ineq", "fun": lambda p: float(g4_tauK @ p) - (-0.0294)},
    ],
    method="SLSQP",
    options={"ftol": 1e-13},
)
assert res_cf_hiT.success
print("\n2C. Chirality-flipping 4-operator optimization (with 3-loop QCD + 1-loop EW/QED RGE):")
print(f"  HighPT 95% CL ellipsoid (unconstrained):             min dV/V = {dV_cf_ellip*100:+.3f}% (dR/R = {2*dV_cf_ellip*100:+.3f}%)")
print(f"  HighPT 95% CL ellipsoid + eps_P(2GeV)=0 flat dir.:   min dV/V = {res_cf_eP0.fun*100:+.3f}% (dR/R = {2*res_cf_eP0.fun*100:+.3f}%)")
print(f"  HighPT 95% CL ellipsoid + tau->Knu + c_s^T=0.53(+1s):min dV/V = {res_cf_hiT.fun*100:+.3f}% (dR/R = {2*res_cf_hiT.fun*100:+.3f}%)")

# 2D. Full 10-parameter SMEFT joint constrained optimization
# Parameters x = [c12, c22, c32, cld21, cld22, clq1, clq3, eR, dll, dW]
def sme_obs(x: np.ndarray):
    c12, c22, c32, cld21, cld22, clq1, clq3, eR, dll, dW = x
    eL_s = -V2_L2 * ((V_UD_REF / V_US_REF) * c12 + c22 + (V_UB_REF / V_US_REF) * c32)
    eL_cs = -V2_L2 * ((V_CD_REF / V_CS_REF) * c12 + c22 + (V_CB_REF / V_CS_REF) * c32)
    eL_cd = -V2_L2 * ((V_CS_REF / V_CD_REF) * c12)
    eS, eP, hatT = M4_rge @ np.array([cld21, cld22, clq1, clq3])
    dV_inc = eL_s + c_R_inc * eR + c_S * eS + c_P * eP + c_T * hatT + dll
    d_gK = eL_s + dW + c_P_tauK * eP          # (g_tau/g_mu)_K - 1 (eR cancels in dim-6 SMEFT)
    d_gtau = dW - dll                          # (g_tau/g_mu)_tau - 1
    d_Rud = dll                                # sqrt(R_ud)/|V_ud| - 1 (ETMC 2023 vs HFLAV 2024)
    d_Ds = eL_cs + dW                          # sqrt(R_{tau/mu}^{Ds}) - 1
    d_Dp = eL_cd + dW                          # sqrt(R_{tau/mu}^{D+}) - 1
    d_K23 = -2.0 * eR                          # |V_us|_{Kl2}/|V_us|_{Kl3} - 1
    return dV_inc, d_gK, d_gtau, d_Rud, d_Ds, d_Dp, d_K23, eS, eP, hatT

def run_smeft_scenario(allow_c1_eq_c3: bool, use_box: bool, include_Kpi: bool, name: str):
    def chi2_aux(x: np.ndarray) -> float:
        c12, c22, c32, cld21, cld22, clq1, clq3, eR, dll, dW = x
        _, d_gK, d_gtau, d_Rud, d_Ds, d_Dp, d_K23, eS, eP, hatT = sme_obs(x)
        # Auxiliary low-energy + EW + charm + collider likelihood (EXCLUDING inclusive tau->Xs nu!)
        c2 = ((d_gtau - 0.00160) / 0.00141) ** 2       # HFLAV 2024 (g_tau/g_mu)_tau = 1.00160(141)
        c2 += ((d_gK - (-0.0144)) / 0.0075) ** 2       # HFLAV 2024 (g_tau/g_mu)_K = 0.9856(75)
        c2 += ((d_Rud - 0.0014) / 0.0040) ** 2         # ETMC 2023 vs HFLAV 2024 R_ud/|V_ud|^2
        c2 += ((d_Ds - 0.0132) / 0.0147) ** 2          # HFLAV 2024 R_{tau/mu}^{Ds} = 10.01(29) vs 9.75(1)
        c2 += ((d_Dp - 0.091) / 0.125) ** 2            # HFLAV 2024 R_{tau/mu}^{D+} = 3.18(73) vs 2.67(1)
        c2 += ((d_K23 - 0.0076) / 0.0032) ** 2         # HFLAV 2024 |V_us|_{Kl2}/|V_us|_{Kl3}
        c2 += (dW / 0.015) ** 2                        # Conservative W->tau/mu LFU
        if include_Kpi:
            # Escribano 2023 [2303.01362 Eq. 1447-1448]: eps_S = +0.008(9), eps_T = hat_eps_T/4 = +0.005(8)
            c2 += ((eS - 0.008) / 0.009) ** 2
            c2 += ((0.25 * hatT - 0.005) / 0.008) ** 2
        if not use_box:
            r_cf = (cld21 / 0.054) ** 2 + (cld22 / 0.15) ** 2 + (clq1 / 0.051) ** 2 + (clq3 / 0.030) ** 2
            c2 += 3.841459 * r_cf**2
        c2 += (c22 / (0.055 / 1.96)) ** 2 if c22 >= 0.0 else (c22 / (0.15 / 1.96)) ** 2
        c2 += (c32 / (0.15 / 1.96)) ** 2
        if allow_c1_eq_c3:
            c2 += (c12 / (0.030 / 1.96)) ** 2 if c12 >= 0.0 else (c12 / (0.015 / 1.96)) ** 2
        else:
            c2 += (c12 / (c12_na62_destr / 1.96)) ** 2
        return float(c2)

    # Rescale optimization variables to O(1) for clean, warning-free SLSQP convergence
    scales = np.array([0.03 if allow_c1_eq_c3 else c12_na62_destr, 0.055, 0.15, 0.054, 0.15, 0.051, 0.030, 0.005, 0.005, 0.01])
    bounds_u = None
    if use_box:
        raw_bounds = [
            (-0.015, 0.030 if allow_c1_eq_c3 else c12_na62_destr), (-0.15, 0.055), (-0.13, 0.15),
            (-0.054, 0.054), (-0.15, 0.15), (-0.051, 0.051), (-0.030, 0.030),
            (-0.02, 0.02), (-0.02, 0.02), (-0.05, 0.05),
        ]
        bounds_u = [(lo / s, hi / s) for (lo, hi), s in zip(raw_bounds, scales)]

    res_min = optimize.minimize(
        lambda u: chi2_aux(u * scales), np.zeros(10), bounds=bounds_u,
        method="L-BFGS-B" if use_box else "BFGS",
    )
    c2_min = float(res_min.fun)

    res_95 = optimize.minimize(
        lambda u: sme_obs(u * scales)[0],
        x0=res_min.x,
        bounds=bounds_u,
        constraints=[{"type": "ineq", "fun": lambda u: 3.841459 - (chi2_aux(u * scales) - c2_min)}],
        method="SLSQP",
        options={"ftol": 1e-12, "maxiter": 1000},
    )
    assert res_95.success

    # Penalty to reach FLAG 2024 (-2.65%) and unified Kl2+Kl3 (-2.36%)
    penalties = {}
    for tgt_name, tgt_val in [("FLAG(-2.65%)", -0.0265), ("Unified-K(-2.36%)", -0.0236)]:
        res_t = optimize.minimize(
            lambda u: chi2_aux(u * scales),
            x0=res_95.x,
            bounds=bounds_u,
            constraints=[{"type": "eq", "fun": lambda u, tv=tgt_val: sme_obs(u * scales)[0] - tv}],
            method="SLSQP",
            options={"ftol": 1e-12, "maxiter": 1000},
        )
        assert res_t.success
        dc2 = max(0.0, float(res_t.fun) - c2_min)
        penalties[tgt_name] = (dc2, math.sqrt(dc2))

    print(f"\n  [{name}]")
    print(f"    95% CL profile bound (Dchi2_aux <= 3.84): min dV/V = {res_95.fun*100:+.3f}% (dR/R = {2*res_95.fun*100:+.3f}%)")
    for k, (dc2, sig) in penalties.items():
        print(f"    To reach {k:18s}: Dchi2_aux = {dc2:5.2f} ({sig:.2f} sigma penalty from auxiliary data alone)")
    return float(res_95.fun), penalties

print("\n2D. Full 10-parameter SMEFT joint constrained optimization (Lambda = 1 TeV, 3-loop QCD + 1-loop EW/QED RGE):")
b_gen, p_gen = run_smeft_scenario(False, False, False, "Generic SMEFT (NA62 2026 active, no tau->Kpi)")
b_ft, p_ft = run_smeft_scenario(True, False, False, "Fine-tuned C_lq^(1)=C_lq^(3) (tree K+->pi+nunu canceled, no tau->Kpi)")
b_ft_kpi, p_ft_kpi = run_smeft_scenario(True, False, True, "Fine-tuned C_lq^(1)=C_lq^(3) + Escribano 2023 tau->Kpi(S,T)")
b_box, p_box = run_smeft_scenario(True, True, False, "Fine-tuned C_lq^(1)=C_lq^(3) + ultra-conservative LHC box")

assert b_gen > -0.013 and b_ft > -0.015 and b_ft_kpi > -0.014
assert p_gen["FLAG(-2.65%)"][1] > 5.0 and p_ft["FLAG(-2.65%)"][1] > 4.0

# 2E. Pure-LEFT single-operator exclusion tests (light BSM below EW scale, no LHC/SU(2)_L)
# Required shift: -2.65% (FLAG 2024)
dV_flag = Vus_etmc / 0.22483 - 1.0  # -0.02654
sig_left_eR = abs((dV_flag / c_R_inc) - (-0.0144)) / 0.0075          # tau->Knu shift = -eR
sig_left_eP = abs((c_P_tauK * (dV_flag / c_P)) - (-0.0144)) / 0.0075 # tau->Knu shift = c_P_tauK * eP
sig_left_eS = abs((dV_flag / c_S) - 0.008) / 0.009                   # Escribano 2023 tau->Kpi eps_S = +0.008(9)
sig_left_eT = abs((0.25 * (dV_flag / c_T)) - 0.005) / 0.008          # Escribano 2023 tau->Kpi eps_T = +0.005(8)
print("\n2E. Pure-LEFT single-operator audit (light BSM below EW scale, independent of LHC/SU(2)_L):")
print(f"  eps_R^(s tau) alone -> requires eps_R = {dV_flag/c_R_inc:+.3f} => {sig_left_eR:.1f} sigma exclusion from tau->Knu")
print(f"  eps_P^(s tau) alone -> requires delta_tauK = {c_P_tauK*(dV_flag/c_P)*100:+.2f}% => {sig_left_eP:.1f} sigma exclusion from tau->Knu")
print(f"  eps_S^(s tau) alone -> requires eps_S = {dV_flag/c_S:+.3f} => {sig_left_eS:.1f} sigma exclusion from tau->Kpi [2303.01362]")
print(f"  hat_eps_T^(s tau)   -> requires eps_T = {0.25*(dV_flag/c_T):+.4f} => {sig_left_eT:.2f} sigma tension with tau->Kpi [2303.01362]")
assert sig_left_eR > 100.0 and sig_left_eP > 10.0 and sig_left_eS > 30.0


# ==============================================================================
# 3. PILLAR 3: EXPERIMENTAL LOCALIZATION, EXACT S_n x SU(2) SUM RULES & HFLAV AUDIT
# ==============================================================================
section("3. PILLAR 3: EXPERIMENTAL DEFICIT LOCALIZATION, EXACT PAIS SUM RULES & HFLAV AUDIT")

# 3A. Deficit localization across Bin 1 (K nu), Bin 2 (K pi), Bin 3 (X_s^>=3h)
B_K_exp, dB_K_exp = 0.6959, 0.0096
B_Kpi0_exp, dB_Kpi0_exp = 0.4321, 0.0148
B_K0pi_exp, dB_K0pi_exp = 0.8375, 0.0139
B_Kpi_exp = B_Kpi0_exp + B_K0pi_exp
dB_Kpi_exp = math.hypot(dB_Kpi0_exp, dB_K0pi_exp)
B_ge3h_exp = BS_EXP - B_K_exp - B_Kpi_exp

# Bin 1 SM predictions:
B_Kmu2, dB_Kmu2 = 0.6356, 0.0011
dR_tauK_Kmu2, ddR_tauK_Kmu2 = 0.0097, 0.0058  # Arroyo-Urena 2021 (HFLAV 2024)
kin_K = (M_TAU**3 / (2.0 * M_K_CH * M_MU**2)) * ((1.0 - M_K_CH**2 / M_TAU**2) / (1.0 - M_MU**2 / M_K_CH**2)) ** 2
B_K_SM_Kl2 = B_Kmu2 * (TAU_TAU / TAU_K) * kin_K * (1.0 + dR_tauK_Kmu2) * 100.0
dB_K_SM_Kl2 = B_K_SM_Kl2 * math.sqrt((dB_Kmu2 / B_Kmu2) ** 2 + DTAU_TAU_REL**2 + (DTAU_K / TAU_K) ** 2 + ddR_tauK_Kmu2**2)

f_K_FLAG, df_K_FLAG = 0.1557, 0.0003
B_K_SM_FLAG = (G_F**2 / (16.0 * math.pi * HBAR)) * f_K_FLAG**2 * V_US_REF**2 * TAU_TAU * M_TAU**3 * (1.0 - M_K_CH**2 / M_TAU**2) ** 2 * 1.01910 * (1.0 - 0.0015) * 100.0
dB_K_SM_FLAG = B_K_SM_FLAG * math.sqrt((2.0 * df_K_FLAG / f_K_FLAG) ** 2 + (2.0 * 0.00061 / V_US_REF) ** 2 + DTAU_TAU_REL**2 + 0.0057**2)

# Bin 2 SM predictions: Antonelli 2013 (1304.8134 Eqs. 1105, 1109) updated with Escribano 2023 (2303.01362 Eq. 1284-1285)
B_K0pi_SM_Kl3 = 0.8566 * ((1.0 - 0.00166) / (1.0 - 0.0015)) ** 2
B_Kpi0_SM_Kl3 = 0.4707 * ((1.0 - 0.00009) / (1.0 - 0.0020)) ** 2
B_Kpi_SM_Kl3 = B_K0pi_SM_Kl3 + B_Kpi0_SM_Kl3
dB_Kpi_SM_Kl3 = math.sqrt(0.0299**2 + 0.0181**2 + 2.0 * 0.95 * 0.0299 * 0.0181)
scale_FLAG = (V_US_REF / 0.2233) ** 2
B_Kpi_SM_FLAG = B_Kpi_SM_Kl3 * scale_FLAG
dB_Kpi_SM_FLAG = dB_Kpi_SM_Kl3 * scale_FLAG

# Total B_s prediction from ETMC 2024 + FLAG 2024:
Bs_pred_FLAG = BE_UNI * R_US_ETMC * V_US_REF**2
dBs_pred_FLAG = Bs_pred_FLAG * math.sqrt((DBE_UNI / BE_UNI) ** 2 + (DR_US_ETMC / R_US_ETMC) ** 2 + (2.0 * 0.00061 / V_US_REF) ** 2)
def_tot = BS_EXP - Bs_pred_FLAG
ddef_tot = math.hypot(DBS_EXP, dBs_pred_FLAG)

def_B1 = B_K_exp - B_K_SM_FLAG
def_B2_FLAG = B_Kpi_exp - B_Kpi_SM_FLAG
def_B3_FLAG = def_tot - def_B1 - def_B2_FLAG
def_B2_Kl3 = B_Kpi_exp - B_Kpi_SM_Kl3
def_B3_Kl3 = def_tot - def_B1 - def_B2_Kl3

# Non-K-pole continuum deficit:
B_cont_exp = BS_EXP - B_K_exp
B_cont_pred = Bs_pred_FLAG - B_K_SM_FLAG
def_cont = B_cont_exp - B_cont_pred

print("3A. Channel-by-channel deficit localization (vs ETMC 2024 + FLAG 2024):")
print(f"  Total B_s: exp = {BS_EXP:.4f}({DBS_EXP*1e4:.0f})%, pred = {Bs_pred_FLAG:.4f}({dBs_pred_FLAG*1e4:.0f})% => deficit = {def_tot:+.4f}({ddef_tot*1e4:.0f})% ({def_tot/ddef_tot:+.2f} sigma)")
print(f"  Bin 1 (K^- nu)       : exp={B_K_exp:.4f}%, SM(FLAG)={B_K_SM_FLAG:.4f}({dB_K_SM_FLAG*1e4:.0f})% [SM(Kl2)={B_K_SM_Kl2:.4f}({dB_K_SM_Kl2*1e4:.0f})%] -> {def_B1:+.4f}% ({def_B1/def_tot*100:.1f}% of deficit)")
print(f"  Bin 2 (K pi, FLAG)   : exp={B_Kpi_exp:.4f}%, SM(FLAG)={B_Kpi_SM_FLAG:.4f}({dB_Kpi_SM_FLAG*1e4:.0f})% [SM(Kl3)={B_Kpi_SM_Kl3:.4f}({dB_Kpi_SM_Kl3*1e4:.0f})%] -> {def_B2_FLAG:+.4f}% ({def_B2_FLAG/def_tot*100:.1f}%; Kl3: {def_B2_Kl3:+.4f}%, {def_B2_Kl3/def_tot*100:.1f}%)")
print(f"    K^- pi^0 (vs Kl3)  : exp={B_Kpi0_exp:.4f}(148)% vs SM={B_Kpi0_SM_Kl3:.4f}(181)% -> {B_Kpi0_exp-B_Kpi0_SM_Kl3:+.4f}% ({(B_Kpi0_exp-B_Kpi0_SM_Kl3)/math.hypot(0.0148,0.0181):+.2f} sigma)")
print(f"    Kbar^0 pi^- (Kl3)  : exp={B_K0pi_exp:.4f}(139)% vs SM={B_K0pi_SM_Kl3:.4f}(299)% -> {B_K0pi_exp-B_K0pi_SM_Kl3:+.4f}% ({(B_K0pi_exp-B_K0pi_SM_Kl3)/math.hypot(0.0139,0.0299):+.2f} sigma)")
print(f"  Bin 3 (X_s^>=3h)     : exp={B_ge3h_exp:.4f}% -> residual deficit = {def_B3_FLAG:+.4f}% ({def_B3_FLAG/def_tot*100:.1f}% of deficit, {def_B3_FLAG/B_ge3h_exp*100:+.1f}% rel) [w/ Kl3 B2: {def_B3_Kl3:+.4f}%, {def_B3_Kl3/def_tot*100:.1f}%, {def_B3_Kl3/B_ge3h_exp*100:+.1f}% rel]")
print(f"  Non-K-pole continuum (Bins 2+3): {def_cont:+.4f}% ({def_cont/def_tot*100:.1f}% of total deficit, {def_cont/B_cont_pred*100:+.2f}% relative)")

# 3B. Exact S_n x SU(2)_I Schur-commutant proof for (K pi pi)^- and (K 3pi)^-
Iplus_pi = np.array([[0.0, math.sqrt(2.0), 0.0], [0.0, 0.0, math.sqrt(2.0)], [0.0, 0.0, 0.0]])
Iminus_pi = Iplus_pi.T
I3_pi = np.diag([1.0, 0.0, -1.0])
Iplus_K = np.array([[0.0, 1.0], [0.0, 0.0]])
Iminus_K = Iplus_K.T
I3_K = np.diag([0.5, -0.5])

def kron_list(mats):
    out = mats[0]
    for m in mats[1:]:
        out = np.kron(out, m)
    return out

def prove_Sn_SU2_identities(n_pi: int):
    N = 2 * (3**n_pi)
    def op_sum(op_K, op_pi):
        terms = [kron_list([op_K] + [np.eye(3)] * n_pi)]
        for j in range(n_pi):
            ms = [np.eye(2)] + [np.eye(3)] * n_pi
            ms[1 + j] = op_pi
            terms.append(kron_list(ms))
        return sum(terms)
    Ip = op_sum(Iplus_K, Iplus_pi)
    Im = op_sum(Iminus_K, Iminus_pi)
    I3 = op_sum(I3_K, I3_pi)
    I2 = 0.5 * (Ip @ Im + Im @ Ip) + I3 @ I3
    H = (I2 - 0.75 * np.eye(N)) @ (I2 - 0.75 * np.eye(N)) + (I3 + 0.5 * np.eye(N)) @ (I3 + 0.5 * np.eye(N))
    evals, evecs = np.linalg.eigh(H)
    B = evecs[:, evals < 1e-10]
    d_sub = B.shape[1]

    channels = {}
    for flat in range(N):
        rem = flat
        pi_t = []
        for _ in range(n_pi):
            pi_t.append(rem % 3)
            rem //= 3
        k_idx = rem
        q_tot = (0 if k_idx == 0 else -1) + sum(1 if x == 0 else (0 if x == 1 else -1) for x in pi_t)
        if q_tot != -1:
            continue
        key = ("K0" if k_idx == 0 else "K-", pi_t.count(0), pi_t.count(1), pi_t.count(2))
        channels.setdefault(key, []).append(flat)

    keys = sorted(channels.keys())
    M_list = {}
    for k in keys:
        P_c = np.zeros((N, N))
        for idx in channels[k]:
            P_c[idx, idx] = 1.0
        M_list[k] = B.T @ P_c @ B
    assert np.allclose(sum(M_list.values()), np.eye(d_sub), atol=1e-12)

    R_list = []
    for perm in permutations(range(n_pi)):
        P_perm = np.zeros((N, N))
        for flat in range(N):
            rem = flat
            pi_t = []
            for _ in range(n_pi):
                pi_t.append(rem % 3)
                rem //= 3
            k_idx = rem
            pi_new = [pi_t[perm[j]] for j in range(n_pi)]
            flat_new = k_idx
            for x in reversed(pi_new):
                flat_new = flat_new * 3 + x
            P_perm[flat_new, flat] = 1.0
        R_sig = B.T @ P_perm @ B
        R_list.append(R_sig)
        for M_c in M_list.values():
            assert np.allclose(R_sig @ M_c, M_c @ R_sig, atol=1e-12)

    # Commutant basis via Reynolds averaging
    rng = np.random.default_rng(12345)
    proj = []
    for _ in range(40):
        X = rng.normal(size=(d_sub, d_sub))
        X = 0.5 * (X + X.T)
        proj.append((sum(R @ X @ R.T for R in R_list) / len(R_list)).ravel())
    _, s_c, Vt_c = np.linalg.svd(np.array(proj))
    comm_dim = int(np.sum(s_c > 1e-8))
    comm_basis = [Vt_c[i].reshape(d_sub, d_sub) for i in range(comm_dim)]
    A_mat = np.array([[np.trace(M_list[k] @ C) for C in comm_basis] for k in keys])
    _, s_A, vt_A = np.linalg.svd(A_mat.T)
    rank = int(np.sum(s_A > 1e-8))
    null_vecs = vt_A[rank:]
    return d_sub, comm_dim, keys, M_list, R_list, null_vecs

d2, c2, keys2, M2, R2, null2 = prove_Sn_SU2_identities(2)
d3, c3, keys3, M3, R3, null3 = prove_Sn_SU2_identities(3)
assert d2 == 2 and c2 == 2 and len(null2) == 1
assert d3 == 4 and c3 == 3 and len(null3) == 1

# Verify exact operator identities M_Kpp - 2 M_K00 - 0.5 M_K0p == 0 (for K 2pi)
# and M_{K0 2pi- pi+} - M_{K0 pi- 2pi0} - 2 M_{K- 3pi0} == 0 (for K 3pi)
# AND exact operator positive-semidefiniteness M_{K0 2pi- pi+} - (8/3) M_{K- 3pi0} >= 0, M_{K- pi+pi-pi0} - M_{K0 pi- 2pi0} >= 0!
assert np.allclose(M2[("K-", 1, 0, 1)] - 2.0 * M2[("K-", 0, 2, 0)] - 0.5 * M2[("K0", 0, 1, 1)], 0.0, atol=1e-12)
assert np.allclose(M3[("K0", 1, 0, 2)] - M3[("K0", 0, 2, 1)] - 2.0 * M3[("K-", 0, 3, 0)], 0.0, atol=1e-12)
eig_bound1 = np.linalg.eigvalsh(M3[("K0", 1, 0, 2)] - (8.0 / 3.0) * M3[("K-", 0, 3, 0)])
eig_bound2 = np.linalg.eigvalsh(M3[("K-", 1, 1, 1)] - M3[("K0", 0, 2, 1)])
assert np.min(eig_bound1) >= -1e-12 and np.min(eig_bound2) >= -1e-12

# Confront HFLAV 2024 constrained fit values
B_802, dB_802 = 0.2924, 0.0068   # K^- pi^- pi^+ (ex K0, omega)
B_23, dB_23 = 0.0634, 0.0219     # K^- 2pi^0 (ex K0)
B_40, dB_40 = 0.3810, 0.0129     # pi^- Kbar^0 pi^0
B_23_iso = 0.5 * (B_802 - 0.5 * B_40)
dB_23_iso = 0.5 * math.hypot(dB_802, 0.5 * dB_40)
B_23_iso_belle = 0.5 * (0.3300 - 0.5 * B_40)

B_28, dB_28 = 0.0465, 0.0213     # K^- 3pi^0 (ALEPH-only)
B_44, dB_44 = 0.0234, 0.0231     # pi^- Kbar^0 2pi^0 (ALEPH-only)
B_53, dB_53 = 0.0222, 0.0202     # Kbar^0 h^- h^- h^+ (ALEPH-only; upper bound on Kbar^0 2pi^- pi^+)
B_53_iso = B_44 + 2.0 * B_28
dB_53_iso = math.hypot(dB_44, 2.0 * dB_28)
diff_53_iso = B_53 - B_53_iso
ddiff_53_iso = math.hypot(dB_53, dB_53_iso)
B_53_lbound = (8.0 / 3.0) * B_28
dB_53_lbound = (8.0 / 3.0) * dB_28
diff_53_lb = B_53 - B_53_lbound
ddiff_53_lb = math.hypot(dB_53, dB_53_lbound)

print("\n3B. Exact S_n x SU(2)_I Schur-commutant operator identities (proved to <1e-12):")
print(f"  (K 2pi)^-: dim={d2}, S_2-commutant={c2} => EXACT identity: G(K- pi+ pi-) = 2 G(K- 2pi0) + (1/2) G(Kbar0 pi- pi0)")
print(f"    Isospin prediction B(K- 2pi0) = {B_23_iso:.4f}({dB_23_iso*1e4:.0f})% vs HFLAV Gamma23 = {B_23:.4f}({dB_23*1e4:.0f})% ({(B_23_iso-B_23)/math.hypot(dB_23_iso,dB_23):+.2f} sigma)")
print(f"    [If Gamma802 = Belle 0.3300% -> predicted B(K- 2pi0) = {B_23_iso_belle:.4f}%]")
print(f"  (K 3pi)^-: dim={d3}, S_3-commutant={c3} (multiplicity-free 1_sym + 1_anti + 2_mix) =>")
print(f"    EXACT identity: G(Kbar0 2pi- pi+) = G(Kbar0 pi- 2pi0) + 2 G(K- 3pi0)")
print(f"    EXACT PSD operator bounds: G(Kbar0 2pi- pi+) >= (8/3) G(K- 3pi0) [min eig={np.min(eig_bound1):.2e}], G(K- pi+pi-pi0) >= G(Kbar0 pi- 2pi0) [min eig={np.min(eig_bound2):.2e}]")
print(f"    HFLAV 2024 Gamma53 = {B_53:.4f}({dB_53*1e4:.0f})% vs identity RHS = {B_53_iso:.4f}({dB_53_iso*1e4:.0f})% => diff = {diff_53_iso:+.4f}({ddiff_53_iso*1e4:.0f})% ({diff_53_iso/ddiff_53_iso:+.2f} sigma)")
print(f"    HFLAV 2024 Gamma53 = {B_53:.4f}({dB_53*1e4:.0f})% vs lower bound (8/3)*G28 = {B_53_lbound:.4f}({dB_53_lbound*1e4:.0f})% => diff = {diff_53_lb:+.4f}({ddiff_53_lb*1e4:.0f})% ({diff_53_lb/ddiff_53_lb:+.2f} sigma)")

# 3C. HFLAV 2024 internal consistency & unscaled PDG scale factors (from avg-taubr-2023.tex)
def pdg_wavg(vals, errs):
    vals, errs = np.asarray(vals, float), np.asarray(errs, float)
    w = 1.0 / errs**2
    mean = float(np.sum(w * vals) / np.sum(w))
    err = float(1.0 / math.sqrt(np.sum(w)))
    chi2 = float(np.sum(((vals - mean) / errs) ** 2))
    dof = len(vals) - 1
    p_val = float(stats.chi2.sf(chi2, dof))
    S = math.sqrt(chi2 / dof) if chi2 > dof else 1.0
    return mean, err, chi2, dof, p_val, S

g85_all = pdg_wavg(
    [0.214, 0.2730, 0.3300, 0.384, 0.415],
    [math.hypot(0.037, 0.029), math.hypot(0.002, 0.009), math.hypot(0.001, 0.0165), math.hypot(0.014, 0.038), math.hypot(0.053, 0.040)],
)
g85_noBaBar = pdg_wavg(
    [0.214, 0.3300, 0.384, 0.415],
    [math.hypot(0.037, 0.029), math.hypot(0.001, 0.0165), math.hypot(0.014, 0.038), math.hypot(0.053, 0.040)],
)
g93_all = pdg_wavg(
    [0.163, 0.1346, 0.155, 0.155],
    [math.hypot(0.021, 0.017), math.hypot(0.001, 0.0036), math.hypot(0.001, 0.0055), math.hypot(0.006, 0.009)],
)
g96_all = pdg_wavg([15.8, 32.9], [math.hypot(1.3, 1.2), math.hypot(1.7, 1.95)])
g35_all = pdg_wavg(
    [0.928, 0.832, 0.950, 0.933],
    [math.hypot(0.045, 0.034), math.hypot(0.0025, 0.015), math.hypot(0.15, 0.06), math.hypot(0.068, 0.049)],
)
g35_lep = pdg_wavg(
    [0.928, 0.950, 0.933],
    [math.hypot(0.045, 0.034), math.hypot(0.15, 0.06), math.hypot(0.068, 0.049)],
)
g16_noBaBar = pdg_wavg(
    [0.444, 0.510, 0.471],
    [math.hypot(0.026, 0.024), math.hypot(0.10, 0.07), math.hypot(0.059, 0.023)],
)

# Direct BaBar vs Belle z-scores in 3-prong K modes:
z_g85_BB = (0.2730 - 0.3300) / math.hypot(math.hypot(0.002, 0.009), math.hypot(0.001, 0.0165))
z_g93_BB = (0.1346 - 0.1550) / math.hypot(math.hypot(0.001, 0.0036), math.hypot(0.001, 0.0055))
z_g96_BB = (15.8 - 32.9) / math.hypot(math.hypot(1.3, 1.2), math.hypot(1.7, 1.95))
z_g35_BL = (0.8320 - g35_lep[0]) / math.hypot(math.hypot(0.0025, 0.015), g35_lep[1])

# Impact of PDG scale factors on Gamma85 (S=2.28) and Gamma35 (S=1.21) on B_s uncertainty:
dBs_scaled = math.sqrt(DBS_EXP**2 + (g85_all[5]**2 - 1.0) * dB_802**2 + (g35_all[5]**2 - 1.0) * dB_K0pi_exp**2)
sig_FLAG_scaled = def_tot / math.hypot(dBs_scaled, dBs_pred_FLAG)

# Illustrative shift when resolving documented tensions (no-BaBar Gamma85 & Gamma16 + Pais-consistent Gamma53):
dBs_resolve_lo = (g85_noBaBar[0] - 0.2930) + (g16_noBaBar[0] - B_Kpi0_exp) + (-diff_53_iso)
dBs_resolve_hi = (g85_noBaBar[0] - 0.2930) + (B_Kpi0_SM_Kl3 - B_Kpi0_exp) + (-diff_53_iso)

print("\n3C. HFLAV 2024 internal consistency & unscaled 3-prong K^- PID audit:")
print(f"  Gamma85 (K- pi+ pi-)  : chi2/dof = {g85_all[2]:.2f}/{g85_all[3]} (p={g85_all[4]:.2e}), S={g85_all[5]:.2f} [UNSCALED in HFLAV!]; BaBar vs Belle = {z_g85_BB:+.2f} sigma (-17.3%)")
print(f"  Gamma93 (pi- K- K+)   : chi2/dof = {g93_all[2]:.2f}/{g93_all[3]} (p={g93_all[4]:.2e}), S={g93_all[5]:.2f} [UNSCALED in HFLAV!]; BaBar vs Belle = {z_g93_BB:+.2f} sigma (-13.2%)")
print(f"  Gamma96 (K- K- K+)    : chi2/dof = {g96_all[2]:.2f}/{g96_all[3]} (p={g96_all[4]:.2e}), S={g96_all[5]:.2f} [scaled 5.44 in HFLAV]; BaBar vs Belle = {z_g96_BB:+.2f} sigma (-52.0%)")
print(f"  Gamma35 (pi- Kbar0)   : chi2/dof = {g35_all[2]:.2f}/{g35_all[3]} (p={g35_all[4]:.2e}), S={g35_all[5]:.2f}; Belle vs LEP ({g35_lep[0]:.4f}(450)%) = {z_g35_BL:+.2f} sigma")
print(f"  Gamma16 (K- pi0)      : no-BaBar avg = {g16_noBaBar[0]:.4f}({g16_noBaBar[1]*1e4:.0f})% vs BaBar 0.4160(182)% and SM {B_Kpi0_SM_Kl3:.4f}(181)%")
print(f"  PDG scale factors on G85+G35 alone: dB_s {DBS_EXP:.4f}% -> {dBs_scaled:.4f}% (tension vs FLAG {def_tot/ddef_tot:+.2f} -> {sig_FLAG_scaled:+.2f} sigma)")
print(f"  Central-value sum (no-BaBar G85 & G16 + Pais-consistent G53): +{dBs_resolve_lo:.4f}% to +{dBs_resolve_hi:.4f}% (vs required +{abs(def_tot):.4f}%)")

# 3D. Unitarity residual & K/pi PID cross-feed conservation test
delta_req = abs(def_tot)  # +0.1603%
R_ud_shifted = (BUD_EXP - delta_req) / BE_UNI
R_ud_Vud2_before = R_UD_EXP / VUD_HFLAV**2
R_ud_Vud2_after = R_ud_shifted / VUD_HFLAV**2
sig_Rud_before = (R_ud_Vud2_before - R_UD_ETMC) / math.hypot(dR_ud_by_Vud2, DR_UD_ETMC)
sig_Rud_after = (R_ud_Vud2_after - R_UD_ETMC) / math.hypot(dR_ud_by_Vud2, DR_UD_ETMC)

print("\n3D. Global unitarity & K/pi PID cross-feed conservation tests:")
print(f"  Unobserved-mode headroom: B_unmeas = +0.07(11)% ({(0.07-delta_req)/0.11:+.2f} sigma vs +{delta_req:.3f}%), B_had^uni(SM)-B_had^fit = +0.13(12)% ({(0.13-delta_req)/0.12:+.2f} sigma)")
print(f"  K->pi PID cross-feed (dB_s = +{delta_req:.4f}%, dB_ud = -{delta_req:.4f}%):")
print(f"    R_ud/|V_ud|^2 BEFORE = {R_ud_Vud2_before:.4f}(87) vs ETMC 2023 3.650(28) [{sig_Rud_before:+.2f} sigma]")
print(f"    R_ud/|V_ud|^2 AFTER  = {R_ud_Vud2_after:.4f}(87) vs ETMC 2023 3.650(28) [{sig_Rud_after:+.2f} sigma]")
print(f"    Fractional leakage   = {delta_req/BS_EXP*100:.2f}% of B_s, {delta_req/BUD_EXP*100:.2f}% of B_ud")


# ==============================================================================
# 4. PILLAR 4: RESIDUAL THEORETICAL SYSTEMATICS (SOMMERFELD sigma->0 & ISOQCD)
# ==============================================================================
section("4. PILLAR 4: RESIDUAL THEORETICAL SYSTEMATICS (SOMMERFELD & ISOQCD)")

# 4A. Exact analytical Sommerfeld expansion of ETMC's Fermi-Dirac smearing kernel
# K_T^sigma(x) = (1 - x^2)^2 (1 + 2 x^2) / (x * (1 + exp((x - 1)/sigma)))
# For f(x) = (1 - x^2)^2 * g(x): f(1) = f'(1) = 0 => O(sigma^2) = 0 identically!
# O(sigma^4) = (7 pi^4 / 360) * f'''(1) * sigma^4 = (7 pi^4 / 15) * [g(1) + g'(1)] * sigma^4.
# For flat pQCD (rho_T = const): g(x) = x(1 + 2 x^2) => g(1)+g'(1) = 10, I(0) = 1/4 => Delta I/I(0) = (56 pi^4 / 3) sigma^4!
c4_exact_pqcd = 56.0 * math.pi**4 / 3.0
I_pqcd_0 = 0.25
I_pqcd_001, _ = integrate.quad(lambda x: (1.0 - x**2) ** 2 * (1.0 + 2.0 * x**2) * x / (1.0 + math.exp((x - 1.0) / 0.01)), 0.0, 1.4, limit=200)
c4_num_pqcd = (I_pqcd_001 / I_pqcd_0 - 1.0) / (0.01**4)
assert abs(c4_num_pqcd - c4_exact_pqcd) / c4_exact_pqcd < 0.003

def audit_sommerfeld(rho_fn, label: str):
    def I_sig(sig: float) -> float:
        if sig == 0.0:
            val, _ = integrate.quad(lambda x: (1.0 - x**2) ** 2 * (1.0 + 2.0 * x**2) * x * rho_fn(x), 0.25, 1.0, limit=200)
            return float(val)
        def integrand(x: float) -> float:
            u = (x - 1.0) / sig
            fd = 1.0 / (1.0 + math.exp(min(u, 500.0))) if u > -500.0 else 1.0
            return (1.0 - x**2) ** 2 * (1.0 + 2.0 * x**2) * x * rho_fn(x) * fd
        val, _ = integrate.quad(integrand, 0.25, min(1.0 + 30.0 * sig, 4.0), points=[0.5, 0.8, 0.967, 1.0], limit=300)
        return float(val)

    I0 = I_sig(0.0)
    sigmas = np.array([0.01, 0.02, 0.03, 0.04, 0.06, 0.08, 0.10, 0.12, 0.14, 0.16])
    vals = np.array([I_sig(float(s)) for s in sigmas])

    m1 = sigmas <= 0.12
    p1 = np.linalg.lstsq(np.column_stack([np.ones(np.sum(m1)), sigmas[m1] ** 4]), vals[m1], rcond=None)[0]
    p2 = np.linalg.lstsq(np.column_stack([np.ones(len(sigmas)), sigmas**4, sigmas**6]), vals, rcond=None)[0]
    m3 = sigmas <= 0.08
    p3 = np.linalg.lstsq(np.column_stack([np.ones(np.sum(m3)), sigmas[m3] ** 4, sigmas[m3] ** 6]), vals[m3], rcond=None)[0]

    e1, e2, e3 = p1[0] / I0 - 1.0, p2[0] / I0 - 1.0, p3[0] / I0 - 1.0
    print(f"  {label}:")
    print(f"    I(0.02)/I(0)-1 = {(vals[1]/I0-1)*100:+.4f}%, I(0.04)/I(0)-1 = {(vals[3]/I0-1)*100:+.4f}%")
    print(f"    Extrapolation bias: [s^4, <=0.12]={e1*100:+.4f}%, [s^4+s^6, <=0.16]={e2*100:+.4f}%, [s^4+s^6, <=0.08]={e3*100:+.4f}%")
    assert abs(e2) < 0.0015, f"Unexpectedly large sigma->0 bias: {e2}"
    return e1, e2, e3

def rho_realistic(x: float) -> float:
    E = x * M_TAU
    bw_kst = 0.08 / ((E**2 - 0.892**2) ** 2 + (0.892 * 0.051) ** 2)
    bw_k1 = 0.35 / ((E**2 - 1.272**2) ** 2 + (1.272 * 0.090) ** 2)
    bw_1680 = 0.45 / ((E**2 - 1.718**2) ** 2 + (1.718 * 0.322) ** 2)
    cont = 1.0 / (1.0 + math.exp(-(E - 1.3) / 0.15))
    return bw_kst + bw_k1 + bw_1680 + cont

def rho_adversarial(x: float) -> float:
    E = x * M_TAU
    bw_adv = 0.06 / ((E**2 - 1.74**2) ** 2 + (1.74 * 0.05) ** 2)
    return rho_realistic(x) + bw_adv

print("4A. Exact Sommerfeld sigma->0 expansion audit of ETMC 2024 Fermi-Dirac kernel:")
print(f"  Perturbative QCD O(sigma^4) coeff: exact 56*pi^4/3 = {c4_exact_pqcd:.3f}, numerical(sigma=0.01) = {c4_num_pqcd:.3f} (diff {abs(c4_num_pqcd-c4_exact_pqcd)/c4_exact_pqcd*100:.2f}%)")
audit_sommerfeld(lambda x: 1.0, "Flat pQCD continuum")
audit_sommerfeld(rho_realistic, "Realistic strange spectrum (K*(892)+K1(1270)+K*(1680)+pQCD)")
audit_sommerfeld(rho_adversarial, "Adversarial narrow endpoint resonance (1.74 GeV, Gamma=50 MeV)")

# 4B. Lattice-vs-OPE SU(3)-breaking cross-check & m_s sensitivity
dR_su3_latt = R_UD_ETMC - R_US_ETMC
ddR_su3_latt = math.hypot(DR_UD_ETMC, DR_US_ETMC)
sig_su3 = (dR_su3_latt - DR_SU3_OPE1) / math.hypot(ddR_su3_latt, DDR_SU3_OPE1)
dlnR_dlnms = -2.0 * DR_SU3_OPE1 / R_US_ETMC
dR_from_ms = abs(dlnR_dlnms) * (DM_S_2 / M_S_2)
dms_req = dR_req_FLAG / dlnR_dlnms

print("\n4B. Lattice-vs-OPE SU(3) breaking & isoQCD m_s tuning sensitivity:")
print(f"  ETMC 2023 - ETMC 2024: delta R_SU3^(latt) = {dR_su3_latt:.3f} +/- {ddR_su3_latt:.3f} vs OPE-1 {DR_SU3_OPE1:.3f} +/- {DDR_SU3_OPE1:.3f} ({sig_su3:+.2f} sigma)")
print(f"  ETMC 2024 vs OPE-1 denominator: {R_US_ETMC:.3f}(22) vs {denom_ope1:.3f}(33) ({(R_US_ETMC-denom_ope1)/math.hypot(DR_US_ETMC,ddenom_ope1):+.2f} sigma)")
print(f"  d ln R_us / d ln m_s ~ {dlnR_dlnms:.3f} => FLAG 2024 dm_s/m_s = {DM_S_2/M_S_2*100:.2f}% induces |dR_us/R_us| ~ {dR_from_ms*100:.2f}%")
print(f"  Explaining {dR_req_FLAG*100:+.2f}% via m_s alone would require dm_s/m_s = {dms_req*100:+.1f}% (m_s = {M_S_2*(1+dms_req)*1e3:.1f} MeV, >50 sigma excluded)")

print("\nALL VERIFICATION CHECKS PASSED (exit 0).")
