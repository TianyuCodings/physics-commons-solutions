#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-1245:
  Non-nearest-neighbor hops, ring exchanges, and anharmonicity in
  multicomponent bcc alloy diffusion (V-Cr-Nb-Mo-Ta-W system).

Uses ONLY Python standard library, numpy, and scipy (offline, < 30 s).
Reproduces every analytical identity, kMC validation, numerical table,
and uncertainty range reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy.optimize import root

t0_start = time.perf_counter()

# Physical constants (CODATA 2018)
KB = 8.617333262e-5       # eV / K
H_EVS = 4.135667696e-15   # eV * s
ELEMENTS = ['V', 'Nb', 'Ta', 'Cr', 'Mo', 'W']

# ==============================================================================
# 0. HARD-CODED PRIMARY AB-INITIO & BASELINE DATA FROM OPENED SOURCES
# ==============================================================================
# Baseline 2603.24228 (Lee & Natarajan 2026) Fig. 2b: exact 6x6 L_sim at 2000 K
# Order: V, Nb, Ta, Cr, Mo, W; units: 1e-12 cm^2/s at x_Va_sim = 1/2000.
L2000_SIM_LEE = np.array([
    [102.54,   2.23,  -0.46,  -5.91,  -2.40,  -2.06],
    [  2.23, 143.56,  17.32,   1.82,   9.18,   4.61],
    [ -0.46,  17.32,  99.72,   0.19,   7.80,   3.04],
    [ -5.91,   1.82,   0.19,  62.56,  -2.82,  -1.76],
    [ -2.40,   9.18,   7.80,  -2.82,  50.69,   1.21],
    [ -2.06,   4.61,   3.04,  -1.76,   1.21,  20.20],
], dtype=float) * 1e-12

# Baseline 2603.24228 Fig. 3 (extracted from vector PDF) at 2000 K and 2989.69 K:
LEE_FIG3 = {
    'T_2000': 2000.0,
    'T_2990': 2989.69,
    'lambda1': (1.0866e-6, 1.4205e-5),
    'lambda2': (8.6717e-14, 1.6334e-10),
    'lambda6': (1.2424e-14, 3.9685e-11),
    'Dstar_Va': (1.1410e-6, 1.4141e-5),
    'Dstar_2000': {'V': 6.7733e-14, 'Nb': 7.2758e-14, 'Ta': 5.4031e-14,
                   'Cr': 3.9601e-14, 'Mo': 2.8966e-14, 'W': 1.1971e-14},
    'Dstar_2990': {'V': 1.3454e-10, 'Nb': 1.6379e-10, 'Ta': 1.3044e-10,
                   'Cr': 8.4182e-11, 'Mo': 7.1994e-11, 'W': 3.6581e-11},
    # Arrhenius fits across all 13 temperatures (2000..2990 K):
    'Q_base_mean': 4.045,   # eV (mean of 6 elemental tracer Q's: 3.955..4.178 eV)
    'Ef_eff_base': 2.7164,  # eV (from <D*_i>/D*_Va slope; prefactor 0.396)
    'pref_xVa_base': 0.396,
    # Mo-W SI Fig. S8 at 2173 K (raw kMC vs empirical correction vs experiment):
    'MoW_2173_kMC_x0': 7.955e-16,
    'MoW_2173_kMC_x1': 3.893e-14,
    'MoW_2173_corr_x0': 5.485e-13,
    'MoW_2173_expt_x0': 6.4e-13,   # Erley & Wagner (1974)
    'MoW_2173_expt_x1': 1.8e-11,   # Neumann & Tuijn (2008)
}

# Primary ab-initio pure-element database:
# - Forslund et al., PRB 107, 174309 (2023) [doi:10.18419/DARUS-3339]:
#     exact 1-K PBE+MTP+el G_f(T) = Ef0 - c_forslund * T^2 and a(T) for V, Ta, Mo, W
# - Jung et al., npj Comput. Mater. 9, 3 (2023) [arXiv:2212.10385, doi:10.18419/DARUS-3239]: Nb a(T)
# - Byggmastar et al., PRM 4, 093802 (2020) [arXiv:2006.14365] & arXiv:2603.04147:
#     DFT 1NN-5NN divacancy Eb, Em (Ma & Dudarev 2019), Ef_SIA, B0, C44, Tm_exp
# - Fattahpour et al. (2022) [arXiv:2112.10866]: Cr a0, TDEP Delta S_f = 2.25 kB
# - Zhang, Divinski, Grabowski, Nat. Commun. 16, 394 (2025) [arXiv:2311.00633]: W TSTI to 3400 K
S_EFF_FORSLUND_MEAN = 4.2044   # (c * Tm / kB) mean across V(4.2102), Ta(4.2300), Mo(4.0326), W(4.3450)
S_EFF_FORSLUND_STD  = 0.1120

ELEM = {
    'V':  dict(grp=5, Tm_exp=2183.0, Tm_pbe=2339.0, a0=3.0018, Ef0=2.4188, Em0=0.650, Ef_sia=2.41,
               mass=50.942, B0=187.0, C44=22.0, c_f=1.551120e-7, eps_Tm=0.02453,
               Eb={1: +0.211, 2: +0.424, 3: -0.079, 4: +0.242, 5: -0.036}),
    'Nb': dict(grp=5, Tm_exp=2750.0, Tm_pbe=2750.0, a0=3.3195, Ef0=2.7700, Em0=0.650, Ef_sia=3.95,
               mass=92.906, B0=175.0, C44=11.0, c_f=S_EFF_FORSLUND_MEAN*KB/2750.0, eps_Tm=0.02847,
               Eb={1: +0.328, 2: +0.490, 3: +0.014, 4: +0.172, 5: +0.013}),
    'Ta': dict(grp=5, Tm_exp=3290.0, Tm_pbe=3525.0, a0=3.3220, Ef0=2.9120, Em0=0.760, Ef_sia=4.77,
               mass=180.948, B0=200.0, C44=77.0, c_f=1.034080e-7, eps_Tm=0.03149,
               Eb={1: +0.272, 2: +0.498, 3: -0.007, 4: +0.297, 5: +0.053}),
    'Cr': dict(grp=6, Tm_exp=2180.0, Tm_pbe=2180.0, a0=2.8400, Ef0=2.8800, Em0=1.110, Ef_sia=6.07,
               mass=51.996, B0=257.0, C44=102.0, c_f=S_EFF_FORSLUND_MEAN*KB/2180.0, eps_Tm=0.02400,
               Eb={1: -0.050, 2: -0.250, 3: -0.080, 4: -0.050, 5: -0.100}),
    'Mo': dict(grp=6, Tm_exp=2896.0, Tm_pbe=3102.0, a0=3.1624, Ef0=2.8361, Em0=1.210, Ef_sia=7.40,
               mass=95.950, B0=255.0, C44=100.0, c_f=1.120253e-7, eps_Tm=0.02707,
               Eb={1: +0.024, 2: -0.192, 3: -0.055, 4: +0.031, 5: -0.180}),
    'W':  dict(grp=6, Tm_exp=3687.0, Tm_pbe=3349.0, a0=3.1723, Ef0=3.3237, Em0=1.655, Ef_sia=10.25,
               mass=183.840, B0=299.0, C44=147.0, c_f=9.479066e-8, eps_Tm=0.02229,
               Eb={1: -0.074, 2: -0.410, 3: -0.136, 4: -0.098, 5: -0.158}),
}

# Zhang et al. (2025) [arXiv:2311.00633] exact W TSTI Gibbs energies (eV) & lattice constant (A)
TZ_W      = np.array([0., 600., 1200., 1700., 2100., 2500., 3000., 3400.])
TM_W_Z    = 3349.0
TAU_W     = TZ_W / TM_W_Z
AW_Z      = np.array([3.1723, 3.1795, 3.1890, 3.1980, 3.2062, 3.2157, 3.2297, 3.2430])
GF_W_QH   = np.array([3.3332, 3.2930, 3.2534, 3.2211, 3.1966, 3.1741, 3.1511, 3.1388])
GF_W_QHAH = np.array([3.3237, 3.2371, 3.1311, 3.0273, 2.9309, 2.8719, 2.6772, 2.4622])
GF_W_FULL = np.array([3.3237, 3.2049, 3.0977, 2.9877, 2.8603, 2.7491, 2.4303, 2.1121])
GM_W_QH   = np.array([1.6551, 1.6466, 1.6896, 1.7431, 1.7898, 1.8489, 1.9366, 2.0116])
GM_W_QHAH = np.array([1.6549, 1.6253, 1.6802, 1.7382, 1.7896, 1.7966, 1.8186, 1.7724])
GM_W_FULL = np.array([1.6549, 1.6286, 1.6746, 1.7074, 1.7291, 1.7427, 1.7024, 1.6261])

# Smooth 2-parameter (tau^2, tau^3) polynomial fit to Zhang 2025 explicit (ah+el) migration shift:
DGM_AH_W   = GM_W_QHAH - GM_W_QH
DGM_AHEL_W = GM_W_FULL - GM_W_QH
X_T23 = np.column_stack([TAU_W**2, TAU_W**3])
C2_AHEL, _, _, _ = np.linalg.lstsq(X_T23, DGM_AHEL_W, rcond=None)
C2_AH,   _, _, _ = np.linalg.lstsq(X_T23, DGM_AH_W,   rcond=None)

# Harmonic Vineyard attempt frequency of W from Zhang 2025 qh curve:
nu_qh_W_pts = ((KB * TZ_W[3:]) / H_EVS / 1e12) * np.exp(-(GM_W_QH[3:] - GM_W_QH[0]) / (KB * TZ_W[3:]))
NU_QH_W = float(np.mean(nu_qh_W_pts))  # ~20.6 THz
ref_debye = np.sqrt(ELEM['W']['B0'] * ELEM['W']['a0'] / ELEM['W']['mass'])
for el, d in ELEM.items():
    d['nu_qh_THz'] = NU_QH_W * np.sqrt(d['B0'] * d['a0'] / d['mass']) / ref_debye

# ==============================================================================
# SUITE 1: BASELINE REPRODUCTION & 2603.24228 SI EQ. (S10) ERRATUM CHECK
# ==============================================================================
print("=" * 78)
print("SUITE 1: BASELINE 2603.24228 REPRODUCTION & SI EQ. (S10) ERRATUM")
print("=" * 78)

# 1a. Exact sum check on L2000_sim vs lambda1(2000 K)
lam1_from_L = 2000.0 * np.sum(L2000_SIM_LEE)
assert abs(lam1_from_L / LEE_FIG3['lambda1'][0] - 1.0) < 2e-4
print(f"  2000 * sum(L_sim(2000K)) = {lam1_from_L:.5e} cm^2/s vs Fig.3a lambda_1 = {LEE_FIG3['lambda1'][0]:.5e} cm^2/s (MATCH!)")

# 1b. Check Zhang 2025 W qh Vineyard constancy
assert np.std(nu_qh_W_pts) / np.mean(nu_qh_W_pts) < 0.04
print(f"  Zhang 2025 W harmonic Vineyard nu_qh(1700..3400K) = {NU_QH_W:.2f} +/- {np.std(nu_qh_W_pts):.2f} THz")

# 1c. Check Forslund 2023 homologous universality across V, Ta, Mo, W
s_vals = [ELEM[e]['c_f'] * (3950.0 if e == 'W' else ELEM[e]['Tm_pbe']) / KB for e in ['V', 'Ta', 'Mo', 'W']]
assert abs(np.mean(s_vals) - S_EFF_FORSLUND_MEAN) < 1e-3
print(f"  Forslund 2023 S_eff(Tm) = c*Tm/kB across [V, Ta, Mo, W]: {[round(v,3) for v in s_vals]} (mean {np.mean(s_vals):.3f} +/- {np.std(s_vals):.3f} kB)")

# 1d. Check Cr TDEP Delta S_f = 2.25 kB (arXiv:2112.10866) at T ~ 1200 K (tau=0.55)
S_Cr_pred = S_EFF_FORSLUND_MEAN * (1200.0 / 2180.0)
assert abs(S_Cr_pred - 2.25) < 0.10
print(f"  Cross-check Cr TDEP (2112.10866): homologous S_eff(1200K) = {S_Cr_pred:.2f} kB vs TDEP 2.25 kB")

# 1e. Erratum check on 2603.24228 SI Eq. (S9-S10) vs true Moleko-Allnatt/Manning
F0_BCC = 0.72719414
def binary_MA_formula(xA, wA, wB, F_param):
    xB = 1.0 - xA
    term = 0.5 * (F_param + 2.0) * (xA * wA + xB * wB) - wA - wB
    Lam = term + 2.0 * (xA * wB + xB * wA) + np.sqrt(term**2 + 2.0 * F_param * wA * wB)
    return np.array([[xA * wA * (1.0 - 2.0 * xB * wA / Lam), 2.0 * wA * wB * xA * xB / Lam],
                     [2.0 * wA * wB * xA * xB / Lam, xB * wB * (1.0 - 2.0 * xA * wB / Lam)]])

L_SI_typo = binary_MA_formula(0.5, 5.0, 1.0, F0_BCC / (1.0 - F0_BCC))
L_MA_true = binary_MA_formula(0.5, 5.0, 1.0, 2.0 * F0_BCC / (1.0 - F0_BCC))
print(f"  2603.24228 SI Eq.(S10) literal (F=f0/(1-f0)): LAA={L_SI_typo[0,0]:.4f}, LAB={L_SI_typo[0,1]:.4f}, LBB={L_SI_typo[1,1]:.4f}")
print(f"  Corrected M0=2*f0/(1-f0) (=Manning exact)   : LAA={L_MA_true[0,0]:.4f}, LAB={L_MA_true[0,1]:.4f}, LBB={L_MA_true[1,1]:.4f}")
assert abs(L_SI_typo[0, 0] / L_MA_true[0, 0] - 1.0) > 0.20   # -20.8% error!
assert abs(L_SI_typo[0, 1] / L_MA_true[0, 1] - 1.0) > 0.60   # +61.9% error!

# ==============================================================================
# SUITE 2: EFFECT 1 — VIBRATIONAL, ANHARMONIC, ELECTRONIC & THERMAL EXPANSION
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 2: EFFECT 1 — ZERO-FREE-PARAM Mo-W BENCHMARK, VCrNbMoTaW, NON-CANCELLATION")
print("=" * 78)

# 2a. Zero-free-parameter Mo-W benchmark at 2173 K (vs 2603.24228 SI Fig. S8!)
T_bw = 2173.0
kT_bw = KB * T_bw
dGf_W_2173 = np.interp(T_bw, TZ_W, GF_W_FULL - GF_W_FULL[0])
dGm_W_2173 = np.interp(T_bw, TZ_W, GM_W_FULL - GM_W_FULL[0])
aW_rat_2173 = np.interp(T_bw, TZ_W, AW_Z / AW_Z[0])
R_W_2173 = (aW_rat_2173**2) * ((kT_bw / H_EVS) / 1e12) * np.exp(-(dGf_W_2173 + dGm_W_2173) / kT_bw)
D_Mo_in_W_pred = LEE_FIG3['MoW_2173_kMC_x0'] * R_W_2173

dGf_Mo_2173 = -ELEM['Mo']['c_f'] * (T_bw**2)
tau_Mo_2173 = T_bw / ELEM['Mo']['Tm_pbe']
eps_Mo_2173 = ELEM['Mo']['eps_Tm'] * (0.72 * tau_Mo_2173 + 0.28 * tau_Mo_2173**2)
dGm_ahel_Mo_2173 = (C2_AHEL[0] * tau_Mo_2173**2 + C2_AHEL[1] * tau_Mo_2173**3) * (ELEM['Mo']['Tm_pbe'] / TM_W_Z)
R_Mo_2173 = ((1.0 + eps_Mo_2173)**2) * ELEM['Mo']['nu_qh_THz'] * np.exp(-(dGf_Mo_2173 + dGm_ahel_Mo_2173) / kT_bw)
D_Mo_in_Mo_pred = LEE_FIG3['MoW_2173_kMC_x1'] * R_Mo_2173

print(f"  Mo-W 2173 K benchmark (ZERO empirical parameters):")
print(f"    Pure W (x_Mo->0): R_W = {R_W_2173:.1f}x -> D* = {D_Mo_in_W_pred:.3e} cm^2/s (expt {LEE_FIG3['MoW_2173_expt_x0']:.2e}, raw kMC {LEE_FIG3['MoW_2173_kMC_x0']:.3e})")
print(f"    Pure Mo (x_Mo=1): R_Mo= {R_Mo_2173:.1f}x -> D* = {D_Mo_in_Mo_pred:.3e} cm^2/s (expt {LEE_FIG3['MoW_2173_expt_x1']:.2e}, raw kMC {LEE_FIG3['MoW_2173_kMC_x1']:.3e})")
assert 0.4 < D_Mo_in_W_pred / LEE_FIG3['MoW_2173_expt_x0'] < 2.0
assert 0.5 < D_Mo_in_Mo_pred / LEE_FIG3['MoW_2173_expt_x1'] < 2.0

# 2b. Equiatomic VCrNbMoTaW step-by-step decomposition (2000..2874 K)
TM_SENARY_PBE = np.mean([ELEM[e]['Tm_pbe'] for e in ELEMENTS])  # 2874.2 K
TM_SENARY_EXP = np.mean([ELEM[e]['Tm_exp'] for e in ELEMENTS])  # 2831.0 K
NU_QH_SENARY = float(np.exp(np.mean([np.log(ELEM[e]['nu_qh_THz']) for e in ELEMENTS])))
EPS_TM_SENARY = float(np.mean([ELEM[e]['eps_Tm'] for e in ELEMENTS]))

print(f"\n  Equiatomic VCrNbMoTaW (Tm_ROM_PBE = {TM_SENARY_PBE:.1f} K, Tm_ROM_exp = {TM_SENARY_EXP:.1f} K, nu_qh = {NU_QH_SENARY:.2f} THz):")
print("  T(K) | tau  | f_exp | f_qh(L) | f_qh+ah(L) | f_full(L) [1-sigma range]    | f_full(lam1) | Q_app(eV) | x_Va_0K  | x_Va_full")
for T in [2000.0, 2250.0, 2500.0, 2750.0, 2874.0]:
    tau = T / TM_SENARY_PBE
    kT = KB * T
    eps = EPS_TM_SENARY * (0.72 * tau + 0.28 * tau**2)
    f_exp = ((1.0 + eps)**2) * np.exp(+0.81 * eps / kT)
    dGf_qh   = np.interp(tau, TAU_W, GF_W_QH   - GF_W_QH[0]) * (TM_SENARY_PBE / TM_W_Z)
    dGf_ah   = np.interp(tau, TAU_W, GF_W_QHAH - GF_W_QH)    * (TM_SENARY_PBE / TM_W_Z)
    dGf_tot_Z = np.interp(tau, TAU_W, GF_W_FULL - GF_W_FULL[0]) * (TM_SENARY_PBE / TM_W_Z)
    dGf_tot_F = -S_EFF_FORSLUND_MEAN * KB * (T**2) / TM_SENARY_PBE
    dGm_ah   = (C2_AH[0] * tau**2 + C2_AH[1] * tau**3) * (TM_SENARY_PBE / TM_W_Z)
    dGm_ahel = (C2_AHEL[0] * tau**2 + C2_AHEL[1] * tau**3) * (TM_SENARY_PBE / TM_W_Z)

    f_qh_mig   = ((1.0 + eps)**2) * NU_QH_SENARY
    f_qh_L     = f_qh_mig * np.exp(-dGf_qh / kT)
    f_qhah_L   = f_qh_L * np.exp(-(dGf_ah + dGm_ah) / kT)
    f_full_mig = f_qh_mig * np.exp(-dGm_ahel / kT)
    f_full_L   = f_full_mig * np.exp(-dGf_tot_F / kT)

    # Uncertainty propagation
    sig_Gf = np.sqrt((0.06 * tau)**2 + (dGf_tot_Z - dGf_tot_F)**2 + (0.027 * abs(dGf_tot_F))**2)
    sig_Gm = np.sqrt((0.35 * abs(dGm_ahel))**2 + (0.05 * tau)**2)
    sig_ln = np.sqrt((sig_Gf / kT)**2 + (sig_Gm / kT)**2 + 0.25**2)
    f_lo, f_hi = f_full_L * np.exp(-sig_ln), f_full_L * np.exp(+sig_ln)

    # Analytic smooth apparent activation energy Q_app(T)
    dHf = +S_EFF_FORSLUND_MEAN * KB * (T**2) / TM_SENARY_PBE
    A2 = C2_AHEL[0] / (TM_W_Z * TM_SENARY_PBE)
    A3 = C2_AHEL[1] / (TM_W_Z * TM_SENARY_PBE**2)
    dHm = -A2 * (T**2) - 2.0 * A3 * (T**3)
    dH_exp = 2.0 * KB * (T**2) * (EPS_TM_SENARY / TM_SENARY_PBE)
    Q_app = LEE_FIG3['Q_base_mean'] + dHf + dHm + dH_exp

    x0 = LEE_FIG3['pref_xVa_base'] * np.exp(-LEE_FIG3['Ef_eff_base'] / kT)
    xf = x0 * np.exp(-dGf_tot_F / kT)
    print(f"  {T:4.0f} | {tau:.2f} | {f_exp:5.3f} | {f_qh_L:7.1f} | {f_qhah_L:10.1f} | {f_full_L:9.1f} [{f_lo:6.1f}..{f_hi:7.1f}] | {f_full_mig:12.1f} |   {Q_app:6.3f}  | {x0:.2e} | {xf:.2e}")

# 2c. Pure W explicit decomposition (exact Zhang 2025)
print("\n  Pure bcc W (exact Zhang 2025 TSTI, Tm_PBE = 3349 K):")
for idx in [3, 4, 5, 6, 7]:
    T = TZ_W[idx]; kT = KB * T
    f_e = (AW_Z[idx] / AW_Z[0])**2
    eyr = (kT / H_EVS) / 1e12
    R_qh   = f_e * eyr * np.exp(-((GF_W_QH[idx]   - GF_W_QH[0])   + (GM_W_QH[idx]   - GM_W_QH[0]))   / kT)
    R_qhah = f_e * eyr * np.exp(-((GF_W_QHAH[idx] - GF_W_QHAH[0]) + (GM_W_QHAH[idx] - GM_W_QHAH[0])) / kT)
    R_full = f_e * eyr * np.exp(-((GF_W_FULL[idx] - GF_W_FULL[0]) + (GM_W_FULL[idx] - GM_W_FULL[0])) / kT)
    print(f"    T={T:4.0f}K (tau={T/TM_W_Z:.2f}): R_qh={R_qh:6.1f}x, R_qh+ah={R_qhah:6.1f}x, R_full={R_full:7.1f}x (ah={R_qhah/R_qh:.2f}x, el={R_full/R_qhah:.2f}x)")

# 2d. Species-dependent vibrational/mass mobility reversal & eigenvalue spread at 2000 K
Ds_2000 = np.array([LEE_FIG3['Dstar_2000'][e] for e in ELEMENTS])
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

x6 = np.full(6, 1.0 / 6.0)
Theta6 = np.full((6, 6), 1e5) + np.diag(np.full(6, 6.0))
nu_mass  = np.array([1.0 / np.sqrt(ELEM[e]['mass']) for e in ELEMENTS])
nu_mass /= np.exp(np.mean(np.log(nu_mass)))
nu_debye = np.array([ELEM[e]['nu_qh_THz'] for e in ELEMENTS]) / NU_QH_SENARY

print("\n  Species-dependent prefactor effects on 6x6 VCrNbMoTaW at 2000 K:")
for name, mult in [('Baseline (uniform nu*=1THz)', np.ones(6)),
                   ('Pure kinematic mass (m^-1/2)', nu_mass),
                   ('Elastic Debye (Ba/m)^1/2', nu_debye)]:
    L_c, Ds_c = manning_c_1nn(x6, w1_2000 * mult)
    ev_c = np.sort(np.linalg.eigvals(L_c @ Theta6).real)[::-1]
    order = '>'.join(ELEMENTS[i] for i in np.argsort(Ds_c)[::-1])
    print(f"    {name:28s}: {order:17s} | D*_V/D*_Nb={Ds_c[0]/Ds_c[1]:.3f}, D*_Cr/D*_Ta={Ds_c[3]/Ds_c[2]:.3f}, lam2/lam6={ev_c[1]/ev_c[5]:.3f}")
    if name != 'Baseline (uniform nu*=1THz)':
        assert Ds_c[0] > Ds_c[1] and Ds_c[3] > Ds_c[2], "Expected V>Nb and Cr>Ta reversal!"

# 2e. B2 MoTa sublattice asymmetry from Xu et al. 2026 (arXiv:2605.04969 Table S3)
ratio_local_MoTa = np.exp(0.47 / (KB * 3000.0))
ratio_total_MoTa = np.exp(0.97 / (KB * 3000.0))
print(f"\n  B2 MoTa sublattice asymmetry at 3000 K (Xu et al. 2026, arXiv:2605.04969):")
print(f"    Local vib+el (-0.47 eV) -> x_Va(Ta)/x_Va(Mo) shift = {ratio_local_MoTa:.2f}x; Full B2 (-0.97 eV) -> {ratio_total_MoTa:.1f}x")

# 2f. Jensen-convexity non-cancellation in enhancement factors eta_Va and eta_D*
print("\n  Jensen-convexity homologous non-cancellation in eta_Va & eta_D* (relative to pure-element ROM):")
for aname, comp, T in [('MoW', {'Mo':0.5, 'W':0.5}, 2173.0),
                       ('NbMo', {'Nb':0.5, 'Mo':0.5}, 2000.0),
                       ('CrW', {'Cr':0.5, 'W':0.5}, 2500.0),
                       ('VW', {'V':0.5, 'W':0.5}, 2000.0),
                       ('CrMoW', {'Cr':1/3, 'Mo':1/3, 'W':1/3}, 2500.0),
                       ('VCrNbMoTaW', {e:1/6 for e in ELEMENTS}, 2000.0),
                       ('VCrNbMoTaW', {e:1/6 for e in ELEMENTS}, 2500.0)]:
    Tm_al = sum(f * ELEM[e]['Tm_exp'] for e, f in comp.items())
    kT = KB * T
    dGf_al  = -S_EFF_FORSLUND_MEAN * KB * T**2 / Tm_al
    dGf_rom = sum(f * (-S_EFF_FORSLUND_MEAN * KB * T**2 / ELEM[e]['Tm_exp']) for e, f in comp.items())
    dGm_fn  = lambda t, Tm: (C2_AHEL[0]*(t/Tm)**2 + C2_AHEL[1]*(t/Tm)**3) * (Tm / TM_W_Z)
    dGm_al  = dGm_fn(T, Tm_al)
    dGm_rom = sum(f * dGm_fn(min(T, 1.15*ELEM[e]['Tm_exp']), ELEM[e]['Tm_exp']) for e, f in comp.items())
    eta_x = np.exp(-(dGf_al - dGf_rom) / kT)
    eta_m = np.exp(-(dGm_al - dGm_rom) / kT)
    assert eta_x <= 1.0 + 1e-12  # Exact Jensen theorem!
    print(f"    {aname:11s} ({T:4.0f}K): eta_xVa_anh = {eta_x:.3f}, eta_Va_anh = {eta_m:.3f}, product eta_D*_anh = {eta_x*eta_m:.3f}")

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
assert abs(f0_0 - 0.72719414) < 1e-6, f"bcc f0 mismatch: {f0_0}"
assert abs(f0_inf - 0.65310884) < 1e-6, f"sc f0 mismatch: {f0_inf}"
dlnf_dg = (np.log(f0_bcc_1nn2nn(1e-4)) - np.log(f0_0)) / 1e-4
print(f"  Exact 3D BZ Green's function (N={N_BZ}^3):")
print(f"    f0(gamma=0)   = {f0_0:.8f} (exact bcc Montet = 0.72719414)")
print(f"    f0(gamma=0.1) = {f0_bcc_1nn2nn(0.1):.8f}")
print(f"    f0(gamma=1.0) = {f0_1:.8f} (maximum correlation factor)")
print(f"    f0(gamma->inf)= {f0_inf:.8f} (exact sc Montet  = 0.65310884)")
print(f"    Small-gamma slope: D*(gamma)/D*(0) = 1 + {1.0 + dlnf_dg:.4f} * gamma + O(gamma^2)")

# Zhang 2025 MD 95% CL upper bound on gamma_W(3400 K): 0/754 trajectories -> P_2NN < 3/754
P_2nn_ub = 3.0 / 754.0
gamma_W_ub = (8.0 / 6.0) * P_2nn_ub / (1.0 - P_2nn_ub)
dEm_2nn_lb = KB * 3400.0 * np.log(1.0 / gamma_W_ub)
print(f"  Zhang 2025 W 3400K MD bound (0/754 2NN hops): gamma_W < {gamma_W_ub:.4f} (95% CL) => E_m^2NN - E_m^1NN > {dEm_2nn_lb:.2f} eV")

def scmf_1nn2nn_multicomp(x, w1, w2):
    x, w1, w2 = map(lambda a: np.asarray(a, dtype=float), (x, w1, w2))
    if np.all(w2 == 0):
        L, Ds = manning_c_1nn(x, w1)
        return L, Ds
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

# Direct 3D bcc kMC validation of 2-shell SCMF (fast blocked Kubo-Green)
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
for label, (wA2, wB2) in [('gamma=0 (1NN only)', (0.0, 0.0)),
                          ('gamma=0.5 (uniform)', (2.5, 0.5)),
                          ('species-dep (0.5,0.5)', (0.5, 0.5))]:
    L_th, _ = scmf_1nn2nn_multicomp([0.5, 0.5], [5.0, 1.0], [wA2, wB2])
    L_mc, se = kmc_1nn2nn_binary(0.5, 5.0, 1.0, wA2, wB2)
    z_max = np.max(np.abs(L_th - L_mc) / se)
    print(f"    {label:22s}: SCMF=[{L_th[0,0]:.3f},{L_th[0,1]:.3f},{L_th[1,1]:.3f}] vs kMC=[{L_mc[0,0]:.3f}+/-{se[0,0]:.3f},{L_mc[0,1]:.3f}+/-{se[0,1]:.3f},{L_mc[1,1]:.3f}+/-{se[1,1]:.3f}] (max |z|={z_max:.2f})")
    assert z_max < 3.0, f"kMC mismatch z={z_max}"

# 6-component VCrNbMoTaW 2NN sensitivity
L_g0, _ = scmf_1nn2nn_multicomp(x6, w1_2000, np.zeros(6))
ev_g0 = np.sort(np.linalg.eigvals(L_g0 @ Theta6).real)[::-1]
print("\n  6-component VCrNbMoTaW 2NN sensitivity at 2000 K:")
for g in [gamma_W_ub, 0.05, 0.072, 0.10, 0.25]:
    L_g, _ = scmf_1nn2nn_multicomp(x6, w1_2000, g * w1_2000)
    ev_g = np.sort(np.linalg.eigvals(L_g @ Theta6).real)[::-1]
    print(f"    gamma={g:.4f}: d(lam1)/lam1={ev_g[0]/ev_g0[0]-1:+.2%}, d(lam2)/lam2={ev_g[1]/ev_g0[1]-1:+.2%}, d(L_NbTa/L_TaTa)={(L_g[1,2]/L_g[2,2])/(L_g0[1,2]/L_g0[2,2])-1:+.2%}")

# ==============================================================================
# SUITE 4: EFFECT 3 — EXACT DIVACANCY VIRIAL FORMULA, f_CM=1 THEOREM & 2-VAC kMC
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 4: EFFECT 3 — EXACT DIVACANCY VIRIAL THEOREM & 2-VACANCY 3D BCC kMC")
print("=" * 78)

def exact_kappa_L_2v(Eb_dict, T, dKRA_2v=0.0):
    """Exact thermodynamic-limit 2nd virial kinetic cluster coefficient kappa_L and
    thermodynamic excess pair count dZb (using exact homonuclear f_CM = 1 theorem)."""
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

# 4a. Verify exact ideal hard-core lattice-gas limit kappa_L = -2.000000
kap_hc, dZb_hc = exact_kappa_L_2v({}, 2000.0)
assert abs(kap_hc + 2.0) < 1e-12 and abs(dZb_hc + 1.0) < 1e-12
print(f"  Exact ideal hard-core lattice gas limit: kappa_L = {kap_hc:.6f}, dZb = {dZb_hc:.6f} (EXACT: -2, -1!)")

# 4b. Verify exact f_CM = 1 theorem on 38-state bound bcc divacancy Markov graph (Ta at 3000 K)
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
                rate = np.exp(-0.5*(ELEM['Ta']['Eb'][sh_i] - ELEM['Ta']['Eb'][sh_j])/(KB*3000.0))
                bx_38[i] += rate * (d[0]/4.0)
assert np.max(np.abs(bx_38)) < 1e-14
print(f"  Exact f_CM = 1 symmetry theorem on 38-state bcc (1NN+2NN+4NN) graph: max|b_CM| = {np.max(np.abs(bx_38)):.2e} (IDENTICALLY ZERO!)")

# 4c. Direct 2-vacancy interacting 3D bcc kMC cross-check on Ta (attractive) and W (repulsive)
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

for el, T in [('Ta', 3349.0), ('W', 3182.0)]:
    kap_ex, _ = exact_kappa_L_2v(ELEM[el]['Eb'], T)
    kap_mc, se_mc = kmc_2vac_check(ELEM[el]['Eb'], T)
    z = abs(kap_ex - kap_mc) / se_mc
    print(f"  2-vac 3D bcc kMC check ({el} at {T:.0f}K): exact kappa_L = {kap_ex:+.2f} vs kMC = {kap_mc:+.2f} +/- {se_mc:.2f} (|z|={z:.2f})")
    assert z < 2.5

# 4d. Summary table of divacancy corrections across key compositions at tau = 0.70 and 0.95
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
print("\n  Divacancy correction at tau = 0.95 (showing static-0K vs anharmonic synergy & opposite lam1 sign):")
print("  System      | T(K) | x1v_anh  | kappa_mean | dL/L(0K) | dL/L(anh) | d(lam1)/lam1 | dL/L(het-Jensen) | Synergy")
for aname, comp in ALLOYS_2V:
    Tm_al  = sum(f * ELEM[e]['Tm_pbe'] for e, f in comp.items())
    Ef0_al = sum(f * ELEM[e]['Ef0'] for e, f in comp.items())
    T = 0.95 * Tm_al; kT = KB * T
    dGf_th = -S_EFF_FORSLUND_MEAN * KB * (T**2) / Tm_al
    x1_0K  = (LEE_FIG3['pref_xVa_base'] * np.exp(-LEE_FIG3['Ef_eff_base']/kT)) if aname == 'VCrNbMoTaW' else np.exp(-Ef0_al/kT)
    x1_anh = x1_0K * np.exp(-dGf_th / kT)
    Eb_mean = {sh: sum(f * ELEM[e]['Eb'][sh] for e, f in comp.items()) for sh in (1,2,3,4,5)}
    kap_m, dZb_m = exact_kappa_L_2v(Eb_mean, T)
    kap_h = sum(f * exact_kappa_L_2v(ELEM[e]['Eb'], T)[0] for e, f in comp.items())
    print(f"  {aname:11s} | {T:4.0f} | {x1_anh:.2e} | {kap_m:+10.2f} | {kap_m*x1_0K:+8.3%} | {kap_m*x1_anh:+9.3%} | {(kap_m-2*dZb_m)*x1_anh:+12.3%} | {kap_h*x1_anh:+16.3%} | {x1_anh/x1_0K:6.1f}x")
    if aname in ('Mo', 'W', 'MoW', 'CrMoW'):
        assert kap_m < 0.0, f"Group VI {aname} must have negative kappa_L!"
    if aname in ('V', 'Nb', 'Ta', 'VNbTa'):
        assert kap_m > 0.0 and (kap_m - 2.0 * dZb_m) < 0.0, f"Group V {aname} must have opposite lam1 vs L sign!"

# ==============================================================================
# SUITE 5: EFFECT 4 — EXACT RING-EXCHANGE NULL-VECTOR THEOREM & THRESHOLDS
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 5: EFFECT 4 — EXACT RING-EXCHANGE NULL-VECTOR THEOREM & THRESHOLDS")
print("=" * 78)

# 5a. Verify 4-atom bcc Zener ring geometry & exact multinomial covariance Onsager matrix!
r_ring = np.array([[0.5, 0.5, 0.5], [0.5, -0.5, -0.5], [-0.5, 0.5, -0.5], [-0.5, -0.5, 0.5]])
assert np.linalg.norm(np.sum(r_ring, axis=0)) < 1e-15
dots = r_ring @ r_ring.T
assert np.allclose(np.diag(dots), 0.75) and np.allclose(dots - np.diag(np.diag(dots)), -0.25 * (1 - np.eye(4)))
print("  Exact 4-atom bcc Zener ring verified: sum(dr_k)=0, |dr_k|^2=3/4 a^2, dr_k.dr_l=-1/4 a^2 (k!=l)!")

# 5b. Verify exact null-vector theorem on ACTUAL 6x6 2603.24228 VCrNbMoTaW matrix (BOTH ideal & non-ideal Theta!)
x_Va_2000 = 5.45e-8
L_eq_0 = L2000_SIM_LEE * (x_Va_2000 / (1.0 / 2000.0))
M_ring = np.diag(x6) - np.outer(x6, x6)
assert np.max(np.abs(M_ring @ np.ones(6))) < 1e-15

# Test BOTH ideal Theta AND a non-ideal symmetric SRO perturbation Theta_nonideal!
Theta_id = np.full((6, 6), 1.0 / x_Va_2000) + np.diag(np.full(6, 6.0))
rng_th = np.random.default_rng(99)
A_sro = rng_th.normal(0.0, 0.8, size=(6, 6))
Theta_sro = Theta_id + 0.5 * (A_sro + A_sro.T) # symmetric non-ideal chemical mixing Hessian!

for tname, Th in [('Ideal Theta', Theta_id), ('Non-ideal SRO Theta', Theta_sro)]:
    ev0 = np.sort(np.linalg.eigvals(L_eq_0 @ Th).real)[::-1]
    D_ring = 1.0 * ev0[1] # 100% of largest chemical eigenvalue lam2!
    L_tot = L_eq_0 + D_ring * M_ring
    ev1 = np.sort(np.linalg.eigvals(L_tot @ Th).real)[::-1]
    rel_d1 = abs(ev1[0] - ev0[0]) / ev0[0]
    print(f"  [{tname:19s}] D_ring=lam2: |d(lam1)/lam1| = {rel_d1:.3e} (O(x_Va^2)!), d(lam2)/lam2 = {ev1[1]/ev0[1]-1:+.1%}, L_NbTa: {L_eq_0[1,2]:+.3e} -> {L_tot[1,2]:+.3e}")
    assert rel_d1 < 1e-12, f"Null-vector theorem failed: {rel_d1}"
    assert L_eq_0[1, 2] > 0 and L_tot[1, 2] < 0, "Expected L_NbTa sign flip at D_ring = lam2!"

# 5c. Quantitative crossover barrier E_ring*(10%) at T = 0.95 Tm
print("\n  Ring-exchange 10% competition threshold E_ring*(10%) vs Frenkel-pair scale E_FP at T = 0.95 Tm:")
for name in ELEMENTS + ['VCrNbMoTaW', 'VNbTa', 'CrMoW']:
    if name in ELEM:
        d = ELEM[name]; Tm, Ef0, Em0, Ef_sia, nu_q, c_f = d['Tm_pbe'], d['Ef0'], d['Em0'], d['Ef_sia'], d['nu_qh_THz'], d['c_f']
    elif name == 'VCrNbMoTaW':
        Tm, Ef0, Em0 = TM_SENARY_PBE, LEE_FIG3['Ef_eff_base'], 1.322
        Ef_sia = np.mean([ELEM[e]['Ef_sia'] for e in ELEMENTS])
        nu_q, c_f = NU_QH_SENARY, S_EFF_FORSLUND_MEAN * KB / Tm
    elif name == 'VNbTa':
        Tm = np.mean([ELEM[e]['Tm_pbe'] for e in ['V','Nb','Ta']])
        Ef0 = np.mean([ELEM[e]['Ef0'] for e in ['V','Nb','Ta']])
        Em0 = np.mean([ELEM[e]['Em0'] for e in ['V','Nb','Ta']])
        Ef_sia = np.mean([ELEM[e]['Ef_sia'] for e in ['V','Nb','Ta']])
        nu_q = np.exp(np.mean([np.log(ELEM[e]['nu_qh_THz']) for e in ['V','Nb','Ta']]))
        c_f = S_EFF_FORSLUND_MEAN * KB / Tm
    else:
        Tm = np.mean([ELEM[e]['Tm_pbe'] for e in ['Cr','Mo','W']])
        Ef0 = np.mean([ELEM[e]['Ef0'] for e in ['Cr','Mo','W']])
        Em0 = np.mean([ELEM[e]['Em0'] for e in ['Cr','Mo','W']])
        Ef_sia = np.mean([ELEM[e]['Ef_sia'] for e in ['Cr','Mo','W']])
        nu_q = np.exp(np.mean([np.log(ELEM[e]['nu_qh_THz']) for e in ['Cr','Mo','W']]))
        c_f = S_EFF_FORSLUND_MEAN * KB / Tm
    T = 0.95 * Tm; kT = KB * T
    Gf_full = Ef0 - c_f * T**2
    dGm_ahel = (C2_AHEL[0]*0.95**2 + C2_AHEL[1]*0.95**3) * (Tm / TM_W_Z)
    nu_eff = nu_q * 1e12 * np.exp(-dGm_ahel / kT)
    Q_1v = Gf_full + Em0
    E14 = Q_1v + kT * np.log(10.0 * (0.5e14) / (F0_BCC * nu_eff))
    E15 = Q_1v + kT * np.log(10.0 * (0.5e15) / (F0_BCC * nu_eff))
    E_FP = Ef_sia + Ef0
    print(f"    {name:11s} ({T:4.0f}K): Q_1v={Q_1v:.3f} eV, E*(1e14)={E14:.3f} eV, E*(1e15)={E15:.3f} eV, E_FP={E_FP:.2f} eV, 0.69*E_FP={0.69*E_FP:.2f} eV (margin {0.69*E_FP-E15:+.2f}..{E_FP-E14:+.2f} eV)")
    assert 0.69 * E_FP > E15  # Stiff Group V-VI always above Ti-scaled threshold!

elapsed = time.perf_counter() - t0_start
print("\n" + "=" * 78)
print(f"ALL 5 VERIFICATION SUITES PASSED SUCCESSFULLY IN {elapsed:.2f} s!")
print("=" * 78)
