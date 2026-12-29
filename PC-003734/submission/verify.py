#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-003734 (PC-3734):
"Onset of dilute-instanton-gas behavior in physical-mass thermal QCD"

Uses ONLY Python 3 standard library + numpy + scipy (no network, no external file I/O).
Reproduces every analytical identity, benchmark cross-check, statistical test, table,
and crossover scale reported in SOLUTION.md, asserting all key claims.
"""
import math
import time
import numpy as np
from scipy import integrate, optimize
from scipy.special import iv
from scipy.stats import chi2 as chi2_dist

T_START = time.perf_counter()
HBARC = 197.3269804  # MeV * fm
ZETA3 = 1.2020569031595942
ZETA4 = math.pi**4 / 90.0
ZETA5 = 1.0369277551433699
RNG = np.random.default_rng(2026)

# Continuum physical-mass chiral pseudocritical temperature benchmark (mu_B = 0):
# HotQCD 2+1 HISQ [1812.08235]: 156.5 +/- 1.5 MeV
# Wuppertal-Budapest 2+1 4-stout [2002.02821]: 158.0 +/- 0.6 MeV
T_CHI = 157.5
ET_CHI = 1.5

print("=" * 80)
print("PC-003734 VERIFICATION SUITE — DILUTE-INSTANTON-GAS ONSET IN 2+1+1 THERMAL QCD")
print("=" * 80)

# ==============================================================================
# EMBEDDED PUBLISHED LATTICE QCD TABLES & PDG/FLAG/CHPT INPUTS
# ==============================================================================

# 1. Wuppertal-Budapest 2016 [arXiv:1606.07494, Table 3 in som_ana.tex]:
#    (T [MeV], log10(chi [fm^-4]), err_log10) — includes isospin factor 0.88 and
#    bottom-quark shift (+1/3 to b above T_b = 1500 MeV).
WB_TAB3 = [
    ( 100,  -1.66, 0.05), ( 120,  -1.65, 0.07), ( 140,  -1.75, 0.09),
    ( 170,  -2.18, 0.05), ( 200,  -2.72, 0.06), ( 240,  -3.39, 0.06),
    ( 290,  -4.11, 0.06), ( 350,  -4.74, 0.06), ( 420,  -5.34, 0.07),
    ( 500,  -5.90, 0.08), ( 600,  -6.49, 0.09), ( 720,  -7.08, 0.11),
    ( 860,  -7.67, 0.13), (1000,  -8.17, 0.15), (1200,  -8.79, 0.17),
    (1500,  -9.56, 0.20), (1800, -10.20, 0.23), (2100, -10.75, 0.26),
    (2500, -11.38, 0.28), (3000, -12.05, 0.33),
]
# WB 2016 Eq. (11) T=0 direct isospin-symmetric continuum susceptibility [fm^-4]:
WB_T0_FM4 = (0.0245, math.sqrt(0.0024**2 + 0.0003**2 + 0.0012**2))

# WB 2016 continuum slope b_cont(T) = -d ln chi / d ln T for pure 4-flavor (3+1 / 2+1+1,
# no bottom quark) extracted from vector gnuplot EPS figs/baT/baT.eps (Plot #1, 136 nodes,
# axis calibration residual <= 0.0008 in b and <= 0.02% in T):
WB_BAT_CONT = [
    ( 300, 7.815, 0.371), ( 350, 7.605, 0.322), ( 400, 7.500, 0.304),
    ( 450, 7.459, 0.296), ( 500, 7.450, 0.291), ( 550, 7.462, 0.291),
    ( 600, 7.484, 0.294), ( 700, 7.546, 0.301), ( 800, 7.612, 0.310),
    ( 900, 7.678, 0.320), (1000, 7.740, 0.329), (1200, 7.845, 0.347),
    (1400, 7.932, 0.363), (1600, 8.003, 0.377), (1800, 8.063, 0.389),
    (2000, 8.112, 0.401), (2500, 8.208, 0.423), (3000, 8.275, 0.438),
]

def wb_to_211_z1(T, log10_chi_fm4, e_log10):
    """Undo 0.88 isospin factor and T>1500 MeV bottom-quark +1/3 slope shift."""
    chi_fm4 = (10.0**log10_chi_fm4) / 0.88
    if T > 1500.0:
        chi_fm4 *= (T / 1500.0)**(1.0 / 3.0)
    chi_MeV4 = chi_fm4 * (HBARC**4)
    rel_err = math.log(10.0) * e_log10
    return chi_MeV4, chi_MeV4 * rel_err

TS_WB = np.array([r[0] for r in WB_TAB3], dtype=float)
CHI_WB_FM4_ARR = np.array([
    (10.0**r[1] / 0.88) * ((r[0] / 1500.0)**(1.0 / 3.0) if r[0] > 1500.0 else 1.0)
    for r in WB_TAB3
])
ECHI_WB_REL_ARR = np.array([math.log(10.0) * r[2] for r in WB_TAB3])

def chi_wb_fm4(T):
    return math.exp(float(np.interp(math.log(T), np.log(TS_WB), np.log(CHI_WB_FM4_ARR))))

# 2. Kotov, Lombardo & Trunin 2025 [arXiv:2502.15407]:
#    All 27 finite-T points across B48, B64, C80, D96 extracted from matplotlib PDF
#    vector streams (Z_pi_tau_3.pdf, chi3_tau_3_rounded.pdf, b2_3_tau_3_rounded_n.pdf;
#    tick-spacing linearity <= 5e-7 pt). Tuple: (Nt, T[MeV], chi^(1/4), e_chi14, Z_pi, e_Zpi, b2, e_b2).
KLT_DATA = {
    "B48": (48, 2478.60, [
        ( 6, 413.10,  52.05, 1.29,  0.7589, 0.0268, -0.0661, 0.0138),
        ( 8, 309.82,  84.59, 1.59,  0.0876, 0.0245, -0.0758, 0.0141),
        (10, 247.86, 101.98, 1.56,  0.0334, 0.0227, -0.1571, 0.0726),
        (12, 206.55, 111.45, 1.95,  0.0505, 0.0355, -0.1261, 0.1156),
        (14, 177.04, 125.04, 2.59, -0.0255, 0.0349,    None,   None),
    ]),
    "B64": (64, 2478.60, [
        ( 6, 413.10,  49.74, 1.09,  0.6544, 0.0157, -0.1209, 0.0230),
        ( 8, 309.82,  80.32, 1.55,  0.0040, 0.0314, -0.1208, 0.0848),
        (10, 247.86, 103.91, 1.81,  0.0443, 0.0227,    None,   None),
        (12, 206.55, 114.58, 3.04, -0.0239, 0.0430,    None,   None),
        (14, 177.04, 126.21, 2.82,  0.0060, 0.0388,    None,   None),
        (16, 154.91, 132.22, 2.75, -0.0149, 0.0376,    None,   None),
        (18, 137.70, 132.30, 2.41, -0.0056, 0.0346,    None,   None),
        (20, 123.93, 131.13, 1.86,  0.0405, 0.0320,    None,   None),
    ]),
    "C80": (80, 2892.84, [
        ( 6, 482.14,  40.62, 1.87,  0.8095, 0.0286, -0.1024, 0.0196),
        ( 8, 361.60,  68.31, 0.90,  0.0392, 0.0276, -0.1577, 0.0453),
        (10, 289.28,  84.17, 1.55,  0.0073, 0.0291, -0.0465, 0.0935),
        (12, 241.07,  92.71, 1.90,  0.0041, 0.0380, -0.0685, 0.0711),
        (14, 206.63, 104.16, 2.11, -0.1107, 0.0413,    None,   None),
        (16, 180.80, 111.30, 2.29,  0.0000, 0.0561,    None,   None),
    ]),
    "D96": (96, 3466.60, [
        ( 6, 577.77,  28.78, 1.77,  0.9589, 0.0091, -0.1260, 0.0433),
        ( 8, 433.33,  51.72, 0.97,  0.4802, 0.0404, -0.0600, 0.0096),
        (10, 346.66,  60.84, 0.86,  0.1936, 0.0323, -0.0548, 0.0159),
        (12, 288.88,  71.81, 2.06,  0.0321, 0.0308, -0.0950, 0.0372),
        (14, 247.62,  79.43, 2.09, -0.0361, 0.0220, -0.1113, 0.0524),
        (16, 216.66,  84.50, 2.34, -0.0182, 0.0272, -0.0954, 0.0984),
        (18, 192.59,  94.21, 3.69,  0.0042, 0.0453,  0.1121, 0.1491),
        (20, 173.33, 100.58, 3.33,  0.0000, 0.0584,    None,   None),
    ]),
}
# Exact vector-extracted fermionic continuum band from 2502.15407 figures/chi_final.pdf
# (434 polygon nodes, max tick residual 2.74e-7 MeV):
KLT_CONT_FERM = {
    300: (16.30, 2.49),
    365: ( 4.58, 1.25),
    430: ( 5.06, 0.87),
    500: ( 3.63, 1.04),
    570: ( 2.42, 0.21),
}

# 3. Bonati et al. 2016 [arXiv:1512.06746, Table 2] (Ns=48, Nf=2+1, m_pi=135 MeV):
#    (Nt, a[fm], T/Tc, chi*a^4, e_chi*a^4, chi/chi0, e_ratio, b2, e_b2)
BONATI16_TAB2 = [
    (16, 0.0824, 0.964, 6.12e-6,  0.48e-6, 0.817,  0.075,  -0.23,   0.33  ),
    (14, 0.0824, 1.102, 5.25e-6,  0.47e-6, 0.701,  0.070,  -0.191,  0.095 ),
    (12, 0.0824, 1.285, 4.04e-6,  0.11e-6, 0.539,  0.029,  -0.003,  0.025 ),
    (10, 0.0824, 1.542, 2.87e-6,  0.12e-6, 0.383,  0.023,  -0.083,  0.029 ),
    ( 8, 0.0824, 1.928, 1.296e-6, 0.097e-6,0.173,  0.015,  -0.065,  0.025 ),
    (24, 0.0707, 0.749, 2.82e-6,  0.36e-6, 1.08,   0.18,   -0.11,   0.12  ),
    (16, 0.0707, 1.124, 1.53e-6,  0.15e-6, 0.589,  0.084,  -0.057,  0.043 ),
    (14, 0.0707, 1.284, 1.385e-6, 0.079e-6,0.532,  0.062,  -0.019,  0.030 ),
    (12, 0.0707, 1.498, 1.05e-6,  0.11e-6, 0.403,  0.060,  -0.101,  0.021 ),
    (10, 0.0707, 1.798, 7.87e-7,  0.87e-7, 0.302,  0.046,  -0.096,  0.026 ),
    ( 8, 0.0707, 2.247, 3.41e-7,  0.31e-7, 0.131,  0.018,  -0.077,  0.018 ),
    ( 6, 0.0707, 2.996, 1.22e-7,  0.21e-7, 0.0469, 0.0094, -0.076,  0.010 ),
    (16, 0.0572, 1.389, 2.92e-7,  0.41e-7, 0.41,   0.16,   -0.049,  0.017 ),
    (14, 0.0572, 1.587, 2.04e-7,  0.32e-7, 0.29,   0.11,   -0.058,  0.016 ),
    (12, 0.0572, 1.852, 1.43e-7,  0.19e-7, 0.202,  0.079,  -0.0626, 0.0090),
    (10, 0.0572, 2.222, 8.3e-8,   1.4e-8,  0.118,  0.048,  -0.0705, 0.0074),
    ( 8, 0.0572, 2.777, 4.85e-8,  0.86e-8, 0.068,  0.027,  -0.091,  0.011 ),
    ( 6, 0.0572, 3.703, 2.51e-8,  0.72e-8, 0.035,  0.016,  -0.0792, 0.0012),
]

# 4. HotQCD 2016 [arXiv:1606.03145, data_to_arxiv/cont_all] (Nf=2+1 HISQ, m_l/m_s = 1/20, m_pi=160 MeV):
HOTQCD_CONT_ALL = {
    290: (27.57418, 2.79419),
    300: (25.54399, 2.73374),
    350: (18.12777, 2.52996),
    365: (16.53341, 2.46730),
    420: (12.19831, 2.21608),
    430: (11.59855, 2.16925),
    500: ( 8.42706, 1.85683),
}

# 5. Athenodorou et al. 2022 [arXiv:2208.08921, Table 2] + Bonanno et al. PTBC 2024
#    [arXiv:2404.14151, Table 4] (Nf=2+1 2-stout staggered, m_pi=135 MeV, chi^(1/4) [MeV]):
PISA_SP   = [(230, 49.0, 11.0), (300, 40.0, 8.0), (365, 26.0, 5.0), (430, 15.0, 5.0), (570, 6.2, 1.2)]
PISA_GLUO = [(230, 45.0, 11.0), (300, 27.0, 7.0), (365, 17.0, 6.0), (430, 11.0, 5.0), (570, 6.2, 1.2)]


# ==============================================================================
# SECTION 1: LOW-TEMPERATURE (T <= T_chi) EXACT NLO/NNLO SU(2) ChPT EXCLUSION
# ==============================================================================
print("\n" + "-" * 80)
print("SECTION 1: EXACT LOW-TEMPERATURE (T <= T_chi) SU(2) ChPT ANALYSIS (z=1, alpha_em=0)")
print("-" * 80)

# Inputs from Gorghetto & Villadoro [1812.01008, Eq. (2.8), Eq. (3.11), Table 4]:
M_PI = 134.9768
F_PI, EF_PI = 92.30, 0.07
H13_L4, EH13_L4 = -0.0049, 0.0012   # corrected sign from 1812.01008 Eq. (2.8)
L7, EL7 = 0.0065, 0.0038
L3BAR, EL3BAR = 2.81, 0.49
L4BAR, EL4BAR = 4.02, 0.25
DELTA2_NNLO, EDELTA2_NNLO = -0.0071, 0.0029  # 1812.01008 Eq. (4.3)
KAPPA = 1.0 / (16.0 * math.pi**2)

def J0(xi):
    if xi > 400.0:
        return 0.0
    def integ(q):
        e = math.sqrt(q*q + xi)
        return 0.0 if e > 700.0 else -q*q * math.log1p(-math.exp(-e)) / (math.pi**2)
    return integrate.quad(integ, 0.0, np.inf, epsabs=1e-13, epsrel=1e-12)[0]

def J1(xi):
    if xi > 400.0:
        return 0.0
    def integ(q):
        e = math.sqrt(q*q + xi)
        return 0.0 if e > 700.0 else q*q / (2.0 * math.pi**2 * e * math.expm1(e))
    return integrate.quad(integ, 0.0, np.inf, epsabs=1e-13, epsrel=1e-12)[0]

def J2(xi):
    if xi > 400.0:
        return 0.0
    def integ(q):
        e = math.sqrt(q*q + xi)
        if e > 300.0:
            return 0.0
        em = math.exp(-e)
        d = 1.0 - em
        return q*q * (em / (e**3 * d) + em / (e**2 * d**2)) / (4.0 * math.pi**2)
    return integrate.quad(integ, 0.0, np.inf, epsabs=1e-13, epsrel=1e-12)[0]

# Verify thermal integral derivative identities
xi_chk = (M_PI / 120.0)**2
eps_chk = 1e-5
assert abs(J1(xi_chk) - (-(J0(xi_chk + eps_chk) - J0(xi_chk - eps_chk)) / (2.0 * eps_chk))) / J1(xi_chk) < 1e-7
assert abs(J2(xi_chk) - ((J0(xi_chk + eps_chk) - 2.0 * J0(xi_chk) + J0(xi_chk - eps_chk)) / eps_chk**2)) / J2(xi_chk) < 1e-5

def chi_b2_T0(z, h13l4=H13_L4, l7v=L7, l3b=L3BAR, l4b=L4BAR, fpi=F_PI):
    Delta = (1.0 - z) / (1.0 + z)
    r_z = (1.0 - z + z**2) / (1.0 + z)**2
    p_z = z / (1.0 + z)**2
    chi_LO = p_z * M_PI**2 * fpi**2
    delta1 = 2.0 * (M_PI / fpi)**2 * (h13l4 - (1.0 - 2.0 * Delta**2) * l7v)
    chi_NLO = chi_LO * (1.0 + delta1)
    b2_LO = -r_z / 12.0
    b2_NLO = -(1.0 / 12.0) * (r_z + 6.0 * (M_PI / fpi)**2 * p_z * (
        h13l4 + (4.0 * l4b - l3b - 3.0) / (64.0 * math.pi**2) - 4.0 * r_z * l7v
    ))
    return chi_LO, chi_NLO, delta1, b2_LO, b2_NLO

def V_NLO_T(theta, T, z=1.0, mu=770.0):
    logm = math.log(M_PI**2 / mu**2)
    l3r = (-0.5 / (32.0 * math.pi**2)) * (L3BAR + logm)
    l4r = ( 2.0 / (32.0 * math.pi**2)) * (L4BAR + logm)
    h1_m_h3 = H13_L4 + l4r
    p_z = z / (1.0 + z)**2
    Delta = (1.0 - z) / (1.0 + z)
    mp2_th = M_PI**2 * math.sqrt(max(0.0, 1.0 - 4.0 * p_z * math.sin(theta / 2.0)**2))
    term1 = 1.0 - 2.0 * (M_PI / F_PI)**2 * (l3r + l4r - Delta**2 * L7 - (3.0 / (64.0 * math.pi**2)) * logm)
    if mp2_th < 1e-20:
        term2 = 0.0
    else:
        log_th = math.log(mp2_th / mu**2)
        term2 = (mp2_th / F_PI**2) * (
            h1_m_h3 + l3r + 4.0 * (p_z**2) * (M_PI**8 * math.sin(theta)**2 / mp2_th**4) * L7
            - (3.0 / (64.0 * math.pi**2)) * (log_th - 0.5)
        )
    v0 = -mp2_th * F_PI**2 * (term1 + term2)
    if T <= 0.0:
        return v0
    return v0 - 1.5 * T**4 * J0(mp2_th / T**2)

def derivs_even(func, h=0.05):
    f0 = func(0.0)
    A = np.array([[(k * h)**(2 * j) / math.factorial(2 * j) for j in range(1, 5)] for k in range(1, 5)])
    rhs = np.array([func(k * h) - f0 for k in range(1, 5)])
    c2, c4, c6, _ = np.linalg.solve(A, rhs)
    return c2, c4, c6

# Benchmark check at physical z = 0.472 vs Gorghetto & Villadoro [1812.01008]: 75.46(29) MeV, d1=-0.042(13)
_, chi_phys, d1_phys, _, b2_phys = chi_b2_T0(0.472)
assert abs(chi_phys**0.25 - 75.46) < 0.05
assert abs(d1_phys - (-0.042)) < 0.002
assert abs(b2_phys - (-0.0294)) < 0.001
print(f"Benchmark [1812.01008] z=0.472: chi_NLO^(1/4) = {chi_phys**0.25:.2f} MeV (pub: 75.46(29)), d1 = {d1_phys:+.4f} (pub: -0.042(13)), b2 = {b2_phys:.4f} (pub: -0.029(2))")

# Exact isospin-symmetric (z=1, alpha_em=0) T=0 Monte Carlo error propagation
N_CHPT = 50000
h_s = RNG.normal(H13_L4, EH13_L4, N_CHPT)
l7_s = RNG.normal(L7, EL7, N_CHPT)
l3_s = RNG.normal(L3BAR, EL3BAR, N_CHPT)
l4_s = RNG.normal(L4BAR, EL4BAR, N_CHPT)
fp_s = RNG.normal(F_PI, EF_PI, N_CHPT)
d2_s = RNG.normal(DELTA2_NNLO, EDELTA2_NNLO, N_CHPT)
chi_lo_z1, chi_nlo_s, d1_s, b2_lo_z1, b2_nlo_s = chi_b2_T0(1.0, h_s, l7_s, l3_s, l4_s, fp_s)
chi_nnlo_s = (0.25 * M_PI**2 * fp_s**2) * (1.0 + d1_s + d2_s)

# Exact bare NLO quark-mass response C_top(T=0, z=1) = d ln chi_bare / d ln m_l from 1812.01008 Eq. (A.7):
# delta_1^chi = (M^2/F^2) * [2(h1^r - h3^r - l7 + l3^r) - (3/2) kappa ln(M^2/mu^2)]
#             = (M^2/F^2) * [2(h1^r - h3^r - l4^r) - 2 l7 + kappa*(2 l4bar - (1/2) l3bar)]
# Differentiating wrt ln(M^2) adds -(3/2)*kappa*(M^2/F^2):
ctop0_s = 1.0 + (M_PI / fp_s)**2 * (2.0 * h_s - 2.0 * l7_s + KAPPA * (2.0 * l4_s - 0.5 * l3_s - 1.5))

chi_lo_14 = (0.25 * M_PI**2 * F_PI**2)**0.25
chi_nlo_14_m, chi_nlo_14_e = float(np.mean(chi_nlo_s**0.25)), float(np.std(chi_nlo_s**0.25))
chi_nnlo_14_m, chi_nnlo_14_e = float(np.mean(chi_nnlo_s**0.25)), float(np.std(chi_nnlo_s**0.25))
b2_nlo_m, b2_nlo_e = float(np.mean(b2_nlo_s)), float(np.std(b2_nlo_s))
ctop0_m, ctop0_e = float(np.mean(ctop0_s)), float(np.std(ctop0_s))
sep_b2_T0 = (b2_nlo_m - (-1.0 / 12.0)) / b2_nlo_e

print(f"\nT=0 Isospin-Symmetric (z=1, alpha_em=0):")
print(f"  LO:   chi^(1/4) = {chi_lo_14:.3f} MeV, b2 = {-1/48:.6f}, b4 = {+1/5760:+.6e}, dV(pi)/(2chi) = 2.000")
print(f"  NLO:  chi^(1/4) = {chi_nlo_14_m:.2f} +/- {chi_nlo_14_e:.2f} MeV (d1 = {np.mean(d1_s):+.4f} +/- {np.std(d1_s):.4f}), b2 = {b2_nlo_m:.4f} +/- {b2_nlo_e:.4f} ({sep_b2_T0:+.1f}sigma from -1/12)")
print(f"  NNLO: chi^(1/4) = {chi_nnlo_14_m:.2f} +/- {chi_nnlo_14_e:.2f} MeV (vs WB16 T=0: {(WB_T0_FM4[0]**0.25)*HBARC:.2f} +/- {0.25*(WB_T0_FM4[0]**0.25)*HBARC*(WB_T0_FM4[1]/WB_T0_FM4[0]):.2f} MeV)")
print(f"  Exact bare NLO C_top(T=0, z=1) = {ctop0_m:.3f} +/- {ctop0_e:.3f} (vs DIGA = 2.000)")
assert abs(sep_b2_T0) > 45.0

# Finite-T NLO SU(2) ChPT table and chi^2 comparison against WB16 Table 3 (100-140 MeV)
_, _, _, _, b2_NLO_cen = chi_b2_T0(1.0)
c2_0, c4_0, c6_0 = derivs_even(lambda th: V_NLO_T(th, 0.0, z=1.0), h=0.05)
assert abs(c2_0**0.25 - chi_nlo_14_m) < 0.01
assert abs(c6_0 / (360.0 * c2_0) - 1.75e-4) < 0.05e-4

print(f"\nFinite-T NLO SU(2) ChPT (z=1):")
print(f"{'T[MeV]':6s} {'T/Tchi':7s} {'chi(T)/chi0':11s} {'chi14[MeV]':10s} {'b2_full':9s} {'b2_lin':9s} {'b4_full':11s} {'dV(pi)/2chi':11s} {'C_top':7s} {'WB16(z=1)[MeV]':18s}")
chi2_lowT = 0.0
wb_low_dict = {100: WB_TAB3[0], 120: WB_TAB3[1], 140: WB_TAB3[2]}
for T in [0, 80, 100, 120, 140]:
    c2, c4, c6 = derivs_even(lambda th: V_NLO_T(th, T, z=1.0), h=0.05)
    b2_full = c4 / (12.0 * c2)
    b4_full = c6 / (360.0 * c2)
    if T == 0:
        rat, b2_lin, ctop_T = 1.0, b2_NLO_cen, ctop0_m
    else:
        xi = (M_PI / T)**2
        rat = 1.0 - 1.5 * (T / F_PI)**2 * J1(xi)
        b2_lin = b2_NLO_cen * (1.0 + 4.5 * (M_PI / F_PI)**2 * J2(xi))
        ctop_T = ctop0_m + (1.5 * (M_PI / F_PI)**2 * J2(xi)) / rat
    bar_rat = (V_NLO_T(math.pi, T, z=1.0) - V_NLO_T(0.0, T, z=1.0)) / (2.0 * c2)
    wb_str = ""
    if T in wb_low_dict:
        c_wb, ec_wb = wb_to_211_z1(*wb_low_dict[T])
        c14_wb = c_wb**0.25
        e14_wb = 0.25 * c14_wb * (ec_wb / c_wb)
        chi2_lowT += ((c2**0.25 - c14_wb) / e14_wb)**2
        wb_str = f"{c14_wb:5.2f} +/- {e14_wb:4.2f}"
    print(f"{T:6d} {T/T_CHI:7.3f} {c2/c2_0:11.4f} {c2**0.25:10.2f} {b2_full:+9.4f} {b2_lin:+9.4f} {b4_full:+11.2e} {bar_rat:11.3f} {ctop_T:7.3f} {wb_str:18s}")
print(f"ChPT vs WB16(z=1) across T = 100, 120, 140 MeV: chi2 = {chi2_lowT:.2f} / 3 dof (p = {1.0 - chi2_dist.cdf(chi2_lowT, 3):.3f})")
assert chi2_lowT < 2.0


# ==============================================================================
# SECTION 2: RESOLUTION OF KOTOV ET AL. (2502.15407) T ~ 300 MeV THRESHOLD
# ==============================================================================
print("\n" + "-" * 80)
print("SECTION 2: FINITE-VOLUME RESOLUTION OF KOTOV ET AL. (2502.15407) T ~ 300 MeV THRESHOLD")
print("-" * 80)

chi2_klt_all = 0.0
ndof_klt_all = 0
chi2_klt_act = 0.0
ndof_klt_act = 0
for ens, (Ns, inva, rows) in KLT_DATA.items():
    for Nt, T, c14, ec14, zobs, ezobs, b2, eb2 in rows:
        lam = (Ns**3 * Nt) * (c14 / inva)**4
        elam = lam * 4.0 * (ec14 / c14)
        zdiga = math.exp(-2.0 * lam)
        ezdiga = 2.0 * elam * zdiga
        pull = (zobs - zdiga) / math.hypot(ezobs, ezdiga)
        chi2_klt_all += pull**2
        ndof_klt_all += 1
        if zdiga > 0.01:
            chi2_klt_act += pull**2
            ndof_klt_act += 1

p_klt_all = 1.0 - chi2_dist.cdf(chi2_klt_all, ndof_klt_all)
p_klt_act = 1.0 - chi2_dist.cdf(chi2_klt_act, ndof_klt_act)
print(f"Zero-free-parameter collapse Z(pi)/Z(0) = exp(-2 * V4 * chi_lat(a, T)):")
print(f"  All {ndof_klt_all} points (B48,B64,C80,D96):     chi2 = {chi2_klt_all:.2f} / {ndof_klt_all} dof (chi2/dof = {chi2_klt_all/ndof_klt_all:.3f}, p = {p_klt_all:.3f})")
print(f"  Active transition (e^-2lam > 0.01, n={ndof_klt_act}): chi2 = {chi2_klt_act:.2f} / {ndof_klt_act} dof (chi2/dof = {chi2_klt_act/ndof_klt_act:.3f}, p = {p_klt_act:.3f})")
assert ndof_klt_all == 27 and ndof_klt_act == 9
assert chi2_klt_all < 30.0 and p_klt_all > 0.40

# Fixed-a B48 vs B64 volume-scaling check + exact harmonic b2 correction
lam_b48_413 = (48**3 * 6) * (52.05 / 2478.60)**4
lam_b64_413 = (64**3 * 6) * (49.74 / 2478.60)**4
lam_b48_310 = (48**3 * 8) * (84.59 / 2478.60)**4
lam_b64_310 = (64**3 * 8) * (80.32 / 2478.60)**4
z_b64_413_diga = math.exp(-2.0 * lam_b64_413)
z_b64_413_harm = math.exp(-2.0 * lam_b64_413 * (1.0 + 4.0 * (-0.1209 + 1.0 / 12.0)))
print(f"\nDirect fixed-a volume scaling B48 (Ls=3.82 fm) -> B64 (Ls=5.09 fm, V64/V48 = {(64/48)**3:.4f}):")
print(f"  T=309.8 MeV (Nt=8): B48 Z_obs=+0.0876(245) vs exp(-2*{lam_b48_310:.3f})={math.exp(-2*lam_b48_310):.4f} | B64 Z_obs=+0.0040(314) vs exp(-2*{lam_b64_310:.3f})={math.exp(-2*lam_b64_310):.4f}")
print(f"  T=413.1 MeV (Nt=6): B48 Z_obs=0.7589(268) vs exp(-2*{lam_b48_413:.3f})={math.exp(-2*lam_b48_413):.4f} | B64 Z_obs=0.6544(157) vs DIGA={z_b64_413_diga:.4f}, harmonic-b2={z_b64_413_harm:.4f}")

# D96 finite-a cutoff enhancement vs true continuum WB
d96_pts = [(r[1], (r[2] / HBARC)**4) for r in KLT_DATA["D96"][2]][::-1]
TS_D96 = np.array([p[0] for p in d96_pts])
CHI_D96_FM4 = np.array([p[1] for p in d96_pts])
def chi_d96_fm4(T):
    return math.exp(float(np.interp(math.log(T), np.log(TS_D96), np.log(CHI_D96_FM4))))

print("\nWTMF D96 (a = 0.0569 fm) gluonic cutoff enhancement chi_D96(a, T) / chi_WB_cont(T):")
enh_ratios = {}
for T_k in [288.88, 346.66, 433.33, 577.77]:
    r_enh = chi_d96_fm4(T_k) / chi_wb_fm4(T_k)
    enh_ratios[T_k] = r_enh
    print(f"  T={T_k:6.2f} MeV: chi_D96 / chi_WB = {r_enh:6.1f}x  (chi^(1/4) ratio: {r_enh**0.25:.2f}x)")
assert enh_ratios[288.88] > 180.0 and enh_ratios[433.33] > 1000.0

# Apparent threshold T_*(Ls) for Z_DIGA(pi)/Z(0) = 0.05 and 0.50
print("\nApparent finite-volume threshold T_*(Ls) where Z_DIGA(pi)/Z(0) crosses 0.05 and 0.50:")
T_thresh = {}
for label, fn, Ls in [
    ("D96 finite-a (Ls=5.46 fm)", chi_d96_fm4, 5.464),
    ("Continuum WB (Ls=5.46 fm)", chi_wb_fm4,  5.464),
    ("Continuum WB (Ls=10.0 fm)", chi_wb_fm4,  10.0),
    ("Continuum WB (Ls=20.0 fm)", chi_wb_fm4,  20.0),
    ("Continuum WB (Ls=50.0 fm)", chi_wb_fm4,  50.0),
]:
    t05 = optimize.brentq(lambda T: (Ls**3 * (HBARC / T)) * fn(T) + 0.5 * math.log(0.05), 120.0, 990.0)
    t50 = optimize.brentq(lambda T: (Ls**3 * (HBARC / T)) * fn(T) + 0.5 * math.log(0.50), 120.0, 990.0)
    T_thresh[label] = (t05, t50)
    print(f"  {label:28s}: T(Z=0.05) = {t05:5.1f} MeV,  T(Z=0.50) = {t50:5.1f} MeV")
assert T_thresh["D96 finite-a (Ls=5.46 fm)"][0] > 300.0
assert T_thresh["Continuum WB (Ls=5.46 fm)"][0] < 175.0
assert T_thresh["Continuum WB (Ls=50.0 fm)"][1] > 400.0

# Sign/overlap-problem noise angle on D96 (Fig. 15 of 2502.15407)
print("\nSign/overlap breakdown angle theta_noise = arccos(1 - ln(1/sigma_MC)/lam) on D96:")
for Nt, T, c14, ec14, zobs, ezobs, b2, eb2 in KLT_DATA["D96"][2]:
    lam = (96**3 * Nt) * (c14 / 3466.60)**4
    arg = 1.0 - math.log(1.0 / ezobs) / lam
    th_1sig = math.acos(arg) if -1.0 <= arg <= 1.0 else math.pi
    print(f"  T={T:6.2f} MeV (lam={lam:6.2f}, sig_MC={ezobs:.4f}): theta_noise = {th_1sig:.2f} rad  (Z_true(pi) = {math.exp(-2*lam):.4f})")


# ==============================================================================
# SECTION 3: EXACT INTEGER-Q CEILING, SKELLAM VARIANCE/BIAS & b2(T) AUDIT
# ==============================================================================
print("\n" + "-" * 80)
print("SECTION 3: EXACT INTEGER-Q CEILING, SKELLAM SAMPLING THEOREMS & b2(T) AUDIT")
print("-" * 80)

# 3A. Verify universal ceiling & small-lambda expansion on exact Leutwyler-Smilga SU(2) ChPT (z=1)
print("3A) Exact Leutwyler-Smilga SU(2) ChPT (z=1, infinite-V b2 = -1/48 = -0.020833):")
qs_ls = np.arange(-40, 41)
for u in [0.05, 0.2, 0.5, 1.0, 2.0, 5.0, 15.0]:
    Zq = iv(qs_ls, u)**2 - iv(qs_ls + 1, u) * iv(qs_ls - 1, u)
    pq = Zq / np.sum(Zq)
    lam = float(np.sum(pq * qs_ls**2))
    m4 = float(np.sum(pq * qs_ls**4))
    b2 = -(m4 - 3.0 * lam**2) / (12.0 * lam)
    b2_max = -1.0 / 12.0 + lam / 4.0
    r1, r2 = float(Zq[41] / Zq[40]), float(Zq[42] / Zq[40])
    R2 = 2.0 * r2 / (r1**2)
    b2_asymp = -1.0 / 12.0 + (1.0 - R2) * lam / 4.0
    assert b2 <= b2_max + 1e-12
    print(f"  u={u:5.2f}: lam={lam:7.4f}, b2={b2:+.6f} (ceiling={b2_max:+.4f}), R2={R2:.5f}, small-lam={b2_asymp:+.6f}")

# 3B. Verify exact Skellam plug-in estimator Var(b2_hat) and O(1/N) bias
print("\n3B) Exact Skellam plug-in estimator Var(b2_hat) and O(1/N) bias verification:")
for lam in [0.5, 1.0, 2.0]:
    N_s, M_s = 4000, 10000
    Q = RNG.poisson(lam / 2.0, size=(M_s, N_s)) - RNG.poisson(lam / 2.0, size=(M_s, N_s))
    m2 = np.mean(Q**2, axis=1)
    m4 = np.mean(Q**4, axis=1)
    b2_hat = -(m4 - 3.0 * m2**2) / (12.0 * m2)
    sd_mc = float(np.std(b2_hat))
    sd_th = math.sqrt((0.25 + 0.5 * lam + lam**2 / 6.0) / N_s)
    bias_mc = float(np.mean(b2_hat) - (-1.0 / 12.0))
    bias_th = (3.0 + 2.0 * lam) / (4.0 * N_s)
    assert abs(sd_mc - sd_th) / sd_th < 0.03
    assert abs(bias_mc - bias_th) < 4.0 * sd_mc / math.sqrt(M_s)
    print(f"  lam={lam:3.1f}: sd_MC={sd_mc:.5f} vs sd_th={sd_th:.5f}; bias_MC={bias_mc:+.5f} vs bias_th={bias_th:+.5f}")

# 3C. Bonati et al. (1512.06746) Table 2 Row 18 exact ceiling & jackknife undercoverage test
Nt18, a18, ttc18, chia4_18, echia4_18, _, _, b2_18, eb2_18 = BONATI16_TAB2[-1]
lam18 = 48**3 * Nt18 * chia4_18
Neff18 = (1.0 + 2.0 * lam18) / (lam18 * (echia4_18 / chia4_18)**2)
p_ge2_18 = 1.0 - math.exp(-lam18) * (float(iv(0, lam18)) + 2.0 * float(iv(1, lam18)))
EN2_18 = Neff18 * p_ge2_18
P_zero2_18 = math.exp(-EN2_18)
b2_ceil18 = -1.0 / 12.0 + lam18 / 4.0
eb2_ceil18 = (lam18 * (echia4_18 / chia4_18)) / 4.0
print(f"\n3C) Bonati 2016 Table 2 Row 18 (a=0.0572 fm, Nt=6, T/Tc={ttc18:.3f}):")
print(f"  lam = {lam18:.4f}, N_eff = {Neff18:.0f}, E[N_|Q|>=2] = {EN2_18:.2f}, P(N_|Q|>=2 = 0) = {100*P_zero2_18:.1f}%")
print(f"  Exact zero-|Q|>=2 ceiling: b2_max = {b2_ceil18:.5f} +/- {eb2_ceil18:.5f}  (Published: {b2_18:.4f} +/- {eb2_18:.4f})")
assert abs(b2_ceil18 - b2_18) < 1e-4 and abs(eb2_ceil18 - eb2_18) < 2e-5

# Explicit jackknife coverage simulation at Row 18 parameters under an EXACT ideal Skellam gas
N_jk_trials = 2000
N_jk_samp = int(round(Neff18))
Q_jk = RNG.poisson(lam18 / 2.0, size=(N_jk_trials, N_jk_samp)) - RNG.poisson(lam18 / 2.0, size=(N_jk_trials, N_jk_samp))
S2 = np.sum(Q_jk**2, axis=1)
S4 = np.sum(Q_jk**4, axis=1)
valid_jk = S2 > 1  # avoid all-zero sample
S2_v, S4_v, Q_v = S2[valid_jk], S4[valid_jk], Q_jk[valid_jk]
# Exact leave-one-out jackknife for each trial (vectorized over distinct Q^2 values per trial!)
# For each sample i: m2_(-i) = (S2 - q_i^2)/(N-1), m4_(-i) = (S4 - q_i^4)/(N-1)
m2_all = S2_v / N_jk_samp
m4_all = S4_v / N_jk_samp
b2_all = -(m4_all - 3.0 * m2_all**2) / (12.0 * m2_all)
m2_loo = (S2_v[:, None] - Q_v**2) / (N_jk_samp - 1)
m4_loo = (S4_v[:, None] - Q_v**4) / (N_jk_samp - 1)
b2_loo = -(m4_loo - 3.0 * m2_loo**2) / (12.0 * m2_loo)
b2_loo_mean = np.mean(b2_loo, axis=1)
se_jk = np.sqrt((N_jk_samp - 1.0) / N_jk_samp * np.sum((b2_loo - b2_loo_mean[:, None])**2, axis=1))
z_jk = (b2_all - (-1.0 / 12.0)) / se_jk
cov_2sig = float(np.mean(np.abs(z_jk) <= 2.0))
fp_up_2sig = float(np.mean(z_jk > 2.0))
print(f"  Ideal-Skellam leave-one-out jackknife check (M={len(z_jk)}, N={N_jk_samp}): 2-sigma coverage = {100*cov_2sig:.1f}% (nominal 95.4%), false >+2sigma rate = {100*fp_up_2sig:.1f}%")
assert cov_2sig < 0.15 and fp_up_2sig > 0.85

# 3D. Fisher combined p-value sensitivity on Bonati 2016 a=0.0572 fm (1x and 2x N_eff)
fine_rows = [r for r in BONATI16_TAB2 if abs(r[1] - 0.0572) < 1e-4]
print("\n3D) Exact Skellam null test on Bonati 2016 a = 0.0572 fm (T/Tc = 1.389..3.703):")
for mult in [1.0, 2.0]:
    pvals = []
    for Nt, a, ttc, chia4, echia4, rat, erat, b2_obs, eb2_obs in fine_rows:
        lam = 48**3 * Nt * chia4
        Neff = int(round(mult * (1.0 + 2.0 * lam) / (lam * (echia4 / chia4)**2)))
        M_mc = 10000
        Qm = RNG.poisson(lam / 2.0, size=(M_mc, Neff)) - RNG.poisson(lam / 2.0, size=(M_mc, Neff))
        m2 = np.mean(Qm**2, axis=1)
        m4 = np.mean(Qm**4, axis=1)
        ok = m2 > 0
        b2s = -(m4[ok] - 3.0 * m2[ok]**2) / (12.0 * m2[ok])
        pvals.append(float(np.mean(b2s >= b2_obs)))
    for lbl, sl in [("all 6 (T>=1.39 Tc)", slice(0, 6)), ("last 5 (T>=1.59 Tc)", slice(1, 6))]:
        ps = pvals[sl]
        stat = -2.0 * sum(math.log(max(p, 1e-12)) for p in ps)
        pf = 1.0 - chi2_dist.cdf(stat, 2 * len(ps))
        print(f"  {mult:.0f}x N_eff, {lbl:20s}: p_indiv={[round(p, 3) for p in ps]} -> Fisher p = {pf:.3f}")
        assert pf > 0.10

# 3E. Binned well-sampled Bonati 2016 points (lam >= 0.25 and E[N_|Q|>=2] >= 5) + Virial re-analysis
well_rows = []
for r in BONATI16_TAB2:
    Nt, a, ttc, chia4, echia4, rat, erat, b2, eb2 = r
    lam = 48**3 * Nt * chia4
    Neff = (1.0 + 2.0 * lam) / (lam * (echia4 / chia4)**2)
    EN2 = Neff * (1.0 - math.exp(-lam) * (float(iv(0, lam)) + 2.0 * float(iv(1, lam))))
    if lam >= 0.25 and EN2 >= 5.0:
        well_rows.append((ttc, a, lam, EN2, b2, eb2, r))

print("\n3E) Binned weighted averages of well-sampled Bonati 2016 points (lam >= 0.25, E[N_|Q|>=2] >= 5):")
bin_pulls = {}
for lbl, lo, hi in [
    ("1.25 <= T/Tc <= 1.40 (200-217 MeV)", 1.25, 1.40),
    ("1.45 <= T/Tc <= 1.65 (225-256 MeV)", 1.45, 1.65),
    ("1.75 <= T/Tc <= 2.30 (270-355 MeV)", 1.75, 2.30),
]:
    sub = [w for w in well_rows if lo <= w[0] <= hi]
    wt = np.array([1.0 / w[5]**2 for w in sub])
    vl = np.array([w[4] for w in sub])
    mn = float(np.sum(wt * vl) / np.sum(wt))
    er = 1.0 / math.sqrt(float(np.sum(wt)))
    c2 = float(np.sum(wt * (vl - mn)**2))
    pl = (mn + 1.0 / 12.0) / er
    bin_pulls[lo] = pl
    print(f"  {lbl:36s} (n={len(sub)}): b2 = {mn:+.4f} +/- {er:.4f} (chi2={c2:.2f}/{len(sub)-1}), pull vs -1/12 = {pl:+.2f}sigma")
assert bin_pulls[1.25] > 4.0 and abs(bin_pulls[1.45]) < 1.5 and abs(bin_pulls[1.75]) < 1.0

# Virial re-analysis on the 8 well-sampled points with T/Tc >= 1.25
ws_high = [w[6] for w in well_rows if w[0] >= 1.25]
ys_v = np.array([r[7] + 1.0 / 12.0 for r in ws_high])
es_v = np.array([r[8] for r in ws_high])
wt_v = 1.0 / es_v**2
xs_pow = np.array([(1.0 / r[2])**2.7 / 8.0 for r in ws_high])
xs_wb  = np.array([(chi_wb_fm4(r[2] * 155.0) / WB_T0_FM4[0]) / 8.0 for r in ws_high])
d2_pow = float(np.sum(wt_v * xs_pow * ys_v) / np.sum(wt_v * xs_pow**2))
ed2_pow = 1.0 / math.sqrt(float(np.sum(wt_v * xs_pow**2)))
c2_pow = float(np.sum(wt_v * (ys_v - d2_pow * xs_pow)**2))
d2_wb = float(np.sum(wt_v * xs_wb * ys_v) / np.sum(wt_v * xs_wb**2))
ed2_wb = 1.0 / math.sqrt(float(np.sum(wt_v * xs_wb**2)))
c2_wb = float(np.sum(wt_v * (ys_v - d2_wb * xs_wb)**2))
# Predict T where |b2 - (-1/12)|/(1/12) drops below 10% and 3%, and -12*b2 at 430 MeV
T_vir_10 = optimize.brentq(lambda T: 1.5 * d2_wb * (chi_wb_fm4(T) / WB_T0_FM4[0]) - 0.10, 160.0, 500.0)
T_vir_03 = optimize.brentq(lambda T: 1.5 * d2_wb * (chi_wb_fm4(T) / WB_T0_FM4[0]) - 0.03, 160.0, 500.0)
m12b2_430 = 1.0 - 1.5 * d2_wb * (chi_wb_fm4(430.0) / WB_T0_FM4[0])
em12b2_430 = 1.5 * ed2_wb * (chi_wb_fm4(430.0) / WB_T0_FM4[0])
print(f"\nVirial re-analysis on {len(ws_high)} well-sampled points (T/Tc >= 1.25):")
print(f"  (Tc/T)^2.7 ansatz:  d2 = {d2_pow:.2f} +/- {ed2_pow:.2f}, chi2 = {c2_pow:.2f} / {len(ws_high)-1} dof")
print(f"  WB continuum chi:   d2 = {d2_wb:.2f} +/- {ed2_wb:.2f}, chi2 = {c2_wb:.2f} / {len(ws_high)-1} dof (Delta chi2 = {c2_wb - c2_pow:+.2f})")
print(f"  Continuum virial prediction: <10% dev above {T_vir_10:.1f} MeV ({T_vir_10/T_CHI:.2f} T_chi), <3% above {T_vir_03:.1f} MeV ({T_vir_03/T_CHI:.2f} T_chi)")
print(f"  Predicted -12*b2(430 MeV) = {m12b2_430:.4f} +/- {em12b2_430:.4f} (vs Bonati 2018 [1807.07954] continuum: 0.9997(3) / 1.0006(10))")
assert c2_wb < c2_pow - 4.0 and abs(m12b2_430 - 0.9997) < 3.5 * em12b2_430

# Audit Kotov 2025 D96 b2 points at T = 346.7, 433.3, 577.8 MeV
b2_d96_hi = [(-0.0548, 0.0159), (-0.0600, 0.0096)]
wt_k = np.array([1.0 / e**2 for _, e in b2_d96_hi])
mn_k = float(np.sum(wt_k * np.array([v for v, _ in b2_d96_hi])) / np.sum(wt_k))
er_k = 1.0 / math.sqrt(float(np.sum(wt_k)))
lam_d96_578 = (96**3 * 6) * (28.78 / 3466.60)**4
print(f"  Kotov 2025 D96 b2 at 347 & 433 MeV combined: {mn_k:.4f} +/- {er_k:.4f} ({(mn_k + 1/12)/er_k:+.2f}sigma above -1/12; finite-a artifact)")
print(f"  Kotov 2025 D96 at 577.8 MeV: lam = {lam_d96_578:.4f} -> integer-Q ceiling b2_max = {-1/12 + lam_d96_578/4:.4f}")


# ==============================================================================
# SECTION 4: EXACT 2-LOOP RGI 2+1+1 DIGA, SLOPE ONSET & NORMALIZATION BOUND
# ==============================================================================
print("\n" + "-" * 80)
print("SECTION 4: EXACT 2-LOOP RGI 2+1+1 DIGA VS CONTINUUM LATTICE QCD (T_slope & T_norm)")
print("-" * 80)

def beta_coeffs(nf):
    b0 = (11.0 - 2.0 / 3.0 * nf) / 4.0
    b1 = (102.0 - 38.0 / 3.0 * nf) / 16.0
    b2 = (2857.0 / 2.0 - 5033.0 / 18.0 * nf + 325.0 / 54.0 * nf**2) / 64.0
    b3 = ((149753.0 / 6.0 + 3564.0 * ZETA3)
          - (1078361.0 / 162.0 + 6508.0 / 27.0 * ZETA3) * nf
          + (50065.0 / 162.0 + 6472.0 / 81.0 * ZETA3) * nf**2
          + (1093.0 / 729.0) * nf**3) / 256.0
    return b0, b1, b2, b3

def gamma_m_coeffs(nf):
    g0 = 1.0
    g1 = (202.0 / 3.0 - 20.0 / 9.0 * nf) / 16.0
    g2 = (1249.0 - (2216.0 / 27.0 + 160.0 / 3.0 * ZETA3) * nf - 140.0 / 81.0 * nf**2) / 64.0
    g3 = (4603055.0 / 162.0 + 135680.0 / 27.0 * ZETA3 - 8800.0 * ZETA5
          + (-91723.0 / 27.0 - 34192.0 / 9.0 * ZETA3 + 880.0 * ZETA4 + 18400.0 / 9.0 * ZETA5) * nf
          + (5242.0 / 243.0 + 800.0 / 9.0 * ZETA3 - 160.0 / 3.0 * ZETA4) * nf**2
          + (-332.0 / 243.0 + 64.0 / 27.0 * ZETA3) * nf**3) / 256.0
    return g0, g1, g2, g3

def alpha_s_4loop(mu, Lambda, nf):
    b0, b1, b2, b3 = beta_coeffs(nf)
    L = math.log((mu / Lambda)**2)
    def res(a):
        def f(x):
            poly = b0 + b1 * x + b2 * x**2 + b3 * x**3
            num = (b1**2 - b0 * b2) + (b1 * b2 - b0 * b3) * x + b1 * b3 * x**2
            return num / (b0**2 * poly)
        val = integrate.quad(f, 0.0, a, epsabs=1e-13, epsrel=1e-12)[0]
        return 1.0 / (b0 * a) + (b1 / b0**2) * math.log(b0 * a) - val - L
    a_hi = 0.5
    while res(a_hi) > 0.0:
        a_hi *= 1.5
        if a_hi > 10.0:
            raise ValueError(f"Landau pole reached at mu={mu}")
    return math.pi * optimize.brentq(res, 1e-6, a_hi, xtol=1e-14, rtol=1e-13)

def run_mass_factor(alpha_mu, alpha_mu0, nf):
    b0, b1, b2, b3 = beta_coeffs(nf)
    g0, g1, g2, g3 = gamma_m_coeffs(nf)
    a1, a0 = alpha_mu / math.pi, alpha_mu0 / math.pi
    def integ(a):
        num = (g0 + g1 * a + g2 * a**2 + g3 * a**3) * b0 - g0 * (b0 + b1 * a + b2 * a**2 + b3 * a**3)
        return num / (b0 * a * (b0 + b1 * a + b2 * a**2 + b3 * a**3))
    val = integrate.quad(integ, a0, a1, epsabs=1e-13, epsrel=1e-12)[0]
    return (a1 / a0)**(g0 / b0) * math.exp(val)

def match_Lambda_down(Lambda_hi, mh_mh, nf_hi):
    a_hi = alpha_s_4loop(mh_mh, Lambda_hi, nf_hi) / math.pi
    nl = nf_hi - 1
    c2 = -11.0 / 72.0
    c3 = -(564731.0 / 124416.0 - 82043.0 / 27648.0 * ZETA3 - 2633.0 / 31104.0 * nl)
    alpha_lo = math.pi * a_hi * (1.0 + c2 * a_hi**2 + c3 * a_hi**3)
    return optimize.brentq(lambda Llo: alpha_s_4loop(mh_mh, Llo, nl) - alpha_lo, 20.0, 700.0)

def match_Lambda_up(Lambda_lo, mh_mh, nf_lo):
    return optimize.brentq(lambda Lhi: match_Lambda_down(Lhi, mh_mh, nf_lo + 1) - Lambda_lo, 20.0, 500.0)

def C_MSbar_BN(Nc, Nf):
    """Boccaletti & Nogradi [2001.03383, Eq. (3.3)] corrected MSbar prefactor."""
    c0 = 5.0 / 6.0 + math.log(2.0) - 2.0 * math.log(math.pi)
    c1 = -2.89766868
    c2 = +0.26144360
    return math.exp(c0 + c1 * Nc + c2 * Nf) / (math.factorial(Nc - 1) * math.factorial(Nc - 2))

def minus12A_BN(lam):
    """Boccaletti & Nogradi [2001.03383, Eq. (4.10)]."""
    p0, p1, p2, p3, p4 = 0.247153244, 1.356391323, 0.675021523, 0.145446632, 0.008359667
    l2 = lam * lam
    return p0 * math.log(1.0 + l2 * (p1 + l2 * (p2 + l2 * (p3 + l2 * p4))))

def f_Debye_fermion(m_over_T):
    if m_over_T <= 0.0:
        return 1.0
    if m_over_T > 50.0:
        return 0.0
    y2 = m_over_T**2
    def integ(x):
        e = math.sqrt(x * x + y2)
        if e > 300.0:
            return 0.0
        em = math.exp(-e)
        return x * x * em / (1.0 + em)**2
    return (6.0 / math.pi**2) * integrate.quad(integ, 0.0, np.inf, epsabs=1e-13, epsrel=1e-12)[0]

def massive_det_ratio(x, x0=1.0):
    """Smooth 1-loop massive quark determinant matching exact small-x (e^c2 x^(1/3)) and large-x (1 - 1/(75 x^2))."""
    if x <= 0.0:
        return 0.0
    c2 = 0.26144360
    e6c2 = math.exp(6.0 * c2)
    r_asym = (6.0 * e6c2) / 75.0
    u2 = (x / x0)**2
    corr = (1.0 + r_asym * u2) / (1.0 + u2)
    return (1.0 + corr / (e6c2 * x * x))**(-1.0 / 6.0)

def chi_DIGA_fixed_Nf(T, Nf, Lambda_nf, masses_2GeV, mu_over_piT=1.0, Nc=3):
    mu = mu_over_piT * math.pi * T
    a_mu = alpha_s_4loop(mu, Lambda_nf, Nf)
    a_2G = alpha_s_4loop(2000.0, Lambda_nf, Nf) if Nf > 0 else a_mu
    mrun = run_mass_factor(a_mu, a_2G, Nf) if Nf > 0 else 1.0
    mprod = 1.0
    for m0 in masses_2GeV:
        mprod *= (m0 * mrun)
    beta0 = (11.0 / 3.0) * Nc - (2.0 / 3.0) * Nf
    beta1 = (34.0 / 3.0) * Nc**2 - (13.0 / 3.0 * Nc - 1.0 / Nc) * Nf
    gamma0 = 3.0 * (Nc**2 - 1.0) / Nc
    dexp = (beta1 - 4.0 * Nc * beta0 + Nf * gamma0) * a_mu / (4.0 * math.pi)
    pow_lam = beta0 + dexp + Nf - 5.0
    pref = (2.0 * C_MSbar_BN(Nc, Nf) * (4.0 * math.pi / a_mu)**(2 * Nc) * math.exp(-2.0 * math.pi / a_mu)
            * (math.pi * T)**(4.0 - Nf) * (mu / (math.pi * T))**(beta0 + dexp) * mprod)
    def integ(lam):
        if lam <= 0.0:
            return 0.0
        S = (1.0 / 3.0) * lam**2 * (2 * Nc + Nf) - minus12A_BN(lam) * (1.0 + (Nc - Nf) / 6.0)
        return (lam**pow_lam) * math.exp(-S) if S < 300.0 else 0.0
    return pref * integrate.quad(integ, 0.0, 20.0, epsabs=1e-14, epsrel=1e-12)[0]

def chi_DIGA_211_smooth(T, Lambda4, ml_2G, ms_2G, mc_mc, mu_over_piT=1.0, x0=1.0, Nc=3):
    Lambda3 = match_Lambda_down(Lambda4, mc_mc, 4)
    mu = mu_over_piT * math.pi * T
    a3_mu = alpha_s_4loop(mu, Lambda3, 3)
    a4_2G = alpha_s_4loop(2000.0, Lambda4, 4)
    a4_mc = alpha_s_4loop(mc_mc, Lambda4, 4)
    a3_mc = alpha_s_4loop(mc_mc, Lambda3, 3)
    run4_to_mc = run_mass_factor(a4_mc, a4_2G, 4)
    run3_mc_mu = run_mass_factor(a3_mu, a3_mc, 3)
    ml_mu = ml_2G * run4_to_mc * run3_mc_mu
    ms_mu = ms_2G * run4_to_mc * run3_mc_mu
    mu_c = math.hypot(mu, mc_mc)
    mc_mu = mc_mc * run_mass_factor(alpha_s_4loop(mu_c, Lambda4, 4), a4_mc, 4)
    Nf = 3
    beta0 = (11.0 / 3.0) * Nc - (2.0 / 3.0) * Nf
    beta1 = (34.0 / 3.0) * Nc**2 - (13.0 / 3.0 * Nc - 1.0 / Nc) * Nf
    gamma0 = 3.0 * (Nc**2 - 1.0) / Nc
    dexp = (beta1 - 4.0 * Nc * beta0 + Nf * gamma0) * a3_mu / (4.0 * math.pi)
    pow_lam = beta0 + dexp + Nf - 5.0
    pref3 = (2.0 * C_MSbar_BN(Nc, 3) * (4.0 * math.pi / a3_mu)**(2 * Nc) * math.exp(-2.0 * math.pi / a3_mu)
             * (math.pi * T)**(4.0 - Nf) * (mu / (math.pi * T))**(beta0 + dexp) * (ml_mu**2 * ms_mu))
    fDc = f_Debye_fermion(mc_mu / T)
    def integ(lam):
        if lam <= 0.0:
            return 0.0
        Rc = massive_det_ratio(mc_mu * lam / (math.pi * T), x0=x0)
        S = (1.0 / 3.0) * lam**2 * (2 * Nc + 3.0 + fDc) - minus12A_BN(lam) * (1.0 + (Nc - 3.0 - fDc) / 6.0)
        return (lam**pow_lam) * Rc * math.exp(-S) if S < 300.0 else 0.0
    return pref3 * integrate.quad(integ, 0.0, 20.0, epsabs=1e-14, epsrel=1e-12)[0]

# 4A. Benchmark tests: PDG alpha_s(M_Z) and Boccaletti & Nogradi [2001.03383] Sec. 5
LAMBDA4, ELAMBDA4 = 292.0, 16.0
ML_2G, EML_2G = 3.427, 0.051
MS_2G, EMS_2G = 93.44, 0.68
MC_MC, EMC_MC = 1273.0, 5.0

LAMBDA3 = match_Lambda_down(LAMBDA4, MC_MC, 4)
LAMBDA5 = match_Lambda_up(LAMBDA4, 4180.0, 4)
ALPHA_MZ = alpha_s_4loop(91187.6, LAMBDA5, 5)
MC_2G = MC_MC * run_mass_factor(alpha_s_4loop(2000.0, LAMBDA4, 4), alpha_s_4loop(MC_MC, LAMBDA4, 4), 4)

# Benchmark 1: Pure YM (Nf=0, T/Tc=4.1, Tc/Lambda^(0) = 1.26(7)) -> BN20: -13.80(10)(40)
ln_ym = math.log(chi_DIGA_fixed_Nf(4.1, 0, 1.0 / 1.26, [], mu_over_piT=1.0))
# Benchmark 2: Nf=3+1 (T=2000 MeV, Durr ms=95.5 MeV, mc=11.85*ms, Lambda4=292 MeV) -> BN20: +1.15(3)(46)
ln_3p1 = math.log(chi_DIGA_fixed_Nf(2000.0, 4, LAMBDA4, [95.5, 95.5, 95.5, 11.85 * 95.5], mu_over_piT=1.0))
print(f"4A) Perturbative Benchmarks:")
print(f"  4-loop matching: Lambda^(4)=292(16) MeV -> Lambda^(3)={LAMBDA3:.1f} MeV, Lambda^(5)={LAMBDA5:.1f} MeV -> alpha_s(M_Z)={ALPHA_MZ:.4f} (PDG 2024: 0.1180(9))")
print(f"  Running charm mass: mc(mc)=1273 MeV -> mc(2 GeV)={MC_2G:.1f} MeV")
print(f"  BN20 [2001.03383] Nf=0  (T/Tc=4.1):  ln(chi/Tc^4)  = {ln_ym:.2f} (pub: -13.80(10)(40))")
print(f"  BN20 [2001.03383] Nf=3+1 (T=2 GeV):  ln(chi/MeV^4) = {ln_3p1:.2f} (pub: +1.15(03)(46))")
assert abs(ALPHA_MZ - 0.1180) < 0.0005
assert abs(ln_ym - (-13.80)) < 0.06
assert abs(ln_3p1 - 1.15) < 0.10

# 4B. Slope Onset T_slope: WB baT.eps continuum b_cont(T) vs exact 2-loop 2+1+1 DIGA
def b_diga_smooth(T, Lambda4=LAMBDA4, mu_over_piT=1.0, x0=1.0):
    dT = 0.01 * T
    c_p = chi_DIGA_211_smooth(T + dT, Lambda4, ML_2G, MS_2G, MC_MC, mu_over_piT=mu_over_piT, x0=x0)
    c_m = chi_DIGA_211_smooth(T - dT, Lambda4, ML_2G, MS_2G, MC_MC, mu_over_piT=mu_over_piT, x0=x0)
    return -(math.log(c_p) - math.log(c_m)) / math.log((T + dT) / (T - dT))

def b_diga_nf4(T, Lambda4=LAMBDA4, mu_over_piT=1.0):
    dT = 0.01 * T
    mc2 = MC_MC * run_mass_factor(alpha_s_4loop(2000.0, Lambda4, 4), alpha_s_4loop(MC_MC, Lambda4, 4), 4)
    c_p = chi_DIGA_fixed_Nf(T + dT, 4, Lambda4, [ML_2G, ML_2G, MS_2G, mc2], mu_over_piT=mu_over_piT)
    c_m = chi_DIGA_fixed_Nf(T - dT, 4, Lambda4, [ML_2G, ML_2G, MS_2G, mc2], mu_over_piT=mu_over_piT)
    return -(math.log(c_p) - math.log(c_m)) / math.log((T + dT) / (T - dT))

print("\n4B) Low-T Overshoot [WB Table 3] and Continuum Slope b_cont(T) [WB baT.eps] vs Exact 2-Loop 2+1+1 DIGA:")
print("  Local interval slopes b_eff = -d ln chi / d ln T from WB Table 3 (140..350 MeV, chiral-restoration overshoot):")
for idx_lo in range(2, 7):
    T1, l1, _ = WB_TAB3[idx_lo]
    T2, l2, _ = WB_TAB3[idx_lo + 1]
    b_int = -(l2 - l1) * math.log(10.0) / math.log(T2 / T1)
    print(f"    [{T1:3d}, {T2:3d}] MeV (Tm={math.sqrt(T1*T2):5.1f} MeV): b_WB = {b_int:.2f}")
print("\n  Direct continuum slope b_cont(T) [WB baT.eps] vs Exact 2-Loop 2+1+1 DIGA (asymmetric downward scale error):")
print(f"{'T[MeV]':6s} {'T/Tchi':7s} {'b_cont(WB)':14s} {'b_DIGA(sm)':14s} {'b_DIGA(Nf4)':14s} {'pull_sm':8s} {'pull_4':8s}")
Ts_bat = np.array([r[0] for r in WB_BAT_CONT], dtype=float)
bc_bat = np.array([r[1] for r in WB_BAT_CONT], dtype=float)
ec_bat = np.array([r[2] for r in WB_BAT_CONT], dtype=float)
pulls_sm = []
pulls_4 = []
for T, bc, ec in WB_BAT_CONT:
    bs = b_diga_smooth(T)
    b4 = b_diga_nf4(T)
    # Perturbative scale variation mu/piT in [0.5, 2.0] is strongly asymmetric UPWARD near the Landau pole;
    # since b_cont(T) < b_DIGA(T) below 2 GeV, use the exact downward perturbative edge (mu = 2*pi*T) + Lambda4 +/- 16 MeV:
    bs_2pi = b_diga_smooth(T, mu_over_piT=2.0)
    b4_2pi = b_diga_nf4(T, mu_over_piT=2.0)
    ebs_dn_mu = max(0.0, bs - bs_2pi)
    eb4_dn_mu = max(0.0, b4 - b4_2pi)
    ebs_L = 0.5 * abs(b_diga_smooth(T, Lambda4=LAMBDA4 + ELAMBDA4) - b_diga_smooth(T, Lambda4=LAMBDA4 - ELAMBDA4))
    eb4_L = 0.5 * abs(b_diga_nf4(T, Lambda4=LAMBDA4 + ELAMBDA4) - b_diga_nf4(T, Lambda4=LAMBDA4 - ELAMBDA4))
    ebs_dn = math.hypot(ebs_dn_mu, ebs_L)
    eb4_dn = math.hypot(eb4_dn_mu, eb4_L)
    p_s = (bc - bs) / math.hypot(ec, ebs_dn)
    p_4 = (bc - b4) / math.hypot(ec, eb4_dn)
    pulls_sm.append(p_s)
    pulls_4.append(p_4)
    if T in [300, 350, 400, 500, 600, 700, 800, 1000, 1200, 1600, 2000, 2500, 3000]:
        print(f"{T:6d} {T/T_CHI:7.2f} {bc:5.3f}+/-{ec:5.3f}  {bs:5.3f}(-{ebs_dn:5.3f}) {b4:5.3f}(-{eb4_dn:5.3f}) {p_s:+7.2f}s {p_4:+7.2f}s")

# Interpolate exact 2-sigma, 1-sigma, and central crossing temperatures above the minimum T=500 MeV
mask_hi = Ts_bat >= 500.0
T_slope_2sig_sm = float(np.interp(-2.0, np.array(pulls_sm)[mask_hi], Ts_bat[mask_hi]))
T_slope_1sig_sm = float(np.interp(-1.0, np.array(pulls_sm)[mask_hi], Ts_bat[mask_hi]))
T_slope_0_sm    = float(np.interp( 0.0, np.array(pulls_sm)[mask_hi], Ts_bat[mask_hi]))
T_slope_2sig_4  = float(np.interp(-2.0, np.array(pulls_4)[mask_hi],  Ts_bat[mask_hi]))
T_slope_1sig_4  = float(np.interp(-1.0, np.array(pulls_4)[mask_hi],  Ts_bat[mask_hi]))
T_slope_0_4     = float(np.interp( 0.0, np.array(pulls_4)[mask_hi],  Ts_bat[mask_hi]))
print(f"Slope onset (smooth 2+1+1 DIGA): 2sigma at {T_slope_2sig_sm:.0f} MeV ({T_slope_2sig_sm/T_CHI:.1f} T_chi), 1sigma at {T_slope_1sig_sm:.0f} MeV ({T_slope_1sig_sm/T_CHI:.1f} T_chi), central at {T_slope_0_sm:.0f} MeV ({T_slope_0_sm/T_CHI:.1f} T_chi)")
print(f"Slope onset (fixed Nf=4 DIGA):   2sigma at {T_slope_2sig_4:.0f} MeV ({T_slope_2sig_4/T_CHI:.1f} T_chi), 1sigma at {T_slope_1sig_4:.0f} MeV ({T_slope_1sig_4/T_CHI:.1f} T_chi), central at {T_slope_0_4:.0f} MeV ({T_slope_0_4/T_CHI:.1f} T_chi)")
assert min(pulls_sm) < -2.2 and 650.0 < T_slope_2sig_sm < 850.0 and 1000.0 < T_slope_1sig_sm < 1300.0

# 4C. Normalization ratio K(T) = chi_WB(T) / chi_DIGA(T) from T = 290 to 3000 MeV
print("\n4C) Continuum Normalization Ratio K(T) = chi_WB(z=1, 2+1+1) / chi_DIGA(2-loop):")
print(f"{'T[MeV]':6s} {'WB^1/4[MeV]':13s} {'DIGAs^1/4':10s} {'DIGA4^1/4':10s} {'K_sm':7s} {'K_Nf4':7s} {'elnK(lat/Lam/mu/tot)':24s} {'sig(K>1)':9s}")
K_results = {}
for T, l10, el10 in WB_TAB3:
    if T < 290:
        continue
    chi_wb, echi_wb = wb_to_211_z1(T, l10, el10)
    cs = chi_DIGA_211_smooth(T, LAMBDA4, ML_2G, MS_2G, MC_MC, mu_over_piT=1.0)
    c4 = chi_DIGA_fixed_Nf(T, 4, LAMBDA4, [ML_2G, ML_2G, MS_2G, MC_2G], mu_over_piT=1.0)
    cs_s2 = chi_DIGA_211_smooth(T, LAMBDA4, ML_2G, MS_2G, MC_MC, mu_over_piT=2.0)
    try:
        cs_s1 = chi_DIGA_211_smooth(T, LAMBDA4, ML_2G, MS_2G, MC_MC, mu_over_piT=0.5)
        eln_mu = 0.5 * abs(math.log(cs_s2) - math.log(cs_s1))
    except ValueError:
        eln_mu = abs(math.log(cs_s2) - math.log(cs))
    cs_L1 = chi_DIGA_211_smooth(T, LAMBDA4 - ELAMBDA4, ML_2G, MS_2G, MC_MC, mu_over_piT=1.0)
    cs_L2 = chi_DIGA_211_smooth(T, LAMBDA4 + ELAMBDA4, ML_2G, MS_2G, MC_MC, mu_over_piT=1.0)
    eln_lat = echi_wb / chi_wb
    eln_Lam = 0.5 * abs(math.log(cs_L2) - math.log(cs_L1))
    eln_m   = math.hypot(2.0 * EML_2G / ML_2G, EMS_2G / MS_2G)
    eln_K   = math.sqrt(eln_lat**2 + eln_Lam**2 + eln_mu**2 + eln_m**2)
    K_s = chi_wb / cs
    K_4 = chi_wb / c4
    sig_K = math.log(K_s) / eln_K
    K_results[T] = (K_s, K_4, eln_K, sig_K)
    if T in [290, 350, 500, 720, 1000, 1500, 2100, 3000]:
        print(f"{T:6d} {chi_wb**0.25:5.2f}+/-{0.25*chi_wb**0.25*eln_lat:4.2f}  {cs**0.25:10.2f} {c4**0.25:10.2f} {K_s:7.1f} {K_4:7.1f} {eln_lat:.2f}/{eln_Lam:.2f}/{eln_mu:.2f}/{eln_K:.2f}      {sig_K:+7.2f}s")

# Sensitivity check to smooth charm transition scale x0 in [0.5, 2.0] at T = 500, 1000, 3000 MeV
print("\nCharm threshold interpolation sensitivity (x0 in [0.5, 2.0]) on chi_DIGA_smooth:")
for T_chk in [500, 1000, 3000]:
    c_mid = chi_DIGA_211_smooth(T_chk, LAMBDA4, ML_2G, MS_2G, MC_MC, x0=1.0)
    c_lo  = chi_DIGA_211_smooth(T_chk, LAMBDA4, ML_2G, MS_2G, MC_MC, x0=0.5)
    c_hi  = chi_DIGA_211_smooth(T_chk, LAMBDA4, ML_2G, MS_2G, MC_MC, x0=2.0)
    rel_spread = 0.5 * abs(math.log(c_hi) - math.log(c_lo))
    print(f"  T={T_chk:4d} MeV: max |Delta ln chi| across x0 in [0.5, 2.0] = {rel_spread:.3f} (vs total elnK = {K_results[T_chk][2]:.2f})")
    assert rel_spread < 0.08
assert K_results[3000][3] > 3.0  # > 3sigma above K=1 at T = 3.0 GeV!

# 4D. Cross-collaboration continuum synthesis at T = 300, 365, 430, 500, 570 MeV
def fit_powerlaw_chi14(pts, T_min=0):
    sub = [p for p in pts if p[0] >= T_min]
    lnT = np.array([math.log(p[0]) for p in sub])
    lny = np.array([math.log(p[1]) for p in sub])
    sig = np.array([p[2] / p[1] for p in sub])
    w = 1.0 / sig**2
    X = np.vstack([np.ones_like(lnT), -lnT]).T
    cov = np.linalg.inv(X.T @ (w[:, None] * X))
    beta = cov @ (X.T @ (w * lny))
    c2 = float(np.sum(w * (lny - X @ beta)**2))
    return 4.0 * float(beta[1]), 4.0 * math.sqrt(float(cov[1, 1])), c2, len(sub) - 2

b_sp, eb_sp, c2_sp, dof_sp = fit_powerlaw_chi14(PISA_SP, T_min=300)
b_gl, eb_gl, c2_gl, dof_gl = fit_powerlaw_chi14(PISA_GLUO, T_min=300)
b_hot_all = -4.0 * math.log(HOTQCD_CONT_ALL[500][0] / HOTQCD_CONT_ALL[290][0]) / math.log(500.0 / 290.0)
scale_hot_phys = math.sqrt(20.0 / (MS_2G / ML_2G))  # rescale m_l/m_s = 1/20 -> physical 1/27.27

print(f"\n4D) Cross-Collaboration Continuum Comparison (T = 300..570 MeV):")
print(f"  Slopes: Pisa SP (300-570) b = {b_sp:.2f}+/-{eb_sp:.2f}, Pisa gluo b = {b_gl:.2f}+/-{eb_gl:.2f}, HotQCD cont_all (290-500) b = {b_hot_all:.2f}")
print(f"{'T[MeV]':6s} {'WB16(2+1+1)':13s} {'HotQCD(phys*)':14s} {'Pisa-SP(2+1)':13s} {'Kotov25(ferm)':14s} {'DIGA3^1/4':10s} {'DIGA4^1/4':10s} {'K_WB(4)':8s} {'K_Pisa(3)':9s}")
cwb14_arr = (CHI_WB_FM4_ARR**0.25) * HBARC
ewb14_arr = 0.25 * cwb14_arr * ECHI_WB_REL_ARR
pisa_sp_d = {t: (v, e) for t, v, e in PISA_SP}
for T in [300, 365, 430, 500, 570]:
    wv = math.exp(float(np.interp(math.log(T), np.log(TS_WB), np.log(cwb14_arr))))
    we = float(np.interp(math.log(T), np.log(TS_WB), ewb14_arr))
    h_str = f"{HOTQCD_CONT_ALL[T][0]*scale_hot_phys:5.2f}+/-{HOTQCD_CONT_ALL[T][1]*scale_hot_phys:4.2f}" if T in HOTQCD_CONT_ALL else "     ---      "
    sp_str = f"{pisa_sp_d[T][0]:5.1f}+/-{pisa_sp_d[T][1]:4.1f}" if T in pisa_sp_d else "     ---     "
    kt_str = f"{KLT_CONT_FERM[T][0]:5.2f}+/-{KLT_CONT_FERM[T][1]:4.2f}"
    d3 = chi_DIGA_fixed_Nf(T, 3, LAMBDA3, [ML_2G, ML_2G, MS_2G])**0.25
    d4 = chi_DIGA_fixed_Nf(T, 4, LAMBDA4, [ML_2G, ML_2G, MS_2G, MC_2G])**0.25
    print(f"{T:6d} {wv:5.2f}+/-{we:4.2f}   {h_str:14s} {sp_str:13s} {kt_str:14s} {d3:10.2f} {d4:10.2f} {(wv/d4)**4:8.1f} {(pisa_sp_d[T][0]/d3)**4 if T in pisa_sp_d else float('nan'):9.1f}")

# Check consistency between WB16 and Bonanno PTBC 2024 at 570 MeV, and WB16 vs HotQCD(phys*) at 500 MeV
wv_570 = math.exp(float(np.interp(math.log(570.0), np.log(TS_WB), np.log(cwb14_arr))))
we_570 = float(np.interp(math.log(570.0), np.log(TS_WB), ewb14_arr))
wv_500 = math.exp(float(np.interp(math.log(500.0), np.log(TS_WB), np.log(cwb14_arr))))
we_500 = float(np.interp(math.log(500.0), np.log(TS_WB), ewb14_arr))
h_500, eh_500 = HOTQCD_CONT_ALL[500][0] * scale_hot_phys, HOTQCD_CONT_ALL[500][1] * scale_hot_phys
z_wb_ptbc = abs(wv_570 - 6.2) / math.hypot(we_570, 1.2)
z_wb_hot  = abs(wv_500 - h_500) / math.hypot(we_500, eh_500)
d4_570 = chi_DIGA_fixed_Nf(570.0, 4, LAMBDA4, [ML_2G, ML_2G, MS_2G, MC_2G])**0.25
z_klt_diga_570 = (KLT_CONT_FERM[570][0] - d4_570) / KLT_CONT_FERM[570][1]
print(f"  Agreement checks: WB16 vs PTBC24 at 570 MeV = {z_wb_ptbc:.2f}sigma; WB16 vs HotQCD(phys*) at 500 MeV = {z_wb_hot:.2f}sigma")
print(f"  Kotov25 outlier check at 570 MeV: {KLT_CONT_FERM[570][0]:.2f}({KLT_CONT_FERM[570][1]:.2f}) vs DIGA4 {d4_570:.2f} MeV ({z_klt_diga_570:+.1f}sigma, K={(KLT_CONT_FERM[570][0]/d4_570)**4:.2f})")
assert z_wb_ptbc < 1.0 and z_wb_hot < 0.5

# 4E. RG-scaling convergence brackets for T_norm (K <= 2) in pure 2+1+1 (Nf=4) QCD
alpha_3GeV_nf4 = alpha_s_4loop(math.pi * 3000.0, LAMBDA4, 4)
K4_3GeV = K_results[3000][1]
lnK4_3GeV = math.log(K4_3GeV)
elnK_3GeV = K_results[3000][2]

def alpha_to_T_GeV_nf4(atarg):
    b0, b1, b2, b3 = beta_coeffs(4)
    a = atarg / math.pi
    def f(x):
        poly = b0 + b1 * x + b2 * x**2 + b3 * x**3
        num = (b1**2 - b0 * b2) + (b1 * b2 - b0 * b3) * x + b1 * b3 * x**2
        return num / (b0**2 * poly)
    val = integrate.quad(f, 0.0, a, epsabs=1e-13, epsrel=1e-12)[0]
    L = 1.0 / (b0 * a) + (b1 / b0**2) * math.log(b0 * a) - val
    return (LAMBDA4 * math.exp(0.5 * L) / math.pi) / 1000.0

print(f"\n4E) RG-Scaling Convergence Bracket for T_norm (K <= 2) in 2+1+1 (Nf=4) QCD:")
print(f"  Anchor at T0 = 3.0 GeV: alpha_s^(4)(pi*T0) = {alpha_3GeV_nf4:.4f}, K_Nf4 = {K4_3GeV:.1f} (K_sm = {K_results[3000][0]:.1f}), ln K = {lnK4_3GeV:.2f} +/- {elnK_3GeV:.2f}")
for lbl, p_rg in [("O(alpha_s^2)     [optimistic]", 2.0), ("O(alpha_s)       [generic 2-loop]", 1.0), ("O(sqrt(alpha_s)) [Debye/plasmon]", 0.5)]:
    a_cen = alpha_3GeV_nf4 * (math.log(2.0) / lnK4_3GeV)**(1.0 / p_rg)
    a_1lo = alpha_3GeV_nf4 * (math.log(2.0) / (lnK4_3GeV - elnK_3GeV))**(1.0 / p_rg)
    T_cen = alpha_to_T_GeV_nf4(a_cen)
    T_1lo = alpha_to_T_GeV_nf4(a_1lo)
    print(f"  {lbl:36s}: alpha_targ = {a_cen:.4f} -> T_norm ~ {T_cen:.2e} GeV  (1sigma lower: {T_1lo:.2e} GeV)")
    assert T_1lo > 30.0


# ==============================================================================
# SECTION 5: FINAL ONSET HIERARCHY ASSERTIONS & SUMMARY
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 5: VERIFIED SCALE HIERARCHY (STRICT SEPARATION OF ONSETS)")
print("=" * 80)
print(f"  T_chi   = 157.5 +/- 1.5 MeV  (1.00 T_chi)  [chiral susceptibility peak]")
print(f"  T_mass  = 210 - 300 MeV      (1.3 - 1.9 T_chi)  [C_top = d ln chi / d ln m_l -> 2]")
print(f"  T_b2    = 240 - 350 MeV      (1.5 - 2.2 T_chi)  [b2 -> -1/12; ruled out >4sigma for T<=215 MeV; multicanonical confirmed at 430 MeV]")
print(f"  T_slope = 700 - 1500 MeV     (4.4 - 9.5 T_chi)  [b_cont(T) enters 2sigma at {T_slope_2sig_sm:.0f} MeV, 1sigma at {T_slope_1sig_sm:.0f} MeV, central at {T_slope_0_sm:.0f} MeV]")
print(f"  T_norm  > 3000 MeV           (> 19 T_chi)       [K(3 GeV) = 14.6-15.3 (+3.2sigma); RG bracket ~ 10^2 - 10^5 GeV]")
print(f"  Below T_chi: NEITHER ideal-gas theta-shape (b2 = {b2_nlo_m:.4f}({b2_nlo_e:.4f}) at T=0; -0.0263 at 140 MeV) NOR semiclassical DIGA holds.")

# Final ordering assertion
assert T_CHI < 210.0 < 240.0 < T_slope_2sig_sm < T_slope_1sig_sm < 3000.0
elapsed = time.perf_counter() - T_START
print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
