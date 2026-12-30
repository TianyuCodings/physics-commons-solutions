#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-009939 (PC-9939):
  "Phonon-assisted absorption into the mixed yellow 2S and green 1S exciton states of Cu2O"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no external files).
Runtime: ~65-95 seconds on a standard workstation.

What this script verifies and reproduces:
  1. Exact algebraic & matrix-element unit tests:
     - Coulomb-Sturmian radial overlaps, Yukawa integrals, P^(2) Hermiticity, Q^(1) symmetry
     - Gauge-invariant spin-singlet projection operator identity (J=3/2 vs J=1/2 ratio = -sqrt(2))
     - Exact recovery of Schone, Stolz & Naka (2017) Eq. (12) on pure hydrogenic 1Sy, 2Sy, 1Sg
     - Exact closed-form Whittaker Coulomb Green's function (H_s - E) G_s(0, r; E) = delta^(3)(r)
     - Cartesian 6x6 verification of finite-K H_1 and H_2 (Schweiner et al. PRB 96, 245202, 2017)
     - Fermi's Golden Rule Q-integral prefactor identity vs Schone Eq. (12)
  2. Forensic check of Schone, Stolz & Naka (2017) unmixed baseline (1705.09521):
     - Refit of Eq. (12) on digitized 2 K 1Sy data (Fig. 3b)
     - Quantification of the 1.65x green/yellow ratio discrepancy in Fig. 5 (FIGS4.pdf)
  3. Full K=0 multiband exciton calculation (Schweiner et al. PRB 95, 195201, 2017):
     - Reproduces Table III/IV energies, green fractions, 2S ortho/para inversion, and f_rel
     - Evaluates coherent blue (J=1/2) + violet (J=3/2) Gamma_3^- phonon-assisted amplitudes
       across Haken (V0=0.490, 0.539) and Pollmann-Buttner (V0=0.694) potentials
     - Compares Schone's truncated n'=1..3 intermediate sum vs the exact Coulomb Green's function
       G_{b/v}(0, r; hbar omega) (bound + continuum) and a_v in {1.36, 1.72, 2.34} nm
  4. Full finite-K multiband dispersion & absorption spectrum H(K) = H_0 + (hbar K) H_1 + (hbar K)^2 H_2:
     - Reproduces Schweiner et al. (2017b) Table III 1Sy bare mass & computes novel 2Sy, 1Sg bare masses
     - Demonstrates the finite-K avoided-crossing re-localization of 1Sg (gp: ~33% -> >65%)
     - Computes the full finite-K coherent Gamma_3^- absorption spectrum (2.15-2.24 eV) directly via
       Fermi's Golden Rule (zero parabolic-mass assumption) and compares quantitatively to 2 K exp.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "8")

import math
import time
import numpy as np
from scipy.linalg import eigh
from scipy.special import eval_genlaguerre, gamma as sp_gamma, hyperu, spherical_jn
from numpy.polynomial.laguerre import laggauss
from numpy.polynomial.legendre import leggauss

# ==============================================================================
# 0. Physical Constants, Material Parameters & Verified Digitized 2 K Exp. Data
# ==============================================================================
HARTREE_EV = 27.211386245988
A0_NM = 0.0529177210903
E_CH = 1.602176634e-19
HBAR = 1.054571817e-34
M0 = 9.1093837015e-31
EPS0 = 8.8541878128e-12
C_LIGHT = 2.99792458e8

# Schweiner et al. (2017a) PRB 95, 195201 / arXiv:1704.00548 Table I
PARAMS_SCHWEINER = dict(
    Eg=2.17208, Delta=0.131, me=0.99,
    gamma1=1.76, gamma2=0.7532, gamma3=-0.3668,
    eta1=-0.020, eta2=-0.0037, eta3=-0.0337,
    a_nm=0.42696,
    eps_s1=7.5, eps_b1=7.11, eps_s2=7.11, eps_b2=6.46,
    hw_LO1=0.0187, hw_LO2=0.087,
    J0=0.792, V0_H=0.539, V0_PB=0.694,
)

# Schone, Stolz & Naka (2017) PRB 96, 115207 / arXiv:1705.09521 Tables I, II, App. B
RHO = 6.14e3
N_R = 2.94
HW3_EV = 0.0136
W3 = HW3_EV * E_CH / HBAR
P78_SQ_M0_EV = 2.662
A_B_NM = 1.72
E1S_B_EV = 2.569
RY_B_EV = 0.056
A_V_TAB2_NM = 1.36
E1S_V_EV = 2.715
RY_V_TAB2_EV = 13.605693 * 0.052917721 / (A_V_TAB2_NM * 7.5)  # 0.070589 eV
RY_V_FIG1_EV = (2.625 + 0.131) - E1S_V_EV                     # 0.041000 eV (from Fig. 1)
A_V_FIG1_NM = 13.605693 * 0.052917721 / (RY_V_FIG1_EV * 7.5)  # 2.341490 nm

# Digitized 2 K experimental absorption data from lossless RGB bitmaps embedded in
# arXiv:1705.09521 (FIGS3.pdf panel b: 160 um slab, grid calibration max err 2.25e-5 eV;
# FIGS4.pdf / Fig. 5: 10 um melt-grown film, 165.00 px / 0.05 eV, 111.00 px / 0.01 um^-1).
E_EXP3B = np.array([
    2.052, 2.054, 2.056, 2.058, 2.060, 2.062, 2.064, 2.066, 2.068, 2.070,
    2.072, 2.074, 2.076, 2.078, 2.080, 2.082, 2.084, 2.086, 2.088, 2.090,
    2.092, 2.094, 2.096, 2.098, 2.100, 2.102, 2.104, 2.106, 2.108, 2.110, 2.112
])
A2_EXP3B = np.array([
    3.718, 5.081, 6.706, 8.427, 10.014, 11.684, 13.250, 14.941, 16.759, 18.451,
    20.520, 22.338, 24.218, 26.287, 28.735, 30.615, 32.906, 35.321, 37.705, 39.797,
    41.891, 43.776, 45.912, 47.860, 50.186, 53.135, 55.122, 57.288, 59.398, 62.420, 64.741
])  # alpha^2 in mm^-2

E_FIGS4 = np.array([
    2.09, 2.10, 2.11, 2.12, 2.13, 2.14, 2.15, 2.16,
    2.17, 2.18, 2.19, 2.20, 2.21, 2.22, 2.23, 2.24
])
EXP_FIGS4 = np.array([
    0.00631, 0.00705, 0.00791, 0.00845, 0.01020, 0.01209, 0.01403, 0.01827,
    0.02354, 0.02734, 0.03115, 0.03556, 0.04005, 0.04682, 0.05498, 0.06505
])  # alpha in um^-1
SUM_SCHONE_FIGS4 = np.array([
    0.00597, 0.00678, 0.00755, 0.00874, 0.00984, 0.01146, 0.01482, 0.01968,
    0.02288, 0.02786, 0.03221, 0.03642, 0.04063, 0.04489, 0.04919, 0.05430
])
P_ABS_FIGS4 = np.array([
    0.00005, 0.00005, 0.00005, 0.00014, 0.00025, 0.00104, 0.00354, 0.00709,
    0.00707, 0.00786, 0.00860, 0.00939, 0.01014, 0.01088, 0.01164, 0.01239
])
E_1SG_FIGS4 = np.array([2.18, 2.20, 2.22, 2.25, 2.29])
A_1SG_FIGS4 = np.array([0.00703, 0.01333, 0.01932, 0.02820, 0.04052])
E_1SY_FIGS4 = np.array([2.12, 2.25, 2.29])
A_1SY_FIGS4 = np.array([0.00813, 0.01709, 0.02108])

# ==============================================================================
# 1. Exact Angular Momentum Algebra (Wigner 3j, 6j, 9j, Clebsch-Gordan)
# ==============================================================================
_FACT = [math.factorial(i) for i in range(120)]

def _tri_delta(a, b, c):
    s1 = int(round(a + b - c))
    s2 = int(round(a - b + c))
    s3 = int(round(-a + b + c))
    s4 = int(round(a + b + c + 1))
    if s1 < 0 or s2 < 0 or s3 < 0:
        return 0.0
    if abs(a + b + c - round(a + b + c)) > 1e-9:
        return 0.0
    return math.sqrt(_FACT[s1] * _FACT[s2] * _FACT[s3] / _FACT[s4])

def wigner3j(j1, j2, j3, m1, m2, m3):
    if abs(m1 + m2 + m3) > 1e-9:
        return 0.0
    if abs(m1) > j1 + 1e-9 or abs(m2) > j2 + 1e-9 or abs(m3) > j3 + 1e-9:
        return 0.0
    d = _tri_delta(j1, j2, j3)
    if d == 0.0:
        return 0.0
    a1 = int(round(j1 + m1)); a2 = int(round(j1 - m1))
    a3 = int(round(j2 + m2)); a4 = int(round(j2 - m2))
    a5 = int(round(j3 + m3)); a6 = int(round(j3 - m3))
    if min(a1, a2, a3, a4, a5, a6) < 0:
        return 0.0
    pref = ((-1) ** int(round(j1 - j2 - m3))) * d * math.sqrt(
        _FACT[a1] * _FACT[a2] * _FACT[a3] * _FACT[a4] * _FACT[a5] * _FACT[a6]
    )
    kmin = max(0, int(round(j2 - j3 - m1)), int(round(j1 - j3 + m2)))
    kmax = min(int(round(j1 + j2 - j3)), a2, a3)
    s = 0.0
    for k in range(kmin, kmax + 1):
        denom = (_FACT[k] * _FACT[int(round(j1 + j2 - j3)) - k] * _FACT[a2 - k]
                 * _FACT[a3 - k] * _FACT[int(round(j3 - j2 + m1)) + k]
                 * _FACT[int(round(j3 - j1 - m2)) + k])
        s += ((-1) ** k) / denom
    return pref * s

def wigner6j(j1, j2, j3, j4, j5, j6):
    d1 = _tri_delta(j1, j2, j3)
    d2 = _tri_delta(j1, j5, j6)
    d3 = _tri_delta(j4, j2, j6)
    d4 = _tri_delta(j4, j5, j3)
    if d1 == 0.0 or d2 == 0.0 or d3 == 0.0 or d4 == 0.0:
        return 0.0
    pref = d1 * d2 * d3 * d4
    t1 = int(round(j1 + j2 + j3)); t2 = int(round(j1 + j5 + j6))
    t3 = int(round(j4 + j2 + j6)); t4 = int(round(j4 + j5 + j3))
    u1 = int(round(j1 + j2 + j4 + j5))
    u2 = int(round(j2 + j3 + j5 + j6))
    u3 = int(round(j3 + j1 + j6 + j4))
    kmin = max(t1, t2, t3, t4)
    kmax = min(u1, u2, u3)
    s = 0.0
    for k in range(kmin, kmax + 1):
        denom = (_FACT[k - t1] * _FACT[k - t2] * _FACT[k - t3] * _FACT[k - t4]
                 * _FACT[u1 - k] * _FACT[u2 - k] * _FACT[u3 - k])
        s += ((-1) ** k) * _FACT[k + 1] / denom
    return pref * s

def wigner9j(j1, j2, j3, j4, j5, j6, j7, j8, j9):
    if (_tri_delta(j1, j2, j3) == 0.0 or _tri_delta(j4, j5, j6) == 0.0
            or _tri_delta(j7, j8, j9) == 0.0 or _tri_delta(j1, j4, j7) == 0.0
            or _tri_delta(j2, j5, j8) == 0.0 or _tri_delta(j3, j6, j9) == 0.0):
        return 0.0
    xmin = max(abs(j1 - j9), abs(j4 - j8), abs(j2 - j6))
    xmax = min(j1 + j9, j4 + j8, j2 + j6)
    nx = int(round(xmax - xmin)) + 1
    s = 0.0
    for ix in range(nx):
        x = xmin + ix
        s += ((-1) ** int(round(2 * x))) * (2 * x + 1) \
             * wigner6j(j1, j4, j7, j8, j9, x) \
             * wigner6j(j2, j5, j8, j4, x, j6) \
             * wigner6j(j3, j6, j9, x, j1, j2)
    return s

def cg(j1, m1, j2, m2, J, M):
    if abs(m1 + m2 - M) > 1e-9:
        return 0.0
    return ((-1) ** int(round(j1 - j2 + M))) * math.sqrt(2 * J + 1) * wigner3j(j1, j2, J, m1, m2, -M)

# ==============================================================================
# 2. Coulomb-Sturmian Radial Basis & Exact Radial Matrix Elements
# ==============================================================================
_GL_X, _GL_W = laggauss(80)

def norm_cs(N, L):
    return math.sqrt(4.0 / (N + L + 1.0) * math.exp(math.lgamma(N + 1) - math.lgamma(N + 2 * L + 2)))

def R1_coeff(N, L, j):
    if N < 0:
        return 0.0
    if j == 1:
        return -0.5 * math.sqrt((N + 1) * (N + L + 2) * (N + 2 * L + 2) / (N + L + 1))
    if j == 0:
        return float(N + L + 1)
    if j == -1:
        return -0.5 * math.sqrt(N * (N + L) * (N + 2 * L + 1) / (N + L + 1)) if N > 0 else 0.0
    return 0.0

def RP1_coeff(N, L, j):
    if j == -1:
        return R1_coeff(N, L, -1)
    if j == 0:
        return -1.0
    if j == 1:
        return -R1_coeff(N, L, 1)
    return 0.0

def R2_coeff(N, L, j):
    s = 0.0
    for w in (-1, 0, 1):
        jw = j - w
        if abs(jw) <= 1 and N + w >= 0:
            s += R1_coeff(N, L, w) * R1_coeff(N + w, L, jw)
    return s

class RadialCache:
    """Exact Gauss-Laguerre radial matrix elements for Coulomb-Sturmian functions (alpha=1)."""
    def __init__(self, n_max, L_max):
        self.y = _GL_X
        self.w = _GL_W
        self.r = 0.5 * self.y
        ey2 = np.exp(-0.5 * self.y)
        self.w_bare = self.w * np.exp(self.y)
        self.Upoly = {}
        self.Phi = {}
        self.D1 = {}
        for L in range(L_max + 1):
            yL = (self.y ** L) * ey2
            for N in range(n_max + 3):
                c = norm_cs(N, L)
                LN = eval_genlaguerre(N, 2 * L + 1, self.y)
                self.Upoly[(N, L)] = c * (self.y ** L) * LN
                if N < n_max - L:
                    LN1 = eval_genlaguerre(N - 1, 2 * L + 2, self.y) if N >= 1 else np.zeros_like(self.y)
                    self.Phi[(N, L)] = c * yL * LN
                    self.D1[(N, L)] = 2.0 * c * yL * ((L / self.y - 0.5) * LN - LN1)
        self._I_cache = {}
        self._p2_cache = {}

    def I_int(self, Np, Lp, N, L):
        if Np < 0 or N < 0:
            return 0.0
        key = (Np, Lp, N, L)
        if key not in self._I_cache:
            self._I_cache[key] = float(0.5 * np.dot(self.w, self.Upoly[(Np, Lp)] * self.Upoly[(N, L)]))
        return self._I_cache[key]

    def yukawa_int(self, Np, N, L, rho_scaled):
        fac = 0.25 * self.y * np.exp(-self.r / rho_scaled)
        return float(np.dot(self.w * fac, self.Upoly[(Np, L)] * self.Upoly[(N, L)]))

    def P2_red(self, Np, Lp, N, L):
        """Exact <Np Lp || P^(2) || N L> from Schweiner et al. (2016) arXiv:1604.00492 Eq. (D2)."""
        key = (Np, Lp, N, L)
        if key in self._p2_cache:
            return self._p2_cache[key]
        val = 0.0
        if Lp == L + 2:
            pre = 1.5 * math.sqrt((2 * L + 4) * (2 * L + 2) / (2 * L + 3))
            s = 0.0
            for j in range(-2, 3):
                if N + j >= 0:
                    c = -R2_coeff(N, L, j) - (L * (2 * L + 3) if j == 0 else 0.0)
                    s += c * self.I_int(Np, L + 2, N + j, L)
            for j in (-1, 0, 1):
                if N + j >= 0:
                    c = (2 * L + 3) * RP1_coeff(N, L, j) + 2 * (N + L + 1) * R1_coeff(N, L, j)
                    s += c * self.I_int(Np, L + 2, N + j, L)
            val = pre * s
        elif Lp == L:
            if L == 0:
                val = 0.0
            else:
                pre = -math.sqrt(3.0) * math.sqrt(L * (2 * L + 1) * (2 * L + 2) / ((2 * L + 3) * (2 * L - 1)))
                s = 2.0 if Np == N else 0.0
                for j in (-1, 0, 1):
                    if Np == N + j and N + j >= 0:
                        s -= R1_coeff(N, L, j) / (N + L + j + 1)
                val = pre * s
        elif Lp == L - 2 and L >= 2:
            pre = 1.5 * math.sqrt((2 * L) * (2 * L - 2) / (2 * L - 1))
            s = 0.0
            for j in range(-2, 3):
                if N + j >= 0:
                    c = -R2_coeff(N, L, j) + ((1 - L - 2 * L * L) if j == 0 else 0.0)
                    s += c * self.I_int(Np, L - 2, N + j, L)
            for j in (-1, 0, 1):
                if N + j >= 0:
                    c = (1 - 2 * L) * RP1_coeff(N, L, j) + 2 * (N + L + 1) * R1_coeff(N, L, j)
                    s += c * self.I_int(Np, L - 2, N + j, L)
            val = pre * s
        self._p2_cache[key] = float(val)
        return self._p2_cache[key]

    def Q1_mat(self, Lp, L, n_max, alpha_au):
        """Exact <Np Lp || nabla^(1) || N L> so <Np Lp || P^(1) || N L> = (-i) * Q1_mat."""
        r = self.r
        M = np.zeros((n_max - Lp, n_max - L))
        if Lp == L + 1:
            s = +math.sqrt(L + 1.0) / alpha_au
            for N in range(n_max - L):
                op = self.D1[(N, L)] - (L / r) * self.Phi[(N, L)]
                for Np in range(n_max - Lp):
                    M[Np, N] = s * 0.5 * float(np.dot(self.w_bare * (r ** 2), self.Phi[(Np, Lp)] * op))
        elif Lp == L - 1:
            s = -math.sqrt(L) / alpha_au
            for N in range(n_max - L):
                op = self.D1[(N, L)] + ((L + 1.0) / r) * self.Phi[(N, L)]
                for Np in range(n_max - Lp):
                    M[Np, N] = s * 0.5 * float(np.dot(self.w_bare * (r ** 2), self.Phi[(Np, Lp)] * op))
        return M

# ==============================================================================
# 3. Multiband K=0 Solver (Even Parity) & Finite-K Solver (Even + Odd, K||[001])
# ==============================================================================
def I2_red_J(Jp, J):
    return 3.0 * math.sqrt(5.0) * ((-1) ** int(round(1.5 + J))) * math.sqrt((2 * Jp + 1) * (2 * J + 1)) * wigner6j(1, Jp, 0.5, J, 1, 2)

def D2_red_J(Jp, J):
    return 3.0 * math.sqrt(5.0) * math.sqrt((2 * Jp + 1) * (2 * J + 1)) * wigner9j(1, 1, 1, 0.5, 0.5, 1, Jp, J, 2)

def solve_k0_even(n_max=22, L_max=6, F_max=5.5, alpha_au=22.0, potential='H',
                  V0_eV=0.490, J0_eV=0.792, two_step_Ecut=0.0, params=PARAMS_SCHWEINER):
    p = dict(params)
    me = p['me']
    g1, g2, g3 = p['gamma1'], p['gamma2'], p['gamma3']
    e1, e2, e3 = p['eta1'], p['eta2'], p['eta3']
    g1p = g1 + 1.0 / me
    mup = (6 * g3 + 4 * g2) / (5 * g1p)
    delp = (g3 - g2) / g1p
    nu = (6 * e3 + 4 * e2) / (5 * e1)
    tau = (e3 - e2) / e1

    Delta_au = p['Delta'] / HARTREE_EV
    V0_au = V0_eV / HARTREE_EV
    J0_au = J0_eV / HARTREE_EV
    Vuc_au = (p['a_nm'] / A0_NM) ** 3

    wLO1_au = p['hw_LO1'] / HARTREE_EV
    wLO2_au = p['hw_LO2'] / HARTREE_EV
    rho_e1 = math.sqrt(1.0 / (2.0 * me * wLO1_au))
    rho_h1 = math.sqrt(g1 / (2.0 * wLO1_au))
    rho_e2 = math.sqrt(1.0 / (2.0 * me * wLO2_au))
    rho_h2 = math.sqrt(g1 / (2.0 * wLO2_au))
    inv_eps1 = 1.0 / p['eps_b1'] - 1.0 / p['eps_s1']
    inv_eps2 = 1.0 / p['eps_b2'] - 1.0 / p['eps_s2']

    ang_list = []
    for L in range(0, L_max + 1, 2):
        for J in (0.5, 1.5):
            F_min = abs(L - J)
            F_max_b = min(L + J, F_max)
            for kF in range(int(round(F_max_b - F_min)) + 1):
                F = F_min + kF
                for Ft in (int(round(F - 0.5)), int(round(F + 0.5))):
                    if Ft < 0:
                        continue
                    for MFt in range(-Ft, Ft + 1):
                        if MFt % 4 == 0:
                            ang_list.append((L, J, F, Ft, MFt))
    ang_list.sort()
    basis, ang_slices = [], []
    for ang in ang_list:
        s0 = len(basis)
        for N in range(n_max - ang[0]):
            basis.append((N,) + ang)
        ang_slices.append((s0, len(basis)))
    nb = len(basis)
    rc = RadialCache(n_max, L_max)

    ov_L, rinv_L, p2_L, yuk_L = {}, {}, {}, {}
    for L in range(0, L_max + 1, 2):
        mN = n_max - L
        ov = np.zeros((mN, mN)); rinv = np.zeros((mN, mN)); yuk = np.zeros((mN, mN))
        for N in range(mN):
            rinv[N, N] = 1.0 / ((N + L + 1) * alpha_au)
            for j in (-1, 0, 1):
                Np = N + j
                if 0 <= Np < mN:
                    ov[Np, N] = R1_coeff(N, L, j) / (Np + L + 1)
            for Np in range(N, mN):
                if potential == 'H':
                    v = (0.5 * inv_eps1 * (rc.yukawa_int(Np, N, L, rho_h1 / alpha_au) + rc.yukawa_int(Np, N, L, rho_e1 / alpha_au))
                         + 0.5 * inv_eps2 * (rc.yukawa_int(Np, N, L, rho_h2 / alpha_au) + rc.yukawa_int(Np, N, L, rho_e2 / alpha_au)))
                else:
                    ch = 1.0 / (1.0 - me * g1); ce = -me * g1 * ch
                    v = (inv_eps1 * (ch * rc.yukawa_int(Np, N, L, rho_h1 / alpha_au) + ce * rc.yukawa_int(Np, N, L, rho_e1 / alpha_au))
                         + inv_eps2 * (ch * rc.yukawa_int(Np, N, L, rho_h2 / alpha_au) + ce * rc.yukawa_int(Np, N, L, rho_e2 / alpha_au)))
                yuk[Np, N] = yuk[N, Np] = -v / alpha_au
        ov_L[L] = ov; rinv_L[L] = rinv; yuk_L[L] = yuk
        p2_L[L] = (2.0 * np.eye(mN) - ov) / (alpha_au ** 2)

    P2_LL = {}
    for Lp in range(0, L_max + 1, 2):
        for L in range(0, L_max + 1, 2):
            if abs(Lp - L) not in (0, 2):
                continue
            P = np.zeros((n_max - Lp, n_max - L))
            for Np in range(n_max - Lp):
                for N in range(n_max - L):
                    P[Np, N] = rc.P2_red(Np, Lp, N, L) / (alpha_au ** 2)
            P2_LL[(Lp, L)] = P

    M = np.zeros((nb, nb)); H0 = np.zeros((nb, nb)); Hd = np.zeros((nb, nb))
    s70 = math.sqrt(70.0) / 5.0; s5 = math.sqrt(5.0)
    P_S0 = {(0.5, 0.5): 1 / 3, (0.5, 1.5): -math.sqrt(2) / 3, (1.5, 0.5): -math.sqrt(2) / 3, (1.5, 1.5): 2 / 3}

    for ia1, (Lp, Jp, Fp, Ftp, MFtp) in enumerate(ang_list):
        s1, e1_ = ang_slices[ia1]
        M[s1:e1_, s1:e1_] = ov_L[Lp]
        ish = -1.0 if Jp < 1.0 else 0.5
        hso = 0.0 if Jp < 1.0 else Delta_au
        H0[s1:e1_, s1:e1_] += (0.5 * g1p + e1 * ish) * p2_L[Lp] + hso * ov_L[Lp] - rinv_L[Lp] / p['eps_s1'] + yuk_L[Lp]

        for ia2 in range(ia1, len(ang_list)):
            L, J, F, Ft, MFt = ang_list[ia2]
            s2, e2_ = ang_slices[ia2]
            if Lp == 0 and L == 0 and Ftp == Ft and MFtp == MFt:
                dv = (1.0 / math.pi) / (alpha_au ** 3)
                vd = (-V0_au * Vuc_au * dv if Jp == J else 0.0)
                if Ft == 1:
                    vd += J0_au * Vuc_au * P_S0[(Jp, J)] * dv
                if vd != 0.0:
                    Hd[s1:e1_, s2:e2_] = vd
                    if ia2 != ia1:
                        Hd[s2:e2_, s1:e1_] = vd
            if abs(Lp - L) not in (0, 2):
                continue
            dM = MFtp - MFt
            if dM not in (-4, 0, 4):
                continue
            fdim = math.sqrt((2 * Ft + 1) * (2 * Ftp + 1) * (2 * F + 1) * (2 * Fp + 1) * (2 * J + 1) * (2 * Jp + 1))
            w6I = wigner6j(1, Jp, 0.5, J, 1, 2)
            w9D = wigner9j(1, 1, 1, 0.5, 0.5, 1, Jp, J, 2)
            at = 0.0
            if dM == 0 and Ftp == Ft:
                w3 = wigner3j(Ftp, 0, Ft, -MFtp, 0, MFt)
                w6F = wigner6j(Fp, Ftp, 0.5, Ft, F, 0)
                w9L = wigner9j(Lp, L, 2, Jp, J, 2, Fp, F, 0)
                if w3 and w6F and w9L:
                    sI = 3 * s5 * ((-1) ** int(round(Ftp + Ft - MFtp + Fp + J))) * fdim * w3 * w6F * w6I * w9L
                    sD = 3 * s5 * ((-1) ** int(round(Ftp + Ft - MFtp + Fp + 0.5))) * fdim * w3 * w6F * w9L * w9D
                    at += (g1p / 2) * (-mup / 3) * s5 * sI + (3 * e1) * (-nu / 3) * s5 * sD
            K = 4; q = dM
            w3 = wigner3j(Ftp, K, Ft, -MFtp, q, MFt)
            w6F = wigner6j(Fp, Ftp, 0.5, Ft, F, K)
            w9L = wigner9j(Lp, L, 2, Jp, J, 2, Fp, F, K)
            if w3 and w6F and w9L:
                wt = s70 if q == 0 else 1.0
                sI = 3 * s5 * ((-1) ** int(round(Ftp + Ft - MFtp + Fp + J + K))) * fdim * 3.0 * w3 * w6F * w6I * w9L
                sD = 3 * s5 * ((-1) ** int(round(Ftp + Ft - MFtp + Fp + K + 0.5))) * fdim * 3.0 * w3 * w6F * w9L * w9D
                at += (g1p / 2) * (delp / 3) * wt * sI + (3 * e1) * (tau / 3) * wt * sD
            if abs(at) > 1e-16:
                blk = at * P2_LL[(Lp, L)]
                H0[s1:e1_, s2:e2_] += blk
                if ia2 != ia1:
                    H0[s2:e2_, s1:e1_] += blk.T

    e1_ev, c1 = eigh(H0, M)
    keep = np.where(e1_ev < two_step_Ecut / HARTREE_EV)[0]
    C = c1[:, keep]
    evals, usub = eigh(np.diag(e1_ev[keep]) + C.T @ Hd @ C)
    evecs = C @ usub
    E_eV = p['Eg'] + evals * HARTREE_EV

    j32 = np.array([1.0 if b[2] > 1.0 else 0.0 for b in basis])
    M_green = M * np.outer(j32, j32)
    tpa_vec = np.zeros(nb)
    for i, (N, L, J, F, Ft, MFt) in enumerate(basis):
        if L == 0 and Ft == 1 and MFt == 0:
            tpa_vec[i] = (math.sqrt(1 / 3) if J < 1 else -math.sqrt(2 / 3)) / math.sqrt(math.pi * alpha_au ** 3)
    return E_eV, evecs, M, M_green, tpa_vec, basis, rc

def build_and_solve_finiteK_001(n_max=16, L_max=5, F_max=4.5, alpha_au=16.0, mft_mod=0,
                                V0_eV=0.490, K_grid=None, params=PARAMS_SCHWEINER):
    p = dict(params)
    me = p['me']
    g1, g2, g3 = p['gamma1'], p['gamma2'], p['gamma3']
    e1, e2, e3 = p['eta1'], p['eta2'], p['eta3']
    g1p = g1 + 1.0 / me
    mup = (6 * g3 + 4 * g2) / (5 * g1p); delp = (g3 - g2) / g1p
    nu = (6 * e3 + 4 * e2) / (5 * e1); tau = (e3 - e2) / e1

    Delta_au = p['Delta'] / HARTREE_EV
    V0_au = V0_eV / HARTREE_EV
    J0_au = p['J0'] / HARTREE_EV
    Vuc_au = (p['a_nm'] / A0_NM) ** 3

    wLO1_au = p['hw_LO1'] / HARTREE_EV; wLO2_au = p['hw_LO2'] / HARTREE_EV
    rho_e1 = math.sqrt(1.0 / (2.0 * me * wLO1_au)); rho_h1 = math.sqrt(g1 / (2.0 * wLO1_au))
    rho_e2 = math.sqrt(1.0 / (2.0 * me * wLO2_au)); rho_h2 = math.sqrt(g1 / (2.0 * wLO2_au))
    inv_eps1 = 1.0 / p['eps_b1'] - 1.0 / p['eps_s1']
    inv_eps2 = 1.0 / p['eps_b2'] - 1.0 / p['eps_s2']

    ang_list = []
    for L in range(L_max + 1):
        for J in (0.5, 1.5):
            F_min = abs(L - J); F_max_b = min(L + J, F_max)
            for kF in range(int(round(F_max_b - F_min)) + 1):
                F = F_min + kF
                for Ft in (int(round(F - 0.5)), int(round(F + 0.5))):
                    if Ft < 0:
                        continue
                    for MFt in range(-Ft, Ft + 1):
                        if (MFt - mft_mod) % 4 == 0:
                            ang_list.append((L, J, F, Ft, MFt))
    ang_list.sort()
    basis, ang_slices = [], []
    for ang in ang_list:
        s0 = len(basis)
        for N in range(n_max - ang[0]):
            basis.append((N,) + ang)
        ang_slices.append((s0, len(basis)))
    nb = len(basis)
    rc = RadialCache(n_max, L_max)

    ov_L, rinv_L, p2_L, yuk_L = {}, {}, {}, {}
    for L in range(L_max + 1):
        mN = n_max - L
        ov = np.zeros((mN, mN)); rinv = np.zeros((mN, mN)); yuk = np.zeros((mN, mN))
        for N in range(mN):
            rinv[N, N] = 1.0 / ((N + L + 1) * alpha_au)
            for j in (-1, 0, 1):
                Np = N + j
                if 0 <= Np < mN:
                    ov[Np, N] = R1_coeff(N, L, j) / (Np + L + 1)
            for Np in range(N, mN):
                v = (0.5 * inv_eps1 * (rc.yukawa_int(Np, N, L, rho_h1 / alpha_au) + rc.yukawa_int(Np, N, L, rho_e1 / alpha_au))
                     + 0.5 * inv_eps2 * (rc.yukawa_int(Np, N, L, rho_h2 / alpha_au) + rc.yukawa_int(Np, N, L, rho_e2 / alpha_au)))
                yuk[Np, N] = yuk[N, Np] = -v / alpha_au
        ov_L[L] = ov; rinv_L[L] = rinv; yuk_L[L] = yuk
        p2_L[L] = (2.0 * np.eye(mN) - ov) / (alpha_au ** 2)

    P2_LL = {}
    for Lp in range(L_max + 1):
        for L in range(L_max + 1):
            if abs(Lp - L) not in (0, 2):
                continue
            P = np.zeros((n_max - Lp, n_max - L))
            for Np in range(n_max - Lp):
                for N in range(n_max - L):
                    P[Np, N] = rc.P2_red(Np, Lp, N, L) / (alpha_au ** 2)
            P2_LL[(Lp, L)] = P

    Q1_LL = {}
    q1_asym = 0.0
    for L in range(L_max):
        Mup = rc.Q1_mat(L + 1, L, n_max, alpha_au)
        Mdn = rc.Q1_mat(L, L + 1, n_max, alpha_au)
        Q1_LL[(L + 1, L)] = Mup
        Q1_LL[(L, L + 1)] = Mdn
        q1_asym = max(q1_asym, float(np.max(np.abs(Mup - Mdn.T))))

    M = np.zeros((nb, nb)); H0 = np.zeros((nb, nb)); Hd = np.zeros((nb, nb))
    H2 = np.zeros((nb, nb)); H1_im = np.zeros((nb, nb), dtype=complex)
    s70 = math.sqrt(70.0) / 5.0; s5 = math.sqrt(5.0)
    P_S0 = {(0.5, 0.5): 1 / 3, (0.5, 1.5): -math.sqrt(2) / 3, (1.5, 0.5): -math.sqrt(2) / 3, (1.5, 1.5): 2 / 3}

    c_H2_s = (g1p * me - 1.0) / (2.0 * g1p * me ** 2)
    c_H2_I0 = (1.0 / (2.0 * g1p * me ** 2)) * (-math.sqrt(2.0 / 3.0) * mup + (2.0 / 5.0) * math.sqrt(6.0) * delp)
    c_H2_IS = (3.0 * e1 / (g1p ** 2 * me ** 2)) * (1.0 / 3.0)
    c_H2_D0 = (3.0 * e1 / (g1p ** 2 * me ** 2)) * (-math.sqrt(2.0 / 3.0) * nu + (2.0 / 5.0) * math.sqrt(6.0) * tau)
    c_H1_I1 = (1.0 / (2.0 * me)) * (-2.0 * math.sqrt(5.0 / 3.0) * mup)
    c_H1_I3 = (1.0 / (2.0 * me)) * (-4.0 * math.sqrt(2.0 / 5.0) * delp)
    c_H1_IS = (3.0 * e1 / (g1p * me)) * (-2.0 / 3.0)
    c_H1_D1 = (3.0 * e1 / (g1p * me)) * (-2.0 * math.sqrt(5.0 / 3.0) * nu)
    c_H1_D3 = (3.0 * e1 / (g1p * me)) * (-4.0 * math.sqrt(2.0 / 5.0) * tau)

    def ang_T2_0(Lp, Jp, Fp, Ftp, MFtp, L, J, F, Ft, MFt):
        if Lp != L or MFtp != MFt:
            return (0.0, 0.0)
        w3 = wigner3j(Ftp, 2, Ft, -MFtp, 0, MFt)
        if not w3:
            return (0.0, 0.0)
        w6F = wigner6j(Fp, Ftp, 0.5, Ft, F, 2)
        w6J = wigner6j(Jp, Fp, L, F, J, 2)
        if not (w6F and w6J):
            return (0.0, 0.0)
        ph = (-1) ** int(round(Ftp - MFtp + Fp + 0.5 + Ft + L + Jp + F))
        pr = ph * math.sqrt((2 * Ftp + 1) * (2 * Ft + 1) * (2 * Fp + 1) * (2 * F + 1)) * w3 * w6F * w6J
        return (pr * I2_red_J(Jp, J), pr * D2_red_J(Jp, J))

    def ang_P1T2_0(K, Lp, Jp, Fp, Ftp, MFtp, L, J, F, Ft, MFt):
        if abs(Lp - L) != 1 or MFtp != MFt:
            return (0.0, 0.0)
        w3 = wigner3j(Ftp, K, Ft, -MFtp, 0, MFt)
        if not w3:
            return (0.0, 0.0)
        w6F = wigner6j(Fp, Ftp, 0.5, Ft, F, K)
        w9 = wigner9j(Lp, L, 1, Jp, J, 2, Fp, F, K)
        if not (w6F and w9):
            return (0.0, 0.0)
        ph = (-1) ** int(round(Ftp - MFtp + Fp + 0.5 + Ft + K))
        pr = ph * math.sqrt((2 * Ftp + 1) * (2 * Ft + 1) * (2 * Fp + 1) * (2 * F + 1) * (2 * K + 1)) * w3 * w6F * w9
        return (pr * I2_red_J(Jp, J), pr * D2_red_J(Jp, J))

    def ang_P1_IS(Lp, Jp, Fp, Ftp, MFtp, L, J, F, Ft, MFt):
        if abs(Lp - L) != 1 or Jp != J or MFtp != MFt:
            return 0.0
        w3 = wigner3j(Ftp, 1, Ft, -MFtp, 0, MFt)
        if not w3:
            return 0.0
        w6F = wigner6j(Fp, Ftp, 0.5, Ft, F, 1)
        w6L = wigner6j(Lp, Fp, J, F, L, 1)
        if not (w6F and w6L):
            return 0.0
        ph = (-1) ** int(round(Ftp - MFtp + Fp + 0.5 + Ft + 1 + Lp + J + F + 1))
        return ph * math.sqrt((2 * Ftp + 1) * (2 * Ft + 1) * (2 * Fp + 1) * (2 * F + 1)) * w3 * w6F * w6L * (-1.0 if J < 1.0 else 0.5)

    for ia1, (Lp, Jp, Fp, Ftp, MFtp) in enumerate(ang_list):
        s1, e1_ = ang_slices[ia1]
        M[s1:e1_, s1:e1_] = ov_L[Lp]
        ish = -1.0 if Jp < 1.0 else 0.5
        hso = 0.0 if Jp < 1.0 else Delta_au
        H0[s1:e1_, s1:e1_] += (0.5 * g1p + e1 * ish) * p2_L[Lp] + hso * ov_L[Lp] - rinv_L[Lp] / p['eps_s1'] + yuk_L[Lp]
        H2[s1:e1_, s1:e1_] += (c_H2_s + c_H2_IS * ish) * ov_L[Lp]
        for ia2 in range(ia1, len(ang_list)):
            L, J, F, Ft, MFt = ang_list[ia2]
            s2, e2_ = ang_slices[ia2]
            if Lp == 0 and L == 0 and Ftp == Ft and MFtp == MFt:
                dv = (1.0 / math.pi) / (alpha_au ** 3)
                vd = (-V0_au * Vuc_au * dv if Jp == J else 0.0)
                if Ft == 1:
                    vd += J0_au * Vuc_au * P_S0[(Jp, J)] * dv
                if vd != 0.0:
                    Hd[s1:e1_, s2:e2_] = vd
                    if ia2 != ia1:
                        Hd[s2:e2_, s1:e1_] = vd
            if abs(Lp - L) in (0, 2):
                dM = MFtp - MFt
                if dM in (-4, 0, 4):
                    fdim = math.sqrt((2 * Ft + 1) * (2 * Ftp + 1) * (2 * F + 1) * (2 * Fp + 1) * (2 * J + 1) * (2 * Jp + 1))
                    w6I = wigner6j(1, Jp, 0.5, J, 1, 2)
                    w9D = wigner9j(1, 1, 1, 0.5, 0.5, 1, Jp, J, 2)
                    at = 0.0
                    if dM == 0 and Ftp == Ft:
                        w3 = wigner3j(Ftp, 0, Ft, -MFtp, 0, MFt)
                        w6F = wigner6j(Fp, Ftp, 0.5, Ft, F, 0)
                        w9L = wigner9j(Lp, L, 2, Jp, J, 2, Fp, F, 0)
                        if w3 and w6F and w9L:
                            sI = 3 * s5 * ((-1) ** int(round(Ftp + Ft - MFtp + Fp + J))) * fdim * w3 * w6F * w6I * w9L
                            sD = 3 * s5 * ((-1) ** int(round(Ftp + Ft - MFtp + Fp + 0.5))) * fdim * w3 * w6F * w9L * w9D
                            at += (g1p / 2) * (-mup / 3) * s5 * sI + (3 * e1) * (-nu / 3) * s5 * sD
                    K = 4; q = dM
                    w3 = wigner3j(Ftp, K, Ft, -MFtp, q, MFt)
                    w6F = wigner6j(Fp, Ftp, 0.5, Ft, F, K)
                    w9L = wigner9j(Lp, L, 2, Jp, J, 2, Fp, F, K)
                    if w3 and w6F and w9L:
                        wt = s70 if q == 0 else 1.0
                        sI = 3 * s5 * ((-1) ** int(round(Ftp + Ft - MFtp + Fp + J + K))) * fdim * 3.0 * w3 * w6F * w6I * w9L
                        sD = 3 * s5 * ((-1) ** int(round(Ftp + Ft - MFtp + Fp + K + 0.5))) * fdim * 3.0 * w3 * w6F * w9L * w9D
                        at += (g1p / 2) * (delp / 3) * wt * sI + (3 * e1) * (tau / 3) * wt * sD
                    if abs(at) > 1e-16:
                        blk = at * P2_LL[(Lp, L)]
                        H0[s1:e1_, s2:e2_] += blk
                        if ia2 != ia1:
                            H0[s2:e2_, s1:e1_] += blk.T
            if Lp == L and MFtp == MFt:
                tI, tD = ang_T2_0(Lp, Jp, Fp, Ftp, MFtp, L, J, F, Ft, MFt)
                ct2 = c_H2_I0 * tI + c_H2_D0 * tD
                if abs(ct2) > 1e-16:
                    blk2 = ct2 * ov_L[L]
                    H2[s1:e1_, s2:e2_] += blk2
                    if ia2 != ia1:
                        H2[s2:e2_, s1:e1_] += blk2.T
            if abs(Lp - L) == 1 and MFtp == MFt:
                pI1, pD1 = ang_P1T2_0(1, Lp, Jp, Fp, Ftp, MFtp, L, J, F, Ft, MFt)
                pI3, pD3 = ang_P1T2_0(3, Lp, Jp, Fp, Ftp, MFtp, L, J, F, Ft, MFt)
                pIS = ang_P1_IS(Lp, Jp, Fp, Ftp, MFtp, L, J, F, Ft, MFt)
                c12 = c_H1_I1 * pI1 + c_H1_I3 * pI3 + c_H1_D1 * pD1 + c_H1_D3 * pD3 + c_H1_IS * pIS
                if abs(c12) > 1e-16:
                    H1_im[s1:e1_, s2:e2_] += (-1j) * c12 * Q1_LL[(Lp, L)]
                pI1t, pD1t = ang_P1T2_0(1, L, J, F, Ft, MFt, Lp, Jp, Fp, Ftp, MFtp)
                pI3t, pD3t = ang_P1T2_0(3, L, J, F, Ft, MFt, Lp, Jp, Fp, Ftp, MFtp)
                pISt = ang_P1_IS(L, J, F, Ft, MFt, Lp, Jp, Fp, Ftp, MFtp)
                c21 = c_H1_I1 * pI1t + c_H1_I3 * pI3t + c_H1_D1 * pD1t + c_H1_D3 * pD3t + c_H1_IS * pISt
                if abs(c21) > 1e-16:
                    H1_im[s2:e2_, s1:e1_] += (-1j) * c21 * Q1_LL[(L, Lp)]

    herm_H1 = float(np.max(np.abs(H1_im - H1_im.conj().T)))
    u_ph = np.array([1.0 if b[1] % 2 == 0 else 1j for b in basis])
    H1_rot = (u_ph.conj()[:, None]) * H1_im * (u_ph[None, :])
    max_im = float(np.max(np.abs(H1_rot.imag)))
    H1 = H1_rot.real
    sym_H1 = float(np.max(np.abs(H1 - H1.T)))

    idx_e = np.array([i for i, b in enumerate(basis) if b[1] % 2 == 0])
    idx_o = np.array([i for i, b in enumerate(basis) if b[1] % 2 == 1])
    Ee, Ve = eigh(H0[np.ix_(idx_e, idx_e)], M[np.ix_(idx_e, idx_e)])
    keep_e = Ee < 0.0
    Ve_k = Ve[:, keep_e]; Ee_k = Ee[keep_e]
    Eo, Vo = eigh(H0[np.ix_(idx_o, idx_o)], M[np.ix_(idx_o, idx_o)])

    ne_k, no_k = Ve_k.shape[1], Vo.shape[1]
    P = np.zeros((nb, ne_k + no_k))
    P[idx_e, :ne_k] = Ve_k
    P[idx_o, ne_k:] = Vo

    H0_p = np.diag(np.concatenate([Ee_k, Eo]))
    H0_p[:ne_k, :ne_k] += Ve_k.T @ Hd[np.ix_(idx_e, idx_e)] @ Ve_k
    H1_p = P.T @ H1 @ P
    H2_p = P.T @ H2 @ P

    E0_e, U0_e = eigh(H0_p[:ne_k, :ne_k])
    V_eo = U0_e.T @ H1_p[:ne_k, ne_k:]
    H2_ee = np.diag(U0_e.T @ H2_p[:ne_k, :ne_k] @ U0_e)
    dE2 = np.array([H2_ee[i] + float(np.sum((V_eo[i] ** 2) / (E0_e[i] - Eo))) for i in range(ne_k)])

    j32 = np.array([1.0 if b[2] > 1.0 else 0.0 for b in basis])
    M_green = M * np.outer(j32, j32)

    res_K = []
    if K_grid is not None:
        for K_nm in K_grid:
            Ka = K_nm * A0_NM
            EK, VK_p = eigh(H0_p + Ka * H1_p + (Ka ** 2) * H2_p)
            res_K.append((K_nm, p['Eg'] + EK * HARTREE_EV, VK_p))

    return dict(
        E0_e_eV=p['Eg'] + E0_e * HARTREE_EV, U0_e=U0_e, Ve_k=Ve_k, P=P,
        idx_e=idx_e, ne_k=ne_k, dE2=dE2, basis=basis, M=M, M_green=M_green,
        res_K=res_K, q1_asym=q1_asym, herm_H1=herm_H1, max_im=max_im, sym_H1=sym_H1
    )

# ==============================================================================
# 4. Intermediate Green's Functions (Exact Whittaker & Truncated n'=1..3)
# ==============================================================================
def R_hyd_S(n, r, a):
    x = r / (n * a)
    if n == 1:
        return 2.0 / (a ** 1.5) * np.exp(-x)
    if n == 2:
        return 1.0 / (math.sqrt(2.0) * a ** 1.5) * (1.0 - x) * np.exp(-x)
    if n == 3:
        return 2.0 / (3.0 * math.sqrt(3.0) * a ** 1.5) * (1.0 - 2.0 * x + (2.0 / 3.0) * x * x) * np.exp(-x)
    raise ValueError(n)

def G_coulomb_exact_code(r_au, E_eV, Eg_eV, Ry_eV, a_nm):
    """Exact radial Coulomb Green's function (bound n'=1..inf + continuum) in code units."""
    Delta = Eg_eV - E_eV
    nu = math.sqrt(Ry_eV / Delta)
    a_au = a_nm / A0_NM
    kappa_au = 1.0 / (nu * a_au)
    z = 2.0 * kappa_au * r_au
    out = np.zeros_like(r_au)
    mask = z < 600.0
    zm = z[mask]
    W = zm * np.exp(-0.5 * zm) * hyperu(1.0 - nu, 2.0, zm)
    out[mask] = (sp_gamma(1.0 - nu) * W) / (2.0 * Ry_eV * (a_nm ** 1.5) * (a_au ** 0.5) * r_au[mask])
    return out

def G_truncated_code(r_au, E_eV, Eg_eV, Ry_eV, a_nm, nmax=3):
    a_au = a_nm / A0_NM
    out = np.zeros_like(r_au)
    for n_ in range(1, nmax + 1):
        En = Eg_eV - Ry_eV / (n_ ** 2)
        out += R_hyd_S(n_, r_au, a_au) / ((a_nm ** 1.5) * (n_ ** 1.5) * (En - E_eV))
    return out

def build_radial_grid(n_max, L_max, alpha_au, npts=320):
    t, w = leggauss(npts)
    u = 0.5 * (t + 1.0); wu = 0.5 * w
    r0 = 25.0
    r_au = r0 * u / (1.0 - u)
    r2_w = (r_au ** 2) * wu * r0 / ((1.0 - u) ** 2)
    rho = r_au / alpha_au
    x = 2.0 * rho
    mask = rho < 300.0
    U_by_L = {}
    for L in range(L_max + 1):
        arr = np.zeros((n_max - L, len(r_au)))
        xm = x[mask]; rm = rho[mask]
        for N in range(n_max - L):
            arr[N, mask] = (norm_cs(N, L) / (alpha_au ** 1.5)) * (xm ** L) * np.exp(-rm) * eval_genlaguerre(N, 2 * L + 1, xm)
        U_by_L[L] = arr
    return r_au, r2_w, U_by_L

def build_spin_singlet_proj(basis):
    proj = {}
    for idx, (N, L, J, F, Ft, MFt) in enumerate(basis):
        for MI in (-1, 0, 1):
            ML = MFt - MI
            if abs(ML) > L:
                continue
            val = 0.0
            for MSe in (-0.5, 0.5):
                MJ = MI - MSe
                if abs(MJ) > J + 1e-9:
                    continue
                MF = ML + MJ
                if abs(MF) > F + 1e-9:
                    continue
                val += (((-1) ** int(round(0.5 - MSe))) / math.sqrt(2.0)) \
                       * cg(1, MI, 0.5, -MSe, J, MJ) * cg(L, ML, J, MJ, F, MF) * cg(F, MF, 0.5, MSe, Ft, MFt)
            ct = math.sqrt(3.0) * val
            if abs(ct) > 1e-12:
                proj.setdefault((L, ML, MI, J), []).append((idx, N, ct))
    return proj

def build_Qz_projection_matrices(basis, m_I, n_max, L_max):
    dim = len(basis)
    Wb = {L: np.zeros((dim, n_max - L)) for L in range(L_max + 1)}
    Wv = {L: np.zeros((dim, n_max - L)) for L in range(L_max + 1)}
    for idx, (N, L, J, F, Ft, MFt) in enumerate(basis):
        if MFt != m_I:
            continue
        val = 0.0
        for MSe in (-0.5, 0.5):
            MJ = m_I - MSe
            if abs(MJ) > J + 1e-9:
                continue
            MF = MJ
            if abs(MF) > F + 1e-9:
                continue
            val += (((-1) ** int(round(0.5 - MSe))) / math.sqrt(2.0)) \
                   * cg(1, m_I, 0.5, -MSe, J, MJ) * cg(L, 0, J, MJ, F, MF) * cg(F, MF, 0.5, MSe, Ft, MFt)
        if abs(val) > 1e-12:
            w_eff = math.sqrt(3.0) * val * math.sqrt(2 * L + 1.0) * ((-1) ** (L // 2))
            if J < 1.0:
                Wb[L][idx, N] += w_eff
            else:
                Wv[L][idx, N] += w_eff
    return Wb, Wv

def alpha_prefactor_um(E_eV, M_m0, q_nm, D0, Dbar2, g_mu=3):
    w = E_eV * E_CH / HBAR
    q_m = q_nm * 1e9
    DQ = (D0 * E_CH / 1e-9) * (1.0 + Dbar2 * (q_nm ** 2))
    pref_SI = (E_CH ** 2) / (math.pi ** 2 * HBAR * RHO * EPS0 * N_R * C_LIGHT) \
              * M_m0 * (q_m / (w * W3)) * (P78_SQ_M0_EV * E_CH) * (DQ ** 2) * (1e27 / (E_CH ** 2))
    return (g_mu / 3.0) * pref_SI * 1e-6

def prefactor_Qint_um(E_eV, D0, Dbar2, Q_nm):
    w = E_eV * E_CH / HBAR
    DQ = (D0 * E_CH / 1e-9) * (1.0 + Dbar2 * (Q_nm ** 2))
    return (E_CH ** 2) / (math.pi ** 2 * HBAR * RHO * EPS0 * N_R * C_LIGHT) * (1e9 / (w * W3)) \
           * (P78_SQ_M0_EV * E_CH) * (DQ ** 2) * (1e27 / (E_CH ** 2)) * 1e-6 \
           / (M0 * E_CH / (HBAR ** 2 * 1e18))

def alpha_eq12_unmixed(E_eV, E1S, M_m0, a_f, a_i, E1S_i, Ry_i, D0, Dbar2, n_fin=1, nmax=3, mult=1.0, ah=0.5):
    dE = E_eV - HW3_EV - E1S
    if dE <= 0:
        return 0.0
    q_nm = math.sqrt(2 * M_m0 * M0 * dE * E_CH) / HBAR * 1e-9
    t, w = leggauss(200); u = 0.5 * (t + 1); wu = 0.5 * w
    r0 = 2.0; r = r0 * u / (1 - u); r2w = r * r * wu * r0 / ((1 - u) ** 2)
    Rf = R_hyd_S(n_fin, r, a_f)
    j0 = spherical_jn(0, ah * q_nm * r)
    Eg_i = E1S_i + Ry_i
    F = 0.0
    for np_ in range(1, nmax + 1):
        S = float(np.dot(r2w, Rf * R_hyd_S(np_, r, a_i) * j0))
        F += S / ((a_i ** 1.5) * (np_ ** 1.5) * (Eg_i - Ry_i / (np_ ** 2) - E_eV))
    return alpha_prefactor_um(E_eV, M_m0, q_nm, D0, Dbar2, g_mu=3) * mult * (F ** 2)

# ==============================================================================
# 5. Run Complete Verification Suite
# ==============================================================================
def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-009939 VERIFICATION SUITE: Multiband Coherent Gamma_3^- Absorption in Cu2O")
    print("=" * 78)

    # ------------------------------------------------------------------
    # SECTION 1: Exact Algebraic & Unit Tests
    # ------------------------------------------------------------------
    print("\n[1] Exact Algebraic & Matrix-Element Unit Tests")

    # 1a. RadialCache Hermiticity of P2_red and Yukawa integral vs Schweiner Eq. (2092)
    rc_t = RadialCache(12, 4)
    p2_asym = max(abs(rc_t.P2_red(Np, Lp, N, L) - rc_t.P2_red(N, L, Np, Lp))
                  for L in range(5) for Lp in range(5) if abs(Lp - L) in (0, 2)
                  for N in range(12 - L) for Np in range(12 - Lp))
    assert p2_asym < 1e-11, f"P2_red asymmetry {p2_asym}"

    # Yukawa analytical formula for N=Np=0, L=0: int r^2 dr (4 e^{-2r}) e^{-r/rho}/r = 4 / (2 + 1/rho)^2
    rho_t = 1.7
    yuk_num = rc_t.yukawa_int(0, 0, 0, rho_t)
    yuk_ana = 4.0 / ((2.0 + 1.0 / rho_t) ** 2)
    assert abs(yuk_num - yuk_ana) < 1e-13

    # 1b. Exact Coulomb Green's function differential identity (H_b - E) G_b(0, r; E) = delta^(3)(r)
    r_au_t, r2_w_t, _ = build_radial_grid(12, 4, 22.0, npts=320)
    Eg_b = E1S_B_EV + RY_B_EV; a_b_au = A_B_NM / A0_NM
    Gb_t = G_coulomb_exact_code(r_au_t, 2.20, Eg_b, RY_B_EV, A_B_NM)
    max_g_err = 0.0
    for c_test in (0.05, 0.20, 1.00):
        f = np.exp(-c_test * r_au_t)
        Hf = (Eg_b - 2.20 + RY_B_EV * (a_b_au ** 2) * (-c_test ** 2 + 2.0 * c_test / r_au_t)
              - 2.0 * RY_B_EV * a_b_au / r_au_t) * f
        lhs = float(np.dot(r2_w_t, Gb_t * Hf))
        rhs = 0.5 * ((a_b_au / A_B_NM) ** 1.5)
        max_g_err = max(max_g_err, abs(lhs - rhs) / rhs)
    assert max_g_err < 1e-8, f"Green identity rel err {max_g_err}"

    # 1c. Cartesian 6x6 check of H1 & H2 for K || [001]
    p = PARAMS_SCHWEINER
    me = p['me']; g1, g2, g3 = p['gamma1'], p['gamma2'], p['gamma3']
    e1, e2, e3 = p['eta1'], p['eta2'], p['eta3']
    mh = 1.0 / g1; M0_b = me + mh; ae = me / M0_b; ah_b = mh / M0_b
    g1p = g1 + 1.0 / me; mup = (6 * g3 + 4 * g2) / (5 * g1p); delp = (g3 - g2) / g1p
    nu = (6 * e3 + 4 * e2) / (5 * e1); tau = (e3 - e2) / e1
    Ix = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=complex) / math.sqrt(2)
    Iy = np.array([[0, -1j, 0], [1j, 0, -1j], [0, 1j, 0]], dtype=complex) / math.sqrt(2)
    Iz = np.array([[1, 0, 0], [0, 0, 0], [0, 0, -1]], dtype=complex)
    sx = 0.5 * np.array([[0, 1], [1, 0]], dtype=complex)
    sy = 0.5 * np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = 0.5 * np.array([[1, 0], [0, -1]], dtype=complex)
    I_op = [np.kron(A, np.eye(2)) for A in (Ix, Iy, Iz)]
    S_op = [np.kron(np.eye(3), A) for A in (sx, sy, sz)]
    jm_list = [(0.5, -0.5), (0.5, 0.5), (1.5, -1.5), (1.5, -0.5), (1.5, 0.5), (1.5, 1.5)]
    U6 = np.zeros((6, 6), dtype=complex)
    for col, (J, MJ) in enumerate(jm_list):
        for r1, mI in enumerate([1, 0, -1]):
            for r2, mS in enumerate([0.5, -0.5]):
                U6[2 * r1 + r2, col] = cg(1, mI, 0.5, mS, J, MJ)
    def H_cart(kv, Kz):
        pe = np.array([kv[0], kv[1], kv[2] + ae * Kz])
        ph = np.array([-kv[0], -kv[1], -kv[2] + ah_b * Kz])
        He = 0.5 * np.dot(pe, pe) / me * np.eye(6, dtype=complex)
        ph2 = np.dot(ph, ph)
        IS = sum(I_op[i] @ S_op[i] for i in range(3))
        Hh = 0.5 * ((g1 + 4 * g2) * ph2 * np.eye(6) + 2 * (e1 + 2 * e2) * ph2 * IS
                    - 6 * g2 * sum((ph[i] ** 2) * (I_op[i] @ I_op[i]) for i in range(3))
                    - 12 * e2 * sum((ph[i] ** 2) * (I_op[i] @ S_op[i]) for i in range(3))
                    - 12 * g3 * sum(ph[i] * ph[j] * 0.5 * (I_op[i] @ I_op[j] + I_op[j] @ I_op[i]) for i, j in [(0, 1), (1, 2), (2, 0)])
                    - 12 * e3 * sum(ph[i] * ph[j] * (I_op[i] @ S_op[j] + I_op[j] @ S_op[i]) for i, j in [(0, 1), (1, 2), (2, 0)]))
        return U6.conj().T @ (He + Hh) @ U6
    kv_t = np.array([0.31, -0.57, 0.82]); eps_d = 1e-4
    H1_cart = (H_cart(kv_t, eps_d) - H_cart(kv_t, -eps_d)) / (2 * eps_d)
    H2_cart = (H_cart(kv_t, eps_d) - 2 * H_cart(kv_t, 0.0) + H_cart(kv_t, -eps_d)) / (2 * eps_d ** 2)
    Iq2 = {q: np.zeros((6, 6), dtype=complex) for q in range(-2, 3)}
    Dq2 = {q: np.zeros((6, 6), dtype=complex) for q in range(-2, 3)}
    IS_m = np.diag([-1.0, -1.0, 0.5, 0.5, 0.5, 0.5])
    for i, (Jp, MJp) in enumerate(jm_list):
        for j, (J, MJ) in enumerate(jm_list):
            for q in range(-2, 3):
                w3 = wigner3j(Jp, 2, J, -MJp, q, MJ)
                if w3:
                    ph = (-1) ** int(round(Jp - MJp))
                    Iq2[q][i, j] = ph * w3 * I2_red_J(Jp, J)
                    Dq2[q][i, j] = ph * w3 * D2_red_J(Jp, J)
    kq = {1: -(kv_t[0] + 1j * kv_t[1]) / math.sqrt(2), 0: kv_t[2], -1: +(kv_t[0] - 1j * kv_t[1]) / math.sqrt(2)}
    def cPT(Tq, K):
        return sum(cg(1, q1, 2, -q1, K, 0) * kq[q1] * Tq[-q1] for q1 in (-1, 0, 1))
    H2_tens = ((g1p * me - 1.0) / (2 * g1p * me ** 2)) * np.eye(6) \
        + (1.0 / (2 * g1p * me ** 2)) * (-math.sqrt(2 / 3) * mup + (2 / 5) * math.sqrt(6) * delp) * Iq2[0] \
        + (3 * e1 / (g1p ** 2 * me ** 2)) * ((1 / 3) * IS_m + (-math.sqrt(2 / 3) * nu + (2 / 5) * math.sqrt(6) * tau) * Dq2[0])
    H1_tens = (1.0 / (2 * me)) * (-2 * math.sqrt(5 / 3) * mup * cPT(Iq2, 1) - 4 * math.sqrt(2 / 5) * delp * cPT(Iq2, 3)) \
        + (3 * e1 / (g1p * me)) * (-(2 / 3) * kq[0] * IS_m - 2 * math.sqrt(5 / 3) * nu * cPT(Dq2, 1) - 4 * math.sqrt(2 / 5) * tau * cPT(Dq2, 3))
    err_H1 = float(np.max(np.abs(H1_tens - H1_cart)))
    err_H2 = float(np.max(np.abs(H2_tens - H2_cart)))
    assert err_H1 < 1e-10 and err_H2 < 1e-6

    # 1d. Q-integral prefactor identity vs Schone Eq. (12)
    dEdQ_u = (HBAR ** 2 * 1e18 / (2.61 * M0 * E_CH)) * 1.35
    rat_pref = (prefactor_Qint_um(2.20, 20.0, 0.05, 1.35) * (1.35 ** 2 / dEdQ_u)) / alpha_prefactor_um(2.20, 2.61, 1.35, 20.0, 0.05)
    assert abs(rat_pref - 1.0) < 1e-12

    print(f"  PASS: P2_red asym={p2_asym:.2e}, Yukawa err={abs(yuk_num-yuk_ana):.2e}")
    print(f"  PASS: Exact Coulomb Green's function (H-E)G=delta max rel err={max_g_err:.2e}")
    print(f"  PASS: Cartesian 6x6 H1 err={err_H1:.2e}, H2 err={err_H2:.2e}, Q-prefactor ratio={rat_pref:.12f}")

    # ------------------------------------------------------------------
    # SECTION 2: Forensic Check of Unmixed Schone, Stolz & Naka (2017)
    # ------------------------------------------------------------------
    print("\n[2] Forensic Check of Unmixed Schone et al. (2017) Baseline")
    a_fit = np.sqrt(A2_EXP3B) * 1e-3  # um^-1
    q_fit_unm = np.array([math.sqrt(2 * 2.61 * M0 * (e - HW3_EV - 2.033) * E_CH) / HBAR * 1e-9 for e in E_EXP3B])
    base_unm = np.array([alpha_eq12_unmixed(e, 2.033, 2.61, 0.81, A_B_NM, E1S_B_EV, RY_B_EV, 1.0, 0.0, mult=1.0) for e in E_EXP3B])
    c1_u, c0_u = np.polyfit(q_fit_unm ** 2, np.sqrt(a_fit / base_unm), 1)
    D0_unm, D2_unm = c0_u, c1_u / c0_u
    rmse_unm = math.sqrt(float(np.mean((base_unm * (D0_unm * (1 + D2_unm * q_fit_unm ** 2)) ** 2 * 1e3 - a_fit * 1e3) ** 2)))
    # Ratio of literal Eq. (12) Table II vs digitized FIGS4 curves
    rat_1sy_f4 = [alpha_eq12_unmixed(e, 2.033, 2.61, 0.81, A_B_NM, E1S_B_EV, RY_B_EV, 25.45, 0.168, mult=1.0) / a for e, a in zip(E_1SY_FIGS4, A_1SY_FIGS4)]
    rat_1sg_f4 = [alpha_eq12_unmixed(e, 2.154, 2.61, 0.74, A_V_TAB2_NM, E1S_V_EV, RY_V_TAB2_EV, 25.45, 0.168, mult=2.0) / a for e, a in zip(E_1SG_FIGS4, A_1SG_FIGS4)]
    rel_1sg_discrep = float(np.mean(rat_1sg_f4)) / float(np.mean(rat_1sy_f4))
    a_2sy_unm_220 = alpha_eq12_unmixed(2.20, 2.138, 1.56, 0.81, A_B_NM, E1S_B_EV, RY_B_EV, D0_unm, D2_unm, n_fin=2, mult=1.0)
    a_1sg_unm_220 = alpha_eq12_unmixed(2.20, 2.154, 2.61, 0.74, A_V_TAB2_NM, E1S_V_EV, RY_V_TAB2_EV, D0_unm, D2_unm, n_fin=1, mult=2.0)
    print(f"  Unmixed Eq.(12) refit on FIGS3b: D0={D0_unm:.3f} eV/nm, Dbar2={D2_unm:.5f} nm^2, RMSE={rmse_unm:.4f} mm^-1")
    print(f"  Literal Eq.(12)+Table II / FIGS4: 1Sy={np.mean(rat_1sy_f4):.3f}, 1Sg={np.mean(rat_1sg_f4):.3f} -> relative 1Sg/1Sy ratio={rel_1sg_discrep:.3f}x")
    print(f"  Unmixed Eq.(12) at 2.20 eV (refitted D): 2Sy={a_2sy_unm_220:.5f}, 1Sg={a_1sg_unm_220:.5f} um^-1")
    assert 23.5 < D0_unm < 25.0 and 0.155 < D2_unm < 0.175
    assert 1.60 < rel_1sg_discrep < 1.70

    # ------------------------------------------------------------------
    # SECTION 3: Full K=0 Multiband Eigenstates & Coherent Interference
    # ------------------------------------------------------------------
    print("\n[3] Full K=0 Multiband Wavefunctions & Coherent Interference (n_max=22, L_max=6, F_max=5.5)")
    r_au_22, r2_w_22, U_22 = build_radial_grid(22, 6, 22.0, npts=320)

    def eval_k0_state(v, proj, Q_nm, E_eV, use_exG, av, ryv, ah):
        arg = ah * (Q_nm * A0_NM) * r_au_22
        Gb = G_coulomb_exact_code(r_au_22, E_eV, E1S_B_EV + RY_B_EV, RY_B_EV, A_B_NM) if use_exG else G_truncated_code(r_au_22, E_eV, E1S_B_EV + RY_B_EV, RY_B_EV, A_B_NM)
        Gv = G_coulomb_exact_code(r_au_22, E_eV, E1S_V_EV + ryv, ryv, av) if use_exG else G_truncated_code(r_au_22, E_eV, E1S_V_EV + ryv, ryv, av)
        jL = {L: spherical_jn(L, arg) for L in range(0, 7, 2)}
        ch = {}
        for (L, ML, MI, J), entries in proj.items():
            rc_w = {}
            for idx, N, ct in entries:
                val = v[idx] * ct
                if abs(val) > 1e-15:
                    rc_w[N] = rc_w.get(N, 0.0) + val
            if not rc_w:
                continue
            psi_r = np.zeros_like(r_au_22)
            for N, wN in rc_w.items():
                psi_r += wN * U_22[L][N]
            if J < 1.0:
                ch.setdefault((L, ML, MI), [0.0, 0.0])[0] += float(np.dot(r2_w_22 * jL[L] * Gb, psi_r))
            else:
                ch.setdefault((L, ML, MI), [0.0, 0.0])[1] += float(np.dot(r2_w_22 * jL[L] * Gv, psi_r))
        c2 = sum((a + b) ** 2 for a, b in ch.values())
        inc = sum(a ** 2 + b ** 2 for a, b in ch.values())
        F0b, F0v = ch.get((0, 0, 0), [0.0, 0.0])
        return c2, (c2 / inc if inc > 1e-15 else 0.0), F0b, F0v

    # First verify pure hydrogenic 1Sy, 2Sy, 1Sg recovery to 1e-8 on the n_max=22 basis!
    E_h490, V_h490, M_22, Mg_22, tpa_22, bas_22, _ = solve_k0_even(22, 6, 5.5, 22.0, 'H', 0.490)
    proj_22 = build_spin_singlet_proj(bas_22)
    i_y0 = [i for i, s in enumerate(bas_22) if s == (0, 0, 0.5, 0.5, 1, 0)][0]
    i_g0 = [i for i, s in enumerate(bas_22) if s == (0, 0, 1.5, 1.5, 1, 0)][0]
    ct_y0 = [c for i, n, c in proj_22[(0, 0, 0, 0.5)] if i == i_y0][0]
    ct_g0 = [c for i, n, c in proj_22[(0, 0, 0, 1.5)] if i == i_g0][0]
    assert abs(tpa_22[i_g0] / tpa_22[i_y0] + math.sqrt(2.0)) < 1e-12
    assert abs(ct_g0 / ct_y0 + math.sqrt(2.0)) < 1e-12

    N_y_idx = [i for i, s in enumerate(bas_22) if s[1] == 0 and s[2] == 0.5 and s[4] == 1 and s[5] == 0]
    N_g_idx = [i for i, s in enumerate(bas_22) if s[1] == 0 and s[2] == 1.5 and s[4] == 1 and s[5] == 0]
    M_sub = M_22[np.ix_(N_y_idx, N_y_idx)]
    for lbl_h, nh, ah_nm, idxs, is_g in [('1Sy', 1, 0.81, N_y_idx, False), ('2Sy', 2, 0.81, N_y_idx, False), ('1Sg', 1, 0.74, N_g_idx, True)]:
        Rt = R_hyd_S(nh, r_au_22, ah_nm / A0_NM)
        rhs = np.array([float(np.dot(r2_w_22, U_22[0][bas_22[i][0]] * Rt)) for i in idxs])
        c_f = np.zeros(len(bas_22))
        c_f[idxs] = np.linalg.solve(M_sub, rhs)
        c2_mb, _, _, _ = eval_k0_state(c_f, proj_22, 1.25, 2.20, False, A_V_TAB2_NM, RY_V_TAB2_EV, 0.5)
        a_mb = alpha_prefactor_um(2.20, 2.61, 1.25, 25.45, 0.168) * c2_mb
        # Compare with exact alpha_eq12 at same q=1.25 -> compute dE giving q=1.25
        dE_q = (HBAR * 1.25e9) ** 2 / (2 * 2.61 * M0 * E_CH)
        E1S_eff = 2.20 - HW3_EV - dE_q
        a_ex = alpha_eq12_unmixed(2.20, E1S_eff, 2.61, ah_nm, A_V_TAB2_NM if is_g else A_B_NM,
                                  E1S_V_EV if is_g else E1S_B_EV, RY_V_TAB2_EV if is_g else RY_B_EV,
                                  25.45, 0.168, n_fin=nh, mult=2.0 if is_g else 1.0, ah=0.5)
        assert abs(a_mb / a_ex - 1.0) < 1e-7, f"Hyd check {lbl_h}: {a_mb/a_ex}"
    print("  PASS: Spin-singlet ratio g/y = -sqrt(2) & pure hydrogenic 1Sy/2Sy/1Sg match Schone Eq.(12) to <1e-7")

    k0_models = [
        ("Haken V0=0.490 (Table III matched)", 'H', 0.490, (E_h490, V_h490, M_22, Mg_22, tpa_22, bas_22)),
        ("Haken V0=0.539 (Table I nominal)",   'H', 0.539, None),
        ("Pollmann-Buttner V0=0.694 (Tab IV)", 'PB', 0.694, None),
    ]
    for m_lbl, pot, V0_m, cached in k0_models:
        if cached is None:
            E_st, V_st, M_m, Mg_m, tpa_v, bas_m, _ = solve_k0_even(22, 6, 5.5, 22.0, pot, V0_m)
        else:
            E_st, V_st, M_m, Mg_m, tpa_v, bas_m = cached
        tpa_r = (tpa_v @ V_st) ** 2
        idx1 = int(np.where(tpa_r > 1e-6)[0][0])
        sf = 26.60 / tpa_r[idx1]
        g5 = [k for k in range(len(E_st)) if E_st[k] < 2.1705 and sf * tpa_r[k] > 1e-4]
        i1, i2, i3 = g5[0], g5[1], g5[2]
        gp1, gp2, gp3 = [100.0 * float(V_st[:, k] @ Mg_m @ V_st[:, k]) for k in (i1, i2, i3)]
        f2, f3 = sf * tpa_r[i2], sf * tpa_r[i3]
        # Verify 2S ortho/para inversion (Rommel et al. 2021): state immediately above 2Sy_o (#3) is 2Sy_p (#4, tpa ~ 0)
        assert E_st[i2] < E_st[i2 + 1] and sf * tpa_r[i2 + 1] < 1e-4
        print(f"\n  Model: {m_lbl}")
        print(f"    1Sy_o={E_st[i1]:.4f} eV (gp={gp1:.2f}%) | 2Sy_o={E_st[i2]:.4f} eV (gp={gp2:.2f}%, f={f2:.2f}, <2Sy_p={E_st[i2+1]:.4f}) | 1Sg_o={E_st[i3]:.4f} eV (gp={gp3:.2f}%, f={f3:.2f})")

        for g_lbl, exG, av, ryv, ah in [
            ("Trunc3  av=1.36 (ah=0.500)", False, A_V_TAB2_NM, RY_V_TAB2_EV, 0.500),
            ("Exact-G av=1.36 (ah=0.365)", True,  A_V_TAB2_NM, RY_V_TAB2_EV, 0.365),
            ("Exact-G av=1.72 (ah=0.365)", True,  A_B_NM,      RY_B_EV,      0.365),
            ("Exact-G av=2.34 (ah=0.365)", True,  A_V_FIG1_NM, RY_V_FIG1_EV, 0.365),
        ]:
            base_f = np.array([
                alpha_prefactor_um(e, 2.61, q, 1.0, 0.0) * eval_k0_state(V_st[:, i1], proj_22, q, e, exG, av, ryv, ah)[0]
                for e, q in zip(E_EXP3B, q_fit_unm)
            ])
            c1, c0 = np.polyfit(q_fit_unm ** 2, np.sqrt(a_fit / base_f), 1)
            D0_m, D2_m = c0, c1 / c0
            # Evaluate at E=2.20 eV (using M_1Sy=2.61, M_2Sy=2.08, M_1Sg=2.61 & 2.25)
            out_s = {}
            for nm, ki, Eth, Mk in [('1Sy', i1, 2.0330, 2.61), ('2Sy', i2, 2.1378, 2.08), ('1Sg', i3, 2.1544, 2.61)]:
                qm = math.sqrt(2 * Mk * M0 * (2.20 - HW3_EV - Eth) * E_CH) / HBAR * 1e-9
                c2, ci, Fb, Fv = eval_k0_state(V_st[:, ki], proj_22, qm, 2.20, exG, av, ryv, ah)
                out_s[nm] = (alpha_prefactor_um(2.20, Mk, qm, D0_m, D2_m) * c2, ci, Fb, Fv)
            print(f"    [{g_lbl}]: D0={D0_m:5.2f}, Dbar2={D2_m:+.4f} | coh/inc=(1Sy:{out_s['1Sy'][1]:.2f}, 2Sy:{out_s['2Sy'][1]:.2f}, 1Sg:{out_s['1Sg'][1]:.2f}) | 2.20eV: 1Sy={out_s['1Sy'][0]:.4f}, 2Sy={out_s['2Sy'][0]:.4f}, 1Sg={out_s['1Sg'][0]:.4f}")
            # Assert core interference physics universally across all 3 potentials!
            assert out_s['1Sy'][1] < 0.80, "1Sy must be destructive"
            assert out_s['1Sg'][1] > 1.15, "1Sg must be constructive"
            if not exG:
                assert D0_m / D0_unm > 1.35, "Trunc3 refit must boost D0 by >35%"
                assert out_s['2Sy'][1] > 1.20, "Trunc3 2Sy must show spurious constructive sign flip"
                a2_trunc = out_s['2Sy'][0]
            else:
                assert out_s['2Sy'][1] < 0.80, "Exact-G 2Sy must restore destructive interference"
                assert D2_m < 0.04, "Exact-G must collapse Dbar2"
                if av == A_V_TAB2_NM:
                    assert a2_trunc / out_s['2Sy'][0] > 3.0, "Exact-G must suppress 2Sy by >3x"

    # ------------------------------------------------------------------
    # SECTION 4: Full Finite-K Multiband H(K) Dispersions & Absorption
    # ------------------------------------------------------------------
    print("\n[4] Full Finite-K Multiband H(K) Dispersions, Bare Masses & 2.15-2.24 eV Spectrum")
    n_fk, L_fk, F_fk, a_fk = 16, 5, 4.5, 16.0
    r_au_fk, r2_w_fk, U_fk = build_radial_grid(n_fk, L_fk, a_fk, npts=320)
    K_grid = np.linspace(0.04, 3.96, 50)
    dK = K_grid[1] - K_grid[0]

    # First check K->0 bare masses for Haken V0=0.539 (Schweiner 2017b Table III benchmark!)
    lams_539 = {}
    for mft in (0, 1):
        sol_b = build_and_solve_finiteK_001(n_fk, L_fk, F_fk, a_fk, mft, V0_eV=0.539, K_grid=None)
        assert sol_b['q1_asym'] < 1e-13 and sol_b['herm_H1'] < 1e-13 and sol_b['max_im'] < 1e-14 and sol_b['sym_H1'] < 1e-13
        V0_f = np.zeros((len(sol_b['basis']), sol_b['ne_k']))
        V0_f[sol_b['idx_e'], :] = sol_b['Ve_k'] @ sol_b['U0_e']
        gp0 = 100.0 * np.einsum('ij,ik,kj->j', V0_f, sol_b['M_green'], V0_f)
        for lbl, E0 in [('1Sy', 2.032), ('2Sy', 2.139), ('1Sg', 2.154)]:
            cand = [i for i, e in enumerate(sol_b['E0_e_eV']) if abs(e - E0) < 0.008 and gp0[i] > 4.0]
            i0 = min(cand, key=lambda idx: abs(sol_b['E0_e_eV'][idx] - E0))
            lams_539[(lbl, mft)] = sol_b['dE2'][i0] * HARTREE_EV * (A0_NM ** 2) * 100.0
    c_mass = HARTREE_EV * (A0_NM ** 2) * 100.0 / 2.0
    print("  Bare K->0 translational masses (Haken V0=0.539, K||[001]; Schweiner 2017b 1Sy: D1=1.727, D3=-0.156, M=2.20 m0):")
    M_bare_map = {}
    for lbl in ('1Sy', '2Sy', '1Sg'):
        l3, l12 = lams_539[(lbl, 0)], lams_539[(lbl, 1)]
        D1 = (l3 + 2 * l12) / 3.0; D3 = (l3 - l12) / 3.0
        Mb = c_mass / D1
        M_bare_map[lbl] = (D1, D3, Mb)
        print(f"    {lbl}: Delta_1={D1:.4f}, Delta_3={D3:+.4f} (10^-14 ueV m^2), M_bare={Mb:.3f} m0")
    assert 2.00 < M_bare_map['1Sy'][2] < 2.25 and M_bare_map['1Sy'][1] < 0
    assert M_bare_map['1Sg'][2] < M_bare_map['1Sy'][2] and M_bare_map['1Sg'][1] > 0  # reversed anisotropy!

    # Now solve full finite-K H(K) across 47 K-points for V0=0.490 (Table III gp/f_rel matched)!
    t_fk = time.time()
    sectors = {}
    for mft, wt in [(0, 1.0 / 3.0), (1, 2.0 / 3.0)]:
        sol = build_and_solve_finiteK_001(n_fk, L_fk, F_fk, a_fk, mft, V0_eV=0.490, K_grid=K_grid)
        Wb, Wv = build_Qz_projection_matrices(sol['basis'], mft, n_fk, L_fk)
        Wb_P = {L: sol['P'].T @ Wb[L] for L in range(L_fk + 1)}
        Wv_P = {L: sol['P'].T @ Wv[L] for L in range(L_fk + 1)}
        sectors[mft] = (sol, Wb_P, Wv_P, wt)
    print(f"  Full finite-K diagonalization ({len(K_grid)} K-pts, both sectors) completed in {time.time() - t_fk:.1f}s.")

    # Verify finite-K re-localization of 1Sg in MFt=1 at K ~ 1.72 nm^-1 (index ~21):
    sol1 = sectors[1][0]
    ik_chk = int(np.argmin(np.abs(K_grid - 1.72)))
    Kb_chk, EK_chk, VK_chk = sol1['res_K'][ik_chk]
    v_reloc = sol1['P'] @ VK_chk[:, 2]  # state #2 in MFt=1 after avoided crossing!
    gp_reloc = 100.0 * float(v_reloc @ sol1['M_green'] @ v_reloc)
    print(f"  Finite-K avoided-crossing check (MFt=1, K={Kb_chk:.2f} nm^-1, st#2): E={EK_chk[2]:.4f} eV, gp={gp_reloc:.1f}% (vs ~33% at K=0)")
    assert gp_reloc > 60.0, f"Expected 1Sg re-localization gp > 60%, got {gp_reloc}"

    dE_shift = 2.0330 - sectors[0][0]['E0_e_eV'][1]
    E1sy_K = {}; V1sy_P = {}
    for mft, idx1 in [(0, 1), (1, 0)]:
        sol = sectors[mft][0]
        E1sy_K[mft] = np.array([EK[idx1] + dE_shift for _, EK, _ in sol['res_K']])
        V1sy_P[mft] = [VK_p[:, idx1] for _, _, VK_p in sol['res_K']]

    def eval_m_P(Wb_P, Wv_P, Gb_r, Gv_r, Q_nm, ah):
        arg = ah * (Q_nm * A0_NM) * r_au_fk
        mb = np.zeros(Wb_P[0].shape[0]); mv = np.zeros(Wv_P[0].shape[0])
        for L in range(L_fk + 1):
            jL = spherical_jn(L, arg)
            mb += Wb_P[L] @ (U_fk[L] @ (r2_w_fk * jL * Gb_r))
            mv += Wv_P[L] @ (U_fk[L] @ (r2_w_fk * jL * Gv_r))
        return mb, mv

    fk_configs = [
        ("Trunc3  (av=1.36, ah=0.500)", False, 0.500, A_V_TAB2_NM, RY_V_TAB2_EV),
        ("Exact-G (av=1.36, Table II)", True,  0.365, A_V_TAB2_NM, RY_V_TAB2_EV),
        ("Exact-G (av=1.72, mu_v=mu_b)",True,  0.365, A_B_NM,      RY_B_EV),
        ("Exact-G (av=2.34, Fig. 1)",   True,  0.365, A_V_FIG1_NM, RY_V_FIG1_EV),
    ]
    E_eval = np.array([2.15, 2.16, 2.17, 2.18, 2.19, 2.20, 2.21, 2.22, 2.23, 2.24])
    sigma_eV = 0.0030

    for c_lbl, use_exG, ah, av, ryv in fk_configs:
        Eg_v = E1S_V_EV + ryv
        q2_f, base_f = [], []
        for E_ in E_EXP3B:
            Gb = G_coulomb_exact_code(r_au_fk, E_, Eg_b, RY_B_EV, A_B_NM) if use_exG else G_truncated_code(r_au_fk, E_, Eg_b, RY_B_EV, A_B_NM)
            Gv = G_coulomb_exact_code(r_au_fk, E_, Eg_v, ryv, av) if use_exG else G_truncated_code(r_au_fk, E_, Eg_v, ryv, av)
            target = E_ - HW3_EV
            vs = 0.0; q2a = 0.0
            for mft, wt in [(0, 1 / 3), (1, 2 / 3)]:
                _, Wb_P, Wv_P, _ = sectors[mft]
                Ek = E1sy_K[mft]; ih = int(np.searchsorted(Ek, target))
                tl = (target - Ek[ih - 1]) / (Ek[ih] - Ek[ih - 1])
                Kb = K_grid[ih - 1] + tl * dK; dEdK = (Ek[ih] - Ek[ih - 1]) / dK
                va, vb = V1sy_P[mft][ih - 1], V1sy_P[mft][ih]
                if np.dot(va, vb) < 0:
                    vb = -vb
                vq = (1 - tl) * va + tl * vb
                mb, mv = eval_m_P(Wb_P, Wv_P, Gb, Gv, Kb, ah)
                vs += wt * prefactor_Qint_um(E_, 1.0, 0.0, Kb) * (Kb ** 2 / dEdK) * float(((mb + mv) @ vq) ** 2)
                q2a += wt * (Kb ** 2)
            base_f.append(vs); q2_f.append(q2a)
        base_f, q2_f = np.array(base_f), np.array(q2_f)
        c1, c0 = np.polyfit(q2_f, np.sqrt(a_fit / base_f), 1)
        D0_f, D2_f = c0, c1 / c0

        # Check FIGS4/FIGS3b 1Sy consistency at 2.09-2.12 eV
        pred_1s_f4 = []
        for E_ in [2.09, 2.10, 2.11, 2.12]:
            Gb = G_coulomb_exact_code(r_au_fk, E_, Eg_b, RY_B_EV, A_B_NM) if use_exG else G_truncated_code(r_au_fk, E_, Eg_b, RY_B_EV, A_B_NM)
            Gv = G_coulomb_exact_code(r_au_fk, E_, Eg_v, ryv, av) if use_exG else G_truncated_code(r_au_fk, E_, Eg_v, ryv, av)
            target = E_ - HW3_EV; s_ = 0.0
            for mft, wt in [(0, 1 / 3), (1, 2 / 3)]:
                _, Wb_P, Wv_P, _ = sectors[mft]
                Ek = E1sy_K[mft]; ih = int(np.searchsorted(Ek, target))
                tl = (target - Ek[ih - 1]) / (Ek[ih] - Ek[ih - 1])
                Kb = K_grid[ih - 1] + tl * dK; dEdK = (Ek[ih] - Ek[ih - 1]) / dK
                va, vb = V1sy_P[mft][ih - 1], V1sy_P[mft][ih]
                if np.dot(va, vb) < 0:
                    vb = -vb
                vq = (1 - tl) * va + tl * vb
                mb, mv = eval_m_P(Wb_P, Wv_P, Gb, Gv, Kb, ah)
                s_ += wt * prefactor_Qint_um(E_, D0_f, D2_f, Kb) * (Kb ** 2 / dEdK) * float(((mb + mv) @ vq) ** 2)
            pred_1s_f4.append(s_)
        cal_1s = float(np.mean(EXP_FIGS4[:4] / np.array(pred_1s_f4)))

        print(f"\n  >>> Finite-K Model: {c_lbl} | D0={D0_f:.3f} eV/nm, Dbar2={D2_f:+.5f} nm^2 | FIGS4/3b 1Sy={cal_1s:.4f}")
        print(f"      {'E(eV)':>5s} | {'1Sy':>7s} {'hi_exc':>7s} {'P+G4':>7s} | {'TOT':>7s} {'EXP':>7s} {'diff':>8s}")
        diffs_15_20 = []
        tot_220 = 0.0
        for E_ in E_eval:
            Gb = G_coulomb_exact_code(r_au_fk, E_, Eg_b, RY_B_EV, A_B_NM) if use_exG else G_truncated_code(r_au_fk, E_, Eg_b, RY_B_EV, A_B_NM)
            Gv = G_coulomb_exact_code(r_au_fk, E_, Eg_v, ryv, av) if use_exG else G_truncated_code(r_au_fk, E_, Eg_v, ryv, av)
            target = E_ - HW3_EV
            a1 = 0.0; ahi = 0.0
            for mft, wt in [(0, 1 / 3), (1, 2 / 3)]:
                sol, Wb_P, Wv_P, _ = sectors[mft]
                idx1 = 1 if mft == 0 else 0
                Ek = E1sy_K[mft]; ih = int(np.searchsorted(Ek, target))
                if 0 < ih < len(K_grid):
                    tl = (target - Ek[ih - 1]) / (Ek[ih] - Ek[ih - 1])
                    Kb = K_grid[ih - 1] + tl * dK; dEdK = (Ek[ih] - Ek[ih - 1]) / dK
                    va, vb = V1sy_P[mft][ih - 1], V1sy_P[mft][ih]
                    if np.dot(va, vb) < 0:
                        vb = -vb
                    vq = (1 - tl) * va + tl * vb
                    mb, mv = eval_m_P(Wb_P, Wv_P, Gb, Gv, Kb, ah)
                    a1 += wt * prefactor_Qint_um(E_, D0_f, D2_f, Kb) * (Kb ** 2 / dEdK) * float(((mb + mv) @ vq) ** 2)
                for Kb, EK, VK_p in sol['res_K']:
                    EK_hi = EK[idx1 + 1:] + dE_shift
                    ms = np.abs(EK_hi - target) < 4.5 * sigma_eV
                    if not np.any(ms):
                        continue
                    mb, mv = eval_m_P(Wb_P, Wv_P, Gb, Gv, Kb, ah)
                    a2s = ((mb + mv) @ VK_p[:, idx1 + 1:][:, ms]) ** 2
                    g = np.exp(-0.5 * ((EK_hi[ms] - target) / sigma_eV) ** 2) / (math.sqrt(2 * math.pi) * sigma_eV)
                    ahi += wt * prefactor_Qint_um(E_, D0_f, D2_f, Kb) * (Kb ** 2 * dK) * float(np.dot(a2s, g))
            aP = float(np.interp(E_, E_FIGS4, P_ABS_FIGS4))
            dEg4 = max(E_ - 0.0821 - 2.033, 0.0)
            ag4 = 6.56e-7 * (math.sqrt(2 * 2.61 * M0 * dEg4 * E_CH) / HBAR) * 1e-6 if dEg4 > 0 else 0.0
            exp_ = float(np.interp(E_, E_FIGS4, EXP_FIGS4))
            tot = a1 + ahi + aP + ag4
            print(f"      {E_:5.2f} | {a1:7.5f} {ahi:7.5f} {aP+ag4:7.5f} | {tot:7.5f} {exp_:7.5f} {tot-exp_:+8.5f}")
            if 2.15 <= E_ <= 2.201:
                diffs_15_20.append(abs(tot - exp_))
            if abs(E_ - 2.20) < 1e-6:
                tot_220 = tot
        mae_15_20 = float(np.mean(diffs_15_20))
        print(f"      MAE(2.15-2.20 eV) = {mae_15_20:.5f} um^-1")
        if not use_exG:
            assert tot_220 / 0.03556 > 1.50, "Trunc3 must severely overshoot at 2.20 eV"
        elif av == A_V_FIG1_NM:
            assert mae_15_20 < 0.0015, f"Fig. 1 Exact-G MAE too large: {mae_15_20}"
            assert abs(cal_1s - 1.0) < 0.02, f"FIGS4/3b 1Sy mismatch: {cal_1s}"

    print("\n" + "=" * 78)
    print(f"ALL CHECKS AND ASSERTIONS PASSED! Total runtime: {time.time() - t0:.1f}s")
    print("=" * 78)

if __name__ == '__main__':
    main()
