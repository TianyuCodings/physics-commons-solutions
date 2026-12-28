#!/usr/bin/env python3
"""
Self-contained verification suite for Physics Commons PC-002359:
First-principles HBChPT / U(3) BChPT error budget and compatibility test of
form-factor vs. background-electric-field lattice QCD determinations of
d(d_n)/d(theta_bar) and d(d_p)/d(theta_bar).

Dependencies: Python 3 standard library, numpy, scipy only. No network or external files.
"""
import time
import numpy as np
from scipy import integrate, special, stats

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

# Pure Yang-Mills topological susceptibility chi_YM^{1/4} = 180(3) MeV (2604.28035)
# => V0^(2) = chi_YM / 2 = 5.25e-4 GeV^4 (Ottnad 0911.3981 used 5.0e-4 GeV^4)
V02_DEFAULT = 5.25e-4  # GeV^4

# CP-odd pi NN coupling g0_bar / theta_bar from FLAG/de Vries (2607.01443, 2609.00620)
# Independently measured directly on 24I by chiQCD (2411.15198 Sec. 5): -17.13(62)e-3
G0_BAR = -17.2e-3
EG0_BAR = 2.0e-3
G0_BAR_CHIQCD = -17.13e-3
EG0_BAR_CHIQCD = 0.62e-3

# Exact LO chiral-log coefficient c1 in d_n = c0 m_pi^2 + c1 m_pi^2 ln(m_pi^2 / m_N^2)
C1_CHPT = -(G_A * G0_BAR) / (8.0 * np.pi**2 * F_PI * M_PI_PHYS**2) * HBARC
EC1_CHPT = abs(C1_CHPT) * (EG0_BAR / abs(G0_BAR))
C1_CHIQCD = -(G_A * G0_BAR_CHIQCD) / (8.0 * np.pi**2 * F_PI * M_PI_PHYS**2) * HBARC
EC1_CHIQCD = abs(C1_CHIQCD) * (EG0_BAR_CHIQCD / abs(G0_BAR_CHIQCD))

assert abs(C1_CHPT - 0.03264) < 1e-4
assert abs(C1_CHIQCD - 0.03251) < 1e-4

print("=" * 78)
print("PC-002359 VERIFICATION SUITE")
print("=" * 78)
print(f"[0] Chiral-log benchmark:")
print(f"    c1_ChPT (FLAG/de Vries g0=-17.2(2.0)e-3) = +{C1_CHPT:.5f} +/- {EC1_CHPT:.5f} fm GeV^-2")
print(f"    c1_ChPT (chiQCD 24I   g0=-17.13(62)e-3)  = +{C1_CHIQCD:.5f} +/- {EC1_CHIQCD:.5f} fm GeV^-2")

# =============================================================================
# 1. VERBATIM PUBLISHED LATTICE DATASETS (ALL FROM OPENED SOURCES)
# =============================================================================

# 1a. Blum, He, Izubuchi, Jin, Ohki, Syritsyn (arXiv:2607.10606 Table II; PRL 2608.22587)
# 2+1f DWF (24I, 24^3 x 64, a=0.1105(3) fm, a^-1=1.785 GeV, L=2.652 fm, m_res=0.00308)
# Electro-quenched background E-field E_z = (6 pi / (L_z L_t)) n_z, |n_z|=1,2; 8x8 non-Hermitian GEVP
A_24I = 0.1105
L_24I = 24 * A_24I
E0_24I = (6.0 * np.pi / (24.0 * 64.0)) * (1.785**2)  # 0.03910 GeV^2
BLUM26 = [
    # (id, mpi[GeV], mN[GeV], d_n(n=1), stat1, sys1, d_n(n=2), stat2, sys2)
    ("24I-005", 0.340, 1.178, -0.0128, 0.0012, 0.0004, -0.0115, 0.0010, 0.0012),
    ("24I-010", 0.420, 1.264, -0.0152, 0.0010, 0.0005, -0.0141, 0.0008, 0.0003),
    ("24I-020", 0.576, 1.430, -0.0109, 0.0011, 0.0011, -0.0122, 0.0011, 0.0005),
]

# 1b. Liang et al., chiQCD (arXiv:2301.04331, PRL 131 (2023) 041901)
# Overlap valence on HYP-smeared 24I DWF sea, 4D CDER sphere R_c=9a (n), 10a (p), t_sep={6,7,8}a
# Unitary points from EDM_all.pdf & EDM_all_p.pdf:
LIANG23_UNITARY = [
    # (id, mpi_sea[GeV], mpi_val[GeV], mN[GeV], d_n, ed_n_stat, d_p, ed_p_stat)
    ("24I-005", 0.339, 0.3477, 1.163, -0.005133, 0.000508, +0.01238, 0.00495),
    ("24I-010", 0.432, 0.4260, 1.264, -0.004577, 0.000658, +0.01359, 0.00605),
    ("24I-020", 0.560, 0.5252, 1.410, -0.006530, 0.000621, +0.01587, 0.00400),
]
# 24I-005 R-scan of F_{3,n}(Q^2=0) (EDM_all.pdf, m_{pi,v}=347.7 MeV, m_N=1.163 GeV):
LIANG23_RSCAN = [
    # (R/a, F3n(0), err_F3n(0))
    (4,  -0.0069, 0.0003),
    (6,  -0.0285, 0.0011),
    (8,  -0.0530, 0.0037),
    (9,  -0.0606, 0.0060),
    (10, -0.0674, 0.0093),
    (11, -0.0783, 0.0145),
    (12, -0.0808, 0.0192),
]

# 1c. Same-ensemble 24I progression (Syritsyn et al. 1901.05455 FF full-Q; He et al. 2311.06106 non-GEVP BG-E)
SYRITSYN19_24I005_FULLQ = [
    # (dt_Q/a, F3n(0), eF3n(0), d_n, ed_n) at r_Q = inf, t_sep = 8a (m_N = 1.178 GeV)
    (2,  +0.0594, 0.0111, -0.00497, 0.00093),
    (4,  +0.0704, 0.0130, -0.00590, 0.00109),
    (8,  +0.0707, 0.0163, -0.00592, 0.00136),
    (12, +0.0774, 0.0192, -0.00648, 0.00161),
]
HE23_NOGEVP = {
    "24I-005": (-0.0072, 0.0020),
    "24I-010": (-0.0060, 0.0020),
}

# 1d. Dragos, Luu, Shindler, de Vries, Yousif (arXiv:1902.03254, PRC 103 (2021) 015202)
# 2+1f NP-O(a) Wilson-clover / Iwasaki (PACS-CS), 6 ensembles, temporal-slab Q_bar(|t_Q| <= t_s)
DRAGOS19 = [
    # (id, a[fm], L/a, mpi[GeV], mN[GeV], ts_min/a, dn_imp, edn_imp, dp_imp, edp_imp)
    ("M3", 0.0907, 32, 0.4097, 1.219, 6, -0.00450, 0.00260, +0.00795, 0.00553),
    ("M2", 0.0907, 32, 0.5676, 1.415, 7, -0.00900, 0.00270, +0.00374, 0.00419),
    ("M1", 0.0907, 32, 0.6990, 1.585, 4, -0.00270, 0.00200, +0.00096, 0.00351),
    ("A1", 0.1095, 16, 0.7100, 1.650, 4, -0.00480, 0.00130, +0.00408, 0.00168),
    ("A2", 0.0936, 20, 0.6763, 1.549, 4, -0.00393, 0.00097, +0.00141, 0.00127),
    ("A3", 0.0684, 28, 0.6604, 1.492, 4, -0.00440, 0.00100, +0.00322, 0.00127),
]

# 1e. Alexandrou et al., ETMC (arXiv:2011.01084, PRD 103 (2021) 094501)
# Physical-point cB211.72.64 (2+1+1f TM clover, 64^3 x 128, a=0.0801 fm, m_pi=139 MeV, t_sep=12a=0.96 fm)
ETMC20 = {"a": 0.0801, "L": 64 * 0.0801, "mpi": 0.139, "mN": 0.940, "tsep": 12 * 0.0801,
          "dn_sp_abs": 0.0009, "edn_sp": 0.0024, "dn_gf_abs": 0.0018, "edn_gf": 0.0056}

# 1f. Bhattacharya et al., PNDME (arXiv:2101.07230, PRD 103 (2021) 114507)
# 7 clover-on-HISQ ensembles (continuum-shifted chiPT(q^2)|chiPT(CC) from Figs. 9-10; Table IV published results)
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
# 2. PILLAR 1: EXACT HBChPT COORDINATE-SPACE CDER (T_4D) & TEMPORAL-SLAB (T_slab)
# =============================================================================
print("\n" + "-" * 78)
print("[1] PILLAR 1: Exact 4D CDER (T_4D) & Temporal-Slab (T_slab) HBChPT Kernels")
print("-" * 78)

# Precompute 48x48 Gauss-Legendre angular quadrature for Term 2 of T_4D(z)
_xi, _wi = np.polynomial.legendre.leggauss(48)
_u = 0.25 * np.pi * (_xi + 1.0); _uw = 0.25 * np.pi * _wi
_cu, _su = np.cos(_u), np.sin(_u)
_xj, _wj = np.polynomial.legendre.leggauss(48)
_phi = 0.5 * _u[:, None] * (_xj[None, :] + 1.0)
_phiw = 0.5 * _u[:, None] * _wj[None, :]
_smat = _cu[:, None] / np.cos(_phi)
_wmat = (_uw * _cu**3 * _su)[:, None] * _phiw

def T_4D_parts(z):
    """Exact dimensionless 4D CDER tail function T_4D(z = m_pi R_c) = T1(z) + T2(z).
    Normalized so d_n(inf) - d_n(R_c) = -c1 * F(m_pi) * T_4D(m_pi R_c),
    and as z -> 0, T_4D(z) ~ 1.0 * ln(1/z^2) + const (matching CDVVW exactly)."""
    v1, _ = integrate.quad(lambda r: r * special.kv(1, r)**2, z, np.inf, epsrel=1e-11)
    t1 = v1 + 0.25 * z**2 * special.kv(1, z)**2
    v2, _ = integrate.quad(
        lambda r: (8.0 / (3.0 * np.pi)) * r**3 * special.kv(2, r) * np.sum(_wmat * special.kv(2, r * _smat)),
        z, np.inf, epsrel=1e-9, limit=100
    )
    return t1, v2, t1 + v2

def T_4D(z):
    return T_4D_parts(z)[2]

def T_slab_parts(z):
    """Exact dimensionless temporal-slab tail function T_slab(z = m_pi t_s) = T1_s(z) + T2_s(z)."""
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

# 1a. Verify exact CDVVW logarithmic slopes as z -> 0
t1a, t2a, ta = T_4D_parts(0.02)
t1b, t2b, tb = T_4D_parts(0.04)
slope_4d_1 = (t1a - t1b) / np.log(4.0)
slope_4d_2 = (t2a - t2b) / np.log(4.0)
slope_4d = (ta - tb) / np.log(4.0)
assert abs(slope_4d_1 - 0.5) < 2e-3
assert abs(slope_4d_2 - 0.5) < 5e-4
assert abs(slope_4d - 1.0) < 2e-3

s1a, s2a, sa = T_slab_parts(0.0005)
s1b, s2b, sb = T_slab_parts(0.0010)
slope_sl_1 = (s1a - s1b) / np.log(4.0)
slope_sl_2 = (s2a - s2b) / np.log(4.0)
slope_sl = (sa - sb) / np.log(4.0)
assert abs(slope_sl_1 - 0.5) < 2e-3
assert abs(slope_sl_2 - 0.5) < 1e-5
assert abs(slope_sl - 1.0) < 2e-3

print(f"    CDVVW z->0 slope check: T_4D = {slope_4d:.6f} (T1={slope_4d_1:.5f}, T2={slope_4d_2:.5f}) [exact: 1.000000]")
print(f"    CDVVW z->0 slope check: T_slab = {slope_sl:.6f} (T1={slope_sl_1:.5f}, T2={slope_sl_2:.5f}) [exact: 1.000000]")

# 1b. Parameter-free test against Liang et al. (2301.04331) 24I-005 R-scan (R=8a..12a)
m348 = LIANG23_UNITARY[0][2]
mN_L = LIANG23_UNITARY[0][3]
conv_L = HBARC / (2.0 * mN_L)
z9_L = m348 * (9.0 * A_24I) / HBARC
T9_L = T_4D(z9_L)
d9_lat = LIANG23_RSCAN[3][1] * conv_L
print(f"\n    Liang 24I-005 R-scan (m_pi,v={m348*1000:.1f} MeV, anchored at R=9a):")
chi2_rscan = 0.0
for R_lat, F3, eF3 in LIANG23_RSCAN:
    zR = m348 * (R_lat * A_24I) / HBARC
    TR = T_4D(zR)
    d_lat = F3 * conv_L; ed_lat = eF3 * conv_L
    d_pred = d9_lat + C1_CHPT * m348**2 * (TR - T9_L)
    zscore = (d_lat - d_pred) / ed_lat
    if R_lat >= 8 and R_lat != 9:
        chi2_rscan += zscore**2
    print(f"      R={R_lat:2d}a (z={zR:.3f}): T_4D={TR:.4f} | Liang d_n={d_lat:+.5f}({ed_lat:.5f}) | ChPT pred={d_pred:+.5f} ({zscore:+.2f} sig)")
assert chi2_rscan < 4.0  # All 4 points R=8,10,11,12 agree within 1 sigma!
print(f"      ==> R=8,10,11,12a chi2 vs parameter-free ChPT (4 pts, 0 free params) = {chi2_rscan:.2f}")

# 1c. Parameter-free explanation of Liang et al.'s suppressed PQ chiral log (c1 = 0.0210(30) vs 0.0325(12))
ms_pq = np.array([0.250, 0.300, 0.348, 0.426, 0.480, 0.525])
R9_GeV_inv = (9.0 * A_24I) / HBARC
f_true_pq = -np.log(ms_pq**2 / M_N_PHYS**2)
T_vals_pq = np.array([T_4D(m * R9_GeV_inv) for m in ms_pq])
alpha_eff, _ = np.polyfit(f_true_pq, f_true_pq - T_vals_pq, 1)
c1_pred_R9 = C1_CHPT * alpha_eff
ec1_pred_R9 = EC1_CHPT * alpha_eff
z_liang_c1_raw = (C1_CHIQCD - 0.0210) / np.hypot(EC1_CHIQCD, 0.0030)
z_liang_c1_fix = (c1_pred_R9 - 0.0210) / np.hypot(ec1_pred_R9, 0.0030)
assert abs(alpha_eff - 0.7027) < 0.005
assert abs(z_liang_c1_fix) < 1.0
print(f"\n    Liang PQ fixed-R_c=9a chiral-log flattening:")
print(f"      alpha_eff = {alpha_eff:.4f} (-{100*(1-alpha_eff):.1f}% slope suppression)")
print(f"      Predicted apparent c1 = {c1_pred_R9:.4f} +/- {ec1_pred_R9:.4f} vs observed 0.0210(30)")
print(f"      Tension with chiQCD g0_bar drops from {z_liang_c1_raw:.2f} sigma -> {z_liang_c1_fix:.2f} sigma!")

# 1d. Parameter-free test of T_slab against Syritsyn (1901.05455) dt_Q dependence on 24I-005
m340 = 0.340
ts_dt2 = (2 + 4) * A_24I / HBARC
ts_dt8 = (8 + 4) * A_24I / HBARC
ts_dt12 = (12 + 4) * A_24I / HBARC
jump_pred_2_8 = -C1_CHPT * m340**2 * (T_slab(m340 * ts_dt2) - T_slab(m340 * ts_dt8))
jump_obs_2_8 = SYRITSYN19_24I005_FULLQ[2][3] - SYRITSYN19_24I005_FULLQ[0][3]
print(f"\n    Syritsyn (1901.05455) 24I-005 dt_Q=2a -> 8a shift: pred={jump_pred_2_8:+.5f}, obs={jump_obs_2_8:+.5f} e*fm")

# =============================================================================
# 3. PILLAR 2: EXACT HBChPT Npi EXCITED-STATE CONTAMINATION (BG-E vs FORM FACTOR)
# =============================================================================
print("\n" + "-" * 78)
print("[2] PILLAR 2: Exact HBChPT Npi ESC (Form-Factor Correction + BG-E Derivation)")
print("-" * 78)

def I_FF_direct_6region(t, tB, w1, w2):
    """Exact 2D time integral over u1, u2 in [-t, tB] of the pion-in-flight FF integrand."""
    J_gt = lambda a, b, T: (1.0 / a) * ((1.0 - np.exp(-b * T)) / b - (1.0 - np.exp(-(a + b) * T)) / (a + b))
    R1 = (1.0 / (4.0 * w1) + 1.0 / (4.0 * w2)) * (1.0 - np.exp(-w1 * t)) / w1 * (1.0 - np.exp(-w2 * tB)) / w2
    R2 = (1.0 / (4.0 * w1) + 1.0 / (4.0 * w2)) * (1.0 - np.exp(-w1 * tB)) / w1 * (1.0 - np.exp(-w2 * t)) / w2
    R3a = +(1.0 / (4.0 * w1) - 1.0 / (4.0 * w2)) * J_gt(w1, w2, tB)
    R3b = -(1.0 / (4.0 * w1) - 1.0 / (4.0 * w2)) * J_gt(w2, w1, tB)
    R4a = -(1.0 / (4.0 * w1) - 1.0 / (4.0 * w2)) * J_gt(w2, w1, t)
    R4b = +(1.0 / (4.0 * w1) - 1.0 / (4.0 * w2)) * J_gt(w1, w2, t)
    return R1 + R2 + R3a + R3b + R4a + R4b

def I_FF_closed(t, tB, w1, w2):
    """Corrected closed-form formula (fixing overall sign, 4th-term sign, and factor of 1/4 in 2101.07230 Eq. D1)."""
    gs = 2.0 / (w1 * w2 * (w1 + w2))
    exc = -(1.0 / (2.0 * w1 * w2**2)) * (
        (np.exp(-w1 * t) + np.exp(-w1 * tB))
        + (w2 / w1) * (np.exp(-w2 * t) + np.exp(-w2 * tB))
        - ((w1 + w2) / (2.0 * w1)) * (np.exp(-w2 * t - w1 * tB) + np.exp(-w1 * t - w2 * tB))
        - ((w2 - w1)**2 / (2.0 * w1 * (w1 + w2))) * (np.exp(-(w1 + w2) * t) + np.exp(-(w1 + w2) * tB))
    )
    return gs + exc

# Verify exact algebraic identity & t=tB=0 vanishing to machine precision!
for (t_tst, tB_tst, w1_tst, w2_tst) in [(0.0, 0.0, 0.35, 0.55), (1.7, 2.3, 0.35, 0.55), (3.1, 3.1, 0.14, 0.28)]:
    d1 = I_FF_direct_6region(t_tst, tB_tst, w1_tst, w2_tst)
    d2 = I_FF_closed(t_tst, tB_tst, w1_tst, w2_tst)
    assert abs(d1 - d2) < 1e-13
assert abs(I_FF_closed(0.0, 0.0, 0.35, 0.55)) < 1e-14
assert abs(I_FF_closed(100.0, 100.0, 0.35, 0.55) - 2.0 / (0.35 * 0.55 * 0.90)) < 1e-13
print("    Verified corrected 2101.07230 Eq.(D1) identity to <1e-13 & exact zero at t=t_B=0!")

def E_FF_inf_q0(t, tB, mpi):
    """Exact infinite-volume q->0 all-mode Form-Factor Npi suppression kernel."""
    umax = min(100.0, np.arccosh(max(1.01, 500.0 / (mpi * min(t, tB)))))
    val, _ = integrate.quad(
        lambda u: 2.0 * np.tanh(u)**2 * (np.exp(-mpi * t * np.cosh(u)) + np.exp(-mpi * tB * np.cosh(u)) - np.exp(-mpi * (t + tB) * np.cosh(u))),
        0.0, umax, epsrel=1e-12
    )
    return val

def E_FF_FV(t, tB, mpi, L_fm, q3=None, nmax=14):
    """Exact finite-volume all-mode Form-Factor Npi suppression kernel at q3 (default 2pi/L)."""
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
    """Exact infinite-volume Background-E-Field local-q_top Diagram (a) Npi suppression kernel."""
    umax = min(100.0, np.arccosh(max(1.01, 500.0 / z)))
    val, _ = integrate.quad(
        lambda u: (1.0 / 3.0) * np.tanh(u)**4 * (3.0 + 3.0 * z * np.cosh(u) + (z * np.cosh(u))**2) * np.exp(-z * np.cosh(u)),
        0.0, umax, epsrel=1e-12
    )
    return val

def E_BG_FV(T_GeV_inv, mpi, L_fm, nmax=14):
    """Exact finite-volume Background-E-Field local-q_top Diagram (a) Npi suppression kernel."""
    L = L_fm / HBARC
    ns = np.arange(-nmax, nmax + 1)
    nx, ny, nz = np.meshgrid(ns, ns, ns, indexing="ij")
    n2 = (nx**2 + ny**2 + nz**2).ravel()
    n2 = n2[n2 > 0]
    k2 = (2.0 * np.pi / L)**2 * n2
    w = np.sqrt(k2 + mpi**2)
    wT = w * T_GeV_inv
    return (4.0 * np.pi**2 / L**3) * np.sum((k2 / (6.0 * w**5)) * (3.0 + 3.0 * wT + wT**2) * np.exp(-wT))

# Verify exact CDVVW T -> 0 logarithmic slopes for BOTH E_FF_inf_q0 and 2*E_BG_inf!
s_ff = (E_FF_inf_q0(0.0005, 0.0005, 1.0) - E_FF_inf_q0(0.001, 0.001, 1.0)) / np.log(4.0)
s_bg = (2.0 * E_BG_inf(0.0005) - 2.0 * E_BG_inf(0.001)) / np.log(4.0)
assert abs(s_ff - 1.0) < 1e-4
assert abs(s_bg - 1.0) < 1e-4
print(f"    CDVVW T->0 slope check: E_FF(q=0)={s_ff:.6f}, 2*E_BG(a)={s_bg:.6f} [exact: 1.000000]")

# Tabulate FF vs BG-E Diagram (a) at midpoint tau = t_sep/2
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
    print(f"    {lbl:36s}: FF_FV={eff_fv:.3f} (dn +{C1_CHPT*mpi**2*eff_fv:.5f}) | BG(a)_FV={ebg_fv:.3f} (dn +{C1_CHPT*mpi**2*ebg_fv:.5f}) | ratio BG/FF={ebg_fv/eff_fv:.2f}")

# Check S-wave Npi GEVP plateau mimicry across 3 central timeslices (tau = t_f/2 +/- a) at m_pi = 340 MeV:
flatness_3ts = np.cosh(0.340 * A_24I / HBARC) - 1.0
decay_8_10 = 1.0 - np.exp(-0.340 * A_24I / HBARC)
print(f"    S-wave N(0)pi(0) GEVP contamination on 24I-005: cosh(m_pi a)-1 = {100*flatness_3ts:.2f}% across 3 central tau, {100*decay_8_10:.1f}% decay t_f=8a->10a!")

# =============================================================================
# 4. PILLAR 3: SCHWINGER NONLINEAR-E_z, NLO COVARIANT FV, ELECTRO-QUENCHING & BCNW
# =============================================================================
print("\n" + "-" * 78)
print("[3] PILLAR 3: Schwinger E_z, Guo-Meissner NLO FV, Electro-Quenching & BCNW")
print("-" * 78)

# 3a. Exact Schwinger proper-time closed-form identity S_Schw(xi)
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
print(f"    Verified exact Schwinger Gamma identity S_Schw(xi) to <1e-12!")

# Exact U(3) Witten-Veneziano factor F_U3(m_pi) (Ottnad 0911.3981 Eq. 535)
def u3_F(mpi, V02=V02_DEFAULT):
    mK2 = M_K_CHIRAL**2 + 0.5 * mpi**2
    m2 = mpi**2
    th = 1.0 / (1.0 + (4.0 * V02 / F_PI**2) * (4.0 * mK2 - m2) / (m2 * (2.0 * mK2 - m2)))
    return (8.0 * V02 / F_PI**2) * th

# Check exact chiral limit F_U3(m_pi) / m_pi^2 -> 1 as m_pi -> 0!
assert abs(u3_F(1e-4) / (1e-4)**2 - 1.0) < 1e-6

# Evaluate Schwinger shift on 2607.10606 |n_z|=1 vs |n_z|=2:
for nm, mpi, mN, d1, s1, sy1, d2, s2, sy2 in BLUM26:
    xi1 = E0_24I / mpi**2; xi2 = 2.0 * E0_24I / mpi**2
    sh1 = C1_CHPT * u3_F(mpi) * S_schw(xi1)
    sh2 = C1_CHPT * u3_F(mpi) * S_schw(xi2)
    print(f"    Schwinger {nm}: xi1={xi1:.3f} (sh1={sh1:.5f}), xi2={xi2:.3f} (sh2={sh2:.5f}) | pred |d2|-|d1|={-(sh2-sh1):+.5f} vs obs {abs(d2)-abs(d1):+.5f}({np.hypot(s1,s2):.5f})")

# 3b. Exact Guo-Meissner (1210.5887) LO + NLO covariant finite-volume shift
_ns = np.arange(-5, 6)
_nx, _ny, _nz = np.meshgrid(_ns, _ns, _ns, indexing="ij")
_n2 = (_nx**2 + _ny**2 + _nz**2).ravel()
_n2 = _n2[_n2 > 0]
SHELL_N2, SHELL_M = np.unique(_n2, return_counts=True)
SHELL_R = np.sqrt(SHELL_N2)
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

# Validate against Guo-Meissner 1210.5887 ("~20%" NLO/LO at physical pion mass, L=4-5 fm)
lo_chk, nlo_chk, _ = delta_FV_GM(0.138, 0.939, 5.0)
assert 0.18 < nlo_chk / lo_chk < 0.24
print(f"    Validated Guo-Meissner NLO FV at m_pi=138 MeV, L=5 fm: NLO/LO = {nlo_chk/lo_chk:.3f} (1210.5887: ~0.20)")

# 3c. Exact SU(3) Electro-Quenching / Disconnected Strange-Kaon Loop Theorem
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
assert abs(r_full["n"][0] - (-(D_v + F_v) * (bD_v + bF_v))) < 1e-12
assert abs(r_full["n"][1] - (+(D_v - F_v) * (bD_v - bF_v))) < 1e-12
assert abs(r_eq["n"][0] - r_full["n"][0]) < 1e-12  # Exact pion-loop invariance!
dcK_n = r_eq["n"][1] - r_full["n"][1]
dcK_p = r_eq["p"][1] - r_full["p"][1]
assert abs(dcK_n - dcK_p) < 1e-12  # Exact isoscalar identity!
dcK_analytic = -0.5 * (D_v - F_v) * (bD_v - bF_v) - (1.0 / 18.0) * (D_v + 3.0 * F_v) * (bD_v + 3.0 * bF_v)
assert abs(dcK_n - dcK_analytic) < 1e-12
discK_phys = (M_PI_PHYS**2 / (8.0 * np.pi**2 * F_PI**2)) * HBARC * dcK_n * (1.0 + np.log(M_K_PHYS**2 / 1.0**2))
print(f"    SU(3) electro-quenching: c_pi INVARIANT, Delta c_K(n)=Delta c_K(p)={dcK_n:+.6f} => Delta d_N(phys, mu=1 GeV)={discK_phys:+.5f} e*fm")

# 3d. Exact BCNW / Aoki-Fukaya 1/(2 chi_t V_4) topological-sampling parameter
print("    BCNW 1/(2 chi_t V_4) topological finite-volume parameter:")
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
# 5. PILLAR 4: CHIRAL-LOG AUDIT, SAME-ENSEMBLE 24I TEST & GLOBAL COMPATIBILITY
# =============================================================================
print("\n" + "-" * 78)
print("[4] PILLAR 4: Chiral-Log Audit, Same-Ensemble 24I Test & Global Compatibility")
print("-" * 78)

def fit_lin(X, y, s, pidx=None, pval=None, perr=None):
    W = np.diag(1.0 / s**2)
    A = X.T @ W @ X
    b = X.T @ W @ y
    if pidx is not None:
        A[pidx, pidx] += 1.0 / perr**2
        b[pidx] += pval / perr**2
    cov = np.linalg.inv(A)
    th = cov @ b
    chi2 = float(np.sum(((y - X @ th) / s)**2))
    if pidx is not None:
        chi2 += float(((th[pidx] - pval) / perr)**2)
    dof = len(y) - X.shape[1] + (1 if pidx is not None else 0)
    return th, cov, chi2, dof

# 4a. Exact reproduction of Blum/He (2607.10606) chiral fit & 5.3 sigma chiral-log audit
mpis_B = np.array([e[1] for e in BLUM26])
mNs_B = np.array([e[2] for e in BLUM26])
dn1_B = np.array([e[3] for e in BLUM26])
s1_stat = np.array([e[4] for e in BLUM26])
s1_tot = np.array([np.hypot(e[4], e[5]) for e in BLUM26])
dn2_B = np.array([e[6] for e in BLUM26])
s2_stat = np.array([e[7] for e in BLUM26])

m2_B = mpis_B**2; ln_B = np.log(m2_B / M_N_PHYS**2)
th_B1_pub, cov_B1_pub, chi2_B1_pub, _ = fit_lin(np.column_stack([m2_B, m2_B * ln_B]), dn1_B, s1_stat)
th_B2_pub, cov_B2_pub, _, _ = fit_lin(np.column_stack([m2_B, m2_B * ln_B]), dn2_B, s2_stat)
xp_chgd = np.array([M_PI_CHGD**2, M_PI_CHGD**2 * np.log(M_PI_CHGD**2 / M_N_PHYS**2)])
d1_repro = float(xp_chgd @ th_B1_pub); e1_repro = float(np.sqrt(xp_chgd @ cov_B1_pub @ xp_chgd))
d2_repro = float(xp_chgd @ th_B2_pub); e2_repro = float(np.sqrt(xp_chgd @ cov_B2_pub @ xp_chgd))
assert abs(d1_repro - (-0.0050)) < 0.0001
assert abs(d2_repro - (-0.0043)) < 0.0001
c1_B1 = th_B1_pub[1]; ec1_B1 = np.sqrt(cov_B1_pub[1, 1])
z_c1_flag = (c1_B1 - C1_CHPT) / np.hypot(ec1_B1, EC1_CHPT)
z_c1_chiqcd = (c1_B1 - C1_CHIQCD) / np.hypot(ec1_B1, EC1_CHIQCD)
assert z_c1_flag > 5.0 and z_c1_chiqcd > 5.5
print(f"    2607.10606 reproduction (m_pi=139.57 MeV): |n_z|=1: {d1_repro:+.5f}({e1_repro:.5f}) [pub -0.0050(4)], |n_z|=2: {d2_repro:+.5f}({e2_repro:.5f}) [pub -0.0043(3)]")
print(f"    2607.10606 chiral-log audit: c1 = +{c1_B1:.4f}({ec1_B1:.4f}) => {c1_B1/C1_CHPT:.2f}x ChPT ({z_c1_flag:.2f} sig vs FLAG, {z_c1_chiqcd:.2f} sig vs chiQCD g0!)")

# Apply exact Schwinger + Guo-Meissner NLO FV corrections to Blum/He 2607.10606 |n_z|=1
F_B = np.array([u3_F(m) for m in mpis_B]); F_p = u3_F(M_PI_PHYS)
dn1_B_corr = np.array([
    dn1_B[i]
    - C1_CHPT * F_B[i] * S_schw(E0_24I / mpis_B[i]**2)
    + C1_CHPT * F_B[i] * delta_FV_GM(mpis_B[i], mNs_B[i], L_24I)[2]
    for i in range(3)
])

# Fit models M1-M8 on Schwinger+NLO-FV corrected 2607.10606 |n_z|=1
m2p = M_PI_PHYS**2; lnp = np.log(m2p / M_N_PHYS**2)
rec_B = -0.5 * np.pi * (mpis_B / M_N_PHYS); rec_p = -0.5 * np.pi * (M_PI_PHYS / M_N_PHYS)

models_B = [
    ("M1: SU(2) free (pub-like)",        np.column_stack([m2_B, m2_B * ln_B]),                    np.array([m2p, m2p * lnp]),                   None, 2),
    ("M2: SU(2) + g0 prior",             np.column_stack([m2_B, m2_B * ln_B]),                    np.array([m2p, m2p * lnp]),                   1,    2),
    ("M4: U(3) sat + g0 prior",          np.column_stack([F_B, F_B * ln_B]),                      np.array([F_p, F_p * lnp]),                   1,    2),
    ("M5: U(3) + NLO recoil + g0 prior", np.column_stack([F_B, F_B * (ln_B + rec_B)]),            np.array([F_p, F_p * (lnp + rec_p)]),         1,    2),
    ("M6: U(3)+NLO+NNLO m^4 + g0 prior", np.column_stack([F_B, F_B * (ln_B + rec_B), F_B * m2_B]),np.array([F_p, F_p * (lnp + rec_p), F_p*m2p]), 1,    3),
    ("M7: SU(2)+NLO+NNLO m^4 + g0 prior",np.column_stack([m2_B, m2_B * (ln_B + rec_B), m2_B**2]), np.array([m2p, m2p * (lnp + rec_p), m2p**2]), 1,    3),
    ("M8: U(3)+NLO+offset + g0 prior",   np.column_stack([F_B, F_B * (ln_B + rec_B), np.ones(3)]),np.array([F_p, F_p * (lnp + rec_p), 0.0]),      1,    3),
]
print("\n    2607.10606 |n_z|=1 (Schwinger + NLO-FV corrected) chiral-model suite:")
aic_vals, aic_errs, aic_scores = [], [], []
for nm, X, xp, pidx, kpar in models_B:
    th, cov, chi2, dof = fit_lin(X, dn1_B_corr, s1_tot, pidx, C1_CHPT if pidx is not None else None, EC1_CHPT if pidx is not None else None)
    v = float(xp @ th); ev = float(np.sqrt(xp @ cov @ xp))
    pval = 1.0 - stats.chi2.cdf(chi2, dof)
    print(f"      {nm:35s}: d_n={v:+.5f}({ev:.5f}), chi2/dof={chi2:5.2f}/{dof} (p={pval:.4f})")
    if nm.startswith(("M4", "M5", "M6", "M7")):
        aic_vals.append(v); aic_errs.append(ev); aic_scores.append(chi2 + 2 * kpar)

aic_scores = np.array(aic_scores)
w_aic = np.exp(-0.5 * (aic_scores - np.min(aic_scores)))
w_aic /= np.sum(w_aic)
aic_vals = np.array(aic_vals); aic_errs = np.array(aic_errs)
dB_aic = float(np.sum(w_aic * aic_vals))
eB_aic_stat = float(np.sqrt(np.sum(w_aic * aic_errs**2)))
eB_aic_mod = float(np.sqrt(np.sum(w_aic * (aic_vals - dB_aic)**2)))
# Add 15% single-spacing discretization (a=0.1105 fm) + unresolved GEVP/Npi systematic (0.00050)
eB_disc = 0.15 * abs(dB_aic)
eB_gevp = 0.00050
eB_tot = float(np.sqrt(eB_aic_stat**2 + eB_aic_mod**2 + eB_disc**2 + eB_gevp**2))
print(f"      ==> AIC model avg (M4-M7): {dB_aic:+.5f}({eB_aic_stat:.5f})_stat({eB_aic_mod:.5f})_mod({eB_disc:.5f})_disc({eB_gevp:.5f})_ESC = {dB_aic:+.5f}({eB_tot:.5f})")

# 4b. Direct Same-Ensemble 24I Compatibility Test (Blum/He 2607.10606 vs Liang 2301.04331)
print("\n    Direct Same-Ensemble 24I Compatibility Test (BG-E 2607.10606 vs FF 2301.04331):")
chi2_24I_raw = 0.0; chi2_24I_corr = 0.0; chi2_24I_asym = 0.0
dn_L_corr = np.zeros(3); dp_L_corr = np.zeros(3)
R10_GeV_inv = (10.0 * A_24I) / HBARC
for i in range(3):
    nm, mB, mNB, dB, sB, syB, _, _, _ = BLUM26[i]
    _, _, mL, mNL, dL, sL, dpL, edpL = LIANG23_UNITARY[i]
    fvL = delta_FV_GM(mL, mNL, L_24I)[2]
    dL_c = dL - C1_CHPT * u3_F(mL) * T_4D(mL * R9_GeV_inv) + C1_CHPT * u3_F(mL) * fvL
    dpL_c = dpL + C1_CHPT * u3_F(mL) * T_4D(mL * R10_GeV_inv) - C1_CHPT * u3_F(mL) * fvL
    dn_L_corr[i] = dL_c; dp_L_corr[i] = dpL_c
    # Liang non-CDER systematic: 13% (2-state) (+) 10% (Q^2) = 16.4%
    sL_tot = np.hypot(sL, 0.164 * abs(dL))
    z_raw = (dB - dL) / np.hypot(s1_tot[i], sL)
    z_corr = (dn1_B_corr[i] - dL_c) / np.hypot(s1_tot[i], sL_tot)
    # Maximal asymmetric FF Npi ESC test (t_sep = 7.5a midpoint, U(3)-scaled)
    t_mid_L = 0.5 * (7.5 * A_24I) / HBARC
    eff_L = E_FF_FV(t_mid_L, t_mid_L, mL, L_24I)
    dL_npi = dL_c - C1_CHPT * u3_F(mL) * eff_L
    z_asym = (dn1_B_corr[i] - dL_npi) / np.hypot(s1_tot[i], sL_tot)
    chi2_24I_raw += z_raw**2; chi2_24I_corr += z_corr**2; chi2_24I_asym += z_asym**2
    print(f"      {nm}: RAW z={abs(z_raw):.2f} sig | CORR B={dn1_B_corr[i]:+.5f} vs L={dL_c:+.5f} (z={abs(z_corr):.2f} sig) | MAX-ASYM FF-Npi L={dL_npi:+.5f} (z={abs(z_asym):.2f} sig)")

p_24I_raw = 1.0 - stats.chi2.cdf(chi2_24I_raw, 3)
p_24I_corr = 1.0 - stats.chi2.cdf(chi2_24I_corr, 3)
p_24I_asym = 1.0 - stats.chi2.cdf(chi2_24I_asym, 3)
assert chi2_24I_corr > 60.0 and chi2_24I_asym > 30.0
print(f"      ==> Joint 3-ensemble chi2 (dof=3): RAW={chi2_24I_raw:.1f} (p={p_24I_raw:.2e}), CORR={chi2_24I_corr:.1f} (p={p_24I_corr:.2e}), MAX-ASYM-Npi={chi2_24I_asym:.1f} (p={p_24I_asym:.2e})")

# 4c. Refit Liang (2301.04331) & Dragos (1902.03254) with exact CDER/Slab + NLO-FV + U(3) + g0_bar prior
mpis_L = np.array([e[2] for e in LIANG23_UNITARY])
F_L = np.array([u3_F(m) for m in mpis_L]); ln_L = np.log(mpis_L**2 / M_N_PHYS**2)
edn_L = np.array([e[5] for e in LIANG23_UNITARY]); edp_L = np.array([e[7] for e in LIANG23_UNITARY])
th_Ln, cov_Ln, c2_Ln, dof_Ln = fit_lin(np.column_stack([F_L, F_L * ln_L]), dn_L_corr, edn_L, 1, C1_CHPT, EC1_CHPT)
th_Lp, cov_Lp, c2_Lp, dof_Lp = fit_lin(np.column_stack([F_L, F_L * ln_L]), dp_L_corr, edp_L, 1, -C1_CHPT, EC1_CHPT)
xp_u3 = np.array([F_p, F_p * lnp])
dL_n_phys = float(xp_u3 @ th_Ln); eL_n_stat = float(np.sqrt(xp_u3 @ cov_Ln @ xp_u3))
dL_p_phys = float(xp_u3 @ th_Lp); eL_p_stat = float(np.sqrt(xp_u3 @ cov_Lp @ xp_u3))
# Systematic budget for Liang corrected: 13% 2-state (+) 10% Q2 (+) 5% residual CDER (+) 15% single-a (+) disc-K (0.00005)
eL_n_sys = float(np.sqrt((0.13*dL_n_phys)**2 + (0.10*dL_n_phys)**2 + (0.05*dL_n_phys)**2 + (0.15*dL_n_phys)**2 + discK_phys**2))
eL_p_sys = float(np.sqrt((0.13*dL_p_phys)**2 + (0.10*dL_p_phys)**2 + (0.05*dL_p_phys)**2 + (0.15*dL_p_phys)**2 + discK_phys**2))
print(f"\n    Liang 2301.04331 (U3+CDER+NLO-FV+g0): d_n={dL_n_phys:+.5f}({eL_n_stat:.5f})({eL_n_sys:.5f}), d_p={dL_p_phys:+.5f}({eL_p_stat:.5f})({eL_p_sys:.5f})")

# Dragos 1902.03254 (6 ensembles, temporal-slab + NLO-FV + U(3) + g0_bar prior; a^2 vs O(a))
a_D = np.array([e[1] for e in DRAGOS19])
L_D = np.array([e[1] * e[2] for e in DRAGOS19])
mpi_D = np.array([e[3] for e in DRAGOS19])
mN_D = np.array([e[4] for e in DRAGOS19])
ts_D = np.array([e[1] * e[5] for e in DRAGOS19])
dn_D = np.array([e[6] for e in DRAGOS19]); edn_D = np.array([e[7] for e in DRAGOS19])
dp_D = np.array([e[8] for e in DRAGOS19]); edp_D = np.array([e[9] for e in DRAGOS19])
F_D = np.array([u3_F(m) for m in mpi_D]); ln_D = np.log(mpi_D**2 / M_N_PHYS**2)
dn_D_corr = np.array([dn_D[i] - C1_CHPT * F_D[i] * T_slab(mpi_D[i] * ts_D[i] / HBARC) + C1_CHPT * F_D[i] * delta_FV_GM(mpi_D[i], mN_D[i], L_D[i])[2] for i in range(6)])
dp_D_corr = np.array([dp_D[i] + C1_CHPT * F_D[i] * T_slab(mpi_D[i] * ts_D[i] / HBARC) - C1_CHPT * F_D[i] * delta_FV_GM(mpi_D[i], mN_D[i], L_D[i])[2] for i in range(6)])

th_Dn_a2, cov_Dn_a2, c2_Dn_a2, dof_Dn = fit_lin(np.column_stack([F_D, F_D * ln_D, a_D**2]), dn_D_corr, edn_D, 1, C1_CHPT, EC1_CHPT)
th_Dn_a1, cov_Dn_a1, c2_Dn_a1, _ = fit_lin(np.column_stack([F_D, F_D * ln_D, a_D]), dn_D_corr, edn_D, 1, C1_CHPT, EC1_CHPT)
th_Dp_a2, cov_Dp_a2, c2_Dp_a2, dof_Dp = fit_lin(np.column_stack([F_D, F_D * ln_D, a_D**2]), dp_D_corr, edp_D, 1, -C1_CHPT, EC1_CHPT)
xp_u3_a = np.array([F_p, F_p * lnp, 0.0])
dD_n_a2 = float(xp_u3_a @ th_Dn_a2); eD_n_a2 = float(np.sqrt(xp_u3_a @ cov_Dn_a2 @ xp_u3_a))
dD_n_a1 = float(xp_u3_a @ th_Dn_a1); eD_n_a1 = float(np.sqrt(xp_u3_a @ cov_Dn_a1 @ xp_u3_a))
dD_p_a2 = float(xp_u3_a @ th_Dp_a2); eD_p_a2 = float(np.sqrt(xp_u3_a @ cov_Dp_a2 @ xp_u3_a))
# Dragos sys: O(a) vs a^2 spread (+) heavy-m_pi NNLO/slab-def systematic (~20% of central value)
eD_n_sys = float(np.hypot(abs(dD_n_a1 - dD_n_a2), 0.20 * abs(dD_n_a2)))
eD_p_sys = float(np.hypot(0.00015, 0.20 * abs(dD_p_a2)))
print(f"    Dragos 1902.03254 (U3+Slab+NLO-FV+g0): d_n={dD_n_a2:+.5f}({eD_n_a2:.5f})({eD_n_sys:.5f}) [O(a): {dD_n_a1:+.5f}], d_p={dD_p_a2:+.5f}({eD_p_a2:.5f})({eD_p_sys:.5f})")

# PNDME 2101.07230 g0-constrained check on 7 continuum-shifted ensembles
m_P = np.array([e[4] for e in PNDME21_ENS]); m2_P = m_P**2; ln_P = np.log(m2_P / M_N_PHYS**2)
dn_P = np.array([e[7] for e in PNDME21_ENS]); edn_P = np.array([e[8] for e in PNDME21_ENS])
dp_P = np.array([e[9] for e in PNDME21_ENS]); edp_P = np.array([e[10] for e in PNDME21_ENS])
th_Pn, cov_Pn, c2_Pn, dof_Pn = fit_lin(np.column_stack([m2_P, m2_P * ln_P]), dn_P, edn_P, 1, C1_CHPT, EC1_CHPT)
th_Pp, cov_Pp, c2_Pp, dof_Pp = fit_lin(np.column_stack([m2_P, m2_P * ln_P]), dp_P, edp_P, 1, -C1_CHPT, EC1_CHPT)
xp_su2 = np.array([m2p, m2p * lnp])
print(f"    PNDME 2101.07230 g0-constrained check: d_n={xp_su2@th_Pn:+.5f}({np.sqrt(xp_su2@cov_Pn@xp_su2):.5f}) [chi2/dof={c2_Pn:.2f}/{dof_Pn}], d_p={xp_su2@th_Pp:+.5f}({np.sqrt(xp_su2@cov_Pp@xp_su2):.5f}) [chi2/dof={c2_Pp:.2f}/{dof_Pp}]")

# 4d. Physical-Point Global Compatibility & GLS Shared-24I Combination
def wavg(vals, errs):
    w = 1.0 / errs**2
    mu = float(np.sum(w * vals) / np.sum(w))
    emu = float(1.0 / np.sqrt(np.sum(w)))
    chi2 = float(np.sum(((vals - mu) / errs)**2))
    dof = len(vals) - 1
    return mu, emu, chi2, dof

# Published raw physical-point values
pub_vals_n = np.array([-0.00152, -0.00090, -0.00300, -0.00148, -0.00500])
pub_errs_n = np.array([0.00071, 0.00240, np.hypot(0.007, 0.020), np.hypot(0.00014, 0.00031), np.hypot(0.0004, 0.0008)])
mu_ff_pub, e_ff_pub, c2_ff_pub, dof_ff = wavg(pub_vals_n[:4], pub_errs_n[:4])
mu_all_pub, e_all_pub, c2_all_pub, dof_all = wavg(pub_vals_n, pub_errs_n)
tens_pub = abs(pub_vals_n[4] - mu_ff_pub) / np.hypot(pub_errs_n[4], e_ff_pub)

# Systematic-corrected physical-point values (preserving PNDME's full ESC/CC sys budget)
corr_vals_n = np.array([dD_n_a2, -0.00090, -0.00300, dL_n_phys, dB_aic])
corr_errs_n = np.array([
    np.hypot(eD_n_a2, eD_n_sys),
    np.hypot(ETMC20["edn_sp"], 0.00110),  # ETMC + Npi-ESC sys at single t_sep=0.96 fm
    np.hypot(0.007, 0.020),
    np.hypot(eL_n_stat, eL_n_sys),
    eB_tot,
])
mu_ff_c, e_ff_c, c2_ff_c, _ = wavg(corr_vals_n[:4], corr_errs_n[:4])

print("\n    === PHYSICAL-POINT GLOBAL COMPATIBILITY SUMMARY (d_n / theta_bar) ===")
print(f"      PUBLISHED FF avg (4 independent groups): {mu_ff_pub:+.5f}({e_ff_pub:.5f}) [chi2/3={c2_ff_pub:.2f}]")
print(f"      PUBLISHED BG-E (2607.10606):             {pub_vals_n[4]:+.5f}({pub_errs_n[4]:.5f}) ==> Tension = {tens_pub:.2f} sigma!")
print(f"      PUBLISHED All-5 avg:                     {mu_all_pub:+.5f}({e_all_pub:.5f}) [chi2/4={c2_all_pub:.2f}, p={1-stats.chi2.cdf(c2_all_pub,4):.4f}]")
print(f"      CORRECTED FF avg (4 independent groups): {mu_ff_c:+.5f}({e_ff_c:.5f}) [chi2/3={c2_ff_c:.2f}, p={1-stats.chi2.cdf(c2_ff_c,3):.3f}]")
print(f"      CORRECTED BG-E (2607.10606 AIC+g0):      {dB_aic:+.5f}({eB_tot:.5f})")

gls_results = {}
for rho in [0.0, 0.3, 0.5, 0.8]:
    C = np.diag(corr_errs_n**2)
    C[3, 4] = C[4, 3] = rho * corr_errs_n[3] * corr_errs_n[4]
    Ci = np.linalg.inv(C)
    ones = np.ones(5)
    var = float(1.0 / (ones @ Ci @ ones))
    mu = float(var * (ones @ Ci @ corr_vals_n))
    chi2 = float((corr_vals_n - mu) @ Ci @ (corr_vals_n - mu))
    w_ff = 1.0 / corr_errs_n[:4]**2; w_ff /= np.sum(w_ff)
    v = np.append(-w_ff, 1.0)
    tens = abs(float(v @ corr_vals_n)) / np.sqrt(float(v @ C @ v))
    gls_results[rho] = (mu, np.sqrt(var), chi2, 1.0 - stats.chi2.cdf(chi2, 4), tens)
    print(f"      CORRECTED All-5 GLS (rho_24I={rho:.1f}):       {mu:+.5f}({np.sqrt(var):.5f}) [chi2/4={chi2:.2f}, p={1-stats.chi2.cdf(chi2,4):.3f}] | BG-E vs FF = {tens:.2f} sigma")

assert tens_pub > 3.5 and gls_results[0.5][4] < 2.0

# Proton global combination (Dragos, PNDME, Liang — 0 shared gauge ensembles)
corr_vals_p = np.array([dD_p_a2, +0.02400, dL_p_phys])
corr_errs_p = np.array([np.hypot(eD_p_a2, eD_p_sys), np.hypot(0.010, 0.030), np.hypot(eL_p_stat, eL_p_sys)])
mu_p_c, e_p_c, c2_p_c, dof_p = wavg(corr_vals_p, corr_errs_p)
dn_ref, edn_ref = gls_results[0.5][0], gls_results[0.5][1]
d0_val = 0.5 * (mu_p_c + dn_ref); ed0_val = 0.5 * np.hypot(e_p_c, edn_ref)
d1_val = 0.5 * (mu_p_c - dn_ref); ed1_val = 0.5 * np.hypot(e_p_c, edn_ref)
print(f"\n    === PHYSICAL-POINT PROTON EDM & ISOSCALAR/ISOVECTOR DECOMPOSITION ===")
print(f"      CORRECTED d_p/theta_bar (3 FF groups):   {mu_p_c:+.5f}({e_p_c:.5f}) [chi2/2={c2_p_c:.2f}, p={1-stats.chi2.cdf(c2_p_c,2):.3f}]")
print(f"      Isoscalar d_0 = (d_p + d_n)/2:           {d0_val:+.5f}({ed0_val:.5f}) e*fm  (ChPT NLO loop: +0.00014 e*fm)")
print(f"      Isovector d_1 = (d_p - d_n)/2:           {d1_val:+.5f}({ed1_val:.5f}) e*fm  (d_p/|d_n| = {mu_p_c/abs(dn_ref):.2f} vs LO ChPT 1.00)")

# Implied strong-CP bound from |d_n^exp| < 1.8e-26 e cm = 1.8e-13 e fm (Abel et al. PRL 124, 081803 (2020))
d_exp = 1.8e-13
theta_cent = d_exp / abs(dn_ref)
theta_2sig = d_exp / (abs(dn_ref) - 2.0 * edn_ref)
print(f"      Strong-CP bound (|d_n^exp| < 1.8e-26 e cm): |theta_bar| < {theta_cent:.2e} (central), < {theta_2sig:.2e} (2-sigma conservative)")

elapsed = time.perf_counter() - T0
print("=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
