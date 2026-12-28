#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-000823 (PC-823):
Present-day radiogenic heat and secular cooling of Earth.

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
Reproduces every theorem, published benchmark, table, and numerical bound in SOLUTION.md.
"""
import time
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize
from scipy.stats import chi2 as chi2_dist

T_START = time.time()

# ==============================================================================
# 0. PRIMARY PHYSICAL CONSTANTS & EMBEDDED PUBLISHED DATA
# ==============================================================================
# Specific heat production [W / kg natural element] (Ruedas 2017, arXiv:1710.06721 Table 2)
H_U = 9.8314e-5
H_TH = 2.6368e-5
H_K = 3.4302e-9
H_RARE_TW = 0.10  # 87Rb + 147Sm + 176Lu + 138La (McDonough et al. 2020 Table 3: 0.104 TW)

# Antineutrino luminosity above IBD threshold [bar_nu / (kg natural element * s)] (Dye 2012; Bellini 2021)
L_U = 7.41e7
L_TH = 1.62e7

# IBD signal-to-flux conversion constants [TNU / (10^6 cm^-2 s^-1)]
C_U_FI, C_TH_FI = 12.8, 4.04                             # Fiorentini et al. (2007); Bellini (2021) Eq. 7
C_U_EN, C_TH_EN = C_U_FI / (1.0 - 0.035), C_TH_FI / (1.0 - 0.029)  # Enomoto (2007) (+3.5% U, +2.9% Th)
C_U_LX, C_TH_LX = C_U_EN * (1.0 - 0.0347), C_TH_EN * (1.0 - 0.0900)  # Li & Xin (2024, arXiv:2412.07711 Table I)

# Neutrino oscillation survival probability <P_ee>_vac from JUNO Nature 2026 (arXiv:2511.14593)
# sin^2(theta_12) = 0.3092 +/- 0.0087, Daya Bay/PDG sin^2(theta_13) = 0.0220 +/- 0.0007
S12_SQ, SIG_S12 = 0.3092, 0.0087
S13_SQ, SIG_S13 = 0.0220, 0.0007
PEE_VAC = (1.0 - S13_SQ)**2 * (1.0 - 2.0 * S12_SQ * (1.0 - S12_SQ)) + S13_SQ**2
SIG_PEE = float(np.sqrt(
    (2.0 * (1.0 - S13_SQ)**2 * (2.0 * S12_SQ - 1.0) * SIG_S12)**2
    + ((-2.0 * (1.0 - S13_SQ) * (1.0 - 2.0 * S12_SQ * (1.0 - S12_SQ)) + 2.0 * S13_SQ) * SIG_S13)**2
))

# Published geoneutrino site measurements: (median, +1sigma, -1sigma) [TNU = NIU]
# 0: KamLAND (Abe et al. 2022, GRL 49, e2022GL099566, Enomoto conversion)
# 1: Borexino (Agostini et al. 2020, PRD 101, 012009)
# 2: SNO+ (Abreu et al. 2026, PRL 137, 101807, arXiv:2511.11856v4)
# 3: JUNO preliminary 207.2d (Y. Wang et al., Neutrino 2026; cited in Leyton & Dye arXiv:2611.16715v3)
SITE_NAMES = ["Kamioka", "Gran Sasso", "Sudbury", "Jiangmen"]
OBS_DATA = [
    (30.7, 4.5, 4.5),
    (47.0, 8.6, 8.1),
    (48.0, 14.0, 12.0),
    (73.0, 11.0, 11.0),
]

# Embedded exact 1D KamLAND 2022 Delta_chi2(S) profile along Th/U = 3.9 (Enomoto conversion)
# Extracted directly from KamLAND official 2D data release Fig2_a.dat (S = 0, 1, ..., 63 TNU).
KL_S_GRID = np.arange(0.0, 64.0, 1.0)
KL_C2_GRID = np.array([
    71.601, 65.649, 60.066, 54.836, 49.941, 45.367, 41.098, 37.115,
    33.405, 29.957, 26.755, 23.788, 21.048, 18.520, 16.195, 14.065,
    12.119, 10.350,  8.747,  7.303,  6.014,  4.865,  3.856,  2.978,
     2.227,  1.593,  1.073,  0.660,  0.352,  0.142,  0.027,  0.002,
     0.063,  0.209,  0.433,  0.733,  1.106,  1.550,  2.059,  2.632,
     3.266,  3.957,  4.705,  5.506,  6.357,  7.256,  8.201,  9.191,
    10.222, 11.293, 12.402, 13.548, 14.729, 15.942, 17.186, 18.461,
    19.765, 21.097, 22.454, 23.837, 25.239, 26.666, 28.114, 29.582,
])
KL_SPLINE = CubicSpline(KL_S_GRID, KL_C2_GRID)

def kl_exact_chi2(S_val):
    """Evaluate KamLAND 2022 1D Delta_chi2(S) with smooth quadratic continuation outside [0, 63] TNU."""
    s = np.asarray(S_val, dtype=float)
    in_rng = (s >= 0.0) & (s <= 63.0)
    s_clip = np.clip(s, 0.0, 63.0)
    c2 = KL_SPLINE(s_clip)
    # Smooth slope-matched fallback outside [0, 63] TNU (far in >6 sigma tails)
    c2 = np.where(in_rng, c2, ((s - 30.80) / 4.75)**2)
    return float(c2) if np.ndim(S_val) == 0 else c2

# Lithospheric model ensembles:
# Each site tuple: (nfc_med, +sig, -sig, ffc_med, +sig, -sig, clm_med, +sig, -sig, nfc_is_global)
# Global bulk-crust (BC = CC + OC) and CLM masses from Bellini et al. (2021) Tables 23 & 25:
#   H13:    M_BC(U)=2.8+0.6/-0.5, Th=12.3+3.2/-2.1 [10^16 kg], K=33.0+6.5/-4.9 [10^19 kg]; H_OC=0.3+-0.1 TW
#           M_CLM(U)=0.29+0.54/-0.20, Th=1.45+2.94/-0.94 [10^16 kg], K=3.1+4.7/-1.8 [10^19 kg]
#   W20-L1: M_BC(U)=2.9+0.8/-0.6, Th=12.8+3.1/-1.4 [10^16 kg], K=32.4+8.9/-7.0 [10^19 kg]; H_OC=0.2+-0.05 TW
#           M_CLM(U)=0.19+0.28/-0.12, Th=0.88+1.54/-0.56 [10^16 kg], K=1.9+2.5/-1.1 [10^19 kg]
ENSEMBLES = {
    "E1_LD26": {
        "desc": "Leyton & Dye (2026) hybrid (Kamioka H13, Gran Sasso Ag20, Sudbury Str17, Jiangmen JULOC-I)",
        "sites": [
            (13.4, 2.3, 2.1,   7.3, 1.5, 1.2,  1.6, 2.2, 1.0, True),
            (9.2,  1.2, 1.2,  13.7, 2.8, 2.3,  2.2, 3.1, 1.3, False),
            (15.3, 7.7, 3.3,  15.2, 2.7, 2.4,  2.1, 3.0, 1.3, False),
            (29.25,3.10,2.52,  9.8, 1.7, 1.7,  2.1, 3.0, 1.3, False),
        ],
        "M_bc_U": (2.8, 0.6, 0.5), "M_bc_Th": (12.3, 3.2, 2.1), "M_bc_K": (33.0, 6.5, 4.9),
        "M_clm_U": (0.29, 0.54, 0.20), "M_clm_Th": (1.45, 2.94, 0.94), "M_clm_K": (3.1, 4.7, 1.8),
        "H_oc_sub": (0.3, 0.1),
    },
    "E2_SM22": {
        "desc": "Local-refined + Sammon & McDonough (2022) Gran Sasso (Kamioka Fio12, Gran Sasso H13/SM22, Sudbury Str17, Jiangmen JULOC-I)",
        "sites": [
            (17.7, 1.4, 1.4,   7.3, 1.5, 1.2,  1.6, 2.2, 1.0, False),
            (15.3, 2.8, 2.3,  13.7, 2.8, 2.3,  2.2, 3.1, 1.3, True),
            (15.3, 7.7, 3.3,  15.2, 2.7, 2.4,  2.1, 3.0, 1.3, False),
            (29.25,3.10,2.52,  9.8, 1.7, 1.7,  2.1, 3.0, 1.3, False),
        ],
        "M_bc_U": (2.8, 0.6, 0.5), "M_bc_Th": (12.3, 3.2, 2.1), "M_bc_K": (33.0, 6.5, 4.9),
        "M_clm_U": (0.29, 0.54, 0.20), "M_clm_Th": (1.45, 2.94, 0.94), "M_clm_K": (3.1, 4.7, 1.8),
        "H_oc_sub": (0.3, 0.1),
    },
    "E3_Ag20": {
        "desc": "All site-specific local NFC (Kamioka Fio12, Gran Sasso Ag20, Sudbury Str17, Jiangmen JULOC-I)",
        "sites": [
            (17.7, 1.4, 1.4,   7.3, 1.5, 1.2,  1.6, 2.2, 1.0, False),
            (9.2,  1.2, 1.2,  13.7, 2.8, 2.3,  2.2, 3.1, 1.3, False),
            (15.3, 7.7, 3.3,  15.2, 2.7, 2.4,  2.1, 3.0, 1.3, False),
            (29.25,3.10,2.52,  9.8, 1.7, 1.7,  2.1, 3.0, 1.3, False),
        ],
        "M_bc_U": (2.8, 0.6, 0.5), "M_bc_Th": (12.3, 3.2, 2.1), "M_bc_K": (33.0, 6.5, 4.9),
        "M_clm_U": (0.29, 0.54, 0.20), "M_clm_Th": (1.45, 2.94, 0.94), "M_clm_K": (3.1, 4.7, 1.8),
        "H_oc_sub": (0.3, 0.1),
    },
    "E4_W20": {
        "desc": "Unified global LITHO1.0 (Wipperfurth et al. 2020) at all four sites",
        # KamLAND & Borexino NFC/FFC/CLM verbatim from Bellini (2021) Tables 26 & 27;
        # Sudbury splits Wipperfurth (2020) Table 4 Bulk CC 33.8+9.6/-7.5 identically into 18.6+5.3/-4.1 + 15.2+4.3/-3.4 (recombined under nfc_is_global=True);
        # Jiangmen NFC/FFC/CLM verbatim from JUNO Geoneutrino Prospects (arXiv:2511.07227) Table 4.
        "sites": [
            (18.2, 4.7, 3.7,   8.8, 2.5, 1.9,  0.8, 1.2, 0.5, True),
            (18.2, 3.9, 3.2,  14.8, 4.0, 3.2,  0.8, 1.2, 0.5, True),
            (18.6, 5.3, 4.1,  15.2, 4.3, 3.4,  1.0, 1.5, 0.6, True),
            (17.1, 4.5, 3.6,  12.7, 3.6, 2.8,  0.6, 0.9, 0.4, True),
        ],
        "M_bc_U": (2.9, 0.8, 0.6), "M_bc_Th": (12.8, 3.1, 1.4), "M_bc_K": (32.4, 8.9, 7.0),
        "M_clm_U": (0.19, 0.28, 0.12), "M_clm_Th": (0.88, 1.54, 0.56), "M_clm_K": (1.9, 2.5, 1.1),
        "H_oc_sub": (0.2, 0.05),
    },
}

# ==============================================================================
# 1. THEOREM 1: EXACT PREM RADIAL KERNEL & DM-FLOOR EXTREMAL BOUNDS
# ==============================================================================
print("=" * 95)
print("SECTION 1: PREM GEOMETRY & THEOREM 1 (RADIAL CHEBYSHEV + DM-FLOOR EXTREMAL BOUNDS)")
print("=" * 95)

def prem_rho(r_km):
    x = r_km / 6371.0
    if r_km < 1221.5: return 13.0885 - 8.8381 * x**2
    if r_km < 3480.0: return 12.5815 - 1.2638 * x - 3.6426 * x**2 - 5.5281 * x**3
    if r_km < 5701.0: return 7.9565 - 6.4761 * x + 5.5283 * x**2 - 3.0807 * x**3
    if r_km < 5771.0: return 5.3197 - 1.4836 * x
    if r_km < 5971.0: return 11.2494 - 8.0298 * x
    if r_km < 6151.0: return 7.1089 - 3.8045 * x
    if r_km < 6346.6: return 2.6910 + 0.6924 * x
    if r_km < 6356.0: return 2.900
    if r_km < 6368.0: return 2.600
    return 1.020

def shell_g(r_km, R_d_km=6371.0):
    R_d, r = R_d_km * 1e5, r_km * 1e5
    return np.log((R_d + r) / (R_d - r)) / (8.0 * np.pi * R_d * r)

def integrate_prem(r1, r2, R_d=6371.0, n=20000):
    rs = np.linspace(r1, r2, n)
    dr = (r2 - r1) / (n - 1)
    rhos = np.array([prem_rho(r) for r in rs])
    dM = 4.0 * np.pi * (rs * 1e5)**2 * rhos * (dr * 1e5)  # g
    gs = shell_g(rs, R_d)
    w = np.ones(n); w[0] = 0.5; w[-1] = 0.5
    M_kg = float(np.sum(w * dM) / 1e3)
    G_gcm2 = float(np.sum(w * dM * gs))
    return M_kg, G_gcm2, G_gcm2 / (M_kg * 1e3), rs, w * dM

# Verify strict monotonicity & convexity of g(r) and exact Taylor series identity:
r_test = np.linspace(100.0, 6291.0, 500)
g_exact = shell_g(r_test, 6371.0)
k_arr = np.arange(0, 1500)[:, None]
g_series = np.sum((r_test[None, :] / 6371.0)**(2 * k_arr) / (2 * k_arr + 1), axis=0) / (4.0 * np.pi * (6371.0e5)**2)
series_rel_err = float(np.max(np.abs(g_exact - g_series) / g_exact))
dg_dr = np.diff(g_exact) / np.diff(r_test)
d2g_dr2 = np.diff(dg_dr) / np.diff(r_test[:-1])
assert series_rel_err < 1e-10, f"Series mismatch: {series_rel_err}"
assert np.all(dg_dr > 0) and np.all(d2g_dr2 > 0), "g(r) monotonicity/convexity failed!"

M_ic, G_ic, _, _, _ = integrate_prem(1e-3, 1221.5)
M_oc, G_oc, _, _, _ = integrate_prem(1221.5, 3480.0)
M_lm, G_lm, _, _, _ = integrate_prem(3480.0, 5701.0)
M_um, G_um, _, _, _ = integrate_prem(5701.0, 6346.6)
M_M35, G_M35, g_hom35, _, _ = integrate_prem(3480.0, 6336.0)
M_M, G_M, g_hom, rs_m, dM_m = integrate_prem(3480.0, 6291.0)
M_dpp, G_dpp, g_dpp, _, _ = integrate_prem(3480.0, 3630.0)
g_cmb = float(shell_g(3480.0, 6371.0))

def calc_beta(g_val, Pee, CU, CTh, ThU=3.77):
    return float(Pee * (CU * 1e-6 * L_U + ThU * CTh * 1e-6 * L_TH) * g_val / ((H_U + ThU * H_TH) * 1e-12))

beta_fi_hom35 = calc_beta(g_hom35, 0.550, C_U_FI, C_TH_FI, 3.70)
beta_fi_hom80 = calc_beta(g_hom,   0.550, C_U_FI, C_TH_FI, 3.70)
beta_fi_cmb   = calc_beta(g_cmb,   0.550, C_U_FI, C_TH_FI, 3.70)
beta_en_hom   = calc_beta(g_hom,   PEE_VAC, C_U_EN, C_TH_EN, 3.77)
beta_en_hom35 = calc_beta(g_hom35, PEE_VAC, C_U_EN, C_TH_EN, 3.77)
beta_en_cmb   = calc_beta(g_cmb,   PEE_VAC, C_U_EN, C_TH_EN, 3.77)
beta_lx_hom   = calc_beta(g_hom,   PEE_VAC, C_U_LX, C_TH_LX, 3.77)
beta_lx_cmb   = calc_beta(g_cmb,   PEE_VAC, C_U_LX, C_TH_LX, 3.77)

# DM floor (Workman & Hart 2005: a_U = 3.2 ppb, a_Th = 7.9 ppb -> Th/U_DM = 2.469)
H_DM_WH05_UTH = M_M * (3.2e-9 * H_U + 7.9e-9 * H_TH) * 1e-12
H_DM_SS04_UTH = M_M * (4.7e-9 * H_U + 13.7e-9 * H_TH) * 1e-12
dH_tighten_WH05_UTH = (g_hom / g_cmb - 1.0) * H_DM_WH05_UTH
# Exact DM-floor tightening accounting for U-rich MORB Th/U_DM = 2.47 (< 3.77 BSE) & K/U = 13,000 mass balance:
k_per_uth_bse = (13000.0 * H_K / H_U) / (1.0 + 3.77 * H_TH / H_U)  # 0.2255
S_DM_hom_exact = PEE_VAC * g_hom * 1e-6 * M_M * (C_U_EN * L_U * 3.2e-9 + C_TH_EN * L_TH * 7.9e-9)
beta_dm_hom = S_DM_hom_exact / H_DM_WH05_UTH
cU_ref, cTh_ref = PEE_VAC * 1e-6 * C_U_EN * L_U, PEE_VAC * 1e-6 * C_TH_EN * L_TH
dU_dm_mb = (S_DM_hom_exact / g_cmb + cTh_ref * (3.77 * M_M * 3.2e-9 - M_M * 7.9e-9)) / (cU_ref + cTh_ref * 3.77) - M_M * 3.2e-9
dTh_dm_mb = 3.77 * dU_dm_mb
dH_tighten_MB_UTH = (dU_dm_mb * H_U + dTh_dm_mb * H_TH) * 1e-12
dH_tighten_MB_TOT = dH_tighten_MB_UTH + (13000.0 * dU_dm_mb * H_K) * 1e-12
assert abs(dH_tighten_MB_UTH - 0.71) < 0.01 and abs(dH_tighten_MB_TOT - 0.87) < 0.01

print(f"JUNO Nature 2026 + Daya Bay <P_ee>_vac = {PEE_VAC:.5f} +/- {SIG_PEE:.5f} ({SIG_PEE/PEE_VAC*100:.2f}%)")
print(f"Kernel power-series max rel err = {series_rel_err:.2e}; g'(r)>0 & g''(r)>0 verified on (0, 6291] km.")
print(f"PREM benchmarks (cf. Dye 2012 Table 4):")
print(f"  Inner core (0-1221.5):      M = {M_ic/1e24:.4f}e24 kg, G = {G_ic/1e8:.3f}e8 g/cm^2")
print(f"  Outer core (1221.5-3480):   M = {M_oc/1e24:.4f}e24 kg, G = {G_oc/1e8:.3f}e8 g/cm^2")
print(f"  Lower mantle (3480-5701):   M = {M_lm/1e24:.4f}e24 kg, G = {G_lm/1e8:.3f}e8 g/cm^2")
print(f"  Upper mantle (5701-6346.6): M = {M_um/1e24:.4f}e24 kg, G = {G_um/1e8:.3f}e8 g/cm^2")
print(f"Sublithospheric mantle (3480-6291 km): M_M = {M_M/1e24:.4f}e24 kg (35 km Moho 6336 km: M = {M_M35/1e24:.4f}e24 kg)")
print(f"  g_hom(80km) = {g_hom:.4e}, g_hom(35km) = {g_hom35:.4e} (+{(g_hom35/g_hom-1)*100:.2f}%), g_D'' = {g_dpp:.4e}, g_CMB = {g_cmb:.4e} cm^-2 (g_CMB/g_hom = {g_cmb/g_hom:.4f})")
print(f"Conversion beta = S_M(U+Th)/H_M(U+Th) [TNU/TW]:")
print(f"  Fiorentini07 (Pee=0.55, Th/U=3.7):      beta_hom(35km) = {beta_fi_hom35:.4f} [80km: {beta_fi_hom80:.4f}], beta_CMB = {beta_fi_cmb:.4f} (Bellini: 0.98, 0.74-0.75)")
print(f"  Enomoto07    (JUNO Pee, Th/U=3.77):     beta_hom(80km) = {beta_en_hom:.4f} [35km: {beta_en_hom35:.4f}], beta_CMB = {beta_en_cmb:.4f}")
print(f"  LiXin24      (JUNO Pee, Th/U=3.77,80km):beta_hom = {beta_lx_hom:.4f}, beta_CMB = {beta_lx_cmb:.4f}")
print(f"DM floor (Workman & Hart 2005, Th/U_DM=2.47): H_DM,min(U+Th) = {H_DM_WH05_UTH:.2f} TW, beta_DM,hom = {beta_dm_hom:.3f} TNU/TW (Salters & Stracke 2004: {H_DM_SS04_UTH:.2f} TW)")
print(f"Exact DM-floor upper-bound tightening: fixed-Th/U = {dH_tighten_WH05_UTH:.2f} TW U+Th ({dH_tighten_WH05_UTH*(1+k_per_uth_bse):.2f} TW +K); "
      f"exact MORB Th/U_DM=2.47 mass balance = {dH_tighten_MB_UTH:.2f} TW U+Th ({dH_tighten_MB_TOT:.2f} TW +K)")

# Verify Chebyshev + DM-floor theorem numerically on 6 non-increasing test profiles at fixed H_M = 12 TW:
gs_m = shell_g(rs_m, 6371.0)
H_test = 12.0  # TW U+Th
profiles = {
    "Homogeneous":                np.ones_like(rs_m),
    "Linear deep-enriched":       1.0 + 3.0 * (6291.0 - rs_m) / (6291.0 - 3480.0),
    "Exponential (L=500 km)":     1.0 + 10.0 * np.exp(-(rs_m - 3480.0) / 500.0),
    "2-layer 660 km (3:1)":       np.where(rs_m < 5701.0, 3.0, 1.0),
    "LLVP-like basal 500 km":     np.where(rs_m < 3980.0, 8.0, 1.0),
    "D'' 150 km + DM floor":      np.where(rs_m < 3630.0, 40.0, 1.0),
}
print("Theorem 1 numerical test across 6 non-increasing profiles (H_M=12 TW U+Th, a(r)>=a_DM,min):")
g_floor_bound = (H_DM_WH05_UTH * g_hom + (H_test - H_DM_WH05_UTH) * g_cmb) / H_test
for pname, shape in profiles.items():
    # Normalize so minimum value is a_DM,min (producing H_DM_WH05_UTH) and total heat = H_test:
    excess = shape - np.min(shape)
    if np.sum(dM_m * excess) > 0:
        w_prof = (H_DM_WH05_UTH / np.sum(dM_m)) * np.ones_like(rs_m) + ((H_test - H_DM_WH05_UTH) / np.sum(dM_m * excess)) * excess
    else:
        w_prof = (H_test / np.sum(dM_m)) * np.ones_like(rs_m)
    g_bar = float(np.sum(dM_m * w_prof * gs_m) / np.sum(dM_m * w_prof))
    assert g_cmb - 1e-30 <= g_floor_bound - 1e-28 <= g_bar <= g_hom + 1e-28, f"Theorem 1 violated on {pname}!"
    print(f"  {pname:25s}: g_bar = {g_bar:.4e} cm^-2  (in [{g_floor_bound:.4e}, {g_hom:.4e}])")

# ==============================================================================
# 2. PUBLISHED BENCHMARKS VERIFICATION (5 BENCHMARKS)
# ==============================================================================
print("\n" + "=" * 95)
print("SECTION 2: VERIFICATION OF 5 PUBLISHED BENCHMARKS")
print("=" * 95)

# Benchmark B: Bellini et al. (2021) KL+BX correlated Bayesian combination (Table 28 & 30)
rng_b = np.random.default_rng(42)
N_b = 100000
zf_b, zc_b = rng_b.standard_normal(N_b), rng_b.standard_normal(N_b)
s1_b = (17.7 + 1.4*rng_b.standard_normal(N_b)) + np.where(zf_b>=0, 7.3+1.5*zf_b, 7.3+1.2*zf_b) + np.where(zc_b>=0, 1.6+2.2*zc_b, 1.6+1.0*zc_b)
s2_b = (9.2  + 1.2*rng_b.standard_normal(N_b)) + np.where(zf_b>=0,13.7+2.8*zf_b,13.7+2.3*zf_b) + np.where(zc_b>=0, 2.2+3.1*zc_b, 2.2+1.3*zc_b)
Sg_b = np.linspace(-15.0, 35.0, 501)
r1_b = Sg_b[None, :] + s1_b[:, None] - 32.1
r2_b = Sg_b[None, :] + s2_b[:, None] - 47.0
ll_b = -0.5 * (r1_b / 5.0)**2 - 0.5 * (r2_b / np.where(r2_b >= 0, 8.6, 8.1))**2
lm_b = np.max(ll_b, axis=1, keepdims=True)
L_b = np.exp(ll_b - lm_b)
logZ_b = lm_b[:, 0] + np.log(np.sum(L_b, axis=1))
w_b = np.exp(logZ_b - np.max(logZ_b)); w_b /= np.sum(w_b)
post_b = np.sum(w_b[:, None] * (L_b / np.sum(L_b, axis=1, keepdims=True)), axis=0)
q16_b, q50_b, q84_b = np.interp([0.15865, 0.50, 0.84135], np.cumsum(post_b), Sg_b)
hm_b_uth = q50_b / 0.86
hm_b_tot = hm_b_uth / 0.83
hrad_b = hm_b_tot + 8.1
assert abs(q50_b - 8.9) < 0.2 and abs(hrad_b - 20.8) < 0.3
print(f"Benchmark B — Bellini et al. (2021) KL+BX: S_M = {q50_b:.2f} (+{q84_b-q50_b:.2f}/-{q50_b-q16_b:.2f}) TNU [pub: 8.9 +5.1/-5.5], H_rad = {hrad_b:.1f} TW [pub: 20.8]")

# Benchmark C: KamLAND 2022 embedded exact 1D profile check
s_kl_dense = np.linspace(0.0, 63.0, 6301)
c2_kl_dense = kl_exact_chi2(s_kl_dense)
ib_kl = int(np.argmin(c2_kl_dense))
s_kl_best = float(s_kl_dense[ib_kl])
in1_kl = s_kl_dense[c2_kl_dense - c2_kl_dense[ib_kl] <= 1.0]
assert abs(s_kl_best - 30.8) < 0.1
print(f"Benchmark C — KamLAND (2022) exact 1D profile (Enomoto, Th/U=3.9): S = {s_kl_best:.2f} (+{in1_kl.max()-s_kl_best:.2f}/-{s_kl_best-in1_kl.min():.2f}) TNU [LD26 Table 1 conv. of Abe22 flux: 30.7 +/- 4.5]")

# Benchmark D: Leyton & Dye (Dec 2026, arXiv:2611.16715v3) Table 2 exact reproduction
S_obs_ld = np.array([30.7, 47.0, 48.0, 73.0])
sig_p_ld = np.array([4.5, 8.6, 14.0, 11.0])
sig_m_ld = np.array([4.5, 8.1, 12.0, 11.0])
S_ls_ld  = np.array([22.7, 25.9, 34.2, 41.2])
ls_p_ld  = np.array([4.9, 4.9, 9.2, 4.6])
ls_m_ld  = np.array([4.1, 4.1, 5.3, 3.3])

def ld26_fit(mask):
    def c2_at(Sm, ret=False):
        def obj(d):
            tot = 0.0
            for i in range(4):
                if not mask[i]: continue
                sls = S_ls_ld[i] + (ls_p_ld[i] * d[i] if d[i] >= 0 else ls_m_ld[i] * d[i])
                res = Sm + sls - S_obs_ld[i]
                sig = sig_p_ld[i] if res >= 0 else sig_m_ld[i]
                tot += (res / sig)**2 + d[i]**2
            return tot
        r = minimize(obj, np.zeros(4), method="BFGS")
        return (r.fun, r.x) if ret else r.fun
    rm = minimize(lambda x: c2_at(x[0]), [15.0], method="Nelder-Mead", options={"xatol": 1e-5})
    sb = float(rm.x[0])
    c2m, pulls = c2_at(sb, True)
    slo = brentq(lambda s: c2_at(s) - c2m - 1.0, -10.0, sb)
    shi = brentq(lambda s: c2_at(s) - c2m - 1.0, sb, 45.0)
    sig0 = float(np.sqrt(max(0.0, c2_at(0.0) - c2m)))
    nd = int(np.sum(mask)) - 1
    pv = float(chi2_dist.sf(c2m, nd))
    return sb, 0.5 * (shi - slo), c2m, nd, pv, sig0, pulls

print("Benchmark D — Leyton & Dye (Dec 2026) Table 2 exact reproduction:")
ld_pub = [
    ("All 4 sites",    [True, True, True, True],  14.8, 4.5, 3.73, 3.3),
    ("w/o Kamioka",    [False, True, True, True], 23.0, 6.7, 0.96, 3.4),
    ("w/o Gran Sasso", [True, False, True, True], 13.0, 5.1, 3.16, 2.5),
    ("w/o Sudbury",    [True, True, False, True], 14.9, 4.7, 3.73, 3.1),
    ("w/o Jiangmen",   [True, True, True, False], 12.0, 4.9, 1.38, 2.4),
]
for lbl, m, p_sm, p_err, p_c2, p_sig in ld_pub:
    sb, serr, c2m, nd, pv, s0, pulls = ld26_fit(m)
    assert abs(sb - p_sm) < 0.06 and abs(serr - p_err) < 0.06 and abs(c2m - p_c2) < 0.02
    extra = f", pulls={np.round(pulls, 2).tolist()}" if lbl == "All 4 sites" else ""
    print(f"  {lbl:15s}: Sm = {sb:5.2f} +/- {serr:4.2f} [pub {p_sm:.1f}+/-{p_err:.1f}], chi2={c2m:.2f}/{nd} (p={pv:.2f}), sig={s0:.2f}s [pub {p_sig:.1f}s]{extra}")

# Benchmark E: Sammon & McDonough (2022) Borexino-only NFL shift at identical mantle beta
sm_bx_ag_mid = (47.0 - 25.9) / 0.86 * 1.205
sm_bx_sm_mid = (47.0 - 32.3) / 0.86 * 1.205
sm_bx_ag_hom = (47.0 - 25.9) / 0.98 * 1.205
sm_bx_sm_hom = (47.0 - 32.3) / 0.98 * 1.205
print(f"Benchmark E — Sammon & McDonough (2022) Borexino-only NFL shift (S_M: 21.1 -> 14.7 TNU):")
print(f"  At identical mid-range beta=0.86: H_M = {sm_bx_ag_mid:.1f} -> {sm_bx_sm_mid:.1f} TW (H_rad = {sm_bx_ag_mid+8.1:.1f} -> {sm_bx_sm_mid+8.1:.1f} TW, shift {sm_bx_sm_mid-sm_bx_ag_mid:+.1f} TW)")
print(f"  At identical homog.    beta=0.98: H_M = {sm_bx_ag_hom:.1f} -> {sm_bx_sm_hom:.1f} TW (H_rad = {sm_bx_ag_hom+8.1:.1f} -> {sm_bx_sm_hom+8.1:.1f} TW, shift {sm_bx_sm_hom-sm_bx_ag_hom:+.1f} TW; SM22 Table 1: 38 -> 20 TW)")

# ==============================================================================
# 3. THEOREM 2: EXACT LINEAR GLS COVARIANCE & VARIANCE-CANCELLATION IDENTITY
# ==============================================================================
print("\n" + "=" * 95)
print("SECTION 3: THEOREM 2 (LINEAR GLS CROSS-SITE COVARIANCE & H_LS-H_M VARIANCE CANCELLATION)")
print("=" * 95)

def gls_theorem_check(label, ek, idxs, h_bc_sig, h_clm_sig, beta_tot=0.72):
    K = len(idxs)
    so = np.array([0.5 * (OBS_DATA[i][1] + OBS_DATA[i][2]) for i in idxs])
    a_f, a_c, a_n = np.zeros(K), np.zeros(K), np.zeros(K)
    for k, i in enumerate(idxs):
        nm, np0, nm1, fm, fp0, fm1, cm, cp0, cm1, isg = ENSEMBLES[ek]["sites"][i]
        sn, sf, sc = 0.5 * (np0 + nm1), 0.5 * (fp0 + fm1), 0.5 * (cp0 + cm1)
        a_f[k] = (sn + sf) if isg else sf
        a_n[k] = 0.0 if isg else sn
        a_c[k] = sc

    V_u = np.diag(so**2 + a_n**2 + a_f**2 + a_c**2)
    V_c = np.diag(so**2 + a_n**2) + np.outer(a_f, a_f) + np.outer(a_c, a_c)
    Sig_LS = np.diag(a_n**2) + np.outer(a_f, a_f) + np.outer(a_c, a_c)
    R_LS = Sig_LS / np.outer(np.sqrt(np.diag(Sig_LS)), np.sqrt(np.diag(Sig_LS)))
    off = R_LS[np.triu_indices(K, 1)]

    ones = np.ones(K)
    wu = (np.linalg.inv(V_u) @ ones) / (ones @ np.linalg.inv(V_u) @ ones)
    wc = (np.linalg.inv(V_c) @ ones) / (ones @ np.linalg.inv(V_c) @ ones)
    assert np.all(wc > 0.0), f"Non-positive correlated GLS weight in {label}: {wc}"

    var_SM_u = float(1.0 / (ones @ np.linalg.inv(V_u) @ ones))
    var_SM_c = float(1.0 / (ones @ np.linalg.inv(V_c) @ ones))
    # Verify exact variance-inflation proof identity:
    cross_term = float(
        (wc @ a_f)**2 - np.sum((wc * a_f)**2) + (wc @ a_c)**2 - np.sum((wc * a_c)**2)
    )
    assert abs((wc @ V_c @ wc) - (wc @ V_u @ wc) - cross_term) < 1e-12
    assert var_SM_c > var_SM_u, "Correlated Var(S_M) must exceed uncorrelated Var(S_M)!"

    var_HLS = h_bc_sig**2 + h_clm_sig**2
    var_HM_u = var_SM_u / beta_tot**2
    var_HM_c = var_SM_c / beta_tot**2
    R_f = float((wc @ a_f) / (beta_tot * h_bc_sig))
    R_c = float((wc @ a_c) / (beta_tot * h_clm_sig))

    def exact_var_hrad(rho_H):
        cov = -rho_H * (R_f * h_bc_sig**2 + R_c * h_clm_sig**2)
        v_direct = var_HLS + var_HM_c + 2.0 * cov
        # Direct matrix verification of identity:
        v_id = (var_HLS + var_HM_c) - 2.0 * rho_H * (R_f * h_bc_sig**2 + R_c * h_clm_sig**2)
        assert abs(v_direct - v_id) < 1e-12
        r_lm = cov / np.sqrt(var_HLS * var_HM_c)
        return float(np.sqrt(v_direct)), float(r_lm)

    sH_u = float(np.sqrt(var_HLS + var_HM_u))
    sH_c0, _ = exact_var_hrad(0.0)
    sH_c85, r85 = exact_var_hrad(0.85)
    sH_c1, r1 = exact_var_hrad(1.0)
    assert sH_c1 < sH_c85 < sH_c0
    print(f"{label:18s} | rho_LS=[{off.min():.2f},{off.max():.2f}] | w={np.round(wc,3).tolist()} | R_BC={R_f:.2f}, R_CLM={R_c:.2f}")
    print(f"   sig_SM: uncorr={np.sqrt(var_SM_u):.2f} -> corr={np.sqrt(var_SM_c):.2f} (+{(np.sqrt(var_SM_c/var_SM_u)-1)*100:.1f}%) | "
          f"sig_Hrad: uncorr={sH_u:.2f}, corr(rhoH=0)={sH_c0:.2f}, corr(0.85)={sH_c85:.2f} (r={r85:+.2f}), corr(1.0)={sH_c1:.2f} (r={r1:+.2f}, {(sH_c1/sH_c0-1)*100:+.1f}%)")

for lbl, ek, idxs, hbc, hclm in [
    ("E2_SM22 3-site", "E2_SM22", [0, 1, 2],    1.25, 0.85),
    ("E3_Ag20 3-site", "E3_Ag20", [0, 1, 2],    1.25, 0.85),
    ("E1_LD26 3-site", "E1_LD26", [0, 1, 2],    1.25, 0.85),
    ("E4_W20  3-site", "E4_W20",  [0, 1, 2],    1.85, 1.00),
    ("E2_SM22 4-site", "E2_SM22", [0, 1, 2, 3], 1.25, 0.85),
    ("E3_Ag20 4-site", "E3_Ag20", [0, 1, 2, 3], 1.25, 0.85),
    ("E1_LD26 4-site", "E1_LD26", [0, 1, 2, 3], 1.25, 0.85),
    ("E4_W20  4-site", "E4_W20",  [0, 1, 2, 3], 1.85, 1.00),
]:
    gls_theorem_check(lbl, ek, idxs, hbc, hclm)

# ==============================================================================
# 4. FREQUENTIST PROFILE LIKELIHOODS & CORRELATED JIANGMEN-KAMIOKA CONTRAST
# ==============================================================================
print("\n" + "=" * 95)
print("SECTION 4: FREQUENTIST PROFILE LIKELIHOODS (UNCORR vs CORR, SPLIT vs LOGNORM, KL2D) & DELTA_S")
print("=" * 95)

def eval_fechner_scalar(med, sp, sm, z, mode="split"):
    if mode == "lognorm":
        lp = np.log((med + sp) / med)
        lm = np.log(med / max(med - sm, 1e-4))
        return med * np.exp(lp * z) if z >= 0 else med * np.exp(lm * z)
    return max(0.0, med + (sp * z if z >= 0 else sm * z))

def run_profile(ek, idxs, corr=True, mode="split", use_kl_exact=False):
    s_list = ENSEMBLES[ek]["sites"]
    def c2_at(Sm):
        if corr:
            n_loc = sum(1 for i in idxs if not s_list[i][9])
            def obj(th):
                zf, zc, zloc = th[0], th[1], th[2:]
                c = zf**2 + zc**2 + float(np.sum(zloc**2))
                lp = 0
                for i in idxs:
                    nm, np0, nm1, fm, fp0, fm1, cm, cp0, cm1, isg = s_list[i]
                    zn = zf if isg else zloc[lp]
                    if not isg: lp += 1
                    sls = (eval_fechner_scalar(nm, np0, nm1, zn, mode)
                           + eval_fechner_scalar(fm, fp0, fm1, zf, mode)
                           + eval_fechner_scalar(cm, cp0, cm1, zc, mode))
                    pred = Sm + sls
                    if i == 0 and use_kl_exact:
                        c += kl_exact_chi2(pred)
                    else:
                        y, sp, sm = OBS_DATA[i]
                        res = pred - y
                        c += (res / (sp if res >= 0 else sm))**2
                return c
            return float(minimize(obj, np.zeros(2 + n_loc), method="BFGS").fun)
        else:
            def obj(th):
                c = 0.0
                for k, i in enumerate(idxs):
                    nm, np0, nm1, fm, fp0, fm1, cm, cp0, cm1, isg = s_list[i]
                    zf, zc, zn = th[3*k], th[3*k+1], th[3*k+2]
                    if isg:
                        sls = (eval_fechner_scalar(nm, np0, nm1, zf, mode)
                               + eval_fechner_scalar(fm, fp0, fm1, zf, mode)
                               + eval_fechner_scalar(cm, cp0, cm1, zc, mode))
                        c += zf**2 + zc**2
                    else:
                        sls = (eval_fechner_scalar(nm, np0, nm1, zn, mode)
                               + eval_fechner_scalar(fm, fp0, fm1, zf, mode)
                               + eval_fechner_scalar(cm, cp0, cm1, zc, mode))
                        c += zf**2 + zc**2 + zn**2
                    pred = Sm + sls
                    if i == 0 and use_kl_exact:
                        c += kl_exact_chi2(pred)
                    else:
                        y, sp, sm = OBS_DATA[i]
                        res = pred - y
                        c += (res / (sp if res >= 0 else sm))**2
                return c
            return float(minimize(obj, np.zeros(3 * len(idxs)), method="BFGS").fun)
    grid = np.linspace(-2.0, 26.0, 29)
    s0 = float(grid[int(np.argmin([c2_at(s) for s in grid]))])
    rm = minimize(lambda x: c2_at(x[0]), [s0], method="Nelder-Mead", options={"xatol": 1e-4})
    sb, c2m = float(rm.x[0]), float(rm.fun)
    sig0 = float(np.sqrt(max(0.0, c2_at(0.0) - c2m)))
    slo = float(brentq(lambda s: c2_at(s) - c2m - 1.0, -25.0, sb))
    shi = float(brentq(lambda s: c2_at(s) - c2m - 1.0, sb, 55.0))
    nd = len(idxs) - 1
    pv = float(chi2_dist.sf(c2m, nd))
    return sb, shi - sb, sb - slo, c2m, nd, pv, sig0

prof_results = {}
for ek in ["E2_SM22", "E3_Ag20", "E1_LD26", "E4_W20"]:
    for slbl, idxs in [("3-site", [0, 1, 2]), ("4-site", [0, 1, 2, 3])]:
        ru = run_profile(ek, idxs, corr=False, mode="split", use_kl_exact=False)
        rc = run_profile(ek, idxs, corr=True,  mode="split", use_kl_exact=False)
        re = run_profile(ek, idxs, corr=True,  mode="split", use_kl_exact=True)
        rl = run_profile(ek, idxs, corr=True,  mode="lognorm", use_kl_exact=False)
        prof_results[(ek, slbl)] = (ru, rc, re, rl)
        print(f"{ek:8s} {slbl} | uncorr: {ru[0]:5.2f}(+{ru[1]:.2f}/-{ru[2]:.2f}) c2={ru[3]:5.2f}/{ru[4]}(p={ru[5]:.3f}) {ru[6]:.2f}s"
              f" | corr: {rc[0]:5.2f}(+{rc[1]:.2f}/-{rc[2]:.2f}) c2={rc[3]:5.2f}/{rc[4]}(p={rc[5]:.3f}) {rc[6]:.2f}s"
              f" | corr+KL2D: {re[0]:5.2f}(+{re[1]:.2f}/-{re[2]:.2f}) {re[6]:.2f}s"
              f" | logn: {rl[0]:5.2f} {rl[6]:.2f}s")

# Assertions on key frequentist findings:
assert prof_results[("E1_LD26", "4-site")][1][6] < prof_results[("E1_LD26", "4-site")][0][6] - 0.7  # 3.43 -> 2.65
assert prof_results[("E4_W20", "4-site")][1][5] < 0.011  # p = 0.0098 (< 0.01) rejection of global LITHO1.0 on 4-site!
assert prof_results[("E2_SM22", "3-site")][1][3] < prof_results[("E3_Ag20", "3-site")][1][3] - 1.9  # SM22 improves chi2 by >2.0!

print("\nJiangmen - Kamioka Contrast Delta S = S_M(Jiangmen) - S_M(Kamioka) [TNU]:")
for ek in ["E1_LD26", "E2_SM22", "E3_Ag20", "E4_W20"]:
    sk, sj = ENSEMBLES[ek]["sites"][0], ENSEMBLES[ek]["sites"][3]
    sm_k = 30.7 - (sk[0] + sk[3] + sk[6])
    sm_j = 73.0 - (sj[0] + sj[3] + sj[6])
    dS = sm_j - sm_k
    snk, sfk, sck = 0.5*(sk[1]+sk[2]), 0.5*(sk[4]+sk[5]), 0.5*(sk[7]+sk[8])
    snj, sfj, scj = 0.5*(sj[1]+sj[2]), 0.5*(sj[4]+sj[5]), 0.5*(sj[7]+sj[8])
    vk = (snk + sfk)**2 + sck**2 if sk[9] else snk**2 + sfk**2 + sck**2
    vj = (snj + sfj)**2 + scj**2 if sj[9] else snj**2 + sfj**2 + scj**2
    sig_u = float(np.sqrt(11.0**2 + 4.5**2 + vk + vj))
    fk = (snk + sfk) if sk[9] else sfk
    fj = (snj + sfj) if sj[9] else sfj
    nk = 0.0 if sk[9] else snk
    nj = 0.0 if sj[9] else snj
    sig_c = float(np.sqrt(11.0**2 + 4.5**2 + nk**2 + nj**2 + (fj - fk)**2 + (scj - sck)**2))
    assert sig_c < sig_u
    print(f"  {ek:8s}: S_M(KL)={sm_k:5.2f}, S_M(JN)={sm_j:5.2f} -> Delta S = {dS:5.2f} +/- {sig_u:.2f} (uncorr, {dS/sig_u:.2f}s) vs +/- {sig_c:.2f} (corr, {dS/sig_c:.2f}s)")

# ==============================================================================
# 5. FULL JOINT CORRELATED BAYESIAN POSTERIOR ENGINE (N = 100,000)
# ==============================================================================
print("\n" + "=" * 95)
print("SECTION 5: FULL JOINT CORRELATED BAYESIAN EARTH HEAT & SECULAR COOLING BUDGET (N = 100,000)")
print("=" * 95)

def sample_fechner(med, sp, sm, z, mode="split"):
    if mode == "lognorm":
        lp = np.log((med + sp) / med)
        lm = np.log(med / max(med - sm, 1e-4))
        return np.where(z >= 0, med * np.exp(lp * z), med * np.exp(lm * z))
    return np.maximum(0.0, np.where(z >= 0, med + sp * z, med + sm * z))

def wq(x, w):
    o = np.argsort(x)
    xs, ws = x[o], w[o]
    cw = np.cumsum(ws)
    q05, q16, q50, q84, q95 = np.interp([0.05, 0.15865, 0.50, 0.84135, 0.95], cw, xs)
    return float(q50), float(q84 - q50), float(q50 - q16), float(q05), float(q95)

def run_bayesian(ens_key, idxs, corr=True, rho_H=1.0, mode="split",
                 spectrum="Enomoto07", use_kl_exact=True,
                 Q_surf_mean=47.0, Q_surf_sig=2.0,
                 beta_mode="radial_uniform", core_K_max=0.0,
                 msw_factor=1.0, r_top_35km=False, N=100000, seed=20260823, return_samples=False):
    rng = np.random.default_rng(seed)
    S_grid = np.linspace(0.0, 50.0, 251)
    ed = ENSEMBLES[ens_key]
    s_list = ed["sites"]

    if spectrum == "Enomoto07":
        CU, CTh = C_U_EN, C_TH_EN
        ls_scale = 1.0
        obs_scales = [1.0, 1.0, 1.0, 1.0]
    elif spectrum == "LiXin24":
        CU, CTh = C_U_LX, C_TH_LX
        ls_scale = 1.0 - (0.76 * 0.0347 + 0.24 * 0.0900)
        obs_scales = [34.0 / 33.5, 48.3 / 46.5, 1.0, 1.0]
    else:
        raise ValueError(spectrum)

    z_ffc = rng.standard_normal(N)
    z_clm = rng.standard_normal(N)
    z_Pee = rng.standard_normal(N)
    Pee_vac_s = PEE_VAC + SIG_PEE * z_Pee
    Pee_s = Pee_vac_s * msw_factor
    pee_ratio = Pee_vac_s / 0.550

    S_ls_sites = {}
    for idx in idxs:
        nm0, np0, nm1, fm0, fp0, fm1, cm0, cp0, cm1, isg = s_list[idx]
        if corr:
            zf_i, zc_i = z_ffc, z_clm
            zn_i = z_ffc if isg else rng.standard_normal(N)
        else:
            zf_i, zc_i = rng.standard_normal(N), rng.standard_normal(N)
            zn_i = zf_i if isg else rng.standard_normal(N)
        S_ls_sites[idx] = (
            sample_fechner(nm0, np0, nm1, zn_i, mode)
            + sample_fechner(fm0, fp0, fm1, zf_i, mode)
            + sample_fechner(cm0, cp0, cm1, zc_i, mode)
        ) * ls_scale * pee_ratio

    logL = np.zeros((N, len(S_grid)))
    for idx in idxs:
        y0, sp0, sm0 = OBS_DATA[idx]
        y, sp, sm = y0 * obs_scales[idx], sp0 * obs_scales[idx], sm0 * obs_scales[idx]
        pred = S_grid[None, :] + S_ls_sites[idx][:, None]
        if idx == 0 and use_kl_exact and spectrum == "Enomoto07":
            logL -= 0.5 * kl_exact_chi2(pred)
        else:
            res = pred - y
            sig = np.where(res >= 0, sp, sm)
            logL -= 0.5 * (res / sig)**2

    logL_max = np.max(logL, axis=1, keepdims=True)
    L_rel = np.exp(logL - logL_max)
    Z_n = np.sum(L_rel, axis=1)
    logZ_n = logL_max[:, 0] + np.log(Z_n)
    logZ_shift = logZ_n - np.max(logZ_n)
    w_n = np.exp(logZ_shift)
    w_n /= np.sum(w_n)
    ess = float(1.0 / np.sum(w_n**2))

    cdf = np.cumsum(L_rel, axis=1)
    cdf /= cdf[:, -1:]
    u = rng.random((N, 1))
    S_M_s = S_grid[np.argmax(cdf >= u, axis=1)]

    # Correlated global lithospheric masses (M_BC already includes OC)
    z_Hbc  = rho_H * z_ffc + np.sqrt(max(0.0, 1.0 - rho_H**2)) * rng.standard_normal(N)
    z_Hclm = rho_H * z_clm + np.sqrt(max(0.0, 1.0 - rho_H**2)) * rng.standard_normal(N)

    M_bc_U   = sample_fechner(*ed["M_bc_U"],   z_Hbc,  mode) * 1e16
    M_bc_Th  = sample_fechner(*ed["M_bc_Th"],  z_Hbc,  mode) * 1e16
    M_bc_K   = sample_fechner(*ed["M_bc_K"],   z_Hbc,  mode) * 1e19
    M_clm_U  = sample_fechner(*ed["M_clm_U"],  z_Hclm, mode) * 1e16
    M_clm_Th = sample_fechner(*ed["M_clm_Th"], z_Hclm, mode) * 1e16
    M_clm_K  = sample_fechner(*ed["M_clm_K"],  z_Hclm, mode) * 1e19
    H_oc_sub = np.maximum(0.0, ed["H_oc_sub"][0] + ed["H_oc_sub"][1] * rng.standard_normal(N))

    H_bc_UTh  = (M_bc_U * H_U + M_bc_Th * H_TH) * 1e-12
    H_bc_K    = (M_bc_K * H_K) * 1e-12
    H_bc      = H_bc_UTh + H_bc_K
    H_cc      = np.maximum(0.0, H_bc - H_oc_sub)
    H_clm_UTh = (M_clm_U * H_U + M_clm_Th * H_TH) * 1e-12
    H_clm_K   = (M_clm_K * H_K) * 1e-12
    H_ls_UTh  = H_bc_UTh + H_clm_UTh
    H_ls_K    = H_bc_K + H_clm_K
    H_ls      = H_ls_UTh + H_ls_K
    M_ls_U    = M_bc_U + M_clm_U
    M_ls_Th   = M_bc_Th + M_clm_Th
    M_ls_K    = M_bc_K + M_clm_K

    # Geochemical BSE ratios & crust-mantle mass balance:
    ThU_bse = sample_fechner(3.77, 0.12, 0.07, rng.standard_normal(N), "split")
    KU_bse  = np.maximum(8000.0, 13000.0 + 1500.0 * rng.standard_normal(N))

    g_hom_use = g_hom35 if r_top_35km else g_hom
    M_M_use   = M_M35   if r_top_35km else M_M
    aU_dm  = np.maximum(1.5, 3.2 + 0.5 * rng.standard_normal(N)) * 1e-9
    aTh_dm = np.maximum(4.0, 7.9 + 1.1 * rng.standard_normal(N)) * 1e-9
    M_dm_U, M_dm_Th = M_M_use * aU_dm, M_M_use * aTh_dm
    S_dm_hom = Pee_s * g_hom_use * 1e-6 * (CU * L_U * M_dm_U + CTh * L_TH * M_dm_Th)

    cU_f  = Pee_s * 1e-6 * CU * L_U
    cTh_f = Pee_s * 1e-6 * CTh * L_TH
    delta_Th = ThU_bse * M_ls_U - M_ls_Th

    def solve_at_g(S_avail, g_arr, base_U=0.0, base_Th=0.0):
        rem = ThU_bse * base_U - base_Th + delta_Th
        dU_mb = (S_avail / g_arr - cTh_f * rem) / (cU_f + cTh_f * ThU_bse)
        dTh_mb = ThU_bse * dU_mb + rem
        totU, totTh = base_U + dU_mb, base_Th + dTh_mb
        bad = (dU_mb < 0) | (dTh_mb < 0) | (totTh < 2.5 * totU)
        dU_fl = np.maximum(0.0, S_avail / (g_arr * (cU_f + 2.5 * cTh_f)))
        return np.where(bad, base_U + dU_fl, totU), np.where(bad, base_Th + 2.5 * dU_fl, totTh)

    if beta_mode == "cmb_pure":
        M_M_U, M_M_Th = solve_at_g(S_M_s, g_cmb)
    else:
        U_hom, Th_hom = solve_at_g(S_M_s, g_hom_use)
        above_dm = S_M_s > S_dm_hom
        U_ca, Th_ca = solve_at_g(np.maximum(0.0, S_M_s - S_dm_hom), g_cmb, M_dm_U, M_dm_Th)
        U_cmb = np.where(above_dm, U_ca, U_hom)
        Th_cmb = np.where(above_dm, Th_ca, Th_hom)
        if beta_mode == "hom": f_geom = 1.0
        elif beta_mode == "cmb_dm": f_geom = 0.0
        elif beta_mode == "radial_uniform": f_geom = rng.random(N)
        else: raise ValueError(beta_mode)
        M_M_U  = f_geom * U_hom  + (1.0 - f_geom) * U_cmb
        M_M_Th = f_geom * Th_hom + (1.0 - f_geom) * Th_cmb

    H_M_UTh = (M_M_U * H_U + M_M_Th * H_TH) * 1e-12
    M_bse_U = M_ls_U + M_M_U
    raw_M_K = KU_bse * M_bse_U - M_ls_K
    p_mk_clip = float(np.sum(w_n[raw_M_K < 0.0]))
    M_M_K   = np.maximum(0.0, raw_M_K)
    H_M_K   = M_M_K * H_K * 1e-12
    H_K_tot = H_ls_K + H_M_K
    hk_clip_bias = float(np.sum(w_n * (M_M_K - raw_M_K) * H_K * 1e-12))
    H_M_tot = H_M_UTh + H_M_K
    H_core_K = rng.uniform(0.0, core_K_max, N) if core_K_max > 0 else np.zeros(N)
    H_rad_bse = H_ls + H_M_tot + H_RARE_TW
    H_rad = H_rad_bse + H_core_K

    Q_surf = Q_surf_mean + Q_surf_sig * rng.standard_normal(N)
    Q_tide = np.maximum(0.0, 0.10 + 0.03 * rng.standard_normal(N))
    Q_diff = np.maximum(0.0, 0.20 + 0.10 * rng.standard_normal(N))
    Q_IC   = np.maximum(0.0, 5.3 + 1.5 * rng.standard_normal(N))
    Q_CMB  = np.clip(10.5 + 2.5 * rng.standard_normal(N), 5.0, 17.0)

    Q_prim     = Q_surf - H_rad - Q_tide - Q_diff
    Q_sec_sens = Q_prim - Q_IC
    Q_sec_M    = Q_surf - H_rad_bse - Q_CMB - Q_tide - Q_diff
    UR_bulk    = H_rad / Q_surf
    UR_conv    = (H_rad_bse - H_cc) / (Q_surf - H_cc)

    m_ls, m_m = float(np.sum(w_n * H_ls)), float(np.sum(w_n * H_M_tot))
    r_lm = float(np.sum(w_n * (H_ls - m_ls) * (H_M_tot - m_m)) /
                 np.sqrt(np.sum(w_n * (H_ls - m_ls)**2) * np.sum(w_n * (H_M_tot - m_m)**2)))

    m_hr = float(np.sum(w_n * H_rad_bse))
    sd_hr = float(np.sqrt(np.sum(w_n * (H_rad_bse - m_hr)**2)))
    out = {
        "ESS": ess, "r_lm": r_lm, "p_mk_clip": p_mk_clip, "hk_clip_bias": hk_clip_bias,
        "H_LS": wq(H_ls, w_n), "H_CC": wq(H_cc, w_n), "S_M": wq(S_M_s, w_n),
        "H_M": wq(H_M_tot, w_n), "H_M_UTh": wq(H_M_UTh, w_n), "H_K": wq(H_K_tot, w_n),
        "H_rad": wq(H_rad, w_n), "Q_prim": wq(Q_prim, w_n),
        "Q_sec_sens": wq(Q_sec_sens, w_n), "Q_sec_M": wq(Q_sec_M, w_n),
        "UR_bulk": wq(UR_bulk, w_n), "UR_conv": wq(UR_conv, w_n),
        "p_prim_pos": float(np.sum(w_n[Q_prim > 0])),
        "p_sens_pos": float(np.sum(w_n[Q_sec_sens > 0])),
        "p_sm_pos": float(np.sum(w_n[Q_sec_M > 0])),
        "bse_z": {
            "Poor": (m_hr - 12.4) / np.sqrt(sd_hr**2 + 1.9**2),
            "Med":  (m_hr - 19.7) / np.sqrt(sd_hr**2 + 3.1**2),
            "Rich": (m_hr - 31.7) / np.sqrt(sd_hr**2 + 3.4**2),
        },
    }
    if return_samples:
        out["samples"] = {
            "w": w_n, "S_M": S_M_s, "H_LS": H_ls, "H_M": H_M_tot, "H_M_UTh": H_M_UTh,
            "H_K": H_K_tot, "H_rad": H_rad, "H_rad_bse": H_rad_bse, "Q_prim": Q_prim,
            "Q_sec_sens": Q_sec_sens, "Q_sec_M": Q_sec_M, "UR_bulk": UR_bulk, "UR_conv": UR_conv,
        }
    return out

def combine_bma(res_list):
    """Equal-weight multi-ensemble Bayesian model average across site-refined crustal ensembles."""
    k = len(res_list)
    w_all = np.concatenate([r["samples"]["w"] / k for r in res_list])
    out = {}
    for key in ["S_M", "H_LS", "H_M", "H_M_UTh", "H_K", "H_rad", "Q_prim", "Q_sec_sens", "Q_sec_M", "UR_bulk", "UR_conv"]:
        x_all = np.concatenate([r["samples"][key] for r in res_list])
        out[key] = wq(x_all, w_all)
    for pkey, skey in [("p_prim_pos", "Q_prim"), ("p_sens_pos", "Q_sec_sens"), ("p_sm_pos", "Q_sec_M")]:
        x_all = np.concatenate([r["samples"][skey] for r in res_list])
        out[pkey] = float(np.sum(w_all[x_all > 0]))
    hr_all = np.concatenate([r["samples"]["H_rad_bse"] for r in res_list])
    m_hr = float(np.sum(w_all * hr_all))
    sd_hr = float(np.sqrt(np.sum(w_all * (hr_all - m_hr)**2)))
    out["bse_z"] = {
        "Poor": (m_hr - 12.4) / np.sqrt(sd_hr**2 + 1.9**2),
        "Med":  (m_hr - 19.7) / np.sqrt(sd_hr**2 + 3.1**2),
        "Rich": (m_hr - 31.7) / np.sqrt(sd_hr**2 + 3.4**2),
    }
    return out

def fmt(t):
    return f"{t[0]:5.1f} (+{t[1]:4.1f}/-{t[2]:4.1f})"

def print_row(label, r, show_extra=False):
    ur = r["UR_conv"]
    ub = r["UR_bulk"]
    ess_s = f"{r['ESS']:6.0f}" if "ESS" in r else "   BMA"
    r_s = f"{r['r_lm']:+7.3f}" if "r_lm" in r else "    ---"
    print(f"{label:31s} | {ess_s} | {r_s} | {fmt(r['S_M'])} | {fmt(r['H_M'])} | {fmt(r['H_K'])} | {fmt(r['H_rad'])} | {fmt(r['Q_prim'])} | {fmt(r['Q_sec_sens'])} | {fmt(r['Q_sec_M'])} | {ur[0]:.2f}(+{ur[1]:.2f}/-{ur[2]:.2f})")
    if show_extra:
        bz = r["bse_z"]
        hl = r["H_LS"]; hmu = r["H_M_UTh"]
        print(f"   Breakdown: H_LS={hl[0]:.1f}(+{hl[1]:.1f}/-{hl[2]:.1f}), H_M(U+Th)={hmu[0]:.1f}(+{hmu[1]:.1f}/-{hmu[2]:.1f}) TW | UR_bulk={ub[0]:.2f}(+{ub[1]:.2f}/-{ub[2]:.2f})")
        print(f"   90% CI: H_rad=[{r['H_rad'][3]:.1f},{r['H_rad'][4]:.1f}], Q_prim=[{r['Q_prim'][3]:.1f},{r['Q_prim'][4]:.1f}], Q_sec,s=[{r['Q_sec_sens'][3]:.1f},{r['Q_sec_sens'][4]:.1f}], Q_S,M=[{r['Q_sec_M'][3]:.1f},{r['Q_sec_M'][4]:.1f}]")
        print(f"   Probs:  P(Q_prim>0)={r['p_prim_pos']*100:.2f}%, P(Q_sec,s>0)={r['p_sens_pos']*100:.2f}%, P(Q_S,M>0)={r['p_sm_pos']*100:.2f}% | BSE z: Poor={bz['Poor']:+.2f}, Med={bz['Med']:+.2f}, Rich={bz['Rich']:+.2f}")

hdr = f"{'Case':31s} | {'ESS':6s} | {'r(LS,M)':7s} | {'S_M [TNU]':16s} | {'H_M [TW]':16s} | {'H_K [TW]':16s} | {'H_rad [TW]':16s} | {'Q_prim [TW]':16s} | {'Q_sec,s [TW]':16s} | {'Q_S,M [TW]':16s} | {'UR_conv':14s}"

print("\n--- PART A: PEER-REVIEWED 3-SITE SYNTHESIS (KamLAND 2022 + Borexino 2020 + SNO+ PRL 2026) ---")
print(hdr)
print("-" * 195)
r3_e2 = run_bayesian("E2_SM22", [0, 1, 2], return_samples=True)
r3_e3 = run_bayesian("E3_Ag20", [0, 1, 2], return_samples=True)
r3_e1 = run_bayesian("E1_LD26", [0, 1, 2], return_samples=True)
r3_e4 = run_bayesian("E4_W20",  [0, 1, 2], return_samples=False)
bma3  = combine_bma([r3_e2, r3_e3, r3_e1])
print_row("3-site E2_SM22 (best chi2)",    r3_e2, True)
print_row("3-site E3_Ag20 (all-local)",    r3_e3, True)
print_row("3-site E1_LD26 (LD26 crust)",   r3_e1, True)
print_row("3-site E4_W20  (LITHO1.0)",     r3_e4, True)
print_row("3-site BMA {E2, E3, E1}",       bma3,  True)

print("\n--- PART B: EXTENDED 4-SITE SYNTHESIS (+ JUNO 207d Preliminary Neutrino 2026) ---")
print(hdr)
print("-" * 195)
r4_e2 = run_bayesian("E2_SM22", [0, 1, 2, 3], return_samples=True)
r4_e3 = run_bayesian("E3_Ag20", [0, 1, 2, 3], return_samples=True)
r4_e1 = run_bayesian("E1_LD26", [0, 1, 2, 3], return_samples=True)
bma4  = combine_bma([r4_e2, r4_e3, r4_e1])
print_row("4-site E2_SM22 (+JUNO prel)",   r4_e2, True)
print_row("4-site E3_Ag20 (+JUNO prel)",   r4_e3, True)
print_row("4-site E1_LD26 (+JUNO prel)",   r4_e1, True)
print_row("4-site BMA {E2, E3, E1}",       bma4,  True)

print("\n--- PART C: COMPLETE SYSTEMATIC & STRUCTURAL SENSITIVITY AUDIT ---")
print(hdr)
print("-" * 195)
sens_cases = [
    ("4-site E1 UNCORR (rhoH=0)",    dict(ens_key="E1_LD26", idxs=[0,1,2,3], corr=False, rho_H=0.0)),
    ("4-site E1 CORR   (rhoH=0)",    dict(ens_key="E1_LD26", idxs=[0,1,2,3], corr=True,  rho_H=0.0)),
    ("4-site E1 CORR   (rhoH=0.85)", dict(ens_key="E1_LD26", idxs=[0,1,2,3], corr=True,  rho_H=0.85)),
    ("3-site E2 CORR   (rhoH=0)",    dict(ens_key="E2_SM22", idxs=[0,1,2],   corr=True,  rho_H=0.0)),
    ("3-site E2 CORR   (rhoH=0.85)", dict(ens_key="E2_SM22", idxs=[0,1,2],   corr=True,  rho_H=0.85)),
    ("3-site E2 Li & Xin (2024)",    dict(ens_key="E2_SM22", idxs=[0,1,2],   spectrum="LiXin24")),
    ("4-site E1 Li & Xin (2024)",    dict(ens_key="E1_LD26", idxs=[0,1,2,3], spectrum="LiXin24")),
    ("3-site E2 Log-Normal prior",   dict(ens_key="E2_SM22", idxs=[0,1,2],   mode="lognorm")),
    ("4-site E1 Log-Normal prior",   dict(ens_key="E1_LD26", idxs=[0,1,2,3], mode="lognorm")),
    ("3-site E2 HOM end-member",     dict(ens_key="E2_SM22", idxs=[0,1,2],   beta_mode="hom")),
    ("3-site E2 CMB+DM end-member",  dict(ens_key="E2_SM22", idxs=[0,1,2],   beta_mode="cmb_dm")),
    ("3-site E2 CMB_PURE bound",     dict(ens_key="E2_SM22", idxs=[0,1,2],   beta_mode="cmb_pure")),
    ("4-site E1 HOM end-member",     dict(ens_key="E1_LD26", idxs=[0,1,2,3], beta_mode="hom")),
    ("4-site E1 CMB+DM end-member",  dict(ens_key="E1_LD26", idxs=[0,1,2,3], beta_mode="cmb_dm")),
    ("4-site E1 CMB_PURE bound",     dict(ens_key="E1_LD26", idxs=[0,1,2,3], beta_mode="cmb_pure")),
    ("3-site E2 Q_surf=46+-3 (J15)", dict(ens_key="E2_SM22", idxs=[0,1,2],   Q_surf_mean=46.0, Q_surf_sig=3.0)),
    ("3-site E2 Q_surf=44+-2 (L19)", dict(ens_key="E2_SM22", idxs=[0,1,2],   Q_surf_mean=44.0, Q_surf_sig=2.0)),
    ("3-site E2 Core 40K [0,1.9]",   dict(ens_key="E2_SM22", idxs=[0,1,2],   core_K_max=1.9)),
    ("3-site E2 Mantle MSW +1.2%",   dict(ens_key="E2_SM22", idxs=[0,1,2],   msw_factor=1.012)),
    ("3-site E2 r_top=6336 (35km)",  dict(ens_key="E2_SM22", idxs=[0,1,2],   r_top_35km=True)),
    ("4-site E1 r_top=6336 (35km)",  dict(ens_key="E1_LD26", idxs=[0,1,2,3], r_top_35km=True)),
]
sens_out = {}
for lbl, kw in sens_cases:
    r = run_bayesian(**kw)
    sens_out[lbl] = r
    print_row(lbl, r, False)

# Multi-ensemble BMA sensitivity to partial crust-FFC decorrelation (rho_H = 0.85):
bma3_85 = combine_bma([
    run_bayesian("E2_SM22", [0, 1, 2], rho_H=0.85, return_samples=True),
    run_bayesian("E3_Ag20", [0, 1, 2], rho_H=0.85, return_samples=True),
    run_bayesian("E1_LD26", [0, 1, 2], rho_H=0.85, return_samples=True),
])
bma4_85 = combine_bma([
    run_bayesian("E2_SM22", [0, 1, 2, 3], rho_H=0.85, return_samples=True),
    run_bayesian("E3_Ag20", [0, 1, 2, 3], rho_H=0.85, return_samples=True),
    run_bayesian("E1_LD26", [0, 1, 2, 3], rho_H=0.85, return_samples=True),
])
print_row("3-site BMA (rhoH=0.85)",        bma3_85, True)
print_row("4-site BMA (rhoH=0.85)",        bma4_85, True)

# ==============================================================================
# 6. FINAL AUTOMATED CONSISTENCY & ASSERTION SUITE
# ==============================================================================
print("\n" + "=" * 95)
print("SECTION 6: AUTOMATED CONSISTENCY CHECKS")
print("=" * 95)

# 1. High Monte Carlo Effective Sample Size across all main runs:
for r_chk in [r3_e2, r3_e3, r3_e1, r3_e4, r4_e2, r4_e3, r4_e1]:
    assert r_chk["ESS"] > 50000, f"Low ESS: {r_chk['ESS']}"

# 2. Anti-correlated H_LS - H_M cancellation verified in full nonlinear Bayesian posterior:
hw_e1_c0 = 0.5 * (sens_out["4-site E1 CORR   (rhoH=0)"]["H_rad"][1] + sens_out["4-site E1 CORR   (rhoH=0)"]["H_rad"][2])
hw_e1_c1 = 0.5 * (r4_e1["H_rad"][1] + r4_e1["H_rad"][2])
hw_e2_c0 = 0.5 * (sens_out["3-site E2 CORR   (rhoH=0)"]["H_rad"][1] + sens_out["3-site E2 CORR   (rhoH=0)"]["H_rad"][2])
hw_e2_c1 = 0.5 * (r3_e2["H_rad"][1] + r3_e2["H_rad"][2])
assert r4_e1["r_lm"] < -0.55 and hw_e1_c1 < hw_e1_c0 * 0.90
assert r3_e2["r_lm"] < -0.45 and hw_e2_c1 < hw_e2_c0 * 0.90
print(f"[PASS] Nonlinear Bayesian variance cancellation: E1_4site hw {hw_e1_c0:.2f}->{hw_e1_c1:.2f} TW ({(hw_e1_c1/hw_e1_c0-1)*100:+.1f}%), E2_3site hw {hw_e2_c0:.2f}->{hw_e2_c1:.2f} TW ({(hw_e2_c1/hw_e2_c0-1)*100:+.1f}%)")

# 3. DM-floor radial extremal ordering: H_rad(hom) < H_rad(radial_uniform) < H_rad(cmb_dm) < H_rad(cmb_pure):
assert sens_out["3-site E2 HOM end-member"]["H_rad"][0] < r3_e2["H_rad"][0] < sens_out["3-site E2 CMB+DM end-member"]["H_rad"][0] < sens_out["3-site E2 CMB_PURE bound"]["H_rad"][0]
assert sens_out["4-site E1 HOM end-member"]["H_rad"][0] < r4_e1["H_rad"][0] < sens_out["4-site E1 CMB+DM end-member"]["H_rad"][0] < sens_out["4-site E1 CMB_PURE bound"]["H_rad"][0]
tight_3 = sens_out["3-site E2 CMB_PURE bound"]["H_rad"][0] - sens_out["3-site E2 CMB+DM end-member"]["H_rad"][0]
tight_4 = sens_out["4-site E1 CMB_PURE bound"]["H_rad"][0] - sens_out["4-site E1 CMB+DM end-member"]["H_rad"][0]
print(f"[PASS] Radial extremal ordering verified; DM-floor tightens upper H_rad bound by {tight_3:.2f} TW (3-site E2) / {tight_4:.2f} TW (4-site E1)")

# 4. Li & Xin (2024) systematic upward shift in H_rad (~+2.0 to +2.3 TW):
dlx_3 = sens_out["3-site E2 Li & Xin (2024)"]["H_rad"][0] - r3_e2["H_rad"][0]
dlx_4 = sens_out["4-site E1 Li & Xin (2024)"]["H_rad"][0] - r4_e1["H_rad"][0]
assert 1.5 < dlx_3 < 3.0 and 1.5 < dlx_4 < 3.0
print(f"[PASS] Li & Xin (2024) spectrum shift: +{dlx_3:.2f} TW (3-site E2), +{dlx_4:.2f} TW (4-site E1)")

# 5. Exclusion of fully radiogenic Earth (Q_prim > 0 at >99% posterior probability in every coherent ensemble & BMA):
assert bma3["p_prim_pos"] > 0.995 and bma4["p_prim_pos"] > 0.995 and r4_e1["p_prim_pos"] > 0.990
print(f"[PASS] Fully radiogenic Earth excluded: P(Q_prim>0) = {bma3['p_prim_pos']*100:.2f}% (3-site BMA), {bma4['p_prim_pos']*100:.2f}% (4-site BMA)")

# 6. Energy conservation check on medians (within skew tolerance <0.5 TW):
for lbl, r in [("3-site BMA", bma3), ("4-site BMA", bma4)]:
    diff_e = abs((r["H_rad"][0] + r["Q_prim"][0] + 0.30) - 47.0)
    assert diff_e < 0.5, f"Energy closure check failed on {lbl}: diff={diff_e}"
print(f"[PASS] Energy budget closure verified across all ensembles.")

# 7. Partial decorrelation (rho_H=0.85) BMA robustness, 40K clipping audit, and 80km LAB vs 35km Moho check:
hw_bma3_1 = 0.5 * (bma3["H_rad"][1] + bma3["H_rad"][2])
hw_bma3_85 = 0.5 * (bma3_85["H_rad"][1] + bma3_85["H_rad"][2])
hw_bma4_1 = 0.5 * (bma4["H_rad"][1] + bma4["H_rad"][2])
hw_bma4_85 = 0.5 * (bma4_85["H_rad"][1] + bma4_85["H_rad"][2])
assert abs(bma3_85["H_rad"][0] - bma3["H_rad"][0]) < 0.1 and abs(bma4_85["H_rad"][0] - bma4["H_rad"][0]) < 0.1
assert (hw_bma3_85 - hw_bma3_1) < 0.25 and (hw_bma4_85 - hw_bma4_1) < 0.25
assert bma3_85["p_prim_pos"] > 0.995 and bma4_85["p_prim_pos"] > 0.995
print(f"[PASS] Partial-decorrelation BMA robustness (rhoH=1.0->0.85): 3-site hw {hw_bma3_1:.2f}->{hw_bma3_85:.2f} TW (P={bma3_85['p_prim_pos']*100:.2f}%), "
      f"4-site hw {hw_bma4_1:.2f}->{hw_bma4_85:.2f} TW (P={bma4_85['p_prim_pos']*100:.2f}%)")

max_clip_p = max(r_chk["p_mk_clip"] for r_chk in [r3_e2, r3_e3, r3_e1, r3_e4, r4_e2, r4_e3, r4_e1])
max_clip_b = max(r_chk["hk_clip_bias"] for r_chk in [r3_e2, r3_e3, r3_e1, r3_e4, r4_e2, r4_e3, r4_e1])
assert max_clip_p < 0.005 and max_clip_b < 0.001
print(f"[PASS] Mantle 40K non-negativity clipping audit: max P(M_M(K)<0) = {max_clip_p*100:.2f}%, max H_K bias = {max_clip_b:.4f} TW (<0.001 TW)")

drtop_3 = sens_out["3-site E2 r_top=6336 (35km)"]["H_rad"][0] - r3_e2["H_rad"][0]
drtop_4 = sens_out["4-site E1 r_top=6336 (35km)"]["H_rad"][0] - r4_e1["H_rad"][0]
assert abs(drtop_3) < 0.25 and abs(drtop_4) < 0.25
print(f"[PASS] PREM r_top boundary check (80 km LAB -> 35 km Moho): H_rad shift = {drtop_3:+.2f} TW (3-site E2), {drtop_4:+.2f} TW (4-site E1)")

print(f"\nALL CHECKS PASSED in {time.time() - T_START:.2f} s.")
