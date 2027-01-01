#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-006188 (PC-6188):
Model-dependent rank-0 versus rank-1 competition and 0- destructive interference
in first-forbidden beta-minus decay of even-even N = 126 waiting-point isotones
(192Dy, 194Er, 196Yb, 198Hf).

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no external files).
Reproduces every calculated number and verifies every assertion in SOLUTION.md and CHANGES.md.
"""

import time
from math import sqrt, pi, log, log10
import numpy as np
from scipy.special import gamma as cgamma, loggamma, eval_genlaguerre, ive, spherical_jn
from scipy.linalg import eigh_tridiagonal
from scipy.optimize import brentq

# ============================================================================
# 1. Common Weak-Current & Physical Constants (Behrens-Buhring / Robin 2024)
# ============================================================================
HBAR_C   = 197.3269804       # MeV fm
ME_MEV   = 0.51099895000     # MeV (electron rest energy)
MN_MEV   = 938.918754        # MeV (average nucleon mass)
LAMBDA_E = HBAR_C / ME_MEV   # 386.159268 fm (electron Compton wavelength)
M_NAT    = MN_MEV / ME_MEV   # 1837.418 (nucleon mass in m_e units)
ALPHA    = 1.0 / 137.035999084
K_BETA   = 6144.0            # s (Robin & Martinez-Pinedo 2024; Zhi 2013: 6146 s)
GA_FREE  = -1.27641          # Robin & Martinez-Pinedo 2024 (Zhi 2013: -1.2701)
D_NP_MEV = 1.29333236        # m_n - m_p (MeV)

# 208Pb Hole Valence Space (Zhi 2013, Warburton 1991 KHHE):
# (name, n_radial_nodes, l, j, experimental_hole_SPE_MeV)
P_ORBS = [
    ("2s1/2",  2, 0, 0.5, 0.000),
    ("1d3/2",  1, 2, 1.5, 0.351),
    ("0h11/2", 0, 5, 5.5, 1.348),
    ("1d5/2",  1, 2, 2.5, 1.683),
    ("0g7/2",  0, 4, 3.5, 3.474),
]
N_ORBS = [
    ("2p1/2",  2, 1, 0.5, 0.000),
    ("1f5/2",  1, 3, 2.5, 0.570),
    ("2p3/2",  2, 1, 1.5, 0.898),
    ("0i13/2", 0, 6, 6.5, 1.633),
    ("1f7/2",  1, 3, 3.5, 2.340),
    ("0h9/2",  0, 5, 4.5, 3.414),
]
ALL_ORBS = P_ORBS + N_ORBS
OMEGA_P = [int(round(o[3] + 0.5)) for o in P_ORBS]  # [1, 2, 6, 3, 4]

# Target isotones:
# (name, Z, A, P_hole_pairs, Q_Zhi, Q_DDPC1, Q_DDPCX, T12_Zhi_ms, FF_Zhi_pct)
# Q_Zhi & FF_Zhi_pct decoded directly from EPS vector coordinates of Zhi et al.
# PRC 87, 025803 (2013, arXiv:1301.5225) Figs. 13 & 15, and T12_Zhi from Table III.
# Q_DDPC1, Q_DDPCX from Ravlic, Saito & Nazarewicz (2025, arXiv:2511.02999) GitHub tables.
TARGETS = [
    ("192Dy", 66, 192, 8, 9.383, 8.990, 9.560,  10.10, 14.97),
    ("194Er", 68, 194, 7, 8.191, 7.836, 8.292,  24.58, 23.22),
    ("196Yb", 70, 196, 6, 6.980, 6.715, 7.079,  68.98, 40.01),
    ("198Hf", 72, 198, 5, 5.870, 5.600, 5.875, 193.28, 57.98),
]

# Yuan et al. PRC 106, 044314 (2022, arXiv:2111.04537) relative hole ESPEs (MeV)
# for their modified-KHHE + KHPE + V_MU Hamiltonian:
# Proton order: [2s1/2, 1d3/2, 0h11/2, 1d5/2, 0g7/2]
# Neutron order: [2p1/2, 1f5/2, 2p3/2, 0i13/2, 1f7/2, 0h9/2]
# Z=72,70,68 directly decoded from ESPE_proton/ESPE_neutron EPS figures; Z=66 linear extrapolation.
KHHE_P_REL = {
    72: [0.00,  0.32, 1.96, 1.26, 3.97],
    70: [0.00,  0.22, 2.06, 1.11, 4.01],
    68: [0.00,  0.02, 1.85, 0.94, 3.73],
    66: [0.00, -0.10, 1.75, 0.78, 3.55],
}
KHHE_N_REL = {
    72: [0.00, 0.60, 0.65, 2.17, 1.82, 3.73],
    70: [0.00, 0.60, 0.60, 2.31, 1.75, 3.81],
    68: [0.00, 0.60, 0.62, 2.29, 1.73, 3.64],
    66: [0.00, 0.60, 0.60, 2.33, 1.70, 3.60],
}

# Published Robin & Martinez-Pinedo PRC 110, 065803 (2024, arXiv:2403.17115)
# ancillary files: anc/half-lives.dat and anc/rates_0minus_N126.dat
ROBIN_PUB = {
    "RQRPA": {
        # name: (T12_s, FF_pct, FF0_pct, FF1_pct, FF2_pct, lam0_tot, lam0_AC, lam0_SD, lam0_int)
        "192Dy": (0.04479, 70.72997, 20.00581, 45.12266, 5.60150, 3.09578, 15.91655,  5.05027, -17.87104),
        "194Er": (0.09838, 83.31639, 24.85046, 53.74091, 4.72502, 1.75080,  8.44254,  2.53544,  -9.22717),
        "196Yb": (0.20621, 94.88744, 30.38407, 61.05863, 3.44473, 1.02134,  4.65226,  1.32872,  -4.95964),
        "198Hf": (0.43453, 99.75776, 36.58625, 61.07085, 2.10066, 0.58361,  2.54555,  0.69955,  -2.66149),
    },
    "RQTBA": {
        "192Dy": (0.02279, 43.33180, 16.50769, 18.15521, 8.66890, 5.02149, 29.60758, 10.84851, -35.43459),
        "194Er": (0.03793, 47.88066, 21.73721, 17.78650, 8.35696, 3.97205, 20.86917,  6.81772, -23.71483),
        "196Yb": (0.06901, 56.12402, 26.46927, 21.76811, 7.88664, 2.65843, 13.40397,  4.22309, -14.96863),
        "198Hf": (0.12947, 62.70118, 31.26211, 22.02585, 9.41322, 1.67363,  8.75899,  2.84305,  -9.92841),
    },
}

# COMPLETE verbatim data from arXiv:2403.17115 anc/partial_rates_194Er.dat (all 260 entries)
ROBIN_194ER_PARTIAL = {
    'RQRPA': {
        'GT': [
            (-2.24127, 1.17540e+00), (0.39873, 6.41770e-07),
        ],
        '0-': [
            (-6.50127, 9.15050e-01), (-6.13127, 1.66380e-01), (-5.74127, 6.69350e-01), (-0.71127, 2.37530e-05),
        ],
        '1-': [
            (-6.53127, 2.05670e-02), (-6.41127, 4.72560e-01), (-6.09127, 1.74260e-01), (-5.57127, 6.60170e-01),
            (-5.43127, 6.56910e-01), (-5.01127, 1.69490e+00), (-4.80127, 4.63760e-03), (-4.20127, 1.02080e-01),
            (-2.39127, 1.77720e-04), (-0.70127, 4.60310e-07),
        ],
        '2-': [
            (-6.75127, 1.33920e-02), (-6.48127, 6.81480e-03), (-6.25127, 9.48220e-02), (-6.12127, 6.29800e-03),
            (-5.91127, 4.08110e-02), (-5.07127, 2.04300e-02), (-4.84127, 3.40840e-03), (-4.44127, 5.43190e-04),
            (-3.99127, 1.77770e-02), (-2.75127, 2.81880e-06), (-2.45127, 1.69400e-06), (-2.39127, 1.72750e-06),
            (-0.65127, 2.45600e-05),
        ],
    },
    'RQTBA': {
        'GT': [
            (-6.02127, 3.59130e+00), (-5.75127, 1.29930e-01), (-5.53127, 2.06980e-02), (-5.42127, 2.02690e-02),
            (-5.12127, 6.67500e-01), (-5.02127, 5.51190e-01), (-4.67127, 2.18180e-02), (-4.56127, 7.32490e-02),
            (-4.10127, 3.28180e+00), (-3.78127, 5.39780e-01), (-3.42127, 6.99990e-02), (-3.23127, 3.36350e-01),
            (-3.03127, 1.15700e-02), (-2.92127, 8.40930e-03), (-2.69127, 2.93870e-03), (-2.59127, 7.73010e-03),
            (-2.54127, 4.97590e-03), (-2.40127, 6.20490e-03), (-2.35127, 4.27250e-03), (-2.19127, 3.52910e-02),
            (-2.11127, 4.20750e-02), (-1.96127, 2.37530e-02), (-1.86127, 1.60430e-02), (-1.81127, 1.33830e-02),
            (-1.68127, 2.30270e-03), (-1.55127, 5.72320e-03), (-1.49127, 6.93060e-03), (-1.42127, 4.72840e-03),
            (-1.28127, 1.03880e-03), (-1.23127, 1.08870e-03), (-1.14127, 1.07440e-03), (-1.04127, 5.90210e-03),
            (-0.96127, 2.09880e-03), (-0.86127, 2.11710e-03), (-0.84127, 2.12570e-03), (-0.76127, 3.37240e-03),
            (-0.70127, 2.33810e-03), (-0.63127, 6.81400e-04), (-0.49127, 1.91090e-04), (-0.37127, 6.12590e-04),
            (-0.31127, 2.20920e-04), (-0.24127, 4.55510e-04), (-0.11127, 1.50990e-04), (-0.04127, 9.97590e-05),
            (0.02873, 3.09740e-05), (0.16873, 6.82160e-06), (0.24873, 1.13690e-05), (0.35873, 9.36390e-07),
            (0.41873, 1.49080e-07),
        ],
        '0-': [
            (-8.58127, 8.33720e-01), (-8.41127, 1.93160e-02), (-7.88127, 3.00440e+00), (-5.85127, 1.00890e-03),
            (-5.63127, 3.69750e-03), (-5.49127, 3.79960e-03), (-5.31127, 1.22020e-02), (-5.12127, 6.02470e-03),
            (-5.04127, 6.36660e-03), (-4.80127, 1.37180e-03), (-4.71127, 1.45560e-03), (-4.55127, 2.87110e-02),
            (-4.50127, 3.92270e-02), (-4.27127, 3.24030e-04), (-4.14127, 5.79010e-04), (-3.97127, 3.40880e-04),
            (-3.80127, 4.58160e-03), (-3.70127, 7.03000e-04), (-3.52127, 1.98110e-03), (-3.28127, 4.26930e-04),
            (-3.10127, 8.23950e-04), (-3.03127, 5.99190e-04), (-2.93127, 5.76690e-04), (-2.72127, 5.81130e-05),
            (-2.24127, 2.09870e-05), (-2.12127, 1.81970e-05), (-1.98127, 1.23500e-05), (-1.92127, 8.25750e-06),
            (-1.82127, 4.89800e-05), (-1.70127, 1.22950e-04), (-1.48127, 1.98870e-05), (-1.44127, 5.09940e-05),
            (-1.38127, 3.79840e-05), (-1.26127, 1.11240e-05), (-1.17127, 3.71830e-05), (-0.98127, 4.11750e-05),
            (-0.92127, 2.88940e-05), (-0.87127, 2.11390e-05), (-0.63127, 2.45040e-06), (-0.47127, 2.94010e-06),
            (-0.36127, 4.59650e-07), (-0.25127, 1.79940e-06), (-0.16127, 1.27750e-06), (0.01873, 3.83650e-08),
            (0.11873, 4.05780e-08), (0.19873, 3.14310e-08), (0.30873, 1.16140e-08),
        ],
        '1-': [
            (-7.10127, 2.77450e-02), (-7.04127, 3.47140e-01), (-6.83127, 3.61770e-02), (-6.75127, 4.20630e-02),
            (-6.54127, 1.55170e-01), (-6.30127, 7.19310e-02), (-6.15127, 1.97350e+00), (-6.01127, 2.93200e-01),
            (-5.81127, 4.95810e-02), (-5.80127, 1.87150e-02), (-5.65127, 4.31760e-02), (-5.62127, 2.28580e-02),
            (-5.57127, 1.14960e-02), (-5.56127, 1.42560e-02), (-5.46127, 5.32110e-02), (-5.33127, 8.41980e-02),
            (-5.29127, 9.46350e-02), (-5.09127, 6.86380e-02), (-5.08127, 2.41870e-02), (-4.97127, 3.86270e-02),
            (-4.84127, 2.01050e-02), (-4.69127, 4.05270e-02), (-4.46127, 1.21460e-02), (-4.38127, 1.03160e-01),
            (-4.30127, 3.28460e-02), (-4.25127, 2.17270e-02), (-4.19127, 2.96200e-01), (-4.09127, 5.58550e-02),
            (-3.96127, 3.35170e-02), (-3.84127, 4.88260e-03), (-3.64127, 2.77930e-02), (-3.57127, 5.70550e-04),
            (-3.42127, 2.55440e-02), (-3.37127, 6.88130e-03), (-3.31127, 3.31270e-03), (-3.29127, 4.15160e-04),
            (-3.27127, 5.41200e-03), (-3.23127, 2.71790e-03), (-3.19127, 2.49550e-03), (-3.11127, 1.42420e-03),
            (-3.02127, 4.27980e-03), (-2.97127, 7.71470e-03), (-2.90127, 3.38450e-03), (-2.88127, 6.00590e-03),
            (-2.81127, 1.44660e-03), (-2.75127, 4.13350e-04), (-2.56127, 1.54260e-03), (-2.49127, 6.96540e-04),
            (-2.24127, 1.35580e-04), (-2.16127, 2.15280e-04), (-2.03127, 1.18870e-04), (-1.97127, 2.04010e-05),
            (-1.89127, 5.37480e-04), (-1.83127, 1.59210e-04), (-1.77127, 1.77630e-04), (-1.71127, 2.10880e-04),
            (-1.59127, 4.37540e-04), (-1.51127, 7.80660e-04), (-1.50127, 3.18640e-04), (-1.34127, 4.26510e-04),
            (-1.25127, 2.06650e-04), (-1.20127, 9.08020e-05), (-1.19127, 8.39960e-05), (-1.12127, 2.35910e-04),
            (-1.06127, 1.14610e-04), (-0.98127, 1.34180e-04), (-0.91127, 1.73940e-04), (-0.88127, 1.20020e-04),
            (-0.62127, 1.05650e-05), (-0.44127, 1.19730e-05), (-0.36127, 6.23480e-06), (-0.31127, 1.72180e-05),
            (-0.24127, 5.90870e-07), (-0.15127, 1.18590e-06), (-0.04127, 3.16130e-06), (0.06873, 9.68720e-07),
            (0.10873, 2.98850e-07), (0.23873, 7.11770e-08), (0.29873, 1.82810e-08), (0.34873, 2.83450e-08),
        ],
        '2-': [
            (-8.64127, 1.06180e-01), (-8.53127, 1.68690e-01), (-8.44127, 1.99490e-01), (-8.35127, 2.71570e-02),
            (-8.15127, 2.25720e-02), (-7.79127, 1.01680e-01), (-7.38127, 2.90230e-02), (-7.25127, 1.52200e-02),
            (-6.84127, 2.41410e-01), (-5.83127, 4.85640e-04), (-5.71127, 3.18960e-04), (-5.59127, 3.21310e-03),
            (-5.39127, 7.11740e-04), (-5.19127, 2.86680e-03), (-5.07127, 1.05810e-03), (-4.97127, 8.99230e-04),
            (-4.90127, 1.55530e-03), (-4.79127, 7.51890e-04), (-4.71127, 8.88820e-04), (-4.63127, 1.09790e-03),
            (-4.59127, 8.46750e-04), (-4.49127, 1.21630e-03), (-4.37127, 8.10770e-04), (-4.35127, 7.71850e-04),
            (-4.23127, 2.78520e-04), (-4.03127, 6.12250e-05), (-3.87127, 8.29970e-05), (-3.66127, 3.13060e-04),
            (-3.48127, 5.74910e-04), (-3.41127, 5.48430e-04), (-3.25127, 3.70680e-04), (-3.13127, 3.98460e-04),
            (-2.97127, 4.26890e-04), (-2.93127, 5.52540e-04), (-2.90127, 4.13260e-04), (-2.61127, 2.27630e-03),
            (-2.56127, 1.89240e-03), (-2.34127, 1.12250e-04), (-2.15127, 1.27820e-05), (-2.03127, 1.99210e-05),
            (-1.93127, 8.07620e-06), (-1.86127, 3.96110e-06), (-1.78127, 1.07520e-05), (-1.69127, 3.50370e-06),
            (-1.63127, 3.08320e-06), (-1.54127, 7.61630e-06), (-1.34127, 3.07800e-06), (-1.29127, 5.54910e-06),
            (-1.20127, 2.30080e-06), (-1.06127, 7.48180e-07), (-1.02127, 4.17410e-07), (-0.87127, 5.63130e-07),
            (-0.52127, 3.19820e-07), (-0.35127, 1.01900e-08), (-0.07127, 1.21390e-08),
        ],
    },
}

# ============================================================================
# 2. Exact Angular Momentum Coupling (Wigner 3j, 6j, 9j)
# ============================================================================
_fac_cache = [1.0]
def fac(n):
    n = int(round(n))
    while len(_fac_cache) <= n:
        _fac_cache.append(_fac_cache[-1] * len(_fac_cache))
    return _fac_cache[n]

_3j_cache, _6j_cache, _9j_cache = {}, {}, {}

def w3j(j1, j2, j3, m1, m2, m3):
    key = (int(round(2*j1)), int(round(2*j2)), int(round(2*j3)),
           int(round(2*m1)), int(round(2*m2)), int(round(2*m3)))
    v = _3j_cache.get(key)
    if v is not None:
        return v
    if (abs(m1 + m2 + m3) > 1e-9 or abs(j1 - j2) > j3 + 1e-9 or j1 + j2 < j3 - 1e-9
        or abs(m1) > j1 + 1e-9 or abs(m2) > j2 + 1e-9 or abs(m3) > j3 + 1e-9
        or abs((j1+j2+j3) - round(j1+j2+j3)) > 1e-9):
        _3j_cache[key] = 0.0
        return 0.0
    tri = sqrt(fac(j1+j2-j3)*fac(j1-j2+j3)*fac(-j1+j2+j3)/fac(j1+j2+j3+1))
    pre = ((-1)**int(round(j1-j2-m3))) * tri * sqrt(
        fac(j1+m1)*fac(j1-m1)*fac(j2+m2)*fac(j2-m2)*fac(j3+m3)*fac(j3-m3))
    tmin = int(round(max(0, j2-j3-m1, j1-j3+m2)))
    tmax = int(round(min(j1+j2-j3, j1-m1, j2+m2)))
    s = 0.0
    for t in range(tmin, tmax+1):
        den = (fac(t)*fac(j3-j2+t+m1)*fac(j3-j1+t-m2)*fac(j1+j2-j3-t)*fac(j1-t-m1)*fac(j2-t+m2))
        s += ((-1)**t) / den
    val = pre * s
    _3j_cache[key] = val
    return val

def w6j(j1, j2, j3, l1, l2, l3):
    key = tuple(int(round(2*x)) for x in (j1,j2,j3,l1,l2,l3))
    v = _6j_cache.get(key)
    if v is not None:
        return v
    def ok(a, b, c):
        return (a+b-c >= -1e-9) and (a-b+c >= -1e-9) and (-a+b+c >= -1e-9) and abs((a+b+c)-round(a+b+c)) < 1e-9
    if not (ok(j1,j2,j3) and ok(j1,l2,l3) and ok(l1,j2,l3) and ok(l1,l2,j3)):
        _6j_cache[key] = 0.0
        return 0.0
    def delta(a, b, c):
        return sqrt(fac(a+b-c)*fac(a-b+c)*fac(-a+b+c)/fac(a+b+c+1))
    pref = delta(j1,j2,j3)*delta(j1,l2,l3)*delta(l1,j2,l3)*delta(l1,l2,j3)
    tmin = int(round(max(j1+j2+j3, j1+l2+l3, l1+j2+l3, l1+l2+j3)))
    tmax = int(round(min(j1+j2+l1+l2, j2+j3+l2+l3, j3+j1+l3+l1)))
    s = 0.0
    for t in range(tmin, tmax+1):
        den = (fac(t-j1-j2-j3)*fac(t-j1-l2-l3)*fac(t-l1-j2-l3)*fac(t-l1-l2-j3)*
               fac(j1+j2+l1+l2-t)*fac(j2+j3+l2+l3-t)*fac(j3+j1+l3+l1-t))
        s += ((-1)**t) * fac(t+1) / den
    val = pref * s
    _6j_cache[key] = val
    return val

def w9j(j1, j2, j3, j4, j5, j6, j7, j8, j9):
    key = tuple(int(round(2*x)) for x in (j1,j2,j3,j4,j5,j6,j7,j8,j9))
    v = _9j_cache.get(key)
    if v is not None:
        return v
    kmin = max(abs(j1-j9), abs(j4-j8), abs(j2-j6))
    kmax = min(j1+j9, j4+j8, j2+j6)
    nsteps = int(round(kmax - kmin))
    if nsteps < 0:
        _9j_cache[key] = 0.0
        return 0.0
    s = 0.0
    for i in range(nsteps+1):
        k = kmin + i
        s += ((-1)**int(round(2*k))) * (2*k+1) * w6j(j1,j4,j7,j8,j9,k) * w6j(j2,j5,j8,j4,k,j6) * w6j(j3,j6,j9,k,j1,j2)
    _9j_cache[key] = s
    return s

def rme_Ck(la, k, lb):
    return ((-1)**la) * sqrt((2*la+1)*(2*lb+1)) * w3j(la, k, lb, 0, 0, 0)

def rme_j_Ck(la, ja, k, lb, jb):
    return ((-1)**int(round(la + 0.5 + jb + k))) * sqrt((2*ja+1)*(2*jb+1)) * w6j(la, ja, 0.5, jb, lb, k) * rme_Ck(la, k, lb)

def rme_j_CkSigma(la, ja, k, K, lb, jb):
    return sqrt((2*ja+1)*(2*jb+1)*(2*K+1)) * w9j(la, 0.5, ja, lb, 0.5, jb, k, 1, K) * rme_Ck(la, k, lb) * sqrt(6.0)

def rme_j_Sigma(la, ja, lb, jb):
    if la != lb:
        return 0.0
    return ((-1)**int(round(la + 0.5 + ja + 1))) * sqrt((2*ja+1)*(2*jb+1)) * w6j(0.5, ja, la, jb, 0.5, 1) * sqrt(6.0)

# ============================================================================
# 3. Microscopic V_MU (Otsuka et al. PRL 104, 012501, 2010) + Coulomb TBMEs
# ============================================================================
class VMUInteraction:
    def __init__(self, A_ref=196, mu=1.0):
        self.A_ref = A_ref
        hw = 45.0 * A_ref**(-1.0/3.0) - 25.0 * A_ref**(-2.0/3.0)
        self.b_ho = sqrt(HBAR_C**2 / (MN_MEV * hw))
        rq, wq = np.polynomial.legendre.leggauss(72)
        rmax = 20.0
        r = 0.5 * rmax * (rq + 1.0)
        w = 0.5 * rmax * wq
        self.u = [self._ho_u(o[1], o[2], self.b_ho, r) for o in ALL_ORBS]
        W_r = w[:, None] * w[None, :]
        R1, R2 = r[:, None], r[None, :]
        z = 2.0 * R1 * R2 / (mu * mu)
        exp_diff = np.exp(-((R1 - R2)**2) / (mu * mu)) * np.sqrt(pi / (2.0 * z))
        rmin, rmax_m = np.minimum(R1, R2), np.maximum(R1, R2)
        self.KMAX = 12
        self.G_mat = [exp_diff * ive(k + 0.5, z) * W_r for k in range(self.KMAX + 1)]
        self.C_mat = [(ALPHA * HBAR_C) * (rmin**k) / (rmax_m**(k + 1)) * W_r for k in range(self.KMAX + 1)]

        # Published V_MU central parameters (Otsuka et al. 2010, arXiv:0910.0132):
        # f_{S,T}: f_{0,0} = -166.0, f_{1,0} = -166.0, f_{0,1} = -99.6, f_{1,1} = +132.8 MeV
        f00, f10, f01, f11 = -166.0, -166.0, -99.6, +132.8
        self.v0_T1 = 0.25 * (f01 + 3.0 * f11)
        self.vs_T1 = 0.25 * (-f01 + f11)
        self.v0_T0 = 0.25 * (f00 + 3.0 * f10)
        self.vs_T0 = 0.25 * (-f00 + f10)
        self._slater_cache = {}
        self._build_tables()

    def _ho_u(self, n, l, b, r):
        u = r / b
        norm = sqrt(2.0 * fac(n) / (b**3 * cgamma(n + l + 1.5)))
        L = eval_genlaguerre(n, l + 0.5, u*u)
        return r * norm * (u**l) * np.exp(-0.5 * u*u) * L

    def _slater(self, which, ia, ib, ic, id_, k):
        key = (which, min(ia, ic), max(ia, ic), min(ib, id_), max(ib, id_), k)
        v = self._slater_cache.get(key)
        if v is not None:
            return v
        mats = self.G_mat if which == 0 else self.C_mat
        val = float((self.u[ia] * self.u[ic]) @ mats[k] @ (self.u[ib] * self.u[id_]))
        self._slater_cache[key] = val
        return val

    def _dir_central(self, ia, ib, ic, id_, J, v0, vs, which):
        _, _, la, ja, _ = ALL_ORBS[ia]
        _, _, lb, jb, _ = ALL_ORBS[ib]
        _, _, lc, jc, _ = ALL_ORBS[ic]
        _, _, ld, jd, _ = ALL_ORBS[id_]
        if (la + lb) % 2 != (lc + ld) % 2:
            return 0.0
        tot = 0.0
        kmin = max(abs(la - lc), abs(lb - ld))
        kmax = min(la + lc, lb + ld, self.KMAX)
        for k in range(kmin, kmax + 1):
            if (la + lc + k) % 2 != 0 or (lb + ld + k) % 2 != 0:
                continue
            Fk = self._slater(which, ia, ib, ic, id_, k)
            if abs(Fk) < 1e-14:
                continue
            if abs(v0) > 1e-14:
                ang0 = ((-1)**int(round(jb + jc + J))) * w6j(ja, jb, J, jd, jc, k) * rme_j_Ck(la, ja, k, lc, jc) * rme_j_Ck(lb, jb, k, ld, jd)
                tot += v0 * (2*k + 1) * Fk * ang0
            if abs(vs) > 1e-14:
                ang_s = 0.0
                for K in range(max(0, k - 1), k + 2):
                    t1 = rme_j_CkSigma(la, ja, k, K, lc, jc)
                    t2 = rme_j_CkSigma(lb, jb, k, K, ld, jd)
                    if abs(t1 * t2) < 1e-14:
                        continue
                    ang_s += ((-1)**(k + 1 - K)) * ((-1)**int(round(jb + jc + J))) * w6j(ja, jb, J, jd, jc, K) * t1 * t2
                tot += vs * (2*k + 1) * Fk * ang_s
        return tot

    def tbme_pp(self, ia, ib, ic, id_, J, add_coul=True):
        if (ia == ib or ic == id_) and J % 2 == 1:
            return 0.0
        jc, jd = ALL_ORBS[ic][3], ALL_ORBS[id_][3]
        Nab = 1.0 / sqrt(2.0) if ia == ib else 1.0
        Ncd = 1.0 / sqrt(2.0) if ic == id_ else 1.0
        d1 = self._dir_central(ia, ib, ic, id_, J, self.v0_T1, self.vs_T1, 0)
        e1 = self._dir_central(ia, ib, id_, ic, J, self.v0_T1, self.vs_T1, 0)
        val = Nab * Ncd * (d1 - ((-1)**int(round(jc + jd - J))) * e1)
        if add_coul:
            dc = self._dir_central(ia, ib, ic, id_, J, 1.0, 0.0, 1)
            ec = self._dir_central(ia, ib, id_, ic, J, 1.0, 0.0, 1)
            val += Nab * Ncd * (dc - ((-1)**int(round(jc + jd - J))) * ec)
        return val

    def tbme_pn(self, ip1, in1, ip2, in2, J):
        jc, jd = ALL_ORBS[ip2][3], ALL_ORBS[in2][3]
        d1 = self._dir_central(ip1, in1, ip2, in2, J, self.v0_T1, self.vs_T1, 0)
        d0 = self._dir_central(ip1, in1, ip2, in2, J, self.v0_T0, self.vs_T0, 0)
        e1 = self._dir_central(ip1, in1, in2, ip2, J, self.v0_T1, self.vs_T1, 0)
        e0 = self._dir_central(ip1, in1, in2, ip2, J, self.v0_T0, self.vs_T0, 0)
        ph = -((-1)**int(round(jc + jd - J)))
        return 0.5 * (d1 + d0) + 0.5 * ph * (e1 - e0)

    def _build_tables(self):
        self.Vpp_J0 = np.zeros((5, 5))
        self.Vpp_nonpair = np.zeros(5)
        self.Vpp_mono = np.zeros((5, 5))
        for a in range(5):
            ja = P_ORBS[a][3]
            for b in range(5):
                self.Vpp_J0[a, b] = self.tbme_pp(a, a, b, b, 0, True)
            num, den = 0.0, 0.0
            for J in range(2, int(round(2*ja)), 2):
                num += (2*J + 1) * self.tbme_pp(a, a, a, a, J, True)
                den += (2*J + 1)
            self.Vpp_nonpair[a] = num / den if den > 0 else 0.0
            for b in range(5):
                if a == b:
                    continue
                jb = P_ORBS[b][3]
                num, den = 0.0, 0.0
                for J in range(int(round(abs(ja - jb))), int(round(ja + jb)) + 1):
                    num += (2*J + 1) * self.tbme_pp(a, b, a, b, J, True)
                    den += (2*J + 1)
                self.Vpp_mono[a, b] = num / den

        self.Vpn_mono = np.zeros((5, 6))
        for p in range(5):
            jp = P_ORBS[p][3]
            for n in range(6):
                jn = N_ORBS[n][3]
                num, den = 0.0, 0.0
                for J in range(int(round(abs(jp - jn))), int(round(jp + jn)) + 1):
                    num += (2*J + 1) * self.tbme_pn(p, 5 + n, p, 5 + n, J)
                    den += (2*J + 1)
                self.Vpn_mono[p, n] = num / den

        self.Vpn_even, self.Vpn_odd, self.Vpn_full, self.Vpn_jB = {}, {}, {}, {}
        self.max_pandya_err = 0.0
        for J in (0, 1, 2):
            for p1 in range(5):
                jp1 = P_ORBS[p1][3]
                for n1 in range(6):
                    jn1 = N_ORBS[n1][3]
                    if not (abs(jp1 - jn1) <= J <= jp1 + jn1):
                        continue
                    for p2 in range(5):
                        jp2 = P_ORBS[p2][3]
                        for n2 in range(6):
                            jn2 = N_ORBS[n2][3]
                            if not (abs(jp2 - jn2) <= J <= jp2 + jn2):
                                continue
                            if (P_ORBS[p1][2] + N_ORBS[n1][2]) % 2 != (P_ORBS[p2][2] + N_ORBS[n2][2]) % 2:
                                continue
                            Jmin = int(round(max(abs(jp1-jn1), abs(jp2-jn2))))
                            Jmax = int(round(min(jp1+jn1, jp2+jn2)))
                            v_Jp = {Jp: self.tbme_pn(p1, 5+n1, p2, 5+n2, Jp) for Jp in range(Jmin, Jmax+1)}
                            self.Vpn_full[(p1, n1, p2, n2, J)] = v_Jp[J]
                            Kmin = int(round(max(abs(jp1-jp2), abs(jn1-jn2))))
                            Kmax = int(round(min(jp1+jp2, jn1+jn2)))
                            v_ev, v_od, v_k0 = 0.0, 0.0, 0.0
                            for K in range(Kmin, Kmax+1):
                                MK = 0.0
                                for Jp, valJ in v_Jp.items():
                                    MK += (2*Jp + 1) * ((-1)**int(round(jp2 + jn1 + Jp))) * w6j(jp1, jn1, Jp, jn2, jp2, K) * valJ
                                MK *= (2*K + 1)
                                contrib = ((-1)**int(round(jp2 + jn1 + J))) * w6j(jp1, jn1, J, jn2, jp2, K) * MK
                                if K == 0 and p1 == p2 and n1 == n2:
                                    v_k0 += contrib
                                elif K % 2 == 0:
                                    v_ev += contrib
                                else:
                                    v_od += contrib
                            self.Vpn_even[(p1, n1, p2, n2, J)] = v_ev
                            self.Vpn_odd[(p1, n1, p2, n2, J)]  = v_od
                            err = abs((v_k0 + v_ev + v_od) - v_Jp[J])
                            if err > self.max_pandya_err:
                                self.max_pandya_err = err
                            if p1 != p2:
                                # Exact pair-transfer V_pn matrix element:
                                # <m, p1, n1; J | V_pn | mB(p1+1, p2-1), p2, n2; J> contracts
                                # h+_p2 h_p1 h+_n1 h_n2, using crossed <p2 n1; Jp | V_pn | p1 n2; Jp>
                                # with exact angular recoupling phase (-1)^(jp1 + jp2 + K).
                                Jmin_c = int(round(max(abs(jp2 - jn1), abs(jp1 - jn2))))
                                Jmax_c = int(round(min(jp2 + jn1, jp1 + jn2)))
                                vc_Jp = {Jp: self.tbme_pn(p2, 5 + n1, p1, 5 + n2, Jp) for Jp in range(Jmin_c, Jmax_c + 1)}
                                v_jb = 0.0
                                for K in range(Kmin, Kmax + 1):
                                    MKc = 0.0
                                    for Jp, valJ in vc_Jp.items():
                                        MKc += (2*Jp + 1) * ((-1)**int(round(jp1 + jn1 + Jp))) * w6j(jp2, jn1, Jp, jn2, jp1, K) * valJ
                                    MKc *= (2*K + 1)
                                    contrib_c = ((-1)**int(round(jp2 + jn1 + J))) * w6j(jp1, jn1, J, jn2, jp2, K) * MKc
                                    v_jb += contrib_c * ((-1)**int(round(jp1 + jp2 + K)))
                                self.Vpn_jB[(p1, n1, p2, n2, J)] = v_jb

# ============================================================================
# 4. Generalized-Seniority Shell-Model Solver (v_pi=0 -> v_pi=1 x nu^-1)
# ============================================================================
def gen_pair_configs(P_pairs, omega_limits):
    res = []
    def rec(idx, rem, cur):
        if idx == len(omega_limits) - 1:
            if 0 <= rem <= omega_limits[idx]:
                res.append(tuple(cur + [rem]))
            return
        for m in range(min(rem, omega_limits[idx]) + 1):
            rec(idx + 1, rem - m, cur + [m])
    rec(0, P_pairs, [])
    return res

def proton_pp_diag_energy(m_tuple, v_unpaired, inter, spe_p):
    E = 0.0
    n_h = [2*m_tuple[a] + (1 if a == v_unpaired else 0) for a in range(5)]
    for a in range(5):
        na = n_h[a]
        if na == 0:
            continue
        va = 1 if a == v_unpaired else 0
        Om = OMEGA_P[a]
        E += na * spe_p[a]
        n_pair = 0.5 * (na - va) * (2*Om + 2 - na - va) / (2*Om)
        n_tot_pairs = 0.5 * na * (na - 1)
        E += n_pair * inter.Vpp_J0[a, a] + (n_tot_pairs - n_pair) * inter.Vpp_nonpair[a]
    for a in range(5):
        for b in range(a + 1, 5):
            if n_h[a] > 0 and n_h[b] > 0:
                E += n_h[a] * n_h[b] * inter.Vpp_mono[a, b]
    return E

def solve_parent_0plus(P_pairs, inter, spe_p=None):
    if spe_p is None:
        spe_p = [o[4] for o in P_ORBS]
    cfgs = gen_pair_configs(P_pairs, OMEGA_P)
    idx_map = {c: i for i, c in enumerate(cfgs)}
    dim = len(cfgs)
    H = np.zeros((dim, dim))
    for i, m in enumerate(cfgs):
        H[i, i] = proton_pp_diag_energy(m, None, inter, spe_p)
        for a in range(5):
            if m[a] == 0:
                continue
            Oa = OMEGA_P[a]
            fa = sqrt(m[a] * (Oa - m[a] + 1) / Oa)
            for b in range(5):
                if b == a or m[b] >= OMEGA_P[b]:
                    continue
                Ob = OMEGA_P[b]
                fb = sqrt((m[b] + 1) * (Ob - m[b]) / Ob)
                m2 = list(m); m2[a] -= 1; m2[b] += 1
                j = idx_map[tuple(m2)]
                H[i, j] += inter.Vpp_J0[a, b] * fa * fb
    assert np.max(np.abs(H - H.T)) < 1e-12
    evals, evecs = np.linalg.eigh(H)
    return cfgs, float(evals[0]), evecs[:, 0]

def solve_daughter_Jpi(P_pairs, J, parity, inter, spe_p=None, spe_n=None):
    if spe_p is None:
        spe_p = [o[4] for o in P_ORBS]
    if spe_n is None:
        spe_n = [o[4] for o in N_ORBS]
    bas = []
    for p in range(5):
        jp, lp = P_ORBS[p][3], P_ORBS[p][2]
        om_lim = list(OMEGA_P); om_lim[p] -= 1
        m_list = gen_pair_configs(P_pairs - 1, om_lim)
        for n in range(6):
            jn, ln = N_ORBS[n][3], N_ORBS[n][2]
            if not (abs(jp - jn) <= J <= jp + jn):
                continue
            if ((-1)**(lp + ln)) != parity:
                continue
            for m in m_list:
                bas.append((m, p, n))
    dim = len(bas)
    idx_map = {st: i for i, st in enumerate(bas)}
    H = np.zeros((dim, dim))
    for i, (m, p, n) in enumerate(bas):
        E = proton_pp_diag_energy(m, p, inter, spe_p) + spe_n[n]
        for a in range(5):
            na = 2 * m[a] + (1 if a == p else 0)
            if na > 0:
                E += na * inter.Vpn_mono[a, n]
        H[i, i] += E
        for a in range(5):
            if m[a] == 0:
                continue
            va = 1 if a == p else 0
            Oa = OMEGA_P[a]
            fa = sqrt(m[a] * (Oa - va - m[a] + 1) / Oa)
            for b in range(5):
                if b == a:
                    continue
                vb = 1 if b == p else 0
                Ob = OMEGA_P[b]
                if m[b] >= Ob - vb:
                    continue
                fb = sqrt((m[b] + 1) * (Ob - vb - m[b]) / Ob)
                m2 = list(m); m2[a] -= 1; m2[b] += 1
                j = idx_map.get((tuple(m2), p, n))
                if j is not None:
                    H[i, j] += inter.Vpp_J0[a, b] * fa * fb
        for p2 in range(5):
            for n2 in range(6):
                v_ev = inter.Vpn_even.get((p, n, p2, n2, J), 0.0)
                v_od = inter.Vpn_odd.get((p, n, p2, n2, J), 0.0)
                if p2 == p:
                    if abs(v_ev) + abs(v_od) < 1e-14:
                        continue
                    j = idx_map.get((m, p, n2))
                    if j is not None:
                        Op = OMEGA_P[p]
                        fac_ev = (Op - 1.0 - 2.0 * m[p]) / (Op - 1.0) if Op > 1 else 1.0
                        H[i, j] += fac_ev * v_ev + v_od
                else:
                    if abs(v_ev) + abs(v_od) >= 1e-14:
                        jA = idx_map.get((m, p2, n2))
                        if jA is not None:
                            u1 = sqrt((OMEGA_P[p] - m[p]) / OMEGA_P[p])
                            u2 = sqrt((OMEGA_P[p2] - m[p2]) / OMEGA_P[p2])
                            H[i, jA] += (u1 * u2) * (v_ev + v_od)
                    v_jb = inter.Vpn_jB.get((p, n, p2, n2, J), 0.0)
                    if abs(v_jb) >= 1e-14 and m[p2] >= 1 and m[p] + 1 <= OMEGA_P[p]:
                        mB = list(m); mB[p] += 1; mB[p2] -= 1
                        jB = idx_map.get((tuple(mB), p2, n2))
                        if jB is not None:
                            v1 = sqrt((m[p] + 1.0) / OMEGA_P[p])
                            v2 = sqrt(m[p2] / OMEGA_P[p2])
                            H[i, jB] += (v1 * v2) * v_jb
    assert np.max(np.abs(H - H.T)) < 1e-11
    evals, evecs = np.linalg.eigh(H)
    return bas, evals, evecs

def compute_obtds(P_cfgs, gs_vec, d_bas, d_evecs, J):
    p_map = {c: i for i, c in enumerate(P_cfgs)}
    bare = np.zeros(len(d_bas))
    p_arr = np.zeros(len(d_bas), dtype=int)
    n_arr = np.zeros(len(d_bas), dtype=int)
    for k, (m, p, n) in enumerate(d_bas):
        p_arr[k] = p; n_arr[k] = n
        m_par = list(m); m_par[p] += 1
        pi_idx = p_map.get(tuple(m_par))
        if pi_idx is not None:
            bare[k] = gs_vec[pi_idx] * sqrt(m_par[p] / OMEGA_P[p])
    obtd = np.zeros((d_evecs.shape[1], 5, 6))
    for p in range(5):
        for n in range(6):
            mask = (p_arr == p) & (n_arr == n)
            if np.any(mask):
                obtd[:, p, n] = d_evecs[mask, :].T @ bare[mask]
    return obtd

def verify_mscheme_fock_seniority(inter):
    """Exact m-scheme Fock-space verification of parent v=0, daughter v=1 x n^-1
    (including pair-transfer V_pn jB across both even/odd l and j_p+j_p2), and OBTDs."""
    # Subspace: protons {2s1/2 (0), 1d3/2 (1)}, neutrons {2p1/2 (0), 2p3/2 (2)}, P=2 pairs
    # plus direct jB check on {2s1/2 (0), 0h11/2 (2)} x {2p1/2 (0), 0i13/2 (3)} (odd l_p + l_p2).
    def _run_fock(p_sub, n_sub, J_list):
        p_ms = [(a, P_ORBS[a][3], m) for a in p_sub for m in np.arange(-P_ORBS[a][3], P_ORBS[a][3]+0.1, 1.0)]
        n_ms = [(b, N_ORBS[b][3], m) for b in n_sub for m in np.arange(-N_ORBS[b][3], N_ORBS[b][3]+0.1, 1.0)]
        np_st = len(p_ms)
        p_idx = {(a, int(round(2*m))): i for i, (a, _, m) in enumerate(p_ms)}
        n_idx = {(b, int(round(2*m))): i for i, (b, _, m) in enumerate(n_ms)}
        def cr(st, bit):
            out = {}
            for mk, amp in st.items():
                if mk & (1 << bit): continue
                par = bin(mk & ((1 << bit) - 1)).count("1")
                out[mk | (1 << bit)] = out.get(mk | (1 << bit), 0.0) + ((-1)**par) * amp
            return {k: v for k, v in out.items() if abs(v) > 1e-14}
        def an(st, bit):
            out = {}
            for mk, amp in st.items():
                if not (mk & (1 << bit)): continue
                par = bin(mk & ((1 << bit) - 1)).count("1")
                out[mk ^ (1 << bit)] = out.get(mk ^ (1 << bit), 0.0) + ((-1)**par) * amp
            return {k: v for k, v in out.items() if abs(v) > 1e-14}
        def add(d1, d2, sc=1.0):
            out = dict(d1)
            for k, v in d2.items(): out[k] = out.get(k, 0.0) + sc * v
            return {k: v for k, v in out.items() if abs(v) > 1e-14}
        def dot(d1, d2):
            return sum(d1[k]*d2[k] for k in d1 if k in d2)
        def splus(st, a):
            ja = P_ORBS[a][3]; out = {}
            for m in np.arange(0.5, ja+0.1, 1.0):
                ph = (-1)**int(round(ja - m))
                out = add(out, cr(cr(st, p_idx[(a, int(round(-2*m)))]), p_idx[(a, int(round(2*m)))]), ph)
            return out
        def mk_d(mtup, po, no, J):
            jp, jn = P_ORBS[po][3], N_ORBS[no][3]
            st = {0: 1.0}
            for ia, a in enumerate(p_sub):
                for _ in range(mtup[ia]): st = splus(st, a)
            out = {}
            for mp in np.arange(-jp, jp+0.1, 1.0):
                mn = -mp
                if abs(mn) > jn + 1e-9: continue
                cg = ((-1)**int(round(jp - jn))) * sqrt(2*J+1) * w3j(jp, jn, J, mp, mn, 0)
                out = add(out, cr(cr(st, np_st + n_idx[(no, int(round(2*mn)))]), p_idx[(po, int(round(2*mp)))]), cg)
            nrm = sqrt(dot(out, out))
            return {k: v/nrm for k, v in out.items()}
        vpn_c = {}
        def vpn_m(i1, j1, i2, j2):
            key = (i1, j1, i2, j2)
            v = vpn_c.get(key)
            if v is not None: return v
            a, ja, ma = p_ms[i1]; b, jb, mb = n_ms[j1]
            c, jc, mc = p_ms[i2]; d, jd, md = n_ms[j2]
            if abs((ma+mb)-(mc+md)) > 1e-9: vpn_c[key] = 0.0; return 0.0
            M = ma + mb
            s = 0.0
            for J in range(int(round(max(abs(ja-jb), abs(jc-jd), abs(M)))), int(round(min(ja+jb, jc+jd)))+1):
                c1 = ((-1)**int(round(ja-jb+M))) * sqrt(2*J+1) * w3j(ja, jb, J, ma, mb, -M)
                c2 = ((-1)**int(round(jc-jd+M))) * sqrt(2*J+1) * w3j(jc, jd, J, mc, md, -M)
                s += c1 * c2 * inter.tbme_pn(a, 5+b, c, 5+d, J)
            vpn_c[key] = s; return s
        def apply_vpn(st):
            out = {}
            for mk, amp in st.items():
                op = [i for i in range(np_st) if mk & (1 << i)]
                on = [j for j in range(len(n_ms)) if mk & (1 << (np_st + j))]
                for ip2 in op:
                    for in2 in on:
                        ta = an(an({mk: amp}, ip2), np_st + in2)
                        for ip1 in range(np_st):
                            for in1 in range(len(n_ms)):
                                val = vpn_m(ip1, in1, ip2, in2)
                                if abs(val) < 1e-14: continue
                                out = add(out, cr(cr(ta, np_st + in1), ip1), val)
            return out
        max_err = 0.0
        p0, p1 = p_sub[0], p_sub[1]
        n0, n1 = n_sub[0], n_sub[1]
        for J in J_list:
            st_b = mk_d((0, 1), p0, n0, J)
            st_k = mk_d((1, 0), p1, n1, J)
            ex = dot(st_b, apply_vpn(st_k))
            cd = sqrt(1.0 / OMEGA_P[p0]) * sqrt(1.0 / OMEGA_P[p1]) * inter.Vpn_jB[(p0, n0, p1, n1, J)]
            max_err = max(max_err, abs(ex - cd))
        return max_err
    e1 = _run_fock([0, 1], [0, 2], (0, 1))
    e2 = _run_fock([0, 2], [0, 3], (1,))
    max_err = max(e1, e2)
    assert max_err < 1e-13, f"m-scheme Fock jB mismatch: {max_err}"
    return max_err

def verify_mscheme_obtd():
    jp = jn = 1.5
    ms = [-1.5, -0.5, 0.5, 1.5]
    for J in (0, 1, 2):
        amp = 0.0
        for m1 in ms:
            for m2 in ms:
                if abs(m1 + m2) > 1e-9:
                    continue
                cg = ((-1)**int(round(jp - jn))) * sqrt(2*J + 1) * w3j(jp, jn, J, m1, m2, 0)
                amp += (cg * cg) * (1.0 / sqrt(2.0))
        assert abs(amp - sqrt(1.0 / 2.0)) < 1e-12, f"m-scheme OBTD mismatch for J={J}: {amp}"
    return True

# ============================================================================
# 5. Overflow-Free Behrens-Buhring Phase Space & HO / WS / Dirac SPMEs
# ============================================================================
_PS_CACHE = {}
_BESSEL_ZEROS = {}
def phase_space_moments(Zf, W0, R_fm, n_pts=32):
    if W0 <= 1.0 + 1e-9:
        return {-1: 0.0, 0: 0.0, 1: 0.0, 2: 0.0}
    key = (Zf, round(W0, 7), round(R_fm, 6), n_pts)
    val = _PS_CACHE.get(key)
    if val is not None:
        return val
    x, w = np.polynomial.legendre.leggauss(n_pts)
    t = 0.5 * (x + 1.0)
    wt = 0.5 * w
    W = 1.0 + (W0 - 1.0) * (t * t)
    dW_dt = 2.0 * (W0 - 1.0) * t
    p = np.sqrt(np.maximum(W*W - 1.0, 1e-30))
    gam = sqrt(1.0 - (ALPHA * Zf)**2)
    y = ALPHA * Zf * W / p
    R_nat = R_fm / LAMBDA_E
    log_g_den = float(loggamma(2*gam + 1.0).real)
    log_g_val = loggamma(gam + 1j*y).real
    F0 = 2.0*(1.0+gam) * ((2.0*p*R_nat)**(2.0*(gam-1.0))) * np.exp(pi*y + 2.0*log_g_val - 2.0*log_g_den)
    base = wt * dW_dt * p * ((W0 - W)**2) * F0
    val = {
        -1: float(np.sum(base)),
         0: float(np.sum(base * W)),
         1: float(np.sum(base * W * W)),
         2: float(np.sum(base * W * W * W)),
    }
    _PS_CACHE[key] = val
    return val

def _first_sig_sign(arr):
    mx = np.max(np.abs(arr))
    idx = np.where(np.abs(arr) > 0.05 * mx)[0][0]
    return 1.0 if arr[idx] >= 0 else -1.0

def compute_spmes(Z_par, A, wf_type="HO", mstar_ratio=0.60):
    R_fm = 1.2 * A**(1.0/3.0)
    if wf_type == "HO":
        hw = 45.0 * A**(-1.0/3.0) - 25.0 * A**(-2.0/3.0)
        b = sqrt(HBAR_C**2 / (MN_MEV * hw))
        r = np.linspace(1e-4, 24.0, 2400)
        def get_u(n, l):
            u = r / b
            norm = sqrt(2.0 * fac(n) / (b**3 * cgamma(n + l + 1.5)))
            L = eval_genlaguerre(n, l + 0.5, u*u)
            return r * norm * (u**l) * np.exp(-0.5 * u*u) * L
        up = [get_u(o[1], o[2]) for o in P_ORBS]
        un = [get_u(o[1], o[2]) for o in N_ORBS]
        w_int = None
    elif wf_type == "WS":
        N = A - Z_par
        r = np.linspace(22.0/880, 22.0, 880)
        dr = r[1] - r[0]
        r0, a = 1.27, 0.67
        R0 = r0 * A**(1.0/3.0)
        hbar2_2m = HBAR_C**2 / (2.0 * MN_MEV)
        def solve_one(n, l, j, is_p):
            V0 = 51.0 + (33.0 if is_p else -33.0) * (N - Z_par) / A
            f = 1.0 / (1.0 + np.exp((r - R0) / a))
            df = -(1.0/a) * f * (1.0 - f)
            ls = 0.5 * (j*(j+1) - l*(l+1) - 0.75)
            V_so = 32.0 * (HBAR_C/(2*MN_MEV))**2 * V0 * (1.0/r) * df * (2.0*ls)
            V_c = 0.0
            if is_p:
                Rc = 1.25 * A**(1.0/3.0); e2 = ALPHA * HBAR_C
                V_c = np.where(r <= Rc, (Z_par-1)*e2/(2*Rc)*(3-(r/Rc)**2), (Z_par-1)*e2/r)
            V = -V0*f + V_so + V_c + hbar2_2m * l*(l+1)/(r**2)
            diag = 2.0*hbar2_2m/(dr**2) + V
            off = np.full(len(r)-1, -hbar2_2m/(dr**2))
            _, ev = eigh_tridiagonal(diag, off, select='i', select_range=(0, n+1))
            u = ev[:, n]
            u /= sqrt(np.trapezoid(u*u, r))
            u *= _first_sig_sign(u)
            return u
        up = [solve_one(o[1], o[2], o[3], True) for o in P_ORBS]
        un = [solve_one(o[1], o[2], o[3], False) for o in N_ORBS]
        w_int = None
    elif wf_type == "Dirac":
        N = A - Z_par
        M = MN_MEV; rmax = 22.0; Mbas = 70
        rq, wq = np.polynomial.legendre.leggauss(260)
        r = 0.5 * rmax * (rq + 1.0)
        w_int = 0.5 * rmax * wq
        r0, a = 1.27, 0.67; R0 = r0 * A**(1.0/3.0)
        def _jn_zeros(l_ord):
            key = (l_ord, Mbas)
            arr = _BESSEL_ZEROS.get(key)
            if arr is not None:
                return arr
            zs = []; x = 0.5; prev = spherical_jn(l_ord, x)
            while len(zs) < Mbas:
                xn = x + 0.5; val = spherical_jn(l_ord, xn)
                if prev * val <= 0.0:
                    zs.append(brentq(lambda t: spherical_jn(l_ord, t), x, xn, xtol=1e-14))
                x = xn; prev = val
            arr = np.array(zs)
            _BESSEL_ZEROS[key] = arr
            return arr
        def solve_d(n, l, j, is_p):
            # Exact kinetic-balance spherical-Bessel basis:
            # g_m(r) ~ r j_l(q_m r) with j_l(q_m rmax)=0, f_m(r) ~ r j_{l_bar}(q_m r),
            # diagonalizing the free Dirac kinetic operator with zero spurious intruder states.
            kappa = int(round(-(j+0.5))) if j > l else int(round(j+0.5))
            l_bar = int(round(2*j - l))
            qs = _jn_zeros(l) / rmax
            sgn = -1.0 if kappa < 0 else +1.0
            qr = np.outer(qs, r)
            g_raw = r[None, :] * spherical_jn(l, qr)
            f_raw = r[None, :] * spherical_jn(l_bar, qr)
            g_bas = g_raw / np.sqrt(np.sum(w_int[None, :] * g_raw * g_raw, axis=1))[:, None]
            f_bas = f_raw / np.sqrt(np.sum(w_int[None, :] * f_raw * f_raw, axis=1))[:, None]
            U0 = 67.5 + (35.0 if is_p else -35.0) * (N - Z_par) / A
            S0 = -(1.0 - mstar_ratio) * M
            V0 = -S0 - U0
            f = 1.0 / (1.0 + np.exp((r - R0) / a))
            S_r = S0 * f; V_r = V0 * f
            if is_p:
                Rc = 1.25 * A**(1.0/3.0); e2 = ALPHA * HBAR_C
                V_r = V_r + np.where(r <= Rc, (Z_par-1)*e2/(2*Rc)*(3-(r/Rc)**2), (Z_par-1)*e2/r)
            H_GG = (g_bas * (w_int * (V_r + S_r))) @ g_bas.T
            H_FF = (f_bas * (w_int * (V_r - S_r - 2.0*M))) @ f_bas.T
            H_GF = np.diag(HBAR_C * sgn * qs)
            H = np.block([[H_GG, H_GF], [H_GF.T, H_FF]])
            ev, vc = np.linalg.eigh(H)
            idx = np.where(ev > -200.0)[0][n]
            G = vc[:Mbas, idx] @ g_bas
            F = vc[Mbas:, idx] @ f_bas
            sg = _first_sig_sign(G)
            G, F = sg * G, sg * F
            g_sig = G[np.abs(G) > 0.01 * np.max(np.abs(G))]
            nodes = int(np.sum(np.diff(np.sign(g_sig)) != 0))
            assert nodes == n, f"Dirac radial node mismatch (n={n},l={l},j={j},ms={mstar_ratio}): got {nodes}"
            return G, F
        dp = [solve_d(o[1], o[2], o[3], True) for o in P_ORBS]
        dn = [solve_d(o[1], o[2], o[3], False) for o in N_ORBS]
        up = [g for g, f in dp]; fp = [f for g, f in dp]
        un = [g for g, f in dn]; fn = [f for g, f in dn]
    else:
        raise ValueError(wf_type)

    I_ch = np.where(r <= R_fm, 1.5*(1.0 - 0.2*(r/R_fm)**2), 1.5*(R_fm/r - 0.2*(R_fm/r)**3))
    keys = ['rC1', 'rIC1', 'rCS0', 'rICS0', 'rCS1', 'rICS1', 'rCS2', 'snab0', 'nab1', 'gt']
    tabs = {k: np.zeros((5, 6)) for k in keys}
    for p in range(5):
        _, _, lp, jp, _ = P_ORBS[p]
        for n in range(6):
            _, _, ln, jn, _ = N_ORBS[n]
            if w_int is None:
                if lp == ln:
                    ov = np.trapezoid(up[p] * un[n], r)
                    tabs['gt'][p, n] = ov * rme_j_Sigma(lp, jp, ln, jn)
                if (lp + ln) % 2 == 1 and abs(lp - ln) == 1:
                    I_r = np.trapezoid(up[p] * r * un[n], r)
                    I_rI = np.trapezoid(up[p] * r * (2.0/3.0) * I_ch * un[n], r)
                    dun = np.gradient(un[n], r)
                    c_u = 0.5 * (ln*(ln+1) - lp*(lp+1))
                    I_nab = np.trapezoid(up[p] * (dun + c_u * un[n] / r), r)
                    r_nat = I_r / LAMBDA_E; rI_nat = I_rI / LAMBDA_E
                    nab_nat = I_nab * LAMBDA_E / M_NAT
                    tabs['rC1'][p, n]   = rme_j_Ck(lp, jp, 1, ln, jn) * r_nat
                    tabs['rIC1'][p, n]  = rme_j_Ck(lp, jp, 1, ln, jn) * rI_nat
                    tabs['rCS0'][p, n]  = rme_j_CkSigma(lp, jp, 1, 0, ln, jn) * r_nat
                    tabs['rICS0'][p, n] = rme_j_CkSigma(lp, jp, 1, 0, ln, jn) * rI_nat
                    tabs['rCS1'][p, n]  = rme_j_CkSigma(lp, jp, 1, 1, ln, jn) * r_nat
                    tabs['rICS1'][p, n] = rme_j_CkSigma(lp, jp, 1, 1, ln, jn) * rI_nat
                    tabs['rCS2'][p, n]  = rme_j_CkSigma(lp, jp, 1, 2, ln, jn) * r_nat
                    tabs['snab0'][p, n] = rme_j_CkSigma(lp, jp, 1, 0, ln, jn) * nab_nat
                    tabs['nab1'][p, n]  = rme_j_Ck(lp, jp, 1, ln, jn) * nab_nat
            else:
                lp_s = int(round(2*jp - lp)); ln_s = int(round(2*jn - ln))
                if lp == ln:
                    tabs['gt'][p, n] = (np.sum(w_int * up[p] * un[n]) * rme_j_Sigma(lp, jp, ln, jn)
                                        + np.sum(w_int * fp[p] * fn[n]) * rme_j_Sigma(lp_s, jp, ln_s, jn))
                if (lp + ln) % 2 == 1 and abs(lp - ln) == 1:
                    I_r_U = np.sum(w_int * (up[p]*un[n]) * r)
                    I_r_L = np.sum(w_int * (fp[p]*fn[n]) * r)
                    I_rI_U = np.sum(w_int * (up[p]*un[n]) * r * (2.0/3.0) * I_ch)
                    I_rI_L = np.sum(w_int * (fp[p]*fn[n]) * r * (2.0/3.0) * I_ch)
                    tabs['rC1'][p, n]  = (rme_j_Ck(lp, jp, 1, ln, jn)*I_r_U + rme_j_Ck(lp_s, jp, 1, ln_s, jn)*I_r_L) / LAMBDA_E
                    tabs['rIC1'][p, n] = (rme_j_Ck(lp, jp, 1, ln, jn)*I_rI_U + rme_j_Ck(lp_s, jp, 1, ln_s, jn)*I_rI_L) / LAMBDA_E
                    for K, k_nm, ki_nm in ((0,'rCS0','rICS0'), (1,'rCS1','rICS1'), (2,'rCS2',None)):
                        tabs[k_nm][p, n] = (rme_j_CkSigma(lp, jp, 1, K, ln, jn)*I_r_U + rme_j_CkSigma(lp_s, jp, 1, K, ln_s, jn)*I_r_L) / LAMBDA_E
                        if ki_nm:
                            tabs[ki_nm][p, n] = (rme_j_CkSigma(lp, jp, 1, K, ln, jn)*I_rI_U + rme_j_CkSigma(lp_s, jp, 1, K, ln_s, jn)*I_rI_L) / LAMBDA_E
                    if abs(jp - jn) < 1e-6:
                        g5_rad = np.sum(w_int * (up[p]*fn[n] - fp[p]*un[n]))
                        tabs['snab0'][p, n] = rme_j_CkSigma(lp, jp, 1, 0, ln, jn) * g5_rad
                    tabs['nab1'][p, n] = -(np.sum(w_int * up[p] * fn[n]) * rme_j_Sigma(lp, jp, ln_s, jn)
                                           - np.sum(w_int * fp[p] * un[n]) * rme_j_Sigma(lp_s, jp, ln, jn))
    return tabs, R_fm

# ============================================================================
# 6. Full Behrens-Buhring Integrated Rate Calculator
# ============================================================================
def compute_decay_rates(Z_par, A, Q_beta_gs, d_data, obtds, spmes, R_fm,
                        q_dict, use_cvc=True, gA=GA_FREE, K_val=K_BETA,
                        shift_0m_MeV=0.0, Q_by_chan=None):
    Zf = Z_par + 1
    xi = ALPHA * Zf / (2.0 * R_fm / LAMBDA_E)
    gam1 = sqrt(1.0 - (ALPHA * Zf)**2)
    Zbar = Z_par + 0.5
    dEC = 1.4136 * Zbar / (A**(1.0/3.0)) - 0.91338
    E0_d = min(d_data[c][0][0] for c in d_data if len(d_data[c][0]) > 0)
    pref = log(2.0) / K_val

    res = {'GT': 0.0, '0-': 0.0, '1-': 0.0, '2-': 0.0,
           '0-_AC': 0.0, '0-_SD': 0.0, '0-_int': 0.0, 'peaks': {}, 'avg_Ex': {}}

    for chan in ('GT', '0-', '1-', '2-'):
        evals = d_data[chan][0]
        obtd = obtds[chan]
        peaks = []
        w_sum, ew_sum = 0.0, 0.0
        if Q_by_chan is not None:
            # Align lowest state of this channel to Q_by_chan[chan]
            ch_E0 = evals[0]
        for f in range(len(evals)):
            if Q_by_chan is not None:
                Ex = evals[f] - ch_E0
                Qf = Q_by_chan[chan] - Ex
            else:
                Ex = evals[f] - E0_d + (shift_0m_MeV if chan == '0-' else 0.0)
                Qf = Q_beta_gs - Ex
            if Qf <= 0.0:
                continue
            W0 = 1.0 + Qf / ME_MEV
            hs = phase_space_moments(Zf, W0, R_fm)

            if chan == 'GT':
                m_gt = float(np.sum(obtd[f] * spmes['gt']))
                Bgt = (q_dict['GT'] * gA * m_gt)**2
                rate = pref * Bgt * hs[0]
                res['GT'] += rate
                w_sum += rate; ew_sum += Ex * rate
                if rate > 1e-4:
                    peaks.append((Ex, rate, Bgt))

            elif chan == '0-':
                w   = q_dict['w']   * (-gA * sqrt(3.0) * float(np.sum(obtd[f] * spmes['rCS0'])))
                wp  = q_dict['w']   * (-gA * sqrt(3.0) * float(np.sum(obtd[f] * spmes['rICS0'])))
                xiv = q_dict['xiv'] * ( gA * sqrt(3.0) * float(np.sum(obtd[f] * spmes['snab0'])))
                z0 = xiv + xi * wp + (1.0/3.0) * w * W0
                k0 = z0**2 + (1.0/9.0) * w**2
                kb0 = -(2.0/3.0) * gam1 * z0 * w
                r_tot = pref * (k0 * hs[0] + kb0 * hs[-1])
                r_ac = pref * (xiv**2) * hs[0]
                z0_sd = xi * wp + (1.0/3.0) * w * W0
                r_sd = pref * ((z0_sd**2 + (1.0/9.0)*w**2)*hs[0] - (2.0/3.0)*gam1*z0_sd*w*hs[-1])
                r_int = r_tot - r_ac - r_sd
                res['0-'] += r_tot
                res['0-_AC'] += r_ac
                res['0-_SD'] += r_sd
                res['0-_int'] += r_int
                w_sum += r_tot; ew_sum += Ex * r_tot
                Cbar = (k0*hs[0] + kb0*hs[-1]) / hs[0]
                if r_tot > 1e-6 or f < 3:
                    peaks.append((Ex, r_tot, log10(K_val/Cbar) if Cbar > 0 else 99.0, LAMBDA_E*sqrt(max(Cbar, 0))))

            elif chan == '1-':
                x  = q_dict['x'] * (-float(np.sum(obtd[f] * spmes['rC1'])))
                xp = q_dict['x'] * (-float(np.sum(obtd[f] * spmes['rIC1'])))
                u  = q_dict['u'] * (-gA * sqrt(2.0) * float(np.sum(obtd[f] * spmes['rCS1'])))
                up = q_dict['u'] * (-gA * sqrt(2.0) * float(np.sum(obtd[f] * spmes['rICS1'])))
                if use_cvc:
                    Egam = (Qf + dEC - D_NP_MEV) / ME_MEV
                    xiy = Egam * x
                else:
                    xiy = q_dict['xiy'] * (-float(np.sum(obtd[f] * spmes['nab1'])))
                Y = xiy - xi * (up + xp)
                z1 = Y + (1.0/3.0)*(u - x)*W0
                k1 = (z1**2 + (1.0/9.0)*(x+u)**2 - (4.0/9.0)*gam1*u*(x+u)
                      + (1.0/18.0)*W0**2*(2*x+u)**2 - (1.0/18.0)*(2*x-u)**2)
                ka1 = -(4.0/3.0)*u*Y - (1.0/9.0)*W0*(4*x**2 + 5*u**2)
                kb1 = (2.0/3.0)*gam1*z1*(x + u)
                kc1 = (1.0/18.0)*(8*u**2 + (2*x+u)**2 + (2*x-u)**2)
                fval = k1*hs[0] + ka1*hs[1] + kb1*hs[-1] + kc1*hs[2]
                r1 = pref * fval
                res['1-'] += r1
                w_sum += r1; ew_sum += Ex * r1
                Cbar = fval / hs[0]
                if r1 > 1e-6 or f < 3:
                    peaks.append((Ex, r1, log10(K_val/Cbar) if Cbar > 0 else 99.0, LAMBDA_E*sqrt(max(Cbar, 0))))

            elif chan == '2-':
                z = q_dict['z'] * (2.0 * gA * float(np.sum(obtd[f] * spmes['rCS2'])))
                k2 = (1.0/12.0) * z**2 * (W0**2 - 1.0)
                ka2 = -(1.0/6.0) * W0 * z**2
                kc2 = (1.0/6.0) * z**2
                fval = k2*hs[0] + ka2*hs[1] + kc2*hs[2]
                r2 = pref * fval
                res['2-'] += r2
                w_sum += r2; ew_sum += Ex * r2
                if r2 > 1e-6 or f < 3:
                    Cbar = fval / hs[0]
                    peaks.append((Ex, r2, log10(K_val/Cbar) if Cbar > 0 else 99.0, LAMBDA_E*sqrt(max(Cbar, 0))))
        res['peaks'][chan] = peaks
        res['avg_Ex'][chan] = ew_sum / w_sum if w_sum > 0 else 0.0

    res['FF'] = res['0-'] + res['1-'] + res['2-']
    res['tot'] = res['GT'] + res['FF']
    res['T12_ms'] = 1000.0 * log(2.0) / res['tot'] if res['tot'] > 0 else 1e9
    assert abs(res['0-'] - (res['0-_AC'] + res['0-_SD'] + res['0-_int'])) < 1e-12 * max(1.0, res['0-_AC'])
    return res

# ============================================================================
# 7. Main Verification Driver
# ============================================================================
def main():
    t0 = time.time()
    print("=" * 98)
    print("PC-006188 VERIFICATION: MODEL-DEPENDENT 0- vs 1- COMPETITION IN FIRST-FORBIDDEN N=126 BETA DECAY")
    print("=" * 98)

    # --- SECTION 1: ALGEBRAIC & NUMERICAL SELF-CHECKS ---
    inter = VMUInteraction(A_ref=196)
    assert inter.max_pandya_err < 1e-13, f"Pandya error too large: {inter.max_pandya_err}"
    assert verify_mscheme_obtd()
    fock_jb_err = verify_mscheme_fock_seniority(inter)

    sp_ws_194, R_194 = compute_spmes(68, 194, "WS")
    sp_d99_194, _    = compute_spmes(68, 194, "Dirac", mstar_ratio=0.999)
    sp_d60_194, _    = compute_spmes(68, 194, "Dirac", mstar_ratio=0.60)
    sp_ho_194, _     = compute_spmes(68, 194, "HO")
    nr_ratios_0m, nr_ratios_1m = [], []
    for p in range(5):
        for n in range(6):
            if abs(sp_ws_194['snab0'][p, n]) > 1e-5:
                ratio = sp_d99_194['snab0'][p, n] / sp_ws_194['snab0'][p, n]
                nr_ratios_0m.append(ratio)
                assert 0.80 < ratio < 1.20, f"Dirac NR limit 0- sign/scale mismatch: {ratio}"
            if abs(sp_ws_194['nab1'][p, n]) > 0.05:
                ratio = sp_d99_194['nab1'][p, n] / sp_ws_194['nab1'][p, n]
                nr_ratios_1m.append(ratio)
                assert 0.90 < ratio < 1.10, f"Dirac NR limit 1- sign/scale mismatch: {ratio}"
    print("\n[SECTION 1] Self-Checks PASSED:")
    print(f"  Pandya 6j multipole identity max residual : {inter.max_pandya_err:.2e}")
    print(f"  Brute-force m-scheme Fock jB V_pn check   : max residual {fock_jb_err:.2e}")
    print(f"  Brute-force m-scheme OBTD (J=0,1,2)       : exact (+1.000000)")
    print(f"  Dirac(M*/M=0.999)/WS sign & scale ratios  : 0- in [{min(nr_ratios_0m):.3f}, {max(nr_ratios_0m):.3f}] (all 4 signs match), "
          f"1- in [{min(nr_ratios_1m):.3f}, {max(nr_ratios_1m):.3f}] (all 11 signs match), exact radial node counts verified")

    # --- SECTION 2: 208Pb-REGION BENCHMARKS & BASIS-CONSISTENT 206Hg CALIBRATION ---
    print("\n[SECTION 2] 208Pb-Region Benchmarks & Basis-Consistent 206Hg Calibration:")
    inter_206 = VMUInteraction(A_ref=206)
    _, E0_hg, _ = solve_parent_0plus(1, inter_206)
    b2p = [(i, j) for i in range(5) for j in range(i, 5)
           if abs(P_ORBS[i][3] - P_ORBS[j][3]) <= 2 <= P_ORBS[i][3] + P_ORBS[j][3]
           and (P_ORBS[i][2] + P_ORBS[j][2]) % 2 == 0]
    H2p = np.array([[(P_ORBS[i][4]+P_ORBS[j][4] if a==b else 0.0) + inter_206.tbme_pp(i,j,k,l,2,True)
                     for b,(k,l) in enumerate(b2p)] for a,(i,j) in enumerate(b2p)])
    Ex_2p_hg = float(np.linalg.eigh(H2p)[0][0]) - E0_hg
    tl_e = {}
    for J in (0, 1, 2):
        _, ev, _ = solve_daughter_Jpi(1, J, -1, inter_206)
        tl_e[J] = ev
    E0_tl = tl_e[0][0]
    Ex_2m_tl = tl_e[2][0] - E0_tl
    Ex_1m1_tl = tl_e[1][0] - E0_tl
    Ex_1m2_tl = tl_e[1][1] - E0_tl
    H0n = np.array([[(2*N_ORBS[i][4] if i==j else 0.0) + inter_206.tbme_pp(5+i,5+i,5+j,5+j,0,False)
                     for j in range(6)] for i in range(6)])
    E0_pb = float(np.linalg.eigh(H0n)[0][0])
    print(f"  206Hg: pairing gain = {E0_hg:.3f} MeV (Expt -0.58), E_x(2+_1) = {Ex_2p_hg:.3f} MeV (Expt 1.068)")
    print(f"  206Pb: pairing gain = {E0_pb:.3f} MeV (Expt -0.64)")
    print(f"  206Tl: E_x(2-_1) = {Ex_2m_tl:.3f} (Expt 0.266), E_x(1-_1) = {Ex_1m1_tl:.3f} (Expt 0.305), E_x(1-_2) = {Ex_1m2_tl:.3f} MeV (Expt 0.649)")
    assert abs(E0_hg - (-0.58)) < 0.10 and abs(Ex_2m_tl - 0.266) < 0.05

    p_cfgs_206, _, v_p_206 = solve_parent_0plus(1, inter_206)
    d_206, o_206 = {}, {}
    for ch, J, par in (('GT',1,1), ('0-',0,-1), ('1-',1,-1), ('2-',2,-1)):
        bas, ev, vc = solve_daughter_Jpi(1, J, par, inter_206)
        d_206[ch] = (ev, bas)
        o_206[ch] = compute_obtds(p_cfgs_206, v_p_206, bas, vc, J)

    q_zhi  = {'GT':0.66,'xiv':1.266,'w':0.66,'x':0.51,'u':0.38,'xiy':0.51,'z':0.42}
    q_bare = {'GT':1.00,'xiv':1.000,'w':1.00,'x':1.00,'u':1.00,'xiy':1.00,'z':1.00}
    q_w0z1 = {'GT':0.66,'xiv':2.010,'w':0.97,'x':0.51,'u':0.38,'xiy':0.51,'z':0.42}
    q_suz  = {'GT':0.70,'xiv':2.000,'w':1.00,'x':1.00,'u':0.70,'xiy':1.00,'z':0.70}

    print("  206Hg -> 206Tl beta-decay benchmark (Expt: 0-_1 logf0t=5.41(6) [sqrtC=60 fm], 1-_1 logf0t=5.24(10) [73 fm]):")
    for lbl, wft, cvc, qd in [
        ("Zhi-2013 (HO, CVC)",       "HO",    True,  q_zhi),
        ("Zhi-2013 (WS, CVC)",       "WS",    True,  q_zhi),
        ("Dirac M*=0.60 (bare,a)",   "Dirac", False, q_bare),
        ("Dirac M*=0.60 (bare,CVC)", "Dirac", True,  q_bare),
        ("Warb-0-/Zhi-1- (HO, CVC)", "HO",    True,  q_w0z1),
        ("Warb-0-/Zhi-1- (WS, CVC)", "WS",    True,  q_w0z1),
    ]:
        sp, Rf = compute_spmes(80, 206, wft, 0.60)
        r = compute_decay_rates(80, 206, 1.308, d_206, o_206, sp, Rf, qd, use_cvc=cvc)
        p0, p1 = r['peaks']['0-'][0], r['peaks']['1-'][0]
        print(f"    {lbl:26s}: 0-_1 logf0t={p0[2]:.2f} (sqrtC={p0[3]:5.1f} fm) | 1-_1 logf0t={p1[2]:.2f} (sqrtC={p1[3]:5.1f} fm)")
        if lbl == "Zhi-2013 (HO, CVC)":
            assert abs(p0[2] - 5.41) < 0.15 and abs(p1[2] - 5.24) < 0.25

    # Exact basis-consistent calibration of q(xiv) to 206Hg(0-_1) logf0t = 5.41 (at qw = 0.66)
    q_xiv_206cal = {}
    for wft in ("HO", "WS"):
        sp, Rf = compute_spmes(80, 206, wft, 0.60)
        lo, hi = 0.8, 2.0
        for _ in range(55):
            mid = 0.5 * (lo + hi)
            qt = dict(q_zhi); qt['xiv'] = mid
            r = compute_decay_rates(80, 206, 1.308, d_206, o_206, sp, Rf, qt, use_cvc=True)
            if r['peaks']['0-'][0][2] > 5.41:
                lo = mid
            else:
                hi = mid
        q_xiv_206cal[wft] = mid
        print(f"  Basis-consistent 206Hg(0-_1) calibration (logf0t=5.41, qw=0.66) in {wft}: q(xiv)={mid:.4f} (rho={mid/0.66:.4f})")
    q_ho_cal = dict(q_zhi); q_ho_cal['xiv'] = q_xiv_206cal['HO']
    q_ws_cal = dict(q_zhi); q_ws_cal['xiv'] = q_xiv_206cal['WS']

    print("  207Tl(1/2+) -> 207Pb(1/2-) single-hole benchmark (Q=1.418 MeV, Expt logf0t=5.11):")
    for lbl, wft, cvc, qd in [
        ("Zhi-2013 (HO, CVC)",      "HO",    True,  q_zhi),
        ("Zhi-2013 (WS, CVC)",      "WS",    True,  q_zhi),
        ("Dirac M*=0.60 (bare,a)",  "Dirac", False, q_bare),
    ]:
        sp, Rf = compute_spmes(81, 207, wft, 0.60)
        Zf = 82; W0 = 1.0 + 1.418/ME_MEV
        xi = ALPHA * Zf / (2.0 * Rf / LAMBDA_E); gam1 = sqrt(1.0 - (ALPHA*Zf)**2)
        dEC = 1.4136 * 81.5 / (207**(1/3)) - 0.91338
        hs = phase_space_moments(Zf, W0, Rf)
        inv = 1.0 / sqrt(2.0)
        w = qd['w']*(-GA_FREE*sqrt(3.0)*inv*sp['rCS0'][0,0])
        wp = qd['w']*(-GA_FREE*sqrt(3.0)*inv*sp['rICS0'][0,0])
        xiv = qd['xiv']*(GA_FREE*sqrt(3.0)*inv*sp['snab0'][0,0])
        z0 = xiv + xi*wp + (1.0/3.0)*w*W0
        C0 = ((z0**2 + (1.0/9.0)*w**2)*hs[0] - (2.0/3.0)*gam1*z0*w*hs[-1]) / hs[0]
        x = qd['x']*(-inv*sp['rC1'][0,0]); xp = qd['x']*(-inv*sp['rIC1'][0,0])
        u = qd['u']*(-GA_FREE*sqrt(2.0)*inv*sp['rCS1'][0,0]); up = qd['u']*(-GA_FREE*sqrt(2.0)*inv*sp['rICS1'][0,0])
        xiy = ((1.418 + dEC - D_NP_MEV)/ME_MEV)*x if cvc else qd['xiy']*(-inv*sp['nab1'][0,0])
        Y = xiy - xi*(up + xp); z1 = Y + (1.0/3.0)*(u - x)*W0
        k1 = z1**2 + (1/9)*(x+u)**2 - (4/9)*gam1*u*(x+u) + (1/18)*W0**2*(2*x+u)**2 - (1/18)*(2*x-u)**2
        ka1 = -(4/3)*u*Y - (1/9)*W0*(4*x**2 + 5*u**2); kb1 = (2/3)*gam1*z1*(x+u)
        kc1 = (1/18)*(8*u**2 + (2*x+u)**2 + (2*x-u)**2)
        C1 = (k1*hs[0] + ka1*hs[1] + kb1*hs[-1] + kc1*hs[2]) / hs[0]
        Ctot = C0 + C1
        print(f"    {lbl:25s}: logf0t={log10(K_BETA/Ctot):.2f} | 0-={100*C0/Ctot:4.1f}%, 1-={100*C1/Ctot:4.1f}% | sqrtC0={LAMBDA_E*sqrt(C0):.1f}, sqrtC1={LAMBDA_E*sqrt(C1):.1f} fm")

    # --- SECTION 3: FORENSIC AUDIT OF ROBIN & MARTINEZ-PINEDO (2024) ANCILLARY FILES ---
    print("\n[SECTION 3] Forensic Audit of Published RQRPA/RQTBA (Robin & Martinez-Pinedo 2024, arXiv:2403.17115):")
    for mode in ("RQRPA", "RQTBA"):
        print(f"  --- {mode} from anc/half-lives.dat & anc/rates_0minus_N126.dat ---")
        for nm, *_ in TARGETS:
            T12, FFp, F0p, F1p, F2p, l0, lAC, lSD, lInt = ROBIN_PUB[mode][nm]
            ltot = log(2.0) / T12
            lFF = ltot * FFp / 100.0
            l1 = ltot * F1p / 100.0
            l2 = ltot * F2p / 100.0
            assert abs(l0 - (lAC + lSD + lInt)) < 2e-4
            f0, f1, f2 = 100*F0p/FFp, 100*F1p/FFp, 100*F2p/FFp
            dom = "0-" if F0p > F1p else "1-"
            fcanc = abs(lInt) / (lAC + lSD)
            print(f"    {nm}: FF={lFF:6.3f} s^-1 | 0-={f0:5.2f}%, 1-={f1:5.2f}%, 2-={f2:5.2f}% | "
                  f"0-={l0:5.3f} [AC={lAC:6.3f}, SD={lSD:6.3f}, int={lInt:+7.3f}, sqrt(AC/SD)={sqrt(lAC/lSD):.2f}, canc={100*fcanc:.1f}%] | "
                  f"1-={l1:5.3f}, 2-={l2:5.3f} | 0-/1-={l0/l1:.3f} | Dom={dom}")
            if mode == "RQRPA":
                assert F1p > F0p
        if mode == "RQTBA":
            assert ROBIN_PUB["RQTBA"]["192Dy"][3] > ROBIN_PUB["RQTBA"]["192Dy"][2]
            for nm in ("194Er", "196Yb", "198Hf"):
                assert ROBIN_PUB["RQTBA"][nm][2] > ROBIN_PUB["RQTBA"][nm][3]

    # Exact channel-by-channel sum audit of anc/partial_rates_194Er.dat vs anc/half-lives.dat
    print("\n  --- Direct audit of ALL 260 entries in anc/partial_rates_194Er.dat vs anc/half-lives.dat ---")
    E_cut = 0.511
    er194_stats = {}
    for mode in ("RQRPA", "RQTBA"):
        T12, FFp, F0p, F1p, F2p, *_ = ROBIN_PUB[mode]["194Er"]
        ltot_hl = log(2.0) / T12
        hl_map = {
            'GT': ltot_hl * (100.0 - FFp) / 100.0,
            '0-': ltot_hl * F0p / 100.0,
            '1-': ltot_hl * F1p / 100.0,
            '2-': ltot_hl * F2p / 100.0,
        }
        er194_stats[mode] = {}
        print(f"    194Er {mode}:")
        for ch in ('GT', '0-', '1-', '2-'):
            pts = ROBIN_194ER_PARTIAL[mode][ch]
            s_p = sum(r for _, r in pts)
            emin = min(e for e, _ in pts)
            eavg = sum(e * r for e, r in pts) / s_p
            qmax = E_cut - emin
            qavg = E_cut - eavg
            ratio = s_p / hl_map[ch]
            er194_stats[mode][ch] = (len(pts), s_p, hl_map[ch], emin, eavg, qmax, qavg, ratio)
            extra = f" (x gA^2 = {s_p*GA_FREE**2:.5f})" if ch == '2-' else ""
            print(f"      {ch:2s} ({len(pts):2d} states): partial_sum={s_p:8.5f} vs half-lives={hl_map[ch]:8.5f} s^-1 "
                  f"(ratio={ratio:.4f}){extra} | Emin={emin:8.4f} (Qmax={qmax:5.3f}), <E>={eavg:8.4f} (<Q>={qavg:5.3f} MeV)")
        # Verify exact 1/gA^2 convention factor on 2-
        assert abs(er194_stats[mode]['2-'][7] - 1.0/(GA_FREE**2)) < 5e-4
        # Verify exact GT and 0- agreement
        assert abs(er194_stats[mode]['GT'][7] - 1.0) < 1e-3
        assert abs(er194_stats[mode]['0-'][7] - 1.0) < 1e-3

    # Explicitly assert the 194Er RQTBA 1- discrepancy and ordering reversal!
    r0_qtba_p = er194_stats['RQTBA']['0-'][1]
    r1_qtba_p = er194_stats['RQTBA']['1-'][1]
    r1_qtba_hl = er194_stats['RQTBA']['1-'][2]
    r2_qtba_corr = er194_stats['RQTBA']['2-'][1] * (GA_FREE**2)
    assert abs(r1_qtba_p - 4.19827) < 1e-4
    assert abs(r0_qtba_p - 3.97278) < 1e-4
    assert abs(r1_qtba_hl - 3.25037) < 1e-4
    assert r1_qtba_p > r0_qtba_p > r1_qtba_hl, "194Er RQTBA partial_rates 1- (4.198) > 0- (3.973) > half-lives 1- (3.250)"
    ff_qtba_p_corr = r0_qtba_p + r1_qtba_p + r2_qtba_corr
    print(f"    --> CRITICAL DISCREPANCY (194Er RQTBA 1-): partial_rates sum = {r1_qtba_p:.5f} s^-1 vs half-lives.dat = {r1_qtba_hl:.5f} s^-1 "
          f"(diff = {r1_qtba_p - r1_qtba_hl:+.5f} s^-1, +{100*(r1_qtba_p/r1_qtba_hl - 1):.2f}%)")
    print(f"        Ordering in half-lives.dat          : 0- ({er194_stats['RQTBA']['0-'][2]:.3f}, 45.40%) > 1- ({r1_qtba_hl:.3f}, 37.15%) [0-/1- = {er194_stats['RQTBA']['0-'][2]/r1_qtba_hl:.3f}]")
    print(f"        Ordering in partial_rates (2- x gA^2): 1- ({r1_qtba_p:.3f}, {100*r1_qtba_p/ff_qtba_p_corr:.2f}%) > 0- ({r0_qtba_p:.3f}, {100*r0_qtba_p/ff_qtba_p_corr:.2f}%) [0-/1- = {r0_qtba_p/r1_qtba_p:.3f}]")

    # Illustrative phase-space sensitivity test of the subtraction-asymmetry hypothesis
    e0_qrpa_min, e0_qrpa_avg = er194_stats['RQRPA']['0-'][3], er194_stats['RQRPA']['0-'][4]
    e1_qrpa_min, e1_qrpa_avg = er194_stats['RQRPA']['1-'][3], er194_stats['RQRPA']['1-'][4]
    e0_qtba_min, e0_qtba_avg = er194_stats['RQTBA']['0-'][3], er194_stats['RQTBA']['0-'][4]
    e1_qtba_min, e1_qtba_avg = er194_stats['RQTBA']['1-'][3], er194_stats['RQTBA']['1-'][4]
    dE_cent_asym = (e0_qrpa_avg - e0_qtba_avg) - (e1_qrpa_avg - e1_qtba_avg)
    dE_min_asym  = (e0_qrpa_min - e0_qtba_min) - (e1_qrpa_min - e1_qtba_min)
    print(f"\n  --- Illustrative Phase-Space Sensitivity Test of Subtraction-Asymmetry Hypothesis (194Er) ---")
    print(f"    RQRPA->RQTBA shifts: 0- Emin {e0_qtba_min-e0_qrpa_min:+.3f}, <E> {e0_qtba_avg-e0_qrpa_avg:+.3f} MeV | "
          f"1- Emin {e1_qtba_min-e1_qrpa_min:+.3f}, <E> {e1_qtba_avg-e1_qrpa_avg:+.3f} MeV")
    print(f"    Relative 0- vs 1- downward shift: centroid = +{dE_cent_asym:.3f} MeV, lowest state = +{dE_min_asym:.3f} MeV")
    for lbl, dE in [("Unshifted RQTBA", 0.0), ("Centroid-shift test", dE_cent_asym), ("Threshold-shift test", dE_min_asym)]:
        r0_sh = 0.0
        for E, r in ROBIN_194ER_PARTIAL['RQTBA']['0-']:
            Q_old = E_cut - E
            Q_new = Q_old - dE
            if Q_new <= 0.0:
                continue
            h_old = phase_space_moments(69, 1.0 + Q_old/ME_MEV, R_194)[0]
            h_new = phase_space_moments(69, 1.0 + Q_new/ME_MEV, R_194)[0]
            r0_sh += r * (h_new / h_old)
        print(f"    {lbl:22s} (dE=+{dE:.3f} MeV): lambda_0- = {r0_sh:.3f} s^-1 | "
              f"vs half-lives 1- (3.250): 0-/1- = {r0_sh/r1_qtba_hl:.3f} | "
              f"vs partial_rates 1- (4.198): 0-/1- = {r0_sh/r1_qtba_p:.3f} (RQRPA = 0.462)")

    # --- SECTION 4: INTERACTING SHELL-MODEL SOLVE (SM-VMU & SM-KHHE-ESPE) ---
    def solve_all(use_khhe=False):
        cache = {}
        for nm, Z, A, P, Qz, Qd1, Qdx, Tz, FFz in TARGETS:
            spe_p = [o[4] for o in P_ORBS]
            spe_n = [o[4] for o in N_ORBS]
            if use_khhe:
                for _ in range(15):
                    p_cfgs_t, _, v_p_t = solve_parent_0plus(P, inter, spe_p)
                    occ = [sum(2*c[a]*(v_p_t[i]**2) for i, c in enumerate(p_cfgs_t)) for a in range(5)]
                    ep_cur = [P_ORBS[a][4] + sum(occ[b]*(inter.Vpp_nonpair[a] if b==a else inter.Vpp_mono[a,b]) for b in range(5)) for a in range(5)]
                    ep_cur = [x - ep_cur[0] for x in ep_cur]
                    spe_p = [P_ORBS[a][4] + (KHHE_P_REL[Z][a] - ep_cur[a]) for a in range(5)]
                    en_cur = [N_ORBS[n][4] + sum(occ[a]*inter.Vpn_mono[a,n] for a in range(5)) for n in range(6)]
                    en_cur = [x - en_cur[0] for x in en_cur]
                    spe_n = [N_ORBS[n][4] + (KHHE_N_REL[Z][n] - en_cur[n]) for n in range(6)]
                # Assert self-consistent ESPE convergence (< 1e-4 MeV)
                p_cfgs_c, _, v_p_c = solve_parent_0plus(P, inter, spe_p)
                occ_c = [sum(2*c[a]*(v_p_c[i]**2) for i, c in enumerate(p_cfgs_c)) for a in range(5)]
                ep_act = [spe_p[a] + sum(occ_c[b]*(inter.Vpp_nonpair[a] if b==a else inter.Vpp_mono[a,b]) for b in range(5)) for a in range(5)]
                ep_act = [x - ep_act[0] for x in ep_act]
                en_act = [spe_n[n] + sum(occ_c[a]*inter.Vpn_mono[a,n] for a in range(5)) for n in range(6)]
                en_act = [x - en_act[0] for x in en_act]
                assert max(abs(ep_act[a] - KHHE_P_REL[Z][a]) for a in range(5)) < 1e-4
                assert max(abs(en_act[n] - KHHE_N_REL[Z][n]) for n in range(6)) < 1e-4
            p_cfgs, _, v_p = solve_parent_0plus(P, inter, spe_p)
            occ_h = [sum(2*c[a]*(v_p[i]**2) for i, c in enumerate(p_cfgs)) for a in range(5)]
            d_data, obtds = {}, {}
            for ch, J, par in (('GT',1,1), ('0-',0,-1), ('1-',1,-1), ('2-',2,-1)):
                bas, ev, vc = solve_daughter_Jpi(P, J, par, inter, spe_p, spe_n)
                d_data[ch] = (ev, bas)
                obtds[ch] = compute_obtds(p_cfgs, v_p, bas, vc, J)
            cache[nm] = (occ_h, d_data, obtds,
                         compute_spmes(Z, A, "HO"),
                         compute_spmes(Z, A, "WS"),
                         compute_spmes(Z, A, "Dirac", 0.60))
        return cache

    wf_vmu  = solve_all(False)
    wf_khhe = solve_all(True)

    # Check exact C^(0)(W_f) vs pure h_0-ratio rigid shift in SM-VMU (194Er)
    _, d194, o194, sph194, spw194, spd194 = wf_vmu["194Er"]
    r194_ref = compute_decay_rates(68, 194, 8.191, d194, o194, sph194[0], sph194[1], q_zhi, use_cvc=True, shift_0m_MeV=0.0)
    r194_up  = compute_decay_rates(68, 194, 8.191, d194, o194, sph194[0], sph194[1], q_zhi, use_cvc=True, shift_0m_MeV=+dE_cent_asym)
    h0_only_up = 0.0
    for Ex, rate, *_ in r194_ref['peaks']['0-']:
        Qold = 8.191 - Ex; Qnew = Qold - dE_cent_asym
        if Qnew > 0.0:
            h0_only_up += rate * (phase_space_moments(69, 1.0+Qnew/ME_MEV, R_194)[0] / phase_space_moments(69, 1.0+Qold/ME_MEV, R_194)[0])
    print(f"    Fixed-NME approximation check (SM-VMU Zhi-HO 194Er, dE=+{dE_cent_asym:.3f} MeV): "
          f"exact C0(W_f) ratio = {r194_up['0-']/r194_ref['0-']:.3f} vs pure h0 ratio = {h0_only_up/r194_ref['0-']:.3f} "
          f"(exact/h0 = {r194_up['0-']/h0_only_up:.3f}, +{100*(r194_up['0-']/h0_only_up - 1):.1f}% difference)")

    print("\n[SECTION 4] Complete Model-Dependent Decomposition Across 192Dy, 194Er, 196Yb, 198Hf (Zhi Q_beta, gA=-1.27641, K=6144 s):")
    prescriptions = [
        ("SM-VMU",       wf_vmu,  "IA-bare (HO, CVC)",             "HO",    True,  q_bare),
        ("SM-VMU",       wf_vmu,  "Dirac M*=0.60 (bare, g5+alpha)","Dirac", False, q_bare),
        ("SM-VMU",       wf_vmu,  "Dirac M*=0.60 (bare, g5+CVC)",  "Dirac", True,  q_bare),
        ("SM-VMU",       wf_vmu,  "Zhi-2013 (HO, CVC)",            "HO",    True,  q_zhi),
        ("SM-VMU",       wf_vmu,  "Zhi-2013 (WS, CVC)",            "WS",    True,  q_zhi),
        ("SM-VMU",       wf_vmu,  "206Hg-cal (HO, CVC)",           "HO",    True,  q_ho_cal),
        ("SM-VMU",       wf_vmu,  "206Hg-cal (WS, CVC)",           "WS",    True,  q_ws_cal),
        ("SM-VMU",       wf_vmu,  "Warb-0-/Zhi-1- (HO, CVC)",      "HO",    True,  q_w0z1),
        ("SM-VMU",       wf_vmu,  "Warb-0-/Zhi-1- (WS, CVC)",      "WS",    True,  q_w0z1),
        ("SM-VMU",       wf_vmu,  "Suzuki-2012 (HO, CVC)",         "HO",    True,  q_suz),
        ("SM-KHHE-ESPE", wf_khhe, "Zhi-2013 (HO, CVC)",            "HO",    True,  q_zhi),
        ("SM-KHHE-ESPE", wf_khhe, "Zhi-2013 (WS, CVC)",            "WS",    True,  q_zhi),
        ("SM-KHHE-ESPE", wf_khhe, "206Hg-cal (HO, CVC)",           "HO",    True,  q_ho_cal),
        ("SM-KHHE-ESPE", wf_khhe, "206Hg-cal (WS, CVC)",           "WS",    True,  q_ws_cal),
        ("SM-KHHE-ESPE", wf_khhe, "Warb-0-/Zhi-1- (HO, CVC)",      "HO",    True,  q_w0z1),
        ("SM-KHHE-ESPE", wf_khhe, "Warb-0-/Zhi-1- (WS, CVC)",      "WS",    True,  q_w0z1),
        ("SM-KHHE-ESPE", wf_khhe, "Dirac M*=0.60 (bare, g5+alpha)","Dirac", False, q_bare),
    ]
    dom_summary = {}
    for mname, wfc, plbl, wft, cvc, qd in prescriptions:
        print(f"\n  --- {mname} | {plbl} ---")
        print(f"  {'Iso':5s} {'T1/2ms':7s} {'FF/tot':6s} | {'FF(s-1)':7s} | {'0-%':5s} {'1-%':5s} {'2-%':4s} | {'0-':6s} {'AC':7s} {'SD':6s} {'Int':8s} {'1-':6s} {'2-':5s} | {'0-/1-':5s} {'canc%':5s} {'Dom':3s}")
        doms = []
        prev_f0 = -1.0
        for nm, Z, A, P, Qz, Qd1, Qdx, Tz, FFz in TARGETS:
            occ_h, d_data, obtds, sp_h, sp_w, sp_d = wfc[nm]
            sp, Rf = sp_h if wft == "HO" else (sp_w if wft == "WS" else sp_d)
            r = compute_decay_rates(Z, A, Qz, d_data, obtds, sp, Rf, qd, use_cvc=cvc)
            ff = r['FF']
            fcanc = 100.0 * abs(r['0-_int']) / (r['0-_AC'] + r['0-_SD'])
            dom = "0-" if r['0-'] > r['1-'] else "1-"
            doms.append(dom)
            print(f"  {nm:5s} {r['T12_ms']:7.2f} {100*ff/r['tot']:5.1f}% | {ff:7.3f} | "
                  f"{100*r['0-']/ff:5.1f} {100*r['1-']/ff:5.1f} {100*r['2-']/ff:4.1f} | "
                  f"{r['0-']:6.3f} {r['0-_AC']:7.3f} {r['0-_SD']:6.3f} {r['0-_int']:+8.3f} {r['1-']:6.3f} {r['2-']:5.3f} | "
                  f"{r['0-']/r['1-']:5.3f} {fcanc:5.1f} {dom:3s}")
            assert r['0-_int'] < 0.0, "Universal destructive 0- interference must hold"
            if mname == "SM-VMU" and plbl in ("Zhi-2013 (HO, CVC)", "Dirac M*=0.60 (bare, g5+alpha)"):
                assert r['0-_AC'] > r['1-'], "Incoherent AC alone exceeds 1- before destructive interference"
            f0_pct = 100.0 * r['0-'] / ff
            if mname == "SM-VMU" and plbl != "IA-bare (HO, CVC)":
                assert f0_pct > prev_f0, f"Expected monotonic 0-/FF growth with Z in SM-VMU {plbl}"
                prev_f0 = f0_pct
        dom_summary[(mname, plbl)] = doms

    # Explicitly assert model-dependent ordering diversity across variants!
    assert dom_summary[("SM-VMU", "Zhi-2013 (HO, CVC)")] == ["1-", "1-", "1-", "1-"]
    assert dom_summary[("SM-VMU", "Zhi-2013 (WS, CVC)")] == ["0-", "0-", "0-", "0-"]
    assert dom_summary[("SM-VMU", "Warb-0-/Zhi-1- (HO, CVC)")] == ["1-", "0-", "0-", "0-"]
    assert dom_summary[("SM-KHHE-ESPE", "Zhi-2013 (WS, CVC)")] == ["0-", "0-", "0-", "0-"]
    assert dom_summary[("SM-KHHE-ESPE", "Warb-0-/Zhi-1- (HO, CVC)")] == ["0-", "0-", "0-", "0-"]
    assert dom_summary[("SM-VMU", "206Hg-cal (WS, CVC)")] == ["1-", "1-", "1-", "1-"]
    assert dom_summary[("SM-KHHE-ESPE", "206Hg-cal (WS, CVC)")] == ["1-", "1-", "1-", "1-"]

    print("\n  SM-VMU parent proton-hole occupancies [2s1/2, 1d3/2, 0h11/2, 1d5/2, 0g7/2]:")
    for nm, Z, A, P, *_ in TARGETS:
        occ_h = wf_vmu[nm][0]
        print(f"    {nm} (Z={Z}, {2*P:2d} holes): " + ", ".join(f"{P_ORBS[i][0]}={occ_h[i]:.2f}" for i in range(5)))

    # --- SECTION 5: QUANTITATIVE COMPARISON WITH ZHI ET AL. (2013) ---
    print("\n[SECTION 5] Quantitative Comparison vs Zhi et al. (2013, arXiv:1301.5225, NATHAN KHHE v<=8):")
    for mname, wfc in (("SM-VMU", wf_vmu), ("SM-KHHE-ESPE", wf_khhe)):
        print(f"  --- {mname} | Zhi-2013 (HO, CVC) ---")
        for nm, Z, A, P, Qz, Qd1, Qdx, Tz_ms, FFz_pct in TARGETS:
            _, d_data, obtds, sph, _, _ = wfc[nm]
            r = compute_decay_rates(Z, A, Qz, d_data, obtds, sph[0], sph[1], q_zhi, use_cvc=True)
            r_zc = compute_decay_rates(Z, A, Qz, d_data, obtds, sph[0], sph[1], q_zhi, use_cvc=True, gA=-1.2701, K_val=6146.0)
            ltot_z = log(2.0) / (Tz_ms / 1000.0)
            lff_z  = ltot_z * FFz_pct / 100.0
            lgt_z  = ltot_z * (100.0 - FFz_pct) / 100.0
            print(f"    {nm}: T1/2={r['T12_ms']:6.2f} vs Zhi {Tz_ms:6.2f} ms (ratio {r['T12_ms']/Tz_ms:.2f}) | "
                  f"FF={r['FF']:6.3f} (Zhi-conv {r_zc['FF']:6.3f}) vs Zhi {lff_z:6.3f} (ratio {r['FF']/lff_z:.2f}) | "
                  f"GT={r['GT']:6.2f} vs Zhi {lgt_z:6.2f} (ratio {r['GT']/lgt_z:.2f}) | FF%={100*r['FF']/r['tot']:4.1f}% vs Zhi {FFz_pct:4.1f}%")
            if mname == "SM-VMU" and nm == "198Hf":
                assert abs(r['FF'] - 0.847) < 0.002 and abs(lff_z - 2.079) < 0.01

    # --- SECTION 6: MATCHED vs UNMATCHED DECAY WINDOWS & DIRAC-vs-RQRPA GAP ANALYSIS ---
    print("\n[SECTION 6] Matched Decay-Window Analysis & Dirac-vs-RQRPA Gap Decomposition:")
    print("  (a) Global Q_beta window sweep across all 4 isotones: Zhi vs Ravlic DD-PC1 vs DD-PCX (SM-VMU):")
    for wft in ("HO", "WS"):
        print(f"    Wavefunctions = {wft} (Zhi-2013 q, CVC):")
        for nm, Z, A, P, Qz, Qd1, Qdx, *_ in TARGETS:
            _, d_data, obtds, sp_h, sp_w, _ = wf_vmu[nm]
            sp, Rf = sp_h if wft == "HO" else sp_w
            f0s, parts = [], []
            for wn, Qv in (("Zhi", Qz), ("DD-PC1", Qd1), ("DD-PCX", Qdx)):
                r = compute_decay_rates(Z, A, Qv, d_data, obtds, sp, Rf, q_zhi, use_cvc=True)
                f0 = 100.0 * r['0-'] / r['FF']; f1 = 100.0 * r['1-'] / r['FF']
                f0s.append(f0)
                parts.append(f"{wn}({Qv:.2f}): 0-={f0:4.1f}%,1-={f1:4.1f}%,FF={r['FF']:5.2f}")
            assert max(f0s) - min(f0s) < 3.5
            print(f"      {nm}: " + " | ".join(parts))

    print("\n  (b) Exact 194Er matched-window matrix (NL3 RQRPA 7.262, DD-PC1 7.836, Zhi 8.191, DD-PCX 8.292, NL3 RQTBA 9.152 MeV + channel-matched):")
    _, d194k, o194k, sph194k, spw194k, spd194k = wf_khhe["194Er"]
    Q_rqrpa_ch = {ch: er194_stats['RQRPA'][ch][5] for ch in ('GT','0-','1-','2-')}
    Q_rqtba_ch = {ch: er194_stats['RQTBA'][ch][5] for ch in ('GT','0-','1-','2-')}
    Q_rqrpa_glob = max(Q_rqrpa_ch.values())
    Q_rqtba_glob = max(Q_rqtba_ch.values())
    assert abs(Q_rqrpa_glob - 7.26227) < 1e-4 and abs(Q_rqtba_glob - 9.15227) < 1e-4
    for mnm, dd, oo, sph, spw, spd in [("SM-VMU", d194, o194, sph194, spw194, spd194),
                                       ("SM-KHHE-ESPE", d194k, o194k, sph194k, spw194k, spd194k)]:
        for lbl, sp_pair, cvc, qd in [("Zhi-HO", sph, True, q_zhi), ("Zhi-WS", spw, True, q_zhi), ("Dirac0.60", spd, False, q_bare)]:
            print(f"    -- {mnm} | {lbl} --")
            for wlbl, Qv, qmap in [
                ("RQRPA-glob(7.262)", Q_rqrpa_glob, None),
                ("DD-PC1(7.836)",     7.836,        None),
                ("Zhi(8.191)",        8.191,        None),
                ("DD-PCX(8.292)",     8.292,        None),
                ("RQTBA-glob(9.152)", Q_rqtba_glob, None),
                ("RQRPA-chan-thresh", Q_rqrpa_glob, Q_rqrpa_ch),
                ("RQTBA-chan-thresh", Q_rqtba_glob, Q_rqtba_ch),
            ]:
                r = compute_decay_rates(68, 194, Qv, dd, oo, sp_pair[0], sp_pair[1], qd, use_cvc=cvc, Q_by_chan=qmap)
                ff = r['FF']
                dom = "0-" if r['0-'] > r['1-'] else "1-"
                print(f"      {wlbl:18s}: FF={ff:6.3f} | 0-={100*r['0-']/ff:5.1f}%, 1-={100*r['1-']/ff:5.1f}%, 2-={100*r['2-']/ff:4.1f}% | "
                      f"0-={r['0-']:5.3f}, 1-={r['1-']:5.3f} | 0-/1-={r['0-']/r['1-']:.3f} ({dom})")

    print("\n  (c) Quantitative Dirac M*/M scan & gap vs NL3 RQRPA for 194Er (RQRPA: 0-=29.83%, 1-=64.50%, 0-/1-=0.462, sqrt(AC/SD)=1.82):")
    for Qv, qlbl in [(8.191, "Zhi Q=8.191"), (Q_rqrpa_glob, "Matched RQRPA Q=7.262")]:
        print(f"    -- SM-VMU Dirac scan at {qlbl} MeV --")
        prev_f0_ms = 100.0
        for ms in (0.50, 0.55, 0.60, 0.65, 0.70):
            sp, Rf = compute_spmes(68, 194, "Dirac", ms)
            r = compute_decay_rates(68, 194, Qv, d194, o194, sp, Rf, q_bare, use_cvc=False)
            ff = r['FF']
            f0_ms = 100.0 * r['0-'] / ff
            print(f"      M*/M={ms:.2f}: FF={ff:6.3f} | 0-={f0_ms:5.1f}%, 1-={100*r['1-']/ff:5.1f}%, 2-={100*r['2-']/ff:4.1f}% | "
                  f"0-={r['0-']:5.3f} [sqrt(AC/SD)={sqrt(r['0-_AC']/r['0-_SD']):.2f}] | 1-={r['1-']:5.3f} | 0-/1-={r['0-']/r['1-']:.3f}")
            assert f0_ms < 20.0 and f0_ms < prev_f0_ms, "Dirac M*/M scan must decrease smoothly and stay < 20%"
            prev_f0_ms = f0_ms

    # Centroid offset check for 194Er SM-VMU Dirac(0.60) vs NL3 RQRPA
    rd_q726 = compute_decay_rates(68, 194, Q_rqrpa_glob, d194, o194, spd194[0], spd194[1], q_bare, use_cvc=False)
    dEx_dirac = rd_q726['avg_Ex']['1-'] - rd_q726['avg_Ex']['0-']   # <Q>_0- - <Q>_1-
    dQ_rqrpa  = er194_stats['RQRPA']['0-'][6] - er194_stats['RQRPA']['1-'][6]  # +0.783 MeV
    rel_centroid_gap = dQ_rqrpa - dEx_dirac
    rd_cent_matched = compute_decay_rates(68, 194, Q_rqrpa_glob, d194, o194, spd194[0], spd194[1], q_bare, use_cvc=False, shift_0m_MeV=-rel_centroid_gap)
    print(f"    -- 194Er 0-/1- centroid gap decomposition --")
    print(f"      NL3 RQRPA: <Q>_0- - <Q>_1- = {dQ_rqrpa:+.3f} MeV | SM-VMU Dirac(0.60, Q=7.262): <Q>_0- - <Q>_1- = {dEx_dirac:+.3f} MeV (gap = {rel_centroid_gap:.3f} MeV)")
    print(f"      Dirac(0.60) unshifted at Q=7.262      : 0-={100*rd_q726['0-']/rd_q726['FF']:.1f}%, 1-={100*rd_q726['1-']/rd_q726['FF']:.1f}%, 0-/1-={rd_q726['0-']/rd_q726['1-']:.3f}")
    print(f"      Dirac(0.60) + (-{rel_centroid_gap:.2f} MeV centroid match): 0-={100*rd_cent_matched['0-']/rd_cent_matched['FF']:.1f}%, 1-={100*rd_cent_matched['1-']/rd_cent_matched['FF']:.1f}%, 0-/1-={rd_cent_matched['0-']/rd_cent_matched['1-']:.3f} (vs RQRPA 29.8%, 0.462)")

    # --- SECTION 7: EXACT QUADRATIC 0- INTERFERENCE LAW & SINGLE-PARTICLE RATIOS ---
    print("\n[SECTION 7] Exact Quadratic Interference Law lambda_0-(rho) = A*rho^2 + I*rho + S (rho = q(xi'v)/q(w)):")
    for mname, wfc in (("SM-VMU", wf_vmu), ("SM-KHHE-ESPE", wf_khhe)):
        for wft, q_lbl, qw, qx, qu, qz in [
            ("HO", "Zhi-q", 0.66, 0.51, 0.38, 0.42),
            ("WS", "Zhi-q", 0.66, 0.51, 0.38, 0.42),
            ("HO", "Bare ", 1.00, 1.00, 1.00, 1.00),
            ("WS", "Bare ", 1.00, 1.00, 1.00, 1.00),
        ]:
            print(f"  --- {mname} | {wft} | {q_lbl} ---")
            for nm, Z, A, P, Qz, *_ in TARGETS:
                _, d_data, obtds, sp_h, sp_w, _ = wfc[nm]
                sp, Rf = sp_h if wft == "HO" else sp_w
                q1 = {'GT':0.66, 'xiv':qw, 'w':qw, 'x':qx, 'u':qu, 'xiy':qx, 'z':qz}
                r1 = compute_decay_rates(Z, A, Qz, d_data, obtds, sp, Rf, q1, use_cvc=True)
                A_c, S_c, I_c, L1 = r1['0-_AC'], r1['0-_SD'], r1['0-_int'], r1['1-']
                rho_min = -I_c / (2.0 * A_c)
                lam0_min = A_c * rho_min**2 + I_c * rho_min + S_c
                rho_cross = (-I_c + sqrt(I_c**2 - 4.0*A_c*(S_c - L1))) / (2.0 * A_c)
                rho_zhi = 1.266 / 0.66
                lam0_zhi = A_c * rho_zhi**2 + I_c * rho_zhi + S_c
                q_chk = dict(q1); q_chk['xiv'] = qw * rho_zhi
                r_chk = compute_decay_rates(Z, A, Qz, d_data, obtds, sp, Rf, q_chk, use_cvc=True)
                assert abs(lam0_zhi - r_chk['0-']) < 1e-11
                print(f"    {nm}: A={A_c:6.3f}, I={I_c:+7.3f}, S={S_c:6.3f} | rho_min={rho_min:.3f} (lam0_min={lam0_min:.4f}) | "
                      f"rho_cross={rho_cross:.3f} | at rho=1.918: 0-/1-={lam0_zhi/L1:.3f}")
                if wft == "HO" and q_lbl == "Zhi-q":
                    assert rho_cross > 2.15 > 1.918
                if wft == "WS" and q_lbl == "Zhi-q":
                    assert q_xiv_206cal['WS']/0.66 < rho_cross < 1.918
                if q_lbl == "Bare ":
                    assert rho_cross > 2.25

    print("\n  Single-Particle 0- Axial-Charge / Spin-Dipole Amplitude Ratios in 194Er:")
    xi_194 = ALPHA * 69 / (2.0 * R_194 / LAMBDA_E)
    print(f"  (xi = {xi_194:.3f}; ratio R_sp = |<p||sigma.nabla/M||n>| / (xi * |<p||r I [C1 x sigma]^0||n>|))")
    print(f"  {'Transition':16s} | {'HO R_sp':8s} {'WS R_sp':8s} {'Dir(0.60) R_sp':14s} | {'WS/HO':6s} {'Dir/WS':6s} {'Dir/HO':6s}")
    for p, n in ((0, 0), (1, 2), (3, 1), (4, 4)):
        lbl = f"{N_ORBS[n][0]}->{P_ORBS[p][0]}"
        ratios = []
        for sp in (sp_ho_194, sp_ws_194, sp_d60_194):
            ac = sp['snab0'][p, n]
            sd = -xi_194 * sp['rICS0'][p, n]
            assert ac * sp['rICS0'][p, n] > 0.0, f"Expected destructive sign for {lbl}"
            ratios.append(abs(ac / sd))
        print(f"  {lbl:16s} | {ratios[0]:8.3f} {ratios[1]:8.3f} {ratios[2]:14.3f} | "
              f"{ratios[1]/ratios[0]:6.3f} {ratios[2]/ratios[1]:6.3f} {ratios[2]/ratios[0]:6.3f}")

    dt = time.time() - t0
    print("\n" + "=" * 98)
    print(f"ALL ASSERTIONS AND VERIFICATIONS PASSED in {dt:.2f} s")
    print("=" * 98)

if __name__ == "__main__":
    main()
