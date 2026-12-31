#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons PC-000825 (PC-825, Revision 2):
"Why some subducting slabs stagnate in Earth's mantle transition zone and
uppermost lower mantle."

Requirements satisfied:
  - Python 3 stdlib + numpy + scipy ONLY
  - 100% offline (zero network calls, zero external workspace file dependencies)
  - Runtime < 15 seconds
  - Embeds compact verified primary datasets with exact source provenance
  - Exact continuum thermal/layer quadrature (96-pt Gauss-Legendre + piecewise
    exact-endpoint integration), exact DP permutation Mann-Whitney p-values
    accounting for ties, exact 3-layer finite-mantle linear Stokes RT solver
    verified against closed-form analytical Green's function, and dual-labelling
    Goes et al. (2017) Fig. 4 statistical audit with explicit assertions.
"""

import math
import time
import numpy as np
from scipy import optimize, special, stats

t_start = time.perf_counter()

# ==============================================================================
# EMBEDDED PRIMARY DATASETS (Verbatim from opened published sources)
# ==============================================================================

# 1. Chanyshev et al. (2022, Nature 601:69-73, doi:10.1038/s41586-021-04157-z)
#    Corrected multi-anvil equilibrium brackets for Mg2SiO4 Rw <-> Brg + Pe
#    (n = 46 points; archived verbatim in Dong et al. 2025 Zenodo archive
#    doi:10.5281/zenodo.14188625, file data/literature/data-mg2sio4-c22-corrected.csv).
#    Columns: (T_K, P_GPa, phase_id) where 1 = Ringwoodite (Rw), 2 = Bridgmanite+Periclase (Brg+Pe).
CHANYSHEV_2022_MA = [
    (1238.0, 22.9454, 1), (1238.0, 22.9551, 1), (1239.0, 23.2755, 1),
    (1240.0, 24.1685, 2), (1292.0, 23.5472, 1), (1345.0, 23.7018, 2),
    (1344.0, 23.4011, 1), (1397.0, 23.5747, 1), (1450.0, 23.5538, 1),
    (1451.0, 23.8737, 2), (1450.0, 23.6799, 2), (1450.0, 23.4860, 1),
    (1557.0, 23.7916, 2), (1556.0, 23.3556, 1), (1556.0, 23.4428, 1),
    (1557.0, 23.6754, 2), (1557.0, 23.5591, 1), (1556.0, 23.5494, 1),
    (1610.0, 23.6239, 1), (1610.0, 23.8273, 2), (1610.0, 23.5367, 1),
    (1610.0, 23.6336, 2), (1663.0, 23.7269, 2), (1663.0, 23.5429, 1),
    (1663.0, 23.6107, 1), (1663.0, 23.6882, 2), (1717.0, 23.6259, 2),
    (1717.0, 23.6259, 2), (1716.0, 23.5194, 1), (1770.0, 23.4759, 1),
    (1770.0, 23.7374, 2), (1824.0, 23.6255, 2), (1823.0, 23.3835, 1),
    (1824.0, 23.5190, 2), (1877.0, 23.3969, 1), (1877.0, 23.4937, 2),
    (1931.0, 23.3031, 1), (1931.0, 23.4290, 2), (1984.0, 23.1604, 1),
    (1984.0, 23.3540, 1), (1985.0, 23.5378, 2), (1985.0, 23.4894, 2),
    (2038.0, 23.0072, 1), (2038.0, 23.1717, 1), (2038.0, 23.3654, 2),
    (2038.0, 23.2589, 1),
]

# 2. Global 56-segment subduction catalog (Syracuse et al. 2010 PEPI Table 2 /
#    van Keken & Wilson 2023 Zenodo doi:10.5281/zenodo.14854311, Table2_Syracuse2010_updated.pdf).
#    Columns: (id, name, goes_zone, dip_deg, Vc_mm_yr, Age_Ma, vz_km_Myr, Phi_km, upper_plate)
SLABS_56 = [
    (9,  "Colombia/Ecuador",   "COL", 35.5,  60.0,  15.0,  34.9,   520, "C"),
    (10, "N Peru gap",         "PER",  9.2,  69.5,  29.0,  11.2,   320, "C"),
    (11, "C Peru gap",         "PER", 14.0,  66.7,  33.9,  16.1,   550, "C"),
    (12, "Peru",               "PER", 27.1,  65.1,  42.1,  29.7,  1250, "C"),
    (13, "N Chile",            "CHI", 31.9,  79.0,  46.1,  41.8,  1930, "C"),
    (14, "NC Chile",           "CHI", 22.8,  77.4,  42.8,  29.9,  1280, "C"),
    (15, "C Chile gap",        "CHI", 12.7,  73.8,  37.7,  16.3,   610, "C"),
    (16, "C Chile",            "CHI", 29.4,  71.6,  32.4,  35.2,  1140, "C"),
    (17, "SC Chile",           "CHI", 37.3,  74.7,  23.5,  45.2,  1060, "C"),
    (18, "S Chile",            "CHI", 47.0,  74.9,  10.3,  54.8,   560, "C"),
    (5,  "Mexico",             "MEX", 49.7,  47.0,  10.0,  35.8,   360, "C"),
    (6,  "Guatemala/ElSal",    "COC", 62.0,  66.9,  17.4,  59.1,  1030, "C"),
    (7,  "Nicaragua",          "COC", 62.1,  71.1,  27.0,  62.9,  1700, "C"),
    (8,  "Costa Rica",         "COC", 61.5,  75.4,  27.0,  66.2,  1790, "C"),
    (3,  "N Cascadia",         "CAS", 32.6,  40.0,  10.0,  21.5,   220, "C"),
    (4,  "C Cascadia",         "CAS", 30.0,  30.0,  10.0,  15.0,   150, "C"),
    (2,  "Alaska",             "ALA", 35.8,  49.0,  47.0,  28.6,  1350, "C"),
    (1,  "Alaska Peninsula",   "ALA", 45.8,  59.0,  52.2,  42.3,  2210, "C"),
    (55, "E Aleutians",        "ALE", 47.6,  64.2,  55.3,  47.4,  2620, "C"),
    (54, "C Aleutians",        "ALE", 50.5,  63.4,  55.9,  49.0,  2740, "C"),
    (53, "W Aleutians",        "ALE", 58.5,  50.2,  56.1,  42.8,  2400, "C"),
    (52, "Kamchatka",          "KAM", 50.2,  75.1,  95.0,  57.7,  5480, "C"),
    (51, "N Kurile",           "KUR", 47.8,  78.3, 105.0,  58.0,  6090, "C"),
    (50, "S Kurile",           "KUR", 47.1,  77.4, 110.0,  56.7,  6240, "C"),
    (49, "Hokkaido",           "KUR", 44.8,  74.7, 115.0,  52.6,  6050, "C"),
    (48, "N Honshu",           "HON", 31.4,  81.6, 130.0,  42.5,  5520, "C"),
    (47, "C Honshu",           "HON", 35.8,  82.7, 130.0,  48.3,  6280, "C"),
    (43, "Izu",                "IZU", 47.2,  45.6, 135.0,  33.5,  4520, "O"),
    (42, "Bonin",              "IZU", 65.0,  31.6, 145.0,  28.6,  4150, "O"),
    (41, "N Marianas",         "MAR", 67.3,  15.3, 150.0,  14.1,  2120, "O"),
    (40, "S Marianas",         "MAR", 61.5,  50.0, 150.0,  43.9,  6590, "O"),
    (46, "Nankai",             "NAN", 30.1,  43.0,  20.0,  21.6,   430, "C"),
    (44, "Kyushu",             "RYU", 56.2,  72.0,  27.0,  59.9,  1620, "C"),
    (45, "Ryukyu",             "RYU", 44.4,  69.5,  43.0,  48.6,  2090, "C"),
    (39, "N Philippines",      "PHI", 53.7,  87.7,  32.4,  70.7,  2290, "C"),
    (38, "S Philippines",      "PHI", 71.1,  69.0,  59.8,  65.3,  3900, "C"),
    (31, "New Britain",        "NBR", 68.5, 100.4,  25.0,  93.4,  2340, "O"),
    (32, "Solomon",            "SOL", 71.2,  93.6,  31.0,  88.6,  2750, "O"),
    (33, "N Vanuatu",          "VAN", 72.1,  51.8,  44.0,  49.3,  2170, "O"),
    (34, "S Vanuatu",          "VAN", 68.9, 112.7,  50.0, 105.1,  5260, "O"),
    (35, "Tonga",              "TON", 55.2, 165.8, 110.0, 136.1, 14980, "O"),
    (36, "Kermadec",           "KER", 61.7,  64.6, 105.0,  56.9,  5970, "O"),
    (37, "New Zealand",        "NZL", 61.2,  30.4, 100.0,  26.6,  2660, "C"),
    (23, "N Sumatra",          "SUM", 49.4,  41.5,  48.3,  31.5,  1520, "C"),
    (24, "C Sumatra",          "SUM", 46.9,  40.0,  54.8,  29.2,  1600, "C"),
    (25, "S Sumatra",          "SUM", 48.7,  48.7,  70.0,  36.6,  2560, "C"),
    (26, "Sunda Strait",       "SUM", 47.8,  61.0,  85.0,  45.2,  3840, "C"),
    (27, "Java",               "JAV", 50.5,  67.8, 110.0,  52.3,  5760, "C"),
    (28, "Bali/Lombok",        "JAV", 51.5,  69.8, 135.0,  54.6,  7380, "C"),
    (29, "W Banda Sea",        "JAV", 53.6,  73.6, 100.0,  59.2,  5920, "C"),
    (30, "E Banda Sea",        "JAV", 55.4,  25.3, 100.0,  20.8,  2080, "C"),
    (19, "N Lesser Antilles",  "ANT", 51.6,  17.6,  85.0,  13.8,  1170, "O"),
    (20, "S Lesser Antilles",  "ANT", 54.1,  17.9,  85.0,  14.5,  1230, "O"),
    (21, "Scotia",             "SCO", 65.1,  60.8,  59.1,  55.1,  3260, "O"),
    (22, "Aegean",             "HEL", 31.8,  15.0, 199.9,   7.9,  1580, "C"),
    (56, "Calabria",           "CAL", 38.1,  45.0, 190.0,  27.8,  5280, "O"),
]

# 3. Global 19-zone subduction morphology & 50-Myr trench retreat catalog
#    Extracted directly from PDF vector bar geometry of Goes, Agrusta, van Hunen & Garel
#    (2017, Geosphere 13(3):644-664, Fig. 4, PDF p. 7 / journal p. 650).
#    Columns: (zone_code, fig4_bar_class, D_ret_50Myr_km, flat_len_km)
#    fig4_bar_class reflects Goes et al. (2017) Fig. 4 and text verbatim:
#      - "flat_TZ"      : bright red trench bar ("flat in TZ"), 9 zones
#      - "pen_LM_query" : blue trench bar ("penetrating"), named among penetrating slabs
#                         on PDF p. 7, with queried light-red "flat in LM?" bar in right panel
#                         (JAV, KER; 2 zones)
#      - "penetrating"  : blue trench bar ("penetrating") only, 8 zones
#    Note: For Scotia (SCO), Fig. 4 caption explicitly states "no length can be estimated"
#    (drawn with a dashed "?" placeholder), hence flat_len_km = None.
GOES_2017_FIG4 = [
    ("IZU", "flat_TZ",      1699.5,  998.9),
    ("SCO", "flat_TZ",      1600.0,   None),
    ("TON", "flat_TZ",      1360.8, 1299.5),
    ("CAS", "flat_TZ",      1314.3,  998.9),
    ("HON", "flat_TZ",      1225.4, 1600.0),
    ("KUR", "flat_TZ",      1125.9, 1200.0),
    ("JAV", "pen_LM_query", 1100.5, 2000.0),
    ("ANT", "penetrating",  1001.1,    0.0),
    ("ALE", "flat_TZ",       891.0,  800.0),
    ("KER", "pen_LM_query",  850.8,  800.0),
    ("CHI", "flat_TZ",       700.5,  899.5),
    ("CAL", "flat_TZ",       649.7,  499.5),
    ("MAR", "penetrating",   649.7,    0.0),
    ("PER", "penetrating",   300.5,    0.0),
    ("SUM", "penetrating",   300.5,    0.0),
    ("HEL", "penetrating",   249.7,    0.0),
    ("KAM", "penetrating",   249.7,    0.0),
    ("ALA", "penetrating",   220.1,    0.0),
    ("COC", "penetrating",    99.4,    0.0),
]

assert len(CHANYSHEV_2022_MA) == 46
assert len(SLABS_56) == 56
assert len(GOES_2017_FIG4) == 19
assert sum(1 for r in GOES_2017_FIG4 if r[1] == "flat_TZ") == 9
assert sum(1 for r in GOES_2017_FIG4 if r[1] == "pen_LM_query") == 2
assert sum(1 for r in GOES_2017_FIG4 if r[1] == "penetrating") == 8

# ==============================================================================
# PHYSICAL CONSTANTS (Strictly from opened primary sources)
# ==============================================================================
KAPPA = 1.0e-6               # m^2/s (Agrusta 2018 Table 1; Shen 2026 Methods)
SEC_MYR = 365.25 * 86400.0 * 1.0e6
T_SURF = 273.0               # K (Agrusta 2018 Table 1)
T_POT_MANTLE = 1573.0        # K (1300 C; Goes 2017; Agrusta 2018; Li 2026)
G_ADIAB = 0.4                # K/km (Shen 2026 Methods)
T_AMB_660 = T_POT_MANTLE + G_ADIAB * 660.0  # 1837.0 K
RHO_660 = 4000.0             # kg/m^3 (Goes 2017; PREM 660- = 3992)
G_660 = 10.0                 # m/s^2 (PREM at 660 km)
DP_DZ = RHO_660 * G_660 * 1.0e-6  # 0.040 GPa/km
ALPHA_MTZ = 2.7e-5           # K^-1 (Ballmer 2015: 3.0e-5 UM -> 2.5e-5 at 660 km)

# Published phase & compositional density jumps:
DRHO_PS_OL = 350.0           # kg/m^3 (100% ol; Goes 2017; Agrusta 2017/2018)
DRHO_PS_PYR = 220.0          # kg/m^3 (pyrolite ~60% ol; Goes 2017)
DRHO_PS_HZ = 275.0           # kg/m^3 (harzburgite ~78.5% ol: 0.785 * 350 = 275)
DRHO_AB_OL_FRAC = 0.60       # Chanyshev 2022: 40% RAP, 60% AB
DRHO_AB_OPX_HZ = 57.0        # kg/m^3 (~22 vol% MgSiO3 opx->ak->brg in hz)
# Ballmer 2015 Methods (after Xu et al. 2008): pyrolite = 0.20 basalt + 0.80 harzburgite
DRHO_BAS_MTZ, DRHO_HZ_MTZ = +88.0, -22.0
DRHO_BAS_660_720, DRHO_HZ_660_720 = -281.6, +70.4
DRHO_BAS_LM, DRHO_HZ_LM = +101.2, -25.3
L_PGT_EQ = 60.0              # km (660-720 km equilibrium garnetite buoyancy window)

# ==============================================================================
# SECTION 1: SHI ET AL. (2026) BENCHMARK & MASS-CONSERVATION IDENTITY
# ==============================================================================
print("=" * 78)
print("SECTION 1: SHI ET AL. (2026) BENCHMARK & MASS-CONSERVATION IDENTITY")
print("=" * 78)

# 1A. Benchmark: Shi et al. (2026, Nat. Commun. 17:8698, Fig. 5c-d) isothermal 100-km column
dT_shi = 560.0  # 1560 K ambient adiabat vs 1000 K stagnant slab adiabat
drho_th_shi = RHO_660 * ALPHA_MTZ * dT_shi  # 60.48 kg/m^3
drho_net_shi = drho_th_shi + DRHO_HZ_MTZ    # 38.48 kg/m^3
W_down_shi = drho_net_shi * 100.0           # 3848.0 kg/m^3 * km
dR_10km_shi = (DRHO_PS_HZ * 10.0) / W_down_shi
dz_dry_equiv_shi = 0.275 * W_down_shi / DRHO_PS_HZ
print("Shi et al. (2026) isothermal 100-km hz benchmark (dT=560 K):")
print(f"  drho_thermal = +{drho_th_shi:.2f}, drho_comp_hz = {DRHO_HZ_MTZ:+.1f}, net = +{drho_net_shi:.2f} kg/m^3")
print(f"  100-km downward load W_down = {W_down_shi:.1f} kg/m^3*km")
print(f"  +10 km hydrous RBP jump: computed Delta_R = +{dR_10km_shi*100:.2f}% (Shi published: 97.5% - 27.5% = +70.0%)")
print(f"  Dry R0=27.5% equivalent phase depression: dz_dry = {dz_dry_equiv_shi:.2f} km")
assert abs(dR_10km_shi - 0.700) < 0.02, "Failed Shi et al. (2026) 10-km benchmark!"

# 1B. Algebraic mass-conservation cancellation in 660-720 km window
assert abs(0.20 * DRHO_BAS_MTZ + 0.80 * DRHO_HZ_MTZ) < 1e-12
assert abs(0.20 * DRHO_BAS_660_720 + 0.80 * DRHO_HZ_660_720) < 1e-12
assert abs(0.20 * DRHO_BAS_LM + 0.80 * DRHO_HZ_LM) < 1e-12
for lbl, hb, hhz in [
    ("Exact 20/80 oceanic lithosphere (7 km bas + 28 km hz)", 7.0, 28.0),
    ("Zhu 2026 layering (7 km bas + 30 km hz)",               7.0, 30.0),
    ("Shen 2026 layering (7 km bas + 53 km hz)",              7.0, 53.0),
    ("Oceanic plateau (20 km bas + 30 km hz)",               20.0, 30.0),
    ("Shi 2026 segregated pocket (f=0.75, 40 km)",           30.0, 10.0),
]:
    I_dir = L_PGT_EQ * (hb * (-DRHO_BAS_660_720) + hhz * (-DRHO_HZ_660_720))
    I_alg = L_PGT_EQ * (-DRHO_BAS_660_720) * (hb - 0.25 * hhz)
    f_slab = hb / (hb + hhz)
    I_f = L_PGT_EQ * 352.0 * (hb + hhz) * (f_slab - 0.20)
    assert abs(I_dir - I_alg) < 1e-9 and abs(I_dir - I_f) < 1e-9
    print(f"  {lbl:55s}: f={f_slab:.2f}, h_b-0.25*h_hz={hb-0.25*hhz:+6.2f} km -> I_comp={I_alg:+9.0f} kg/m^3*km^2")

# ==============================================================================
# SECTION 2: DRY POST-SPINEL BOUNDARY AUDIT (CHANYSHEV 2022, DONG 2025, ISHII 2026)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 2: DRY POST-SPINEL BOUNDARY AUDIT (CHANYSHEV 2022, DONG 2025, ISHII 2026)")
print("=" * 78)

T_ch = np.array([p[0] for p in CHANYSHEV_2022_MA])
P_ch = np.array([p[1] for p in CHANYSHEV_2022_MA])
y_ch = np.array([1 if p[2] == 2 else 0 for p in CHANYSHEV_2022_MA])

def nll_lin(th):
    P0, g, k = th
    z = k * (P_ch - (P0 + g * (T_ch - 1800.0)))
    return float(np.sum(np.logaddexp(0.0, -np.where(y_ch == 1, z, -z))))

res_lin = optimize.minimize(nll_lin, [23.4, -0.0005, 50.0], method="Nelder-Mead", options={"maxiter": 8000})
P0_l, g_l, _ = res_lin.x
mis_lin = int(np.sum((P_ch > P0_l + g_l * (T_ch - 1800.0)) != (y_ch == 1)))

def nll_quad(th):
    P0, g1, g2, k = th
    dT = (T_ch - 1800.0) / 1000.0
    z = k * (P_ch - (P0 + g1 * dT + 0.5 * g2 * dT**2))
    return float(np.sum(np.logaddexp(0.0, -np.where(y_ch == 1, z, -z)))) + 1e-4 * (g1**2 + g2**2)

res_quad = optimize.minimize(nll_quad, [23.4, -0.5, -1.5, 40.0], method="Nelder-Mead", options={"maxiter": 12000})
P0_q, g1_q, g2_q, _ = res_quad.x
dT_ch = (T_ch - 1800.0) / 1000.0
mis_quad = int(np.sum((P_ch > P0_q + g1_q * dT_ch + 0.5 * g2_q * dT_ch**2) != (y_ch == 1)))
print("Chanyshev (2022) n=46 MA brackets:")
print(f"  Linear fit:    P0(1800K)={P0_l:.4f} GPa, slope={g_l*1000:.3f} MPa/K, misclassified={mis_lin}/46")
print(f"  Quadratic fit: P0(1800K)={P0_q:.4f} GPa, gamma(1500K)={g1_q-0.3*g2_q:.3f}, gamma(1800K)={g1_q:.3f}, gamma(2000K)={g1_q+0.2*g2_q:.3f} MPa/K, misclassified={mis_quad}/46")
assert mis_lin == 4 and mis_quad == 0

# Dong et al. (2025) published nonlinear dry RBP slope:
# gamma(1600 K) = 0.0, gamma(1900 K) = -1.7, gamma(2150 K) = -4.1 MPa/K
a1_d, a2_d = np.linalg.solve(np.array([[300.0, 300.0**2], [550.0, 550.0**2]]), np.array([-1.7, -4.1]))

def dP_RBP_dong(T_K, T_ref=T_AMB_660):
    def antideriv(T):
        dT = np.maximum(0.0, np.asarray(T, float) - 1600.0)
        return (0.5 * a1_d * dT**2 + (1.0 / 3.0) * a2_d * dT**3) * 1.0e-3
    return np.maximum(0.0, antideriv(T_K) - antideriv(T_ref))

def dP_RBP_chanyshev(T_K, T_ref=T_AMB_660):
    def antideriv(T):
        Ta = np.asarray(T, float)
        dT_lo = Ta - 1700.0
        dT_hi = np.maximum(0.0, Ta - 1700.0)
        return (-0.1 * dT_lo - 0.5 * (0.8 / 300.0) * dT_hi**2) * 1.0e-3
    return np.maximum(0.0, antideriv(T_K) - antideriv(T_ref))

def dP_AB_chanyshev(T_K):
    return np.where(np.asarray(T_K, float) < 1260.0, 8.1e-3 * (1260.0 - np.asarray(T_K, float)), 0.0)

dP_max_dong = float(dP_RBP_dong(1000.0))
dP_max_ch = float(dP_RBP_chanyshev(1000.0))
print("Max dry RBP pressure depression (T<=1000 K vs T_amb=1837 K):")
print(f"  Dong et al. (2025) published curve: dP_max = {dP_max_dong:.3f} GPa (dz = {dP_max_dong/DP_DZ:.2f} km)")
print(f"  Chanyshev et al. (2022) MA curve:   dP_max = {dP_max_ch:.3f} GPa (dz = {dP_max_ch/DP_DZ:.2f} km)")
assert abs(dP_max_dong - 0.131) < 0.002
assert abs(dP_max_ch - 0.109) < 0.002

# ==============================================================================
# SECTION 3A: 56-SLAB GLOBAL PHASE-BUOYANCY AUDIT (EXACT CONTINUUM QUADRATURE)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3A: 56-SLAB GLOBAL PHASE-BUOYANCY AUDIT (EXACT CONTINUUM QUADRATURE)")
print("=" * 78)

ADIAB_660 = 1.0 + G_ADIAB * 660.0 / T_POT_MANTLE  # 1.16783
GL_X, GL_W = np.polynomial.legendre.leggauss(96)
_INIT_CACHE = {}

def _init_plate_quad(A_Myr, L_plate_km):
    """96-point Gauss-Legendre nodes, weights, and pre-subduction dT0(y') strictly on [0, L]."""
    key = (round(A_Myr, 4), L_plate_km)
    if key in _INIT_CACHE:
        return _INIT_CACHE[key]
    A_s = A_Myr * SEC_MYR
    if L_plate_km is None:
        a, b = 0.0, 500.0
        yp = 0.5 * (b - a) * GL_X + 0.5 * (b + a)
        wp = 0.5 * (b - a) * GL_W
        dT0 = (T_POT_MANTLE - T_SURF) * special.erfc((yp * 1e3) / (2.0 * math.sqrt(KAPPA * A_s)))
    else:
        a, b = 0.0, float(L_plate_km)
        yp = 0.5 * (b - a) * GL_X + 0.5 * (b + a)
        wp = 0.5 * (b - a) * GL_W
        Lm = L_plate_km * 1e3
        ym = yp * 1e3
        n = np.arange(1, 80)[:, None]
        s = np.sum((1.0 / n) * np.sin(n * math.pi * ym[None, :] / Lm) *
                   np.exp(-(n * math.pi)**2 * KAPPA * A_s / (Lm**2)), axis=0)
        T_p = T_SURF + (T_POT_MANTLE - T_SURF) * (ym / Lm + (2.0 / math.pi) * s)
        dT0 = np.maximum(0.0, T_POT_MANTLE - T_p)
    res = (yp, wp * dT0)
    _INIT_CACHE[key] = res
    return res

def slab_profile_at(y_arr, A_Myr, vz_km_Myr, t_stag_Myr=0.0, L_plate_km=125.0):
    """Exact 1D Gaussian heat-kernel convolution via 96-pt GL on smooth support [0, L]."""
    yp, wdT0 = _init_plate_quad(A_Myr, L_plate_km)
    t_s = (660.0 / vz_km_Myr + t_stag_Myr) * SEC_MYR
    sig_km = math.sqrt(2.0 * KAPPA * t_s) / 1e3
    diff = y_arr[:, None] - yp[None, :]
    K = np.exp(-0.5 * (diff / sig_km)**2) / (math.sqrt(2.0 * math.pi) * sig_km)
    T_pot = T_POT_MANTLE - (K @ wdT0)
    T_real = T_pot * ADIAB_660
    return T_pot, T_real, T_AMB_660 - T_real

def f_dhms_hz(T_K):
    # Zhu et al. (July 3, 2026, Nat. Commun. 17:8291):
    # sPhB sequesters H2O below 900 C (1173 K), progressively hydrates Rw across 1173-1473 K
    # (peak at 1473-1573 K near sPhB disappearance), dropping to ~40% in fluid/melt above 1573 K.
    Ta = np.asarray(T_K, float)
    return np.where(Ta <= 1173.0, 0.0,
           np.where(Ta <= 1473.0, (Ta - 1173.0) / 300.0,
           np.where(Ta <= 1573.0, 1.0,
           np.maximum(0.4, 1.0 - 0.6 * (Ta - 1573.0) / 200.0))))

def f_dhms_lh(T_K):
    # Zhu et al. (2026): sPhB dehydration is 100-200 K lower in lherzolite/peridotite (Mg/Si ~ 1.3)
    Ta = np.asarray(T_K, float)
    return np.where(Ta <= 1173.0, 0.0,
           np.where(Ta <= 1373.0, (Ta - 1173.0) / 200.0,
           np.where(Ta <= 1423.0, 1.0,
           np.maximum(0.4, 1.0 - 0.6 * (Ta - 1423.0) / 200.0))))

def eval_slab(A_Myr, vz_km_Myr, t_stag_Myr=0.0, rbp_model="dong",
              include_AB=True, include_opx_AB=False,
              h_bas_km=7.0, h_hz_km=30.0, h_lh_km=50.0,
              include_comp_660_720=True, w_H2O_wt=0.0, dhms_partition=True,
              L_plate_km=125.0, dy=0.25):
    """Exact-endpoint piecewise continuum integration across all lithological slab layers."""
    t_s = (660.0 / vz_km_Myr + t_stag_Myr) * SEC_MYR
    sig_km = math.sqrt(2.0 * KAPPA * t_s) / 1e3
    y_min = min(-180.0, -5.0 * sig_km)
    y_max = max(340.0, (float(L_plate_km) if L_plate_km is not None else 250.0) + 5.0 * sig_km)
    y1, y2, y3 = h_bas_km, h_bas_km + h_hz_km, h_bas_km + h_hz_km + h_lh_km
    regions = [
        (y_min, 0.0, "pyr_out"),
        (0.0,   y1,  "bas"),
        (y1,    y2,  "hz"),
        (y2,    y3,  "lh"),
        (y3,  y_max, "pyr_out"),
    ]
    I_rbp = I_ab = I_h2o = int_dT = 0.0
    T_core = 1.0e9
    for y_lo, y_hi, reg in regions:
        npts = max(9, int(round((y_hi - y_lo) / dy)) + 1)
        ys = np.linspace(y_lo, y_hi, npts)
        _, Tr, dTr = slab_profile_at(ys, A_Myr, vz_km_Myr, t_stag_Myr, L_plate_km)
        T_core = min(T_core, float(Tr.min()))
        int_dT += float(np.trapezoid(dTr, ys))
        if reg == "bas":
            continue
        drho_ps = DRHO_PS_HZ if reg == "hz" else DRHO_PS_PYR
        if rbp_model == "dong":
            dP_rbp = dP_RBP_dong(Tr)
        elif rbp_model == "chanyshev":
            dP_rbp = dP_RBP_chanyshev(Tr)
        else:  # Ishii et al. (May 2026, Nat. Commun. 17:6828): garnet-linked ~ -0.2 MPa/K upper bound
            dP_rbp = np.maximum(0.0, 0.2e-3 * dTr)
        I_rbp += float(np.trapezoid(drho_ps * (dP_rbp / DP_DZ), ys))
        if include_AB:
            dz_ab = dP_AB_chanyshev(Tr) / DP_DZ
            drho_ab = DRHO_AB_OL_FRAC * drho_ps
            if include_opx_AB:
                drho_ab += DRHO_AB_OPX_HZ if reg == "hz" else 39.0
            I_ab += float(np.trapezoid(drho_ab * dz_ab, ys))
        if w_H2O_wt > 0.0 and reg in ("hz", "lh"):
            dz_2wt = np.clip(30.0 - 15.0 * (Tr - 1000.0) / 473.0, 5.0, 35.0)
            if dhms_partition:
                w_loc = w_H2O_wt * f_dhms_hz(Tr) if reg == "hz" else 0.5 * w_H2O_wt * f_dhms_lh(Tr)
            else:
                w_loc = w_H2O_wt if reg == "hz" else 0.5 * w_H2O_wt
            I_h2o += float(np.trapezoid(drho_ps * (w_loc / 2.0) * dz_2wt, ys))

    I_comp = L_PGT_EQ * (-DRHO_BAS_660_720) * (h_bas_km - 0.25 * h_hz_km) if include_comp_660_720 else 0.0
    scale = -1000.0 * DP_DZ / (DRHO_PS_PYR * int_dT)
    g_rbp, g_ab, g_h2o, g_comp = I_rbp * scale, I_ab * scale, I_h2o * scale, I_comp * scale
    return {"T_core": T_core, "int_dT": int_dT, "g_rbp": g_rbp, "g_ab": g_ab,
            "g_h2o": g_h2o, "g_comp": g_comp, "g_tot": g_rbp + g_ab + g_h2o + g_comp}

# Verify exact heat-equation conservation & dy=0.25 vs dy=0.05 continuum convergence:
ev_h0 = eval_slab(130.0, 48.3, t_stag_Myr=0.0, w_H2O_wt=2.0, dy=0.25)
ev_h0_fine = eval_slab(130.0, 48.3, t_stag_Myr=0.0, w_H2O_wt=2.0, dy=0.05)
ev_h100 = eval_slab(130.0, 48.3, t_stag_Myr=100.0, w_H2O_wt=2.0, dy=0.25)
heat_drift = abs(ev_h100["int_dT"] - ev_h0["int_dT"]) / ev_h0["int_dT"]
grid_err = abs(ev_h0["g_tot"] - ev_h0_fine["g_tot"])
print(f"Continuum quadrature checks (Honshu): 0-100 Myr heat drift = {heat_drift:.2e}, dy=0.25 vs 0.05 err = {grid_err:.2e} MPa/K")
assert heat_drift < 1e-6 and grid_err < 5e-6

# 3A. 56-slab audit table (rows (4)-(10) ALL computed consistently with include_comp_660_720=True)
configs_primary = [
    ("(1) Dry RBP only (Dong 2025)",                    dict(rbp_model="dong",      include_AB=False, include_comp_660_720=False, w_H2O_wt=0.0)),
    ("(2) Dry RBP only (Chanyshev 2022 MA)",            dict(rbp_model="chanyshev", include_AB=False, include_comp_660_720=False, w_H2O_wt=0.0)),
    ("(3) Dry RBP only (Ishii 2026 pyr)",               dict(rbp_model="ishii",     include_AB=False, include_comp_660_720=False, w_H2O_wt=0.0)),
    ("(4) Dry Dong RBP + ol-AB (unseg 7+30 km)",        dict(rbp_model="dong",      include_AB=True,  include_opx_AB=False, include_comp_660_720=True, w_H2O_wt=0.0)),
    ("(5) Dry Dong RBP + ol+opx AB (unseg 7+30 km)",    dict(rbp_model="dong",      include_AB=True,  include_opx_AB=True,  include_comp_660_720=True, w_H2O_wt=0.0)),
    ("(6) Dry + Plateau crust (20 km bas + 30 km hz)",  dict(rbp_model="dong",      include_AB=True,  h_bas_km=20.0, h_hz_km=30.0, include_comp_660_720=True, w_H2O_wt=0.0)),
    ("(7) + DHMS-part 1.0 wt% H2O (t=0, 7+30 km)",      dict(rbp_model="dong",      include_AB=True,  include_comp_660_720=True, w_H2O_wt=1.0, dhms_partition=True)),
    ("(8) + DHMS-part 2.0 wt% H2O (t=0, 7+30 km)",      dict(rbp_model="dong",      include_AB=True,  include_comp_660_720=True, w_H2O_wt=2.0, dhms_partition=True)),
    ("(9) + DHMS-part 2.0 wt% H2O (t=0, 7+53 km hz)",   dict(rbp_model="dong",      include_AB=True,  h_hz_km=53.0, include_comp_660_720=True, w_H2O_wt=2.0, dhms_partition=True)),
    ("(10) + Uniform  2.0 wt% H2O (Shi, 7+30 km)",      dict(rbp_model="dong",      include_AB=True,  include_comp_660_720=True, w_H2O_wt=2.0, dhms_partition=False)),
]
audit_counts = {}
print("Primary Table 1 (rows 4-10 all include_comp_660_720=True consistently):")
for lbl, kw in configs_primary:
    arr = [eval_slab(s[5], s[6], **kw) for s in SLABS_56]
    g = np.array([x["g_tot"] for x in arr])
    n11, n13 = int(np.sum(g <= -1.1)), int(np.sum(g <= -1.3))
    audit_counts[lbl] = (float(g.min()), float(g.max()), float(np.median(g)), n11, n13)
    print(f"  {lbl:48s} | g: [{g.min():+.2f}, {g.max():+.2f}] (med {np.median(g):+.2f}) | <=-1.1: {n11:2d}/56 | <=-1.3: {n13:2d}/56")

print("\nCompositional 660-720 km sensitivity (phase-buoyancy only, include_comp_660_720=False, rows 4-10):")
audit_nocomp = {}
for lbl, kw in configs_primary[3:]:
    kw_off = dict(kw, include_comp_660_720=False)
    arr_on = [eval_slab(s[5], s[6], **kw) for s in SLABS_56]
    arr_off = [eval_slab(s[5], s[6], **kw_off) for s in SLABS_56]
    g_off = np.array([x["g_tot"] for x in arr_off])
    gc_med = float(np.median([x["g_comp"] for x in arr_on]))
    n11, n13 = int(np.sum(g_off <= -1.1)), int(np.sum(g_off <= -1.3))
    audit_nocomp[lbl] = (float(g_off.min()), float(g_off.max()), float(np.median(g_off)), n11, n13, gc_med)
    print(f"  {lbl:48s} | comp=OFF: [{g_off.min():+.2f}, {g_off.max():+.2f}] (med {np.median(g_off):+.2f}, med_gc={gc_med:+.2f}) | <=-1.1: {n11:2d}/56 | <=-1.3: {n13:2d}/56")

# Check Shen 2026 exact 7+53+40 km layering (h_lh_km=40.0):
arr_9_shen = [eval_slab(s[5], s[6], rbp_model="dong", include_AB=True, h_hz_km=53.0, h_lh_km=40.0,
                        include_comp_660_720=True, w_H2O_wt=2.0, dhms_partition=True) for s in SLABS_56]
g9s = np.array([x["g_tot"] for x in arr_9_shen])
print(f"  Check (9) with Shen 2026 h_lh=40 km (7+53+40):   | g: [{g9s.min():+.2f}, {g9s.max():+.2f}] (med {np.median(g9s):+.2f}) | <=-1.1: {int(np.sum(g9s<=-1.1)):2d}/56 | <=-1.3: {int(np.sum(g9s<=-1.3)):2d}/56")

# Sub-arc dehydration choke-point audit on Row (8): hot young slabs (Phi < 1000 km or T_core > 1350 K)
# dehydrate completely above ~200 km depth (Phase A choke point; Zhu et al. 2026 Fig. 1) and enter 660 km dry:
arr_8_choke = []
for s in SLABS_56:
    tc_dry = eval_slab(s[5], s[6], w_H2O_wt=0.0)["T_core"]
    w_eff = 2.0 if (s[7] >= 1000 and tc_dry <= 1350.0) else 0.0
    arr_8_choke.append(eval_slab(s[5], s[6], rbp_model="dong", include_AB=True, include_comp_660_720=True,
                                 w_H2O_wt=w_eff, dhms_partition=True))
g8c = np.array([x["g_tot"] for x in arr_8_choke])
n8c_11, n8c_13 = int(np.sum(g8c <= -1.1)), int(np.sum(g8c <= -1.3))
print(f"  Choke-point audit on (8) (Phi>=1000 & Tc<=1350K):| g: [{g8c.min():+.2f}, {g8c.max():+.2f}] (med {np.median(g8c):+.2f}) | <=-1.1: {n8c_11:2d}/56 | <=-1.3: {n8c_13:2d}/56")

# Reference slab core temperatures (Chanyshev 2022 benchmarks):
tc_ton = eval_slab(110.0, 136.1, w_H2O_wt=0.0)["T_core"]
tc_per = eval_slab(42.1, 29.7, w_H2O_wt=0.0)["T_core"]
tc_hon = eval_slab(130.0, 48.3, w_H2O_wt=0.0)["T_core"]
print(f"  Reference 660-km core T: Tonga={tc_ton:.1f} K, Peru={tc_per:.1f} K, C Honshu={tc_hon:.1f} K")

# Assert Table 1 values & consistency:
assert audit_counts["(1) Dry RBP only (Dong 2025)"][3] == 0
assert audit_counts["(2) Dry RBP only (Chanyshev 2022 MA)"][3] == 0
assert audit_counts["(3) Dry RBP only (Ishii 2026 pyr)"][3] == 0
assert audit_counts["(4) Dry Dong RBP + ol-AB (unseg 7+30 km)"][3] == 2
assert audit_counts["(4) Dry Dong RBP + ol-AB (unseg 7+30 km)"][4] == 1
assert audit_counts["(5) Dry Dong RBP + ol+opx AB (unseg 7+30 km)"][3] == 13
assert audit_counts["(6) Dry + Plateau crust (20 km bas + 30 km hz)"][3] == 38
assert audit_counts["(8) + DHMS-part 2.0 wt% H2O (t=0, 7+30 km)"][3] == 17
assert audit_counts["(9) + DHMS-part 2.0 wt% H2O (t=0, 7+53 km hz)"][3] == 2
assert audit_counts["(9) + DHMS-part 2.0 wt% H2O (t=0, 7+53 km hz)"][4] == 1
assert abs(audit_counts["(9) + DHMS-part 2.0 wt% H2O (t=0, 7+53 km hz)"][2] - (-0.77)) < 0.01
assert audit_nocomp["(9) + DHMS-part 2.0 wt% H2O (t=0, 7+53 km hz)"][3] == 24
assert audit_nocomp["(9) + DHMS-part 2.0 wt% H2O (t=0, 7+53 km hz)"][4] == 10
assert abs(audit_nocomp["(9) + DHMS-part 2.0 wt% H2O (t=0, 7+53 km hz)"][2] - (-1.05)) < 0.01
assert int(np.sum(g9s <= -1.1)) == 1 and int(np.sum(g9s <= -1.3)) == 1
assert n8c_11 == 10 and n8c_13 == 1

print("\nPlate-model sensitivity (56 slabs):")
for L_lbl, L_val in [("Plate L=95 km", 95.0), ("Plate L=125 km", 125.0), ("Half-space cooling", None)]:
    arr_r = [eval_slab(s[5], s[6], rbp_model="dong", include_AB=False, include_comp_660_720=False, L_plate_km=L_val) for s in SLABS_56]
    arr_a = [eval_slab(s[5], s[6], rbp_model="dong", include_AB=True,  include_comp_660_720=True,  L_plate_km=L_val) for s in SLABS_56]
    g_r = np.array([x["g_tot"] for x in arr_r])
    g_a = np.array([x["g_tot"] for x in arr_a])
    n_cold = sum(1 for x in arr_r if x["T_core"] < 1260.0)
    print(f"  {L_lbl:20s}: max|g_RBP|={abs(g_r.min()):.2f} (0/56 <=-1.1) | Tcore<1260K: {n_cold}/56 | RBP+olAB <=-1.1: {int(np.sum(g_a<=-1.1))}/56")
    assert np.sum(g_r <= -1.1) == 0

# ==============================================================================
# SECTION 3B: HORIZONTAL-SLAB DHMS-NAM BUOYANCY BUDGET & DEFICIT VS SHI (2026)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3B: HORIZONTAL-SLAB DHMS-NAM BUOYANCY BUDGET & DEFICIT VS SHI (2026)")
print("=" * 78)

# Exact continuum grids on [0, 100], [7, 37], and [37, 87] (eliminating endpoint half-weight bias):
Y_100 = np.linspace(0.0, 100.0, 401)
Y_HZ  = np.linspace(7.0, 37.0, 121)
Y_LH  = np.linspace(37.0, 87.0, 201)
# Exact continuum MTZ compositional buoyancy for 7 km basalt + 30 km harzburgite + 63 km lherzolite:
W_COMP_3L_EXACT = 7.0 * DRHO_BAS_MTZ + 30.0 * DRHO_HZ_MTZ   # +616.0 - 660.0 = -44.0 kg/m^3*km
W_COMP_PUREHZ   = 100.0 * DRHO_HZ_MTZ                        # -2200.0 kg/m^3*km
assert abs(W_COMP_3L_EXACT - (-44.0)) < 1e-12

def honshu_horiz_state(ts_Myr, A_Myr=130.0, vz_km_Myr=48.3):
    _, _, dT_100 = slab_profile_at(Y_100, A_Myr, vz_km_Myr, t_stag_Myr=float(ts_Myr), L_plate_km=125.0)
    _, Tr_hz, _  = slab_profile_at(Y_HZ,  A_Myr, vz_km_Myr, t_stag_Myr=float(ts_Myr), L_plate_km=125.0)
    _, Tr_lh, _  = slab_profile_at(Y_LH,  A_Myr, vz_km_Myr, t_stag_Myr=float(ts_Myr), L_plate_km=125.0)
    W_th = float(np.trapezoid(RHO_660 * ALPHA_MTZ * dT_100, Y_100))
    W_100 = W_th + W_COMP_3L_EXACT
    W_phz = W_th + W_COMP_PUREHZ
    T_hz = float(np.trapezoid(Tr_hz, Y_HZ) / 30.0)
    T_lh = float(np.trapezoid(Tr_lh, Y_LH) / 50.0)
    dT_hz = T_AMB_660 - T_hz
    dz_rbp = float(dP_RBP_dong(T_hz) / DP_DZ)
    dz_ab_ph = float(dP_AB_chanyshev(T_hz) / DP_DZ)
    dz_ab_eq = DRHO_AB_OL_FRAC * dz_ab_ph
    dz_2wt_T = float(np.clip(30.0 - 15.0 * (T_hz - 1000.0) / 473.0, 5.0, 35.0))
    fh = float(f_dhms_hz(T_hz))
    dz_w1 = 0.5 * fh * dz_2wt_T
    dz_w2 = 1.0 * fh * dz_2wt_T
    B_dry = DRHO_PS_HZ * (dz_rbp + dz_ab_eq)
    B_w1  = DRHO_PS_HZ * (dz_rbp + dz_ab_eq + dz_w1)
    B_w2  = DRHO_PS_HZ * (dz_rbp + dz_ab_eq + dz_w2)
    B_noDHMS2 = DRHO_PS_HZ * (dz_rbp + dz_ab_eq + dz_2wt_T)
    B_w2_opx  = B_w2 + DRHO_AB_OPX_HZ * dz_ab_ph
    # External literature reference ONLY (not an RT benchmark): static buoyancy ratio
    # corresponding to Agrusta et al. (2017) published 2D mobile-trench threshold
    # gamma_crit,pyr = -1.1 to -1.3 MPa/K at Delta_eta = 30 (Goes et al. 2017 Sect. 3.1.2, PDF p. 10).
    B_agr11 = DRHO_PS_PYR * (1.1e-3 * dT_hz / DP_DZ)
    B_agr12 = DRHO_PS_PYR * (1.2e-3 * dT_hz / DP_DZ)
    B_agr13 = DRHO_PS_PYR * (1.3e-3 * dT_hz / DP_DZ)
    # Lherzolite base cut (660 cuts lower lherzolite layer, 2 wt%):
    dz_rbp_lh = float(dP_RBP_dong(T_lh) / DP_DZ)
    dz_ab_lh  = DRHO_AB_OL_FRAC * float(dP_AB_chanyshev(T_lh) / DP_DZ)
    dz_2wt_lh = float(np.clip(30.0 - 15.0 * (T_lh - 1000.0) / 473.0, 5.0, 35.0))
    B_lh2 = DRHO_PS_PYR * (dz_rbp_lh + dz_ab_lh + float(f_dhms_lh(T_lh)) * dz_2wt_lh)
    # Faster (lherzolite-temperature) sPhB dehydration inside harzburgite:
    B_fast2 = DRHO_PS_HZ * (dz_rbp + dz_ab_eq + float(f_dhms_lh(T_hz)) * dz_2wt_T)
    return {
        "T_hz": T_hz, "T_lh": T_lh, "W_th": W_th, "W_comp": W_COMP_3L_EXACT, "W_100": W_100, "W_phz": W_phz,
        "dz_rbp": dz_rbp, "dz_ab_ph": dz_ab_ph, "dz_ab_eq": dz_ab_eq, "dz_w1": dz_w1, "dz_w2": dz_w2,
        "B_dry": B_dry, "B_w1": B_w1, "B_w2": B_w2,
        "R_dry": B_dry / W_100, "R_w1": B_w1 / W_100, "R_w2": B_w2 / W_100,
        "R_noDHMS2": B_noDHMS2 / W_100, "R_phz_w1": B_w1 / W_phz, "R_phz_w2": B_w2 / W_phz,
        "R_agr11": B_agr11 / W_100, "R_agr12": B_agr12 / W_100, "R_agr13": B_agr13 / W_100,
        "R_w2_opx": B_w2_opx / W_100, "R_lh2": B_lh2 / W_100, "R_fast2": B_fast2 / W_100,
        "def_dry_MPa": 0.01 * max(0.0, W_100 - B_dry),
        "def_w1_MPa":  0.01 * max(0.0, W_100 - B_w1),
        "def_w2_MPa":  0.01 * max(0.0, W_100 - B_w2),
    }

print("Table 2A: Horizontal Stagnant Slab Buoyancy Evolution & Static Deficit (C Honshu: A=130 Ma, vz=48.3 km/Myr):")
print(f"  {'t':>3s} {'Thz':>6s} {'W100':>6s} | {'dzRBP':>5s} {'dzAB(eq)':>11s} {'dzH2O(1/2%)':>12s} | "
      f"{'R_dry':>6s} {'R_w1':>6s} {'R_w2':>6s} {'R_lit[-1.1,-1.3]':>16s} | {'Def1/2(MPa)':>11s}")
horiz_table = {}
for ts in [0, 10, 20, 30, 40, 60, 80, 100]:
    st = honshu_horiz_state(ts)
    horiz_table[ts] = st
    print(f"  {ts:3d} {st['T_hz']:6.1f} {st['W_100']:6.1f} | {st['dz_rbp']:5.2f} "
          f"{st['dz_ab_ph']:5.2f}({st['dz_ab_eq']:5.2f}) {st['dz_w1']:5.2f}/{st['dz_w2']:5.2f} | "
          f"{st['R_dry']*100:5.1f}% {st['R_w1']*100:5.1f}% {st['R_w2']*100:5.1f}% "
          f"[{st['R_agr11']*100:4.1f}%,{st['R_agr13']*100:4.1f}%]    | "
          f"{st['def_w1_MPa']:5.1f}/{st['def_w2_MPa']:5.1f}")

t_cross_975 = optimize.brentq(lambda t: honshu_horiz_state(t)["R_w2"] - 0.975, 40.0, 90.0)
t_cross_100 = optimize.brentq(lambda t: honshu_horiz_state(t)["R_w2"] - 1.000, 40.0, 90.0)
print(f"\nHonshu R_w2 static-balance crossover: reaches 97.5% at t = {t_cross_975:.1f} Myr, 100.0% at t = {t_cross_100:.1f} Myr (both > 60 Myr observed limit!)")
assert 67.0 < t_cross_975 < 70.0 and 70.0 < t_cross_100 < 73.0

# Assert Table 2A deficit facts & dip below published Agrusta 2017 static-equivalent band:
assert horiz_table[0]["R_dry"] > 1.15 and horiz_table[0]["dz_w2"] == 0.0
assert horiz_table[10]["R_w2"] < 0.74
assert 0.50 < horiz_table[30]["R_w2"] < 0.52 and horiz_table[30]["R_dry"] < 0.17
assert 0.89 < horiz_table[60]["R_w2"] < 0.91
assert all(horiz_table[ts]["R_w1"] < 0.74 for ts in [10, 20, 30, 40, 60, 80, 100])
assert horiz_table[20]["R_w2"] < horiz_table[20]["R_agr11"]
assert horiz_table[30]["R_w2"] < horiz_table[30]["R_agr11"]
assert all(horiz_table[ts]["R_w1"] < horiz_table[ts]["R_agr11"] for ts in [20, 30, 40, 60])

print("\nTwo-term decomposition of Honshu gap vs Shi et al. (2026) 97.5%:")
print(f"  MTZ compositional offset: 3-layer (7 bas + 30 hz + 63 lh) = {horiz_table[0]['W_comp']:+.1f} kg/m^3*km vs pure 100-km hz = -2200.0 kg/m^3*km (diff = {horiz_table[0]['W_100']-horiz_table[0]['W_phz']:+.1f})")
for ts in [10, 20, 30, 40, 60]:
    st = horiz_table[ts]
    print(f"  t={ts:2d} Myr: R_w2(3-layer)={st['R_w2']*100:5.1f}% | R_noDHMS(2%)={st['R_noDHMS2']*100:5.1f}% | "
          f"R_pureHz(w1/w2)={st['R_phz_w1']*100:5.1f}%/{st['R_phz_w2']*100:5.1f}% | R_lit[-1.1,-1.3]=[{st['R_agr11']*100:4.1f}%,{st['R_agr13']*100:4.1f}%]")
assert horiz_table[30]["R_noDHMS2"] > 1.20
assert horiz_table[30]["R_phz_w2"] < 0.85 and horiz_table[30]["R_phz_w1"] < 0.56

print("\nMulti-slab cold stagnant slab check (R_w2 at 2 wt% H2O, 3-layer slab):")
for nm, A_s, vz_s in [("Tonga", 110.0, 136.1), ("C Honshu", 130.0, 48.3), ("S Kurile", 110.0, 56.7),
                      ("Izu", 135.0, 33.5), ("Calabria", 190.0, 27.8)]:
    sts = {ts: honshu_horiz_state(ts, A_s, vz_s) for ts in [0, 20, 30, 60]}
    print(f"  {nm:10s}: t=0 {sts[0]['R_w2']*100:5.1f}% | t=20 {sts[20]['R_w2']*100:5.1f}% | "
          f"t=30 {sts[30]['R_w2']*100:5.1f}% | t=60 {sts[60]['R_w2']*100:5.1f}%")
    assert min(sts[20]["R_w2"], sts[30]["R_w2"]) < 0.65 and sts[60]["R_w2"] < 0.96

st30 = horiz_table[30]
B_seg_10 = 352.0 * (0.75 - 0.20) * 10.0  # 1936 kg/m^3*km
B_seg_20 = 352.0 * (0.75 - 0.20) * 20.0  # 3872 kg/m^3*km
dR_seg_10 = B_seg_10 / st30["W_100"]
dR_seg_20 = B_seg_20 / st30["W_100"]
print(f"\nAudit of secondary mineralogical candidates at Honshu 30 Myr trough (W_100={st30['W_100']:.1f}, R_w2={st30['R_w2']*100:.1f}%):")
print(f"  (i)  Localized segregated basalt in 660-720 km (f=0.75, h=10-20 km): B={B_seg_10:.0f}-{B_seg_20:.0f} -> dR=+{dR_seg_10*100:.1f}% to +{dR_seg_20*100:.1f}% (local only, f<0.4 elsewhere)")
print(f"  (ii) Lower-Mg/Si lherzolite sPhB dehydration (1173-1373 K): lh-cut R(0,20,30,60)={horiz_table[0]['R_lh2']*100:.1f}%,{horiz_table[20]['R_lh2']*100:.1f}%,{st30['R_lh2']*100:.1f}%,{horiz_table[60]['R_lh2']*100:.1f}%; fast-hz R(30,60)={st30['R_fast2']*100:.1f}%,{horiz_table[60]['R_fast2']*100:.1f}%")
print(f"  (iii) Opx-AB (+57 kg/m^3): R(0,10,20,30)={horiz_table[0]['R_w2_opx']*100:.1f}%,{horiz_table[10]['R_w2_opx']*100:.1f}%,{horiz_table[20]['R_w2_opx']*100:.1f}%,{st30['R_w2_opx']*100:.1f}% (vanishes by 30 Myr!)")
print(f"  (iv) Dry MOW (blocking T~998 K, Zhu 2026): extinct before 10 Myr (T_hz={horiz_table[10]['T_hz']:.1f} K > 998 K)")
assert abs(st30["R_w2_opx"] - st30["R_w2"]) < 1e-12
assert 0.34 < dR_seg_10 < 0.36 and 0.68 < dR_seg_20 < 0.71

xd0 = eval_slab(130.0, 48.3, t_stag_Myr=0.0, w_H2O_wt=0.0)
xw0 = eval_slab(130.0, 48.3, t_stag_Myr=0.0, w_H2O_wt=2.0, dhms_partition=True)
xd60 = eval_slab(130.0, 48.3, t_stag_Myr=60.0, w_H2O_wt=0.0)
xw60 = eval_slab(130.0, 48.3, t_stag_Myr=60.0, w_H2O_wt=2.0, dhms_partition=True)
print(f"  Vertical-entry g_eff (Honshu): t=0 dry={xd0['g_tot']:+.2f}, wet2%={xw0['g_tot']:+.2f} (g_H2O={xw0['g_h2o']:+.2f}); "
      f"t=60 Myr dry={xd60['g_tot']:+.2f}, wet2%={xw60['g_tot']:+.2f} (g_H2O={xw60['g_h2o']:+.2f}) MPa/K")
assert abs(xw0["g_h2o"]) < 0.08 and abs(xw60["g_h2o"]) > 0.38

# ==============================================================================
# SECTION 3C: LINEAR STOKES RT VISCOUS-SLOWDOWN SCALING & LIMITATION DIAGNOSTIC
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3C: LINEAR 2D STOKES RT SCALING & LIMITATION DIAGNOSTIC (NO THRESHOLD CLAIM)")
print("=" * 78)

def _biharm_derivs(xi, a, b):
    ep = np.exp(xi - b); em = np.exp(-(xi - a))
    db = xi - b; da = xi - a
    w0 = np.array([ep, db*ep, em, da*em])
    w1 = np.array([ep, (1.0 + db)*ep, -em, (1.0 - da)*em])
    w2 = np.array([ep, (2.0 + db)*ep, em, (-2.0 + da)*em])
    w3 = np.array([ep, (3.0 + db)*ep, -em, (3.0 - da)*em])
    return w0, w1, w2, w3

def rt_finite_mantle_Q(K, r_um, r_s, H_um_over_h=5.6, H_lm_over_h=22.3):
    """
    Dimensionless Rayleigh-Taylor growth rate Q(K) = q(K) * 2 * eta_LM / (drho_net * g * h)
    for a dense horizontal slab (thickness h, viscosity r_s*eta_LM) sandwiched between
    upper mantle (H_UM, viscosity r_um*eta_LM, free-slip surface) and lower mantle
    (H_LM, viscosity eta_LM, free-slip CMB), with dimensionless wavenumber K = k*h.
    """
    M = np.zeros((12, 12)); B = np.zeros((12, 12))
    r1, rs, r2 = r_um, r_s, 1.0
    a_lm, b_lm = -K * H_lm_over_h, 0.0
    a_s,  b_s  = 0.0, K
    a_um, b_um = K, K * (1.0 + H_um_over_h)
    w0, _, w2, _ = _biharm_derivs(a_lm, a_lm, b_lm)
    M[0, 8:12] = w0; M[1, 8:12] = w2 + w0
    w0, _, w2, _ = _biharm_derivs(b_um, a_um, b_um)
    M[2, 0:4] = w0; M[3, 0:4] = w2 + w0
    s0, s1, s2, s3 = _biharm_derivs(0.0, a_s, b_s)
    l0, l1, l2, l3 = _biharm_derivs(0.0, a_lm, b_lm)
    M[4, 4:8] = s0; M[4, 8:12] = -l0
    M[5, 4:8] = s1; M[5, 8:12] = -l1
    M[6, 4:8] = rs*(s2 + s0); M[6, 8:12] = -r2*(l2 + l0)
    M[7, 4:8] = rs*(s3 - 3.0*s1); M[7, 8:12] = -r2*(l3 - 3.0*l1)
    B[7, 8:12] = l0
    u0, u1, u2, u3 = _biharm_derivs(K, a_um, b_um)
    s0, s1, s2, s3 = _biharm_derivs(K, a_s, b_s)
    M[8, 0:4] = u0; M[8, 4:8] = -s0
    M[9, 0:4] = u1; M[9, 4:8] = -s1
    M[10, 0:4] = r1*(u2 + u0); M[10, 4:8] = -rs*(s2 + s0)
    M[11, 0:4] = -r1*(u3 - 3.0*u1); M[11, 4:8] = rs*(s3 - 3.0*s1)
    B[11, 0:4] = u0
    vals = np.linalg.eigvals(np.linalg.solve(M, B))
    reals = np.real(vals[np.abs(np.imag(vals)) < 1e-8])
    pos = reals[reals > 0.0]
    return float(2.0 * np.max(pos) / K) if len(pos) > 0 else 0.0

def rt_Qmax(r_um, r_s):
    Ks = np.logspace(-2, 0.8, 120)
    Qs = np.array([rt_finite_mantle_Q(K, r_um, r_s) for K in Ks])
    idx = int(np.argmax(Qs))
    res = optimize.minimize_scalar(lambda K: -rt_finite_mantle_Q(K, r_um, r_s),
                                   bounds=(Ks[max(0, idx - 2)], Ks[min(len(Ks) - 1, idx + 2)]), method="bounded")
    return float(-res.fun), float(res.x)

q_iso_lim = rt_finite_mantle_Q(0.02, 1.0, 1.0, 500.0, 500.0)
q_iso_05  = rt_finite_mantle_Q(0.50, 1.0, 1.0, 500.0, 500.0)
q_iso_05_ex = math.sqrt(1.0 - ((1.0 + 0.5) * math.exp(-0.5))**2) / (2.0 * 0.5)
q_hiK_chk = rt_finite_mantle_Q(10.0, 1.0 / 30.0, 100.0 / 30.0)
q_hiK_ex  = 1.0 / ((1.0 + 100.0 / 30.0) * 10.0)
q_lub_ratio = rt_finite_mantle_Q(0.01, 1.0 / 30.0, 100.0 / 30.0) / rt_finite_mantle_Q(0.005, 1.0 / 30.0, 100.0 / 30.0)
print("Stokes RT analytical limit & exact Green's function checks:")
print(f"  Isoviscous infinite medium (K->0):   Q(0.02)={q_iso_lim:.5f} (exact 0.50000 as K->0)")
print(f"  Exact Green's function (K=0.5):      Q(0.50)={q_iso_05:.10f} (exact {q_iso_05_ex:.10f}, err={abs(q_iso_05-q_iso_05_ex):.2e})")
print(f"  Single-interface large-K (K=10):     Q(10.0)={q_hiK_chk:.6f} (exact {q_hiK_ex:.6f})")
print(f"  Finite-mantle O(K^2) cutoff ratio:   Q(0.01)/Q(0.005)={q_lub_ratio:.3f} (exact 4.000)")
assert abs(q_iso_lim - 0.5) < 0.005
assert abs(q_iso_05 - q_iso_05_ex) < 1e-12
assert abs(q_hiK_chk - q_hiK_ex) < 1e-6
assert abs(q_lub_ratio - 4.0) < 0.05

sig_trough_w2 = st30["def_w2_MPa"] * 1.0e6
sig_trough_w1 = st30["def_w1_MPa"] * 1.0e6
sig_trough_R0 = 0.01 * st30["W_100"] * 1.0e6
print("\nInstantaneous linear RT e-folding times tau_e at Honshu 30 Myr trough (eta_UM=1e21 Pa s):")
rt_cases = [
    ("Nominal (Delta=30, eta_s=100x UM)", 1/30, 100/30, 3.0e22),
    ("Stiff   (Delta=30, eta_s=300x UM)", 1/30, 300/30, 3.0e22),
    ("Weak    (Delta=30, eta_s=30x UM)",  1/30,  30/30, 3.0e22),
    ("Jump 50 (Delta=50, eta_s=100x UM)", 1/50, 100/50, 5.0e22),
    ("Jump 20 (Delta=20, eta_s=100x UM)", 1/20, 100/20, 2.0e22),
    ("No jump (Delta=1,  eta_s=100x UM)",  1.0,  100.0, 1.0e21),
]
rt_info = {}
for lbl, r_um, r_s, eta_lm in rt_cases:
    Qm, Km = rt_Qmax(r_um, r_s)
    Q1600 = rt_finite_mantle_Q(2.0 * math.pi * 100.0 / 1600.0, r_um, r_s)
    tau_R0 = (2.0 * eta_lm / (Qm * sig_trough_R0)) / SEC_MYR
    tau_w1 = (2.0 * eta_lm / (Qm * sig_trough_w1)) / SEC_MYR
    tau_w2 = (2.0 * eta_lm / (Qm * sig_trough_w2)) / SEC_MYR
    tau_w2_1600 = (2.0 * eta_lm / (Q1600 * sig_trough_w2)) / SEC_MYR
    rt_info[lbl] = (Qm, Km, Q1600, tau_R0, tau_w1, tau_w2, tau_w2_1600)
    print(f"  {lbl:34s} | Qmax={Qm:.4f} (lam={200*math.pi/Km:4.0f} km) | tau_e(R=0,w1,w2)={tau_R0:5.1f},{tau_w1:5.1f},{tau_w2:5.1f} Myr (1600km w2:{tau_w2_1600:5.1f} Myr)")

ts_60 = np.linspace(0.0, 60.0, 61)
Qmax_30, _, Q1600_30, _, _, tau_w2_nom, tau_w2_1600_nom = rt_info["Nominal (Delta=30, eta_s=100x UM)"]
Qmax_1, _, Q1600_1, _, _, tau_w2_nojump, tau_w2_1600_nojump = rt_info["No jump (Delta=1,  eta_s=100x UM)"]
visc_slowdown_30 = tau_w2_nom / tau_w2_nojump
visc_slowdown_30_1600 = tau_w2_1600_nom / tau_w2_1600_nojump
print(f"\nUniform linear viscous slowdown factor (Delta_eta = 1 -> 30): {visc_slowdown_30:.3f}x at Qmax ({visc_slowdown_30_1600:.3f}x at 1600 km)")
assert abs(tau_w2_nom - 102.9) < 0.6 and abs(tau_w2_1600_nom - 138.9) < 1.0
assert abs(visc_slowdown_30 - 4.135) < 0.01

# Four physical buoyancy scenarios ONLY (circular "Agrusta benchmark" row REMOVED):
sc_names = ["R=0 (no phase)", "Dry RBP+AB", "DHMS 1 wt% H2O", "DHMS 2 wt% H2O"]
sc_R = {k: [] for k in sc_names}
sc_sig = {k: [] for k in sc_names}
for t in ts_60:
    st = honshu_horiz_state(t)
    sc_R["R=0 (no phase)"].append(0.0)
    sc_sig["R=0 (no phase)"].append(0.01 * st["W_100"] * 1.0e6)
    sc_R["Dry RBP+AB"].append(st["R_dry"])
    sc_sig["Dry RBP+AB"].append(st["def_dry_MPa"] * 1.0e6)
    sc_R["DHMS 1 wt% H2O"].append(st["R_w1"])
    sc_sig["DHMS 1 wt% H2O"].append(st["def_w1_MPa"] * 1.0e6)
    sc_R["DHMS 2 wt% H2O"].append(st["R_w2"])
    sc_sig["DHMS 2 wt% H2O"].append(st["def_w2_MPa"] * 1.0e6)

print("\nTable 2B: Integrated 0-60 Myr Linear RT Growth Exponent N_60 (Scaling & Non-Discrimination Audit):")
print(f"  {'Scenario':18s} | {'Mean R(10-60)':>13s} | {'Mean Def(MPa)':>13s} | {'N_60(DE=30,Qmax)':>16s} | {'N_60(DE=30,1600km)':>18s} | {'N_60(DE=1,Qmax)':>15s}")
N60_res = {}
for k in sc_names:
    sig_arr = np.array(sc_sig[k])
    R_arr = np.array(sc_R[k])
    mR = float(np.mean(R_arr[10:]))
    mSig = float(np.mean(sig_arr[10:])) / 1.0e6
    int_sig_dt = float(np.trapezoid(sig_arr, ts_60 * SEC_MYR))
    n30m = Qmax_30  * int_sig_dt / (2.0 * 3.0e22)
    n30l = Q1600_30 * int_sig_dt / (2.0 * 3.0e22)
    n1m  = Qmax_1   * int_sig_dt / (2.0 * 1.0e21)
    N60_res[k] = (mR, mSig, n30m, n30l, n1m)
    print(f"  {k:18s} | {mR*100:12.1f}% | {mSig:13.1f} | {n30m:16.2f} | {n30l:18.2f} | {n1m:15.2f}")

# Explicit assertions verifying BOTH the viscous slowdown scaling AND the negative diagnostic
# (linear RT of a horizontal sheet does NOT separate stagnation from penetration):
assert abs(N60_res["R=0 (no phase)"][2] - 1.21) < 0.02
assert abs(N60_res["R=0 (no phase)"][3] - 0.89) < 0.02 and N60_res["R=0 (no phase)"][3] < 1.0
assert abs(N60_res["Dry RBP+AB"][2] - 0.72) < 0.02 and N60_res["Dry RBP+AB"][2] < 1.0
assert abs(N60_res["Dry RBP+AB"][3] - 0.53) < 0.02 and N60_res["Dry RBP+AB"][3] < 1.0
assert abs(N60_res["DHMS 1 wt% H2O"][2] - 0.54) < 0.02 and abs(N60_res["DHMS 1 wt% H2O"][3] - 0.40) < 0.02
assert abs(N60_res["DHMS 2 wt% H2O"][2] - 0.37) < 0.02 and abs(N60_res["DHMS 2 wt% H2O"][3] - 0.27) < 0.02
assert abs(N60_res["R=0 (no phase)"][4] / N60_res["R=0 (no phase)"][2] - visc_slowdown_30) < 1e-6
print("NEGATIVE DIAGNOSTIC VERIFIED: At lambda=1600 km (Delta_eta=30), even Dry RBP+AB (0.53)")
print("  and R=0 (0.89) stay < 1 e-folding in 60 Myr; linear RT provides NO stagnation/penetration cutoff.")

# ==============================================================================
# SECTION 4: COMPOSITE LOWER-MANTLE RHEOLOGY & STRESS CEILINGS
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: DIFFUSIVITY-INDEPENDENT RHEOLOGY & COBLE/PURE-CLIMB BOUNDS")
print("=" * 78)

NA = 6.02214076e23
R_GAS = 8.314462618
VM_BRG = 25.5e-6            # m^3/mol (Fei 2023; Shen 2026)
OMEGA_BRG = VM_BRG / NA     # m^3 per MgSiO3 formula unit
MU_BRG = 210.0e9            # Pa (Fei 2023; Shen 2026)
B_BRG = 0.5e-9              # m (Fei 2023; Shen 2026)

def dc_sq(sigma_Pa, A_NH):
    return (math.pi * A_NH * OMEGA_BRG * MU_BRG**2 / (B_BRG * sigma_Pa**2)) * math.log(4.0 * MU_BRG / (math.pi * sigma_Pa))

def d_eq_coble(T_K, P_GPa, dV_lat=2.1e-6):
    # Yamazaki et al. (2000) 25-GPa Si diffusivities with Shen et al. (2026, Eqs. 10-11)
    # activation volumes (dV_lat=2.1, dV_gb=4.0 cm^3/mol; Fei et al. 2023 uses dV_lat=1.7 cm^3/mol).
    D_lat = 5.10e-11 * math.exp(-(3.60e5 + (P_GPa - 25.0) * 1.0e9 * dV_lat) / (R_GAS * T_K))
    dD_gb = 7.12e-17 * math.exp(-(3.11e5 + (P_GPa - 25.0) * 1.0e9 * 4.0e-6) / (R_GAS * T_K))
    return dD_gb / D_lat

def sigma_cross_MPa(d_m, A_NH):
    return optimize.brentq(lambda s: dc_sq(s, A_NH) - d_m**2, 1.0e2, 1.0e10) / 1.0e6

def alpha_composite(d_lvz_m, d_amb_m, sigma_Pa, A_NH, deq_m=0.0):
    dcs = dc_sq(sigma_Pa, A_NH)
    return (1.0 + (dcs / d_amb_m**2) * (1.0 + deq_m / d_amb_m)) / (1.0 + (dcs / d_lvz_m**2) * (1.0 + deq_m / d_lvz_m))

def sigma_max_MPa(d_lvz_m, d_amb_m, alpha_req, A_NH, deq_m=0.0):
    a0 = (d_lvz_m / d_amb_m)**2 * (1.0 + deq_m / d_amb_m) / (1.0 + deq_m / d_lvz_m)
    if a0 >= alpha_req:
        return 0.0
    if deq_m == 0.0:
        dc_req_sq = (d_lvz_m**2) * (1.0 - alpha_req) / (alpha_req - (d_lvz_m / d_amb_m)**2)
        return optimize.brentq(lambda s: dc_sq(s, A_NH) - dc_req_sq, 1.0e2, 1.0e10) / 1.0e6
    return optimize.brentq(lambda s: alpha_composite(d_lvz_m, d_amb_m, s, A_NH, deq_m) - alpha_req, 1.0e2, 1.0e10) / 1.0e6

for d_um in [50, 200, 300, 350]:
    s_alg = sigma_max_MPa(d_um * 1e-6, 600e-6, 0.5, 16.0 / 3.0, 0.0)
    a_chk = alpha_composite(d_um * 1e-6, 600e-6, s_alg * 1e6, 16.0 / 3.0, 0.0)
    assert abs(a_chk - 0.5) < 1e-12

print("Crossover stress sigma_cross(d) [MPa] (NH vs pure-climb, D_lat & T cancel identically):")
print(f"  {'d (um)':>7s} | {'A=16/3 (Fei no-GBS)':>19s} | {'A=40/3 (Herring GBS)':>20s} | {'A=3/16 (Shen Eq.8)':>18s}")
for d_um in [50, 200, 300, 350, 600, 1000, 3000, 10000]:
    s1 = sigma_cross_MPa(d_um * 1e-6, 16.0 / 3.0)
    s2 = sigma_cross_MPa(d_um * 1e-6, 40.0 / 3.0)
    s3 = sigma_cross_MPa(d_um * 1e-6, 3.0 / 16.0)
    print(f"  {d_um:7d} | {s1:19.3f} | {s2:20.3f} | {s3:18.3f}")

assert abs((16.0 / 3.0) / (3.0 / 16.0) - 256.0 / 9.0) < 1e-12
s_1mm_16 = sigma_cross_MPa(1000e-6, 16.0 / 3.0)
s_1mm_shen = sigma_cross_MPa(1000e-6, 3.0 / 16.0)
assert abs(s_1mm_16 - 0.888) < 0.005 and abs(s_1mm_shen - 0.177) < 0.005
assert abs(s_1mm_16 / s_1mm_shen - 5.01) < 0.05

print("\nDepth-Selective Stress Filter for LVZs (alpha_eff <= 0.5, d_amb = 600 um; Li et al. 2026):")
lvz_cases = [
    ("660 km weak layer (d=50 um, T=1900K, 24 GPa)",   50, 24.0, 1900.0),
    ("660 km cold slab  (d=50 um, T=1400K, 24 GPa)",   50, 24.0, 1400.0),
    ("800 km growing LVZ(d=200 um, T=1950K, 30 GPa)", 200, 30.0, 1950.0),
    ("1000 km fossil LVZ(d=300 um, T=2000K, 38 GPa)", 300, 38.0, 2000.0),
    ("1000 km fossil LVZ(d=350 um, T=2000K, 38 GPa)", 350, 38.0, 2000.0),
    ("1000 km coarsened (d=430 um, T=2000K, 38 GPa)", 430, 38.0, 2000.0),
]
lvz_res = {}
for lbl, d_um, P_GPa, T_K in lvz_cases:
    deq = d_eq_coble(T_K, P_GPa)
    s_nh16 = sigma_max_MPa(d_um * 1e-6, 600e-6, 0.5, 16.0 / 3.0, 0.0)
    s_ex16 = sigma_max_MPa(d_um * 1e-6, 600e-6, 0.5, 16.0 / 3.0, deq)
    s_nh40 = sigma_max_MPa(d_um * 1e-6, 600e-6, 0.5, 40.0 / 3.0, 0.0)
    s_ex40 = sigma_max_MPa(d_um * 1e-6, 600e-6, 0.5, 40.0 / 3.0, deq)
    a5  = alpha_composite(d_um * 1e-6, 600e-6, 5.0e6,  16.0 / 3.0, deq)
    a10 = alpha_composite(d_um * 1e-6, 600e-6, 10.0e6, 16.0 / 3.0, deq)
    lvz_res[d_um if T_K >= 1900 else 51] = (deq * 1e6, s_nh16, s_ex16, s_nh40, s_ex40, a5, a10)
    print(f"  {lbl:46s} | d_eq={deq*1e6:5.1f} um | smax(16/3)={s_nh16:5.2f}({s_ex16:5.2f}) | smax(40/3)={s_nh40:5.2f}({s_ex40:5.2f}) MPa | a(5,10)={a5:.3f},{a10:.3f}")

# Sensitivity checks: Fei et al. (2023) dV_lat=1.7 cm^3/mol & Coble A_C = pi * A_NH (Cordier 2026 Eq. 9):
deq_1000 = d_eq_coble(2000.0, 38.0)
deq_1000_fei = d_eq_coble(2000.0, 38.0, dV_lat=1.7e-6)
s300_fei17 = sigma_max_MPa(300e-6, 600e-6, 0.5, 16.0 / 3.0, deq_1000_fei)
s300_pi    = sigma_max_MPa(300e-6, 600e-6, 0.5, 16.0 / 3.0, math.pi * deq_1000)
s50_pi     = sigma_max_MPa(50e-6,  600e-6, 0.5, 16.0 / 3.0, math.pi * d_eq_coble(1900.0, 24.0))
s50c_pi    = sigma_max_MPa(50e-6,  600e-6, 0.5, 16.0 / 3.0, math.pi * d_eq_coble(1400.0, 24.0))
print(f"  Coble/dV sensitivity (A=16/3): Fei dV_lat=1.7 -> 1000 km d_eq={deq_1000_fei*1e6:.1f} um, smax(300um)={s300_fei17:.2f} MPa;")
print(f"    Coble A_C=pi*A_NH -> smax(300um,1000km)={s300_pi:.2f} MPa, smax(50um,660km amb/cold)={s50_pi:.2f}/{s50c_pi:.2f} MPa")

assert abs(lvz_res[50][1] - 15.52) < 0.05 and abs(lvz_res[50][2] - 20.02) < 0.05
assert abs(lvz_res[300][1] - 2.02) < 0.05 and abs(lvz_res[300][2] - 2.05) < 0.05
assert abs(lvz_res[350][1] - 1.41) < 0.05 and abs(lvz_res[350][2] - 1.43) < 0.05
assert lvz_res[430][1] == 0.0 and lvz_res[430][2] == 0.0
assert sigma_max_MPa(425e-6, 600e-6, 0.5, 16.0 / 3.0, 0.0) == 0.0
d_cut_coble = optimize.brentq(
    lambda d: (d / 600e-6) ** 2 * ((1.0 + deq_1000 / 600e-6) / (1.0 + deq_1000 / d)) - 0.5,
    400e-6, 450e-6,
)
print(f"  Exact no-LVZ cutoff at 1000 km (alpha_req=0.5, d_amb=600 um): {math.sqrt(0.5)*600:.2f} um (pure NH), {d_cut_coble*1e6:.2f} um (with Coble d_eq={deq_1000*1e6:.2f} um)")
assert abs(d_cut_coble * 1e6 - 425.13) < 0.05
assert sigma_max_MPa(425.1e-6, 600e-6, 0.5, 16.0 / 3.0, deq_1000) > 0.0
assert sigma_max_MPa(425.2e-6, 600e-6, 0.5, 16.0 / 3.0, deq_1000) == 0.0
assert lvz_res[300][5] > 0.82 and lvz_res[350][5] > 0.87
assert lvz_res[50][2] / lvz_res[300][2] > 9.5

print("\nFei et al. (2023) mid-mantle viscosity jump (d_brg=10 mm vs d_pyr) stress ceiling for >=10x (alpha<=0.1):")
for d_pyr_um, exp16, exp40 in [(300, 0.979, 1.520), (600, 0.496, 0.771), (1000, 0.293, 0.456)]:
    s16 = sigma_max_MPa(d_pyr_um * 1e-6, 10000e-6, 0.1, 16.0 / 3.0, 0.0)
    s40 = sigma_max_MPa(d_pyr_um * 1e-6, 10000e-6, 0.1, 40.0 / 3.0, 0.0)
    print(f"  d_pyr={d_pyr_um:4d} um vs 10 mm: sigma_max(16/3)={s16:.3f} MPa, sigma_max(40/3)={s40:.3f} MPa")
    assert abs(s16 - exp16) < 0.005 and abs(s40 - exp40) < 0.005

# ==============================================================================
# SECTION 5: GLOBAL 19-ZONE GOES ET AL. (2017) FIG. 4 DUAL-LABELLING AUDIT
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 5: GLOBAL 19-ZONE GOES ET AL. (2017) FIG. 4 DUAL-LABELLING AUDIT")
print("=" * 78)

def build_19_dataset(w_wt=1.5, exclude_gaps=True, choke_point=False, exclude_seg_names=()):
    rows = []
    for z, cls_fig4, D_ret, flat_len in GOES_2017_FIG4:
        segs = [s for s in SLABS_56 if s[2] == z
                and (not exclude_gaps or "gap" not in s[1])
                and s[1] not in exclude_seg_names]
        A_m   = float(np.mean([s[5] for s in segs]))
        dip_m = float(np.mean([s[3] for s in segs]))
        vz_m  = float(np.mean([s[6] for s in segs]))
        Phi_m = float(np.mean([s[7] for s in segs]))
        ev_d = eval_slab(A_m, vz_m, t_stag_Myr=0.0, rbp_model="dong", include_AB=True,
                         include_comp_660_720=True, h_bas_km=7.0, h_hz_km=30.0, w_H2O_wt=0.0)
        w_eff = (w_wt if (Phi_m >= 1000.0 and ev_d["T_core"] <= 1350.0) else 0.0) if choke_point else w_wt
        ev_w = eval_slab(A_m, vz_m, t_stag_Myr=0.0, rbp_model="dong", include_AB=True,
                         include_comp_660_720=True, h_bas_km=7.0, h_hz_km=30.0, w_H2O_wt=w_eff, dhms_partition=True)
        sin_d = math.sin(math.radians(dip_m))
        Pi_K = D_ret / (660.0 * sin_d)
        Pi_B_dry = abs(ev_d["g_tot"]) / 1.2
        Pi_B_wet = abs(ev_w["g_tot"]) / 1.2
        rows.append({
            "zone": z, "cls_fig4": cls_fig4,
            # Primary Goes et al. (2017) Fig. 4 trench bars & text: JAV & KER = penetrating (9 vs 10)
            "y_goes_primary": 1 if cls_fig4 == "flat_TZ" else 0,
            # Sensitivity / Inclusive labelling: counting queried "flat in LM?" (JAV & KER) as stagnant (11 vs 8)
            "y_inclusive_LM": 1 if cls_fig4 in ("flat_TZ", "pen_LM_query") else 0,
            "D_ret": D_ret, "A": A_m, "dip": dip_m, "vz": vz_m, "Phi": Phi_m,
            "T_core": ev_w["T_core"],
            "g_dry": abs(ev_d["g_tot"]), "g_wet": abs(ev_w["g_tot"]),
            "vT_over_vz": (D_ret / 50.0) / vz_m,
            "Pi_K": Pi_K, "Pi_B_dry": Pi_B_dry, "Pi_B_wet": Pi_B_wet,
            "Pi_S_dry": Pi_K * Pi_B_dry, "Pi_S_wet": Pi_K * Pi_B_wet,
        })
    return rows

def exact_mw_perm_p(scores, labels):
    """Exact two-sided Mann-Whitney / Wilcoxon rank-sum permutation p-value accounting for ties."""
    s = np.asarray(scores, float); y = np.asarray(labels, int)
    n = len(s); n1 = int(np.sum(y == 1)); n2 = n - n1
    r2 = np.rint(2.0 * stats.rankdata(s)).astype(int)  # exact doubled midranks
    obs = int(np.sum(r2[y == 1]))
    mean_r2 = n1 * (n + 1)
    dp = [dict() for _ in range(n1 + 1)]
    dp[0][0] = 1
    for val in r2:
        iv = int(val)
        for k in range(n1 - 1, -1, -1):
            dst = dp[k + 1]
            for sm, cnt in dp[k].items():
                nv = sm + iv
                dst[nv] = dst.get(nv, 0) + cnt
    tot = sum(dp[n1].values())
    dev_obs = abs(obs - mean_r2)
    tail = sum(cnt for sm, cnt in dp[n1].items() if abs(sm - mean_r2) >= dev_obs)
    u = 0.5 * obs - n1 * (n1 + 1) / 2.0
    return float(u / (n1 * n2)), float(tail / tot)

def auc_exact(scores, labels):
    s = np.asarray(scores, float); y = np.asarray(labels, int)
    auc, p_ex = exact_mw_perm_p(s, y)
    # Cross-check against scipy exact whenever there are no ties:
    if len(np.unique(s)) == len(s):
        _, p_sci = stats.mannwhitneyu(s[y == 1], s[y == 0], alternative="two-sided", method="exact")
        assert abs(p_ex - float(p_sci)) < 1e-12
    # Best in-sample threshold accuracy
    cands_all = np.sort(np.unique(s))
    mids_all = np.concatenate(([cands_all[0] - 1.0], 0.5 * (cands_all[:-1] + cands_all[1:]), [cands_all[-1] + 1.0]))
    best_acc = max(float(np.mean((s >= t) == y)) for t in mids_all)
    # Leave-one-out single-threshold cross-validation accuracy
    # (ties in training accuracy broken by balanced accuracy / Youden's J):
    corr = 0
    for i in range(len(s)):
        str_ = np.delete(s, i); ytr = np.delete(y, i)
        cands = np.sort(np.unique(str_))
        mids = np.concatenate(([cands[0] - 1.0], 0.5 * (cands[:-1] + cands[1:]), [cands[-1] + 1.0]))
        best_key, best_thr = (-1.0, -1.0), mids[0]
        for thr in mids:
            pred = (str_ >= thr)
            acc = float(np.mean(pred == ytr))
            bacc = 0.5 * (float(np.mean(pred[ytr == 1])) + float(np.mean(~pred[ytr == 0])))
            key = (round(acc, 12), round(bacc, 12))
            if key > best_key:
                best_key, best_thr = key, thr
        if (s[i] >= best_thr) == y[i]:
            corr += 1
    return auc, p_ex, corr / len(s), best_acc

def bootstrap_ci_auc(scores, labels, n_boot=10000, seed=42):
    rng = np.random.default_rng(seed)
    s = np.asarray(scores, float); y = np.asarray(labels, int)
    idx1 = np.where(y == 1)[0]; idx0 = np.where(y == 0)[0]
    i1 = rng.choice(idx1, size=(n_boot, len(idx1)), replace=True)
    i0 = rng.choice(idx0, size=(n_boot, len(idx0)), replace=True)
    p = s[i1][:, :, None]
    n = s[i0][:, None, :]
    aucs = (np.sum(p > n, axis=(1, 2)) + 0.5 * np.sum(p == n, axis=(1, 2))) / (len(idx1) * len(idx0))
    return float(np.percentile(aucs, 2.5)), float(np.percentile(aucs, 97.5))

def paired_boot_delta(s_new, s_base, labels, n_boot=10000, seed=42):
    rng = np.random.default_rng(seed)
    sn = np.asarray(s_new, float); sb = np.asarray(s_base, float); y = np.asarray(labels, int)
    idx1 = np.where(y == 1)[0]; idx0 = np.where(y == 0)[0]
    i1 = rng.choice(idx1, size=(n_boot, len(idx1)), replace=True)
    i0 = rng.choice(idx0, size=(n_boot, len(idx0)), replace=True)
    auc_n = (np.sum(sn[i1][:, :, None] > sn[i0][:, None, :], axis=(1, 2)) +
             0.5 * np.sum(sn[i1][:, :, None] == sn[i0][:, None, :], axis=(1, 2))) / (len(idx1) * len(idx0))
    auc_b = (np.sum(sb[i1][:, :, None] > sb[i0][:, None, :], axis=(1, 2)) +
             0.5 * np.sum(sb[i1][:, :, None] == sb[i0][:, None, :], axis=(1, 2))) / (len(idx1) * len(idx0))
    d = auc_n - auc_b
    return float(np.mean(d)), float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5)), float(np.mean(d > 0))

rows_arc = build_19_dataset(w_wt=1.5, exclude_gaps=True)
rows_all = build_19_dataset(w_wt=1.5, exclude_gaps=False)

print("19-Zone Table (Primary arc segments, w_H2O = 1.5 wt% DHMS-partitioned, exact continuum):")
print(f"  {'Zone':4s} {'Fig4_Class':12s} {'D_ret':>6s} {'Dip':>5s} {'Phi':>6s} {'Tcore':>5s} {'Pi_K':>5s} {'Pi_B_w':>6s} {'Pi_S_d':>6s} {'Pi_S_w':>6s}")
for r in rows_arc:
    print(f"  {r['zone']:4s} {r['cls_fig4']:12s} {r['D_ret']:6.1f} {r['dip']:5.1f} {r['Phi']:6.0f} {r['T_core']:5.0f} "
          f"{r['Pi_K']:5.2f} {r['Pi_B_wet']:6.2f} {r['Pi_S_dry']:6.2f} {r['Pi_S_wet']:6.2f}")

rmap = {r["zone"]: r for r in rows_arc}
assert abs(rmap["CAL"]["D_ret"] - rmap["MAR"]["D_ret"]) < 1e-6
assert rmap["CAL"]["Pi_K"] > 1.55 and rmap["MAR"]["Pi_K"] < 1.15
assert rmap["CAS"]["T_core"] > 1550.0 and rmap["KAM"]["T_core"] < 1000.0
# Crucially: in exact continuum quadrature (eliminating y'=0 rectangle-rule bias), ANT exceeds ALE!
assert rmap["ANT"]["Pi_S_wet"] > rmap["ALE"]["Pi_S_wet"]
print(f"\nBorderline continuum audit: ANT (pen) Pi_S_wet={rmap['ANT']['Pi_S_wet']:.3f} > ALE (flat_TZ) Pi_S_wet={rmap['ALE']['Pi_S_wet']:.3f} (margin={rmap['ALE']['Pi_S_wet']-rmap['ANT']['Pi_S_wet']:+.3f}; inverts old coarse-grid +0.005 margin!)")

# Discordant pair audit for Primary & Inclusive labellings:
for fname in ["Pi_K", "Pi_S_wet"]:
    disc_p = [(r1["zone"], r0["zone"])
              for r1 in rows_arc if r1["y_goes_primary"] == 1
              for r0 in rows_arc if r0["y_goes_primary"] == 0
              if r1[fname] <= r0[fname]]
    disc_i = [(r1["zone"], r0["zone"])
              for r1 in rows_arc if r1["y_inclusive_LM"] == 1
              for r0 in rows_arc if r0["y_inclusive_LM"] == 0
              if r1[fname] <= r0[fname]]
    print(f"  Discordant pairs ({fname:8s}): Primary={len(disc_p)}/90 {disc_p} | Inclusive={len(disc_i)}/88 {disc_i}")

for v_lbl, rset in [("Primary arc segments (excl. 3 volcanic gaps)", rows_arc),
                    ("ALL Syracuse segments (incl. volcanic gaps)",  rows_all)]:
    print(f"\n--- {v_lbl} ---")
    y_prim = [r["y_goes_primary"] for r in rset]
    y_incl = [r["y_inclusive_LM"] for r in rset]
    print(f"  {'Predictor':11s} | {'PRIMARY Goes 2017 (JAV,KER=pen; 9v10)':46s} | {'SENSITIVITY Incl LM? (JAV,KER=stag; 11v8)':46s}")
    metrics = {}
    for feat in ["A", "Phi", "Pi_B_dry", "Pi_B_wet", "vT_over_vz", "D_ret", "Pi_K", "Pi_S_dry", "Pi_S_wet"]:
        vals = [r[feat] for r in rset]
        a1, p1, l1, b1 = auc_exact(vals, y_prim)
        lo1, hi1 = bootstrap_ci_auc(vals, y_prim)
        a2, p2, l2, b2 = auc_exact(vals, y_incl)
        lo2, hi2 = bootstrap_ci_auc(vals, y_incl)
        metrics[feat] = (a1, p1, l1, b1, a2, p2, l2, b2)
        print(f"  {feat:11s} | {a1:.3f} [{lo1:.3f},{hi1:.3f}] (p={p1:.5f}, LOO={l1*100:4.1f}%, Acc={b1*100:4.1f}%) | "
              f"{a2:.3f} [{lo2:.3f},{hi2:.3f}] (p={p2:.5f}, LOO={l2*100:4.1f}%, Acc={b2*100:4.1f}%)")

    if rset is rows_arc:
        for lbl_b, y_b in [("PRIMARY Goes 2017 (JAV,KER=pen; 9v10)", y_prim),
                           ("SENSITIVITY Inclusive (JAV,KER=stag; 11v8)", y_incl)]:
            print(f"\n  Paired bootstrap Delta-AUC tests [{lbl_b}] (n_boot=10000):")
            for new_f, base_f in [("Pi_K", "A"), ("Pi_K", "Phi"), ("Pi_S_wet", "A"), ("Pi_S_wet", "Phi"),
                                  ("Pi_K", "D_ret"), ("Pi_S_wet", "D_ret"), ("Pi_S_wet", "Pi_K")]:
                dm, dlo, dhi, frac_pos = paired_boot_delta([r[new_f] for r in rset], [r[base_f] for r in rset], y_b)
                print(f"    {new_f:8s} - {base_f:5s}: mean dAUC={dm:+.3f}, 95% CI=[{dlo:+.3f}, {dhi:+.3f}], P(dAUC>0)={frac_pos*100:5.1f}%")
                if lbl_b.startswith("PRIMARY") and (new_f, base_f) == ("Pi_S_wet", "Pi_K"):
                    assert dm < 0.0 and dlo < 0.0 < dhi
                if lbl_b.startswith("PRIMARY") and (new_f, base_f) == ("Pi_K", "A"):
                    assert abs(dm - 0.435) < 0.01 and dlo > 0.13
                if lbl_b.startswith("SENSITIVITY") and (new_f, base_f) == ("Pi_S_wet", "Pi_K"):
                    assert dlo <= 0.0

        # Explicit assertions for BOTH labellings (Point 3 + exact continuum & exact tied perm p):
        assert abs(metrics["A"][0] - 0.511) < 0.002 and abs(metrics["A"][1] - 0.95136) < 0.0005
        assert abs(metrics["Phi"][0] - 0.600) < 0.002 and metrics["Phi"][1] > 0.40
        assert abs(metrics["D_ret"][0] - 0.906) < 0.002 and abs(metrics["D_ret"][1] - 0.00165) < 0.0001
        assert abs(metrics["D_ret"][4] - 0.949) < 0.002 and abs(metrics["D_ret"][5] - 0.00036) < 0.0001
        assert abs(metrics["Pi_K"][0] - 0.944) < 0.002 and abs(metrics["Pi_K"][4] - 0.966) < 0.002
        assert metrics["Pi_K"][2] > 0.84 and metrics["Pi_K"][6] > 0.94
        assert abs(metrics["Pi_S_wet"][0] - 0.922) < 0.002 and abs(metrics["Pi_S_wet"][4] - 0.989) < 0.002
        # Verify Pi_S_wet < Pi_K in BOTH AUC and LOOCV under Primary Goes et al. (2017) labelling:
        assert metrics["Pi_S_wet"][0] < metrics["Pi_K"][0]
        assert metrics["Pi_S_wet"][2] < metrics["Pi_K"][2]
        assert metrics["Pi_S_wet"][6] < metrics["Pi_K"][6]
    else:
        assert metrics["Pi_K"][0] > 0.95 and metrics["Pi_S_dry"][4] > 0.98 and metrics["Pi_S_wet"][4] > 0.96

# Unambiguous 17-zone sensitivity check (excluding contested JAV & KER):
rows_17 = [r for r in rows_arc if r["cls_fig4"] != "pen_LM_query"]
y17 = [r["y_goes_primary"] for r in rows_17]
print("\nUnambiguous 17-zone subset (excluding contested 'flat in LM?' zones JAV & KER; 9 vs 8):")
for feat in ["A", "Phi", "Pi_B_wet", "D_ret", "Pi_K", "Pi_S_dry", "Pi_S_wet"]:
    a17, p17, l17, b17 = auc_exact([r[feat] for r in rows_17], y17)
    lo17, hi17 = bootstrap_ci_auc([r[feat] for r in rows_17], y17)
    print(f"  {feat:10s}: AUC={a17:.3f} [{lo17:.3f},{hi17:.3f}] (p={p17:.5f}, LOOCV={l17*100:4.1f}%, Acc={b17*100:4.1f}%)")
    if feat == "Pi_K":
        assert abs(a17 - 0.972) < 0.002 and l17 > 0.94
    if feat == "Pi_S_wet":
        assert abs(a17 - 0.986) < 0.002 and l17 < 0.90

# Sub-arc dehydration choke-point & JAV-Banda mapping sensitivity checks:
rows_choke = build_19_dataset(w_wt=1.5, exclude_gaps=True, choke_point=True)
yp = [r["y_goes_primary"] for r in rows_choke]; yi = [r["y_inclusive_LM"] for r in rows_choke]
ab_c1, pb_c1, _, _ = auc_exact([r["Pi_B_wet"] for r in rows_choke], yp)
as_c1, ps_c1, ls_c1, _ = auc_exact([r["Pi_S_wet"] for r in rows_choke], yp)
ab_c2, pb_c2, _, _ = auc_exact([r["Pi_B_wet"] for r in rows_choke], yi)
as_c2, ps_c2, ls_c2, _ = auc_exact([r["Pi_S_wet"] for r in rows_choke], yi)
print(f"\nSub-arc choke-point sensitivity (Phi>=1000 & Tc<=1350K hydrated, else dry; CAS Pi_B_wet={rows_choke[3]['Pi_B_wet']:.2f}):")
print(f"  Pi_B_wet: Primary AUC={ab_c1:.3f} (p={pb_c1:.5f}) | Inclusive AUC={ab_c2:.3f} (p={pb_c2:.5f})")
print(f"  Pi_S_wet: Primary AUC={as_c1:.3f} (p={ps_c1:.5f}, LOO={ls_c1*100:.1f}%) | Inclusive AUC={as_c2:.3f} (p={ps_c2:.5f}, LOO={ls_c2*100:.1f}%)")
assert pb_c1 > 0.15 and as_c1 < 0.944

rows_nobanda = build_19_dataset(w_wt=1.5, exclude_gaps=True, exclude_seg_names=("W Banda Sea", "E Banda Sea"))
ak_nb1, _, _, _ = auc_exact([r["Pi_K"] for r in rows_nobanda], [r["y_goes_primary"] for r in rows_nobanda])
as_nb1, _, _, _ = auc_exact([r["Pi_S_wet"] for r in rows_nobanda], [r["y_goes_primary"] for r in rows_nobanda])
ak_nb2, _, _, _ = auc_exact([r["Pi_K"] for r in rows_nobanda], [r["y_inclusive_LM"] for r in rows_nobanda])
as_nb2, _, _, _ = auc_exact([r["Pi_S_wet"] for r in rows_nobanda], [r["y_inclusive_LM"] for r in rows_nobanda])
print(f"JAV mapping sensitivity (Java+Bali/Lombok only, excl. W/E Banda Sea): Primary Pi_K={ak_nb1:.3f}, Pi_S_wet={as_nb1:.3f} | Inclusive Pi_K={ak_nb2:.3f}, Pi_S_wet={as_nb2:.3f}")
assert abs(ak_nb1 - 0.944) < 0.002 and as_nb1 < ak_nb1

print("\nHydration sensitivity of Pi_S (primary arc segments, BOTH labellings):")
y_prim = [r["y_goes_primary"] for r in rows_arc]; y_incl = [r["y_inclusive_LM"] for r in rows_arc]
for w in [0.0, 0.5, 1.0, 1.5, 2.0]:
    rw = build_19_dataset(w_wt=w, exclude_gaps=True)
    a1, p1, l1, _ = auc_exact([r["Pi_S_wet"] for r in rw], y_prim)
    a2, p2, l2, _ = auc_exact([r["Pi_S_wet"] for r in rw], y_incl)
    print(f"  w_H2O = {w:.1f} wt% | Primary Goes 2017 AUC={a1:.3f} (p={p1:.5f}, LOOCV={l1*100:5.1f}%) | Inclusive LM? AUC={a2:.3f} (p={p2:.5f}, LOOCV={l2*100:5.1f}%)")
    assert a1 < 0.944 and a1 >= 0.90 and a2 >= 0.975

elapsed = time.perf_counter() - t_start
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED CLEANLY (100% offline, runtime = {elapsed:.2f} s)")
print("=" * 78)
