#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-000513 (PC-513):
"Selection of the polar orthorhombic phase (Pca21) in hafnia thin films."

Revised to address all reviewer requests on Issue #12602:
  - Check 1: Theorem 1 — Surface-energy convex-hull exclusion & Shi (2026) GB commensurability.
  - Check 2: Theorem 2 — Full 13-component anisotropic elasticity, SO(2) LME->DME breakdown,
             DME residual elastic clamping, and shape-invariant Eshelby clamping + shear audit.
  - Check 3: Theorem 3 — V_O^{2+} convex-hull exclusion & Li (2025) interfacial-hole ceiling.
  - Check 4: Stage I + IIa thickness benchmark on Materlik (2015) Table VI with FULL 16-variant
             dataset/GB/clamping/GB-geometry sensitivity matrix & Park (2017) dopant-window ordering.
  - Check 5: Stage IIb kinetic cooling ODEs — thermodynamic derivation of T_tm^eff(h,r)
             and T_tf^eff(h,r) from Stage I+IIa geometry, pure W_dil=18.75 meV/f.u. (1281.2 K)
             reruns, and complete 9-scenario sensitivity audit of calibrated N_eff brackets.
  - Check 6: Regime-dependent leave-one-out factor ablation matrix (RTA 50 K/s vs PLD 0.167 K/s),
             showing which factors are needed in each film architecture (and that RTA reaches
             f_O > 0.9 without commensurate 60 deg GB elevation of T_tf).

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
"""

import time
import numpy as np
from scipy.linalg import inv
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

# =============================================================================
# 0. FUNDAMENTAL PHYSICAL CONSTANTS (CODATA 2018)
# =============================================================================
EV_TO_J = 1.602176634e-19
KB_J = 1.380649e-23
H_PLANCK = 6.62607015e-34
KB_EV = KB_J / EV_TO_J                        # 8.617333262e-5 eV/K
KB_MEV = KB_EV * 1e3                          # 8.617333262e-2 meV/K
GPA_A3_TO_MEV = 1e9 * 1e-30 / EV_TO_J * 1e3   # 6.241509074 meV / (GPa * A^3)
JM2_A2_TO_MEV = 1e-20 / EV_TO_J * 1e3         # 62.41509074 meV / ((J/m^2) * A^2)

# Experimental Debye temperature of m-HfO2 (Dole et al. 1977 in Manna 2026 Table 4)
THETA_D_HFO2 = 484.0                          # K
NU_0 = KB_J * THETA_D_HFO2 / H_PLANCK         # 1.00849e13 s^-1
TEN_YR_S = 10.0 * 365.25 * 86400.0            # 3.15576e8 s


# =============================================================================
# 1. EMBEDDED PUBLISHED DFT & EXPERIMENTAL DATASETS
# =============================================================================

# [Table A] Bulk polymorph lattice constants, volumes, energies (Manna et al. 2026,
# arXiv:2612.34090, Tables 3, 4, S2, S7-S8, DFT-PBE, 600 eV, standardized settings)
MANNA_PBE_VOL = {"M": 34.89, "F": 33.63, "T": 33.33, "Pbca": 34.92}   # A^3/f.u. (3 * V/atom)
MANNA_PBE_E0  = {"M": 0.0, "F": 83.4, "T": 172.5, "Pbca": 26.1}       # meV/f.u. (3 * E/atom)

# Complete relaxed-ion stiffness tensors C_ij (GPa) from Manna et al. (2026) Tables S7-S8:
# Order: (c11, c22, c33, c44, c55, c66, c12, c13, c23, c15, c25, c35, c46)
MANNA_CIJ = {
    "M":    (344.5, 410.3, 298.3, 92.5,  96.3, 136.5, 175.5, 109.7, 168.7, 45.7, -8.5, 5.1, -9.7),
    "F":    (386.1, 412.0, 408.0, 92.7,  88.2, 131.1, 152.3, 117.4, 137.8,  0.0,  0.0, 0.0,  0.0),
    "Pbca": (399.7, 340.4, 390.2, 77.6, 135.8, 105.6, 189.2, 167.3, 113.9,  0.0,  0.0, 0.0,  0.0),
    # P42/nmc in 45-deg rotated fluorite-like setting (Table S7 footnote b):
    "T":    (492.8, 492.8, 300.8, 18.1,  18.1,  71.2, 128.6,  60.8,  60.8,  0.0,  0.0, 0.0,  0.0),
}
MANNA_HILL_REF = {
    "M":    (211.0, 101.2),
    "F":    (224.3, 113.5),
    "Pbca": (228.0, 105.1),
    "T":    (190.9,  63.6),
}
# Experimental ceramic elastic moduli of m-HfO2 (Dole 1977 in Manna 2026 Table 4):
DOLE_EXP_MODULI = (235.0, 109.0)  # (B, G) in GPa

# [Table B] DFT-PBE slab surface energies (J/m^2) from Zhu et al. (2024) Table 2
# (arXiv:2405.03558, compiling Wu et al. 2020 and Batra et al. 2016)
WU_PLANES = ["(001)", "(010)", "(100)", "(110)", "(101)", "(011)", "(111)"]
WU_GAMMA = {
    "M": np.array([1.37, 1.79, 1.61, 1.34, 1.53, 1.45, 1.21]),
    "T": np.array([1.03, 1.60, 1.60, 1.05, 1.54, 1.54, 1.13]),
    "F": np.array([1.24, 2.61, 1.80, 1.94, 1.59, 2.10, 1.40]),
}
BATRA_PLANES = ["(001)", "(010)", "(100)", "(110)", "(1-10)", "(101)"]
BATRA_GAMMA = {
    "M": np.array([1.51, 1.88, 1.67, 1.38, 1.38, 1.57]),
    "T": np.array([1.21, 1.55, 1.55, 1.08, 1.08, 1.54]),
    "F": np.array([1.41, 2.68, 1.83, 1.98, 1.98, 1.61]),
}
BATRA_111_MT = (1.25, 1.12)  # Zhu 2024 Table 2: Batra (111) M=1.25, T=1.12 J/m^2 (F not tabulated)

# [Table C] Grain-boundary commensurability energy differences (uMLIP GCMC averaged
# over Delta mu_O in [-6, -2] eV) & 3D MEP top-surface O fractions (Shi et al. 2026,
# arXiv:2609.39931, Fig. 3e,j,o,t and Fig. 4g)
SHI_GB_DATA = [
    ("60 deg commensurate (Sigma3)", 16.1, 0.95),   # meV/A^2, top-surface O fraction
    ("38 deg intermediate (Sigma7)",  7.4, None),
    ("30 deg phi=0 (poorly comm.)",   0.8, 0.52),
    ("30 deg phi=15 (incomm.)",       0.0, 0.08),
]

# [Table D] Materlik et al. (2015) LDA bulk free energies & volumes (arXiv:1507.00588,
# Tables I-VI) and all 22 experimentally observed entries of Table VI
MATERLIK_LDA_VOL = {"M": 34.275, "F": 33.025, "T": 32.375}  # HfO2 A^3/f.u. (Table II: 137.1, 132.1, 129.5 / 4)
MATERLIK_BULK_DF = {
    # comp: {T_K: (dF_{t-m}, dF_{f-m})} in meV/f.u., exact from Table VI bulk & 9/4.5 rows
    "HfO2": {80: (86.0, 60.0), 300: (78.0, 59.0), 900: (52.0, 54.0)},
    "HZO":  {80: (64.0, 48.0), 300: (58.0, 48.0), 900: (34.0, 46.0)},
    "ZrO2": {80: (43.0, 35.0), 300: (37.0, 34.0), 900: (14.0, 31.0)},
}
MATERLIK_VOL_COMP = {"HfO2": 33.6, "HZO": 33.4, "ZrO2": 33.5}  # A^3/f.u.
MATERLIK_PHENOM_GAMMA = {
    # comp: (gamma_m, gamma_f, gamma_t) in J/m^2 (Materlik 2015 Table V)
    "HfO2": (3.40, 3.150, 3.10),
    "HZO":  (3.20, 2.575, 2.50),
    "ZrO2": (3.00, 2.000, 1.90),
}
# All 22 experimentally observed entries of Materlik et al. (2015) Table VI:
# (comp, T_obs_K, h_nm, r_nm, capped_electrode, obs_phase, source_ref)
MATERLIK_TABLE_VI_EXP = [
    ("HfO2", 300, np.inf, np.inf, False, "m",   "Wang1992"),
    ("HfO2",  80,  9.0,  4.5,     True,  "m",   "Muller2012"),
    ("HfO2", 300,  9.0,  4.5,     True,  "m",   "Muller2012"),
    ("HfO2", 900,  9.0,  4.5,     True,  "m",   "Muller2012"),
    ("HfO2", 300,  7.6,  8.0,     False, "m",   "Shandalov2009"),
    ("HfO2", 300,  3.1,  2.4,     False, "t",   "Shandalov2009"),
    ("HfO2", 900,  3.1,  2.4,     False, "t",   "Shandalov2009"),
    ("HfO2", 300,  2.0,  1.0,     False, "o",   "Bohra2007"),
    ("HZO",   80,  9.0,  4.5,     True,  "f",   "Muller2012"),
    ("HZO",  300,  9.0,  4.5,     True,  "f",   "Muller2012"),
    ("HZO",  900,  9.0,  4.5,     True,  "t",   "Muller2012"),
    ("HZO",  300,  7.0,  3.5,     True,  "f,t", "Muller2011"),
    ("HZO",  300,  5.5,  3.0,     True,  "t",   "Park2014"),
    ("HZO",  300,  9.2,  4.6,     True,  "f",   "Park2014"),
    ("HZO",  300, 14.0,  7.0,     True,  "f",   "Park2014"),
    ("HZO",  300, 19.0,  9.5,     True,  "m",   "Park2014"),
    ("HZO",  300, 24.0, 12.0,     True,  "m",   "Park2014"),
    ("ZrO2", 300, np.inf, np.inf, False, "m",   "Wang1992"),
    ("ZrO2",  80,  9.0,  4.5,     True,  "t",   "Muller2012"),
    ("ZrO2", 300,  9.0,  4.5,     True,  "t",   "Muller2012"),
    ("ZrO2", 900,  9.0,  4.5,     True,  "t",   "Muller2012"),
    ("ZrO2", 300, 24.0, 12.0,     False, "m",   "Yashima2006"),
]
# Materlik (2015) Table VI calculated relative free energies (m, o, f, t, c) in meV/f.u.
# for all 22 experimentally observed entries (used to verify Materlik's own score directly):
MATERLIK_OWN_ENERGIES = [
    (0,  23,  59,   78,  113), (0,  11,  30,   50,   83), (0,  11,  29,   42,   70),
    (0,   8,  24,   16,   28), (0,  13,  34,   48,   78), (0,  -6, -13,   -9,   12),
    (0,  -9, -18,  -35,   30), (0, -36, -88,  -98,  -92), (0, -12, -28,  -21,   19),
    (0, -12, -28,  -27,    1), (0, -13, -30,  -51,  -43), (0, -26, -57,  -59,  -35),
    (0, -36, -78,  -83,  -61), (0, -14, -32,  -31,   -4), (0,  -1,  -4,   -1,   30),
    (0,   5,   9,   15,   47), (0,   9,  17,   24,   57), (0,  24,  34,   37,   72),
    (0, -41, -95, -100,  -63), (0, -41, -96, -106,  -84), (0, -43, -99, -129, -137),
    (0,   0, -15,  -17,   13),
]

# [Table E] Oxygen vacancy energetics & VCNEB barriers (Ma & Liu 2023, arXiv:2204.09374,
# Tables S1, S2, S4, S5, S8; Zhu 2024 Table 1; He et al. 2021, arXiv:2106.12159, Table S1)
MA_E0 = {"M": 0.0, "Pbca_AO": 72.9, "PO": 84.3, "Pmn21": 142.9, "T": 166.3}  # Table S1 (166.2 in Zhu 2024 Table 1)
MA_VO2_3125 = {
    "M_a-3": 0.0, "M_c-4": 4.1, "M_a-4": 50.8,
    "PO_c-3": 35.2, "PO_b-4": 43.8, "PO_a-4": 51.4,
    "T_a": 32.1, "T_c": 48.8, "Pmn21_a-4": 31.4,
}
HE2021_DEP = {"PO_4": 1.077, "PO_3": 0.848, "T": 1.700, "Pbca": 1.105}  # eV per V_O^{2+}

# VCNEB barriers (meV/f.u.) from Ma & Liu (2023) main text & Tables S4, S5, S8:
MA_BARRIERS = {
    "pristine_PBE": {"T->O": 2.5,  "T->M": 5.0,  "O->M": 84.7},
    "Vo0_PBE":      {"T->O": 5.9,  "T->M": 5.9,  "O->M": 111.0},
    "Vo0_SCAN":     {"T->O": 6.4,  "T->M": 7.9,  "O->M": 111.0},
    "Vo2_PBE":      {"T->O": 24.0, "T->M": 53.9, "O->M": 56.7},
    "Vo2_SCAN":     {"T->O": 24.9, "T->M": 61.8, "O->M": 56.7},
}

# [Table F] Carrier doping window (Li et al. 2025, npj Comput. Mater. 11, 34, Fig. 1b inset)
LI2025_HOLE_WINDOW = (0.16, 0.26)  # h+ / f.u.

# [Table G] Dopant energy slopes (meV/f.u. per cat%) digitized from Kunneth 2018 / Materlik 2018 /
# Batra 2017 (Zhu et al. 2024 Fig. 2a-c) and Materlik 2015 Tables II-IV, vs Park 2017 Fig. 6
DOPANT_SLOPES = [
    ("Si", -17.1, -5.1,  "3.7-4.0 (width 0.3 CR%, narrowest)",    "Kunneth2018/Zhu2024 Fig.2c"),
    ("Al", -11.2, -3.2,  "3.0-4.3 (width 1.3 CR%, moderate)",     "Materlik2018/Zhu2024 Fig.2b (Al_Hf V_O)"),
    ("Gd", -15.0, -7.5,  "3.6-6.7 (width 3.1 CR%, wide)",         "Batra2017 Fig.3f"),
    ("Zr",  -0.41,-0.25, "~30-70 cat% (ultra-wide, HZO peak 50%)","Materlik2015 Tables II-IV, VI"),
]


# =============================================================================
# 2. LINEAR ALGEBRA & CONTINUUM MECHANICS HELPERS
# =============================================================================

def build_voigt_6x6(params):
    c11, c22, c33, c44, c55, c66, c12, c13, c23, c15, c25, c35, c46 = params
    C = np.zeros((6, 6))
    C[0, 0], C[1, 1], C[2, 2] = c11, c22, c33
    C[3, 3], C[4, 4], C[5, 5] = c44, c55, c66
    C[0, 1] = C[1, 0] = c12
    C[0, 2] = C[2, 0] = c13
    C[1, 2] = C[2, 1] = c23
    C[0, 4] = C[4, 0] = c15
    C[1, 4] = C[4, 1] = c25
    C[2, 4] = C[4, 2] = c35
    C[3, 5] = C[5, 3] = c46
    return C


def voigt_hill_moduli(C):
    S = inv(C)
    Bv = (C[0,0] + C[1,1] + C[2,2] + 2.0*(C[0,1] + C[0,2] + C[1,2])) / 9.0
    Br = 1.0 / (S[0,0] + S[1,1] + S[2,2] + 2.0*(S[0,1] + S[0,2] + S[1,2]))
    Gv = (C[0,0] + C[1,1] + C[2,2] - (C[0,1] + C[0,2] + C[1,2]) + 3.0*(C[3,3] + C[4,4] + C[5,5])) / 15.0
    Gr = 15.0 / (4.0*(S[0,0] + S[1,1] + S[2,2]) - 4.0*(S[0,1] + S[0,2] + S[1,2]) + 3.0*(S[3,3] + S[4,4] + S[5,5]))
    return 0.5*(Bv + Br), 0.5*(Gv + Gr)


def rotate_voigt(C6, R):
    idx = [(0,0), (1,1), (2,2), (1,2), (0,2), (0,1)]
    C4 = np.zeros((3, 3, 3, 3))
    for p, (i, j) in enumerate(idx):
        for q, (k, l) in enumerate(idx):
            v = C6[p, q]
            for a, b in ((i, j), (j, i)):
                for c, d in ((k, l), (l, k)):
                    C4[a, b, c, d] = v
    C4p = np.einsum("pi,qj,rk,sl,ijkl->pqrs", R, R, R, R, C4)
    out = np.zeros((6, 6))
    for p, (i, j) in enumerate(idx):
        for q, (k, l) in enumerate(idx):
            out[p, q] = C4p[i, j, k, l]
    return out


def plane_stress_schur(C6_frame):
    ip = [0, 1, 5]
    op = [2, 3, 4]
    return C6_frame[np.ix_(ip, ip)] - C6_frame[np.ix_(ip, op)] @ inv(C6_frame[np.ix_(op, op)]) @ C6_frame[np.ix_(op, ip)]


def monoclinic_cell(a, b, c, beta_deg, mode="a_along_x"):
    beta = np.deg2rad(beta_deg)
    if mode == "a_along_x":
        return np.array([[a, 0.0, 0.0], [0.0, b, 0.0], [c*np.cos(beta), 0.0, c*np.sin(beta)]])
    return np.array([[a*np.sin(beta), 0.0, a*np.cos(beta)], [0.0, b, 0.0], [0.0, 0.0, c]])


def epi_energy(cell, C6, u_vec, v_vec, a_s, theta_s_deg=90.0, f_dev=0.0, f_iso=0.0, strain_type="small"):
    Xf = np.array(u_vec, dtype=float) @ cell
    Yf = np.array(v_vec, dtype=float) @ cell
    nX, nY = np.linalg.norm(u_vec), np.linalg.norm(v_vec)
    e1 = Xf / np.linalg.norm(Xf)
    e3 = np.cross(Xf, Yf); e3 /= np.linalg.norm(e3)
    e2 = np.cross(e3, e1)
    R = np.vstack([e1, e2, e3])
    Lf = np.column_stack([[np.dot(Xf, e1), np.dot(Xf, e2)], [np.dot(Yf, e1), np.dot(Yf, e2)]])
    th = np.deg2rad(theta_s_deg)
    Ls = np.column_stack([[a_s*nX, 0.0], [a_s*nY*np.cos(th), a_s*nY*np.sin(th)]])
    F2 = Ls @ inv(Lf)
    if strain_type == "green":
        E2 = 0.5 * (F2.T @ F2 - np.eye(2))
    elif strain_type == "hencky":
        vals, vecs = np.linalg.eigh(F2.T @ F2)
        E2 = vecs @ np.diag(0.5*np.log(vals)) @ vecs.T
    else:
        vals, vecs = np.linalg.eigh(F2.T @ F2)
        E2 = vecs @ np.diag(np.sqrt(vals) - 1.0) @ vecs.T
    e_iso = 0.5 * (E2[0, 0] + E2[1, 1])
    E_dev = E2 - e_iso * np.eye(2)
    gam_dev = np.sqrt((E2[0, 0] - E2[1, 1])**2 + (2.0*E2[0, 1])**2)
    E2_eff = e_iso*(1.0 - f_iso)*np.eye(2) + (1.0 - f_dev)*E_dev
    C2D = plane_stress_schur(rotate_voigt(C6, R))
    ev = np.array([E2_eff[0, 0], E2_eff[1, 1], 2.0*E2_eff[0, 1]])
    V_fu = abs(np.linalg.det(cell)) / 4.0
    E_meV = 0.5 * float(ev @ C2D @ ev) * V_fu * GPA_A3_TO_MEV
    return E_meV, gam_dev, e_iso


def eshelby_spheroid_energies(B, G, eV, gam, aspect_ratio, V_T=33.33):
    """Exact Mura (1987) spheroidal Eshelby inclusion energies (meV/f.u.) for dilatation eV and shear gam_xz."""
    nu = (3.0*B - 2.0*G) / (2.0*(3.0*B + G))
    if abs(aspect_ratio - 1.0) < 1e-9:
        S11 = (7.0 - 5.0*nu) / (15.0*(1.0 - nu))
        S12 = (5.0*nu - 1.0) / (15.0*(1.0 - nu))
        S13 = S31 = S12
        S33 = S11
        S1313 = (4.0 - 5.0*nu) / (15.0*(1.0 - nu))
    else:
        a = aspect_ratio
        def Delta(s): return (1.0 + s) * np.sqrt(a**2 + s)
        I1, _      = quad(lambda s: 2.0*np.pi*a / ((1.0 + s)*Delta(s)), 0.0, np.inf)
        I3, _      = quad(lambda s: 2.0*np.pi*a / ((a**2 + s)*Delta(s)), 0.0, np.inf)
        I11_raw, _ = quad(lambda s: 2.0*np.pi*a / ((1.0 + s)**2*Delta(s)), 0.0, np.inf)
        I13_raw, _ = quad(lambda s: 2.0*np.pi*a / ((1.0 + s)*(a**2 + s)*Delta(s)), 0.0, np.inf)
        I33_raw, _ = quad(lambda s: 2.0*np.pi*a / ((a**2 + s)**2*Delta(s)), 0.0, np.inf)
        c1 = 1.0 / (8.0*np.pi*(1.0 - nu))
        S11 = c1 * (3.0*I11_raw + (1.0 - 2.0*nu)*I1)
        S12 = c1 * (1.0*I11_raw - (1.0 - 2.0*nu)*I1)
        S13 = c1 * (a**2*I13_raw - (1.0 - 2.0*nu)*I1)
        S31 = c1 * (1.0*I13_raw - (1.0 - 2.0*nu)*I3)
        S33 = c1 * (3.0*a**2*I33_raw + (1.0 - 2.0*nu)*I3)
        S1313 = (1.0 / (16.0*np.pi*(1.0 - nu))) * ((1.0 + a**2)*I13_raw + (1.0 - 2.0*nu)*(I1 + I3))
    S_norm = np.array([[S11, S12, S13], [S12, S11, S13], [S31, S31, S33]])
    lam = B - 2.0*G/3.0
    C_norm = np.array([[lam + 2.0*G, lam, lam], [lam, lam + 2.0*G, lam], [lam, lam, lam + 2.0*G]])
    e_dil = np.array([eV/3.0, eV/3.0, eV/3.0])
    sig_dil = C_norm @ ((S_norm - np.eye(3)) @ e_dil)
    W_dil = -0.5 * float(sig_dil @ e_dil) * V_T * GPA_A3_TO_MEV
    W_sh  = 0.5 * G * (1.0 - 2.0*S1313) * (gam**2) * V_T * GPA_A3_TO_MEV
    return W_dil, W_sh


# =============================================================================
# 3. STIFF 3-STATE DETAILED-BALANCE COOLING SOLVER
# =============================================================================

def rate_matrix(T, Ttm, Ttf, dStm, dSfm, EbO, EbM, EbOM, N_eff):
    kBT = KB_MEV * T
    gT = dStm * (Ttm - T)
    gO = dStm * (Ttm - Ttf) + dSfm * (Ttf - T)
    gM = 0.0
    def pair_k(gi, gj, Eb):
        kf = NU_0 * np.exp(-min(N_eff*(Eb + max(0.0, gj - gi)) / kBT, 700.0))
        kr = NU_0 * np.exp(-min(N_eff*(Eb + max(0.0, gi - gj)) / kBT, 700.0))
        return kf, kr
    kTO, kOT = pair_k(gT, gO, EbO)
    kTM, kMT = pair_k(gT, gM, EbM)
    kOM, kMO = pair_k(gO, gM, EbOM)
    return np.array([
        [-(kTO + kTM),  kOT,           kMT],
        [  kTO,        -(kOT + kOM),   kMO],
        [  kTM,          kOM,         -(kMT + kMO)],
    ])


def solve_cooling_sdirk2(Tann, Tend, r, Ttm, Ttf, dStm, dSfm, EbO, EbM, EbOM, N_eff, nsteps=3000):
    """2-stage L-stable SDIRK2 (Alexander 1977) piecewise across thermodynamic crossings."""
    pts = sorted(set([Tann, Tend] + [T for T in (Ttm, Ttf) if Tend < T < Tann]), reverse=True)
    y = np.array([1.0, 0.0, 0.0])
    a = 1.0 - 1.0 / np.sqrt(2.0)
    I3 = np.eye(3)
    for seg in range(len(pts) - 1):
        Th, Tl = pts[seg], pts[seg + 1]
        nseg = max(200, int(nsteps * (Th - Tl) / (Tann - Tend)))
        Ts = np.linspace(Th, Tl, nseg + 1)
        for i in range(nseg):
            T0, T1 = Ts[i], Ts[i + 1]
            dt = (T0 - T1) / r
            Ts1 = T0 - a*(T0 - T1)
            As1 = rate_matrix(Ts1, Ttm, Ttf, dStm, dSfm, EbO, EbM, EbOM, N_eff)
            A1  = rate_matrix(T1,  Ttm, Ttf, dStm, dSfm, EbO, EbM, EbOM, N_eff)
            y1 = np.linalg.solve(I3 - a*dt*As1, y)
            rhs2 = y + (1.0 - a)*dt*(As1 @ y1)
            y = np.linalg.solve(I3 - a*dt*A1, rhs2)
            y = np.maximum(y, 0.0)
            y /= y.sum()
    return y


def solve_cooling_radau(Tann, Tend, r, Ttm, Ttf, dStm, dSfm, EbO, EbM, EbOM, N_eff):
    pts = sorted(set([Tann, Tend] + [T for T in (Ttm, Ttf) if Tend < T < Tann]), reverse=True)
    y = np.array([1.0, 0.0, 0.0])
    for seg in range(len(pts) - 1):
        Th, Tl = pts[seg], pts[seg + 1]
        sol = solve_ivp(
            lambda tau, yy: (rate_matrix(Th - tau, Ttm, Ttf, dStm, dSfm, EbO, EbM, EbOM, N_eff) / r) @ yy,
            [0.0, Th - Tl], y, method="Radau",
            jac=lambda tau, yy: rate_matrix(Th - tau, Ttm, Ttf, dStm, dSfm, EbO, EbM, EbOM, N_eff) / r,
            rtol=1e-10, atol=1e-13,
        )
        assert sol.success, f"Radau failed: {sol.message}"
        y = np.maximum(sol.y[:, -1], 0.0)
        y /= y.sum()
    return y


def cooling_rate_integral(T_lo, T_hi, Eb, N_eff):
    if T_hi <= T_lo:
        return 0.0
    val, _ = quad(lambda T: NU_0 * np.exp(-min(N_eff*Eb / (KB_MEV*T), 700.0)), T_lo, T_hi, epsrel=1e-10)
    return val


def compute_neff_bracket(Tann, Ttm, Ttf, dStm, dSfm, bset, rexp, N_ret_floor):
    ebO = MA_BARRIERS[bset]["T->O"]
    ebM = MA_BARRIERS[bset]["T->M"]
    ebOM = MA_BARRIERS[bset]["O->M"]
    T_hiM = min(Tann, Ttm)
    T_hiO = min(Tann, Ttf)
    # Downhill upper bound for O->M: G_O(T) > G_M(T) iff T < T_om = Ttf + (dStm/dSfm)*(Ttm - Ttf).
    # When Ttm < Ttf (so G_O < G_M at all T >= 300 K), O->M is thermodynamically uphill and T_hiOM < 300 K.
    T_om = Ttf + (dStm / dSfm) * (Ttm - Ttf)
    T_hiOM = min(Tann, Ttf, T_om)
    if T_hiO <= 300.0:
        return (np.nan, 0.0)
    N_lo = brentq(
        lambda N: np.log(max(cooling_rate_integral(300.0, T_hiM, ebM, N)
                             + cooling_rate_integral(300.0, T_hiOM, ebOM, N), 1e-300)) - np.log(rexp),
        1.0, 300.0
    )
    N_hi = brentq(
        lambda N: np.log(max(cooling_rate_integral(300.0, T_hiO, ebO, N), 1e-300)) - np.log(rexp),
        1.0, 300.0
    )
    return (max(N_ret_floor, N_lo), N_hi)


def eval_materlik_table_vi(dg_mt, dg_ft, dg_gb, w_clamp, w_clamp_f=0.0, tol=2.0, T_freeze=250.0, cap_lat_coeff=2.0):
    """Evaluate Stage I + IIa on all 22 observed rows of Materlik Table VI.
    cap_lat_coeff=2.0: Materlik isolated-cylinder / unbonded-GB limit (dg_GB = 2*dg_surf, dW_ad = 0).
    cap_lat_coeff=1.0: Bonded-GB limit for impinged capped films (dg_GB = dg_surf, dW_ad = dg_surf);
                       uncapped isolated nanoparticles/nanotubes keep 2.0/r.
    """
    n_ok = 0
    fails = []
    vh = MATERLIK_VOL_COMP["HZO"]
    xi_h_coeff = 2.0 + 2.0 * cap_lat_coeff
    h_max_cap = (xi_h_coeff*vh*dg_mt*JM2_A2_TO_MEV / (34.0 - w_clamp))/10.0 if 34.0 > w_clamp else np.inf
    denom_min = 10.0 - w_clamp_f
    h_min = (2.0*vh*(dg_ft - dg_gb)*JM2_A2_TO_MEV / denom_min)/10.0 if (dg_ft > dg_gb and denom_min > 0) else 0.0
    for comp, Tobs, h, r, capped, obs, ref in MATERLIK_TABLE_VI_EXP:
        vol = MATERLIK_VOL_COMP[comp]
        lc = cap_lat_coeff if capped else 2.0
        xi_tot = 0.0 if np.isinf(h) else (2.0/h + lc/r) / 10.0
        xi_tb  = 0.0 if np.isinf(h) else (2.0/h) / 10.0
        xi_lat = 0.0 if np.isinf(h) else (1.0/r) / 10.0
        dG1 = MATERLIK_BULK_DF[comp][900][0] - vol*dg_mt*JM2_A2_TO_MEV*xi_tot - (w_clamp if capped else 0.0)
        dFt_obs, dFf_obs = MATERLIK_BULK_DF[comp][Tobs]
        dFt_300, dFf_300 = MATERLIK_BULK_DF[comp][300]
        wcf = w_clamp_f if capped else 0.0
        dG2_obs = (dFf_obs - dFt_obs) + vol*JM2_A2_TO_MEV*(dg_ft*xi_tb - dg_gb*xi_lat) + wcf
        dG2_300 = (dFf_300 - dFt_300) + vol*JM2_A2_TO_MEV*(dg_ft*xi_tb - dg_gb*xi_lat) + wcf
        if dG1 > 0.0:
            pred = "m"
        elif Tobs >= 900:
            pred = "t"
        elif Tobs < T_freeze and dG2_300 > tol:
            pred = "t"
        elif dG2_obs > tol:
            pred = "t"
        elif dG2_obs >= -tol:
            pred = "f,t"
        else:
            pred = "f"
        if pred == obs:
            n_ok += 1
        else:
            fails.append((comp, Tobs, h, r, ref, pred, obs, dG1, dG2_obs))
    return n_ok, h_min, h_max_cap, fails


# =============================================================================
# 4. MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t0 = time.time()
    print("=" * 84)
    print("VERIFICATION SUITE FOR PC-000513 (REVISED): POLAR Pca21 SELECTION IN HAFNIA FILMS")
    print("=" * 84)

    # -------------------------------------------------------------------------
    # CHECK 1: THEOREM 1 — SURFACE-ENERGY CONVEX-HULL EXCLUSION & GB RESOLUTION
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Theorem 1: Surface-Energy Convex-Hull Exclusion & GB Commensurability")
    R_F_cases = {
        "PBE 0K (Manna 2026)":           MANNA_PBE_E0["F"] / MANNA_PBE_E0["T"],
        "PBE 0K (Ma & Liu 2023 Tab.S1)": MA_E0["PO"] / MA_E0["T"],
        "PBE 0K (Zhu 2024 Tab.1)":       84.3 / 166.2,
        "LDA 0K HfO2 (Materlik 2015)":   62.0 / 92.0,
        "LDA 300K HfO2 (Materlik 2015)": 59.0 / 78.0,
        "LDA 300K HZO (Materlik 2015)":  48.0 / 58.0,
        "LDA 300K ZrO2 (Materlik 2015)": 34.0 / 37.0,
    }
    R_F_min = min(R_F_cases.values())
    for k, v in R_F_cases.items():
        print(f"  Bulk R_F = dF_fm/dF_tm [{k:29s}]: {v:.4f}")

    scalings = [
        ("Fixed-volume",          {"M": 1.0, "F": 1.0, "T": 1.0}),
        ("Mass-conserving PBE",   {k: (MANNA_PBE_VOL[k]/MANNA_PBE_VOL["M"])**(2.0/3.0) for k in ("M","F","T")}),
        ("Mass-conserving LDA",   {k: (MATERLIK_LDA_VOL[k]/MATERLIK_LDA_VOL["M"])**(2.0/3.0) for k in ("M","F","T")}),
        ("Fixed-grain-vol PBE",   {k: (MANNA_PBE_VOL[k]/MANNA_PBE_VOL["M"]) for k in ("M","F","T")}),
    ]
    max_R_gamma_all = -np.inf
    for s_lbl, fac in scalings:
        for src, gd, pl in [("Wu 2020", WU_GAMMA, WU_PLANES), ("Batra 2016", BATRA_GAMMA, BATRA_PLANES)]:
            gm_m, gf_m, gt_m = gd["M"].mean()*fac["M"], gd["F"].mean()*fac["F"], gd["T"].mean()*fac["T"]
            assert gf_m > gm_m > gt_m, f"Expected orientation-averaged gf > gm > gt for {src}"
            R_avg = (gm_m - gf_m) / (gm_m - gt_m)
            best_R, best_p = -np.inf, None
            for i, p in enumerate(pl):
                gmi, gfi, gti = gd["M"][i]*fac["M"], gd["F"][i]*fac["F"], gd["T"][i]*fac["T"]
                if gfi < gmi and gti < gmi:
                    r = (gmi - gfi) / (gmi - gti)
                    if r > best_R:
                        best_R, best_p = r, p
            max_R_gamma_all = max(max_R_gamma_all, best_R)
            assert best_R < R_F_min, f"Convex-hull exclusion violated for {src} {s_lbl}"
            print(f"  {s_lbl:20s} | {src:10s}: mean R_gamma = {R_avg:+.4f}; max valid facet {best_p} R_gamma = {best_R:.4f} < {R_F_min:.4f} [EXCLUDED]")

    for comp, (gm, gf, gt) in MATERLIK_PHENOM_GAMMA.items():
        Rg = (gm - gf) / (gm - gt)
        RF = MATERLIK_BULK_DF[comp][300][1] / MATERLIK_BULK_DF[comp][300][0]
        print(f"  Materlik 2015 phenom [{comp:4s}]: R_gamma = {Rg:.4f} vs R_F(300K) = {RF:.4f} -> window = {Rg > RF}")
    assert max_R_gamma_all < 0.453 and R_F_min > 0.483

    dgamma_111_FT = WU_GAMMA["F"][6] - WU_GAMMA["T"][6]   # 1.40 - 1.13 = +0.27 J/m^2
    dF_FT_HZO_300 = MATERLIK_BULK_DF["HZO"][300][1] - MATERLIK_BULK_DF["HZO"][300][0]  # -10.0 meV/f.u.
    V_hzo_f = 33.2  # A^3/f.u. (Materlik 2015 Table III f-HZO: 132.8/4)
    dz_no_gb = (V_hzo_f * dgamma_111_FT * JM2_A2_TO_MEV / abs(dF_FT_HZO_300)) / 10.0  # nm
    print(f"  Shi 2026 top-surface T-invasion depth (HZO, 300 K): unassisted dz* = {dz_no_gb:.2f} nm")
    dz_loc_list = []
    for name, dg_mevA2, o_top in SHI_GB_DATA:
        dg_Jm2 = dg_mevA2 / JM2_A2_TO_MEV
        dF_gb_grain = -(2.0 * V_hzo_f / 100.0) * dg_mevA2   # D = 10 nm = 100 A
        dz_grain = (V_hzo_f * dgamma_111_FT * JM2_A2_TO_MEV / (abs(dF_FT_HZO_300) - dF_gb_grain)) / 10.0
        dF_gb_loc = -(V_hzo_f / 15.0) * dg_mevA2            # w = 1.5 nm = 15 A boundary zone
        dz_loc = (V_hzo_f * dgamma_111_FT * JM2_A2_TO_MEV / (abs(dF_FT_HZO_300) - dF_gb_loc)) / 10.0
        dz_loc_list.append(dz_loc)
        print(f"    {name:28s}: dgamma_GB={dg_Jm2:.3f} J/m^2 | dz*(D=10nm)={dz_grain:.2f} nm | dz*(w=1.5nm)={dz_loc:.2f} nm | Exp top O={o_top}")
    assert dz_loc_list[0] < dz_loc_list[1] < dz_loc_list[2] < dz_loc_list[3]
    print("  [PASS] Theorem 1 & GB commensurability verified.")

    # -------------------------------------------------------------------------
    # CHECK 2: THEOREM 2 — ANISOTROPIC ELASTICITY, LME->DME & ESHELBY CLAMPING
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] Theorem 2: 13-Component Anisotropic Elasticity, DME Breakdown & Eshelby Clamping")
    C_mats = {}
    for ph, params in MANNA_CIJ.items():
        C = build_voigt_6x6(params)
        C_mats[ph] = C
        eigs = np.linalg.eigvalsh(C)
        assert eigs[0] > 0.0
        Bh, Gh = voigt_hill_moduli(C)
        Bh_ref, Gh_ref = MANNA_HILL_REF[ph]
        assert abs(Bh - Bh_ref) < 0.15 and abs(Gh - Gh_ref) < 0.15
        print(f"  Born & Hill check [{ph:4s}]: min_eig={eigs[0]:5.1f} GPa | B_H={Bh:5.1f} (ref {Bh_ref}), G_H={Gh:5.1f} (ref {Gh_ref}) GPa")

    cell_M_ax = monoclinic_cell(5.138, 5.191, 5.311, 99.80, "a_along_x")
    cell_M_cz = monoclinic_cell(5.138, 5.191, 5.311, 99.80, "c_along_z")
    cell_F = np.diag([5.256, 5.045, 5.072])
    aT_rot = np.sqrt(2.0) * 3.584  # 5.0685 A in 45-deg rotated fluorite setting
    cell_T = np.diag([aT_rot, aT_rot, 5.191])
    assert abs(abs(np.linalg.det(cell_M_ax))/4.0 - MANNA_PBE_VOL["M"]) < 0.02
    assert abs(abs(np.linalg.det(cell_F))/4.0 - MANNA_PBE_VOL["F"]) < 0.02
    assert abs(abs(np.linalg.det(cell_T))/4.0 - MANNA_PBE_VOL["T"]) < 0.02

    orient_families = {
        "{001}": [("(001)", [1,0,0], [0,1,0]), ("(010)", [1,0,0], [0,0,1]), ("(100)", [0,1,0], [0,0,1])],
        "{110}": [("(110)", [1,-1,0], [0,0,1]), ("(101)", [1,0,-1], [0,1,0]), ("(10-1)", [1,0,1], [0,1,0]), ("(011)", [1,0,0], [0,1,-1])],
        "{111}": [
            ("(111)_p1",  [1,-1,0], [1,1,-2]), ("(111)_p2",  [0,1,-1], [-2,1,1]), ("(111)_p3",  [-1,0,1], [1,-2,1]),
            ("(11-1)_p1", [1,-1,0], [1,1,2]),  ("(11-1)_p2", [0,1,1],  [-2,1,-1]), ("(11-1)_p3", [1,0,1],  [1,-2,-1]),
        ],
    }
    for lbl, u, v in orient_families["{111}"]:
        n = np.array([1, 1, 1]) if "11-1" not in lbl else np.array([1, 1, -1])
        assert np.dot(n, u) == 0 and np.dot(n, v) == 0 and np.dot(u, v) == 0

    for fam in ["{001}", "{110}", "{111}"]:
        m_res = [(epi_energy(cell_M_ax, C_mats["M"], u, v, 5.15, 90.0), lbl) for lbl, u, v in orient_families[fam]]
        f_res = [(epi_energy(cell_F, C_mats["F"], u, v, 5.15, 90.0), lbl) for lbl, u, v in orient_families[fam]]
        mb = min(m_res, key=lambda x: x[0][0])
        fb = min(f_res, key=lambda x: x[0][0])
        dE = (MANNA_PBE_E0["F"] + fb[0][0]) - mb[0][0]
        print(f"  YSZ LME {fam}: M_best={mb[1]:8s} E={mb[0][0]:5.1f} (gam_dev={mb[0][1]*100:5.2f}%) | F_best={fb[1]:8s} E={MANNA_PBE_E0['F']+fb[0][0]:5.1f} (gam_dev={fb[0][1]*100:4.2f}%) | dE(F-M)={dE:+6.1f} meV/f.u.")
        if fam == "{001}":
            assert dE > 90.0
        else:
            assert dE < -40.0

    for fam in ["{110}", "{111}"]:
        def dE_FM(a_s, th_s=90.0, f_dev=0.0, f_iso=0.0, cellM=cell_M_ax, dE0=83.4, stype="small"):
            eM = min(epi_energy(cellM, C_mats["M"], u, v, a_s, th_s, f_dev, f_iso, stype)[0] for _, u, v in orient_families[fam])
            eF = min(dE0 + epi_energy(cell_F, C_mats["F"], u, v, a_s, th_s, f_dev, f_iso, stype)[0] for _, u, v in orient_families[fam])
            return eF - eM
        a_lo = brentq(lambda a: dE_FM(a), 4.75, 5.15)
        a_hi = brentq(lambda a: dE_FM(a), 5.15, 5.45)
        dth_c = brentq(lambda d: max(dE_FM(5.15, 90.0 + d), dE_FM(5.15, 90.0 - d)), 0.0, 10.0)
        f_rel_0K   = brentq(lambda f: dE_FM(5.15, 90.0, f, f, cell_M_ax, 83.4), 0.0, 1.0)
        f_rel_0Kcz = brentq(lambda f: dE_FM(5.15, 90.0, f, f, cell_M_cz, 83.4), 0.0, 1.0)
        f_rel_HZO  = brentq(lambda f: dE_FM(5.15, 90.0, f, f, cell_M_ax, 48.0), 0.0, 1.0)
        f_rel_1200 = brentq(lambda f: dE_FM(5.15, 90.0, f, f, cell_M_ax, 28.0), 0.0, 1.0)
        f_dev_0K   = brentq(lambda f: dE_FM(5.15, 90.0, f, 0.0, cell_M_ax, 83.4), 0.0, 1.0)
        dE_pure_areal_0K   = dE_FM(5.15, 90.0, 1.0, 0.0, cell_M_ax, 83.4)
        dE_pure_areal_1200 = dE_FM(5.15, 90.0, 1.0, 0.0, cell_M_ax, 28.0)
        print(f"  {fam} LME a_s window=[{a_lo:.3f}, {a_hi:.3f}] A, |dtheta_s|<{dth_c:.2f} deg")
        print(f"  {fam} DME uniform f_rel*: 0K={f_rel_0K*100:.1f}% (c||z {f_rel_0Kcz*100:.1f}%), HZO-300K={f_rel_HZO*100:.1f}%, 1200K-QSCP={f_rel_1200*100:.1f}%")
        print(f"  {fam} pure dev-relax f_dev*(0K)={f_dev_0K*100:.1f}% | pure areal clamp dE(0K)={dE_pure_areal_0K:+.1f}, dE(1200K)={dE_pure_areal_1200:+.1f} meV/f.u.")
        assert 0.20 < f_rel_0K < 0.26 and 0.50 < f_rel_1200 < 0.60

    # Residual {111} DME elastic penalty dU_el(M - T) on YSZ (a_s=5.15 A):
    dStm_hzo = (MATERLIK_BULK_DF["HZO"][300][0] - MATERLIK_BULK_DF["HZO"][900][0]) / 600.0  # 0.0400 meV/f.u./K
    dSfm_hzo = (MATERLIK_BULK_DF["HZO"][300][1] - MATERLIK_BULK_DF["HZO"][900][1]) / 600.0  # 0.003333 meV/f.u./K
    dStf_hzo = dStm_hzo - dSfm_hzo                                                          # 0.036667 meV/f.u./K
    T_tm_bulk_hzo = 300.0 + MATERLIK_BULK_DF["HZO"][300][0] / dStm_hzo                      # 1750.0 K
    T_tf_bulk_hzo = 300.0 + (MATERLIK_BULK_DF["HZO"][300][0] - MATERLIK_BULK_DF["HZO"][300][1]) / dStf_hzo  # 572.73 K
    print("  {111} DME residual elastic penalty dU_el(M-T) on YSZ (a_s=5.15 A) & HZO T_tm^eff:")
    dU_dme50 = None
    dU_dme60 = None
    for f_rel in (0.0, 0.3, 0.5, 0.6, 0.7, 0.8):
        uM = min(epi_energy(cell_M_ax, C_mats["M"], u, w, 5.15, 90.0, f_rel, f_rel)[0] for _, u, w in orient_families["{111}"])
        uT = min(epi_energy(cell_T,    C_mats["T"], u, w, 5.15, 90.0, f_rel, f_rel)[0] for _, u, w in orient_families["{111}"])
        dU = uM - uT
        if abs(f_rel - 0.5) < 1e-9:
            dU_dme50 = dU
        if abs(f_rel - 0.6) < 1e-9:
            dU_dme60 = dU
        print(f"    f_rel={f_rel*100:4.0f}%: u_el(M)={uM:6.2f}, u_el(T)={uT:5.2f}, dU(M-T)={dU:+6.2f} meV/f.u. -> T_tm^eff={T_tm_bulk_hzo - dU/dStm_hzo:7.1f} K")
    assert 36.0 < dU_dme50 < 37.0 and 23.0 < dU_dme60 < 24.0

    # Eshelby inclusion clamping energy & residual shear requirement audit:
    eV_TM = (MANNA_PBE_VOL["M"] - MANNA_PBE_VOL["T"]) / MANNA_PBE_VOL["T"]
    eV_TF = (MANNA_PBE_VOL["F"] - MANNA_PBE_VOL["T"]) / MANNA_PBE_VOL["T"]
    gam_TM = np.tan(np.deg2rad(9.80))
    W_DIL_HFO2 = (2.0*101.2*211.0 / (3.0*211.0 + 4.0*101.2)) * (eV_TM**2) * MANNA_PBE_VOL["T"] * GPA_A3_TO_MEV
    W_DIL_TF   = (2.0*101.2*211.0 / (3.0*211.0 + 4.0*101.2)) * (eV_TF**2) * MANNA_PBE_VOL["T"] * GPA_A3_TO_MEV
    for mlbl, (B, G) in [("DFT m-HfO2 Hill", MANNA_HILL_REF["M"]), ("Exp Dole 1977", DOLE_EXP_MODULI), ("DFT t-HfO2 Hill", MANNA_HILL_REF["T"])]:
        w_dil_exact = (2.0*G*B / (3.0*B + 4.0*G)) * (eV_TM**2) * MANNA_PBE_VOL["T"] * GPA_A3_TO_MEV
        wd_vals, ws_vals = [], []
        for ar in (0.25, 0.50, 1.00, 2.00):
            wd_M, ws_M = eshelby_spheroid_energies(B, G, eV_TM, gam_TM, ar)
            wd_F, _    = eshelby_spheroid_energies(B, G, eV_TF, 0.0, ar)
            assert abs(wd_M - w_dil_exact) < 1e-6
            assert abs(wd_M / wd_F - (eV_TM / eV_TF)**2) < 1e-9
            wd_vals.append(wd_M); ws_vals.append(ws_M)
        print(f"  Eshelby [{mlbl:15s}]: W_dil(T->M)={wd_vals[0]:5.2f} meV/f.u. (27.0x W_dil(T->F)={wd_vals[0]/(eV_TM/eV_TF)**2:.2f}); W_sh(h/D=0.25..2)={ws_vals[0]:.1f}..{ws_vals[-1]:.1f} meV/f.u.")
    # Residual shear fraction (1-eta_twin) needed if shear alone bridged 1281.2 K -> 900 K (+15.25 meV/f.u.):
    extra_900 = (T_tm_bulk_hzo - 900.0)*dStm_hzo - W_DIL_HFO2  # 15.2465 meV/f.u.
    extra_860 = (T_tm_bulk_hzo - 860.0)*dStm_hzo - W_DIL_HFO2  # 16.8465 meV/f.u.
    _, ws_025 = eshelby_spheroid_energies(211.0, 101.2, eV_TM, gam_TM, 0.25)
    _, ws_200 = eshelby_spheroid_energies(211.0, 101.2, eV_TM, gam_TM, 2.00)
    print(f"  Shear bridge audit (if bulk xi=0): 900 K needs +{extra_900:.2f} meV/f.u. (1-eta_twin = {np.sqrt(extra_900/ws_200):.3f}-{np.sqrt(extra_900/ws_025):.3f}); 860 K needs +{extra_860:.2f} meV/f.u. ({np.sqrt(extra_860/ws_200):.3f}-{np.sqrt(extra_860/ws_025):.3f})")
    print("  [PASS] Theorem 2 verified.")

    # -------------------------------------------------------------------------
    # CHECK 3: THEOREM 3 — V_O^{2+} CONVEX-HULL EXCLUSION & HOLE CEILING
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] Theorem 3: V_O^{2+} Convex-Hull Exclusion & Interfacial-Hole Ceiling")
    c_ref = 3.125  # O-site % (1/32 O atoms)
    for e_lbl, e_T in [("Zhu 2024 Tab.1 (T=166.2)", 166.2), ("Ma & Liu 2023 Tab.S1 (T=166.3)", 166.3)]:
        s_PO3 = (MA_VO2_3125["PO_c-3"] - MA_E0["PO"]) / c_ref
        s_Ta  = (MA_VO2_3125["T_a"]    - e_T) / c_ref
        R_Vo2 = s_PO3 / s_Ta
        R_E_Ma = MA_E0["PO"] / e_T
        c_T_eq_PO = (e_T - MA_E0["PO"]) / (s_PO3 - s_Ta)
        c_T_eq_M  = -e_T / s_Ta
        c_PO_eq_M = -MA_E0["PO"] / s_PO3
        assert R_Vo2 < R_E_Ma and c_T_eq_PO < c_T_eq_M < c_PO_eq_M
        print(f"  {e_lbl:31s}: s_PO3={s_PO3:.2f}, s_Ta={s_Ta:.2f} => R_Vo2={R_Vo2:.4f} < R_E={R_E_Ma:.4f} | crossings: T<PO@{c_T_eq_PO:.2f}%, T<M@{c_T_eq_M:.2f}% < PO<M@{c_PO_eq_M:.2f}%")
    s_PO4_M4 = ((MA_VO2_3125["PO_b-4"] - MA_VO2_3125["M_a-4"]) - MA_E0["PO"]) / c_ref
    c_4fold  = -MA_E0["PO"] / s_PO4_M4
    R_He3 = HE2021_DEP["PO_3"] / HE2021_DEP["T"]
    assert R_He3 < 84.3 / 166.3 and HE2021_DEP["Pbca"] > HE2021_DEP["PO_4"]
    print(f"  4-fold restriction artifact crossing: {c_4fold:.2f}% | He 2021 Tab.S1: dE_P(PO-3)/dE_P(T) = {R_He3:.4f} < 0.5069; Pbca ({HE2021_DEP['Pbca']}) > PO-4 ({HE2021_DEP['PO_4']} eV)")

    V_fu_cm3 = MANNA_PBE_VOL["F"] * 1e-24
    n_min = LI2025_HOLE_WINDOW[0] / V_fu_cm3
    n_max = LI2025_HOLE_WINDOW[1] / V_fu_cm3
    hc_lo = ((1.0/26e-16) * V_fu_cm3 / LI2025_HOLE_WINDOW[0]) * 1e7
    hc_md = ((2.0/26e-16) * V_fu_cm3 / LI2025_HOLE_WINDOW[0]) * 1e7
    hc_hi = ((4.0/26e-16) * V_fu_cm3 / LI2025_HOLE_WINDOW[0]) * 1e7
    assert 0.80 < hc_lo < 0.82 and 1.60 < hc_md < 1.64 and 3.20 < hc_hi < 3.26
    print(f"  Li 2025 Fig.1b inset hole window: {n_min:.2e}-{n_max:.2e} cm^-3 (16-26 cat% acceptors) | h_c^hole = {hc_lo:.2f} / {hc_md:.2f} / {hc_hi:.2f} nm")
    print("  [PASS] Theorem 3 verified.")

    # -------------------------------------------------------------------------
    # CHECK 4: STAGE I + IIa THICKNESS BENCHMARK & FULL 16-VARIANT SENSITIVITY
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Stage I + IIa Materlik Table VI Benchmark (Full 16-Variant Sensitivity Matrix)")
    DG_MT_BATRA_MEAN = BATRA_GAMMA["M"].mean() - BATRA_GAMMA["T"].mean()  # 0.2300 J/m^2
    DG_MT_BATRA_111  = BATRA_111_MT[0] - BATRA_111_MT[1]                  # 0.1300 J/m^2
    DG_MT_WU_MEAN    = WU_GAMMA["M"].mean() - WU_GAMMA["T"].mean()        # 0.1157 J/m^2
    DG_MT_WU_111     = WU_GAMMA["M"][6] - WU_GAMMA["T"][6]                # 0.0800 J/m^2
    DG_FT_WU_111     = WU_GAMMA["F"][6] - WU_GAMMA["T"][6]                # 0.2700 J/m^2
    DG_FT_WU_MEAN    = WU_GAMMA["F"].mean() - WU_GAMMA["T"].mean()        # 0.4557 J/m^2
    DG_FT_BATRA_MEAN = BATRA_GAMMA["F"].mean() - BATRA_GAMMA["T"].mean()  # 0.5800 J/m^2
    DG_GB_60         = 16.1 / JM2_A2_TO_MEV                               # 0.2580 J/m^2
    DG_GB_38         =  7.4 / JM2_A2_TO_MEV                               # 0.1186 J/m^2
    DG_GB_30         =  0.8 / JM2_A2_TO_MEV                               # 0.0128 J/m^2

    # Reference Materlik (2015) own fitted model score directly from Table VI energies:
    ph_labels = ("m", "o", "f", "t", "c")
    mat_strict4 = sum(ph_labels[int(np.argmin(ev[:4]))] == row[5] for ev, row in zip(MATERLIK_OWN_ENERGIES, MATERLIK_TABLE_VI_EXP))
    mat_partial4 = sum((ph_labels[int(np.argmin(ev[:4]))] == row[5]) or (row[5] == "f,t" and ph_labels[int(np.argmin(ev[:4]))] in ("f", "t"))
                       for ev, row in zip(MATERLIK_OWN_ENERGIES, MATERLIK_TABLE_VI_EXP))
    mat_band2 = sum(("f,t" if (ph_labels[int(np.argmin(ev[:4]))] in ("f", "t") and abs(ev[2] - ev[3]) <= 2) else ph_labels[int(np.argmin(ev[:4]))]) == row[5]
                    for ev, row in zip(MATERLIK_OWN_ENERGIES, MATERLIK_TABLE_VI_EXP))
    assert mat_strict4 == 18 and mat_partial4 == 19 and mat_band2 == 17
    print(f"  Materlik (2015) own fitted model (gamma_f < gamma_m): {mat_partial4}/22 (counting 7.0nm t->f,t; {mat_strict4}/22 strict boldface 4-ph; {mat_band2}/22 uniform +-2 meV band)")

    # Baseline windows across compositions (Batra mean 0.230, Wu(111) 0.270, 38deg GB, W_dil 18.75):
    for comp in ("HfO2", "HZO", "ZrO2"):
        vol = MATERLIK_VOL_COMP[comp]
        dF_tm_900 = MATERLIK_BULK_DF[comp][900][0]
        dF_tf_300 = MATERLIK_BULK_DF[comp][300][0] - MATERLIK_BULK_DF[comp][300][1]
        h_max_uncl = (6.0 * vol * DG_MT_BATRA_MEAN * JM2_A2_TO_MEV / dF_tm_900) / 10.0
        h_max_cap  = (6.0 * vol * DG_MT_BATRA_MEAN * JM2_A2_TO_MEV / max(dF_tm_900 - W_DIL_HFO2, 1e-6)) / 10.0 if dF_tm_900 > W_DIL_HFO2 else np.inf
        h_min_avg  = (2.0 * vol * (DG_FT_WU_111 - DG_GB_38) * JM2_A2_TO_MEV / dF_tf_300) / 10.0
        print(f"  Baseline window [{comp:4s}, 900K->300K]: h_min={h_min_avg:4.1f} nm | h_max(uncapped)={h_max_uncl:5.1f} nm | h_max(capped)={h_max_cap:5.1f} nm")

    sensitivity_specs = [
        ("1. Baseline (Batra mean 0.230, Wu(111) 0.270, 38deg, 18.75)", DG_MT_BATRA_MEAN, DG_FT_WU_111,    DG_GB_38, W_DIL_HFO2, 0.0,      2.0, 21),
        ("2. Baseline + W_dil(T->F)=0.69 meV in Stage IIa",             DG_MT_BATRA_MEAN, DG_FT_WU_111,    DG_GB_38, W_DIL_HFO2, W_DIL_TF, 2.0, 21),
        ("3. Consistent Wu(111) (0.080, 0.270, 38deg, 18.75)",          DG_MT_WU_111,     DG_FT_WU_111,    DG_GB_38, W_DIL_HFO2, 0.0,      2.0, 13),
        ("4. Wu mean dg_mt (0.116, Wu(111) 0.270, 38deg, 18.75)",       DG_MT_WU_MEAN,    DG_FT_WU_111,    DG_GB_38, W_DIL_HFO2, 0.0,      2.0, 18),
        ("5. Batra(111) dg_mt (0.130, Wu(111) 0.270, 38deg, 18.75)",    DG_MT_BATRA_111,  DG_FT_WU_111,    DG_GB_38, W_DIL_HFO2, 0.0,      2.0, 18),
        ("6. Consistent Wu mean (0.116, 0.456, 38deg, 18.75)",          DG_MT_WU_MEAN,    DG_FT_WU_MEAN,   DG_GB_38, W_DIL_HFO2, 0.0,      2.0, 14),
        ("7. Consistent Batra mean (0.230, 0.580, 38deg, 18.75)",       DG_MT_BATRA_MEAN, DG_FT_BATRA_MEAN,DG_GB_38, W_DIL_HFO2, 0.0,      2.0, 16),
        ("8. 60deg commensurate GB (0.230, 0.270, 0.258, 18.75)",       DG_MT_BATRA_MEAN, DG_FT_WU_111,    DG_GB_60, W_DIL_HFO2, 0.0,      2.0, 16),
        ("9. 30deg poorly comm. GB (0.230, 0.270, 0.013, 18.75)",       DG_MT_BATRA_MEAN, DG_FT_WU_111,    DG_GB_30, W_DIL_HFO2, 0.0,      2.0, 18),
        ("10. No GB (0.230, 0.270, 0.000, 18.75)",                      DG_MT_BATRA_MEAN, DG_FT_WU_111,    0.0,      W_DIL_HFO2, 0.0,      2.0, 16),
        ("11. 34.0 meV/f.u. clamp (0.230, 0.270, 38deg, 34.00)",        DG_MT_BATRA_MEAN, DG_FT_WU_111,    DG_GB_38, 34.0,       0.0,      2.0, 16),
        ("12. Dole 1977 exp clamp (0.230, 0.270, 38deg, 20.46)",        DG_MT_BATRA_MEAN, DG_FT_WU_111,    DG_GB_38, 20.46,      0.0,      2.0, 17),
        ("13. Soft t-matrix clamp (0.230, 0.270, 38deg, 13.38)",        DG_MT_BATRA_MEAN, DG_FT_WU_111,    DG_GB_38, 13.38,      0.0,      2.0, 20),
        ("14. Unclamped W_clamp=0 (0.230, 0.270, 38deg, 0.00)",         DG_MT_BATRA_MEAN, DG_FT_WU_111,    DG_GB_38, 0.0,        0.0,      2.0, 16),
        ("15. Bonded-GB Stage I Batra (xi=2/h+1/r capped, 18.75)",      DG_MT_BATRA_MEAN, DG_FT_WU_111,    DG_GB_38, W_DIL_HFO2, 0.0,      1.0, 20),
        ("16. Bonded-GB Stage I Wu mean (xi=2/h+1/r capped, 18.75)",    DG_MT_WU_MEAN,    DG_FT_WU_111,    DG_GB_38, W_DIL_HFO2, 0.0,      1.0, 13),
    ]
    print(f"  {'Sensitivity Variant':60s} | {'Score':>5s} | {'HZO [h_min, h_max]':>18s}")
    for lbl, dmt, dft, dgb, wc, wcf, lc, exp_sc in sensitivity_specs:
        sc, hmin, hmax, fl = eval_materlik_table_vi(dmt, dft, dgb, wc, wcf, cap_lat_coeff=lc)
        assert sc == exp_sc, f"Expected {exp_sc}/22 for {lbl}, got {sc}/22"
        print(f"  {lbl:60s} | {sc:2d}/22 | [{hmin:4.1f}, {hmax:5.1f}] nm")

    print("  Dopant Stage-II O->T cutoff slope |alpha_tm - alpha_fm| vs Park (2017) Fig. 6:")
    diff_slopes = []
    for dop, atm, afm, p17, src in DOPANT_SLOPES:
        d_ot = abs(atm - afm)
        amp = 1.0 / (1.0 - afm / atm)
        diff_slopes.append(d_ot)
        print(f"    {dop:2s}: alpha_tm={atm:+6.2f}, alpha_fm={afm:+5.2f} | |diff|={d_ot:5.2f} meV/f.u./% (amp={amp:.2f}x) | Exp: {p17}")
    assert diff_slopes[0] > diff_slopes[1] > diff_slopes[2] > diff_slopes[3]
    print("  [PASS] Stage I + IIa sensitivity matrix (13/22-21/22) & dopant ordering verified.")

    # -------------------------------------------------------------------------
    # CHECK 5: DERIVED STAGE IIb EFFECTIVE TEMPERATURES, 1281 K AUDIT & N_eff
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] Stage IIb: Derived Effective Temperatures, 1281 K Rerun & N_eff Audit")
    for comp in ("HfO2", "HZO", "ZrO2"):
        t3, f3 = MATERLIK_BULK_DF[comp][300]
        t9, f9 = MATERLIK_BULK_DF[comp][900]
        dStm = (t3 - t9) / 600.0
        dSfm = (f3 - f9) / 600.0
        T_tm = 300.0 + t3 / dStm
        T_tf = 300.0 + (t3 - f3) / (dStm - dSfm)
        dT_dil = W_DIL_HFO2 / dStm
        print(f"  Bulk [{comp:4s}]: dS_tm={dStm:.4f}, dS_fm={dSfm:.4f} meV/f.u./K | T_tm={T_tm:6.1f} K, T_tf={T_tf:5.1f} K | T_tm^dil={T_tm-dT_dil:6.1f} K (shift -{dT_dil:.1f} K)")
    dS_tm_HfO2 = (78.0 - 52.0) / 600.0
    assert abs(dS_tm_HfO2 - 0.0441) / 0.0441 < 0.02

    # Exact Stage I + Stage IIa derived effective temperatures for HZO (h=10 nm, r=5 nm):
    V_hzo = MATERLIK_VOL_COMP["HZO"]  # 33.4 A^3/f.u.
    T_tm_dil_hzo = T_tm_bulk_hzo - W_DIL_HFO2 / dStm_hzo  # 1281.16 K
    assert abs(T_tm_dil_hzo - 1281.16) < 0.1

    def derive_Ttm(h_nm, r_nm, dg_mt, w_cl, lat_coeff=2.0):
        xi_tot = 0.0 if np.isinf(h_nm) else (2.0/h_nm + lat_coeff/r_nm) / 10.0
        dE_surf = V_hzo * dg_mt * JM2_A2_TO_MEV * xi_tot
        return T_tm_bulk_hzo - (w_cl + dE_surf) / dStm_hzo, dE_surf

    def derive_Ttf(h_nm, r_nm, n_free_surf, dg_ft, dg_gb, w_cl_f=0.0):
        xi_tb  = 0.0 if np.isinf(h_nm) else (n_free_surf / h_nm) / 10.0
        xi_lat = 0.0 if np.isinf(r_nm) else (1.0 / r_nm) / 10.0
        dE_int = V_hzo * JM2_A2_TO_MEV * (dg_ft * xi_tb - dg_gb * xi_lat) + w_cl_f
        return T_tf_bulk_hzo - dE_int / dStf_hzo, dE_int

    Ttm_10_wu,     dE_10_wu     = derive_Ttm(10.0, 5.0, DG_MT_WU_MEAN,    W_DIL_HFO2)                 # 919.3 K
    Ttm_9_wu,      dE_9_wu      = derive_Ttm( 9.0, 4.5, DG_MT_WU_MEAN,    W_DIL_HFO2)                 # 879.1 K
    Ttm_10_wu111,  dE_10_wu111  = derive_Ttm(10.0, 5.0, DG_MT_WU_111,     W_DIL_HFO2)                 # 1031.0 K
    Ttm_10_batra,  dE_10_batra  = derive_Ttm(10.0, 5.0, DG_MT_BATRA_MEAN, W_DIL_HFO2)                 # 562.0 K
    Ttm_14_batra,  dE_14_batra  = derive_Ttm(14.0, 7.0, DG_MT_BATRA_MEAN, W_DIL_HFO2)                 # 767.4 K
    Ttm_hmax_bat,  _            = derive_Ttm(18.9, 9.45,DG_MT_BATRA_MEAN, W_DIL_HFO2)                 # 900.6 K
    Ttm_10_bat_sh, dE_10_bat_sh = derive_Ttm(10.0, 5.0, DG_MT_BATRA_MEAN, W_DIL_HFO2, lat_coeff=1.0)  # 801.7 K
    Ttm_10_wu_sh,  dE_10_wu_sh  = derive_Ttm(10.0, 5.0, DG_MT_WU_MEAN,    W_DIL_HFO2, lat_coeff=1.0)  # 1039.9 K
    Ttm_dme50                   = T_tm_bulk_hzo - dU_dme50 / dStm_hzo                                 # 839.3 K
    Ttm_dme60_wu                = T_tm_bulk_hzo - (dU_dme60 + dE_10_wu) / dStm_hzo                    # 805.4 K

    Ttf_rta10_38,  _ = derive_Ttf(10.0, 5.0, 2, DG_FT_WU_111, DG_GB_38)                 # 400.5 K
    Ttf_rta14_38,  _ = derive_Ttf(14.0, 7.0, 2, DG_FT_WU_111, DG_GB_38)                 # 449.7 K
    Ttf_pld10_60s1,_ = derive_Ttf(10.0, 5.0, 1, DG_FT_WU_111, DG_GB_60)                 # 712.5 K
    Ttf_pld10_60s0,_ = derive_Ttf(10.0, 5.0, 0, DG_FT_WU_111, DG_GB_60)                 # 866.0 K
    Ttf_pld10_30s1,_ = derive_Ttf(10.0, 5.0, 1, DG_FT_WU_111, 0.0)                      # 419.2 K
    Ttf_pld10_60s1_wf, _ = derive_Ttf(10.0, 5.0, 1, DG_FT_WU_111, DG_GB_60, W_DIL_TF)   # 693.6 K
    Ttf_pld10_60_core, _ = derive_Ttf(10.0, 1.5, 1, DG_FT_WU_111, DG_GB_60)             # 1396.9 K (w=1.5nm zone)

    print("  Derived HZO T_tm^eff(h,r) from Stage I (W_dil=18.75 + grain surface energy):")
    print(f"    Pure W_dil only (xi=0):             T_tm = {T_tm_dil_hzo:6.1f} K (dE_surf= 0.00 meV/f.u.)")
    print(f"    10nm Wu(111) + W_dil (2/h+2/r):     T_tm = {Ttm_10_wu111:6.1f} K (dE_surf={dE_10_wu111:5.2f} meV/f.u.)")
    print(f"    10nm Wu mean + W_dil (2/h+2/r):     T_tm = {Ttm_10_wu:6.1f} K (dE_surf={dE_10_wu:5.2f} meV/f.u.) | 9nm: {Ttm_9_wu:.1f} K")
    print(f"    10nm Batra mean + W_dil (2/h+2/r):  T_tm = {Ttm_10_batra:6.1f} K (dE_surf={dE_10_batra:5.2f} meV/f.u.) | 14nm: {Ttm_14_batra:.1f} K | h_max(18.9nm): {Ttm_hmax_bat:.1f} K")
    print(f"    10nm Bonded-GB (2/h+1/r) Batra/Wu:  T_tm = {Ttm_10_bat_sh:6.1f} K (dE_surf={dE_10_bat_sh:5.2f}) | Wu: {Ttm_10_wu_sh:6.1f} K (dE_surf={dE_10_wu_sh:5.2f} meV/f.u.)")
    print(f"    PLD {{111}} DME f_rel=50% only:      T_tm = {Ttm_dme50:6.1f} K (dU_el  ={dU_dme50:5.2f}) | DME-60%+Wu10nm: {Ttm_dme60_wu:6.1f} K")
    print("  Derived HZO T_tf^eff(h,r) from Stage IIa:")
    print(f"    Bulk HZO: {T_tf_bulk_hzo:.1f} K | RTA 10nm (2 free surf, 38deg GB): {Ttf_rta10_38:.1f} K | RTA 14nm: {Ttf_rta14_38:.1f} K")
    print(f"    PLD 10nm 60deg GB: 1 free top surf = {Ttf_pld10_60s1:.1f} K ({Ttf_pld10_60s1_wf:.1f} K w/ W_dil_F); interior (0 surf) = {Ttf_pld10_60s0:.1f} K; w=1.5nm core = {Ttf_pld10_60_core:.1f} K")
    print(f"    PLD 10nm 30deg incomm. GB (1 free top surf): {Ttf_pld10_30s1:.1f} K (top 5.59 nm < 300 K)")

    # 10-year room-temperature retention floor:
    N_ret_Vo2  = np.log(TEN_YR_S * NU_0) * KB_MEV * 300.0 / MA_BARRIERS["Vo2_PBE"]["O->M"]
    N_ret_pris = np.log(TEN_YR_S * NU_0) * KB_MEV * 300.0 / MA_BARRIERS["pristine_PBE"]["O->M"]
    print(f"  10-yr retention floor at 300 K: N_eff >= {N_ret_Vo2:.2f} f.u. (V_O2+) | >= {N_ret_pris:.2f} f.u. (pristine)")
    assert 22.0 < N_ret_Vo2 < 23.0 and 14.5 < N_ret_pris < 15.5

    # Exact Reviewer Point 1 rerun: T_tm = 1281.16 K vs previous 900/860 K at N_eff = 52 (SDIRK2 & Radau):
    print("\n  Exact Reviewer Point 1 Rerun: Pure W_dil (T_tm=1281.2 K, T_hiM=T_ann) vs Previous Assumed (900/860 K) at N_eff = 52:")
    rerun_cases = [
        ("RTA HZO PBE  (50 K/s, T_tf=573 K)",     1073.0,  900.0, T_tm_dil_hzo, 573.0, "Vo2_PBE",  50.0,  0.942, 0.608),
        ("RTA HZO SCAN (50 K/s, T_tf=573 K)",     1073.0,  900.0, T_tm_dil_hzo, 573.0, "Vo2_SCAN", 50.0,  0.917, 0.913),
        ("PLD DME PBE  (0.167 K/s, T_tf=800 K)",  1023.0,  860.0, T_tm_dil_hzo, 800.0, "Vo2_PBE",  0.167, 0.775, 0.000),
        ("PLD DME SCAN (0.167 K/s, T_tf=800 K)",  1023.0,  860.0, T_tm_dil_hzo, 800.0, "Vo2_SCAN", 0.167, 0.948, 0.731),
    ]
    for lbl, Tann, Ttm_old, Ttm_new, Ttf, bset, rexp, exp_old, exp_new in rerun_cases:
        ebO, ebM, ebOM = MA_BARRIERS[bset]["T->O"], MA_BARRIERS[bset]["T->M"], MA_BARRIERS[bset]["O->M"]
        y_old_S = solve_cooling_sdirk2(Tann, 300.0, rexp, Ttm_old, Ttf, dStm_hzo, dSfm_hzo, ebO, ebM, ebOM, 52.0, nsteps=3000)
        y_old_R = solve_cooling_radau( Tann, 300.0, rexp, Ttm_old, Ttf, dStm_hzo, dSfm_hzo, ebO, ebM, ebOM, 52.0)
        y_new_S = solve_cooling_sdirk2(Tann, 300.0, rexp, Ttm_new, Ttf, dStm_hzo, dSfm_hzo, ebO, ebM, ebOM, 52.0, nsteps=3000)
        y_new_R = solve_cooling_radau( Tann, 300.0, rexp, Ttm_new, Ttf, dStm_hzo, dSfm_hzo, ebO, ebM, ebOM, 52.0)
        assert np.max(np.abs(y_old_S - y_old_R)) < 1e-5 and np.max(np.abs(y_new_S - y_new_R)) < 1e-5
        assert abs(y_old_R[1] - exp_old) < 0.005 and abs(y_new_R[1] - exp_new) < 0.005
        print(f"    {lbl:38s}: f_O(old)={y_old_R[1]:.3f} -> f_O(1281K)={y_new_R[1]:.3f} (T={y_new_R[0]:.3f}, M={y_new_R[2]:.3f}) | |S-R|={max(np.max(np.abs(y_old_S-y_old_R)), np.max(np.abs(y_new_S-y_new_R))):.2e}")

    # Full 9-scenario comparison of calibrated N_eff brackets (RTA + PLD, PBE + SCAN):
    print("\n  Complete 9-Scenario Sensitivity Audit of Calibrated N_eff Brackets:")
    scenarios = [
        ("S1: Previous assumed (RTA 900/573, PLD 860/800)",               1073.0,  900.0,       573.0,        1023.0,  860.0,       800.0),
        ("S2: Pure W_dil only (RTA 1281/573, PLD 1281/800)",              1073.0, T_tm_dil_hzo, 573.0,        1023.0, T_tm_dil_hzo, 800.0),
        ("S3: Stage I+IIa (10nm WuMean+Wdil; RTA bulk Ttf, PLD 60GB-1s)", 1073.0, Ttm_10_wu,    T_tf_bulk_hzo,1023.0, Ttm_10_wu,    Ttf_pld10_60s1),
        ("S4: Fully derived (10nm Batra+Wdil; RTA 38GB-2s, PLD 60GB-1s)", 1073.0, Ttm_10_batra, Ttf_rta10_38, 1023.0, Ttm_10_batra, Ttf_pld10_60s1),
        ("S5: Fully derived (14nm RTA / 10nm PLD Batra+Wdil)",            1073.0, Ttm_14_batra, Ttf_rta14_38, 1023.0, Ttm_10_batra, Ttf_pld10_60s1),
        ("S6: Fully derived (10nm WuMean+Wdil; RTA 38GB-2s, PLD 60GB-1s)",1073.0, Ttm_10_wu,    Ttf_rta10_38, 1023.0, Ttm_10_wu,    Ttf_pld10_60s1),
        ("S7: Stage I+IIa (10nm Wu(111)+Wdil; RTA bulk Ttf, PLD 60GB-1s)",1073.0, Ttm_10_wu111, T_tf_bulk_hzo,1023.0, Ttm_10_wu111, Ttf_pld10_60s1),
        ("S8: Hybrid derived (RTA 10nm WuMean+Wdil; PLD DME50% 60GB-1s)", 1073.0, Ttm_10_wu,    T_tf_bulk_hzo,1023.0, Ttm_dme50,    Ttf_pld10_60s1),
        ("S9: Bonded-GB Stage I (10nm Batra 1/r 802K; RTA bulk, PLD 60GB)",1073.0,Ttm_10_bat_sh,T_tf_bulk_hzo,1023.0, Ttm_10_bat_sh,Ttf_pld10_60s1),
    ]
    for sname, Ta_r, Ttm_r, Ttf_r, Ta_p, Ttm_p, Ttf_p in scenarios:
        br_rp = compute_neff_bracket(Ta_r, Ttm_r, Ttf_r, dStm_hzo, dSfm_hzo, "Vo2_PBE",  50.0,  N_ret_Vo2)
        br_rs = compute_neff_bracket(Ta_r, Ttm_r, Ttf_r, dStm_hzo, dSfm_hzo, "Vo2_SCAN", 50.0,  N_ret_Vo2)
        br_pp = compute_neff_bracket(Ta_p, Ttm_p, Ttf_p, dStm_hzo, dSfm_hzo, "Vo2_PBE",  0.167, N_ret_Vo2)
        br_ps = compute_neff_bracket(Ta_p, Ttm_p, Ttf_p, dStm_hzo, dSfm_hzo, "Vo2_SCAN", 0.167, N_ret_Vo2)
        lo_all = max(br_rp[0], br_rs[0], br_pp[0], br_ps[0])
        hi_all = min(br_rp[1], br_rs[1], br_pp[1], br_ps[1])
        status = f"[{lo_all:.2f}, {hi_all:.2f}]" if hi_all > lo_all else "CLOSED"
        if sname.startswith("S2"):
            assert 57.30 < lo_all < 57.36 and 57.38 < hi_all < 57.44
        if sname.startswith("S6"):
            assert hi_all < lo_all
        extra = ""
        if hi_all > lo_all:
            Nmid = 0.5 * (lo_all + hi_all)
            y_rp = solve_cooling_sdirk2(Ta_r, 300.0, 50.0,  Ttm_r, Ttf_r, dStm_hzo, dSfm_hzo, 24.0, 53.9, 56.7, Nmid, nsteps=2000)
            y_rs = solve_cooling_sdirk2(Ta_r, 300.0, 50.0,  Ttm_r, Ttf_r, dStm_hzo, dSfm_hzo, 24.9, 61.8, 56.7, Nmid, nsteps=2000)
            y_pp = solve_cooling_sdirk2(Ta_p, 300.0, 0.167, Ttm_p, Ttf_p, dStm_hzo, dSfm_hzo, 24.0, 53.9, 56.7, Nmid, nsteps=2000)
            y_ps = solve_cooling_sdirk2(Ta_p, 300.0, 0.167, Ttm_p, Ttf_p, dStm_hzo, dSfm_hzo, 24.9, 61.8, 56.7, Nmid, nsteps=2000)
            extra = f" @ N={Nmid:.2f}: f_O=({y_rp[1]:.3f}, {y_rs[1]:.3f}, {y_pp[1]:.3f}, {y_ps[1]:.3f})"
        print(f"    {sname:65s} -> 4-way: {status:14s}{extra}")

    # Kinetic freeze-out check at 250 K:
    k_freeze_250 = NU_0 * np.exp(-52.0 * MA_BARRIERS["Vo2_PBE"]["T->O"] / (KB_MEV * 250.0))
    assert k_freeze_250 < 1e-10
    print(f"  Kinetic freeze-out check at 250 K (N_eff=52): k_(T->O) = {k_freeze_250:.2e} s^-1 << 10^-10 s^-1")
    print("  [PASS] Stage IIb derivation, 1281 K rerun, and 9-scenario sensitivity audit verified.")

    # -------------------------------------------------------------------------
    # CHECK 6: REGIME-DEPENDENT LEAVE-ONE-OUT FACTOR ABLATION (RTA vs PLD)
    # -------------------------------------------------------------------------
    print("\n[CHECK 6] Regime-Dependent Leave-One-Out Factor Ablation Matrix (N_eff = 52 f.u.)")
    dStm_hfo, dSfm_hfo = (78.0 - 52.0)/600.0, (59.0 - 54.0)/600.0
    dStm_zro, dSfm_zro = (37.0 - 14.0)/600.0, (34.0 - 31.0)/600.0
    Ttm_hfo_10nm = (300.0 + 78.0/dStm_hfo) - (W_DIL_HFO2 + MATERLIK_VOL_COMP["HfO2"]*DG_MT_WU_MEAN*JM2_A2_TO_MEV*0.06)/dStm_hfo  # 1331.2 K
    Ttf_hfo_bulk = 300.0 + (78.0 - 59.0) / (dStm_hfo - dSfm_hfo)  # 842.9 K
    Ttm_zro_dil  = (300.0 + 37.0/dStm_zro) - W_DIL_HFO2/dStm_zro  # 776.0 K (derived pure W_dil for ZrO2)

    ablation_rows = [
        # (label, Tann, Ttm, Ttf, dStm, dSfm, bset, rexp, check_fn)
        ("RTA-0. Baseline derived (WuMean+Wdil 919K, no 60GB, PBE)",   1073, Ttm_10_wu,     T_tf_bulk_hzo, dStm_hzo, dSfm_hzo, "Vo2_PBE",      50.0,  lambda y: y[1] > 0.90),
        ("RTA-1. Baseline derived (WuMean+Wdil 919K, no 60GB, SCAN)",  1073, Ttm_10_wu,     T_tf_bulk_hzo, dStm_hzo, dSfm_hzo, "Vo2_SCAN",     50.0,  lambda y: y[1] > 0.90),
        ("RTA-2. Add 60deg GB elevation (Ttf=713K, PBE; +0.037 only)", 1073, Ttm_10_wu,     Ttf_pld10_60s1,dStm_hzo, dSfm_hzo, "Vo2_PBE",      50.0,  lambda y: y[1] > 0.95),
        ("RTA-3. Remove V_O2+ -> pristine barriers (2.5/5.0 meV)",     1073, Ttm_10_wu,     T_tf_bulk_hzo, dStm_hzo, dSfm_hzo, "pristine_PBE", 50.0,  lambda y: y[2] > 0.99),
        ("RTA-4. Remove V_O2+ -> neutral V_O0 barriers (5.9/5.9 meV)", 1073, Ttm_10_wu,     T_tf_bulk_hzo, dStm_hzo, dSfm_hzo, "Vo0_PBE",      50.0,  lambda y: y[2] > 0.99),
        ("RTA-5. Remove surface -> pure W_dil (1281K) PBE",            1073, T_tm_dil_hzo,  T_tf_bulk_hzo, dStm_hzo, dSfm_hzo, "Vo2_PBE",      50.0,  lambda y: 0.55 < y[1] < 0.65),
        ("RTA-6. Remove clamping+surf -> bulk HZO (1750K, Tann=1800)", 1800, 1750.0,        T_tf_bulk_hzo, dStm_hzo, dSfm_hzo, "Vo2_PBE",      50.0,  lambda y: y[2] > 0.99),
        (f"RTA-7. Remove Zr -> pure HfO2 10nm (Ttm={Ttm_hfo_10nm:.0f}K, Tann=1400)", 1400, Ttm_hfo_10nm, Ttf_hfo_bulk, dStm_hfo, dSfm_hfo, "Vo2_PBE", 50.0, lambda y: y[2] > 0.99),
        (f"RTA-8. 100% Zr -> pure ZrO2 capped (Ttm={Ttm_zro_dil:.0f}K, Ttf=390K)",   1073, Ttm_zro_dil,  390.0,        dStm_zro, dSfm_zro, "Vo2_PBE", 50.0, lambda y: y[0] > 0.95 and y[1] < 0.03),
        ("PLD-0. Baseline derived (DME50% 839K, 60degGB-1s 713K, PBE)",1023, Ttm_dme50,     Ttf_pld10_60s1,dStm_hzo, dSfm_hzo, "Vo2_PBE",      0.167, lambda y: y[1] > 0.80),
        ("PLD-1. Baseline derived (DME50% 839K, 60degGB-1s 713K, SCAN)",1023,Ttm_dme50,     Ttf_pld10_60s1,dStm_hzo, dSfm_hzo, "Vo2_SCAN",     0.167, lambda y: y[1] > 0.95),
        ("PLD-2. Remove 60deg GB -> 30deg incomm. (Ttf=419K, PBE)",    1023, Ttm_dme50,     Ttf_pld10_30s1,dStm_hzo, dSfm_hzo, "Vo2_PBE",      0.167, lambda y: y[1] < 0.55 and y[0] > 0.30),
        ("PLD-3. Remove 60deg GB -> 30deg incomm. (Ttf=419K, SCAN)",   1023, Ttm_dme50,     Ttf_pld10_30s1,dStm_hzo, dSfm_hzo, "Vo2_SCAN",     0.167, lambda y: y[1] < 0.50 and y[0] > 0.50),
        ("PLD-4. Remove V_O2+ -> pristine barriers (2.5/5.0 meV)",     1023, Ttm_dme50,     Ttf_pld10_60s1,dStm_hzo, dSfm_hzo, "pristine_PBE", 0.167, lambda y: y[2] > 0.99),
        ("PLD-5. Remove V_O2+ -> neutral V_O0 barriers (5.9/5.9 meV)", 1023, Ttm_dme50,     Ttf_pld10_60s1,dStm_hzo, dSfm_hzo, "Vo0_PBE",      0.167, lambda y: y[2] > 0.99),
        ("PLD-6. Remove DME/surf -> pure W_dil (1281K, 713K, PBE)",    1023, T_tm_dil_hzo,  Ttf_pld10_60s1,dStm_hzo, dSfm_hzo, "Vo2_PBE",      0.167, lambda y: y[1] < 0.01 and y[2] > 0.99),
        ("PLD-7. Remove DME/surf -> pure W_dil (1281K, 713K, SCAN)",   1023, T_tm_dil_hzo,  Ttf_pld10_60s1,dStm_hzo, dSfm_hzo, "Vo2_SCAN",     0.167, lambda y: 0.70 < y[1] < 0.85),
        ("PLD-8. Remove clamping entirely (bulk 1750K, Tann=1800)",    1800, 1750.0,        Ttf_pld10_60s1,dStm_hzo, dSfm_hzo, "Vo2_PBE",      0.167, lambda y: y[2] > 0.99),
    ]
    print(f"  {'Ablation Case':60s} | {'ThiM/Ttf':>8s} | {'logW':>6s} | {'(T, O, M)':>21s} | {'|SDIRK2-Radau|':>14s}")
    for lbl, Tann, Ttm, Ttf, dStm, dSfm, bset, rexp, chk in ablation_rows:
        ebO, ebM, ebOM = MA_BARRIERS[bset]["T->O"], MA_BARRIERS[bset]["T->M"], MA_BARRIERS[bset]["O->M"]
        T_hiM, T_hiO = min(Tann, Ttm), min(Tann, Ttf)
        T_om = Ttf + (dStm / dSfm) * (Ttm - Ttf)
        T_hiOM = min(Tann, Ttf, T_om)
        rf = cooling_rate_integral(300.0, T_hiO, ebO, 52.0)
        rs = cooling_rate_integral(300.0, T_hiM, ebM, 52.0) + cooling_rate_integral(300.0, T_hiOM, ebOM, 52.0)
        W_O = rf / rs
        yS = solve_cooling_sdirk2(Tann, 300.0, rexp, Ttm, Ttf, dStm, dSfm, ebO, ebM, ebOM, 52.0, nsteps=3000)
        if ebO >= 20.0:
            yR = solve_cooling_radau(Tann, 300.0, rexp, Ttm, Ttf, dStm, dSfm, ebO, ebM, ebOM, 52.0)
            err_str = f"{np.max(np.abs(yS - yR)):.2e}"
            assert np.max(np.abs(yS - yR)) < 1e-5
            y_use = yR
        else:
            yS2 = solve_cooling_sdirk2(Tann, 300.0, rexp, Ttm, Ttf, dStm, dSfm, ebO, ebM, ebOM, 52.0, nsteps=6000)
            err_str = f"grid {np.max(np.abs(yS - yS2)):.1e}"
            assert np.max(np.abs(yS - yS2)) < 1e-8
            y_use = yS
        assert chk(y_use), f"Ablation check failed on {lbl}: {y_use}"
        print(f"  {lbl:60s} | {T_hiM/T_hiO:8.3f} | {np.log10(W_O):+6.2f} | ({y_use[0]:.3f}, {y_use[1]:.3f}, {y_use[2]:.3f}) | {err_str:>14s}")
    print("  [PASS] Regime-dependent leave-one-out ablation matrix verified.")

    print("\n" + "=" * 84)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
