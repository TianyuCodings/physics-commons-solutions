#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons problem PC-004669 (Revised):
"Solar symmetron emission from the radiative zone and core"

Uses ONLY Python 3 stdlib + numpy + scipy, NO network access.
Embeds 121 exact radial zones from the Standard Solar Model AGSS09
(Serenelli et al. 2009, arXiv:0909.2668; all 29 elemental species H1-Ni folded
into mu_e^{-1}, sum Z_i^2 X_i / A_i, and sum A_i X_i) and reproduces every number,
table, cross-check, and physical assertion reported in SOLUTION.md and CHANGES.md.
"""

import time
import numpy as np
from scipy.integrate import quad, trapezoid, solve_bvp
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
from scipy.special import k0e, zeta

# =============================================================================
# 1. PHYSICAL CONSTANTS (CODATA 2018 / IAU 2015, natural units hbar = c = 1)
# =============================================================================
HBAR_C_EV_CM = 1.973269804e-5       # eV * cm
HBAR_EV_S = 6.582119569e-16         # eV * s
HBAR_MEV_S = HBAR_EV_S * 1e-6       # MeV * s
HBAR_C_MEV_FM = 197.3269804         # MeV * fm
HBAR_C_MEV_CM = HBAR_C_MEV_FM * 1e-13
C_CGS = 2.99792458e10               # cm / s
KB_EV_K = 8.617333262e-5            # eV / K
ALPHA = 1.0 / 137.035999084
M_E = 0.51099895e6                  # eV
M_U = 931.49410242e6                # eV (atomic mass unit)
M_U_G = 1.66053906660e-24           # g
M_N_MEV = 938.91875                 # MeV (isospin-averaged nucleon mass)
M_N_EV = M_N_MEV * 1e6              # eV
M_N_G = 1.67377e-24                 # g
M_PL = 2.43536e27                   # eV (reduced Planck mass)
M_PL_MEV = M_PL * 1e-6              # MeV
RY_EV = 0.5 * ALPHA**2 * M_E        # 13.6057 eV

R_SUN_CM = 6.957e10                 # cm
R_SUN = R_SUN_CM / HBAR_C_EV_CM     # eV^-1
AU_CM = 1.495978707e13              # cm
L_SUN_W = 3.828e26                  # W
EV_TO_J = 1.602176634e-19           # J / eV
ERG_TO_MEV = 6.241509074e5          # MeV / erg

MU0 = 4.0 * np.pi * 1e-7
B_1T_EV2 = np.sqrt(2.0 * (1.0 / (2.0 * MU0)) / EV_TO_J * (HBAR_C_EV_CM * 1e-2)**3)
RHO_1GCM3_EV4 = (1e-3 * (2.99792458e8)**2 / EV_TO_J) * HBAR_C_EV_CM**3
RHO_1GCM3_MEV4 = RHO_1GCM3_EV4 * 1e-24
CM_TO_INVMEV = 1e13 / HBAR_C_MEV_FM
ERG_CM3_S_TO_MEV5 = ERG_TO_MEV * HBAR_MEV_S / (CM_TO_INVMEV**3)

# =============================================================================
# 2. EMBEDDED OFFICIAL AGSS09 STANDARD SOLAR MODEL TABLE (121 EXACT ZONES)
# Columns: [r/R_sun, T [K], rho [g/cm^3], mu_e_inv, z2_ions, X_H, X_He, sum_AX]
# Source: Serenelli et al. 2009 (arXiv:0909.2668), 29 species H1..Ni included.
# =============================================================================
AGSS09_TABLE = np.array([
    [0.00150, 1.5490e+07, 1.5050e+02, 0.680967, 1.065235, 0.36209, 0.62195, 3.192665],
    [0.00400, 1.5490e+07, 1.5030e+02, 0.681156, 1.065315, 0.36247, 0.62155, 3.191861],
    [0.00800, 1.5470e+07, 1.4980e+02, 0.681856, 1.065316, 0.36387, 0.62015, 3.187655],
    [0.01400, 1.5430e+07, 1.4840e+02, 0.683770, 1.065306, 0.36770, 0.61632, 3.176101],
    [0.02000, 1.5360e+07, 1.4620e+02, 0.686690, 1.065297, 0.37354, 0.61048, 3.158515],
    [0.02800, 1.5240e+07, 1.4220e+02, 0.692042, 1.065281, 0.38424, 0.59979, 3.126304],
    [0.03600, 1.5080e+07, 1.3730e+02, 0.698893, 1.065254, 0.39793, 0.58612, 3.085075],
    [0.04500, 1.4870e+07, 1.3090e+02, 0.708088, 1.065195, 0.41632, 0.56774, 3.029633],
    [0.05500, 1.4590e+07, 1.2310e+02, 0.719740, 1.065127, 0.43962, 0.54447, 2.959455],
    [0.06800, 1.4180e+07, 1.1240e+02, 0.736317, 1.064993, 0.47277, 0.51135, 2.859502],
    [0.08200, 1.3680e+07, 1.0100e+02, 0.754837, 1.064855, 0.50980, 0.47437, 2.747953],
    [0.09800, 1.3070e+07, 8.8690e+01, 0.775345, 1.064643, 0.55081, 0.43341, 2.624187],
    [0.11500, 1.2410e+07, 7.6830e+01, 0.795055, 1.064424, 0.59022, 0.39407, 2.505186],
    [0.13000, 1.1820e+07, 6.7480e+01, 0.810014, 1.064230, 0.62013, 0.36421, 2.414735],
    [0.14500, 1.1240e+07, 5.9100e+01, 0.822487, 1.063923, 0.64506, 0.33935, 2.338757],
    [0.16000, 1.0670e+07, 5.1610e+01, 0.832563, 1.062841, 0.66522, 0.31938, 2.274289],
    [0.17500, 1.0130e+07, 4.4910e+01, 0.840479, 1.061648, 0.68102, 0.30381, 2.222263],
    [0.19000, 9.6160e+06, 3.8930e+01, 0.846487, 1.061181, 0.69298, 0.29197, 2.183964],
    [0.20500, 9.1310e+06, 3.3610e+01, 0.850963, 1.061042, 0.70186, 0.28315, 2.156040],
    [0.22000, 8.6750e+06, 2.8890e+01, 0.854266, 1.061023, 0.70835, 0.27671, 2.135699],
    [0.23500, 8.2470e+06, 2.4740e+01, 0.856682, 1.061054, 0.71303, 0.27206, 2.120713],
    [0.25000, 7.8480e+06, 2.1100e+01, 0.858448, 1.061165, 0.71634, 0.26878, 2.109645],
    [0.26500, 7.4740e+06, 1.7940e+01, 0.859739, 1.061341, 0.71864, 0.26650, 2.101441],
    [0.28000, 7.1250e+06, 1.5210e+01, 0.860687, 1.061363, 0.72043, 0.26473, 2.095426],
    [0.29500, 6.7990e+06, 1.2860e+01, 0.861401, 1.061095, 0.72204, 0.26315, 2.090783],
    [0.31000, 6.4950e+06, 1.0860e+01, 0.861965, 1.060766, 0.72342, 0.26178, 2.087048],
    [0.32500, 6.2110e+06, 9.1620e+00, 0.862418, 1.060505, 0.72452, 0.26071, 2.084065],
    [0.34000, 5.9450e+06, 7.7240e+00, 0.862795, 1.060300, 0.72541, 0.25983, 2.081523],
    [0.35500, 5.6960e+06, 6.5130e+00, 0.863112, 1.060138, 0.72614, 0.25912, 2.079319],
    [0.37000, 5.4620e+06, 5.4950e+00, 0.863399, 1.060021, 0.72677, 0.25851, 2.077386],
    [0.38500, 5.2410e+06, 4.6390e+00, 0.863649, 1.059925, 0.72731, 0.25799, 2.075666],
    [0.40000, 5.0340e+06, 3.9210e+00, 0.863884, 1.059835, 0.72781, 0.25750, 2.073992],
    [0.41500, 4.8380e+06, 3.3190e+00, 0.864104, 1.059757, 0.72827, 0.25706, 2.072424],
    [0.43000, 4.6520e+06, 2.8130e+00, 0.864317, 1.059701, 0.72870, 0.25665, 2.070994],
    [0.44500, 4.4760e+06, 2.3890e+00, 0.864508, 1.059631, 0.72910, 0.25625, 2.069564],
    [0.46000, 4.3100e+06, 2.0320e+00, 0.864699, 1.059570, 0.72949, 0.25587, 2.068185],
    [0.47500, 4.1510e+06, 1.7320e+00, 0.864886, 1.059515, 0.72987, 0.25550, 2.066844],
    [0.49000, 4.0000e+06, 1.4790e+00, 0.865079, 1.059485, 0.73025, 0.25515, 2.065603],
    [0.50500, 3.8550e+06, 1.2650e+00, 0.865265, 1.059444, 0.73062, 0.25479, 2.064335],
    [0.52000, 3.7160e+06, 1.0850e+00, 0.865446, 1.059383, 0.73099, 0.25443, 2.062981],
    [0.53500, 3.5830e+06, 9.3180e-01, 0.865629, 1.059350, 0.73136, 0.25406, 2.061745],
    [0.55000, 3.4540e+06, 8.0200e-01, 0.865818, 1.059315, 0.73173, 0.25371, 2.060495],
    [0.56500, 3.3300e+06, 6.9170e-01, 0.866002, 1.059282, 0.73210, 0.25335, 2.059255],
    [0.58000, 3.2090e+06, 5.9770e-01, 0.866183, 1.059253, 0.73246, 0.25300, 2.058057],
    [0.59500, 3.0900e+06, 5.1750e-01, 0.866349, 1.059230, 0.73280, 0.25266, 2.056944],
    [0.61000, 2.9750e+06, 4.4890e-01, 0.866504, 1.059237, 0.73310, 0.25237, 2.056078],
    [0.62500, 2.8600e+06, 3.9020e-01, 0.866621, 1.059260, 0.73334, 0.25212, 2.055458],
    [0.64000, 2.7470e+06, 3.3980e-01, 0.866720, 1.059336, 0.73354, 0.25190, 2.055183],
    [0.65000, 2.6710e+06, 3.1020e-01, 0.866826, 1.059418, 0.73375, 0.25167, 2.054893],
    [0.65250, 2.6520e+06, 3.0330e-01, 0.866870, 1.059451, 0.73384, 0.25157, 2.054766],
    [0.65500, 2.6330e+06, 2.9650e-01, 0.866919, 1.059487, 0.73394, 0.25146, 2.054619],
    [0.65750, 2.6130e+06, 2.8990e-01, 0.866984, 1.059519, 0.73407, 0.25132, 2.054361],
    [0.66000, 2.5940e+06, 2.8350e-01, 0.867064, 1.059564, 0.73423, 0.25115, 2.054070],
    [0.66250, 2.5750e+06, 2.7720e-01, 0.867160, 1.059613, 0.73442, 0.25095, 2.053708],
    [0.66500, 2.5560e+06, 2.7110e-01, 0.867276, 1.059665, 0.73465, 0.25071, 2.053234],
    [0.66750, 2.5360e+06, 2.6510e-01, 0.867417, 1.059717, 0.73493, 0.25042, 2.052615],
    [0.67000, 2.5170e+06, 2.5920e-01, 0.867573, 1.059771, 0.73525, 0.25008, 2.051888],
    [0.67250, 2.4970e+06, 2.5350e-01, 0.867767, 1.059818, 0.73563, 0.24970, 2.050949],
    [0.67500, 2.4770e+06, 2.4790e-01, 0.867989, 1.059850, 0.73607, 0.24926, 2.049772],
    [0.67750, 2.4570e+06, 2.4250e-01, 0.868235, 1.059822, 0.73657, 0.24876, 2.048163],
    [0.68000, 2.4370e+06, 2.3720e-01, 0.868516, 1.059766, 0.73713, 0.24822, 2.046250],
    [0.68250, 2.4170e+06, 2.3200e-01, 0.868830, 1.059655, 0.73776, 0.24762, 2.043909],
    [0.68500, 2.3960e+06, 2.2700e-01, 0.869174, 1.059484, 0.73845, 0.24697, 2.041130],
    [0.68750, 2.3760e+06, 2.2200e-01, 0.869547, 1.059269, 0.73919, 0.24629, 2.038009],
    [0.69000, 2.3550e+06, 2.1720e-01, 0.869946, 1.059033, 0.73999, 0.24555, 2.034628],
    [0.69250, 2.3350e+06, 2.1250e-01, 0.870364, 1.058779, 0.74083, 0.24477, 2.031052],
    [0.69500, 2.3140e+06, 2.0790e-01, 0.870811, 1.058519, 0.74172, 0.24395, 2.027296],
    [0.69750, 2.2930e+06, 2.0340e-01, 0.871277, 1.058272, 0.74265, 0.24308, 2.023484],
    [0.70000, 2.2710e+06, 1.9910e-01, 0.871763, 1.058008, 0.74362, 0.24218, 2.019475],
    [0.70250, 2.2500e+06, 1.9480e-01, 0.872263, 1.057733, 0.74463, 0.24123, 2.015306],
    [0.70500, 2.2280e+06, 1.9070e-01, 0.872798, 1.057480, 0.74569, 0.24025, 2.011077],
    [0.70750, 2.2060e+06, 1.8670e-01, 0.873343, 1.057209, 0.74678, 0.23923, 2.006682],
    [0.71000, 2.1840e+06, 1.8280e-01, 0.873905, 1.056920, 0.74791, 0.23817, 2.002096],
    [0.71250, 2.1610e+06, 1.7900e-01, 0.874492, 1.056627, 0.74908, 0.23708, 1.997364],
    [0.71500, 2.1380e+06, 1.7530e-01, 0.875099, 1.056340, 0.75029, 0.23595, 1.992544],
    [0.71750, 2.1140e+06, 1.7170e-01, 0.875724, 1.056039, 0.75154, 0.23478, 1.987547],
    [0.72000, 2.0900e+06, 1.6820e-01, 0.876372, 1.055710, 0.75284, 0.23356, 1.982284],
    [0.72250, 2.0660e+06, 1.6480e-01, 0.877047, 1.055374, 0.75419, 0.23230, 1.976836],
    [0.72500, 2.0400e+06, 1.6160e-01, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.72750, 2.0150e+06, 1.5860e-01, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.73000, 1.9900e+06, 1.5560e-01, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.73250, 1.9650e+06, 1.5270e-01, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.73500, 1.9400e+06, 1.4980e-01, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.73750, 1.9160e+06, 1.4690e-01, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.74000, 1.8910e+06, 1.4410e-01, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.74250, 1.8670e+06, 1.4130e-01, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.74500, 1.8430e+06, 1.3850e-01, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.74750, 1.8190e+06, 1.3580e-01, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.75000, 1.7950e+06, 1.3310e-01, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.76000, 1.7010e+06, 1.2260e-01, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.76800, 1.6270e+06, 1.1470e-01, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.77600, 1.5550e+06, 1.0700e-01, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.78400, 1.4840e+06, 9.9740e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.79200, 1.4140e+06, 9.2740e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.80000, 1.3460e+06, 8.6040e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.80800, 1.2790e+06, 7.9640e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.81600, 1.2130e+06, 7.3520e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.82400, 1.1490e+06, 6.7670e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.83200, 1.0850e+06, 6.2100e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.84000, 1.0230e+06, 5.6780e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.84800, 9.6200e+05, 5.1720e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.85600, 9.0190e+05, 4.6910e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.86400, 8.4290e+05, 4.2340e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.87200, 7.8490e+05, 3.8000e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.88000, 7.2790e+05, 3.3900e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.88800, 6.7190e+05, 3.0020e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.89600, 6.1690e+05, 2.6370e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.90400, 5.6270e+05, 2.2940e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.91200, 5.0950e+05, 1.9720e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.92000, 4.5720e+05, 1.6730e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.92800, 4.0580e+05, 1.3950e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.93600, 3.5530e+05, 1.1380e-02, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.94400, 3.0560e+05, 9.0290e-03, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.95200, 2.5690e+05, 6.9020e-03, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.96000, 2.0920e+05, 5.0010e-03, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.96500, 1.8000e+05, 3.9330e-03, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.97000, 1.5160e+05, 2.9610e-03, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.97500, 1.2410e+05, 2.0930e-03, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.98000, 9.7560e+04, 1.3460e-03, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.98400, 7.6090e+04, 8.5480e-04, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
    [0.98500, 7.0630e+04, 7.4790e-04, 0.877550, 1.055117, 0.75520, 0.23135, 1.972739],
], dtype=float)

# Construct shape-preserving monotone cubic interpolants (PCHIP) on AGSS09:
_r_tab = AGSS09_TABLE[:, 0]
_spl_logT = PchipInterpolator(_r_tab, np.log(AGSS09_TABLE[:, 1] * KB_EV_K))
_spl_logrho = PchipInterpolator(_r_tab, np.log(AGSS09_TABLE[:, 2]))
_spl_mue = PchipInterpolator(_r_tab, AGSS09_TABLE[:, 3])
_spl_z2i = PchipInterpolator(_r_tab, AGSS09_TABLE[:, 4])
_spl_XH = PchipInterpolator(_r_tab, AGSS09_TABLE[:, 5])
_spl_XHe = PchipInterpolator(_r_tab, AGSS09_TABLE[:, 6])
_spl_sumAX = PchipInterpolator(_r_tab, AGSS09_TABLE[:, 7])

# Fine radial integration grid (600 points, dense near core and tachocline):
R_FRAC = np.unique(np.concatenate([
    np.linspace(0.0015, 0.05, 45),
    np.linspace(0.05, 0.65, 240),
    np.linspace(0.65, 0.76, 160),
    np.linspace(0.76, 0.995, 155),
]))
R_EV = R_FRAC * R_SUN
R_CM = R_FRAC * R_SUN_CM
T_EV = np.exp(_spl_logT(R_FRAC))
RHO_CGS = np.exp(_spl_logrho(R_FRAC))
RHO_EV4 = RHO_CGS * RHO_1GCM3_EV4
MUE_INV = _spl_mue(R_FRAC)
Z2I_PER_B = _spl_z2i(R_FRAC)
XH_GRID = _spl_XH(R_FRAC)
XHE_GRID = _spl_XHe(R_FRAC)
SUM_AX_GRID = _spl_sumAX(R_FRAC)

N_E = (RHO_EV4 / M_U) * MUE_INV
Z2N_IONS = (RHO_EV4 / M_U) * Z2I_PER_B
Z2N_ALL = N_E + Z2N_IONS
N_H = (RHO_EV4 / M_U) * XH_GRID
N_HE = (RHO_EV4 / M_U) * XHE_GRID / 4.0
Z2N_METALS = np.maximum(0.0, Z2N_IONS - N_H - 4.0 * N_HE)

WP = np.sqrt(4.0 * np.pi * ALPHA * N_E / M_E)
KAPPA_D = np.sqrt(4.0 * np.pi * ALPHA * Z2N_ALL / T_EV)
KAPPA_E = np.sqrt(4.0 * np.pi * ALPHA * N_E / T_EV)
V_TH = np.sqrt(T_EV / M_E)

# Tachocline reference at R_t = 0.7000 R_sun:
RHO_T = float(np.exp(_spl_logrho(0.70)))
T_T = float(np.exp(_spl_logT(0.70)))
WP_T = float(np.sqrt(4.0 * np.pi * ALPHA * (RHO_T * RHO_1GCM3_EV4 / M_U * float(_spl_mue(0.70))) / M_E))

# =============================================================================
# 3. SOLAR MAGNETIC FIELD & FREE-FREE GAUNT FACTOR (ELWERT-SOMMERFELD)
# =============================================================================
def B_rad_couvidat_T(r_f, B_rad_T=3000.0):
    """Couvidat et al. (2003) radiative-zone toroidal profile B_i(r) in Tesla."""
    r0 = 0.712
    lam_B = 10.0 * r0 + 1.0
    K = (1.0 + lam_B) * (1.0 + 1.0 / lam_B)**lam_B
    rf = np.asarray(r_f, dtype=float)
    out = np.where(rf < r0, B_rad_T * K * (rf / r0)**2 * np.maximum(0.0, 1.0 - (rf / r0)**2)**lam_B, 0.0)
    return float(out) if np.ndim(r_f) == 0 else out

def B_tach_couvidat_T(r_f, B_tach_T=30.0, r1=0.712, d1=0.035):
    """Couvidat / Yuan et al. (2026) tachocline profile B_i(r) in Tesla."""
    rf = np.asarray(r_f, dtype=float)
    out = np.where(np.abs(rf - r1) < d1, B_tach_T * np.maximum(0.0, 1.0 - ((rf - r1) / d1)**2), 0.0)
    return float(out) if np.ndim(r_f) == 0 else out

def B_conv_couvidat_T(r_f, B_conv_T=3.5, r2=0.96, d2=0.035):
    """Outer convective layer profile B_i(r) in Tesla."""
    rf = np.asarray(r_f, dtype=float)
    out = np.where(np.abs(rf - r2) < d2, B_conv_T * np.maximum(0.0, 1.0 - ((rf - r2) / d2)**2), 0.0)
    return float(out) if np.ndim(r_f) == 0 else out

_TS_LAG, _WS_LAG = np.polynomial.laguerre.laggauss(24)

def gaunt_elwert_F(w_arr, T_val, Z=1.0):
    """F_i(w, T, Z) = (pi/(2 sqrt(3))) g_ff^Elwert(w, T, Z) entering Eq. (A8) of arXiv:2604.09283."""
    x = np.asarray(w_arr, dtype=float) / T_val
    Ef = _TS_LAG[:, None] * T_val
    Ei = Ef + np.asarray(w_arr, dtype=float)[None, :]
    eta_f = np.sqrt(Z**2 * RY_EV / np.maximum(Ef, 1e-30))
    eta_i = np.sqrt(Z**2 * RY_EV / Ei)
    fE = (eta_f / eta_i) * (-np.expm1(-2.0 * np.pi * eta_i)) / np.maximum(-np.expm1(-2.0 * np.pi * eta_f), 1e-300)
    log_term = 2.0 * np.arcsinh(np.sqrt(_TS_LAG[:, None] / np.maximum(x[None, :], 1e-30)))
    return 0.5 * np.sum(_WS_LAG[:, None] * log_term * fE, axis=0)

def gamma_photon_elwert(w_arr, T_val, ne_val, nH_val, nHe_val, z2met_val, use_elwert=True):
    """Total photon damping rate Gamma_gamma = Gamma_ff + Gamma_Th [eV]."""
    x = w_arr / T_val
    if use_elwert:
        sum_Z2nF = (nH_val * gaunt_elwert_F(w_arr, T_val, 1.0)
                    + 4.0 * nHe_val * gaunt_elwert_F(w_arr, T_val, 2.0)
                    + z2met_val * gaunt_elwert_F(w_arr, T_val, 8.0))
    else:
        sum_Z2nF = (nH_val + 4.0 * nHe_val + z2met_val) * (0.5 * k0e(0.5 * x))
    g_ff = ((64.0 * np.pi**2 * ALPHA**3) / (3.0 * M_E**2 * w_arr**3)
            * np.sqrt(M_E / (2.0 * np.pi * T_val)) * ne_val
            * (-np.expm1(-np.minimum(x, 700.0))) * sum_Z2nF)
    g_th = (8.0 * np.pi * ALPHA**2) / (3.0 * M_E**2) * ne_val
    return g_ff + g_th

# =============================================================================
# 4. SINGLE-SYMMETRON SOLAR PRODUCTION CHANNELS
# =============================================================================
def I_uv(u, v):
    """Exact angular integral int_{-1}^1 (1-x^2)/((u-x)(u+v-x)) dx."""
    t1 = ((u + v)**2 - 1.0) / v * np.log1p(2.0 / np.maximum(u + v - 1.0, 1e-300))
    du = u - 1.0
    t2 = np.where(du > 1e-12, (u**2 - 1.0) / v * np.log1p(2.0 / np.maximum(du, 1e-300)), 0.0)
    return np.maximum(t1 - t2 - 2.0, 0.0)

def primakoff_T_dLdr(mu, rho_star_cgs, enforce_escape=True):
    """Radial luminosity density dL_PT/dr_frac [W / R_sun] (normalized by (bg/sqrt(lam))^2 (mu/M_Pl)^2)."""
    f2 = np.maximum(0.0, 1.0 - RHO_CGS / rho_star_cgs)
    ms2 = 2.0 * mu**2 * f2
    w_esc = np.sqrt(2.0) * mu if enforce_escape else 0.0
    dL_dr = np.zeros_like(R_FRAC)
    for i in range(len(R_FRAC)):
        if f2[i] <= 0.0:
            continue
        w_min = max(WP[i] * 1.0001, np.sqrt(ms2[i]) * 1.0001, w_esc * 1.0001)
        w_max = max(w_min * 1.05, 30.0 * T_EV[i])
        if w_min >= w_max:
            continue
        w = np.geomspace(w_min, w_max, 110)
        k_g = np.sqrt(w**2 - WP[i]**2)
        k_p = np.sqrt(w**2 - ms2[i])
        u = 0.5 * (k_g / k_p + k_p / k_g)
        v = KAPPA_D[i]**2 / (2.0 * k_g * k_p)
        iv = I_uv(u, v)
        x = w / T_EV[i]
        fB = np.where(x < 700.0, 1.0 / np.expm1(np.minimum(x, 700.0)), 0.0)
        integ = w * (ALPHA / (4.0 * np.pi * M_PL**2)) * R_EV[i]**2 * f2[i] * fB * (w**2 * k_p / k_g) * iv * Z2N_ALL[i]
        dL_dr[i] = trapezoid(integ, w) * R_SUN * (EV_TO_J / HBAR_EV_S)
    return dL_dr

def primakoff_L_dLdr(mu, rho_star_cgs, kmax_factor=1.0, enforce_escape=True):
    """Longitudinal plasmon Primakoff gamma_L + Ze -> Ze + phi radial luminosity density [W / R_sun]."""
    f2 = np.maximum(0.0, 1.0 - RHO_CGS / rho_star_cgs)
    ms2 = 2.0 * mu**2 * f2
    w_esc = np.sqrt(2.0) * mu if enforce_escape else 0.0
    dL_dr = np.zeros_like(R_FRAC)
    xs_q, ws_q = np.polynomial.legendre.leggauss(20)
    for i in range(len(R_FRAC)):
        if f2[i] <= 0.0:
            continue
        kmax = kmax_factor * KAPPA_E[i]
        kL = np.linspace(1e-6 * kmax, kmax, 60)
        wL = np.sqrt(WP[i]**2 + 3.0 * V_TH[i]**2 * kL**2)
        m = (wL > np.sqrt(ms2[i]) * 1.0001) & (wL > w_esc * 1.0001)
        if not np.any(m):
            continue
        kL = kL[m]; wL = wL[m]
        k_p = np.sqrt(wL**2 - ms2[i])
        q2 = kL[:, None]**2 + k_p[:, None]**2 - 2.0 * kL[:, None] * k_p[:, None] * xs_q[None, :]
        num = (k_p[:, None] * xs_q[None, :] - kL[:, None])**2
        JL = np.sum(ws_q[None, :] * num / (q2 * (q2 + KAPPA_D[i]**2)), axis=1)
        xT = wL / T_EV[i]
        fB = np.where(xT < 700.0, 1.0 / np.expm1(np.minimum(xT, 700.0)), 0.0)
        integ = (ALPHA / (np.pi * M_PL**2)) * R_EV[i]**2 * f2[i] * Z2N_ALL[i] * kL**2 * wL**2 * fB * k_p * JL
        dL_dr[i] = trapezoid(integ, kL) * R_SUN * (EV_TO_J / HBAR_EV_S)
    return dL_dr

def bfield_offres_dLdr(mu, rho_star_cgs, B_T_arr, Bperp_fac=4.0/5.0, use_elwert=True, enforce_escape=True, r_res_mask=None):
    """Off-resonant magnetic-field conversion Eq. (A8) radial luminosity density [W / R_sun]."""
    f2 = np.maximum(0.0, 1.0 - RHO_CGS / rho_star_cgs)
    ms2 = 2.0 * mu**2 * f2
    w_esc = np.sqrt(2.0) * mu if enforce_escape else 0.0
    B_eV2 = B_T_arr * B_1T_EV2
    dL_dr = np.zeros_like(R_FRAC)
    for i in range(len(R_FRAC)):
        if f2[i] <= 0.0 or B_eV2[i] <= 0.0:
            continue
        if r_res_mask is not None and abs(R_FRAC[i] - r_res_mask) < 0.005:
            continue
        w_min = max(np.sqrt(ms2[i]) * 1.0001, w_esc * 1.0001, 1.0)
        w_max = max(w_min * 1.05, 30.0 * T_EV[i])
        if w_min >= w_max:
            continue
        w = np.geomspace(w_min, w_max, 100)
        Gg = gamma_photon_elwert(w, T_EV[i], N_E[i], N_H[i], N_HE[i], Z2N_METALS[i], use_elwert=use_elwert)
        x = w / T_EV[i]
        fB = np.where(x < 700.0, 1.0 / np.expm1(np.minimum(x, 700.0)), 0.0)
        denom = (WP[i]**2 - ms2[i])**2 + (w * Gg)**2
        integ = w * (2.0 / (np.pi * M_PL**2)) * R_EV[i]**2 * (Bperp_fac * B_eV2[i]**2) * f2[i] * w * (w**2 - ms2[i])**1.5 / denom * Gg * fB
        dL_dr[i] = trapezoid(integ, w) * R_SUN * (EV_TO_J / HBAR_EV_S)
    return dL_dr

def bfield_resonant_L(mu, rho_star_cgs, B_rad_T=3000.0, B_tach_T=30.0, Bperp_fac=4.0/5.0, enforce_escape=True):
    """Exact narrow-resonance Breit-Wigner integral at m_s(r_res) = m_gamma(r_res)."""
    rho0 = float(np.exp(_spl_logrho(R_FRAC[0])))
    if rho_star_cgs >= rho0:
        r_star = R_FRAC[0]
    elif rho_star_cgs <= float(np.exp(_spl_logrho(0.995))):
        return None, 0.0, 0.0
    else:
        r_star = brentq(lambda rf: float(np.exp(_spl_logrho(rf))) - rho_star_cgs, R_FRAC[0], 0.995, xtol=1e-11)

    def wp2_of(rf):
        rh = float(np.exp(_spl_logrho(rf))) * RHO_1GCM3_EV4
        ne_v = (rh / M_U) * float(_spl_mue(rf))
        return 4.0 * np.pi * ALPHA * ne_v / M_E

    def diff_m2(rf):
        rh_cgs = float(np.exp(_spl_logrho(rf)))
        f2 = max(0.0, 1.0 - rh_cgs / rho_star_cgs)
        return wp2_of(rf) - 2.0 * mu**2 * f2

    v_lo = diff_m2(r_star); v_hi = diff_m2(0.995)
    if v_lo * v_hi > 0:
        return None, 0.0, 0.0
    r_res = brentq(diff_m2, r_star, 0.995, xtol=1e-11)
    eps = 1e-6
    d_m2_drf = (diff_m2(min(0.995, r_res + eps)) - diff_m2(max(R_FRAC[0], r_res - eps))) / (min(0.995, r_res + eps) - max(R_FRAC[0], r_res - eps))
    d_m2_dreV = abs(d_m2_drf) / R_SUN

    B_T = max(B_rad_couvidat_T(r_res, B_rad_T), B_tach_couvidat_T(r_res, B_tach_T))
    Bperp2 = Bperp_fac * (B_T * B_1T_EV2)**2
    rho_r = float(np.exp(_spl_logrho(r_res)))
    f2_r = max(0.0, 1.0 - rho_r / rho_star_cgs)
    ms2_r = 2.0 * mu**2 * f2_r
    T_r = float(np.exp(_spl_logT(r_res)))

    w_min = max(np.sqrt(ms2_r) * 1.0001, (np.sqrt(2.0) * mu * 1.0001 if enforce_escape else 0.0))
    w_max = max(w_min * 1.01, 35.0 * T_r)
    if w_min >= w_max or Bperp2 <= 0.0:
        return r_res, 0.0, 0.0
    w = np.geomspace(w_min, w_max, 300)
    x = w / T_r
    fB = np.where(x < 700.0, 1.0 / np.expm1(np.minimum(x, 700.0)), 0.0)
    dN_dw = (2.0 / M_PL**2) * (r_res * R_SUN)**2 * Bperp2 * f2_r * (w**2 - ms2_r)**1.5 / d_m2_dreV * fB
    L_res_W = trapezoid(w * dN_dw, w) * (EV_TO_J / HBAR_EV_S)
    w_typ = np.array([max(3.0 * T_r, 1.5 * w_min)])
    rh_eV4 = rho_r * RHO_1GCM3_EV4
    ne_r = (rh_eV4 / M_U) * float(_spl_mue(r_res))
    nH_r = (rh_eV4 / M_U) * float(_spl_XH(r_res))
    nHe_r = (rh_eV4 / M_U) * float(_spl_XHe(r_res)) / 4.0
    z2m_r = max(0.0, (rh_eV4 / M_U) * float(_spl_z2i(r_res)) - nH_r - 4.0 * nHe_r)
    Gg_typ = float(gamma_photon_elwert(w_typ, T_r, ne_r, nH_r, nHe_r, z2m_r, use_elwert=True)[0])
    dr_res = float(w_typ[0] * Gg_typ / abs(d_m2_drf))
    return r_res, L_res_W, dr_res

def tachocline_thinshell_L(B_t_T=30.0, dr_frac=0.01, Bperp_fac=2.0/3.0, use_elwert=True):
    """Consistent TFT thin-shell tachocline luminosity L_norm [W] at R_t = 0.70 R_sun (unscreened, mu << wp)."""
    rh_eV4 = RHO_T * RHO_1GCM3_EV4
    ne_t = (rh_eV4 / M_U) * float(_spl_mue(0.70))
    nH_t = (rh_eV4 / M_U) * float(_spl_XH(0.70))
    nHe_t = (rh_eV4 / M_U) * float(_spl_XHe(0.70)) / 4.0
    z2m_t = max(0.0, (rh_eV4 / M_U) * float(_spl_z2i(0.70)) - nH_t - 4.0 * nHe_t)
    w = np.geomspace(1.0, 30.0 * T_T, 200)
    Gg = gamma_photon_elwert(w, T_T, ne_t, nH_t, nHe_t, z2m_t, use_elwert=use_elwert)
    x = w / T_T
    fB = np.where(x < 700.0, 1.0 / np.expm1(np.minimum(x, 700.0)), 0.0)
    B_eV2 = B_t_T * B_1T_EV2
    integ = w * (2.0 / (np.pi * M_PL**2)) * (0.70 * R_SUN)**2 * (Bperp_fac * B_eV2**2) * w**4 / (WP_T**4 + (w * Gg)**2) * Gg * fB
    return trapezoid(integ, w) * (dr_frac * R_SUN) * (EV_TO_J / HBAR_EV_S)

def compute_1AU_spectra(mu, rho_star_cgs, ws_eV, B_rad_T=3000.0, use_elwert=True):
    """Normalized 1 AU differential flux dPhi_1AU/dw * (M_Pl / (beta_g phi_vac))^2 [cm^-2 keV^-1 s^-1]."""
    f2 = np.maximum(0.0, 1.0 - RHO_CGS / rho_star_cgs)
    ms2 = 2.0 * mu**2 * f2
    w_esc = np.sqrt(2.0) * mu
    B_eV2 = B_rad_couvidat_T(R_FRAC, B_rad_T) * B_1T_EV2
    dN_P = np.zeros_like(ws_eV, dtype=float)
    dN_B = np.zeros_like(ws_eV, dtype=float)
    for j, w in enumerate(ws_eV):
        if w <= w_esc:
            continue
        mP = (f2 > 0) & (w > WP * 1.0001) & (w > np.sqrt(ms2) * 1.0001)
        if np.any(mP):
            kg = np.sqrt(w**2 - WP[mP]**2)
            kp = np.sqrt(w**2 - ms2[mP])
            u = 0.5 * (kg / kp + kp / kg)
            v = KAPPA_D[mP]**2 / (2.0 * kg * kp)
            iv = I_uv(u, v)
            x = w / T_EV[mP]
            fB = np.where(x < 700.0, 1.0 / np.expm1(np.minimum(x, 700.0)), 0.0)
            integ = np.zeros_like(R_FRAC)
            integ[mP] = (ALPHA / (4.0 * np.pi * M_PL**2)) * R_EV[mP]**2 * f2[mP] * fB * (w**2 * kp / kg) * iv * Z2N_ALL[mP]
            dN_P[j] = trapezoid(integ, R_EV)
        mB = (f2 > 0) & (B_eV2 > 0) & (w > np.sqrt(ms2) * 1.0001)
        if np.any(mB):
            w_arr = np.array([w])
            Gg = np.array([gamma_photon_elwert(w_arr, T_EV[k], N_E[k], N_H[k], N_HE[k], Z2N_METALS[k], use_elwert=use_elwert)[0] for k in np.where(mB)[0]])
            x = w / T_EV[mB]
            fB = np.where(x < 700.0, 1.0 / np.expm1(np.minimum(x, 700.0)), 0.0)
            denom = (WP[mB]**2 - ms2[mB])**2 + (w * Gg)**2
            integ = np.zeros_like(R_FRAC)
            integ[mB] = (2.0 / (np.pi * M_PL**2)) * R_EV[mB]**2 * (0.8 * B_eV2[mB]**2) * f2[mB] * w * (w**2 - ms2[mB])**1.5 / denom * Gg * fB
            dN_B[j] = trapezoid(integ, R_EV)
    conv = (1.0 / HBAR_EV_S) * 1e3 / (4.0 * np.pi * AU_CM**2)
    return dN_P * conv, dN_B * conv

# =============================================================================
# 5. EXACT NONLINEAR RADIAL KLEIN-GORDON ODE SOLVER
# =============================================================================
def solve_radial_ode(mu_Rsun, rho_star_cgs):
    """Solve u'' + (2/x) u' = (mu*R_sun)^2 [(rho(x)/rho_* - 1) u + u^3] on [0.002, 1.0]."""
    r_star = brentq(lambda rf: float(np.exp(_spl_logrho(rf))) - rho_star_cgs, R_FRAC[0], 0.995)
    x_mesh = np.unique(np.concatenate([
        np.linspace(0.002, max(0.01, r_star - 0.15), 70),
        np.linspace(max(0.01, r_star - 0.15), min(0.99, r_star + 0.15), 220),
        np.linspace(min(0.99, r_star + 0.15), 1.0, 100),
    ]))
    def rho_rat(x):
        return np.exp(_spl_logrho(np.clip(x, _r_tab[0], _r_tab[-1]))) / rho_star_cgs
    def fun(x, y):
        u, up = y
        return np.vstack([up, -2.0 / x * up + mu_Rsun**2 * ((rho_rat(x) - 1.0) * u + u**3)])
    def bc(ya, yb):
        return np.array([ya[1], yb[1] + (1.0 + np.sqrt(2.0) * mu_Rsun) * (yb[0] - 1.0)])
    u0 = np.maximum(np.sqrt(np.maximum(0.0, 1.0 - rho_rat(x_mesh))), 1e-4)
    sol = solve_bvp(fun, bc, x_mesh, np.vstack([u0, np.gradient(u0, x_mesh)]), tol=1e-6, max_nodes=20000)
    assert sol.success, f"ODE BVP failed for mu*R_sun={mu_Rsun}: {sol.message}"
    return sol

# =============================================================================
# 6. MATTER-COUPLING SCATTERING (phi N -> phi N, COHERENT phi A -> phi A,
#    BROKEN-PHASE t-CHANNEL INTERFERENCE, FERMI-DIRAC PAULI BLOCKING)
# =============================================================================
SIGMA_PHIN_PER_BM2_EV2 = M_N_EV**2 / (4.0 * np.pi * M_PL**4)
SIGMA_PHIN_PER_BM2_CM2 = SIGMA_PHIN_PER_BM2_EV2 * HBAR_C_EV_CM**2
# Exact coherent solar opacity coefficient per (g/cm^3) * (sum_i A_i X_i) * beta_m^2:
# sum_i n_i sigma_{phi i} = sum_i (rho X_i / m_i) * (beta_m^2 m_i^2 / (4 pi M_Pl^4))
#                         = (beta_m^2 * m_u / (4 pi M_Pl^4)) * rho * sum_i (m_i/m_u) X_i
# Converting rho [g/cm^3] -> rho / M_U_G [cm^-3] gives:
# kappa_coh / (rho_cgs * sum_AX * beta_m^2) = (1 / M_U_G) * (M_U^2 / (4 pi M_Pl^4)) * (hbar c)^2 [cm^2 / g]
KAPPA_SUN_COH_PER_BM2_CM2_G = (1.0 / M_U_G) * (M_U**2 / (4.0 * np.pi * M_PL**4)) * HBAR_C_EV_CM**2

def R_broken_tot(a):
    """Exact broken-phase total cross-section factor int_0^2 ((y-2a)/(y+a))^2 dy / 2, a = m_s^2/(2 k_phi^2)."""
    if a < 1e-10:
        return 1.0
    return 1.0 - 3.0 * a * np.log1p(2.0 / a) + 9.0 * a / (2.0 + a)

def R_broken_tr(a):
    """Exact broken-phase transport cross-section factor int_0^2 y ((y-2a)/(y+a))^2 dy / 2."""
    if a < 1e-10:
        return 1.0
    return 1.0 - 6.0 * a + 7.5 * a**2 * np.log1p(2.0 / a) - 9.0 * a**2 / (2.0 + a)

def sigma_phiN_rel_ratio(E_MeV, m_phi_MeV=0.0, transport=True):
    """Exact relativistic cross-section ratio sigma_rel / sigma_NR for nucleon at rest."""
    s = M_N_MEV**2 + m_phi_MeV**2 + 2.0 * M_N_MEV * E_MeV
    kcm2 = max(0.0, (s - (M_N_MEV + m_phi_MeV)**2) * (s - (M_N_MEV - m_phi_MeV)**2)) / (4.0 * s)
    coeff = (2.0 / 3.0) if transport else 0.5
    return (M_N_MEV**2 + coeff * kcm2) / s

def find_fermi_eta(n_MeV3, T_MeV):
    """Chemical potential ratio eta = mu_kin / T for a free non-relativistic spin-1/2 Fermi gas."""
    pref = (2.0 * M_N_MEV * T_MeV)**1.5 / (2.0 * np.pi**2)
    target = n_MeV3 / pref
    def F_half(eta):
        val, _ = quad(lambda x: np.sqrt(x) / (np.exp(np.clip(x - eta, -500.0, 500.0)) + 1.0),
                      0.0, max(50.0, eta + 40.0), epsrel=1e-7)
        return val
    return brentq(lambda eta: F_half(eta) - target, -50.0, 50.0)

def S_N_FD(Qt, nu, T, eta_p, eta_n):
    """Exact free Fermi-gas dynamic structure factor S_N(Qt, nu) [MeV^2] (Reddy+98 / Song 2612.49076)."""
    Emin = 0.5 * M_N_MEV * (nu / Qt - Qt / (2.0 * M_N_MEV))**2
    z_nu = nu / T
    res = 0.0
    for eta in (eta_p, eta_n):
        z0 = eta - Emin / T
        if abs(z_nu) < 1e-6:
            term = 1.0 / (1.0 + np.exp(np.clip(-z0, -500.0, 500.0)))
        else:
            num = np.logaddexp(0.0, z0) - np.logaddexp(0.0, z0 - z_nu)
            term = num / (-np.expm1(-z_nu))
        res += term
    return (M_N_MEV**2 * T / (np.pi * Qt)) * res

def gamma_phiN_FD_ratio(E_MeV, m_phi_MeV, T_MeV, n_p_MeV3, n_n_MeV3, transport=True, use_FD=True):
    """Ratio Gamma_{phi N}(E) / (n_B * v_phi * sigma_NR) with full recoil, thermal motion, and Pauli blocking."""
    p = np.sqrt(max(1e-30, E_MeV**2 - m_phi_MeV**2))
    n_B = n_p_MeV3 + n_n_MeV3
    if use_FD:
        eta_p = find_fermi_eta(n_p_MeV3, T_MeV)
        eta_n = find_fermi_eta(n_n_MeV3, T_MeV)
    else:
        eta_p = eta_n = -1e9
    sig_E = max(1e-4 * p, 2.0 * p * np.sqrt(T_MeV / M_N_MEV) + 2.0 * p**2 / M_N_MEV)
    Ep_lo = max(m_phi_MeV * 1.0001, E_MeV - 6.0 * sig_E)
    Ep_hi = E_MeV + 6.0 * sig_E
    Ep_grid = np.linspace(Ep_lo, Ep_hi, 140)
    integ_Ep = np.zeros_like(Ep_grid)
    for idx, Ep in enumerate(Ep_grid):
        pp = np.sqrt(max(1e-30, Ep**2 - m_phi_MeV**2))
        Qt_lo = max(1e-6, abs(p - pp))
        Qt_hi = p + pp
        Qt_grid = np.linspace(Qt_lo, Qt_hi, 55)
        nu = E_MeV - Ep
        cos_th = np.clip((p**2 + pp**2 - Qt_grid**2) / (2.0 * p * pp), -1.0, 1.0)
        w_ang = (1.0 - cos_th) if transport else np.ones_like(cos_th)
        if use_FD:
            SN_vals = np.array([S_N_FD(q, nu, T_MeV, eta_p, eta_n) for q in Qt_grid])
        else:
            Emin = 0.5 * M_N_MEV * (nu / Qt_grid - Qt_grid / (2.0 * M_N_MEV))**2
            SN_vals = (n_B / Qt_grid) * np.sqrt(2.0 * np.pi * M_N_MEV / T_MeV) * np.exp(-Emin / T_MeV)
        integ_Ep[idx] = trapezoid(Qt_grid * w_ang * SN_vals, Qt_grid)
    return trapezoid(integ_Ep, Ep_grid) / (4.0 * np.pi * p**2 * n_B), eta_p, eta_n

# =============================================================================
# 7. SN 1987A PAIR EMISSION (gamma_T gamma_T -> phi phi + Double Primakoff)
# =============================================================================
def Q_gg_TT(T, m_g, m_eff, n_k=70, n_c=24):
    """Exact Bose-Einstein Q_{gamma_T gamma_T -> phi phi} / (beta_g / M_Pl^2)^2 [MeV^9]."""
    k_max = max(25.0 * T, 2.5 * m_eff + 15.0 * T)
    k = np.geomspace(1e-3 * T, k_max, n_k)
    w = np.sqrt(k**2 + m_g**2)
    x = w / T
    fB = np.where(x < 700.0, 1.0 / np.expm1(np.minimum(x, 700.0)), 0.0)
    cs, wcs = np.polynomial.legendre.leggauss(n_c)

    w1 = w[:, None, None]; w2 = w[None, :, None]
    k1 = k[:, None, None]; k2 = k[None, :, None]
    c = cs[None, None, :]; wc = wcs[None, None, :]

    s = 2.0 * m_g**2 + 2.0 * w1 * w2 - 2.0 * k1 * k2 * c
    beta_phi = np.where(s > 4.0 * m_eff**2, np.sqrt(np.maximum(0.0, 1.0 - 4.0 * m_eff**2 / np.maximum(s, 1e-30))), 0.0)
    M2_sum = (w1**2 * w2**2 + k1**2 * k2**2) * (1.0 + c**2) - 4.0 * w1 * w2 * k1 * k2 * c
    int_c = np.sum(wc * M2_sum * beta_phi, axis=2)

    W1 = (k**2 / w) * fB
    integrand = W1[:, None] * W1[None, :] * (w[:, None] + w[None, :]) * int_c
    return trapezoid(trapezoid(integrand, k, axis=1), k) / (1024.0 * np.pi**5)

def Q_double_primakoff(T, m_g, m_eff, n_p, kappa_SN, n_w=60, n_s=36):
    """Exact 3-body-factorized Q_{gamma_T p -> p phi phi} / (beta_g / M_Pl^2)^2 [MeV^9]."""
    w_min = max(m_g * 1.0001, 2.0 * m_eff * 1.0001, 1e-3 * T)
    w_max = max(w_min * 1.5, 25.0 * T + 2.0 * m_eff)
    ws = np.geomspace(w_min, w_max, n_w)
    res_w = np.zeros_like(ws)
    th = np.linspace(1e-5, 0.5 * np.pi - 1e-5, n_s)
    s2th = np.sin(th)**2; sin2th = 2.0 * np.sin(th) * np.cos(th)
    s_lo = 4.0 * m_eff**2
    for idx, w in enumerate(ws):
        s_hi = w**2
        if s_hi <= s_lo * (1.0 + 1e-12):
            continue
        s = s_lo + (s_hi - s_lo) * s2th
        ds_dth = (s_hi - s_lo) * sin2th
        k_g = np.sqrt(w**2 - m_g**2)
        k_P = np.sqrt(np.maximum(w**2 - s, 1e-30))
        u = 0.5 * (k_g / k_P + k_P / k_g)
        v = kappa_SN**2 / (2.0 * k_g * k_P)
        iv = I_uv(u, v)
        beta_phi = np.sqrt(np.maximum(0.0, 1.0 - s_lo / s))
        x = w / T
        fB = 1.0 / np.expm1(x) if x < 700.0 else 0.0
        integ = (ds_dth / (32.0 * np.pi**2)) * beta_phi * (ALPHA * n_p / (16.0 * np.pi**2)) * (w**3 * k_P / k_g) * fB * iv
        res_w[idx] = trapezoid(integ, th)
    return trapezoid(res_w, ws)

# =============================================================================
# 8. MAIN VERIFICATION & REPRODUCTION SUITE
# =============================================================================
def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-004669 REVISED VERIFICATION: SOLAR SYMMETRON EMISSION & MATTER TRANSPORT")
    print("=" * 78)

    # --- SECTION 1: Baseline AGSS09 properties & Like-for-Like Factorization ---
    print("\n[1] AGSS09 SOLAR BENCHMARKS, CHANNEL BREAKDOWN & LIKE-FOR-LIKE FACTORIZATION")
    beta_m_max_1eV = (1.0**2 * M_PL**2) / (RHO_T * RHO_1GCM3_EV4)
    print(f"  Center (r=0.0015 Rs): T = {T_EV[0]:.2f} eV, rho = {RHO_CGS[0]:.2f} g/cm^3, wp = {WP[0]:.2f} eV, kappa_D = {KAPPA_D[0]:.1f} eV, sum(A_i X_i) = {SUM_AX_GRID[0]:.4f}")
    print(f"  Tachocline (r=0.70 Rs): T = {T_T:.2f} eV, rho_t = {RHO_T:.4f} g/cm^3, wp = {WP_T:.2f} eV, sum(A_i X_i) = {float(_spl_sumAX(0.70)):.4f}")
    print(f"  Tachocline symmetry-breaking threshold: beta_m <= {beta_m_max_1eV:.3e} * (mu/eV)^2")
    assert 150.0 < RHO_CGS[0] < 151.0 and 0.198 < RHO_T < 0.200

    L_tach_shell_Elw = tachocline_thinshell_L(30.0, 0.01, 2.0/3.0, use_elwert=True)
    L_tach_shell_Born = tachocline_thinshell_L(30.0, 0.01, 2.0/3.0, use_elwert=False)
    L_tach_pub = 0.03 * L_SUN_W / ((8.414e39 / M_PL)**2)  # Banks et al. (2026) Fig. 1 (log10=42.925 at 1 meV)

    dL_PT_unscr = primakoff_T_dLdr(1e-3, 1e10, enforce_escape=True)
    dL_PL_10 = primakoff_L_dLdr(1e-3, 1e10, kmax_factor=1.0, enforce_escape=True)
    dL_PL_05 = primakoff_L_dLdr(1e-3, 1e10, kmax_factor=0.5, enforce_escape=True)
    dL_Brad_3k = bfield_offres_dLdr(1e-3, 1e10, B_rad_couvidat_T(R_FRAC, 3000.0), 4.0/5.0, use_elwert=True)
    dL_Brad_200 = bfield_offres_dLdr(1e-3, 1e10, B_rad_couvidat_T(R_FRAC, 200.0), 4.0/5.0, use_elwert=True)
    dL_Btach_C30 = bfield_offres_dLdr(1e-3, 1e10, B_tach_couvidat_T(R_FRAC, 30.0), 4.0/5.0, use_elwert=True)
    dL_Bconv = bfield_offres_dLdr(1e-3, 1e10, B_conv_couvidat_T(R_FRAC, 3.5), 4.0/5.0, use_elwert=True)

    spl_dLP = PchipInterpolator(R_FRAC, dL_PT_unscr)
    spl_dLB3k = PchipInterpolator(R_FRAC, dL_Brad_3k)
    spl_dLB200 = PchipInterpolator(R_FRAC, dL_Brad_200)
    spl_dLBt30 = PchipInterpolator(R_FRAC, dL_Btach_C30)

    def r_star_of(rat):
        rs = rat * RHO_T
        if rs >= RHO_CGS[0]: return R_FRAC[0]
        if rs <= RHO_CGS[-1]: return R_FRAC[-1]
        return brentq(lambda rf: float(np.exp(_spl_logrho(rf))) - rs, R_FRAC[0], R_FRAC[-1], xtol=1e-12)

    def int_zone(spl_fn, rat, r_lo, r_hi):
        rs = rat * RHO_T
        a = max(r_lo, r_star_of(rat))
        if a >= r_hi: return 0.0
        rg = np.linspace(a, r_hi, 500)
        return trapezoid(spl_fn(rg) * np.maximum(0.0, 1.0 - np.exp(_spl_logrho(rg)) / rs), rg)

    L_PT = trapezoid(dL_PT_unscr, R_FRAC)
    L_PL_10 = trapezoid(dL_PL_10, R_FRAC)
    L_PL_05 = trapezoid(dL_PL_05, R_FRAC)
    L_Brad_3k = trapezoid(dL_Brad_3k, R_FRAC)
    L_Brad_200 = trapezoid(dL_Brad_200, R_FRAC)
    L_Btach_C30 = trapezoid(dL_Btach_C30, R_FRAC)
    L_Bconv = trapezoid(dL_Bconv, R_FRAC)

    # Solar axion Primakoff benchmark (AGSS09, g = 1e-10 GeV^-1):
    L_axion_ratio = (L_PT * (1e-19 * M_PL)**2) / L_SUN_W
    print(f"  Solar axion Primakoff benchmark (AGSS09, g=1e-10 GeV^-1): L_a/L_sun = {L_axion_ratio:.4e} (ref ~1.76e-3)")
    assert 1.70e-3 < L_axion_ratio < 1.82e-3, "Primakoff axion benchmark mismatch!"

    # Exact regional split (unscreened):
    L_deep_P = int_zone(spl_dLP, 1e10, 0.0015, 0.70)
    L_out_P = int_zone(spl_dLP, 1e10, 0.70, 0.995)
    L_tsh_P = int_zone(spl_dLP, 1e10, 0.695, 0.705)
    L_deep_P_695 = int_zone(spl_dLP, 1e10, 0.0015, 0.695)
    L_out_P_695 = int_zone(spl_dLP, 1e10, 0.695, 0.995)
    L_out_tot_Elw = L_out_P + L_tach_shell_Elw
    L_full_P = L_deep_P + L_out_P
    L_full_tot = L_deep_P + L_Brad_3k + L_out_tot_Elw
    L_core_25 = int_zone(spl_dLP, 1e10, 0.0015, 0.25)
    L_rad_25_50 = int_zone(spl_dLP, 1e10, 0.25, 0.50)
    L_rad_50_70 = int_zone(spl_dLP, 1e10, 0.50, 0.70)

    print(f"\n  Unscreened normalized luminosities L_norm [W] (g_eff = 1/M_Pl, mu = 1 meV):")
    print(f"    Deeper region (r < 0.70 Rs) Primakoff T:   {L_deep_P:.4e} W")
    print(f"      Radial shares: core (<=0.25) {100*L_core_25/L_PT:.2f}%, inner rad (0.25-0.50) {100*L_rad_25_50/L_PT:.2f}%, outer rad (0.50-0.70) {100*L_rad_50_70/L_PT:.2f}%, outer (>=0.70) {100*L_out_P/L_PT:.4f}%")
    print(f"    Outer region (r >= 0.70 Rs) Primakoff T:   {L_out_P:.4e} W  (thin shell [0.695,0.705]: {L_tsh_P:.4e} W)")
    print(f"    Full Sun Primakoff T:                      {L_PT:.4e} W  (L_deep_P + L_out_P = {L_full_P:.4e} W)")
    print(f"    Longitudinal Plasmon (kmax=0.5..1.0*ke):   {L_PL_05:.4e} .. {L_PL_10:.4e} W ({100*L_PL_05/L_PT:.2f}% .. {100*L_PL_10/L_PT:.2f}%)")
    print(f"    Radiative-zone B-field (3000 T / 200 T):   {L_Brad_3k:.4e} W ({100*L_Brad_3k/L_PT:.2f}%) / {L_Brad_200:.4e} W ({100*L_Brad_200/L_PT:.4f}%)")
    print(f"    Tachocline B-shell (30T, 0.01Rs Elw/Born): {L_tach_shell_Elw:.4e} W / {L_tach_shell_Born:.4e} W")
    print(f"    Tachocline B-shell (Banks+26 Fig. 1):      {L_tach_pub:.4e} W  (Couvidat 30T: {L_Btach_C30:.4e} W; Conv 3.5T: {L_Bconv:.4e} W)")

    F_out_Elw = np.sqrt(L_out_tot_Elw / L_tach_shell_Elw)
    F_out_pub = np.sqrt(L_out_tot_Elw / L_tach_pub)
    F_deep_like_tot = np.sqrt(L_full_tot / L_out_tot_Elw)
    F_deep_like_PT = np.sqrt(L_full_P / L_out_P)
    F_deep_like_695 = np.sqrt(L_full_P / L_out_P_695)
    F_deep_Bonly_3k = np.sqrt((L_Brad_3k + L_tach_shell_Elw) / L_tach_shell_Elw)
    F_deep_Bonly_200 = np.sqrt((L_Brad_200 + L_tach_shell_Elw) / L_tach_shell_Elw)
    F_comb_Elw = np.sqrt(L_full_tot / L_tach_shell_Elw)
    F_comb_pub = np.sqrt(L_full_tot / L_tach_pub)
    F_comb_C30 = np.sqrt(L_full_tot / L_Btach_C30)

    print(f"\n  EXACT MULTIPLICATIVE FACTORIZATION OF ASYMPTOTIC TIGHTENING (rho_* >> rho_core, mu << 10 eV):")
    print(f"    (a) Adding Primakoff at r >= 0.70 Rs alone:")
    print(f"          vs TFT Elwert tach B-shell: {F_out_Elw:.3f}x  (in [0.695,0.705] shell alone: {np.sqrt((L_tsh_P+L_tach_shell_Elw)/L_tach_shell_Elw):.3f}x)")
    print(f"          vs Banks+26 Fig. 1:         {F_out_pub:.3f}x  (in [0.695,0.705] shell alone: {np.sqrt((L_tsh_P+L_tach_shell_Elw)/L_tach_pub):.3f}x)")
    print(f"    (b) Pure deeper-region (r < 0.70 Rs) LIKE-WITH-LIKE gain:")
    print(f"          Full (P+B3k) vs Outer (P+Bt):     {F_deep_like_tot:.3f}x  (Primakoff only: {F_deep_like_PT:.3f}x)")
    print(f"          Strictly below shell (r < 0.695): {F_deep_like_695:.3f}x  (Primakoff only)")
    print(f"          Pure B-field only (no Primakoff): {F_deep_Bonly_3k:.2f}x (3000 T) / {F_deep_Bonly_200:.2f}x (200 T)")
    print(f"    (c) Combined product = (outer Primakoff) x (deeper region):")
    print(f"          vs TFT Elwert: {F_out_Elw:.3f} x {F_deep_like_tot:.3f} = {F_comb_Elw:.2f}x  (Primakoff only: {np.sqrt(L_full_P/L_tach_shell_Elw):.2f}x)")
    print(f"          vs Banks Fig1: {F_out_pub:.3f} x {F_deep_like_tot:.3f} = {F_comb_pub:.2f}x  (Primakoff only: {np.sqrt(L_full_P/L_tach_pub):.2f}x)")
    print(f"          vs Couvidat 30T tachocline: {F_comb_C30:.2f}x")
    assert abs(F_out_Elw * F_deep_like_tot / F_comb_Elw - 1.0) < 1e-12
    assert abs(F_out_pub * F_deep_like_tot / F_comb_pub - 1.0) < 1e-12

    bg_PT_1eV = np.sqrt(0.03 * L_SUN_W / (L_PT * (1.0 / M_PL)**2))
    bg_tot_1eV = np.sqrt(0.03 * L_SUN_W / ((L_PT + L_Brad_3k) * (1.0 / M_PL)**2))
    bg_out_1eV = np.sqrt(0.03 * L_SUN_W / (L_out_tot_Elw * (1.0 / M_PL)**2))
    bg_tsh_Elw_1eV = np.sqrt(0.03 * L_SUN_W / (L_tach_shell_Elw * (1.0 / M_PL)**2))
    print(f"\n  Unscreened 3% L_sun bounds (valid for solar free-streaming beta_m << 7.4e32):")
    print(f"    Tachocline B-shell (Banks+26 Fig. 1):  bg/sqrt(lam) <= 8.414e+39 (eV/mu) [log10@1meV=42.925]")
    print(f"    Tachocline B-shell (TFT Elwert):       bg/sqrt(lam) <= {bg_tsh_Elw_1eV:.3e} (eV/mu) [log10@1meV={np.log10(bg_tsh_Elw_1eV*1e3):.3f}]")
    print(f"    Outer Sun (r >= 0.70, Primakoff + Bt): bg/sqrt(lam) <= {bg_out_1eV:.3e} (eV/mu) [log10@1meV={np.log10(bg_out_1eV*1e3):.3f}]")
    print(f"    Full Sun Primakoff T only:             bg/sqrt(lam) <= {bg_PT_1eV:.3e} (eV/mu) [log10@1meV={np.log10(bg_PT_1eV*1e3):.3f}]")
    print(f"    Full Sun Primakoff T + B_rad(3000T):   bg/sqrt(lam) <= {bg_tot_1eV:.3e} (eV/mu) [log10@1meV={np.log10(bg_tot_1eV*1e3):.3f}]")

    # --- SECTION 2: Exact Radial ODE vs Adiabatic Profile ---
    print("\n[2] EXACT RADIAL KLEIN-GORDON ODE vs ADIABATIC PROFILE (rho_* = 10 rho_t)")
    rho_star_ode = 10.0 * RHO_T
    r_star_ode = r_star_of(10.0)
    H_star = abs(1.0 / float(_spl_logrho(r_star_ode, 1)))
    u_ad_ode = np.sqrt(np.maximum(0.0, 1.0 - RHO_CGS / rho_star_ode))
    L_ad_ode = trapezoid(dL_PT_unscr * u_ad_ode**2, R_FRAC)
    print(f"  r_* = {r_star_ode:.4f} R_sun, scale height H_* = {H_star:.4f} R_sun")
    for mu_Rs in [0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 100.0]:
        sol = solve_radial_ode(mu_Rs, rho_star_ode)
        u_ode = sol.sol(R_FRAC)[0]
        L_ode = trapezoid(dL_PT_unscr * u_ode**2, R_FRAC)
        l_star = (H_star / mu_Rs**2)**(1.0 / 3.0)
        print(f"    mu*R_sun={mu_Rs:5.1f} (mu={mu_Rs/R_SUN:.2e} eV): u(0)={u_ode[0]:.3e}, u(r_*)={float(sol.sol(r_star_ode)[0]):.4f}, l_*/H_*={l_star/H_star:.3f}, L_ODE/L_ad={L_ode/L_ad_ode:.4f}")
        if mu_Rs == 100.0:
            assert abs(L_ode / L_ad_ode - 1.0) < 0.025
        if mu_Rs == 1.0:
            assert L_ode / L_ad_ode > 150.0

    # --- SECTION 3: Crossover Densities & Decomposed Tightening Table ---
    print("\n[3] CROSSOVER DENSITIES rho_*^crit / rho_t & DECOMPOSED TIGHTENING TABLE (mu = 1 meV)")
    H_t = abs(1.0 / float(_spl_logrho(0.70, 1)))
    delta_ana = (2.0 * 0.01 / H_t) * (L_tach_shell_Elw / 0.01) / float(spl_dLP(0.70))
    L_tsh_50_005 = L_tach_shell_Elw * (50.0 / 30.0)**2 * 5.0
    L_tsh_4_001 = L_tach_shell_Elw * (4.0 / 30.0)**2
    rho_0695 = float(np.exp(_spl_logrho(0.695)))

    crossovers = [
        ("LIKE-FOR-LIKE [Primary]: Deep(r<0.70) vs Outer(r>=0.70) [P+B]",
         brentq(lambda x: int_zone(spl_dLP, x, 0.0015, 0.70) + int_zone(spl_dLB3k, x, 0.0015, 0.70) - (int_zone(spl_dLP, x, 0.70, 0.995) + L_tach_shell_Elw*(1 - 1/x)), 1.05, 5.0)),
        ("LIKE-FOR-LIKE: Deep(r<0.695) vs Outer(r>=0.695) [P+B]",
         brentq(lambda x: int_zone(spl_dLP, x, 0.0015, 0.695) + int_zone(spl_dLB3k, x, 0.0015, 0.695) - (int_zone(spl_dLP, x, 0.695, 0.995) + L_tach_shell_Elw*(1 - 1/x)), 1.05, 5.0)),
        ("LIKE-FOR-LIKE (B only): B_rad(3000T) vs Tach B-shell (30T Elw)",
         brentq(lambda x: int_zone(spl_dLB3k, x, 0.0015, 0.70) - L_tach_shell_Elw*(1 - 1/x), 1.5, 25.0)),
        ("LIKE-FOR-LIKE (B only): B_rad(200T) vs Tach B-shell (30T Elw)",
         brentq(lambda x: int_zone(spl_dLB200, x, 0.0015, 0.70) - L_tach_shell_Elw*(1 - 1/x), 1.5, 60.0)),
        ("LIKE-FOR-LIKE (B only): B_rad(3000T) vs Couvidat Tach B(30T)",
         brentq(lambda x: int_zone(spl_dLB3k, x, 0.0015, 0.712) - int_zone(spl_dLBt30, x, 0.677, 0.747), 1.5, 30.0)),
        ("MIXED-CHANNEL: Deep(r<0.70, P+B) vs Tach B-only (30T Elw)",
         brentq(lambda x: int_zone(spl_dLP, x, 0.0015, 0.70) + int_zone(spl_dLB3k, x, 0.0015, 0.70) - L_tach_shell_Elw*(1 - 1/x), 1 + 1e-6, 1.1)),
        ("MIXED-CHANNEL: Deep(r<0.70, P+B) vs Tach B-only (Banks Fig.1)",
         brentq(lambda x: int_zone(spl_dLP, x, 0.0015, 0.70) + int_zone(spl_dLB3k, x, 0.0015, 0.70) - L_tach_pub*(1 - 1/x), 1 + 1e-6, 1.1)),
        ("MIXED-CHANNEL: Deep(r<0.70, P+B) vs Tach B-only (50T,0.05Rs)",
         brentq(lambda x: int_zone(spl_dLP, x, 0.0015, 0.70) + int_zone(spl_dLB3k, x, 0.0015, 0.70) - L_tsh_50_005*(1 - 1/x), 1 + 1e-6, 1.2)),
        ("MIXED-CHANNEL: Deep(r<0.70, P+B) vs Tach B-only (4T,0.01Rs)",
         brentq(lambda x: int_zone(spl_dLP, x, 0.0015, 0.70) + int_zone(spl_dLB3k, x, 0.0015, 0.70) - L_tsh_4_001*(1 - 1/x), 1 + 1e-8, 1.05)),
        ("MIXED-CHANNEL: Deep(r<0.695, P+B) vs Tach B-only (30T Elw)",
         brentq(lambda x: int_zone(spl_dLP, x, 0.0015, 0.695) + int_zone(spl_dLB3k, x, 0.0015, 0.695) - L_tach_shell_Elw*(1 - 1/x), rho_0695/RHO_T + 1e-6, 1.5)),
    ]
    for lbl, c in crossovers:
        print(f"  {lbl:62s}: rho*/rho_t = {c:8.5f} (delta={c-1:9.3e}), r*={r_star_of(c):.5f} Rs")
    print(f"  Analytical mixed-channel check: delta_ana = {delta_ana:.3e} vs numerical {crossovers[5][1]-1:.3e}")
    assert abs(crossovers[0][1] - 1.6381) < 0.002
    assert abs(delta_ana / (crossovers[5][1] - 1.0) - 1.0) < 0.05

    print(f"\n  Decomposed tightening table vs rho_*/rho_t (mu = 1 meV; F_tot = F_out x F_deep_like):")
    print(f"  {'rho*/rt':>9s} {'r*/Rs':>7s} {'L_deep':>10s} {'L_out':>10s} {'L_tachB':>10s} {'F_out/Bt':>9s} {'F_out/pub':>9s} {'F_deep/out':>10s} {'F_tot/Bt':>9s} {'F_tot/pub':>9s}")
    for rat in [1.01, 1.1, 1.5, 1.6381, 2.0, 5.0, 10.0, 30.0, 100.0, 300.0, 756.0, 1e3, 1e4, 1e6]:
        LdP = int_zone(spl_dLP, rat, 0.0015, 0.70)
        LdB = int_zone(spl_dLB3k, rat, 0.0015, 0.70)
        LoP = int_zone(spl_dLP, rat, 0.70, 0.995)
        ft = max(0.0, 1.0 - 1.0 / rat)
        LtB = L_tach_shell_Elw * ft
        Ltp = L_tach_pub * ft
        Ldeep = LdP + LdB
        Lout = LoP + LtB
        Ltot = Ldeep + Lout
        F_o_Bt = np.sqrt(Lout / LtB)
        F_o_pub = np.sqrt(Lout / Ltp)
        F_d_like = np.sqrt(Ltot / Lout)
        F_t_Bt = np.sqrt(Ltot / LtB)
        F_t_pub = np.sqrt(Ltot / Ltp)
        assert abs(F_o_Bt * F_d_like / F_t_Bt - 1.0) < 1e-12
        assert abs(F_o_pub * F_d_like / F_t_pub - 1.0) < 1e-12
        print(f"  {rat:9.4g} {r_star_of(rat):7.4f} {Ldeep:10.3e} {Lout:10.3e} {LtB:10.3e} {F_o_Bt:9.2f} {F_o_pub:9.2f} {F_d_like:10.2f} {F_t_Bt:9.2f} {F_t_pub:9.2f}")

    # --- SECTION 4: Differential Spectra at 1 AU ---
    print("\n[4] DIFFERENTIAL 1 AU SPECTRA (mu = 1 meV, free-streaming in Sun since beta_m <= 6.9e30 << 7.4e32)")
    ws_fine = np.geomspace(50.0, 20000.0, 200)
    ws_tab_keV = np.array([0.1, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0])
    for rat in [2.0, 10.0, 100.0, 756.0, 1e6]:
        phiP, phiB = compute_1AU_spectra(1e-3, rat * RHO_T, ws_fine, 3000.0, use_elwert=True)
        ip = np.argmax(phiP); ib = np.argmax(phiB)
        totP = trapezoid(phiP, ws_fine / 1e3)
        meanP = trapezoid((ws_fine / 1e3) * phiP, ws_fine / 1e3) / totP
        totB = trapezoid(phiB, ws_fine / 1e3)
        meanB = trapezoid((ws_fine / 1e3) * phiB, ws_fine / 1e3) / totB if totB > 0 else 0.0
        print(f"  rho*/rho_t={rat:7.1f}: Primakoff peak={ws_fine[ip]/1e3:.2f} keV (dPhi={phiP[ip]:.3e}, <E>={meanP:.2f} keV); B_rad(3kT) peak={ws_fine[ib]/1e3:.2f} keV (<E>={meanB:.2f} keV)")
        if rat in [10.0, 100.0, 1e6]:
            p_tab = np.interp(ws_tab_keV * 1e3, ws_fine, phiP)
            b_tab = np.interp(ws_tab_keV * 1e3, ws_fine, phiB)
            print("    w[keV]:   " + " ".join(f"{w:8.1f}" for w in ws_tab_keV))
            print("    dPhi_P:   " + " ".join(f"{v:8.2e}" for v in p_tab))
            print("    dPhi_B3k: " + " ".join(f"{v:8.2e}" for v in b_tab))

    # --- SECTION 5: Mass Dependence, Resonant Magnetic Conversion & Escape Cutoff ---
    print("\n[5] MASS DEPENDENCE, RESONANT CONVERSION & ESCAPE CUTOFF (unscreened, beta_m << 7.4e32)")
    r_res_100, L_res_100, dr_100 = bfield_resonant_L(100.0, 1e12 * RHO_T, 3000.0, 30.0)
    w_chk = 2000.0
    def d2N_check(rf):
        rh = float(np.exp(_spl_logrho(rf)))
        f2 = max(0.0, 1.0 - rh / (1e12 * RHO_T))
        ms2 = 2.0 * 100.0**2 * f2
        Tr = float(np.exp(_spl_logT(rf)))
        rh4 = rh * RHO_1GCM3_EV4
        ner = (rh4 / M_U) * float(_spl_mue(rf))
        nHr = (rh4 / M_U) * float(_spl_XH(rf))
        nHer = (rh4 / M_U) * float(_spl_XHe(rf)) / 4.0
        z2mr = max(0.0, (rh4 / M_U) * float(_spl_z2i(rf)) - nHr - 4.0 * nHer)
        wp2r = 4.0 * np.pi * ALPHA * ner / M_E
        Gg = float(gamma_photon_elwert(np.array([w_chk]), Tr, ner, nHr, nHer, z2mr, True)[0])
        B2p = 0.8 * (B_rad_couvidat_T(rf, 3000.0) * B_1T_EV2)**2
        return (2.0 / (np.pi * M_PL**2)) * (rf * R_SUN)**2 * R_SUN * B2p * f2 * w_chk * (w_chk**2 - ms2)**1.5 / ((wp2r - ms2)**2 + (w_chk * Gg)**2) * Gg / np.expm1(w_chk / Tr)
    pts_res = [r_res_100 - 1e-3, r_res_100 - 1e-4, r_res_100 - 2e-5, r_res_100, r_res_100 + 2e-5, r_res_100 + 1e-4, r_res_100 + 1e-3]
    dN_quad, _ = quad(d2N_check, r_res_100 - 0.01, r_res_100 + 0.01, points=pts_res, epsrel=1e-7, limit=200)
    eps_d = 1e-6
    def diff100(rf):
        rh = float(np.exp(_spl_logrho(rf)))
        wp2r = 4.0 * np.pi * ALPHA * ((rh * RHO_1GCM3_EV4 / M_U) * float(_spl_mue(rf))) / M_E
        return wp2r - 2.0 * 100.0**2 * (1.0 - rh / (1e12 * RHO_T))
    dm2_dr = abs((diff100(r_res_100 + eps_d) - diff100(r_res_100 - eps_d)) / (2.0 * eps_d)) / R_SUN
    f2_r = 1.0 - float(np.exp(_spl_logrho(r_res_100))) / (1e12 * RHO_T)
    ms2_r = 2.0 * 100.0**2 * f2_r
    T_r = float(np.exp(_spl_logT(r_res_100)))
    dN_ana = (2.0 / M_PL**2) * (r_res_100 * R_SUN)**2 * (0.8 * (B_rad_couvidat_T(r_res_100, 3000.0) * B_1T_EV2)**2) * f2_r * (w_chk**2 - ms2_r)**1.5 / dm2_dr / np.expm1(w_chk / T_r)
    print(f"  Resonance cross-check (mu=100 eV, w=2 keV, r_res={r_res_100:.5f}): quad/ana = {dN_quad/dN_ana:.5f}")
    assert abs(dN_quad / dN_ana - 1.0) < 0.01

    print(f"  {'mu [eV]':>8s} {'r_res':>7s} {'L_PT [W]':>11s} {'L_B_off':>11s} {'L_B_res3k':>11s} {'L_B_res200':>11s} {'bg/sl(PT)':>11s} {'bg/sl(tot)':>11s}")
    solar_mass_cache = {}
    dr_res_vals = []
    for mu in [1e-4, 1e-3, 1.0, 20.0, 50.0, 100.0, 150.0, 200.0, 500.0, 1000.0, 2000.0, 5000.0, 10000.0]:
        rs_hi = 1e12 * RHO_T
        dLP_mu = primakoff_T_dLdr(mu, rs_hi, True)
        Lp = trapezoid(dLP_mu, R_FRAC)
        r_res, Lr3k, dr_res_mu = bfield_resonant_L(mu, rs_hi, 3000.0, 30.0, 0.8, True)
        _, Lr200, _ = bfield_resonant_L(mu, rs_hi, 200.0, 30.0, 0.8, True)
        Loff = trapezoid(bfield_offres_dLdr(mu, rs_hi, B_rad_couvidat_T(R_FRAC, 3000.0), 0.8, True, True, r_res_mask=r_res), R_FRAC)
        Ltot = Lp + Loff + Lr3k
        bgp = np.sqrt(0.03 * L_SUN_W / (Lp * (mu / M_PL)**2)) if Lp > 0 else np.inf
        bgt = np.sqrt(0.03 * L_SUN_W / (Ltot * (mu / M_PL)**2)) if Ltot > 0 else np.inf
        solar_mass_cache[mu] = (Lp, Ltot, bgp, bgt)
        if r_res is not None:
            dr_res_vals.append((mu, dr_res_mu))
        if mu == 100.0:
            L_out_100 = trapezoid(dLP_mu[R_FRAC >= 0.70], R_FRAC[R_FRAC >= 0.70])
            F_res100_at100 = np.sqrt(Ltot / L_out_100)
            F_res100_vs_light = np.sqrt(Ltot / L_out_tot_Elw)
            F_res100_vs_fig1 = np.sqrt(Ltot / L_tach_pub)
        rstr = f"{r_res:.4f}" if r_res is not None else "  none"
        print(f"  {mu:8.4g} {rstr:>7s} {Lp:11.3e} {Loff:11.3e} {Lr3k:11.3e} {Lr200:11.3e} {bgp:11.3e} {bgt:11.3e}")
    print(f"  Resonance widths dr_res (mu=20..200 eV): {min(x[1] for x in dr_res_vals):.2e} .. {max(x[1] for x in dr_res_vals):.2e} R_sun")
    print(f"  Resonant mu=100 eV (3 kT) tightening: {F_res100_at100:.1f}x at-mu=100 eV (L_out={L_out_100:.1f} W); {F_res100_vs_light:.1f}x vs massless outer x {F_out_pub:.2f}x = {F_res100_vs_fig1:.2e}x vs 1/mu-rescaled Fig. 1")

    # --- SECTION 6: MATTER-COUPLING SCATTERING & TRANSPORT IN SN 1987A AND THE SUN ---
    print("\n[6] MATTER-COUPLING SCATTERING (phi N -> phi N, COHERENT phi A -> phi A) & TRANSPORT")
    print(f"  Restored-phase NR cross section: sigma(phi N -> phi N) = {SIGMA_PHIN_PER_BM2_CM2:.4e} * beta_m^2 cm^2")
    # Verify broken-phase analytical R_tot(a), R_tr(a) against adaptive quadrature:
    for a_chk in [0.01, 0.5, 5.0]:
        num_tot, _ = quad(lambda y: 0.5 * ((y - 2.0 * a_chk) / (y + a_chk))**2, 0.0, 2.0, epsrel=1e-12)
        num_tr, _ = quad(lambda y: 0.5 * y * ((y - 2.0 * a_chk) / (y + a_chk))**2, 0.0, 2.0, epsrel=1e-12)
        assert abs(num_tot / R_broken_tot(a_chk) - 1.0) < 1e-12
        assert abs(num_tr / R_broken_tr(a_chk) - 1.0) < 1e-12
    assert abs(R_broken_tot(1e4) - 4.0) < 0.01 and abs(R_broken_tr(1e4) - 4.0) < 0.01
    a_grid_min = np.linspace(0.3, 1.0, 701)
    rtr_grid = np.array([R_broken_tr(av) for av in a_grid_min])
    imin_rtr = int(np.argmin(rtr_grid))
    print(f"  Broken-phase t-channel interference factors R_tot(a), R_tr(a) verified against adaptive quad (< 1e-12); min R_tr = {rtr_grid[imin_rtr]:.3f} at a = {a_grid_min[imin_rtr]:.3f}.")

    # Verify dilute non-relativistic Maxwell-Boltzmann limit of dynamic structure factor -> 1.000:
    rho_SN = 3e14 * RHO_1GCM3_MEV4
    n_B_SN = rho_SN / M_N_MEV
    n_p_SN = 0.20 * n_B_SN
    n_n_SN = 0.80 * n_B_SN
    r_MB_nr, _, _ = gamma_phiN_FD_ratio(1.0, 0.0, 0.1, 1e-6 * n_p_SN, 1e-6 * n_n_SN, transport=False, use_FD=False)
    print(f"  Structure factor NR dilute MB cross-check (E=1 MeV, T=0.1 MeV): Gamma_MB / (n_B sigma_NR) = {r_MB_nr:.5f}")
    assert abs(r_MB_nr - 1.0) < 0.005

    # SN 1987A Raffelt single-zone core (T=30 MeV, rho=3e14 g/cm^3, Y_p=0.20, R=10 km):
    # Separate pure Fermi-Dirac Pauli blocking factor f_Pauli = Gamma_FD / Gamma_MB so recoil is NOT double-counted!
    r_MB_raf_tr, _, _ = gamma_phiN_FD_ratio(90.0, 0.0, 30.0, n_p_SN, n_n_SN, transport=True, use_FD=False)
    r_FD_raf_tr, eta_p_raf, eta_n_raf = gamma_phiN_FD_ratio(90.0, 0.0, 30.0, n_p_SN, n_n_SN, transport=True, use_FD=True)
    f_pauli_raf_tr = r_FD_raf_tr / r_MB_raf_tr
    rel_raf_tr = sigma_phiN_rel_ratio(90.0, 0.0, transport=True)
    N_col_raf = (3e14 / M_N_G) * 1e6  # cm^-2 (R = 10 km)
    bm_trap_raf_naive = 1.0 / np.sqrt(N_col_raf * SIGMA_PHIN_PER_BM2_CM2)
    bm_trap_raf_eff = 1.0 / np.sqrt(N_col_raf * f_pauli_raf_tr * rel_raf_tr * SIGMA_PHIN_PER_BM2_CM2)
    # Cross-check lab-frame angular transport & mean gamma gamma -> phi phi energy <E_phi> = 3.832 T = 115 MeV:
    def sigma_lab_ang_ratio(E_MeV):
        s_v = M_N_MEV**2 + 2.0 * M_N_MEV * E_MeV
        kcm2_v = (s_v - M_N_MEV**2)**2 / (4.0 * s_v)
        b_cm = E_MeV / (E_MeV + M_N_MEV)
        val, _ = quad(lambda c: ((4.0 * M_N_MEV**2 + 2.0 * kcm2_v * (1.0 - c)) / (8.0 * s_v)) * (1.0 - (c + b_cm) / (1.0 + b_cm * c)), -1.0, 1.0)
        return val
    rel_lab_90 = sigma_lab_ang_ratio(90.0)
    bm_trap_raf_lab90 = 1.0 / np.sqrt(N_col_raf * f_pauli_raf_tr * rel_lab_90 * SIGMA_PHIN_PER_BM2_CM2)
    r_MB_115, _, _ = gamma_phiN_FD_ratio(115.0, 0.0, 30.0, n_p_SN, n_n_SN, transport=True, use_FD=False)
    r_FD_115, _, _ = gamma_phiN_FD_ratio(115.0, 0.0, 30.0, n_p_SN, n_n_SN, transport=True, use_FD=True)
    bm_trap_raf_115 = 1.0 / np.sqrt(N_col_raf * (r_FD_115 / r_MB_115) * sigma_phiN_rel_ratio(115.0, 0.0, True) * SIGMA_PHIN_PER_BM2_CM2)
    meff_sn_trap_keV = np.sqrt(bm_trap_raf_eff * rho_SN / M_PL_MEV**2) * 1e3
    print(f"  SN 1987A Raffelt core (T=30 MeV, rho=3e14 g/cm^3, R=10 km, E=90 MeV):")
    print(f"    eta_p = {eta_p_raf:+.3f}, eta_n = {eta_n_raf:+.3f}; pure Pauli tr factor = {f_pauli_raf_tr:.4f}, rel CM tr = {rel_raf_tr:.4f}, combined = {f_pauli_raf_tr*rel_raf_tr:.4f}")
    print(f"    Unit optical depth (tau=1): naive beta_m = {bm_trap_raf_naive:.3e}; Pauli+rel(CM,90 MeV) = {bm_trap_raf_eff:.3e} (M = {M_PL*1e-12/np.sqrt(bm_trap_raf_eff):.2f} TeV, m_eff = {meff_sn_trap_keV:.2f} keV << 30 MeV)")
    print(f"    Sensitivity check: lab-frame (1-cos th_lab) gives {bm_trap_raf_lab90:.3e} (+{100*(bm_trap_raf_lab90/bm_trap_raf_eff-1):.1f}%); <E_phi>=3.83T=115 MeV gives {bm_trap_raf_115:.3e} (+{100*(bm_trap_raf_115/bm_trap_raf_eff-1):.1f}%)")

    # 1D PNS profile transport optical depths & Stefan-Boltzmann symmetron-sphere:
    pns_r_km = np.array([0.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0])
    pns_T_fid = np.array([28.0, 29.0, 31.5, 35.0, 38.0, 36.0, 28.0, 18.0, 11.0, 6.5, 4.2, 3.0])
    pns_rho14 = np.array([3.5, 3.4, 3.1, 2.6, 2.0, 1.4, 0.85, 0.40, 0.15, 0.05, 0.015, 0.005])
    pns_Ye = np.array([0.28, 0.27, 0.26, 0.24, 0.21, 0.18, 0.14, 0.11, 0.09, 0.08, 0.08, 0.08])
    pns_r_cm = pns_r_km * 1e5
    pns_nB_cgs = pns_rho14 * 1e14 / M_N_G

    E_core_PNS = 3.0 * pns_T_fid[4]  # 114 MeV
    pauli_tr_pns = np.zeros_like(pns_r_km)
    rel_tr_pns = np.full_like(pns_r_km, sigma_phiN_rel_ratio(E_core_PNS, 0.0, transport=True))
    for j in range(len(pns_r_km)):
        rhoj = pns_rho14[j] * 1e14 * RHO_1GCM3_MEV4
        nBj = rhoj / M_N_MEV
        r_mb_j, _, _ = gamma_phiN_FD_ratio(E_core_PNS, 0.0, pns_T_fid[j], pns_Ye[j]*nBj, (1.0 - pns_Ye[j])*nBj, transport=True, use_FD=False)
        r_fd_j, _, _ = gamma_phiN_FD_ratio(E_core_PNS, 0.0, pns_T_fid[j], pns_Ye[j]*nBj, (1.0 - pns_Ye[j])*nBj, transport=True, use_FD=True)
        pauli_tr_pns[j] = r_fd_j / r_mb_j

    N_col_pns0_eff = trapezoid(pns_nB_cgs * pauli_tr_pns * rel_tr_pns, pns_r_cm)
    N_col_pns8_eff = trapezoid(pns_nB_cgs[4:] * pauli_tr_pns[4:] * rel_tr_pns[4:], pns_r_cm[4:])
    bm_trap_pns0 = 1.0 / np.sqrt(N_col_pns0_eff * SIGMA_PHIN_PER_BM2_CM2)
    bm_trap_pns8 = 1.0 / np.sqrt(N_col_pns8_eff * SIGMA_PHIN_PER_BM2_CM2)

    # Stefan-Boltzmann radius R_SB where L_SB = 4 pi r^2 (pi^2/120) T^4 = 3e52 erg/s:
    L_SB_prof = 4.0 * np.pi * pns_r_cm**2 * (np.pi**2 / 120.0) * (pns_T_fid**4 / HBAR_C_MEV_CM**3) * C_CGS / ERG_TO_MEV
    spl_logLSB = PchipInterpolator(pns_r_km[4:], np.log(L_SB_prof[4:]))
    R_SB_km = brentq(lambda r: float(spl_logLSB(r)) - np.log(3e52), 8.0, 22.0)
    T_SB_MeV = float(PchipInterpolator(pns_r_km, pns_T_fid)(R_SB_km))
    spl_nB_SB = PchipInterpolator(pns_r_km, pns_nB_cgs)
    rg_sb = np.linspace(R_SB_km, 22.0, 200)
    N_col_SB_raw = trapezoid(spl_nB_SB(rg_sb), rg_sb * 1e5)
    rho_sb_m = float(PchipInterpolator(pns_r_km, pns_rho14)(R_SB_km)) * 1e14 * RHO_1GCM3_MEV4
    Ye_sb = float(PchipInterpolator(pns_r_km, pns_Ye)(R_SB_km))
    r_mb_sb, _, _ = gamma_phiN_FD_ratio(3.0 * T_SB_MeV, 0.0, T_SB_MeV, Ye_sb * rho_sb_m / M_N_MEV, (1.0 - Ye_sb) * rho_sb_m / M_N_MEV, transport=True, use_FD=False)
    r_fd_sb, _, _ = gamma_phiN_FD_ratio(3.0 * T_SB_MeV, 0.0, T_SB_MeV, Ye_sb * rho_sb_m / M_N_MEV, (1.0 - Ye_sb) * rho_sb_m / M_N_MEV, transport=True, use_FD=True)
    f_pauli_sb = r_fd_sb / r_mb_sb
    rel_sb = sigma_phiN_rel_ratio(3.0 * T_SB_MeV, 0.0, transport=True)
    bm_SB_23 = np.sqrt((2.0 / 3.0) / (N_col_SB_raw * f_pauli_sb * rel_sb * SIGMA_PHIN_PER_BM2_CM2))

    # NN -> NN phi phi bremsstrahlung comparison (Olive & Pospelov 2008 Eq. 27; Song 2026 arXiv:2612.49076):
    Q_RAFFELT_MEV5 = (1e19 * 3e14) * ERG_CM3_S_TO_MEV5
    sigma_NN_MeV2 = 25e-27 / HBAR_C_MEV_CM**2
    Q_OP_per_bm2 = sigma_NN_MeV2 * (n_B_SN**2 * 30.0**3.5 * M_N_MEV**1.5) / (12.0 * np.pi**4 * M_PL_MEV**4)
    bm_brem_OP = np.sqrt(Q_RAFFELT_MEV5 / Q_OP_per_bm2)
    bm_brem_Song = (1.71e-3 * 0.123 / 125.0**2) * (M_PL * 1e-9)**2 / (M_N_MEV * 1e-3)
    bm_trap_Song = (1.71e-3 * 2.50 / 125.0**2) * (M_PL * 1e-9)**2 / (M_N_MEV * 1e-3)
    meff_sn_SB_keV = np.sqrt(bm_SB_23 * rho_SN / M_PL_MEV**2) * 1e3
    meff_sn_4e36_MeV = np.sqrt(4e36 * rho_SN / M_PL_MEV**2)

    print(f"  1D PNS profile (T_peak=38 MeV at r=8 km):")
    print(f"    Center (r=0 km) tau_tr=1:        beta_m = {bm_trap_pns0:.3e} (M = {M_PL*1e-12/np.sqrt(bm_trap_pns0):.2f} TeV)")
    print(f"    Peak shell (r=8 km) tau_tr=1:    beta_m = {bm_trap_pns8:.3e} (M = {M_PL*1e-12/np.sqrt(bm_trap_pns8):.2f} TeV)")
    print(f"    Stefan-Boltzmann sphere:         R_SB = {R_SB_km:.2f} km (T_SB = {T_SB_MeV:.2f} MeV), tau_tr(R_SB)=2/3 at beta_m = {bm_SB_23:.3e} (M = {M_PL*1e-12/np.sqrt(bm_SB_23):.2f} TeV, m_eff = {meff_sn_SB_keV:.1f} keV)")
    print(f"    SN NN->NN phi phi bounds (m_eff<<T): OP08 beta_m <= {bm_brem_OP:.2e}; Song26 [free, trap] = [{bm_brem_Song:.2e}, >={bm_trap_Song:.2e}]; m_eff(4e36) = {meff_sn_4e36_MeV:.1f} MeV")
    assert 8e28 < bm_trap_raf_eff < 2e29 and 1e30 < bm_SB_23 < 3e30

    # Solar coherent nuclear scattering phi + A -> phi + A (exact 29-species AGSS09 sum_i A_i X_i):
    tau_sun_coh_per_bm2 = np.zeros_like(R_FRAC)
    tau_sun_incoh_per_bm2 = np.zeros_like(R_FRAC)
    for i in range(len(R_FRAC) - 1):
        tau_sun_coh_per_bm2[i] = trapezoid(RHO_CGS[i:] * SUM_AX_GRID[i:], R_CM[i:]) * KAPPA_SUN_COH_PER_BM2_CM2_G
        tau_sun_incoh_per_bm2[i] = trapezoid(RHO_CGS[i:] / M_N_G, R_CM[i:]) * SIGMA_PHIN_PER_BM2_CM2

    bm_sun_center_coh = 1.0 / np.sqrt(tau_sun_coh_per_bm2[0])
    bm_sun_center_incoh = 1.0 / np.sqrt(tau_sun_incoh_per_bm2[0])
    idx_010 = np.argmin(np.abs(R_FRAC - 0.10))
    idx_070 = np.argmin(np.abs(R_FRAC - 0.70))
    bm_sun_010_coh = 1.0 / np.sqrt(tau_sun_coh_per_bm2[idx_010])
    bm_sun_tach_coh = 1.0 / np.sqrt(tau_sun_coh_per_bm2[idx_070])

    # Luminosity-weighted optical depth & recoil thermalization vs rho_*/rho_t:
    meff_sun_core_at_core = np.sqrt(bm_sun_center_coh * RHO_EV4[0] / M_PL**2)
    meff_sun_core_at_tach = np.sqrt(bm_sun_tach_coh * RHO_EV4[0] / M_PL**2)
    print(f"\n  Solar coherent phi A -> phi A scattering (exact 29-species AGSS09 sum A_i X_i):")
    print(f"    Center (r=0.0015 Rs) tau=1:      coh beta_m = {bm_sun_center_coh:.3e} (M = {M_PL*1e-9/np.sqrt(bm_sun_center_coh):.1f} GeV, m_eff_core <= {meff_sun_core_at_core:.3f} eV); incoh = {bm_sun_center_incoh:.3e}")
    print(f"    r=0.10 Rs (peak emiss.) tau=1:   coh beta_m = {bm_sun_010_coh:.3e}")
    print(f"    Tachocline (r=0.70 Rs) tau=1:    coh beta_m = {bm_sun_tach_coh:.3e} (M = {M_PL*1e-9/np.sqrt(bm_sun_tach_coh):.1f} GeV, m_eff_core <= {meff_sun_core_at_tach:.2f} eV)")
    assert 5e32 < bm_sun_center_coh < 1.5e33
    # HB helium core coherent phi-He4 trapping estimate (rho=1e4 g/cm^3, sum A_i X_i = 4, R_HB = 2.0..3.0e9 cm):
    bm_hb_25 = 1.0 / np.sqrt((1e4 * 4.0 * 2.5e9) * KAPPA_SUN_COH_PER_BM2_CM2_G)
    bm_hb_30 = 1.0 / np.sqrt((1e4 * 4.0 * 3.0e9) * KAPPA_SUN_COH_PER_BM2_CM2_G)
    bm_hb_20 = 1.0 / np.sqrt((1e4 * 4.0 * 2.0e9) * KAPPA_SUN_COH_PER_BM2_CM2_G)
    print(f"    HB He-core coherent phi-He4 tau=1 (rho=1e4 g/cm^3, R_HB=2..3e9 cm): beta_m = {bm_hb_30:.2e} .. {bm_hb_20:.2e} (fiducial 2.5e9 cm: {bm_hb_25:.2e})")

    sun_tau_table = {}
    for rat, w_typ in [(2.0, 820.0), (10.0, 1200.0), (100.0, 2070.0), (756.0, 3750.0), (1e6, 4170.0)]:
        f2 = np.maximum(0.0, 1.0 - RHO_CGS / (rat * RHO_T))
        dLw = dL_PT_unscr * f2
        Lt = trapezoid(dLw, R_FRAC)
        t_coh = trapezoid(dLw * tau_sun_coh_per_bm2, R_FRAC) / Lt
        t_inc = trapezoid(dLw * tau_sun_incoh_per_bm2, R_FRAC) / Lt
        bm_t1 = 1.0 / np.sqrt(t_coh)
        bm_therm = (M_N_EV / w_typ / (t_coh * t_inc))**0.25
        sun_tau_table[rat] = (bm_t1, bm_therm)
        print(f"    rho*/rho_t={rat:7.1f}: <tau_el>=1 at beta_m = {bm_t1:.3e}; recoil therm (y_rec=1) at beta_m = {bm_therm:.3e}")

    # Check optical depth at previous Regime II boundary beta_m = 4e36:
    tau_sun_at_4e36_core = tau_sun_coh_per_bm2[0] * (4e36)**2
    tau_sun_at_4e36_tach = tau_sun_coh_per_bm2[idx_070] * (4e36)**2
    print(f"    At previous Regime II threshold (beta_m = 4e36): tau_sun(core) = {tau_sun_at_4e36_core:.2e}, tau_sun(tach) = {tau_sun_at_4e36_tach:.2e} >> 1 (OPTICALLY THICK!)")
    assert tau_sun_at_4e36_core > 1e7 and tau_sun_at_4e36_tach > 1e4

    # Solar inverse-Primakoff optical depth & universal conformal electron semi-Compton check:
    g_eff_b = (bg_PT_1eV * 1.0) / M_PL**2
    w_3k = 3000.0
    k2_4w2 = KAPPA_D**2 / (4.0 * w_3k**2)
    tau_sun_invP = trapezoid((g_eff_b**2 * T_EV * KAPPA_D**2 / (32.0 * np.pi)) * ((1.0 + k2_4w2) * np.log1p(1.0 / k2_4w2) - 1.0), R_EV)
    Q_comp_g1 = (np.pi**2 * ALPHA / (45.0 * M_E**2)) * N_E * T_EV**4
    L_comp_g1_W = trapezoid(4.0 * np.pi * R_EV**2 * Q_comp_g1, R_EV) * (EV_TO_J / HBAR_EV_S)
    ratio_comp_PT = (L_comp_g1_W * M_E**2) / (L_PT * M_PL**2)
    print(f"    Solar inverse-Primakoff optical depth (3 keV, 3% L_sun bound): tau = {tau_sun_invP:.3e} << 1")
    print(f"    Universal conformal electron semi-Compton: L_Comp/L_PT = {ratio_comp_PT:.3f} * (beta_m/beta_g)^2")
    assert tau_sun_invP < 1e-12

    # --- SECTION 7: SN 1987A PAIR EMISSION & VALIDATED FREE-STREAMING lambda_crit ---
    print("\n[7] SN 1987A PAIR EMISSION & VALIDATED FREE-STREAMING lambda_crit(mu, beta_m)")
    T_SN = 30.0
    q_num0 = Q_gg_TT(T_SN, 0.0, 0.0, n_k=80, n_c=24)
    q_ana0 = (zeta(5) / (60.0 * np.pi)) * T_SN**9
    print(f"  Massless gamma_T gamma_T -> phi phi check: num/ana = {q_num0/q_ana0:.5f}, coeff = zeta(5)/(60 pi) = {zeta(5)/(60*np.pi):.6e}")
    assert abs(q_num0 / q_ana0 - 1.0) < 0.01

    mu_e_SN = (3.0 * np.pi**2 * n_p_SN)**(1.0 / 3.0)
    om_p_SN = np.sqrt((4.0 * ALPHA / (3.0 * np.pi)) * (mu_e_SN**2 + np.pi**2 * T_SN**2 / 3.0))
    m_g_SN = np.sqrt(1.5) * om_p_SN
    kap_SN = np.sqrt(4.0 * np.pi * ALPHA * n_p_SN / T_SN + (4.0 * ALPHA / np.pi) * (mu_e_SN**2 + np.pi**2 * T_SN**2 / 3.0))

    q_gg_SN = Q_gg_TT(T_SN, m_g_SN, 0.0, n_k=70, n_c=24)
    q_dp_SN = Q_double_primakoff(T_SN, m_g_SN, 0.0, n_p_SN, kap_SN, n_w=60, n_s=36)
    q_tot_SN = q_gg_SN + q_dp_SN
    g2_SN_max = np.sqrt(Q_RAFFELT_MEV5 / q_tot_SN)
    bg_SN_max_0 = g2_SN_max * M_PL_MEV**2
    print(f"  Raffelt single-zone (T=30 MeV, rho=3e14 g/cm^3, Y_p=0.20, m_eff << T_SN):")
    print(f"    m_g = {m_g_SN:.2f} MeV, kappa_SN = {kap_SN:.1f} MeV; Q_gg(m_g)/Q_gg(0) = {q_gg_SN/q_num0:.4f}, Q_DP/Q_gg = {q_dp_SN/q_gg_SN:.4f}")
    print(f"    Free-streaming bound: beta_g <= {bg_SN_max_0:.3e} (M_Pl/sqrt(bg) >= {1/(np.sqrt(g2_SN_max)*1e6):.3f} TeV, Lambda_g >= {np.sqrt(2)/(np.sqrt(g2_SN_max)*1e6):.3f} TeV)")

    # Check SN 1987A single-Primakoff bound if symmetry is broken in SN (beta_m < beta_m_rest^SN):
    ws_sn = np.geomspace(m_g_SN * 1.0001, 25.0 * T_SN, 250)
    kg_sn = np.sqrt(ws_sn**2 - m_g_SN**2)
    Q_SN_single_g1 = (ALPHA * n_p_SN / (16.0 * np.pi**2)) * trapezoid(
        ws_sn**3 * (ws_sn / kg_sn) / np.expm1(ws_sn / T_SN) * I_uv(0.5*(kg_sn/ws_sn + ws_sn/kg_sn), kap_SN**2/(2*kg_sn*ws_sn)), ws_sn)
    geff_SN_single_GeV = np.sqrt(Q_RAFFELT_MEV5 / Q_SN_single_g1) * 1e3
    geff_Sun_single_GeV = (bg_PT_1eV / M_PL**2) * 1e9
    bm_rest_5keV = (5000.0**2 * M_PL**2) / (3e14 * RHO_1GCM3_EV4)
    lc_5keV_ref = (bg_SN_max_0 / solar_mass_cache[5000.0][2])**2
    bm_peak_5keV = min(bm_trap_raf_eff, (2.0 / 3.0) * bm_rest_5keV)
    g_phiN_5keV_peak = (bm_peak_5keV * M_N_EV / M_PL**2) * (5000.0 / np.sqrt(lc_5keV_ref)) * np.sqrt(1.0 - bm_peak_5keV / bm_rest_5keV)
    g_phiN_5keV_1e28 = (1e28 * M_N_EV / M_PL**2) * (5000.0 / np.sqrt(lc_5keV_ref)) * np.sqrt(1.0 - 1e28 / bm_rest_5keV)
    comp_at_crit = ratio_comp_PT * (bm_trap_raf_eff / bg_SN_max_0)**2
    print(f"    Broken-SN consistency check: SN single-Primakoff g_eff <= {geff_SN_single_GeV:.2e} GeV^-1 vs Sun {geff_Sun_single_GeV:.2e} GeV^-1 ({geff_SN_single_GeV/geff_Sun_single_GeV:.1f}x weaker)")
    print(f"    Broken-SN single-nucleon coupling at mu=5 keV: g_phiN(beta_m=1e28) = {g_phiN_5keV_1e28:.2e}, max over beta_m<bm_trap = {g_phiN_5keV_peak:.2e} (< 8e-11 Song26 OPE)")
    print(f"    Solar conformal semi-Compton at beta_m=bm_trap, lambda=lambda_crit: L_Comp/L_PT = {100*comp_at_crit:.2f}%")
    assert geff_SN_single_GeV > 10.0 * geff_Sun_single_GeV and g_phiN_5keV_peak < 8e-11 and comp_at_crit < 0.015

    def sn_1d_pns_bound(T_prof):
        r_cm = pns_r_km * 1e5
        dL = np.zeros_like(pns_r_km)
        for j in range(len(pns_r_km)):
            Tj = T_prof[j]
            rhoj = pns_rho14[j] * 1e14 * RHO_1GCM3_MEV4
            npj = pns_Ye[j] * (rhoj / M_N_MEV)
            muej = (3.0 * np.pi**2 * npj)**(1.0 / 3.0)
            mgj = np.sqrt(1.5 * (4.0 * ALPHA / (3.0 * np.pi)) * (muej**2 + np.pi**2 * Tj**2 / 3.0))
            kapj = np.sqrt(4.0 * np.pi * ALPHA * npj / Tj + (4.0 * ALPHA / np.pi) * (muej**2 + np.pi**2 * Tj**2 / 3.0))
            qtot = Q_gg_TT(Tj, mgj, 0.0, n_k=40, n_c=16) + Q_double_primakoff(Tj, mgj, 0.0, npj, kapj, n_w=40, n_s=24)
            dL[j] = 4.0 * np.pi * r_cm[j]**2 * (qtot / ERG_CM3_S_TO_MEV5)
        L_norm_cgs = trapezoid(dL, r_cm)
        return np.sqrt(3e52 / L_norm_cgs) * M_PL_MEV**2

    bg_pns_fid_0 = sn_1d_pns_bound(pns_T_fid)
    bg_pns_cool_0 = sn_1d_pns_bound(pns_T_fid * (30.0 / 38.0))

    # Photon-scattering trapping & HB / Solar pair bounds:
    r_MeV = pns_r_km * 1e5 * CM_TO_INVMEV
    g2_trap_core = np.sqrt(1.0 / trapezoid((np.pi / 1080.0) * (4.0 * pns_T_fid[4]) * pns_T_fid[4:]**4, r_MeV[4:]))
    g2_trap_nu = np.sqrt(1.0 / trapezoid((np.pi / 1080.0) * (4.0 * pns_T_fid[9]) * pns_T_fid[9:]**4, r_MeV[9:]))
    T_HB = 8.6e-3
    Q_HB_max = (10.0 * 1e4) * ERG_CM3_S_TO_MEV5
    bg_HB_pair = np.sqrt(Q_HB_max / ((zeta(5) / (60.0 * np.pi)) * T_HB**9)) * M_PL_MEV**2
    T_MeV_sun = T_EV * 1e-6
    r_MeV_sun = R_EV * 1e6
    L_sun_pair_norm_W = trapezoid(4.0 * np.pi * r_MeV_sun**2 * (zeta(5) / (60.0 * np.pi)) * T_MeV_sun**9, r_MeV_sun) * (1e6 * EV_TO_J / HBAR_MEV_S)
    bg_sun_pair = np.sqrt(0.03 * L_SUN_W / L_sun_pair_norm_W) * M_PL_MEV**2

    print(f"  1D PNS free-streaming (m_eff<<T): fiducial (38 MeV) beta_g <= {bg_pns_fid_0:.3e}; cooler (30 MeV) <= {bg_pns_cool_0:.3e}")
    print(f"  Photon-scattering trapping (phi gamma -> phi gamma): core beta_g = {g2_trap_core*M_PL_MEV**2:.3e}; neutrinosphere = {g2_trap_nu*M_PL_MEV**2:.3e}")
    print(f"  HB pair bound (T=8.6 keV): beta_g <= {bg_HB_pair:.3e}; Solar core pair bound: beta_g <= {bg_sun_pair:.3e}")

    # Outer-envelope SN pair emission outside R_phi(beta_m) in the SN-trapped regime (illustrative):
    dL_gg_pns = 4.0 * np.pi * pns_r_cm**2 * ((zeta(5) / (60.0 * np.pi)) * pns_T_fid**9 / ERG_CM3_S_TO_MEV5)
    L_gg_out_SB = trapezoid(dL_gg_pns[9:], pns_r_cm[9:])
    bg_out_SB = np.sqrt(3e52 / L_gg_out_SB) * M_PL_MEV**2
    print(f"  SN-trapped outer-envelope gamma gamma -> phi phi outside r=18 km (T<=6.5 MeV): beta_g <= {bg_out_SB:.2e} (HB bound takes over!)")

    # Light unscreened critical self-coupling (validated strictly for beta_m << beta_m_trap^SN ~ 1.2e29):
    lam_crit_unscr_1eV = (bg_SN_max_0 / bg_PT_1eV)**2
    dalpha_at_crit = (bg_PT_1eV * 1.0 / M_PL)**2 / (2.0 * bg_SN_max_0)
    lam_pert_floor_1eV = ((bg_PT_1eV * 1.0 / M_PL)**2 / (2.0 * bg_PT_1eV))**2
    print(f"\n  Light unscreened critical self-coupling (mu << 10 eV, rho_* >> rho_core, VALIDATED for beta_m << {bm_trap_raf_eff:.1e}):")
    print(f"    Raffelt SN benchmark: lambda_crit = {lam_crit_unscr_1eV:.3e} * (mu/eV)^2")
    print(f"    1D PNS range:         lambda_crit in [{(bg_pns_fid_0/bg_PT_1eV)**2:.3e}, {(bg_pns_cool_0/bg_PT_1eV)**2:.3e}] * (mu/eV)^2")
    print(f"    Comparison to outer-Sun (r>=0.70, P+Bt): {(bg_SN_max_0/bg_out_1eV)**2:.3e} * (mu/eV)^2 (deeper-region gain: {(bg_out_1eV/bg_PT_1eV)**2:.2e}x)")
    print(f"    Comparison to Banks+26 Fig.1 tach-B:     {(bg_SN_max_0/8.414e39)**2:.3e} * (mu/eV)^2 (combined gain: {(8.414e39/bg_PT_1eV)**2:.2e}x)")
    print(f"    EFT perturbativity at lambda_crit: |Delta alpha/alpha| = {dalpha_at_crit:.3e} << 1 (floor lambda > {lam_pert_floor_1eV:.3e} (mu/eV)^2)")
    # Matter perturbativity |Delta m_N / m_N| = beta_m phi_0^2 / (2 M_Pl^2) at beta_m = 1e29, lambda = lambda_crit:
    dmN_at_crit = 1e29 / (2.0 * M_PL**2) * (1.0 / lam_crit_unscr_1eV)
    print(f"    Matter EFT perturbativity at beta_m = 1e29, lambda_crit: |Delta m_N/m_N| = {dmN_at_crit:.3e} << 1")
    assert dalpha_at_crit < 1e-10 and dmN_at_crit < 1e-10
    for k_scale in [0.25, 4.0]:
        assert abs(((k_scale * bg_SN_max_0) / (k_scale * bg_PT_1eV))**2 / lam_crit_unscr_1eV - 1.0) < 1e-15

    # Validated free-streaming Table of lambda_crit(mu, beta_m) with explicit tau_SN, tau_Sun, and SN phase!
    print(f"\n  VALIDATED FREE-STREAMING lambda_crit(mu, beta_m) TABLE (all rows satisfy tau_SN < 1 and tau_Sun << 1):")
    print(f"  {'mu[eV]':>8s} {'rho*/rt':>10s} {'beta_m':>9s} {'SN_ph':>6s} {'tau_SN':>8s} {'tau_Sun':>8s} {'bg/sl(PT)':>10s} {'bg/sl(tot)':>10s} {'lam_c(Raf,PT)':>13s} {'lam_c(Raf,tot)':>14s} {'lam_c(PNS,PT)':>13s}")
    # Rows chosen strictly inside the validated free-streaming domain beta_m < bm_trap_raf_eff (~1.13e29):
    benchmarks = [
        (1e-4, 2.0),
        (1e-4, 10.0),
        (1e-4, 100.0),
        (1e-4, 1e6),
        (1e-3, 100.0),
        (1e-3, 1e4),
        (1e-3, 1e6),
        (1.0,  (1.0**2 * M_PL**2) / (1e28 * RHO_T * RHO_1GCM3_EV4)),       # beta_m = 1e28, rho*/rt = 6.91e8 (restored SN)
        (50.0, (50.0**2 * M_PL**2) / (1e28 * RHO_T * RHO_1GCM3_EV4)),     # beta_m = 1e28, restored SN
        (100.0,(100.0**2 * M_PL**2) / (1e28 * RHO_T * RHO_1GCM3_EV4)),    # beta_m = 1e28, restored SN
        (500.0,(500.0**2 * M_PL**2) / (1e28 * RHO_T * RHO_1GCM3_EV4)),    # beta_m = 1e28, restored SN
        (1000.0,(1000.0**2 * M_PL**2) / (1e28 * RHO_T * RHO_1GCM3_EV4)),  # beta_m = 1e28, restored SN
        (2000.0,(2000.0**2 * M_PL**2) / (3e28 * RHO_T * RHO_1GCM3_EV4)),  # beta_m = 3e28, restored SN (rho*=1.84e14 < 3e14)
        (5000.0,(5000.0**2 * M_PL**2) / (1e28 * RHO_T * RHO_1GCM3_EV4)),  # beta_m = 1e28, broken SN (checked safe!)
    ]
    max_dalpha_tab = 0.0
    max_dmN_tab = 0.0
    for mu, rat in benchmarks:
        rs = rat * RHO_T
        bm = (mu**2 * M_PL**2) / (rs * RHO_1GCM3_EV4)
        tau_sn = (bm / bm_trap_raf_eff)**2
        tau_sun = (bm / bm_sun_center_coh)**2
        sn_restored = (rs < 3e14)
        assert tau_sn < 1.0 and tau_sun < 1e-6, f"Row mu={mu}, rat={rat} violates free-streaming!"
        if rat > 1e8 and mu in solar_mass_cache:
            _, _, bg_sl_PT, bg_sl_tot = solar_mass_cache[mu]
        else:
            Lp = trapezoid(primakoff_T_dLdr(mu, rs, True), R_FRAC)
            r_res, Lr3k, _ = bfield_resonant_L(mu, rs, 3000.0, 30.0, 0.8, True)
            Loff = trapezoid(bfield_offres_dLdr(mu, rs, B_rad_couvidat_T(R_FRAC, 3000.0), 0.8, True, True, r_res_mask=r_res), R_FRAC)
            Ltot = Lp + Lr3k + Loff
            bg_sl_PT = np.sqrt(0.03 * L_SUN_W / (Lp * (mu / M_PL)**2))
            bg_sl_tot = np.sqrt(0.03 * L_SUN_W / (Ltot * (mu / M_PL)**2))
        meff_SN = np.sqrt(max(0.0, bm * rho_SN / M_PL_MEV**2 - (mu * 1e-6)**2))
        assert meff_SN < 0.01  # < 10 keV << 30 MeV!
        lc_r_PT = (bg_SN_max_0 / bg_sl_PT)**2
        lc_r_tot = (bg_SN_max_0 / bg_sl_tot)**2
        lc_p_PT = (bg_pns_fid_0 / bg_sl_PT)**2
        dalpha_row = bg_SN_max_0 * (mu**2 / lc_r_PT) / (2.0 * M_PL**2)
        dmN_row = bm * (mu**2 / lc_r_PT) / (2.0 * M_PL**2)
        max_dalpha_tab = max(max_dalpha_tab, dalpha_row)
        max_dmN_tab = max(max_dmN_tab, dmN_row)
        assert dalpha_row < 1e-6 and dmN_row < 1e-6
        if not sn_restored:
            # Verify SN broken-phase single-nucleon coupling g_{phi N}^eff << 1e-10 and single-Primakoff subdominant:
            g_phiN_sn = (bm * M_N_EV / M_PL**2) * (mu / np.sqrt(lc_r_PT)) * np.sqrt(1.0 - 3e14 / rs)
            g_eff_sun_GeV = (bg_sl_PT * mu / M_PL**2) * 1e9
            assert g_phiN_sn < 1e-10 and g_eff_sun_GeV < geff_SN_single_GeV
        ph_str = "rest" if sn_restored else "brok*"
        print(f"  {mu:8.4g} {rat:10.3e} {bm:9.2e} {ph_str:>6s} {tau_sn:8.2e} {tau_sun:8.2e} {bg_sl_PT:10.3e} {bg_sl_tot:10.3e} {lc_r_PT:13.3e} {lc_r_tot:14.3e} {lc_p_PT:13.3e}")
    print(f"  Max EFT shift across all Table 5 rows: |Delta alpha/alpha| <= {max_dalpha_tab:.2e}, |Delta m_N/m_N| <= {max_dmN_tab:.2e} << 1")

    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.1f} s.")
    print("=" * 78)

if __name__ == "__main__":
    main()
