#!/usr/bin/env python3
"""
Self-contained verification suite for Physics Commons PC-002359 (Revision 2):
LO HBChPT / covariant U(3) BChPT systematic kernels, provenance-audited
lattice dataset analysis, confounded-method comparison on RBC/UKQCD 24I,
stat+sys chiral-log audit, and conditional compatibility test of form-factor vs.
background-electric-field lattice QCD determinations of d(d_n)/d(theta_bar)
and d(d_p)/d(theta_bar).

Dependencies: Python 3 standard library, numpy, scipy only. No network or external files.
"""
from itertools import product
import time
import numpy as np
from scipy import integrate, optimize, special, stats

T0 = time.perf_counter()

# =============================================================================
# 0. PHYSICAL CONSTANTS & CHIRAL-LOG BENCHMARK
# =============================================================================
HBARC = 0.1973269804   # GeV fm
F_PI = 0.0922          # GeV (PDG/FLAG)
G_A = 1.2754           # PDG
M_PI_PHYS = 0.134977   # GeV (neutral pion / ChPT isospin benchmark)
M_PI_CHGD = 0.139570   # GeV (charged pion, used by Blum/He 2607.10606)
M_K_PHYS = 0.495644    # GeV
M_N_PHYS = 0.938919    # GeV
M_K_CHIRAL = np.sqrt(M_K_PHYS**2 - 0.5 * M_PI_PHYS**2)  # 0.4864 GeV (Ottnad 0911.3981 Eq. 524)

# Pure Yang-Mills topological susceptibility chi_YM^{1/4} ~ 180(3) MeV (cf. 2604.28035)
# => V0^(2) = chi_YM / 2 = 5.25e-4 GeV^4 (Ottnad 0911.3981 used 5.0e-4 GeV^4)
V02_DEFAULT = 5.25e-4  # GeV^4

# CP-odd pi NN coupling g0_bar / theta_bar from strong-CP / EDM reviews (2609.00620, 2607.01443):
G0_BAR = -17.2e-3
EG0_BAR = 2.0e-3
# Preliminary statistical-only chiQCD 24I lattice determination quoted in Liu review (2411.15198):
G0_BAR_CHIQCD_STAT = -17.13e-3
EG0_BAR_CHIQCD_STAT = 0.62e-3

# LO chiral-log coefficient c1 in d_n = c0 m_pi^2 + c1 m_pi^2 ln(m_pi^2 / m_N^2)
C1_CHPT = -(G_A * G0_BAR) / (8.0 * np.pi**2 * F_PI * M_PI_PHYS**2) * HBARC
EC1_CHPT = abs(C1_CHPT) * (EG0_BAR / abs(G0_BAR))
C1_CHIQCD = -(G_A * G0_BAR_CHIQCD_STAT) / (8.0 * np.pi**2 * F_PI * M_PI_PHYS**2) * HBARC
EC1_CHIQCD = abs(C1_CHIQCD) * (EG0_BAR_CHIQCD_STAT / abs(G0_BAR_CHIQCD_STAT))

assert abs(C1_CHPT - 0.03264) < 1e-4
assert abs(C1_CHIQCD - 0.03251) < 1e-4

print("=" * 78)
print("PC-002359 VERIFICATION SUITE (REVISION 2)")
print("=" * 78)
print("[0] Chiral-log benchmark:")
print(f"    c1_ChPT (FLAG/review g0=-17.2(2.0)e-3)        = +{C1_CHPT:.5f} +/- {EC1_CHPT:.5f} fm GeV^-2")
print(f"    c1_ChPT (chiQCD prelim stat g0=-17.13(62)e-3) = +{C1_CHIQCD:.5f} +/- {EC1_CHIQCD:.5f} fm GeV^-2")

# =============================================================================
# 1. PUBLISHED LATTICE DATASETS WITH EXPLICIT TABLE/TEXT vs FIGURE PROVENANCE
# =============================================================================

# 1a. Blum, He, Izubuchi, Jin, Ohki, Syritsyn (arXiv:2607.10606; companion 2608.22587)
# PROVENANCE:
#   - [TABLE/TEXT] a=0.1105(3) fm, a^-1=1.785 GeV, 24^3x64, m_pi=(340,420,576) MeV: 2607.10606 Table I
#   - [TABLE/TEXT] d_n(|n_z|=1,2) and stat/sys (fit-range) errors: 2607.10606 Table III (tab:nedm_res)
#   - [TABLE/TEXT] t_gf=4a^2, 8x8 GEVP {O1,O2,O3,O4}x(1+/-gamma_4), t_0=5a, constant fits over
#                  t_f=(8,9,10)a (3 central tau) vs (9,10,11)a: 2607.10606 Sec. IV.E
#   - [TABLE/TEXT] m_N(24I-005)=1.178 GeV from 1901.05455 Table I; m_N(24I-010,020)=(1.264,1.430) GeV RBC/UKQCD 24I
A_24I = 0.1105
L_24I = 24 * A_24I
E0_24I = (6.0 * np.pi / (24.0 * 64.0)) * (1.785**2)  # 0.03910 GeV^2
BLUM26 = [
    # (id, mpi[GeV], mN[GeV], d_n(n=1), stat1, sys1, d_n(n=2), stat2, sys2)
    ("24I-005", 0.340, 1.178, -0.0128, 0.0012, 0.0004, -0.0115, 0.0010, 0.0012),
    ("24I-010", 0.420, 1.264, -0.0152, 0.0010, 0.0005, -0.0141, 0.0008, 0.0003),
    ("24I-020", 0.576, 1.430, -0.0109, 0.0011, 0.0011, -0.0122, 0.0011, 0.0005),
]

# 1b. Liang et al., chiQCD (arXiv:2301.04331, PRD 108 (2023) 094512 + Supplemental Material)
# PROVENANCE:
#   - [TABLE/TEXT] a=0.1105(3) fm, m_{pi,s}=(339,432,560) MeV, rounded m_{pi,v}: 2301.04331 Table I
#   - [TABLE/TEXT] R_c=9a (n), 10a (p), t_sep={6,7,8}a, published d_n=-0.00148(14)(31),
#                  unitary d_n=-0.00142(20), d_p=+0.0038(11)(8),
#                  sys breakdown (13% 2-st, 10% Q^2, 12% CDER, 3% chiral, 21% tot): text & SM
#   - [VECTOR-PDF FIGURE] All 10 PQ neutron points (m_{pi,v}^2, d_n, stat) from Fig. 4 upper (EDM_all.pdf p. 3; SM Fig. S5):
LIANG23_PQ_N = [
    # (ens_idx, m_{pi,v}^2 [GeV^2], d_n [e fm], ed_n_stat [e fm])
    (0, 0.07949, -0.005231, 0.000799),
    (0, 0.10308, -0.004982, 0.000569),
    (0, 0.12091, -0.005133, 0.000508),  # unitary 24I-005 (m_{pi,v}=347.7 MeV)
    (0, 0.15156, -0.004726, 0.000411),
    (1, 0.18148, -0.004577, 0.000658),  # unitary 24I-010 (m_{pi,v}=426.0 MeV)
    (1, 0.26905, -0.005712, 0.000536),
    (1, 0.35952, -0.005661, 0.000347),
    (2, 0.18706, -0.006964, 0.000843),
    (2, 0.27584, -0.006530, 0.000621),  # unitary 24I-020 (m_{pi,v}=525.2 MeV)
    (2, 0.36687, -0.008765, 0.001452),
]
#   - [VECTOR-PDF FIGURE] 3 unitary points (neutron Fig. 4 lower EDM_all.pdf p. 4 / SM Fig. S5; proton SM Fig. S6 EDM_all_p.pdf p. 8):
LIANG23_UNITARY = [
    # (id, mpi_sea_TabI[GeV], mpi_val_fig[GeV], mN[GeV], d_n, ed_n_stat, d_p, ed_p_stat)
    ("24I-005", 0.339, np.sqrt(0.12091), 1.163, -0.005133, 0.000508, +0.012376, 0.004952),
    ("24I-010", 0.432, np.sqrt(0.18148), 1.264, -0.004577, 0.000658, +0.013589, 0.006051),
    ("24I-020", 0.560, np.sqrt(0.27584), 1.410, -0.006530, 0.000621, +0.015874, 0.003997),
]
#   - [VECTOR-PDF FIGURE] Full 10-point 24I-005 R-scan of F_{3,n}(Q^2 = 0.2 GeV^2) (NOT Q^2=0!),
#     green unitary series (m_{pi,v}=347.7 MeV, m_N=1.163 GeV) from 2301.04331 Fig. 2 (EDM_all.pdf p. 1):
LIANG23_RSCAN_FULL = [
    # (R/a, F3n(Q^2=0.2 GeV^2), err_F3n)
    (4,  -0.006936, 0.000296),
    (5,  -0.016419, 0.000564),
    (6,  -0.028446, 0.001099),
    (7,  -0.041005, 0.002041),
    (8,  -0.052945, 0.003708),
    (9,  -0.060545, 0.005988),
    (10, -0.067371, 0.009307),
    (11, -0.078329, 0.014459),
    (12, -0.080766, 0.019170),
    (13, -0.066634, 0.020888),
]

# 1c. Other 24I studies (confounded methodologies — NOT isolated to GEVP!)
# PROVENANCE:
#   - [TABLE/TEXT] 1901.05455 Table I & Sec. 3: connected-only 3-pt FORM-FACTOR calculation on 24I-005,
#                  a=0.1105(6) fm, m_pi=340(2) MeV, m_N=1.178(10) GeV, single t_sep=8a, tau_GF=8a^2;
#                  text quotes only preliminary ballpark |F_{3,n}(0)| ~ 0.05 with 100% uncertainty.
#   - [VECTOR-PDF FIGURE] Linear Q^2->0 extrapolation of r_Q=inf series read from 1901.05455 Fig. 4
#                         (ff_theta_q2dep_F3pn_mpi330.pdf, plotted at Q^2 >= 0.2 GeV^2):
SYRITSYN19_24I005_FULLQ = [
    # (dt_Q/a, F3n(0)_lin_extrap, eF3n(0), d_n, ed_n)
    (2,  +0.0594, 0.0111, -0.00497, 0.00093),
    (4,  +0.0704, 0.0130, -0.00590, 0.00109),
    (8,  +0.0707, 0.0163, -0.00592, 0.00136),
    (12, +0.0774, 0.0192, -0.00648, 0.00161),
]
#   - [TABLE/TEXT] He et al. (arXiv:2311.06106 Sec. 3): preliminary stat-only BG-E using single positive-parity
#                  projection T^+_{S_z}, diffusion-kernel two-state fit over 5a^2 <= t_gf <= 8a^2 and
#                  8a <= t_f <= 10a, averaging E_z = +/-1, +/-2, with a^-1 = 1.73 GeV:
HE23_SINGLEPROJ = {
    "24I-005": (-0.0072, 0.0020),
    "24I-010": (-0.0060, 0.0020),
}

# 1d. Dragos, Luu, Shindler, de Vries, Yousif (arXiv:1902.03254, PRC 103 (2021) 015202)
# PROVENANCE:
#   - [TABLE/TEXT] a, L/a, m_pi, m_N: 1902.03254 Tables I & II
#   - [TABLE/TEXT] ts_min/a = {6,7,4,3,4,10} and improved neutron d_n: 1902.03254 Tables VII & VIII
#   - [VECTOR-PDF FIGURE] Improved proton d_p from Figs. 16-17 (Proton_ContFit_mpi.pdf, Proton_ContFit_a.pdf)
#   - [VECTOR-PDF FIGURE] Single fixed-sink t_sep/a = {14,14,14,10,10,19} from Fig. 14 (*_tcurr.pdf)
DRAGOS19 = [
    # (id, a[fm], L/a, mpi[GeV], mN[GeV], ts_min/a, tsep/a, dn_imp, edn_imp, dp_imp, edp_imp)
    ("M3", 0.0907, 32, 0.4097, 1.219,  6, 14, -0.00450, 0.00260, +0.00795, 0.00553),
    ("M2", 0.0907, 32, 0.5676, 1.415,  7, 14, -0.00900, 0.00270, +0.00374, 0.00418),
    ("M1", 0.0907, 32, 0.6990, 1.585,  4, 14, -0.00270, 0.00200, +0.00096, 0.00351),
    ("A1", 0.1095, 16, 0.7100, 1.650,  3, 10, -0.00480, 0.00130, +0.00408, 0.00168),
    ("A2", 0.0936, 20, 0.6763, 1.549,  4, 10, -0.00393, 0.00097, +0.00141, 0.00127),
    ("A3", 0.0684, 28, 0.6604, 1.492, 10, 19, -0.00440, 0.00100, +0.00322, 0.00127),
]

# 1e. Alexandrou et al., ETMC (arXiv:2011.01084, PRD 103 (2021) 054501)
# PROVENANCE: [TABLE/TEXT] All inputs verbatim from 2011.01084 text/abstract (unsigned |d_n|=0.0009(24)).
ETMC20 = {
    "a": 0.0801, "L": 64 * 0.0801, "mpi": 0.139, "mN": 0.940, "tsep": 12 * 0.0801,
    "dn_sp_abs": 0.0009, "edn_sp": 0.0024, "dn_gf_abs": 0.0018, "edn_gf": 0.0056,
}

# 1f. Bhattacharya et al., PNDME (arXiv:2101.07230, PRD 103 (2021) 114507)
# PROVENANCE:
#   - [TABLE/TEXT] Ensemble a, L/a, T/a, m_pi, m_N, chi_Q^{1/4}: Table I; final d_n=-0.003(7)(20), d_p=+0.024(10)(30): Table II & Sec. VI
#   - [VECTOR-PDF FIGURE] Continuum-shifted ensemble points dn_cc, dp_cc from Figs. 16-17 (figs_CC/*.pdf);
#                         used ONLY for the secondary g0-constrained cross-check (NOT in headline averages).
PNDME21_ENS = [
    # (id, a[fm], L/a, T/a, mpi[GeV], mN[GeV], chiQ_14[GeV], dn_cc, edn_cc, dp_cc, edp_cc)
    ("a12m310",  0.1207, 24,  64, 0.3102, 1.089, 0.1459, +0.00545, 0.00895, +0.02435, 0.01392),
    ("a12m220",  0.1184, 32,  64, 0.2279, 1.020, 0.1453, -0.02981, 0.02351, +0.02716, 0.02693),
    ("a12m220L", 0.1189, 40,  64, 0.2276, 1.017, 0.1413, +0.02514, 0.01342, +0.05451, 0.02138),
    ("a09m310",  0.0888, 32,  96, 0.3130, 1.100, 0.1295, +0.00451, 0.00264, +0.01096, 0.00355),
    ("a09m220",  0.0872, 48,  96, 0.2259, 1.017, 0.1150, -0.00437, 0.00741, +0.01806, 0.01171),
    ("a09m130",  0.0871, 64,  96, 0.1381, 0.952, 0.1068, -0.01084, 0.01296, +0.02308, 0.02114),
    ("a06m135",  0.0570, 96, 192, 0.1356, 0.936, 0.0893, +0.00767, 0.02488, +0.01969, 0.04273),
]

# =============================================================================
# 2. PILLAR 1: LO HBChPT 4D CDER (Q^2=0 & FINITE-Q^2), FULL R-SCAN & EQ.(8) AUDIT
# =============================================================================
print("\n" + "-" * 78)
print("[1] PILLAR 1: 4D CDER (Q^2=0 & Q^2>0), Full R-Scan Audit & Liang Eq.(8) Audit")
print("-" * 78)

# Covariant U(3) Witten-Veneziano factor F_U3(m_pi) (Ottnad 0911.3981 Eq. 535)
def u3_F(mpi, V02=V02_DEFAULT):
    mK2 = M_K_CHIRAL**2 + 0.5 * mpi**2
    m2 = mpi**2
    th = 1.0 / (1.0 + (4.0 * V02 / F_PI**2) * (4.0 * mK2 - m2) / (m2 * (2.0 * mK2 - m2)))
    return (8.0 * V02 / F_PI**2) * th

assert abs(u3_F(1e-4) / (1e-4)**2 - 1.0) < 1e-6

# Precompute 48x48 Gauss-Legendre angular quadrature for T_4D(z; q/m_pi)
_xi, _wi = np.polynomial.legendre.leggauss(48)
_u = 0.25 * np.pi * (_xi + 1.0); _uw = 0.25 * np.pi * _wi
_cu, _su = np.cos(_u), np.sin(_u)
_xj, _wj = np.polynomial.legendre.leggauss(48)
_phi = 0.5 * _u[:, None] * (_xj[None, :] + 1.0)
_phiw = 0.5 * _u[:, None] * _wj[None, :]
_smat = _cu[:, None] / np.cos(_phi)
_wmat = (_uw * _cu**3 * _su)[:, None] * _phiw

def _W_q(x):
    """Spherical-Bessel dipole weight 3 j_1(x)/x from replacing y_3 -> sin(q y_3)/q."""
    out = np.ones_like(x, dtype=float)
    m = np.abs(x) >= 1e-5
    xm = x[m]
    out[m] = 3.0 * (np.sin(xm) / xm - np.cos(xm)) / xm**2
    return out

def T_4D_parts(z, q_over_m=0.0):
    """Dimensionless LO HBChPT 4D CDER tail function T_4D(z=m_pi R_c; Q/m_pi) = T1 + T2."""
    if q_over_m == 0.0:
        v1, _ = integrate.quad(lambda r: r * special.kv(1, r)**2, z, np.inf, epsrel=1e-11)
        t1 = v1 + 0.25 * z**2 * special.kv(1, z)**2
        t2, _ = integrate.quad(
            lambda r: (8.0 / (3.0 * np.pi)) * r**3 * special.kv(2, r) * np.sum(_wmat * special.kv(2, r * _smat)),
            z, np.inf, epsrel=1e-9, limit=100
        )
        return t1, t2, t1 + t2
    t1, _ = integrate.quad(
        lambda r: (8.0 / (3.0 * np.pi)) * r**2 * special.kv(1, r) * special.kv(2, r)
        * np.sum(_uw * _cu**4 * _W_q(q_over_m * r * _cu)),
        z, np.inf, epsrel=1e-7, limit=80
    )
    t2, _ = integrate.quad(
        lambda r: (8.0 / (3.0 * np.pi)) * r**3 * special.kv(2, r)
        * np.sum(_wmat * _W_q(q_over_m * r * _cu[:, None]) * special.kv(2, r * _smat)),
        z, np.inf, epsrel=1e-7, limit=80
    )
    return t1, t2, t1 + t2

def T_4D(z, q_over_m=0.0):
    return T_4D_parts(z, q_over_m)[2]

def T_slab_parts(z):
    """Dimensionless LO HBChPT temporal-slab tail function T_slab(z = m_pi t_s) = T1_s(z) + T2_s(z)."""
    umax = min(100.0, np.arccosh(max(1.01, 500.0 / z)))
    t1, _ = integrate.quad(lambda u: np.tanh(u)**2 * np.exp(-2.0 * z * np.cosh(u)), 0.0, umax, epsrel=1e-12)
    t2, _ = integrate.quad(
        lambda u: (4.0 / 3.0) * np.tanh(u)**4 * (
            (z * np.cosh(u) + 1.0) * np.exp(-z * np.cosh(u))
            - 0.25 * (2.0 * z * np.cosh(u) + 1.0) * np.exp(-2.0 * z * np.cosh(u))
        ),
        0.0, umax, epsrel=1e-12
    )
    return t1, t2, t1 + t2

def T_slab(z):
    return T_slab_parts(z)[2]

# 1a. Verify CDVVW z -> 0 logarithmic slopes & finite-Q^2 EDFF identity
t1a, t2a, ta = T_4D_parts(0.02)
t1b, t2b, tb = T_4D_parts(0.04)
slope_4d_1 = (t1a - t1b) / np.log(4.0)
slope_4d_2 = (t2a - t2b) / np.log(4.0)
slope_4d = (ta - tb) / np.log(4.0)
assert abs(slope_4d_1 - 0.5) < 2e-3 and abs(slope_4d_2 - 0.5) < 5e-4 and abs(slope_4d - 1.0) < 2e-3

s1a, s2a, sa = T_slab_parts(0.0005)
s1b, s2b, sb = T_slab_parts(0.0010)
slope_sl_1 = (s1a - s1b) / np.log(4.0)
slope_sl_2 = (s2a - s2b) / np.log(4.0)
slope_sl = (sa - sb) / np.log(4.0)
assert abs(slope_sl_1 - 0.5) < 2e-3 and abs(slope_sl_2 - 0.5) < 1e-5 and abs(slope_sl - 1.0) < 2e-3

# Verify finite-Q^2 coordinate-space identity against Hockings-van Kolck / Mereghetti (1010.4078) EDFF:
# lim_{z->0} [T_4D(z; 0) - T_4D(z; Q/m)] = 2 * [sqrt(1 + 4/qm^2)*arcsinh(qm/2) - 1]
for qm_tst in [0.5, 1.0, np.sqrt(0.2) / 0.3477]:
    d1_a, _ = integrate.quad(
        lambda r: (8.0 / (3.0 * np.pi)) * r**2 * special.kv(1, r) * special.kv(2, r)
        * np.sum(_uw * _cu**4 * (1.0 - _W_q(qm_tst * r * _cu))),
        0.0, 1.0, epsrel=1e-7, limit=80
    )
    d1_b, _ = integrate.quad(
        lambda r: (8.0 / (3.0 * np.pi)) * r**2 * special.kv(1, r) * special.kv(2, r)
        * np.sum(_uw * _cu**4 * (1.0 - _W_q(qm_tst * r * _cu))),
        1.0, np.inf, epsrel=1e-7, limit=80
    )
    d2_a, _ = integrate.quad(
        lambda r: (8.0 / (3.0 * np.pi)) * r**3 * special.kv(2, r)
        * np.sum(_wmat * (1.0 - _W_q(qm_tst * r * _cu[:, None])) * special.kv(2, r * _smat)),
        0.0, 1.0, epsrel=1e-7, limit=80
    )
    d2_b, _ = integrate.quad(
        lambda r: (8.0 / (3.0 * np.pi)) * r**3 * special.kv(2, r)
        * np.sum(_wmat * (1.0 - _W_q(qm_tst * r * _cu[:, None])) * special.kv(2, r * _smat)),
        1.0, np.inf, epsrel=1e-7, limit=80
    )
    exact_edff = 2.0 * (np.sqrt(1.0 + 4.0 / qm_tst**2) * np.arcsinh(0.5 * qm_tst) - 1.0)
    assert abs((d1_a + d1_b + d2_a + d2_b) - exact_edff) < 1e-5
print(f"    CDVVW z->0 slope check: T_4D={slope_4d:.6f} (T1={slope_4d_1:.5f}, T2={slope_4d_2:.5f}), T_slab={slope_sl:.6f}")
t1_9, t2_9, ttot_9 = T_4D_parts(LIANG23_UNITARY[0][2] * (9.0 * A_24I) / HBARC)
print(f"    T_4D(z=1.752 at R=9a on 24I-005): T1={t1_9:.4f}, T2={t2_9:.4f} (T2/T1={t2_9/t1_9:.2f}), T_4D={ttot_9:.4f}")
print("    Verified finite-Q^2 T_4D identity vs Mereghetti (1010.4078) LO EDFF to <1e-5!")

# 1b. Full 10-point R-scan audit (R=4a..13a) at Q^2=0 AND Q^2=0.2 GeV^2
m348 = LIANG23_UNITARY[0][2]
mN_L = LIANG23_UNITARY[0][3]
conv_L = HBARC / (2.0 * mN_L)
qm_02 = np.sqrt(0.2) / m348
Rs = np.array([p[0] for p in LIANG23_RSCAN_FULL])
F3s = np.array([p[1] for p in LIANG23_RSCAN_FULL])
eF3s = np.array([p[2] for p in LIANG23_RSCAN_FULL])
dns_R = F3s * conv_L
edns_R = eF3s * conv_L
zRs = m348 * (Rs * A_24I) / HBARC
T0_R = np.array([T_4D(z, 0.0) for z in zRs])
Tq_R = np.array([T_4D(z, qm_02) for z in zRs])
F_su2_348 = m348**2
F_u3_348 = u3_F(m348)
i9 = list(Rs).index(9)

print(f"\n    Full Liang 24I-005 R-scan of F_{{3,n}}(Q^2=0.2 GeV^2)/(2m_N) (m_pi,v={m348*1000:.1f} MeV, anchored at R=9a):")
print(f"    Independent short-distance cutoff scales: r_N~0.84 fm ({0.84/A_24I:.1f}a), 2/m_eta~0.72 fm ({0.72/A_24I:.1f}a), 1/m_pi={HBARC/m348:.3f} fm ({HBARC/(m348*A_24I):.1f}a)")
print(f"    {'R/a':>3s} {'R[fm]':>6s} {'z=mR':>5s} {'T0':>6s} {'Tq':>6s} {'Obs F3/(2mN)':>18s} | {'SU2(Q=0)':>9s} {'z':>6s} | {'SU2(Q2=.2)':>10s} {'z':>6s} | {'U3(Q2=.2)':>9s} {'z':>6s}")
for i in range(len(Rs)):
    p_s0 = dns_R[i9] + C1_CHPT * F_su2_348 * (T0_R[i] - T0_R[i9])
    p_sq = dns_R[i9] + C1_CHPT * F_su2_348 * (Tq_R[i] - Tq_R[i9])
    p_uq = dns_R[i9] + C1_CHPT * F_u3_348  * (Tq_R[i] - Tq_R[i9])
    z_s0 = (dns_R[i] - p_s0) / edns_R[i]
    z_sq = (dns_R[i] - p_sq) / edns_R[i]
    z_uq = (dns_R[i] - p_uq) / edns_R[i]
    print(f"    {Rs[i]:3d} {Rs[i]*A_24I:6.3f} {zRs[i]:5.3f} {T0_R[i]:6.4f} {Tq_R[i]:6.4f} {dns_R[i]:+.5f}({edns_R[i]:.5f}) | {p_s0:+.5f} {z_s0:+6.2f} | {p_sq:+.5f} {z_sq:+6.2f} | {p_uq:+.5f} {z_uq:+6.2f}")

z4_q0 = (dns_R[0] - (dns_R[i9] + C1_CHPT * F_su2_348 * (T0_R[0] - T0_R[i9]))) / edns_R[0]
z6_q0 = (dns_R[2] - (dns_R[i9] + C1_CHPT * F_su2_348 * (T0_R[2] - T0_R[i9]))) / edns_R[2]
assert 45.0 < z4_q0 < 48.0 and 14.0 < z6_q0 < 16.0

print("\n    Shell-by-shell increments Delta_R = d(R+a) - d(R) [independent volume-noise shell approx]:")
for i in range(len(Rs) - 1):
    obs_d = dns_R[i + 1] - dns_R[i]
    err_d = np.sqrt(edns_R[i + 1]**2 - edns_R[i]**2)
    p_s0 = C1_CHPT * F_su2_348 * (T0_R[i + 1] - T0_R[i])
    p_sq = C1_CHPT * F_su2_348 * (Tq_R[i + 1] - Tq_R[i])
    p_uq = C1_CHPT * F_u3_348  * (Tq_R[i + 1] - Tq_R[i])
    print(f"      {Rs[i]:2d}->{Rs[i+1]:2d}a (R_mid={(Rs[i]+0.5)*A_24I:.3f} fm): obs={obs_d:+.6f}({err_d:.6f}) | SU2(Q=0)={p_s0:+.6f}, SU2(.2)={p_sq:+.6f}, U3(.2)={p_uq:+.6f}")

print("    Nested-shell chi^2 on increments (replacing invalid naive chi^2=2.50):")
for rmin in [4, 6, 7, 8, 9]:
    idx = [i for i in range(len(Rs) - 1) if Rs[i] >= rmin]
    c_s0 = sum(((dns_R[i+1]-dns_R[i]) - C1_CHPT*F_su2_348*(T0_R[i+1]-T0_R[i]))**2 / (edns_R[i+1]**2 - edns_R[i]**2) for i in idx)
    c_sq = sum(((dns_R[i+1]-dns_R[i]) - C1_CHPT*F_su2_348*(Tq_R[i+1]-Tq_R[i]))**2 / (edns_R[i+1]**2 - edns_R[i]**2) for i in idx)
    c_uq = sum(((dns_R[i+1]-dns_R[i]) - C1_CHPT*F_u3_348 *(Tq_R[i+1]-Tq_R[i]))**2 / (edns_R[i+1]**2 - edns_R[i]**2) for i in idx)
    c_fl = sum(((dns_R[i+1]-dns_R[i]))**2 / (edns_R[i+1]**2 - edns_R[i]**2) for i in idx)
    print(f"      R>={rmin}a ({len(idx)} shells): SU2(Q=0)={c_s0:6.2f}, SU2(Q2=.2)={c_sq:6.2f}, U3(Q2=.2)={c_uq:6.2f}, Flat(0)={c_fl:6.2f}")

# 1c. Live reconstruction of Liang et al. (2301.04331) Eq. (8) (no hard-coded 0.0210(30))
print("\n    Live reconstruction of Liang et al. (2301.04331) Eq. (8) chiral-log slope:")
print("    (Note: 2301.04331 never prints c1,c2,c3 in text/SM; all slopes below are computed live from Fig. 4 data.)")
ens_id_pq = np.array([p[0] for p in LIANG23_PQ_N])
mv2_pq = np.array([p[1] for p in LIANG23_PQ_N]); mv_pq = np.sqrt(mv2_pq)
y_pq = np.array([p[2] for p in LIANG23_PQ_N]); e_pq = np.array([p[3] for p in LIANG23_PQ_N])
ms_tab_arr = np.array([0.339, 0.432, 0.560])
ms_band_arr = np.array([0.349, 0.432, 0.576])
x_phys_L = 0.137**2

def fit_uncorr(X, y, e):
    W = np.diag(1.0 / e**2)
    cov = np.linalg.inv(X.T @ W @ X)
    th = cov @ (X.T @ W @ y)
    chi2 = float(np.sum(((y - X @ th) / e)**2))
    return th, cov, chi2

ms2_pq_tab = ms_tab_arr[ens_id_pq]**2
X_pq_tab = np.column_stack([ms2_pq_tab * np.log(mv2_pq / M_N_PHYS**2), ms2_pq_tab, mv2_pq - ms2_pq_tab])
th_pq_tab, cov_pq_tab, c2_pq_tab = fit_uncorr(X_pq_tab, y_pq, e_pq)
c1_pq_tab, ec1_pq_tab = th_pq_tab[0], np.sqrt(cov_pq_tab[0, 0])
xp_pq = np.array([x_phys_L * np.log(x_phys_L / M_N_PHYS**2), x_phys_L, 0.0])
dn_pq_tab, edn_pq_tab = float(xp_pq @ th_pq_tab), float(np.sqrt(xp_pq @ cov_pq_tab @ xp_pq))
assert abs(c1_pq_tab - 0.02102) < 1e-4 and abs(ec1_pq_tab - 0.00302) < 1e-4
assert abs(dn_pq_tab - (-0.00148)) < 1e-4

ms2_pq_bnd = ms_band_arr[ens_id_pq]**2
X_pq_bnd = np.column_stack([ms2_pq_bnd * np.log(mv2_pq / M_N_PHYS**2), ms2_pq_bnd, mv2_pq - ms2_pq_bnd])
th_pq_bnd, cov_pq_bnd, c2_pq_bnd = fit_uncorr(X_pq_bnd, y_pq, e_pq)
c1_pq_bnd, ec1_pq_bnd = th_pq_bnd[0], np.sqrt(cov_pq_bnd[0, 0])

u_mv2 = np.array([e[2]**2 for e in LIANG23_UNITARY])
u_ms2_tab = np.array([e[1]**2 for e in LIANG23_UNITARY])
u_y = np.array([e[4] for e in LIANG23_UNITARY]); u_e = np.array([e[5] for e in LIANG23_UNITARY])
u_mNs = np.array([e[3] for e in LIANG23_UNITARY])

th_u_tab, cov_u_tab, c2_u_tab = fit_uncorr(np.column_stack([u_ms2_tab * np.log(u_mv2 / M_N_PHYS**2), u_ms2_tab]), u_y, u_e)
c1_u_tab, ec1_u_tab = th_u_tab[0], np.sqrt(cov_u_tab[0, 0])
assert abs(c1_u_tab - 0.02450) < 1e-4 and abs(ec1_u_tab - 0.00542) < 1e-4

th_u_eq, cov_u_eq, c2_u_eq = fit_uncorr(np.column_stack([u_mv2 * np.log(u_mv2 / M_N_PHYS**2), u_mv2]), u_y, u_e)
c1_u_eq, ec1_u_eq = th_u_eq[0], np.sqrt(cov_u_eq[0, 0])
assert abs(c1_u_eq - 0.01947) < 1e-4 and abs(ec1_u_eq - 0.00549) < 1e-4

th_u_mN, cov_u_mN, c2_u_mN = fit_uncorr(np.column_stack([u_mv2 * np.log(u_mv2 / u_mNs**2), u_mv2]), u_y, u_e)
c1_u_mN, ec1_u_mN = th_u_mN[0], np.sqrt(cov_u_mN[0, 0])

ec1_pq_sys21 = np.hypot(ec1_pq_tab, 0.21 * c1_pq_tab)
ec1_pq_sys164 = np.hypot(ec1_pq_tab, 0.164 * c1_pq_tab)
z_pq_flag_stat = (C1_CHPT - c1_pq_tab) / np.hypot(EC1_CHPT, ec1_pq_tab)
z_pq_flag_tot  = (C1_CHPT - c1_pq_tab) / np.hypot(EC1_CHPT, ec1_pq_sys21)
z_pq_flag_ncd  = (C1_CHPT - c1_pq_tab) / np.hypot(EC1_CHPT, ec1_pq_sys164)
z_utab_flag    = (C1_CHPT - c1_u_tab)  / np.hypot(EC1_CHPT, ec1_u_tab)
z_ueq_flag     = (C1_CHPT - c1_u_eq)   / np.hypot(EC1_CHPT, ec1_u_eq)
assert z_pq_flag_tot < 2.0 and z_utab_flag < 1.5

print(f"      10-pt PQ uncorr (Tab I m_s): c1={c1_pq_tab:+.5f}({ec1_pq_tab:.5f})_stat [chi2/7={c2_pq_tab/7:.2f}, d_n={dn_pq_tab:+.5f}({edn_pq_tab:.5f})]")
print(f"        -> vs FLAG: {z_pq_flag_stat:.2f} sig (stat only), {z_pq_flag_ncd:.2f} sig (+16.4% non-CDER sys), {z_pq_flag_tot:.2f} sig (+21% tot sys)")
print(f"      10-pt PQ uncorr (band m_s):  c1={c1_pq_bnd:+.5f}({ec1_pq_bnd:.5f})_stat [chi2/7={c2_pq_bnd/7:.2f}]")
print(f"      3-pt Unitary (Tab m_s, fig m_v, c3=0): c1={c1_u_tab:+.5f}({ec1_u_tab:.5f})_stat [chi2/1={c2_u_tab:.2f}] -> {z_utab_flag:.2f} sig vs FLAG")
print(f"      3-pt Unitary (m_s=m_v, c3=0):          c1={c1_u_eq:+.5f}({ec1_u_eq:.5f})_stat [chi2/1={c2_u_eq:.2f}] -> {z_ueq_flag:.2f} sig vs FLAG")
print(f"      3-pt Unitary (m_s=m_v, varying m_N):   c1={c1_u_mN:+.5f}({ec1_u_mN:.5f})_stat [chi2/1={c2_u_mN:.2f}]")
print("      ==> CONCLUSION: No 3.57 sigma anomaly exists once systematics/FLAG/unitary fits are accounted for; claim WITHDRAWN.")

R9_GeV_inv = (9.0 * A_24I) / HBARC
T_mv_pq = np.array([T_4D(m * R9_GeV_inv) for m in mv_pq])
y_syn_su2 = C1_CHPT * ms2_pq_tab * (np.log(mv2_pq / M_N_PHYS**2) + T_mv_pq)
th_syn_su2, _, _ = fit_uncorr(X_pq_tab, y_syn_su2, e_pq)
alpha_eff_pq_su2 = th_syn_su2[0] / C1_CHPT
F_ms_pq = np.array([u3_F(m) for m in ms_tab_arr[ens_id_pq]])
y_syn_u3 = C1_CHPT * F_ms_pq * (np.log(mv2_pq / M_N_PHYS**2) + T_mv_pq)
th_syn_u3, _, _ = fit_uncorr(X_pq_tab, y_syn_u3, e_pq)
alpha_eff_pq_u3 = th_syn_u3[0] / C1_CHPT

y_pq_cder = y_pq - C1_CHPT * ms2_pq_tab * T_mv_pq
th_pq_cder, _, _ = fit_uncorr(X_pq_tab, y_pq_cder, e_pq)
z_cder_flag = (C1_CHPT - th_pq_cder[0]) / np.hypot(EC1_CHPT, ec1_pq_tab)
print(f"      10-pt PQ design-matrix CDER suppression: alpha_eff = {alpha_eff_pq_su2:.4f} (SU2), {alpha_eff_pq_u3:.4f} (U3)")
print(f"      Illustrative CDER-restored 10-pt PQ slope (SU2): c1 = {th_pq_cder[0]:+.5f}({ec1_pq_tab:.5f})_stat ({z_cder_flag:.2f} sig vs FLAG)")

# 1d. Syritsyn (1901.05455) 24I-005 dt_Q=2a -> 8a temporal-slab consistency check (Fig. 4 linear Q^2->0)
m340 = 0.340
ts_dt2 = (2 + 4) * A_24I / HBARC
ts_dt8 = (8 + 4) * A_24I / HBARC
jump_pred_su2 = -C1_CHPT * m340**2 * (T_slab(m340 * ts_dt2) - T_slab(m340 * ts_dt8))
jump_pred_u3  = -C1_CHPT * u3_F(m340) * (T_slab(m340 * ts_dt2) - T_slab(m340 * ts_dt8))
jump_obs = SYRITSYN19_24I005_FULLQ[2][3] - SYRITSYN19_24I005_FULLQ[0][3]
err_jump_nest = np.sqrt(SYRITSYN19_24I005_FULLQ[2][4]**2 - SYRITSYN19_24I005_FULLQ[0][4]**2)
print(f"\n    Syritsyn (1901.05455 Fig. 4 lin Q^2->0) 24I-005 dt_Q=2a->8a: obs={jump_obs:+.5f}({err_jump_nest:.5f}_nest) vs pred={jump_pred_su2:+.5f} (SU2) / {jump_pred_u3:+.5f} (U3)")

# =============================================================================
# 3. PILLAR 2: LO HBChPT Npi ESC + PUBLISHED FIT REMOVAL AUDIT
# =============================================================================
print("\n" + "-" * 78)
print("[2] PILLAR 2: LO HBChPT Npi ESC (FF Correction + BG-E + Fit Removal Audit)")
print("-" * 78)

def I_FF_direct_6region(t, tB, w1, w2):
    J_gt = lambda a, b, T: (1.0 / a) * ((1.0 - np.exp(-b * T)) / b - (1.0 - np.exp(-(a + b) * T)) / (a + b))
    R1 = (1.0 / (4.0 * w1) + 1.0 / (4.0 * w2)) * (1.0 - np.exp(-w1 * t)) / w1 * (1.0 - np.exp(-w2 * tB)) / w2
    R2 = (1.0 / (4.0 * w1) + 1.0 / (4.0 * w2)) * (1.0 - np.exp(-w1 * tB)) / w1 * (1.0 - np.exp(-w2 * t)) / w2
    R3a = +(1.0 / (4.0 * w1) - 1.0 / (4.0 * w2)) * J_gt(w1, w2, tB)
    R3b = -(1.0 / (4.0 * w1) - 1.0 / (4.0 * w2)) * J_gt(w2, w1, tB)
    R4a = -(1.0 / (4.0 * w1) - 1.0 / (4.0 * w2)) * J_gt(w2, w1, t)
    R4b = +(1.0 / (4.0 * w1) - 1.0 / (4.0 * w2)) * J_gt(w1, w2, t)
    return R1 + R2 + R3a + R3b + R4a + R4b

def I_FF_closed(t, tB, w1, w2):
    gs = 2.0 / (w1 * w2 * (w1 + w2))
    exc = -(1.0 / (2.0 * w1 * w2**2)) * (
        (np.exp(-w1 * t) + np.exp(-w1 * tB))
        + (w2 / w1) * (np.exp(-w2 * t) + np.exp(-w2 * tB))
        - ((w1 + w2) / (2.0 * w1)) * (np.exp(-w2 * t - w1 * tB) + np.exp(-w1 * t - w2 * tB))
        - ((w2 - w1)**2 / (2.0 * w1 * (w1 + w2))) * (np.exp(-(w1 + w2) * t) + np.exp(-(w1 + w2) * tB))
    )
    return gs + exc

for (t_tst, tB_tst, w1_tst, w2_tst) in [(0.0, 0.0, 0.35, 0.55), (1.7, 2.3, 0.35, 0.55), (3.1, 3.1, 0.14, 0.28)]:
    assert abs(I_FF_direct_6region(t_tst, tB_tst, w1_tst, w2_tst) - I_FF_closed(t_tst, tB_tst, w1_tst, w2_tst)) < 1e-13
assert abs(I_FF_closed(0.0, 0.0, 0.35, 0.55)) < 1e-14
assert abs(I_FF_closed(100.0, 100.0, 0.35, 0.55) - 2.0 / (0.35 * 0.55 * 0.90)) < 1e-13
print("    Verified corrected 2101.07230 Eq.(D1) identity to <1e-13 & exact zero at t=t_B=0!")

def E_FF_inf_q0(t, tB, mpi):
    umax = min(100.0, np.arccosh(max(1.01, 500.0 / (mpi * min(t, tB)))))
    val, _ = integrate.quad(
        lambda u: 2.0 * np.tanh(u)**2 * (np.exp(-mpi * t * np.cosh(u)) + np.exp(-mpi * tB * np.cosh(u)) - np.exp(-mpi * (t + tB) * np.cosh(u))),
        0.0, umax, epsrel=1e-12
    )
    return val

def E_FF_FV(t, tB, mpi, L_fm, q3=None, nmax=14):
    L = L_fm / HBARC
    if q3 is None:
        q3 = 2.0 * np.pi / L
    ns = np.arange(-nmax, nmax + 1)
    nx, ny, nz = np.meshgrid(ns, ns, ns, indexing="ij")
    dp = 2.0 * np.pi / L
    kx, ky, kz = nx * dp, ny * dp, nz * dp
    w1 = np.sqrt(kx**2 + ky**2 + kz**2 + mpi**2)
    w2 = np.sqrt(kx**2 + ky**2 + (kz + q3)**2 + mpi**2)
    exc = I_FF_closed(t, tB, w1, w2) - 2.0 / (w1 * w2 * (w1 + w2))
    return -(4.0 * np.pi**2 / L**3) * np.sum(exc)

def E_BG_inf(z):
    umax = min(100.0, np.arccosh(max(1.01, 500.0 / z)))
    val, _ = integrate.quad(
        lambda u: (1.0 / 3.0) * np.tanh(u)**4 * (3.0 + 3.0 * z * np.cosh(u) + (z * np.cosh(u))**2) * np.exp(-z * np.cosh(u)),
        0.0, umax, epsrel=1e-12
    )
    return val

def E_BG_FV(T_GeV_inv, mpi, L_fm, nmax=14):
    L = L_fm / HBARC
    ns = np.arange(-nmax, nmax + 1)
    nx, ny, nz = np.meshgrid(ns, ns, ns, indexing="ij")
    n2 = (nx**2 + ny**2 + nz**2).ravel()
    n2 = n2[n2 > 0]
    k2 = (2.0 * np.pi / L)**2 * n2
    w = np.sqrt(k2 + mpi**2)
    wT = w * T_GeV_inv
    return (4.0 * np.pi**2 / L**3) * np.sum((k2 / (6.0 * w**5)) * (3.0 + 3.0 * wT + wT**2) * np.exp(-wT))

def E_BG_FV_pair(tau, tf_minus_tau, mpi, L_fm):
    return E_BG_FV(tau, mpi, L_fm) + E_BG_FV(tf_minus_tau, mpi, L_fm)

s_ff = (E_FF_inf_q0(0.0005, 0.0005, 1.0) - E_FF_inf_q0(0.001, 0.001, 1.0)) / np.log(4.0)
s_bg = (2.0 * E_BG_inf(0.0005) - 2.0 * E_BG_inf(0.001)) / np.log(4.0)
assert abs(s_ff - 1.0) < 1e-4 and abs(s_bg - 1.0) < 1e-4
print(f"    CDVVW T->0 slope check: E_FF(q=0)={s_ff:.6f}, 2*E_BG(a)={s_bg:.6f} [exact: 1.000000]")

print("    Equal-t_sep midpoint comparison (U(3) / SU(2) bias in e*fm):")
for lbl, mpi, L_fm, tsep_fm in [
    ("24I-005 (340 MeV, t_sep=7a=0.77fm)",  0.340, L_24I, 7 * A_24I),
    ("24I-005 (340 MeV, t_sep=9a=0.99fm)",  0.340, L_24I, 9 * A_24I),
    ("ETMC    (139 MeV, t_sep=12a=0.96fm)", 0.139, ETMC20["L"], ETMC20["tsep"]),
    ("Phys pt (135 MeV, t_sep=1.0fm)",      0.135, 5.50, 1.00),
    ("Phys pt (135 MeV, t_sep=1.5fm)",      0.135, 5.50, 1.50),
]:
    t_mid = 0.5 * tsep_fm / HBARC
    eff_fv = E_FF_FV(t_mid, t_mid, mpi, L_fm)
    ebg_fv = 2.0 * E_BG_FV(t_mid, mpi, L_fm)
    print(f"      {lbl:36s}: FF={eff_fv:.3f} (U3 +{C1_CHPT*u3_F(mpi)*eff_fv:.5f} / SU2 +{C1_CHPT*mpi**2*eff_fv:.5f}) | BG(a)={ebg_fv:.3f} (U3 +{C1_CHPT*u3_F(mpi)*ebg_fv:.5f} / SU2 +{C1_CHPT*mpi**2*ebg_fv:.5f}) | ratio={ebg_fv/eff_fv:.2f}")

# Audit what Liang's 2-state fit removes on 24I-005 (t_sep={6,7,8}a) via 1D variable projection
ts_d, tBs_d, y_d = [], [], []
for tf in [6, 7, 8]:
    for tc in range(2, tf - 1):
        tg, tBg = tc * A_24I / HBARC, (tf - tc) * A_24I / HBARC
        ts_d.append(tg); tBs_d.append(tBg); y_d.append(E_FF_FV(tg, tBg, m348, L_24I))
ts_d, tBs_d, y_d = np.array(ts_d), np.array(tBs_d), np.array(y_d)
e_mid_7a = E_FF_FV(3.5 * A_24I / HBARC, 3.5 * A_24I / HBARC, m348, L_24I)

def _loss_2st(dE):
    X = np.column_stack([np.ones_like(ts_d), np.exp(-dE * ts_d) + np.exp(-dE * tBs_d), np.exp(-dE * (ts_d + tBs_d))])
    coef = np.linalg.lstsq(X, y_d, rcond=None)[0]
    return float(np.sum((y_d - X @ coef)**2))

opt_2st = optimize.minimize_scalar(_loss_2st, bounds=(0.1, 3.0), method="bounded")
dE_opt = float(opt_2st.x)
X_opt = np.column_stack([np.ones_like(ts_d), np.exp(-dE_opt * ts_d) + np.exp(-dE_opt * tBs_d), np.exp(-dE_opt * (ts_d + tBs_d))])
A0_opt = float(np.linalg.lstsq(X_opt, y_d, rcond=None)[0][0])
f_rem_free = 1.0 - A0_opt / e_mid_7a
assert abs(f_rem_free - 0.6558) < 0.005
print(f"\n    2-state fit removal audit on Liang 24I-005 t_sep={{6,7,8}}a (midpoint E_FF={e_mid_7a:.4f}):")
print(f"      Free-dE 2-state fit (var. proj.): dE_eff={dE_opt:.3f} GeV, removed f={f_rem_free:.3f} (residual r={1-f_rem_free:.3f})")
for dE_fix in [0.55, 0.70, 0.90]:
    Xf = np.column_stack([np.ones_like(ts_d), np.exp(-dE_fix * ts_d) + np.exp(-dE_fix * tBs_d), np.exp(-dE_fix * (ts_d + tBs_d))])
    A0f = float(np.linalg.lstsq(Xf, y_d, rcond=None)[0][0])
    print(f"      Fixed dE={dE_fix:.2f} GeV: residual A0={A0f:+.4f} => removed f={1-A0f/e_mid_7a:.3f} (overshoots when dE<0.9 GeV)")

print("    Blum/He (2607.10606) P-wave BG(a) drift across published fit windows t_f=(8,9,10)a -> (9,10,11)a:")
for nm, mpi, mN, d1, s1, sy1, *_ in BLUM26:
    eb_t = [np.mean([E_BG_FV_pair(tau*A_24I/HBARC, (tf-tau)*A_24I/HBARC, mpi, L_24I) for tau in [0.5*tf-1, 0.5*tf, 0.5*tf+1]]) for tf in [8, 9, 10, 11]]
    u3_8910, u3_91011 = C1_CHPT * u3_F(mpi) * np.mean(eb_t[:3]), C1_CHPT * u3_F(mpi) * np.mean(eb_t[1:])
    s2_8910, s2_91011 = C1_CHPT * mpi**2 * np.mean(eb_t[:3]), C1_CHPT * mpi**2 * np.mean(eb_t[1:])
    print(f"      {nm}: U(3) bias=+{u3_8910:.5f} (window drift {u3_91011-u3_8910:+.5f}) | SU(2) bias=+{s2_8910:.5f} (drift {s2_91011-s2_8910:+.5f}) | pub fit-range sys={sy1:.4f}")

flatness_3ts = np.cosh(0.340 * A_24I / HBARC) - 1.0
decay_8_10 = 1.0 - np.exp(-0.340 * A_24I / HBARC)
print(f"    S-wave N(0)pi(0) GEVP plateau mimicry (24I-005): cosh(m_pi a)-1 = {100*flatness_3ts:.2f}% across 3 central tau, {100*decay_8_10:.1f}% decay t_f=8a->10a")

# =============================================================================
# 4. PILLAR 3: SCHWINGER NONLINEAR-E_z, NLO COVARIANT FV, ELECTRO-QUENCHING & BCNW
# =============================================================================
print("\n" + "-" * 78)
print("[3] PILLAR 3: Schwinger E_z, Guo-Meissner NLO FV, Electro-Quenching & BCNW")
print("-" * 78)

def S_schw_quad(xi):
    val, _ = integrate.quad(
        lambda u: np.exp(-u) * (1.0 - 2.0 * np.exp(-xi * u) / (1.0 + np.exp(-2.0 * xi * u))) / u,
        0.0, np.inf, epsrel=1e-13
    )
    return val

def S_schw(xi):
    if xi <= 0.0:
        return 0.0
    a = 1.0 / xi
    return np.log(4.0 / a) + 2.0 * (special.gammaln((a + 3.0) / 4.0) - special.gammaln((a + 1.0) / 4.0))

for xi_tst in [0.05, 0.338, 0.676, 1.0, 2.0]:
    assert abs(S_schw(xi_tst) - S_schw_quad(xi_tst)) < 1e-12
print("    Verified exact Schwinger Gamma identity S_Schw(xi) to <1e-12!")

for nm, mpi, mN, d1, s1, sy1, d2, s2, sy2 in BLUM26:
    xi1 = E0_24I / mpi**2; xi2 = 2.0 * E0_24I / mpi**2
    sh1 = C1_CHPT * u3_F(mpi) * S_schw(xi1); sh2 = C1_CHPT * u3_F(mpi) * S_schw(xi2)
    print(f"    Schwinger {nm}: xi1={xi1:.3f} (sh1={sh1:.5f}), xi2={xi2:.3f} (sh2={sh2:.5f}) | pred |d2|-|d1|={-(sh2-sh1):+.5f} vs obs {abs(d2)-abs(d1):+.5f}({np.hypot(s1,s2):.5f})")

_ns = np.arange(-5, 6)
_nx, _ny, _nz = np.meshgrid(_ns, _ns, _ns, indexing="ij")
_n2 = (_nx**2 + _ny**2 + _nz**2).ravel(); _n2 = _n2[_n2 > 0]
SHELL_N2, SHELL_M = np.unique(_n2, return_counts=True); SHELL_R = np.sqrt(SHELL_N2)
_yn, _yw = np.polynomial.legendre.leggauss(48)
_y = 0.5 * (_yn + 1.0); _wy = 0.5 * _yw

def delta_FV_GM(mpi, mN, L_fm):
    L = L_fm / HBARC
    d_lo = 2.0 * np.sum(SHELL_M * special.kv(0, L * mpi * SHELL_R))
    Cy = np.sqrt(_y**2 * mN**2 + (1.0 - _y) * mpi**2)
    z1 = (L * SHELL_R)[:, None] * Cy[None, :]
    integ = np.sum(((1.0 - _y)[None, :] / z1) * special.kv(1, z1) * _wy[None, :], axis=1)
    d_nlo = (mpi**2 * L**2) * np.sum(SHELL_M * SHELL_N2 * integ)
    return d_lo, d_nlo, d_lo + d_nlo

lo_chk, nlo_chk, _ = delta_FV_GM(0.138, 0.939, 5.0)
assert 0.18 < nlo_chk / lo_chk < 0.24
fv_24I005 = C1_CHPT * u3_F(0.340) * delta_FV_GM(0.340, 1.178, L_24I)[2]
fv_etmc = C1_CHPT * u3_F(ETMC20["mpi"]) * delta_FV_GM(ETMC20["mpi"], ETMC20["mN"], ETMC20["L"])[2]
print(f"    Validated Guo-Meissner NLO FV at m_pi=138 MeV, L=5 fm: NLO/LO = {nlo_chk/lo_chk:.3f} (1210.5887: ~0.20)")
print(f"    NLO FV shifts (subtracted from |d_n|): 24I-005 = +{fv_24I005:.5f}, ETMC cB211 = +{fv_etmc:.5f} e*fm")
print(f"    U(3) saturation 1 - F_U3(m_pi)/m_pi^2: 24I-005={100*(1-u3_F(0.340)/0.340**2):.1f}%, 24I-010={100*(1-u3_F(0.420)/0.420**2):.1f}%, 24I-020={100*(1-u3_F(0.576)/0.576**2):.1f}%")

def su3_loop_coeffs(D, F, bD, bF, Q_diag):
    def mat(entries):
        m = np.zeros((3, 3))
        for (i, j, v) in entries:
            m[i, j] = v
        return m
    B_basis = {
        "p": mat([(0, 2, 1.0)]), "n": mat([(1, 2, 1.0)]),
        "Sig+": mat([(0, 1, 1.0)]), "Sig-": mat([(1, 0, 1.0)]),
        "Sig0": mat([(0, 0, 1.0 / np.sqrt(2.0)), (1, 1, -1.0 / np.sqrt(2.0))]),
        "Lam": mat([(0, 0, 1.0 / np.sqrt(6.0)), (1, 1, 1.0 / np.sqrt(6.0)), (2, 2, -2.0 / np.sqrt(6.0))]),
        "Xi-": mat([(2, 0, 1.0)]), "Xi0": mat([(2, 1, 1.0)]),
    }
    Q = np.diag(Q_diag)
    mesons = [
        ("pi+", mat([(0, 1, 1.0)]), "pi"), ("pi-", mat([(1, 0, 1.0)]), "pi"),
        ("K+", mat([(0, 2, 1.0)]), "K"), ("K-", mat([(2, 0, 1.0)]), "K"),
        ("K0", mat([(1, 2, 1.0)]), "K"), ("K0bar", mat([(2, 1, 1.0)]), "K"),
    ]
    res = {}
    for ext in ["n", "p"]:
        Bext = B_basis[ext]
        c_pi = 0.0; c_K = 0.0
        for _, M, mtype in mesons:
            comm = Q @ M - M @ Q
            idx = np.nonzero(M)
            q_M = comm[idx[0][0], idx[1][0]] / M[idx[0][0], idx[1][0]]
            if abs(q_M) < 1e-12:
                continue
            Md = M.T
            for Bint in B_basis.values():
                g_ax = D * np.trace(Bint.T @ (Md @ Bext + Bext @ Md)) + F * np.trace(Bint.T @ (Md @ Bext - Bext @ Md))
                g_CP = bD * np.trace(Bext.T @ (M @ Bint + Bint @ M)) + bF * np.trace(Bext.T @ (M @ Bint - Bint @ M))
                if mtype == "pi":
                    c_pi += q_M * g_ax * g_CP
                else:
                    c_K += q_M * g_ax * g_CP
        res[ext] = (c_pi, c_K)
    return res

D_v, F_v, bD_v, bF_v = 0.804, 0.463, 0.066, -0.209
r_full = su3_loop_coeffs(D_v, F_v, bD_v, bF_v, [2.0 / 3.0, -1.0 / 3.0, -1.0 / 3.0])
r_eq = su3_loop_coeffs(D_v, F_v, bD_v, bF_v, [2.0 / 3.0, -1.0 / 3.0, 0.0])
dcK_n = r_eq["n"][1] - r_full["n"][1]; dcK_p = r_eq["p"][1] - r_full["p"][1]
dcK_analytic = -0.5 * (D_v - F_v) * (bD_v - bF_v) - (1.0 / 18.0) * (D_v + 3.0 * F_v) * (bD_v + 3.0 * bF_v)
assert abs(r_eq["n"][0] - r_full["n"][0]) < 1e-12 and abs(dcK_n - dcK_p) < 1e-12 and abs(dcK_n - dcK_analytic) < 1e-12
discK_phys = (M_PI_PHYS**2 / (8.0 * np.pi**2 * F_PI**2)) * HBARC * dcK_n * (1.0 + np.log(M_K_PHYS**2 / 1.0**2))
print(f"    SU(3) electro-quenching: c_pi INVARIANT, Delta c_K(n)=Delta c_K(p)={dcK_n:+.6f} => Delta d_N(phys)={discK_phys:+.5f} e*fm")

print("    BCNW 1/(2 chi_t V_4) topological-sampling parameter:")
for nm, mpi, V4_fm4, chi_meas in [
    ("24I-005 (Blum/Liang)", 0.340, L_24I**3 * (64 * A_24I), (3.1e-4)**0.25),
    ("24I-010 (Blum/Liang)", 0.420, L_24I**3 * (64 * A_24I), (4.4e-4)**0.25),
    ("Dragos M3 (410 MeV)",  0.4097, (32 * 0.0907)**3 * (64 * 0.0907), None),
    ("Dragos A3 (660 MeV)",  0.6604, (28 * 0.0684)**3 * (56 * 0.0684), None),
    ("ETMC cB211 (139 MeV)", 0.139, ETMC20["L"]**3 * (128 * ETMC20["a"]), None),
    ("PNDME a09m130 (138)",  0.1381, (64 * 0.0871)**3 * (96 * 0.0871), 0.1068),
    ("PNDME a06m135 (136)",  0.1356, (96 * 0.0570)**3 * (192 * 0.0570), 0.0893),
]:
    chi_use = chi_meas**4 if chi_meas is not None else 0.25 * F_PI**2 * u3_F(mpi)
    Q2 = chi_use * (V4_fm4 / HBARC**4)
    print(f"      {nm:24s}: <Q^2>={Q2:6.2f}, 1/(2 chi_t V_4) = {1.0/(2.0*Q2):.4f}")

# =============================================================================
# 5. PILLAR 4: STAT+SYS CHIRAL-LOG AUDIT & CONDITIONAL COMPATIBILITY MATRIX
# =============================================================================
print("\n" + "-" * 78)
print("[4] PILLAR 4: 2607.10606 Stat+Sys Chiral-Log Audit & Conditional Compatibility")
print("-" * 78)

def fit_lin(X, y, s, pidx=None, pval=None, perr=None):
    W = np.diag(1.0 / s**2)
    A = X.T @ W @ X; b = X.T @ W @ y
    if pidx is not None:
        A[pidx, pidx] += 1.0 / perr**2; b[pidx] += pval / perr**2
    cov = np.linalg.inv(A); th = cov @ b
    chi2 = float(np.sum(((y - X @ th) / s)**2))
    if pidx is not None:
        chi2 += float(((th[pidx] - pval) / perr)**2)
    dof = len(y) - X.shape[1] + (1 if pidx is not None else 0)
    return th, cov, chi2, dof

def fit_gls(X, y, C):
    Ci = np.linalg.inv(C)
    cov = np.linalg.inv(X.T @ Ci @ X)
    th = cov @ (X.T @ Ci @ y)
    r = y - X @ th
    chi2 = float(r @ Ci @ r)
    return th, cov, chi2

def wavg(vals, errs):
    w = 1.0 / errs**2
    mu = float(np.sum(w * vals) / np.sum(w))
    emu = float(1.0 / np.sqrt(np.sum(w)))
    chi2 = float(np.sum(((vals - mu) / errs)**2))
    return mu, emu, chi2, len(vals) - 1

def chi2_pval_and_sigma(chi2_val, dof):
    """Exact survival-function p-value (no cdf underflow) & two-sided Gaussian-equivalent sigma."""
    p = float(stats.chi2.sf(chi2_val, dof))
    sig_eq = float(stats.norm.isf(0.5 * p))
    return p, sig_eq

# 4a. ROUND-2 REQUEST 2: Stat+Sys headline chiral-log audit on Blum/He (2607.10606 Table III)
mpis_B = np.array([e[1] for e in BLUM26]); mNs_B = np.array([e[2] for e in BLUM26])
dn1_B = np.array([e[3] for e in BLUM26]); s1_stat = np.array([e[4] for e in BLUM26])
s1_sys = np.array([e[5] for e in BLUM26]); s1_tot = np.hypot(s1_stat, s1_sys)
dn2_B = np.array([e[6] for e in BLUM26]); s2_stat = np.array([e[7] for e in BLUM26])
s2_sys = np.array([e[8] for e in BLUM26]); s2_tot = np.hypot(s2_stat, s2_sys)
s1_tot_E = np.sqrt(s1_stat**2 + s1_sys**2 + (dn1_B - dn2_B)**2)
m2_B = mpis_B**2; ln_B = np.log(m2_B / M_N_PHYS**2)
X_B_su2 = np.column_stack([m2_B, m2_B * ln_B])
xp_chgd = np.array([M_PI_CHGD**2, M_PI_CHGD**2 * np.log(M_PI_CHGD**2 / M_N_PHYS**2)])

# Headline: STAT+SYS uncorrelated fit (Table III fit-range systematic added in quadrature)
th_B1_tot, cov_B1_tot, c2_B1_tot, _ = fit_lin(X_B_su2, dn1_B, s1_tot)
c1_B1_tot, ec1_B1_tot = float(th_B1_tot[1]), float(np.sqrt(cov_B1_tot[1, 1]))
z_c1_flag_tot = (c1_B1_tot - C1_CHPT) / np.hypot(ec1_B1_tot, EC1_CHPT)
z_c1_chiqcd_tot = (c1_B1_tot - C1_CHIQCD) / np.hypot(ec1_B1_tot, EC1_CHIQCD)
d1_tot_repro = float(xp_chgd @ th_B1_tot); e1_tot_repro = float(np.sqrt(xp_chgd @ cov_B1_tot @ xp_chgd))
assert abs(z_c1_flag_tot - 4.56) < 0.02 and abs(c1_B1_tot - 0.07844) < 1e-4

# Two-step error propagation (stat-weighted estimator + independent Table III sys)
th_B1_pub, cov_B1_pub, _, _ = fit_lin(X_B_su2, dn1_B, s1_stat)
th_B2_pub, cov_B2_pub, _, _ = fit_lin(X_B_su2, dn2_B, s2_stat)
d1_repro, e1_repro = float(xp_chgd @ th_B1_pub), float(np.sqrt(xp_chgd @ cov_B1_pub @ xp_chgd))
d2_repro, e2_repro = float(xp_chgd @ th_B2_pub), float(np.sqrt(xp_chgd @ cov_B2_pub @ xp_chgd))
assert abs(d1_repro - (-0.0050)) < 0.0001 and abs(d2_repro - (-0.0043)) < 0.0001
c1_B1_st, ec1_B1_st = float(th_B1_pub[1]), float(np.sqrt(cov_B1_pub[1, 1]))
z_c1_flag_st = (c1_B1_st - C1_CHPT) / np.hypot(ec1_B1_st, EC1_CHPT)
z_c1_chiqcd_st = (c1_B1_st - C1_CHIQCD) / np.hypot(ec1_B1_st, EC1_CHIQCD)
assert abs(z_c1_flag_st - 5.32) < 0.02

P_st = cov_B1_pub @ X_B_su2.T @ np.diag(1.0 / s1_stat**2)
ec1_sys_2step = float(np.sqrt(np.sum((P_st[1, :] * s1_sys)**2)))
ec1_tot_2step = float(np.hypot(ec1_B1_st, ec1_sys_2step))
ed1_sys_2step = float(np.sqrt(np.sum(((xp_chgd @ P_st) * s1_sys)**2)))
z_c1_flag_2step = (c1_B1_st - C1_CHPT) / np.hypot(ec1_tot_2step, EC1_CHPT)
z_c1_chiqcd_2step = (c1_B1_st - C1_CHIQCD) / np.hypot(ec1_tot_2step, EC1_CHIQCD)
assert abs(z_c1_flag_2step - 4.61) < 0.02

def equicorr_cov(sig, rho):
    R = np.full((len(sig), len(sig)), rho, dtype=float)
    np.fill_diagonal(R, 1.0)
    return np.outer(sig, sig) * R

# Sensitivity checks: correlated fit-range sys (rho_sys = 0.0, 0.3, 0.5, 0.8, 1.0), worst-case sign shift, +|d1-d2|, and |n_z|=2 stat+sys
rho_sys_scan = {}
for rho_s in [0.0, 0.3, 0.5, 0.8, 1.0]:
    C_s = np.diag(s1_stat**2) + equicorr_cov(s1_sys, rho_s)
    th_s, cov_s, _ = fit_gls(X_B_su2, dn1_B, C_s)
    c1_s, ec1_s = float(th_s[1]), float(np.sqrt(cov_s[1, 1]))
    zf_s = (c1_s - C1_CHPT) / np.hypot(ec1_s, EC1_CHPT)
    zc_s = (c1_s - C1_CHIQCD) / np.hypot(ec1_s, EC1_CHIQCD)
    dn_s, edn_s = float(xp_chgd @ th_s), float(np.sqrt(xp_chgd @ cov_s @ xp_chgd))
    rho_sys_scan[rho_s] = (c1_s, ec1_s, zf_s, zc_s, dn_s, edn_s)
assert rho_sys_scan[0.0][2] < rho_sys_scan[0.3][2] < rho_sys_scan[0.5][2] < rho_sys_scan[0.8][2] < rho_sys_scan[1.0][2]
c1_B1_corr, ec1_B1_corr, z_c1_flag_corr, z_c1_chiqcd_corr, dn_B1_corr, edn_B1_corr = rho_sys_scan[1.0]

c1_shifts = [float(P_st[1, :] @ (dn1_B + np.array(sgn) * s1_sys)) for sgn in product([-1, 1], repeat=3)]
c1_min_adv = min(c1_shifts)
z_c1_min_adv = (c1_min_adv - C1_CHPT) / np.hypot(ec1_B1_st, EC1_CHPT)

th_B1_E, cov_B1_E, _, _ = fit_lin(X_B_su2, dn1_B, s1_tot_E)
c1_B1_E, ec1_B1_E = float(th_B1_E[1]), float(np.sqrt(cov_B1_E[1, 1]))
z_c1_flag_E = (c1_B1_E - C1_CHPT) / np.hypot(ec1_B1_E, EC1_CHPT)
z_c1_chiqcd_E = (c1_B1_E - C1_CHIQCD) / np.hypot(ec1_B1_E, EC1_CHIQCD)
dn_B1_E, edn_B1_E = float(xp_chgd @ th_B1_E), float(np.sqrt(xp_chgd @ cov_B1_E @ xp_chgd))

th_B2_tot, cov_B2_tot, _, _ = fit_lin(X_B_su2, dn2_B, s2_tot)
c1_B2_tot, ec1_B2_tot = float(th_B2_tot[1]), float(np.sqrt(cov_B2_tot[1, 1]))
z_c1_flag_B2_tot = (c1_B2_tot - C1_CHPT) / np.hypot(ec1_B2_tot, EC1_CHPT)
z_c1_chiqcd_B2_tot = (c1_B2_tot - C1_CHIQCD) / np.hypot(ec1_B2_tot, EC1_CHIQCD)
dn_B2_tot, edn_B2_tot = float(xp_chgd @ th_B2_tot), float(np.sqrt(xp_chgd @ cov_B2_tot @ xp_chgd))
z_c1_flag_B2_st = (th_B2_pub[1] - C1_CHPT) / np.hypot(np.sqrt(cov_B2_pub[1, 1]), EC1_CHPT)

print("    [REQUEST 2a] 2607.10606 Table III chiral-log audit (HEADLINE = stat+sys):")
print(f"      HEADLINE |n_z|=1 (stat+sys uncorr):     c1=+{c1_B1_tot:.4f}({ec1_B1_tot:.4f}) [{c1_B1_tot/C1_CHPT:.2f}x FLAG] -> {z_c1_flag_tot:.2f} sig vs FLAG, {z_c1_chiqcd_tot:.2f} sig vs chiQCD stat [d_n(139.6)={d1_tot_repro:+.5f}({e1_tot_repro:.5f})]")
print(f"      2-step (stat-wt + indep Tab.III sys):   c1=+{c1_B1_st:.4f}({ec1_B1_st:.4f})_st({ec1_sys_2step:.4f})_sy [tot {ec1_tot_2step:.4f}] -> {z_c1_flag_2step:.2f} sig vs FLAG, {z_c1_chiqcd_2step:.2f} sig vs chiQCD [d_n={d1_repro:+.5f}({e1_repro:.5f})_st({ed1_sys_2step:.5f})_sy]")
print("      Correlated fit-range sys scan (GLS, rho_sys across the 3 ensembles; rho=0 is conservative lower bound):")
for rho_s in [0.0, 0.3, 0.5, 0.8, 1.0]:
    c1_s, ec1_s, zf_s, zc_s, dn_s, edn_s = rho_sys_scan[rho_s]
    print(f"        rho_sys={rho_s:.1f}: c1=+{c1_s:.4f}({ec1_s:.4f}) -> {zf_s:.2f} sig vs FLAG, {zc_s:.2f} sig vs chiQCD [d_n(139.6)={dn_s:+.5f}({edn_s:.5f})]")
print(f"      Worst-case adversarial sign shift:      c1=+{c1_min_adv:.4f} -> {z_c1_min_adv:.2f} sig vs FLAG")
print(f"      Sensitivity |n_z|=1 (+|d1-d2| in quad): c1=+{c1_B1_E:.4f}({ec1_B1_E:.4f}) -> {z_c1_flag_E:.2f} sig vs FLAG, {z_c1_chiqcd_E:.2f} sig vs chiQCD [d_n={dn_B1_E:+.5f}({edn_B1_E:.5f})]")
print(f"      Sensitivity |n_z|=2 (stat+sys uncorr):  c1=+{c1_B2_tot:.4f}({ec1_B2_tot:.4f}) [{c1_B2_tot/C1_CHPT:.2f}x FLAG] -> {z_c1_flag_B2_tot:.2f} sig vs FLAG ({z_c1_flag_B2_st:.2f} stat-only), {z_c1_chiqcd_B2_tot:.2f} sig vs chiQCD [d_n={dn_B2_tot:+.5f}({edn_B2_tot:.5f})]")
print(f"      Secondary ref |n_z|=1 (STAT-ONLY repro): c1=+{c1_B1_st:.4f}({ec1_B1_st:.4f})_stat [{c1_B1_st/C1_CHPT:.2f}x FLAG] -> {z_c1_flag_st:.2f} sig vs FLAG, {z_c1_chiqcd_st:.2f} sig vs chiQCD stat")
print(f"        (Reproduces 2607.10606 stat-only extrap at 139.57 MeV: |n_z|=1 {d1_repro:+.5f}({e1_repro:.5f}), |n_z|=2 {d2_repro:+.5f}({e2_repro:.5f}))")

# Precompute base (Schwinger / CDER / Slab + NLO-FV, NO Npi) AND LO P-wave Npi shifts for ALL 5 datasets
F_B = np.array([u3_F(m) for m in mpis_B]); F_p = u3_F(M_PI_PHYS)
m2p = M_PI_PHYS**2; lnp = np.log(m2p / M_N_PHYS**2)
rec_B = -0.5 * np.pi * (mpis_B / M_N_PHYS); rec_p = -0.5 * np.pi * (M_PI_PHYS / M_N_PHYS)

dn_B_base = np.zeros(3); sh_B_npi_u3 = np.zeros(3); sh_B_npi_su2 = np.zeros(3)
for i, (nm, mpi, mN, d1, s1, sy1, *_) in enumerate(BLUM26):
    F = u3_F(mpi)
    dn_B_base[i] = d1 - C1_CHPT * F * S_schw(E0_24I / mpi**2) + C1_CHPT * F * delta_FV_GM(mpi, mN, L_24I)[2]
    ebg = np.mean([E_BG_FV_pair(tau * A_24I / HBARC, (tf - tau) * A_24I / HBARC, mpi, L_24I)
                   for tf in [8, 9, 10] for tau in [0.5 * tf - 1, 0.5 * tf, 0.5 * tf + 1]])
    sh_B_npi_u3[i] = C1_CHPT * F * ebg
    sh_B_npi_su2[i] = C1_CHPT * mpi**2 * ebg

models_B_full = [
    ("M1: SU(2) free (pub-like)",         np.column_stack([m2_B, m2_B * ln_B]),                     np.array([m2p, m2p * lnp]),                   None, 2),
    ("M2: SU(2) + g0 prior",              np.column_stack([m2_B, m2_B * ln_B]),                     np.array([m2p, m2p * lnp]),                   1,    2),
    ("M4: U(3) sat + g0 prior",           np.column_stack([F_B, F_B * ln_B]),                       np.array([F_p, F_p * lnp]),                   1,    2),
    ("M5: U(3) + NLO recoil + g0 prior",  np.column_stack([F_B, F_B * (ln_B + rec_B)]),             np.array([F_p, F_p * (lnp + rec_p)]),         1,    2),
    ("M6: U(3)+NLO+NNLO m^4 + g0 prior",  np.column_stack([F_B, F_B * (ln_B + rec_B), F_B * m2_B]), np.array([F_p, F_p * (lnp + rec_p), F_p*m2p]), 1,    3),
    ("M7: SU(2)+NLO+NNLO m^4 + g0 prior", np.column_stack([m2_B, m2_B * (ln_B + rec_B), m2_B**2]),  np.array([m2p, m2p * (lnp + rec_p), m2p**2]),  1,    3),
    ("M8: U(3)+NLO+offset + g0 prior",    np.column_stack([F_B, F_B * (ln_B + rec_B), np.ones(3)]), np.array([F_p, F_p * (lnp + rec_p), 0.0]),     1,    3),
]
print("\n    2607.10606 |n_z|=1 (Schwinger + NLO-FV base, S0, stat+sys) chiral-model suite:")
for nm, X, xp, pidx, kpar in models_B_full:
    th, cov, chi2, dof = fit_lin(X, dn_B_base, s1_tot, pidx, C1_CHPT if pidx is not None else None, EC1_CHPT if pidx is not None else None)
    v, ev = float(xp @ th), float(np.sqrt(xp @ cov @ xp))
    pval = float(stats.chi2.sf(chi2, dof))
    print(f"      {nm:35s}: d_n={v:+.5f}({ev:.5f}), chi2/dof={chi2:5.2f}/{dof} (p={pval:.4g})")

# Liang base & Npi shifts
R10_GeV_inv = (10.0 * A_24I) / HBARC
dn_L_base = np.zeros(3); dp_L_base = np.zeros(3)
sL_stat = np.zeros(3); sL_tot = np.zeros(3); sL_tot21 = np.zeros(3); edp_L_stat = np.zeros(3)
sh_L_npi_u3 = np.zeros(3); sh_L_npi_su2 = np.zeros(3)
for i, (nm, ms, mv, mN, dL, eL, dpL, edpL) in enumerate(LIANG23_UNITARY):
    F = u3_F(mv); fv = delta_FV_GM(mv, mN, L_24I)[2]
    dn_L_base[i] = dL - C1_CHPT * F * T_4D(mv * R9_GeV_inv) + C1_CHPT * F * fv
    dp_L_base[i] = dpL + C1_CHPT * F * T_4D(mv * R10_GeV_inv) - C1_CHPT * F * fv
    sL_stat[i] = eL
    sL_tot[i] = np.hypot(eL, 0.164 * abs(dL))    # 13% 2-state (+) 10% Q^2 (non-CDER, non-chiral)
    sL_tot21[i] = np.hypot(eL, 0.21 * abs(dL))   # full published 21% total systematic
    edp_L_stat[i] = edpL
    eff = np.mean([E_FF_FV(0.5 * tf * A_24I / HBARC, 0.5 * tf * A_24I / HBARC, mv, L_24I) for tf in [6, 7, 8]])
    sh_L_npi_u3[i] = C1_CHPT * F * eff
    sh_L_npi_su2[i] = C1_CHPT * mv**2 * eff

# Dragos base & Npi shifts (exact Tables VII & VIII ts_min/a={6,7,4,3,4,10} and Fig. 14 t_sep/a={14,14,14,10,10,19})
dn_D_base = np.zeros(6); dp_D_base = np.zeros(6)
sh_D_npi_u3 = np.zeros(6); sh_D_npi_su2 = np.zeros(6)
for i, (nm, a, La, mpi, mN, ts, tsep_a, dn, edn, dp, edp) in enumerate(DRAGOS19):
    F = u3_F(mpi); L = a * La; fv = delta_FV_GM(mpi, mN, L)[2]
    tsl = T_slab(mpi * (ts * a) / HBARC)
    dn_D_base[i] = dn - C1_CHPT * F * tsl + C1_CHPT * F * fv
    dp_D_base[i] = dp + C1_CHPT * F * tsl - C1_CHPT * F * fv
    eff = E_FF_FV(0.5 * (tsep_a * a) / HBARC, 0.5 * (tsep_a * a) / HBARC, mpi, L)
    sh_D_npi_u3[i] = C1_CHPT * F * eff
    sh_D_npi_su2[i] = C1_CHPT * mpi**2 * eff

# ETMC FV & Npi shift
sh_E_fv = C1_CHPT * u3_F(ETMC20["mpi"]) * delta_FV_GM(ETMC20["mpi"], ETMC20["mN"], ETMC20["L"])[2]
eff_E = E_FF_FV(0.5 * ETMC20["tsep"] / HBARC, 0.5 * ETMC20["tsep"] / HBARC, ETMC20["mpi"], ETMC20["L"])
sh_E_npi_u3 = C1_CHPT * u3_F(ETMC20["mpi"]) * eff_E
sh_E_npi_su2 = C1_CHPT * ETMC20["mpi"]**2 * eff_E

# PNDME secondary g0-constrained check on 7 Figs. 16-17 continuum-shifted points
m_P = np.array([e[4] for e in PNDME21_ENS]); m2_P = m_P**2; ln_P = np.log(m2_P / M_N_PHYS**2)
dn_P = np.array([e[7] for e in PNDME21_ENS]); edn_P = np.array([e[8] for e in PNDME21_ENS])
dp_P = np.array([e[9] for e in PNDME21_ENS]); edp_P = np.array([e[10] for e in PNDME21_ENS])
th_Pn, cov_Pn, c2_Pn, dof_Pn = fit_lin(np.column_stack([m2_P, m2_P * ln_P]), dn_P, edn_P, 1, C1_CHPT, EC1_CHPT)
th_Pp, cov_Pp, c2_Pp, dof_Pp = fit_lin(np.column_stack([m2_P, m2_P * ln_P]), dp_P, edp_P, 1, -C1_CHPT, EC1_CHPT)
xp_su2 = np.array([m2p, m2p * lnp])
print(f"\n    PNDME (2101.07230 Figs. 16-17) secondary g0-constrained check:")
print(f"      d_n={xp_su2@th_Pn:+.5f}({np.sqrt(xp_su2@cov_Pn@xp_su2):.5f}) [chi2/dof={c2_Pn:.2f}/{dof_Pn}], d_p={xp_su2@th_Pp:+.5f}({np.sqrt(xp_su2@cov_Pp@xp_su2):.5f}) [chi2/dof={c2_Pp:.2f}/{dof_Pp}]")

# Published raw physical-point baseline (neutron & proton, rho=0 and rho=0.5)
pub_vals_n = np.array([-0.00152, -0.00090, -0.00300, -0.00148, -0.00500])
pub_errs_n = np.array([0.00071, 0.00240, np.hypot(0.007, 0.020), np.hypot(0.00014, 0.00031), np.hypot(0.0004, 0.0008)])
mu_ff_pub, e_ff_pub, c2_ff_pub, _ = wavg(pub_vals_n[:4], pub_errs_n[:4])
mu_all_pub, e_all_pub, c2_all_pub, _ = wavg(pub_vals_n, pub_errs_n)
tens_pub = abs(pub_vals_n[4] - mu_ff_pub) / np.hypot(pub_errs_n[4], e_ff_pub)
C_pub05 = np.diag(pub_errs_n**2); C_pub05[3, 4] = C_pub05[4, 3] = 0.5 * pub_errs_n[3] * pub_errs_n[4]
Ci_pub05 = np.linalg.inv(C_pub05); ones5 = np.ones(5)
var_pub05 = float(1.0 / (ones5 @ Ci_pub05 @ ones5))
mu_pub05 = float(var_pub05 * (ones5 @ Ci_pub05 @ pub_vals_n))
w_ff_pub = 1.0 / pub_errs_n[:4]**2; w_ff_pub /= np.sum(w_ff_pub)
v_pub = np.append(-w_ff_pub, 1.0)
tens_pub05 = abs(float(v_pub @ pub_vals_n)) / np.sqrt(float(v_pub @ C_pub05 @ v_pub))
pub_vals_p = np.array([+0.00110, +0.02400, +0.00380])
pub_errs_p = np.array([0.00100, np.hypot(0.010, 0.030), np.hypot(0.00110, 0.00080)])
mu_ff_pub_p, e_ff_pub_p, c2_ff_pub_p, _ = wavg(pub_vals_p, pub_errs_p)
assert abs(tens_pub - 3.73) < 0.02 and abs(tens_pub05 - 4.37) < 0.02
print(f"\n    PUBLISHED BASELINE (no corrections):")
print(f"      FF avg d_n (4 indep): {mu_ff_pub:+.5f}({e_ff_pub:.5f}) [chi2/3={c2_ff_pub:.2f}] | BG-E: -0.00500(0.00089)")
print(f"      All-5 d_n: uncorr(rho=0)={mu_all_pub:+.5f}({e_all_pub:.5f}), GLS(rho=0.5)={mu_pub05:+.5f}({np.sqrt(var_pub05):.5f}) | BG vs FF tension: {tens_pub:.2f} sig (rho=0) / {tens_pub05:.2f} sig (rho=0.5)")
print(f"      FF avg d_p (3 indep): {mu_ff_pub_p:+.5f}({e_ff_pub_p:.5f}) [chi2/2={c2_ff_pub_p:.2f}; PDG-scaled err {e_ff_pub_p*np.sqrt(c2_ff_pub_p/2):.5f}]")

# 4b. Full Conditional Compatibility Matrix across Npi Subtraction Scenarios (ALL 3 24I ensembles + exact chi^2)
mpis_L = np.array([e[2] for e in LIANG23_UNITARY]); F_L = np.array([u3_F(m) for m in mpis_L]); ln_L = np.log(mpis_L**2 / M_N_PHYS**2)
a_D = np.array([e[1] for e in DRAGOS19]); mpi_D = np.array([e[3] for e in DRAGOS19])
edn_D = np.array([e[8] for e in DRAGOS19]); edp_D = np.array([e[10] for e in DRAGOS19])
F_D = np.array([u3_F(m) for m in mpi_D]); ln_D = np.log(mpi_D**2 / M_N_PHYS**2)
xp_u3 = np.array([F_p, F_p * lnp]); xp_Da = np.array([F_p, F_p * lnp, 0.0])

def evaluate_scenario(label, r_const, r_2st, r_bg, scaling="U3", etmc_sign=-1.0):
    sh_B = sh_B_npi_u3 if scaling == "U3" else sh_B_npi_su2
    sh_L = sh_L_npi_u3 if scaling == "U3" else sh_L_npi_su2
    sh_D = sh_D_npi_u3 if scaling == "U3" else sh_D_npi_su2
    sh_E = sh_E_npi_u3 if scaling == "U3" else sh_E_npi_su2

    # 1. Same-ensemble 24I test (all 3 ensembles + exact combined chi^2(3 dof), p-val, Gaussian-equiv sigma)
    dB = dn_B_base - r_bg * sh_B
    dL = dn_L_base - r_2st * sh_L
    zs = [abs(dB[i] - dL[i]) / np.hypot(s1_tot[i], sL_tot[i]) for i in range(3)]
    c2_24I = float(sum(z**2 for z in zs))
    p_24I, sig_24I = chi2_pval_and_sigma(c2_24I, 3)

    # 2. Blum/He 2607.10606 free c1 (stat+sys) & AIC (M4-M7) physical point
    th_free, cov_free, _, _ = fit_lin(X_B_su2, dB, s1_tot)
    c1_B, ec1_B = float(th_free[1]), float(np.sqrt(cov_free[1, 1]))
    z_c1_B_flag = (c1_B - C1_CHPT) / np.hypot(ec1_B, EC1_CHPT)
    models = [
        (np.column_stack([F_B, F_B * ln_B]),                     np.array([F_p, F_p * lnp]),                   2),
        (np.column_stack([F_B, F_B * (ln_B + rec_B)]),           np.array([F_p, F_p * (lnp + rec_p)]),         2),
        (np.column_stack([F_B, F_B * (ln_B + rec_B), F_B * m2_B]), np.array([F_p, F_p * (lnp + rec_p), F_p*m2p]), 3),
        (np.column_stack([m2_B, m2_B * (ln_B + rec_B), m2_B**2]), np.array([m2p, m2p * (lnp + rec_p), m2p**2]), 3),
    ]
    vs, es, aics = [], [], []
    for X, xp, k in models:
        th, cov, c2, _ = fit_lin(X, dB, s1_tot, 1, C1_CHPT, EC1_CHPT)
        vs.append(float(xp @ th)); es.append(float(np.sqrt(xp @ cov @ xp))); aics.append(c2 + 2 * k)
    aics = np.array(aics); w = np.exp(-0.5 * (aics - np.min(aics))); w /= np.sum(w)
    vs = np.array(vs); es = np.array(es)
    dB_p = float(np.sum(w * vs))
    eB_stat = float(np.sqrt(np.sum(w * es**2)))
    eB_mod = float(np.sqrt(np.sum(w * (vs - dB_p)**2)))
    eB_disc = 0.15 * abs(dB_p)
    eB_esc = 0.00050
    eB_tot = float(np.sqrt(eB_stat**2 + eB_mod**2 + eB_disc**2 + eB_esc**2))

    # 3. Liang physical point (neutron & proton)
    th_Ln, cov_Ln, _, _ = fit_lin(np.column_stack([F_L, F_L * ln_L]), dL, sL_stat, 1, C1_CHPT, EC1_CHPT)
    dL_n = float(xp_u3 @ th_Ln); eL_n_st = float(np.sqrt(xp_u3 @ cov_Ln @ xp_u3))
    eL_n_sy = float(np.sqrt((0.13*dL_n)**2 + (0.10*dL_n)**2 + (0.05*dL_n)**2 + (0.15*dL_n)**2 + discK_phys**2))
    eL_n_tot = float(np.hypot(eL_n_st, eL_n_sy))

    dpL = dp_L_base + r_2st * sh_L
    th_Lp, cov_Lp, _, _ = fit_lin(np.column_stack([F_L, F_L * ln_L]), dpL, edp_L_stat, 1, -C1_CHPT, EC1_CHPT)
    dL_p = float(xp_u3 @ th_Lp); eL_p_st = float(np.sqrt(xp_u3 @ cov_Lp @ xp_u3))
    eL_p_sy = float(np.sqrt((0.13*dL_p)**2 + (0.10*dL_p)**2 + (0.05*dL_p)**2 + (0.15*dL_p)**2 + discK_phys**2))
    eL_p_tot = float(np.hypot(eL_p_st, eL_p_sy))

    # 4. Dragos physical point (neutron & proton)
    dD_n_arr = dn_D_base - r_const * sh_D
    th_Dn_a2, cov_Dn_a2, _, _ = fit_lin(np.column_stack([F_D, F_D * ln_D, a_D**2]), dD_n_arr, edn_D, 1, C1_CHPT, EC1_CHPT)
    th_Dn_a1, _, _, _ = fit_lin(np.column_stack([F_D, F_D * ln_D, a_D]), dD_n_arr, edn_D, 1, C1_CHPT, EC1_CHPT)
    dD_n = float(xp_Da @ th_Dn_a2); eD_n_st = float(np.sqrt(xp_Da @ cov_Dn_a2 @ xp_Da))
    eD_n_sy = float(np.hypot(abs(float(xp_Da @ th_Dn_a1) - dD_n), 0.20 * abs(dD_n)))
    eD_n_tot = float(np.hypot(eD_n_st, eD_n_sy))

    dD_p_arr = dp_D_base + r_const * sh_D
    th_Dp_a2, cov_Dp_a2, _, _ = fit_lin(np.column_stack([F_D, F_D * ln_D, a_D**2]), dD_p_arr, edp_D, 1, -C1_CHPT, EC1_CHPT)
    th_Dp_a1, _, _, _ = fit_lin(np.column_stack([F_D, F_D * ln_D, a_D]), dD_p_arr, edp_D, 1, -C1_CHPT, EC1_CHPT)
    dD_p = float(xp_Da @ th_Dp_a2); eD_p_st = float(np.sqrt(xp_Da @ cov_Dp_a2 @ xp_Da))
    eD_p_sy = float(np.hypot(abs(float(xp_Da @ th_Dp_a1) - dD_p), 0.20 * abs(dD_p)))
    eD_p_tot = float(np.hypot(eD_p_st, eD_p_sy))

    # 5. ETMC physical point
    dE_n = etmc_sign * ETMC20["dn_sp_abs"] + sh_E_fv - r_const * sh_E
    eE_n_tot = float(np.hypot(ETMC20["edn_sp"], (1.0 - r_const) * sh_E))

    # 6. Physical-point combinations (FF 4-group & All-5 GLS at rho=0.0, 0.5)
    vals_n = np.array([dD_n, dE_n, -0.00300, dL_n, dB_p])
    errs_n = np.array([eD_n_tot, eE_n_tot, np.hypot(0.007, 0.020), eL_n_tot, eB_tot])
    mu_ff_n, e_ff_n, c2_ff_n, _ = wavg(vals_n[:4], errs_n[:4])
    tens_00 = abs(dB_p - mu_ff_n) / np.hypot(eB_tot, e_ff_n)

    C = np.diag(errs_n**2); C[3, 4] = C[4, 3] = 0.5 * errs_n[3] * errs_n[4]
    Ci = np.linalg.inv(C); ones = np.ones(5)
    var_05 = float(1.0 / (ones @ Ci @ ones))
    mu_05 = float(var_05 * (ones @ Ci @ vals_n))
    c2_05 = float((vals_n - mu_05) @ Ci @ (vals_n - mu_05))
    w_ff = 1.0 / errs_n[:4]**2; w_ff /= np.sum(w_ff)
    v = np.append(-w_ff, 1.0)
    tens_05 = abs(float(v @ vals_n)) / np.sqrt(float(v @ C @ v))

    # Proton 3-group FF average
    vals_p = np.array([dD_p, +0.02400, dL_p])
    errs_p = np.array([eD_p_tot, np.hypot(0.010, 0.030), eL_p_tot])
    mu_ff_p, e_ff_p, c2_ff_p, _ = wavg(vals_p, errs_p)

    return {
        "label": label, "dB_ens": dB, "dL_ens": dL, "zs": zs, "c2_24I": c2_24I, "p_24I": p_24I, "sig_24I": sig_24I,
        "c1_B": c1_B, "ec1_B": ec1_B, "z_c1_B_flag": z_c1_B_flag, "dB_p": dB_p, "eB_tot": eB_tot,
        "eB_parts": (eB_stat, eB_mod, eB_disc, eB_esc),
        "dD_n": dD_n, "eD_n": eD_n_tot, "dL_n": dL_n, "eL_n": eL_n_tot, "dE_n": dE_n, "eE_n": eE_n_tot,
        "mu_ff_n": mu_ff_n, "e_ff_n": e_ff_n, "c2_ff_n": c2_ff_n, "p_ff_n": float(stats.chi2.sf(c2_ff_n, 3)),
        "mu_05": mu_05, "e_05": np.sqrt(var_05), "c2_05": c2_05, "p_05": float(stats.chi2.sf(c2_05, 4)),
        "tens_00": tens_00, "tens_05": tens_05,
        "dD_p": dD_p, "eD_p": eD_p_tot, "dL_p": dL_p, "eL_p": eL_p_tot,
        "mu_ff_p": mu_ff_p, "e_ff_p": e_ff_p, "c2_ff_p": c2_ff_p, "p_ff_p": float(stats.chi2.sf(c2_ff_p, 2)),
        "vals_n": vals_n, "errs_n": errs_n,
    }

# Raw same-ensemble 24I baselines (no corrections) — exact survival p-values & Gaussian-equivalent sigma!
print("\n    [REQUEST 2b] RAW same-ensemble 24I baselines (all 3 ensembles + combined chi^2(3 dof)):")
for lbl_r, sB_r, sL_r in [
    ("Raw |n_z|=1 vs Liang (stat-only)",        s1_tot,   sL_stat),
    ("Raw |n_z|=1 vs Liang (+16.4% non-CDER)",  s1_tot,   sL_tot),
    ("Raw |n_z|=1 vs Liang (+21% total sys)",   s1_tot,   sL_tot21),
    ("Raw |n_z|=1 (+|d1-d2|) vs Liang (+21%)",  s1_tot_E, sL_tot21),
]:
    zs_r = [abs(BLUM26[i][3] - LIANG23_UNITARY[i][4]) / np.hypot(sB_r[i], sL_r[i]) for i in range(3)]
    c2_r = float(sum(z**2 for z in zs_r))
    p_r, sig_r = chi2_pval_and_sigma(c2_r, 3)
    print(f"      {lbl_r:40s}: z=({zs_r[0]:.2f}, {zs_r[1]:.2f}, {zs_r[2]:.2f}) | chi2/3={c2_r:6.2f} (p={p_r:.2e}, {sig_r:.2f} sig eq)")

# Also report 2607.10606 vs 2311.06106 (confounded BG-E comparison on 24I-005 and 24I-010, uncorr stat+sys ref)
print("\n    [REQUEST 1] Confounded 24I BG-E comparison (2607.10606 |n_z|=1 vs 2311.06106 prelim stat-only):")
for i, nm in enumerate(["24I-005", "24I-010"]):
    dB_v, sB_v = BLUM26[i][3], s1_tot[i]
    dH_v, sH_v = HE23_SINGLEPROJ[nm]
    z_BH = abs(dB_v - dH_v) / np.hypot(sB_v, sH_v)
    print(f"      {nm}: 2607.10606={dB_v:+.4f}({sB_v:.4f}) vs 2311.06106={dH_v:+.4f}({sH_v:.4f})_stat | ratio={abs(dB_v/dH_v):.2f}x | uncorr diff={z_BH:.2f} sig (same configs; differs in GEVP, t_gf, fit form & sign conv)")

print("\n    Conditional Compatibility Matrix across Npi Subtraction Scenarios:")
scenarios = [
    evaluate_scenario("S0: Published ESC complete (r=0)",              0.0, 0.0, 0.0, "U3"),
    evaluate_scenario("S1: Consistent 100% LO P-wave Npi (U3)",      1.0, 1.0, 1.0, "U3"),
    evaluate_scenario("S2: Method-matched (r_c=1, r_2st=0.5, r_B=1)",1.0, 0.5, 1.0, "U3"),
    evaluate_scenario("S3: Consistent 50% LO P-wave Npi (U3)",       0.5, 0.5, 0.5, "U3"),
    evaluate_scenario("S4: Asymmetric bound (r_FF=1, r_BG=0)",       1.0, 1.0, 0.0, "U3"),
    evaluate_scenario("S1-SU2: Consistent 100% LO Npi (SU2-scaled)", 1.0, 1.0, 1.0, "SU2"),
]
for sc in scenarios:
    est, emd, edc, ees = sc["eB_parts"]
    print(f"\n      [{sc['label']}]")
    print(f"        24I same-ens: B=({sc['dB_ens'][0]:+.5f},{sc['dB_ens'][1]:+.5f},{sc['dB_ens'][2]:+.5f}) vs L=({sc['dL_ens'][0]:+.5f},{sc['dL_ens'][1]:+.5f},{sc['dL_ens'][2]:+.5f})")
    print(f"          z=({sc['zs'][0]:.2f}, {sc['zs'][1]:.2f}, {sc['zs'][2]:.2f}) | chi2/3={sc['c2_24I']:.1f} (p={sc['p_24I']:.2e}, {sc['sig_24I']:.2f} sig eq)")
    print(f"        Blum free c1={sc['c1_B']:+.4f}({sc['ec1_B']:.4f}) [{sc['z_c1_B_flag']:.2f} sig vs FLAG] | phys BG-E={sc['dB_p']:+.5f}({est:.5f})_st({emd:.5f})_md({edc:.5f})_dc({ees:.5f})_es = {sc['dB_p']:+.5f}({sc['eB_tot']:.5f})")
    print(f"        FF phys d_n: Dragos={sc['dD_n']:+.5f}({sc['eD_n']:.5f}), Liang={sc['dL_n']:+.5f}({sc['eL_n']:.5f}), ETMC={sc['dE_n']:+.5f}({sc['eE_n']:.5f})")
    print(f"        => FF avg d_n={sc['mu_ff_n']:+.5f}({sc['e_ff_n']:.5f}) [chi2/3={sc['c2_ff_n']:.2f}, p={sc['p_ff_n']:.3f}] | All-5 GLS(0.5)={sc['mu_05']:+.5f}({sc['e_05']:.5f}) [chi2/4={sc['c2_05']:.2f}, p={sc['p_05']:.3f}]")
    print(f"        => Phys BG vs FF tension: {sc['tens_00']:.2f} sig (rho=0), {sc['tens_05']:.2f} sig (rho=0.5)")
    d0 = 0.5 * (sc["mu_ff_p"] + sc["mu_05"]); d1 = 0.5 * (sc["mu_ff_p"] - sc["mu_05"])
    ed01 = 0.5 * np.hypot(sc["e_ff_p"], sc["e_05"])
    print(f"        => FF phys d_p: Dragos={sc['dD_p']:+.5f}({sc['eD_p']:.5f}), Liang={sc['dL_p']:+.5f}({sc['eL_p']:.5f}) | FF avg d_p={sc['mu_ff_p']:+.5f}({sc['e_ff_p']:.5f}) [chi2/2={sc['c2_ff_p']:.2f}, p={sc['p_ff_p']:.3f}]")
    print(f"        => Isospin: d_0={d0:+.5f}({ed01:.5f}), d_1={d1:+.5f}({ed01:.5f}), d_p/|d_n|={sc['mu_ff_p']/abs(sc['mu_05']):.2f}")

# S0 same-ensemble 24I sensitivity (adding |d1-d2|, shared-gauge rho=0.5, and cross-ensemble correlated sys rho_sys)
sc0 = scenarios[0]
zs_s0_E = [abs(sc0["dB_ens"][i] - sc0["dL_ens"][i]) / np.hypot(s1_tot_E[i], sL_tot[i]) for i in range(3)]
c2_s0_E = float(sum(z**2 for z in zs_s0_E))
p_s0_E, sig_s0_E = chi2_pval_and_sigma(c2_s0_E, 3)
zs_s0_r05 = [abs(sc0["dB_ens"][i] - sc0["dL_ens"][i]) / np.sqrt(s1_tot[i]**2 + sL_tot[i]**2 - s1_tot[i]*sL_tot[i]) for i in range(3)]
c2_s0_r05 = float(sum(z**2 for z in zs_s0_r05))
p_s0_r05, sig_s0_r05 = chi2_pval_and_sigma(c2_s0_r05, 3)
print("\n    S0 same-ensemble 24I error-model sensitivity:")
print(f"      S0 + Blum |d1-d2| in quad (rho=0): z=({zs_s0_E[0]:.2f}, {zs_s0_E[1]:.2f}, {zs_s0_E[2]:.2f}) | chi2/3={c2_s0_E:.1f} (p={p_s0_E:.2e}, {sig_s0_E:.2f} sig eq)")
print(f"      S0 with shared-gauge rho=0.5:      z=({zs_s0_r05[0]:.2f}, {zs_s0_r05[1]:.2f}, {zs_s0_r05[2]:.2f}) | chi2/3={c2_s0_r05:.1f} (p={p_s0_r05:.2e}, {sig_s0_r05:.2f} sig eq)")

sL_sy164 = 0.164 * np.abs(np.array([e[4] for e in LIANG23_UNITARY]))
sL_sy21 = 0.21 * np.abs(np.array([e[4] for e in LIANG23_UNITARY]))
s1_sys_E = np.hypot(s1_sys, dn1_B - dn2_B)
print("    3-ensemble 24I combined chi^2(3 dof) under cross-ensemble correlated systematics (rho_sys = 0.0, 0.3, 0.5, 0.8):")
c2_s0_rhosys = {}
for lbl_cs, diff_v, sB_sy, sL_sy in [
    ("Raw (Tab.III vs Liang +21% sys)",  dn1_B - np.array([e[4] for e in LIANG23_UNITARY]), s1_sys,   sL_sy21),
    ("S0  (Tab.III vs Liang +16.4% sys)", sc0["dB_ens"] - sc0["dL_ens"],                    s1_sys,   sL_sy164),
    ("S0  (+|d1-d2| vs Liang +16.4% sys)", sc0["dB_ens"] - sc0["dL_ens"],                   s1_sys_E, sL_sy164),
]:
    parts = []
    for rho_s in [0.0, 0.3, 0.5, 0.8]:
        C_cs = np.diag(s1_stat**2 + sL_stat**2) + equicorr_cov(sB_sy, rho_s) + equicorr_cov(sL_sy, rho_s)
        c2_cs = float(diff_v @ np.linalg.inv(C_cs) @ diff_v)
        p_cs, sig_cs = chi2_pval_and_sigma(c2_cs, 3)
        parts.append(f"rho_sys={rho_s:.1f}: {c2_cs:.1f} (p={p_cs:.2e}, {sig_cs:.2f}s)")
        if lbl_cs.startswith("S0  (Tab"):
            c2_s0_rhosys[rho_s] = c2_cs
    print(f"      {lbl_cs:35s} | " + " | ".join(parts))

# Assertions on core conditional invariants:
for sc in scenarios:
    assert sc["c2_24I"] > 35.0 and sc["p_24I"] > 0.0
assert c2_s0_rhosys[0.8] > 50.0 and c2_s0_rhosys[0.8] < c2_s0_rhosys[0.5] < c2_s0_rhosys[0.3] < c2_s0_rhosys[0.0]
assert scenarios[1]["c2_24I"] > scenarios[0]["c2_24I"]
assert scenarios[2]["c2_24I"] > scenarios[0]["c2_24I"]
assert scenarios[1]["tens_05"] > scenarios[0]["tens_05"]
assert abs(scenarios[0]["z_c1_B_flag"] - 4.41) < 0.02

# Check ETMC sign sensitivity (since 2011.01084 quotes unsigned |d_n|=0.0009(24))
sc_etmc_pos = evaluate_scenario("S0 (ETMC +0.0009 check)", 0.0, 0.0, 0.0, "U3", etmc_sign=+1.0)
assert abs(sc_etmc_pos["mu_ff_n"] - scenarios[0]["mu_ff_n"]) < 0.0001
assert abs(sc_etmc_pos["tens_05"] - scenarios[0]["tens_05"]) < 0.10
print(f"\n    ETMC unsigned-sign sensitivity (S0): |Delta FF avg|={abs(sc_etmc_pos['mu_ff_n']-scenarios[0]['mu_ff_n']):.5f} e*fm, |Delta tension|={abs(sc_etmc_pos['tens_05']-scenarios[0]['tens_05']):.2f} sig")

# Check GLS rho sensitivity for S0 and S1
for sc_ref in [scenarios[0], scenarios[1]]:
    print(f"    GLS rho_24I sensitivity for [{sc_ref['label']}]:")
    vn, en = sc_ref["vals_n"], sc_ref["errs_n"]
    for rho in [0.0, 0.3, 0.5, 0.8]:
        C = np.diag(en**2); C[3, 4] = C[4, 3] = rho * en[3] * en[4]
        Ci = np.linalg.inv(C); ones = np.ones(5)
        var = float(1.0 / (ones @ Ci @ ones)); mu = float(var * (ones @ Ci @ vn))
        w_ff = 1.0 / en[:4]**2; w_ff /= np.sum(w_ff); v = np.append(-w_ff, 1.0)
        tens = abs(float(v @ vn)) / np.sqrt(float(v @ C @ v))
        print(f"      rho={rho:.1f}: All-5 GLS={mu:+.5f}({np.sqrt(var):.5f}), BG vs FF tension={tens:.2f} sig")

# Implied strong-CP bound across S0..S1 (from |d_n^exp| < 1.8e-26 e cm = 1.8e-13 e fm, quoted in 2609.00620)
d_exp = 1.8e-13
for sc_ref in [scenarios[0], scenarios[1]]:
    dn_ref, edn_ref = sc_ref["mu_05"], sc_ref["e_05"]
    print(f"    Strong-CP bound [{sc_ref['label'][:2]}]: |theta_bar| < {d_exp/abs(dn_ref):.2e} (central), < {d_exp/(abs(dn_ref)-2*edn_ref):.2e} (2-sig conservative)")

elapsed = time.perf_counter() - T0
print("=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
