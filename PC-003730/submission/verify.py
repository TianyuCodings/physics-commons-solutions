#!/usr/bin/env python3
"""
Standalone, deterministic verification script for Physics Commons problem PC-003730:
  "Subleading four-nucleon forces and convergence of the dense-matter energy"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, deterministic).
Runtime: ~30-50 seconds on Linux (well under 5 minutes).

Scope (honest partial result addressing the 4N derivation, dense-matter evaluation,
Kaiser 2012 reconciliation, and scale comparison with published complete N3LO benchmarks;
incomplete lower-body LO-N4LO EOS/error bands/breakdown-density claims withdrawn):
  Stage 1: Chiral SU(2) Lagrangian & exact alpha-invariance of V_4pi(alpha) + V_3piN(alpha)
           = V^e + V^f (matching Epelbaum 2006/2007 alpha=0 convention).
  Stage 2: Exact multilinear Okubo Unitary Transformation (UT) benchmarks, exhaustive graph
           enumeration & vanishing theorem V_{4N}^{N4LO} == 0 across ALL 94 connected L=0
           N4LO topologies in Delta-less chiEFT (all 17 static Delta_v=1 topologies + all 77
           single-1/m_N recoil/kinetic insertions, including explicit I_pi=0 check and 7-vertex
           trees; 4pi-NN proven impossible at A=4, L=0), heavy-Delta(1232) decoupling
           (O(1/Delta m) = 0, O(1/Delta m^2) != 0) plus exact finite-Delta m static Delta-full
           Okubo UT verification (proving 2-Delta at N3LO and 1-Delta + residual c_i at N4LO
           are exact static trees for any Delta m > 0 with non-vanishing N4LO cross term),
           complete 17-topology N3LO reduction via (S_C, S_WT, S_A) + H_WT^contact yielding
           ALL 7 canonical Epelbaum classes (V^a, V^c, V^e, V^f, V^k, V^l, V^n -- including
           V^n induced by [V_LO, S_C]), and exhaustive 6-topology N5LO-tree (sum Delta_v = 2)
           classification (only V^(c_i c_j), V^(c_D c_i), V^(c_D^2)).
  Stage 3: Exact 256x256 spin-isospin operator construction for ALL 10 4N classes (7 N3LO +
           3 N5LO-tree): direct Hamiltonian + Okubo UT (+ S_C for V^n) match to
           < 1e-14, Hermiticity, Parity, Isospin SU(2), exact PNM selection rules, and 20/20
           vectorized S_4 Hartree-Fock trace cross-checks to < 1e-13.
  Stage 4: Analytical & primary-literature benchmarks:
           - 4A: Chiral-limit scaling (N3LO ~ k_F^7, N5LO-tree ~ k_F^9).
           - 4B: Exact 1D analytic 2-cycle (03)(1)(2) of V^(c_i c_j) vs 9D QMC & kappa_pi(n)
                 comparison with Baym et al. (1707.04966) (g_A/f_pi)^2 (n/Delta).
           - 4C: Complete quantitative reconciliation with Kaiser (2012, arXiv:1209.4556)
                 exact Eqs. (1)-(28) (Sec. 2, Sec. 3, Sec. 4, Fig. 13 grand totals in SNM & PNM
                 at rho_0 and 2*rho_0), proving V^(c_i c_j) at Delta-saturation reproduces
                 Kaiser Sec. 3 identically.
           - 4D: Cross-check of all 7 N3LO classes against Kaiser & Milkus (2016, 1508.07323)
                 analytic V^n, V^l, V^k formulas and Tews et al. (1206.0025) / Kruger et al.
                 (1304.2212) published N3LO 4N energies using published C_T values.
  Stage 5: Complete 10-monomial quadratic LEC basis for N5LO-tree 4NFs across unregulated,
           nonlocal Jacobi (n=2,3,4), and local pion-propagator (n=2) regulators; evaluation
           across published Roy-Steiner (Machleidt & Sammarruca 2402.14032 Table 3, Delta-less
           and Delta-full residual LECs), EGM (Kruger 1304.2212 Table II), Kaiser Delta-sat,
           and Drischler et al. (1710.08220 / 2004.07805 Table I) c_D values; explicit
           waterfall from Kaiser (2012) Fig. 13 to regulated Delta-less N5LO-tree 4NFs; and
           exact Delta-full bilinear decomposition (res [N5LO] + Delta-Delta [N3LO] +
           cross [N4LO] = total Delta-less) showing order promotion rather than net reduction.
  Stage 6: Smooth density profiles E_4N(n) and pressures P_4N(n) = n^2 dE_4N/dn across
           n/n0 in [0.25, 2.50] for N3LO (all 7 classes), N4LO (= 0 exact), and N5LO-tree
           across regulators, contrasted directly with published complete N3LO 2N+3N+4N
           benchmarks from Tews et al. (1206.0025), Kruger et al. (1304.2212), and Drischler
           et al. (2004.07232, 2004.07805).
  Stage 7: Strict numerical assertions verifying every headline number reported in SOLUTION.md.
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
from scipy.interpolate import CubicSpline
from scipy.stats import qmc

# ===========================================================================
# GLOBAL PHYSICAL CONSTANTS & PUBLISHED LEC SETS (MeV, fm)
# ===========================================================================
HC = 197.3269804      # MeV fm
MN = 938.919          # MeV (isoscalar nucleon mass)
MPI = 138.04          # MeV (isospin-averaged pion mass; Tews/Kruger convention)
FPI = 92.4            # MeV (pion decay constant)
GA = 1.29             # axial coupling (Goldberger-Treiman matched; Tews/Kruger convention)
LAM_CHI = 700.0       # MeV (3NF c_D/c_E scale)
N0 = 0.16             # fm^-3 (reference saturation density)

# Kaiser (2012, arXiv:1209.4556) constants:
GA_KAISER = 1.3
MPI_KAISER = 135.0
FPI_KAISER = 92.4
DELTA_KAISER = 293.0  # MeV (m_Delta - m_N)

# Published Delta-less & Delta-full pi-N LEC sets (GeV^-1):
# - RS NNLO/N3LO/N4LO: Hoferichter et al. (2015, 2016) / Siemens et al. (1610.08978) / Machleidt & Sammarruca (2402.14032 Table 3)
# - EGM N2/N3LO: Epelbaum et al. (2005) / Kruger et al. (1304.2212 Table II; c4=3.40)
# - Kaiser Delta-sat: c1=0, c3=-gA^2/(2 Delta), c4=+gA^2/(4 Delta)
PUBLISHED_LECS = {
    'Kaiser_Dsat_K': dict(c1=0.00,  c3=-GA_KAISER**2/(2*0.293), c4=+GA_KAISER**2/(4*0.293), gA=GA_KAISER, mpi=MPI_KAISER),
    'Kaiser_Dsat':   dict(c1=0.00,  c3=-GA**2/(2*0.293),        c4=+GA**2/(4*0.293),        gA=GA, mpi=MPI),
    'RS_N2LO_Dless': dict(c1=-0.74, c3=-3.61, c4=+2.44, gA=GA, mpi=MPI),
    'EGM_N2N3LO':    dict(c1=-0.81, c3=-3.40, c4=+3.40, gA=GA, mpi=MPI),
    'RS_N3LO_Dless': dict(c1=-1.07, c3=-5.32, c4=+3.56, gA=GA, mpi=MPI),
    'RS_N4LO_Dless': dict(c1=-1.10, c3=-5.54, c4=+4.17, gA=GA, mpi=MPI),
    'RS_N2LO_Dfull': dict(c1=-0.74, c3=-0.65, c4=+0.96, gA=GA, mpi=MPI),
    'RS_N3LO_Dfull': dict(c1=-1.25, c3=-2.41, c4=+1.66, gA=GA, mpi=MPI),
    'RS_N4LO_Dfull': dict(c1=-1.11, c3=-1.99, c4=+1.88, gA=GA, mpi=MPI),
}

# Published N3LO NN contact C_T values (fm^2 -> MeV^-2 via 1/HC^2; Kruger et al. 1304.2212 Table I):
PUBLISHED_CT_FM2 = {
    'EGM_450_500': -0.45,
    'EGM_450_700': -0.24,
    'EM_500':      +0.22,
}

# Published 3N c_D fits (Drischler et al. 2004.07805 Table I; EMN Lambda=450, 500 MeV):
PUBLISHED_CD = {
    'EMN450_N2LO': +2.25,
    'EMN500_N2LO': -1.75,
    'EMN450_N3LO':  0.00,
    'EMN500_N3LO': -3.00,
}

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
    inv_H0 = np.zeros(dim, dtype=float)
    if dim > 1:
        inv_H0[1:] = 1.0 / E0[1:]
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
# MODULE B: COMPLETE 10-CLASS 4N OPERATORS (7 N3LO + 3 N5LO-TREE) & S_4 HF ENGINE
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

def _spin_tr_cross_01_23(cycs, w1, w2):
    N = w1.shape[0]
    eb = [np.broadcast_to(np.eye(3)[a], (N, 3)) for a in range(3)]
    acc = np.zeros(N, dtype=complex)
    for a1, b1, c1, s1 in EPS3:
        for a2, b2, c2, s2 in EPS3:
            tv = _spin_tr_prod(cycs, eb[a1], eb[b1], eb[a2], eb[b2])
            if not (np.isscalar(tv) and tv == 0.0):
                acc += (s1 * s2) * w1[:, c1] * w2[:, c2] * tv
    return acc

ALL_4N_KEYS = ['Va','Vc','Ve','Vf','Vk','Vl','Vn','V_cicj','V_cDci','V_cD2']

def eval_4n_classes_batch(p0, p1, p2, p3, params, mode='SNM', reg_type='none', Lambda=None, n_exp=2, active=None):
    """
    Vectorized S_4 Hartree-Fock trace for all 7 canonical Epelbaum (2006, 2007) N3LO classes
    (Va, Vc, Ve [3piN, alpha=0], Vf [4pi, alpha=0], Vk, Vl, Vn) and all 3 non-vanishing
    static sum(Delta_v)=2 N5LO-tree classes (V_cicj, V_cDci, V_cD2).
    """
    gA = params['gA']; fpi = params['fpi']; mpi = params['mpi']; CT = params['CT']
    c1 = params['c1']; c3 = params['c3']; c4 = params['c4']; D_lec = params['D_lec']
    ps = [p0, p1, p2, p3]; N = p0.shape[0]; iso = ISO4[mode]
    want = set(ALL_4N_KEYS) if active is None else set(active)

    if reg_type == 'nonlocal' and Lambda is not None:
        pbar = 0.25 * (p0 + p1 + p2 + p3)
        Pjac2 = 0.5 * sum(np.sum((p - pbar)**2, axis=-1) for p in ps)
        f_nl = np.exp(-2.0 * (Pjac2 / Lambda**2)**n_exp)
    else:
        f_nl = 1.0

    out = {k: np.zeros(N, dtype=float) for k in want}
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

        # 1. Va (Epelbaum Class I, S_aut = 2)
        if 'Va' in want and p[0] != 0 and p[3] != 3:
            pref_a = (0.5*sgn) * (gA**6 / (16.0*fpi**6)) * (r0*r01*r3) / (w0_2 * w01_2**2 * w3_2)
            acc = np.zeros(N, dtype=complex)
            if abs(iso['t01x_t23x'][pidx]) > 1e-14: acc += iso['t01x_t23x'][pidx] * _spin_tr_prod(cycs, q0, None, None, q3) * (q0_d_q01*q01_d_q3)
            if abs(iso['t0t3'][pidx]) > 1e-14:      acc += iso['t0t3'][pidx] * _spin_tr_prod(cycs, q0, q0_x_q01, q01_x_q3, q3)
            if abs(iso['t03x_t1'][pidx]) > 1e-14:   acc += iso['t03x_t1'][pidx] * _spin_tr_prod(cycs, q0, None, q01_x_q3, q3) * q0_d_q01
            if abs(iso['t03x_t2'][pidx]) > 1e-14:   acc += iso['t03x_t2'][pidx] * _spin_tr_prod(cycs, q0, q0_x_q01, None, q3) * q01_d_q3
            out['Va'] += (pref_a * acc).real

        # 2. Vc (Epelbaum Class II reducible, S_aut = 1)
        if 'Vc' in want and p[0] != 0 and p[3] != 3:
            pref_c = sgn * (-(gA**4 / (32.0*fpi**6))) * (r0*r01*r3) / (w0_2 * w01_2 * w3_2)
            acc = np.zeros(N, dtype=complex)
            if abs(iso['t01x_t23x'][pidx]) > 1e-14: acc += iso['t01x_t23x'][pidx] * _spin_tr_prod(cycs, q0, None, None, q3) * q01_d_q3
            if abs(iso['t03x_t1'][pidx]) > 1e-14:   acc += iso['t03x_t1'][pidx] * _spin_tr_prod(cycs, q0, None, q01_x_q3, q3)
            out['Vc'] += (pref_c * acc).real

        # 3. Ve (Epelbaum alpha=0 3piN star): common symmetric local regulator r0*r1*r2*r3 preserves exact alpha-invariance of Ve+Vf!
        if 'Ve' in want and p[1] != 1 and p[2] != 2 and p[3] != 3 and abs(iso['t0t1_t2t3'][pidx]) > 1e-14:
            pref_e = sgn * (gA**4 / (64.0*fpi**6)) * (r0*r1*r2*r3) / (w1_2*w2_2*w3_2)
            out['Ve'] += (pref_e * iso['t0t1_t2t3'][pidx] * _spin_tr_prod(cycs, q2+q3, q1, q2, q3)).real

        # 4. Vf (Epelbaum alpha=0 4pi star: (gA^4/(128 fpi^6)) [(q0+q1)^2 + mpi^2] prod(sm.qm/wm^2) (t0.t1)(t2.t3) + all perm.)
        if 'Vf' in want and p[0] != 0 and p[1] != 1 and p[2] != 2 and p[3] != 3 and abs(iso['t0t1_t2t3'][pidx]) > 1e-14:
            pref_f = sgn * (gA**4 / (128.0*fpi**6)) * (r0*r1*r2*r3) / (w0_2*w1_2*w2_2*w3_2)
            out['Vf'] += (pref_f * iso['t0t1_t2t3'][pidx] * _spin_tr_prod(cycs, q0, q1, q2, q3) * (q01_2 + mpi**2)).real

        # 5. Vk (Epelbaum Class IV, 0<->1 symmetrized -> identically 0 in PNM)
        if 'Vk' in want and p[3] != 3 and abs(CT) > 0:
            pref_k = sgn * (CT * gA**4 / (4.0*fpi**4)) * (r01*r3) / (w01_2**2 * w3_2)
            acc = np.zeros(N, dtype=complex)
            i1 = iso['t13x_t2'][pidx]; i2 = iso['t03x_t2'][pidx]
            if abs(i1 - i2) > 1e-14:
                acc += 0.5*(i1 - i2) * _spin_tr_cross_ij(cycs, 0, 1, q01, [None, None, None, q3]) * q01_d_q3
            j1 = iso['t1t3'][pidx]; j2 = iso['t0t3'][pidx]
            if abs(j1 - j2) > 1e-14:
                acc += 0.5*(j1 - j2) * _spin_tr_cross_ij(cycs, 0, 1, q01, [None, None, q01_x_q3, q3])
            out['Vk'] += (pref_k * acc).real

        # 6. Vl (Epelbaum Class V, 0<->1 symmetrized -> identically 0 in PNM)
        if 'Vl' in want and p[3] != 3 and abs(CT) > 0:
            i1 = iso['t13x_t2'][pidx]; i2 = iso['t03x_t2'][pidx]
            if abs(i1 - i2) > 1e-14:
                pref_l = sgn * (CT * gA**2 / (8.0*fpi**4)) * (r01*r3) / (w01_2 * w3_2)
                out['Vl'] += (pref_l * 0.5*(i1 - i2) * _spin_tr_cross_ij(cycs, 0, 1, q01, [None, None, None, q3])).real

        # 7. Vn (Epelbaum Class VII, C_T^2 g_A^2 induced by [V_LO, S_C], 0<->1 & 2<->3 symmetrized -> identically 0 in PNM)
        if 'Vn' in want and abs(CT) > 0 and (p[0] != 0 or p[1] != 1):
            i_sym = 0.25*(iso['t1t2'][pidx] - iso['t0t2'][pidx] - iso['t1t3'][pidx] + iso['t0t3'][pidx])
            if abs(i_sym) > 1e-14:
                pref_n = sgn * (CT**2 * gA**2 / (2.0*fpi**2)) * r01 / (w01_2**2)
                out['Vn'] += (pref_n * i_sym * _spin_tr_cross_01_23(cycs, q01, q01)).real

        # 8. N5LO-tree V^(c_i c_j) (S_aut = 2)
        if 'V_cicj' in want and p[0] != 0 and p[3] != 3:
            pref_cc = (0.5*sgn) * (gA**2 / (4.0*fpi**6)) * (r0*r01*r3) / (w0_2 * w01_2 * w3_2)
            Aj = 4.0*c1*mpi**2 + 2.0*c3*q0_d_q01; Ak = 4.0*c1*mpi**2 - 2.0*c3*q01_d_q3
            acc = np.zeros(N, dtype=complex)
            if abs(iso['t0t3'][pidx]) > 1e-14: acc += iso['t0t3'][pidx] * _spin_tr_prod(cycs, q0, None, None, q3) * (Aj*Ak)
            if abs(c4) > 0:
                if abs(iso['t03x_t1'][pidx]) > 1e-14: acc += iso['t03x_t1'][pidx] * (+c4*Ak) * _spin_tr_prod(cycs, q0, q0_x_q01, None, q3)
                if abs(iso['t03x_t2'][pidx]) > 1e-14: acc += iso['t03x_t2'][pidx] * (-c4*Aj) * _spin_tr_prod(cycs, q0, None, q01_x_q3, q3)
                if abs(iso['t01x_t23x'][pidx]) > 1e-14: acc += iso['t01x_t23x'][pidx] * (-c4**2) * _spin_tr_prod(cycs, q0, q0_x_q01, q01_x_q3, q3)
            out['V_cicj'] += (pref_cc * acc).real

        # 9. N5LO-tree V^(c_D c_i) (S_aut = 2)
        if 'V_cDci' in want and p[3] != 3 and abs(D_lec) > 0:
            pref_dc = (0.5*sgn) * (-(gA*D_lec / (8.0*fpi**4))) * (r01*r3) / (w01_2 * w3_2)
            Ak = 4.0*c1*mpi**2 - 2.0*c3*q01_d_q3
            acc = np.zeros(N, dtype=complex)
            if abs(iso['t0t3'][pidx]) > 1e-14: acc += iso['t0t3'][pidx] * Ak * _spin_tr_prod(cycs, q01, None, None, q3)
            if abs(iso['t1t3'][pidx]) > 1e-14: acc += iso['t1t3'][pidx] * Ak * _spin_tr_prod(cycs, None, q01, None, q3)
            if abs(c4) > 0:
                if abs(iso['t03x_t2'][pidx]) > 1e-14: acc += iso['t03x_t2'][pidx] * (-c4) * _spin_tr_prod(cycs, q01, None, q01_x_q3, q3)
                if abs(iso['t13x_t2'][pidx]) > 1e-14: acc += iso['t13x_t2'][pidx] * (-c4) * _spin_tr_prod(cycs, None, q01, q01_x_q3, q3)
            out['V_cDci'] += (pref_dc * acc).real

        # 10. N5LO-tree V^(c_D^2) (S_aut = 8)
        if 'V_cD2' in want and abs(D_lec) > 0 and (p[0] != 0 or p[1] != 1):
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

# 4 scrambled 9D Sobol replicates of 2^14 = 16384 points (= 65536 total QMC samples; smooth across kF!)
_SOBOL9 = [np.clip(qmc.Sobol(d=9, scramble=True, seed=4001+r).random_base2(m=14), 1e-12, 1-1e-12) for r in range(4)]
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

# 6D Sobol (for Kaiser Sec. 3.3 1-ring crossed integral)
_SOBOL6 = [np.clip(qmc.Sobol(d=6, scramble=True, seed=2026+r).random_base2(m=15), 1e-12, 1-1e-12) for r in range(2)]
def _u3(U):
    r0=np.cbrt(U[:,0]); r1=np.cbrt(U[:,1]); c1=2*U[:,2]-1; s1=np.sqrt(np.maximum(0,1-c1**2))
    r2=np.cbrt(U[:,3]); c2=2*U[:,4]-1; s2=np.sqrt(np.maximum(0,1-c2**2)); ph2=2*np.pi*U[:,5]
    N=len(r0)
    return (np.column_stack([np.zeros(N),np.zeros(N),r0]), np.column_stack([r1*s1,np.zeros(N),r1*c1]),
            np.column_stack([r2*s2*np.cos(ph2),r2*s2*np.sin(ph2),r2*c2]))
_U3_REPS = [_u3(U) for U in _SOBOL6]

def compute_4n_hf(kF, params, mode='SNM', reg_type='none', Lambda=None, n_exp=2, active=None, n_reps=4):
    g_deg = 2.0 if mode == 'PNM' else 4.0
    vol = (1.0 / g_deg) * (kF**3 / (6.0 * np.pi**2))**3
    keys = ALL_4N_KEYS if active is None else list(active)
    vals = {k: [] for k in keys}
    for u0, u1, u2, u3 in _U4_REPS[:n_reps]:
        res = eval_4n_classes_batch(kF*u0, kF*u1, kF*u2, kF*u3, params, mode=mode,
                                    reg_type=reg_type, Lambda=Lambda, n_exp=n_exp, active=keys)
        for k in keys: vals[k].append(vol * float(np.mean(res[k])))
    means = {k: float(np.mean(vals[k])) for k in keys}
    means['qmc_se'] = {k: float(np.std(vals[k], ddof=1)/np.sqrt(n_reps)) if n_reps > 1 else 0.0 for k in keys}
    if all(k in vals for k in ['Va','Vc','Ve','Vf','Vk','Vl','Vn']):
        n3_r = [sum(vals[k][r] for k in ['Va','Vc','Ve','Vf','Vk','Vl','Vn']) for r in range(n_reps)]
        means['N3LO_tot'] = float(np.mean(n3_r))
        means['N3LO_qmc_err'] = float(np.std(n3_r, ddof=1)/np.sqrt(n_reps)) if n_reps > 1 else 0.0
    means['N4LO_tot'] = 0.0
    if all(k in vals for k in ['V_cicj','V_cDci','V_cD2']):
        n5_r = [sum(vals[k][r] for k in ['V_cicj','V_cDci','V_cD2']) for r in range(n_reps)]
        means['N5LO_tree_tot'] = float(np.mean(n5_r))
        means['N5LO_tree_qmc_err'] = float(np.std(n5_r, ddof=1)/np.sqrt(n_reps)) if n_reps > 1 else 0.0
    return means

def compute_n5_basis_fast(kF, mode='SNM', reg_type='none', Lambda=None, n_exp=2, gA=GA, fpi=FPI, mpi=MPI, Lam_chi=LAM_CHI, n_reps=4):
    """
    Directly accumulate all 10 bilinear LEC monomials (c1^2, c1c3, c3^2, c1c4, c3c4, c4^2,
    cDc1, cDc3, cDc4, cD^2) in a single pass over permutations (c_i in GeV^-1, c_D dimensionless).
    """
    g_deg = 2.0 if mode == 'PNM' else 4.0
    vol = (1.0 / g_deg) * (kF**3 / (6.0 * np.pi**2))**3
    iso = ISO4[mode]
    bkeys = ['c1_2','c1c3','c3_2','c1c4','c3c4','c4_2','cDc1','cDc3','cDc4','cD_2']
    reps = {k: [] for k in bkeys}
    s_ci = 1e-3  # 1 GeV^-1 = 1e-3 MeV^-1
    D1 = 1.0 / (fpi**2 * Lam_chi)

    for u0, u1, u2, u3 in _U4_REPS[:n_reps]:
        p0, p1, p2, p3 = kF*u0, kF*u1, kF*u2, kF*u3
        ps = [p0, p1, p2, p3]; N = p0.shape[0]
        if reg_type == 'nonlocal' and Lambda is not None:
            pbar = 0.25*(p0+p1+p2+p3)
            Pjac2 = 0.5*sum(np.sum((p-pbar)**2, axis=-1) for p in ps)
            f_nl = np.exp(-2.0*(Pjac2/Lambda**2)**n_exp)
        else:
            f_nl = 1.0
        acc = {k: np.zeros(N, dtype=float) for k in bkeys}
        for pidx, p in enumerate(ALL_PERMS4):
            if pidx == 0: continue
            sgn = PSIGN4[pidx]; cycs = PCYCLES4[pidx]
            q0 = ps[p[0]]-p0; q1 = ps[p[1]]-p1; q2 = ps[p[2]]-p2; q3 = ps[p[3]]-p3
            q01 = q0 + q1
            q0_2 = np.sum(q0*q0, axis=-1); q3_2 = np.sum(q3*q3, axis=-1); q01_2 = np.sum(q01*q01, axis=-1)
            w0_2 = q0_2 + mpi**2; w3_2 = q3_2 + mpi**2; w01_2 = q01_2 + mpi**2
            if reg_type == 'local' and Lambda is not None:
                r0 = np.exp(-(q0_2/Lambda**2)**n_exp); r3 = np.exp(-(q3_2/Lambda**2)**n_exp); r01 = np.exp(-(q01_2/Lambda**2)**n_exp)
            else:
                r0 = r3 = r01 = 1.0
            q0_d_q01 = np.sum(q0*q01, axis=-1); q01_d_q3 = np.sum(q01*q3, axis=-1)
            q0_x_q01 = np.cross(q0, q01); q01_x_q3 = np.cross(q01, q3)

            # V^(c_i c_j) 6 monomials
            if p[0] != 0 and p[3] != 3:
                pf = (0.5*sgn) * (gA**2/(4*fpi**6)) * (r0*r01*r3)/(w0_2*w01_2*w3_2) * (s_ci**2)
                if abs(iso['t0t3'][pidx]) > 1e-14:
                    tr03 = iso['t0t3'][pidx] * _spin_tr_prod(cycs, q0, None, None, q3)
                    acc['c1_2'] += (pf * tr03 * (16*mpi**4)).real
                    acc['c1c3'] += (pf * tr03 * (8*mpi**2*(q0_d_q01 - q01_d_q3))).real
                    acc['c3_2'] += (pf * tr03 * (-4*q0_d_q01*q01_d_q3)).real
                if abs(iso['t03x_t1'][pidx]) > 1e-14:
                    tr1 = iso['t03x_t1'][pidx] * _spin_tr_prod(cycs, q0, q0_x_q01, None, q3)
                    acc['c1c4'] += (pf * tr1 * (4*mpi**2)).real
                    acc['c3c4'] += (pf * tr1 * (-2*q01_d_q3)).real
                if abs(iso['t03x_t2'][pidx]) > 1e-14:
                    tr2 = iso['t03x_t2'][pidx] * _spin_tr_prod(cycs, q0, None, q01_x_q3, q3)
                    acc['c1c4'] += (pf * tr2 * (-4*mpi**2)).real
                    acc['c3c4'] += (pf * tr2 * (-2*q0_d_q01)).real
                if abs(iso['t01x_t23x'][pidx]) > 1e-14:
                    tr12 = iso['t01x_t23x'][pidx] * _spin_tr_prod(cycs, q0, q0_x_q01, q01_x_q3, q3)
                    acc['c4_2'] += (pf * tr12 * (-1.0)).real

            # V^(c_D c_i) 3 monomials
            if p[3] != 3:
                pf = (0.5*sgn) * (-(gA*D1/(8*fpi**4))) * (r01*r3)/(w01_2*w3_2) * s_ci
                trA = 0.0
                if abs(iso['t0t3'][pidx]) > 1e-14: trA = trA + iso['t0t3'][pidx] * _spin_tr_prod(cycs, q01, None, None, q3)
                if abs(iso['t1t3'][pidx]) > 1e-14: trA = trA + iso['t1t3'][pidx] * _spin_tr_prod(cycs, None, q01, None, q3)
                if not (np.isscalar(trA) and trA == 0.0):
                    acc['cDc1'] += (pf * trA * (4*mpi**2)).real
                    acc['cDc3'] += (pf * trA * (-2*q01_d_q3)).real
                trB = 0.0
                if abs(iso['t03x_t2'][pidx]) > 1e-14: trB = trB + iso['t03x_t2'][pidx] * _spin_tr_prod(cycs, q01, None, q01_x_q3, q3)
                if abs(iso['t13x_t2'][pidx]) > 1e-14: trB = trB + iso['t13x_t2'][pidx] * _spin_tr_prod(cycs, None, q01, q01_x_q3, q3)
                if not (np.isscalar(trB) and trB == 0.0):
                    acc['cDc4'] += (pf * trB * (-1.0)).real

            # V^(c_D^2) 1 monomial
            if p[0] != 0 or p[1] != 1:
                pf = (sgn/8.0) * (-(D1**2/(16*fpi**2))) * r01 / w01_2
                trD = 0.0
                if abs(iso['t0t2'][pidx]) > 1e-14: trD = trD + iso['t0t2'][pidx] * _spin_tr_prod(cycs, q01, None, q01, None)
                if abs(iso['t0t3'][pidx]) > 1e-14: trD = trD + iso['t0t3'][pidx] * _spin_tr_prod(cycs, q01, None, None, q01)
                if abs(iso['t1t2'][pidx]) > 1e-14: trD = trD + iso['t1t2'][pidx] * _spin_tr_prod(cycs, None, q01, q01, None)
                if abs(iso['t1t3'][pidx]) > 1e-14: trD = trD + iso['t1t3'][pidx] * _spin_tr_prod(cycs, None, q01, None, q01)
                if not (np.isscalar(trD) and trD == 0.0):
                    acc['cD_2'] += (pf * trD).real

        for k in bkeys:
            reps[k].append(vol * float(np.mean(acc[k] * f_nl)))
    return {k: float(np.mean(reps[k])) for k in bkeys}, {k: float(np.std(reps[k], ddof=1)/np.sqrt(n_reps)) for k in bkeys}

def eval_basis(b, c1, c3, c4, cD=0.0):
    e_cc = b['c1_2']*c1**2 + b['c1c3']*c1*c3 + b['c3_2']*c3**2 + b['c1c4']*c1*c4 + b['c3c4']*c3*c4 + b['c4_2']*c4**2
    e_dc = cD*(b['cDc1']*c1 + b['cDc3']*c3 + b['cDc4']*c4)
    e_dd = (cD**2)*b['cD_2']
    return e_cc, e_dc, e_dd, e_cc + e_dc + e_dd

def eval_basis_bilinear(b, a, d):
    """Exact symmetric bilinear form B(a, d) on (c1, c3, c4) with B(c, c) == eval_basis(b, *c)[0]."""
    return (b['c1_2']*a[0]*d[0]
            + 0.5*b['c1c3']*(a[0]*d[1] + a[1]*d[0])
            + b['c3_2']*a[1]*d[1]
            + 0.5*b['c1c4']*(a[0]*d[2] + a[2]*d[0])
            + 0.5*b['c3c4']*(a[1]*d[2] + a[2]*d[1])
            + b['c4_2']*a[2]*d[2])

# ===========================================================================
# MODULE C: EXACT KAISER (2012, 1209.4556) & KAISER-MILKUS (2016, 1508.07323)
# ===========================================================================
def _kaiser_GSHS(x, u):
    L = np.log((1.0 + (u + x)**2) / (1.0 + (u - x)**2))
    at = np.arctan(u + x) + np.arctan(u - x)
    GS = (4*u*x/3.0)*(2*u**2 - 3.0) + 4*x*at + (x**2 - u**2 - 1.0)*L
    GT = ((u*x/6.0)*(8*u**2 + 3*x**2) - (u/(2*x))*(1 + u**2)**2
          + 0.125*((1 + u**2)**3/x**2 - x**4 + (1 - 3*u**2)*(1 + u**2 - x**2))*L)
    HS = 2.5*GS + 2*u*x*(1 - 2*u**2) + 0.5*(u**2 - x**2 - 1.0)*L
    HT = (GT + 0.5*u*x - (1.5*u/x)*(1 + u**2)
          + 0.125*((3.0/x**2)*(1 + u**2)**2 + 2 - 2*u**2 - x**2)*L)
    return GS, GT, HS, HT

def eval_kaiser_2012(rho, mode='SNM', gA=GA_KAISER, fpi=FPI_KAISER, mpi=MPI_KAISER, Delta=DELTA_KAISER):
    """Exact implementation of Kaiser (2012) arXiv:1209.4556 Eqs. (1)-(28)."""
    g_deg = 4.0 if mode == 'SNM' else 2.0
    kF = HC * (6.0 * np.pi**2 * rho / g_deg)**(1.0/3.0)
    u = kF / mpi
    x48, w48 = leggauss(48)
    xs = 0.5 * u * (x48 + 1.0); ws = 0.5 * u * w48

    # Sec. 2: LO 4pi + NN3pi (Eqs. 1-4)
    br = u**2 - 0.5 - 2*u*np.arctan(2*u) + (1.0 + 1.0/(8*u**2))*np.log(1 + 4*u**2)
    E_s2_2r = ((9.0 if mode=='SNM' else -1.5) * gA**4 * mpi**7 * u / (4*np.pi*fpi)**6) * br**2
    e1r_reps = []
    vol4 = (kF**3 / (6.0*np.pi**2))**4; rho_m = g_deg * kF**3 / (6.0*np.pi**2)
    for u0, u1, u2, u3 in _U4_REPS:
        p1, p2, p3, p4 = kF*u0, kF*u1, kF*u2, kF*u3
        q1 = p1 - p4; q2 = p2 - p1; q3 = p3 - p2; q4 = -(q1 + q2 + q3)
        q1_2 = np.sum(q1*q1, axis=-1); q2_2 = np.sum(q2*q2, axis=-1)
        q3_2 = np.sum(q3*q3, axis=-1); q4_2 = np.sum(q4*q4, axis=-1)
        q1q2 = np.sum(q1*q2, axis=-1); q1q3 = np.sum(q1*q3, axis=-1); q2q3 = np.sum(q2*q3, axis=-1)
        den = (mpi**2 + q1_2)*(mpi**2 + q2_2)*(mpi**2 + q3_2)*(mpi**2 + q4_2)
        if mode == 'SNM':
            stp = np.sum(q1 * np.cross(q2, q3), axis=-1)
            num = (-8.0*stp**2 + mpi**2*(-4*q1_2*q3_2 - 4*q1_2*(q2_2 + q1q3)
                   + 2*q1_2*(2*q1q2 - 5*q2q3) + 8*q1q2**2 + q1q3*(8*q1q2 + 3*q2_2) - 6*q1q2*q2q3))
            e1r_reps.append((3*gA**4 / (16*fpi**6 * rho_m)) * vol4 * float(np.mean(num / den)))
        else:
            num = q2_2*q1q3 - 2*q2q3*(q1_2 + q1q2)
            e1r_reps.append((gA**4 * mpi**2 / (32*fpi**6 * rho_m)) * vol4 * float(np.mean(num / den)))
    E_s2_1r = float(np.mean(e1r_reps))

    # Sec. 3: Single Delta on two nucleons (Eqs. 6-23)
    pref3 = gA**6 * mpi**9 / ((2*np.pi*fpi)**6 * Delta**2)
    pref4 = gA**6 * mpi**9 / ((4*np.pi*fpi)**6 * Delta**2)
    if mode == 'SNM':
        E_s3_3r = pref3 * u**3 * ((16/9)*u**6 - 12*u**4 + (20/3)*u**2 + (70/3)*u**3*np.arctan(2*u) - (12*u**2 + 5/3)*np.log(1+4*u**2))
    else:
        E_s3_3r = pref3 * u**3 * ((4/27)*u**6 - u**4 + (5/9)*u**2 + (35/18)*u**3*np.arctan(2*u) - (u**2 + 5/36)*np.log(1+4*u**2))

    GS, GT, HS, HT = _kaiser_GSHS(xs, u)
    if mode == 'SNM':
        E_s3_2ra = -0.25 * pref3 * float(np.sum(ws * (2*GS*HS + GT*HT)))
    else:
        E_s3_2ra = -(1.0/24.0) * pref3 * float(np.sum(ws * (GS*HS + 2*GT*HT)))

    X, Y = xs[:, None], xs[None, :]; WXY = ws[:, None] * ws[None, :]
    Lxy = np.log((1 + 4*(X+Y)**2) / (1 + 4*(X-Y)**2))
    base_fac = (X**3 * (u**2 - Y**2) / (1 + 4*X**2)**2) * (u - X)**2 * (2*u + X)
    if mode == 'SNM':
        br2b = (7*X*Y*(1+4*Y**2)**2
                + 16*X**3*(10*Y - (136/3)*Y**3 - 7*X**2*Y - 5*np.arctan(2*X+2*Y) + 5*np.arctan(2*X-2*Y))
                + (1/16)*(4*X**2 - 4*Y**2 - 1)*(7*(1+4*Y**2)**2 + 8*X**2*(14*X**2 - 28*Y**2 - 13))*Lxy)
        E_s3_2rb = (pref3 / u**3) * float(np.sum(WXY * base_fac * br2b))
        E_s3_1rU = (pref4 / (8*u**3)) * float(np.sum(ws * (8*GS**3 + 9*GS*GT**2 + GT**3) / xs))
    else:
        br2b = (4*X*Y*(1+4*Y**2)**2
                + 32*X**3*(2*Y - (32/3)*Y**3 - 2*X**2*Y - np.arctan(2*X+2*Y) + np.arctan(2*X-2*Y))
                + 0.25*(4*X**2 - 4*Y**2 - 1)**3 * Lxy)
        E_s3_2rb = (pref3 / (3.0 * u**3)) * float(np.sum(WXY * base_fac * br2b))
        E_s3_1rU = (pref4 / (12*u**3)) * float(np.sum(ws * (GS**3 + 6*GS*GT**2 + 2*GT**3) / xs))

    GSx, GTx = GS[:, None], GT[:, None]; GSy, GTy = GS[None, :], GT[None, :]
    L19 = np.log((1 + (X+Y)**2) / (1 + (X-Y)**2))
    if mode == 'SNM':
        int_zz = (2*GSx*GSy*(4*X*Y - L19)
                  + GSx*GTy*(5*X*Y - (3*X/Y)*(1+X**2) + 0.25*L19*((3/Y**2)*(1+X**2)**2 - 2 - 6*X**2 + 3*Y**2))
                  + GTx*GTy*(X*Y/8 + (3/(8*Y))*(1.5/X + 2*X - X**3)
                             + (L19/32)*((3/Y**2)*(X**4 - X**2 - 5 - 1.5/X**2) - 1 - 3*X**2)))
        E_s3_1rZ = (pref4 / u**3) * float(np.sum(WXY * int_zz))
    else:
        int_zz = (GSx*GSy*(4*X*Y - L19)
                  + GSx*GTy*(10*X*Y - (6*X/Y)*(1+X**2) + 0.5*L19*((3/Y**2)*(1+X**2)**2 - 2 - 6*X**2 + 3*Y**2))
                  + GTx*GTy*(X*Y + (3/Y)*(1.5/X + 2*X - X**3)
                             + (L19/4)*((3/Y**2)*(X**4 - X**2 - 5 - 1.5/X**2) - 1 - 3*X**2)))
        E_s3_1rZ = (pref4 / (6*u**3)) * float(np.sum(WXY * int_zz))

    cr_reps = []; vol3 = (kF**3 / (6.0*np.pi**2))**3
    for u0, u1, u2 in _U3_REPS:
        p1c, p2c, p3c = kF*u0, kF*u1, kF*u2
        q1c = p1c - p3c; q2c = p2c - p3c; eta = (p1c + p2c - p3c) / mpi
        enorm = np.linalg.norm(eta, axis=-1)
        GSe, GTe, _, _ = _kaiser_GSHS(enorm, u)
        q1c_2 = np.sum(q1c*q1c, axis=-1); q2c_2 = np.sum(q2c*q2c, axis=-1)
        q1q2c = np.sum(q1c*q2c, axis=-1); eq1 = np.sum(eta*q1c, axis=-1); eq2 = np.sum(eta*q2c, axis=-1)
        if mode == 'SNM':
            int_cr = (q1c_2 / ((mpi**2 + q1c_2)*(mpi**2 + q2c_2)*enorm)
                      * (q2c_2*(GSe - GTe) + (3.0/enorm**2)*(eq2**2)*GTe))
            cr_reps.append((3*gA**6 / (32*fpi**6 * Delta**2 * u**3)) * vol3 * float(np.mean(int_cr)))
        else:
            int_cr = (q1q2c / ((mpi**2 + q1c_2)*(mpi**2 + q2c_2)*enorm)
                      * (q1q2c*(GSe - GTe) + (3.0/enorm**2)*eq1*eq2*GTe))
            cr_reps.append((gA**6 / (32*fpi**6 * Delta**2 * u**3)) * vol3 * float(np.mean(int_cr)))
    E_s3_1rC = float(np.mean(cr_reps))

    # Sec. 4: Double Delta on one nucleon (Eqs. 25-28)
    fA = (4/3)*u**4 - 6*u**2 + 2 + 10*u*np.arctan(2*u) - (4.5 + 0.5/u**2)*np.log(1+4*u**2)
    fB = 12*u**2 - 2 - (16/3)*u**4 - 16*u*np.arctan(2*u) + (6 + 0.5/u**2)*np.log(1+4*u**2)
    E_s4_2r = ((5/3) if mode=='SNM' else (1/18)) * pref4 * u * fA * fB
    if mode == 'SNM':
        int_s4 = (1.25*GSx*GSy*(4*X*Y - L19)
                  + 0.625*GSx*GTy*((3*X/Y)*(1+X**2) - 5*X*Y + 0.25*L19*(2 + 6*X**2 - 3*Y**2 - (3/Y**2)*(1+X**2)**2))
                  + 0.375*GTx*GTy*(X*Y - (3*X/Y)*(1+X**2) + 0.25*L19*((3/Y**2)*(1+X**2)**2 + 2 - 3*X**2)))
        E_s4_1r = (3*pref4 / u**3) * float(np.sum(WXY * int_s4))
    else:
        int_s4 = (GSx*GSy*(4*X*Y - L19)
                  + GSx*GTy*(10*X*Y - (6*X/Y)*(1+X**2) + L19*((1.5/Y**2)*(1+X**2)**2 - 1 - 3*X**2 + 1.5*Y**2))
                  + 0.2*GTx*GTy*(2*X*Y - (6*X/Y)*(1+X**2) + L19*(1 - 1.5*X**2 + (1.5/Y**2)*(1+X**2)**2)))
        E_s4_1r = (pref4 / (24*u**3)) * float(np.sum(WXY * int_s4))

    s2 = E_s2_2r + E_s2_1r
    s3 = E_s3_3r + E_s3_2ra + E_s3_2rb + E_s3_1rU + E_s3_1rZ + E_s3_1rC
    s4 = E_s4_2r + E_s4_1r
    return dict(s2_2r=E_s2_2r, s2_1r=E_s2_1r, s2=s2,
                s3_3r=E_s3_3r, s3_2r=E_s3_2ra+E_s3_2rb, s3_1r=E_s3_1rU+E_s3_1rZ+E_s3_1rC, s3=s3,
                s4_2r=E_s4_2r, s4_1r=E_s4_1r, s4=s4, tot=s2+s3+s4)

def eval_kaiser_milkus_ct(kF, CT, gA=GA, fpi=FPI, mpi=MPI):
    """Exact SNM formulas from Kaiser & Milkus (2016, 1508.07323) Eqs. (3), (5), (7)+(8)."""
    u = kF / mpi
    E_Vn = (CT**2 * gA**2 * mpi**7 / (140 * np.pi**6 * fpi**2)) * (
        u/160 - 31*u**3/48 + 229*u**5/20 - 179*u**7/10
        + (3/16 + 343*u**2/40 + 20*u**4 - 142*u**6/3)*np.arctan(2*u)
        + (176*u**6/3 - 10*u**4 - 343*u**2/80 - 3/32)*np.arctan(4*u)
        + (28*u**5 - 32*u**7/5 + 35*u**3/8 - 7*u/8 - 5/(128*u) - 1/(3840*u**3))*np.log(1+4*u**2)
        + (32*u**7/5 - 28*u**5 - 35*u**3/8 + 7*u/32 + 5/(512*u) + 1/(15360*u**3))*np.log(1+16*u**2)
    )
    x, w = leggauss(48); xs = 0.5*u*(x+1); ws = 0.5*u*w
    X, Y = xs[:,None], xs[None,:]; WXY = ws[:,None]*ws[None,:]
    Lxy = np.log((1+4*(X+Y)**2)/(1+4*(X-Y)**2))
    base = (X*(u**2-Y**2)/(1+4*X**2))*(u-X)**2*(2*u+X)
    E_Vl = (3*CT*gA**2*mpi**7/((2*np.pi)**6*fpi**4*u**3)) * float(np.sum(WXY * base * (
        -4*X*Y*(1+4*X**2+4*Y**2) + 0.25*(1+4*(X+Y)**2)*(1+4*(X-Y)**2)*Lxy)))
    at_k = np.arctan(2*X+2*Y) - np.arctan(2*X-2*Y)
    int_k1 = X*Y*(1-12*X**2+4*Y**2) + 8*X**3*at_k + (3*X**4 - 0.5*(3*X**2+Y**2) - 2*X**2*Y**2 - Y**4 - 1/16)*Lxy
    int_k2 = 2*X*Y*(1+4*X**2+4*Y**2) - 8*X**3*at_k + (X**2 - 2*X**4 + 4*X**2*Y**2 - Y**2 - 2*Y**4 - 1/8)*Lxy
    E_Vk = (3*CT*gA**4*mpi**7/(16*np.pi**6*fpi**4*u**3)) * float(np.sum(WXY * base * (int_k1 + int_k2)))
    return dict(Vk=E_Vk, Vl=E_Vl, Vn=E_Vn)

# ===========================================================================
# STAGE 1: CHIRAL LAGRANGIAN & ALPHA-INVARIANCE OF V_4pi + V_3piN = V^e + V^f
# ===========================================================================
def stage1_chiral_alpha():
    print("\n" + "="*88)
    print("STAGE 1: CHIRAL SU(2) LAGRANGIAN & EXACT ALPHA-INVARIANCE (V_4pi + V_3piN = V^e + V^f)")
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

    # Verify exact Epelbaum (2006) alpha=0 V^e (3piN) + V^f (4pi) decomposition!
    Ve_ep = sum((GA**4/(64*FPI**6)) * (np.dot(ss[j],qs[j])*np.dot(ss[k],qs[k])*np.dot(ss[l],qs[l])/(ws2[j]*ws2[k]*ws2[l]))
                * np.dot(ts[i],ts[j])*np.dot(ts[k],ts[l]) * np.dot(ss[i], qs[k]+qs[l]) for i,j,k,l in ALL_PERMS4)
    Vf_ep = sum((GA**4/(128*FPI**6)) * (np.dot(qs[i]+qs[j], qs[i]+qs[j]) + MPI**2)
                * (np.prod([np.dot(ss[m],qs[m])/ws2[m] for m in range(4)]))
                * np.dot(ts[i],ts[j])*np.dot(ts[k],ts[l]) for i,j,k,l in ALL_PERMS4)
    err_ef = abs((Ve_ep + Vf_ep) - vals[0]) / abs(vals[0])
    print(f"  V_4pi(alpha) + V_3piN(alpha) spread across alpha in [-0.5, 1.7]: {spread:.3e} (rel {spread/abs(vals[0]):.2e})")
    print(f"  Exact Epelbaum (2006) V^e + V^f (alpha=0) match relative error:  {err_ef:.2e}")
    assert spread < 1e-12*abs(vals[0]) and err_ef < 1e-12
    print("  [PASS] Stage 1 verified to machine precision.")

# ===========================================================================
# STAGE 2: OKUBO UT BENCHMARKS, EXACT N4LO VANISHING THEOREM, HEAVY-DELTA & CANONICAL N3LO/N5LO
# ===========================================================================
def stage2_okubo_theorem():
    print("\n" + "="*88)
    print("STAGE 2: OKUBO UT BENCHMARKS, COMPLETE N4LO (nu=5) VANISHING, HEAVY-DELTA & 7-CLASS N3LO")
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
    #   (note: c5, H_WT^(1/mN) share pion structure of c134; Pi^2/(8mN) shares pion structure of c2Pi)
    VD0   = [('g',1,1,0,0),('WT',1,2,1,0),('v3',1,3,0,0),('v4',0,4,0,0),('CT',2,0,0,0)]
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
        nch = [list(combinations(range(4), v[1])) for v in vlist]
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
        # Run compute_okubo_multilinear even when I_pi == 0 (verifying pure eta-space trees yield 0 induced potential)!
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
    assert all('c4pi' not in [v[0] for v in t[0]] for t in n4_stat)
    for t in n4_stat + n4_rec:
        assert _run_okubo_tree(*t) == 0, f"N4LO topology did not vanish: {t}"
    n5_nz = [t for t in n5_stat if _run_okubo_tree(*t) > 0]
    assert len(n5_nz) == 3  # ONLY (c134,c134,g,g), (c134,cD,g), (cD,cD)
    print(f"  [PASS] EXHAUSTIVE graph+Okubo scan: ALL {len(n4_stat)} static + {len(n4_rec)} 1/m_N = {len(n4_stat)+len(n4_rec)} N4LO 4N trees vanish IDENTICALLY (incl. explicit I_pi=0 check; 4pi-NN impossible at A=4, L=0).")
    print(f"  [PASS] EXHAUSTIVE N5LO-tree static (sum Delta=2) scan: {len(n5_stat)} total graphs, ONLY {len(n5_nz)} non-zero (V^(c_i c_j), V^(c_D c_i), V^(c_D^2); all 3 c_2 graphs = 0).")

    # 2C. Independent non-perturbative heavy-Delta(1232) decoupling test (Delta m -> infinity)
    Dm1, Dm2 = 100.0, 200.0
    d_p0 = pion_op_matrix(4, {0:('pi',None)}); d_p1 = pion_op_matrix(4, {1:('pi',None)}); d_p2 = pion_op_matrix(4, {2:('pi',None)})
    d2a = pion_op_matrix(4, {0:('pi',None), 3:('pi',None)}); d2b = pion_op_matrix(4, {1:('pi',None), 3:('pi',None)})
    v_1D = []; v_1D_ct = []
    for Dm in (Dm1, Dm2):
        r_1D = compute_okubo_multilinear(4, [w1,w2,w3,Dm],
            [('g1',d_p0),('d2a',d2a),('d2b',d2b),('g3a',d_p1),('g3b',d_p2),('g4',d_p2)],
            all_commute_except(['g1','d2a','d2b','g3a','g3b','g4'], [('d2a','d2b'),('g3a','g3b')]))
        v_1D.append(max((abs(v)/(8*w1*w2*w3) for v in r_1D.values()), default=0.0))
        r_1D_wt = compute_okubo_multilinear(4, [w1,w2,w3,Dm],
            [('g1',d_p0),('d2a',d2a),('d2b',d2b),('WT3',wt_pion_matrix(4,1,2,w2,w3)),('g4',d_p2)],
            all_commute_except(['g1','d2a','d2b','WT3','g4'], [('d2a','d2b')]))
        assert len(r_1D_wt) == 0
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
    assert abs(v_2D / asymp_2D - 1.0) < 1e-6
    print(f"  [PASS] Heavy-Delta decoupling: 1-Delta+gA2 ~ Dm^(-{p_1D:.3f}), 1-Delta+CT ~ Dm^(-{p_1D_ct:.3f}), 1-Delta+WT = 0 [O(1/Dm)=0 EXACT!]; 2-Delta ratio = {v_2D/asymp_2D:.5f}.")

    # 2C'. Finite-Dm static Delta-full Okubo UT exactness (non-commuting transition operators d2a,d2b & d3a,d3b):
    #      Proves that for ANY finite Delta m > 0 (even Dm <= w1,w2,w3!), in the static limit (q0 = 0):
    #      - 2-Delta tree (N3LO, nu=4 in Delta-full SSE) equals -1/(Dm^2 w1^2 w2^2 w3^2) per {d2a,d2b}{d3a,d3b} ordering (zero w/Dm suppression!);
    #      - 1-Delta + 1-residual c_i cross tree (N4LO, nu=5 in Delta-full SSE) is NON-VANISHING and equals +1/(Dm w1^2 w2^2 w3^2) per {d2a,d2b} c3 ordering;
    #      - 1-Delta + c_D cross tree (N4LO, nu=5 in Delta-full SSE) is NON-VANISHING and equals -1/(Dm w1^2 w2^2) per c_D {d3a,d3b} ordering!
    c3_4 = pion_op_matrix(4, {1:('pi',None), 2:('pi',None)})
    p0_3c = pion_op_matrix(3, {0:('pi',None)}); p1_3c = pion_op_matrix(3, {1:('pi',None)})
    d3a_c = pion_op_matrix(3, {0:('pi',None), 2:('pi',None)}); d3b_c = pion_op_matrix(3, {1:('pi',None), 2:('pi',None)})
    max_df_err = 0.0
    for Dm_fin in (2.0, 5.0, 100.0):
        r_1Dc_nc = compute_okubo_multilinear(4, [w1,w2,w3,Dm_fin],
            [('g1',d_p0),('d2a',d2a),('d2b',d2b),('c3',c3_4),('g4',d_p2)],
            all_commute_except(['g1','d2a','d2b','c3','g4'], [('d2a','d2b')]))
        assert len(r_1Dc_nc) == 2
        tgt_1Dc = +1.0 / (Dm_fin * w1**2 * w2**2 * w3**2)
        for v in r_1Dc_nc.values():
            max_df_err = max(max_df_err, abs((v.real/(8*w1*w2*w3))/tgt_1Dc - 1.0))
        r_1Dcd_nc = compute_okubo_multilinear(3, [w1,w2,Dm_fin],
            [('cD',p0_3c),('d3a',d3a_c),('d3b',d3b_c),('g4',p1_3c)],
            all_commute_except(['cD','d3a','d3b','g4'], [('d3a','d3b')]))
        assert len(r_1Dcd_nc) == 2
        tgt_1Dcd = -1.0 / (Dm_fin * w1**2 * w2**2)
        for v in r_1Dcd_nc.values():
            max_df_err = max(max_df_err, abs((v.real/(4*w1*w2))/tgt_1Dcd - 1.0))
        r_2D_nc = compute_okubo_multilinear(5, [w1,w2,w3,Dm_fin,Dm_fin],
            [('g1',e_p0),('d2a',e2a),('d2b',e2b),('d3a',e3a),('d3b',e3b),('g4',e_p2)],
            all_commute_except(['g1','d2a','d2b','d3a','d3b','g4'], [('d2a','d2b'),('d3a','d3b')]))
        assert len(r_2D_nc) == 4
        tgt_2D = -1.0 / (Dm_fin**2 * w1**2 * w2**2 * w3**2)
        for v in r_2D_nc.values():
            max_df_err = max(max_df_err, abs((v.real/(8*w1*w2*w3))/tgt_2D - 1.0))
    assert max_df_err < 1e-13
    print(f"  [PASS] Finite-Dm static Delta-full Okubo exactness (Dm in {{2,5,100}}, non-commuting d2a/d2b, d3a/d3b): "
          f"2-Delta (N3LO), 1-Delta+c_res (N4LO, NON-ZERO!), & 1-Delta+c_D (N4LO, NON-ZERO!) match static resonance trees identically (max rel err {max_df_err:.2e}).")

    # 2D. Simultaneous verification of ALL 17 N3LO topologies (7 annihilated, WT*WT cancelled by H_WT^contact,
    #     7 canonical Epelbaum classes Va, Vc, Ve, Vf, Vk, Vl, AND Vn induced by [V_LO, S_C]!) + N5LO-tree factors
    p0 = pion_op_matrix(3, {0:('pi',None)}); p1 = pion_op_matrix(3, {1:('pi',None)}); p2 = pion_op_matrix(3, {2:('pi',None)})
    fC = lambda w: 1.0 / (2.0 * w**4)
    fWT = lambda wa, wb: -1j * (wb - wa) / (4.0 * wa**2 * wb**2 * (wa + wb))
    fA = lambda wa, wb: (wb - wa) * (4*(wa+wb)**2 - wa*wb) / (8.0 * wa**4 * wb**4 * (wa + wb))
    # 7 annihilated topologies:
    r_ct2a = compute_okubo_multilinear(1,[w1],[('C01',I2m),('C02',I2m),('g1',r0),('g3',r0)], all_commute_except(['C01','C02','g1','g3'],[('C01','C02'),('C01','g1')]))
    assert abs(r_ct2a[('C01','C02','g1','g3')].real/(2*w1) - fC(w1)) < 1e-15
    r_ct2b = compute_okubo_multilinear(1,[w1],[('C01',I2m),('C02',I2m),('g0',r0),('g3',r0)], all_commute_except(['C01','C02','g0','g3'],[('C01','C02'),('C01','g0'),('C02','g0')]))
    assert abs(r_ct2b[('C01','C02','g0','g3')].real/(2*w1) + fC(w1)) < 1e-15
    r_ctgg1 = compute_okubo_multilinear(2,[w1,w2],[('C01',I4m),('g0',q0),('g1',q1),('g2',q0),('g3',q1)], all_commute_except(['C01','g0','g1','g2','g3'],[('C01','g0'),('C01','g1')]))
    assert abs(r_ctgg1[('C01','g0','g1','g2','g3')].real/(4*w1*w2) + fC(w1)/w2**2 + fC(w2)/w1**2) < 1e-15
    r_ctgg2 = compute_okubo_multilinear(2,[w1,w2],[('C01',I4m),('g0a',q0),('g0b',q1),('g2',q0),('g3',q1)], all_commute_except(['C01','g0a','g0b','g2','g3'],[('C01','g0a'),('C01','g0b'),('g0a','g0b')]))
    assert abs(r_ctgg2[('C01','g0a','g0b','g2','g3')].real/(4*w1*w2) + fC(w1)/w2**2 + fA(w1,w2)) < 1e-15
    r_ctwt = compute_okubo_multilinear(2,[w1,w2],[('C01',I4m),('WT0',wt_pion_matrix(2,0,1,w1,w2)),('g2',q0),('g3',q1)], all_commute_except(['C01','WT0','g2','g3'],[('C01','WT0')]))
    assert abs(r_ctwt[('C01','WT0','g2','g3')]/(4*w1*w2) + fWT(w1,w2)) < 1e-15
    r_wtst = compute_okubo_multilinear(3,[w1,w2,w3],[('WT0',wt_pion_matrix(3,0,1,w1,w2)),('g0',p2),('g1',p0),('g2',p1),('g3',p2)], all_commute_except(['WT0','g0','g1','g2','g3'],[('WT0','g0')]))
    assert abs(r_wtst[('WT0','g0','g1','g2','g3')]/(8*w1*w2*w3) + fWT(w1,w2)/w3**2) < 1e-15
    r_6st = compute_okubo_multilinear(3,[w1,w2,w3],[('g0a',p0),('g0b',p1),('g0c',p2),('g1',p0),('g2',p1),('g3',p2)], all_commute_except(['g0a','g0b','g0c','g1','g2','g3'],[('g0a','g0b'),('g0a','g0c'),('g0b','g0c')]))
    c_6st = defaultdict(float)
    for cf, X, Y, Z in [(-fA(w1,w2)/w3**2,'g0c','g0a','g0b'), (-fA(w2,w3)/w1**2,'g0a','g0b','g0c'), (-fA(w3,w1)/w2**2,'g0b','g0c','g0a')]:
        for t, s in [((X,Y,Z),+1), ((X,Z,Y),-1), ((Y,Z,X),-1), ((Z,Y,X),+1)]: c_6st[t] += s*cf
    assert all(abs(r_6st[t + ('g1','g2','g3')].real/(8*w1*w2*w3) + c_6st[t]) < 1e-15 for t in c_6st)
    # Double-WT cancelled by H_WT^contact:
    r_wtwt = compute_okubo_multilinear(3,[w1,w2,w3],[('WT0',wt_pion_matrix(3,0,1,w1,w2)),('WT1',wt_pion_matrix(3,1,2,w2,w3)),('g2',p0),('g3',p2)], all_commute_except(['WT0','WT1','g2','g3'],[]))
    assert abs(list(r_wtwt.values())[0].real/(8*w1*w2*w3) - 1.0/(w1**2*w3**2)) < 1e-15
    # V^n topology (C01, C23, g1, g2): raw Okubo = 0, [C23, S_C(0,1->2)] + [C01, S_C(2,3->1)] = +2*fC(w1) = +1/w1^4!
    r_vn_raw = compute_okubo_multilinear(1,[w1],[('C01',I2m),('C23',I2m),('g1',r0),('g2',r0)], all_commute_except(['C01','C23','g1','g2'],[('C01','g1'),('C23','g2')]))
    assert len(r_vn_raw) == 0 and abs(2.0*fC(w1) - 1.0/w1**4) < 1e-15
    # Surviving canonical N3LO factors: Va, Vc, Vk, Vl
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
    print("  [PASS] ALL 17 N3LO topologies (7 annihilated, WT*WT cancelled, ALL 7 Epelbaum classes Va..Vn incl. Vn from [V_LO,S_C]) & N5LO-tree Okubo factors verified to 1e-15.")

# ===========================================================================
# STAGE 3: 256x256 MATRIX SYMMETRIES & 20/20 S_4 HF TRACE CROSS-CHECKS
# ===========================================================================
def stage3_matrix_and_trace_checks():
    print("\n" + "="*88)
    print("STAGE 3: 256x256 MATRIX SYMMETRIES (ALL 10 CLASSES) & 20/20 VECTORIZED S_4 TRACE CHECKS")
    print("="*88)
    rng = np.random.default_rng(12345)
    ps = [rng.normal(size=3)*140.0 for _ in range(4)]
    params = dict(gA=GA, fpi=FPI, mpi=MPI, CT=-0.45/HC**2, c1=-0.74e-3, c3=-3.61e-3, c4=+2.44e-3, D_lec=1e-7)

    def build_256_all(qs):
        ws2 = [np.dot(q,q)+MPI**2 for q in qs]
        gA, fpi, mpi, CT = params['gA'], params['fpi'], params['mpi'], params['CT']
        c1, c3, c4, D = params['c1'], params['c3'], params['c4'], params['D_lec']
        res = {k: np.zeros((256,256), complex) for k in ALL_4N_KEYS}
        for i,j,k,l in ALL_PERMS4:
            qij=qs[i]+qs[j]; wij2=np.dot(qij,qij)+mpi**2
            sil=s_dot_v_16(i,qs[i])@s_dot_v_16(l,qs[l]); a=np.dot(qs[i],qij); b=np.dot(qij,qs[l])
            sj=s_dot_v_16(j,np.cross(qs[i],qij)); sk=s_dot_v_16(k,np.cross(qij,qs[l]))
            sij = sum(s*qij[c]*(S16[i][aa]@S16[j][bb]) for aa,bb,c,s in EPS3)
            skl = sum(s*qij[c]*(S16[k][aa]@S16[l][bb]) for aa,bb,c,s in EPS3)
            sl=s_dot_v_16(l,qs[l])
            # Va
            pfa = 0.5*(gA**6/(16*fpi**6))/(ws2[i]*wij2**2*ws2[l])
            res['Va'] += pfa*(np.kron(sil*(a*b),tcross_dot_tcross_16(i,j,k,l)) + np.kron(sil@sj@sk,tdot_t_16(i,l))
                            + np.kron(sil@sk*a,tcross_dot_t_16(i,l,j)) + np.kron(sil@sj*b,tcross_dot_t_16(i,l,k)))
            # Vc
            pfc = -(gA**4/(32*fpi**6))/(ws2[i]*wij2*ws2[l])
            res['Vc'] += pfc*(np.kron(sil*b,tcross_dot_tcross_16(i,j,k,l)) + np.kron(sil@sk,tcross_dot_t_16(i,l,j)))
            # Ve (Epelbaum alpha=0 3piN)
            pfe = (gA**4/(64*fpi**6))/(ws2[j]*ws2[k]*ws2[l])
            res['Ve'] += pfe*np.kron(s_dot_v_16(i,qs[k]+qs[l])@s_dot_v_16(j,qs[j])@s_dot_v_16(k,qs[k])@sl,
                                     tdot_t_16(i,j)@tdot_t_16(k,l))
            # Vf (Epelbaum alpha=0 4pi)
            pff = (gA**4/(128*fpi**6))*(np.dot(qij,qij)+mpi**2)/np.prod(ws2)
            res['Vf'] += pff*np.kron(s_dot_v_16(i,qs[i])@s_dot_v_16(j,qs[j])@s_dot_v_16(k,qs[k])@sl,
                                     tdot_t_16(i,j)@tdot_t_16(k,l))
            # Vk
            pfk = (CT*gA**4/(4*fpi**4))/(wij2**2*ws2[l])
            res['Vk'] += pfk*(np.kron(sij@sl*b,tcross_dot_t_16(j,l,k)) + np.kron(sij@sk@sl,tdot_t_16(j,l)))
            # Vl
            pfl = (CT*gA**2/(8*fpi**4))/(wij2*ws2[l])
            res['Vl'] += pfl*np.kron(sij@sl, tcross_dot_t_16(j,l,k))
            # Vn (Epelbaum Class VII)
            pfn = (CT**2*gA**2/(2*fpi**2))/(wij2**2)
            res['Vn'] += pfn*np.kron(sij@skl, tdot_t_16(j,k))
            # V_cicj
            pfcc = 0.5*(gA**2/(4*fpi**6))/(ws2[i]*wij2*ws2[l])
            Aj=4*c1*mpi**2+2*c3*a; Ak=4*c1*mpi**2-2*c3*b; Bj=c4*sj; Bk=-c4*sk
            res['V_cicj'] += pfcc*(np.kron(sil*(Aj*Ak),tdot_t_16(i,l))+np.kron(sil@Bj*Ak,tcross_dot_t_16(i,l,j))
                                  +np.kron(sil@Bk*Aj,tcross_dot_t_16(i,l,k))+np.kron(sil@Bj@Bk,tcross_dot_tcross_16(i,j,k,l)))
            # V_cDci
            pfdc = -0.5*(gA*D/(8*fpi**4))/(wij2*ws2[l])
            res['V_cDci'] += pfdc*sum(np.kron(s_dot_v_16(m,qij)@sl*Ak,tdot_t_16(m,l))+np.kron(s_dot_v_16(m,qij)@sl@sk*(-c4),tcross_dot_t_16(m,l,k)) for m in (i,j))
            # V_cD2
            pfdd = -(1/8)*(D**2/(16*fpi**2))/wij2
            res['V_cD2'] += pfdd*sum(np.kron(s_dot_v_16(m,qij)@s_dot_v_16(n,qij), tdot_t_16(m,n)) for m in (i,j) for n in (k,l))
        return res

    # 3A. Symmetries across all 10 classes
    q_rand = [rng.normal(size=3)*140 for _ in range(3)]; q_rand.append(-sum(q_rand))
    Vp = build_256_all(q_rand); Vm = build_256_all([-q for q in q_rand])
    T_tot = [sum(tau_full(i,a) for i in range(4)) for a in range(3)]
    max_H = max_P = max_I = 0.0
    for k in Vp:
        nm = np.linalg.norm(Vp[k])
        max_H = max(max_H, np.linalg.norm(Vp[k].conj().T - Vm[k])/nm)
        max_P = max(max_P, np.linalg.norm(Vp[k] - Vm[k])/nm)
        max_I = max(max_I, max(np.linalg.norm(Vp[k]@T_tot[a] - T_tot[a]@Vp[k]) for a in range(3))/nm)
    print(f"  256x256 symmetries across all 10 classes: max Herm={max_H:.1e}, Parity={max_P:.1e}, IsoSU2={max_I:.1e}")
    assert max_H < 1e-13 and max_P < 1e-13 and max_I < 1e-13

    # 3A'. Direct Hamiltonian + Okubo UT (+ S_C for Vn) check across ALL 8 chain/contact classes!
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
    C23_r = params['CT']*np.kron(sdot_s_16(2,3), I16)
    Va_fp=Z256.copy(); Vc_fp=Z256.copy(); Vk_fp=Z256.copy(); Vl_fp=Z256.copy(); Vn_fp=Z256.copy()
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
        g1 = _v1pi(1, q01_r, b); cm01 = C01_r@g1 - g1@C01_r; g2a = _v1pi(2, -q01_r, b); cm23 = C23_r@g2a - g2a@C23_r
        cd01 = _vcd(0, 1, q01_r, b); cd23 = _vcd(2, 3, -q01_r, b)
        Vn_fp += (+1.0/(w01_r**2))*(cm01@cm23)
        Vdd_fp += (-1.0/w01_r)*(cd01@cd23)
        for c in range(3):
            g2b = _v1pi(2, -q_rand[3], c); cm2 = g2a@g2b - g2b@g2a; g3 = _v1pi(3, q_rand[3], c)
            Vk_fp += (+1.0/(w01_r**2*ws_r[3]))*(cm01@cm2@g3)
            Vl_fp += (-1j/(w01_r*ws_r[3]))*(cm01@_vwt(2,b,c)@g3)
            Vdc_fp += (+1.0/(w01_r*ws_r[3]))*(cd01@_vci(2,-q01_r,b,-q_rand[3],c)@g3)
    q0,q1,q2,q3 = q_rand; sil = s_dot_v_16(0,q0)@s_dot_v_16(3,q3); aa_=np.dot(q0,q01_r); bb_=np.dot(q01_r,q3)
    sj_=s_dot_v_16(1,np.cross(q0,q01_r)); sk_=s_dot_v_16(2,np.cross(q01_r,q3))
    sij_ = sum(s*q01_r[cc]*(S16[0][aa]@S16[1][bb]) for aa,bb,cc,s in EPS3)
    skl_ = sum(s*q01_r[cc]*(S16[2][aa]@S16[3][bb]) for aa,bb,cc,s in EPS3)
    Aj_=4*params['c1']*MPI**2+2*params['c3']*aa_; Ak_=4*params['c1']*MPI**2-2*params['c3']*bb_
    fp_checks = [
        ('Va', Va_fp, (GA**6/(16*FPI**6))/(ws_r[0]*w01_r**2*ws_r[3])*(np.kron(sil*(aa_*bb_),tcross_dot_tcross_16(0,1,2,3))+np.kron(sil@sj_@sk_,tdot_t_16(0,3))+np.kron(sil@sk_*aa_,tcross_dot_t_16(0,3,1))+np.kron(sil@sj_*bb_,tcross_dot_t_16(0,3,2)))),
        ('Vc', Vc_fp, -(GA**4/(32*FPI**6))/(ws_r[0]*w01_r*ws_r[3])*(np.kron(sil*bb_,tcross_dot_tcross_16(0,1,2,3))+np.kron(sil@sk_,tcross_dot_t_16(0,3,1)))),
        ('Vk', Vk_fp, (params['CT']*GA**4/(4*FPI**4))/(w01_r**2*ws_r[3])*(np.kron(sij_@s_dot_v_16(3,q3)*bb_,tcross_dot_t_16(1,3,2))+np.kron(sij_@sk_@s_dot_v_16(3,q3),tdot_t_16(1,3)))),
        ('Vl', Vl_fp, (params['CT']*GA**2/(8*FPI**4))/(w01_r*ws_r[3])*np.kron(sij_@s_dot_v_16(3,q3),tcross_dot_t_16(1,3,2))),
        ('Vn', 0.5*Vn_fp, (params['CT']**2*GA**2/(2*FPI**2))/(w01_r**2)*np.kron(sij_@skl_,tdot_t_16(1,2))),
        ('V_cicj', Vcc_fp, (GA**2/(4*FPI**6))/(ws_r[0]*w01_r*ws_r[3])*(np.kron(sil*(Aj_*Ak_),tdot_t_16(0,3))+np.kron(sil@(params['c4']*sj_)*Ak_,tcross_dot_t_16(0,3,1))+np.kron(sil@(-params['c4']*sk_)*Aj_,tcross_dot_t_16(0,3,2))+np.kron(sil@(params['c4']*sj_)@(-params['c4']*sk_),tcross_dot_tcross_16(0,1,2,3)))),
        ('V_cDci', Vdc_fp, -(GA*params['D_lec']/(8*FPI**4))/(w01_r*ws_r[3])*sum(np.kron(s_dot_v_16(m,q01_r)@s_dot_v_16(3,q3)*Ak_,tdot_t_16(m,3))+np.kron(s_dot_v_16(m,q01_r)@s_dot_v_16(3,q3)@sk_*(-params['c4']),tcross_dot_t_16(m,3,2)) for m in (0,1))),
        ('V_cD2', Vdd_fp, -(params['D_lec']**2/(16*FPI**2))/w01_r*sum(np.kron(s_dot_v_16(m,q01_r)@s_dot_v_16(n,q01_r),tdot_t_16(m,n)) for m in (0,1) for n in (2,3))),
    ]
    max_fp_err = max(np.linalg.norm(A - B)/np.linalg.norm(B) for _, A, B in fp_checks)
    print(f"  Direct Hamiltonian+Okubo vs compact 256x256 (all 8 classes incl. Vn): max rel err = {max_fp_err:.2e}")
    assert max_fp_err < 1e-13

    # 3B. Exact 20/20 vectorized vs direct 256x256 S_4 HF trace cross-check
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
            if mode == 'PNM' and k in ('Vc','Vk','Vl','Vn','V_cDci','V_cD2'):
                assert abs(vec_out[k]) < 1e-15 and abs(dir_out[k]) < 1e-15
    print(f"  20/20 vectorized vs direct 256x256 S_4 HF trace max rel error: {max_tr_err:.2e}")
    assert max_tr_err < 1e-12
    print("  [PASS] Stage 3 verified (exact Hermiticity, Parity, Isospin, PNM selection rules, 20/20 traces).")

# ===========================================================================
# STAGE 4: ANALYTICAL BENCHMARKS + KAISER (2012) + KAISER-MILKUS (2016) + TEWS/KRUGER (2013)
# ===========================================================================
def stage4_benchmarks():
    print("\n" + "="*88)
    print("STAGE 4: CHIRAL LIMIT, 1D 2-CYCLE, KAISER (2012), KAISER-MILKUS (2016) & TEWS/KRUGER (2013)")
    print("="*88)
    # 4A. Chiral-limit scaling (mpi -> 0): N3LO ~ kF^7, N5LO-tree ~ kF^9
    p_ch = dict(gA=GA, fpi=FPI, mpi=1e-6, CT=-0.45/HC**2, c1=-0.74e-3, c3=-3.61e-3, c4=+2.44e-3, D_lec=1.0/(FPI**2*LAM_CHI))
    r1 = compute_4n_hf(200.0, p_ch, 'SNM', 'none', None, n_reps=2)
    r2 = compute_4n_hf(300.0, p_ch, 'SNM', 'none', None, n_reps=2)
    exp_n3 = np.log(abs(r2['N3LO_tot']/r1['N3LO_tot'])) / np.log(1.5)
    exp_n5 = np.log(abs(r2['N5LO_tree_tot']/r1['N5LO_tree_tot'])) / np.log(1.5)
    print(f"  4A. Chiral-limit scaling (mpi->0, SNM): N3LO ~ kF^{exp_n3:.6f} (exact 7), N5LO-tree ~ kF^{exp_n5:.6f} (exact 9)")
    assert abs(exp_n3 - 7.0) < 1e-5 and abs(exp_n5 - 9.0) < 1e-5

    # 4B. Exact 1D analytic 2-cycle (03)(1)(2) of V^(c_i c_j) in PNM @ n0 & kappa_pi(n)
    kf_p = HC*(3*np.pi**2*N0)**(1/3); n_p = 2*kf_p**3/(6*np.pi**2)
    x48, w48 = leggauss(48); qv = kf_p*(x48+1); wqv = kf_p*w48; u = qv/(2*kf_p)
    ovlp = (4*np.pi/3)*kf_p**3*(1 - 1.5*u + 0.5*u**3)
    c1, c3 = -0.74e-3, -3.61e-3
    e_1d = (n_p / 4.0) * (GA**2 / FPI**6) * (1.0/(16*np.pi**5)) * float(np.sum(wqv * qv**4 * ovlp * (4*c1*MPI**2 + 2*c3*qv**2)**2 / (qv**2 + MPI**2)**3))
    e_qmc_reps = []
    for u0, u1, u2, u3 in _U4_REPS:
        q0 = kf_p*(u3 - u0); q2 = np.sum(q0*q0, axis=-1)
        e_qmc_reps.append(0.5*(kf_p**3/(6*np.pi**2))**3 * float(np.mean((GA**2/FPI**6)*q2*(4*c1*MPI**2+2*c3*q2)**2/(q2+MPI**2)**3)))
    e_qmc_03 = float(np.mean(e_qmc_reps)); rel_03 = abs(e_qmc_03 - e_1d)/abs(e_1d)
    kpi_rs2 = (2*abs(-3.61e-3)*(N0*HC**3))/FPI**2
    kpi_rs4 = (2*abs(-5.54e-3)*(N0*HC**3))/FPI**2
    kpi_baym = (GA_KAISER**2 / (FPI_KAISER**2 * DELTA_KAISER)) * (N0 * HC**3)
    print(f"  4B. 2-cycle (03)(1)(2) V^(c_i c_j) PNM@n0: exact 1D = {e_1d:+.6f} MeV, 9D QMC = {e_qmc_03:+.6f} MeV (rel err {rel_03:.2e})")
    print(f"      kappa_pi(n0) = 2|c3|n0/fpi^2: RS-N2LO={kpi_rs2:.3f}, RS-N4LO={kpi_rs4:.3f}, Delta-sat (Baym et al. (gA/fpi)^2 n0/Delta)={kpi_baym:.3f}")
    assert rel_03 < 1e-4

    # 4C. Exact Reconciliation with Kaiser (2012, arXiv:1209.4556) Eqs. (1)-(28)
    print("\n  4C. RECONCILIATION WITH KAISER (2012, arXiv:1209.4556; gA=1.3, mpi=135 MeV, Delta=293 MeV, unregulated):")
    c3_D = -GA_KAISER**2 / (2.0 * DELTA_KAISER); c4_D = +GA_KAISER**2 / (4.0 * DELTA_KAISER)
    p_K = dict(gA=GA_KAISER, fpi=FPI_KAISER, mpi=MPI_KAISER, CT=0.0, c1=0.0, c3=c3_D, c4=c4_D, D_lec=0.0)
    kaiser_res = {}
    for mode in ['SNM', 'PNM']:
        g = 4.0 if mode == 'SNM' else 2.0
        for nr, rho in [(1, 0.16), (2, 0.32)]:
            kF = HC*(6*np.pi**2*rho/g)**(1/3)
            K = eval_kaiser_2012(rho, mode)
            ours = compute_4n_hf(kF, p_K, mode, 'none', None, active=['Ve','Vf','V_cicj'], n_reps=4)
            rel_s3 = abs(ours['V_cicj'] - K['s3']) / abs(K['s3'])
            kaiser_res[(mode, nr)] = (K, ours)
            print(f"      {mode} @ {nr}n0: Kaiser Sec2={K['s2']:+.4f} (ours Ve+Vf={ours['Ve']+ours['Vf']:+.4f}) | "
                  f"Sec3[3r={K['s3_3r']:+.3f}, 2r={K['s3_2r']:+.3f}, 1r={K['s3_1r']:+.3f}]={K['s3']:+.4f} vs OUR V_cicj={ours['V_cicj']:+.4f}±{ours['qmc_se']['V_cicj']:.4f} (rel {rel_s3:.2e}) | "
                  f"Sec4={K['s4']:+.4f} | Fig13 tot={K['tot']:+.4f} MeV")
            assert rel_s3 < 0.005
    # Verify Kaiser's headline text numbers (2.35 & 23.3 SNM; 11.6 PNM at 2n0):
    assert abs(kaiser_res[('SNM',1)][0]['tot'] - 2.35) < 0.02
    assert abs(kaiser_res[('SNM',2)][0]['tot'] - 23.3) < 0.10
    assert abs(kaiser_res[('PNM',2)][0]['tot'] - 11.6) < 0.10

    # 4D. Exact Benchmark against Kaiser & Milkus (2016, 1508.07323) & Tews/Kruger (1206.0025, 1304.2212)
    print("\n  4D. N3LO 4N BENCHMARK (ALL 7 CLASSES) vs KAISER-MILKUS (2016) & TEWS/KRUGER (2013):")
    kF_s16 = HC*(1.5*np.pi**2*0.16)**(1/3); kF_s17 = HC*(1.5*np.pi**2*0.17)**(1/3); kF_p16 = HC*(3*np.pi**2*0.16)**(1/3)
    CT_egm = PUBLISHED_CT_FM2['EGM_450_500'] / HC**2
    km = eval_kaiser_milkus_ct(kF_s16, CT_egm)
    p_n3 = dict(gA=GA, fpi=FPI, mpi=MPI, CT=CT_egm, c1=0, c3=0, c4=0, D_lec=0)
    r_s16 = compute_4n_hf(kF_s16, p_n3, 'SNM', 'none', None, active=['Va','Vc','Ve','Vf','Vk','Vl','Vn'])
    p_n3_em = dict(gA=GA, fpi=FPI, mpi=MPI, CT=PUBLISHED_CT_FM2['EM_500']/HC**2, c1=0, c3=0, c4=0, D_lec=0)
    r_s16_em = compute_4n_hf(kF_s16, p_n3_em, 'SNM', 'none', None, active=['Va','Vc','Ve','Vf','Vk','Vl','Vn'])
    r_p16 = compute_4n_hf(kF_p16, p_n3, 'PNM', 'none', None, active=['Va','Vc','Ve','Vf','Vk','Vl','Vn'])
    print(f"      Kaiser-Milkus (SNM@0.16, CT=-0.45 fm^2): Vk={km['Vk']:+.5f} ({r_s16['Vk']:+.5f}), Vl={km['Vl']:+.5f} ({r_s16['Vl']:+.5f}), Vn={km['Vn']:+.5f} ({r_s16['Vn']:+.5f})")
    print(f"      SNM@0.16 (unreg): EGM_450_500 (CT=-0.45) tot={r_s16['N3LO_tot']:+.4f}±{r_s16['N3LO_qmc_err']:.4f} MeV | EM_500 (CT=+0.22) tot={r_s16_em['N3LO_tot']:+.4f}±{r_s16_em['N3LO_qmc_err']:.4f} MeV")
    assert abs(r_s16['Vn']/km['Vn'] - 1.0) < 0.002 and abs(r_s16['Vl']/km['Vl'] - 1.0) < 0.005 and abs(r_s16['Vk']/km['Vk'] - 1.0) < 0.005
    print(f"      PNM@0.16 (unreg): Va={r_p16['Va']:+.4f}, Ve={r_p16['Ve']:+.4f}, Vf={r_p16['Vf']:+.4f} (Ve+Vf={r_p16['Ve']+r_p16['Vf']:+.4f}), Total={r_p16['N3LO_tot']:+.4f}±{r_p16['N3LO_qmc_err']:.4f} MeV [Tews 1206.0025: -0.174±0.010]")
    for nm, ct_f in PUBLISHED_CT_FM2.items():
        p_t = dict(gA=GA, fpi=FPI, mpi=MPI, CT=ct_f/HC**2, c1=0, c3=0, c4=0, D_lec=0)
        r17 = compute_4n_hf(kF_s17, p_t, 'SNM', 'none', None, active=['Va','Vc','Ve','Vf','Vk','Vl','Vn'])
        r17_reg = compute_4n_hf(kF_s17, p_t, 'SNM', 'nonlocal', 2.25*HC, n_exp=4, active=['Va','Vc','Ve','Vf','Vk','Vl','Vn'])
        print(f"      SNM@0.17 ({nm:11s}, CT={ct_f:+.2f} fm^2): Unreg tot={r17['N3LO_tot']:+.4f} (Vn={r17['Vn']:+.4f}) | "
              f"NL(2.25 fm^-1,n=4) tot={r17_reg['N3LO_tot']:+.4f} [Va={r17_reg['Va']:+.3f} Vc={r17_reg['Vc']:+.3f} Ve={r17_reg['Ve']:+.3f} Vf={r17_reg['Vf']:+.3f} Vk={r17_reg['Vk']:+.3f} Vl={r17_reg['Vl']:+.3f} Vn={r17_reg['Vn']:+.3f}]")
    print("  [PASS] Stage 4 all analytical & primary-literature benchmarks verified.")
    return kaiser_res, r_p16, r_s16

# ===========================================================================
# STAGE 5: 10-MONOMIAL N5LO-TREE BASIS, PUBLISHED LEC SCAN & KAISER WATERFALL
# ===========================================================================
def _basis_worker(job):
    tag, rt, Lam, ne, mode, nr = job
    g = 2.0 if mode=='PNM' else 4.0
    kF = HC*(6*np.pi**2*nr*N0/g)**(1/3)
    return (tag, mode, nr), compute_n5_basis_fast(kF, mode, rt, Lam, ne, n_reps=4)

def stage5_n5lo_basis_and_waterfall(kaiser_res):
    print("\n" + "="*88)
    print("STAGE 5: 10-MONOMIAL N5LO-TREE BASIS, PUBLISHED LEC SCAN & KAISER (2012) WATERFALL")
    print("="*88)
    reg_specs = [
        ('Unreg',      'none',     None,     2),
        ('NL400_n2',   'nonlocal', 400.0,    2),
        ('NL450_n2',   'nonlocal', 450.0,    2),
        ('NL500_n2',   'nonlocal', 500.0,    2),
        ('NL550_n2',   'nonlocal', 550.0,    2),
        ('NL450_n3',   'nonlocal', 450.0,    3),
        ('NL500_n3',   'nonlocal', 500.0,    3),
        ('NL395_n4',   'nonlocal', 2.0*HC,   4),
        ('NL493_n4',   'nonlocal', 2.5*HC,   4),
        ('Loc400_n2',  'local',    400.0,    2),
        ('Loc450_n2',  'local',    450.0,    2),
        ('Loc500_n2',  'local',    500.0,    2),
        ('Loc550_n2',  'local',    550.0,    2),
    ]
    jobs = [(tag, rt, Lam, ne, mode, nr) for nr in (1, 2) for mode in ('PNM', 'SNM') for tag, rt, Lam, ne in reg_specs]
    n_workers = min(len(jobs), os.cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        basis = dict(ex.map(_basis_worker, jobs))

    # Verify fast basis accumulation matches direct eval_4n_classes_batch to < 1e-13!
    kF_chk = HC*(1.5*np.pi**2*N0)**(1/3)
    p_chk = dict(gA=GA, fpi=FPI, mpi=MPI, CT=0.0, c1=-0.74e-3, c3=-3.61e-3, c4=+2.44e-3, D_lec=2.25/(FPI**2*LAM_CHI))
    d_chk = compute_4n_hf(kF_chk, p_chk, 'SNM', 'nonlocal', 450.0, 2, active=['V_cicj','V_cDci','V_cD2'], n_reps=4)
    ecc, edc, edd, etot = eval_basis(basis[('NL450_n2','SNM',1)][0], -0.74, -3.61, +2.44, +2.25)
    assert abs(ecc - d_chk['V_cicj']) < 1e-12 and abs(edc - d_chk['V_cDci']) < 1e-12 and abs(edd - d_chk['V_cD2']) < 1e-12
    print("  [PASS] Fast 10-monomial basis matches direct eval_4n_classes_batch to < 1e-12.")

    print("\n  [TABLE A: 10-Monomial Quadratic Basis at n0=0.16 fm^-3 (MeV; c_i in GeV^-1, c_D dimensionless)]")
    for mode in ('PNM', 'SNM'):
        print(f"  -- {mode} @ n0 --")
        for tag in ('Unreg','NL400_n2','NL450_n2','NL500_n2','NL550_n2','NL450_n3','NL493_n4','Loc400_n2','Loc450_n2','Loc500_n2','Loc550_n2'):
            b = basis[(tag, mode, 1)][0]
            print(f"    {tag:9s}: c1^2={b['c1_2']:+.4f} c1c3={b['c1c3']:+.4f} c3^2={b['c3_2']:+.4f} | "
                  f"c1c4={b['c1c4']:+.4f} c3c4={b['c3c4']:+.4f} c4^2={b['c4_2']:+.4f} | "
                  f"cDc1={b['cDc1']:+.4f} cDc3={b['cDc3']:+.4f} cDc4={b['cDc4']:+.4f} cD^2={b['cD_2']:+.4f}")

    print("\n  [TABLE B: V^(c_i c_j) Across Published LEC Sets (c_D=0; MeV per baryon; Delta-full rows are RESIDUAL c_i ONLY)]")
    for mode in ('PNM', 'SNM'):
        print(f"  -- {mode} --")
        for nm in ['Kaiser_Dsat','RS_N2LO_Dless','EGM_N2N3LO','RS_N3LO_Dless','RS_N4LO_Dless','RS_N2LO_Dfull','RS_N3LO_Dfull','RS_N4LO_Dfull']:
            L = PUBLISHED_LECS[nm]
            vals1 = [eval_basis(basis[(t,mode,1)][0], L['c1'], L['c3'], L['c4'])[0] for t in ('Unreg','NL400_n2','NL450_n2','NL500_n2','NL550_n2','Loc450_n2','Loc500_n2')]
            vals2 = [eval_basis(basis[(t,mode,2)][0], L['c1'], L['c3'], L['c4'])[0] for t in ('Unreg','NL450_n2','NL500_n2','Loc450_n2')]
            tag_lbl = f"{nm}(res)" if nm.endswith('_Dfull') else nm
            print(f"    {tag_lbl:19s}: @n0 [Unr={vals1[0]:+6.2f}, NL400={vals1[1]:+5.2f}, NL450={vals1[2]:+5.2f}, NL500={vals1[3]:+5.2f}, NL550={vals1[4]:+5.2f}, L450={vals1[5]:+5.2f}, L500={vals1[6]:+5.2f}] | "
                  f"@2n0 [Unr={vals2[0]:+6.2f}, NL450={vals2[1]:+6.2f}, NL500={vals2[2]:+6.2f}, L450={vals2[3]:+6.2f}]")

    print("\n  [TABLE B2: EXACT DELTA-FULL BILINEAR DECOMPOSITION OF V^(c_i c_j) (c^(Delta) = c_Dless - c_Dfull)]")
    print("  Identity: B(c_res + c_Delta, c_res + c_Delta) = res [N5LO] + DD [N3LO] + cross [N4LO] == total [Delta-less N5LO]")
    c_Dsat = (0.0, -GA**2/(2*0.293), +GA**2/(4*0.293))
    for nm, dl, df in [('RS_N2LO','RS_N2LO_Dless','RS_N2LO_Dfull'),
                       ('RS_N3LO','RS_N3LO_Dless','RS_N3LO_Dfull'),
                       ('RS_N4LO','RS_N4LO_Dless','RS_N4LO_Dfull')]:
        Ld, Lf = PUBLISHED_LECS[dl], PUBLISHED_LECS[df]
        c_tot = (Ld['c1'], Ld['c3'], Ld['c4'])
        c_res = (Lf['c1'], Lf['c3'], Lf['c4'])
        c_del = (Ld['c1']-Lf['c1'], Ld['c3']-Lf['c3'], Ld['c4']-Lf['c4'])
        print(f"  -- {nm}: c_res={c_res}, c_Delta=({c_del[0]:+.2f}, {c_del[1]:+.2f}, {c_del[2]:+.2f}) GeV^-1 --")
        # Verify exact bilinear identity res + DD + cross == total across ALL 13 regulators, 2 modes, 2 densities:
        for nr_chk in (1, 2):
            for mode_chk in ('PNM', 'SNM'):
                for tag_chk, _, _, _ in reg_specs:
                    b_chk = basis[(tag_chk, mode_chk, nr_chk)][0]
                    assert abs((eval_basis_bilinear(b_chk, c_res, c_res) + eval_basis_bilinear(b_chk, c_del, c_del)
                                + 2.0*eval_basis_bilinear(b_chk, c_res, c_del)) - eval_basis_bilinear(b_chk, c_tot, c_tot)) < 1e-12
        for nr, dlab in [(1, 'n0'), (2, '2n0')]:
            reg_list = ('Unreg','NL400_n2','NL450_n2','NL500_n2','NL550_n2','Loc450_n2','Loc500_n2') if (nr==1 and nm=='RS_N2LO') else ('Unreg','NL450_n2','Loc450_n2')
            for mode in ('PNM', 'SNM'):
                for tag in reg_list:
                    b = basis[(tag, mode, nr)][0]
                    e_res = eval_basis_bilinear(b, c_res, c_res)
                    e_dd  = eval_basis_bilinear(b, c_del, c_del)
                    e_crs = 2.0 * eval_basis_bilinear(b, c_res, c_del)
                    e_tot = eval_basis_bilinear(b, c_tot, c_tot)
                    e_ds  = eval_basis_bilinear(b, c_Dsat, c_Dsat)
                    assert abs((e_res + e_dd + e_crs) - e_tot) < 1e-12
                    print(f"    {mode}@{dlab:3s} {tag:9s}: res={e_res:+6.3f} + DD={e_dd:+6.3f} + cross={e_crs:+6.3f} = {e_tot:+6.3f} MeV | D-sat(gA=1.29)={e_ds:+6.3f} MeV")
    # Static large-Nc Delta-sat (gA=1.29, Delta=293 MeV -> c3=-2.840, c4=+1.420) + RS residual at NL450 @ n0:
    print("  -- Static large-Nc Delta-sat (c1=0, c3=-2.840, c4=+1.420) + RS_Dfull residual at NL450 @ n0 --")
    for nm, df in [('RS_N2LO','RS_N2LO_Dfull'), ('RS_N4LO','RS_N4LO_Dfull')]:
        Lf = PUBLISHED_LECS[df]; c_res = (Lf['c1'], Lf['c3'], Lf['c4'])
        for mode in ('PNM', 'SNM'):
            b = basis[('NL450_n2', mode, 1)][0]
            e_res = eval_basis_bilinear(b, c_res, c_res)
            e_ds  = eval_basis_bilinear(b, c_Dsat, c_Dsat)
            e_crs = 2.0 * eval_basis_bilinear(b, c_res, c_Dsat)
            print(f"    {nm} {mode}@n0 NL450_n2: res={e_res:+6.3f} + DD(Dsat)={e_ds:+6.3f} + cross={e_crs:+6.3f} = {e_res+e_ds+e_crs:+6.3f} MeV (Dsat/res={e_ds/e_res:.2f}x)")

    print("\n  [TABLE C: c_D-Dependent N5LO-Tree Terms V^(c_D c_i) + V^(c_D^2) in SNM @ n0 (Published Drischler et al. c_D)]")
    for lec_nm, cd_nm, reg_t in [
        ('RS_N2LO_Dless', 'EMN450_N2LO', 'NL450_n2'),
        ('RS_N2LO_Dless', 'EMN500_N2LO', 'NL500_n2'),
        ('RS_N3LO_Dless', 'EMN450_N3LO', 'NL450_n2'),
        ('RS_N3LO_Dless', 'EMN500_N3LO', 'NL500_n2'),
    ]:
        L = PUBLISHED_LECS[lec_nm]; cD = PUBLISHED_CD[cd_nm]
        ecc, edc, edd, etot = eval_basis(basis[(reg_t,'SNM',1)][0], L['c1'], L['c3'], L['c4'], cD)
        ecc2, edc2, edd2, etot2 = eval_basis(basis[(reg_t,'SNM',2)][0], L['c1'], L['c3'], L['c4'], cD)
        print(f"    {lec_nm:13s} + {cd_nm:11s} (cD={cD:+.2f}, {reg_t}): @n0 cicj={ecc:+6.3f}, cDci={edc:+6.3f}, cD2={edd:+5.3f}, tot={etot:+6.3f} | "
              f"@2n0 cicj={ecc2:+6.2f}, cDci={edc2:+6.2f}, tot={etot2:+6.2f} MeV")

    print("\n  [TABLE D: STEP-BY-STEP WATERFALL FROM KAISER (2012) FIG. 13 TO DELTA-LESS N5LO-TREE @ n0]")
    for mode in ('SNM', 'PNM'):
        K1 = kaiser_res[(mode, 1)][0]
        # Step 1: Kaiser Fig 13 total
        # Step 2: Remove Sec 2 (Ve+Vf) & Sec 4 (1-nuc 2Delta) -> Kaiser Sec 3 (gA=1.3, mpi=135, Delta-sat)
        # Step 3: Switch to standard constants (gA=1.29, mpi=138.04) at same Delta-sat (c1=0, c3=-gA^2/2Delta, c4=+gA^2/4Delta)
        L_ds = PUBLISHED_LECS['Kaiser_Dsat']; L_rs2 = PUBLISHED_LECS['RS_N2LO_Dless']; L_rs4 = PUBLISHED_LECS['RS_N4LO_Dless']
        e_ds_std = eval_basis(basis[('Unreg',mode,1)][0], L_ds['c1'], L_ds['c3'], L_ds['c4'])[0]
        e_rs2_u  = eval_basis(basis[('Unreg',mode,1)][0], L_rs2['c1'], L_rs2['c3'], L_rs2['c4'])[0]
        e_rs2_nl = eval_basis(basis[('NL450_n2',mode,1)][0], L_rs2['c1'], L_rs2['c3'], L_rs2['c4'])[0]
        e_rs2_lc = eval_basis(basis[('Loc450_n2',mode,1)][0], L_rs2['c1'], L_rs2['c3'], L_rs2['c4'])[0]
        e_rs4_nl = eval_basis(basis[('NL450_n2',mode,1)][0], L_rs4['c1'], L_rs4['c3'], L_rs4['c4'])[0]
        print(f"    {mode} @ n0: Kaiser Fig13={K1['tot']:+.3f} -> (-Sec2 {K1['s2']:+.3f}, -Sec4 {K1['s4']:+.3f}) -> Kaiser Sec3={K1['s3']:+.3f} "
              f"-> (gA=1.29,mpi=138)={e_ds_std:+.3f} -> (RS-N2LO D-less unreg)={e_rs2_u:+.3f} "
              f"-> (NL450 n=2)={e_rs2_nl:+.3f} / (Loc450 n=2)={e_rs2_lc:+.3f} [RS-N4LO NL450={e_rs4_nl:+.3f}] MeV")
    return basis

# ===========================================================================
# STAGE 6: DENSITY PROFILES E_4N(n), P_4N(n) & PUBLISHED COMPLETE N3LO SCALE CONTEXT
# ===========================================================================
def _prof_worker(job):
    tag, rt, Lam, mode, n_ratios = job
    n_grid = n_ratios * N0
    CT_em = PUBLISHED_CT_FM2['EM_500'] / HC**2
    L2 = PUBLISHED_LECS['RS_N2LO_Dless']; L4 = PUBLISHED_LECS['RS_N4LO_Dless']
    p_rs2 = dict(gA=GA, fpi=FPI, mpi=MPI, CT=CT_em, c1=L2['c1']*1e-3, c3=L2['c3']*1e-3, c4=L2['c4']*1e-3, D_lec=0.0)
    p_rs4 = dict(gA=GA, fpi=FPI, mpi=MPI, CT=CT_em, c1=L4['c1']*1e-3, c3=L4['c3']*1e-3, c4=L4['c4']*1e-3, D_lec=0.0)
    g = 2.0 if mode=='PNM' else 4.0
    kFs = HC*(6*np.pi**2*n_grid/g)**(1/3)
    e3 = []; e5_rs2 = []; e5_rs4 = []
    for kf in kFs:
        r = compute_4n_hf(kf, p_rs2, mode, rt, Lam, 2, active=['Va','Vc','Ve','Vf','Vk','Vl','Vn','V_cicj'], n_reps=4)
        e3.append(r['N3LO_tot']); e5_rs2.append(r['V_cicj'])
        if tag in ('Unreg','NL450','Loc450'):
            r4 = compute_4n_hf(kf, p_rs4, mode, rt, Lam, 2, active=['V_cicj'], n_reps=4)
            e5_rs4.append(r4['V_cicj'])
    P3 = n_grid**2 * CubicSpline(n_grid, e3)(n_grid, 1)
    P5_2 = n_grid**2 * CubicSpline(n_grid, e5_rs2)(n_grid, 1)
    P5_4 = (n_grid**2 * CubicSpline(n_grid, e5_rs4)(n_grid, 1)) if e5_rs4 else None
    return (tag, mode), dict(kFs=kFs, E3=np.array(e3), P3=P3, E5_rs2=np.array(e5_rs2), P5_rs2=P5_2,
                             E5_rs4=np.array(e5_rs4) if e5_rs4 else None, P5_rs4=P5_4)

def stage6_density_profiles():
    print("\n" + "="*88)
    print("STAGE 6: 4N ENERGY & PRESSURE PROFILES (n/n0 in [0.25, 2.50]) & LITERATURE SCALE CONTEXT")
    print("="*88)
    n_ratios = np.array([0.25, 0.50, 0.75, 1.00, 1.25, 1.50, 1.75, 2.00, 2.50])
    tags = [('Unreg','none',None), ('NL400','nonlocal',400.0), ('NL450','nonlocal',450.0),
            ('NL500','nonlocal',500.0), ('NL550','nonlocal',550.0),
            ('Loc400','local',400.0), ('Loc450','local',450.0), ('Loc500','local',500.0), ('Loc550','local',550.0)]
    pjobs = [(tag, rt, Lam, mode, n_ratios) for tag, rt, Lam in tags for mode in ('PNM', 'SNM')]
    n_workers = min(len(pjobs), os.cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        prof = dict(ex.map(_prof_worker, pjobs))

    print("  [TABLE E: Density Profiles for NL450 (n=2) vs Loc450 (n=2) vs Unreg (RS-N2LO & RS-N4LO, c_D=0, CT=+0.22 fm^2)]")
    for mode in ('PNM', 'SNM'):
        print(f"  -- {mode} (E in MeV/baryon, P in MeV fm^-3; N4LO 4NF = 0.000 exact at all densities) --")
        pn = prof[('NL450', mode)]; pl = prof[('Loc450', mode)]; pu = prof[('Unreg', mode)]
        for i in [0, 1, 2, 3, 5, 7, 8]:
            print(f"    n={n_ratios[i]:4.2f}n0 (kF={pn['kFs'][i]:5.1f}): "
                  f"N3LO=[NL450:{pn['E3'][i]:+6.3f}, L450:{pl['E3'][i]:+6.3f}, Unr:{pu['E3'][i]:+6.3f}] | "
                  f"N5t(RS2)=[NL450:{pn['E5_rs2'][i]:+6.2f} (P={pn['P5_rs2'][i]:+5.2f}), L450:{pl['E5_rs2'][i]:+6.2f} (P={pl['P5_rs2'][i]:+5.2f}), Unr:{pu['E5_rs2'][i]:+6.2f}] | "
                  f"N5t(RS4 NL450)={pn['E5_rs4'][i]:+6.2f} (P={pn['P5_rs4'][i]:+5.2f})")

    print("\n  [TABLE F: Regulator Spread at n0 and 2n0 across Lambda in {400,450,500,550} MeV (RS-N2LO, c_D=0, CT=+0.22 fm^2)]")
    for mode in ('PNM', 'SNM'):
        for idx, lab in [(3, 'n0'), (7, '2n0')]:
            nl_n3 = [prof[(f'NL{L}', mode)]['E3'][idx] for L in (400,450,500,550)]
            lc_n3 = [prof[(f'Loc{L}', mode)]['E3'][idx] for L in (400,450,500,550)]
            nl_n5 = [prof[(f'NL{L}', mode)]['E5_rs2'][idx] for L in (400,450,500,550)]
            lc_n5 = [prof[(f'Loc{L}', mode)]['E5_rs2'][idx] for L in (400,450,500,550)]
            print(f"    {mode} @ {lab:3s}: N3LO NL=[{min(nl_n3):+.3f},{max(nl_n3):+.3f}], Loc=[{min(lc_n3):+.3f},{max(lc_n3):+.3f}] | "
                  f"N5t(RS2) NL=[{min(nl_n5):+.2f},{max(nl_n5):+.2f}], Loc=[{min(lc_n5):+.2f},{max(lc_n5):+.2f}] MeV")
    return prof

# ===========================================================================
# STAGE 7: STRICT NUMERICAL ASSERTIONS MATCHING SOLUTION.md
# ===========================================================================
def stage7_assertions(kaiser_res, r_p16, r_s16, basis, prof):
    print("\n" + "="*88)
    print("STAGE 7: STRICT NUMERICAL ASSERTIONS MATCHING ALL HEADLINE RESULTS IN SOLUTION.md")
    print("="*88)
    # 1. Exact N4LO = 0 everywhere
    assert r_p16['N4LO_tot'] == 0.0 and r_s16['N4LO_tot'] == 0.0

    # 2. Exact Kaiser (2012) Sec. 2, 3, 4, Fig. 13 reconciliation
    K_s1, o_s1 = kaiser_res[('SNM', 1)]; K_s2, o_s2 = kaiser_res[('SNM', 2)]
    K_p1, o_p1 = kaiser_res[('PNM', 1)]; K_p2, o_p2 = kaiser_res[('PNM', 2)]
    assert abs(K_s1['tot'] - 2.349) < 0.01 and abs(K_s1['s3'] - 2.549) < 0.01 and abs(o_s1['V_cicj'] - 2.548) < 0.01
    assert abs(K_s2['tot'] - 23.31) < 0.05 and abs(K_s2['s3'] - 24.98) < 0.05 and abs(o_s2['V_cicj'] - 24.973) < 0.02
    assert abs(K_p1['tot'] - 1.214) < 0.01 and abs(K_p1['s3'] - 1.345) < 0.01 and abs(o_p1['V_cicj'] - 1.345) < 0.01
    assert abs(K_p2['tot'] - 11.57) < 0.05 and abs(K_p2['s3'] - 12.78) < 0.05 and abs(o_p2['V_cicj'] - 12.779) < 0.05

    # 3. Exact N3LO 4N (all 7 classes) unregulated benchmarks at n0=0.16 fm^-3
    assert abs(r_p16['N3LO_tot'] - (-0.167)) < 0.005
    assert abs(r_s16['N3LO_tot'] - (-0.2080)) < 0.002  # CT = -0.45 fm^2 (EGM 450/500)
    assert abs(r_s16['Va'] - (-0.287)) < 0.005 and abs(r_s16['Vc'] - (+0.190)) < 0.005
    assert abs((r_s16['Ve'] + r_s16['Vf']) - (-0.050)) < 0.003
    assert abs(r_s16['Vn'] - (-0.0573)) < 0.002  # CT = -0.45 fm^2

    # 4. N5LO-tree V^(c_i c_j) headline numbers across published LECs & regulators
    L2 = PUBLISHED_LECS['RS_N2LO_Dless']; L4 = PUBLISHED_LECS['RS_N4LO_Dless']; L2d = PUBLISHED_LECS['RS_N2LO_Dfull']
    assert abs(eval_basis(basis[('Unreg','PNM',1)][0], L2['c1'], L2['c3'], L2['c4'])[0] - 2.40) < 0.02
    assert abs(eval_basis(basis[('Unreg','SNM',1)][0], L2['c1'], L2['c3'], L2['c4'])[0] - 4.18) < 0.02
    assert abs(eval_basis(basis[('NL450_n2','PNM',1)][0], L2['c1'], L2['c3'], L2['c4'])[0] - 1.39) < 0.02
    assert abs(eval_basis(basis[('NL450_n2','SNM',1)][0], L2['c1'], L2['c3'], L2['c4'])[0] - 3.36) < 0.02
    assert abs(eval_basis(basis[('Loc450_n2','PNM',1)][0], L2['c1'], L2['c3'], L2['c4'])[0] - 1.53) < 0.02
    assert abs(eval_basis(basis[('Loc450_n2','SNM',1)][0], L2['c1'], L2['c3'], L2['c4'])[0] - 2.62) < 0.02
    # RS N4LO Delta-less & exact Delta-full bilinear decomposition assertions:
    assert abs(eval_basis(basis[('NL450_n2','PNM',1)][0], L4['c1'], L4['c3'], L4['c4'])[0] - 3.25) < 0.03
    assert abs(eval_basis(basis[('NL450_n2','SNM',1)][0], L4['c1'], L4['c3'], L4['c4'])[0] - 7.27) < 0.03
    # 4b. Verify exact Delta-full bilinear decomposition (res [N5LO] + DD [N3LO] + cross [N4LO] == total [Delta-less])
    #     at NL450 @ n0 for RS-N2LO and RS-N4LO, plus static large-Nc Delta-sat dominance over residual:
    L4d = PUBLISHED_LECS['RS_N4LO_Dfull']
    c_Dsat = (0.0, -GA**2/(2*0.293), +GA**2/(4*0.293))
    for mode, (r2_t, d2_t, x2_t, t2_t), (r4_t, d4_t, x4_t, t4_t), ds_t in [
        ('PNM', (0.097, 0.781, 0.511, 1.388), (0.573, 1.120, 1.558, 3.251), 0.719),
        ('SNM', (0.180, 2.058, 1.125, 3.364), (1.266, 2.550, 3.456, 7.272), 1.894),
    ]:
        b = basis[('NL450_n2', mode, 1)][0]
        c2_r = (L2d['c1'], L2d['c3'], L2d['c4'])
        c2_d = (L2['c1']-L2d['c1'], L2['c3']-L2d['c3'], L2['c4']-L2d['c4'])
        c2_tot = (L2['c1'], L2['c3'], L2['c4'])
        r2 = eval_basis_bilinear(b, c2_r, c2_r); d2 = eval_basis_bilinear(b, c2_d, c2_d)
        x2 = 2.0*eval_basis_bilinear(b, c2_r, c2_d); t2 = eval_basis_bilinear(b, c2_tot, c2_tot)
        assert abs((r2 + d2 + x2) - t2) < 1e-12
        assert abs(r2 - r2_t) < 0.005 and abs(d2 - d2_t) < 0.005 and abs(x2 - x2_t) < 0.005 and abs(t2 - t2_t) < 0.005
        c4_r = (L4d['c1'], L4d['c3'], L4d['c4'])
        c4_d = (L4['c1']-L4d['c1'], L4['c3']-L4d['c3'], L4['c4']-L4d['c4'])
        c4_tot = (L4['c1'], L4['c3'], L4['c4'])
        r4 = eval_basis_bilinear(b, c4_r, c4_r); d4 = eval_basis_bilinear(b, c4_d, c4_d)
        x4 = 2.0*eval_basis_bilinear(b, c4_r, c4_d); t4 = eval_basis_bilinear(b, c4_tot, c4_tot)
        assert abs((r4 + d4 + x4) - t4) < 1e-12
        assert abs(r4 - r4_t) < 0.01 and abs(d4 - d4_t) < 0.01 and abs(x4 - x4_t) < 0.01 and abs(t4 - t4_t) < 0.01
        ds_val = eval_basis_bilinear(b, c_Dsat, c_Dsat)
        assert abs(ds_val - ds_t) < 0.005 and ds_val > 7.0 * r2
        # Coupling ratio check: (2.96 / (gA^2/(2*0.293)))^2 == d2 / ds_val identically!
        assert abs((d2 / ds_val) - (2.96 / (GA**2/(2*0.293)))**2) < 1e-10

    # 5. Regulator ranges at n0 (RS-N2LO, c_D=0) & exact Stage 5 <-> Stage 6 consistency (both n_reps=4)
    for tag_p, tag_b in [('Unreg','Unreg'), ('NL400','NL400_n2'), ('NL450','NL450_n2'), ('NL500','NL500_n2'), ('NL550','NL550_n2'),
                         ('Loc400','Loc400_n2'), ('Loc450','Loc450_n2'), ('Loc500','Loc500_n2'), ('Loc550','Loc550_n2')]:
        for mode in ('PNM', 'SNM'):
            for idx, nr in [(3, 1), (7, 2)]:
                e_b2 = eval_basis(basis[(tag_b, mode, nr)][0], L2['c1'], L2['c3'], L2['c4'])[0]
                assert abs(prof[(tag_p, mode)]['E5_rs2'][idx] - e_b2) < 1e-11
                if tag_p in ('Unreg','NL450','Loc450'):
                    e_b4 = eval_basis(basis[(tag_b, mode, nr)][0], L4['c1'], L4['c3'], L4['c4'])[0]
                    assert abs(prof[(tag_p, mode)]['E5_rs4'][idx] - e_b4) < 1e-11
    assert abs(prof[('NL400','PNM')]['E5_rs2'][3] - 1.042) < 0.005
    assert abs(prof[('NL550','PNM')]['E5_rs2'][3] - 1.856) < 0.005
    assert abs(prof[('NL400','SNM')]['E5_rs2'][3] - 2.972) < 0.005
    assert abs(prof[('NL550','SNM')]['E5_rs2'][3] - 3.786) < 0.005
    assert abs(prof[('Loc400','PNM')]['E5_rs2'][3] - 1.287) < 0.005
    assert abs(prof[('Loc550','PNM')]['E5_rs2'][3] - 1.867) < 0.005
    assert abs(prof[('Loc400','SNM')]['E5_rs2'][3] - 2.230) < 0.005
    assert abs(prof[('Loc550','SNM')]['E5_rs2'][3] - 3.239) < 0.005
    # 6. Verify c_D-dependent SNM values at n0 for published Drischler et al. (2004.07805) fits
    L3 = PUBLISHED_LECS['RS_N3LO_Dless']
    _, edc_n2_450, edd_n2_450, etot_n2_450 = eval_basis(basis[('NL450_n2','SNM',1)][0], L2['c1'], L2['c3'], L2['c4'], +2.25)
    _, edc_n3_500, edd_n3_500, etot_n3_500 = eval_basis(basis[('NL500_n2','SNM',1)][0], L3['c1'], L3['c3'], L3['c4'], -3.00)
    assert abs(edc_n2_450 - 1.163) < 0.02 and abs(etot_n2_450 - 4.574) < 0.03
    assert abs(edc_n3_500 - (-2.455)) < 0.03 and abs(etot_n3_500 - 5.507) < 0.04
    print("  [PASS] ALL quantitative assertions matching SOLUTION.md succeeded!")

def main():
    t0 = time.time()
    stage1_chiral_alpha()
    stage2_okubo_theorem()
    stage3_matrix_and_trace_checks()
    kaiser_res, r_p16, r_s16 = stage4_benchmarks()
    basis = stage5_n5lo_basis_and_waterfall(kaiser_res)
    prof = stage6_density_profiles()
    stage7_assertions(kaiser_res, r_p16, r_s16, basis, prof)
    print("\n" + "="*88)
    print(f"ALL 7 VERIFICATION STAGES PASSED SUCCESSFULLY (exit 0). Total runtime: {time.time()-t0:.1f}s")
    print("="*88)

if __name__ == "__main__":
    main()
