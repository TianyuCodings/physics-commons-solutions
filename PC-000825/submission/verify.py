#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons PC-000825 (PC-825):
"Why some subducting slabs stagnate in Earth's mantle transition zone and
uppermost lower mantle."

Requirements satisfied:
  - Python 3 stdlib + numpy + scipy ONLY
  - 100% offline (zero network calls, zero external workspace file dependencies)
  - Runtime < 30 seconds
  - Embeds compact verified primary datasets with exact source provenance
  - Reproduces every numerical claim, benchmark, audit, and statistical metric
    in SOLUTION.md and verifies all claims via explicit assertions.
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
#    van Keken et al. 2011 JGR / van Keken & Wilson 2023 Zenodo doi:10.5281/zenodo.14854311).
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
#    (2017, Geosphere 13(3):644-664, Fig. 4).
#    Columns: (zone_code, class_3way, D_ret_50Myr_km, flat_len_km)
GOES_2017_FIG4 = [
    ("IZU", "stagnant_660",  1699.5,  998.9),
    ("SCO", "stagnant_660",  1600.0,  306.8),
    ("TON", "stagnant_660",  1360.8, 1299.5),
    ("CAS", "stagnant_660",  1314.3,  998.9),
    ("HON", "stagnant_660",  1225.4, 1600.0),
    ("KUR", "stagnant_660",  1125.9, 1200.0),
    ("JAV", "stagnant_1000", 1100.5, 2000.0),
    ("ANT", "penetrating",   1001.1,    0.0),
    ("ALE", "stagnant_660",   891.0,  800.0),
    ("KER", "stagnant_1000",  850.8,  800.0),
    ("CHI", "stagnant_660",   700.5,  899.5),
    ("CAL", "stagnant_660",   649.7,  499.5),
    ("MAR", "penetrating",    649.7,    0.0),
    ("PER", "penetrating",    300.5,    0.0),
    ("SUM", "penetrating",    300.5,    0.0),
    ("HEL", "penetrating",    249.7,    0.0),
    ("KAM", "penetrating",    249.7,    0.0),
    ("ALA", "penetrating",    220.1,    0.0),
    ("COC", "penetrating",     99.4,    0.0),
]

assert len(CHANYSHEV_2022_MA) == 46
assert len(SLABS_56) == 56
assert len(GOES_2017_FIG4) == 19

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
DRHO_PS_OL = 350.0           # kg/m^3 (100% ol; Agrusta 2017/2018 Table 1)
DRHO_PS_PYR = 220.0          # kg/m^3 (pyrolite ~60% ol; SLB2011 / Goes 2017)
DRHO_PS_HZ = 275.0           # kg/m^3 (harzburgite ~78.5% ol: 0.785 * 350 = 275)
DRHO_AB_OL_FRAC = 0.60       # Chanyshev 2022: 40% RAP, 60% AB
DRHO_AB_OPX_HZ = 57.0        # kg/m^3 (~22 vol% MgSiO3 opx->ak->brg in hz)
# Ballmer 2015 (after Xu et al. 2008): pyrolite = 0.20 basalt + 0.80 harzburgite
DRHO_BAS_MTZ, DRHO_HZ_MTZ = +88.0, -22.0
DRHO_BAS_660_720, DRHO_HZ_660_720 = -281.6, +70.4
DRHO_BAS_LM, DRHO_HZ_LM = +101.2, -25.3
L_PGT_EQ = 60.0              # km (660-720 km equilibrium garnetite buoyancy window)

# ==============================================================================
# SECTION 1: PHASE BOUNDARIES & BENCHMARKS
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
print(f"Shi et al. (2026) isothermal 100-km hz benchmark (dT=560 K):")
print(f"  drho_thermal = +{drho_th_shi:.2f}, drho_comp_hz = {DRHO_HZ_MTZ:+.1f}, net = +{drho_net_shi:.2f} kg/m^3")
print(f"  100-km downward load W_down = {W_down_shi:.1f} kg/m^3*km")
print(f"  +10 km hydrous RBP jump: computed Delta_R = +{dR_10km_shi*100:.2f}% (Shi published: 97.5% - 27.5% = +70.0%)")
print(f"  Dry R0=27.5% equivalent phase depression: dz_dry = {dz_dry_equiv_shi:.2f} km")
assert abs(dR_10km_shi - 0.700) < 0.02, "Failed Shi et al. (2026) 10-km benchmark!"

# 1B. Algebraic mass-conservation cancellation in 660-720 km window
# For any f_pyr = 0.20 mechanical mixture (pyrolite = 0.20 bas + 0.80 hz):
# 0.20 * drho_bas + 0.80 * drho_hz == 0 identically at every depth!
assert abs(0.20 * DRHO_BAS_MTZ + 0.80 * DRHO_HZ_MTZ) < 1e-12
assert abs(0.20 * DRHO_BAS_660_720 + 0.80 * DRHO_HZ_660_720) < 1e-12
assert abs(0.20 * DRHO_BAS_LM + 0.80 * DRHO_HZ_LM) < 1e-12
# Therefore I_comp,660-720 = 60 km * 281.6 kg/m^3 * (h_bas - 0.25 * h_hz)
#                          = 60 km * 352.0 kg/m^3 * (h_bas + h_hz) * (f_slab - 0.20):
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

# 1C. Phase boundary models (Chanyshev 2022 MA data verification + Dong 2025 + Ishii 2026)
print("\n" + "=" * 78)
print("SECTION 2: DRY POST-SPINEL BOUNDARY AUDIT (CHANYSHEV 2022, DONG 2025, ISHII 2026)")
print("=" * 78)

# Fit linear vs quadratic boundary directly to embedded n=46 Chanyshev (2022) MA brackets:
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
print(f"Chanyshev (2022) n=46 MA brackets:")
print(f"  Linear fit:    P0(1800K)={P0_l:.4f} GPa, slope={g_l*1000:.3f} MPa/K, misclassified={mis_lin}/46")
print(f"  Quadratic fit: P0(1800K)={P0_q:.4f} GPa, gamma(1500K)={g1_q-0.3*g2_q:.3f}, gamma(1800K)={g1_q:.3f}, gamma(2000K)={g1_q+0.2*g2_q:.3f} MPa/K, misclassified={mis_quad}/46")
assert mis_lin == 4 and mis_quad == 0

# Dong et al. (2025) published nonlinear dry RBP slope:
# gamma(1600 K) = 0.0, gamma(1900 K) = -1.7, gamma(2150 K) = -4.1 MPa/K
a1_d, a2_d = np.linalg.solve(np.array([[300.0, 300.0**2], [550.0, 550.0**2]]), np.array([-1.7, -4.1]))

def gamma_RBP_dong(T_K):
    dT = np.maximum(0.0, np.asarray(T_K, float) - 1600.0)
    return a1_d * dT + a2_d * dT**2

def dP_RBP_dong(T_K, T_ref=T_AMB_660):
    def antideriv(T):
        dT = np.maximum(0.0, np.asarray(T, float) - 1600.0)
        return (0.5 * a1_d * dT**2 + (1.0 / 3.0) * a2_d * dT**3) * 1.0e-3
    return np.maximum(0.0, antideriv(T_K) - antideriv(T_ref))

def dP_RBP_chanyshev(T_K, T_ref=T_AMB_660):
    # Piecewise linear gamma: -0.1 MPa/K for T<=1700 K, linear to -0.9 MPa/K at 2000 K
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
print(f"Max dry RBP pressure depression (T<=1000 K vs T_amb=1837 K):")
print(f"  Dong et al. (2025) published curve: dP_max = {dP_max_dong:.3f} GPa (dz = {dP_max_dong/DP_DZ:.2f} km)")
print(f"  Chanyshev et al. (2022) MA curve:   dP_max = {dP_max_ch:.3f} GPa (dz = {dP_max_ch/DP_DZ:.2f} km)")
assert abs(dP_max_dong - 0.131) < 0.002
assert abs(dP_max_ch - 0.109) < 0.002

# ==============================================================================
# SECTION 3: 56-SLAB GLOBAL PHASE-BUOYANCY AUDIT & DHMS-NAM THERMAL RELAY
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3: PILLAR 1 - 56-SLAB CONDUCTIVE AUDIT & DHMS-NAM THERMAL RELAY")
print("=" * 78)

Y_GRID = np.arange(-120.0, 260.0, 1.0)
YP_GRID = np.arange(-250.0, 450.0, 0.5)
DY_P = 0.5
ADIAB_660 = 1.0 + G_ADIAB * 660.0 / T_POT_MANTLE  # 1.16783

# Cache thermal profiles so all 56-slab evaluations run in < 2 seconds
_PROF_CACHE = {}

def slab_profile(A_Myr, vz_km_Myr, t_stag_Myr=0.0, L_plate_km=125.0):
    key = (round(A_Myr, 4), round(vz_km_Myr, 4), round(t_stag_Myr, 4), L_plate_km)
    if key in _PROF_CACHE:
        return _PROF_CACHE[key]
    A_s = A_Myr * SEC_MYR
    t_s = (660.0 / vz_km_Myr + t_stag_Myr) * SEC_MYR
    dT0 = np.zeros_like(YP_GRID)
    pos = YP_GRID >= 0.0
    if L_plate_km is None:
        dT0[pos] = (T_POT_MANTLE - T_SURF) * special.erfc((YP_GRID[pos] * 1e3) / (2.0 * math.sqrt(KAPPA * A_s)))
    else:
        Lm = L_plate_km * 1e3
        in_p = pos & (YP_GRID <= L_plate_km)
        ym = YP_GRID[in_p] * 1e3
        n = np.arange(1, 50)[:, None]
        s = np.sum((1.0 / n) * np.sin(n * math.pi * ym[None, :] / Lm) *
                   np.exp(-(n * math.pi)**2 * KAPPA * A_s / (Lm**2)), axis=0)
        T_p = T_SURF + (T_POT_MANTLE - T_SURF) * (ym / Lm + (2.0 / math.pi) * s)
        dT0[in_p] = np.maximum(0.0, T_POT_MANTLE - T_p)
    sig_km = math.sqrt(2.0 * KAPPA * t_s) / 1e3
    diff = Y_GRID[:, None] - YP_GRID[None, :]
    K = np.exp(-0.5 * (diff / sig_km)**2) / (math.sqrt(2.0 * math.pi) * sig_km)
    T_pot = T_POT_MANTLE - (K @ dT0 * DY_P)
    T_real = T_pot * ADIAB_660
    res = (T_pot, T_real, T_AMB_660 - T_real)
    _PROF_CACHE[key] = res
    return res

def f_dhms_hz(T_K):
    # Zhu et al. (July 3, 2026, Nat. Commun. 17:8291):
    # sPhB sequesters H2O below 900 C (1173 K), progressively hydrates Rw across 1173-1473 K
    # (peak ~1.6-2.0 wt% at 1473-1573 K near sPhB disappearance), dropping to ~40% in fluid/melt above 1573 K.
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
              L_plate_km=125.0):
    _, T_real, dT_real = slab_profile(A_Myr, vz_km_Myr, t_stag_Myr, L_plate_km)
    is_bas = (Y_GRID >= 0.0) & (Y_GRID < h_bas_km)
    is_hz  = (Y_GRID >= h_bas_km) & (Y_GRID < h_bas_km + h_hz_km)
    is_lh  = (Y_GRID >= h_bas_km + h_hz_km) & (Y_GRID < h_bas_km + h_hz_km + h_lh_km)
    drho_ps = np.where(is_bas, 0.0, np.where(is_hz, DRHO_PS_HZ, DRHO_PS_PYR))

    if rbp_model == "dong":
        dP_rbp = dP_RBP_dong(T_real)
    elif rbp_model == "chanyshev":
        dP_rbp = dP_RBP_chanyshev(T_real)
    else:  # Ishii et al. (May 2026, Nat. Commun. 17:6828): garnet-linked ~ -0.2 MPa/K upper bound
        dP_rbp = np.maximum(0.0, 0.2e-3 * dT_real)
    dz_rbp = dP_rbp / DP_DZ

    if include_AB:
        dz_ab_raw = dP_AB_chanyshev(T_real) / DP_DZ
        drho_ab = DRHO_AB_OL_FRAC * drho_ps
        if include_opx_AB:
            drho_ab = drho_ab + np.where(is_hz, DRHO_AB_OPX_HZ, np.where(~is_bas, 39.0, 0.0))
    else:
        dz_ab_raw = np.zeros_like(T_real)
        drho_ab = np.zeros_like(T_real)

    # Shi et al. (2026) / Litasov et al. (2006) hydrous RBP depression:
    # 2.0 wt% H2O -> 30 km at 1000 K, 15 km at 1473 K (linear in w and T)
    dz_2wt_T = np.clip(30.0 - 15.0 * (T_real - 1000.0) / 473.0, 5.0, 35.0)
    if w_H2O_wt > 0.0:
        if dhms_partition:
            w_loc = np.where(is_hz, w_H2O_wt * f_dhms_hz(T_real),
                             np.where(is_lh, 0.5 * w_H2O_wt * f_dhms_lh(T_real), 0.0))
        else:
            w_loc = np.where(is_hz, w_H2O_wt, np.where(is_lh, 0.5 * w_H2O_wt, 0.0))
        dz_h2o = (w_loc / 2.0) * dz_2wt_T
    else:
        dz_h2o = np.zeros_like(T_real)

    I_rbp = float(np.trapezoid(drho_ps * dz_rbp, Y_GRID))
    I_ab  = float(np.trapezoid(drho_ab * dz_ab_raw, Y_GRID))
    I_h2o = float(np.trapezoid(drho_ps * dz_h2o, Y_GRID))
    I_comp = L_PGT_EQ * (-DRHO_BAS_660_720) * (h_bas_km - 0.25 * h_hz_km) if include_comp_660_720 else 0.0
    int_dT = float(np.trapezoid(dT_real, Y_GRID))

    scale = -1000.0 * DP_DZ / (DRHO_PS_PYR * int_dT)
    g_rbp, g_ab, g_h2o, g_comp = I_rbp * scale, I_ab * scale, I_h2o * scale, I_comp * scale
    g_tot = g_rbp + g_ab + g_h2o + g_comp
    return {"T_core": float(T_real.min()), "g_rbp": g_rbp, "g_ab": g_ab,
            "g_h2o": g_h2o, "g_comp": g_comp, "g_tot": g_tot}

# 3A. 56-slab audit table
configs = [
    ("(1) Dry RBP only (Dong 2025)",                    dict(rbp_model="dong",      include_AB=False, include_comp_660_720=False, w_H2O_wt=0.0)),
    ("(2) Dry RBP only (Chanyshev 2022 MA)",            dict(rbp_model="chanyshev", include_AB=False, include_comp_660_720=False, w_H2O_wt=0.0)),
    ("(3) Dry RBP only (Ishii 2026 pyr)",               dict(rbp_model="ishii",     include_AB=False, include_comp_660_720=False, w_H2O_wt=0.0)),
    ("(4) Dry Dong RBP + ol-AB (unseg 7+30 km)",        dict(rbp_model="dong",      include_AB=True,  include_opx_AB=False, w_H2O_wt=0.0)),
    ("(5) Dry Dong RBP + ol+opx AB (unseg 7+30 km)",    dict(rbp_model="dong",      include_AB=True,  include_opx_AB=True,  w_H2O_wt=0.0)),
    ("(6) Dry + Plateau crust (20 km bas + 30 km hz)",  dict(rbp_model="dong",      include_AB=True,  h_bas_km=20.0, h_hz_km=30.0, w_H2O_wt=0.0)),
    ("(7) + DHMS-part 1.0 wt% H2O (t=0, 7+30 km)",      dict(rbp_model="dong",      include_AB=True,  w_H2O_wt=1.0, dhms_partition=True)),
    ("(8) + DHMS-part 2.0 wt% H2O (t=0, 7+30 km)",      dict(rbp_model="dong",      include_AB=True,  w_H2O_wt=2.0, dhms_partition=True)),
    ("(9) + DHMS-part 2.0 wt% H2O (t=0, 7+53 km hz)",   dict(rbp_model="dong",      include_AB=True,  h_hz_km=53.0, include_comp_660_720=False, w_H2O_wt=2.0, dhms_partition=True)),
    ("(10) + Uniform  2.0 wt% H2O (Shi, 7+30 km)",      dict(rbp_model="dong",      include_AB=True,  w_H2O_wt=2.0, dhms_partition=False)),
]
audit_counts = {}
for lbl, kw in configs:
    arr = [eval_slab(s[5], s[6], **kw) for s in SLABS_56]
    g = np.array([x["g_tot"] for x in arr])
    n11, n13 = int(np.sum(g <= -1.1)), int(np.sum(g <= -1.3))
    audit_counts[lbl] = (float(g.min()), float(g.max()), float(np.median(g)), n11, n13)
    print(f"  {lbl:48s} | g: [{g.min():+.2f}, {g.max():+.2f}] (med {np.median(g):+.2f}) | <=-1.1: {n11:2d}/56 | <=-1.3: {n13:2d}/56")

# Assert Dry RBP insufficiency across all 3 models & all 3 thermal plate models:
assert audit_counts["(1) Dry RBP only (Dong 2025)"][3] == 0
assert audit_counts["(2) Dry RBP only (Chanyshev 2022 MA)"][3] == 0
assert audit_counts["(3) Dry RBP only (Ishii 2026 pyr)"][3] == 0
assert audit_counts["(4) Dry Dong RBP + ol-AB (unseg 7+30 km)"][3] == 2
assert audit_counts["(4) Dry Dong RBP + ol-AB (unseg 7+30 km)"][4] == 1
assert audit_counts["(5) Dry Dong RBP + ol+opx AB (unseg 7+30 km)"][3] == 13

print("\nPlate-model sensitivity (56 slabs):")
for L_lbl, L_val, expected_cold in [("Plate L=95 km", 95.0, 36), ("Plate L=125 km", 125.0, 38), ("Half-space cooling", None, 39)]:
    arr_r = [eval_slab(s[5], s[6], rbp_model="dong", include_AB=False, include_comp_660_720=False, L_plate_km=L_val) for s in SLABS_56]
    arr_a = [eval_slab(s[5], s[6], rbp_model="dong", include_AB=True,  include_comp_660_720=True,  L_plate_km=L_val) for s in SLABS_56]
    g_r = np.array([x["g_tot"] for x in arr_r])
    g_a = np.array([x["g_tot"] for x in arr_a])
    n_cold = sum(1 for x in arr_r if x["T_core"] < 1260.0)
    print(f"  {L_lbl:20s}: max|g_RBP|={abs(g_r.min()):.2f} (0/56 <=-1.1) | Tcore<1260K: {n_cold}/56 | RBP+olAB <=-1.1: {int(np.sum(g_a<=-1.1))}/56")
    assert np.sum(g_r <= -1.1) == 0
    assert n_cold == expected_cold

# 3B. Pillar 1B: Horizontal-slab DHMS-NAM Thermal-Evolution Relay (Honshu A=130 Ma, vz=48.3 km/Myr)
print("\nHorizontal Stagnant Slab Thermal-Evolution Relay (C Honshu: A=130 Ma, vz=48.3 km/Myr):")
print(f"  {'t_stag':>6s} {'T_hz(K)':>7s} {'W_100':>7s} | {'dz_RBP':>6s} {'dz_AB_ph':>8s} {'dz_AB_eq':>8s} {'dz_H2O(1%)':>10s} {'dz_H2O(2%)':>10s} | {'R_dry%':>7s} {'R_w1%':>7s} {'R_w2%':>7s}")
relay_table = {}
in_100 = (Y_GRID >= 0.0) & (Y_GRID <= 100.0)
is_bas7 = (Y_GRID >= 0.0) & (Y_GRID < 7.0)
is_hz30 = (Y_GRID >= 7.0) & (Y_GRID < 37.0)
comp_mtz = np.where(is_bas7, DRHO_BAS_MTZ, np.where(is_hz30, DRHO_HZ_MTZ, 0.0))

for ts in [0, 10, 20, 30, 40, 60, 80, 100]:
    _, T_real, dT = slab_profile(130.0, 48.3, t_stag_Myr=ts, L_plate_km=125.0)
    W_100 = float(np.trapezoid((RHO_660 * ALPHA_MTZ * dT + comp_mtz)[in_100], Y_GRID[in_100]))
    T_hz = float(np.mean(T_real[is_hz30]))
    dz_rbp = float(dP_RBP_dong(T_hz) / DP_DZ)
    dz_ab_ph = float(dP_AB_chanyshev(T_hz) / DP_DZ)
    dz_ab_eq = DRHO_AB_OL_FRAC * dz_ab_ph
    dz_2wt_T = float(np.clip(30.0 - 15.0 * (T_hz - 1000.0) / 473.0, 5.0, 35.0))
    fh = float(f_dhms_hz(T_hz))
    dz_w1 = (1.0 * fh / 2.0) * dz_2wt_T
    dz_w2 = (2.0 * fh / 2.0) * dz_2wt_T
    R_dry  = DRHO_PS_HZ * (dz_rbp + dz_ab_eq) / W_100
    R_w1   = DRHO_PS_HZ * (dz_rbp + dz_ab_eq + dz_w1) / W_100
    R_w2   = DRHO_PS_HZ * (dz_rbp + dz_ab_eq + dz_w2) / W_100
    relay_table[ts] = (T_hz, W_100, dz_rbp, dz_ab_ph, dz_ab_eq, dz_w1, dz_w2, R_dry, R_w1, R_w2)
    print(f"  {ts:6d} {T_hz:7.1f} {W_100:7.1f} | {dz_rbp:6.2f} {dz_ab_ph:8.2f} {dz_ab_eq:8.2f} {dz_w1:10.2f} {dz_w2:10.2f} | {R_dry*100:6.1f}% {R_w1*100:6.1f}% {R_w2*100:6.1f}%")

# Assert key relay landmarks:
assert relay_table[0][7] > 1.15 and relay_table[0][6] == 0.0   # At t=0: dry AB supports >115%, DHMS locks H2O (dz_H2O=0)
assert relay_table[30][4] == 0.0 and relay_table[30][7] < 0.17 # By 30 Myr: AB extinct, R_dry collapses to 16.1%
assert 0.49 < relay_table[30][9] < 0.52                        # Wet 2% relay trough = 50.5% at 30 Myr
assert 0.89 < relay_table[60][9] < 0.91                        # Rebound to 89.8% at 60 Myr
assert relay_table[80][9] > 1.05                               # >100% neutral buoyancy by 80 Myr (108.0%)

# Also check vertical-entry effective Clapeyron slope relay (Honshu):
xd0 = eval_slab(130.0, 48.3, t_stag_Myr=0.0, w_H2O_wt=0.0)
xw0 = eval_slab(130.0, 48.3, t_stag_Myr=0.0, w_H2O_wt=2.0, dhms_partition=True)
xd60 = eval_slab(130.0, 48.3, t_stag_Myr=60.0, w_H2O_wt=0.0)
xw60 = eval_slab(130.0, 48.3, t_stag_Myr=60.0, w_H2O_wt=2.0, dhms_partition=True)
print(f"  Vertical-entry g_eff (Honshu): t=0 dry={xd0['g_tot']:+.2f}, wet2%={xw0['g_tot']:+.2f} (g_H2O={xw0['g_h2o']:+.2f}); "
      f"t=60 Myr dry={xd60['g_tot']:+.2f}, wet2%={xw60['g_tot']:+.2f} (g_H2O={xw60['g_h2o']:+.2f}) MPa/K")
assert abs(xw0["g_h2o"]) < 0.08 and abs(xw60["g_h2o"]) > 0.38  # >6x ramp-up of hydrous buoyancy

# ==============================================================================
# SECTION 4: PILLAR 2 - EXACT COMPOSITE LOWER-MANTLE RHEOLOGY & STRESS CEILINGS
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: PILLAR 2 - DIFFUSIVITY-INDEPENDENT RHEOLOGY & COBLE/PURE-CLIMB BOUNDS")
print("=" * 78)

NA = 6.02214076e23
R_GAS = 8.314462618
VM_BRG = 25.5e-6            # m^3/mol (Fei 2023; Shen 2026)
OMEGA_BRG = VM_BRG / NA     # m^3 per MgSiO3 formula unit
MU_BRG = 210.0e9            # Pa (Fei 2023; Shen 2026)
B_BRG = 0.5e-9              # m (Fei 2023; Shen 2026)

def dc_sq(sigma_Pa, A_NH):
    return (math.pi * A_NH * OMEGA_BRG * MU_BRG**2 / (B_BRG * sigma_Pa**2)) * math.log(4.0 * MU_BRG / (math.pi * sigma_Pa))

def d_eq_coble(T_K, P_GPa):
    # Si lattice & grain-boundary diffusivities (Yamazaki et al. 2000; Fei 2023; Shen 2026 Eqs. 10-11)
    D_lat = 5.10e-11 * math.exp(-(3.60e5 + (P_GPa - 25.0) * 1.0e9 * 2.1e-6) / (R_GAS * T_K))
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
        # Exact closed-form algebraic inversion: dc(sigma_max)^2 = d_lvz^2 * (1 - alpha_req) / (alpha_req - (d_lvz/d_amb)^2)
        dc_req_sq = (d_lvz_m**2) * (1.0 - alpha_req) / (alpha_req - (d_lvz_m / d_amb_m)**2)
        return optimize.brentq(lambda s: dc_sq(s, A_NH) - dc_req_sq, 1.0e2, 1.0e10) / 1.0e6
    return optimize.brentq(lambda s: alpha_composite(d_lvz_m, d_amb_m, s, A_NH, deq_m) - alpha_req, 1.0e2, 1.0e10) / 1.0e6

# Verify exact algebraic inversion matches root-finding on alpha_composite to machine precision:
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

# Assert Shen et al. (2026) Eq. 8 audit (A=3/16 vs A=16/3):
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

# Assert core Pillar 2 theorems:
assert abs(lvz_res[50][1] - 15.52) < 0.05 and abs(lvz_res[50][2] - 20.02) < 0.05
assert abs(lvz_res[300][1] - 2.02) < 0.05 and abs(lvz_res[300][2] - 2.05) < 0.05
assert abs(lvz_res[350][1] - 1.41) < 0.05 and abs(lvz_res[350][2] - 1.43) < 0.05
assert lvz_res[430][1] == 0.0 and lvz_res[430][2] == 0.0  # > 600/sqrt(2) = 424.26 um (+1.1 um Coble): impossible at any stress!
assert sigma_max_MPa(425e-6, 600e-6, 0.5, 16.0 / 3.0, 0.0) == 0.0  # Pure NH cutoff 424.26 um
assert lvz_res[300][5] > 0.82 and lvz_res[350][5] > 0.87  # At 5 MPa, 1000-km LVZ is erased (alpha > 0.82)
assert lvz_res[50][2] / lvz_res[300][2] > 9.5             # ~10x Depth-Selective Stress Filter separation!

print("\nFei et al. (2023) mid-mantle viscosity jump (d_brg=10 mm vs d_pyr) stress ceiling for >=10x (alpha<=0.1):")
for d_pyr_um, exp16, exp40 in [(300, 0.979, 1.520), (600, 0.496, 0.771), (1000, 0.293, 0.456)]:
    s16 = sigma_max_MPa(d_pyr_um * 1e-6, 10000e-6, 0.1, 16.0 / 3.0, 0.0)
    s40 = sigma_max_MPa(d_pyr_um * 1e-6, 10000e-6, 0.1, 40.0 / 3.0, 0.0)
    print(f"  d_pyr={d_pyr_um:4d} um vs 10 mm: sigma_max(16/3)={s16:.3f} MPa, sigma_max(40/3)={s40:.3f} MPa")
    assert abs(s16 - exp16) < 0.005 and abs(s40 - exp40) < 0.005

# ==============================================================================
# SECTION 5: PILLAR 3 & 4 - ZERO-FIT GLOBAL 19-ZONE REGIME DISCRIMINATION
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 5: PILLAR 3 & 4 - GLOBAL 19-ZONE GOES ET AL. (2017) FIG. 4 EVALUATION")
print("=" * 78)

def build_19_dataset(w_wt=1.5, exclude_gaps=True):
    rows = []
    for z, cls3, D_ret, flat_len in GOES_2017_FIG4:
        segs = [s for s in SLABS_56 if s[2] == z and (not exclude_gaps or "gap" not in s[1])]
        A_m   = float(np.mean([s[5] for s in segs]))
        Vc_m  = float(np.mean([s[4] for s in segs]))
        dip_m = float(np.mean([s[3] for s in segs]))
        vz_m  = float(np.mean([s[6] for s in segs]))
        Phi_m = float(np.mean([s[7] for s in segs]))
        ev_d = eval_slab(A_m, vz_m, t_stag_Myr=0.0, rbp_model="dong", include_AB=True,
                         include_comp_660_720=True, h_bas_km=7.0, h_hz_km=30.0, w_H2O_wt=0.0)
        ev_w = eval_slab(A_m, vz_m, t_stag_Myr=0.0, rbp_model="dong", include_AB=True,
                         include_comp_660_720=True, h_bas_km=7.0, h_hz_km=30.0, w_H2O_wt=w_wt, dhms_partition=True)
        sin_d = math.sin(math.radians(dip_m))
        Pi_K = D_ret / (660.0 * sin_d)
        Pi_B_dry = abs(ev_d["g_tot"]) / 1.2
        Pi_B_wet = abs(ev_w["g_tot"]) / 1.2
        rows.append({
            "zone": z, "cls3": cls3,
            "y660": 1 if cls3 == "stagnant_660" else 0,
            "yany": 1 if cls3 in ("stagnant_660", "stagnant_1000") else 0,
            "D_ret": D_ret, "A": A_m, "dip": dip_m, "vz": vz_m, "Phi": Phi_m,
            "T_core": ev_w["T_core"],
            "g_dry": abs(ev_d["g_tot"]), "g_wet": abs(ev_w["g_tot"]),
            "vT_over_vz": (D_ret / 50.0) / vz_m,
            "Pi_K": Pi_K, "Pi_B_dry": Pi_B_dry, "Pi_B_wet": Pi_B_wet,
            "Pi_S_dry": Pi_K * Pi_B_dry, "Pi_S_wet": Pi_K * Pi_B_wet,
        })
    return rows

def auc_exact(scores, labels):
    s = np.asarray(scores, float); y = np.asarray(labels, int)
    pos = s[y == 1]; neg = s[y == 0]
    u, p_ex = stats.mannwhitneyu(pos, neg, alternative="two-sided", method="exact")
    auc = float(u / (len(pos) * len(neg)))
    # Leave-one-out single-threshold accuracy:
    corr = 0
    for i in range(len(s)):
        str_ = np.delete(s, i); ytr = np.delete(y, i)
        cands = np.sort(np.unique(str_))
        mids = np.concatenate(([cands[0] - 1.0], 0.5 * (cands[:-1] + cands[1:]), [cands[-1] + 1.0]))
        best_acc, best_thr = -1.0, mids[0]
        for thr in mids:
            acc = float(np.mean((str_ >= thr) == ytr))
            if acc > best_acc:
                best_acc, best_thr = acc, thr
        if (s[i] >= best_thr) == y[i]:
            corr += 1
    return auc, float(p_ex), corr / len(s)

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

print("19-Zone Table (Primary arc segments, w_H2O = 1.5 wt% DHMS-partitioned):")
print(f"  {'Zone':4s} {'Class':13s} {'D_ret':>6s} {'Dip':>5s} {'Phi':>6s} {'Tcore':>5s} {'Pi_K':>5s} {'Pi_B_w':>6s} {'Pi_S_d':>6s} {'Pi_S_w':>6s}")
for r in rows_arc:
    print(f"  {r['zone']:4s} {r['cls3']:13s} {r['D_ret']:6.1f} {r['dip']:5.1f} {r['Phi']:6.0f} {r['T_core']:5.0f} "
          f"{r['Pi_K']:5.2f} {r['Pi_B_wet']:6.2f} {r['Pi_S_dry']:6.2f} {r['Pi_S_wet']:6.2f}")

# Check key individual physical pairs:
rmap = {r["zone"]: r for r in rows_arc}
assert abs(rmap["CAL"]["D_ret"] - rmap["MAR"]["D_ret"]) < 1e-6  # Exact D_ret tie at 649.7 km
assert rmap["CAL"]["Pi_K"] > 1.55 and rmap["MAR"]["Pi_K"] < 1.15 # Dip breaks CAL vs MAR tie cleanly
assert rmap["CAS"]["T_core"] > 1550.0 and rmap["KAM"]["T_core"] < 1000.0 # Warm stag vs cold pen!
assert rmap["ANT"]["Pi_S_wet"] < rmap["ALE"]["Pi_S_wet"]         # Narrow margin: 1.084 vs 1.095!
print(f"\nBorderline margin audit: ANT (pen) Pi_S_wet={rmap['ANT']['Pi_S_wet']:.3f} vs ALE (660-stag) Pi_S_wet={rmap['ALE']['Pi_S_wet']:.3f} (margin={rmap['ALE']['Pi_S_wet']-rmap['ANT']['Pi_S_wet']:.3f}; narrow!)")

for v_lbl, rset in [("Primary arc segments (excl. 3 volcanic gaps)", rows_arc),
                    ("ALL Syracuse segments (incl. volcanic gaps)",  rows_all)]:
    print(f"\n--- {v_lbl} ---")
    y660 = [r["y660"] for r in rset]
    yany = [r["yany"] for r in rset]
    print(f"  {'Predictor':11s} | {'660-Stag AUC [95% CI] (p, LOOCV)':39s} | {'Any-Stag AUC [95% CI] (p, LOOCV)':39s}")
    metrics = {}
    for feat in ["A", "Phi", "Pi_B_dry", "Pi_B_wet", "vT_over_vz", "D_ret", "Pi_K", "Pi_S_dry", "Pi_S_wet"]:
        vals = [r[feat] for r in rset]
        a1, p1, l1 = auc_exact(vals, y660)
        lo1, hi1 = bootstrap_ci_auc(vals, y660)
        a2, p2, l2 = auc_exact(vals, yany)
        lo2, hi2 = bootstrap_ci_auc(vals, yany)
        metrics[feat] = (a1, p1, l1, a2, p2, l2)
        print(f"  {feat:11s} | {a1:.3f} [{lo1:.3f},{hi1:.3f}] (p={p1:.5f}, {l1*100:5.1f}%) | {a2:.3f} [{lo2:.3f},{hi2:.3f}] (p={p2:.5f}, {l2*100:5.1f}%)")
    if rset is rows_arc:
        # Paired bootstrap comparisons vs Age, Phi, and D_ret:
        print("\n  Paired bootstrap Delta-AUC tests (Any-Stag, n_boot=10000):")
        for new_f, base_f in [("Pi_K", "A"), ("Pi_K", "Phi"), ("Pi_S_wet", "Phi"), ("Pi_K", "D_ret"), ("Pi_S_wet", "D_ret")]:
            dm, dlo, dhi, frac_pos = paired_boot_delta([r[new_f] for r in rset], [r[base_f] for r in rset], yany)
            print(f"    {new_f:8s} - {base_f:5s}: mean dAUC={dm:+.3f}, 95% CI=[{dlo:+.3f}, {dhi:+.3f}], P(dAUC>0)={frac_pos*100:.1f}%")
        # Assertions on primary dataset:
        assert abs(metrics["A"][0] - 0.511) < 0.002 and metrics["A"][1] > 0.90
        assert abs(metrics["Phi"][0] - 0.600) < 0.002 and metrics["Phi"][1] > 0.40
        assert abs(metrics["D_ret"][0] - 0.906) < 0.002 and abs(metrics["D_ret"][3] - 0.949) < 0.002
        assert abs(metrics["Pi_K"][0] - 0.944) < 0.002 and abs(metrics["Pi_K"][3] - 0.966) < 0.002
        assert metrics["Pi_K"][2] > 0.84 and metrics["Pi_K"][5] > 0.94
        assert abs(metrics["Pi_S_wet"][0] - 0.933) < 0.002 and abs(metrics["Pi_S_wet"][3] - 1.000) < 1e-6
    else:
        assert metrics["Pi_K"][0] > 0.95 and metrics["Pi_S_dry"][3] > 0.98 and metrics["Pi_S_wet"][3] > 0.97

# Hydration sensitivity sweep for Pi_S (0.0 to 2.0 wt% H2O):
print("\nHydration sensitivity of Pi_S (primary arc segments):")
y660 = [r["y660"] for r in rows_arc]; yany = [r["yany"] for r in rows_arc]
for w in [0.0, 0.5, 1.0, 1.5, 2.0]:
    rw = build_19_dataset(w_wt=w, exclude_gaps=True)
    a1, p1, l1 = auc_exact([r["Pi_S_wet"] for r in rw], y660)
    a2, p2, l2 = auc_exact([r["Pi_S_wet"] for r in rw], yany)
    print(f"  w_H2O = {w:.1f} wt% | 660-stag AUC={a1:.3f} (p={p1:.5f}, LOOCV={l1*100:5.1f}%) | Any-stag AUC={a2:.3f} (p={p2:.5f}, LOOCV={l2*100:5.1f}%)")
    assert a1 >= 0.91 and a2 >= 0.975

elapsed = time.perf_counter() - t_start
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED CLEANLY (100% offline, runtime = {elapsed:.2f} s)")
print("=" * 78)
