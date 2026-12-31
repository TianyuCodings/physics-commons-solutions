#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-1245 (Revised):
  Non-nearest-neighbor hops, ring exchanges, and anharmonicity in
  multicomponent bcc alloy diffusion (V-Cr-Nb-Mo-Ta-W system).

Uses ONLY Python standard library, numpy, and scipy (offline, < 60 s).
Reproduces every analytical identity, kMC validation, numerical table,
non-ideal thermodynamic-factor sensitivity check, and conditional estimate
reported in SOLUTION.md and CHANGES.md.
"""

import time
import numpy as np
from scipy.optimize import root

t0_start = time.perf_counter()

# Physical constants (CODATA 2018)
KB = 8.617333262e-5       # eV / K
H_EVS = 4.135667696e-15   # eV * s
F0_BCC = 0.72719414       # Exact bcc 1NN vacancy correlation factor
ELEMENTS = ['V', 'Nb', 'Ta', 'Cr', 'Mo', 'W']

# ==============================================================================
# 0. HARD-CODED PRIMARY AB-INITIO & BASELINE DATA FROM OPENED SOURCES
# ==============================================================================
# Baseline arXiv:2603.24228 (Lee & Natarajan 2026) Fig. 2b: exact 6x6 L_sim at 2000 K
# Order: V, Nb, Ta, Cr, Mo, W; units: 1e-12 cm^2/s at x_Va_sim = 1/2000.
L2000_SIM_LEE = np.array([
    [102.54,   2.23,  -0.46,  -5.91,  -2.40,  -2.06],
    [  2.23, 143.56,  17.32,   1.82,   9.18,   4.61],
    [ -0.46,  17.32,  99.72,   0.19,   7.80,   3.04],
    [ -5.91,   1.82,   0.19,  62.56,  -2.82,  -1.76],
    [ -2.40,   9.18,   7.80,  -2.82,  50.69,   1.21],
    [ -2.06,   4.61,   3.04,  -1.76,   1.21,  20.20],
], dtype=float) * 1e-12

# Baseline arXiv:2603.24228 Fig. 2a & Fig. 3 (extracted from vector PDFs):
LEE_BASE = {
    'T_2000': 2000.0,
    'T_2990': 2989.69,
    # All 6 eigenvalues of D = L * Theta at 2000 K from Fig. 3a (cm^2/s):
    'lam_2000': np.array([1.0866e-6, 8.6717e-14, 7.1163e-14,
                          4.4964e-14, 1.7326e-14, 1.2424e-14]),
    'lam1_2990': 1.4205e-5,
    'lam2_2990': 1.6334e-10,
    'lam6_2990': 3.9685e-11,
    'Dstar_Va_2000': 1.1410e-6,
    'Dstar_Va_2990': 1.4141e-5,
    'Dstar_2000': {'V': 6.7733e-14, 'Nb': 7.2758e-14, 'Ta': 5.4031e-14,
                   'Cr': 3.9601e-14, 'Mo': 2.8966e-14, 'W': 1.1971e-14},
    'Dstar_2990': {'V': 1.3454e-10, 'Nb': 1.6379e-10, 'Ta': 1.3044e-10,
                   'Cr': 8.4182e-11, 'Mo': 7.1994e-11, 'W': 3.6581e-11},
    # Exact baseline x_Va^(0)(2000 K) extracted directly from Fig. 2a MSD/t vs Fig. 3b D*_i:
    'xVa_2000': 5.520e-8,         # +/- 3.2e-10 across all 6 species (0.6% spread)
    'Ef_eff_base': 2.7164,        # eV (Arrhenius slope across 2000..2989.69 K)
    'pref_xVa_base': 5.520e-8 * np.exp(2.7164 / (KB * 2000.0)),  # 0.38637
    'Q_base_mean': 4.045,         # eV (mean elemental tracer Q: 3.955..4.178 eV)
    'Q_lam1_base': 1.322,         # eV
    # Mo-W SI Fig. S8 (D_Mo_expt.pdf) at 2173 K:
    'MoW_2173_kMC_x0': 7.952e-16, # raw kMC in W (x_Mo -> 0)
    'MoW_2173_kMC_x1': 3.893e-14, # raw kMC in Mo (x_Mo = 1)
    'MoW_2173_expt_x0': 6.4e-13,  # Erley & Wagner (1974)
    'MoW_2173_expt_x1': 1.8e-11,  # Neumann & Tuijn (2008)
}

# Primary ab-initio pure-element database (every value verified from opened sources):
# - DaRUS-3339 (Forslund et al., PRB 107, 174309 (2023)):
#     exact 1-K PBE+MTP+el G_f(T) = Ef0 - c_f * T^2 and V^eq(T) for V, Ta, Mo, W;
#     Table II PBE melting points: V=2154 K (refined to 2140 K in Zhu 2024), Ta=3000 K, Mo=2750 K, W=3349 K.
# - DaRUS-3239 (Jung et al., npj Comput. Mater. 9, 3 (2023) [arXiv:2212.10385]): Nb V^eq(T).
# - arXiv:2408.08654 Fig. 6 (Zhu et al., PRB 109, 094110 (2024)): exact PBE TOR-TILD V=2140 K, W=3349 K.
# - arXiv:2006.14365 (Byggmastar et al., PRM 4, 093802 (2020)):
#     PBE-GAP Tm (Nb=2550, Mo=2750, Ta=3010, V=2130, W=3540 K), DFT C_ij, Ef, Em (Ma&Dudarev 2019),
#     Ef_SIA, and DFT 1NN-5NN divacancy binding energies Eb (divac.pdf).
# - arXiv:2603.04147 (Byggmastar et al. 2026, SI Tables S1, S2, S5):
#     PBE-NEP Tm (Cr=2350, Nb=2550, Mo=2750, Ta=2950, V=2150, W=3550 K), Cr DFT C_ij, Ef, Em, Ef_SIA.
# - DaRUS-4564 Source_Data.xlsx & arXiv:2311.00633 (Zhang et al., Nat. Commun. 16, 394 (2025)):
#     exact published W TSTI G_f(T), G_m(T), a(T), D(T), and MTP-TSTI vs MTP-MD.
# - arXiv:1912.01788 (Fransson & Erhart, Acta Mater. 196, 770 (2020)): empirical EAM/MEAM MD E_A.

# Exact DaRUS-3339 quadratic coefficients c_f (eV/K^2) and table limits T_max (K):
DARUS_3339 = {
    'V':  dict(Ef0=2.418800, c_f=1.55111951e-7, T_max=2339.0, Tm_exp=2183.0, Tm_pbe=2140.0, Tm_for=2154.0),
    'Ta': dict(Ef0=2.912000, c_f=1.03407982e-7, T_max=3525.0, Tm_exp=3290.0, Tm_pbe=3000.0, Tm_for=3000.0),
    'Mo': dict(Ef0=2.836100, c_f=1.12025313e-7, T_max=3102.0, Tm_exp=2895.0, Tm_pbe=2750.0, Tm_for=2750.0),
    'W':  dict(Ef0=3.361300, c_f=9.47906558e-8, T_max=3950.0, Tm_exp=3687.0, Tm_pbe=3349.0, Tm_for=3349.0),
}

S_EFF_PBE_VALS = [DARUS_3339[e]['c_f'] * DARUS_3339[e]['Tm_pbe'] / KB for e in ['V', 'Ta', 'Mo', 'W']]
S_EFF_FOR_VALS = [DARUS_3339[e]['c_f'] * DARUS_3339[e]['Tm_for'] / KB for e in ['V', 'Ta', 'Mo', 'W']]
S_EFF_EXP_VALS = [DARUS_3339[e]['c_f'] * DARUS_3339[e]['Tm_exp'] / KB for e in ['V', 'Ta', 'Mo', 'W']]
S_EFF_TAB_VALS = [DARUS_3339[e]['c_f'] * DARUS_3339[e]['T_max']  / KB for e in ['V', 'Ta', 'Mo', 'W']]
S_EFF_MIX_VALS = [DARUS_3339[e]['c_f'] * (3349.0 if e == 'W' else DARUS_3339[e]['T_max']) / KB for e in ['V', 'Ta', 'Mo', 'W']]

S_EFF_PBE_MEAN = float(np.mean(S_EFF_PBE_VALS))   # 3.6777 kB
S_EFF_PBE_STD  = float(np.std(S_EFF_PBE_VALS))    # 0.1084 kB
S_EFF_EXP_MEAN = float(np.mean(S_EFF_EXP_VALS))   # 3.9241 kB
S_EFF_EXP_STD  = float(np.std(S_EFF_EXP_VALS))    # 0.1045 kB

# Thermal expansion eps(Tm_PBE) from DaRUS-3339/3239 (5-metal mean 0.02495 used for Cr):
EPS_MEAN_5 = float(np.mean([0.02381, 0.02519, 0.02700, 0.02428, 0.02445]))

# Cr divacancy binding: not tabulated in 2006.14365/2603.04147; default uses Mo/W Group-VI mean
# and explicit sensitivity (Mo-like, W-like, zero-binding) is reported in Suite 4.
EB_MO = {1: +0.024, 2: -0.192, 3: -0.055, 4: +0.031, 5: -0.180}
EB_W  = {1: -0.074, 2: -0.410, 3: -0.136, 4: -0.098, 5: -0.158}
EB_CR_PROXY = {sh: 0.5 * (EB_MO[sh] + EB_W[sh]) for sh in (1, 2, 3, 4, 5)}

ELEM = {
    'V':  dict(grp=5, Tm_exp=2183.0, Tm_pbe=2140.0, a0=3.0018, Ef0=2.4188, Em0=0.650, Ef_sia=2.41,
               mass=50.942, B0_dft=187.0, B0_exp=156.0, C44=22.0, c_f=DARUS_3339['V']['c_f'],
               eps_pbe=0.02381, eps_exp=0.02453, E_A_md=None,
               Eb={1: +0.211, 2: +0.424, 3: -0.079, 4: +0.242, 5: -0.036}),
    'Nb': dict(grp=5, Tm_exp=2750.0, Tm_pbe=2550.0, a0=3.3195, Ef0=2.7700, Em0=0.650, Ef_sia=3.95,
               mass=92.906, B0_dft=171.0, B0_exp=172.0, C44=11.0, c_f=S_EFF_PBE_MEAN*KB/2550.0,
               eps_pbe=0.02519, eps_exp=0.02845, E_A_md=3.85,
               Eb={1: +0.328, 2: +0.490, 3: +0.014, 4: +0.172, 5: +0.013}),
    'Ta': dict(grp=5, Tm_exp=3290.0, Tm_pbe=3000.0, a0=3.3220, Ef0=2.9120, Em0=0.760, Ef_sia=4.77,
               mass=180.948, B0_dft=196.0, B0_exp=189.0, C44=77.0, c_f=DARUS_3339['Ta']['c_f'],
               eps_pbe=0.02700, eps_exp=0.03149, E_A_md=3.78,
               Eb={1: +0.272, 2: +0.498, 3: -0.007, 4: +0.297, 5: +0.053}),
    'Cr': dict(grp=6, Tm_exp=2180.0, Tm_pbe=2350.0, a0=2.8400, Ef0=3.0200, Em0=1.110, Ef_sia=6.07,
               mass=51.996, B0_dft=190.7, B0_exp=153.0, C44=102.0, c_f=S_EFF_PBE_MEAN*KB/2350.0,
               eps_pbe=EPS_MEAN_5, eps_exp=0.02650, E_A_md=None,
               Eb=EB_CR_PROXY),
    'Mo': dict(grp=6, Tm_exp=2895.0, Tm_pbe=2750.0, a0=3.1624, Ef0=2.8361, Em0=1.240, Ef_sia=7.40,
               mass=95.950, B0_dft=259.3, B0_exp=260.0, C44=100.0, c_f=DARUS_3339['Mo']['c_f'],
               eps_pbe=0.02428, eps_exp=0.02707, E_A_md=7.11,
               Eb=EB_MO),
    'W':  dict(grp=6, Tm_exp=3687.0, Tm_pbe=3349.0, a0=3.1723, Ef0=3.36130, Em0=1.65514, Ef_sia=10.25,
               mass=183.840, B0_dft=303.7, B0_exp=310.0, C44=147.0, c_f=DARUS_3339['W']['c_f'],
               eps_pbe=0.02445, eps_exp=0.03026, E_A_md=7.52,
               Eb=EB_W),
}

# Official published DaRUS-4564 Source_Data.xlsx (Zhang et al., Nat. Commun. 16, 394 (2025))
# Sheets Figure 3(a), Figure 3(b), Figure 6(a), Suppl. Fig. 8, and Lattice_expansion.dat:
TZ_W      = np.array([0., 600., 1200., 1700., 2100., 2500., 3000., 3400.])
TM_W_PBE  = 3349.0
TAU_W     = TZ_W / TM_W_PBE
AW_Z      = np.array([3.1723, 3.1795, 3.1890, 3.1980, 3.2062, 3.2157, 3.2297, 3.2430])
GF_W_QH   = np.array([3.33345, 3.29320, 3.25357, 3.22135, 3.19674, 3.17421, 3.15111, 3.13892])
GF_W_QHAH = np.array([3.33345, 3.23719, 3.13110, 3.02727, 2.93091, 2.87197, 2.67726, 2.46220])
GF_W_FULL = np.array([3.33345, 3.20478, 3.09759, 2.98763, 2.86043, 2.74918, 2.43025, 2.11209])
GM_W_QH   = np.array([1.65514, 1.64654, 1.68962, 1.74314, 1.78979, 1.84891, 1.93664, 2.01154])
GM_W_QHAH = np.array([1.65514, 1.62654, 1.68019, 1.74838, 1.80609, 1.81569, 1.86309, 1.83964])
GM_W_FULL = np.array([1.65514, 1.62995, 1.67458, 1.71753, 1.74563, 1.76176, 1.74690, 1.69336])
D_W_FIG6A = {1700: 2.964e-16, 2100: 2.828e-13, 2500: 3.157e-11, 3000: 4.557e-9, 3400: 1.239e-7}
# Suppl. Fig. 8 (MTP_TSTI vs MTP_direct_MD, cm^2/s):
D_W_MTP_TSTI = {3000: 1.472e-9, 3400: 4.143e-8}
D_W_MTP_MD   = {3000: 1.04028e-9, 3400: 2.7706e-8}

# Smooth strictly-negative (tau^2, tau^4) fit to published DaRUS-4564 dGm_ahel = GM_FULL - GM_QH:
DGM_AH_W   = GM_W_QHAH - GM_W_QH
DGM_AHEL_W = GM_W_FULL - GM_W_QH
X_T24 = np.column_stack([TAU_W**2, TAU_W**4])
C24_AHEL, _, _, _ = np.linalg.lstsq(X_T24, DGM_AHEL_W, rcond=None)  # [-0.00412, -0.29276] eV
C24_AH,   _, _, _ = np.linalg.lstsq(X_T24, DGM_AH_W,   rcond=None)

def dGm_ahel_homol(tau, Tm_sys):
    return (C24_AHEL[0] * tau**2 + C24_AHEL[1] * tau**4) * (Tm_sys / TM_W_PBE)

def dGm_ah_homol(tau, Tm_sys):
    return (C24_AH[0] * tau**2 + C24_AH[1] * tau**4) * (Tm_sys / TM_W_PBE)

def eps_homol(tau, eps_Tm):
    # Mean DaRUS-3339/3239 shape across V, Nb, Ta, Mo, W: 0.56*tau + 0.44*tau^2
    return eps_Tm * (0.56 * tau + 0.44 * tau**2)

# Harmonic Vineyard attempt frequency of W from published DaRUS-4564 qh curve:
nu_qh_W_pts = ((KB * TZ_W[3:]) / H_EVS / 1e12) * np.exp(-(GM_W_QH[3:] - GM_W_QH[0]) / (KB * TZ_W[3:]))
NU_QH_W = float(np.mean(nu_qh_W_pts))  # 20.69 +/- 0.64 THz
ref_debye_dft = np.sqrt(ELEM['W']['B0_dft'] * ELEM['W']['a0'] / ELEM['W']['mass'])
ref_debye_exp = np.sqrt(ELEM['W']['B0_exp'] * ELEM['W']['a0'] / ELEM['W']['mass'])
for el, d in ELEM.items():
    d['nu_qh_THz']     = NU_QH_W * np.sqrt(d['B0_dft'] * d['a0'] / d['mass']) / ref_debye_dft
    d['nu_qh_exp_THz'] = NU_QH_W * np.sqrt(d['B0_exp'] * d['a0'] / d['mass']) / ref_debye_exp

# ==============================================================================
# SUITE 1: BASELINE RECONSTRUCTION, NON-IDEAL THETA DIAGNOSIS, HOMOLOGOUS AUDIT
# ==============================================================================
print("=" * 78)
print("SUITE 1: BASELINE 2603.24228, NON-IDEAL THETA DIAGNOSIS & DARUS-3339 AUDIT")
print("=" * 78)

# 1a. Exact sum check on L2000_sim vs lambda1(2000 K) and baseline x_Va^(0)
lam1_from_L = 2000.0 * np.sum(L2000_SIM_LEE)
assert abs(lam1_from_L / LEE_BASE['lam_2000'][0] - 1.0) < 2e-4
xVa0_2000 = LEE_BASE['xVa_2000']
L_eq0_2000 = L2000_SIM_LEE * (xVa0_2000 / (1.0 / 2000.0))
Dstar_mean_2000 = float(np.mean([LEE_BASE['Dstar_2000'][e] for e in ELEMENTS]))
f_eff_2000 = Dstar_mean_2000 / (LEE_BASE['Dstar_Va_2000'] * xVa0_2000)
assert abs(f_eff_2000 - F0_BCC) < 0.002
print(f"  2000 * sum(L_sim(2000K)) = {lam1_from_L:.5e} cm^2/s vs Fig.3a lambda_1 = {LEE_BASE['lam_2000'][0]:.5e} cm^2/s")
print(f"  Extracted baseline x_Va^(0)(2000K) = {xVa0_2000:.3e} (cross-check <D*_i>/(D*_Va*x_Va) = {f_eff_2000:.4f} vs f0={F0_BCC:.4f})")

# 1b. Direct diagnosis of 2603.24228's actual non-ideal Theta^(0) & spectrum-matched construction
x6 = np.full(6, 1.0 / 6.0)
ones6 = np.ones(6)
Theta_id_2000 = np.outer(ones6, ones6) / xVa0_2000 + np.diag(np.full(6, 6.0))
ev_id_2000 = np.sort(np.linalg.eigvals(L_eq0_2000 @ Theta_id_2000).real)[::-1]
nonideal_ratios = LEE_BASE['lam_2000'] / ev_id_2000
print(f"  Ideal Theta D^(0) eigenvalues : {[float(f'{v:.4e}') for v in ev_id_2000]}")
print(f"  Actual Fig.3a D^(0) eigvals   : {[float(f'{v:.4e}') for v in LEE_BASE['lam_2000']]}")
print(f"  Non-ideality ratios act/ideal : {np.round(nonideal_ratios, 4).tolist()}")
print(f"  Baseline lam2/lam6            : ideal={ev_id_2000[1]/ev_id_2000[5]:.4f} vs actual Fig.3a={LEE_BASE['lam_2000'][1]/LEE_BASE['lam_2000'][5]:.4f} (+{100*((LEE_BASE['lam_2000'][1]/LEE_BASE['lam_2000'][5])/(ev_id_2000[1]/ev_id_2000[5])-1):.1f}%)")

# Construct exact symmetric SPD spectrum-matched Theta_matched reproducing all 6 Fig. 3a eigenvalues:
evals_L0, evecs_L0 = np.linalg.eigh(L_eq0_2000)
L0_sqrt  = evecs_L0 @ np.diag(np.sqrt(evals_L0)) @ evecs_L0.T
L0_isqrt = evecs_L0 @ np.diag(1.0 / np.sqrt(evals_L0)) @ evecs_L0.T
M_id = L0_sqrt @ Theta_id_2000 @ L0_sqrt
evM, VM = np.linalg.eigh(M_id)
ordM = np.argsort(evM)[::-1]
evM, VM = evM[ordM], VM[:, ordM]
dM_match = sum((LEE_BASE['lam_2000'][k] - evM[k]) * np.outer(VM[:, k], VM[:, k]) for k in range(1, 6))
Theta_chem_matched = np.diag(np.full(6, 6.0)) + L0_isqrt @ dM_match @ L0_isqrt
Theta_chem_matched = 0.5 * (Theta_chem_matched + Theta_chem_matched.T)
Theta_matched_2000 = np.outer(ones6, ones6) / xVa0_2000 + Theta_chem_matched
ev_mat_2000 = np.sort(np.linalg.eigvals(L_eq0_2000 @ Theta_matched_2000).real)[::-1]
assert np.max(np.abs(ev_mat_2000[1:] - LEE_BASE['lam_2000'][1:]) / LEE_BASE['lam_2000'][1:]) < 1e-8
eigs_Th_chem = np.linalg.eigvalsh(Theta_chem_matched)
assert np.min(eigs_Th_chem) > 0.0
print(f"  Spectrum-matched SPD Theta_chem eigenvalues: {np.round(eigs_Th_chem, 3).tolist()} (exact Fig.3a match < 1e-8)")

# Build a deterministic 200-sample ensemble of rotated non-ideal symmetric SPD Theta_chem matrices
# spanning the same non-ideality eigenvalue spread in the 5D chemical subspace 1^perp:
# Orthonormal basis Q5 (6x5) for 1^perp:
U_svd, _, _ = np.linalg.svd(np.eye(6) - np.outer(ones6, ones6) / 6.0)
Q5 = U_svd[:, :5]
nonideal_chem_spec = np.sort(np.linalg.eigvalsh(Q5.T @ Theta_chem_matched @ Q5))  # 5 chemical eigenvalues
rng_ens = np.random.default_rng(2026)
THETA_CHEM_ENSEMBLE = []
for _ in range(200):
    Z = rng_ens.normal(size=(5, 5))
    R, _ = np.linalg.qr(Z)
    Th_c = 6.0 * (np.outer(ones6, ones6) / 6.0) + Q5 @ R @ np.diag(nonideal_chem_spec) @ R.T @ Q5.T
    THETA_CHEM_ENSEMBLE.append(0.5 * (Th_c + Th_c.T))

# 1c. Verify published DaRUS-4564 Figure 3(a,b) reproduces Figure 6(a) DFT_full to 4 digits
print("\n  DaRUS-4564 W Source_Data cross-check (Fig. 3a,b vs Fig. 6a DFT_full):")
for idx in [3, 4, 5, 6, 7]:
    T = TZ_W[idx]; kT = KB * T
    D_calc = F0_BCC * ((AW_Z[idx]*1e-8)**2) * (kT / H_EVS) * np.exp(-(GF_W_FULL[idx] + GM_W_FULL[idx]) / kT)
    D_pub = D_W_FIG6A[int(T)]
    assert abs(D_pub / D_calc - 1.0) < 0.025
    print(f"    T={T:4.0f}K: D_calc={D_calc:.4e} vs Fig.6a={D_pub:.4e} cm^2/s (ratio={D_pub/D_calc:.4f})")

assert np.std(nu_qh_W_pts) / np.mean(nu_qh_W_pts) < 0.04
print(f"  Zhang DaRUS-4564 W harmonic Vineyard nu_qh(1700..3400K) = {NU_QH_W:.2f} +/- {np.std(nu_qh_W_pts):.2f} THz")
print(f"  Zhang DaRUS-4564 dGm_ahel (tau^2,tau^4) fit: c2={C24_AHEL[0]:.5f}, c4={C24_AHEL[1]:.5f} eV (RMSE={np.sqrt(np.mean((DGM_AHEL_W - X_T24@C24_AHEL)**2))*1e3:.1f} meV)")

# 1d. Corrected DaRUS-3339 homologous audit across all melting-point sets (Reviewer Request 1)
print("\n  DaRUS-3339 homologous S_eff(Tm) = c_f * Tm / kB across [V, Ta, Mo, W]:")
for lbl, vals in [
    ("Consistent PBE (2140, 3000, 2750, 3349 K) [PRIMARY]", S_EFF_PBE_VALS),
    ("Forslund Tab.II (2154, 3000, 2750, 3349 K)",          S_EFF_FOR_VALS),
    ("Consistent Exp (2183, 3290, 2895, 3687 K)",           S_EFF_EXP_VALS),
    ("Old table limits (2339, 3525, 3102, 3950 K = 15/14)", S_EFF_TAB_VALS),
    ("Old mixed (2339, 3525, 3102, 3349 K)",                S_EFF_MIX_VALS),
]:
    m, s = np.mean(vals), np.std(vals)
    print(f"    {lbl:54s}: {[round(v,3) for v in vals]} -> {m:.3f} +/- {s:.3f} kB (CV={100*s/m:.2f}%)")
dGf_W_Z_Tm = float(np.interp(TM_W_PBE, TZ_W, GF_W_FULL - GF_W_FULL[0]))
dGf_W_F_Tm = -DARUS_3339['W']['c_f'] * (TM_W_PBE**2)
print(f"  Zhang (8-pt TSTI) vs Forslund (2-pt quad) W at 3349 K: dGf={dGf_W_Z_Tm:.4f} ({-dGf_W_Z_Tm/(KB*TM_W_PBE):.3f} kB) vs {dGf_W_F_Tm:.4f} eV ({-dGf_W_F_Tm/(KB*TM_W_PBE):.3f} kB), diff={dGf_W_Z_Tm - dGf_W_F_Tm:.4f} eV")

# 1e. Erratum check on 2603.24228 SI Eq. (S9-S10) vs true Moleko-Allnatt/Manning
def binary_MA_formula(xA, wA, wB, F_param):
    xB = 1.0 - xA
    term = 0.5 * (F_param + 2.0) * (xA * wA + xB * wB) - wA - wB
    Lam = term + 2.0 * (xA * wB + xB * wA) + np.sqrt(term**2 + 2.0 * F_param * wA * wB)
    return np.array([[xA * wA * (1.0 - 2.0 * xB * wA / Lam), 2.0 * wA * wB * xA * xB / Lam],
                     [2.0 * wA * wB * xA * xB / Lam, xB * wB * (1.0 - 2.0 * xA * wB / Lam)]])

L_SI_typo = binary_MA_formula(0.5, 5.0, 1.0, F0_BCC / (1.0 - F0_BCC))
L_MA_true = binary_MA_formula(0.5, 5.0, 1.0, 2.0 * F0_BCC / (1.0 - F0_BCC))
print(f"\n  2603.24228 SI Eq.(S10) erratum check (xA=0.5, wA/wB=5):")
print(f"    Literal F=f0/(1-f0): LAA={L_SI_typo[0,0]:.4f}, LAB={L_SI_typo[0,1]:.4f}, LBB={L_SI_typo[1,1]:.4f}")
print(f"    True  M0=2f0/(1-f0): LAA={L_MA_true[0,0]:.4f}, LAB={L_MA_true[0,1]:.4f}, LBB={L_MA_true[1,1]:.4f}")
print(f"    Errors of literal S10: LAA {L_SI_typo[0,0]/L_MA_true[0,0]-1:+.1%}, LAB {L_SI_typo[0,1]/L_MA_true[0,1]-1:+.1%}")
assert abs(L_SI_typo[0, 0] / L_MA_true[0, 0] - 1.0) > 0.20
assert abs(L_SI_typo[0, 1] / L_MA_true[0, 1] - 1.0) > 0.60

# ==============================================================================
# SUITE 2: EFFECT 1 — VIBRATIONAL, ANHARMONIC, ELECTRONIC & THERMAL EXPANSION
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 2: EFFECT 1 — PURE W, CONDITIONAL Mo-W & VCrNbMoTaW, THETA INVARIANCE")
print("=" * 78)

# 2a. Pure W explicit decomposition (exact published DaRUS-4564 TSTI)
print("  Pure bcc W (published DaRUS-4564 Source_Data.xlsx, Tm_PBE = 3349 K):")
for idx in [3, 4, 5, 6, 7]:
    T = TZ_W[idx]; kT = KB * T
    f_e = (AW_Z[idx] / AW_Z[0])**2
    eyr = (kT / H_EVS) / 1e12
    R_qh   = f_e * eyr * np.exp(-((GF_W_QH[idx]   - GF_W_QH[0])   + (GM_W_QH[idx]   - GM_W_QH[0]))   / kT)
    R_qhah = f_e * eyr * np.exp(-((GF_W_QHAH[idx] - GF_W_QHAH[0]) + (GM_W_QHAH[idx] - GM_W_QHAH[0])) / kT)
    R_full = f_e * eyr * np.exp(-((GF_W_FULL[idx] - GF_W_FULL[0]) + (GM_W_FULL[idx] - GM_W_FULL[0])) / kT)
    R_mig  = f_e * eyr * np.exp(-(GM_W_FULL[idx] - GM_W_FULL[0]) / kT)
    print(f"    T={T:4.0f}K (tau={T/TM_W_PBE:.2f}): R_qh={R_qh:6.1f}x, R_qh+ah={R_qhah:6.1f}x, R_full={R_full:7.1f}x (ah={R_qhah/R_qh:.2f}x, el={R_full/R_qhah:.2f}x, R_lam1={R_mig:.1f}x)")

# 2b. Mo-W 2173 K conditional benchmark (exact W + conditional W-rescaled Mo migration):
T_bw = 2173.0; kT_bw = KB * T_bw
# Direct T = 2173 K on PBE scale:
dGf_W_2173 = float(np.interp(T_bw, TZ_W, GF_W_FULL - GF_W_FULL[0]))
dGm_W_2173 = float(np.interp(T_bw, TZ_W, GM_W_FULL - GM_W_FULL[0]))
aW_rat_2173 = float(np.interp(T_bw, TZ_W, AW_Z / AW_Z[0]))
R_W_dir = (aW_rat_2173**2) * ((kT_bw / H_EVS) / 1e12) * np.exp(-(dGf_W_2173 + dGm_W_2173) / kT_bw)

tau_Mo_dir = T_bw / ELEM['Mo']['Tm_pbe']
dGf_Mo_dir = -ELEM['Mo']['c_f'] * (T_bw**2)
eps_Mo_dir = eps_homol(tau_Mo_dir, ELEM['Mo']['eps_pbe'])
dGm_Mo_dir = dGm_ahel_homol(tau_Mo_dir, ELEM['Mo']['Tm_pbe'])
R_Mo_dir = ((1.0 + eps_Mo_dir)**2) * ELEM['Mo']['nu_qh_THz'] * np.exp(-(dGf_Mo_dir + dGm_Mo_dir) / kT_bw)

# Homologous-matched T_eff = (2173 / Tm_exp) * Tm_PBE:
T_W_hom = (T_bw / ELEM['W']['Tm_exp']) * TM_W_PBE; kT_Wh = KB * T_W_hom
dGf_Wh = float(np.interp(T_W_hom, TZ_W, GF_W_FULL - GF_W_FULL[0]))
dGm_Wh = float(np.interp(T_W_hom, TZ_W, GM_W_FULL - GM_W_FULL[0]))
aW_rh  = float(np.interp(T_W_hom, TZ_W, AW_Z / AW_Z[0]))
R_W_hom = (aW_rh**2) * ((kT_Wh / H_EVS) / 1e12) * np.exp(-(dGf_Wh + dGm_Wh) / kT_Wh)

tau_Mo_hom = T_bw / ELEM['Mo']['Tm_exp']
T_Mo_hom = tau_Mo_hom * ELEM['Mo']['Tm_pbe']; kT_Mh = KB * T_Mo_hom
dGf_Mo_hom = -ELEM['Mo']['c_f'] * (T_Mo_hom**2)
eps_Mo_hom = eps_homol(tau_Mo_hom, ELEM['Mo']['eps_pbe'])
dGm_Mo_hom = dGm_ahel_homol(tau_Mo_hom, ELEM['Mo']['Tm_pbe'])
R_Mo_hom = ((1.0 + eps_Mo_hom)**2) * ELEM['Mo']['nu_qh_THz'] * np.exp(-(dGf_Mo_hom + dGm_Mo_hom) / kT_Mh)

print(f"\n  Mo-W 2173 K benchmark (W exact published TSTI; Mo conditional on W-rescaled dGm):")
print(f"    Direct PBE T=2173K : W R={R_W_dir:6.1f}x -> {LEE_BASE['MoW_2173_kMC_x0']*R_W_dir:.3e} (expt 6.40e-13, ratio {LEE_BASE['MoW_2173_kMC_x0']*R_W_dir/6.4e-13:.2f}); Mo R={R_Mo_dir:6.1f}x -> {LEE_BASE['MoW_2173_kMC_x1']*R_Mo_dir:.3e} (expt 1.80e-11, ratio {LEE_BASE['MoW_2173_kMC_x1']*R_Mo_dir/1.8e-11:.2f})")
print(f"    Homol tau=2173/Tm_e: W R={R_W_hom:6.1f}x -> {LEE_BASE['MoW_2173_kMC_x0']*R_W_hom:.3e} (expt 6.40e-13, ratio {LEE_BASE['MoW_2173_kMC_x0']*R_W_hom/6.4e-13:.2f}); Mo R={R_Mo_hom:6.1f}x -> {LEE_BASE['MoW_2173_kMC_x1']*R_Mo_hom:.3e} (expt 1.80e-11, ratio {LEE_BASE['MoW_2173_kMC_x1']*R_Mo_hom/1.8e-11:.2f})")

# 2c. Equiatomic VCrNbMoTaW conditional decomposition (corrected PBE-ROM + melting-point sensitivity)
TM_SENARY_PBE = float(np.mean([ELEM[e]['Tm_pbe'] for e in ELEMENTS]))  # 2689.8 K
TM_SENARY_CRX = float(np.mean([2180.0 if e == 'Cr' else ELEM[e]['Tm_pbe'] for e in ELEMENTS]))  # 2661.5 K
TM_SENARY_EXP = float(np.mean([ELEM[e]['Tm_exp'] for e in ELEMENTS]))  # 2830.8 K
TM_SENARY_DEP = 0.90 * TM_SENARY_PBE                                   # 2420.9 K (-10% Zhu-like solidus)
NU_QH_SENARY  = float(np.exp(np.mean([np.log(ELEM[e]['nu_qh_THz']) for e in ELEMENTS])))
EPS_SENARY_PBE = float(np.mean([ELEM[e]['eps_pbe'] for e in ELEMENTS]))

def eval_senary_point(T, Tm_sys, s_eff_sys, s_eff_std):
    tau = T / Tm_sys
    kT = KB * T
    eps = eps_homol(tau, EPS_SENARY_PBE)
    # Static thermal expansion factor: (a/a0)^2 * exp(+0.81*eps/kT) anchored to 2603.24228 SI Fig. S9
    f_exp = ((1.0 + eps)**2) * np.exp(+0.81 * eps / kT)
    dGf_qh    = float(np.interp(tau, TAU_W, GF_W_QH   - GF_W_QH[0]))   * (Tm_sys / TM_W_PBE)
    dGf_ah    = float(np.interp(tau, TAU_W, GF_W_QHAH - GF_W_QH))      * (Tm_sys / TM_W_PBE)
    dGf_tot_Z = float(np.interp(tau, TAU_W, GF_W_FULL - GF_W_FULL[0])) * (Tm_sys / TM_W_PBE)
    dGf_tot_F = -s_eff_sys * KB * (T**2) / Tm_sys
    dGm_ah    = dGm_ah_homol(tau, Tm_sys)
    dGm_ahel  = dGm_ahel_homol(tau, Tm_sys)

    f_qh_mig   = ((1.0 + eps)**2) * NU_QH_SENARY
    f_qh_L     = f_qh_mig * np.exp(-dGf_qh / kT)
    f_qhah_L   = f_qh_L * np.exp(-(dGf_ah + dGm_ah) / kT)
    f_full_mig = f_qh_mig * np.exp(-dGm_ahel / kT)
    f_full_L   = f_full_mig * np.exp(-dGf_tot_F / kT)
    f_xVa      = np.exp(-dGf_tot_F / kT)

    # Systematic + statistical 1-sigma uncertainty (includes Zhang-vs-Forslund Gf spread & +/-35% W-transfer Gm):
    sig_Gf = np.sqrt((0.060 * tau)**2 + (dGf_tot_Z - dGf_tot_F)**2 + ((s_eff_std / s_eff_sys) * abs(dGf_tot_F))**2)
    sig_Gm = np.sqrt((0.35 * abs(dGm_ahel))**2 + (0.068 * tau)**2)
    sig_ln = np.sqrt((sig_Gf / kT)**2 + (sig_Gm / kT)**2 + 0.25**2)
    f_lo, f_hi = f_full_L * np.exp(-sig_ln), f_full_L * np.exp(+sig_ln)

    # Smooth analytic apparent activation enthalpy Q_app(T):
    # dGf_tot_F = -s_eff*kB*T^2/Tm => dHf = +s_eff*kB*T^2/Tm
    # dGm_ahel = (c2*tau^2 + c4*tau^4)*(Tm/Tm_W) => dHm = -A2*T^2 - 3*A4*T^4
    dHf = +s_eff_sys * KB * (T**2) / Tm_sys
    A2 = C24_AHEL[0] / (TM_W_PBE * Tm_sys)
    A4 = C24_AHEL[1] / (TM_W_PBE * (Tm_sys**3))
    dHm = -A2 * (T**2) - 3.0 * A4 * (T**4)
    deps_dT = EPS_SENARY_PBE * (0.56 / Tm_sys + 0.88 * T / (Tm_sys**2))
    dH_exp = 2.0 * KB * (T**2) * deps_dT / (1.0 + eps)
    Q_app = LEE_BASE['Q_base_mean'] + dHf + dHm + dH_exp

    x0 = LEE_BASE['pref_xVa_base'] * np.exp(-LEE_BASE['Ef_eff_base'] / kT)
    xf = x0 * f_xVa
    return dict(T=T, tau=tau, f_exp=f_exp, f_qh_L=f_qh_L, f_qhah_L=f_qhah_L,
                f_full_L=f_full_L, f_lo=f_lo, f_hi=f_hi, f_full_mig=f_full_mig,
                f_xVa=f_xVa, Q_app=Q_app, x0=x0, xf=xf, dHf=dHf, dHm=dHm, dH_exp=dH_exp)

print(f"\n  Equiatomic VCrNbMoTaW CONDITIONAL estimates (Tm_ROM_PBE = {TM_SENARY_PBE:.1f} K, nu_qh = {NU_QH_SENARY:.2f} THz):")
print("  T(K) | tau  | f_exp | f_qh(L) | f_qh+ah(L) | f_full(L) [1-sigma range]    | f_full(lam1) | R_xVa | Q_app(eV) | x_Va_0K  | x_Va_full")
for T in [2000.0, 2250.0, 2500.0, 0.95*TM_SENARY_PBE, TM_SENARY_PBE]:
    r = eval_senary_point(T, TM_SENARY_PBE, S_EFF_PBE_MEAN, S_EFF_PBE_STD)
    dQ = r['dHf'] + r['dHm'] + r['dH_exp']
    print(f"  {r['T']:4.0f} | {r['tau']:.2f} | {r['f_exp']:5.3f} | {r['f_qh_L']:7.1f} | {r['f_qhah_L']:10.1f} | {r['f_full_L']:9.1f} [{r['f_lo']:6.1f}..{r['f_hi']:7.1f}] | {r['f_full_mig']:12.1f} | {r['f_xVa']:5.1f} |   {r['Q_app']:6.3f}  | {r['x0']:.2e} | {r['xf']:.2e}  [dQ={dQ:.3f}: f={100*r['dHf']/dQ:.0f}%, m={100*r['dHm']/dQ:.0f}%, exp={100*r['dH_exp']/dQ:.1f}%]")

print("\n  Fixed homologous tau scan & melting-point scale sensitivity for VCrNbMoTaW:")
for label, Tm_s, se_m, se_s in [
    (f"Primary PBE-ROM ({TM_SENARY_PBE:.1f} K, s={S_EFF_PBE_MEAN:.3f})", TM_SENARY_PBE, S_EFF_PBE_MEAN, S_EFF_PBE_STD),
    (f"Cr=2180K PBE-ROM ({TM_SENARY_CRX:.1f} K, s={S_EFF_PBE_MEAN:.3f})", TM_SENARY_CRX, S_EFF_PBE_MEAN, S_EFF_PBE_STD),
    (f"Consistent Exp-ROM ({TM_SENARY_EXP:.1f} K, s={S_EFF_EXP_MEAN:.3f})", TM_SENARY_EXP, S_EFF_EXP_MEAN, S_EFF_EXP_STD),
    (f"-10% Solidus Dep ({TM_SENARY_DEP:.1f} K, s={S_EFF_PBE_MEAN:.3f})", TM_SENARY_DEP, S_EFF_PBE_MEAN, S_EFF_PBE_STD),
]:
    r2000 = eval_senary_point(2000.0, Tm_s, se_m, se_s)
    r95   = eval_senary_point(0.95 * Tm_s, Tm_s, se_m, se_s)
    r100  = eval_senary_point(1.00 * Tm_s, Tm_s, se_m, se_s)
    print(f"    {label:44s}: at 2000K R_L={r2000['f_full_L']:6.1f}x; at tau=0.95 R_L={r95['f_full_L']:6.1f}x (R_xVa={r95['f_xVa']:.1f}x); at tau=1.00 R_L={r100['f_full_L']:6.1f}x")

# 2d. EXACT Theta^chem-INDEPENDENCE THEOREM VERIFICATION FOR SCALAR (R_f, R_m)
# When L -> (R_f * R_m) L and x_Va -> R_f x_Va (so 1/x_Va -> 1/(R_f x_Va) in Theta):
# lambda_1 -> R_m * lambda_1 and lambda_{2..6} -> (R_f * R_m) * lambda_{2..6} for ARBITRARY non-ideal Theta^chem!
r_2000 = eval_senary_point(2000.0, TM_SENARY_PBE, S_EFF_PBE_MEAN, S_EFF_PBE_STD)
Rf_test, Rm_test = r_2000['f_xVa'], r_2000['f_full_mig']
L_scaled = (Rf_test * Rm_test) * L_eq0_2000
print(f"\n  Exact Theta^chem-independence check for scalar (R_f={Rf_test:.2f}, R_m={Rm_test:.2f}) at 2000 K:")
for tname, Th_c in [('Ideal Theta', np.diag(np.full(6, 6.0))),
                    ('Spectrum-matched non-ideal Theta', Theta_chem_matched),
                    ('Random rotated non-ideal Theta #0', THETA_CHEM_ENSEMBLE[0])]:
    Th0 = np.outer(ones6, ones6) / xVa0_2000 + Th_c
    Th1 = np.outer(ones6, ones6) / (Rf_test * xVa0_2000) + Th_c
    ev0 = np.sort(np.linalg.eigvals(L_eq0_2000 @ Th0).real)[::-1]
    ev1 = np.sort(np.linalg.eigvals(L_scaled   @ Th1).real)[::-1]
    err1 = abs((ev1[0] / ev0[0]) / Rm_test - 1.0)
    err_c = float(np.max(np.abs((ev1[1:] / ev0[1:]) / (Rf_test * Rm_test) - 1.0)))
    print(f"    [{tname:33s}]: lam1 ratio rel-err={err1:.2e}, max lam2..6 ratio rel-err={err_c:.2e}")
    assert err1 < 1e-5 and err_c < 1e-5

# 2e. Species-dependent prefactor effects on 6x6 VCrNbMoTaW at 2000 K (ideal + matched + ensemble Theta)
Ds_2000 = np.array([LEE_BASE['Dstar_2000'][e] for e in ELEMENTS])
Ds_norm = Ds_2000 / np.mean(Ds_2000)
H0_inv = (2.0 / (1.0 - F0_BCC)) * np.mean(Ds_norm)
w1_2000 = Ds_norm * H0_inv / (H0_inv - 2.0 * Ds_norm)

def manning_c_1nn(x, w):
    M0 = 2.0 * F0_BCC / (1.0 - F0_BCC)
    sol = root(lambda W: np.sum(x * 2.0 * w / (M0 * W[0] + 2.0 * w)) - (1.0 - F0_BCC), [np.dot(x, w)])
    W1 = sol.x[0]; H = M0 * W1
    Ds = w * H / (H + 2.0 * w)
    u = np.sqrt(2.0) * x * w / (H + 2.0 * w)
    L = np.diag(x * Ds) + (H + 2.0 * W1) * np.outer(u, u)
    return L, Ds

# Normalize Manning L_base to the exact 2000 K scale so Theta_chem_matched applies directly:
L_man0, _ = manning_c_1nn(x6, w1_2000)
man_scale = float(np.sum(L_eq0_2000) / np.sum(L_man0))

nu_mass     = np.array([1.0 / np.sqrt(ELEM[e]['mass']) for e in ELEMENTS])
nu_mass    /= np.exp(np.mean(np.log(nu_mass)))
nu_deb_dft  = np.array([ELEM[e]['nu_qh_THz'] for e in ELEMENTS])
nu_deb_dft /= np.exp(np.mean(np.log(nu_deb_dft)))
nu_deb_exp  = np.array([ELEM[e]['nu_qh_exp_THz'] for e in ELEMENTS])
nu_deb_exp /= np.exp(np.mean(np.log(nu_deb_exp)))

print("\n  Species-dependent prefactor effects on 6x6 VCrNbMoTaW at 2000 K (CONDITIONAL on Theta^chem):")
for name, mult in [('Baseline (uniform nu*=1THz)',   np.ones(6)),
                   ('Pure kinematic mass (m^-1/2)',  nu_mass),
                   ('Elastic Debye (DFT B0)',        nu_deb_dft),
                   ('Elastic Debye (Expt B0)',       nu_deb_exp)]:
    L_c_raw, Ds_c = manning_c_1nn(x6, w1_2000 * mult)
    L_c = L_c_raw * man_scale
    ev_id  = np.sort(np.linalg.eigvals(L_c @ Theta_id_2000).real)[::-1]
    ev_mat = np.sort(np.linalg.eigvals(L_c @ Theta_matched_2000).real)[::-1]
    ratios_ens = []
    for Th_c in THETA_CHEM_ENSEMBLE:
        Th_e = np.outer(ones6, ones6) / xVa0_2000 + Th_c
        ev_e = np.sort(np.linalg.eigvals(L_c @ Th_e).real)[::-1]
        ratios_ens.append(ev_e[1] / ev_e[5])
    # Also compute ratio relative to baseline under the SAME Theta:
    ev_id0  = np.sort(np.linalg.eigvals((L_man0 * man_scale) @ Theta_id_2000).real)[::-1]
    ev_mat0 = np.sort(np.linalg.eigvals((L_man0 * man_scale) @ Theta_matched_2000).real)[::-1]
    r0_ens = []
    for Th_c in THETA_CHEM_ENSEMBLE:
        Th_e = np.outer(ones6, ones6) / xVa0_2000 + Th_c
        ev_e0 = np.sort(np.linalg.eigvals((L_man0 * man_scale) @ Th_e).real)[::-1]
        r0_ens.append(ev_e0[1] / ev_e0[5])
    dspread_ens = np.array(ratios_ens) / np.array(r0_ens) - 1.0
    order = '>'.join(ELEMENTS[i] for i in np.argsort(Ds_c)[::-1])
    print(f"    {name:28s}: {order:17s} | V/Nb={Ds_c[0]/Ds_c[1]:.3f}, Cr/Ta={Ds_c[3]/Ds_c[2]:.3f} | d(lam2/lam6): id={((ev_id[1]/ev_id[5])/(ev_id0[1]/ev_id0[5])-1):+.1%}, matched={((ev_mat[1]/ev_mat[5])/(ev_mat0[1]/ev_mat0[5])-1):+.1%}, nonideal-ens=[{np.percentile(dspread_ens,5):+.1%}..{np.percentile(dspread_ens,95):+.1%}]")
    if name != 'Baseline (uniform nu*=1THz)':
        assert Ds_c[0] > Ds_c[1] and Ds_c[3] > Ds_c[2]

# 2f. B2 MoTa sublattice asymmetry from Xu et al. 2026 (arXiv:2605.04969 Table S3)
ratio_local_MoTa = np.exp(0.47 / (KB * 3000.0))
ratio_total_MoTa = np.exp(0.97 / (KB * 3000.0))
print(f"\n  B2 MoTa sublattice asymmetry at 3000 K (Xu et al. 2026, arXiv:2605.04969 Table S3):")
print(f"    Local vib+el (-0.47 eV) -> x_Va(Ta)/x_Va(Mo) shift = {ratio_local_MoTa:.2f}x; Full B2 (-0.97 eV) -> {ratio_total_MoTa:.1f}x")

# 2g. Jensen-convexity homologous non-cancellation in eta_Va & eta_D* (BOTH PBE and Exp scales!)
print("\n  Jensen-convexity homologous non-cancellation in eta_xVa, eta_Va, eta_D* (PBE scale | Exp scale):")
for aname, comp, T in [('MoW',        {'Mo':0.5, 'W':0.5}, 2173.0),
                       ('NbMo',       {'Nb':0.5, 'Mo':0.5}, 2000.0),
                       ('CrW',        {'Cr':0.5, 'W':0.5}, 2500.0),
                       ('VW',         {'V':0.5, 'W':0.5}, 2000.0),
                       ('CrMoW',      {'Cr':1/3, 'Mo':1/3, 'W':1/3}, 2500.0),
                       ('VCrNbMoTaW', {e:1/6 for e in ELEMENTS}, 2000.0),
                       ('VCrNbMoTaW', {e:1/6 for e in ELEMENTS}, 2500.0)]:
    out_pair = []
    for tm_key, s_eff in [('Tm_pbe', S_EFF_PBE_MEAN), ('Tm_exp', S_EFF_EXP_MEAN)]:
        Tm_al = sum(f * ELEM[e][tm_key] for e, f in comp.items())
        kT = KB * T
        dGf_al  = -s_eff * KB * T**2 / Tm_al
        dGf_rom = sum(f * (-s_eff * KB * T**2 / ELEM[e][tm_key]) for e, f in comp.items())
        dGm_al  = dGm_ahel_homol(T / Tm_al, Tm_al)
        dGm_rom = sum(f * dGm_ahel_homol(min(T / ELEM[e][tm_key], 1.15), ELEM[e][tm_key]) for e, f in comp.items())
        eta_x = np.exp(-(dGf_al - dGf_rom) / kT)
        eta_m = np.exp(-(dGm_al - dGm_rom) / kT)
        assert eta_x <= 1.0 + 1e-12
        out_pair.append((eta_x, eta_m, eta_x * eta_m))
    p, ex = out_pair
    print(f"    {aname:11s} ({T:4.0f}K): PBE [eta_xVa={p[0]:.3f}, eta_m={p[1]:.3f}, prod={p[2]:.3f}] | Exp [eta_xVa={ex[0]:.3f}, eta_m={ex[1]:.3f}, prod={ex[2]:.3f}]")

# ==============================================================================
# SUITE 3: EFFECT 2 — EXACT 3D BCC 1NN+2NN GREEN'S FUNCTION, SCMF & kMC VALIDATION
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 3: EFFECT 2 — EXACT 3D BCC 1NN+2NN GREEN'S FUNCTION, SCMF & 3D kMC")
print("=" * 78)

N_BZ = 64
q1d = (np.arange(N_BZ) + 0.5) * (2.0 * np.pi / N_BZ) - np.pi
q1, q2, q3 = np.meshgrid(q1d, q1d, q1d, indexing='ij')
OM1 = 2.0 * (4.0 - np.cos(q1) - np.cos(q2) - np.cos(q3) - np.cos(q1+q2+q3))
OM2 = 2.0 * (3.0 - np.cos(q2+q3) - np.cos(q3+q1) - np.cos(q1+q2))
S1 = (2.0 / np.sqrt(8.0)) * (-np.sin(q1) + np.sin(q2) + np.sin(q3) + np.sin(q1+q2+q3))
S2 = (2.0 / np.sqrt(2.0)) * np.sin(q2 + q3)
S11, S12, S22 = S1*S1, S1*S2, S2*S2

def G0_2x2(W1, W2):
    om = W1 * OM1 + W2 * OM2
    return np.array([[np.mean(S11 / om), np.mean(S12 / om)],
                     [np.mean(S12 / om), np.mean(S22 / om)]])

def f0_bcc_1nn2nn(gamma):
    G0 = G0_2x2(1.0, gamma)
    Delta = np.diag([1.0, gamma])
    inv_negW = G0 @ np.linalg.inv(np.eye(2) + Delta @ G0)
    b = np.array([np.sqrt(2.0), np.sqrt(2.0) * gamma])
    return (1.0 + gamma - b @ inv_negW @ b) / (1.0 + gamma)

f0_0   = f0_bcc_1nn2nn(0.0)
f0_1   = f0_bcc_1nn2nn(1.0)
f0_inf = f0_bcc_1nn2nn(1e9)
assert abs(f0_0 - 0.72719414) < 1e-6
assert abs(f0_inf - 0.65310884) < 1e-6
dlnf_dg = (np.log(f0_bcc_1nn2nn(1e-4)) - np.log(f0_0)) / 1e-4
print(f"  Exact 3D BZ Green's function (N={N_BZ}^3):")
print(f"    f0(gamma=0)   = {f0_0:.8f} (exact bcc Montet = 0.72719414)")
print(f"    f0(gamma=0.1) = {f0_bcc_1nn2nn(0.1):.8f}")
print(f"    f0(gamma=1.0) = {f0_1:.8f} (maximum correlation factor)")
print(f"    f0(gamma->inf)= {f0_inf:.8f} (exact sc Montet  = 0.65310884)")
print(f"    Small-gamma slope: D*(gamma)/D*(0) = 1 + {1.0 + dlnf_dg:.4f} * gamma + O(gamma^2)")
print(f"  Note (Reviewer Point 2): Previous 0/754 bound from Fig. S6 of 2311.00633 is WITHDRAWN.")
print(f"  Published DaRUS-4564 Suppl. Fig. 8 (MTP-MD / MTP-TSTI in pure W): 3000K={D_W_MTP_MD[3000]/D_W_MTP_TSTI[3000]:.3f}, 3400K={D_W_MTP_MD[3400]/D_W_MTP_TSTI[3400]:.3f} (consistent with recrossing kappa<1; not a <1% bound on gamma).")

def scmf_1nn2nn_multicomp(x, w1, w2):
    x, w1, w2 = map(lambda a: np.asarray(a, dtype=float), (x, w1, w2))
    if np.all(w2 == 0):
        return manning_c_1nn(x, w1)
    def resid(logW):
        W1, W2 = np.exp(logW)
        G0 = G0_2x2(W1, W2)
        Wb = np.diag([W1, W2])
        H = np.linalg.inv(G0) - Wb
        lhs = sum(xi * np.linalg.solve(H + 2.0*np.diag([wi1, wi2]), 2.0*np.diag([wi1, wi2]))
                  for xi, wi1, wi2 in zip(x, w1, w2))
        rhs = np.linalg.solve(H + 2.0*Wb, 2.0*Wb)
        return np.array([lhs[0,0] - rhs[0,0], lhs[1,1] - rhs[1,1]])
    sol = root(resid, np.log([np.dot(x, w1), np.dot(x, w2)]), tol=1e-12)
    W1, W2 = np.exp(sol.x)
    G0 = G0_2x2(W1, W2)
    Wb = np.diag([W1, W2])
    H = np.linalg.inv(G0) - Wb
    K_wind = H + 2.0 * Wb
    c = len(x)
    Ds = np.zeros(c); U = np.zeros((c, 2))
    for i in range(c):
        Wi = np.diag([w1[i], w2[i]])
        bi = np.sqrt(2.0) * np.array([w1[i], w2[i]])
        Mi_bi = np.linalg.solve(H + 2.0 * Wi, bi)
        Ds[i] = (w1[i] + w2[i]) - np.dot(bi, Mi_bi)
        U[i] = x[i] * Mi_bi
    return np.diag(x * Ds) + U @ K_wind @ U.T, Ds

def kmc_1nn2nn_binary(xA, wA1, wB1, wA2, wB2, Lbox=10, n_blocks=800, steps_per_block=250, seed=7):
    rng = np.random.default_rng(seed)
    M = 2 * Lbox**3
    nbr = np.zeros((M, 14), dtype=np.int32)
    dr  = np.zeros((M, 14, 3), dtype=np.float64)
    def sid(ix, iy, iz, s): return ((ix % Lbox)*Lbox*Lbox + (iy % Lbox)*Lbox + (iz % Lbox))*2 + s
    d1_0 = [(dx,dy,dz) for dx in (-1,0) for dy in (-1,0) for dz in (-1,0)]
    d1_1 = [(dx,dy,dz) for dx in (0,1)  for dy in (0,1)  for dz in (0,1)]
    d2   = [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
    for ix in range(Lbox):
        for iy in range(Lbox):
            for iz in range(Lbox):
                for s in (0, 1):
                    u = sid(ix, iy, iz, s)
                    for k, (dx, dy, dz) in enumerate(d1_0 if s == 0 else d1_1):
                        nbr[u, k] = sid(ix+dx, iy+dy, iz+dz, 1-s)
                        dr[u, k] = (dx+0.5, dy+0.5, dz+0.5) if s == 0 else (dx-0.5, dy-0.5, dz-0.5)
                    for k, (dx, dy, dz) in enumerate(d2):
                        nbr[u, 8+k] = sid(ix+dx, iy+dy, iz+dz, s)
                        dr[u, 8+k] = (float(dx), float(dy), float(dz))
    n_dir = 8 if (wA2 == 0 and wB2 == 0) else 14
    L_sum = np.zeros((2, 2)); L_sq = np.zeros((2, 2))
    occ = (rng.random(M) >= xA).astype(np.int32); vpos = 0; occ[0] = 2
    for blk in range(n_blocks):
        if blk % 40 == 0:
            occ = (rng.random(M) >= xA).astype(np.int32); vpos = 0; occ[0] = 2
        R0x = R0y = R0z = R1x = R1y = R1z = dt_b = 0.0
        for _ in range(steps_per_block):
            nb = nbr[vpos]; rsum = 0.0; rs = [0.0]*n_dir
            for k in range(n_dir):
                sp = occ[nb[k]]
                rk = (wA1 if sp == 0 else wB1) if k < 8 else (wA2 if sp == 0 else wB2)
                rsum += rk; rs[k] = rsum
            dt_b += -np.log(rng.random()) / rsum
            u = rng.random() * rsum; ch = 0
            while ch < n_dir - 1 and rs[ch] < u: ch += 1
            nxt = nb[ch]; sp = occ[nxt]; dx, dy, dz = dr[vpos, ch]
            if sp == 0: R0x -= dx; R0y -= dy; R0z -= dz
            else:       R1x -= dx; R1y -= dy; R1z -= dz
            occ[vpos] = sp; occ[nxt] = 2; vpos = nxt
        L_b = np.array([[R0x*R0x+R0y*R0y+R0z*R0z, R0x*R1x+R0y*R1y+R0z*R1z],
                        [R0x*R1x+R0y*R1y+R0z*R1z, R1x*R1x+R1y*R1y+R1z*R1z]]) / (6.0 * dt_b)
        L_sum += L_b; L_sq += L_b**2
    Lm = L_sum / n_blocks
    se = np.sqrt((L_sq / n_blocks - Lm**2) / n_blocks)
    return Lm, se

print("\n  3D bcc kMC validation of 2-shell 1NN+2NN SCMF (xA=0.5, wA1=5, wB1=1):")
for label, (wA2, wB2) in [('gamma=0 (1NN only)',    (0.0, 0.0)),
                          ('gamma=0.5 (uniform)',   (2.5, 0.5)),
                          ('species-dep (0.5,0.5)', (0.5, 0.5))]:
    L_th, _ = scmf_1nn2nn_multicomp([0.5, 0.5], [5.0, 1.0], [wA2, wB2])
    L_mc, se = kmc_1nn2nn_binary(0.5, 5.0, 1.0, wA2, wB2)
    z_max = np.max(np.abs(L_th - L_mc) / se)
    print(f"    {label:22s}: SCMF=[{L_th[0,0]:.3f},{L_th[0,1]:.3f},{L_th[1,1]:.3f}] vs kMC=[{L_mc[0,0]:.3f}+/-{se[0,0]:.3f},{L_mc[0,1]:.3f}+/-{se[0,1]:.3f},{L_mc[1,1]:.3f}+/-{se[1,1]:.3f}] (max |z|={z_max:.2f})")
    assert z_max < 3.0

# Conditional 6-component VCrNbMoTaW 2NN sensitivity map (ideal, spectrum-matched, and non-ideal ensemble):
L_g0_raw, _ = scmf_1nn2nn_multicomp(x6, w1_2000, np.zeros(6))
L_g0 = L_g0_raw * man_scale
ev_g0_id  = np.sort(np.linalg.eigvals(L_g0 @ Theta_id_2000).real)[::-1]
ev_g0_mat = np.sort(np.linalg.eigvals(L_g0 @ Theta_matched_2000).real)[::-1]
print("\n  CONDITIONAL 6-component VCrNbMoTaW 2NN sensitivity map at 2000 K (uncomputed gamma = w2/w1):")
for g in [0.005, 0.010, 0.050, 0.072, 0.100, 0.250]:
    L_g_raw, _ = scmf_1nn2nn_multicomp(x6, w1_2000, g * w1_2000)
    L_g = L_g_raw * man_scale
    ev_id  = np.sort(np.linalg.eigvals(L_g @ Theta_id_2000).real)[::-1]
    ev_mat = np.sort(np.linalg.eigvals(L_g @ Theta_matched_2000).real)[::-1]
    dlam2_ens = []
    for Th_c in THETA_CHEM_ENSEMBLE[:50]:
        Th_e = np.outer(ones6, ones6) / xVa0_2000 + Th_c
        e0 = np.sort(np.linalg.eigvals(L_g0 @ Th_e).real)[::-1]
        e1 = np.sort(np.linalg.eigvals(L_g  @ Th_e).real)[::-1]
        dlam2_ens.append(e1[1] / e0[1] - 1.0)
    d_drag = (L_g[1,2]/L_g[2,2]) / (L_g0[1,2]/L_g0[2,2]) - 1.0
    print(f"    gamma={g:.3f}: d(lam1)={ev_id[0]/ev_g0_id[0]-1:+.2%} | d(lam2): id={ev_id[1]/ev_g0_id[1]-1:+.2%}, mat={ev_mat[1]/ev_g0_mat[1]-1:+.2%}, ens=[{min(dlam2_ens):+.2%}..{max(dlam2_ens):+.2%}] | d(L_NbTa/L_TaTa)={d_drag:+.2%}")

# ==============================================================================
# SUITE 4: EFFECT 3 — EXACT DIVACANCY VIRIAL FORMULA, f_CM=1 THEOREM & 2-VAC kMC
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 4: EFFECT 3 — EXACT DIVACANCY VIRIAL THEOREM & 2-VACANCY 3D BCC kMC")
print("=" * 78)

def exact_kappa_L_2v(Eb_dict, T, dKRA_2v=0.0):
    kT = KB * T
    J1 = [(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    def eb_of(v):
        d2 = v[0]**2 + v[1]**2 + v[2]**2
        sh = {3:1, 4:2, 8:3, 11:4, 12:5}.get(d2, 0)
        return Eb_dict.get(sh, 0.0), sh
    kap = -1.0
    dZb = -1.0
    for nx in range(-6, 7):
        for ny in range(-6, 7):
            for nz in range(-6, 7):
                if (nx % 2 == ny % 2 == nz % 2) and not (nx == ny == nz == 0):
                    eb_r, sh_r = eb_of((nx, ny, nz))
                    dZb += np.exp(eb_r / kT) - 1.0
                    s = 0.0
                    for d in J1:
                        rp = (nx + d[0], ny + d[1], nz + d[2])
                        if rp != (0, 0, 0):
                            eb_rp, sh_rp = eb_of(rp)
                            dk = dKRA_2v if (sh_r in (1,2,4) and sh_rp in (1,2,4)) else 0.0
                            s += np.exp((-dk + 0.5*(eb_r + eb_rp)) / kT)
                    kap += (s / 8.0) - 1.0
    return kap, dZb

# 4a. Ideal hard-core limit
kap_hc, dZb_hc = exact_kappa_L_2v({}, 2000.0)
assert abs(kap_hc + 2.0) < 1e-12 and abs(dZb_hc + 1.0) < 1e-12
print(f"  Exact ideal hard-core lattice gas limit: kappa_L = {kap_hc:.6f}, dZb = {dZb_hc:.6f}")

# 4b. Exact f_CM = 1 symmetry theorem on 38-state bcc (1NN+2NN+4NN) graph (Ta at 2850 K)
J1 = [(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
states_38 = [(x,y,z) for x in range(-4,5) for y in range(-4,5) for z in range(-4,5)
             if (x%2 == y%2 == z%2) and (x*x+y*y+z*z in (3, 4, 11))]
assert len(states_38) == 38
bx_38 = np.zeros(38)
for i, r in enumerate(states_38):
    sh_i = {3:1, 4:2, 11:4}[r[0]**2+r[1]**2+r[2]**2]
    for d in J1:
        for sign in (+1, -1):
            rp = (r[0]+sign*d[0], r[1]+sign*d[1], r[2]+sign*d[2])
            if rp in states_38:
                sh_j = {3:1, 4:2, 11:4}[rp[0]**2+rp[1]**2+rp[2]**2]
                rate = np.exp(-0.5*(ELEM['Ta']['Eb'][sh_i] - ELEM['Ta']['Eb'][sh_j])/(KB*2850.0))
                bx_38[i] += rate * (d[0]/4.0)
assert np.max(np.abs(bx_38)) < 1e-14
print(f"  Exact f_CM = 1 symmetry theorem on 38-state bcc graph: max|b_CM| = {np.max(np.abs(bx_38)):.2e}")

# 4c. Exact Theta^chem-independence check for mean-field divacancy shift (lambda_1 & lambda_{2..6}):
kap_test, dZb_test, x1v_test = 60.0, 50.0, 1e-4
for tname, Th_c in [('Ideal Theta', np.diag(np.full(6, 6.0))),
                    ('Spectrum-matched non-ideal Theta', Theta_chem_matched)]:
    L_0 = L2000_SIM_LEE * (x1v_test / (1.0 / 2000.0))
    L_2v = L_0 * (1.0 + kap_test * x1v_test)
    Th0  = np.outer(ones6, ones6) / x1v_test + Th_c
    Th2v = np.outer(ones6, ones6) / (x1v_test * (1.0 + 2.0 * dZb_test * x1v_test)) + Th_c
    ev0  = np.sort(np.linalg.eigvals(L_0  @ Th0).real)[::-1]
    ev2v = np.sort(np.linalg.eigvals(L_2v @ Th2v).real)[::-1]
    pred_l1 = (1.0 + kap_test * x1v_test) / (1.0 + 2.0 * dZb_test * x1v_test)
    pred_lc = 1.0 + kap_test * x1v_test
    assert abs((ev2v[0] / ev0[0]) / pred_l1 - 1.0) < 1e-4
    assert np.max(np.abs((ev2v[1:] / ev0[1:]) / pred_lc - 1.0)) < 1e-4
print("  Exact Theta^chem-independence of mean-field divacancy shifts verified (< 1e-4) on ideal & matched Theta.")

# 4d. Direct 2-vacancy interacting 3D bcc kMC check at CORRECTED 0.95 * Tm_PBE: Ta (2850 K) & W (3182 K)
def kmc_2vac_check(Eb_dict, T, Lbox=6, n_blocks=350, steps_per_block=250, seed=123):
    rng = np.random.default_rng(seed)
    M = 2 * Lbox**3
    nbr = np.zeros((M, 8), dtype=np.int32)
    dr  = np.zeros((M, 8, 3), dtype=np.float64)
    pos = np.zeros((M, 3), dtype=np.float64)
    def sid(ix, iy, iz, s): return ((ix % Lbox)*Lbox*Lbox + (iy % Lbox)*Lbox + (iz % Lbox))*2 + s
    d1_0 = [(dx,dy,dz) for dx in (-1,0) for dy in (-1,0) for dz in (-1,0)]
    d1_1 = [(dx,dy,dz) for dx in (0,1)  for dy in (0,1)  for dz in (0,1)]
    for ix in range(Lbox):
        for iy in range(Lbox):
            for iz in range(Lbox):
                for s in (0, 1):
                    u = sid(ix, iy, iz, s); pos[u] = (ix+0.5*s, iy+0.5*s, iz+0.5*s)
                    for k, (dx, dy, dz) in enumerate(d1_0 if s == 0 else d1_1):
                        nbr[u, k] = sid(ix+dx, iy+dy, iz+dz, 1-s)
                        dr[u, k]  = (dx+0.5, dy+0.5, dz+0.5) if s == 0 else (dx-0.5, dy-0.5, dz-0.5)
    kT = KB * T
    Eb_mat = np.zeros((M, M))
    for i in range(M):
        diff = pos - pos[i]; diff -= Lbox * np.round(diff / Lbox)
        d2 = np.rint(4.0 * np.sum(diff*diff, axis=1)).astype(np.int32)
        for sh, val in [(3,1), (4,2), (8,3), (11,4), (12,5)]:
            Eb_mat[i, d2 == sh] = Eb_dict.get(val, 0.0)
    zs = {1:8, 2:6, 3:12, 4:24, 5:8}
    dZb = sum(zs[k] * (np.exp(Eb_dict.get(k, 0.0)/kT) - 1.0) for k in zs) - 1.0
    Z2_rat = 1.0 + dZb / M
    p_init = np.exp(Eb_mat[0, 1:] / kT); p_init /= np.sum(p_init)
    def step(v1, v2):
        ec = Eb_mat[v1, v2]; rs = np.zeros(16)
        for k in range(8):
            nv1 = nbr[v1, k]
            if nv1 != v2: rs[k]   = np.exp(-0.5*(ec - Eb_mat[nv1, v2])/kT)
            nv2 = nbr[v2, k]
            if nv2 != v1: rs[8+k] = np.exp(-0.5*(ec - Eb_mat[v1, nv2])/kT)
        rsum = np.sum(rs); dt = -np.log(rng.random()) / rsum
        ch = min(15, int(np.searchsorted(np.cumsum(rs), rng.random()*rsum)))
        if ch < 8: return nbr[v1, ch], v2, dt, dr[v1, ch]
        else:      return v1, nbr[v2, ch-8], dt, dr[v2, ch-8]
    eta2s = []
    v1, v2 = 0, 1 + int(rng.choice(M-1, p=p_init))
    for blk in range(n_blocks):
        if blk % 50 == 0:
            v1, v2 = 0, 1 + int(rng.choice(M-1, p=p_init))
            for _ in range(100): v1, v2, _, _ = step(v1, v2)
        Rt = np.zeros(3); dtb = 0.0
        for _ in range(steps_per_block):
            v1, v2, dt, dv = step(v1, v2); Rt += dv; dtb += dt
        eta2s.append(np.dot(Rt, Rt) / (12.0 * dtb))
    e_m = np.mean(eta2s); e_se = np.std(eta2s) / np.sqrt(n_blocks)
    return M * (Z2_rat * e_m - 1.0), M * Z2_rat * e_se

for el, T in [('Ta', 0.95 * ELEM['Ta']['Tm_pbe']), ('W', 0.95 * ELEM['W']['Tm_pbe'])]:
    kap_ex, _ = exact_kappa_L_2v(ELEM[el]['Eb'], T)
    kap_mc, se_mc = kmc_2vac_check(ELEM[el]['Eb'], T)
    z = abs(kap_ex - kap_mc) / se_mc
    print(f"  2-vac 3D bcc kMC check ({el} at {T:.0f}K = 0.95*Tm_PBE): exact kappa_L = {kap_ex:+.2f} vs kMC = {kap_mc:+.2f} +/- {se_mc:.2f} (|z|={z:.2f})")
    assert z < 2.5

# 4e. Full divacancy table at tau = 0.95 on BOTH consistent PBE-Tm AND consistent Exp-Tm scales!
ALLOYS_2V = [
    ('V',          {'V': 1.0}),
    ('Nb',         {'Nb': 1.0}),
    ('Ta',         {'Ta': 1.0}),
    ('Mo',         {'Mo': 1.0}),
    ('W',          {'W': 1.0}),
    ('VNbTa',      {'V': 1/3, 'Nb': 1/3, 'Ta': 1/3}),
    ('MoW',        {'Mo': 0.5, 'W': 0.5}),
    ('CrMoW',      {'Cr': 1/3, 'Mo': 1/3, 'W': 1/3}),
    ('MoTa',       {'Mo': 0.5, 'Ta': 0.5}),
    ('VCrNbMoTaW', {e: 1/6 for e in ELEMENTS}),
]

for scale_name, tm_key, s_eff_def in [
    ("CONSISTENT PBE-Tm SCALE (PRIMARY)", 'Tm_pbe', S_EFF_PBE_MEAN),
    ("CONSISTENT EXP-Tm SCALE (SENSITIVITY)", 'Tm_exp', S_EFF_EXP_MEAN),
]:
    print(f"\n  Divacancy corrections at tau = 0.95 — {scale_name}:")
    print("  System      | T(K) | x1v_anh  | kappa_mean | dL/L(0K) | dL/L(anh) | d(lam1)/lam1 | dL/L(het-Jensen) | Synergy")
    for aname, comp in ALLOYS_2V:
        Tm_al  = sum(f * ELEM[e][tm_key] for e, f in comp.items())
        Ef0_al = sum(f * ELEM[e]['Ef0'] for e, f in comp.items())
        T = 0.95 * Tm_al; kT = KB * T
        # Use exact DaRUS-3339 c_f for pure V, Ta, Mo, W (and DaRUS-4564 for W note), homologous s_eff for Nb/Cr/alloys:
        if aname in DARUS_3339:
            dGf_th = -DARUS_3339[aname]['c_f'] * (T**2)
        else:
            dGf_th = -s_eff_def * KB * (T**2) / Tm_al
        x1_0K  = (LEE_BASE['pref_xVa_base'] * np.exp(-LEE_BASE['Ef_eff_base']/kT)) if aname == 'VCrNbMoTaW' else np.exp(-Ef0_al/kT)
        x1_anh = x1_0K * np.exp(-dGf_th / kT)
        Eb_mean = {sh: sum(f * ELEM[e]['Eb'][sh] for e, f in comp.items()) for sh in (1,2,3,4,5)}
        kap_m, dZb_m = exact_kappa_L_2v(Eb_mean, T)
        kap_h = sum(f * exact_kappa_L_2v(ELEM[e]['Eb'], T)[0] for e, f in comp.items())
        print(f"  {aname:11s} | {T:4.0f} | {x1_anh:.2e} | {kap_m:+10.2f} | {kap_m*x1_0K:+8.3%} | {kap_m*x1_anh:+9.3%} | {(kap_m-2*dZb_m)*x1_anh:+12.3%} | {kap_h*x1_anh:+16.3%} | {x1_anh/x1_0K:6.1f}x")
        if aname in ('Mo', 'W', 'MoW', 'CrMoW'):
            assert kap_m < 0.0
        if aname in ('V', 'Nb', 'Ta', 'VNbTa'):
            assert kap_m > 0.0 and (kap_m - 2.0 * dZb_m) < 0.0

# Also report pure W divacancy using Zhang DaRUS-4564 8-pt G_f(3182 K) & Cr Eb sensitivity on CrMoW/VCrNbMoTaW:
T_W95 = 0.95 * TM_W_PBE
dGf_W95_Z = float(np.interp(T_W95, TZ_W, GF_W_FULL - GF_W_FULL[0]))
x1_W95_Z = np.exp(-(GF_W_FULL[0] + dGf_W95_Z) / (KB * T_W95))
kap_W95, dZb_W95 = exact_kappa_L_2v(ELEM['W']['Eb'], T_W95)
print(f"\n  Pure W sensitivity using Zhang DaRUS-4564 8-pt G_f({T_W95:.0f}K): x1v={x1_W95_Z:.2e}, dL/L={kap_W95*x1_W95_Z:+.3%}, d(lam1)/lam1={(kap_W95-2*dZb_W95)*x1_W95_Z:+.3%}")

print("  Cr Eb sensitivity on CrMoW & VCrNbMoTaW at 0.95*Tm_PBE (since Cr 1-5NN Eb is uncomputed):")
for cr_lbl, eb_cr in [('Mo-like', EB_MO), ('W-like', EB_W), ('Zero-binding', {1:0,2:0,3:0,4:0,5:0})]:
    for aname, comp in [('CrMoW', {'Cr':1/3,'Mo':1/3,'W':1/3}), ('VCrNbMoTaW', {e:1/6 for e in ELEMENTS})]:
        Tm_al = sum(f * ELEM[e]['Tm_pbe'] for e, f in comp.items())
        Ef0_al = sum(f * ELEM[e]['Ef0'] for e, f in comp.items())
        T = 0.95 * Tm_al; kT = KB * T
        dGf_th = -S_EFF_PBE_MEAN * KB * (T**2) / Tm_al
        x1_0K = (LEE_BASE['pref_xVa_base'] * np.exp(-LEE_BASE['Ef_eff_base']/kT)) if aname == 'VCrNbMoTaW' else np.exp(-Ef0_al/kT)
        x1_anh = x1_0K * np.exp(-dGf_th / kT)
        Eb_m = {sh: sum(f * (eb_cr[sh] if e == 'Cr' else ELEM[e]['Eb'][sh]) for e, f in comp.items()) for sh in (1,2,3,4,5)}
        km, dz = exact_kappa_L_2v(Eb_m, T)
        print(f"    Cr={cr_lbl:12s} | {aname:11s}: kappa_m={km:+7.2f}, dL/L={km*x1_anh:+.3%}, d(lam1)/lam1={(km-2*dz)*x1_anh:+.3%}")

# ==============================================================================
# SUITE 5: EFFECT 4 — EXACT RING-EXCHANGE NULL-VECTOR THEOREM & THRESHOLDS
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 5: EFFECT 4 — EXACT RING-EXCHANGE NULL-VECTOR THEOREM & THRESHOLDS")
print("=" * 78)

# 5a. Exact 4-atom bcc Zener ring geometry
r_ring = np.array([[0.5, 0.5, 0.5], [0.5, -0.5, -0.5], [-0.5, 0.5, -0.5], [-0.5, -0.5, 0.5]])
assert np.linalg.norm(np.sum(r_ring, axis=0)) < 1e-15
dots = r_ring @ r_ring.T
assert np.allclose(np.diag(dots), 0.75) and np.allclose(dots - np.diag(np.diag(dots)), -0.25 * (1 - np.eye(4)))
print("  Exact 4-atom bcc Zener ring verified: sum(dr_k)=0, |dr_k|^2=3/4 a^2, dr_k.dr_l=-1/4 a^2 (k!=l).")

# 5b. Exact null-vector theorem on ACTUAL 6x6 2603.24228 matrix at EXACT x_Va^(0) = 5.520e-8
# Tested on Ideal Theta, Spectrum-matched non-ideal Theta, AND 200-sample non-ideal rotation ensemble!
M_ring = np.diag(x6) - np.outer(x6, x6)
assert np.max(np.abs(M_ring @ ones6)) < 1e-15

for tname, Th in [('Ideal Theta (exact xVa)',    Theta_id_2000),
                  ('Spectrum-matched non-ideal', Theta_matched_2000)]:
    ev0 = np.sort(np.linalg.eigvals(L_eq0_2000 @ Th).real)[::-1]
    D_ring = 1.0 * ev0[1]  # 100% of largest chemical eigenvalue lambda_2
    L_tot = L_eq0_2000 + D_ring * M_ring
    ev1 = np.sort(np.linalg.eigvals(L_tot @ Th).real)[::-1]
    rel_d1 = abs(ev1[0] - ev0[0]) / ev0[0]
    D_flip = 36.0 * L_eq0_2000[1, 2]
    print(f"  [{tname:26s}] D_ring=lam2: |d(lam1)/lam1|={rel_d1:.3e} (O(xVa^2)), d(lam2)/lam2={ev1[1]/ev0[1]-1:+.1%}, d(lam6)/lam6={ev1[5]/ev0[5]-1:+.1%}, L_NbTa flip at D_ring/lam2={D_flip/ev0[1]:.3f}")
    assert rel_d1 < 1e-12
    assert L_eq0_2000[1, 2] > 0 and L_tot[1, 2] < 0

max_d1_ens = 0.0
dlam2_ring_ens = []
for Th_c in THETA_CHEM_ENSEMBLE:
    Th_e = np.outer(ones6, ones6) / xVa0_2000 + Th_c
    ev0 = np.sort(np.linalg.eigvals(L_eq0_2000 @ Th_e).real)[::-1]
    ev1 = np.sort(np.linalg.eigvals((L_eq0_2000 + ev0[1] * M_ring) @ Th_e).real)[::-1]
    max_d1_ens = max(max_d1_ens, abs(ev1[0] - ev0[0]) / ev0[0])
    dlam2_ring_ens.append(ev1[1] / ev0[1] - 1.0)
assert max_d1_ens < 1e-12
print(f"  [200-sample non-ideal ens  ] D_ring=lam2: max |d(lam1)/lam1|={max_d1_ens:.3e}, d(lam2)/lam2=[{min(dlam2_ring_ens):+.1%}..{max(dlam2_ring_ens):+.1%}]")

# 5c. CONDITIONAL 10% competition threshold E_ring*(10%) at T = 0.95 * Tm_PBE
# Compared transparently against DFT E_FP and Fransson & Erhart (2020) empirical MD E_A (no uncomputed DFT ring barrier claimed!)
print("\n  CONDITIONAL ring-exchange 10% competition threshold E_ring*(10%) at T = 0.95 * Tm_PBE:")
print("  System      | T(K) | Q_1v(eV) | E*(1e14) | E*(1e15) | E_FP(DFT) | E_A(FE20 MD) | Margin vs E_FP")
for name in ELEMENTS + ['VCrNbMoTaW', 'VNbTa', 'CrMoW']:
    if name in ELEM:
        d = ELEM[name]; Tm, Ef0, Em0, Ef_sia, nu_q, c_f, ea_md = d['Tm_pbe'], d['Ef0'], d['Em0'], d['Ef_sia'], d['nu_qh_THz'], d['c_f'], d['E_A_md']
    elif name == 'VCrNbMoTaW':
        Tm, Ef0, Em0 = TM_SENARY_PBE, LEE_BASE['Ef_eff_base'], LEE_BASE['Q_lam1_base']
        Ef_sia = float(np.mean([ELEM[e]['Ef_sia'] for e in ELEMENTS]))
        nu_q, c_f, ea_md = NU_QH_SENARY, S_EFF_PBE_MEAN * KB / Tm, None
    elif name == 'VNbTa':
        Tm = float(np.mean([ELEM[e]['Tm_pbe'] for e in ['V','Nb','Ta']]))
        Ef0 = float(np.mean([ELEM[e]['Ef0'] for e in ['V','Nb','Ta']]))
        Em0 = float(np.mean([ELEM[e]['Em0'] for e in ['V','Nb','Ta']]))
        Ef_sia = float(np.mean([ELEM[e]['Ef_sia'] for e in ['V','Nb','Ta']]))
        nu_q = float(np.exp(np.mean([np.log(ELEM[e]['nu_qh_THz']) for e in ['V','Nb','Ta']])))
        c_f, ea_md = S_EFF_PBE_MEAN * KB / Tm, None
    else:
        Tm = float(np.mean([ELEM[e]['Tm_pbe'] for e in ['Cr','Mo','W']]))
        Ef0 = float(np.mean([ELEM[e]['Ef0'] for e in ['Cr','Mo','W']]))
        Em0 = float(np.mean([ELEM[e]['Em0'] for e in ['Cr','Mo','W']]))
        Ef_sia = float(np.mean([ELEM[e]['Ef_sia'] for e in ['Cr','Mo','W']]))
        nu_q = float(np.exp(np.mean([np.log(ELEM[e]['nu_qh_THz']) for e in ['Cr','Mo','W']])))
        c_f, ea_md = S_EFF_PBE_MEAN * KB / Tm, None
    T = 0.95 * Tm; kT = KB * T
    Gf_full = Ef0 - c_f * (T**2)
    dGm_ahel = dGm_ahel_homol(0.95, Tm)
    nu_eff = nu_q * 1e12 * np.exp(-dGm_ahel / kT)
    Q_1v = Gf_full + Em0
    E14 = Q_1v + kT * np.log(10.0 * (0.5e14) / (F0_BCC * nu_eff))
    E15 = Q_1v + kT * np.log(10.0 * (0.5e15) / (F0_BCC * nu_eff))
    E_FP = Ef_sia + Ef0
    ea_str = f"{ea_md:5.2f} eV" if ea_md is not None else "    n/a "
    print(f"  {name:11s} | {T:4.0f} |   {Q_1v:5.3f}  |   {E14:5.3f}  |   {E15:5.3f}  |   {E_FP:5.2f}   |   {ea_str:8s}   | {E_FP-E15:+.2f}..{E_FP-E14:+.2f} eV")

elapsed = time.perf_counter() - t0_start
print("\n" + "=" * 78)
print(f"ALL 5 VERIFICATION SUITES PASSED SUCCESSFULLY IN {elapsed:.2f} s!")
print("=" * 78)
