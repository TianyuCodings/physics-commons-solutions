#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-006574 (PC-6574):
Three-sigma discrepancy between |V_us| determinations from inclusive hadronic
tau decays and kaon decays.

Verifies:
  0. Benchmark tensions between ETMC 2024 / HFLAV OPE-1 and kaon / unitarity benchmarks.
  1. Partial IB + QED bounds: initial-state leptonic QED kernel identity and
     positivity lower bounds (Di Carlo et al. 2603.29016 & Bruno et al. 2607.00564),
     zero-double-counting propagation of 4-loop O(alpha alpha_s) from H.-J. Chen,
     L.-B. Chen & Z.-Q. Chen (2612.05224, massless-quark limit), UV chiral-spurion
     and IR unitary coupled-channel K*(892) SIB estimates, and 1+2-meson IB+QED
     budget (noting >=3-hadron and non-factorizable QED terms are NOT computed).
  2. Multi-operator dimension-6 SMEFT (3-loop QCD + 1-loop EW/QED RGE from
     1706.00410) and single-operator pure-LEFT JOINT global likelihood fits
     properly incorporating the full inclusive-tau uncertainty (~0.91%).
  3. Experimental strange-tau audit: deficit decomposition, algebraic verification
     of A. Rouge's (hep-ph/0303212, Eqs. (10)-(11)) isospin identities and implied
     positivity bounds, HFLAV 2024 internal consistency checks, directional input-
     replacement sensitivity illustration, and global unitarity/cross-feed checks.
  4. Partial residual isoQCD theory audit: Sommerfeld sigma->0 smearing expansion
     of ETMC's Fermi-Dirac kernel, lattice-vs-OPE SU(3) breaking, and m_s sensitivity.

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
Exit status: 0 on full verification success.
"""

import os
for _var in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[_var] = "1"

import math
from itertools import permutations
import numpy as np
from scipy import integrate, optimize, stats

np.set_printoptions(precision=6, suppress=True)


def section(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ==============================================================================
# 0. PUBLISHED INPUTS & BENCHMARK TENSIONS
# ==============================================================================
section("0. BENCHMARK TENSIONS (ETMC 2024 & OPE-1 vs KAON & CKM UNITARITY)")

# Published constants (PDG 2024, HFLAV 2024 [2411.18639], FLAG 2024 [2411.04268],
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
G_F = 1.1663787e-5              # GeV^-2 [2411.18639]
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

# Quark masses at mu = 2 GeV (FLAG 2024 Nf=2+1+1 [2411.04268 Sec. 4.1.3-4.1.4])
M_U_2 = 0.00214                 # GeV
M_D_2 = 0.00470                 # GeV
M_S_2 = 0.09344                 # GeV
DM_S_2 = 0.00068                # GeV
M_L_2 = 0.5 * (M_U_2 + M_D_2)   # 0.00342 GeV
R_FLAG24 = 35.9                 # (m_s - m_ud) / (m_d - m_u) = 35.9(1.7) [2411.04268]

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

# Reproduce ETMC 2024 [2403.05404 Eqs. (2)-(3)] and HFLAV OPE-1 |V_us|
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
    ("Kirk & van Dyk 2026 global",   0.2249,  0.0005),
    ("CKM unitarity (HFLAV V_ud)",   0.2272,  0.0011),
]
for label, vref, dvref in BENCHMARKS:
    diff = Vus_etmc - vref
    ddiff = math.hypot(dVus_etmc, dvref)
    sig = diff / ddiff
    dV_rel = Vus_etmc / vref - 1.0
    ddV_rel = ddiff / vref
    dR_rel = (Vus_etmc / vref) ** 2 - 1.0
    ddR_rel = 2.0 * (Vus_etmc / vref) ** 2 * math.hypot(dVus_etmc / Vus_etmc, dvref / vref)
    print(f"  vs {label:30s}: dV_us = {diff:+.5f}({ddiff*1e5:.0f}) [{sig:+.2f} sigma], "
          f"dV/V = {dV_rel*100:+.2f} +/- {ddV_rel*100:.2f}%, dR/R = {dR_rel*100:+.2f} +/- {ddR_rel*100:.2f}%")


# ==============================================================================
# 1. PILLAR 1: PARTIAL IB & QED BOUNDS (LEPTONIC, O(alpha alpha_s), UV/IR SIB, 1+2 MESONS)
# ==============================================================================
section("1. PILLAR 1: QED KERNEL BOUNDS, O(alpha alpha_s), UV/IR SIB & 1+2-MESON BUDGET")

# 1A. Verification of Di Carlo et al. (2603.29016 Eqs. (15)-(16), (21)-(24) & unnumbered g_T)
#     vs Bruno et al. (2607.00564 Eqs. (110)-(113), (116) for tau data in muon g-2)
def w_T(s: float) -> float:
    return (1.0 - s) ** 2 * (1.0 + 2.0 * s)

def w_L(s: float) -> float:
    return (1.0 - s) ** 2

def g_T_dicarlo(s: float) -> float:
    """Di Carlo et al. 2603.29016, unnumbered equation immediately after Eq. (24)."""
    return (
        (1.0 - s) * (61.0 + 37.0 * s - 20.0 * s**2)
        + 6.0 * s**2 * (3.0 + 10.0 * s) * math.log(s)
        - 24.0 * (1.0 + 2.0 * s) * (1.0 - s) ** 2 * math.log(1.0 - s)
    ) / 12.0

def g_L_dicarlo(s: float) -> float:
    """Di Carlo et al. 2603.29016, Eq. (24)."""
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
    """Bruno et al. 2607.00564, Eqs. (110)-(113) and (116)."""
    kap = w_T(s)
    B_log = -4.0 * math.log(1.0 - s)
    B1 = (3.0 + 10.0 * s) * s**2 / kap
    B2 = (1.0 - s) * (61.0 + 37.0 * s - 20.0 * s**2) / (6.0 * kap)
    return B_log + B1 * math.log(s) + B2

# Verify algebraic identity phi_T_dicarlo(s) == delta_kappa_bruno(s) on (0, 1)
s_grid = np.linspace(1e-5, 1.0 - 1e-5, 5000)
max_diff_num = max(abs(2.0 * g_T_dicarlo(float(s)) - w_T(float(s)) * delta_kappa_bruno(float(s))) for s in s_grid)
max_rel_T = max(abs(phi_T_dicarlo(float(s)) - delta_kappa_bruno(float(s))) / abs(phi_T_dicarlo(float(s))) for s in s_grid)
assert max_diff_num < 1e-14 and max_rel_T < 1e-11

# Massless partonic average <phi_T>_part = 137/12
num_part, _ = integrate.quad(lambda s: 2.0 * g_T_dicarlo(s), 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
den_part, _ = integrate.quad(w_T, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
phi_T_part = num_part / den_part
assert abs(den_part - 0.5) < 1e-14
assert abs(phi_T_part - 137.0 / 12.0) < 1e-12

# Global infima of phi_T(s) and phi_L(s) on (0, 1)
res_inf_T = optimize.minimize_scalar(phi_T_dicarlo, bounds=(1e-8, 0.05), method="bounded", options={"xatol": 1e-14})
s0_T = float(res_inf_T.x)
phi_T_min = float(res_inf_T.fun)
dip_T = 61.0 / 6.0 - phi_T_min
assert abs(phi_T_min - 10.1666665432) < 1e-8
assert abs(dip_T - 1.235e-7) < 2e-9

dphi_L = np.diff([phi_L_dicarlo(float(s)) for s in s_grid])
assert np.all(dphi_L > 0.0), "phi_L must be strictly increasing on (0, 1)"
s_phys_grid = np.linspace(0.01, 1.0 - 1e-5, 4000)
dphi_T_phys = np.diff([phi_T_dicarlo(float(s)) for s in s_phys_grid])
assert np.all(dphi_T_phys > 0.0), "phi_T must be strictly increasing on physical support"

s_K = (M_K_CH / M_TAU) ** 2
s_Kpi = ((M_K_CH + M_PI_0) / M_TAU) ** 2

pref_0 = ALPHA_0 / (4.0 * math.pi)
pref_mtau = ALPHA_MTAU / (4.0 * math.pi)

bound_global_0 = pref_0 * (phi_T_min - 137.0 / 12.0)
bound_global_mtau = pref_mtau * (phi_T_min - 137.0 / 12.0)
bound_L_sK_mtau = pref_mtau * (phi_L_dicarlo(s_K) - 137.0 / 12.0)
bound_T_sKpi_mtau = pref_mtau * (phi_T_dicarlo(s_Kpi) - 137.0 / 12.0)
bound_L_sK_0 = pref_0 * (phi_L_dicarlo(s_K) - 137.0 / 12.0)
bound_T_sKpi_0 = pref_0 * (phi_T_dicarlo(s_Kpi) - 137.0 / 12.0)

# W-mass scheme zero crossings (2603.29016 Eqs. (22)-(23))
dZ_W = -4.5 + math.log(M_TAU**2 / M_W_HFLAV**2)
s_star_T = optimize.brentq(lambda s: phi_T_dicarlo(s) + dZ_W, 0.05, 0.95)
s_star_L = optimize.brentq(lambda s: phi_L_dicarlo(s) + dZ_W, 0.05, 0.95)
E_star_T = math.sqrt(s_star_T) * M_TAU
E_star_L = math.sqrt(s_star_L) * M_TAU
assert abs(bound_global_0 * 100.0 - (-0.07259)) < 2e-5
assert abs(bound_global_mtau * 100.0 - (-0.07454)) < 2e-5
assert abs(bound_L_sK_mtau * 100.0 - (-0.05776)) < 2e-5
assert abs(bound_T_sKpi_mtau * 100.0 - (-0.06404)) < 2e-5
assert abs(E_star_T - 1.2099) < 2e-4 and abs(E_star_L - 1.1324) < 2e-4

print("1A. Initial-state leptonic QED kernel (2603.29016 Eqs. (21)-(24) vs 2607.00564 Eqs. (110)-(113),(116)):")
print(f"  Max |2 g_T(2603.29016) - w_T*delta_kappa(2607.00564)| = {max_diff_num:.2e} (max rel = {max_rel_T:.2e})")
print(f"  Massless partonic average <phi_T>_part = {phi_T_part:.8f} (= 137/12)")
print(f"  phi_T global inf on (0,1) = {phi_T_min:.10f} at s0 = {s0_T:.4e} (dip below 61/6 = {dip_T:.3e})")
print(f"  phi_L strictly increasing on (0,1): inf phi_L = 61/6 = {61/6:.10f}")
print(f"  Global positivity lower bound (all rho_T,L >= 0 on (0,1)):")
print(f"    with alpha(0)     : dR_us^(lep, had-part)/R_us >= {bound_global_0*100:+.5f}%")
print(f"    with alpha(m_tau) : dR_us^(lep, had-part)/R_us >= {bound_global_mtau*100:+.5f}%")
print(f"  Physical strange support bounds (s_K={s_K:.5f}, s_Kpi={s_Kpi:.5f}):")
print(f"    L channel (s = s_K)    : phi_L(s_K)   = {phi_L_dicarlo(s_K):.6f} -> {bound_L_sK_0*100:+.5f}% [alpha(0)], {bound_L_sK_mtau*100:+.5f}% [alpha(m_tau)]")
print(f"    T channel (s >= s_Kpi) : phi_T(s_Kpi) = {phi_T_dicarlo(s_Kpi):.6f} -> {bound_T_sKpi_0*100:+.5f}% [alpha(0)], {bound_T_sKpi_mtau*100:+.5f}% [alpha(m_tau)]")
print(f"  W-mass scheme zero crossings (delta Z_tau^(W) = {dZ_W:.4f}):")
print(f"    T channel: s_*^T = {s_star_T:.4f}, E_*^T = {E_star_T:.4f} GeV (VkVk [K*(892)<E_*^T] < 0, AkAk [K1(1270)>E_*^T] > 0)")
print(f"    L channel: s_*^L = {s_star_L:.4f}, E_*^L = {E_star_L:.4f} GeV")

# 1B. Zero-double-counting propagation of H.-J. Chen, L.-B. Chen & Z.-Q. Chen (2612.05224,
#     Eqs. (23)-(24) & Table I, massless-quark nonstrange calculation carried over to u-bar s
#     in the massless limit since Q_s = Q_d = -1/3, up to O(alpha alpha_s m_s^2/m_tau^2) and NP effects)
cW2_os = (M_W_OS / M_Z) ** 2
sW2_os = 1.0 - cW2_os
c_had = 85.0 / 24.0 - math.pi**2 / 2.0  # Erler hep-ph/0211345 Eq. (2)
c_lep = 25.0 / 8.0 - math.pi**2 / 2.0   # Erler hep-ph/0211345 Eq. (3)
c_erler_ratio = c_had - c_lep           # +5/12, Erler hep-ph/0211345 Eq. (4)
assert abs(c_erler_ratio - 5.0 / 12.0) < 1e-14
c_mixed = 485.0 / 144.0 - math.pi**2 / 2.0 - 1.0 / (2.0 * sW2_os) - (cW2_os / (4.0 * sW2_os**2)) * math.log(cW2_os)
# In R_us = Gamma_s / Gamma_e:
#   true ratio O(alpha alpha_s) coeff (rel to S(m_tau, M_Z)) = c_mixed - c_lep (dividing alpha_s/pi by S_EW^{sub,lep})
#   ETMC multiplicative S_EW = S(m_tau, M_Z)*(S_EW^{sub,had}/S_EW^{sub,lep}) generates (c_had - c_lep) = +5/12
#   difference cancels c_lep (and -pi^2/2) identically: c_inc = (c_mixed - c_lep) - (c_had - c_lep) = c_mixed - c_had
c_ratio_tot = c_mixed - c_lep
c_inc = c_ratio_tot - c_erler_ratio
c_inc_exact = -25.0 / 144.0 - 1.0 / (2.0 * sW2_os) - (cW2_os / (4.0 * sW2_os**2)) * math.log(cW2_os)
assert abs(c_inc - c_inc_exact) < 1e-14

d_alpha_born = (ALPHA_MTAU / math.pi) * c_had
d_aas_width_born = (ALPHA_MTAU * ALPHA_S_MTAU / math.pi**2) * c_mixed
d_aas_ratio_born = (ALPHA_MTAU * ALPHA_S_MTAU / math.pi**2) * c_ratio_tot
d_aas_erler_ratio_born = (ALPHA_MTAU * ALPHA_S_MTAU / math.pi**2) * c_erler_ratio
d_aas_inc_born = (ALPHA_MTAU * ALPHA_S_MTAU / math.pi**2) * c_inc
assert abs(d_alpha_born * 100.0 - (-0.3323)) < 5e-4
assert abs(d_aas_width_born * 100.0 - (-0.0673)) < 5e-4

R_us_isoQCD = R_US_ETMC / 1.0201  # 3.3399
R_us_iso_over_Born = R_us_isoQCD / 3.0  # 1.1133
d_aas_width_Rus = d_aas_width_born / R_us_iso_over_Born
d_aas_ratio_Rus = d_aas_ratio_born / R_us_iso_over_Born
d_aas_erler_ratio_Rus = d_aas_erler_ratio_born / R_us_iso_over_Born
d_aas_inc_Rus = d_aas_inc_born / R_us_iso_over_Born
# Naive O(alpha alpha_s m_s^2 / m_tau^2) scale estimate from carrying massless result to strange channel:
d_aas_ms_est = abs(d_aas_width_Rus) * (M_S_2 / M_TAU) ** 2

# 2-loop leptonic QED on Gamma_e (van Ritbergen & Stuart hep-ph/9904240 Eqs. (2.9), (2.11)-(2.17)):
# Pure photonic (+3.559) + electron loop (+3.220) = +6.779 (+6.700 for mu->e incl. mu/had loops);
# for tau->e at mu=m_tau, adding the light muon loop (~+3.220) gives ~+10.00 * (alpha(m_tau)/pi)^2.
d_2loop_lep_mu_proxy = -6.700 * (ALPHA_MTAU / math.pi) ** 2
d_2loop_lep_tau_est = -10.00 * (ALPHA_MTAU / math.pi) ** 2

dVus_aas_inc = -0.5 * Vus_etmc * (d_aas_inc_Rus + d_2loop_lep_tau_est)
dVus_aas_width = -0.5 * Vus_etmc * (d_aas_width_Rus + d_2loop_lep_tau_est)

print("\n1B. Zero-double-counting O(alpha alpha_s) [2612.05224 Eqs. (23)-(24), Table I] + 2-loop QED:")
print(f"  On-shell s_W^2 = {sW2_os:.6f}, c_had = {c_had:.6f}, c_lep = {c_lep:.6f}, c_had-c_lep = {c_erler_ratio:+.6f}")
print(f"  c_mixed = {c_mixed:.6f}, c_ratio = c_mixed-c_lep = {c_ratio_tot:.6f}, c_inc = c_mixed-c_had = {c_inc:.6f}")
print(f"  Reproduces 2612.05224 Table I (Gamma_s width): O(alpha) = {d_alpha_born*100:+.4f}%, O(alpha alpha_s) = {d_aas_width_born*100:+.4f}% of Born ({d_aas_width_Rus*100:+.4f}% of R_us)")
print(f"  True ratio R_us = Gamma_s/Gamma_e O(alpha alpha_s) = {d_aas_ratio_born*100:+.4f}% of Born ({d_aas_ratio_Rus*100:+.4f}% of R_us)")
print(f"  Erler multiplicative S_EW [hep-ph/0211345 Eqs. (4),(16)] cross-term = {d_aas_erler_ratio_born*100:+.4f}% of Born ({d_aas_erler_ratio_Rus*100:+.4f}% of R_us)")
print(f"  Incremental O(alpha alpha_s) beyond ETMC 2024 = {d_aas_inc_born*100:+.4f}% of Born = {d_aas_inc_Rus*100:+.4f}% of R_us (naive m_s^2/m_tau^2 ~ {d_aas_ms_est*100:.5f}%)")
print(f"  2-loop leptonic QED on Gamma_e [hep-ph/9904240]: {d_2loop_lep_mu_proxy*100:+.4f}% (mu->e proxy, 6.700) to {d_2loop_lep_tau_est*100:+.4f}% (incl. light mu loop, ~10.0) of R_us")
print(f"  Net shift in |V_us|: +{dVus_aas_inc:.5f} (incremental) / +{dVus_aas_width:.5f} (width-only additive), i.e., < 0.04 sigma")

# 1C. UV Chiral-Spurion & IR Unitary Coupled-Channel K*(892) SIB Estimates
def R_free_quark_VA(m1: float, m2: float) -> float:
    """Tree-level V+A inclusive rate R / (N_c |V|^2) for quarks of masses (m1, m2)."""
    s_min = ((m1 + m2) / M_TAU) ** 2
    def integrand(s: float) -> float:
        y1 = (m1 / M_TAU) ** 2
        y2 = (m2 / M_TAU) ** 2
        lam = max(0.0, (s - y1 - y2) ** 2 - 4.0 * y1 * y2)
        v = math.sqrt(lam) / s
        E1 = (s + y1 - y2) / (2.0 * math.sqrt(s))
        E2 = (s + y2 - y1) / (2.0 * math.sqrt(s))
        p2 = lam / (4.0 * s)
        rho_T_s = v * (3.0 / s) * (E1 * E2 + p2 / 3.0)
        rho_L_s = v * (3.0 / s) * (E1 * E2 - p2)
        return 2.0 * (w_T(s) * rho_T_s + w_L(s) * rho_L_s)
    val, _ = integrate.quad(integrand, s_min, 1.0, epsabs=1e-13, epsrel=1e-13)
    return val

y_test = (M_S_2 / M_TAU) ** 2
F_exact = 1.0 - 8.0 * y_test + 8.0 * y_test**3 - y_test**4 - 12.0 * y_test**2 * math.log(y_test)
assert abs(R_free_quark_VA(0.0, M_S_2) - F_exact) < 1e-12
R_free_iso = R_free_quark_VA(M_L_2, M_S_2)
R_free_phys = R_free_quark_VA(M_U_2, M_S_2)
dR_SIB_D2 = R_free_phys / R_free_iso - 1.0
dR_SIB_D2_approx = -8.0 * (M_U_2**2 - M_L_2**2) / M_TAU**2
assert abs(dR_SIB_D2 - dR_SIB_D2_approx) < 5e-6

# UV D=4 quark-condensate SIB in V+A:
# GMOR with F_pi = 130.2 MeV (= sqrt(2)*f_pi): (m_u + m_d) <q bar q> = -(1/2) F_pi^2 m_pi^2
# => m_l <l bar l> = -(1/4) F_pi^2 m_pi^2.
# From Pich 1310.7922 Eq. (95): R_us^(D=4) = +48 pi^2 S_EW Q_00(a_tau) (m_u <u bar u> + m_s <s bar s>) / m_tau^4
# (cross condensates m_s <u bar u>, m_u <s bar s> cancel identically between V and A).
# Dividing by R_us_ETMC = S_EW * R_us_isoQCD cancels S_EW; at tree level Q_00(0) = 1:
F_PI_PHYS = 0.1302  # GeV
ml_qq = -0.25 * F_PI_PHYS**2 * M_PI_ISO**2
delta_mu_qq = ((M_U_2 - M_L_2) / M_L_2) * ml_qq  # POSITIVE!
dR_SIB_D4_rel = (48.0 * math.pi**2 * delta_mu_qq) / (R_us_isoQCD * M_TAU**4)
assert dR_SIB_D4_rel > 0.0

# IR: Unitary coupled-channel K*(892) -> (K^- pi^0 + Kbar^0 pi^-) SIB cancellation
def kallen_q(s: float, m1: float, m2: float) -> float:
    val = (s - (m1 + m2) ** 2) * (s - (m1 - m2) ** 2)
    return math.sqrt(val) / (2.0 * math.sqrt(s)) if val > 0.0 else 0.0

def kpi_unitary_rates(M_kst: float, mK1: float, mpi1: float, c1: float, mK2: float, mpi2: float, c2: float, c1_ref: float):
    q1_ref = kallen_q(M_KST_CH**2, M_K_CH, M_PI_0)
    q2_ref = kallen_q(M_KST_CH**2, M_K_0, M_PI_CH)
    G0 = GAMMA_KST_PHYS * (M_KST_CH**2) / ((1.0 / 3.0) * (c1_ref**2) * q1_ref**3 + (2.0 / 3.0) * q2_ref**3)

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
            # P-wave vector kernel [2303.01362 Eqs. (35),(37)]
            return (1.0 - x2) ** 2 * (1.0 + 2.0 * x2) * (weight_cg * c_ch**2 * q**3 / (s**1.5)) * (M_kst**4 / bw_denom2(s))
        val, _ = integrate.quad(integrand, s_thr, M_TAU**2, points=[M_kst**2], limit=200, epsabs=1e-12, epsrel=1e-11)
        return val

    return rate_ch(1.0 / 3.0, c1, mK1, mpi1), rate_ch(2.0 / 3.0, c2, mK2, mpi2)

# Evaluate across verified pi^0-eta mixing inputs:
# (a) FLAG 2024 LO mixing sqrt(3)*eps_SU2 = 3/(4*R) = 2.089% [2411.04268 Sec. 4.1.4]
# (b) Antonelli et al. 2013 [1304.8134 Sec. 4.7, Table 6]: delta_SU2^{K pi} = 2.9%
c1_flag = 1.0 + 3.0 / (4.0 * R_FLAG24)  # 1.02089
c1_ant = 1.0 + 0.029                    # 1.02900

kpi_results = {}
for lbl, c1_val in [("FLAG24-LO(2.09%)", c1_flag), ("Antonelli13(2.90%)", c1_ant)]:
    r1_i, r2_i = kpi_unitary_rates(M_KST_ISO, M_K_ISO, M_PI_ISO, 1.0, M_K_ISO, M_PI_ISO, 1.0, c1_val)
    r1_f, r2_f = kpi_unitary_rates(M_KST_ISO, M_K_CH, M_PI_0, c1_val, M_K_0, M_PI_CH, 1.0, c1_val)
    r1_p, r2_p = kpi_unitary_rates(M_KST_CH,  M_K_CH, M_PI_0, c1_val, M_K_0, M_PI_CH, 1.0, c1_val)
    kpi_results[lbl] = (
        r1_f / r1_i - 1.0, r2_f / r2_i - 1.0, (r1_f + r2_f) / (r1_i + r2_i) - 1.0,
        r1_p / r1_i - 1.0, r2_p / r2_i - 1.0, (r1_p + r2_p) / (r1_i + r2_i) - 1.0,
        r2_p / r1_p,
    )

print("\n1C. UV Chiral-Spurion & IR Unitary Coupled-Channel K*(892) SIB Estimates:")
print(f"  UV D=2 (chiral spurion u_R -> -u_R, zero m_u*m_s): dR_us/R_us = {dR_SIB_D2*100:+.5f}%")
print(f"  UV D=4 (Pich 1310.7922 Eq. (95); Delta(m_u<uu>)):  dR_us/R_us = {dR_SIB_D4_rel*100:+.4f}% (POSITIVE)")
for lbl, (df1, df2, dfs, dp1, dp2, dps, rat) in kpi_results.items():
    print(f"  IR K*(892) [{lbl}]:")
    print(f"    Fixed M_K*_iso ({M_KST_ISO*1e3:.2f} MeV): K^-pi^0={df1*100:+.2f}%, Kbar^0pi^-={df2*100:+.2f}% => SUM={dfs*100:+.3f}%")
    print(f"    Phys  M_K*^-   ({M_KST_CH*1e3:.2f} MeV): K^-pi^0={dp1*100:+.2f}%, Kbar^0pi^-={dp2*100:+.2f}% => SUM={dps*100:+.3f}%, ratio={rat:.3f}")

# 1D. Bottom-up 1- & 2-meson IB+QED budget (67.59% of R_us; >=3-hadron & non-factorizable NOT computed)
w_K = 0.6959 / BS_EXP               # 23.93%
w_Kpi = (0.4321 + 0.8375) / BS_EXP  # 43.66%
w_ge3h = 1.0 - w_K - w_Kpi          # 32.41%
# K^- nu: ETM RM123 delta_SU(2) = -0.73(6)% for (f_K+-/f_pi+-)^2 [FLAG 2024 Sec. 5.3.2],
# phase space relative to ETMC m_K_iso = 494.6 MeV, and HFLAV 2024 QED relative to Erler S_EW = 1.0201
d_K_ps = ((1.0 - M_K_CH**2 / M_TAU**2) / (1.0 - M_K_ISO**2 / M_TAU**2)) ** 2 - 1.0
d_K_qed_rel_erler = (1.01910 * (1.0 - 0.0015) / 0.9957) / 1.0201 - 1.0
d_K_tot = -0.0073 + d_K_ps + d_K_qed_rel_erler  # +/- 0.58%
# K pi nu: Escribano, Miranda & Roig [2303.01362 Eq. (38) & Table IV]:
# delta_EM(K^-pi^0) = -0.009%, delta_EM(Kbar^0pi^-) = -0.166% => 2*delta_EM = -0.018%, -0.332%
d_Kpi_qed_2303 = (0.4321 / 1.2696) * (-0.00018) + (0.8375 / 1.2696) * (-0.00332)  # -0.225%
d_sum_phys_lo = kpi_results["Antonelli13(2.90%)"][5]  # -0.224%
d_sum_phys_hi = kpi_results["FLAG24-LO(2.09%)"][5]    # -0.179%
d_Kpi_tot_cons = d_sum_phys_lo + d_Kpi_qed_2303       # conservative lower end
d_Kpi_tot_erler = d_sum_phys_hi + ((1.0232 * (1.0 + d_Kpi_qed_2303)) / 1.0201 - 1.0)  # Erler-normalized upper end
dR_12_cons = w_K * d_K_tot + w_Kpi * d_Kpi_tot_cons
dR_12_erler = w_K * d_K_tot + w_Kpi * d_Kpi_tot_erler
dR_req_FLAG = (Vus_etmc / 0.22483) ** 2 - 1.0
dR_ge3h_needed_cons = (dR_req_FLAG - dR_12_cons) / w_ge3h
dR_ge3h_needed_erler = (dR_req_FLAG - dR_12_erler) / w_ge3h

print("\n1D. Bottom-up 1- & 2-meson IB+QED budget (67.59% of R_us; >=3h & non-factorizable NOT computed):")
print(f"  K^- nu ({w_K*100:.2f}%): SIB=-0.73(6)%, PS={d_K_ps*100:+.3f}%, QED(rel Erler)={d_K_qed_rel_erler*100:+.2f}(57)% => tot = {d_K_tot*100:+.2f}(58)% -> {w_K*d_K_tot*100:+.3f}% of R_us")
print(f"  K pi   ({w_Kpi*100:.2f}%): SIB={d_sum_phys_lo*100:+.2f}% to {d_sum_phys_hi*100:+.2f}%, QED(2303.01362 Eq.(38))={d_Kpi_qed_2303*100:+.3f}% => tot = {d_Kpi_tot_cons*100:+.2f}% to {d_Kpi_tot_erler*100:+.2f}%")
print(f"  Combined 1+2-meson contribution to R_us: {dR_12_cons*100:+.3f}% to {dR_12_erler*100:+.3f}%")
print(f"  If X_s^>=3h ({w_ge3h*100:.2f}%) alone absorbed {dR_req_FLAG*100:+.2f}%, it would require an average shift of {dR_ge3h_needed_cons*100:+.1f}% to {dR_ge3h_needed_erler*100:+.1f}%.")


# ==============================================================================
# 2. PILLAR 2: DIRECT-LATTICE MULTI-OPERATOR SMEFT & PURE-LEFT JOINT GLOBAL FITS
# ==============================================================================
section("2. PILLAR 2: MULTI-OPERATOR SMEFT & PURE-LEFT JOINT LIKELIHOOD FITS (WITH INCLUSIVE-TAU UNCERTAINTY)")

LAMBDA_NP = 1000.0  # 1 TeV
V2_L2 = (V_EW / LAMBDA_NP) ** 2
V_US_REF, DV_US_REF = 0.22483, 0.00061
V_US_UNI, DV_US_UNI = 0.22415, 0.00035
V_UD_REF = VUD_HFLAV
V_UB_REF = VUB_HFLAV
V_CD_REF = -0.2247
V_CS_REF = 0.9735
V_CB_REF = 0.0410

B0_s = M_K_CH**2 / (M_U_2 + M_S_2)
# Charm mass at mu = 2 GeV from FLAG 2024 Nf=2+1+1 m_c/m_s = 11.766(30) [2411.04268 Sec. 4.2.3]:
M_C_2 = 11.766 * M_S_2              # 1.0994 GeV
M_DS = 1.96835                      # GeV (D_s^+- mass)
# Cirigliano et al. [2112.02087 Eqs. (5.62)-(5.63), (5.65)-(5.66)]
c_S, c_P, c_T = 0.08, -0.38, 0.40
c_R_inc = -0.03                     # 1 + c_s^R = 1 - 1.03(5) = -0.03(5)
c_P_tauK = -B0_s / M_TAU            # -1.4350
c_P_Ds = -M_DS**2 / ((M_C_2 + M_S_2) * M_TAU)  # -1.8279 (identical sign to tau->Knu)

# Verify by explicit 4x4 Dirac-spinor algebra that eps_{S_R} enters both tau^- -> K^- nu and D_s^+ -> tau^+ nu
# with the SAME sign (+m_P^2 / (m_tau (m_q1 + m_q2)), i.e., -m_P^2/(m_tau(m_q1+m_q2)) * eps_P):
def _verify_dirac_pseudoscalar_sign():
    I2, Z2 = np.eye(2, dtype=complex), np.zeros((2, 2), dtype=complex)
    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    g0 = np.block([[Z2, I2], [I2, Z2]])
    g1 = np.block([[Z2, s1], [-s1, Z2]])
    g2 = np.block([[Z2, s2], [-s2, Z2]])
    g3 = np.block([[Z2, s3], [-s3, Z2]])
    gam = [g0, g1, g2, g3]
    eta = [1.0, -1.0, -1.0, -1.0]
    g5 = 1j * g0 @ g1 @ g2 @ g3
    PL, PR = 0.5 * (np.eye(4) - g5), 0.5 * (np.eye(4) + g5)
    slash = lambda p: p[0] * g0 - p[1] * g1 - p[2] * g2 - p[3] * g3
    # Case A: tau^- -> K^- nu_tau
    E_nu_A = (M_TAU**2 - M_K_CH**2) / (2.0 * M_TAU)
    p_tau_A = np.array([M_TAU, 0.0, 0.0, 0.0])
    p_nu_A = np.array([E_nu_A, 0.0, 0.0, E_nu_A])
    P_K = p_tau_A - p_nu_A
    u_tau = np.linalg.svd(slash(p_tau_A) - M_TAU * np.eye(4))[2][-1]
    vn_A = np.linalg.svd(slash(p_nu_A))[2]
    u_nu_A = PL @ vn_A[-1] if np.linalg.norm(PL @ vn_A[-1]) > 1e-6 else PL @ vn_A[-2]
    bar_unu_A = u_nu_A.conj() @ g0
    A_SM_A = sum(eta[mu] * (bar_unu_A @ gam[mu] @ PL @ u_tau) * (-0.5 * P_K[mu]) for mu in range(4))
    A_SR_A = (bar_unu_A @ PR @ u_tau) * (-0.5 * M_K_CH**2 / (M_U_2 + M_S_2))
    assert abs((A_SR_A / A_SM_A).real - (-c_P_tauK)) < 1e-12
    # Case B: D_s^+ -> tau^+ nu_tau
    E_nu_B = (M_DS**2 - M_TAU**2) / (2.0 * M_DS)
    E_tau_B = (M_DS**2 + M_TAU**2) / (2.0 * M_DS)
    p_nu_B = np.array([E_nu_B, 0.0, 0.0, E_nu_B])
    p_tau_B = np.array([E_tau_B, 0.0, 0.0, -E_nu_B])
    P_D = p_tau_B + p_nu_B
    vt_B = np.linalg.svd(slash(p_tau_B) + M_TAU * np.eye(4))[2]
    vn_B = np.linalg.svd(slash(p_nu_B))[2]
    u_nu_B = PL @ vn_B[-1] if np.linalg.norm(PL @ vn_B[-1]) > 1e-6 else PL @ vn_B[-2]
    bar_unu_B = u_nu_B.conj() @ g0
    ratios_B = []
    for idx in (-1, -2):
        v_tau = vt_B[idx]
        A_SM_B = sum(eta[mu] * (bar_unu_B @ gam[mu] @ PL @ v_tau) * (-0.5 * P_D[mu]) for mu in range(4))
        A_SR_B = (bar_unu_B @ PR @ v_tau) * (+0.5 * M_DS**2 / (M_C_2 + M_S_2))
        if abs(A_SM_B) > 1e-10:
            ratios_B.append((A_SR_B / A_SM_B).real)
    assert len(ratios_B) == 1 and abs(ratios_B[0] - (-c_P_Ds)) < 1e-12

_verify_dirac_pseudoscalar_sign()

# 2A. 3-loop QCD + 1-loop EW/QED RGE ODE integration [1706.00410 Eqs. (2.2)-(2.3), (2.5)-(2.11)]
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

# Cross-check against published matrices in 1706.00410 Eqs. (3.12) & (3.18)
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

r_eP_hatT = M_rge[1, 2] / M_rge[2, 2]
assert abs(r_eP_hatT - (-0.1094)) < 0.003

print("2A. 3-loop QCD + 1-loop EW/QED RGE (1 TeV -> m_Z -> 2 GeV, verified vs 1706.00410 Eqs. (3.12),(3.18)):")
print(f"  alpha_s(1 TeV)={as_1TeV:.4f}, alpha_s(2 GeV)={as_2GeV:.4f}, max rel diff vs published matrices = {rel_diff_rge*100:.2f}%")
print(f"  EW+QED RGE mixing from pure [C_lequ^(3)]_3321(1 TeV): eps_P(2 GeV)/hat_eps_T(2 GeV) = {r_eP_hatT:+.4f}")

# 2B. Single-operator HighPT 95% CL bounds [2207.10714 Figs. 4.1, 4.5, G.1]
w_inc_SPT = np.array([c_S, c_P, c_T])
w_tauK_SPT = np.array([0.0, c_P_tauK, 0.0])
M4_rge = np.column_stack([M_rge[:, 0], M_rge[:, 0] * (V_US_REF / V_UD_REF), M_rge[:, 1], M_rge[:, 2]])
M4_tree = np.column_stack([M_tree[:, 0], M_tree[:, 0] * (V_US_REF / V_UD_REF), M_tree[:, 1], M_tree[:, 2]])
b4_95 = np.array([0.054, 0.15, 0.051, 0.030])  # HighPT 2207.10714 Fig. G.1

print("\n2B. Single-operator max negative d|V_us|/|V_us| from HighPT 95% CL [2207.10714 Fig. G.1] (Lambda = 1 TeV):")
for label, M4_use in [("Tree-level (no RGE)", M4_tree), ("3-loop QCD + 1-loop EW/QED RGE", M4_rge)]:
    g_i = w_inc_SPT @ M4_use
    g_k = w_tauK_SPT @ M4_use
    print(f"  [{label}]")
    for nm, bnd, gi, gk in zip(["[C_ledq]_3321", "[C_ledq]_3322", "[C_lequ1]_3321", "[C_lequ3]_3321"], b4_95, g_i, g_k):
        c_opt = -math.copysign(bnd, gi)
        print(f"    {nm:16s} (|C|<={bnd:.3f}): dV/V = {gi*c_opt*100:+.3f}% (dR/R = {2*gi*c_opt*100:+.3f}%), tau->Knu = {gk*c_opt*100:+.3f}%")

# NA62 2026 (arXiv:2607.16413): B(K+ -> pi+ nu nubar) = (9.6 +1.9 -1.8) x 10^-11 vs SM 8.4 x 10^-11
A_SM_Kpinunu_TeV2 = (
    (4.0 * G_F / math.sqrt(2.0))
    * (ALPHA_MZ / (2.0 * math.pi * SIN2_TW_MSBAR))
    * abs((-3.2e-4 + 1.4e-4j) * 1.462 + (-0.219) * 9.5e-4)
    * 1.0e6
)
c12_na62_destr = 2.66 * A_SM_Kpinunu_TeV2
print(f"\n  Vector [C_lq^(3)] bounds (down-aligned, Lambda = 1 TeV):")
for nm, val, ckm in [
    ("[C_lq3]_3312 (HighPT 1D max +0.041, Fig. 4.1/G.1)", 0.041, V_UD_REF / V_US_REF),
    ("[C_lq3]_3312 (HighPT 2D C1=C3 max +0.030)",        0.030, V_UD_REF / V_US_REF),
    ("[C_lq3]_3312 (NA62 2026 worst destructive phase)",  c12_na62_destr, V_UD_REF / V_US_REF),
    ("[C_lq3]_3322 (HighPT 1D max +0.040, Fig. 4.1/G.1)", 0.040, 1.0),
    ("[C_lq3]_3322 (HighPT 2D max +0.055)",               0.055, 1.0),
    ("[C_lq3]_3332 (HighPT 1D max +0.15, Fig. 4.1/G.1)",  0.15,  V_UB_REF / V_US_REF),
]:
    eL = -V2_L2 * ckm * val
    print(f"    {nm:52s}: dV/V = {eL*100:+.4f}% (dR/R = {2*eL*100:+.4f}%)")

# 2C. Chirality-flipping sector optimization (HighPT 95% CL ellipsoid)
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
print("\n2C. Chirality-flipping 4-operator optimization (3-loop QCD + 1-loop EW/QED RGE):")
print(f"  HighPT 95% CL ellipsoid (unconstrained):              min dV/V = {dV_cf_ellip*100:+.3f}% (dR/R = {2*dV_cf_ellip*100:+.3f}%)")
print(f"  HighPT 95% CL ellipsoid + eps_P(2GeV)=0 flat dir.:    min dV/V = {res_cf_eP0.fun*100:+.3f}% (dR/R = {2*res_cf_eP0.fun*100:+.3f}%)")
print(f"  HighPT 95% CL ellipsoid + tau->Knu + c_s^T=0.53(+1s): min dV/V = {res_cf_hiT.fun*100:+.3f}% (dR/R = {2*res_cf_hiT.fun*100:+.3f}%)")

# 2D. Full 10-parameter SMEFT JOINT global likelihood fit (INCLUDING inclusive-tau uncertainty!)
# Compute auxiliary observable central values and uncertainties directly from primary inputs:
d_Rud_obs = math.sqrt(R_ud_by_Vud2 / R_UD_ETMC) - 1.0
sig_Rud = 0.5 * math.sqrt(R_ud_by_Vud2 / R_UD_ETMC) * math.hypot(dR_ud_by_Vud2 / R_ud_by_Vud2, DR_UD_ETMC / R_UD_ETMC)
d_Ds_obs = math.sqrt(10.01 / 9.75) - 1.0
sig_Ds = 0.5 * math.sqrt(10.01 / 9.75) * math.hypot(0.29 / 10.01, 0.01 / 9.75)
d_Dp_obs = math.sqrt(3.18 / 2.67) - 1.0
sig_Dp = 0.5 * math.sqrt(3.18 / 2.67) * math.hypot(0.73 / 3.18, 0.01 / 2.67)
d_K23_obs = 0.2250 / 0.2233 - 1.0
sig_K23 = (0.2250 / 0.2233) * math.hypot(0.0005 / 0.2250, 0.0005 / 0.2233)
# Escribano, Miranda & Roig [2303.01362 Eqs. (45)-(46)]:
sig_eS_Kpi = math.hypot(0.009, 0.002)
sig_eT_Kpi = math.hypot(0.007, 0.004)
rho_ST_Kpi = -0.057
cov_ST_Kpi = np.array([
    [sig_eS_Kpi**2, rho_ST_Kpi * sig_eS_Kpi * sig_eT_Kpi],
    [rho_ST_Kpi * sig_eS_Kpi * sig_eT_Kpi, sig_eT_Kpi**2],
])
inv_cov_ST_Kpi = np.linalg.inv(cov_ST_Kpi)

# Inclusive-tau fractional shift and full uncertainty against FLAG 2024 and Unified Kl2+Kl3:
dV_obs_FLAG = Vus_etmc / V_US_REF - 1.0
sig_dV_FLAG = math.hypot(dVus_etmc, DV_US_REF) / V_US_REF  # 0.9060%
dV_obs_UNI = Vus_etmc / V_US_UNI - 1.0
sig_dV_UNI = math.hypot(dVus_etmc, DV_US_UNI) / V_US_UNI   # 0.8810%

U_ledq_2GeV = float(U_mZ_2_ch[0, 0] * U_1TeV_mZ[0, 0])

def sme_obs(x: np.ndarray):
    c12, c22, c32, cld21, cld22, clq1, clq3, eR, dll, dW = x
    eL_s = -V2_L2 * ((V_UD_REF / V_US_REF) * c12 + c22 + (V_UB_REF / V_US_REF) * c32)
    eL_ud = -V2_L2 * ((V_US_REF / V_UD_REF) * c12)  # Hermiticity [C_lq^(3)]_3321 = [C_lq^(3)]_3312^*
    eL_cs = -V2_L2 * ((V_CD_REF / V_CS_REF) * c12 + c22 + (V_CB_REF / V_CS_REF) * c32)
    eL_cd = -V2_L2 * ((V_CS_REF / V_CD_REF) * c12)
    eS, eP, hatT = M4_rge @ np.array([cld21, cld22, clq1, clq3])
    # Down-aligned Q_ledq^{332t} also couples bar{s}_R to c_L in q_{1,2} -> D_s^+ -> tau^+ nu_tau:
    eSR_cs = -(V2_L2 / 2.0) * U_ledq_2GeV * ((V_CD_REF / V_CS_REF) * cld21 + cld22)
    eP_cs = -eSR_cs
    dV_inc = eL_s + c_R_inc * eR + c_S * eS + c_P * eP + c_T * hatT + dll
    d_gK = eL_s + dW + c_P_tauK * eP          # (g_tau/g_mu)_K - 1 (eR cancels in dim-6 SMEFT)
    d_gtau = dW - dll                          # (g_tau/g_mu)_tau - 1
    d_Rud = eL_ud + dll                        # sqrt(R_ud)/|V_ud| - 1 (assuming e-mu LFU [C_Hl^(3)]_11=[C_Hl^(3)]_22)
    d_Ds = eL_cs + dW + c_P_Ds * eP_cs         # sqrt(R_{tau/mu}^{Ds}) - 1 (incl. chiral-enhanced C_ledq)
    d_Dp = eL_cd + dW                          # sqrt(R_{tau/mu}^{D+}) - 1
    d_K23 = -2.0 * eR                          # |V_us|_{Kl2}/|V_us|_{Kl3} - 1
    return dV_inc, d_gK, d_gtau, d_Rud, d_Ds, d_Dp, d_K23, eS, eP, hatT

def run_smeft_joint(allow_c1_eq_c3: bool, use_box: bool, include_Kpi: bool, name: str):
    def chi2_aux(x: np.ndarray) -> float:
        c12, c22, c32, cld21, cld22, clq1, clq3, eR, dll, dW = x
        _, d_gK, d_gtau, d_Rud, d_Ds, d_Dp, d_K23, eS, eP, hatT = sme_obs(x)
        c2 = ((d_gtau - 0.00160) / 0.00141) ** 2       # HFLAV 2024 (g_tau/g_mu)_tau = 1.00160(141)
        c2 += ((d_gK - (-0.0144)) / 0.0075) ** 2       # HFLAV 2024 (g_tau/g_mu)_K = 0.9856(75)
        c2 += ((d_Rud - d_Rud_obs) / sig_Rud) ** 2     # ETMC 2023 vs HFLAV 2024 R_ud/|V_ud|^2
        c2 += ((d_Ds - d_Ds_obs) / sig_Ds) ** 2        # HFLAV 2024 R_{tau/mu}^{Ds} = 10.01(29) vs 9.75(1)
        c2 += ((d_Dp - d_Dp_obs) / sig_Dp) ** 2        # HFLAV 2024 R_{tau/mu}^{D+} = 3.18(73) vs 2.67(1)
        c2 += ((d_K23 - d_K23_obs) / sig_K23) ** 2     # HFLAV 2024 |V_us|_{Kl2}/|V_us|_{Kl3}
        c2 += (dW / 0.015) ** 2                        # Conservative W->tau/mu LFU
        if include_Kpi:
            v = np.array([eS - 0.008, 0.25 * hatT - 0.005])
            c2 += float(v @ inv_cov_ST_Kpi @ v)
        if not use_box:
            # HighPT chirality-flipping quartic chi2 approximation (orthogonal in symmetric bins [2207.10714 Eq. (2.20)])
            r_cf = (cld21 / 0.054) ** 2 + (cld22 / 0.15) ** 2 + (clq1 / 0.051) ** 2 + (clq3 / 0.030) ** 2
            c2 += 3.841459 * r_cf**2
        c2 += (c22 / (0.055 / 1.96)) ** 2 if c22 >= 0.0 else (c22 / (0.15 / 1.96)) ** 2
        c2 += (c32 / (0.15 / 1.96)) ** 2
        if allow_c1_eq_c3:
            c2 += (c12 / (0.030 / 1.96)) ** 2 if c12 >= 0.0 else (c12 / (0.015 / 1.96)) ** 2
        else:
            c2 += (c12 / (c12_na62_destr / 1.96)) ** 2
        return float(c2)

    scales = np.array([0.03 if allow_c1_eq_c3 else c12_na62_destr, 0.055, 0.15, 0.054, 0.15, 0.051, 0.030, 0.005, 0.005, 0.01])
    bounds_u = None
    if use_box:
        raw_bounds = [
            (-0.015, 0.030 if allow_c1_eq_c3 else c12_na62_destr), (-0.15, 0.055), (-0.13, 0.15),
            (-0.054, 0.054), (-0.15, 0.15), (-0.051, 0.051), (-0.030, 0.030),
            (-0.02, 0.02), (-0.02, 0.02), (-0.05, 0.05),
        ]
        bounds_u = [(lo / s, hi / s) for (lo, hi), s in zip(raw_bounds, scales)]

    c2_SM_aux = chi2_aux(np.zeros(10))
    rng_opt = np.random.default_rng(202701)
    # Multi-start minimization to guarantee global convergence across piecewise-quadratic boundaries:
    best_aux_res = None
    for k in range(12):
        u0 = np.zeros(10) if k == 0 else rng_opt.uniform(-0.6, 0.6, 10)
        r_try = optimize.minimize(
            lambda u: chi2_aux(u * scales), u0, bounds=bounds_u,
            method="L-BFGS-B" if use_box else "BFGS",
        )
        if best_aux_res is None or r_try.fun < best_aux_res.fun:
            best_aux_res = r_try
    res_aux = best_aux_res
    c2_aux_min = float(res_aux.fun)

    # 95% CL profile lower bound on dV/V from auxiliary data alone (Delta chi2_aux <= 3.8415)
    best_95 = None
    for k in range(8):
        u0 = res_aux.x if k == 0 else res_aux.x + rng_opt.normal(0.0, 0.3, 10)
        r_try = optimize.minimize(
            lambda u: sme_obs(u * scales)[0],
            x0=u0,
            bounds=bounds_u,
            constraints=[{"type": "ineq", "fun": lambda u: 3.841459 - (chi2_aux(u * scales) - c2_aux_min)}],
            method="SLSQP",
            options={"ftol": 1e-12, "maxiter": 1000},
        )
        if r_try.success and (chi2_aux(r_try.x * scales) - c2_aux_min) <= 3.8416:
            if best_95 is None or r_try.fun < best_95.fun:
                best_95 = r_try
    res_95 = best_95
    assert res_95 is not None and res_95.success

    # Joint global likelihood fit WITH inclusive-tau Gaussian term (FLAG 2024 and Unified K)
    out = {"b95": float(res_95.fun), "c2_SM_aux": c2_SM_aux, "c2_aux_min": c2_aux_min}
    print(f"\n  [{name}]")
    print(f"    Auxiliary-only fit: SM chi2_aux = {c2_SM_aux:.2f} -> SMEFT chi2_aux_min = {c2_aux_min:.2f}, "
          f"95% CL aux cap dV/V >= {res_95.fun*100:+.3f}% (dR/R >= {2*res_95.fun*100:+.3f}%)")
    for bname, dV_obs, sig_dV in [("FLAG24", dV_obs_FLAG, sig_dV_FLAG), ("UnifiedK", dV_obs_UNI, sig_dV_UNI)]:
        def chi2_tot(x: np.ndarray) -> float:
            return chi2_aux(x) + ((sme_obs(x)[0] - dV_obs) / sig_dV) ** 2
        c2_SM_tot = chi2_tot(np.zeros(10))
        best_tot_res = None
        for k in range(12):
            u0 = res_aux.x if k == 0 else rng_opt.uniform(-0.6, 0.6, 10)
            r_try = optimize.minimize(
                lambda u: chi2_tot(u * scales), u0, bounds=bounds_u,
                method="L-BFGS-B" if use_box else "BFGS",
            )
            if best_tot_res is None or r_try.fun < best_tot_res.fun:
                best_tot_res = r_try
        res_tot = best_tot_res
        assert res_tot.success
        x_best = res_tot.x * scales
        dV_best = sme_obs(x_best)[0]
        c2_tot_min = float(res_tot.fun)
        c2_aux_at_best = chi2_aux(x_best)
        c2_inc_at_best = ((dV_best - dV_obs) / sig_dV) ** 2
        dc2_SM = c2_SM_tot - c2_tot_min
        dc2_tens = max(0.0, c2_tot_min - c2_aux_min)
        sig_tens = math.sqrt(dc2_tens)
        pull_inc = (dV_obs - dV_best) / sig_dV
        out[bname] = {
            "c2_SM_tot": c2_SM_tot, "c2_tot_min": c2_tot_min, "dc2_SM": dc2_SM,
            "c2_aux_at_best": c2_aux_at_best, "c2_inc_at_best": c2_inc_at_best,
            "dV_best": dV_best, "pull_inc": pull_inc, "dc2_tens": dc2_tens, "sig_tens": sig_tens,
        }
        print(f"    Joint fit ({bname:8s}, {dV_obs*100:+.2f}+/-{sig_dV*100:.2f}%): "
              f"SM chi2={c2_SM_tot:5.2f} -> SMEFT chi2={c2_tot_min:4.2f} ({c2_aux_at_best:.2f}_aux + {c2_inc_at_best:.2f}_inc, Dchi2={dc2_SM:+.2f}), "
              f"dV_best={dV_best*100:+.3f}%, pull_inc={pull_inc:+.2f}s, resid tension={sig_tens:.2f}s (Dchi2_tens={dc2_tens:.2f})")
    return out

print(f"\n2D. Full 10-parameter SMEFT JOINT global likelihood fits (Lambda = 1 TeV, 3-loop QCD + 1-loop EW/QED RGE):")
print(f"    Key SM auxiliary chi2 terms: |V_us|_(Kl2/Kl3) = {(d_K23_obs/sig_K23)**2:.2f}, (g_tau/g_mu)_K = {(-0.0144/0.0075)**2:.2f}")
print(f"    Inclusive-tau Gaussian constraints: FLAG 2024 dV/V = {dV_obs_FLAG*100:+.3f} +/- {sig_dV_FLAG*100:.3f}% "
      f"(chi2_SM = {(dV_obs_FLAG/sig_dV_FLAG)**2:.2f}); Unified K dV/V = {dV_obs_UNI*100:+.3f} +/- {sig_dV_UNI*100:.3f}% "
      f"(chi2_SM = {(dV_obs_UNI/sig_dV_UNI)**2:.2f})")

res_gen = run_smeft_joint(False, False, False, "Generic SMEFT (NA62 2026 active, no tau->Kpi)")
res_ft  = run_smeft_joint(True,  False, False, "Fine-tuned C_lq^(1)=C_lq^(3) (tree K+->pi+nunu canceled, no tau->Kpi)")
res_kpi = run_smeft_joint(True,  False, True,  "Fine-tuned C_lq^(1)=C_lq^(3) + Escribano 2023 tau->Kpi(S,T)")
res_box = run_smeft_joint(True,  True,  False, "Fine-tuned C_lq^(1)=C_lq^(3) + ultra-conservative LHC box")

# Sanity assertions matching corrected joint-fit physics:
# All 4 scenarios substantially improve global chi2 over SM (3.4-7.1 vs 20.7-21.9) and leave 1.5-2.3 sigma tension!
for r, b95_exp in zip([res_gen, res_ft, res_kpi, res_box], [-0.01185, -0.01421, -0.01338, -0.01836]):
    assert abs(r["b95"] - b95_exp) < 2e-4
    f = r["FLAG24"]
    assert 3.0 < f["c2_tot_min"] < 7.5
    assert 20.0 < f["c2_SM_tot"] < 22.5
    assert 1.4 < f["sig_tens"] < 2.4
    u = r["UnifiedK"]
    assert 2.5 < u["c2_tot_min"] < 6.5
    assert 19.0 < u["c2_SM_tot"] < 21.0
    assert 1.4 < u["sig_tens"] < 2.2

# 2E. Pure-LEFT single-operator JOINT 1-parameter fits (properly including sig_dV_FLAG = 0.906%)
print("\n2E. Pure-LEFT single-operator JOINT 1-parameter fits (including sig_dV = 0.906%, no LHC/SU(2)_L):")
left_cases = [
    ("eps_L^(s tau) vs tau->Knu",     1.0,      -0.0144, 0.0075,     1.0),
    ("eps_R^(s tau) vs tau->Knu",    -1.0,      -0.0144, 0.0075,     c_R_inc),
    ("eps_P^(s tau) vs tau->Knu",     c_P_tauK, -0.0144, 0.0075,     c_P),
    ("eps_S^(s tau) vs tau->Kpi",     1.0,       0.008,  sig_eS_Kpi, c_S),
    ("hat_eps_T^(s tau) vs tau->Kpi", 0.25,      0.005,  sig_eT_Kpi, c_T),
]
for nm, a1, y1, s1, a2 in left_cases:
    c2_SM = (y1 / s1) ** 2 + (dV_obs_FLAG / sig_dV_FLAG) ** 2
    eps_best = (a1 * y1 / s1**2 + a2 * dV_obs_FLAG / sig_dV_FLAG**2) / (a1**2 / s1**2 + a2**2 / sig_dV_FLAG**2)
    c2_min = ((a1 * eps_best - y1) / s1) ** 2 + ((a2 * eps_best - dV_obs_FLAG) / sig_dV_FLAG) ** 2
    dV_b = a2 * eps_best
    print(f"  {nm:30s}: SM chi2={c2_SM:5.2f} -> min chi2={c2_min:4.2f} ({math.sqrt(c2_min):.2f} sigma compat.), "
          f"eps_best={eps_best:+.4f}, dV_best={dV_b*100:+.3f}%")


# ==============================================================================
# 3. PILLAR 3: EXPERIMENTAL AUDIT, ROUGE'S ISOSPIN IDENTITIES & SENSITIVITY CHECKS
# ==============================================================================
section("3. PILLAR 3: EXPERIMENTAL AUDIT, ROUGE ISOSPIN IDENTITIES & HFLAV CONSISTENCY")

# 3A. Channel-by-channel comparison vs ETMC 2024 + FLAG 2024 and exclusive SM benchmarks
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
dB_K_SM_FLAG = B_K_SM_FLAG * math.sqrt((2.0 * df_K_FLAG / f_K_FLAG) ** 2 + (2.0 * DV_US_REF / V_US_REF) ** 2 + DTAU_TAU_REL**2 + 0.0057**2)

# Bin 2 SM predictions: Antonelli 2013 [1304.8134 Eqs. (29),(31)-(32)] updated with Escribano 2023 [2303.01362 Eq. (38)]
B_K0pi_SM_Kl3 = 0.8566 * ((1.0 - 0.00166) / (1.0 - 0.0015)) ** 2
B_Kpi0_SM_Kl3 = 0.4707 * ((1.0 - 0.00009) / (1.0 - 0.0020)) ** 2
B_Kpi_SM_Kl3 = B_K0pi_SM_Kl3 + B_Kpi0_SM_Kl3
dB_Kpi_SM_Kl3 = math.sqrt(0.0299**2 + 0.0181**2 + 2.0 * 0.95 * 0.0299 * 0.0181)
scale_FLAG = (V_US_REF / 0.2233) ** 2
B_Kpi_SM_FLAG = B_Kpi_SM_Kl3 * scale_FLAG
dB_Kpi_SM_FLAG = dB_Kpi_SM_Kl3 * scale_FLAG

Bs_pred_FLAG = BE_UNI * R_US_ETMC * V_US_REF**2
dBs_pred_FLAG = Bs_pred_FLAG * math.sqrt((DBE_UNI / BE_UNI) ** 2 + (DR_US_ETMC / R_US_ETMC) ** 2 + (2.0 * DV_US_REF / V_US_REF) ** 2)
def_tot = BS_EXP - Bs_pred_FLAG
ddef_tot = math.hypot(DBS_EXP, dBs_pred_FLAG)

def_B1 = B_K_exp - B_K_SM_FLAG
def_B2_FLAG = B_Kpi_exp - B_Kpi_SM_FLAG
def_B3_FLAG = def_tot - def_B1 - def_B2_FLAG
def_B2_Kl3 = B_Kpi_exp - B_Kpi_SM_Kl3
def_B3_Kl3 = def_tot - def_B1 - def_B2_Kl3

B_cont_exp = BS_EXP - B_K_exp
B_cont_pred = Bs_pred_FLAG - B_K_SM_FLAG
def_cont = B_cont_exp - B_cont_pred

print("3A. Channel-by-channel numerical breakdown (HFLAV 2024 vs ETMC 2024 + FLAG 2024 & SM benchmarks):")
print(f"  Total B_s: exp = {BS_EXP:.4f}({DBS_EXP*1e4:.0f})%, pred = {Bs_pred_FLAG:.4f}({dBs_pred_FLAG*1e4:.0f})% => diff = {def_tot:+.4f}({ddef_tot*1e4:.0f})% ({def_tot/ddef_tot:+.2f} sigma)")
print(f"  Bin 1 (K^- nu)       : exp={B_K_exp:.4f}%, SM(FLAG)={B_K_SM_FLAG:.4f}({dB_K_SM_FLAG*1e4:.0f})% [SM(Kl2)={B_K_SM_Kl2:.4f}({dB_K_SM_Kl2*1e4:.0f})%] -> {def_B1:+.4f}% ({def_B1/def_tot*100:.1f}% of diff)")
print(f"  Bin 2 (K pi, FLAG)   : exp={B_Kpi_exp:.4f}%, SM(FLAG)={B_Kpi_SM_FLAG:.4f}({dB_Kpi_SM_FLAG*1e4:.0f})% [SM(Kl3)={B_Kpi_SM_Kl3:.4f}({dB_Kpi_SM_Kl3*1e4:.0f})%] -> {def_B2_FLAG:+.4f}% ({def_B2_FLAG/def_tot*100:.1f}%; Kl3: {def_B2_Kl3:+.4f}%, {def_B2_Kl3/def_tot*100:.1f}%)")
print(f"    K^- pi^0 (vs Kl3)  : exp={B_Kpi0_exp:.4f}(148)% vs SM={B_Kpi0_SM_Kl3:.4f}(181)% -> {B_Kpi0_exp-B_Kpi0_SM_Kl3:+.4f}% ({(B_Kpi0_exp-B_Kpi0_SM_Kl3)/math.hypot(0.0148,0.0181):+.2f} sigma)")
print(f"    Kbar^0 pi^- (Kl3)  : exp={B_K0pi_exp:.4f}(139)% vs SM={B_K0pi_SM_Kl3:.4f}(299)% -> {B_K0pi_exp-B_K0pi_SM_Kl3:+.4f}% ({(B_K0pi_exp-B_K0pi_SM_Kl3)/math.hypot(0.0139,0.0299):+.2f} sigma)")
print(f"  Bin 3 (X_s^>=3h)     : exp={B_ge3h_exp:.4f}% -> residual diff = {def_B3_FLAG:+.4f}% ({def_B3_FLAG/def_tot*100:.1f}% of diff, {def_B3_FLAG/B_ge3h_exp*100:+.1f}% rel) [w/ Kl3 B2: {def_B3_Kl3:+.4f}%, {def_B3_Kl3/def_tot*100:.1f}%, {def_B3_Kl3/B_ge3h_exp*100:+.1f}% rel]")
print(f"  Non-K-pole continuum (Bins 2+3): {def_cont:+.4f}% ({def_cont/def_tot*100:.1f}% of total diff, {def_cont/B_cont_pred*100:+.2f}% relative)")

# 3B. Algebraic verification of A. Rouge's isospin identities [hep-ph/0303212 Eqs. (10)-(11)]
#     and implied operator positivity bounds via S_n x SU(2)_I charge projectors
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

def verify_rouge_Sn_SU2(n_pi: int):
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

d2, c2, keys2, M2, R2, null2 = verify_rouge_Sn_SU2(2)
d3, c3, keys3, M3, R3, null3 = verify_rouge_Sn_SU2(3)
assert d2 == 2 and c2 == 2 and len(null2) == 1
assert d3 == 4 and c3 == 3 and len(null3) == 1

# Verify Rouge hep-ph/0303212 Eq. (10) & Eq. (11) as operator identities and implied PSD bounds:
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

print("\n3B. Confronting HFLAV 2024 with A. Rouge's isospin identities [hep-ph/0303212 Eqs. (10)-(11)]:")
print(f"  Rouge Eq. (10) (K 2pi)^-: G(K- pi+ pi-) = 2 G(K- 2pi0) + (1/2) G(Kbar0 pi- pi0) [verified to <1e-12]")
print(f"    Predicted B(K- 2pi0) = {B_23_iso:.4f}({dB_23_iso*1e4:.0f})% vs HFLAV Gamma23 = {B_23:.4f}({dB_23*1e4:.0f})% ({(B_23_iso-B_23)/math.hypot(dB_23_iso,dB_23):+.2f} sigma)")
print(f"    [If Gamma802 = Belle 0.3300% -> predicted B(K- 2pi0) = {B_23_iso_belle:.4f}%]")
print(f"  Rouge Eq. (11) (K 3pi)^-: G(Kbar0 2pi- pi+) = G(Kbar0 pi- 2pi0) + 2 G(K- 3pi0) [verified to <1e-12]")
print(f"    Implied PSD bounds: G(Kbar0 2pi- pi+) >= (8/3) G(K- 3pi0) [min eig={np.min(eig_bound1):.2e}], G(K- pi+pi-pi0) >= G(Kbar0 pi- 2pi0) [min eig={np.min(eig_bound2):.2e}]")
print(f"    HFLAV 2024 Gamma53 = {B_53:.4f}({dB_53*1e4:.0f})% vs Eq. (11) RHS = {B_53_iso:.4f}({dB_53_iso*1e4:.0f})% => diff = {diff_53_iso:+.4f}({ddiff_53_iso*1e4:.0f})% ({diff_53_iso/ddiff_53_iso:+.2f} sigma)")
print(f"    HFLAV 2024 Gamma53 = {B_53:.4f}({dB_53*1e4:.0f})% vs (8/3)*G28 = {B_53_lbound:.4f}({dB_53_lbound*1e4:.0f})% => diff = {diff_53_lb:+.4f}({ddiff_53_lb*1e4:.0f})% ({diff_53_lb/ddiff_53_lb:+.2f} sigma)")

# 3C. HFLAV 2024 internal consistency & directional input-replacement sensitivity exercise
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

z_g85_BB = (0.2730 - 0.3300) / math.hypot(math.hypot(0.002, 0.009), math.hypot(0.001, 0.0165))
z_g93_BB = (0.1346 - 0.1550) / math.hypot(math.hypot(0.001, 0.0036), math.hypot(0.001, 0.0055))
z_g96_BB = (15.8 - 32.9) / math.hypot(math.hypot(1.3, 1.2), math.hypot(1.7, 1.95))
z_g35_BL = (0.8320 - g35_lep[0]) / math.hypot(math.hypot(0.0025, 0.015), g35_lep[1])

dBs_scaled = math.sqrt(DBS_EXP**2 + (g85_all[5]**2 - 1.0) * dB_802**2 + (g35_all[5]**2 - 1.0) * dB_K0pi_exp**2)
sig_FLAG_scaled = def_tot / math.hypot(dBs_scaled, dBs_pred_FLAG)

# Individual components of directional input-replacement sensitivity exercise (illustrative only!):
dBs_comp_g85 = g85_noBaBar[0] - 0.2930
dBs_comp_g16_noB = g16_noBaBar[0] - B_Kpi0_exp
dBs_comp_g16_SM = B_Kpi0_SM_Kl3 - B_Kpi0_exp
dBs_comp_g53 = -diff_53_iso
dBs_sens_lo = dBs_comp_g85 + dBs_comp_g16_noB + dBs_comp_g53
dBs_sens_hi = dBs_comp_g85 + dBs_comp_g16_SM + dBs_comp_g53

print("\n3C. HFLAV 2024 internal consistency audit & directional sensitivity exercise:")
print(f"  Gamma85 (K- pi+ pi-)  : chi2/dof = {g85_all[2]:.2f}/{g85_all[3]} (p={g85_all[4]:.2e}), S={g85_all[5]:.2f} [unscaled in HFLAV]; BaBar vs Belle = {z_g85_BB:+.2f} sigma (-17.3%)")
print(f"  Gamma93 (pi- K- K+)   : chi2/dof = {g93_all[2]:.2f}/{g93_all[3]} (p={g93_all[4]:.2e}), S={g93_all[5]:.2f} [unscaled in HFLAV]; BaBar vs Belle = {z_g93_BB:+.2f} sigma (-13.2%)")
print(f"  Gamma96 (K- K- K+)    : chi2/dof = {g96_all[2]:.2f}/{g96_all[3]} (p={g96_all[4]:.2e}), S={g96_all[5]:.2f} [scaled 5.44 in HFLAV]; BaBar vs Belle = {z_g96_BB:+.2f} sigma (-52.0%)")
print(f"  Gamma35 (pi- Kbar0)   : chi2/dof = {g35_all[2]:.2f}/{g35_all[3]} (p={g35_all[4]:.2e}), S={g35_all[5]:.2f}; Belle vs LEP ({g35_lep[0]:.4f}(450)%) = {z_g35_BL:+.2f} sigma")
print(f"  Gamma16 (K- pi0)      : no-BaBar avg = {g16_noBaBar[0]:.4f}({g16_noBaBar[1]*1e4:.0f})% vs BaBar 0.4160(182)% and SM {B_Kpi0_SM_Kl3:.4f}(181)%")
print(f"  PDG scale factors on G85+G35 alone: dB_s {DBS_EXP:.4f}% -> {dBs_scaled:.4f}% (tension vs FLAG {def_tot/ddef_tot:+.2f} -> {sig_FLAG_scaled:+.2f} sigma)")
print(f"  Directional sensitivity illustration (chosen upward replacements, NOT proof of origin):")
print(f"    no-BaBar G85 ({dBs_comp_g85:+.4f}%) + no-BaBar/SM G16 ({dBs_comp_g16_noB:+.4f}% / {dBs_comp_g16_SM:+.4f}%) + Rouge-Eq.(11) G53 ({dBs_comp_g53:+.4f} +/- {ddiff_53_iso:.4f}%)")
print(f"    Total illustrative shift = +{dBs_sens_lo:.4f}% to +{dBs_sens_hi:.4f}% (comparable in scale to +{abs(def_tot):.4f}%)")

# 3D. Global unitarity & K/pi PID cross-feed consistency tests
delta_req = abs(def_tot)  # +0.1603%
R_ud_shifted = (BUD_EXP - delta_req) / BE_UNI
R_ud_Vud2_before = R_UD_EXP / VUD_HFLAV**2
R_ud_Vud2_after = R_ud_shifted / VUD_HFLAV**2
sig_Rud_before = (R_ud_Vud2_before - R_UD_ETMC) / math.hypot(dR_ud_by_Vud2, DR_UD_ETMC)
sig_Rud_after = (R_ud_Vud2_after - R_UD_ETMC) / math.hypot(dR_ud_by_Vud2, DR_UD_ETMC)

print("\n3D. Global unitarity & K/pi PID cross-feed consistency checks:")
print(f"  Unobserved-mode headroom: B_ur = +0.07(11)% ({(0.07-delta_req)/0.11:+.2f} sigma vs +{delta_req:.3f}%), B_had^uni(SM)-B_had^fit = +0.13(12)% ({(0.13-delta_req)/0.12:+.2f} sigma)")
print(f"  K->pi PID cross-feed (dB_s = +{delta_req:.4f}%, dB_ud = -{delta_req:.4f}%):")
print(f"    R_ud/|V_ud|^2 BEFORE = {R_ud_Vud2_before:.4f}(87) vs ETMC 2023 3.650(28) [{sig_Rud_before:+.2f} sigma]")
print(f"    R_ud/|V_ud|^2 AFTER  = {R_ud_Vud2_after:.4f}(87) vs ETMC 2023 3.650(28) [{sig_Rud_after:+.2f} sigma]")
print(f"    Fractional leakage   = {delta_req/BS_EXP*100:.2f}% of B_s, {delta_req/BUD_EXP*100:.2f}% of B_ud")


# ==============================================================================
# 4. PILLAR 4: PARTIAL RESIDUAL THEORETICAL SYSTEMATICS AUDIT
# ==============================================================================
section("4. PILLAR 4: PARTIAL RESIDUAL THEORY AUDIT (SOMMERFELD & ISOQCD)")

# 4A. Analytical Sommerfeld expansion of ETMC 2024 Fermi-Dirac kernel [2403.05404 Eqs. (8),(15)]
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

print("4A. Sommerfeld sigma->0 expansion audit of ETMC 2024 Fermi-Dirac kernel [2403.05404 Eqs. (8),(15)]:")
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
