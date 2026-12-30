#!/usr/bin/env python3
"""
Verification script for PC-000404 (Revision Round 2):
"Open-Quantum, Dynamical-Disorder, Multi-Nucleus, and Conditional Information-Theoretic
Feasibility Limits of Retinal Cryptochrome Radical-Pair Magnetoreception at Earth-Strength Fields"

Reproduces every analytical identity, Hamiltonian-independent open-quantum bound,
static/slow vs. fast-motion two-site Stochastic Liouville Equation (SLE) simulation
(Hiscock et al. 2016 10-deg rocking & fast uniaxial membrane wobble), exact nuclear-dilution
scaling up to a specific 14-nucleus D=0 model (Hiscock 2018 Tables A.1-A.2 DFT tensors,
explicitly non-converged at n_nuc = 14), exact Haberkorn test of asymmetric kinetics
(k_S != k_T) vs. dipolar coupling (D != 0) against Hore (2026)'s 8.5e-5 baseline, exact
Hore (2026) hybrid magnetite-radical-pair reproduction including Zeeman-dipole interference
and parametric crossover moment m_crit, full 2D (theta_D, J/D) sweep for ErCry4a RP_C/RP_D
(including theta_D-resolved monocular & binocular 60 s vs. 180 s feasibility at Xu et al.
2021 OOP-ESEEM measured J), and conditional nocturnal starlight feasibility map in
SOLUTION.md using only Python stdlib, NumPy, and SciPy (no network).
Exits with code 0 iff all assertions pass.
"""

import os
# Prevent BLAS thread oversubscription on high-core-count hosts (small dense matrices)
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

from itertools import product
import time
import numpy as np
from scipy import linalg, special
from scipy.optimize import brentq

T_START = time.time()

# =============================================================================
# 0. CODATA 2018 PHYSICAL CONSTANTS & PUBLISHED BIOPHYSICAL PARAMETERS
# =============================================================================
GAMMA_E = 1.76085963e11          # rad s^-1 T^-1 (g_e mu_B / hbar)
GAMMA_E_MT_US = 176.085963023    # rad us^-1 mT^-1
MU0_OVER_4PI = 1.0e-7            # T m A^-1
MU_B = 9.2740100783e-24          # J T^-1
G_E = 2.00231930436256
K_B = 1.380649e-23               # J K^-1
T_BIRD = 310.0                   # K (37 C reference)
KT_BIRD = K_B * T_BIRD           # 4.2800119e-21 J
T_HORE = 313.15                  # K (40 C avian body temperature used in Hore 2026)
KT_HORE = K_B * T_HORE           # 4.3235024e-21 J
M_S_MAG = 4.8e5                  # A m^-1 (saturation magnetization of Fe3O4, Hore 2026)
B0_EARTH = 50.0e-6               # T (50 uT geomagnetic field)

# Dipolar coupling prefactor: D_field = -(3/2)(mu0/4pi)(g_e mu_B / r^3) in mT * nm^3
D_PREF_MT_NM3 = -1.5 * MU0_OVER_4PI * G_E * MU_B * 1e3 * 1e27
R_TRPC_NM = 1.76                 # ErCry4 FAD-TrpC distance (Xu et al. 2021)
R_TRPD_NM = 2.13                 # ErCry4 FAD-TrpD distance (Xu et al. 2021)
D_TRPC_MT = D_PREF_MT_NM3 / (R_TRPC_NM ** 3)  # -0.5109 mT
D_TRPD_MT = D_PREF_MT_NM3 / (R_TRPD_NM ** 3)  # -0.2882 mT
D_STD_MT = -0.4000                            # Standard ~1.91 nm benchmark (Babcock & Kattnig 2020)

# Xu et al. (2021) SI Fig. S4 OOP-ESEEM measured exchange couplings:
# WT ErCry4 (RP_D): J = 0.02 MHz (+0.714 uT); W_D F mutant (RP_C): J = 0.05 MHz (+1.784 uT)
J_XU_RPD_MT = 0.02e6 * 2.0 * np.pi / GAMMA_E * 1e3   # +0.000714 mT
J_XU_RPC_MT = 0.05e6 * 2.0 * np.pi / GAMMA_E * 1e3   # +0.001784 mT

# Published hyperfine tensors for 3-N core (principal values in mT; Hiscock et al. 2016 / Hiscock 2018)
A_N5 = np.diag([-0.087, -0.100, 1.757])
A_N10 = np.diag([-0.014, -0.024, 0.605])
A_TRPN1 = np.diag([0.0, 0.0, 1.0812])         # Axial N1 indole model
A_H6_ISO = np.diag([-0.40, -0.40, -0.40])     # FAD H6 scale for D!=0 nuclear-spin dilution test

# Complete 14-nucleus DFT hyperfine tensors in common FAD frame (mT; Hiscock 2018 Tables A.1-A.2)
A_FAD_N5_DFT = np.array([[-0.0989,  0.0039,  0.0   ],
                         [ 0.0039, -0.0881,  0.0   ],
                         [ 0.0,     0.0,     1.7569]])
A_FAD_N10_DFT = np.array([[-0.0190, -0.0048,  0.0   ],
                          [-0.0048, -0.0196,  0.0   ],
                          [ 0.0,     0.0,     0.6046]])
A_FAD_H6_DFT = np.array([[-0.2569, -0.1273,  0.0   ],
                         [-0.1273, -0.4711,  0.0   ],
                         [ 0.0,     0.0,    -0.4336]])
A_FAD_H8_DFT = 0.4399 * np.eye(3)
A_FAD_HB_DFT = 0.4070 * np.eye(3)

A_TRP_N1_DFT = np.array([[-0.0336,  0.0924, -0.1354],
                         [ 0.0924,  0.3303, -0.5318],
                         [-0.1354, -0.5318,  0.6680]])
A_TRP_H1_DFT = np.array([[-0.9920, -0.2091, -0.2003],
                         [-0.2091, -0.2631,  0.2803],
                         [-0.2003,  0.2803, -0.5398]])
A_TRP_H2_DFT = np.array([[-0.2843,  0.1757,  0.1525],
                         [ 0.1757, -0.2798,  0.0975],
                         [ 0.1525,  0.0975, -0.2699]])
A_TRP_H4_DFT = np.array([[-0.5596, -0.1956, -0.1657],
                         [-0.1956, -0.4020,  0.0762],
                         [-0.1657,  0.0762, -0.5021]])
A_TRP_H6_DFT = np.array([[-0.0506,  0.0622,  0.0889],
                         [ 0.0622, -0.3100, -0.0297],
                         [ 0.0889, -0.0297, -0.2642]])
# Verify ALL 12 DFT hyperfine tensors against Hiscock (2018) Tables A.1-A.2 (a_iso & T_qq eigenvalues).
# Note: Table A.2 p. 160 omits the minus sign on Trp H6 A_zz in the printed 3x3 matrix, but its own
# a_iso = -0.2083 mT and T_qq = [0.1979, -0.0494, -0.1485] mT uniquely verify A_zz = -0.2642 mT.
A_TRP_H7_DFT = np.array([[-0.4355, -0.1541, -0.1239],
                         [-0.1541, -0.2777,  0.0864],
                         [-0.1239,  0.0864, -0.3770]])
A_TRP_HB1_DFT = np.array([[ 1.5808, -0.0453, -0.0506],
                          [-0.0453,  1.5575,  0.0988],
                          [-0.0506,  0.0988,  1.6752]])

for _nm, _A, _aiso_pub, _tqq_pub in [
    ("FAD N5",  A_FAD_N5_DFT,   0.5233, [ 1.2336, -0.6101, -0.6234]),
    ("FAD N10", A_FAD_N10_DFT,  0.1887, [ 0.4159, -0.2031, -0.2128]),
    ("FAD H6",  A_FAD_H6_DFT,  -0.3872, [ 0.1896, -0.0464, -0.1432]),
    ("FAD H8",  A_FAD_H8_DFT,   0.4399, [ 0.0,     0.0,     0.0   ]),
    ("FAD Hb",  A_FAD_HB_DFT,   0.4070, [ 0.0,     0.0,     0.0   ]),
    ("TRP N1",  A_TRP_N1_DFT,   0.3215, [ 0.7596, -0.3745, -0.3851]),
    ("TRP H1",  A_TRP_H1_DFT,  -0.5983, [ 0.5914, -0.1071, -0.4843]),
    ("TRP H2",  A_TRP_H2_DFT,  -0.2780, [ 0.2855, -0.0919, -0.1936]),
    ("TRP H4",  A_TRP_H4_DFT,  -0.4880, [ 0.3001, -0.0480, -0.2520]),
    ("TRP H6",  A_TRP_H6_DFT,  -0.2083, [ 0.1979, -0.0494, -0.1485]),
    ("TRP H7",  A_TRP_H7_DFT,  -0.3636, [ 0.2540, -0.0594, -0.1945]),
    ("TRP Hb1", A_TRP_HB1_DFT,  1.6046, [ 0.1521, -0.0456, -0.1065]),
]:
    _ac = float(np.trace(_A) / 3.0)
    _ev = sorted(np.linalg.eigvalsh(_A - _ac * np.eye(3)), reverse=True)
    assert abs(_ac - _aiso_pub) < 3e-4, f"{_nm} a_iso mismatch"
    assert max(abs(x - y) for x, y in zip(_ev, sorted(_tqq_pub, reverse=True))) < 3e-4, f"{_nm} T_qq mismatch"

TRP_DFT_LIST = [
    ("Hb1", 0.5, A_TRP_HB1_DFT),
    ("N1",  1.0, A_TRP_N1_DFT),
    ("H1",  0.5, A_TRP_H1_DFT),
    ("H4",  0.5, A_TRP_H4_DFT),
    ("H7",  0.5, A_TRP_H7_DFT),
    ("H2",  0.5, A_TRP_H2_DFT),
    ("H6",  0.5, A_TRP_H6_DFT),
]

# Published avian retinal nocturnal photon budget & behavioral inclination benchmarks:
# Hiscock (2018) Ch. 6 / Hiscock et al. (2019) QRB & Hore (2026) p. 4-5:
#   ~3e6 photons/s per eye (~2e8 min^-1), integration time ~1 min to at most a few minutes.
R_PHOTON_EYE = 3.0e6             # photons s^-1 impinging on double cones of one eye (moonless starlight)
I_EUR_DEG = 67.0                 # Central European migration geomagnetic inclination
I_HIGH_DEG = 85.0                # Steepest inclination at which blackcaps orient (Lefeldt et al. 2015)
COS2_67 = float(np.cos(np.radians(I_EUR_DEG)) ** 2)
COS2_85 = float(np.cos(np.radians(I_HIGH_DEG)) ** 2)

# Non-asymptotic circular CRB requirement (Theorem 2c):
E_5DEG = 2.0 * np.sin(np.radians(2.5))
E_1DEG = 2.0 * np.sin(np.radians(0.5))
I_REQ_5DEG = ((1.0 - 0.5 * E_5DEG**2) ** 2) / (E_5DEG**2)
I_REQ_1DEG = ((1.0 - 0.5 * E_1DEG**2) ** 2) / (E_1DEG**2)

_HAS_SPH_HARM_Y = hasattr(special, "sph_harm_y")


def Ylm(l, m, theta, phi):
    if _HAS_SPH_HARM_Y:
        return special.sph_harm_y(l, m, theta, phi)
    return special.sph_harm(m, l, phi, theta)


# =============================================================================
# SPIN-OPERATOR & BLOCK-DIAGONAL MASTER-EQUATION ENGINE
# =============================================================================
def spin_ops(I_val):
    dim = int(round(2 * I_val + 1))
    m = np.arange(I_val, -I_val - 1, -1.0)
    Sz = np.diag(m).astype(complex)
    Sp = np.zeros((dim, dim), dtype=complex)
    for idx in range(dim - 1):
        Sp[idx, idx + 1] = np.sqrt(I_val * (I_val + 1) - m[idx + 1] * (m[idx + 1] + 1))
    Sx = 0.5 * (Sp + Sp.conj().T)
    Sy = -0.5j * (Sp - Sp.conj().T)
    return Sx, Sy, Sz


def kron_list(ops):
    res = ops[0]
    for op in ops[1:]:
        res = np.kron(res, op)
    return res


def build_rp(nuc_specs, D_mT=0.0, dip_axis=(0.0, 0.0, 1.0), J_mT=0.0):
    dims = [2, 2] + [int(round(2 * sp[1] + 1)) for sp in nuc_specs]
    d = int(np.prod(dims))
    Z = d // 4
    I_list = [np.eye(di, dtype=complex) for di in dims]

    def emb(op, idx):
        ops = list(I_list)
        ops[idx] = op
        return kron_list(ops)

    s1 = [emb(o, 0) for o in spin_ops(0.5)]
    s2 = [emb(o, 1) for o in spin_ops(0.5)]
    Stot = [s1[a] + s2[a] for a in range(3)]
    S12 = sum(s1[a] @ s2[a] for a in range(3))
    P_S = 0.25 * np.eye(d, dtype=complex) - S12
    P_T = 0.75 * np.eye(d, dtype=complex) + S12

    u_factors = [linalg.expm(-1j * np.pi * spin_ops(0.5)[1]),
                 linalg.expm(-1j * np.pi * spin_ops(0.5)[1])]
    for sp in nuc_specs:
        u_factors.append(linalg.expm(-1j * np.pi * spin_ops(sp[1])[1]))
    U_TR = kron_list(u_factors)

    H_int = np.zeros((d, d), dtype=complex)
    conv = GAMMA_E * 1e-3
    for k_idx, (r_idx, I_val, A_mT) in enumerate(nuc_specs):
        Iops = [emb(o, 2 + k_idx) for o in spin_ops(I_val)]
        Se = s1 if r_idx == 0 else s2
        A = np.array(A_mT, dtype=float)
        for a in range(3):
            for b in range(3):
                if abs(A[a, b]) > 0.0:
                    H_int += conv * A[a, b] * (Se[a] @ Iops[b])

    if abs(J_mT) > 0.0:
        H_int += -2.0 * conv * J_mT * S12

    if abs(D_mT) > 0.0:
        u = np.array(dip_axis, dtype=float)
        u /= np.linalg.norm(u)
        s1u = sum(u[a] * s1[a] for a in range(3))
        s2u = sum(u[a] * s2[a] for a in range(3))
        H_int += (2.0 / 3.0) * conv * D_mT * (3.0 * (s1u @ s2u) - S12)

    return {
        "d": d, "Z": Z, "H_int": H_int, "Stot": Stot,
        "s1": s1, "s2": s2, "P_S": P_S, "P_T": P_T, "U_TR": U_TR,
    }


def build_rp_blocks(nuc_specs, D_mT=0.0, dip_axis=(0.0, 0.0, 1.0), J_mT=0.0):
    gen_nucs, z_nucs = [], []
    for sp in nuc_specs:
        A = np.array(sp[2], dtype=float)
        A_nozz = A.copy()
        A_nozz[2, 2] = 0.0
        (z_nucs if np.all(np.abs(A_nozz) == 0.0) else gen_nucs).append(sp)

    dims = [2, 2] + [int(round(2 * sp[1] + 1)) for sp in gen_nucs]
    d_sub = int(np.prod(dims))
    Z_sub = d_sub // 4
    I_list = [np.eye(di, dtype=complex) for di in dims]

    def emb(op, idx):
        ops = list(I_list)
        ops[idx] = op
        return kron_list(ops)

    s1 = [emb(o, 0) for o in spin_ops(0.5)]
    s2 = [emb(o, 1) for o in spin_ops(0.5)]
    Stot = np.array([s1[a] + s2[a] for a in range(3)])
    S12 = sum(s1[a] @ s2[a] for a in range(3))
    P_S = 0.25 * np.eye(d_sub, dtype=complex) - S12
    conv = GAMMA_E * 1e-3

    H_base = np.zeros((d_sub, d_sub), dtype=complex)
    for k_idx, (r_idx, I_val, A_mT) in enumerate(gen_nucs):
        Iops = [emb(o, 2 + k_idx) for o in spin_ops(I_val)]
        Se = s1 if r_idx == 0 else s2
        A = np.array(A_mT, dtype=float)
        for a in range(3):
            for b in range(3):
                if abs(A[a, b]) > 0.0:
                    H_base += conv * A[a, b] * (Se[a] @ Iops[b])

    if abs(J_mT) > 0.0:
        H_base += -2.0 * conv * J_mT * S12

    if abs(D_mT) > 0.0:
        u = np.array(dip_axis, dtype=float)
        u /= np.linalg.norm(u)
        s1u = sum(u[a] * s1[a] for a in range(3))
        s2u = sum(u[a] * s2[a] for a in range(3))
        H_base += (2.0 / 3.0) * conv * D_mT * (3.0 * (s1u @ s2u) - S12)

    m_lists = [np.arange(sp[1], -sp[1] - 1, -1.0) for sp in z_nucs]
    blocks = []
    for m_cfg in (product(*m_lists) if z_nucs else [()]):
        H_blk = H_base.copy()
        for (r_idx, _, A_mT), m_val in zip(z_nucs, m_cfg):
            Se = s1 if r_idx == 0 else s2
            H_blk += conv * float(A_mT[2, 2]) * m_val * Se[2]
        blocks.append(H_blk)

    evals_ps, evecs_ps = np.linalg.eigh(P_S)
    V_S = evecs_ps[:, evals_ps > 0.5]
    return {
        "d_sub": d_sub, "Z_tot": Z_sub * len(blocks),
        "blocks": np.array(blocks), "Stot": Stot, "P_S": P_S, "V_S": V_S,
    }


def phi_S_symK(sys, B_vec, k, g_dep=0.0):
    H = sys["H_int"] + GAMMA_E * sum(B_vec[a] * sys["Stot"][a] for a in range(3))
    evals, evecs = linalg.eigh(H)
    P_eig = evecs.conj().T @ sys["P_S"] @ evecs
    ke = k + g_dep
    diff = evals[:, None] - evals[None, :]
    W = (ke * ke) / (ke * ke + diff * diff)
    phi_eff = float(np.real(np.sum((np.abs(P_eig) ** 2) * W))) / sys["Z"]
    return 0.25 * (g_dep / ke) + (k / ke) * phi_eff


def phi_S_symK_batch(sys_b, B_vecs, k_list=(1.0e6,), g_deps=(0.0,), chunk=256):
    B_vecs = np.atleast_2d(np.asarray(B_vecs, dtype=float))
    N = B_vecs.shape[0]
    pairs = [(k, g) for k in k_list for g in g_deps]
    out = {pair: np.empty(N, dtype=float) for pair in pairs}
    V_S_H = sys_b["V_S"].conj().T
    Stot = sys_b["Stot"]
    blocks = sys_b["blocks"]
    Z_tot = sys_b["Z_tot"]

    for start in range(0, N, chunk):
        end = min(N, start + chunk)
        Bv = B_vecs[start:end]
        Hz = GAMMA_E * (Bv[:, 0, None, None] * Stot[0]
                        + Bv[:, 1, None, None] * Stot[1]
                        + Bv[:, 2, None, None] * Stot[2])
        H_all = blocks[None, :, :, :] + Hz[:, None, :, :]
        evals, evecs = np.linalg.eigh(H_all)
        A = V_S_H @ evecs
        P_eig = A.conj().swapaxes(-1, -2) @ A
        P2 = P_eig.real**2 + P_eig.imag**2
        diff2 = (evals[..., :, None] - evals[..., None, :]) ** 2
        for (k, g) in pairs:
            ke = k + g
            ke2 = ke * ke
            phi_eff = np.sum(P2 * (ke2 / (ke2 + diff2)), axis=(-3, -2, -1)) / Z_tot
            out[(k, g)][start:end] = 0.25 * (g / ke) + (k / ke) * phi_eff
    return out


def super_comm(H):
    d = H.shape[0]
    I = np.eye(d, dtype=complex)
    return -1j * (np.kron(I, H) - np.kron(H.T, I))


def super_anticomm(K):
    d = K.shape[0]
    I = np.eye(d, dtype=complex)
    return -0.5 * (np.kron(I, K) + np.kron(K.T, I))


def super_lindblad(L_list):
    d = L_list[0].shape[0]
    I = np.eye(d, dtype=complex)
    D_mat = np.zeros((d * d, d * d), dtype=complex)
    for L in L_list:
        LdL = L.conj().T @ L
        D_mat += np.kron(L.conj(), L) - 0.5 * (np.kron(I, LdL) + np.kron(LdL.T, I))
    return D_mat


def vec_op(M):
    return np.asarray(M, dtype=complex).reshape(-1, order="F")


def super_T(U_TR):
    d = U_TR.shape[0]
    T = np.zeros((d * d, d * d), dtype=complex)
    for i in range(d):
        for j in range(d):
            E_ij = np.zeros((d, d), dtype=complex)
            E_ij[i, j] = 1.0
            T[:, i + j * d] = vec_op(U_TR @ E_ij.T @ U_TR.conj().T)
    return T


def build_triad(nuc_specs, D12_mT=-0.40, dip12_axis=(0.0, 0.0, 1.0),
                D13_mT=0.0, dip13_axis=(1.0, 0.0, 0.0)):
    dims = [2, 2, 2] + [int(round(2 * sp[1] + 1)) for sp in nuc_specs]
    d = int(np.prod(dims))
    Z = d // 8
    I_list = [np.eye(di, dtype=complex) for di in dims]

    def emb(op, idx):
        ops = list(I_list)
        ops[idx] = op
        return kron_list(ops)

    s1 = [emb(o, 0) for o in spin_ops(0.5)]
    s2 = [emb(o, 1) for o in spin_ops(0.5)]
    s3 = [emb(o, 2) for o in spin_ops(0.5)]
    Stot = [s1[a] + s2[a] + s3[a] for a in range(3)]
    S12 = sum(s1[a] @ s2[a] for a in range(3))
    S23 = sum(s2[a] @ s3[a] for a in range(3))
    S13 = sum(s1[a] @ s3[a] for a in range(3))
    P_S12 = 0.25 * np.eye(d, dtype=complex) - S12
    P_S23 = 0.25 * np.eye(d, dtype=complex) - S23
    rho0 = P_S12 / (2.0 * Z)

    u_factors = [linalg.expm(-1j * np.pi * spin_ops(0.5)[1]) for _ in range(3)]
    for sp in nuc_specs:
        u_factors.append(linalg.expm(-1j * np.pi * spin_ops(sp[1])[1]))
    U_TR = kron_list(u_factors)

    H_int = np.zeros((d, d), dtype=complex)
    conv = GAMMA_E * 1e-3
    for k_idx, (r_idx, I_val, A_mT) in enumerate(nuc_specs):
        Iops = [emb(o, 3 + k_idx) for o in spin_ops(I_val)]
        Se = [s1, s2, s3][r_idx]
        A = np.array(A_mT, dtype=float)
        for a in range(3):
            for b in range(3):
                if abs(A[a, b]) > 0.0:
                    H_int += conv * A[a, b] * (Se[a] @ Iops[b])

    if abs(D12_mT) > 0.0:
        u = np.array(dip12_axis, dtype=float)
        u /= np.linalg.norm(u)
        s1u = sum(u[a] * s1[a] for a in range(3))
        s2u = sum(u[a] * s2[a] for a in range(3))
        H_int += (2.0 / 3.0) * conv * D12_mT * (3.0 * (s1u @ s2u) - S12)

    if abs(D13_mT) > 0.0:
        u = np.array(dip13_axis, dtype=float)
        u /= np.linalg.norm(u)
        s1u = sum(u[a] * s1[a] for a in range(3))
        s3u = sum(u[a] * s3[a] for a in range(3))
        H_int += (2.0 / 3.0) * conv * D13_mT * (3.0 * (s1u @ s3u) - S13)

    return {
        "d": d, "Z": Z, "H_int": H_int, "Stot": Stot,
        "s1": s1, "s2": s2, "s3": s3, "P_S12": P_S12, "P_S23": P_S23,
        "rho0": rho0, "U_TR": U_TR,
    }


def solve_triad_yields(triad, B_vec, k_b, k_f, k_X):
    H = triad["H_int"] + GAMMA_E * sum(B_vec[a] * triad["Stot"][a] for a in range(3))
    K = k_b * triad["P_S12"] + k_f * np.eye(triad["d"], dtype=complex) + k_X * triad["P_S23"]
    M = -1j * H - 0.5 * K
    rhobar = linalg.solve_continuous_lyapunov(M, -triad["rho0"])
    phi_b = float(np.real(np.trace(k_b * triad["P_S12"] @ rhobar)))
    phi_f = float(np.real(np.trace(k_f * rhobar)))
    phi_X = float(np.real(np.trace(k_X * triad["P_S23"] @ rhobar)))
    return phi_b, phi_f, phi_X


# =============================================================================
# SECTION 1: THEOREM 1 — TIME-REVERSAL ADJOINT PARITY SELECTION RULE
# =============================================================================
print("=" * 80)
print("SECTION 1: THEOREM 1 — TIME-REVERSAL ADJOINT PARITY SELECTION RULE")
print("=" * 80)

A_gen = np.array([[0.32, 0.17, -0.25], [0.17, -0.45, 0.21], [-0.25, 0.21, 1.75]])
sys_t1 = build_rp([(0, 0.5, A_gen)], D_mT=-0.45, dip_axis=(0.4, -0.3, 0.866), J_mT=0.18)
T_mat = super_T(sys_t1["U_TR"])
assert np.linalg.norm(T_mat @ T_mat - np.eye(sys_t1["d"] ** 2)) < 1e-13
assert np.linalg.norm(T_mat.conj().T - T_mat) < 1e-13

B_test = B0_EARTH * np.array([0.42, -0.58, 0.697])
H_p = sys_t1["H_int"] + GAMMA_E * sum(B_test[a] * sys_t1["Stot"][a] for a in range(3))
H_m = sys_t1["H_int"] - GAMMA_E * sum(B_test[a] * sys_t1["Stot"][a] for a in range(3))
k_S_asym, k_T_asym = 3.2e6, 0.7e6
K_asym = k_S_asym * sys_t1["P_S"] + k_T_asym * sys_t1["P_T"]
g_loc = 1.5e6
D_loc = super_lindblad([np.sqrt(g_loc) * op for op in (sys_t1["s1"] + sys_t1["s2"])])

L_p = super_comm(H_p) + super_anticomm(K_asym) + D_loc
L_m = super_comm(H_m) + super_anticomm(K_asym) + D_loc
op_err = np.linalg.norm(T_mat @ L_p @ T_mat - L_m.conj().T) / np.linalg.norm(L_p)
print(f"  [1A] Haberkorn M=2 ||T L(+B) T - L(-B)^dag|| / ||L|| = {op_err:.3e}")
assert op_err < 1e-14

rho0_v = vec_op(sys_t1["P_S"] / sys_t1["Z"])
KS_v = vec_op(k_S_asym * sys_t1["P_S"])
phi_p = float(np.real(np.vdot(KS_v, linalg.solve(-L_p, rho0_v))))
phi_m = float(np.real(np.vdot(KS_v, linalg.solve(-L_m, rho0_v))))
print(f"  [1A] Asymmetric Haberkorn + local relaxation: |Phi_S(+B) - Phi_S(-B)| = {abs(phi_p - phi_m):.3e}")
assert abs(phi_p - phi_m) < 1e-14

D_jh = super_lindblad([np.sqrt(0.5 * (k_S_asym + k_T_asym)) * sys_t1["P_S"],
                       np.sqrt(0.5 * (k_S_asym + k_T_asym)) * sys_t1["P_T"]])
L_p_jh = L_p + D_jh
L_m_jh = L_m + D_jh
op_err_jh = np.linalg.norm(T_mat @ L_p_jh @ T_mat - L_m_jh.conj().T) / np.linalg.norm(L_p_jh)
phi_p_jh = float(np.real(np.vdot(KS_v, linalg.solve(-L_p_jh, rho0_v))))
phi_m_jh = float(np.real(np.vdot(KS_v, linalg.solve(-L_m_jh, rho0_v))))
print(f"  [1B] Jones-Hore M=2 ||T L(+B) T - L(-B)^dag|| / ||L|| = {op_err_jh:.3e}, "
      f"|Phi_S(+B) - Phi_S(-B)| = {abs(phi_p_jh - phi_m_jh):.3e}")
assert op_err_jh < 1e-14 and abs(phi_p_jh - phi_m_jh) < 1e-14

# 1C. Kattnig M=3 radical triad: CISS-free polarity breaking in Phi_X and Phi_f
triad_sym = build_triad([(0, 0.5, A_gen)], D12_mT=-0.45, dip12_axis=(0.4, -0.3, 0.866), D13_mT=0.0)
T_tri = super_T(triad_sym["U_TR"])
K_tri = 1.0e6 * triad_sym["P_S12"] + 1.0e6 * np.eye(triad_sym["d"]) + 2.5e7 * triad_sym["P_S23"]
H_tp = triad_sym["H_int"] + GAMMA_E * sum(B_test[a] * triad_sym["Stot"][a] for a in range(3))
H_tm = triad_sym["H_int"] - GAMMA_E * sum(B_test[a] * triad_sym["Stot"][a] for a in range(3))
L_tp = super_comm(H_tp) + super_anticomm(K_tri)
L_tm = super_comm(H_tm) + super_anticomm(K_tri)
op_err_tri = np.linalg.norm(T_tri @ L_tp @ T_tri - L_tm.conj().T) / np.linalg.norm(L_tp)
assert op_err_tri < 1e-14

pb_p, pf_p, px_p = solve_triad_yields(triad_sym, B_test, 1.0e6, 1.0e6, 2.5e7)
pb_m, pf_m, px_m = solve_triad_yields(triad_sym, -B_test, 1.0e6, 1.0e6, 2.5e7)
print(f"  [1C] Kattnig M=3 Triad (no CISS): ||T L(+B) T - L(-B)^dag||/||L|| = {op_err_tri:.3e}")
print(f"       |Phi_b(+B) - Phi_b(-B)| = {abs(pb_p - pb_m):.3e}  (strictly even)")
print(f"       Phi_X(+B) - Phi_X(-B)   = {px_p - px_m:+.6e}  (NONZERO polarity breaking!)")
print(f"       Phi_f(+B) - Phi_f(-B)   = {pf_p - pf_m:+.6e}  (exact opposite)")
assert abs(pb_p - pb_m) < 1e-14
assert abs(px_p - px_m) > 1e-4
assert abs((px_p - px_m) + (pf_p - pf_m)) < 1e-13

# Realistic ErCry4a Kattnig M=3 triad (FAD N5 I=1) on 12x12 spherical grid
N_th_t, N_ph_t = 12, 12
xt, wt = np.polynomial.legendre.leggauss(N_th_t)
tht = np.arccos(xt)
pht = np.linspace(0.0, 2.0 * np.pi, N_ph_t, endpoint=False)
uD70 = (np.sin(np.radians(70.0)), 0.0, np.cos(np.radians(70.0)))

triad_N5_results = {}
for name, D_val in [("RP_C", D_TRPC_MT), ("RP_D", D_TRPD_MT)]:
    tr = build_triad([(0, 1, A_N5)], D12_mT=D_val, dip12_axis=uD70)
    Pb = np.zeros((N_th_t, N_ph_t))
    Pf = np.zeros((N_th_t, N_ph_t))
    Px = np.zeros((N_th_t, N_ph_t))
    for it, th in enumerate(tht):
        st, ct = np.sin(th), np.cos(th)
        for ip, ph in enumerate(pht):
            Bv = B0_EARTH * np.array([st * np.cos(ph), st * np.sin(ph), ct])
            Pb[it, ip], Pf[it, ip], Px[it, ip] = solve_triad_yields(tr, Bv, 1.0e6, 1.0e6, 5.0e7)
    dph_t = 2.0 * np.pi / N_ph_t

    def sh_rms(grid, l):
        c2 = 0.0
        for m in range(-l, l + 1):
            Y = Ylm(l, m, tht[:, None], pht[None, :])
            clm = np.sum(wt[:, None] * grid * np.conj(Y)) * dph_t
            c2 += abs(clm) ** 2
        return float(np.sqrt(c2 / (4.0 * np.pi)))

    a0_x = float(np.sum(wt[:, None] * Px) * dph_t / (4.0 * np.pi))
    Vt_tri = np.stack([
        np.sin(tht)[:, None] * np.cos(pht)[None, :],
        np.sin(tht)[:, None] * np.sin(pht)[None, :],
        np.cos(tht)[:, None] * np.ones_like(pht)[None, :],
    ], axis=-1)
    Wt_tri = wt[:, None] * dph_t
    Q_tri = np.zeros((3, 3))
    for a in range(3):
        for b in range(3):
            Q_tri[a, b] = 7.5 * float(np.sum(
                Wt_tri * (Px - a0_x) * (Vt_tri[..., a] * Vt_tri[..., b] - (1.0 / 3.0 if a == b else 0.0))
            )) / (4.0 * np.pi)
    c2_max_u = float(np.max(np.abs(np.linalg.eigvalsh(Q_tri))))
    i_hemi_x_S51 = 0.5 * (6.0 / 5.0) * (0.51 * c2_max_u) ** 2 / (a0_x * (1.0 - a0_x))
    triad_N5_results[name] = {
        "rms1_b": sh_rms(Pb, 1), "rms1_x": sh_rms(Px, 1), "rms2_x": sh_rms(Px, 2),
        "rms1_f": sh_rms(Pf, 1), "a0_x": a0_x, "i_S51_x": i_hemi_x_S51,
        "dphi_x": float(np.ptp(Px)),
    }
    print(f"  [1D] ErCry4a {name} Kattnig M=3 Triad (k_X=5e7 s^-1): "
          f"Phi_b rms(l=1)={triad_N5_results[name]['rms1_b']:.2e}, "
          f"Phi_X rms(l=1)={triad_N5_results[name]['rms1_x']:.2e}, "
          f"rms(l=2)={triad_N5_results[name]['rms2_x']:.3e}, "
          f"i_hemi(X, S2=0.51)={i_hemi_x_S51:.2e}")
    assert triad_N5_results[name]["rms1_b"] < 1e-14
    assert triad_N5_results[name]["rms1_x"] > 1e-5
    assert abs(triad_N5_results[name]["rms1_x"] - triad_N5_results[name]["rms1_f"]) < 1e-12


# =============================================================================
# SECTION 2: THEOREM 2 — STATIC/SLOW SO(3) FILTERING, CIRCULAR CRB, 15/8 CEILING,
#            AND FAST-MOTION / TWO-SITE SLE DYNAMICAL EXTENSION (THEOREM 2e)
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 2: THEOREM 2 — STATIC/SLOW SO(3) FILTERING & FAST-MOTION SLE EXTENSION")
print("=" * 80)


def fit_maier_saupe_kappa(S2_target):
    x, w = np.polynomial.legendre.leggauss(400)
    P2 = 0.5 * (3.0 * x**2 - 1.0)

    def obj(kap):
        ew = np.exp(kap * (x**2 - 1.0)) * w
        return float(np.sum(ew * P2) / np.sum(ew)) - S2_target

    return float(brentq(obj, -5.0, 5000.0))


def maier_saupe_Sl(kap, l_max=40):
    x, w = np.polynomial.legendre.leggauss(max(400, l_max + 200))
    ew = np.exp(kap * (x**2 - 1.0)) * w
    ew /= np.sum(ew)
    out = {0: 1.0}
    P_prev = np.ones_like(x)
    P_curr = x.copy()
    for l in range(2, l_max + 1):
        P_next = ((2 * l - 1) * x * P_curr - (l - 1) * P_prev) / l
        P_prev, P_curr = P_curr, P_next
        if l % 2 == 0:
            out[l] = float(np.sum(ew * P_curr))
    return out


def cone_Sl(S2_target, l_max=40):
    c0 = 0.5 * (-1.0 + np.sqrt(1.0 + 8.0 * S2_target))
    x_raw, w_raw = np.polynomial.legendre.leggauss(max(400, l_max + 200))
    u = 0.5 * (1.0 - c0) * x_raw + 0.5 * (1.0 + c0)
    w = 0.5 * w_raw
    out = {0: 1.0}
    P_prev = np.ones_like(u)
    P_curr = u.copy()
    for l in range(2, l_max + 1):
        P_next = ((2 * l - 1) * u * P_curr - (l - 1) * P_prev) / l
        P_prev, P_curr = P_curr, P_next
        if l % 2 == 0:
            out[l] = float(np.sum(w * P_curr))
    return float(np.degrees(np.arccos(c0))), out


LMAX_NEEDLE = 800
kap_51 = fit_maier_saupe_kappa(0.51)
kap_60 = fit_maier_saupe_kappa(0.60)
Sl_51 = maier_saupe_Sl(kap_51, l_max=LMAX_NEEDLE)
Sl_60 = maier_saupe_Sl(kap_60, l_max=LMAX_NEEDLE)
beta0_cone, Sl_cone51 = cone_Sl(0.51, l_max=LMAX_NEEDLE)
beta_rigid = float(np.degrees(np.arccos(np.sqrt((2.0 * 0.51 + 1.0) / 3.0))))
Sl_rigid51 = {l: float(special.eval_legendre(l, np.cos(np.radians(beta_rigid)))) for l in range(0, LMAX_NEEDLE + 1, 2)}

x_ms, w_ms = np.polynomial.legendre.leggauss(128)
ew_51 = np.exp(kap_51 * (x_ms**2 - 1.0)) * w_ms
ew_51 /= np.sum(ew_51)
beta_rms_51 = float(np.degrees(np.sqrt(np.sum(ew_51 * (np.arccos(np.abs(x_ms)) ** 2)))))
print(f"  [2A] Majewska et al. (2025) S2=0.51 (static/slow tau_c >> tau_RP): "
      f"Maier-Saupe kappa={kap_51:.4f} (beta_rms={beta_rms_51:.2f} deg)")
print(f"       S2^2={Sl_51[2]**2:.4f}, S4^2={Sl_51[4]**2:.4f}, S6^2={Sl_51[6]**2:.3e}, "
      f"S10^2={Sl_51[10]**2:.3e}, S20^2={Sl_51[20]**2:.3e}")
assert abs(Sl_51[2] - 0.51) < 1e-12
assert Sl_51[10] ** 2 < 1e-5 and Sl_51[20] ** 2 < 1e-15

# 2B. Direct 3D Euler quadrature verification of Theorem 2a (uniaxial & biaxial)
sys_nonax_b = build_rp_blocks([(0, 1, A_N5), (1, 1, A_TRPN1)], D_mT=D_STD_MT, dip_axis=uD70)
N_th_s, N_ph_s = 16, 16
xs16, ws16 = np.polynomial.legendre.leggauss(N_th_s)
ths16 = np.arccos(xs16)
phs16 = np.linspace(0.0, 2.0 * np.pi, N_ph_s, endpoint=False)
B_grid16 = np.array([[B0_EARTH * np.sin(th) * np.cos(ph),
                      B0_EARTH * np.sin(th) * np.sin(ph),
                      B0_EARTH * np.cos(th)] for th in ths16 for ph in phs16])
P16 = phi_S_symK_batch(sys_nonax_b, B_grid16, (1.0e6,), (0.0,))[(1.0e6, 0.0)].reshape(N_th_s, N_ph_s)


def _precompute_ylm_grid(l_vals, th_arr, ph_arr):
    return {(l, m): Ylm(l, m, th_arr[:, None], ph_arr[None, :])
            for l in l_vals for m in range(-l, l + 1)}


YLM_16_EVEN = _precompute_ylm_grid(range(0, 11, 2), ths16, phs16)
c_nonax = {(l, m): complex(np.sum(ws16[:, None] * P16 * np.conj(YLM_16_EVEN[(l, m)])) * (2.0 * np.pi / N_ph_s))
           for l in range(0, 11, 2) for m in range(-l, l + 1)}

u_anch = np.array([0.45, -0.35, np.sqrt(1.0 - 0.45**2 - 0.35**2)])
th_u, ph_u = np.arccos(u_anch[2]), np.arctan2(u_anch[1], u_anch[0]) % (2.0 * np.pi)
atilde_u = {l: float(np.real(sum(c_nonax[(l, m)] * Ylm(l, m, th_u, ph_u) for m in range(-l, l + 1))))
            for l in range(0, 11, 2)}

e3_u = u_anch
e1_u = np.cross([0.0, 0.0, 1.0], e3_u)
e1_u /= np.linalg.norm(e1_u)
e2_u = np.cross(e3_u, e1_u)
R_u_to_mol = np.column_stack([e1_u, e2_u, e3_u])

xb_q, wb_q = np.polynomial.legendre.leggauss(12)
wt_q = np.exp(kap_51 * (xb_q**2 - 1.0)) * wb_q
wt_q /= np.sum(wt_q)
al_q = np.linspace(0.0, 2.0 * np.pi, 10, endpoint=False)
gm_q = np.linspace(0.0, 2.0 * np.pi, 10, endpoint=False)

max_err_2a = 0.0
for th_n_deg in [0.0, 35.0, 70.0]:
    th_n = np.radians(th_n_deg)
    B_mem = B0_EARTH * np.array([np.sin(th_n), 0.0, np.cos(th_n)])
    B_rot_list = []
    for cb in xb_q:
        sb = np.sqrt(max(0.0, 1.0 - cb * cb))
        Ry = np.array([[cb, 0.0, -sb], [0.0, 1.0, 0.0], [sb, 0.0, cb]])
        for al in al_q:
            ca, sa = np.cos(al), np.sin(al)
            Rz_a = np.array([[ca, sa, 0.0], [-sa, ca, 0.0], [0.0, 0.0, 1.0]])
            b2 = Ry @ (Rz_a @ B_mem)
            for gm in gm_q:
                cg, sg = np.cos(gm), np.sin(gm)
                b3 = np.array([b2[0] * cg + b2[1] * sg, -b2[0] * sg + b2[1] * cg, b2[2]])
                B_rot_list.append(R_u_to_mol @ b3)
    vals_rot = phi_S_symK_batch(sys_nonax_b, np.array(B_rot_list), (1.0e6,), (0.0,))[(1.0e6, 0.0)]
    vals_rot = vals_rot.reshape(len(xb_q), len(al_q), len(gm_q))
    val_euler = float(np.sum(wt_q * np.mean(vals_rot, axis=(1, 2))))
    val_spec = sum(Sl_51[l] * atilde_u[l] * float(special.eval_legendre(l, np.cos(th_n)))
                   for l in range(0, 11, 2))
    max_err_2a = max(max_err_2a, abs(val_euler - val_spec))
print(f"  [2B] 3D Wigner-D Theorem 2a vs direct 3D Euler quadrature: max|diff| = {max_err_2a:.3e}")
assert max_err_2a < 1e-6

# Biaxial / restricted-roll check (roll gamma fixed to 0, 1D planar rocking at S2=0.51)
kap_2d = float(brentq(
    lambda k: float(np.sum(np.exp(k * np.cos(np.linspace(0, np.pi, 400))**2)
                           * (0.5 * (3 * np.cos(np.linspace(0, np.pi, 400))**2 - 1)))
                    / np.sum(np.exp(k * np.cos(np.linspace(0, np.pi, 400))**2))) - 0.51,
    0.0, 50.0,
))
th_p = np.linspace(0.0, np.pi, 401)
w_p = np.exp(kap_2d * np.cos(th_p)**2)
w_p /= np.sum(w_p)
M_biax = np.diag([float(np.sum(w_p * np.sin(th_p)**2)), 0.0, float(np.sum(w_p * np.cos(th_p)**2))])
Q_rhomb = np.diag([0.0, -1.0, 1.0])  # maximally rhombic (delta = 1/2)
a2_biax_ratio = float(np.trace(M_biax @ Q_rhomb) / 0.51)
assert abs(a2_biax_ratio - (1.0 + 2.0 * 0.51) / (3.0 * 0.51)) < 1e-3
print(f"  [2B] Biaxial (restricted-roll) l=2 bound at S2=0.51: max Fisher gain = {a2_biax_ratio**2:.2f}x "
      f"(exact ceiling ((1+2S2)/(3S2))^2 = {((1 + 2 * 0.51) / (3 * 0.51))**2:.2f}x)")

# 2C. Static/slow quantum-needle annihilation (Hiscock et al. 2016 N5-TrpN1, tau=10, 20 us; converged l_max=800)
sys_needle_b = build_rp_blocks([(0, 1, A_N5), (1, 1, A_TRPN1)], D_mT=0.0)
N_GL_ND = 1000
x_gl, w_gl = np.polynomial.legendre.leggauss(N_GL_ND)
pos_gl = np.where(x_gl > 0)[0]
B_needle = np.array([[B0_EARTH * np.sqrt(1.0 - x_gl[i]**2), 0.0, B0_EARTH * x_gl[i]] for i in pos_gl])
nd_raw = phi_S_symK_batch(sys_needle_b, B_needle, (1.0e5, 5.0e4), (0.0,))

kap_2deg = fit_maier_saupe_kappa(1.0 - 1.5 * np.radians(2.0) ** 2)
kap_5deg = fit_maier_saupe_kappa(1.0 - 1.5 * np.radians(5.0) ** 2)
Sl_2deg = maier_saupe_Sl(kap_2deg, l_max=LMAX_NEEDLE)
Sl_5deg = maier_saupe_Sl(kap_5deg, l_max=LMAX_NEEDLE)

for tau_us, k_n in [(10.0, 1.0e5), (20.0, 5.0e4)]:
    phi_pos = nd_raw[(k_n, 0.0)]
    phi_nd = np.zeros_like(x_gl)
    phi_nd[pos_gl] = phi_pos
    phi_nd[N_GL_ND - 1 - pos_gl] = phi_pos
    a_nd = {0: 0.5 * float(np.sum(w_gl * phi_nd))}
    P_prev = np.ones_like(x_gl)
    P_curr = x_gl.copy()
    for l in range(2, LMAX_NEEDLE + 1):
        P_next = ((2 * l - 1) * x_gl * P_curr - (l - 1) * P_prev) / l
        P_prev, P_curr = P_curr, P_next
        if l % 2 == 0:
            a_nd[l] = 0.5 * (2 * l + 1) * float(np.sum(w_gl * phi_nd * P_curr))
    i_spec_tot = sum((l * (l + 1) / (2 * l + 1)) * (a_nd[l] ** 2) for l in range(2, LMAX_NEEDLE + 1, 2))
    i_spec_600 = sum((l * (l + 1) / (2 * l + 1)) * (a_nd[l] ** 2) for l in range(2, 601, 2))
    assert abs(i_spec_tot - i_spec_600) / i_spec_tot < 5e-3  # Spectral tail converged by l_max=800
    i_spec_l2 = (6.0 / 5.0) * (a_nd[2] ** 2)
    v0_nd = a_nd[0] * (1.0 - a_nd[0])
    i_hemi_nd_S1 = 0.5 * i_spec_tot / v0_nd
    needle_boost_S1 = i_spec_tot / i_spec_l2
    print(f"  [2C] Static/Slow Quantum Needle [FAD(N5)-Trp(N1)] (D=0, tau={tau_us:.0f} us, S2=1, lmax={LMAX_NEEDLE}):")
    print(f"       l>=4 share = {100.0 * (1.0 - 1.0 / needle_boost_S1):.1f}% (boost over l=2 = {needle_boost_S1:.2f}x, i_hemi={i_hemi_nd_S1:.3e})")
    for lbl, Sl_map in [
        (f"Static wobble 2 deg (S2={Sl_2deg[2]:.4f})", Sl_2deg),
        (f"Static wobble 5 deg (S2={Sl_5deg[2]:.4f})", Sl_5deg),
        ("Static Maier-Saupe S2=0.60", Sl_60),
        ("Static Maier-Saupe S2=0.51", Sl_51),
        (f"Static Cone (beta0={beta0_cone:.2f} deg) S2=0.51", Sl_cone51),
        (f"Static Rigid tilt (beta*={beta_rigid:.2f} deg) S2=0.51", Sl_rigid51),
    ]:
        tot_m = sum((l * (l + 1) / (2 * l + 1)) * ((Sl_map[l] * a_nd[l]) ** 2) for l in range(2, LMAX_NEEDLE + 1, 2))
        l2_m = (6.0 / 5.0) * ((Sl_map[2] * a_nd[2]) ** 2)
        l4_share = 100.0 * (1.0 - l2_m / tot_m)
        print(f"       {lbl:48s}: boost={tot_m / l2_m:5.3f}x, l>=4={l4_share:5.2f}%, "
              f"i_hemi drop={i_spec_tot / tot_m:5.1f}x")
        if tau_us == 20.0 and "5 deg" in lbl:
            assert tot_m / l2_m < 1.05
        if tau_us == 20.0 and "Maier-Saupe S2=0.51" in lbl:
            assert l4_share < 0.05
    if tau_us == 20.0:
        assert needle_boost_S1 > 8.0

# 2D. Non-asymptotic circular CRB & 15/8 minimax retinal geometry ceiling
assert abs(I_REQ_5DEG - 130.3975) < 1e-3
assert abs(I_REQ_1DEG - 3281.89) < 0.02
I_c_deg = float(np.degrees(np.arcsin(1.0 / np.sqrt(3.0))))
for inc_deg, expected_ratio in [(0.0, 1.875), (I_c_deg, 1.25), (67.0, 1.6637), (85.0, 1.8643)]:
    s2I = np.sin(np.radians(inc_deg)) ** 2
    c2I = 1.0 - s2I
    rat = (15.0 / 8.0) * c2I if s2I <= 1.0 / 3.0 else (15.0 * s2I**2) / (2.0 * (5.0 * s2I - 1.0))
    u_grid = np.linspace(0.0, 1.0, 10001)
    rat_num = float(np.max((15.0 / 8.0) * (4.0 * s2I * u_grid + (1.0 - 5.0 * s2I) * u_grid**2)))
    assert abs(rat - rat_num) < 1e-6 and abs(rat - expected_ratio) < 1e-3
print(f"  [2D] Circular CRB (5 deg: I_bar >= {I_REQ_5DEG:.4f}; 1 deg: {I_REQ_1DEG:.2f}) & "
      f"15/8 Retinal Ceiling verified (I=67: 1.6637x, I=85: 1.8643x).")

# 2E. NEW (Reviewer Point 2): Theorem 2e — Exact Two-Site Stochastic Liouville Equation (SLE)
#     for 10-deg (+/-5 deg) Rocking of FAD N5 (I=1) + Tilted Trp (reproducing Hiscock et al. 2016 Fig. 4.6)
#     AND Fast-Motion Limit (k_r -> inf) of Uniaxial Fluid-Membrane Wobble at S2 = 0.51!
print("\n  [2E] Theorem 2e — Exact Two-Site SLE (10-deg = +/-5 deg Rocking, tau=100 us, Hiscock 2016 Fig. 4.6):")
dims_sle = [2, 2, 3, 2]
D_sle = 24
Z_sle = 6


def _emb_sle(op, idx):
    ops = [np.eye(di, dtype=complex) for di in dims_sle]
    ops[idx] = op
    return kron_list(ops)


S1_sle = [_emb_sle(o, 0) for o in spin_ops(0.5)]
S2_sle = [_emb_sle(o, 1) for o in spin_ops(0.5)]
I1_sle = [_emb_sle(o, 2) for o in spin_ops(1.0)]
I2_sle = [_emb_sle(o, 3) for o in spin_ops(0.5)]
PS_sle = 0.25 * np.eye(D_sle, dtype=complex) - sum(S1_sle[a] @ S2_sle[a] for a in range(3))
ID_sle = np.eye(D_sle, dtype=complex)


def _Ry(ang):
    c, s = np.cos(ang), np.sin(ang)
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])


R30_sle = _Ry(np.radians(30.0))
A_Trp_tilt_sle = R30_sle @ np.diag([-0.0636, -0.0636, 1.0812]) @ R30_sle.T


def _build_H_sle(A1, A2):
    H = np.zeros((D_sle, D_sle), dtype=complex)
    for a in range(3):
        for b in range(3):
            if abs(A1[a, b]) > 1e-12:
                H += GAMMA_E_MT_US * A1[a, b] * (S1_sle[a] @ I1_sle[b])
            if abs(A2[a, b]) > 1e-12:
                H += GAMMA_E_MT_US * A2[a, b] * (S2_sle[a] @ I2_sle[b])
    return H


def _phiS_stat_sle(Hhf, th, k_us=0.01):
    H = Hhf + GAMMA_E_MT_US * 0.05 * (np.sin(th) * (S1_sle[0] + S2_sle[0])
                                      + np.cos(th) * (S1_sle[2] + S2_sle[2]))
    E, V = np.linalg.eigh(H)
    PSe = V.conj().T @ PS_sle @ V
    dw = E[:, None] - E[None, :]
    return float(np.real(np.sum((np.abs(PSe) ** 2) * (k_us**2 / (k_us**2 + dw**2))) / Z_sle))


beta_rock = np.radians(5.0)
A1_p_sle = _Ry(+beta_rock) @ A_FAD_N5_DFT @ _Ry(+beta_rock).T
A1_m_sle = _Ry(-beta_rock) @ A_FAD_N5_DFT @ _Ry(-beta_rock).T
H_rig_sle = _build_H_sle(A_FAD_N5_DFT, A_Trp_tilt_sle)
H_p_sle = _build_H_sle(A1_p_sle, A_Trp_tilt_sle)
H_m_sle = _build_H_sle(A1_m_sle, A_Trp_tilt_sle)
H_bar_sle = 0.5 * (H_p_sle + H_m_sle)
dH_sle = 0.5 * (H_p_sle - H_m_sle)
dH_norm_s = float(np.linalg.norm(dH_sle, 2)) * 1e6  # s^-1
kr_crit_est = (dH_norm_s ** 2) / (2.0 * 1.0e4)


def phiS_two_site_sle(th, kr_us, k_us=0.01):
    HZ = GAMMA_E_MT_US * 0.05 * (np.sin(th) * (S1_sle[0] + S2_sle[0])
                                 + np.cos(th) * (S1_sle[2] + S2_sle[2]))
    E, V = np.linalg.eigh(H_bar_sle + HZ)
    Vh = V.conj().T
    dHe = Vh @ dH_sle @ V
    PSe = Vh @ PS_sle @ V
    rho0 = (PSe / Z_sle).ravel()
    i_dw = 1j * (E[:, None] - E[None, :]).ravel()
    Ld = np.kron(dHe, ID_sle) - np.kron(ID_sle, dHe.T)
    inv_d = 1.0 / (k_us + 2.0 * kr_us + i_dw)
    Aeff = (Ld * inv_d[None, :]) @ Ld
    Aeff[np.arange(D_sle * D_sle), np.arange(D_sle * D_sle)] += (k_us + i_dw)
    rtot = np.linalg.solve(Aeff, rho0)
    return float(np.real(k_us * np.vdot(PSe.ravel(), rtot)))


# Boundary checks: kr=0 vs static yield average, kr->inf vs motionally averaged H_bar
th90 = np.radians(90.0)
p_sle_0 = phiS_two_site_sle(th90, 0.0, 0.01)
p_stat_0 = 0.5 * (_phiS_stat_sle(H_p_sle, th90, 0.01) + _phiS_stat_sle(H_m_sle, th90, 0.01))
p_sle_inf = phiS_two_site_sle(th90, 1.0e10, 0.01)
p_hbar_inf = _phiS_stat_sle(H_bar_sle, th90, 0.01)
print(f"       ||Delta H||_op = {dH_norm_s:.3e} s^-1, analytical Redfield crossover ||dH||^2/(2k) = {kr_crit_est:.2e} s^-1")
print(f"       Boundary checks: |SLE(0) - static_avg|={abs(p_sle_0 - p_stat_0):.2e}, "
      f"|SLE(inf) - H_bar|={abs(p_sle_inf - p_hbar_inf):.2e}")
assert abs(p_sle_0 - p_stat_0) < 1e-12 and abs(p_sle_inf - p_hbar_inf) < 1e-6

ang_sle_deg = np.array([0.0, 89.0, 89.8, 90.0])
ang_sle = np.radians(ang_sle_deg)
v_rig = np.array([_phiS_stat_sle(H_rig_sle, a, 0.01) for a in ang_sle])
v_hbar = np.array([_phiS_stat_sle(H_bar_sle, a, 0.01) for a in ang_sle])
nd_rig = v_rig[1] - v_rig[3]
nd_hbar = v_hbar[1] - v_hbar[3]
print(f"       Rigid (0 deg)   : Phi(0)={v_rig[0]:.4f}, Phi(89)={v_rig[1]:.4f}, Phi(90)={v_rig[3]:.4f}, "
      f"needle(89->90)={nd_rig:+.5f}, slope(89.8)={(v_rig[2]-v_rig[3])/np.radians(0.2):+.2f}/rad")
print(f"       Fast H_bar (inf): Phi(0)={v_hbar[0]:.4f}, Phi(89)={v_hbar[1]:.4f}, Phi(90)={v_hbar[3]:.4f}, "
      f"needle(89->90)={nd_hbar:+.5f} ({100*nd_hbar/nd_rig:5.1f}%), "
      f"slope(89.8)={(v_hbar[2]-v_hbar[3])/np.radians(0.2):+.2f}/rad")

sle_needles = {}
for kr_s in [0.0, 1e6, 1e8, 1e10, 3e10, 1e11, 1e12]:
    vk = np.array([phiS_two_site_sle(a, kr_s * 1e-6, 0.01) for a in ang_sle])
    nd_k = vk[1] - vk[3]
    sle_needles[kr_s] = nd_k
    print(f"       kr={kr_s:7.1e} s^-1 : Phi(0)={vk[0]:.4f}, Phi(89)={vk[1]:.4f}, Phi(90)={vk[3]:.4f}, "
          f"needle={nd_k:+.5f} ({100*nd_k/nd_rig:5.1f}%), slope={(vk[2]-vk[3])/np.radians(0.2):+.2f}/rad")
# Static (kr=0) destroys >95% of needle; intermediate kr=1e8-1e10 washes out needle; fast kr=1e12 restores >80%!
assert sle_needles[0.0] < 0.05 * nd_rig
assert sle_needles[1e8] < 0.01 * nd_rig
assert sle_needles[1e10] < 0.05 * nd_rig
assert sle_needles[1e11] > 0.40 * nd_rig
assert sle_needles[1e12] > 0.80 * nd_rig
assert nd_hbar > 0.90 * nd_rig

# Fast-motion limit (kr -> inf) of uniaxial whole-protein membrane wobble at S2=0.51
# Shows nonlinear Phi_S(H_bar) retains l=4,6 harmonics -> strictly l=2 quadrupolar rule applies ONLY to static/slow regime!
def _uniaxial_fast_A(A, s2_val):
    a_iso = np.trace(A) / 3.0
    T = A - a_iso * np.eye(3)
    tzz = T[2, 2]
    return a_iso * np.eye(3) + s2_val * np.diag([-0.5 * tzz, -0.5 * tzz, tzz])


u48, w48 = np.polynomial.legendre.leggauss(48)
H_u51 = _build_H_sle(_uniaxial_fast_A(A_FAD_N5_DFT, 0.51), _uniaxial_fast_A(A_TRP_H1_DFT, 0.51))
f48_u51 = np.array([_phiS_stat_sle(H_u51, np.arccos(u), 0.01) for u in u48])
c2_u51 = 2.5 * float(np.sum(w48 * f48_u51 * special.eval_legendre(2, u48)))
c4_u51 = 4.5 * float(np.sum(w48 * f48_u51 * special.eval_legendre(4, u48)))
c6_u51 = 6.5 * float(np.sum(w48 * f48_u51 * special.eval_legendre(6, u48)))
print(f"       Fast uniaxial H_bar at S2=0.51: N5_bar=({(_uniaxial_fast_A(A_FAD_N5_DFT, 0.51)[0,0]):+.3f}, "
      f"{(_uniaxial_fast_A(A_FAD_N5_DFT, 0.51)[2,2]):+.3f}) mT, |c4/c2|={abs(c4_u51/c2_u51):.3f}, "
      f"|c6/c2|={abs(c6_u51/c2_u51):.3f} (non-quadrupolar in fast limit)")
assert abs(c4_u51 / c2_u51) > 0.20


# =============================================================================
# SECTION 3: THEOREM 3 — OPEN-QUANTUM SPEED, RELAXATION, & STINESPRING QFI BOUNDS
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 3: THEOREM 3 — OPEN-QUANTUM SPEED, 4TH-POWER RELAXATION, & QFI CEILINGS")
print("=" * 80)

k_ref = 1.0e6
speed_ceil = GAMMA_E * B0_EARTH / k_ref
qfi_ceil_sym = 2.0 * (2.0 * GAMMA_E * B0_EARTH / k_ref) ** 2
qfi_ceil_gen = 4.0 * (2.0 * GAMMA_E * B0_EARTH / k_ref) ** 2
print(f"  [3A] Speed ceiling (M=2, B0=50 uT, tau=1 us): |dPhi/dtheta| <= {speed_ceil:.4f} rad^-1")
print(f"       QFI ceiling: symmetric K=kI -> {qfi_ceil_sym:.2f} rad^-2; general K>=k_min I -> {qfi_ceil_gen:.2f} rad^-2")

A_N5_z = np.diag([0.0, 0.0, 1.757])
sys_Z1 = build_rp([(0, 1, A_N5_z)], D_mT=0.0)
th_arr = np.linspace(0.05, 0.5 * np.pi - 0.05, 19)
dth = 1e-4

max_slope_Z1 = 0.0
max_c_fish_Z1 = 0.0
for th in th_arr:
    Bp = B0_EARTH * np.array([np.sin(th + dth), 0.0, np.cos(th + dth)])
    Bm = B0_EARTH * np.array([np.sin(th - dth), 0.0, np.cos(th - dth)])
    B0 = B0_EARTH * np.array([np.sin(th), 0.0, np.cos(th)])
    p0 = phi_S_symK(sys_Z1, B0, k_ref)
    dp = (phi_S_symK(sys_Z1, Bp, k_ref) - phi_S_symK(sys_Z1, Bm, k_ref)) / (2.0 * dth)
    max_slope_Z1 = max(max_slope_Z1, abs(dp))
    max_c_fish_Z1 = max(max_c_fish_Z1, dp**2 / (p0 * (1.0 - p0)))
assert max_slope_Z1 <= speed_ceil and max_c_fish_Z1 <= qfi_ceil_sym


def qfi_sld_time_tagged(sys, theta, k, n_grid=2000, t_max_tau=20.0):
    """Exact time-tagged SLD QFI integral int_0^inf k e^{-kt} F_Q(rho_theta(t)) dt.

    Uses exact Duhamel derivative drho/dtheta = -i [G_tilde(t), rho(t)] with
    G_tilde(t) = int_0^t e^{-i H u} G e^{+i H u} du (eigenbasis factor (e^{-i dw t} - 1)/(-i dw))
    and a dense uniform grid resolving ~309 rad/us hyperfine oscillations (avoiding Laguerre aliasing).
    """
    H = sys["H_int"] + GAMMA_E * B0_EARTH * (np.sin(theta) * sys["Stot"][0] + np.cos(theta) * sys["Stot"][2])
    G = GAMMA_E * B0_EARTH * (np.cos(theta) * sys["Stot"][0] - np.sin(theta) * sys["Stot"][2])
    evals, evecs = linalg.eigh(H)
    P0 = sys["P_S"] / sys["Z"]
    P0_e = evecs.conj().T @ P0 @ evecs
    G_e = evecs.conj().T @ G @ evecs
    dw = evals[:, None] - evals[None, :]
    dw_safe = np.where(np.abs(dw) > 1e-10, dw, 1.0)

    # Independent finite-difference cross-check of Duhamel drho_t at t = 1.3/k
    t_chk = 1.3 / k
    dth_fd = 1e-6
    Hp_fd = sys["H_int"] + GAMMA_E * B0_EARTH * (np.sin(theta + dth_fd) * sys["Stot"][0] + np.cos(theta + dth_fd) * sys["Stot"][2])
    Hm_fd = sys["H_int"] + GAMMA_E * B0_EARTH * (np.sin(theta - dth_fd) * sys["Stot"][0] + np.cos(theta - dth_fd) * sys["Stot"][2])
    Up_fd, Um_fd = linalg.expm(-1j * Hp_fd * t_chk), linalg.expm(-1j * Hm_fd * t_chk)
    drho_fd = (Up_fd @ P0 @ Up_fd.conj().T - Um_fd @ P0 @ Um_fd.conj().T) / (2.0 * dth_fd)
    X_chk = np.where(np.abs(dw) > 1e-10, (np.exp(-1j * dw_safe * t_chk) - 1.0) / (-1j * dw_safe), t_chk)
    rho_chk_e = P0_e * np.exp(-1j * dw * t_chk)
    drho_an_e = -1j * ((G_e * X_chk) @ rho_chk_e - rho_chk_e @ (G_e * X_chk))
    drho_an = evecs @ drho_an_e @ evecs.conj().T
    assert float(np.linalg.norm(drho_an - drho_fd)) < 1e-7

    ts = np.linspace(0.0, t_max_tau / k, n_grid + 1)
    fq_vals = np.empty_like(ts)
    for idx_t, t in enumerate(ts):
        rho_t = P0_e * np.exp(-1j * dw * t)
        X_mat = np.where(np.abs(dw) > 1e-10, (np.exp(-1j * dw_safe * t) - 1.0) / (-1j * dw_safe), t)
        G_int = G_e * X_mat
        drho_t = -1j * (G_int @ rho_t - rho_t @ G_int)
        lam, U_r = linalg.eigh(rho_t)
        lam = np.maximum(lam, 0.0)
        dr_b = U_r.conj().T @ drho_t @ U_r
        denom = lam[:, None] + lam[None, :]
        mask = denom > 1e-13
        fq_t = 2.0 * float(np.real(np.sum(np.where(mask, (np.abs(dr_b) ** 2) / np.where(mask, denom, 1.0), 0.0))))
        fq_vals[idx_t] = k * np.exp(-k * t) * fq_t
    return float(np.trapezoid(fq_vals, ts) if hasattr(np, "trapezoid") else np.trapz(fq_vals, ts))


fq_Z1_45 = qfi_sld_time_tagged(sys_Z1, np.pi / 4.0, k_ref)
print(f"  [3B] [FAD(N5)-Z] (tau=1 us): max|dPhi/dth|={max_slope_Z1:.4f}, max I_C={max_c_fish_Z1:.4f}, "
      f"exact time-tagged SLD QFI={fq_Z1_45:.2f} rad^-2 <= {qfi_ceil_sym:.2f} (gap {qfi_ceil_sym / fq_Z1_45:.2f}x)")
assert max_c_fish_Z1 <= fq_Z1_45 <= qfi_ceil_sym

# 3C. Fourth-power relaxation bound
for g_dep in [0.0, 1.0e6, 5.0e6, 1.0e7]:
    th_p = np.pi / 4.0
    Bp = B0_EARTH * np.array([np.sin(th_p + dth), 0.0, np.cos(th_p + dth)])
    Bm = B0_EARTH * np.array([np.sin(th_p - dth), 0.0, np.cos(th_p - dth)])
    dp = abs(phi_S_symK(sys_Z1, Bp, k_ref, g_dep) - phi_S_symK(sys_Z1, Bm, k_ref, g_dep)) / (2.0 * dth)
    bnd = 1.5 * k_ref * GAMMA_E * B0_EARTH / ((k_ref + g_dep) ** 2)
    assert dp <= bnd + 1e-12
    print(f"  [3C] Global depolarization g={g_dep:7.1e} s^-1: |dPhi/dth|={dp:.5f} <= bound {bnd:.5f}")

# 3D. Asymmetric Haberkorn vs Jones-Hore check on ErCry4a RP_D (FAD N5 I=1)
sys_jh_rpd = build_rp([(0, 1, A_N5)], D_mT=D_TRPD_MT, dip_axis=uD70)
K_jh_asym = 2.0e6 * sys_jh_rpd["P_S"] + 1.0e6 * sys_jh_rpd["P_T"]
D_jh_rpd = super_lindblad([np.sqrt(1.5e6) * sys_jh_rpd["P_S"], np.sqrt(1.5e6) * sys_jh_rpd["P_T"]])
th_chk_jh = np.linspace(0.0, np.pi, 13)
vals_hab_jh, vals_jh_jh = [], []
for th in th_chk_jh:
    H = sys_jh_rpd["H_int"] + GAMMA_E * B0_EARTH * (np.sin(th) * sys_jh_rpd["Stot"][0] + np.cos(th) * sys_jh_rpd["Stot"][2])
    L_h = super_comm(H) + super_anticomm(K_jh_asym)
    L_j = L_h + D_jh_rpd
    r0v = vec_op(sys_jh_rpd["P_S"] / sys_jh_rpd["Z"])
    ksv = vec_op(2.0e6 * sys_jh_rpd["P_S"])
    vals_hab_jh.append(float(np.real(np.vdot(ksv, linalg.solve(-L_h, r0v)))))
    vals_jh_jh.append(float(np.real(np.vdot(ksv, linalg.solve(-L_j, r0v)))))
print(f"  [3D] Asymmetric ErCry4a RP_D (k_S=2e6, k_T=1e6): Haberkorn dPhi={np.ptp(vals_hab_jh):.5f} vs "
      f"Jones-Hore dPhi={np.ptp(vals_jh_jh):.5f} (ratio {np.ptp(vals_hab_jh) / np.ptp(vals_jh_jh):.2f}x)")
assert np.ptp(vals_jh_jh) < np.ptp(vals_hab_jh)


# =============================================================================
# SECTION 4: THEOREM 4 — HORE (2026) RECONCILIATION, ZEEMAN-DIPOLE INTERFERENCE,
#            MULTI-NUCLEUS DILUTION UP TO SPECIFIC 14-NUCLEUS MODELS,
#            ASYMMETRIC KINETICS VS. DIPOLAR TEST, & PARAMETRIC CROSSOVER m_crit
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 4: THEOREM 4 — HORE (2026) RECONCILIATION, 14-NUC SCALING, & ASYMMETRIC KINETICS")
print("=" * 80)


def lambda_bessel(l, x):
    if abs(x) < 1e-12:
        return 1.0 if l == 0 else 0.0
    return float(special.iv(l + 0.5, x) / special.iv(0.5, x))


# 4A. Exact Hore (2026) Eqs. [1]-[4] reproduction & analytical Theorem 4 with Zeeman-dipole interference
u64_h, w64_h = np.polynomial.legendre.leggauss(64)
ph32_h = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
B_HALF_HORE = 4.0e-3
PHI_T0_HORE = 0.73
DPHI_ISO_HORE = 0.25


def hore_phiT(B_T, dphi_iso=DPHI_ISO_HORE, B_half=B_HALF_HORE):
    return (PHI_T0_HORE - dphi_iso) + dphi_iso / (1.0 + (B_T / B_half) ** 2)


def hore_dphiT_dB(B_T, dphi_iso=DPHI_ISO_HORE, B_half=B_HALF_HORE):
    return -2.0 * dphi_iso * B_T / (B_half**2 * (1.0 + (B_T / B_half) ** 2) ** 2)


def hore_delta_phi_exact(mu, r_dist, dphi_iso=DPHI_ISO_HORE, include_bgmf=True):
    x = mu * B0_EARTH / KT_HORE
    wt = w64_h * np.exp(x * (u64_h - 1.0))
    wt /= np.sum(wt)
    pref = MU0_OVER_4PI * mu / (r_dist ** 3)
    ca = u64_h
    sa = np.sqrt(np.maximum(0.0, 1.0 - ca**2))
    bg = B0_EARTH if include_bgmf else 0.0
    B0_arr = np.sqrt((pref * sa) ** 2 + (bg + 2.0 * pref * ca) ** 2)
    p0 = float(np.sum(wt * hore_phiT(B0_arr, dphi_iso)))
    ca2, sa2 = ca[:, None], sa[:, None]
    cp, sp = np.cos(ph32_h)[None, :], np.sin(ph32_h)[None, :]
    B90_arr = np.sqrt((2.0 * pref * sa2 * cp) ** 2 + (pref * sa2 * sp) ** 2 + (bg - pref * ca2) ** 2)
    p90 = float(np.sum(wt[:, None] * np.mean(hore_phiT(B90_arr, dphi_iso), axis=1, keepdims=True)))
    return p90 - p0, 0.5 * (p90 + p0)


def theorem4_analytic_full(mu, r_dist, dphi_iso=DPHI_ISO_HORE, lmax=8):
    """Exact Theorem 4 Boltzmann-Bessel law: pure dipolar (Lambda_2+) + O(B0/Beq) Zeeman-dipole interference (Lambda_1+)."""
    x = mu * B0_EARTH / KT_HORE
    B_eq = MU0_OVER_4PI * mu / (r_dist ** 3)
    s = np.sqrt(1.0 + 3.0 * u64_h**2)
    B = B_eq * s
    g = hore_phiT(B, dphi_iso)
    h = hore_dphiT_dB(B, dphi_iso) / s
    dp_dip = 0.0
    for l in range(2, lmax + 1, 2):
        Pl = special.eval_legendre(l, u64_h)
        cl = 0.5 * (2 * l + 1) * float(np.sum(w64_h * g * Pl))
        dp_dip += cl * lambda_bessel(l, x) * (float(special.eval_legendre(l, 0.0)) - 1.0)
    t1_0 = 0.0
    for l in range(1, lmax + 1, 2):
        Pl = special.eval_legendre(l, u64_h)
        dl = 0.5 * (2 * l + 1) * float(np.sum(w64_h * (u64_h * h) * Pl))
        t1_0 += 3.0 * dl * lambda_bessel(l, x)
    t2_diff = 0.0
    for l in range(2, lmax + 1, 2):
        Pl = special.eval_legendre(l, u64_h)
        el = 0.5 * (2 * l + 1) * float(np.sum(w64_h * h * Pl))
        dlam = (l / (2 * l + 1)) * lambda_bessel(l - 1, x) + ((l + 1) / (2 * l + 1)) * lambda_bessel(l + 1, x)
        t2_diff += -el * dlam * (float(special.eval_legendre(l, 0.0)) - 1.0)
    dp_int = B0_EARTH * (-t1_0 + t2_diff)
    return dp_dip, dp_int, dp_dip + dp_int


def hore_hybrid_opt(mu, dphi_iso=DPHI_ISO_HORE, include_bgmf=True):
    R = (3.0 * mu / (4.0 * np.pi * M_S_MAG)) ** (1.0 / 3.0)
    best_dp, best_rat, best_pb = -1.0, 4.2, 0.6
    for rat in np.linspace(3.5, 5.0, 31):
        dp, pb = hore_delta_phi_exact(mu, rat * R, dphi_iso=dphi_iso, include_bgmf=include_bgmf)
        if dp > best_dp:
            best_dp, best_rat, best_pb = dp, rat, pb
    a2 = best_dp / 1.5
    i_hemi = 0.5 * (6.0 / 5.0) * (a2 ** 2) / (best_pb * (1.0 - best_pb))
    return best_dp, best_rat, i_hemi


print("  [4A] Hore (2026) Reproduction (T=40 C, B1/2=4 mT, dPhi_iso=0.25) & Theorem 4 Full Bessel Law:")
hore_pub_gains = {20: 4.9, 30: 34.0, 40: 140.0, 50: 350.0}
for R_nm in [15, 20, 25, 30, 40, 50]:
    R_m = R_nm * 1e-9
    mu = (4.0 / 3.0) * np.pi * (R_m ** 3) * M_S_MAG
    x = mu * B0_EARTH / KT_HORE
    dp_opt, rat_opt, _ = hore_hybrid_opt(mu, DPHI_ISO_HORE, True)
    dp_dip, dp_int, dp_th4 = theorem4_analytic_full(mu, rat_opt * R_m, DPHI_ISO_HORE)
    gain_14 = dp_opt / 8.5e-5
    rel_err = abs(dp_th4 - dp_opt) / dp_opt
    print(f"       R={R_nm:2d} nm (m={mu*1e15:.4f} fAm2, x={x:.3f}, r/R={rat_opt:.2f}): "
          f"dPhi_ex={dp_opt:.4e} | Th4(dip={dp_dip:.3e} + int={dp_int:.3e} [{100*dp_int/dp_th4:4.1f}%]) "
          f"err={rel_err:.2e} | gain/8.5e-5={gain_14:6.2f}")
    if R_nm in hore_pub_gains:
        assert abs(gain_14 - hore_pub_gains[R_nm]) / hore_pub_gains[R_nm] < 0.03
    if R_nm >= 20:
        assert rel_err < 0.02

# 4B. Exact Multi-Nucleus Dilution Sequence n_nuc = 2 -> 14 (D=0, k=1 us^-1, Hiscock Tables A.1-A.2)
#     NOTE: Explicitly NOT converged at n_nuc = 14 (still falls >3x in dPhi_T and >18x in i_hemi from 10 to 14).
print("\n  [4B] Exact Multi-Nucleus Dilution Sequence (n_nuc=2..14, D=0, k=1 us^-1, Hiscock 2018 Tables A.1-A.2):")


def _build_rad_block(nuc_list):
    Se = spin_ops(0.5)
    dims = [2] + [int(round(2 * I + 1)) for _, I, _ in nuc_list]
    D = int(np.prod(dims))
    Z = D // 2

    def emb(op, idx):
        r = np.array([[1.0 + 0j]])
        for i, d_i in enumerate(dims):
            r = np.kron(r, op if i == idx else np.eye(d_i, dtype=complex))
        return r

    S_full = [emb(Se[a], 0) for a in range(3)]
    H_hf = np.zeros((D, D), dtype=complex)
    for k_i, (_, I, A) in enumerate(nuc_list):
        Iops = spin_ops(I)
        If = [emb(Iops[b], k_i + 1) for b in range(3)]
        for a in range(3):
            for b in range(3):
                if abs(A[a, b]) > 1e-12:
                    H_hf += (GAMMA_E_MT_US * A[a, b]) * (S_full[a] @ If[b])
    return H_hf, S_full, Z


def _build_fad_blocks(n1):
    """Exact H8-methyl spin-symmetry decomposition (I_H8 = 3/2 [wt 1] + 1/2 [wt 2]) on FAD."""
    base = [("N5", 1.0, A_FAD_N5_DFT), ("N10", 1.0, A_FAD_N10_DFT), ("H6", 0.5, A_FAD_H6_DFT)]
    if n1 <= 3:
        b = _build_rad_block(base[:n1])
        return [(1, *b)], b[2]
    elif n1 == 4:
        b = _build_rad_block(base + [("H8a", 0.5, A_FAD_H8_DFT)])
        return [(1, *b)], b[2]
    elif n1 == 5:
        b1 = _build_rad_block(base + [("H8_t", 1.0, A_FAD_H8_DFT)])
        b0 = _build_rad_block(base)
        return [(1, *b1), (1, *b0)], b1[2] + b0[2]
    elif n1 == 7:
        b3 = _build_rad_block(base + [("H8_q", 1.5, A_FAD_H8_DFT), ("Hb1", 0.5, A_FAD_HB_DFT)])
        b1 = _build_rad_block(base + [("H8_d", 0.5, A_FAD_H8_DFT), ("Hb1", 0.5, A_FAD_HB_DFT)])
        return [(1, *b3), (2, *b1)], b3[2] + 2 * b1[2]
    raise ValueError(n1)


def _spec_bincount(blocks, Z_tot, B_mT, n_fft, half_n, dw):
    g = np.zeros((9, n_fft), dtype=complex)
    for wt, H_hf, S_full, _ in blocks:
        H = H_hf.copy()
        for a in range(3):
            if abs(B_mT[a]) > 0.0:
                H += (GAMMA_E_MT_US * B_mT[a]) * S_full[a]
        E, V = np.linalg.eigh(H)
        # Exploit block structure of S_e = sigma/2 \otimes I_Z (first index is electron spin!)
        D_h = V.shape[0] // 2
        Vt = V[:D_h, :]
        Vb = V[D_h:, :]
        Atb = Vt.conj().T @ Vb
        Abt = Atb.conj().T
        Att = Vt.conj().T @ Vt
        Abb = Vb.conj().T @ Vb
        M = [0.5 * (Atb + Abt), -0.5j * (Atb - Abt), 0.5 * (Att - Abb)]
        W_freq = (E[:, None] - E[None, :]).ravel()
        pos = W_freq / dw + half_n
        idx0 = np.floor(pos).astype(np.int64)
        frac = pos - idx0
        c0 = 1.0 - frac
        idx1 = idx0 + 1
        scale = wt / Z_tot
        ch = 0
        for a in range(3):
            for b in range(3):
                val = (M[a] * M[b].T).ravel() * scale
                vr, vi = val.real, val.imag
                g[ch].real += (np.bincount(idx0, weights=vr * c0, minlength=n_fft)
                               + np.bincount(idx1, weights=vr * frac, minlength=n_fft))
                g[ch].imag += (np.bincount(idx0, weights=vi * c0, minlength=n_fft)
                               + np.bincount(idx1, weights=vi * frac, minlength=n_fft))
                ch += 1
    return g


def phi_S_separable_fft(blocks1, Z1, blocks2, Z2, B_mT, k_us=1.0, dw=0.10):
    Bnorm = float(np.linalg.norm(B_mT))
    wmax = 1150.0 + 2.0 * GAMMA_E_MT_US * Bnorm + 20.0 * k_us
    half_n = int(np.ceil(wmax / dw)) + 8
    n_fft = 1 << int(np.ceil(np.log2(4 * half_n)))
    g1 = _spec_bincount(blocks1, Z1, B_mT, n_fft, half_n, dw)
    g2 = _spec_bincount(blocks2, Z2, B_mT, n_fft, half_n, dw)
    H_tot = np.sum(np.fft.fft(g1, axis=1) * np.fft.fft(g2, axis=1), axis=0)
    h_conv = np.fft.ifft(H_tot)
    s = np.arange(n_fft)
    ds = (s - 2 * half_n) % n_fft
    ds = np.where(ds > n_fft // 2, ds - n_fft, ds)
    lor = (k_us ** 2) / (k_us ** 2 + (ds * dw) ** 2)
    return 0.25 + float(np.real(np.sum(h_conv * lor)))


# Cross-check separable FFT solver against full exact diagonalization on (2+1)
b1_chk, Z1_chk = _build_fad_blocks(2)
H2_chk, S2_chk, Z2_chk = _build_rad_block(TRP_DFT_LIST[:1])
p_sep_chk = phi_S_separable_fft(b1_chk, Z1_chk, [(1, H2_chk, S2_chk, Z2_chk)], Z2_chk,
                                np.array([0.03, 0.02, 0.03464]), 1.0, dw=0.10)
sys_exact_21 = build_rp([(0, 1, A_FAD_N5_DFT), (0, 1, A_FAD_N10_DFT), (1, 0.5, A_TRP_HB1_DFT)], D_mT=0.0)
p_ex_chk = phi_S_symK(sys_exact_21, np.array([0.03, 0.02, 0.03464]) * 1e-3, 1.0e6)
print(f"       Separable FFT (dw=0.10) vs exact 4Z diagonalization on (2+1): |diff| = {abs(p_sep_chk - p_ex_chk):.2e}")
assert abs(p_sep_chk - p_ex_chk) < 5e-6

# 6x6 Gauss-Legendre hemisphere grid (18 points, exact for l <= 4 spherical harmonics!)
u6_c, w6_c = np.polynomial.legendre.leggauss(6)
up_c = u6_c[u6_c > 0]
wp_c = w6_c[u6_c > 0]
ph6_c = np.linspace(0.0, 2.0 * np.pi, 6, endpoint=False)
TH6, PH6 = np.meshgrid(np.arccos(up_c), ph6_c, indexing="ij")
W6 = (wp_c[:, None] * (2.0 * np.pi / len(ph6_c))) * 2.0
V6 = np.stack([np.sin(TH6) * np.cos(PH6), np.sin(TH6) * np.sin(PH6), np.cos(TH6)], axis=-1)
hi_dirs = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 1] / np.sqrt(3.0)])

nuc_conv_results = {}
for n1, n2 in [(2, 0), (2, 1), (2, 2), (2, 3), (3, 3), (4, 4), (5, 5), (7, 7)]:
    b1, Z1 = _build_fad_blocks(n1)
    H2, S2_r, Z2 = _build_rad_block(TRP_DFT_LIST[:n2])
    b2 = [(1, H2, S2_r, Z2)]
    grid_T = np.zeros((len(up_c), len(ph6_c)))
    for i in range(len(up_c)):
        for j in range(len(ph6_c)):
            grid_T[i, j] = 1.0 - phi_S_separable_fft(b1, Z1, b2, Z2, 0.05 * V6[i, j], 1.0, dw=0.10)
    pbar = float(np.sum(W6 * grid_T) / (4.0 * np.pi))
    df = grid_T - pbar
    Q = np.zeros((3, 3))
    for a in range(3):
        for b in range(3):
            Q[a, b] = 7.5 * float(np.sum(W6 * df * (V6[..., a] * V6[..., b] - (1.0 / 3.0 if a == b else 0.0)))) / (4.0 * np.pi)
    evals_Q, evecs_Q = np.linalg.eigh(Q)
    a2_max = float(np.max(np.abs(evals_Q)))
    i_S1 = 0.5 * (6.0 / 5.0) * (a2_max ** 2) / (pbar * (1.0 - pbar))
    i_S51 = (0.51 ** 2) * i_S1
    dphi_50 = float(np.ptp(grid_T))
    # Also evaluate along principal quadrupole axes at n_nuc=14 to get exact max-min (matches Hiscock Table 6.1)
    dphi_axes = dphi_50
    if n1 + n2 == 14:
        p_axes = [1.0 - phi_S_separable_fft(b1, Z1, b2, Z2, 0.05 * evecs_Q[:, k], 1.0, dw=0.10) for k in range(3)]
        dphi_axes = float(np.ptp(p_axes))
    # Isotropic high-field MFE Phi_T(0) - Phi_T(50 mT)
    pT_0 = 1.0 - phi_S_separable_fft(b1, Z1, b2, Z2, np.zeros(3), 1.0, dw=0.10)
    pT_hi = float(np.mean([1.0 - phi_S_separable_fft(b1, Z1, b2, Z2, 50.0 * v, 1.0, dw=0.5) for v in hi_dirs]))
    nuc_conv_results[n1 + n2] = {
        "n1": n1, "n2": n2, "dphi": dphi_50, "dphi_axes": dphi_axes, "pbar": pbar, "a2": a2_max,
        "i_S1": i_S1, "i_S51": i_S51, "pT_0": pT_0, "pT_hi": pT_hi, "iso_mfe": pT_0 - pT_hi,
    }
    ax_note = f" [axes={dphi_axes:.4e}]" if n1 + n2 == 14 else ""
    print(f"       n_nuc={n1+n2:2d} ({n1}+{n2}, 4Z={4*Z1*Z2:6d}): dPhi_T(50uT)={dphi_50:.4e}{ax_note}, "
          f"i_hemi(S2=1)={i_S1:.2e}, i_hemi(S2=0.51)={i_S51:.2e}, "
          f"PhiT(0)={pT_0:.4f}, PhiT(50mT)={pT_hi:.4f}, iso_MFE={pT_0 - pT_hi:+.4f}")

drop_10_14_dp = nuc_conv_results[10]["dphi"] / nuc_conv_results[14]["dphi"]
drop_10_14_i = nuc_conv_results[10]["i_S51"] / nuc_conv_results[14]["i_S51"]
print(f"       Non-convergence check (n_nuc=10 -> 14): dPhi_T still falls {drop_10_14_dp:.2f}x, "
      f"i_hemi still falls {drop_10_14_i:.1f}x (specific 14-nucleus model, NOT converged!)")
print(f"       14-nuc principal-axes dPhi_T = {nuc_conv_results[14]['dphi_axes']:.4e} "
      f"(matches Hiscock 2018 Table 6.1's 1.27e-3; {nuc_conv_results[14]['dphi_axes']/8.5e-5:.2f}x above Hore's 8.5e-5)")
# Confirm >130x collapse from n_nuc=2 to 14, non-convergence from 10 to 14, and exact Table 6.1 match!
assert nuc_conv_results[2]["dphi"] / nuc_conv_results[14]["dphi"] > 130.0
assert drop_10_14_dp > 3.0 and drop_10_14_i > 18.0
assert abs(nuc_conv_results[14]["dphi_axes"] - 1.27e-3) / 1.27e-3 < 0.01
assert 0.18 < nuc_conv_results[14]["iso_mfe"] < 0.28

# 4B-bis. Direct Calculation Test of Asymmetric Kinetics (k_S != k_T) vs. Dipolar Coupling (D != 0)
#         for the Gap Between Our 14-Nucleus D=0 Model and Hore (2026)'s 8.5e-5 Baseline
print("\n  [4B-bis] Testing Asymmetric Kinetics (k_S != k_T) vs. Dipolar Coupling (D != 0):")
# Analytical strong-mixing rate-limit check (omega_hf >> k_S, k_T):
#   Phi_T(0) = 3/(u+3), Phi_T(inf) = 1/(u+1), u = k_S/k_T -> Hore's (0.73, 0.48) implies u ~ 1.0-1.1!
#   For signaling channel K = k_b P_S + k_f I (r = k_b/k_f), max_r [Phi_f(0) - Phi_f(inf)] = 3 - 2*sqrt(2) < 0.25!
r_grid_an = np.geomspace(1e-3, 1e3, 10001)
max_mfe_phif = float(np.max(2.0 * r_grid_an / ((r_grid_an + 4.0) * (r_grid_an + 2.0))))
assert abs(max_mfe_phif - (3.0 - 2.0 * np.sqrt(2.0))) < 1e-6
print(f"       Strong-mixing rate limits: u=k_S/k_T=1 gives Phi_T(0)=0.75, Phi_T(inf)=0.50 (MFE=0.25; Hore: 0.73/0.48);")
print(f"       Escape/signaling yield Phi_f (K=k_b P_S + k_f I) has max MFE = 3-2*sqrt(2) = {max_mfe_phif:.4f} < 0.25.")

V6_flat = V6.reshape(-1, 3)


def _phi_T_hab_lyap(sys, B_mT, kS_us, kT_us):
    H = sys["H_int"] * 1e-6 + GAMMA_E_MT_US * sum(B_mT[a] * sys["Stot"][a] for a in range(3))
    if abs(kS_us - kT_us) < 1e-12:
        E, V = np.linalg.eigh(H)
        PS_e = V.conj().T @ sys["P_S"] @ V
        dw = E[:, None] - E[None, :]
        phi_S = float(np.real(np.sum((np.abs(PS_e) ** 2) * (kS_us * kS_us / (kS_us * kS_us + dw * dw)))) / sys["Z"])
        return 1.0 - phi_S
    M = -1j * H - 0.5 * (kS_us * sys["P_S"] + kT_us * sys["P_T"])
    rhobar = linalg.solve_continuous_lyapunov(M, -(sys["P_S"] / sys["Z"]))
    return float(np.real(np.trace(kT_us * sys["P_T"] @ rhobar)))


# Cross-check Lyapunov vs symmetric eigh at kS = kT = 1 us^-1 AND vs independent eigen-integral at asymmetric kS=2.8, kT=0.8
sys_asym_21 = build_rp([(0, 1, A_FAD_N5_DFT), (0, 1, A_FAD_N10_DFT), (1, 0.5, A_TRP_HB1_DFT)], D_mT=0.0)
H_chk_a = sys_asym_21["H_int"] * 1e-6 + GAMMA_E_MT_US * (0.03 * sys_asym_21["Stot"][0] + 0.04 * sys_asym_21["Stot"][2])
M_chk_a = -1j * H_chk_a - 0.5 * np.eye(sys_asym_21["d"], dtype=complex)
pT_lyap_chk = float(np.real(np.trace(sys_asym_21["P_T"] @ linalg.solve_continuous_lyapunov(M_chk_a, -(sys_asym_21["P_S"] / sys_asym_21["Z"])))))
pT_eigh_chk = _phi_T_hab_lyap(sys_asym_21, np.array([0.03, 0.0, 0.04]), 1.0, 1.0)
assert abs(pT_lyap_chk - pT_eigh_chk) < 1e-13
M_chk_asym = -1j * H_chk_a - 0.5 * (2.8 * sys_asym_21["P_S"] + 0.8 * sys_asym_21["P_T"])
rb_lyap_asym = linalg.solve_continuous_lyapunov(M_chk_asym, -(sys_asym_21["P_S"] / sys_asym_21["Z"]))
w_ma, V_ma = linalg.eig(M_chk_asym)
V_ma_inv = linalg.inv(V_ma)
rb_eig_asym = V_ma @ ((V_ma_inv @ (sys_asym_21["P_S"] / sys_asym_21["Z"]) @ V_ma_inv.conj().T) / (-(w_ma[:, None] + w_ma[None, :].conj()))) @ V_ma.conj().T
assert abs(float(np.real(np.trace(0.8 * sys_asym_21["P_T"] @ (rb_lyap_asym - rb_eig_asym))))) < 1e-13
# Also verify escape/signaling yield Phi_f = (1 + r Phi_T)/(r + 1) obeys MFE_f < 3 - 2*sqrt(2) directly on (2,1)
_p0_f21 = (1.0 + 2.5 * _phi_T_hab_lyap(sys_asym_21, np.zeros(3), 2.8, 0.8)) / 3.5
_phi_f21 = (1.0 + 2.5 * _phi_T_hab_lyap(sys_asym_21, np.array([50.0, 0.0, 0.0]), 2.8, 0.8)) / 3.5
assert (_p0_f21 - _phi_f21) < (3.0 - 2.0 * np.sqrt(2.0))

asym_cases_21 = [
    ("sym kS=1, kT=1, D=0",    1.0, 1.0,  0.0),
    ("Smith kS=2, kT=1, D=0",  2.0, 1.0,  0.0),
    ("Xu-opt kS=2.8, kT=0.8",  2.8, 0.8,  0.0),
    ("kS=4, kT=1, D=0",        4.0, 1.0,  0.0),
    ("kS=10, kT=1, D=0",      10.0, 1.0,  0.0),
    ("kS=0.5, kT=1, D=0",      0.5, 1.0,  0.0),
    ("kS=3.7, kT=0.1, D=0",    3.7, 0.1,  0.0),
    ("sym k=1, D=-0.288 mT",   1.0, 1.0, D_TRPD_MT),
    ("sym k=1, D=-0.511 mT",   1.0, 1.0, D_TRPC_MT),
]
asym_cases_22 = [
    ("sym kS=1, kT=1, D=0",    1.0, 1.0,  0.0),
    ("Smith kS=2, kT=1, D=0",  2.0, 1.0,  0.0),
    ("Xu-opt kS=2.8, kT=0.8",  2.8, 0.8,  0.0),
    ("kS=10, kT=1, D=0",      10.0, 1.0,  0.0),
    ("kS=3.7, kT=0.1, D=0",    3.7, 0.1,  0.0),
    ("sym k=1, D=-0.288 mT",   1.0, 1.0, D_TRPD_MT),
    ("sym k=1, D=-0.511 mT",   1.0, 1.0, D_TRPC_MT),
]

for m_lbl, nuc_spec, case_list in [
    ("(2,1) [n_nuc=3, d=72]",  [(0, 1, A_FAD_N5_DFT), (0, 1, A_FAD_N10_DFT), (1, 0.5, A_TRP_HB1_DFT)], asym_cases_21),
    ("(2,2) [n_nuc=4, d=216]", [(0, 1, A_FAD_N5_DFT), (0, 1, A_FAD_N10_DFT), (1, 0.5, A_TRP_HB1_DFT), (1, 1, A_TRP_N1_DFT)], asym_cases_22),
]:
    print(f"       --- Exact Haberkorn Kinetics vs. Dipolar on {m_lbl} (6x6 GL hemisphere) ---")
    sys0 = build_rp(nuc_spec, D_mT=0.0)
    dp_sym_ref = None
    for c_lbl, kS_v, kT_v, D_v in case_list:
        s_use = sys0 if D_v == 0.0 else build_rp(nuc_spec, D_mT=D_v, dip_axis=uD70)
        p0_v = _phi_T_hab_lyap(s_use, np.zeros(3), kS_v, kT_v)
        p50_v = [_phi_T_hab_lyap(s_use, 0.05 * v, kS_v, kT_v) for v in V6_flat]
        phi_hi_v = float(np.mean([_phi_T_hab_lyap(s_use, 50.0 * v, kS_v, kT_v) for v in hi_dirs]))
        dp_v = float(np.ptp(p50_v))
        if dp_sym_ref is None:
            dp_sym_ref = dp_v
        rat_v = dp_v / dp_sym_ref
        drop_v = dp_sym_ref / dp_v
        print(f"         {c_lbl:22s}: PhiT(0)={p0_v:.4f}, PhiT(50mT)={phi_hi_v:.4f}, MFE={p0_v - phi_hi_v:+.4f} | "
              f"dPhiT={dp_v:.4e} ({rat_v:.3f}x, {drop_v:5.2f}x drop)")
        if "Smith" in c_lbl or "Xu-opt" in c_lbl:
            # Moderate realistic asymmetry alters dPhi_T by <1.5x while shifting Phi_T(inf) far from 0.48!
            assert 0.65 < rat_v < 1.15 and phi_hi_v < 0.36
        if "3.7" in c_lbl:
            # Extreme 37:1 asymmetry gives ~12-15x drop ONLY by collapsing Phi_T(0) < 0.10 and MFE < 0.06!
            assert drop_v > 10.0 and p0_v < 0.10 and (p0_v - phi_hi_v) < 0.06
        if "D=-0.511" in c_lbl:
            # Symmetric k=1 + Cry4a dipolar D=-0.511 mT gives >10x drop while preserving Phi_T(0)~0.66-0.68, MFE~0.22!
            assert drop_v > 10.0 and p0_v > 0.62 and (p0_v - phi_hi_v) > 0.18
print("       Conclusion: Asymmetric kinetics does NOT explain the 14.2-14.9x gap to Hore (2026)'s 8.5e-5 baseline;")
print("       dipolar coupling (D != 0) produces 5-18x suppression while preserving Phi_T(0)/Phi_T(inf),")
print("       but absent Hore SI S1-S2 parameters and an exact D!=0 14-nucleus run, the 14-nuc gap remains unexplained.")

# 4C. Parametric Crossover Moment m_crit & R_crit Across Baselines (Reconciling 3-N vs Specific 14-Nucleus Models)
print("\n  [4C] Parametric Hybrid Crossover Moment m_crit & R_crit Across Baselines:")
dphi_14_ours = nuc_conv_results[14]["dphi_axes"]
crossover_baselines = [
    ("3-N ErCry4a RP_D (S2=1, prev baseline)", 0.0149),
    ("3-N ErCry4a RP_D (S2=0.51, prev table)", 0.0076),
    ("14-nuc FAD-Trp (D=0, S2=1, ours)", dphi_14_ours),
    ("14-nuc FAD-Trp (D=0, S2=0.51, ours)", 0.51 * dphi_14_ours),
    ("14-nuc Hore (2026) (S2=1)", 8.5e-5),
    ("14-nuc Hore (2026) (S2=0.51 membrane)", 0.51 * 8.5e-5),
]
mu_20 = (4.0 / 3.0) * np.pi * (20e-9) ** 3 * M_S_MAG
mu_25 = (4.0 / 3.0) * np.pi * (25e-9) ** 3 * M_S_MAG
mu_30 = (4.0 / 3.0) * np.pi * (30e-9) ** 3 * M_S_MAG

for dphi_iso_v, mfe_lbl in [(0.25, "Theoretical MFE (dPhi_iso=0.25)"),
                            (0.06, "Experimental ErCry4a 8% MFE (dPhi_iso=0.06)")]:
    print(f"       --- {mfe_lbl} ---")
    dp20 = hore_hybrid_opt(mu_20, dphi_iso_v, True)[0]
    dp25 = hore_hybrid_opt(mu_25, dphi_iso_v, True)[0]
    dp30 = hore_hybrid_opt(mu_30, dphi_iso_v, True)[0]
    for b_lbl, dphi0 in crossover_baselines:
        def _solve_mc(inc_b):
            lm = brentq(lambda l: hore_hybrid_opt((10.0 ** l) * 1e-15, dphi_iso_v, inc_b)[0] - dphi0, -3.5, 0.5, xtol=1e-4)
            m_f = 10.0 ** lm
            R_nm = (3.0 * m_f * 1e-15 / (4.0 * np.pi * M_S_MAG)) ** (1.0 / 3.0) * 1e9
            return m_f, R_nm

        m_ex, R_ex = _solve_mc(True)
        m_no, R_no = _solve_mc(False)
        print(f"       {b_lbl:38s}: m_crit={m_ex:.4f} fAm2 (R={R_ex:4.1f} nm) [noB:{m_no:.4f}/{R_no:4.1f} nm] | "
              f"gain(20/25/30nm)={dp20/dphi0:5.2f}/{dp25/dphi0:5.2f}/{dp30/dphi0:5.2f}")
        if b_lbl == "14-nuc Hore (2026) (S2=1)" and dphi_iso_v == 0.25:
            assert R_ex < 15.0 and dp20 / dphi0 > 4.7 and dp30 / dphi0 > 33.0
        if b_lbl == "14-nuc Hore (2026) (S2=1)" and dphi_iso_v == 0.06:
            assert R_ex < 20.0 and dp30 / dphi0 > 7.5

# 4D. Direct 2D Boltzmann vs Bessel verification on spin-dynamics model & Flat Disk Magic-Cone Cancellation
sys_hyb_fast_b = build_rp_blocks([(0, 1, A_N5), (1, 1, A_TRPN1)], D_mT=D_STD_MT, dip_axis=uD70)
B_eq0 = 2.5e-3
xm24, wm24 = np.polynomial.legendre.leggauss(24)
B_tab = np.geomspace(0.005e-3, 15.0e-3, 56)
xb12, wb12 = np.polynomial.legendre.leggauss(12)
pb12 = np.linspace(0.0, 2.0 * np.pi, 12, endpoint=False)
pos_b12 = np.where(xb12 > 0)[0]
B_iso_vecs = np.array([[Bm * np.sqrt(1.0 - xb12[it]**2) * np.cos(p),
                        Bm * np.sqrt(1.0 - xb12[it]**2) * np.sin(p),
                        Bm * xb12[it]] for Bm in B_tab for it in pos_b12 for p in pb12])
vals_iso_tab = phi_S_symK_batch(sys_hyb_fast_b, B_iso_vecs, (1.0e6,), (0.0,))[(1.0e6, 0.0)]
vals_iso_tab = vals_iso_tab.reshape(len(B_tab), len(pos_b12), len(pb12))
phi_iso_tab = np.einsum("t,btp->b", wb12[pos_b12], vals_iso_tab) / len(pb12)

psi_S0 = np.interp(B_eq0 * np.sqrt(1.0 + 3.0 * xm24**2), B_tab, phi_iso_tab)
a_hyb_S0 = {l: 0.5 * (2 * l + 1) * float(np.sum(wm24 * psi_S0 * special.eval_legendre(l, xm24))) for l in range(0, 14, 2)}
x_chk4 = (0.10e-15) * B0_EARTH / KT_BIRD
ph_m_q = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
merr_4d = 0.0
for th_deg in [0.0, 35.0, 60.0, 90.0]:
    th_r = np.radians(th_deg)
    sm24 = np.sqrt(1.0 - xm24**2)
    bw = np.exp(x_chk4 * (sm24[:, None] * np.sin(th_r) * np.cos(ph_m_q)[None, :] + xm24[:, None] * np.cos(th_r)))
    mw = np.mean(bw, axis=1)
    val_2d = float(np.sum(wm24 * psi_S0 * mw) / np.sum(wm24 * mw))
    val_bes = sum(lambda_bessel(l, x_chk4) * a_hyb_S0[l] * special.eval_legendre(l, np.cos(th_r)) for l in range(0, 14, 2))
    merr_4d = max(merr_4d, abs(val_2d - val_bes))
assert merr_4d < 1e-12
print(f"\n  [4D] Direct 2D Boltzmann vs Bessel (pure-dipole spin model): max_err={merr_4d:.3e}")

P2_m24 = special.eval_legendre(2, xm24)


def a2_mfe_fast(B_eq_T):
    vals = np.interp(B_eq_T * np.sqrt(1.0 + 3.0 * xm24**2), B_tab, phi_iso_tab)
    return 2.5 * float(np.sum(wm24 * vals * P2_m24))


a2_axial_ref = a2_mfe_fast(B_eq0)
u_rd, w_rd = np.polynomial.legendre.leggauss(200)
print("  [4D] Flat Photoreceptor Disk Magic-Cone Cancellation (rho > sqrt(2) z0):")
for r_rat in [0.5, 1.0, np.sqrt(2.0), 2.0, 3.0, 5.0]:
    rhos = 0.5 * r_rat * (u_rd + 1.0)
    w_a = rhos * w_rd
    w_a /= np.sum(w_a)
    cos_a = 1.0 / np.sqrt(1.0 + rhos**2)
    P2_a = 0.5 * (3.0 * cos_a**2 - 1.0)
    B_r = B_eq0 * (cos_a**3)
    a2_eff = sum(w_a[i] * P2_a[i] * a2_mfe_fast(B_r[i]) for i in range(len(rhos)))
    Q_unw = float(np.sum(w_a * P2_a))
    fish_loss = (a2_axial_ref / a2_eff) ** 2
    print(f"       R_patch/z0={r_rat:4.2f}: Q_unw={Q_unw:+.4f}, a2_disk/a2_axial={a2_eff/a2_axial_ref:.3f} "
          f"(Fisher loss {fish_loss:6.1f}x)")


# =============================================================================
# SECTION 5: THEOREM 5 — CONDITIONAL NOCTURNAL FEASIBILITY MAP &
#            FULL 2D (theta_D, J/D) SWEEP FOR ErCry4a RP_C / RP_D
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 5: THEOREM 5 — CONDITIONAL NOCTURNAL FEASIBILITY MAP & 2D (th_D, J) SWEEP")
print("=" * 80)

pos_16 = np.where(xs16 > 0)[0]
B_50uT_16 = np.array([[B0_EARTH * np.sqrt(1.0 - xs16[it]**2) * np.cos(p),
                       B0_EARTH * np.sqrt(1.0 - xs16[it]**2) * np.sin(p),
                       B0_EARTH * xs16[it]] for it in pos_16 for p in phs16])

# Dense anchoring-axis search: 3 exact principal axes (z, x, y) + 2000 Fibonacci hemisphere points
N_fib = 2000
idx_fib = np.arange(N_fib) + 0.5
th_fib = np.concatenate([[0.0, 0.5 * np.pi, 0.5 * np.pi], np.arccos(1.0 - idx_fib / N_fib)])
ph_fib = np.concatenate([[0.0, 0.0, 0.5 * np.pi], np.pi * (1.0 + np.sqrt(5.0)) * idx_fib])
YLM_FIB_EVEN = {(l, m): Ylm(l, m, th_fib, ph_fib) for l in range(2, 10, 2) for m in range(-l, l + 1)}


def eval_3d_multi(sys_b, k_list=(1.0e6,), g_deps=(0.0,)):
    raw = phi_S_symK_batch(sys_b, B_50uT_16, k_list=k_list, g_deps=g_deps)
    out = {}
    for pair, flat_vals in raw.items():
        vals = flat_vals.reshape(len(pos_16), N_ph_s)
        Pgrid = np.zeros((N_th_s, N_ph_s))
        for ki, it in enumerate(pos_16):
            Pgrid[it, :] = vals[ki, :]
            Pgrid[N_th_s - 1 - it, :] = np.roll(vals[ki, :], N_ph_s // 2)
        clm = {(l, m): complex(np.sum(ws16[:, None] * Pgrid * np.conj(YLM_16_EVEN[(l, m)])) * (2.0 * np.pi / N_ph_s))
               for l in range(0, 10, 2) for m in range(-l, l + 1)}
        a0 = float(np.real(clm[(0, 0)] / np.sqrt(4.0 * np.pi)))
        v0 = a0 * (1.0 - a0)
        sp1 = np.zeros(len(th_fib))
        sp60 = np.zeros(len(th_fib))
        sp51 = np.zeros(len(th_fib))
        for l in range(2, 10, 2):
            al = np.real(sum(clm[(l, m)] * YLM_FIB_EVEN[(l, m)] for m in range(-l, l + 1)))
            wl = l * (l + 1) / (2 * l + 1)
            sp1 += wl * al**2
            sp60 += wl * (Sl_60[l] * al) ** 2
            sp51 += wl * (Sl_51[l] * al) ** 2
        idx_best = int(np.argmax(sp51))
        out[pair] = {
            "dphi": float(np.ptp(Pgrid)),
            "i_S1": float(0.5 * sp1[idx_best] / v0),
            "i_S60": float(0.5 * sp60[idx_best] / v0),
            "i_S51": float(0.5 * sp51[idx_best] / v0),
        }
    return out


# 5A. Core 3-N models + specific 14-nucleus models + Kattnig Triad + Hore Hybrid
sys_Z_b = build_rp_blocks([(0, 1, A_N5), (0, 1, A_N10)], D_mT=0.0)
sys_Trp0_b = build_rp_blocks([(0, 1, A_N5), (0, 1, A_N10), (1, 1, A_TRPN1)], D_mT=0.0)
sys_RPC_70_b = build_rp_blocks([(0, 1, A_N5), (0, 1, A_N10), (1, 1, A_TRPN1)], D_mT=D_TRPC_MT, dip_axis=uD70)
sys_RPD_70_b = build_rp_blocks([(0, 1, A_N5), (0, 1, A_N10), (1, 1, A_TRPN1)], D_mT=D_TRPD_MT, dip_axis=uD70)

# Exact cross-check: block-diagonal 3x36 vs full 108x108 Hamiltonian (with D, J, and depolarization)
_sys_108_full = build_rp([(0, 1, A_N5), (0, 1, A_N10), (1, 1, A_TRPN1)], D_mT=D_TRPD_MT, dip_axis=uD70, J_mT=J_XU_RPD_MT)
_sys_3x36_blk = build_rp_blocks([(0, 1, A_N5), (0, 1, A_N10), (1, 1, A_TRPN1)], D_mT=D_TRPD_MT, dip_axis=uD70, J_mT=J_XU_RPD_MT)
_p108 = phi_S_symK(_sys_108_full, B_test, 1.0e6, 1.0e6)
_p3x36 = float(phi_S_symK_batch(_sys_3x36_blk, B_test[None, :], (1.0e6,), (1.0e6,))[(1.0e6, 1.0e6)][0])
print(f"  [5A-chk] Block-diagonal 3x36 vs full 108x108 Hamiltonian (D, J, g=1e6): |diff| = {abs(_p108 - _p3x36):.3e}")
assert abs(_p108 - _p3x36) < 1e-14

res_Z = eval_3d_multi(sys_Z_b, (1.0e6,), (0.0,))
res_Trp0 = eval_3d_multi(sys_Trp0_b, (1.0e6,), (0.0,))
res_RPC = eval_3d_multi(sys_RPC_70_b, (1.0e6,), (0.0, 1.0e6, 1.0e7))
res_RPD_all = eval_3d_multi(sys_RPD_70_b, (2.0e6, 1.0e6, 5.0e5, 2.0e5, 1.0e5), (0.0, 1.0e6, 1.0e7))

print("  [5A] Unified Conditional Feasibility Table (tau=1 us, S2=0.51, r_p=3e6 s^-1 mono / 6e6 s^-1 binoc, 5 deg):")
pure_benchmarks = {
    "[FAD(N5,N10)-Z] (2-N, D=0, g=0)": res_Z[(1.0e6, 0.0)],
    "[FAD(N5,N10)-Trp(N1)] (3-N, D=0, g=0)": res_Trp0[(1.0e6, 0.0)],
    "ErCry4a RP_D (3-N, 2.13nm, th=70, g=0)": res_RPD_all[(1.0e6, 0.0)],
    "ErCry4a RP_D (3-N, 2.13nm, th=70, g=1e6)": res_RPD_all[(1.0e6, 1.0e6)],
    "ErCry4a RP_D (3-N, 2.13nm, th=70, g=1e7)": res_RPD_all[(1.0e6, 1.0e7)],
    "ErCry4a RP_C (3-N, 1.76nm, th=70, g=0)": res_RPC[(1.0e6, 0.0)],
    "ErCry4a RP_C (3-N, 1.76nm, th=70, g=1e6)": res_RPC[(1.0e6, 1.0e6)],
    "ErCry4a RP_C (3-N, 1.76nm, th=70, g=1e7)": res_RPC[(1.0e6, 1.0e7)],
}
for label, r in pure_benchmarks.items():
    N5_67 = I_REQ_5DEG / (COS2_67 * r["i_S51"])
    N5_85 = I_REQ_5DEG / (COS2_85 * r["i_S51"])
    T1 = N5_67 / R_PHOTON_EYE
    T05 = T1 / 0.05
    print(f"       {label:42s}: i51={r['i_S51']:.2e} | N5(67)={N5_67:.2e} "
          f"[mono e=1:{T1:7.2f}s, 5%:{T05:8.1f}s | binoc 5%:{0.5*T05:8.1f}s] | N5(85)={N5_85:.2e}")

# Add specific 14-nucleus D=0 (ours) and Hore 14-nucleus baselines + Hore Hybrid R=20,30,50 nm
i51_14_ours = nuc_conv_results[14]["i_S51"]
N67_14_ours = I_REQ_5DEG / (COS2_67 * i51_14_ours)
N85_14_ours = I_REQ_5DEG / (COS2_85 * i51_14_ours)
T1_14_ours = N67_14_ours / R_PHOTON_EYE
print(f"       {'FAD-Trp (14-nuc, D=0, g=0, ours)':42s}: i51={i51_14_ours:.2e} | N5(67)={N67_14_ours:.2e} "
      f"[mono e=1:{T1_14_ours:7.1f}s, binoc e=1:{0.5*T1_14_ours:6.1f}s, mono 5%:{T1_14_ours/0.05:8.1f}s] | N5(85)={N85_14_ours:.2e}")
assert 0.5 * T1_14_ours > 180.0  # Even binocular at ideal eta=1, gamma=0, D=0 exceeds 180 s!

a2_hore14 = 8.5e-5 / 1.5
i1_hore14 = 0.5 * (6.0 / 5.0) * (a2_hore14 ** 2) / (0.73 * 0.27)
i51_hore14 = (0.51 ** 2) * i1_hore14
N67_h14_1 = I_REQ_5DEG / (COS2_67 * i1_hore14)
N67_h14_51 = I_REQ_5DEG / (COS2_67 * i51_hore14)
N85_h14_1 = I_REQ_5DEG / (COS2_85 * i1_hore14)
N85_h14_51 = I_REQ_5DEG / (COS2_85 * i51_hore14)
print(f"       {'FAD-Trp (14-nuc Hore 2026, S2=1/0.51)':42s}: i={i1_hore14:.2e}/{i51_hore14:.2e} | "
      f"N5(67,S2=1)={N67_h14_1:.2e} [mono e=1:{N67_h14_1/R_PHOTON_EYE:.0f}s, binoc e=1:{0.5*N67_h14_1/R_PHOTON_EYE:.0f}s] | "
      f"N5(67,S2=0.51)={N67_h14_51:.2e} | N5(85)={N85_h14_1:.2e}/{N85_h14_51:.2e}")
assert 0.5 * (N67_h14_1 / R_PHOTON_EYE) > 180.0

for R_nm_h, mu_h in [(20, mu_20), (30, mu_30), (50, (4.0 / 3.0) * np.pi * (50e-9) ** 3 * M_S_MAG)]:
    for dphi_iso_v, tag_iso in [(0.25, "iso=0.25"), (0.06, "8% MFE")]:
        _, _, ih_h = hore_hybrid_opt(mu_h, dphi_iso_v, True)
        N67_h = I_REQ_5DEG / (COS2_67 * ih_h)
        N85_h = I_REQ_5DEG / (COS2_85 * ih_h)
        print(f"       {f'Hore Hybrid (R={R_nm_h}nm, {tag_iso}, S2=0)':42s}: i={ih_h:.2e} | N5(67)={N67_h:.2e} "
              f"[T(e=1)={N67_h/R_PHOTON_EYE:7.2f}s, T(e=5%)={N67_h/(0.05*R_PHOTON_EYE):8.1f}s] | N5(85)={N85_h:.2e}")

# 5B. NEW (Reviewer Point 3): Full 2D (theta_D, J/D) Sweep on ErCry4a RP_D & RP_C
#     Using fast 12x12 GL quadrature (exact for l<=8, cross-checked against 16x16 to <0.5%)
print("\n  [5B] Full 2D (theta_D in [0, 90], J/D in [-1, +1]) & Xu et al. (2021) Measured-J Sweep:")
xs12, ws12 = np.polynomial.legendre.leggauss(12)
phs12 = np.linspace(0.0, 2.0 * np.pi, 12, endpoint=False)
pos12 = np.where(xs12 > 0)[0]
B_50uT_12 = np.array([[B0_EARTH * np.sqrt(1.0 - xs12[it]**2) * np.cos(p),
                       B0_EARTH * np.sqrt(1.0 - xs12[it]**2) * np.sin(p),
                       B0_EARTH * xs12[it]] for it in pos12 for p in phs12])
YLM_12_EVEN = _precompute_ylm_grid(range(0, 10, 2), np.arccos(xs12), phs12)


def eval_i51_fast12(sys_b, g_deps=(0.0, 1.0e6)):
    raw = phi_S_symK_batch(sys_b, B_50uT_12, (1.0e6,), g_deps)
    res = {}
    for g in g_deps:
        vals = raw[(1.0e6, g)].reshape(len(pos12), 12)
        Pgrid = np.zeros((12, 12))
        for ki, it in enumerate(pos12):
            Pgrid[it, :] = vals[ki, :]
            Pgrid[11 - it, :] = np.roll(vals[ki, :], 6)
        clm = {(l, m): complex(np.sum(ws12[:, None] * Pgrid * np.conj(YLM_12_EVEN[(l, m)])) * (2.0 * np.pi / 12))
               for l in range(0, 10, 2) for m in range(-l, l + 1)}
        a0 = float(np.real(clm[(0, 0)] / np.sqrt(4.0 * np.pi)))
        v0 = a0 * (1.0 - a0)
        sp51 = np.zeros(len(th_fib))
        for l in range(2, 10, 2):
            al = np.real(sum(clm[(l, m)] * YLM_FIB_EVEN[(l, m)] for m in range(-l, l + 1)))
            sp51 += (l * (l + 1) / (2 * l + 1)) * (Sl_51[l] * al) ** 2
        res[g] = float(0.5 * np.max(sp51) / v0)
    return res


thetas_2d = [0.0, 15.0, 30.0, 45.0, 54.7356, 70.0, 90.0]
J_ratios_2d = [-1.0, -2.0 / 3.0, -0.5, -1.0 / 3.0, -1.0 / 6.0, 0.0, 1.0 / 6.0, 1.0 / 3.0, 0.5, 2.0 / 3.0, 1.0]

for rp_name, D_val, J_xu in [("RP_D (2.13 nm, D=-0.288 mT)", D_TRPD_MT, J_XU_RPD_MT),
                             ("RP_C (1.76 nm, D=-0.511 mT)", D_TRPC_MT, J_XU_RPC_MT)]:
    best0 = (-1.0, 0.0, 0.0)
    worst0 = (1e9, 0.0, 0.0)
    best1 = (-1.0, 0.0, 0.0)
    worst1 = (1e9, 0.0, 0.0)
    xu_list0, xu_list1 = [], []
    for th_D in thetas_2d:
        uD = (np.sin(np.radians(th_D)), 0.0, np.cos(np.radians(th_D)))
        rxu = eval_i51_fast12(build_rp_blocks([(0, 1, A_N5), (0, 1, A_N10), (1, 1, A_TRPN1)],
                                              D_mT=D_val, dip_axis=uD, J_mT=J_xu))
        xu_list0.append((th_D, rxu[0.0]))
        xu_list1.append((th_D, rxu[1.0e6]))
        for jr in J_ratios_2d:
            r2 = eval_i51_fast12(build_rp_blocks([(0, 1, A_N5), (0, 1, A_N10), (1, 1, A_TRPN1)],
                                                 D_mT=D_val, dip_axis=uD, J_mT=jr * D_val))
            if r2[0.0] > best0[0]:
                best0 = (r2[0.0], th_D, jr)
            if r2[0.0] < worst0[0]:
                worst0 = (r2[0.0], th_D, jr)
            if r2[1.0e6] > best1[0]:
                best1 = (r2[1.0e6], th_D, jr)
            if r2[1.0e6] < worst1[0]:
                worst1 = (r2[1.0e6], th_D, jr)

    def _fmt_t(i51):
        T67_1 = I_REQ_5DEG / (COS2_67 * i51 * R_PHOTON_EYE)
        T67_5 = T67_1 / 0.05
        return (f"i51={i51:.2e} | mono(e=1)={T67_1:6.2f}s | mono(5%)={T67_5:8.1f}s | "
                f"binoc(5%)={0.5*T67_5:8.1f}s | mono(85,e=1)={T67_1*(COS2_67/COS2_85):8.1f}s")

    bx0 = max(xu_list0, key=lambda t: t[1])
    wx0 = min(xu_list0, key=lambda t: t[1])
    bx1 = max(xu_list1, key=lambda t: t[1])
    wx1 = min(xu_list1, key=lambda t: t[1])
    print(f"       --- {rp_name} (3-N core, S2=0.51) ---")
    print(f"         ALL (th_D,J) g=0   BEST (th={best0[1]:4.1f}, J/D={best0[2]:+.3f}): {_fmt_t(best0[0])}")
    print(f"         ALL (th_D,J) g=0   WORST(th={worst0[1]:4.1f}, J/D={worst0[2]:+.3f}): {_fmt_t(worst0[0])}")
    print(f"         ALL (th_D,J) g=1e6 BEST (th={best1[1]:4.1f}, J/D={best1[2]:+.3f}): {_fmt_t(best1[0])}")
    print(f"         Xu J={J_xu*1e3:.2f}uT  g=0   BEST (th={bx0[0]:4.1f}): {_fmt_t(bx0[1])}")
    print(f"         Xu J={J_xu*1e3:.2f}uT  g=0   WORST(th={wx0[0]:4.1f}): {_fmt_t(wx0[1])}")
    print(f"         Xu J={J_xu*1e3:.2f}uT  g=1e6 BEST (th={bx1[0]:4.1f}): {_fmt_t(bx1[1])}")
    print(f"         Xu J={J_xu*1e3:.2f}uT  g=1e6 WORST(th={wx1[0]:4.1f}): {_fmt_t(wx1[1])}")
    print(f"         Full theta_D profile at Xu J={J_xu*1e3:.2f}uT, T2=1us (g=1e6), eta=5% (60 s vs. 180 s):")
    for th_d_v, i51_v in xu_list1:
        Tm5 = I_REQ_5DEG / (COS2_67 * i51_v * 0.05 * R_PHOTON_EYE)
        Tb5 = 0.5 * Tm5
        Tb85 = Tb5 * (COS2_67 / COS2_85)
        st_m = "PASS_180" if Tm5 <= 180.0 else "FAIL_180"
        st_b = "PASS_180" if Tb5 <= 180.0 else "FAIL_180"
        print(f"           th_D={th_d_v:5.1f} deg: mono={Tm5:8.1f}s ({st_m}) | "
              f"binoc={Tb5:8.1f}s ({st_b}) | binoc(I=85)={Tb85:9.1f}s")
    # Verify Efimova-Hore J=-D/3 resonance achieves sub-second T_min in 3-N model,
    # and at Xu et al.'s measured J + T2=1 us + eta=5% (I=67 deg, uniform hemisphere):
    #   - Against 60 s window: EVERY theta_D exceeds 60 s BOTH monocularly AND binocularly!
    #   - Against 180 s window: favorable tilts DO stay below 180 s (RP_C mono=164.6s, binoc=82.3s; RP_D binoc=148.0s)!
    #   - At steep inclination I=85 deg: EVERY theta_D exceeds 180 s even binocularly!
    assert I_REQ_5DEG / (COS2_67 * best0[0] * R_PHOTON_EYE) < 0.20
    Tm_best_xu = I_REQ_5DEG / (COS2_67 * bx1[1] * 0.05 * R_PHOTON_EYE)
    Tb_best_xu = 0.5 * Tm_best_xu
    assert Tm_best_xu > 150.0 and Tb_best_xu > 60.0   # Strictly fails 60 s both monocularly and binocularly
    assert Tb_best_xu < 180.0                          # Binocular best-tilt passes 180 s (do NOT claim 180 s failure!)
    assert Tb_best_xu * (COS2_67 / COS2_85) > 1500.0   # At I=85 deg, fails both 60 s and 180 s even binocularly
    if "RP_C" in rp_name:
        assert Tm_best_xu < 180.0                      # RP_C at theta_D=0 passes 180 s even monocularly!
    else:
        assert Tm_best_xu > 180.0                      # RP_D exceeds 180 s monocularly for all theta_D!

# Cross-check 12x12 vs 16x16 GL accuracy AND verify sign-invariance of Xu measured J (-J vs +J at theta_D=0)
_i12_chk = eval_i51_fast12(sys_RPC_70_b, (1.0e6,))[1.0e6]
_i16_chk = res_RPC[(1.0e6, 1.0e6)]["i_S51"]
assert abs(_i12_chk - _i16_chk) / _i16_chk < 5e-4
for _lbl_s, _Dv, _Jv in [("RP_D", D_TRPD_MT, J_XU_RPD_MT), ("RP_C", D_TRPC_MT, J_XU_RPC_MT)]:
    _i_negJ = eval_i51_fast12(build_rp_blocks([(0, 1, A_N5), (0, 1, A_N10), (1, 1, A_TRPN1)],
                                              D_mT=_Dv, dip_axis=(0.0, 0.0, 1.0), J_mT=-_Jv), (1.0e6,))[1.0e6]
    _Tm_negJ = I_REQ_5DEG / (COS2_67 * _i_negJ * 0.05 * R_PHOTON_EYE)
    print(f"       Sign-check {_lbl_s} (-J at th_D=0, T2=1us, eta=5%): mono={_Tm_negJ:.1f}s, binoc={0.5*_Tm_negJ:.1f}s (>60s, <180s binoc)")
    assert 0.5 * _Tm_negJ > 60.0 and 0.5 * _Tm_negJ < 180.0

# 5C. D!=0 Nuclear-Spin Dilution & Lifetime Sweep (tau = 0.5..10 us)
print("\n  [5C] D!=0 Nuclear-Spin Dilution & Lifetime Sweep (RP_D, D=-0.288 mT, th_D=70 deg, S2=0.51):")
r_Z9 = eval_3d_multi(build_rp_blocks([(0, 1, A_N5), (1, 1, A_TRPN1)], D_mT=D_TRPD_MT, dip_axis=uD70))[(1.0e6, 0.0)]
r_Z18 = eval_3d_multi(build_rp_blocks([(0, 1, A_N5), (0, 0.5, A_H6_ISO), (1, 1, A_TRPN1)], D_mT=D_TRPD_MT, dip_axis=uD70))[(1.0e6, 0.0)]
r_Z27 = pure_benchmarks["ErCry4a RP_D (3-N, 2.13nm, th=70, g=0)"]
assert r_Z9["i_S51"] > r_Z18["i_S51"] > r_Z27["i_S51"]
for z_lbl, rz in [("Z=9  [FAD(N5)-Trp(N1)]", r_Z9),
                  ("Z=18 [FAD(N5,H6)-Trp(N1)]", r_Z18),
                  ("Z=27 [FAD(N5,N10)-Trp(N1)]", r_Z27)]:
    print(f"       {z_lbl:28s}: i(S51)={rz['i_S51']:.2e}, N5(67)={I_REQ_5DEG / (COS2_67 * rz['i_S51']):.2e}")

for tau_us, k_v in [(0.5, 2.0e6), (1.0, 1.0e6), (2.0, 5.0e5), (5.0, 2.0e5), (10.0, 1.0e5)]:
    r0 = res_RPD_all[(k_v, 0.0)]
    r1 = res_RPD_all[(k_v, 1.0e6)]
    print(f"       tau={tau_us:4.1f} us: g=0 -> i51={r0['i_S51']:.2e} (N5={I_REQ_5DEG/(COS2_67*r0['i_S51']):.2e}) | "
          f"g=1e6 -> i51={r1['i_S51']:.2e} (N5={I_REQ_5DEG/(COS2_67*r1['i_S51']):.2e})")
assert res_RPD_all[(1.0e5, 1.0e6)]["i_S51"] < 0.05 * res_RPD_all[(1.0e6, 1.0e6)]["i_S51"]

# 5D. 3-N Toy-Model Identical-Hamiltonian Hybrid Comparison (constructive z perp n bonus & relaxation resilience)
print("\n  [5D] 3-N Toy-Model Identical-Hamiltonian Hybrid Comparison (ErCry4a RP_D, B_eq=2.5 mT, S2=0 / 0.51 / 1):")
xm16, wm16 = np.polynomial.legendre.leggauss(16)
pos_m16 = np.where(xm16 > 0)[0]
n_sph_h = 24
xs_h, ws_h = np.polynomial.legendre.leggauss(n_sph_h)
phs_h = np.linspace(0.0, 2.0 * np.pi, n_sph_h, endpoint=False)
ths_h = np.arccos(xs_h)
pos_h = np.where(xs_h > 0)[0]
YLM_H = _precompute_ylm_grid(range(0, 17, 2), ths_h, phs_h)
YLM_UX = {(l, m): Ylm(l, m, 0.5 * np.pi, 0.0) for l in range(0, 17, 2) for m in range(-l, l + 1)}

B_hyb_sph = np.array([[B_eq0 * np.sqrt(1.0 + 3.0 * xm16[idx]**2) * np.sqrt(1.0 - xs_h[it]**2) * np.cos(p),
                       B_eq0 * np.sqrt(1.0 + 3.0 * xm16[idx]**2) * np.sqrt(1.0 - xs_h[it]**2) * np.sin(p),
                       B_eq0 * np.sqrt(1.0 + 3.0 * xm16[idx]**2) * xs_h[it]]
                      for idx in pos_m16 for it in pos_h for p in phs_h])
raw_hyb_sph = phi_S_symK_batch(sys_RPD_70_b, B_hyb_sph, k_list=(1.0e6,), g_deps=(0.0, 1.0e6, 1.0e7))

pm48 = np.linspace(0.0, 2.0 * np.pi, 48, endpoint=False)
B_hyb_p48 = []
for idx in pos_m16:
    cm = xm16[idx]
    sm = np.sqrt(1.0 - cm * cm)
    for pm in pm48:
        B_lab = B_eq0 * np.array([-sm * np.cos(pm), -sm * np.sin(pm), 2.0 * cm])
        B_hyb_p48.append([B_lab[2], B_lab[1], -B_lab[0]])
raw_hyb_p48 = phi_S_symK_batch(sys_RPD_70_b, np.array(B_hyb_p48), k_list=(1.0e6,), g_deps=(0.0, 1.0e6, 1.0e7))

hyb_3N = {}
for g_dep, pure_key in [
    (0.0, "ErCry4a RP_D (3-N, 2.13nm, th=70, g=0)"),
    (1.0e6, "ErCry4a RP_D (3-N, 2.13nm, th=70, g=1e6)"),
    (1.0e7, "ErCry4a RP_D (3-N, 2.13nm, th=70, g=1e7)"),
]:
    vals_g = raw_hyb_sph[(1.0e6, g_dep)].reshape(len(pos_m16), len(pos_h), n_sph_h)
    psi_i = np.zeros_like(xm16)
    psi_51 = np.zeros_like(xm16)
    for k_i, idx in enumerate(pos_m16):
        cm = xm16[idx]
        cos_thB = 2.0 * cm / np.sqrt(1.0 + 3.0 * cm * cm)
        Pgrid = np.zeros((n_sph_h, n_sph_h))
        for ki_t, it in enumerate(pos_h):
            Pgrid[it, :] = vals_g[k_i, ki_t, :]
            Pgrid[n_sph_h - 1 - it, :] = np.roll(vals_g[k_i, ki_t, :], n_sph_h // 2)
        v_iso, v_51 = 0.0, 0.0
        for l in range(0, 17, 2):
            atilde = sum(float(np.real(
                np.sum(ws_h[:, None] * Pgrid * np.conj(YLM_H[(l, m)])) * (2.0 * np.pi / n_sph_h) * YLM_UX[(l, m)]
            )) for m in range(-l, l + 1))
            if l == 0:
                v_iso = atilde
            v_51 += Sl_51[l] * atilde * float(special.eval_legendre(l, cos_thB))
        psi_i[idx] = psi_i[15 - idx] = v_iso
        psi_51[idx] = psi_51[15 - idx] = v_51
    psi_p = np.zeros_like(xm16)
    vp_arr = raw_hyb_p48[(1.0e6, g_dep)].reshape(len(pos_m16), len(pm48))
    psi_p[pos_m16] = psi_p[15 - pos_m16] = np.mean(vp_arr, axis=1)

    P2_m16 = special.eval_legendre(2, xm16)
    a0_i, a2_i = 0.5 * float(np.sum(wm16 * psi_i)), 2.5 * float(np.sum(wm16 * psi_i * P2_m16))
    a0_51, a2_51 = 0.5 * float(np.sum(wm16 * psi_51)), 2.5 * float(np.sum(wm16 * psi_51 * P2_m16))
    a0_p, a2_p = 0.5 * float(np.sum(wm16 * psi_p)), 2.5 * float(np.sum(wm16 * psi_p * P2_m16))
    i_pure = pure_benchmarks[pure_key]["i_S51"]

    def _mc(a0_h, a2_h, targ):
        return float(brentq(
            lambda m_f: 0.5 * (6.0 / 5.0) * ((lambda_bessel(2, (m_f * 1e-15) * B0_EARTH / KT_BIRD) * a2_h) ** 2)
            / (a0_h * (1.0 - a0_h)) - targ, 1e-3, 5.0
        ))

    mc_i, mc_51, mc_p = _mc(a0_i, a2_i, i_pure), _mc(a0_51, a2_51, i_pure), _mc(a0_p, a2_p, i_pure)
    g51 = ((a2_51**2) / (a0_51 * (1.0 - a0_51))) / ((a2_i**2) / (a0_i * (1.0 - a0_i)))
    g1 = ((a2_p**2) / (a0_p * (1.0 - a0_p))) / ((a2_i**2) / (a0_i * (1.0 - a0_i)))
    hyb_3N[g_dep] = (a2_i, mc_i, mc_51, mc_p, g51, g1)
    print(f"       g={g_dep:5.0e} s^-1: constructive Fisher gain over S2=0 -> S2=0.51: {g51:.2f}x, S2=1: {g1:.2f}x | "
          f"3-N m_crit (S2=0/0.51/1) = {mc_i:.3f}/{mc_51:.3f}/{mc_p:.3f} fAm2")

drop_pure_3N = pure_benchmarks["ErCry4a RP_D (3-N, 2.13nm, th=70, g=0)"]["i_S51"] / pure_benchmarks["ErCry4a RP_D (3-N, 2.13nm, th=70, g=1e7)"]["i_S51"]
drop_hyb_3N = (hyb_3N[0.0][0] / hyb_3N[1.0e7][0]) ** 2
print(f"       Relaxation resilience (g=0 -> 1e7 s^-1): pure 3-N RP_D drop={drop_pure_3N:.1f}x vs hybrid a2^2 drop={drop_hyb_3N:.1f}x")
assert drop_pure_3N > 2.0 * drop_hyb_3N

elapsed = time.time() - T_START
print("\n" + "=" * 80)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.1f} s.")
print("=" * 80)
