#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-009939 (PC-9939):
  "Phonon-assisted absorption into the mixed yellow 2S and green 1S exciton states of Cu2O"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no external files).
Runtime: ~100-110 seconds on a standard workstation.

What this script verifies and reproduces:
  1. Algebraic, Green's-function, matrix-element, and O_h symmetry unit tests:
     - Coulomb-Sturmian radial overlaps, Yukawa integrals, P^(2) Hermiticity, Q^(1) symmetry
     - Exact Edmonds Wigner-Eckart phase check on ang_T2_0, ang_P1T2_0, ang_P1_IS (<1e-14)
     - Gauge-invariant spin-singlet projection operator identity (J=3/2 vs J=1/2 ratio = -sqrt(2))
     - Closed-form Whittaker Coulomb Green's function (H_s - E) G_s(0, r; E) = delta^(3)(r),
       spectral decomposition (bound vs continuum at x=0.3, 2.5), and 2Sy overlap sign flip
     - Cartesian 6x6 verification of finite-K H_1 and H_2 (Schweiner et al. PRB 96, 245202, 2017)
     - Exact O_h cubic-harmonic quadrature weights (10/35, 16/35, 9/35) on K_0, K_4, K_6 (<1e-15)
     - Exact C4z/C2v/C3v commutation & blocked-vs-unblocked amplitude identity on [001],[110],[111]
     - Recovery of Schone, Stolz & Naka (2017) Eq. (12) on pure hydrogenic 1Sy, 2Sy, 1Sg (<1e-7)
     - Fermi's Golden Rule Q-integral prefactor identity vs Schone Eq. (12)
  2. Unmixed hydrogenic baselines across ALL combinations of:
     - Intermediate Green's function: Truncated n'=1..3 vs Full Coulomb Green's function G_C
     - Mass-partition parameter: alpha_h = 0.500 (Schone Eq. 4) vs alpha_h = 0.365 (m_h/(m_e+m_h))
     - Violet Bohr radius: a_v in {1.36 (Tab. II), 1.72 (mu_v=mu_b), 2.34 (Fig. 1)} nm
     with an independent D_{3;68}(Q) refit to the 2 K 1Sy spectrum (FIGS3b) for EVERY combination,
     plus forensic check of Schone et al. (2017) Fig. 5 (FIGS4.pdf, 1.64x green/yellow ratio).
  3. Full K=0 multiband exciton calculation (Schweiner et al. PRB 95, 195201, 2017):
     - Reproduces Table III/IV energies, green fractions (total and L=0), 2S ortho/para inversion, f_rel
     - Evaluates coherent blue (J=1/2) + violet (J=3/2) Gamma_3^- phonon-assisted amplitudes across
       Haken (V0=0.490, 0.539) and Pollmann-Buttner (V0=0.694) potentials vs MATCHED unmixed baselines
     - Explicit state-by-state green spectral-weight sum rule & Gamma_3^- absorption decomposition
       across 1Sy, 2Sy, 1Sg, 3Sy, 3Dy, 4Sy, 4Dy, higher n>=5 bound states, and yellow continuum
  4. Full 3D finite-K multiband H(K) = H_0 + (hbar K) H_1(K_hat) + (hbar K)^2 H_2(K_hat) across
     [001], [110], [111] with exact O_h cubic-harmonic directional integration (w=10/35, 16/35, 9/35):
     - Cross-checks coupled-basis vs Cartesian [001] eigenvalues (<1e-12 eV) and |A|^2 (<1e-11)
     - Computes full 3D K->0 cubic invariants (Delta_1, Delta_3, Delta_5) with [110] consistency <1e-11
     - Demonstrates avoided-crossing re-localization of 1Sg across [001], [110], [111]
     - Compares [001]-only, [110]-only, [111]-only, and 3D cubic-averaged spectra (Trunc3 vs Full-G_C
       at fixed alpha_h=0.500 and 0.365) against 2 K experiment and matched unmixed Full-G_C, plus
       finite-K 3D state/manifold absorption decomposition at 2.18, 2.20, 2.22 eV.
  5. Coordinate-gauge invariance (matched alpha'=0.365 vs 0.500 vs mismatched) and
     Single-Stage Method B (d_sigma, sigma=0.50a) sensitivity check at K=0 and finite K.
  6. Multiband blue/violet intermediate Hamiltonian H_int^MB & resolvent G_int^MB(0, r; hw):
     - Calibrates single Gamma_8^- electron mass m_e2 to Ry_b = 56.0 meV under Pure Coulomb (eps0=7.5),
       Two-LO-phonon Haken, and Pollmann-Buttner screening using the same Suzuki-Hensel valence parameters
     - Zero-free-parameter prediction of Violet 1S (pure J=3/2 bound E_1Sv, Ry_v, a_v^MB = (2/3)<r>
       and full coupled 6-band autoionizing Fano resonance E_res, Gamma via complex-coordinate rotation)
     - Inverse calibration explaining why Table II a_v=1.36 nm and Fig. 1 E_1Sv=2.715 eV cannot arise
       from the Gamma_7^+/Gamma_8^+ valence bands alone under a single spherical m_e2
     - Resolvent verification: time-reversal symmetry (<1e-12), hydrogenic limit vs closed-form Whittaker
       G_C (<0.01% at Q=0, <0.1% at Q=1.25 nm^-1), basis convergence (n=22, 26, 30), and completeness
       sum rule (ratio=1.000000 across all 22 bound Gamma_5^+ states)
     - Full K=0 multiband-intermediate absorption (quantifying the intermediate D-wave L'>=2 boost) and
       3D finite-K multiband-intermediate 2.15-2.24 eV spectra (single-m_e2 & split-mass 56/41 meV).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import math
import time
import numpy as np
from scipy.linalg import eigh, expm
from scipy.optimize import brentq
from scipy.sparse.linalg import eigs
from scipy.special import eval_genlaguerre, gamma as sp_gamma, hyperu, spherical_jn, sph_harm_y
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
# (and Schweiner et al. 2017b PRB 96, 245202 / arXiv:1711.04482 Table I with Eg=2.17208 eV)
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

AV_CONFIGS = [
    ("1.36", A_V_TAB2_NM, RY_V_TAB2_EV, "Table II"),
    ("1.72", A_B_NM,      RY_B_EV,      "mu_v=mu_b"),
    ("2.34", A_V_FIG1_NM, RY_V_FIG1_EV, "Fig. 1"),
]

# Digitized 2 K experimental absorption data from lossless RGB bitmaps embedded in
# arXiv:1705.09521 (FIGS3.pdf panel b: 160 um slab; FIGS4.pdf / Fig. 5: 10 um melt-grown film).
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
# 1. Angular Momentum Algebra (Wigner 3j, 6j, 9j, Clebsch-Gordan)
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
# 2. Coulomb-Sturmian Radial Basis & Radial Matrix Elements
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
    """Gauss-Laguerre radial matrix elements for Coulomb-Sturmian functions (alpha=1)."""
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
        """<Np Lp || P^(2) || N L> from Schweiner et al. (2016) arXiv:1604.00492 App. D."""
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
        """<Np Lp || nabla^(1) || N L> so <Np Lp || P^(1) || N L> = (-i) * Q1_mat."""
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
    j32_L0 = np.array([1.0 if (b[2] > 1.0 and b[1] == 0) else 0.0 for b in basis])
    M_green = M * np.outer(j32, j32)
    M_green_L0 = M * np.outer(j32_L0, j32_L0)
    tpa_vec = np.zeros(nb)
    for i, (N, L, J, F, Ft, MFt) in enumerate(basis):
        if L == 0 and Ft == 1 and MFt == 0:
            tpa_vec[i] = (math.sqrt(1 / 3) if J < 1 else -math.sqrt(2 / 3)) / math.sqrt(math.pi * alpha_au ** 3)
    return E_eV, evecs, M, M_green, M_green_L0, tpa_vec, basis, rc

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
        # Edmonds Eq. (7.1.8) phase: (-1)^(Ftp-MFtp) * (-1)^(Fp+0.5+Ft+2) * (-1)^(L+J+Fp+2)
        ph = (-1) ** int(round(Ftp - MFtp + Fp + 0.5 + Ft + L + J + Fp))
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
# 4. Intermediate Green's Functions (Closed-Form Whittaker & Truncated n'=1..3)
# ==============================================================================
def R_hyd_S(n, r, a):
    x = r / (n * a)
    if n == 1:
        return 2.0 / (a ** 1.5) * np.exp(-x)
    if n == 2:
        return 1.0 / (math.sqrt(2.0) * a ** 1.5) * (1.0 - x) * np.exp(-x)
    if n == 3:
        return 2.0 / (3.0 * math.sqrt(3.0) * a ** 1.5) * (1.0 - 2.0 * x + (2.0 / 3.0) * x * x) * np.exp(-x)
    # General n >= 1
    z = 2.0 * x
    return 2.0 / ((n * a) ** 1.5) * np.exp(-x) * eval_genlaguerre(n - 1, 1, z) / n

def G_coulomb_full_code(r_au, E_eV, Eg_eV, Ry_eV, a_nm):
    """Closed-form hydrogenic Coulomb Green's function (all bound n'=1..inf + continuum)."""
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

# High-precision radial quadrature grid for unmixed hydrogenic integrals (au)
_TG, _WG = leggauss(320)
_UG = 0.5 * (_TG + 1.0); _WUG = 0.5 * _WG
_R_AU_U = 25.0 * _UG / (1.0 - _UG)
_R2W_AU_U = (_R_AU_U ** 2) * _WUG * 25.0 / ((1.0 - _UG) ** 2)

def eval_unmixed_hyd_c2(E_eV, q_nm, n_fin, a_f_nm, is_green, use_fullG, av_nm, ryv_eV, ah):
    """Unmixed hydrogenic |F|^2 (with factor 2 for green) using either Full-G_C or Trunc3."""
    Rf = R_hyd_S(n_fin, _R_AU_U, a_f_nm / A0_NM)
    j0 = spherical_jn(0, ah * (q_nm * A0_NM) * _R_AU_U)
    if not is_green:
        Eg_i = E1S_B_EV + RY_B_EV
        G = G_coulomb_full_code(_R_AU_U, E_eV, Eg_i, RY_B_EV, A_B_NM) if use_fullG \
            else G_truncated_code(_R_AU_U, E_eV, Eg_i, RY_B_EV, A_B_NM)
        mult = 1.0
    else:
        Eg_i = E1S_V_EV + ryv_eV
        G = G_coulomb_full_code(_R_AU_U, E_eV, Eg_i, ryv_eV, av_nm) if use_fullG \
            else G_truncated_code(_R_AU_U, E_eV, Eg_i, ryv_eV, av_nm)
        mult = 2.0
    F = float(np.dot(_R2W_AU_U, Rf * G * j0))
    return mult * (F ** 2), F

def alpha_unmixed_hyd(E_eV, E_th, M_m0, n_fin, a_f_nm, is_green, use_fullG, av_nm, ryv_eV, ah, D0, Dbar2):
    dE = E_eV - HW3_EV - E_th
    if dE <= 0.0:
        return 0.0
    q_nm = math.sqrt(2.0 * M_m0 * M0 * dE * E_CH) / HBAR * 1e-9
    c2, _ = eval_unmixed_hyd_c2(E_eV, q_nm, n_fin, a_f_nm, is_green, use_fullG, av_nm, ryv_eV, ah)
    return alpha_prefactor_um(E_eV, M_m0, q_nm, D0, Dbar2, g_mu=3) * c2

# ==============================================================================
# 4B. Cartesian 3D Finite-K Engine (C4z / C2v / C3v Blocking) & Method B Solver
# ==============================================================================
_HOLE_JZ = np.array([1.5, 0.5, 0.5, -0.5, -0.5, -1.5])
_SE_Z = np.array([0.5, -0.5])
_HBAR2_2M0_1E14 = 0.5 * HARTREE_EV * 1e6 * (A0_NM * 1e-9) ** 2 * 1e14
_AU_TO_1E14 = 2.0 * _HBAR2_2M0_1E14

def _cg_L_1(L, M, mu, Lp):
    Mp = M + mu
    if abs(Mp) > Lp:
        return 0.0
    if Lp == L + 1:
        if mu == 0:
            return math.sqrt(((L + 1) ** 2 - M ** 2) / ((2 * L + 1) * (L + 1)))
        if mu == 1:
            return math.sqrt((L + M + 1) * (L + M + 2) / ((2 * L + 1) * (2 * L + 2)))
        if mu == -1:
            return math.sqrt((L - M + 1) * (L - M + 2) / ((2 * L + 1) * (2 * L + 2)))
    elif Lp == L - 1 and L >= 1:
        if mu == 0:
            return -math.sqrt((L ** 2 - M ** 2) / (L * (2 * L + 1)))
        if mu == 1:
            return math.sqrt((L - M - 1) * (L - M) / (2 * L * (2 * L + 1)))
        if mu == -1:
            return math.sqrt((L + M - 1) * (L + M) / (2 * L * (2 * L + 1)))
    return 0.0

def _grad_sph_coeffs(L, M, mu):
    cp = math.sqrt((L + 1) / (2 * L + 3)) * _cg_L_1(L, M, mu, L + 1)
    cm = -math.sqrt(L / (2 * L - 1)) * _cg_L_1(L, M, mu, L - 1) if L >= 1 else 0.0
    return cp, cm

def build_spin_ops(params=PARAMS_SCHWEINER):
    Ip = math.sqrt(2.0) * np.array([[0, 1, 0], [0, 0, 1], [0, 0, 0]], dtype=complex)
    Im = Ip.T.conj()
    I_vec = [0.5 * (Ip + Im), (Ip - Im) / (2j), np.diag([1.0, 0.0, -1.0]).astype(complex)]
    S_vec = [
        0.5 * np.array([[0, 1], [1, 0]], dtype=complex),
        0.5 * np.array([[0, -1j], [1j, 0]], dtype=complex),
        0.5 * np.array([[1, 0], [0, -1]], dtype=complex),
    ]
    I6 = [np.kron(I_vec[a], np.eye(2)) for a in range(3)]
    S6 = [np.kron(np.eye(3), S_vec[a]) for a in range(3)]
    Id6 = np.eye(6, dtype=complex)
    I_dot_S = sum(I6[a] @ S6[a] for a in range(3))
    P_green = (2.0 / 3.0) * (Id6 + I_dot_S)
    P_yellow = Id6 - P_green
    H_so = (params['Delta'] / HARTREE_EV) * P_green

    g1, g2, g3 = params['gamma1'], params['gamma2'], params['gamma3']
    e1, e2, e3 = params['eta1'], params['eta2'], params['eta3']
    W = [[None] * 3 for _ in range(3)]
    for a in range(3):
        for b in range(3):
            if a == b:
                W[a][a] = 0.5 * ((g1 + 4 * g2) * Id6 + 2 * (e1 + 2 * e2) * I_dot_S
                                 - 6 * g2 * (I6[a] @ I6[a]) - 12 * e2 * (I6[a] @ S6[a]))
            else:
                ac_I = 0.5 * (I6[a] @ I6[b] + I6[b] @ I6[a])
                W[a][b] = 0.5 * (-6 * g3 * ac_I - 6 * e3 * (I6[a] @ S6[b] + I6[b] @ S6[a]))

    Se12 = [np.kron(Id6, S_vec[a]) for a in range(3)]
    Sh12 = [np.kron(S6[a], np.eye(2)) for a in range(3)]
    I12 = [np.kron(I6[a], np.eye(2)) for a in range(3)]
    Id12 = np.eye(12, dtype=complex)
    P_singlet12 = 0.25 * Id12 - sum(Se12[a] @ Sh12[a] for a in range(3))
    P_y12 = np.kron(P_yellow, np.eye(2, dtype=complex))
    P_g12 = np.kron(P_green, np.eye(2, dtype=complex))
    Jspin12 = [I12[a] + Sh12[a] + Se12[a] for a in range(3)]

    sing = {}
    for idx_I, m_I in enumerate([+1, 0, -1]):
        v = np.zeros(12, dtype=complex)
        v[(idx_I * 2 + 0) * 2 + 1] = +1.0 / math.sqrt(2.0)
        v[(idx_I * 2 + 1) * 2 + 0] = -1.0 / math.sqrt(2.0)
        sing[m_I] = v
    sing_cart = {
        "xy": sing[0],
        "yz": (-sing[+1] + sing[-1]) / math.sqrt(2.0),
        "zx": (1j / math.sqrt(2.0)) * (sing[+1] + sing[-1]),
    }
    sy_vec = {k: math.sqrt(3.0) * (P_y12 @ v) for k, v in sing_cart.items()}
    sg_vec = {k: math.sqrt(3.0) * (P_g12 @ v) for k, v in sing_cart.items()}
    return dict(
        Id6=Id6, I6=I6, S6=S6, I_dot_S=I_dot_S, P_green=P_green, P_yellow=P_yellow,
        H_so=H_so, W=W, Id12=Id12, P_singlet12=P_singlet12, P_y12=P_y12, P_g12=P_g12,
        Jspin12=Jspin12, sing_cart=sing_cart, sy_vec=sy_vec, sg_vec=sg_vec,
    )

class CartBasis:
    """Orthonormalized Coulomb-Sturmian Cartesian basis with exact O_h symmetry operators."""
    def __init__(self, n_max, L_max, alpha_au, params=PARAMS_SCHWEINER, potential='H'):
        self.n_max = n_max
        self.L_max = L_max
        self.L_list = list(range(L_max + 1))
        self.alpha = float(alpha_au)
        self.params = params
        self.potential = potential

        nq = n_max + 14
        x_gl, w_gl = laggauss(nq)
        self.x_gl, self.w_gl = x_gl, w_gl
        jac_r2 = (0.5 * self.alpha) ** 3 * (x_gl ** 2) * w_gl
        jac_r1 = (0.5 * self.alpha) ** 2 * x_gl * w_gl

        me, g1 = params['me'], params['gamma1']
        hw1, hw2 = params['hw_LO1'] / HARTREE_EV, params['hw_LO2'] / HARTREE_EV
        rho_e1, rho_h1 = math.sqrt(1.0 / (2.0 * me * hw1)), math.sqrt(g1 / (2.0 * hw1))
        rho_e2, rho_h2 = math.sqrt(1.0 / (2.0 * me * hw2)), math.sqrt(g1 / (2.0 * hw2))
        ie1 = 1.0 / params['eps_b1'] - 1.0 / params['eps_s1']
        ie2 = 1.0 / params['eps_b2'] - 1.0 / params['eps_s2']
        if potential == 'H':
            yukawa = [(0.5 * ie1, rho_h1), (0.5 * ie1, rho_e1), (0.5 * ie2, rho_h2), (0.5 * ie2, rho_e2)]
        else:
            ch = 1.0 / (1.0 - me * g1); ce = -me * g1 * ch
            yukawa = [(ie1 * ch, rho_h1), (ie1 * ce, rho_e1), (ie2 * ch, rho_h2), (ie2 * ce, rho_e2)]

        self.N_per_L, self.C_L = {}, {}
        self.U_tilde, self.Dp_tilde, self.Dm_tilde, self.U0_tilde = {}, {}, {}, {}
        self.V_rad = {}
        for L in self.L_list:
            NL = n_max - L
            self.N_per_L[L] = NL
            U_raw = np.zeros((NL, nq))
            Dp_raw = np.zeros((NL, nq))
            Dm_raw = np.zeros((NL, nq)) if L >= 1 else None
            U0_raw = np.zeros(NL) if L == 0 else None
            for N in range(NL):
                pref = math.exp(math.log(2.0) - 1.5 * math.log(self.alpha)
                                + 0.5 * (math.lgamma(N + 1) - math.log(N + L + 1) - math.lgamma(N + 2 * L + 2)))
                LN = eval_genlaguerre(N, 2 * L + 1, x_gl)
                dLN = -eval_genlaguerre(N - 1, 2 * L + 2, x_gl) if N >= 1 else np.zeros_like(x_gl)
                xL = x_gl ** L
                U_raw[N] = pref * xL * LN
                Dp_raw[N] = (2.0 / self.alpha) * pref * xL * (-0.5 * LN + dLN)
                if L >= 1:
                    Dm_raw[N] = Dp_raw[N] + (2.0 / self.alpha) * (2 * L + 1) * pref * (x_gl ** (L - 1)) * LN
                if L == 0:
                    U0_raw[N] = pref * (N + 1)
            S = (U_raw * jac_r2) @ U_raw.T
            ev, vec = eigh(0.5 * (S + S.T))
            C = (vec / np.sqrt(ev)) @ vec.T
            self.C_L[L] = C
            Ut = C.T @ U_raw
            self.U_tilde[L] = Ut
            self.Dp_tilde[L] = C.T @ Dp_raw
            self.Dm_tilde[L] = C.T @ Dm_raw if L >= 1 else None
            if L == 0:
                self.U0_tilde[0] = C.T @ U0_raw

            V_mat = -(1.0 / params['eps_s1']) * ((Ut * jac_r1) @ Ut.T)
            for coeff, rho_m in yukawa:
                beta_y = 2.0 / self.alpha + 1.0 / rho_m
                x_y = (2.0 / self.alpha) * (x_gl / beta_y)
                U_y = np.zeros((NL, nq))
                for N in range(NL):
                    pref = math.exp(math.log(2.0) - 1.5 * math.log(self.alpha)
                                    + 0.5 * (math.lgamma(N + 1) - math.log(N + L + 1) - math.lgamma(N + 2 * L + 2)))
                    U_y[N] = pref * (x_y ** L) * eval_genlaguerre(N, 2 * L + 1, x_y)
                Ut_y = C.T @ U_y
                V_mat -= coeff * ((Ut_y * ((x_gl / beta_y ** 2) * w_gl)) @ Ut_y.T)
            self.V_rad[L] = 0.5 * (V_mat + V_mat.T)

        self.LM_list, self.LM_slice = [], {}
        idx = 0
        for L in self.L_list:
            NL = self.N_per_L[L]
            for M in range(-L, L + 1):
                self.LM_list.append((L, M))
                self.LM_slice[(L, M)] = slice(idx, idx + NL)
                idx += NL
        self.n_spatial = idx
        self.L_arr = np.zeros(idx, dtype=int)
        self.M_arr = np.zeros(idx, dtype=int)
        for (L, M) in self.LM_list:
            sl = self.LM_slice[(L, M)]
            self.L_arr[sl] = L; self.M_arr[sl] = M

        rad_U_Dp, rad_U_Dm, rad_Dp_Dp, rad_Dm_Dm, rad_Dp_Dm, rad_Dm_Dp = {}, {}, {}, {}, {}, {}
        for L in self.L_list:
            rad_Dp_Dp[L] = (self.Dp_tilde[L] * jac_r2) @ self.Dp_tilde[L].T
            if L >= 1:
                rad_Dm_Dm[L] = (self.Dm_tilde[L] * jac_r2) @ self.Dm_tilde[L].T
            if L + 1 in self.N_per_L:
                rad_U_Dp[(L + 1, L)] = (self.U_tilde[L + 1] * jac_r2) @ self.Dp_tilde[L].T
            if L - 1 in self.N_per_L:
                rad_U_Dm[(L - 1, L)] = (self.U_tilde[L - 1] * jac_r2) @ self.Dm_tilde[L].T
            if L - 2 in self.N_per_L and L >= 2:
                rad_Dp_Dm[(L - 2, L)] = (self.Dp_tilde[L - 2] * jac_r2) @ self.Dm_tilde[L].T
            if L + 2 in self.N_per_L:
                rad_Dm_Dp[(L + 2, L)] = (self.Dm_tilde[L + 2] * jac_r2) @ self.Dp_tilde[L].T

        ns = self.n_spatial
        self.V_pot = np.zeros((ns, ns), dtype=complex)
        for (L, M) in self.LM_list:
            sl = self.LM_slice[(L, M)]
            self.V_pot[sl, sl] = self.V_rad[L]

        grad_sph = {mu: np.zeros((ns, ns), dtype=complex) for mu in (-1, 0, +1)}
        for (L, M) in self.LM_list:
            sl = self.LM_slice[(L, M)]
            for mu in (-1, 0, +1):
                cp, cm = _grad_sph_coeffs(L, M, mu)
                if cp != 0.0 and (L + 1, M + mu) in self.LM_slice:
                    grad_sph[mu][self.LM_slice[(L + 1, M + mu)], sl] += cp * rad_U_Dp[(L + 1, L)]
                if cm != 0.0 and (L - 1, M + mu) in self.LM_slice:
                    grad_sph[mu][self.LM_slice[(L - 1, M + mu)], sl] += cm * rad_U_Dm[(L - 1, L)]

        gg_sph = {(mup, mu): np.zeros((ns, ns), dtype=complex) for mup in (-1, 0, +1) for mu in (-1, 0, +1)}
        for (L, M) in self.LM_list:
            sl = self.LM_slice[(L, M)]
            for mu in (-1, 0, +1):
                cp, cm = _grad_sph_coeffs(L, M, mu)
                for mup in (-1, 0, +1):
                    Mp = M + mu - mup
                    if cp != 0.0:
                        if abs(Mp) <= L and (L, Mp) in self.LM_slice:
                            cpp, _ = _grad_sph_coeffs(L, Mp, mup)
                            if cpp != 0.0:
                                gg_sph[(mup, mu)][self.LM_slice[(L, Mp)], sl] += cpp * cp * rad_Dp_Dp[L]
                        if (L + 2, Mp) in self.LM_slice:
                            _, cmp_ = _grad_sph_coeffs(L + 2, Mp, mup)
                            if cmp_ != 0.0:
                                gg_sph[(mup, mu)][self.LM_slice[(L + 2, Mp)], sl] += cmp_ * cp * rad_Dm_Dp[(L + 2, L)]
                    if cm != 0.0:
                        if abs(Mp) <= L and (L, Mp) in self.LM_slice:
                            _, cmp_ = _grad_sph_coeffs(L, Mp, mup)
                            if cmp_ != 0.0:
                                gg_sph[(mup, mu)][self.LM_slice[(L, Mp)], sl] += cmp_ * cm * rad_Dm_Dm[L]
                        if L >= 2 and (L - 2, Mp) in self.LM_slice:
                            cpp, _ = _grad_sph_coeffs(L - 2, Mp, mup)
                            if cpp != 0.0:
                                gg_sph[(mup, mu)][self.LM_slice[(L - 2, Mp)], sl] += cpp * cm * rad_Dp_Dm[(L - 2, L)]

        inv_s2 = 1.0 / math.sqrt(2.0)
        T = [
            {+1: -inv_s2, 0: 0.0, -1: +inv_s2},
            {+1: +1j * inv_s2, 0: 0.0, -1: +1j * inv_s2},
            {+1: 0.0, 0: 1.0, -1: 0.0},
        ]
        self.p_cart = [-1j * sum(T[a][mu] * grad_sph[mu] for mu in (-1, 0, +1) if T[a][mu] != 0.0) for a in range(3)]
        self.pp_cart = [[None] * 3 for _ in range(3)]
        for a in range(3):
            for b in range(3):
                mat = np.zeros((ns, ns), dtype=complex)
                for mup in (-1, 0, +1):
                    if T[a][mup] == 0:
                        continue
                    for mu in (-1, 0, +1):
                        if T[b][mu] == 0:
                            continue
                        mat += np.conj(T[a][mup]) * T[b][mu] * gg_sph[(mup, mu)]
                self.pp_cart[a][b] = mat

        self.L_mat = {}
        for L in self.L_list:
            dm = 2 * L + 1
            Lx = np.zeros((dm, dm), dtype=complex)
            Ly = np.zeros((dm, dm), dtype=complex)
            Lz = np.zeros((dm, dm), dtype=complex)
            for im, M in enumerate(range(-L, L + 1)):
                Lz[im, im] = M
                if M + 1 <= L:
                    val = math.sqrt(L * (L + 1) - M * (M + 1))
                    Lx[im + 1, im] = 0.5 * val; Ly[im + 1, im] = -0.5j * val
                if M - 1 >= -L:
                    val = math.sqrt(L * (L + 1) - M * (M - 1))
                    Lx[im - 1, im] = 0.5 * val; Ly[im - 1, im] = +0.5j * val
            self.L_mat[L] = (Lx, Ly, Lz)

    def build_oh_spatial_op(self, axis, theta, include_inv=False):
        ax = np.array(axis, dtype=float); ax /= np.linalg.norm(ax)
        U = np.zeros((self.n_spatial, self.n_spatial), dtype=complex)
        for L in self.L_list:
            NL = self.N_per_L[L]
            Lx, Ly, Lz = self.L_mat[L]
            UL = expm(-1j * theta * (ax[0] * Lx + ax[1] * Ly + ax[2] * Lz))
            if include_inv and (L % 2 == 1):
                UL = -UL
            for i1, M1 in enumerate(range(-L, L + 1)):
                sl1 = self.LM_slice[(L, M1)]
                for i2, M2 in enumerate(range(-L, L + 1)):
                    if abs(UL[i1, i2]) > 1e-15:
                        sl2 = self.LM_slice[(L, M2)]
                        U[sl1, sl2] = UL[i1, i2] * np.eye(NL)
        return U

    def build_radial_eval(self, r_au):
        rho = r_au / self.alpha
        x = 2.0 * rho
        mask = rho < 300.0
        xm = x[mask]; rm = rho[mask]
        Ut_grid = {}
        for L in self.L_list:
            NL = self.N_per_L[L]
            U_raw = np.zeros((NL, len(r_au)))
            for N in range(NL):
                pref = math.exp(math.log(2.0) - 1.5 * math.log(self.alpha)
                                + 0.5 * (math.lgamma(N + 1) - math.log(N + L + 1) - math.lgamma(N + 2 * L + 2)))
                U_raw[N, mask] = pref * (xm ** L) * np.exp(-rm) * eval_genlaguerre(N, 2 * L + 1, xm)
            Ut_grid[L] = self.C_L[L].T @ U_raw
        return Ut_grid

    def build_d_sigma(self, sigma_au, L0_only=False):
        Dmat = np.zeros((self.n_spatial, self.n_spatial), dtype=complex)
        x_gl, w_gl = self.x_gl, self.w_gl
        beta = 2.0 / self.alpha + 1.0 / sigma_au
        x_y = (2.0 / self.alpha) * (x_gl / beta)
        jac = (x_gl ** 2 / (beta ** 3)) * w_gl / (8.0 * math.pi * sigma_au ** 3)
        Ls = [0] if L0_only else self.L_list
        for L in Ls:
            NL = self.N_per_L[L]
            U_y = np.zeros((NL, len(x_gl)))
            for N in range(NL):
                pref = math.exp(math.log(2.0) - 1.5 * math.log(self.alpha)
                                + 0.5 * (math.lgamma(N + 1) - math.log(N + L + 1) - math.lgamma(N + 2 * L + 2)))
                U_y[N] = pref * (x_y ** L) * eval_genlaguerre(N, 2 * L + 1, x_y)
            Ut_y = self.C_L[L].T @ U_y
            M_L = (Ut_y * jac) @ Ut_y.T
            M_L = 0.5 * (M_L + M_L.T)
            for M in range(-L, L + 1):
                sl = self.LM_slice[(L, M)]
                Dmat[sl, sl] = M_L
        return Dmat

def get_F_projector_6(sp, ho, F_max):
    I6, S6 = ho['I6'], ho['S6']
    Jx, Jy, Jz = I6[0] + S6[0], I6[1] + S6[1], I6[2] + S6[2]
    J2 = Jx @ Jx + Jy @ Jy + Jz @ Jz
    ns = sp.n_spatial
    Q_blocks = []
    for L in sp.L_list:
        NL = sp.N_per_L[L]
        dm = 2 * L + 1
        Lx, Ly, Lz = sp.L_mat[L]
        F2_ang = L * (L + 1) * np.eye(dm * 6) + np.kron(np.eye(dm), J2) \
                 + 2 * (np.kron(Lx, Jx) + np.kron(Ly, Jy) + np.kron(Lz, Jz))
        ev, vec = np.linalg.eigh(0.5 * (F2_ang + F2_ang.T.conj()))
        Fv = -0.5 + np.sqrt(0.25 + np.maximum(ev, 0.0))
        keep = np.where(Fv <= F_max + 0.05)[0]
        if len(keep) == 0:
            continue
        vec_k = vec[:, keep]
        Q_L = np.zeros((ns * 6, NL * len(keep)), dtype=complex)
        for im, M in enumerate(range(-L, L + 1)):
            sl = sp.LM_slice[(L, M)]
            for r_i in range(NL):
                s_idx = sl.start + r_i
                for h_i in range(6):
                    Q_L[s_idx * 6 + h_i, r_i * len(keep):(r_i + 1) * len(keep)] = vec_k[im * 6 + h_i, :]
        Q_blocks.append(Q_L)
    return np.hstack(Q_blocks)

def _pbasis_eo(Ph_e, Ph_o, odd_L_slices=None):
    """Fast block-diagonal Hermitian projector basis extraction on even and odd (by L) subspaces."""
    ev_e, vc_e = eigh(0.5 * (Ph_e + Ph_e.T.conj()))
    Be = vc_e[:, ev_e > 0.5]
    ne, no = Ph_e.shape[0], Ph_o.shape[0]
    if odd_L_slices is None:
        ev_o, vc_o = eigh(0.5 * (Ph_o + Ph_o.T.conj()))
        Bo = vc_o[:, ev_o > 0.5]
    else:
        bo_cols = []
        for s0, s1 in odd_L_slices:
            sub = Ph_o[s0:s1, s0:s1]
            ev_s, vc_s = eigh(0.5 * (sub + sub.T.conj()))
            keep = vc_s[:, ev_s > 0.5]
            if keep.shape[1] > 0:
                blk = np.zeros((no, keep.shape[1]), dtype=complex)
                blk[s0:s1, :] = keep
                bo_cols.append(blk)
        Bo = np.hstack(bo_cols)
    B = np.zeros((ne + no, Be.shape[1] + Bo.shape[1]), dtype=complex)
    B[:ne, :Be.shape[1]] = Be
    B[ne:, Be.shape[1]:] = Bo
    return B

def build_twostage_3d_model(n_fk=16, L_fk=5, F_fk=4.5, a_fk=16.0, V0_eV=0.490, ah_cm=None, potential='H', params=PARAMS_SCHWEINER, build_blocks=True):
    ho = build_spin_ops(params)
    me, g1 = params['me'], params['gamma1']
    if ah_cm is None:
        ah_cm = 1.0 / (1.0 + me * g1)
    Vuc_au = (params['a_nm'] / A0_NM) ** 3

    sp = CartBasis(n_fk, L_fk, a_fk, params, potential)
    ns = sp.n_spatial
    ev_sp = np.array([i for i in range(ns) if sp.L_arr[i] % 2 == 0])
    od_sp = np.array([i for i in range(ns) if sp.L_arr[i] % 2 == 1])
    ns_e, ns_o = len(ev_sp), len(od_sp)

    def build_H0_6(sp_idx):
        m = len(sp_idx)
        H = np.zeros((m, 6, m, 6), dtype=complex)
        idx = np.arange(m)
        H[idx, :, idx, :] += ho['H_so'][None, :, :]
        Vp = sp.V_pot[np.ix_(sp_idx, sp_idx)]
        p2 = sum(sp.pp_cart[a][a][np.ix_(sp_idx, sp_idx)] for a in range(3))
        for i in range(6):
            H[:, i, :, i] += Vp + (0.5 / me) * p2
        for a in range(3):
            for b in range(3):
                H += np.einsum("st,ij->sitj", sp.pp_cart[a][b][np.ix_(sp_idx, sp_idx)], ho['W'][a][b])
        H = H.reshape(m * 6, m * 6)
        return 0.5 * (H + H.T.conj())

    H0_e6_full = build_H0_6(ev_sp)
    H0_o6_full = build_H0_6(od_sp)

    Q6_all = get_F_projector_6(sp, ho, F_fk)
    is_ev_row = np.repeat(sp.L_arr % 2 == 0, 6)
    col_ev = np.linalg.norm(Q6_all[is_ev_row, :], axis=0) > 0.5
    Q6_e = Q6_all[np.ix_(is_ev_row, col_ev)]
    Q6_o = Q6_all[np.ix_(~is_ev_row, ~col_ev)]
    odd_L_slices = []
    odd_L_rows = np.repeat(sp.L_arr[~(sp.L_arr % 2 == 0)], 6)
    col_L_o = np.array([int(odd_L_rows[int(np.argmax(np.abs(Q6_o[:, c])))]) for c in range(Q6_o.shape[1])])
    c0 = 0
    while c0 < len(col_L_o):
        c1 = c0 + 1
        while c1 < len(col_L_o) and col_L_o[c1] == col_L_o[c0]:
            c1 += 1
        odd_L_slices.append((2 * c0, 2 * c1))
        c0 = c1

    H0_e6_F = Q6_e.T.conj() @ H0_e6_full @ Q6_e
    ev_e6, vec_e6 = eigh(0.5 * (H0_e6_F + H0_e6_F.T.conj()))
    keep_e = ev_e6 < 0.0
    Ee_k = ev_e6[keep_e]
    Ve_6 = Q6_e @ vec_e6[:, keep_e]
    ne6 = Ve_6.shape[1]; no6 = Q6_o.shape[1]

    H0_o6_F = Q6_o.T.conj() @ H0_o6_full @ Q6_o
    H0_o6_F = 0.5 * (H0_o6_F + H0_o6_F.T.conj())

    sl0_ev = np.where(np.isin(ev_sp, np.arange(sp.LM_slice[(0, 0)].start, sp.LM_slice[(0, 0)].stop)))[0]
    U0_r = sp.U0_tilde[0] / math.sqrt(4.0 * math.pi)
    Ve_rs = Ve_6.reshape(ns_e, 6, ne6); Qo_rs = Q6_o.reshape(ns_o, 6, no6)
    Ve_mat = Ve_rs.reshape(ns_e * 6, ne6); Qo_mat = Qo_rs.reshape(ns_o * 6, no6)

    psi0_6 = np.einsum("k,kin->in", U0_r, Ve_rs[sl0_ev, :, :])
    P0_12 = np.zeros((12, 2 * ne6), dtype=complex)
    for n in range(ne6):
        for se in range(2):
            P0_12[se::2, 2 * n + se] = psi0_6[:, n]
    O12 = (-(V0_eV / HARTREE_EV) * ho['Id12'] + (params['J0'] / HARTREE_EV) * ho['P_singlet12']) * Vuc_au
    Hd_e12 = P0_12.T.conj() @ O12 @ P0_12

    ne12, no12 = 2 * ne6, 2 * no6
    dim_p = ne12 + no12
    H0_p = np.zeros((dim_p, dim_p), dtype=complex)
    H0_p[:ne12, :ne12] = np.diag(np.repeat(Ee_k, 2)) + Hd_e12
    H0_p[ne12:, ne12:] = np.kron(H0_o6_F, np.eye(2))
    H0_p = 0.5 * (H0_p + H0_p.T.conj())

    Pg_e = Ve_mat.T.conj() @ np.einsum("ij,sjb->sib", ho['P_green'], Ve_rs).reshape(ns_e * 6, ne6)
    Pg_o = Qo_mat.T.conj() @ np.einsum("ij,sjb->sib", ho['P_green'], Qo_rs).reshape(ns_o * 6, no6)
    Pg_p = np.zeros((dim_p, dim_p), dtype=complex)
    Pg_p[:ne12, :ne12] = np.kron(Pg_e, np.eye(2))
    Pg_p[ne12:, ne12:] = np.kron(Pg_o, np.eye(2))
    Pg_p = 0.5 * (Pg_p + Pg_p.T.conj())

    p_oe = [sp.p_cart[a][np.ix_(od_sp, ev_sp)] for a in range(3)]
    def build_H12_for_gauge(ah_g):
        ae_g = 1.0 - ah_g
        H1_oe6 = []
        for b in range(3):
            acc = np.zeros((ns_o, 6, ne6), dtype=complex)
            for a in range(3):
                M_ab = (ae_g / me if a == b else 0.0) * ho['Id6'] - 2.0 * ah_g * ho['W'][a][b]
                tmp1 = np.einsum("ij,sja->sia", M_ab, Ve_rs)
                acc += np.tensordot(p_oe[a], tmp1, axes=(1, 0))
            H1_oe6.append(Qo_mat.T.conj() @ acc.reshape(ns_o * 6, ne6))
        H2_ee6 = [[None] * 3 for _ in range(3)]
        H2_oo6 = [[None] * 3 for _ in range(3)]
        for a in range(3):
            for b in range(3):
                M2_ab = (ae_g ** 2 / (2.0 * me) if a == b else 0.0) * ho['Id6'] + (ah_g ** 2) * ho['W'][a][b]
                H2_ee6[a][b] = Ve_mat.T.conj() @ np.einsum("ij,sjb->sib", M2_ab, Ve_rs).reshape(ns_e * 6, ne6)
                H2_oo6[a][b] = Qo_mat.T.conj() @ np.einsum("ij,sjb->sib", M2_ab, Qo_rs).reshape(ns_o * 6, no6)
        return H1_oe6, H2_ee6, H2_oo6

    H1_oe6, H2_ee6, H2_oo6 = build_H12_for_gauge(ah_cm)
    if not build_blocks:
        return dict(
            sp=sp, ho=ho, ev_sp=ev_sp, od_sp=od_sp, Ve_rs=Ve_rs, Qo_rs=Qo_rs,
            ne6=ne6, no6=no6, dim_p=dim_p, H0_p=H0_p, Pg_p=Pg_p,
            H1_oe6=H1_oe6, H2_ee6=H2_ee6, H2_oo6=H2_oo6, H0_o6_F=H0_o6_F,
            build_H12_for_gauge=build_H12_for_gauge,
        )

    def op_to_eo(U_sp, U_spin12):
        Ue_sp = U_sp[np.ix_(ev_sp, ev_sp)]
        Uo_sp = U_sp[np.ix_(od_sp, od_sp)]
        Us = U_spin12.reshape(6, 2, 6, 2)
        t_e = np.tensordot(Ue_sp, Ve_rs, axes=(1, 0))
        t_o = np.tensordot(Uo_sp, Qo_rs, axes=(1, 0))
        Be = np.zeros((ne6, 2, ne6, 2), dtype=complex)
        Bo = np.zeros((no6, 2, no6, 2), dtype=complex)
        for p_s in range(2):
            for q_s in range(2):
                U6_pq = Us[:, p_s, :, q_s]
                if np.max(np.abs(U6_pq)) < 1e-15:
                    continue
                Be[:, p_s, :, q_s] = Ve_mat.T.conj() @ np.einsum("ij,sjb->sib", U6_pq, t_e).reshape(ns_e * 6, ne6)
                Bo[:, p_s, :, q_s] = Qo_mat.T.conj() @ np.einsum("ij,sjb->sib", U6_pq, t_o).reshape(ns_o * 6, no6)
        return Be.reshape(ne12, ne12), Bo.reshape(no12, no12)

    J12 = ho['Jspin12']
    U_C4z_e, U_C4z_o   = op_to_eo(sp.build_oh_spatial_op([0, 0, 1], math.pi / 2, False), expm(-1j * (math.pi / 2) * J12[2]))
    U_sz_e,  U_sz_o    = op_to_eo(sp.build_oh_spatial_op([0, 0, 1], math.pi, True), expm(-1j * math.pi * J12[2]))
    U_s1_e,  U_s1_o    = op_to_eo(sp.build_oh_spatial_op([1, -1, 0], math.pi, True), expm(-1j * math.pi * (J12[0] - J12[1]) / math.sqrt(2)))
    U_C3_e,  U_C3_o    = op_to_eo(sp.build_oh_spatial_op([1, 1, 1], 2 * math.pi / 3, False), expm(-1j * (2 * math.pi / 3) * (J12[0] + J12[1] + J12[2]) / math.sqrt(3)))

    Ie, Io = np.eye(ne12, dtype=complex), np.eye(no12, dtype=complex)
    Psz_pe, Psz_me = 0.5 * (Ie + U_sz_e), 0.5 * (Ie - U_sz_e)
    Psz_po, Psz_mo = 0.5 * (Io + U_sz_o), 0.5 * (Io - U_sz_o)
    Ps1_pe, Ps1_me = 0.5 * (Ie + U_s1_e), 0.5 * (Ie - U_s1_e)
    Ps1_po, Ps1_mo = 0.5 * (Io + U_s1_o), 0.5 * (Io - U_s1_o)
    w3 = np.exp(2j * math.pi / 3.0)

    sy, sg = ho['sy_vec'], ho['sg_vec']
    e_p = (sy["yz"] + 1j * sy["zx"]) / math.sqrt(2.0); g_p = (sg["yz"] + 1j * sg["zx"]) / math.sqrt(2.0)
    d001 = np.array([0.0, 0.0, 1.0])
    d110 = np.array([1.0, 1.0, 0.0]) / math.sqrt(2.0)
    d111 = np.array([1.0, 1.0, 1.0]) / math.sqrt(3.0)
    dir_blocks = {
        "[001]": (d001, [
            (_pbasis_eo(0.25 * (Ie + U_C4z_e + U_C4z_e @ U_C4z_e + U_C4z_e.T.conj()),
                        0.25 * (Io + U_C4z_o + U_C4z_o @ U_C4z_o + U_C4z_o.T.conj()), odd_L_slices), 1 / 3, "m=0", sy["xy"], sg["xy"]),
            (_pbasis_eo(0.25 * (Ie + 1j * U_C4z_e - U_C4z_e @ U_C4z_e - 1j * U_C4z_e.T.conj()),
                        0.25 * (Io + 1j * U_C4z_o - U_C4z_o @ U_C4z_o - 1j * U_C4z_o.T.conj()), odd_L_slices), 2 / 3, "m=1", e_p, g_p),
        ]),
        "[110]": (d110, [
            (_pbasis_eo(Psz_pe @ Ps1_me, Psz_po @ Ps1_mo, odd_L_slices), 1 / 3, "+-", sy["xy"], sg["xy"]),
            (_pbasis_eo(Psz_me @ Ps1_me, Psz_mo @ Ps1_mo, odd_L_slices), 1 / 3, "--", (sy["yz"] + sy["zx"]) / math.sqrt(2), (sg["yz"] + sg["zx"]) / math.sqrt(2)),
            (_pbasis_eo(Psz_me @ Ps1_pe, Psz_mo @ Ps1_po, odd_L_slices), 1 / 3, "-+", (sy["yz"] - sy["zx"]) / math.sqrt(2), (sg["yz"] - sg["zx"]) / math.sqrt(2)),
        ]),
        "[111]": (d111, [
            (_pbasis_eo(((Ie + U_C3_e + U_C3_e.T.conj()) / 3.0) @ Ps1_me,
                        ((Io + U_C3_o + U_C3_o.T.conj()) / 3.0) @ Ps1_mo, odd_L_slices), 1 / 3, "A2",
             (sy["xy"] + sy["yz"] + sy["zx"]) / math.sqrt(3), (sg["xy"] + sg["yz"] + sg["zx"]) / math.sqrt(3)),
            (_pbasis_eo((Ie + np.conj(w3) * U_C3_e + w3 * U_C3_e.T.conj()) / 3.0,
                        (Io + np.conj(w3) * U_C3_o + w3 * U_C3_o.T.conj()) / 3.0, odd_L_slices), 2 / 3, "E+",
             (sy["xy"] + (w3 ** 2) * sy["yz"] + w3 * sy["zx"]) / math.sqrt(3),
             (sg["xy"] + (w3 ** 2) * sg["yz"] + w3 * sg["zx"]) / math.sqrt(3)),
        ]),
    }

    return dict(
        sp=sp, ho=ho, ev_sp=ev_sp, od_sp=od_sp, Ve_rs=Ve_rs, Qo_rs=Qo_rs,
        ne6=ne6, no6=no6, dim_p=dim_p, H0_p=H0_p, Pg_p=Pg_p, Ee_k=Ee_k, P0_12=P0_12,
        H1_oe6=H1_oe6, H2_ee6=H2_ee6, H2_oo6=H2_oo6, H0_o6_F=H0_o6_F,
        build_H12_for_gauge=build_H12_for_gauge, dir_blocks=dir_blocks,
        sym_eo=dict(C4z=(U_C4z_e, U_C4z_o), sz=(U_sz_e, U_sz_o), s110=(U_s1_e, U_s1_o), C3=(U_C3_e, U_C3_o)),
    )

def eval_pt_cubic_invariants(mdl, V0_override_eV=None, params=PARAMS_SCHWEINER):
    ne12 = 2 * mdl['ne6']
    if V0_override_eV is None:
        H0_e = mdl['H0_p'][:ne12, :ne12]
    else:
        Vuc_au = (params['a_nm'] / A0_NM) ** 3
        O12 = (-(V0_override_eV / HARTREE_EV) * mdl['ho']['Id12'] + (params['J0'] / HARTREE_EV) * mdl['ho']['P_singlet12']) * Vuc_au
        H0_e = np.diag(np.repeat(mdl['Ee_k'], 2)) + mdl['P0_12'].T.conj() @ O12 @ mdl['P0_12']
    ev_e, vec_e = eigh(0.5 * (H0_e + H0_e.T.conj()))
    E_e = params['Eg'] + ev_e * HARTREE_EV
    ev_o, vec_o = eigh(mdl['H0_o6_F'])
    H1_o = [vec_o.T.conj() @ mdl['H1_oe6'][b] for b in range(3)]
    Pg_e = mdl['Pg_p'][:ne12, :ne12]
    gp_e = 100.0 * np.real(np.einsum('ij,ik,kj->j', vec_e.conj(), Pg_e, vec_e))

    grps, i = [], 0
    while i < len(E_e):
        j = i + 1
        while j < len(E_e) and abs(E_e[j] - E_e[i]) < 1e-4:
            j += 1
        grps.append((i, j, float(np.mean(E_e[i:j])), float(np.mean(gp_e[i:j]))))
        i = j

    out = {}
    for lbl, Etgt in [('1Sy', 2.033), ('2Sy', 2.139), ('1Sg', 2.155)]:
        cands = [g for g in grps if (g[1] - g[0]) == 3 and abs(g[2] - Etgt) < 0.008 and g[3] > 4.0]
        i0, i1, E0, gp0 = min(cands, key=lambda g: abs(g[2] - Etgt))
        V_deg = vec_e[:, i0:i1]
        Em_au = float(np.mean(ev_e[i0:i1]))
        Vu, Vd = V_deg[0::2, :], V_deg[1::2, :]
        denom = Em_au - ev_o
        T_bc = [[None] * 3 for _ in range(3)]
        for b in range(3):
            Hu_b, Hd_b = H1_o[b] @ Vu, H1_o[b] @ Vd
            for c in range(3):
                Hu_c, Hd_c = H1_o[c] @ Vu, H1_o[c] @ Vd
                H2_bc = Vu.T.conj() @ mdl['H2_ee6'][b][c] @ Vu + Vd.T.conj() @ mdl['H2_ee6'][b][c] @ Vd
                H1_bc = (Hu_b.T.conj() / denom[None, :]) @ Hu_c + (Hd_b.T.conj() / denom[None, :]) @ Hd_c
                T_bc[b][c] = (H2_bc + H1_bc) * _AU_TO_1E14

        def lams_dir(dv):
            d = np.array(dv, dtype=float); d /= np.linalg.norm(d)
            M = sum(d[b] * d[c] * T_bc[b][c] for b in range(3) for c in range(3))
            return np.sort(np.linalg.eigvalsh(0.5 * (M + M.T.conj())))

        l0, l2, l3 = lams_dir([0, 0, 1]), lams_dir([1, 1, 0]), lams_dir([1, 1, 1])
        D1 = float(np.mean(l0))
        ld, ls = (0.5 * (l0[0] + l0[1]), l0[2]) if abs(l0[0] - l0[1]) < abs(l0[1] - l0[2]) else (0.5 * (l0[1] + l0[2]), l0[0])
        D3 = float((ls - ld) / 3.0)
        l3d, l3s = (0.5 * (l3[0] + l3[1]), l3[2]) if abs(l3[0] - l3[1]) < abs(l3[1] - l3[2]) else (0.5 * (l3[1] + l3[2]), l3[0])
        D5 = float(l3s - l3d)
        pred110 = np.sort([D1 - D3, D1 + 0.5 * D3 - 0.5 * D5, D1 + 0.5 * D3 + 0.5 * D5])
        err110 = float(np.max(np.abs(pred110 - l2)))
        assert err110 < 1e-11, f"Cubic [110] invariant mismatch: {err110}"
        out[lbl] = dict(E=E0, gp=gp0, D1=D1, D3=D3, D5=D5, M_avg=_HBAR2_2M0_1E14 / D1, err110=err110)
    return out

def build_W_block(mdl, B, d_hat, s_y, s_g):
    sp = mdl['sp']; ev_sp = mdl['ev_sp']; od_sp = mdl['od_sp']
    Ve_rs = mdl['Ve_rs']; Qo_rs = mdl['Qo_rs']; ne6 = mdl['ne6']; no6 = mdl['no6']
    ev_map = {s: i for i, s in enumerate(ev_sp)}
    od_map = {s: i for i, s in enumerate(od_sp)}
    theta = math.acos(max(-1.0, min(1.0, float(d_hat[2]))))
    phi = math.atan2(float(d_hat[1]), float(d_hat[0]))
    s4pi = math.sqrt(4.0 * math.pi)
    sy_62 = s_y.reshape(6, 2); sg_62 = s_g.reshape(6, 2)
    Be, Bo = B[:2 * ne6, :], B[2 * ne6:, :]
    Wb_b, Wv_b = {}, {}
    for L in range(sp.L_max + 1):
        NL = sp.N_per_L[L]
        if L % 2 == 0:
            wb_L = np.zeros((2 * ne6, NL), dtype=complex)
            wv_L = np.zeros((2 * ne6, NL), dtype=complex)
            for M in range(-L, L + 1):
                fac = s4pi * ((1j) ** L) * np.conj(sph_harm_y(L, M, theta, phi))
                if abs(fac) < 1e-15:
                    continue
                sl = sp.LM_slice[(L, M)]
                loc = [ev_map[s] for s in range(sl.start, sl.stop)]
                Vloc = Ve_rs[loc, :, :]
                wb_L += fac * np.einsum("nia,ip->apn", Vloc.conj(), sy_62).reshape(2 * ne6, NL)
                wv_L += fac * np.einsum("nia,ip->apn", Vloc.conj(), sg_62).reshape(2 * ne6, NL)
            Wb_b[L] = Be.T.conj() @ wb_L; Wv_b[L] = Be.T.conj() @ wv_L
        else:
            wb_L = np.zeros((2 * no6, NL), dtype=complex)
            wv_L = np.zeros((2 * no6, NL), dtype=complex)
            for M in range(-L, L + 1):
                fac = s4pi * ((1j) ** L) * np.conj(sph_harm_y(L, M, theta, phi))
                if abs(fac) < 1e-15:
                    continue
                sl = sp.LM_slice[(L, M)]
                loc = [od_map[s] for s in range(sl.start, sl.stop)]
                Qloc = Qo_rs[loc, :, :]
                wb_L += fac * np.einsum("nia,ip->apn", Qloc.conj(), sy_62).reshape(2 * no6, NL)
                wv_L += fac * np.einsum("nia,ip->apn", Qloc.conj(), sg_62).reshape(2 * no6, NL)
            Wb_b[L] = Bo.T.conj() @ wb_L; Wv_b[L] = Bo.T.conj() @ wv_L
    return Wb_b, Wv_b

def calibrate_v0_j0_mb(H0_12, D_Id12, D_Ps12, sec12, Eg, V0_init=1.75, J0_init=3.06):
    idx0 = np.where(sec12 == 0)[0]
    h0 = H0_12[np.ix_(idx0, idx0)]
    d_id = D_Id12[np.ix_(idx0, idx0)]
    d_ps = D_Ps12[np.ix_(idx0, idx0)]
    V0_eV, J0_eV = float(V0_init), float(J0_init)
    for _ in range(8):
        Hb = h0 - (V0_eV / HARTREE_EV) * d_id + (J0_eV / HARTREE_EV) * d_ps
        Hb = 0.5 * (Hb + Hb.T.conj())
        ev, vec = eigh(Hb, subset_by_index=[0, 1], driver='evr', check_finite=False)
        E0, E1 = Eg + ev[0] * HARTREE_EV, Eg + ev[1] * HARTREE_EV
        f = np.array([E0 - 2.02006, E1 - 2.03206])
        if np.max(np.abs(f)) < 1e-6:
            break
        Jac = np.array([
            [-float(np.real(vec[:, 0].conj() @ d_id @ vec[:, 0])), +float(np.real(vec[:, 0].conj() @ d_ps @ vec[:, 0]))],
            [-float(np.real(vec[:, 1].conj() @ d_id @ vec[:, 1])), +float(np.real(vec[:, 1].conj() @ d_ps @ vec[:, 1]))],
        ])
        step = np.linalg.solve(Jac, -f)
        V0_eV += step[0]; J0_eV += step[1]
    return V0_eV, J0_eV

# ==============================================================================
# 4C. Multiband Blue/Violet Intermediate Hamiltonian H_int^MB & Resolvent Engine
# ==============================================================================
_EG_B_INT = E1S_B_EV + RY_B_EV                            # 2.625 eV
_EG_V_INT = _EG_B_INT + PARAMS_SCHWEINER['Delta']         # 2.756 eV
_UNIT_FAC_MB = math.sqrt(math.pi) / (HARTREE_EV * (A0_NM ** 1.5))
_HOLE6_STATES = [(0.5, -0.5), (0.5, 0.5), (1.5, -1.5), (1.5, -0.5), (1.5, 0.5), (1.5, 1.5)]
_HOLE6_IDX = {st: i for i, st in enumerate(_HOLE6_STATES)}
_EX12_STATES = [(J, MJ, MSe) for (J, MJ) in _HOLE6_STATES for MSe in (-0.5, 0.5)]
_EX12_IDX = {st: i for i, st in enumerate(_EX12_STATES)}

_HOLE6_ANG_CACHE = {}
def _get_hole6_ang_structure(L_max=6, F_max=5.5, mf_mod=0, J_restrict=None):
    key = (L_max, F_max, mf_mod, J_restrict)
    if key in _HOLE6_ANG_CACHE:
        return _HOLE6_ANG_CACHE[key]
    J_vals = (0.5, 1.5) if J_restrict is None else (J_restrict,)
    ang_list = []
    for L in range(0, L_max + 1, 2):
        for J in J_vals:
            F_min = abs(L - J); F_max_b = min(L + J, F_max)
            for kF in range(int(round(F_max_b - F_min)) + 1):
                F = F_min + kF
                for iM in range(int(round(2 * F)) + 1):
                    MF = -F + iM
                    if int(round(MF - 0.5)) % 4 == mf_mod:
                        ang_list.append((L, J, F, MF))
    ang_list.sort()
    s70 = math.sqrt(70.0) / 5.0; s5 = math.sqrt(5.0)
    pairs = []
    for ia1, (Lp, Jp, Fp, MFp) in enumerate(ang_list):
        for ia2 in range(ia1, len(ang_list)):
            L, J, F, MF = ang_list[ia2]
            if abs(Lp - L) not in (0, 2):
                continue
            dM = int(round(MFp - MF))
            if dM not in (-4, 0, 4):
                continue
            fdim = math.sqrt((2 * F + 1) * (2 * Fp + 1))
            tI = I2_red_J(Jp, J); tD = D2_red_J(Jp, J)
            ph_F = (-1) ** int(round(Fp - MFp))
            cI0 = cD0 = cI4 = cD4 = 0.0
            if dM == 0 and abs(Fp - F) < 1e-9:
                w3 = wigner3j(Fp, 0, F, -MFp, 0, MF)
                w9L = wigner9j(Lp, L, 2, Jp, J, 2, Fp, F, 0)
                if w3 and w9L:
                    c0 = ph_F * fdim * w3 * w9L * s5
                    cI0 = c0 * tI; cD0 = c0 * tD
            K = 4; q = dM
            w3 = wigner3j(Fp, K, F, -MFp, q, MF)
            w9L = wigner9j(Lp, L, 2, Jp, J, 2, Fp, F, K)
            if w3 and w9L:
                wt = s70 if q == 0 else 1.0
                c4 = ph_F * fdim * 3.0 * w3 * w9L * wt
                cI4 = c4 * tI; cD4 = c4 * tD
            if abs(cI0) + abs(cD0) + abs(cI4) + abs(cD4) > 1e-16:
                pairs.append((ia1, ia2, Lp, L, cI0, cD0, cI4, cD4))
    _HOLE6_ANG_CACHE[key] = (ang_list, pairs)
    return ang_list, pairs

_MB_RAD_CACHE = {}
def _get_mb_rad_base(n_max, L_max, alpha_au, params=PARAMS_SCHWEINER, rc=None):
    key = (n_max, L_max, alpha_au)
    if key in _MB_RAD_CACHE:
        return _MB_RAD_CACHE[key]
    if rc is None:
        rc = RadialCache(n_max, L_max)
    ov_L, rinv_L, p2_L, r1_L, Umat_L, yk_h1_L, yk_h2_L = {}, {}, {}, {}, {}, {}, {}
    wLO1_au = params['hw_LO1'] / HARTREE_EV; wLO2_au = params['hw_LO2'] / HARTREE_EV
    rho_h1 = math.sqrt(params['gamma1'] / (2.0 * wLO1_au))
    rho_h2 = math.sqrt(params['gamma1'] / (2.0 * wLO2_au))
    fac_r1 = alpha_au * 0.0625 * (rc.y ** 3) * rc.w
    fac_yh1 = 0.25 * rc.y * np.exp(-rc.r / (rho_h1 / alpha_au)) * rc.w
    fac_yh2 = 0.25 * rc.y * np.exp(-rc.r / (rho_h2 / alpha_au)) * rc.w
    for L in range(0, L_max + 1, 2):
        mN = n_max - L
        ov = np.zeros((mN, mN)); rinv = np.zeros((mN, mN))
        for N in range(mN):
            rinv[N, N] = 1.0 / ((N + L + 1) * alpha_au)
            for j in (-1, 0, 1):
                Np = N + j
                if 0 <= Np < mN:
                    ov[Np, N] = R1_coeff(N, L, j) / (Np + L + 1)
        Umat = np.array([rc.Upoly[(N, L)] for N in range(mN)])
        Umat_L[L] = Umat; ov_L[L] = ov; rinv_L[L] = rinv
        p2_L[L] = (2.0 * np.eye(mN) - ov) / (alpha_au ** 2)
        r1_L[L] = (Umat * fac_r1) @ Umat.T
        yk_h1_L[L] = (Umat * fac_yh1) @ Umat.T
        yk_h2_L[L] = (Umat * fac_yh2) @ Umat.T
    P2_LL = {}
    for Lp in range(0, L_max + 1, 2):
        for L in range(0, L_max + 1, 2):
            if abs(Lp - L) not in (0, 2):
                continue
            Pm = np.zeros((n_max - Lp, n_max - L))
            for Np in range(n_max - Lp):
                for N in range(n_max - L):
                    Pm[Np, N] = rc.P2_red(Np, Lp, N, L) / (alpha_au ** 2)
            P2_LL[(Lp, L)] = Pm
    _MB_RAD_CACHE[key] = (ov_L, rinv_L, p2_L, r1_L, P2_LL, yk_h1_L, yk_h2_L, Umat_L, rc)
    return _MB_RAD_CACHE[key]

def _build_mb_yukawa_L(n_max, L_max, alpha_au, me2, potential, theta_ccr=0.0, rad_base=None, params=PARAMS_SCHWEINER):
    if potential == 'C':
        dtype = complex if theta_ccr != 0.0 else float
        return {L: np.zeros((n_max - L, n_max - L), dtype=dtype) for L in range(0, L_max + 1, 2)}
    ov_L, rinv_L, p2_L, r1_L, P2_LL, yk_h1_L, yk_h2_L, Umat_L, rc = rad_base
    g1 = params['gamma1']
    wLO1_au = params['hw_LO1'] / HARTREE_EV; wLO2_au = params['hw_LO2'] / HARTREE_EV
    rho_e1 = math.sqrt(1.0 / (2.0 * me2 * wLO1_au)); rho_e2 = math.sqrt(1.0 / (2.0 * me2 * wLO2_au))
    rho_h1 = math.sqrt(g1 / (2.0 * wLO1_au)); rho_h2 = math.sqrt(g1 / (2.0 * wLO2_au))
    inv_eps1 = 1.0 / params['eps_b1'] - 1.0 / params['eps_s1']
    inv_eps2 = 1.0 / params['eps_b2'] - 1.0 / params['eps_s2']
    eit = np.exp(1j * theta_ccr) if theta_ccr != 0.0 else 1.0
    dtype = complex if theta_ccr != 0.0 else float
    f_ye1 = 0.25 * rc.y * np.exp(-rc.r * eit / (rho_e1 / alpha_au)) * rc.w
    f_ye2 = 0.25 * rc.y * np.exp(-rc.r * eit / (rho_e2 / alpha_au)) * rc.w
    if theta_ccr != 0.0:
        f_yh1 = 0.25 * rc.y * np.exp(-rc.r * eit / (rho_h1 / alpha_au)) * rc.w
        f_yh2 = 0.25 * rc.y * np.exp(-rc.r * eit / (rho_h2 / alpha_au)) * rc.w
    yuk_L = {}
    for L in range(0, L_max + 1, 2):
        Umat = Umat_L[L]
        yh1 = yk_h1_L[L] if theta_ccr == 0.0 else (Umat * f_yh1) @ Umat.T
        yh2 = yk_h2_L[L] if theta_ccr == 0.0 else (Umat * f_yh2) @ Umat.T
        ye1 = (Umat * f_ye1) @ Umat.T; ye2 = (Umat * f_ye2) @ Umat.T
        if potential == 'H':
            v = 0.5 * inv_eps1 * (yh1 + ye1) + 0.5 * inv_eps2 * (yh2 + ye2)
        else:
            ch = 1.0 / (1.0 - me2 * g1); ce = -me2 * g1 * ch
            v = inv_eps1 * (ch * yh1 + ce * ye1) + inv_eps2 * (ch * yh2 + ce * ye2)
        yuk_L[L] = (-(v / alpha_au) * (eit ** (-1))).astype(dtype)
    return yuk_L

def build_hole6_int_ham(n_max=30, L_max=6, F_max=5.5, alpha_au=22.0, me2=0.36323,
                        potential='C', mf_mod=0, switch_off_warping=False,
                        theta_ccr=0.0, J_restrict=None, yuk_L_pre=None, rad_base=None,
                        params=PARAMS_SCHWEINER):
    if rad_base is None:
        rad_base = _get_mb_rad_base(n_max, L_max, alpha_au, params)
    ov_L, rinv_L, p2_L, r1_L, P2_LL, yk_h1_L, yk_h2_L, Umat_L, rc = rad_base
    if yuk_L_pre is None:
        yuk_L_pre = _build_mb_yukawa_L(n_max, L_max, alpha_au, me2, potential, theta_ccr, rad_base, params)
    ang_list, pairs = _get_hole6_ang_structure(L_max, F_max, mf_mod, J_restrict)
    basis, ang_slices = [], []
    for ang in ang_list:
        s0 = len(basis)
        for N in range(n_max - ang[0]):
            basis.append((N,) + ang)
        ang_slices.append((s0, len(basis)))
    nb = len(basis)
    g1 = params['gamma1']
    if switch_off_warping:
        g2 = g3 = e1 = e2 = e3 = 0.0
    else:
        g2, g3 = params['gamma2'], params['gamma3']
        e1, e2, e3 = params['eta1'], params['eta2'], params['eta3']
    g1p = g1 + 1.0 / me2
    c_mup = -(6 * g3 + 4 * g2) / 30.0; c_delp = (g3 - g2) / 6.0
    c_nu = -(6 * e3 + 4 * e2) / 5.0; c_tau = (e3 - e2)
    Delta_au = params['Delta'] / HARTREE_EV
    eit = np.exp(1j * theta_ccr) if theta_ccr != 0.0 else 1.0
    em1, em2 = eit ** (-1), eit ** (-2)
    dtype = complex if theta_ccr != 0.0 else float
    M = np.zeros((nb, nb), dtype=dtype); H0 = np.zeros((nb, nb), dtype=dtype)
    R_op = np.zeros((nb, nb), dtype=float)
    for ia1, (Lp, Jp, Fp, MFp) in enumerate(ang_list):
        s1, e1_ = ang_slices[ia1]
        M[s1:e1_, s1:e1_] = ov_L[Lp]; R_op[s1:e1_, s1:e1_] = r1_L[Lp]
        ish = -1.0 if Jp < 1.0 else 0.5
        hso = 0.0 if Jp < 1.0 else Delta_au
        H0[s1:e1_, s1:e1_] += (0.5 * g1p + e1 * ish) * (em2 * p2_L[Lp]) + hso * ov_L[Lp] - (em1 / params['eps_s1']) * rinv_L[Lp] + yuk_L_pre[Lp]
    if not switch_off_warping:
        for ia1, ia2, Lp, L, cI0, cD0, cI4, cD4 in pairs:
            at = c_mup * cI0 + c_nu * cD0 + c_delp * cI4 + c_tau * cD4
            if abs(at) > 1e-16:
                s1, e1_ = ang_slices[ia1]; s2, e2_ = ang_slices[ia2]
                blk = (at * em2) * P2_LL[(Lp, L)]
                H0[s1:e1_, s2:e2_] += blk
                if ia2 != ia1:
                    H0[s2:e2_, s1:e1_] += blk.T
    return H0, M, R_op, basis

_GAUNT_MB_CACHE = {}
def _gaunt_mb(ell, m, L, ML, Lp, MLp):
    if m != MLp - ML or (ell + L + Lp) % 2 != 0 or ell < abs(L - Lp) or ell > L + Lp:
        return 0.0
    key = (ell, m, L, ML, Lp, MLp)
    if key not in _GAUNT_MB_CACHE:
        _GAUNT_MB_CACHE[key] = ((-1) ** (m + ML)) * math.sqrt((2 * ell + 1) * (2 * L + 1) * (2 * Lp + 1) / (4.0 * math.pi)) \
                               * wigner3j(ell, L, Lp, 0, 0, 0) * wigner3j(ell, L, Lp, -m, -ML, MLp)
    return _GAUNT_MB_CACHE[key]

class MBIntermediateResolvent:
    """6-band multiband intermediate resolvent (H_int^MB - hw*M)^-1 |Phi_exch delta(r)> via TR symmetry."""
    def __init__(self, me2, potential='C', n_max=30, L_max=6, F_max=5.5, alpha_au=22.0,
                 switch_off_warping=False, rad_base=None):
        self.me2 = me2; self.potential = potential; self.n_max = n_max; self.L_max = L_max; self.alpha_au = alpha_au
        if rad_base is None:
            rad_base = _get_mb_rad_base(n_max, L_max, alpha_au)
        yuk_L = _build_mb_yukawa_L(n_max, L_max, alpha_au, me2, potential, 0.0, rad_base)
        self.blocks = {}
        for mf_mod, src_list in ((0, [(0.5, 0.5), (1.5, 0.5)]), (1, [(1.5, 1.5)])):
            H0, M, _, bas = build_hole6_int_ham(n_max, L_max, F_max, alpha_au, me2, potential, mf_mod,
                                                switch_off_warping, 0.0, None, yuk_L, rad_base)
            ev, vc = eigh(H0, M)
            srcs = {}
            for (J0, MJ0) in src_list:
                b = np.zeros(len(bas))
                for i, (N, L, J, F, MF) in enumerate(bas):
                    if L == 0 and abs(J - J0) < 1e-9 and abs(MF - MJ0) < 1e-9:
                        b[i] = 1.0 / math.sqrt(math.pi * (alpha_au ** 3))
                srcs[(J0, MJ0)] = vc.T @ b
            unc_entries = {}
            for i, (N, L, J, F, MF) in enumerate(bas):
                for h_i, (Jh, MJh) in enumerate(_HOLE6_STATES):
                    if abs(Jh - J) > 1e-9:
                        continue
                    ML = int(round(MF - MJh))
                    if abs(ML) > L:
                        continue
                    c = cg(L, ML, J, MJh, F, MF)
                    if abs(c) > 1e-14:
                        unc_entries.setdefault((L, ML, h_i), []).append((i, N, c))
            W_unc = {}
            for k, entries in unc_entries.items():
                L = k[0]
                Cmat = np.zeros((n_max - L, len(bas)))
                for i, N, c in entries:
                    Cmat[N, i] += c
                W_unc[k] = Cmat @ vc
            self.blocks[mf_mod] = dict(ev=ev, vc=vc, bas=bas, srcs=srcs, W_unc=W_unc)

    def eval_L0_G(self, E_eV, U_int_0):
        E_rel = (E_eV - _EG_B_INT) / HARTREE_EV
        blk = self.blocks[0]
        inv_d = 1.0 / (blk['ev'] - E_rel)
        cb = _UNIT_FAC_MB * (blk['W_unc'][(0, 0, _HOLE6_IDX[(0.5, 0.5)])] @ (inv_d * blk['srcs'][(0.5, 0.5)]))
        cv = _UNIT_FAC_MB * (blk['W_unc'][(0, 0, _HOLE6_IDX[(1.5, 0.5)])] @ (inv_d * blk['srcs'][(1.5, 0.5)]))
        return cb @ U_int_0, cv @ U_int_0

    def eval_chi_grid(self, E_eV, U_int_grid):
        E_rel = (E_eV - _EG_B_INT) / HARTREE_EV
        xi = {}
        for mf_mod, blk in self.blocks.items():
            inv_d = 1.0 / (blk['ev'] - E_rel)
            for (J0, MJ0), vtb in blk['srcs'].items():
                w_ev = inv_d * vtb
                d_pos, d_neg = {}, {}
                for (L, ML, h_i), Wmat in blk['W_unc'].items():
                    coeffs = Wmat @ w_ev
                    if np.max(np.abs(coeffs)) > 1e-15:
                        rad = _UNIT_FAC_MB * (coeffs @ U_int_grid[L])
                        d_pos[(L, ML, h_i)] = rad
                        Jh, MJh = _HOLE6_STATES[h_i]
                        ph = (-1) ** int(round((J0 - MJ0) - (L - ML + Jh - MJh)))
                        d_neg[(L, -ML, _HOLE6_IDX[(Jh, -MJh)])] = ph * rad
                xi[(J0, MJ0)] = d_pos; xi[(J0, -MJ0)] = d_neg
        chi_b = {MI: {} for MI in (-1, 0, 1)}
        chi_v = {MI: {} for MI in (-1, 0, 1)}
        for MI in (-1, 0, 1):
            for MSe in (-0.5, 0.5):
                MJ0 = MI - MSe
                s_fac = math.sqrt(3.0) * (((-1) ** int(round(0.5 - MSe))) / math.sqrt(2.0))
                for J0, target in ((0.5, chi_b[MI]), (1.5, chi_v[MI])):
                    if abs(MJ0) > J0 + 1e-9:
                        continue
                    w0 = s_fac * cg(1, MI, 0.5, -MSe, J0, MJ0)
                    if abs(w0) < 1e-14:
                        continue
                    for (L, ML, h_i), rad in xi[(J0, MJ0)].items():
                        ex_i = _EX12_IDX[(_HOLE6_STATES[h_i][0], _HOLE6_STATES[h_i][1], MSe)]
                        k = (L, ML, ex_i)
                        target[k] = w0 * rad if k not in target else target[k] + w0 * rad
        return chi_b, chi_v

def _precompute_final_gaunt(v, bas, U_fin_grid, L_int_max=6):
    """Precompute Gaunt-contracted radial weights psi_g[(Lp, MLp, ex_i)] -> [(ell, m, g*p_arr)]."""
    psi_c = {}
    for idx, (N, L, J, F, Ft, MFt) in enumerate(bas):
        val = v[idx]
        if abs(val) < 1e-15:
            continue
        for MSe in (-0.5, 0.5):
            MF = MFt - MSe
            if abs(MF) > F + 1e-9:
                continue
            c1 = cg(F, MF, 0.5, MSe, Ft, MFt)
            if abs(c1) < 1e-14:
                continue
            for MJ in np.arange(-J, J + 0.1, 1.0):
                ML = int(round(MF - MJ))
                if abs(ML) > L:
                    continue
                c2 = cg(L, ML, J, MJ, F, MF)
                if abs(c2) < 1e-14:
                    continue
                ex_i = _EX12_IDX[(J, float(MJ), MSe)]
                key = (L, ML, ex_i)
                if key not in psi_c:
                    psi_c[key] = np.zeros(U_fin_grid[L].shape[0])
                psi_c[key][N] += val * c1 * c2
    psi_by_ex = {}
    for (L, ML, ex_i), coeffs in psi_c.items():
        if np.max(np.abs(coeffs)) > 1e-14:
            psi_by_ex.setdefault(ex_i, []).append((L, ML, coeffs @ U_fin_grid[L]))
    out = {}
    for ex_i, p_list in psi_by_ex.items():
        for Lp in range(0, L_int_max + 1, 2):
            for MLp in range(-Lp, Lp + 1):
                acc = {}
                for (L, ML, p_arr) in p_list:
                    m = MLp - ML
                    for ell in range(abs(L - Lp), L + Lp + 1, 2):
                        if abs(m) > ell:
                            continue
                        g = _gaunt_mb(ell, m, L, ML, Lp, MLp)
                        if abs(g) < 1e-15:
                            continue
                        ek = (ell, m)
                        acc[ek] = g * p_arr if ek not in acc else acc[ek] + g * p_arr
                if acc:
                    out[(Lp, MLp, ex_i)] = list(acc.items())
    return out

def _eval_mb_state_amp(psi_g, chi_b, chi_v, Q_nm, ah, r_au, r2w, L_int_max=6):
    Fb, Fv = {}, {}
    for target, chi_dict in ((Fb, chi_b), (Fv, chi_v)):
        for MI in (-1, 0, 1):
            for k_c, c_arr in chi_dict[MI].items():
                if k_c[0] > L_int_max or k_c not in psi_g:
                    continue
                for (ell, m), gp_arr in psi_g[k_c]:
                    k = (MI, ell, m)
                    term = gp_arr * c_arr
                    target[k] = term if k not in target else target[k] + term
    keys = set(Fb.keys()) | set(Fv.keys())
    ells = set(k[1] for k in keys)
    arg = ah * (Q_nm * A0_NM) * r_au
    j_c = {ell: r2w * spherical_jn(ell, arg) for ell in ells}
    c2 = c2_b = inc = 0.0
    for k in keys:
        wj = j_c[k[1]]
        ib = float(np.dot(wj, Fb[k])) if k in Fb else 0.0
        iv = float(np.dot(wj, Fv[k])) if k in Fv else 0.0
        c2 += 4.0 * math.pi * ((ib + iv) ** 2)
        c2_b += 4.0 * math.pi * (ib ** 2)
        inc += 4.0 * math.pi * (ib ** 2 + iv ** 2)
    return c2, c2_b, inc, (c2 / inc if inc > 1e-15 else 0.0)

# ==============================================================================
# 5. Run Complete Verification Suite
# ==============================================================================
def main():
    t0 = time.time()
    print("=" * 84)
    print("PC-009939 VERIFICATION SUITE: Multiband Coherent Gamma_3^- Absorption in Cu2O")
    print("=" * 84)

    # ------------------------------------------------------------------
    # SECTION 1: Algebraic, Green's-Function & Matrix-Element Unit Tests
    # ------------------------------------------------------------------
    print("\n[1] Algebraic, Green's-Function & Matrix-Element Unit Tests")

    rc_t = RadialCache(12, 4)
    p2_asym = max(abs(rc_t.P2_red(Np, Lp, N, L) - rc_t.P2_red(N, L, Np, Lp))
                  for L in range(5) for Lp in range(5) if abs(Lp - L) in (0, 2)
                  for N in range(12 - L) for Np in range(12 - Lp))
    assert p2_asym < 1e-11, f"P2_red asymmetry {p2_asym}"

    rho_t = 1.7
    yuk_num = rc_t.yukawa_int(0, 0, 0, rho_t)
    yuk_ana = 4.0 / ((2.0 + 1.0 / rho_t) ** 2)
    assert abs(yuk_num - yuk_ana) < 1e-13

    # Closed-form Coulomb Green's function (H_b - E) G_b(0, r; E) = delta^(3)(r)
    Eg_b = E1S_B_EV + RY_B_EV; a_b_au = A_B_NM / A0_NM
    Gb_t = G_coulomb_full_code(_R_AU_U, 2.20, Eg_b, RY_B_EV, A_B_NM)
    max_g_err = 0.0
    for c_test in (0.05, 0.20, 1.00):
        f = np.exp(-c_test * _R_AU_U)
        Hf = (Eg_b - 2.20 + RY_B_EV * (a_b_au ** 2) * (-c_test ** 2 + 2.0 * c_test / _R_AU_U)
              - 2.0 * RY_B_EV * a_b_au / _R_AU_U) * f
        lhs = float(np.dot(_R2W_AU_U, Gb_t * Hf))
        rhs = 0.5 * ((a_b_au / A_B_NM) ** 1.5)
        max_g_err = max(max_g_err, abs(lhs - rhs) / rhs)
    assert max_g_err < 1e-8, f"Green identity rel err {max_g_err}"

    # Spectral decomposition of G^(b)(0, r; 2.20 eV) and 2Sy overlap sign flip
    nu_b = math.sqrt(RY_B_EV / (Eg_b - 2.20))
    inv_kb_nm = nu_b * A_B_NM
    spec_res = {}
    for xv in (0.3, 2.5):
        r_au_x = np.array([(xv * A_B_NM) / A0_NM])
        gf = G_coulomb_full_code(r_au_x, 2.20, Eg_b, RY_B_EV, A_B_NM)[0]
        gb = sum(R_hyd_S(n_, r_au_x, a_b_au)[0] / ((A_B_NM ** 1.5) * (n_ ** 1.5) * (Eg_b - RY_B_EV / (n_ ** 2) - 2.20))
                 for n_ in range(1, 501))
        spec_res[xv] = (100.0 * (gf - gb) / gf, 100.0 * (1.0 - gf / gb))
    assert 79.0 < spec_res[0.3][0] < 82.0 and 95.0 < spec_res[2.5][1] < 97.5

    R2S_hyd = R_hyd_S(2, _R_AU_U, 0.81 / A0_NM)
    ov_2sy_full = float(np.dot(_R2W_AU_U, Gb_t * R2S_hyd))
    ov_2sy_tr3 = float(np.dot(_R2W_AU_U, G_truncated_code(_R_AU_U, 2.20, Eg_b, RY_B_EV, A_B_NM) * R2S_hyd))
    assert ov_2sy_full > 0.40 and ov_2sy_tr3 < -0.35

    # Cartesian 6x6 check of H1 & H2 for K || [001]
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

    dEdQ_u = (HBAR ** 2 * 1e18 / (2.61 * M0 * E_CH)) * 1.35
    rat_pref = (prefactor_Qint_um(2.20, 20.0, 0.05, 1.35) * (1.35 ** 2 / dEdQ_u)) / alpha_prefactor_um(2.20, 2.61, 1.35, 20.0, 0.05)
    assert abs(rat_pref - 1.0) < 1e-12

    # Exact O_h cubic-harmonic quadrature weights (10/35, 16/35, 9/35) integrating 1, K4, K6 up to L=6
    W_OH = {"[001]": 10.0 / 35.0, "[110]": 16.0 / 35.0, "[111]": 9.0 / 35.0}
    DIRS_OH = {"[001]": np.array([0.0, 0.0, 1.0]),
               "[110]": np.array([1.0, 1.0, 0.0]) / math.sqrt(2.0),
               "[111]": np.array([1.0, 1.0, 1.0]) / math.sqrt(3.0)}
    q_k0 = sum(W_OH[k] for k in W_OH)
    q_k4 = sum(W_OH[k] * float(np.sum(DIRS_OH[k] ** 4)) for k in W_OH)
    q_k6 = sum(W_OH[k] * float(np.prod(DIRS_OH[k] ** 2)) for k in W_OH)
    assert abs(q_k0 - 1.0) < 1e-15 and abs(q_k4 - 3.0 / 5.0) < 1e-15 and abs(q_k6 - 1.0 / 105.0) < 1e-15

    # Exact Edmonds Wigner-Eckart phase check on ang_T2_0 (L+J+Fp) vs explicit CG sums across L=0..2
    max_t2_cg_err = 0.0
    for L_t in (0, 1, 2):
        for Jp_t in (0.5, 1.5):
            for J_t in (0.5, 1.5):
                for Fp_t in np.arange(abs(L_t - Jp_t), L_t + Jp_t + 0.1, 1.0):
                    for F_t in np.arange(abs(L_t - J_t), L_t + J_t + 0.1, 1.0):
                        for Ftp_t in (int(round(Fp_t - 0.5)), int(round(Fp_t + 0.5))):
                            if Ftp_t < 0:
                                continue
                            for Ft_t in (int(round(F_t - 0.5)), int(round(F_t + 0.5))):
                                if Ft_t < 0:
                                    continue
                                for MFt_t in range(-min(Ft_t, Ftp_t), min(Ft_t, Ftp_t) + 1):
                                    s_cg = 0.0
                                    for ML_t in range(-L_t, L_t + 1):
                                        for MSe_t in (-0.5, 0.5):
                                            MJp_t = MFt_t - MSe_t - ML_t; MJ_t = MFt_t - MSe_t - ML_t
                                            if abs(MJp_t) > Jp_t + 1e-9 or abs(MJ_t) > J_t + 1e-9:
                                                continue
                                            MFp_t = ML_t + MJp_t; MF_t = ML_t + MJ_t
                                            if abs(MFp_t) > Fp_t + 1e-9 or abs(MF_t) > F_t + 1e-9:
                                                continue
                                            s_cg += (cg(L_t, ML_t, Jp_t, MJp_t, Fp_t, MFp_t) * cg(Fp_t, MFp_t, 0.5, MSe_t, Ftp_t, MFt_t)
                                                     * cg(L_t, ML_t, J_t, MJ_t, F_t, MF_t) * cg(F_t, MF_t, 0.5, MSe_t, Ft_t, MFt_t)
                                                     * ((-1) ** int(round(Jp_t - MJp_t))) * wigner3j(Jp_t, 2, J_t, -MJp_t, 0, MJ_t)
                                                     * I2_red_J(Jp_t, J_t))
                                    w3_t = wigner3j(Ftp_t, 2, Ft_t, -MFt_t, 0, MFt_t)
                                    w6F_t = wigner6j(Fp_t, Ftp_t, 0.5, Ft_t, F_t, 2)
                                    w6J_t = wigner6j(Jp_t, Fp_t, L_t, F_t, J_t, 2)
                                    ph_t = (-1) ** int(round(Ftp_t - MFt_t + Fp_t + 0.5 + Ft_t + L_t + J_t + Fp_t))
                                    s_ed = ph_t * math.sqrt((2 * Ftp_t + 1) * (2 * Ft_t + 1) * (2 * Fp_t + 1) * (2 * F_t + 1)) * w3_t * w6F_t * w6J_t * I2_red_J(Jp_t, J_t)
                                    max_t2_cg_err = max(max_t2_cg_err, abs(s_cg - s_ed))
    assert max_t2_cg_err < 1e-13

    # Exact O_h symmetry commutation & blocked-vs-unblocked amplitude identity on [001], [110], [111]
    mdl_sym = build_twostage_3d_model(10, 3, 3.5, 16.0, V0_eV=0.490)
    r_sym, r2w_sym, _ = build_radial_grid(10, 3, 16.0, npts=200)
    Ut_sym = mdl_sym['sp'].build_radial_eval(r_sym)
    Gb_sym = G_coulomb_full_code(r_sym, 2.20, Eg_b, RY_B_EV, A_B_NM)
    Gv_sym = G_coulomb_full_code(r_sym, 2.20, E1S_V_EV + RY_V_FIG1_EV, RY_V_FIG1_EV, A_V_FIG1_NM)
    Ka_sym = 1.0 * A0_NM; arg_sym = ah_b * Ka_sym * r_sym
    ne12_s = 2 * mdl_sym['ne6']; dim_s = mdl_sym['dim_p']; Id_s = np.eye(dim_s, dtype=complex)
    max_blk_err = 0.0
    for dname in ("[001]", "[110]", "[111]"):
        d_hat, blks = mdl_sym['dir_blocks'][dname]
        H1_oe = sum(d_hat[b] * mdl_sym['H1_oe6'][b] for b in range(3))
        H1_s = np.zeros((dim_s, dim_s), dtype=complex)
        H1_oe12 = np.kron(H1_oe, np.eye(2))
        H1_s[ne12_s:, :ne12_s] = H1_oe12; H1_s[:ne12_s, ne12_s:] = H1_oe12.T.conj()
        H2_s = np.zeros((dim_s, dim_s), dtype=complex)
        H2_s[:ne12_s, :ne12_s] = np.kron(sum(d_hat[a] * d_hat[b] * mdl_sym['H2_ee6'][a][b] for a in range(3) for b in range(3)), np.eye(2))
        H2_s[ne12_s:, ne12_s:] = np.kron(sum(d_hat[a] * d_hat[b] * mdl_sym['H2_oo6'][a][b] for a in range(3) for b in range(3)), np.eye(2))
        H_f = 0.5 * ((mdl_sym['H0_p'] + Ka_sym * H1_s + (Ka_sym ** 2) * H2_s) + (mdl_sym['H0_p'] + Ka_sym * H1_s + (Ka_sym ** 2) * H2_s).T.conj())
        ev_f, vc_f = eigh(H_f); E_f = p['Eg'] + ev_f * HARTREE_EV
        tot_f = 0.0
        for pol in ("xy", "yz", "zx"):
            Wbf, Wvf = build_W_block(mdl_sym, Id_s, d_hat, mdl_sym['ho']['sy_vec'][pol], mdl_sym['ho']['sg_vec'][pol])
            mf = sum(Wbf[L] @ (Ut_sym[L] @ (r2w_sym * spherical_jn(L, arg_sym) * Gb_sym))
                     + Wvf[L] @ (Ut_sym[L] @ (r2w_sym * spherical_jn(L, arg_sym) * Gv_sym)) for L in range(4))
            tot_f += (1.0 / 3.0) * float(np.dot(np.abs(mf.conj() @ vc_f) ** 2, np.exp(-0.5 * ((E_f - 2.1864) / 0.015) ** 2)))
        tot_b = 0.0
        for B, wt, _, sy_p, sg_p in blks:
            Hb = B.T.conj() @ H_f @ B
            ev_b, vc_b = eigh(0.5 * (Hb + Hb.T.conj())); E_b = p['Eg'] + ev_b * HARTREE_EV
            Wbb, Wvb = build_W_block(mdl_sym, B, d_hat, sy_p, sg_p)
            mb = sum(Wbb[L] @ (Ut_sym[L] @ (r2w_sym * spherical_jn(L, arg_sym) * Gb_sym))
                     + Wvb[L] @ (Ut_sym[L] @ (r2w_sym * spherical_jn(L, arg_sym) * Gv_sym)) for L in range(4))
            tot_b += wt * float(np.dot(np.abs(mb.conj() @ vc_b) ** 2, np.exp(-0.5 * ((E_b - 2.1864) / 0.015) ** 2)))
        max_blk_err = max(max_blk_err, abs(tot_b - tot_f) / tot_f)
    assert max_blk_err < 1e-12, f"Blocked vs unblocked rel err {max_blk_err}"

    print(f"  PASS: P2_red asym={p2_asym:.2e}, Yukawa err={abs(yuk_num-yuk_ana):.2e}, Edmonds ang_T2_0 CG err={max_t2_cg_err:.2e}")
    print(f"  PASS: Full Coulomb Green's function (H-E)G=delta max rel err={max_g_err:.2e}")
    print(f"  PASS: G^(b)(2.20 eV): nu_b={nu_b:.4f}, 1/kappa_b={inv_kb_nm:.4f} nm | cont/full(x=0.3)={spec_res[0.3][0]:.1f}%, tail cancel(x=2.5)={spec_res[2.5][1]:.1f}%")
    print(f"  PASS: <G^(b)(2.20)|R_2Sy_hyd(0.81)>: Full-G_C={ov_2sy_full:+.4f} vs Trunc3={ov_2sy_tr3:+.4f} (sign flip verified)")
    print(f"  PASS: Cartesian 6x6 H1 err={err_H1:.2e}, H2 err={err_H2:.2e}, Q-prefactor ratio={rat_pref:.12f}")
    print(f"  PASS: O_h cubic-harmonic weights (10/35, 16/35, 9/35): K0={q_k0:.15f}, K4={q_k4:.15f} (3/5), K6={q_k6:.15f} (1/105)")
    print(f"  PASS: C4z/C2v/C3v symmetry-blocked == full unblocked |A|^2 across [001],[110],[111]: max rel err={max_blk_err:.2e}")

    # ------------------------------------------------------------------
    # SECTION 2: Unmixed Baselines Across ALL (Green's fn, alpha_h, a_v)
    # ------------------------------------------------------------------
    print("\n[2] Unmixed Hydrogenic Baselines (Trunc3 vs Full-G_C at Fixed alpha_h = 0.500 and 0.365)")
    a_fit = np.sqrt(A2_EXP3B) * 1e-3  # um^-1
    q_fit_unm = np.array([math.sqrt(2 * 2.61 * M0 * (e - HW3_EV - 2.033) * E_CH) / HBAR * 1e-9 for e in E_EXP3B])

    # Forensic check of literal Schone Eq. (12) + Table II vs digitized FIGS4 curves
    rat_1sy_f4 = [alpha_unmixed_hyd(e, 2.033, 2.61, 1, 0.81, False, False, A_V_TAB2_NM, RY_V_TAB2_EV, 0.500, 25.45, 0.168) / a
                  for e, a in zip(E_1SY_FIGS4, A_1SY_FIGS4)]
    rat_1sg_f4 = [alpha_unmixed_hyd(e, 2.154, 2.61, 1, 0.74, True,  False, A_V_TAB2_NM, RY_V_TAB2_EV, 0.500, 25.45, 0.168) / a
                  for e, a in zip(E_1SG_FIGS4, A_1SG_FIGS4)]
    rel_1sg_discrep = float(np.mean(rat_1sg_f4)) / float(np.mean(rat_1sy_f4))
    assert 1.60 < rel_1sg_discrep < 1.70
    print(f"  Forensic check (literal Schone Eq. 12 + Table II / FIGS4): 1Sy={np.mean(rat_1sy_f4):.3f}, 1Sg={np.mean(rat_1sg_f4):.3f} -> 1Sg/1Sy={rel_1sg_discrep:.3f}x")

    # Compute unmixed baselines for ALL (use_fullG, ah, av) using exact same K=0 thresholds/masses as Section [3]
    # (1Sy: E=2.0330, M=2.61; 2Sy: E=2.1378, M=2.08 [and Schone M=1.56]; 1Sg: E=2.1544, M=2.61)
    unm_k0 = {}
    print("  Matched unmixed K=0 baselines (own D_{3;68} refit on FIGS3b; M_1Sy=2.61, M_2Sy=2.08, M_1Sg=2.61):")
    print(f"    {'G_fn':<6s} {'ah':>5s} {'av':>4s} | {'D0':>6s} {'Dbar2':>8s} {'RMSE':>6s} | {'1Sy':>7s} {'2Sy':>7s} {'1Sg':>7s} (2.20 eV, um^-1)")
    for use_fullG in (False, True):
        g_name = "Full-G" if use_fullG else "Trunc3"
        for ah in (0.500, 0.365):
            base_u = np.array([
                alpha_unmixed_hyd(e, 2.033, 2.61, 1, 0.81, False, use_fullG, A_V_TAB2_NM, RY_V_TAB2_EV, ah, 1.0, 0.0)
                for e in E_EXP3B
            ])
            c1_u, c0_u = np.polyfit(q_fit_unm ** 2, np.sqrt(a_fit / base_u), 1)
            D0_u, D2_u = c0_u, c1_u / c0_u
            rmse_u = math.sqrt(float(np.mean((base_u * (D0_u * (1 + D2_u * q_fit_unm ** 2)) ** 2 * 1e3 - a_fit * 1e3) ** 2)))
            for av_lbl, av, ryv, _ in AV_CONFIGS:
                a1y = alpha_unmixed_hyd(2.20, 2.0330, 2.61, 1, 0.81, False, use_fullG, av, ryv, ah, D0_u, D2_u)
                a2y = alpha_unmixed_hyd(2.20, 2.1378, 2.08, 2, 0.81, False, use_fullG, av, ryv, ah, D0_u, D2_u)
                a2y_156 = alpha_unmixed_hyd(2.20, 2.1380, 1.56, 2, 0.81, False, use_fullG, av, ryv, ah, D0_u, D2_u)
                a1g = alpha_unmixed_hyd(2.20, 2.1544, 2.61, 1, 0.74, True,  use_fullG, av, ryv, ah, D0_u, D2_u)
                unm_k0[(use_fullG, ah, av_lbl)] = dict(D0=D0_u, D2=D2_u, rmse=rmse_u, a1y=a1y, a2y=a2y, a2y_156=a2y_156, a1g=a1g)
                print(f"    {g_name:<6s} {ah:5.3f} {av_lbl:>4s} | {D0_u:6.3f} {D2_u:+8.5f} {rmse_u:6.4f} | {a1y:7.5f} {a2y:7.5f} {a1g:7.5f}")
    print(f"  Note: Unmixed 2Sy(2.20 eV) at Schone mass M=1.56 m0: Trunc3(0.500)={unm_k0[(False,0.500,'1.36')]['a2y_156']:.5f}, Trunc3(0.365)={unm_k0[(False,0.365,'1.36')]['a2y_156']:.5f}, Full-G(0.500)={unm_k0[(True,0.500,'1.36')]['a2y_156']:.5f}, Full-G(0.365)={unm_k0[(True,0.365,'1.36')]['a2y_156']:.5f} um^-1")

    # Fixed-alpha_h Trunc3 / Full-G_C Dbar2 ratio (unmixed) and separate alpha_h effect
    r_u_500 = unm_k0[(False, 0.500, "1.36")]['D2'] / unm_k0[(True, 0.500, "1.36")]['D2']
    r_u_365 = unm_k0[(False, 0.365, "1.36")]['D2'] / unm_k0[(True, 0.365, "1.36")]['D2']
    rah_u_t = unm_k0[(False, 0.500, "1.36")]['D2'] / unm_k0[(False, 0.365, "1.36")]['D2']
    rah_u_f = unm_k0[(True,  0.500, "1.36")]['D2'] / unm_k0[(True,  0.365, "1.36")]['D2']
    print(f"  Unmixed Dbar2 fixed-ah Trunc3/Full-G ratios: ah=0.500 -> {r_u_500:.2f}x, ah=0.365 -> {r_u_365:.2f}x")
    print(f"  Unmixed Dbar2 alpha_h (0.500->0.365) ratios: Trunc3 -> {rah_u_t:.2f}x, Full-G -> {rah_u_f:.2f}x (theory (0.5/0.365)^2={(0.5/0.365)**2:.2f}x)")
    assert 23.5 < unm_k0[(False, 0.500, "1.36")]['D0'] < 25.0
    assert 12.0 < unm_k0[(True,  0.365, "1.36")]['D0'] < 12.5
    assert 3.5 < r_u_365 < 5.0 and 4.0 < r_u_500 < 5.0

    # ------------------------------------------------------------------
    # SECTION 3: Full K=0 Multiband Eigenstates & Matched Unmixed Comparison
    # ------------------------------------------------------------------
    print("\n[3] Full K=0 Multiband Wavefunctions: Matched Unmixed & Fixed-alpha_h Comparisons (n_max=22, L_max=6, F_max=5.5)")
    r_au_22, r2_w_22, U_22 = build_radial_grid(22, 6, 22.0, npts=320)

    _k0_G_cache = {}
    _k0_rad_cache = {}
    def eval_k0_state(v, proj, Q_nm, E_eV, use_fullG, av, ryv, ah):
        gkey = (round(float(E_eV), 6), bool(use_fullG), round(float(av), 6))
        if gkey not in _k0_G_cache:
            Gb = G_coulomb_full_code(r_au_22, E_eV, Eg_b, RY_B_EV, A_B_NM) if use_fullG else G_truncated_code(r_au_22, E_eV, Eg_b, RY_B_EV, A_B_NM)
            Gv = G_coulomb_full_code(r_au_22, E_eV, E1S_V_EV + ryv, ryv, av) if use_fullG else G_truncated_code(r_au_22, E_eV, E1S_V_EV + ryv, ryv, av)
            _k0_G_cache[gkey] = (Gb, Gv)
        rkey = (gkey, round(float(Q_nm), 6), round(float(ah), 6))
        if rkey not in _k0_rad_cache:
            Gb, Gv = _k0_G_cache[gkey]
            arg = ah * (Q_nm * A0_NM) * r_au_22
            rb, rv = {}, {}
            for L in range(0, 7, 2):
                wj = r2_w_22 * spherical_jn(L, arg)
                rb[L] = U_22[L] @ (wj * Gb)
                rv[L] = U_22[L] @ (wj * Gv)
            _k0_rad_cache[rkey] = (rb, rv)
        rb, rv = _k0_rad_cache[rkey]
        ch = {}
        for (L, ML, MI, J), entries in proj.items():
            vec_r = rb[L] if J < 1.0 else rv[L]
            acc = 0.0
            for idx, N, ct in entries:
                val = v[idx] * ct
                if abs(val) > 1e-15:
                    acc += val * vec_r[N]
            if acc != 0.0:
                ch.setdefault((L, ML, MI), [0.0, 0.0])[0 if J < 1.0 else 1] += float(acc)
        c2 = sum((a + b) ** 2 for a, b in ch.values())
        c2_b = sum(a ** 2 for a, b in ch.values())
        inc = sum(a ** 2 + b ** 2 for a, b in ch.values())
        return c2, c2_b, (c2 / inc if inc > 1e-15 else 0.0)

    # Verify spin-singlet ratio g/y = -sqrt(2) & pure hydrogenic recovery (<1e-7)
    E_h490, V_h490, M_22, Mg_22, MgL0_22, tpa_22, bas_22, _ = solve_k0_even(22, 6, 5.5, 22.0, 'H', 0.490)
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
        c2_mb, _, _ = eval_k0_state(c_f, proj_22, 1.25, 2.20, False, A_V_TAB2_NM, RY_V_TAB2_EV, 0.5)
        a_mb = alpha_prefactor_um(2.20, 2.61, 1.25, 25.45, 0.168) * c2_mb
        dE_q = (HBAR * 1.25e9) ** 2 / (2 * 2.61 * M0 * E_CH)
        E1S_eff = 2.20 - HW3_EV - dE_q
        a_ex = alpha_unmixed_hyd(2.20, E1S_eff, 2.61, nh, ah_nm, is_g, False, A_V_TAB2_NM, RY_V_TAB2_EV, 0.5, 25.45, 0.168)
        assert abs(a_mb / a_ex - 1.0) < 1e-7, f"Hyd check {lbl_h}: {a_mb/a_ex}"
    print("  PASS: Spin-singlet ratio g/y = -sqrt(2) & pure hydrogenic 1Sy/2Sy/1Sg match Schone Eq.(12) to <1e-7")

    # Multiband 2Sy radial node & <G^(b)|psi_y> sign flip check (V0=0.490)
    tpa_r490 = (tpa_22 @ V_h490) ** 2
    sf490 = 26.60 / tpa_r490[int(np.where(tpa_r490 > 1e-6)[0][0])]
    i2_490 = [k for k in range(len(E_h490)) if E_h490[k] < 2.1705 and sf490 * tpa_r490[k] > 1e-4][1]
    psi2_y = np.zeros_like(r_au_22)
    for idx, N, ct in proj_22[(0, 0, 0, 0.5)]:
        psi2_y += (V_h490[idx, i2_490] * ct) * U_22[0][N]
    if psi2_y[0] < 0:
        psi2_y = -psi2_y
    r_node_2sy_nm = r_au_22[np.where(np.diff(np.sign(psi2_y)))[0][0]] * A0_NM
    ov_mb2_full = float(np.dot(r2_w_22, G_coulomb_full_code(r_au_22, 2.20, Eg_b, RY_B_EV, A_B_NM) * psi2_y))
    ov_mb2_tr3 = float(np.dot(r2_w_22, G_truncated_code(r_au_22, 2.20, Eg_b, RY_B_EV, A_B_NM) * psi2_y))
    assert ov_mb2_full > 0.1 and ov_mb2_tr3 < -0.4
    print(f"  PASS: Multiband 2Sy (V0=0.490) node r_0={r_node_2sy_nm:.3f} nm | <G^(b)|psi_y>: Full-G={ov_mb2_full:+.4f} vs Trunc3={ov_mb2_tr3:+.4f}")

    k0_models = [
        ("Haken V0=0.490 (Table III matched)", 'H',  0.490, (E_h490, V_h490, M_22, Mg_22, MgL0_22, tpa_22, bas_22)),
        ("Haken V0=0.539 (Table I nominal)",   'H',  0.539, None),
        ("Pollmann-Buttner V0=0.694 (Tab IV)", 'PB', 0.694, None),
    ]
    all_fullG_D0_shifts = []
    all_fullG_D0_shifts_500 = []
    all_fullG_1sg_ratios = []
    all_fullG_1sg_ratios_500 = []
    all_fullG_env_shifts = []
    all_trunc_env_shifts = []
    all_fullG_pmix_shifts = []
    all_k0_dbar2_ratios = {0.500: [], 0.365: []}
    all_k0_ah_ratios = {False: [], True: []}
    all_k0_a2_ratios = {0.500: [], 0.365: []}
    all_k0_a2_ratios_136 = {0.500: [], 0.365: []}

    k0_sols = {}
    for m_lbl, pot, V0_m, cached in k0_models:
        if cached is None:
            E_st, V_st, M_m, Mg_m, MgL0_m, tpa_v, bas_m, _ = solve_k0_even(22, 6, 5.5, 22.0, pot, V0_m)
        else:
            E_st, V_st, M_m, Mg_m, MgL0_m, tpa_v, bas_m = cached
        k0_sols[m_lbl] = (E_st, V_st)
        tpa_r = (tpa_v @ V_st) ** 2
        idx1 = int(np.where(tpa_r > 1e-6)[0][0])
        sf = 26.60 / tpa_r[idx1]
        g5 = [k for k in range(len(E_st)) if E_st[k] < 2.1705 and sf * tpa_r[k] > 1e-4]
        i1, i2, i3 = g5[0], g5[1], g5[2]
        gp1, gp2, gp3 = [100.0 * float(V_st[:, k] @ Mg_m @ V_st[:, k]) for k in (i1, i2, i3)]
        gp1_L0, gp2_L0, gp3_L0 = [100.0 * float(V_st[:, k] @ MgL0_m @ V_st[:, k]) for k in (i1, i2, i3)]
        y_norm1 = 1.0 - gp1 / 100.0
        f2, f3 = sf * tpa_r[i2], sf * tpa_r[i3]
        assert E_st[i2] < E_st[i2 + 1] and sf * tpa_r[i2 + 1] < 1e-4
        print(f"\n  Model: {m_lbl}")
        print(f"    1Sy_o={E_st[i1]:.4f} eV (gp={gp1:.2f}%, L=0:{gp1_L0:.2f}%) | 2Sy_o={E_st[i2]:.4f} eV (gp={gp2:.2f}%, L=0:{gp2_L0:.2f}%, f={f2:.2f}, <2Sy_p={E_st[i2+1]:.4f}) | 1Sg_o={E_st[i3]:.4f} eV (gp={gp3:.2f}%, L=0:{gp3_L0:.2f}%, f={f3:.2f})")
        print(f"    {'G_fn':<6s} {'ah':>5s} {'av':>4s} | {'D0_m':>5s} {'dD0%':>6s} {'pMix%':>6s} {'Dbar2':>7s} | {'coh/inc (1Sy,2Sy,1Sg)':<21s} | {'1Sy':>6s} {'2Sy':>6s} {'m/u':>5s} {'1Sg':>6s} {'m/u':>5s}")

        m_store = {}
        for use_fullG in (False, True):
            g_name = "Full-G" if use_fullG else "Trunc3"
            for ah in (0.500, 0.365):
                # Blue-only renormalized 1Sy (isolates envelope shape vs pure interference!)
                base_bren = np.array([
                    alpha_prefactor_um(e, 2.61, q, 1.0, 0.0) * (eval_k0_state(V_st[:, i1], proj_22, q, e, use_fullG, A_V_TAB2_NM, RY_V_TAB2_EV, ah)[1] / y_norm1)
                    for e, q in zip(E_EXP3B, q_fit_unm)
                ])
                _, c0_br = np.polyfit(q_fit_unm ** 2, np.sqrt(a_fit / base_bren), 1)
                D0_bren = c0_br
                env_pct = 100.0 * (D0_bren / unm_k0[(use_fullG, ah, "1.36")]['D0'] - 1.0)
                if use_fullG and ah == 0.365:
                    all_fullG_env_shifts.append(env_pct)
                if (not use_fullG) and ah == 0.500:
                    all_trunc_env_shifts.append(env_pct)

                for av_lbl, av, ryv, _ in AV_CONFIGS:
                    base_f = np.array([
                        alpha_prefactor_um(e, 2.61, q, 1.0, 0.0) * eval_k0_state(V_st[:, i1], proj_22, q, e, use_fullG, av, ryv, ah)[0]
                        for e, q in zip(E_EXP3B, q_fit_unm)
                    ])
                    c1, c0 = np.polyfit(q_fit_unm ** 2, np.sqrt(a_fit / base_f), 1)
                    D0_m, D2_m = c0, c1 / c0
                    u_ref = unm_k0[(use_fullG, ah, av_lbl)]
                    dD0_pct = 100.0 * (D0_m / u_ref['D0'] - 1.0)
                    pMix_pct = 100.0 * (D0_m / D0_bren - 1.0)

                    out_s = {}
                    for nm, ki, Eth, Mk in [('1Sy', i1, 2.0330, 2.61), ('2Sy', i2, 2.1378, 2.08), ('1Sg', i3, 2.1544, 2.61)]:
                        qm = math.sqrt(2 * Mk * M0 * (2.20 - HW3_EV - Eth) * E_CH) / HBAR * 1e-9
                        c2, _, ci = eval_k0_state(V_st[:, ki], proj_22, qm, 2.20, use_fullG, av, ryv, ah)
                        out_s[nm] = (alpha_prefactor_um(2.20, Mk, qm, D0_m, D2_m) * c2, ci)

                    r2_mu = out_s['2Sy'][0] / u_ref['a2y']
                    rg_mu = out_s['1Sg'][0] / u_ref['a1g']
                    m_store[(use_fullG, ah, av_lbl)] = (D0_m, D2_m, out_s['2Sy'][0], out_s['1Sg'][0], dD0_pct, pMix_pct, rg_mu)
                    print(f"    {g_name:<6s} {ah:5.3f} {av_lbl:>4s} | {D0_m:5.2f} {dD0_pct:+5.1f}% {pMix_pct:+5.1f}% {D2_m:+7.4f} | ({out_s['1Sy'][1]:.2f}, {out_s['2Sy'][1]:.2f}, {out_s['1Sg'][1]:.2f})    | {out_s['1Sy'][0]:6.4f} {out_s['2Sy'][0]:6.4f} {r2_mu:5.2f} {out_s['1Sg'][0]:6.4f} {rg_mu:5.2f}")

                    # Core physics assertions
                    if not (not use_fullG and av_lbl == "2.34"):
                        assert out_s['1Sy'][1] < 0.80, "1Sy must be destructive"
                    else:
                        assert out_s['1Sy'][1] < 0.90
                    if not (not use_fullG and ah == 0.365 and pot == 'PB'):
                        assert out_s['1Sg'][1] > 1.15, "1Sg must be constructive"
                    else:
                        assert out_s['1Sg'][1] > 1.05
                    if not use_fullG:
                        assert out_s['2Sy'][1] > 1.25, "Trunc3 2Sy must show spurious constructive sign flip"
                    else:
                        assert out_s['2Sy'][1] < 0.80, "Full-G 2Sy must restore destructive interference"
                        if ah == 0.365:
                            all_fullG_D0_shifts.append(dD0_pct)
                            all_fullG_1sg_ratios.append(rg_mu)
                            all_fullG_pmix_shifts.append(pMix_pct)
                        else:
                            all_fullG_D0_shifts_500.append(dD0_pct)
                            all_fullG_1sg_ratios_500.append(rg_mu)

        # Print fixed-ah Trunc3/Full-G summary for this potential
        for ah in (0.500, 0.365):
            r_d2 = [m_store[(False, ah, a)][1] / m_store[(True, ah, a)][1] for a in ("1.36", "1.72", "2.34")]
            r_a2 = [m_store[(False, ah, a)][2] / m_store[(True, ah, a)][2] for a in ("1.36", "1.72", "2.34")]
            all_k0_dbar2_ratios[ah].extend(r_d2)
            all_k0_a2_ratios[ah].extend(r_a2)
            all_k0_a2_ratios_136[ah].append(r_a2[0])
            print(f"    -> Fixed ah={ah:.3f} Trunc3/Full-G: Dbar2 ratio = ({r_d2[0]:.2f}x, {r_d2[1]:.2f}x, {r_d2[2]:.2f}x) | 2Sy ratio = ({r_a2[0]:.2f}x, {r_a2[1]:.2f}x, {r_a2[2]:.2f}x)")
        for use_fg in (False, True):
            all_k0_ah_ratios[use_fg].extend([m_store[(use_fg, 0.500, a)][1] / m_store[(use_fg, 0.365, a)][1] for a in ("1.36", "1.72", "2.34")])

    print(f"\n  SUMMARY K=0 (Full-G_C vs matched unmixed across all 3 pots x 3 a_v):")
    print(f"    D_0 shift vs matched unmixed:  ah=0.365 -> +{min(all_fullG_D0_shifts):.1f}% to +{max(all_fullG_D0_shifts):.1f}% | ah=0.500 -> +{min(all_fullG_D0_shifts_500):.1f}% to +{max(all_fullG_D0_shifts_500):.1f}%")
    print(f"    D_0 shift decomposition (Full-G, 0.365): envelope {min(all_fullG_env_shifts):+.1f}% to {max(all_fullG_env_shifts):+.1f}%, pure y-g mixing +{min(all_fullG_pmix_shifts):.1f}% to +{max(all_fullG_pmix_shifts):.1f}% (Trunc3 env: {min(all_trunc_env_shifts):+.1f}% to {max(all_trunc_env_shifts):+.1f}%)")
    print(f"    1Sg mixed/unmixed at 2.20 eV:  ah=0.365 -> {min(all_fullG_1sg_ratios):.2f} to {max(all_fullG_1sg_ratios):.2f} | ah=0.500 -> {min(all_fullG_1sg_ratios_500):.2f} to {max(all_fullG_1sg_ratios_500):.2f}")
    print(f"    Fixed-ah Trunc3/Full-G Dbar2:  ah=0.500 -> {min(all_k0_dbar2_ratios[0.500]):.2f}-{max(all_k0_dbar2_ratios[0.500]):.2f}x | ah=0.365 -> {min(all_k0_dbar2_ratios[0.365]):.2f}-{max(all_k0_dbar2_ratios[0.365]):.2f}x")
    print(f"    Separate ah(0.5->0.365) Dbar2: Trunc3 -> {min(all_k0_ah_ratios[False]):.2f}-{max(all_k0_ah_ratios[False]):.2f}x | Full-G -> {min(all_k0_ah_ratios[True]):.2f}-{max(all_k0_ah_ratios[True]):.2f}x")
    print(f"    Fixed-ah Trunc3/Full-G 2Sy:    ah=0.500 -> {min(all_k0_a2_ratios[0.500]):.2f}-{max(all_k0_a2_ratios[0.500]):.2f}x (av=1.36: {min(all_k0_a2_ratios_136[0.500]):.2f}-{max(all_k0_a2_ratios_136[0.500]):.2f}x) | ah=0.365 -> {min(all_k0_a2_ratios[0.365]):.2f}-{max(all_k0_a2_ratios[0.365]):.2f}x (av=1.36: {min(all_k0_a2_ratios_136[0.365]):.2f}-{max(all_k0_a2_ratios_136[0.365]):.2f}x)")
    assert 14.0 < min(all_fullG_D0_shifts) < 17.0 and 26.0 < max(all_fullG_D0_shifts) < 29.0
    assert 0.74 < min(all_fullG_1sg_ratios) < 0.80 and 1.00 < max(all_fullG_1sg_ratios) < 1.05
    assert 3.3 < min(all_k0_dbar2_ratios[0.365]) and max(all_k0_dbar2_ratios[0.500]) < 5.0

    # State-by-state green spectral-weight sum rule & K=0 Gamma_3^- absorption decomposition
    # (1Sy, 2Sy, 1Sg, 3Sy, 3Dy, 4Sy, 4Dy, higher n>=5 bound states, and yellow continuum above Eg)
    print("\n  State-by-State Spectral Weight Sum Rule & K=0 Absorption Decomposition (Haken V0=0.490, Full-G_C, av=2.34 nm, ah=0.365):")
    L_b22 = np.array([b[1] for b in bas_22]); J_b22 = np.array([b[2] for b in bas_22])
    M_yL0_22 = M_22 * np.outer((J_b22 < 1.0) & (L_b22 == 0), (J_b22 < 1.0) & (L_b22 == 0))
    M_yL2_22 = M_22 * np.outer((J_b22 < 1.0) & (L_b22 == 2), (J_b22 < 1.0) & (L_b22 == 2))
    # Fitted D0, Dbar2 for Haken V0=0.490 Full-G_C (av=2.34, ah=0.365)
    base_490_234 = np.array([
        alpha_prefactor_um(e, 2.61, q, 1.0, 0.0) * eval_k0_state(V_h490[:, 1], proj_22, q, e, True, A_V_FIG1_NM, RY_V_FIG1_EV, 0.365)[0]
        for e, q in zip(E_EXP3B, q_fit_unm)
    ])
    c1_490, c0_490 = np.polyfit(q_fit_unm ** 2, np.sqrt(a_fit / base_490_234), 1)
    D0_490_234, D2_490_234 = c0_490, c1_490 / c0_490

    def eval_k0_inc(vec, Q_nm, E_eV, av, ryv, ah):
        c2, _, ci = eval_k0_state(vec, proj_22, Q_nm, E_eV, True, av, ryv, ah)
        inc = c2 / ci if ci > 1e-12 else 0.0
        return c2, inc, ci

    g5_all_490 = [k for k in range(len(E_h490)) if sf490 * tpa_r490[k] > 1e-4]
    st_labels = {1: "1Sy", 3: "2Sy", 5: "1Sg", 7: "3Sy", 11: "3Dy", 13: "4Sy", 17: "4Dy"}
    print(f"    {'State':<10s} {'E(eV)':>7s} {'f_rel':>6s} | {'gp%':>6s} {'gL0%':>6s} {'yL0%':>6s} {'yL2%':>6s} | {'c2(Q=0)':>7s} {'inc(0)':>7s} {'coh/inc':>7s} | {'a(2.18)':>7s} {'a(2.20)':>7s} {'a(2.22)':>7s}")
    sum_n = {k: 0.0 for k in ('gp', 'gL0', 'f', 'c2', 'inc', 'a18', 'a20', 'a22')}
    sum_r = {k: 0.0 for k in ('gp', 'gL0', 'f', 'c2', 'inc', 'a18', 'a20', 'a22')}
    hi_34_gL0 = 0.0; hi_n3_a20 = 0.0
    for k in g5_all_490:
        vec = V_h490[:, k]
        gp_k = 100.0 * float(vec @ Mg_22 @ vec); gL0_k = 100.0 * float(vec @ MgL0_22 @ vec)
        yL0_k = 100.0 * float(vec @ M_yL0_22 @ vec); yL2_k = 100.0 * float(vec @ M_yL2_22 @ vec)
        fr_k = sf490 * tpa_r490[k]
        c2_0, inc_0, ci_0 = eval_k0_inc(vec, 0.0, 2.20, A_V_FIG1_NM, RY_V_FIG1_EV, 0.365)
        Mk = 2.61 if k in (1, 5) else 2.08
        Eth = 2.0330 if k == 1 else (2.1378 if k == 3 else (2.1544 if k == 5 else E_h490[k]))
        a_vals = []
        for Ep in (2.18, 2.20, 2.22):
            dE_p = Ep - HW3_EV - Eth
            if dE_p <= 0.0:
                a_vals.append(0.0)
            else:
                qm_p = math.sqrt(2 * Mk * M0 * dE_p * E_CH) / HBAR * 1e-9
                c2_p, _, _ = eval_k0_state(vec, proj_22, qm_p, Ep, True, A_V_FIG1_NM, RY_V_FIG1_EV, 0.365)
                a_vals.append(alpha_prefactor_um(Ep, Mk, qm_p, D0_490_234, D2_490_234) * c2_p)
        if k in (7, 11, 13, 17):
            hi_34_gL0 += gL0_k
        if k not in (1, 3, 5):
            hi_n3_a20 += a_vals[1]
        if k in st_labels:
            print(f"    {st_labels[k]:<10s} {E_h490[k]:7.4f} {fr_k:6.2f} | {gp_k:6.2f} {gL0_k:6.2f} {yL0_k:6.2f} {yL2_k:6.2f} | {c2_0:7.4f} {inc_0:7.4f} {ci_0:7.3f} | {a_vals[0]:7.5f} {a_vals[1]:7.5f} {a_vals[2]:7.5f}")
            for dk, val in [('gp', gp_k), ('gL0', gL0_k), ('f', fr_k), ('c2', c2_0), ('inc', inc_0), ('a18', a_vals[0]), ('a20', a_vals[1]), ('a22', a_vals[2])]:
                sum_n[dk] += val
            if k in (7, 11, 13, 17):
                assert ci_0 > 1.45, f"Higher mixed state {st_labels[k]} must interfere constructively"
        else:
            for dk, val in [('gp', gp_k), ('gL0', gL0_k), ('f', fr_k), ('c2', c2_0), ('inc', inc_0), ('a18', a_vals[0]), ('a20', a_vals[1]), ('a22', a_vals[2])]:
                sum_r[dk] += val
    print(f"    {'Other n>=5':<10s} {'2.168+':>7s} {sum_r['f']:6.2f} | {sum_r['gp']:6.2f} {sum_r['gL0']:6.2f} {'---':>6s} {'---':>6s} | {sum_r['c2']:7.4f} {sum_r['inc']:7.4f} {sum_r['c2']/sum_r['inc']:7.3f} | {sum_r['a18']:7.5f} {sum_r['a20']:7.5f} {sum_r['a22']:7.5f}")
    tot_b = {dk: sum_n[dk] + sum_r[dk] for dk in sum_n}
    sumrule_rat = tot_b['c2'] / tot_b['inc']
    print(f"    {'ALL BOUND':<10s} {'<2.172':>7s} {tot_b['f']:6.2f} | {tot_b['gp']:6.2f} {tot_b['gL0']:6.2f} {'---':>6s} {'---':>6s} | {tot_b['c2']:7.4f} {tot_b['inc']:7.4f} {sumrule_rat:7.3f} | {tot_b['a18']:7.5f} {tot_b['a20']:7.5f} {tot_b['a22']:7.5f}")
    print(f"    Yellow continuum complement (E > Eg=2.17208 eV): g_L0 = {100.0 - tot_b['gL0']:.2f}% | 3S/3D+4S/4D g_L0={hi_34_gL0:.2f}%, all n>=3 a(2.20)={hi_n3_a20:.5f} um^-1")
    assert abs(sumrule_rat - 1.0) < 1e-3, f"Completeness interference sum rule failed: {sumrule_rat}"
    assert 70.0 < tot_b['gL0'] < 75.0 and 15.0 < hi_34_gL0 < 17.0

    # ------------------------------------------------------------------
    # SECTION 4: Full 3D Finite-K Multiband Dispersions ([001], [110], [111])
    #            & O_h Cubic-Harmonic Directional Integration (2.15-2.24 eV)
    # ------------------------------------------------------------------
    print("\n[4] Full 3D Finite-K Multiband H(K) ([001], [110], [111]), Cubic Invariants & 2.15-2.24 eV Spectrum")
    n_fk, L_fk, F_fk, a_fk = 16, 5, 4.5, 16.0
    r_au_fk, r2_w_fk, U_fk = build_radial_grid(n_fk, L_fk, a_fk, npts=320)

    # 4a. Build unified 3D model (V0=0.490) and compute bare K->0 cubic invariants for V0=0.539 (Schweiner 2017b Table II)
    t_fk = time.time()
    mdl_3d = build_twostage_3d_model(n_fk, L_fk, F_fk, a_fk, V0_eV=0.490)
    inv_539 = eval_pt_cubic_invariants(mdl_3d, V0_override_eV=0.539)
    print("  Bare K->0 cubic dispersion invariants (Haken V0=0.539; Schweiner 2017b Tab II 1Sy: D1=1.727, D3=-0.156, D5=+0.213):")
    for lbl in ('1Sy', '2Sy', '1Sg'):
        r_i = inv_539[lbl]
        print(f"    {lbl}: E={r_i['E']:.4f} eV (gp={r_i['gp']:.2f}%) | Delta_1={r_i['D1']:.4f}, Delta_3={r_i['D3']:+.4f}, Delta_5={r_i['D5']:+.4f} | M_bare={r_i['M_avg']:.3f} m0 | err110={r_i['err110']:.2e}")
    assert 2.00 < inv_539['1Sy']['M_avg'] < 2.25 and inv_539['1Sy']['D3'] < 0 and inv_539['1Sy']['D5'] > 0
    assert inv_539['1Sg']['M_avg'] < inv_539['1Sy']['M_avg'] and inv_539['1Sg']['D3'] > 0 and inv_539['1Sg']['D5'] < 0

    # 4b. Unified 3D finite-K diagonalization for V0=0.490 (56 K-pts, dK=0.08 nm^-1, [001]/[110]/[111])
    Ut_fk = mdl_3d['sp'].build_radial_eval(r_au_fk)
    ne12_3d, dim_3d = 2 * mdl_3d['ne6'], mdl_3d['dim_p']
    K_grid = np.linspace(0.04, 4.44, 56)
    dK = K_grid[1] - K_grid[0]
    e_hi_au = (2.244 - p['Eg']) / HARTREE_EV

    def solve_3d_dirs(mdl_in, ah_g, directions=("[001]", "[110]", "[111]")):
        H1_oe6, H2_ee6, H2_oo6 = mdl_in['build_H12_for_gauge'](ah_g)
        ne12_m, dim_m = 2 * mdl_in['ne6'], mdl_in['dim_p']
        out_dirs = {}
        for dn in directions:
            d_hat, blks = mdl_in['dir_blocks'][dn]
            H1_oe = sum(d_hat[b] * H1_oe6[b] for b in range(3))
            H1_p = np.zeros((dim_m, dim_m), dtype=complex)
            H1_oe12 = np.kron(H1_oe, np.eye(2))
            H1_p[ne12_m:, :ne12_m] = H1_oe12; H1_p[:ne12_m, ne12_m:] = H1_oe12.T.conj()
            H2_p = np.zeros((dim_m, dim_m), dtype=complex)
            H2_p[:ne12_m, :ne12_m] = np.kron(sum(d_hat[a] * d_hat[b] * H2_ee6[a][b] for a in range(3) for b in range(3)), np.eye(2))
            H2_p[ne12_m:, ne12_m:] = np.kron(sum(d_hat[a] * d_hat[b] * H2_oo6[a][b] for a in range(3) for b in range(3)), np.eye(2))
            H2_p = 0.5 * (H2_p + H2_p.T.conj())
            blk_list = []
            for B, wt, lbl_b, sy_p, sg_p in blks:
                m_h0 = B.T.conj() @ mdl_in['H0_p'] @ B; h0 = 0.5 * (m_h0 + m_h0.T.conj())
                m_h1 = B.T.conj() @ H1_p @ B; h1 = 0.5 * (m_h1 + m_h1.T.conj())
                m_h2 = B.T.conj() @ H2_p @ B; h2 = 0.5 * (m_h2 + m_h2.T.conj())
                m_pg = B.T.conj() @ mdl_in['Pg_p'] @ B; pg = 0.5 * (m_pg + m_pg.T.conj())
                Wb_b, Wv_b = build_W_block(mdl_in, B, d_hat, sy_p, sg_p)
                e0_b = eigh(h0, subset_by_index=[0, 29], eigvals_only=True, driver='evr', check_finite=False)
                E0_b = p['Eg'] + e0_b * HARTREE_EV
                idx1 = int(np.argmin(np.abs(E0_b - 2.035)))
                resK = []
                for K_nm in K_grid:
                    Ka = K_nm * A0_NM
                    Hb = h0 + Ka * h1 + (Ka ** 2) * h2
                    if K_nm <= 2.86:
                        ev, vec = eigh(Hb, subset_by_value=[-1.0, e_hi_au], driver='evr', check_finite=False)
                        if len(ev) <= idx1:
                            ev, vec = eigh(Hb, subset_by_index=[0, idx1], driver='evr', check_finite=False)
                    else:
                        ev, vec = eigh(Hb, subset_by_index=[0, idx1], driver='evr', check_finite=False)
                    resK.append((K_nm, p['Eg'] + ev * HARTREE_EV, vec))
                blk_list.append(dict(lbl=lbl_b, wt=wt, idx1=idx1, E0_1s=E0_b[idx1], E0_b=E0_b, resK=resK, Wb=Wb_b, Wv=Wv_b, pg=pg))
            out_dirs[dn] = blk_list
        return out_dirs

    dir_sols = solve_3d_dirs(mdl_3d, ah_b, ("[001]", "[110]", "[111]"))
    print(f"  Full 3D finite-K diagonalization ([001]/[110]/[111], {len(K_grid)} K-pts) completed in {time.time() - t_fk:.1f}s.")

    _G_fk_cache = {}
    def _get_G_fk(E_, use_fullG, av, ryv):
        key = (round(float(E_), 6), bool(use_fullG), round(float(av), 6))
        if key not in _G_fk_cache:
            Gb = G_coulomb_full_code(r_au_fk, E_, Eg_b, RY_B_EV, A_B_NM) if use_fullG else G_truncated_code(r_au_fk, E_, Eg_b, RY_B_EV, A_B_NM)
            Gv = G_coulomb_full_code(r_au_fk, E_, E1S_V_EV + ryv, ryv, av) if use_fullG else G_truncated_code(r_au_fk, E_, E1S_V_EV + ryv, ryv, av)
            _G_fk_cache[key] = (Gb, Gv)
        return _G_fk_cache[key]

    _rad_fk_cache = {}
    def _get_rad_fk(E_, use_fullG, av, ryv, Q_nm, ah):
        key = (round(float(E_), 6), bool(use_fullG), round(float(av), 6), round(float(Q_nm), 6), round(float(ah), 6))
        if key not in _rad_fk_cache:
            Gb_r, Gv_r = _get_G_fk(E_, use_fullG, av, ryv)
            arg = ah * (Q_nm * A0_NM) * r_au_fk
            rbs, rvs = [], []
            for L in range(L_fk + 1):
                w_jL = r2_w_fk * spherical_jn(L, arg)
                rbs.append(Ut_fk[L] @ (w_jL * Gb_r))
                rvs.append(Ut_fk[L] @ (w_jL * Gv_r))
            _rad_fk_cache[key] = (rbs, rvs)
        return _rad_fk_cache[key]

    def eval_m_blk(Wb, Wv, Gb_r, Gv_r, Q_nm, ah, E_=None, use_fullG=None, av=None, ryv=None):
        if E_ is not None:
            rbs, rvs = _get_rad_fk(E_, use_fullG, av, ryv, Q_nm, ah)
            return sum(Wb[L] @ rbs[L] for L in range(L_fk + 1)), sum(Wv[L] @ rvs[L] for L in range(L_fk + 1))
        arg = ah * (Q_nm * A0_NM) * r_au_fk
        mb = sum(Wb[L] @ (Ut_fk[L] @ (r2_w_fk * spherical_jn(L, arg) * Gb_r)) for L in range(L_fk + 1))
        mv = sum(Wv[L] @ (Ut_fk[L] @ (r2_w_fk * spherical_jn(L, arg) * Gv_r)) for L in range(L_fk + 1))
        return mb, mv

    # Cross-check independent coupled-basis build_and_solve_finiteK_001 vs Cartesian [001] (n=10, L=3, F=3.5 at K=1.0, 2.0)
    Gb_chk = G_coulomb_full_code(r_au_fk, 2.20, Eg_b, RY_B_EV, A_B_NM)
    Gv_chk = G_coulomb_full_code(r_au_fk, 2.20, E1S_V_EV + RY_V_FIG1_EV, RY_V_FIG1_EV, A_V_FIG1_NM)
    _, _, U_sym_c = build_radial_grid(10, 3, 16.0, npts=200)
    max_ev_xchk, max_amp_xchk = 0.0, 0.0
    for mft in (0, 1):
        sol_c = build_and_solve_finiteK_001(10, 3, 3.5, 16.0, mft, V0_eV=0.490, K_grid=[1.0, 2.0])
        assert sol_c['q1_asym'] < 1e-13 and sol_c['herm_H1'] < 1e-13 and sol_c['max_im'] < 1e-14 and sol_c['sym_H1'] < 1e-13
        Wb_c, Wv_c = build_Qz_projection_matrices(sol_c['basis'], mft, 10, 3)
        Wb_Pc = {L: sol_c['P'].T @ Wb_c[L] for L in range(4)}
        Wv_Pc = {L: sol_c['P'].T @ Wv_c[L] for L in range(4)}
        B_s, _, _, sy_s, sg_s = mdl_sym['dir_blocks']["[001]"][1][mft]
        d001_s = mdl_sym['dir_blocks']["[001]"][0]
        Wb_s, Wv_s = build_W_block(mdl_sym, B_s, d001_s, sy_s, sg_s)
        H1_oe_s = np.kron(mdl_sym['H1_oe6'][2], np.eye(2))
        H1_s_z = np.zeros((dim_s, dim_s), dtype=complex); H1_s_z[ne12_s:, :ne12_s] = H1_oe_s; H1_s_z[:ne12_s, ne12_s:] = H1_oe_s.T.conj()
        H2_s_z = np.zeros((dim_s, dim_s), dtype=complex); H2_s_z[:ne12_s, :ne12_s] = np.kron(mdl_sym['H2_ee6'][2][2], np.eye(2)); H2_s_z[ne12_s:, ne12_s:] = np.kron(mdl_sym['H2_oo6'][2][2], np.eye(2))
        h0_s = 0.5 * ((B_s.T.conj() @ mdl_sym['H0_p'] @ B_s) + (B_s.T.conj() @ mdl_sym['H0_p'] @ B_s).T.conj())
        h1_s = 0.5 * ((B_s.T.conj() @ H1_s_z @ B_s) + (B_s.T.conj() @ H1_s_z @ B_s).T.conj())
        h2_s = 0.5 * ((B_s.T.conj() @ H2_s_z @ B_s) + (B_s.T.conj() @ H2_s_z @ B_s).T.conj())
        idx1_c = 1 if mft == 0 else 0
        for ik_c, K_chk in enumerate((1.0, 2.0)):
            Ka_c = K_chk * A0_NM
            ev_s, vc_s = eigh(h0_s + Ka_c * h1_s + (Ka_c ** 2) * h2_s)
            E_cart = p['Eg'] + ev_s * HARTREE_EV
            E_coup, V_coup = sol_c['res_K'][ik_c][1], sol_c['res_K'][ik_c][2]
            max_ev_xchk = max(max_ev_xchk, float(np.max(np.abs(E_cart[:20] - E_coup[:20]))))
            arg_c = ah_b * Ka_c * r_sym
            mb_r = sum(Wb_Pc[L] @ (U_sym_c[L] @ (r2w_sym * spherical_jn(L, arg_c) * Gb_sym)) for L in range(4))
            mv_r = sum(Wv_Pc[L] @ (U_sym_c[L] @ (r2w_sym * spherical_jn(L, arg_c) * Gv_sym)) for L in range(4))
            a2_coup = float(((mb_r + mv_r) @ V_coup[:, idx1_c]) ** 2)
            mb_k = sum(Wb_s[L] @ (Ut_sym[L] @ (r2w_sym * spherical_jn(L, arg_c) * Gb_sym)) for L in range(4))
            mv_k = sum(Wv_s[L] @ (Ut_sym[L] @ (r2w_sym * spherical_jn(L, arg_c) * Gv_sym)) for L in range(4))
            a2_cart = float(abs(np.vdot(vc_s[:, idx1_c], mb_k + mv_k)) ** 2)
            max_amp_xchk = max(max_amp_xchk, abs(a2_cart - a2_coup) / a2_coup)
    assert max_ev_xchk < 1e-12 and max_amp_xchk < 1e-11
    print(f"  PASS: Coupled-basis vs Cartesian [001] cross-check (K=1.0,2.0): max dE={max_ev_xchk:.2e} eV, max |A|^2 rel err={max_amp_xchk:.2e}")

    # 4c. Finite-K avoided-crossing re-localization of 1Sg on [001] (K=1.48, 1.72, 1.96) & across [001]/[110]/[111]
    blk001_1 = dir_sols["[001]"][1]
    E1sg_0 = 2.1562; c_m_sec = (HBAR ** 2 * 1e18) / (2.0 * M0 * E_CH)
    sec_info = []
    for K_tgt in (1.48, 1.72, 1.96):
        ik = int(np.argmin(np.abs(K_grid - K_tgt)))
        Kb, EK, VK = blk001_1['resK'][ik]
        gp = 100.0 * float(np.real(VK[:, 2].conj() @ blk001_1['pg'] @ VK[:, 2]))
        M_sec = c_m_sec * (Kb ** 2) / (EK[2] - E1sg_0)
        sec_info.append((Kb, EK[2], gp, M_sec))
    print(f"  Finite-K avoided-crossing check ([001] MFt=1, K=0 1Sg: E={E1sg_0:.4f} eV, gp=33.0%):")
    for Kb, Ek2, gp, Msec in sec_info:
        print(f"    K={Kb:.2f} nm^-1 (st#2): E={Ek2:.4f} eV, gp={gp:.1f}%, M_sec={Msec:.2f} m0")
    assert sec_info[0][2] > 60.0 and sec_info[1][2] > 55.0 and 3.4 < sec_info[1][3] < 4.6
    ik_172 = int(np.argmin(np.abs(K_grid - 1.72)))
    print(f"  Optically bright re-localized 1Sg core across [001]/[110]/[111] at K={K_grid[ik_172]:.2f} nm^-1:")
    for dn in ("[001]", "[110]", "[111]"):
        for b in dir_sols[dn]:
            Kb, EK, VK = b['resK'][ik_172]
            mb_k, mv_k = eval_m_blk(b['Wb'], b['Wv'], Gb_chk, Gv_chk, Kb, ah_b)
            a2s = np.abs((mb_k + mv_k).conj() @ VK) ** 2
            j_br = b['idx1'] + 1 + int(np.argmax(a2s[b['idx1'] + 1:min(len(EK), b['idx1'] + 12)]))
            gp_br = 100.0 * float(np.real(VK[:, j_br].conj() @ b['pg'] @ VK[:, j_br]))
            M_sec = c_m_sec * (Kb ** 2) / (EK[j_br] - E1sg_0)
            print(f"    {dn} {b['lbl']:3s} (wt={b['wt']:.2f}): st#{j_br:2d} E={EK[j_br]:.4f} eV, gp={gp_br:5.1f}%, |A|^2={a2s[j_br]:.4f}, M_sec={M_sec:.2f} m0")

    dE_shift = 2.0330 - dir_sols["[001]"][0]['E0_1s']
    E_eval = np.array([2.15, 2.16, 2.17, 2.18, 2.19, 2.20, 2.21, 2.22, 2.23, 2.24])
    sigma_eV = 0.0030

    # Cache per-direction Q-dependent unscaled (D0=1, D2=0) arrays so 3D-avg & single-dir fits share all work!
    _dir_1sy_cache, _dir_hi_cache = {}, {}
    def get_1sy_terms(sols_id, dn, blks, E_, use_fullG, av, ryv, ah):
        key = (sols_id, dn, round(float(E_), 6), bool(use_fullG), round(float(av), 6), round(float(ah), 6))
        if key not in _dir_1sy_cache:
            target = E_ - HW3_EV
            terms = []
            for b in blks:
                idx1 = b['idx1']
                Ek = np.array([EK[idx1] + dE_shift for _, EK, _ in b['resK']])
                ih = int(np.searchsorted(Ek, target))
                if not (0 < ih < len(K_grid)):
                    continue
                tl = (target - Ek[ih - 1]) / (Ek[ih] - Ek[ih - 1])
                Kb = K_grid[ih - 1] + tl * dK; dEdK = (Ek[ih] - Ek[ih - 1]) / dK
                va, vb = b['resK'][ih - 1][2][:, idx1], b['resK'][ih][2][:, idx1]
                ov = np.vdot(va, vb)
                if abs(ov) > 1e-12:
                    vb = vb * np.exp(-1j * np.angle(ov))
                vq = (1.0 - tl) * va + tl * vb
                mb, mv = eval_m_blk(b['Wb'], b['Wv'], None, None, Kb, ah, E_, use_fullG, av, ryv)
                c_base = b['wt'] * prefactor_Qint_um(E_, 1.0, 0.0, Kb) * (Kb ** 2 / dEdK) * float(abs(np.vdot(vq, mb + mv)) ** 2)
                terms.append((Kb, c_base, b['wt']))
            _dir_1sy_cache[key] = terms
        return _dir_1sy_cache[key]

    def get_hi_terms(sols_id, dn, blks, E_, use_fullG, av, ryv, ah):
        key = (sols_id, dn, round(float(E_), 6), bool(use_fullG), round(float(av), 6), round(float(ah), 6))
        if key not in _dir_hi_cache:
            target = E_ - HW3_EV
            terms = []
            for b in blks:
                idx1 = b['idx1']
                for Kb, EK, VK in b['resK']:
                    if len(EK) <= idx1 + 1:
                        continue
                    EK_hi = EK[idx1 + 1:] + dE_shift
                    ms = np.abs(EK_hi - target) < 4.5 * sigma_eV
                    if not np.any(ms):
                        continue
                    mb, mv = eval_m_blk(b['Wb'], b['Wv'], None, None, Kb, ah, E_, use_fullG, av, ryv)
                    VK_m = VK[:, idx1 + 1:][:, ms]
                    a2s = np.abs((mb + mv).conj() @ VK_m) ** 2
                    g = np.exp(-0.5 * ((EK_hi[ms] - target) / sigma_eV) ** 2) / (math.sqrt(2 * math.pi) * sigma_eV)
                    c_base = b['wt'] * prefactor_Qint_um(E_, 1.0, 0.0, Kb) * (Kb ** 2 * dK) * float(np.dot(a2s, g))
                    terms.append((Kb, c_base))
            _dir_hi_cache[key] = terms
        return _dir_hi_cache[key]

    def eval_1sy_dir(blks, E_, use_fullG, av, ryv, ah, D0, D2, sols_id=0, dn=""):
        terms = get_1sy_terms(sols_id, dn, blks, E_, use_fullG, av, ryv, ah)
        vs = sum(cb * ((D0 * (1.0 + D2 * (Kb ** 2))) ** 2) for Kb, cb, _ in terms)
        q2a = sum(wt * (Kb ** 2) for Kb, _, wt in terms)
        return vs, q2a

    def eval_hi_dir(blks, E_, use_fullG, av, ryv, ah, D0, D2, decompose=False, sols_id=0, dn=""):
        if not decompose:
            terms = get_hi_terms(sols_id, dn, blks, E_, use_fullG, av, ryv, ah)
            return sum(cb * ((D0 * (1.0 + D2 * (Kb ** 2))) ** 2) for Kb, cb in terms)
        target = E_ - HW3_EV
        ahi = 0.0
        dec = {"core40": 0.0, "low_2Sy1Sg": 0.0, "mid_34SD": 0.0, "hi_n5": 0.0}
        for b in blks:
            idx1 = b['idx1']
            for Kb, EK, VK in b['resK']:
                if len(EK) <= idx1 + 1:
                    continue
                EK_hi = EK[idx1 + 1:] + dE_shift
                ms = np.abs(EK_hi - target) < 4.5 * sigma_eV
                if not np.any(ms):
                    continue
                mb, mv = eval_m_blk(b['Wb'], b['Wv'], None, None, Kb, ah, E_, use_fullG, av, ryv)
                VK_m = VK[:, idx1 + 1:][:, ms]
                a2s = np.abs((mb + mv).conj() @ VK_m) ** 2
                g = np.exp(-0.5 * ((EK_hi[ms] - target) / sigma_eV) ** 2) / (math.sqrt(2 * math.pi) * sigma_eV)
                fac = b['wt'] * prefactor_Qint_um(E_, D0, D2, Kb) * (Kb ** 2 * dK)
                ahi += fac * float(np.dot(a2s, g))
                idxs_m = np.where(ms)[0]
                gps_m = 100.0 * np.real(np.einsum('ij,ik,kj->j', VK_m.conj(), b['pg'], VK_m))
                for li, rj in enumerate(idxs_m):
                    c_v = fac * float(a2s[li] * g[li])
                    if gps_m[li] > 40.0:
                        dec["core40"] += c_v
                    abs_j = idx1 + 1 + rj
                    e0_j = b['E0_b'][abs_j] if abs_j < len(b['E0_b']) else 2.20
                    if e0_j < 2.159:
                        dec["low_2Sy1Sg"] += c_v
                    elif e0_j < 2.168:
                        dec["mid_34SD"] += c_v
                    else:
                        dec["hi_n5"] += c_v
        return ahi, dec

    def fit_and_eval_fk(sols_dict, d_weights, use_fullG, av, ryv, ah):
        sid = id(sols_dict)
        bf, qf = [], []
        for E_ in E_EXP3B:
            vs_w, q2_w = 0.0, 0.0
            for dn, w in d_weights.items():
                v_, q_ = eval_1sy_dir(sols_dict[dn], E_, use_fullG, av, ryv, ah, 1.0, 0.0, sid, dn)
                vs_w += w * v_; q2_w += w * q_
            bf.append(vs_w); qf.append(q2_w)
        c1, c0 = np.polyfit(qf, np.sqrt(a_fit / np.array(bf)), 1)
        D0_f, D2_f = c0, c1 / c0
        p4 = [sum(w * eval_1sy_dir(sols_dict[dn], E_, use_fullG, av, ryv, ah, D0_f, D2_f, sid, dn)[0] for dn, w in d_weights.items())
              for E_ in [2.09, 2.10, 2.11, 2.12]]
        cal = float(np.mean(EXP_FIGS4[:4] / np.array(p4)))
        rows, diffs = {}, []
        for E_ in E_eval:
            a1 = sum(w * eval_1sy_dir(sols_dict[dn], E_, use_fullG, av, ryv, ah, D0_f, D2_f, sid, dn)[0] for dn, w in d_weights.items())
            ahi = sum(w * eval_hi_dir(sols_dict[dn], E_, use_fullG, av, ryv, ah, D0_f, D2_f, False, sid, dn) for dn, w in d_weights.items())
            aP = float(np.interp(E_, E_FIGS4, P_ABS_FIGS4))
            dEg4 = max(E_ - 0.0821 - 2.033, 0.0)
            ag4 = 6.56e-7 * (math.sqrt(2 * 2.61 * M0 * dEg4 * E_CH) / HBAR) * 1e-6 if dEg4 > 0 else 0.0
            exp_ = float(np.interp(E_, E_FIGS4, EXP_FIGS4))
            tot = a1 + ahi + aP + ag4
            rows[E_] = (a1, ahi, aP + ag4, tot, exp_)
            if 2.15 <= E_ <= 2.201:
                diffs.append(abs(tot - exp_))
        return dict(D0=D0_f, D2=D2_f, cal=cal, mae=float(np.mean(diffs)), rows=rows)

    # 4d. Full 12-row Fixed-alpha_h Summary for BOTH 3D Cubic-Harmonic Avg AND [001]-only
    fk3d_store, fk001_store = {}, {}
    print("\n  Finite-K 3D Cubic-Harmonic Avg (w=10/35, 16/35, 9/35) — Fixed-alpha_h Trunc3 vs Full-G_C:")
    print(f"    {'G_fn':<6s} {'ah':>5s} {'av':>4s} | {'D0_3D':>6s} {'D2_3D':>8s} {'F4/3b':>6s} | {'1Sy(2.20)':>9s} {'hi(2.20)':>8s} {'TOT(2.20)':>9s} | {'MAE(15-20)':>10s}")
    for use_fullG in (False, True):
        g_name = "Full-G" if use_fullG else "Trunc3"
        for ah_lbl, ah_val in ((0.500, 0.500), (0.365, ah_b)):
            for av_lbl, av, ryv, _ in AV_CONFIGS:
                res3 = fit_and_eval_fk(dir_sols, W_OH, use_fullG, av, ryv, ah_val)
                fk3d_store[(use_fullG, ah_lbl, av_lbl)] = res3
                r220 = res3['rows'][2.20]
                print(f"    {g_name:<6s} {ah_lbl:5.3f} {av_lbl:>4s} | {res3['D0']:6.3f} {res3['D2']:+8.5f} {res3['cal']:6.4f} | {r220[0]:9.5f} {r220[1]:8.5f} {r220[3]:9.5f} | {res3['mae']:10.5f}")
                fk001_store[(use_fullG, ah_lbl, av_lbl)] = fit_and_eval_fk(dir_sols, {"[001]": 1.0}, use_fullG, av, ryv, ah_val)

    print("\n  Finite-K 3D Fixed-alpha_h Trunc3/Full-G Dbar2 Ratios (and [001]-only in brackets):")
    fk3d_d2_rats = {0.500: [], 0.365: []}
    for ah_lbl in (0.500, 0.365):
        for av_lbl, _, _, _ in AV_CONFIGS:
            r3 = fk3d_store[(False, ah_lbl, av_lbl)]['D2'] / fk3d_store[(True, ah_lbl, av_lbl)]['D2']
            r0 = fk001_store[(False, ah_lbl, av_lbl)]['D2'] / fk001_store[(True, ah_lbl, av_lbl)]['D2']
            fk3d_d2_rats[ah_lbl].append(r3)
            print(f"    ah={ah_lbl:.3f}, av={av_lbl}: 3D={r3:.2f}x ({fk3d_store[(False,ah_lbl,av_lbl)]['D2']:+.5f} -> {fk3d_store[(True,ah_lbl,av_lbl)]['D2']:+.5f}) | [001]={r0:.2f}x ({fk001_store[(False,ah_lbl,av_lbl)]['D2']:+.5f} -> {fk001_store[(True,ah_lbl,av_lbl)]['D2']:+.5f})")
    assert 4.0 < min(fk3d_d2_rats[0.365]) and max(fk3d_d2_rats[0.500]) < 5.0

    # 4e. Directional Anisotropy Comparison ([001], [110], [111] vs 3D-avg; Full-G_C, ah=0.364644)
    print("\n  Directional Anisotropy Comparison ([001], [110], [111] vs 3D Cubic-Harmonic Avg; Full-G_C, ah=0.364644):")
    print(f"    {'av':>4s} {'Dir':>6s} | {'D0':>6s} {'Dbar2':>8s} {'F4/3b':>6s} | {'1Sy(2.20)':>9s} {'hi(2.20)':>8s} {'TOT(2.20)':>9s} | {'MAE(15-20)':>10s}")
    for av_lbl, av, ryv, _ in AV_CONFIGS:
        for dn in ("[001]", "[110]", "[111]", "3D-avg"):
            rd = fk3d_store[(True, 0.365, av_lbl)] if dn == "3D-avg" else (
                 fk001_store[(True, 0.365, av_lbl)] if dn == "[001]" else fit_and_eval_fk(dir_sols, {dn: 1.0}, True, av, ryv, ah_b))
            r220 = rd['rows'][2.20]
            print(f"    {av_lbl:>4s} {dn:>6s} | {rd['D0']:6.3f} {rd['D2']:+8.5f} {rd['cal']:6.4f} | {r220[0]:9.5f} {r220[1]:8.5f} {r220[3]:9.5f} | {rd['mae']:10.5f}")

    # Matched Unmixed Full-G_C 2.15-2.24 eV Spectrum (ah=0.365) & bare-mass-matched D0 shift
    unm_spec = {}
    for av_lbl, av, ryv, _ in AV_CONFIGS:
        u_ref = unm_k0[(True, 0.365, av_lbl)]
        D0_u, D2_u = u_ref['D0'], u_ref['D2']
        rows, diffs = {}, []
        for E_ in E_eval:
            a1 = alpha_unmixed_hyd(E_, 2.0330, 2.61, 1, 0.81, False, True, av, ryv, 0.365, D0_u, D2_u)
            a2 = alpha_unmixed_hyd(E_, 2.1380, 1.56, 2, 0.81, False, True, av, ryv, 0.365, D0_u, D2_u)
            ag = alpha_unmixed_hyd(E_, 2.1544, 2.61, 1, 0.74, True,  True, av, ryv, 0.365, D0_u, D2_u)
            aP = float(np.interp(E_, E_FIGS4, P_ABS_FIGS4))
            dEg4 = max(E_ - 0.0821 - 2.033, 0.0)
            ag4 = 6.56e-7 * (math.sqrt(2 * 2.61 * M0 * dEg4 * E_CH) / HBAR) * 1e-6 if dEg4 > 0 else 0.0
            tot = a1 + a2 + ag + aP + ag4
            exp_ = float(np.interp(E_, E_FIGS4, EXP_FIGS4))
            rows[E_] = (a1, a2 + ag, aP + ag4, tot)
            if 2.15 <= E_ <= 2.201:
                diffs.append(abs(tot - exp_))
        unm_spec[av_lbl] = dict(D0=D0_u, D2=D2_u, mae=float(np.mean(diffs)), rows=rows)

    M_bare_1sy = inv_539['1Sy']['M_avg']
    q_fit_bare = np.array([math.sqrt(2 * M_bare_1sy * M0 * (e - HW3_EV - 2.033) * E_CH) / HBAR * 1e-9 for e in E_EXP3B])
    base_u_bare = np.array([alpha_unmixed_hyd(e, 2.033, M_bare_1sy, 1, 0.81, False, True, A_V_TAB2_NM, RY_V_TAB2_EV, 0.365, 1.0, 0.0) for e in E_EXP3B])
    c1_ub, c0_ub = np.polyfit(q_fit_bare ** 2, np.sqrt(a_fit / base_u_bare), 1)
    D0_u_bare = c0_ub
    fk3d_d0_shifts = [100.0 * (fk3d_store[(True, 0.365, a)]['D0'] / D0_u_bare - 1.0) for a in ("1.36", "1.72", "2.34")]
    print(f"\n  Finite-K 3D D_0 shift vs bare-mass-matched unmixed Full-G (M={M_bare_1sy:.3f} m0, D0_unm={D0_u_bare:.3f}):")
    print(f"    av=1.36: {fk3d_d0_shifts[0]:+.1f}%, av=1.72: {fk3d_d0_shifts[1]:+.1f}%, av=2.34: {fk3d_d0_shifts[2]:+.1f}%")
    assert 13.5 < fk3d_d0_shifts[2] < 17.5 and 24.5 < fk3d_d0_shifts[0] < 28.5

    # 4f. Full 2.15-2.24 eV Spectrum Table (Exp, SchF5, Unm, [001]-2.34, 3D-Tr1.36, 3D-F1.36/1.72/2.34)
    print("\n  Full 2.15-2.24 eV Total Absorption Spectrum (um^-1) — Matched Unmixed vs [001] & 3D Cubic-Averaged Mixed (ah=0.365):")
    print(f"    {'E(eV)':>5s} | {'Exp':>7s} {'SchF5':>7s} | {'Unm1.36':>7s} {'Unm1.72':>7s} {'Unm2.34':>7s} | {'001F234':>7s} | {'3DTr136':>7s} {'3DF1.36':>7s} {'3DF1.72':>7s} {'3DF2.34':>7s}")
    for E_ in E_eval:
        exp_ = float(np.interp(E_, E_FIGS4, EXP_FIGS4))
        sch_ = float(np.interp(E_, E_FIGS4, SUM_SCHONE_FIGS4))
        u136, u172, u234 = [unm_spec[a]['rows'][E_][3] for a in ("1.36", "1.72", "2.34")]
        f001_234 = fk001_store[(True, 0.365, "2.34")]['rows'][E_][3]
        t3d_136 = fk3d_store[(False, 0.365, "1.36")]['rows'][E_][3]
        f3d_136, f3d_172, f3d_234 = [fk3d_store[(True, 0.365, a)]['rows'][E_][3] for a in ("1.36", "1.72", "2.34")]
        print(f"    {E_:5.2f} | {exp_:7.5f} {sch_:7.5f} | {u136:7.5f} {u172:7.5f} {u234:7.5f} | {f001_234:7.5f} | {t3d_136:7.5f} {f3d_136:7.5f} {f3d_172:7.5f} {f3d_234:7.5f}")
    sch_mae = float(np.mean(np.abs(SUM_SCHONE_FIGS4[6:12] - EXP_FIGS4[6:12])))
    print(f"    MAE   |     --- {sch_mae:7.5f} | {unm_spec['1.36']['mae']:7.5f} {unm_spec['1.72']['mae']:7.5f} {unm_spec['2.34']['mae']:7.5f} | {fk001_store[(True,0.365,'2.34')]['mae']:7.5f} | {fk3d_store[(False,0.365,'1.36')]['mae']:7.5f} {fk3d_store[(True,0.365,'1.36')]['mae']:7.5f} {fk3d_store[(True,0.365,'1.72')]['mae']:7.5f} {fk3d_store[(True,0.365,'2.34')]['mae']:7.5f}")

    assert fk3d_store[(False, 0.500, "1.36")]['rows'][2.20][3] / 0.03556 > 1.65
    assert fk3d_store[(False, 0.365, "1.36")]['rows'][2.20][3] / 0.03556 > 1.85
    assert abs(fk3d_store[(True, 0.365, "2.34")]['rows'][2.20][3] / 0.03556 - 1.0) < 0.02
    assert fk3d_store[(True, 0.365, "2.34")]['mae'] < 0.0020
    assert abs(fk3d_store[(True, 0.365, "2.34")]['cal'] - 1.0) < 0.01

    # 4g. Finite-K 3D-avg State/Manifold Decomposition at 2.18, 2.20, 2.22 eV (av=2.34 nm, Full-G_C)
    D0_3d_234, D2_3d_234 = fk3d_store[(True, 0.365, "2.34")]['D0'], fk3d_store[(True, 0.365, "2.34")]['D2']
    print("\n  Finite-K 3D-avg State/Manifold Absorption Decomposition (av=2.34 nm, Full-G_C, um^-1):")
    for E_ in (2.18, 2.20, 2.22):
        a1 = sum(w * eval_1sy_dir(dir_sols[dn], E_, True, A_V_FIG1_NM, RY_V_FIG1_EV, ah_b, D0_3d_234, D2_3d_234, id(dir_sols), dn)[0] for dn, w in W_OH.items())
        ahi_t = 0.0; dec_t = {"core40": 0.0, "low_2Sy1Sg": 0.0, "mid_34SD": 0.0, "hi_n5": 0.0}
        for dn, w in W_OH.items():
            ah_, dc_ = eval_hi_dir(dir_sols[dn], E_, True, A_V_FIG1_NM, RY_V_FIG1_EV, ah_b, D0_3d_234, D2_3d_234, True, id(dir_sols), dn)
            ahi_t += w * ah_
            for dk in dec_t:
                dec_t[dk] += w * dc_[dk]
        assert abs(a1 - fk3d_store[(True, 0.365, "2.34")]['rows'][E_][0]) < 1e-12
        assert abs(ahi_t - fk3d_store[(True, 0.365, "2.34")]['rows'][E_][1]) < 1e-12
        core_pct = 100.0 * dec_t['core40'] / ahi_t
        low_pct = 100.0 * dec_t['low_2Sy1Sg'] / ahi_t
        print(f"    E={E_:.2f} eV: 1Sy={a1:.5f} | hi={ahi_t:.5f} [adiabatic: 2Sy+1Sg={dec_t['low_2Sy1Sg']:.5f} ({low_pct:.1f}%), 3SD+4SD={dec_t['mid_34SD']:.5f}, n>=5+cont={dec_t['hi_n5']:.5f} | inst. gp>40%={dec_t['core40']:.5f} ({core_pct:.1f}%)]")
        assert low_pct > 80.0 and core_pct > 50.0

    # ------------------------------------------------------------------
    # SECTION 5: Exact Finite-K Coordinate-Gauge Invariance & Single-Stage
    #            Method B (d_sigma, sigma=0.50a) Sensitivity Check
    # ------------------------------------------------------------------
    print("\n[5] Finite-K Coordinate-Gauge Invariance (alpha'=0.365 vs 0.500) & Single-Stage Method B Check")
    t_s5 = time.time()

    # 5a. Two-Step matched alpha'=0.500 vs CM(0.364644) vs mismatched ([001])
    ts_500 = solve_3d_dirs(mdl_3d, 0.500, ("[001]",))
    ts_m50 = fit_and_eval_fk(ts_500, {"[001]": 1.0}, True, A_V_FIG1_NM, RY_V_FIG1_EV, 0.500)
    ts_cm = fk001_store[(True, 0.365, "2.34")]
    ts_mis = fk001_store[(True, 0.500, "2.34")]
    print("  [5a] Two-Step [001] Gauge Check (av=2.34, Full-G_C; quantifies small E<Eg projection non-locality):")
    print(f"    CM(0.365)+rec(0.365)    : D0={ts_cm['D0']:.3f}, Dbar2={ts_cm['D2']:+.5f}, 1Sy(2.20)={ts_cm['rows'][2.20][0]:.5f}, hi(2.20)={ts_cm['rows'][2.20][1]:.5f}")
    print(f"    Matched(0.500)+rec(0.50): D0={ts_m50['D0']:.3f}, Dbar2={ts_m50['D2']:+.5f}, 1Sy(2.20)={ts_m50['rows'][2.20][0]:.5f}, hi(2.20)={ts_m50['rows'][2.20][1]:.5f}")
    print(f"    Mismatched(0.365/0.500) : D0={ts_mis['D0']:.3f}, Dbar2={ts_mis['D2']:+.5f}, 1Sy(2.20)={ts_mis['rows'][2.20][0]:.5f}, hi(2.20)={ts_mis['rows'][2.20][1]:.5f}")
    assert abs(ts_m50['D2'] - ts_cm['D2']) < 0.008 and abs(ts_mis['D2'] - ts_cm['D2']) > 0.015

    # 5b. Single-Stage Method B (d_sigma, sigma=0.50a, local across all L) K=0 sensitivity (n_max=18, L<=6)
    ho = mdl_3d['ho']; A_au = p['a_nm'] / A0_NM; Vuc_au = A_au ** 3
    sp18 = CartBasis(18, 6, 16.0, p, 'H')
    ev_sp18 = np.array([i for i in range(sp18.n_spatial) if sp18.L_arr[i] % 2 == 0])
    ns_e18 = len(ev_sp18)
    H0_e18 = np.zeros((ns_e18, 6, ns_e18, 6), dtype=complex)
    i18 = np.arange(ns_e18); H0_e18[i18, :, i18, :] += ho['H_so'][None, :, :]
    p2_18 = sum(sp18.pp_cart[a][a][np.ix_(ev_sp18, ev_sp18)] for a in range(3))
    for i in range(6):
        H0_e18[:, i, :, i] += sp18.V_pot[np.ix_(ev_sp18, ev_sp18)] + (0.5 / me) * p2_18
    for a in range(3):
        for b in range(3):
            H0_e18 += np.einsum("st,ij->sitj", sp18.pp_cart[a][b][np.ix_(ev_sp18, ev_sp18)], ho['W'][a][b])
    H0_e18 = 0.5 * (H0_e18.reshape(ns_e18 * 6, ns_e18 * 6) + H0_e18.reshape(ns_e18 * 6, ns_e18 * 6).T.conj())
    D18 = sp18.build_d_sigma(0.50 * A_au, L0_only=False)[np.ix_(ev_sp18, ev_sp18)]
    sec18 = (np.rint(sp18.M_arr[ev_sp18, None, None] + _HOLE_JZ[None, :, None] + _SE_Z[None, None, :]).astype(int) % 4).ravel()
    H0_18_12 = np.kron(H0_e18, np.eye(2))
    DId18 = np.kron(D18, ho['Id12']) * Vuc_au; DPs18 = np.kron(D18, ho['P_singlet12']) * Vuc_au
    V0_mb18, J0_mb18 = calibrate_v0_j0_mb(H0_18_12, DId18, DPs18, sec18, p['Eg'])
    idx0_18 = np.where(sec18 == 0)[0]
    H_mb0 = (H0_18_12 - (V0_mb18 / HARTREE_EV) * DId18 + (J0_mb18 / HARTREE_EV) * DPs18)[np.ix_(idx0_18, idx0_18)]
    ev_mb, vec_mb = eigh(0.5 * (H_mb0 + H_mb0.T.conj()), subset_by_index=[0, 20], driver='evr')
    E_mb = p['Eg'] + ev_mb * HARTREE_EV
    full_v18 = np.zeros((ns_e18 * 12, len(ev_mb)), dtype=complex); full_v18[idx0_18, :] = vec_mb
    V18_rs = full_v18.reshape(ns_e18, 12, len(ev_mb))
    Vg18 = np.einsum("ab,sbn->san", ho['P_g12'], V18_rs)
    gp_mb = 100.0 * np.real(np.sum(Vg18.conj() * Vg18, axis=(0, 1)))
    sl0_18 = np.where(sp18.L_arr[ev_sp18] == 0)[0]
    gpL0_mb = 100.0 * np.real(np.sum(Vg18[sl0_18].conj() * Vg18[sl0_18], axis=(0, 1)))
    psi0_mb = np.einsum("k,kan->an", sp18.U0_tilde[0] / math.sqrt(4.0 * math.pi), V18_rs[sl0_18])
    tpa_mb = np.abs(ho['sing_cart']['xy'].conj() @ psi0_mb) ** 2
    sf_mb = 26.60 / tpa_mb[1]
    g5_mb = [k for k in range(len(E_mb)) if E_mb[k] < 2.1705 and sf_mb * tpa_mb[k] > 1e-2]
    i1_mb, i2_mb, i3_mb = g5_mb[0], g5_mb[1], g5_mb[2]
    r_au18, r2w18, _ = build_radial_grid(18, 6, 16.0, npts=320)
    Ut18 = sp18.build_radial_eval(r_au18); ev18_map = {s: i for i, s in enumerate(ev_sp18)}

    _mb18_G_cache = {}
    def eval_mb_k0(vk_rs, Q_nm, E_eV, av, ryv, ah=0.365):
        gkey = (round(float(E_eV), 6), round(float(av), 6))
        if gkey not in _mb18_G_cache:
            _mb18_G_cache[gkey] = (
                G_coulomb_full_code(r_au18, E_eV, Eg_b, RY_B_EV, A_B_NM),
                G_coulomb_full_code(r_au18, E_eV, E1S_V_EV + ryv, ryv, av),
            )
        Gb, Gv = _mb18_G_cache[gkey]
        arg = ah * (Q_nm * A0_NM) * r_au18
        c2_s, inc_s = 0.0, 0.0
        for L in (0, 2, 4, 6):
            jL = spherical_jn(L, arg)
            rb = Ut18[L] @ (r2w18 * jL * Gb); rv = Ut18[L] @ (r2w18 * jL * Gv)
            for M in range(-L, L + 1):
                slM = sp18.LM_slice[(L, M)]
                locM = [ev18_map[s] for s in range(slM.start, slM.stop)]
                cyM = vk_rs[locM].conj() @ ho['sy_vec']['xy']
                cgM = vk_rs[locM].conj() @ ho['sg_vec']['xy']
                if np.max(np.abs(cyM)) < 1e-14 and np.max(np.abs(cgM)) < 1e-14:
                    continue
                ib = complex(np.dot(cyM, rb)); iv = complex(np.dot(cgM, rv))
                c2_s += abs(ib + iv) ** 2; inc_s += abs(ib) ** 2 + abs(iv) ** 2
        return c2_s, (c2_s / inc_s if inc_s > 1e-15 else 0.0)

    print(f"\n  [5b] Single-Stage Method B K=0 Sensitivity (Haken sigma=0.50a, V0={V0_mb18:.4f}, J0={J0_mb18:.4f} eV):")
    print(f"    1Sy={E_mb[i1_mb]:.4f} (gp={gp_mb[i1_mb]:.2f}%, L0:{gpL0_mb[i1_mb]:.2f}%) | 2Sy={E_mb[i2_mb]:.4f} (gp={gp_mb[i2_mb]:.2f}%, L0:{gpL0_mb[i2_mb]:.2f}%) | 1Sg={E_mb[i3_mb]:.4f} (gp={gp_mb[i3_mb]:.2f}%, L0:{gpL0_mb[i3_mb]:.2f}%)")
    for av_lbl, av, ryv, _ in AV_CONFIGS:
        u_ref = unm_k0[(True, 0.365, av_lbl)]
        bm = np.array([alpha_prefactor_um(e, 2.61, q, 1.0, 0.0) * eval_mb_k0(V18_rs[:, :, i1_mb], q, e, av, ryv)[0]
                       for e, q in zip(E_EXP3B, q_fit_unm)])
        c1m, c0m = np.polyfit(q_fit_unm ** 2, np.sqrt(a_fit / bm), 1)
        D0m, D2m = c0m, c1m / c0m
        rmb = {}
        for nm, ki, Eth, Mk in [('1Sy', i1_mb, 2.0330, 2.61), ('2Sy', i2_mb, 2.1378, 2.08), ('1Sg', i3_mb, 2.1544, 2.61)]:
            qm = math.sqrt(2 * Mk * M0 * (2.20 - HW3_EV - Eth) * E_CH) / HBAR * 1e-9
            c2m, cim = eval_mb_k0(V18_rs[:, :, ki], qm, 2.20, av, ryv)
            rmb[nm] = (alpha_prefactor_um(2.20, Mk, qm, D0m, D2m) * c2m, cim)
        print(f"    av={av_lbl}: D0={D0m:.2f} ({100*(D0m/u_ref['D0']-1):+.1f}% vs unm), Dbar2={D2m:+.4f} | coh/inc=({rmb['1Sy'][1]:.2f},{rmb['2Sy'][1]:.2f},{rmb['1Sg'][1]:.2f}) | 2Sy={rmb['2Sy'][0]:.4f} ({rmb['2Sy'][0]/u_ref['a2y']:.2f}x), 1Sg={rmb['1Sg'][0]:.4f} ({rmb['1Sg'][0]/u_ref['a1g']:.2f}x)")
        assert rmb['1Sy'][1] < 0.70 and rmb['2Sy'][1] < 0.60 and rmb['1Sg'][1] > 1.15
        assert 0.70 < rmb['1Sg'][0] / u_ref['a1g'] < 1.00

    # 5c. Exact Finite-K Coordinate-Gauge Invariance in Local Method B (n=14, L=5 point-wise & n=12, L=4 full spectrum)
    def build_mb_001_engine(n_m, L_m):
        sp_m = CartBasis(n_m, L_m, 16.0, p, 'H'); ns_m = sp_m.n_spatial
        H0_6 = np.zeros((ns_m, 6, ns_m, 6), dtype=complex)
        im = np.arange(ns_m); H0_6[im, :, im, :] += ho['H_so'][None, :, :]
        p2_m = sum(sp_m.pp_cart[a][a] for a in range(3))
        for i in range(6):
            H0_6[:, i, :, i] += sp_m.V_pot + (0.5 / me) * p2_m
        for a in range(3):
            for b in range(3):
                H0_6 += np.einsum("st,ij->sitj", sp_m.pp_cart[a][b], ho['W'][a][b])
        H0_6 = 0.5 * (H0_6.reshape(ns_m * 6, ns_m * 6) + H0_6.reshape(ns_m * 6, ns_m * 6).T.conj())
        D_all = sp_m.build_d_sigma(0.50 * A_au, L0_only=False)
        ev_sp_m = np.array([i for i in range(ns_m) if sp_m.L_arr[i] % 2 == 0])
        H0_em = H0_6.reshape(ns_m, 6, ns_m, 6)[np.ix_(ev_sp_m, range(6), ev_sp_m, range(6))].reshape(len(ev_sp_m) * 6, len(ev_sp_m) * 6)
        sec_em = (np.rint(sp_m.M_arr[ev_sp_m, None, None] + _HOLE_JZ[None, :, None] + _SE_Z[None, None, :]).astype(int) % 4).ravel()
        V0_m, J0_m = calibrate_v0_j0_mb(np.kron(H0_em, np.eye(2)),
                                        np.kron(D_all[np.ix_(ev_sp_m, ev_sp_m)], ho['Id12']) * Vuc_au,
                                        np.kron(D_all[np.ix_(ev_sp_m, ev_sp_m)], ho['P_singlet12']) * Vuc_au,
                                        sec_em, p['Eg'])
        sec_m = (np.rint(sp_m.M_arr[:, None, None] + _HOLE_JZ[None, :, None] + _SE_Z[None, None, :]).astype(int) % 4).ravel()
        H0_12 = np.kron(H0_6, np.eye(2)) - (V0_m / HARTREE_EV) * np.kron(D_all, ho['Id12']) * Vuc_au + (J0_m / HARTREE_EV) * np.kron(D_all, ho['P_singlet12']) * Vuc_au
        r_m, r2w_m, _ = build_radial_grid(n_m, L_m, 16.0, npts=320)
        Ut_m = sp_m.build_radial_eval(r_m)
        e_p_m = (ho['sy_vec']['yz'] + 1j * ho['sy_vec']['zx']) / math.sqrt(2.0)
        g_p_m = (ho['sg_vec']['yz'] + 1j * ho['sg_vec']['zx']) / math.sqrt(2.0)

        def mk_blks(ah_g):
            ae_g = 1.0 - ah_g
            H1_6 = sum(np.kron(sp_m.p_cart[a], (ae_g / me if a == 2 else 0.0) * ho['Id6'] - 2.0 * ah_g * ho['W'][a][2]) for a in range(3))
            H1_12 = np.kron(0.5 * (H1_6 + H1_6.T.conj()), np.eye(2))
            H2_12 = np.kron(np.eye(ns_m), np.kron((ae_g ** 2 / (2.0 * me)) * ho['Id6'] + (ah_g ** 2) * ho['W'][2][2], np.eye(2)))
            out_b = {}
            for sid in (0, 1):
                id_s = np.where(sec_m == sid)[0]
                m0 = H0_12[np.ix_(id_s, id_s)]; m1 = H1_12[np.ix_(id_s, id_s)]; m2 = H2_12[np.ix_(id_s, id_s)]
                out_b[sid] = (id_s, 0.5 * (m0 + m0.T.conj()), 0.5 * (m1 + m1.T.conj()), 0.5 * (m2 + m2.T.conj()))
            return out_b

        def mk_W(sid, sy_v, sg_v):
            idx = np.where(sec_m == sid)[0]
            Wb, Wv = {}, {}
            for L in range(L_m + 1):
                NL = sp_m.N_per_L[L]; sl = sp_m.LM_slice[(L, 0)]; fac = math.sqrt(2 * L + 1.0) * ((1j) ** L)
                wb = np.zeros((ns_m, 12, NL), dtype=complex); wv = np.zeros((ns_m, 12, NL), dtype=complex)
                for ni in range(NL):
                    wb[sl.start + ni, :, ni] = fac * sy_v; wv[sl.start + ni, :, ni] = fac * sg_v
                Wb[L] = wb.reshape(ns_m * 12, NL)[idx, :]; Wv[L] = wv.reshape(ns_m * 12, NL)[idx, :]
            return Wb, Wv

        W_m = {0: mk_W(0, ho['sy_vec']['xy'], ho['sg_vec']['xy']), 1: mk_W(1, e_p_m, g_p_m)}
        return sp_m, V0_m, J0_m, mk_blks, W_m, r_m, r2w_m, Ut_m

    # Point-wise high-accuracy gauge invariance check at n_max=14, L_max=5 (K=0.50, 1.00, 1.50 nm^-1)
    _, V0_14, J0_14, mk14, W14, r14, r2w14, Ut14 = build_mb_001_engine(14, 5)
    b14_cm, b14_50 = mk14(ah_b), mk14(0.500)
    Gb14 = G_coulomb_full_code(r14, 2.20, Eg_b, RY_B_EV, A_B_NM)
    Gv14 = G_coulomb_full_code(r14, 2.20, E1S_V_EV + RY_V_FIG1_EV, RY_V_FIG1_EV, A_V_FIG1_NM)
    print(f"\n  [5c] Finite-K Gauge Invariance in Local Method B (n=14, L=5, V0={V0_14:.4f}, J0={J0_14:.4f} eV, av=2.34):")
    for K_nm in (0.50, 1.00, 1.50):
        Ka = K_nm * A0_NM
        _, h0c, h1c, h2c = b14_cm[0]; _, h05, h15, h25 = b14_50[0]
        evc, vcc = eigh(0.5 * ((h0c + Ka * h1c + Ka * Ka * h2c) + (h0c + Ka * h1c + Ka * Ka * h2c).T.conj()), subset_by_index=[0, 8], driver='evr')
        ev5, vc5 = eigh(0.5 * ((h05 + Ka * h15 + Ka * Ka * h25) + (h05 + Ka * h15 + Ka * Ka * h25).T.conj()), subset_by_index=[0, 8], driver='evr')
        mbc = sum(W14[0][0][L] @ (Ut14[L] @ (r2w14 * spherical_jn(L, ah_b * Ka * r14) * Gb14)) for L in range(6))
        mvc = sum(W14[0][1][L] @ (Ut14[L] @ (r2w14 * spherical_jn(L, ah_b * Ka * r14) * Gv14)) for L in range(6))
        mb5 = sum(W14[0][0][L] @ (Ut14[L] @ (r2w14 * spherical_jn(L, 0.500 * Ka * r14) * Gb14)) for L in range(6))
        mv5 = sum(W14[0][1][L] @ (Ut14[L] @ (r2w14 * spherical_jn(L, 0.500 * Ka * r14) * Gv14)) for L in range(6))
        for nm, si in (("1Sy", 1), ("2Sy", 3)):
            dE_meV = (ev5[si] - evc[si]) * HARTREE_EV * 1e3
            a_cm = float(abs(np.vdot(vcc[:, si], mbc + mvc)) ** 2)
            a_50 = float(abs(np.vdot(vc5[:, si], mb5 + mv5)) ** 2)
            a_mis = float(abs(np.vdot(vcc[:, si], mb5 + mv5)) ** 2)
            rel_m = 100.0 * (a_50 / a_cm - 1.0); rel_mis = 100.0 * (a_mis / a_cm - 1.0)
            print(f"    K={K_nm:.2f} {nm}: dE={dE_meV:+.4f} meV | |A|^2: CM={a_cm:.5f}, matched-0.50={a_50:.5f} ({rel_m:+.3f}%), mismatched={a_mis:.5f} ({rel_mis:+.2f}%)")
            assert abs(rel_m) < 0.5 and abs(dE_meV) < 0.5
            if K_nm == 1.50:
                assert abs(rel_mis) > 4.5

    # Full Method B [001] finite-K spectrum & gauge invariance on (D0, Dbar2, TOT(2.20)) at n=12, L=4
    _, V0_12, J0_12, mk12, W12, r12, r2w12, Ut12 = build_mb_001_engine(12, 4)
    b12_cm, b12_50 = mk12(ah_b), mk12(0.500)
    K_mb = np.linspace(0.05, 4.95, 50); dK_mb = K_mb[1] - K_mb[0]
    e_hi12 = (2.255 - p['Eg']) / HARTREE_EV
    def run_mb12(blks):
        out_r = {}
        for sid, wt in [(0, 1.0 / 3.0), (1, 2.0 / 3.0)]:
            _, h0, h1, h2 = blks[sid]; idx1 = 1 if sid == 0 else 0; lst = []
            for K_nm in K_mb:
                Ka = K_nm * A0_NM
                H = h0 + Ka * h1 + (Ka * Ka) * h2
                if K_nm <= 2.95:
                    ev, vc = eigh(H, subset_by_value=[-1.0, e_hi12], driver='evr', check_finite=False)
                else:
                    ev, vc = eigh(H, subset_by_index=[0, idx1], driver='evr', check_finite=False)
                lst.append((K_nm, p['Eg'] + ev * HARTREE_EV, vc))
            out_r[sid] = (idx1, wt, lst)
        return out_r

    sol12_cm, sol12_50 = run_mb12(b12_cm), run_mb12(b12_50)
    dE_mb = 2.0330 - 2.03206
    _mb12_rad_cache = {}
    def ev_m12(sid, E_, av_, ryv_, Q, ah):
        rkey = (round(float(E_), 6), round(float(av_), 6), round(float(Q), 6), round(float(ah), 6))
        if rkey not in _mb12_rad_cache:
            Gb = G_coulomb_full_code(r12, E_, Eg_b, RY_B_EV, A_B_NM)
            Gv = G_coulomb_full_code(r12, E_, E1S_V_EV + ryv_, ryv_, av_)
            arg = ah * (Q * A0_NM) * r12
            rbs = [Ut12[L] @ (r2w12 * spherical_jn(L, arg) * Gb) for L in range(5)]
            rvs = [Ut12[L] @ (r2w12 * spherical_jn(L, arg) * Gv) for L in range(5)]
            _mb12_rad_cache[rkey] = (rbs, rvs)
        rbs, rvs = _mb12_rad_cache[rkey]
        return (sum(W12[sid][0][L] @ rbs[L] for L in range(5)),
                sum(W12[sid][1][L] @ rvs[L] for L in range(5)))

    print(f"\n  [5d] Method B Finite-K [001] Spectrum Sensitivity & Gauge-Consistent Fit (n=12, L=4, V0={V0_12:.4f}, J0={J0_12:.4f} eV):")
    mb_res = {}
    for av_lbl, av, ryv, _ in AV_CONFIGS:
        for tag, sg_, ahr in (("CM(0.365)+rec(0.365)", sol12_cm, ah_b),
                              ("Matched(0.500)+rec(0.50)", sol12_50, 0.500),
                              ("Mismatched(0.365/0.500)", sol12_cm, 0.500)):
            if av_lbl != "2.34" and "0.50" in tag:
                continue
            bf, qf = [], []
            for E_ in E_EXP3B:
                tgt = E_ - HW3_EV; vs = 0.0; q2a = 0.0
                for sid in (0, 1):
                    idx1, wt, lst = sg_[sid]
                    Ek = np.array([EK[idx1] + dE_mb for _, EK, _ in lst])
                    ih = int(np.searchsorted(Ek, tgt))
                    tl = (tgt - Ek[ih - 1]) / (Ek[ih] - Ek[ih - 1])
                    Kb = K_mb[ih - 1] + tl * dK_mb; dEdK = (Ek[ih] - Ek[ih - 1]) / dK_mb
                    va, vb = lst[ih - 1][2][:, idx1], lst[ih][2][:, idx1]
                    ov = np.vdot(va, vb)
                    if abs(ov) > 1e-12:
                        vb = vb * np.exp(-1j * np.angle(ov))
                    vq = (1.0 - tl) * va + tl * vb
                    mb_v, mv_v = ev_m12(sid, E_, av, ryv, Kb, ahr)
                    vs += wt * prefactor_Qint_um(E_, 1.0, 0.0, Kb) * (Kb ** 2 / dEdK) * float(abs(np.vdot(vq, mb_v + mv_v)) ** 2)
                    q2a += wt * (Kb ** 2)
                bf.append(vs); qf.append(q2a)
            c1, c0 = np.polyfit(qf, np.sqrt(a_fit / np.array(bf)), 1)
            D0_f, D2_f = c0, c1 / c0
            diffs, r220 = [], None
            for E_ in E_eval:
                tgt = E_ - HW3_EV; a1 = 0.0; ahi = 0.0
                for sid in (0, 1):
                    idx1, wt, lst = sg_[sid]
                    Ek = np.array([EK[idx1] + dE_mb for _, EK, _ in lst])
                    ih = int(np.searchsorted(Ek, tgt))
                    if 0 < ih < len(K_mb):
                        tl = (tgt - Ek[ih - 1]) / (Ek[ih] - Ek[ih - 1])
                        Kb = K_mb[ih - 1] + tl * dK_mb; dEdK = (Ek[ih] - Ek[ih - 1]) / dK_mb
                        va, vb = lst[ih - 1][2][:, idx1], lst[ih][2][:, idx1]
                        ov = np.vdot(va, vb)
                        if abs(ov) > 1e-12:
                            vb = vb * np.exp(-1j * np.angle(ov))
                        vq = (1.0 - tl) * va + tl * vb
                        mb_v, mv_v = ev_m12(sid, E_, av, ryv, Kb, ahr)
                        a1 += wt * prefactor_Qint_um(E_, D0_f, D2_f, Kb) * (Kb ** 2 / dEdK) * float(abs(np.vdot(vq, mb_v + mv_v)) ** 2)
                    for Kb, EK, VK in lst:
                        if len(EK) <= idx1 + 1:
                            continue
                        EK_hi = EK[idx1 + 1:] + dE_mb
                        ms = np.abs(EK_hi - tgt) < 4.5 * sigma_eV
                        if not np.any(ms):
                            continue
                        mb_v, mv_v = ev_m12(sid, E_, av, ryv, Kb, ahr)
                        a2s = np.abs((mb_v + mv_v).conj() @ VK[:, idx1 + 1:][:, ms]) ** 2
                        g = np.exp(-0.5 * ((EK_hi[ms] - tgt) / sigma_eV) ** 2) / (math.sqrt(2 * math.pi) * sigma_eV)
                        ahi += wt * prefactor_Qint_um(E_, D0_f, D2_f, Kb) * (Kb ** 2 * dK_mb) * float(np.dot(a2s, g))
                aP = float(np.interp(E_, E_FIGS4, P_ABS_FIGS4))
                dEg4 = max(E_ - 0.0821 - 2.033, 0.0)
                ag4 = 6.56e-7 * (math.sqrt(2 * 2.61 * M0 * dEg4 * E_CH) / HBAR) * 1e-6 if dEg4 > 0 else 0.0
                tot = a1 + ahi + aP + ag4
                exp_ = float(np.interp(E_, E_FIGS4, EXP_FIGS4))
                if 2.15 <= E_ <= 2.201:
                    diffs.append(abs(tot - exp_))
                if abs(E_ - 2.20) < 1e-6:
                    r220 = (a1, ahi, tot)
            mae = float(np.mean(diffs))
            mb_res[(av_lbl, tag)] = (D0_f, D2_f, r220[0], r220[1], r220[2], mae)
            print(f"    av={av_lbl} {tag:24s}: D0={D0_f:6.3f}, Dbar2={D2_f:+.5f} | 1Sy={r220[0]:.5f}, hi={r220[1]:.5f}, TOT={r220[2]:.5f} | MAE={mae:.5f}")
    assert abs(mb_res[("2.34", "Matched(0.500)+rec(0.50)")][0] - mb_res[("2.34", "CM(0.365)+rec(0.365)")][0]) < 0.05
    assert abs(mb_res[("2.34", "Matched(0.500)+rec(0.50)")][1] - mb_res[("2.34", "CM(0.365)+rec(0.365)")][1]) < 0.004
    assert mb_res[("2.34", "Mismatched(0.365/0.500)")][1] - mb_res[("2.34", "CM(0.365)+rec(0.365)")][1] > 0.015
    assert abs(mb_res[("2.34", "CM(0.365)+rec(0.365)")][4] - ts_cm['rows'][2.20][3]) < 0.001
    print(f"  Section [5] completed in {time.time() - t_s5:.1f}s.")

    # ------------------------------------------------------------------
    # SECTION 6: Multiband Blue/Violet Intermediate Hamiltonian H_int^MB
    #            & Full Multiband Intermediate Resolvent G_int^MB(0,r;hw)
    # ------------------------------------------------------------------
    print("\n[6] Multiband Blue/Violet Intermediate Hamiltonian H_int^MB & Resolvent G_int^MB(0, r; hw)")
    t_s6 = time.time()

    rb_mb22 = _get_mb_rad_base(22, 6, 32.0, p)
    rb_mb30 = _get_mb_rad_base(30, 6, 22.0, p)
    _, _, U_mb30 = build_radial_grid(30, 6, 22.0, npts=320)

    # [6a] Calibrate single spherical Gamma_8^- mass m_e2 to Ry_b = 56.0 meV (E_1Sb = 2.569 eV)
    #      and predict Violet 1S with ZERO free violet parameters (pure J=3/2 bound + 6-band CCR)
    print("  [6a] Calibration of m_e2 to Ry_b=56.0 meV & Zero-Free-Parameter Violet 1S Prediction (n=22, L<=6, alpha=32):")
    mb_cal = {}
    for pot_c, pot_n, br in [("C",  "Pure Coulomb (eps0=7.5)", (0.34, 0.39)),
                             ("H",  "Haken (2-LO)",            (0.28, 0.33)),
                             ("PB", "Pollmann-Buttner (2-LO)", (0.30, 0.35))]:
        def _f_blue(m_val):
            H0_b, M_b, _, _ = build_hole6_int_ham(22, 6, 5.5, 32.0, m_val, pot_c, 0, rad_base=rb_mb22)
            ev_b = eigh(H0_b, M_b, subset_by_index=[0, 0], eigvals_only=True)
            return (-ev_b[0] * HARTREE_EV) - RY_B_EV
        me2_c = brentq(_f_blue, br[0], br[1], xtol=1e-6)
        H0_b, M_b, R_b, bas_b = build_hole6_int_ham(22, 6, 5.5, 32.0, me2_c, pot_c, 0, rad_base=rb_mb22)
        ev_b, vc_b = eigh(H0_b, M_b, subset_by_index=[0, 0])
        vb = vc_b[:, 0]
        ab_mb = (2.0 / 3.0) * float(vb @ R_b @ vb) * A0_NM
        j32_b = np.array([1.0 if b[2] > 1.0 else 0.0 for b in bas_b])
        j32_L0_b = np.array([1.0 if (b[2] > 1.0 and b[1] == 0) else 0.0 for b in bas_b])
        vmix_b = 100.0 * float(vb @ (M_b * np.outer(j32_b, j32_b)) @ vb)
        vmix_L0_b = 100.0 * float(vb @ (M_b * np.outer(j32_L0_b, j32_L0_b)) @ vb)
        assert vmix_L0_b < 1e-12, f"Schur's lemma violated: Gamma_7^+ has L=0 violet mix {vmix_L0_b}"

        # Pure J=3/2 bound 1Sv
        H0_v, M_v, R_v, bas_v = build_hole6_int_ham(22, 6, 5.5, 32.0, me2_c, pot_c, 0, J_restrict=1.5, rad_base=rb_mb22)
        ev_v, vc_v = eigh(H0_v, M_v, subset_by_index=[0, 0])
        E_1sv_p = _EG_B_INT + ev_v[0] * HARTREE_EV
        Ry_1sv_p = _EG_V_INT - E_1sv_p
        av_mb = (2.0 / 3.0) * float(vc_v[:, 0] @ R_v @ vc_v[:, 0]) * A0_NM
        L0_v_p = 100.0 * float(vc_v[:, 0] @ (M_v * np.outer([1.0 if b[1] == 0 else 0.0 for b in bas_v],
                                                            [1.0 if b[1] == 0 else 0.0 for b in bas_v])) @ vc_v[:, 0])

        # Full coupled 6-band autoionizing 1Sv Fano resonance via shift-invert CCR (theta=0.18 rad)
        Hc_v, Mc_v, _, bas_c = build_hole6_int_ham(22, 6, 5.5, 32.0, me2_c, pot_c, 0, theta_ccr=0.18, rad_base=rb_mb22)
        sig_c = ((E_1sv_p - _EG_B_INT) - 0.004j) / HARTREE_EV
        ev_c, vc_c = eigs(Hc_v, k=6, M=Mc_v, sigma=sig_c)
        E_c = _EG_B_INT + ev_c * HARTREE_EV
        j32_L0_c = np.array([1.0 if (b[2] > 1.0 and b[1] == 0) else 0.0 for b in bas_c])
        bk_c = max(range(len(E_c)), key=lambda k: abs(((j32_L0_c * vc_c[:, k]) @ (Mc_v @ (j32_L0_c * vc_c[:, k])))
                                                      / (vc_c[:, k] @ (Mc_v @ vc_c[:, k]))))
        E_res = E_c[bk_c]; Ry_res = _EG_V_INT - E_res.real; Gam_meV = -2.0 * E_res.imag * 1e3
        mb_cal[pot_c] = dict(me2=me2_c, ab=ab_mb, av=av_mb, vmix_b=vmix_b, E_1sv_p=E_1sv_p,
                             Ry_1sv_p=Ry_1sv_p, L0_v=L0_v_p, E_res=E_res.real, Ry_res=Ry_res, Gamma=Gam_meV)
        print(f"    {pot_n:<24s}: m_e2={me2_c:.5f} m0 | a_b^MB={ab_mb:.4f} nm (v_mix={vmix_b:.2f}%, L0={vmix_L0_b:.4f}%) | pure-3/2: E_1Sv={E_1sv_p:.5f} (Ry_v={Ry_1sv_p*1e3:.2f} meV, a_v^MB={av_mb:.4f} nm, L0={L0_v_p:.2f}%) | CCR: E_res={E_res.real:.5f} (Ry_v={Ry_res*1e3:.2f} meV, Gamma={Gam_meV:.2f} meV)")
        assert 1.68 < ab_mb < 1.76 and 1.68 < av_mb < 1.76 and 56.5 < Ry_res * 1e3 < 58.5 and 6.5 < Gam_meV < 9.0

    # Inverse calibration: m_e2 required to match E_1Sv=2.715 (Ry_v=41.0 meV) vs Table II a_v=1.36 (Ry_v=70.6 meV)
    mb_inv = {}
    for pot_c, pot_n in (("C", "Pure Coulomb"), ("H", "Haken (2-LO)")):
        def _cal_v(ry_tgt, br_v):
            def _fv(m_val):
                Hv, Mv, _, _ = build_hole6_int_ham(22, 6, 5.5, 32.0, m_val, pot_c, 0, J_restrict=1.5, rad_base=rb_mb22)
                ev_ = eigh(Hv, Mv, subset_by_index=[0, 0], eigvals_only=True)
                return (p['Delta'] - ev_[0] * HARTREE_EV) - ry_tgt
            return brentq(_fv, br_v[0], br_v[1], xtol=1e-6)
        m_41 = _cal_v(RY_V_FIG1_EV, (0.18, 0.28))
        m_70 = _cal_v(RY_V_TAB2_EV, (0.38, 0.55))
        H41, M41, _, _ = build_hole6_int_ham(22, 6, 5.5, 32.0, m_41, pot_c, 0, rad_base=rb_mb22)
        ryb_41 = -eigh(H41, M41, subset_by_index=[0, 0], eigvals_only=True)[0] * HARTREE_EV
        Hv41, Mv41, Rv41, _ = build_hole6_int_ham(22, 6, 5.5, 32.0, m_41, pot_c, 0, J_restrict=1.5, rad_base=rb_mb22)
        _, vv41 = eigh(Hv41, Mv41, subset_by_index=[0, 0])
        av_41 = (2.0 / 3.0) * float(vv41[:, 0] @ Rv41 @ vv41[:, 0]) * A0_NM
        H70, M70, _, _ = build_hole6_int_ham(22, 6, 5.5, 32.0, m_70, pot_c, 0, rad_base=rb_mb22)
        ryb_70 = -eigh(H70, M70, subset_by_index=[0, 0], eigvals_only=True)[0] * HARTREE_EV
        mb_inv[pot_c] = dict(m41=m_41, av41=av_41, ryb41=ryb_41, m70=m_70, ryb70=ryb_70)
        print(f"    Inverse [{pot_n:<12s}] Ry_v=41.0 meV -> m_e2={m_41:.5f} (a_v={av_41:.4f} nm), forces E_1Sb={_EG_B_INT-ryb_41:.4f} eV ({(_EG_B_INT-ryb_41-E1S_B_EV)*1e3:+.1f} meV vs exp)")
        print(f"    Inverse [{pot_n:<12s}] Ry_v=70.6 meV -> m_e2={m_70:.5f}, forces E_1Sb={_EG_B_INT-ryb_70:.4f} eV ({(_EG_B_INT-ryb_70-E1S_B_EV)*1e3:+.1f} meV vs exp)")
        assert (_EG_B_INT - ryb_41 - E1S_B_EV) * 1e3 > 14.0 and (_EG_B_INT - ryb_70 - E1S_B_EV) * 1e3 < -12.0

    # [6b] Resolvent Benchmarks: TR symmetry (<1e-12), Hydrogenic limit vs Whittaker G_C, and n_max convergence
    print("\n  [6b] Multiband Resolvent Verification (TR Symmetry, Hydrogenic Whittaker Limit, Basis Convergence):")
    res_C = MBIntermediateResolvent(mb_cal['C']['me2'], 'C', n_max=30, alpha_au=22.0, rad_base=rb_mb30)
    res_H = MBIntermediateResolvent(mb_cal['H']['me2'], 'H', n_max=30, alpha_au=22.0, rad_base=rb_mb30)
    res_C41 = MBIntermediateResolvent(mb_inv['C']['m41'], 'C', n_max=30, alpha_au=22.0, rad_base=rb_mb30)
    res_H41 = MBIntermediateResolvent(mb_inv['H']['m41'], 'H', n_max=30, alpha_au=22.0, rad_base=rb_mb30)

    # Time-reversal verification against direct mf_mod=3 solve for MB-Haken at 2.20 eV
    yuk_H30 = _build_mb_yukawa_L(30, 6, 22.0, mb_cal['H']['me2'], 'H', 0.0, rb_mb30, p)
    H3_chk, M3_chk, _, b3_chk = build_hole6_int_ham(30, 6, 5.5, 22.0, mb_cal['H']['me2'], 'H', 3, False, 0.0, None, yuk_H30, rb_mb30)
    ev3_c, vc3_c = eigh(H3_chk, M3_chk)
    E_rel_220 = (2.20 - _EG_B_INT) / HARTREE_EV
    max_tr_err = 0.0
    for src_k in ((0.5, -0.5), (1.5, -0.5)):
        b_s = np.zeros(len(b3_chk))
        for i, (N, L, J, F, MF) in enumerate(b3_chk):
            if L == 0 and abs(J - src_k[0]) < 1e-9 and abs(MF - src_k[1]) < 1e-9:
                b_s[i] = 1.0 / math.sqrt(math.pi * (22.0 ** 3))
        x3 = vc3_c @ ((vc3_c.T @ b_s) / (ev3_c - E_rel_220))
        c_dir = {}
        for i, (N, L, J, F, MF) in enumerate(b3_chk):
            for h_i, (Jh, MJh) in enumerate(_HOLE6_STATES):
                if abs(Jh - J) > 1e-9:
                    continue
                ML = int(round(MF - MJh))
                if abs(ML) > L:
                    continue
                c_cg = cg(L, ML, J, MJh, F, MF)
                if abs(c_cg) > 1e-14:
                    c_dir[(L, ML, h_i)] = c_dir.get((L, ML, h_i), np.zeros(30 - L))
                    c_dir[(L, ML, h_i)][N] += x3[i] * c_cg
        blk0 = res_H.blocks[0]
        w_ev = blk0['srcs'][(src_k[0], -src_k[1])] / (blk0['ev'] - E_rel_220)
        for (L, ML, h_i), Wmat in blk0['W_unc'].items():
            c_pos = Wmat @ w_ev; Jh, MJh = _HOLE6_STATES[h_i]
            ph = (-1) ** int(round((src_k[0] + src_k[1]) - (L - ML + Jh - MJh)))
            k_neg = (L, -ML, _HOLE6_IDX[(Jh, -MJh)])
            max_tr_err = max(max_tr_err, float(np.max(np.abs(ph * c_pos - c_dir.get(k_neg, np.zeros_like(c_pos))))))
    assert max_tr_err < 1e-12, f"TR symmetry err {max_tr_err}"

    # Precompute Gaunt-contracted final states for Haken V0=0.490, Haken V0=0.539, PB V0=0.694
    psi_g490 = {nm: _precompute_final_gaunt(V_h490[:, ki], bas_22, U_22)
                for nm, ki in [("1Sy", 1), ("2Sy", 3), ("1Sg", 5), ("3Sy", 7), ("3Dy", 11), ("4Sy", 13), ("4Dy", 17)]}
    V_h539 = k0_sols["Haken V0=0.539 (Table I nominal)"][1]
    V_pb694 = k0_sols["Pollmann-Buttner V0=0.694 (Tab IV)"][1]
    psi_g539 = {nm: _precompute_final_gaunt(V_h539[:, ki], bas_22, U_22) for nm, ki in [("1Sy", 1), ("2Sy", 3), ("1Sg", 5)]}
    psi_gpb  = {nm: _precompute_final_gaunt(V_pb694[:, ki], bas_22, U_22) for nm, ki in [("1Sy", 1), ("2Sy", 3), ("1Sg", 5)]}

    # Hydrogenic limit (warping=0, Coulomb, me2_sph -> Ry_b=56.0 meV) vs closed-form Whittaker G_C
    mu_b_sph = RY_B_EV / (0.5 * HARTREE_EV / (7.5 ** 2))
    me2_sph = 1.0 / (1.0 / mu_b_sph - p['gamma1'])
    ab_sph_nm = (7.5 / mu_b_sph) * A0_NM
    res_hyd = MBIntermediateResolvent(me2_sph, 'C', n_max=30, alpha_au=22.0, switch_off_warping=True, rad_base=rb_mb30)
    cb_hy, cv_hy = res_hyd.eval_chi_grid(2.20, U_mb30)
    max_hy_err0 = max_hy_errq = 0.0
    for nm, ki in [("1Sy", 1), ("2Sy", 3), ("1Sg", 5)]:
        for Q_t in (0.0, 1.25):
            c2_m, _, _, _ = _eval_mb_state_amp(psi_g490[nm], cb_hy, cv_hy, Q_t, 0.365, r_au_22, r2_w_22, 6)
            Gb_w = G_coulomb_full_code(r_au_22, 2.20, _EG_B_INT, RY_B_EV, ab_sph_nm)
            Gv_w = G_coulomb_full_code(r_au_22, 2.20, _EG_V_INT, RY_B_EV, ab_sph_nm)
            arg_w = 0.365 * (Q_t * A0_NM) * r_au_22
            rb_w = {L: U_22[L] @ (r2_w_22 * spherical_jn(L, arg_w) * Gb_w) for L in (0, 2, 4, 6)}
            rv_w = {L: U_22[L] @ (r2_w_22 * spherical_jn(L, arg_w) * Gv_w) for L in (0, 2, 4, 6)}
            ch_w = {}
            for (L, ML, MI, J), entries in proj_22.items():
                vr = rb_w[L] if J < 1.0 else rv_w[L]
                acc = sum(V_h490[idx, ki] * ct * vr[N] for idx, N, ct in entries if abs(V_h490[idx, ki] * ct) > 1e-15)
                if acc != 0.0:
                    ch_w.setdefault((L, ML, MI), [0.0, 0.0])[0 if J < 1.0 else 1] += float(acc)
            c2_w = sum((a + b) ** 2 for a, b in ch_w.values())
            rel_e = abs(c2_m / c2_w - 1.0)
            if Q_t == 0.0:
                max_hy_err0 = max(max_hy_err0, rel_e)
            else:
                max_hy_errq = max(max_hy_errq, rel_e)
    assert max_hy_err0 < 1e-4 and max_hy_errq < 1e-3, f"Hydrogenic limit err: Q0={max_hy_err0}, Q1.25={max_hy_errq}"

    # Convergence check of full MB-Haken resolvent across n_max = 22, 26, 30
    conv_vals = {}
    for n_c in (22, 26, 30):
        if n_c == 30:
            cb_c, cv_c = res_H.eval_chi_grid(2.20, U_mb30)
        else:
            rb_nc = _get_mb_rad_base(n_c, 6, 22.0, p)
            _, _, U_nc = build_radial_grid(n_c, 6, 22.0, npts=320)
            res_nc = MBIntermediateResolvent(mb_cal['H']['me2'], 'H', n_max=n_c, alpha_au=22.0, rad_base=rb_nc)
            cb_c, cv_c = res_nc.eval_chi_grid(2.20, U_nc)
        conv_vals[n_c] = {nm: _eval_mb_state_amp(psi_g490[nm], cb_c, cv_c, 0.0, 0.365, r_au_22, r2_w_22, 6)[0]
                          for nm in ("1Sy", "2Sy", "1Sg")}
    max_conv_26_30 = max(abs(conv_vals[30][nm] / conv_vals[26][nm] - 1.0) for nm in ("1Sy", "2Sy", "1Sg"))
    assert max_conv_26_30 < 0.003
    print(f"    PASS: Time-reversal symmetry err = {max_tr_err:.2e} (<1e-12)")
    print(f"    PASS: Hydrogenic limit (warping=0, C, n=30) vs Whittaker G_C: max rel err Q=0: {100*max_hy_err0:.5f}%, Q=1.25: {100*max_hy_errq:.5f}%")
    print(f"    PASS: MB-Haken convergence (Q=0, 2.20 eV) n=22->26->30: 1Sy=({conv_vals[22]['1Sy']:.4f}->{conv_vals[26]['1Sy']:.4f}->{conv_vals[30]['1Sy']:.4f}), 1Sg=({conv_vals[22]['1Sg']:.4f}->{conv_vals[26]['1Sg']:.4f}->{conv_vals[30]['1Sg']:.4f}) [26->30 max={100*max_conv_26_30:.2f}%]")

    # [6c] Full K=0 multiband-intermediate absorption, intermediate D-wave boost & completeness sum rule
    print("\n  [6c] Full K=0 Multiband-Intermediate Absorption (ah=0.365, Full L'<=6 vs L'=0-only):")
    u172 = unm_k0[(True, 0.365, "1.72")]; u234 = unm_k0[(True, 0.365, "2.34")]
    chi_fit_C   = [res_C.eval_chi_grid(e, U_mb30) for e in E_EXP3B]
    chi_fit_H   = [res_H.eval_chi_grid(e, U_mb30) for e in E_EXP3B]
    chi_fit_H41 = [res_H41.eval_chi_grid(e, U_mb30) for e in E_EXP3B]
    chi_fit_HS  = [(a[0], b[1]) for a, b in zip(chi_fit_H, chi_fit_H41)]
    chi20_C   = res_C.eval_chi_grid(2.20, U_mb30)
    chi20_H   = res_H.eval_chi_grid(2.20, U_mb30)
    chi20_H41 = res_H41.eval_chi_grid(2.20, U_mb30)
    chi20_HS  = (chi20_H[0], chi20_H41[1])
    mb_k0_configs = [
        ("MB-Coulomb (Ry_b=56)",     chi_fit_C,   chi20_C,   u172),
        ("MB-Haken   (Ry_b=56)",     chi_fit_H,   chi20_H,   u172),
        ("MB-Haken   (Ry_v=41)",     chi_fit_H41, chi20_H41, u172),
        ("MB-Haken-Split (56/41)",   chi_fit_HS,  chi20_HS,  u234),
    ]
    mb_k0_store = {}
    for cfg_lbl, chi_fit, (cb20, cv20), u_ref in mb_k0_configs:
        for p_lbl, psi_m in [("Haken V0=0.490", psi_g490), ("Haken V0=0.539", psi_g539), ("PB    V0=0.694", psi_gpb)]:
            for l_tag, l_lim in [("Full L'<=6", 6), ("L'=0 only ", 0)]:
                if p_lbl != "Haken V0=0.490" and l_lim == 0:
                    continue
                bf = [alpha_prefactor_um(e, 2.61, q, 1.0, 0.0) * _eval_mb_state_amp(psi_m['1Sy'], cb, cv, q, 0.365, r_au_22, r2_w_22, l_lim)[0]
                      for e, q, (cb, cv) in zip(E_EXP3B, q_fit_unm, chi_fit)]
                c1_mb, c0_mb = np.polyfit(q_fit_unm ** 2, np.sqrt(a_fit / np.array(bf)), 1)
                D0_mb, D2_mb = c0_mb, c1_mb / c0_mb
                dD0_u = 100.0 * (D0_mb / u_ref['D0'] - 1.0)
                os_m = {}
                for nm, Eth, Mk in [("1Sy", 2.0330, 2.61), ("2Sy", 2.1378, 2.08), ("1Sg", 2.1544, 2.61)]:
                    qm = math.sqrt(2 * Mk * M0 * (2.20 - HW3_EV - Eth) * E_CH) / HBAR * 1e-9
                    c2_m, _, _, ci_m = _eval_mb_state_amp(psi_m[nm], cb20, cv20, qm, 0.365, r_au_22, r2_w_22, l_lim)
                    os_m[nm] = (alpha_prefactor_um(2.20, Mk, qm, D0_mb, D2_mb) * c2_m, ci_m)
                r1g_u = os_m['1Sg'][0] / u_ref['a1g']; r2y_u = os_m['2Sy'][0] / u_ref['a2y']
                mb_k0_store[(cfg_lbl, p_lbl, l_lim)] = (D0_mb, D2_mb, os_m['2Sy'][0], os_m['1Sg'][0], r1g_u, os_m)
                print(f"    {cfg_lbl:<22s} | {p_lbl} [{l_tag}]: D0={D0_mb:6.3f} ({dD0_u:+5.1f}%), D2={D2_mb:+.5f} | ci=({os_m['1Sy'][1]:.3f},{os_m['2Sy'][1]:.3f},{os_m['1Sg'][1]:.3f}) | 2Sy={os_m['2Sy'][0]:.5f} ({r2y_u:.2f}x), 1Sg={os_m['1Sg'][0]:.5f} ({r1g_u:.2f}x)")
                assert os_m['1Sy'][1] < 0.78 and os_m['2Sy'][1] < 0.80 and os_m['1Sg'][1] > 1.25

    # State-by-state Q=0 intermediate D-wave (L'>=2) boost & exact completeness sum rule (MB-Haken, Haken V0=0.490)
    cb20_H, cv20_H = res_H.eval_chi_grid(2.20, U_mb30)
    print("\n  Intermediate D-wave (L'=2,4,6) Q=0 Boost & Completeness Sum Rule (MB-Haken, Haken V0=0.490, 2.20 eV):")
    d_boosts = {}
    for nm in ("1Sy", "2Sy", "1Sg", "3Sy", "3Dy", "4Sy", "4Dy"):
        c2_f, _, _, ci_f = _eval_mb_state_amp(psi_g490[nm], cb20_H, cv20_H, 0.0, 0.365, r_au_22, r2_w_22, 6)
        c2_0, _, _, ci_0 = _eval_mb_state_amp(psi_g490[nm], cb20_H, cv20_H, 0.0, 0.365, r_au_22, r2_w_22, 0)
        boost = 100.0 * (c2_f / c2_0 - 1.0)
        d_boosts[nm] = boost
        print(f"    {nm}: c2(L'<=6)={c2_f:.5f} (ci={ci_f:.3f}) vs c2(L'=0)={c2_0:.5f} (ci={ci_0:.3f}) -> D-wave boost = {boost:+.2f}%")
    assert 5.0 < d_boosts['1Sy'] < 9.0 and 15.0 < d_boosts['1Sg'] < 20.0 and d_boosts['3Sy'] > 18.0
    tot_c2_mb = tot_inc_mb = 0.0
    for k_b in g5_all_490:
        pg_k = psi_g490[st_labels[k_b]] if k_b in st_labels else _precompute_final_gaunt(V_h490[:, k_b], bas_22, U_22)
        c2_k, _, inc_k, _ = _eval_mb_state_amp(pg_k, cb20_H, cv20_H, 0.0, 0.365, r_au_22, r2_w_22, 6)
        tot_c2_mb += c2_k; tot_inc_mb += inc_k
    sr_mb = tot_c2_mb / tot_inc_mb
    print(f"    Completeness sum rule ({len(g5_all_490)} bound Gamma_5^+ states, full L'<=6): sum(c2)={tot_c2_mb:.5f}, sum(inc)={tot_inc_mb:.5f}, ratio={sr_mb:.6f}")
    assert abs(sr_mb - 1.0) < 1e-5, f"Multiband completeness sum rule failed: {sr_mb}"

    # [6d] Full 3D Finite-K Multiband-Intermediate 2.15-2.24 eV Spectra (reusing dir_sols from Section [4])
    print("\n  [6d] 3D Finite-K Cubic-Averaged Spectra with Multiband Intermediate Green's Function (ah=0.364644):")
    U30_0 = U_mb30[0]
    def _eval_3d_mb_G(G_fn, lbl):
        G_c, rad_c = {}, {}
        def _get_r(E_, Kb):
            rk = (round(float(E_), 6), round(float(Kb), 6))
            if rk not in rad_c:
                ek = round(float(E_), 6)
                if ek not in G_c:
                    G_c[ek] = G_fn(E_)
                Gb_, Gv_ = G_c[ek]; arg_ = ah_b * (Kb * A0_NM) * r_au_fk
                rad_c[rk] = ([Ut_fk[L] @ (r2_w_fk * spherical_jn(L, arg_) * Gb_) for L in range(L_fk + 1)],
                             [Ut_fk[L] @ (r2_w_fk * spherical_jn(L, arg_) * Gv_) for L in range(L_fk + 1)])
            return rad_c[rk]
        def _em(b, E_, Kb):
            rbs, rvs = _get_r(E_, Kb)
            return sum(b['Wb'][L] @ rbs[L] for L in range(L_fk + 1)), sum(b['Wv'][L] @ rvs[L] for L in range(L_fk + 1))
        bf, qf = [], []
        for E_ in E_EXP3B:
            tgt = E_ - HW3_EV; vs_w = q2_w = 0.0
            for dn, w in W_OH.items():
                for b in dir_sols[dn]:
                    idx1 = b['idx1']
                    Ek = np.array([EK[idx1] + dE_shift for _, EK, _ in b['resK']])
                    ih = int(np.searchsorted(Ek, tgt))
                    tl = (tgt - Ek[ih - 1]) / (Ek[ih] - Ek[ih - 1])
                    Kb = K_grid[ih - 1] + tl * dK; dEdK = (Ek[ih] - Ek[ih - 1]) / dK
                    va, vb = b['resK'][ih - 1][2][:, idx1], b['resK'][ih][2][:, idx1]
                    ov = np.vdot(va, vb)
                    if abs(ov) > 1e-12:
                        vb = vb * np.exp(-1j * np.angle(ov))
                    vq = (1.0 - tl) * va + tl * vb
                    mb, mv = _em(b, E_, Kb)
                    vs_w += w * b['wt'] * prefactor_Qint_um(E_, 1.0, 0.0, Kb) * (Kb ** 2 / dEdK) * float(abs(np.vdot(vq, mb + mv)) ** 2)
                    q2_w += w * b['wt'] * (Kb ** 2)
            bf.append(vs_w); qf.append(q2_w)
        c1_3, c0_3 = np.polyfit(qf, np.sqrt(a_fit / np.array(bf)), 1)
        D0_3, D2_3 = c0_3, c1_3 / c0_3
        rows_3, diffs_3 = {}, []
        for E_ in E_eval:
            tgt = E_ - HW3_EV; a1 = ahi = 0.0
            for dn, w in W_OH.items():
                for b in dir_sols[dn]:
                    idx1 = b['idx1']
                    Ek = np.array([EK[idx1] + dE_shift for _, EK, _ in b['resK']])
                    ih = int(np.searchsorted(Ek, tgt))
                    if 0 < ih < len(K_grid):
                        tl = (tgt - Ek[ih - 1]) / (Ek[ih] - Ek[ih - 1])
                        Kb = K_grid[ih - 1] + tl * dK; dEdK = (Ek[ih] - Ek[ih - 1]) / dK
                        va, vb = b['resK'][ih - 1][2][:, idx1], b['resK'][ih][2][:, idx1]
                        ov = np.vdot(va, vb)
                        if abs(ov) > 1e-12:
                            vb = vb * np.exp(-1j * np.angle(ov))
                        vq = (1.0 - tl) * va + tl * vb
                        mb, mv = _em(b, E_, Kb)
                        a1 += w * b['wt'] * prefactor_Qint_um(E_, D0_3, D2_3, Kb) * (Kb ** 2 / dEdK) * float(abs(np.vdot(vq, mb + mv)) ** 2)
                    for Kb, EK, VK in b['resK']:
                        if len(EK) <= idx1 + 1:
                            continue
                        EK_hi = EK[idx1 + 1:] + dE_shift
                        ms = np.abs(EK_hi - tgt) < 4.5 * sigma_eV
                        if not np.any(ms):
                            continue
                        mb, mv = _em(b, E_, Kb)
                        a2s = np.abs((mb + mv).conj() @ VK[:, idx1 + 1:][:, ms]) ** 2
                        g = np.exp(-0.5 * ((EK_hi[ms] - tgt) / sigma_eV) ** 2) / (math.sqrt(2 * math.pi) * sigma_eV)
                        ahi += w * b['wt'] * prefactor_Qint_um(E_, D0_3, D2_3, Kb) * (Kb ** 2 * dK) * float(np.dot(a2s, g))
            aP = float(np.interp(E_, E_FIGS4, P_ABS_FIGS4))
            dEg4 = max(E_ - 0.0821 - 2.033, 0.0)
            ag4 = 6.56e-7 * (math.sqrt(2 * 2.61 * M0 * dEg4 * E_CH) / HBAR) * 1e-6 if dEg4 > 0 else 0.0
            tot = a1 + ahi + aP + ag4; exp_ = float(np.interp(E_, E_FIGS4, EXP_FIGS4))
            rows_3[E_] = (a1, ahi, tot)
            if 2.15 <= E_ <= 2.201:
                diffs_3.append(abs(tot - exp_))
        mae_3 = float(np.mean(diffs_3))
        print(f"    3D {lbl:<26s}: D0={D0_3:6.3f}, D2={D2_3:+.5f} | 1Sy(2.20)={rows_3[2.20][0]:.5f}, hi(2.20)={rows_3[2.20][1]:.5f}, TOT(2.20)={rows_3[2.20][2]:.5f} | TOT(2.22)={rows_3[2.22][2]:.5f} | MAE={mae_3:.5f}")
        return D0_3, D2_3, rows_3, mae_3

    mb3d_C   = _eval_3d_mb_G(lambda E_: res_C.eval_L0_G(E_, U30_0), "MB-Coulomb L'=0 (Ry_b=56)")
    mb3d_H   = _eval_3d_mb_G(lambda E_: res_H.eval_L0_G(E_, U30_0), "MB-Haken   L'=0 (Ry_b=56)")
    mb3d_H41 = _eval_3d_mb_G(lambda E_: res_H41.eval_L0_G(E_, U30_0), "MB-Haken   L'=0 (Ry_v=41)")
    mb3d_HS  = _eval_3d_mb_G(lambda E_: (res_H.eval_L0_G(E_, U30_0)[0], res_H41.eval_L0_G(E_, U30_0)[1]), "MB-Haken-Split   (56/41)")
    mb3d_CS  = _eval_3d_mb_G(lambda E_: (res_C.eval_L0_G(E_, U30_0)[0], res_C41.eval_L0_G(E_, U30_0)[1]), "MB-Coulomb-Split (56/41)")
    assert abs(mb3d_H[2][2.20][2] / mb3d_C[2][2.20][2] - 1.0) < 0.015
    assert abs(mb3d_HS[2][2.20][2] / 0.03556 - 1.0) < 0.01 and mb3d_HS[3] < 0.0020
    assert abs(mb3d_CS[2][2.20][2] / 0.03556 - 1.0) < 0.01 and mb3d_CS[3] < 0.0020
    print(f"  Section [6] completed in {time.time() - t_s6:.1f}s.")

    print("\n" + "=" * 84)
    print(f"ALL CHECKS AND ASSERTIONS PASSED! Total runtime: {time.time() - t0:.1f}s")
    print("=" * 84)

if __name__ == '__main__':
    main()
