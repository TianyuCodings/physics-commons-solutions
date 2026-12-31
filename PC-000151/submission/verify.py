#!/usr/bin/env python3
"""
Verification script for PC-000151 (PC-151, revised):
Exact Non-Perturbative Dirac Manifold, Global Opposite-Sign Mass-Splitting Bounds,
Quantitative ATLAS 1911.12606 C1C1 & Single-Soft-Lepton Analysis, and Two-Branch
Charged-LSP / Pion-Threshold HSCP Phase Diagram for Higgsino Dark Matter in the MSSM.

Uses only Python stdlib, numpy, and scipy; NO network calls.
Reproduces every theorem check, bound, collider rate/yield, phase boundary, and
benchmark reported in SOLUTION.md and CHANGES.md.
"""

import math
import time
import numpy as np
from scipy.optimize import brentq
from scipy.interpolate import interp1d, LinearNDInterpolator

# =============================================================================
# 1. Exact Physical & Hadronic Inputs (PDG 2024 / FLAG 2024 / LZ-2024 / 2512.12457)
# =============================================================================
MZ = 91.1876                 # Z boson pole mass [GeV] (PDG 2024)
SW2 = 0.23121                # MSbar sin^2(theta_W)(M_Z) (PDG 2024)
CW2 = 1.0 - SW2
SW = math.sqrt(SW2)
CW = math.sqrt(CW2)
MW_TREE = MZ * CW            # Tree-level W mass consistent with tree MSSM relations
ALPHA_EM = 1.0 / 127.95      # alpha_em(M_Z) (PDG 2024)
ALPHA2 = ALPHA_EM / SW2
G2 = math.sqrt(4.0 * math.pi * ALPHA2)
GP = G2 * SW / CW
GZ_NORM = math.sqrt(G2**2 + GP**2)
V_EW = 2.0 * MZ / GZ_NORM    # ~246.22 GeV
MH = 125.10                  # Lightest CP-even Higgs mass [GeV] (Martin 2412.08958)
MN_NUC = 0.9389187           # Average nucleon mass [GeV]
GEV2_TO_CM2 = 0.3893793721e-27

# Nuclear scalar matrix elements (micrOMEGAs 6.0 / FLAG-2024 consistent):
# f_Tu^p=0.0153, f_Td^p=0.0191, f_Ts^p=0.0447 -> f_eff^p = 2/9 + (7/9)*0.0791 = 0.2837
# f_Tu^n=0.0110, f_Td^n=0.0273, f_Ts^n=0.0447 -> f_eff^n = 2/9 + (7/9)*0.0830 = 0.2868
# Natural Xe average (Z=54, N=77.3):
F_EFF_XE = (54.0 * 0.2837 + 77.3 * 0.2868) / 131.3  # 0.285525
# FLAG-2024 spin fractions for neutron (Bao-Bisal-Cao 2610.10219):
# Delta u_n = -0.438, Delta d_n = +0.777, Delta s_n = -0.053
SUM_T3_DQ_N = 0.5 * (-0.438) - 0.5 * (0.777) - 0.5 * (-0.053)  # -0.581

# Weak decay constants & hadron/lepton masses for chargino decays (PDG 2024)
GF = 1.1663788e-5            # Fermi constant [GeV^-2]
VUD = 0.97373                # |V_ud|
VUS = 0.2243                 # |V_us|
F_PI = 0.1302                # Pion decay constant f_pi [GeV] (= sqrt(2) * 92.1 MeV)
F_K = 0.1557                 # Kaon decay constant f_K [GeV]
M_PI = 0.13957039            # Charged pion mass [GeV]
M_K = 0.493677               # Charged kaon mass [GeV]
M_E = 0.00051099895          # Electron mass [GeV]
M_MU = 0.1056583755          # Muon mass [GeV]
M_TAU = 1.77686              # Tau lepton mass [GeV]
M_C = 1.27                   # Charm quark MSbar mass [GeV]
M_D_THRESH = 1.86966         # D+- meson threshold for c sbar / c dbar opening [GeV]
HBAR_C = 1.973269804e-14     # hbar*c [GeV * cm]
C_CM_PER_NS = 29.9792458     # speed of light [cm / ns]

# Exact LZ-2024 90% CL limits & neutrino fog (Bhattiprolu-Martin-Wells 2512.12457 Fig 3.1
# / LZ 2410.17036). Stored as sigma * (1 TeV / m_chi) in cm^2.
M_SI_GRID = np.array([100.0, 125.0, 150.0, 200.0, 300.0, 450.0, 550.0, 750.0, 1000.0, 1200.0])
LZ24_SI_SCALED = np.array([3.358, 3.099, 3.040, 3.048, 2.968, 2.880, 2.839, 2.890, 2.917, 2.916]) * 1e-47
FOG3_SI_SCALED = np.array([6.287, 5.983, 5.752, 5.562, 5.260, 5.152, 5.100, 5.050, 5.005, 4.992]) * 1e-48
FOG90_SI_SCALED = np.array([2.103, 2.004, 1.917, 1.853, 1.756, 1.718, 1.700, 1.682, 1.670, 1.665]) * 1e-48

M_SD_GRID = np.array([100.0, 150.0, 200.0, 300.0, 500.0, 700.0, 1000.0, 1200.0])
LZ24_SD_SCALED = np.array([6.064, 5.665, 5.485, 5.392, 5.210, 5.100, 5.036, 5.060]) * 1e-42
FOG3_SD_SCALED = np.array([1.784, 1.483, 1.330, 1.150, 1.022, 0.980, 0.945, 0.935]) * 1e-42
FOG90_SD_SCALED = np.array([0.605, 0.510, 0.460, 0.405, 0.365, 0.350, 0.340, 0.336]) * 1e-42


def dd_limits(m, mode="LZ24"):
    """Return (sigma_SI_lim [cm^2], sigma_SDn_lim [cm^2]) at WIMP mass m [GeV]."""
    scale = m / 1000.0
    if mode == "LZ24":
        return np.interp(m, M_SI_GRID, LZ24_SI_SCALED) * scale, np.interp(m, M_SD_GRID, LZ24_SD_SCALED) * scale
    if mode == "fog3":
        return np.interp(m, M_SI_GRID, FOG3_SI_SCALED) * scale, np.interp(m, M_SD_GRID, FOG3_SD_SCALED) * scale
    if mode == "fog90":
        return np.interp(m, M_SI_GRID, FOG90_SI_SCALED) * scale, np.interp(m, M_SD_GRID, FOG90_SD_SCALED) * scale
    raise ValueError(f"Unknown mode {mode}")


# =============================================================================
# 2. Published LHC SUSY XSWG 13 TeV Pure-Higgsino Cross Sections & ATLAS 1911.12606 HEPData
# =============================================================================
# Official LHC SUSY Cross Section Working Group NLO+NLL pure-Higgsino 13 TeV cross sections [fb]
# Source: https://twiki.cern.ch/twiki/bin/view/LHCPhysics/SUSYCrossSections13TeVhino
#         (and subpages SUSYCrossSections13TeVx1x1hino, SUSYCrossSections13TeVn2x1hino,
#          SUSYCrossSections13TeVn1n2hino; Resummino, PDF4LHC)
XSWG_M_LOW = np.array([80., 100., 125., 150., 175., 200., 225., 250., 275., 300.])
XSWG_C1C1_LOW = np.array([6683.91, 2883.67, 1315.04, 689.592, 397.021, 244.321, 158.09, 106.302, 73.7884, 52.569])
# N2C1 (= N1C1) includes both C1+ and C1- for one neutralino; total N1C1 + N2C1 = 2 * XSWG_N2C1_LOW
XSWG_N2C1_LOW = np.array([13037.91, 5325.95, 2355.59, 1215.47, 693.104, 424.166, 273.466, 183.689, 127.471, 90.8167])
XSWG_M_N1N2_LOW = np.array([80., 100., 150., 200., 250., 300.])
XSWG_N1N2_LOW = np.array([8039.52, 3277.01, 715.14, 244.213, 104.252, 50.9994])

XSWG_M_HIGH = np.array([600., 700., 800., 900., 1000., 1050., 1100., 1150., 1200.])
XSWG_C1C1_HIGH = np.array([2.6839, 1.2598, 0.6310, 0.3285, 0.1823, 0.1368, 0.0965, 0.0765, 0.0563])
XSWG_N1C1_N2C1_HIGH = np.array([9.4748, 4.4677, 2.2478, 1.1739, 0.6226, 0.4730, 0.3507, 0.2603, 0.1915])

_f_c1c1_low = interp1d(XSWG_M_LOW, np.log(XSWG_C1C1_LOW), kind="cubic")
_f_n2c1_low = interp1d(XSWG_M_LOW, np.log(XSWG_N2C1_LOW), kind="cubic")
_f_n1n2_low = interp1d(XSWG_M_N1N2_LOW, np.log(XSWG_N1N2_LOW), kind="cubic")
_f_c1c1_high = interp1d(XSWG_M_HIGH, np.log(XSWG_C1C1_HIGH), kind="cubic")

# Verified published ATLAS arXiv:1911.12606 (139 fb^-1) HEPData record ins1767649 (v5):
# Figures 28a-f (DOI: 10.17182/hepdata.91374.v5/t27..t32): C1C1 Higgsino A*eff [units of 1e-4]
# in SR-E-high, SR-E-med, SR-E-low, indexed by (m_C1, dM_+) = (m_N2 - dM0/2, dM0/2).
ATLAS_1911_C1C1_AEFF_1E4 = {
    # (m_C1 [GeV], dM_+ [GeV]): (A*eff_high, A*eff_med, A*eff_low) in units of 1e-4
    (102.5,  2.5): (0.0277, 0.0250, 0.0004),
    (105.0,  5.0): (0.0933, 0.0787, 0.0034),
    (107.5,  7.5): (0.1822, 0.1529, 0.0233),
    (110.0, 10.0): (0.2792, 0.1554, 0.0438),
    (115.0, 15.0): (0.3615, 0.1374, 0.1488),
    (127.5,  2.5): (0.0227, 0.0214, 0.0000),
    (130.0,  5.0): (0.1215, 0.1128, 0.0055),
    (132.5,  7.5): (0.2381, 0.1671, 0.0191),
    (135.0, 10.0): (0.3120, 0.2037, 0.0491),
    (140.0, 15.0): (0.4532, 0.1551, 0.1408),
    (152.5,  2.5): (0.0171, 0.0151, 0.0000),
    (155.0,  5.0): (0.1070, 0.0985, 0.0021),
    (157.5,  7.5): (0.2425, 0.1850, 0.0125),
    (160.0, 10.0): (0.3361, 0.2376, 0.0382),
    (165.0, 15.0): (0.5243, 0.1858, 0.1473),
    (177.5,  2.5): (0.0086, 0.0172, 0.0000),
    (180.0,  5.0): (0.1134, 0.1099, 0.0010),
    (182.5,  7.5): (0.2028, 0.1861, 0.0236),
    (185.0, 10.0): (0.3729, 0.1892, 0.0304),
    (202.5,  2.5): (0.0094, 0.0147, 0.0000),
    (205.0,  5.0): (0.0881, 0.0749, 0.0023),
    (207.5,  7.5): (0.2402, 0.1871, 0.0126),
    (210.0, 10.0): (0.4265, 0.2462, 0.0316),
    (215.0, 15.0): (0.6373, 0.1893, 0.1104),
}

# Exact Table 19 validation point (mN2=155, mN1=150 -> mC1=152.5, dM+=2.5) at 140 fb^-1:
# Exact values from HEPData Figures 28a-b, 29a-b, 30a-b, 31a-b (SR-E-high A*eff in units of 1e-4):
ATLAS_1911_TAB19_CHECK = {
    "C1C1_Aeff_1e4": 0.040861 * 0.41911,   # Fig 28a (0.040861) * Fig 28b (0.41911) = 0.017125
    "N2N1_Aeff_1e4": 0.97191 * 0.46293,    # Fig 29a (0.97191)  * Fig 29b (0.46293) = 0.449926
    "N2C1p_Aeff_1e4": 1.0787 * 0.45632,    # Fig 30a (1.0787)   * Fig 30b (0.45632) = 0.492232
    "N2C1m_Aeff_1e4": 0.96242 * 0.46662,   # Fig 31a (0.96242)  * Fig 31b (0.46662) = 0.449084
    "N2C1p_frac": 0.6405,                  # XSWG N2C1+ / (N2C1+ + N2C1-) at 152.5 GeV (CTEQ6.6/MSTW2008)
    "Table19_published_events": 11.99,
}

# Published ATLAS 1911.12606 Table 10 (tab:Upperlimit_SRSF_allmet) inclusive SR-E 95% CL limits:
ATLAS_1911_TAB10_SRE = {
    "mll<5":  (52.0, 43.0),   # (S_obs^95, S_exp^95)
    "mll<10": (86.0, 49.0),
    "mll<20": (132.0, 61.0),
    "mll<30": (144.0, 70.0),
    "mll<60": (135.0, 84.0),
}

_pts = np.array(list(ATLAS_1911_C1C1_AEFF_1E4.keys()))
_vals_sum = np.array([sum(v) for v in ATLAS_1911_C1C1_AEFF_1E4.values()])
_interp_c1c1_sre_sum = LinearNDInterpolator(_pts, _vals_sum)


# =============================================================================
# 3. Exact MSSM Electroweakino Diagonalization, Radiative Splitting, & Decays
# =============================================================================
def neutralino_matrix(mu, M1, M2, tb):
    beta = math.atan(tb)
    sb, cb = math.sin(beta), math.cos(beta)
    return np.array([
        [M1,        0.0,      -SW * cb * MZ,  SW * sb * MZ],
        [0.0,       M2,        CW * cb * MZ, -CW * sb * MZ],
        [-SW*cb*MZ, CW*cb*MZ,  0.0,          -mu],
        [ SW*sb*MZ,-CW*sb*MZ, -mu,            0.0]
    ], dtype=float)


def chargino_matrix(mu, M2, tb):
    beta = math.atan(tb)
    sb, cb = math.sin(beta), math.cos(beta)
    return np.array([
        [M2,                     math.sqrt(2.0) * MW_TREE * sb],
        [math.sqrt(2.0)*MW_TREE*cb, mu]
    ], dtype=float)


def rad_dMp_1L(m):
    """Exact 1-loop EW radiative chargino-neutralino splitting (Thomas & Wells PRL 81, 34)."""
    x = MZ / m
    if x >= 2.0:
        t = np.linspace(1e-6, 1.0 - 1e-6, 2000)
        f = 2.0 * np.trapezoid((1.0 + t) * np.log(1.0 + x**2 * (1.0 - t) / t**2), t)
    else:
        s = math.sqrt(1.0 - 0.25 * x**2)
        f = -x**2 + x**4 * math.log(x) + 4.0 * x * (1.0 + 0.5 * x**2) * s * math.atan(2.0 * s / x)
    return (ALPHA2 / (4.0 * math.pi)) * m * SW2 * f


def rad_dMp_2L_Yamada(m):
    """2-loop EW radiative splitting benchmark for the heavy Higgsino doublet (I=1/2, Y=1/2):
    Yamada (PLB 682, 435 (2010), arXiv:0906.5207) finds a -3.0 MeV shift (-1.2 MeV fermion loops
    and -1.8 MeV gauge/Higgs loops in the heavy-doublet limit; cf. Ibe-Matsumoto-Sato
    arXiv:1212.5989 for the analogous finite-mass 2-loop EW scaling in the wino triplet)."""
    return rad_dMp_1L(m) - 0.0030


def xi_thermal_higgsino(m, fhiggsino=1.0):
    """Thermal freeze-out relic fraction xi = Omega_LSP h^2 / 0.120 calibrated to
    micrOMEGAs 6.0 (Martin 2412.08958 / Bhattiprolu-Martin-Wells 2512.12457)."""
    base = (m / 1100.0)**2 * (1.0 + 0.14 * (200.0 / m)**0.8) / (1.0 + 0.14 * (200.0 / 1100.0)**0.8)
    return min(1.0, base / max(0.5, fhiggsino**2))


def diag_ewino(mu, M1, M2, tb):
    """Exact diagonalization of neutralino and chargino mass matrices."""
    MN = neutralino_matrix(mu, M1, M2, tb)
    evals, evecs = np.linalg.eigh(MN)
    idx = np.argsort(np.abs(evals))
    evals, evecs = evals[idx], evecs[:, idx]
    mN = np.abs(evals)

    X = chargino_matrix(mu, M2, tb)
    U_svd, svals, Vh_svd = np.linalg.svd(X)
    c_idx = np.argsort(svals)
    mC = svals[c_idx]
    U = U_svd[:, c_idx].T
    V = Vh_svd[c_idx, :]

    beta = math.atan(tb)
    sb, cb = math.sin(beta), math.cos(beta)
    v1 = evecs[:, 0]
    yh = abs((SW * v1[0] - CW * v1[1]) * (-cb * v1[2] + sb * v1[3]))
    gZ = abs(0.5 * (v1[3]**2 - v1[2]**2))
    fh = v1[2]**2 + v1[3]**2
    return evals, evecs, mN, mC, U, V, yh, gZ, fh


def eval_observables(mu, M1, M2, tb, xi_mode="nonthermal", lim_mode="LZ24",
                     fN_1L_sign=0.0, use_2L_rad=False):
    """Evaluate exact masses, splittings, SI/SD cross sections, and DD limit ratios."""
    evals, evecs, mN, mC, U, V, yh, gZ, fh = diag_ewino(mu, M1, M2, tb)
    m1 = mN[0]
    dM0 = mN[1] - m1
    dMp_tree = mC[0] - m1
    dMp_rad = rad_dMp_2L_Yamada(m1) if use_2L_rad else rad_dMp_1L(m1)
    dMp = dMp_tree + dMp_rad

    xi = 1.0 if xi_mode == "nonthermal" else xi_thermal_higgsino(m1, fh)
    mu_N = m1 * MN_NUC / (m1 + MN_NUC)
    fN_tree = MN_NUC * F_EFF_XE * (GZ_NORM * yh) / (2.0 * V_EW * MH**2)
    # Pure-Higgsino 1-loop EW+2L gluon SI amplitude (Hisano-Ishiwata-Nagata 1504.00915):
    fN_1L = math.sqrt(1.0e-49 / ((4.0 / math.pi) * mu_N**2 * GEV2_TO_CM2)) * fN_1L_sign
    fN = abs(fN_tree + fN_1L)
    sigma_SI = (4.0 / math.pi) * mu_N**2 * fN**2 * GEV2_TO_CM2 * xi

    a_n = (GZ_NORM**2 * gZ / (4.0 * MZ**2)) * SUM_T3_DQ_N
    sigma_SDn = (12.0 / math.pi) * mu_N**2 * a_n**2 * GEV2_TO_CM2 * xi

    lim_SI, lim_SDn = dd_limits(m1, lim_mode)
    return {
        "l1": evals[0], "m1": m1, "dM0": dM0, "dMp_tree": dMp_tree,
        "dMp_rad": dMp_rad, "dMp": dMp, "yh": yh, "gZ": gZ, "fh": fh,
        "sigma_SI": sigma_SI, "sigma_SDn": sigma_SDn,
        "rSI": sigma_SI / lim_SI, "rSD": sigma_SDn / lim_SDn,
        "evals": evals, "evecs": evecs, "U": U, "V": V, "mN": mN, "mC": mC,
    }


def exact_dirac_M2(mu, M1, tb):
    """Solve exact non-perturbative Dirac condition |lambda_2| = |lambda_1| (Delta M0 = 0)
    for M2 given (mu, M1, tb) in the Higgsino-LSP regime |mu| < |M1|, |M2|."""
    beta = math.atan(tb)
    sb, cb = math.sin(beta), math.cos(beta)

    def f_split(M2):
        MN = np.array([
            [M1, 0.0, -SW*cb*MZ, SW*sb*MZ],
            [0.0, M2,  CW*cb*MZ,-CW*sb*MZ],
            [-SW*cb*MZ, CW*cb*MZ, 0.0, -mu],
            [ SW*sb*MZ,-CW*sb*MZ, -mu, 0.0]
        ], dtype=float)
        ev = np.linalg.eigvalsh(MN)
        return ev[2] + ev[1]

    sgn2 = -1.0 if M1 > 0 else 1.0
    lo = sgn2 * (abs(mu) + 0.5)
    hi = sgn2 * max(25.0 * abs(M1), 5.0e5)
    if lo > hi:
        lo, hi = hi, lo
    if f_split(lo) * f_split(hi) > 0:
        return None
    return brentq(f_split, lo, hi, xtol=1e-11)


def solve_M2_for_dM0(mu, M1, tb, target_dM0, side=+1):
    """Find M2 near exact_dirac_M2(mu, M1, tb) yielding exact Delta M0 = target_dM0 [GeV]
    on the chosen side (side=+1 or -1)."""
    M2d = exact_dirac_M2(mu, M1, tb)
    if M2d is None:
        return None
    beta = math.atan(tb)
    sb, cb = math.sin(beta), math.cos(beta)

    def signed_dM0(M2):
        MN = np.array([
            [M1, 0.0, -SW*cb*MZ, SW*sb*MZ],
            [0.0, M2,  CW*cb*MZ,-CW*sb*MZ],
            [-SW*cb*MZ, CW*cb*MZ, 0.0, -mu],
            [ SW*sb*MZ,-CW*sb*MZ, -mu, 0.0]
        ], dtype=float)
        ev = np.linalg.eigvalsh(MN)
        return ev[2] + ev[1]

    step = abs(M2d) * 1e-4
    d_sign = 1.0 if signed_dM0(M2d + step) > 0 else -1.0
    dir_M2 = side * d_sign
    delta = step
    while abs(signed_dM0(M2d + dir_M2 * delta)) < target_dM0:
        delta *= 2.0
        if delta > 0.5 * abs(M2d):
            return None
    a, b = M2d, M2d + dir_M2 * delta
    if a > b:
        a, b = b, a
    return brentq(lambda x: abs(signed_dM0(x)) - target_dM0, a, b, xtol=1e-10)


def phi_lepton_3body(r):
    """Exact non-relativistic 3-body phase space factor, normalized to phi(0)=1."""
    if r >= 1.0:
        return 0.0
    if r <= 0.0:
        return 1.0
    s = math.sqrt(1.0 - r**2)
    return 0.5 * (s * (2.0 - 9.0 * r**2 - 8.0 * r**4) + 15.0 * r**4 * math.acosh(1.0 / r))


def alpha_s_run(Q):
    """1-loop running alpha_s(Q) for Q >= 1.5 GeV (nf=4, calibrated to alpha_s(m_tau)=0.325)."""
    b0 = (33.0 - 8.0) / (12.0 * math.pi)
    return 1.0 / (b0 * math.log((max(Q, 1.5) / 0.295)**2))


def chargino_width_and_ctau(dMp, dM0, evals=None, evecs=None, U=None, V=None, pure_higgsino=True):
    """Compute chargino decay width [GeV], proper decay length c*tau [cm], and BR dict
    for C1^+ -> N_k^0 + X, summing over all kinematically open neutralinos k in {1, 2}.
    Uses exclusive meson channels (pi, K, 2pi VMD) for dm_k < 1.5 GeV calibrated to
    Thomas-Wells (hep-ph/9804359), Ibe-Nakayama-Shirai (2312.08087), and
    Bhattiprolu-Martin-Wells (2512.12457 Fig 4.1), transitioning smoothly at
    dm_k = 1.5 GeV to parton-level 3-body decay (e nu, mu nu, tau nu, ud, us, cs, cd)
    with QCD (1 + alpha_s/pi) for accurate prompt widths & BRs in the 1.5-15 GeV regime.
    """
    if dMp <= M_E:
        return 0.0, float("inf"), {"e": 0.0, "mu": 0.0, "tau": 0.0, "had": 0.0}

    if pure_higgsino:
        channels = [(dMp, 1.0, 0.0)]
        if dMp > dM0 + M_E:
            channels.append((dMp - dM0, 1.0, 0.0))
    else:
        channels = []
        for k in (0, 1):
            dm_k = dMp if k == 0 else (dMp - dM0)
            if dm_k <= M_E:
                continue
            vk = evecs[:, k]
            phase = 1j if evals[k] < 0 else 1.0
            Nk = phase * vk
            OL = -Nk[3] * np.conj(V[0, 1]) / math.sqrt(2.0) + Nk[1] * np.conj(V[0, 0])
            OR = +np.conj(Nk[2]) * U[0, 1] / math.sqrt(2.0) + np.conj(Nk[1]) * U[0, 0]
            cV2 = abs(OL + OR)**2
            cA2 = abs(OL - OR)**2
            channels.append((dm_k, cV2, cA2))

    g_e, g_mu, g_tau, g_had = 0.0, 0.0, 0.0, 0.0
    for dm_k, cV2, cA2 in channels:
        c3b = cV2 + 3.0 * cA2
        base_lep = c3b * (GF**2 * dm_k**5 / (30.0 * math.pi**3))
        g_e += base_lep * phi_lepton_3body(M_E / dm_k) if dm_k > M_E else 0.0
        g_mu += base_lep * phi_lepton_3body(M_MU / dm_k) if dm_k > M_MU else 0.0
        g_tau += base_lep * phi_lepton_3body(M_TAU / dm_k) if dm_k > M_TAU else 0.0

        if dm_k < 1.5:
            gh = 0.0
            if dm_k > M_PI:
                r = M_PI / dm_k
                gh += (GF**2 * VUD**2 * F_PI**2 / (2.0 * math.pi)) * dm_k**3 * math.sqrt(1.0 - r**2) * (cV2 + cA2 * (1.0 - r**2))
            if dm_k > M_K:
                r = M_K / dm_k
                gh += (GF**2 * VUS**2 * F_K**2 / (2.0 * math.pi)) * dm_k**3 * math.sqrt(1.0 - r**2) * (cV2 + cA2 * (1.0 - r**2))
            if dm_k > 2.0 * M_PI:
                m_rho, gam_rho = 0.77526, 0.1474
                s_grid = np.linspace(4.0 * M_PI**2 + 1e-9, dm_k**2 - 1e-9, 400)
                beta_pi = np.sqrt(1.0 - 4.0 * M_PI**2 / s_grid)
                F_pi2 = m_rho**4 / ((s_grid - m_rho**2)**2 + (m_rho * gam_rho)**2)
                integrand = F_pi2 * (beta_pi**3) * np.sqrt(1.0 - s_grid / dm_k**2) * (cV2 * (dm_k**2 - s_grid) + cA2 * (dm_k**2 + 2.0 * s_grid))
                gh += (GF**2 * VUD**2 / (48.0 * math.pi**3)) * dm_k * np.trapezoid(integrand, s_grid)
            g_had += gh
        else:
            qcd = 1.0 + alpha_s_run(dm_k) / math.pi
            gh = 3.0 * qcd * base_lep
            if dm_k > M_D_THRESH:
                gh += 3.0 * qcd * base_lep * phi_lepton_3body(M_C / dm_k)
            g_had += gh

    gamma_tot = g_e + g_mu + g_tau + g_had
    br = {"e": g_e / gamma_tot, "mu": g_mu / gamma_tot, "tau": g_tau / gamma_tot, "had": g_had / gamma_tot}
    return gamma_tot, HBAR_C / gamma_tot, br


# =============================================================================
# 4. Run All Verifications & Print Complete Quantitative Tables
# =============================================================================
def main():
    t0 = time.time()
    print("=" * 88)
    print("PC-000151 VERIFICATION SUITE (REVISED)")
    print("=" * 88)

    # -------------------------------------------------------------------------
    # TEST 1: Known Exact Coupling Identities (Gounaris et al. hep-ph/0107249 Eqs. 20-22;
    #         CHPR arXiv:1211.4873 Eqs. 16-18, 20 & Table 1), Coupling Ratio
    #         Corollary, and Explicit All-Orders IVT Verification of Decoupled Root
    # -------------------------------------------------------------------------
    print("\n[1] Lemma 1: Verifying Known Exact Coupling Identities (hep-ph/0107249 Eqs. 20-22, 1211.4873),")
    print("    Parameter-Free |g_Z/y_h| Ratio, & All-Orders IVT Decoupled-Root Check...")
    rng = np.random.default_rng(20261228)
    max_err_P, max_err_yh, max_err_gZ, max_err_ratio = 0.0, 0.0, 0.0, 0.0
    for _ in range(5000):
        mu = rng.uniform(-2000.0, 2000.0)
        M1 = rng.uniform(-5000.0, 5000.0)
        M2 = rng.uniform(-5000.0, 5000.0)
        tb = 10.0**rng.uniform(0.005, 1.7)
        beta = math.atan(tb)
        sb, cb = math.sin(beta), math.cos(beta)
        s2b, c2b = math.sin(2.0 * beta), math.cos(2.0 * beta)
        Mgam = CW2 * M1 + SW2 * M2
        MN = neutralino_matrix(mu, M1, M2, tb)
        evals, evecs = np.linalg.eigh(MN)
        for i in range(4):
            l = evals[i]
            v = evecs[:, i]
            P_val = (l - M1)*(l - M2)*(l**2 - mu**2) - MZ**2 * (l - Mgam)*(l + mu*s2b)
            dP_val = ((l - M2)*(l**2 - mu**2) + (l - M1)*(l**2 - mu**2)
                      + 2.0*l*(l - M1)*(l - M2) - MZ**2 * ((l + mu*s2b) + (l - Mgam)))
            yh_num = abs((SW*v[0] - CW*v[1])*(-cb*v[2] + sb*v[3]))
            gZ_num = abs(0.5*(v[3]**2 - v[2]**2))
            yh_ana = MZ * abs((l - Mgam)*(l + mu*s2b)) / abs(dP_val)
            gZ_ana = MZ**2 * abs(c2b) * abs(l - Mgam) / (2.0 * abs(dP_val))
            max_err_P = max(max_err_P, abs(P_val) / max(1.0, abs(dP_val)))
            max_err_yh = max(max_err_yh, abs(yh_num - yh_ana))
            max_err_gZ = max(max_err_gZ, abs(gZ_num - gZ_ana))
            if yh_num > 1e-5:
                r_num = gZ_num / yh_num
                r_ana = MZ * abs(c2b) / (2.0 * abs(l + mu*s2b))
                max_err_ratio = max(max_err_ratio, abs(r_num - r_ana) / max(1.0, r_ana))
    print(f"    max root err |P_N/P_N'| = {max_err_P:.3e} GeV")
    print(f"    max |yh_num - yh_ana|   = {max_err_yh:.3e}")
    print(f"    max |gZ_num - gZ_ana|   = {max_err_gZ:.3e}")
    print(f"    max rel err |gZ/yh|     = {max_err_ratio:.3e}")
    assert max_err_P < 1e-10 and max_err_yh < 1e-12 and max_err_gZ < 1e-11 and max_err_ratio < 1e-9

    # Explicit all-orders IVT check that M_gamma = +/- mu gives a decoupled chi_2^0, never LSP
    n_mgam_tested, n_mgam_lsp, n_m1eqm2_tested, n_m1eqm2_lsp = 0, 0, 0, 0
    for _ in range(5000):
        mu = rng.uniform(100.0, 2000.0) * rng.choice([-1.0, 1.0])
        target = rng.choice([-1.0, 1.0]) * mu
        M1 = rng.uniform(abs(mu) + 1.0, 8000.0) * rng.choice([-1.0, 1.0])
        M2 = (target - CW2 * M1) / SW2
        if abs(M2) <= abs(mu):
            continue
        tb = 10.0**rng.uniform(0.005, 1.7)
        evals, _, _, _, _, _, yh, gZ, _ = diag_ewino(mu, M1, M2, tb)
        n_mgam_tested += 1
        if np.argmin(np.abs(evals - target)) == 0:
            n_mgam_lsp += 1
        assert yh > 0.0 and gZ > 0.0
    for _ in range(1000):
        mu = rng.uniform(100.0, 2000.0) * rng.choice([-1.0, 1.0])
        M = rng.uniform(abs(mu) + 1.0, 8000.0) * rng.choice([-1.0, 1.0])
        tb = 10.0**rng.uniform(0.005, 1.7)
        evals, _, _, _, _, _, yh, gZ, _ = diag_ewino(mu, M, M, tb)
        n_m1eqm2_tested += 1
        if np.argmin(np.abs(evals - M)) == 0:
            n_m1eqm2_lsp += 1
        assert yh > 0.0 and gZ > 0.0
    print(f"    M_gamma = +/- mu IVT check: {n_mgam_tested} Higgsino points tested, LSP=M_gamma count = {n_mgam_lsp} (strictly 0)")
    print(f"    M1 = M2 IVT check:          {n_m1eqm2_tested} Higgsino points tested, LSP=M1 count      = {n_m1eqm2_lsp} (strictly 0)")
    assert n_mgam_lsp == 0 and n_m1eqm2_lsp == 0

    # -------------------------------------------------------------------------
    # TEST 2: Theorem 1 (New) — Exact Non-Perturbative Dirac Manifold (dM0 = 0),
    #         All 4 Sign Quadrants, M1+M2=0 Edge Case, & Three Asymptotic Laws
    # -------------------------------------------------------------------------
    print("\n[2] Theorem 1 (New): Verifying Exact Dirac Manifold & Asymptotic Laws (All 4 Sign Quadrants)...")
    max_dirac_mass_err, max_dirac_yh_err, max_eq9_exact_err = 0.0, 0.0, 0.0
    for mu in [-1100.0, -500.0, -200.0, 200.0, 500.0, 1100.0]:
        for tb in [1.6, 2.0, 5.0, 10.0]:
            s2b = 2.0 * tb / (1.0 + tb**2)
            beta = math.atan(tb)
            sb, cb = math.sin(beta), math.cos(beta)
            for M1 in [2000.0, -2000.0, 10000.0, -10000.0]:
                M2 = exact_dirac_M2(mu, M1, tb)
                Mgam = CW2 * M1 + SW2 * M2
                m_exact = math.sqrt(mu**2 + MZ**2 * (Mgam - mu * s2b) / (M1 + M2))
                evals, evecs, mN, _, _, _, _, _, _ = diag_ewino(mu, M1, M2, tb)
                max_dirac_mass_err = max(max_dirac_mass_err, abs(mN[0] - m_exact), abs(mN[1] - m_exact))
                pair_vals = {}
                for k in (0, 1):
                    lk = evals[k]
                    sgn_l = 1.0 if lk > 0 else -1.0
                    prod_M = (m_exact - sgn_l * M1) * (m_exact - sgn_l * M2)
                    yh_dirac_exact = (MZ * abs(m_exact**2 - Mgam * mu * s2b) / (2.0 * m_exact * abs(m_exact**2 + M1 * M2))
                                      * abs(prod_M / (prod_M + m_exact**2 - mu**2 - MZ**2)))
                    vk = evecs[:, k]
                    yh_k = abs((SW * vk[0] - CW * vk[1]) * (-cb * vk[2] + sb * vk[3]))
                    gZ_k = abs(0.5 * (vk[3]**2 - vk[2]**2))
                    max_dirac_yh_err = max(max_dirac_yh_err, abs(yh_k - yh_dirac_exact))
                    pair_vals[1 if lk * mu > 0 else -1] = (yh_k, gZ_k)
                # Verify exact Eq. (9) including |y_h(-sign(mu)m) / y_h(+sign(mu)m)|^2
                sd_ratio_exact = (pair_vals[-1][1] / pair_vals[+1][1])**2
                eq9_exact = (pair_vals[-1][0] / pair_vals[+1][0])**2 * ((m_exact + abs(mu) * s2b) / (m_exact - abs(mu) * s2b))**2
                max_eq9_exact_err = max(max_eq9_exact_err, abs(sd_ratio_exact - eq9_exact) / eq9_exact)

    # Edge-case check: codimension-2 locus M1 + M2 = 0, M_gamma = mu * sin(2*beta) (P_odd == 0)
    max_m1m2_zero_err = 0.0
    for mu in [-200.0, 200.0]:
        for tb in [1.6, 2.0, 3.0]:
            s2b = 2.0 * tb / (1.0 + tb**2)
            M1c = mu * s2b / (CW2 - SW2)
            M2c = -M1c
            Bq = -(mu**2 + M1c**2 + MZ**2)
            Cq = mu**2 * M1c**2 + MZ**2 * (mu * s2b)**2
            m_q = math.sqrt(0.5 * (-Bq - math.sqrt(Bq**2 - 4.0 * Cq)))
            evals, _, mN, _, _, _, yh, _, _ = diag_ewino(mu, M1c, M2c, tb)
            Mgam = CW2 * M1c + SW2 * M2c
            prod_M = (m_q - M1c) * (m_q - M2c)
            yh_q = (MZ * abs(m_q**2 - Mgam * mu * s2b) / (2.0 * m_q * abs(m_q**2 + M1c * M2c))
                    * abs(prod_M / (prod_M + m_q**2 - mu**2 - MZ**2)))
            max_m1m2_zero_err = max(max_m1m2_zero_err, abs(mN[0] - m_q), abs(mN[1] - m_q), abs(yh - yh_q))

    print(f"    Exact closed-form Dirac mass err (all 4 quadrants):  {max_dirac_mass_err:.3e} GeV")
    print(f"    Exact closed-form Dirac |yh| err (all 4 quadrants):  {max_dirac_yh_err:.3e}")
    print(f"    Exact Eq. (9) SD-jump rel err (all 4 quadrants):     {max_eq9_exact_err:.3e}")
    print(f"    Codimension-2 M1+M2=0 Dirac mass & |yh| err:         {max_m1m2_zero_err:.3e}")
    assert max_dirac_mass_err < 1e-8 and max_dirac_yh_err < 1e-12 and max_eq9_exact_err < 1e-6 and max_m1m2_zero_err < 1e-11

    print("    Asymptotic scaling & exact-sign SD discontinuity check at |mu| = 200 GeV, |M1| = 20 TeV:")
    for tb in [1.6, 2.0, 5.0, 10.0]:
        s2b = 2.0 * tb / (1.0 + tb**2)
        c2b = (1.0 - tb**2) / (1.0 + tb**2)
        for mu in [+200.0, -200.0]:
            for M1 in [+20000.0, -20000.0]:
                M2 = exact_dirac_M2(mu, M1, tb)
                Mgam = CW2 * M1 + SW2 * M2
                obs = eval_observables(mu, M1, M2, tb)
                yh_as = MZ * SW2 * abs(mu) * c2b**2 / (2.0 * CW2 * M1**2)
                dMp_as = (1.0 if mu * M1 > 0 else -1.0) * MZ**2 * SW2 * s2b / abs(M1)
                M2_a = solve_M2_for_dM0(mu, M1, tb, 1e-7, side=+1)
                M2_b = solve_M2_for_dM0(mu, M1, tb, 1e-7, side=-1)
                obs_a = eval_observables(mu, M1, M2_a, tb)
                obs_b = eval_observables(mu, M1, M2_b, tb)
                # Explicitly enforce sign(lambda_1 * mu) = -1 in numerator, +1 in denominator!
                if obs_a["l1"] * mu < 0:
                    obs_neg, obs_pos = obs_a, obs_b
                else:
                    obs_neg, obs_pos = obs_b, obs_a
                assert obs_neg["l1"] * mu < 0 and obs_pos["l1"] * mu > 0
                sd_jump_num = obs_neg["sigma_SDn"] / obs_pos["sigma_SDn"]
                sd_jump_ana = ((tb + 1.0) / (tb - 1.0))**4
                if mu > 0 and M1 > 0:
                    print(f"      tb={tb:4.1f} M1=+20TeV: Mgam/(mu*s2b)={Mgam/(mu*s2b):.4f} | yh/yh_as={obs['yh']/yh_as:.4f} | dMp_t/dMp_as={obs['dMp_tree']/dMp_as:.4f} | SD(-)/SD(+)={sd_jump_num:6.2f} (ana={sd_jump_ana:6.2f})")
                assert abs(obs["yh"] / yh_as - 1.0) < 0.02
                assert abs(obs["dMp_tree"] / dMp_as - 1.0) < 0.05
                assert abs(sd_jump_num / sd_jump_ana - 1.0) < 0.02

    # -------------------------------------------------------------------------
    # TEST 3: Chargino Decay Calibration (Meson + Parton-Matched) & Pion Jump
    # -------------------------------------------------------------------------
    print("\n[3] Verifying Meson+Parton Chargino Decay Calibration & Pion-Threshold Jump...")
    g_wino_165 = ((4.0 / (2.0 * math.pi)) * GF**2 * VUD**2 * F_PI**2 * 0.165**3 * math.sqrt(1.0 - (M_PI / 0.165)**2)
                  + 4.0 * (GF**2 * 0.165**5 / (30.0 * math.pi**3)) * (phi_lepton_3body(M_E/0.165) + phi_lepton_3body(M_MU/0.165)))
    ctau_wino_165 = HBAR_C / g_wino_165
    print(f"    Pure Wino calibration (dm = 165 MeV): c*tau = {ctau_wino_165:.3f} cm (tau = {ctau_wino_165/C_CM_PER_NS:.4f} ns)")
    assert 5.4 < ctau_wino_165 < 6.2
    print("    Higgsino c*tau & BRs (1-ch: m_N1<m_C1<m_N2 vs 2-ch Dirac: m_N1~m_N2<m_C1):")
    for dm in [0.100, 0.139, 0.145, 0.200, 0.343, 0.355, 0.500, 1.000, 1.500, 3.500, 5.000, 8.250]:
        _, ct1, _ = chargino_width_and_ctau(dm, dm + 1.0, pure_higgsino=True)
        _, ct2, br2 = chargino_width_and_ctau(dm, 0.00035, pure_higgsino=True)
        print(f"      dMp={dm*1e3:6.1f} MeV | 1-ch={ct1:10.5f} cm | 2-ch={ct2:10.5f} cm ({ct2/C_CM_PER_NS:8.4f} ns) | BR(e+mu)={100*(br2['e']+br2['mu']):5.1f}% BR(tau)={100*br2['tau']:4.1f}% BR(had)={100*br2['had']:5.1f}%")
    _, ct_below, _ = chargino_width_and_ctau(0.139, 0.00035, pure_higgsino=True)
    _, ct_above, _ = chargino_width_and_ctau(0.150, 0.00035, pure_higgsino=True)
    jump_ratio = ct_below / ct_above
    print(f"    Discontinuous pion-threshold jump (139 -> 150 MeV, 2-ch Dirac): {ct_below:.1f} cm -> {ct_above:.2f} cm (factor {jump_ratio:.1f}x)")
    assert ct_below > 1200.0 and jump_ratio > 40.0
    # Explicit 1.5 GeV exclusive-to-parton matching check:
    g_m_lo1, _, _ = chargino_width_and_ctau(1.5 - 1e-7, 10.0, pure_higgsino=True)
    g_m_hi1, _, _ = chargino_width_and_ctau(1.5, 10.0, pure_higgsino=True)
    match_jump_1 = (g_m_hi1 - g_m_lo1) / g_m_hi1
    g_m_lo2, _, _ = chargino_width_and_ctau(1.5 - 1e-7, 0.00035, pure_higgsino=True)
    g_m_hi2, _, _ = chargino_width_and_ctau(1.5 + 0.00035 + 1e-7, 0.00035, pure_higgsino=True)
    match_jump_2 = (g_m_hi2 - g_m_lo2) / g_m_hi2
    print(f"    Exclusive-to-parton matching jump at 1.5 GeV: {100*match_jump_1:.2f}% (1-ch) / {100*match_jump_2:.2f}% (2-ch Dirac; omitted 3pi/4pi modes below 1.5 GeV)")
    assert 0.20 < match_jump_1 < 0.24 and 0.20 < match_jump_2 < 0.24
    # Explicit direct prompt BR(e+mu) range across Delta M_+ in [2.2, 10.0] GeV:
    br_scan_vals = []
    for dm_s in np.linspace(2.2, 10.0, 200):
        _, _, br_s = chargino_width_and_ctau(float(dm_s), 0.005, pure_higgsino=True)
        br_scan_vals.append(100.0 * (br_s["e"] + br_s["mu"]))
    print(f"    Direct prompt BR(e+mu) across dMp in [2.2, 10.0] GeV: [{min(br_scan_vals):.2f}%, {max(br_scan_vals):.2f}%] (22.2%-33.3%)")
    assert 22.1 < min(br_scan_vals) < 22.3 and 33.2 < max(br_scan_vals) < 33.4

    # -------------------------------------------------------------------------
    # TEST 4: Calibration vs Martin (2412.08958 Fig 4.2, GUT M2 = 1.8 M1 > 0)
    # -------------------------------------------------------------------------
    print("\n[4] Calibration vs Martin (arXiv:2412.08958 Fig 4.2, GUT M2 = 1.8 M1 > 0, thermal)...")
    for m_t in [500.0, 1100.0]:
        parts = []
        for tb, sgn in [(1.6, -1), (2.0, -1), (10.0, -1), (1.6, +1)]:
            mu = sgn * m_t
            def _dd_excess(mu_v, m1_v, m2_v, tb_v, xm_v, lm_v):
                ob = eval_observables(mu_v, m1_v, m2_v, tb_v, xm_v, lm_v)
                return max(ob["rSI"], ob["rSD"]) - 1.0
            M1_min = brentq(lambda x: _dd_excess(mu, x, 1.8*x, tb, "thermal", "LZ24"),
                            m_t + 1.0, 1e6, xtol=1e-4)
            obs = eval_observables(mu, M1_min, 1.8*M1_min, tb, "thermal", "LZ24")
            parts.append(f"({tb},{sgn:+d})={obs['dMp']:.2f} GeV")
        print(f"    m = {m_t:4.0f} GeV: " + ", ".join(parts))

    # -------------------------------------------------------------------------
    # TEST 5: Global Max Delta M_+ Across ALL 4 Quadrants (LZ-2024 & 90% CL Fog)
    # -------------------------------------------------------------------------
    print("\n[5] Global Max Delta M_+: Martin GUT Ray vs Global Same-Sign Supremum vs Opposite-Sign (+,-)")

    def get_M2_optimal_side(mu_abs, M1, tb, target_dM0, xi_mode, lim_mode, fN_1L_sign=0.0, use_2L=False):
        best = None
        best_val = float("inf")
        for side in (+1, -1):
            M2 = solve_M2_for_dM0(mu_abs, M1, tb, target_dM0, side=side)
            if M2 is None:
                M2 = exact_dirac_M2(mu_abs, M1, tb)
            if M2 is None or abs(M2) <= mu_abs:
                continue
            obs = eval_observables(mu_abs, M1, M2, tb, xi_mode, lim_mode, fN_1L_sign, use_2L)
            val = max(obs["rSI"], obs["rSD"])
            if val < best_val:
                best_val = val
                best = (M2, obs)
        return best

    def find_os_M1_min(mu_abs, sgnM1, tb, xi_mode, lim_mode, target_dM0=0.002, fN_1L_sign=0.0, use_2L=False):
        def g(M1a):
            res = get_M2_optimal_side(mu_abs, sgnM1 * M1a, tb, target_dM0, xi_mode, lim_mode, fN_1L_sign, use_2L)
            if res is None:
                return 1e3
            _, obs = res
            return max(obs["rSI"], obs["rSD"]) - 1.0

        lo = mu_abs + 2.0
        while get_M2_optimal_side(mu_abs, sgnM1 * lo, tb, target_dM0, xi_mode, lim_mode, fN_1L_sign, use_2L) is None and lo < 5.0 * mu_abs:
            lo += 2.0
        if g(lo) <= 0.0:
            return lo
        hi = lo * 1.5
        while g(hi) > 0.0 and hi < 1e6:
            hi *= 1.5
        return brentq(g, lo, hi, xtol=1e-4)

    for lim_mode, xi_mode in [("LZ24", "nonthermal"), ("LZ24", "thermal"), ("fog90", "nonthermal"), ("fog90", "thermal")]:
        print(f"\n    --- {lim_mode} | {xi_mode} (Delta M0 = 2.0 MeV on OS branch) ---")
        print(f"    {'|mu|':>5s} {'tb':>4s} | {'GUT(+)':>7s} {'GUT(-)':>7s} | {'SS_all(+)':>9s} {'SS_all(-)':>9s} | {'OS(+,-)':>8s} {'[1L band]':>13s} | {'OS/GUT+':>7s} {'OS/SS+':>7s} {'OS/SS-':>7s} | {'M1_OS':>7s} {'M2_OS':>8s}")
        for mu_abs in [200.0, 500.0, 1100.0]:
            if xi_mode == "thermal" and mu_abs == 1100.0:
                continue
            for tb in [1.6, 2.0, 5.0, 10.0]:
                gut, ss_all = {}, {}
                for sgn_mu in (+1, -1):
                    mu = sgn_mu * mu_abs
                    def _dd_ray(t, r_ratio):
                        ob = eval_observables(mu, t, r_ratio * t, tb, xi_mode, lim_mode)
                        return max(ob["rSI"], ob["rSD"]) - 1.0
                    M1g = brentq(lambda x: _dd_ray(x, 1.8), mu_abs + 1.0, 2e6, xtol=1e-3)
                    gut[sgn_mu] = eval_observables(mu, M1g, 1.8*M1g, tb, xi_mode, lim_mode)["dMp"]
                    best_ss = 0.0
                    for r in np.geomspace(1e-3, 1e3, 150):
                        t_min = (mu_abs + 1.0) / min(1.0, r)
                        t_sol = t_min if _dd_ray(t_min, r) <= 0.0 else brentq(lambda t: _dd_ray(t, r), t_min, max(2e7, 1e4*t_min), xtol=1e-3)
                        dMp_r = eval_observables(mu, t_sol, r*t_sol, tb, xi_mode, lim_mode)["dMp"]
                        if dMp_r > best_ss:
                            best_ss = dMp_r
                    ss_all[sgn_mu] = best_ss

                M1_os = find_os_M1_min(mu_abs, +1, tb, xi_mode, lim_mode, 0.002, 0.0)
                M2_os, obs_os = get_M2_optimal_side(mu_abs, M1_os, tb, 0.002, xi_mode, lim_mode, 0.0)
                dMp_os = obs_os["dMp"]

                M1_a = find_os_M1_min(mu_abs, +1, tb, xi_mode, lim_mode, 0.002, -1.0)
                M1_b = find_os_M1_min(mu_abs, +1, tb, xi_mode, lim_mode, 0.002, +1.0)
                _, obs_a = get_M2_optimal_side(mu_abs, M1_a, tb, 0.002, xi_mode, lim_mode, -1.0)
                _, obs_b = get_M2_optimal_side(mu_abs, M1_b, tb, 0.002, xi_mode, lim_mode, +1.0)
                dMp_lo, dMp_hi = min(obs_a["dMp"], obs_b["dMp"]), max(obs_a["dMp"], obs_b["dMp"])

                print(f"    {mu_abs:5.0f} {tb:4.1f} | {gut[+1]:6.2f}G {gut[-1]:6.2f}G | {ss_all[+1]:8.2f}G {ss_all[-1]:8.2f}G | {dMp_os:7.2f}G [{dMp_lo:4.2f},{dMp_hi:4.2f}] | {dMp_os/gut[+1]:6.2f}x {dMp_os/ss_all[+1]:6.2f}x {dMp_os/ss_all[-1]:6.2f}x | {M1_os:+7.0f} {M2_os:+8.0f}")

    # -------------------------------------------------------------------------
    # TEST 6: Quantitative Collider Partial Check (ATLAS 1911.12606 C1C1 HEPData
    #         SR-E Check + Inclusive Single-Soft-Lepton vs SFOS Production Rates)
    # -------------------------------------------------------------------------
    print("\n[6] Quantitative Collider Analysis of the Inverted Corridor (Untested Expectation):")
    # 6a) Validate HEPData + XSWG normalization against ATLAS 1911.12606 Table 19 (155, 150) at 140/fb
    sc_152 = float(np.exp(_f_c1c1_low(152.5)))
    sn_152 = float(np.exp(_f_n1n2_low(152.5)))
    snc_152 = float(np.exp(_f_n2c1_low(152.5)))
    fp = ATLAS_1911_TAB19_CHECK["N2C1p_frac"]
    n_c1c1 = sc_152 * 140.0 * ATLAS_1911_TAB19_CHECK["C1C1_Aeff_1e4"] * 1e-4
    n_n2n1 = sn_152 * 140.0 * ATLAS_1911_TAB19_CHECK["N2N1_Aeff_1e4"] * 1e-4
    n_n2c1 = snc_152 * 140.0 * (fp * ATLAS_1911_TAB19_CHECK["N2C1p_Aeff_1e4"] + (1.0 - fp) * ATLAS_1911_TAB19_CHECK["N2C1m_Aeff_1e4"]) * 1e-4
    n_tot_tab19 = n_c1c1 + n_n2n1 + n_n2c1
    pub_tab19 = ATLAS_1911_TAB19_CHECK["Table19_published_events"]
    rel_err_tab19 = abs(n_tot_tab19 - pub_tab19) / pub_tab19
    print(f"    ATLAS 1911.12606 Table 19 validation (mN2=155, mN1=150, 140/fb, SR-E-high):")
    print(f"      C1C1={n_c1c1:.2f} + N2N1={n_n2n1:.2f} + N2C1={n_n2c1:.2f} = {n_tot_tab19:.2f} vs published {pub_tab19:.2f} (rel err = {100*rel_err_tab19:.2f}%)")
    assert rel_err_tab19 < 0.02

    # 6b) C1C1-only SR-E yields at 139/fb vs Table 10 limits, AND inclusive 1l vs SFOS rates
    print("    Published HEPData C1C1-only SR-E yields (139/fb) & inclusive 1l vs SFOS rates (13 TeV):")
    print(f"    {'mC1':>5s} {'dM+':>4s} | {'sigC1C1':>7s} {'sig1C+N':>7s} | {'N_hi':>5s} {'N_med':>5s} {'N_lo':>5s} {'N_tot':>6s} | {'BR(e+mu)':>8s} | {'sig*BR(SFOS)':>12s} {'sig*BR(1l)':>10s} {'1l/SFOS':>7s}")
    br_tau_e, br_tau_mu = 0.1782, 0.1739  # PDG 2024 BR(tau -> e nu nubar, mu nu nubar)
    tau_1l_shifts, tau_ratios_inc = [], []
    for mC1, dMp in [(105.0, 5.0), (110.0, 10.0), (132.5, 7.5), (155.0, 5.0), (160.0, 10.0), (182.5, 7.5), (185.0, 10.0), (205.0, 5.0), (210.0, 10.0)]:
        ah, am, al = ATLAS_1911_C1C1_AEFF_1E4[(mC1, dMp)]
        sc = float(np.exp(_f_c1c1_low(mC1)))
        s_cn = 2.0 * float(np.exp(_f_n2c1_low(mC1)))  # N1C1 + N2C1 combined
        nh, nm, nl = sc * 139.0 * ah * 1e-4, sc * 139.0 * am * 1e-4, sc * 139.0 * al * 1e-4
        _, _, br = chargino_width_and_ctau(dMp, 0.005, pure_higgsino=True)
        br_l = br["e"] + br["mu"]
        br_sfos = br["e"]**2 + br["mu"]**2
        # Inclusive single soft-lepton (e or mu) rate: (N1C1+N2C1)*BR(l) + C1C1 * 2*BR(l)*(1-BR(l))
        rate_sfos = sc * br_sfos
        rate_1l = s_cn * br_l + sc * 2.0 * br_l * (1.0 - br_l)
        # Secondary leptons from C1 -> tau nu -> l nu nubar nu:
        br_e_inc = br["e"] + br["tau"] * br_tau_e
        br_mu_inc = br["mu"] + br["tau"] * br_tau_mu
        br_l_inc = br_e_inc + br_mu_inc
        rate_sfos_inc = sc * (br_e_inc**2 + br_mu_inc**2)
        rate_1l_inc = s_cn * br_l_inc + sc * 2.0 * br_l_inc * (1.0 - br_l_inc)
        tau_1l_shifts.append(100.0 * (rate_1l_inc / rate_1l - 1.0))
        tau_ratios_inc.append(rate_1l_inc / rate_sfos_inc)
        print(f"    {mC1:5.1f} {dMp:4.1f} | {sc:7.1f} {s_cn:7.1f} | {nh:5.2f} {nm:5.2f} {nl:5.2f} {nh+nm+nl:6.2f} | {100*br_l:7.1f}% | {rate_sfos:9.2f} fb {rate_1l:7.1f} fb {rate_1l/rate_sfos:6.1f}x")
    print(f"    Secondary tau->l inclusion shift: +{min(tau_1l_shifts):.1f}% to +{max(tau_1l_shifts):.1f}% in inclusive 1l rate; 1l/SFOS ratio -> {min(tau_ratios_inc):.1f}x to {max(tau_ratios_inc):.1f}x")
    assert 8.4 < min(tau_1l_shifts) < 8.8 and 13.4 < max(tau_1l_shifts) < 13.8
    assert 36.5 < min(tau_ratios_inc) < 37.5 and 39.8 < max(tau_ratios_inc) < 40.6
    print(f"    ATLAS 1911.12606 Table 10 SR-E inclusive 95% CL upper limits (S_obs^95 / S_exp^95):")
    print("      " + ", ".join(f"{k}: {v[0]:.0f} / {v[1]:.0f}" for k, v in ATLAS_1911_TAB10_SRE.items()))

    # 6c) Pure-Higgsino HSCP cross-section intersection with ATLAS 2612.11394 Fig 9a (0.11 fb)
    m_hscp_pair = brentq(lambda m: float(np.exp(_f_c1c1_high(m))) - 0.11, 700.0, 1200.0)
    print(f"    ATLAS 2612.11394 MS-ToF HSCP check (sigma_obs^95(C1C1) ~ 0.11 fb, Fig 9a):")
    print(f"      Pure-Higgsino C1C1-only intersects 0.11 fb at m(C1) = {m_hscp_pair:.1f} GeV;")
    print(f"      At 1100 GeV: sigma(C1C1) = {XSWG_C1C1_HIGH[6]:.4f} fb, sigma(N1C1+N2C1) = {XSWG_N1C1_N2C1_HIGH[6]:.4f} fb (total >=1 C1 = {XSWG_C1C1_HIGH[6]+XSWG_N1C1_N2C1_HIGH[6]:.4f} fb).")

    # -------------------------------------------------------------------------
    # TEST 7: Exact Two-Branch Phase Diagram at Delta M0 = 350 keV (LZ-2026)
    # -------------------------------------------------------------------------
    print("\n[7] Exact Two-Branch Phase Diagram & Chargino Lifetime at Delta M0 = 350 keV (LZ-2026)...")
    # Cross-check Cheung-Kang-Kumar (2609.08712) single opposite-sign point:
    obs_ckk = eval_observables(1091.0, -38600.0, 130100.0, 10.0, "nonthermal", "LZ24")
    _, ct_ckk, _ = chargino_width_and_ctau(obs_ckk["dMp"], obs_ckk["dM0"], pure_higgsino=True)
    print(f"    Check Cheung-Kang-Kumar (2609.08712) point (mu=1091, M1=-38.6TeV, M2=+130.10TeV, tb=10):")
    print(f"      dM0 = {obs_ckk['dM0']*1e6:.1f} keV, dMp_tree = {obs_ckk['dMp_tree']*1e3:+.2f} MeV (2609.08712: -9.2 MeV), dMp = {obs_ckk['dMp']*1e3:.1f} MeV, 2-ch c*tau = {ct_ckk:.3f} cm")

    for mu_abs in [200.0, 500.0, 1100.0]:
        dMp_r1 = rad_dMp_1L(mu_abs)
        dMp_r2 = rad_dMp_2L_Yamada(mu_abs)
        _, ct_pure, _ = chargino_width_and_ctau(dMp_r1, 0.00035, pure_higgsino=True)
        print(f"\n    === |mu| = {mu_abs:.0f} GeV | Pure-rad dMp: 1L={dMp_r1*1e3:.2f} MeV (2L Yamada={dMp_r2*1e3:.2f} MeV), pure 2-ch c*tau={ct_pure:.3f} cm ===")
        print(f"    {'tb':>4s} | {'M1_LZ(-)':>8s} {'M1_LZ(+)':>8s} | {'min dMp(-)':>10s} {'max dMp(+)':>10s} | {'CLSP (dMp<0) [GeV]':>20s} | {'HSCP (0<dMp<m_pi) [GeV]':>23s} | {'c*tau(+) [cm]':>13s}")
        for tb in [1.6, 2.0, 2.5, 3.0, 4.0, 5.0, 7.0, 10.0, 20.0]:
            M1_lz_neg = find_os_M1_min(mu_abs, -1, tb, "nonthermal", "LZ24", 0.00035, 0.0)
            M1_lz_pos = find_os_M1_min(mu_abs, +1, tb, "nonthermal", "LZ24", 0.00035, 0.0)
            _, obs_pos = get_M2_optimal_side(mu_abs, +M1_lz_pos, tb, 0.00035, "nonthermal", "LZ24")
            _, ct_pos, _ = chargino_width_and_ctau(obs_pos["dMp"], obs_pos["dM0"], obs_pos["evals"], obs_pos["evecs"], obs_pos["U"], obs_pos["V"], pure_higgsino=False)

            def dMp_neg_fn(M1a):
                _, ob = get_M2_optimal_side(mu_abs, -M1a, tb, 0.00035, "nonthermal", "LZ24")
                return ob["dMp"]

            grid = np.geomspace(M1_lz_neg, 1e5, 300)
            vals = np.array([dMp_neg_fn(x) for x in grid])
            imin = int(np.argmin(vals))
            min_dMp = vals[imin]
            if min_dMp < 0.0:
                clsp_lo = M1_lz_neg if vals[0] < 0.0 else brentq(dMp_neg_fn, grid[0], grid[imin], xtol=1e-3)
                clsp_hi = brentq(dMp_neg_fn, grid[imin], 1e5, xtol=1e-3)
                clsp_str = f"[{clsp_lo:6.0f}, {clsp_hi:6.0f}]"
            else:
                clsp_str = "none"
                clsp_hi = None
            if min_dMp < M_PI:
                hscp_hi = brentq(lambda x: dMp_neg_fn(x) - M_PI, grid[imin], 1e5, xtol=1e-3)
                if clsp_hi is not None:
                    hscp_lo = clsp_hi
                elif vals[0] < M_PI:
                    hscp_lo = M1_lz_neg
                else:
                    hscp_lo = brentq(lambda x: dMp_neg_fn(x) - M_PI, grid[0], grid[imin], xtol=1e-3)
                hscp_str = f"[{hscp_lo:6.0f}, {hscp_hi:6.0f}]"
            else:
                hscp_str = "none"
            print(f"    {tb:4.1f} | {M1_lz_neg:8.1f} {M1_lz_pos:8.1f} | {min_dMp*1e3:+9.1f}M {obs_pos['dMp']*1e3:+9.1f}M | {clsp_str:>20s} | {hscp_str:>23s} | {ct_pos:13.3e}")
            if mu_abs == 1100.0 and tb == 1.6:
                M2_clsp, _ = get_M2_optimal_side(mu_abs, -clsp_hi, tb, 0.00035, "nonthermal", "LZ24")
                M2_hscp, _ = get_M2_optimal_side(mu_abs, -hscp_hi, tb, 0.00035, "nonthermal", "LZ24")
                s2b_16 = 2.0 * tb / (1.0 + tb**2)
                dM2_as = mu_abs * s2b_16 / SW2
                dM2_clsp = M2_clsp - (CW2 / SW2) * clsp_hi
                dM2_hscp = M2_hscp - (CW2 / SW2) * hscp_hi
                print(f"      -> [exact M2 at |mu|=1.1 TeV, tb=1.6]: CLSP edge (|M1|={clsp_hi:.0f} GeV) -> M2={M2_clsp:+.0f} GeV ({abs(M2_clsp)/1e3:.2f} TeV, shift +{dM2_clsp/1e3:.2f} TeV vs naive); HSCP edge (|M1|={hscp_hi:.0f} GeV) -> M2={M2_hscp:+.0f} GeV ({abs(M2_hscp)/1e3:.2f} TeV, shift +{dM2_hscp/1e3:.2f} TeV); asymptotic +mu*s2b/sW^2 = +{dM2_as/1e3:.2f} TeV")

        # 2-loop Yamada (-3.0 MeV heavy Higgsino doublet) shift check at tb=2.0
        def dMp_neg_2L(M1a):
            _, ob = get_M2_optimal_side(mu_abs, -M1a, 2.0, 0.00035, "nonthermal", "LZ24", use_2L=True)
            return ob["dMp"]
        M1_lz_2 = find_os_M1_min(mu_abs, -1, 2.0, "nonthermal", "LZ24", 0.00035, 0.0, use_2L=True)
        clsp_hi_2L = brentq(dMp_neg_2L, M1_lz_2 + 50.0, 1e5, xtol=1e-3)
        hscp_hi_2L = brentq(lambda x: dMp_neg_2L(x) - M_PI, clsp_hi_2L, 1e5, xtol=1e-3)
        print(f"    [2L Yamada -3.0 MeV check at tb=2.0]: CLSP upper edge = {clsp_hi_2L:.0f} GeV, HSCP upper edge = {hscp_hi_2L:.0f} GeV")

    # -------------------------------------------------------------------------
    # TEST 8: Six Benchmark Spectra (BM1-BM6) with Upgraded Widths, BRs & Collider Metrics
    # -------------------------------------------------------------------------
    print("\n[8] Benchmark Spectra (BM1-BM4: Inverted Corridor [Untested LHC Expectation]; BM5-BM6: LZ-2026)...")
    benchmarks = [
        ("BM1 (Natural, LZ24, thermal)",     180.0,  350.0, 2.0, 0.005,   "thermal",    "LZ24"),
        ("BM2 (Natural, 90% nu-fog, therm)", 180.0,  550.0, 2.0, 0.005,   "thermal",    "fog90"),
        ("BM3 (Natural, 90% nu-fog, xi=1)",  200.0,  850.0, 1.6, 0.005,   "nonthermal", "fog90"),
        ("BM4 (500 GeV, 90% nu-fog, xi=1)",  500.0, 1300.0, 1.6, 0.005,   "nonthermal", "fog90"),
        ("BM5 (1.1 TeV LZ-2026 prompt)",    1100.0, 1750.0, 2.0, 0.00035, "nonthermal", "LZ24"),
        ("BM6 (1.1 TeV LZ-2026 HSCP)",      1100.0,-4500.0, 2.0, 0.00035, "nonthermal", "LZ24"),
    ]
    for name, mu, M1, tb, target_dM0, xm, lm in benchmarks:
        M2, obs = get_M2_optimal_side(mu, M1, tb, target_dM0, xm, lm)
        _, ct, br = chargino_width_and_ctau(obs["dMp"], obs["dM0"], obs["evals"], obs["evecs"], obs["U"], obs["V"], pure_higgsino=False)
        mC1_phys = obs["m1"] + obs["dMp"]
        extra = ""
        if 102.5 <= mC1_phys <= 215.0 and 2.5 <= obs["dMp"] <= 15.0:
            aeff_1e4 = float(_interp_c1c1_sre_sum(mC1_phys, obs["dMp"]))
            sc = float(np.exp(_f_c1c1_low(mC1_phys)))
            s_cn = 2.0 * float(np.exp(_f_n2c1_low(mC1_phys)))
            n_sre = sc * 139.0 * aeff_1e4 * 1e-4
            br_l = br["e"] + br["mu"]
            r_sfos = sc * (br["e"]**2 + br["mu"]**2)
            r_1l = s_cn * br_l + sc * 2.0 * br_l * (1.0 - br_l)
            extra = f" | SR-E(C1C1)={n_sre:.2f} ev, sig*BR(SFOS)={r_sfos:.2f} fb, sig*BR(1l)={r_1l:.1f} fb"
        print(f"    {name:34s}: mu={mu:6.1f}, M1={M1:+7.1f}, M2={M2:+8.1f}, tb={tb:3.1f}")
        print(f"      -> m1={obs['m1']:6.1f} GeV, mC1={mC1_phys:6.1f} GeV, dM0={obs['dM0']*1e3:6.2f} MeV, dMp={obs['dMp']*1e3:+7.1f} MeV, c*tau={ct:.3e} cm, BR(e+mu)={100*(br['e']+br['mu']):4.1f}%, SI/lim={obs['rSI']:.3f}, SD/lim={obs['rSD']:.4f}{extra}")
        if name.startswith("BM5"):
            _, ct_pure_1100, _ = chargino_width_and_ctau(rad_dMp_1L(1100.0), 0.00035, pure_higgsino=True)
            bm5_ratio = ct_pure_1100 / ct
            print(f"      -> BM5 c*tau ratio vs pure-radiative 2-ch Dirac ({ct_pure_1100:.4f} cm): {bm5_ratio:.1f}x shorter")
            assert 3180.0 < bm5_ratio < 3195.0
        assert obs["rSI"] <= 1.0 and obs["rSD"] <= 1.0, f"Benchmark {name} failed DD limit!"

    elapsed = time.time() - t0
    print("\n" + "=" * 88)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 88)


if __name__ == "__main__":
    main()
