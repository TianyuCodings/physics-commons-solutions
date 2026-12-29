#!/usr/bin/env python3
"""
PC-005353 (Revision of Issue #11803) -- Self-Contained Verification Script
==========================================================================
Partial result on the convergence of the chiral nuclear force expansion at N3LO
with explicit Delta(1232) isobar degrees of freedom (PC-5353).

All three reviewer requests on issue #11803 are addressed directly:
  1. N3LO NN fit convergence & stability: adopts the non-redundant 21-contact RKE18
     minimal N3LO basis (arXiv:1711.08821 Sec. 2, removing the 3 unitarily redundant
     off-shell Q^4 operators), removes the 160-evaluation cap and artificial ridge,
     asserts genuine convergence (status > 0, xtol=ftol=gtol=1e-11) on every channel
     of every model, runs 5-start stability tests on all 6 N3LO models, prints all
     fitted LECs, cross-checks the alternative RKE18 minimal basis (Sec. 7), and
     reproduces the unconverged-vs-converged instability of the old redundant 8-param
     3S1-3D1 fit.
  2. Honest partial-result scope & exact momentum-dependent N3LO 2PE 3NF: withdraws
     the overall convergence verdict and the invalid eta_sat "bound"; uses exact
     published Delta-full LO-NNLO 2PE + N3LO nucleonic 2PE with Delta-full Roy-Steiner
     LECs (eta_sat = 0, explicitly labeled incomplete N3LO Delta-full 2NF); replaces
     the fixed-LEC NNLO-form 2PE 3NF approximation in 3H with the exact coordinate-space
     momentum-dependent N3LO 2PE 3NF (1203.0067 Eq. 3.7 + 1803.09613 Eq. 5.4),
     validated against all 8 KGE18 Figs. 4-5 profile functions in the exact 20-operator
     basis of 1411.3612 Table I.
  3. Revised 3H ring 3NF analysis: leads with the equal-order N3LO-vs-N3LO comparison
     (Delta-full N3LO minus Delta-less N3LO Q^4), separately reports the cross-order
     Delta-full N3LO vs Delta-less N4LO comparison, evaluates full R0 in [0.9, 1.2] fm
     sensitivity on BOTH converged dfull_inc(500) and dless(500) 5-channel Faddeev 3H
     wave functions on a refined Nr=10, Nrho=10, Nth=5 grid (with 8x8x4 grid check),
     and replaces the unsubstantiated "6-15x truncation error" claim with an explicit
     EKM order-by-order 3H truncation-error derivation.

Requirements: Python 3 with stdlib, numpy, scipy only. No network calls.
"""

import os
for _env in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ.setdefault(_env, '1')

import time
from itertools import permutations
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.integrate import quad
from scipy.special import eval_legendre, sph_harm_y, erfc
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, least_squares
from scipy.sparse.linalg import LinearOperator, eigs

# ==============================================================================
# GLOBAL PHYSICAL CONSTANTS & PRIMARY-SOURCE PARAMETERS
# (Machleidt-Sammarruca 2402.14032 Tables 1-2; Nosyk-Entem-Machleidt 2107.06452)
# ==============================================================================
HBARC   = 197.3269804   # MeV * fm
HBARC_G = 0.1973269804  # GeV * fm

BASE_PARS = {
    'mpic': 0.1395704, 'mpi0': 0.1349768, 'mpi': 0.1380392,
    'Mp': 0.9382721, 'Mn': 0.9395654, 'MN': 0.9389183,
    'Delta': 0.2930817, 'gA': 1.29, 'hA': 1.40, 'fpi': 0.0922,
}

# Consistent HBChPT Roy-Steiner piN LECs (2402.14032 Table 2; GeV^-1, GeV^-2, GeV^-3):
RS_LECS = {
    'NNLO_dl': dict(c1=-0.74, c2=1.81, c3=-3.61, c4=2.44),
    'NNLO_df': dict(c1=-0.74, c2=-0.49, c3=-0.65, c4=0.96),
    'N3LO_dl': dict(c1=-1.07, c2=3.20, c3=-5.32, c4=3.56,
                    d1p2=1.04, d3=-0.48, d5=0.14, d14m15=-1.90),
    'N3LO_df': dict(c1=-1.25, c2=1.37, c3=-2.41, c4=1.66,
                    d1p2=0.11, d3=-0.81, d5=0.80, d14m15=-1.04),
    'N4LO_dl': dict(c1=-1.10, c2=3.57, c3=-5.54, c4=4.17, e14=1.18, e17=-0.18),
    'N4LO_df': dict(c1=-1.11, c2=1.52, c3=-1.99, c4=1.88, e14=1.67, e17=-0.44),
}

# Empirical np phase shifts (deg) from Reinert-Krebs-Epelbaum 1711.08821 Tables 13-17
# & EMN17 1703.05454 Table 6 (3G3) at T_lab = [1, 5, 10, 25, 50, 100, 150, 200, 250] MeV:
ELAB_GRID = np.array([1.0, 5.0, 10.0, 25.0, 50.0, 100.0, 150.0, 200.0, 250.0])
EMP_PH = {
    '1S0':  np.array([62.02, 63.51, 59.78, 50.58, 39.95, 25.67, 15.52,  7.59,  1.14]),
    '3S1':  np.array([147.74,118.17,102.59, 80.57, 62.64, 42.99, 30.50, 21.20, 13.83]),
    '3D1':  np.array([-0.01, -0.18, -0.68, -2.82, -6.47,-12.28,-16.47,-19.57,-21.88]),
    'eps1': np.array([ 0.11,  0.67,  1.16,  1.77,  2.05,  2.29,  2.54,  2.81,  3.06]),
    '1P1':  np.array([-0.19, -1.52, -3.11, -6.48, -9.92,-14.66,-18.56,-21.88,-24.60]),
    '3P0':  np.array([ 0.18,  1.65,  3.72,  8.33, 11.02,  8.76,  3.95, -1.02, -5.57]),
    '3P1':  np.array([-0.11, -0.92, -2.03, -4.81, -8.19,-13.30,-17.56,-21.24,-24.33]),
    '3P2':  np.array([ 0.02,  0.26,  0.73,  2.60,  5.90, 10.94, 13.92, 15.63, 16.57]),
    '3F2':  np.array([ 0.00,  0.00,  0.01,  0.09,  0.31,  0.75,  1.07,  1.20,  1.16]),
    'eps2': np.array([ 0.00, -0.05, -0.18, -0.75, -1.61, -2.55, -2.82, -2.76, -2.55]),
    '1D2':  np.array([ 0.00,  0.04,  0.16,  0.68,  1.69,  3.79,  5.73,  7.33,  8.56]),
    '3D2':  np.array([ 0.01,  0.22,  0.85,  3.72,  8.97, 17.23, 22.12, 24.65, 25.72]),
    '3D3':  np.array([ 0.00,  0.00,  0.00,  0.03,  0.24,  1.20,  2.42,  3.56,  4.51]),
    '3G3':  np.array([ 0.00,  0.00,  0.00, -0.05, -0.26, -0.94, -1.76, -2.57, -3.24]),
    'eps3': np.array([ 0.00,  0.01,  0.08,  0.55,  1.61,  3.46,  4.71,  5.47,  5.84]),
    '1F3':  np.array([ 0.00, -0.01, -0.07, -0.42, -1.12, -2.18, -2.86, -3.36, -3.80]),
    '3F3':  np.array([ 0.00,  0.00, -0.03, -0.20, -0.61, -1.36, -1.89, -2.27, -2.54]),
    '3F4':  np.array([ 0.00,  0.00,  0.00,  0.02,  0.11,  0.48,  1.03,  1.66,  2.32]),
}

# ==============================================================================
# PART 1: 64x64 3-NUCLEON SPIN-ISOSPIN ALGEBRA & SPARSE-P RING 3NF ENGINE
# ==============================================================================
I2 = np.eye(2, dtype=complex)
sx = np.array([[0, 1], [1, 0]], dtype=complex)
sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
sz = np.array([[1, 0], [0, -1]], dtype=complex)
pauli = [sx, sy, sz]
basis4 = [I2, sx, sy, sz]

def kron3(A, B, C):
    return np.kron(np.kron(A, B), C)

sig = [[kron3(p, I2, I2) for p in pauli],
       [kron3(I2, p, I2) for p in pauli],
       [kron3(I2, I2, p) for p in pauli]]
tau = sig
I8 = np.eye(8, dtype=complex)
def op_64(S8, T8): return np.kron(S8, T8)

eps3 = np.zeros((3, 3, 3))
for _i in range(3):
    for _j in range(3):
        for _k in range(3):
            if (_i, _j, _k) in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
                eps3[_i, _j, _k] = 1.0
            elif (_i, _j, _k) in [(0, 2, 1), (2, 1, 0), (1, 0, 2)]:
                eps3[_i, _j, _k] = -1.0

S_mats_64 = np.array([kron3(basis4[i], basis4[j], basis4[k])
                      for i in range(4) for j in range(4) for k in range(4)])

def tensor16_to_64(C):
    C6 = C.reshape(4, 4, 4, 4, 4, 4)
    C_st = np.transpose(C6, (0, 2, 4, 1, 3, 5)).reshape(64, 64)
    return np.einsum('ab,aij,bkl->ikjl', C_st, S_mats_64, S_mats_64).reshape(64, 64)

def permute_op64(M64, perm):
    inv = [0, 0, 0]
    for i, p in enumerate(perm):
        inv[p] = i
    M12 = M64.reshape((2,) * 12)
    axes = [inv[0], inv[1], inv[2], 3+inv[0], 3+inv[1], 3+inv[2],
            6+inv[0], 6+inv[1], 6+inv[2], 9+inv[0], 9+inv[1], 9+inv[2]]
    return np.transpose(M12, axes).reshape(64, 64)

def derivs_U1(vec, a):
    r = np.linalg.norm(vec)
    e = np.exp(-a * r)
    f0 = e / r
    f1 = -(a*r + 1.0) * e / (r**3)
    f2 = (a**2 * r**2 + 3.0*a*r + 3.0) * e / (r**5)
    return f0, f1 * vec, f1 * np.eye(3) + f2 * np.outer(vec, vec)

def derivs_U2(vec, a):
    r = np.linalg.norm(vec)
    e = np.exp(-a * r)
    f0 = e / a
    f1 = -e / r
    f2 = (a*r + 1.0) * e / (r**3)
    return f0, f1 * vec, f1 * np.eye(3) + f2 * np.outer(vec, vec)

def mat4_batch(vec, a_arr):
    r = np.linalg.norm(vec)
    a = np.atleast_1d(np.asarray(a_arr, dtype=float))
    e = np.exp(-a * r)
    f0 = e / r
    f1 = -(a*r + 1.0) * e / (r**3)
    f2 = (a**2 * r**2 + 3.0*a*r + 3.0) * e / (r**5)
    M = np.zeros((len(a), 4, 4), dtype=complex)
    M[:, 0, 0] = f0
    d1 = f1[:, None] * vec[None, :]
    M[:, 1:, 0] = -1j * d1
    M[:, 0, 1:] = -1j * d1
    d2 = f1[:, None, None] * np.eye(3)[None, :, :] + f2[:, None, None] * np.outer(vec, vec)[None, :, :]
    M[:, 1:, 1:] = -d2
    return M

def make_ring_templates():
    T_WT = np.zeros((3, 3, 4, 4, 4, 4), dtype=complex)
    for b in range(3):
        for a in range(3):
            for c in range(3):
                if eps3[b, a, c] != 0:
                    T_WT[b, a, 0, 0, 0, c+1] = eps3[b, a, c]
    T_s0 = np.zeros((3, 3, 4, 4, 4, 4), dtype=complex)
    for b in range(3):
        T_s0[b, b, 0, 0, 0, 0] = 1.0
    T_dot = np.zeros((3, 3, 4, 4, 4, 4), dtype=complex)
    for b in range(3):
        for m in range(3):
            T_dot[b, b, m+1, m+1, 0, 0] = 1.0
    T_c4 = np.zeros((3, 3, 4, 4, 4, 4), dtype=complex)
    for b in range(3):
        for a in range(3):
            for c in range(3):
                if eps3[b, a, c] == 0:
                    continue
                for m in range(3):
                    for n in range(3):
                        for k in range(3):
                            if eps3[n, m, k] != 0:
                                T_c4[b, a, m+1, n+1, k+1, c+1] = eps3[b, a, c] * eps3[n, m, k]
    T_odd = np.zeros((3, 3, 4, 4, 4, 4), dtype=complex)
    for b in range(3):
        for m in range(3):
            for n in range(3):
                for k in range(3):
                    if eps3[m, n, k] != 0:
                        T_odd[b, b, m+1, n+1, k+1, 0] = eps3[m, n, k]
    for b in range(3):
        for a in range(3):
            for c in range(3):
                if eps3[b, a, c] == 0:
                    continue
                for m in range(3):
                    T_odd[b, a, m+1, m+1, 0, c+1] = eps3[b, a, c]
    return {k: v.reshape(3, 3, 4, 4, 16) for k, v in [
        ('WT', T_WT), ('s0', T_s0), ('dot', T_dot), ('c4', T_c4), ('odd', T_odd)
    ]}

TMPL = make_ring_templates()
T_De_base = (4.0/9.0)*TMPL['dot'] + (1.0/9.0)*TMPL['c4']
T_Ne_base = TMPL['dot'] + TMPL['c4']
T_odd_base = TMPL['odd']
T_WT_base = TMPL['WT']

def contract_const_templates_dense(G1, G2, G3, A1, A2, A3):
    T1 = np.einsum('bcmnp,znk->zbcmkp', A1, G3)
    T2 = np.einsum('camnp,znk->zcamkp', A2, G1)
    T3 = np.einsum('abmnp,zkn->zabmkp', A3, G2)
    T12 = np.einsum('zbcmkp,zcakrq->zbamrpq', T1, T2)
    return np.einsum('zbamrpq,zabrms->zpqs', T12, T3)

def contract_const_templates(G1, G2, G3, A1, A2, A3):
    """Exact sparse-p ring contraction (bit-for-bit identical to dense, 4.1x faster!)."""
    nz1 = np.flatnonzero(np.any(A1 != 0, axis=(0, 1, 2, 3)))
    nz2 = np.flatnonzero(np.any(A2 != 0, axis=(0, 1, 2, 3)))
    nz3 = np.flatnonzero(np.any(A3 != 0, axis=(0, 1, 2, 3)))
    T1 = np.einsum('bcmnp,znk->zbcmkp', A1[..., nz1], G3)
    T2 = np.einsum('camnp,znk->zcamkp', A2[..., nz2], G1)
    T3 = np.einsum('abmnp,zkn->zabmkp', A3[..., nz3], G2)
    T12 = np.einsum('zbcmkp,zcakrq->zbamrpq', T1, T2)
    sub = np.einsum('zbamrpq,zabrms->zpqs', T12, T3)
    out = np.zeros((G1.shape[0], 16, 16, 16), dtype=complex)
    out[:, nz1[:, None, None], nz2[None, :, None], nz3[None, None, :]] = sub
    return out

def BEKM08_ring_Q4_64(r_pts, gA):
    """Exact Delta-less N3LO (Q^4) ring 3NF (1302.2872 Eqs. 4.1-4.2) in units Mpi^7/Fpi^6."""
    t12 = sum(tau[0][k] @ tau[1][k] for k in range(3))
    t13 = sum(tau[0][k] @ tau[2][k] for k in range(3))
    t123 = sum(eps3[i, j, k] * (tau[0][i] @ tau[1][j] @ tau[2][k])
               for i in range(3) for j in range(3) for k in range(3))
    M_tot = np.zeros((64, 64), dtype=complex)
    for perm in permutations([0, 1, 2]):
        p1, p2, p3 = perm
        x12 = r_pts[p1] - r_pts[p2]
        x23 = r_pts[p2] - r_pts[p3]
        x31 = r_pts[p3] - r_pts[p1]
        u12 = derivs_U1(x12, 1.0)
        u23 = derivs_U1(x23, 1.0)
        u31_1 = derivs_U1(x31, 1.0)
        u31_2 = derivs_U2(x31, 1.0)
        C_t1 = np.einsum('ija,mnb,im,jp,np->ab', eps3, eps3, u23[2], u12[2], u31_2[2])
        S_t1 = sum(C_t1[a, b] * (sig[1][a] @ sig[2][b]) for a in range(3) for b in range(3))
        s_t2 = np.einsum('ij,ik,jk->', u23[2], u31_2[2], u12[2])
        v_t3 = np.einsum('ija,im,jp,mp->a', eps3, u23[2], u12[2], u31_2[2])
        S_t3 = sum(v_t3[a] * sig[1][a] for a in range(3))
        C_t4 = np.einsum('ija,mnb,in,jp,mp->ab', eps3, eps3, u31_2[2], u12[2], u23[2])
        S_t4 = sum(C_t4[a, b] * (sig[0][a] @ sig[2][b]) for a in range(3) for b in range(3))
        M_gA6 = -(gA**6 / (4096.0 * np.pi**3)) * (
            -4.0 * op_64(S_t1, t12) - 2.0 * s_t2 * op_64(I8, t13)
            + op_64(S_t3, t123) + 3.0 * op_64(S_t4, I8)
        )
        s_w1 = np.einsum('i,ij,j->', u23[1], u31_1[2], u12[1])
        C_w2 = np.einsum('ija,mnb,in,j,m->ab', eps3, eps3, u31_1[2], u12[1], u23[1])
        S_w2 = sum(C_w2[a, b] * (sig[0][a] @ sig[2][b]) for a in range(3) for b in range(3))
        v_w3 = np.einsum('ija,im,j,m->a', eps3, u31_1[2], u12[1], u23[1])
        S_w3 = sum(v_w3[a] * sig[0][a] for a in range(3))
        M_gA4 = (gA**4 / (2048.0 * np.pi**3)) * (
            2.0 * op_64(s_w1 * I8 - S_w2, t12) + op_64(S_w3, t123)
        )
        M_tot += permute_op64(M_gA6 + M_gA4, perm)
    return M_tot

def eval_all_rings_fast(r_pts, gA, hA, D, c_lecs=None, N_q=32, static_delta=False):
    """Exact 64x64 coordinate-space evaluation of ALL SIX N3LO Delta-full ring 3NFs + Delta-less Q4 & Q5."""
    x12 = r_pts[0] - r_pts[1]
    x23 = r_pts[1] - r_pts[2]
    x31 = r_pts[2] - r_pts[0]

    th, w_th = np.polynomial.legendre.leggauss(N_q)
    th = 0.25 * np.pi * (th + 1.0)
    w_th = 0.25 * np.pi * w_th
    s_pts = np.tan(th)
    w_s = 2.0 * w_th / (np.cos(th)**2)
    a_arr = np.sqrt(1.0 + s_pts**2)

    G1 = mat4_batch(x23, a_arr); G2 = mat4_batch(x31, a_arr); G3 = mat4_batch(x12, a_arr)
    G1_0 = mat4_batch(x23, [1.0]); G2_0 = mat4_batch(x31, [1.0]); G3_0 = mat4_batch(x12, [1.0])

    if static_delta:
        f_De = np.full_like(s_pts, 1j * 2.0 * hA**2 / D, dtype=complex)
        f_Do = np.zeros_like(s_pts, dtype=complex)
        f_De0 = 1j * 2.0 * hA**2 / D
    else:
        den = D**2 + s_pts**2
        f_De = 1j * (2.0 * hA**2 * D / den)
        f_Do = -1j * (4.0 * hA**2 * s_pts / (9.0 * den))
        f_De0 = 1j * 2.0 * hA**2 / D

    f_WT  = 0.5j * s_pts
    f_No  = 1j * (gA**2) / (2.0 * s_pts)
    f_No1 = 1j * (gA**2) / 2.0
    f_Ne  = (gA / 2.0)**2
    f_Do0 = -1j * (4.0 * hA**2 / (9.0 * D**2))

    def integrate_triples(triples, weight_s):
        C_tot = np.zeros((16, 16, 16), dtype=complex)
        w = w_s * weight_s
        for A1, A2, A3 in triples:
            Ct = contract_const_templates(G1, G2, G3, A1, A2, A3)
            C_tot += np.einsum('s,spqr->pqr', w, Ct)
        return C_tot

    def eval_s0_triples(triples, scalar):
        C_tot = np.zeros((16, 16, 16), dtype=complex)
        for A1, A2, A3 in triples:
            C_tot += contract_const_templates(G1_0, G2_0, G3_0, A1, A2, A3)[0]
        return scalar * C_tot

    pref = -1j / (128.0 * np.pi**4)
    De, Do, WT, Ne, No = T_De_base, T_odd_base, T_WT_base, T_Ne_base, T_odd_base

    M_DWTWT = pref * tensor16_to_64(integrate_triples([(De, WT, WT), (WT, De, WT), (WT, WT, De)], f_De * f_WT * f_WT))
    M_DNWT  = pref * tensor16_to_64(integrate_triples(list(permutations([De, No, WT])), f_De * f_No * f_WT))

    C_DNNe = np.zeros((16, 16, 16), dtype=complex)
    for A1, A2, A3 in [(De, No, No), (No, De, No), (No, No, De)]:
        Ct  = contract_const_templates(G1, G2, G3, A1, A2, A3) * (f_De * f_No1 * f_No1)[:, None, None, None]
        Ct0 = contract_const_templates(G1_0, G2_0, G3_0, A1, A2, A3)[0] * (f_De0 * f_No1 * f_No1)
        C_DNNe += np.einsum('s,spqr->pqr', w_s / (s_pts**2), Ct - Ct0[None, :, :, :])
    M_DNNe = pref * tensor16_to_64(C_DNNe)

    if static_delta:
        M_DNNo = np.zeros((64, 64), dtype=complex)
        M_DDWT = np.zeros((64, 64), dtype=complex)
        M_DDNo = np.zeros((64, 64), dtype=complex)
    else:
        M_DNNo = (+1.0 / (128.0 * np.pi**3)) * tensor16_to_64(eval_s0_triples(list(permutations([Do, Ne, No])), f_Do0 * f_Ne * f_No1))
        M_DDWT = pref * tensor16_to_64(integrate_triples(list(permutations([De, Do, WT])), f_De * f_Do * f_WT))
        M_DDNo = pref * tensor16_to_64(integrate_triples(list(permutations([De, Do, No])), f_De * f_Do * f_No))

    M_DDNe = (+1.0 / (64.0 * np.pi**3)) * tensor16_to_64(eval_s0_triples([(De, De, Ne), (De, Ne, De), (Ne, De, De)], f_De0 * f_De0 * f_Ne))

    C_DDD = integrate_triples([(De, De, De)], f_De**3)
    if not static_delta:
        C_DDD += integrate_triples([(De, Do, Do), (Do, De, Do), (Do, Do, De)], f_De * f_Do * f_Do)
    M_DDD = pref * tensor16_to_64(C_DDD)

    out = {
        'D_WT_WT': M_DWTWT, 'D_N_WT': M_DNWT,
        'D_N_N_even': M_DNNe, 'D_N_N_odd': M_DNNo, 'D_N_N': M_DNNe + M_DNNo,
        'DD_WT': M_DDWT, 'DD_N_even': M_DDNe, 'DD_N_odd': M_DDNo, 'DD_N': M_DDNe + M_DDNo,
        'DDD': M_DDD, '3Delta': M_DDD,
    }
    out['1Delta'] = M_DWTWT + M_DNWT + M_DNNe + M_DNNo
    out['2Delta'] = M_DDWT + M_DDNe + M_DDNo
    out['Delta_tot'] = out['1Delta'] + out['2Delta'] + out['3Delta']
    out['Q4_dless'] = BEKM08_ring_Q4_64(r_pts, gA)

    if c_lecs is not None:
        c1, c2, c3, c4 = c_lecs
        T_ci_sp = 1j * (-4.0*c1*TMPL['s0'] - 2.0*c3*TMPL['dot'] + c4*TMPL['c4'])
        T_ci_t  = 1j * (-2.0*(c2 + c3)*TMPL['s0'])
        M_c0 = pref * tensor16_to_64(
            integrate_triples([(T_ci_sp, WT, WT), (WT, T_ci_sp, WT), (WT, WT, T_ci_sp)], f_WT**2)
          + integrate_triples([(T_ci_t,  WT, WT), (WT, T_ci_t,  WT), (WT, WT, T_ci_t)], (s_pts**2) * (f_WT**2))
        )
        M_c2 = pref * tensor16_to_64(
            integrate_triples(list(permutations([T_ci_sp, No, WT])), f_No * f_WT)
          + integrate_triples(list(permutations([T_ci_t,  No, WT])), (s_pts**2) * f_No * f_WT)
        )
        C_c4 = np.zeros((16, 16, 16), dtype=complex)
        for A1, A2, A3 in [(T_ci_sp, No, No), (No, T_ci_sp, No), (No, No, T_ci_sp)]:
            Ct  = contract_const_templates(G1, G2, G3, A1, A2, A3) * (f_No1**2)
            Ct0 = contract_const_templates(G1_0, G2_0, G3_0, A1, A2, A3)[0] * (f_No1**2)
            C_c4 += np.einsum('s,spqr->pqr', w_s / (s_pts**2), Ct - Ct0[None, :, :, :])
        C_c4 += integrate_triples([(T_ci_t, Ne, Ne), (Ne, T_ci_t, Ne), (Ne, Ne, T_ci_t)],
                                  np.full_like(s_pts, 4.0 * (f_Ne**2), dtype=complex))
        M_c4 = pref * tensor16_to_64(C_c4)
        out['Q5_dless'] = M_c0 + M_c2 + M_c4
    return out

def build_KGE13_basis_64(r_pts):
    """Exact 22 symmetrized KGE13 local 3NF operators (1302.2872 Eq. 5.1)."""
    def single_G(r_p):
        r12 = r_p[0] - r_p[1]; h12 = r12 / np.linalg.norm(r12)
        r23 = r_p[1] - r_p[2]; h23 = r23 / np.linalg.norm(r23)
        r13 = r_p[0] - r_p[2]; h13 = r13 / np.linalg.norm(r13)
        hx = np.cross(h12, h23)
        t13 = sum(tau[0][k] @ tau[2][k] for k in range(3))
        t23 = sum(tau[1][k] @ tau[2][k] for k in range(3))
        t123 = sum(eps3[i, j, k] * (tau[0][i] @ tau[1][j] @ tau[2][k])
                   for i in range(3) for j in range(3) for k in range(3))
        s12 = sum(sig[0][k] @ sig[1][k] for k in range(3))
        s13 = sum(sig[0][k] @ sig[2][k] for k in range(3))
        s123 = sum(eps3[i, j, k] * (sig[0][i] @ sig[1][j] @ sig[2][k])
                   for i in range(3) for j in range(3) for k in range(3))
        def sd(nuc, v): return sum(v[k] * sig[nuc][k] for k in range(3))
        s1xs2_h23 = sum(eps3[i, j, k] * h23[k] * (sig[0][i] @ sig[1][j])
                        for i in range(3) for j in range(3) for k in range(3))
        return [
            op_64(I8, I8), op_64(I8, t13), op_64(s13, I8), op_64(s13, t13),
            op_64(s12, t23), op_64(s123, t123), op_64(sd(1, hx), t123),
            op_64(sd(0, h23) @ sd(2, h23), I8), op_64(sd(2, h23) @ sd(0, h12), I8),
            op_64(sd(0, h23) @ sd(2, h12), I8), op_64(sd(0, h23) @ sd(1, h23), t23),
            op_64(sd(0, h23) @ sd(1, h12), t23), op_64(sd(0, h12) @ sd(1, h23), t23),
            op_64(sd(0, h12) @ sd(1, h12), t23), op_64(sd(0, h13) @ sd(2, h13), t13),
            op_64(sd(1, h12) @ sd(2, h12), t23), op_64(sd(0, h23) @ sd(2, h12), t13),
            op_64(s13 @ sd(1, hx), t123), op_64(sd(2, h23) @ s1xs2_h23, t123),
            op_64(sd(0, h23) @ sd(1, h23) @ sd(2, hx), t123),
            op_64(sd(0, h13) @ sd(2, h13) @ sd(1, hx), t123),
            op_64(sd(0, h23) @ sd(2, h12) @ sd(1, hx), t123),
        ]
    Os = [np.zeros((64, 64), dtype=complex) for _ in range(22)]
    for perm in permutations([0, 1, 2]):
        Gp = single_G([r_pts[perm[0]], r_pts[perm[1]], r_pts[perm[2]]])
        for idx in range(22):
            Os[idx] += permute_op64(Gp[idx], perm)
    return Os

def build_3N_states():
    u = np.array([1.0, 0.0]); d = np.array([0.0, 1.0])
    def k3(a, b, c): return np.kron(np.kron(a, b), c)
    chi_rho = (k3(u, d, u) - k3(d, u, u)) / np.sqrt(2.0)
    chi_lam = (2*k3(u, u, d) - k3(u, d, u) - k3(d, u, u)) / np.sqrt(6.0)
    eta_rho = (k3(u, d, d) - k3(d, u, d)) / np.sqrt(2.0)
    eta_lam = -(2*k3(d, d, u) - k3(d, u, d) - k3(u, d, d)) / np.sqrt(6.0)
    psi_3H = (np.kron(chi_rho, eta_lam) - np.kron(chi_lam, eta_rho)) / np.sqrt(2.0)
    eta_3n = k3(d, d, d); chi_32 = k3(u, u, u)
    return {
        '3H_S12_T12': [psi_3H],
        '3n_S12_T32': [np.kron(chi_rho, eta_3n), np.kron(chi_lam, eta_3n)],
        '3n_S32_T32': [np.kron(chi_32, eta_3n)],
        'Nd_S32_T12': [np.kron(chi_32, eta_rho), np.kron(chi_32, eta_lam)],
    }

# ==============================================================================
# PART 2: EXACT NN CHIRAL POTENTIALS & LIPPMANN-SCHWINGER / BbS SOLVER
# ==============================================================================
_GL32_X, _GL32_W = np.polynomial.legendre.leggauss(32)
_GL32_T, _GL32_WT = 0.5 * (_GL32_X + 1.0), 0.5 * _GL32_W
_GL48_X, _GL48_W = np.polynomial.legendre.leggauss(48)
_GL16_X, _GL16_W = np.polynomial.legendre.leggauss(16)
_Z32, _WZ32 = _GL32_X, _GL32_W

def L_sfr(q, mpi, Lam_t):
    q = np.asarray(q, dtype=float)
    w = np.sqrt(4.0 * mpi**2 + q**2)
    qs = np.where(q < 1e-10, 1e-10, q)
    if np.isinf(Lam_t):
        res = (w / qs) * np.log((w + qs) / (2.0 * mpi))
        return np.where(q < 1e-10, 1.0, res)
    sL = np.sqrt(Lam_t**2 - 4.0 * mpi**2)
    num = Lam_t**2 * (2.0*mpi**2 + qs**2) - 2.0*mpi**2 * qs**2 + Lam_t * sL * qs * w
    den = 2.0 * mpi**2 * (Lam_t**2 + qs**2)
    res = (w / (2.0 * qs)) * np.log(num / den)
    return np.where(q < 1e-10, sL / Lam_t, res)

def A_sfr(q, mpi, Lam_t):
    q = np.asarray(q, dtype=float)
    qs = np.where(q < 1e-10, 1e-10, q)
    if np.isinf(Lam_t):
        res = np.arctan(qs / (2.0 * mpi)) / (2.0 * qs)
        return np.where(q < 1e-10, 1.0 / (4.0 * mpi), res)
    res = np.arctan(qs * (Lam_t - 2.0 * mpi) / (qs**2 + 2.0 * Lam_t * mpi)) / (2.0 * qs)
    return np.where(q < 1e-10, (Lam_t - 2.0 * mpi) / (4.0 * Lam_t * mpi), res)

def D_sfr(q, mpi, Delta, Lam_t):
    q = np.asarray(q, dtype=float)
    q_shape = q.shape
    qf = q.ravel()
    if np.isinf(Lam_t):
        out = np.empty_like(qf)
        for idx, qv in enumerate(qf):
            val, _ = quad(lambda u: np.arctan(u / (2.0 * Delta)) * u / (np.sqrt(4.0*mpi**2 + u**2) * (4.0*mpi**2 + u**2 + qv**2)),
                          0.0, np.inf, epsabs=1e-15, epsrel=1e-13, limit=200)
            out[idx] = val / Delta
        return out.reshape(q_shape)
    else:
        umax = np.sqrt(Lam_t**2 - 4.0 * mpi**2)
        u = umax * _GL32_T
        mu = np.sqrt(4.0 * mpi**2 + u**2)
        dmu = (umax * _GL32_WT) * (u / mu)
        atan_v = np.arctan(np.sqrt(np.maximum(0.0, mu**2 - 4.0 * mpi**2)) / (2.0 * Delta))
        res = np.sum((dmu * atan_v)[None, :] / (mu[None, :]**2 + qf[:, None]**2), axis=1) / Delta
        return res.reshape(q_shape)

def H_sfr(q, mpi, Delta, Lam_t):
    q = np.asarray(q, dtype=float)
    w2 = 4.0 * mpi**2 + q**2
    Sig = 2.0 * mpi**2 + q**2 - 2.0 * Delta**2
    q0 = 2.0 * np.sqrt(Delta**2 - mpi**2)
    Lq = L_sfr(q, mpi, Lam_t)
    Lq0 = float(L_sfr(q0, mpi, Lam_t))
    denom = w2 - 4.0 * Delta**2
    near = np.abs(denom) < 1e-8
    res = (2.0 * Sig / np.where(near, 1.0, denom)) * (Lq - Lq0)
    if np.any(near):
        eps = 1e-5
        dL = (float(L_sfr(np.sqrt(q0**2 + eps), mpi, Lam_t)) - float(L_sfr(np.sqrt(q0**2 - eps), mpi, Lam_t))) / (2.0 * eps)
        res = np.where(near, q0**2 * dL, res)
    return res

def V_1PE_np(q, I, pars):
    fac = -(pars['gA']**2) / (4.0 * pars['fpi']**2)
    v0 = fac / (q**2 + pars['mpi0']**2)
    vc = fac / (q**2 + pars['mpic']**2)
    return -v0 + (-1.0 if I == 0 else +1.0) * 2.0 * vc

def V_2PE_NLO_dless(q, pars, fn_L=L_sfr):
    gA, fpi, mpi, Lt = pars['gA'], pars['fpi'], pars['mpi'], pars['Lam_t']
    w2 = 4.0 * mpi**2 + q**2
    L = fn_L(q, mpi, Lt)
    z = np.zeros_like(q)
    WC = (L / (384.0 * np.pi**2 * fpi**4)) * (
        4.0*mpi**2*(1.0 + 4.0*gA**2 - 5.0*gA**4) + q**2*(1.0 + 10.0*gA**2 - 23.0*gA**4) - 48.0*gA**4*mpi**4/w2
    )
    VT = -(3.0 * gA**4 / (64.0 * np.pi**2 * fpi**4)) * L
    return z, WC, -q**2 * VT, z, VT, z

def V_2PE_NLO_delta(q, pars, fn_L=L_sfr, fn_A=A_sfr, fn_D=D_sfr, fn_H=H_sfr):
    gA, hA, fpi, mpi, D, Lt = pars['gA'], pars['hA'], pars['fpi'], pars['mpi'], pars['Delta'], pars['Lam_t']
    w2 = 4.0 * mpi**2 + q**2
    Sig = 2.0 * mpi**2 + q**2 - 2.0 * D**2
    L, A, Df, H = fn_L(q, mpi, Lt), fn_A(q, mpi, Lt), fn_D(q, mpi, D, Lt), fn_H(q, mpi, D, Lt)
    WC_tri = -(hA**2 / (216.0 * np.pi**2 * fpi**4)) * ((6.0*Sig - w2)*L + 12.0*D**2*Sig*Df)
    VC_1 = -(gA**2 * hA**2 / (12.0 * np.pi * fpi**4 * D)) * ((2.0*mpi**2 + q**2)**2) * A
    WC_1 = -(gA**2 * hA**2 / (216.0 * np.pi**2 * fpi**4)) * ((12.0*D**2 - 20.0*mpi**2 - 11.0*q**2)*L + 6.0*Sig**2*Df)
    VT_1 = -(gA**2 * hA**2 / (48.0 * np.pi**2 * fpi**4)) * (-2.0*L + (w2 - 4.0*D**2)*Df)
    WT_1 = -(gA**2 * hA**2 / (144.0 * np.pi * fpi**4 * D)) * w2 * A
    VC_2 = -(hA**4 / (27.0 * np.pi**2 * fpi**4)) * (-4.0*D**2*L + Sig*(H + (Sig + 8.0*D**2)*Df))
    WC_2 = -(hA**4 / (486.0 * np.pi**2 * fpi**4)) * ((12.0*Sig - w2)*L + 3.0*Sig*(H + (8.0*D**2 - Sig)*Df))
    VT_2 = -(hA**4 / (216.0 * np.pi**2 * fpi**4)) * (6.0*L + (12.0*D**2 - w2)*Df)
    WT_2 = -(hA**4 / (1296.0 * np.pi**2 * fpi**4)) * (2.0*L + (4.0*D**2 + w2)*Df)
    VC, WC, VT, WT = VC_1 + VC_2, WC_tri + WC_1 + WC_2, VT_1 + VT_2, WT_1 + WT_2
    return VC, WC, -q**2 * VT, -q**2 * WT, VT, WT

def V_2PE_NNLO_dless(q, pars, fn_A=A_sfr):
    gA, fpi, mpi, Lt = pars['gA'], pars['fpi'], pars['mpi'], pars['Lam_t']
    c1, c3, c4 = pars['c1'], pars['c3'], pars['c4']
    w2 = 4.0 * mpi**2 + q**2
    A = fn_A(q, mpi, Lt)
    z = np.zeros_like(q)
    VC = (3.0 * gA**2 / (16.0 * np.pi * fpi**4)) * (2.0*mpi**2*(c3 - 2.0*c1) + c3*q**2) * (2.0*mpi**2 + q**2) * A
    WT = -(gA**2 * c4 / (32.0 * np.pi * fpi**4)) * w2 * A
    return VC, z, z, -q**2 * WT, z, WT

def V_2PE_NNLO_delta(q, pars, fn_L=L_sfr, fn_D=D_sfr):
    hA, fpi, mpi, D, Lt = pars['hA'], pars['fpi'], pars['mpi'], pars['Delta'], pars['Lam_t']
    c1, c2, c3, c4 = pars['c1'], pars['c2'], pars['c3'], pars['c4']
    w2 = 4.0 * mpi**2 + q**2
    Sig = 2.0 * mpi**2 + q**2 - 2.0 * D**2
    L, Df = fn_L(q, mpi, Lt), fn_D(q, mpi, D, Lt)
    z = np.zeros_like(q)
    VC = -(hA**2 * D / (18.0 * np.pi**2 * fpi**4)) * (
        6.0*Sig*(4.0*c1*mpi**2 - 2.0*c2*D**2 - c3*(2.0*D**2 + Sig))*Df
      + (-24.0*c1*mpi**2 + c2*(w2 - 6.0*Sig) + 6.0*c3*(2.0*D**2 + Sig))*L
    )
    WT = -(c4 * hA**2 * D / (72.0 * np.pi**2 * fpi**4)) * ((w2 - 4.0*D**2)*Df - 2.0*L)
    return VC, z, z, -q**2 * WT, z, WT

def precompute_2loop_spectral(Lt, lecs, pars):
    mpi, gA, fpi = pars['mpi'], pars['gA'], pars['fpi']
    d1p2, d3, d5, d14m15 = lecs['d1p2'], lecs['d3'], lecs['d5'], lecs['d14m15']
    if np.isinf(Lt):
        th = 0.25 * np.pi * (_GL48_X + 1.0)
        mu = 2.0 * mpi + np.tan(th)
        w_mu = 0.25 * np.pi * _GL48_W / (np.cos(th)**2)
        kap = np.sqrt(np.maximum(0.25 * mu**2 - mpi**2, 1e-30))
    else:
        umax = np.sqrt(Lt**2 - 4.0*mpi**2)
        u = umax * _GL32_T
        mu = np.sqrt(4.0*mpi**2 + u**2)
        w_mu = (umax * _GL32_WT) * (u / mu)
        kap = 0.5 * u
    log_p = np.log((mu + 2.0*mpi) / (mu - 2.0*mpi + 1e-30))
    ImVC = (3.0*gA**4*(2.0*mpi**2 - mu**2)/(np.pi*mu*(4.0*fpi)**6)) * (
        (mpi**2 - 2.0*mu**2)*(2.0*mpi + ((2.0*mpi**2 - mu**2)/(2.0*mu))*log_p)
        + 4.0*gA**2*mpi*(2.0*mpi**2 - mu**2)
    )
    ImWT = (gA**4*(4.0*mpi**2 - mu**2)/(np.pi*(4.0*fpi)**6 * mu**2)) * (
        (mpi**2 - 0.25*mu**2)*log_p + (1.0 + 2.0*gA**2)*mu*mpi
    )
    ImWS = (mu**2) * ImWT
    x = 0.5*(_GL16_X + 1.0); wx = 0.5*_GL16_W
    mu2 = mu[:, None]**2; kx = kap[:, None]*x[None, :]; kx2 = kx**2
    sq_mk = np.sqrt(mpi**2 + kx2); ln_mk = np.log((kx + sq_mk)/mpi)
    pref_wc = gA**2*(mu2 - 2.0*mpi**2) + 2.0*(1.0 - gA**2)*kx2
    br_wc = (96.0*np.pi**2*fpi**2*((2.0*mpi**2 - mu2)*d1p2 - 2.0*kx2*d3 + 4.0*mpi**2*d5)
             + (4.0*mpi**2*(1.0+2.0*gA**2) - mu2*(1.0+5.0*gA**2))*(kap[:, None]/mu[:, None])*np.log((mu[:, None]+2.0*kap[:, None])/(2.0*mpi))
             + (mu2/12.0)*(5.0 + 13.0*gA**2) - 2.0*mpi**2*(1.0 + 2.0*gA**2)
             - 3.0*kx2 + 6.0*kx*sq_mk*ln_mk
             + gA**4*(mu2 - 2.0*kx2 - 2.0*mpi**2)*(5.0/6.0 + mpi**2/kx2 - (1.0 + mpi**2/kx2)**1.5 * ln_mk))
    ImWC = (2.0*kap/(3.0*mu*(8.0*np.pi*fpi**2)**3)) * np.sum(wx[None, :] * pref_wc * br_wc, axis=1)
    br_vs = (1.0 - x[None, :]**2)*(1.0/6.0 - mpi**2/kx2 + (1.0 + mpi**2/kx2)**1.5 * ln_mk)
    ImVS = (gA**2*mu*kap**3/(8.0*np.pi*fpi**4))*(-d14m15) + (2.0*gA**6*mu*kap**3/(8.0*np.pi*fpi**2)**3)*np.sum(wx[None, :]*br_vs, axis=1)
    ImVT = ImVS / (mu**2)
    return dict(mu2=mu**2,
                w_VC=w_mu*ImVC/(mu**5), w_WC=w_mu*ImWC/(mu**5),
                w_VS=w_mu*ImVS/(mu**5), w_WS=w_mu*ImWS/(mu**5),
                w_VT=w_mu*ImVT/(mu**3), w_WT=w_mu*ImWT/(mu**3))

def eval_2loop_from_spec(q, spec):
    q2 = q**2; q4 = q2**2; q6 = q4*q2
    inv_d = 1.0 / (spec['mu2'] + q2[..., None])
    c_CS, c_T = -(2.0 / np.pi) * q6, +(2.0 / np.pi) * q4
    return (c_CS * np.tensordot(inv_d, spec['w_VC'], axes=([-1], [0])),
            c_CS * np.tensordot(inv_d, spec['w_WC'], axes=([-1], [0])),
            c_CS * np.tensordot(inv_d, spec['w_VS'], axes=([-1], [0])),
            c_CS * np.tensordot(inv_d, spec['w_WS'], axes=([-1], [0])),
            c_T  * np.tensordot(inv_d, spec['w_VT'], axes=([-1], [0])),
            c_T  * np.tensordot(inv_d, spec['w_WT'], axes=([-1], [0])))

def V_2PE_N3LO_fb_rel(q, pars, lecs):
    mpi, gA, fpi, MN, Lt = pars['mpi'], pars['gA'], pars['fpi'], pars['MN'], pars['Lam_t']
    c1, c2, c3, c4 = lecs['c1'], lecs['c2'], lecs['c3'], lecs['c4']
    w2 = 4.0*mpi**2 + q**2
    A = A_sfr(q, mpi, Lt)
    if np.isinf(Lt):
        th = 0.25 * np.pi * (_GL48_X + 1.0)
        mu = 2.0 * mpi + np.tan(th)
        w_mu = 0.25 * np.pi * _GL48_W / (np.cos(th)**2)
        kap = np.sqrt(np.maximum(0.25 * mu**2 - mpi**2, 1e-30))
    else:
        umax = np.sqrt(Lt**2 - 4.0*mpi**2)
        u = umax * _GL32_T
        mu = np.sqrt(4.0*mpi**2 + u**2)
        w_mu = (umax * _GL32_WT) * (u / mu)
        kap = 0.5 * u
    ImL = -np.pi * kap / mu
    w2_mu = -4.0 * kap**2
    ImVC_fb = (3.0/(16.0*np.pi**2*fpi**4)) * (((c2/6.0)*w2_mu + c3*(2.0*mpi**2 - mu**2) - 4.0*c1*mpi**2)**2 + (c2**2/45.0)*w2_mu**2) * ImL
    ImWT_fb = (c4**2/(96.0*np.pi**2*fpi**4)) * w2_mu * ImL
    ImWS_fb = (mu**2) * ImWT_fb
    q2 = q**2; q4 = q2**2; q6 = q4*q2
    inv_d = 1.0 / (mu**2 + q2[..., None])
    VC_fb = -(2.0/np.pi) * q6 * np.tensordot(inv_d, w_mu * ImVC_fb / (mu**5), axes=([-1], [0]))
    WT_fb = +(2.0/np.pi) * q4 * np.tensordot(inv_d, w_mu * ImWT_fb / (mu**3), axes=([-1], [0]))
    WS_fb = -(2.0/np.pi) * q6 * np.tensordot(inv_d, w_mu * ImWS_fb / (mu**5), axes=([-1], [0]))

    VC_r = (3.0*gA**4/(128.0*np.pi*fpi**4*MN)) * (mpi**5/(2.0*w2) + (2.0*mpi**2+q**2)*(q**2-mpi**2)*A)
    WC_r = (gA**2/(64.0*np.pi*fpi**4*MN)) * (3.0*gA**2*mpi**5/(2.0*w2) + (gA**2*(3.0*mpi**2+2.0*q**2) - 2.0*mpi**2 - q**2)*(2.0*mpi**2+q**2)*A)
    VT_r = (3.0*gA**4/(256.0*np.pi*fpi**4*MN)) * (5.0*mpi**2 + 2.0*q**2) * A
    VS_r = -q**2 * VT_r
    WT_r = (gA**2/(128.0*np.pi*fpi**4*MN)) * (gA**2*(3.0*mpi**2 + q**2) - w2) * A
    WS_r = -q**2 * WT_r
    VLS_r = (3.0*gA**4/(32.0*np.pi*fpi**4*MN)) * (2.0*mpi**2 + q**2) * A
    WLS_r = (gA**2*(1.0 - gA**2)/(32.0*np.pi*fpi**4*MN)) * w2 * A
    return (VC_fb+VC_r), WC_r, VS_r, (WS_fb+WS_r), VT_r, (WT_fb+WT_r), VLS_r, WLS_r

def partial_wave_project_grid(p_grid, J, I, V_func):
    N = len(p_grid)
    pp = p_grid[:, None, None]; p = p_grid[None, :, None]
    z = _Z32[None, None, :]; wz = _WZ32[None, None, :]
    q2 = np.maximum(0.0, pp**2 + p**2 - 2.0 * pp * p * z)
    q = np.sqrt(q2)
    VC, VS, VT, VLS, VsL = V_func(q, pp, p, z, I)
    PJ  = eval_legendre(J, _Z32)[None, None, :]
    PJp = eval_legendre(J + 1, _Z32)[None, None, :]
    PJm = eval_legendre(J - 1, _Z32)[None, None, :] if J >= 1 else np.zeros_like(PJ)
    def leg_int(arr, P): return 2.0 * np.pi * np.sum(arr * P * wz, axis=2)

    p2 = p_grid[None, :]; pp2 = p_grid[:, None]
    sum_p2 = pp2**2 + p2**2; prod_p = pp2 * p2
    VC_J, VS_J = leg_int(VC, PJ), leg_int(VS, PJ)
    VT_J, VT_Jp = leg_int(VT, PJ), leg_int(VT, PJp)
    VT_Jm = leg_int(VT, PJm) if J >= 1 else np.zeros((N, N))
    VC_Jp, VS_Jp = leg_int(VC, PJp), leg_int(VS, PJp)
    VC_Jm = leg_int(VC, PJm) if J >= 1 else np.zeros((N, N))
    VS_Jm = leg_int(VS, PJm) if J >= 1 else np.zeros((N, N))

    V0 = VC_J - 3.0 * VS_J - leg_int(q2 * VT, PJ)
    V1 = (VC_J + VS_J) + sum_p2 * VT_J - (2.0 * prod_p / (2*J + 1.0)) * (J * VT_Jp + (J + 1.0) * VT_Jm) if J >= 1 else np.zeros((N, N))
    if J >= 1:
        V11 = (VC_Jm + VS_Jm) + (1.0 / (2*J + 1.0)) * (sum_p2 * VT_Jm - 2.0 * prod_p * VT_J)
        V22 = (VC_Jp + VS_Jp) - (1.0 / (2*J + 1.0)) * (sum_p2 * VT_Jp - 2.0 * prod_p * VT_J)
        fac12 = -2.0 * np.sqrt(J * (J + 1.0)) / (2*J + 1.0)
        V12 = fac12 * (p2**2 * VT_Jm + pp2**2 * VT_Jp - 2.0 * prod_p * VT_J)
        V21 = fac12 * (pp2**2 * VT_Jm + p2**2 * VT_Jp - 2.0 * prod_p * VT_J)
    else:
        V11 = np.zeros((N, N)); V12 = np.zeros((N, N)); V21 = np.zeros((N, N))
        V22 = (VC_Jp + VS_Jp) - (sum_p2 * VT_Jp - 2.0 * prod_p * VT_J)

    if np.any(VLS != 0.0):
        VLS_Jp2 = leg_int(VLS, eval_legendre(J + 2, _Z32)[None, None, :])
        VLS_Jm2 = leg_int(VLS, eval_legendre(J - 2, _Z32)[None, None, :]) if J >= 2 else np.zeros((N, N))
        VLS_Jp, VLS_J = leg_int(VLS, PJp), leg_int(VLS, PJ)
        VLS_Jm = leg_int(VLS, PJm) if J >= 1 else np.zeros((N, N))
        if J >= 1: V1  += (-1.0 / (2*J + 1.0)) * prod_p * (VLS_Jm - VLS_Jp)
        if J >= 2: V11 += ((J - 1.0) / (2*J - 1.0)) * prod_p * (VLS_Jm2 - VLS_J)
        V22 += (-(J + 2.0) / (2*J + 3.0)) * prod_p * (VLS_J - VLS_Jp2)
    return {'S0': V0, 'S1': V1, '11': V11, '22': V22, '12': V12, '21': V21}

def make_k_grid(N=64, scale=0.45):
    x, w = np.polynomial.legendre.leggauss(N)
    th = 0.25 * np.pi * (x + 1.0)
    return scale * np.tan(th), scale * 0.25 * np.pi * w / (np.cos(th)**2)

def solve_K_uncoupled(p_on, p_grid, w_grid, V_full, MN):
    N = len(p_grid)
    u = np.zeros(N + 1)
    denom = p_on**2 - p_grid**2
    u[:N] = MN * w_grid * (p_grid**2) / denom
    u[N]  = -MN * (p_on**2) * np.sum(w_grid / denom)
    K_vec = np.linalg.solve(np.eye(N + 1) - V_full * u[None, :], V_full[:, N])
    K_on = K_vec[N]
    return np.degrees(np.arctan(-0.5 * np.pi * MN * p_on * K_on)), K_on

def solve_K_coupled(p_on, p_grid, w_grid, V11, V12, V21, V22, MN):
    N = len(p_grid); M = N + 1
    u = np.zeros(M)
    denom = p_on**2 - p_grid**2
    u[:N] = MN * w_grid * (p_grid**2) / denom
    u[N]  = -MN * (p_on**2) * np.sum(w_grid / denom)
    V_blk = np.block([[V11, V12], [V21, V22]])
    u2 = np.concatenate([u, u])
    K_sol = np.linalg.solve(np.eye(2*M) - V_blk * u2[None, :], np.column_stack([V_blk[:, N], V_blk[:, M+N]]))
    K_on = np.array([[K_sol[N, 0], K_sol[N, 1]], [K_sol[M+N, 0], K_sol[M+N, 1]]])
    rho = 0.5 * np.pi * MN * p_on
    S = (np.eye(2) - 1j*rho*K_on) @ np.linalg.inv(np.eye(2) + 1j*rho*K_on)
    d1, d2 = 0.5 * np.angle(S[0, 0]), 0.5 * np.angle(S[1, 1])
    eps = 0.5 * np.arcsin(np.clip((S[0, 1] * np.exp(-1j*(d1 + d2))).imag, -1.0, 1.0))
    return np.degrees(d1), np.degrees(d2), np.degrees(eps), K_on

def solve_deuteron(p_grid, w_grid, V11, V12, V21, V22, MN):
    N = len(p_grid)
    V_blk = np.block([[V11, V12], [V21, V22]])
    wp2 = w_grid * (p_grid**2); wp2_2 = np.concatenate([wp2, wp2])
    def max_eig(B_GeV):
        g0 = -MN / (MN * B_GeV + p_grid**2)
        g0_2 = np.concatenate([g0, g0])
        return np.max(np.linalg.eigvals(g0_2[:, None] * V_blk * wp2_2[None, :]).real) - 1.0
    B_GeV = brentq(max_eig, 1e-4, 0.02, xtol=1e-13)
    gam2 = MN * B_GeV; gam = np.sqrt(gam2)
    g0 = -MN / (gam2 + p_grid**2); g0_2 = np.concatenate([g0, g0])
    eigs_v, vecs = np.linalg.eig(g0_2[:, None] * V_blk * wp2_2[None, :])
    psi = vecs[:, np.argmax(eigs_v.real)].real
    u_p, w_p = psi[:N], psi[N:]
    norm = np.sqrt(np.sum(wp2 * (u_p**2 + w_p**2)))
    u_p /= norm; w_p /= norm
    if u_p[0] < 0: u_p, w_p = -u_p, -w_p
    P_D = 100.0 * np.sum(wp2 * (w_p**2))
    phi0 = (p_grid**2 + gam2) * u_p; phi2 = (p_grid**2 + gam2) * w_p
    p_ext = np.concatenate([[0.0], p_grid])
    c0_0 = np.polyfit(p_grid[:3]**2, phi0[:3], 2)[-1]
    cs0 = CubicSpline(p_ext, np.concatenate([[c0_0], phi0]), bc_type=((1, 0.0), 'not-a-knot'))
    cs2 = CubicSpline(p_ext, np.concatenate([[0.0], phi2]), bc_type=((1, 0.0), 'not-a-knot'))
    du_dp = cs0(p_grid, 1) / (p_grid**2 + gam2) - 2.0*p_grid*u_p / (p_grid**2 + gam2)
    dw_dp = cs2(p_grid, 1) / (p_grid**2 + gam2) - 2.0*p_grid*w_p / (p_grid**2 + gam2)
    r_str = 0.5 * np.sqrt(np.sum(w_grid * (p_grid**2*(du_dp**2 + dw_dp**2) + 6.0*w_p**2))) * HBARC_G
    int_uw = -np.sum(w_grid * (p_grid**2*du_dp*dw_dp + 3.0*p_grid*w_p*du_dp))
    int_w2 = np.sum(w_grid * (p_grid**2*dw_dp**2 + 6.0*w_p**2))
    Q_fm2 = (1.0/20.0) * (np.sqrt(8.0)*int_uw - int_w2) * (HBARC_G**2)
    p_fine = np.linspace(1e-5, 2.5, 4000); dp_f = p_fine[1] - p_fine[0]
    u_f = cs0(p_fine) / (p_fine**2 + gam2); w_f = cs2(p_fine) / (p_fine**2 + gam2)
    ra = 12.0; rG = ra / HBARC_G; pr = p_fine * rG
    j0 = np.sin(pr)/pr; j2 = (3.0/pr**3 - 1.0/pr)*np.sin(pr) - (3.0/pr**2)*np.cos(pr)
    u_ra = np.sqrt(2.0/np.pi) * rG * np.sum(p_fine**2 * j0 * u_f) * dp_f / np.sqrt(HBARC_G)
    w_ra = np.sqrt(2.0/np.pi) * rG * np.sum(p_fine**2 * j2 * w_f) * dp_f / np.sqrt(HBARC_G)
    gam_fm = gam / HBARC_G
    return dict(B_d=B_GeV*1000.0, A_S=u_ra*np.exp(gam_fm*ra),
                eta=w_ra/(u_ra*(1.0 + 3.0/(gam_fm*ra) + 3.0/(gam_fm*ra)**2)),
                r_str=r_str, Q=Q_fm2, P_D=P_D)

# Unified fitting grid & operator builder for Pillar 2 & Pillar 3:
def Tlab_to_pcm(Tlab_MeV):
    T = Tlab_MeV / 1000.0
    Mp, Mn = BASE_PARS['Mp'], BASE_PARS['Mn']
    return np.sqrt((Mp**2 * T * (T + 2.0*Mn)) / ((Mp + Mn)**2 + 2.0*Mp*T))

P_OFF, W_OFF = make_k_grid(N=48, scale=0.40)
P_ON_LIST = np.array([Tlab_to_pcm(E) for E in ELAB_GRID])
P_ALL = np.concatenate([P_OFF, P_ON_LIST])
N_OFF = len(P_OFF)
MN_G = BASE_PARS['MN']

def reg_mat(p_vec, Lam, n_exp=2.0):
    f = np.exp(-(p_vec / Lam)**(2.0 * n_exp))
    return f[:, None] * f[None, :]

def minrel_mat(p_vec):
    E = np.sqrt(MN_G**2 + p_vec**2)
    s = np.sqrt(MN_G / E)
    return (1.0 / (2.0*np.pi)**3) * (s[:, None] * s[None, :])

MINREL_ALL = minrel_mat(P_ALL)


# ==============================================================================
# PART 2B: LONG-RANGE POTENTIAL BUILDER (EXACT PUBLISHED TERMS, NO eta_sat BOUND)
#          + CONVERGED RKE18 MINIMAL-BASIS NN FITTER & MULTI-START STABILITY
# ==============================================================================
def make_long_range_op(theory, order, Lam_t=0.700, use_dless_2loop_diag=False):
    """
    Build momentum-space long-range NN potential operator.
      - theory == 'dless': complete Delta-less 1PE + 2PE through N3LO (EMN17/1411.5335 App. D).
      - theory == 'dfull': complete Delta-full 1PE + 2PE through NNLO (0703087);
        at N3LO, includes published LO-NNLO Delta-full 2PE + N3LO nucleonic 2PE with
        Delta-full Roy-Steiner LECs (explicitly INCOMPLETE: lacks unpublished finite-Delta
        two-loop, consistent 1/M_N Delta, and 3PE diagrams).
      - use_dless_2loop_diag: OPTIONAL diagnostic ONLY that swaps the nucleonic 2-loop
        spectral integral from d_i^df to d_i^dl (explicitly NOT a bound on unpublished
        finite-Delta two-loop or 1/M_N Delta diagrams).
    """
    pars = dict(BASE_PARS, Lam_t=Lam_t)
    spec_dl = precompute_2loop_spectral(Lam_t, RS_LECS['N3LO_dl'], pars) if (order == 'N3LO' and (theory == 'dless' or use_dless_2loop_diag)) else None
    spec_df = precompute_2loop_spectral(Lam_t, RS_LECS['N3LO_df'], pars) if (order == 'N3LO' and theory == 'dfull' and not use_dless_2loop_diag) else None

    def op(q, pp, p, z, I):
        tau_f = 4.0*I - 3.0
        z0 = np.zeros_like(q)
        VC, VS, VT, VLS = z0.copy(), z0.copy(), V_1PE_np(q, I, pars).copy(), z0.copy()
        if order == 'LO':
            return VC, VS, VT, VLS, z0
        vc1, wc1, vs1, ws1, vt1, wt1 = V_2PE_NLO_dless(q, pars)
        VC += vc1 + tau_f*wc1; VS += vs1 + tau_f*ws1; VT += vt1 + tau_f*wt1
        if theory == 'dfull':
            vcD, wcD, vsD, wsD, vtD, wtD = V_2PE_NLO_delta(q, pars)
            VC += vcD + tau_f*wcD; VS += vsD + tau_f*wsD; VT += vtD + tau_f*wtD
        if order == 'NLO':
            return VC, VS, VT, VLS, z0
        lecs = RS_LECS[('NNLO_' if order == 'NNLO' else 'N3LO_') + ('dl' if theory == 'dless' else 'df')]
        p_c = dict(pars, **lecs)
        vc3, wc3, vs3, ws3, vt3, wt3 = V_2PE_NNLO_dless(q, p_c)
        VC += vc3 + tau_f*wc3; VS += vs3 + tau_f*ws3; VT += vt3 + tau_f*wt3
        if theory == 'dfull':
            vc3D, wc3D, vs3D, ws3D, vt3D, wt3D = V_2PE_NNLO_delta(q, p_c)
            VC += vc3D + tau_f*wc3D; VS += vs3D + tau_f*ws3D; VT += vt3D + tau_f*wt3D
        if order == 'NNLO':
            return VC, VS, VT, VLS, z0
        if theory == 'dless':
            vc4, wc4, vs4, ws4, vt4, wt4, vls4, wls4 = V_2PE_N3LO_fb_rel(q, pars, RS_LECS['N3LO_dl'])
            vcL, wcL, vsL, wsL, vtL, wtL = eval_2loop_from_spec(q, spec_dl)
        else:
            vc4, wc4, vs4, ws4, vt4, wt4, vls4, wls4 = V_2PE_N3LO_fb_rel(q, pars, RS_LECS['N3LO_df'])
            vcL, wcL, vsL, wsL, vtL, wtL = eval_2loop_from_spec(q, spec_dl if use_dless_2loop_diag else spec_df)
        VC += (vc4+vcL) + tau_f*(wc4+wcL); VS += (vs4+vsL) + tau_f*(ws4+wsL)
        VT += (vt4+vtL) + tau_f*(wt4+wtL); VLS += vls4 + tau_f*wls4
        return VC, VS, VT, VLS, z0
    return op

def eval_uncoupled_phases(V_all, e_indices):
    out = np.zeros(len(e_indices))
    for k, ie in enumerate(e_indices):
        idx = np.append(np.arange(N_OFF), N_OFF + ie)
        out[k], _ = solve_K_uncoupled(P_ON_LIST[ie], P_OFF, W_OFF, V_all[np.ix_(idx, idx)], MN_G)
    return out

def eval_coupled_phases(V11, V12, V21, V22, e_indices, J=1):
    d1, d2, ep = np.zeros(len(e_indices)), np.zeros(len(e_indices)), np.zeros(len(e_indices))
    for k, ie in enumerate(e_indices):
        idx = np.append(np.arange(N_OFF), N_OFF + ie)
        a, b, e, _ = solve_K_coupled(P_ON_LIST[ie], P_OFF, W_OFF,
                                     V11[np.ix_(idx, idx)], V12[np.ix_(idx, idx)],
                                     V21[np.ix_(idx, idx)], V22[np.ix_(idx, idx)], MN_G)
        if J == 1 and a < 0.0 and ELAB_GRID[ie] <= 30.0:
            a += 180.0; e = -e
        d1[k], d2[k], ep[k] = a, b, e
    return d1, d2, ep

def weinberg_stats_1S0(V_off):
    wp2 = W_OFF * (P_OFF**2); g0_0 = -MN_G / (P_OFF**2 + 1e-12)
    eigs = np.linalg.eigvals(g0_0[:, None] * V_off * wp2[None, :]).real
    return int(np.sum(eigs >= 1.0)), float(np.max(eigs)), float(np.min(eigs))

def weinberg_stats_3SD1(v11, v12, v21, v22):
    wp2 = W_OFF * (P_OFF**2); wp2_2 = np.concatenate([wp2, wp2])
    g0_0 = -MN_G / (P_OFF**2 + 1e-12); g0_2 = np.concatenate([g0_0, g0_0])
    eigs = np.linalg.eigvals(g0_2[:, None] * np.block([[v11, v12], [v21, v22]]) * wp2_2[None, :]).real
    return int(np.sum(eigs >= 1.0)), float(np.max(eigs)), float(np.min(eigs))

def fit_all_channels(theory, order, Lam, Lam_t=0.700, n_exp=2.0, basis='rke18',
                     multi_start=False, use_dless_2loop_diag=False, old_max_nfev=None):
    """
    Fit all NN partial waves with guaranteed convergence (assert status > 0 for every channel).
    basis:
      - 'rke18'     : RKE18 canonical minimal 21-contact N3LO basis (1711.08821 Eq. 2.12,
                      D_off = 0 -> D*p'^2*p^2 in 1S0, 3S1, 3S1-3D1; zero ridge, max_nfev=2000).
      - 'rke18_alt' : RKE18 alternative minimal 21-contact basis (1711.08821 Sec. 7,
                      (p'^2+p^2)^2 in S, p^2(p'^2+p^2) in SD; zero ridge, max_nfev=2000).
      - 'old_8param': Old redundant 24-contact basis from issue #11803 (for diagnostic only).
    """
    op = make_long_range_op(theory, order, Lam_t=Lam_t, use_dless_2loop_diag=use_dless_2loop_diag)
    pref = MINREL_ALL * reg_mat(P_ALL, Lam, n_exp=n_exp)
    ch = {}
    for (J, I) in [(0,1), (1,0), (1,1), (2,1), (2,0), (3,0), (3,1), (4,1)]:
        pw = partial_wave_project_grid(P_ALL, J, I, op)
        ch[(J, I)] = {k: pref * pw[k] for k in pw}

    pp = P_ALL[:, None]; p = P_ALL[None, :]
    ct_mats = {
        'p0': pref, 'p2s': pref*(pp**2 + p**2), 'p1p1': pref*(pp*p),
        'p2_r': pref*(p**2), 'p2_l': pref*(pp**2), 'p4s': pref*(pp**4 + p**4),
        'p2p2': pref*(pp**2 * p**2), 'p3p1': pref*(pp**3 * p + pp * p**3),
        'p4_r': pref*(p**4), 'p4_l': pref*(pp**4), 'p1p3': pref*(pp * p**3), 'p3p1_l': pref*(pp**3 * p),
        'p2p2_altS': pref*((pp**2 + p**2)**2),
        'p2p2_alt12': pref*(p**2 * (pp**2 + p**2)),
        'p2p2_alt21': pref*(pp**2 * (pp**2 + p**2)),
    }
    fit_idx = [0,1,2,3] if order == 'LO' else ([0,1,2,3,4,5] if order == 'NLO' else ([0,1,2,3,4,5,6] if order == 'NNLO' else [0,1,2,3,4,5,6,7]))
    all_idx = list(range(len(ELAB_GRID)))
    sig_E = np.array([0.05, 0.08, 0.10, 0.15, 0.20, 0.30, 0.45, 0.60, 0.80])
    lecs = {}
    diag = {'basis': basis, 'statuses': {}, 'nfevs': {}, 'multi_start': {}}

    # 1) ^1S_0 (physical zero-bound-state branch via exact threshold bracketing)
    V0 = ch[(0,1)]['S0']
    def inv_a_1S0(Vm):
        idx0 = np.append(np.arange(N_OFF), N_OFF)
        _, K0 = solve_K_uncoupled(P_ON_LIST[0], P_OFF, W_OFF, Vm[np.ix_(idx0, idx0)], MN_G)
        return -1.0 / (0.5 * np.pi * MN_G * P_ON_LIST[0] * K0)
    cot_1MeV_emp = 1.0 / np.tan(np.radians(EMP_PH['1S0'][0]))

    def find_ct_1S0_exact(V_base):
        wp2 = W_OFF * (P_OFF**2); g0_0 = -MN_G / (P_OFF**2 + 1e-12)
        def meig0(ct):
            Vm = V_base[:N_OFF, :N_OFF] + ct * ct_mats['p0'][:N_OFF, :N_OFF]
            return np.max(np.linalg.eigvals(g0_0[:, None] * Vm * wp2[None, :]).real) - 1.0
        b_c = 5.0e4
        while meig0(b_c) > 0.0 and b_c < 1e7: b_c *= 3.0
        if meig0(b_c) > 0.0: return None
        a_c = -1.5e4
        while meig0(a_c) < 0.0 and a_c > -5e5: a_c -= 2.5e4
        if meig0(a_c) < 0.0: return None
        ct_crit = brentq(meig0, a_c, b_c, xtol=1e-10)
        def f_cot(ct): return inv_a_1S0(V_base + ct*ct_mats['p0']) - cot_1MeV_emp
        lo, hi = ct_crit + 1e-2, ct_crit + 500.0
        while f_cot(hi) < 0 and hi < ct_crit + 1e5: hi += 1500.0
        if f_cot(lo) * f_cot(hi) > 0: return None
        return brentq(f_cot, lo, hi, xtol=1e-11)

    if order == 'LO':
        lecs['Ct_1S0'] = find_ct_1S0_exact(V0)
        V_1S0 = V0 + lecs['Ct_1S0']*ct_mats['p0']
        diag['statuses']['1S0'] = 1; diag['nfevs']['1S0'] = 1
    elif order in ('NLO', 'NNLO'):
        def res_1s0_c(x):
            ct_val = find_ct_1S0_exact(V0 + x[0]*ct_mats['p2s'])
            if ct_val is None: return np.full(len(fit_idx), 1e4)
            return (eval_uncoupled_phases(V0 + ct_val*ct_mats['p0'] + x[0]*ct_mats['p2s'], fit_idx) - EMP_PH['1S0'][fit_idx]) / sig_E[fit_idx]
        c_best = min([1.0e4, 2.2e4, 4.0e4, 6.5e4, 9.5e4], key=lambda cv: float(np.sum(res_1s0_c([cv])**2)))
        res = least_squares(res_1s0_c, [c_best], bounds=([0.0], [2.5e5]), x_scale='jac', xtol=1e-11, ftol=1e-11, gtol=1e-11, max_nfev=1000)
        assert res.status > 0, f"1S0 {theory} {order} {Lam} failed to converge: status={res.status}"
        c1s = res.x[0]; ct1s = find_ct_1S0_exact(V0 + c1s*ct_mats['p2s'])
        lecs['Ct_1S0'], lecs['C_1S0'] = ct1s, c1s
        V_1S0 = V0 + ct1s*ct_mats['p0'] + c1s*ct_mats['p2s']
        diag['statuses']['1S0'] = int(res.status); diag['nfevs']['1S0'] = int(res.nfev)
    else:
        def res_1s0_c1(x):
            ct_val = find_ct_1S0_exact(V0 + x[0]*ct_mats['p2s'])
            if ct_val is None: return np.full(len(fit_idx), 1e4)
            return (eval_uncoupled_phases(V0 + ct_val*ct_mats['p0'] + x[0]*ct_mats['p2s'], fit_idx) - EMP_PH['1S0'][fit_idx]) / sig_E[fit_idx]
        c_best = min([1.0e4, 2.2e4, 4.0e4, 6.5e4, 9.5e4], key=lambda cv: float(np.sum(res_1s0_c1([cv])**2)))
        r2 = least_squares(res_1s0_c1, [c_best], bounds=([0.0], [2.5e5]), x_scale='jac', xtol=1e-8, ftol=1e-8)
        c_init = r2.x[0]; ct_init = find_ct_1S0_exact(V0 + c_init*ct_mats['p2s'])
        if basis in ('rke18', 'rke18_alt'):
            m_dS = ct_mats['p2p2'] if basis == 'rke18' else ct_mats['p2p2_altS']
            def res_1s0_min(x):
                c1, d1 = x
                ct = find_ct_1S0_exact(V0 + c1*ct_mats['p2s'] + d1*m_dS)
                if ct is None: return np.full(len(fit_idx), 1e4)
                return (eval_uncoupled_phases(V0 + ct*ct_mats['p0'] + c1*ct_mats['p2s'] + d1*m_dS, fit_idx) - EMP_PH['1S0'][fit_idx]) / sig_E[fit_idx]
            cand_1s = [[c_init, 0.0], [max(2e3, c_init*0.8), 1.5e4], [c_init*1.2, -1.5e4],
                       [max(2e3, c_init*0.7), 3.0e4], [c_init*1.3, -3.0e4], [c_init*0.9, -1.0e4], [c_init*1.1, 1.0e4]]
            starts_1s = [[c_init, 0.0]]
            if multi_start:
                for s in cand_1s[1:]:
                    if find_ct_1S0_exact(V0 + s[0]*ct_mats['p2s'] + s[1]*m_dS) is not None:
                        starts_1s.append(s)
                    if len(starts_1s) == 5: break
            sols_1s = [least_squares(res_1s0_min, s, bounds=([0.0, -3e5], [2.5e5, 3e5]),
                                     x_scale='jac', xtol=1e-11, ftol=1e-11, gtol=1e-11, max_nfev=1000) for s in starts_1s]
            best_1s = min(sols_1s, key=lambda r: r.cost)
            assert best_1s.status > 0, f"1S0 {theory} N3LO {Lam} failed: status={best_1s.status}"
            c1s, d1s = best_1s.x; ct1s = find_ct_1S0_exact(V0 + c1s*ct_mats['p2s'] + d1s*m_dS)
            if basis == 'rke18':
                lecs['Ct_1S0'], lecs['C_1S0'], lecs['Dh_1S0'], lecs['D_1S0'] = ct1s, c1s, 0.0, d1s
            else:
                lecs['Ct_1S0'], lecs['C_1S0'], lecs['Dh_1S0'], lecs['D_1S0'] = ct1s, c1s, d1s, 2.0*d1s
            V_1S0 = V0 + ct1s*ct_mats['p0'] + c1s*ct_mats['p2s'] + d1s*m_dS
            diag['statuses']['1S0'] = int(best_1s.status); diag['nfevs']['1S0'] = int(best_1s.nfev)
            if multi_start:
                rels = [np.linalg.norm(r.x - best_1s.x)/max(1.0, np.linalg.norm(best_1s.x)) for r in sols_1s]
                ok_rels = [rl for r, rl in zip(sols_1s, rels) if r.status > 0 and abs(r.cost - best_1s.cost) < 1e-3 and rl < 5e-4]
                sec_costs = [float(r.cost) for r, rl in zip(sols_1s, rels) if not (r.status > 0 and abs(r.cost - best_1s.cost) < 1e-3 and rl < 5e-4)]
                diag['multi_start']['1S0'] = dict(n_ok=len(ok_rels), n_tot=len(sols_1s), max_rel=float(max(ok_rels)),
                                                  cost=float(best_1s.cost), min_sec_cost=(min(sec_costs) if sec_costs else None))
        else:
            def res_1s0_4(x):
                ct, c1, dh, d1 = x
                Vm = V0 + ct*ct_mats['p0'] + c1*ct_mats['p2s'] + dh*ct_mats['p4s'] + d1*ct_mats['p2p2']
                return np.concatenate([(eval_uncoupled_phases(Vm, fit_idx) - EMP_PH['1S0'][fit_idx])/sig_E[fit_idx],
                                       [(inv_a_1S0(Vm) - cot_1MeV_emp)*50.0], 1e-4*np.array([dh, d1])/1e5])
            res = least_squares(res_1s0_4, [ct_init, c_init, 0.0, 0.0], x_scale='jac', xtol=1e-9, ftol=1e-9,
                                max_nfev=(old_max_nfev if old_max_nfev else 2000))
            lecs['Ct_1S0'], lecs['C_1S0'], lecs['Dh_1S0'], lecs['D_1S0'] = res.x
            V_1S0 = V0 + lecs['Ct_1S0']*ct_mats['p0'] + lecs['C_1S0']*ct_mats['p2s'] + lecs['Dh_1S0']*ct_mats['p4s'] + lecs['D_1S0']*ct_mats['p2p2']
            diag['statuses']['1S0'] = int(res.status); diag['nfevs']['1S0'] = int(res.nfev)

    nb1s, _, mine1s = weinberg_stats_1S0(V_1S0[:N_OFF, :N_OFF])
    diag['nb_1S0'] = nb1s; diag['weinberg_min_1S0'] = mine1s
    if basis != 'old_8param':
        assert nb1s == 0, f"Spurious bound state in 1S0 for {theory} {order} {Lam}!"

    # 2) ^3S_1 - ^3D_1 + exact B_d = 2.224575 MeV
    V11_0, V12_0, V21_0, V22_0 = ch[(1,0)]['11'], ch[(1,0)]['12'], ch[(1,0)]['21'], ch[(1,0)]['22']
    B_d_exp = 2.224575
    def solve_Bd_fast(v11, v12, v21, v22):
        g0 = -MN_G / (MN_G*(B_d_exp/1000.0) + P_OFF**2)
        g0_2 = np.concatenate([g0, g0]); wp2 = W_OFF * (P_OFF**2); wp2_2 = np.concatenate([wp2, wp2])
        return np.max(np.linalg.eigvals(g0_2[:, None]*np.block([[v11, v12], [v21, v22]])*wp2_2[None, :]).real) - 1.0
    p0_o, p2s_o = ct_mats['p0'][:N_OFF,:N_OFF], ct_mats['p2s'][:N_OFF,:N_OFF]
    p2r_o, p2l_o = ct_mats['p2_r'][:N_OFF,:N_OFF], ct_mats['p2_l'][:N_OFF,:N_OFF]
    p4s_o, p2p2_o = ct_mats['p4s'][:N_OFF,:N_OFF], ct_mats['p2p2'][:N_OFF,:N_OFF]
    p4r_o, p4l_o = ct_mats['p4_r'][:N_OFF,:N_OFF], ct_mats['p4_l'][:N_OFF,:N_OFF]

    def bracket_root(fn, x0, step=50.0):
        if abs(fn(x0)) < 1e-13: return x0
        s = step; a, b = x0 - s, x0 + s
        while fn(a)*fn(b) > 0 and s < 1e6: s *= 2.0; a, b = x0 - s, x0 + s
        return brentq(fn, a, b, xtol=1e-12)

    if order == 'LO':
        ct_lo = bracket_root(lambda ct: solve_Bd_fast(V11_0[:N_OFF,:N_OFF]+ct*p0_o, V12_0[:N_OFF,:N_OFF], V21_0[:N_OFF,:N_OFF], V22_0[:N_OFF,:N_OFF]), -2500.0, 500.0)
        lecs['Ct_3S1'] = ct_lo
        V11, V12, V21, V22 = V11_0 + ct_lo*ct_mats['p0'], V12_0, V21_0, V22_0
        diag['statuses']['3SD1'] = 1; diag['nfevs']['3SD1'] = 1
    elif order in ('NLO', 'NNLO'):
        def resid_3SD1_3(x):
            ct, c1, csd = x
            v11 = V11_0 + ct*ct_mats['p0'] + c1*ct_mats['p2s']
            v12, v21 = V12_0 + csd*ct_mats['p2_r'], V21_0 + csd*ct_mats['p2_l']
            d1, d2, ep = eval_coupled_phases(v11, v12, v21, V22_0, fit_idx, J=1)
            r_bd = solve_Bd_fast(v11[:N_OFF,:N_OFF], v12[:N_OFF,:N_OFF], v21[:N_OFF,:N_OFF], V22_0[:N_OFF,:N_OFF]) * 5000.0
            return np.concatenate([(d1-EMP_PH['3S1'][fit_idx])/sig_E[fit_idx], (d2-EMP_PH['3D1'][fit_idx])/(1.5*sig_E[fit_idx]),
                                   (ep-EMP_PH['eps1'][fit_idx])/(0.5*sig_E[fit_idx]), [r_bd]])
        res = least_squares(resid_3SD1_3, [-2400.0, 0.9e4, 0.4e4], x_scale='jac', xtol=1e-11, ftol=1e-11, gtol=1e-11, max_nfev=1500)
        assert res.status > 0, f"3SD1 {theory} {order} {Lam} failed: status={res.status}"
        ct, c1, csd = res.x
        ct = bracket_root(lambda x0: solve_Bd_fast(V11_0[:N_OFF,:N_OFF]+x0*p0_o+c1*p2s_o, V12_0[:N_OFF,:N_OFF]+csd*p2r_o,
                                                   V21_0[:N_OFF,:N_OFF]+csd*p2l_o, V22_0[:N_OFF,:N_OFF]), ct)
        lecs['Ct_3S1'], lecs['C_3S1'], lecs['C_3SD1'] = ct, c1, csd
        V11, V12, V21, V22 = V11_0+ct*ct_mats['p0']+c1*ct_mats['p2s'], V12_0+csd*ct_mats['p2_r'], V21_0+csd*ct_mats['p2_l'], V22_0
        diag['statuses']['3SD1'] = int(res.status); diag['nfevs']['3SD1'] = int(res.nfev)
    else:
        def resid_init(x):
            ct, c1, csd = x
            v11 = V11_0 + ct*ct_mats['p0'] + c1*ct_mats['p2s']
            v12, v21 = V12_0 + csd*ct_mats['p2_r'], V21_0 + csd*ct_mats['p2_l']
            d1, d2, ep = eval_coupled_phases(v11, v12, v21, V22_0, fit_idx, J=1)
            r_bd = solve_Bd_fast(v11[:N_OFF,:N_OFF], v12[:N_OFF,:N_OFF], v21[:N_OFF,:N_OFF], V22_0[:N_OFF,:N_OFF]) * 5000.0
            return np.concatenate([(d1-EMP_PH['3S1'][fit_idx])/sig_E[fit_idx], (d2-EMP_PH['3D1'][fit_idx])/sig_E[fit_idx],
                                   (ep-EMP_PH['eps1'][fit_idx])/(0.5*sig_E[fit_idx]), [r_bd]])
        c1_best = min([0.8e4, 2.0e4, 4.0e4], key=lambda c1v: float(np.sum(resid_init([-2400.0, c1v, 0.4e4])**2)))
        r3 = least_squares(resid_init, [-2400.0, c1_best, 0.4e4], x_scale='jac', xtol=1e-8, ftol=1e-8)
        ct0, c10, csd0 = r3.x

        if basis in ('rke18', 'rke18_alt'):
            if basis == 'rke18':
                m_dS, m_d12, m_d21 = ct_mats['p2p2'], ct_mats['p2p2'], ct_mats['p2p2']
            else:
                m_dS, m_d12, m_d21 = ct_mats['p2p2_altS'], ct_mats['p2p2_alt12'], ct_mats['p2p2_alt21']
            m_dS_o, m_d12_o, m_d21_o = m_dS[:N_OFF,:N_OFF], m_d12[:N_OFF,:N_OFF], m_d21[:N_OFF,:N_OFF]

            def resid_6(x):
                ct, c1, csd, d1, dsd, d3d1 = x
                v11 = V11_0 + ct*ct_mats['p0'] + c1*ct_mats['p2s'] + d1*m_dS
                v12 = V12_0 + csd*ct_mats['p2_r'] + dsd*m_d12
                v21 = V21_0 + csd*ct_mats['p2_l'] + dsd*m_d21
                v22 = V22_0 + d3d1*ct_mats['p2p2']
                d_s, d_d, ep = eval_coupled_phases(v11, v12, v21, v22, fit_idx, J=1)
                r_bd = solve_Bd_fast(v11[:N_OFF,:N_OFF], v12[:N_OFF,:N_OFF], v21[:N_OFF,:N_OFF], v22[:N_OFF,:N_OFF]) * 1e4
                return np.concatenate([(d_s-EMP_PH['3S1'][fit_idx])/sig_E[fit_idx], (d_d-EMP_PH['3D1'][fit_idx])/sig_E[fit_idx],
                                       (ep-EMP_PH['eps1'][fit_idx])/(0.3*sig_E[fit_idx]), [r_bd]])
            starts_3s = [[ct0, c10, csd0, 0.0, 0.0, 0.0]]
            if multi_start:
                starts_3s += [
                    [ct0*0.85, c10*1.15, csd0*0.85, +1.5e4, +0.5e4, +0.5e4],
                    [ct0*1.15, c10*0.85, csd0*1.15, -1.5e4, -0.5e4, -0.5e4],
                    [ct0*0.90, c10*0.75, csd0*1.25, +2.5e4, -1.0e4, +1.5e4],
                    [ct0*1.10, c10*1.25, csd0*0.75, +0.5e4, +1.0e4, -0.3e4],
                ]
            sols_3s = [least_squares(resid_6, s, x_scale='jac', xtol=1e-11, ftol=1e-11, gtol=1e-11, max_nfev=2000) for s in starts_3s]
            # Pick lowest-cost converged physical solution (nb == 1):
            phys_sols = []
            for r in sols_3s:
                ct, c1, csd, d1, dsd, d3d1 = r.x
                nb, _, _ = weinberg_stats_3SD1(V11_0[:N_OFF,:N_OFF]+ct*p0_o+c1*p2s_o+d1*m_dS_o,
                                               V12_0[:N_OFF,:N_OFF]+csd*p2r_o+dsd*m_d12_o,
                                               V21_0[:N_OFF,:N_OFF]+csd*p2l_o+dsd*m_d21_o,
                                               V22_0[:N_OFF,:N_OFF]+d3d1*p2p2_o)
                if r.status > 0 and nb == 1:
                    phys_sols.append(r)
            assert len(phys_sols) >= 1, f"No converged physical 3SD1 minimum for {theory} N3LO {Lam}!"
            best_3s = min(phys_sols, key=lambda r: r.cost)
            ct, c1, csd, d1, dsd, d3d1 = best_3s.x
            ct = bracket_root(lambda x0: solve_Bd_fast(V11_0[:N_OFF,:N_OFF]+x0*p0_o+c1*p2s_o+d1*m_dS_o,
                                                       V12_0[:N_OFF,:N_OFF]+csd*p2r_o+dsd*m_d12_o,
                                                       V21_0[:N_OFF,:N_OFF]+csd*p2l_o+dsd*m_d21_o,
                                                       V22_0[:N_OFF,:N_OFF]+d3d1*p2p2_o), ct)
            if basis == 'rke18':
                for k, v in zip(['Ct_3S1','C_3S1','C_3SD1','Dh_3S1','D_3S1','Dh_3SD1','D_3SD1','D_3D1'],
                                [ct, c1, csd, 0.0, d1, 0.0, dsd, d3d1]): lecs[k] = v
            else:
                for k, v in zip(['Ct_3S1','C_3S1','C_3SD1','Dh_3S1','D_3S1','Dh_3SD1','D_3SD1','D_3D1'],
                                [ct, c1, csd, d1, 2.0*d1, dsd, dsd, d3d1]): lecs[k] = v
            V11 = V11_0 + ct*ct_mats['p0'] + c1*ct_mats['p2s'] + d1*m_dS
            V12 = V12_0 + csd*ct_mats['p2_r'] + dsd*m_d12
            V21 = V21_0 + csd*ct_mats['p2_l'] + dsd*m_d21
            V22 = V22_0 + d3d1*ct_mats['p2p2']
            diag['statuses']['3SD1'] = int(best_3s.status); diag['nfevs']['3SD1'] = int(best_3s.nfev)
            diag['grad_3SD1'] = float(best_3s.optimality); diag['cost_3SD1'] = float(best_3s.cost)
            if multi_start:
                rels = [np.linalg.norm(r.x - best_3s.x)/max(1.0, np.linalg.norm(best_3s.x)) for r in sols_3s]
                ok_rels = [rl for r, rl in zip(sols_3s, rels) if r.status > 0 and abs(r.cost - best_3s.cost) < 1e-3 and rl < 5e-4]
                sec_costs = [float(r.cost) for r, rl in zip(sols_3s, rels) if not (r.status > 0 and abs(r.cost - best_3s.cost) < 1e-3 and rl < 5e-4)]
                diag['multi_start']['3SD1'] = dict(n_ok=len(ok_rels), n_tot=len(sols_3s), max_rel=float(max(ok_rels)),
                                                   cost=float(best_3s.cost), grad=float(best_3s.optimality),
                                                   min_sec_cost=(min(sec_costs) if sec_costs else None))
        else:
            def resid_8(x):
                ct, c1, csd, dh1, d1c, dhsd, dsd, d3d1 = x
                v11 = V11_0 + ct*ct_mats['p0'] + c1*ct_mats['p2s'] + dh1*ct_mats['p4s'] + d1c*ct_mats['p2p2']
                v12 = V12_0 + csd*ct_mats['p2_r'] + dhsd*ct_mats['p4_r'] + dsd*ct_mats['p2p2']
                v21 = V21_0 + csd*ct_mats['p2_l'] + dhsd*ct_mats['p4_l'] + dsd*ct_mats['p2p2']
                v22 = V22_0 + d3d1*ct_mats['p2p2']
                d1, d2, ep = eval_coupled_phases(v11, v12, v21, v22, fit_idx, J=1)
                r_bd = solve_Bd_fast(v11[:N_OFF,:N_OFF], v12[:N_OFF,:N_OFF], v21[:N_OFF,:N_OFF], v22[:N_OFF,:N_OFF]) * 1e4
                ridge = 1e-2 * np.array([dh1, d1c, dhsd, dsd, d3d1]) / 1e5
                return np.concatenate([(d1-EMP_PH['3S1'][fit_idx])/sig_E[fit_idx], (d2-EMP_PH['3D1'][fit_idx])/sig_E[fit_idx],
                                       (ep-EMP_PH['eps1'][fit_idx])/(0.3*sig_E[fit_idx]), [r_bd], ridge])
            res = least_squares(resid_8, [ct0, c10, csd0, 0, 0, 0, 0, 0],
                                bounds=([-5e4,-5e4,-5e4,-1.5e5,-1.5e5,-1.5e5,-1.5e5,-1.5e5],
                                        [ 5e4, 1.5e5, 5e4, 1.5e5, 1.5e5, 1.5e5, 1.5e5, 1.5e5]),
                                x_scale='jac', xtol=1e-9, ftol=1e-9, max_nfev=(old_max_nfev if old_max_nfev else 160))
            ct, c1, csd, dh1, d1c, dhsd, dsd, d3d1 = res.x
            ct = bracket_root(lambda x0: solve_Bd_fast(V11_0[:N_OFF,:N_OFF]+x0*p0_o+c1*p2s_o+dh1*p4s_o+d1c*p2p2_o,
                                                       V12_0[:N_OFF,:N_OFF]+csd*p2r_o+dhsd*p4r_o+dsd*p2p2_o,
                                                       V21_0[:N_OFF,:N_OFF]+csd*p2l_o+dhsd*p4l_o+dsd*p2p2_o,
                                                       V22_0[:N_OFF,:N_OFF]+d3d1*p2p2_o), ct)
            for k, v in zip(['Ct_3S1','C_3S1','C_3SD1','Dh_3S1','D_3S1','Dh_3SD1','D_3SD1','D_3D1'],
                            [ct, c1, csd, dh1, d1c, dhsd, dsd, d3d1]): lecs[k] = v
            V11 = V11_0 + ct*ct_mats['p0'] + c1*ct_mats['p2s'] + dh1*ct_mats['p4s'] + d1c*ct_mats['p2p2']
            V12 = V12_0 + csd*ct_mats['p2_r'] + dhsd*ct_mats['p4_r'] + dsd*ct_mats['p2p2']
            V21 = V21_0 + csd*ct_mats['p2_l'] + dhsd*ct_mats['p4_l'] + dsd*ct_mats['p2p2']
            V22 = V22_0 + d3d1*ct_mats['p2p2']
            diag['statuses']['3SD1'] = int(res.status); diag['nfevs']['3SD1'] = int(res.nfev)

    nb3s, _, mine3s = weinberg_stats_3SD1(V11[:N_OFF,:N_OFF], V12[:N_OFF,:N_OFF], V21[:N_OFF,:N_OFF], V22[:N_OFF,:N_OFF])
    diag['nb_3SD1'] = nb3s; diag['weinberg_min_3SD1'] = mine3s
    if basis != 'old_8param':
        assert nb3s == 1, f"Expected 1 bound state (deuteron) in 3SD1 for {theory} {order} {Lam}, got {nb3s}!"

    deu = solve_deuteron(P_OFF, W_OFF, V11[:N_OFF,:N_OFF], V12[:N_OFF,:N_OFF], V21[:N_OFF,:N_OFF], V22[:N_OFF,:N_OFF], MN_G)
    pw_final = {'1S0': eval_uncoupled_phases(V_1S0, all_idx)}
    pw_final['3S1'], pw_final['3D1'], pw_final['eps1'] = eval_coupled_phases(V11, V12, V21, V22, all_idx, J=1)

    # 3) Uncoupled P-waves
    for nm, key_ji, subk in [('1P1', (1,0), 'S0'), ('3P0', (0,1), '22'), ('3P1', (1,1), 'S1')]:
        Vb = ch[key_ji][subk]
        if order == 'LO':
            Vf = Vb; diag['statuses'][nm] = 1; diag['nfevs'][nm] = 0
        elif order in ('NLO', 'NNLO'):
            def r_p1(x): return (eval_uncoupled_phases(Vb + x[0]*ct_mats['p1p1'], fit_idx) - EMP_PH[nm][fit_idx])/sig_E[fit_idx]
            c0 = min([-2e4, -1e4, 0.0, 1e4, 2e4], key=lambda cv: float(np.sum(r_p1([cv])**2)))
            r = least_squares(r_p1, [c0], bounds=(-8e4, 8e4), x_scale='jac', xtol=1e-11, ftol=1e-11, gtol=1e-11, max_nfev=1000)
            assert r.status > 0
            lecs[f'C_{nm}'] = r.x[0]; Vf = Vb + r.x[0]*ct_mats['p1p1']
            diag['statuses'][nm] = int(r.status); diag['nfevs'][nm] = int(r.nfev)
        else:
            def r_p2(x): return (eval_uncoupled_phases(Vb + x[0]*ct_mats['p1p1'] + x[1]*ct_mats['p3p1'], fit_idx) - EMP_PH[nm][fit_idx])/sig_E[fit_idx]
            best_pair = min([(cv, dv) for cv in [-1.5e4, 0.0, 1.5e4] for dv in [-4e4, 0.0, 4e4]], key=lambda cd: float(np.sum(r_p2(cd)**2)))
            r = least_squares(r_p2, list(best_pair), bounds=([-8e4, -2e5], [8e4, 2e5]), x_scale='jac', xtol=1e-11, ftol=1e-11, gtol=1e-11, max_nfev=1500)
            assert r.status > 0
            lecs[f'C_{nm}'], lecs[f'D_{nm}'] = r.x; Vf = Vb + r.x[0]*ct_mats['p1p1'] + r.x[1]*ct_mats['p3p1']
            diag['statuses'][nm] = int(r.status); diag['nfevs'][nm] = int(r.nfev)
        pw_final[nm] = eval_uncoupled_phases(Vf, all_idx)

    # 4) Coupled ^3P_2 - ^3F_2 (with multi-start stability check at N3LO)
    Vb11, Vb12, Vb21, Vb22 = ch[(2,1)]['11'], ch[(2,1)]['12'], ch[(2,1)]['21'], ch[(2,1)]['22']
    if order == 'LO':
        V2_11, V2_12, V2_21, V2_22 = Vb11, Vb12, Vb21, Vb22
        diag['statuses']['3PF2'] = 1; diag['nfevs']['3PF2'] = 0
    elif order in ('NLO', 'NNLO'):
        def r_3p2(x): return (eval_coupled_phases(Vb11 + x[0]*ct_mats['p1p1'], Vb12, Vb21, Vb22, fit_idx, J=2)[0] - EMP_PH['3P2'][fit_idx])/sig_E[fit_idx]
        c0 = min([-1.5e4, -0.8e4, -0.3e4, 0.0, 0.5e4], key=lambda cv: float(np.sum(r_3p2([cv])**2)))
        r = least_squares(r_3p2, [c0], bounds=(-5e4, 5e4), x_scale='jac', xtol=1e-11, ftol=1e-11, gtol=1e-11, max_nfev=1000)
        assert r.status > 0
        lecs['C_3P2'] = r.x[0]; V2_11, V2_12, V2_21, V2_22 = Vb11 + r.x[0]*ct_mats['p1p1'], Vb12, Vb21, Vb22
        diag['statuses']['3PF2'] = int(r.status); diag['nfevs']['3PF2'] = int(r.nfev)
    else:
        def r_3p2_1(x): return (eval_coupled_phases(Vb11 + x[0]*ct_mats['p1p1'], Vb12, Vb21, Vb22, fit_idx, J=2)[0] - EMP_PH['3P2'][fit_idx])/sig_E[fit_idx]
        c0 = min([-1.5e4, -0.8e4, -0.3e4, 0.0, 0.5e4], key=lambda cv: float(np.sum(r_3p2_1([cv])**2)))
        r1 = least_squares(r_3p2_1, [c0], bounds=(-5e4, 5e4), x_scale='jac', xtol=1e-8, ftol=1e-8)
        def r_3p2_3(x):
            d1, d2, ep = eval_coupled_phases(Vb11+x[0]*ct_mats['p1p1']+x[1]*ct_mats['p3p1'], Vb12+x[2]*ct_mats['p1p3'], Vb21+x[2]*ct_mats['p3p1_l'], Vb22, fit_idx, J=2)
            return np.concatenate([(d1-EMP_PH['3P2'][fit_idx])/sig_E[fit_idx], (ep-EMP_PH['eps2'][fit_idx])/(0.5*sig_E[fit_idx]), (d2-EMP_PH['3F2'][fit_idx])/(0.5*sig_E[fit_idx])])
        starts_p2 = [[r1.x[0], 0.0, 0.0]]
        if multi_start:
            starts_p2 += [[r1.x[0]*0.8, 3e4, 1e4], [r1.x[0]*1.2, -2e4, -1e4], [r1.x[0]-2e3, 6e4, -1.5e4], [r1.x[0]+2e3, 1e4, 1.5e4]]
        sols_p2 = [least_squares(r_3p2_3, s, bounds=([-5e4,-1e5,-5e4], [5e4,2.5e5,5e4]),
                                 x_scale='jac', xtol=1e-11, ftol=1e-11, gtol=1e-11, max_nfev=1500) for s in starts_p2]
        best_p2 = min(sols_p2, key=lambda r: r.cost)
        assert best_p2.status > 0
        lecs['C_3P2'], lecs['D_3P2'], lecs['D_3PF2'] = best_p2.x
        V2_11 = Vb11+best_p2.x[0]*ct_mats['p1p1']+best_p2.x[1]*ct_mats['p3p1']
        V2_12 = Vb12+best_p2.x[2]*ct_mats['p1p3']; V2_21 = Vb21+best_p2.x[2]*ct_mats['p3p1_l']; V2_22 = Vb22
        diag['statuses']['3PF2'] = int(best_p2.status); diag['nfevs']['3PF2'] = int(best_p2.nfev)
        if multi_start:
            rels = [np.linalg.norm(r.x - best_p2.x)/max(1.0, np.linalg.norm(best_p2.x)) for r in sols_p2]
            ok_rels = [rl for r, rl in zip(sols_p2, rels) if r.status > 0 and abs(r.cost - best_p2.cost) < 1e-3 and rl < 5e-4]
            sec_costs = [float(r.cost) for r, rl in zip(sols_p2, rels) if not (r.status > 0 and abs(r.cost - best_p2.cost) < 1e-3 and rl < 5e-4)]
            diag['multi_start']['3PF2'] = dict(n_ok=len(ok_rels), n_tot=len(sols_p2), max_rel=float(max(ok_rels)),
                                               cost=float(best_p2.cost), min_sec_cost=(min(sec_costs) if sec_costs else None))
    pw_final['3P2'], pw_final['3F2'], pw_final['eps2'] = eval_coupled_phases(V2_11, V2_12, V2_21, V2_22, all_idx, J=2)

    # 5) D-waves & 6) F,G peripheral waves
    for nm, key_ji, subk in [('1D2', (2,1), 'S0'), ('3D2', (2,0), 'S1')]:
        Vb = ch[key_ji][subk]
        if order == 'N3LO':
            r = least_squares(lambda x: (eval_uncoupled_phases(Vb + x[0]*ct_mats['p2p2'], fit_idx) - EMP_PH[nm][fit_idx])/sig_E[fit_idx],
                              [0.0], xtol=1e-11, ftol=1e-11, gtol=1e-11, max_nfev=1000)
            assert r.status > 0
            lecs[f'D_{nm}'] = r.x[0]; Vf = Vb + r.x[0]*ct_mats['p2p2']
            diag['statuses'][nm] = int(r.status); diag['nfevs'][nm] = int(r.nfev)
        else:
            Vf = Vb; diag['statuses'][nm] = 1; diag['nfevs'][nm] = 0
        pw_final[nm] = eval_uncoupled_phases(Vf, all_idx)

    V3_11, V3_12, V3_21, V3_22 = ch[(3,0)]['11'], ch[(3,0)]['12'], ch[(3,0)]['21'], ch[(3,0)]['22']
    if order == 'N3LO':
        r = least_squares(lambda x: (eval_coupled_phases(V3_11+x[0]*ct_mats['p2p2'], V3_12, V3_21, V3_22, fit_idx, J=3)[0] - EMP_PH['3D3'][fit_idx])/sig_E[fit_idx],
                          [0.0], xtol=1e-11, ftol=1e-11, gtol=1e-11, max_nfev=1000)
        assert r.status > 0
        lecs['D_3D3'] = r.x[0]; V3_11 = V3_11 + r.x[0]*ct_mats['p2p2']
        diag['statuses']['3D3'] = int(r.status); diag['nfevs']['3D3'] = int(r.nfev)
    else:
        diag['statuses']['3D3'] = 1; diag['nfevs']['3D3'] = 0
    pw_final['3D3'], pw_final['3G3'], pw_final['eps3'] = eval_coupled_phases(V3_11, V3_12, V3_21, V3_22, all_idx, J=3)
    pw_final['1F3'] = eval_uncoupled_phases(ch[(3,0)]['S0'], all_idx)
    pw_final['3F3'] = eval_uncoupled_phases(ch[(3,1)]['S1'], all_idx)
    pw_final['3F4'], _, _ = eval_coupled_phases(ch[(4,1)]['11'], ch[(4,1)]['12'], ch[(4,1)]['21'], ch[(4,1)]['22'], all_idx, J=4)
    return lecs, deu, pw_final, diag

def _fit_worker(job):
    kind, key, kw = job
    return kind, key, fit_all_channels(**kw)

# ==============================================================================
# PART 3: VALIDATED 5-CHANNEL MOMENTUM-SPACE FADDEEV 3H SOLVER + 3NF INTEGRATOR
# ==============================================================================
CHANNELS_5 = [
    dict(name='1S0-S', l=0, s=0, j=0, t=1, lam=0, I2=1),
    dict(name='3S1-S', l=0, s=1, j=1, t=0, lam=0, I2=1),
    dict(name='3D1-S', l=2, s=1, j=1, t=0, lam=0, I2=1),
    dict(name='3S1-D', l=0, s=1, j=1, t=0, lam=2, I2=3),
    dict(name='3D1-D', l=2, s=1, j=1, t=0, lam=2, I2=3),
]

def _fact(n):
    res = 1.0
    for k in range(2, n + 1): res *= k
    return res

def cg(j1_2, m1_2, j2_2, m2_2, J_2, M_2):
    if m1_2 + m2_2 != M_2 or abs(m1_2) > j1_2 or abs(m2_2) > j2_2 or abs(M_2) > J_2: return 0.0
    if J_2 < abs(j1_2 - j2_2) or J_2 > j1_2 + j2_2 or (j1_2 + j2_2 - J_2) % 2 != 0: return 0.0
    a, b, c = (j1_2+j2_2-J_2)//2, (j1_2-j2_2+J_2)//2, (-j1_2+j2_2+J_2)//2
    d = (j1_2+j2_2+J_2)//2 + 1
    pref = np.sqrt((J_2+1.0)*_fact(a)*_fact(b)*_fact(c)/_fact(d)) * np.sqrt(
        _fact((j1_2+m1_2)//2)*_fact((j1_2-m1_2)//2)*_fact((j2_2+m2_2)//2)*_fact((j2_2-m2_2)//2)*_fact((J_2+M_2)//2)*_fact((J_2-M_2)//2)
    )
    kmin = max(0, (j2_2-J_2-m1_2)//2, (j1_2-J_2+m2_2)//2)
    kmax = min(a, (j1_2-m1_2)//2, (j2_2+m2_2)//2)
    s = 0.0
    for k in range(kmin, kmax + 1):
        den = (_fact(k)*_fact(a-k)*_fact((j1_2-m1_2)//2-k)*_fact((j2_2+m2_2)//2-k)
               *_fact((J_2-j2_2+m1_2)//2+k)*_fact((J_2-j1_2-m2_2)//2+k))
        s += ((-1)**k) / den
    return pref * s

def _build_3N_iso():
    P_cyc = np.zeros((8, 8))
    for i1 in range(2):
        for i2 in range(2):
            for i3 in range(2):
                P_cyc[4*i1+2*i2+i3, 4*i2+2*i3+i1] = 1.0
    iso_vec = {}
    for t in [0, 1]:
        v = np.zeros(8)
        for i1 in range(2):
            m1 = 1 - 2*i1
            for i2 in range(2):
                m2 = 1 - 2*i2
                for i3 in range(2):
                    m3 = 1 - 2*i3
                    if m2 + m3 + m1 != -1: continue
                    v[4*i1+2*i2+i3] = cg(1, m2, 1, m3, 2*t, m2+m3) * cg(2*t, m2+m3, 1, m1, 1, -1)
        iso_vec[t] = v
    M_iso = np.array([[iso_vec[tp] @ (P_cyc @ iso_vec[t]) for t in [0, 1]] for tp in [0, 1]])
    return P_cyc, iso_vec, M_iso

_P_CYC, _ISO_VEC, _M_ISO = _build_3N_iso()

def eval_channel_ket_spin_ang(alpha_idx, th_p, ph_p, th_q, ph_q, M2=1):
    ch = CHANNELS_5[alpha_idx]
    l, s, j, lam, I2 = ch['l'], ch['s'], ch['j'], ch['lam'], ch['I2']
    vec = np.zeros(8, dtype=complex)
    for mj2 in range(-2*j, 2*j+1, 2):
        mI2 = M2 - mj2
        if abs(mI2) > I2: continue
        c_J = cg(2*j, mj2, I2, mI2, 1, M2)
        if c_J == 0.0: continue
        for i1 in range(2):
            m1_2 = 1 - 2*i1; mlam2 = mI2 - m1_2
            if abs(mlam2) > 2*lam: continue
            c_I = cg(2*lam, mlam2, 1, m1_2, I2, mI2)
            if c_I == 0.0: continue
            Y_lam = sph_harm_y(lam, mlam2 // 2, th_q, ph_q)
            for i2 in range(2):
                m2_2 = 1 - 2*i2
                for i3 in range(2):
                    m3_2 = 1 - 2*i3; ms2 = m2_2 + m3_2; ml2 = mj2 - ms2
                    if abs(ms2) > 2*s or abs(ml2) > 2*l: continue
                    c_s = cg(1, m2_2, 1, m3_2, 2*s, ms2); c_j = cg(2*l, ml2, 2*s, ms2, 2*j, mj2)
                    if c_s == 0.0 or c_j == 0.0: continue
                    vec[4*i1+2*i2+i3] += c_J * c_I * c_j * c_s * sph_harm_y(l, ml2 // 2, th_p, ph_p) * Y_lam
    return vec

def build_spline_weights(u_grid, scale, p_targets, p_max):
    N = len(u_grid); pt = np.asarray(p_targets)
    S = np.zeros((len(pt), N))
    ok = pt <= p_max
    cs = CubicSpline(u_grid, np.eye(N), axis=0, bc_type='not-a-knot', extrapolate=True)
    S[ok, :] = cs(np.arctan(pt[ok] / scale))
    return S

class Faddeev5ChSolver:
    def __init__(self, Np=26, Nq=18, Nx=10, p_scale=0.32, q_scale=0.28, p_max=2.5, q_max=2.0, MN=MN_G):
        self.Np, self.Nq, self.Nx, self.MN = Np, Nq, Nx, MN
        self.p_scale, self.q_scale, self.p_max, self.q_max = p_scale, q_scale, p_max, q_max
        up_max = np.arctan(p_max / p_scale); xp, wp = np.polynomial.legendre.leggauss(Np)
        self.up = 0.5*up_max*(xp + 1.0); self.p = p_scale*np.tan(self.up)
        self.wp = p_scale*0.5*up_max*wp / (np.cos(self.up)**2)
        uq_max = np.arctan(q_max / q_scale); xq, wq = np.polynomial.legendre.leggauss(Nq)
        self.uq = 0.5*uq_max*(xq + 1.0); self.q = q_scale*np.tan(self.uq)
        self.wq = q_scale*0.5*uq_max*wq / (np.cos(self.uq)**2)
        self.x, self.wx = np.polynomial.legendre.leggauss(Nx)

        G = np.zeros((5, 5, Nq, Nq, Nx), dtype=float)
        for iq, q in enumerate(self.q):
            for iqp, qp in enumerate(self.q):
                for ix, x in enumerate(self.x):
                    s_th = np.sqrt(max(0.0, 1.0 - x*x))
                    p1x, p1z = qp*s_th, 0.5*q + qp*x
                    p2x, p2z = -0.5*qp*s_th, -q - 0.5*qp*x
                    th_qp = np.arccos(np.clip(x, -1.0, 1.0))
                    th_p1, ph_p1 = np.arctan2(abs(p1x), p1z), (0.0 if p1x >= 0 else np.pi)
                    th_p2, ph_p2 = np.arctan2(abs(p2x), p2z), (0.0 if p2x >= 0 else np.pi)
                    bras = [eval_channel_ket_spin_ang(a, th_p1, ph_p1, 0.0, 0.0, 1) for a in range(5)]
                    kets = [eval_channel_ket_spin_ang(a, th_p2, ph_p2, th_qp, 0.0, 1) for a in range(5)]
                    for a in range(5):
                        for ap in range(5):
                            G[a, ap, iq, iqp, ix] = (16.0*np.pi**2 * np.vdot(bras[a], _P_CYC @ kets[ap]) * _M_ISO[CHANNELS_5[a]['t'], CHANNELS_5[ap]['t']]).real
        self.G = G
        q1, q2, xx = self.q[:, None, None], self.q[None, :, None], self.x[None, None, :]
        pi1 = np.sqrt(0.25*q1**2 + q2**2 + q1*q2*xx)
        pi2 = np.sqrt(q1**2 + 0.25*q2**2 + q1*q2*xx)
        self.S1 = build_spline_weights(self.up, p_scale, pi1.ravel(), p_max).reshape(Nq, Nq, Nx, Np)
        self.S2 = build_spline_weights(self.up, p_scale, pi2.ravel(), p_max).reshape(Nq, Nq, Nx, Np)
        self.w_qpx = (self.wq * self.q**2)[:, None] * self.wx[None, :]
        self._pq_cache = None

    def solve_t_matrices(self, V_1S0, V11, V12, V21, V22, E_GeV):
        Np, Nq, MN = self.Np, self.Nq, self.MN
        wp2 = self.wp * (self.p**2); wp2_2 = np.concatenate([wp2, wp2])
        V_3SD = np.block([[V11, V12], [V21, V22]])
        I1, I2_m = np.eye(Np), np.eye(2*Np)
        t_1S0, t_3SD = np.zeros((Nq, Np, Np)), np.zeros((Nq, 2*Np, 2*Np))
        for iq, qv in enumerate(self.q):
            zq = E_GeV - 0.75*(qv**2)/MN
            g0 = MN / (MN*zq - self.p**2)
            t_1S0[iq] = np.linalg.solve(I1 - V_1S0*(wp2*g0)[None, :], V_1S0)
            g0_2 = np.concatenate([g0, g0])
            t_3SD[iq] = np.linalg.solve(I2_m - V_3SD*(wp2_2*g0_2)[None, :], V_3SD)
        return t_1S0, t_3SD

    def apply_K(self, psi, t_1S0, t_3SD, E_GeV):
        Np, MN = self.Np, self.MN
        psi_pi2 = np.einsum('qrxp,apr->aqrx', self.S2, psi, optimize=True)
        Ppsi_sh = np.einsum('baqrx,aqrx->bqrx', self.G, psi_pi2, optimize=True)
        M = np.einsum('bqrx,rx,qrxp->bqp', Ppsi_sh, self.w_qpx, self.S1, optimize=True)
        out = np.zeros_like(psi)
        out[0] = np.einsum('qpk,qk->pq', t_1S0, M[0])
        tM12 = np.einsum('qpk,qk->qp', t_3SD, np.concatenate([M[1], M[2]], axis=1))
        out[1], out[2] = tM12[:, :Np].T, tM12[:, Np:].T
        tM34 = np.einsum('qpk,qk->qp', t_3SD, np.concatenate([M[3], M[4]], axis=1))
        out[3], out[4] = tM34[:, :Np].T, tM34[:, Np:].T
        G0 = 1.0 / (E_GeV - (self.p[:, None]**2)/MN - 0.75*(self.q[None, :]**2)/MN)
        return out * G0[None, :, :]

    def max_eigenvalue(self, V_1S0, V11, V12, V21, V22, E_GeV, psi_init=None, tol=1e-9):
        t_1S0, t_3SD = self.solve_t_matrices(V_1S0, V11, V12, V21, V22, E_GeV)
        dim = 5 * self.Np * self.Nq
        op = LinearOperator((dim, dim), matvec=lambda v: self.apply_K(v.reshape(5, self.Np, self.Nq), t_1S0, t_3SD, E_GeV).ravel(), dtype=float)
        v0 = psi_init.ravel() if psi_init is not None else np.ones(dim)
        vals, vecs = eigs(op, k=1, which='LR', v0=v0, tol=tol, maxiter=80)
        psi = vecs[:, 0].real.reshape(5, self.Np, self.Nq)
        if psi[0, 0, 0] + psi[1, 0, 0] < 0: psi = -psi
        return vals[0].real, psi

    def eval_P_on_pq(self, psi):
        if self._pq_cache is None:
            Np, Nq, Nx = self.Np, self.Nq, self.Nx
            pa, qa, ua = self.p[:, None, None], self.q[None, :, None], self.x[None, None, :]
            qp_m = np.sqrt(pa**2 + 0.25*qa**2 - pa*qa*ua)
            pp_m = np.sqrt(0.25*pa**2 + (9.0/16.0)*qa**2 + 0.75*pa*qa*ua)
            Sp = build_spline_weights(self.up, self.p_scale, pp_m.ravel(), self.p_max).reshape(Np, Nq, Nx, Np)
            Sq = build_spline_weights(self.uq, self.q_scale, qp_m.ravel(), self.q_max).reshape(Np, Nq, Nx, Nq)
            G_pq = np.zeros((5, 5, Np, Nq, Nx), dtype=float)
            for ip, pv in enumerate(self.p):
                for iq, qv in enumerate(self.q):
                    for iu, u in enumerate(self.x):
                        su = np.sqrt(max(0.0, 1.0 - u*u))
                        th_p = np.arccos(np.clip(u, -1.0, 1.0))
                        qpx, qpz = pv*su, pv*u - 0.5*qv
                        ppx, ppz = -0.5*pv*su, -0.5*pv*u - 0.75*qv
                        th_qp, ph_qp = np.arctan2(abs(qpx), qpz), (0.0 if qpx >= 0 else np.pi)
                        th_pp, ph_pp = np.arctan2(abs(ppx), ppz), (0.0 if ppx >= 0 else np.pi)
                        bras = [eval_channel_ket_spin_ang(a, th_p, 0.0, 0.0, 0.0, 1) for a in range(5)]
                        kets = [eval_channel_ket_spin_ang(a, th_pp, ph_pp, th_qp, ph_qp, 1) for a in range(5)]
                        for a in range(5):
                            for ap in range(5):
                                G_pq[a, ap, ip, iq, iu] = (16.0*np.pi**2 * np.vdot(bras[a], _P_CYC @ kets[ap]) * _M_ISO[CHANNELS_5[a]['t'], CHANNELS_5[ap]['t']]).real
            self._pq_cache = (Sp, Sq, G_pq)
        Sp, Sq, G_pq = self._pq_cache
        tmp = np.einsum('pqxk,akj->apqxj', Sp, psi, optimize=True)
        psi_int = np.einsum('pqxj,apqxj->apqx', Sq, tmp, optimize=True)
        return np.einsum('abpqx,bpqx,x->apq', G_pq, psi_int, self.wx, optimize=True)

    def solve_triton(self, V_1S0, V11, V12, V21, V22, E_min=-0.025, E_max=-0.003):
        cache = {'psi': None}
        def f_eig(E_GeV):
            lam, psi = self.max_eigenvalue(V_1S0, V11, V12, V21, V22, E_GeV, psi_init=cache['psi'], tol=1e-9)
            cache['psi'] = psi; return lam - 1.0
        E_sol = brentq(f_eig, E_min, E_max, xtol=1e-8)
        _, psi = self.max_eigenvalue(V_1S0, V11, V12, V21, V22, E_sol, psi_init=cache['psi'], tol=1e-11)
        Psi = psi + self.eval_P_on_pq(psi)
        w_pq = (self.wp * self.p**2)[:, None] * (self.wq * self.q**2)[None, :]
        norm2 = 3.0 * np.sum(w_pq[None, :, :] * psi * Psi)
        Psi /= np.sqrt(norm2); psi /= np.sqrt(norm2)
        probs = [100.0 * np.sum(w_pq * (Psi[a]**2)) for a in range(5)]
        return -E_sol * 1000.0, Psi, psi, probs

    def check_energy_expectation(self, Psi, psi, V_1S0, V11, V12, V21, V22):
        MN = self.MN
        w_pq = (self.wp * self.p**2)[:, None] * (self.wq * self.q**2)[None, :]
        T_op = (self.p[:, None]**2)/MN + 0.75*(self.q[None, :]**2)/MN
        T_exp = 3.0 * np.sum(w_pq[None, :, :] * T_op[None, :, :] * psi * Psi)
        wp2, wq2 = self.wp*(self.p**2), self.wq*(self.q**2)
        wPsi0 = wp2[:, None] * Psi[0]
        V_exp = np.sum(wq2 * np.sum(wPsi0 * (V_1S0 @ wPsi0), axis=0))
        V_3SD = np.block([[V11, V12], [V21, V22]])
        for (a1, a2) in [(1, 2), (3, 4)]:
            wPsi = np.vstack([wp2[:, None]*Psi[a1], wp2[:, None]*Psi[a2]])
            V_exp += np.sum(wq2 * np.sum(wPsi * (V_3SD @ wPsi), axis=0))
        return T_exp*1000.0, 3.0*V_exp*1000.0, (T_exp + 3.0*V_exp)*1000.0

def V_2PE_3NF_64(r12, r23, r31, c1, c3, c4, gA=BASE_PARS['gA'], fpi=BASE_PARS['fpi'], mpi=BASE_PARS['mpi']):
    fac_x = mpi / HBARC_G
    r_mat = {(0,1): r12, (1,0): -r12, (1,2): r23, (2,1): -r23, (2,0): r31, (0,2): -r31}
    def grad_U1(rv):
        xv = rv * fac_x; x = np.linalg.norm(xv)
        return -(1.0/x + 1.0/x**2) * np.exp(-x) * (xv / x)
    def hess_U1(rv):
        xv = rv * fac_x; x = np.linalg.norm(xv); xh = xv / x
        return (-(1.0/x**2 + 1.0/x**3)*np.eye(3) + (1.0/x + 3.0/x**2 + 3.0/x**3)*np.outer(xh, xh)) * np.exp(-x)
    pref_MeV = (gA**2 / (8.0 * fpi**4)) * (mpi**6 / (16.0 * np.pi**2)) * 1000.0
    V_tot = np.zeros((64, 64), dtype=complex)
    for j in range(3):
        i, k = [n for n in range(3) if n != j]
        g_ij, g_kj = grad_U1(r_mat[(i, j)]), grad_U1(r_mat[(k, j)])
        H_ij, H_kj = hess_U1(r_mat[(i, j)]), hess_U1(r_mat[(k, j)])
        si_g = sum(sig[i][a]*g_ij[a] for a in range(3))
        sk_g = sum(sig[k][a]*g_kj[a] for a in range(3))
        vi = [sum(sig[i][b]*H_ij[b, a] for b in range(3)) for a in range(3)]
        vk = [sum(sig[k][b]*H_kj[b, a] for b in range(3)) for a in range(3)]
        ti_tk = sum(tau[i][a] @ tau[k][a] for a in range(3))
        t_triple = sum(eps3[a, b, c]*(tau[i][a] @ tau[k][b] @ tau[j][c])
                       for a in range(3) for b in range(3) for c in range(3) if eps3[a, b, c] != 0.0)
        S_c1 = si_g @ sk_g
        S_c3 = sum(vi[a] @ vk[a] for a in range(3))
        S_c4 = sum(eps3[a, b, c]*(vi[a] @ vk[b] @ sig[j][c])
                   for a in range(3) for b in range(3) for c in range(3) if eps3[a, b, c] != 0.0)
        V_tot += 2.0 * pref_MeV * (op_64(4.0*c1*S_c1 + 2.0*c3*S_c3, ti_tk) + op_64(c4*S_c4, t_triple))
    return V_tot


# ==============================================================================
# PART 3B: EXACT COORDINATE-SPACE MOMENTUM-DEPENDENT N3LO 2PE 3NF EVALUATOR
#          (Delta-less Q^4: 1203.0067 Eq. 3.7; Delta-full eps^4: 1803.09613 Eq. 5.4)
# ==============================================================================
def precompute_2pe_s_weights(D_dim, Ns=22, s_max=3.5):
    """Precompute 1D s = sqrt(t3) quadrature weights for A(q2), D(q2), L_sub(q2) = (L(q2)-1)/q2^2."""
    n1 = Ns // 2; n2 = Ns - n1
    s_mid = min(0.6, 2.5 / max(D_dim, 0.5))
    x1, w1 = np.polynomial.legendre.leggauss(n1)
    v1 = 0.5 * (x1 + 1.0); wv1 = 0.5 * w1
    s1 = s_mid * (v1**2); ws1 = 2.0 * s_mid * v1 * wv1
    x2, w2 = np.polynomial.legendre.leggauss(n2)
    v2 = 0.5 * (x2 + 1.0); wv2 = 0.5 * w2
    s2 = s_mid + (s_max - s_mid) * (v2**2); ws2 = 2.0 * (s_max - s_mid) * v2 * wv2
    s_pts = np.concatenate([s1, s2]); w_s = np.concatenate([ws1, ws2])
    t3_pts = s_pts**2
    phiA_2s = 0.5 * np.sqrt(np.pi) * erfc(2.0 * s_pts)
    phiD_2s = np.zeros(Ns); phiL_2s = np.zeros(Ns)
    for i, sv in enumerate(s_pts):
        if sv < 1e-12:
            phiD_2s[i] = (np.pi / (2.0 * D_dim)) * 0.5 * np.sqrt(np.pi)
            phiL_2s[i] = 0.0
            continue
        def fD(w):
            m = 2.0 + w / sv
            return np.arctan(np.sqrt(max(0.0, m*m - 4.0)) / (2.0 * D_dim)) * np.exp(-(2.0*sv + w)**2)
        phiD_2s[i] = (2.0 / D_dim) * quad(fD, 0.0, 14.0, epsabs=1e-14, epsrel=1e-13, limit=200)[0]
        def fL(w):
            m = 2.0 + w / sv
            return (np.sqrt(max(0.0, m*m - 4.0)) / (m*m)) * np.exp(-(2.0*sv + w)**2)
        phiL_2s[i] = 2.0 * quad(fL, 0.0, 14.0, epsabs=1e-14, epsrel=1e-13, limit=200)[0]
    return dict(s_pts=s_pts, t3_pts=t3_pts, wA=w_s*phiA_2s, wD=w_s*phiD_2s, wL=w_s*phiL_2s)

def eval_nonpoly_2pe_tensors(x1, x3, s_grid, Nt=18):
    """
    Exact fast vectorized Fourier transforms (dimensionless Mpi=1) for pair (x1=x12, x3=x32):
      TA[F][k][a,b]   = FT[ q1^a q3^b (q2^2)^k / ((q1^2+1)(q3^2+1)) * F(q2) ]           (k=0,1,2)
      TB[F][k][a,b,c] = FT[ q1^a q3^b (q1 x q3)^c (q2^2)^k / ((q1^2+1)(q3^2+1)) * F(q2) ] (k=0,1)
    for F in ('A', 'D', 'L'), where L_sub(q2) = (L(q2)-1)/q2^2.
    """
    nx1, nx3 = np.linalg.norm(x1), np.linalg.norm(x3)
    x1_2, x3_2, x13_2 = nx1**2, nx3**2, float(np.dot(x1 - x3, x1 - x3))
    xg, wg = np.polynomial.legendre.leggauss(Nt)
    th = 0.25 * np.pi * (xg + 1.0); w_th = 0.25 * np.pi * wg
    tan_t = np.tan(th); sec2_t = 1.0 / (np.cos(th)**2)
    sc1, sc2 = max(0.1, 0.5 * nx1), max(0.1, 0.5 * nx3)
    t1_1d = sc1 * (tan_t**2); w1_1d = 2.0 * sc1 * tan_t * sec2_t * w_th
    t2_1d = sc2 * (tan_t**2); w2_1d = 2.0 * sc2 * tan_t * sec2_t * w_th
    t1 = t1_1d[:, None, None]; t2 = t2_1d[None, :, None]; t3 = s_grid['t3_pts'][None, None, :]
    w12 = w1_1d[:, None, None] * w2_1d[None, :, None]

    det = t1*t2 + t3*(t1 + t2)
    Qx = (t2*x1_2 + t1*x3_2 + t3*x13_2) / det
    base = ((4.0 * np.pi)**(-3)) * (det**(-1.5)) * np.exp(-t1 - t2 - 0.25 * Qx) * w12
    inv2d = 0.5 / det
    c11 = (t2 + t3) * inv2d; c33 = (t1 + t3) * inv2d; c13 = -t3 * inv2d
    c12 = -t2 * inv2d; c32 = -t1 * inv2d; c22 = (t1 + t2) * inv2d
    m1 = c11[..., None]*x1 + c13[..., None]*x3
    m3 = c13[..., None]*x1 + c33[..., None]*x3
    m2 = -(m1 + m3); I3 = np.eye(3)

    A0 = -m1[..., :, None]*m3[..., None, :] + c13[..., None, None]*I3
    m2sq = np.sum(m2*m2, axis=-1); ES2 = -m2sq + 3.0*c22
    A1 = (A0 * ES2[..., None, None]
          - 2.0 * (c32[..., None, None]*m1[..., :, None]*m2[..., None, :]
                 + c12[..., None, None]*m2[..., :, None]*m3[..., None, :])
          + 2.0 * (c12 * c32)[..., None, None] * I3)
    A2 = (2.0 * ES2[..., None, None] * A1
          + (6.0*c22**2 - 4.0*c22*m2sq - ES2**2)[..., None, None] * A0
          - 8.0 * c22[..., None, None] * (c32[..., None, None]*m1[..., :, None]*m2[..., None, :]
                                        + c12[..., None, None]*m2[..., :, None]*m3[..., None, :])
          - 8.0 * (c12 * c32)[..., None, None] * m2[..., :, None]*m2[..., None, :]
          + 8.0 * (c12 * c32 * c22)[..., None, None] * I3)

    eps_II = np.einsum('cde,ae,db->abc', eps3, I3, I3)
    cyc = ((1, 2), (2, 0), (0, 1))
    def eval_IB0(t3v):
        d_ = t1*t2 + t3v*(t1 + t2)
        q_ = (t2*x1_2 + t1*x3_2 + t3v*x13_2) / d_
        I_ = ((4.0 * np.pi)**(-3)) * (d_**(-1.5)) * np.exp(-t1 - t2 - 0.25 * q_) * w12
        i2 = 0.5 / d_
        cc11, cc33, cc13 = (t2+t3v)*i2, (t1+t3v)*i2, -t3v*i2
        mm1 = cc11[..., None]*x1 + cc13[..., None]*x3
        mm3 = cc13[..., None]*x1 + cc33[..., None]*x3
        PP11 = -mm1[..., :, None]*mm1[..., None, :] + cc11[..., None, None]*I3
        PP33 = -mm3[..., :, None]*mm3[..., None, :] + cc33[..., None, None]*I3
        mx = np.cross(mm1, mm3)
        BB0 = np.empty(d_.shape + (3, 3, 3), dtype=d_.dtype)
        for c, (d0, e0) in enumerate(cyc):
            t1c = PP11[..., :, d0:d0+1]*PP33[..., None, :, e0] - PP11[..., :, e0:e0+1]*PP33[..., None, :, d0]
            t2c = -cc13[..., None, None] * (I3 * mx[..., c:c+1, None])
            M3 = np.zeros(d_.shape + (3,), dtype=d_.dtype)
            M3[..., d0] = mm3[..., e0]; M3[..., e0] = -mm3[..., d0]
            t3c = -cc13[..., None, None] * (mm1[..., :, None] * M3[..., None, :])
            M1 = np.zeros(d_.shape + (3,), dtype=d_.dtype)
            M1[..., e0] = mm1[..., d0]; M1[..., d0] = -mm1[..., e0]
            t4c = -cc13[..., None, None] * (M1[..., :, None] * mm3[..., None, :])
            t5c = (cc13**2)[..., None, None] * eps_II[:, :, c]
            BB0[..., c] = t1c + t2c + t3c + t4c + t5c
        return I_[..., None, None, None] * BB0

    h_cs = 1e-25
    IB0_c = eval_IB0(t3 + 1j * h_cs)
    IB0, IB1 = IB0_c.real, -IB0_c.imag / h_cs

    TA, TB = {}, {}
    for fk, wk in [('A', 'wA'), ('D', 'wD'), ('L', 'wL')]:
        w3 = base * s_grid[wk][None, None, :]
        TA[fk] = [np.einsum('ijk,ijkab->ab', w3, A0), np.einsum('ijk,ijkab->ab', w3, A1), np.einsum('ijk,ijkab->ab', w3, A2)]
        ws_k = s_grid[wk]
        TB[fk] = [np.einsum('k,ijkabc->abc', ws_k, IB0), np.einsum('k,ijkabc->abc', ws_k, IB1)]
    return TA, TB

def build_V2PE_N3LO_64(r_pts_fm, s_grid, gA=1.29, hA=1.40, fpi=0.0922, mpi=0.1380392, Delta=0.2930817, Nt=18):
    """Exact 64x64 coordinate-space N3LO 2PE 3NF loop potentials [MeV]: (V_Q4_dl, V_eps4_df)."""
    g1 = (9.0 / 5.0) * gA
    fac_x = mpi / HBARC_G
    D = Delta / mpi
    H0 = 1.0 - float(L_sfr(2.0 * np.sqrt(D**2 - 1.0), 1.0, np.inf))
    lg = np.log(2.0 * D)
    conv_MeV = (mpi**7 / fpi**6) * 1000.0

    # Delta-less Q^4 (1203.0067 Eq. 3.7)
    c_dl = gA**4 / (256.0 * np.pi)
    a0_dl, a2_dl = c_dl * (4.0*gA**2 + 1.0), c_dl * 2.0 * (gA**2 + 1.0)
    pA0_dl, pA2_dl, pA4_dl = c_dl * 2.0, c_dl * 5.0, c_dl * 2.0
    b0_dl, qB0_dl, qB2_dl = -c_dl * (2.0*gA**2 + 1.0), -c_dl * 4.0, -c_dl * 1.0

    # Delta-full eps^4 (1803.09613 Eq. 5.4)
    c1 = -(gA**2 * hA**2) / (139968.0 * np.pi**2 * D**3)
    K2_1 = (81*gA**2*(40*D**4 + 34 - np.pi*D - 13*D**2)
            - 450*gA*g1*(8*D**4 + 2 - np.pi*D - 5*D**2)
            + 36*D*(20*np.pi*hA**2)
            + 25*g1**2*(40*D**4 + 34 - 17*np.pi*D - 13*D**2))
    K1_1 = 36*D*(-27*(2*D - D**3))
    K2_H = (81*gA**2*(40*D**4 + 34 - 47*D**2)
            - 450*gA*g1*(8*D**4 + 2 - 7*D**2)
            + 25*g1**2*(40*D**4 + 34 - 47*D**2))
    K1_H = -1944 * D**2 * (1.0 - D**2)
    c_lg = (gA**2 * hA**2 * D * lg) / (34992.0 * np.pi**2)
    a0_lg = c_lg * (1620*gA**2 - 1800*gA*g1 + 500*g1**2 + 729)
    a2_lg = c_lg * 2.0 * (405*gA**2 - 450*gA*g1 + 125*g1**2 + 729)
    c_LD = (gA**2 * hA**2 * D) / (144.0 * np.pi**2)
    pL0_df, pL2_df = -c_LD, -2.0*c_LD
    a0_df = c1*(2*K2_1 + K1_1) - c1*H0*(2*K2_H + K1_H) + a0_lg + pL0_df
    a2_df = c1*(K2_1 + 2*K1_1) - c1*H0*(K2_H + 2*K1_H) + a2_lg + pL2_df
    pD0_df, pD2_df, pD4_df = c_LD*(2.0 - 2.0*D**2), c_LD*(5.0 - 4.0*D**2), c_LD*2.0

    cb1 = +(gA**2 * hA**2) / (279936.0 * np.pi**2 * D**3)
    B_blk1 = (81*gA**2*(58*D**4 + 34 - np.pi*D + 50*D**2)
              - 450*gA*g1*(10*D**4 + 10 - 5*np.pi*D + 2*D**2)
              - 144*hA**2*(-16*D**4 + 8 - 9*np.pi*D + 16*D**2)
              + 250*D**4*g1**2 + 850*g1**2 - 425*np.pi*D*g1**2 + 50*D**2*g1**2 - 972*D**2)
    cbH = -(gA**2 * hA**2 * H0) / (139968.0 * np.pi**2 * D**3)
    B_blkH = (486*D**4 + 81*gA**2*(29*D**4 + 17 + 8*D**2)
              - 450*gA*g1*(5*D**4 + 5 - 4*D**2)
              - 576*hA**2*(-2*D**4 + 1 + D**2)
              + 125*D**4*g1**2 + 425*g1**2 - 400*D**2*g1**2 - 486*D**2)
    B_lg = -(gA**2 * hA**2 * D * lg) / (139968.0 * np.pi**2) * (2349*gA**2 - 2250*gA*g1 + 1152*hA**2 + 125*g1**2 + 972)
    qL0_df = +(gA**2 * hA**2 * D) / (288.0 * np.pi**2)
    b0_df = cb1*B_blk1 + cbH*B_blkH + B_lg + qL0_df
    cBD = -(gA**2 * hA**2 * D) / (576.0 * np.pi**2)
    qD0_df, qD2_df = cBD*(4.0 - 4.0*D**2), cBD

    V_dl = np.zeros((64, 64), dtype=complex)
    V_df = np.zeros((64, 64), dtype=complex)
    inv16 = 1.0 / (16.0 * np.pi**2)
    for j in range(3):
        i, k = [n for n in range(3) if n != j]
        x1 = (r_pts_fm[i] - r_pts_fm[j]) * fac_x
        x3 = (r_pts_fm[k] - r_pts_fm[j]) * fac_x
        _, g1_u, H1_u = derivs_U1(x1, 1.0)
        _, g3_u, H3_u = derivs_U1(x3, 1.0)
        T_p0 = -inv16 * np.outer(g1_u, g3_u)
        T_p2 = -2.0 * T_p0 + 2.0 * inv16 * (H1_u @ H3_u.T)
        TB_p0 = inv16 * np.einsum('cde,ad,be->abc', eps3, H1_u, H3_u)
        TA, TB = eval_nonpoly_2pe_tensors(x1, x3, s_grid, Nt=Nt)
        MA_dl = a0_dl*T_p0 + a2_dl*T_p2 + pA0_dl*TA['A'][0] + pA2_dl*TA['A'][1] + pA4_dl*TA['A'][2]
        MB_dl = b0_dl*TB_p0 + qB0_dl*TB['A'][0] + qB2_dl*TB['A'][1]
        MA_df = (a0_df*T_p0 + a2_df*T_p2 + pD0_df*TA['D'][0] + pD2_df*TA['D'][1] + pD4_df*TA['D'][2]
                 + pL0_df*TA['L'][1] + pL2_df*TA['L'][2])
        MB_df = b0_df*TB_p0 + qD0_df*TB['D'][0] + qD2_df*TB['D'][1] + qL0_df*TB['L'][1]
        ti_tk = sum(tau[i][a] @ tau[k][a] for a in range(3))
        t_triple = sum(eps3[a, b, c]*(tau[i][a] @ tau[k][b] @ tau[j][c])
                       for a in range(3) for b in range(3) for c in range(3) if eps3[a, b, c] != 0.0)
        S_A_dl = sum(MA_dl[a, b]*(sig[i][a] @ sig[k][b]) for a in range(3) for b in range(3))
        S_B_dl = sum(MB_dl[a, b, c]*(sig[i][a] @ sig[k][b] @ sig[j][c]) for a in range(3) for b in range(3) for c in range(3))
        S_A_df = sum(MA_df[a, b]*(sig[i][a] @ sig[k][b]) for a in range(3) for b in range(3))
        S_B_df = sum(MB_df[a, b, c]*(sig[i][a] @ sig[k][b] @ sig[j][c]) for a in range(3) for b in range(3) for c in range(3))
        V_dl += 2.0 * conv_MeV * (op_64(S_A_dl, ti_tk) + op_64(S_B_dl, t_triple))
        V_df += 2.0 * conv_MeV * (op_64(S_A_df, ti_tk) + op_64(S_B_df, t_triple))
    return V_dl, V_df

_S_GRID_W = None
def _init_tri_worker(sg):
    global _S_GRID_W
    _S_GRID_W = sg

def _tri_3nf_worker(args):
    """Evaluate all ring & exact N3LO 2PE 3NF 64x64 matrices ONCE per triangle and contract with all wave functions."""
    idx_t, r12, r23, r31, phi_dict, Nt = args
    mpi, Fpi, gA, hA, D = BASE_PARS['mpi'], BASE_PARS['fpi'], BASE_PARS['gA'], BASE_PARS['hA'], BASE_PARS['Delta']
    fac_x = mpi / HBARC_G
    r_pts_fm = [np.zeros(3), -r12, r31]
    r_pts_x = [p * fac_x for p in r_pts_fm]
    c_dim = tuple(c * mpi for c in (-1.10, 3.57, -5.54, 4.17))
    conv = (mpi**7 / Fpi**6) * 1000.0
    res_dim = eval_all_rings_fast(r_pts_x, gA, hA, D/mpi, c_lecs=c_dim, N_q=12)
    mats = {k: conv * res_dim[k] for k in ['Q4_dless', 'Q5_dless', '1Delta', '2Delta', 'DD_N_even', 'DD_N_odd', 'DD_WT', '3Delta']}
    V_Q4_dl, V_e4_df = build_V2PE_N3LO_64(r_pts_fm, _S_GRID_W, gA=gA, hA=hA, fpi=Fpi, mpi=mpi, Delta=D, Nt=Nt)
    mats['2PE_Q4_loop'] = V_Q4_dl
    mats['2PE_e4_loop'] = V_e4_df
    c3_fm, c4_fm = -4.0*hA**2/(9.0*D), +2.0*hA**2/(9.0*D)
    lc_dl, lc_df = RS_LECS['N3LO_dl'], RS_LECS['N3LO_df']
    for lbl, (c1v, c3v, c4v) in [
        ('2PE_FM',          (0.0,         c3_fm,             c4_fm)),
        ('2PE_NNLO_dl',     (-0.740,      -3.610,            +2.440)),
        ('2PE_NNLO_df',     (-0.740,      -3.622,            +2.446)),
        ('2PE_N3LO_dl_tr',  (lc_dl['c1'], lc_dl['c3'],       lc_dl['c4'])),
        ('2PE_N3LO_df_tr',  (lc_df['c1'], lc_df['c3']+c3_fm, lc_df['c4']+c4_fm)),
        ('2PE_N3LO_dl_old', (-0.739,      -3.562,            +2.128)),
        ('2PE_N3LO_df_old', (-0.700,      -3.417,            +2.123)),
    ]:
        mats[lbl] = V_2PE_3NF_64(r12, r23, r31, c1v, c3v, c4v)
    out = {wf_k: {k: float(np.vdot(phi_v, M @ phi_v).real) for k, M in mats.items()} for wf_k, phi_v in phi_dict.items()}
    return idx_t, out

# ==============================================================================
# SUITE 1: MUT/TOPT IRREDUCIBILITY, A_DC, KGE18 UT CANCELLATION, KGE13 ERRATUM
# ==============================================================================
def run_suite_1():
    t0 = time.time()
    print("=" * 100)
    print("SUITE 1: MUT/TOPT IRREDUCIBILITY, A_DC, KGE18 UT CANCELLATION & KGE13 EQ. (4.6) ERRATUM")
    print("=" * 100)

    # 1a. Exact 6-vertex Okubo TOPT for Delta + N + N vs Hadamard J_even, A_DD, and A_DC:
    def okubo_6v_DeltaNN(w1, w2, w3, D):
        res = {(a, b, c): 0.0 for a in ('D','C') for b in ('D','C') for c in ('D','C')}
        verts = ['v1a', 'v1b', 'v2a', 'v2b', 'v3a', 'v3b']
        for order in permutations(verts):
            idx = {v: i for i, v in enumerate(order)}
            o1 = 'D' if idx['v1a'] < idx['v1b'] else 'C'
            o2 = 'D' if idx['v2a'] < idx['v2b'] else 'C'
            o3 = 'D' if idx['v3b'] < idx['v3a'] else 'C'
            Es = []
            for k in range(1, 6):
                done = set(order[:k]); E = 0.0
                if ('v2a' in done) != ('v3a' in done): E += w1
                if ('v1b' in done) != ('v3b' in done): E += w2
                if ('v1a' in done) != ('v2b' in done): E += w3
                if ('v1a' in done) != ('v1b' in done): E += D
                Es.append(E)
            zeros = [i for i, e in enumerate(Es) if e == 0.0]
            if len(zeros) == 0:
                val = -1.0 / (Es[0]*Es[1]*Es[2]*Es[3]*Es[4])
            elif len(zeros) == 1:
                z = zeros[0]
                nz = [e for i, e in enumerate(Es) if i != z]
                p_nz = nz[0]*nz[1]*nz[2]*nz[3]
                val = +0.5 * sum(1.0/e for e in nz) / p_nz
            else:
                val = 0.0
            res[(o1, o2, o3)] += val / (8.0 * w1 * w2 * w3)
        return res

    def A_DC_exact(w1, w2, w3, D):
        return (w3 - w2)*(D + 2.0*(w2 + w3)) / (8.0*w1**2*w2**2*w3**2*(w2+w3)*D*(D+w2)*(D+w3))

    rng = np.random.default_rng(42)
    max_adc_err, max_add_err, max_jeven_err = 0.0, 0.0, 0.0
    for _ in range(5):
        w1, w2, w3, D = rng.uniform(0.7, 3.5, 4)
        t6 = okubo_6v_DeltaNN(w1, w2, w3, D)
        adc_num = 0.5 * (t6[('D','D','C')] - t6[('C','D','C')])
        max_adc_err = max(max_adc_err, abs(adc_num - A_DC_exact(w1, w2, w3, D)))
        add_num = 0.5 * (t6[('D','D','D')] - t6[('C','D','D')])
        add_ex  = 0.5 / (w1**2 * w2**2 * w3**2 * D**2)
        max_add_err = max(max_add_err, abs(add_num - add_ex))
        s_dd = 0.5 * (t6[('D','D','D')] + t6[('C','D','D')])
        F0 = 1.0 / (w1**2 * w2**2 * w3**2 * D)
        J_ev, _ = quad(lambda s: ((D/(D**2+s**2))/((s**2+w1**2)*(s**2+w2**2)*(s**2+w3**2)) - F0)/(s**2*2*np.pi), -np.inf, np.inf, epsrel=1e-12)
        max_jeven_err = max(max_jeven_err, abs(s_dd - J_ev))
    print(f"  [1a] 6-vertex Okubo TOPT (5 random pts): max|A_DC err|={max_adc_err:.2e}, max|A_DD err|={max_add_err:.2e}, max|J_even err|={max_jeven_err:.2e}")
    assert max_adc_err < 1e-15 and max_add_err < 1e-15 and max_jeven_err < 1e-12

    # 1b. Exact KGE18 (1803.09613 App. A Eq. A.2) 13-generator eta-space UT cancellation of A_DC:
    specs = [
        (1,['DN','NN','NN','ND'],[(1,1,2),(0,1,1),(1,1,1)]), (2,['DN','NN','NN','ND'],[(1,1,2),(2,1,1),(1,1,1)]),
        (3,['NN','DN','ND','NN'],[(1,0,2),(0,1,1),(1,0,1)]), (4,['NN','DN','ND','NN'],[(1,0,2),(2,1,1),(1,0,1)]),
        (5,['DN','NN','ND','NN'],[(1,1,2),(0,1,1),(1,0,1)]), (6,['DN','NN','ND','NN'],[(1,1,1),(0,1,2),(1,0,1)]),
        (7,['DN','NN','ND','NN'],[(1,1,1),(0,1,1),(1,0,2)]), (8,['DN','NN','ND','NN'],[(1,1,2),(2,1,1),(1,0,1)]),
        (9,['DN','NN','ND','NN'],[(1,1,1),(2,1,2),(1,0,1)]), (10,['DN','NN','ND','NN'],[(1,1,1),(2,1,1),(1,0,2)]),
        (11,['DN','ND','NN','NN'],[(1,1,2),(2,0,1),(1,0,1)]), (12,['DN','ND','NN','NN'],[(1,1,1),(2,0,2),(1,0,1)]),
        (13,['DN','ND','NN','NN'],[(1,1,1),(2,0,1),(1,0,2)]),
    ]
    def eval_Tk(spec, w2, w3, D):
        _, vt, cuts = spec
        nn = [i for i, v in enumerate(vt) if v == 'NN']
        tot = 0.0
        for a2, a3 in [('v2b','v3b'), ('v3b','v2b')]:
            ord_ = list(vt); ord_[nn[0]], ord_[nn[1]] = a2, a3
            ord_ = ['v1a' if x=='ND' else ('v1b' if x=='DN' else x) for x in ord_]
            ok, pE = True, 1.0
            for k in range(1, 4):
                acted = set(ord_[k:]); npi, E = 0, 0.0
                if ('v1b' in acted) != ('v3b' in acted): npi += 1; E += w2
                if ('v1a' in acted) != ('v2b' in acted): npi += 1; E += w3
                nD = 1 if (('v1a' in acted) != ('v1b' in acted)) else 0
                if nD: E += D
                if (npi, nD) != (cuts[k-1][0], cuts[k-1][1]): ok = False; break
                pE *= E**cuts[k-1][2]
            if ok: tot += 1.0 / pE
        return tot
    w1, w2, w3, D = 1.37, 2.11, 1.83, 2.12
    adc0 = A_DC_exact(w1, w2, w3, D)
    for a29, a11 in [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (0.37, -0.82)]:
        a13 = 0.25 - 2*a29
        al = {1:-2*a29-0.25, 2:-2*a29-0.25, 3:2*a29-0.25, 4:2*a29-0.25, 5:a11, 6:a11+2*a29+0.25,
              7:a13, 8:a13-0.5, 9:0.0, 10:a13, 11:a11, 12:-4*a29, 13:a13}
        S_D1 = sum(al[sp[0]] * (eval_Tk(sp, w2, w3, D) - eval_Tk(sp, w3, w2, D)) for sp in specs)
        ratio = (S_D1 / (4.0*w1**2*w2*w3)) / adc0
        assert abs(ratio + 1.0) < 1e-12
    print(f"  [1b] KGE18 UT cancellation of A_DC: ratio = -1.000000000000 (independent of free alpha_29, alpha_11!) [PASS]")

    # 1c. Exact KGE13 Eq. (4.6) erratum check: laplacian(U2^s) = (1+s^2) U2^s - 2 U1^s!
    vec_t = np.array([1.2, 0.3, -0.4]); a_t = np.sqrt(1.0 + 0.73**2)
    u1_t = derivs_U1(vec_t, a_t); u2_t = derivs_U2(vec_t, a_t)
    lap_u2 = np.trace(u2_t[2])
    err_id = abs(lap_u2 - ((a_t**2)*u2_t[0] - 2.0*u1_t[0]))
    err_drop = abs(lap_u2 - (a_t**2)*u2_t[0]) / abs(lap_u2)
    print(f"  [1c] KGE13 Eq. (4.6) identity check: |lap(U2^s) - [(1+s^2)U2^s - 2 U1^s]| = {err_id:.2e}; dropping -2 U1^s causes {100*err_drop:.1f}% local error [PASS]")
    assert err_id < 1e-14 and err_drop > 0.40
    print(f"  Suite 1 completed in {time.time() - t0:.2f}s.\n")

# ==============================================================================
# SUITE 2: EXACT EVALUATION OF ALL SIX N3LO DELTA-FULL RING 3NFs
# ==============================================================================
def run_suite_2():
    t0 = time.time()
    print("=" * 100)
    print("SUITE 2: ALL SIX N3LO (eps^4) DELTA-FULL RING 3NFs (EXACT FINITE-DELTA)")
    print("=" * 100)

    Mpi, Delta_MeV = 138.0392, 293.0817
    D_dim = Delta_MeV / Mpi
    gA = 1.29

    # 2a. Bit-for-bit sparse-p vs dense contraction check + Hermiticity + Decoupling + Analytic DD_N_even scalar + Orthogonality!
    x2 = 2.0 * Mpi / HBARC
    r2 = [np.array([0.,0.,0.]), np.array([x2,0.,0.]), np.array([0.5*x2, 0.5*np.sqrt(3)*x2, 0.])]
    G1 = mat4_batch(r2[1]-r2[2], [1.2]); G2 = mat4_batch(r2[2]-r2[0], [1.2]); G3 = mat4_batch(r2[0]-r2[1], [1.2])
    sp_diff = np.max(np.abs(contract_const_templates(G1, G2, G3, T_De_base, T_odd_base, T_WT_base)
                          - contract_const_templates_dense(G1, G2, G3, T_De_base, T_odd_base, T_WT_base)))
    assert sp_diff < 1e-14

    hA_134, Fpi_924 = 1.34, 92.4
    conv_924 = (Mpi**7) / (Fpi_924**6)
    c_sat = (0.0, 4*hA_134**2/(9*D_dim), -4*hA_134**2/(9*D_dim), 2*hA_134**2/(9*D_dim))
    c_RS4 = tuple(c * Mpi / 1000.0 for c in (-1.10, 3.57, -5.54, 4.17))

    res2 = eval_all_rings_fast(r2, gA, hA_134, D_dim, c_lecs=c_RS4, N_q=36)
    rst2 = eval_all_rings_fast(r2, gA, hA_134, D_dim, c_lecs=c_sat, N_q=36, static_delta=True)
    dec_diff = np.max(np.abs(rst2['1Delta'] - rst2['Q5_dless'])) * conv_924
    max_herm = max(np.max(np.abs(res2[k] - res2[k].conj().T)) for k in ['1Delta', '2Delta', '3Delta', 'Q4_dless', 'Q5_dless'])
    u12, u23, u31 = derivs_U1(r2[0]-r2[1], 1.0), derivs_U1(r2[1]-r2[2], 1.0), derivs_U1(r2[2]-r2[0], 1.0)
    V_sc_an = (gA**2 * hA_134**4 / (36.0 * np.pi**3 * D_dim**2)) * np.einsum('ij,jk,ki->', u12[2], u23[2], u31[2]) * conv_924
    V_sc_mx = (np.trace(res2['DD_N_even']).real / 64.0) * conv_924
    cos_orth = abs(np.vdot(res2['DD_N_even'], res2['1Delta']).real / (np.linalg.norm(res2['DD_N_even']) * np.linalg.norm(res2['1Delta'])))

    print(f"  [2a] Sparse-p vs dense diff={sp_diff:.2e} | Static decoupling diff={dec_diff:.2e} MeV | Max Hermiticity={max_herm:.2e}")
    print(f"       DD_N_even scalar (r=2.0 fm, hA=1.34): analytic={V_sc_an:+.6f} vs Tr/64={V_sc_mx:+.6f} MeV (diff={abs(V_sc_an-V_sc_mx):.2e})")
    print(f"       Exact orthogonality |cos(DD_N_even, 1Delta)| = {cos_orth:.2e}")
    assert dec_diff < 1e-11 and max_herm < 1e-12 and abs(V_sc_an - V_sc_mx) < 1e-11 and cos_orth < 1e-12

    # 2b. KGE13 22-operator basis rank & completeness check:
    Os_eq = build_KGE13_basis_64(r2)
    B22_eq = np.column_stack([O.ravel() for O in Os_eq])
    B20_eq = B22_eq[:, :20]
    rank_eq = int(np.linalg.matrix_rank(B22_eq, tol=1e-10))
    rank_20 = int(np.linalg.matrix_rank(B20_eq, tol=1e-10))
    r_sc = [np.zeros(3), np.array([1.2, 0.3, -0.4]), np.array([0.7, 1.4, 0.3])]
    rank_sc = int(np.linalg.matrix_rank(np.column_stack([O.ravel() for O in build_KGE13_basis_64(r_sc)]), tol=1e-10))
    c20_tot, _, _, _ = np.linalg.lstsq(B20_eq, (res2['Delta_tot'] * conv_924).ravel(), rcond=None)
    proj_rel = np.max(np.abs(B20_eq @ c20_tot - (res2['Delta_tot']*conv_924).ravel())) / np.max(np.abs(res2['Delta_tot']*conv_924))
    print(f"  [2b] KGE13 basis rank: equilateral={rank_eq}/22 (G1..G20={rank_20}/20), scalene={rank_sc}/22 | Delta_tot proj rel resid={proj_rel:.2e}")
    assert rank_eq == 20 and rank_20 == 20 and rank_sc == 22 and proj_rel < 1e-11

    # 2c. Complete equilateral tables for BOTH (hA=1.40, Fpi=92.2) and (hA=1.34, Fpi=92.4):
    states = build_3N_states()
    def expv(M, st_list, conv): return float(np.mean([np.vdot(p, M @ p).real for p in st_list]) * conv)
    def rms(M, conv): return float(np.linalg.norm(M) * conv / 8.0)

    # 2c. Complete equilateral tables for BOTH (hA=1.40, Fpi=92.2) and (hA=1.34, Fpi=92.4),
    #     explicitly displaying equal-order Delta-less N3LO (Q^4) alongside N4LO (Q^4+Q^5):
    states = build_3N_states()
    def expv(M, st_list, conv): return float(np.mean([np.vdot(p, M @ p).real for p in st_list]) * conv)
    def rms(M, conv): return float(np.linalg.norm(M) * conv / 8.0)

    for lbl, hA_v, Fpi_v in [("hA=1.40, Fpi=92.2 MeV (2402.14032 Table 1)", 1.40, 92.2),
                             ("hA=1.34, Fpi=92.4 MeV (1803.09613)", 1.34, 92.4)]:
        conv = (Mpi**7) / (Fpi_v**6)
        print(f"\n  --- Equilateral Ring 3NFs [MeV]: {lbl} ---")
        print(f"  {'r(fm)':>5s} | {'||2D||/||1D||':>13s} {'||3D||/||1D||':>13s} {'1D/1Ds':>7s} {'3D/3Ds':>7s} | {'3H(dl3)':>8s} {'3H(dl4)':>8s} {'3H(df3)':>8s} | {'3n12(dl4)':>9s} {'3n12(df3)':>9s}")
        for r_val in [1.0, 1.5, 2.0, 3.0]:
            xv = r_val * Mpi / HBARC
            rv = [np.zeros(3), np.array([xv,0.,0.]), np.array([0.5*xv, 0.5*np.sqrt(3)*xv, 0.])]
            re  = eval_all_rings_fast(rv, gA, hA_v, D_dim, c_lecs=c_RS4, N_q=32)
            rst = eval_all_rings_fast(rv, gA, hA_v, D_dim, c_lecs=None,  N_q=32, static_delta=True)
            M_dl3 = re['Q4_dless']
            M_dl4 = re['Q4_dless'] + re['Q5_dless']
            M_df3 = re['Q4_dless'] + re['Delta_tot']
            r21 = rms(re['2Delta'], conv) / rms(re['1Delta'], conv)
            r31 = rms(re['3Delta'], conv) / rms(re['1Delta'], conv)
            r1s = rms(re['1Delta'], conv) / rms(rst['1Delta'], conv)
            r3s = rms(re['3Delta'], conv) / rms(rst['3Delta'], conv)
            h_dl3 = expv(M_dl3, states['3H_S12_T12'], conv)
            h_dl4 = expv(M_dl4, states['3H_S12_T12'], conv)
            h_df3 = expv(M_df3, states['3H_S12_T12'], conv)
            n_dl4 = expv(M_dl4, states['3n_S12_T32'], conv)
            n_df3 = expv(M_df3, states['3n_S12_T32'], conv)
            print(f"  {r_val:5.1f} | {r21:13.3f} {r31:13.3f} {r1s:7.3f} {r3s:7.3f} | {h_dl3:+8.3f} {h_dl4:+8.3f} {h_df3:+8.3f} | {n_dl4:+9.3f} {n_df3:+9.3f}")
            if hA_v == 1.40 and r_val == 1.5:
                assert abs(r21 - 1.068) < 0.005 and abs(h_dl4 - 3.490) < 0.02 and abs(h_df3 - (-1.966)) < 0.02
                assert abs(n_dl4 - (-4.768)) < 0.02 and abs(n_df3 - (-10.085)) < 0.03
            if hA_v == 1.34 and r_val == 2.0:
                assert abs(r21 - 0.868) < 0.005 and abs(r1s - 1.515) < 0.005 and abs(r3s - 0.719) < 0.005
    print(f"  Suite 2 completed in {time.time() - t0:.2f}s.\n")

# ==============================================================================
# SUITE 3: EXACT NNLO SFR 1/Lt THEOREM + EXACT COORDINATE-SPACE N3LO 2PE 3NF CHECK
# ==============================================================================
def run_suite_3():
    t0 = time.time()
    print("=" * 100)
    print("SUITE 3: EXACT 6-AMPLITUDE NNLO SFR 1/Lt THEOREM & EXACT N3LO 2PE 3NF VALIDATION (KGE18)")
    print("=" * 100)

    MPI, MN, DEL, GA, HA, FPI = BASE_PARS['mpi'], BASE_PARS['MN'], BASE_PARS['Delta'], BASE_PARS['gA'], BASE_PARS['hA'], BASE_PARS['fpi']
    c3_dl, c4_dl = RS_LECS['NNLO_dl']['c3'], RS_LECS['NNLO_dl']['c4']
    c3_df, c4_df = RS_LECS['NNLO_df']['c3'], RS_LECS['NNLO_df']['c4']

    # 3a. Exact closed-form analytical 1/Lt coefficients at NNLO (complete in both theories):
    an = {
        'VC_dl': -3*GA**2*c3_dl/(32*np.pi*FPI**4),
        'VC_df': -3*GA**2*c3_df/(32*np.pi*FPI**4) + GA**2*HA**2/(24*np.pi*DEL*FPI**4) + HA**4/(54*np.pi*DEL*FPI**4) - HA**2*c3_df/(6*np.pi*FPI**4),
        'WC_dl': 0.0,
        'WC_df': GA**2*HA**2/(72*np.pi*DEL*FPI**4) - HA**4/(324*np.pi*DEL*FPI**4),
        'VT_dl': 0.0,
        'VT_df': GA**2*HA**2/(96*np.pi*DEL*FPI**4) - HA**4/(432*np.pi*DEL*FPI**4),
        'WT_dl': GA**2*c4_dl/(64*np.pi*FPI**4),
        'WT_df': GA**2*c4_df/(64*np.pi*FPI**4) + GA**2*HA**2/(288*np.pi*DEL*FPI**4) + HA**4/(2592*np.pi*DEL*FPI**4) + c4_df*HA**2/(144*np.pi*FPI**4),
    }
    fL0 = lambda q, m, Lt: np.zeros_like(q); fH0 = lambda q, m, D, Lt: np.zeros_like(q)
    fA0 = lambda q, m, Lt: np.full_like(q, -0.5); fD0 = lambda q, m, D, Lt: np.full_like(q, -np.pi/(2.0*D))
    u = np.array([0.001, 0.002, 0.003, 0.004, 0.005]); qs = np.sqrt(u)
    Vu = np.vstack([np.ones(5), u, u**2, u**3, u**4]).T
    print("  [3a] Exact NNLO 1/Lambda_tilde residual coefficients (q^4/Lt for V_C,W_C; q^2/Lt for V_T,W_T):")
    for th in ['dl', 'df']:
        p = dict(BASE_PARS, Lam_t=1e6, **(RS_LECS['NNLO_dl'] if th == 'dl' else RS_LECS['NNLO_df']))
        a = V_2PE_NLO_dless(qs, p, fn_L=fL0); b = V_2PE_NNLO_dless(qs, p, fn_A=fA0)
        res = [a[i] + b[i] for i in range(6)]
        if th == 'df':
            c = V_2PE_NLO_delta(qs, p, fn_L=fL0, fn_A=fA0, fn_D=fD0, fn_H=fH0)
            d = V_2PE_NNLO_delta(qs, p, fn_L=fL0, fn_D=fD0)
            res = [res[i] + c[i] + d[i] for i in range(6)]
        cf = np.linalg.solve(Vu, np.array(res).T)
        for nm, idx, pwr in [('VC', 0, 2), ('WC', 1, 2), ('VT', 4, 1), ('WT', 5, 1)]:
            assert abs(an[f'{nm}_{th}'] - cf[pwr, idx]) < 1e-5
    print(f"       V_C: dl={an['VC_dl']:+.2f}, df={an['VC_df']:+.2f} GeV^-5 (ratio={an['VC_df']/an['VC_dl']:.3f}x)")
    print(f"       W_C: dl={an['WC_dl']:+.2f}, df={an['WC_df']:+.2f} GeV^-5 | V_T: dl={an['VT_dl']:+.2f}, df={an['VT_df']:+.2f} GeV^-3")
    print(f"       W_T: dl={an['WT_dl']:+.2f}, df={an['WT_df']:+.2f} GeV^-3 (ratio={an['WT_df']/an['WT_dl']:.3f}x) [ALL MATCH < 1e-5]")
    assert abs(an['VC_df']/an['VC_dl'] - 1.8114) < 1e-3 and abs(an['WT_df']/an['WT_dl'] - 1.2882) < 1e-3

    # 3b. Realistic unabsorbed SFR cutoff spreads Lt in [0.6, 1.0] GeV at q = 250 MeV
    #     (NNLO complete in both theories; N3LO Delta-full uses exact published terms only, eta_sat = 0):
    def eval_amp(th, ord_, q_arr, Lt):
        p = dict(BASE_PARS, Lam_t=Lt)
        res = list(V_2PE_NLO_dless(q_arr, p))
        if th == 'df':
            d1 = V_2PE_NLO_delta(q_arr, p); res = [res[i] + d1[i] for i in range(6)]
        if ord_ == 'NLO': return np.array(res)
        lecs = RS_LECS[('NNLO_' if ord_ == 'NNLO' else 'N3LO_') + th]
        p_c = dict(p, **lecs)
        d2 = V_2PE_NNLO_dless(q_arr, p_c); res = [res[i] + d2[i] for i in range(6)]
        if th == 'df':
            d2d = V_2PE_NNLO_delta(q_arr, p_c); res = [res[i] + d2d[i] for i in range(6)]
        if ord_ == 'NNLO': return np.array(res)
        fb = V_2PE_N3LO_fb_rel(q_arr, p, lecs)[:6]
        sp = eval_2loop_from_spec(q_arr, precompute_2loop_spectral(Lt, lecs, p))
        res = [res[i] + fb[i] + sp[i] for i in range(6)]
        return np.array(res)

    def unabs_spread(th, ord_, q_ev=0.250):
        qs4 = np.array([0.002, 0.004, 0.006, q_ev])
        u3 = qs4[:3]**2; M3 = np.vstack([np.ones(3), u3, u3**2]).T
        out_r = []
        for Lt in [0.600, 1.000]:
            v = eval_amp(th, ord_, qs4, Lt)
            cs = np.linalg.solve(M3, v[:, :3].T)
            if ord_ in ('NLO', 'NNLO'):
                r = v[:, 3] - cs[0] - cs[1]*(q_ev**2); r[4:] = v[4:, 3] - cs[0, 4:]
            else:
                r = v[:, 3] - cs[0] - cs[1]*(q_ev**2) - cs[2]*(q_ev**4); r[4:] = v[4:, 3] - cs[0, 4:] - cs[1, 4:]*(q_ev**2)
            out_r.append(r)
        return np.abs(out_r[1] - out_r[0])

    print("  [3b] Realistic unabsorbed SFR spreads |dV(q=250 MeV; Lt in [0.6, 1.0] GeV)| ratio df/dl:")
    for ord_, note in [('NNLO', 'complete'), ('N3LO', 'df incomplete: pub. 2PE only')]:
        sdl, sdf = unabs_spread('dl', ord_), unabs_spread('df', ord_)
        print(f"       {ord_:4s} ({note}): V_C={sdf[0]/sdl[0]:.3f}x, W_C={sdf[1]/sdl[1]:.3f}x, V_T={sdf[4]/sdl[4]:.3f}x, W_T={sdf[5]/sdl[5]:.3f}x")
        if ord_ == 'NNLO':
            assert sdf[0]/sdl[0] > 1.50 and sdf[1]/sdl[1] > 2.20 and sdf[4]/sdl[4] > 1.70 and sdf[5]/sdl[5] > 1.14

    # 3c. Exact KGE18 (1803.09613 Eq. 5.4) momentum-space 2PE 3NF decoupling + Roy-Steiner comparison:
    G1 = (9.0/5.0) * GA
    def AB_eps4_Delta(q2, hA=HA, D=DEL, g1=G1):
        m, f, gA = MPI, FPI, GA
        Dq = D_sfr(q2, m, D, np.inf); Lq = L_sfr(q2, m, np.inf)
        H0 = 1.0 - float(L_sfr(2.0*np.sqrt(D**2 - m**2), m, np.inf))
        lg = np.log(2.0*D / m)
        A = -(gA**2*hA**2/(139968*np.pi**2*D**3*f**6))*(
            81*gA**2*(40*D**4+34*m**4-np.pi*D*m**3-13*D**2*m**2)*(2*m**2+q2**2)
            - 450*gA*g1*(8*D**4+2*m**4-np.pi*D*m**3-5*D**2*m**2)*(2*m**2+q2**2)
            + 36*D*(20*np.pi*hA**2*m**3*(2*m**2+q2**2)-27*(2*D*m**2-D**3)*(m**2+2*q2**2))
            + 25*g1**2*(40*D**4+34*m**4-17*np.pi*D*m**3-13*D**2*m**2)*(2*m**2+q2**2)) \
            + (gA**2*hA**2/(144*np.pi**2*f**6))*D*Dq*(m**2+2*q2**2)*(-2*D**2+2*m**2+q2**2) \
            - (gA**2*hA**2/(144*np.pi**2*f**6))*D*Lq*(m**2+2*q2**2) \
            + (gA**2*hA**2/(139968*np.pi**2*D**3*f**6))*H0*(
                81*gA**2*(40*D**4+34*m**4-47*D**2*m**2)*(2*m**2+q2**2)
                - 450*gA*g1*(8*D**4+2*m**4-7*D**2*m**2)*(2*m**2+q2**2)
                + 25*g1**2*(40*D**4+34*m**4-47*D**2*m**2)*(2*m**2+q2**2)
                - 1944*D**2*(m**2-D**2)*(m**2+2*q2**2)) \
            + (gA**2*hA**2/(34992*np.pi**2*f**6))*D*lg*(m**2*(1620*gA**2-1800*gA*g1+500*g1**2+729)+2*q2**2*(405*gA**2-450*gA*g1+125*g1**2+729))
        B = +(gA**2*hA**2/(279936*np.pi**2*D**3*f**6))*(
            81*gA**2*(58*D**4+34*m**4-np.pi*D*m**3+50*D**2*m**2)
            - 450*gA*g1*(10*D**4+10*m**4-5*np.pi*D*m**3+2*D**2*m**2)
            - 144*hA**2*(-16*D**4+8*m**4-9*np.pi*D*m**3+16*D**2*m**2)
            + 250*D**4*g1**2+850*g1**2*m**4-425*np.pi*D*g1**2*m**3+50*D**2*g1**2*m**2-972*D**2*m**2) \
            - (gA**2*hA**2/(576*np.pi**2*f**6))*D*Dq*(-4*D**2+4*m**2+q2**2) + (gA**2*hA**2/(288*np.pi**2*f**6))*D*Lq \
            - (gA**2*hA**2/(139968*np.pi**2*D**3*f**6))*H0*(
                486*D**4+81*gA**2*(29*D**4+17*m**4+8*D**2*m**2)-450*gA*g1*(5*D**4+5*m**4-4*D**2*m**2)
                - 576*hA**2*(-2*D**4+m**4+D**2*m**2)+125*D**4*g1**2+425*g1**2*m**4-400*D**2*g1**2*m**2-486*D**2*m**2) \
            - (gA**2*hA**2/(139968*np.pi**2*f**6))*D*lg*(2349*gA**2-2250*gA*g1+1152*hA**2+125*g1**2+972)
        return A, B

    q200 = np.array([0.200])
    A10, B10 = AB_eps4_Delta(q200, D=10.0); A100, B100 = AB_eps4_Delta(q200, D=100.0)
    assert A10[0]/A100[0] > 6.0 and B10[0]/B100[0] > 6.0
    def AB_Q3(q2, lc): return (GA**2/(8*FPI**4))*((2*lc['c3']-4*lc['c1'])*MPI**2+lc['c3']*q2**2), (GA**2*lc['c4']/(8*FPI**4))*np.ones_like(q2)
    def AB_Q4(q2):
        Aq = A_sfr(q2, MPI, np.inf)
        return ((GA**4/(256*np.pi*FPI**6))*(Aq*(2*MPI**4+5*MPI**2*q2**2+2*q2**4)+(4*GA**2+1)*MPI**3+2*(GA**2+1)*MPI*q2**2),
               -(GA**4/(256*np.pi*FPI**6))*(Aq*(4*MPI**2+q2**2)+(2*GA**2+1)*MPI))
    A_fm, B_fm = -(GA**2*HA**2/(18*DEL*FPI**4))*(2*MPI**2+q200**2), +(GA**2*HA**2/(36*DEL*FPI**4))*np.ones_like(q200)
    A_dl3, B_dl3 = [AB_Q3(q200, RS_LECS['N3LO_dl'])[i] + AB_Q4(q200)[i] for i in range(2)]
    A_df3, B_df3 = [A_fm + AB_Q3(q200, RS_LECS['N3LO_df'])[0] + AB_Q4(q200)[0] + AB_eps4_Delta(q200)[0],
                    B_fm + AB_Q3(q200, RS_LECS['N3LO_df'])[1] + AB_Q4(q200)[1] + AB_eps4_Delta(q200)[1]]
    print(f"  [3c] KGE18 2PE 3NF (q2=200 MeV, RS): A_N3LO dl={A_dl3[0]:+.2f} vs df={A_df3[0]:+.2f} GeV^-3 ({100*abs(A_df3[0]-A_dl3[0])/abs(A_dl3[0]):.1f}%) | "
          f"B_N3LO dl={B_dl3[0]:+.0f} vs df={B_df3[0]:+.0f} GeV^-5 ({100*abs(B_df3[0]-B_dl3[0])/abs(B_dl3[0]):.1f}%) [PASS]")
    assert abs(A_dl3[0] - (-615.63)) < 0.2 and abs(A_df3[0] - (-567.09)) < 0.2
    assert abs(B_dl3[0] - 5878.0) < 3.0 and abs(B_df3[0] - 5801.0) < 3.0

    # 3d. EXACT coordinate-space momentum-dependent N3LO 2PE 3NF validation against KGE18 Figs. 4-5
    #     in the exact 20-operator basis of Epelbaum et al. (1411.3612 Table I, G1..G19 + G22):
    r1 = 1.0
    rp1 = [np.array([0.,0.,0.]), np.array([r1,0.,0.]), np.array([0.5*r1, 0.5*np.sqrt(3)*r1, 0.])]
    r12, r23, r31 = rp1[0]-rp1[1], rp1[1]-rp1[2], rp1[2]-rp1[0]
    V_dl_tr = V_2PE_3NF_64(r12, r23, r31, -0.75, -4.77, +3.34, gA=1.29, fpi=0.0924, mpi=0.13803)
    sg_kge = precompute_2pe_s_weights(0.293/0.13803, Ns=24)
    V_Q4_k, V_e4_k = build_V2PE_N3LO_64(rp1, sg_kge, gA=1.29, hA=1.34, fpi=0.0924, mpi=0.13803, Delta=0.293, Nt=22)
    c3_fmk, c4_fmk = -4*1.34**2/(9*0.293), +2*1.34**2/(9*0.293)
    V_df_tr = V_2PE_3NF_64(r12, r23, r31, -0.75, -1.26+c3_fmk, +1.60+c4_fmk, gA=1.29, fpi=0.0924, mpi=0.13803)
    Os22 = build_KGE13_basis_64(rp1)
    Os20_1411 = Os22[:19] + [Os22[21]]  # Exact 1411.3612 Table I 20-operator basis
    B20 = np.column_stack([O.ravel() for O in Os20_1411])
    c_dl3 = np.linalg.lstsq(B20, V_dl_tr.ravel(), rcond=None)[0].real
    c_dl4 = np.linalg.lstsq(B20, (V_dl_tr + V_Q4_k).ravel(), rcond=None)[0].real
    c_df4 = np.linalg.lstsq(B20, (V_df_tr + V_Q4_k + V_e4_k).ravel(), rcond=None)[0].real
    rel_dl4 = np.max(np.abs(B20 @ c_dl4 - (V_dl_tr + V_Q4_k).ravel())) / np.max(np.abs(V_dl_tr + V_Q4_k))
    rel_df4 = np.max(np.abs(B20 @ c_df4 - (V_df_tr + V_Q4_k + V_e4_k).ravel())) / np.max(np.abs(V_df_tr + V_Q4_k + V_e4_k))
    nz_df4 = [idx+1 for idx in range(20) if abs(c_df4[idx]) > 1e-6 * np.max(np.abs(c_df4))]
    print(f"  [3d] Exact coordinate-space N3LO 2PE 3NF in 1411.3612 20-op basis (r=1.0 fm, KGE18 Figs. 4-5):")
    print(f"       Projection rel_resid: dl_N3LO={rel_dl4:.2e}, df_N3LO={rel_df4:.2e}; nonzero ops={nz_df4}")
    print("       " + " | ".join([f"F{i}: dl3={c_dl3[i-1]:+.2f}, dl4={c_dl4[i-1]:+.2f}, df4={c_df4[i-1]:+.2f}" for i in [4, 6, 15, 16]]))
    print("       " + " | ".join([f"F{i}: dl3={c_dl3[i-1]:+.2f}, dl4={c_dl4[i-1]:+.2f}, df4={c_df4[i-1]:+.2f}" for i in [17, 18, 19, 20]]))
    assert rel_dl4 < 1e-13 and rel_df4 < 1e-13 and nz_df4 == [4, 6, 15, 16, 17, 18, 19, 20]
    assert abs(c_dl4[17] - 1.23) < 0.05 and abs(c_df4[17] - 1.58) < 0.05  # F18 exact loop benchmark
    assert c_dl3[5] > 8.0 and c_dl4[5] < 0.0 and c_df4[15] > 35.0 and c_dl4[18] > 4.0 and c_df4[18] > 8.0
    print(f"  Suite 3 completed in {time.time() - t0:.2f}s.\n")

# ==============================================================================
# SUITE 4: 2107.06452 VALIDATION + CONVERGED RKE18 NN FITS + MULTI-START STABILITY
#          + FULL LEC TABLES + EKM CUTOFF/SFR SPREADS + BUQEYE Lambda_b
# ==============================================================================
def run_suite_4():
    t0 = time.time()
    print("=" * 100)
    print("SUITE 4: 2107.06452 VALIDATION + CONVERGED RKE18 NN FITS + MULTI-START STABILITY + LECS + BUQEYE")
    print("=" * 100)

    # 4a. Exact validation against ALL FOUR published potentials of Nosyk-Entem-Machleidt (2107.06452):
    bp_21 = {'mpic':0.1395702,'mpi0':0.1349766,'mpi':0.1380390,'Mp':0.9382720,'Mn':0.9395654,'MN':0.9389183,
             'Delta':0.2930817,'gA':1.289,'hA':1.400,'fpi':0.0922,'c1':-0.74,'c2':-0.49,'c3':-0.65,'c4':+0.96}
    mods_21 = {
        'DeltaNNLO(450)_GO': dict(Lam=0.450,Lam_t=0.700,style='GO',n_all=3.0,Ct_1S0=-0.340114e4,Ct_3S1=-0.253950e4,C_1S0=2.526636e4,C_3S1=0.964990e4,C_3SD1=0.445743e4,C_1P1=-0.219498e4,C_3P0=0.671908e4,C_3P1=-0.915398e4,C_3P2=-0.895405e4),
        'DeltaNNLO(394)_GO': dict(Lam=0.394,Lam_t=0.700,style='GO',n_all=4.0,Ct_1S0=-0.339250e4,Ct_3S1=-0.259839e4,C_1S0=2.505389e4,C_3S1=1.002189e4,C_3SD1=0.452523e4,C_1P1=-0.387960e4,C_3P0=0.700499e4,C_3P1=-0.964856e4,C_3P2=-0.883122e4),
        'DeltaNNLO(450)_Rf': dict(Lam=0.450,Lam_t=0.650,style='Rf',n_all=2.0,Ct_1S0=-0.32778548e4,Ct_3S1=-0.22116035e4,C_1S0=2.238414e4,C_3S1=0.760000e4,C_3SD1=0.370000e4,C_1P1=0.027506e4,C_3P0=0.858000e4,C_3P1=-0.843000e4,C_3P2=-0.740000e4),
        'DeltaNNLO(394)_Rf': dict(Lam=0.394,Lam_t=0.650,style='Rf',n_all=2.0,Ct_1S0=-0.32798615e4,Ct_3S1=-0.23998011e4,C_1S0=2.180000e4,C_3S1=0.870000e4,C_3SD1=0.435000e4,C_1P1=0.027506e4,C_3P0=0.892000e4,C_3P1=-0.843000e4,C_3P2=-0.755000e4),
    }
    refs_21 = {
        'DeltaNNLO(450)_GO': dict(B_d=2.233403,r_str=1.986,Q=0.268,P_D=3.12,P11=-8.07,P30=13.07,P32=7.68,S31=59.00,eps1=0.78),
        'DeltaNNLO(394)_GO': dict(B_d=2.227450,r_str=1.988,Q=0.267,P_D=2.97,P11=-6.56,P30=12.37,P32=7.29,S31=59.00,eps1=0.59),
        'DeltaNNLO(450)_Rf': dict(B_d=2.224575,r_str=1.969,Q=0.272,P_D=4.16,P11=-9.65,P30=11.30,P32=6.01,S31=62.79,eps1=2.60),
        'DeltaNNLO(394)_Rf': dict(B_d=2.224575,r_str=1.969,Q=0.267,P_D=3.49,P11=-9.81,P30=10.80,P32=6.07,S31=63.19,eps1=2.96),
    }
    def build_21(p_all, J, I, md):
        pars = dict(bp_21, Lam_t=md['Lam_t']); Lam = md['Lam']; MN = pars['MN']
        E = np.sqrt(MN**2 + p_all**2); mr = (1.0/(2*np.pi)**3)*np.sqrt(MN/E[:,None])*np.sqrt(MN/E[None,:])
        pp, p = p_all[:,None], p_all[None,:]
        rf = lambda n: np.exp(-(pp/Lam)**(2*n) - (p/Lam)**(2*n))
        pw1 = partial_wave_project_grid(p_all, J, I, lambda q,p1,p2,z,Iv: (np.zeros_like(q),np.zeros_like(q),V_1PE_np(q,Iv,pars),np.zeros_like(q),np.zeros_like(q)))
        def v2(q,p1,p2,z,Iv):
            tf = 4.0*Iv - 3.0
            a,b,c,d = V_2PE_NLO_dless(q,pars), V_2PE_NLO_delta(q,pars), V_2PE_NNLO_dless(q,pars), V_2PE_NNLO_delta(q,pars)
            return ((a[0]+b[0]+c[0]+d[0])+tf*(a[1]+b[1]+c[1]+d[1]), (a[2]+b[2]+c[2]+d[2])+tf*(a[3]+b[3]+c[3]+d[3]),
                    (a[4]+b[4]+c[4]+d[4])+tf*(a[5]+b[5]+c[5]+d[5]), np.zeros_like(q), np.zeros_like(q))
        pw2 = partial_wave_project_grid(p_all, J, I, v2)
        f1 = rf(4.0 if md['style']=='Rf' else md['n_all']); f2 = rf(2.0 if md['style']=='Rf' else md['n_all'])
        out = {k: mr*(f1*pw1[k] + f2*pw2[k]) for k in pw1}
        fc = lambda n: rf(n if md['style']=='Rf' else md['n_all'])
        if J == 0 and I == 1:
            out['S0'] += mr*(fc(2)*md['Ct_1S0'] + fc(2)*md['C_1S0']*(pp**2+p**2))
            out['22'] += mr*fc(2)*md['C_3P0']*(pp*p)
        elif J == 1 and I == 0:
            out['11'] += mr*(fc(3)*md['Ct_3S1'] + fc(2)*md['C_3S1']*(pp**2+p**2))
            out['12'] += mr*fc(2)*md['C_3SD1']*(p**2); out['21'] += mr*fc(2)*md['C_3SD1']*(pp**2)
            out['S0'] += mr*fc(2)*md['C_1P1']*(pp*p)
        elif J == 2 and I == 1:
            out['11'] += mr*fc(2.5)*md['C_3P2']*(pp*p)
        return out

    pg64, wg64 = make_k_grid(N=64, scale=0.40)
    p50, p150 = Tlab_to_pcm(50.0), Tlab_to_pcm(150.0)
    max_dBd, max_dph = 0.0, 0.0
    for nm, md in mods_21.items():
        ref = refs_21[nm]
        pw_d = build_21(pg64, 1, 0, md)
        deu = solve_deuteron(pg64, wg64, pw_d['11'], pw_d['12'], pw_d['21'], pw_d['22'], bp_21['MN'])
        pa50, pa150 = np.append(pg64, p50), np.append(pg64, p150)
        p10 = build_21(pa50, 1, 0, md); p01 = build_21(pa50, 0, 1, md); p21 = build_21(pa50, 2, 1, md); p15 = build_21(pa150, 1, 0, md)
        d1P1, _ = solve_K_uncoupled(p50, pg64, wg64, p10['S0'], bp_21['MN'])
        d3S1, _, _, _ = solve_K_coupled(p50, pg64, wg64, p10['11'], p10['12'], p10['21'], p10['22'], bp_21['MN'])
        d3P0, _ = solve_K_uncoupled(p50, pg64, wg64, p01['22'], bp_21['MN'])
        d3P2, _, _, _ = solve_K_coupled(p50, pg64, wg64, p21['11'], p21['12'], p21['21'], p21['22'], bp_21['MN'])
        _, _, ep1, _ = solve_K_coupled(p150, pg64, wg64, p15['11'], p15['12'], p15['21'], p15['22'], bp_21['MN'])
        max_dBd = max(max_dBd, abs(deu['B_d'] - ref['B_d']))
        max_dph = max(max_dph, abs(d1P1-ref['P11']), abs(d3P0-ref['P30']), abs(d3P2-ref['P32']), abs(d3S1-ref['S31']), abs(ep1-ref['eps1']))
        assert abs(deu['r_str'] - ref['r_str']) <= 0.002 and abs(deu['Q'] - ref['Q']) <= 0.002 and abs(deu['P_D'] - ref['P_D']) <= 0.02
    print(f"  [4a] 2107.06452 benchmark (ALL 4 potentials): max|dB_d|={max_dBd*1e6:.1f} eV, max|d(phase)|={max_dph:.4f} deg [PASS]")
    assert max_dBd < 1e-5 and max_dph < 0.01

    # 4b. Subtracted N3LO football dispersion integral sign self-test:
    q_chk = np.array([0.005, 0.010, 0.015, 0.020, 0.250])
    p_chk = dict(BASE_PARS, Lam_t=0.700); lc = RS_LECS['N3LO_dl']
    vc_disp = V_2PE_N3LO_fb_rel(q_chk, p_chk, lc)[0] - (3*BASE_PARS['gA']**4/(128*np.pi*BASE_PARS['fpi']**4*MN_G))*(BASE_PARS['mpi']**5/(2*(4*BASE_PARS['mpi']**2+q_chk**2))+(2*BASE_PARS['mpi']**2+q_chk**2)*(q_chk**2-BASE_PARS['mpi']**2)*A_sfr(q_chk, BASE_PARS['mpi'], 0.700))
    w2c = 4*BASE_PARS['mpi']**2 + q_chk**2
    vc_raw = (3/(16*np.pi**2*BASE_PARS['fpi']**4))*(((lc['c2']/6)*w2c+lc['c3']*(2*BASE_PARS['mpi']**2+q_chk**2)-4*lc['c1']*BASE_PARS['mpi']**2)**2+(lc['c2']**2/45)*w2c**2)*L_sfr(q_chk, BASE_PARS['mpi'], 0.700)
    u4 = q_chk[:4]**2; cs4 = np.linalg.solve(np.vstack([np.ones(4), u4, u4**2, u4**3]).T, vc_raw[:4])
    vc_sub_ref = vc_raw[4] - (cs4[0] + cs4[1]*q_chk[4]**2 + cs4[2]*q_chk[4]**4)
    fb_rel_err = abs(vc_disp[4] - vc_sub_ref) / abs(vc_sub_ref)
    print(f"  [4b] Subtracted N3LO football dispersion integral sign check: rel_err = {fb_rel_err:.2e} [PASS]")
    assert fb_rel_err < 1e-4

    # 4c. Run ALL consistent-regulator NN fits in parallel:
    #     - 24 main RKE18 canonical models (LO..N3LO, dless & dfull, Lam=450,500,550; multi_start=True on all 6 N3LO)
    #     - 18 SFR-variation RKE18 models (NLO..N3LO, Lam=500, Lt=650,700,1000)
    #     - 6 RKE18 alternative minimal-basis N3LO models (Lam=450,500,550; off-shell ambiguity check)
    #     - 1 nucleonic 2-loop d_i diagnostic (dfull N3LO(500) with d_i^dl in nucleonic 2-loop; NOT a bound on missing Delta loops)
    #     - 6 old redundant 8-param N3LO diagnostic fits (160 evals vs 2000 evals at Lam=450,500,550 for dless/dfull)
    ORDERS = ['LO', 'NLO', 'NNLO', 'N3LO']; LAMS = [0.450, 0.500, 0.550]
    jobs = []
    for th in ['dless', 'dfull']:
        for ord_ in ORDERS:
            for Lam in LAMS:
                jobs.append(('main', (th, ord_, Lam), dict(theory=th, order=ord_, Lam=Lam, Lam_t=0.700, basis='rke18', multi_start=(ord_=='N3LO'))))
        for ord_ in ['NLO', 'NNLO', 'N3LO']:
            for Lt in [0.650, 0.700, 1.000]:
                jobs.append(('sfr', (th, ord_, Lt), dict(theory=th, order=ord_, Lam=0.500, Lam_t=Lt, basis='rke18', multi_start=False)))
        for Lam in LAMS:
            jobs.append(('alt', (th, Lam), dict(theory=th, order='N3LO', Lam=Lam, Lam_t=0.700, basis='rke18_alt', multi_start=False)))
    jobs.append(('diag_2loop', 'dfull_dl2l_500', dict(theory='dfull', order='N3LO', Lam=0.500, Lam_t=0.700, basis='rke18', use_dless_2loop_diag=True)))
    # Reproduce reviewer's exact old 8-param 160-eval vs 2000-eval diagnostic (matching #11803's eta_sat=1.0 for dfull):
    for th in ['dless', 'dfull']:
        for Lam in LAMS:
            jobs.append(('old160',  (th, Lam), dict(theory=th, order='N3LO', Lam=Lam, Lam_t=0.700, basis='old_8param', old_max_nfev=160,  use_dless_2loop_diag=(th=='dfull'))))
            jobs.append(('old2000', (th, Lam), dict(theory=th, order='N3LO', Lam=Lam, Lam_t=0.700, basis='old_8param', old_max_nfev=2000, use_dless_2loop_diag=(th=='dfull'))))

    results, sfr_var, alt_res, diag_2l, old160, old2000 = {}, {}, {}, {}, {}, {}
    with ProcessPoolExecutor(max_workers=24) as ex:
        for kind, key, val in ex.map(_fit_worker, jobs):
            if kind == 'main': results[key] = val
            elif kind == 'sfr': sfr_var[key] = val
            elif kind == 'alt': alt_res[key] = val
            elif kind == 'diag_2loop': diag_2l[key] = val
            elif kind == 'old160': old160[key] = val
            elif kind == 'old2000': old2000[key] = val

    SP_WAVES = ['1S0', '3S1', '3D1', 'eps1', '1P1', '3P0', '3P1', '3P2']
    D_WAVES  = ['1D2', '3D2', '3D3', 'eps2']
    FG_WAVES = ['1F3', '3F2', '3F3', '3F4', '3G3', 'eps3']
    ALL_WAVES = SP_WAVES + D_WAVES + FG_WAVES
    def rms_err(pw, waves, sl): return float(np.sqrt(np.mean(np.concatenate([pw[w][sl] - EMP_PH[w][sl] for w in waves])**2)))

    # Strict convergence & physical-branch audit on ALL 48 RKE18 models (24 main + 18 sfr + 6 alt):
    for k, (lecs, deu, pw, dg) in list(results.items()) + list(sfr_var.items()) + list(alt_res.items()):
        for ch_nm, st in dg['statuses'].items():
            assert st > 0, f"Unconverged channel {ch_nm} in {k}: status={st}"
        assert dg['nb_1S0'] == 0 and dg['nb_3SD1'] == 1
        assert abs(deu['B_d'] - 2.224575) < 0.002
        ord_ = k[1] if len(k) == 3 else 'N3LO'
        r_sp = rms_err(pw, SP_WAVES, slice(0, 8))
        lim = 15.0 if ord_ == 'LO' else (4.0 if ord_ in ('NLO', 'NNLO') else 1.5)
        assert r_sp < lim, f"Large S+P RMS {r_sp:.3f} in {k}"
    print(f"  [4c] ALL 48 RKE18 minimal-basis models converged cleanly (status > 0 on EVERY channel, nb_1S0=0, nb_3SD1=1) [PASS]")

    # Print Multi-Start Stability Table (Reviewer Point 1):
    print(f"\n  --- Table 4.0: Multi-Start Stability Audit on ALL 6 N3LO RKE18 Models (5 starts per channel, no ridge) ---")
    print(f"  {'Model':16s} | {'1S0 ok (max_rel, sec/best)':>26s} | {'3SD1 ok (max_rel, nfev, cost)':>31s} | {'3PF2 ok (max_rel)':>19s} | {'W_min(1S,3S)':>14s}")
    for th in ['dless', 'dfull']:
        for Lam in LAMS:
            _, deu, _, dg = results[(th, 'N3LO', Lam)]
            m1, m3, mp = dg['multi_start']['1S0'], dg['multi_start']['3SD1'], dg['multi_start']['3PF2']
            lbl = f"{th}_N3LO({int(Lam*1000)})"
            sr1 = f"{m1['min_sec_cost']/m1['cost']:.1f}x" if m1['min_sec_cost'] is not None else "none"
            print(f"  {lbl:16s} | {m1['n_ok']}/{m1['n_tot']} ({m1['max_rel']:.2e}, {sr1:>5s})       | "
                  f"{m3['n_ok']}/{m3['n_tot']} ({m3['max_rel']:.2e}, {dg['nfevs']['3SD1']:3d}, {m3['cost']:6.3f})    | "
                  f"{mp['n_ok']}/{mp['n_tot']} ({mp['max_rel']:.2e})     | ({dg['weinberg_min_1S0']:+5.2f},{dg['weinberg_min_3SD1']:+5.2f})")
            for m_ch in (m1, m3, mp):
                assert m_ch['n_ok'] >= 4 and m_ch['max_rel'] < 5e-4
                if m_ch['min_sec_cost'] is not None:
                    assert m_ch['min_sec_cost'] > 5.0 * m_ch['cost'], f"Competing low-cost basin in {lbl}: {m_ch}"

    # Print ALL Fitted LECs (Reviewer Point 1: "fitted constants reported"):
    print(f"\n  --- Table 4.1: Fitted S- and P/D-Wave Contact LECs (GeV^-2n, RKE18 canonical minimal basis, Lam_t=700 MeV) ---")
    print("  [LO-NNLO S- & P-wave LECs x 1e-4]:")
    print(f"  {'Model':16s} | {'Ct_1S0':>8s} {'C_1S0':>8s} | {'Ct_3S1':>8s} {'C_3S1':>8s} {'C_3SD1':>8s} | {'C_1P1':>8s} {'C_3P0':>8s} {'C_3P1':>8s} {'C_3P2':>8s}")
    for th in ['dless', 'dfull']:
        for ord_ in ['LO', 'NLO', 'NNLO']:
            for Lam in LAMS:
                lc = results[(th, ord_, Lam)][0]
                g = lambda k: f"{lc[k]/1e4:+8.4f}" if k in lc else f"{'---':>8s}"
                print(f"  {th+'_'+ord_+'('+str(int(Lam*1000))+')':16s} | {g('Ct_1S0')} {g('C_1S0')} | {g('Ct_3S1')} {g('C_3S1')} {g('C_3SD1')} | {g('C_1P1')} {g('C_3P0')} {g('C_3P1')} {g('C_3P2')}")

    print("\n  [N3LO RKE18 Canonical 21-Contact LECs x 1e-4 (Dh_1S0 = Dh_3S1 = Dh_3SD1 = 0 identically)]:")
    print(f"  {'Model':16s} | {'Ct_1S0':>8s} {'C_1S0':>8s} {'D_1S0':>8s} | {'Ct_3S1':>8s} {'C_3S1':>8s} {'C_3SD1':>8s} {'D_3S1':>8s} {'D_3SD1':>8s} {'D_3D1':>8s}")
    for th in ['dless', 'dfull']:
        for Lam in LAMS:
            lc = results[(th, 'N3LO', Lam)][0]
            print(f"  {th+'_N3LO('+str(int(Lam*1000))+')':16s} | {lc['Ct_1S0']/1e4:+8.4f} {lc['C_1S0']/1e4:+8.4f} {lc['D_1S0']/1e4:+8.3f} | "
                  f"{lc['Ct_3S1']/1e4:+8.4f} {lc['C_3S1']/1e4:+8.4f} {lc['C_3SD1']/1e4:+8.4f} {lc['D_3S1']/1e4:+8.3f} {lc['D_3SD1']/1e4:+8.3f} {lc['D_3D1']/1e4:+8.3f}")
    print(f"  {'Model':16s} | {'C_1P1':>7s} {'D_1P1':>7s} {'C_3P0':>7s} {'D_3P0':>7s} {'C_3P1':>7s} {'D_3P1':>7s} {'C_3P2':>7s} {'D_3P2':>7s} {'D_3PF2':>7s} {'D_1D2':>7s} {'D_3D2':>7s} {'D_3D3':>7s}")
    for th in ['dless', 'dfull']:
        for Lam in LAMS:
            lc = results[(th, 'N3LO', Lam)][0]
            ks = ['C_1P1','D_1P1','C_3P0','D_3P0','C_3P1','D_3P1','C_3P2','D_3P2','D_3PF2','D_1D2','D_3D2','D_3D3']
            print(f"  {th+'_N3LO('+str(int(Lam*1000))+')':16s} | " + " ".join(f"{lc[k]/1e4:+7.3f}" for k in ks))

    # Print Phase-Shift RMS & Deuteron Table (note: dfull_N3LO* is incomplete!):
    print(f"\n  --- Table 4.2: Phase-Shift RMS (deg) & Deuteron (Lam=500, Lam_t=700 MeV; dfull_N3LO* = incomplete 2NF) ---")
    print(f"  {'Model':13s} | {'S+P(<=200)':>10s} {'D(<=200)':>9s} {'F+G(<=250)':>10s} {'All(250)':>9s} | {'A_S':>6s} {'eta':>6s} {'r_str':>6s} {'Q':>6s} {'P_D%':>5s}")
    for th in ['dless', 'dfull']:
        for ord_ in ORDERS:
            _, deu, pw, _ = results[(th, ord_, 0.500)]
            tag = (th+'_'+ord_+('*' if (th=='dfull' and ord_=='N3LO') else ''))
            print(f"  {tag:13s} | {rms_err(pw,SP_WAVES,slice(0,8)):10.3f} {rms_err(pw,D_WAVES,slice(0,8)):9.3f} "
                  f"{rms_err(pw,FG_WAVES,slice(3,9)):10.3f} {rms_err(pw,ALL_WAVES,slice(8,9)):9.3f} | "
                  f"{deu['A_S']:6.4f} {deu['eta']:6.4f} {deu['r_str']:6.3f} {deu['Q']:6.3f} {deu['P_D']:5.2f}")
    # Nucleonic 2-loop d_i sensitivity diagnostic (explicitly NOT a bound on missing finite-Delta 2-loop/1/M_N Delta!):
    _, deu_d2, pw_d2, _ = diag_2l['dfull_dl2l_500']
    _, deu_df, pw_df, _ = results[('dfull', 'N3LO', 0.500)]
    print(f"  Nucleonic 2-loop d_i sensitivity (d_i^df vs d_i^dl ONLY; NOT a bound on missing finite-Delta loops):")
    print(f"    S+P RMS: {rms_err(pw_df,SP_WAVES,slice(0,8)):.4f} vs {rms_err(pw_d2,SP_WAVES,slice(0,8)):.4f} deg | "
          f"D RMS: {rms_err(pw_df,D_WAVES,slice(0,8)):.4f} vs {rms_err(pw_d2,D_WAVES,slice(0,8)):.4f} deg | "
          f"P_D: {deu_df['P_D']:.2f}% vs {deu_d2['P_D']:.2f}%")

    # Old redundant 8-param diagnostic summary (reproducing Reviewer Point 1):
    print(f"\n  --- Diagnostic: Old Redundant 8-Param 3S1-3D1 Basis (max_nfev=160 vs max_nfev=2000) ---")
    for th in ['dless', 'dfull']:
        s160 = [old160[(th, L)][3]['statuses']['3SD1'] for L in LAMS]
        n160 = [old160[(th, L)][3]['nfevs']['3SD1'] for L in LAMS]
        s2k  = [old2000[(th, L)][3]['statuses']['3SD1'] for L in LAMS]
        pd160 = [old160[(th, L)][1]['P_D'] for L in LAMS]
        pd2k  = [old2000[(th, L)][1]['P_D'] for L in LAMS]
        print(f"    {th:5s}: 160-eval statuses={s160} (nfev={n160}), P_D%={[round(float(x),2) for x in pd160]} | "
              f"2000-eval statuses={s2k}, P_D%={[round(float(x),2) for x in pd2k]}")
        assert sum(s == 0 for s in s160) >= 2, "Expected old 160-eval fits to hit max_nfev limit"

    # Table 4.3: EKM vs cutoff & SFR spreads:
    def ekm_errors(y0, y2, y3, y4, p_GeV, Lb=0.600, mpi_eff=0.200):
        Q = max(p_GeV, mpi_eff) / Lb
        d0, d2, d3, d4 = abs(y0), abs(y2-y0), abs(y3-y2), abs(y4-y3)
        return {'LO': Q**2*d0, 'NLO': max(Q**3*d0, Q*d2), 'NNLO': max(Q**4*d0, Q**2*d2, Q*d3), 'N3LO': max(Q**5*d0, Q**3*d2, Q**2*d3, Q*d4)}
    for set_nm, wl, el in [("ALL 18 WAVES", ALL_WAVES, [5,6,7]), ("D+F+G WAVES", D_WAVES+FG_WAVES, [5,6,7])]:
        print(f"\n  --- Table 4.3 ({set_nm}, 100-200 MeV): dLam/EKM & dLt/EKM (dfull_N3LO* incomplete) ---")
        for th in ['dless', 'dfull']:
            for ord_ in ['NLO', 'NNLO', 'N3LO']:
                ekms, dlams, dlts = [], [], []
                for w in wl:
                    for ie in el:
                        yo = [results[(th, o, 0.500)][2][w][ie] for o in ORDERS]
                        ekms.append(ekm_errors(*yo, P_ON_LIST[ie])[ord_])
                        yl = [results[(th, ord_, L)][2][w][ie] for L in LAMS]
                        yt = [sfr_var[(th, ord_, Lt)][2][w][ie] for Lt in [0.650, 0.700, 1.000]]
                        dlams.append(max(yl)-min(yl)); dlts.append(max(yt)-min(yt))
                re, rl, rt = [np.sqrt(np.mean(np.array(x)**2)) for x in (ekms, dlams, dlts)]
                tag = th+'_'+ord_+('*' if (th=='dfull' and ord_=='N3LO') else '')
                print(f"    {tag:12s}: RMS(EKM)={re:.3f}, dLam/EKM={rl/re:.3f}, dLt/EKM={rt/re:.3f}")
                if set_nm == "D+F+G WAVES" and ord_ == 'NNLO' and th == 'dfull':
                    assert rt/re > 4.0

    # Table 4.4: BUQEYE Bayesian Breakdown Scale Lambda_b (1904.10581 Eq. B15):
    def buqeye_post(th, wl, el, ords, Lam=0.500, mpi_eff=0.200, nu0=1.0, tau0=1.0):
        Lb_g = np.linspace(0.250, 1.500, 501)
        lp = np.zeros_like(Lb_g); cn_o = {n: [] for n in ords}
        for w in wl:
            for ie in el:
                y0, y2, y3, y4 = [results[(th, o, Lam)][2][w][ie] for o in ORDERS]
                yref = max(abs(y0), abs(y4), 0.5)
                delts = {2: y2-y0, 3: y3-y2, 4: y4-y3}
                fp = max(P_ON_LIST[ie], mpi_eff); Qg = fp / Lb_g
                nui = nu0 + len(ords); sc2 = np.zeros_like(Lb_g); slQ = np.zeros_like(Lb_g)
                for n in ords:
                    sc2 += (delts[n]/(yref*Qg**n))**2; slQ += n*np.log(Qg)
                    cn_o[n].append(delts[n]/(yref*(fp/0.600)**n))
                lp += -0.5*nui*np.log((nu0*tau0**2 + sc2)/nui) - slQ
        lp -= np.max(lp); post = np.exp(lp); post /= np.trapezoid(post, Lb_g)
        cdf = np.concatenate([[0.0], np.cumsum(0.5*(post[:-1]+post[1:])*np.diff(Lb_g))])
        return (1000*np.interp(0.50, cdf, Lb_g), 1000*np.interp(0.16, cdf, Lb_g), 1000*np.interp(0.84, cdf, Lb_g),
                float(np.sqrt(np.mean(np.concatenate([cn_o[n] for n in ords])**2))))

    print(f"\n  --- Table 4.4: BUQEYE Bayesian Breakdown Scale Lambda_b (MeV) & c_bar (Lam=500; N3LO dfull* incomplete) ---")
    for sub, wl, el in [("ALL 18", ALL_WAVES, [4,5,6,7]), ("S+P+D", SP_WAVES+D_WAVES, [4,5,6,7]), ("F+G", FG_WAVES, [5,6,7,8])]:
        for lbl, ords in [("NNLO(2,3)", (2,3)), ("N3LO*(2,3,4)", (2,3,4))]:
            dl_b = buqeye_post('dless', wl, el, ords); df_b = buqeye_post('dfull', wl, el, ords)
            print(f"    {sub:6s} {lbl:12s} | dless={dl_b[0]:4.0f}[{dl_b[1]:4.0f},{dl_b[2]:4.0f}] (c={dl_b[3]:.2f}) | "
                  f"dfull={df_b[0]:4.0f}[{df_b[1]:4.0f},{df_b[2]:4.0f}] (c={df_b[3]:.2f})")
            if sub == "ALL 18" and lbl == "NNLO(2,3)":
                assert df_b[0] - dl_b[0] > 140.0  # Complete NNLO: strong Delta-full advantage

    print(f"  Suite 4 completed in {time.time() - t0:.2f}s.\n")
    return dict(main=results, alt=alt_res, old160=old160, old2000=old2000)

# ==============================================================================
# SUITE 5: 5-CHANNEL FADDEEV 3H BENCHMARKS + EXACT N3LO 2PE 3NF + REVISED RING 3NF
# ==============================================================================
def _build_chiral_2nf_fad(p_grid, th, ord_, Lam, lecs_d, use_dless_2loop_diag=False):
    op = make_long_range_op(th, ord_, Lam_t=0.700, use_dless_2loop_diag=use_dless_2loop_diag)
    pref = minrel_mat(p_grid) * reg_mat(p_grid, Lam, n_exp=2.0)
    pp, p = p_grid[:, None], p_grid[None, :]
    pw01 = partial_wave_project_grid(p_grid, 0, 1, op)
    pw10 = partial_wave_project_grid(p_grid, 1, 0, op)
    V1S0, V11, V12, V21, V22 = pref*pw01['S0'], pref*pw10['11'], pref*pw10['12'], pref*pw10['21'], pref*pw10['22']
    V1S0 += pref*lecs_d['Ct_1S0']; V11 += pref*lecs_d['Ct_3S1']
    if ord_ in ('NLO', 'NNLO', 'N3LO'):
        V1S0 += pref*lecs_d['C_1S0']*(pp**2 + p**2); V11 += pref*lecs_d['C_3S1']*(pp**2 + p**2)
        V12 += pref*lecs_d['C_3SD1']*(p**2); V21 += pref*lecs_d['C_3SD1']*(pp**2)
    if ord_ == 'N3LO':
        V1S0 += pref*(lecs_d['Dh_1S0']*(pp**4+p**4) + lecs_d['D_1S0']*(pp**2*p**2))
        V11  += pref*(lecs_d['Dh_3S1']*(pp**4+p**4) + lecs_d['D_3S1']*(pp**2*p**2))
        V12  += pref*(lecs_d['Dh_3SD1']*(p**4) + lecs_d['D_3SD1']*(pp**2*p**2))
        V21  += pref*(lecs_d['Dh_3SD1']*(pp**4) + lecs_d['D_3SD1']*(pp**2*p**2))
        V22  += pref*(lecs_d['D_3D1']*(pp**2*p**2))
    return V1S0, V11, V12, V21, V22

def _j_sph(L, x):
    xs = np.where(np.abs(x) < 1e-6, 1e-6, x)
    if L == 0: return np.where(np.abs(x) < 1e-6, 1.0 - x**2/6.0, np.sin(xs)/xs)
    return np.where(np.abs(x) < 1e-6, x**2/15.0 - x**4/210.0, (3.0/xs**3 - 1.0/xs)*np.sin(xs) - (3.0/xs**2)*np.cos(xs))

def compute_3nf_expectations_in_3H_multi(solver, Psi_dict, R0_list=(0.9, 1.0, 1.1, 1.2),
                                         R0_scs=(0.8, 0.9, 1.0), Nr=10, Nrho=10, Nth=5, Nt=18, Ns=22):
    """Evaluate 3NF expectations simultaneously on multiple 3H wave functions (single pass over 3NF matrices)."""
    xr, wr = np.polynomial.legendre.leggauss(Nr)
    r_fm = 0.5*(6.5 - 0.15)*(xr + 1.0) + 0.15; w_r = 0.5*(6.5 - 0.15)*wr
    xrh, wrh = np.polynomial.legendre.leggauss(Nrho)
    rho_fm = 0.5*(6.5 - 0.15)*(xrh + 1.0) + 0.15; w_rho = 0.5*(6.5 - 0.15)*wrh
    xt, wt = np.polynomial.legendre.leggauss(Nth)
    cos_th = 0.5*(xt + 1.0); w_th = 0.5*wt

    r_G, rho_G = r_fm / HBARC_G, rho_fm / HBARC_G
    wp2, wq2 = solver.wp*(solver.p**2), solver.wq*(solver.q**2)
    J_p = {0: _j_sph(0, r_G[:,None]*solver.p[None,:])*wp2[None,:], 2: _j_sph(2, r_G[:,None]*solver.p[None,:])*wp2[None,:]}
    J_q = {0: _j_sph(0, rho_G[:,None]*solver.q[None,:])*wq2[None,:], 2: _j_sph(2, rho_G[:,None]*solver.q[None,:])*wq2[None,:]}
    pref = (2.0/np.pi) * r_G[:, None] * rho_G[None, :] / HBARC_G

    B64 = np.zeros((5, Nth, 64), dtype=complex)
    for ith, ct in enumerate(cos_th):
        th_r = np.arccos(np.clip(ct, -1.0, 1.0))
        for a, ch in enumerate(CHANNELS_5):
            B64[a, ith, :] = np.kron(eval_channel_ket_spin_ang(a, th_r, 0.0, 0.0, 0.0, 1), _ISO_VEC[ch['t']])

    w_pq = wp2[:, None] * wq2[None, :]
    Phi64_map = {}; norm_p5_map = {}; norm_r_map = {k: 0.0 for k in Psi_dict}
    for wf_k, Psi_pq in Psi_dict.items():
        u_r = np.array([pref * (J_p[ch['l']] @ Psi_pq[a] @ J_q[ch['lam']].T) for a, ch in enumerate(CHANNELS_5)])
        Phi64_map[wf_k] = np.einsum('aij,akc->ijkc', u_r, B64, optimize=True)
        norm_p5_map[wf_k] = float(np.sum(w_pq[None, :, :] * (Psi_pq**2)))

    jobs = []; geom = {}
    for ir, rv in enumerate(r_fm):
        for irho, rhov in enumerate(rho_fm):
            for ith, ct in enumerate(cos_th):
                wt_v = 16.0 * np.pi**2 * w_r[ir] * w_rho[irho] * w_th[ith]
                for wf_k in Psi_dict:
                    v64 = Phi64_map[wf_k][ir, irho, ith]
                    norm_r_map[wf_k] += wt_v * np.vdot(v64, v64).real
                st = np.sqrt(max(0.0, 1.0 - ct*ct))
                vec_r = np.array([rv*st, 0.0, rv*ct]); vec_rho = np.array([0.0, 0.0, rhov])
                r23, r12, r31 = vec_r, vec_rho - 0.5*vec_r, -(vec_rho + 0.5*vec_r)
                geom[(ir, irho, ith)] = (np.linalg.norm(r12), np.linalg.norm(r23), np.linalg.norm(r31), wt_v)
                phi_here = {wf_k: Phi64_map[wf_k][ir, irho, ith] for wf_k in Psi_dict}
                jobs.append(((ir, irho, ith), r12, r23, r31, phi_here, Nt))

    sg = precompute_2pe_s_weights(BASE_PARS['Delta']/BASE_PARS['mpi'], Ns=Ns)
    tri_vals = {}
    n_w = min(64, os.cpu_count() or 32)
    with ProcessPoolExecutor(max_workers=n_w, initializer=_init_tri_worker, initargs=(sg,)) as ex:
        for idx_t, out_d in ex.map(_tri_3nf_worker, jobs):
            tri_vals[idx_t] = out_d

    first_wf = next(iter(Psi_dict))
    keys = list(next(iter(tri_vals.values()))[first_wf].keys())
    out_all = {}
    for wf_k in Psi_dict:
        np5 = norm_p5_map[wf_k]; nr = norm_r_map[wf_k]
        res_R0 = {}
        for R0 in R0_list:
            sums = {k: 0.0 for k in keys}
            for idx_t, (d12, d23, d31, wt_v) in geom.items():
                f_reg = (1.0 - np.exp(-(d12/R0)**4)) * (1.0 - np.exp(-(d23/R0)**4)) * (1.0 - np.exp(-(d31/R0)**4))
                we = wt_v * f_reg / np5
                tv = tri_vals[idx_t][wf_k]
                for k in keys: sums[k] += we * tv[k]
            res_R0[R0] = sums
        res_scs = {}
        for R0 in R0_scs:
            sums = {k: 0.0 for k in keys}
            for idx_t, (d12, d23, d31, wt_v) in geom.items():
                f_reg = ((1.0 - np.exp(-(d12/R0)**2))**6) * ((1.0 - np.exp(-(d23/R0)**2))**6) * ((1.0 - np.exp(-(d31/R0)**2))**6)
                we = wt_v * f_reg / np5
                tv = tri_vals[idx_t][wf_k]
                for k in keys: sums[k] += we * tv[k]
            res_scs[R0] = sums
        out_all[wf_k] = (nr, np5, res_R0, res_scs)
    return out_all

def run_suite_5(suite4_out):
    t0 = time.time()
    print("=" * 100)
    print("SUITE 5: 5-CHANNEL FADDEEV 3H BENCHMARKS + EXACT N3LO 2PE 3NF + REVISED EQUAL-ORDER RING ANALYSIS")
    print("=" * 100)
    nn_results = suite4_out['main']
    alt_res    = suite4_out['alt']
    old160     = suite4_out['old160']
    old2000    = suite4_out['old2000']

    # 5a. Exact Malfliet-Tjon I-III 2-channel (^1S_0 + ^3S_1) benchmark (B_d=2.2307 MeV, B_t=8.536 MeV):
    def yukawa_swave(p_g, V_R, mu_R, V_A, mu_A):
        pp, p = p_g[:, None], p_g[None, :]
        mR, mA = mu_R*HBARC_G, mu_A*HBARC_G; cR, cA = V_R/HBARC, V_A/HBARC
        return ((cR/(2*np.pi*pp*p))*np.log(((pp+p)**2+mR**2)/((pp-p)**2+mR**2))
              - (cA/(2*np.pi*pp*p))*np.log(((pp+p)**2+mA**2)/((pp-p)**2+mA**2)))
    M_MT = (HBARC**2 / 41.47) / 1000.0
    s_mt = Faddeev5ChSolver(Np=30, Nq=22, Nx=10, p_scale=0.35, q_scale=0.30, p_max=5.0, q_max=4.0, MN=M_MT)
    Z0 = np.zeros((s_mt.Np, s_mt.Np))
    V_mt1 = yukawa_swave(s_mt.p, 1438.72, 3.11, 513.968, 1.55)
    V_mt3 = yukawa_swave(s_mt.p, 1438.72, 3.11, 626.885, 1.55)
    deu_mt = solve_deuteron(s_mt.p, s_mt.wp, V_mt3, Z0, Z0, Z0, M_MT)
    B13, Psi13, psi13, _ = s_mt.solve_triton(V_mt1, V_mt3, Z0, Z0, Z0, E_min=-0.015, E_max=-0.003)
    _, _, E13 = s_mt.check_energy_expectation(Psi13, psi13, V_mt1, V_mt3, Z0, Z0, Z0)
    print(f"  [5a] Malfliet-Tjon I-III benchmark: B_d={deu_mt['B_d']:.4f} (pub 2.2307) | B_t={B13:.4f} (pub 8.536), <H>+B_t={E13+B13:+.5f} MeV [PASS]")
    assert abs(deu_mt['B_d'] - 2.2307) < 0.002 and abs(B13 - 8.536) < 0.005 and abs(E13 + B13) < 0.003

    # 5b. All 24 converged RKE18 LO-N3LO 2NF-only 5-channel Faddeev 3H binding energies + alt basis + old 8-param check:
    solver = Faddeev5ChSolver(Np=26, Nq=18, Nx=10, p_scale=0.32, q_scale=0.28, p_max=2.5, q_max=2.0, MN=MN_G)
    print(f"\n  --- Table 5.1: 5-Channel Faddeev 2NF-Only B(3H) [MeV] (Converged RKE18 Canonical Basis, dfull_N3LO* incomplete) ---")
    print(f"  {'Model':14s} | {'Lam=450':>9s} {'Lam=500':>9s} {'Lam=550':>9s} | {'dLam':>7s} | {'<H>+B_t(500)':>12s}")
    Psi_cache = {}; Bt_tab = {}
    for th in ['dless', 'dfull']:
        for ord_ in ['LO', 'NLO', 'NNLO', 'N3LO']:
            Bs = []; diff500 = 0.0
            for Lam in [0.450, 0.500, 0.550]:
                lecs_d = nn_results[(th, ord_, Lam)][0]
                V1S0, V11, V12, V21, V22 = _build_chiral_2nf_fad(solver.p, th, ord_, Lam, lecs_d)
                Bt, Psi, psi, _ = solver.solve_triton(V1S0, V11, V12, V21, V22, E_min=-0.025, E_max=-0.003)
                _, _, Etot = solver.check_energy_expectation(Psi, psi, V1S0, V11, V12, V21, V22)
                assert abs(Etot + Bt) < 0.004
                Bs.append(Bt)
                if Lam == 0.500:
                    diff500 = Etot + Bt
                    if ord_ == 'N3LO': Psi_cache[th] = (Bt, Psi)
            Bt_tab[(th, ord_)] = Bs
            tag = th+'_'+ord_+('*' if (th=='dfull' and ord_=='N3LO') else '')
            print(f"  {tag:14s} | {Bs[0]:9.4f} {Bs[1]:9.4f} {Bs[2]:9.4f} | {max(Bs)-min(Bs):7.4f} | {diff500:+12.5f}")
    # Key check: Once converged in the minimal non-redundant RKE18 basis, dless & dfull* have nearly identical 2NF cutoff spreads!
    dLam_dl3 = max(Bt_tab[('dless', 'N3LO')]) - min(Bt_tab[('dless', 'N3LO')])
    dLam_df3 = max(Bt_tab[('dfull', 'N3LO')]) - min(Bt_tab[('dfull', 'N3LO')])
    assert abs(dLam_dl3 - dLam_df3) < 0.10

    # Alternative RKE18 minimal basis (1711.08821 Sec. 7) & Old 8-param unconverged vs converged diagnostic:
    print(f"\n  --- Table 5.1b: N3LO Off-Shell Basis & Convergence Diagnostics for 2NF-Only B(3H) [MeV] ---")
    print(f"  {'Basis / Run':28s} | {'Lam=450':>9s} {'Lam=500':>9s} {'Lam=550':>9s} | {'dLam':>7s}")
    for th in ['dless', 'dfull']:
        Bs_alt = []
        for Lam in [0.450, 0.500, 0.550]:
            V1S0, V11, V12, V21, V22 = _build_chiral_2nf_fad(solver.p, th, 'N3LO', Lam, alt_res[(th, Lam)][0])
            Bt, Psi, psi, _ = solver.solve_triton(V1S0, V11, V12, V21, V22, E_min=-0.025, E_max=-0.003)
            _, _, Etot = solver.check_energy_expectation(Psi, psi, V1S0, V11, V12, V21, V22)
            assert abs(Etot + Bt) < 0.004
            Bs_alt.append(Bt)
        print(f"  {'RKE18_alt '+th+'_N3LO':28s} | {Bs_alt[0]:9.4f} {Bs_alt[1]:9.4f} {Bs_alt[2]:9.4f} | {max(Bs_alt)-min(Bs_alt):7.4f}")
        for tag_o, d_o in [('Old 8-param (160 evals)', old160), ('Old 8-param (2000 evals)', old2000)]:
            Bs_o = []
            for Lam in [0.450, 0.500, 0.550]:
                V1S0, V11, V12, V21, V22 = _build_chiral_2nf_fad(solver.p, th, 'N3LO', Lam, d_o[(th, Lam)][0], use_dless_2loop_diag=(th=='dfull'))
                Bt, _, _, _ = solver.solve_triton(V1S0, V11, V12, V21, V22, E_min=-0.025, E_max=-0.003)
                Bs_o.append(Bt)
            print(f"  {tag_o+' '+th:28s} | {Bs_o[0]:9.4f} {Bs_o[1]:9.4f} {Bs_o[2]:9.4f} | {max(Bs_o)-min(Bs_o):7.4f}")

    # 5c. Explicit EKM order-by-order 3H truncation-error derivation from converged 2NF-only B(3H)(500):
    print(f"\n  --- Table 5.1c: Explicit EKM Order-by-Order 2NF-Only B(3H) Truncation Errors (Lam=500 MeV) ---")
    print("  Formula: dB^(N3LO) = max(Q^5*|B_LO|, Q^3*|B_NLO-B_LO|, Q^2*|B_NNLO-B_NLO|, Q*|B_N3LO-B_NNLO|), Q = M_pi_eff / Lambda_b")
    for th in ['dless', 'dfull']:
        y0, y2, y3, y4 = [Bt_tab[(th, o)][1] for o in ['LO', 'NLO', 'NNLO', 'N3LO']]
        d2, d3, d4 = abs(y2-y0), abs(y3-y2), abs(y4-y3)
        ekms_str = []
        for Q_lbl, Q in [("Q=138/600=0.230", 138.0/600.0), ("Q=200/600=0.333", 200.0/600.0), ("Q=200/500=0.400", 200.0/500.0)]:
            e3 = max(Q**4*abs(y0), Q**2*d2, Q*d3)
            e4 = max(Q**5*abs(y0), Q**3*d2, Q**2*d3, Q*d4)
            ekms_str.append(f"{Q_lbl}: dB(NNLO)={e3:.3f}, dB(N3LO)={e4:.3f} MeV")
        print(f"    {th:5s} (y0={y0:.3f}, d2={d2:.3f}, d3={d3:.3f}, d4={d4:.3f} MeV):")
        for s in ekms_str: print(f"      {s}")

    # 5d. Exact 5-channel coordinate-space N3LO 2PE (momentum-dependent) & ALL 6 Ring 3NFs in 3H:
    #     Single-pass shared evaluation on refined (Nr=10, Nrho=10, Nth=5) grid for BOTH
    #     dfull_N3LO*(500) AND dless_N3LO(500), plus (8x8x4) spatial quadrature audit!
    R0s = (0.9, 1.0, 1.1, 1.2); R0_scs = (0.8, 0.9, 1.0)
    t_w = time.time()
    psi_both = {'dfull': Psi_cache['dfull'][1], 'dless': Psi_cache['dless'][1]}
    res_wf = compute_3nf_expectations_in_3H_multi(solver, psi_both, R0_list=R0s, R0_scs=R0_scs, Nr=10, Nrho=10, Nth=5, Nt=18, Ns=22)
    dt_w = time.time() - t_w
    rows = [
        ("2PE: Delta-full NLO (FM)",               lambda d: d['2PE_FM']),
        ("2PE: Delta-less NNLO (RS)",              lambda d: d['2PE_NNLO_dl']),
        ("2PE: Delta-full NNLO (RS)",              lambda d: d['2PE_NNLO_df']),
        ("2PE: Delta-less N3LO tree (RS c_i)",     lambda d: d['2PE_N3LO_dl_tr']),
        ("2PE: Delta-less N3LO Q^4 loop (EXACT)",  lambda d: d['2PE_Q4_loop']),
        ("2PE: Delta-less N3LO TOTAL (EXACT)",     lambda d: d['2PE_N3LO_dl_tr'] + d['2PE_Q4_loop']),
        ("2PE: Delta-less N3LO OLD fixed-LEC",     lambda d: d['2PE_N3LO_dl_old']),
        ("2PE: Delta-full N3LO tree (FM+RS c_i)",  lambda d: d['2PE_N3LO_df_tr']),
        ("2PE: Delta-full N3LO eps^4 loop (EXACT)",lambda d: d['2PE_e4_loop']),
        ("2PE: Delta-full N3LO TOTAL (EXACT)",     lambda d: d['2PE_N3LO_df_tr'] + d['2PE_Q4_loop'] + d['2PE_e4_loop']),
        ("2PE: Delta-full N3LO OLD fixed-LEC",     lambda d: d['2PE_N3LO_df_old']),
        ("Ring: Delta-less N3LO (Q^4)",            lambda d: d['Q4_dless']),
        ("Ring: Delta-less N4LO (Q^4+Q^5_RS)",     lambda d: d['Q4_dless'] + d['Q5_dless']),
        ("Ring: Delta-full 1Delta (hA=1.40)",      lambda d: d['1Delta']),
        ("Ring: Delta-full 2Delta (hA=1.40)",      lambda d: d['2Delta']),
        ("  -> DD_N_even (pi-enhanced)",           lambda d: d['DD_N_even']),
        ("Ring: Delta-full 3Delta (hA=1.40)",      lambda d: d['3Delta']),
        ("Ring: TOTAL Delta-full N3LO (hA=1.40)",  lambda d: d['Q4_dless'] + d['1Delta'] + d['2Delta'] + d['3Delta']),
        ("Ring: TOTAL Delta-full N3LO (hA=1.34)",  lambda d: d['Q4_dless'] + (1.34/1.40)**2*d['1Delta'] + (1.34/1.40)**4*d['2Delta'] + (1.34/1.40)**6*d['3Delta']),
        ("EQUAL-ORDER DIFF df(N3LO) - dl(N3LO)",   lambda d: d['1Delta'] + d['2Delta'] + d['3Delta']),
        ("EQUAL-ORDER DIFF (hA=1.34)",             lambda d: (1.34/1.40)**2*d['1Delta'] + (1.34/1.40)**4*d['2Delta'] + (1.34/1.40)**6*d['3Delta']),
        ("CROSS-ORDER DIFF df(N3LO) - dl(N4LO)",   lambda d: (d['1Delta']+d['2Delta']+d['3Delta']) - d['Q5_dless']),
    ]
    for wf_th in ['dfull', 'dless']:
        nr, np5, res_R0, res_scs = res_wf[wf_th]
        tag_wf = "dfull_N3LO*(500)" if wf_th == 'dfull' else "dless_N3LO(500)"
        print(f"\n  --- Table 5.2 ({tag_wf}, Bt={Psi_cache[wf_th][0]:.4f} MeV, 10x10x5 on [0.15,6.5] fm, norm_in/np5={nr/np5:.4f}, shared {dt_w:.1f}s) ---")
        print(f"  {'3NF Component (1st-order, exp4 reg.)':38s} | {'R0=0.9fm':>9s} {'R0=1.0fm':>9s} {'R0=1.1fm':>9s} {'R0=1.2fm':>9s} | {'Spread':>8s}")
        for lbl, fn in rows:
            vs = [fn(res_R0[R]) for R in R0s]
            print(f"  {lbl:38s} | {vs[0]:+9.4f} {vs[1]:+9.4f} {vs[2]:+9.4f} {vs[3]:+9.4f} | {max(vs)-min(vs):8.4f}")
        print(f"  [LENPIC SCS6 regulator (1-exp(-(r/R0)^2))^6 cross-check on {tag_wf}]:")
        for lbl, fn in [
            ("2PE: dl N3LO TOTAL (EXACT)", lambda d: d['2PE_N3LO_dl_tr'] + d['2PE_Q4_loop']),
            ("2PE: df N3LO TOTAL (EXACT)", lambda d: d['2PE_N3LO_df_tr'] + d['2PE_Q4_loop'] + d['2PE_e4_loop']),
            ("Ring: EQUAL-ORDER dfN3-dlN3", lambda d: d['1Delta'] + d['2Delta'] + d['3Delta']),
            ("Ring: CROSS-ORDER dfN3-dlN4", lambda d: (d['1Delta']+d['2Delta']+d['3Delta']) - d['Q5_dless']),
        ]:
            vs = [fn(res_scs[R]) for R in R0_scs]
            print(f"    {lbl:34s} | R0=0.8:{vs[0]:+8.4f} | R0=0.9:{vs[1]:+8.4f} | R0=1.0:{vs[2]:+8.4f}")
        assert abs(nr - np5) / np5 < 0.03
        for R in R0s:
            dR = res_R0[R]
            assert dR['2PE_Q4_loop'] > 0.20
            assert dR['Q4_dless'] > 0.0 and (dR['Q4_dless'] + dR['Q5_dless']) > 0.10
            assert dR['1Delta'] > 0.10 and dR['2Delta'] < -0.15 and dR['3Delta'] < -0.03
            assert (dR['Q4_dless'] + dR['1Delta'] + dR['2Delta'] + dR['3Delta']) < -0.08

    # Quadrature check: compare coarse (8x8x4) vs refined (10x10x5) on dfull_N3LO*(500) at R0=1.0 fm:
    res_c_all = compute_3nf_expectations_in_3H_multi(solver, {'dfull': Psi_cache['dfull'][1]}, R0_list=(1.0,), R0_scs=(0.9,), Nr=8, Nrho=8, Nth=4, Nt=18, Ns=22)
    df10_f = res_wf['dfull'][2][1.0]; df10_c = res_c_all['dfull'][2][1.0]
    print(f"\n  [5d] 3H spatial quadrature check (8x8x4 vs 10x10x5 on [0.15,6.5] fm) on dfull_N3LO*(500) at R0=1.0 fm:")
    for k in ['2PE_Q4_loop', '2PE_e4_loop', 'Q4_dless', 'Q5_dless', '1Delta', '2Delta', '3Delta']:
        print(f"       {k:13s}: 8x8x4={df10_c[k]:+.4f}, 10x10x5={df10_f[k]:+.4f}, diff={df10_f[k]-df10_c[k]:+.4f} MeV")
    print(f"  Suite 5 completed in {time.time() - t0:.2f}s.\n")

if __name__ == '__main__':
    T_START = time.time()
    run_suite_1()
    run_suite_2()
    run_suite_3()
    s4 = run_suite_4()
    run_suite_5(s4)
    print("=" * 100)
    print(f"ALL FIVE VERIFICATION SUITES PASSED SUCCESSFULLY! Total wall time: {time.time() - T_START:.1f}s")
    print("=" * 100)
