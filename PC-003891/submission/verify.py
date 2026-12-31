#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-003891 (PC-3891):
Field and temperature dependence of superconducting heat transport kappa(T,H)/T
in CeCoIn5 along [100] and [110] outside the spin-density-wave Q phase.

Self-contained Python 3 script using ONLY stdlib + numpy + scipy (no network).
Verifies from scratch:
  1. Microscopic BCS / BPT theoretical benchmarks (clean d-wave gap, purely
     orbital Hc2/B0, universal unitary limit, b -> 0+ continuity).
  2. Self-consistent Pauli-limited (Z_ab = 0.415, B0 = 28.5 T) and purely
     orbital (Z_ab = 0) GapTables built from scratch, verifying first-order
     jump, temperature dependence of Hc2(T), and in-plane Hc2 anisotropy.
  3. Unified two-sector fit on 505 verified non-Q-phase experimental points
     (H <= 9 T for T < 0.30 K; all H < Hc2(T) for T >= 0.30 K, plus normal
     state 13-17 T), per-curve breakdown, empirical Kim/Paglione ratio audit,
     and separate 30-point out-of-scope Q-phase / H > 9 T diagnostics.
  4. Both fixed-parameter (5 variants) and fully refitted (7 variants)
     mechanistic ablation tests, including fixed-B0 and free-B0 purely orbital
     Pauli-limiting refits.
  5. Quantitative decomposition of heat transport into nodal quasiparticles
     vs. unpaired electrons strictly within the non-Q-phase scope
     (H <= 9 T at 0.10 K; up to 11 T at 0.33 K and 0.50 K).
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import math
import time
from multiprocessing import Pool
import numpy as np
from scipy.special import wofz
from scipy.optimize import brentq
from scipy.interpolate import RegularGridInterpolator

L0_UNIT = 2.443   # W/(K^2 m) * uOhm cm (Lorenz number L0 = 2.443e-8 W Ohm K^-2)
TC_EXP = 2.30     # K (ambient-pressure Tc of CeCoIn5)
H_STAR = 12.0     # T (field-tuned AFM QCP H* ~ Hc2^ab, Paglione PRL 2016)
B0_REF = 28.5     # T (orbital scale Phi_0 / (2*pi*xi_0^2); VV2010: ~30 T)
Z_AB_REF = 0.415  # Zeeman parameter mu_ab*B0 / (2*pi*Tc) (g_ab=0.627; Kim 2017: 0.64)
R_CORR = 0.5      # Corrugated cylindrical FS parameter (VV2010)
S_ANISO = 0.5     # Out-of-plane velocity anisotropy (kappa_zz/kappa_xx = s^2 = 0.25)

# ==============================================================================
# VERIFIED EMBEDDED EXPERIMENTAL BENCHMARKS (505 IN-SCOPE + 30 OUT-OF-SCOPE)
# Every point verified directly from the published vector PDF/EPS sources.
# All thermal conductivities kappa/T in W/(K^2 m).
# ==============================================================================

# 1a. Paglione et al., PRL 117, 016601 (2016) Fig. 1 (arXiv:1406.0031):
#     J || H || [100] (theta = 0). Four legend markers at T = 2.0 K in Panel (a)
#     (0T: 8.60, 1T: 7.40, 2T: 6.20, 4T: 5.01) have been removed.
#     Non-Q-phase scope (294 pts): 0-8 T all T; 10 T and 11.5 T restricted to T >= 0.30 K.
EXP_PAGLIONE_NONQ = {
    "0T": [(0.0526, 2.9709), (0.0572, 3.2062), (0.0609, 3.2314), (0.0646, 3.2734), (0.0683, 3.2524), (0.0720, 3.2062), (0.0756, 3.3364), (0.0793, 3.3070), (0.0830, 3.3070), (0.0867, 3.3490), (0.0941, 3.4540), (0.1019, 3.4330), (0.1089, 3.5170), (0.1162, 3.5590), (0.1236, 3.6892), (0.1365, 3.8278), (0.1485, 3.9412), (0.1614, 4.1050), (0.1744, 4.2394), (0.1868, 4.4620), (0.2117, 4.7140), (0.2371, 5.1047), (0.2629, 5.4659), (0.2883, 5.7347), (0.3141, 6.0455), (0.3404, 6.2513), (0.3662, 6.6335), (0.4317, 6.9527), (0.4982, 7.3896), (0.5664, 7.2300), (0.6361, 7.2804), (0.7085, 6.8225), (0.7832, 6.1631), (0.8602, 5.7683), (1.0221, 4.5670), (1.1983, 3.4918), (1.3953, 2.5677), (1.5397, 2.1771), (1.6485, 1.8453), (1.7417, 1.6185), (1.8243, 1.4001), (1.9004, 1.2741), (1.9414, 1.1565), (2.0221, 1.0053), (2.0913, 0.8918), (2.1375, 0.8540), (2.1550, 0.8456), (2.2140, 0.8036), (2.2721, 0.7868), (2.3007, 0.7784), (2.3561, 0.7700), (2.4096, 0.7616), (2.4613, 0.7616)],
    "1T": [(0.0684, 1.6941), (0.0734, 1.7116), (0.0761, 1.7396), (0.0788, 1.7326), (0.0815, 1.7326), (0.0838, 1.7291), (0.0861, 1.6836), (0.0888, 1.6976), (0.0915, 1.6941), (0.0938, 1.7081), (0.0965, 1.7186), (0.0988, 1.7081), (0.1042, 1.7081), (0.1092, 1.6836), (0.1142, 1.7011), (0.1195, 1.7046), (0.1245, 1.7186), (0.1349, 1.7291), (0.1453, 1.7396), (0.1557, 1.7501), (0.1661, 1.7571), (0.1764, 1.7676), (0.1895, 1.7886), (0.2030, 1.8026), (0.2160, 1.8166), (0.2295, 1.8341), (0.2429, 1.8481), (0.2564, 1.8621), (0.2698, 1.8796), (0.2833, 1.8971), (0.2971, 1.9146), (0.3106, 1.9426), (0.3379, 1.9741), (0.3655, 2.0021), (0.3932, 2.0651), (0.4209, 2.1036), (0.4490, 2.1386), (0.4770, 2.1701), (0.5339, 2.2331), (0.5919, 2.2751), (0.6508, 2.3101), (0.7115, 2.3311), (0.7730, 2.3101), (0.8368, 2.2821), (0.9690, 2.1666), (1.2527, 1.7641), (1.3549, 1.6206), (1.4483, 1.4701), (1.5517, 1.3336), (1.6590, 1.1901), (1.7497, 1.0781), (1.8343, 0.9695), (1.9230, 0.8925), (2.0053, 0.8155), (2.0733, 0.7805), (2.0810, 0.7770), (2.1710, 0.7350), (2.2990, 0.7175), (2.4562, 0.7000)],
    "2T": [(0.0738, 1.5926), (0.0761, 1.5961), (0.0788, 1.6031), (0.0815, 1.6066), (0.0842, 1.6066), (0.0865, 1.6066), (0.0892, 1.6101), (0.0919, 1.6136), (0.0942, 1.6311), (0.0969, 1.6206), (0.0996, 1.6066), (0.1072, 1.6136), (0.1149, 1.6311), (0.1226, 1.6346), (0.1303, 1.6311), (0.1511, 1.6416), (0.1618, 1.6451), (0.1722, 1.6486), (0.1857, 1.6661), (0.1991, 1.6731), (0.2126, 1.6836), (0.2260, 1.6801), (0.2395, 1.6976), (0.2529, 1.7081), (0.2668, 1.7221), (0.2806, 1.7396), (0.2944, 1.7396), (0.3083, 1.7571), (0.3221, 1.7851), (0.3498, 1.8096), (0.3775, 1.8306), (0.4055, 1.8586), (0.4340, 1.8831), (0.4624, 1.8936), (0.4912, 1.9006), (0.5500, 1.9181), (0.6719, 1.9076), (0.8010, 1.8516), (0.9379, 1.7501), (1.0836, 1.6066), (1.2396, 1.4421), (1.4111, 1.2566), (1.6325, 1.0746), (1.7770, 0.9240), (1.9157, 0.8155), (2.0426, 0.7525), (2.1840, 0.7000), (2.1860, 0.7140), (2.2917, 0.6965), (2.3070, 0.6895), (2.4627, 0.6860)],
    "4T": [(0.0580, 1.8315), (0.0634, 1.8315), (0.0684, 1.8210), (0.0738, 1.8175), (0.0788, 1.8140), (0.0838, 1.8315), (0.0892, 1.8280), (0.0942, 1.8350), (0.0992, 1.8245), (0.1095, 1.8000), (0.1203, 1.7930), (0.1303, 1.8140), (0.1411, 1.8210), (0.1514, 1.8175), (0.1622, 1.8210), (0.1753, 1.8210), (0.1887, 1.8210), (0.2022, 1.8210), (0.2318, 1.8315), (0.2867, 1.8350), (0.3429, 1.8175), (0.4301, 1.8070), (0.5197, 1.7685), (0.6127, 1.7370), (0.7442, 1.6250), (0.8837, 1.5060), (1.0913, 1.2715), (1.2008, 1.1805), (1.3103, 1.0685), (1.4137, 0.9880), (1.6248, 0.8340), (1.7259, 0.7745), (1.8147, 0.7360), (1.9457, 0.6835), (2.1952, 0.6589), (2.2832, 0.6450), (2.4781, 0.6520)],
    "6T": [(0.0686, 2.0064), (0.0738, 1.9895), (0.0790, 1.9763), (0.0841, 1.9593), (0.0893, 1.9744), (0.0945, 1.9716), (0.0996, 1.9584), (0.1100, 1.9537), (0.1203, 1.9311), (0.1306, 1.9499), (0.1417, 1.9659), (0.1520, 1.9518), (0.1627, 1.9499), (0.1756, 1.9499), (0.1897, 1.9368), (0.2030, 1.9368), (0.2583, 1.9302), (0.3144, 1.8766), (0.3720, 1.8389), (0.4620, 1.7336), (0.5557, 1.6263), (0.6550, 1.5002), (0.7967, 1.3347), (0.9539, 1.1653), (1.1055, 1.0317), (1.1616, 0.9875), (1.1646, 0.9828), (1.4015, 0.8370), (1.4494, 0.7965), (1.4598, 0.7862), (1.4878, 0.7739), (1.5380, 0.7476), (1.5882, 0.7212), (1.6015, 0.7212), (1.6391, 0.6930), (1.6900, 0.6817), (1.7387, 0.6573), (1.7875, 0.6460), (1.8362, 0.6356), (1.8856, 0.6215), (1.9328, 0.6159), (1.9742, 0.6140)],
    "8T": [(0.1107, 2.0367), (0.1212, 2.0022), (0.1316, 2.0249), (0.1424, 2.0233), (0.1528, 2.0163), (0.1636, 1.9982), (0.1771, 1.9716), (0.1907, 1.9739), (0.2045, 1.9512), (0.2601, 1.8877), (0.3173, 1.8015), (0.3767, 1.6925), (0.4699, 1.5498), (0.5683, 1.3993), (0.6728, 1.2550), (0.8238, 1.0857), (0.9880, 0.9296), (1.1193, 0.8356), (1.1756, 0.7893), (1.2309, 0.7619), (1.3490, 0.7430), (1.3761, 0.7125), (1.3982, 0.6944), (1.4490, 0.6678), (1.4978, 0.6576), (1.5999, 0.6435), (1.6983, 0.6372), (1.7940, 0.6286), (1.8804, 0.6231), (1.9680, 0.6215)],
    "10T": [(0.3106, 1.5835), (0.3721, 1.4518), (0.4683, 1.2871), (0.5720, 1.1272), (0.6823, 0.9947), (0.8419, 0.8512), (1.0132, 0.7477), (1.1325, 0.7062), (1.2420, 0.6835), (1.3690, 0.6678), (1.4536, 0.6482), (1.5578, 0.6341), (1.6593, 0.6239), (1.7558, 0.6160), (1.8462, 0.6082), (1.9388, 0.6058)],
    "11.5T": [(0.3158, 1.3446), (0.3795, 1.2121), (0.4809, 1.0545), (0.5800, 1.0796), (0.6913, 0.9691), (0.8478, 0.8703)],
}

# 1b. Paglione et al. (PRL 2016) Fig. 1c normal state (76 pts, H = 13, 15, 17 T).
EXP_PAGLIONE_NORM = {
    "13T": [(0.0809, 7.1435), (0.0912, 6.8612), (0.0962, 6.5280), (0.1015, 6.1384), (0.1119, 5.8504), (0.1224, 5.3816), (0.1330, 4.8169), (0.1464, 4.3256), (0.1600, 3.9360), (0.1736, 3.5972), (0.2016, 3.0833), (0.2301, 2.6880), (0.2592, 2.3774), (0.2892, 2.1289), (0.3197, 1.9369), (0.3510, 1.7562), (0.3826, 1.6320), (0.4154, 1.5191), (0.4487, 1.4174), (0.4828, 1.3384), (0.5172, 1.2649), (0.5888, 1.1351), (0.6636, 1.0334), (0.7411, 0.9600)],
    "15T": [(0.0968, 8.1976), (0.1032, 7.9529), (0.1162, 7.3553), (0.1294, 6.2541), (0.1427, 5.6376), (0.1562, 5.1388), (0.1699, 4.6306), (0.1838, 4.1741), (0.2118, 3.5247), (0.2408, 3.0024), (0.2701, 2.6635), (0.3002, 2.3812), (0.3312, 2.1271), (0.3626, 1.9482), (0.3948, 1.7882), (0.4278, 1.6471), (0.4613, 1.5294), (0.4956, 1.4306), (0.5310, 1.3459), (0.6032, 1.2047), (0.6787, 1.0918), (0.7573, 1.0024)],
    "17T": [(0.1166, 8.0659), (0.1269, 7.9059), (0.1368, 6.5882), (0.1520, 6.0188), (0.1672, 5.6612), (0.1822, 5.1153), (0.1970, 4.6871), (0.2215, 4.0847), (0.2462, 3.7224), (0.2701, 3.1529), (0.2940, 2.8047), (0.3177, 2.6118), (0.3410, 2.3435), (0.3647, 2.2447), (0.3879, 2.1035), (0.4103, 1.9718), (0.4331, 1.8635), (0.4610, 1.7882), (0.4883, 1.6518), (0.5156, 1.5529), (0.5418, 1.4447), (0.5688, 1.4259), (0.5818, 1.3694), (0.6128, 1.3082), (0.6424, 1.2518), (0.6715, 1.1953), (0.6999, 1.1576), (0.7271, 1.1153), (0.7541, 1.0824), (0.7801, 1.0541)],
}

# 1c. Paglione et al. (PRL 2016) Fig. 1b OUT-OF-SCOPE Q-phase / H > 9 T below 0.30 K
#     (27 pts: 10 T [13 pts, 0.074-0.252 K] near/above Q-phase onset H_Q ~ 9.9 T;
#      11.5 T [14 pts, 0.068-0.255 K] deep inside Q phase). NEVER FITTED.
EXP_PAGLIONE_Q_EXCL = {
    "10T": [(0.0744, 2.1111), (0.0812, 2.0774), (0.0876, 2.0962), (0.0944, 2.0766), (0.1009, 2.0547), (0.1141, 2.0335), (0.1273, 2.0155), (0.1405, 1.9912), (0.1541, 1.9724), (0.1676, 1.9339), (0.1814, 1.8987), (0.1953, 1.8657), (0.2518, 1.7364)],
    "11.5T": [(0.0683, 2.0541), (0.0750, 2.0565), (0.0818, 2.0431), (0.0883, 2.0361), (0.0947, 2.0181), (0.1015, 2.0071), (0.1147, 1.9710), (0.1279, 1.9279), (0.1415, 1.8714), (0.1550, 1.8150), (0.1688, 1.7734), (0.1827, 1.7288), (0.1968, 1.6817), (0.2549, 1.5053)],
}

# 2a. Lee et al., PRL 132, 236002 (2024) Fig. S1 (arXiv:2403.19422, stream 22;
#     cross-checked identically against arXiv:2507.16173 Fig. 2a):
#     J || [100], T = 90 mK, H = 1, 3, 4, 5, 7 T ONLY (15 pts, all <= 7 T; no 10 T curve).
#     (H_T, T_K, theta_rad, kappa/T); 45 and 90 deg symmetrized (1 T 90 deg from -90 deg).
EXP_LEE_2024 = [
    (1.0, 0.09, 0.0, 1.438),
    (3.0, 0.09, 0.0, 1.532),
    (4.0, 0.09, 0.0, 1.702),
    (5.0, 0.09, 0.0, 1.843),
    (7.0, 0.09, 0.0, 2.094),
    (1.0, 0.09, math.pi / 4.0, 1.853),
    (3.0, 0.09, math.pi / 4.0, 1.867),
    (4.0, 0.09, math.pi / 4.0, 1.896),
    (5.0, 0.09, math.pi / 4.0, 1.894),
    (7.0, 0.09, math.pi / 4.0, 1.892),
    (1.0, 0.09, math.pi / 2.0, 1.330),
    (3.0, 0.09, math.pi / 2.0, 1.093),
    (4.0, 0.09, math.pi / 2.0, 1.084),
    (5.0, 0.09, math.pi / 2.0, 1.057),
    (7.0, 0.09, math.pi / 2.0, 1.024),
]

# 2b. Lee et al. (2025) arXiv:2507.16173 Fig. 2a OUT-OF-SCOPE Q-phase diagnostic:
#     J || [100], T = 90 mK, H = 11 T (3 pts, inside SDW Q phase). NEVER FITTED.
EXP_LEE_2025_Q_EXCL = [
    (11.0, 0.09, 0.0, 2.237),
    (11.0, 0.09, math.pi / 4.0, 1.868),
    (11.0, 0.09, math.pi / 2.0, 0.875),
]

# 3. Kim et al., PRX 6, 041059 (2016) Fig. 2b (arXiv:1606.05015, Fig2.eps):
#    J || [110], H || [100] (theta = 45 deg), non-Q-phase (86 pts:
#    105-251 mK for H <= 9.0 T; 330 mK for H <= 10.6 T).
EXP_KIM_2016_H = {
    "105mK_perp": [(0.0000, 2.0081), (1.0060, 1.0325), (2.0030, 0.9141), (3.0000, 0.8781), (3.9970, 0.8835), (5.0030, 0.8781), (6.0000, 0.8721), (6.5030, 0.8679), (6.9970, 0.8667), (7.5000, 0.8685), (8.0030, 0.8643), (8.4970, 0.8607), (8.7990, 0.8589), (9.0000, 0.8619)],
    "149mK_perp": [(0.0000, 2.3333), (1.0060, 1.0488), (2.0030, 0.9405), (3.0000, 0.8985), (3.9970, 0.8979), (5.0030, 0.8865), (6.0000, 0.8823), (6.5030, 0.8781), (6.9970, 0.8721), (7.5000, 0.8679), (8.0030, 0.8613), (8.1950, 0.8613), (8.3960, 0.8565), (8.5980, 0.8541), (8.7990, 0.8468), (9.0000, 0.8432)],
    "189mK_perp": [(0.0000, 2.6098), (1.0060, 1.0650), (2.0030, 0.9435), (3.0000, 0.9111), (3.9970, 0.8955), (5.0030, 0.8925), (6.0000, 0.8781), (6.5030, 0.8715), (6.9970, 0.8631), (7.5000, 0.8529), (8.0030, 0.8414), (8.1950, 0.8354), (8.3960, 0.8330), (8.5980, 0.8276), (8.7990, 0.8174), (9.0000, 0.8102)],
    "251mK_perp": [(0.0000, 3.0163), (1.0060, 1.0894), (2.0030, 0.9580), (3.0000, 0.9093), (3.9970, 0.8949), (5.0030, 0.8823), (6.0000, 0.8637), (6.5030, 0.8559), (6.9970, 0.8408), (7.5000, 0.8264), (8.0030, 0.8048), (8.1950, 0.8024), (8.3960, 0.7904), (8.5980, 0.7808), (8.7990, 0.7742), (9.0000, 0.7622)],
    "330mK_perp": [(0.0000, 3.3821), (1.0060, 1.1301), (2.0030, 0.9856), (3.0000, 0.9213), (3.9970, 0.8847), (5.0030, 0.8691), (6.0000, 0.8426), (6.5030, 0.8252), (6.9970, 0.8126), (7.5000, 0.7874), (8.0030, 0.7628), (8.1950, 0.7495), (8.3960, 0.7375), (8.5980, 0.7243), (8.7990, 0.7111), (9.0000, 0.6991), (9.2010, 0.6901), (9.4020, 0.6787), (9.5950, 0.6679), (9.7960, 0.6498), (9.9970, 0.6384), (10.1980, 0.6288), (10.3990, 0.6198), (10.6010, 0.6090)],
}

# 4. Kim et al., PRX 6, 041059 (2016) Fig. 2a (arXiv:1606.05015, Fig2.eps):
#    J || [110], H = 11.0 T || [100] (theta = 45 deg), T = 0.320-0.797 K >= 0.30 K (23 pts).
EXP_KIM_2016_11T = [(0.3200, 0.6045), (0.3412, 0.5960), (0.3629, 0.5848), (0.3841, 0.5750), (0.4059, 0.5670), (0.4276, 0.5576), (0.4494, 0.5504), (0.4712, 0.5433), (0.4929, 0.5379), (0.5147, 0.5321), (0.5365, 0.5268), (0.5582, 0.5237), (0.5794, 0.5339), (0.6000, 0.5527), (0.6206, 0.5647), (0.6424, 0.5603), (0.6647, 0.5487), (0.6865, 0.5420), (0.7088, 0.5344), (0.7306, 0.5254), (0.7529, 0.5214), (0.7747, 0.5125), (0.7965, 0.5062)]

# 5. Kim et al., PRL 118, 197001 (2017) Fig. 4 (OSTI 1374324, stream 11):
#    J || [110], T = 110 mK, H = 1, 3, 5, 7 T ONLY at actual measured angles (11 pts).
#    NO 9 T curve exists in Fig. 4; NO 1 T data exists at 90 deg (ends at +61.5 deg);
#    3 T at 0 deg is 1.200 (not 1.29).
EXP_KIM_2017_ANG = [
    (1.0, 0.11, 0.0, 1.165),
    (3.0, 0.11, 0.0, 1.200),
    (5.0, 0.11, 0.0, 1.355),
    (7.0, 0.11, 0.0, 1.428),
    (1.0, 0.11, math.pi / 4.0, 1.022),
    (3.0, 0.11, math.pi / 4.0, 0.896),
    (5.0, 0.11, math.pi / 4.0, 0.916),
    (7.0, 0.11, math.pi / 4.0, 0.906),
    (3.0, 0.11, math.radians(86.5), 1.300),
    (5.0, 0.11, math.radians(80.2), 1.127),
    (7.0, 0.11, math.radians(83.1), 1.011),
]

# ==============================================================================
# UNIFIED FULL PARAMETER SET & REFITTED ABLATION PARAMETER SETS
# ==============================================================================
PARAMS_FULL = {
    "c_N": 349.9828879,
    "h_N": 4.15399608,
    "beta_N": 0.67395533,
    "a_tN": 1,
    "nu_N": 2,
    "alpha_N": 0.53576987,
    "alpha_u": 0.84685731,
    "w0_N": 0.21,
    "c_u": 123.16,
    "h0_u": 2.836,
    "beta_u": 2.204,
    "a_tu": 0.013,
    "h0_tu": 3.489,
    "nu_u": 2,
    "H_soft": 11.8,
    "eta": 0.1267681261,
    "g_B": 0.000674896317,
    "g_u": 5.538918258e-05,
    "c_res": 1.147616756,
    "p_sf": 2.527071011,
    "mu_u": 0.2190154967,
    "delta4": 0.7458084264,
    "s_MR": 1.306730258,
    "G_Kim": 0.7252688884,
}

REFIT_CONFIGS = [
    ("Refit: No uncondensed",       28.5,                      0.415, {
        "c_N": 156.7652089,
        "h_N": 5.19125323,
        "beta_N": 0.7817275681,
        "a_tN": 1,
        "nu_N": 2,
        "alpha_N": 0.6133356317,
        "alpha_u": 0.84685731,
        "w0_N": 0.21,
        "c_u": 123.16,
        "h0_u": 2.836,
        "beta_u": 2.204,
        "a_tu": 0.013,
        "h0_tu": 3.489,
        "nu_u": 2,
        "H_soft": 11.8,
        "eta": 0,
        "g_B": 0.01136888765,
        "g_u": 9.326648679e-05,
        "c_res": 1.388347092,
        "p_sf": 2.587892904,
        "mu_u": 0,
        "delta4": 0,
        "s_MR": 0.5,
        "G_Kim": 0.6201384937,
}, dict(enable_uncond=False, enable_inelastic=True,  enable_vortex=True,  enable_MR=True)),
    ("Refit: No QCP inelastic",     28.5,                      0.415, {
        "c_N": 349.9828879,
        "h_N": 4.15399608,
        "beta_N": 0.67395533,
        "a_tN": 1,
        "nu_N": 2,
        "alpha_N": 0.53576987,
        "alpha_u": 0.84685731,
        "w0_N": 0.21,
        "c_u": 123.16,
        "h0_u": 2.836,
        "beta_u": 2.204,
        "a_tu": 0.013,
        "h0_tu": 3.489,
        "nu_u": 2,
        "H_soft": 11.8,
        "eta": 0.07655595453,
        "g_B": 2e-05,
        "g_u": 1.004105686e-06,
        "c_res": 1.37576443,
        "p_sf": 2.52440899,
        "mu_u": 0.0656827493,
        "delta4": 0.85,
        "s_MR": 0.02,
        "G_Kim": 0.7883547791,
}, dict(enable_uncond=True,  enable_inelastic=False, enable_vortex=True,  enable_MR=True)),
    ("Refit: No Pauli (B0=28.5)",   28.5,                      0.0,   {
        "c_N": 349.9828879,
        "h_N": 4.15399608,
        "beta_N": 0.67395533,
        "a_tN": 1,
        "nu_N": 2,
        "alpha_N": 0.53576987,
        "alpha_u": 0.84685731,
        "w0_N": 0.21,
        "c_u": 123.16,
        "h0_u": 2.836,
        "beta_u": 2.204,
        "a_tu": 0.013,
        "h0_tu": 3.489,
        "nu_u": 2,
        "H_soft": 11.8,
        "eta": 0.1515077061,
        "g_B": 0.0004673125539,
        "g_u": 5.166572794e-05,
        "c_res": 1.130902938,
        "p_sf": 1.857220785,
        "mu_u": 0.4792668217,
        "delta4": 0.85,
        "s_MR": 1.488858175,
        "G_Kim": 0.7273519099,
}, dict(enable_uncond=True,  enable_inelastic=True,  enable_vortex=True,  enable_MR=True)),
    ("Refit: No Pauli (28.5, SC)",  28.5,                      0.0,   {
        "c_N": 349.9828879,
        "h_N": 4.15399608,
        "beta_N": 0.67395533,
        "a_tN": 1,
        "nu_N": 2,
        "alpha_N": 0.53576987,
        "alpha_u": 0.84685731,
        "w0_N": 0.21,
        "c_u": 123.16,
        "h0_u": 2.836,
        "beta_u": 2.204,
        "a_tu": 0.013,
        "h0_tu": 3.489,
        "nu_u": 2,
        "H_soft": 11.8,
        "eta": 0.1387305143,
        "g_B": 0.0004674880839,
        "g_u": 4.861975915e-05,
        "c_res": 1.134542847,
        "p_sf": 2.254031215,
        "mu_u": 0.377353543,
        "delta4": 0.85,
        "s_MR": 1.611274649,
        "G_Kim": 0.7510549317,
}, dict(enable_uncond=True,  enable_inelastic=True,  enable_vortex=True,  enable_MR=True)),
    ("Refit: No Pauli (free B0)",   8.695247708, 0.0,   {
        "c_N": 349.9828879,
        "h_N": 4.15399608,
        "beta_N": 0.67395533,
        "a_tN": 1,
        "nu_N": 2,
        "alpha_N": 0.53576987,
        "alpha_u": 0.84685731,
        "w0_N": 0.21,
        "c_u": 123.16,
        "h0_u": 2.836,
        "beta_u": 2.204,
        "a_tu": 0.013,
        "h0_tu": 3.489,
        "nu_u": 2,
        "H_soft": 11.8,
        "eta": 0.1349930284,
        "g_B": 0.0002714333925,
        "g_u": 3.289494677e-05,
        "c_res": 1.072332527,
        "p_sf": 3.748829275,
        "mu_u": 0.2471496076,
        "delta4": 0.7289507832,
        "s_MR": 1.073802645,
        "G_Kim": 0.7401029942,
}, dict(enable_uncond=True,  enable_inelastic=True,  enable_vortex=True,  enable_MR=True)),
    ("Refit: No vortex scattering", 28.5,                      0.415, {
        "c_N": 349.9828879,
        "h_N": 4.15399608,
        "beta_N": 0.67395533,
        "a_tN": 1,
        "nu_N": 2,
        "alpha_N": 0.53576987,
        "alpha_u": 0.84685731,
        "w0_N": 0.21,
        "c_u": 123.16,
        "h0_u": 2.836,
        "beta_u": 2.204,
        "a_tu": 0.013,
        "h0_tu": 3.489,
        "nu_u": 2,
        "H_soft": 11.8,
        "eta": 0.1182265831,
        "g_B": 2.914009792e-05,
        "g_u": 0.01553573779,
        "c_res": 1.165928032,
        "p_sf": 0.2,
        "mu_u": 0.1648113748,
        "delta4": 0.3299038013,
        "s_MR": 0.02,
        "G_Kim": 0.6772606308,
}, dict(enable_uncond=True,  enable_inelastic=True,  enable_vortex=False, enable_MR=True)),
    ("Refit: No orbital MR",        28.5,                      0.415, {
        "c_N": 349.9828879,
        "h_N": 4.15399608,
        "beta_N": 0.67395533,
        "a_tN": 1,
        "nu_N": 2,
        "alpha_N": 0.53576987,
        "alpha_u": 0.84685731,
        "w0_N": 0.21,
        "c_u": 123.16,
        "h0_u": 2.836,
        "beta_u": 2.204,
        "a_tu": 0.013,
        "h0_tu": 3.489,
        "nu_u": 2,
        "H_soft": 11.8,
        "eta": 0.1204536363,
        "g_B": 0.0002560603442,
        "g_u": 1.342944338e-05,
        "c_res": 1.100624816,
        "p_sf": 3.004211919,
        "mu_u": 0,
        "delta4": 0,
        "s_MR": 0.5,
        "G_Kim": 0.5817420331,
}, dict(enable_uncond=True,  enable_inelastic=True,  enable_vortex=True,  enable_MR=False)),
]

# ==============================================================================
# PART 1: SELF-CONSISTENT BPT GAP EQUATION & PARALLEL GAPTABLE BUILDER
# ==============================================================================
N_PHI_G, N_AZ_G = 24, 6
PHI_GG, AZ_GG = np.meshgrid(
    np.linspace(0.0, np.pi, N_PHI_G, endpoint=False) + 0.5 * np.pi / N_PHI_G,
    np.linspace(0.0, np.pi, N_AZ_G, endpoint=False) + 0.5 * np.pi / N_AZ_G,
    indexing="ij",
)
Y2_G = 2.0 * (np.cos(2.0 * PHI_GG) ** 2)
VR_SQ_G = 1.0 + (R_CORR ** 2) * np.cos(AZ_GG)

T_GRID_DEFAULT = np.array([0.025, 0.08, 0.16, 0.28, 0.45, 0.65, 0.85, 0.96, 1.00])
S_GRID_DEFAULT = np.array([0.0, 0.12, 0.28, 0.48, 0.68, 0.84, 0.94, 1.00])


def _vp_gap(phi0, c_axis=False):
    if c_axis:
        return np.sqrt(VR_SQ_G + 1e-18)
    return np.sqrt(
        S_ANISO * VR_SQ_G * (np.sin(PHI_GG - phi0) ** 2)
        + S_ANISO * (np.sin(AZ_GG) ** 2)
        + 1e-18
    )


def matsubara_F(d, t, b, Z, vp, g_B=0.0, g_u=0.0):
    t_eff = max(t, 0.025)
    n_max = max(45, min(360, int(np.ceil(13.0 / t_eff))))
    wn = t_eff * (np.arange(n_max) + 0.5)
    g_tot = g_B + g_u

    if b < 1e-8:
        wt = wn + g_tot
        if g_tot > 0 and d > 0:
            d2Y2 = (d ** 2) * Y2_G
            for _ in range(8):
                g_avg = np.mean(
                    wt[:, None, None] / np.sqrt(wt[:, None, None] ** 2 + d2Y2[None, :, :]),
                    axis=(1, 2),
                )
                wt_new = wn + g_B * g_avg + (g_u / g_avg if g_u > 0 else 0.0)
                if np.max(np.abs(wt_new - wt)) < 1e-8:
                    wt = wt_new
                    break
                wt = 0.7 * wt_new + 0.3 * wt
        val = np.mean(
            Y2_G[None, :, :] / np.sqrt(wt[:, None, None] ** 2 + (d ** 2) * Y2_G[None, :, :]),
            axis=(1, 2),
        )
        diffs = val - 1.0 / wn
        tail = diffs[-1] * wn[-1] / 2.0
        return float(t_eff * np.sum(diffs) + tail)

    fac = 2.0 / (np.sqrt(b) * vp)
    fac_sq = fac ** 2
    d2_Y2 = (d ** 2) * Y2_G
    zb = Z * b

    total = 0.0
    chunk = 60
    for i0 in range(0, n_max, chunk):
        wi = wn[i0:i0 + chunk]
        wt = (wi + g_tot).astype(np.complex128)
        if g_tot > 0 and d > 0:
            prev_e = 1e9
            for _ in range(4):
                z = (1j * wt[:, None, None] - zb) * fac[None, :, :]
                W = wofz(z)
                Wp = (2j / np.sqrt(np.pi)) - 2.0 * z * W
                P = -1j * np.sqrt(np.pi) * fac_sq[None, :, :] * Wp * d2_Y2[None, :, :]
                inv_sq = 1.0 / np.sqrt(1.0 + P)
                g_t = np.mean(inv_sq, axis=(1, 2))
                wt_new = wi + g_B * g_t + (g_u / g_t if g_u > 0 else 0.0)
                err = float(np.max(np.abs(wt_new - wt)))
                if err < 1e-6:
                    wt = wt_new
                    break
                wt = wt_new if err < 0.8 * prev_e else 0.7 * wt_new + 0.3 * wt
                prev_e = err
        else:
            z = (1j * wt[:, None, None] - zb) * fac[None, :, :]
            W = wofz(z)
            if d > 0:
                Wp = (2j / np.sqrt(np.pi)) - 2.0 * z * W
                P = -1j * np.sqrt(np.pi) * fac_sq[None, :, :] * Wp * d2_Y2[None, :, :]
                inv_sq = 1.0 / np.sqrt(1.0 + P)
            else:
                inv_sq = 1.0
        term = np.mean(
            Y2_G[None, :, :] * inv_sq * (np.sqrt(np.pi) * fac[None, :, :]) * W,
            axis=(1, 2),
        )
        diffs = np.real(term) - 1.0 / wi
        total += np.sum(diffs)
    tail = diffs[-1] * wn[-1] / 2.0
    return float(t_eff * total + tail)


def _solve_row_worker(task):
    """Solve one (gt_id, phi0_idx, t_idx) row: Hc2/B0 and scaled gap d(s)."""
    gt_id, phi0_idx, t_idx, Z_ab, g_B, g_u, ln_tc = task
    t = float(T_GRID_DEFAULT[t_idx])
    phi0 = 0.0 if phi0_idx == 0 else math.pi / 4.0
    vp = _vp_gap(phi0)

    def solve_single(b_val, n_grid=22):
        if t >= 1.0 - 1e-9:
            return 0.0
        rhs = math.log(t) + ln_tc
        if Z_ab <= 1e-9 or b_val < 1e-8:
            f0 = matsubara_F(0.0, t, b_val, 0.0, vp, g_B, g_u)
            if f0 <= rhs:
                return 0.0
            return float(brentq(lambda d: matsubara_F(d, t, b_val, 0.0, vp, g_B, g_u) - rhs, 0.0, 0.255, xtol=1e-4))
        d_grid = np.linspace(0.0, 0.25, n_grid)
        dOmega = np.zeros_like(d_grid)
        for k_i in range(1, n_grid):
            d_k = d_grid[k_i]
            dOmega[k_i] = d_k * (rhs - matsubara_F(d_k, t, b_val, Z_ab, vp, g_B, g_u))
        Omega = np.zeros_like(d_grid)
        Omega[1:] = np.cumsum(0.5 * (dOmega[:-1] + dOmega[1:]) * np.diff(d_grid))
        idx = int(np.argmin(Omega))
        if idx == 0 or Omega[idx] >= -1e-7:
            return 0.0
        lo = d_grid[max(0, idx - 1)]
        hi = d_grid[min(len(d_grid) - 1, idx + 1)]
        f_lo = rhs - matsubara_F(lo, t, b_val, Z_ab, vp, g_B, g_u)
        f_hi = rhs - matsubara_F(hi, t, b_val, Z_ab, vp, g_B, g_u)
        if f_lo * f_hi < 0:
            return float(brentq(lambda d: rhs - matsubara_F(d, t, b_val, Z_ab, vp, g_B, g_u), lo, hi, xtol=1e-4))
        return float(d_grid[idx])

    if t >= 1.0 - 1e-6:
        bc2 = 0.0
    elif Z_ab <= 1e-9:
        rhs = math.log(t) + ln_tc
        if matsubara_F(0.0, t, 0.0, 0.0, vp, g_B, g_u) <= rhs:
            bc2 = 0.0
        else:
            hi = 0.25
            while matsubara_F(0.0, t, hi, 0.0, vp, g_B, g_u) > rhs and hi < 6.0:
                hi *= 1.8
            bc2 = float(brentq(lambda b: matsubara_F(0.0, t, b, 0.0, vp, g_B, g_u) - rhs, 1e-6, hi, xtol=1e-4))
    else:
        lo, hi = 0.0, 0.48
        if solve_single(lo) <= 1e-6:
            bc2 = 0.0
        else:
            while solve_single(hi, n_grid=15) > 1e-6 and hi < 4.0:
                hi *= 1.5
            for _ in range(11):
                mid = 0.5 * (lo + hi)
                if solve_single(mid, n_grid=15) > 1e-6:
                    lo = mid
                else:
                    hi = mid
            bc2 = 0.5 * (lo + hi)

    d_row = np.zeros(len(S_GRID_DEFAULT))
    if bc2 > 1e-6:
        for is_, s in enumerate(S_GRID_DEFAULT):
            b_eval = (0.997 if s >= 1.0 else s) * bc2
            d_row[is_] = solve_single(b_eval)
    return gt_id, phi0_idx, t_idx, bc2, d_row


class GapTable:
    """Self-consistent Pauli + orbital BPT order parameter Delta(T, H, phi0)."""

    def __init__(self, B0, Z_ab, g_B, g_u, bc2_100, bc2_110, d_s_100, d_s_110):
        self.B0 = B0
        self.Z_ab = Z_ab
        self.g_B = g_B
        self.g_u = g_u
        self.t_grid = T_GRID_DEFAULT
        self.s_grid = S_GRID_DEFAULT
        self.bc2_100 = bc2_100
        self.bc2_110 = bc2_110
        self.d_s_100 = d_s_100
        self.d_s_110 = d_s_110
        self.interp_100 = RegularGridInterpolator((self.t_grid, self.s_grid), self.d_s_100, bounds_error=False, fill_value=0.0)
        self.interp_110 = RegularGridInterpolator((self.t_grid, self.s_grid), self.d_s_110, bounds_error=False, fill_value=0.0)

    def hc2(self, T_K, phi0=0.0):
        t = np.clip(T_K / TC_EXP, self.t_grid[0], 1.0)
        b100 = float(np.interp(t, self.t_grid, self.bc2_100))
        b110 = float(np.interp(t, self.t_grid, self.bc2_110))
        w = 0.5 * (1.0 + np.cos(4.0 * phi0))
        return self.B0 * (w * b100 + (1.0 - w) * b110)

    def gap(self, T_K, H_T, phi0=0.0):
        if T_K >= TC_EXP:
            return 0.0
        hc2_val = self.hc2(T_K, phi0)
        if H_T >= hc2_val or hc2_val <= 1e-6:
            return 0.0
        t = np.clip(T_K / TC_EXP, self.t_grid[0], self.t_grid[-1])
        s = np.clip(H_T / hc2_val, 0.0, 1.0)
        d100 = float(self.interp_100([[t, s]])[0])
        d110 = float(self.interp_110([[t, s]])[0])
        w = 0.5 * (1.0 + np.cos(4.0 * phi0))
        return w * d100 + (1.0 - w) * d110


def build_gaptables_parallel(specs, pool):
    """Build multiple self-consistent GapTables in parallel over (table, phi0, t_idx)."""
    tasks = []
    meta = {}
    for gt_id, B0, Z_ab, g_B, g_u in specs:
        ln_tc = matsubara_F(0.0, 1.0, 0.0, 0.0, _vp_gap(0.0), g_B, g_u)
        meta[gt_id] = (B0, Z_ab, g_B, g_u)
        for phi0_idx in (0, 1):
            for t_idx in range(len(T_GRID_DEFAULT)):
                tasks.append((gt_id, phi0_idx, t_idx, Z_ab, g_B, g_u, ln_tc))
    results = pool.map(_solve_row_worker, tasks)
    tables = {}
    for gt_id, (B0, Z_ab, g_B, g_u) in meta.items():
        bc2 = [np.zeros(len(T_GRID_DEFAULT)), np.zeros(len(T_GRID_DEFAULT))]
        ds_arr = [np.zeros((len(T_GRID_DEFAULT), len(S_GRID_DEFAULT))),
                  np.zeros((len(T_GRID_DEFAULT), len(S_GRID_DEFAULT)))]
        tables[gt_id] = (B0, Z_ab, g_B, g_u, bc2, ds_arr)
    for gt_id, phi0_idx, t_idx, bc2_v, d_row in results:
        tables[gt_id][4][phi0_idx][t_idx] = bc2_v
        tables[gt_id][5][phi0_idx][t_idx, :] = d_row
    out = {}
    for gt_id, (B0, Z_ab, g_B, g_u, bc2, ds_arr) in tables.items():
        out[gt_id] = GapTable(B0, Z_ab, g_B, g_u, bc2[0], bc2[1], ds_arr[0], ds_arr[1])
    return out


# ==============================================================================
# PART 2: REAL-FREQUENCY KELDYSH / BPT HEAVY-BAND KERNEL & TWO-SECTOR MODEL
# ==============================================================================
def _make_grid(n_phi, n_az):
    phi = np.linspace(0.0, np.pi, n_phi, endpoint=False) + 0.5 * np.pi / n_phi
    az = np.linspace(0.0, np.pi, n_az, endpoint=False) + 0.5 * np.pi / n_az
    pg, ag = np.meshgrid(phi, az, indexing="ij")
    y2 = 2.0 * (np.cos(2.0 * pg) ** 2)
    vr2 = 1.0 + (R_CORR ** 2) * np.cos(ag)
    vxx = 2.0 * vr2 * (np.cos(pg) ** 2)
    vyy = 2.0 * vr2 * (np.sin(pg) ** 2)
    vxy = 2.0 * vr2 * np.cos(pg) * np.sin(pg)
    return pg, ag, y2, vr2, vxx, vyy, vxy


G0 = _make_grid(160, 8)
GB = _make_grid(80, 6)

N_X = 20
_gx, _gw = np.polynomial.legendre.leggauss(N_X)
X_NODES = 7.2 * _gx
X_WEIGHTS = 7.2 * _gw * (6.0 / (np.pi ** 2)) * (X_NODES ** 2) / (np.cosh(X_NODES) ** 2)
X_WEIGHTS /= np.sum(X_WEIGHTS)


def bpt_heavy_tensor(t, b, d, Z, phi0, g_B, g_u, g_in_norm, c_res, H_soft, p_sf,
                     B0=B0_REF, vortex_on=True):
    g_N = g_B + g_u
    if d <= 1e-7:
        val = g_N / (g_N + g_in_norm)
        return val, val, 0.0, 1.0

    eps = (t / np.pi) * X_NODES
    H_T = b * B0
    zb = Z * b

    if b < 1e-7 or not vortex_on:
        pg, ag, y2, vr2, vxx, vyy, vxy = G0
        d2y2 = (d ** 2) * y2
        sig0 = -1j * g_N
        prev_e = 1e9
        for _ in range(18):
            et0 = -sig0 - zb
            g0 = np.mean(-1j / np.sqrt(1.0 - d2y2 / (et0 ** 2)))
            s_new = g_B * g0 - (g_u / g0 if g_u > 0 else 0.0)
            err = abs(s_new - sig0)
            if err < 1e-7:
                sig0 = s_new
                break
            sig0 = s_new if err < 0.8 * prev_e else 0.65 * s_new + 0.35 * sig0
            prev_e = err
        N0 = float(np.clip(-np.imag(g0), 0.0, 1.0))

        delta_max_K = 2.0 * np.pi * TC_EXP * np.sqrt(2.0) * d
        omega_s_K = c_res * delta_max_K * max(0.0, 1.0 - H_T / H_soft)
        S_sf = (N0 ** p_sf) + (1.0 - (N0 ** p_sf)) * np.exp(-min(omega_s_K / max(t * TC_EXP, 1e-4), 60.0))
        g_in = g_in_norm * S_sf

        sigma = -1j * np.full(N_X, g_N, dtype=np.complex128)
        prev_e = 1e9
        for _ in range(25):
            et = eps - sigma + 1j * g_in - zb
            g_pi = -1j / np.sqrt(1.0 - d2y2[None, :, :] / (et[:, None, None] ** 2))
            g_avg = np.mean(g_pi, axis=(1, 2))
            s_new = g_B * g_avg - (g_u / g_avg if g_u > 0 else 0.0)
            err = float(np.max(np.abs(s_new - sigma)))
            if err < 1e-7:
                sigma = s_new
                break
            sigma = s_new if err < 0.8 * prev_e else 0.65 * s_new + 0.35 * sigma
            prev_e = err
        dos = -np.imag(g_pi)
        g_tr = (-np.imag(sigma)[:, None, None] + g_in) + (
            np.real(g_pi / et[:, None, None]) / (-dos - 1e-30)
        ) * d2y2[None, :, :]
        kern = dos * (g_N / np.maximum(g_tr, 1e-30))
    else:
        pg, ag, y2, vr2, vxx, vyy, vxy = GB
        d2y2 = (d ** 2) * y2
        vp = np.sqrt(S_ANISO * vr2 * (np.sin(pg - phi0) ** 2) + S_ANISO * (np.sin(ag) ** 2) + 1e-18)
        fac = 2.0 / (np.sqrt(b) * vp)
        fac_sq = fac ** 2

        sig0 = -1j * g_N
        prev_e = 1e9
        for _ in range(10):
            z0 = (-sig0 - zb) * fac
            W0 = wofz(z0)
            Wp0 = (2j / np.sqrt(np.pi)) - 2.0 * z0 * W0
            P0 = -1j * np.sqrt(np.pi) * fac_sq * Wp0 * d2y2
            g0 = np.mean(-1j / np.sqrt(1.0 + P0))
            s_new = g_B * g0 - (g_u / g0 if g_u > 0 else 0.0)
            err = abs(s_new - sig0)
            if err < 1e-6:
                sig0 = s_new
                break
            sig0 = s_new if err < 0.8 * prev_e else 0.6 * s_new + 0.4 * sig0
            prev_e = err
        N0 = float(np.clip(-np.imag(g0), 0.0, 1.0))

        delta_max_K = 2.0 * np.pi * TC_EXP * np.sqrt(2.0) * d
        omega_s_K = c_res * delta_max_K * max(0.0, 1.0 - H_T / H_soft)
        S_sf = (N0 ** p_sf) + (1.0 - (N0 ** p_sf)) * np.exp(-min(omega_s_K / max(t * TC_EXP, 1e-4), 60.0))
        g_in = g_in_norm * S_sf

        sigma = -1j * np.full(N_X, g_N, dtype=np.complex128)
        prev_e = 1e9
        for _ in range(14):
            et = eps - sigma + 1j * g_in - zb
            z = et[:, None, None] * fac[None, :, :]
            W = wofz(z)
            Wp = (2j / np.sqrt(np.pi)) - 2.0 * z * W
            P = -1j * np.sqrt(np.pi) * fac_sq[None, :, :] * Wp * d2y2[None, :, :]
            g_pi = -1j / np.sqrt(1.0 + P)
            g_avg = np.mean(g_pi, axis=(1, 2))
            s_new = g_B * g_avg - (g_u / g_avg if g_u > 0 else 0.0)
            err = float(np.max(np.abs(s_new - sigma)))
            if err < 1e-6:
                sigma = s_new
                break
            sigma = s_new if err < 0.8 * prev_e else 0.6 * s_new + 0.4 * sigma
            prev_e = err

        dos = -np.imag(g_pi)
        vortex_term = np.sqrt(np.pi) * fac[None, :, :] * (
            np.imag(g_pi * W) / (-dos - 1e-30)
        ) * d2y2[None, :, :]
        g_tr = (-np.imag(sigma)[:, None, None] + g_in) + vortex_term
        kern = dos * (g_N / np.maximum(g_tr, 1e-30))

    kxx = float(np.sum(X_WEIGHTS * np.mean(vxx[None, :, :] * kern, axis=(1, 2))))
    kyy = float(np.sum(X_WEIGHTS * np.mean(vyy[None, :, :] * kern, axis=(1, 2))))
    kxy = float(np.sum(X_WEIGHTS * np.mean(vxy[None, :, :] * kern, axis=(1, 2))))
    return kxx, kyy, kxy, N0


def open_circuit_kappa(kxx, kyy, kxy, J_angle):
    c, s = math.cos(J_angle), math.sin(J_angle)
    kLL = kxx * (c ** 2) + kyy * (s ** 2) + 2.0 * kxy * c * s
    kTT = kxx * (s ** 2) + kyy * (c ** 2) - 2.0 * kxy * c * s
    kLT = (kyy - kxx) * c * s + kxy * (c ** 2 - s ** 2)
    return kLL - (kLT ** 2) / max(kTT, 1e-12)


def kappa_eval(gt, p, T_K, H_T, J_angle, theta_angle, geom_scale=1.0,
               enable_uncond=True, enable_inelastic=True, enable_vortex=True, enable_MR=True):
    phi0 = J_angle + theta_angle
    eta = p["eta"] if enable_uncond else 0.0
    k0N_tot = L0_UNIT / p["w0_N"]
    k0N_sc = (1.0 - eta) * k0N_tot

    d = gt.gap(T_K, H_T, phi0)

    g_B, g_u = p["g_B"], p["g_u"]
    g_N = g_B + g_u
    if enable_inelastic:
        dh = abs(H_STAR - H_T) + p["h_N"]
        Bh = p["c_N"] / (dh ** p["beta_N"])
        TFL_h = p["a_tN"] * (dh ** p["nu_N"])
        r_in = Bh * (T_K ** 2) / ((1.0 + (T_K / TFL_h) ** 2) ** (p["alpha_N"] / 2.0))
        g_in_norm = g_N * r_in
    else:
        g_in_norm = 0.0

    kxx, kyy, kxy, _ = bpt_heavy_tensor(
        T_K / TC_EXP, H_T / gt.B0, d, gt.Z_ab, phi0, g_B, g_u, g_in_norm,
        c_res=p["c_res"], H_soft=p["H_soft"], p_sf=p["p_sf"],
        B0=gt.B0, vortex_on=enable_vortex,
    )
    k_node = k0N_sc * open_circuit_kappa(kxx, kyy, kxy, J_angle)

    if enable_uncond and eta > 0:
        w0_u = p["w0_N"] / eta
        if enable_inelastic:
            dh_u = abs(H_STAR - H_T) + p["h0_u"]
            Bu = p["c_u"] / (dh_u ** p["beta_u"])
            TFL_u = p["a_tu"] * ((abs(H_STAR - H_T) + p["h0_tu"]) ** p["nu_u"])
            w_in_u = Bu * (T_K ** 2) / ((1.0 + (T_K / TFL_u) ** 2) ** (p["alpha_u"] / 2.0))
        else:
            w_in_u = 0.0
        w_u0 = w0_u + w_in_u
        if enable_MR:
            mu_eff = max(0.0, p["mu_u"] * (1.0 + p["delta4"] * math.cos(4.0 * phi0)))
            wt_H = mu_eff * H_T * (w0_u / w_u0)
            arg2 = (wt_H ** 2) * (math.sin(theta_angle) ** 2)
            mr_fac = 1.0 + arg2 / (1.0 + p["s_MR"] * arg2)
        else:
            mr_fac = 1.0
        k_unp = L0_UNIT / (w_u0 * mr_fac)
    else:
        k_unp = 0.0

    return geom_scale * (k_node + k_unp), geom_scale * k_node, geom_scale * k_unp


def _evaluate_suite_worker(job):
    label, gt, p, kw = job
    G_Kim = p["G_Kim"]

    r_pag = []
    for H_val, key in [(0.0, "0T"), (1.0, "1T"), (2.0, "2T"), (4.0, "4T"),
                       (6.0, "6T"), (8.0, "8T"), (10.0, "10T"), (11.5, "11.5T")]:
        for T, o in EXP_PAGLIONE_NONQ[key]:
            r_pag.append((kappa_eval(gt, p, T, H_val, 0.0, 0.0, **kw)[0] - o) / o)
    r_pagN = []
    for H_val, key in [(13.0, "13T"), (15.0, "15T"), (17.0, "17T")]:
        for T, o in EXP_PAGLIONE_NORM[key]:
            r_pagN.append((kappa_eval(gt, p, T, H_val, 0.0, 0.0, **kw)[0] - o) / o)
    r_lee = [(kappa_eval(gt, p, T, H, 0.0, th, **kw)[0] - o) / o for H, T, th, o in EXP_LEE_2024]
    r_kimH = []
    for T_mK, key in [(105, "105mK_perp"), (149, "149mK_perp"), (189, "189mK_perp"),
                      (251, "251mK_perp"), (330, "330mK_perp")]:
        for H, o in EXP_KIM_2016_H[key]:
            r_kimH.append((kappa_eval(gt, p, T_mK * 1e-3, H, math.pi / 4.0, math.pi / 4.0, geom_scale=G_Kim, **kw)[0] - o) / o)
    r_kimT = [(kappa_eval(gt, p, T, 11.0, math.pi / 4.0, math.pi / 4.0, geom_scale=G_Kim, **kw)[0] - o) / o for T, o in EXP_KIM_2016_11T]
    r_kimA = [(kappa_eval(gt, p, T, H, math.pi / 4.0, th, geom_scale=G_Kim, **kw)[0] - o) / o for H, T, th, o in EXP_KIM_2017_ANG]

    # Strictly non-Q-phase anomaly metrics (H <= 9 T for T < 0.30 K; T >= 0.30 K for H = 11-11.5 T)
    pl110 = [kappa_eval(gt, p, 0.105, H, math.pi / 4.0, math.pi / 4.0, geom_scale=G_Kim, **kw)[0] for H in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0]]
    flat110 = 100.0 * (max(pl110) - min(pl110)) / max(np.mean(pl110), 1e-9)
    pl100 = [kappa_eval(gt, p, 0.10, H, 0.0, 0.0, **kw)[0] for H in [4.0, 5.0, 6.0, 7.0, 8.0, 9.0]]
    flat100 = 100.0 * (max(pl100) - min(pl100)) / max(np.mean(pl100), 1e-9)
    met8 = kappa_eval(gt, p, 0.11, 8.0, 0.0, 0.0, **kw)[0] / max(kappa_eval(gt, p, 0.50, 8.0, 0.0, 0.0, **kw)[0], 1e-9)
    met11p5 = kappa_eval(gt, p, 0.316, 11.5, 0.0, 0.0, **kw)[0] / max(kappa_eval(gt, p, 0.481, 11.5, 0.0, 0.0, **kw)[0], 1e-9)
    met110 = kappa_eval(gt, p, 0.32, 11.0, math.pi / 4.0, math.pi / 4.0, geom_scale=G_Kim, **kw)[0] / max(
        kappa_eval(gt, p, 0.56, 11.0, math.pi / 4.0, math.pi / 4.0, geom_scale=G_Kim, **kw)[0], 1e-9
    )
    k0_k90 = kappa_eval(gt, p, 0.09, 7.0, 0.0, 0.0, **kw)[0] / max(kappa_eval(gt, p, 0.09, 7.0, 0.0, math.pi / 2.0, **kw)[0], 1e-9)

    rms = lambda a: 100.0 * float(np.sqrt(np.mean(np.square(a))))
    p_sc, p_n, lee, kh, k11, ka = rms(r_pag), rms(r_pagN), rms(r_lee), rms(r_kimH), rms(r_kimT), rms(r_kimA)
    j_all = math.sqrt((p_sc**2 + p_n**2 + lee**2 + kh**2 + k11**2 + ka**2) / 6.0)
    j_sc = math.sqrt((p_sc**2 + lee**2 + kh**2 + k11**2 + ka**2) / 5.0)
    return label, dict(
        PagSC=p_sc, PagN=p_n, Lee=lee, KimH=kh, Kim11T=k11, KimA=ka,
        J_all=j_all, J_sc=j_sc, flat110=flat110, flat100=flat100,
        met8=met8, met11p5=met11p5, met110=met110, k0_k90=k0_k90,
        eta=p["eta"] if kw["enable_uncond"] else 0.0, G_Kim=G_Kim, B0=gt.B0,
    )


# ==============================================================================
# VERIFICATION CHECKS 1-5
# ==============================================================================
def run_check1_benchmarks():
    print("=" * 94)
    print("CHECK 1: MICROSCOPIC BCS / BPT THEORETICAL BENCHMARKS")
    print("=" * 94)
    d0_clean = brentq(lambda d: math.log(0.025) - matsubara_F(d, 0.025, 0.0, 0.0, _vp_gap(0.0)), 0.15, 0.28, xtol=1e-5)
    ratio_dmax_tc = 2.0 * math.pi * math.sqrt(2.0) * d0_clean
    print(f"  Clean d-wave gap: d0 = {d0_clean:.5f}, Delta_max/Tc = {ratio_dmax_tc:.4f} (VV2010: 0.241, 2.14)")
    assert abs(d0_clean - 0.241) < 0.002 and abs(ratio_dmax_tc - 2.141) < 0.015

    bc2_c = brentq(lambda b: math.log(0.05) - matsubara_F(0.0, 0.05, b, 0.0, _vp_gap(0.0, c_axis=True)), 0.3, 0.9, xtol=1e-3)
    bc2_100 = brentq(lambda b: math.log(0.05) - matsubara_F(0.0, 0.05, b, 0.0, _vp_gap(0.0)), 1.0, 2.0, xtol=1e-3)
    bc2_110 = brentq(lambda b: math.log(0.05) - matsubara_F(0.0, 0.05, b, 0.0, _vp_gap(np.pi / 4.0)), 0.8, 1.8, xtol=1e-3)
    print(f"  Orbital Hc2(t=0.05, Z=0)/B0: c={bc2_c:.4f} (0.57), [100]={bc2_100:.4f} (1.53), [110]={bc2_110:.4f} (1.29)")
    assert abs(bc2_c - 0.57) < 0.01 and abs(bc2_100 - 1.51) < 0.04 and abs(bc2_110 - 1.285) < 0.02

    g_test = 0.007
    k_univ = bpt_heavy_tensor(0.002, 0.0, d0_clean, 0.0, 0.0, 0.0, g_test, 0.0, 1.4, 11.8, 2.0)[0]
    k_analytic = 2.0 * g_test / (math.pi * math.sqrt(2.0) * d0_clean)
    ratio_univ = k_univ / k_analytic
    print(f"  Unitary universal limit: numeric={k_univ:.5f}, analytic={k_analytic:.5f}, ratio={ratio_univ:.4f} (finite-G: 1.010)")
    assert 0.99 < ratio_univ < 1.03

    k_b0 = bpt_heavy_tensor(0.05, 0.0, d0_clean, 0.0, 0.0, 0.0, g_test, 0.0, 1.4, 11.8, 2.0)[0]
    k_bsm = bpt_heavy_tensor(0.05, 1e-5, d0_clean, 0.0, 0.0, 0.0, g_test, 0.0, 1.4, 11.8, 2.0)[0]
    print(f"  Continuity b->0+ (t=0.05): b=0 -> {k_b0:.6f}, b=1e-5 -> {k_bsm:.6f} (rel diff={100*abs(k_b0-k_bsm)/k_b0:.3f}%)")
    assert abs(k_b0 - k_bsm) / k_b0 < 0.01


def verify_dataset_hygiene():
    """Programmatically verify data hygiene and non-Q-phase scope boundaries."""
    for k in ("0T", "1T", "2T", "4T"):
        assert all(not (abs(T - 2.0) < 0.01 and v > 4.5) for T, v in EXP_PAGLIONE_NONQ[k])
    for k in ("10T", "11.5T"):
        assert all(T >= 0.30 for T, _ in EXP_PAGLIONE_NONQ[k])
        assert all(T < 0.30 for T, _ in EXP_PAGLIONE_Q_EXCL[k])
    assert all(H <= 7.0 for H, _, _, _ in EXP_LEE_2024)
    assert all(H <= 7.0 for H, _, _, _ in EXP_KIM_2017_ANG)
    for k, pts in EXP_KIM_2016_H.items():
        if int(k.split("mK")[0]) < 300:
            assert all(H <= 9.01 for H, _ in pts)
    assert all(T >= 0.30 for T, _ in EXP_KIM_2016_11T)

    n_pag_sc = sum(len(v) for v in EXP_PAGLIONE_NONQ.values())
    n_pag_n = sum(len(v) for v in EXP_PAGLIONE_NORM.values())
    n_lee = len(EXP_LEE_2024)
    n_kimh = sum(len(v) for v in EXP_KIM_2016_H.values())
    n_kim11 = len(EXP_KIM_2016_11T)
    n_kima = len(EXP_KIM_2017_ANG)
    n_in = n_pag_sc + n_pag_n + n_lee + n_kimh + n_kim11 + n_kima
    n_q = sum(len(v) for v in EXP_PAGLIONE_Q_EXCL.values()) + len(EXP_LEE_2025_Q_EXCL)
    assert (n_pag_sc, n_pag_n, n_lee, n_kimh, n_kim11, n_kima, n_in, n_q) == (294, 76, 15, 86, 23, 11, 505, 30)
    return n_in, n_q


def main():
    t0 = time.time()
    n_workers = min(16, os.cpu_count() or 1)
    run_check1_benchmarks()

    print("\n" + "=" * 94)
    print("CHECK 2: SELF-CONSISTENT PAULI-LIMITED vs PURELY ORBITAL GAP TABLES (BUILT FROM SCRATCH)")
    print("=" * 94)
    tg0 = time.time()
    # Build the 4 genuinely distinct self-consistent (Z_ab, g_B, g_u) GapTables:
    # clean Pauli (FULL), clean Orbital (FULL_ORB), plus dirty-limit Pauli tables
    # for Refit: No uncondensed (g_B=0.0114) and Refit: No vortex (g_u=0.0155).
    # Clean-limit ablations with Gamma_N < 8e-4 share the clean Pauli/Orbital table
    # (exact B0 scaling for free-B0 orbital refit).
    refit_map = {lbl: (B0_v, Z_v, p_v, kw_v) for lbl, B0_v, Z_v, p_v, kw_v in REFIT_CONFIGS}
    gt_specs = [
        ("FULL",     B0_REF, Z_AB_REF, PARAMS_FULL["g_B"], PARAMS_FULL["g_u"]),
        ("FULL_ORB", B0_REF, 0.0,      PARAMS_FULL["g_B"], PARAMS_FULL["g_u"]),
        ("NO_UNCOND", B0_REF, Z_AB_REF, refit_map["Refit: No uncondensed"][2]["g_B"], refit_map["Refit: No uncondensed"][2]["g_u"]),
        ("NO_VORTEX", B0_REF, Z_AB_REF, refit_map["Refit: No vortex scattering"][2]["g_B"], refit_map["Refit: No vortex scattering"][2]["g_u"]),
    ]

    with Pool(processes=n_workers) as pool:
        gts = build_gaptables_parallel(gt_specs, pool)
        tg_dt = time.time() - tg0
        gt_f = gts["FULL"]
        gt_fo = gts["FULL_ORB"]
        b0_free = refit_map["Refit: No Pauli (free B0)"][0]
        gt_of = GapTable(b0_free, 0.0, gt_fo.g_B, gt_fo.g_u, gt_fo.bc2_100, gt_fo.bc2_110, gt_fo.d_s_100, gt_fo.d_s_110)
        print(f"  Built {len(gt_specs)} self-consistent GapTables in {tg_dt:.2f} s ({n_workers} workers)")
        print("  T(K)  | Pauli (B0=28.5, Z=0.415) [100]/[110]  d(Hc2-)/d0 | Orb(28.5) [100]/[110] | Orb(8.70) [100]/[110]")
        for T in [0.10, 0.33, 0.60, 1.00, 1.50, 2.00]:
            h100_p, h110_p = gt_f.hc2(T, 0.0), gt_f.hc2(T, math.pi / 4.0)
            d0_p = gt_f.gap(T, 0.0)
            dj_p = gt_f.gap(T, 0.99 * h100_p) / max(d0_p, 1e-9)
            h100_o, h110_o = gt_fo.hc2(T, 0.0), gt_fo.hc2(T, math.pi / 4.0)
            h100_f, h110_f = gt_of.hc2(T, 0.0), gt_of.hc2(T, math.pi / 4.0)
            print(f"  {T:4.2f}  |   {h100_p:5.2f} T / {h110_p:5.2f} T            {dj_p:5.3f}      |   {h100_o:5.2f} T / {h110_o:5.2f} T   |   {h100_f:5.2f} T / {h110_f:5.2f} T")
        dj_orb = gt_fo.gap(0.10, 0.99 * gt_fo.hc2(0.10, 0.0)) / gt_fo.gap(0.10, 0.0)
        aniso_orb = 100.0 * (gt_of.hc2(0.10, 0.0) / gt_of.hc2(0.10, math.pi / 4.0) - 1.0)
        print(f"  Orbital transition check (0.10 K): d(0.99 Hc2)/d0 = {dj_orb:.3f} (second-order), [100]/[110] anisotropy = +{aniso_orb:.1f}%")
        assert 11.4 < gt_f.hc2(0.10, 0.0) < 12.1
        assert gt_f.gap(0.10, 0.99 * gt_f.hc2(0.10, 0.0)) / gt_f.gap(0.10, 0.0) > 0.50
        assert dj_orb < 0.15
        assert gt_of.hc2(0.10, 0.0) / gt_of.hc2(0.10, math.pi / 4.0) > 1.14  # Unphysical 16% orbital anisotropy
        assert gt_of.hc2(2.00, 0.0) < 2.5  # Fails Hc2(2.0 K) ~ 4.6 T by >2x

        print("\n" + "=" * 94)
        print("CHECK 3: NON-Q-PHASE FIT (505 PTS), PER-CURVE AUDIT, G_Kim RATIOS, & Q-PHASE DIAGNOSTICS")
        print("=" * 94)
        n_in, n_q = verify_dataset_hygiene()
        print(f"  Verified in-scope non-Q-phase points: {n_in} (PagSC=294, PagN=76, Lee=15, KimH=86, Kim11T=23, KimA=11)")
        print(f"  Separated out-of-scope Q-phase / H>9T (T<0.30K) diagnostics (NEVER FITTED): {n_q} (PagQ=27, LeeQ_11T=3)")

        # Evaluate FULL + 5 fixed ablations + 7 refitted ablations in parallel
        eval_jobs = [
            ("FULL (all 5 active)",         gt_f,  PARAMS_FULL, dict(enable_uncond=True,  enable_inelastic=True,  enable_vortex=True,  enable_MR=True)),
            ("Fixed: No uncondensed",       gt_f,  PARAMS_FULL, dict(enable_uncond=False, enable_inelastic=True,  enable_vortex=True,  enable_MR=True)),
            ("Fixed: No QCP inelastic",     gt_f,  PARAMS_FULL, dict(enable_uncond=True,  enable_inelastic=False, enable_vortex=True,  enable_MR=True)),
            ("Fixed: No Pauli (B0=28.5)",   gt_fo, PARAMS_FULL, dict(enable_uncond=True,  enable_inelastic=True,  enable_vortex=True,  enable_MR=True)),
            ("Fixed: No vortex scattering", gt_f,  PARAMS_FULL, dict(enable_uncond=True,  enable_inelastic=True,  enable_vortex=False, enable_MR=True)),
            ("Fixed: No orbital MR",        gt_f,  PARAMS_FULL, dict(enable_uncond=True,  enable_inelastic=True,  enable_vortex=True,  enable_MR=False)),
        ]
        gt_for_refit = {
            "Refit: No uncondensed":       gts["NO_UNCOND"],
            "Refit: No QCP inelastic":     gt_f,
            "Refit: No Pauli (B0=28.5)":   gt_fo,
            "Refit: No Pauli (28.5, SC)":  gt_fo,
            "Refit: No Pauli (free B0)":   gt_of,
            "Refit: No vortex scattering": gts["NO_VORTEX"],
            "Refit: No orbital MR":        gt_f,
        }
        for lbl, _, _, p_v, kw_v in REFIT_CONFIGS:
            eval_jobs.append((lbl, gt_for_refit[lbl], p_v, kw_v))

        suite_out = dict(pool.map(_evaluate_suite_worker, eval_jobs))

    r_full = suite_out["FULL (all 5 active)"]
    print(f"\n  FULL unified model: J_all = {r_full['J_all']:.2f}%, J_sc = {r_full['J_sc']:.2f}% | "
          f"PagSC={r_full['PagSC']:.1f}%, PagN={r_full['PagN']:.1f}%, Lee={r_full['Lee']:.1f}%, "
          f"KimH={r_full['KimH']:.1f}%, Kim11T={r_full['Kim11T']:.1f}%, KimA={r_full['KimA']:.1f}%")
    print(f"  Non-Q-phase anomalies: flat110(4-9T)={r_full['flat110']:.1f}% (obs 2.8%), "
          f"flat100(4-9T)={r_full['flat100']:.1f}% (obs 4-8T: 12.3%), "
          f"met100_8T={r_full['met8']:.2f} (obs 1.35), met100_11.5T={r_full['met11p5']:.2f} (obs 1.28), "
          f"met110={r_full['met110']:.2f} (obs 1.15), k0/k90(7T)={r_full['k0_k90']:.2f} (obs 2.05)")

    # Per-field breakdown of Paglione non-Q
    print("\n  Paglione 2016 non-Q per-field RMS breakdown:")
    sc_only_res = []
    for H_val, k in [(0.0,"0T"),(1.0,"1T"),(2.0,"2T"),(4.0,"4T"),(6.0,"6T"),(8.0,"8T"),(10.0,"10T"),(11.5,"11.5T")]:
        rr = []
        n_sc = 0
        for T, o in EXP_PAGLIONE_NONQ[k]:
            pred = kappa_eval(gt_f, PARAMS_FULL, T, H_val, 0.0, 0.0)[0]
            rel = (pred - o) / o
            rr.append(rel)
            if gt_f.gap(T, H_val, 0.0) > 1e-6:
                sc_only_res.append(rel)
                n_sc += 1
        print(f"    {k:5s} ({len(rr):2d} pts, {n_sc:2d} SC): RMS = {100*np.sqrt(np.mean(np.square(rr))):5.2f}%")
    print(f"    Strictly-SC subset ({len(sc_only_res)} pts with Delta>0): RMS = {100*np.sqrt(np.mean(np.square(sc_only_res))):5.2f}%")

    # Empirical Kim/Paglione ratio check (Reviewer Request 3a)
    p0_T = np.array([x[0] for x in EXP_PAGLIONE_NONQ["0T"]])
    p0_k = np.array([x[1] for x in EXP_PAGLIONE_NONQ["0T"]])
    r0 = [EXP_KIM_2016_H[k][0][1] / float(np.interp(int(k.split("mK")[0]) * 1e-3, p0_T, p0_k))
          for k in ["105mK_perp", "149mK_perp", "189mK_perp", "251mK_perp", "330mK_perp"]]
    p1_T = np.array([x[0] for x in EXP_PAGLIONE_NONQ["1T"]])
    p1_k = np.array([x[1] for x in EXP_PAGLIONE_NONQ["1T"]])
    k1_0 = [v for h, _, a, v in EXP_KIM_2017_ANG if h == 1.0 and a == 0.0][0]
    r1_long = k1_0 / float(np.interp(0.11, p1_T, p1_k))
    kA_H0 = np.array([h for h, _, a, _ in EXP_KIM_2017_ANG if a == 0.0])
    kA_v0 = np.array([v for h, _, a, v in EXP_KIM_2017_ANG if a == 0.0])
    r4_long = float(np.interp(4.0, kA_H0, kA_v0)) / float(np.interp(0.11, [x[0] for x in EXP_PAGLIONE_NONQ["4T"]], [x[1] for x in EXP_PAGLIONE_NONQ["4T"]]))
    r6_long = float(np.interp(6.0, kA_H0, kA_v0)) / float(np.interp(0.11, [x[0] for x in EXP_PAGLIONE_NONQ["6T"]], [x[1] for x in EXP_PAGLIONE_NONQ["6T"]]))
    p115_T = np.array([x[0] for x in EXP_PAGLIONE_NONQ["11.5T"]])
    p115_k = np.array([x[1] for x in EXP_PAGLIONE_NONQ["11.5T"]])
    rn_trans = [v / float(np.interp(T, p115_T, p115_k)) for T, v in EXP_KIM_2016_11T if 0.62 <= T <= 0.80]
    # Check sensitivity if G_Kim is forced to the zero-field mean instead of fitted value
    g0_mean = float(np.mean(r0))
    kH_g0 = 100.0 * float(np.sqrt(np.mean([((kappa_eval(gt_f, PARAMS_FULL, int(k.split("mK")[0])*1e-3, H, math.pi/4, math.pi/4, geom_scale=g0_mean)[0] - o) / o)**2 for k, pts in EXP_KIM_2016_H.items() for H, o in pts])))
    kA_g0 = 100.0 * float(np.sqrt(np.mean([((kappa_eval(gt_f, PARAMS_FULL, T, H, math.pi/4, th, geom_scale=g0_mean)[0] - o) / o)**2 for H, T, th, o in EXP_KIM_2017_ANG])))
    print(f"\n  Calibrated FULL parameters (8 intrinsic SC + 1 fitted inter-sample G_Kim):")
    print(f"    eta={PARAMS_FULL['eta']:.4f}, g_B={PARAMS_FULL['g_B']:.6f}, g_u={PARAMS_FULL['g_u']:.6f}, "
          f"c_res={PARAMS_FULL['c_res']:.3f}, p_sf={PARAMS_FULL['p_sf']:.3f}, "
          f"mu_u={PARAMS_FULL['mu_u']:.4f} T^-1, delta4={PARAMS_FULL['delta4']:.3f}, s_MR={PARAMS_FULL['s_MR']:.3f}, G_Kim={PARAMS_FULL['G_Kim']:.3f}")
    print(f"\n  Empirical Kim/Paglione ratios vs fitted G_Kim = {PARAMS_FULL['G_Kim']:.3f}:")
    print(f"    Zero-field (H=0, 105-330 mK):            {min(r0):.3f} to {max(r0):.3f} (mean {g0_mean:.3f})")
    print(f"    Finite-field longitudinal (1 T, 110 mK): {r1_long:.3f} (4 T interp: {r4_long:.3f}, 6 T interp: {r6_long:.3f})")
    print(f"    Normal state (11 T 45deg / 11.5 T 0deg): {min(rn_trans):.3f} to {max(rn_trans):.3f} (includes transverse MR)")
    print(f"    Forcing G_Kim = {g0_mean:.3f} (zero-field mean) degrades KimH {r_full['KimH']:.1f}%->{kH_g0:.1f}%, KimA {r_full['KimA']:.1f}%->{kA_g0:.1f}%")

    # Verify Kim 2017 [110] angular ordering at 5 T and 7 T (110 mK)
    G_k = PARAMS_FULL["G_Kim"]
    k5_0 = kappa_eval(gt_f, PARAMS_FULL, 0.11, 5.0, math.pi/4, 0.0, geom_scale=G_k)[0]
    k5_45 = kappa_eval(gt_f, PARAMS_FULL, 0.11, 5.0, math.pi/4, math.pi/4, geom_scale=G_k)[0]
    k5_80 = kappa_eval(gt_f, PARAMS_FULL, 0.11, 5.0, math.pi/4, math.radians(80.2), geom_scale=G_k)[0]
    k7_0 = kappa_eval(gt_f, PARAMS_FULL, 0.11, 7.0, math.pi/4, 0.0, geom_scale=G_k)[0]
    k7_45 = kappa_eval(gt_f, PARAMS_FULL, 0.11, 7.0, math.pi/4, math.pi/4, geom_scale=G_k)[0]
    k7_83 = kappa_eval(gt_f, PARAMS_FULL, 0.11, 7.0, math.pi/4, math.radians(83.1), geom_scale=G_k)[0]
    print(f"  Kim 2017 [110] ordering (110 mK): 5T: {k5_0:.3f}(0) > {k5_80:.3f}(80.2) > {k5_45:.3f}(45) [obs 1.355>1.127>0.916]; "
          f"7T: {k7_0:.3f}(0) > {k7_83:.3f}(83.1) > {k7_45:.3f}(45) [obs 1.428>1.011>0.906]")
    assert k5_0 > k5_80 > k5_45 and k7_0 > k7_83 > k7_45

    # Out-of-scope Q-phase / H > 9 T diagnostics (NEVER FITTED)
    print("\n  Out-of-scope Q-phase / H > 9 T (T < 0.30 K) diagnostics (30 pts, NOT FITTED):")
    for H_val, k in [(10.0, "10T"), (11.5, "11.5T")]:
        rr = [(kappa_eval(gt_f, PARAMS_FULL, T, H_val, 0.0, 0.0)[0] - o) / o for T, o in EXP_PAGLIONE_Q_EXCL[k]]
        print(f"    PagQ_excl {k:5s} (T<0.30K, {len(rr):2d} pts): RMS = {100*np.sqrt(np.mean(np.square(rr))):5.2f}%, mean err = {100*np.mean(rr):+5.2f}%")
    rr_lq = []
    for H, T, th, o in EXP_LEE_2025_Q_EXCL:
        pred = kappa_eval(gt_f, PARAMS_FULL, T, H, 0.0, th)[0]
        rr_lq.append((pred - o) / o)
        print(f"    LeeQ_11T (90 mK, th={math.degrees(th):4.1f} deg): obs={o:.3f}, pred={pred:.3f} ({100*(pred-o)/o:+5.1f}%)")
    print(f"    LeeQ_11T (3 pts, inside Q phase): RMS = {100*np.sqrt(np.mean(np.square(rr_lq))):5.2f}%")

    print("\n" + "=" * 94)
    print("CHECK 4: FIXED-PARAMETER (5) AND FULLY REFITTED (7) MECHANISTIC ABLATION TABLE")
    print("=" * 94)
    hdr = "  Variant                      |  J_all   J_sc  | PagSC  PagN   Lee  KimH Kim11T  KimA | fl110 fl100  m8  m11.5 m110 k0/90"
    print(hdr)
    print("  " + "-" * (len(hdr) - 2))
    order = [
        "FULL (all 5 active)",
        "Fixed: No uncondensed",
        "Fixed: No QCP inelastic",
        "Fixed: No Pauli (B0=28.5)",
        "Fixed: No vortex scattering",
        "Fixed: No orbital MR",
        "Refit: No uncondensed",
        "Refit: No QCP inelastic",
        "Refit: No Pauli (B0=28.5)",
        "Refit: No Pauli (28.5, SC)",
        "Refit: No Pauli (free B0)",
        "Refit: No vortex scattering",
        "Refit: No orbital MR",
    ]
    for lbl in order:
        r = suite_out[lbl]
        if lbl == "Refit: No uncondensed":
            print("  " + "-" * (len(hdr) - 2))
        extra = ""
        if lbl.startswith("Refit:"):
            extra = f" | eta={r['eta']:.3f} G={r['G_Kim']:.3f} B0={r['B0']:.2f}"
        print(
            f"  {lbl:28s} | {r['J_all']:5.2f}% {r['J_sc']:5.2f}% | "
            f"{r['PagSC']:5.1f} {r['PagN']:5.1f} {r['Lee']:5.1f} {r['KimH']:5.1f} {r['Kim11T']:6.1f} {r['KimA']:5.1f} | "
            f"{r['flat110']:5.1f} {r['flat100']:5.1f} {r['met8']:4.2f} {r['met11p5']:5.2f} {r['met110']:4.2f} {r['k0_k90']:4.2f}{extra}"
        )

    # Quantitative assertions for FULL and refitted ablations
    assert r_full["J_all"] < 9.0 and r_full["J_sc"] < 8.6
    assert r_full["PagSC"] < 10.5 and r_full["PagN"] < 11.0 and r_full["Lee"] < 10.0
    assert r_full["KimH"] < 6.5 and r_full["Kim11T"] < 10.2 and r_full["KimA"] < 6.0
    assert r_full["flat110"] < 6.0 and r_full["flat100"] < 10.5
    assert r_full["met8"] > 1.25 and r_full["met11p5"] > 1.15 and r_full["met110"] > 1.20 and r_full["k0_k90"] > 1.45

    # Refitted ablation assertions (4 mechanisms fail strongly on kappa/T alone; Pauli fails PagN at fixed B0)
    assert suite_out["Refit: No uncondensed"]["J_sc"] > 25.0 and suite_out["Refit: No uncondensed"]["flat110"] > 25.0
    assert suite_out["Refit: No QCP inelastic"]["J_sc"] > 200.0 and suite_out["Refit: No QCP inelastic"]["met8"] < 1.0 and suite_out["Refit: No QCP inelastic"]["met110"] < 1.0
    assert suite_out["Refit: No vortex scattering"]["J_sc"] > 16.0 and suite_out["Refit: No vortex scattering"]["flat110"] > 25.0
    assert suite_out["Refit: No orbital MR"]["J_sc"] > 16.0 and suite_out["Refit: No orbital MR"]["k0_k90"] < 1.05
    assert suite_out["Refit: No Pauli (B0=28.5)"]["PagN"] > 40.0
    assert suite_out["Refit: No Pauli (free B0)"]["J_all"] < 10.0  # Honest finding: free-B0 orbital fit mimics kappa/T RMS

    print("\n" + "=" * 94)
    print("CHECK 5: NODAL QUASIPARTICLE vs UNPAIRED ELECTRON DECOMPOSITION (STRICTLY NON-Q-PHASE)")
    print("  (Intrinsic clean-crystal scale, w0_N = 0.21 uOhm cm; H <= 9 T at 0.10 K; kappa/T in W/K^2 m)")
    print("=" * 94)
    configs = [
        ("J||[100], H||[100] (theta=0)",    0.0,            0.0),
        ("J||[100], H||[110] (theta=45)",   0.0,            math.pi / 4.0),
        ("J||[100], H||[010] (theta=90)",   0.0,            math.pi / 2.0),
        ("J||[110], H||[110] (theta=0)",    math.pi / 4.0,  0.0),
        ("J||[110], H||[100] (theta=45)",   math.pi / 4.0,  math.pi / 4.0),
        ("J||[110], H||[-110] (theta=90)",  math.pi / 4.0,  math.pi / 2.0),
    ]
    for title, Jang, thang in configs:
        print(f"\n  --- {title} ---")
        print("  T(K)   H(T)   k_tot   k_node  k_unp   f_node(%)  f_unp(%)")
        for T_K in [0.10, 0.33, 0.50]:
            H_list = [0.0, 1.0, 4.0, 6.0, 8.0, 9.0] if T_K < 0.30 else [0.0, 1.0, 4.0, 6.0, 8.0, 9.0, 11.0]
            for H_T in H_list:
                assert not (T_K < 0.30 and H_T > 9.0)
                kt, kn, ku = kappa_eval(gt_f, PARAMS_FULL, T_K, H_T, Jang, thang)
                assert abs(kt - (kn + ku)) < 1e-12 and kn >= 0.0 and ku >= 0.0
                print(f"  {T_K:4.2f}   {H_T:4.1f}   {kt:5.3f}   {kn:5.3f}   {ku:5.3f}    {100*kn/kt:5.1f}%     {100*ku/kt:5.1f}%")

    print("\n" + "=" * 94)
    print(f"ALL VERIFICATION CHECKS PASSED in {time.time() - t0:.2f} s!")
    print("=" * 94)


if __name__ == "__main__":
    main()
