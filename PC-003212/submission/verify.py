#!/usr/bin/env python3
"""
Self-contained verification script for PC-003212 (PC-3212):
Sustained magnetic flux and the spin paradox in radio-loud and radio-quiet AGN.

Uses Python 3 stdlib + numpy + scipy ONLY. Zero network calls or external file I/O.
Reproduces every benchmark, bound, catalog inversion, BVP solution, ODE trajectory,
and statistical test reported in SOLUTION.md.
"""
import time
import numpy as np
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve, eigs
from scipy.special import gamma, ellipk, ellipe
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
from scipy.stats import mannwhitneyu, fisher_exact

T_START = time.time()

# Physical constants (CGS / Gaussian)
G = 6.67430e-8
C = 2.99792458e10
M_SUN = 1.98847e33
SIGMA_T = 6.6524587e-25
M_P = 1.6726219e-24
E_ESU = 4.80320425e-10
K_B = 1.380649e-16
A_RAD = 7.5657e-15
KAPPA_ES = 0.34  # cm^2 g^-1 (ionized solar H/He, X=0.7)
MU_MOL = 0.62
YR_S = 3.15576e7
L_EDD_MSUN = 4.0 * np.pi * G * M_SUN * M_P * C / SIGMA_T  # 1.257e38 erg s^-1 / M_sun

# ==============================================================================
# EMBEDDED VERBATIM OBSERVATIONAL CATALOGS
# ==============================================================================
# Verbatim parsed tables from Gulati et al. (2025, arXiv:2510.02736) & Sisk-Reynes et al. (2026, arXiv:2605.13949)
# PG_QUASARS: (name, cls, R_5GHz, size_kpc, logM_BH, lam_Edd, alpha_R, Q_1e41_ergs, q_IR)
PG_QUASARS = [
    ('PG0003+158', 'RL', 180.0, 264.2, 9.45, 0.08, 0.12, 12000.0, -1.8),
    ('PG0003+199', 'RQ', 0.27, 2.6, 7.52, 0.21, -0.65, 1.8, 1.3),
    ('PG0007+106', 'RL', 200.0, 135.3, 8.87, 0.05, 0.5, 89.8, 0.7),
    ('PG0026+129', 'RQ', 1.1, 27.9, 8.12, 0.28, -1.8, 36.4, None),
    ('PG0049+171', 'RQ', 0.32, 5.4, 8.45, 0.02, -0.5, 2.0, 1.4),
    ('PG0050+124', 'RQ', 0.33, 4.7, 7.57, 2.26, -0.84, 7.7, 2.7),
    ('PG0052+251', 'RQ', 0.24, 26.8, 8.99, 0.06, -0.9, 12.0, 1.9),
    ('PG0157+001', 'RQ', 2.1, 17.1, 8.31, 0.87, -0.98, 131.5, 2.1),
    ('PG0804+761', 'RQ', 0.6, 49.0, 8.55, 0.2, -0.5, 6.2, 1.5),
    ('PG0838+770', 'RQ', 0.11, 37.4, 8.29, 0.16, None, 3.2, 2.8),
    ('PG0844+349', 'RQ', 0.027, 21.0, 8.03, 0.1, None, 1.8, 2.2),
    ('PG0921+525', 'RQ', 1.5, 12.1, 7.45, 0.16, -0.7, 3.9, 1.0),
    ('PG0923+129', 'RQ', 2.1, 5.7, 7.52, 0.12, None, 2.9, 2.1),
    ('PG0923+201', 'RQ', 0.14, 52.5, 9.33, 0.03, None, 5.8, 1.9),
    ('PG0934+013', 'RQ', 0.38, 8.0, 7.15, 0.24, -0.9, 1.4, 2.5),
    ('PG0947+396', 'RQ', 0.25, 29.4, 8.81, 0.17, -0.7, 9.9, 2.4),
    ('PG0953+414', 'RQ', 0.44, 18.0, 8.74, 0.3, None, 7.1, None),
    ('PG1001+054', 'RQ', 0.5, 20.0, 7.87, 0.63, None, 10.8, 1.1),
    ('PG1004+130', 'RL', 230.0, 526.0, 9.43, 0.06, 0.02, 7300.0, -1.0),
    ('PG1011-040', 'RQ', 0.097, 9.4, 7.43, 0.27, -0.59, 1.5, 2.6),
    ('PG1012+008', 'RQ', 0.5, 70.1, 8.39, 0.26, -0.97, 28.7, 1.6),
    ('PG1022+519', 'RQ', 0.23, 5.0, 7.25, 0.14, None, 0.9, 2.6),
    ('PG1048+342', 'RQ', 0.1, 10.2, 8.5, 0.08, None, 1.7, 3.0),
    ('PG1048-090', 'RL', 380.0, 434.6, 9.37, 0.06, 0.2, 21000.0, -2.2),
    ('PG1049-005', 'RQ', 0.25, 64.5, 9.34, 0.22, None, 33.0, 2.5),
    ('PG1100+772', 'RL', 320.0, 142.5, 9.44, 0.07, -1.08, 21000.0, -1.1),
    ('PG1103-006', 'RL', 270.0, 309.0, 9.49, 0.1, -0.4, 16000.0, None),
    ('PG1114+445', 'RQ', 0.13, 28.6, 8.72, 0.17, -0.8, 6.9, 1.4),
    ('PG1115+407', 'RQ', 0.17, 28.8, 7.8, 0.54, None, 9.7, 2.5),
    ('PG1116+215', 'RQ', 0.72, 12.9, 8.69, 0.34, -0.7, 37.1, None),
    ('PG1119+120', 'RQ', 0.15, 7.7, 7.58, 0.32, None, 3.2, 2.3),
    ('PG1126-041', 'RQ', 0.17, 5.9, 7.87, 0.36, None, 2.1, 2.7),
    ('PG1149-110', 'RQ', 0.88, 4.4, 8.04, 0.05, -0.96, 3.8, 2.1),
    ('PG1151+117', 'RQ', 0.07, 15.6, 8.68, 0.08, None, 4.1, None),
    ('PG1202+281', 'RQ', 0.19, 27.5, 8.74, 0.1, -0.6, 10.4, 2.1),
    ('PG1211+143', 'RQ', 0.13, 7.8, 8.1, 0.46, -0.7, 8.3, None),
    ('PG1216+069', 'RQ', 1.7, 97.8, 9.36, 0.06, 0.47, 66.3, None),
    ('PG1226+023', 'RL', 1100.0, 96.2, 9.18, 0.36, -0.2, 73000.0, -1.6),
    ('PG1229+204', 'RQ', 0.11, 6.0, 8.26, 0.08, -0.93, 2.4, 2.3),
    ('PG1244+026', 'RQ', 0.53, 5.1, 6.62, 1.15, -0.92, 1.9, 2.2),
    ('PG1259+593', 'RQ', 0.1, 32.3, 9.09, 0.3, None, 7.6, None),
    ('PG1302-102', 'RL', 190.0, 79.2, 9.05, 0.2, 0.3, 2500.0, 0.03),
    ('PG1307+085', 'RQ', 0.1, 21.5, 9.0, 0.06, None, 5.7, 0.9),
    ('PG1309+355', 'RL', 180.0, 50.0, 8.48, 0.36, -0.1, 297.8, 0.2),
    ('PG1310-108', 'RQ', 0.095, 3.2, 7.99, 0.04, None, 0.4, 2.4),
    ('PG1322+659', 'RQ', 0.098, 50.8, 8.42, 0.22, None, 4.2, 2.6),
    ('PG1341+258', 'RQ', 0.12, 6.7, 8.15, 0.06, None, 0.8, 2.8),
    ('PG1351+236', 'RQ', 0.26, 4.6, 8.67, 0.006, None, 1.7, 2.6),
    ('PG1351+640', 'RQ', 0.26, 24.9, 8.97, 0.07, -0.3, 40.7, 1.6),
    ('PG1352+183', 'RQ', 0.11, 13.3, 8.56, 0.1, None, 1.2, None),
    ('PG1354+213', 'RQ', 0.08, 22.6, 8.77, 0.18, None, 5.3, 2.5),
    ('PG1402+261', 'RQ', 0.23, 24.5, 8.08, 0.97, None, 8.4, 2.4),
    ('PG1404+226', 'RQ', 0.47, 6.8, 7.01, 0.95, -0.58, 5.7, 1.7),
    ('PG1411+442', 'RQ', 0.13, 13.2, 8.2, 0.29, -0.8, 4.6, 1.3),
    ('PG1415+451', 'RQ', 0.17, 12.6, 8.14, 0.17, None, 4.9, 2.2),
    ('PG1416-129', 'RQ', 1.1, 31.5, 9.19, 0.01, -0.5, 8.5, 1.4),
    ('PG1425+267', 'RL', 540.0, 1369.4, 9.9, 0.03, 0.05, 5400.0, -0.6),
    ('PG1426+015', 'RQ', 0.28, 7.6, 9.15, 0.04, -0.38, 4.2, 2.3),
    ('PG1427+480', 'RQ', 0.16, 47.8, 8.22, 0.37, None, 4.6, 2.6),
    ('PG1435-067', 'RQ', 0.069, 23.9, 8.5, 0.08, -0.4, 3.3, 1.1),
    ('PG1440+356', 'RQ', 0.37, 20.1, 7.6, 0.83, -1.2, 9.1, 2.4),
    ('PG1444+407', 'RQ', 0.08, 25.4, 8.44, 0.72, None, 29.3, 1.4),
    ('PG1448+273', 'RQ', 0.23, 6.2, 7.09, 0.95, -0.8, 4.7, 1.9),
    ('PG1501+106', 'RQ', 0.36, 3.7, 8.64, 0.02, -1.0, 1.7, 2.3),
    ('PG1512+370', 'RL', 190.0, 329.2, 9.53, 0.06, 0.3, 12000.0, -2.0),
    ('PG1519+226', 'RQ', 0.9, 14.6, 8.07, 0.39, None, 1.5, 2.7),
    ('PG1534+580', 'RQ', 0.7, 12.5, 8.3, 0.02, -0.7, 1.8, 1.7),
    ('PG1535+547', 'RQ', 0.14, 13.3, 7.3, 0.17, None, 0.7, 1.9),
    ('PG1543+489', 'RQ', 0.63, 76.7, 8.16, 3.59, None, 84.3, 2.3),
    ('PG1545+210', 'RL', 420.0, 321.2, 9.47, 0.03, -0.1, 5200.0, None),
    ('PG1612+261', 'RQ', 2.8, 35.7, 8.19, 0.31, -1.4, 68.8, 1.3),
    ('PG1613+658', 'RQ', 0.94, 73.2, 9.32, 0.05, -1.2, 20.2, 2.3),
    ('PG1617+175', 'RQ', 0.39, 5.5, 8.91, 0.03, None, 17.8, 0.6),
    ('PG1626+554', 'RQ', 0.11, 25.8, 8.63, 0.04, -0.1, 1.9, None),
    ('PG1700+518', 'RQ', 2.4, 78.2, 8.61, 1.39, -1.5, 348.9, 1.3),
    ('PG1704+608', 'RL', 620.0, 362.4, 9.55, 0.17, -1.0, 35000.0, -1.2),
    ('PG2112+059', 'RQ', 0.32, 30.1, 9.18, 0.53, -0.96, 121.4, 1.1),
    ('PG2130+099', 'RQ', 0.32, 4.9, 8.04, 0.31, -0.88, 6.7, 2.0),
    ('PG2209+184', 'RL', 54.0, 7.0, 8.89, 0.006, None, 62.5, 0.4),
    ('PG2214+139', 'RQ', 0.052, 1.0, 8.68, 0.03, None, 1.0, 2.3),
    ('PG2233+134', 'RQ', 0.28, 84.2, 8.19, 1.44, -0.7, 22.4, 1.8),
    ('PG2251+113', 'RL', 370.0, 87.6, 9.15, 0.11, None, 14000.0, -1.8),
    ('PG2304+042', 'RQ', 0.25, 4.6, 8.68, 0.003, 0.05, 0.6, 0.6),
    ('PG2308+098', 'RL', 190.0, 638.0, 9.76, 0.04, 0.3, 12000.0, None),
]

# SMBH_SPINS: (name, M_BH_1e6_Msun, a_spin, is_lower_limit, radio_class)
SMBH_SPINS = [
    ('H 1821+643', 3000.0, 0.62, False, 'RQ'),
    ('Q 2237+305', 1200.0, 0.76, False, 'RQ'),
    ('Fairall 9', 255.0, 0.71, False, 'RQ'),
    ('Ark 120', 150.0, 0.64, False, 'RQ'),
    ('RX J1131-1231', 140.0, 0.87, False, 'RQ'),
    ('IRAS 09149–6206', 100.0, 0.94, False, 'RQ'),
    ('PG 1229+204', 57.0, 0.93, False, 'RQ'),
    ('Swift J2127.4+5654', 15.0, 0.72, False, 'RQ'),
    ('NGC 5506', 5.1, 0.93, False, 'RQ'),
    ('Mrk 359', 1.1, 0.66, False, 'RQ'),
    ('J0107', 1.6, 0.87, False, 'RQ'),
    ('J0940', 1.6, 0.996, False, 'RQ'),
    ('J1357', 1.6, 0.35, False, 'RQ'),
    ('J1541', 1.6, 0.91, False, 'RQ'),
    ('J1140', 1.26, 0.975, False, 'RQ'),
    ('J1347', 1.0, 0.77, False, 'RQ'),
    ('J1434', 0.63, 0.63, False, 'RQ'),
    ('J1631', 0.63, 0.76, False, 'RQ'),
    ('J1023', 0.5, 0.53, False, 'RQ'),
    ('J1626', 0.5, 0.68, False, 'RQ'),
    ('J0228', 0.32, 0.82, False, 'RQ'),
    ('POX 52', 0.32, 0.56, False, 'RQ'),
    ('PG 1426+015', 1000.0, 0.7, True, 'RQ'),
    ('PG 2112+059', 1000.0, 0.83, True, 'RQ'),
    ('PG 0804+761', 550.0, 0.97, True, 'RQ'),
    ('1 H0419–577', 340.0, 0.98, True, 'RQ'),
    ('Mrk 1501', 184.0, 0.97, True, 'RI'),
    ('RBS 1124', 180.0, 0.236, True, 'RQ'),
    ('Fairall 51', 100.0, 0.6, True, 'RQ'),
    ('Mrk 841', 79.0, 0.52, True, 'RQ'),
    ('IRAS 13197-1627', 64.0, 0.7, True, 'RQ'),
    ('3C 120', 60.0, 0.95, True, 'RL'),
    ('Mrk 79', 52.4, 0.5, True, 'RQ'),
    ('IRAS 0521–7054', 50.0, 0.77, True, 'RQ'),
    ('NGC 4151', 50.0, 0.9, True, 'RQ'),
    ('1 H0323+342', 34.0, 0.9, True, 'RL'),
    ('ESO 033-G002', 31.6, 0.96, True, 'RQ'),
    ('NGC 3783', 25.4, 0.88, True, 'RQ'),
    ('Mrk 110', 25.1, 0.89, True, 'RQ'),
    ('Mrk 335', 17.8, 0.91, True, 'RQ'),
    ('PG 1535+547', 14.8, 0.99, True, 'RQ'),
    ('ESO 362–G18', 12.5, 0.92, True, 'RQ'),
    ('Tons 180', 8.1, 0.98, True, 'RQ'),
    ('IRAS 13224–3809', 6.3, 0.975, True, 'RQ'),
    ('1 H0707-495', 3.0, 0.97, True, 'RQ'),
    ('MCG–06-30-15', 2.9, 0.65, True, 'RQ'),
    ('Mrk 1044', 2.82, 0.9, True, 'RQ'),
    ('Ark 564', 2.3, 0.9, True, 'RQ'),
    ('NGC 1365', 2.0, 0.97, True, 'RQ'),
    ('Mrk 766', 1.8, 0.92, True, 'RQ'),
    ('J1559', 1.6, 0.975, True, 'RQ'),
]

# Zdziarski, Sikora & Pjanka (2015, arXiv:1410.7310) Table 1: 8 radio galaxies
# (name, log10_M_BH, L_over_LEdd, Gamma_j, B_beta_1pc_G, vartheta_j, P_j_ergs, a_ref)
ZDZIARSKI15_RG = [
    ("3C 120",   7.78, 2.4e-1, 5.03, 0.15,   0.05, 2.7e45, 0.95),
    ("3C 390.3", 8.46, 4.1e-3, 3.81, 0.11,   0.30, 1.3e45, 0.90),
    ("Cyg A",    9.40, 9.4e-4, 1.02, 0.088,  0.13, 1.1e43, 0.90),
    ("M87",      9.81, 7.3e-8, 1.16, 0.014,  0.30, 3.2e43, 0.90),
    ("Cen A",    7.74, 5.9e-5, 1.12, 0.020,  0.02, 2.7e42, 0.90),
    ("NGC 1052", 8.19, 7.6e-6, 1.03, 0.018,  0.09, 3.9e41, 0.90),
    ("M81",      7.85, 6.4e-7, 2.09, 0.0079, 0.02, 4.0e42, 0.90),
    ("W Comae",  8.50, 2.5e-4, 7.16, 0.097,  0.64, 1.7e45, 0.90),
]

# Direct high-spin cross-matches between Sisk-Reynes+26 (2605.13949) and Gulati+25 (2510.02736)
HIGH_SPIN_PG_MATCHES = [
    ("PG0003+199", "Mrk 335",             0.91, ">"),
    ("PG0007+106", "III Zw 2 / Mrk 1501", 0.98, ">="),
    ("PG0804+761", "PG 0804+761",         0.97, ">"),
    ("PG0921+525", "Mrk 110",             0.89, ">"),
    ("PG1229+204", "PG 1229+204",         0.93, "="),
    ("PG1426+015", "PG 1426+015",         0.70, ">"),
    ("PG1535+547", "PG 1535+547",         0.99, ">"),
    ("PG2112+059", "PG 2112+059",         0.83, ">"),
]


# ==============================================================================
# HELPER FUNCTIONS: KERR / NT / GRMHD BZ RELATIONS
# ==============================================================================
def nt_el(a):
    """Novikov-Thorne (1973) ISCO specific energy e_NT(a) and angular momentum l_NT(a)."""
    Z1 = 1.0 + (1.0 - a**2)**(1.0 / 3.0) * ((1.0 + a)**(1.0 / 3.0) + (1.0 - a)**(1.0 / 3.0))
    Z2 = np.sqrt(3.0 * a**2 + Z1**2)
    r_isco = 3.0 + Z2 - np.sign(a) * np.sqrt((3.0 - Z1) * (3.0 + Z1 + 2.0 * Z2))
    e_nt = np.sqrt(1.0 - 2.0 / (3.0 * r_isco))
    l_nt = (2.0 / (3.0**1.5)) * (1.0 + 2.0 * np.sqrt(3.0 * r_isco - 2.0))
    return e_nt, l_nt


def eta_nt(a):
    """Novikov-Thorne radiative efficiency 1 - e_NT(a)."""
    return 1.0 - nt_el(a)[0]


def phi_mad_narayan(a):
    """Narayan et al. (2022) / Issa et al. (2026, arXiv:2610.38673 Eq. 3) MAD saturation flux."""
    return 52.6 + 34.0 * a - 14.9 * a**2 - 20.2 * a**3


def eta_mad_thick_issa(a):
    """Issa et al. (2026, arXiv:2610.38673 Table 2) thick-MAD EM energy extraction efficiency -e_EM(phi_tilde=1)."""
    return 0.12 * a**2 + 2.58 * a**4


def invert_phi_tilde(Q_ergs, logM, lam, a=0.95, eps_rad=0.10, f_scale=1.0, thin_factor=0.5):
    """
    Invert jet kinetic power Q_ergs = phi_tilde^2 * (thin_factor * eta_MAD_thick(a)) * (L_bol / eps_rad)
    for dimensionless horizon flux phi_tilde = phi_BH / phi_MAD(a).
    f_scale scales Gulati+25's f=15 Punsly calibration (e.g. f/15, or Willott+99 f^{3/2}).
    """
    L_bol = lam * L_EDD_MSUN * (10.0**logM)
    Mdot_c2 = L_bol / eps_rad
    eta_jet = (Q_ergs * f_scale) / Mdot_c2
    eta_mad = eta_mad_thick_issa(a) * thin_factor
    return np.sqrt(eta_jet / eta_mad), eta_jet


# ==============================================================================
# SECTION 1: HORIZON-FLUX INVERSION & SPIN PARADOX ACROSS 2025-2026 CATALOGS
# ==============================================================================
def run_section_1():
    print("=" * 78)
    print("SECTION 1: HORIZON-FLUX INVERSION & SPIN PARADOX (2025-2026 CATALOGS)")
    print("=" * 78)
    assert len(PG_QUASARS) == 84, f"Expected 84 PG quasars, got {len(PG_QUASARS)}"
    assert len(SMBH_SPINS) == 51, f"Expected 51 SMBH spins, got {len(SMBH_SPINS)}"

    rl = [r for r in PG_QUASARS if r[1] == "RL"]
    rq = [r for r in PG_QUASARS if r[1] == "RQ"]
    rq_agn = [r for r in rq if r[8] is not None and r[8] < 1.8]
    rq_sf  = [r for r in rq if r[8] is not None and r[8] >= 1.8]
    rq_flat = [r for r in rq if r[6] is not None and r[6] > -0.5]
    assert len(rl) == 16 and len(rq) == 68
    assert len(rq_agn) == 20 and len(rq_sf) == 39

    # Baseline (a=0.95, eps=0.10, f=15 Punsly+18) + full systematics band:
    # Low bound: f=5, eps=0.06, thick MAD; High bound: Willott+99 f^{3/2} at f=20, eps=0.30, thin MAD
    w99_f15 = (3.0 / 3.8) * (15.0**1.5) / 15.0  # 3.058x
    w99_f20 = (3.0 / 3.8) * (20.0**1.5) / 15.0  # 4.707x

    print("1A. PG Quasar Horizon-Flux Inversion (Gulati+25 2510.02736, N=84; a=0.95):")
    meds = {}
    for label, sub in [
        ("RL (all, N=16)", rl),
        ("RQ (all, N=68)", rq),
        ("RQ AGN-dom (qIR<1.8, N=20)", rq_agn),
        ("RQ SF-contam (qIR>=1.8, N=39, UL)", rq_sf),
        ("RQ flat-core (alphaR>-0.5, N=%d)" % len(rq_flat), rq_flat),
    ]:
        ej = [invert_phi_tilde(r[7]*1e41, r[4], r[5], a=0.95, eps_rad=0.10, f_scale=1.0, thin_factor=1.0)[1] for r in sub]
        pt_thin = [invert_phi_tilde(r[7]*1e41, r[4], r[5], a=0.95, eps_rad=0.10, f_scale=1.0, thin_factor=0.5)[0] for r in sub]
        pt_lo   = [invert_phi_tilde(r[7]*1e41, r[4], r[5], a=0.95, eps_rad=0.06, f_scale=5.0/15.0, thin_factor=1.0)[0] for r in sub]
        pt_hi_p = [invert_phi_tilde(r[7]*1e41, r[4], r[5], a=0.95, eps_rad=0.30, f_scale=20.0/15.0, thin_factor=0.5)[0] for r in sub]
        pt_w99  = [invert_phi_tilde(r[7]*1e41, r[4], r[5], a=0.95, eps_rad=0.10, f_scale=w99_f15, thin_factor=0.5)[0] for r in sub]
        pt_hi_w = [invert_phi_tilde(r[7]*1e41, r[4], r[5], a=0.95, eps_rad=0.30, f_scale=w99_f20, thin_factor=0.5)[0] for r in sub]
        meds[label] = (np.median(ej), np.median(pt_thin), np.median(pt_lo), np.median(pt_hi_p), np.median(pt_w99), np.median(pt_hi_w))
        print(f"  {label:35s}: med eta_j={np.median(ej):.2e} | phi_t(P18,thin)={np.median(pt_thin):.4f} "
              f"[P18 sys {np.median(pt_lo):.4f}-{np.median(pt_hi_p):.4f}; W99 {np.median(pt_w99):.4f}, max {np.median(pt_hi_w):.4f}]")

    ratio_ej = meds["RL (all, N=16)"][0] / meds["RQ (all, N=68)"][0]
    ratio_pt = meds["RL (all, N=16)"][1] / meds["RQ (all, N=68)"][1]
    _, p_pt = mannwhitneyu(
        [invert_phi_tilde(r[7]*1e41, r[4], r[5])[0] for r in rl],
        [invert_phi_tilde(r[7]*1e41, r[4], r[5])[0] for r in rq],
        alternative="greater"
    )
    print(f"  --> RL / RQ median jet-efficiency contrast = {ratio_ej:.1f}x; horizon-flux contrast = {ratio_pt:.2f}x (MW U p={p_pt:.2e})")
    assert ratio_ej > 200.0 and ratio_pt > 14.0 and p_pt < 1e-8

    print("\n1B. Eight Direct High-Spin PG Cross-Matches (Sisk-Reynes+26 x Gulati+25):")
    pg_by_name = {r[0]: r for r in PG_QUASARS}
    rq_match_pts = []
    for k, alias, a_val, sym in HIGH_SPIN_PG_MATCHES:
        r = pg_by_name[k]
        eps_nt = eta_nt(a_val)
        pt_nt, _ = invert_phi_tilde(r[7]*1e41, r[4], r[5], a=a_val, eps_rad=eps_nt, f_scale=1.0, thin_factor=0.5)
        pt_lo, _ = invert_phi_tilde(r[7]*1e41, r[4], r[5], a=a_val, eps_rad=0.06, f_scale=5.0/15.0, thin_factor=1.0)
        pt_hi, _ = invert_phi_tilde(r[7]*1e41, r[4], r[5], a=a_val, eps_rad=0.30, f_scale=20.0/15.0, thin_factor=0.5)
        ul_tag = "UL(SF)" if (r[8] is not None and r[8] >= 1.8) else "AGN-dom"
        if r[1] == "RQ":
            rq_match_pts.append(pt_nt)
        print(f"  {k} ({alias:19s}) [{r[1]}, {ul_tag:7s}] a{sym}{a_val:.2f} logM={r[4]:.2f} lam={r[5]:.2f} "
              f"Q={r[7]:5.1f}e41 size={r[3]:5.1f}kpc | phi_t(NT,thin)={pt_nt:.4f} [sys {pt_lo:.4f}-{pt_hi:.4f}]")
    assert max(rq_match_pts) < 0.015 and min(rq_match_pts) > 0.002

    print("\n1C. Direct VLBI Core-Shift Horizon Flux (Zdziarski+15 Table 1 & Chamani+21):")
    f_spin = lambda a: (1.0 + np.sqrt(1.0 - a**2)) / a
    rg_ratios = []
    phi_3c120 = None
    for name, logM, lle, Gj, Bb, vj, Pj, a in ZDZIARSKI15_RG:
        M9 = (10.0**logM) / 1e9
        LE = L_EDD_MSUN * (10.0**logM)
        L = lle * LE
        Mdot_c2 = (L + np.sqrt(L**2 + 0.08 * L * LE)) / 0.4
        Mdot = Mdot_c2 / C**2
        r_g = G * (10.0**logM) * M_SUN / C**2
        Phi_MAD = phi_mad_narayan(a) * np.sqrt(Mdot * r_g**2 * C)
        Phi_jet = 8.0e33 * f_spin(a) * np.sqrt(1.0 + vj**2) * M9 * Bb
        ratio = Phi_jet / Phi_MAD
        rg_ratios.append(ratio)
        if name == "3C 120":
            phi_3c120 = ratio
        print(f"  {name:9s}: logM={logM:.2f} L/LE={lle:.1e} B_1pc={Bb:6.4f} G | Phi_jet/Phi_MAD = {ratio:.3f}")
    med_rg = np.median(rg_ratios)
    print(f"  --> Median Phi_jet/Phi_MAD across 8 Zdziarski+15 radio galaxies = {med_rg:.3f} (range {min(rg_ratios):.2f}-{max(rg_ratios):.2f})")

    pg1229 = pg_by_name["PG1229+204"]
    pt_1229_thick, _ = invert_phi_tilde(pg1229[7]*1e41, pg1229[4], pg1229[5], a=0.93, eps_rad=eta_nt(0.93), thin_factor=1.0)
    pt_1229_thin, _  = invert_phi_tilde(pg1229[7]*1e41, pg1229[4], pg1229[5], a=0.93, eps_rad=eta_nt(0.93), thin_factor=0.5)
    twin_flux_ratio = phi_3c120 / pt_1229_thick
    print(f"  --> Twin-object contrast (3C 120 vs PG 1229+204, M~6e7 Msun, a~0.93-0.95): "
          f"phi_t = {phi_3c120:.3f} vs <={pt_1229_thick:.4f} (thick) / <={pt_1229_thin:.4f} (thin) -> >={twin_flux_ratio:.0f}x flux, >={twin_flux_ratio**2:.0f}x BZ power")
    assert twin_flux_ratio > 80.0 and med_rg > 0.50

    M_3zw = 1.84e8
    r_g_3 = G * M_3zw * M_SUN / C**2
    Phi_eq_3zw = 8.0e33 * f_spin(0.98) * (M_3zw / 1e9) * 0.06
    Phi_MAD_3zw_019 = 50.0 * np.sqrt((2.5e45 / (0.19 * C**2)) * r_g_3**2 * C)
    Phi_MAD_3zw_040 = 50.0 * np.sqrt((2.5e45 / (0.40 * C**2)) * r_g_3**2 * C)
    ul_eq_lo, ul_eq_hi = Phi_eq_3zw / Phi_MAD_3zw_019, Phi_eq_3zw / Phi_MAD_3zw_040
    ul_ssa_lo, ul_ssa_hi = 4.0e31 / Phi_MAD_3zw_019, 4.0e31 / Phi_MAD_3zw_040
    print(f"  --> III Zw 2 (RIQ, a>=0.98): VLBI eq UL phi_t <= {ul_eq_lo:.3f}-{ul_eq_hi:.3f}, SSA UL <= {ul_ssa_lo:.3f}-{ul_ssa_hi:.3f}")
    assert 0.10 < ul_eq_lo < 0.22 and 0.03 < ul_ssa_hi < 0.09

    rl_M = [r[4] for r in rl]; rq_M = [r[4] for r in rq]
    rl_lam = [r[5] for r in rl]; rq_lam = [r[5] for r in rq]
    _, p_M = mannwhitneyu(rl_M, rq_M, alternative="greater")
    _, p_lam = mannwhitneyu(rl_lam, rq_lam, alternative="less")
    print("\n1D. PG Population Demographics & 51-SMBH Spin Catalog:")
    print(f"  PG logM_BH: RL med={np.median(rl_M):.2f} vs RQ med={np.median(rq_M):.2f} (MW greater p={p_M:.2e})")
    print(f"  PG lam_Edd: RL med={np.median(rl_lam):.3f} vs RQ med={np.median(rq_lam):.3f} (MW less p={p_lam:.4f})")
    bins = [(6.5, 8.0), (8.0, 8.5), (8.5, 9.0), (9.0, 10.5)]
    bin_fracs = []
    for lo, hi in bins:
        sub = [r[1] == "RL" for r in PG_QUASARS if lo <= r[4] < hi]
        frac = sum(sub) / len(sub)
        bin_fracs.append(frac)
        print(f"    RL fraction logM in [{lo:.1f}, {hi:.1f}): {sum(sub):2d}/{len(sub):2d} = {100*frac:5.1f}%")
    assert bin_fracs[0] == 0.0 and bin_fracs[-1] > 0.55 and p_M < 1e-7

    rq_spins = [r for r in SMBH_SPINS if r[4] == "RQ"]
    n_rq_hi90 = sum(r[2] >= 0.90 for r in rq_spins)
    lo_seyf = [r for r in SMBH_SPINS if 1.7 <= r[1] < 30.0]
    hi_mass = [r for r in SMBH_SPINS if r[1] >= 100.0]
    n_lo_88 = sum(r[2] >= 0.88 for r in lo_seyf)
    n_hi_88 = sum(r[2] >= 0.88 for r in hi_mass)
    _, p_spin_mass = fisher_exact([[n_lo_88, len(lo_seyf)-n_lo_88], [n_hi_88, len(hi_mass)-n_hi_88]], alternative="greater")
    print(f"  51-SMBH catalog (2605.13949): {n_rq_hi90}/{len(rq_spins)} RQ AGN have a*>=0.90;")
    print(f"    1.7e6<=M<3e7: {n_lo_88}/{len(lo_seyf)} ({100*n_lo_88/len(lo_seyf):.1f}%) a*>=0.88 vs "
          f"M>=1e8: {n_hi_88}/{len(hi_mass)} ({100*n_hi_88/len(hi_mass):.1f}%) a*>=0.88 (Fisher p={p_spin_mass:.4f})")
    assert n_rq_hi90 == 21 and p_spin_mass < 0.01


# ==============================================================================
# SECTION 2: VYAS & PE'ER (2026) BENCHMARK & STOKES-THEOREM SMBH NO-GO
# ==============================================================================
def vyas_peer_Frad_grid(r_arr, z_arr, M_msun=10.0, xc=3.0, zm=3.0, lc=1.0, n_s=45, n_phi=72):
    """Numerical integration of Vyas & Pe'er (2026, arXiv:2602.01097) Appendix A Eqs. (A1)-(A14)."""
    r_s = 2.0 * G * M_msun * M_SUN / C**2
    L_Edd = L_EDD_MSUN * M_msun
    L_c = lc * L_Edd
    L_slant = np.sqrt(xc**2 + zm**2)
    A_c = np.pi * xc * L_slant * r_s**2
    I_c = L_c / (np.pi * A_c)

    s = np.linspace(0.5 / n_s, 1.0 - 0.5 / n_s, n_s)
    ds = 1.0 / n_s
    phi = np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False)
    dphi = 2.0 * np.pi / n_phi
    S, P = np.meshgrid(s, phi, indexing="ij")
    rs = (xc * S).ravel()
    zs = (zm * (1.0 - S)).ravel()
    cosP = np.cos(P).ravel()
    sinP = np.sin(P).ravel()
    nr = zm / L_slant
    nz = xc / L_slant
    v_K_xc = np.sqrt(xc / (2.0 * (xc - 1.0)**2))
    v_phi = v_K_xc * (rs / xc)
    gamma_v = 1.0 / np.sqrt(1.0 - v_phi**2)
    w_surf = rs * L_slant * ds * dphi

    Fr = np.zeros((len(r_arr), len(z_arr)))
    Fphi = np.zeros_like(Fr)
    Fz = np.zeros_like(Fr)
    for ir, r0 in enumerate(r_arr):
        for iz, z0 in enumerate(z_arr):
            if (r0 / xc + z0 / zm) <= 1.005:
                continue
            Rx = r0 - rs * cosP
            Ry = -rs * sinP
            Rz = z0 - zs
            R2 = Rx*Rx + Ry*Ry + Rz*Rz
            R = np.sqrt(R2)
            lx, ly, lz = Rx / R, Ry / R, Rz / R
            ndotl = nr * (cosP * lx + sinP * ly) + nz * lz
            vis = ndotl > 0.0
            vdotl = v_phi * (-sinP * lx + cosP * ly)
            D4 = 1.0 / ((gamma_v * (1.0 - vdotl))**4)
            fac = np.where(vis, I_c * D4 * ndotl * w_surf / R2, 0.0)
            Fr[ir, iz] = np.sum(fac * lx)
            Fphi[ir, iz] = np.sum(fac * ly)
            Fz[ir, iz] = np.sum(fac * lz)
    return Fr, Fphi, Fz, r_s


def run_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: VYAS & PE'ER (2026) BENCHMARK & UNIVERSAL STOKES SMBH NO-GO")
    print("=" * 78)
    Phi_dot_univ = 2.0 * np.pi * M_P * C**3 / E_ESU
    print(f"Exact Stokes flux-rate constant 2*pi*m_p*c^3/e = {Phi_dot_univ:.4e} G cm^2 s^-1 (M_BH-independent)")

    r_grid = np.linspace(1.1, 10.1, 91)
    z_grid = np.linspace(0.1, 10.1, 101)
    dr = r_grid[1] - r_grid[0]
    dz = z_grid[1] - z_grid[0]
    Fr, Fphi, Fz, r_s10 = vyas_peer_Frad_grid(r_grid, z_grid, M_msun=10.0)
    R2D, Z2D = np.meshgrid(r_grid, z_grid, indexing="ij")
    ext = (R2D / 3.0 + Z2D / 3.0) > 1.15

    curl_r = np.zeros_like(Fr); curl_phi = np.zeros_like(Fr); curl_z = np.zeros_like(Fr)
    curl_r[:, 1:-1] = -(Fphi[:, 2:] - Fphi[:, :-2]) / (2.0 * dz * r_s10)
    curl_phi[1:-1, 1:-1] = (Fr[1:-1, 2:] - Fr[1:-1, :-2]) / (2.0 * dz * r_s10) - (Fz[2:, 1:-1] - Fz[:-2, 1:-1]) / (2.0 * dr * r_s10)
    rFp = R2D * Fphi
    curl_z[1:-1, :] = (rFp[2:, :] - rFp[:-2, :]) / (2.0 * dr * R2D[1:-1, :] * r_s10)

    F0_r = np.where(ext, -(SIGMA_T / E_ESU) * curl_r, 0.0)
    F0_phi = np.where(ext, -(SIGMA_T / E_ESU) * curl_phi, 0.0)
    F0_z = np.where(ext, -(SIGMA_T / E_ESU) * curl_z, 0.0)
    Om_K = (C / r_s10) / (np.sqrt(2.0 * R2D) * np.maximum(R2D - 1.0, 0.1))

    Br_1s = F0_r * 1.0
    Bz_1s = F0_z * 1.0
    Bphi_1s = -0.75 * Om_K * F0_r * (1.0**2) + F0_phi * 1.0
    pk_Br, pk_Bz, pk_Bp = np.max(np.abs(Br_1s)), np.max(np.abs(Bz_1s)), np.max(np.abs(Bphi_1s))
    print("2A. 10 Msun Benchmark (Vyas & Pe'er 2602.01097, t_visc=1 s, eta=0, lc=1):")
    print(f"    Peak |Br|={pk_Br:.2e} G, |Bz|={pk_Bz:.2e} G (pub ~1e3-1e4 G); |Bphi|={pk_Bp:.2e} G (pub ~1e7-1e8 G)")
    assert 1e3 <= pk_Br <= 1e4 and 1e3 <= pk_Bz <= 1e4 and 1e7 <= pk_Bp <= 2e8

    iz_t = np.argmin(np.abs(z_grid - 0.5))
    ir1, ir2 = np.argmin(np.abs(r_grid - 3.0)), np.argmin(np.abs(r_grid - 10.0))
    Phi_dot_area = np.trapezoid(F0_z[ir1:ir2+1, iz_t] * 2.0 * np.pi * (r_grid[ir1:ir2+1] * r_s10), r_grid[ir1:ir2+1] * r_s10)
    Phi_dot_stok = -(2.0 * np.pi * SIGMA_T / E_ESU) * (r_grid[ir2]*r_s10*Fphi[ir2, iz_t] - r_grid[ir1]*r_s10*Fphi[ir1, iz_t])
    rel_stok = abs(Phi_dot_area - Phi_dot_stok) / abs(Phi_dot_stok)
    Phi_dot_peak = np.max(np.where(ext, np.abs((2.0 * np.pi * SIGMA_T / E_ESU) * (R2D * r_s10) * Fphi), 0.0))
    C_geom = Phi_dot_peak / Phi_dot_univ
    print(f"2B. Stokes Identity Verification (z=0.5 r_s, r in [3,10] r_s): rel_err = {rel_stok:.3e}")
    print(f"    Peak |dPhi_pol/dt| (lc=1) = {Phi_dot_peak:.3e} G cm^2 s^-1  (C_geom = {C_geom:.4f})")
    assert rel_stok < 5e-3 and 0.3 < C_geom < 0.5

    Fr8, Fphi8, _, r_s8 = vyas_peer_Frad_grid(np.array([3.5]), np.array([1.0]), M_msun=1e8)
    Phi_dot_8 = abs((2.0 * np.pi * SIGMA_T / E_ESU) * (3.5 * r_s8) * Fphi8[0, 0])
    ir35, iz10 = np.argmin(np.abs(r_grid - 3.5)), np.argmin(np.abs(z_grid - 1.0))
    Phi_dot_10_pt = abs((2.0 * np.pi * SIGMA_T / E_ESU) * (3.5 * r_s10) * Fphi[ir35, iz10])
    rel_mass_inv = abs(Phi_dot_8 - Phi_dot_10_pt) / Phi_dot_10_pt
    print(f"    Direct M=10^8 vs M=10 Msun invariance of dPhi_pol/dt: rel_diff = {rel_mass_inv:.2e}")
    assert rel_mass_inv < 1e-12

    print("\n2C. SMBH Poloidal-Flux Deficit Table (lc=1, mdot=0.1, eps=0.1, phi_MAD=50):")
    print(f"  {'M_BH [Msun]':>11s} | {'Phi(t_visc)/MAD':>15s} | {'Phi(t_diff,Pm5)/MAD':>19s} | {'Phi(eta=0,1e8yr)/MAD':>20s} | {'t_MAD(eta=0) [yr]':>17s} | {'tRAD/tMRI boost':>15s}")
    for M_msun in [10.0, 1e6, 1e7, 1e8, 1e9, 2.7e9, 1e10]:
        r_g = G * M_msun * M_SUN / C**2
        t_g = r_g / C
        Mdot = 0.1 * (L_EDD_MSUN * M_msun) / (0.1 * C**2)
        Phi_MAD = 50.0 * np.sqrt(Mdot * r_g**2 * C)
        t_visc = 1.0 * (M_msun / 10.0)
        t_diff = (5.0 / (0.03 * 0.01)) * (10.0**1.5) * t_g
        r_v = Phi_dot_peak * t_visc / Phi_MAD
        r_d = Phi_dot_peak * t_diff / Phi_MAD
        r_s = Phi_dot_peak * (1e8 * YR_S) / Phi_MAD
        t_mad_yr = (Phi_MAD / Phi_dot_peak) / YR_S
        boost_mri = (M_msun / 10.0)**0.25
        print(f"  {M_msun:11.2e} | {r_v:15.3e} | {r_d:19.3e} | {r_s:20.3e} | {t_mad_yr:17.3e} | {boost_mri:14.1f}x")
        if M_msun >= 1e8:
            assert r_d < 2e-7
        if M_msun >= 1e9:
            assert r_s < 0.06


# ==============================================================================
# SECTION 3: IN-SITU MRI DYNAMO (2610.37758 / 2612.27359) ON REAL AGN DISKS
# ==============================================================================
def ss73_profile(r_rg, M_msun, lam_Edd, alpha=0.03, eta_rad=0.10, r_in_rg=2.0):
    """Shakura-Sunyaev (1973) Zone A (P_rad) + Zone B (P_gas, kappa_es) + Toomre Q."""
    M = M_msun * M_SUN
    r_g = G * M / C**2
    r = r_rg * r_g
    L_Edd_es = 4.0 * np.pi * G * M * C / KAPPA_ES
    Mdot = lam_Edd * L_Edd_es / (eta_rad * C**2)
    Om = np.sqrt(G * M / r**3)
    f_bc = np.maximum(1.0 - np.sqrt(r_in_rg / r_rg), 1e-4)

    H_A = 1.5 * (lam_Edd / eta_rad) * r_g * f_bc
    h_A = H_A / r
    cs10 = (3.0 / (16.0 * np.pi**2)) * (KAPPA_ES / (A_RAD * C * alpha)) * (K_B / (MU_MOL * M_P))**4 * (Om**3) * (Mdot * f_bc)**2
    cs_B = cs10**0.1
    h_B = (cs_B / Om) / r

    h = np.maximum(h_A, h_B)
    H = h * r
    Sig = Mdot * f_bc / (3.0 * np.pi * alpha * Om * H**2)
    cs = Om * H
    Q = cs * Om / (np.pi * G * Sig)
    return h, Sig, Q, h_A, h_B


def run_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: IN-SITU MRI DYNAMO ON SS73 AGN DISKS & COHERENCE BOUNDS")
    print("=" * 78)
    r_grid = np.geomspace(2.5, 1e5, 2500)
    print("3A. Shakura-Sunyaev AGN Disk Thickness (h/r) & Toomre Q=1 Self-Gravity Radius R_SG:")
    R_sg_map = {}
    for M_msun in [1e7, 1e8, 1e9]:
        for lam in [0.02, 0.10, 0.30]:
            h, Sig, Q, hA, hB = ss73_profile(r_grid, M_msun, lam, alpha=0.03, eta_rad=0.10)
            R_sg = r_grid[np.where(Q < 1.0)[0][0]]
            idx01 = np.where(h >= 0.10)[0]
            R_01 = r_grid[idx01[-1]] if len(idx01) else 0.0
            h_100 = np.interp(100.0, r_grid, h)
            h_sg = np.interp(R_sg, r_grid, h)
            R_sg_map[(M_msun, lam)] = (R_sg, h_100, h_sg)
            print(f"  M={M_msun:.0e} lam={lam:.2f}: r(h>=0.1)={R_01:4.0f} r_g | h(100 r_g)={h_100:.4f} | R_SG={R_sg:6.0f} r_g (h@R_SG={h_sg:.4f})")
    assert R_sg_map[(1e9, 0.10)][0] < 500.0

    print("\n3B. Extrapolation-Free Topological Zero-Net-Flux Coherence Bound (Jacquemin-Ide+26 2610.37758):")
    print("    (Directly at simulated h/r = 0.3, 0.2, 0.1; NO extrapolation below h/r=0.1)")
    for hr, vhat, r_mad in [(0.3, 3e-2, 110.0), (0.2, 2e-3, 140.0), (0.1, 4e-4, 1200.0)]:
        for M_msun in [1e7, 1e8, 1e9]:
            t_g_yr = (G * M_msun * M_SUN / C**3) / YR_S
            R_sg = R_sg_map[(M_msun, 0.10)][0]
            t_mad_yr = (1.0 / vhat) * (r_mad**1.5) * t_g_yr
            tau_coh_max = (1.0 / vhat) * (R_sg**1.5) * t_g_yr
            t_loop_100 = (1.0 / vhat) * (hr * 100.0) * (100.0**0.5) * t_g_yr
            print(f"  h/r={hr:.1f} M={M_msun:.0e} (R_SG={R_sg:5.0f} r_g): t_MAD={t_mad_yr:8.2e} yr | "
                  f"tau_coh(R_SG)<={tau_coh_max:8.2e} yr ({tau_coh_max/1e7:.2e} x 10^7 yr) | l_phi~h @100rg: {t_loop_100:.2e} yr")
            assert tau_coh_max < 1e4

    print("\n3C. Inner-Disk Dynamo Scaling Below h/r=0.1 (Caveat: Extrapolation of 2610.37758 Eqs. 55-56):")
    for hr_ext in [0.10, 0.05, 0.03, 0.015]:
        bp_inv = 2.0e-5 * (hr_ext / 0.1)**4.5
        alpha_nu = 8.0e-3 * (hr_ext / 0.1)**2.5
        phi_t_loc = np.pi * (2.0 / np.sqrt(3.0)) * (3.0**0.75) * np.sqrt(bp_inv / (alpha_nu * hr_ext)) / 50.0
        eta_em_loc = (phi_t_loc**2) * eta_mad_thick_issa(0.95) * 0.5
        print(f"  h/r={hr_ext:.3f}: beta_p^-1={bp_inv:.2e}, alpha_nu={alpha_nu:.2e} -> local single-loop phi_tilde_dyn={phi_t_loc:.4f}, eta_EM={eta_em_loc:.2e}")


# ==============================================================================
# SECTION 4: GUILET & OGILVIE (2012/2013/2014) VERTICAL BVP + GLOBAL BIOT-SAVART
# ==============================================================================
def legendre_inclination(b):
    """Exact self-similar potential-field inclination B_rs/B_z = (b+1) P_{b+1}(0)/P'_{b+1}(0) (1403.3732 Eq. 51)."""
    nu = b + 1.0
    P0 = np.sqrt(np.pi) / (gamma(0.5 * (1.0 - nu)) * gamma(1.0 + 0.5 * nu))
    Pp0 = -2.0 * np.sqrt(np.pi) / (gamma(-0.5 * nu) * gamma(0.5 * (1.0 + nu)))
    return nu * P0 / Pp0


def build_guilet_matrix(beta0, Pm, alpha0, N=180, zmax=None, antisym=False, zeta_c=None):
    """Sparse discretization of Guilet & Ogilvie (2012, 1205.6468 Eqs. 54-57) & stratified profile (1212.0855 Eq. 32)."""
    zB = np.sqrt(max(1.0, np.log((2.0 / np.pi) * beta0**2)))
    if zmax is None:
        zmax = max(zB + 3.0, 5.5)
    z = np.linspace(0.0, zmax, N + 1)
    dz = z[1] - z[0]
    rho = np.exp(-0.5 * z**2) / np.sqrt(2.0 * np.pi)
    if zeta_c is None:
        g = np.ones_like(z)
        dlng = np.zeros_like(z)
        deta_factor = np.zeros_like(z)
    else:
        ec = np.exp(0.5 * zeta_c**2)
        em = np.exp(-0.5 * z**2)
        denom = 1.0 + (ec - 1.0) * em
        g = ec / denom
        dlng = (ec - 1.0) * (z**2) * em / denom
        deta_factor = (ec - 1.0) * z * em / denom
    alpha = alpha0 * g
    eta = alpha / Pm
    deta = eta * deta_factor
    ra = rho * alpha

    M = 4 * (N + 1)
    A = lil_matrix((M, M))
    inv_dz2 = 1.0 / (dz**2)
    inv_2dz = 1.0 / (2.0 * dz)
    for i in range(1, N):
        ra_p = 0.5 * (ra[i] + ra[i + 1]); ra_m = 0.5 * (ra[i] + ra[i - 1])
        et_p = 0.5 * (eta[i] + eta[i + 1]); et_m = 0.5 * (eta[i] + eta[i - 1])
        r0, r1, r2, r3 = 4*i, 4*i+1, 4*i+2, 4*i+3
        A[r0, 4*(i-1)]   = -ra_m*inv_dz2; A[r0, 4*i]   = (ra_p+ra_m)*inv_dz2; A[r0, 4*(i+1)]   = -ra_p*inv_dz2
        A[r0, 4*i+1]     = -2.0*rho[i];   A[r0, 4*(i-1)+2] = inv_2dz/beta0;   A[r0, 4*(i+1)+2] = -inv_2dz/beta0
        A[r1, 4*(i-1)+1] = -ra_m*inv_dz2; A[r1, 4*i+1] = (ra_p+ra_m)*inv_dz2; A[r1, 4*(i+1)+1] = -ra_p*inv_dz2
        A[r1, 4*i]       = +0.5*rho[i];   A[r1, 4*(i-1)+3] = inv_2dz/beta0;   A[r1, 4*(i+1)+3] = -inv_2dz/beta0
        A[r2, 4*(i-1)+2] = -et_m*inv_dz2; A[r2, 4*i+2] = (et_p+et_m)*inv_dz2; A[r2, 4*(i+1)+2] = -et_p*inv_dz2
        A[r2, 4*(i-1)]   = +inv_2dz;      A[r2, 4*(i+1)] = -inv_2dz
        A[r3, 4*(i-1)+3] = -et_m*inv_dz2; A[r3, 4*i+3] = (et_p+et_m)*inv_dz2; A[r3, 4*(i+1)+3] = -et_p*inv_dz2
        A[r3, 4*(i-1)+1] = +inv_2dz;      A[r3, 4*(i+1)+1] = -inv_2dz;        A[r3, 4*i+2] = +1.5

    if not antisym:
        A[0, 0] = -3.0; A[0, 4] = 4.0; A[0, 8] = -1.0
        A[1, 1] = -3.0; A[1, 5] = 4.0; A[1, 9] = -1.0
        A[2, 2] = 1.0;  A[3, 3] = 1.0
    else:
        A[0, 0] = 1.0;  A[1, 1] = 1.0
        A[2, 2] = -3.0; A[2, 6] = 4.0; A[2, 10] = -1.0
        A[3, 3] = -3.0; A[3, 7] = 4.0; A[3, 11] = -1.0

    A[4*N, 4*N] = 3.0; A[4*N, 4*(N-1)] = -4.0; A[4*N, 4*(N-2)] = 1.0
    A[4*N+1, 4*N+1] = 3.0*inv_2dz; A[4*N+1, 4*(N-1)+1] = -4.0*inv_2dz; A[4*N+1, 4*(N-2)+1] = inv_2dz
    A[4*N+2, 4*N+2] = 1.0; A[4*N+3, 4*N+3] = 1.0
    return A.tocsc(), z, dz, rho, alpha, dlng, eta, deta


def solve_guilet_coeffs(beta0, Pm, N=180, zeta_c=None):
    """Find marginal-stability alpha_0(beta0, Pm) and solve the 5-basis vertical BVP."""
    def max_sig(a0):
        N_e = min(N, 140)
        A, z, dz, rho, alpha, dlng, eta, deta = build_guilet_matrix(beta0, Pm, a0, N=N_e, antisym=True, zeta_c=zeta_c)
        M = 4 * (N_e + 1)
        B = lil_matrix((M, M))
        for i in range(1, N_e):
            B[4*i, 4*i] = rho[i]; B[4*i+1, 4*i+1] = rho[i]
            B[4*i+2, 4*i+2] = 1.0; B[4*i+3, 4*i+3] = 1.0
        vals = eigs(-A, k=8, M=B.tocsc(), sigma=0.08, which="LM", return_eigenvectors=False)
        fin = vals[np.isfinite(vals) & (np.abs(vals) < 1e4)]
        return np.max(np.real(fin)) if len(fin) else -1.0

    # Analytic marginal-stability scale: alpha_marg ~ Pm * 1.4 / (1 + 0.25*log10(beta0))
    lb0 = max(0.0, np.log10(beta0))
    a_est = (1.5 * Pm / (1.0 + 0.22 * lb0)) if zeta_c is None else (0.5 * Pm / (1.0 + 0.4 * lb0))
    a_lo = 0.45 * a_est
    a_hi = 2.2 * a_est
    while max_sig(a_lo) <= 0 and a_lo > 1e-4: a_lo *= 0.6
    while max_sig(a_hi) >= 0 and a_hi < 80.0: a_hi *= 1.8
    a0 = brentq(max_sig, a_lo, a_hi, xtol=2e-3, rtol=2e-3)

    A, z, dz, rho, alpha, dlng, eta, deta = build_guilet_matrix(beta0, Pm, a0, N=N, antisym=False, zeta_c=zeta_c)
    zmax = z[-1]; M = 4 * (N + 1)
    RHS = np.zeros((M, 5))
    for i in range(1, N):
        RHS[4*i+0, 0] = rho[i] * (1.5 + 1.5 * z[i]**2); RHS[4*i+1, 0] = -0.75 * rho[i] * alpha[i]
        RHS[4*i+0, 1] = rho[i] * (1.0 - z[i]**2);       RHS[4*i+1, 1] = 1.5 * rho[i] * alpha[i] * (1.0 + dlng[i] - z[i]**2)
        RHS[4*i+0, 2] = -rho[i];                        RHS[4*i+1, 2] = -1.5 * rho[i] * alpha[i]
        RHS[4*i+0, 4] = -1.0 / beta0;                   RHS[4*i+2, 4] = -deta[i]
    RHS[4*N+1, 3] = 1.5; RHS[4*N+2, 3] = 1.0
    RHS[4*N+1, 4] = 1.5 * zmax; RHS[4*N+2, 4] = zmax
    X = spsolve(A, RHS)
    u = X[4*N+0, :]
    br_p0 = (-3.0*X[2, :] + 4.0*X[6, :] - X[10, :]) / (2.0 * dz)
    u_mid = X[0, :] + eta[0] * (br_p0 - np.array([0., 0., 0., 0., 1.]))
    err_const = np.max(np.abs(u - u_mid)) / (np.max(np.abs(u)) + 1e-12)
    return a0, u[0], u[1], u[2], u[3], u[4], err_const


def build_Q_matrix(r_edges, n_quad=10):
    """Exact cell-averaged Biot-Savart flux kernel Q_ij (Guilet & Ogilvie 2014 Eq. 27)."""
    n = len(r_edges) - 1
    r_c = np.sqrt(r_edges[:-1] * r_edges[1:])
    xi, wi = np.polynomial.legendre.leggauss(n_quad)
    Q = np.zeros((n, n))
    for j in range(n):
        ra, rb = r_edges[j], r_edges[j + 1]
        for i in range(n):
            ri = r_c[i]
            if i == j:
                val = 0.0
                for a, b in [(ra, ri), (ri, rb)]:
                    u = 0.5 * (xi + 1.0); du = 0.5 * wi
                    s = u**2; ds = 2.0 * u * du
                    rp = ri - (ri - a) * s if a < ri else ri + (b - ri) * s
                    drp = (ri - a) * ds if a < ri else (b - ri) * ds
                    m = np.minimum(4.0 * ri * rp / (ri + rp)**2, 1.0 - 1e-14)
                    ker = (ri * rp / (ri + rp)) * (((2.0 - m) * ellipk(m) - 2.0 * ellipe(m)) / m)
                    val += (2.0 / np.pi) * np.sum(ker * drp)
                Q[i, j] = val
            else:
                rp = 0.5 * (rb - ra) * xi + 0.5 * (rb + ra)
                drp = 0.5 * (rb - ra) * wi
                m = 4.0 * ri * rp / (ri + rp)**2
                ker = (ri * rp / (ri + rp)) * (((2.0 - m) * ellipk(m) - 2.0 * ellipe(m)) / m)
                Q[i, j] = (2.0 / np.pi) * np.sum(ker * drp)
    return Q, r_c


def beta_to_phi_tilde(beta0, h, r_in_rg=2.0, phi_mad=50.0, f_A=1.0):
    """Map equilibrium midplane beta_0 to dimensionless horizon flux phi_tilde using Salvesen+16 alpha_MRI."""
    alpha_eff = np.clip(11.0 * (beta0**(-0.53)), 0.01, 0.30)
    phi_BH = np.pi * (2.0 / np.sqrt(3.0)) * f_A * (r_in_rg**0.75) / np.sqrt(alpha_eff * beta0 * h)
    return min(phi_BH / phi_mad, 1.0), phi_BH, alpha_eff


def run_section_4():
    print("\n" + "=" * 78)
    print("SECTION 4: GUILET & OGILVIE VERTICAL BVP + BIOT-SAVART AGN EQUILIBRIA")
    print("=" * 78)
    Brs_pp = legendre_inclination(-1.25)
    Brs_ss = legendre_inclination(-1.275)
    print(f"4A. Benchmarks: Legendre B_rs/B_z(b=-1.25) = {Brs_pp:.6f} (pub 1.428); SS73 Zone B (b=-1.275) = {Brs_ss:.6f}")
    assert abs(Brs_pp - 1.428125) < 1e-5

    def pp_resid(lb):
        _, uK, uDH, _, ubrs, uDB, err = solve_guilet_coeffs(10.0**lb, 1.0, N=180)
        assert err < 2e-4
        return -(uK + uDH - 1.25 * uDB) * 0.05 / ubrs - Brs_pp

    lb_pp = brentq(pp_resid, 4.0, 6.5, xtol=1e-2)
    beta_pp = 10.0**lb_pp
    print(f"    Protoplanetary benchmark (h=0.05, Pm=1, D_H=1, D_nuS=0, b=-1.25): beta_eq = {beta_pp:.3e} (pub ~2e5)")
    assert 1.5e5 < beta_pp < 4.0e5

    r_edges = np.geomspace(1.0, 1e3, 81)
    Q, r_c = build_Q_matrix(r_edges, n_quad=10)
    psi_t = (r_c**(0.75)) / 0.75
    Brs_t = np.linalg.solve(Q, psi_t)
    q_med = np.median((Brs_t / (r_c**(-1.25)))[30:55])
    q_err = abs(q_med - Brs_pp) / Brs_pp
    print(f"4B. Global Biot-Savart Q_ij kernel accuracy (b=-1.25): interior B_rs/B_z = {q_med:.4f} (rel err = {q_err:.2e})")
    assert q_err < 2e-3

    logb_grid = np.linspace(0.5, 11.0, 15)
    bvp_ss = {}
    bvp_pp_pm1 = None
    bvp_pm3 = None
    for Pm in [1.0, 2.0, 3.0, 5.0]:
        ratios_ss, uadv_r, udb_r = [], [], []
        for lb in logb_grid:
            a0, uK, uDH, uDnuS, ubrs, uDB, err = solve_guilet_coeffs(10.0**lb, Pm, N=170)
            assert err < 2e-4
            ratios_ss.append(-(uK + 1.05 * uDH - 1.275 * uDB) / ubrs)
            uadv_r.append(-(uK + uDH) / ubrs)
            udb_r.append(-uDB / ubrs)
        bvp_ss[Pm] = np.array(ratios_ss)
        assert np.all(np.diff(bvp_ss[Pm]) > 0), f"Non-monotonic BVP ratio at Pm={Pm}: {bvp_ss[Pm]}"
        if Pm == 1.0: bvp_pp_pm1 = (np.array(uadv_r), np.array(udb_r))
        if Pm == 3.0: bvp_pm3 = (np.array(uadv_r), np.array(udb_r))

    dlnr = np.log(r_c[1] / r_c[0])
    def run_global_bs(h, tab, beta_ext=1e5):
        uadv_t, udb_t = tab
        psi0 = 0.5 * r_c**2
        beta_ref = beta_ext * (r_c / r_edges[-1])**(-2.5)
        Bz = (r_c / r_edges[-1])**(-0.8)
        for _ in range(250):
            b0 = np.clip(beta_ref / np.maximum(Bz, 1e-12)**2, 10**0.5, 10**11.0)
            lb = np.log10(b0)
            dlnBz = np.gradient(np.log(np.maximum(Bz, 1e-30)), dlnr)
            Brs = np.maximum(0.0, h * (np.interp(lb, logb_grid, uadv_t) + np.interp(lb, logb_grid, udb_t) * dlnBz)) * Bz
            psi = psi0 + Q @ Brs
            Bz_new = np.maximum(np.gradient(psi, dlnr) / (r_c**2), 1e-6)
            rel = np.max(np.abs(Bz_new - Bz) / np.maximum(Bz, 1e-12))
            Bz = 0.85 * Bz + 0.15 * Bz_new
            if rel < 1e-4:
                break
        return beta_ref / (Bz**2), Brs / Bz, rel

    bf_pp, inc_pp, rel_pp = run_global_bs(0.05, bvp_pp_pm1, beta_ext=1e5)
    bf_thin, inc_thin, rel_thin = run_global_bs(0.02, bvp_pm3, beta_ext=1e5)
    print(f"    Global BS steady-state (h=0.05, Pm=1, beta_ext=1e5): beta0(r=3)={bf_pp[8]:.2e}, Brs/Bz(r=10)={inc_pp[26]:.3f} (rel={rel_pp:.1e})")
    print(f"    Global BS steady-state (AGN h=0.02, Pm=3, beta_ext=1e5): beta0(r=3)={bf_thin[8]:.2e}, Brs/Bz(r=10)={inc_thin[26]:.3f} (rel={rel_thin:.1e})")
    assert rel_pp < 2e-4 and rel_thin < 2e-4 and 1e5 < bf_pp[8] < 4e5 and bf_thin[8] > 1e6

    print("\n4C. Stratified Turbulence Check (Guilet+13 Eq. 32, zeta_c=2.0 vs Uniform, Pm=3.0):")
    strat_facs = []
    for b0 in [1e1, 1e4, 1e8]:
        au, uKu, uDHu, _, ubrsu, uDBu, _ = solve_guilet_coeffs(b0, 3.0, N=150, zeta_c=None)
        as_, uKs, uDHs, _, ubrss, uDBs, _ = solve_guilet_coeffs(b0, 3.0, N=150, zeta_c=2.0)
        ru = -(uKu + 1.05 * uDHu - 1.275 * uDBu) / ubrsu
        rs = -(uKs + 1.05 * uDHs - 1.275 * uDBs) / ubrss
        strat_facs.append(rs / ru)
        print(f"    beta0={b0:7.1e}: Uniform (alpha0={au:.3f}) ratio={ru:6.2f} | Stratified (alpha0={as_:.3f}) ratio={rs:6.2f} ({rs/ru:.2f}x)")
    assert all(0.75 <= f <= 1.15 for f in strat_facs)

    print("\n4D. Self-Regulated AGN Equilibrium beta_eq(H/r, Pm) & Horizon Flux phi_tilde_eq (SS73 Zone B):")
    print(f"  {'H/r':>6s} | {'Pm=1: beta_eq (phi_t)':>22s} | {'Pm=2: beta_eq (phi_t)':>22s} | {'Pm=3: beta_eq (phi_t)':>22s} | {'Pm=5: beta_eq (phi_t)':>22s}")
    phi_table = {}
    for h in [0.005, 0.01, 0.02, 0.03, 0.05, 0.10, 0.15, 0.20, 0.30]:
        cols = []
        for Pm in [1.0, 2.0, 3.0, 5.0]:
            ratios = bvp_ss[Pm]
            target = Brs_ss / h
            if target <= ratios[0]:
                pt = 1.0
                cols.append(f"{'<=3 (MAD)':>11s} ({pt:6.3f}) ")
            elif target >= ratios[-1]:
                pt, _, _ = beta_to_phi_tilde(1e11, h)
                cols.append(f"{'>1e11':>11s} (<{pt:.1e})")
            else:
                b_eq = 10.0**np.interp(target, ratios, logb_grid)
                pt, _, _ = beta_to_phi_tilde(b_eq, h)
                cols.append(f"{b_eq:11.2e} ({pt:6.4f}) ")
            phi_table[(h, Pm)] = pt
        print(f"  {h:6.3f} | " + " | ".join(cols))

    print("\n4E. Critical MAD Advection Threshold (H/r)_crit^MAD (where beta_eq <= 5):")
    for Pm in [1.0, 2.0, 3.0, 5.0]:
        r_b5 = np.interp(np.log10(5.0), logb_grid, bvp_ss[Pm])
        h_crit = Brs_ss / r_b5
        print(f"    Pm={Pm:.1f}: (H/r)_crit^MAD = {h_crit:.3f}")
    assert 0.001 < phi_table[(0.02, 3.0)] < 0.010
    assert phi_table[(0.20, 3.0)] == 1.0
    assert (phi_table[(0.20, 3.0)] / phi_table[(0.02, 3.0)])**2 > 5e4


# ==============================================================================
# SECTION 5: RETENTION, BONDI PRE-PHASE & COUPLED GRMHD SPIN-DOWN FEEDBACK
# ==============================================================================
def run_section_5():
    print("\n" + "=" * 78)
    print("SECTION 5: FLUX RETENTION, BONDI BUDGET & COUPLED GRMHD SPIN-DOWN")
    print("=" * 78)
    print("5A. Outward Turbulent Diffusive Escape Time t_esc in Passive Thin Disk (alpha=0.03, Pm=3, H/r=0.01):")
    for M_msun in [1e8, 1e9]:
        t_g = G * M_msun * M_SUN / C**3
        for r_m_rg in [10.0, 100.0]:
            t_esc_yr = (3.0 / (0.03 * 0.01)) * (r_m_rg**1.5) * t_g / YR_S
            print(f"    M={M_msun:.0e} r_m={r_m_rg:3.0f} r_g: t_esc = {t_esc_yr:7.1f} yr ({t_esc_yr/1e7:.2e} x 10^7 yr)")
            assert t_esc_yr < 5e3

    T_K = 0.7 * 1.16045e7
    c_s = np.sqrt((5.0 / 3.0) * K_B * T_K / (MU_MOL * M_P))
    rho_B = 1.17 * M_P * 0.1
    lam_c = 0.065
    print(f"\n5B. Hot-Halo Bondi Pre-Phase Flux Budget (T_X=0.7 keV, n_e=0.1 cm^-3, cold lam_c={lam_c}):")
    for M_msun in [1e7, 1e8, 1e9, 3e9]:
        M = M_msun * M_SUN
        r_g = G * M / C**2
        R_B = G * M / c_s**2
        Mdot_B = 4.0 * np.pi * (G * M)**2 * rho_B / c_s**3
        Mdot_cho = Mdot_B * np.sqrt(10.0 * r_g / R_B)
        Mdot_Edd01 = (L_EDD_MSUN * M_msun) / (0.10 * C**2)
        pt_B = np.sqrt((Mdot_B / Mdot_Edd01) / lam_c)
        pt_cho = np.sqrt((Mdot_cho / Mdot_Edd01) / lam_c)
        print(f"    M={M_msun:.0e}: f_B={Mdot_B/Mdot_Edd01:.2e} -> phi_t(Bondi)={pt_B:.3f} | "
              f"f_Cho={Mdot_cho/Mdot_Edd01:.2e} -> phi_t(Cho+26)={pt_cho:.4f}")
        assert pt_cho < 0.02
    print(f"    Near-mdot_crit hot pre-phase (mdot_h=0.01-0.03 -> lam_c={lam_c}): phi_t_trap = {np.sqrt(0.01/lam_c):.2f}-{np.sqrt(0.03/lam_c):.2f}")

    def lowell25_thin_ode(m_acc, y):
        M_bh, a = y
        ac = np.clip(a, -0.998, 0.998)
        e_nt, l_nt = nt_el(ac)
        eta_thick = (1.063 * ac**4 + 0.395 * ac**2) if ac >= 0 else (-0.198 * ac**4 + 0.489 * ac**2)
        eta_thin = 0.5 * eta_thick
        Om_H = ac / (2.0 * (1.0 + np.sqrt(1.0 - ac**2)))
        k_thin = (0.24 * (ac**0.4) + 0.2) if ac >= 0 else (0.16 * (abs(ac)**0.15) + 0.2)
        l_em = -eta_thin / (k_thin * Om_H) if abs(ac) > 1e-6 else 0.0
        e_em = -eta_thin
        s = (0.40 * l_nt + l_em) - 2.0 * ac * (0.85 * e_nt + e_em)
        return [0.85 * e_nt + e_em, s / M_bh]

    sol_thin = solve_ivp(lowell25_thin_ode, [0.0, 2.0], [1.0, 0.998], max_step=0.005)
    dm50_thin = sol_thin.t[np.where(sol_thin.y[1] <= 0.50)[0][0]]
    a_eq_thin = sol_thin.y[1, -1]
    t_salp_0_Myr = (C * SIGMA_T / (4.0 * np.pi * G * M_P)) / (1e6 * YR_S)
    t_sd_065 = dm50_thin * (0.10 / 0.065) * t_salp_0_Myr
    t_sd_100 = dm50_thin * (0.10 / 0.100) * t_salp_0_Myr
    t_sd_300 = dm50_thin * (0.10 / 0.300) * t_salp_0_Myr
    print("\n5C. Lowell+25 Thin-MAD Spin-Down ODE (2502.17559 Eqs. 30-32):")
    print(f"    a_eq_thin = {a_eq_thin:.3f} (pub ~0.30); dM/M0 (0.998->0.50) = {dm50_thin:.3f} (pub 0.25)")
    print(f"    Spin-down lifetime (a: 1->0.5, eps=0.10): {t_sd_065:.1f} Myr (lam=0.065), {t_sd_100:.1f} Myr (lam=0.10), {t_sd_300:.1f} Myr (lam=0.30)")
    assert 0.28 <= a_eq_thin <= 0.32 and 0.20 <= dm50_thin <= 0.27

    def issa26_ode(m_acc, y, phi_t):
        M_bh, a = y
        ac = np.clip(a, -0.998, 0.998)
        e_nt, l_nt = nt_el(ac)
        e_hd = e_nt * (1.07 - 0.05 * phi_t)
        l_hd = l_nt * (1.00 - 0.63 * phi_t)
        e_em = -(phi_t**2) * (0.12 * ac**2 + 2.58 * ac**4)
        l_em = -(phi_t**2) * (8.23 * ac + 5.02 * ac**3)
        s = (l_hd + l_em) - 2.0 * ac * (e_hd + e_em)
        return [e_hd + e_em, s / M_bh]

    print("5D. Issa+26 Continuous Flux-Spin Evolution (2610.38673 Table 2):")
    for phi_t in [0.005, 0.05, 0.20, 0.50, 1.00]:
        sol_hi = solve_ivp(issa26_ode, [0.0, 1.5], [1.0, 0.95], args=(phi_t,), max_step=0.01)
        sol_lo = solve_ivp(issa26_ode, [0.0, 1.5], [1.0, 0.20], args=(phi_t,), max_step=0.01)
        a_eq_poly = 1.0 - 0.13*phi_t - 3.55*phi_t**2 + 4.27*phi_t**3 - 1.47*phi_t**4
        idx50 = np.where(sol_hi.y[1] <= 0.50)[0]
        dm50 = sol_hi.t[idx50[0]] if len(idx50) else np.inf
        t50_Myr = dm50 * (0.10 / 0.10) * t_salp_0_Myr if np.isfinite(dm50) else np.inf
        print(f"    phi_t={phi_t:5.3f}: a_eq(Eq.4)={a_eq_poly:.3f} | a(0.95->dM=0.25)={np.interp(0.25, sol_hi.t, sol_hi.y[1]):.3f} | "
              f"a(0.20->dM=1.5)={sol_lo.y[1,-1]:.3f} | dM(0.95->0.5)={dm50:5.3f} ({t50_Myr:5.1f} Myr @ lam=0.1)")
        if phi_t == 0.005:
            assert sol_lo.y[1, -1] > 0.97
        if phi_t == 1.00:
            assert 0.05 <= dm50 <= 0.10 and abs(sol_hi.y[1, -1] - 0.12) < 0.02


if __name__ == "__main__":
    run_section_1()
    run_section_2()
    run_section_3()
    run_section_4()
    run_section_5()
    elapsed = time.time() - T_START
    print("\n" + "=" * 78)
    print(f"ALL PC-003212 VERIFICATION ASSERTIONS PASSED in {elapsed:.2f} s.")
    print("=" * 78)
