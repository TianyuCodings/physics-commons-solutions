#!/usr/bin/env python3
"""
Self-contained numerical verification for PC-4924 (Revision 2):
"Does clean bulk superconducting Sr2RuO4 break time-reversal symmetry?"

Reproduces and assertion-checks every quantitative bound, vector-extracted
figure regression, uncertainty propagation, symmetry table, Ginzburg-Landau
Hessian identity, anisotropic 3D static Lorentzian Kubo-Toyabe (LKT) analysis,
Meissner-screened scanning SQUID net-flux vs. compensated-multipole bound,
and Josephson/Kerr electrodynamic budget reported in SOLUTION.md, README.md,
and CHANGES.md.

Dependencies: Python 3 standard library, numpy, scipy only (no network, no external files).
"""

import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import sys
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, curve_fit, minimize, minimize_scalar
from scipy.special import j0, j1
from scipy.stats import norm

t_start = time.time()

# =============================================================================
# PHYSICAL CONSTANTS & CANONICAL Sr2RuO4 MATERIAL PARAMETERS (PRIMARY SOURCES)
# =============================================================================
MU_0 = 4.0e-7 * np.pi          # H/m
K_B = 1.380649e-23             # J/K
PHI_0 = 2.067833848e-15        # Wb = T m^2
MU_B = 9.2740100783e-24        # J/T = A m^2
N_A = 6.02214076e23            # mol^-1
GAMMA_MU = 851.615             # us^-1 / T (= 0.0851615 us^-1 / G)
TAU_MU = 2.19703               # us (muon lifetime)

# Lattice & superconducting length scales (Maeno et al. 2024; Hicks et al. 2010)
A_LAT = 3.86e-10               # m
C_LAT = 12.7e-10               # m
D_LAYER = C_LAT / 2.0          # 0.635 nm per RuO2 plane
V_PER_RU = (A_LAT**2 * C_LAT) / 2.0      # 9.4612e-29 m^3 per formula unit
V_MOL = V_PER_RU * N_A                   # 56.977e-6 m^3/mol
XI_AB = 66e-9                  # m (in-plane coherence length)
LAM_AB = 190e-9                # m (in-plane London penetration depth)
TC0 = 1.50                     # K (clean ambient-pressure Tc)

# Specific heat jump (Nishizaki 2000; Deguchi 2004; Jerzembeck 2024; Mattoni 2026)
DC_MOL = 38.0e-3               # J / (mol K)
DC_VOL = DC_MOL / V_MOL        # 666.94 J / (m^3 K)
DC_OVER_T = DC_VOL / TC0       # 444.62 J / (m^3 K^2)
DC_OVER_T_MATTONI = 570.0 / TC0  # 380.0 J / (m^3 K^2) (Mattoni 2026 Table 1)
DC_OVER_T_GHOSH = 450.0        # J / (m^3 K^2) (Ghosh 2021 SI)

# 4 K elastic stiffness tensor (Ghosh et al., Nat. Phys. 2021, arXiv:2002.06130)
C_A1G1 = 190.8                 # (c11 + c12)/2 [GPa]
C_B1G = 53.1                   # (c11 - c12)/2 [GPa]
C11 = C_A1G1 + C_B1G           # 243.9 GPa
C12 = C_A1G1 - C_B1G           # 137.7 GPa
C33 = 257.2                    # GPa
C13 = 85.0                     # GPa
C66 = 65.5                     # GPa
C44 = 69.5                     # GPa

# Reported shear-modulus jumps at Tc (with published uncertainty for Ghosh Table S1)
DC66_GHOSH = 1.75e-5 * C66 * 1e9        # 1.14625 MPa (RUS, 2.5 MHz, Ghosh 2021)
DC66_GHOSH_ERR = 0.25e-5 * C66 * 1e9    # 0.16375 MPa (Table S1 total uncertainty)
DC66_BENHABIB = 0.4e-6 * 64.3e9         # 0.02572 MPa (169 MHz pulse-echo, dv/v = 0.2 ppm)
DC66_JERZ_CONS = 0.03e6                 # Pa (conservative benchmark in Jerzembeck 2024)

# =============================================================================
# EMBEDDED VECTOR-EXTRACTED FIGURE DATASETS (PROVENANCE DOCUMENTED IN SOLUTION.md)
# =============================================================================

# (1) Ghosh et al. (arXiv:2002.06130) Fig. 3c: (c11 - c12)/2 (B1g) vs T
# Extracted directly from uncompressed vector streams obj 18 (53 circle centers,
# RGB 0.525 0.792 0.984) and obj 37 (52-vertex dimensional uncertainty polygon)
# of Fig3.pdf; linear axis calibration residuals: 1.3e-6 K (T) and 1.4e-10 (dc/c).
# Columns: (T [K], delta_c/c [1e-4], band_halfwidth [1e-4])
GHOSH_FIG3C_B1G = np.array([
    (1.28785, -0.26305, 0.04856), (1.29184, -0.24236, 0.04703),
    (1.29598, -0.21855, 0.04570), (1.30028, -0.19291, 0.04426),
    (1.30472, -0.16698, 0.04349), (1.30929, -0.14026, 0.04266),
    (1.31379, -0.11284, 0.04185), (1.31867, -0.08308, 0.04134),
    (1.32370, -0.05321, 0.03996), (1.32888, -0.02381, 0.03819),
    (1.33420,  0.00055, 0.03706), (1.33971,  0.02114, 0.03585),
    (1.34536,  0.04415, 0.03452), (1.35116,  0.06688, 0.03443),
    (1.35714,  0.09200, 0.03447), (1.36298,  0.11915, 0.03381),
    (1.36930,  0.14095, 0.03350), (1.37578,  0.15656, 0.03294),
    (1.38242,  0.16958, 0.03202), (1.38919,  0.18343, 0.03164),
    (1.39589,  0.18254, 0.02606), (1.40322,  0.18198, 0.01765),
    (1.41079,  0.18206, 0.00885), (1.41873,  0.18308, 0.00135),
    (1.42690,  0.18247, 0.00714), (1.43544,  0.18375, 0.00868),
    (1.44448,  0.17489, 0.00775), (1.45433,  0.16453, 0.00745),
    (1.46475,  0.16065, 0.00690), (1.47421,  0.15768, 0.00613),
    (1.48383,  0.14863, 0.00595), (1.49293,  0.14092, 0.00524),
    (1.50168,  0.13763, 0.00401), (1.51112,  0.13202, 0.00456),
    (1.52085,  0.12430, 0.00436), (1.53072,  0.12129, 0.00440),
    (1.54080,  0.11221, 0.00501), (1.55104,  0.09807, 0.00515),
    (1.56041,  0.09293, 0.00510), (1.57018,  0.08911, 0.00496),
    (1.57952,  0.08198, 0.00475), (1.58793,  0.07494, 0.00471),
    (1.59771,  0.06907, 0.00443), (1.60783,  0.06734, 0.00348),
    (1.61950,  0.06202, 0.00317), (1.63258,  0.05213, 0.00309),
    (1.64545,  0.04210, 0.00259), (1.65825,  0.03384, 0.00198),
    (1.67114,  0.02256, 0.00184), (1.68422,  0.01442, 0.00085),
    (1.69743,  0.00853, 0.00021), (1.71076,  0.00523, 0.00019),
    (1.72364,  0.00000, 0.00000),
])

# (2) Watson et al. (PRB 98, 094521, 2018, arXiv:1807.07197) Table I:
# All 18 pure-quadratic fits alpha [K/%^2] (9 increasing + 9 decreasing sweeps)
WATSON_TABLE1_ALPHA = np.array([
    7.50, 6.09, 6.36, 6.63, 6.73, 6.45, 6.05, 5.86, 5.89,
    7.35, 6.31, 6.69, 6.76, 6.76, 6.46, 6.51, 6.12, 5.99,
])

# (3) Mattoni et al. (arXiv:2509.10215) Fig. 1d & Fig. 1e (Figures_ShearSRO.pdf obj 261)
# & Fig. S3a/S3b (obj 57): 10 vector-extracted marker centroids on Sample S4 (40-295 K).
# Columns: (T [K], piezo_eps_xy [%/100V], sro_eps_xy [%/100V], fig1e_transfer [%],
#           C_piezo [pF], figS3b_ratio [ppm/(pF*100V)])
MATTONI_FIG1DE_S3 = np.array([
    ( 40.0, 0.00789, 0.00589, 74.66,  87.60, 1.801),
    ( 60.0, 0.00977, 0.00718, 73.52, 100.40, 1.946),
    ( 92.0, 0.01150, 0.00840, 73.04, 120.00, 1.917),
    (120.0, 0.01406, 0.00980, 69.68, 144.90, 1.941),
    (150.0, 0.01827, 0.01294, 70.87, 171.70, 2.128),
    (180.0, 0.01893, 0.01325, 69.98, 198.40, 1.908),
    (210.0, 0.02449, 0.01620, 66.16, 228.40, 2.144),
    (240.0, 0.02465, 0.01691, 68.58, 263.60, 1.870),
    (270.0, 0.02348, 0.01637, 69.70, 301.40, 1.558),
    (295.0, 0.02327, 0.01482, 63.70, 332.40, 1.400),
])

# Mattoni et al. Fig. S2e (Figures_ShearSRO.pdf obj 19): FEM simulated top-surface
# shear-strain transfer (%) vs sample thickness t [um] (rigid bond, no epoxy).
MATTONI_FIGS2E_FEM = np.array([
    ( 10.0, 95.48), ( 20.0, 90.19), ( 30.0, 84.16), ( 40.0, 78.14), ( 50.0, 71.51),
    ( 60.0, 64.52), ( 70.0, 57.37), ( 80.0, 50.20), ( 90.0, 43.47), (100.0, 37.03),
])

# (4) Mattoni et al. (arXiv:2509.10215) Fig. S6c (Figures_ShearSRO.pdf obj 72):
# 25 vector-extracted (V_piezo [V], dTc [mK]) squares; calib resid 4e-3 V, 3e-5 mK
MATTONI_FIGS6C = np.array([
    (-550.0,  6.1921), (-500.0,  5.1866), (-450.0,  4.6602), (-400.0,  4.2564),
    (-350.0,  3.6482), (-300.0,  3.2999), (-250.0,  3.0883), (-200.0,  2.1598),
    (-150.0,  1.6665), (-100.0,  0.9979), ( -50.0,  0.5111), (   0.0,  0.0000),
    (  50.0, -0.1116), ( 100.0, -0.7245), ( 150.0, -1.1112), ( 200.0, -1.5982),
    ( 250.0, -2.0434), ( 300.0, -2.4545), ( 350.0, -2.5749), ( 400.0, -3.1982),
    ( 450.0, -3.3229), ( 500.0, -3.8234), ( 550.0, -4.1176), ( 600.0, -4.4950),
    ( 650.0, -4.7749),
])

# (5) Khasanov et al. (arXiv:2611.27240) Fig. 3 (figure_3.pdf obj 7):
# All 104 vector-extracted (T [K], Lambda [us^-1], sigma_Lambda [us^-1]) data
# points (incl. inner stubs for Sample A TF and off-panel T=2.20 K point in
# Sample B ZF); linear axis calib residuals <= 3.6e-4 K and <= 1.7e-5 us^-1.
KHASANOV_FIG3_DATA = {
    "A": {
        "Tc": 1.51,
        "curve_TF": (0.01450, 0.01870, 1.1404),  # (Lam0, dLam, Tlam) of plotted solid curve
        "curve_ZF": (0.01719, 0.02707, 1.1363),
        "TF": np.array([
            (0.0500, 0.03511, 0.00072), (0.2495, 0.03241, 0.00071),
            (0.4994, 0.03023, 0.00072), (0.7493, 0.02493, 0.00069),
            (0.9991, 0.02067, 0.00068), (1.2489, 0.01675, 0.00066),
            (1.4998, 0.01474, 0.00065), (1.7497, 0.01243, 0.00068),
            (1.9995, 0.01407, 0.00065),
        ]),
        "ZF": np.array([
            (0.0500, 0.04482, 0.00110), (0.1251, 0.04231, 0.00110),
            (0.2495, 0.04262, 0.00110), (0.4994, 0.04160, 0.00110),
            (0.7493, 0.03751, 0.00110), (0.8747, 0.03102, 0.00100),
            (0.9991, 0.02231, 0.00100), (1.0998, 0.01968, 0.00100),
            (1.1996, 0.01683, 0.00099), (1.2993, 0.01813, 0.00099),
            (1.3991, 0.01743, 0.00099), (1.4998, 0.01697, 0.00099),
            (1.5995, 0.01782, 0.00099), (1.6993, 0.01720, 0.00100),
            (1.7991, 0.01697, 0.00099), (1.9995, 0.01531, 0.00140),
            (1.9995, 0.01743, 0.00140),
        ]),
    },
    "B": {
        "Tc": 1.48,
        "curve_TF": (0.01881, 0.02225, 1.0618),
        "curve_ZF": (0.03132, 0.03046, 1.0319),
        "TF": np.array([
            (0.0500, 0.04043, 0.00140), (0.1992, 0.04122, 0.00138),
            (0.3996, 0.03901, 0.00140), (0.5992, 0.03834, 0.00140),
            (0.6999, 0.03320, 0.00140), (0.7996, 0.02791, 0.00140),
            (0.8993, 0.02471, 0.00130), (0.9497, 0.02392, 0.00130),
            (0.9991, 0.02282, 0.00130), (1.0495, 0.02041, 0.00128),
            (1.0998, 0.02033, 0.00130), (1.1492, 0.01934, 0.00128),
            (1.1996, 0.02041, 0.00128), (1.2489, 0.01973, 0.00130),
            (1.2993, 0.02052, 0.00130), (1.3991, 0.01891, 0.00128),
            (1.4998, 0.01693, 0.00130), (1.5995, 0.02001, 0.00130),
            (1.6993, 0.01784, 0.00130), (1.9995, 0.01421, 0.00128),
        ]),
        "ZF": np.array([
            (0.0392, 0.06263, 0.00231), (0.1992, 0.05702, 0.00229),
            (0.3996, 0.05473, 0.00231), (0.5992, 0.05761, 0.00229),
            (0.6999, 0.05990, 0.00231), (0.7996, 0.04572, 0.00221),
            (0.8993, 0.03842, 0.00209), (0.9497, 0.03253, 0.00209),
            (0.9991, 0.03522, 0.00209), (1.0495, 0.03214, 0.00211),
            (1.0998, 0.03091, 0.00209), (1.1492, 0.02850, 0.00211),
            (1.1996, 0.03064, 0.00211), (1.2489, 0.02692, 0.00201),
            (1.2993, 0.03222, 0.00209), (1.3497, 0.02981, 0.00211),
            (1.3991, 0.02680, 0.00200), (1.4494, 0.03332, 0.00209),
            (1.4988, 0.03020, 0.00199), (1.5492, 0.03423, 0.00209),
            (1.5995, 0.03620, 0.00211), (1.6993, 0.03340, 0.00211),
            (1.7991, 0.03320, 0.00211), (1.9995, 0.03672, 0.00209),
            (2.1990, 0.02661, 0.00231),
        ]),
    },
    "C": {
        "Tc": 1.40,
        "curve_TF": (0.01155, 0.02693, 1.0638),
        "curve_ZF": (0.01166, 0.04111, 1.1372),
        "TF": np.array([
            (0.0432, 0.03890, 0.00130), (0.0994, 0.03861, 0.00130),
            (0.1498, 0.03901, 0.00130), (0.1992, 0.03780, 0.00130),
            (0.2999, 0.03721, 0.00130), (0.3987, 0.03721, 0.00130),
            (0.5981, 0.03112, 0.00121), (0.7986, 0.02331, 0.00121),
            (0.9981, 0.01663, 0.00110), (1.1986, 0.01531, 0.00110),
            (1.3981, 0.01154, 0.00108), (1.5995, 0.01230, 0.00110),
            (1.7991, 0.01010, 0.00110), (1.9995, 0.00853, 0.00110),
        ]),
        "ZF": np.array([
            (0.0343, 0.05482, 0.00220), (0.0994, 0.04851, 0.00220),
            (0.1992, 0.05141, 0.00220), (0.2999, 0.05060, 0.00220),
            (0.3996, 0.04752, 0.00220), (0.4994, 0.04771, 0.00220),
            (0.5992, 0.04881, 0.00220), (0.6989, 0.04352, 0.00209),
            (0.7986, 0.03802, 0.00209), (0.8984, 0.02713, 0.00200),
            (0.9981, 0.02291, 0.00200), (1.0989, 0.01451, 0.00191),
            (1.1986, 0.01443, 0.00189), (1.2983, 0.01190, 0.00189),
            (1.3981, 0.01051, 0.00191), (1.4988, 0.01091, 0.00191),
            (1.5995, 0.01311, 0.00191), (1.7991, 0.01212, 0.00191),
            (1.9995, 0.00871, 0.00191),
        ]),
    },
}

print("=" * 78)
print("PC-4924 VERIFICATION SUITE (REVISION 2)")
print("=" * 78)

# =============================================================================
# PART 1: ELASTICITY, INDEPENDENT GHOSH FIG. 3c EXTRACTION, UNRESOLVED B1g
#         QUADRATIC-SHIFT TENSION (vs. FIG. 1e/S2), & E_g FEASIBLE AREA
# =============================================================================
print("\n[PART 1] Elasticity, Ghosh Fig. 3c Extraction, B1g Tension & E_g Bounds")
print("-" * 78)

C_voigt = np.array([
    [C11, C12, C13, 0.0, 0.0, 0.0],
    [C12, C11, C13, 0.0, 0.0, 0.0],
    [C13, C13, C33, 0.0, 0.0, 0.0],
    [0.0, 0.0, 0.0, C44, 0.0, 0.0],
    [0.0, 0.0, 0.0, 0.0, C44, 0.0],
    [0.0, 0.0, 0.0, 0.0, 0.0, C66],
], dtype=float)
S_voigt = np.linalg.inv(C_voigt)

eps_100 = S_voigt @ np.array([1.0, 0.0, 0.0, 0.0, 0.0, 0.0])
E_100 = 1.0 / eps_100[0]
nu_xy = -eps_100[1] / eps_100[0]
b1g_per_exx = 1.0 + nu_xy

eps_110 = S_voigt @ np.array([0.5, 0.5, 0.0, 0.0, 0.0, 0.5])
alpha_d = eps_110[0] + eps_110[1]
alpha_3 = eps_110[2]
alpha_6 = eps_110[5]
E_110 = 1.0 / (0.5 * alpha_d + 0.5 * alpha_6)

# Exact 45-degree tensor rotation verification
R45 = np.array([[1.0, -1.0], [1.0, 1.0]]) / np.sqrt(2.0)
eps_diag_tensor = R45 @ np.array([[0.0, 1.0], [1.0, 0.0]]) @ R45.T
assert np.allclose(eps_diag_tensor, np.array([[-1.0, 0.0], [0.0, 1.0]]))
eps_B1g_ratio = eps_diag_tensor[0, 0] - eps_diag_tensor[1, 1]
assert abs(eps_B1g_ratio + 2.0) < 1e-14
assert abs(0.5 * C_B1G * eps_B1g_ratio**2 - 2.0 * C_B1G * 1.0**2) < 1e-12

print(f"Compliance: E_100={E_100:.2f} GPa, nu_xy={nu_xy:.4f}, 1+nu_xy={b1g_per_exx:.4f}, "
      f"E_110={E_110:.2f} GPa")
print(f"            alpha_d={alpha_d:.5f}, alpha_3={alpha_3:.5f}, alpha_6={alpha_6:.5f} GPa^-1")
print(f"Thermodynamics: V_mol={V_MOL*1e6:.2f} cm^3/mol, dC0/Tc0={DC_OVER_T:.2f} J/(m^3 K^2)")
assert abs(E_110 - 186.80) < 0.05
assert abs(alpha_d - 0.00307) < 1e-5
assert abs(alpha_3 + 0.00102) < 1e-5
assert abs(alpha_6 - 0.00763) < 1e-5

# 1.2 Independent vector extraction of Ghosh et al. Fig. 3c B1g slope change
T_g = GHOSH_FIG3C_B1G[:, 0]
Y_g = GHOSH_FIG3C_B1G[:, 1] * 1e-4
S_g = GHOSH_FIG3C_B1G[:, 2] * 1e-4

m_lo_full = (T_g >= 1.28) & (T_g <= 1.385)  # 19 points below 1.389-1.435 K transition plateau
m_hi_full = (T_g >= 1.43) & (T_g <= 1.73)   # 28 points above Tc

p_lo, cov_lo = np.polyfit(T_g[m_lo_full], Y_g[m_lo_full], 1, cov=True)
p_hi, cov_hi = np.polyfit(T_g[m_hi_full], Y_g[m_hi_full], 1, cov=True)
s_lo, se_lo = p_lo[0], np.sqrt(cov_lo[0, 0])
s_hi, se_hi = p_hi[0], np.sqrt(cov_hi[0, 0])

# Correlated dimensional uncertainty band envelope (upper/lower band boundaries)
sys_lo = 0.5 * abs(np.polyfit(T_g[m_lo_full], Y_g[m_lo_full] + S_g[m_lo_full], 1)[0]
                   - np.polyfit(T_g[m_lo_full], Y_g[m_lo_full] - S_g[m_lo_full], 1)[0])
sys_hi = 0.5 * abs(np.polyfit(T_g[m_hi_full], Y_g[m_hi_full] + S_g[m_hi_full], 1)[0]
                   - np.polyfit(T_g[m_hi_full], Y_g[m_hi_full] - S_g[m_hi_full], 1)[0])

dslope_ghosh = s_lo - s_hi
dslope_ghosh_stat = np.sqrt(se_lo**2 + se_hi**2)
dslope_ghosh_band = sys_lo + sys_hi
dslope_ghosh_tot = np.sqrt(dslope_ghosh_stat**2 + dslope_ghosh_band**2)

# Fit-window sensitivity sweep below Tc (rounding shoulder vs linear core)
win_defs = [
    ("1.288-1.350 K (linear core)", (T_g >= 1.28) & (T_g <= 1.350)),
    ("1.288-1.365 K",               (T_g >= 1.28) & (T_g <= 1.365)),
    ("1.288-1.385 K (full <Tc)",    (T_g >= 1.28) & (T_g <= 1.385)),
    ("1.300-1.385 K",               (T_g >= 1.30) & (T_g <= 1.385)),
    ("1.320-1.385 K",               (T_g >= 1.32) & (T_g <= 1.385)),
    ("1.330-1.385 K (near Tc)",     (T_g >= 1.33) & (T_g <= 1.385)),
]
win_deltas = [np.polyfit(T_g[m], Y_g[m], 1)[0] - s_hi for _, m in win_defs]
dslope_win_min, dslope_win_max = min(win_deltas), max(win_deltas)

# Convert Ghosh slope change to d2Tc/d(eps_B1g)^2 [K/%^2]
def ghosh_curv(dslope, dC_T):
    return (dslope * C_B1G * 1e9 / dC_T) / 1e4

kB1g_ghosh_c = ghosh_curv(dslope_ghosh, DC_OVER_T)
kB1g_ghosh_c_err = ghosh_curv(dslope_ghosh_tot, DC_OVER_T)
kB1g_ghosh_c_lo = ghosh_curv(dslope_win_min, DC_OVER_T)
kB1g_ghosh_c_hi = ghosh_curv(dslope_win_max, DC_OVER_T)

kB1g_ghosh_m = ghosh_curv(dslope_ghosh, DC_OVER_T_MATTONI)
kB1g_ghosh_m_err = ghosh_curv(dslope_ghosh_tot, DC_OVER_T_MATTONI)
kB1g_ghosh_m_lo = ghosh_curv(dslope_win_min, DC_OVER_T_MATTONI)
kB1g_ghosh_m_hi = ghosh_curv(dslope_win_max, DC_OVER_T_MATTONI)

assert kB1g_ghosh_c > 0 and 6.0 < kB1g_ghosh_c < 7.0
assert 7.0 < kB1g_ghosh_m < 8.0

print(f"\nIndependent Ghosh Fig. 3c B1g extraction (N=53 vector points):")
print(f"  Slope <Tc (1.288-1.385 K, n={m_lo_full.sum()}): {s_lo*1e4:+.3f} +/- {se_lo*1e4:.3f} (stat) +/- {sys_lo*1e4:.3f} (band) x10^-4 K^-1")
print(f"  Slope >Tc (1.430-1.724 K, n={m_hi_full.sum()}): {s_hi*1e4:+.3f} +/- {se_hi*1e4:.3f} (stat) +/- {sys_hi*1e4:.3f} (band) x10^-4 K^-1")
print(f"  Delta[d(dc/c)/dT] = {dslope_ghosh*1e4:+.3f} +/- {dslope_ghosh_stat*1e4:.3f} (stat) +/- {dslope_ghosh_band*1e4:.3f} (band) "
      f"[comb +/- {dslope_ghosh_tot*1e4:.3f}] x10^-4 K^-1")
print(f"  Fit-window sensitivity range (<Tc 1.330-1.385 to 1.288-1.350 K): [{dslope_win_min*1e4:.2f}, {dslope_win_max*1e4:.2f}] x10^-4 K^-1")
print(f"  d2Tc/d(eps_B1g)^2 [Ghosh]: +{kB1g_ghosh_c:.2f} +/- {kB1g_ghosh_c_err:.2f} K/%^2 (win [{kB1g_ghosh_c_lo:.2f}, {kB1g_ghosh_c_hi:.2f}]) [canon dC/T=444.6]")
print(f"                             +{kB1g_ghosh_m:.2f} +/- {kB1g_ghosh_m_err:.2f} K/%^2 (win [{kB1g_ghosh_m_lo:.2f}, {kB1g_ghosh_m_hi:.2f}]) [Mattoni dC/T=380]")

# Watson et al. (2018) Table I (18 sweeps)
alpha_w_mean = np.mean(WATSON_TABLE1_ALPHA)
alpha_w_sd = np.std(WATSON_TABLE1_ALPHA, ddof=1)
alpha_w_se = alpha_w_sd / np.sqrt(len(WATSON_TABLE1_ALPHA))
kB1g_watson = (2.0 * alpha_w_mean) / (b1g_per_exx**2)
kB1g_watson_sd = (2.0 * alpha_w_sd) / (b1g_per_exx**2)
kB1g_watson_se = (2.0 * alpha_w_se) / (b1g_per_exx**2)
print(f"  Watson Table I (N=18): alpha={alpha_w_mean:.2f}+/-{alpha_w_sd:.2f} (SD) / +/-{alpha_w_se:.2f} (SE) K/%^2 "
      f"-> d2Tc/d(eps_B1g)^2=+{kB1g_watson:.2f}+/-{kB1g_watson_sd:.2f} (SD) / +/-{kB1g_watson_se:.2f} (SE) K/%^2")

# Mattoni Fig. 3 / Fig. S6c tensile control (25 vector points)
p_s6c, cov_s6c = np.polyfit(MATTONI_FIGS6C[:, 0], MATTONI_FIGS6C[:, 1], 2, cov=True)
c2_s6c = p_s6c[0] * 1e3                 # uK/V^2 (since y is in mK)
c2_s6c_err = np.sqrt(cov_s6c[0, 0]) * 1e3
c1_s6c = p_s6c[1] * 1e3                 # uK/V
Vmin_s6c = -p_s6c[1] / (2.0 * p_s6c[0])
assert abs(Vmin_s6c - 1875.0) < 5.0
cal_tens = 4.5e-5  # % / V (Fig. S5b)
d2_exx_s6c = 2.0 * (c2_s6c * 1e-6) / (cal_tens**2)
d2_exx_s6c_err = 2.0 * (c2_s6c_err * 1e-6) / (cal_tens**2)
d2_exx_printed = 2.0 * (0.0025e-6) / (cal_tens**2)
kB1g_fig3_free = d2_exx_s6c / (b1g_per_exx**2)
kB1g_fig3_free_err = d2_exx_s6c_err / (b1g_per_exx**2)
kB1g_fig3_pzt = d2_exx_s6c / (1.31**2)
kB1g_fig3_pzt_err = d2_exx_s6c_err / (1.31**2)
print(f"  Mattoni Fig. S6c fit (N=25): c2={c2_s6c:+.5f}+/-{c2_s6c_err:.5f} uK/V^2, c1={c1_s6c:+.2f} uK/V, Vmin={Vmin_s6c:+.0f} V")
print(f"  d2Tc/dexx2 [Fig. S6c]: +{d2_exx_s6c:.2f}+/-{d2_exx_s6c_err:.2f} K/%^2 (printed c2=+0.0025 -> +{d2_exx_printed:.2f} K/%^2)")
print(f"  d2Tc/d(eps_B1g)^2 [Fig. S6c]: +{kB1g_fig3_free:.2f}+/-{kB1g_fig3_free_err:.2f} (free) to +{kB1g_fig3_pzt:.2f}+/-{kB1g_fig3_pzt_err:.2f} K/%^2 (PZT-clamped)")

# Verify Fig. 1d / Fig. 1e / Fig. S2e / Fig. S3 calibration consistency
sro_over_piezo_pct = 100.0 * MATTONI_FIG1DE_S3[:, 2] / MATTONI_FIG1DE_S3[:, 1]
assert np.max(np.abs(sro_over_piezo_pct - MATTONI_FIG1DE_S3[:, 3])) < 0.08
# Verify Fig. S3b plots 2 * piezo_eps_xy / C_piezo across all 10 temperatures
s3_prod_pct = MATTONI_FIG1DE_S3[:, 4] * MATTONI_FIG1DE_S3[:, 5] * 1e-4
assert np.max(np.abs(s3_prod_pct - 2.0 * MATTONI_FIG1DE_S3[:, 1])) < 1.5e-4
tr_40K = MATTONI_FIG1DE_S3[0, 3] / 100.0   # 0.7466 at T = 40.0 K (Sample S4)
tr_295K = MATTONI_FIG1DE_S3[-1, 3] / 100.0 # 0.6370 at T = 295.0 K
tr_fem_30 = MATTONI_FIGS2E_FEM[2, 1] / 100.0  # 0.8416 at t = 30 um
tr_fem_40 = MATTONI_FIGS2E_FEM[3, 1] / 100.0  # 0.7814 at t = 40 um

print(f"\nMattoni Fig. 1d/1e (Sample S4 DIC) & Fig. S2e (FEM) strain-transfer audit:")
print(f"  Fig. 1e measured DIC transfer (SRO/Piezo): {100*tr_295K:.2f}% (295 K) -> {100*tr_40K:.2f}% (40 K) [linear guide: 76.0% at 1 K]")
print(f"  Fig. 1d polynomial guides at T=1 K: Piezo=0.00152 vs SRO=0.00147 %/100V (ratio 96.7%; confirms 0.21 ratio was invalid)")
print(f"  Fig. S2e FEM top-surface transfer: {100*tr_fem_30:.2f}% (t=30 um), {100*tr_fem_40:.2f}% (t=40 um) [bulk avg 75-100%]")
print(f"  Fig. S3a/b capacitance bridge: C(40 K)=87.60 pF -> C(1-2 K)~66.8 pF; C*ratio = 2*Piezo_eps_xy to <1.5e-4 %/100V")

# Unresolved Fig. 2f quadratic B1g tension (at nominal 100% AND at 75% Fig. 1e / 80% Fig. S2 transfer)
eps_B1g_max_pct = 2.0 * 0.056  # 0.112% (verified from 95 Fig. 2f error bars spanning [-0.0560%, +0.0560%])
dTc_Fig2f_mK = 0.90            # mK half-width of Fig. 2f grey band

def b1g_tension(k_val, k_err, frac=1.0):
    eps = eps_B1g_max_pct * frac
    dTc = 0.5 * k_val * eps**2 * 1e3
    dTc_e = 0.5 * k_err * eps**2 * 1e3
    return dTc, dTc_e, dTc / dTc_Fig2f_mK

print(f"\nUnresolved Fig. 2f quadratic-B1g tension (observed |dTc| <= {dTc_Fig2f_mK:.2f} mK):")
for frac_lbl, frac in [("100% nominal (|eps_B1g|=0.112%)", 1.00),
                       ("75% Fig.1e DIC (|eps_B1g|=0.084%)", 0.75),
                       ("80% Fig.S2 FEM (|eps_B1g|=0.090%)", 0.80)]:
    dgh, dgh_e, rgh = b1g_tension(kB1g_ghosh_c, kB1g_ghosh_c_err, frac)
    dgh_lo, _, _ = b1g_tension(kB1g_ghosh_c_lo, 0.0, frac)
    dgh_hi, _, _ = b1g_tension(kB1g_ghosh_c_hi, 0.0, frac)
    dwa, dwa_e, rwa = b1g_tension(kB1g_watson, kB1g_watson_sd, frac)
    df3_fr, df3_fr_e, rf3_fr = b1g_tension(kB1g_fig3_free, kB1g_fig3_free_err, frac)
    df3_pz, df3_pz_e, rf3_pz = b1g_tension(kB1g_fig3_pzt, kB1g_fig3_pzt_err, frac)
    print(f"  At {frac_lbl}:")
    print(f"    Ghosh Fig. 3c : +{dgh:.1f}+/-{dgh_e:.1f} mK (win [{dgh_lo:.1f},{dgh_hi:.1f}]) -> {rgh:.1f}x above 0.90 mK")
    print(f"    Watson Tab. I : +{dwa:.1f}+/-{dwa_e:.1f} mK -> {rwa:.1f}x above 0.90 mK")
    print(f"    Mattoni Fig.3 : +{df3_fr:.1f}+/-{df3_fr_e:.1f}..+{df3_pz:.1f}+/-{df3_pz_e:.1f} mK -> {rf3_fr:.1f}x-{rf3_pz:.1f}x above 0.90 mK")

# Illustrative effective-transfer equivalent (showing contradiction with 75-80% transfer; NOT adopted as a bound)
req_gh = np.sqrt(dTc_Fig2f_mK / b1g_tension(kB1g_ghosh_c, 0.0, 1.0)[0])
req_wa = np.sqrt(dTc_Fig2f_mK / b1g_tension(kB1g_watson, 0.0, 1.0)[0])
req_f3_lo = np.sqrt(dTc_Fig2f_mK / b1g_tension(kB1g_fig3_pzt, 0.0, 1.0)[0])
req_f3_hi = np.sqrt(dTc_Fig2f_mK / b1g_tension(kB1g_fig3_free, 0.0, 1.0)[0])
print(f"  Note: purely transfer-based explanation would require factor {req_gh:.2f}-{req_f3_hi:.2f} "
      f"(Ghosh {req_gh:.3f}, Watson {req_wa:.3f}, Fig.3 {req_f3_lo:.3f}-{req_f3_hi:.3f}),")
print(f"        directly in tension with Fig. 1e (75%) and Fig. S2 (~80%); hence transfer bound & rescaled |g6| are WITHDRAWN.")

# 1.3 Shear-strain bounds & coupled orthogonal pre-strain rounding theorem
def solve_coupled_g4_g6(eps_pre, eps_A, eps_B, dT_A, dT_B, g6_ext=None, g4_ext=None):
    """Exact maximum (g4, g6) satisfying Config A & Config B hyperbolic rounding bounds."""
    def res_g6(g6):
        g4_m = np.sqrt(dT_B**2 + 2.0 * g6 * eps_pre * dT_B) / eps_B
        if g4_ext is not None:
            g4_m = min(g4_m, g4_ext)
        return (g6 * eps_A)**2 - (dT_A**2 + 2.0 * g4_m * eps_pre * dT_A)

    def res_g4(g4):
        g6_m = np.sqrt(dT_A**2 + 2.0 * g4 * eps_pre * dT_A) / eps_A
        if g6_ext is not None:
            g6_m = min(g6_m, g6_ext)
        return (g4 * eps_B)**2 - (dT_B**2 + 2.0 * g6_m * eps_pre * dT_B)

    g6_s = brentq(res_g6, 0.0, 1e4)
    g4_s = brentq(res_g4, 0.0, 1e4)
    if g6_ext is not None:
        g6_s = min(g6_s, g6_ext)
    if g4_ext is not None:
        g4_s = min(g4_s, g4_ext)
    if g6_ext is None and g4_ext is None:
        assert abs(np.sqrt((g4_s * eps_pre)**2 + (g6_s * eps_A)**2) - g4_s * eps_pre - dT_A) < 1e-11
        assert abs(np.sqrt((g6_s * eps_pre)**2 + (g4_s * eps_B)**2) - g6_s * eps_pre - dT_B) < 1e-11
    return g4_s, g6_s

eps_m_nom = 0.112e-2  # 2 * 0.056%
g6_nom_slope = 0.30
g6_nom_grey = 0.60e-3 / eps_m_nom  # 0.5357 K
g6_75_slope = g6_nom_slope / 0.75  # 0.40 K
g6_75_grey = g6_nom_grey / 0.75    # 0.7143 K (0.72 K from rounded 0.54/0.75)
g6_80_slope = g6_nom_slope / 0.80  # 0.375 K
g6_80_grey = g6_nom_grey / 0.80    # 0.6696 K

print("\nConditional Mattoni |g6| bounds (eta_tr=0; conditional on unresolved Fig. 2f B1g tension):")
print(f"  Nominal calibration (100%) : slope-line |g6|<={g6_nom_slope:.3f} K | grey-band |g6|<={g6_nom_grey:.3f} K")
print(f"  Fig. S2 FEM transfer (80%) : slope-line |g6|<={g6_80_slope:.3f} K | grey-band |g6|<={g6_80_grey:.3f} K")
print(f"  Fig. 1e DIC transfer (75%) : slope-line |g6|<={g6_75_slope:.3f} K | grey-band |g6|<={g6_75_grey:.3f} K")

print("\nCoupled E_g pre-strain-corrected bounds (eps_pre = 0.19% * eta_tr):")
for tr_lbl, tr_val in [("100% nominal", 1.00), ("75% Fig.1e transfer", 0.75)]:
    for conv_label, dTA, dTB in [
        ("Slope-line (dTA=0.336, dTB=0.504 mK)", 0.336e-3, 0.504e-3),
        ("Grey-band  (dTA=0.600, dTB=0.900 mK)", 0.600e-3, 0.900e-3),
    ]:
        print(f"  {conv_label} [{tr_lbl}]:")
        for eta_tr in [0.0, 0.5, 1.0]:
            ep = 0.19e-2 * eta_tr
            g4_st, g6_st = solve_coupled_g4_g6(ep, eps_m_nom * tr_val, eps_m_nom * tr_val, dTA, dTB)
            g4_ex, g6_ex = solve_coupled_g4_g6(ep, eps_m_nom * tr_val, eps_m_nom * tr_val, dTA, dTB, g6_ext=1.3, g4_ext=11.0)
            print(f"    eta_tr={eta_tr:.1f}: standalone (g4<={g4_st:.2f} K, g6<={g6_st:.2f} K) | "
                  f"+Jerz/Watson (g4<={g4_ex:.2f} K, g6<={g6_ex:.2f} K)")

# 1.4 Exact E_g TRSB (gamma, gamma') feasible area & B2g-nematic exclusion
def eg_trsb_feasible(g6_max, dc66, rp_max=0.05):
    r_max = DC_OVER_T * (g6_max**2) / dc66
    dT2_min = dc66 / (DC_OVER_T * g6_max)
    x_max = rp_max / (1.0 + rp_max)
    area = 0.5 * r_max * (x_max - 0.5 * x_max**2)
    return r_max, dT2_min, 0.5 * r_max, area

dc66_nem_jerz = DC_OVER_T * (1.30**2)      # 751.4 Pa (PRIMARY Jerzembeck direct)
dc66_nem_ece  = DC_OVER_T * (0.47**2)      # 98.2 Pa  (PRIMARY Jerzembeck ECE)
dc66_nem_m75  = DC_OVER_T * (g6_75_slope**2)  # 71.1 Pa (conditional Mattoni 75%)
dc66_nem_mat  = DC_OVER_T * (0.30**2)      # 40.0 Pa  (conditional Mattoni nominal)
print(f"\nB2g-nematic max dc66: {dc66_nem_jerz:.1f} Pa (PRIMARY Jerzembeck g6<1.30 K: {DC66_BENHABIB/dc66_nem_jerz:.0f}x below Benhabib, "
      f"{DC66_GHOSH/dc66_nem_jerz:.0f}x below Ghosh); {dc66_nem_ece:.1f} Pa (ECE g6<0.47 K); "
      f"{dc66_nem_m75:.1f} Pa (cond. 75% g6<=0.40 K); {dc66_nem_mat:.1f} Pa (cond. nom. g6<=0.30 K)")

print("Exact E_g TRSB feasible (gamma, gamma') domain (Li 2021 r' < 0.05):")
regimes_eg = [
    ("PRIMARY Jerzembeck direct (g6<1.30 K), Benhabib 0.0257 MPa", 1.30, DC66_BENHABIB, 0.0),
    ("PRIMARY Jerzembeck direct (g6<1.30 K), Jerz 0.030 MPa",      1.30, DC66_JERZ_CONS, 0.0),
    ("PRIMARY Jerzembeck ECE    (g6<0.47 K), Jerz 0.030 MPa",      0.47, DC66_JERZ_CONS, 0.0),
    ("PRIMARY Jerzembeck direct (g6<1.30 K), Ghosh 1.146(164) MPa", 1.30, DC66_GHOSH, DC66_GHOSH_ERR),
    ("Cond. Mattoni 75% (eta=0, g6<=0.40 K), Benhabib 0.0257 MPa",  g6_75_slope, DC66_BENHABIB, 0.0),
    ("Cond. Mattoni 75% (eta=0, g6<=0.40 K), Ghosh 1.146(164) MPa", g6_75_slope, DC66_GHOSH, DC66_GHOSH_ERR),
    ("Cond. Mattoni nom (eta=0, g6<=0.30 K), Benhabib 0.0257 MPa",  0.30, DC66_BENHABIB, 0.0),
    ("Cond. Mattoni nom (eta=0, g6<=0.30 K), Ghosh 1.146(164) MPa", 0.30, DC66_GHOSH, DC66_GHOSH_ERR),
]
for label, g6m, dc, dc_err in regimes_eg:
    rm, dt2m, gpm, ar = eg_trsb_feasible(g6m, dc)
    if dc_err > 0:
        rel = dc_err / dc
        print(f"  {label:<61}: r<{rm:.6f}({rm*rel:.6f}), |dT2/de6|>{dt2m:6.0f}({dt2m*rel:.0f}) K, Area={ar:.2e} +/- {ar*rel:.2e}")
    else:
        print(f"  {label:<61}: r<{rm:.6f}, |dT2/de6|>{dt2m:7.1f} K, gp<{gpm:.6f}, Area={ar:.3e}")

# =============================================================================
# PART 2: ALL-ORDERS MIRROR-SYMMETRY OBSTRUCTION & 3-COMPONENT s_pm + id GL
# =============================================================================
print("\n[PART 2] D4h All-Orders Mirror Obstruction & 3-Component s_pm + id GL Bounds")
print("-" * 78)

irreps = {
    "A1g": {"E": 1, "C4":  1, "C2": 1, "s_xz":  1, "s_yz":  1, "s_d1":  1, "s_d2":  1},
    "A2g": {"E": 1, "C4":  1, "C2": 1, "s_xz": -1, "s_yz": -1, "s_d1": -1, "s_d2": -1},
    "B1g": {"E": 1, "C4": -1, "C2": 1, "s_xz":  1, "s_yz":  1, "s_d1": -1, "s_d2": -1},
    "B2g": {"E": 1, "C4": -1, "C2": 1, "s_xz": -1, "s_yz": -1, "s_d1":  1, "s_d2":  1},
}
mirrors = ["s_xz", "s_yz", "s_d1", "s_d2"]
for g1, g2, label in [
    ("A1g", "B1g", "s_pm + id_{x2-y2} (N_s A1g + N_d B1g)"),
    ("B1g", "A2g", "d_{x2-y2} + ig_{xy(x2-y2)}"),
    ("A1g", "B2g", "s + id_{xy}"),
    ("B1g", "B2g", "d_{x2-y2} + id_{xy}"),
    ("A1g", "A2g", "s + ig"),
    ("B2g", "A2g", "d_{xy} + ig"),
]:
    unbroken = [m for m in mirrors if irreps[g1][m] == irreps[g2][m]]
    prod_char = {k: irreps[g1][k] * irreps[g2][k] for k in irreps[g1]}
    prod_name = [k for k, v in irreps.items() if v == prod_char][0]
    kerr_ok = (len(unbroken) == 0)
    assert kerr_ok == (prod_name == "A2g")
    print(f"  {label:<38}: bilinear={prod_name}, unbroken={unbroken}, "
          f"Kerr/Hz(eps=0)={kerr_ok}, dc66(eps=0)={prod_name=='B2g'}, dcB1g(eps=0)={prod_name=='B1g'}")

# Verify internal B2g strain (eps_xy) lifts mirror obstruction for s+id: B2g x B1g = A2g
b2g_x_b1g = {k: irreps["B2g"][k] * irreps["B1g"][k] for k in irreps["A1g"]}
assert b2g_x_b1g == irreps["A2g"]
# Verify [100] B1g strain does NOT lift s_xz/s_yz obstruction for s+id: B1g x B1g = A1g != A2g
b1g_x_b1g = {k: irreps["B1g"][k] * irreps["B1g"][k] for k in irreps["A1g"]}
assert b1g_x_b1g == irreps["A1g"]
print("  Internal strain check: B1g strain preserves s_xz/s_yz (no Kerr/Hz/dc66); B2g strain breaks s_xz/s_yz (B2g x B1g = A2g).")

# Exact 3-component (D1 in B1g, D2,D3 in A1g) critical-subspace reduction verification
def solve_3comp(T, eps, Tc_d=1.4243, Tc2=1.20, Tc3=1.20, g23=0.2243,
                u1=1.0, u2=1.0, u3=1.0, u12=0.1, u13=0.1, u23=0.1,
                w12=0.15, w13=0.15, w23=-0.05, lam12=0.8, lam13=-0.4):
    a1, a2, a3 = T - Tc_d, T - Tc2, T - Tc3
    def energy(v):
        r1, x2, y2, x3, y3 = v
        n1, n2, n3 = r1*r1, x2*x2 + y2*y2, x3*x3 + y3*y3
        f2 = a1*n1 + a2*n2 + a3*n3 + 2.0*g23*(x2*x3 + y2*y3)
        fe = 2.0*eps*(lam12*r1*x2 + lam13*r1*x3)
        f4 = (0.5*u1*n1*n1 + 0.5*u2*n2*n2 + 0.5*u3*n3*n3
              + u12*n1*n2 + u13*n1*n3 + u23*n2*n3
              + w12*n1*(x2*x2 - y2*y2) + w13*n1*(x3*x3 - y3*y3)
              + w23*((x2*x3 + y2*y3)**2 - (x2*y3 - y2*x3)**2))
        return f2 + fe + f4
    best_f, best_v = 0.0, np.zeros(5)
    for s in ([0.05, -0.05, 0.0, 0.05, 0.0], [0.10, 0.0, 0.10, 0.0, -0.10],
              [0.10, -0.05, 0.10, 0.05, -0.10], [0.0, 0.15, 0.0, -0.15, 0.0]):
        res = minimize(energy, s, method="BFGS", options={"gtol": 1e-13})
        if res.fun < best_f:
            best_f, best_v = res.fun, res.x
    return best_f, best_v

c_4d = 0.5
c_4s = 0.5 * (1.0 + 1.0) / 4.0 + (0.1 - 0.05) / 4.0
c_ds = 0.5 * (0.1 + 0.1)
c_J = 0.5 * (0.15 + 0.15)
lam_eff = (0.8 - (-0.4)) / np.sqrt(2.0)
s_sc = (c_4s / c_4d)**0.125
u_eff = 4.0 * c_4d * s_sc**4
ad1, ad2 = 2.0 * s_sc**2, 2.0 / s_sc**2
a_dot_eff = 0.5 * (ad1 + ad2)
alpha_3c = (ad1 - ad2) / (ad1 + ad2)
gam_3c = c_ds / u_eff - 0.5
gp_3c = c_J / u_eff
xm_3c = (1.0 + gam_3c - gp_3c) / (gam_3c - gp_3c)

dC0_3c_ana = (a_dot_eff**2 / (2.0 * u_eff)) * (1.0 - alpha_3c**2 * xm_3c) / (1.0 + gam_3c - gp_3c)
dcB1g_3c_ana = lam_eff**2 / (u_eff * gp_3c)
dTc_de_3c = (2.0 * lam_eff / a_dot_eff) / np.sqrt(1.0 - alpha_3c**2)
dT2_de_3c = (lam_eff / a_dot_eff) * (1.0 + gam_3c - gp_3c) / (gp_3c * np.sqrt(1.0 - (alpha_3c * xm_3c)**2))
ehren_3c = dcB1g_3c_ana / (dC0_3c_ana * dTc_de_3c * dT2_de_3c)
assert abs(ehren_3c - np.sqrt(1 - alpha_3c**2) * np.sqrt(1 - (alpha_3c * xm_3c)**2) / (1 - alpha_3c**2 * xm_3c)) < 1e-12
assert ehren_3c <= 1.0 + 1e-12

dt_3c = 1e-4
f1, _ = solve_3comp(1.4243 - dt_3c, 0.0)
f2, _ = solve_3comp(1.4243 - 2 * dt_3c, 0.0)
dC0_3c_num = -(f2 - 2.0 * f1) / dt_3c**2
assert abs(dC0_3c_num - dC0_3c_ana) / dC0_3c_ana < 1e-8

dc_vals = []
for dT_sub in [5e-3, 1e-3]:
    de = 1e-5
    f0, _ = solve_3comp(1.4243 - dT_sub, 0.0)
    fp, _ = solve_3comp(1.4243 - dT_sub, de)
    fm, _ = solve_3comp(1.4243 - dT_sub, -de)
    dc_vals.append(-(fp - 2.0 * f0 + fm) / de**2)
dcB1g_extrap = dc_vals[1] - (dc_vals[0] - dc_vals[1]) / 4.0
assert abs(dcB1g_extrap - dcB1g_3c_ana) / dcB1g_3c_ana < 1e-4

def exact_2comp_hessian_jumps(alpha, gamma, gp, a_dot=1.0, u=1.0, lam=1.0):
    xm = (1.0 + gamma - gp) / (gamma - gp)
    c2t = -alpha * xm
    s2t = np.sqrt(1.0 - c2t**2)
    a2 = -lam * (1.0 + gamma - gp) / (gp * s2t)
    beta2 = 2.0 * lam / a2
    D0_sq = -a2 * (1.0 + alpha * c2t - beta2 * s2t) / (u * (1.0 + (gamma + gp) * s2t**2))
    x1 = np.sqrt(D0_sq * 0.5 * (1.0 + c2t))
    x2 = -np.sqrt(D0_sq * 0.5 * (1.0 - c2t))
    Y_qq = np.array([
        [a2*(1+alpha) + 3*u*x1**2 + u*(1+2*(gamma+gp))*x2**2, 2*u*(1+2*(gamma+gp))*x1*x2 + 2*lam],
        [2*u*(1+2*(gamma+gp))*x1*x2 + 2*lam, a2*(1-alpha) + 3*u*x2**2 + u*(1+2*(gamma+gp))*x1**2],
    ])
    Y_qs = np.array([u*(1 + 2*(gamma - gp))*x1, u*x2])
    Y_ss = 0.5 * u
    W_q = a_dot * np.array([(1+alpha)*x1, (1-alpha)*x2])
    W_s = 0.5 * a_dot * (1 - alpha)
    dms_dT = W_s - Y_qs @ np.linalg.solve(Y_qq, W_q)
    B_eff = Y_ss - Y_qs @ np.linalg.solve(Y_qq, Y_qs)
    dC2 = dms_dT**2 / B_eff
    C_ab = W_q @ np.linalg.solve(Y_qq, W_q)
    dC0 = (a_dot**2 / (2.0 * u)) * (1.0 - alpha**2 * xm) / (1.0 + gamma - gp)
    dC1 = (a_dot**2 / (2.0 * u)) * (1.0 - alpha**2)**2 / (1.0 + (gamma + gp) * (1.0 - alpha**2))
    r_sl = (2.0 / np.sqrt(1.0 - alpha**2)) / ((1.0 + gamma - gp) / (gp * s2t))
    assert abs((C_ab + dC2) - dC0) < 1e-10 * dC0
    if abs(alpha) < 1e-12:
        assert abs(dC2 / dC1 - r_sl) < 1e-10
    return dC0, dC1, dC2, r_sl

dC0_h, dC1_h, dC2_h, r_h = exact_2comp_hessian_jumps(alpha_3c, gam_3c, gp_3c, a_dot_eff, u_eff, lam_eff)
assert abs(dC0_h - dC0_3c_ana) < 1e-11
for alp_t in [0.0, 0.3, 0.5, -0.5]:
    exact_2comp_hessian_jumps(alp_t, -0.5, 0.02)

c_eff = (c_ds - c_J) / (2.0 * c_4s)
T_BTRS_split = (0.975 * 1.4243 - c_eff * 1.4243) / (1.0 - c_eff)
M_q = np.array([[2.0 * c_4d, c_ds - c_J], [c_ds - c_J, 2.0 * c_4s]])
dC1_split = 1.0 / (2.0 * c_4s)
dC_tot_split = np.ones(2) @ np.linalg.inv(M_q) @ np.ones(2)
dC2_split = dC_tot_split - dC1_split

# Hydrostatic pressure non-splitting with propagated uncertainties (2512.24585)
P_val, P_err = 1.37, 0.03
Tc_P, Tc_P_err = 0.97, 0.02
Tb_P, Tb_P_err = 0.91, 0.04
dT_P = Tc_P - Tb_P
dT_P_err = np.sqrt(Tc_P_err**2 + Tb_P_err**2)
slope_P = dT_P / P_val
slope_P_err = np.sqrt((dT_P_err / P_val)**2 + (dT_P * P_err / P_val**2)**2)
slope_P_95 = slope_P + 1.6448536 * slope_P_err

print(f"\n3-comp critical-subspace reduction: alpha={alpha_3c:.4f}, gam={gam_3c:.4f}, gp={gp_3c:.4f}")
print(f"  dC0/Tc0: analytic={dC0_3c_ana:.6f} vs 3-comp num={dC0_3c_num:.6f}")
print(f"  dc_B1g:  analytic={dcB1g_3c_ana:.6f} vs 3-comp extrap={dcB1g_extrap:.6f}, Ehrenfest ratio={ehren_3c:.6f} <= 1")
print(f"  Finite-strain Hessian jump at T_BTRS: dC2/dC0={dC2_h/dC0_h:.4f}, r_slope={r_h:.4f}")
print(f"  Non-degenerate zero-strain benchmark (Tc_d=0.975 Tc_s): T_BTRS={T_BTRS_split:.4f}, dC2/dC1={100*dC2_split/dC1_split:.1f}%")
print(f"  Hydrostatic pressure splitting (P=1.37(3) GPa): Tc-TBTRS={dT_P*1e3:.0f}+/-{dT_P_err*1e3:.0f} mK -> "
      f"{slope_P*1e3:.1f}+/-{slope_P_err*1e3:.1f} mK/GPa (95% CL <= {slope_P_95*1e3:.1f} mK/GPa vs |dTc/dp|=216 mK/GPa)")

# =============================================================================
# PART 3: EXACT ANISOTROPIC 3D STATIC LKT WITH PROPAGATED UNCERTAINTIES
#         (2611.27240), STEM/WILLA, & NET-FLUX VS COMPENSATED MULTIPOLE SQUID
# =============================================================================
print("\n[PART 3] Anisotropic 3D Static LKT (2611.27240), STEM/Willa & SQUID-muSR Bounds")
print("-" * 78)

for a_chk in [0.0, 0.5, 1.5]:
    val_num, _ = (quad(lambda r: r**2 / (1 + r**2)**2, 0.0, np.inf) if a_chk == 0.0
                  else quad(lambda r: r**2 / (1 + r**2)**2, 0.0, np.inf, weight="cos", wvar=a_chk))
    val_ana = (np.pi / 4.0) * (1.0 - a_chk) * np.exp(-a_chk)
    assert abs(val_num - val_ana) < 1e-10

_U_GL, _W_GL = np.polynomial.legendre.leggauss(200)
_U_GL = 0.5 * (_U_GL + 1.0)
_W_GL = 0.5 * _W_GL

def G_aniso_LKT(t_arr, a_c, eta, pol="c"):
    S = np.sqrt((1.0 - _U_GL**2) / (eta**2) + _U_GL**2)
    inv_S3 = 1.0 / (S**3)
    if pol == "c":
        w_par, w_perp = _U_GL**2, 1.0 - _U_GL**2
    else:
        w_par, w_perp = 0.5 * (1.0 - _U_GL**2), 0.5 * (1.0 + _U_GL**2)
    x = np.outer(a_c * t_arr, 1.0 / S)
    integrand = (w_par[None, :] + w_perp[None, :] * (1.0 - x) * np.exp(-x)) * inv_S3[None, :]
    return (integrand @ _W_GL) / (eta**2)

t_fit_grid = np.linspace(0.0, 10.0, 501)
g_iso_num = G_aniso_LKT(t_fit_grid, 0.03, 1.0, "c")
g_iso_exact = (1.0 / 3.0) + (2.0 / 3.0) * (1.0 - 0.03 * t_fit_grid) * np.exp(-0.03 * t_fit_grid)
assert np.max(np.abs(g_iso_num - g_iso_exact)) < 1e-13
for e_chk in [0.7, 1.5, 2.5]:
    assert abs(G_aniso_LKT(np.array([0.0]), 0.03, e_chk, "c")[0] - 1.0) < 1e-13
    assert abs(G_aniso_LKT(np.array([0.0]), 0.03, e_chk, "ab")[0] - 1.0) < 1e-13

def fit_aniso_LKT_rate(a_c, eta, pol="c", Tmax=10.0, weighted=True):
    tg = np.linspace(0.0, Tmax, 501)
    y = G_aniso_LKT(tg, a_c, eta, pol)
    w = np.exp(-tg / TAU_MU) if weighted else np.ones_like(tg)
    res = minimize_scalar(lambda lam: np.trapezoid(w * (y - np.exp(-lam * tg))**2, tg),
                          bounds=(0.0, 5.0 * a_c * max(1.0, eta) + 1e-5), method="bounded")
    return res.x

# Weighted NLLS refits of Eq. (1) (n=2.5 fixed) directly to 104 vector-extracted points
def eq1_n25(T, lam0, dlam, Tlam):
    return np.where(T < Tlam, lam0 + dlam * (1.0 - np.clip(T / Tlam, 0.0, 1.0)**2.5), lam0)

def eq1_free_n(T, lam0, dlam, Tlam, n):
    return np.where(T < Tlam, lam0 + dlam * (1.0 - np.clip(T / Tlam, 0.0, 1.0)**n), lam0)

print("Weighted NLLS refits to 2611.27240 Fig. 3 (104 vector-extracted points) & 95% CL bounds:")
ratios_val, ratios_err = [], []
for sname in ["A", "B", "C"]:
    sd = KHASANOV_FIG3_DATA[sname]
    fits = {}
    for mode in ["TF", "ZF"]:
        arr = sd[mode]
        Ts, Ls, Ss = arr[:, 0], arr[:, 1], arr[:, 2]
        c_l0, c_dl, c_tl = sd[f"curve_{mode}"]
        popt, pcov_scl = curve_fit(eq1_n25, Ts, Ls, p0=[c_l0, c_dl, c_tl],
                                   sigma=Ss, absolute_sigma=False, bounds=([0, 0, 0.6], [0.08, 0.08, 1.5]))
        chi2 = np.sum(((Ls - eq1_n25(Ts, *popt)) / Ss)**2)
        dof = len(Ts) - 3
        # Assert reproduction of plotted solid fit curves to < 5e-5 us^-1 and < 0.002 K
        assert abs(popt[0] - c_l0) < 5e-5, f"{sname} {mode} Lam0 mismatch"
        assert abs(popt[1] - c_dl) < 5e-5, f"{sname} {mode} dLam mismatch"
        assert abs(popt[2] - c_tl) < 2e-3, f"{sname} {mode} Tlam mismatch"
        # Free-n systematic check
        popt_fn, _ = curve_fit(eq1_free_n, Ts, Ls, p0=[popt[0], popt[1], popt[2], 2.5],
                               sigma=Ss, absolute_sigma=False, bounds=([0, 0, 0.6, 1.0], [0.08, 0.08, 1.5, 8.0]))
        fits[mode] = (popt, np.sqrt(np.diag(pcov_scl)), chi2 / dof, popt_fn)

    (l0t, dlt, tlt), (sl0t, sdlt, stlt), c2t, fn_t = fits["TF"]
    (l0z, dlz, tlz), (sl0z, sdlz, stlz), c2z, fn_z = fits["ZF"]

    rat = dlz / dlt
    sig_rat = rat * np.sqrt((sdlz / dlz)**2 + (sdlt / dlt)**2)
    ratios_val.append(rat)
    ratios_err.append(sig_rat)

    R_iso_w = (fit_aniso_LKT_rate(l0t + dlt, 1.0, "c", 10.0, True)
               - fit_aniso_LKT_rate(l0t, 1.0, "c", 10.0, True)) / dlt
    R_iso_43 = 4.0 / 3.0

    print(f"  Sample {sname} (Tc={sd['Tc']:.2f} K): "
          f"dLam_TF={dlt:.5f}({sdlt*1e5:.0f}) [chi2/dof={c2t:.2f}], "
          f"dLam_ZF={dlz:.5f}({sdlz*1e5:.0f}) [chi2/dof={c2z:.2f}], "
          f"ratio={rat:.3f}+/-{sig_rat:.3f}")
    for r_lbl, R_use in [("wtd 10us", R_iso_w), ("early 4/3", R_iso_43)]:
        mu = dlz - R_use * dlt
        sig = np.sqrt(sdlz**2 + (R_use * sdlt)**2)
        ul95_g = mu + 1.6448536 * sig
        p0 = norm.cdf(-mu / sig)
        ul95_nn = mu + sig * norm.ppf(p0 + 0.95 * (1.0 - p0))
        B_mu, B_sig = mu / (GAMMA_MU * 1e-4), sig / (GAMMA_MU * 1e-4)
        B_ul_g, B_ul_nn = ul95_g / (GAMMA_MU * 1e-4), ul95_nn / (GAMMA_MU * 1e-4)
        print(f"    [{r_lbl:<9}, R={R_use:.4f}]: dLam_SC={mu:+.4f}+/-{sig:.4f} us^-1 (B={B_mu:+.3f}+/-{B_sig:.3f} G) "
              f"-> 95% CL <= {ul95_g:.4f}..{ul95_nn:.4f} us^-1 ({B_ul_g:.3f}..{B_ul_nn:.3f} G)")
    if sname == "A":
        dL_nom = dlz - R_iso_w * dlt
        dL_shift = dlz - R_iso_w * (0.90 * dlt)
        print(f"    [Sensitivity check] -10% shift in Sample A dLam_TF shifts central dLam_SC: "
              f"{dL_nom:.4f} -> {dL_shift:.4f} us^-1 ({dL_shift/dL_nom:.2f}x, confirming why 95% CL propagation is essential)")
    dL_fn = fn_z[1] - R_iso_w * fn_t[1]
    print(f"    [Free-n check] n_TF={fn_t[3]:.2f}, n_ZF={fn_z[3]:.2f} -> central dLam_SC={dL_fn:+.4f} us^-1")

w_r = 1.0 / np.array(ratios_err)**2
mean_rat_w = float(np.sum(w_r * np.array(ratios_val)) / np.sum(w_r))
se_rat_w = float(np.sqrt(1.0 / np.sum(w_r)))
chi2_rat = float(np.sum(w_r * (np.array(ratios_val) - mean_rat_w)**2))
print(f"\nCombined ZF/TF ratio (Samples A-C): weighted mean = {mean_rat_w:.3f} +/- {se_rat_w:.3f} (chi2={chi2_rat:.2f}/2 dof)")

for pol in ["c", "ab"]:
    def f_eta(e):
        return (fit_aniso_LKT_rate(0.035, e, pol) - fit_aniso_LKT_rate(0.015, e, pol)) / 0.02
    e_nom = brentq(lambda e: f_eta(e) - mean_rat_w, 0.5, 5.0)
    e_lo = brentq(lambda e: f_eta(e) - (mean_rat_w - se_rat_w), 0.5, 5.0)
    e_hi = brentq(lambda e: f_eta(e) - (mean_rat_w + se_rat_w), 0.5, 5.0)
    an_nom = fit_aniso_LKT_rate(0.03, e_nom, "ab") / fit_aniso_LKT_rate(0.03, e_nom, "c")
    an_lo = fit_aniso_LKT_rate(0.03, e_hi, "ab") / fit_aniso_LKT_rate(0.03, e_hi, "c")
    an_hi = fit_aniso_LKT_rate(0.03, e_lo, "ab") / fit_aniso_LKT_rate(0.03, e_lo, "c")
    print(f"  Aniso LKT zero-SC match (P_mu || {pol:2s}): eta = {e_nom:.3f} +/- {0.5*(e_hi-e_lo):.3f} [{e_lo:.3f}, {e_hi:.3f}] "
          f"-> Lam_ab/Lam_c = {an_nom:.3f} [{an_lo:.3f}, {an_hi:.3f}]")

# 3.2 STEM bounds on Willa et al. (2011.01941) edge-dislocation TRSB
n_disl_max = 1e11
rho_bar_min = n_disl_max**(-0.5)
print(f"\nWilla et al. (2021) bounds via STEM n_disl < 1e11 m^-2 (rho_bar > {rho_bar_min*1e6:.2f} um):")
for lbl, ell in [("25*b (31.8 nm)", 25 * C_LAT), ("xi_ab (66 nm)", XI_AB), ("3*xi_ab (198 nm)", 3 * XI_AB)]:
    print(f"  ell={lbl:<16}: T_TRSB/T_TRSB* <= {ell/rho_bar_min:.4f}, f_core <= {100*np.pi*ell**2*n_disl_max:.3f}%")
f_meissner_disl = np.pi * LAM_AB**2 * n_disl_max
print(f"  Meissner flux-tube volume fraction pi*lam_ab^2*n_disl <= {100*f_meissner_disl:.3f}%, "
      f"exp(-rho_bar/(2*lam_ab)) = {np.exp(-0.5*rho_bar_min/LAM_AB):.2e}")

# 3.3 Exact Meissner-screened scanning SQUID: net-flux sources vs. compensated multipoles
R_SQ = 1.6e-6
Phi_rms_excess = np.sqrt(0.06**2 - 0.05**2) * 1e-3 * PHI_0
Phi_rms_total = 0.06e-3 * PHI_0

def transfer_base(k, z, R=R_SQ, lam=LAM_AB):
    K = np.sqrt(k*k + 1.0 / (lam*lam))
    kr = k * R
    loop_f = 1.0 if kr < 1e-8 else 2.0 * j1(kr) / kr
    return np.pi * R*R * loop_f * (K / (k + K)) * np.exp(-k * z)

def transfer_vortex(k, z, R=R_SQ, lam=LAM_AB):
    return transfer_base(k, z, R, lam) / (1.0 + (k * lam)**2)

def vortex_flux(r, z):
    val, _ = quad(lambda k: (k / (2.0 * np.pi)) * j0(k * r) * transfer_vortex(k, z), 0.0, 20.0 / z, limit=200)
    return val

v_peak_16 = vortex_flux(0.0, 1.6e-6)
v_fwhm_16 = 2.0 * brentq(lambda r: vortex_flux(r, 1.6e-6) - 0.5 * v_peak_16, 0.0, 10e-6) * 1e6
assert abs(v_peak_16 - 0.25) < 0.01 and abs(v_fwhm_16 - 3.8) < 0.25
print(f"\nHicks single-vortex calibration (z=1.6 um): peak={v_peak_16:.4f} Phi_0, FWHM={v_fwhm_16:.2f} um")

dLam_ref = 0.02
Phi_s_2512 = 0.01 * PHI_0
n_s_2512 = dLam_ref / (GAMMA_MU * Phi_s_2512)
print(f"2512.24585 line 147 net-flux parameterization (dLam=0.02 us^-1, Phi_s=0.01 Phi_0): "
      f"n_s={n_s_2512:.3e} m^-2, d_eff={n_s_2512**(-0.5)*1e6:.3f} um")

for z_um in [1.5, 2.0]:
    z = z_um * 1e-6
    I_mono, _ = quad(lambda k: (k / (2.0 * np.pi)) * transfer_vortex(k, z)**2, 0.0, 20.0 / z, limit=200)
    I_comp0, _ = quad(lambda k: (k / (2.0 * np.pi)) * (transfer_base(k, z) * (k*LAM_AB)**2 / (1.0 + (k*LAM_AB)**2)**2)**2,
                      0.0, 20.0 / z, limit=200)
    I_quad = 0.5 * I_comp0
    rms_mono = np.sqrt(n_s_2512 * I_mono) * Phi_s_2512
    rms_comp0 = np.sqrt(n_s_2512 * I_comp0) * Phi_s_2512
    rms_quad = np.sqrt(n_s_2512 * I_quad) * Phi_s_2512
    Phi_s_max_ex = (Phi_rms_excess**2) / ((dLam_ref / GAMMA_MU) * I_mono)
    Phi_s_max_tot = (Phi_rms_total**2) / ((dLam_ref / GAMMA_MU) * I_mono)
    d_eff_max_ex = (dLam_ref / (GAMMA_MU * Phi_s_max_ex))**(-0.5)
    d_eff_max_tot = (dLam_ref / (GAMMA_MU * Phi_s_max_tot))**(-0.5)
    print(f"  z={z_um:.1f} um: sqrt(I_mono)={np.sqrt(I_mono)*1e6:.3f} um")
    print(f"    Net-flux monopole (0.01 Phi_0): rms={rms_mono/PHI_0*1e3:.2f} mPhi_0 "
          f"({rms_mono/Phi_rms_excess:.0f}x excess, {rms_mono/Phi_rms_total:.0f}x total)")
    print(f"    Net-flux limits: excess -> Phi_s<={Phi_s_max_ex/PHI_0:.2e} Phi_0 (d_eff<={d_eff_max_ex*1e9:.1f} nm); "
          f"total -> Phi_s<={Phi_s_max_tot/PHI_0:.2e} Phi_0 (d_eff<={d_eff_max_tot*1e9:.1f} nm)")
    print(f"    Compensated 2D multipoles (Phi_net=0, same core scale 0.01 Phi_0): "
          f"m=0 core-ring rms={rms_comp0/PHI_0*1e3:.3f} mPhi_0 ({np.sqrt(I_mono/I_comp0):.1f}x suppressed); "
          f"m=2 cloverleaf rms={rms_quad/PHI_0*1e3:.3f} mPhi_0 ({np.sqrt(I_mono/I_quad):.1f}x suppressed)")

# Exact Meissner-screened 3D random dipoles & Walstedt-Walker check
def dipole_squid_rms(n_3D, m_mag, z, R=R_SQ, lam=LAM_AB):
    mz2 = (m_mag**2) / 3.0
    def integ(k):
        K = np.sqrt(k*k + 1.0 / (lam*lam))
        kr = k * R
        loop_f = 1.0 if kr < 1e-8 else 2.0 * j1(kr) / kr
        Phi_k = np.pi * R*R * loop_f * MU_0 * (k*k / (k + K)) * np.exp(-k * z)
        return (k / (2.0 * np.pi)) * (Phi_k**2) / (2.0 * K)
    val, _ = quad(integ, 0.0, 20.0 / z, limit=200)
    return np.sqrt(n_3D * mz2 * val)

assert abs((15.0 / (32.0 * np.pi)) * (4.0 * np.pi)**2 - 15.0 * np.pi / 2.0) < 1e-12

c_800ppm = 800e-6
n_3D_800ppm = c_800ppm / V_PER_RU
pref_WW = (8.0 * np.pi**2) / (9.0 * np.sqrt(3.0))
C_WW = pref_WW * (MU_0 / (4.0 * np.pi)) * GAMMA_MU
a_WW = C_WW * n_3D_800ppm * MU_B
rms_800_15 = dipole_squid_rms(n_3D_800ppm, MU_B, 1.5e-6)
rms_800_20 = dipole_squid_rms(n_3D_800ppm, MU_B, 2.0e-6)
print(f"\n2611.27240 dilute 800 ppm 1-mu_B dipoles (n_3D={n_3D_800ppm:.2e} m^-3):")
print(f"  Walstedt-Walker: a={a_WW:.4f} us^-1, Lam_ZF=4a/3={4.0/3.0*a_WW:.4f} us^-1")
print(f"  SQUID rms: {rms_800_15/PHI_0*1e3:.3e} mPhi_0 (z=1.5 um, {Phi_rms_excess/rms_800_15:.0f}x below bound), "
      f"{rms_800_20/PHI_0*1e3:.3e} mPhi_0 (z=2.0 um)")

a_tgt = 0.015  # us^-1 -> Lam_ZF = 4a/3 = 0.02 us^-1
for z_um in [1.5, 2.0]:
    z = z_um * 1e-6
    r_unit = dipole_squid_rms(1.0, 1.0, z)
    m_max = (Phi_rms_excess**2) / ((a_tgt / C_WW) * (r_unit**2))
    n_3D_min = a_tgt / (C_WW * m_max)
    print(f"  3D dipole bound (z={z_um:.1f} um, Lam_ZF=0.02 us^-1): m<={m_max/MU_B:.0f} mu_B, "
          f"n_3D>={n_3D_min:.2e} m^-3 (d_3D<={n_3D_min**(-1/3)*1e9:.1f} nm)")

# =============================================================================
# PART 4: ELECTRODYNAMIC AUDIT OF JOSEPHSON MICRORINGS (2504.19361) & KERR (0607539)
# =============================================================================
print("\n[PART 4] Josephson Microring Electrodynamics (2504.19361) & Polar Kerr Skin Depth")
print("-" * 78)

B_HICKS = 0.02        # G (Hicks 2010: 0.2% of 10 G MS)
B_ZLI = 0.56e-3       # G (Z. Li 2026: 0.56 mG)
I_SR_LAYER = 2.6e-6   # A/layer (Stone-Roy limit)
F_COND_0 = 159.0      # J/m^3 (B_c(0) = 20.0 mT)

ring_data = [
    ("Ring 1", 0.486e-6, 1.01e-6, 0.25e-6, 1.40,  80e-6, 80e-6, 0.24, 0.21, 0.28, 4.79e-3, 1.78e-3, 0.80),
    ("Ring 2", 0.608e-6, 1.20e-6, 0.45e-6, 1.35, 136e-6, 68e-6, 0.16, 0.10, 0.29, 3.37e-3, 1.46e-3, 0.80),
    ("Ring 3", 0.531e-6, 1.26e-6, 0.70e-6, 1.50,  70e-6, 70e-6, None, None, None, None,    None,    0.80),
]

for name, Din, Dout, t, Tc, Ic_800, Ic_1K, phi_n, phi_lo, phi_hi, dB_obs, B_half, T_m in ring_data:
    r_in, r_out = 0.5 * Din, 0.5 * Dout
    r_avg, w = 0.5 * (r_in + r_out), r_out - r_in
    A_eff = np.pi * r_in * r_out
    dB_geom = PHI_0 / A_eff
    lam_T = LAM_AB / np.sqrt(1.0 - (T_m / Tc)**4)
    r_gmd = 0.2235 * (w + t)
    L_geo = MU_0 * r_avg * (np.log(8.0 * r_avg / r_gmd) - 2.0)
    L_kin_T = MU_0 * lam_T**2 * (2.0 * np.pi * r_avg) / (w * t)
    L_tot = L_geo + L_kin_T
    beta_L = 2.0 * L_tot * (0.5 * Ic_800) / PHI_0
    N_lay = t / D_LAYER
    print(f"  {name}: A_eff={A_eff*1e12:.4f} um^2, dB_geom={dB_geom*1e3:.2f} mT, "
          f"L_geo={L_geo*1e12:.2f} pH, L_kin={L_kin_T*1e12:.2f} pH, L_tot={L_tot*1e12:.2f} pH, beta_L(800mK)={beta_L:.3f}")
    if phi_n is not None:
        B_obs_n = (phi_n * dB_obs) * 1e4
        B_obs_lo, B_obs_hi = (phi_lo * dB_obs) * 1e4, (phi_hi * dB_obs) * 1e4
        B_geo_n = (phi_n * PHI_0 / A_eff) * 1e4
        B_geo_lo, B_geo_hi = (phi_lo * PHI_0 / A_eff) * 1e4, (phi_hi * PHI_0 / A_eff) * 1e4
        I_geo_n = phi_n * PHI_0 / L_geo
        I_geo_lo = phi_lo * PHI_0 / L_geo
        I_tot_n = phi_n * PHI_0 / L_tot
        I_tot_lo = phi_lo * PHI_0 / L_tot
        V_ring = np.pi * (r_out**2 - r_in**2) * t
        red_t = (1.0 - (T_m / Tc)**2)**2
        E_Z_Hicks = (B_HICKS * 1e-4 * B_half / MU_0) * V_ring
        E_Z_ZLi = (B_ZLI * 1e-4 * B_half / MU_0) * V_ring
        E_DW = F_COND_0 * red_t * (XI_AB * w * t)
        E_J_800 = PHI_0 * (0.5 * Ic_800) / (2.0 * np.pi)
        E_J_1K = PHI_0 * (0.5 * Ic_1K) / (2.0 * np.pi)
        print(f"    Prong 1 (flux, Phi_int={phi_n:.2f} [{phi_lo:.2f}..{phi_hi:.2f}] Phi_0): "
              f"B_int = {B_obs_n:.1f} [{B_obs_lo:.1f}..{B_obs_hi:.1f}] G (obs dB={dB_obs*1e3:.2f} mT) to "
              f"{B_geo_n:.1f} [{B_geo_lo:.1f}..{B_geo_hi:.1f}] G (A_eff)")
        print(f"            ratios vs Hicks (0.02 G): {B_obs_n/B_HICKS:.0f}x-{B_geo_n/B_HICKS:.0f}x "
              f"(1-sig low >= {B_obs_lo/B_HICKS:.0f}x); vs Z.Li (0.56 mG): {B_obs_n/B_ZLI:.0f}x-{B_geo_n/B_ZLI:.0f}x")
        print(f"            I_geo={I_geo_n*1e6:.0f} uA (1-sig low {I_geo_lo*1e6:.0f} uA; {I_geo_n/Ic_800:.1f}x Ic_800mK, "
              f"{100*I_geo_n/(N_lay*I_SR_LAYER):.1f}% SR); I_tot={I_tot_n*1e6:.0f} uA ({I_tot_n/Ic_800:.1f}x Ic_800mK, {I_tot_n/Ic_1K:.1f}x Ic_1K)")
        print(f"    Prong 2 (Zeeman at B_half={B_half*1e3:.2f} mT vs barriers): "
              f"E_Z(Hicks)={E_Z_Hicks/K_B:.1f} K, E_Z(Z.Li)={E_Z_ZLi/K_B:.2f} K vs "
              f"E_J(800mK)={E_J_800/K_B:.1f} K ({E_J_800/E_Z_Hicks:.0f}x Hicks / {E_J_800/E_Z_ZLi:.0f}x Z.Li), "
              f"E_DW={E_DW/K_B:.0f} K ({E_DW/E_Z_Hicks:.0f}x Hicks / {E_DW/E_Z_ZLi:.0f}x Z.Li)")

# Polar Kerr optical skin depth at lambda = 1550 nm (Xia et al. PRL 2006, R=60%, |n_tilde|=3)
lam_opt = 1550.0
R_opt, n_abs = 0.60, 3.0
n_re = (n_abs**2 + 1.0) * (1.0 - R_opt) / (2.0 * (1.0 + R_opt))
k_im = np.sqrt(n_abs**2 - n_re**2)
assert abs(((n_re - 1.0)**2 + k_im**2) / ((n_re + 1.0)**2 + k_im**2) - R_opt) < 1e-12
delta_I = lam_opt / (4.0 * np.pi * k_im)
delta_E = lam_opt / (2.0 * np.pi * k_im)
print(f"\nPolar Kerr optical depth (1550 nm, R=0.60, |n|=3.0): n={n_re:.3f}, k={k_im:.3f} -> "
      f"delta_I={delta_I:.1f} nm, delta_E={delta_E:.1f} nm (LE-muSR surface magnetism: 10-70 nm)")

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s.")
print("=" * 78)
sys.exit(0)
