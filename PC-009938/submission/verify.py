#!/usr/bin/env python3
"""
Self-contained numerical verification for Physics Commons PC-009938 (PC-9938):
"Translational masses and envelope radii of the yellow 2S and green 1S excitons in Cu2O"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no third-party packages).
Reproduces all published benchmarks (Rommel et al. 2021 Table II; Schweiner et al. 2017a Tables 3-4;
Schweiner et al. 2017b Table 3; Schone-Stolz-Naka 2017 Eqs. 7, 14-15) and every numerical result
reported in SOLUTION.md.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

import sys
import time
import numpy as np
from scipy.linalg import eigh
from scipy.special import eval_genlaguerre, gammaln, spherical_jn, sph_harm_y
from numpy.polynomial.laguerre import laggauss
from numpy.polynomial.legendre import leggauss

# ==============================================================================
# PHYSICAL CONSTANTS & PUBLISHED Cu2O MATERIAL PARAMETERS
# ==============================================================================
HARTREE_EV = 27.211386245988
BOHR_NM = 0.0529177210903
RY_H_EV = 0.5 * HARTREE_EV
# hbar^2 / (2 m_0) in 1e-14 ueV m^2 and in eV nm^2:
HBAR2_2M0_1E14 = 0.5 * HARTREE_EV * 1e6 * (BOHR_NM * 1e-9)**2 * 1e14   # 3.80998212
HBAR2_2M0_EV_NM2 = 0.5 * HARTREE_EV * (BOHR_NM**2)                     # 0.0380998212
AU_TO_1E14 = 2.0 * HBAR2_2M0_1E14

# Schweiner et al., Phys. Rev. B 95, 195201 (2017a) & PRB 96, 245208 (2017b), Table 1:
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

# Schone, Stolz, and Naka, Phys. Rev. B 96, 115207 (2017), Tables I & II:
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

    # Spin-singlet |I=1, m_I> x |S=0> states and Cartesian |xy>, |yz>, |zx>:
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

    # Unitary transform |m_I, m_Sh> -> |J, M_J> (first 4 cols J=3/2, last 2 cols J=1/2)
    U_JM = np.zeros((6, 6), dtype=complex)
    U_JM[0, 0] = 1.0
    U_JM[1, 1] = np.sqrt(1/3); U_JM[2, 1] = np.sqrt(2/3)
    U_JM[3, 2] = np.sqrt(2/3); U_JM[4, 2] = np.sqrt(1/3)
    U_JM[5, 3] = 1.0
    U_JM[1, 4] = np.sqrt(2/3); U_JM[2, 4] = -np.sqrt(1/3)
    U_JM[3, 5] = np.sqrt(1/3); U_JM[4, 5] = -np.sqrt(2/3)

    return {
        "Id6": Id6, "P_green": P_green, "P_yellow": P_yellow, "H_so": H_so, "W": W,
        "Id12": Id12, "P_singlet12": P_singlet12, "singlet_cart": sing_cart, "U_JM": U_JM,
    }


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

        # Exact radial derivative overlaps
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

        # Spherical grad_mu and <grad_mup | grad_mu>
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
    # Vectorized assembly on (ns, 6, ns, 6)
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


def solve_method_B_lowk(n_max=16, L_max=6, alpha_au=16.0, potential="Haken", sigma_frac=0.50,
                        target_1S=(2.02006, 2.03206), Eg_key="Eg_2017b", check_c4z=False):
    ho = build_hole_operators(PARAMS)
    sp = SpatialBasis(n_max=n_max, L_list=tuple(range(L_max + 1)), alpha_au=alpha_au,
                      params=PARAMS, potential=potential)
    H0_s = build_H0_smooth(sp, ho, PARAMS)
    Eg = PARAMS[Eg_key]
    m_e, g1 = PARAMS["m_e"], PARAMS["gamma1"]
    m_h = 1.0 / g1
    a_cm = m_e / (m_e + m_h)
    g_cm = m_h / (m_e + m_h)

    ev_sp = np.array([i for (L, M) in sp.LM_list if L % 2 == 0
                      for i in range(sp.LM_slice[(L, M)].start, sp.LM_slice[(L, M)].stop)])
    od_sp = np.array([i for (L, M) in sp.LM_list if L % 2 == 1
                      for i in range(sp.LM_slice[(L, M)].start, sp.LM_slice[(L, M)].stop)])
    ns_ev, ns_od = len(ev_sp), len(od_sp)
    H0_c = H0_s.reshape(sp.n_spatial, 6, sp.n_spatial, 6)
    H0_ev6 = H0_c[np.ix_(ev_sp, range(6), ev_sp, range(6))].reshape(ns_ev*6, ns_ev*6)
    H0_od6 = H0_c[np.ix_(od_sp, range(6), od_sp, range(6))].reshape(ns_od*6, ns_od*6)
    p_od_ev = [sp.p_cart[a][np.ix_(od_sp, ev_sp)] for a in range(3)]

    sec_od6 = (np.rint(sp.M_arr[od_sp, None] + HOLE_JZ[None, :] - 0.5).astype(int) % 4).ravel()
    sec_ev12 = (np.rint(sp.M_arr[ev_sp, None, None] + HOLE_JZ[None, :, None] + SE_Z[None, None, :]).astype(int) % 4).ravel()

    D_ev = sp.build_d_sigma(sigma_frac * A_AU, L0_only=True)[np.ix_(ev_sp, ev_sp)]
    H0_ev12 = np.kron(H0_ev6, np.eye(2, dtype=complex))
    D_Id12 = np.kron(D_ev, ho["Id12"]) * V_UC_AU
    D_Ps12 = np.kron(D_ev, ho["P_singlet12"]) * V_UC_AU

    if check_c4z:
        leak_ev = max(np.max(np.abs((H0_ev12 - D_Id12 + D_Ps12)[np.ix_(sec_ev12==a, sec_ev12==b)]))
                      for a in range(4) for b in range(4) if a != b)
        leak_od = max(np.max(np.abs(H0_od6[np.ix_(sec_od6==a, sec_od6==b)]))
                      for a in range(4) for b in range(4) if a != b)
        assert leak_ev < 1e-13 and leak_od < 1e-13, f"C4z leakage: {leak_ev}, {leak_od}"

    V0_eV = (1.75 if sigma_frac >= 0.45 else 0.85) + (0.35 if potential == "PB" else 0.0)
    J0_eV = 3.06 if sigma_frac >= 0.45 else 1.65
    for _ in range(8):
        H = H0_ev12 - (V0_eV/HARTREE_EV)*D_Id12 + (J0_eV/HARTREE_EV)*D_Ps12
        ev_e, vec_e, _ = diag_c4z_blocks(H, sec_ev12, k_per_sector=8)
        E_e = Eg + ev_e * HARTREE_EV
        f = np.array([E_e[0] - target_1S[0], E_e[1] - target_1S[1]])
        if np.max(np.abs(f)) < 1e-6:
            break
        Jac = np.array([
            [-float(np.real(vec_e[:,0].conj() @ D_Id12 @ vec_e[:,0])), +float(np.real(vec_e[:,0].conj() @ D_Ps12 @ vec_e[:,0]))],
            [-float(np.real(vec_e[:,1].conj() @ D_Id12 @ vec_e[:,1])), +float(np.real(vec_e[:,1].conj() @ D_Ps12 @ vec_e[:,1]))],
        ])
        step = np.linalg.solve(Jac, -f)
        V0_eV += step[0]; J0_eV += step[1]

    H_ev = H0_ev12 - (V0_eV/HARTREE_EV)*D_Id12 + (J0_eV/HARTREE_EV)*D_Ps12
    ev_e, vec_e, _ = diag_c4z_blocks(H_ev, sec_ev12, k_per_sector=8)
    ev_od, vec_od, _ = diag_c4z_blocks(H0_od6, sec_od6, k_per_sector=None)
    E_e = Eg + ev_e * HARTREE_EV

    groups = []
    i = 0
    while len(groups) < 6 and i < len(E_e):
        j = i + 1
        while j < len(E_e) and abs(E_e[j] - E_e[i]) < 1e-4:
            j += 1
        groups.append((i, j))
        i = j
    names = ["1S_y_para(G2+)", "1S_y_ortho(G5+)", "1S_g_dark(G3/4+)",
             "2S_y_ortho(G5+)", "2S_y_para(G2+)", "1S_g_ortho(G5+)"]

    R1_ev = sp.build_r_operator()[np.ix_(ev_sp, ev_sp)]
    Id6 = ho["Id6"]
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

        def H_disp(d, _T=T_bc):
            M = sum(d[b]*d[c]*_T[b][c] for b in range(3) for c in range(3))
            return 0.5 * (M + M.T.conj())

        dirs = {}
        for dn, dv in [("[001]", [0,0,1]), ("[110]", [1,1,0]), ("[111]", [1,1,1])]:
            d = np.array(dv, dtype=float); d /= np.linalg.norm(d)
            lams = np.sort(np.linalg.eigvalsh(H_disp(d)))
            dirs[dn] = {"lam": lams, "M": HBAR2_2M0_1E14 / lams}

        D1, M_avg, M_dos, M_min, M_max = compute_dos_mass(H_disp, deg)
        st = {"deg": deg, "E_eV": Eg + Em_au*HARTREE_EV, "gp_pct": 100.0*gp, "r_nm": r_nm,
              "D1": D1, "M_avg": M_avg, "M_dos": M_dos, "M_min": M_min, "M_max": M_max, "dirs": dirs}
        if deg == 3:
            l0 = dirs["[001]"]["lam"]
            ld, ls = (0.5*(l0[0]+l0[1]), l0[2]) if abs(l0[0]-l0[1]) < abs(l0[1]-l0[2]) else (0.5*(l0[1]+l0[2]), l0[0])
            D3 = (ls - ld) / 3.0
            l3 = dirs["[111]"]["lam"]
            l3d, l3s = (0.5*(l3[0]+l3[1]), l3[2]) if abs(l3[0]-l3[1]) < abs(l3[1]-l3[2]) else (0.5*(l3[1]+l3[2]), l3[0])
            D5 = l3s - l3d
            pred110 = np.sort([D1 - D3, D1 + 0.5*D3 - 0.5*D5, D1 + 0.5*D3 + 0.5*D5])
            err110 = float(np.max(np.abs(pred110 - dirs["[110]"]["lam"])))
            assert err110 < 1e-11, f"Cubic invariant mismatch on {name}: {err110}"
            st.update({"D3": D3, "D5": D5, "err110": err110})
        elif deg == 5:
            l0, l3 = dirs["[001]"]["lam"], dirs["[111]"]["lam"]
            d2, d3 = 0.5*(l0[4] - l0[0]), 0.5*(l3[4] - l3[0])
            rad110 = 0.5 * np.sqrt(d2**2 + 3.0 * d3**2)
            err110 = max(abs((D1 - rad110) - dirs["[110]"]["lam"][0]),
                         abs((D1 + rad110) - dirs["[110]"]["lam"][4]))
            assert err110 < 1e-11, f"Luttinger-5 theorem mismatch: {err110}"
            st.update({"d2": d2, "d3": d3, "err110": err110})
        states[name] = st
    return {"V0_eV": V0_eV, "J0_eV": J0_eV, "E_2Py": Eg + ev_od[0]*HARTREE_EV,
            "states": states, "sp": sp, "ho": ho, "ev_sp": ev_sp, "ev_e": ev_e, "vec_e": vec_e,
            "a_cm": a_cm, "g_cm": g_cm}


def main():
    t_start = time.time()
    print("=" * 84)
    print("PC-009938 VERIFICATION: Cu2O Yellow 2S & Green 1S Translational Masses & Radii")
    print("=" * 84)

    # --------------------------------------------------------------------------
    # SECTION 1: PUBLISHED BENCHMARKS (ROMMEL 2021, SCHWEINER 2017a, SSN 2017)
    # --------------------------------------------------------------------------
    print("\n[1/5] Published Benchmarks Verification")
    # 1a. SSN Eq. (7) and Eqs. (14)-(15)
    for Q in (0.0, 0.5, 1.0, 2.0):
        err = abs(ssn_S11_analytic(Q, 0.81, 1.72, 0.5) - ssn_Snn_numeric(1, 1, Q, 0.81, 1.72, 0.5))
        assert err < 1e-13, f"SSN Eq.(7) err={err}"
    r12 = ssn_Snn_numeric(1, 2, 0.0, 0.81, 1.72) / (2**1.5 * ssn_S11_analytic(0.0, 0.81, 1.72))
    r13 = ssn_Snn_numeric(1, 3, 0.0, 0.81, 1.72) / (3**1.5 * ssn_S11_analytic(0.0, 0.81, 1.72))
    assert 0.08 < r12 < 0.12 and 0.02 < r13 < 0.037
    print(f"  [PASS] SSN Eq.(7) analytic vs quadrature: diff < 1e-13; Eqs.(14-15): 2S/1S={100*r12:.2f}% (<=12%), 3S/1S={100*r13:.2f}% (<=3.7%)")

    # 1b. Rommel et al. (2021) PRB 103, 075202 Table II (decoupled yellow-only & green-only 1S)
    ho = build_hole_operators(PARAMS)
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
            # Project H0_r onto J subspace
            H_sub = np.einsum("ai,satb,bj->sitj", U_sub.conj(), H0_r.reshape(ns_r, 6, ns_r, 6), U_sub).reshape(ns_r*dim_j, ns_r*dim_j)
            ev1, v1 = eigh(0.5*(H_sub + H_sub.T.conj()), subset_by_index=[0, 19], driver="evr")
            E_bind_0 = -(ev1[0] * HARTREE_EV - dE_off) * 1e3  # meV
            # Stage-2 V_d + H_exch in bound subspace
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
            # Yellow: para(1), ortho(3) -> ev_ex[1]-ev_ex[0]; Green: dark(5), ortho(3) -> ev_ex[5]-ev_ex[0]
            dE_ex = (ev_ex[1 if series == "yellow" else 5] - ev_ex[0]) * HARTREE_EV * 1e3
            rommel[(pot, series)] = (E_bind_0, E_bind_vd, dE_ex)
    assert abs(rommel[("Coulomb", "yellow")][0] - 86.1) < 0.2
    assert abs(rommel[("Coulomb", "yellow")][1] - 95.9) < 0.2
    assert abs(rommel[("Haken", "yellow")][1] - 112.8) < 0.2
    assert abs(rommel[("Haken", "yellow")][2] - 7.02) < 0.1
    assert abs(rommel[("Coulomb", "green")][0] - 105.3) < 0.2
    assert abs(rommel[("Coulomb", "green")][1] - 124.1) < 0.2
    assert abs(rommel[("Haken", "green")][1] - 150.5) < 0.5
    assert abs(rommel[("Haken", "green")][2] - 27.07) < 0.4
    print(f"  [PASS] Rommel (2021) Table II: yellow Coul={rommel[('Coulomb','yellow')][0]:.2f} (86.1), +Vd={rommel[('Coulomb','yellow')][1]:.2f} (95.9), "
          f"+Haken+Vd={rommel[('Haken','yellow')][1]:.2f} (112.8), dE_ex={rommel[('Haken','yellow')][2]:.2f} (7.02) meV")
    print(f"                                 green  Coul={rommel[('Coulomb','green')][0]:.2f} (105.3), +Vd={rommel[('Coulomb','green')][1]:.2f} (124.1), "
          f"+Haken+Vd={rommel[('Haken','green')][1]:.2f} (150.5), dE_ex={rommel[('Haken','green')][2]:.2f} (27.07) meV")

    # --------------------------------------------------------------------------
    # SECTION 2: CONVERGED LOW-K CUBIC DISPERSIONS, EFFECTIVE MASSES & M_DOS
    # --------------------------------------------------------------------------
    print("\n[2/5] Converged Low-K Cubic Dispersions, Anisotropic Effective Masses & M_DOS")
    t1 = time.time()
    # Baseline converged single-stage Method B (n_max=16, L_max=6, alpha=16, Haken, sigma=0.50a)
    res_B = solve_method_B_lowk(n_max=16, L_max=6, alpha_au=16.0, potential="Haken", sigma_frac=0.50, check_c4z=True)
    # Sensitivity runs: PB (sigma=0.50a) and Haken (sigma=0.25a)
    res_PB = solve_method_B_lowk(n_max=16, L_max=6, alpha_au=16.0, potential="PB", sigma_frac=0.50)
    res_s25 = solve_method_B_lowk(n_max=16, L_max=6, alpha_au=16.0, potential="Haken", sigma_frac=0.25)

    # Verify published Schweiner 2017b Table 3 benchmark on 1S_y(G5+): D1=1.728 (M_avg=2.20 m0)
    s1y = res_B["states"]["1S_y_ortho(G5+)"]
    s2o = res_B["states"]["2S_y_ortho(G5+)"]
    s2p = res_B["states"]["2S_y_para(G2+)"]
    s1g = res_B["states"]["1S_g_ortho(G5+)"]
    sgd = res_B["states"]["1S_g_dark(G3/4+)"]
    assert abs(s1y["D1"] - 1.728) / 1.728 < 0.01, f"1Sy D1 benchmark failed: {s1y['D1']}"
    assert abs(s1y["M_avg"] - 2.20) / 2.20 < 0.01
    # Verify key novel physical assertions:
    assert s2o["E_eV"] < s2p["E_eV"], "2Sy ortho-para reversal failed"
    assert s2o["M_dos"] > 2.15 and s1g["M_dos"] < 1.80, "Mass hierarchy inversion failed"
    assert s2o["D3"] < -0.20 and s2o["D5"] > 0.15, "2Sy anisotropy sign check failed"
    assert s1g["D3"] > +0.30 and s1g["D5"] < -0.50, "1Sg inverted anisotropy check failed"
    assert sgd["M_avg"] > 5.5 and sgd["dirs"]["[111]"]["M"][0] > 20.0

    print(f"  [PASS] Schweiner (2017b) Table 3 benchmark 1S_y(G5+): D1={s1y['D1']:.4f} (pub 1.728, diff {100*abs(s1y['D1']-1.728)/1.728:.2f}%), "
          f"M_avg={s1y['M_avg']:.3f} (pub 2.20), D3={s1y['D3']:+.4f}, D5={s1y['D5']:+.4f} (C4z & 110 invariant err < 1e-12)")
    print(f"  Baseline Method B (Haken, sig=0.50a, nmax=16 Lmax=6, V0={res_B['V0_eV']:.4f} eV, J0={res_B['J0_eV']:.4f} eV, 2Py={res_B['E_2Py']:.5f} eV) [{time.time()-t1:.1f}s]:")
    for name, st in res_B["states"].items():
        inv = f"D3={st['D3']:+.4f}, D5={st['D5']:+.4f}" if "D3" in st else (
              f"d2={st['d2']:.4f}, d3={st['d3']:.4f}" if "d2" in st else "isotropic")
        print(f"    {name:16s} | E={st['E_eV']:.5f} eV | gp={st['gp_pct']:5.2f}% | D1={st['D1']:.4f} | M_avg={st['M_avg']:5.3f} | M_DOS={st['M_dos']:5.3f} [{st['M_min']:.3f}..{st['M_max']:.3f}] | {inv}")
        for dn in ("[001]", "[110]", "[111]"):
            print(f"      {dn}: lam={np.round(st['dirs'][dn]['lam'], 4)} | M(m0)={np.round(st['dirs'][dn]['M'], 3)}")

    print("  Sensitivity summary (M_DOS / M_avg):")
    for lbl, r in [("Haken sig=0.50a", res_B), ("Haken sig=0.25a", res_s25), ("PB    sig=0.50a", res_PB)]:
        print(f"    {lbl}: 1Syo={r['states']['1S_y_ortho(G5+)']['M_dos']:.3f}({r['states']['1S_y_ortho(G5+)']['M_avg']:.3f}), "
              f"2Syo={r['states']['2S_y_ortho(G5+)']['M_dos']:.3f}({r['states']['2S_y_ortho(G5+)']['M_avg']:.3f}), "
              f"2Syp={r['states']['2S_y_para(G2+)']['M_dos']:.3f}, "
              f"1Sgo={r['states']['1S_g_ortho(G5+)']['M_dos']:.3f}({r['states']['1S_g_ortho(G5+)']['M_avg']:.3f}, D3={r['states']['1S_g_ortho(G5+)']['D3']:+.3f}, D5={r['states']['1S_g_ortho(G5+)']['D5']:+.3f}), "
              f"1Sgd={r['states']['1S_g_dark(G3/4+)']['M_avg']:.2f}/{r['states']['1S_g_dark(G3/4+)']['M_dos']:.2f}")
    # SSN M^(3/2) factor for 1Sg and 2Sy:
    dos_fac_1sg_abs = (s1g["M_dos"] / SSN["M_1Sg"])**1.5
    dos_fac_1sg_rel = (s1g["M_dos"] / s1y["M_dos"])**1.5
    dos_fac_2sy_abs = (s2o["M_dos"] / SSN["M_2Sy"])**1.5
    dos_fac_2sy_rel = (s2o["M_dos"] / s1y["M_dos"])**1.5 / (SSN["M_2Sy"] / SSN["M_1Sy"])**1.5
    print(f"  SSN M^(3/2) DOS corrections:")
    print(f"    1S_g(G5+): (M_DOS/2.61)^(3/2) = {dos_fac_1sg_abs:.3f} ({100*(dos_fac_1sg_abs-1):+.1f}%); relative to 1S_y: (M_DOS(1Sg)/M_DOS(1Sy))^(3/2) = {dos_fac_1sg_rel:.3f} ({100*(dos_fac_1sg_rel-1):+.1f}%)")
    print(f"    2S_y(G5+): (M_DOS/1.56)^(3/2) = {dos_fac_2sy_abs:.3f} ({100*(dos_fac_2sy_abs-1):+.1f}%); relative to 1S_y vs SSN: {dos_fac_2sy_rel:.3f} ({100*(dos_fac_2sy_rel-1):+.1f}%)")

    # --------------------------------------------------------------------------
    # SECTION 3: K=0 ENVELOPE RADII, D4h SHAPE, SSN OVERLAPS & COMPLETE GREEN'S FN
    # --------------------------------------------------------------------------
    print("\n[3/5] K=0 Channel-Resolved Radii, D4h Shape, SSN Overlaps & Complete Green's Function")
    t2 = time.time()
    sp_k0 = SpatialBasis(n_max=18, L_list=(0, 2, 4, 6), alpha_au=16.0, params=PARAMS, potential="Haken")
    H0_k0 = build_H0_smooth(sp_k0, ho, PARAMS)
    ns_k0 = sp_k0.n_spatial
    sec_k0 = (np.rint(sp_k0.M_arr[:, None, None] + HOLE_JZ[None, :, None] + SE_Z[None, None, :]).astype(int) % 4).ravel()
    D_k0 = sp_k0.build_d_sigma(0.50 * A_AU, L0_only=True)
    H0_k0_12 = np.kron(H0_k0, np.eye(2, dtype=complex))
    D_Id_k0 = np.kron(D_k0, ho["Id12"]) * V_UC_AU
    D_Ps_k0 = np.kron(D_k0, ho["P_singlet12"]) * V_UC_AU
    # Calibrate V0, J0 for n_max=18 L=(0,2,4,6)
    V0_k0, J0_k0 = 1.741, 3.065
    for _ in range(6):
        H_k0 = H0_k0_12 - (V0_k0/HARTREE_EV)*D_Id_k0 + (J0_k0/HARTREE_EV)*D_Ps_k0
        ev_k0, vec_k0, _ = diag_c4z_blocks(H_k0, sec_k0, k_per_sector=8)
        E_k0 = PARAMS["Eg_2017b"] + ev_k0 * HARTREE_EV
        f = np.array([E_k0[0] - 2.02006, E_k0[1] - 2.03206])
        if np.max(np.abs(f)) < 1e-6:
            break
        Jac = np.array([
            [-float(np.real(vec_k0[:,0].conj() @ D_Id_k0 @ vec_k0[:,0])), +float(np.real(vec_k0[:,0].conj() @ D_Ps_k0 @ vec_k0[:,0]))],
            [-float(np.real(vec_k0[:,1].conj() @ D_Id_k0 @ vec_k0[:,1])), +float(np.real(vec_k0[:,1].conj() @ D_Ps_k0 @ vec_k0[:,1]))],
        ])
        step = np.linalg.solve(Jac, -f)
        V0_k0 += step[0]; J0_k0 += step[1]
    H_k0 = H0_k0_12 - (V0_k0/HARTREE_EV)*D_Id_k0 + (J0_k0/HARTREE_EV)*D_Ps_k0
    ev_k0, vec_k0, _ = diag_c4z_blocks(H_k0, sec_k0, k_per_sector=8)
    E_k0 = PARAMS["Eg_2017b"] + ev_k0 * HARTREE_EV

    # Also solve literal Two-Stage Schweiner 2017a in the same basis!
    sec_ts6 = (np.rint(sp_k0.M_arr[:, None] + HOLE_JZ[None, :] - 0.5).astype(int) % 4).ravel()
    ev1_ts, vec1_ts, _ = diag_c4z_blocks(H0_k0, sec_ts6, k_per_sector=25)
    mask_ts = ev1_ts < -1e-4
    ev1_b, V1_b = ev1_ts[mask_ts], vec1_ts[:, mask_ts]
    nb_ts = len(ev1_b)
    sl0_k0 = sp_k0.LM_slice[(0, 0)]
    U0_k0 = sp_k0.U0_tilde[0] / np.sqrt(4.0 * np.pi)
    psi0_ts = np.einsum("k,kin->in", U0_k0, V1_b.reshape(ns_k0, 6, nb_ts)[sl0_k0, :, :])
    O12_ts = (-(PARAMS["V0_Haken"]/HARTREE_EV)*ho["Id12"] + (PARAMS["J0"]/HARTREE_EV)*ho["P_singlet12"]) * V_UC_AU
    P0_ts = np.zeros((12, nb_ts*2), dtype=complex)
    for n in range(nb_ts):
        for se in range(2):
            P0_ts[se::2, n*2 + se] = psi0_ts[:, n]
    H2_ts = np.diag(np.repeat(ev1_b, 2)).astype(complex) + P0_ts.T.conj() @ O12_ts @ P0_ts
    ev2_ts, C2_ts = np.linalg.eigh(0.5*(H2_ts + H2_ts.T.conj()))
    E2_ts = PARAMS["Eg_2017a"] + ev2_ts * HARTREE_EV
    V12_ts = np.zeros((ns_k0*12, 16), dtype=complex)
    V1_rs = V1_b.reshape(ns_k0, 6, nb_ts)
    for m in range(16):
        V12_ts[:, m] = np.einsum("sin,ne->sie", V1_rs, C2_ts[:, m].reshape(nb_ts, 2)).reshape(ns_k0*12)
    # Check Schweiner 2017a K=0 benchmark energies & reversed 2S ordering
    assert abs(E2_ts[0] - 2.0200) < 0.002 and abs(E2_ts[1] - 2.0320) < 0.002
    assert E2_ts[9] < E2_ts[12] and abs(E2_ts[13] - 2.1553) < 0.002
    print(f"  [PASS] Schweiner (2017a) Table 3 K=0 two-stage: 1Syp={E2_ts[0]:.4f} (2.0200), 1Syo={E2_ts[1]:.4f} (2.0320), "
          f"1Sgd={E2_ts[4]:.4f} (2.1245), 2Syo={E2_ts[9]:.4f} (2.1399) < 2Syp={E2_ts[12]:.4f} (2.1412), 1Sgo={E2_ts[13]:.4f} (2.1553)")

    # Verify spin-singlet decomposition identity
    P_y12 = np.kron(ho["P_yellow"], np.eye(2, dtype=complex))
    P_g12 = np.kron(ho["P_green"], np.eye(2, dtype=complex))
    v_y = {k: np.sqrt(3.0) * (P_y12 @ v) for k, v in ho["singlet_cart"].items()}
    v_g = {k: np.sqrt(1.5) * (P_g12 @ v) for k, v in ho["singlet_cart"].items()}
    for k, v in ho["singlet_cart"].items():
        assert np.linalg.norm(np.sqrt(1/3)*v_y[k] + np.sqrt(2/3)*v_g[k] - v) < 1e-14

    R1_k0 = sp_k0.build_r_operator()
    R2_k0, Z2_k0 = sp_k0.build_r2_and_z2_operators()
    a_nm = PARAMS["a_lat_nm"]

    # Build complete blue/violet bound+continuum Coulomb Green's function (n_max=50 L=0)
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

    def cross_ov(Q_nm, kappa=0.5):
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

    M_Q = {Q: cross_ov(Q, 0.5) for Q in (0.0, 0.5, 1.0)}

    def match_1S_shape_radius(ratio, Q_val, a_int):
        if ratio >= 1.0 or ratio <= 0.0:
            return np.nan
        x_req = np.sqrt(ratio**(-0.5) - 1.0) / Q_val
        denom = a_int - 2.0 * x_req
        return float(2.0 * x_req * a_int / denom) if denom > 0 else np.inf

    print("  Channel-resolved K=0 radii, D4h quadrupole shape & overlaps (Method B Haken, nmax=18 L=0,2,4,6):")
    A_MB_3, A_MB_full = {}, {}
    for (i0, i1, name) in [(1,4,"1S_y_ortho"), (4,9,"1S_g_dark"), (9,12,"2S_y_ortho"), (12,13,"2S_y_para"), (13,16,"1S_g_ortho")]:
        deg = i1 - i0
        V = vec_k0[:, i0:i1].reshape(ns_k0, 12, deg)
        Em = float(np.mean(E_k0[i0:i1]))
        r_tot = float(np.real(np.sum(V.conj() * np.einsum("st,tam->sam", R1_k0, V)))) / deg * BOHR_NM
        rms_tot = np.sqrt(float(np.real(np.sum(V.conj() * np.einsum("st,tam->sam", R2_k0, V)))) / deg) * BOHR_NM
        Vg = np.einsum("ab,sbm->sam", P_g12, V)
        Vy = V - Vg
        p_g = float(np.real(np.sum(Vg.conj()*Vg))) / deg
        Vg0, Vy0 = Vg[sl0_k0, :, :], Vy[sl0_k0, :, :]
        p_g0 = float(np.real(np.sum(Vg0.conj()*Vg0))) / deg
        p_y0 = float(np.real(np.sum(Vy0.conj()*Vy0))) / deg
        r_g0 = float(np.real(np.sum(Vg0.conj()*np.einsum("st,tam->sam", sp_k0.R1_rad[0], Vg0)))) / (deg*p_g0) * BOHR_NM if p_g0 > 1e-6 else 0.0
        r_y0 = float(np.real(np.sum(Vy0.conj()*np.einsum("st,tam->sam", sp_k0.R1_rad[0], Vy0)))) / (deg*p_y0) * BOHR_NM if p_y0 > 1e-6 else 0.0
        line = (f"    {name:11s}: <r>={r_tot:.3f}nm ((2/3)<r>={2/3*r_tot:.3f}), rms={rms_tot:.3f} | "
                f"y_L0({100*p_y0:4.1f}%):<r>={r_y0:.3f}nm | g_L0({100*p_g0:4.1f}%):<r>={r_g0:.3f}nm ((2/3)<r>={2/3*r_g0:.3f})")
        if deg == 3:
            psi0 = np.einsum("k,kam->am", U0_k0, V[sl0_k0, :, :])
            amp_s0 = np.array([ho["singlet_cart"]["xy"].conj() @ psi0[:, m] for m in range(3)])
            u_xy = amp_s0.conj() / np.linalg.norm(amp_s0)
            v_xy = np.einsum("sam,m->sa", V, u_xy)
            r2_xy = float(np.real(np.sum(v_xy.conj() * (R2_k0 @ v_xy)))) * (BOHR_NM / a_nm)**2
            z2_xy = float(np.real(np.sum(v_xy.conj() * (Z2_k0 @ v_xy)))) * (BOHR_NM / a_nm)**2
            x2_xy = 0.5 * (r2_xy - z2_xy)
            c_y = np.einsum("a,kam->km", v_y["xy"].conj(), V[sl0_k0, :, :]) @ u_xy
            c_g = np.einsum("a,kam->km", v_g["xy"].conj(), V[sl0_k0, :, :]) @ u_xy
            ph = np.angle(U0_k0 @ (np.sqrt(1/3)*c_y + np.sqrt(2/3)*c_g))
            c_y, c_g = np.real(c_y*np.exp(-1j*ph)), np.real(c_g*np.exp(-1j*ph))
            hw0 = Em + SSN["hw_3m"]
            S_yb_0 = float(((c_y @ M_Q[0.0]) @ Vb_all)[0])
            S_yb_05 = float(((c_y @ M_Q[0.5]) @ Vb_all)[0])
            S_yb_10 = float(((c_y @ M_Q[1.0]) @ Vb_all)[0])
            S_gv_0 = float(((c_g @ M_Q[0.0]) @ Vv_all)[0])
            S_gv_05 = float(((c_g @ M_Q[0.5]) @ Vv_all)[0])
            S_gv_10 = float(((c_g @ M_Q[1.0]) @ Vv_all)[0])
            a_sh_g05 = match_1S_shape_radius(S_gv_05 / S_gv_0, 0.5, SSN["a_v"])
            a_sh_g10 = match_1S_shape_radius(S_gv_10 / S_gv_0, 1.0, SSN["a_v"])
            tb0 = np.sqrt(1/3)*(phi0_b*conv_phi0)*((c_y @ M_Q[0.0]) @ Vb_all)/(Eb_all - hw0)
            tv0 = np.sqrt(2/3)*(phi0_v*conv_phi0)*((c_g @ M_Q[0.0]) @ Vv_all)/(Ev_all - hw0)
            A_MB_3[name] = (float(np.sum(tb0[:3])), float(np.sum(tv0[:3])))
            A_MB_full[name] = (float(np.sum(tb0)), float(np.sum(tv0)))
            print(line + f" | D4h <x^2>/<z^2>={x2_xy:.1f}/{z2_xy:.1f}={x2_xy/z2_xy:.2f} | a_shape_g(0.5,1.0)=({a_sh_g05:.3f},{a_sh_g10:.3f})nm")
            print(f"      S_yb1(0,0.5,1.0)=({S_yb_0:+.4f},{S_yb_05:+.4f},{S_yb_10:+.4f}), S_gv1(0,0.5,1.0)=({S_gv_0:+.4f},{S_gv_05:+.4f},{S_gv_10:+.4f})")
            print(f"      Green's fn Q=0: [n'<=3] Ay={A_MB_3[name][0]:+.4f}, Ag={A_MB_3[name][1]:+.4f} -> {sum(A_MB_3[name]):+.4f} | "
                  f"[FULL] Ay={A_MB_full[name][0]:+.4f}, Ag={A_MB_full[name][1]:+.4f} -> {sum(A_MB_full[name]):+.4f}")
        else:
            print(line)

    # Compare Two-Stage Schweiner & pure hydrogenic SSN in complete Green's function!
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
    # Two-Stage Schweiner Green's fn:
    A_TS_3, A_TS_full = {}, {}
    for (i0, i1, name) in [(1,4,"1S_y_ortho"), (9,12,"2S_y_ortho"), (13,16,"1S_g_ortho")]:
        V = V12_ts[:, i0:i1].reshape(ns_k0, 12, 3)
        Em = float(np.mean(E2_ts[i0:i1]))
        psi0 = np.einsum("k,kam->am", U0_k0, V[sl0_k0, :, :])
        amp_s0 = np.array([ho["singlet_cart"]["xy"].conj() @ psi0[:, m] for m in range(3)])
        u_xy = amp_s0.conj() / np.linalg.norm(amp_s0)
        c_y = np.einsum("a,kam->km", v_y["xy"].conj(), V[sl0_k0, :, :]) @ u_xy
        c_g = np.einsum("a,kam->km", v_g["xy"].conj(), V[sl0_k0, :, :]) @ u_xy
        ph = np.angle(U0_k0 @ (np.sqrt(1/3)*c_y + np.sqrt(2/3)*c_g))
        c_y, c_g = np.real(c_y*np.exp(-1j*ph)), np.real(c_g*np.exp(-1j*ph))
        hw0 = Em + SSN["hw_3m"]
        tb0 = np.sqrt(1/3)*(phi0_b*conv_phi0)*((c_y @ M_Q[0.0]) @ Vb_all)/(Eb_all - hw0)
        tv0 = np.sqrt(2/3)*(phi0_v*conv_phi0)*((c_g @ M_Q[0.0]) @ Vv_all)/(Ev_all - hw0)
        A_TS_3[name] = float(np.sum(tb0[:3]) + np.sum(tv0[:3]))
        A_TS_full[name] = float(np.sum(tb0) + np.sum(tv0))

    rat_hyd_f = (h1g_f / h1y_f)**2
    rat_ts_f = (A_TS_full["1S_g_ortho"] / A_TS_full["1S_y_ortho"])**2
    rat_mb_f = (sum(A_MB_full["1S_g_ortho"]) / sum(A_MB_full["1S_y_ortho"]))**2
    rat_mb_2s_3 = (sum(A_MB_3["2S_y_ortho"]) / sum(A_MB_3["1S_y_ortho"]))**2
    rat_mb_2s_f = (sum(A_MB_full["2S_y_ortho"]) / sum(A_MB_full["1S_y_ortho"]))**2
    assert abs(rat_ts_f - rat_hyd_f) / rat_hyd_f < 0.01, "Complete Green's fn 1Sg/1Sy ratio mismatch"
    assert rat_mb_2s_3 > 3.5 and rat_mb_2s_f < 0.50, "2Sy continuum sign-flip check failed"
    print(f"  [PASS] Complete Green's function (all n' + continuum) Q=0 ratios [{time.time()-t2:.1f}s]:")
    print(f"    |1Sg/1Sy|^2: Pure SSN hyd={rat_hyd_f:.4f} vs Two-Stage multiband={rat_ts_f:.4f} ({100*(rat_ts_f-rat_hyd_f)/rat_hyd_f:+.2f}%) vs Method B={rat_mb_f:.4f}")
    print(f"    |2Sy/1Sy|^2: Method B n'<=3={rat_mb_2s_3:.4f} (spurious constructive) -> FULL Green's fn={rat_mb_2s_f:.4f} (restored destructive; pure hyd={((h2y_f/h1y_f)**2):.4f})")

    # --------------------------------------------------------------------------
    # SECTION 4: FINITE-K GAUGE INVARIANCE & [001] NON-PARABOLIC SWEEP (0..1.5 nm^-1)
    # --------------------------------------------------------------------------
    print("\n[4/5] Finite-K Gauge Invariance & Full [001] Dispersion/Overlap Sweep (nmax=14, L=0..5, C4z)")
    t3 = time.time()
    sp14 = SpatialBasis(n_max=14, L_list=(0,1,2,3,4,5), alpha_au=16.0, params=PARAMS, potential="Haken")
    H0_14 = build_H0_smooth(sp14, ho, PARAMS)
    m_e, g1 = PARAMS["m_e"], PARAMS["gamma1"]
    a_std = m_e / (m_e + 1.0/g1)
    g_std = 1.0 - a_std

    # Calibrate V0, J0 at K=0 even subspace for nmax=14 L=0..5
    ev_sp14 = np.array([i for (L, M) in sp14.LM_list if L % 2 == 0
                        for i in range(sp14.LM_slice[(L, M)].start, sp14.LM_slice[(L, M)].stop)])
    ns_e14 = len(ev_sp14)
    H0_e14 = H0_14.reshape(sp14.n_spatial, 6, sp14.n_spatial, 6)[np.ix_(ev_sp14, range(6), ev_sp14, range(6))].reshape(ns_e14*6, ns_e14*6)
    sec_e14 = (np.rint(sp14.M_arr[ev_sp14, None, None] + HOLE_JZ[None, :, None] + SE_Z[None, None, :]).astype(int) % 4).ravel()
    D14_full = sp14.build_d_sigma(0.50 * A_AU, L0_only=True)
    D_e14 = D14_full[np.ix_(ev_sp14, ev_sp14)]
    H0_e14_12 = np.kron(H0_e14, np.eye(2, dtype=complex))
    DId_e14 = np.kron(D_e14, ho["Id12"]) * V_UC_AU
    DPs_e14 = np.kron(D_e14, ho["P_singlet12"]) * V_UC_AU
    V0_14, J0_14 = 1.76, 3.07
    for _ in range(6):
        Ht = H0_e14_12 - (V0_14/HARTREE_EV)*DId_e14 + (J0_14/HARTREE_EV)*DPs_e14
        ev, vec, _ = diag_c4z_blocks(Ht, sec_e14, k_per_sector=6)
        Et = PARAMS["Eg_2017b"] + ev*HARTREE_EV
        f = np.array([Et[0] - 2.02006, Et[1] - 2.03206])
        if np.max(np.abs(f)) < 1e-6:
            break
        Jac = np.array([
            [-float(np.real(vec[:,0].conj() @ DId_e14 @ vec[:,0])), +float(np.real(vec[:,0].conj() @ DPs_e14 @ vec[:,0]))],
            [-float(np.real(vec[:,1].conj() @ DId_e14 @ vec[:,1])), +float(np.real(vec[:,1].conj() @ DPs_e14 @ vec[:,1]))],
        ])
        step = np.linalg.solve(Jac, -f)
        V0_14 += step[0]; J0_14 += step[1]

    # Build C4z sector blocks ONCE for [001] (16x faster than full matrix per K!)
    sec14 = (np.rint(sp14.M_arr[:, None, None] + HOLE_JZ[None, :, None] + SE_Z[None, None, :]).astype(int) % 4).ravel()
    Id2 = np.eye(2, dtype=complex)
    Id6 = ho["Id6"]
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

    # Gauge invariance test at K = 0.50 nm^-1 [001]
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
    print(f"  [PASS] Exact gauge invariance at K=0.50 nm^-1 [001] (2S_y G4): dE={g_dE:.4f} meV, "
          f"W_coh(gamma)={os_s['W'][9]:.5f} vs W_coh(1/2)={os_h['W'][9]:.5f} (rel diff {g_rel:.2e}; wrong sign -gamma err={100*bad_rel:.1f}%)")

    # High-res [001] sweep across sec=0 (G4/G2+) and sec=1 (G5 2-fold)!
    K_001 = [0.0, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.80, 1.00, 1.20, 1.50]
    tr_001 = {0: [], 1: []}
    for K in K_001:
        for s_id in (0, 1):
            ev_k, vec_k, _ = solve_001_from_blocks(blk_std, K, k_per_sec=14, sectors=(s_id,))
            tr_001[s_id].append(eval_obs(sp14, R1_14, sl0_14, L0_mask14, L1_mask14, ev_k, vec_k, K, d001, g_std, 12))

    # Non-uniform 3-point Lagrange derivative for exact M_diff(K)
    def lagrange_dEdK(Ks, Es):
        n = len(Ks)
        out = np.full(n, np.nan)
        for i in range(1, n):
            if i < n - 1:
                x0, x1, x2 = Ks[i-1], Ks[i], Ks[i+1]
                y0, y1, y2 = Es[i-1], Es[i], Es[i+1]
                out[i] = (y0*(x1-x2)/((x0-x1)*(x0-x2))
                          + y1*(2*x1-x0-x2)/((x1-x0)*(x1-x2))
                          + y2*(x1-x0)/((x2-x0)*(x2-x1)))
            else:
                x0, x1, x2 = Ks[i-2], Ks[i-1], Ks[i]
                y0, y1, y2 = Es[i-2], Es[i-1], Es[i]
                out[i] = (y0*(x2-x1)/((x0-x1)*(x0-x2))
                          + y1*(x2-x0)/((x1-x0)*(x1-x2))
                          + y2*(2*x2-x0-x1)/((x2-x0)*(x2-x1)))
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
            if K not in (0.0, 0.20, 0.40, 0.60, 0.80, 1.00, 1.20, 1.50):
                continue
            r_k = tr_001[s_id][k_i]
            M_ch = HBAR2_2M0_EV_NM2 * K**2 / (Es[k_i] - Es[0]) if K > 0 else np.nan
            M_df = 2.0 * HBAR2_2M0_EV_NM2 * K / dEdK[k_i] if K > 0 else np.nan
            rat_l0 = r_k["WL0"][rank] / r_k["W"][rank] if r_k["W"][rank] > 1e-6 else 1.0
            print(f"      K={K:4.2f}: E={Es[k_i]:.5f} | M_ch={M_ch:5.3f}, M_df={M_df:5.3f} | gp={100*r_k['gp'][rank]:5.1f}%, L1={100*r_k['L1'][rank]:4.1f}% | "
                  f"<r>={r_k['r'][rank]:5.3f}nm, <r>g0={r_k['rg0'][rank]:5.3f}nm | W={r_k['W'][rank]:.4f} (W_L0/W={rat_l0:.2f})")

    # Assert key diabatic swap signatures along [001]:
    gp_2s_g5_0, gp_2s_g5_15 = tr_001[1][0]["gp"][2], tr_001[1][-1]["gp"][2]
    r_2s_g5_0, r_2s_g5_15 = tr_001[1][0]["r"][2], tr_001[1][-1]["r"][2]
    gp_1sg_g4_0, gp_1sg_g4_10 = tr_001[0][0]["gp"][9], tr_001[0][8]["gp"][9]
    r_1sg_g4_0, r_1sg_g4_10 = tr_001[0][0]["r"][9], tr_001[0][8]["r"][9]
    assert gp_2s_g5_15 > 0.55 and r_2s_g5_15 < 1.80, "2S_y G5 green-core absorption check failed"
    assert gp_1sg_g4_10 < 0.12 and r_1sg_g4_10 > 6.50, "1S_g G4 green-core shedding check failed"
    print(f"  [PASS] Diabatic 2S_y <-> 1S_g swap verified on [001]: 2S_y(G5) gp {100*gp_2s_g5_0:.1f}%->{100*gp_2s_g5_15:.1f}%, <r> {r_2s_g5_0:.2f}->{r_2s_g5_15:.2f}nm; "
          f"1S_g(G4) gp {100*gp_1sg_g4_0:.1f}%->{100*gp_1sg_g4_10:.1f}%, <r> {r_1sg_g4_0:.2f}->{r_1sg_g4_10:.2f}nm")

    # --------------------------------------------------------------------------
    # SECTION 5: [110] & [111] NON-PARABOLIC DISPERSIONS (nmax=12, L=0..4)
    # --------------------------------------------------------------------------
    print("\n[5/5] Finite-K [110] & [111] Non-Parabolic Dispersions & Diabatic Swap (nmax=12, L=0..4)")
    t4 = time.time()
    sp12 = SpatialBasis(n_max=12, L_list=(0,1,2,3,4), alpha_au=16.0, params=PARAMS, potential="Haken")
    H0_12 = build_H0_smooth(sp12, ho, PARAMS)
    D12_full = sp12.build_d_sigma(0.50 * A_AU, L0_only=True)
    # Quick K=0 calibration for nmax=12 L=0..4
    ev_sp12 = np.array([i for (L, M) in sp12.LM_list if L % 2 == 0
                        for i in range(sp12.LM_slice[(L, M)].start, sp12.LM_slice[(L, M)].stop)])
    ns_e12 = len(ev_sp12)
    H0_e12 = H0_12.reshape(sp12.n_spatial, 6, sp12.n_spatial, 6)[np.ix_(ev_sp12, range(6), ev_sp12, range(6))].reshape(ns_e12*6, ns_e12*6)
    sec_e12 = (np.rint(sp12.M_arr[ev_sp12, None, None] + HOLE_JZ[None, :, None] + SE_Z[None, None, :]).astype(int) % 4).ravel()
    D_e12 = D12_full[np.ix_(ev_sp12, ev_sp12)]
    H0_e12_12 = np.kron(H0_e12, Id2)
    DId_e12 = np.kron(D_e12, ho["Id12"]) * V_UC_AU
    DPs_e12 = np.kron(D_e12, ho["P_singlet12"]) * V_UC_AU
    V0_12, J0_12 = 1.76, 3.07
    for _ in range(6):
        Ht = H0_e12_12 - (V0_12/HARTREE_EV)*DId_e12 + (J0_12/HARTREE_EV)*DPs_e12
        ev, vec, _ = diag_c4z_blocks(Ht, sec_e12, k_per_sector=6)
        Et = PARAMS["Eg_2017b"] + ev*HARTREE_EV
        f = np.array([Et[0] - 2.02006, Et[1] - 2.03206])
        if np.max(np.abs(f)) < 1e-6:
            break
        Jac = np.array([
            [-float(np.real(vec[:,0].conj() @ DId_e12 @ vec[:,0])), +float(np.real(vec[:,0].conj() @ DPs_e12 @ vec[:,0]))],
            [-float(np.real(vec[:,1].conj() @ DId_e12 @ vec[:,1])), +float(np.real(vec[:,1].conj() @ DPs_e12 @ vec[:,1]))],
        ])
        step = np.linalg.solve(Jac, -f)
        V0_12 += step[0]; J0_12 += step[1]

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

    K_off = [0.0, 0.20, 0.50, 0.75, 1.05, 1.20]
    for dname, dvec in [("[110]", [1, 1, 0]), ("[111]", [1, 1, 1])]:
        d = np.array(dvec, dtype=float); d /= np.linalg.norm(d)
        H1_d12 = np.kron(sum(d[b]*H1_12_6[b] for b in range(3)), Id2)
        M2_d6 = (a_std**2 / (2.0*m_e))*Id6 + (g_std**2)*sum(d[a]*d[b]*ho["W"][a][b] for a in range(3) for b in range(3))
        H2_d12 = np.kron(np.eye(sp12.n_spatial), np.kron(M2_d6, Id2))
        rows_d = []
        for K in K_off:
            K_au = K * BOHR_NM
            Hk = H0_12_tot + K_au*H1_d12 + (K_au**2)*H2_d12
            ev, vec = eigh(0.5*(Hk + Hk.T.conj()), subset_by_index=[0, 31], driver="evr")
            rows_d.append(eval_obs(sp12, R1_12, sl0_12, L0_m12, L1_m12, ev, vec, K, d, g_std, 30))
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
        # Verify diabatic swap at K=1.20 along both [110] and [111]:
        assert max(rows_d[-1]["gp"][9:12]) > 0.55 and max(rows_d[-1]["gp"][25:28]) < 0.15

    print(f"\n[ALL CHECKS PASSED] Total verification runtime: {time.time() - t_start:.1f}s")


if __name__ == "__main__":
    main()
