#!/usr/bin/env python3
"""
Self-contained numerical verification for Physics Commons PC-009938 (PC-9938):
"Translational masses and envelope radii of the yellow 2S and green 1S excitons in Cu2O"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no third-party packages).
Reproduces all published benchmarks and reconciliations:
  - Algebraic check of H0, H1, H2([001]) and H2([111]) vs Schweiner et al. (2017b, arXiv:1711.04482) Supplemental Material
  - Schone-Stolz-Naka (2017, PRB 96, 115207) Eqs. (7), (14)-(15)
  - Rommel et al. (2021, PRB 103, 075202) Table II decoupled yellow/green 1S benchmarks
  - Schweiner et al. (2017b, arXiv:1711.04482) Table 2 finite-K 1S_y(G5+) (Delta_1, Delta_3, Delta_5)
    reproduced via literal two-stage finite-K diagonalization (TS-A), reconciled with single-stage
    Method B (d_sigma), and propagated into full cross-model branch-mass uncertainty bounds
  - Schweiner et al. (2017a, arXiv:1704.00548) Tables 3-4 and Eqs. (40)-(49) K=0 energies and radii
    reconciled quantitatively across single-stage Method B, converged two-stage (V0=0.539 & 0.500 eV;
    PB V0=0.694 & 0.640 eV), and angular-truncated two-stage (F_max = 7/2, 9/2); plus complete
    resolution of the 1S_g D_4h quadrupole aspect-ratio discrepancy via arXiv:1609.04275 X^(2)_0
    verification, Rayleigh-Ritz variational bounds, and converged F_max=7/2 Haken/PB checks
  - Quantitative polarized acoustic-phonon resonance Raman scattering predictions (2-LA, 1-LA RBS,
    2-TA, and 2G3- + LA) along [001], [110], [111] (parabolic & full non-parabolic, bare,
    microscopic state-dependent 3D dynamic Frohlich dressed, and empirical 1S_y-scaled)
  - State-dependent two-LO-phonon dynamic Frohlich exciton-polaron self-energy and 3D cubic-anisotropic
    mass renormalization (Lebedev-26, complete multiband Coulomb-Sturmian spectrum + exact sum-rule
    continuum tail, neutrality check, free-carrier & Hadamard finite-part benchmarks)
  - Every numerical result reported in SOLUTION.md and CHANGES.md.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

import itertools
import math
import time
import numpy as np
from scipy.linalg import eigh
from scipy.special import eval_genlaguerre, gammaln, spherical_jn, sph_harm_y
from scipy.interpolate import CubicSpline
from scipy.integrate import quad
from scipy.optimize import brentq
from numpy.polynomial.laguerre import laggauss
from numpy.polynomial.legendre import leggauss, legval

# ==============================================================================
# PHYSICAL CONSTANTS & PUBLISHED Cu2O MATERIAL PARAMETERS
# ==============================================================================
HARTREE_EV = 27.211386245988
BOHR_NM = 0.0529177210903
RY_H_EV = 0.5 * HARTREE_EV
HBAR_EV_S = 6.582119569e-16
C_LIGHT_NM_S = 2.99792458e17
MEV_PER_CM1 = 0.1239841984
# Bulk Cu2O low-T elastic constants (Gupta et al. 2014, arXiv:1311.4701 Table I, citing Hallberg & Hanson 1970)
# and mass density (Schweiner et al. 2016, arXiv:1602.01813 Table I):
ELASTIC_CU2O = {"C11": 121.0e9, "C12": 105.0e9, "C44": 10.9e9, "rho": 6090.0}
# hbar^2 / (2 m_0) in 1e-14 ueV m^2 and in eV nm^2:
HBAR2_2M0_1E14 = 0.5 * HARTREE_EV * 1e6 * (BOHR_NM * 1e-9)**2 * 1e14   # 3.80998212
HBAR2_2M0_EV_NM2 = 0.5 * HARTREE_EV * (BOHR_NM**2)                     # 0.0380998212
AU_TO_1E14 = 2.0 * HBAR2_2M0_1E14

# Schweiner et al., PRB 95, 195201 (2017a, arXiv:1704.00548) & PRB 96, 245202 (2017b, arXiv:1711.04482), Table 1:
PARAMS = {
    "Eg_2017a": 2.17202,   # eV
    "Eg_2017b": 2.17208,   # eV
    "m_e": 0.99,
    "Delta": 0.131,        # eV
    "gamma1": 1.76,
    "gamma2": 0.7532,
    "gamma3": -0.3668,
    "eta1": -0.020,
    "eta2": -0.0037,
    "eta3": -0.0337,
    "a_lat_nm": 0.42696,   # nm
    "eps_s1": 7.5,
    "eps_b1": 7.11,
    "eps_s2": 7.11,
    "eps_b2": 6.46,
    "hw_LO1": 0.0187,      # eV
    "hw_LO2": 0.087,       # eV
    "J0": 0.792,           # eV
    "V0_Haken": 0.539,     # eV
    "V0_PB": 0.694,        # eV
}

A_AU = PARAMS["a_lat_nm"] / BOHR_NM
V_UC_AU = A_AU**3

# Schone, Stolz, and Naka, PRB 96, 115207 (2017, arXiv:1705.09521), Tables I & II:
SSN = {
    "a_y": 0.81, "a_g": 0.74, "a_b": 1.72, "a_v": 1.36,   # nm
    "E_1Sy": 2.033, "E_2Sy": 2.138, "E_1Sg": 2.154,       # eV
    "E_1Sb": 2.569, "E_1Sv": 2.715, "hw_3m": 0.0136,      # eV
    "M_1Sy": 2.61, "M_2Sy": 1.56, "M_1Sg": 2.61,          # m_0
    "eps0": 7.5,
}
RY_B = RY_H_EV * BOHR_NM / (SSN["a_b"] * SSN["eps0"])
RY_V = RY_H_EV * BOHR_NM / (SSN["a_v"] * SSN["eps0"])
E_BLUE = lambda n: SSN["E_1Sb"] + RY_B * (1.0 - 1.0 / (n**2))
E_VIOLET = lambda n: SSN["E_1Sv"] + RY_V * (1.0 - 1.0 / (n**2))

# Hole basis ordering: (m_I in [+1, 0, -1]) x (m_Sh in [+1/2, -1/2])
HOLE_JZ = np.array([1.5, 0.5, 0.5, -0.5, -0.5, -1.5])
SE_Z = np.array([0.5, -0.5])


# ==============================================================================
# CORE MULTIBAND HAMILTONIAN ENGINE (CARTESIAN + ORTHONORMAL COULOMB-STURMIAN)
# ==============================================================================
def cg_L_1(L, M, mu, Lp):
    """Exact Clebsch-Gordan coefficient <L M; 1 mu | Lp M+mu>."""
    Mp = M + mu
    if abs(Mp) > Lp:
        return 0.0
    if Lp == L + 1:
        if mu == 0:
            return np.sqrt(((L + 1)**2 - M**2) / ((2*L + 1)*(L + 1)))
        if mu == 1:
            return np.sqrt((L + M + 1)*(L + M + 2) / ((2*L + 1)*(2*L + 2)))
        if mu == -1:
            return np.sqrt((L - M + 1)*(L - M + 2) / ((2*L + 1)*(2*L + 2)))
    elif Lp == L - 1 and L >= 1:
        if mu == 0:
            return -np.sqrt((L**2 - M**2) / (L*(2*L + 1)))
        if mu == 1:
            return np.sqrt((L - M - 1)*(L - M) / (2*L*(2*L + 1)))
        if mu == -1:
            return np.sqrt((L + M - 1)*(L + M) / (2*L*(2*L + 1)))
    return 0.0


def grad_sph_coeffs(L, M, mu):
    c_p = np.sqrt((L + 1) / (2*L + 3)) * cg_L_1(L, M, mu, L + 1)
    c_m = -np.sqrt(L / (2*L - 1)) * cg_L_1(L, M, mu, L - 1) if L >= 1 else 0.0
    return c_p, c_m


def build_hole_operators(params=PARAMS):
    Ip = np.sqrt(2.0) * np.array([[0, 1, 0], [0, 0, 1], [0, 0, 0]], dtype=complex)
    Im = Ip.T.conj()
    Ix, Iy, Iz = 0.5*(Ip + Im), (Ip - Im)/(2j), np.diag([1.0, 0.0, -1.0]).astype(complex)
    I_vec = [Ix, Iy, Iz]

    sx = 0.5 * np.array([[0, 1], [1, 0]], dtype=complex)
    sy = 0.5 * np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = 0.5 * np.array([[1, 0], [0, -1]], dtype=complex)
    S_vec = [sx, sy, sz]

    I6 = [np.kron(I_vec[a], np.eye(2)) for a in range(3)]
    S6 = [np.kron(np.eye(3), S_vec[a]) for a in range(3)]
    Id6 = np.eye(6, dtype=complex)
    I_dot_S = sum(I6[a] @ S6[a] for a in range(3))

    P_green = (2.0 / 3.0) * (Id6 + I_dot_S)
    P_yellow = Id6 - P_green
    H_so = (params["Delta"] / HARTREE_EV) * P_green

    g1, g2, g3 = params["gamma1"], params["gamma2"], params["gamma3"]
    e1, e2, e3 = params["eta1"], params["eta2"], params["eta3"]
    W = [[None]*3 for _ in range(3)]
    for a in range(3):
        for b in range(3):
            if a == b:
                W[a][a] = 0.5 * (
                    (g1 + 4*g2)*Id6 + 2*(e1 + 2*e2)*I_dot_S
                    - 6*g2*(I6[a] @ I6[a]) - 12*e2*(I6[a] @ S6[a])
                )
            else:
                ac_I = 0.5 * (I6[a] @ I6[b] + I6[b] @ I6[a])
                W[a][b] = 0.5 * (-6*g3*ac_I - 6*e3*(I6[a] @ S6[b] + I6[b] @ S6[a]))

    Se12 = [np.kron(Id6, S_vec[a]) for a in range(3)]
    Sh12 = [np.kron(S6[a], np.eye(2)) for a in range(3)]
    Id12 = np.eye(12, dtype=complex)
    P_singlet12 = 0.25 * Id12 - sum(Se12[a] @ Sh12[a] for a in range(3))

    sing = {}
    for idx_I, m_I in enumerate([+1, 0, -1]):
        v = np.zeros(12, dtype=complex)
        v[(idx_I*2 + 0)*2 + 1] = +1.0 / np.sqrt(2.0)
        v[(idx_I*2 + 1)*2 + 0] = -1.0 / np.sqrt(2.0)
        sing[m_I] = v
    sing_cart = {
        "xy": sing[0],
        "yz": (-sing[+1] + sing[-1]) / np.sqrt(2.0),
        "zx": (1j / np.sqrt(2.0)) * (sing[+1] + sing[-1]),
    }

    U_JM = np.zeros((6, 6), dtype=complex)
    U_JM[0, 0] = 1.0
    U_JM[1, 1] = np.sqrt(1/3); U_JM[2, 1] = np.sqrt(2/3)
    U_JM[3, 2] = np.sqrt(2/3); U_JM[4, 2] = np.sqrt(1/3)
    U_JM[5, 3] = 1.0
    U_JM[1, 4] = np.sqrt(2/3); U_JM[2, 4] = -np.sqrt(1/3)
    U_JM[3, 5] = np.sqrt(1/3); U_JM[4, 5] = -np.sqrt(2/3)

    return {
        "Id6": Id6, "I6": I6, "S6": S6, "I_dot_S": I_dot_S,
        "P_green": P_green, "P_yellow": P_yellow, "H_so": H_so, "W": W,
        "Id12": Id12, "P_singlet12": P_singlet12, "singlet_cart": sing_cart, "U_JM": U_JM,
    }


def verify_hamiltonian_vs_schweiner2017b(ho, params=PARAMS):
    """Verify Cartesian H0(k), H1(k), H2([001]), H2([111]) match arXiv:1711.04482 Supplemental Material to <1e-14."""
    I6, S6, Id6, I_dot_S = ho["I6"], ho["S6"], ho["Id6"], ho["I_dot_S"]
    def vec_to_sph(V):
        return {+1: -(V[0] + 1j*V[1])/np.sqrt(2), 0: V[2], -1: +(V[0] - 1j*V[1])/np.sqrt(2)}
    cg112 = {
        (1,1,2): 1.0, (1,0,1): 1/np.sqrt(2), (0,1,1): 1/np.sqrt(2),
        (1,-1,0): 1/np.sqrt(6), (0,0,0): np.sqrt(2/3), (-1,1,0): 1/np.sqrt(6),
        (0,-1,-1): 1/np.sqrt(2), (-1,0,-1): 1/np.sqrt(2), (-1,-1,-2): 1.0
    }
    def rank2_prod(A_sph, B_sph, scale=1.0):
        return {q: scale * sum(cg112[(m1, m2, q)] * (A_sph[m1] @ B_sph[m2])
                               for m1 in (-1,0,1) for m2 in (-1,0,1) if (m1,m2,q) in cg112)
                for q in (-2,-1,0,1,2)}
    I_sph, S_sph = vec_to_sph(I6), vec_to_sph(S6)
    I2 = rank2_prod(I_sph, I_sph, scale=3.0)
    D2 = rank2_prod(I_sph, S_sph, scale=1.0)
    rng = np.random.default_rng(123)
    k = rng.normal(size=3)
    k_sph = vec_to_sph(k)
    P2 = {q: 3.0 * sum(cg112[(m1, m2, q)] * k_sph[m1] * k_sph[m2]
                       for m1 in (-1,0,1) for m2 in (-1,0,1) if (m1,m2,q) in cg112)
          for q in (-2,-1,0,1,2)}
    cg224_0 = {2: 1/np.sqrt(70), 1: 4/np.sqrt(70), 0: 6/np.sqrt(70), -1: 4/np.sqrt(70), -2: 1/np.sqrt(70)}
    dot2 = lambda P, T: sum(((-1)**q) * P[q] * T[-q] for q in (-2,-1,0,1,2))
    hex4 = lambda P, T: P[2]*T[2] + P[-2]*T[-2] + (np.sqrt(70)/5.0)*sum(cg224_0[m]*P[m]*T[-m] for m in (-2,-1,0,1,2))
    cg121_0 = {1: np.sqrt(3/10), 0: -np.sqrt(2/5), -1: np.sqrt(3/10)}
    cg123_0 = {1: np.sqrt(1/5), 0: np.sqrt(3/5), -1: np.sqrt(1/5)}
    c12 = lambda P1, T2, cg: sum(cg[m] * P1[m] * T2[-m] for m in (-1,0,1))

    m_e = params["m_e"]
    g1, g2, g3 = params["gamma1"], params["gamma2"], params["gamma3"]
    e1, e2, e3 = params["eta1"], params["eta2"], params["eta3"]
    g1p = g1 + 1.0 / m_e
    mup, delp = (6*g3 + 4*g2)/(5*g1p), (g3 - g2)/g1p
    nu, tau = (6*e3 + 4*e2)/(5*e1), (e3 - e2)/e1
    a_cm = m_e / (m_e + 1.0/g1)
    g_cm = 1.0 - a_cm
    k2 = float(np.dot(k, k))

    H0_s = (0.5*g1p*(k2*Id6 - (mup/3)*dot2(P2,I2) + (delp/3)*hex4(P2,I2))
            + 3*e1*((1/3)*k2*I_dot_S - (nu/3)*dot2(P2,D2) + (tau/3)*hex4(P2,D2)))
    H0_c = (0.5/m_e)*k2*Id6 + sum(k[a]*k[b]*ho["W"][a][b] for a in range(3) for b in range(3))
    err_H0 = float(np.max(np.abs(H0_s - H0_c)))

    H1_s = ((1/(2*m_e))*(-2*np.sqrt(5/3)*mup*c12(k_sph,I2,cg121_0) - 4*np.sqrt(2/5)*delp*c12(k_sph,I2,cg123_0))
            + (3*e1/(g1p*m_e))*(-(2/3)*k_sph[0]*I_dot_S - 2*np.sqrt(5/3)*nu*c12(k_sph,D2,cg121_0) - 4*np.sqrt(2/5)*tau*c12(k_sph,D2,cg123_0)))
    H1_c = sum(k[a]*((a_cm/m_e if a==2 else 0.0)*Id6 - 2*g_cm*ho["W"][a][2]) for a in range(3))
    err_H1 = float(np.max(np.abs(H1_s - H1_c)))

    H2_s = (((g1p*m_e - 1)/(2*g1p*m_e**2))*Id6
            + (1/(2*g1p*m_e**2))*(-np.sqrt(2/3)*mup + (2/5)*np.sqrt(6)*delp)*I2[0]
            + (3*e1/(g1p**2*m_e**2))*((1/3)*I_dot_S + (-np.sqrt(2/3)*nu + (2/5)*np.sqrt(6)*tau)*D2[0]))
    H2_c = (a_cm**2/(2*m_e))*Id6 + (g_cm**2)*ho["W"][2][2]
    err_H2_001 = float(np.max(np.abs(H2_s - H2_c)))

    n111 = np.array([1.0, 1.0, 1.0]) / np.sqrt(3.0)
    In = sum(n111[i]*I6[i] for i in range(3))
    Sn = sum(n111[i]*S6[i] for i in range(3))
    I2_111 = np.sqrt(1.5) * (3.0*(In @ In) - 2.0*Id6)
    D2_111 = (1.0/np.sqrt(6.0)) * (3.0*(In @ Sn) - I_dot_S)
    H2_111_s = (((g1p*m_e - 1)/(2*g1p*m_e**2))*Id6
                + (1/(2*g1p*m_e**2))*(-np.sqrt(2/3)*(mup + 0.8*delp))*I2_111
                + (3*e1/(g1p**2*m_e**2))*((1/3)*I_dot_S - np.sqrt(2/3)*(nu + 0.8*tau)*D2_111))
    H2_111_c = (a_cm**2/(2*m_e))*Id6 + (g_cm**2)*sum(n111[a]*n111[b]*ho["W"][a][b] for a in range(3) for b in range(3))
    err_H2_111 = float(np.max(np.abs(H2_111_s - H2_111_c)))

    assert max(err_H0, err_H1, err_H2_001, err_H2_111) < 1e-14, f"Operator mismatch: {err_H0}, {err_H1}, {err_H2_001}, {err_H2_111}"
    return err_H0, err_H1, err_H2_001, err_H2_111


def verify_x2_0_and_variational_bounds():
    """Verify arXiv:1609.04275 Appendix X^(2)_0 matrix elements (390 non-zero coupled MEs) and
    arXiv:1604.00492 radial recursions (R3, R1LN2), plus the Rayleigh-Ritz ceiling on <x^2>/<z^2>."""
    def fac(n):
        return math.factorial(int(round(n)))
    def tri(a, b, c):
        return fac(a+b-c) * fac(a-b+c) * fac(-a+b+c) / fac(a+b+c+1)
    def w3j(j1, j2, j3, m1, m2, m3):
        if abs(m1+m2+m3) > 1e-9 or abs(m1) > j1+1e-9 or abs(m2) > j2+1e-9 or abs(m3) > j3+1e-9:
            return 0.0
        if j3 < abs(j1-j2)-1e-9 or j3 > j1+j2+1e-9 or abs((j1+j2+j3)-round(j1+j2+j3)) > 1e-9:
            return 0.0
        pref = ((-1)**int(round(j1-j2-m3))) * math.sqrt(tri(j1,j2,j3)*fac(j1+m1)*fac(j1-m1)*fac(j2+m2)*fac(j2-m2)*fac(j3+m3)*fac(j3-m3))
        kmin = max(0, int(round(j2-j3-m1)), int(round(j1-j3+m2)))
        kmax = min(int(round(j1+j2-j3)), int(round(j1-m1)), int(round(j2+m2)))
        s = sum(((-1)**k) / (fac(k)*fac(j1+j2-j3-k)*fac(j1-m1-k)*fac(j2+m2-k)*fac(j3-j2+m1+k)*fac(j3-j1-m2+k)) for k in range(kmin, kmax+1))
        return pref * s
    def cg(j1, m1, j2, m2, j3, m3):
        return ((-1)**int(round(j1-j2+m3))) * math.sqrt(2*j3+1) * w3j(j1, j2, j3, m1, m2, -m3)
    def w6j(j1, j2, j3, j4, j5, j6):
        for (a, b, c) in [(j1,j2,j3),(j1,j5,j6),(j4,j2,j6),(j4,j5,j3)]:
            if c < abs(a-b)-1e-9 or c > a+b+1e-9 or abs((a+b+c)-round(a+b+c)) > 1e-9:
                return 0.0
        pref = math.sqrt(tri(j1,j2,j3)*tri(j1,j5,j6)*tri(j4,j2,j6)*tri(j4,j5,j3))
        tmin = max(int(round(j1+j2+j3)), int(round(j1+j5+j6)), int(round(j4+j2+j6)), int(round(j4+j5+j3)))
        tmax = min(int(round(j1+j2+j4+j5)), int(round(j2+j3+j5+j6)), int(round(j3+j1+j6+j4)))
        s = sum(((-1)**t)*fac(t+1)/(fac(t-j1-j2-j3)*fac(t-j1-j5-j6)*fac(t-j4-j2-j6)*fac(t-j4-j5-j3)
                *fac(j1+j2+j4+j5-t)*fac(j2+j3+j5+j6-t)*fac(j3+j1+j6+j4-t)) for t in range(tmin, tmax+1))
        return pref * s

    # 1) Reduced ME angular part (arXiv:1609.04275 Appendix C vs Edmonds <L' || sqrt(6) C^(2) || L>)
    max_red_err = 0.0
    for L in (0, 1, 2, 3, 4):
        for Lp in (L-2, L, L+2):
            if Lp < 0:
                continue
            ref = math.sqrt(6) * ((-1)**Lp) * math.sqrt((2*Lp+1)*(2*L+1)) * w3j(Lp, 2, L, 0, 0, 0)
            if Lp == L + 2:
                c2 = (L+1)*(L+2) / math.sqrt((2*L+1)*(2*L+3)**2*(2*L+5))
                sc = 1.5 / ((L+1)*(L+2)) * math.sqrt(math.prod([2*L+j for j in range(1, 6)])) * c2
            elif Lp == L:
                if L == 0:
                    sc = 0.0
                else:
                    c2 = (L+1)**2/((2*L+1)*(2*L+3)) + L**2/((2*L+1)*(2*L-1))
                    sc = -math.sqrt(3/8) / (L*(L+1)) * math.sqrt(math.prod([2*L+j for j in range(-1, 4)])) * (3*c2 - 1)
            else:
                c2 = L*(L-1) / math.sqrt((2*L+1)*(2*L-1)**2*(2*L-3))
                sc = 1.5 / (L*(L-1)) * math.sqrt(math.prod([2*L+j for j in range(-3, 2)])) * c2
            max_red_err = max(max_red_err, abs(ref - sc))

    # 2) All 390 non-zero coupled MEs <Pi'|X_0^(2)|Pi> (arXiv:1609.04275 Appendix B)
    st_cache = {}
    def get_st(L, J, F, Ft, MFt):
        key = (L, J, F, Ft, MFt)
        if key not in st_cache:
            d = {}
            for mF2 in range(-int(round(2*F)), int(round(2*F))+1, 2):
                mF = mF2 / 2.0
                mSe = MFt - mF
                if abs(abs(mSe) - 0.5) > 1e-9:
                    continue
                c1 = cg(F, mF, 0.5, mSe, Ft, MFt)
                if abs(c1) < 1e-12:
                    continue
                for mL in range(-L, L+1):
                    mJ = mF - mL
                    if abs(mJ) > J + 1e-9:
                        continue
                    c2 = cg(L, mL, J, mJ, F, mF)
                    if abs(c2) < 1e-12:
                        continue
                    k2 = (mL, round(2*mJ), round(2*mSe))
                    d[k2] = d.get(k2, 0.0) + c1 * c2
            st_cache[key] = d
        return st_cache[key]

    n_checked, max_cpl_err = 0, 0.0
    for J in (0.5, 1.5):
        for L1 in (0, 2, 4):
            for L2 in (0, 2, 4):
                if abs(L1 - L2) > 2:
                    continue
                F1s = [abs(L1-J) + k for k in range(int(round(L1+J-abs(L1-J)))+1)]
                F2s = [abs(L2-J) + k for k in range(int(round(L2+J-abs(L2-J)))+1)]
                for F1 in F1s:
                    for F2 in F2s:
                        for Ft1 in (abs(F1-0.5), F1+0.5):
                            for Ft2 in (abs(F2-0.5), F2+0.5):
                                for MFt in (0, 1):
                                    if MFt > min(Ft1, Ft2):
                                        continue
                                    s1, s2 = get_st(L1, J, F1, Ft1, MFt), get_st(L2, J, F2, Ft2, MFt)
                                    ref = sum(s1[k]*c2*math.sqrt(6)*((-1)**k[0])*math.sqrt((2*L1+1)*(2*L2+1))
                                              *w3j(L1, 2, L2, -k[0], 0, k[0])*w3j(L1, 2, L2, 0, 0, 0)
                                              for k, c2 in s2.items() if k in s1)
                                    red = math.sqrt(6)*((-1)**L1)*math.sqrt((2*L1+1)*(2*L2+1))*w3j(L1, 2, L2, 0, 0, 0)
                                    ph = (-1)**int(round(Ft1+Ft2-MFt+F1+F2+L1+J+0.5))
                                    sc = (ph*red*math.sqrt((2*Ft1+1)*(2*Ft2+1)*(2*F1+1)*(2*F2+1))
                                          *w3j(Ft1, 2, Ft2, -MFt, 0, MFt)*w6j(F1, Ft1, 0.5, Ft2, F2, 2)*w6j(L1, F1, J, F2, L2, 2))
                                    if abs(ref) > 1e-8 or abs(sc) > 1e-8:
                                        n_checked += 1
                                        max_cpl_err = max(max_cpl_err, abs(ref - sc))

    # 3) Radial recursion check (R3 and R1LN2 from arXiv:1604.00492 at alpha=1)
    def N1(L, M, j):
        if j == 1: return math.sqrt((L+M+1)*(L-M+1)/((2*L+1)*(2*L+3)))
        if j == -1 and L >= 1 and abs(M) <= L-1: return math.sqrt((L+M)*(L-M)/((2*L+1)*(2*L-1)))
        return 0.0
    def R1_r(N, L, j):
        if N < 0 or L < 0: return 0.0
        if j == 1: return -0.5*math.sqrt((N+1)*(N+L+2)*(N+2*L+2)/(N+L+1))
        if j == 0: return float(N+L+1)
        if j == -1 and N >= 1: return -0.5*math.sqrt(N*(N+L)*(N+2*L+1)/(N+L+1))
        return 0.0
    def L1_r(N, L, j, k):
        if N < 0 or L < 0: return 0.0
        if k == -1 and L >= 1:
            if j == 2: return 0.5*math.sqrt((N+2)*(N+1)*(N+L+2)/(N+L+1))
            if j == 1: return -math.sqrt((N+1)*(N+2*L+1))
            if j == 0: return 0.5*math.sqrt((N+2*L)*(N+2*L+1)*(N+L)/(N+L+1))
        elif k == 1:
            if j == 0: return 0.5*math.sqrt((N+2*L+2)*(N+2*L+3)*(N+L+2)/(N+L+1))
            if j == -1 and N >= 1: return -math.sqrt(N*(N+2*L+2))
            if j == -2 and N >= 2: return 0.5*math.sqrt(N*(N-1)*(N+L)/(N+L+1))
        return 0.0
    def R3_r(N, L, j):
        return sum(sum(R1_r(N,L,u)*R1_r(N+u,L,w-u) for u in (-1,0,1))*R1_r(N+w,L,j-w) for w in range(-2,3))
    def R1LN2_r(N, L, M, j, k):
        def ln2(n, l, m, jj, kk):
            return sum(L1_r(n,l,w,kk+v)*N1(l,m,kk+v)*L1_r(n+w,l+kk+v,jj-w,-v)*N1(l+kk+v,m,-v)
                       for v in (-1,1) if abs(kk+v)==1 for w in range(-2,3))
        return sum(ln2(N,L,M,w,k)*R1_r(N+w,L+k,j-w) for w in range(-4,5))

    x_gl, w_gl = laggauss(36)
    r_gl = 0.5 * x_gl
    def U_raw1(N, L):
        pref = math.exp(math.log(2.0) + 0.5*(gammaln(N+1) - math.log(N+L+1) - gammaln(N+2*L+2)))
        return pref * (x_gl**L) * eval_genlaguerre(N, 2*L+1, x_gl)
    max_rad_err = 0.0
    for L in (0, 2):
        c2_p = (L+1)*(L+2)/math.sqrt((2*L+1)*(2*L+3)**2*(2*L+5))
        c2_0 = (L+1)**2/((2*L+1)*(2*L+3)) + (L**2/((2*L+1)*(2*L-1)) if L >= 1 else 0.0)
        for N in (0, 1, 2):
            for Np in range(max(0, N-3), N+4):
                num = float(np.sum(w_gl*(r_gl**4)*0.5*U_raw1(Np, L)*U_raw1(N, L)))
                max_rad_err = max(max_rad_err, abs(num - R3_r(N, L, Np-N)/(N+L+(Np-N)+1)))
                max_rad_err = max(max_rad_err, abs(num*c2_0 - R1LN2_r(N, L, 0, Np-N, 0)/(N+L+(Np-N)+1)))
            for Np in range(max(0, N-5), N+2):
                num = float(np.sum(w_gl*(r_gl**4)*0.5*U_raw1(Np, L+2)*U_raw1(N, L))) * c2_p
                max_rad_err = max(max_rad_err, abs(num - R1LN2_r(N, L, 0, Np-N, 2)/(N+L+(Np-N)+3)))

    # 4) Rayleigh-Ritz variational ceiling on <x^2>/<z^2> for ANY L in {0, 2} wavefunction
    M02 = np.array([[1.0/3.0, 2.0/(3.0*np.sqrt(5.0))], [2.0/(3.0*np.sqrt(5.0)), 11.0/21.0]])
    lam_min = float(np.linalg.eigvalsh(M02)[0])
    lam_exact = (15.0 - 2.0*np.sqrt(30.0)) / 35.0
    ratio_max_02 = (1.0 - lam_min) / (2.0 * lam_min)
    ratio_exact_02 = 2.0 + np.sqrt(30.0) / 3.0
    assert max_red_err < 1e-12 and max_cpl_err < 1e-12 and max_rad_err < 1e-10
    assert abs(lam_min - lam_exact) < 1e-14 and abs(ratio_max_02 - ratio_exact_02) < 1e-13
    assert ratio_max_02 < 116.4 / 29.9
    return n_checked, max(max_red_err, max_cpl_err), max_rad_err, lam_min, ratio_max_02


def build_xyz2_quadrature(sp):
    """Independent 3D Gauss-Legendre angular + Gauss-Laguerre radial builders for X^2, Y^2, Z^2."""
    n_th, n_ph = 18, 36
    mu_q, w_mu = leggauss(n_th)
    th_q = np.arccos(mu_q)
    ph_q = np.linspace(0, 2*np.pi, n_ph, endpoint=False)
    w_ph = 2*np.pi / n_ph
    TH, PH = np.meshgrid(th_q, ph_q, indexing="ij")
    W = (w_mu[:, None] * np.full((1, n_ph), w_ph)).ravel()
    Xhat = (np.sin(TH)*np.cos(PH)).ravel()
    Yhat = (np.sin(TH)*np.sin(PH)).ravel()
    Zhat = np.cos(TH).ravel()
    Ymat = np.array([sph_harm_y(L, M, TH.ravel(), PH.ravel()) for (L, M) in sp.LM_list])
    ang_x2 = (Ymat.conj() * (W * Xhat**2)[None, :]) @ Ymat.T
    ang_y2 = (Ymat.conj() * (W * Yhat**2)[None, :]) @ Ymat.T
    ang_z2 = (Ymat.conj() * (W * Zhat**2)[None, :]) @ Ymat.T
    jac_r4 = (0.5 * sp.alpha)**5 * (sp.x_gl**4) * sp.w_gl
    rad_r2 = {(L1, L2): (sp.U_tilde[L1] * jac_r4) @ sp.U_tilde[L2].T
              for L1 in sp.N_per_L for L2 in sp.N_per_L if abs(L1 - L2) <= 2}
    ns = sp.n_spatial
    X2 = np.zeros((ns, ns), dtype=complex)
    Y2 = np.zeros((ns, ns), dtype=complex)
    Z2 = np.zeros((ns, ns), dtype=complex)
    for i1, (L1, M1) in enumerate(sp.LM_list):
        s1 = sp.LM_slice[(L1, M1)]
        for i2, (L2, M2) in enumerate(sp.LM_list):
            if abs(L1 - L2) > 2:
                continue
            s2 = sp.LM_slice[(L2, M2)]
            r2 = rad_r2[(L1, L2)]
            if abs(ang_x2[i1, i2]) > 1e-14: X2[s1, s2] += ang_x2[i1, i2] * r2
            if abs(ang_y2[i1, i2]) > 1e-14: Y2[s1, s2] += ang_y2[i1, i2] * r2
            if abs(ang_z2[i1, i2]) > 1e-14: Z2[s1, s2] += ang_z2[i1, i2] * r2
    return X2, Y2, Z2


def christoffel_acoustic_velocities(d_hat, el=ELASTIC_CU2O):
    """Cubic Christoffel acoustic velocities [v_TA_slow, v_TA_fast, v_LA] in m/s."""
    n = np.asarray(d_hat, dtype=float); n /= np.linalg.norm(n)
    C11, C12, C44, rho = el["C11"], el["C12"], el["C44"], el["rho"]
    G = np.array([[C11*n[i]**2 + C44*(1.0 - n[i]**2) if i == j else (C12 + C44)*n[i]*n[j]
                   for j in range(3)] for i in range(3)], dtype=float)
    return np.sqrt(np.linalg.eigvalsh(G) / rho)


def raman_parabolic_shifts(M_m0, v_ms, dW_meV, E0_eV=2.15):
    """Parabolic 2-LA (E(K)+hvK=dW), 1-LA RBS (hv(K_ex+k_opt)), and 2G3-+LA backscattering shifts (meV)."""
    c_kin = HBAR2_2M0_EV_NM2 * 1e3 / M_m0
    hv = HBAR_EV_S * 1e12 * v_ms
    K_2LA = (-hv + np.sqrt(hv**2 + 4.0*c_kin*dW_meV)) / (2.0*c_kin)
    dE_2LA = 2.0 * hv * K_2LA
    K_ex = np.sqrt(dW_meV / c_kin)
    k_opt = E0_eV * np.sqrt(PARAMS["eps_s1"]) / (HBAR_EV_S * C_LIGHT_NM_S)
    dE_1LA = hv * (K_ex + k_opt)
    q_max = max(0.0, 2.0 * (K_ex - hv / (2.0*c_kin)))
    dE_ac_G3 = hv * q_max
    return K_2LA, dE_2LA, dE_1LA, dE_ac_G3


class SpatialBasis:
    """Orthonormalized Coulomb-Sturmian basis with exact Gauss-Laguerre radial/Yukawa integration."""
    def __init__(self, n_max, L_list, alpha_au, params=PARAMS, potential="Haken"):
        self.n_max = n_max
        self.L_list = sorted(list(L_list))
        self.alpha = float(alpha_au)
        self.params = params
        self.potential = potential

        nq = n_max + 12
        x_gl, w_gl = laggauss(nq)
        self.x_gl, self.w_gl = x_gl, w_gl
        jac_r2 = (0.5 * self.alpha)**3 * (x_gl**2) * w_gl
        jac_r1 = (0.5 * self.alpha)**2 * x_gl * w_gl
        jac_r3 = (0.5 * self.alpha)**4 * (x_gl**3) * w_gl
        jac_r4 = (0.5 * self.alpha)**5 * (x_gl**4) * w_gl

        m_e, g1 = params["m_e"], params["gamma1"]
        hw1, hw2 = params["hw_LO1"] / HARTREE_EV, params["hw_LO2"] / HARTREE_EV
        rho_e1, rho_h1 = np.sqrt(1.0 / (2.0 * m_e * hw1)), np.sqrt(g1 / (2.0 * hw1))
        rho_e2, rho_h2 = np.sqrt(1.0 / (2.0 * m_e * hw2)), np.sqrt(g1 / (2.0 * hw2))
        ie1 = 1.0 / params["eps_b1"] - 1.0 / params["eps_s1"]
        ie2 = 1.0 / params["eps_b2"] - 1.0 / params["eps_s2"]

        if potential == "Haken":
            yukawa = [(0.5*ie1, rho_h1), (0.5*ie1, rho_e1), (0.5*ie2, rho_h2), (0.5*ie2, rho_e2)]
        elif potential == "PB":
            ch = 1.0 / (1.0 - m_e * g1)
            ce = -(m_e * g1) / (1.0 - m_e * g1)
            yukawa = [(ie1*ch, rho_h1), (ie1*ce, rho_e1), (ie2*ch, rho_h2), (ie2*ce, rho_e2)]
        elif potential == "Coulomb":
            yukawa = []
        else:
            raise ValueError(potential)

        self.N_per_L, self.C_L = {}, {}
        self.U_tilde, self.Dp_tilde, self.Dm_tilde, self.U0_tilde = {}, {}, {}, {}
        self.V_rad, self.R1_rad, self.R2_rad = {}, {}, {}

        for L in self.L_list:
            NL = n_max - L
            if NL <= 0:
                continue
            self.N_per_L[L] = NL
            U_raw = np.zeros((NL, nq))
            Dp_raw = np.zeros((NL, nq))
            Dm_raw = np.zeros((NL, nq)) if L >= 1 else None
            U0_raw = np.zeros(NL) if L == 0 else None

            for N in range(NL):
                pref = np.exp(np.log(2.0) - 1.5*np.log(self.alpha)
                              + 0.5*(gammaln(N+1) - np.log(N+L+1) - gammaln(N+2*L+2)))
                LN = eval_genlaguerre(N, 2*L + 1, x_gl)
                dLN = -eval_genlaguerre(N - 1, 2*L + 2, x_gl) if N >= 1 else np.zeros_like(x_gl)
                xL = x_gl**L
                U_raw[N] = pref * xL * LN
                Dp_raw[N] = (2.0 / self.alpha) * pref * xL * (-0.5*LN + dLN)
                if L >= 1:
                    Dm_raw[N] = Dp_raw[N] + (2.0 / self.alpha) * (2*L + 1) * pref * (x_gl**(L - 1)) * LN
                if L == 0:
                    U0_raw[N] = pref * (N + 1)

            S = (U_raw * jac_r2) @ U_raw.T
            evals, evecs = eigh(0.5*(S + S.T))
            C = (evecs / np.sqrt(evals)) @ evecs.T
            self.C_L[L] = C
            Ut = C.T @ U_raw
            self.U_tilde[L] = Ut
            self.Dp_tilde[L] = C.T @ Dp_raw
            self.Dm_tilde[L] = C.T @ Dm_raw if L >= 1 else None
            if L == 0:
                self.U0_tilde[0] = C.T @ U0_raw

            V_mat = -(1.0 / params["eps_s1"]) * ((Ut * jac_r1) @ Ut.T)
            for coeff, rho_m in yukawa:
                beta_y = 2.0 / self.alpha + 1.0 / rho_m
                x_y = (2.0 / self.alpha) * (x_gl / beta_y)
                U_y = np.zeros((NL, nq))
                for N in range(NL):
                    pref = np.exp(np.log(2.0) - 1.5*np.log(self.alpha)
                                  + 0.5*(gammaln(N+1) - np.log(N+L+1) - gammaln(N+2*L+2)))
                    U_y[N] = pref * (x_y**L) * eval_genlaguerre(N, 2*L + 1, x_y)
                Ut_y = C.T @ U_y
                V_mat -= coeff * ((Ut_y * ((x_gl / beta_y**2) * w_gl)) @ Ut_y.T)

            self.V_rad[L] = 0.5 * (V_mat + V_mat.T)
            R1 = (Ut * jac_r3) @ Ut.T
            R2 = (Ut * jac_r4) @ Ut.T
            self.R1_rad[L] = 0.5 * (R1 + R1.T)
            self.R2_rad[L] = 0.5 * (R2 + R2.T)

        self.LM_list, self.LM_slice = [], {}
        idx = 0
        for L in self.L_list:
            if L not in self.N_per_L:
                continue
            NL = self.N_per_L[L]
            for M in range(-L, L + 1):
                self.LM_list.append((L, M))
                self.LM_slice[(L, M)] = slice(idx, idx + NL)
                idx += NL
        self.n_spatial = idx
        self.M_arr = np.zeros(idx, dtype=int)
        for (L, M) in self.LM_list:
            self.M_arr[self.LM_slice[(L, M)]] = M

        rad_U_Dp, rad_U_Dm, rad_Dp_Dp, rad_Dm_Dm, rad_Dp_Dm, rad_Dm_Dp = {}, {}, {}, {}, {}, {}
        for L in self.N_per_L:
            rad_Dp_Dp[L] = (self.Dp_tilde[L] * jac_r2) @ self.Dp_tilde[L].T
            if L >= 1:
                rad_Dm_Dm[L] = (self.Dm_tilde[L] * jac_r2) @ self.Dm_tilde[L].T
            if (L + 1) in self.N_per_L:
                rad_U_Dp[(L + 1, L)] = (self.U_tilde[L + 1] * jac_r2) @ self.Dp_tilde[L].T
            if (L - 1) in self.N_per_L:
                rad_U_Dm[(L - 1, L)] = (self.U_tilde[L - 1] * jac_r2) @ self.Dm_tilde[L].T
            if (L - 2) in self.N_per_L and L >= 2:
                rad_Dp_Dm[(L - 2, L)] = (self.Dp_tilde[L - 2] * jac_r2) @ self.Dm_tilde[L].T
            if (L + 2) in self.N_per_L:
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
                cp, cm = grad_sph_coeffs(L, M, mu)
                if cp != 0.0 and (L + 1, M + mu) in self.LM_slice:
                    grad_sph[mu][self.LM_slice[(L + 1, M + mu)], sl] += cp * rad_U_Dp[(L + 1, L)]
                if cm != 0.0 and (L - 1, M + mu) in self.LM_slice:
                    grad_sph[mu][self.LM_slice[(L - 1, M + mu)], sl] += cm * rad_U_Dm[(L - 1, L)]

        gg_sph = {(mup, mu): np.zeros((ns, ns), dtype=complex)
                  for mup in (-1, 0, +1) for mu in (-1, 0, +1)}
        for (L, M) in self.LM_list:
            sl = self.LM_slice[(L, M)]
            for mu in (-1, 0, +1):
                cp, cm = grad_sph_coeffs(L, M, mu)
                for mup in (-1, 0, +1):
                    Mp = M + mu - mup
                    if cp != 0.0:
                        if abs(Mp) <= L and (L, Mp) in self.LM_slice:
                            cpp, _ = grad_sph_coeffs(L, Mp, mup)
                            if cpp != 0.0:
                                gg_sph[(mup, mu)][self.LM_slice[(L, Mp)], sl] += cpp * cp * rad_Dp_Dp[L]
                        if (L + 2, Mp) in self.LM_slice:
                            _, cmp = grad_sph_coeffs(L + 2, Mp, mup)
                            if cmp != 0.0:
                                gg_sph[(mup, mu)][self.LM_slice[(L + 2, Mp)], sl] += cmp * cp * rad_Dm_Dp[(L + 2, L)]
                    if cm != 0.0:
                        if abs(Mp) <= L and (L, Mp) in self.LM_slice:
                            _, cmp = grad_sph_coeffs(L, Mp, mup)
                            if cmp != 0.0:
                                gg_sph[(mup, mu)][self.LM_slice[(L, Mp)], sl] += cmp * cm * rad_Dm_Dm[L]
                        if L >= 2 and (L - 2, Mp) in self.LM_slice:
                            cpp, _ = grad_sph_coeffs(L - 2, Mp, mup)
                            if cpp != 0.0:
                                gg_sph[(mup, mu)][self.LM_slice[(L - 2, Mp)], sl] += cpp * cm * rad_Dp_Dm[(L - 2, L)]

        inv_s2 = 1.0 / np.sqrt(2.0)
        T = [
            {+1: -inv_s2, 0: 0.0, -1: +inv_s2},
            {+1: +1j*inv_s2, 0: 0.0, -1: +1j*inv_s2},
            {+1: 0.0, 0: 1.0, -1: 0.0},
        ]
        self.p_cart = []
        for a in range(3):
            g_a = sum(T[a][mu] * grad_sph[mu] for mu in (-1, 0, +1) if T[a][mu] != 0.0)
            self.p_cart.append(-1j * g_a)
        self.pp_cart = [[None]*3 for _ in range(3)]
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

    def build_r_operator(self):
        R = np.zeros((self.n_spatial, self.n_spatial), dtype=complex)
        for (L, M) in self.LM_list:
            sl = self.LM_slice[(L, M)]
            R[sl, sl] = self.R1_rad[L]
        return R

    def build_r2_and_z2_operators(self):
        ns = self.n_spatial
        R2 = np.zeros((ns, ns), dtype=complex)
        Z2 = np.zeros((ns, ns), dtype=complex)
        def cos_c(L, M):
            cp = np.sqrt(((L + 1)**2 - M**2) / ((2*L + 1)*(2*L + 3)))
            cm = np.sqrt((L**2 - M**2) / ((2*L - 1)*(2*L + 1))) if L >= 1 else 0.0
            return cp, cm
        jac_r4 = (0.5 * self.alpha)**5 * (self.x_gl**4) * self.w_gl
        r2p = {}
        for L in self.N_per_L:
            r2p[(L, L)] = self.R2_rad[L]
            if (L + 2) in self.N_per_L:
                r2p[(L + 2, L)] = (self.U_tilde[L + 2] * jac_r4) @ self.U_tilde[L].T
            if (L - 2) in self.N_per_L:
                r2p[(L - 2, L)] = (self.U_tilde[L - 2] * jac_r4) @ self.U_tilde[L].T
        for (L, M) in self.LM_list:
            sl = self.LM_slice[(L, M)]
            R2[sl, sl] = self.R2_rad[L]
            cp, cm = cos_c(L, M)
            Z2[sl, sl] += (cp**2 + cm**2) * r2p[(L, L)]
            if (L + 2, M) in self.LM_slice:
                cp2, _ = cos_c(L + 1, M)
                Z2[self.LM_slice[(L + 2, M)], sl] += (cp * cp2) * r2p[(L + 2, L)]
            if (L - 2, M) in self.LM_slice and L >= 2:
                _, cm2 = cos_c(L - 1, M)
                Z2[self.LM_slice[(L - 2, M)], sl] += (cm * cm2) * r2p[(L - 2, L)]
        return R2, Z2

    def build_d_sigma(self, sigma_au, L0_only=True):
        """Exact Gauss-Laguerre matrix elements of d_sigma(r) = 1/(8 pi sigma^3) exp(-r/sigma)."""
        Dmat = np.zeros((self.n_spatial, self.n_spatial), dtype=complex)
        x_gl, w_gl = self.x_gl, self.w_gl
        beta = 2.0 / self.alpha + 1.0 / sigma_au
        x_y = (2.0 / self.alpha) * (x_gl / beta)
        jac = (x_gl**2 / (beta**3)) * w_gl / (8.0 * np.pi * sigma_au**3)
        Ls = [0] if L0_only else list(self.N_per_L.keys())
        for L in Ls:
            if L not in self.N_per_L:
                continue
            NL = self.N_per_L[L]
            U_y = np.zeros((NL, len(x_gl)))
            for N in range(NL):
                pref = np.exp(np.log(2.0) - 1.5*np.log(self.alpha)
                              + 0.5*(gammaln(N+1) - np.log(N+L+1) - gammaln(N+2*L+2)))
                U_y[N] = pref * (x_y**L) * eval_genlaguerre(N, 2*L + 1, x_y)
            Ut_y = self.C_L[L].T @ U_y
            M_L = (Ut_y * jac) @ Ut_y.T
            M_L = 0.5 * (M_L + M_L.T)
            for M in range(-L, L + 1):
                sl = self.LM_slice[(L, M)]
                Dmat[sl, sl] = M_L
        return Dmat


def build_H0_smooth(sp, ho, params=PARAMS):
    m_e = params["m_e"]
    ns = sp.n_spatial
    H = np.zeros((ns, 6, ns, 6), dtype=complex)
    idx_s = np.arange(ns)
    H[idx_s, :, idx_s, :] += ho["H_so"][None, :, :]
    for i in range(6):
        H[:, i, :, i] += sp.V_pot
    p2_tot = sp.pp_cart[0][0] + sp.pp_cart[1][1] + sp.pp_cart[2][2]
    for i in range(6):
        H[:, i, :, i] += (0.5 / m_e) * p2_tot
    for a in range(3):
        for b in range(3):
            H += np.einsum("st,ij->sitj", sp.pp_cart[a][b], ho["W"][a][b])
    H = H.reshape(ns * 6, ns * 6)
    return 0.5 * (H + H.T.conj())


def get_F_projector(sp, ho, F_max):
    """Exact orthonormal projector onto F = |L + J| <= F_max (Schweiner 2017a Eq. 30)."""
    I6, S6 = ho["I6"], ho["S6"]
    Jx, Jy, Jz = I6[0] + S6[0], I6[1] + S6[1], I6[2] + S6[2]
    J2 = Jx@Jx + Jy@Jy + Jz@Jz
    ns = sp.n_spatial
    Q_blocks = []
    for L in sp.L_list:
        if L not in sp.N_per_L:
            continue
        NL = sp.N_per_L[L]
        dim_m = 2*L + 1
        Lx = np.zeros((dim_m, dim_m), dtype=complex)
        Ly = np.zeros((dim_m, dim_m), dtype=complex)
        Lz = np.zeros((dim_m, dim_m), dtype=complex)
        Ms = list(range(-L, L + 1))
        for im, M in enumerate(Ms):
            Lz[im, im] = M
            if M + 1 <= L:
                val = np.sqrt(L*(L+1) - M*(M+1))
                Lx[im+1, im] = 0.5 * val
                Ly[im+1, im] = -0.5j * val
            if M - 1 >= -L:
                val = np.sqrt(L*(L+1) - M*(M-1))
                Lx[im-1, im] = 0.5 * val
                Ly[im-1, im] = +0.5j * val
        F2_ang = (L*(L+1)*np.eye(dim_m*6) + np.kron(np.eye(dim_m), J2)
                  + 2*(np.kron(Lx, Jx) + np.kron(Ly, Jy) + np.kron(Lz, Jz)))
        ev, vec = np.linalg.eigh(0.5*(F2_ang + F2_ang.T.conj()))
        Fv = -0.5 + np.sqrt(0.25 + np.maximum(ev, 0.0))
        keep = np.where(Fv <= F_max + 0.05)[0]
        if len(keep) == 0:
            continue
        vec_k = vec[:, keep]
        Q_L = np.zeros((ns * 6, NL * len(keep)), dtype=complex)
        for im, M in enumerate(Ms):
            sl = sp.LM_slice[(L, M)]
            for r_i in range(NL):
                s_idx = sl.start + r_i
                for h_i in range(6):
                    Q_L[s_idx*6 + h_i, r_i*len(keep):(r_i+1)*len(keep)] = vec_k[im*6 + h_i, :]
        Q_blocks.append(Q_L)
    return np.hstack(Q_blocks)


def diag_c4z_blocks(H, sector_ids, k_per_sector=None):
    dim = H.shape[0]
    all_ev, all_vec, all_sec = [], [], []
    for sec in range(4):
        idx = np.where(sector_ids == sec)[0]
        if len(idx) == 0:
            continue
        Hb = H[np.ix_(idx, idx)]
        Hb = 0.5 * (Hb + Hb.T.conj())
        if k_per_sector is None or k_per_sector >= len(idx):
            ev, vec = eigh(Hb)
        else:
            ev, vec = eigh(Hb, subset_by_index=[0, k_per_sector - 1], driver="evr")
        full_vec = np.zeros((dim, len(ev)), dtype=complex)
        full_vec[idx, :] = vec
        all_ev.append(ev)
        all_vec.append(full_vec)
        all_sec.append(np.full(len(ev), sec, dtype=int))
    ev_tot = np.concatenate(all_ev)
    vec_tot = np.hstack(all_vec)
    sec_tot = np.concatenate(all_sec)
    order = np.argsort(ev_tot)
    return ev_tot[order], vec_tot[:, order], sec_tot[order]


def compute_dos_mass(H_disp_fn, n_deg, n_theta=24, n_phi=48):
    mu_pts, w_mu = leggauss(n_theta)
    phi_pts = np.linspace(0, 2*np.pi, n_phi, endpoint=False)
    w_phi = 2*np.pi / n_phi
    m32_sum, lam_sum = 0.0, 0.0
    lmin, lmax = np.inf, -np.inf
    for mu, wm in zip(mu_pts, w_mu):
        st = np.sqrt(max(0.0, 1.0 - mu*mu))
        for phi in phi_pts:
            d = np.array([st*np.cos(phi), st*np.sin(phi), mu])
            lams = np.linalg.eigvalsh(H_disp_fn(d))
            lmin = min(lmin, lams[0]); lmax = max(lmax, lams[-1])
            lam_sum += wm * w_phi * np.mean(lams)
            ms = HBAR2_2M0_1E14 / lams
            m32_sum += wm * w_phi * np.mean(ms**1.5)
    D1 = lam_sum / (4.0 * np.pi)
    return D1, HBAR2_2M0_1E14 / D1, (m32_sum / (4.0 * np.pi))**(2.0 / 3.0), HBAR2_2M0_1E14 / lmax, HBAR2_2M0_1E14 / lmin


def cubic_triplet_masses(D1, D3, D5):
    """Exact DOS and high-symmetry directional branch masses from cubic invariants (D1, D3, D5)."""
    def Hd(d):
        kx, ky, kz = d
        return np.array([
            [D1 + D3*(3*kx*kx - 1), D5*kx*ky, D5*kx*kz],
            [D5*kx*ky, D1 + D3*(3*ky*ky - 1), D5*ky*kz],
            [D5*kx*kz, D5*ky*kz, D1 + D3*(3*kz*kz - 1)],
        ], dtype=float)
    _, M_avg, M_dos, M_min, M_max = compute_dos_mass(Hd, 3)
    return {
        "M_avg": M_avg, "M_dos": M_dos, "M_min": M_min, "M_max": M_max,
        "M001_G5": HBAR2_2M0_1E14 / (D1 - D3),
        "M001_G4": HBAR2_2M0_1E14 / (D1 + 2*D3),
        "M110_G1": HBAR2_2M0_1E14 / (D1 - D3),
        "M110_G4": HBAR2_2M0_1E14 / (D1 + 0.5*D3 + 0.5*D5),
        "M110_G3": HBAR2_2M0_1E14 / (D1 + 0.5*D3 - 0.5*D5),
        "M111_G3": HBAR2_2M0_1E14 / (D1 - D5/3.0),
        "M111_G1": HBAR2_2M0_1E14 / (D1 + 2.0*D5/3.0),
    }


def hydrogen_RnS(n, r_au, a_au):
    rho = 2.0 * r_au / (n * a_au)
    return (2.0 / (n**2.5 * a_au**1.5)) * np.exp(-0.5 * rho) * eval_genlaguerre(n - 1, 1, rho)


def ssn_S11_analytic(Q_nm, a_fin_nm, a_int_nm, kappa=0.5):
    beta = a_int_nm / a_fin_nm
    q_eff = 2.0 * kappa * Q_nm
    return (128.0 * (beta**1.5) * (1.0 + beta)) / ((4.0 * (1.0 + beta)**2 + (a_fin_nm * beta * q_eff)**2)**2)


def ssn_Snn_numeric(n_fin, n_int, Q_nm, a_fin_nm, a_int_nm, kappa=0.5):
    a1, a2, Q_au = a_fin_nm / BOHR_NM, a_int_nm / BOHR_NM, Q_nm * BOHR_NM
    lam = 1.0 / (n_fin * a1) + 1.0 / (n_int * a2)
    x, w = laggauss(60)
    r = x / lam
    R1 = hydrogen_RnS(n_fin, r, a1) * np.exp(r / (n_fin * a1))
    R2 = hydrogen_RnS(n_int, r, a2) * np.exp(r / (n_int * a2))
    return float(np.sum((r**2 / lam) * w * R1 * R2 * spherical_jn(0, kappa * Q_au * r)))


def build_full_L_overlap_ket(sp, a_int_nm, n_int, K_nm, d_hat, kappa):
    a_au, K_au = a_int_nm / BOHR_NM, K_nm * BOHR_NM
    theta = np.arccos(np.clip(d_hat[2], -1.0, 1.0))
    phi = np.arctan2(d_hat[1], d_hat[0])
    nq = sp.n_max + 24
    x_q, w_q = laggauss(nq)
    beta = 1.0 / sp.alpha + 1.0 / (n_int * a_au)
    r_q = x_q / beta
    x_cs = (2.0 / sp.alpha) * r_q
    R_poly = hydrogen_RnS(n_int, r_q, a_au) * np.exp(r_q / (n_int * a_au))
    rad_by_L = {}
    for L, NL in sp.N_per_L.items():
        U_raw = np.zeros((NL, nq))
        for N in range(NL):
            pref = np.exp(np.log(2.0) - 1.5*np.log(sp.alpha)
                          + 0.5*(gammaln(N+1) - np.log(N+L+1) - gammaln(N+2*L+2)))
            U_raw[N] = pref * (x_cs**L) * eval_genlaguerre(N, 2*L + 1, x_cs)
        Ut = sp.C_L[L].T @ U_raw
        rad_by_L[L] = Ut @ ((r_q**2 / beta) * w_q * R_poly * spherical_jn(L, kappa * K_au * r_q))
    vec = np.zeros(sp.n_spatial, dtype=complex)
    s4pi = np.sqrt(4.0 * np.pi)
    for (L, M) in sp.LM_list:
        sl = sp.LM_slice[(L, M)]
        vec[sl] = s4pi * ((1j)**L) * np.conj(sph_harm_y(L, M, theta, phi)) * rad_by_L[L]
    return vec


def eval_pt_dispersion(Em_au, V_deg, ev_od, vec_od, p_od_ev, ho, a_cm, g_cm, m_e, ns_od):
    """Exact 2nd-order degenerate PT dispersion tensor using complete odd-parity spectrum."""
    deg = V_deg.shape[-1]
    Vu, Vd = V_deg[:, :, 0, :], V_deg[:, :, 1, :]
    Id6 = ho["Id6"]
    H1u, H1d = [], []
    for b in range(3):
        ru = np.zeros((ns_od, 6, deg), dtype=complex)
        rd = np.zeros((ns_od, 6, deg), dtype=complex)
        for a in range(3):
            M_ab = (a_cm / m_e if a == b else 0.0)*Id6 - 2.0*g_cm*ho["W"][a][b]
            ru += np.einsum("ot,tim->oim", p_od_ev[a], np.einsum("ij,sjm->sim", M_ab, Vu))
            rd += np.einsum("ot,tim->oim", p_od_ev[a], np.einsum("ij,sjm->sim", M_ab, Vd))
        H1u.append(vec_od.T.conj() @ ru.reshape(ns_od*6, deg))
        H1d.append(vec_od.T.conj() @ rd.reshape(ns_od*6, deg))
    denom = Em_au - ev_od
    T_bc = [[None]*3 for _ in range(3)]
    for b in range(3):
        for c in range(3):
            M2_bc = (a_cm**2 / (2.0*m_e) if b == c else 0.0)*Id6 + (g_cm**2)*ho["W"][b][c]
            H2_bc = (np.einsum("sin,ij,sjm->nm", Vu.conj(), M2_bc, Vu)
                   + np.einsum("sin,ij,sjm->nm", Vd.conj(), M2_bc, Vd))
            H1_bc = (H1u[b].T.conj() / denom[None, :]) @ H1u[c] + (H1d[b].T.conj() / denom[None, :]) @ H1d[c]
            T_bc[b][c] = (H2_bc + H1_bc) * AU_TO_1E14

    def H_disp(d):
        M = sum(d[b]*d[c]*T_bc[b][c] for b in range(3) for c in range(3))
        return 0.5 * (M + M.T.conj())

    dirs = {}
    for dn, dv in [("[001]", [0,0,1]), ("[110]", [1,1,0]), ("[111]", [1,1,1])]:
        d = np.array(dv, dtype=float); d /= np.linalg.norm(d)
        lams = np.sort(np.linalg.eigvalsh(H_disp(d)))
        dirs[dn] = {"lam": lams, "M": HBAR2_2M0_1E14 / lams}

    D1, M_avg, M_dos, M_min, M_max = compute_dos_mass(H_disp, deg)
    st = {"deg": deg, "D1": D1, "M_avg": M_avg, "M_dos": M_dos, "M_min": M_min, "M_max": M_max, "dirs": dirs}
    if deg == 3:
        l0 = dirs["[001]"]["lam"]
        ld, ls = (0.5*(l0[0]+l0[1]), l0[2]) if abs(l0[0]-l0[1]) < abs(l0[1]-l0[2]) else (0.5*(l0[1]+l0[2]), l0[0])
        D3 = float((ls - ld) / 3.0)
        l3 = dirs["[111]"]["lam"]
        l3d, l3s = (0.5*(l3[0]+l3[1]), l3[2]) if abs(l3[0]-l3[1]) < abs(l3[1]-l3[2]) else (0.5*(l3[1]+l3[2]), l3[0])
        D5 = float(l3s - l3d)
        pred110 = np.sort([D1 - D3, D1 + 0.5*D3 - 0.5*D5, D1 + 0.5*D3 + 0.5*D5])
        err110 = float(np.max(np.abs(pred110 - dirs["[110]"]["lam"])))
        assert err110 < 1e-11, f"Cubic invariant mismatch: {err110}"
        st.update({"D3": D3, "D5": D5, "err110": err110})
        st.update(cubic_triplet_masses(D1, D3, D5))
    elif deg == 5:
        l0, l3 = dirs["[001]"]["lam"], dirs["[111]"]["lam"]
        d2, d3 = float(0.5*(l0[4] - l0[0])), float(0.5*(l3[4] - l3[0]))
        rad110 = 0.5 * np.sqrt(d2**2 + 3.0 * d3**2)
        err110 = max(abs((D1 - rad110) - dirs["[110]"]["lam"][0]),
                     abs((D1 + rad110) - dirs["[110]"]["lam"][4]))
        assert err110 < 1e-11, f"Luttinger-5 theorem mismatch: {err110}"
        st.update({"d2": d2, "d3": d3, "err110": err110})
    return st


def calibrate_v0_j0_c4z(H0_12, D_Id12, D_Ps12, sec12, Eg, V0_init, J0_init, tol=1e-6):
    """Exact Newton calibration of (V0, J0) to 1S_y(G2+)=2.02006 & 1S_y(G5+)=2.03206 eV
    inside C4z sector 0 alone (both states have J_tz mod 4 == 0, cutting cost ~8x)."""
    idx0 = np.where(sec12 == 0)[0]
    h0 = H0_12[np.ix_(idx0, idx0)]
    d_id = D_Id12[np.ix_(idx0, idx0)]
    d_ps = D_Ps12[np.ix_(idx0, idx0)]
    V0_eV, J0_eV = float(V0_init), float(J0_init)
    for _ in range(8):
        Hb = h0 - (V0_eV/HARTREE_EV)*d_id + (J0_eV/HARTREE_EV)*d_ps
        ev, vec = eigh(0.5*(Hb + Hb.T.conj()), subset_by_index=[0, 1], driver="evr")
        E0, E1 = Eg + ev[0]*HARTREE_EV, Eg + ev[1]*HARTREE_EV
        f = np.array([E0 - 2.02006, E1 - 2.03206])
        if np.max(np.abs(f)) < tol:
            break
        Jac = np.array([
            [-float(np.real(vec[:,0].conj() @ d_id @ vec[:,0])), +float(np.real(vec[:,0].conj() @ d_ps @ vec[:,0]))],
            [-float(np.real(vec[:,1].conj() @ d_id @ vec[:,1])), +float(np.real(vec[:,1].conj() @ d_ps @ vec[:,1]))],
        ])
        step = np.linalg.solve(Jac, -f)
        V0_eV += step[0]; J0_eV += step[1]
    return V0_eV, J0_eV


def solve_lowk_suite(n_max=16, L_max=6, alpha_au=16.0, potential="Haken",
                     sigmas=(0.50,), ts_V0s=(), check_c4z=False, check_smooth_kramers=False):
    """Build spatial basis ONCE for a potential, then solve Method B (multiple sigmas) and TS-B."""
    ho = build_hole_operators(PARAMS)
    sp = SpatialBasis(n_max=n_max, L_list=tuple(range(L_max + 1)), alpha_au=alpha_au,
                      params=PARAMS, potential=potential)
    H0_s = build_H0_smooth(sp, ho, PARAMS)
    Eg = PARAMS["Eg_2017b"]
    m_e, g1 = PARAMS["m_e"], PARAMS["gamma1"]
    a_cm = m_e / (m_e + 1.0/g1)
    g_cm = 1.0 - a_cm

    ev_sp = np.array([i for (L, M) in sp.LM_list if L % 2 == 0
                      for i in range(sp.LM_slice[(L, M)].start, sp.LM_slice[(L, M)].stop)])
    od_sp = np.array([i for (L, M) in sp.LM_list if L % 2 == 1
                      for i in range(sp.LM_slice[(L, M)].start, sp.LM_slice[(L, M)].stop)])
    ns_ev, ns_od = len(ev_sp), len(od_sp)
    H0_c = H0_s.reshape(sp.n_spatial, 6, sp.n_spatial, 6)
    H0_ev6 = H0_c[np.ix_(ev_sp, range(6), ev_sp, range(6))].reshape(ns_ev*6, ns_ev*6)
    H0_od6 = H0_c[np.ix_(od_sp, range(6), od_sp, range(6))].reshape(ns_od*6, ns_od*6)
    p_od_ev = [sp.p_cart[a][np.ix_(od_sp, ev_sp)] for a in range(3)]

    sec_ev6 = (np.rint(sp.M_arr[ev_sp, None] + HOLE_JZ[None, :] - 0.5).astype(int) % 4).ravel()
    sec_od6 = (np.rint(sp.M_arr[od_sp, None] + HOLE_JZ[None, :] - 0.5).astype(int) % 4).ravel()
    sec_ev12 = (np.rint(sp.M_arr[ev_sp, None, None] + HOLE_JZ[None, :, None] + SE_Z[None, None, :]).astype(int) % 4).ravel()
    H0_ev12 = np.kron(H0_ev6, np.eye(2, dtype=complex))

    ev_od, vec_od, _ = diag_c4z_blocks(H0_od6, sec_od6, k_per_sector=None)
    R1_ev = sp.build_r_operator()[np.ix_(ev_sp, ev_sp)]
    sl0_ev = np.where(np.isin(ev_sp, np.arange(sp.LM_slice[(0,0)].start, sp.LM_slice[(0,0)].stop)))[0]
    U0 = sp.U0_tilde[0] / np.sqrt(4.0 * np.pi)

    out = {"E_2Py": Eg + ev_od[0]*HARTREE_EV, "MB": {}, "TSB": {}, "smooth_1Sy": None}

    if check_smooth_kramers:
        ev_sm, vec_sm, _ = diag_c4z_blocks(H0_ev6, sec_ev6, k_per_sector=10)
        V4 = np.zeros((ns_ev, 6, 2, 4), dtype=complex)
        for m in range(2):
            V4[:, :, 0, 2*m] = vec_sm[:, m].reshape(ns_ev, 6)
            V4[:, :, 1, 2*m+1] = vec_sm[:, m].reshape(ns_ev, 6)
        psi0_4 = np.einsum("k,kam->am", U0, V4[sl0_ev].reshape(len(sl0_ev), 12, 4))
        _, C4 = np.linalg.eigh(0.5*(psi0_4.T.conj()@ho["P_singlet12"]@psi0_4 + (psi0_4.T.conj()@ho["P_singlet12"]@psi0_4).T.conj()))
        V_g5 = (V4.reshape(ns_ev*12, 4) @ C4[:, 1:4]).reshape(ns_ev, 6, 2, 3)
        st_sm = eval_pt_dispersion(float(ev_sm[0]), V_g5, ev_od, vec_od, p_od_ev, ho, a_cm, g_cm, m_e, ns_od)
        assert abs(st_sm["D3"]) < 1e-12 and abs(st_sm["D5"]) < 1e-12, f"Kramers violation: {st_sm['D3']}, {st_sm['D5']}"
        out["smooth_1Sy"] = st_sm

    names = ["1S_y_para(G2+)", "1S_y_ortho(G5+)", "1S_g_dark(G3/4+)",
             "2S_y_ortho(G5+)", "2S_y_para(G2+)", "1S_g_ortho(G5+)"]

    for sigma_frac in sigmas:
        D_ev = sp.build_d_sigma(sigma_frac * A_AU, L0_only=True)[np.ix_(ev_sp, ev_sp)]
        D_Id12 = np.kron(D_ev, ho["Id12"]) * V_UC_AU
        D_Ps12 = np.kron(D_ev, ho["P_singlet12"]) * V_UC_AU
        if check_c4z and sigma_frac == 0.50:
            leak_ev = max(np.max(np.abs((H0_ev12 - D_Id12 + D_Ps12)[np.ix_(sec_ev12==a, sec_ev12==b)]))
                          for a in range(4) for b in range(4) if a != b)
            leak_od = max(np.max(np.abs(H0_od6[np.ix_(sec_od6==a, sec_od6==b)]))
                          for a in range(4) for b in range(4) if a != b)
            assert leak_ev < 1e-13 and leak_od < 1e-13, f"C4z leakage: {leak_ev}, {leak_od}"

        V0_init = (0.85 if sigma_frac < 0.35 else (1.75 if sigma_frac < 0.75 else 4.85)) + (0.35 if potential == "PB" else 0.0)
        J0_init = 1.65 if sigma_frac < 0.35 else (3.06 if sigma_frac < 0.75 else 8.05)
        V0_eV, J0_eV = calibrate_v0_j0_c4z(H0_ev12, D_Id12, D_Ps12, sec_ev12, Eg, V0_init, J0_init)
        H_ev = H0_ev12 - (V0_eV/HARTREE_EV)*D_Id12 + (J0_eV/HARTREE_EV)*D_Ps12
        ev_e, vec_e, _ = diag_c4z_blocks(H_ev, sec_ev12, k_per_sector=8)
        E_e = Eg + ev_e * HARTREE_EV

        groups, i = [], 0
        while len(groups) < 6 and i < len(E_e):
            j = i + 1
            while j < len(E_e) and abs(E_e[j] - E_e[i]) < 1e-4:
                j += 1
            groups.append((i, j)); i = j

        states = {}
        for (i0, i1), name in zip(groups, names):
            deg = i1 - i0
            Em_au = float(np.mean(ev_e[i0:i1]))
            V_sh = vec_e[:, i0:i1].reshape(ns_ev, 6, 2, deg)
            Vu, Vd = V_sh[:, :, 0, :], V_sh[:, :, 1, :]
            gp = float(np.real(np.sum(Vu.conj()*np.einsum("ij,sjm->sim", ho["P_green"], Vu))
                             + np.sum(Vd.conj()*np.einsum("ij,sjm->sim", ho["P_green"], Vd)))) / deg
            r_nm = float(np.real(np.sum(Vu.conj()*np.einsum("st,tim->sim", R1_ev, Vu))
                               + np.sum(Vd.conj()*np.einsum("st,tim->sim", R1_ev, Vd)))) / deg * BOHR_NM
            st = eval_pt_dispersion(Em_au, V_sh, ev_od, vec_od, p_od_ev, ho, a_cm, g_cm, m_e, ns_od)
            st.update({"E_eV": Eg + Em_au*HARTREE_EV, "gp_pct": 100.0*gp, "r_nm": r_nm})
            states[name] = st
        out["MB"][sigma_frac] = {"V0_eV": V0_eV, "J0_eV": J0_eV, "states": states}

    if ts_V0s:
        ev1_e, vec1_e, _ = diag_c4z_blocks(H0_ev6, sec_ev6, k_per_sector=25)
        mask_e = ev1_e < -1e-4
        ev_b, V_b = ev1_e[mask_e], vec1_e[:, mask_e]
        nb = len(ev_b)
        V1_rs = V_b.reshape(ns_ev, 6, nb)
        psi0 = np.einsum("k,kin->in", U0, V1_rs[sl0_ev, :, :])
        P0 = np.zeros((12, nb*2), dtype=complex)
        for n in range(nb):
            for se in range(2):
                P0[se::2, n*2 + se] = psi0[:, n]
        for V0_ts in ts_V0s:
            O12 = (-(V0_ts/HARTREE_EV)*ho["Id12"] + (PARAMS["J0"]/HARTREE_EV)*ho["P_singlet12"]) * V_UC_AU
            H2 = np.diag(np.repeat(ev_b, 2)).astype(complex) + P0.T.conj() @ O12 @ P0
            ev2, C2 = np.linalg.eigh(0.5*(H2 + H2.T.conj()))
            states = {}
            for (i0, i1), name in zip([(0,1),(1,4),(4,9),(9,12),(12,13),(13,16)], names):
                deg = i1 - i0
                Em_au = float(np.mean(ev2[i0:i1]))
                V_sh = np.zeros((ns_ev, 6, 2, deg), dtype=complex)
                for m in range(deg):
                    V_sh[:, :, :, m] = np.einsum("sin,ne->sie", V1_rs, C2[:, i0+m].reshape(nb, 2))
                Vu, Vd = V_sh[:, :, 0, :], V_sh[:, :, 1, :]
                gp = float(np.real(np.sum(Vu.conj()*np.einsum("ij,sjm->sim", ho["P_green"], Vu))
                                 + np.sum(Vd.conj()*np.einsum("ij,sjm->sim", ho["P_green"], Vd)))) / deg
                st = eval_pt_dispersion(Em_au, V_sh, ev_od, vec_od, p_od_ev, ho, a_cm, g_cm, m_e, ns_od)
                st.update({"E_eV": Eg + Em_au*HARTREE_EV, "gp_pct": 100.0*gp})
                states[name] = st
            out["TSB"][V0_ts] = {"nb": nb, "states": states}

    return out


# ==============================================================================
# DYNAMIC TWO-LO-PHONON FROHLICH EXCITON-POLARON ENGINE (SECTION 7)
# ==============================================================================
def build_rho_dir_fast(sp, q_grid, d_hat, a_val, g_val, rad_tens_cache=None):
    """Exact Rayleigh-expansion spatial matrices of exp(i g q d_hat.r) - exp(-i a q d_hat.r)."""
    L_max = max(sp.L_list)
    ell_max = 2 * L_max
    n_q = len(q_grid)
    Ls = sorted(sp.N_per_L.keys())
    if rad_tens_cache is None:
        r_gl = 0.5 * sp.alpha * sp.x_gl
        jac_r2 = (0.5 * sp.alpha)**3 * (sp.x_gl**2) * sp.w_gl
        f_ell = np.zeros((ell_max + 1, n_q, len(r_gl)))
        qr_g = q_grid[:, None] * (g_val * r_gl[None, :])
        qr_a = q_grid[:, None] * (a_val * r_gl[None, :])
        for ell in range(ell_max + 1):
            f_ell[ell] = spherical_jn(ell, qr_g) - ((-1)**ell) * spherical_jn(ell, qr_a)
        rad_tens = {}
        for L1 in Ls:
            U1w = sp.U_tilde[L1] * jac_r2[None, :]
            for L2 in Ls:
                if L2 < L1:
                    continue
                U2 = sp.U_tilde[L2]
                for ell in range(abs(L1 - L2), L1 + L2 + 1, 2):
                    R = np.einsum("ik,qk,jk->qij", U1w, f_ell[ell], U2, optimize=True)
                    rad_tens[(L1, L2, ell)] = R
                    if L1 != L2:
                        rad_tens[(L2, L1, ell)] = np.swapaxes(R, 1, 2)
    else:
        rad_tens = rad_tens_cache

    d = np.asarray(d_hat, dtype=float); d /= np.linalg.norm(d)
    if abs(d[0]) < 1e-14 and abs(d[1]) < 1e-14 and abs(abs(d[2]) - 1.0) < 1e-14:
        n_u = 2 * L_max + 4
        u_gl, w_u = leggauss(n_u)
        th_gl = np.arccos(u_gl)
        Y_tab = {(L, M): sph_harm_y(L, M, th_gl, np.zeros_like(th_gl)) * np.sqrt(2.0 * np.pi)
                 for L in sp.N_per_L for M in range(-L, L + 1)}
        P_tab = np.zeros((ell_max + 1, n_u))
        for ell in range(ell_max + 1):
            c = np.zeros(ell + 1); c[ell] = 1.0
            P_tab[ell] = legval(d[2] * u_gl, c)
        idx_by_M = {}
        for (L, M) in sp.LM_list:
            sl = sp.LM_slice[(L, M)]
            idx_by_M.setdefault(M, []).extend(range(sl.start, sl.stop))
        idx_by_M = {M: np.array(v, dtype=int) for M, v in idx_by_M.items()}
        pos_in_M = {M: {gidx: loc for loc, gidx in enumerate(arr)} for M, arr in idx_by_M.items()}
        rho_by_M = {}
        for M, g_arr in idx_by_M.items():
            nM = len(g_arr)
            mat = np.zeros((n_q, nM, nM), dtype=complex)
            Ls_M = [L for L in Ls if abs(M) <= L]
            for L1 in Ls_M:
                s1 = sp.LM_slice[(L1, M)]
                l1 = pos_in_M[M][s1.start]; sl1 = slice(l1, l1 + sp.N_per_L[L1])
                for L2 in Ls_M:
                    s2 = sp.LM_slice[(L2, M)]
                    l2 = pos_in_M[M][s2.start]; sl2 = slice(l2, l2 + sp.N_per_L[L2])
                    for ell in range(abs(L1 - L2), L1 + L2 + 1, 2):
                        ang = np.sum(w_u * np.conj(Y_tab[(L1, M)]) * P_tab[ell] * Y_tab[(L2, M)])
                        if abs(ang) < 1e-14:
                            continue
                        mat[:, sl1, sl2] += (((1j)**ell) * (2*ell + 1.0) * ang) * rad_tens[(L1, L2, ell)]
            rho_by_M[M] = mat
        return ("M_blocks", idx_by_M, rho_by_M), rad_tens

    n_th, n_ph = 2 * L_max + 2, 4 * L_max + 2
    u_gl, w_u = leggauss(n_th)
    th_gl = np.arccos(u_gl)
    ph_gl = np.linspace(0.0, 2.0*np.pi, n_ph, endpoint=False)
    w_ph = 2.0*np.pi / n_ph
    TH, PH = np.meshgrid(th_gl, ph_gl, indexing="ij")
    W = (w_u[:, None] * np.full((1, n_ph), w_ph)).ravel()
    rhat = np.stack([np.sin(TH)*np.cos(PH), np.sin(TH)*np.sin(PH), np.cos(TH)], axis=-1).reshape(-1, 3)
    u_d = rhat @ d
    Ymat = np.array([sph_harm_y(L, M, TH.ravel(), PH.ravel()) for (L, M) in sp.LM_list])
    P_d = np.zeros((ell_max + 1, len(W)))
    for ell in range(ell_max + 1):
        c = np.zeros(ell + 1); c[ell] = 1.0
        P_d[ell] = legval(u_d, c)
    rho_full = np.zeros((n_q, sp.n_spatial, sp.n_spatial), dtype=complex)
    for ell in range(ell_max + 1):
        A_ell = (Ymat.conj() * (W * P_d[ell])[None, :]) @ Ymat.T
        pref_ell = ((1j)**ell) * (2*ell + 1.0)
        for i1, (L1, M1) in enumerate(sp.LM_list):
            s1 = sp.LM_slice[(L1, M1)]
            for i2, (L2, M2) in enumerate(sp.LM_list):
                if (L1 + L2 + ell) % 2 != 0 or ell < abs(L1 - L2) or ell > L1 + L2:
                    continue
                ang = A_ell[i1, i2]
                if abs(ang) < 1e-14:
                    continue
                rho_full[:, s1, sp.LM_slice[(L2, M2)]] += (pref_ell * ang) * rad_tens[(L1, L2, ell)]
    return ("full", rho_full), rad_tens


def apply_rho_blas(sp, ev_sp, od_sp, rho_rep, V_ev_12, vec_ev_H, vec_od_H):
    """BLAS-accelerated projection of rho(q d_hat)|nu> onto complete even and odd spectra."""
    ns_ev, ns_od = len(ev_sp), len(od_sp)
    deg = V_ev_12.shape[2]
    V_full = np.zeros((sp.n_spatial, 12, deg), dtype=complex)
    V_full[ev_sp] = V_ev_12
    if rho_rep[0] == "M_blocks":
        _, idx_by_M, rho_by_M = rho_rep
        n_q = next(iter(rho_by_M.values())).shape[0]
        W_full = np.zeros((n_q, sp.n_spatial, 12, deg), dtype=complex)
        for M, g_arr in idx_by_M.items():
            nM = len(g_arr)
            Vm = V_full[g_arr].reshape(nM, 12*deg)
            W_full[:, g_arr, :, :] = (rho_by_M[M].reshape(n_q*nM, nM) @ Vm).reshape(n_q, nM, 12, deg)
    else:
        _, rho_full = rho_rep
        n_q = rho_full.shape[0]
        W_full = (rho_full.reshape(n_q*sp.n_spatial, sp.n_spatial) @ V_full.reshape(sp.n_spatial, 12*deg)).reshape(n_q, sp.n_spatial, 12, deg)
    W_ev = W_full[:, ev_sp, :, :].reshape(n_q, ns_ev*12, deg).transpose(1, 0, 2).reshape(ns_ev*12, n_q*deg)
    ov_ev = (vec_ev_H @ W_ev).reshape(vec_ev_H.shape[0], n_q, deg).transpose(1, 0, 2)
    W_od = W_full[:, od_sp, :, :].reshape(n_q, ns_od*6, 2, deg).transpose(1, 0, 2, 3).reshape(ns_od*6, n_q*2*deg)
    ov_od = (vec_od_H @ W_od).reshape(vec_od_H.shape[0], n_q, 2, deg).transpose(1, 0, 2, 3)
    return ov_ev, ov_od


def eval_open_hfp(q_g, dq, m2_q, dE_plus_w, M_vp, eta_au=0.0):
    """Evaluate open real LO-emission channel (dE + w_LO <= 0) via exact IBP Hadamard finite part
    (eta=0+) or regularized complex-contour quadrature (eta > 0)."""
    q_star = np.sqrt(-2.0 * M_vp * dE_plus_w)
    cs = CubicSpline(q_g, m2_q)
    m2_star = float(cs(q_star)) if q_star < q_g[-1] else 0.0
    gam = 2.0 * np.pi * (M_vp / q_star) * max(m2_star, 0.0) if q_star > 1e-10 else 0.0
    if eta_au > 0.0:
        q_lo = max(0.0, q_star - 10.0 * np.sqrt(2.0*M_vp*eta_au))
        q_hi = q_star + 10.0 * np.sqrt(2.0*M_vp*eta_au)
        q_cut = min(q_g[-1], max(5.0*q_hi, 1.5))
        e0 = cR = z_h = 0.0
        for a, b in [(0.0, q_lo), (q_lo, q_star), (q_star, q_hi), (q_hi, q_cut)]:
            if b <= a + 1e-14:
                continue
            x, w = leggauss(80)
            q = 0.5*(b-a)*x + 0.5*(b+a); wq = 0.5*(b-a)*w
            m2 = np.maximum(cs(q), 0.0)
            z = (q**2 - q_star**2)/(2.0*M_vp) - 1j*eta_au
            e0 += -np.real(np.sum(wq * m2 / z))
            z_h += np.real(np.sum(wq * m2 / (z**2)))
            cR += -(1.0/(3.0*M_vp**2))*np.real(np.sum(wq * (q**2) * m2 / (z**3)))
        mk = q_g > q_cut
        if np.any(mk):
            z = (q_g[mk]**2 - q_star**2)/(2.0*M_vp) - 1j*eta_au
            e0 += -np.real(np.sum(dq[mk] * m2_q[mk] / z))
            z_h += np.real(np.sum(dq[mk] * m2_q[mk] / (z**2)))
            cR += -(1.0/(3.0*M_vp**2))*np.real(np.sum(dq[mk] * (q_g[mk]**2) * m2_q[mk] / (z**3)))
        return e0, cR, z_h, gam
    D0 = (q_g**2 - q_star**2) / (2.0 * M_vp)
    m2_p, m2_pp = cs(q_g, 1), cs(q_g, 2)
    m2_sp = float(cs(q_star, 1)) if q_star < q_g[-1] else 0.0
    m2_spp = float(cs(q_star, 2)) if q_star < q_g[-1] else 0.0
    E0 = -np.sum(dq * np.where(np.abs(q_g - q_star) > 1e-10, (m2_q - m2_star)/D0, m2_sp*M_vp/q_star))
    n1 = (q_g * m2_p - m2_q) / (2.0 * q_g**2)
    n1_s = (q_star * m2_sp - m2_star) / (2.0 * q_star**2)
    z_h = (4.0 * M_vp**2) * float(np.sum(dq * np.where(np.abs(q_g - q_star) > 1e-10, (n1 - n1_s)/(q_g**2 - q_star**2), 0.0)))
    n2 = (q_g**2 * m2_pp + q_g * m2_p - m2_q) / (4.0 * q_g**2)
    n2_s = (q_star**2 * m2_spp + q_star * m2_sp - m2_star) / (4.0 * q_star**2)
    hfp_u = 0.5 * np.sum(dq * np.where(np.abs(q_g - q_star) > 1e-10, (n2 - n2_s)/(q_g**2 - q_star**2), 0.0))
    cR = -(8.0 * M_vp / 3.0) * hfp_u
    return E0, cR, z_h, gam


def verify_frohlich_free_and_hfp_limits(m_e, m_h, lo_modes):
    """Verify (1) shifted momentum-space 1S exciton recovers exact free-carrier Frohlich RS limit
    dE_free = -sum (a_e+a_h) hw and dM_free = (a_e m_e + a_h m_h)/6 as a_exc -> inf, and
    (2) IBP Hadamard finite-part open-channel curvature matches finite-eta -> 0+ complex contour."""
    M_band = m_e + m_h
    mu_band = m_e * m_h / M_band
    x_q, w_q = leggauss(64); q_g = 0.08*(1.0+x_q)/(1.0-x_q); dq = w_q*0.16/((1.0-x_q)**2)
    x_p, w_p = leggauss(44); u_g, wu_g = leggauss(18)
    Q = q_g[:, None, None]; U = u_g[None, None, :]
    pw_table = []
    for a_nm in (0.84, 3.0, 10.0, 500.0):
        a_au = a_nm / BOHR_NM
        E_b = 1.0 / (2.0 * mu_band * a_au**2)
        p_g = (1.0/a_au) * (1.0+x_p)/(1.0-x_p); dp = w_p * (2.0/a_au) / ((1.0-x_p)**2)
        W_p = (32.0/np.pi) * ((a_au*p_g)**2) * (a_au*dp) / ((1.0 + (a_au*p_g)**2)**4)
        P = p_g[None, :, None]
        W3 = dq[:, None, None] * W_p[None, :, None] * (0.5 * wu_g[None, None, :])
        rat_eh = ((1.0 + (a_au*P)**2) / (1.0 + (a_au**2)*(P**2 + Q**2 + 2.0*P*Q*U)))**2
        dE_t = c_t = c_eh = 0.0
        for _, w_l, ie_l in lo_modes:
            pref = w_l * ie_l / np.pi
            De = E_b + P**2/(2.0*mu_band) + Q**2/(2.0*m_e) + P*Q*U/m_e + w_l
            Dh = E_b + P**2/(2.0*mu_band) + Q**2/(2.0*m_h) - P*Q*U/m_h + w_l
            dE_t += -pref * np.sum(W3 * (1.0/De + 1.0/Dh - 2.0*rat_eh/De))
            c_e  = -pref * (1.0/(3.0*M_band**2)) * np.sum(W3 * (Q**2) / (De**3))
            c_h  = -pref * (1.0/(3.0*M_band**2)) * np.sum(W3 * (Q**2) / (Dh**3))
            c_x  = +2.0 * pref * (1.0/(3.0*M_band**2)) * np.sum(W3 * rat_eh * (Q**2) / (De**3))
            c_t += c_e + c_h + c_x; c_eh += c_x
        pw_table.append((a_nm, E_b*HARTREE_EV*1e3, dE_t*HARTREE_EV*1e3, -2.0*M_band**2*c_t, -2.0*M_band**2*c_eh))

    # Open-channel HFP check vs finite-eta complex contour on benchmark L=1 dipole form factor:
    q_star = 0.15
    M2_fn = lambda q: (q**2) / (1.0 + (q/0.12)**2)**4
    eta_t = 1e-5
    f_re = lambda q: float(np.real((q**2) * M2_fn(q) / (((q**2 - q_star**2)/(2.0*M_band) - 1j*eta_t)**3)))
    r1, _ = quad(f_re, 0.0, q_star, points=[q_star-1e-3, q_star-1e-4], limit=200, epsabs=1e-12, epsrel=1e-10)
    r2, _ = quad(f_re, q_star, 5.0*q_star, points=[q_star+1e-4, q_star+1e-3], limit=200, epsabs=1e-12, epsrel=1e-10)
    r3, _ = quad(f_re, 5.0*q_star, np.inf, limit=200, epsabs=1e-12, epsrel=1e-10)
    c_eta = -(r1 + r2 + r3) / (3.0 * M_band**2)
    x_h, w_h = leggauss(160); q_h = 0.08*(1.0+x_h)/(1.0-x_h); dq_h = w_h*0.16/((1.0-x_h)**2)
    _, c_ibp, z_ibp, _ = eval_open_hfp(q_h, dq_h, M2_fn(q_h), -(q_star**2)/(2.0*M_band), M_band, 0.0)
    fz_re = lambda q: float(np.real(M2_fn(q) / (((q**2 - q_star**2)/(2.0*M_band) - 1j*eta_t)**2)))
    z1, _ = quad(fz_re, 0.0, q_star, points=[q_star-1e-3, q_star-1e-4], limit=200, epsabs=1e-12, epsrel=1e-10)
    z2, _ = quad(fz_re, q_star, 5.0*q_star, points=[q_star+1e-4, q_star+1e-3], limit=200, epsabs=1e-12, epsrel=1e-10)
    z3, _ = quad(fz_re, 5.0*q_star, np.inf, limit=200, epsabs=1e-12, epsrel=1e-10)
    z_eta = z1 + z2 + z3
    hfp_rel_err = abs(c_eta - c_ibp) / abs(c_ibp)
    zhfp_rel_err = abs(z_eta - z_ibp) / abs(z_ibp)
    assert hfp_rel_err < 5e-3, f"HFP mismatch: {c_eta} vs {c_ibp}"
    assert zhfp_rel_err < 6e-3, f"z_HFP mismatch: {z_eta} vs {z_ibp}"
    return pw_table, c_eta, c_ibp, hfp_rel_err, z_eta, z_ibp, zhfp_rel_err


def main():
    t_start = time.time()
    print("=" * 90)
    print("PC-009938 VERIFICATION (REVISED): Cu2O Yellow 2S & Green 1S Translational Masses & Radii")
    print("=" * 90)

    ho = build_hole_operators(PARAMS)
    P_y12 = np.kron(ho["P_yellow"], np.eye(2, dtype=complex))
    P_g12 = np.kron(ho["P_green"], np.eye(2, dtype=complex))
    v_y = {k: np.sqrt(3.0) * (P_y12 @ v) for k, v in ho["singlet_cart"].items()}
    v_g = {k: np.sqrt(1.5) * (P_g12 @ v) for k, v in ho["singlet_cart"].items()}
    m_e, g1 = PARAMS["m_e"], PARAMS["gamma1"]
    a_std = m_e / (m_e + 1.0/g1)
    g_std = 1.0 - a_std
    Id2 = np.eye(2, dtype=complex)
    Id6 = ho["Id6"]
    a_nm = PARAMS["a_lat_nm"]

    # --------------------------------------------------------------------------
    # SECTION 1: OPERATOR IDENTITIES & PUBLISHED BENCHMARKS (SSN, ROMMEL 2021)
    # --------------------------------------------------------------------------
    print("\n[1/7] Operator Identities, X^(2)_0 Proof & Published Benchmarks (Schweiner 2017a/b, SSN 2017, Rommel 2021)")
    err_H0, err_H1, err_H2_001, err_H2_111 = verify_hamiltonian_vs_schweiner2017b(ho, PARAMS)
    # Analytical check of <r^2> and <z^2> on (|N=0,L=0> + |N=0,L=2,M=0>)/sqrt(2), plus 3D quadrature & arXiv:1609.04275 X^(2)_0 check
    sp_z = SpatialBasis(n_max=8, L_list=(0,2), alpha_au=10.0, params=PARAMS, potential="Coulomb")
    R2_z, Z2_z = sp_z.build_r2_and_z2_operators()
    X2_zq, Y2_zq, Z2_zq = build_xyz2_quadrature(sp_z)
    z2_qerr = float(np.max(np.abs(Z2_zq - Z2_z)))
    r2_qerr = float(np.max(np.abs((X2_zq + Y2_zq + Z2_zq) - R2_z)))
    c0 = np.linalg.solve(sp_z.C_L[0].T, np.eye(sp_z.N_per_L[0]))[:, 0]; c0 /= np.linalg.norm(c0)
    c2 = np.linalg.solve(sp_z.C_L[2].T, np.eye(sp_z.N_per_L[2]))[:, 0]; c2 /= np.linalg.norm(c2)
    v_zt = np.zeros(sp_z.n_spatial, dtype=complex)
    v_zt[sp_z.LM_slice[(0,0)]] = c0 / np.sqrt(2); v_zt[sp_z.LM_slice[(2,0)]] = c2 / np.sqrt(2)
    z2_err = abs(float(np.real(v_zt.conj() @ Z2_z @ v_zt)) - (50.0 + (11.0/42.0)*1400.0 + (2.0/(3.0*np.sqrt(5)))*(1500.0/np.sqrt(10))))
    assert z2_err < 1e-11 and z2_qerr < 1e-10 and r2_qerr < 1e-10
    n_x20, err_x20_ang, err_x20_rad, lam_min_02, ratio_max_02 = verify_x2_0_and_variational_bounds()
    print(f"  [PASS] Algebraic match vs arXiv:1711.04482 Supp. Mat. ([001] & [111]): max|dH0|={err_H0:.1e}, max|dH1|={err_H1:.1e}, max|dH2([001])|={err_H2_001:.1e}, max|dH2([111])|={err_H2_111:.1e}; analytic Z^2 err={z2_err:.1e}")
    print(f"  [PASS] arXiv:1609.04275 X^(2)_0 verified ({n_x20} coupled MEs, max err={err_x20_ang:.1e}; radial R3/R1LN2 err={err_x20_rad:.1e}); 3D quad Z^2 err={z2_qerr:.1e}, X^2+Y^2+Z^2-R^2 err={r2_qerr:.1e}")
    print(f"  [PASS] Rayleigh-Ritz ceiling on L in {{0,2}}: min(<z^2>/<r^2>)=(15-2*sqrt(30))/35={lam_min_02:.6f} => max(<x^2>/<z^2>)=2+sqrt(30)/3={ratio_max_02:.4f} < {116.4/29.9:.4f} (arXiv:1704.00548 Eq.48!)")

    for Q in (0.0, 0.5, 1.0, 2.0):
        err = abs(ssn_S11_analytic(Q, 0.81, 1.72, 0.5) - ssn_Snn_numeric(1, 1, Q, 0.81, 1.72, 0.5))
        assert err < 1e-13
    r12 = ssn_Snn_numeric(1, 2, 0.0, 0.81, 1.72) / (2**1.5 * ssn_S11_analytic(0.0, 0.81, 1.72))
    r13 = ssn_Snn_numeric(1, 3, 0.0, 0.81, 1.72) / (3**1.5 * ssn_S11_analytic(0.0, 0.81, 1.72))
    assert 0.08 < r12 < 0.12 and 0.02 < r13 < 0.037
    print(f"  [PASS] SSN Eq.(7) analytic vs quadrature < 1e-13; Eqs.(14-15): 2S/1S={100*r12:.2f}% (<=12%), 3S/1S={100*r13:.2f}% (<=3.7%)")

    # Rommel et al. (2021) PRB 103, 075202 Table II (decoupled yellow-only & green-only 1S)
    U_JM = ho["U_JM"]
    U_g, U_y = U_JM[:, :4], U_JM[:, 4:]
    rommel = {}
    for pot in ("Coulomb", "Haken"):
        sp_r = SpatialBasis(n_max=16, L_list=(0, 2, 4), alpha_au=12.0, params=PARAMS, potential=pot)
        H0_r = build_H0_smooth(sp_r, ho, PARAMS)
        ns_r = sp_r.n_spatial
        sl0 = sp_r.LM_slice[(0, 0)]
        U0 = sp_r.U0_tilde[0] / np.sqrt(4.0 * np.pi)
        for series, U_sub, dE_off in [("yellow", U_y, 0.0), ("green", U_g, PARAMS["Delta"])]:
            dim_j = U_sub.shape[1]
            H_sub = np.einsum("ai,satb,bj->sitj", U_sub.conj(), H0_r.reshape(ns_r, 6, ns_r, 6), U_sub).reshape(ns_r*dim_j, ns_r*dim_j)
            ev1, v1 = eigh(0.5*(H_sub + H_sub.T.conj()), subset_by_index=[0, 19], driver="evr")
            E_bind_0 = -(ev1[0] * HARTREE_EV - dE_off) * 1e3
            mask = (ev1 * HARTREE_EV - dE_off) < -1e-3
            ev_b, V_b = ev1[mask], v1[:, mask]
            nb = len(ev_b)
            V_b_6 = np.einsum("ia,san->sin", U_sub, V_b.reshape(ns_r, dim_j, nb))
            psi0_6 = np.einsum("k,kin->in", U0, V_b_6[sl0, :, :])
            P0_12 = np.zeros((12, nb*2), dtype=complex)
            for n in range(nb):
                for se in range(2):
                    P0_12[se::2, n*2 + se] = psi0_6[:, n]
            Vd_12 = -(PARAMS["V0_Haken"] / HARTREE_EV) * ho["Id12"] * V_UC_AU
            Ex_12 = +(PARAMS["J0"] / HARTREE_EV) * ho["P_singlet12"] * V_UC_AU
            H_vd = np.diag(np.repeat(ev_b, 2)).astype(complex) + P0_12.T.conj() @ Vd_12 @ P0_12
            ev_vd = np.linalg.eigvalsh(0.5*(H_vd + H_vd.T.conj()))
            E_bind_vd = -(ev_vd[0] * HARTREE_EV - dE_off) * 1e3
            H_ex = H_vd + P0_12.T.conj() @ Ex_12 @ P0_12
            ev_ex = np.linalg.eigvalsh(0.5*(H_ex + H_ex.T.conj()))
            dE_ex = (ev_ex[1 if series == "yellow" else 5] - ev_ex[0]) * HARTREE_EV * 1e3
            rommel[(pot, series)] = (E_bind_0, E_bind_vd, dE_ex)
    assert abs(rommel[("Coulomb", "yellow")][0] - 86.1) < 0.2 and abs(rommel[("Haken", "yellow")][2] - 7.02) < 0.1
    assert abs(rommel[("Coulomb", "green")][0] - 105.3) < 0.2 and abs(rommel[("Haken", "green")][2] - 27.07) < 0.4
    print(f"  [PASS] Rommel (2021) Table II: yellow Coul={rommel[('Coulomb','yellow')][0]:.2f} (86.1), +Vd={rommel[('Coulomb','yellow')][1]:.2f} (95.9), "
          f"+Haken+Vd={rommel[('Haken','yellow')][1]:.2f} (112.8), dE_ex={rommel[('Haken','yellow')][2]:.2f} (7.02) meV")
    print(f"                                 green  Coul={rommel[('Coulomb','green')][0]:.2f} (105.3), +Vd={rommel[('Coulomb','green')][1]:.2f} (124.1), "
          f"+Haken+Vd={rommel[('Haken','green')][1]:.2f} (150.5), dE_ex={rommel[('Haken','green')][2]:.2f} (27.07) meV")

    # --------------------------------------------------------------------------
    # SECTION 2: REVIEWER POINT 1 RECONCILIATION & CROSS-MODEL LOW-K MASSES
    # --------------------------------------------------------------------------
    print("\n[2/7] Low-K Cubic Dispersions, Schweiner 2017b Table 2 Reconciliation & Cross-Model Uncertainties")
    t1 = time.time()

    # 2a. Single-stage Method B (Haken sig=0.25a, 0.50a, 1.00a; PB sig=0.50a) + TS-B (V0=0.539, 0.500) + Kramers check
    suite_H = solve_lowk_suite(n_max=16, L_max=6, alpha_au=16.0, potential="Haken",
                               sigmas=(0.25, 0.50, 1.00), ts_V0s=(0.539, 0.500),
                               check_c4z=True, check_smooth_kramers=True)
    suite_PB = solve_lowk_suite(n_max=16, L_max=6, alpha_au=16.0, potential="PB",
                                sigmas=(0.50,), ts_V0s=())

    # 2b. Literal Two-Stage Finite-K (TS-A, n_max=14, L_max=5, alpha=16, E1 < 2.168 eV, nb=46):
    # Reproduces ALL THREE invariants (D1, D3, D5) of Table 2 of arXiv:1711.04482!
    sp14_tsa = SpatialBasis(n_max=14, L_list=(0,1,2,3,4,5), alpha_au=16.0, params=PARAMS, potential="Haken")
    H0_14_tsa = build_H0_smooth(sp14_tsa, ho, PARAMS)
    ns14 = sp14_tsa.n_spatial
    H1_14_6 = []
    for b in range(3):
        mat = np.zeros((ns14*6, ns14*6), dtype=complex)
        for a in range(3):
            M_ab = (a_std/m_e if a == b else 0.0)*Id6 - 2.0*g_std*ho["W"][a][b]
            mat += np.kron(sp14_tsa.p_cart[a], M_ab)
        H1_14_6.append(0.5*(mat + mat.T.conj()))
    sl0_14t = sp14_tsa.LM_slice[(0,0)]
    U0_14t = sp14_tsa.U0_tilde[0] / np.sqrt(4.0*np.pi)
    K_tsa = 0.04; K_tsa_au = K_tsa * BOHR_NM

    sec14_6 = (np.rint(sp14_tsa.M_arr[:, None] + HOLE_JZ[None, :] - 0.5).astype(int) % 4).ravel()

    def solve_tsa_s1(K_val, dvec, k_max=60):
        d = np.array(dvec, dtype=float); d /= np.linalg.norm(d)
        ka = K_val * BOHR_NM
        if K_val == 0.0:
            ev, vec, _ = diag_c4z_blocks(H0_14_tsa, sec14_6, k_per_sector=20)
            return ev[:k_max], vec[:, :k_max]
        H1_d = sum(d[b]*H1_14_6[b] for b in range(3))
        M2_d = (a_std**2/(2.0*m_e))*Id6 + (g_std**2)*sum(d[a]*d[b]*ho["W"][a][b] for a in range(3) for b in range(3))
        Hk = H0_14_tsa + ka*H1_d + (ka**2)*np.kron(np.eye(ns14), M2_d)
        if abs(d[0]) < 1e-12 and abs(d[1]) < 1e-12:
            ev, vec, _ = diag_c4z_blocks(Hk, sec14_6, k_per_sector=20)
            return ev[:k_max], vec[:, :k_max]
        return eigh(0.5*(Hk + Hk.T.conj()), subset_by_index=[0, k_max-1], driver="evr")

    ev1_0, vec1_0 = solve_tsa_s1(0.0, [0,0,1])
    ev1_z, vec1_z = solve_tsa_s1(K_tsa, [0,0,1])
    ev1_2, vec1_2 = solve_tsa_s1(K_tsa, [1,1,0])
    ev1_3, vec1_3 = solve_tsa_s1(K_tsa, [1,1,1])
    E1_0 = PARAMS["Eg_2017b"] + ev1_0 * HARTREE_EV
    nb_tsa = int(np.sum(E1_0 < 2.1680))

    tsa_results = {}
    for V0_tsa in (0.539, 0.500):
        O12 = (-(V0_tsa/HARTREE_EV)*ho["Id12"] + (PARAMS["J0"]/HARTREE_EV)*ho["P_singlet12"]) * V_UC_AU
        def s2(ev1, vec1):
            ev_b, V_b = ev1[:nb_tsa], vec1[:, :nb_tsa]
            V1_rs = V_b.reshape(ns14, 6, nb_tsa)
            psi0 = np.einsum("k,kin->in", U0_14t, V1_rs[sl0_14t, :, :])
            P0 = np.zeros((12, nb_tsa*2), dtype=complex)
            for n in range(nb_tsa):
                for se in range(2):
                    P0[se::2, n*2 + se] = psi0[:, n]
            H2 = np.diag(np.repeat(ev_b, 2)).astype(complex) + P0.T.conj() @ O12 @ P0
            return np.linalg.eigh(0.5*(H2 + H2.T.conj()))
        ev2_0, C2_0 = s2(ev1_0, vec1_0)
        ev2_z, _ = s2(ev1_z, vec1_z)
        ev2_2, _ = s2(ev1_2, vec1_2)
        ev2_3, _ = s2(ev1_3, vec1_3)
        E2_0 = PARAMS["Eg_2017b"] + ev2_0 * HARTREE_EV
        V1_rs0 = vec1_0[:, :nb_tsa].reshape(ns14, 6, nb_tsa)

        grps, ii = [], 0
        while ii < len(E2_0):
            jj = ii + 1
            while jj < len(E2_0) and abs(E2_0[jj] - E2_0[ii]) < 2e-4:
                jj += 1
            grps.append((ii, jj, E2_0[ii])); ii = jj
        st_map = {}
        for (i0, i1, E0) in grps:
            deg = i1 - i0
            if E0 < 2.025: lbl = "1S_y_para(G2+)"
            elif E0 < 2.040: lbl = "1S_y_ortho(G5+)"
            elif E0 < 2.130: lbl = "1S_g_dark(G3/4+)"
            elif 2.135 < E0 < 2.1408 and deg == 3: lbl = "2S_y_ortho(G5+)"
            elif 2.140 < E0 < 2.143 and deg == 1: lbl = "2S_y_para(G2+)"
            elif 2.150 < E0 < 2.158 and deg == 3: lbl = "1S_g_ortho(G5+)"
            else: continue
            dz = (ev2_z[i0:i1] - ev2_0[i0:i1]) / (K_tsa_au**2) * AU_TO_1E14
            d2 = (ev2_2[i0:i1] - ev2_0[i0:i1]) / (K_tsa_au**2) * AU_TO_1E14
            d3 = (ev2_3[i0:i1] - ev2_0[i0:i1]) / (K_tsa_au**2) * AU_TO_1E14
            gp = 0.0
            for m in range(i0, i1):
                Vm = np.einsum("sin,ne->sie", V1_rs0, C2_0[:, m].reshape(nb_tsa, 2)).reshape(ns14, 12)
                gp += float(np.real(np.sum(Vm.conj() * (Vm @ P_g12.T))))
            gp_pct = 100.0 * gp / deg
            if deg == 3:
                D1 = float(np.mean(dz))
                ld, ls = (0.5*(dz[0]+dz[1]), dz[2]) if abs(dz[0]-dz[1]) < abs(dz[1]-dz[2]) else (0.5*(dz[1]+dz[2]), dz[0])
                D3 = float((ls - ld)/3.0)
                l3d, l3s = (0.5*(d3[0]+d3[1]), d3[2]) if abs(d3[0]-d3[1]) < abs(d3[1]-d3[2]) else (0.5*(d3[1]+d3[2]), d3[0])
                D5 = float(l3s - l3d)
                pred110 = np.sort([D1 - D3, D1 + 0.5*D3 - 0.5*D5, D1 + 0.5*D3 + 0.5*D5])
                err110 = float(np.max(np.abs(pred110 - np.sort(d2))))
                cm = cubic_triplet_masses(D1, D3, D5)
                st_map[lbl] = {"E_eV": E0, "gp_pct": gp_pct, "D1": D1, "D3": D3, "D5": D5, "err110": err110, **cm}
            elif deg == 1:
                D1 = float(dz[0])
                st_map[lbl] = {"E_eV": E0, "gp_pct": gp_pct, "D1": D1, "M_avg": HBAR2_2M0_1E14/D1, "M_dos": HBAR2_2M0_1E14/D1}
            else:
                st_map[lbl] = {"E_eV": E0, "gp_pct": gp_pct, "lam001": dz}
        tsa_results[V0_tsa] = st_map

    # Stage-1 smooth Haken 1S_g energy & green fraction (distinguished from Stage-1 2S_y at 2.1439 eV)
    V1_chk = vec1_0[:, :16].reshape(ns14, 6, 16)
    gp_s1 = 100.0 * np.real(np.sum(V1_chk.conj() * np.einsum("ab,sbm->sam", ho["P_green"], V1_chk), axis=(0, 1)))
    idx_s1_1sg = [i for i in range(16) if gp_s1[i] > 50.0]
    E_s1_1sg = float(np.mean(E1_0[idx_s1_1sg]))
    gp_s1_1sg = float(np.mean(gp_s1[idx_s1_1sg]))
    E_s1_2sy = float(np.mean(E1_0[2:4]))

    # Assertions for Point 1 reconciliation:
    tsa_1sy = tsa_results[0.539]["1S_y_ortho(G5+)"]
    tsa_max_err110 = max(tsa_results[V0_t][k]["err110"] for V0_t in (0.539, 0.500)
                         for k in ("1S_y_ortho(G5+)", "2S_y_ortho(G5+)", "1S_g_ortho(G5+)"))
    assert abs(tsa_1sy["D1"] - 1.728) / 1.728 < 0.005, f"TS-A D1 failed: {tsa_1sy['D1']}"
    assert abs(tsa_1sy["D3"] - (-0.156)) / 0.156 < 0.02, f"TS-A D3 failed: {tsa_1sy['D3']}"
    assert abs(tsa_1sy["D5"] - 0.213) / 0.213 < 0.05, f"TS-A D5 failed: {tsa_1sy['D5']}"
    assert tsa_max_err110 < 2e-3, f"TS-A finite-diff [110] residual too large: {tsa_max_err110}"
    assert tsa_results[0.539]["1S_g_dark(G3/4+)"]["lam001"][0] < 0.0, "Expected TS-A negative curvature on 1S_g_dark"

    res_B = suite_H["MB"][0.50]
    s1y = res_B["states"]["1S_y_ortho(G5+)"]
    s2o = res_B["states"]["2S_y_ortho(G5+)"]
    s2p = res_B["states"]["2S_y_para(G2+)"]
    s1g = res_B["states"]["1S_g_ortho(G5+)"]
    sgd = res_B["states"]["1S_g_dark(G3/4+)"]
    assert s2o["E_eV"] < s2p["E_eV"] and s2o["M_dos"] > 2.15 and s1g["M_dos"] < 1.80
    assert s2o["D3"] < -0.20 and s2o["D5"] > 0.15 and s1g["D3"] > +0.30 and s1g["D5"] < -0.50
    assert sgd["M_avg"] > 5.5 and sgd["dirs"]["[111]"]["M"][0] > 20.0

    print(f"  [PASS] Smooth Haken Kramers check (V0=J0=0): 1S_y D1={suite_H['smooth_1Sy']['D1']:.4f}, D3={suite_H['smooth_1Sy']['D3']:+.1e}, D5={suite_H['smooth_1Sy']['D5']:+.1e}")
    print(f"  [PASS] Literal Two-Stage Finite-K (TS-A, V0=0.539, nb={nb_tsa}) reproduces arXiv:1711.04482 Table 2:")
    print(f"         1S_y(G5+): gp={tsa_1sy['gp_pct']:.2f}% (Table 3: 7.22%), D1={tsa_1sy['D1']:.4f} (1.728, {100*(tsa_1sy['D1']-1.728)/1.728:+.2f}%), "
          f"D3={tsa_1sy['D3']:+.4f} (-0.156, {100*(tsa_1sy['D3']+0.156)/(-0.156):+.2f}%), D5={tsa_1sy['D5']:+.4f} (+0.213, {100*(tsa_1sy['D5']-0.213)/0.213:+.2f}%)")
    print(f"         Stage-1 smooth Haken (TS-A): 2S_y={E_s1_2sy:.5f} eV, 1S_g={E_s1_1sg:.5f} eV (gp={gp_s1_1sg:.2f}%); TS-A K=0.04 max [110] O(K^4) err={tsa_max_err110:.2e}")
    print(f"         TS-A pathology on 1S_g_dark: lam_[001]={np.round(tsa_results[0.539]['1S_g_dark(G3/4+)']['lam001'], 4)} (spurious negative curvature!)")
    print(f"  [INFO] Single-stage Method B (Haken, sig=0.50a): 1S_y(G5+) gp={s1y['gp_pct']:.2f}%, D1={s1y['D1']:.4f} ({100*(s1y['D1']-1.728)/1.728:+.2f}%), "
          f"D3={s1y['D3']:+.4f} ({100*(abs(s1y['D3'])-0.156)/0.156:+.1f}% vs Table 2), D5={s1y['D5']:+.4f} ({100*(s1y['D5']-0.213)/0.213:+.1f}% vs Table 2)")

    print(f"\n  Baseline Method B (Haken, sig=0.50a, nmax=16 Lmax=6, V0={res_B['V0_eV']:.4f} eV, J0={res_B['J0_eV']:.4f} eV, 2Py={suite_H['E_2Py']:.5f} eV) [{time.time()-t1:.1f}s]:")
    for name, st in res_B["states"].items():
        inv = f"D3={st['D3']:+.4f}, D5={st['D5']:+.4f}" if "D3" in st else (
              f"d2={st['d2']:.4f}, d3={st['d3']:.4f}" if "d2" in st else "isotropic")
        print(f"    {name:16s} | E={st['E_eV']:.5f} eV | gp={st['gp_pct']:5.2f}% | D1={st['D1']:.4f} | M_avg={st['M_avg']:5.3f} | M_DOS={st['M_dos']:5.3f} [{st['M_min']:.3f}..{st['M_max']:.3f}] | {inv}")
        for dn in ("[001]", "[110]", "[111]"):
            print(f"      {dn}: lam={np.round(st['dirs'][dn]['lam'], 4)} | M(m0)={np.round(st['dirs'][dn]['M'], 3)}")

    # Full 8-model cross-method comparison & uncertainty envelope
    all_models = [
        ("MB Haken sig=0.50a", suite_H["MB"][0.50]["states"]),
        ("MB Haken sig=0.25a", suite_H["MB"][0.25]["states"]),
        ("MB Haken sig=1.00a", suite_H["MB"][1.00]["states"]),
        ("MB PB    sig=0.50a", suite_PB["MB"][0.50]["states"]),
        ("TS-A Haken V0=0.539", tsa_results[0.539]),
        ("TS-A Haken V0=0.500", tsa_results[0.500]),
        ("TS-B Haken V0=0.539", suite_H["TSB"][0.539]["states"]),
        ("TS-B Haken V0=0.500", suite_H["TSB"][0.500]["states"]),
    ]
    print("\n  Cross-Model Systematic Uncertainty Table (all 8 models / CCC schemes):")
    for st_key in ("1S_y_ortho(G5+)", "2S_y_ortho(G5+)", "2S_y_para(G2+)", "1S_g_ortho(G5+)"):
        print(f"    --- {st_key} ---")
        vals = {k: [] for k in ("D1", "D3", "D5", "M_avg", "M_dos", "M001_G5", "M001_G4", "M110_G1", "M110_G4", "M110_G3", "M111_G3", "M111_G1")}
        for mlbl, mdict in all_models:
            s = mdict[st_key]
            for k in vals:
                if k in s:
                    vals[k].append(s[k])
            if "D3" in s:
                assert abs(s["M110_G1"] - s["M001_G5"]) < 1e-12
                print(f"      {mlbl:20s}: E={s['E_eV']:.4f} D1={s['D1']:.4f} D3={s['D3']:+.4f} D5={s['D5']:+.4f} | "
                      f"M_avg={s['M_avg']:.3f} M_DOS={s['M_dos']:.3f} | [001]:G5={s['M001_G5']:.3f},G4={s['M001_G4']:.3f} | "
                      f"[110]:G1={s['M110_G1']:.3f},G4={s['M110_G4']:.3f},G3={s['M110_G3']:.3f} | [111]:G3={s['M111_G3']:.3f},G1={s['M111_G1']:.3f}")
            else:
                print(f"      {mlbl:20s}: E={s['E_eV']:.4f} D1={s['D1']:.4f} | M={s['M_dos']:.3f}")
        if vals["D3"]:
            # Verify hierarchy and anisotropy signs across ALL 8 models!
            if st_key == "2S_y_ortho(G5+)":
                assert all(x < -0.20 for x in vals["D3"]) and all(x > 0.10 for x in vals["D5"])
            if st_key == "1S_g_ortho(G5+)":
                assert all(x > +0.25 for x in vals["D3"]) and all(x < -0.45 for x in vals["D5"])
            print(f"      => FULL RANGE: M_avg=[{min(vals['M_avg']):.3f}, {max(vals['M_avg']):.3f}], "
                  f"M_DOS=[{min(vals['M_dos']):.3f}, {max(vals['M_dos']):.3f}], "
                  f"D3=[{min(vals['D3']):+.4f}, {max(vals['D3']):+.4f}], D5=[{min(vals['D5']):+.4f}, {max(vals['D5']):+.4f}]")
            print(f"         BRANCHES  : [001] G5=[{min(vals['M001_G5']):.3f},{max(vals['M001_G5']):.3f}], G4=[{min(vals['M001_G4']):.3f},{max(vals['M001_G4']):.3f}] | "
                  f"[110] G1=[{min(vals['M110_G1']):.3f},{max(vals['M110_G1']):.3f}], G4=[{min(vals['M110_G4']):.3f},{max(vals['M110_G4']):.3f}], G3=[{min(vals['M110_G3']):.3f},{max(vals['M110_G3']):.3f}] | "
                  f"[111] G3=[{min(vals['M111_G3']):.3f},{max(vals['M111_G3']):.3f}], G1=[{min(vals['M111_G1']):.3f},{max(vals['M111_G1']):.3f}]")
        else:
            print(f"      => FULL RANGE: M=[{min(vals['M_dos']):.3f}, {max(vals['M_dos']):.3f}]")

    # Verify strict mass hierarchy inversion across every single model:
    for mlbl, mdict in all_models:
        assert mdict["2S_y_ortho(G5+)"]["M_dos"] > mdict["1S_g_ortho(G5+)"]["M_dos"], f"Inversion failed on {mlbl}"
    print("    --- 1S_g_dark(G3/4+) [6 positive-definite models; TS-A has spurious negative curvature] ---")
    gd_vals = {k: [] for k in ("D1", "d2", "d3", "M_avg", "M_dos", "M111_max", "M111_min")}
    for mlbl, mdict in all_models:
        if mlbl.startswith("TS-A"):
            continue
        s = mdict["1S_g_dark(G3/4+)"]
        m111_max = float(s["dirs"]["[111]"]["M"][0])
        m111_min = float(s["dirs"]["[111]"]["M"][-1])
        gd_vals["D1"].append(s["D1"]); gd_vals["d2"].append(s["d2"]); gd_vals["d3"].append(s["d3"])
        gd_vals["M_avg"].append(s["M_avg"]); gd_vals["M_dos"].append(s["M_dos"])
        gd_vals["M111_max"].append(m111_max); gd_vals["M111_min"].append(m111_min)
        print(f"      {mlbl:20s}: E={s['E_eV']:.4f} D1={s['D1']:.4f} d2={s['d2']:.4f} d3={s['d3']:.4f} | "
              f"M_avg={s['M_avg']:.3f} M_DOS={s['M_dos']:.3f} | [111]:max={m111_max:.2f},min={m111_min:.2f}")
    print(f"      => FULL RANGE: M_avg=[{min(gd_vals['M_avg']):.3f}, {max(gd_vals['M_avg']):.3f}], "
          f"M_DOS=[{min(gd_vals['M_dos']):.3f}, {max(gd_vals['M_dos']):.3f}], "
          f"[111] max=[{min(gd_vals['M111_max']):.2f}, {max(gd_vals['M111_max']):.2f}]")
    print("  [PASS] Mass hierarchy inversion M_DOS(2S_y, G5+) > M_DOS(1S_g, G5+) and inverted 1S_g cubic anisotropy hold across ALL 8 models!")

    dos_fac_1sg_abs = (s1g["M_dos"] / SSN["M_1Sg"])**1.5
    dos_fac_1sg_rel = (s1g["M_dos"] / s1y["M_dos"])**1.5
    dos_fac_2sy_abs = (s2o["M_dos"] / SSN["M_2Sy"])**1.5
    dos_fac_2sy_rel = (s2o["M_dos"] / s1y["M_dos"])**1.5 / (SSN["M_2Sy"] / SSN["M_1Sy"])**1.5
    dos_1sg_abs_all = [(md["1S_g_ortho(G5+)"]["M_dos"] / SSN["M_1Sg"])**1.5 for _, md in all_models]
    dos_1sg_rel_all = [(md["1S_g_ortho(G5+)"]["M_dos"] / md["1S_y_ortho(G5+)"]["M_dos"])**1.5 for _, md in all_models]
    dos_2sy_abs_all = [(md["2S_y_ortho(G5+)"]["M_dos"] / SSN["M_2Sy"])**1.5 for _, md in all_models]
    dos_2sy_rel_all = [(md["2S_y_ortho(G5+)"]["M_dos"] / md["1S_y_ortho(G5+)"]["M_dos"])**1.5 / (SSN["M_2Sy"] / SSN["M_1Sy"])**1.5 for _, md in all_models]
    print(f"  SSN M^(3/2) DOS corrections (baseline Method B [8-model range]):")
    print(f"    1S_g abs={dos_fac_1sg_abs:.3f} ({100*(dos_fac_1sg_abs-1):+.1f}%) [{min(dos_1sg_abs_all):.3f}..{max(dos_1sg_abs_all):.3f}], "
          f"rel={dos_fac_1sg_rel:.3f} ({100*(dos_fac_1sg_rel-1):+.1f}%) [{min(dos_1sg_rel_all):.3f}..{max(dos_1sg_rel_all):.3f}]")
    print(f"    2S_y abs={dos_fac_2sy_abs:.3f} ({100*(dos_fac_2sy_abs-1):+.1f}%) [{min(dos_2sy_abs_all):.3f}..{max(dos_2sy_abs_all):.3f}], "
          f"rel={dos_fac_2sy_rel:.3f} ({100*(dos_fac_2sy_rel-1):+.1f}%) [{min(dos_2sy_rel_all):.3f}..{max(dos_2sy_rel_all):.3f}]")

    # --------------------------------------------------------------------------
    # SECTION 3: K=0 ENVELOPE RADII RECONCILIATION (POINT 2) & GREEN'S FUNCTION
    # --------------------------------------------------------------------------
    print("\n[3/7] K=0 Radii Reconciliation (arXiv:1704.00548 Eqs. 40-49), D_4h Quadrupole Proof & Complete Green's Fn")
    t2 = time.time()

    sp_big = SpatialBasis(n_max=50, L_list=(0,), alpha_au=10.0, params=PARAMS, potential="Coulomb")
    T_L0 = (sp_big.Dp_tilde[0] * ((0.5*sp_big.alpha)**3 * sp_big.x_gl**2 * sp_big.w_gl)) @ sp_big.Dp_tilde[0].T
    Rinv_L0 = (sp_big.U_tilde[0] * ((0.5*sp_big.alpha)**2 * sp_big.x_gl * sp_big.w_gl)) @ sp_big.U_tilde[0].T
    U0_big = sp_big.U0_tilde[0] / np.sqrt(4.0 * np.pi)
    conv_phi0 = np.sqrt(np.pi) / (BOHR_NM**1.5)

    def make_int_series(a_int_nm, E1S_eV):
        mu = SSN["eps0"] / (a_int_nm / BOHR_NM)
        Ry = RY_H_EV * BOHR_NM / (a_int_nm * SSN["eps0"])
        H_int = 0.5*(T_L0 / mu) - Rinv_L0 / SSN["eps0"]
        evals_au, evecs = np.linalg.eigh(0.5*(H_int + H_int.T))
        phi0 = U0_big @ evecs
        sgn = np.where(phi0 >= 0, 1.0, -1.0)
        return (E1S_eV + Ry) + evals_au*HARTREE_EV, evecs*sgn[None, :], phi0*sgn

    Eb_all, Vb_all, phi0_b = make_int_series(SSN["a_b"], SSN["E_1Sb"])
    Ev_all, Vv_all, phi0_v = make_int_series(SSN["a_v"], SSN["E_1Sv"])

    def cross_ov(sp_k0, Q_nm, kappa=0.5):
        Q_au = Q_nm * BOHR_NM
        x_q, w_q = laggauss(90)
        beta = 1.0 / sp_k0.alpha + 1.0 / sp_big.alpha
        r_q = x_q / beta
        def eval_Ut(basis):
            NL = basis.N_per_L[0]
            x_cs = (2.0 / basis.alpha) * r_q
            U_raw = np.zeros((NL, len(x_q)))
            for N in range(NL):
                pref = np.exp(np.log(2.0) - 1.5*np.log(basis.alpha)
                              + 0.5*(gammaln(N+1) - np.log(N+1) - gammaln(N+2)))
                U_raw[N] = pref * eval_genlaguerre(N, 1, x_cs)
            return basis.C_L[0].T @ U_raw
        return (eval_Ut(sp_k0) * ((r_q**2 / beta) * w_q * spherical_jn(0, kappa * Q_au * r_q))) @ eval_Ut(sp_big).T

    def match_1S_shape_radius(ratio, Q_val, a_int):
        if ratio >= 1.0 or ratio <= 0.0:
            return np.nan
        x_req = np.sqrt(ratio**(-0.5) - 1.0) / Q_val
        denom = a_int - 2.0 * x_req
        return float(2.0 * x_req * a_int / denom) if denom > 0 else np.inf

    # 3a. Full n_max=18 L=(0,2,4,6) alpha=16 analysis for Method B (converged to 0.001 nm vs nmax=22 a=22)
    #     plus n_max=22 L=(0,2,4,6) alpha=22 for Two-Stage (resolves n=4..6 yellow bound states for Stage 2!)
    sp_k0 = SpatialBasis(n_max=18, L_list=(0, 2, 4, 6), alpha_au=16.0, params=PARAMS, potential="Haken")
    H0_k0 = build_H0_smooth(sp_k0, ho, PARAMS)
    ns_k0 = sp_k0.n_spatial
    sl0_k0 = sp_k0.LM_slice[(0, 0)]
    U0_k0 = sp_k0.U0_tilde[0] / np.sqrt(4.0 * np.pi)
    R1_k0 = sp_k0.build_r_operator()
    R2_k0, Z2_k0 = sp_k0.build_r2_and_z2_operators()
    M_Q_k0 = {Q: cross_ov(sp_k0, Q, 0.5) for Q in (0.0, 0.5, 1.0)}

    def analyze_k0_wavefunctions(sp_obj, R1_op, R2_op, Z2_op, M_Q_d, E_arr, vec12, tag, print_detail=False):
        ns_o = sp_obj.n_spatial
        sl0_o = sp_obj.LM_slice[(0, 0)]
        U0_o = sp_obj.U0_tilde[0] / np.sqrt(4.0 * np.pi)
        out_m = {}
        for (i0, i1, name) in [(1,4,"1S_y_ortho"), (4,9,"1S_g_dark"), (9,12,"2S_y_ortho"), (12,13,"2S_y_para"), (13,16,"1S_g_ortho")]:
            deg = i1 - i0
            V = vec12[:, i0:i1].reshape(ns_o, 12, deg)
            Em = float(np.mean(E_arr[i0:i1]))
            r_tot = float(np.real(np.sum(V.conj() * np.einsum("st,tam->sam", R1_op, V)))) / deg * BOHR_NM
            rms_tot = np.sqrt(float(np.real(np.sum(V.conj() * np.einsum("st,tam->sam", R2_op, V)))) / deg) * BOHR_NM
            Vg = np.einsum("ab,sbm->sam", P_g12, V)
            Vy = V - Vg
            p_g = float(np.real(np.sum(Vg.conj()*Vg))) / deg
            Vg0, Vy0 = Vg[sl0_o, :, :], Vy[sl0_o, :, :]
            p_g0 = float(np.real(np.sum(Vg0.conj()*Vg0))) / deg
            p_y0 = float(np.real(np.sum(Vy0.conj()*Vy0))) / deg
            r_g0 = float(np.real(np.sum(Vg0.conj()*np.einsum("st,tam->sam", sp_obj.R1_rad[0], Vg0)))) / (deg*p_g0) * BOHR_NM if p_g0 > 1e-6 else 0.0
            r_y0 = float(np.real(np.sum(Vy0.conj()*np.einsum("st,tam->sam", sp_obj.R1_rad[0], Vy0)))) / (deg*p_y0) * BOHR_NM if p_y0 > 1e-6 else 0.0
            rec = {"E": Em, "gp": 100*p_g, "r": r_tot, "rms": rms_tot, "p_y0": 100*p_y0, "r_y0": r_y0, "p_g0": 100*p_g0, "r_g0": r_g0}
            if deg == 3:
                psi0 = np.einsum("k,kam->am", U0_o, V[sl0_o, :, :])
                amp_s0 = np.array([ho["singlet_cart"]["xy"].conj() @ psi0[:, m] for m in range(3)])
                f_rel = float(np.sum(np.abs(amp_s0)**2))
                u_xy = amp_s0.conj() / np.linalg.norm(amp_s0)
                v_xy = np.einsum("sam,m->sa", V, u_xy)
                r2_xy = float(np.real(np.sum(v_xy.conj() * (R2_op @ v_xy)))) * (BOHR_NM / a_nm)**2
                z2_xy = float(np.real(np.sum(v_xy.conj() * (Z2_op @ v_xy)))) * (BOHR_NM / a_nm)**2
                x2_xy = 0.5 * (r2_xy - z2_xy)
                c_y = np.einsum("a,kam->km", v_y["xy"].conj(), V[sl0_o, :, :]) @ u_xy
                c_g = np.einsum("a,kam->km", v_g["xy"].conj(), V[sl0_o, :, :]) @ u_xy
                ph = np.angle(U0_o @ (np.sqrt(1/3)*c_y + np.sqrt(2/3)*c_g))
                c_y, c_g = np.real(c_y*np.exp(-1j*ph)), np.real(c_g*np.exp(-1j*ph))
                hw0 = Em + SSN["hw_3m"]
                S_yb = tuple(float(((c_y @ M_Q_d[Q]) @ Vb_all)[0]) for Q in (0.0, 0.5, 1.0))
                S_gv = tuple(float(((c_g @ M_Q_d[Q]) @ Vv_all)[0]) for Q in (0.0, 0.5, 1.0))
                a_sh_g = (match_1S_shape_radius(S_gv[1]/S_gv[0], 0.5, SSN["a_v"]),
                          match_1S_shape_radius(S_gv[2]/S_gv[0], 1.0, SSN["a_v"]))
                tb0 = np.sqrt(1/3)*(phi0_b*conv_phi0)*((c_y @ M_Q_d[0.0]) @ Vb_all)/(Eb_all - hw0)
                tv0 = np.sqrt(2/3)*(phi0_v*conv_phi0)*((c_g @ M_Q_d[0.0]) @ Vv_all)/(Ev_all - hw0)
                rec.update({"f_rel": f_rel, "x2": x2_xy, "z2": z2_xy, "S_yb": S_yb, "S_gv": S_gv, "a_sh_g": a_sh_g,
                            "A3": (float(np.sum(tb0[:3])), float(np.sum(tv0[:3]))),
                            "Afull": (float(np.sum(tb0)), float(np.sum(tv0)))})
            out_m[name] = rec
            if print_detail:
                line = (f"    {name:11s}: E={Em:.5f} | <r>={r_tot:.3f}nm ((2/3)={2/3*r_tot:.3f}), rms={rms_tot:.3f} | "
                        f"y_L0({100*p_y0:4.1f}%):{r_y0:.3f}nm | g_L0({100*p_g0:4.1f}%):{r_g0:.3f}nm ((2/3)={2/3*r_g0:.3f})")
                if deg == 3:
                    print(line + f" | D4h x2/z2={x2_xy:.1f}/{z2_xy:.1f}={x2_xy/z2_xy:.2f} | a_Sg=({a_sh_g[0]:.3f},{a_sh_g[1]:.3f})nm")
                    print(f"      S_yb1=({S_yb[0]:+.4f},{S_yb[1]:+.4f},{S_yb[2]:+.4f}), S_gv1=({S_gv[0]:+.4f},{S_gv[1]:+.4f},{S_gv[2]:+.4f}) | "
                          f"Green[n<=3]=({rec['A3'][0]:+.4f},{rec['A3'][1]:+.4f}->{sum(rec['A3']):+.4f}) | [FULL]=({rec['Afull'][0]:+.4f},{rec['Afull'][1]:+.4f}->{sum(rec['Afull']):+.4f})")
                else:
                    print(line)
        return out_m

    # Method B Haken (sig=0.50a, baseline)
    sec_k0 = (np.rint(sp_k0.M_arr[:, None, None] + HOLE_JZ[None, :, None] + SE_Z[None, None, :]).astype(int) % 4).ravel()
    H0_k0_12 = np.kron(H0_k0, Id2)
    D_k0 = sp_k0.build_d_sigma(0.50 * A_AU, L0_only=True)
    D_Id_k0 = np.kron(D_k0, ho["Id12"]) * V_UC_AU
    D_Ps_k0 = np.kron(D_k0, ho["P_singlet12"]) * V_UC_AU
    V0_k0, J0_k0 = calibrate_v0_j0_c4z(H0_k0_12, D_Id_k0, D_Ps_k0, sec_k0, PARAMS["Eg_2017b"], 1.741, 3.065)
    H_k0 = H0_k0_12 - (V0_k0/HARTREE_EV)*D_Id_k0 + (J0_k0/HARTREE_EV)*D_Ps_k0
    ev_k0, vec_k0, _ = diag_c4z_blocks(H_k0, sec_k0, k_per_sector=8)
    E_k0 = PARAMS["Eg_2017b"] + ev_k0 * HARTREE_EV
    print("  Baseline Method B (Haken, sig=0.50a, nmax=18, L=0,2,4,6):")
    rad_MB_H = analyze_k0_wavefunctions(sp_k0, R1_k0, R2_k0, Z2_k0, M_Q_k0, E_k0, vec_k0, "MB Haken sig=0.50a", print_detail=True)

    # Also Method B PB (sig=0.50a) on sp_k0
    sp_k0_pb = SpatialBasis(n_max=18, L_list=(0, 2, 4, 6), alpha_au=16.0, params=PARAMS, potential="PB")
    H0_k0_pb = build_H0_smooth(sp_k0_pb, ho, PARAMS)
    H0_pb_12 = np.kron(H0_k0_pb, Id2)
    V0_pb, J0_pb = calibrate_v0_j0_c4z(H0_pb_12, D_Id_k0, D_Ps_k0, sec_k0, PARAMS["Eg_2017b"], 2.08, 2.95)
    H_p = H0_pb_12 - (V0_pb/HARTREE_EV)*D_Id_k0 + (J0_pb/HARTREE_EV)*D_Ps_k0
    ev_p, vec_p, _ = diag_c4z_blocks(H_p, sec_k0, k_per_sector=8)
    E_p = PARAMS["Eg_2017b"] + ev_p * HARTREE_EV

    # Two-Stage helper with Stage-1 caching (Stage 1 is independent of V0!)
    s1_cache = {}
    def solve_twostage_k0(sp_obj, H0_mat, V0_eV, F_max=None, E_cut=2.1715):
        ns_o = sp_obj.n_spatial
        sl0_o = sp_obj.LM_slice[(0, 0)]
        U0_o = sp_obj.U0_tilde[0] / np.sqrt(4.0 * np.pi)
        ckey = (id(H0_mat), F_max)
        if ckey not in s1_cache:
            if F_max is None:
                sec6 = (np.rint(sp_obj.M_arr[:, None] + HOLE_JZ[None, :] - 0.5).astype(int) % 4).ravel()
                ev1, vec1, _ = diag_c4z_blocks(H0_mat, sec6, k_per_sector=35)
            else:
                Q = get_F_projector(sp_obj, ho, F_max)
                Hf = Q.T.conj() @ H0_mat @ Q
                ev1, vf = eigh(0.5*(Hf + Hf.T.conj()), subset_by_index=[0, min(140, Q.shape[1]-1)], driver="evr")
                vec1 = Q @ vf
            s1_cache[ckey] = (ev1, vec1)
        ev1, vec1 = s1_cache[ckey]
        E1 = PARAMS["Eg_2017a"] + ev1 * HARTREE_EV
        mask = E1 < E_cut
        ev_b, V_b = ev1[mask], vec1[:, mask]
        nb = len(ev_b)
        V1_rs = V_b.reshape(ns_o, 6, nb)
        psi0 = np.einsum("k,kin->in", U0_o, V1_rs[sl0_o, :, :])
        O12 = (-(V0_eV/HARTREE_EV)*ho["Id12"] + (PARAMS["J0"]/HARTREE_EV)*ho["P_singlet12"]) * V_UC_AU
        P0 = np.zeros((12, nb*2), dtype=complex)
        for n in range(nb):
            for se in range(2):
                P0[se::2, n*2 + se] = psi0[:, n]
        H2 = np.diag(np.repeat(ev_b, 2)).astype(complex) + P0.T.conj() @ O12 @ P0
        ev2, C2 = np.linalg.eigh(0.5*(H2 + H2.T.conj()))
        E2 = PARAMS["Eg_2017a"] + ev2 * HARTREE_EV
        V12 = np.zeros((ns_o*12, 16), dtype=complex)
        for m in range(16):
            V12[:, m] = np.einsum("sin,ne->sie", V1_rs, C2[:, m].reshape(nb, 2)).reshape(ns_o*12)
        return E2, V12, nb

    # Converged nmax=22 alpha=22 bases for Two-Stage Haken & PB
    sp_ts = SpatialBasis(n_max=22, L_list=(0, 2, 4, 6), alpha_au=22.0, params=PARAMS, potential="Haken")
    H0_ts_H = build_H0_smooth(sp_ts, ho, PARAMS)
    sp_ts_pb = SpatialBasis(n_max=22, L_list=(0, 2, 4, 6), alpha_au=22.0, params=PARAMS, potential="PB")
    H0_ts_PB = build_H0_smooth(sp_ts_pb, ho, PARAMS)
    R1_ts = sp_ts.build_r_operator()
    R2_ts, Z2_ts = sp_ts.build_r2_and_z2_operators()
    M_Q_ts = {Q: cross_ov(sp_ts, Q, 0.5) for Q in (0.0, 0.5, 1.0)}

    # Also evaluate TS Haken on nmax=18 alpha=16 (the exact previous verify.py basis that gave 4.12 / 4.65 nm!)
    E_tsH_n18, V_tsH_n18, _ = solve_twostage_k0(sp_k0, H0_k0, 0.539, F_max=None, E_cut=2.1695)
    E_tsH_539, V_tsH_539, _ = solve_twostage_k0(sp_ts, H0_ts_H, 0.539, F_max=None)
    E_tsH_500, V_tsH_500, _ = solve_twostage_k0(sp_ts, H0_ts_H, 0.500, F_max=None)
    E_tsH_460, V_tsH_460, _ = solve_twostage_k0(sp_ts, H0_ts_H, 0.460, F_max=None)
    E_tsH_F45, V_tsH_F45, _ = solve_twostage_k0(sp_ts, H0_ts_H, 0.539, F_max=4.5)
    E_tsH_F35, V_tsH_F35, _ = solve_twostage_k0(sp_ts, H0_ts_H, 0.539, F_max=3.5)
    E_tsP_694, V_tsP_694, _ = solve_twostage_k0(sp_ts_pb, H0_ts_PB, 0.694, F_max=None)
    E_tsP_640, V_tsP_640, _ = solve_twostage_k0(sp_ts_pb, H0_ts_PB, 0.640, F_max=None)
    E_tsP_F35, V_tsP_F35, _ = solve_twostage_k0(sp_ts_pb, H0_ts_PB, 0.694, F_max=3.5)

    rad_models = [
        ("MB Haken sig=0.50a",          rad_MB_H),
        ("MB PB    sig=0.50a",          analyze_k0_wavefunctions(sp_k0, R1_k0, R2_k0, Z2_k0, M_Q_k0, E_p, vec_p, "MB PB")),
        ("TS Haken L<=6 V0=0.539(n18)", analyze_k0_wavefunctions(sp_k0, R1_k0, R2_k0, Z2_k0, M_Q_k0, E_tsH_n18, V_tsH_n18, "TS H n18")),
        ("TS Haken L<=6 V0=0.539(n22)", analyze_k0_wavefunctions(sp_ts, R1_ts, R2_ts, Z2_ts, M_Q_ts, E_tsH_539, V_tsH_539, "TS H 0.539")),
        ("TS Haken L<=6 V0=0.500",      analyze_k0_wavefunctions(sp_ts, R1_ts, R2_ts, Z2_ts, M_Q_ts, E_tsH_500, V_tsH_500, "TS H 0.500")),
        ("TS Haken L<=6 V0=0.460",      analyze_k0_wavefunctions(sp_ts, R1_ts, R2_ts, Z2_ts, M_Q_ts, E_tsH_460, V_tsH_460, "TS H 0.460")),
        ("TS Haken F<=4.5 V0=0.539",    analyze_k0_wavefunctions(sp_ts, R1_ts, R2_ts, Z2_ts, M_Q_ts, E_tsH_F45, V_tsH_F45, "TS H F4.5")),
        ("TS Haken F<=3.5 V0=0.539",    analyze_k0_wavefunctions(sp_ts, R1_ts, R2_ts, Z2_ts, M_Q_ts, E_tsH_F35, V_tsH_F35, "TS H F3.5")),
        ("TS PB    L<=6 V0=0.694",      analyze_k0_wavefunctions(sp_ts_pb, R1_ts, R2_ts, Z2_ts, M_Q_ts, E_tsP_694, V_tsP_694, "TS PB 0.694")),
        ("TS PB    L<=6 V0=0.640",      analyze_k0_wavefunctions(sp_ts_pb, R1_ts, R2_ts, Z2_ts, M_Q_ts, E_tsP_640, V_tsP_640, "TS PB 0.640")),
        ("TS PB    F<=3.5 V0=0.694",    analyze_k0_wavefunctions(sp_ts_pb, R1_ts, R2_ts, Z2_ts, M_Q_ts, E_tsP_F35, V_tsP_F35, "TS PB F3.5")),
    ]

    print("\n  Reconciliation Table vs Schweiner 2017a (arXiv:1704.00548) Eqs. (40)-(49):")
    print("    Published Haken: a1S=0.793nm, 2Sy <r>=4.32nm (gp=10.88%), 1Sg E=2.1553 <r>=5.32nm (gp=36.88%, x2/z2=116.4/29.9), fg/f2s=15.78")
    print("    Published PB   : a1S=0.810nm, 2Sy <r>=4.39nm (gp=11.16%), 1Sg E=2.1535 <r>=4.09nm (gp=42.41%, x2/z2= 68.6/25.1), fg/f2s=15.46")
    a_core_1sg_list, a_ov_1sg_list = [], []
    for mlbl, rm in rad_models:
        s1, s2, sg = rm["1S_y_ortho"], rm["2S_y_ortho"], rm["1S_g_ortho"]
        frat = sg["f_rel"] / s2["f_rel"]
        a_core_1sg_list.append(2/3*sg["r_g0"])
        a_ov_1sg_list.append(sg["a_sh_g"][0])
        print(f"    {mlbl:28s}: a1S={2/3*s1['r']:.3f} | 2Sy: E={s2['E']:.4f} gp={s2['gp']:5.2f}% <r>={s2['r']:.3f} (y0={s2['r_y0']:.2f}, (2/3)g0={2/3*s2['r_g0']:.3f}, aSg={s2['a_sh_g'][0]:.3f}) | "
              f"1Sg: E={sg['E']:.4f} gp={sg['gp']:5.2f}% <r>={sg['r']:.3f} (y0={sg['r_y0']:.2f}, (2/3)g0={2/3*sg['r_g0']:.3f}, aSg={sg['a_sh_g'][0]:.3f}, x2/z2={sg['x2']:.1f}/{sg['z2']:.1f}) fg/f2s={frat:5.2f}")

    # Verify Point 2 reconciliation assertions!
    tsH500 = rad_models[4][1]
    tsHF35 = rad_models[7][1]
    spread_core = 0.5 * (max(a_core_1sg_list) - min(a_core_1sg_list)) / np.mean(a_core_1sg_list)
    spread_ov = 0.5 * (max(a_ov_1sg_list) - min(a_ov_1sg_list)) / np.mean(a_ov_1sg_list)
    assert abs(tsH500["1S_g_ortho"]["r"] - 5.32) / 5.32 < 0.02, f"E1Sg-matched TS Haken <r>(1Sg) mismatch: {tsH500['1S_g_ortho']['r']}"
    assert abs(tsHF35["1S_g_ortho"]["r"] - 5.32) / 5.32 < 0.02 and abs(tsHF35["2S_y_ortho"]["r"] - 4.32) / 4.32 < 0.02
    assert spread_core < 0.03 and spread_ov < 0.02, f"Operational green radii spreads too large: {spread_core}, {spread_ov}"
    print(f"  [PASS] Point 2 reconciled: while total <r>(1S_g) swings {min(rm['1S_g_ortho']['r'] for _, rm in rad_models):.2f}-{max(rm['1S_g_ortho']['r'] for _, rm in rad_models):.2f} nm across models/V0/F_max,")
    print(f"         1S_g green-core (2/3)<r>_g0=[{min(a_core_1sg_list):.3f}, {max(a_core_1sg_list):.3f}] nm (+-{100*spread_core:.1f}%) and violet overlap a_eff^Sg=[{min(a_ov_1sg_list):.3f}, {max(a_ov_1sg_list):.3f}] nm (+-{100*spread_ov:.1f}%)")
    tsHn18 = rad_models[2][1]; tsHn22 = rad_models[3][1]
    print(f"  [INFO] Continuum-mixing & L=0 contraction breakdown (TS n18 vs MB Haken sig=0.50a):")
    print(f"         1S_y(G5+) g_L0: TS={tsHn18['1S_y_ortho']['p_g0']:.2f}% (n22={tsHn22['1S_y_ortho']['p_g0']:.2f}%) -> MB={rad_MB_H['1S_y_ortho']['p_g0']:.2f}% (amp ratio sqrt={np.sqrt(rad_MB_H['1S_y_ortho']['p_g0']/tsHn18['1S_y_ortho']['p_g0']):.3f})")
    print(f"         <r>_y0 contraction (TS n18 -> MB): 1Sy {tsHn18['1S_y_ortho']['r_y0']:.3f}->{rad_MB_H['1S_y_ortho']['r_y0']:.3f}nm ({100*(rad_MB_H['1S_y_ortho']['r_y0']/tsHn18['1S_y_ortho']['r_y0']-1):+.1f}%), "
          f"2Sy {tsHn18['2S_y_ortho']['r_y0']:.3f}->{rad_MB_H['2S_y_ortho']['r_y0']:.3f}nm ({100*(rad_MB_H['2S_y_ortho']['r_y0']/tsHn18['2S_y_ortho']['r_y0']-1):+.1f}%), "
          f"1Sg {tsHn18['1S_g_ortho']['r_y0']:.3f}->{rad_MB_H['1S_g_ortho']['r_y0']:.3f}nm ({100*(rad_MB_H['1S_g_ortho']['r_y0']/tsHn18['1S_g_ortho']['r_y0']-1):+.1f}%)")
    print(f"         TS Haken K=0 energies (n18/n22 vs Table 3): 1Sp={E_tsH_n18[0]:.4f}/{E_tsH_539[0]:.4f}(2.0200), 1So={tsHn18['1S_y_ortho']['E']:.4f}/{tsHn22['1S_y_ortho']['E']:.4f}(2.0320), "
          f"1Sgd={tsHn18['1S_g_dark']['E']:.4f}/{tsHn22['1S_g_dark']['E']:.4f}(2.1245), 2So={tsHn18['2S_y_ortho']['E']:.4f}/{tsHn22['2S_y_ortho']['E']:.4f}(2.1399), "
          f"2Sp={tsHn18['2S_y_para']['E']:.4f}/{tsHn22['2S_y_para']['E']:.4f}(2.1412), 1Sgo={tsHn18['1S_g_ortho']['E']:.4f}/{tsHn22['1S_g_ortho']['E']:.4f}(2.1553) eV")
    print(f"         1S_g(G5+) yellow L>=2 weight (MB): {100.0 - rad_MB_H['1S_g_ortho']['gp'] - rad_MB_H['1S_g_ortho']['p_y0']:.1f}% | 1S_y(G5+) <r> TS n18={tsHn18['1S_y_ortho']['r']:.3f}nm -> MB={rad_MB_H['1S_y_ortho']['r']:.3f}nm")

    # 3b. D_4h Quadrupole Resolution: cubic permutation test on |xy>,|yz>,|zx>, constrained L<=4 Cauchy-Schwarz ceiling,
    #     and converged F_max=7/2 (n_max=28, alpha=28) Haken & PB verification proving <z^2>_pub = (1/2) <z^2>_true!
    X2_tsq, Y2_tsq, Z2_tsq = build_xyz2_quadrature(sp_ts)
    V12_g500 = V_tsH_500[:, 13:16].reshape(sp_ts.n_spatial, 12, 3)
    sl0_ts = sp_ts.LM_slice[(0, 0)]
    U0_ts = sp_ts.U0_tilde[0] / np.sqrt(4.0*np.pi)
    psi0_g500 = np.einsum("k,kam->am", U0_ts, V12_g500[sl0_ts, :, :])
    scale_a2 = (BOHR_NM / a_nm)**2
    perm_xyz = {}
    for comp in ("xy", "yz", "zx"):
        amp_c = np.array([ho["singlet_cart"][comp].conj() @ psi0_g500[:, m] for m in range(3)])
        u_c = amp_c.conj() / np.linalg.norm(amp_c)
        v_c = np.einsum("sam,m->sa", V12_g500, u_c)
        perm_xyz[comp] = (
            float(np.real(np.sum(v_c.conj()*(X2_tsq @ v_c)))) * scale_a2,
            float(np.real(np.sum(v_c.conj()*(Y2_tsq @ v_c)))) * scale_a2,
            float(np.real(np.sum(v_c.conj()*(Z2_tsq @ v_c)))) * scale_a2,
        )
    assert abs(perm_xyz["xy"][0] - perm_xyz["xy"][1]) < 1e-6 and abs(perm_xyz["xy"][0] - perm_xyz["yz"][1]) < 1e-6
    assert abs(perm_xyz["xy"][2] - perm_xyz["yz"][0]) < 1e-6 and abs(perm_xyz["xy"][2] - perm_xyz["zx"][1]) < 1e-6

    # Constrained L={0,2,4,6} Cauchy-Schwarz ceiling using actual w_L = <r^2>_L / <r^2> of Haken F<=3.5 and L<=6:
    def constrained_quad_ceiling(sp_o, R2_o, V12_g):
        sl0_o = sp_o.LM_slice[(0,0)]; U0_o = sp_o.U0_tilde[0] / np.sqrt(4.0*np.pi)
        V3 = V12_g.reshape(sp_o.n_spatial, 12, 3)
        p0 = np.einsum("k,kam->am", U0_o, V3[sl0_o, :, :])
        ac = np.array([ho["singlet_cart"]["xy"].conj() @ p0[:, m] for m in range(3)])
        v = np.einsum("sam,m->sa", V3, ac.conj() / np.linalg.norm(ac))
        r2_tot = float(np.real(np.sum(v.conj()*(R2_o @ v))))
        wL = {}
        for L in (0, 2, 4, 6):
            idxL = np.array([i for (LL, M) in sp_o.LM_list if LL == L for i in range(sp_o.LM_slice[(LL, M)].start, sp_o.LM_slice[(LL, M)].stop)], dtype=int)
            wL[L] = float(np.real(np.sum(v[idxL].conj()*(R2_o[np.ix_(idxL, idxL)] @ v[idxL])))) / r2_tot if len(idxL) > 0 else 0.0
        assert abs(sum(wL.values()) - 1.0) < 1e-12
        ws = np.linspace(0.0, wL[2], 5000)
        # Exact min_M <L,M|cos^2 theta|L,M> = 1/(2L+3) (1/3, 1/7, 1/11, 1/15) and max_M <L,M|cos^2 theta|L+2,M> at M=0:
        M02 = 2.0 / (3.0 * np.sqrt(5.0))
        M24 = 4.0 / (7.0 * np.sqrt(5.0))
        M46 = 10.0 / (11.0 * np.sqrt(13.0))
        zmin = float(np.min((1.0/3.0)*wL[0] + (11.0/21.0)*ws + (1.0/7.0)*(wL[2] - ws) + (1.0/11.0)*wL[4] + (1.0/15.0)*wL[6]
                            - 2.0*M02*np.sqrt(wL[0]*ws) - 2.0*M24*np.sqrt(wL[2]*wL[4]) - 2.0*M46*np.sqrt(wL[4]*wL[6])))
        return wL, zmin, (1.0 - zmin) / (2.0 * zmin)

    wL_F35, zmin_F35, rmax_F35 = constrained_quad_ceiling(sp_ts, R2_ts, V_tsH_F35[:, 13:16])
    wL_L6, zmin_L6, rmax_L6 = constrained_quad_ceiling(sp_ts, R2_ts, V_tsH_500[:, 13:16])
    assert rmax_F35 < 3.20 and rmax_L6 < 3.30

    # Converged F_max=7/2 (n_max=28, alpha=28) Haken & PB verification of <z^2>_pub = (1/2) <z^2>_true:
    quad_conv = {}
    for pot_q, V0_list in [("Haken", (0.539,)), ("PB", (0.694, 0.709))]:
        sp_q = SpatialBasis(n_max=28, L_list=(0, 2, 4), alpha_au=28.0, params=PARAMS, potential=pot_q)
        H0_q = build_H0_smooth(sp_q, ho, PARAMS)
        R1_q = sp_q.build_r_operator()
        R2_q, Z2_q = sp_q.build_r2_and_z2_operators()
        Q_q = get_F_projector(sp_q, ho, 3.5)
        Hf_q = Q_q.T.conj() @ H0_q @ Q_q
        ev1_q, vf_q = eigh(0.5*(Hf_q + Hf_q.T.conj()), subset_by_index=[0, 140], driver="evr")
        vec1_q = Q_q @ vf_q
        E1_q = PARAMS["Eg_2017a"] + ev1_q * HARTREE_EV
        mk_q = E1_q < 2.1715
        ev_bq, V_bq = ev1_q[mk_q], vec1_q[:, mk_q]
        nb_q = len(ev_bq)
        V1_rq = V_bq.reshape(sp_q.n_spatial, 6, nb_q)
        sl0_q = sp_q.LM_slice[(0, 0)]; U0_q = sp_q.U0_tilde[0] / np.sqrt(4.0*np.pi)
        psi0_q = np.einsum("k,kin->in", U0_q, V1_rq[sl0_q, :, :])
        P0_q = np.zeros((12, nb_q*2), dtype=complex)
        for n in range(nb_q):
            for se in range(2): P0_q[se::2, n*2 + se] = psi0_q[:, n]
        for V0_q in V0_list:
            O12_q = (-(V0_q/HARTREE_EV)*ho["Id12"] + (PARAMS["J0"]/HARTREE_EV)*ho["P_singlet12"]) * V_UC_AU
            H2_q = np.diag(np.repeat(ev_bq, 2)).astype(complex) + P0_q.T.conj() @ O12_q @ P0_q
            ev2_q, C2_q = np.linalg.eigh(0.5*(H2_q + H2_q.T.conj()))
            E2_q = PARAMS["Eg_2017a"] + ev2_q * HARTREE_EV
            ig = np.where((E2_q > 2.150) & (E2_q < 2.158))[0]
            V12_q = np.zeros((sp_q.n_spatial, 12, 3), dtype=complex)
            for m, ii in enumerate(ig):
                V12_q[:, :, m] = np.einsum("sin,ne->sie", V1_rq, C2_q[:, ii].reshape(nb_q, 2)).reshape(sp_q.n_spatial, 12)
            p0_3 = np.einsum("k,kam->am", U0_q, V12_q[sl0_q, :, :])
            ac = np.array([ho["singlet_cart"]["xy"].conj() @ p0_3[:, m] for m in range(3)])
            v = np.einsum("sam,m->sa", V12_q, ac.conj() / np.linalg.norm(ac))
            gp_q = 100.0 * float(np.real(np.sum((v @ P_g12.T).conj()*(v @ P_g12.T))))
            r_q = float(np.real(np.sum(v.conj()*(R1_q @ v)))) * BOHR_NM
            r2_q = float(np.real(np.sum(v.conj()*(R2_q @ v)))) * scale_a2
            z2_q = float(np.real(np.sum(v.conj()*(Z2_q @ v)))) * scale_a2
            x2_q = 0.5 * (r2_q - z2_q)
            quad_conv[(pot_q, V0_q)] = {"E": float(np.mean(E2_q[ig])), "gp": gp_q, "r": r_q, "r2": r2_q, "x2": x2_q, "z2": z2_q}

    qH = quad_conv[("Haken", 0.539)]
    qP = quad_conv[("PB", 0.694)]
    qPm = quad_conv[("PB", 0.709)]
    assert abs(qH["x2"] - 116.4) / 116.4 < 0.015 and abs(0.5*qH["z2"] - 29.9) / 29.9 < 0.015
    assert abs(qP["x2"] - 68.6) / 68.6 < 0.06 and abs(0.5*qP["z2"] - 25.1) / 25.1 < 0.05
    assert abs(qPm["x2"] - 68.6) / 68.6 < 0.03 and abs(0.5*qPm["z2"] - 25.1) / 25.1 < 0.01
    print("  [PASS] D_4h Quadrupole Mystery Solved (arXiv:1704.00548 Eqs. 48-49 have <z^2>_pub = (1/2) <z^2>_true):")
    print(f"         Cubic permutation check (TS V0=0.500): |xy>=({perm_xyz['xy'][0]:.2f},{perm_xyz['xy'][1]:.2f},{perm_xyz['xy'][2]:.2f}), |yz>=({perm_xyz['yz'][0]:.2f},{perm_xyz['yz'][1]:.2f},{perm_xyz['yz'][2]:.2f}), |zx>=({perm_xyz['zx'][0]:.2f},{perm_xyz['zx'][1]:.2f},{perm_xyz['zx'][2]:.2f}) a^2")
    print(f"         Constrained L<=6 Cauchy-Schwarz ceiling: F<=3.5 w=(0:{wL_F35[0]:.4f}, 2:{wL_F35[2]:.4f}, 4:{wL_F35[4]:.4f}, 6:{wL_F35[6]:.4f}) => x2/z2 <= {rmax_F35:.3f}; L<=6 w=(4:{wL_L6[4]:.4f}, 6:{wL_L6[6]:.6f}) => x2/z2 <= {rmax_L6:.3f} (both << 3.893!)")
    print(f"         Converged F<=3.5 (nmax=28, a=28) Haken V0=0.539: E={qH['E']:.4f}, <r>={qH['r']:.3f}nm, x2={qH['x2']:.1f} (pub 116.4, {100*(qH['x2']-116.4)/116.4:+.1f}%), z2={qH['z2']:.1f} (z2/2={0.5*qH['z2']:.1f} vs pub 29.9, {100*(0.5*qH['z2']-29.9)/29.9:+.1f}%), x2/z2={qH['x2']/qH['z2']:.3f} (pub/2={116.4/(2*29.9):.3f}), r2={qH['r2']:.1f} (2*116.4+2*29.9=292.6)")
    print(f"         Converged F<=3.5 (nmax=28, a=28) PB    V0=0.694: E={qP['E']:.4f}, <r>={qP['r']:.3f}nm, x2={qP['x2']:.1f} (pub  68.6, {100*(qP['x2']-68.6)/68.6:+.1f}%), z2={qP['z2']:.1f} (z2/2={0.5*qP['z2']:.1f} vs pub 25.1, {100*(0.5*qP['z2']-25.1)/25.1:+.1f}%), x2/z2={qP['x2']/qP['z2']:.3f} (pub/2={68.6/(2*25.1):.3f}), r2={qP['r2']:.1f} (2*68.6+2*25.1=187.4)")
    print(f"         Converged F<=3.5 (nmax=28, a=28) PB    V0=0.709: E={qPm['E']:.4f}, <r>={qPm['r']:.3f}nm (pub 4.09), x2={qPm['x2']:.1f} (pub 68.6), z2={qPm['z2']:.1f} (z2/2={0.5*qPm['z2']:.1f} vs pub 25.1)")

    # Complete Green's function check (pure SSN hydrogenic vs Two-Stage vs Method B)
    def eval_hyd_green(n_f, a_f, Em, is_g):
        a_au = a_f / BOHR_NM
        x_q, w_q = laggauss(90)
        beta = 1.0 / (n_f * a_au) + 1.0 / sp_big.alpha
        r_q = x_q / beta
        R_poly = hydrogen_RnS(n_f, r_q, a_au) * np.exp(r_q / (n_f * a_au))
        x_cs = (2.0 / sp_big.alpha) * r_q
        NL = sp_big.N_per_L[0]
        U_raw = np.zeros((NL, len(x_q)))
        for N in range(NL):
            pref = np.exp(np.log(2.0) - 1.5*np.log(sp_big.alpha)
                          + 0.5*(gammaln(N+1) - np.log(N+1) - gammaln(N+2)))
            U_raw[N] = pref * eval_genlaguerre(N, 1, x_cs)
        ov = (sp_big.C_L[0].T @ U_raw) @ ((r_q**2 / beta) * w_q * R_poly)
        hw0 = Em + SSN["hw_3m"]
        if not is_g:
            t = np.sqrt(1/3)*(phi0_b*conv_phi0)*(ov @ Vb_all)/(Eb_all - hw0)
        else:
            t = np.sqrt(2/3)*(phi0_v*conv_phi0)*(ov @ Vv_all)/(Ev_all - hw0)
        return float(np.sum(t[:3])), float(np.sum(t))

    h1y_3, h1y_f = eval_hyd_green(1, 0.81, 2.0321, False)
    h2y_3, h2y_f = eval_hyd_green(2, 0.81, 2.1395, False)
    h1g_3, h1g_f = eval_hyd_green(1, 0.74, 2.1542, True)
    rat_hyd_f = (h1g_f / h1y_f)**2
    ts_rm = rad_models[2][1]
    rat_ts_f = (sum(ts_rm["1S_g_ortho"]["Afull"]) / sum(ts_rm["1S_y_ortho"]["Afull"]))**2
    rat_mb_f = (sum(rad_MB_H["1S_g_ortho"]["Afull"]) / sum(rad_MB_H["1S_y_ortho"]["Afull"]))**2
    rat_mb_2s_3 = (sum(rad_MB_H["2S_y_ortho"]["A3"]) / sum(rad_MB_H["1S_y_ortho"]["A3"]))**2
    rat_mb_2s_f = (sum(rad_MB_H["2S_y_ortho"]["Afull"]) / sum(rad_MB_H["1S_y_ortho"]["Afull"]))**2
    assert abs(rat_ts_f - rat_hyd_f) / rat_hyd_f < 0.01 and rat_mb_2s_3 > 3.5 and rat_mb_2s_f < 0.50
    print(f"  [PASS] Complete Green's function (all n' + continuum) Q=0 ratios [{time.time()-t2:.1f}s]:")
    print(f"         |1Sg/1Sy|^2: Pure SSN hyd={rat_hyd_f:.4f} vs Two-Stage={rat_ts_f:.4f} ({100*(rat_ts_f-rat_hyd_f)/rat_hyd_f:+.2f}%) vs Method B={rat_mb_f:.4f}")
    print(f"         |2Sy/1Sy|^2: Method B n'<=3={rat_mb_2s_3:.4f} -> FULL Green's fn={rat_mb_2s_f:.4f} (pure hyd={((h2y_f/h1y_f)**2):.4f})")

    # --------------------------------------------------------------------------
    # SECTION 4: FINITE-K GAUGE INVARIANCE & [001] NON-PARABOLIC SWEEP (0..1.5 nm^-1)
    # --------------------------------------------------------------------------
    print("\n[4/7] Finite-K Gauge Invariance & Full [001] Dispersion/Overlap Sweep (nmax=14, L=0..5, C4z)")
    t3 = time.time()
    # Reuse sp14_tsa and H0_14_tsa built in Section 2!
    sp14, H0_14 = sp14_tsa, H0_14_tsa
    ev_sp14 = np.array([i for (L, M) in sp14.LM_list if L % 2 == 0
                        for i in range(sp14.LM_slice[(L, M)].start, sp14.LM_slice[(L, M)].stop)])
    ns_e14 = len(ev_sp14)
    H0_e14 = H0_14.reshape(sp14.n_spatial, 6, sp14.n_spatial, 6)[np.ix_(ev_sp14, range(6), ev_sp14, range(6))].reshape(ns_e14*6, ns_e14*6)
    sec_e14 = (np.rint(sp14.M_arr[ev_sp14, None, None] + HOLE_JZ[None, :, None] + SE_Z[None, None, :]).astype(int) % 4).ravel()
    D14_full = sp14.build_d_sigma(0.50 * A_AU, L0_only=True)
    D_e14 = D14_full[np.ix_(ev_sp14, ev_sp14)]
    H0_e14_12 = np.kron(H0_e14, Id2)
    DId_e14 = np.kron(D_e14, ho["Id12"]) * V_UC_AU
    DPs_e14 = np.kron(D_e14, ho["P_singlet12"]) * V_UC_AU
    V0_14, J0_14 = calibrate_v0_j0_c4z(H0_e14_12, DId_e14, DPs_e14, sec_e14, PARAMS["Eg_2017b"], 1.76, 3.07)

    sec14 = (np.rint(sp14.M_arr[:, None, None] + HOLE_JZ[None, :, None] + SE_Z[None, None, :]).astype(int) % 4).ravel()
    H0_14_12 = (np.kron(H0_14, Id2)
                - (V0_14/HARTREE_EV)*np.kron(D14_full, ho["Id12"])*V_UC_AU
                + (J0_14/HARTREE_EV)*np.kron(D14_full, ho["P_singlet12"])*V_UC_AU)

    def build_001_sector_ops(a_cm, g_cm):
        H1_z6 = np.zeros((sp14.n_spatial*6, sp14.n_spatial*6), dtype=complex)
        for a in range(3):
            M_az = (a_cm / m_e if a == 2 else 0.0)*Id6 - 2.0*g_cm*ho["W"][a][2]
            H1_z6 += np.kron(sp14.p_cart[a], M_az)
        H1_z12 = np.kron(0.5*(H1_z6 + H1_z6.T.conj()), Id2)
        M2_z12 = np.kron((a_cm**2 / (2.0*m_e))*Id6 + (g_cm**2)*ho["W"][2][2], Id2)
        H2_z12 = np.kron(np.eye(sp14.n_spatial), M2_z12)
        blocks = {}
        for s_id in (0, 1, 2, 3):
            idx = np.where(sec14 == s_id)[0]
            blocks[s_id] = (idx, H0_14_12[np.ix_(idx, idx)], H1_z12[np.ix_(idx, idx)], H2_z12[np.ix_(idx, idx)])
        return blocks

    blk_std = build_001_sector_ops(a_std, g_std)
    blk_hlf = build_001_sector_ops(0.5, 0.5)

    def solve_001_from_blocks(blocks, K_nm, k_per_sec=16, sectors=(0, 1, 2, 3)):
        K_au = K_nm * BOHR_NM
        dim = sp14.n_spatial * 12
        evs, vecs, secs = [], [], []
        for s_id in sectors:
            idx, h0, h1, h2 = blocks[s_id]
            Hb = h0 + K_au*h1 + (K_au**2)*h2
            ev, vec = eigh(0.5*(Hb + Hb.T.conj()), subset_by_index=[0, k_per_sec - 1], driver="evr")
            fv = np.zeros((dim, len(ev)), dtype=complex)
            fv[idx, :] = vec
            evs.append(ev); vecs.append(fv); secs.append(np.full(len(ev), s_id, dtype=int))
        ev_t = np.concatenate(evs); vec_t = np.hstack(vecs); sec_t = np.concatenate(secs)
        o = np.argsort(ev_t)
        return ev_t[o], vec_t[:, o], sec_t[o]

    R1_14 = sp14.build_r_operator()
    L0_mask14 = np.zeros(sp14.n_spatial); L0_mask14[sp14.LM_slice[(0,0)]] = 1.0
    L1_mask14 = np.zeros(sp14.n_spatial)
    for M in (-1, 0, 1):
        L1_mask14[sp14.LM_slice[(1, M)]] = 1.0
    sl0_14 = sp14.LM_slice[(0, 0)]

    def eval_obs(sp_obj, R1_op, sl0_op, L0_m, L1_m, ev, vec, K_nm, d_hat, kappa, n_st):
        ns = sp_obj.n_spatial
        E_arr = PARAMS["Eg_2017b"] + ev[:n_st]*HARTREE_EV
        V = vec[:, :n_st].reshape(ns, 12, n_st)
        Vg = np.einsum("ab,sbn->san", P_g12, V)
        p_g = np.real(np.sum(Vg.conj()*Vg, axis=(0, 1)))
        p_L0 = np.real(np.sum((V*L0_m[:,None,None]).conj()*(V*L0_m[:,None,None]), axis=(0, 1)))
        p_L1 = np.real(np.sum((V*L1_m[:,None,None]).conj()*(V*L1_m[:,None,None]), axis=(0, 1)))
        r_tot = np.real(np.sum(V.conj()*np.einsum("st,tan->san", R1_op, V), axis=(0, 1))) * BOHR_NM
        Vg0 = Vg[sl0_op, :, :]
        p_g0 = np.real(np.sum(Vg0.conj()*Vg0, axis=(0, 1)))
        r_g0 = np.where(p_g0 > 1e-6, np.real(np.sum(Vg0.conj()*np.einsum("st,tan->san", sp_obj.R1_rad[0], Vg0), axis=(0, 1))) / np.maximum(p_g0, 1e-12) * BOHR_NM, 0.0)
        kb = [build_full_L_overlap_ket(sp_obj, SSN["a_b"], n, K_nm, d_hat, kappa) for n in (1, 2, 3)]
        kv = [build_full_L_overlap_ket(sp_obj, SSN["a_v"], n, K_nm, d_hat, kappa) for n in (1, 2, 3)]
        hw = E_arr + SSN["hw_3m"]
        W_coh = np.zeros(n_st); W_L0 = np.zeros(n_st)
        for mu in ("xy", "yz", "zx"):
            py = np.einsum("san,a->sn", V.conj(), v_y[mu])
            pg = np.einsum("san,a->sn", V.conj(), v_g[mu])
            Ay = np.zeros(n_st, dtype=complex); Ag = np.zeros(n_st, dtype=complex)
            Ay0 = np.zeros(n_st, dtype=complex); Ag0 = np.zeros(n_st, dtype=complex)
            for k in range(3):
                Ay += np.sqrt(1/3)*(SSN["a_b"]**-1.5)*(kb[k] @ py)/(((k+1)**1.5)*(E_BLUE(k+1) - hw))
                Ag += np.sqrt(2/3)*(SSN["a_v"]**-1.5)*(kv[k] @ pg)/(((k+1)**1.5)*(E_VIOLET(k+1) - hw))
                Ay0 += np.sqrt(1/3)*(SSN["a_b"]**-1.5)*(kb[k][sl0_op] @ py[sl0_op,:])/(((k+1)**1.5)*(E_BLUE(k+1) - hw))
                Ag0 += np.sqrt(2/3)*(SSN["a_v"]**-1.5)*(kv[k][sl0_op] @ pg[sl0_op,:])/(((k+1)**1.5)*(E_VIOLET(k+1) - hw))
            W_coh += np.abs(Ay + Ag)**2 / 3.0
            W_L0 += np.abs(Ay0 + Ag0)**2 / 3.0
        return {"E": E_arr, "gp": p_g, "L0": p_L0, "L1": p_L1, "r": r_tot, "rg0": r_g0, "W": W_coh, "WL0": W_L0}

    d001 = np.array([0.0, 0.0, 1.0])
    ev_s, vec_s, _ = solve_001_from_blocks(blk_std, 0.50, k_per_sec=14)
    ev_h, vec_h, _ = solve_001_from_blocks(blk_hlf, 0.50, k_per_sec=14)
    os_s = eval_obs(sp14, R1_14, sl0_14, L0_mask14, L1_mask14, ev_s, vec_s, 0.50, d001, g_std, 20)
    os_h = eval_obs(sp14, R1_14, sl0_14, L0_mask14, L1_mask14, ev_h, vec_h, 0.50, d001, 0.50, 20)
    os_bad = eval_obs(sp14, R1_14, sl0_14, L0_mask14, L1_mask14, ev_s, vec_s, 0.50, d001, -g_std, 20)
    g_dE = abs(os_s["E"][9] - os_h["E"][9])*1e3
    g_rel = abs(os_s["W"][9] - os_h["W"][9]) / os_s["W"][9]
    bad_rel = abs(os_s["W"][9] - os_bad["W"][9]) / os_s["W"][9]
    assert g_dE < 0.1 and g_rel < 5e-3 and bad_rel > 0.15
    print(f"  [PASS] Gauge invariance at K=0.50 nm^-1 [001] (2S_y G4): dE={g_dE:.4f} meV, "
          f"W_coh(gamma)={os_s['W'][9]:.5f} vs W_coh(1/2)={os_h['W'][9]:.5f} (rel diff {g_rel:.2e}; wrong sign -gamma err={100*bad_rel:.1f}%)")

    K_001 = [0.0, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.80, 1.00, 1.20, 1.50]
    tr_001 = {0: [], 1: []}
    for K in K_001:
        for s_id in (0, 1):
            ev_k, vec_k, _ = solve_001_from_blocks(blk_std, K, k_per_sec=14, sectors=(s_id,))
            tr_001[s_id].append(eval_obs(sp14, R1_14, sl0_14, L0_mask14, L1_mask14, ev_k, vec_k, K, d001, g_std, 12))

    def lagrange_dEdK(Ks, Es):
        n = len(Ks)
        out = np.full(n, np.nan)
        for i in range(1, n):
            if i < n - 1:
                x0, x1, x2 = Ks[i-1], Ks[i], Ks[i+1]
                y0, y1, y2 = Es[i-1], Es[i], Es[i+1]
                out[i] = (y0*(x1-x2)/((x0-x1)*(x0-x2)) + y1*(2*x1-x0-x2)/((x1-x0)*(x1-x2)) + y2*(x1-x0)/((x2-x0)*(x2-x1)))
            else:
                x0, x1, x2 = Ks[i-2], Ks[i-1], Ks[i]
                y0, y1, y2 = Es[i-2], Es[i-1], Es[i]
                out[i] = (y0*(x2-x1)/((x0-x1)*(x0-x2)) + y1*(x2-x0)/((x1-x0)*(x1-x2)) + y2*(2*x2-x0-x1)/((x2-x0)*(x2-x1)))
        return out

    print(f"  [001] Tracked branches (nmax=14 L=0..5, C4z exact) [{time.time()-t3:.1f}s]:")
    for s_id, rank, label in [
        (0, 3, "2S_y(G5+) -> G4 (1x, XY)"),
        (1, 2, "2S_y(G5+) -> G5 (2x, YZ/ZX) [absorbs green core!]"),
        (0, 4, "2S_y(G2+) -> G2 (1x, para)"),
        (0, 9, "1S_g(G5+) -> G4 (1x, XY) [sheds green core!]"),
        (1, 6, "1S_g(G5+) -> G5 (2x, YZ/ZX) [sheds green core!]"),
    ]:
        Es = [tr_001[s_id][k]["E"][rank] for k in range(len(K_001))]
        dEdK = lagrange_dEdK(K_001, Es)
        print(f"    {label} (E0={Es[0]:.5f} eV):")
        for k_i, K in enumerate(K_001):
            if K not in (0.0, 0.40, 0.80, 1.00, 1.20, 1.50):
                continue
            r_k = tr_001[s_id][k_i]
            M_ch = HBAR2_2M0_EV_NM2 * K**2 / (Es[k_i] - Es[0]) if K > 0 else np.nan
            M_df = 2.0 * HBAR2_2M0_EV_NM2 * K / dEdK[k_i] if K > 0 else np.nan
            rat_l0 = r_k["WL0"][rank] / r_k["W"][rank] if r_k["W"][rank] > 1e-6 else 1.0
            print(f"      K={K:4.2f}: E={Es[k_i]:.5f} | M_ch={M_ch:5.3f}, M_df={M_df:5.3f} | gp={100*r_k['gp'][rank]:5.1f}%, L1={100*r_k['L1'][rank]:4.1f}% | "
                  f"<r>={r_k['r'][rank]:5.3f}nm, <r>g0={r_k['rg0'][rank]:5.3f}nm | W={r_k['W'][rank]:.4f} (W_L0/W={rat_l0:.2f})")

    assert tr_001[1][-1]["gp"][2] > 0.55 and tr_001[1][-1]["r"][2] < 1.80
    assert tr_001[0][8]["gp"][9] < 0.12 and tr_001[0][8]["r"][9] > 6.50
    print(f"  [PASS] Diabatic 2S_y <-> 1S_g swap verified on [001]: 2S_y(G5) gp {100*tr_001[1][0]['gp'][2]:.1f}%->{100*tr_001[1][-1]['gp'][2]:.1f}%, "
          f"<r> {tr_001[1][0]['r'][2]:.2f}->{tr_001[1][-1]['r'][2]:.2f}nm; 1S_g(G4) gp {100*tr_001[0][0]['gp'][9]:.1f}%->{100*tr_001[0][8]['gp'][9]:.1f}%, "
          f"<r> {tr_001[0][0]['r'][9]:.2f}->{tr_001[0][8]['r'][9]:.2f}nm")

    # --------------------------------------------------------------------------
    # SECTION 5: [110] & [111] NON-PARABOLIC DISPERSIONS (nmax=12, L=0..4)
    # --------------------------------------------------------------------------
    print("\n[5/7] Finite-K [110] & [111] Non-Parabolic Dispersions & Diabatic Swap (nmax=12, L=0..4)")
    sp12 = SpatialBasis(n_max=12, L_list=(0,1,2,3,4), alpha_au=16.0, params=PARAMS, potential="Haken")
    H0_12 = build_H0_smooth(sp12, ho, PARAMS)
    D12_full = sp12.build_d_sigma(0.50 * A_AU, L0_only=True)
    ev_sp12 = np.array([i for (L, M) in sp12.LM_list if L % 2 == 0
                        for i in range(sp12.LM_slice[(L, M)].start, sp12.LM_slice[(L, M)].stop)])
    ns_e12 = len(ev_sp12)
    H0_e12 = H0_12.reshape(sp12.n_spatial, 6, sp12.n_spatial, 6)[np.ix_(ev_sp12, range(6), ev_sp12, range(6))].reshape(ns_e12*6, ns_e12*6)
    sec_e12 = (np.rint(sp12.M_arr[ev_sp12, None, None] + HOLE_JZ[None, :, None] + SE_Z[None, None, :]).astype(int) % 4).ravel()
    D_e12 = D12_full[np.ix_(ev_sp12, ev_sp12)]
    H0_e12_12 = np.kron(H0_e12, Id2)
    DId_e12 = np.kron(D_e12, ho["Id12"]) * V_UC_AU
    DPs_e12 = np.kron(D_e12, ho["P_singlet12"]) * V_UC_AU
    V0_12, J0_12 = calibrate_v0_j0_c4z(H0_e12_12, DId_e12, DPs_e12, sec_e12, PARAMS["Eg_2017b"], 1.76, 3.07)

    H0_12_tot = (np.kron(H0_12, Id2)
                 - (V0_12/HARTREE_EV)*np.kron(D12_full, ho["Id12"])*V_UC_AU
                 + (J0_12/HARTREE_EV)*np.kron(D12_full, ho["P_singlet12"])*V_UC_AU)
    H1_12_6 = []
    for b in range(3):
        mat = np.zeros((sp12.n_spatial*6, sp12.n_spatial*6), dtype=complex)
        for a in range(3):
            M_ab = (a_std/m_e if a == b else 0.0)*Id6 - 2.0*g_std*ho["W"][a][b]
            mat += np.kron(sp12.p_cart[a], M_ab)
        H1_12_6.append(0.5*(mat + mat.T.conj()))
    R1_12 = sp12.build_r_operator()
    L0_m12 = np.zeros(sp12.n_spatial); L0_m12[sp12.LM_slice[(0,0)]] = 1.0
    L1_m12 = np.zeros(sp12.n_spatial)
    for M in (-1, 0, 1):
        L1_m12[sp12.LM_slice[(1, M)]] = 1.0
    sl0_12 = sp12.LM_slice[(0, 0)]

    sec12_tot = (np.rint(sp12.M_arr[:, None, None] + HOLE_JZ[None, :, None] + SE_Z[None, None, :]).astype(int) % 4).ravel()
    ev0_12, vec0_12, _ = diag_c4z_blocks(H0_12_tot, sec12_tot, k_per_sector=14)
    obs0_12 = eval_obs(sp12, R1_12, sl0_12, L0_m12, L1_m12, ev0_12, vec0_12, 0.0, d001, g_std, 30)

    K_off = [0.0, 0.20, 0.50, 0.75, 1.05, 1.20]
    rows_off = {}
    for dname, dvec in [("[110]", [1, 1, 0]), ("[111]", [1, 1, 1])]:
        d = np.array(dvec, dtype=float); d /= np.linalg.norm(d)
        H1_d12 = np.kron(sum(d[b]*H1_12_6[b] for b in range(3)), Id2)
        M2_d6 = (a_std**2 / (2.0*m_e))*Id6 + (g_std**2)*sum(d[a]*d[b]*ho["W"][a][b] for a in range(3) for b in range(3))
        H2_d12 = np.kron(np.eye(sp12.n_spatial), np.kron(M2_d6, Id2))
        rows_d = [obs0_12]
        for K in K_off[1:]:
            K_au = K * BOHR_NM
            Hk = H0_12_tot + K_au*H1_d12 + (K_au**2)*H2_d12
            ev, vec = eigh(0.5*(Hk + Hk.T.conj()), subset_by_index=[0, 31], driver="evr")
            rows_d.append(eval_obs(sp12, R1_12, sl0_12, L0_m12, L1_m12, ev, vec, K, d, g_std, 30))
        rows_off[dname] = rows_d
        E0_2s, E0_1sg = rows_d[0]["E"][9], rows_d[0]["E"][25]
        print(f"  {dname} summary (2S_y #9..11, 1S_g #25..27):")
        for ki, K in enumerate(K_off):
            r = rows_d[ki]
            m2 = [round(float(HBAR2_2M0_EV_NM2*K**2/(r["E"][i]-E0_2s)), 2) if K > 0 else 0.0 for i in (9, 10, 11)]
            mg = [round(float(HBAR2_2M0_EV_NM2*K**2/(r["E"][i]-E0_1sg)), 2) if K > 0 else 0.0 for i in (25, 26, 27)]
            gp2 = [round(float(100*r["gp"][i]), 1) for i in (9, 10, 11)]
            r2 = [round(float(r["r"][i]), 2) for i in (9, 10, 11)]
            gpg = [round(float(100*r["gp"][i]), 1) for i in (25, 26, 27)]
            rg = [round(float(r["r"][i]), 2) for i in (25, 26, 27)]
            print(f"    K={K:4.2f}: 2S_y M_ch={m2} gp={gp2}% <r>={r2} | 1S_g M_ch={mg} gp={gpg}% <r>={rg}")
        assert max(rows_d[-1]["gp"][9:12]) > 0.55 and max(rows_d[-1]["gp"][25:28]) < 0.15

    # --------------------------------------------------------------------------
    # SECTION 6: ACOUSTIC-PHONON RESONANCE RAMAN SCATTERING PREDICTIONS
    # --------------------------------------------------------------------------
    print("\n[6/7] Quantitative Polarized Acoustic-Phonon Resonance Raman Predictions (2-LA, 1-LA RBS, 2-TA, 2G3-+LA)")
    v_ac = {}
    for dn, dv in [("[001]", [0, 0, 1]), ("[110]", [1, 1, 0]), ("[111]", [1, 1, 1])]:
        vs = christoffel_acoustic_velocities(dv)
        v_ac[dn] = {"TA1": float(vs[0]), "TA2": float(vs[1]), "LA": float(vs[2])}
        print(f"  Christoffel {dn}: v_LA={vs[2]:.1f} m/s (hbar*v_LA={HBAR_EV_S*1e12*vs[2]:.4f} meV*nm), "
              f"v_TA1(slow)={vs[0]:.1f} m/s ({HBAR_EV_S*1e12*vs[0]:.4f} meV*nm), "
              f"v_TA2(fast)={vs[1]:.1f} m/s ({HBAR_EV_S*1e12*vs[1]:.4f} meV*nm)")
    assert 4440 < v_ac["[001]"]["LA"] < 4470 and 4500 < v_ac["[110]"]["LA"] < 4520 and 4515 < v_ac["[111]"]["LA"] < 4540

    # Verify O_h -> C_4v, C_2v, C_3v quadrupole and Gamma_3^- -assisted dipole selection rules algebraically
    # (Cartesian Gamma_5+ basis (|yz>, |zx>, |xy>); arXiv:1711.04482 Table 2 & Eqs. Dpi110/Qpi110r; arXiv:1705.09521 App. C):
    M_eta1 = np.diag([0.5*np.sqrt(3.0), -0.5*np.sqrt(3.0), 0.0])
    M_eta2 = np.diag([-0.5, -0.5, 1.0])
    assert np.allclose(M_eta1 @ M_eta1 + M_eta2 @ M_eta2, np.eye(3))
    def quad_weights(khat, ehat, basis_dict):
        k = np.asarray(khat, dtype=float); k /= np.linalg.norm(k)
        e = np.asarray(ehat, dtype=float); e /= np.linalg.norm(e)
        q = np.array([e[1]*k[2] + e[2]*k[1], e[2]*k[0] + e[0]*k[2], e[0]*k[1] + e[1]*k[0]])
        return {b: float(np.sum(np.abs(B @ q)**2)) for b, B in basis_dict.items()}
    def g3m_weights(ehat, basis_dict):
        e = np.asarray(ehat, dtype=float); e /= np.linalg.norm(e)
        return {b: float(np.sum(np.abs(B @ (M_eta1 @ e))**2) + np.sum(np.abs(B @ (M_eta2 @ e))**2))
                for b, B in basis_dict.items()}
    B_001 = {"G5": np.array([[1,0,0],[0,1,0]], float), "G4": np.array([[0,0,1]], float)}
    B_110 = {"G1": np.array([[0,0,1]], float),
             "G4": np.array([[1,1,0]], float)/np.sqrt(2.0),
             "G3": np.array([[1,-1,0]], float)/np.sqrt(2.0)}
    B_111 = {"G1": np.array([[1,1,1]], float)/np.sqrt(3.0),
             "G3": np.array([[1,-1,0]/np.sqrt(2.0), [1,1,-2]/np.sqrt(6.0)], float)}
    # Check C_2v([110]) character-table assignment against H_eff([110]):
    # C_2([110]): (x,y,z)->(y,x,-z) acts on (yz,zx,xy) as (-zx,-yz,+xy); sigma_v(x=y): (zx,yz,xy); sigma_v(z=0): (-yz,-zx,xy)
    C2_110 = np.array([[0,-1,0],[-1,0,0],[0,0,1]], float)
    sv_xy  = np.array([[0, 1,0],[ 1,0,0],[0,0,1]], float)
    sv_z0  = np.array([[-1,0,0],[0,-1,0],[0,0,1]], float)
    for b_lbl, chi_exp in [("G1", (1, 1, 1)), ("G4", (-1, 1, -1)), ("G3", (1, -1, -1))]:
        v = B_110[b_lbl][0]
        assert np.allclose((v @ C2_110 @ v, v @ sv_xy @ v, v @ sv_z0 @ v), chi_exp)
    # Direct quadrupole rules:
    assert np.allclose([quad_weights([0,0,1], [1,0,0], B_001)[k] for k in ("G5","G4")], [1.0, 0.0])
    assert np.allclose([quad_weights([1,1,0], [0,0,1], B_110)[k] for k in ("G1","G4","G3")], [0.0, 1.0, 0.0])
    assert np.allclose([quad_weights([1,1,0], [1,-1,0], B_110)[k] for k in ("G1","G4","G3")], [0.0, 0.0, 0.0])
    assert np.allclose([quad_weights([1,1,1], [1,-1,0], B_111)[k] for k in ("G1","G3")], [0.0, 1.0/3.0])
    # Gamma_3^- -assisted dipole weights:
    assert np.allclose([g3m_weights([0,0,1], B_001)[k] for k in ("G5","G4")], [0.0, 1.0])
    assert np.allclose([g3m_weights([1,0,0], B_001)[k] for k in ("G5","G4")], [1.0, 0.0])
    assert np.allclose([g3m_weights([0,0,1], B_110)[k] for k in ("G1","G4","G3")], [1.0, 0.0, 0.0])
    assert np.allclose([g3m_weights([1,-1,0], B_110)[k] for k in ("G1","G4","G3")], [0.0, 0.75, 0.25])
    assert np.allclose([g3m_weights([1,1,0], B_110)[k] for k in ("G1","G4","G3")], [0.0, 0.25, 0.75])
    assert np.allclose([g3m_weights([1,1,1], B_111)[k] for k in ("G1","G3")], [0.0, 1.0])
    assert np.allclose([g3m_weights([1,-1,0], B_111)[k] for k in ("G1","G3")], [0.5, 0.5])
    assert np.allclose([g3m_weights([1,1,-2], B_111)[k] for k in ("G1","G3")], [0.5, 0.5])
    print("  [PASS] O_h -> C_4v/C_2v/C_3v selection rules verified: quadrupole active = [001]G5, [110]G4(e||[001]), [111]G3;")
    print("         Gamma_3^- dipole weights: [001] e||[001]->100%G4, e perp->100%G5 | [110] e||[001]->100%G1, e||[1-10]->75%G4+25%G3, e||[110]->75%G3+25%G4 | [111] e||[111]->100%G3(0%G1), e perp->50%G1+50%G3")

    eta_pol = SSN["M_1Sy"] / s1y["M_dos"]
    print(f"  Polaron scaling factor eta_pol = M_exp(1S_y)/M_DOS_bare(1S_y) = 2.61/{s1y['M_dos']:.4f} = {eta_pol:.4f}")

    # 6a. Low-K parabolic Raman shifts across ALL branches (baseline Method B bare & polaron-scaled)
    branch_specs = [
        ("1S_y_ortho(G5+)", "1S_y(G5+)", [("M001_G5","[001] G5 (2x)"), ("M001_G4","[001] G4 (1x)"),
                                          ("M110_G1","[110] G1 (1x)"), ("M110_G4","[110] G4 (1x)"), ("M110_G3","[110] G3 (1x)"),
                                          ("M111_G1","[111] G1 (1x)"), ("M111_G3","[111] G3 (2x)")]),
        ("2S_y_ortho(G5+)", "2S_y(G5+)", [("M001_G5","[001] G5 (2x)"), ("M001_G4","[001] G4 (1x)"),
                                          ("M110_G1","[110] G1 (1x)"), ("M110_G4","[110] G4 (1x)"), ("M110_G3","[110] G3 (1x)"),
                                          ("M111_G1","[111] G1 (1x)"), ("M111_G3","[111] G3 (2x)")]),
        ("1S_g_ortho(G5+)", "1S_g(G5+)", [("M001_G4","[001] G4 (1x)"), ("M001_G5","[001] G5 (2x)"),
                                          ("M110_G3","[110] G3 (1x)"), ("M110_G4","[110] G4 (1x)"), ("M110_G1","[110] G1 (1x)"),
                                          ("M111_G3","[111] G3 (2x)"), ("M111_G1","[111] G1 (1x)")]),
    ]
    for dW in (5.0, 10.0):
        print(f"  Low-K parabolic Raman shifts at excess energy dW = {dW:.1f} meV (bare / polaron-scaled):")
        for skey, slbl, blist in branch_specs:
            st_b = res_B["states"][skey]
            for mkey, blbl in blist:
                dk = blbl[:5]
                Mb = st_b[mkey]
                Kb, d2b, d1b, dgb = raman_parabolic_shifts(Mb, v_ac[dk]["LA"], dW, st_b["E_eV"])
                Kp, d2p, d1p, dgp = raman_parabolic_shifts(Mb*eta_pol, v_ac[dk]["LA"], dW, st_b["E_eV"])
                _, d2tb, _, _ = raman_parabolic_shifts(Mb, v_ac[dk]["TA1"], dW, st_b["E_eV"])
                _, d2tp, _, _ = raman_parabolic_shifts(Mb*eta_pol, v_ac[dk]["TA1"], dW, st_b["E_eV"])
                print(f"    {slbl} {blbl:14s} (M={Mb:.3f}/{Mb*eta_pol:.3f}): 2-LA={d2b:.3f}({d2b/MEV_PER_CM1:4.1f}cm-1)/{d2p:.3f}({d2p/MEV_PER_CM1:4.1f}cm-1) "
                      f"| 1-LA={d1b:.3f}/{d1p:.3f} | 2G3-+LA={dgb:.3f}/{dgp:.3f} | 2-TA1={d2tb:.3f}/{d2tp:.3f} meV")

    # 8-model systematic bounds on key dW=10 meV 2-LA discriminators (bare):
    spl_001_2sy = [raman_parabolic_shifts(md["2S_y_ortho(G5+)"]["M001_G4"], v_ac["[001]"]["LA"], 10.0)[1]
                   - raman_parabolic_shifts(md["2S_y_ortho(G5+)"]["M001_G5"], v_ac["[001]"]["LA"], 10.0)[1] for _, md in all_models]
    spl_001_1sg = [raman_parabolic_shifts(md["1S_g_ortho(G5+)"]["M001_G4"], v_ac["[001]"]["LA"], 10.0)[1]
                   - raman_parabolic_shifts(md["1S_g_ortho(G5+)"]["M001_G5"], v_ac["[001]"]["LA"], 10.0)[1] for _, md in all_models]
    quad_slope_1sg = [raman_parabolic_shifts(md["1S_g_ortho(G5+)"]["M111_G3"], v_ac["[111]"]["LA"], 10.0)[1]
                      - raman_parabolic_shifts(md["1S_g_ortho(G5+)"]["M001_G5"], v_ac["[001]"]["LA"], 10.0)[1] for _, md in all_models]
    quad_slope_2sy = [raman_parabolic_shifts(md["2S_y_ortho(G5+)"]["M111_G3"], v_ac["[111]"]["LA"], 10.0)[1]
                      - raman_parabolic_shifts(md["2S_y_ortho(G5+)"]["M001_G5"], v_ac["[001]"]["LA"], 10.0)[1] for _, md in all_models]
    assert all(x > +0.65 for x in spl_001_2sy) and all(x < -0.55 for x in spl_001_1sg)
    assert all(x > +0.25 for x in quad_slope_2sy) and all(x < -0.25 for x in quad_slope_1sg)
    _, ssn_2sy_10, _, _ = raman_parabolic_shifts(SSN["M_2Sy"], v_ac["[001]"]["LA"], 10.0)
    _, ssn_1sg_10, _, _ = raman_parabolic_shifts(SSN["M_1Sg"], v_ac["[001]"]["LA"], 10.0)
    print(f"  [PASS] 8-model bare 2-LA splitting ranges at dW=10 meV (SSN heuristic [001]: 2Sy={ssn_2sy_10:.3f} < 1Sg={ssn_1sg_10:.3f} meV):")
    print(f"         [001] (G4 - G5): 2Sy=[{min(spl_001_2sy):+.3f}, {max(spl_001_2sy):+.3f}] meV vs 1Sg=[{min(spl_001_1sg):+.3f}, {max(spl_001_1sg):+.3f}] meV (strict sign flip across all 8 models!)")
    print(f"         Quadrupole-active ([111]G3 - [001]G5): 2Sy=[{min(quad_slope_2sy):+.3f}, {max(quad_slope_2sy):+.3f}] meV vs 1Sg=[{min(quad_slope_1sg):+.3f}, {max(quad_slope_1sg):+.3f}] meV")

    # 6b. Full non-parabolic [001] & [111] 2-LA Raman curves showing avoided-crossing branch crossings!
    K_001_arr = np.array(K_001, dtype=float)
    hv_001 = HBAR_EV_S * 1e12 * v_ac["[001]"]["LA"]
    curves_001 = [
        ("2S_y [001] G4", (0, 3), s2o["M001_G4"]),
        ("2S_y [001] G5", (1, 2), s2o["M001_G5"]),
        ("1S_g [001] G4", (0, 9), s1g["M001_G4"]),
        ("1S_g [001] G5", (1, 6), s1g["M001_G5"]),
    ]
    spl_001 = {}
    for lbl, (sid, rk), Mb in curves_001:
        Es = np.array([tr_001[sid][k]["E"][rk] for k in range(len(K_001))])
        spl_001[lbl] = (CubicSpline(K_001_arr, (Es - Es[0])*1e3, bc_type=((1, 0.0), "not-a-knot")), Mb, float(Es[0]))

    for stag, sfac in [("Bare", 1.0), ("Polaron-scaled", eta_pol)]:
        print(f"  Non-parabolic [001] 2-LA shifts ({stag}):")
        Kc_001 = brentq(lambda k: float(spl_001["2S_y [001] G4"][0](k) - spl_001["2S_y [001] G5"][0](k)), 0.7, 1.3)
        dWc_001 = float(spl_001["2S_y [001] G4"][0](Kc_001))/sfac + hv_001*Kc_001
        print(f"    -> Avoided-crossing 2S_y [001] G5/G4 Raman crossing: K_cross={Kc_001:.3f} nm^-1, dW_cross={dWc_001:.2f} meV, 2-LA={2*hv_001*Kc_001:.3f} meV ({2*hv_001*Kc_001/MEV_PER_CM1:.1f} cm^-1)")
        for lbl, _, _ in curves_001:
            sp_fn, Mb, _ = spl_001[lbl]
            parts = []
            for dW in (5.0, 10.0, 15.0, 20.0, 25.0):
                if dW >= float(sp_fn(K_001_arr[-1]))/sfac + hv_001*K_001_arr[-1] - 0.05:
                    continue
                k_np = brentq(lambda k: float(sp_fn(k))/sfac + hv_001*k - dW, 0.0, K_001_arr[-1])
                e_np = 2.0 * hv_001 * k_np
                _, e_par, _, _ = raman_parabolic_shifts(Mb*sfac, v_ac["[001]"]["LA"], dW)
                parts.append(f"dW={int(dW)}: {e_np:.3f}({100*(e_np/e_par-1):+.1f}%, K={k_np:.2f})")
            print(f"    {lbl:14s}: " + " | ".join(parts))

    # Non-parabolic [111] 2S_y G1 vs G3 crossing from Section 5 (rows_off["[111]"]):
    K_111_arr = np.array(K_off, dtype=float)
    hv_111 = HBAR_EV_S * 1e12 * v_ac["[111]"]["LA"]
    # Track 1-fold G1 vs 2-fold G3 among states #9,10,11 at each K_off:
    E0_111 = rows_off["[111]"][0]["E"][9]
    dE_111_G1, dE_111_G3 = [0.0], [0.0]
    for ki in range(1, len(K_off)):
        es = rows_off["[111]"][ki]["E"][9:12]
        if abs(es[0] - es[1]) < abs(es[1] - es[2]):
            eg3, eg1 = 0.5*(es[0] + es[1]), es[2]
        else:
            eg1, eg3 = es[0], 0.5*(es[1] + es[2])
        dE_111_G1.append((eg1 - E0_111)*1e3); dE_111_G3.append((eg3 - E0_111)*1e3)
    s111_G1 = CubicSpline(K_111_arr, dE_111_G1, bc_type=((1, 0.0), "not-a-knot"))
    s111_G3 = CubicSpline(K_111_arr, dE_111_G3, bc_type=((1, 0.0), "not-a-knot"))
    Kc_111 = brentq(lambda k: float(s111_G1(k) - s111_G3(k)), 0.35, 0.85)
    dWc_111_b = float(s111_G1(Kc_111)) + hv_111*Kc_111
    dWc_111_p = float(s111_G1(Kc_111))/eta_pol + hv_111*Kc_111
    # Verify non-parabolic [001] G5 surpasses G4 at dW=25 meV and [111] G1 surpasses G3 at dW=15 meV!
    k5_25 = brentq(lambda k: float(spl_001["2S_y [001] G5"][0](k)) + hv_001*k - 25.0, 0.0, 1.5)
    k4_25 = brentq(lambda k: float(spl_001["2S_y [001] G4"][0](k)) + hv_001*k - 25.0, 0.0, 1.5)
    k1_15 = brentq(lambda k: float(s111_G1(k)) + hv_111*k - 15.0, 0.0, 1.2)
    k3_15 = brentq(lambda k: float(s111_G3(k)) + hv_111*k - 15.0, 0.0, 1.2)
    assert k5_25 > k4_25 and k1_15 > k3_15 and 0.9 < Kc_001 < 1.25 and 0.5 < Kc_111 < 0.75
    print(f"  [PASS] Avoided-crossing [111] 2S_y G1/G3 Raman crossing: K_cross={Kc_111:.3f} nm^-1, dW_cross={dWc_111_b:.2f}/{dWc_111_p:.2f} meV (bare/pol); at dW=15 meV (bare): G1={2*hv_111*k1_15:.3f} > G3={2*hv_111*k3_15:.3f} meV ({2*hv_111*(k1_15-k3_15):+.3f} meV)")
    print(f"  [PASS] Avoided-crossing [001] 2S_y G5/G4 inversion at dW=25 meV (bare): G5={2*hv_001*k5_25:.3f} > G4={2*hv_001*k4_25:.3f} meV ({2*hv_001*(k5_25-k4_25):+.3f} meV)")

    # --------------------------------------------------------------------------
    # SECTION 7: STATE-DEPENDENT TWO-LO-PHONON DYNAMIC FROHLICH POLARON MASSES
    # --------------------------------------------------------------------------
    print("\n[7/7] State-Dependent Two-LO-Phonon Dynamic Frohlich Exciton-Polaron Mass Renormalization")
    t7 = time.time()
    m_h_band = 1.0 / g1
    M_band = m_e + m_h_band
    lo_modes = [
        ("LO1", PARAMS["hw_LO1"] / HARTREE_EV, 1.0/PARAMS["eps_b1"] - 1.0/PARAMS["eps_s1"]),
        ("LO2", PARAMS["hw_LO2"] / HARTREE_EV, 1.0/PARAMS["eps_b2"] - 1.0/PARAMS["eps_s2"]),
    ]

    # 7a. Free-carrier two-LO-phonon Frohlich constants & analytic limits
    ae_l, ah_l, aM_l, dM_free_l = {}, {}, {}, {}
    dE_free_meV = 0.0
    for m_nm, w_l, ie_l in lo_modes:
        ae_l[m_nm] = float(np.sqrt(m_e / (2.0*w_l)) * ie_l)
        ah_l[m_nm] = float(np.sqrt(m_h_band / (2.0*w_l)) * ie_l)
        aM_l[m_nm] = float(np.sqrt(M_band / (2.0*w_l)) * ie_l)
        dM_free_l[m_nm] = (ae_l[m_nm]*m_e + ah_l[m_nm]*m_h_band) / 6.0
        dE_free_meV -= (ae_l[m_nm] + ah_l[m_nm]) * w_l * HARTREE_EV * 1e3
    alpha_e_tot = sum(ae_l.values())
    alpha_h_tot = sum(ah_l.values())
    alpha_M_tot = sum(aM_l.values())
    dM_free_tot = sum(dM_free_l.values())
    m_e_unren = m_e / (1.0 + alpha_e_tot / 6.0)
    m_h_unren = m_h_band / (1.0 + alpha_h_tot / 6.0)
    print(f"  Two-LO-phonon Frohlich constants (m_e={m_e:.2f}, m_h=1/g1={m_h_band:.4f}, M_band={M_band:.4f} m0):")
    print(f"    LO1 (18.7 meV, 1/eps*={lo_modes[0][2]:.5f}): alpha_e={ae_l['LO1']:.4f}, alpha_h={ah_l['LO1']:.4f}, alpha_M={aM_l['LO1']:.4f}, dM_free={dM_free_l['LO1']:.5f} m0")
    print(f"    LO2 (87.0 meV, 1/eps*={lo_modes[1][2]:.5f}): alpha_e={ae_l['LO2']:.4f}, alpha_h={ah_l['LO2']:.4f}, alpha_M={aM_l['LO2']:.4f}, dM_free={dM_free_l['LO2']:.5f} m0")
    print(f"    TOTAL: alpha_e={alpha_e_tot:.4f}, alpha_h={alpha_h_tot:.4f}, alpha_M={alpha_M_tot:.4f} | dE_free={dE_free_meV:.2f} meV, dM_free={dM_free_tot:.5f} m0 (+{100*dM_free_tot/M_band:.2f}%)")
    print(f"    (If Hodby/Naka m_e, m_h are already free-carrier cyclotron polaron masses: bare m_e={m_e_unren:.4f}, m_h={m_h_unren:.4f} m0)")

    pw_tab, c_eta_chk, c_ibp_chk, hfp_rel, z_eta_chk, z_ibp_chk, zhfp_rel = verify_frohlich_free_and_hfp_limits(m_e, m_h_band, lo_modes)
    assert abs(pw_tab[-1][2] - dE_free_meV) / abs(dE_free_meV) < 5e-3
    assert abs(pw_tab[-1][3] - dM_free_tot) / dM_free_tot < 1e-3
    print(f"  [PASS] Analytic free-carrier limit & open-channel HFP verified:")
    print(f"         1S PW crossover (a_nm, E_b meV -> dE meV, dM m0 [eh_cross]): "
          + " | ".join(f"a={a:.2f}({eb:.1f}): {de:.2f},{dm:+.5f}[{dx:+.5f}]" for a, eb, de, dm, dx in pw_tab))
    print(f"         Open-channel HFP cR (IBP={c_ibp_chk:+.6e} vs eta=1e-5 {c_eta_chk:+.6e}, rel={hfp_rel:.2e}); z (IBP={z_ibp_chk:+.6e} vs eta=1e-5 {z_eta_chk:+.6e}, rel={zhfp_rel:.2e})")

    # 7b. Complete multiband Cu2O exciton-polaron spectrum (reusing sp14, H0_14, V0_14, J0_14 from Section 4!)
    od_sp14 = np.array([i for (L, M) in sp14.LM_list if L % 2 == 1
                        for i in range(sp14.LM_slice[(L, M)].start, sp14.LM_slice[(L, M)].stop)])
    ns_o14 = len(od_sp14)
    H0_o14 = H0_14.reshape(sp14.n_spatial, 6, sp14.n_spatial, 6)[np.ix_(od_sp14, range(6), od_sp14, range(6))].reshape(ns_o14*6, ns_o14*6)
    sec_o14 = (np.rint(sp14.M_arr[od_sp14, None] + HOLE_JZ[None, :] - 0.5).astype(int) % 4).ravel()
    H_e14_cal = H0_e14_12 - (V0_14/HARTREE_EV)*DId_e14 + (J0_14/HARTREE_EV)*DPs_e14

    ev_ev14, vec_ev14, _ = diag_c4z_blocks(H_e14_cal, sec_e14, k_per_sector=None)
    ev_od14, vec_od14, _ = diag_c4z_blocks(H0_o14, sec_o14, k_per_sector=None)
    E_ev14 = PARAMS["Eg_2017b"] + ev_ev14 * HARTREE_EV
    E_od14 = PARAMS["Eg_2017b"] + ev_od14 * HARTREE_EV

    grps14, ii = [], 0
    while len(grps14) < 6 and ii < len(E_ev14):
        jj = ii + 1
        while jj < len(E_ev14) and abs(E_ev14[jj] - E_ev14[ii]) < 1e-4:
            jj += 1
        grps14.append((ii, jj)); ii = jj
    pol_names = ["1S_y_para(G2+)", "1S_y_ortho(G5+)", "1S_g_dark(G3/4+)",
                 "2S_y_ortho(G5+)", "2S_y_para(G2+)", "1S_g_ortho(G5+)"]
    grp_map14 = {nm: (i0, i1, float(np.mean(ev_ev14[i0:i1]))) for (i0, i1), nm in zip(grps14, pol_names)}

    n_q = 48
    x_lq, w_lq = leggauss(n_q)
    q_grid = 0.08 * (1.0 + x_lq) / (1.0 - x_lq)
    dq = w_lq * 0.16 / ((1.0 - x_lq)**2)
    rho_001, rad_c = build_rho_dir_fast(sp14, q_grid, [0, 0, 1], a_std, g_std)
    rho_110, _     = build_rho_dir_fast(sp14, q_grid, [1, 1, 0], a_std, g_std, rad_tens_cache=rad_c)
    rho_111, _     = build_rho_dir_fast(sp14, q_grid, [1, 1, 1], a_std, g_std, rad_tens_cache=rad_c)
    rho_001_sym, _ = build_rho_dir_fast(sp14, q_grid, [0, 0, 1], 0.5, 0.5)

    vec_ev14_H = vec_ev14.T.conj(); vec_od14_H = vec_od14.T.conj()
    ev_pos14 = {g: loc for loc, g in enumerate(ev_sp14)}
    r_gl14 = 0.5 * sp14.alpha * sp14.x_gl
    jac_r2_14 = (0.5 * sp14.alpha)**3 * (sp14.x_gl**2) * sp14.w_gl
    j0_q14 = spherical_jn(0, q_grid[:, None] * r_gl14[None, :])
    J0_rad14 = {L: np.einsum("ik,qk,jk->qij", sp14.U_tilde[L]*jac_r2_14[None,:], j0_q14, sp14.U_tilde[L], optimize=True)
                for L in sp14.N_per_L if L % 2 == 0}
    sl0_ev14 = np.where(np.isin(ev_sp14, np.arange(sp14.LM_slice[(0,0)].start, sp14.LM_slice[(0,0)].stop)))[0]
    U0_14p = sp14.U0_tilde[0] / np.sqrt(4.0*np.pi)

    Oh_mats = []
    pairs_oh = [(1, 2), (2, 0), (0, 1)]
    for perm in itertools.permutations([0, 1, 2]):
        for sgns in itertools.product([-1, 1], repeat=3):
            R_m = np.zeros((3, 3))
            for idx_r in range(3):
                R_m[idx_r, perm[idx_r]] = sgns[idx_r]
            U_m = np.zeros((3, 3))
            for a_i, (p1, p2) in enumerate(pairs_oh):
                for b_i, (q1, q2) in enumerate(pairs_oh):
                    U_m[a_i, b_i] = R_m[p1, q1]*R_m[p2, q2] + R_m[p1, q2]*R_m[p2, q1]
            Oh_mats.append((R_m, U_m))

    def orbit_sum_oh(d0, C0, w_pt):
        d0 = np.array(d0, float); d0 /= np.linalg.norm(d0)
        seen = {}
        for R_m, U_m in Oh_mats:
            dp = R_m @ d0; key = tuple(np.round(dp, 6))
            if key not in seen:
                seen[key] = (dp, U_m @ C0 @ U_m.T)
        return list(seen.values()), w_pt

    idx_2Py14 = np.where((E_od14 > 2.145) & (E_od14 < 2.150))[0]
    i0_2s14, i1_2s14, _ = grp_map14["2S_y_ortho(G5+)"]
    iq_lo1 = int(np.argmin(np.abs(q_grid - 0.037)))
    iq_lo2 = int(np.argmin(np.abs(q_grid - 0.080)))

    # True state-resolved bare multiband effective masses M_avg(nu') on sp14 (even & odd bound n<=3 multiplets < 2.165 eV)
    H1_z_oe6 = np.zeros((ns_o14*6, ns_e14*6), dtype=complex)
    for a in range(3):
        M_az = (a_std / m_e if a == 2 else 0.0)*Id6 - 2.0*g_std*ho["W"][a][2]
        H1_z_oe6 += np.kron(sp14.p_cart[a][np.ix_(od_sp14, ev_sp14)], M_az)
    M2_z6 = (a_std**2 / (2.0*m_e))*Id6 + (g_std**2)*ho["W"][2][2]
    V_ev_s = vec_ev14.reshape(ns_e14*6, 2, -1)
    H1_oe_sq = np.abs(vec_od14_H @ (H1_z_oe6 @ V_ev_s[:, 0, :]))**2 + np.abs(vec_od14_H @ (H1_z_oe6 @ V_ev_s[:, 1, :]))**2
    V_od_rs = vec_od14.reshape(ns_o14, 6, -1)
    m2_od14 = np.real(np.einsum("sia,ij,sja->a", V_od_rs.conj(), M2_z6, V_od_rs))
    V_ev_rs12 = vec_ev14.reshape(ns_e14, 6, 2, -1)
    m2_ev14 = np.real(np.einsum("sika,ij,sjka->a", V_ev_rs12.conj(), M2_z6, V_ev_rs12))

    def _grp_below(E_arr, E_cut=2.165, tol=1e-4):
        gs, ii_g = [], 0
        while ii_g < len(E_arr) and E_arr[ii_g] < E_cut:
            jj_g = ii_g + 1
            while jj_g < len(E_arr) and abs(E_arr[jj_g] - E_arr[ii_g]) < tol:
                jj_g += 1
            gs.append((ii_g, jj_g)); ii_g = jj_g
        return gs

    M_ev_state = np.full(len(ev_ev14), M_band)
    for (g0, g1_) in _grp_below(E_ev14, 2.165):
        lam_e = m2_ev14[g0:g1_] + np.sum(H1_oe_sq[:, g0:g1_].T / (ev_ev14[g0:g1_, None] - ev_od14[None, :]), axis=1)
        M_ev_state[g0:g1_] = 0.5 / float(np.mean(lam_e))
    M_od_state = np.full(len(ev_od14), M_band)
    od_bound_info = []
    for (g0, g1_) in _grp_below(E_od14, 2.165):
        lam_o = m2_od14[g0:g1_] + 0.5 * np.sum(H1_oe_sq[g0:g1_, :] / (ev_od14[g0:g1_, None] - ev_ev14[None, :]), axis=1)
        Mo_avg = 0.5 / float(np.mean(lam_o))
        M_od_state[g0:g1_] = Mo_avg
        od_bound_info.append((g0, g1_, float(np.mean(E_od14[g0:g1_])), float(np.mean(lam_o))*AU_TO_1E14, Mo_avg))
    # Cross-check even sp14 masses against nmax=16 baseline (<1.2%) & print odd 2P_y, 3P_y bare multiband masses
    assert abs(M_ev_state[grp_map14["1S_y_ortho(G5+)"][0]] - res_B["states"]["1S_y_ortho(G5+)"]["M_avg"]) < 0.01
    assert abs(M_ev_state[grp_map14["2S_y_ortho(G5+)"][0]] - res_B["states"]["2S_y_ortho(G5+)"]["M_avg"]) < 0.01
    assert abs(M_ev_state[grp_map14["1S_g_ortho(G5+)"][0]] - res_B["states"]["1S_g_ortho(G5+)"]["M_avg"]) < 0.015
    print("  Bare multiband odd-parity virtual masses on sp14 (2P_y, 3P_y < 2.165 eV; n>=4 & continuum -> M_band=1.558 m0):")
    for g0, g1_, Eo, D1o, Mo in od_bound_info:
        print(f"    od[{g0:2d}:{g1_:2d}] (deg6={g1_-g0}): E={Eo:.5f} eV | D1={D1o:.4f} | M_avg={Mo:.4f} m0 ({100*(Mo/M_band-1):+.1f}% vs M_band)")
    assert abs(od_bound_info[0][4] - 1.7186) < 0.005 and abs(od_bound_info[1][4] - 1.7345) < 0.005
    assert abs(od_bound_info[2][4] - 1.4695) < 0.005 and abs(od_bound_info[3][4] - 1.6300) < 0.005

    pol_summary = {}
    max_sym_intra = 0.0
    print("  Complete multiband Cu2O polaron breakdown (sp14: n_ev=1968, 2*n_od=2580; applied to nmax=16 baseline bare masses):")
    for nm in pol_names:
        i0, i1, Em_au = grp_map14[nm]
        deg = i1 - i0
        st_b = res_B["states"][nm]
        M_bare_avg = st_b["M_avg"]
        V_nu = vec_ev14[:, i0:i1].reshape(ns_e14, 12, deg)
        if deg == 3:
            psi0 = np.einsum("k,kam->am", U0_14p, V_nu[sl0_ev14])
            V_cart = np.zeros_like(V_nu)
            for ic, comp in enumerate(("yz", "zx", "xy")):
                amp = np.array([ho["singlet_cart"][comp].conj() @ psi0[:, m] for m in range(3)])
                V_cart[:, :, ic] = np.einsum("sam,m->sa", V_nu, amp.conj() / np.linalg.norm(amp))
            V_use = V_cart
        else:
            V_use = V_nu

        ov_ev_z, ov_od_z = apply_rho_blas(sp14, ev_sp14, od_sp14, rho_001, V_use, vec_ev14_H, vec_od14_H)
        ov_ev_2, ov_od_2 = apply_rho_blas(sp14, ev_sp14, od_sp14, rho_110, V_use, vec_ev14_H, vec_od14_H)
        ov_ev_3, ov_od_3 = apply_rho_blas(sp14, ev_sp14, od_sp14, rho_111, V_use, vec_ev14_H, vec_od14_H)
        # Exact Lebedev-26 spherical average (weights 6/21=2/7, 12*4/105=16/35, 8*9/280=9/35; exact for L<=7!)
        M2_ev = ((2.0/7.0)*np.mean(np.abs(ov_ev_z)**2, axis=2)
                 + (16.0/35.0)*np.mean(np.abs(ov_ev_2)**2, axis=2)
                 + (9.0/35.0)*np.mean(np.abs(ov_ev_3)**2, axis=2))
        M2_od = ((2.0/7.0)*np.mean(np.sum(np.abs(ov_od_z)**2, axis=2), axis=2)
                 + (16.0/35.0)*np.mean(np.sum(np.abs(ov_od_2)**2, axis=2), axis=2)
                 + (9.0/35.0)*np.mean(np.sum(np.abs(ov_od_3)**2, axis=2), axis=2))

        # Exact spherical completeness sum rule S_exact(q) = 2 - 2 <j0(qr)> & free-recoil continuum tail
        num_sum = np.sum(M2_ev, axis=1) + np.sum(M2_od, axis=1)
        j0_exp = np.zeros(n_q)
        for (L, M_l) in sp14.LM_list:
            if L % 2 != 0:
                continue
            sl = sp14.LM_slice[(L, M_l)]
            loc_idx = np.array([ev_pos14[g] for g in range(sl.start, sl.stop)])
            v_blk = V_use[loc_idx]
            rho_mat = np.einsum("iam,jam->ij", v_blk.conj(), v_blk) / deg
            j0_exp += np.real(np.einsum("qij,ij->q", J0_rad14[L], rho_mat))
        exact_sum = 2.0 - 2.0 * j0_exp
        assert float(np.max(num_sum / np.maximum(exact_sum, 1e-12))) < 1.0005, f"Sum rule exceeded 1 on {nm}"
        E_b_au = max(0.0, -Em_au)

        # Exact neutrality symmetry check at alpha_cm = gamma_cm = 0.5
        ov_ev_s, ov_od_s = apply_rho_blas(sp14, ev_sp14, od_sp14, rho_001_sym, V_use, vec_ev14_H, vec_od14_H)
        sym_in = float(np.max(np.abs(ov_ev_s[:, i0:i1, :])))
        max_sym_intra = max(max_sym_intra, sym_in)
        assert sym_in < 1e-13, f"Neutrality violation on {nm}: {sym_in}"
        M2_ev_s = np.mean(np.abs(ov_ev_s)**2, axis=2)
        M2_od_s = np.mean(np.sum(np.abs(ov_od_s)**2, axis=2), axis=2)

        def eval_1d_bk(M2e, M2o, M_vp_inter, M_vp_intra, include_cZ=False, eta_au=0.0):
            tot = {k: 0.0 for k in ("LO1", "LO2", "intra", "bnd", "2Py", "2Sy", "cont", "open", "tail", "clos", "cZ", "z_tot", "Gamma", "dE")}
            ns_loc = np.sum(M2e, axis=1) + np.sum(M2o, axis=1)
            Sm_loc = np.maximum(0.0, exact_sum - ns_loc)
            if isinstance(M_vp_inter, tuple):
                M_e_vec, M_o_vec, M_tail_val = M_vp_inter
            else:
                M_e_vec = np.full(len(ev_ev14), M_vp_inter)
                M_o_vec = np.full(len(ev_od14), M_vp_inter)
                M_tail_val = M_vp_inter
            for m_nm, w_l, ie_l in lo_modes:
                pref = w_l * ie_l / np.pi
                for M2_x, E_x, is_ev, M_vec in [(M2e, ev_ev14, True, M_e_vec), (M2o, ev_od14, False, M_o_vec)]:
                    dE_w = (E_x - Em_au) + w_l
                    mk_in = np.zeros(len(E_x), dtype=bool)
                    if is_ev:
                        mk_in[i0:i1] = True
                    M_arr_x = np.where(mk_in, M_vp_intra, M_vec)
                    closed = dE_w > 0.0
                    c_arr = np.zeros(len(E_x)); e_arr = np.zeros(len(E_x)); g_arr = np.zeros(len(E_x)); z_arr = np.zeros(len(E_x))
                    if np.any(closed):
                        Mc = M_arr_x[closed]
                        D0 = dE_w[None, closed] + (q_grid[:, None]**2)/(2.0*Mc[None, :])
                        c_arr[closed] = -pref * ((dq * q_grid**2) @ (M2_x[:, closed] / (D0**3))) / (3.0*Mc**2)
                        e_arr[closed] = -pref * (dq @ (M2_x[:, closed] / D0))
                        if include_cZ:
                            z_arr[closed] = pref * (dq @ (M2_x[:, closed] / (D0**2)))
                    for ip in np.where(~closed)[0]:
                        if np.max(M2_x[:, ip]) < 1e-12:
                            continue
                        e0, cr, zh, gm = eval_open_hfp(q_grid, dq, M2_x[:, ip], dE_w[ip], float(M_arr_x[ip]), eta_au)
                        e_arr[ip] = pref*e0; c_arr[ip] = pref*cr; z_arr[ip] = pref*zh; g_arr[ip] = pref*gm
                    tot[m_nm] += float(np.sum(c_arr))
                    tot["dE"] += float(np.sum(e_arr))
                    tot["Gamma"] += float(np.sum(g_arr))
                    if include_cZ:
                        cz_arr = 0.5 * (1.0/M_arr_x - 1.0/M_bare_avg) * z_arr
                        tot["cZ"] += float(np.sum(cz_arr))
                        tot["z_tot"] += float(np.sum(z_arr[~mk_in]))
                    op = ~closed
                    tot["open"] += float(np.sum(c_arr[op]))
                    if is_ev:
                        tot["intra"] += float(np.sum(c_arr[mk_in]))
                        tot["bnd"] += float(np.sum(c_arr[(~op) & (~mk_in) & (E_x < 0.0)]))
                        tot["cont"] += float(np.sum(c_arr[(~op) & (E_x >= 0.0)]))
                        tot["2Sy"] += float(np.sum(c_arr[i0_2s14:i1_2s14]))
                    else:
                        tot["bnd"] += float(np.sum(c_arr[(~op) & (E_x < 0.0)]))
                        tot["cont"] += float(np.sum(c_arr[(~op) & (E_x >= 0.0)]))
                        tot["2Py"] += float(np.sum(c_arr[idx_2Py14]))
                De_q = E_b_au + (q_grid**2)/(2.0*m_e) + w_l
                Dh_q = E_b_au + (q_grid**2)/(2.0*m_h_band) + w_l
                ct = -pref * (1.0/(3.0*M_tail_val**2)) * float(np.sum(dq*(q_grid**2)*0.5*Sm_loc*(1.0/De_q**3 + 1.0/Dh_q**3)))
                tot["tail"] += ct; tot[m_nm] += ct
                tot["clos"] += -pref * (1.0/(3.0*M_tail_val**2)) * float(np.sum(dq*(q_grid**2)*0.5*exact_sum*(1.0/De_q**3 + 1.0/Dh_q**3)))
                if include_cZ:
                    zt = pref * float(np.sum(dq * 0.5 * Sm_loc * (1.0/De_q**2 + 1.0/Dh_q**2)))
                    tot["z_tot"] += zt
                    tot["cZ"] += 0.5 * (1.0/M_tail_val - 1.0/M_bare_avg) * zt
            return tot

        # Primary algebraically self-consistent equal-mass RS2 baseline (M_vp = M_nu => c_Z == 0 identically!)
        bk       = eval_1d_bk(M2_ev, M2_od, M_bare_avg, M_bare_avg, False, 0.0)
        bk_sym   = eval_1d_bk(M2_ev_s, M2_od_s, M_bare_avg, M_bare_avg, False, 0.0)
        bk_eta   = eval_1d_bk(M2_ev, M2_od, M_bare_avg, M_bare_avg, False, 0.5e-3 / HARTREE_EV)
        # Recoil-mass sensitivity controls: (a) uniform M_band + cZ, and (b) true state-resolved multiband M_nu' + cZ!
        bk_mb_cZ = eval_1d_bk(M2_ev, M2_od, M_band, M_bare_avg, True, 0.0)
        bk_st_cZ = eval_1d_bk(M2_ev, M2_od, (M_ev_state, M_od_state, M_band), M_bare_avg, True, 0.0)

        c_tot   = bk["LO1"] + bk["LO2"]
        c_sym   = bk_sym["LO1"] + bk_sym["LO2"]
        c_eta   = bk_eta["LO1"] + bk_eta["LO2"]
        c_mb_cR = bk_mb_cZ["LO1"] + bk_mb_cZ["LO2"]
        c_mb_nt = c_mb_cR + bk_mb_cZ["cZ"]
        c_st_cR = bk_st_cZ["LO1"] + bk_st_cZ["LO2"]
        c_st_nt = c_st_cR + bk_st_cZ["cZ"]
        dM_1d    = M_bare_avg / (1.0 + 2.0*M_bare_avg*c_tot) - M_bare_avg
        dM_sym   = M_bare_avg / (1.0 + 2.0*M_bare_avg*c_sym) - M_bare_avg
        dM_eta   = M_bare_avg / (1.0 + 2.0*M_bare_avg*c_eta) - M_bare_avg
        dM_clos  = M_bare_avg / (1.0 + 2.0*M_bare_avg*bk["clos"]) - M_bare_avg
        dM_mb_cZ = M_bare_avg / (1.0 + 2.0*M_bare_avg*c_mb_nt) - M_bare_avg
        dM_mb_cR = M_bare_avg / (1.0 + 2.0*M_bare_avg*c_mb_cR) - M_bare_avg
        dM_st_cZ = M_bare_avg / (1.0 + 2.0*M_bare_avg*c_st_nt) - M_bare_avg
        dM_st_cR = M_bare_avg / (1.0 + 2.0*M_bare_avg*c_st_cR) - M_bare_avg
        fac_m = -2.0 * (M_bare_avg**2)
        dM_bscale = -2.0 * (M_band**2) * c_mb_cR

        if deg == 3:
            def eval_C_dir(rho_rep, ov_pair=None):
                ov_e, ov_o = apply_rho_blas(sp14, ev_sp14, od_sp14, rho_rep, V_use, vec_ev14_H, vec_od14_H) if ov_pair is None else ov_pair
                C_mat = np.zeros((3, 3), dtype=complex)
                for _, w_l, ie_l in lo_modes:
                    pref = w_l * ie_l / np.pi
                    for ov_x, E_x, is_od in [(ov_e, ev_ev14, False), (ov_o, ev_od14, True)]:
                        dE_w = (E_x - Em_au) + w_l
                        closed = dE_w > 0.0
                        if np.any(closed):
                            D0 = dE_w[None, closed] + (q_grid[:, None]**2)/(2.0*M_bare_avg)
                            W_qp = -(pref / (3.0*M_bare_avg**2)) * ((dq * q_grid**2)[:, None] / (D0**3))
                            if not is_od:
                                ox = ov_x[:, closed, :]
                                C_mat += np.einsum("qp,qpa,qpb->ab", W_qp, ox.conj(), ox, optimize=True)
                            else:
                                ox = ov_x[:, closed, :, :]
                                C_mat += np.einsum("qp,qpsa,qpsb->ab", W_qp, ox.conj(), ox, optimize=True)
                        for ip in np.where(~closed)[0]:
                            G_q = (np.einsum("qa,qb->qab", ov_x[:, ip, :].conj(), ov_x[:, ip, :]) if not is_od
                                   else np.einsum("qsa,qsb->qab", ov_x[:, ip, :, :].conj(), ov_x[:, ip, :, :]))
                            if np.max(np.abs(G_q)) < 1e-12:
                                continue
                            for a_i in range(3):
                                for b_i in range(3):
                                    if np.max(np.abs(G_q[:, a_i, b_i])) < 1e-12:
                                        continue
                                    _, cr_r, _, _ = eval_open_hfp(q_grid, dq, np.real(G_q[:, a_i, b_i]), dE_w[ip], M_bare_avg, 0.0)
                                    C_mat[a_i, b_i] += pref * cr_r
                return np.real(0.5*(C_mat + C_mat.T.conj()))

            C001 = eval_C_dir(rho_001, (ov_ev_z, ov_od_z))
            C110 = eval_C_dir(rho_110, (ov_ev_2, ov_od_2))
            C111 = eval_C_dir(rho_111, (ov_ev_3, ov_od_3))
            orbs = [orbit_sum_oh([0,0,1], C001, 1.0/21.0),
                    orbit_sum_oh([1,1,0], C110, 4.0/105.0),
                    orbit_sum_oh([1,1,1], C111, 9.0/280.0)]
            def dH_pol(kh):
                kh = np.array(kh, float); kh /= np.linalg.norm(kh)
                return sum(w_pt * 3.0 * (float(np.dot(kh, dp))**2) * Cp for pts, w_pt in orbs for dp, Cp in pts) * AU_TO_1E14
            H001, H110, H111 = dH_pol([0,0,1]), dH_pol([1,1,0]), dH_pol([1,1,1])
            dD1_b = float(np.trace(H001) / 3.0)
            dD3   = float((H001[2,2] - H001[0,0]) / 3.0)
            dD5   = float(3.0 * H111[0,1])
            err110_p = float(np.max(np.abs(np.sort([dD1_b-dD3, dD1_b+0.5*dD3-0.5*dD5, dD1_b+0.5*dD3+0.5*dD5]) - np.sort(np.linalg.eigvalsh(H110)))))
            assert err110_p < 1e-12, f"Polaron cubic [110] err: {err110_p}"
            dD1 = dD1_b + bk["tail"] * AU_TO_1E14
            assert abs(dD1 - c_tot * AU_TO_1E14) < 1e-10, f"Leb26 trace consistency: {dD1} vs {c_tot*AU_TO_1E14}"
            cm_fr = cubic_triplet_masses(st_b["D1"] + dD1, st_b["D3"] + dD3, st_b["D5"] + dD5)
            pol_summary[nm] = {"dD1": dD1, "dD3": dD3, "dD5": dD5, "err110": err110_p, "cm": cm_fr,
                               "bk": bk, "bk_mb_cZ": bk_mb_cZ, "bk_st_cZ": bk_st_cZ, "dM_sym": dM_sym,
                               "dM_mb_cZ": dM_mb_cZ, "dM_mb_cR": dM_mb_cR, "dM_st_cZ": dM_st_cZ, "dM_st_cR": dM_st_cR,
                               "dM_eta": dM_eta, "dM_clos": dM_clos}
            print(f"    {nm:16s} | S(q1,q2)=({num_sum[iq_lo1]/exact_sum[iq_lo1]:.3f},{num_sum[iq_lo2]/exact_sum[iq_lo2]:.3f}) | "
                  f"dD=({dD1:+.5f},{dD3:+.5f},{dD5:+.5f}) [110 err={err110_p:.1e}]")
            print(f"      3D Dressed: M_avg {M_bare_avg:.3f}->{cm_fr['M_avg']:.3f} ({cm_fr['M_avg']-M_bare_avg:+.4f}, {100*(cm_fr['M_avg']/M_bare_avg-1):+.2f}%), "
                  f"M_DOS {st_b['M_dos']:.3f}->{cm_fr['M_dos']:.3f} ({cm_fr['M_dos']-st_b['M_dos']:+.4f}, {100*(cm_fr['M_dos']/st_b['M_dos']-1):+.2f}%)")
            print(f"      Branches  : [001] G5:{st_b['M001_G5']:.3f}->{cm_fr['M001_G5']:.3f}, G4:{st_b['M001_G4']:.3f}->{cm_fr['M001_G4']:.3f} | "
                  f"[110] G1:{cm_fr['M110_G1']:.3f},G4:{cm_fr['M110_G4']:.3f},G3:{cm_fr['M110_G3']:.3f} | "
                  f"[111] G3:{st_b['M111_G3']:.3f}->{cm_fr['M111_G3']:.3f}, G1:{st_b['M111_G1']:.3f}->{cm_fr['M111_G1']:.3f}")
        else:
            dD1 = c_tot * AU_TO_1E14
            M_fr = M_bare_avg + dM_1d
            pol_summary[nm] = {"dD1": dD1, "M_avg": M_fr, "bk": bk, "bk_mb_cZ": bk_mb_cZ, "bk_st_cZ": bk_st_cZ,
                               "dM_sym": dM_sym, "dM_mb_cZ": dM_mb_cZ, "dM_mb_cR": dM_mb_cR,
                               "dM_st_cZ": dM_st_cZ, "dM_st_cR": dM_st_cR, "dM_eta": dM_eta, "dM_clos": dM_clos}
            print(f"    {nm:16s} | S(q1,q2)=({num_sum[iq_lo1]/exact_sum[iq_lo1]:.3f},{num_sum[iq_lo2]/exact_sum[iq_lo2]:.3f}) | "
                  f"dD1={dD1:+.5f} | M_avg {M_bare_avg:.3f}->{M_fr:.3f} ({dM_1d:+.4f}, {100*dM_1d/M_bare_avg:+.2f}%)")
        print(f"      Breakdown : LO1={fac_m*bk['LO1']:+.4f}, LO2={fac_m*bk['LO2']:+.4f} | intra={fac_m*bk['intra']:+.4f} (sym0), "
              f"bnd={fac_m*bk['bnd']:+.4f} (2Py={fac_m*bk['2Py']:+.4f}, 2Sy={fac_m*bk['2Sy']:+.4f}), "
              f"cont+tail={fac_m*(bk['cont']+bk['tail']):+.4f} (tail={fac_m*bk['tail']:+.4f}), open={fac_m*bk['open']:+.4f}")
        print(f"      Controls  : state-M+cZ={dM_st_cZ:+.4f} (cR={dM_st_cR:+.4f}, cZ={fac_m*bk_st_cZ['cZ']:+.4f}), "
              f"Mband+cZ={dM_mb_cZ:+.4f} (z={bk_mb_cZ['z_tot']:.3f}), Mband-cR={dM_mb_cR:+.4f} (bscale={dM_bscale:+.4f}), "
              f"closure={dM_clos:+.4f}, sym(a=g=0.5)={dM_sym:+.4f}, eta=0.5meV={dM_eta:+.4f}, Gamma_LO={bk['Gamma']*HARTREE_EV*1e3:.3f} meV")

    # Live basis-convergence check inside verify.py: sp12 (nmax=12, Lmax=4) vs sp14 (nmax=14, Lmax=5)
    od_sp12 = np.array([i for (L, M) in sp12.LM_list if L % 2 == 1
                        for i in range(sp12.LM_slice[(L, M)].start, sp12.LM_slice[(L, M)].stop)])
    ns_o12 = len(od_sp12)
    H0_o12 = H0_12.reshape(sp12.n_spatial, 6, sp12.n_spatial, 6)[np.ix_(od_sp12, range(6), od_sp12, range(6))].reshape(ns_o12*6, ns_o12*6)
    sec_o12 = (np.rint(sp12.M_arr[od_sp12, None] + HOLE_JZ[None, :] - 0.5).astype(int) % 4).ravel()
    H_e12_cal = H0_e12_12 - (V0_12/HARTREE_EV)*DId_e12 + (J0_12/HARTREE_EV)*DPs_e12
    ev_ev12, vec_ev12, _ = diag_c4z_blocks(H_e12_cal, sec_e12, k_per_sector=None)
    ev_od12, vec_od12, _ = diag_c4z_blocks(H0_o12, sec_o12, k_per_sector=None)
    E_ev12 = PARAMS["Eg_2017b"] + ev_ev12 * HARTREE_EV
    grps12, ii = [], 0
    while len(grps12) < 6 and ii < len(E_ev12):
        jj = ii + 1
        while jj < len(E_ev12) and abs(E_ev12[jj] - E_ev12[ii]) < 1e-4:
            jj += 1
        grps12.append((ii, jj)); ii = jj
    grp_map12 = {nm: (i0, i1, float(np.mean(ev_ev12[i0:i1]))) for (i0, i1), nm in zip(grps12, pol_names)}
    rho12_z, rc12 = build_rho_dir_fast(sp12, q_grid, [0, 0, 1], a_std, g_std)
    rho12_2, _    = build_rho_dir_fast(sp12, q_grid, [1, 1, 0], a_std, g_std, rad_tens_cache=rc12)
    rho12_3, _    = build_rho_dir_fast(sp12, q_grid, [1, 1, 1], a_std, g_std, rad_tens_cache=rc12)
    ev_pos12 = {g: loc for loc, g in enumerate(ev_sp12)}
    r_gl12 = 0.5 * sp12.alpha * sp12.x_gl
    jac_r2_12 = (0.5 * sp12.alpha)**3 * (sp12.x_gl**2) * sp12.w_gl
    j0_q12 = spherical_jn(0, q_grid[:, None] * r_gl12[None, :])
    J0_rad12 = {L: np.einsum("ik,qk,jk->qij", sp12.U_tilde[L]*jac_r2_12[None,:], j0_q12, sp12.U_tilde[L], optimize=True)
                for L in sp12.N_per_L if L % 2 == 0}
    conv12_diffs = {}
    for nm in ("1S_y_ortho(G5+)", "2S_y_ortho(G5+)", "1S_g_ortho(G5+)"):
        i0, i1, Em12 = grp_map12[nm]; M_nu = res_B["states"][nm]["M_avg"]
        V12 = vec_ev12[:, i0:i1].reshape(ns_e12, 12, 3)
        oe_z, oo_z = apply_rho_blas(sp12, ev_sp12, od_sp12, rho12_z, V12, vec_ev12.T.conj(), vec_od12.T.conj())
        oe_2, oo_2 = apply_rho_blas(sp12, ev_sp12, od_sp12, rho12_2, V12, vec_ev12.T.conj(), vec_od12.T.conj())
        oe_3, oo_3 = apply_rho_blas(sp12, ev_sp12, od_sp12, rho12_3, V12, vec_ev12.T.conj(), vec_od12.T.conj())
        M2e12 = ((2.0/7.0)*np.mean(np.abs(oe_z)**2, axis=2) + (16.0/35.0)*np.mean(np.abs(oe_2)**2, axis=2) + (9.0/35.0)*np.mean(np.abs(oe_3)**2, axis=2))
        M2o12 = ((2.0/7.0)*np.mean(np.sum(np.abs(oo_z)**2, axis=2), axis=2) + (16.0/35.0)*np.mean(np.sum(np.abs(oo_2)**2, axis=2), axis=2) + (9.0/35.0)*np.mean(np.sum(np.abs(oo_3)**2, axis=2), axis=2))
        j0_e12 = np.zeros(n_q)
        for (L, M_l) in sp12.LM_list:
            if L % 2 != 0: continue
            sl = sp12.LM_slice[(L, M_l)]
            loc = np.array([ev_pos12[g] for g in range(sl.start, sl.stop)])
            vb = V12[loc]; rm = np.einsum("iam,jam->ij", vb.conj(), vb) / 3.0
            j0_e12 += np.real(np.einsum("qij,ij->q", J0_rad12[L], rm))
        ex12 = 2.0 - 2.0 * j0_e12; Sm12 = np.maximum(0.0, ex12 - (np.sum(M2e12, axis=1) + np.sum(M2o12, axis=1)))
        Eb12 = max(0.0, -Em12); c12 = 0.0
        for _, w_l, ie_l in lo_modes:
            pref = w_l * ie_l / np.pi
            for M2x, Ex in [(M2e12, ev_ev12), (M2o12, ev_od12)]:
                dEw = (Ex - Em12) + w_l; cl = dEw > 0.0
                if np.any(cl):
                    D0 = dEw[None, cl] + (q_grid[:, None]**2)/(2.0*M_nu)
                    c12 += -pref * float(np.sum((dq * q_grid**2) @ (M2x[:, cl] / (D0**3)))) / (3.0*M_nu**2)
                for ip in np.where(~cl)[0]:
                    if np.max(M2x[:, ip]) < 1e-12: continue
                    _, cr, _, _ = eval_open_hfp(q_grid, dq, M2x[:, ip], dEw[ip], M_nu, 0.0)
                    c12 += pref * cr
            De_q = Eb12 + (q_grid**2)/(2.0*m_e) + w_l; Dh_q = Eb12 + (q_grid**2)/(2.0*m_h_band) + w_l
            c12 += -pref * (1.0/(3.0*M_nu**2)) * float(np.sum(dq*(q_grid**2)*0.5*Sm12*(1.0/De_q**3 + 1.0/Dh_q**3)))
        dD1_12 = c12 * AU_TO_1E14; dD1_14 = pol_summary[nm]["dD1"]
        conv12_diffs[nm] = (dD1_12, dD1_14, 100.0 * abs(dD1_14 - dD1_12) / abs(dD1_14))
    max_conv12 = max(v_[2] for v_ in conv12_diffs.values())
    assert max_conv12 < 3.0, f"sp12->sp14 convergence diff too large: {max_conv12}%"
    print("  [PASS] Live basis convergence check sp12 (nmax=12, L<=4) -> sp14 (nmax=14, L<=5) on dD1 (self-M):")
    print("         " + " | ".join(f"{nm[:4]}: {v_[0]:+.5f}->{v_[1]:+.5f} ({v_[2]:.2f}%)" for nm, v_ in conv12_diffs.items()))

    # Physical assertions for Section 7 (self-consistent equal-mass RS2 baseline, c_Z == 0):
    p1y = pol_summary["1S_y_ortho(G5+)"]; p2s = pol_summary["2S_y_ortho(G5+)"]; p1g = pol_summary["1S_g_ortho(G5+)"]
    dM_1y_dos = p1y["cm"]["M_dos"] - s1y["M_dos"]
    dM_2s_dos = p2s["cm"]["M_dos"] - s2o["M_dos"]
    dM_1g_dos = p1g["cm"]["M_dos"] - s1g["M_dos"]
    frac_1y = dM_1y_dos / s1y["M_dos"]
    frac_2s = dM_2s_dos / s2o["M_dos"]
    frac_1g = dM_1g_dos / s1g["M_dos"]
    gap_1y_exp = SSN["M_1Sy"] - s1y["M_dos"]
    assert max_sym_intra < 1e-13
    assert 0.015 < dM_1y_dos < 0.030 and dM_1y_dos / gap_1y_exp < 0.07
    assert frac_2s > 4.5 * frac_1y and frac_1g > 5.5 * frac_1y
    assert p2s["cm"]["M_dos"] > p1g["cm"]["M_dos"] and (p2s["cm"]["M_dos"] - p1g["cm"]["M_dos"]) > 0.49
    assert p1g["dD3"] > +0.005 and p1g["dD5"] < -0.008
    # State-resolved multiband recoil control assertions (2Sy > 1Sg preserved, 1Sy quenched, 1Sg state-M matches self-M within 10%!)
    M2s_st = s2o["M_avg"] + p2s["dM_st_cZ"]; M1g_st = s1g["M_avg"] + p1g["dM_st_cZ"]
    assert 0.010 < p1y["dM_st_cZ"] < 0.016 and 0.030 < p2s["dM_st_cZ"] < 0.045 and 0.075 < p1g["dM_st_cZ"] < 0.090
    assert M2s_st > M1g_st and (M2s_st - M1g_st) > 0.44
    print(f"  [PASS] State-resolved multiband recoil (state-M+cZ): dM_avg 1S_y={p1y['dM_st_cZ']:+.4f}, 2S_y={p2s['dM_st_cZ']:+.4f}, "
          f"1S_g={p1g['dM_st_cZ']:+.4f} m0 (M_avg {M2s_st:.3f} > {M1g_st:.3f} m0, gap {M2s_st-M1g_st:+.3f} m0; 1S_g within {100*abs(p1g['dM_st_cZ']-(p1g['cm']['M_avg']-s1g['M_avg']))/(p1g['cm']['M_avg']-s1g['M_avg']):.1f}% of self-M)")
    print(f"  [PASS] Neutrality check at a_cm=g_cm=0.5: max intraband |<nu|rho|nu>| = {max_sym_intra:.2e} (<1e-13)")
    print(f"  [PASS] Uniform polaron scaling falsified (self-M RS2, c_Z=0): 1S_y dM_DOS={dM_1y_dos:+.4f} m0 (+{100*frac_1y:.2f}%, only {100*dM_1y_dos/gap_1y_exp:.1f}% of the 2.235->2.61 m0 gap!),")
    print(f"         vs 2S_y dM_DOS={dM_2s_dos:+.4f} m0 (+{100*frac_2s:.2f}%, {frac_2s/frac_1y:.1f}x larger) and 1S_g dM_DOS={dM_1g_dos:+.4f} m0 (+{100*frac_1g:.2f}%, {frac_1g/frac_1y:.1f}x larger)!")
    print(f"  [PASS] Hierarchy inversion PRESERVED: M_DOS^Fr(2S_y)={p2s['cm']['M_dos']:.3f} > M_DOS^Fr(1S_g)={p1g['cm']['M_dos']:.3f} m0 (gap {s2o['M_dos']-s1g['M_dos']:.3f}->{p2s['cm']['M_dos']-p1g['cm']['M_dos']:.3f} m0; Mband+cZ also preserves 2Sy>1Sg)!")
    print(f"  [PASS] Quadrupole-induced inverted anisotropic polaron shift on 1S_g: dD3={p1g['dD3']:+.5f} > 0, dD5={p1g['dD5']:+.5f} < 0")

    # 7c. Updated polarized Raman shifts comparing Bare -> State-Dependent 3D Frohlich -> Empirical eta_pol=1.168
    print("  Updated dW=10.0 meV 2-LA Raman bracket (Bare / State-Dependent 3D Frohlich / Empirical 1S_y-scaled eta=1.168):")
    ram_fr = {}
    for skey, slbl, blist in [
        ("1S_y_ortho(G5+)", "1S_y(G5+)", [("M001_G5","[001] G5*"), ("M001_G4","[001] G4 "), ("M111_G3","[111] G3*")]),
        ("2S_y_ortho(G5+)", "2S_y(G5+)", [("M001_G5","[001] G5*"), ("M001_G4","[001] G4 "), ("M111_G3","[111] G3*"), ("M111_G1","[111] G1 ")]),
        ("1S_g_ortho(G5+)", "1S_g(G5+)", [("M001_G4","[001] G4 "), ("M001_G5","[001] G5*"), ("M111_G3","[111] G3*"), ("M111_G1","[111] G1 ")]),
    ]:
        st_b = res_B["states"][skey]
        cm_f = pol_summary[skey]["cm"]
        for mkey, blbl in blist:
            dk = blbl[:5]
            _, d2_b, d1_b, dg_b = raman_parabolic_shifts(st_b[mkey], v_ac[dk]["LA"], 10.0, st_b["E_eV"])
            _, d2_f, d1_f, dg_f = raman_parabolic_shifts(cm_f[mkey], v_ac[dk]["LA"], 10.0, st_b["E_eV"])
            _, d2_e, d1_e, dg_e = raman_parabolic_shifts(st_b[mkey]*eta_pol, v_ac[dk]["LA"], 10.0, st_b["E_eV"])
            ram_fr[(skey, mkey)] = (d2_b, d2_f, d2_e)
            print(f"    {slbl} {blbl} (M={st_b[mkey]:.3f}/{cm_f[mkey]:.3f}/{st_b[mkey]*eta_pol:.3f}): "
                  f"2-LA={d2_b:.3f} / {d2_f:.3f} ({d2_f/MEV_PER_CM1:4.1f}cm-1) / {d2_e:.3f} meV | 1-LA_Fr={d1_f:.3f}, 2G3-+LA_Fr={dg_f:.3f}")

    spl_2s_fr = ram_fr[("2S_y_ortho(G5+)", "M001_G4")][1] - ram_fr[("2S_y_ortho(G5+)", "M001_G5")][1]
    spl_1g_fr = ram_fr[("1S_g_ortho(G5+)", "M001_G4")][1] - ram_fr[("1S_g_ortho(G5+)", "M001_G5")][1]
    qsl_2s_fr = ram_fr[("2S_y_ortho(G5+)", "M111_G3")][1] - ram_fr[("2S_y_ortho(G5+)", "M001_G5")][1]
    qsl_1g_fr = ram_fr[("1S_g_ortho(G5+)", "M111_G3")][1] - ram_fr[("1S_g_ortho(G5+)", "M001_G5")][1]
    eta_fr_2s = p2s["cm"]["M_dos"] / s2o["M_dos"]
    dWc_001_fr = float(spl_001["2S_y [001] G4"][0](Kc_001)) / eta_fr_2s + hv_001 * Kc_001
    dWc_111_fr = float(s111_G1(Kc_111)) / eta_fr_2s + hv_111 * Kc_111
    assert spl_2s_fr > +0.85 and spl_1g_fr < -0.75 and qsl_2s_fr > +0.34 and qsl_1g_fr < -0.40
    print(f"  [PASS] Raman discriminators sharpened under 3D Frohlich dressing (dW=10 meV): [001](G4-G5): 2Sy={spl_2s_fr:+.3f} vs 1Sg={spl_1g_fr:+.3f} meV; "
          f"quad([111]G3-[001]G5): 2Sy={qsl_2s_fr:+.3f} vs 1Sg={qsl_1g_fr:+.3f} meV")
    print(f"         Avoided-crossing dW_cross (Bare / State-Dep Frohlich eta_Fr(2Sy)={eta_fr_2s:.4f} / Empirical eta=1.168): "
          f"[001]={float(spl_001['2S_y [001] G4'][0](Kc_001))+hv_001*Kc_001:.2f} / {dWc_001_fr:.2f} / {float(spl_001['2S_y [001] G4'][0](Kc_001))/eta_pol+hv_001*Kc_001:.2f} meV | "
          f"[111]={dWc_111_b:.2f} / {dWc_111_fr:.2f} / {dWc_111_p:.2f} meV [Sec 7 runtime: {time.time()-t7:.1f}s]")

    print(f"\n[ALL CHECKS PASSED] Total verification runtime: {time.time() - t_start:.1f}s")


if __name__ == "__main__":
    main()
