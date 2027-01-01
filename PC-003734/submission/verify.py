#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-003734 (PC-3734):
"Onset of dilute-instanton-gas behavior in physical-mass thermal QCD"

Uses ONLY Python 3 standard library + numpy + scipy (no network, no external file I/O).
Reproduces every analytical identity, published benchmark, statistical test, explicit
onset criterion, endpoint, propagated uncertainty, and table reported in SOLUTION.md.
Zero hard-coded summary onset windows: every reported scale and error bar is computed
programmatically from the embedded datasets and stated mathematical criteria.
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

print("=" * 84)
print("PC-003734 VERIFICATION SUITE — DILUTE-INSTANTON-GAS ONSET IN 2+1+1 THERMAL QCD")
print("=" * 84)

# ==============================================================================
# EMBEDDED VERIFIED PUBLISHED LATTICE QCD TABLES & PDG/FLAG/CHPT INPUTS
# ==============================================================================

# 1. Wuppertal-Budapest 2016 [arXiv:1606.07494, som_ana.tex Table 3]:
#    (T [MeV], log10(chi [fm^-4]), err_log10) — includes isospin factor 0.88 and
#    bottom-quark shift (+1/3 to b averaged across thresholds T_b = 1.0, 1.5, 2.0 GeV).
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
# WB 2016 som_zero.tex quark mass ratio 1/R = m_s / m_ud:
WB_R_INV = 27.63

# WB 2016 continuum slope b_cont(T) = -d ln chi / d ln T for pure 4-flavor (3+1 / 2+1+1,
# no bottom quark) extracted from vector gnuplot EPS figs/baT/baT.eps (Plot #1, 136 nodes,
# calibration residual <= 0.0008 in b and <= 0.02% in T; SB arrow at 25/3 = 8.333):
WB_BAT_CONT = [
    ( 300, 7.815, 0.371), ( 350, 7.605, 0.322), ( 400, 7.500, 0.304),
    ( 450, 7.459, 0.296), ( 500, 7.450, 0.291), ( 550, 7.462, 0.291),
    ( 600, 7.484, 0.294), ( 700, 7.546, 0.301), ( 800, 7.612, 0.310),
    ( 900, 7.678, 0.320), (1000, 7.740, 0.329), (1200, 7.845, 0.347),
    (1400, 7.932, 0.363), (1600, 8.003, 0.377), (1800, 8.063, 0.389),
    (2000, 8.112, 0.401), (2500, 8.208, 0.423), (3000, 8.275, 0.438),
]

# WB 2016 direct continuum n_f = 3+1 (m_ud = m_s) susceptibility extracted from vector EPS
# figs/chi3/chi3.eps (Plot #7 standard for T<=180 MeV, Plot #8 reweighted for T=200..500 MeV;
# y-axis tick fit residual <= 0.001 dex). Tuple: (T [MeV], log10(chi_3+1 [fm^-4]), err_log10).
WB_CHI3_CONT = [
    (100.0, -0.097, 0.044),  # Plot #7 standard
    (150.0, -0.136, 0.064),  # Plot #7 standard
    (160.0, -0.285, 0.144),  # Plot #7 standard
    (170.0, -0.271, 0.105),  # Plot #7 standard
    (180.0, -0.241, 0.104),  # Plot #7 standard
    (200.0, -0.254, 0.122),  # Plot #8 reweight
    (250.0, -0.710, 0.068),  # Plot #8 reweight
    (300.0, -1.240, 0.057),  # Plot #8 reweight
]

# WB 2016 som_ov.tex Table 1: overlap fixed-sector chiral condensate difference
# (1/2) * m_ud * <pbp_ud>_{1-0} at T = 300 MeV (lowest simulated temperature in Table 1),
# m_ud/m_s scan on 12^3 x 6 (beta=3.99, m_s=0.0690) and N_t/N_s checks at m_ud=m_s:
WB_OVERLAP_300 = [
    ("12x6, m_ud/m_s=1.00", 1.00, 0.01),
    ("12x6, m_ud/m_s=0.67", 0.99, 0.01),
    ("12x6, m_ud/m_s=0.25", 1.00, 0.01),
    ("12x6, m_ud/m_s=0.10", 1.00, 0.01),
    ("16x8, m_ud/m_s=1.00", 1.02, 0.02),
    ("20x10, m_ud/m_s=1.00", 1.00, 0.01),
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

def echi_wb_rel(T):
    return float(np.interp(math.log(T), np.log(TS_WB), ECHI_WB_REL_ARR))

# 2. Kotov, Lombardo & Trunin 2025 [arXiv:2502.15407]:
#    All 27 finite-T points across B48, B64, C80, D96 extracted from matplotlib PDF
#    vector streams (Z_pi_tau_3.pdf, chi3_tau_3_rounded.pdf, b2_3_tau_3_rounded_n.pdf).
#    Tuple: (Nt, T[MeV], chi^(1/4), e_chi14, Z_pi, e_Zpi, b2, e_b2).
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
# Vector-extracted fermionic continuum band from 2502.15407 figures/chi_final.pdf:
KLT_CONT_FERM = {
    300: (16.30, 2.49),
    365: ( 4.58, 1.25),
    430: ( 5.06, 0.87),
    500: ( 3.63, 1.04),
    570: ( 2.42, 0.21),
}

# 3. Bonati et al. 2016 [arXiv:1512.06746, Table 2] (Ns=48, Nf=2+1, m_pi=135 MeV, Tc_ref=155 MeV):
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
# Bonati et al. 2018 [arXiv:1807.07954] continuum multicanonical verification temperature:
T_B2_CONT_MULTICAN = 430.0  # MeV (-12*b2 = 1.0006(10) linear-a^2, 0.9997(3) const; Z_2/Z_0 ~ V_4^2)

# 4. Ding et al. 2026 [arXiv:2611.09150] (Nf=2+1 HISQ, m_l = m_s/10, m_pi = 220.61(6) MeV, T_pc ~ 170 MeV):
#    Fixed spacing a ~ 0.117 fm (32^3 x Nt), extracted from figures/ctop.pdf (verified vs
#    published A4*H^2/A2 = +1.9(1.8)% at 210.8 MeV and -0.4(0.6)% at 280.9 MeV):
DING26_TPC = 170.0
DING26_MPI = 220.61
DING26_H_RATIO = 0.10
DING26_A0117 = [
    ( 70.2, 0.9802, 0.0206),
    ( 93.6, 0.9894, 0.0260),
    (105.3, 1.0118, 0.0113),
    (120.4, 1.0586, 0.0213),
    (140.4, 1.1395, 0.0283),
    (168.5, 1.5025, 0.0281),
    (210.8, 2.0380, 0.0343),
    (280.9, 1.9918, 0.0117),
]
# Single continuum-extrapolated point at T = 210.8 MeV (Nt=8,10,12; text Sec. IV):
DING26_CONT_T = 210.8
DING26_CONT_CTOP = (1.81, 0.10)
DING26_CONT_CHI_FM4 = (0.00833, 0.00054)

# 5. HotQCD 2016 [arXiv:1606.03145, data_to_arxiv/cont_all] (Nf=2+1 HISQ, m_l/m_s = 1/20, m_pi~160 MeV):
HOTQCD_CONT_ALL = {
    290: (27.57418, 2.79419),
    300: (25.54399, 2.73374),
    350: (18.12777, 2.52996),
    365: (16.53341, 2.46730),
    420: (12.19831, 2.21608),
    430: (11.59855, 2.16925),
    500: ( 8.42706, 1.85683),
}

# 6. Athenodorou et al. 2022 [arXiv:2208.08921v2, JHEP 10 (2022) 197, Table 2] +
#    Bonanno et al. PTBC 2024 [arXiv:2404.14151, Table 4] (Nf=2+1 2-stout staggered, m_pi~135 MeV):
PISA_SP   = [(230, 49.0, 11.0), (300, 41.0,  8.0), (365, 26.5, 5.5), (430, 15.0, 5.0), (570, 6.2, 1.2)]
PISA_GLUO = [(230, 38.0,  8.0), (300, 32.0, 10.0), (365, 20.0, 7.0), (430, 14.0, 5.0), (570, 6.2, 1.2)]


# ==============================================================================
# SECTION 1: BELOW-T_chi ANALYSIS — CONTROLLED ChPT (T<=140 MeV) & EMPIRICAL GAP
# ==============================================================================
print("\n" + "-" * 84)
print("SECTION 1: BELOW-T_chi ANALYSIS — NLO/NNLO SU(2) ChPT (0-140 MeV) & LATTICE AUDIT")
print("-" * 84)

# Inputs from Gorghetto & Villadoro [1812.01008, Eq. (2.8), Eq. (3.11), Table 4]:
M_PI = 134.9768
F_PI, EF_PI = 92.30, 0.07
H13_L4, EH13_L4 = -0.0049, 0.0012
L7, EL7 = 0.0065, 0.0038
L3BAR, EL3BAR = 2.81, 0.49
L4BAR, EL4BAR = 4.02, 0.25
DELTA2_NNLO, EDELTA2_NNLO = -0.0071, 0.0029
KAPPA = 1.0 / (16.0 * math.pi**2)

def J0(xi):
    if xi > 400.0:
        return 0.0
    def integ(q):
        e = math.sqrt(q * q + xi)
        return 0.0 if e > 700.0 else -q * q * math.log1p(-math.exp(-e)) / (math.pi**2)
    return integrate.quad(integ, 0.0, np.inf, epsabs=1e-13, epsrel=1e-12)[0]

def J1(xi):
    if xi > 400.0:
        return 0.0
    def integ(q):
        e = math.sqrt(q * q + xi)
        return 0.0 if e > 700.0 else q * q / (2.0 * math.pi**2 * e * math.expm1(e))
    return integrate.quad(integ, 0.0, np.inf, epsabs=1e-13, epsrel=1e-12)[0]

def J2(xi):
    if xi > 400.0:
        return 0.0
    def integ(q):
        e = math.sqrt(q * q + xi)
        if e > 300.0:
            return 0.0
        em = math.exp(-e)
        d = 1.0 - em
        return q * q * (em / (e**3 * d) + em / (e**2 * d**2)) / (4.0 * math.pi**2)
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

# Isospin-symmetric (z=1, alpha_em=0) T=0 and finite-T Monte Carlo LEC error propagation
N_CHPT = 50000
h_s = RNG.normal(H13_L4, EH13_L4, N_CHPT)
l7_s = RNG.normal(L7, EL7, N_CHPT)
l3_s = RNG.normal(L3BAR, EL3BAR, N_CHPT)
l4_s = RNG.normal(L4BAR, EL4BAR, N_CHPT)
fp_s = RNG.normal(F_PI, EF_PI, N_CHPT)
d2_s = RNG.normal(DELTA2_NNLO, EDELTA2_NNLO, N_CHPT)
chi_lo_z1, chi_nlo_s, d1_s, b2_lo_z1, b2_nlo_s = chi_b2_T0(1.0, h_s, l7_s, l3_s, l4_s, fp_s)
chi_nnlo_s = (0.25 * M_PI**2 * fp_s**2) * (1.0 + d1_s + d2_s)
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
print(f"  Bare NLO C_top(T=0, z=1) = {ctop0_m:.3f} +/- {ctop0_e:.3f} (vs DIGA = 2.000)")
assert abs(sep_b2_T0) > 45.0

# Finite-T NLO SU(2) ChPT table (0..140 MeV) with propagated LEC uncertainties
# Analytical thermal derivatives of g_th(th, T) = -3/2 T^4 J0(m_pi^2 |cos(th/2)| / T^2):
#   g2(T) = -3/8 m_pi^2 T^2 J1(xi),  g4(T) = +3/32 m_pi^2 T^2 J1(xi) - 9/32 m_pi^4 J2(xi)
_, _, _, _, b2_NLO_cen = chi_b2_T0(1.0)
c2_0, c4_0, c6_0 = derivs_even(lambda th: V_NLO_T(th, 0.0, z=1.0), h=0.05)
assert abs(c2_0**0.25 - chi_nlo_14_m) < 0.01
assert abs(c6_0 / (360.0 * c2_0) - 1.75e-4) < 0.05e-4

print(f"\nFinite-T NLO SU(2) ChPT (z=1, controlled regime T <= 140 MeV):")
print(f"{'T[MeV]':6s} {'T/Tchi':7s} {'d_th':7s} {'chi14[MeV]':10s} {'b2_full(LEC)':16s} {'b2_lin':9s} {'b4_full':11s} {'dV/2chi':8s} {'C_top':13s} {'WB16(z=1)[MeV]':16s}")
chi2_lowT = 0.0
wb_low_dict = {100: WB_TAB3[0], 120: WB_TAB3[1], 140: WB_TAB3[2]}
chpt_results = {}
for T in [0, 80, 100, 120, 140]:
    c2, c4, c6 = derivs_even(lambda th: V_NLO_T(th, T, z=1.0), h=0.05)
    b2_full = c4 / (12.0 * c2)
    b4_full = c6 / (360.0 * c2)
    if T == 0:
        dth = 0.0
        b2_lin = b2_NLO_cen
        b2_e = b2_nlo_e
        ctop_m, ctop_e = ctop0_m, ctop0_e
    else:
        xi = (M_PI / T)**2
        j1, j2 = J1(xi), J2(xi)
        dth = 1.5 * (T / F_PI)**2 * j1
        g2_an = -0.375 * M_PI**2 * T**2 * j1
        g4_an = (3.0 / 32.0) * M_PI**2 * T**2 * j1 - (9.0 / 32.0) * M_PI**4 * j2
        # Verify analytical thermal derivatives against numerical finite differences
        g2_num, g4_num, _ = derivs_even(lambda th: -1.5 * T**4 * J0((M_PI**2 / T**2) * abs(math.cos(th / 2.0))), h=0.05)
        assert abs(g2_an - g2_num) / abs(g2_an) < 1e-6
        assert abs(g4_an - g4_num) / abs(g4_an) < 1e-5
        c4_0_s = 12.0 * chi_nlo_s * b2_nlo_s
        b2_T_s = (c4_0_s + g4_an) / (12.0 * (chi_nlo_s + g2_an))
        b2_e = float(np.std(b2_T_s))
        b2_lin = b2_NLO_cen * (1.0 + 4.5 * (M_PI / F_PI)**2 * j2)
        rat_s = 1.0 - 1.5 * (T / fp_s)**2 * j1
        ctop_T_s = ctop0_s + (1.5 * (M_PI / fp_s)**2 * j2) / rat_s
        ctop_m, ctop_e = float(np.mean(ctop_T_s)), float(np.std(ctop_T_s))
    bar_rat = (V_NLO_T(math.pi, T, z=1.0) - V_NLO_T(0.0, T, z=1.0)) / (2.0 * c2)
    chpt_results[T] = (c2**0.25, b2_full, b2_e, b2_lin, b4_full, bar_rat, ctop_m, ctop_e, dth)
    wb_str = ""
    if T in wb_low_dict:
        c_wb, ec_wb = wb_to_211_z1(*wb_low_dict[T])
        c14_wb = c_wb**0.25
        e14_wb = 0.25 * c14_wb * (ec_wb / c_wb)
        chi2_lowT += ((c2**0.25 - c14_wb) / e14_wb)**2
        wb_str = f"{c14_wb:5.2f} +/- {e14_wb:4.2f}"
    print(f"{T:6d} {T/T_CHI:7.3f} {dth:7.4f} {c2**0.25:10.2f} {b2_full:+.4f}+/-{b2_e:.4f} {b2_lin:+9.4f} {b4_full:+11.2e} {bar_rat:8.3f} {ctop_m:.3f}+/-{ctop_e:.3f} {wb_str:16s}")

p_lowT = 1.0 - chi2_dist.cdf(chi2_lowT, 3)
sep_b2_140 = (chpt_results[140][1] - (-1.0 / 12.0)) / chpt_results[140][2]
dth_157 = 1.5 * (T_CHI / F_PI)**2 * J1((M_PI / T_CHI)**2)
print(f"ChPT vs WB16(z=1) across T = 100, 120, 140 MeV: chi2 = {chi2_lowT:.2f} / 3 dof (p = {p_lowT:.3f})")
print(f"At T=140 MeV (0.89 T_chi): b2_full = {chpt_results[140][1]:.4f} +/- {chpt_results[140][2]:.4f} ({sep_b2_140:+.1f}sigma from -1/12); delta_th = {chpt_results[140][8]:.3f} -> {dth_157:.3f} at T_chi={T_CHI} MeV (heavy hadron resonances proliferate above ~140 MeV).")
assert chi2_lowT < 2.0 and sep_b2_140 > 40.0

# Below-T_chi & straddling-T_chi direct lattice audits (Request 3):
# (a) WB16 local slope across [140, 170] MeV (straddling T_chi)
T1_s, l1_s, e1_s = WB_TAB3[2]  # 140 MeV
T2_s, l2_s, e2_s = WB_TAB3[3]  # 170 MeV
b_140_170 = -(l2_s - l1_s) * math.log(10.0) / math.log(T2_s / T1_s)
eb_140_170 = math.hypot(e1_s, e2_s) * math.log(10.0) / math.log(T2_s / T1_s)

# (b) Physical-mass lattice b2 measurements below T_chi [1512.06746 Table 2]:
b2_below_rows = []
for r in BONATI16_TAB2:
    Tp = HBARC / (r[0] * r[1])
    if Tp < T_CHI:
        b2_below_rows.append((Tp, r[1], r[2], r[7], r[8]))
wt_bel = np.array([1.0 / x[4]**2 for x in b2_below_rows])
vl_bel = np.array([x[3] for x in b2_below_rows])
b2_bel_m = float(np.sum(wt_bel * vl_bel) / np.sum(wt_bel))
b2_bel_e = 1.0 / math.sqrt(float(np.sum(wt_bel)))
z_bel_diga = (b2_bel_m + 1.0 / 12.0) / b2_bel_e
z_bel_chpt = (b2_bel_m - chpt_results[120][1]) / b2_bel_e

# Confirm Kotov 2025 [2502.15407] has zero b2 measurements below T_chi
klt_below_b2 = [r for _, (_, _, rows) in KLT_DATA.items() for r in rows if r[1] < T_CHI and r[6] is not None]
assert len(klt_below_b2) == 0

print(f"\nDirect Lattice Audit Below / Across T_chi = {T_CHI:.1f} +/- {ET_CHI:.1f} MeV:")
print(f"  WB16 continuum chi_top local slope [140, 170] MeV: b_eff = {b_140_170:.2f} +/- {eb_140_170:.2f} (vs DIGA ~ 8.2)")
for Tp, a, ttc, b2v, eb2v in sorted(b2_below_rows):
    print(f"  Bonati16 [1512.06746] T={Tp:5.1f} MeV (a={a:.4f} fm, T/Tc={ttc:.3f}): b2 = {b2v:+.3f} +/- {eb2v:.3f} (z vs -1/12 = {(b2v+1/12)/eb2v:+.2f}s)")
print(f"  Combined lattice b2(T < T_chi, n={len(b2_below_rows)}): {b2_bel_m:+.4f} +/- {b2_bel_e:.4f} (z vs -1/12 = {z_bel_diga:+.2f}s, z vs ChPT = {z_bel_chpt:+.2f}s) -> CANNOT exclude -1/12!")
print(f"  Kotov25 [2502.15407] b2 measurements below T_chi: n = {len(klt_below_b2)} (lowest reported b2 is at T >= 173 MeV).")
assert abs(z_bel_diga) < 1.0


# ==============================================================================
# SECTION 2: RESOLUTION OF KOTOV ET AL. (2502.15407) T ~ 300 MeV THRESHOLD
# ==============================================================================
print("\n" + "-" * 84)
print("SECTION 2: FINITE-VOLUME RESOLUTION OF KOTOV ET AL. (2502.15407) T ~ 300 MeV THRESHOLD")
print("-" * 84)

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

lam_b48_413 = (48**3 * 6) * (52.05 / 2478.60)**4
lam_b64_413 = (64**3 * 6) * (49.74 / 2478.60)**4
lam_b48_310 = (48**3 * 8) * (84.59 / 2478.60)**4
lam_b64_310 = (64**3 * 8) * (80.32 / 2478.60)**4
z_b64_413_diga = math.exp(-2.0 * lam_b64_413)
z_b64_413_harm = math.exp(-2.0 * lam_b64_413 * (1.0 + 4.0 * (-0.1209 + 1.0 / 12.0)))
print(f"\nDirect fixed-a volume scaling B48 (Ls=3.82 fm) -> B64 (Ls=5.09 fm, V64/V48 = {(64/48)**3:.4f}):")
print(f"  T=309.8 MeV (Nt=8): B48 Z_obs=+0.0876(245) vs exp(-2*{lam_b48_310:.3f})={math.exp(-2*lam_b48_310):.4f} | B64 Z_obs=+0.0040(314) vs exp(-2*{lam_b64_310:.3f})={math.exp(-2*lam_b64_310):.4f}")
print(f"  T=413.1 MeV (Nt=6): B48 Z_obs=0.7589(268) vs exp(-2*{lam_b48_413:.3f})={math.exp(-2*lam_b48_413):.4f} | B64 Z_obs=0.6544(157) vs DIGA={z_b64_413_diga:.4f}, harmonic-b2={z_b64_413_harm:.4f}")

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

print("\nSign/overlap breakdown angle theta_noise = arccos(1 - ln(1/sigma_MC)/lam) on D96:")
for Nt, T, c14, ec14, zobs, ezobs, b2, eb2 in KLT_DATA["D96"][2]:
    lam = (96**3 * Nt) * (c14 / 3466.60)**4
    arg = 1.0 - math.log(1.0 / ezobs) / lam
    th_1sig = math.acos(arg) if -1.0 <= arg <= 1.0 else math.pi
    print(f"  T={T:6.2f} MeV (lam={lam:6.2f}, sig_MC={ezobs:.4f}): theta_noise = {th_1sig:.2f} rad  (Z_true(pi) = {math.exp(-2*lam):.4f})")


# ==============================================================================
# SECTION 3: INTEGER-Q THEOREMS, SKELLAM SAMPLING & EXPLICIT b2(T) ONSET CRITERIA
# ==============================================================================
print("\n" + "-" * 84)
print("SECTION 3: INTEGER-Q CEILING, SKELLAM SAMPLING THEOREMS & EXPLICIT b2(T) CRITERIA")
print("-" * 84)

# 3A. Universal ceiling & small-lambda expansion on Leutwyler-Smilga SU(2) ChPT (z=1)
print("3A) Leutwyler-Smilga SU(2) ChPT (z=1, infinite-V b2 = -1/48 = -0.020833):")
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

# 3B. Skellam plug-in estimator Var(b2_hat) and O(1/N) bias verification
print("\n3B) Skellam plug-in estimator Var(b2_hat) and O(1/N) bias verification:")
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

# 3C. Bonati et al. (1512.06746) Table 2 Row 18 ceiling & jackknife undercoverage test
Nt18, a18, ttc18, chia4_18, echia4_18, _, _, b2_18, eb2_18 = BONATI16_TAB2[-1]
lam18 = 48**3 * Nt18 * chia4_18
Neff18 = (1.0 + 2.0 * lam18) / (lam18 * (echia4_18 / chia4_18)**2)
p_ge2_18 = 1.0 - math.exp(-lam18) * (float(iv(0, lam18)) + 2.0 * float(iv(1, lam18)))
EN2_18 = Neff18 * p_ge2_18
P_zero2_18 = math.exp(-EN2_18)
b2_ceil18 = -1.0 / 12.0 + lam18 / 4.0
eb2_ceil18 = (lam18 * (echia4_18 / chia4_18)) / 4.0
print(f"\n3C) Bonati 2016 Table 2 Row 18 (a=0.0572 fm, Nt=6, T={HBARC/(Nt18*a18):.1f} MeV, T/Tc={ttc18:.3f}):")
print(f"  lam = {lam18:.4f}, N_eff = {Neff18:.0f}, E[N_|Q|>=2] = {EN2_18:.2f}, P(N_|Q|>=2 = 0) = {100*P_zero2_18:.1f}%")
print(f"  Zero-|Q|>=2 ceiling: b2_max = {b2_ceil18:.5f} +/- {eb2_ceil18:.5f}  (Published: {b2_18:.4f} +/- {eb2_18:.4f})")
assert abs(b2_ceil18 - b2_18) < 1e-4 and abs(eb2_ceil18 - eb2_18) < 2e-5

N_jk_trials = 2000
N_jk_samp = int(round(Neff18))
Q_jk = RNG.poisson(lam18 / 2.0, size=(N_jk_trials, N_jk_samp)) - RNG.poisson(lam18 / 2.0, size=(N_jk_trials, N_jk_samp))
S2 = np.sum(Q_jk**2, axis=1)
S4 = np.sum(Q_jk**4, axis=1)
valid_jk = S2 > 1
S2_v, S4_v, Q_v = S2[valid_jk], S4[valid_jk], Q_jk[valid_jk]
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

# 3D. Fisher combined p-value sensitivity on Bonati 2016 a=0.0572 fm
fine_rows = [r for r in BONATI16_TAB2 if abs(r[1] - 0.0572) < 1e-4]
print("\n3D) Finite-N_eff Skellam null test on Bonati 2016 a = 0.0572 fm (T = 215.6..575.0 MeV):")
fisher_p_1x = {}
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
    for lbl, sl in [("all 6 (T>=216 MeV)", slice(0, 6)), ("last 5 (T>=246 MeV)", slice(1, 6))]:
        ps = pvals[sl]
        stat = -2.0 * sum(math.log(max(p, 1e-12)) for p in ps)
        pf = 1.0 - chi2_dist.cdf(stat, 2 * len(ps))
        if mult == 1.0:
            fisher_p_1x[lbl] = pf
        print(f"  {mult:.0f}x N_eff, {lbl:20s}: p_indiv={[round(p, 3) for p in ps]} -> Fisher p = {pf:.3f}")
        assert pf > 0.10

# 3E. Well-sampled Bonati 2016 empirical bins using physical T = hbar*c / (Nt * a)
well_rows = []
for r in BONATI16_TAB2:
    Nt, a, ttc, chia4, echia4, rat, erat, b2, eb2 = r
    Tp = HBARC / (Nt * a)
    lam = 48**3 * Nt * chia4
    Neff = (1.0 + 2.0 * lam) / (lam * (echia4 / chia4)**2)
    EN2 = Neff * (1.0 - math.exp(-lam) * (float(iv(0, lam)) + 2.0 * float(iv(1, lam))))
    if lam >= 0.25 and EN2 >= 5.0:
        well_rows.append((Tp, ttc, a, lam, EN2, b2, eb2, r))

print("\n3E) Empirical binning of well-sampled Bonati 2016 points (lam >= 0.25, E[N_|Q|>=2] >= 5):")
bin_stats = {}
for key, lo, hi in [
    ("below_Tchi", 100.0, 157.5),
    ("near_Tchi",  157.5, 190.0),
    ("excl_bin",   190.0, 225.0),
    ("first_cons", 225.0, 260.0),
    ("high_cons",  260.0, 400.0),
    ("all_cons",   225.0, 400.0),
]:
    sub = sorted([w for w in well_rows if lo <= w[0] <= hi], key=lambda x: x[0])
    wt = np.array([1.0 / w[6]**2 for w in sub])
    vl = np.array([w[5] for w in sub])
    mn = float(np.sum(wt * vl) / np.sum(wt))
    er = 1.0 / math.sqrt(float(np.sum(wt)))
    c2 = float(np.sum(wt * (vl - mn)**2))
    pl = (mn + 1.0 / 12.0) / er
    t_lo_act, t_hi_act = sub[0][0], sub[-1][0]
    bin_stats[key] = (t_lo_act, t_hi_act, len(sub), mn, er, c2, pl)
    print(f"  {key:11s} [{t_lo_act:5.1f}..{t_hi_act:5.1f} MeV] (n={len(sub)}): b2 = {mn:+.4f} +/- {er:.4f} (chi2={c2:.2f}/{len(sub)-1}), pull vs -1/12 = {pl:+.2f}sigma")

T_b2_last_excl = bin_stats["excl_bin"][1]      # 215.6 MeV (finest point in +4.06sigma exclusion bin, individually +2.02sigma)
T_b2_first_cons = bin_stats["first_cons"][0]   # 232.6 MeV (first well-sampled consistent point)
assert bin_stats["excl_bin"][6] > 4.0 and abs(bin_stats["first_cons"][6]) < 1.0 and abs(bin_stats["all_cons"][6]) < 0.5

# 3F. Continuum-chi virial re-analysis + explicit tolerance criteria Delta_b2(T) <= eps with MC uncertainties
ws_high = sorted([w for w in well_rows if w[0] >= 190.0], key=lambda x: x[0])
Ts_v = np.array([w[0] for w in ws_high])
ys_v = np.array([w[5] + 1.0 / 12.0 for w in ws_high])
es_v = np.array([w[6] for w in ws_high])
wt_v = 1.0 / es_v**2
xs_pow = np.array([(1.0 / w[1])**2.7 / 8.0 for w in ws_high])
xs_wb  = np.array([(chi_wb_fm4(w[0]) / WB_T0_FM4[0]) / 8.0 for w in ws_high])

d2_pow = float(np.sum(wt_v * xs_pow * ys_v) / np.sum(wt_v * xs_pow**2))
ed2_pow = 1.0 / math.sqrt(float(np.sum(wt_v * xs_pow**2)))
c2_pow = float(np.sum(wt_v * (ys_v - d2_pow * xs_pow)**2))

d2_wb = float(np.sum(wt_v * xs_wb * ys_v) / np.sum(wt_v * xs_wb**2))
ed2_wb = 1.0 / math.sqrt(float(np.sum(wt_v * xs_wb**2)))
c2_wb = float(np.sum(wt_v * (ys_v - d2_wb * xs_wb)**2))
p_vir_wb = 1.0 - chi2_dist.cdf(c2_wb, len(ws_high) - 1)

# Propagate BOTH b2 statistical errors AND WB16 continuum chi(T) errors via Monte Carlo
M_VIR = 5000
vir_mc = {0.10: [], 0.05: [], 0.03: []}
ln_chi_base = np.log(CHI_WB_FM4_ARR)
for _ in range(M_VIR):
    y_m = RNG.normal(ys_v, es_v)
    ln_chi_m = ln_chi_base + RNG.normal(0.0, ECHI_WB_REL_ARR)
    chi_fit_m = np.exp(np.interp(np.log(Ts_v), np.log(TS_WB), ln_chi_m))
    xs_m = (chi_fit_m / WB_T0_FM4[0]) / 8.0
    d2_m = float(np.sum(wt_v * xs_m * y_m) / np.sum(wt_v * xs_m**2))
    if d2_m <= 0.1:
        continue
    seg_T = np.log(TS_WB[3:14])
    seg_c = ln_chi_m[3:14]
    for eps in [0.10, 0.05, 0.03]:
        target_ln = math.log(eps * WB_T0_FM4[0] / (1.5 * d2_m))
        idx = np.where(seg_c <= target_ln)[0]
        if len(idx) > 0 and idx[0] > 0:
            k = idx[0]
            frac = (seg_c[k - 1] - target_ln) / (seg_c[k - 1] - seg_c[k])
            vir_mc[eps].append(math.exp(seg_T[k - 1] + frac * (seg_T[k] - seg_T[k - 1])))

vir_scales = {}
print(f"\n3F) Continuum-chi virial fit on n={len(ws_high)} well-sampled points (T >= {Ts_v[0]:.1f} MeV):")
print(f"  (Tc/T)^2.7 ansatz:  d2 = {d2_pow:.2f} +/- {ed2_pow:.2f}, chi2 = {c2_pow:.2f} / {len(ws_high)-1} dof")
print(f"  WB continuum chi:   d2 = {d2_wb:.2f} +/- {ed2_wb:.2f}, chi2 = {c2_wb:.2f} / {len(ws_high)-1} dof (p={p_vir_wb:.3f}, Delta chi2 = {c2_wb - c2_pow:+.2f})")
print("  Explicit virial tolerance criterion Delta_b2(T) = |b2(T) - (-1/12)| / (1/12) <= eps (MC propagated):")
for eps in [0.10, 0.05, 0.03]:
    T_cen = optimize.brentq(lambda T: 1.5 * d2_wb * (chi_wb_fm4(T) / WB_T0_FM4[0]) - eps, 170.0, 600.0)
    arr = np.array(vir_mc[eps])
    q16, q50, q84 = np.percentile(arr, [16, 50, 84])
    q025, q975 = np.percentile(arr, [2.5, 97.5])
    sd = float(np.std(arr))
    vir_scales[eps] = (T_cen, q50, q84 - q50, q50 - q16, sd, q025, q975)
    print(f"    eps={int(100*eps):2d}%: T_cen = {T_cen:5.1f} MeV | MC 68% = {q50:5.1f} (+{q84-q50:4.1f}/-{q50-q16:4.1f}) MeV ({T_cen/T_CHI:.2f} +/- {sd/T_CHI:.2f} T_chi) | 95% = [{q025:5.1f}, {q975:5.1f}] MeV")

m12b2_430 = 1.0 - 1.5 * d2_wb * (chi_wb_fm4(T_B2_CONT_MULTICAN) / WB_T0_FM4[0])
em12b2_430 = 1.5 * ed2_wb * (chi_wb_fm4(T_B2_CONT_MULTICAN) / WB_T0_FM4[0])
print(f"  Extrapolated -12*b2(430 MeV) = {m12b2_430:.4f} +/- {em12b2_430:.4f} (vs continuum multicanonical [1807.07954]: 0.9997(3) / 1.0006(10))")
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
# SECTION 4: QUARK-MASS SCALING INPUTS, 2-LOOP RGI DIGA SLOPE & NORMALIZATION
# ==============================================================================
print("\n" + "-" * 84)
print("SECTION 4: QUARK-MASS SCALING INPUTS, 2-LOOP RGI DIGA SLOPE & NORMALIZATION")
print("-" * 84)

# 4A. Quark-mass scaling audit matching published simulation inputs (Request 2)
print("4A) Quark-Mass Scaling Inputs (published pion mass, N_f, T_pc, and simulation temperatures):")
# (i) Ding et al. [2611.09150] (Nf=2+1 HISQ, m_l/m_s = 1/10, m_pi = 220.61 MeV, T_pc ~ 170 MeV)
c211_coarse, ec211_coarse = DING26_A0117[6][1], DING26_A0117[6][2]
c211_cont, ec211_cont = DING26_CONT_CTOP
z_ding_2 = (c211_cont - 2.0) / ec211_cont
coarse_overest = (c211_coarse / c211_cont - 1.0) * 100.0
print(f"  [2611.09150] Nf=2+1 HISQ, m_pi={DING26_MPI:.2f} MeV (m_l=m_s/10), T_pc~{DING26_TPC:.0f} MeV:")
print(f"    Fixed a~0.117 fm: C_top(168.5 MeV) = {DING26_A0117[5][1]:.3f}({DING26_A0117[5][2]*1000:.0f}), C_top(210.8) = {c211_coarse:.3f}({ec211_coarse*1000:.0f}), C_top(280.9) = {DING26_A0117[7][1]:.3f}({DING26_A0117[7][2]*1000:.0f})")
print(f"    Single continuum point T={DING26_CONT_T:.1f} MeV ({DING26_CONT_T/DING26_TPC:.2f} T_pc): C_top^cont = {c211_cont:.2f} +/- {ec211_cont:.2f} ({z_ding_2:+.2f}sigma vs 2.0; coarse a~0.117 fm overestimates by +{coarse_overest:.1f}%)")

# (ii) Continuum chord exponent at T = 210.8 MeV between m_l^phys (WB16) and m_s/10 (Ding26)
chi_wb_211 = chi_wb_fm4(DING26_CONT_T)
echi_wb_211_rel = echi_wb_rel(DING26_CONT_T)
# Use WB16 ratio 1/R = 27.63 (or FLAG 27.42(12) -> gives 1.82 +/- 0.12)
p_chord_211 = math.log(DING26_CONT_CHI_FM4[0] / chi_wb_211) / math.log(WB_R_INV * DING26_H_RATIO)
ep_chord_211 = math.hypot(DING26_CONT_CHI_FM4[1] / DING26_CONT_CHI_FM4[0], echi_wb_211_rel) / math.log(WB_R_INV * DING26_H_RATIO)
z_chord_211 = (p_chord_211 - 2.0) / ep_chord_211
print(f"  Continuum chord exponent m_l^phys -> m_s/10 at T={DING26_CONT_T:.1f} MeV ({DING26_CONT_T/T_CHI:.2f} T_chi): p_eff = {p_chord_211:.2f} +/- {ep_chord_211:.2f} ({z_chord_211:+.2f}sigma vs 2.0)")

# (iii) Direct continuum chord exponent m_l^phys -> m_s (2+1+1 vs 3+1 from 1606.07494 chi3.eps vs Table 3)
print(f"  Continuum chord exponent m_l^phys -> m_s (WB16 2+1+1 vs 3+1, 1/R={WB_R_INV}; note heavier T_pc^(3+1) ~ 200 MeV):")
l10_wb_z1_arr = np.array([r[1] - math.log10(0.88) for r in WB_TAB3])
e10_wb_arr = np.array([r[2] for r in WB_TAB3])
chord_wb = {}
for T3, l3, el3 in WB_CHI3_CONT:
    l211 = float(np.interp(math.log(T3), np.log(TS_WB), l10_wb_z1_arr))
    e211 = float(np.interp(math.log(T3), np.log(TS_WB), e10_wb_arr))
    peff = (l3 - l211) / math.log10(WB_R_INV)
    epeff = math.hypot(el3, e211) / math.log10(WB_R_INV)
    chord_wb[T3] = (peff, epeff, (peff - 2.0) / epeff)
    print(f"    T={T3:5.1f} MeV ({T3/T_CHI:4.2f} T_chi): p_eff(2+1+1->3+1) = {peff:.3f} +/- {epeff:.3f} (z vs 2.0 = {(peff-2.0)/epeff:+.2f}s)")

# (iv) WB16 Table 1 overlap benchmark at its lowest simulated temperature T = 300 MeV
ov_vals = np.array([x[1] for x in WB_OVERLAP_300])
ov_errs = np.array([x[2] for x in WB_OVERLAP_300])
ov_mean = float(np.sum(ov_vals / ov_errs**2) / np.sum(1.0 / ov_errs**2))
ov_err = 1.0 / math.sqrt(float(np.sum(1.0 / ov_errs**2)))
T_mass_ov_upper = 300.0
print(f"  [1606.07494 Table 1] Overlap Nf=2+1 at lowest simulated T={T_mass_ov_upper:.0f} MeV ({T_mass_ov_upper/T_CHI:.2f} T_chi, m_ud/m_s in [0.1, 1.0]):")
print(f"    (1/2)*m_ud*<pbp_ud>_{{1-0}} = 1.00(1) at m_ud/m_s=0.10 (6-run mean {ov_mean:.3f} +/- {ov_err:.3f}) -> UPPER BOUND T_mass <= {T_mass_ov_upper:.0f} MeV.")
assert chord_wb[200.0][2] < -3.0 and abs(chord_wb[250.0][2]) < 1.5 and abs(chord_wb[300.0][2]) < 1.0

# 4B. 4-loop RGE and 2-loop RGI Boccaletti-Nogradi DIGA framework & benchmarks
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
    """Smooth 1-loop massive quark determinant matching small-x (e^c2 x^(1/3)) and large-x (1 - 1/(75 x^2))."""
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

LAMBDA4, ELAMBDA4 = 292.0, 16.0
ML_2G, EML_2G = 3.427, 0.051
MS_2G, EMS_2G = 93.44, 0.68
MC_MC, EMC_MC = 1273.0, 5.0

LAMBDA3 = match_Lambda_down(LAMBDA4, MC_MC, 4)
LAMBDA5 = match_Lambda_up(LAMBDA4, 4180.0, 4)
ALPHA_MZ = alpha_s_4loop(91187.6, LAMBDA5, 5)
MC_2G = MC_MC * run_mass_factor(alpha_s_4loop(2000.0, LAMBDA4, 4), alpha_s_4loop(MC_MC, LAMBDA4, 4), 4)

ln_ym = math.log(chi_DIGA_fixed_Nf(4.1, 0, 1.0 / 1.26, [], mu_over_piT=1.0))
ln_3p1 = math.log(chi_DIGA_fixed_Nf(2000.0, 4, LAMBDA4, [95.5, 95.5, 95.5, 11.85 * 95.5], mu_over_piT=1.0))
print(f"\n4B) Perturbative Benchmarks:")
print(f"  4-loop matching: Lambda^(4)=292(16) MeV -> Lambda^(3)={LAMBDA3:.1f} MeV, Lambda^(5)={LAMBDA5:.1f} MeV -> alpha_s(M_Z)={ALPHA_MZ:.4f} (PDG 2024: 0.1180(9))")
print(f"  Running charm mass: mc(mc)=1273 MeV -> mc(2 GeV)={MC_2G:.1f} MeV")
print(f"  BN20 [2001.03383] Nf=0  (T/Tc=4.1):  ln(chi/Tc^4)  = {ln_ym:.2f} (pub: -13.80(10)(40))")
print(f"  BN20 [2001.03383] Nf=3+1 (T=2 GeV):  ln(chi/MeV^4) = {ln_3p1:.2f} (pub: +1.15(03)(46))")
assert abs(ALPHA_MZ - 0.1180) < 0.0005
assert abs(ln_ym - (-13.80)) < 0.06
assert abs(ln_3p1 - 1.15) < 0.10

# 4C. Slope Onset T_slope with explicit statistical & fractional criteria + uncertainty bands (Request 1)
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

print("\n4C) Low-T Overshoot [WB Table 3] and Continuum Slope b_cont(T) [WB baT.eps] vs 2-Loop 2+1+1 DIGA:")
print("  Local interval slopes b_eff = -d ln chi / d ln T from WB Table 3 (140..350 MeV):")
for idx_lo in range(2, 7):
    T1, l1, e1 = WB_TAB3[idx_lo]
    T2, l2, e2 = WB_TAB3[idx_lo + 1]
    b_int = -(l2 - l1) * math.log(10.0) / math.log(T2 / T1)
    eb_int = math.hypot(e1, e2) * math.log(10.0) / math.log(T2 / T1)
    print(f"    [{T1:3d}, {T2:3d}] MeV (Tm={math.sqrt(T1*T2):5.1f} MeV): b_WB = {b_int:.2f} +/- {eb_int:.2f}")

print("\n  Direct continuum slope b_cont(T) [WB baT.eps] vs 2-Loop 2+1+1 DIGA (asymmetric downward scale error):")
print(f"{'T[MeV]':6s} {'T/Tchi':7s} {'b_cont(WB)':14s} {'b_DIGA(sm)':14s} {'b_DIGA(Nf4)':14s} {'pull_sm':8s} {'pull_4':8s} {'delta_b(sm)':12s}")
Ts_bat = np.array([r[0] for r in WB_BAT_CONT], dtype=float)
bc_bat = np.array([r[1] for r in WB_BAT_CONT], dtype=float)
ec_bat = np.array([r[2] for r in WB_BAT_CONT], dtype=float)
pulls_sm, pulls_4, delta_sm, edelta_sm = [], [], [], []
for T, bc, ec in WB_BAT_CONT:
    bs = b_diga_smooth(T)
    b4 = b_diga_nf4(T)
    bs_2pi = b_diga_smooth(T, mu_over_piT=2.0)
    b4_2pi = b_diga_nf4(T, mu_over_piT=2.0)
    ebs_dn_mu = max(0.0, bs - bs_2pi)
    eb4_dn_mu = max(0.0, b4 - b4_2pi)
    ebs_L = 0.5 * abs(b_diga_smooth(T, Lambda4=LAMBDA4 + ELAMBDA4) - b_diga_smooth(T, Lambda4=LAMBDA4 - ELAMBDA4))
    eb4_L = 0.5 * abs(b_diga_nf4(T, Lambda4=LAMBDA4 + ELAMBDA4) - b_diga_nf4(T, Lambda4=LAMBDA4 - ELAMBDA4))
    ebs_dn = math.hypot(ebs_dn_mu, ebs_L)
    eb4_dn = math.hypot(eb4_dn_mu, eb4_L)
    st_s = math.hypot(ec, ebs_dn)
    p_s = (bc - bs) / st_s
    p_4 = (bc - b4) / math.hypot(ec, eb4_dn)
    db_s = (bs - bc) / bs
    edb_s = st_s / bs
    pulls_sm.append(p_s); pulls_4.append(p_4)
    delta_sm.append(db_s); edelta_sm.append(edb_s)
    if T in [300, 350, 400, 500, 600, 700, 800, 1000, 1200, 1600, 2000, 2500, 3000]:
        print(f"{T:6d} {T/T_CHI:7.2f} {bc:5.3f}+/-{ec:5.3f}  {bs:5.3f}(-{ebs_dn:5.3f}) {b4:5.3f}(-{eb4_dn:5.3f}) {p_s:+7.2f}s {p_4:+7.2f}s {100*db_s:+5.1f}+/-{100*edb_s:4.1f}%")

pulls_sm = np.array(pulls_sm); pulls_4 = np.array(pulls_4)
delta_sm = np.array(delta_sm); edelta_sm = np.array(edelta_sm)
mask_hi = Ts_bat >= 500.0
T_slope_2sig_sm = float(np.interp(-2.0, pulls_sm[mask_hi], Ts_bat[mask_hi]))
T_slope_1sig_sm = float(np.interp(-1.0, pulls_sm[mask_hi], Ts_bat[mask_hi]))
T_slope_0_sm    = float(np.interp( 0.0, pulls_sm[mask_hi], Ts_bat[mask_hi]))
T_slope_2sig_4  = float(np.interp(-2.0, pulls_4[mask_hi],  Ts_bat[mask_hi]))
T_slope_1sig_4  = float(np.interp(-1.0, pulls_4[mask_hi],  Ts_bat[mask_hi]))
T_slope_0_4     = float(np.interp( 0.0, pulls_4[mask_hi],  Ts_bat[mask_hi]))

# Fractional-deficit criterion delta_b(T) = (b_DIGA - b_cont)/b_DIGA <= 5% (with 1sigma error-band crossings)
Tm_rev = Ts_bat[mask_hi][::-1]
T_slope_5pct_cen = float(np.interp(0.05, delta_sm[mask_hi][::-1], Tm_rev))
T_slope_5pct_lo  = float(np.interp(0.05, (delta_sm[mask_hi] - edelta_sm[mask_hi])[::-1], Tm_rev))
T_slope_5pct_hi  = float(np.interp(0.05, (delta_sm[mask_hi] + edelta_sm[mask_hi])[::-1], Tm_rev))

print(f"\n  Explicit slope-onset criteria (above the T=500 MeV minimum, pull={pulls_sm[Ts_bat==500][0]:+.2f}sigma):")
print(f"    Statistical pull z_b(T) (smooth 2+1+1): 2sigma at {T_slope_2sig_sm:.0f} MeV ({T_slope_2sig_sm/T_CHI:.2f} T_chi), 1sigma at {T_slope_1sig_sm:.0f} MeV ({T_slope_1sig_sm/T_CHI:.2f} T_chi), central match at {T_slope_0_sm:.0f} MeV ({T_slope_0_sm/T_CHI:.2f} T_chi; 1sigma band [{T_slope_1sig_sm:.0f}, >3000] MeV since z_b(3000)={pulls_sm[-1]:+.2f}s)")
print(f"    Statistical pull z_b(T) (fixed Nf=4):   2sigma at {T_slope_2sig_4:.0f} MeV ({T_slope_2sig_4/T_CHI:.2f} T_chi), 1sigma at {T_slope_1sig_4:.0f} MeV ({T_slope_1sig_4/T_CHI:.2f} T_chi), central match at {T_slope_0_4:.0f} MeV ({T_slope_0_4/T_CHI:.2f} T_chi)")
print(f"    Fractional deficit delta_b <= 5% (sm):  T = {T_slope_5pct_cen:.0f} MeV ({T_slope_5pct_cen/T_CHI:.2f} T_chi), 1sigma band [{T_slope_5pct_lo:.0f}, {T_slope_5pct_hi:.0f}] MeV")
assert min(pulls_sm) < -2.2 and 650.0 < T_slope_2sig_sm < 800.0 and 1000.0 < T_slope_1sig_sm < 1250.0

# 4D. Normalization ratio K(T) = chi_WB(T) / chi_DIGA(T) from T = 290 to 3000 MeV
print("\n4D) Continuum Normalization Ratio K(T) = chi_WB(z=1, 2+1+1) / chi_DIGA(2-loop):")
print(f"{'T[MeV]':6s} {'WB^1/4[MeV]':13s} {'DIGAs^1/4':10s} {'DIGA4^1/4':10s} {'K_sm':7s} {'K_Nf4':7s} {'elnK(lat/Lam/mu/tot)':22s} {'sig(sm/Nf4)':13s}")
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
    sig_Ks = math.log(K_s) / eln_K
    sig_K4 = math.log(K_4) / eln_K
    K_results[T] = (K_s, K_4, eln_K, sig_Ks, sig_K4)
    if T in [290, 350, 500, 720, 1000, 1500, 2100, 3000]:
        print(f"{T:6d} {chi_wb**0.25:5.2f}+/-{0.25*chi_wb**0.25*eln_lat:4.2f}  {cs**0.25:10.2f} {c4**0.25:10.2f} {K_s:7.1f} {K_4:7.1f} {eln_lat:.2f}/{eln_Lam:.2f}/{eln_mu:.2f}/{eln_K:.2f}    +{sig_Ks:.2f}/+{sig_K4:.2f}s")

# Independent pure-4-flavor cross-check at T = 3000 MeV via direct integration of baT.eps from 500 MeV
int_500_3000 = float(np.trapezoid(bc_bat[Ts_bat >= 500.0], np.log(Ts_bat[Ts_bat >= 500.0])))
chi_3G_bat = chi_wb_fm4(500.0) * math.exp(-int_500_3000) * (HBARC**4)
cs_3G = chi_DIGA_211_smooth(3000.0, LAMBDA4, ML_2G, MS_2G, MC_MC, mu_over_piT=1.0)
K_sm_bat_3G = chi_3G_bat / cs_3G
sig_K_bat_3G = math.log(K_sm_bat_3G) / K_results[3000][2]
print(f"\n  Pure 4-flavor cross-check at 3.0 GeV (integrating baT.eps from 500 MeV, zero bottom shift):")
print(f"    K_sm(baT-integrated) = {K_sm_bat_3G:.1f} (ln K = {math.log(K_sm_bat_3G):.2f} +/- {K_results[3000][2]:.2f}, +{sig_K_bat_3G:.2f}sigma vs K=1)")

print("  Charm threshold interpolation sensitivity (x0 in [0.5, 2.0]) on chi_DIGA_smooth:")
for T_chk in [500, 1000, 3000]:
    c_lo = chi_DIGA_211_smooth(T_chk, LAMBDA4, ML_2G, MS_2G, MC_MC, x0=0.5)
    c_hi = chi_DIGA_211_smooth(T_chk, LAMBDA4, ML_2G, MS_2G, MC_MC, x0=2.0)
    rel_spread = 0.5 * abs(math.log(c_hi) - math.log(c_lo))
    print(f"    T={T_chk:4d} MeV: max |Delta ln chi| across x0 in [0.5, 2.0] = {rel_spread:.3f} (vs total elnK = {K_results[T_chk][2]:.2f})")
    assert rel_spread < 0.08
assert K_results[3000][3] > 3.0 and K_results[3000][4] > 3.0 and sig_K_bat_3G > 3.0

# 4E. Cross-collaboration continuum synthesis at T = 300..570 MeV (using verified 2208.08921v2 Table 2)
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
scale_hot_phys = math.sqrt(20.0 / (MS_2G / ML_2G))

print(f"\n4E) Cross-Collaboration Continuum Comparison (T = 300..570 MeV; Pisa updated to 2208.08921v2 Table 2):")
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

# 4F. RG-scaling convergence scales for T_norm (K <= 2) across ALL THREE scaling powers (Request 2)
alpha_3GeV_nf4 = alpha_s_4loop(math.pi * 3000.0, LAMBDA4, 4)
Ksm_3GeV, K4_3GeV, elnK_3GeV, sig_sm_3GeV, sig_4_3GeV = K_results[3000]
lnK4_3GeV = math.log(K4_3GeV)
lnKsm_3GeV = math.log(Ksm_3GeV)

def log10_T_GeV_nf4(atarg):
    b0, b1, b2, b3 = beta_coeffs(4)
    a = atarg / math.pi
    def f(x):
        poly = b0 + b1 * x + b2 * x**2 + b3 * x**3
        num = (b1**2 - b0 * b2) + (b1 * b2 - b0 * b3) * x + b1 * b3 * x**2
        return num / (b0**2 * poly)
    val = integrate.quad(f, 0.0, a, epsabs=1e-13, epsrel=1e-12)[0]
    L = 1.0 / (b0 * a) + (b1 / b0**2) * math.log(b0 * a) - val
    return (math.log(LAMBDA4 / (1000.0 * math.pi)) + 0.5 * L) / math.log(10.0)

def fmt_sci_log10(lg):
    exp = math.floor(lg)
    man = 10.0**(lg - exp)
    return f"{man:.2f}e{exp:+d}"

print(f"\n4F) RG-Scaling Convergence Scales for T_norm (K <= 2) in Pure 2+1+1 (Nf=4) QCD (ALL 3 CASES):")
print(f"  Anchor T0 = 3.0 GeV: alpha_s^(4)(pi*T0) = {alpha_3GeV_nf4:.4f}, K_Nf4 = {K4_3GeV:.2f} (ln K = {lnK4_3GeV:.2f} +/- {elnK_3GeV:.2f}, +{sig_4_3GeV:.2f}s), K_sm = {Ksm_3GeV:.2f} (ln K = {lnKsm_3GeV:.2f} +/- {elnK_3GeV:.2f}, +{sig_sm_3GeV:.2f}s)")
rg_cases = {}
for key, lbl, p_rg in [
    ("p2",  "p=2   [O(alpha_s^2), optimistic]",     2.0),
    ("p1",  "p=1   [O(alpha_s), generic 2-loop]",   1.0),
    ("p05", "p=1/2 [O(sqrt(alpha_s)), Debye/plasmon]", 0.5),
]:
    a_cen = alpha_3GeV_nf4 * (math.log(2.0) / lnK4_3GeV)**(1.0 / p_rg)
    a_1lo = alpha_3GeV_nf4 * (math.log(2.0) / (lnK4_3GeV - elnK_3GeV))**(1.0 / p_rg)
    a_1hi = alpha_3GeV_nf4 * (math.log(2.0) / (lnK4_3GeV + elnK_3GeV))**(1.0 / p_rg)
    lg_c, lg_lo, lg_hi = log10_T_GeV_nf4(a_cen), log10_T_GeV_nf4(a_1lo), log10_T_GeV_nf4(a_1hi)
    rg_cases[key] = (a_cen, lg_c, lg_lo, lg_hi)
    print(f"  {lbl:42s}: alpha_targ={a_cen:.4f} -> T_norm ~ {fmt_sci_log10(lg_c)} GeV  (1sigma: [{fmt_sci_log10(lg_lo)}, {fmt_sci_log10(lg_hi)}] GeV)")
    assert lg_lo > math.log10(30.0)

# Scale-choice mu/(pi T) sensitivity for generic p = 1 case
print("  Scale-choice sensitivity mu/(pi T) in [0.5, 2.0] for p=1 [O(alpha_s)]:")
chi_3G_wb, _ = wb_to_211_z1(*WB_TAB3[-1])
mu_sens = {}
for mult in [0.5, 1.0, 2.0]:
    c4_m = chi_DIGA_fixed_Nf(3000.0, 4, LAMBDA4, [ML_2G, ML_2G, MS_2G, MC_2G], mu_over_piT=mult)
    Km = chi_3G_wb / c4_m
    a_m = alpha_s_4loop(mult * math.pi * 3000.0, LAMBDA4, 4)
    a_t = a_m * (math.log(2.0) / math.log(Km))
    lg_T = log10_T_GeV_nf4(a_t) - math.log10(mult)
    mu_sens[mult] = lg_T
    print(f"    mu/(pi T)={mult:3.1f}: K_Nf4={Km:.2f}, alpha(mu0)={a_m:.4f} -> T_norm ~ {fmt_sci_log10(lg_T)} GeV")


# ==============================================================================
# SECTION 5: PROGRAMMATICALLY COMPUTED SUMMARY & ORDERING ASSERTIONS
#            (ZERO HARD-CODED ONSET WINDOWS!)
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 5: PROGRAMMATICALLY COMPUTED SCALE HIERARCHY & BELOW-T_chi SUMMARY")
print("=" * 84)
T10_c, T10_m, T10_ep, T10_em, T10_sd, _, _ = vir_scales[0.10]
T05_c, T05_m, T05_ep, T05_em, T05_sd, _, _ = vir_scales[0.05]
T03_c, T03_m, T03_ep, T03_em, T03_sd, _, _ = vir_scales[0.03]

print(f"  1. Chiral crossover benchmark:")
print(f"       T_chi = {T_CHI:.1f} +/- {ET_CHI:.1f} MeV (1.00 T_chi)")
print(f"  2. Quark-mass scaling C_top -> 2 (simulation-bounded; no physical-mass continuum scan yet):")
print(f"       Incomplete at T=200 MeV (WB chord p_eff={chord_wb[200.0][0]:.2f}({chord_wb[200.0][1]*100:.0f}), {chord_wb[200.0][2]:+.1f}s) and T={DING26_CONT_T:.1f} MeV (chord p_eff={p_chord_211:.2f}({ep_chord_211*100:.0f}), {z_chord_211:+.1f}s; local cont C_top={c211_cont:.2f}({ec211_cont*100:.0f}) at m_pi={DING26_MPI:.1f} MeV, T_pc~{DING26_TPC:.0f} MeV);")
print(f"       WB chord reaches {chord_wb[250.0][0]:.2f}({chord_wb[250.0][1]*100:.0f}) ({chord_wb[250.0][2]:+.1f}s) at 250 MeV ({250/T_CHI:.2f} T_chi); overlap Z1/Z0 scaling verified to +/-1% by lowest run T={T_mass_ov_upper:.0f} MeV ({T_mass_ov_upper/T_CHI:.2f} T_chi, upper bound).")
print(f"  3. Ideal-gas theta-shape & b2 -> -1/12:")
print(f"       Model-independent continuum bracket: {T_b2_last_excl:.1f} MeV (last well-sampled finite-a >2s exclusion, bin +{bin_stats['excl_bin'][6]:.2f}s) to {T_B2_CONT_MULTICAN:.0f} MeV (first continuum multicanonical verification) [{T_b2_last_excl/T_CHI:.2f}-{T_B2_CONT_MULTICAN/T_CHI:.2f} T_chi];")
print(f"       Finite-a well-sampled transition: {T_b2_last_excl:.1f} to {T_b2_first_cons:.1f} MeV [{T_b2_last_excl/T_CHI:.2f}-{T_b2_first_cons/T_CHI:.2f} T_chi];")
print(f"       Virial tolerance criterion Delta_b2(T) <= eps: 10% at {T10_m:.1f} (+{T10_ep:.1f}/-{T10_em:.1f}) MeV ({T10_c/T_CHI:.2f} T_chi), 5% at {T05_m:.1f} (+{T05_ep:.1f}/-{T05_em:.1f}) MeV ({T05_c/T_CHI:.2f} T_chi), 3% at {T03_m:.1f} (+{T03_ep:.1f}/-{T03_em:.1f}) MeV ({T03_c/T_CHI:.2f} T_chi).")
print(f"  4. Semiclassical 2-loop DIGA slope b_cont(T) -> b_DIGA(T) (above 500 MeV dip, pull={min(pulls_sm):+.2f}s):")
print(f"       Statistical pull z_b: 2sigma entry at {T_slope_2sig_sm:.0f} MeV ({T_slope_2sig_sm/T_CHI:.2f} T_chi), 1sigma entry at {T_slope_1sig_sm:.0f} MeV ({T_slope_1sig_sm/T_CHI:.2f} T_chi), central crossing at {T_slope_0_sm:.0f} MeV ({T_slope_0_sm/T_CHI:.2f} T_chi; 1sigma band [{T_slope_1sig_sm:.0f}, >3000] MeV);")
print(f"       Fractional deficit delta_b <= 5%: {T_slope_5pct_cen:.0f} MeV ({T_slope_5pct_cen/T_CHI:.2f} T_chi; 1sigma band [{T_slope_5pct_lo:.0f}, {T_slope_5pct_hi:.0f}] MeV).")
print(f"  5. Semiclassical 2-loop DIGA normalization K(T) -> 1:")
print(f"       Hard empirical lower bound: T_norm > 3000 MeV (> {3000/T_CHI:.1f} T_chi; K_sm={Ksm_3GeV:.1f} [+{sig_sm_3GeV:.2f}s], K_Nf4={K4_3GeV:.1f} [+{sig_4_3GeV:.2f}s], baT-int K_sm={K_sm_bat_3G:.1f} [+{sig_K_bat_3G:.2f}s]).")
print(f"       Model-dependent RG estimates for K <= 2 (all 3 powers p=2, 1, 1/2):")
print(f"         p=2: {fmt_sci_log10(rg_cases['p2'][1])} GeV [{fmt_sci_log10(rg_cases['p2'][2])}, {fmt_sci_log10(rg_cases['p2'][3])}]; p=1: {fmt_sci_log10(rg_cases['p1'][1])} GeV [{fmt_sci_log10(rg_cases['p1'][2])}, {fmt_sci_log10(rg_cases['p1'][3])}]; p=1/2: {fmt_sci_log10(rg_cases['p05'][1])} GeV [{fmt_sci_log10(rg_cases['p05'][2])}, {fmt_sci_log10(rg_cases['p05'][3])}].")
print(f"  6. Below T_chi = {T_CHI:.1f} MeV:")
print(f"       Semiclassical DIGA chi_top(T) ruled out everywhere up to/across T_chi (WB [140,170] MeV b_eff = {b_140_170:.2f} +/- {eb_140_170:.2f}; WB chord p_eff(150 MeV) = {chord_wb[150.0][0]:.2f} +/- {chord_wb[150.0][1]:.2f}).")
print(f"       Ideal-gas theta-dependence ruled out in controlled ChPT range 0..140 MeV (b2(0)={b2_nlo_m:.4f}({b2_nlo_e*1e4:.0f}), b2(140)={chpt_results[140][1]:.4f}({chpt_results[140][2]*1e4:.0f}), +{sep_b2_140:.1f}s from -1/12);")
print(f"       In (140, {T_CHI:.1f}] MeV, ChPT loses control and lattice b2(T < T_chi) = {b2_bel_m:+.4f} +/- {b2_bel_e:.4f} ({z_bel_diga:+.2f}s vs -1/12) is too noisy to exclude -1/12 -> empirically open gap.")

# Programmatic hierarchy ordering assertions (strictly derived from computed variables)
assert T_CHI < T_b2_last_excl < T_b2_first_cons < T10_c < T05_c < T03_c < T_B2_CONT_MULTICAN
assert T_B2_CONT_MULTICAN < T_slope_2sig_sm < T_slope_5pct_cen < T_slope_1sig_sm < T_slope_0_sm < 3000.0
assert T_mass_ov_upper < T_slope_2sig_sm < 3000.0
assert rg_cases["p2"][1] < rg_cases["p1"][1] < rg_cases["p05"][1]

elapsed = time.perf_counter() - T_START
print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
