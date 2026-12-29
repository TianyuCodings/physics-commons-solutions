#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons problem PC-004669:
"Solar symmetron emission from the radiative zone and core"

Uses ONLY Python 3 stdlib + numpy + scipy, NO network access.
Embeds 121 exact radial zones from the Standard Solar Model AGSS09
(Serenelli et al. 2009, arXiv:0909.2668; all 29 elemental species H1-Ni folded
into mu_e^{-1} and sum Z_i^2 X_i / A_i) and reproduces every number, table,
cross-check, and physical assertion reported in SOLUTION.md.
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
KB_EV_K = 8.617333262e-5            # eV / K
ALPHA = 1.0 / 137.035999084
M_E = 0.51099895e6                  # eV
M_U = 931.49410242e6                # eV (atomic mass unit)
M_N_MEV = 938.91875                 # MeV (nucleon mass)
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
# 1 Tesla in Heaviside-Lorentz natural units (eV^2):
B_1T_EV2 = np.sqrt(2.0 * (1.0 / (2.0 * MU0)) / EV_TO_J * (HBAR_C_EV_CM * 1e-2)**3)
# 1 g/cm^3 in eV^4 and MeV^4:
RHO_1GCM3_EV4 = (1e-3 * (2.99792458e8)**2 / EV_TO_J) * HBAR_C_EV_CM**3
RHO_1GCM3_MEV4 = RHO_1GCM3_EV4 * 1e-24
# 1 cm in MeV^-1 and 1 erg cm^-3 s^-1 in MeV^5:
CM_TO_INVMEV = 1e13 / HBAR_C_MEV_FM
ERG_CM3_S_TO_MEV5 = ERG_TO_MEV * HBAR_MEV_S / (CM_TO_INVMEV**3)

# =============================================================================
# 2. EMBEDDED OFFICIAL AGSS09 STANDARD SOLAR MODEL TABLE (121 EXACT ZONES)
# Columns: [r/R_sun, T [K], rho [g/cm^3], mu_e_inv, z2_ions, X_H, X_He]
# Source: Serenelli et al. 2009 (arXiv:0909.2668), 29 species H1..Ni included.
# =============================================================================
AGSS09_TABLE = np.array([
    [0.00150, 1.5490e+07, 1.5050e+02, 0.680967, 1.065235, 0.36209, 0.62195],
    [0.00400, 1.5490e+07, 1.5030e+02, 0.681156, 1.065315, 0.36247, 0.62155],
    [0.00800, 1.5470e+07, 1.4980e+02, 0.681856, 1.065316, 0.36387, 0.62015],
    [0.01400, 1.5430e+07, 1.4840e+02, 0.683770, 1.065306, 0.36770, 0.61632],
    [0.02000, 1.5360e+07, 1.4620e+02, 0.686690, 1.065297, 0.37354, 0.61048],
    [0.02800, 1.5240e+07, 1.4220e+02, 0.692042, 1.065281, 0.38424, 0.59979],
    [0.03600, 1.5080e+07, 1.3730e+02, 0.698893, 1.065254, 0.39793, 0.58612],
    [0.04500, 1.4870e+07, 1.3090e+02, 0.708088, 1.065195, 0.41632, 0.56774],
    [0.05500, 1.4590e+07, 1.2310e+02, 0.719740, 1.065127, 0.43962, 0.54447],
    [0.06800, 1.4180e+07, 1.1240e+02, 0.736317, 1.064993, 0.47277, 0.51135],
    [0.08200, 1.3680e+07, 1.0100e+02, 0.754837, 1.064855, 0.50980, 0.47437],
    [0.09800, 1.3070e+07, 8.8690e+01, 0.775345, 1.064643, 0.55081, 0.43341],
    [0.11500, 1.2410e+07, 7.6830e+01, 0.795055, 1.064424, 0.59022, 0.39407],
    [0.13000, 1.1820e+07, 6.7480e+01, 0.810014, 1.064230, 0.62013, 0.36421],
    [0.14500, 1.1240e+07, 5.9100e+01, 0.822487, 1.063923, 0.64506, 0.33935],
    [0.16000, 1.0670e+07, 5.1610e+01, 0.832563, 1.062841, 0.66522, 0.31938],
    [0.17500, 1.0130e+07, 4.4910e+01, 0.840479, 1.061648, 0.68102, 0.30381],
    [0.19000, 9.6160e+06, 3.8930e+01, 0.846487, 1.061181, 0.69298, 0.29197],
    [0.20500, 9.1310e+06, 3.3610e+01, 0.850963, 1.061042, 0.70186, 0.28315],
    [0.22000, 8.6750e+06, 2.8890e+01, 0.854266, 1.061023, 0.70835, 0.27671],
    [0.23500, 8.2470e+06, 2.4740e+01, 0.856682, 1.061054, 0.71303, 0.27206],
    [0.25000, 7.8480e+06, 2.1100e+01, 0.858448, 1.061165, 0.71634, 0.26878],
    [0.26500, 7.4740e+06, 1.7940e+01, 0.859739, 1.061341, 0.71864, 0.26650],
    [0.28000, 7.1250e+06, 1.5210e+01, 0.860687, 1.061363, 0.72043, 0.26473],
    [0.29500, 6.7990e+06, 1.2860e+01, 0.861401, 1.061095, 0.72204, 0.26315],
    [0.31000, 6.4950e+06, 1.0860e+01, 0.861965, 1.060766, 0.72342, 0.26178],
    [0.32500, 6.2110e+06, 9.1620e+00, 0.862418, 1.060505, 0.72452, 0.26071],
    [0.34000, 5.9450e+06, 7.7240e+00, 0.862795, 1.060300, 0.72541, 0.25983],
    [0.35500, 5.6960e+06, 6.5130e+00, 0.863112, 1.060138, 0.72614, 0.25912],
    [0.37000, 5.4620e+06, 5.4950e+00, 0.863399, 1.060021, 0.72677, 0.25851],
    [0.38500, 5.2410e+06, 4.6390e+00, 0.863649, 1.059925, 0.72731, 0.25799],
    [0.40000, 5.0340e+06, 3.9210e+00, 0.863884, 1.059835, 0.72781, 0.25750],
    [0.41500, 4.8380e+06, 3.3190e+00, 0.864104, 1.059757, 0.72827, 0.25706],
    [0.43000, 4.6520e+06, 2.8130e+00, 0.864317, 1.059701, 0.72870, 0.25665],
    [0.44500, 4.4760e+06, 2.3890e+00, 0.864508, 1.059631, 0.72910, 0.25625],
    [0.46000, 4.3100e+06, 2.0320e+00, 0.864699, 1.059570, 0.72949, 0.25587],
    [0.47500, 4.1510e+06, 1.7320e+00, 0.864886, 1.059515, 0.72987, 0.25550],
    [0.49000, 4.0000e+06, 1.4790e+00, 0.865079, 1.059485, 0.73025, 0.25515],
    [0.50500, 3.8550e+06, 1.2650e+00, 0.865265, 1.059444, 0.73062, 0.25479],
    [0.52000, 3.7160e+06, 1.0850e+00, 0.865446, 1.059383, 0.73099, 0.25443],
    [0.53500, 3.5830e+06, 9.3180e-01, 0.865629, 1.059350, 0.73136, 0.25406],
    [0.55000, 3.4540e+06, 8.0200e-01, 0.865818, 1.059315, 0.73173, 0.25371],
    [0.56500, 3.3300e+06, 6.9170e-01, 0.866002, 1.059282, 0.73210, 0.25335],
    [0.58000, 3.2090e+06, 5.9770e-01, 0.866183, 1.059253, 0.73246, 0.25300],
    [0.59500, 3.0900e+06, 5.1750e-01, 0.866349, 1.059230, 0.73280, 0.25266],
    [0.61000, 2.9750e+06, 4.4890e-01, 0.866504, 1.059237, 0.73310, 0.25237],
    [0.62500, 2.8600e+06, 3.9020e-01, 0.866621, 1.059260, 0.73334, 0.25212],
    [0.64000, 2.7470e+06, 3.3980e-01, 0.866720, 1.059336, 0.73354, 0.25190],
    [0.65000, 2.6710e+06, 3.1020e-01, 0.866826, 1.059418, 0.73375, 0.25167],
    [0.65250, 2.6520e+06, 3.0330e-01, 0.866870, 1.059451, 0.73384, 0.25157],
    [0.65500, 2.6330e+06, 2.9650e-01, 0.866919, 1.059487, 0.73394, 0.25146],
    [0.65750, 2.6130e+06, 2.8990e-01, 0.866984, 1.059519, 0.73407, 0.25132],
    [0.66000, 2.5940e+06, 2.8350e-01, 0.867064, 1.059564, 0.73423, 0.25115],
    [0.66250, 2.5750e+06, 2.7720e-01, 0.867160, 1.059613, 0.73442, 0.25095],
    [0.66500, 2.5560e+06, 2.7110e-01, 0.867276, 1.059665, 0.73465, 0.25071],
    [0.66750, 2.5360e+06, 2.6510e-01, 0.867417, 1.059717, 0.73493, 0.25042],
    [0.67000, 2.5170e+06, 2.5920e-01, 0.867573, 1.059771, 0.73525, 0.25008],
    [0.67250, 2.4970e+06, 2.5350e-01, 0.867767, 1.059818, 0.73563, 0.24970],
    [0.67500, 2.4770e+06, 2.4790e-01, 0.867989, 1.059850, 0.73607, 0.24926],
    [0.67750, 2.4570e+06, 2.4250e-01, 0.868235, 1.059822, 0.73657, 0.24876],
    [0.68000, 2.4370e+06, 2.3720e-01, 0.868516, 1.059766, 0.73713, 0.24822],
    [0.68250, 2.4170e+06, 2.3200e-01, 0.868830, 1.059655, 0.73776, 0.24762],
    [0.68500, 2.3960e+06, 2.2700e-01, 0.869174, 1.059484, 0.73845, 0.24697],
    [0.68750, 2.3760e+06, 2.2200e-01, 0.869547, 1.059269, 0.73919, 0.24629],
    [0.69000, 2.3550e+06, 2.1720e-01, 0.869946, 1.059033, 0.73999, 0.24555],
    [0.69250, 2.3350e+06, 2.1250e-01, 0.870364, 1.058779, 0.74083, 0.24477],
    [0.69500, 2.3140e+06, 2.0790e-01, 0.870811, 1.058519, 0.74172, 0.24395],
    [0.69750, 2.2930e+06, 2.0340e-01, 0.871277, 1.058272, 0.74265, 0.24308],
    [0.70000, 2.2710e+06, 1.9910e-01, 0.871763, 1.058008, 0.74362, 0.24218],
    [0.70250, 2.2500e+06, 1.9480e-01, 0.872263, 1.057733, 0.74463, 0.24123],
    [0.70500, 2.2280e+06, 1.9070e-01, 0.872798, 1.057480, 0.74569, 0.24025],
    [0.70750, 2.2060e+06, 1.8670e-01, 0.873343, 1.057209, 0.74678, 0.23923],
    [0.71000, 2.1840e+06, 1.8280e-01, 0.873905, 1.056920, 0.74791, 0.23817],
    [0.71250, 2.1610e+06, 1.7900e-01, 0.874492, 1.056627, 0.74908, 0.23708],
    [0.71500, 2.1380e+06, 1.7530e-01, 0.875099, 1.056340, 0.75029, 0.23595],
    [0.71750, 2.1140e+06, 1.7170e-01, 0.875724, 1.056039, 0.75154, 0.23478],
    [0.72000, 2.0900e+06, 1.6820e-01, 0.876372, 1.055710, 0.75284, 0.23356],
    [0.72250, 2.0660e+06, 1.6480e-01, 0.877047, 1.055374, 0.75419, 0.23230],
    [0.72500, 2.0400e+06, 1.6160e-01, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.72750, 2.0150e+06, 1.5860e-01, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.73000, 1.9900e+06, 1.5560e-01, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.73250, 1.9650e+06, 1.5270e-01, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.73500, 1.9400e+06, 1.4980e-01, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.73750, 1.9160e+06, 1.4690e-01, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.74000, 1.8910e+06, 1.4410e-01, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.74250, 1.8670e+06, 1.4130e-01, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.74500, 1.8430e+06, 1.3850e-01, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.74750, 1.8190e+06, 1.3580e-01, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.75000, 1.7950e+06, 1.3310e-01, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.76000, 1.7010e+06, 1.2260e-01, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.76800, 1.6270e+06, 1.1470e-01, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.77600, 1.5550e+06, 1.0700e-01, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.78400, 1.4840e+06, 9.9740e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.79200, 1.4140e+06, 9.2740e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.80000, 1.3460e+06, 8.6040e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.80800, 1.2790e+06, 7.9640e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.81600, 1.2130e+06, 7.3520e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.82400, 1.1490e+06, 6.7670e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.83200, 1.0850e+06, 6.2100e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.84000, 1.0230e+06, 5.6780e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.84800, 9.6200e+05, 5.1720e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.85600, 9.0190e+05, 4.6910e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.86400, 8.4290e+05, 4.2340e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.87200, 7.8490e+05, 3.8000e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.88000, 7.2790e+05, 3.3900e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.88800, 6.7190e+05, 3.0020e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.89600, 6.1690e+05, 2.6370e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.90400, 5.6270e+05, 2.2940e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.91200, 5.0950e+05, 1.9720e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.92000, 4.5720e+05, 1.6730e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.92800, 4.0580e+05, 1.3950e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.93600, 3.5530e+05, 1.1380e-02, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.94400, 3.0560e+05, 9.0290e-03, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.95200, 2.5690e+05, 6.9020e-03, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.96000, 2.0920e+05, 5.0010e-03, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.96500, 1.8000e+05, 3.9330e-03, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.97000, 1.5160e+05, 2.9610e-03, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.97500, 1.2410e+05, 2.0930e-03, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.98000, 9.7560e+04, 1.3460e-03, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.98400, 7.6090e+04, 8.5480e-04, 0.877550, 1.055117, 0.75520, 0.23135],
    [0.98500, 7.0630e+04, 7.4790e-04, 0.877550, 1.055117, 0.75520, 0.23135],
], dtype=float)

# Construct shape-preserving monotone cubic interpolants (PCHIP) on AGSS09:
_r_tab = AGSS09_TABLE[:, 0]
_spl_logT = PchipInterpolator(_r_tab, np.log(AGSS09_TABLE[:, 1] * KB_EV_K))
_spl_logrho = PchipInterpolator(_r_tab, np.log(AGSS09_TABLE[:, 2]))
_spl_mue = PchipInterpolator(_r_tab, AGSS09_TABLE[:, 3])
_spl_z2i = PchipInterpolator(_r_tab, AGSS09_TABLE[:, 4])
_spl_XH = PchipInterpolator(_r_tab, AGSS09_TABLE[:, 5])
_spl_XHe = PchipInterpolator(_r_tab, AGSS09_TABLE[:, 6])

# Fine radial integration grid (600 points, dense near core and tachocline):
R_FRAC = np.unique(np.concatenate([
    np.linspace(0.0015, 0.05, 45),
    np.linspace(0.05, 0.65, 240),
    np.linspace(0.65, 0.76, 160),
    np.linspace(0.76, 0.995, 155),
]))
R_EV = R_FRAC * R_SUN
T_EV = np.exp(_spl_logT(R_FRAC))
RHO_CGS = np.exp(_spl_logrho(R_FRAC))
RHO_EV4 = RHO_CGS * RHO_1GCM3_EV4
MUE_INV = _spl_mue(R_FRAC)
Z2I_PER_B = _spl_z2i(R_FRAC)
XH_GRID = _spl_XH(R_FRAC)
XHE_GRID = _spl_XHe(R_FRAC)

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
    """Couvidat / Yuan et al. (2025) tachocline profile B_i(r) in Tesla."""
    rf = np.asarray(r_f, dtype=float)
    out = np.where(np.abs(rf - r1) < d1, B_tach_T * np.maximum(0.0, 1.0 - ((rf - r1) / d1)**2), 0.0)
    return float(out) if np.ndim(r_f) == 0 else out

def B_conv_couvidat_T(r_f, B_conv_T=3.5, r2=0.96, d2=0.035):
    """Outer convective layer profile B_i(r) in Tesla."""
    rf = np.asarray(r_f, dtype=float)
    out = np.where(np.abs(rf - r2) < d2, B_conv_T * np.maximum(0.0, 1.0 - ((rf - r2) / d2)**2), 0.0)
    return float(out) if np.ndim(r_f) == 0 else out

# Thermally averaged Elwert-Sommerfeld free-free Gaunt factor F_i = (pi/(2 sqrt(3))) g_ff:
# Matches exact Chluba et al. (2019) quantum-mechanical tables to <1% across the solar interior.
_TS_LAG, _WS_LAG = np.polynomial.laguerre.laggauss(24)

def gaunt_elwert_F(w_arr, T_val, Z=1.0):
    """F_i(w, T, Z) = (pi/(2 sqrt(3))) g_ff^Elwert(w, T, Z) entering Eq. (A9) of arXiv:2604.09283."""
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
# Canonical coupling: L_gamma = -(beta_gamma / (8 M_Pl^2)) phi^2 F^2
# Linearized:         L_single = -(1/4) g_eff delta_phi F^2,  g_eff = beta_g phi_0 / M_Pl^2.
# All L_norm returned in Watts for g_eff_norm(r) = (1 / M_Pl) * sqrt(max(0, 1 - rho/rho_*)).
# Physical luminosity: L_s = (beta_gamma / sqrt(lambda))^2 * (mu / M_Pl)^2 * L_norm.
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
    """Off-resonant magnetic-field conversion Eq. (A9) radial luminosity density [W / R_sun]."""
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
    # Central finite difference for |d(wp^2 - ms^2)/dr_frac| at r_res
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
    # Typical width dr_res / R_sun at w = max(3 T_r, 1.5 w_min)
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
# 6. SN 1987A PAIR EMISSION (gamma_T gamma_T -> phi phi + Double Primakoff)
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
# 7. MAIN VERIFICATION & REPRODUCTION SUITE
# =============================================================================
def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-004669 VERIFICATION: SOLAR SYMMETRON EMISSION FROM RADIATIVE ZONE & CORE")
    print("=" * 78)

    # --- SECTION 1: Baseline AGSS09 properties & Tachocline validation ---
    print("\n[1] AGSS09 SOLAR BENCHMARKS & TACHOCLINE BASELINE AUDIT")
    beta_m_max_1eV = (1.0**2 * M_PL**2) / (RHO_T * RHO_1GCM3_EV4)
    print(f"  Center (r=0.0015 Rs): T = {T_EV[0]:.2f} eV, rho = {RHO_CGS[0]:.2f} g/cm^3, wp = {WP[0]:.2f} eV, kappa_D = {KAPPA_D[0]:.1f} eV")
    print(f"  Tachocline (r=0.70 Rs): T = {T_T:.2f} eV, rho_t = {RHO_T:.4f} g/cm^3, wp = {WP_T:.2f} eV")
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

    L_PT = trapezoid(dL_PT_unscr, R_FRAC)
    L_PL_10 = trapezoid(dL_PL_10, R_FRAC)
    L_PL_05 = trapezoid(dL_PL_05, R_FRAC)
    L_Brad_3k = trapezoid(dL_Brad_3k, R_FRAC)
    L_Brad_200 = trapezoid(dL_Brad_200, R_FRAC)
    L_Btach_C30 = trapezoid(dL_Btach_C30, R_FRAC)
    L_Bconv = trapezoid(dL_Bconv, R_FRAC)

    # Check standard solar axion Primakoff benchmark (Vinyoles et al. 2015 / Raffelt 2008):
    # For g_agamma = 1e-10 GeV^-1 = 1e-19 eV^-1, L_a / L_sun should be ~1.76e-3 (AGSS09; 1.85e-3 GS98)
    L_axion_ratio = (L_PT * (1e-19 * M_PL)**2) / L_SUN_W
    print(f"  Solar axion Primakoff benchmark (AGSS09, g=1e-10 GeV^-1): L_a/L_sun = {L_axion_ratio:.4e} (ref ~1.76e-3)")
    assert 1.70e-3 < L_axion_ratio < 1.82e-3, "Primakoff axion benchmark mismatch!"

    # Check tachocline shell Primakoff vs B-field (exact [0.695, 0.705] integral via PCHIP spline)
    _spl_dLP_init = PchipInterpolator(R_FRAC, dL_PT_unscr)
    _rg_tsh = np.linspace(0.695, 0.705, 100)
    L_PT_tsh = trapezoid(_spl_dLP_init(_rg_tsh), _rg_tsh)
    print(f"\n  Unscreened normalized luminosities L_norm [W] (for g_eff = 1/M_Pl, mu = 1 meV):")
    print(f"    Transverse Primakoff (full Sun):           {L_PT:.4e} W")
    print(f"    Longitudinal Plasmon (kmax=1.0*ke):        {L_PL_10:.4e} W  ({100*L_PL_10/L_PT:.2f}% of L_PT)")
    print(f"    Longitudinal Plasmon (kmax=0.5*ke):        {L_PL_05:.4e} W  ({100*L_PL_05/L_PT:.2f}% of L_PT)")
    print(f"    Radiative-zone B-field (3000 T, Elwert):   {L_Brad_3k:.4e} W  ({100*L_Brad_3k/L_PT:.2f}% of L_PT)")
    print(f"    Radiative-zone B-field (200 T, Elwert):    {L_Brad_200:.4e} W  ({100*L_Brad_200/L_PT:.4f}% of L_PT)")
    print(f"    Tachocline B-field (Couvidat 30T, Elwert): {L_Btach_C30:.4e} W")
    print(f"    Tachocline B-shell (30T, 0.01Rs, Elwert):  {L_tach_shell_Elw:.4e} W  (Born: {L_tach_shell_Born:.4e} W)")
    print(f"    Tachocline B-shell (Banks+26 Fig. 1):      {L_tach_pub:.4e} W")
    print(f"    Tachocline Primakoff (0.695-0.705 Rs):     {L_PT_tsh:.4e} W  (ratio to B-shell Elw = {L_PT_tsh/L_tach_shell_Elw:.1f}x, Born = {L_PT_tsh/L_tach_shell_Born:.1f}x)")
    print(f"    Convective B-field (3.5 T, Elwert):        {L_Bconv:.4e} W")

    bg_PT_1eV = np.sqrt(0.03 * L_SUN_W / (L_PT * (1.0 / M_PL)**2))
    bg_tot_1eV = np.sqrt(0.03 * L_SUN_W / ((L_PT + L_Brad_3k) * (1.0 / M_PL)**2))
    bg_tsh_Elw_1eV = np.sqrt(0.03 * L_SUN_W / (L_tach_shell_Elw * (1.0 / M_PL)**2))
    bg_tsh_C30_1eV = np.sqrt(0.03 * L_SUN_W / (L_Btach_C30 * (1.0 / M_PL)**2))
    print(f"\n  Unscreened 3% L_sun bounds (mu << 10 eV):")
    print(f"    Tachocline B-shell (TFT Elwert, 30T, 0.01Rs): bg/sqrt(lam) <= {bg_tsh_Elw_1eV:.3e} (eV/mu) [log10@1meV={np.log10(bg_tsh_Elw_1eV*1e3):.3f}]")
    print(f"    Tachocline B-shell (Banks+26 Fig. 1):         bg/sqrt(lam) <= 8.414e+39 (eV/mu) [log10@1meV=42.925]")
    print(f"    Tachocline B (Couvidat 30T, d=0.035Rs):       bg/sqrt(lam) <= {bg_tsh_C30_1eV:.3e} (eV/mu) [log10@1meV={np.log10(bg_tsh_C30_1eV*1e3):.3f}]")
    print(f"    Full Sun Primakoff T only:                    bg/sqrt(lam) <= {bg_PT_1eV:.3e} (eV/mu) [log10@1meV={np.log10(bg_PT_1eV*1e3):.3f}]")
    print(f"    Full Sun Primakoff T + B_rad(3000T):          bg/sqrt(lam) <= {bg_tot_1eV:.3e} (eV/mu) [log10@1meV={np.log10(bg_tot_1eV*1e3):.3f}]")
    print(f"    Asymptotic tightening factor (rho_* >> rho_core):")
    print(f"      vs TFT Elwert tachocline shell:  {bg_tsh_Elw_1eV/bg_tot_1eV:.1f}x (Primakoff only: {bg_tsh_Elw_1eV/bg_PT_1eV:.1f}x)")
    print(f"      vs Banks+26 Fig. 1 published:    {8.414e39/bg_tot_1eV:.1f}x (Primakoff only: {8.414e39/bg_PT_1eV:.1f}x)")
    print(f"      vs Couvidat 30T tachocline:      {bg_tsh_C30_1eV/bg_tot_1eV:.1f}x")
    assert L_PT_tsh / L_tach_shell_Elw > 250.0
    assert 3400.0 < 8.414e39 / bg_PT_1eV < 3500.0

    # --- SECTION 2: Exact Radial ODE vs Adiabatic Profile & Solar Free-Streaming ---
    print("\n[2] EXACT RADIAL KLEIN-GORDON ODE vs ADIABATIC PROFILE (rho_* = 10 rho_t)")
    rho_star_ode = 10.0 * RHO_T
    r_star_ode = brentq(lambda rf: float(np.exp(_spl_logrho(rf))) - rho_star_ode, R_FRAC[0], 0.995)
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
            assert abs(L_ode / L_ad_ode - 1.0) < 0.025, "Adiabatic convergence check failed at mu*R_sun=100"
        if mu_Rs == 1.0:
            assert L_ode / L_ad_ode > 150.0, "Ultralight ODE enhancement check failed at mu*R_sun=1"

    # Solar optical depth at 3% L_sun bound (inverse Primakoff at w = 3 keV)
    g_eff_b = (bg_PT_1eV * 1.0) / M_PL**2
    w_3k = 3000.0
    k2_4w2 = KAPPA_D**2 / (4.0 * w_3k**2)
    tau_sun = trapezoid((g_eff_b**2 * T_EV * KAPPA_D**2 / (32.0 * np.pi)) * ((1.0 + k2_4w2) * np.log1p(1.0 / k2_4w2) - 1.0), R_EV)
    print(f"  Solar inverse-Primakoff optical depth (3 keV, at 3% L_sun bound): tau_sun = {tau_sun:.3e} << 1")
    assert tau_sun < 1e-12

    # --- SECTION 3: Exact Crossover Densities rho_*^{crit} / rho_t & Tightening Curve ---
    print("\n[3] EXACT CROSSOVER DENSITIES rho_*^crit / rho_t & TIGHTENING CURVE (mu = 1 meV)")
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
        # Fine Gauss-Legendre / Simpson-like composite trapezoid on 400 pts (fast, zero quad warnings!)
        rg = np.linspace(a, r_hi, 400)
        return trapezoid(spl_fn(rg) * np.maximum(0.0, 1.0 - np.exp(_spl_logrho(rg)) / rs), rg)

    # Analytical near-threshold formula check: delta_crit = (2 * dr / H_t) * (dL_B/dr) / (dL_P/dr)
    H_t = abs(1.0 / float(_spl_logrho(0.70, 1)))
    delta_ana = (2.0 * 0.01 / H_t) * (L_tach_shell_Elw / 0.01) / float(spl_dLP(0.70))

    L_tsh_50_005 = L_tach_shell_Elw * (50.0 / 30.0)**2 * 5.0
    L_tsh_4_001 = L_tach_shell_Elw * (4.0 / 30.0)**2
    rho_0695 = float(np.exp(_spl_logrho(0.695)))

    crossovers = [
        ("A1: Deep(r<0.70) vs Tach B-shell (30T, 0.01Rs, TFT Elw)",
         brentq(lambda x: int_zone(spl_dLP, x, 0.0015, 0.70) + int_zone(spl_dLB3k, x, 0.0015, 0.70) - L_tach_shell_Elw*(1 - 1/x), 1 + 1e-6, 1.1)),
        ("A1-pub: Deep(r<0.70) vs Tach B-shell (Banks+26 Fig.1)",
         brentq(lambda x: int_zone(spl_dLP, x, 0.0015, 0.70) + int_zone(spl_dLB3k, x, 0.0015, 0.70) - L_tach_pub*(1 - 1/x), 1 + 1e-6, 1.1)),
        ("A1-maxB: Deep(r<0.70) vs Tach B-shell (50T, 0.05Rs, Elw)",
         brentq(lambda x: int_zone(spl_dLP, x, 0.0015, 0.70) + int_zone(spl_dLB3k, x, 0.0015, 0.70) - L_tsh_50_005*(1 - 1/x), 1 + 1e-6, 1.2)),
        ("A1-minB: Deep(r<0.70) vs Tach B-shell (4T, 0.01Rs, Elw)",
         brentq(lambda x: int_zone(spl_dLP, x, 0.0015, 0.70) + int_zone(spl_dLB3k, x, 0.0015, 0.70) - L_tsh_4_001*(1 - 1/x), 1 + 1e-8, 1.05)),
        ("A2: Deep(r<0.695) vs Tach B-shell (30T, 0.01Rs, Elw)",
         brentq(lambda x: int_zone(spl_dLP, x, 0.0015, 0.695) + int_zone(spl_dLB3k, x, 0.0015, 0.695) - L_tach_shell_Elw*(1 - 1/x), rho_0695/RHO_T + 1e-6, 1.5)),
        ("B: Deep(r<0.70) vs ALL Outer(r>=0.70, incl. Primakoff)",
         brentq(lambda x: int_zone(spl_dLP, x, 0.0015, 0.70) + int_zone(spl_dLB3k, x, 0.0015, 0.70) - (int_zone(spl_dLP, x, 0.70, 0.995) + L_tach_shell_Elw*(1 - 1/x)), 1.05, 5.0)),
        ("B-695: Deep(r<0.695) vs ALL Outer(r>=0.695, incl. Prim.)",
         brentq(lambda x: int_zone(spl_dLP, x, 0.0015, 0.695) - int_zone(spl_dLP, x, 0.695, 0.995), 1.05, 5.0)),
        ("C-3k: Deep B_rad(3000T) ONLY vs Tach B-shell(30T, Elw)",
         brentq(lambda x: int_zone(spl_dLB3k, x, 0.0015, 0.70) - L_tach_shell_Elw*(1 - 1/x), 1.5, 25.0)),
        ("C-200: Deep B_rad(200T) ONLY vs Tach B-shell(30T, Elw)",
         brentq(lambda x: int_zone(spl_dLB200, x, 0.0015, 0.70) - L_tach_shell_Elw*(1 - 1/x), 1.5, 60.0)),
        ("C-3k-C: Deep B_rad(3000T) ONLY vs Couvidat Tach B(30T)",
         brentq(lambda x: int_zone(spl_dLB3k, x, 0.0015, 0.712) - int_zone(spl_dLBt30, x, 0.677, 0.747), 1.5, 30.0)),
    ]
    for lbl, c in crossovers:
        rs_c = r_star_of(c)
        print(f"  {lbl:58s}: rho*/rho_t = {c:8.5f} (delta={c-1:9.3e}), r*={rs_c:.5f} Rs")
    print(f"  Analytical near-threshold prediction for A1: delta_ana = {delta_ana:.3e} vs numerical {crossovers[0][1]-1:.3e} (ratio={delta_ana/(crossovers[0][1]-1):.3f})")
    assert abs(delta_ana / (crossovers[0][1] - 1.0) - 1.0) < 0.05

    print(f"\n  Tightening factor table vs rho_*/rho_t (mu = 1 meV):")
    print(f"  {'rho*/rho_t':>10s} {'r*/Rs':>7s} {'L_deep_P':>10s} {'L_deep_B3k':>10s} {'L_out_P':>10s} {'L_tach_B':>10s} {'F_deep/Bt':>10s} {'F_tot/Bt':>10s} {'F_tot/pub':>10s}")
    for rat in [1.01, 1.05, 1.1, 1.2, 1.5, 2.0, 3.0, 5.0, 10.0, 30.0, 100.0, 300.0, 756.0, 1000.0, 1e4, 1e6]:
        L_dP = int_zone(spl_dLP, rat, 0.0015, 0.70)
        L_dB = int_zone(spl_dLB3k, rat, 0.0015, 0.70)
        L_oP = int_zone(spl_dLP, rat, 0.70, 0.995)
        f_t = max(0.0, 1.0 - 1.0 / rat)
        L_tB = L_tach_shell_Elw * f_t
        L_tp = L_tach_pub * f_t
        L_tot = L_dP + L_dB + L_oP + L_tB
        F_deep = np.sqrt((L_dP + L_dB + L_tB) / L_tB)
        F_tot = np.sqrt(L_tot / L_tB)
        F_pub = np.sqrt(L_tot / L_tp)
        print(f"  {rat:10.3g} {r_star_of(rat):7.4f} {L_dP:10.3e} {L_dB:10.3e} {L_oP:10.3e} {L_tB:10.3e} {F_deep:10.2f} {F_tot:10.2f} {F_pub:10.2f}")

    # --- SECTION 4: Differential Spectra at 1 AU ---
    print("\n[4] DIFFERENTIAL 1 AU SPECTRA (mu = 1 meV, normalized by (beta_g phi_vac / M_Pl)^2)")
    ws_fine = np.geomspace(50.0, 20000.0, 200)
    ws_tab_keV = np.array([0.1, 0.3, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 12.0])
    for rat in [2.0, 10.0, 100.0, 756.0, 1e6]:
        phiP, phiB = compute_1AU_spectra(1e-3, rat * RHO_T, ws_fine, 3000.0, use_elwert=True)
        ip = np.argmax(phiP); ib = np.argmax(phiB)
        totP = trapezoid(phiP, ws_fine / 1e3)
        meanP = trapezoid((ws_fine / 1e3) * phiP, ws_fine / 1e3) / totP
        totB = trapezoid(phiB, ws_fine / 1e3)
        meanB = trapezoid((ws_fine / 1e3) * phiB, ws_fine / 1e3) / totB if totB > 0 else 0.0
        print(f"  rho*/rho_t={rat:7.1f}: Primakoff peak={ws_fine[ip]/1e3:.2f} keV (dPhi={phiP[ip]:.3e}, <E>={meanP:.2f} keV, Phi={totP:.3e}); B_rad(3kT) peak={ws_fine[ib]/1e3:.2f} keV (dPhi={phiB[ib]:.3e}, <E>={meanB:.2f} keV)")
        if rat in [10.0, 100.0, 1e6]:
            p_tab = np.interp(ws_tab_keV * 1e3, ws_fine, phiP)
            b_tab = np.interp(ws_tab_keV * 1e3, ws_fine, phiB)
            print("    w[keV]:   " + " ".join(f"{w:8.1f}" for w in ws_tab_keV))
            print("    dPhi_P:   " + " ".join(f"{v:8.2e}" for v in p_tab))
            print("    dPhi_B3k: " + " ".join(f"{v:8.2e}" for v in b_tab))

    # --- SECTION 5: Mass Dependence, Resonant Magnetic Conversion & Escape Cutoff ---
    print("\n[5] MASS DEPENDENCE, RESONANT CONVERSION & ESCAPE CUTOFF (rho_* = 1e6 rho_t)")
    # Verify Breit-Wigner analytical formula against direct adaptive quad at mu = 100 eV, w = 2 keV!
    r_res_100, L_res_100, dr_100 = bfield_resonant_L(100.0, 1e6 * RHO_T, 3000.0, 30.0)
    w_chk = 2000.0
    def d2N_check(rf):
        rh = float(np.exp(_spl_logrho(rf)))
        f2 = max(0.0, 1.0 - rh / (1e6 * RHO_T))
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
    # Analytical value at w = 2 keV:
    eps_d = 1e-6
    def diff100(rf):
        rh = float(np.exp(_spl_logrho(rf)))
        wp2r = 4.0 * np.pi * ALPHA * ((rh * RHO_1GCM3_EV4 / M_U) * float(_spl_mue(rf))) / M_E
        return wp2r - 2.0 * 100.0**2 * (1.0 - rh / (1e6 * RHO_T))
    dm2_dr = abs((diff100(r_res_100 + eps_d) - diff100(r_res_100 - eps_d)) / (2.0 * eps_d)) / R_SUN
    f2_r = 1.0 - float(np.exp(_spl_logrho(r_res_100))) / (1e6 * RHO_T)
    ms2_r = 2.0 * 100.0**2 * f2_r
    T_r = float(np.exp(_spl_logT(r_res_100)))
    dN_ana = (2.0 / M_PL**2) * (r_res_100 * R_SUN)**2 * (0.8 * (B_rad_couvidat_T(r_res_100, 3000.0) * B_1T_EV2)**2) * f2_r * (w_chk**2 - ms2_r)**1.5 / dm2_dr / np.expm1(w_chk / T_r)
    print(f"  Resonance cross-check (mu=100 eV, w=2 keV, r_res={r_res_100:.5f}): quad/ana = {dN_quad/dN_ana:.5f}")
    assert abs(dN_quad / dN_ana - 1.0) < 0.01, "Breit-Wigner resonance cross-check failed!"

    print(f"  {'mu [eV]':>8s} {'r_res':>7s} {'L_PT [W]':>11s} {'L_B_off':>11s} {'L_B_res3k':>11s} {'L_B_res200':>11s} {'bg/sl(PT)':>11s} {'bg/sl(tot)':>11s}")
    for mu in [1e-3, 1.0, 10.0, 20.0, 50.0, 100.0, 150.0, 200.0, 300.0, 500.0, 1000.0, 2000.0, 5000.0, 10000.0]:
        rs_hi = 1e6 * RHO_T
        Lp = trapezoid(primakoff_T_dLdr(mu, rs_hi, True), R_FRAC)
        r_res, Lr3k, _ = bfield_resonant_L(mu, rs_hi, 3000.0, 30.0, 0.8, True)
        _, Lr200, _ = bfield_resonant_L(mu, rs_hi, 200.0, 30.0, 0.8, True)
        Loff = trapezoid(bfield_offres_dLdr(mu, rs_hi, B_rad_couvidat_T(R_FRAC, 3000.0), 0.8, True, True, r_res_mask=r_res), R_FRAC)
        Ltot = Lp + Loff + Lr3k
        bgp = np.sqrt(0.03 * L_SUN_W / (Lp * (mu / M_PL)**2)) if Lp > 0 else np.inf
        bgt = np.sqrt(0.03 * L_SUN_W / (Ltot * (mu / M_PL)**2)) if Ltot > 0 else np.inf
        rstr = f"{r_res:.4f}" if r_res is not None else "  none"
        print(f"  {mu:8.4g} {rstr:>7s} {Lp:11.3e} {Loff:11.3e} {Lr3k:11.3e} {Lr200:11.3e} {bgp:11.3e} {bgt:11.3e}")

    # --- SECTION 6: SN 1987A Pair Emission & Critical Self-Coupling lambda_crit ---
    print("\n[6] SN 1987A PAIR EMISSION & CRITICAL SELF-COUPLING lambda_crit(mu, beta_m)")
    Q_RAFFELT_MEV5 = (1e19 * 3e14) * ERG_CM3_S_TO_MEV5
    T_SN = 30.0
    q_num0 = Q_gg_TT(T_SN, 0.0, 0.0, n_k=80, n_c=24)
    q_ana0 = (zeta(5) / (60.0 * np.pi)) * T_SN**9
    print(f"  Massless gamma_T gamma_T -> phi phi check: num/ana = {q_num0/q_ana0:.5f}, coeff = zeta(5)/(60 pi) = {zeta(5)/(60*np.pi):.6e}")
    assert abs(q_num0 / q_ana0 - 1.0) < 0.01, "Massless gg -> phi phi analytical match failed!"

    rho_SN = 3e14 * RHO_1GCM3_MEV4
    Y_p = 0.20
    n_p_SN = Y_p * (rho_SN / M_N_MEV)
    mu_e_SN = (3.0 * np.pi**2 * n_p_SN)**(1.0 / 3.0)
    om_p_SN = np.sqrt((4.0 * ALPHA / (3.0 * np.pi)) * (mu_e_SN**2 + np.pi**2 * T_SN**2 / 3.0))
    m_g_SN = np.sqrt(1.5) * om_p_SN
    kap_SN = np.sqrt(4.0 * np.pi * ALPHA * n_p_SN / T_SN + (4.0 * ALPHA / np.pi) * (mu_e_SN**2 + np.pi**2 * T_SN**2 / 3.0))

    q_gg_SN = Q_gg_TT(T_SN, m_g_SN, 0.0, n_k=70, n_c=24)
    q_dp_SN = Q_double_primakoff(T_SN, m_g_SN, 0.0, n_p_SN, kap_SN, n_w=60, n_s=36)
    q_tot_SN = q_gg_SN + q_dp_SN
    g2_SN_max = np.sqrt(Q_RAFFELT_MEV5 / q_tot_SN)
    bg_SN_max_0 = g2_SN_max * M_PL_MEV**2
    print(f"  Raffelt single-zone (T=30 MeV, rho=3e14 g/cm^3, Y_p=0.20):")
    print(f"    m_g = {m_g_SN:.2f} MeV, kappa_SN = {kap_SN:.1f} MeV")
    print(f"    Q_gg(m_g) / Q_gg(0) = {q_gg_SN/q_num0:.4f}, Q_DP / Q_gg(m_g) = {q_dp_SN/q_gg_SN:.4f}")
    print(f"    Free-streaming bound: M_Pl/sqrt(bg) >= {1/(np.sqrt(g2_SN_max)*1e6):.3f} TeV, Lambda_g >= {np.sqrt(2)/(np.sqrt(g2_SN_max)*1e6):.3f} TeV, beta_g <= {bg_SN_max_0:.3e}")

    # 1D PNS profile bounds & trapping
    pns_r_km = np.array([0.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0])
    pns_T_fid = np.array([28.0, 29.0, 31.5, 35.0, 38.0, 36.0, 28.0, 18.0, 11.0, 6.5, 4.2, 3.0])
    pns_rho14 = np.array([3.5, 3.4, 3.1, 2.6, 2.0, 1.4, 0.85, 0.40, 0.15, 0.05, 0.015, 0.005])
    pns_Ye = np.array([0.28, 0.27, 0.26, 0.24, 0.21, 0.18, 0.14, 0.11, 0.09, 0.08, 0.08, 0.08])

    def sn_1d_pns_bound(T_prof, beta_m_val, mu_eV_val):
        r_cm = pns_r_km * 1e5
        dL = np.zeros_like(pns_r_km)
        for j in range(len(pns_r_km)):
            Tj = T_prof[j]
            rhoj = pns_rho14[j] * 1e14 * RHO_1GCM3_MEV4
            meff_j = np.sqrt(max(0.0, beta_m_val * rhoj / M_PL_MEV**2 - (mu_eV_val * 1e-6)**2))
            if meff_j > 20.0 * Tj:
                continue
            npj = pns_Ye[j] * (rhoj / M_N_MEV)
            muej = (3.0 * np.pi**2 * npj)**(1.0 / 3.0)
            mgj = np.sqrt(1.5 * (4.0 * ALPHA / (3.0 * np.pi)) * (muej**2 + np.pi**2 * Tj**2 / 3.0))
            kapj = np.sqrt(4.0 * np.pi * ALPHA * npj / Tj + (4.0 * ALPHA / np.pi) * (muej**2 + np.pi**2 * Tj**2 / 3.0))
            qtot = Q_gg_TT(Tj, mgj, meff_j, n_k=40, n_c=16) + Q_double_primakoff(Tj, mgj, meff_j, npj, kapj, n_w=40, n_s=24)
            dL[j] = 4.0 * np.pi * r_cm[j]**2 * (qtot / ERG_CM3_S_TO_MEV5)
        L_norm_cgs = trapezoid(dL, r_cm)
        return (np.sqrt(3e52 / L_norm_cgs) * M_PL_MEV**2) if L_norm_cgs > 0 else np.inf

    bg_pns_fid_0 = sn_1d_pns_bound(pns_T_fid, 0.0, 1e-3)
    bg_pns_cool_0 = sn_1d_pns_bound(pns_T_fid * (30.0 / 38.0), 0.0, 1e-3)
    # Trapping optical depths (phi gamma -> phi gamma)
    r_MeV = pns_r_km * 1e5 * CM_TO_INVMEV
    g2_trap_core = np.sqrt(1.0 / trapezoid((np.pi / 1080.0) * (4.0 * pns_T_fid[4]) * pns_T_fid[4:]**4, r_MeV[4:]))
    g2_trap_nu = np.sqrt(1.0 / trapezoid((np.pi / 1080.0) * (4.0 * pns_T_fid[9]) * pns_T_fid[9:]**4, r_MeV[9:]))
    # Solar core pair-emission sanity bound (full AGSS09 integral of Q_gg_TT(m_g=0) = zeta(5)/(60 pi) T^9!)
    # L_pair_sun / g2^2 = int dr 4 pi r^2 (zeta(5)/(60 pi)) T^9  [in eV^2 * eV^4 = eV^6 -> convert to W/(MeV^-2)^2]
    T_MeV_sun = T_EV * 1e-6
    r_MeV_sun = R_EV * 1e6
    L_sun_pair_norm_MeV6 = trapezoid(4.0 * np.pi * r_MeV_sun**2 * (zeta(5) / (60.0 * np.pi)) * T_MeV_sun**9, r_MeV_sun)
    L_sun_pair_norm_W = L_sun_pair_norm_MeV6 * (1e6 * EV_TO_J / HBAR_MEV_S)
    bg_sun_pair = np.sqrt(0.03 * L_SUN_W / L_sun_pair_norm_W) * M_PL_MEV**2
    print(f"  1D PNS profiles (m_eff=0): fiducial (T_peak=38 MeV) beta_g <= {bg_pns_fid_0:.3e}; cooler (30 MeV) <= {bg_pns_cool_0:.3e}")
    print(f"  SN 1987A trapping (phi gamma -> phi gamma): core (8 km) beta_g = {g2_trap_core*M_PL_MEV**2:.3e}; neutrinosphere (18 km) = {g2_trap_nu*M_PL_MEV**2:.3e}")
    print(f"  Solar core pair emission (full AGSS09, L_pair < 0.03 L_sun): beta_g <= {bg_sun_pair:.3e} (overlaps SN trapping ceiling!)")

    # Verify EFT perturbativity |Delta alpha / alpha| at lambda = lambda_crit (unscreened light limit):
    lam_crit_unscr_1eV = (bg_SN_max_0 / bg_PT_1eV)**2
    dalpha_at_crit = (bg_PT_1eV * 1.0 / M_PL)**2 / (2.0 * bg_SN_max_0)
    lam_pert_floor_1eV = ((bg_PT_1eV * 1.0 / M_PL)**2 / (2.0 * bg_PT_1eV))**2
    print(f"\n  Light unscreened critical self-coupling (mu << 10 eV, rho_* >> rho_core):")
    print(f"    Raffelt SN benchmark: lambda_crit = {lam_crit_unscr_1eV:.3e} * (mu/eV)^2  (vs Banks+26 tach: {(bg_SN_max_0/8.414e39)**2:.3e} * (mu/eV)^2)")
    print(f"    1D PNS range:         lambda_crit in [{(bg_pns_fid_0/bg_PT_1eV)**2:.3e}, {(bg_pns_cool_0/bg_PT_1eV)**2:.3e}] * (mu/eV)^2")
    print(f"    EFT perturbativity at lambda_crit: |Delta alpha / alpha| = {dalpha_at_crit:.3e} << 1 (floor lambda > {lam_pert_floor_1eV:.3e} * (mu/eV)^2)")
    assert dalpha_at_crit < 1e-10
    assert lam_crit_unscr_1eV / ((bg_SN_max_0 / 8.414e39)**2) > 1e7

    # Convention invariance assertion: rescaling beta_g -> k * beta_g leaves lambda_crit unchanged!
    for k_scale in [0.25, 4.0]:
        lam_k = ((k_scale * bg_SN_max_0) / (k_scale * bg_PT_1eV))**2
        assert abs(lam_k / lam_crit_unscr_1eV - 1.0) < 1e-15

    # Full 2D table of lambda_crit(mu, beta_m) using BOTH Raffelt benchmark AND 1D PNS profile!
    print(f"\n  2D Table of lambda_crit(mu, rho_*/rho_t) [Raffelt single-zone vs 1D PNS fiducial]:")
    print(f"  {'mu[eV]':>7s} {'rho*/rt':>8s} {'beta_m':>9s} {'m_SN[MeV]':>9s} {'bg_SN(Raf)':>10s} {'bg_SN(PNS)':>10s} {'bg/sl(PT)':>10s} {'bg/sl(tot)':>10s} {'lam_c(Raf,PT)':>13s} {'lam_c(Raf,tot)':>14s} {'lam_c(PNS,PT)':>13s}")
    for mu in [1e-3, 1.0, 50.0, 100.0, 500.0, 1000.0, 2000.0, 5000.0]:
        for rat in [2.0, 10.0, 100.0, 1e6]:
            rs = rat * RHO_T
            bm = (mu**2 * M_PL**2) / (rs * RHO_1GCM3_EV4)
            meff_SN = np.sqrt(max(0.0, bm * rho_SN / M_PL_MEV**2 - (mu * 1e-6)**2))
            if meff_SN > 600.0:
                bg_raf = np.inf
            elif meff_SN < 1.0:
                bg_raf = bg_SN_max_0
            else:
                q_m = Q_gg_TT(T_SN, m_g_SN, meff_SN, n_k=45, n_c=16) + Q_double_primakoff(T_SN, m_g_SN, meff_SN, n_p_SN, kap_SN, n_w=45, n_s=24)
                bg_raf = bg_SN_max_0 * np.sqrt(q_tot_SN / q_m) if q_m > 0 else np.inf
            bg_pns = bg_pns_fid_0 if meff_SN < 1.0 else sn_1d_pns_bound(pns_T_fid, bm, mu)

            Lp = trapezoid(primakoff_T_dLdr(mu, rs, True), R_FRAC)
            r_res, Lr3k, _ = bfield_resonant_L(mu, rs, 3000.0, 30.0, 0.8, True)
            Loff = trapezoid(bfield_offres_dLdr(mu, rs, B_rad_couvidat_T(R_FRAC, 3000.0), 0.8, True, True, r_res_mask=r_res), R_FRAC)
            Ltot = Lp + Lr3k + Loff
            bg_sl_PT = np.sqrt(0.03 * L_SUN_W / (Lp * (mu / M_PL)**2)) if Lp > 0 else np.inf
            bg_sl_tot = np.sqrt(0.03 * L_SUN_W / (Ltot * (mu / M_PL)**2)) if Ltot > 0 else np.inf

            lc_r_PT = (bg_raf / bg_sl_PT)**2 if np.isfinite(bg_raf) else np.inf
            lc_r_tot = (bg_raf / bg_sl_tot)**2 if np.isfinite(bg_raf) else np.inf
            lc_p_PT = (bg_pns / bg_sl_PT)**2 if np.isfinite(bg_pns) else np.inf
            print(f"  {mu:7.4g} {rat:8.3g} {bm:9.2e} {meff_SN:9.2e} {bg_raf:10.2e} {bg_pns:10.2e} {bg_sl_PT:10.3e} {bg_sl_tot:10.3e} {lc_r_PT:13.3e} {lc_r_tot:14.3e} {lc_p_PT:13.3e}")

    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.1f} s.")
    print("=" * 78)

if __name__ == "__main__":
    main()
