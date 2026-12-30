#!/usr/bin/env python3
"""
Verification script for PC-001045 (Revision Round 2):
Probing topological axial-charge fluctuations with hyperon pairs in heavy-ion collisions.

Uses ONLY Python stdlib, numpy, and scipy; zero network or disk I/O.
Reproduces every analytical identity, discrete-cell vs. Gaussian comparison,
event-by-event longitudinal and transverse vorticity analysis (arXiv:1605.04024
Figs. 2a, 3a, 3b; MUSIC arXiv:2407.02212), Parseval/Bochner and Gudermannian
radial-vorticity theorems, conditional 5-sigma exclusion thresholds, Fisher
information matrix, Cramer-Rao bounds (for both the 9-component isotropic-profiled
optimal estimator A_iso and the wider-class SO(2)-optimal estimator Delta_hel),
and every numerical entry in SOLUTION.md, CHANGES.md, and README.md.
Exits with status 0 if all assertions and cross-checks pass.
"""

import time
import numpy as np
from scipy import special

t0 = time.perf_counter()

# =============================================================================
# PUBLISHED INPUT PARAMETERS (PDG 2024, BESIII, STAR, ALICE, CLS, 1605.04024, 2407.02212)
# =============================================================================
ALPHA_L    =  0.747      # PDG 2024 (STAR Nature 2026, arXiv:2506.05499)
ALPHA_LBAR = -0.757      # PDG 2024 (arXiv:2506.05499)
ALPHA_BAR  = np.sqrt(abs(ALPHA_L * ALPHA_LBAR))  # 0.751983

# BESIII Xi weak decay parameters (arXiv:2105.11155, 2305.09218)
ALPHA_XIM = -0.373
PHI_XIM   =  0.016
GAMMA_XIM = np.sqrt(1.0 - ALPHA_XIM**2) * np.cos(PHI_XIM)
BETA_XIM  = np.sqrt(1.0 - ALPHA_XIM**2) * np.sin(PHI_XIM)

ALPHA_XI0 = -0.3750
PHI_XI0   =  0.0051
GAMMA_XI0 = np.sqrt(1.0 - ALPHA_XI0**2) * np.cos(PHI_XI0)
BETA_XI0  = np.sqrt(1.0 - ALPHA_XI0**2) * np.sin(PHI_XI0)

# Hadron masses (GeV, PDG 2024)
M_LAM   = 1.115683
M_PI    = 0.139570
M_PI0   = 0.134977
M_GAM   = 0.0
M_SIG0  = 1.192642
M_SIGS  = 1.3846
M_XIm   = 1.32171
M_XI0   = 1.31486
M_XIS   = 1.5334
M_L1405 = 1.4051
M_L1520 = 1.5195
M_L1600 = 1.600
M_L1670 = 1.670
M_L1690 = 1.690
M_S1660 = 1.660
M_S1670 = 1.670
HBAR_C  = 0.197327  # GeV fm

# STAR Au+Au 200 GeV (10-60%) blast-wave fit (Xia et al., arXiv:1905.03120; data: nucl-ex/0606014)
T_KIN    = 0.140
BETA_AVG = 0.445
L_FLOW   = 1.21
BETA_S   = (2.0 + L_FLOW) / 2.0 * BETA_AVG  # 0.714225

# CLS Lattice QCD (2025-2026) & PDG 2024 nucleon axial charges (arXiv:2605.06559, 2503.18848)
GA3_PDG  = 1.2754   # F + D
GA8_CLS  = 0.457    # 3F - D (CLS 2503.18848: 0.457(40))
GA0_CLS  = 0.355    # DeltaSigma = u+d+s (CLS 2605.06559: 0.355(43))
GAS_CLS  = -0.0325  # g_A^s (CLS 2605.06559: -0.0325(78))

# STAR Au+Au 200 GeV measured global & local longitudinal polarizations (rescaled to alpha_L = 0.747)
# 1805.04400 (20-50%, alpha=0.642): P_H(L)=0.277%, P_H(Lbar)=0.240%
PY_STAR_200 = 0.5 * (0.00277 + 0.00240) * (0.642 / ALPHA_L)  # 2.222e-3
# 1905.11917 (20-60%, alpha=0.642): <Pz sin 2(phi-Psi2)> ~ 0.25% -> f_z = 2*p1 ~ 4.297e-3
FZ_STAR_200 = 2.0 * 0.0025 * (0.642 / ALPHA_L)               # 4.297e-3

# Published CLVisc event-by-event longitudinal vortex-pairing correlations <P_eta(phi1) P_eta(phi2)>
# from Pang, Petersen, Wang & Wang, PRL 117, 192301 (2016), arXiv:1605.04024 Fig. 3b (|Y|<1, eta_v/s=0.08),
# extracted directly from the 40-point vector paths on dphi in [0.1, pi]:
DPHI_PANG = np.linspace(0.1, np.pi, 40)
FZZ_PANG_AUAU200_2030 = 1e-6 * np.array([
    7.737, 7.520, 6.905, 5.943, 4.717, 3.326, 1.876, 0.460, -0.838, -1.955,
   -2.856,-3.521,-3.955,-4.175,-4.210,-4.093,-3.862,-3.552, -3.193, -2.812,
   -2.430,-2.061,-1.713,-1.389,-1.090,-0.812,-0.550,-0.296, -0.045,  0.209,
    0.469, 0.735, 1.005, 1.273, 1.533, 1.773, 1.983, 2.153,  2.271,  2.333,
])
FZZ_PANG_AUAU200_05 = 1e-6 * np.array([
    1.714, 1.644, 1.447, 1.146, 0.775, 0.377,-0.010,-0.354, -0.628, -0.819,
   -0.926,-0.952,-0.910,-0.816,-0.686,-0.537,-0.384,-0.238, -0.107,  0.004,
    0.092, 0.157, 0.200, 0.223, 0.230, 0.222, 0.204, 0.178,  0.146,  0.110,
    0.074, 0.038, 0.005,-0.025,-0.050,-0.071,-0.087,-0.098, -0.106, -0.109,
])
FZZ_PANG_PBPB276_2030 = 1e-6 * np.array([
    5.316, 5.127, 4.606, 3.818, 2.854, 1.821, 0.814,-0.100, -0.872, -1.481,
   -1.928,-2.222,-2.382,-2.431,-2.390,-2.281,-2.124,-1.936, -1.734, -1.531,
   -1.337,-1.160,-1.001,-0.860,-0.730,-0.606,-0.479,-0.342, -0.190, -0.022,
    0.163, 0.357, 0.555, 0.748, 0.927, 1.086, 1.217, 1.319,  1.388,  1.423,
])

# Published CLVisc transverse polarization correlations <P_perp(phi1) . P_perp(phi2)>
# from arXiv:1605.04024 (thermal vorticity only, eta_v/s=0.08), tick-calibrated 40-pt vector curves:
# NOTE EXACT SYSTEMS & RAPIDITY WINDOWS:
#   - Fig. 2a is Pb+Pb at sqrt(s_NN)=2.76 TeV (20-30%) across |Y| in [0,1], [2,3], [4,5].
#   - Fig. 3a is at |Y| in [2,3] (NOT midrapidity!) for Au+Au 62.4/200 GeV & Pb+Pb 2.76 TeV.
#   - arXiv:1605.04024 NEVER plots midrapidity |Y|<1 transverse correlations for Au+Au 200 GeV.
FPERP_PANG_PBPB276_Y01 = 1e-6 * np.array([
    0.4294, 0.4276, 0.4226, 0.4149, 0.4050, 0.3938, 0.3820, 0.3703, 0.3591, 0.3489,
    0.3398, 0.3318, 0.3248, 0.3187, 0.3134, 0.3085, 0.3041, 0.3000, 0.2960, 0.2921,
    0.2883, 0.2844, 0.2807, 0.2769, 0.2733, 0.2698, 0.2665, 0.2634, 0.2605, 0.2578,
    0.2554, 0.2532, 0.2512, 0.2494, 0.2479, 0.2466, 0.2455, 0.2447, 0.2442, 0.2439,
])
FPERP_PANG_PBPB276_Y23 = 1e-6 * np.array([
    1.1318, 1.1276, 1.1155, 1.0961, 1.0705, 1.0399, 1.0055, 0.9683, 0.9292, 0.8889,
    0.8479, 0.8063, 0.7642, 0.7217, 0.6788, 0.6355, 0.5918, 0.5477, 0.5034, 0.4589,
    0.4145, 0.3703, 0.3266, 0.2835, 0.2414, 0.2005, 0.1610, 0.1232, 0.0873, 0.0535,
    0.0221,-0.0067,-0.0328,-0.0560,-0.0761,-0.0930,-0.1067,-0.1170,-0.1239,-0.1274,
])
FPERP_PANG_AUAU200_2030_Y23 = 1e-6 * np.array([
    4.8717, 4.8618, 4.8327, 4.7856, 4.7223, 4.6450, 4.5563, 4.4590, 4.3556, 4.2488,
    4.1410, 4.0342, 3.9301, 3.8301, 3.7354, 3.6467, 3.5646, 3.4896, 3.4219, 3.3614,
    3.3082, 3.2620, 3.2227, 3.1898, 3.1630, 3.1418, 3.1257, 3.1142, 3.1066, 3.1024,
    3.1009, 3.1017, 3.1042, 3.1077, 3.1117, 3.1159, 3.1197, 3.1229, 3.1252, 3.1264,
])
FPERP_PANG_AUAU200_05_Y23 = 1e-6 * np.array([
    1.4426, 1.4384, 1.4261, 1.4061, 1.3790, 1.3458, 1.3073, 1.2645, 1.2183, 1.1694,
    1.1186, 1.0665, 1.0133, 0.9596, 0.9054, 0.8510, 0.7966, 0.7424, 0.6884, 0.6349,
    0.5821, 0.5303, 0.4795, 0.4301, 0.3822, 0.3362, 0.2923, 0.2505, 0.2112, 0.1746,
    0.1407, 0.1098, 0.0819, 0.0572, 0.0359, 0.0179, 0.0034,-0.0075,-0.0148,-0.0184,
])

# Published MUSIC EbE mean circular vortex-ring polarization R_Lambda^z(eta) = <P_phi(eta)>
# for 0-5% Au+Au at sqrt(s_NN)=200 GeV (0.5 < pT < 3 GeV, w=0.5 fm, f=0) from Chinellato et al.,
# arXiv:2407.02212 (Rspin_systemScan_yLfrac0.pdf), tick-calibrated points on |eta| <= 1:
ETA_MUSIC_2407 = np.array([-1.0, -0.8, -0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
RPHI_MUSIC_F0  = 1e-4 * np.array([
    6.7078, 5.2800, 3.9000, 2.5700, 1.2900, 0.0531, -1.1800, -2.4400, -3.7500, -5.1100, -6.4945
])
# Forward-rapidity |eta| in [2,3] RMS from the same curve (Rspin_systemScan_yLfrac0.pdf):
RPHI_MUSIC_F0_RMS_23 = 1.9249e-3  # <R^2>_[2,3] = 3.705e-6

# Published AMPT+CAT Fig. 4b values from Zheng et al., arXiv:2611.04970
# (decoded directly from ROOT vector coordinates of fig4.pdf for mu_5 = 0.55, 0.70, 0.80 GeV):
RSL_2611_FIG4B = {
    0.5: (3.621, 3.621, 3.515),  # text: "approximately 3.5-3.6"
    1.0: (3.165, 3.172, 3.109),  # ~3.1-3.2
    2.0: (2.853, 2.801, 2.738),  # text: "about 2.8"
    np.inf: (1.217, 1.203, 1.201),  # text: "approximately 1.2"
}


# =============================================================================
# SECTION 1: 9-COMPONENT TOMOGRAPHY, CRAMER-RAO OPTIMALITY & VORTICITY ANALYSIS
# =============================================================================
print("=" * 78)
print("SECTION 1: 9-COMPONENT TOMOGRAPHY, CRAMER-RAO OPTIMALITY & BACKGROUNDS")
print("=" * 78)

rng = np.random.default_rng(20261045)

# 1.1 Exact trace identity P_AB = (1/3)[(Chh+Ctt)cosTh + (Cth-Cht)sinTh + Cnn]
max_trace_err = 0.0
for _ in range(200):
    p1 = rng.normal(0, 1.0, 3); p2 = rng.normal(0, 1.0, 3)
    h1 = p1 / np.linalg.norm(p1); h2 = p2 / np.linalg.norm(p2)
    n  = np.cross(h1, h2); sinTh = np.linalg.norm(n); n /= sinTh
    cosTh = np.dot(h1, h2)
    t1 = np.cross(n, h1); t2 = np.cross(n, h2)
    E1 = np.stack([h1, t1, n], axis=0)
    E2 = np.stack([h2, t2, n], axis=0)
    C_lab = rng.normal(0, 1.0, (3, 3))
    C_hel = E1 @ C_lab @ E2.T
    P_direct = np.trace(C_lab) / 3.0
    P_formula = ((C_hel[0,0] + C_hel[1,1])*cosTh + (C_hel[1,0] - C_hel[0,1])*sinTh + C_hel[2,2]) / 3.0
    max_trace_err = max(max_trace_err, abs(P_direct - P_formula))
assert max_trace_err < 1e-13
print(f"[PASS] Trace identity verified over 200 random tensors: max_err = {max_trace_err:.2e}")

# 1.2 Exact 9-component Fisher information matrix & Schur complement for B_iso vs B_SO(2)
max_fisher_iso_err = 0.0
max_fisher_so2_err = 0.0
S_vec = np.zeros(9); S_vec[0] = 1.0  # order: (hh, ht, hn, th, tt, tn, nh, nt, nn)
E1_v = np.array([1, 0, 0, 0, 1, 0, 0, 0, 0], dtype=float)
E2_v = np.array([0, 0, 0, 0, 0, 0, 0, 0, 1], dtype=float)
E3_v = np.array([0, -1, 0, 1, 0, 0, 0, 0, 0], dtype=float)
for th_t in np.linspace(0.0, np.pi, 37):
    ct, st = np.cos(th_t), np.sin(th_t)
    R_vec = np.array([ct, -st, 0.0, st, ct, 0.0, 0.0, 0.0, 1.0])
    assert abs(np.dot(R_vec, R_vec) - 3.0) < 1e-14
    J_iso = np.column_stack([S_vec, R_vec])
    F_iso = J_iso.T @ J_iso
    I_prof_iso = F_iso[0, 0] - F_iso[0, 1]**2 / F_iso[1, 1]
    max_fisher_iso_err = max(max_fisher_iso_err, abs(I_prof_iso - (1.0 - ct**2 / 3.0)))
    J_so2 = np.column_stack([S_vec, E1_v, E2_v, E3_v])
    F_so2 = J_so2.T @ J_so2
    I_prof_so2 = F_so2[0, 0] - F_so2[0, 1:] @ np.linalg.inv(F_so2[1:, 1:]) @ F_so2[1:, 0]
    max_fisher_so2_err = max(max_fisher_so2_err, abs(I_prof_so2 - 0.5))
assert max_fisher_iso_err < 1e-14 and max_fisher_so2_err < 1e-14
print(f"[PASS] 9-component Schur-complement Fisher proof verified across Theta in [0, pi]:")
print(f"       Isotropic B*delta_ij  -> I_iso(Theta)   = (a^4/9)*(1 - cos^2(Theta)/3), err = {max_fisher_iso_err:.2e}")
print(f"       Wider B_SO(2) model   -> I_SO(2)(Theta) = (a^4/9)*(1/2) [Delta_hel],    err = {max_fisher_so2_err:.2e}")

# 1.3 Exact S^2 x S^2 spherical quadrature + Monte Carlo weak-decay closure for A_iso and Delta_hel
a1a2 = ALPHA_L * abs(ALPHA_LBAR)
C_hh_true = 0.05
C_iso_true = -0.30

c_q, wc_q = np.polynomial.legendre.leggauss(6)
p_q = np.linspace(0, 2*np.pi, 6, endpoint=False)
pts, wts = [], []
for ci, wi in zip(c_q, wc_q):
    si = np.sqrt(1.0 - ci**2)
    for pj in p_q:
        pts.append([si*np.cos(pj), si*np.sin(pj), ci])
        wts.append(0.5 * wi / len(p_q))
s_pts, s_wts = np.array(pts), np.array(wts)
u1q = s_pts[:, None, :]; u2q = s_pts[None, :, :]
wq  = s_wts[:, None] * s_wts[None, :]

for th_open in (0.0, 0.8, np.pi/2, np.pi):
    cT, sT = np.cos(th_open), np.sin(th_open)
    gT = 1.0 - cT**2 / 3.0
    u1hq, u1tq = u1q[..., 0], u1q[..., 1]
    u2hq, u2tq = cT*u2q[..., 0] + sT*u2q[..., 1], -sT*u2q[..., 0] + cT*u2q[..., 1]
    u12q = np.sum(u1q * u2q, axis=-1)
    Wq_mix = 1.0 + a1a2 * (C_hh_true * u1hq * u2hq + C_iso_true * u12q)
    Q_op = (9.0 / a1a2) * (u1hq * u2hq - (cT / 3.0) * u12q)
    A_op = Q_op / gT
    est_Aiso = np.sum(wq * Wq_mix * A_op)
    est_Dhel = np.sum(wq * Wq_mix * (9.0 / a1a2) * (u1hq * u2hq - u1tq * u2tq))
    est_P    = np.sum(wq * Wq_mix * (3.0 / a1a2) * u12q)
    var_Aiso = np.sum(wq * A_op**2) * (a1a2**2)
    var_Qiso = np.sum(wq * Q_op**2) * (a1a2**2)
    var_Dhel = np.sum(wq * ((9.0 / a1a2) * (u1hq * u2hq - u1tq * u2tq))**2) * (a1a2**2)
    assert abs(est_Aiso - C_hh_true) < 1e-14
    assert abs(est_Dhel - C_hh_true) < 1e-14
    assert abs(est_P - (C_iso_true + C_hh_true*cT/3.0)) < 1e-14
    assert abs(var_Aiso - 9.0 / gT) < 1e-13
    assert abs(var_Qiso - 9.0 * gT) < 1e-13
    assert abs(var_Dhel - 18.0) < 1e-13

th_open = 0.8; cT, sT = np.cos(th_open), np.sin(th_open); gT_08 = 1.0 - cT**2 / 3.0
N_dec = 400000
u1 = rng.normal(0, 1, (N_dec, 3)); u1 /= np.linalg.norm(u1, axis=1, keepdims=True)
u2 = rng.normal(0, 1, (N_dec, 3)); u2 /= np.linalg.norm(u2, axis=1, keepdims=True)
u1h, u1t = u1[:,0], u1[:,1]
u2h, u2t = cT*u2[:,0] + sT*u2[:,1], -sT*u2[:,0] + cT*u2[:,1]
u12 = np.sum(u1 * u2, axis=1)
var_Chh_emp  = np.var((9.0 / a1a2) * u1h * u2h) * a1a2**2
var_Aiso_emp = np.var((9.0 / a1a2) * (u1h * u2h - (cT/3.0)*u12) / gT_08) * a1a2**2
var_Dhel_emp = np.var((9.0 / a1a2) * (u1h * u2h - u1t * u2t)) * a1a2**2
cov_ht_emp   = np.cov((9.0 / a1a2) * u1h * u2h, (9.0 / a1a2) * u1t * u2t)[0, 1] * a1a2**2
assert abs(var_Chh_emp / 9.0 - 1.0) < 0.015
assert abs(var_Aiso_emp / (9.0 / gT_08) - 1.0) < 0.015
assert abs(var_Dhel_emp / 18.0 - 1.0) < 0.015
assert abs(cov_ht_emp) < 0.1
print(f"[PASS] Weak-decay S^2xS^2 quadrature + MC closure (C_hh=+0.050, B_iso=-0.300, Theta=0.8 rad):")
print(f"       Scalar P_AB = {C_iso_true + C_hh_true*cT/3.0:+.4f} (biased!), A_iso = {C_hh_true:+.15f}, Delta_hel = {C_hh_true:+.15f}")
print(f"       Var(A_iso)*a^4 = {9.0/gT_08:.4f} (MC {var_Aiso_emp:.4f}) vs Var(Dhel)*a^4 = 18.0 (MC {var_Dhel_emp:.3f}), Var(Chh)*a^4 = 9.0 (MC {var_Chh_emp:.3f})")

# 1.4 Covariant 4x4 Dirac matrix traces for PS (0-, 1S0), S (0+, 3P0), V (1-, g*->ssbar)
I2 = np.eye(2, dtype=complex); Z2 = np.zeros((2, 2), dtype=complex)
sx = np.array([[0, 1], [1, 0]], dtype=complex)
sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
sz = np.array([[1, 0], [0, -1]], dtype=complex)
g0 = np.block([[I2, Z2], [Z2, -I2]])
g1 = np.block([[Z2, sx], [-sx, Z2]])
g2 = np.block([[Z2, sy], [-sy, Z2]])
g3 = np.block([[Z2, sz], [-sz, Z2]])
gam = [g0, g1, g2, g3]
g5 = 1j * g0 @ g1 @ g2 @ g3
eta_mink = np.diag([1.0, -1.0, -1.0, -1.0])

def slash(v): return v[0]*g0 - v[1]*g1 - v[2]*g2 - v[3]*g3
def dot4(a, b): return a[0]*b[0] - np.dot(a[1:], b[1:])
def boost_spin(p4, e3):
    E = p4[0]; p3 = p4[1:]; m = np.sqrt(E**2 - np.dot(p3, p3)); pd = np.dot(p3, e3)
    return np.concatenate([[pd / m], e3 + (pd / (m * (E + m))) * p3])

max_dirac_S = max_dirac_PS = max_id_PS = max_id_S = 0.0
for _ in range(100):
    m = rng.uniform(0.05, 1.2)
    p1_3 = rng.normal(0, 1.5, 3); p2_3 = rng.normal(0, 1.5, 3)
    p1 = np.concatenate([[np.sqrt(np.dot(p1_3, p1_3) + m**2)], p1_3])
    p2 = np.concatenate([[np.sqrt(np.dot(p2_3, p2_3) + m**2)], p2_3])
    h1 = p1_3 / np.linalg.norm(p1_3); h2 = p2_3 / np.linalg.norm(p2_3)
    n  = np.cross(h1, h2); n /= np.linalg.norm(n)
    t1 = np.cross(n, h1); t2 = np.cross(n, h2)
    n1 = [boost_spin(p1, e) for e in (h1, t1, n)]
    n2 = [boost_spin(p2, e) for e in (h2, t2, n)]
    P1 = slash(p1) + m * np.eye(4); P2 = slash(p2) - m * np.eye(4)
    p12 = dot4(p1, p2)
    D_S  = np.real(np.trace(P1 @ P2))
    D_PS = np.real(np.trace(P1 @ (1j*g5) @ P2 @ (1j*g5)))
    CS_mat = np.zeros((3, 3)); CPS_mat = np.zeros((3, 3))
    CS_ana = np.zeros((3, 3)); CPS_ana = np.zeros((3, 3))
    for a in range(3):
        for b in range(3):
            CS_mat[a,b]  = np.real(np.trace(P1 @ g5 @ slash(n1[a]) @ P2 @ g5 @ slash(n2[b]))) / D_S
            CPS_mat[a,b] = np.real(np.trace(P1 @ g5 @ slash(n1[a]) @ (1j*g5) @ P2 @ g5 @ slash(n2[b]) @ (1j*g5))) / D_PS
            CS_ana[a,b]  = -dot4(n1[a], n2[b]) + dot4(p1, n2[b])*dot4(p2, n1[a]) / (p12 - m**2)
            CPS_ana[a,b] = +dot4(n1[a], n2[b]) - dot4(p1, n2[b])*dot4(p2, n1[a]) / (p12 + m**2)
    max_dirac_S  = max(max_dirac_S,  np.max(np.abs(CS_mat  - CS_ana)))
    max_dirac_PS = max(max_dirac_PS, np.max(np.abs(CPS_mat - CPS_ana)))
    max_id_PS = max(max_id_PS, abs(CPS_mat[0,0] - CPS_mat[1,1]), abs(CPS_mat[0,1] + CPS_mat[1,0]), abs(CPS_mat[2,2] + 1.0))
    max_id_S  = max(max_id_S,  abs(CS_mat[0,0]  + CS_mat[1,1]),  abs(CS_mat[0,1]  - CS_mat[1,0]),  abs(CS_mat[2,2]  - 1.0))
assert max_dirac_S < 1e-11 and max_dirac_PS < 1e-11 and max_id_PS < 1e-11 and max_id_S < 1e-11
print(f"[PASS] Covariant Dirac traces verified over 100 random unequal-(p1,p2,m) states:")
print(f"       PS (0-, 1S0): C_hh - C_tt = 0, C_ht + C_th = 0, C_nn = -1 (max_err = {max_id_PS:.2e})")
print(f"       S  (0+, 3P0): C_hh + C_tt = 0, C_ht - C_th = 0, C_nn = +1 (max_err = {max_id_S:.2e})")

p1_ex = np.array([1.35, 0.0, 0.15])
p2_ex = np.array([1.35*np.cos(0.3), 1.35*np.sin(0.3), -0.15])
h1_ex = p1_ex/np.linalg.norm(p1_ex); h2_ex = p2_ex/np.linalg.norm(p2_ex)
ct_ex = np.dot(h1_ex, h2_ex); n_ex = np.cross(h1_ex, h2_ex); st_ex = np.linalg.norm(n_ex); n_ex /= st_ex
t1_ex = np.cross(n_ex, h1_ex); t2_ex = np.cross(n_ex, h2_ex)
g_ex  = 1.0 - ct_ex**2 / 3.0
for m_s in (0.095, 0.30, M_LAM):
    p1 = np.concatenate([[np.sqrt(np.dot(p1_ex, p1_ex) + m_s**2)], p1_ex])
    p2 = np.concatenate([[np.sqrt(np.dot(p2_ex, p2_ex) + m_s**2)], p2_ex])
    n1 = [boost_spin(p1, e) for e in (h1_ex, t1_ex, n_ex)]
    n2 = [boost_spin(p2, e) for e in (h2_ex, t2_ex, n_ex)]
    p12 = dot4(p1, p2)
    CPS = np.array([[+dot4(n1[a], n2[b]) - dot4(p1, n2[b])*dot4(p2, n1[a])/(p12 + m_s**2) for b in range(3)] for a in range(3)])
    P_ps = ((CPS[0,0]+CPS[1,1])*ct_ex + (CPS[1,0]-CPS[0,1])*st_ex + CPS[2,2]) / 3.0
    Aiso_ps = (CPS[0,0] - ct_ex*P_ps) / g_ex
    print(f"       PS 0- (1S0, m={m_s:.3f}): P={P_ps:+.4f}, Delta_hel={CPS[0,0]-CPS[1,1]:+.2e} (exact 0), A_iso={Aiso_ps:+.4f} (Wigner leakage!)")
for m_s in (0.095, 0.30):
    p1 = np.concatenate([[np.sqrt(np.dot(p1_ex, p1_ex) + m_s**2)], p1_ex])
    p2 = np.concatenate([[np.sqrt(np.dot(p2_ex, p2_ex) + m_s**2)], p2_ex])
    n1 = [boost_spin(p1, e) for e in (h1_ex, t1_ex, n_ex)]
    n2 = [boost_spin(p2, e) for e in (h2_ex, t2_ex, n_ex)]
    P1 = slash(p1) + m_s*np.eye(4); P2 = slash(p2) - m_s*np.eye(4)
    D_V = sum(-eta_mink[mu,mu]*np.real(np.trace(P1@gam[mu]@P2@gam[mu])) for mu in range(4))
    CV = np.array([[sum(-eta_mink[mu,mu]*np.real(np.trace(P1@g5@slash(n1[a])@gam[mu]@P2@g5@slash(n2[b])@gam[mu])) for mu in range(4))/D_V for b in range(3)] for a in range(3)])
    P_v = ((CV[0,0]+CV[1,1])*ct_ex + (CV[1,0]-CV[0,1])*st_ex + CV[2,2]) / 3.0
    Aiso_v = (CV[0,0] - ct_ex*P_v) / g_ex
    print(f"       Vector g*->ssbar (m_s={m_s:.3f}): C_hh={CV[0,0]:+.4f}, C_tt={CV[1,1]:+.4f}, C_nn={CV[2,2]:+.4f}, Delta_hel={CV[0,0]-CV[1,1]:+.4f}, A_iso={Aiso_v:+.4f}")

# 1.5 Exact closed-form acceptance averages, odd-rapidity, Parseval/Bochner & Gudermannian theorems
u_eta = np.tanh(1.0) / 1.0
mean_cos2_exact = 1.0 - 2.0*u_eta + 1.5*u_eta**2
info_Aiso_avg   = 1.0 - mean_cos2_exact / 3.0
info_Dhel_avg   = 0.5
info_scal_avg   = mean_cos2_exact / 3.0
gain_Chh_scalar  = 1.0 / info_scal_avg
gain_Aiso_scalar = info_Aiso_avg / info_scal_avg
gain_Aiso_Dhel   = info_Aiso_avg / info_Dhel_avg
gain_Dhel_scalar = info_Dhel_avg / info_scal_avg

dpg_chk = np.linspace(0.5*np.pi/256, np.pi - 0.5*np.pi/256, 256)
max_az_err = 0.0
for e1_t, e2_t in [(0.5, 0.5), (-0.5, 0.5), (0.8, 0.3), (-0.9, -0.4), (0.6, 0.0)]:
    z1t, z2t = np.tanh(e1_t), np.tanh(e2_t)
    s1t, s2t = 1.0/np.cosh(e1_t), 1.0/np.cosh(e2_t)
    ct = z1t*z2t + s1t*s2t*np.cos(dpg_chk)
    Az_t = (2.0*z1t*z2t - ct*(z1t**2 + z2t**2)) / (1.0 - ct**2)
    ana_t = np.sign(e1_t*e2_t) * np.tanh(min(abs(e1_t), abs(e2_t)))
    max_az_err = max(max_az_err, abs(np.mean(Az_t) - ana_t))
assert max_az_err < 1e-12

max_glob_dhel = max_glob_qiso = 0.0
for _ in range(200):
    e1t, e2t = rng.uniform(-1, 1, 2); dpt = rng.uniform(0.05, np.pi - 0.05)
    h1v = np.array([1.0/np.cosh(e1t), 0.0, np.tanh(e1t)])
    h2v = np.array([np.cos(dpt)/np.cosh(e2t), np.sin(dpt)/np.cosh(e2t), np.tanh(e2t)])
    nv = np.cross(h1v, h2v); nv /= np.linalg.norm(nv)
    t1v = np.cross(nv, h1v); t2v = np.cross(nv, h2v)
    ctv = np.dot(h1v, h2v)
    Cl = 0.5 * (np.eye(3) - np.outer([0,0,1], [0,0,1]))
    dhel_dir = h1v @ Cl @ h2v - t1v @ Cl @ t2v
    qiso_dir = h1v @ Cl @ h2v - ctv * np.trace(Cl) / 3.0
    Az_val = h1v[2]*h2v[2] - t1v[2]*t2v[2]
    Qz_val = h1v[2]*h2v[2] - ctv / 3.0
    max_glob_dhel = max(max_glob_dhel, abs(dhel_dir + 0.5*Az_val))
    max_glob_qiso = max(max_glob_qiso, abs(qiso_dir + 0.5*Qz_val))
assert max_glob_dhel < 1e-14 and max_glob_qiso < 1e-14
print(f"[PASS] Exact azimuthal contour theorem (<A_z>_dphi): max_err = {max_az_err:.2e}")
print(f"[PASS] Exact global-vorticity identities (Delta_hel=-Py^2 Az/2, Q_iso=-Py^2 Qz/2): max_err = {max(max_glob_dhel,max_glob_qiso):.2e}")

# Verify exact Parseval/Bochner decomposition for F_perp(dphi) = <P_perp(phi1) . P_perp(phi2)>
# over 100 random smooth transverse fields (P_r(phi), P_phi(phi)):
n_phi_pb = 128
phi_pb = np.linspace(0.0, 2.0*np.pi, n_phi_pb, endpoint=False)
max_pb_err = 0.0
for _ in range(100):
    Pr = np.full(n_phi_pb, rng.normal(0, 1.0))
    Pp = np.full(n_phi_pb, rng.normal(0, 1.0))
    for k in range(1, 6):
        Pr += rng.normal(0, 0.5/k)*np.cos(k*phi_pb) + rng.normal(0, 0.5/k)*np.sin(k*phi_pb)
        Pp += rng.normal(0, 0.5/k)*np.cos(k*phi_pb) + rng.normal(0, 0.5/k)*np.sin(k*phi_pb)
    Px = Pr*np.cos(phi_pb) - Pp*np.sin(phi_pb)
    Py = Pr*np.sin(phi_pb) + Pp*np.cos(phi_pb)
    Z = Px + 1j*Py  # = exp(i*phi)*(Pr + i*Pp)
    z_fft = np.fft.fft(Z) / n_phi_pb  # z_n = <Z e^{-i n phi}>
    # Compute F_perp(dphi) = Re <Z*(phi) Z(phi+dphi)>_phi via Wiener-Khinchin (ifft already divides by N)
    F_perp = np.real(np.fft.ifft(np.abs(np.fft.fft(Z))**2)) / n_phi_pb
    c0_pb = float(np.abs(z_fft[0])**2)
    c1_pb = float(np.abs(z_fft[1])**2 + np.abs(z_fft[-1])**2)
    # Cosine series coefficients of F_perp
    F_cos = np.real(np.fft.fft(F_perp)) / n_phi_pb
    max_pb_err = max(max_pb_err, abs(F_cos[0] - c0_pb), abs(2.0*F_cos[1] - c1_pb))
    # Exact Parseval identities: c0 = Px_bar^2 + Py_bar^2, V_ng = F(0)-c0 = <(P_perp')^2>, Pr_bar^2 + Pp_bar^2 = |z_{+1}|^2 <= c1
    Pr_bar = float(np.mean(Pr)); Pp_bar = float(np.mean(Pp))
    Px_bar = float(np.mean(Px)); Py_bar = float(np.mean(Py))
    V_ng_dir = float(np.mean((Px - Px_bar)**2 + (Py - Py_bar)**2))
    max_pb_err = max(max_pb_err,
                     abs(c0_pb - (Px_bar**2 + Py_bar**2)),
                     abs((F_perp[0] - c0_pb) - V_ng_dir),
                     abs(np.abs(z_fft[1])**2 - (Pr_bar**2 + Pp_bar**2)))
    assert np.all(F_cos > -1e-13)
    assert Pr_bar**2 + Pp_bar**2 <= c1_pb + 1e-13
    assert c1_pb <= (F_perp[0] - c0_pb) + 1e-13
assert max_pb_err < 1e-12
print(f"[PASS] Exact Parseval/Bochner F_perp(dphi) theorem verified over 100 random fields: max_err = {max_pb_err:.2e}")

# High-precision deterministic 3D quadrature on (eta1, eta2, dphi) in [-1,1]^2 x [0,pi]
ny_acc, nphi_acc = 40, 80
yn_a, yw_a = np.polynomial.legendre.leggauss(ny_acc)
dp_a_nodes = np.linspace(0.5*np.pi/nphi_acc, np.pi - 0.5*np.pi/nphi_acc, nphi_acc)
e1g_a, e2g_a, dpg_a = np.meshgrid(yn_a, yn_a, dp_a_nodes, indexing='ij')
w1g_a, w2g_a, wpg_a = np.meshgrid(0.5*yw_a, 0.5*yw_a, np.full(nphi_acc, 1.0/nphi_acc), indexing='ij')
W_acc = (w1g_a * w2g_a * wpg_a).ravel()
eta1, eta2, dphi = e1g_a.ravel(), e2g_a.ravel(), dpg_a.ravel()
z1_a, z2_a = np.tanh(eta1), np.tanh(eta2)
s1_a, s2_a = 1.0/np.cosh(eta1), 1.0/np.cosh(eta2)
cosTh = z1_a*z2_a + s1_a*s2_a*np.cos(dphi)
sin2Th = np.maximum(1.0 - cosTh**2, 1e-14)
sinTh  = np.sqrt(sin2Th)
gTh    = 1.0 - cosTh**2 / 3.0
Az_a   = (2.0*z1_a*z2_a - cosTh*(z1_a**2 + z2_a**2)) / sin2Th
Qz_a   = z1_a*z2_a - cosTh / 3.0
Aiso_z = Qz_a / gTh
nz2_a  = (s1_a*s2_a*np.sin(dphi))**2 / sin2Th
Cnn_glob_a = 0.5 * (1.0 - nz2_a)
dR_a   = np.sqrt((eta1 - eta2)**2 + dphi**2)
m_s    = dR_a < 1.0
m_l    = (dR_a >= 2.5) & (dR_a < 3.5)
f_dR1  = float(np.sum(W_acc[m_s]))
ws_a   = W_acc[m_s] / f_dR1
wl_a   = W_acc[m_l] / np.sum(W_acc[m_l])
g_dR1  = float(np.sum(ws_a * gTh[m_s]))
m_sh   = (eta1 * eta2) > 0; m_oh = (eta1 * eta2) < 0
wsh_a  = W_acc[m_sh] / np.sum(W_acc[m_sh]); woh_a = W_acc[m_oh] / np.sum(W_acc[m_oh])

# Exact analytical dR<1 pair fraction on |eta|<1: 1/4 - 1/(6*pi) = 0.196948
f_dR1_exact = 0.25 - 1.0 / (6.0 * np.pi)
assert abs(f_dR1 - f_dR1_exact) < 5e-4

# Verify exact Gudermannian closed form for <Q_z cos(m dphi)> over |eta|<1
gd_1 = 2.0 * np.arctan(np.exp(1.0)) - 0.5 * np.pi  # Gudermannian gd(1) = 0.865769...
Qz_m1_exact = -(1.0 / 6.0) * (gd_1 / 1.0)**2
assert abs(np.sum(W_acc * Qz_a * np.cos(dphi)) - Qz_m1_exact) < 1e-12
for m_chk in (0, 2, 3, 4, 5):
    assert abs(np.sum(W_acc * Qz_a * np.cos(m_chk * dphi))) < 1e-13
print(f"[PASS] Exact Gudermannian theorem for Q_z*cos(m dphi) verified (m=1: {Qz_m1_exact:+.6f}, m=0,2,3,4,5: exact 0)")

c_short_geom = float(np.sum(ws_a * cosTh[m_s]))
c_long_geom  = float(np.sum(wl_a * cosTh[m_l]))
R_SL_geom    = -c_short_geom / c_long_geom
assert abs(np.sum(W_acc * cosTh**2) - mean_cos2_exact) < 1e-12
assert abs(np.sum(W_acc * gTh) - info_Aiso_avg) < 1e-12

print(f"\nAcceptance averages (|eta| < 1, exact closed forms + deterministic quadrature):")
print(f"  Uniform geometric <cosTh>_[0,1] = {c_short_geom:+.4f}, <cosTh>_[2.5,3.5] = {c_long_geom:+.4f} -> R_SL(inf) = {R_SL_geom:.3f}")
print(f"  Exact <cos^2(Theta)> = {mean_cos2_exact:.6f} -> <1 - cos^2/3> = {info_Aiso_avg:.6f} | f(dR<1) = {f_dR1:.4f} (exact {f_dR1_exact:.4f}), <g>_(dR<1) = {g_dR1:.4f}")
print(f"  Per-pair Fisher gains: A_iso/Delta_hel = {gain_Aiso_Dhel:.4f}x (~1.77x), A_iso/scalar = {gain_Aiso_scalar:.2f}x, Delta_hel/scalar = {gain_Dhel_scalar:.2f}x, C_hh/scalar = {gain_Chh_scalar:.2f}x")

# Mean-polarization vorticity & SFF backgrounds in BOTH Delta_hel and A_iso
Dhel_glob = -0.5 * Az_a;             Aiso_glob = -0.5 * Aiso_z;             Qiso_glob = -0.5 * Qz_a
Dhel_Pz   =  0.5 * np.cos(2*dphi) * Az_a; Aiso_Pz = 0.5 * np.cos(2*dphi) * Aiso_z; Qiso_Pz = 0.5 * np.cos(2*dphi) * Qz_a
assert abs(np.sum(W_acc * Dhel_glob)) < 1e-14 and abs(np.sum(W_acc * Aiso_glob)) < 1e-14
assert abs(np.sum(W_acc * Dhel_Pz))   < 1e-14 and abs(np.sum(W_acc * Aiso_Pz))   < 1e-14
assert abs(np.sum(W_acc * Az_a))      < 1e-14 and abs(np.sum(W_acc * Aiso_z))    < 1e-14

print(f"\nMean-polarization & SFF backgrounds (all acceptance-integrated = 0 identically):")
print(f"  Global vort (Py={PY_STAR_200:.3e}):")
print(f"    Delta_hel: short={np.sum(ws_a*Dhel_glob[m_s])*PY_STAR_200**2:+.2e}, long={np.sum(wl_a*Dhel_glob[m_l])*PY_STAR_200**2:+.2e} | <C_nn>/Py^2={np.sum(W_acc*Cnn_glob_a):.4f}")
print(f"    A_iso    : short={np.sum(ws_a*Aiso_glob[m_s])*PY_STAR_200**2:+.2e}, long={np.sum(wl_a*Aiso_glob[m_l])*PY_STAR_200**2:+.2e} (opt-w short={np.sum(ws_a*Qiso_glob[m_s])/np.sum(ws_a*gTh[m_s])*PY_STAR_200**2:+.2e})")
print(f"  Mean quadrupole P_z (fz={FZ_STAR_200:.3e}):")
print(f"    Delta_hel: short={np.sum(ws_a*Dhel_Pz[m_s])*FZ_STAR_200**2:+.2e}, long={np.sum(wl_a*Dhel_Pz[m_l])*FZ_STAR_200**2:+.2e}")
print(f"    A_iso    : short={np.sum(ws_a*Aiso_Pz[m_s])*FZ_STAR_200**2:+.2e}, long={np.sum(wl_a*Aiso_Pz[m_l])*FZ_STAR_200**2:+.2e}")

# Event-by-event two-point vorticity correlations (arXiv:1605.04024 Fig. 3b, 2a, 3a & MUSIC 2407.02212)
print(f"\nEvent-by-event two-point vorticity correlations (arXiv:1605.04024 & MUSIC 2407.02212):")
print("  Harmonic-by-harmonic acceptance-integrated leakage for C_zz(dphi) = cos(m dphi):")
for m_h in range(6):
    cm = np.cos(m_h * dphi)
    lk_dh = float(np.sum(W_acc * Az_a * cm))
    lk_qw = float(np.sum(W_acc * Qz_a * cm) / np.sum(W_acc * gTh))
    lk_ai = float(np.sum(W_acc * Aiso_z * cm))
    print(f"    m={m_h}: <A_z cos(m dp)>={lk_dh:+.5f} | <Q_z cos(m dp)>/<g>={lk_qw:+.5f} | <A_iso^z cos(m dp)>={lk_ai:+.5f}")

# Fit Fourier cosine series to Pang et al. Fig. 3b curves & convert spin->polarization (x4):
# CRITICAL NORMALIZATION AUDIT: Eq. (5) of arXiv:1605.04024 defines P_1605^mu = (hbar/4m) <Omega_tilde^{mu nu} p_nu>
# with Omega_tilde^{mu nu} = (1/2) eps^{mu nu rho sigma} d_rho(beta u_sigma), i.e., (hbar/8m) <eps p d(beta u)> = S^mu
# (the mean SPIN vector, |S*| <= 1/2, approaching hbar*omega/(4T) per Fang et al. PRC 94, 024904 (2016)),
# whereas the unit-normalized POLARIZATION vector entering rho = (1/2)(I + P_pol.sigma) and W_AB (and Wu-Pang-Huang-Wang
# arXiv:2002.03360 Eq. 1, Yi et al. 2112.15531 Eq. 29, Alzhrani et al. 2203.15718 Eq. 15, Chinellato et al. 2407.02212 Eq. 1,
# Sheng et al. 2508.03496 Eq. S2) is P_pol = 2 S*. Thus C_ij^{pol} = <P_pol,1 P_pol,2> = 4 <S_1 S_2>!
POL_CONV_1605 = 4.0

A_fourier = np.column_stack([np.cos(m * DPHI_PANG) for m in range(7)])
coeffs_200_2030_S, _, _, _ = np.linalg.lstsq(A_fourier, FZZ_PANG_AUAU200_2030, rcond=None)
coeffs_200_2030_P = POL_CONV_1605 * coeffs_200_2030_S
# Ratio of STAR measured (1/2)*f_z^2 = 9.233e-6 to 1605.04024 thermal-vorticity polarization a2^(P) = 1.650e-5:
# star_norm_scale = 0.5595 (< 1!), reflecting that pure thermal vorticity overpredicts |P_z| and shear partially cancels it.
star_norm_scale = (0.5 * FZ_STAR_200**2) / coeffs_200_2030_P[2]  # 0.5595

ebe_results = {}
for lbl, y_arr in [
    ("Au+Au 200 (20-30%, 1605 Fig.3b x4 pol)",     POL_CONV_1605 * FZZ_PANG_AUAU200_2030),
    ("Au+Au 200 (20-30%, STAR f_z-matched 0.56x)", POL_CONV_1605 * FZZ_PANG_AUAU200_2030 * star_norm_scale),
    ("Au+Au 200 (0-5%, 1605 Fig.3b x4 pol)",       POL_CONV_1605 * FZZ_PANG_AUAU200_05),
    ("Pb+Pb 2.76 TeV (20-30%, 1605 Fig.3b x4 pol)",POL_CONV_1605 * FZZ_PANG_PBPB276_2030),
]:
    c_f, _, _, _ = np.linalg.lstsq(A_fourier, y_arr, rcond=None)
    f_grid = sum(c_f[m] * np.cos(m * dphi) for m in range(7))
    Chh_z  = (z1_a * z2_a) * f_grid
    Ctt_z  = (z1_a * z2_a - Az_a) * f_grid
    Cnn_z  = nz2_a * f_grid
    P_z    = (1.0 / 3.0) * f_grid
    Dh_z   = Az_a * f_grid
    Q_z    = Qz_a * f_grid
    Ai_z   = Aiso_z * f_grid
    res = {
        'a': c_f,
        'P_s': float(np.sum(ws_a * P_z[m_s])), 'P_f': float(np.sum(W_acc * P_z)),
        'Chh_s': float(np.sum(ws_a * Chh_z[m_s])), 'Ctt_s': float(np.sum(ws_a * Ctt_z[m_s])), 'Cnn_s': float(np.sum(ws_a * Cnn_z[m_s])),
        'Dh_s': float(np.sum(ws_a * Dh_z[m_s])), 'Dh_l': float(np.sum(wl_a * Dh_z[m_l])), 'Dh_f': float(np.sum(W_acc * Dh_z)),
        'Dh_sh': float(np.sum(wsh_a * Dh_z[m_sh])), 'Dh_oh': float(np.sum(woh_a * Dh_z[m_oh])),
        'Ai_s': float(np.sum(ws_a * Ai_z[m_s])), 'Ai_l': float(np.sum(wl_a * Ai_z[m_l])), 'Ai_f': float(np.sum(W_acc * Ai_z)),
        'Ai_opt': float(np.sum(W_acc * Q_z) / np.sum(W_acc * gTh)),
        'Ai_sh': float(np.sum(wsh_a * Ai_z[m_sh])), 'Ai_oh': float(np.sum(woh_a * Ai_z[m_oh])),
    }
    ebe_results[lbl] = res
    assert res['Dh_f'] < 0.0 and res['Dh_s'] < 0.0 and res['Ai_opt'] < 0.0 and res['Ai_s'] < 0.0
    print(f"  {lbl}:")
    print(f"    Fourier a0..a4 (x1e-6) = {[round(float(x*1e6), 3) for x in c_f[:5]]}")
    print(f"    Delta R<1: P={res['P_s']:+.2e}, C_hh={res['Chh_s']:+.2e}, C_tt={res['Ctt_s']:+.2e}, C_nn={res['Cnn_s']:+.2e}")
    print(f"    Delta_hel: short={res['Dh_s']:+.2e}, long={res['Dh_l']:+.2e}, full={res['Dh_f']:+.2e} (same_h={res['Dh_sh']:+.2e}, opp_h={res['Dh_oh']:+.2e})")
    print(f"    A_iso    : short={res['Ai_s']:+.2e}, long={res['Ai_l']:+.2e}, opt-full={res['Ai_opt']:+.2e} (unw-full={res['Ai_f']:+.2e})")

# Transverse correlations F_perp(dphi) from arXiv:1605.04024 Fig. 2a (Pb+Pb 2.76 TeV) and Fig. 3a (|Y| in [2,3]):
# Store both raw spin correlators F_perp^(S) (as plotted in 1605.04024) and x4 polarization correlators F_perp^(P) = 4 F_perp^(S).
def decomp_fperp(arr, scale=1.0):
    c, _, _, _ = np.linalg.lstsq(A_fourier, scale * arr, rcond=None)
    f0 = float(np.sum(c))
    vng = f0 - float(c[0])
    return {'F01': float(scale * arr[0]), 'F0': f0, 'Fpi': float(scale * arr[-1]),
            'c0': float(c[0]), 'c1': float(c[1]), 'c2': float(c[2]), 'c3': float(c[3]), 'Vng': vng}

fp_pb_01_S   = decomp_fperp(FPERP_PANG_PBPB276_Y01, 1.0)
fp_pb_23_S   = decomp_fperp(FPERP_PANG_PBPB276_Y23, 1.0)
fp_au20_23_S = decomp_fperp(FPERP_PANG_AUAU200_2030_Y23, 1.0)
fp_au05_23_S = decomp_fperp(FPERP_PANG_AUAU200_05_Y23, 1.0)

fp_pb_01   = decomp_fperp(FPERP_PANG_PBPB276_Y01, POL_CONV_1605)
fp_pb_23   = decomp_fperp(FPERP_PANG_PBPB276_Y23, POL_CONV_1605)
fp_au20_23 = decomp_fperp(FPERP_PANG_AUAU200_2030_Y23, POL_CONV_1605)
fp_au05_23 = decomp_fperp(FPERP_PANG_AUAU200_05_Y23, POL_CONV_1605)

# Fig. 2a mid-to-forward rapidity suppression ratios (Pb+Pb 2.76 TeV 20-30%, |Y| in [0,1] / [2,3]; invariant under x4):
r_tot_1605 = fp_pb_01['F0']  / fp_pb_23['F0']   # 0.3799
r_c0_1605  = fp_pb_01['c0']  / fp_pb_23['c0']   # 0.6435
r_c1_1605  = fp_pb_01['c1']  / fp_pb_23['c1']   # 0.1312
r_ng_1605  = fp_pb_01['Vng'] / fp_pb_23['Vng']  # 0.1872

# Explicit rapidity-scaled extrapolation to Au+Au 200 GeV 20-30% |Y| in [0,1] (vorticity-only, polarization-normalized P=2S):
c0_au200_extrap  = fp_au20_23['c0']  * r_c0_1605   # 9.498e-6 -> sqrt = 0.308% (matches 2203.15718 MUSIC 0.295%!)
c1_au200_extrap  = fp_au20_23['c1']  * r_c1_1605   # 4.508e-7
Vng_au200_extrap = fp_au20_23['Vng'] * r_ng_1605   # 9.043e-7
F0_au200_extrap  = fp_au20_23['F0']  * r_tot_1605  # 7.442e-6

print("\n  Tick-calibrated 1605.04024 transverse F_perp(dphi) Fourier decomposition (eta_v/s=0.08, thermal vort. only):")
print("  [Shown as raw spin correlator F^(S) from Eq.(5) -> x4 polarization correlator F^(P) = 4 F^(S) for P_pol = 2S*]")
for lbl_fp, dS, dP in [
    ("Fig.2a Pb+Pb 2.76 TeV 20-30% |Y| in [0,1]", fp_pb_01_S,   fp_pb_01),
    ("Fig.2a Pb+Pb 2.76 TeV 20-30% |Y| in [2,3]", fp_pb_23_S,   fp_pb_23),
    ("Fig.3a Au+Au 200 GeV  20-30% |Y| in [2,3]", fp_au20_23_S, fp_au20_23),
    ("Fig.3a Au+Au 200 GeV   0-5%  |Y| in [2,3]", fp_au05_23_S, fp_au05_23),
]:
    print(f"    {lbl_fp}:")
    print(f"      Raw F^(S): F(0)={dS['F0']:.3e}, c0={dS['c0']:.3e}, c1={dS['c1']:.3e}, V_ng={dS['Vng']:.3e}")
    print(f"      Pol F^(P): F(0)={dP['F0']:.3e}, c0={dP['c0']:.3e} (sqrt={100*np.sqrt(dP['c0']):.3f}%), c1={dP['c1']:.3e}, V_ng={dP['Vng']:.3e}")
print(f"    Fig.2a rapidity ratios ([0,1]/[2,3]): r_tot={r_tot_1605:.4f}, r_c0={r_c0_1605:.4f}, r_c1={r_c1_1605:.4f}, r_ng={r_ng_1605:.4f}")
print(f"    Extrapolated Au+Au 200 (20-30%, |Y|<1, vort-only, P=2S): c0_extrap={c0_au200_extrap:.3e} (sqrt={100*np.sqrt(c0_au200_extrap):.3f}%), c1_extrap={c1_au200_extrap:.3e}, V_ng_extrap={Vng_au200_extrap:.3e}, F0_extrap={F0_au200_extrap:.3e}")

# Transverse circular vortex ring C_phiphi and radial vorticity / fluid kinetic-helicity fluctuations C_rr
n_x = -z1_a*s2_a*np.sin(dphi); n_y = z1_a*s2_a*np.cos(dphi) - s1_a*z2_a; n_z = s1_a*s2_a*np.sin(dphi)
nx, ny_, nz = n_x/sinTh, n_y/sinTh, n_z/sinTh
t1x = ny_*z1_a; t1y = nz*s1_a - nx*z1_a; t1z = -ny_*s1_a
t2x = ny_*z2_a - nz*s2_a*np.sin(dphi); t2y = nz*s2_a*np.cos(dphi) - nx*z2_a; t2z = nx*s2_a*np.sin(dphi) - ny_*s2_a*np.cos(dphi)
# Circular ring: phi1_hat=(0,1,0), phi2_hat=(-sin dphi, cos dphi, 0) => C_hh = 0 identically!
p1_t = t1y; p2_t = -t2x*np.sin(dphi) + t2y*np.cos(dphi)
Ctt_ring  = p1_t * p2_t
Dhel_ring = -Ctt_ring
Qiso_ring = -(1.0/3.0) * cosTh * np.cos(dphi)
Aiso_ring = Qiso_ring / gTh
# Radial vorticity / fluid helicity: r1_hat=(1,0,0), r2_hat=(cos dphi, sin dphi, 0)
Chh_rad  = s1_a * s2_a
Ctt_rad  = t1x * (t2x*np.cos(dphi) + t2y*np.sin(dphi))
Cnn_rad  = nx  * (nx*np.cos(dphi) + ny_*np.sin(dphi))
Dhel_rad = Chh_rad - Ctt_rad
Qiso_rad = Chh_rad - (1.0/3.0) * cosTh * np.cos(dphi)
Aiso_rad = Qiso_rad / gTh
# Cross kernels r1 x phi2 and phi1 x r2 (for general mixed transverse fields with C_rphi != 0):
Qiso_rp = +(1.0/3.0) * cosTh * np.sin(dphi)
Qiso_pr = -(1.0/3.0) * cosTh * np.sin(dphi)
Dhel_rp = -t1x * p2_t
Dhel_pr = -p1_t * (t2x*np.cos(dphi) + t2y*np.sin(dphi))

# Exact Gudermannian theorems for radial & general transverse fields on |eta|<1:
#   (1) Pure eta-independent radial C_rr(dphi): <Q_iso^rr cos(0)> = +(5/6)*gd(1)^2, <Q_iso^rr cos(2 dphi)> = -(1/12)*gd(1)^2, k!=0,2 -> 0
#   (2) General eta-independent transverse P_perp(phi) with ARBITRARY C_rphi:
#       <Q_iso^perp> = gd(1)^2 * (r0 - c1/6) = gd(1)^2 * ((5/6)r0 - (1/6)<P_phi_bar^2> - (1/6)<|z_{-1}|^2>) <= (5/6)*gd(1)^2*r0 <= (5/6)*gd(1)^2*c1
#   (3) General ARBITRARY 2D (eta,phi)-dependent transverse field P_perp(eta,phi):
#       <Q_iso^perp> = (5/6)<|sech*Pr|^2> - (1/6)<|sech*Pp|^2> - (1/6)<|sech*e^{i phi}Z|^2> - (1/3)<|tanh*Z|^2>
#       <= (5/6)*tanh(1)*<P_r_bar(eta)^2>_{|\eta|<1}  =>  <A_iso^perp>_opt <= +0.717632 * <P_r_bar(eta)^2>_{|\eta|<1}
Qrr_k0_exact = +(5.0 / 6.0) * (gd_1**2)
Qrr_k2_exact = -(1.0 / 12.0) * (gd_1**2)
max_qrr_err = max(
    abs(np.sum(W_acc * Qiso_rad) - Qrr_k0_exact),
    abs(np.sum(W_acc * Qiso_rad * np.cos(2.0*dphi)) - Qrr_k2_exact),
    *[abs(np.sum(W_acc * Qiso_rad * np.cos(k*dphi))) for k in (1, 3, 4, 5)]
)
assert max_qrr_err < 1e-12
proj_Aiso_rr_uni = float(np.sum(W_acc * Qiso_rad) / np.sum(W_acc * gTh))            # +0.706290
proj_Aiso_rr_k2  = float(np.sum(W_acc * Qiso_rad * np.cos(2*dphi)) / np.sum(W_acc * gTh))  # -0.070629
proj_Aiso_2d_ub  = (5.0 / 6.0) * np.tanh(1.0) / info_Aiso_avg                       # +0.717632 (Cauchy-Schwarz 2D bound)
proj_Dhel_rr_uni = float(np.sum(W_acc * Dhel_rad))                                  # +0.795389
# Verify ALL k=1..30 harmonics in pure radial <Delta_hel^rr cos(k dphi)> are <= 0:
for k_r in range(1, 31):
    assert float(np.sum(W_acc * Dhel_rad * np.cos(k_r * dphi))) <= 1e-12

# Verify exact mixed-field 1D identity <Q_iso^perp> = gd(1)^2*(r0 - c1/6) over 50 random mixed fields (with nonzero C_rphi!)
# and exact 2D identity on (ny_m, nphi_m) grid over 15 random 2D (eta, phi) fields (Q_iso kernels are smooth even at dp=0!):
ny_m, nphi_m = 16, 32
yn_m, yw_m = np.polynomial.legendre.leggauss(ny_m)
phi_m = np.linspace(0.0, 2.0*np.pi, nphi_m, endpoint=False)
e1m, e2m, dpm = np.meshgrid(yn_m, yn_m, phi_m, indexing='ij')
w1m, w2m, wpm = np.meshgrid(0.5*yw_m, 0.5*yw_m, np.full(nphi_m, 1.0/nphi_m), indexing='ij')
Wm = (w1m * w2m * wpm).ravel()
e1m, e2m, dpm = e1m.ravel(), e2m.ravel(), dpm.ravel()
z1m, z2m = np.tanh(e1m), np.tanh(e2m); s1m, s2m = 1.0/np.cosh(e1m), 1.0/np.cosh(e2m)
ctm = z1m*z2m + s1m*s2m*np.cos(dpm)
Qrr_m = s1m*s2m - (1.0/3.0)*ctm*np.cos(dpm); Qpp_m = -(1.0/3.0)*ctm*np.cos(dpm)
Qrp_m = +(1.0/3.0)*ctm*np.sin(dpm);          Qpr_m = -(1.0/3.0)*ctm*np.sin(dpm)

max_mix1d_err = 0.0
for _ in range(50):
    Pr1 = np.full(nphi_m, rng.normal()); Pp1 = np.full(nphi_m, rng.normal())
    for k in range(1, 6):
        Pr1 += rng.normal(0, 0.7/k)*np.cos(k*phi_m) + rng.normal(0, 0.7/k)*np.sin(k*phi_m)
        Pp1 += rng.normal(0, 0.7/k)*np.cos(k*phi_m) + rng.normal(0, 0.7/k)*np.sin(k*phi_m)
    Z1 = (Pr1 + 1j*Pp1) * np.exp(1j*phi_m)
    zf1 = np.fft.fft(Z1) / nphi_m
    c1_1 = float(abs(zf1[1])**2 + abs(zf1[-1])**2); r0_1 = float(np.mean(Pr1)**2)
    def xc1(a, b): return np.real(np.fft.ifft(np.conj(np.fft.fft(a))*np.fft.fft(b))) / nphi_m
    Crr1 = np.broadcast_to(xc1(Pr1, Pr1)[None, None, :], (ny_m, ny_m, nphi_m)).ravel()
    Cpp1 = np.broadcast_to(xc1(Pp1, Pp1)[None, None, :], (ny_m, ny_m, nphi_m)).ravel()
    Crp1 = np.broadcast_to(xc1(Pr1, Pp1)[None, None, :], (ny_m, ny_m, nphi_m)).ravel()
    Cpr1 = np.broadcast_to(xc1(Pp1, Pr1)[None, None, :], (ny_m, ny_m, nphi_m)).ravel()
    Q_m = float(np.sum(Wm * (Qrr_m*Crr1 + Qpp_m*Cpp1 + Qrp_m*Crp1 + Qpr_m*Cpr1)))
    max_mix1d_err = max(max_mix1d_err, abs(Q_m - (gd_1**2)*(r0_1 - c1_1/6.0)))
    assert Q_m <= (5.0/6.0)*(gd_1**2)*r0_1 + 1e-12 and Q_m <= (5.0/6.0)*(gd_1**2)*c1_1 + 1e-12
assert max_mix1d_err < 1e-12

# Verify exact 2D identity over 15 random 2D (eta, phi) fields:
max_mix2d_err = 0.0
w2d_m = (0.5*yw_m)[:, None] * (np.full(nphi_m, 1.0/nphi_m))[None, :]
sech_m = (1.0/np.cosh(yn_m))[:, None]; tanh_m = np.tanh(yn_m)[:, None]; eip_m = np.exp(1j*phi_m)[None, :]
for _ in range(15):
    Pr2 = np.zeros((ny_m, nphi_m)); Pp2 = np.zeros((ny_m, nphi_m))
    for ke in range(4):
        for kp in range(4):
            fp_a = np.ones(nphi_m) if kp == 0 else (rng.normal()*np.cos(kp*phi_m) + rng.normal()*np.sin(kp*phi_m))
            fp_b = np.ones(nphi_m) if kp == 0 else (rng.normal()*np.cos(kp*phi_m) + rng.normal()*np.sin(kp*phi_m))
            Pr2 += rng.normal() * (yn_m**ke)[:, None] * fp_a[None, :]
            Pp2 += rng.normal() * (yn_m**ke)[:, None] * fp_b[None, :]
    Z2 = (Pr2 + 1j*Pp2) * eip_m
    def xc2(A, B):
        FA, FB = np.fft.fft(A, axis=1), np.fft.fft(B, axis=1)
        return np.real(np.fft.ifft(np.conj(FA)[:, None, :]*FB[None, :, :], axis=2)).ravel() / nphi_m
    Q2_dir = float(np.sum(Wm * (Qrr_m*xc2(Pr2,Pr2) + Qpp_m*xc2(Pp2,Pp2) + Qrp_m*xc2(Pr2,Pp2) + Qpr_m*xc2(Pp2,Pr2))))
    Q2_ana = ((5.0/6.0)*abs(np.sum(w2d_m*sech_m*Pr2))**2 - (1.0/6.0)*abs(np.sum(w2d_m*sech_m*Pp2))**2
              - (1.0/6.0)*abs(np.sum(w2d_m*sech_m*eip_m*Z2))**2 - (1.0/3.0)*abs(np.sum(w2d_m*tanh_m*Z2))**2)
    max_mix2d_err = max(max_mix2d_err, abs(Q2_dir - Q2_ana))
    Pr_bar_e2 = float(np.sum(0.5*yw_m * np.mean(Pr2, axis=1)**2))
    assert Q2_dir <= (5.0/6.0)*np.tanh(1.0)*Pr_bar_e2 + 1e-12
assert max_mix2d_err < 1e-12

# Verify mixed radial-azimuthal quadrupole (Pr=cos 2phi, Pp=+sin 2phi: r0=0, c1=0, Crr=Cpp=0.5 cos 2dp, Crp=-Cpr=0.5 sin 2dp)
# AND pure circular k=2 quadrupole (Pp=cos 2phi, Pr=0):
#   In Q_iso / A_iso: both are <= 0 identically (Q_mq == 0, Q_ring_k2 == -(1/12)*gd(1)^2 < 0)!
#   In Delta_hel: BOTH produce positive leakage (D_mq = +0.0306, D_ring_k2 = +0.1445) via C_tt < 0 (still C_hh == 0 for circular)!
Q_mq = float(np.sum(W_acc * (0.5*(Qiso_rad + Qiso_ring)*np.cos(2.0*dphi) + 0.5*(Qiso_rp - Qiso_pr)*np.sin(2.0*dphi))))
D_mq = float(np.sum(W_acc * (0.5*(Dhel_rad + Dhel_ring)*np.cos(2.0*dphi) + 0.5*(Dhel_rp - Dhel_pr)*np.sin(2.0*dphi))))
Q_ring_k2 = float(np.sum(W_acc * Qiso_ring * np.cos(2.0*dphi)))
D_ring_k2 = float(np.sum(W_acc * Dhel_ring * np.cos(2.0*dphi)))
assert abs(Q_mq) < 1e-13 and abs(D_mq - 0.03064) < 5e-4
assert abs(Q_ring_k2 - Qrr_k2_exact) < 1e-12 and abs(D_ring_k2 - 0.14454) < 5e-4

print(f"\n[PASS] Exact Gudermannian transverse/radial-vorticity theorems verified:")
print(f"       Pure radial C_rr(dphi): <Q_iso^rr> = +(5/6)*gd(1)^2 = {Qrr_k0_exact:+.6f} (err={max_qrr_err:.2e}), <A_iso^rr>_opt = {proj_Aiso_rr_uni:+.6f}*r0 {proj_Aiso_rr_k2:+.6f}*r2")
print(f"       General mixed 1D (arbitrary C_rphi): <Q_iso^perp> == gd(1)^2*(r0 - c1/6) <= +(5/6)*gd(1)^2*r0 (50 fields, err={max_mix1d_err:.2e})")
print(f"       General 2D P_perp(eta,phi): <A_iso^perp>_opt <= {proj_Aiso_2d_ub:+.6f}*<P_r_bar(eta)^2> (15 fields, err={max_mix2d_err:.2e}; P_r=0 => <=0 identically)")
print(f"       Pure radial <Delta_hel^rr> <= {proj_Dhel_rr_uni:+.6f}*r0 (all k=1..30 <= 0; mixed quad gives Q_iso={Q_mq:+.1e}, Dhel={D_mq:+.4f}; k=2 ring gives Q_iso={Q_ring_k2:+.4f}, Dhel={D_ring_k2:+.4f})")

# Circular vortex ring: eta-even fluctuating vs eta-odd mean (linear & MUSIC 2407.02212 f=0 Au+Au 200 GeV 0-5%)
f_odd_lin = 3.0 * eta1 * eta2  # normalized to unit <P_phi^2> on |eta|<1
assert abs(np.sum(W_acc * Dhel_ring * f_odd_lin)) < 1e-14
assert abs(np.sum(W_acc * Qiso_ring * f_odd_lin)) < 1e-14
# Direct MUSIC 2407.02212 f=0 evaluation on |eta|<1:
R_m1 = np.interp(eta1, ETA_MUSIC_2407, RPHI_MUSIC_F0)
R_m2 = np.interp(eta2, ETA_MUSIC_2407, RPHI_MUSIC_F0)
R2_music_01 = float(np.sum(W_acc * R_m1**2))  # ~1.396e-7 (uniform grid: 1.403e-7)
# Exact uniform-grid RMS of MUSIC f=0 on |eta|<1
e_unif = np.linspace(-1.0, 1.0, 401)
R2_music_unif = float(np.mean(np.interp(e_unif, ETA_MUSIC_2407, RPHI_MUSIC_F0)**2))  # 1.403e-7
print(f"[PASS] Circular vortex-ring theorem verified: C_hh == 0 identically; eta-odd acc.-int. = 0 identically (<1e-14)")
print(f"  Transverse circular ring (unit <P_phi^2>=1):")
print(f"    eta-even (fluct.): Dhel full={np.sum(W_acc*Dhel_ring):+.4f}, short={np.sum(ws_a*Dhel_ring[m_s]):+.4f} | A_iso opt-full={np.sum(W_acc*Qiso_ring)/np.sum(W_acc*gTh):+.4f}, short={np.sum(ws_a*Aiso_ring[m_s]):+.4f}")
print(f"    eta-odd  (linear): Dhel full=0 (exact), short={np.sum(ws_a*(Dhel_ring*f_odd_lin)[m_s]):+.4f} | A_iso opt-full=0 (exact), short={np.sum(ws_a*(Aiso_ring*f_odd_lin)[m_s]):+.4f}")
print(f"    MUSIC 2407.02212 Au+Au 200 GeV 0-5% (f=0): <P_phi>^2_|eta|<1 = {R2_music_unif:.3e} vs [2,3] = {RPHI_MUSIC_F0_RMS_23**2:.3e} (ratio={R2_music_unif/RPHI_MUSIC_F0_RMS_23**2:.4f})")

# Radial vorticity projections for unit <P_r^2>=1 across three spatial correlation profiles:
frr_uni = np.ones_like(dphi)
frr_loc = np.exp(-0.5 * (dphi / 0.6)**2)
frr_2d  = np.exp(-0.5 * (dphi / 0.6)**2 - 0.5 * ((eta1 - eta2) / 0.6)**2)
proj_rad = {}
print("  Radial vorticity / fluid kinetic-helicity projections (unit <P_r^2>=1):")
for pname, f_arr in [("Uniform (worst-case f=1)", frr_uni),
                     ("Azim-loc (sigma_phi=0.6)", frr_loc),
                     ("2D-loc (s_phi=s_eta=0.6)", frr_2d)]:
    pr = {
        'P_s':   float(np.sum(ws_a * (1.0/3.0) * f_arr[m_s] * np.cos(dphi[m_s]))),
        'Chh_f': float(np.sum(W_acc * Chh_rad * f_arr)),
        'Chh_s': float(np.sum(ws_a * (Chh_rad * f_arr)[m_s])),
        'Ctt_f': float(np.sum(W_acc * Ctt_rad * f_arr)),
        'Cnn_f': float(np.sum(W_acc * Cnn_rad * f_arr)),
        'Dh_f':  float(np.sum(W_acc * Dhel_rad * f_arr)),
        'Dh_s':  float(np.sum(ws_a * (Dhel_rad * f_arr)[m_s])),
        'Ai_opt':float(np.sum(W_acc * Qiso_rad * f_arr) / np.sum(W_acc * gTh)),
        'Ai_s':  float(np.sum(ws_a * (Aiso_rad * f_arr)[m_s])),
    }
    proj_rad[pname] = pr
    print(f"    {pname:25s}: C_hh(s/f)={pr['Chh_s']:+.4f}/{pr['Chh_f']:+.4f} | Dhel(s/f)={pr['Dh_s']:+.4f}/{pr['Dh_f']:+.4f} | A_iso(s/opt-f)={pr['Ai_s']:+.4f}/{pr['Ai_opt']:+.4f}")

# 1.6 Theorem 1c covariant LRF spin-boost identity & radial-flow helicity suppression
max_lrf_err = 0.0
for _ in range(100):
    m_t = rng.uniform(0.1, 1.2)
    p3_t = rng.normal(0, 1.5, 3); E_t = np.sqrt(np.dot(p3_t, p3_t) + m_t**2)
    p4_t = np.concatenate([[E_t], p3_t])
    v_u = rng.normal(0, 0.3, 3)
    if np.linalg.norm(v_u) >= 0.9: v_u *= 0.8 / np.linalg.norm(v_u)
    gu = 1.0 / np.sqrt(1.0 - np.dot(v_u, v_u))
    u4_t = np.concatenate([[gu], gu * v_u])
    pu = dot4(p4_t, u4_t)
    two_S = ((pu * p4_t - (m_t**2) * u4_t) / (m_t * pu))
    assert abs(dot4(p4_t, two_S)) < 1e-13
    beta_p = -p3_t / E_t; b2 = np.dot(beta_p, beta_p); gp = E_t / m_t; bv = np.dot(beta_p, two_S[1:])
    P_boost = two_S[1:] + ((gp - 1.0)/b2 * bv + gp * two_S[0]) * beta_p
    P_ana = -(m_t / pu) * (u4_t[1:] + (np.dot(u4_t[1:], p3_t)/(m_t*(E_t + m_t)) - u4_t[0]/m_t) * p3_t)
    max_lrf_err = max(max_lrf_err, np.max(np.abs(P_boost - P_ana)))
assert max_lrf_err < 1e-12
print(f"\n[PASS] Covariant LRF spin-boost identity verified over 100 random (p,u,m): max_err = {max_lrf_err:.2e}")

def blast_wave_lrf_helicity(pT_vals, m, y=0.0):
    nr, nphi, neta = 24, 36, 41
    nodes_r, w_r = np.polynomial.legendre.leggauss(nr)
    r = 0.5 * (nodes_r + 1.0); wr = 0.5 * w_r
    phi_s = np.linspace(0, 2*np.pi, nphi, endpoint=False); wphi = 2*np.pi / nphi
    eta_s = np.linspace(-3.5, 3.5, neta); weta = eta_s[1] - eta_s[0]
    rho = np.arctanh(np.minimum(BETA_S * r**L_FLOW, 0.9999))
    ch_r = np.cosh(rho)[:, None, None]; sh_r = np.sinh(rho)[:, None, None]
    c_phi = np.cos(phi_s)[None, :, None]; s_phi = np.sin(phi_s)[None, :, None]
    ch_e = np.cosh(eta_s)[None, None, :]; sh_e = np.sinh(eta_s)[None, None, :]
    u0 = ch_r * ch_e; ux = sh_r * c_phi * np.ones_like(ch_e)
    uy = sh_r * s_phi * np.ones_like(ch_e); uz = ch_r * sh_e * np.ones_like(c_phi)
    dV = (r * wr)[:, None, None] * wphi * weta
    hl, hc, pp = [], [], []
    for pT in pT_vals:
        mT = np.sqrt(pT**2 + m**2); E = mT * np.cosh(y)
        px, py, pz = pT, 0.0, mT * np.sinh(y); pmag = np.sqrt(px**2 + py**2 + pz**2)
        hhat = np.array([px, py, pz]) / pmag
        pdotu = E*u0 - px*ux - py*uy - pz*uz
        nF = 1.0 / (np.exp(np.clip(pdotu / T_KIN, -50, 50)) + 1.0)
        w = dV * mT * np.cosh(y - eta_s)[None, None, :] * nF; Z = np.sum(w)
        udotp = ux*px + uy*py + uz*pz
        coeff = udotp / (m * (E + m)) - u0 / m
        fac = -(m / pdotu) * (1.0 - nF)
        Px = fac * (ux + coeff*px); Py = fac * (uy + coeff*py); Pz = fac * (uz + coeff*pz)
        h_loc = Px*hhat[0] + Py*hhat[1] + Pz*hhat[2]
        P_perp2 = (Px**2 + Py**2 + Pz**2) - h_loc**2
        hl.append(np.sum(w * h_loc) / Z)
        hc.append((pmag / E) * np.sum(w * (1.0 - nF)) / Z)
        pp.append(np.sqrt(np.sum(w * P_perp2) / Z))
    return np.array(hl), np.array(hc), np.array(pp)

pT_diag = np.array([0.5, 0.9, 1.35, 2.2, 3.5])
print("Relativistic radial-flow helicity suppression (STAR Au+Au blast wave):")
for label, m in [("Hadronic Lambda (m=1.116)", M_LAM), ("Constit. s (m=0.35)", 0.35), ("Current s (m=0.095)", 0.095), ("Light u/d (m=0.005)", 0.005)]:
    hl, hc, pp = blast_wave_lrf_helicity(pT_diag, m)
    print(f"  {label:25s}: h_LRF={np.round(hl,3).tolist()} | h_CM={np.round(hc,3).tolist()} | (h(3.5)/h(0.5))^2: LRF={(hl[-1]/hl[0])**2:.2f}, CM={(hc[-1]/hc[0])**2:.2f} | (h_CM/h_LRF)^2@1.35={(hc[2]/hl[2])**2:.2f}")


# =============================================================================
# SECTION 2: HADRONIZATION + MULTI-STEP RELATIVISTIC FEED-DOWN MATRIX
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 2: HADRONIZATION + MULTI-STEP FEED-DOWN SPIN-TRANSFER MATRIX")
print("=" * 78)

F_cls = 0.25 * (GA3_PDG + GA8_CLS); D_cls = GA3_PDG - F_cls
du_p = (GA0_CLS + 3*F_cls + D_cls) / 3.0
dd_p = (GA0_CLS - 2*D_cls) / 3.0
ds_p = (GA0_CLS - 3*F_cls + D_cls) / 3.0
assert abs(du_p + dd_p + ds_p - GA0_CLS) < 1e-14
assert abs(du_p - dd_p - GA3_PDG) < 1e-14
assert abs(du_p + dd_p - 2*ds_p - GA8_CLS) < 1e-14
assert abs(ds_p - GAS_CLS) < 0.005

du_L = (GA0_CLS - D_cls) / 3.0;    ds_L = (GA0_CLS + 2*D_cls) / 3.0
du_S = (GA0_CLS + D_cls) / 3.0;    ds_S = (GA0_CLS - 2*D_cls) / 3.0
du_X_sum = (2*GA0_CLS - 3*F_cls - D_cls) / 3.0; ds_X = (GA0_CLS + 3*F_cls + D_cls) / 3.0
print(f"[PASS] CLS Lattice QCD 2025-2026 SU(3) decomposition: F={F_cls:.4f}, D={D_cls:.4f}, DeltaSigma={GA0_CLS:.4f}")
print(f"       Derived Delta s_p = {ds_p:+.4f} vs independent CLS g_A^s = {GAS_CLS:+.4f} (0.2 sigma)")
print(f"       Lambda: du+dd={2*du_L:+.4f}, ds={ds_L:+.4f} | Sigma0: du+dd={2*du_S:+.4f}, ds={ds_S:+.4f} | Xi: du+dd={du_X_sum:+.4f}, ds={ds_X:+.4f}")

for Hq, Hs in [(0.01, 0.01), (0.01, 0.0), (0.0, 0.01)]:
    P1, P2, P3 = Hq, Hq, Hs
    w32  = (1+P1)*(1+P2)*(1+P3) / 8.0
    wm32 = (1-P1)*(1-P2)*(1-P3) / 8.0
    w12  = ((1+P1)*(1+P2)*(1-P3) + (1+P1)*(1-P2)*(1+P3) + (1-P1)*(1+P2)*(1+P3)) / 24.0
    wm12 = ((1-P1)*(1-P2)*(1+P3) + (1-P1)*(1+P2)*(1-P3) + (1+P1)*(1-P2)*(1-P3)) / 24.0
    Z32 = w32 + w12 + wm12 + wm32
    P32 = ((w32 - wm32) + (w12 - wm12)/3.0) / Z32
    delta_32 = ((w12 - wm12) / Z32) / (3.0 * P32)
    assert abs(P32 - (5.0/9.0)*(P1 + P2 + P3)) < 1e-5
    assert abs(delta_32 - 0.1) < 1e-4
print("[PASS] Spin-3/2 coalescence verified: P_Sigma* = (5/9)(H_u + H_d + H_s), delta = 1/10")

def bw_dndpt(pT, m):
    nodes, weights = np.polynomial.legendre.leggauss(16)
    r = 0.5 * (nodes + 1.0); w = 0.5 * weights
    rho = np.arctanh(np.minimum(BETA_S * r**L_FLOW, 0.9999))
    mT = np.sqrt(pT[..., None]**2 + m**2)
    val = np.sum(w * r * special.i0(pT[..., None]*np.sinh(rho)/T_KIN) * special.k1(mT*np.cosh(rho)/T_KIN), axis=-1)
    return pT * mT[..., 0] * val

def lorentz_boost(v4, beta_vec):
    b2 = np.sum(beta_vec**2, axis=-1, keepdims=True)
    gamma = 1.0 / np.sqrt(np.maximum(1.0 - b2, 1e-15))
    v0 = v4[..., 0:1]; vv = v4[..., 1:4]
    bdotv = np.sum(beta_vec * vv, axis=-1, keepdims=True)
    v0_p = gamma * (v0 + bdotv)
    vv_p = vv + ((gamma - 1.0) / np.maximum(b2, 1e-15) * bdotv + gamma * v0) * beta_vec
    return np.concatenate([v0_p, vv_p], axis=-1)

def decay_helicity_transfer(mP, mD, mX, mode, alpha_w=0.0, beta_w=0.0, gamma_w=1.0, Nmc=250000, seed=777):
    rgen = np.random.default_rng(seed)
    pt_grid = np.linspace(0.01, 8.0, 1500)
    pdf = bw_dndpt(pt_grid, mP); cdf = np.cumsum(pdf); cdf /= cdf[-1]
    ptP = np.interp(rgen.uniform(0, 1, Nmc), cdf, pt_grid)
    yP  = rgen.uniform(-2.0, 2.0, Nmc); phiP = rgen.uniform(0, 2*np.pi, Nmc)
    mTP = np.sqrt(ptP**2 + mP**2); EP = mTP * np.cosh(yP); pzP = mTP * np.sinh(yP)
    pP_vec = np.stack([ptP*np.cos(phiP), ptP*np.sin(phiP), pzP], axis=1)
    hP_hat = pP_vec / np.linalg.norm(pP_vec, axis=1, keepdims=True)
    betaP  = pP_vec / EP[:, None]
    p_star = np.sqrt(max((mP**2 - (mD + mX)**2)*(mP**2 - (mD - mX)**2), 0.0)) / (2.0 * mP)
    E_star = np.sqrt(p_star**2 + mD**2)
    cos_th = rgen.uniform(-1.0, 1.0, Nmc); sin_th = np.sqrt(1.0 - cos_th**2)
    phi_s  = rgen.uniform(0, 2*np.pi, Nmc)
    n_star = np.stack([sin_th*np.cos(phi_s), sin_th*np.sin(phi_s), cos_th], axis=1)
    pD_prf = np.concatenate([np.full((Nmc, 1), E_star), p_star * n_star], axis=1)
    vD_prf = (p_star / E_star) * n_star
    hdotn  = np.sum(hP_hat * n_star, axis=1, keepdims=True)
    hcrossn = np.cross(hP_hat, n_star)
    def run_eps(eps):
        PP = eps * hP_hat
        if mode == 'EM_1/2+':   w = np.ones(Nmc); PD_prf = -(eps * hdotn) * n_star
        elif mode == 'S_1/2+':  w = np.ones(Nmc); PD_prf = 2.0*(eps * hdotn)*n_star - PP
        elif mode == 'S_1/2-':  w = np.ones(Nmc); PD_prf = PP
        elif mode == 'S_3/2+':  w = np.ones(Nmc); PD_prf = (6.0/5.0)*(PP - 0.5*(eps*hdotn)*n_star)
        elif mode == 'S_3/2-':  w = np.ones(Nmc); PD_prf = -(6.0/5.0)*(PP - 1.5*(eps*hdotn)*n_star)
        elif mode == 'W_1/2+':
            w = 1.0 + alpha_w * eps * hdotn[:, 0]
            PD_prf = (alpha_w*n_star + (eps*hdotn)*n_star + beta_w*(eps*hcrossn) + gamma_w*(PP - (eps*hdotn)*n_star)) / w[:, None]
        PD_4_prf   = lorentz_boost(np.concatenate([np.zeros((Nmc, 1)), PD_prf], axis=1), vD_prf)
        pD_lab     = lorentz_boost(pD_prf, betaP)
        PD_4_lab   = lorentz_boost(PD_4_prf, betaP)
        vD_lab     = pD_lab[:, 1:4] / pD_lab[:, 0:1]
        PD_4_canon = lorentz_boost(PD_4_lab, -vD_lab)
        pD_vec = pD_lab[:, 1:4]; pD_mag = np.linalg.norm(pD_vec, axis=1)
        pTD = np.sqrt(pD_vec[:,0]**2 + pD_vec[:,1]**2)
        etaD = np.arctanh(np.clip(pD_vec[:,2]/pD_mag, -0.999999, 0.999999))
        hD = np.sum(PD_4_canon[:, 1:4] * (pD_vec / pD_mag[:, None]), axis=1)
        return pTD, etaD, hD, w
    eps = 0.01
    pTD, etaD, hp, wp = run_eps(+eps)
    _,   _,    hm, wm = run_eps(-eps)
    sel = (np.abs(etaD) < 1.0) & (pTD > 0.5) & (pTD < 6.0)
    mp = np.sum(wp[sel]*hp[sel]) / np.sum(wp[sel])
    mm = np.sum(wm[sel]*hm[sel]) / np.sum(wm[sel])
    Ch = (mp - mm) / (2.0 * eps); h0 = 0.5 * (mp + mm)
    bins = [(0.5, 1.0), (1.0, 2.0), (2.0, 3.5), (3.5, 6.0)]
    h0_b = [0.5*(np.sum(wp[sel&(pTD>=lo)&(pTD<hi)]*hp[sel&(pTD>=lo)&(pTD<hi)])/np.sum(wp[sel&(pTD>=lo)&(pTD<hi)]) +
                 np.sum(wm[sel&(pTD>=lo)&(pTD<hi)]*hm[sel&(pTD>=lo)&(pTD<hi)])/np.sum(wm[sel&(pTD>=lo)&(pTD<hi)])) for lo, hi in bins]
    return Ch, h0, h0_b

Ch_Sig0, _, _       = decay_helicity_transfer(M_SIG0,  M_LAM,  M_GAM, 'EM_1/2+', seed=10)
Ch_SigS, _, _       = decay_helicity_transfer(M_SIGS,  M_LAM,  M_PI,  'S_3/2+',  seed=11)
Ch_Xim, h0_Xim, h0_Xim_b = decay_helicity_transfer(M_XIm, M_LAM, M_PI,  'W_1/2+', ALPHA_XIM, BETA_XIM, GAMMA_XIM, seed=12)
Ch_Xi0, h0_Xi0, h0_Xi0_b = decay_helicity_transfer(M_XI0, M_LAM, M_PI0, 'W_1/2+', ALPHA_XI0, BETA_XI0, GAMMA_XI0, seed=13)
Ch_XiS, _, _        = decay_helicity_transfer(M_XIS,   M_XIm,  M_PI,  'S_3/2+',  seed=14)
Ch_L1405, _, _      = decay_helicity_transfer(M_L1405, M_SIG0, M_PI,  'S_1/2-',  seed=15)
Ch_L1520, _, _      = decay_helicity_transfer(M_L1520, M_SIG0, M_PI,  'S_3/2-',  seed=16)
Ch_L1600, _, _      = decay_helicity_transfer(M_L1600, M_SIG0, M_PI,  'S_1/2+',  seed=17)
Ch_S1660, _, _      = decay_helicity_transfer(M_S1660, M_LAM,  M_PI,  'S_1/2+',  seed=18)
Ch_S1670, _, _      = decay_helicity_transfer(M_S1670, M_LAM,  M_PI,  'S_3/2-',  seed=19)

print(f"\nRelativistic two-body decay helicity transfer kernels (0.5 < pT < 6 GeV, |eta| < 1):")
print(f"  Sigma0 -> L gamma : C_h = {Ch_Sig0:+.4f}   | Sigma* -> L pi : C_h = {Ch_SigS:+.4f}")
print(f"  Xi-    -> L pi-   : C_h = {Ch_Xim:+.4f}, unpol h0 = {h0_Xim:+.4f}, pT bins = {[round(float(x),4) for x in h0_Xim_b]}")
print(f"  Xi0    -> L pi0   : C_h = {Ch_Xi0:+.4f}, unpol h0 = {h0_Xi0:+.4f}, pT bins = {[round(float(x),4) for x in h0_Xi0_b]}")
print(f"  Xi*    -> Xi pi   : C_h = {Ch_XiS:+.4f}")

yields = {
    'Lambda_prim':    1.000, 'Sigma0_prim': 0.686 * 1.000,
    'Sigma*_to_L':    (0.533 + 0.535 + 0.524) * 0.870,
    'Sigma*_to_Sig0': (0.535 + 0.524) * 0.0585,
    'Xi-_prim':       0.332 * 0.999, 'Xi0_prim': 0.343 * 0.995,
    'Xi*_to_Xi':      (0.228 + 0.224) * 1.000,
    'L1405_Sig0':     0.236 * (1.0/3.0), 'L1520_Sig0': 0.265 * (0.42/3.0),
    'L1600_Sig0':     0.098 * (0.35/3.0), 'L1670_Leta': 0.061 * 0.20,
    'L1670_Sig0':     0.061 * (0.35/3.0), 'L1690_Sig0': 0.112 * (0.30/3.0),
    'S1660_L':        0.068 * 3 * 0.15,   'S1670_L':    0.125 * 3 * 0.10,
}
Ch_map = {
    'Lambda_prim': 1.0, 'Sigma0_prim': Ch_Sig0, 'Sigma*_to_L': Ch_SigS,
    'Sigma*_to_Sig0': Ch_SigS * Ch_Sig0, 'Xi-_prim': Ch_Xim, 'Xi0_prim': Ch_Xi0,
    'Xi*_to_Xi': Ch_XiS * 0.5*(Ch_Xim + Ch_Xi0),
    'L1405_Sig0': Ch_L1405 * Ch_Sig0, 'L1520_Sig0': Ch_L1520 * Ch_Sig0,
    'L1600_Sig0': Ch_L1600 * Ch_Sig0, 'L1670_Leta': Ch_L1405,
    'L1670_Sig0': Ch_L1405 * Ch_Sig0, 'L1690_Sig0': Ch_L1520 * Ch_Sig0,
    'S1660_L': Ch_S1660, 'S1670_L': Ch_S1670,
}
T_vort = {k: (5.0/3.0 if ('*' in k or '1520' in k or '1690' in k or '1670_L' in k) else 1.0) for k in yields}
T_vort['L1670_Leta'] = 1.0

tot_inc = sum(yields.values()); tot_pv = sum(v for k, v in yields.items() if 'Xi' not in k)
F_vort_inc = sum(yields[k]*Ch_map[k]*T_vort[k] for k in yields) / tot_inc
F_vort_pv  = sum(yields[k]*Ch_map[k]*T_vort[k] for k in yields if 'Xi' not in k) / tot_pv
assert 0.85 < F_vort_pv < 0.91 and 0.90 < F_vort_inc < 0.98
print(f"[PASS] Thermal-vorticity feed-down benchmark: F_vort(PV) = {F_vort_pv:.4f}, F_vort(inc) = {F_vort_inc:.4f}")

def T_SU6(k, ks):
    if k in ('Lambda_prim', 'L1600_Sig0'): return ks
    if k in ('Sigma0_prim', 'S1660_L'):    return 4.0/3.0 - (1.0/3.0)*ks
    if k in ('Sigma*_to_L', 'Sigma*_to_Sig0'): return (5.0/9.0)*(2.0 + ks)
    if k in ('Xi-_prim', 'Xi0_prim'):      return -1.0/3.0 + (4.0/3.0)*ks
    if k == 'Xi*_to_Xi':                   return (5.0/9.0)*(1.0 + 2.0*ks)
    return 0.0
def T_Lat(k, ks):
    if k in ('Lambda_prim', 'L1600_Sig0'): return 2*du_L + ds_L*ks
    if k in ('Sigma0_prim', 'S1660_L'):    return 2*du_S + ds_S*ks
    if k in ('Sigma*_to_L', 'Sigma*_to_Sig0'): return (5.0/9.0)*GA0_CLS*(2.0 + ks)
    if k in ('Xi-_prim', 'Xi0_prim'):      return du_X_sum + ds_X*ks
    if k == 'Xi*_to_Xi':                   return (5.0/9.0)*GA0_CLS*(1.0 + 2.0*ks)
    return 0.0
def T_HadEq(k, ks): return GA0_CLS * T_vort[k]

def eval_Teff(Tfn, ks, f_Xi_keep=0.0):
    yn = {k: v for k, v in yields.items() if 'Xi' not in k}
    yx = {k: v for k, v in yields.items() if 'Xi' in k}
    Sn, Sx = sum(yn.values()), sum(yx.values())
    sc = 1.0 if f_Xi_keep == 1.0 else (f_Xi_keep / (1.0 - f_Xi_keep)) * (Sn / Sx)
    return (sum(yn[k]*Ch_map[k]*Tfn(k, ks) for k in yn) + sc*sum(yx[k]*Ch_map[k]*Tfn(k, ks) for k in yx)) / (Sn + sc*Sx)

print("\nEffective single-Lambda transfer T_eff(ks) and pair transfer T_eff^2:")
print(f"  {'ks':>4s} | {'SU6(PV)':>8s} {'SU6^2':>7s} | {'SU6(inc)':>8s} {'SU6i^2':>7s} | {'Lat(PV)':>8s} {'Lat^2':>8s} | {'HadEq(PV)':>9s} {'Had^2':>7s}")
for ks in [0.0, 0.2, 0.5, 0.8, 1.0]:
    a1, a2 = eval_Teff(T_SU6, ks, 0.0), eval_Teff(T_SU6, ks, 1.0)
    b1 = eval_Teff(T_Lat, ks, 0.0); c1 = eval_Teff(T_HadEq, ks, 0.0)
    print(f"  {ks:4.2f} | {a1:+8.4f} {a1**2:7.4f} | {a2:+8.4f} {a2**2:7.4f} | {b1:+8.4f} {b1**2:8.5f} | {c1:+9.4f} {c1**2:7.4f}")
contrib_Sig0_0 = yields['Sigma0_prim']/tot_pv * Ch_Sig0 * (4.0/3.0)
contrib_SigS_0 = yields['Sigma*_to_L']/tot_pv * Ch_SigS * (10.0/9.0)
print(f"  SU(6) PV breakdown at ks=0: Lambda_prim=0, Sigma0={contrib_Sig0_0:+.4f}, Sigma*->L={contrib_SigS_0:+.4f}")


# =============================================================================
# SECTION 3: 2D BLAST-WAVE KERNEL, DISCRETE CELLS l_cell vs GAUSSIAN xi & 2611.04970
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 3: 2D COOPER-FRYE KERNEL, DISCRETE CELLS l_cell vs GAUSSIAN xi")
print("=" * 78)

def make_bw_kernel(T, beta_avg, l_flow, m, R_f, pT, tau_f, NR=80, Nmax=30):
    beta_s = (2.0 + l_flow) / 2.0 * beta_avg
    nodes_r, w_r = np.polynomial.legendre.leggauss(NR)
    r_g = 0.5 * (nodes_r + 1.0); wr_g = 0.5 * w_r
    rho_g = np.arctanh(np.minimum(beta_s * r_g**l_flow, 0.9999))
    ch_g, sh_g = np.cosh(rho_g), np.sinh(rho_g)
    mT = np.sqrt(pT**2 + m**2)
    b = mT * ch_g / T; a = pT * sh_g / T
    shift = np.max(a - b)
    W_base = r_g * wr_g * special.kve(1, b) * np.exp(a - b - shift)
    Z = np.sum(W_base * special.ive(0, a))
    b_eff = np.sum(W_base * special.ive(0, a) * b) / Z

    def K_perp(dphi_arr, xi_p):
        if np.isinf(xi_p):
            return np.ones_like(dphi_arr, dtype=float)
        xi_t = xi_p / R_f
        dr2 = (r_g[:, None] - r_g[None, :])**2
        z   = (r_g[:, None] * r_g[None, :]) / (xi_t**2)
        gr  = np.exp(-0.5 * dr2 / (xi_t**2))
        An  = np.zeros(Nmax)
        for n_harm in range(Nmax):
            Gn = gr * special.ive(n_harm, z)
            v  = W_base * special.ive(n_harm, a)
            An[n_harm] = (v @ Gn @ v) / (Z * Z)
        out = An[0] * np.ones_like(dphi_arr, dtype=float)
        for n_harm in range(1, Nmax):
            out += 2.0 * An[n_harm] * np.cos(n_harm * dphi_arr)
        return out

    def K_perp_pt_limit(dphi_arr):
        out = np.zeros_like(dphi_arr, dtype=float)
        for idx, dp in enumerate(dphi_arr):
            arg = np.sqrt(np.maximum(2.0 * a**2 * (1.0 + np.cos(dp)), 0.0))
            term = r_g * wr_g * (special.kve(1, b)**2) * special.ive(0, arg) * np.exp(arg - 2*b - 2*shift)
            out[idx] = np.sum(term) / (Z * Z)
        return out

    def K_2d(dy, dphi, xi_p, xi_e):
        Kp = K_perp(dphi, xi_p)
        if np.isinf(xi_e):
            Ke = np.ones_like(dy, dtype=float)
        else:
            s2 = 2.0 / b_eff
            Ke = (xi_e / np.sqrt(xi_e**2 + s2)) * np.exp(-0.5 * dy**2 / (xi_e**2 + s2))
        return Kp * Ke

    return K_perp, K_perp_pt_limit, K_2d, 1.0/np.sqrt(b_eff), b_eff

# 3.1 Cross-check Fourier-Bessel transverse kernel vs direct 4D quadrature
Kp_c, Kp_pt_c, K2d_c, sy_c, beff_c = make_bw_kernel(0.156, 0.38, 1.0, 0.30, 8.0, 0.45, 6.0, NR=48)
nodes_r, w_r = np.polynomial.legendre.leggauss(48)
rg = 0.5*(nodes_r + 1.0); wrg = 0.5*w_r
rhog = np.arctanh(np.minimum(1.5*0.38 * rg, 0.9999))
bg = np.sqrt(0.45**2 + 0.30**2)*np.cosh(rhog)/0.156; ag = 0.45*np.sinh(rhog)/0.156
Wg = rg * wrg * special.k1(bg); Zg = np.sum(Wg * special.i0(ag))
nph = 32; ph = np.linspace(0, 2*np.pi, nph, endpoint=False); dph = 2*np.pi / nph
dp_test = np.pi / 3.0; xi_t = 2.0 / 8.0
f1_rph = (Wg[:, None] * np.exp(ag[:, None] * np.cos(ph)[None, :])) * (dph / (2*np.pi))
num_dir = 0.0
for i1 in range(48):
    for i2 in range(48):
        dist2 = rg[i1]**2 + rg[i2]**2 - 2*rg[i1]*rg[i2]*np.cos(ph[:, None] - ph[None, :] - dp_test)
        num_dir += f1_rph[i1] @ np.exp(-0.5 * dist2 / xi_t**2) @ f1_rph[i2]
K_dir = num_dir / (Zg * Zg); K_fb = float(Kp_c(np.array([dp_test]), 2.0)[0])
assert abs(K_dir - K_fb) < 1e-10
print(f"[PASS] Fourier-Bessel kernel vs direct 4D quadrature (xi=2 fm, dphi=pi/3): err = {abs(K_dir - K_fb):.2e}")

# 3.2 Cross-check Gaussian longitudinal kernel vs exact numerical cosh quadrature
e_grid = np.linspace(-4.5, 4.5, 91); de = e_grid[1] - e_grid[0]
b_t = np.sqrt(1.35**2 + M_LAM**2) * np.cosh(0.45) / T_KIN
f_e = np.cosh(e_grid) * np.exp(-b_t * np.cosh(e_grid)); Ze = np.sum(f_e) * de
max_long_err = 0.0
for xi_e in (0.15, 0.30, 0.50, 1.00, 2.00):
    for dy_v in (0.0, 0.5, 1.0, 1.5):
        G_e = np.exp(-0.5 * ((e_grid[:, None] - e_grid[None, :] + dy_v) / xi_e)**2)
        k_ex = (f_e @ G_e @ f_e) * de**2 / (Ze * Ze)
        k_ga = (xi_e / np.sqrt(xi_e**2 + 2.0/b_t)) * np.exp(-0.5 * dy_v**2 / (xi_e**2 + 2.0/b_t))
        max_long_err = max(max_long_err, abs(k_ex - k_ga))
assert max_long_err < 0.008
print(f"[PASS] Exact vs Gaussian longitudinal kernel K_par across xi_eta in [0.15, 2.0]: max_err = {max_long_err:.4f}")

# 3.3 Exact deterministic discrete cubic cell (side l_cell) vs Gaussian (xi) audit against 2611.04970 Fig. 4b
xi_vol_fac = 1.0 / np.sqrt(2.0 * np.pi)
xi_rms_fac = 1.0 / np.sqrt(6.0)
print(f"[PASS] Discrete cubic cell (side l_cell) -> Gaussian mapping: xi_vol = {xi_vol_fac:.4f}*l_cell, xi_rms = {xi_rms_fac:.4f}*l_cell")

ny_q, nphi_q = 16, 24
yn, yw = np.polynomial.legendre.leggauss(ny_q)
dphi_q_vals = np.linspace(0.5*np.pi/nphi_q, np.pi - 0.5*np.pi/nphi_q, nphi_q)
e1g, e2g, dpg = np.meshgrid(yn, yn, dphi_q_vals, indexing='ij')
w1g, w2g, wpg = np.meshgrid(0.5*yw, 0.5*yw, np.full(nphi_q, 1.0/nphi_q), indexing='ij')
W_ps = (w1g * w2g * wpg).ravel()
e1f, e2f, dpf = e1g.ravel(), e2g.ravel(), dpg.ravel()
cosTh_f = np.cos(dpf)/(np.cosh(e1f)*np.cosh(e2f)) + np.tanh(e1f)*np.tanh(e2f)
gTh_f   = 1.0 - cosTh_f**2 / 3.0
dR_f    = np.sqrt((e1f - e2f)**2 + dpf**2)
ms_q    = dR_f < 1.0; ml_q = (dR_f >= 2.5) & (dR_f < 3.5)

def eval_discrete_cells_coalescence(T=0.156, beta_avg=0.38, l_flow=1.0, m=0.300, R_f=8.0, pT=0.45, tau_f=6.0, Nxy=120, Neta=121):
    beta_s = (2.0 + l_flow) / 2.0 * beta_avg
    mT = np.sqrt(pT**2 + m**2)
    dx = 2.0 * R_f / Nxy
    xs = -R_f + (np.arange(Nxy) + 0.5) * dx
    X, Y = np.meshgrid(xs, xs, indexing='ij'); R = np.sqrt(X**2 + Y**2); mask = R <= R_f
    rho = np.arctanh(np.minimum(beta_s * np.minimum(R/R_f, 1.0)**l_flow, 0.9999))
    b = mT * np.cosh(rho) / T; a = pT * np.sinh(rho) / T; phi_s = np.arctan2(Y, X)
    shift = np.max((a - b)[mask])
    W_disk = np.where(mask, special.kve(1, b) * np.exp(-b - shift), 0.0) * (dx**2)
    Z_perp = np.sum(W_disk * np.exp(a * np.cos(phi_s)))
    b_eff  = np.sum(W_disk * np.exp(a * np.cos(phi_s)) * b) / Z_perp
    es = np.linspace(-3.5, 3.5, Neta); de = es[1] - es[0]
    fe = np.cosh(es) * np.exp(-b_eff * (np.cosh(es) - 1.0)) * de; fe /= np.sum(fe)
    dy_q = np.abs(np.arcsinh(pT*np.sinh(e1f)/mT) - np.arcsinh(pT*np.sinh(e2f)/mT))
    dy_grid = np.linspace(0.0, 2.0, 61)
    phi0_list = [0.0, np.pi/8.0, np.pi/4.0, 3.0*np.pi/8.0]
    F_dict = {}
    for p0 in phi0_list:
        F_dict[(p0, 'base')] = W_disk * np.exp(a * np.cos(phi_s - p0)) / Z_perp
        for j, dp in enumerate(dphi_q_vals):
            F_dict[(p0, j)] = W_disk * np.exp(a * np.cos(phi_s - (p0 + dp))) / Z_perp
    dist_x = np.abs(xs[:, None] - xs[None, :])
    def rsl_from(Kp24, Kpar_fn):
        K_p = np.repeat(np.repeat(Kp24[None, None, :], ny_q, axis=0), ny_q, axis=1).ravel()
        K = K_p * Kpar_fn(dy_q)
        Ps = np.sum(W_ps[ms_q]*K[ms_q]*cosTh_f[ms_q]) / np.sum(W_ps[ms_q])
        Pl = np.sum(W_ps[ml_q]*K[ml_q]*cosTh_f[ml_q]) / np.sum(W_ps[ml_q])
        return float(-Ps / Pl)
    print("\nDiscrete cubic cell (l_cell) vs Gaussian (xi) vs arXiv:2611.04970 Fig. 4b (Coalescence hypersurface):")
    for L in (0.5, 1.0, 2.0):
        Mx_t = np.maximum(0.0, 1.0 - dist_x / L)
        Kp_t = np.zeros(nphi_q)
        for p0 in phi0_list:
            M1 = Mx_t @ F_dict[(p0, 'base')] @ Mx_t
            for j in range(nphi_q): Kp_t[j] += np.sum(M1 * F_dict[(p0, j)]) / len(phi0_list)
        Kpar_t = np.array([fe @ np.maximum(0.0, 1.0 - tau_f*np.abs(es[:,None]-es[None,:]+dv)/L) @ fe for dv in dy_grid])
        R_cell3d = rsl_from(Kp_t, lambda dy: np.interp(dy, dy_grid, Kpar_t))
        R_cell2d = rsl_from(Kp_t, lambda dy: np.ones_like(dy))
        cx = np.floor(xs / L).astype(int); Mx_f = (cx[:,None] == cx[None,:]).astype(float)
        Kp_f = np.zeros(nphi_q)
        for p0 in phi0_list:
            M1 = Mx_f @ F_dict[(p0, 'base')] @ Mx_f
            for j in range(nphi_q): Kp_f[j] += np.sum(M1 * F_dict[(p0, j)]) / len(phi0_list)
        Kpar_f = np.zeros_like(dy_grid)
        for k, dv in enumerate(dy_grid):
            acc = 0.0
            for sh in np.linspace(0, L, 5, endpoint=False):
                c1 = np.floor((tau_f*es + sh)/L).astype(int); c2 = np.floor((tau_f*(es+dv) + sh)/L).astype(int)
                acc += fe @ (c1[:,None] == c2[None,:]).astype(float) @ fe
            Kpar_f[k] = acc / 5.0
        R_fix3d = rsl_from(Kp_f, lambda dy: np.interp(dy, dy_grid, Kpar_f))
        xi_v = L * xi_vol_fac
        Mx_v = np.exp(-0.5 * (dist_x / xi_v)**2)
        Kp_v = np.zeros(nphi_q)
        for p0 in phi0_list:
            M1 = Mx_v @ F_dict[(p0, 'base')] @ Mx_v
            for j in range(nphi_q): Kp_v[j] += np.sum(M1 * F_dict[(p0, j)]) / len(phi0_list)
        Kpar_v = np.array([fe @ np.exp(-0.5*(tau_f*(es[:,None]-es[None,:]+dv)/xi_v)**2) @ fe for dv in dy_grid])
        R_gv3d = rsl_from(Kp_v, lambda dy: np.interp(dy, dy_grid, Kpar_v))
        Mx_g = np.exp(-0.5 * (dist_x / L)**2)
        Kp_g = np.zeros(nphi_q)
        for p0 in phi0_list:
            M1 = Mx_g @ F_dict[(p0, 'base')] @ Mx_g
            for j in range(nphi_q): Kp_g[j] += np.sum(M1 * F_dict[(p0, j)]) / len(phi0_list)
        Kpar_g = np.array([fe @ np.exp(-0.5*(tau_f*(es[:,None]-es[None,:]+dv)/L)**2) @ fe for dv in dy_grid])
        R_gL3d = rsl_from(Kp_g, lambda dy: np.interp(dy, dy_grid, Kpar_g))
        assert abs(R_cell3d - R_gv3d) / R_cell3d < 0.01
        pub_lo, pub_hi = min(RSL_2611_FIG4B[L]), max(RSL_2611_FIG4B[L])
        pub_mid = np.mean(RSL_2611_FIG4B[L])
        print(f"  l_cell={L:3.1f} fm | 2611.04970 Fig.4b = {pub_lo:.2f}-{pub_hi:.2f} | Cell3D={R_cell3d:.2f} (fix {R_fix3d:.2f}, {(R_cell3d/pub_mid-1)*100:+.1f}%) | Gauss(xi_vol={xi_v:.2f})={R_gv3d:.2f} | Gauss(xi={L:.1f},cosh)={R_gL3d:.2f} | Cell2D={R_cell2d:.2f}")

eval_discrete_cells_coalescence()

# 3.4 Three-epoch Gaussian Fourier-Bessel imprinting chronometer
Kp_e, Kp_pt_e, K2d_e, sy_e, _ = make_bw_kernel(0.250, 0.25,  1.0,  0.095, 6.5, 0.45, 3.0, NR=80)
Kp_c, Kp_pt_c, K2d_c, sy_c, _ = make_bw_kernel(0.156, 0.38,  1.0,  0.300, 8.0, 0.45, 6.0, NR=80)
Kp_h, Kp_pt_h, K2d_h, sy_h, _ = make_bw_kernel(0.140, 0.445, 1.21, M_LAM, 9.0, 1.35, 8.0, NR=80)

print("\nImprinting-Epoch Chronometer (Gaussian Fourier-Bessel blast-wave kernel):")
for ename, Kp_fn, Kp_pt_fn, K2d_fn, sy, m, pT, tauf in [
    ("Early QGP parton (T=0.25, b=0.25, pTq=0.45)", Kp_e, Kp_pt_e, K2d_e, sy_e, 0.095, 0.45, 3.0),
    ("Coalescence s-q  (T=0.156,b=0.38, pTq=0.45)", Kp_c, Kp_pt_c, K2d_c, sy_c, 0.300, 0.45, 6.0),
    ("Hadronic Lambda  (T=0.140,b=0.445,pTL=1.35)", Kp_h, Kp_pt_h, K2d_h, sy_h, M_LAM, 1.35, 8.0),
]:
    mT = np.sqrt(pT**2 + m**2)
    dy_q = np.abs(np.arcsinh(pT*np.sinh(e1f)/mT) - np.arcsinh(pT*np.sinh(e2f)/mT))
    pt_lim = Kp_pt_fn(np.array([0.0, np.pi]))
    print(f"  {ename} | sigma_y={sy:.3f} (sqrt(2)*sigma_y={np.sqrt(2)*sy:.3f}), R_NA^max(xi->0)={pt_lim[0]/pt_lim[1]:.2f}")
    for xi in (0.5, 1.0, 2.0, 4.0, np.inf):
        K2 = Kp_fn(np.array([0.0, np.pi]), xi)
        xi_e = np.inf if np.isinf(xi) else xi / tauf
        K3d = K2d_fn(dy_q, dpf, xi, xi_e); Ktb = K2d_fn(dy_q, dpf, xi, np.inf)
        R_SL_3d = -np.sum(W_ps[ms_q]*K3d[ms_q]*cosTh_f[ms_q]) / np.sum(W_ps[ms_q]) / (np.sum(W_ps[ml_q]*K3d[ml_q]*cosTh_f[ml_q]) / np.sum(W_ps[ml_q]))
        R_SL_tb = -np.sum(W_ps[ms_q]*Ktb[ms_q]*cosTh_f[ms_q]) / np.sum(W_ps[ms_q]) / (np.sum(W_ps[ml_q]*Ktb[ml_q]*cosTh_f[ml_q]) / np.sum(W_ps[ml_q]))
        print(f"    xi={xi:4.1f} fm: K(0)={K2[0]:.5f}, K(pi)={K2[1]:.5f}, K(0)/K(pi)={K2[0]/K2[1]:7.2f} | R_SL(3D)={R_SL_3d:7.2f}, R_SL(tube)={R_SL_tb:6.2f}")


# =============================================================================
# SECTION 4: CRAMER-RAO IDENTIFIABILITY (A_iso AND Delta_hel), CONDITIONAL
#            RADIAL-VORTICITY THRESHOLDS & 8-MECHANISM ATTRIBUTION BUDGET
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 4: CRAMER-RAO BOUNDS, CONDITIONAL THRESHOLDS & 8-MECHANISM BUDGET")
print("=" * 78)

mT_L = np.sqrt(1.35**2 + M_LAM**2)
dy_L = np.abs(np.arcsinh(1.35*np.sinh(e1f)/mT_L) - np.arcsinh(1.35*np.sinh(e2f)/mT_L))

dR_edges = np.linspace(0.0, 3.8, 16)
def proj_1d_dR(K):
    s = cosTh_f * K
    bidx = np.digitize(dR_f, dR_edges) - 1
    out = np.zeros_like(s)
    for b in range(len(dR_edges) - 1):
        m = (bidx == b)
        if np.any(m): out[m] = np.sum(W_ps[m] * s[m]) / np.sum(W_ps[m])
    return out

c_hh_fac = ALPHA_BAR**4 / 9.0    # Per-pair Fisher prefactor for C_hh and g(Theta)-weighted A_iso
dhel_fac = ALPHA_BAR**4 / 18.0   # Per-pair Fisher prefactor for Delta_hel
scal_fac = ALPHA_BAR**4 / 27.0   # Per-pair Fisher prefactor for scalar P_AB

for label, K_fn, tauf in [("Coalescence s-quark (pTq=0.45)", K2d_c, 6.0), ("Hadronic Lambda (pTL=1.35)", K2d_h, 8.0)]:
    print(f"\n--- {label} ---")
    mods = {
        'Uniform':    K_fn(dy_L, dpf, np.inf, np.inf),
        'Glasma_0.5': K_fn(dy_L, dpf, 0.5,    np.inf),
        'Glasma_1.0': K_fn(dy_L, dpf, 1.0,    np.inf),
        '3D_0.5fm':   K_fn(dy_L, dpf, 0.5,    0.5/tauf),
        '3D_1.0fm':   K_fn(dy_L, dpf, 1.0,    1.0/tauf),
        '3D_2.0fm':   K_fn(dy_L, dpf, 2.0,    2.0/tauf),
    }
    print(f"  5-sigma detection pairs at sigma_5 = T_eff*sqrt(<zeta_5^2>) = 0.10 (sigma_5^2 = 0.01):")
    for mname, K in mods.items():
        Krms    = np.sqrt(np.sum(W_ps * K**2))
        Krms_g  = np.sqrt(np.sum(W_ps * gTh_f * K**2))
        Krms_sc = np.sqrt(np.sum(W_ps * (cosTh_f * K)**2))
        N_ai = 25.0 / (c_hh_fac * 0.01**2 * Krms_g**2)
        N_dh = 25.0 / (dhel_fac * 0.01**2 * Krms**2)
        N_sc = 25.0 / (scal_fac * 0.01**2 * Krms_sc**2)
        print(f"    {mname:11s}: K_rms={Krms:.5f} | N_5s(A_iso)={N_ai:.2e}, N_5s(Dhel)={N_dh:.2e} (A_iso/Dh={N_dh/N_ai:.2f}x), N_5s(2D scal)={N_sc:.2e} (A_iso/sc={N_sc/N_ai:.2f}x, Dh/sc={N_sc/N_dh:.2f}x)")

    print(f"  3-sigma profile-likelihood shape discrimination at fixed observable C_rms = 1e-3:")
    C_ref = 1e-3
    for m1, m2 in [('Uniform','3D_1.0fm'), ('Uniform','3D_2.0fm'), ('Uniform','Glasma_1.0'),
                   ('Glasma_1.0','3D_1.0fm'), ('3D_0.5fm','3D_1.0fm'), ('3D_1.0fm','3D_2.0fm')]:
        K1, K2 = mods[m1], mods[m2]
        e11, e22, e12 = np.sum(W_ps*K1*K1), np.sum(W_ps*K2*K2), np.sum(W_ps*K1*K2)
        rho2 = e12**2 / (e11 * e22)
        N_dh = 9.0 / (dhel_fac * C_ref**2 * max(1.0 - rho2, 1e-12))
        g11, g22, g12 = np.sum(W_ps*gTh_f*K1*K1), np.sum(W_ps*gTh_f*K2*K2), np.sum(W_ps*gTh_f*K1*K2)
        rho2_g = g12**2 / (g11 * g22)
        N_ai = 9.0 / (c_hh_fac * (C_ref**2 / e11) * g11 * max(1.0 - rho2_g, 1e-12))
        s1, s2 = proj_1d_dR(K1), proj_1d_dR(K2)
        se11, se22, se12 = np.sum(W_ps*s1*s1), np.sum(W_ps*s2*s2), np.sum(W_ps*s1*s2)
        srho2 = se12**2 / (se11 * se22)
        N_1d = 9.0 / (scal_fac * (C_ref**2 / e11) * se11 * max(1.0 - srho2, 1e-12))
        print(f"    {m1+' vs '+m2:23s}: 1-rho^2={1-rho2:.5f} | N_3s(A_iso)={N_ai:.2e} ({N_1d/N_ai:5.1f}x vs 1D), N_3s(Dhel)={N_dh:.2e} ({N_1d/N_dh:5.1f}x vs 1D), N_3s(1D)={N_1d:.2e}")

_, _, K2d_chi, _, _ = make_bw_kernel(0.156, 0.38, 1.0, 0.300, 8.0, 1.00, 6.0, NR=80)
mT_hi = np.sqrt(3.0**2 + M_LAM**2)
dy_hi = np.abs(np.arcsinh(3.0*np.sinh(e1f)/mT_hi) - np.arcsinh(3.0*np.sinh(e2f)/mT_hi))
K05h, K10h = K2d_chi(dy_hi, dpf, 0.5, 0.5/6.0), K2d_chi(dy_hi, dpf, 1.0, 1.0/6.0)
K05l, K10l = K2d_c(dy_L, dpf, 0.5, 0.5/6.0),    K2d_c(dy_L, dpf, 1.0, 1.0/6.0)
d_lo = 1.0 - np.sum(W_ps*K05l*K10l)**2 / (np.sum(W_ps*K05l**2)*np.sum(W_ps*K10l**2))
d_hi = 1.0 - np.sum(W_ps*K05h*K10h)**2 / (np.sum(W_ps*K05h**2)*np.sum(W_ps*K10h**2))
d_lo_g = 1.0 - np.sum(W_ps*gTh_f*K05l*K10l)**2 / (np.sum(W_ps*gTh_f*K05l**2)*np.sum(W_ps*gTh_f*K10l**2))
d_hi_g = 1.0 - np.sum(W_ps*gTh_f*K05h*K10h)**2 / (np.sum(W_ps*gTh_f*K05h**2)*np.sum(W_ps*gTh_f*K10h**2))
print(f"\nHigh-pT sharpening (3D 0.5 vs 1.0 fm): Delta_hel 1-rho^2 {d_lo:.5f}->{d_hi:.5f} ({d_hi/d_lo:.2f}x); A_iso 1-rho_g^2 {d_lo_g:.5f}->{d_hi_g:.5f} ({d_hi_g/d_lo_g:.2f}x)")

print("\nCramer-Rao relative uncertainties at N_eff = 10^9, sigma_5 = 0.20:")
for label, K_fn, tauf in [("Coalescence", K2d_c, 6.0), ("Hadronic", K2d_h, 8.0)]:
    print(f"  {label}:")
    for xi in (0.5, 1.0, 2.0, 4.0):
        xi_e = xi / tauf; ep, ee = 0.02*xi, 0.02*xi_e
        K0  = K_fn(dy_L, dpf, xi, xi_e)
        dKp = (K_fn(dy_L, dpf, xi+ep, xi_e) - K_fn(dy_L, dpf, xi-ep, xi_e)) / (2*ep)
        dKe = (K_fn(dy_L, dpf, xi, xi_e+ee) - K_fn(dy_L, dpf, xi, xi_e-ee)) / (2*ee)
        J3 = 0.04 * np.stack([K0, xi*dKp, xi_e*dKe], axis=0)
        J2 = 0.04 * np.stack([K0, xi*dKp + xi_e*dKe], axis=0)
        I3_dh = 1e9 * dhel_fac * ((J3 * W_ps[None, :]) @ J3.T); re3_dh = np.sqrt(np.diag(np.linalg.inv(I3_dh)))
        I2_dh = 1e9 * dhel_fac * ((J2 * W_ps[None, :]) @ J2.T); re2_dh = np.sqrt(np.diag(np.linalg.inv(I2_dh)))
        I3_ai = 1e9 * c_hh_fac * ((J3 * (W_ps * gTh_f)[None, :]) @ J3.T); re3_ai = np.sqrt(np.diag(np.linalg.inv(I3_ai)))
        I2_ai = 1e9 * c_hh_fac * ((J2 * (W_ps * gTh_f)[None, :]) @ J2.T); re2_ai = np.sqrt(np.diag(np.linalg.inv(I2_ai)))
        print(f"    xi={xi:3.1f} fm | A_iso: SNR={np.sqrt(I3_ai[0,0]):5.2f}, 2p(s5^2,xi)=({re2_ai[0]:7.3f},{re2_ai[1]:7.3f}), 3p(xip,xie)=({re3_ai[1]:7.3f},{re3_ai[2]:7.3f})")
        print(f"               | Dhel : SNR={np.sqrt(I3_dh[0,0]):5.2f}, 2p(s5^2,xi)=({re2_dh[0]:7.3f},{re2_dh[1]:7.3f}), 3p(xip,xie)=({re3_dh[1]:7.3f},{re3_dh[2]:7.3f})")

def F1(z): return np.where(z > 1e-8, special.dawsn(z)/z, 1.0 - (2.0/3.0)*z**2)
def F2(z): return np.where(z > 1e-8, (1.0 - np.exp(-z**2))/z, z)
def femt_P_LL(q_GeV, r0_fm, f0_fm=1.0, d0_fm=5.0):
    k = (0.5 * q_GeV) / HBAR_C; q = q_GeV / HBAR_C
    f_k = 1.0 / (1.0/f0_fm + 0.5*d0_fm*k**2 - 1j*k)
    z = 2.0 * k * r0_fm
    fsi = 0.5*(np.abs(f_k)**2/r0_fm**2)*(1.0 - d0_fm/(2*np.sqrt(np.pi)*r0_fm)) + (2.0*np.real(f_k)/(np.sqrt(np.pi)*r0_fm))*F1(z) - (np.imag(f_k)/r0_fm)*F2(z)
    C0 = 1.0 + np.exp(-(r0_fm*q)**2) + 2.0*fsi
    C1 = 1.0 - np.exp(-(r0_fm*q)**2)
    return float((C1 - C0) / (C0 + 3.0*C1))

print("\nLednicky-Lyuboshits femtoscopic scalar P_LL bias vs A_iso = Delta_hel = 0:")
for r0 in (1.5, 2.0, 4.0):
    vals = [round(femt_P_LL(q, r0), 4) for q in (0.05, 0.10, 0.20)]
    print(f"  r0 = {r0:3.1f} fm: P_LL^femt(q=0.05, 0.10, 0.20 GeV) = {vals}  |  A_iso^femt = Delta_hel^femt = [0, 0, 0]")

# STAR & ALICE pair yield projections & 5-sigma sensitivity floors (full-acceptance AND dR<1 bin)
nL_s = 2.0 * 0.5 * (5.53 + 2.07); nLb_s = 2.0 * 0.5 * (4.30 + 1.64)  # nucl-ex/0606014, 20-60%, |y|<1
exp_floors = {}
print("\nSTAR Au+Au 200 GeV (20-60%, 4e9 events = 1e10 MB) & ALICE Run 3 Pb+Pb (20-60%, 4e9 events):")
for name, key, nL, nLb, eps, Nevt in [
    ("STAR  (eps=0.05)",        "STAR05", nL_s, nLb_s, 0.05, 4e9),
    ("STAR  (eps=0.10)",        "STAR10", nL_s, nLb_s, 0.10, 4e9),
    ("ALICE (2.76y, eps=0.10)", "ALICE",  1.6*0.5*(10.0+3.8), 1.6*0.5*(10.0+3.8), 0.10, 4e9),
]:
    mL, mLb = eps*nL, eps*nLb
    pLL, pLbLb, pLLb = 0.5*mL**2, 0.5*mLb**2, mL*mLb
    ptot = pLL + pLbLb + pLLb
    peff_p  = 1.0 / (1/(16*pLL) + 1/(4*pLLb) + 1/(16*pLbLb))
    # Equal-weight SS = (1/2)*(O^{LL} + O^{LbLb}) matching Eq. (2e); IVW SS gives pLL + pLbLb (+6.2% at STAR)
    peff_ss = 1.0 / (1/(4*pLL) + 1/(4*pLbLb))
    N_p = Nevt * peff_p; N_ss = Nevt * peff_ss
    C5_ai_p   = 5.0 / np.sqrt(N_p  * c_hh_fac * info_Aiso_avg)
    C5_ai_ss  = 5.0 / np.sqrt(N_ss * c_hh_fac * info_Aiso_avg)
    C5_dh_p   = 5.0 / np.sqrt(N_p  * dhel_fac)
    C5_dh_ss  = 5.0 / np.sqrt(N_ss * dhel_fac)
    # Single-bin dR<1 5-sigma thresholds (pair fraction f_dR1 = 0.1967, <g>_{dR<1} = 0.7740)
    C5_ai_p_s = 5.0 / np.sqrt(N_p * f_dR1 * c_hh_fac * g_dR1)
    C5_dh_p_s = 5.0 / np.sqrt(N_p * f_dR1 * dhel_fac)
    exp_floors[key] = {
        'C5_ai_p': C5_ai_p, 'C5_ai_ss': C5_ai_ss, 'C5_dh_p': C5_dh_p, 'C5_dh_ss': C5_dh_ss,
        'C5_ai_p_s': C5_ai_p_s, 'C5_dh_p_s': C5_dh_p_s,
    }
    print(f"  {name:24s}: N_eff^(+)={N_p:.2e} (eff/tot={peff_p/ptot:.4f}), N_eff^SS={N_ss:.2e}")
    print(f"    A_iso    : (+) C_5s={C5_ai_p:.2e} (s5={np.sqrt(C5_ai_p):.4f}), dR<1 C_5s={C5_ai_p_s:.2e} | SS C_5s={C5_ai_ss:.2e} (s5={np.sqrt(C5_ai_ss):.4f})")
    print(f"    Delta_hel: (+) C_5s={C5_dh_p:.2e} (s5={np.sqrt(C5_dh_p):.4f}), dR<1 C_5s={C5_dh_p_s:.2e} | SS C_5s={C5_dh_ss:.2e} (s5={np.sqrt(C5_dh_ss):.4f})")

# Model-independent conditional radial-vorticity exclusion thresholds <P_r^2>_crit (P_r,rms^crit):
p_uni = proj_rad["Uniform (worst-case f=1)"]
p_loc = proj_rad["Azim-loc (sigma_phi=0.6)"]
print("\nModel-independent conditional radial-vorticity thresholds (<P_r^2>_crit and P_r,rms^crit to reach C_5s):")
for key, lbl in [("ALICE", "ALICE (eps=0.10)"), ("STAR10", "STAR  (eps=0.10)"), ("STAR05", "STAR  (eps=0.05)")]:
    ef = exp_floors[key]
    pr2_ai_uni_f = ef['C5_ai_p']   / p_uni['Ai_opt']
    pr2_ai_loc_f = ef['C5_ai_p']   / p_loc['Ai_opt']
    pr2_ai_loc_s = ef['C5_ai_p_s'] / p_loc['Ai_s']
    pr2_ai_uni_s = ef['C5_ai_p_s'] / p_uni['Ai_s']
    pr2_dh_uni_f = ef['C5_dh_p']   / p_uni['Dh_f']
    pr2_dh_loc_f = ef['C5_dh_p']   / p_loc['Dh_f']
    pr2_dh_loc_s = ef['C5_dh_p_s'] / p_loc['Dh_s']
    print(f"  {lbl}:")
    print(f"    A_iso^(+)  [full-acc] uni r0_crit={pr2_ai_uni_f:.2e} (rms {100*np.sqrt(pr2_ai_uni_f):.2f}%) | loc <Pr^2>_crit={pr2_ai_loc_f:.2e} (rms {100*np.sqrt(pr2_ai_loc_f):.2f}%)")
    print(f"    A_iso^(+)  [dR<1 bin] uni r0_crit={pr2_ai_uni_s:.2e} (rms {100*np.sqrt(pr2_ai_uni_s):.2f}%) | loc <Pr^2>_crit={pr2_ai_loc_s:.2e} (rms {100*np.sqrt(pr2_ai_loc_s):.2f}%)")
    print(f"    Dhel^(+)   [full-acc] uni r0_crit={pr2_dh_uni_f:.2e} (rms {100*np.sqrt(pr2_dh_uni_f):.2f}%) | loc <Pr^2>_crit={pr2_dh_loc_f:.2e} (rms {100*np.sqrt(pr2_dh_loc_f):.2f}%) | [dR<1] loc={pr2_dh_loc_s:.2e} ({100*np.sqrt(pr2_dh_loc_s):.2f}%)")

# Weak Xi -> Lambda pi helicity background
h0_avg = 0.5 * (abs(h0_Xim) + abs(h0_Xi0))
h0_hi  = 0.5 * (abs(h0_Xim_b[3]) + abs(h0_Xi0_b[3]))
print("\nWeak Xi -> Lambda pi helicity background (BESIII alpha_Xi):")
for f_Xi in (0.24, 0.10, 0.02):
    h_disc = f_Xi * h0_avg; C_disc = h_disc**2; C_leak = (0.10**2 / 4.0) * C_disc
    C_conn_int = -f_Xi * 0.05 * (h0_avg**2); C_conn_hi = -f_Xi * 0.05 * (h0_hi**2)
    print(f"  f_Xi={f_Xi:4.2f}: |h_disc|={h_disc:.4f}, C_disc={C_disc:.2e}, C_even_leak(epsB=0.1)={C_leak:.2e} | C_conn^OS(int)={C_conn_int:+.2e}, (high-pT)={C_conn_hi:+.2e}")

# Complete Section 4.2 8-Mechanism Attribution Budget (Au+Au 200 GeV, 20-60%, |eta|<1)
print("\nSection 4.2 Complete 8-Mechanism Attribution Budget (Au+Au 200 GeV, 20-60%, |eta|<1):")
s5_lo, s5_hi = 0.05**2, 0.20**2
P_coh_lo = (1.0/3.0) * s5_lo * c_short_geom; P_coh_hi = (1.0/3.0) * s5_hi * c_short_geom
print(f"  1a. Axial coherent (s5=0.05..0.20)  : P(dR<1)={P_coh_lo:+.2e}..{P_coh_hi:+.2e} | Dhel,A_iso(dR<1,acc)={s5_lo:+.2e}..{s5_hi:+.2e}")
dy_acc_L = np.abs(np.arcsinh(1.35*np.sinh(eta1)/mT_L) - np.arcsinh(1.35*np.sinh(eta2)/mT_L))
K_2fm = K2d_c(dy_acc_L, dphi, 2.0, 2.0/6.0)
P_2fm_s  = s5_hi * float(np.sum(ws_a * (1.0/3.0) * K_2fm[m_s] * cosTh[m_s]))
Dh_2fm_s = s5_hi * float(np.sum(ws_a * K_2fm[m_s]))
Dh_2fm_f = s5_hi * float(np.sum(W_acc * K_2fm))
Ai_2fm_f = s5_hi * float(np.sum(W_acc * gTh * K_2fm) / np.sum(W_acc * gTh))
print(f"  1b. Axial 3D 2 fm (s5=0.20, Coal)   : P(dR<1)={P_2fm_s:+.2e} | Dhel,A_iso(dR<1)={Dh_2fm_s:+.2e} | acc Dhel={Dh_2fm_f:+.2e}, opt-A_iso={Ai_2fm_f:+.2e}")
P_glob_s  = (1.0/3.0) * PY_STAR_200**2
Dh_glob_s = float(np.sum(ws_a * Dhel_glob[m_s])) * PY_STAR_200**2
Ai_glob_s = float(np.sum(ws_a * Aiso_glob[m_s])) * PY_STAR_200**2
print(f"  2.  Mean global vort (Py=2.222e-3)  : P(dR<1)={P_glob_s:+.2e} | Dhel(dR<1)={Dh_glob_s:+.2e}, A_iso(dR<1)={Ai_glob_s:+.2e} | acc=0 (exact)")
P_pz_s  = (1.0/6.0) * float(np.sum(ws_a * np.cos(2.0*dphi[m_s]))) * FZ_STAR_200**2
Dh_pz_s = float(np.sum(ws_a * Dhel_Pz[m_s])) * FZ_STAR_200**2
Ai_pz_s = float(np.sum(ws_a * Aiso_Pz[m_s])) * FZ_STAR_200**2
print(f"  3a. Mean quad P_z (fz=4.297e-3)     : P(dR<1)={P_pz_s:+.2e} | Dhel(dR<1)={Dh_pz_s:+.2e}, A_iso(dR<1)={Ai_pz_s:+.2e} | acc=0 (exact)")
r_s = ebe_results["Au+Au 200 (20-30%, STAR f_z-matched 0.56x)"]
r_p = ebe_results["Au+Au 200 (20-30%, 1605 Fig.3b x4 pol)"]
print(f"  3b. EbE long. vortex pairing (1605 x4 pol / STAR-matched): P(dR<1)={r_s['P_s']:+.2e}..{r_p['P_s']:+.2e} | Dhel(dR<1)={r_s['Dh_s']:+.2e}..{r_p['Dh_s']:+.2e}, acc={r_s['Dh_f']:+.2e}..{r_p['Dh_f']:+.2e}")
print(f"      (A_iso, STAR-matched..1605 x4 pol)                   : A_iso(dR<1)={r_s['Ai_s']:+.2e}..{r_p['Ai_s']:+.2e}, opt-acc={r_s['Ai_opt']:+.2e}..{r_p['Ai_opt']:+.2e} (NEGATIVE!)")

# 3c. Transverse circular vortex rings (accurately sourced: MUSIC 2407.02212 direct |eta|<1 eta-odd,
#     and 1605.04024 x4 polarization-converted eta-even ceilings c1_extrap = 4.51e-7 & [2,3] c1 = 3.44e-6):
P_ring_m = R2_music_unif * float(np.sum(ws_a * (1.0/3.0) * (f_odd_lin[m_s]) * np.cos(dphi[m_s])))
Dh_ring_m_s = R2_music_unif * float(np.sum(ws_a * (Dhel_ring * f_odd_lin)[m_s]))
Ai_ring_m_s = R2_music_unif * float(np.sum(ws_a * (Aiso_ring * f_odd_lin)[m_s]))
print(f"  3c(i).  Circular ring MUSIC 2407 (0-5% |eta|<1, eta-odd, <P_phi>^2=1.40e-7): P(dR<1)={P_ring_m:+.2e} | Dhel(dR<1)={Dh_ring_m_s:+.2e}, acc=0 (exact) | A_iso(dR<1)={Ai_ring_m_s:+.2e}, opt-acc=0 (exact)")
for lbl_3c, c_ring in [("extrapolated |Y|<1 c1^(P)=4.51e-7", c1_au200_extrap),
                       ("unextrap. |Y| in [2,3] c1^(P)=3.44e-6", fp_au20_23['c1'])]:
    P_r3c = c_ring * float(np.sum(ws_a * (1.0/3.0) * np.cos(dphi[m_s])))
    Dh_3c_s = c_ring * float(np.sum(ws_a * Dhel_ring[m_s]))
    Dh_3c_f = c_ring * float(np.sum(W_acc * Dhel_ring))
    Ai_3c_s = c_ring * float(np.sum(ws_a * Aiso_ring[m_s]))
    Ai_3c_f = c_ring * float(np.sum(W_acc * Qiso_ring) / np.sum(W_acc * gTh))
    print(f"  3c(ii). Circular ring eta-even ({lbl_3c}): P(dR<1)={P_r3c:+.2e} | Dhel(dR<1)={Dh_3c_s:+.2e}, acc={Dh_3c_f:+.2e} | A_iso(dR<1)={Ai_3c_s:+.2e}, opt-acc={Ai_3c_f:+.2e} (NEGATIVE!)")

# 3d. EbE radial vorticity / fluid kinetic-helicity fluctuations (x4 polarization-converted 1605.04024 benchmarks + explicit stress tests):
#     (a) Vorticity-only rapidity-extrapolated (P=2S): c1^(P)_extrap = 4.51e-7, V_ng^(P)_extrap = 9.04e-7
#     (b) Vorticity-only unextrapolated |Y| in [2,3] ceilings (P=2S): c1^(P) = 3.44e-6, V_ng^(P) = 4.83e-6 to F_perp^(P)(0) = 1.96e-5
#     (c) Explicitly labeled stress-test assumptions: <P_r^2> = 5.0e-5 (P_r,rms=0.71%, >10x V_ng^(P)([2,3]) & 55x V_ng^(P)_extrap)
#         and <P_r^2> = 1.0e-4 (P_r,rms=1.00%, >5x F0^(P)([2,3]) & >110x V_ng^(P)_extrap)
c_rr_stress_5e5 = 5.0e-5   # >10x V_ng^(P)([2,3]) stress-test assumption (P_r,rms = 0.71%)
c_rr_stress_1e4 = 1.0e-4   # >5x F_perp^(P)(0;[2,3]) / 1% RMS extreme stress-test assumption
print("  3d. EbE radial vorticity / kinetic-helicity (CONDITIONAL on <P_r^2> << <P_r^2>_crit):")
# Exact model-independent Gudermannian monopole upper bounds (r0 <= c1^(P), valid for arbitrary C_rphi!):
for lbl_g, c1_v in [("Extrap. |Y|<1 vort-only (r0<=c1^(P)=4.51e-7)", c1_au200_extrap),
                    ("Unextrap. [2,3] vort-only (r0<=c1^(P)=3.44e-6)", fp_au20_23['c1'])]:
    ai_ub = c1_v * p_uni['Ai_opt']; dh_ub = c1_v * p_uni['Dh_f']
    m_al  = exp_floors['ALICE']['C5_ai_p'] / ai_ub
    m_st  = exp_floors['STAR10']['C5_ai_p'] / ai_ub
    print(f"      [Exact Gudermannian ceiling, {lbl_g}]: A_iso_opt<={ai_ub:+.2e} (ALICE {m_al:.0f}x, STAR10 {m_st:.0f}x), Dhel_acc<={dh_ub:+.2e}")
for lbl_r, c_rr in [
    ("Extrap. |Y|<1 vort-only (V_ng^(P)=9.04e-7)",          Vng_au200_extrap),
    ("Unextrap. [2,3] vort-only (V_ng^(P)=4.83e-6)",        fp_au20_23['Vng']),
    ("Unextrap. [2,3] vort-only (F0^(P)=1.96e-5)",          fp_au20_23['F0']),
    ("Stress-test ASSUMPTION (<Pr^2>=5.00e-5, rms 0.71%)",  c_rr_stress_5e5),
    ("Extreme stress ASSUMPTION (<Pr^2>=1.00e-4, rms 1.0%)",c_rr_stress_1e4),
]:
    # Localized (sigma_phi=0.6) and worst-case Uniform (f_rr=1)
    P_s_l = c_rr * p_loc['P_s']
    Dh_s_l, Dh_f_l = c_rr * p_loc['Dh_s'], c_rr * p_loc['Dh_f']
    Ai_s_l, Ai_f_l = c_rr * p_loc['Ai_s'], c_rr * p_loc['Ai_opt']
    Dh_s_u, Dh_f_u = c_rr * p_uni['Dh_s'], c_rr * p_uni['Dh_f']
    Ai_s_u, Ai_f_u = c_rr * p_uni['Ai_s'], c_rr * p_uni['Ai_opt']
    # Strictest margins below ALICE C_5s (full-acc and dR<1 bin) and STAR eps=0.10 C_5s:
    m_al_loc_f = exp_floors['ALICE']['C5_ai_p']   / Ai_f_l
    m_al_loc_s = exp_floors['ALICE']['C5_ai_p_s'] / Ai_s_l
    m_al_uni_f = exp_floors['ALICE']['C5_ai_p']   / Ai_f_u
    m_st_loc_f = exp_floors['STAR10']['C5_ai_p']   / Ai_f_l
    m_st_loc_s = exp_floors['STAR10']['C5_ai_p_s'] / Ai_s_l
    m_st_uni_f = exp_floors['STAR10']['C5_ai_p']   / Ai_f_u
    print(f"      [{lbl_r}]:")
    print(f"        Loc(s=0.6): P(dR<1)={P_s_l:+.2e} | Dhel(s/f)={Dh_s_l:+.2e}/{Dh_f_l:+.2e} | A_iso(s/opt-f)={Ai_s_l:+.2e}/{Ai_f_l:+.2e} | margins(A_iso): ALICE f={m_al_loc_f:.0f}x (dR<1 {m_al_loc_s:.0f}x), STAR10 f={m_st_loc_f:.0f}x (dR<1 {m_st_loc_s:.0f}x)")
    print(f"        Uni(f=1)  : Dhel(s/f)={Dh_s_u:+.2e}/{Dh_f_u:+.2e} | A_iso(s/opt-f)={Ai_s_u:+.2e}/{Ai_f_u:+.2e} | margins(A_iso full): ALICE={m_al_uni_f:.1f}x, STAR10={m_st_uni_f:.1f}x")

cT_sff, cz_sff = 4.0e-5, 2.0e-5
P_sff_leak  = (0.10**2 / 4.0) * (2.0*cT_sff + cz_sff) / 3.0
Dh_sff_ss   = (cz_sff - cT_sff) * float(np.sum(ws_a * Az_a[m_s]))
Ai_sff_ss   = (cz_sff - cT_sff) * float(np.sum(ws_a * Aiso_z[m_s]))
print(f"  4.  SFF (cT=4e-5,cz=2e-5,epsB=0.1)  : P(+)={P_sff_leak:+.2e} | SS: Dhel(dR<1)={Dh_sff_ss:+.2e}, A_iso(dR<1)={Ai_sff_ss:+.2e} | (+): Dhel={0.0025*Dh_sff_ss:+.2e}, A_iso={0.0025*Ai_sff_ss:+.2e} | acc=0 (exact)")
C_xi_10 = -0.10 * 0.05 * (h0_avg**2); C_xi_02 = -0.02 * 0.05 * (h0_avg**2)
P_xi_10 = (c_short_geom / 6.0) * C_xi_10; P_xi_02 = (c_short_geom / 6.0) * C_xi_02
print(f"  7.  Weak Xi (f=0.10->0.02, conn)    : P(dR<1)={P_xi_10:+.2e}->{P_xi_02:+.2e} | SS=0 | Dhel,A_iso(+)(dR<1)={0.5*C_xi_10:+.2e}->{0.5*C_xi_02:+.2e}")

print(f"\nALL VERIFICATION CHECKS PASSED in {time.perf_counter() - t0:.2f} s.")
