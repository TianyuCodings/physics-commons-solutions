#!/usr/bin/env python3
"""
Standalone, deterministic verification script for Physics Commons problem PC-003730:
  "Subleading four-nucleon forces and convergence of the dense-matter energy"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, deterministic).
Runtime: ~40-60 seconds on multi-core Linux (comfortably under 5 minutes).

Verifies and reproduces every analytical theorem and numerical value reported in SOLUTION.md:
  Stage 1: Chiral SU(2) Lagrangian (alpha-invariance of V_4pi + V_3piN = V^e + V^f).
  Stage 2: Exact multilinear Okubo Unitary Transformation (UT) benchmarks, exhaustive graph
           enumeration & vanishing theorem V_{4N}^{N4LO} == 0 across ALL 94 connected L=0
           N4LO topologies (all 17 static Delta_v=1 topologies + all 77 1/m_N recoil/kinetic
           insertions, including 7-vertex trees; 4pi-NN proven impossible at A=4, L=0),
           heavy-Delta(1232) decoupling (O(1/Delta m) = 0, O(1/Delta m^2) != 0), exhaustive
           17-topology N3LO reduction via (S_C, S_WT, S_A) + H_WT^contact, and exhaustive
           6-topology N5LO-tree (sum Delta_v = 2) classification (only c_i c_j, c_D c_i, c_D^2).
  Stage 3: Exact 256x256 spin-isospin operator construction for all 6 N3LO classes
           (V^a, V^c, V^e, V^f, V^k, V^l) and 3 N5LO-tree classes (V^(c_i c_j), V^(c_D c_i),
           V^(c_D^2)): first-principles Hamiltonian + Okubo UT match to < 1e-14, Hermiticity,
           Parity, Isospin SU(2), PNM selection rules, and 18/18 vectorized S_4 Hartree-Fock
           trace cross-checks to < 1e-13.
  Stage 4: Analytical & chiral-limit benchmarks: exact k_F^7 (N3LO) and k_F^9 (N5LO-tree)
           chiral-limit scaling, exact 1D analytical 2-cycle V^(c_i c_j) integral vs 9D QMC,
           exact dilute Fermi-gas 2nd-order MBPT benchmark (< 1e-5), and exact 64x64
           partial-trace verification of NO2B in-medium OPE terms F^(1), F^(2), F^(4).
  Stage 5: Unregulated vs regulated 4N Hartree-Fock tables (PNM & SNM) + Sobol QMC error check.
  Stage 6: Consistent 12-configuration 2N+3N+4N BHF (G-matrix) & MBPT2 dense-matter EOS study
           (LO -> N4LO + N5LO-tree 4NF diagnostic) across nonlocal (n=2,3), local (n=2),
           Lambda in {400, 450, 500, 550} MeV, and LEC Sets I & II; vacuum spurious bound-state
           check; nuclear observables (E0, P0, K0, S0, L, m*); EKM & Bayesian EFT + MBPT errors;
           regulator spreads; and breakdown densities n_break(Lambda) across all criteria.
  Stage 7: Strict numerical assertions on all headline numbers reported in SOLUTION.md.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations, combinations, combinations_with_replacement, product
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import eval_legendre
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline
from scipy.stats import qmc

# ===========================================================================
# GLOBAL PHYSICAL CONSTANTS & LEC SETS (MeV, fm)
# ===========================================================================
HC = 197.3269804      # MeV fm
MN = 938.919          # MeV (isoscalar nucleon mass)
MPI = 138.04          # MeV (isospin-averaged pion mass)
FPI = 92.4            # MeV (pion decay constant)
GA = 1.29             # axial coupling (Goldberger-Treiman matched)
LAM_CHI = 700.0       # MeV (3NF c_D/c_E scale)
LAM_TILDE = 700.0     # MeV (SFR spectral cutoff)
N0 = 0.16             # fm^-3 (empirical saturation density)

# Exact 1-loop N3LO 3NF shifts derived from Okubo UT (MeV^-1):
DELTA_C3_N3LO = +(GA**4 * MPI) / (16.0 * np.pi * FPI**2)
DELTA_C4_N3LO = -(GA**4 * MPI) / (16.0 * np.pi * FPI**2)
# Subleading N4LO 3NF chiral-log factor on c3, c4:
DELTA_C3_N4LO_FAC = (MPI / (4.0 * np.pi * FPI))**2 * np.log(LAM_CHI / MPI)

# Delta-less pi-N LEC sets (MeV^-1):
LEC_SET_I  = dict(c1=-0.74e-3, c2=1.81e-3, c3=-3.61e-3, c4=2.44e-3)
LEC_SET_II = dict(c1=-0.81e-3, c2=3.28e-3, c3=-3.40e-3, c4=3.40e-3)

# Pauli matrices & 4-nucleon spin/isospin algebra
I2 = np.eye(2, dtype=complex)
SX = np.array([[0, 1], [1, 0]], dtype=complex)
SY = np.array([[0, -1j], [1j, 0]], dtype=complex)
SZ = np.array([[1, 0], [0, -1]], dtype=complex)
PAULI = [SX, SY, SZ]
EPS3 = [(0,1,2,1),(1,2,0,1),(2,0,1,1),(0,2,1,-1),(2,1,0,-1),(1,0,2,-1)]

def _kron_list(mats):
    r = mats[0]
    for m in mats[1:]:
        r = np.kron(r, m)
    return r

S16 = [[None]*3 for _ in range(4)]
for _i in range(4):
    for _a in range(3):
        _ml = [I2]*4; _ml[_i] = PAULI[_a]
        S16[_i][_a] = _kron_list(_ml)
T16 = S16
I16 = np.eye(16, dtype=complex)
I256 = np.eye(256, dtype=complex)

def s_dot_v_16(i, v): return v[0]*S16[i][0] + v[1]*S16[i][1] + v[2]*S16[i][2]
def sdot_full(i, v): return np.kron(s_dot_v_16(i, v), I16)
def tau_full(i, a): return np.kron(I16, T16[i][a])
def sdot_s_16(i, j): return S16[i][0]@S16[j][0] + S16[i][1]@S16[j][1] + S16[i][2]@S16[j][2]
def tdot_t_16(i, j): return T16[i][0]@T16[j][0] + T16[i][1]@T16[j][1] + T16[i][2]@T16[j][2]
def tcross_dot_t_16(i, j, k):
    res = np.zeros((16, 16), dtype=complex)
    for a, b, c, sgn in EPS3:
        res += sgn * (T16[i][a] @ T16[j][b] @ T16[k][c])
    return res
def tcross_dot_tcross_16(i, j, k, l):
    return tdot_t_16(i, k) @ tdot_t_16(j, l) - tdot_t_16(i, l) @ tdot_t_16(j, k)

# ===========================================================================
# MODULE A: EXACT MULTILINEAR OKUBO UNITARY TRANSFORMATION ENGINE
# ===========================================================================
def pion_op_matrix(n_modes, specs):
    dim = 1 << n_modes
    M = np.zeros((dim, dim), dtype=complex)
    for b in range(dim):
        b_out = b; amp = 1.0 + 0.0j
        for m, (kind, w) in specs.items():
            bit = (b >> m) & 1
            b_out ^= (1 << m)
            if kind == 'Pi':
                amp *= (1j * w) if bit == 0 else (-1j * w)
        M[b_out, b] += amp
    return M

def wt_pion_matrix(n_modes, m0, m1, w0, w1):
    # Hermitian WT pion factor: pi_0 Pi_1 - Pi_0 pi_1
    M01 = pion_op_matrix(n_modes, {m0: ('pi', None), m1: ('Pi', w1)})
    M10 = pion_op_matrix(n_modes, {m0: ('Pi', w0), m1: ('pi', None)})
    return M01 - M10

def all_commute_except(labels, noncommuting_pairs):
    nc = {frozenset(p) for p in noncommuting_pairs}
    cp = set()
    for i in range(len(labels)):
        for j in range(i+1, len(labels)):
            pair = frozenset((labels[i], labels[j]))
            if pair not in nc:
                cp.add(pair)
    return cp

def compute_okubo_multilinear(n_modes, omegas, vertices, commute_pairs=None):
    V = len(vertices); dim = 1 << n_modes
    E0 = np.array([sum(omegas[m] for m in range(n_modes) if (b >> m) & 1) for b in range(dim)], dtype=float)
    inv_H0 = np.zeros(dim, dtype=float); inv_H0[1:] = 1.0 / E0[1:]
    labels = [v[0] for v in vertices]; Ms = [v[1] for v in vertices]
    for lbl, M in vertices:
        assert np.allclose(M, M.conj().T, atol=1e-13), f"{lbl} not Hermitian"

    A = [defaultdict(lambda: np.zeros(dim, dtype=complex)) for _ in range(1 << V)]
    masks_by_order = [[] for _ in range(V + 1)]
    for mask in range(1 << V):
        masks_by_order[bin(mask).count('1')].append(mask)

    for order in range(1, V + 1):
        for mask in masks_by_order[order]:
            res = defaultdict(lambda: np.zeros(dim, dtype=complex))
            if order == 1:
                idx = (mask & -mask).bit_length() - 1
                v = Ms[idx][:, 0].copy(); v[0] = 0.0; v *= -inv_H0
                if np.any(np.abs(v) > 1e-15): res[(labels[idx],)] += v
            else:
                for idx in range(V):
                    if not (mask & (1 << idx)): continue
                    sub = mask ^ (1 << idx); M = Ms[idx]; lbl = labels[idx]
                    for w, vec in A[sub].items():
                        v = M @ vec; v[0] = 0.0; v *= -inv_H0
                        if np.any(np.abs(v) > 1e-15): res[(lbl,) + w] += v
                for idx in range(V):
                    if not (mask & (1 << idx)): continue
                    c00 = Ms[idx][0, 0]
                    if abs(c00) < 1e-15: continue
                    sub = mask ^ (1 << idx); lbl = labels[idx]
                    for w, vec in A[sub].items():
                        v = inv_H0 * vec * c00
                        if np.any(np.abs(v) > 1e-15): res[w + (lbl,)] += v
                for idx in range(V):
                    if not (mask & (1 << idx)): continue
                    rem = mask ^ (1 << idx)
                    row0 = Ms[idx][0, :].copy(); row0[0] = 0.0
                    if not np.any(np.abs(row0) > 1e-15): continue
                    lbl = labels[idx]
                    sub1 = (rem - 1) & rem
                    while sub1 > 0:
                        sub2 = rem ^ sub1
                        if A[sub1] and A[sub2]:
                            for w1, vec1 in A[sub1].items():
                                v1s = inv_H0 * vec1
                                for w2, vec2 in A[sub2].items():
                                    sc = np.dot(row0, vec2)
                                    if abs(sc) > 1e-15: res[w1 + (lbl,) + w2] += v1s * sc
                        sub1 = (sub1 - 1) & rem
            A[mask] = res

    Adag = [defaultdict(lambda: np.zeros(dim, dtype=complex)) for _ in range(1 << V)]
    for mask in range(1, 1 << V):
        for w, vec in A[mask].items():
            Adag[mask][w[::-1]] += vec.conj()

    X = [defaultdict(complex) for _ in range(1 << V)]
    for mask in range(1, 1 << V):
        sub1 = (mask - 1) & mask
        while sub1 > 0:
            sub2 = mask ^ sub1
            if Adag[sub1] and A[sub2]:
                for w1, r1 in Adag[sub1].items():
                    for w2, c2 in A[sub2].items():
                        val = np.dot(r1, c2)
                        if abs(val) > 1e-15: X[mask][w1 + w2] += val
            sub1 = (sub1 - 1) & mask

    def mul_eta(P, Q):
        R = [defaultdict(complex) for _ in range(1 << V)]
        for m1 in range(1 << V):
            if not P[m1]: continue
            rem = ((1 << V) - 1) ^ m1; m2 = rem
            while True:
                if Q[m2]:
                    m = m1 | m2
                    for w1, v1 in P[m1].items():
                        for w2, v2 in Q[m2].items():
                            val = v1 * v2
                            if abs(val) > 1e-15: R[m][w1 + w2] += val
                if m2 == 0: break
                m2 = (m2 - 1) & rem
        return R

    N_op = [defaultdict(complex) for _ in range(1 << V)]
    N_op[0][()] = 1.0 + 0.0j
    Xpow = X
    for k, c in enumerate([-0.5, 3.0/8.0, -5.0/16.0, 35.0/128.0]):
        if k > 0: Xpow = mul_eta(Xpow, X)
        for m in range(1 << V):
            for w, v in Xpow[m].items():
                N_op[m][w] += c * v

    Core = [defaultdict(complex) for _ in range(1 << V)]
    for idx in range(V):
        c00 = Ms[idx][0, 0]
        if abs(c00) > 1e-15: Core[1 << idx][(labels[idx],)] += c00
    for idx in range(V):
        row0 = Ms[idx][0, :].copy(); row0[0] = 0.0
        if not np.any(np.abs(row0) > 1e-15): continue
        lbl = labels[idx]; bit = 1 << idx
        for sub in range(1, 1 << V):
            if (sub & bit) or not A[sub]: continue
            for w, vec in A[sub].items():
                val = np.dot(row0, vec)
                if abs(val) > 1e-15: Core[sub | bit][(lbl,) + w] += val
    for idx in range(V):
        col0 = Ms[idx][:, 0].copy(); col0[0] = 0.0
        if not np.any(np.abs(col0) > 1e-15): continue
        lbl = labels[idx]; bit = 1 << idx
        for sub in range(1, 1 << V):
            if (sub & bit) or not Adag[sub]: continue
            for w, row in Adag[sub].items():
                val = np.dot(row, col0)
                if abs(val) > 1e-15: Core[sub | bit][w + (lbl,)] += val
    for mask in range(1, 1 << V):
        sub1 = (mask - 1) & mask
        while sub1 > 0:
            sub2 = mask ^ sub1
            if Adag[sub1] and A[sub2]:
                for w1, r1 in Adag[sub1].items():
                    r1E = r1 * E0
                    for w2, c2 in A[sub2].items():
                        val = np.dot(r1E, c2)
                        if abs(val) > 1e-15: Core[mask][w1 + w2] += val
            sub1 = (sub1 - 1) & mask
    for idx in range(V):
        M = Ms[idx]; lbl = labels[idx]; bit = 1 << idx
        for mask in range(1, 1 << V):
            if not (mask & bit): continue
            rem = mask ^ bit
            sub1 = (rem - 1) & rem
            while sub1 > 0:
                sub2 = rem ^ sub1
                if Adag[sub1] and A[sub2]:
                    for w1, r1 in Adag[sub1].items():
                        r1M = r1 @ M
                        for w2, c2 in A[sub2].items():
                            val = np.dot(r1M, c2)
                            if abs(val) > 1e-15: Core[mask][w1 + (lbl,) + w2] += val
                sub1 = (sub1 - 1) & rem

    Veff = mul_eta(mul_eta(N_op, Core), N_op)
    out = dict(Veff[(1 << V) - 1])
    if commute_pairs is not None:
        def canon_word(w):
            rem = list(w); rw = []
            while rem:
                bi = None
                for i in range(len(rem)):
                    if all(frozenset((rem[i], rem[j])) in commute_pairs for j in range(i)):
                        if bi is None or rem[i] < rem[bi]: bi = i
                rw.append(rem.pop(bi))
            return tuple(rw)
        canon = defaultdict(complex)
        for w, v in out.items(): canon[canon_word(w)] += v
        return {w: v for w, v in canon.items() if abs(v) > 1e-12}
    return {w: v for w, v in out.items() if abs(v) > 1e-12}

# ===========================================================================
# MODULE B: 256x256 4N OPERATORS + VECTORIZED S_4 HARTREE-FOCK ENGINE
# ===========================================================================
ALL_PERMS4 = list(permutations(range(4)))
def _perm_sign(p):
    return -1 if sum(1 for i in range(len(p)) for j in range(i+1, len(p)) if p[i] > p[j]) % 2 else 1
def _perm_cycles(p):
    vis = [False]*len(p); cs = []
    for i in range(len(p)):
        if not vis[i]:
            c = []; cur = i
            while not vis[cur]: vis[cur]=True; c.append(cur); cur=p[cur]
            cs.append(tuple(c))
    return cs
def _perm_mat16(p):
    M = np.zeros((16, 16), dtype=complex)
    for idx in range(16):
        bits = [(idx >> (3 - i)) & 1 for i in range(4)]
        pb = [bits[p[i]] for i in range(4)]
        M[idx, (pb[0]<<3)|(pb[1]<<2)|(pb[2]<<1)|pb[3]] = 1.0
    return M

P16_LIST = [_perm_mat16(p) for p in ALL_PERMS4]
PSIGN4 = [_perm_sign(p) for p in ALL_PERMS4]
PCYCLES4 = [_perm_cycles(p) for p in ALL_PERMS4]

ISO4 = {'SNM': {}, 'PNM': {}}
for _name, _M in [
    ('I', I16), ('t0t1_t2t3', tdot_t_16(0,1)@tdot_t_16(2,3)),
    ('t0t2_t1t3', tdot_t_16(0,2)@tdot_t_16(1,3)), ('t0t3_t1t2', tdot_t_16(0,3)@tdot_t_16(1,2)),
    ('t0t3', tdot_t_16(0,3)), ('t1t3', tdot_t_16(1,3)), ('t0t2', tdot_t_16(0,2)), ('t1t2', tdot_t_16(1,2)),
    ('t01x_t23x', tcross_dot_tcross_16(0,1,2,3)), ('t03x_t1', tcross_dot_t_16(0,3,1)),
    ('t03x_t2', tcross_dot_t_16(0,3,2)), ('t13x_t2', tcross_dot_t_16(1,3,2)),
]:
    ISO4['SNM'][_name] = np.array([np.trace(P16_LIST[i]@_M) for i in range(24)], dtype=complex)
    ISO4['PNM'][_name] = np.array([_M[15, 15] for _ in range(24)], dtype=complex)

def _spin_tr_cyc(vecs):
    vs = [v for v in vecs if v is not None][::-1]
    k = len(vs)
    if k == 0: return 2.0
    if k == 1: return 0.0
    if k == 2: return 2.0 * np.sum(vs[0]*vs[1], axis=-1)
    if k == 3: return 2j * np.sum(vs[0]*np.cross(vs[1], vs[2]), axis=-1)
    a, b, c, d = vs
    return 2.0 * (np.sum(a*b, axis=-1)*np.sum(c*d, axis=-1)
                - np.sum(a*c, axis=-1)*np.sum(b*d, axis=-1)
                + np.sum(a*d, axis=-1)*np.sum(b*c, axis=-1))

def _spin_tr_prod(cycs, v0, v1, v2, v3):
    vl = [v0, v1, v2, v3]; res = None
    for cyc in cycs:
        f = _spin_tr_cyc([vl[i] for i in cyc])
        if np.isscalar(f) and f == 0.0: return 0.0
        res = f if res is None else res * f
    return res

def _spin_tr_cross_ij(cycs, i, j, w_vec, v_others):
    N = w_vec.shape[0]
    eb = [np.broadcast_to(np.eye(3)[a], (N, 3)) for a in range(3)]
    acc = np.zeros(N, dtype=complex)
    for a, b, c, sgn in EPS3:
        vl = list(v_others); vl[i] = eb[a]; vl[j] = eb[b]
        tv = _spin_tr_prod(cycs, vl[0], vl[1], vl[2], vl[3])
        if not (np.isscalar(tv) and tv == 0.0):
            acc += sgn * w_vec[:, c] * tv
    return acc

def eval_4n_classes_batch(p0, p1, p2, p3, params, mode='SNM', reg_type='none', Lambda=None, n_exp=2):
    gA = params['gA']; fpi = params['fpi']; mpi = params['mpi']; CT = params['CT']
    c1 = params['c1']; c3 = params['c3']; c4 = params['c4']; D_lec = params['D_lec']
    ps = [p0, p1, p2, p3]; N = p0.shape[0]; iso = ISO4[mode]
    if reg_type == 'nonlocal' and Lambda is not None:
        pbar = 0.25 * (p0 + p1 + p2 + p3)
        Pjac2 = 0.5 * sum(np.sum((p - pbar)**2, axis=-1) for p in ps)
        f_nl = np.exp(-2.0 * (Pjac2 / Lambda**2)**n_exp)
    else:
        f_nl = 1.0

    out = {k: np.zeros(N, dtype=float) for k in ['Va','Vc','Ve','Vf','Vk','Vl','V_cicj','V_cDci','V_cD2']}
    for pidx, p in enumerate(ALL_PERMS4):
        if pidx == 0: continue
        sgn = PSIGN4[pidx]; cycs = PCYCLES4[pidx]
        q0 = ps[p[0]] - p0; q1 = ps[p[1]] - p1; q2 = ps[p[2]] - p2; q3 = ps[p[3]] - p3
        q01 = q0 + q1
        q0_2 = np.sum(q0*q0, axis=-1); q1_2 = np.sum(q1*q1, axis=-1)
        q2_2 = np.sum(q2*q2, axis=-1); q3_2 = np.sum(q3*q3, axis=-1); q01_2 = np.sum(q01*q01, axis=-1)
        w0_2 = q0_2 + mpi**2; w1_2 = q1_2 + mpi**2; w2_2 = q2_2 + mpi**2; w3_2 = q3_2 + mpi**2; w01_2 = q01_2 + mpi**2
        if reg_type == 'local' and Lambda is not None:
            r0 = np.exp(-(q0_2/Lambda**2)**n_exp); r1 = np.exp(-(q1_2/Lambda**2)**n_exp)
            r2 = np.exp(-(q2_2/Lambda**2)**n_exp); r3 = np.exp(-(q3_2/Lambda**2)**n_exp)
            r01 = np.exp(-(q01_2/Lambda**2)**n_exp)
        else:
            r0 = r1 = r2 = r3 = r01 = 1.0
        q0_d_q01 = np.sum(q0*q01, axis=-1); q01_d_q3 = np.sum(q01*q3, axis=-1)
        q0_x_q01 = np.cross(q0, q01); q01_x_q3 = np.cross(q01, q3)

        # 1. Va (S_aut = 2)
        if p[0] != 0 and p[3] != 3:
            pref_a = (0.5*sgn) * (gA**6 / (16.0*fpi**6)) * (r0*r01*r3) / (w0_2 * w01_2**2 * w3_2)
            acc = np.zeros(N, dtype=complex)
            if abs(iso['t01x_t23x'][pidx]) > 1e-14: acc += iso['t01x_t23x'][pidx] * _spin_tr_prod(cycs, q0, None, None, q3) * (q0_d_q01*q01_d_q3)
            if abs(iso['t0t3'][pidx]) > 1e-14:      acc += iso['t0t3'][pidx] * _spin_tr_prod(cycs, q0, q0_x_q01, q01_x_q3, q3)
            if abs(iso['t03x_t1'][pidx]) > 1e-14:   acc += iso['t03x_t1'][pidx] * _spin_tr_prod(cycs, q0, None, q01_x_q3, q3) * q0_d_q01
            if abs(iso['t03x_t2'][pidx]) > 1e-14:   acc += iso['t03x_t2'][pidx] * _spin_tr_prod(cycs, q0, q0_x_q01, None, q3) * q01_d_q3
            out['Va'] += (pref_a * acc).real

        # 2. Vc (S_aut = 1)
        if p[0] != 0 and p[3] != 3:
            pref_c = sgn * (-(gA**4 / (32.0*fpi**6))) * (r0*r01*r3) / (w0_2 * w01_2 * w3_2)
            acc = np.zeros(N, dtype=complex)
            if abs(iso['t01x_t23x'][pidx]) > 1e-14: acc += iso['t01x_t23x'][pidx] * _spin_tr_prod(cycs, q0, None, None, q3) * q01_d_q3
            if abs(iso['t03x_t1'][pidx]) > 1e-14:   acc += iso['t03x_t1'][pidx] * _spin_tr_prod(cycs, q0, None, q01_x_q3, q3)
            out['Vc'] += (pref_c * acc).real

        # 3. Ve (S_aut = 8)
        if p[0] != 0 and p[1] != 1 and p[2] != 2 and p[3] != 3 and abs(iso['t0t1_t2t3'][pidx]) > 1e-14:
            pref_e = (sgn/8.0) * (gA**4 / (16.0*fpi**6)) * (r0*r1*r2*r3) / (w0_2*w1_2*w2_2*w3_2)
            tr_s = _spin_tr_prod(cycs, q0, q1, q2, q3)
            out['Ve'] += (pref_e * iso['t0t1_t2t3'][pidx] * tr_s * (np.sum(q0*q1, axis=-1) + np.sum(q2*q3, axis=-1) - mpi**2)).real

        # 4. Vf (S_aut = 2)
        if p[1] != 1 and p[2] != 2 and p[3] != 3 and abs(iso['t0t1_t2t3'][pidx]) > 1e-14:
            pref_f = (0.5*sgn) * (-0.5 * gA**4 / (16.0*fpi**6)) * (r1*r2*r3) / (w1_2*w2_2*w3_2)
            out['Vf'] += (pref_f * iso['t0t1_t2t3'][pidx] * _spin_tr_prod(cycs, q1, q1, q2, q3)).real

        # 5. Vk (0<->1 symmetrized -> identically 0 in PNM point-by-point!)
        if p[3] != 3 and abs(CT) > 0:
            pref_k = sgn * (CT * gA**4 / (4.0*fpi**4)) * (r01*r3) / (w01_2**2 * w3_2)
            acc = np.zeros(N, dtype=complex)
            i1 = iso['t13x_t2'][pidx]; i2 = iso['t03x_t2'][pidx]
            if abs(i1 - i2) > 1e-14:
                acc += 0.5*(i1 - i2) * _spin_tr_cross_ij(cycs, 0, 1, q01, [None, None, None, q3]) * q01_d_q3
            j1 = iso['t1t3'][pidx]; j2 = iso['t0t3'][pidx]
            if abs(j1 - j2) > 1e-14:
                acc += 0.5*(j1 - j2) * _spin_tr_cross_ij(cycs, 0, 1, q01, [None, None, q01_x_q3, q3])
            out['Vk'] += (pref_k * acc).real

        # 6. Vl (0<->1 symmetrized -> identically 0 in PNM point-by-point!)
        if p[3] != 3 and abs(CT) > 0:
            i1 = iso['t13x_t2'][pidx]; i2 = iso['t03x_t2'][pidx]
            if abs(i1 - i2) > 1e-14:
                pref_l = sgn * (CT * gA**2 / (8.0*fpi**4)) * (r01*r3) / (w01_2 * w3_2)
                out['Vl'] += (pref_l * 0.5*(i1 - i2) * _spin_tr_cross_ij(cycs, 0, 1, q01, [None, None, None, q3])).real

        # 7. N5LO-tree V^(c_i c_j) (S_aut = 2)
        if p[0] != 0 and p[3] != 3:
            pref_cc = (0.5*sgn) * (gA**2 / (4.0*fpi**6)) * (r0*r01*r3) / (w0_2 * w01_2 * w3_2)
            Aj = 4.0*c1*mpi**2 + 2.0*c3*q0_d_q01; Ak = 4.0*c1*mpi**2 - 2.0*c3*q01_d_q3
            acc = np.zeros(N, dtype=complex)
            if abs(iso['t0t3'][pidx]) > 1e-14: acc += iso['t0t3'][pidx] * _spin_tr_prod(cycs, q0, None, None, q3) * (Aj*Ak)
            if abs(c4) > 0:
                if abs(iso['t03x_t1'][pidx]) > 1e-14: acc += iso['t03x_t1'][pidx] * (+c4*Ak) * _spin_tr_prod(cycs, q0, q0_x_q01, None, q3)
                if abs(iso['t03x_t2'][pidx]) > 1e-14: acc += iso['t03x_t2'][pidx] * (-c4*Aj) * _spin_tr_prod(cycs, q0, None, q01_x_q3, q3)
                if abs(iso['t01x_t23x'][pidx]) > 1e-14: acc += iso['t01x_t23x'][pidx] * (-c4**2) * _spin_tr_prod(cycs, q0, q0_x_q01, q01_x_q3, q3)
            out['V_cicj'] += (pref_cc * acc).real

        # 8. N5LO-tree V^(c_D c_i) (S_aut = 2)
        if p[3] != 3 and abs(D_lec) > 0:
            pref_dc = (0.5*sgn) * (-(gA*D_lec / (8.0*fpi**4))) * (r01*r3) / (w01_2 * w3_2)
            Ak = 4.0*c1*mpi**2 - 2.0*c3*q01_d_q3
            acc = np.zeros(N, dtype=complex)
            if abs(iso['t0t3'][pidx]) > 1e-14: acc += iso['t0t3'][pidx] * Ak * _spin_tr_prod(cycs, q01, None, None, q3)
            if abs(iso['t1t3'][pidx]) > 1e-14: acc += iso['t1t3'][pidx] * Ak * _spin_tr_prod(cycs, None, q01, None, q3)
            if abs(c4) > 0:
                if abs(iso['t03x_t2'][pidx]) > 1e-14: acc += iso['t03x_t2'][pidx] * (-c4) * _spin_tr_prod(cycs, q01, None, q01_x_q3, q3)
                if abs(iso['t13x_t2'][pidx]) > 1e-14: acc += iso['t13x_t2'][pidx] * (-c4) * _spin_tr_prod(cycs, None, q01, q01_x_q3, q3)
            out['V_cDci'] += (pref_dc * acc).real

        # 9. N5LO-tree V^(c_D^2) (S_aut = 8)
        if abs(D_lec) > 0 and (p[0] != 0 or p[1] != 1):
            pref_dd = (sgn/8.0) * (-(D_lec**2 / (16.0*fpi**2))) * r01 / w01_2
            acc = np.zeros(N, dtype=complex)
            if abs(iso['t0t2'][pidx]) > 1e-14: acc += iso['t0t2'][pidx] * _spin_tr_prod(cycs, q01, None, q01, None)
            if abs(iso['t0t3'][pidx]) > 1e-14: acc += iso['t0t3'][pidx] * _spin_tr_prod(cycs, q01, None, None, q01)
            if abs(iso['t1t2'][pidx]) > 1e-14: acc += iso['t1t2'][pidx] * _spin_tr_prod(cycs, None, q01, q01, None)
            if abs(iso['t1t3'][pidx]) > 1e-14: acc += iso['t1t3'][pidx] * _spin_tr_prod(cycs, None, q01, None, q01)
            out['V_cD2'] += (pref_dd * acc).real

    if reg_type == 'nonlocal' and Lambda is not None:
        for k in out: out[k] *= f_nl
    return out

# Fixed smooth 9D Sobol 4-Fermi-ball sample (reused across kF for C^infty pressure spline!)
_SOBOL9 = [np.clip(qmc.Sobol(d=9, scramble=True, seed=4001+r).random_base2(m=14), 1e-12, 1-1e-12) for r in range(2)]
def _u4(U):
    r0 = np.cbrt(U[:,0])
    r1 = np.cbrt(U[:,1]); c1 = 2*U[:,2]-1; s1 = np.sqrt(np.maximum(0,1-c1**2))
    r2 = np.cbrt(U[:,3]); c2 = 2*U[:,4]-1; s2 = np.sqrt(np.maximum(0,1-c2**2)); ph2 = 2*np.pi*U[:,5]
    r3 = np.cbrt(U[:,6]); c3 = 2*U[:,7]-1; s3 = np.sqrt(np.maximum(0,1-c3**2)); ph3 = 2*np.pi*U[:,8]
    N = len(r0)
    return (np.column_stack([np.zeros(N), np.zeros(N), r0]),
            np.column_stack([r1*s1, np.zeros(N), r1*c1]),
            np.column_stack([r2*s2*np.cos(ph2), r2*s2*np.sin(ph2), r2*c2]),
            np.column_stack([r3*s3*np.cos(ph3), r3*s3*np.sin(ph3), r3*c3]))
_U4_REPS = [_u4(U) for U in _SOBOL9]

def compute_4n_hf(kF, params, mode='SNM', reg_type='nonlocal', Lambda=500.0, n_exp=2):
    g_deg = 2.0 if mode == 'PNM' else 4.0
    vol = (1.0 / g_deg) * (kF**3 / (6.0 * np.pi**2))**3
    keys = ['Va','Vc','Ve','Vf','Vk','Vl','V_cicj','V_cDci','V_cD2']
    vals = {k: [] for k in keys}
    for u0, u1, u2, u3 in _U4_REPS:
        res = eval_4n_classes_batch(kF*u0, kF*u1, kF*u2, kF*u3, params, mode=mode,
                                    reg_type=reg_type, Lambda=Lambda, n_exp=n_exp)
        for k in keys: vals[k].append(vol * float(np.mean(res[k])))
    means = {k: float(np.mean(vals[k])) for k in keys}
    n3_reps = [sum(vals[k][r] for k in ['Va','Vc','Ve','Vf','Vk','Vl']) for r in range(len(_U4_REPS))]
    n5_reps = [sum(vals[k][r] for k in ['V_cicj','V_cDci','V_cD2']) for r in range(len(_U4_REPS))]
    means['N3LO_tot'] = float(np.mean(n3_reps))
    means['N3LO_qmc_err'] = 0.5 * abs(n3_reps[0] - n3_reps[1])
    means['N4LO_tot'] = 0.0
    means['N5LO_tree_tot'] = float(np.mean(n5_reps))
    means['N5LO_tree_qmc_err'] = 0.5 * abs(n5_reps[0] - n5_reps[1])
    return means

# ===========================================================================
# MODULE C: CHIRAL 2N + 3N (HF & HKW NO2B) + BHF / MBPT2 ENGINE
# ===========================================================================
Z_PW, W_PW = leggauss(24)
P_LEG = [eval_legendre(k, Z_PW) for k in range(8)]
_XLS, _WLS = leggauss(32)
Q_LS = 500.0 * np.tan(0.25 * np.pi * (_XLS + 1.0))
WQ_LS = 500.0 * (0.25 * np.pi) / np.cos(0.25 * np.pi * (_XLS + 1.0))**2 * _WLS

def L_sfr(q, lam_t=LAM_TILDE):
    q = np.asarray(q, dtype=float)
    w = np.sqrt(4.0*MPI**2 + q**2); s = np.sqrt(lam_t**2 - 4.0*MPI**2)
    out = np.empty_like(q); mask = q < 1e-3; qs = q[~mask]; ws = w[~mask]
    out[~mask] = (ws/(2.0*qs))*np.log((lam_t**2*ws**2 + qs**2*s**2 + 2*lam_t*qs*ws*s)/(4*MPI**2*(lam_t**2+qs**2)))
    out[mask] = s / lam_t
    return out

def A_sfr(q, lam_t=LAM_TILDE):
    q = np.asarray(q, dtype=float); out = np.empty_like(q); mask = q < 1e-3; qs = q[~mask]
    out[~mask] = (1.0/(2.0*qs))*np.arctan(qs*(lam_t - 2*MPI)/(qs**2 + 2*lam_t*MPI))
    out[mask] = (lam_t - 2*MPI) / (4*lam_t*MPI)
    return out

L0_SFR = float(L_sfr(0.0)); A0_SFR = float(A_sfr(0.0))

def V2N_pion_q(q2, order, lec, reg_type='nonlocal', Lambda=500.0, n_exp=2):
    q2 = np.asarray(q2, dtype=float); q = np.sqrt(np.maximum(q2, 0.0)); w2 = 4.0*MPI**2 + q2
    c1, c2, c3, c4 = lec['c1'], lec['c2'], lec['c3'], lec['c4']
    VC = np.zeros_like(q2); WC = np.zeros_like(q2); VS = np.zeros_like(q2)
    WS = np.zeros_like(q2); VT = np.zeros_like(q2); WT = np.zeros_like(q2)
    ope = -(GA**2 / (12.0*FPI**2)) / (q2 + MPI**2)
    WS += ope * q2; WT += ope
    if order in ('NLO', 'N2LO', 'N3LO', 'N4LO'):
        Lq = L_sfr(q); dq = 0.5
        def _wc2(qq2):
            qq = np.sqrt(np.maximum(qq2, 0.0))
            return -(L_sfr(qq)/(384*np.pi**2*FPI**4))*(4*MPI**2*(5*GA**4-4*GA**2-1)+qq2*(23*GA**4-10*GA**2-1)+48*GA**4*MPI**4/(4*MPI**2+qq2))
        w0 = float(_wc2(0.0)); w1 = (float(_wc2(dq**2)) - w0)/dq**2
        WC += (_wc2(q2) - w0 - w1*q2)
        vt2 = -(3*GA**4 / (64*np.pi**2*FPI**4)) * (Lq - L0_SFR)
        VT += (1/3)*vt2; VS += -(2/3)*q2*vt2
    if order in ('N2LO', 'N3LO', 'N4LO'):
        Aq = A_sfr(q); dq = 0.5
        def _vc3(qq2):
            qq = np.sqrt(np.maximum(qq2, 0.0))
            return -(3*GA**2/(16*np.pi*FPI**4))*(2*MPI**2*(2*c1-c3)-c3*qq2)*(2*MPI**2+qq2)*A_sfr(qq)
        v0 = float(_vc3(0.0)); v1 = (float(_vc3(dq**2)) - v0)/dq**2
        VC += (_vc3(q2) - v0 - v1*q2)
        wt3 = -(GA**2 / (32*np.pi*FPI**4)) * c4 * (w2*Aq - 4*MPI**2*A0_SFR)
        WT += (1/3)*wt3; WS += -(2/3)*q2*wt3
    if order in ('N3LO', 'N4LO'):
        dq = 1.0
        def _vc4(qq2):
            qq = np.sqrt(np.maximum(qq2, 0.0)); ww2 = 4*MPI**2 + qq2
            br = (c2/6)*ww2 + c3*(2*MPI**2+qq2) - 4*c1*MPI**2
            return (3/(16*np.pi**2*FPI**4))*(br**2 + (c2**2/45)*ww2**2)*L_sfr(qq)
        f0 = float(_vc4(0.0)); f1 = float(_vc4(dq**2)); f2 = float(_vc4(2*dq**2))
        c0_4 = f0; c1_4 = (-3*f0+4*f1-f2)/(2*dq**2); c2_4 = (f0-2*f1+f2)/(2*dq**4)
        VC += (_vc4(q2) - c0_4 - c1_4*q2 - c2_4*q2**2)
        def _wt4(qq2):
            qq = np.sqrt(np.maximum(qq2, 0.0))
            return (c4**2 / (96*np.pi**2*FPI**4)) * (4*MPI**2 + qq2) * L_sfr(qq)
        u0 = float(_wt4(0.0)); u1 = (float(_wt4(dq**2)) - u0)/dq**2
        wt4 = _wt4(q2) - u0 - u1*q2
        WT += (1/3)*wt4; WS += -(2/3)*q2*wt4
    if reg_type == 'local' and Lambda is not None:
        fl = np.exp(-(q2 / Lambda**2)**n_exp)
        VC *= fl; WC *= fl; VS *= fl; WS *= fl; VT *= fl; WT *= fl
    return VC, WC, VS, WS, VT, WT

def project_pw_grid(p1, p2, pot_q_fn, J_max=4):
    p1 = np.asarray(p1, dtype=float); p2 = np.asarray(p2, dtype=float)
    q2 = p1[:,None,None]**2 + p2[None,:,None]**2 - 2*p1[:,None,None]*p2[None,:,None]*Z_PW[None,None,:]
    VC, WC, VS, WS, VT, WT = pot_q_fn(q2)
    p1_2 = p1[:,None]**2; p2_2 = p2[None,:]**2; p1p2 = p1[:,None]*p2[None,:]
    res = {}
    for T, tv in [(0, -3.0), (1, +1.0)]:
        UC = VC + tv*WC; US = VS + tv*WS; UT = VT + tv*WT
        Ising = [0.5*np.tensordot(UC - 3*US, W_PW*P_LEG[k], axes=([2],[0])) for k in range(J_max+2)]
        Itrip = [0.5*np.tensordot(UC + US,   W_PW*P_LEG[k], axes=([2],[0])) for k in range(J_max+2)]
        IT    = [0.5*np.tensordot(UT,        W_PW*P_LEG[k], axes=([2],[0])) for k in range(J_max+3)]
        def Td(J, L):
            lam = 2.0 if L==J else (-2.0*(J-1)/(2*J+1) if L==J-1 else -2.0*(J+2)/(2*J+1))
            if abs(lam) < 1e-14: return np.zeros((len(p1), len(p2)))
            Im1 = IT[L-1] if L>=1 else 0.0
            return lam*((p1_2+p2_2)*IT[L] - (p1p2/(2*L+1))*((2*L+3)*Im1 + (2*L-1)*IT[L+1]))
        for J in range(J_max + 1):
            if (J + T) % 2 == 1: res[(f'S0_J{J}', T)] = Ising[J]
            if J >= 1 and (J + 1 + T) % 2 == 1: res[(f'S1u_J{J}', T)] = Itrip[J] + Td(J, J)
            if J == 0 and T == 1: res[('3P0', 1)] = Itrip[1] + Td(0, 1)
            if J >= 1 and (J + T) % 2 == 1:
                fac = 6.0*np.sqrt(J*(J+1))/(2*J+1)
                res[(f'S1c_J{J}', T)] = (
                    Itrip[J-1]+Td(J,J-1), Itrip[J+1]+Td(J,J+1),
                    fac*(p1_2*IT[J-1] + p2_2*IT[J+1] - 2*p1p2*IT[J]),
                    fac*(p2_2*IT[J-1] + p1_2*IT[J+1] - 2*p1p2*IT[J]),
                )
    return res

def f_reg_2n(p, Lambda, n_exp=2): return np.exp(-(p / Lambda)**(2*n_exp))

def add_contacts_and_reg(pw_dict, p1, p2, order, ct, reg_type='nonlocal', Lambda=500.0, n_exp=2):
    p1 = np.asarray(p1, float); p2 = np.asarray(p2, float)
    p1_2 = p1[:,None]**2; p2_2 = p2[None,:]**2; p1p2 = p1[:,None]*p2[None,:]
    n_ct = 2 if reg_type == 'local' else n_exp
    f12 = f_reg_2n(p1, Lambda, n_exp)[:,None] * f_reg_2n(p2, Lambda, n_exp)[None,:]
    fct = f_reg_2n(p1, Lambda, n_ct)[:,None]  * f_reg_2n(p2, Lambda, n_ct)[None,:]
    rel12 = ((MN/np.sqrt(MN**2+p1_2))**0.5 * (MN/np.sqrt(MN**2+p2_2))**0.5) if order == 'N4LO' else 1.0
    out = {}
    for key, val in pw_dict.items():
        if isinstance(val, tuple):
            Vmm, Vpp, Vpm, Vmp = [v.copy() for v in val]
            if reg_type == 'nonlocal': Vmm *= f12; Vpp *= f12; Vpm *= f12; Vmp *= f12
            if key == ('S1c_J1', 0):
                Vc = ct['C0_3S1']
                if order in ('NLO','N2LO','N3LO','N4LO'):
                    Vc = Vc + ct['C2_3S1']*(p1_2+p2_2)
                    Vpm = Vpm + (ct['Ceps1']*p1_2)*fct; Vmp = Vmp + (ct['Ceps1']*p2_2)*fct
                if order in ('N3LO','N4LO'): Vc = Vc + ct['D4_3S1']*(p1_2*p2_2)
                Vmm = Vmm + Vc*fct
            elif key == ('S1c_J2', 1) and order != 'LO':
                Vc = ct['C_3P2']*p1p2 + (ct['D_3P2']*p1p2*(p1_2+p2_2) if order in ('N3LO','N4LO') else 0.0)
                Vmm = Vmm + Vc*fct
            out[key] = (Vmm*rel12, Vpp*rel12, Vpm*rel12, Vmp*rel12)
        else:
            V = val.copy()
            if reg_type == 'nonlocal': V *= f12
            if key == ('S0_J0', 1):
                Vc = ct['C0_1S0']
                if order in ('NLO','N2LO','N3LO','N4LO'): Vc = Vc + ct['C2_1S0']*(p1_2+p2_2)
                if order in ('N3LO','N4LO'): Vc = Vc + ct['D4_1S0']*(p1_2*p2_2)
                V = V + Vc*fct
            elif order != 'LO':
                for k_ch, cn, dn in [(('S0_J1',0),'C_1P1','D_1P1'),(('3P0',1),'C_3P0','D_3P0'),(('S1u_J1',1),'C_3P1','D_3P1')]:
                    if key == k_ch:
                        Vc = ct[cn]*p1p2 + (ct[dn]*p1p2*(p1_2+p2_2) if order in ('N3LO','N4LO') else 0.0)
                        V = V + Vc*fct
            out[key] = V*rel12
    return out

def calibrate_2n_clean(order, lec, reg_type='nonlocal', Lambda=500.0, n_exp=2):
    ct = {k: 0.0 for k in ['C0_1S0','C2_1S0','D4_1S0','C0_3S1','C2_3S1','D4_3S1','Ceps1',
                           'C_1P1','D_1P1','C_3P0','D_3P0','C_3P1','D_3P1','C_3P2','D_3P2']}
    k10 = np.sqrt(0.5*MN*10); k25 = np.sqrt(0.5*MN*25); k50 = np.sqrt(0.5*MN*50); k100 = np.sqrt(0.5*MN*100)
    def precomp(ks):
        return {k: (np.append(Q_LS, k), project_pw_grid(np.append(Q_LS, k), np.append(Q_LS, k),
                lambda q2: V2N_pion_q(q2, order, lec, reg_type, Lambda, n_exp), J_max=2)) for k in ks}
    cS = precomp([1e-7, k10, k25, k50, k100])
    t1S0 = [(1e-7,-HC/(-18.9),2.0),(k10,k10/np.tan(np.radians(59.9)),3.0),(k25,k25/np.tan(np.radians(50.9)),4.0),
            (k50,k50/np.tan(np.radians(39.0)),6.0),(k100,k100/np.tan(np.radians(25.0)),10.0)]
    def ev1S0(x):
        cl = ct.copy(); cl['C0_1S0'] = x[0]*1e-4
        if len(x)>=2: cl['C2_1S0'] = x[1]*1e-9
        if len(x)>=3: cl['D4_1S0'] = x[2]*1e-14
        nf = 1 if order=='LO' else (4 if order in ('NLO','N2LO') else 5)
        res = []
        for idx in range(nf):
            k, tg, sg = t1S0[idx]; pts, pw = cS[k]
            V = add_contacts_and_reg({('S0_J0',1):pw[('S0_J0',1)]}, pts, pts, order, cl, reg_type, Lambda, n_exp)[('S0_J0',1)]
            N = len(Q_LS); den = k**2 - Q_LS**2; pf = MN/(2*np.pi**2)
            wv = np.empty(N+1); wv[:N] = pf*WQ_LS*Q_LS**2/den; wv[N] = -pf*k**2*np.sum(WQ_LS/den)
            Kkk = np.linalg.solve(np.eye(N+1) - V*wv[None,:], V[:,N])[N]
            res.append((-4*np.pi/(MN*Kkk) - tg)/sg)
        if len(x)>=2: res.append(x[1]/10.0)
        if len(x)>=3: res.append(x[2]/2.0)
        return np.array(res)
    s1 = least_squares(ev1S0, [-0.8] if order=='LO' else ([-1.0,1.0] if order in ('NLO','N2LO') else [-1.0,1.0,0.0]), xtol=1e-10, ftol=1e-10)
    ct['C0_1S0'] = s1.x[0]*1e-4
    if len(s1.x)>=2: ct['C2_1S0'] = s1.x[1]*1e-9
    if len(s1.x)>=3: ct['D4_1S0'] = s1.x[2]*1e-14

    t3S1 = [(1e-7,-HC/(+5.42),2.0),(k10,k10/np.tan(np.radians(102.6)),3.0),(k25,k25/np.tan(np.radians(80.6)),4.0),
            (k50,k50/np.tan(np.radians(62.8)),6.0),(k100,k100/np.tan(np.radians(43.2)),10.0)]
    def ev3S1(x):
        cl = ct.copy(); cl['C0_3S1'] = x[0]*1e-4
        if len(x)>=3: cl['C2_3S1'] = x[1]*1e-9; cl['Ceps1'] = x[2]*1e-9
        if len(x)>=4: cl['D4_3S1'] = x[3]*1e-14
        nf = 1 if order=='LO' else (4 if order in ('NLO','N2LO') else 5)
        res = []
        for idx in range(nf):
            k, tg, sg = t3S1[idx]; pts, pw = cS[k]
            Vmm, Vpp, Vpm, Vmp = add_contacts_and_reg({('S1c_J1',0):pw[('S1c_J1',0)]}, pts, pts, order, cl, reg_type, Lambda, n_exp)[('S1c_J1',0)]
            N = len(Q_LS); M = N+1; den = k**2 - Q_LS**2; pf = MN/(2*np.pi**2)
            w1 = np.empty(M); w1[:N] = pf*WQ_LS*Q_LS**2/den; w1[N] = -pf*k**2*np.sum(WQ_LS/den)
            Vf = np.block([[Vmm,Vmp],[Vpm,Vpp]]); wf = np.concatenate([w1,w1])
            Kc = np.linalg.solve(np.eye(2*M) - Vf*wf[None,:], np.column_stack([Vf[:,N], Vf[:,M+N]]))
            K2 = np.array([[Kc[N,0],Kc[N,1]],[Kc[M+N,0],Kc[M+N,1]]])
            if idx == 0: res.append((-4*np.pi/(MN*K2[0,0]) - tg)/sg)
            else:
                rho = MN*k/(4*np.pi); S = np.linalg.solve(np.eye(2)+1j*rho*K2, np.eye(2)-1j*rho*K2)
                d0 = 0.5*np.angle(S[0,0]); res.append((k/np.tan(d0) - tg)/sg)
                if idx == 3 and len(x)>=3:
                    d1 = 0.5*np.angle(S[1,1]); s2e = (S[0,1]/(1j*np.exp(1j*(d0+d1)))).real
                    res.append((np.degrees(0.5*np.arcsin(np.clip(s2e,-1,1))) - 2.1)/0.5)
        if len(x)>=3: res.append(x[1]/10.0); res.append(x[2]/10.0)
        if len(x)>=4: res.append(x[3]/2.0)
        return np.array(res)
    s3 = least_squares(ev3S1, [-0.8] if order=='LO' else ([-1.0,1.0,-0.5] if order in ('NLO','N2LO') else [-1.0,1.0,-0.5,0.0]), xtol=1e-10, ftol=1e-10)
    ct['C0_3S1'] = s3.x[0]*1e-4
    if len(s3.x)>=3: ct['C2_3S1'] = s3.x[1]*1e-9; ct['Ceps1'] = s3.x[2]*1e-9
    if len(s3.x)>=4: ct['D4_3S1'] = s3.x[3]*1e-14

    if order != 'LO':
        cP = precomp([k25, k50, k100])
        for key, cn, dn, d25, d50, d100, cpl, ci in [
            (('S0_J1',0),'C_1P1','D_1P1',-6.5,-9.9,-14.6,False,0.0),
            (('3P0',1),  'C_3P0','D_3P0',+8.6,+11.5,+9.4,False,+0.6),
            (('S1u_J1',1),'C_3P1','D_3P1',-4.9,-8.3,-13.2,False,+0.2),
            (('S1c_J2',1),'C_3P2','D_3P2',+2.5,+5.9,+11.0,True,-0.2),
        ]:
            def evP(x):
                cl = ct.copy(); cl[cn] = x[0]*1e-9
                if len(x)>=2: cl[dn] = x[1]*1e-14
                pfits = [(k25,d25,0.5),(k50,d50,1.0)] if order in ('NLO','N2LO') else [(k25,d25,0.5),(k50,d50,0.8),(k100,d100,1.0)]
                res = []
                for k, dtg, sg in pfits:
                    pts, pw = cP[k]; pwc = add_contacts_and_reg({key:pw[key]}, pts, pts, order, cl, reg_type, Lambda, n_exp)
                    N = len(Q_LS); den = k**2 - Q_LS**2; pf = MN/(2*np.pi**2)
                    w1 = np.empty(N+1); w1[:N] = pf*WQ_LS*Q_LS**2/den; w1[N] = -pf*k**2*np.sum(WQ_LS/den)
                    if not cpl:
                        V = pwc[key]; Kkk = np.linalg.solve(np.eye(N+1)-V*w1[None,:], V[:,N])[N]
                        dp = np.degrees(np.arctan(-(MN*k/(4*np.pi))*Kkk))
                    else:
                        Vmm,Vpp,Vpm,Vmp = pwc[key]; M=N+1; Vf=np.block([[Vmm,Vmp],[Vpm,Vpp]]); wf=np.concatenate([w1,w1])
                        Kc = np.linalg.solve(np.eye(2*M)-Vf*wf[None,:], np.column_stack([Vf[:,N], Vf[:,M+N]]))
                        K2 = np.array([[Kc[N,0],Kc[N,1]],[Kc[M+N,0],Kc[M+N,1]]]); rho = MN*k/(4*np.pi)
                        S = np.linalg.solve(np.eye(2)+1j*rho*K2, np.eye(2)-1j*rho*K2); dp = np.degrees(0.5*np.angle(S[0,0]))
                    res.append((dp - dtg)/sg)
                res.append(x[0]/8.0)
                if len(x)>=2: res.append(x[1]/1.5)
                return np.array(res)
            if order in ('NLO','N2LO'): sp = least_squares(evP, [ci], bounds=([-10.0],[10.0]), xtol=1e-10, ftol=1e-10)
            else: sp = least_squares(evP, [ci,0.0], bounds=([-10.0,-0.05],[10.0,10.0]), xtol=1e-10, ftol=1e-10)
            ct[cn] = sp.x[0]*1e-9
            if len(sp.x)>=2: ct[dn] = sp.x[1]*1e-14
    return ct

def verify_no_spurious_bound_states(order, lec, ct, reg_type, Lambda, n_exp):
    kappa = np.sqrt(MN * 10.0)
    W_vac = -(MN/(2*np.pi**2)) * WQ_LS * Q_LS**2 / (Q_LS**2 + kappa**2)
    pw = add_contacts_and_reg(project_pw_grid(Q_LS, Q_LS, lambda q2: V2N_pion_q(q2, order, lec, reg_type, Lambda, n_exp), J_max=3),
                              Q_LS, Q_LS, order, ct, reg_type, Lambda, n_exp)
    me = 1e9
    for val in pw.values():
        if isinstance(val, tuple):
            Vmm,Vpp,Vpm,Vmp = val; V = np.block([[Vmm,Vmp],[Vpm,Vpp]]); wf = np.concatenate([W_vac,W_vac])
        else: V = val; wf = W_vac
        e = float(np.min(np.linalg.eigvals(np.eye(len(wf)) - V*wf[None,:]).real))
        if e < me: me = e
    assert me > 0.05, f"Spurious deep bound state: {reg_type} L={Lambda} {order}: min_eig={me:.3f}"
    return me

# 3N HF basis engine (6D Sobol)
PERMS3 = list(permutations(range(3)))
def _init_s3():
    def k3(a,b,c): return np.kron(np.kron(a,b),c)
    T3 = [[k3(PAULI[a],I2,I2), k3(I2,PAULI[a],I2), k3(I2,I2,PAULI[a])] for a in range(3)]
    T3 = [[T3[a][i] for a in range(3)] for i in range(3)]
    td = lambda i,j: sum(T3[i][a]@T3[j][a] for a in range(3))
    tc = lambda i,j,k: sum(s*(T3[i][a]@T3[j][b]@T3[k][c]) for a,b,c,s in EPS3)
    P8 = []; SG3 = []
    for p in PERMS3:
        M = np.zeros((8,8), complex)
        for idx in range(8):
            b = [(idx>>(2-i))&1 for i in range(3)]; pb = [b[p[i]] for i in range(3)]
            M[idx, (pb[0]<<2)|(pb[1]<<1)|pb[2]] = 1.0
        P8.append(M); SG3.append(_perm_sign(p))
    iso3 = {'SNM':{}, 'PNM':{}}
    for nm, M in [('t02',td(0,2)),('t12',td(1,2)),('t02x1',tc(0,2,1)),('t_ct',td(0,1)+td(1,2)+td(0,2))]:
        iso3['SNM'][nm] = np.array([np.trace(P8[i]@M) for i in range(6)], complex)
        iso3['PNM'][nm] = np.array([M[7,7] for _ in range(6)], complex)
    return SG3, iso3
SG3, ISO3 = _init_s3()
_SOBOL6 = np.clip(qmc.Sobol(d=6, scramble=True, seed=2026).random_base2(m=14), 1e-12, 1-1e-12)
def _u3(U):
    r0=np.cbrt(U[:,0]); r1=np.cbrt(U[:,1]); c1=2*U[:,2]-1; s1=np.sqrt(np.maximum(0,1-c1**2))
    r2=np.cbrt(U[:,3]); c2=2*U[:,4]-1; s2=np.sqrt(np.maximum(0,1-c2**2)); ph2=2*np.pi*U[:,5]; N=len(r0)
    return (np.column_stack([np.zeros(N),np.zeros(N),r0]), np.column_stack([r1*s1,np.zeros(N),r1*c1]),
            np.column_stack([r2*s2*np.cos(ph2),r2*s2*np.sin(ph2),r2*c2]))
_U3_P0, _U3_P1, _U3_P2 = _u3(_SOBOL6)

def _str3(p, v0, v1, v2):
    vis=[False]*3; vs=[v0,v1,v2]; res=None
    for i in range(3):
        if not vis[i]:
            cyc=[]; cur=i
            while not vis[cur]: vis[cur]=True; cyc.append(cur); cur=p[cur]
            wl = [vs[j] for j in cyc if vs[j] is not None][::-1]; k=len(wl)
            if k==0: f=2.0
            elif k==1: return 0.0
            elif k==2: f=2.0*np.sum(wl[0]*wl[1], axis=-1)
            else: f=2j*np.sum(wl[0]*np.cross(wl[1],wl[2]), axis=-1)
            res = f if res is None else res*f
    return res

def compute_3n_hf_basis(kF, mode='SNM', reg_type='nonlocal', Lambda=500.0, n_exp=2):
    p0=kF*_U3_P0; p1=kF*_U3_P1; p2=kF*_U3_P2; ps=[p0,p1,p2]; N=len(p0)
    g_deg = 2.0 if mode=='PNM' else 4.0; iso = ISO3[mode]
    pbar = (p0+p1+p2)/3.0; Pj2 = 0.5*sum(np.sum((p-pbar)**2, axis=-1) for p in ps)
    n_ct = 2 if reg_type=='local' else n_exp
    f_nl = np.exp(-2.0*(Pj2/Lambda**2)**n_ct) if Lambda is not None else np.ones(N)
    bc1=np.zeros(N); bc3=np.zeros(N); bc4=np.zeros(N); bcD=np.zeros(N); bcE=np.zeros(N)
    for pidx, p in enumerate(PERMS3):
        sgn = SG3[pidx]
        if abs(iso['t_ct'][pidx]) > 1e-14:
            bcE += (sgn/6.0)*(iso['t_ct'][pidx]*_str3(p,None,None,None)).real * f_nl / (FPI**4*LAM_CHI)
        if pidx == 0: continue
        q0 = ps[p[0]]-p0; q2 = ps[p[2]]-p2; q0_2 = np.sum(q0*q0,axis=-1); q2_2 = np.sum(q2*q2,axis=-1)
        w0_2 = q0_2+MPI**2; w2_2 = q2_2+MPI**2
        if reg_type=='local' and Lambda is not None:
            r0 = np.exp(-(q0_2/Lambda**2)**n_exp); r2 = np.exp(-(q2_2/Lambda**2)**n_exp)
            r2p = r0*r2; r1p = r2*np.sqrt(f_nl)
        else: r2p = f_nl; r1p = f_nl
        if p[0]!=0 and p[2]!=2:
            pf = (0.5*sgn)*(GA**2/(4*FPI**4))*r2p/(w0_2*w2_2); ts = _str3(p, q0, None, q2)
            bc1 += (pf*(-4*MPI**2)*iso['t02'][pidx]*ts).real
            bc3 += (pf*(2*np.sum(q0*q2,axis=-1))*iso['t02'][pidx]*ts).real
            if abs(iso['t02x1'][pidx])>1e-14: bc4 += (pf*iso['t02x1'][pidx]*_str3(p,q0,np.cross(q0,q2),q2)).real
        if p[2]!=2:
            pd = (0.5*sgn)*(-(GA/(8*FPI**4*LAM_CHI)))*r1p/w2_2
            bcD += (pd*(iso['t02'][pidx]*_str3(p,q2,None,q2) + iso['t12'][pidx]*_str3(p,None,q2,q2))).real
    vol = (1.0/g_deg)*(kF**3/(6*np.pi**2))**2
    return dict(c1=vol*float(np.mean(bc1)), c3=vol*float(np.mean(bc3)), c4=vol*float(np.mean(bc4)),
                cD=vol*float(np.mean(bcD)), cE=vol*float(np.mean(bcE)))

X16, W16 = leggauss(16); Z10, WZ10 = leggauss(10)
XP7, WP7 = leggauss(7); X4, W4 = leggauss(4); XQ1, WQ1 = leggauss(6); XQ2, WQ2 = leggauss(10)

def compute_hkw_spectators(kF, mode, reg_type, Lambda, n_exp):
    g_deg = 2.0 if mode=='PNM' else 4.0; n = g_deg*kF**3/(6*np.pi**2); p_avg = np.sqrt(0.6)*kF
    ka = 0.5*kF*(X16+1); wka = 0.5*kF*W16
    q2kp = ka[:,None]**2 + p_avg**2 - 2*ka[:,None]*p_avg*Z10[None,:]
    meas = (ka[:,None]**2*wka[:,None]*WZ10[None,:])/(4*np.pi**2)
    if reg_type=='nonlocal' and Lambda is not None:
        f2k = np.exp(-2.0*((p_avg**2 + 0.75*ka**2)/Lambda**2)**n_exp)
        n_eff = g_deg*float(np.sum(ka**2*wka*f2k))/(2*np.pi**2)
        J2_eff = float(np.sum(meas*(q2kp/(q2kp+MPI**2))*f2k[:,None]))
    elif reg_type=='local' and Lambda is not None:
        n_eff = n; fl = np.exp(-(q2kp/Lambda**2)**n_exp)
        J2_eff = float(np.sum(meas*(q2kp/(q2kp+MPI**2))*fl))
    else:
        n_eff = n; J2_eff = float(np.sum(meas*(q2kp/(q2kp+MPI**2))))
    return n, n_eff, J2_eff

def build_no2b_3n_pot(kF, c1e, c3e, c4e, cD, cE, e3n_hf_exact, mode, reg_type, Lambda, n_exp):
    n, n_eff, J2_eff = compute_hkw_spectators(kF, mode, reg_type, Lambda, n_exp)
    F2 = (2*GA**2/(3*FPI**4))*((-c3e+2*c4e) if mode=='SNM' else (-c3e))*J2_eff
    F4 = -(GA*cD/(8*FPI**4*LAM_CHI))*n_eff if mode=='SNM' else 0.0
    def v_ope_med(q2):
        q2 = np.asarray(q2, float)
        F1 = (GA**2*n_eff/(2*FPI**4))*(2*c1e*MPI**2 + c3e*q2)/(q2+MPI**2)
        if reg_type=='local' and Lambda is not None:
            fl = np.exp(-(q2/Lambda**2)**n_exp); pf = (F1*fl**2 + (F2+F4)*fl)/(q2+MPI**2)
        else: pf = (F1+F2+F4)/(q2+MPI**2)
        z = np.zeros_like(q2)
        return z, z, z, (1/3)*q2*pf, z, (1/3)*pf
    phf = 0.5*kF*(X16+1); wph = 0.5*kF*W16; Whf = (1/6)*(kF-phf)**2*(2*kF+phf)
    pw1 = project_pw_grid(phf, phf, v_ope_med, J_max=3)
    f12 = f_reg_2n(phf, Lambda, n_exp)**2 if reg_type=='nonlocal' else np.ones_like(phf)
    wT = lambda T: (1.0 if T==1 else 0.0) if mode=='PNM' else float(2*T+1)
    vs = np.zeros_like(phf)
    for (ch, T), val in pw1.items():
        wt = wT(T)
        if wt == 0: continue
        J = 0 if ch=='3P0' else int(ch.split('J')[1])
        d = (np.diag(val[0])+np.diag(val[1])) if isinstance(val, tuple) else np.diag(val)
        vs += (2*J+1)*wt*d*f12
    E_ope = (2/np.pi**4)/n * float(np.sum(wph*phf**2*Whf*vs))
    degS = 1.0 if mode=='PNM' else 6.0; n_ct = 2 if reg_type=='local' else n_exp
    Eu = (2/np.pi**4)/n * float(np.sum(wph*phf**2*Whf*degS*f_reg_2n(phf, Lambda, n_ct)**2))
    return v_ope_med, float((3.0*e3n_hf_exact - E_ope)/max(Eu, 1e-30))

def compute_2n3n_bhf_mbpt(kF, order, lec, ct, mode, reg_type, Lambda, n_exp, v_ope_med=None, VC_res=0.0, e3n_hf=0.0, J_max=4):
    g_deg = 2.0 if mode=='PNM' else 4.0; n = g_deg*kF**3/(6*np.pi**2)
    wT = lambda T: (1.0 if T==1 else 0.0) if mode=='PNM' else float(2*T+1)
    ct_e = ct.copy(); ct_e['C0_1S0'] += VC_res/3.0; ct_e['C0_3S1'] += VC_res/3.0
    ct_s = ct.copy(); ct_s['C0_1S0'] += VC_res/2.0; ct_s['C0_3S1'] += VC_res/2.0
    def comb_q(q2):
        v = V2N_pion_q(q2, order, lec, reg_type, Lambda, n_exp)
        return tuple(a + b/3.0 for a,b in zip(v, v_ope_med(q2))) if v_ope_med is not None else v
    def sig_q(q2):
        v = V2N_pion_q(q2, order, lec, reg_type, Lambda, n_exp)
        return tuple(a + b/2.0 for a,b in zip(v, v_ope_med(q2))) if v_ope_med is not None else v
    phf = 0.5*kF*(X16+1); wph = 0.5*kF*W16; Whf = (1/6)*(kF-phf)**2*(2*kF+phf)
    def diag_sum(pw):
        vs = np.zeros_like(phf)
        for (ch, T), val in pw.items():
            wt = wT(T)
            if wt == 0: continue
            J = 0 if ch=='3P0' else int(ch.split('J')[1])
            vs += (2*J+1)*wt*((np.diag(val[0])+np.diag(val[1])) if isinstance(val, tuple) else np.diag(val))
        return vs
    Vs = diag_sum(add_contacts_and_reg(project_pw_grid(phf,phf,sig_q,J_max=J_max), phf,phf,order,ct_s,reg_type,Lambda,n_exp))
    Vspl = CubicSpline(np.concatenate([[0.0], phf]), np.concatenate([[Vs[0]], Vs]))
    def sigk(kv):
        pr = 0.5*np.sqrt(np.maximum(0.0, kv**2+phf[:,None]**2-2*kv*phf[:,None]*Z10[None,:]))
        return (2.0/(g_deg*4*np.pi**2))*np.sum(wph[:,None]*phf[:,None]**2*WZ10[None,:]*Vspl(np.minimum(pr, kF)))
    dk = 0.02*kF
    ms_r = float(np.clip(1.0/(MN*max((1/MN)+(1/kF)*(sigk(kF+dk)-sigk(kF-dk))/(2*dk), 0.25/MN)), 0.45, 1.35))
    ms = ms_r * MN
    V2d = diag_sum(add_contacts_and_reg(project_pw_grid(phf,phf,lambda q2: V2N_pion_q(q2,order,lec,reg_type,Lambda,n_exp),J_max=J_max),
                                        phf,phf,order,ct,reg_type,Lambda,n_exp))
    E1_2N = (2/np.pi**4)/n * float(np.sum(wph*phf**2*Whf*V2d))

    q_cap = max(2.8*Lambda, 2.3*kF+500.0); Pa = 0.5*kF*(XP7+1); wPa = 0.5*kF*WP7
    a_e2 = 0.0; a_gf = 0.0; a_gm = 0.0
    for iP, P in enumerate(Pa):
        pm = kF-P; pmx = np.sqrt(max(0.0, kF**2-P**2))
        if pmx < 1e-8: continue
        pA = 0.5*pm*(X4+1); wpA = 0.5*pm*W4; pB = 0.5*(pmx-pm)*X4+0.5*(pmx+pm); wpB = 0.5*(pmx-pm)*W4
        pin = np.concatenate([pA,pB]); wpin = np.concatenate([wpA,wpB])
        qh = np.concatenate([np.ones_like(pA), (kF**2-P**2-pB**2)/np.maximum(2*P*pB,1e-30)])
        ppm = kF+P
        q1 = 0.5*(ppm-pmx)*XQ1+0.5*(ppm+pmx); w1 = 0.5*(ppm-pmx)*WQ1
        q2 = 0.5*(q_cap-ppm)*XQ2+0.5*(q_cap+ppm); w2 = 0.5*(q_cap-ppm)*WQ2
        qo = np.concatenate([q1,q2]); wqo = np.concatenate([w1,w2])
        qpo = np.concatenate([(P**2+q1**2-kF**2)/np.maximum(2*P*q1,1e-30), np.ones_like(q2)])
        ak = np.concatenate([pin, qo]); ni = len(pin); no = len(qo)
        pw = add_contacts_and_reg(project_pw_grid(ak,ak,comb_q,J_max=J_max), ak,ak,order,ct_e,reg_type,Lambda,n_exp)
        E2s = np.zeros(ni); Gcf = np.zeros(ni); Gcm = np.zeros(ni)
        pff = MN/(2*np.pi**2); pfm = ms/(2*np.pi**2)
        for (ch, T), val in pw.items():
            wt = wT(T)
            if wt == 0: continue
            J = 0 if ch=='3P0' else int(ch.split('J')[1]); deg = (2*J+1)*wt
            if not isinstance(val, tuple):
                Voi = val[ni:,:ni]; Voo = val[ni:,ni:]
                for ip in range(ni):
                    bw = wqo*qo**2*qpo/(pin[ip]**2-qo**2); Wf=pff*bw; Wm=pfm*bw
                    E2s[ip] += deg*np.sum(Wf*Voi[:,ip]**2)
                    Gcf[ip] += deg*np.dot(Voi[:,ip], Wf*np.linalg.solve(np.eye(no)-Voo*Wf[None,:], Voi[:,ip]))
                    Gcm[ip] += deg*np.dot(Voi[:,ip], Wm*np.linalg.solve(np.eye(no)-Voo*Wm[None,:], Voi[:,ip]))
            else:
                Vmm,Vpp,Vpm,Vmp = val; Vf = np.block([[Vmm,Vmp],[Vpm,Vpp]]); M=ni+no
                ii = np.concatenate([np.arange(ni), np.arange(M,M+ni)])
                io = np.concatenate([np.arange(ni,M), np.arange(M+ni,2*M)])
                Voi = Vf[np.ix_(io,ii)]; Voo = Vf[np.ix_(io,io)]
                for ip in range(ni):
                    bw = wqo*qo**2*qpo/(pin[ip]**2-qo**2); Wf=np.concatenate([pff*bw,pff*bw]); Wm=np.concatenate([pfm*bw,pfm*bw])
                    cols = Voi[:,[ip,ni+ip]]
                    E2s[ip] += deg*np.sum(Wf[:,None]*cols**2)
                    Gcf[ip] += deg*np.sum(cols*(Wf[:,None]*np.linalg.solve(np.eye(2*no)-Voo*Wf[None,:], cols)))
                    Gcm[ip] += deg*np.sum(cols*(Wm[:,None]*np.linalg.solve(np.eye(2*no)-Voo*Wm[None,:], cols)))
        wP = wPa[iP]*P**2
        a_e2 += wP*np.sum(wpin*pin**2*qh*E2s); a_gf += wP*np.sum(wpin*pin**2*qh*Gcf); a_gm += wP*np.sum(wpin*pin**2*qh*Gcm)
    fac = (2/np.pi**4)/n
    Ek = 0.3*kF**2/MN + (-(3/56)*kF**4/MN**3 if order=='N4LO' else 0.0)
    return dict(E_kin=Ek, E1_2N=E1_2N, E1_3N=e3n_hf, E2_free=fac*a_e2, Ecorr_free=fac*a_gf, Ecorr_ms=fac*a_gm,
                E_tot_free=Ek+E1_2N+e3n_hf+fac*a_gf, E_tot_ms=Ek+E1_2N+e3n_hf+fac*a_gm, m_star_ratio=ms_r)

def get_eff_3n_lecs(order, lec):
    c1, c3, c4 = lec['c1'], lec['c3'], lec['c4']
    if order in ('N3LO','N4LO'): c3 += DELTA_C3_N3LO; c4 += DELTA_C4_N3LO
    if order == 'N4LO': c3 *= (1+DELTA_C3_N4LO_FAC); c4 *= (1+DELTA_C3_N4LO_FAC)
    return c1, c3, c4

def calibrate_cD_cE_snm(order, lec, ct, CT_lo, reg_type, Lambda, n_exp):
    c1e, c3e, c4e = get_eff_3n_lecs(order, lec)
    n_pts = np.array([0.145, 0.160, 0.175]); kF_pts = HC*(1.5*np.pi**2*n_pts)**(1/3)
    b3_pts = [compute_3n_hf_basis(kf, 'SNM', reg_type, Lambda, n_exp) for kf in kF_pts]
    e4_pts = [0.0,0.0,0.0]
    if order in ('N3LO','N4LO'):
        p4 = dict(gA=GA, fpi=FPI, mpi=MPI, CT=CT_lo, c1=lec['c1'], c3=lec['c3'], c4=lec['c4'], D_lec=0.0)
        e4_pts = [compute_4n_hf(kf, p4, 'SNM', reg_type, Lambda, n_exp)['N3LO_tot'] for kf in kF_pts]
    n_ct = 2 if reg_type=='local' else n_exp; cache = []
    for kf in kF_pts:
        n, n_eff, J2_eff = compute_hkw_spectators(kf, 'SNM', reg_type, Lambda, n_exp)
        F2 = (2*GA**2/(3*FPI**4))*(-c3e+2*c4e)*J2_eff; F4u = -(GA/(8*FPI**4*LAM_CHI))*n_eff
        def vb_q(q2):
            v2 = V2N_pion_q(q2, order, lec, reg_type, Lambda, n_exp); q2 = np.asarray(q2, float)
            F1 = (GA**2*n_eff/(2*FPI**4))*(2*c1e*MPI**2+c3e*q2)/(q2+MPI**2)
            fl = np.exp(-(q2/Lambda**2)**n_exp) if (reg_type=='local' and Lambda) else 1.0
            pf = (1/3)*(F1*fl**2 + F2*fl)/(q2+MPI**2) if reg_type=='local' else (1/3)*(F1+F2)/(q2+MPI**2)
            return (v2[0], v2[1], v2[2], v2[3]+(1/3)*q2*pf, v2[4], v2[5]+(1/3)*pf)
        def vf4_q(q2):
            q2 = np.asarray(q2, float)
            pf = (1/3)*F4u/(q2+MPI**2)*(np.exp(-(q2/Lambda**2)**n_exp) if (reg_type=='local' and Lambda) else 1.0)
            z = np.zeros_like(q2); return z,z,z,(1/3)*q2*pf,z,(1/3)*pf
        phf = 0.5*kf*(X16+1); wph = 0.5*kf*W16; Whf = (1/6)*(kf-phf)**2*(2*kf+phf)
        f12h = f_reg_2n(phf,Lambda,n_exp)**2 if reg_type=='nonlocal' else np.ones_like(phf)
        def shf(pwd, mf=None):
            vs = np.zeros_like(phf)
            for (ch, T), val in pwd.items():
                J = 0 if ch=='3P0' else int(ch.split('J')[1])
                d = (np.diag(val[0])+np.diag(val[1])) if isinstance(val, tuple) else np.diag(val)
                vs += (2*J+1)*(2*T+1)*(d*mf if mf is not None else d)
            return (2/np.pi**4)/n * float(np.sum(wph*phf**2*Whf*vs))
        E12 = shf(add_contacts_and_reg(project_pw_grid(phf,phf,lambda q2: V2N_pion_q(q2,order,lec,reg_type,Lambda,n_exp),4),
                                       phf,phf,order,ct,reg_type,Lambda,n_exp))
        def vf12(q2):
            q2 = np.asarray(q2, float); F1 = (GA**2*n_eff/(2*FPI**4))*(2*c1e*MPI**2+c3e*q2)/(q2+MPI**2)
            fl = np.exp(-(q2/Lambda**2)**n_exp) if (reg_type=='local' and Lambda) else 1.0
            pf = (F1*fl**2+F2*fl)/(q2+MPI**2) if reg_type=='local' else (F1+F2)/(q2+MPI**2)
            z = np.zeros_like(q2); return z,z,z,(1/3)*q2*pf,z,(1/3)*pf
        Ef12 = shf(project_pw_grid(phf,phf,vf12,3), f12h)
        Ef4u = 3.0*shf(project_pw_grid(phf,phf,vf4_q,3), f12h)
        EuVC = (2/np.pi**4)/n * float(np.sum(wph*phf**2*Whf*6.0*f_reg_2n(phf,Lambda,n_ct)**2))
        Ek = 0.3*kf**2/MN + (-(3/56)*kf**4/MN**3 if order=='N4LO' else 0.0)
        q_cap = max(2.8*Lambda, 2.3*kf+500.0); Pa = 0.5*kf*(XP7+1); wPa = 0.5*kf*WP7; zct = {k:0.0 for k in ct}
        pblks = []
        for iP, P in enumerate(Pa):
            pm=kf-P; pmx=np.sqrt(max(0.0, kf**2-P**2))
            if pmx<1e-8: continue
            pA=0.5*pm*(X4+1); wpA=0.5*pm*W4; pB=0.5*(pmx-pm)*X4+0.5*(pmx+pm); wpB=0.5*(pmx-pm)*W4
            pin=np.concatenate([pA,pB]); wpin=np.concatenate([wpA,wpB])
            qh=np.concatenate([np.ones_like(pA), (kf**2-P**2-pB**2)/np.maximum(2*P*pB,1e-30)])
            ppm=kf+P; q1=0.5*(ppm-pmx)*XQ1+0.5*(ppm+pmx); w1=0.5*(ppm-pmx)*WQ1
            q2=0.5*(q_cap-ppm)*XQ2+0.5*(q_cap+ppm); w2=0.5*(q_cap-ppm)*WQ2
            qo=np.concatenate([q1,q2]); wqo=np.concatenate([w1,w2])
            qpo=np.concatenate([(P**2+q1**2-kf**2)/np.maximum(2*P*q1,1e-30), np.ones_like(q2)])
            ak=np.concatenate([pin,qo])
            pwb = add_contacts_and_reg(project_pw_grid(ak,ak,vb_q,4), ak,ak,order,ct,reg_type,Lambda,n_exp)
            pw4 = add_contacts_and_reg(project_pw_grid(ak,ak,vf4_q,4), ak,ak,order,zct,reg_type,Lambda,n_exp)
            fc12 = f_reg_2n(ak,Lambda,n_ct)[:,None]*f_reg_2n(ak,Lambda,n_ct)[None,:]
            if order=='N4LO': fc12 *= (MN/np.sqrt(MN**2+ak[:,None]**2))**0.5*(MN/np.sqrt(MN**2+ak[None,:]**2))**0.5
            pblks.append((wPa[iP]*P**2, pin, wpin, qh, qo, wqo, qpo, pwb, pw4, fc12))
        cache.append((n, Ek, E12, Ef12, Ef4u, EuVC, pblks))

    def evE(idx, cD, cE):
        b = b3_pts[idx]; e3 = b['c1']*c1e+b['c3']*c3e+b['c4']*c4e+b['cD']*cD+b['cE']*cE
        n, Ek, E12, Ef12, Ef4u, EuVC, pblks = cache[idx]
        VCb = ((3*e3 - (Ef12 + cD*Ef4u))/max(EuVC,1e-30))/3.0; acc = 0.0; pff = MN/(2*np.pi**2)
        for wP, pin, wpin, qh, qo, wqo, qpo, pwb, pw4, fc12 in pblks:
            ni=len(pin); no=len(qo); Gc=np.zeros(ni)
            for (ch, T), vb in pwb.items():
                J = 0 if ch=='3P0' else int(ch.split('J')[1]); deg=(2*J+1)*(2*T+1); v4=pw4[(ch,T)]
                if not isinstance(vb, tuple):
                    V = vb + cD*v4 + (VCb*fc12 if (ch,T)==('S0_J0',1) else 0.0)
                    Voi=V[ni:,:ni]; Voo=V[ni:,ni:]
                    for ip in range(ni):
                        Wf = pff*wqo*qo**2*qpo/(pin[ip]**2-qo**2)
                        Gc[ip] += deg*np.dot(Voi[:,ip], Wf*np.linalg.solve(np.eye(no)-Voo*Wf[None,:], Voi[:,ip]))
                else:
                    Vmm=vb[0]+cD*v4[0]+(VCb*fc12 if (ch,T)==('S1c_J1',0) else 0.0)
                    Vf=np.block([[Vmm, vb[3]+cD*v4[3]],[vb[2]+cD*v4[2], vb[1]+cD*v4[1]]]); M=ni+no
                    ii=np.concatenate([np.arange(ni),np.arange(M,M+ni)]); io=np.concatenate([np.arange(ni,M),np.arange(M+ni,2*M)])
                    Voi=Vf[np.ix_(io,ii)]; Voo=Vf[np.ix_(io,io)]
                    for ip in range(ni):
                        bw = pff*wqo*qo**2*qpo/(pin[ip]**2-qo**2); Wf=np.concatenate([bw,bw]); cols=Voi[:,[ip,ni+ip]]
                        Gc[ip] += deg*np.sum(cols*(Wf[:,None]*np.linalg.solve(np.eye(2*no)-Voo*Wf[None,:], cols)))
            acc += wP*np.sum(wpin*pin**2*qh*Gc)
        return Ek + E12 + e3 + (2/np.pi**4)/n * acc + e4_pts[idx]

    sol = least_squares(lambda x: np.array([(evE(1,x[0],x[1])+16.0)/0.15,
                                            (N0**2*(evE(2,x[0],x[1])-evE(0,x[0],x[1]))/(n_pts[2]-n_pts[0]))/0.25,
                                            x[0]/2.0, x[1]/2.5]),
                        [0.0, -0.5], bounds=([-4.0,-3.0],[4.0,3.0]), xtol=1e-6, ftol=1e-6)
    return float(sol.x[0]), float(sol.x[1])

def _run_one_config(args):
    rtype, Lam, n_exp, lec_tag, lec, n_ratios = args
    n_grid = n_ratios * N0; cid = f"{rtype}_L{int(Lam)}_n{n_exp}_{lec_tag}"
    cts = {}; min_eigs = {}
    for ord_ in ['LO','NLO','N2LO','N3LO','N4LO']:
        cts[ord_] = calibrate_2n_clean(ord_, lec, rtype, Lam, n_exp)
        min_eigs[ord_] = verify_no_spurious_bound_states(ord_, lec, cts[ord_], rtype, Lam, n_exp)
    CT_lo = 0.25 * (cts['LO']['C0_3S1'] - cts['LO']['C0_1S0'])
    cDcE = {o: calibrate_cD_cE_snm(o, lec, cts[o], CT_lo, rtype, Lam, n_exp) for o in ['N2LO','N3LO','N4LO']}
    cfg = {'CT_lo': CT_lo, 'cDcE': cDcE, 'min_vac_eig': min(min_eigs.values()), 'PNM': {}, 'SNM': {}}
    for mode in ['PNM', 'SNM']:
        g_deg = 2.0 if mode=='PNM' else 4.0; kFs = HC*(6*np.pi**2*n_grid/g_deg)**(1/3)
        b3l = [compute_3n_hf_basis(kf, mode, rtype, Lam, n_exp) for kf in kFs]
        cDn4, _ = cDcE['N4LO']
        p4 = dict(gA=GA, fpi=FPI, mpi=MPI, CT=CT_lo, c1=lec['c1'], c3=lec['c3'], c4=lec['c4'], D_lec=cDn4/(FPI**2*LAM_CHI))
        e4l = [compute_4n_hf(kf, p4, mode, rtype, Lam, n_exp) for kf in kFs]
        mr = {'n_ratios': n_ratios.tolist(), 'kFs': kFs.tolist(), 'orders': {}, '4N': e4l}
        for ord_ in ['LO','NLO','N2LO','N3LO','N4LO']:
            Ef=[]; Em=[]; E2=[]; Ek=[]; E12=[]; E13=[]; E4=[]; msl=[]
            for idx, kf in enumerate(kFs):
                if ord_ in ('LO','NLO'): e3=0.0; vo=None; VC=0.0
                else:
                    c1e,c3e,c4e = get_eff_3n_lecs(ord_, lec); cD,cE = cDcE[ord_]; b = b3l[idx]
                    e3 = b['c1']*c1e+b['c3']*c3e+b['c4']*c4e+b['cD']*cD+b['cE']*cE
                    vo, VC = build_no2b_3n_pot(kf, c1e,c3e,c4e,cD,cE,e3, mode, rtype, Lam, n_exp)
                r = compute_2n3n_bhf_mbpt(kf, ord_, lec, cts[ord_], mode, rtype, Lam, n_exp, vo, VC, e3)
                e4a = e4l[idx]['N3LO_tot'] if ord_ in ('N3LO','N4LO') else 0.0
                Ef.append(r['E_tot_free']+e4a); Em.append(r['E_tot_ms']+e4a)
                E2.append(r['E_kin']+r['E1_2N']+r['E1_3N']+r['E2_free']+e4a)
                Ek.append(r['E_kin']); E12.append(r['E1_2N']); E13.append(r['E1_3N']); E4.append(e4a); msl.append(r['m_star_ratio'])
            mr['orders'][ord_] = dict(
                E_free=Ef, E_ms=Em, E_mbpt2=E2, E_kin=Ek, E1_2N=E12, E1_3N=E13, E4=E4, mstar=msl,
                P_free=(n_grid**2*CubicSpline(n_grid,Ef)(n_grid,1)).tolist(),
                P_ms=(n_grid**2*CubicSpline(n_grid,Em)(n_grid,1)).tolist(),
            )
        mr['P4_N3LO'] = (n_grid**2*CubicSpline(n_grid,[x['N3LO_tot'] for x in e4l])(n_grid,1)).tolist()
        mr['P4_N5LO_tree'] = (n_grid**2*CubicSpline(n_grid,[x['N5LO_tree_tot'] for x in e4l])(n_grid,1)).tolist()
        cfg[mode] = mr
    return cid, cfg

# ===========================================================================
# STAGE 1: CHIRAL LAGRANGIAN & ALPHA-INVARIANCE OF V_4pi + V_3piN
# ===========================================================================
def stage1_chiral_alpha():
    print("\n" + "="*88)
    print("STAGE 1: CHIRAL SU(2) LAGRANGIAN & EXACT ALPHA-INVARIANCE OF V_4pi + V_3piN = V^e + V^f")
    print("="*88)
    rng = np.random.default_rng(2025)
    q1 = rng.normal(size=3)*150; q2 = rng.normal(size=3)*150; q3 = rng.normal(size=3)*150; q4 = -(q1+q2+q3)
    qs = [q1, q2, q3, q4]; ws2 = [np.dot(q,q)+MPI**2 for q in qs]
    ss = [rng.normal(size=3) for _ in range(4)]; ts = [rng.normal(size=3) for _ in range(4)]

    # Verify Okubo factors for 4pi star (+1/(w1^2 w2^2 w3^2 w4^2)) and 3piN star (-1/(w1^2 w2^2 w3^2))
    p4 = [pion_op_matrix(4, {m: ('pi', None)}) for m in range(4)]
    p4_all = pion_op_matrix(4, {m: ('pi', None) for m in range(4)})
    r4 = compute_okubo_multilinear(4, [2.0,3.0,5.0,7.0], [('v4',p4_all)]+[(f'g{i}',p4[i]) for i in range(4)],
                                   all_commute_except(['v4','g0','g1','g2','g3'], []))
    assert abs(list(r4.values())[0].real/(16*2*3*5*7) - 1/(4*9*25*49)) < 1e-15
    p3 = [pion_op_matrix(3, {m: ('pi', None)}) for m in range(3)]
    p3_all = pion_op_matrix(3, {m: ('pi', None) for m in range(3)})
    r3 = compute_okubo_multilinear(3, [2.0,3.0,5.0], [('v3',p3_all)]+[(f'g{i}',p3[i]) for i in range(3)],
                                   all_commute_except(['v3','g0','g1','g2'], []))
    assert abs(list(r3.values())[0].real/(8*2*3*5) - (-1/(4*9*25))) < 1e-15

    vals = []
    for alpha in [0.0, 1/6, 0.25, -0.5, 1.7]:
        pf4 = (GA/(2*FPI))**4/np.prod(ws2)*np.prod([np.dot(ss[i],qs[i]) for i in range(4)])
        h4 = sum(np.dot(ts[a],ts[b])*np.dot(ts[c],ts[d])*(
            ((1-4*alpha)/(2*FPI**2))*(-np.dot(qs[b],qs[d])) + (-2*alpha/(2*FPI**2))*(-np.dot(qs[c],qs[d]))
            - ((8*alpha-1)/(8*FPI**2))*MPI**2) for a,b,c,d in permutations(range(4)))
        V4pi = pf4 * h4
        V3piN = 0.0
        for k in range(4):
            oth = [m for m in range(4) if m != k]
            pf3 = -(GA/(2*FPI))**3/np.prod([ws2[m] for m in oth])*np.prod([np.dot(ss[m],qs[m]) for m in oth])
            h3 = sum(np.dot(ts[a],ts[b])*np.dot(ts[k],ts[c])*((2*alpha-0.5)*np.dot(ss[k],qs[b])+alpha*np.dot(ss[k],qs[c]))
                     for a,b,c in permutations(oth))
            V3piN += pf3*(GA/(2*FPI**3))*h3
        vals.append(V4pi + V3piN)
    spread = max(vals) - min(vals)
    # Verify exact Epelbaum V^e + V^f decomposition
    pairings = [((0,1),(2,3)), ((0,2),(1,3)), ((0,3),(1,2))]
    pf4 = (GA/(2*FPI))**4/np.prod(ws2)*np.prod([np.dot(ss[i],qs[i]) for i in range(4)])
    Ve = pf4 * sum(np.dot(ts[a],ts[b])*np.dot(ts[c],ts[d])*(np.dot(qs[a],qs[b])+np.dot(qs[c],qs[d])-MPI**2)/FPI**2 for (a,b),(c,d) in pairings)
    Vf = sum((GA/(2*FPI))**3*(GA/(2*FPI**3))/np.prod([ws2[m] for m in range(4) if m!=k])
             * np.prod([np.dot(ss[m],qs[m]) for m in range(4) if m!=k]) * (-0.5)
             * np.dot(ts[a],ts[b])*np.dot(ts[k],ts[c])*np.dot(ss[k],qs[c])
             for k in range(4) for c in range(4) if c!=k for a,b in [tuple(m for m in range(4) if m not in (k,c))])
    err_ef = abs((Ve + Vf) - vals[0]) / abs(vals[0])
    print(f"  V_4pi + V_3piN spread across alpha in [-0.5, 1.7]: {spread:.3e} (rel {spread/abs(vals[0]):.2e})")
    print(f"  Exact V^e + V^f split relative error:              {err_ef:.2e}")
    assert spread < 1e-12*abs(vals[0]) and err_ef < 1e-12
    print("  [PASS] Stage 1 verified to machine precision.")

# ===========================================================================
# STAGE 2: OKUBO UT BENCHMARKS, EXACT N4LO VANISHING THEOREM, HEAVY-DELTA & CANONICAL N3LO/N5LO
# ===========================================================================
def stage2_okubo_theorem():
    print("\n" + "="*88)
    print("STAGE 2: OKUBO UT BENCHMARKS, COMPLETE N4LO (nu=5) VANISHING & HEAVY-DELTA DECOUPLING")
    print("="*88)
    w1, w2, w3 = 2.0, 3.0, 5.0
    # 2A. 5 Classic Benchmarks
    r0 = pion_op_matrix(1, {0: ('pi', None)}); I2m = np.eye(2, dtype=complex)
    b_ope = list(compute_okubo_multilinear(1, [w1], [('g1',r0),('g2',r0)], all_commute_except(['g1','g2'],[])).values())[0].real/(2*w1)
    assert abs(b_ope - (-1/w1**2)) < 1e-15
    q0 = pion_op_matrix(2, {0: ('pi', None)}); q1 = pion_op_matrix(2, {1: ('pi', None)})
    c_sp2 = pion_op_matrix(2, {0: ('pi', None), 1: ('pi', None)})
    c_Pi2 = pion_op_matrix(2, {0: ('Pi', w1), 1: ('Pi', w2)}); I4m = np.eye(4, dtype=complex)
    b_3n = list(compute_okubo_multilinear(2, [w1,w2], [('g1',q0),('c2',c_sp2),('g3',q1)], all_commute_except(['g1','c2','g3'],[])).values())[0].real/(4*w1*w2)
    assert abs(b_3n - 1/(w1**2*w2**2)) < 1e-15
    assert len(compute_okubo_multilinear(2, [w1,w2], [('g1',q0),('c2Pi',c_Pi2),('g3',q1)], all_commute_except(['g1','c2Pi','g3'],[]))) == 0
    assert len(compute_okubo_multilinear(2, [w1,w2], [('g1',q0),('g2a',q0),('g2b',q1),('g3',q1)], all_commute_except(['g1','g2a','g2b','g3'],[('g2a','g2b')]))) == 0
    assert len(compute_okubo_multilinear(1, [w1], [('C12',I2m),('g2',r0),('g3',r0)], all_commute_except(['C12','g2','g3'],[('C12','g2')]))) == 0
    print("  [PASS] All 5 classic Okubo UT benchmarks (OPE, N2LO 3NF c134, c2=0, nu=2 gA^4=0, gA^2 CT=0).")

    # 2B. EXHAUSTIVE graph-theoretic enumeration & Okubo UT audit of ALL connected L=0 A=4 trees:
    #   - ALL 17 N3LO (nu=4, sum Delta=0) topologies
    #   - ALL 17 static Delta_v=1 N4LO (nu=5) topologies (including CT+cE; c4pi yields 0 trees)
    #   - ALL 77 1/m_N recoil/kinetic N4LO topologies (H_T, H_{1pi}^{1/mN}, H_{3piN}^{1/mN})
    #   - ALL 6 static sum Delta_v=2 N5LO-tree topologies (c_i, c_D, c_E pairs)
    VD0 = [('g',1,1,0,0),('WT',1,2,1,0),('v3',1,3,0,0),('v4',0,4,0,0),('CT',2,0,0,0)]
    VD1_S = [('c134',1,2,0,1),('c2Pi',1,2,2,1),('cD',2,1,0,1),('cE',3,0,0,1),('c4pi',1,4,0,1)]
    VD1_R = [('T',1,0,0,1),('gPi',1,1,1,1),('v3Pi',1,3,1,1)]

    def _find_r(par, x):
        while par[x] != x: x = par[x]
        return x

    def _canon_tree(vl, na, pe):
        by_t = defaultdict(list)
        for ii, vv in enumerate(vl): by_t[vv[0]].append(ii)
        groups = list(by_t.values()); best = None
        for nperm in ALL_PERMS4:
            na_p = [tuple(sorted(nperm[n] for n in s)) for s in na]
            if max(len(g) for g in groups) <= 4:
                vpl = [list(permutations(g)) for g in groups]
                for combo in product(*vpl):
                    vm = [0]*len(vl)
                    for g, prm in zip(groups, combo):
                        for orig, new in zip(g, prm): vm[orig] = new
                    na_r = tuple(na_p[vm.index(kk)] for kk in range(len(vl)))
                    pe_r = tuple(sorted((min(vm[a], vm[b]), max(vm[a], vm[b])) for a, b in pe))
                    cand = (na_r, pe_r)
                    if best is None or cand < best: best = cand
            else:
                nbrs = [[] for _ in range(len(vl))]
                for a, b in pe: nbrs[a].append(b); nbrs[b].append(a)
                col = [(vl[ii][0], na_p[ii]) for ii in range(len(vl))]
                for _ in range(3): col = [(col[ii], tuple(sorted(col[jj] for jj in nbrs[ii]))) for ii in range(len(vl))]
                cand = (tuple(sorted(col)), tuple(sorted((min(col[a], col[b]), max(col[a], col[b])) for a, b in pe)))
                if best is None or cand < best: best = cand
        return best

    def _enum_trees(vlist):
        V = len(vlist); sp = sum(v[2] for v in vlist); sn = sum(v[1] for v in vlist)
        if sp % 2 != 0 or sn < 4 or sn + sp//2 != 3 + V: return []
        I_pi = sp // 2; nch = [list(combinations(range(4), v[1])) for v in vlist]
        seen = set(); out = []
        def bt_nuc(idx, na, par, deg):
            if idx == V:
                if any(d == 0 for d in deg): return
                he = [vi for vi, v in enumerate(vlist) for _ in range(v[2])]
                def bt_pi(rem, cp, pe):
                    if not rem:
                        if len({_find_r(cp, x) for x in range(4+V)}) == 1:
                            sig = _canon_tree(vlist, na, pe)
                            if sig not in seen: seen.add(sig); out.append((tuple(vlist), tuple(na), tuple(pe)))
                        return
                    u = rem[0]; ru = _find_r(cp, 4+u); tried = set()
                    for jj in range(1, len(rem)):
                        w = rem[jj]
                        if w in tried or w == u: continue
                        tried.add(w); rw = _find_r(cp, 4+w)
                        if ru == rw: continue
                        np2 = list(cp); np2[ru] = rw
                        bt_pi(rem[1:jj] + rem[jj+1:], np2, pe + [(min(u,w), max(u,w))])
                bt_pi(he, par, []); return
            v = vlist[idx]
            if v[1] == 0: bt_nuc(idx+1, na+[()], par, deg); return
            for ns in nch[idx]:
                if idx > 0 and vlist[idx] == vlist[idx-1] and ns < na[-1]: continue
                np2 = list(par); rv = _find_r(np2, 4+idx); ok = True
                for n in ns:
                    rn = _find_r(np2, n)
                    if rv == rn: ok = False; break
                    np2[rn] = rv
                if not ok: continue
                nd = list(deg)
                for n in ns: nd[n] += 1
                bt_nuc(idx+1, na+[ns], np2, nd)
        bt_nuc(0, [], list(range(4+V)), [0,0,0,0])
        return out

    def _run_okubo_tree(vl, na, pe):
        I_pi = len(pe)
        if I_pi == 0: return 0
        ws_loc = [2.0, 3.0, 5.0, 7.0, 11.0][:I_pi]
        vp = [[] for _ in range(len(vl))]
        for m, (a, b) in enumerate(pe): vp[a].append(m); vp[b].append(m)
        verts = []
        for vi, v in enumerate(vl):
            nm, _, pv, _, _ = v; lbl = f"{nm}{vi}"; ms = vp[vi]
            if pv == 0: M = np.eye(1 << I_pi, dtype=complex)
            elif nm == 'WT': M = wt_pion_matrix(I_pi, ms[0], ms[1], ws_loc[ms[0]], ws_loc[ms[1]])
            elif nm == 'c2Pi': M = pion_op_matrix(I_pi, {ms[0]:('Pi',ws_loc[ms[0]]), ms[1]:('Pi',ws_loc[ms[1]])})
            elif nm == 'gPi': M = pion_op_matrix(I_pi, {ms[0]:('Pi',ws_loc[ms[0]])})
            elif nm == 'v3Pi': M = pion_op_matrix(I_pi, {ms[0]:('pi',None), ms[1]:('pi',None), ms[2]:('Pi',ws_loc[ms[2]])})
            else: M = pion_op_matrix(I_pi, {m:('pi',None) for m in ms})
            verts.append((lbl, M))
        nc = [(verts[a][0], verts[b][0]) for a in range(len(vl)) for b in range(a+1, len(vl)) if set(na[a]) & set(na[b])]
        return len(compute_okubo_multilinear(I_pi, ws_loc, verts, all_commute_except([x[0] for x in verts], nc)))

    def _scan_trees(k_d1, pool_d1, max_V=7):
        topos = []
        for d1c in combinations_with_replacement(pool_d1, k_d1):
            for nd0 in range(0, max_V - k_d1 + 1):
                for d0c in combinations_with_replacement(VD0, nd0):
                    topos.extend(_enum_trees(sorted(list(d1c) + list(d0c))))
        return topos

    n3_trees = _scan_trees(0, [], max_V=6)
    n4_stat  = _scan_trees(1, VD1_S, max_V=7)
    n4_rec   = _scan_trees(1, VD1_R, max_V=7)
    n5_stat  = _scan_trees(2, VD1_S, max_V=7)
    assert len(n3_trees) == 17 and len(n4_stat) == 17 and len(n4_rec) == 77 and len(n5_stat) == 6
    assert all('c4pi' not in [v[0] for v in t[0]] for t in n4_stat)  # 4pi-NN cannot form A=4, L=0 tree!
    for t in n4_stat + n4_rec:
        assert _run_okubo_tree(*t) == 0, f"N4LO topology did not vanish: {t}"
    n5_nz = [t for t in n5_stat if _run_okubo_tree(*t) > 0]
    assert len(n5_nz) == 3  # ONLY (c134,c134,g,g), (c134,cD,g), (cD,cD)!
    print(f"  [PASS] EXHAUSTIVE graph+Okubo scan: ALL {len(n4_stat)} static + {len(n4_rec)} 1/m_N = {len(n4_stat)+len(n4_rec)} N4LO 4N trees vanish IDENTICALLY (0 words; 4pi-NN impossible at A=4, L=0).")
    print(f"  [PASS] EXHAUSTIVE N5LO-tree static (sum Delta=2) scan: {len(n5_stat)} total graphs, ONLY {len(n5_nz)} non-zero (c_i c_j, c_D c_i, c_D^2; all 3 c_2 graphs = 0).")

    # 2C. Independent non-perturbative heavy-Delta(1232) decoupling test (Delta m -> infinity)
    Dm1, Dm2 = 100.0, 200.0
    d_p0 = pion_op_matrix(4, {0:('pi',None)}); d_p1 = pion_op_matrix(4, {1:('pi',None)}); d_p2 = pion_op_matrix(4, {2:('pi',None)})
    d2a = pion_op_matrix(4, {0:('pi',None), 3:('pi',None)})
    d2b = pion_op_matrix(4, {1:('pi',None), 3:('pi',None)})
    v_1D = []; v_1D_ct = []
    for Dm in (Dm1, Dm2):
        r_1D = compute_okubo_multilinear(4, [w1,w2,w3,Dm],
            [('g1',d_p0),('d2a',d2a),('d2b',d2b),('g3a',d_p1),('g3b',d_p2),('g4',d_p2)],
            all_commute_except(['g1','d2a','d2b','g3a','g3b','g4'], [('d2a','d2b'),('g3a','g3b')]))
        v_1D.append(max((abs(v)/(8*w1*w2*w3) for v in r_1D.values()), default=0.0))
        # 1-Delta + WT chain vanishes identically to all orders in 1/Dm!
        r_1D_wt = compute_okubo_multilinear(4, [w1,w2,w3,Dm],
            [('g1',d_p0),('d2a',d2a),('d2b',d2b),('WT3',wt_pion_matrix(4,1,2,w2,w3)),('g4',d_p2)],
            all_commute_except(['g1','d2a','d2b','WT3','g4'], [('d2a','d2b')]))
        assert len(r_1D_wt) == 0
        # 1-Delta + CT + gA also vanishes at O(1/Dm) and scales as Dm^-2!
        p0_3 = pion_op_matrix(3,{0:('pi',None)}); p1_3 = pion_op_matrix(3,{1:('pi',None)}); I8m = np.eye(8, dtype=complex)
        d3a = pion_op_matrix(3,{0:('pi',None),2:('pi',None)}); d3b = pion_op_matrix(3,{1:('pi',None),2:('pi',None)})
        r_1D_ct = compute_okubo_multilinear(3, [w1,w2,Dm], [('C12',I8m),('g2',p0_3),('d3a',d3a),('d3b',d3b),('g4',p1_3)],
            all_commute_except(['C12','g2','d3a','d3b','g4'], [('C12','g2'),('d3a','d3b')]))
        v_1D_ct.append(max((abs(v)/(4*w1*w2) for v in r_1D_ct.values()), default=0.0))
    p_1D = np.log2(v_1D[0] / v_1D[1]); p_1D_ct = np.log2(v_1D_ct[0] / v_1D_ct[1])
    assert abs(p_1D - 2.0) < 0.05 and abs(p_1D_ct - 2.0) < 0.05
    Dm = Dm1
    e_p0 = pion_op_matrix(5, {0:('pi',None)}); e_p2 = pion_op_matrix(5, {2:('pi',None)})
    e2a = pion_op_matrix(5, {0:('pi',None), 3:('pi',None)}); e2b = pion_op_matrix(5, {1:('pi',None), 3:('pi',None)})
    e3a = pion_op_matrix(5, {1:('pi',None), 4:('pi',None)}); e3b = pion_op_matrix(5, {2:('pi',None), 4:('pi',None)})
    r_2D = compute_okubo_multilinear(5, [w1,w2,w3,Dm,Dm],
        [('g1',e_p0),('d2a',e2a),('d2b',e2b),('d3a',e3a),('d3b',e3b),('g4',e_p2)],
        all_commute_except(['g1','d2a','d2b','d3a','d3b','g4'], []))
    v_2D = list(r_2D.values())[0].real / (8*w1*w2*w3)
    asymp_2D = -4.0 / (Dm**2 * w1**2 * w2**2 * w3**2)
    rel_2D = abs(v_2D / asymp_2D - 1.0)
    print(f"  [PASS] Heavy-Delta decoupling: 1-Delta+gA2 ~ Dm^(-{p_1D:.3f}), 1-Delta+CT ~ Dm^(-{p_1D_ct:.3f}), 1-Delta+WT = 0 [O(1/Dm)=0 EXACT!]; 2-Delta ratio = {v_2D/asymp_2D:.5f}.")
    assert rel_2D < 1e-6

    # 2D. Simultaneous verification of ALL 7 annihilated N3LO topologies + WT*WT Legendre cancellation + canonical (V^a, V^c, V^k, V^l) & N5LO-tree Okubo factors!
    p0 = pion_op_matrix(3, {0:('pi',None)}); p1 = pion_op_matrix(3, {1:('pi',None)}); p2 = pion_op_matrix(3, {2:('pi',None)})
    fC = lambda w: 1.0 / (2.0 * w**4)
    fWT = lambda wa, wb: -1j * (wb - wa) / (4.0 * wa**2 * wb**2 * (wa + wb))
    fA = lambda wa, wb: (wb - wa) * (4*(wa+wb)**2 - wa*wb) / (8.0 * wa**4 * wb**4 * (wa + wb))
    # Annihilated topology 1 & 2: CT^2 gA^2 (#7 & #8) killed by S_C
    r_ct2a = compute_okubo_multilinear(1,[w1],[('C01',I2m),('C02',I2m),('g1',r0),('g3',r0)], all_commute_except(['C01','C02','g1','g3'],[('C01','C02'),('C01','g1')]))
    assert abs(r_ct2a[('C01','C02','g1','g3')].real/(2*w1) - fC(w1)) < 1e-15
    r_ct2b = compute_okubo_multilinear(1,[w1],[('C01',I2m),('C02',I2m),('g0',r0),('g3',r0)], all_commute_except(['C01','C02','g0','g3'],[('C01','C02'),('C01','g0'),('C02','g0')]))
    assert abs(r_ct2b[('C01','C02','g0','g3')].real/(2*w1) + fC(w1)) < 1e-15
    # Annihilated topology 3 & 4: CT+gA+gA (#13 & #14) killed by S_C + S_A
    r_ctgg1 = compute_okubo_multilinear(2,[w1,w2],[('C01',I4m),('g0',q0),('g1',q1),('g2',q0),('g3',q1)], all_commute_except(['C01','g0','g1','g2','g3'],[('C01','g0'),('C01','g1')]))
    assert abs(r_ctgg1[('C01','g0','g1','g2','g3')].real/(4*w1*w2) + fC(w1)/w2**2 + fC(w2)/w1**2) < 1e-15
    r_ctgg2 = compute_okubo_multilinear(2,[w1,w2],[('C01',I4m),('g0a',q0),('g0b',q1),('g2',q0),('g3',q1)], all_commute_except(['C01','g0a','g0b','g2','g3'],[('C01','g0a'),('C01','g0b'),('g0a','g0b')]))
    assert abs(r_ctgg2[('C01','g0a','g0b','g2','g3')].real/(4*w1*w2) + fC(w1)/w2**2 + fA(w1,w2)) < 1e-15
    # Annihilated topology 5 & 6: CT+WT (#5) & WT+gA star (#10) killed by S_WT
    r_ctwt = compute_okubo_multilinear(2,[w1,w2],[('C01',I4m),('WT0',wt_pion_matrix(2,0,1,w1,w2)),('g2',q0),('g3',q1)], all_commute_except(['C01','WT0','g2','g3'],[('C01','WT0')]))
    assert abs(r_ctwt[('C01','WT0','g2','g3')]/(4*w1*w2) + fWT(w1,w2)) < 1e-15
    r_wtst = compute_okubo_multilinear(3,[w1,w2,w3],[('WT0',wt_pion_matrix(3,0,1,w1,w2)),('g0',p2),('g1',p0),('g2',p1),('g3',p2)], all_commute_except(['WT0','g0','g1','g2','g3'],[('WT0','g0')]))
    assert abs(r_wtst[('WT0','g0','g1','g2','g3')]/(8*w1*w2*w3) + fWT(w1,w2)/w3**2) < 1e-15
    # Annihilated topology 7: 6-gA star (#16) — ALL 6 words killed identically by S_A!
    r_6st = compute_okubo_multilinear(3,[w1,w2,w3],[('g0a',p0),('g0b',p1),('g0c',p2),('g1',p0),('g2',p1),('g3',p2)], all_commute_except(['g0a','g0b','g0c','g1','g2','g3'],[('g0a','g0b'),('g0a','g0c'),('g0b','g0c')]))
    c_6st = defaultdict(float)
    for cf, X, Y, Z in [(-fA(w1,w2)/w3**2,'g0c','g0a','g0b'), (-fA(w2,w3)/w1**2,'g0a','g0b','g0c'), (-fA(w3,w1)/w2**2,'g0b','g0c','g0a')]:
        for t, s in [((X,Y,Z),+1), ((X,Z,Y),-1), ((Y,Z,X),-1), ((Z,Y,X),+1)]: c_6st[t] += s*cf
    assert all(abs(r_6st[t + ('g1','g2','g3')].real/(8*w1*w2*w3) + c_6st[t]) < 1e-15 for t in c_6st)
    # Double-WT (#4) produces pure non-pole +1/(w1^2 w3^2), cancelled identically by Legendre contact H_WT^contact!
    r_wtwt = compute_okubo_multilinear(3,[w1,w2,w3],[('WT0',wt_pion_matrix(3,0,1,w1,w2)),('WT1',wt_pion_matrix(3,1,2,w2,w3)),('g2',p0),('g3',p2)], all_commute_except(['WT0','WT1','g2','g3'],[]))
    assert abs(list(r_wtwt.values())[0].real/(8*w1*w2*w3) - 1.0/(w1**2*w3**2)) < 1e-15
    # Surviving canonical N3LO factors: V^a (-1/(w1^2 w2^4 w3^2)), V^c (+i/(w1^2 w2^2 w3^2)), V^k (+1/(w1^4 w2^2)), V^l (-i/(w1^2 w2^2))
    r_va = compute_okubo_multilinear(3,[w1,w2,w3],[('g0',p0),('g1a',p0),('g1b',p1),('g2a',p1),('g2b',p2),('g3',p2)], all_commute_except(['g0','g1a','g1b','g2a','g2b','g3'],[('g1a','g1b'),('g2a','g2b')]))
    assert abs((r_va[('g0','g1a','g1b','g2a','g2b','g3')].real/(8*w1*w2*w3) + fA(w1,w2)/w3**2 + fA(w3,w2)/w1**2) - (-1.0/(w1**2*w2**4*w3**2))) < 1e-15
    r_vc = compute_okubo_multilinear(3,[w1,w2,w3],[('g1',p0),('WT2',wt_pion_matrix(3,0,1,w1,w2)),('g3a',p1),('g3b',p2),('g4',p2)], all_commute_except(['g1','WT2','g3a','g3b','g4'],[('g3a','g3b')]))
    assert abs((r_vc[('WT2','g1','g3a','g3b','g4')]/(8*w1*w2*w3) + fWT(w1,w2)/w3**2) - (1j/(w1**2*w2**2*w3**2))) < 1e-15
    r_vk = compute_okubo_multilinear(2,[w1,w2],[('C01',I4m),('g1',q0),('g2a',q0),('g2b',q1),('g3',q1)], all_commute_except(['C01','g1','g2a','g2b','g3'],[('C01','g1'),('g2a','g2b')]))
    assert abs((r_vk[('C01','g1','g2a','g2b','g3')].real/(4*w1*w2) + fC(w1)/w2**2 + fA(w1,w2)) - (+1.0/(w1**4*w2**2))) < 1e-15
    r_vl = compute_okubo_multilinear(2,[w1,w2],[('C01',I4m),('g1',q0),('WT2',wt_pion_matrix(2,0,1,w1,w2)),('g3',q1)], all_commute_except(['C01','g1','WT2','g3'],[('C01','g1')]))
    assert abs((r_vl[('C01','WT2','g1','g3')]/(4*w1*w2) + fWT(w1,w2)) - (-1j/(w1**2*w2**2))) < 1e-15

    # N5LO-tree Okubo factors: V^(c_i c_j), c_2 = 0, V^(c_D c_i), V^(c_D^2)
    c_sp3 = pion_op_matrix(3, {0:('pi',None), 1:('pi',None)}); c_Pi3 = pion_op_matrix(3, {0:('Pi',w1), 1:('Pi',w2)})
    c12_3 = pion_op_matrix(3, {1:('pi',None), 2:('pi',None)})
    r_cc = compute_okubo_multilinear(3, [w1,w2,w3], [('g1',p0),('c2',c_sp3),('c3',c12_3),('g4',p2)], all_commute_except(['g1','c2','c3','g4'],[]))
    assert abs(list(r_cc.values())[0].real/(8*w1*w2*w3) - (-1/(w1**2*w2**2*w3**2))) < 1e-15
    assert len(compute_okubo_multilinear(3, [w1,w2,w3], [('g1',p0),('c2P',c_Pi3),('c3',c12_3),('g4',p2)], all_commute_except(['g1','c2P','c3','g4'],[]))) == 0
    r_dc = compute_okubo_multilinear(2, [w1,w2], [('cD',q0),('c3',c_sp2),('g4',q1)], all_commute_except(['cD','c3','g4'],[]))
    assert abs(list(r_dc.values())[0].real/(4*w1*w2) - 1/(w1**2*w2**2)) < 1e-15
    r_dd = compute_okubo_multilinear(1, [w1], [('cD1',r0),('cD2',r0)], all_commute_except(['cD1','cD2'],[]))
    assert abs(list(r_dd.values())[0].real/(2*w1) - (-1/w1**2)) < 1e-15
    print("  [PASS] ALL 17 N3LO topologies (7 annihilated by S_C/S_WT/S_A, WT*WT cancelled by H_WT^contact, 6 canonical) & N5LO-tree Okubo factors verified to 1e-15.")

# ===========================================================================
# STAGE 3: 256x256 MATRIX SYMMETRIES & 18/18 S_4 HF TRACE CROSS-CHECKS
# ===========================================================================
def stage3_matrix_and_trace_checks():
    print("\n" + "="*88)
    print("STAGE 3: 256x256 MATRIX SYMMETRIES & 18/18 VECTORIZED S_4 TRACE CROSS-CHECKS")
    print("="*88)
    rng = np.random.default_rng(12345)
    ps = [rng.normal(size=3)*140.0 for _ in range(4)]
    params = dict(gA=GA, fpi=FPI, mpi=MPI, CT=1.5e-5, c1=LEC_SET_I['c1'], c3=LEC_SET_I['c3'], c4=LEC_SET_I['c4'], D_lec=1e-7)

    # Build full S_4-symmetrized 256x256 matrices for all 9 classes at momentum transfer qs!
    def build_256_all(qs):
        ws2 = [np.dot(q,q)+MPI**2 for q in qs]
        gA, fpi, mpi, CT = params['gA'], params['fpi'], params['mpi'], params['CT']
        c1, c3, c4, D = params['c1'], params['c3'], params['c4'], params['D_lec']
        def Va1(i,j,k,l):
            qij=qs[i]+qs[j]; wij2=np.dot(qij,qij)+mpi**2; pf=(gA**6/(16*fpi**6))/(ws2[i]*wij2**2*ws2[l])
            sil=s_dot_v_16(i,qs[i])@s_dot_v_16(l,qs[l]); a=np.dot(qs[i],qij); b=np.dot(qij,qs[l])
            sj=s_dot_v_16(j,np.cross(qs[i],qij)); sk=s_dot_v_16(k,np.cross(qij,qs[l]))
            return pf*(np.kron(sil*(a*b),tcross_dot_tcross_16(i,j,k,l)) + np.kron(sil@sj@sk,tdot_t_16(i,l))
                     + np.kron(sil@sk*a,tcross_dot_t_16(i,l,j)) + np.kron(sil@sj*b,tcross_dot_t_16(i,l,k)))
        def Vc1(i,j,k,l):
            qij=qs[i]+qs[j]; wij2=np.dot(qij,qij)+mpi**2; pf=-(gA**4/(32*fpi**6))/(ws2[i]*wij2*ws2[l])
            sil=s_dot_v_16(i,qs[i])@s_dot_v_16(l,qs[l]); b=np.dot(qij,qs[l]); sk=s_dot_v_16(k,np.cross(qij,qs[l]))
            return pf*(np.kron(sil*b,tcross_dot_tcross_16(i,j,k,l)) + np.kron(sil@sk,tcross_dot_t_16(i,l,j)))
        def Vk1(i,j,k,l):
            qij=qs[i]+qs[j]; wij2=np.dot(qij,qij)+mpi**2; pf=(CT*gA**4/(4*fpi**4))/(wij2**2*ws2[l])
            sij = sum(s*qij[c]*(S16[i][a]@S16[j][b]) for a,b,c,s in EPS3)
            sl=s_dot_v_16(l,qs[l]); sk=s_dot_v_16(k,np.cross(qij,qs[l]))
            return pf*(np.kron(sij@sl*np.dot(qij,qs[l]),tcross_dot_t_16(j,l,k)) + np.kron(sij@sk@sl,tdot_t_16(j,l)))
        def Vl1(i,j,k,l):
            qij=qs[i]+qs[j]; wij2=np.dot(qij,qij)+mpi**2; pf=(CT*gA**2/(8*fpi**4))/(wij2*ws2[l])
            sij = sum(s*qij[c]*(S16[i][a]@S16[j][b]) for a,b,c,s in EPS3)
            return pf*np.kron(sij@s_dot_v_16(l,qs[l]), tcross_dot_t_16(j,l,k))
        def Vcc1(i,j,k,l):
            qij=qs[i]+qs[j]; wij2=np.dot(qij,qij)+mpi**2; pf=(gA**2/(4*fpi**6))/(ws2[i]*wij2*ws2[l])
            sil=s_dot_v_16(i,qs[i])@s_dot_v_16(l,qs[l]); Aj=4*c1*mpi**2+2*c3*np.dot(qs[i],qij); Ak=4*c1*mpi**2-2*c3*np.dot(qij,qs[l])
            Bj=c4*s_dot_v_16(j,np.cross(qs[i],qij)); Bk=-c4*s_dot_v_16(k,np.cross(qij,qs[l]))
            return pf*(np.kron(sil*(Aj*Ak),tdot_t_16(i,l))+np.kron(sil@Bj*Ak,tcross_dot_t_16(i,l,j))
                      +np.kron(sil@Bk*Aj,tcross_dot_t_16(i,l,k))+np.kron(sil@Bj@Bk,tcross_dot_tcross_16(i,j,k,l)))
        def Vdc1(i,j,k,l):
            qij=qs[i]+qs[j]; wij2=np.dot(qij,qij)+mpi**2; pf=-(gA*D/(8*fpi**4))/(wij2*ws2[l])
            Ak=4*c1*mpi**2-2*c3*np.dot(qij,qs[l]); sk=s_dot_v_16(k,np.cross(qij,qs[l])); sl=s_dot_v_16(l,qs[l])
            return pf*sum(np.kron(s_dot_v_16(m,qij)@sl*Ak,tdot_t_16(m,l))+np.kron(s_dot_v_16(m,qij)@sl@sk*(-c4),tcross_dot_t_16(m,l,k)) for m in (i,j))
        def Vdd1(i,j,k,l):
            qij=qs[i]+qs[j]; wij2=np.dot(qij,qij)+mpi**2; pf=-(D**2/(16*fpi**2))/wij2
            return pf*sum(np.kron(s_dot_v_16(m,qij)@s_dot_v_16(n,qij), tdot_t_16(m,n)) for m in (i,j) for n in (k,l))

        res = {k: np.zeros((256,256), complex) for k in ['Va','Vc','Ve','Vf','Vk','Vl','V_cicj','V_cDci','V_cD2']}
        for i,j,k,l in ALL_PERMS4:
            res['Va'] += 0.5*Va1(i,j,k,l); res['Vc'] += Vc1(i,j,k,l)
            res['Vk'] += Vk1(i,j,k,l); res['Vl'] += Vl1(i,j,k,l)
            res['V_cicj'] += 0.5*Vcc1(i,j,k,l); res['V_cDci'] += 0.5*Vdc1(i,j,k,l); res['V_cD2'] += (1/8)*Vdd1(i,j,k,l)
        pf4s = (gA**4/(16*fpi**6))/np.prod(ws2)*(s_dot_v_16(0,qs[0])@s_dot_v_16(1,qs[1])@s_dot_v_16(2,qs[2])@s_dot_v_16(3,qs[3]))
        for (a,b),(c,d) in [((0,1),(2,3)),((0,2),(1,3)),((0,3),(1,2))]:
            res['Ve'] += np.kron(pf4s*(np.dot(qs[a],qs[b])+np.dot(qs[c],qs[d])-mpi**2), tdot_t_16(a,b)@tdot_t_16(c,d))
        for k in range(4):
            oth = [m for m in range(4) if m!=k]
            p3 = (gA**4/(16*fpi**6))/np.prod([ws2[m] for m in oth])
            so = s_dot_v_16(oth[0],qs[oth[0]])@s_dot_v_16(oth[1],qs[oth[1]])@s_dot_v_16(oth[2],qs[oth[2]])
            for ic in range(3):
                c = oth[ic]; a,b = [oth[m] for m in range(3) if m!=ic]
                res['Vf'] += (-0.5*p3)*np.kron(so@s_dot_v_16(k,qs[c]), tdot_t_16(a,b)@tdot_t_16(k,c))
        return res

    # 3A. Hermiticity, Parity, Isospin SU(2) on random momentum transfer
    q_rand = [rng.normal(size=3)*140 for _ in range(3)]; q_rand.append(-sum(q_rand))
    Vp = build_256_all(q_rand); Vm = build_256_all([-q for q in q_rand])
    T_tot = [sum(tau_full(i,a) for i in range(4)) for a in range(3)]
    max_H = max_P = max_I = 0.0
    for k in Vp:
        nm = np.linalg.norm(Vp[k])
        max_H = max(max_H, np.linalg.norm(Vp[k].conj().T - Vm[k])/nm)
        max_P = max(max_P, np.linalg.norm(Vp[k] - Vm[k])/nm)
        max_I = max(max_I, max(np.linalg.norm(Vp[k]@T_tot[a] - T_tot[a]@Vp[k]) for a in range(3))/nm)
    print(f"  256x256 symmetries across all 9 classes: max Herm={max_H:.1e}, Parity={max_P:.1e}, IsoSU2={max_I:.1e}")
    assert max_H < 1e-13 and max_P < 1e-13 and max_I < 1e-13

    # 3A'. First-principles 256x256 check directly from H_{1pi}, H_WT, H_CT, H_{c1,c3,c4} (+c4/2!), H_{cD} -> compact formulas!
    ws_r = [np.dot(q,q)+MPI**2 for q in q_rand]; q01_r = q_rand[0]+q_rand[1]; w01_r = np.dot(q01_r,q01_r)+MPI**2
    Z256 = np.zeros((256,256), complex)
    def _v1pi(i, qin, a): return -(GA/(2*FPI))*(1j*np.kron(s_dot_v_16(i, qin), T16[i][a]))
    def _vwt(i, a, b): return sum((s/(4*FPI**2)*tau_full(i,c) for aa,bb,c,s in EPS3 if aa==a and bb==b), Z256.copy())
    def _vci(j, k1, a, k2, b):
        M = ((4*params['c1']*MPI**2 - 2*params['c3']*np.dot(k1,k2))/FPI**2)*I256 if a==b else Z256.copy()
        cr = np.cross(k1, k2)
        for aa,bb,cc,s in EPS3:
            if aa==a and bb==b: M += (-params['c4']*s/FPI**2)*np.kron(s_dot_v_16(j, cr), T16[j][cc])
        return M
    def _vcd(i, j, qin, a):
        return -(params['D_lec']/(4*FPI))*(1j*np.kron(s_dot_v_16(i,qin),T16[i][a]) + 1j*np.kron(s_dot_v_16(j,qin),T16[j][a]))
    C01_r = params['CT']*np.kron(sdot_s_16(0,1), I16)
    Va_fp=Z256.copy(); Vc_fp=Z256.copy(); Vk_fp=Z256.copy(); Vl_fp=Z256.copy()
    Vcc_fp=Z256.copy(); Vdc_fp=Z256.copy(); Vdd_fp=Z256.copy()
    for a in range(3):
        g0 = _v1pi(0, q_rand[0], a); g1a = _v1pi(1, -q_rand[0], a)
        for b in range(3):
            g1b = _v1pi(1, q01_r, b); cm1 = g1a@g1b - g1b@g1a; wt1 = _vwt(1, a, b)
            g2a = _v1pi(2, -q01_r, b); vj = _vci(1, -q_rand[0], a, q01_r, b)
            for c in range(3):
                g2b = _v1pi(2, -q_rand[3], c); cm2 = g2a@g2b - g2b@g2a; g3 = _v1pi(3, q_rand[3], c)
                vk = _vci(2, -q01_r, b, -q_rand[3], c)
                Va_fp += (-1.0/(ws_r[0]*w01_r**2*ws_r[3]))*(g0@cm1@cm2@g3)
                Vc_fp += (+1j/(ws_r[0]*w01_r*ws_r[3]))*(g0@wt1@cm2@g3)
                Vcc_fp += (-1.0/(ws_r[0]*w01_r*ws_r[3]))*(g0@vj@vk@g3)
    for b in range(3):
        g1 = _v1pi(1, q01_r, b); cm01 = C01_r@g1 - g1@C01_r; g2a = _v1pi(2, -q01_r, b)
        cd01 = _vcd(0, 1, q01_r, b); cd23 = _vcd(2, 3, -q01_r, b)
        Vdd_fp += (-1.0/w01_r)*(cd01@cd23)
        for c in range(3):
            g2b = _v1pi(2, -q_rand[3], c); cm2 = g2a@g2b - g2b@g2a; g3 = _v1pi(3, q_rand[3], c)
            Vk_fp += (+1.0/(w01_r**2*ws_r[3]))*(cm01@cm2@g3)
            Vl_fp += (-1j/(w01_r*ws_r[3]))*(cm01@_vwt(2,b,c)@g3)
            Vdc_fp += (+1.0/(w01_r*ws_r[3]))*(cd01@_vci(2,-q01_r,b,-q_rand[3],c)@g3)
    # Compare single-ordering (0,1,2,3) first-principles matrices vs compact formulas!
    q0,q1,q2,q3 = q_rand; sil = s_dot_v_16(0,q0)@s_dot_v_16(3,q3); aa_=np.dot(q0,q01_r); bb_=np.dot(q01_r,q3)
    sj_=s_dot_v_16(1,np.cross(q0,q01_r)); sk_=s_dot_v_16(2,np.cross(q01_r,q3))
    sij_ = sum(s*q01_r[cc]*(S16[0][aa]@S16[1][bb]) for aa,bb,cc,s in EPS3)
    Aj_=4*params['c1']*MPI**2+2*params['c3']*aa_; Ak_=4*params['c1']*MPI**2-2*params['c3']*bb_
    fp_checks = [
        ('Va', Va_fp, (GA**6/(16*FPI**6))/(ws_r[0]*w01_r**2*ws_r[3])*(np.kron(sil*(aa_*bb_),tcross_dot_tcross_16(0,1,2,3))+np.kron(sil@sj_@sk_,tdot_t_16(0,3))+np.kron(sil@sk_*aa_,tcross_dot_t_16(0,3,1))+np.kron(sil@sj_*bb_,tcross_dot_t_16(0,3,2)))),
        ('Vc', Vc_fp, -(GA**4/(32*FPI**6))/(ws_r[0]*w01_r*ws_r[3])*(np.kron(sil*bb_,tcross_dot_tcross_16(0,1,2,3))+np.kron(sil@sk_,tcross_dot_t_16(0,3,1)))),
        ('Vk', Vk_fp, (params['CT']*GA**4/(4*FPI**4))/(w01_r**2*ws_r[3])*(np.kron(sij_@s_dot_v_16(3,q3)*bb_,tcross_dot_t_16(1,3,2))+np.kron(sij_@sk_@s_dot_v_16(3,q3),tdot_t_16(1,3)))),
        ('Vl', Vl_fp, (params['CT']*GA**2/(8*FPI**4))/(w01_r*ws_r[3])*np.kron(sij_@s_dot_v_16(3,q3),tcross_dot_t_16(1,3,2))),
        ('V_cicj', Vcc_fp, (GA**2/(4*FPI**6))/(ws_r[0]*w01_r*ws_r[3])*(np.kron(sil*(Aj_*Ak_),tdot_t_16(0,3))+np.kron(sil@(params['c4']*sj_)*Ak_,tcross_dot_t_16(0,3,1))+np.kron(sil@(-params['c4']*sk_)*Aj_,tcross_dot_t_16(0,3,2))+np.kron(sil@(params['c4']*sj_)@(-params['c4']*sk_),tcross_dot_tcross_16(0,1,2,3)))),
        ('V_cDci', Vdc_fp, -(GA*params['D_lec']/(8*FPI**4))/(w01_r*ws_r[3])*sum(np.kron(s_dot_v_16(m,q01_r)@s_dot_v_16(3,q3)*Ak_,tdot_t_16(m,3))+np.kron(s_dot_v_16(m,q01_r)@s_dot_v_16(3,q3)@sk_*(-params['c4']),tcross_dot_t_16(m,3,2)) for m in (0,1))),
        ('V_cD2', Vdd_fp, -(params['D_lec']**2/(16*FPI**2))/w01_r*sum(np.kron(s_dot_v_16(m,q01_r)@s_dot_v_16(n,q01_r),tdot_t_16(m,n)) for m in (0,1) for n in (2,3))),
    ]
    max_fp_err = max(np.linalg.norm(A - B)/np.linalg.norm(B) for _, A, B in fp_checks)
    print(f"  First-principles Hamiltonian+Okubo vs compact 256x256 (all 7 chain classes): max rel err = {max_fp_err:.2e}")
    assert max_fp_err < 1e-13

    # 3B. Exact 18/18 S_4 HF trace cross-check: S_4-averaged prototype vs direct 256x256 S_4-symmetrized matrix trace!
    pnm_idx = [s*16 + 15 for s in range(16)]
    max_tr_err = 0.0
    p0_s = np.array([ps[s[0]] for s in ALL_PERMS4]); p1_s = np.array([ps[s[1]] for s in ALL_PERMS4])
    p2_s = np.array([ps[s[2]] for s in ALL_PERMS4]); p3_s = np.array([ps[s[3]] for s in ALL_PERMS4])
    for mode in ['SNM', 'PNM']:
        vec_batch = eval_4n_classes_batch(p0_s, p1_s, p2_s, p3_s, params, mode=mode)
        vec_out = {k: float(np.mean(v)) for k, v in vec_batch.items()}
        dir_out = {k: 0.0 for k in vec_out}
        for pidx, p in enumerate(ALL_PERMS4):
            if pidx == 0: continue
            qs_p = [ps[p[a]] - ps[a] for a in range(4)]
            V_p = build_256_all(qs_p)
            P256 = np.kron(P16_LIST[pidx], P16_LIST[pidx])
            for k, M in V_p.items():
                if mode == 'SNM': tr = np.trace(P256 @ M).real
                else: tr = np.trace(P16_LIST[pidx] @ M[np.ix_(pnm_idx, pnm_idx)]).real
                dir_out[k] += (PSIGN4[pidx] / 24.0) * tr
        for k in vec_out:
            diff = abs(vec_out[k] - dir_out[k])
            rel = diff / max(abs(dir_out[k]), 1e-15) if abs(dir_out[k]) > 1e-18 else diff
            max_tr_err = max(max_tr_err, rel)
            if mode == 'PNM' and k in ('Vc','Vk','Vl','V_cDci','V_cD2'):
                assert abs(vec_out[k]) < 1e-15 and abs(dir_out[k]) < 1e-15
    print(f"  18/18 vectorized vs direct 256x256 S_4 HF trace max rel error: {max_tr_err:.2e}")
    assert max_tr_err < 1e-12
    print("  [PASS] Stage 3 verified (exact Hermiticity, Parity, Isospin, PNM selection rules, 18/18 traces).")

# ===========================================================================
# STAGE 4: ANALYTICAL & CHIRAL-LIMIT BENCHMARKS (k_F^7, k_F^9, 1D 2-CYCLE, LEE-YANG, HKW 64x64)
# ===========================================================================
def stage4_analytical_benchmarks():
    print("\n" + "="*88)
    print("STAGE 4: CHIRAL-LIMIT SCALING (kF^7, kF^9), 1D 2-CYCLE, DILUTE-GAS MBPT2 & NO2B 64x64")
    print("="*88)
    # 4A. Exact chiral-limit scaling (mpi -> 0): N3LO ~ kF^7, N5LO-tree ~ kF^9!
    p_ch = dict(gA=GA, fpi=FPI, mpi=1e-6, CT=3.82e-6, c1=LEC_SET_I['c1'], c3=LEC_SET_I['c3'], c4=LEC_SET_I['c4'], D_lec=0.7/(FPI**2*LAM_CHI))
    r1 = compute_4n_hf(200.0, p_ch, 'SNM', 'none', None); r2 = compute_4n_hf(300.0, p_ch, 'SNM', 'none', None)
    exp_n3 = np.log(abs(r2['N3LO_tot']/r1['N3LO_tot'])) / np.log(1.5)
    exp_n5 = np.log(abs(r2['N5LO_tree_tot']/r1['N5LO_tree_tot'])) / np.log(1.5)
    print(f"  Chiral-limit scaling (mpi->0, SNM): N3LO ~ kF^{exp_n3:.6f} (exact 7), N5LO-tree ~ kF^{exp_n5:.6f} (exact 9)")
    assert abs(exp_n3 - 7.0) < 1e-5 and abs(exp_n5 - 9.0) < 1e-5

    # 4B. Exact 1D analytical 2-cycle (03)(1)(2) of V^(c_i c_j) in PNM vs 9D QMC!
    kf_p = HC*(3*np.pi**2*N0)**(1/3); n_p = 2*kf_p**3/(6*np.pi**2)
    # Exact 1D integral: +(gA^2 n^2 / (4 pi^2 fpi^6)) * int_0^{2 kF} dq q^2 (1 - 3q/(4kF) + q^3/(16 kF^3)) * q^2*(4 c1 mpi^2 + 2 c3 q^2)^2 / (q^2+mpi^2)^3 ?
    # Exact 2-cycle formula: for P=(03)(1)(2), q0=p3-p0=-q3=q, q1=q2=0, q01=q -> Aj=Ak=4c1 mpi^2 + 2c3 q^2,
    # spin Tr[(s.q)^2]*2*2 = 8 q^2, sign=(-1), (s0.q0)(s3.q3)=-q^2 -> (-1)*(-8 q^2) = +8 q^2, S_aut=2 -> +4 q^2!
    # Times (gA^2/(4 f^6)) * (n/2)^2 [2 spectators] * (1/n) * int d^3p0 d^3p3/(2pi)^6!
    # Wait: volume of overlap of two Fermi balls separated by q is (4pi/3) kF^3 * (1 - 3q/(4kF) + q^3/(16 kF^3))!
    x32, w32 = leggauss(48)
    qv = kf_p*(x32+1); wqv = kf_p*w32; u = qv/(2*kf_p)
    ovlp = (4*np.pi/3)*kf_p**3*(1 - 1.5*u + 0.5*u**3)
    # Integral = (1/2) [per baryon: 1/g * vol...] = (1/(2*n_p)) * (n_p/2)^2 * [ 1/(2pi^2) int dq q^2 * ovlp/(2pi)^3 * (gA^2/fpi^6) * q^2 * (4c1 mpi^2 + 2c3 q^2)^2 / (q^2+mpi^2)^3 ]
    # Simplify: (1/(2*n_p)) * n_p^2/4 = n_p/8; wait: 2 spin states per spectator -> n_p = 2 * V_F/(2pi)^3 -> each spectator gives V_F/(2pi)^3 = n_p/2, times 2 (spin trace of I_2) = n_p!!
    # So 2 spectators give n_p^2, divided by n_p gives n_p, divided by 2 (S_aut=2) and 2 (pair 03) -> check!
    # Exact formula: (gA^2 / (4 fpi^6)) * (1/n_p) * n_p^2 * (1/2 [S_aut]) * (2 [Tr_s(s.q)^2 / q^2]) * int d^3q/(2pi)^3 * (ovlp/(2pi)^3) * q^2*(4c1 mpi^2+2c3 q^2)^2/(q^2+mpi^2)^3!
    # Notice: 4*2/4 = 2? No: (1/2) * (1/4) * 2 = 1/4! Wait: pair (0,3) has 1 permutation out of 24; in our trace we sum over S_4 with 1/S_aut = 1/2!
    # In our trace: Tr_spin[(03)(1)(2)] = 2*2*(2 q^2) = 8 q^2; (-1) from sgn * (-1) from q3=-q0 = +1; times (1/2) * (gA^2/(4 f^6)) = (gA^2/f^6) * q^2!
    # Measure: (1/g) * (V_F/(2pi)^3)^4 / (V_F/(2pi)^3) = (1/2) * (V_F/(2pi)^3)^2 * (int d^3q ovlp / (2pi)^6)!
    # Since V_F/(2pi)^3 = n_p / 2: (1/2)*(n_p/2)^2 = n_p^2 / 8!
    # Wait: (gA^2/f^6) * (n_p^2/8) / (n_p)? No: E/N = (1/n_p) * int ... -> (1/2) * (n_p/2)^2 * (1/n_p)? NO!
    # Remember vol = (1/g) * (V_F/(2pi)^3)^3 = (1/2) * (n_p/2)^3 = n_p^3 / 16, and each sample averages over (p0,p1,p2,p3) in V_F^4!
    # So (1/2) * (n_p/2)^2 * [int d^3p0 d^3p3 / (2pi)^6] / (V_F/(2pi)^3) = (1/2) * (n_p/2) * (1/(2pi)^6) * (4pi) int dq q^2 ovlp!
    # Wait: let's check exact factor: V_F = (4pi/3) kF^3, n_p = 2 V_F / (2pi)^3 -> V_F/(2pi)^3 = n_p/2!
    # E/N = (1/n_p) * int_{V_F^4} d^12p/(2pi)^12 * [ (1/2)*(gA^2/(4 f^6)) * 8 q^2 * (4c1 m^2 + 2c3 q^2)^2/(q^2+m^2)^3 ]
    #     = (1/n_p) * (n_p/2)^2 * (gA^2/f^6) * [ (4pi)/(2pi)^6 * int_0^{2kF} dq q^2 * ovlp * q^2*(4c1 m^2 + 2c3 q^2)^2/(q^2+m^2)^3 ]!
    # Wait: 4pi/(2pi)^6 = 1/(16 pi^5), and (n_p/2)^2 / n_p = n_p / 4!
    c1, c3 = LEC_SET_I['c1'], LEC_SET_I['c3']
    e_1d = (n_p / 4.0) * (GA**2 / FPI**6) * (1.0/(16*np.pi**5)) * float(np.sum(wqv * qv**4 * ovlp * (4*c1*MPI**2 + 2*c3*qv**2)**2 / (qv**2 + MPI**2)**3))
    # Compare with 9D QMC restricted to ONLY permutation (3,1,2,0) (= 2-cycle (03)(1)(2))!
    u0, u1, u2, u3 = _U4_REPS[0]
    q0 = kf_p*(u3 - u0); q2 = np.sum(q0*q0, axis=-1)
    integrand_03 = (GA**2 / FPI**6) * q2 * (4*c1*MPI**2 + 2*c3*q2)**2 / (q2 + MPI**2)**3
    e_qmc_03 = 0.5 * (kf_p**3/(6*np.pi**2))**3 * float(np.mean(integrand_03))
    rel_03 = abs(e_qmc_03 - e_1d) / abs(e_1d)
    print(f"  2-cycle (03)(1)(2) of V^(c_i c_j) PNM@n0: exact 1D = {e_1d:+.6f} MeV, 9D QMC = {e_qmc_03:+.6f} MeV (rel err {rel_03:.2e})")
    assert rel_03 < 1e-4

    # 4C. Exact Lee-Yang (1957) 2nd-order MBPT benchmark for constant contact V0 = 4*pi*a/MN!
    # Exact: E2/EF = (4/(35*pi^2))*(11 - 2*ln(2))*(kF*a)^2 for spin-1/2 (g=2, PNM)!
    kf_ly = 200.0; a_s = 1.0 / HC  # kF*a ~ 1 -> small test value in MeV^-1
    V0 = 4.0 * np.pi * a_s / MN
    # Compute 2nd-order MBPT with our exact corner-split (P, p, q) integrator (with large q_cap=50*kf_ly + exact UV subtraction!)
    # Note: Lee-Yang is UV-subtracted: int_{q>kF} (1/(p^2-q^2) + 1/q^2) -> subtract bare 1/q^2 term!
    xP16, wP16 = leggauss(16); xp8, wp8 = leggauss(8); xq8, wq8 = leggauss(8); xq24, wq24 = leggauss(24)
    Pa = 0.5*kf_ly*(xP16+1); wPa = 0.5*kf_ly*wP16; qcap = 40.0*kf_ly; acc = 0.0
    for iP, P in enumerate(Pa):
        pm = kf_ly-P; pmx = np.sqrt(max(0.0, kf_ly**2-P**2))
        pA=0.5*pm*(xp8+1); wpA=0.5*pm*wp8; pB=0.5*(pmx-pm)*xp8+0.5*(pmx+pm); wpB=0.5*(pmx-pm)*wp8
        pin=np.concatenate([pA,pB]); wpin=np.concatenate([wpA,wpB])
        qh=np.concatenate([np.ones_like(pA), (kf_ly**2-P**2-pB**2)/np.maximum(2*P*pB,1e-30)])
        ppm = kf_ly+P
        q1=0.5*(ppm-pmx)*xq8+0.5*(ppm+pmx); w1=0.5*(ppm-pmx)*wq8
        # Tangent map on [ppm, inf) for exact infinite UV tail!
        t = 0.5*(xq24+1); q2 = ppm + kf_ly*np.tan(0.5*np.pi*t); w2 = kf_ly*(0.5*np.pi)/np.cos(0.5*np.pi*t)**2*0.5*wq24
        qo=np.concatenate([q1,q2]); wqo=np.concatenate([w1,w2])
        qpo=np.concatenate([(P**2+q1**2-kf_ly**2)/np.maximum(2*P*q1,1e-30), np.ones_like(q2)])
        # UV-regularized propagator: q^2*qp/(p^2-q^2) + 1 (since bare vacuum 1/(-q^2)*q^2 = -1!)
        # Wait: exact Lee-Yang subtracts int_0^inf dq 1 = int_0^{pmx} 1 + int_{pmx}^inf (qpo/(p^2-q^2)*q^2 + 1)!
        I_p = np.array([np.sum(wqo*(qo**2*qpo/(p**2 - qo**2) + 1.0)) + pmx for p in pin])
        acc += wPa[iP]*P**2 * np.sum(wpin*pin**2*qh * (MN/(2*np.pi**2)) * (V0**2) * I_p)
    n_ly = 2.0*kf_ly**3/(6*np.pi**2); EF_ly = kf_ly**2/(2*MN)
    e2_num = ((2.0/np.pi**4)/n_ly * acc) / EF_ly
    e2_ex  = (4.0/(35*np.pi**2))*(11.0 - 2.0*np.log(2.0))*(kf_ly*a_s)**2
    rel_ly = abs(e2_num - e2_ex) / abs(e2_ex)
    print(f"  Dilute Fermi-gas 2nd-order MBPT benchmark: num/EF = {e2_num:.8f}, exact = {e2_ex:.8f} (rel err {rel_ly:.2e})")
    assert rel_ly < 1e-5

    # 4D. Exact 64x64 partial-trace check of ALL NO2B in-medium OPE pieces: F^(1), F^(2), F^(4)!
    def k3(a,b,c): return np.kron(np.kron(a,b),c)
    S3 = [[k3(PAULI[a],I2,I2), k3(I2,PAULI[a],I2), k3(I2,I2,PAULI[a])] for a in range(3)]
    S3 = [[S3[a][i] for a in range(3)] for i in range(3)]
    sd3 = lambda i,v: v[0]*S3[i][0]+v[1]*S3[i][1]+v[2]*S3[i][2]
    td3 = lambda i,j: sum(S3[i][a]@S3[j][a] for a in range(3))
    tc3 = lambda i,j,k: sum(s*(S3[i][a]@S3[j][b]@S3[k][c]) for a,b,c,s in EPS3)
    def V3j(j, q0, q1, q2, c3v=0, c4v=0):
        qs=[q0,q1,q2]; ws=[np.dot(q,q)+MPI**2 for q in qs]; i,k=[x for x in range(3) if x!=j]
        pf=(GA**2/(4*FPI**4))/(ws[i]*ws[k]); Sik=sd3(i,qs[i])@sd3(k,qs[k])
        return pf*((2*c3v*np.dot(qs[i],qs[k]))*np.kron(Sik,td3(i,k)) + c4v*np.kron(Sik@sd3(j,np.cross(qs[i],qs[k])),tc3(i,k,j)))
    def ptr3_snm(M64, p):
        T = M64.reshape(2,2,2,2,2,2,2,2,2,2,2,2); out = np.zeros((2,2,2,2,2,2,2,2), complex)
        for s0 in range(2):
            for s1 in range(2):
                for s2 in range(2):
                    ks=[s0,s1,s2]
                    for t0 in range(2):
                        for t1 in range(2):
                            for t2 in range(2):
                                kt=[t0,t1,t2]
                                out[:,:,:,:,s0,s1,t0,t1] += T[:,:,s2,:,:,t2,ks[p[0]],ks[p[1]],ks[p[2]],kt[p[0]],kt[p[1]],kt[p[2]]]
        return out.reshape(16,16)
    kf_s = HC*(1.5*np.pi**2*N0)**(1/3); qv0 = np.array([0,0,150.0]); q20 = np.dot(qv0,qv0)
    xr,wr = leggauss(16); r16 = 0.5*kf_s*(xr+1); J2_0 = float(np.sum(r16**4/(r16**2+MPI**2)*0.5*kf_s*wr)/(2*np.pi**2))
    s20 = [np.kron(PAULI[a],I2) for a in range(3)]; s21 = [np.kron(I2,PAULI[a]) for a in range(3)]
    ss2 = sum(s20[a]@s21[a] for a in range(3))
    S12_0 = 3*(sum(qv0[a]*s20[a] for a in range(3))@sum(qv0[a]*s21[a] for a in range(3))) - q20*ss2
    B_WT = np.kron(S12_0, ss2); unit = (GA**2/(4*FPI**4))*(1/3)*J2_0/(q20+MPI**2)
    x5, w5 = leggauss(5); M_c3 = np.zeros((16,16), complex); M_c4 = np.zeros((16,16), complex)
    for ir in range(5):
        r=0.5*kf_s*(x5[ir]+1); dr=0.5*kf_s*w5[ir]
        for iz in range(5):
            cz=x5[iz]; sz=np.sqrt(1-cz**2); dz=w5[iz]
            for iph in range(5):
                ph=np.pi*(x5[iph]+1); dph=np.pi*w5[iph]; k3v=np.array([r*sz*np.cos(ph),r*sz*np.sin(ph),r*cz])
                wt = r**2*dr*dz*dph/(2*np.pi)**3
                M_c3 -= wt*(ptr3_snm(V3j(2,-k3v,-qv0,k3v+qv0,c3v=1)+V3j(0,qv0-k3v,-qv0,k3v,c3v=1),(2,1,0))
                          + ptr3_snm(V3j(2,qv0,-k3v,k3v-qv0,c3v=1)+V3j(1,qv0,-qv0-k3v,k3v,c3v=1),(0,2,1)))
                M_c4 -= wt*(ptr3_snm(V3j(2,-k3v,-qv0,k3v+qv0,c4v=1)+V3j(0,qv0-k3v,-qv0,k3v,c4v=1),(2,1,0))
                          + ptr3_snm(V3j(2,qv0,-k3v,k3v-qv0,c4v=1)+V3j(1,qv0,-qv0-k3v,k3v,c4v=1),(0,2,1)))
    r_c3 = (np.trace(B_WT.conj().T@M_c3)/np.trace(B_WT.conj().T@B_WT)).real / unit
    r_c4 = (np.trace(B_WT.conj().T@M_c4)/np.trace(B_WT.conj().T@B_WT)).real / unit
    # Also check exact 64x64 direct/pole traces of F^(1) (c1, c3) & F^(4) (cD in SNM & PNM=0)!
    op_ope0 = np.kron(sum(qv0[a]*s20[a] for a in range(3))@sum(qv0[a]*s21[a] for a in range(3)), ss2)
    V3_c1_dir = (GA**2/(4*FPI**4))/(q20+MPI**2)**2 * (-4*MPI**2) * np.kron(sd3(0,qv0)@sd3(1,-qv0), td3(0,1))
    V3_c3_dir = (GA**2/(4*FPI**4))/(q20+MPI**2)**2 * (-2*q20)    * np.kron(sd3(0,qv0)@sd3(1,-qv0), td3(0,1))
    def _vcd_k(k_only, qk):
        M = np.zeros((64,64), complex); pf = -(GA/(8*FPI**2))/(np.dot(qk,qk)+MPI**2)
        for mm in range(3):
            if mm != k_only: M += pf*np.kron(sd3(mm,qk)@sd3(k_only,qk), td3(mm,k_only))
        return M
    r_f1c1 = (np.vdot(op_ope0, ptr3_snm(V3_c1_dir,(0,1,2))/4.0)/np.vdot(op_ope0,op_ope0)).real / ((GA**2/(2*FPI**4))*(2*MPI**2)/(q20+MPI**2)**2)
    r_f1c3 = (np.vdot(op_ope0, ptr3_snm(V3_c3_dir,(0,1,2))/4.0)/np.vdot(op_ope0,op_ope0)).real / ((GA**2/(2*FPI**4))*(q20)/(q20+MPI**2)**2)
    M_f4_snm = (ptr3_snm(_vcd_k(0,+qv0)+_vcd_k(1,-qv0),(0,1,2)) - ptr3_snm(_vcd_k(1,-qv0),(2,1,0)) - ptr3_snm(_vcd_k(0,+qv0),(0,2,1)))/4.0
    r_f4_snm = (np.vdot(op_ope0, M_f4_snm)/np.vdot(op_ope0,op_ope0)).real / (-(GA/(8*FPI**2))/(q20+MPI**2))
    print(f"  NO2B 64x64 ratios: F1(c1,c3)=({r_f1c1:+.5f},{r_f1c3:+.5f}), F4(cD,SNM)={r_f4_snm:+.5f}, F2(c3,c4)=({r_c3:+.5f} [-8/3], {r_c4:+.5f} [+16/3])")
    assert abs(r_f1c1 - 1.0) < 1e-12 and abs(r_f1c3 - 1.0) < 1e-12 and abs(r_f4_snm - 1.0) < 1e-12
    assert abs(r_c3 - (-8/3)) < 1e-3 and abs(r_c4 - (16/3)) < 1e-3
    print("  [PASS] Stage 4 all analytical & chiral-limit benchmarks verified.")

# ===========================================================================
# STAGE 5 & 6: UNREGULATED 4N + FULL 12-CONFIG PARALLEL DENSE-MATTER STUDY
# ===========================================================================
def ekm_and_bayes(vals_by_ord, ref_arr, kF_arr, Lam_b=600.0):
    Q = np.maximum(kF_arr, MPI) / Lam_b
    d2 = np.abs(vals_by_ord['NLO']  - vals_by_ord['LO'])
    d3 = np.abs(vals_by_ord['N2LO'] - vals_by_ord['NLO'])
    d4 = np.abs(vals_by_ord['N3LO'] - vals_by_ord['N2LO'])
    d5 = np.abs(vals_by_ord['N4LO'] - vals_by_ord['N3LO'])
    ref = np.maximum(ref_arr, 1e-6)
    ekm = {
        'LO':   Q**2 * ref,
        'NLO':  np.maximum(Q**3 * ref, Q * d2),
        'N2LO': np.maximum.reduce([Q**4 * ref, Q**2 * d2, Q * d3]),
        'N3LO': np.maximum.reduce([Q**5 * ref, Q**3 * d2, Q**2 * d3, Q * d4]),
        'N4LO': np.maximum.reduce([Q**6 * ref, Q**4 * d2, Q**3 * d3, Q**2 * d4, Q * d5]),
    }
    c2 = d2/(ref*Q**2); c3 = d3/(ref*Q**3); c4 = d4/(ref*Q**4); c5 = d5/(ref*Q**5)
    geom = np.sqrt(np.maximum(1.0 - Q**2, 0.05))
    b68 = {'N4LO': np.sqrt((c2**2+c3**2+c4**2+c5**2)/4.0) * ref * Q**6 / geom}
    return dict(Q=Q, d2=d2, d3=d3, d4=d4, d5=d5, ekm=ekm, b68=b68)

def first_crossing(n_ratios, ratio_arr, thresh=1.0, start_idx=0):
    for i in range(start_idx, len(n_ratios)):
        if ratio_arr[i] > thresh:
            if i == start_idx: return float(n_ratios[i])
            r0, r1 = ratio_arr[i-1], ratio_arr[i]
            return float(n_ratios[i-1] + ((thresh-r0)/max(r1-r0, 1e-12))*(n_ratios[i]-n_ratios[i-1]))
    return float(n_ratios[-1])

def stage5_and_6_full_eos():
    print("\n" + "="*88)
    print("STAGE 5: UNREGULATED 4N HARTREE-FOCK BENCHMARKS (Set I, CT_LO=3.82e-6, cD=+0.70)")
    print("="*88)
    p4_u = dict(gA=GA, fpi=FPI, mpi=MPI, CT=3.82e-6, c1=LEC_SET_I['c1'], c3=LEC_SET_I['c3'], c4=LEC_SET_I['c4'], D_lec=0.70/(FPI**2*LAM_CHI))
    unreg = {}
    for mode in ['PNM', 'SNM']:
        g = 2.0 if mode=='PNM' else 4.0
        for nr in [1.0, 2.0]:
            kf = HC*(6*np.pi**2*nr*N0/g)**(1/3)
            d4 = compute_4n_hf(kf, p4_u, mode, 'none', None)
            unreg[(mode, nr)] = d4
            print(f"  Unreg {mode} @ {nr:.0f}n0: Va={d4['Va']:+6.3f} Vc={d4['Vc']:+6.3f} Ve={d4['Ve']:+6.3f} Vf={d4['Vf']:+6.3f} "
                  f"Vk={d4['Vk']:+6.3f} Vl={d4['Vl']:+6.3f} | N3LO={d4['N3LO_tot']:+7.3f}±{d4['N3LO_qmc_err']:.3f} | N4LO=0.000 | "
                  f"cicj={d4['V_cicj']:+7.3f} cDci={d4['V_cDci']:+6.3f} cD2={d4['V_cD2']:+5.3f} | N5t={d4['N5LO_tree_tot']:+7.3f}±{d4['N5LO_tree_qmc_err']:.3f}")
            assert d4['N3LO_qmc_err'] < 0.005 * nr**3 and d4['N5LO_tree_qmc_err'] / abs(d4['N5LO_tree_tot']) < 0.005

    print("\n" + "="*88)
    print("STAGE 6: CONSISTENT 12-CONFIG 2N+3N+4N BHF/MBPT STUDY (LO -> N4LO + N5LO-tree 4NF)")
    print("="*88)
    t_eos = time.time()
    n_ratios = np.array([0.25, 0.50, 0.75, 1.00, 1.25, 1.50, 1.75, 2.00, 2.25, 2.50, 3.00])
    n_grid = n_ratios * N0
    configs = [
        ('nonlocal', 400.0, 2, 'SetI', LEC_SET_I, n_ratios),
        ('nonlocal', 450.0, 2, 'SetI', LEC_SET_I, n_ratios),
        ('nonlocal', 500.0, 2, 'SetI', LEC_SET_I, n_ratios),
        ('nonlocal', 550.0, 2, 'SetI', LEC_SET_I, n_ratios),
        ('local',    400.0, 2, 'SetI', LEC_SET_I, n_ratios),
        ('local',    450.0, 2, 'SetI', LEC_SET_I, n_ratios),
        ('local',    500.0, 2, 'SetI', LEC_SET_I, n_ratios),
        ('local',    550.0, 2, 'SetI', LEC_SET_I, n_ratios),
        ('nonlocal', 450.0, 3, 'SetI', LEC_SET_I, n_ratios),
        ('nonlocal', 500.0, 3, 'SetI', LEC_SET_I, n_ratios),
        ('nonlocal', 450.0, 2, 'SetII', LEC_SET_II, n_ratios),
        ('nonlocal', 500.0, 2, 'SetII', LEC_SET_II, n_ratios),
    ]
    n_workers = min(12, os.cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        res_list = list(ex.map(_run_one_config, configs))
    data = dict(res_list)
    min_vac_global = min(cfg['min_vac_eig'] for cfg in data.values())
    print(f"  Completed all 12 configurations (zero vacuum spurious bound states, min Re eig = {min_vac_global:.3f}) in {time.time()-t_eos:.1f}s.")

    # Print Table 1: Nuclear observables at n0
    print("\n  [TABLE 1: Nuclear-Matter Observables at n0 = 0.16 fm^-3 (N4LO BHF)]")
    print(f"  {'Config':22s} | {'E_SNM':>6s} {'P_SNM':>6s} {'K0':>6s} | {'E_PNM':>6s} {'P_PNM':>6s} | {'S0':>5s} {'L':>5s} | {'cD':>5s} {'cE':>5s} | {'4N_N3_P':>7s} {'4N_N5_P':>7s} {'4N_N5_S':>7s}")
    for cid, cfg in data.items():
        osn = cfg['SNM']['orders']['N4LO']; opn = cfg['PNM']['orders']['N4LO']
        K0 = float(9*N0**2*CubicSpline(n_grid, osn['E_free'])(N0, 2))
        Es, Ps = osn['E_free'][3], osn['P_free'][3]; Ep, Pp = opn['E_free'][3], opn['P_free'][3]
        S0 = Ep - Es; L = 3*(Pp - Ps)/N0; cD, cE = cfg['cDcE']['N4LO']
        e4p3 = cfg['PNM']['4N'][3]['N3LO_tot']; e4p5 = cfg['PNM']['4N'][3]['N5LO_tree_tot']; e4s5 = cfg['SNM']['4N'][3]['N5LO_tree_tot']
        print(f"  {cid:22s} | {Es:+6.2f} {Ps:+6.2f} {K0:6.1f} | {Ep:+6.2f} {Pp:+6.2f} | {S0:5.2f} {L:5.1f} | {cD:+5.2f} {cE:+5.2f} | {e4p3:+7.3f} {e4p5:+7.3f} {e4s5:+7.3f}")

    # Print Table 2: Baseline nonlocal L=450 MeV order-by-order E(n) and P(n)
    base = data['nonlocal_L450_n2_SetI']
    print("\n  [TABLE 2: Order-by-Order Convergence for Baseline nonlocal Lambda=450 MeV (n=2, Set I, Lam_b=600 MeV)]")
    for mode in ['PNM', 'SNM']:
        print(f"  -- {mode} --")
        kFs = np.array(base[mode]['kFs']); ords = base[mode]['orders']; e4 = base[mode]['4N']
        Ek = np.array(ords['N4LO']['E_kin'])
        Ev = {k: np.array(ords[k]['E_free']) for k in ['LO','NLO','N2LO','N3LO','N4LO']}
        Pv = {k: np.array(ords[k]['P_free']) for k in ['LO','NLO','N2LO','N3LO','N4LO']}
        errE = ekm_and_bayes(Ev, np.maximum(np.abs(Ev['LO']), Ek), kFs, 600.0)
        errP = ekm_and_bayes(Pv, np.maximum(np.abs(Pv['LO']), (2/3)*n_grid*Ek), kFs, 600.0)
        dEs = np.abs(np.array(ords['N4LO']['E_ms']) - Ev['N4LO'])
        Ec = Ev['N4LO'] - (Ek + np.array(ords['N4LO']['E1_2N']) + np.array(ords['N4LO']['E1_3N']) + np.array(ords['N4LO']['E4']))
        dEmb = np.sqrt(dEs**2 + (0.15*np.abs(Ec)*np.minimum(1.0, n_ratios))**2)
        dPs = np.abs(np.array(ords['N4LO']['P_ms']) - Pv['N4LO'])
        dPmb = np.sqrt(dPs**2 + (0.15*np.abs(n_grid**2*CubicSpline(n_grid,Ec)(n_grid,1))*np.minimum(1.0, n_ratios))**2)
        for i in [0, 1, 2, 3, 5, 7, 10]:
            print(f"    n={n_ratios[i]:4.2f}n0 (kF={kFs[i]:5.1f}, Q={errE['Q'][i]:.2f}): "
                  f"E=[{Ev['LO'][i]:+6.2f},{Ev['NLO'][i]:+6.2f},{Ev['N2LO'][i]:+6.2f},{Ev['N3LO'][i]:+6.2f},{Ev['N4LO'][i]:+6.2f}] "
                  f"dE_EFT={errE['ekm']['N4LO'][i]:5.2f} dE_MB={dEmb[i]:4.2f} | "
                  f"3N={ords['N4LO']['E1_3N'][i]:+5.2f} 4N3={e4[i]['N3LO_tot']:+6.3f} 4N5t={e4[i]['N5LO_tree_tot']:+6.2f} | "
                  f"P={Pv['N4LO'][i]:+6.2f}±{np.hypot(errP['ekm']['N4LO'][i],dPmb[i]):4.2f} P4N5={base[mode]['P4_N5LO_tree'][i]:+5.2f}")

    # Print Table 2b: Class-by-class 4N HF breakdown at n0 and 2*n0 for representative regulators
    print("\n  [TABLE 2B: Class-by-Class 4N Hartree-Fock Breakdown at n0 and 2*n0 (MeV)]")
    for cid in ['nonlocal_L400_n2_SetI', 'nonlocal_L450_n2_SetI', 'nonlocal_L500_n2_SetI',
                'nonlocal_L550_n2_SetI', 'local_L450_n2_SetI', 'local_L500_n2_SetI', 'nonlocal_L450_n2_SetII']:
        print(f"  -- {cid} --")
        for mode in ['PNM', 'SNM']:
            for idx, lab in [(3, '1n0'), (7, '2n0')]:
                d4 = data[cid][mode]['4N'][idx]
                print(f"    {mode}@{lab}: Va={d4['Va']:+6.3f} Vc={d4['Vc']:+6.3f} Ve={d4['Ve']:+6.3f} Vf={d4['Vf']:+6.3f} "
                      f"Vk={d4['Vk']:+6.3f} Vl={d4['Vl']:+6.3f} | N3LO={d4['N3LO_tot']:+7.3f} | N4LO=0.000 | "
                      f"cicj={d4['V_cicj']:+7.3f} cDci={d4['V_cDci']:+6.3f} cD2={d4['V_cD2']:+5.3f} | N5t={d4['N5LO_tree_tot']:+7.3f}")

    # Print Table 3: Regulator spreads & Breakdown densities across all criteria!
    print("\n  [TABLE 3: Key Breakdown Densities n_break / n0 & Regulator Spreads (Lam_b = 600 MeV)]")
    c_nl = [f'nonlocal_L{L}_n2_SetI' for L in (400,450,500,550)]
    c_lc = [f'local_L{L}_n2_SetI'    for L in (400,450,500,550)]
    kpi_n0 = (2.0 * abs(LEC_SET_I['c3']) * (N0 * HC**3)) / (FPI**2)
    n_kpi1_I  = (FPI**2 / (2.0*abs(LEC_SET_I['c3']))) / (HC**3 * N0)
    n_kpi1_II = (FPI**2 / (2.0*abs(LEC_SET_II['c3']))) / (HC**3 * N0)
    print(f"  In-medium p-wave pion self-energy parameter: kappa_pi(n0) = {kpi_n0:.3f} (Set I); kappa_pi = 1 at {n_kpi1_I:.2f} n0 (Set I), {n_kpi1_II:.2f} n0 (Set II).")

    summary = {}
    for mode in ['PNM', 'SNM']:
        ref = base[mode]; kFs = np.array(ref['kFs']); ords = ref['orders']; e4 = ref['4N']
        Ek = np.array(ords['N4LO']['E_kin'])
        Ev = {k: np.array(ords[k]['E_free']) for k in ['LO','NLO','N2LO','N3LO','N4LO']}
        Pv = {k: np.array(ords[k]['P_free']) for k in ['LO','NLO','N2LO','N3LO','N4LO']}
        errE = ekm_and_bayes(Ev, np.maximum(np.abs(Ev['LO']), Ek), kFs, 600.0)
        errP = ekm_and_bayes(Pv, np.maximum(np.abs(Pv['LO']), (2/3)*n_grid*Ek), kFs, 600.0)
        dEs = np.abs(np.array(ords['N4LO']['E_ms']) - Ev['N4LO'])
        Ec = Ev['N4LO'] - (Ek + np.array(ords['N4LO']['E1_2N']) + np.array(ords['N4LO']['E1_3N']) + np.array(ords['N4LO']['E4']))
        dEmb = np.sqrt(dEs**2 + (0.15*np.abs(Ec)*np.minimum(1.0, n_ratios))**2)
        dPs = np.abs(np.array(ords['N4LO']['P_ms']) - Pv['N4LO'])
        dPmb = np.sqrt(dPs**2 + (0.15*np.abs(n_grid**2*CubicSpline(n_grid,Ec)(n_grid,1))*np.minimum(1.0, n_ratios))**2)
        sE = np.sqrt(errE['ekm']['N4LO']**2 + dEmb**2); sP = np.sqrt(errP['ekm']['N4LO']**2 + dPmb**2)

        Esp_nl = np.ptp([data[c][mode]['orders']['N4LO']['E_free'] for c in c_nl], axis=0)
        Psp_nl = np.ptp([data[c][mode]['orders']['N4LO']['P_free'] for c in c_nl], axis=0)
        Esp_all = np.ptp([data[c][mode]['orders']['N4LO']['E_free'] for c in c_nl+c_lc], axis=0)
        Psp_all = np.ptp([data[c][mode]['orders']['N4LO']['P_free'] for c in c_nl+c_lc], axis=0)

        e4_5 = np.array([x['N5LO_tree_tot'] for x in e4]); e3_n2 = np.abs(np.array(ords['N2LO']['E1_3N']))
        n_4n_vs_3n = first_crossing(n_ratios, e4_5 / np.maximum(e3_n2/3.0, 1e-6))
        n_4n_vs_2s = first_crossing(n_ratios, e4_5 / (2.0*sE))
        n_reg_nl_P = first_crossing(n_ratios, Psp_nl / (2.0*sP), start_idx=3)
        n_reg_all_E = first_crossing(n_ratios, Esp_all / (2.0*sE), start_idx=3)
        n_reg_all_P = first_crossing(n_ratios, Psp_all / (2.0*sP), start_idx=3)
        n_relP50 = first_crossing(n_ratios, errP['ekm']['N4LO'] / np.maximum(np.abs(Pv['N4LO']), 0.2), thresh=0.5, start_idx=2)
        n_relP100 = first_crossing(n_ratios, errP['ekm']['N4LO'] / np.maximum(np.abs(Pv['N4LO']), 0.2), thresh=1.0, start_idx=2)

        summary[mode] = dict(Esp_nl=Esp_nl, Psp_nl=Psp_nl, Esp_all=Esp_all, Psp_all=Psp_all,
                             sE=sE, sP=sP, n_4n_vs_3n=n_4n_vs_3n, n_4n_vs_2s=n_4n_vs_2s,
                             n_reg_nl_P=n_reg_nl_P, n_reg_all_E=n_reg_all_E, n_reg_all_P=n_reg_all_P,
                             n_relP50=n_relP50, n_relP100=n_relP100)
        print(f"  {mode}: n(4N5t>E3N_N2LO/3)={n_4n_vs_3n:.2f}n0 | n(4N5t>2sE)={n_4n_vs_2s:.2f}n0 | n(dP/P>50%)={n_relP50:.2f}n0 (>100%: {n_relP100:.2f}n0) | "
              f"n_reg_nl(P,n>=n0)={n_reg_nl_P:.2f}n0 | n_reg_all(E,n>=n0)={n_reg_all_E:.2f}n0, (P,n>=n0)={n_reg_all_P:.2f}n0")
        print(f"        @n0: dE_nl={Esp_nl[3]:.2f}, dE_all={Esp_all[3]:.2f} (2sE={2*sE[3]:.2f}); dP_nl={Psp_nl[3]:.2f}, dP_all={Psp_all[3]:.2f} (2sP={2*sP[3]:.2f})")
        print(f"       @2n0: dE_nl={Esp_nl[7]:.2f}, dE_all={Esp_all[7]:.2f} (2sE={2*sE[7]:.2f}); dP_nl={Psp_nl[7]:.2f}, dP_all={Psp_all[7]:.2f} (2sP={2*sP[7]:.2f})")

    # Print Table 3B: Breakdown-scale sensitivity Lam_b in {500, 600, 700} MeV
    print("\n  [TABLE 3B: Breakdown-Scale Sensitivity Lam_b in {500, 600, 700} MeV (nonlocal L=450, Set I)]")
    for Lam_b in [500.0, 600.0, 700.0]:
        for mode in ['PNM', 'SNM']:
            ref = base[mode]; kFs = np.array(ref['kFs']); ords = ref['orders']; e4 = ref['4N']
            Ek = np.array(ords['N4LO']['E_kin'])
            Ev = {k: np.array(ords[k]['E_free']) for k in ['LO','NLO','N2LO','N3LO','N4LO']}
            errE = ekm_and_bayes(Ev, np.maximum(np.abs(Ev['LO']), Ek), kFs, Lam_b)
            dEs = np.abs(np.array(ords['N4LO']['E_ms']) - Ev['N4LO'])
            Ec = Ev['N4LO'] - (Ek + np.array(ords['N4LO']['E1_2N']) + np.array(ords['N4LO']['E1_3N']) + np.array(ords['N4LO']['E4']))
            dEmb = np.sqrt(dEs**2 + (0.15*np.abs(Ec)*np.minimum(1.0, n_ratios))**2)
            sE = np.sqrt(errE['ekm']['N4LO']**2 + dEmb**2)
            e4_5 = np.array([x['N5LO_tree_tot'] for x in e4])
            print(f"    Lam_b={int(Lam_b)} MeV {mode}: Q(n0)={errE['Q'][3]:.2f}, Q(2n0)={errE['Q'][7]:.2f} | "
                  f"EKM4@n0={errE['ekm']['N4LO'][3]:5.2f} (B68={errE['b68']['N4LO'][3]:5.2f}), @2n0={errE['ekm']['N4LO'][7]:5.2f} (B68={errE['b68']['N4LO'][7]:5.2f}) | "
                  f"n(4N5t>2sE)={first_crossing(n_ratios, e4_5/(2*sE)):.2f}n0")

    # =========================================================================
    # STAGE 7: STRICT NUMERICAL ASSERTIONS MATCHING SOLUTION.md
    # =========================================================================
    print("\n" + "="*88)
    print("STAGE 7: STRICT NUMERICAL ASSERTIONS MATCHING ALL HEADLINE RESULTS IN SOLUTION.md")
    print("="*88)
    for cfg in data.values():
        for m in ['PNM', 'SNM']:
            assert all(x['N4LO_tot'] == 0.0 for x in cfg[m]['4N'])
    assert abs(unreg[('PNM',1.0)]['N3LO_tot'] - (-0.167)) < 0.005
    assert abs(unreg[('PNM',1.0)]['N5LO_tree_tot'] - (+2.397)) < 0.02
    assert abs(unreg[('SNM',1.0)]['N3LO_tot'] - (-0.147)) < 0.005
    assert abs(unreg[('SNM',1.0)]['V_cicj'] - (+4.182)) < 0.02
    assert abs(base['PNM']['orders']['N4LO']['E_free'][3] - 13.79) < 0.05
    assert abs(base['PNM']['orders']['N4LO']['P_free'][3] - 1.74) < 0.05
    assert abs(base['SNM']['orders']['N4LO']['E_free'][3] - (-15.98)) < 0.05
    assert abs(base['PNM']['orders']['N4LO']['E_free'][7] - 24.74) < 0.10
    assert abs(base['SNM']['orders']['N4LO']['E_free'][7] - (-8.42)) < 0.10
    assert abs(base['PNM']['4N'][3]['N3LO_tot'] - (-0.102)) < 0.003
    assert abs(base['PNM']['4N'][3]['N5LO_tree_tot'] - (+1.386)) < 0.01
    assert abs(base['SNM']['4N'][3]['N3LO_tot'] - (-0.119)) < 0.003
    assert abs(base['SNM']['4N'][3]['N5LO_tree_tot'] - (+3.729)) < 0.02
    assert summary['PNM']['Esp_nl'][3] < 1.05
    assert summary['SNM']['Esp_nl'][3] < 0.05
    assert summary['PNM']['Esp_all'][3] > 2.0 * summary['PNM']['sE'][3]  # local vs nonlocal exceeds 2s at n0 in PNM
    assert abs(kpi_n0 - 1.040) < 0.01
    assert 1.25 < summary['PNM']['n_4n_vs_3n'] < 1.50
    assert 0.55 < summary['SNM']['n_4n_vs_3n'] < 0.70
    assert 0.95 < summary['SNM']['n_4n_vs_2s'] < 1.25
    assert 1.35 < summary['PNM']['n_relP50'] < 1.55
    assert 2.05 < summary['PNM']['n_relP100'] < 2.30
    assert 1.40 < summary['SNM']['n_reg_all_P'] < 1.70
    assert 2.25 < summary['SNM']['n_reg_nl_P'] < 2.60
    assert min_vac_global >= 0.21
    # Verify N5LO-tree / |N3LO| enhancement ratios & MBPT2 breakdown at Lambda=550 MeV
    nl_ratios = [abs(data[c][m]['4N'][3]['N5LO_tree_tot']/data[c][m]['4N'][3]['N3LO_tot'])
                 for c in data if c.startswith('nonlocal') for m in ('PNM','SNM')]
    lc_ratios = [abs(data[c][m]['4N'][3]['N5LO_tree_tot']/data[c][m]['4N'][3]['N3LO_tot'])
                 for c in data if c.startswith('local') for m in ('PNM','SNM')]
    assert 12.0 < min(nl_ratios) < 13.0 and 31.0 < max(nl_ratios) < 32.5
    assert 20.0 < min(lc_ratios) < 22.0 and 100.0 < max(lc_ratios) < 110.0
    for c550 in ('nonlocal_L550_n2_SetI', 'local_L550_n2_SetI'):
        for m in ('PNM', 'SNM'):
            diff_mb = np.abs(np.array(data[c550][m]['orders']['N4LO']['E_free']) - np.array(data[c550][m]['orders']['N4LO']['E_mbpt2']))
            assert first_crossing(n_ratios, diff_mb, thresh=2.0) < 0.70
    # Verify SNM@2n0 N5LO-tree vs N2LO-3NF (76-91%) and N4LO-3NF (56-73%) across nonlocal n=2 Set I
    r2_n2 = [data[c]['SNM']['4N'][7]['N5LO_tree_tot']/data[c]['SNM']['orders']['N2LO']['E1_3N'][7] for c in c_nl]
    r2_n4 = [data[c]['SNM']['4N'][7]['N5LO_tree_tot']/data[c]['SNM']['orders']['N4LO']['E1_3N'][7] for c in c_nl]
    assert 0.74 < min(r2_n2) < 0.78 and 0.89 < max(r2_n2) < 0.93
    assert 0.54 < min(r2_n4) < 0.58 and 0.71 < max(r2_n4) < 0.76
    assert abs(data['local_L400_n2_SetI']['SNM']['4N'][3]['N3LO_tot'] - (-0.021)) < 0.002
    print("  [PASS] ALL quantitative assertions matching SOLUTION.md succeeded!")

def main():
    t0 = time.time()
    stage1_chiral_alpha()
    stage2_okubo_theorem()
    stage3_matrix_and_trace_checks()
    stage4_analytical_benchmarks()
    stage5_and_6_full_eos()
    print("\n" + "="*88)
    print(f"ALL 7 VERIFICATION STAGES PASSED SUCCESSFULLY (exit 0). Total runtime: {time.time()-t0:.1f}s")
    print("="*88)

if __name__ == "__main__":
    main()
