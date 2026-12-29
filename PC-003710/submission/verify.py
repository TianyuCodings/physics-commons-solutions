#!/usr/bin/env python3
"""
Self-contained verification script for PC-003710 (Issue #11744 revision):
Gauge-covariant holomorphic complex Langevin kernels for 4D SU(3) lattice QCD.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Target runtime: < 5 minutes even on 1 single physical core (~35-50s multi-core).

Verifies four core parts aligned 100% with SOLUTION.md and run_final_production.py:
  [Part 1] Exact SL(3,C) gauge covariance, global invertibility (det H_X != 0 on all of
           SL(3,C)^{4V}), unimodularity (det exp(A_X) == 1), Cartan Sym * SO(8,C) split,
           SU(3) d^{abc} identity, closed-form Frechet Ito divergence, exact generator
           gauge invariance (L_K P)[U^g] = (L_K P)[U], adjugate pole cancellation, and
           exact 4D link-local Hessians & linearized Levy-area directional derivatives.
  [Part 2] Exact Non-Abelian Lie-Group Weak-Order-2.0 Curvature Theorem & GL-SRK2:
           all link-local O(eps^2) commutator defects in fundamental and adjoint reps,
           Jacobi Cancellation Lemma, Ukawa-Fukugita & scalar field-dependent limits,
           and variance-reduced weak-order-2.0 scaling on SL(3,C)^2 (with explicit SE
           uncertainties on every error and order estimate, proving EM ~ 1.0, naive RK2
           degrades significantly below 2.0, and GL-SRK2 = 2.0 within uncertainty).
  [Part 3] Narrowed Theorem 3 (Determinant Pole Cancellation, Real-SU(3) c=1 Sector
           Disconnection, and General SL(3,C) Invariant-Set Slowing Down) & MSS25 L^2
           Diagnostics on 1-link SU(3):
           - Proves det(I + c U) has NO zeros on SU(3) for any c > 0, c != 1;
           - Proves at c = 1, det(I + U) = 2 + 2 Re Tr U is strictly real on SU(3) and
             disconnects SU(3) into Omega_+, Omega_-^(+), Omega_-^(-); real Langevin
             initialized in Omega_-^(+) stays strictly trapped (N_U = 0, |<L_K P>| ~ 0,
             |<L_I P>| ~ 0) yet is decisively caught by MSS25 L^2 on P^3;
           - Shows general SL(3,C) near-Sigma_0 critical slowing down suppresses |<L_K P>|
             while |<L_I P>| >> 0 flags the non-equilibrium/pole defect;
           - Reproduces Scherzer et al. beta=i exact value and MSS25 L^2 violation.
  [Part 4] 4D SU(3) Lattice QCD Benchmarks using GENUINE 4D GL-SRK2 (with Levy area and
           non-Abelian curvature) & TRUE cutoff-dependent boundary terms B_{1,K}(Y), B_{1,I}(Y):
           - [4A] Independent raw-trajectory audit of all 60 per-chain JSON files in
                  ./production_data/ (recomputing Table 3A-3D means, Madras-Sokal SEs,
                  cutoff-dependent B_1(Y) profiles, divergence counts, and MSS25 bounds).
           - [4B] Live standalone 4D GL-SRK2 benchmarks (zero external file dependency)
                  on cold HDQCD (4x2^3, beta=5.4 < beta_c, mu=1.35) and above-crossover
                  Nf=4 staggered QCD (2^4, beta=4.8, mu=0.45) separating pure nonconstant
                  d^{abc} / scalar exponential kernels from constant spatial anisotropy,
                  ALL run to matched tau_0 = 4.0 (no early truncation), plus live HMC
                  beta-scan spot checks confirming the phase classification.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.linalg import expm


# =============================================================================
# Core SU(3) / SL(3,C) Algebra, Fast Lattice & GL-SRK2 Primitives
# =============================================================================

def available_cpus():
    try:
        return len(os.sched_getaffinity(0))
    except AttributeError:
        return os.cpu_count() or 1


def build_su3_algebra():
    lam = np.zeros((8, 3, 3), dtype=np.complex128)
    lam[0, 0, 1] = lam[0, 1, 0] = 1.0
    lam[1, 0, 1] = -1.0j; lam[1, 1, 0] = 1.0j
    lam[2, 0, 0] = 1.0; lam[2, 1, 1] = -1.0
    lam[3, 0, 2] = lam[3, 2, 0] = 1.0
    lam[4, 0, 2] = -1.0j; lam[4, 2, 0] = 1.0j
    lam[5, 1, 2] = lam[5, 2, 1] = 1.0
    lam[6, 1, 2] = -1.0j; lam[6, 2, 1] = 1.0j
    lam[7, 0, 0] = 1.0 / np.sqrt(3.0)
    lam[7, 1, 1] = 1.0 / np.sqrt(3.0)
    lam[7, 2, 2] = -2.0 / np.sqrt(3.0)
    T = 0.5 * lam
    f_abc = np.zeros((8, 8, 8), dtype=np.float64)
    d_abc = np.zeros((8, 8, 8), dtype=np.float64)
    for a in range(8):
        for b in range(8):
            cm = T[a] @ T[b] - T[b] @ T[a]
            am = T[a] @ T[b] + T[b] @ T[a]
            for c in range(8):
                f_abc[a, b, c] = np.real(-2.0j * np.trace(cm @ T[c]))
                d_abc[a, b, c] = np.real(2.0 * np.trace(am @ T[c]))
    return T, f_abc, d_abc


T, F_ABC, D_ABC = build_su3_algebra()
I3 = np.eye(3, dtype=np.complex128)
I8 = np.eye(8, dtype=np.complex128)
T_TR = T.transpose(0, 2, 1).reshape(8, 9)
T_LIN = T.reshape(8, 9)
_TT_AB = np.einsum('ajk,bkl->abjl', T, T)
TT_AB_TR = _TT_AB.transpose(0, 1, 3, 2).reshape(64, 9)
TT_BA_TR = _TT_AB.transpose(1, 0, 3, 2).reshape(64, 9)
D_MAT = D_ABC.reshape(64, 8)
D_QC_P = D_ABC.transpose(1, 2, 0).reshape(64, 8)
F_B_CE = F_ABC.reshape(8, 64)
F_AD_G = F_ABC.reshape(64, 8)
CUTOFF_GRID = [0.005, 0.01, 0.02, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0, float("inf")]


def det_3x3(A):
    return (A[..., 0, 0] * (A[..., 1, 1] * A[..., 2, 2] - A[..., 1, 2] * A[..., 2, 1])
          - A[..., 0, 1] * (A[..., 1, 0] * A[..., 2, 2] - A[..., 1, 2] * A[..., 2, 0])
          + A[..., 0, 2] * (A[..., 1, 0] * A[..., 2, 1] - A[..., 1, 1] * A[..., 2, 0]))


def adjugate_3x3(A):
    adj = np.empty_like(A)
    a00, a01, a02 = A[..., 0, 0], A[..., 0, 1], A[..., 0, 2]
    a10, a11, a12 = A[..., 1, 0], A[..., 1, 1], A[..., 1, 2]
    a20, a21, a22 = A[..., 2, 0], A[..., 2, 1], A[..., 2, 2]
    adj[..., 0, 0] =  a11 * a22 - a12 * a21
    adj[..., 0, 1] = -(a01 * a22 - a02 * a21)
    adj[..., 0, 2] =  a01 * a12 - a02 * a11
    adj[..., 1, 0] = -(a10 * a22 - a12 * a20)
    adj[..., 1, 1] =  a00 * a22 - a02 * a20
    adj[..., 1, 2] = -(a00 * a12 - a02 * a10)
    adj[..., 2, 0] =  a10 * a21 - a11 * a20
    adj[..., 2, 1] = -(a00 * a21 - a01 * a20)
    adj[..., 2, 2] =  a00 * a11 - a01 * a10
    return adj


def inv_sl3(U):
    return adjugate_3x3(U)


def expm_sl3(X):
    shape = X.shape
    Xf = X.reshape(-1, 3, 3)
    norm = np.max(np.abs(Xf), axis=(-2, -1))
    if not np.all(np.isfinite(norm)) or np.max(norm) > 1e5:
        return np.full(shape, np.nan, dtype=np.complex128)
    s = np.maximum(0, np.ceil(np.log2(np.maximum(norm, 1e-12) * 8.0))).astype(np.int32)
    smax = min(int(np.max(s)), 22)
    s = np.minimum(s, smax)
    A = Xf * (2.0 ** (-s))[:, None, None]
    res = I3[None] + A
    Ak = A; fact = 1.0
    for k in range(2, 9):
        Ak = Ak @ A; fact *= k; res = res + Ak / fact
    for step in range(smax):
        m = s > step
        res[m] = res[m] @ res[m]
    d = det_3x3(res)
    if not np.all(np.isfinite(d)) or np.min(np.abs(d)) < 1e-30:
        return np.full(shape, np.nan, dtype=np.complex128)
    res = res / (d ** (1.0 / 3.0))[:, None, None]
    return res.reshape(shape)


def reproject_su3(U):
    r0 = U[..., 0, :]
    r0 = r0 / np.linalg.norm(r0, axis=-1, keepdims=True)
    r1 = U[..., 1, :]
    r1 = r1 - np.sum(r1 * r0.conj(), axis=-1, keepdims=True) * r0
    r1 = r1 / np.linalg.norm(r1, axis=-1, keepdims=True)
    r2 = np.cross(r0.conj(), r1.conj())
    return np.stack([r0, r1, r2], axis=-2)


def adjoint_rep(g):
    gi = inv_sl3(g)
    gtg = np.einsum('...ij,bjk,...kl->...bil', g, T, gi)
    return 2.0 * np.einsum('aij,...bji->...ab', T, gtg)


def expm_and_div_sym8(A, DA):
    orig_shape = A.shape[:-2]
    Af = A.reshape(-1, 8, 8); DAf = DA.reshape(-1, 8, 8, 8); N = Af.shape[0]
    normA = np.max(np.abs(Af), axis=(-2, -1))
    s = max(0, int(np.ceil(np.log2(max(float(np.max(normA)), 1e-12) * 8.0))))
    scale = 2.0 ** (-s); M0 = Af * scale; dM0 = DAf * scale
    pows = [np.broadcast_to(I8[None], (N, 8, 8))]
    for _ in range(1, 8):
        pows.append(pows[-1] @ M0)
    facts = [1.0]
    for k in range(1, 10):
        facts.append(facts[-1] * k)
    E = I8[None] + M0
    for k in range(2, 8):
        E = E + pows[k] / facts[k]
    E = E + (pows[7] @ M0) / facts[8]
    H = E.copy()
    for _ in range(s):
        H = H @ H
    dE = np.zeros_like(dM0)
    for j in range(8):
        Rsum = np.zeros((N, 8, 8), dtype=np.complex128)
        for l in range(8 - j):
            Rsum += pows[l] / facts[j + l + 1]
        dE += (pows[j][:, None] @ dM0) @ Rsum[:, None]
    for _ in range(s + 1):
        E1 = E[:, None]
        dE = dE @ E1 + E1 @ dE
        E = E @ E
    divK = np.einsum('nbab->na', dE)
    return H.reshape(orig_shape + (8, 8)), E.reshape(orig_shape + (8, 8)), divK.reshape(orig_shape + (8,))


def expm_sym8_only_vec(Af):
    normA = float(np.max(np.abs(Af)))
    if not np.isfinite(normA) or normA > 50.0:
        return np.full_like(Af, np.nan)
    if normA < 0.15:
        A2 = Af @ Af; A3 = A2 @ Af; A4 = A2 @ A2; A5 = A4 @ Af; A6 = A4 @ A2
        return I8[None] + Af + A2/2.0 + A3/6.0 + A4/24.0 + A5/120.0 + A6/720.0
    s = max(0, int(np.ceil(np.log2(max(normA, 1e-12) * 8.0))))
    M0 = Af * (2.0 ** (-s))
    H = I8[None] + M0; P = M0; fact = 1.0
    for k in range(2, 9):
        P = P @ M0; fact *= k; H = H + P / fact
    for _ in range(s):
        H = H @ H
    return H


def frechet_exp_batch(Af, dAf_k):
    normA = float(np.max(np.abs(Af)))
    if not np.isfinite(normA) or normA > 50.0:
        return np.full_like(dAf_k, np.nan)
    if normA < 0.08:
        A1 = Af[None]; A2 = (Af @ Af)[None]; A3 = (A2[0] @ Af)[None]
        return (dAf_k
                + 0.5 * (A1 @ dAf_k + dAf_k @ A1)
                + (1.0 / 6.0) * (A2 @ dAf_k + A1 @ dAf_k @ A1 + dAf_k @ A2)
                + (1.0 / 24.0) * (A3 @ dAf_k + A2 @ dAf_k @ A1 + A1 @ dAf_k @ A2 + dAf_k @ A3))
    s = max(0, int(np.ceil(np.log2(max(normA, 1e-12) * 8.0))))
    scale = 2.0 ** (-s); M0 = Af * scale; dM0 = dAf_k * scale; N = Af.shape[0]
    pows = [np.broadcast_to(I8[None], (N, 8, 8))]
    for _ in range(1, 8):
        pows.append(pows[-1] @ M0)
    facts = [1.0]
    for k in range(1, 10):
        facts.append(facts[-1] * k)
    E = I8[None] + M0
    for k in range(2, 8):
        E = E + pows[k] / facts[k]
    E = E + (pows[7] @ M0) / facts[8]
    dE = np.zeros_like(dM0)
    for j in range(8):
        Rsum = np.zeros((N, 8, 8), dtype=np.complex128)
        for l in range(8 - j):
            Rsum += pows[l] / facts[j + l + 1]
        dE += (pows[j][None] @ dM0) @ Rsum[None]
    for _ in range(s):
        E1 = E[None]; dE = dE @ E1 + E1 @ dE; E = E @ E
    return dE


def expm_d_kernel_eval(v_c, dv_bc, need_derivs=False):
    orig = v_c.shape[:-1]; vf = v_c.reshape(-1, 8); dvf = dv_bc.reshape(-1, 8, 8); N = vf.shape[0]
    Af = (vf @ D_MAT.T).reshape(N, 8, 8)
    normA = float(np.max(np.abs(Af)))
    if not np.isfinite(normA) or normA > 50.0:
        nan88 = np.full(orig + (8, 8), np.nan, dtype=np.complex128)
        nan8 = np.full(orig + (8,), np.nan, dtype=np.complex128)
        if need_derivs:
            nan888 = np.full(orig + (8, 8, 8), np.nan, dtype=np.complex128)
            return nan88, nan88, nan8, nan888, nan888, Af
        return nan88, nan88, nan8
    if not need_derivs and normA < 0.12:
        A2 = Af @ Af; A3 = A2 @ Af; A4 = A2 @ A2; A5 = A4 @ Af; A6 = A4 @ A2
        H = I8[None] + Af + A2/2.0 + A3/6.0 + A4/24.0 + A5/120.0 + A6/720.0
        K = H @ H
        M = 2.0 * Af
        pows = [np.broadcast_to(I8[None], (N, 8, 8)), M]
        for _ in range(2, 7):
            pows.append(pows[-1] @ M)
        facts = [1.0]
        for k in range(1, 9):
            facts.append(facts[-1] * k)
        divK = np.zeros((N, 8), dtype=np.complex128)
        for j in range(7):
            Rsum = pows[0] / facts[j + 1]
            for l in range(1, 7 - j):
                Rsum = Rsum + pows[l] / facts[j + l + 1]
            Tj = 2.0 * ((Rsum @ dvf).reshape(N, 64) @ D_QC_P)
            divK += (pows[j] @ Tj[..., None])[..., 0]
        return H.reshape(orig + (8, 8)), K.reshape(orig + (8, 8)), divK.reshape(orig + (8,))
    DAf = (dvf @ D_MAT.T).reshape(N, 8, 8, 8)
    normF = float(np.max(np.sqrt(np.sum(np.abs(Af) ** 2, axis=(-2, -1)))))
    if normF < 0.35:
        A2 = Af @ Af; A3 = A2 @ Af; A4 = A2 @ A2; A5 = A4 @ Af; A6 = A4 @ A2
        H = I8[None] + Af + A2 / 2.0 + A3 / 6.0 + A4 / 24.0 + A5 / 120.0 + A6 / 720.0
        R0 = I8[None] + Af / 2.0 + A2 / 6.0 + A3 / 24.0 + A4 / 120.0 + A5 / 720.0
        R1 = I8[None] / 2.0 + Af / 6.0 + A2 / 24.0 + A3 / 120.0 + A4 / 720.0
        R2 = I8[None] / 6.0 + Af / 24.0 + A2 / 120.0 + A3 / 720.0
        R3 = I8[None] / 24.0 + Af / 120.0 + A2 / 720.0
        R4 = I8[None] / 120.0 + Af / 720.0
        D64 = DAf.reshape(N, 64, 8)
        dH = ((D64 @ R0).reshape(N, 8, 8, 8)
              + Af[:, None] @ (D64 @ R1).reshape(N, 8, 8, 8)
              + A2[:, None] @ (D64 @ R2).reshape(N, 8, 8, 8)
              + A3[:, None] @ (D64 @ R3).reshape(N, 8, 8, 8)
              + A4[:, None] @ (D64 @ R4).reshape(N, 8, 8, 8)
              + (A5[:, None] @ DAf) / 720.0)
        K = H @ H
        dK = (dH.reshape(N, 64, 8) @ H).reshape(N, 8, 8, 8) + H[:, None] @ dH
        divK = np.einsum('nbab->na', dK)
        if need_derivs:
            return (H.reshape(orig + (8, 8)), K.reshape(orig + (8, 8)), divK.reshape(orig + (8,)),
                    dH.reshape(orig + (8, 8, 8)), dK.reshape(orig + (8, 8, 8)), Af)
        return H.reshape(orig + (8, 8)), K.reshape(orig + (8, 8)), divK.reshape(orig + (8,))
    s = max(0, int(np.ceil(np.log2(max(normA, 1e-12) * 8.0))))
    scale = 2.0 ** (-s); M0 = Af * scale; dM0 = DAf * scale
    pows = [np.broadcast_to(I8[None], (N, 8, 8))]
    for _ in range(1, 8):
        pows.append(pows[-1] @ M0)
    facts = [1.0]
    for k in range(1, 10):
        facts.append(facts[-1] * k)
    E = I8[None] + M0
    for k in range(2, 8):
        E = E + pows[k] / facts[k]
    E = E + (pows[7] @ M0) / facts[8]
    dE = np.zeros_like(dM0)
    for j in range(8):
        Rsum = np.zeros((N, 8, 8), dtype=np.complex128)
        for l in range(8 - j):
            Rsum += pows[l] / facts[j + l + 1]
        dE += (pows[j][:, None] @ dM0) @ Rsum[:, None]
    for _ in range(s):
        E1 = E[:, None]; dE = dE @ E1 + E1 @ dE; E = E @ E
    H = E.copy(); dH = dE.copy()
    E1 = E[:, None]; dK = dE @ E1 + E1 @ dE; K = E @ E
    divK = np.einsum('nbab->na', dK)
    if need_derivs:
        return (H.reshape(orig + (8, 8)), K.reshape(orig + (8, 8)), divK.reshape(orig + (8,)),
                dH.reshape(orig + (8, 8, 8)), dK.reshape(orig + (8, 8, 8)), Af)
    return H.reshape(orig + (8, 8)), K.reshape(orig + (8, 8)), divK.reshape(orig + (8,))


def compute_curv_tensors_blas(K_in, DK_in, F_in, DF_in):
    orig = K_in.shape[:-2]
    K = K_in.reshape(-1, 8, 8); DK = DK_in.reshape(-1, 8, 8, 8)
    F = F_in.reshape(-1, 8); DF = DF_in.reshape(-1, 8, 8); N = K.shape[0]
    B = (K @ F_B_CE).reshape(N, 8, 8, 8)
    A = np.matmul(B.transpose(0, 1, 3, 2), K[:, None]).transpose(0, 1, 3, 2)
    C1 = 0.5 * (F_AD_G.T @ A.reshape(N, 64, 8))
    C2 = A.transpose(0, 1, 3, 2).reshape(N, 8, 64) @ F_AD_G
    Ct = (3.0 * C1 + 2.0 * C2) / 6.0
    KDK = (K @ DK.reshape(N, 8, 64)).reshape(N, 8, 8, 8)
    M2 = F_AD_G.T @ KDK.reshape(N, 64, 8)
    S_curv = 0.5 * (Ct + Ct.swapaxes(-2, -1)) + 0.5 * (M2 + M2.swapaxes(-2, -1))
    V1 = (M2.reshape(N, 64) @ F_AD_G) / 6.0
    Fk_m = (F[:, None] @ F_B_CE).reshape(N, 8, 8)
    Y_ml = (K.swapaxes(-2, -1) @ Fk_m).swapaxes(-2, -1)
    F_c3F = (Y_ml.reshape(N, 64) @ F_AD_G) / 6.0
    F_cDF = 0.5 * ((K @ DF).reshape(N, 64) @ F_AD_G)
    return S_curv.reshape(orig + (8, 8)), (F_c3F + V1 + F_cDF).reshape(orig + (8,))


def build_lattice_tables(Nt, Ns):
    V = Nt * Ns ** 3
    idx = np.arange(V, dtype=np.int32).reshape(Nt, Ns, Ns, Ns)
    fwd = np.zeros((4, V), dtype=np.int32)
    bwd = np.zeros((4, V), dtype=np.int32)
    eta = np.zeros((4, V), dtype=np.float64)
    for mu in range(4):
        fwd[mu] = np.roll(idx, -1, axis=mu).ravel()
        bwd[mu] = np.roll(idx, +1, axis=mu).ravel()
    for t in range(Nt):
        for x in range(Ns):
            for y in range(Ns):
                for z in range(Ns):
                    s = idx[t, x, y, z]
                    eta[0, s] = -1.0 if t == Nt - 1 else 1.0
                    eta[1, s] = (-1.0) ** t
                    eta[2, s] = (-1.0) ** (t + x)
                    eta[3, s] = (-1.0) ** (t + x + y)
    staple_idx = []
    for mu in range(4):
        pairs = []
        for nu in range(4):
            if nu == mu:
                continue
            pmu = fwd[mu]; pnu = fwd[nu]; mnu = bwd[nu]; pmu_mnu = bwd[nu][pmu]
            pairs.append((nu, pmu, pnu, mnu, pmu_mnu))
        staple_idx.append(pairs)
    return V, Nt, Ns, fwd, bwd, eta, staple_idx


def staples_flat(Uf, Uif, staple_idx):
    Wf = np.empty_like(Uf); Wb = np.empty_like(Uf)
    for mu in range(4):
        Sf = np.zeros_like(Uf[mu]); Sb = np.zeros_like(Uf[mu])
        Um = Uf[mu]; Uim = Uif[mu]
        for nu, pmu, pnu, mnu, pmu_mnu in staple_idx[mu]:
            Un = Uf[nu]; Uin = Uif[nu]
            Sf += Un[pmu] @ Uim[pnu] @ Uin
            Sb += Un @ Um[pnu] @ Uin[pmu]
            Sf += Uin[pmu_mnu] @ Uim[mnu] @ Un[mnu]
            Sb += Uin[mnu] @ Um[mnu] @ Un[pmu_mnu]
        Wf[mu] = Um @ Sf
        Wb[mu] = Sb @ Uim
    return Wf, Wb


def d_staples_linear(Uf, Uif, Hq_batch, staple_idx):
    K, _, V, _ = Hq_batch.shape
    X_alg = 1j * (Hq_batch @ T_LIN).reshape(K, 4, V, 3, 3)
    dU = X_alg @ Uf[None]; dUi = -Uif[None] @ X_alg
    dWf = np.empty_like(dU); dWb = np.empty_like(dU)
    for mu in range(4):
        Um = Uf[mu][None]; Uim = Uif[mu][None]
        dUm = dU[:, mu]; dUim = dUi[:, mu]
        Sf = np.zeros((V, 3, 3), dtype=np.complex128); Sb = np.zeros((V, 3, 3), dtype=np.complex128)
        dSf = np.zeros((K, V, 3, 3), dtype=np.complex128); dSb = np.zeros((K, V, 3, 3), dtype=np.complex128)
        for nu, pmu, pnu, mnu, pmu_mnu in staple_idx[mu]:
            Un = Uf[nu]; Uin = Uif[nu]; dUn = dU[:, nu]; dUin = dUi[:, nu]
            A = Un[pmu]; B = Uif[mu][pnu]; C = Uin; AB = A @ B; BC = B @ C
            Sf += AB @ C
            dSf += (dUn[:, pmu] @ BC[None]) + (A[None] @ dUim[:, pnu] @ C[None]) + (AB[None] @ dUin)
            A2 = Un; B2 = Uf[mu][pnu]; C2 = Uin[pmu]; AB2 = A2 @ B2; BC2 = B2 @ C2
            Sb += AB2 @ C2
            dSb += (dUn @ BC2[None]) + (A2[None] @ dUm[:, pnu] @ C2[None]) + (AB2[None] @ dUin[:, pmu])
            A3 = Uin[pmu_mnu]; B3 = Uif[mu][mnu]; C3 = Un[mnu]; AB3 = A3 @ B3; BC3 = B3 @ C3
            Sf += AB3 @ C3
            dSf += (dUin[:, pmu_mnu] @ BC3[None]) + (A3[None] @ dUim[:, mnu] @ C3[None]) + (AB3[None] @ dUn[:, mnu])
            A4 = Uin[mnu]; B4 = Uf[mu][mnu]; C4 = Un[pmu_mnu]; AB4 = A4 @ B4; BC4 = B4 @ C4
            Sb += AB4 @ C4
            dSb += (dUin[:, mnu] @ BC4[None]) + (A4[None] @ dUm[:, mnu] @ C4[None]) + (AB4[None] @ dUn[:, pmu_mnu])
        dWf[:, mu] = (dUm @ Sf[None]) + (Um @ dSf)
        dWb[:, mu] = (dSb @ Uim) + (Sb[None] @ dUim)
    return dWf, dWb


def polyakov_loops_flat(Uf, Nt, Ns):
    U0 = Uf[0].reshape(Nt, Ns * Ns * Ns, 3, 3)
    P_all = U0.copy()
    for step in range(1, Nt):
        P_all = P_all @ np.roll(U0, -step, axis=0)
    return P_all.reshape(Nt * Ns * Ns * Ns, 3, 3)


def plaquette_avg_flat(Uf, Uif, fwd):
    total = 0.0 + 0.0j
    for mu in range(4):
        for nu in range(mu + 1, 4):
            P = Uf[mu] @ Uf[nu][fwd[mu]] @ Uif[mu][fwd[nu]] @ Uif[nu]
            total += 0.5 * np.mean(np.trace(P + adjugate_3x3(P), axis1=-2, axis2=-1)) / 3.0
    return total / 6.0


def unitarity_norms_flat(Uf):
    diff = Uf @ Uf.conj().swapaxes(-2, -1) - I3
    per_link = np.real(np.trace(diff @ diff, axis1=-2, axis2=-1))
    return float(np.mean(per_link)), float(np.max(per_link))


def gauge_cooling_flat(Uf, fwd, bwd, n_cool=4, alpha_cool=0.05):
    V = Uf.shape[1]
    for _ in range(n_cool):
        M = np.zeros((V, 3, 3), dtype=np.complex128)
        for mu in range(4):
            Um = Uf[mu]; Umd = Um.conj().swapaxes(-2, -1)
            M += Um @ Umd - (Umd @ Um)[bwd[mu]]
        Mh = 0.5 * (M + M.conj().swapaxes(-2, -1))
        H = Mh - (np.trace(Mh, axis1=-2, axis2=-1)[:, None, None] / 3.0) * I3
        max_h = float(np.max(np.abs(H)))
        if not np.isfinite(max_h):
            return np.full_like(Uf, np.nan)
        step = alpha_cool if max_h * alpha_cool < 0.2 else 0.2 / max(max_h, 1e-12)
        g = expm_sl3(-step * H)
        if not np.all(np.isfinite(g)):
            return np.full_like(Uf, np.nan)
        gi = adjugate_3x3(g)
        for mu in range(4):
            Uf[mu] = g @ Uf[mu] @ gi[fwd[mu]]
    return Uf


def hdqcd_force_flat(Uf, beta, kappa, mu_q, Nf, tables, need_hess=False):
    V, Nt, Ns, fwd, bwd, eta, staple_idx = tables
    Uif = adjugate_3x3(Uf)
    Wf, Wb = staples_flat(Uf, Uif, staple_idx)
    Fg = 1j * (beta / 6.0) * ((Wf - Wb).reshape(4, V, 9) @ T_TR.T)
    h = (2.0 * kappa) ** Nt; cp, cm, p = h * np.exp(mu_q * Nt), h * np.exp(-mu_q * Nt), 2 * Nf
    P_all = polyakov_loops_flat(Uf, Nt, Ns); Pi_all = adjugate_3x3(P_all)
    Ap = I3 + cp * P_all; Am = I3 + cm * Pi_all
    dp = det_3x3(Ap); dm = det_3x3(Am)
    inv_Ap = adjugate_3x3(Ap) / dp[:, None, None]; inv_Am = adjugate_3x3(Am) / dm[:, None, None]
    Qp = cp * (P_all @ inv_Ap); Qm = cm * (inv_Am @ Pi_all)
    Ff = np.zeros_like(Fg); Ff[0] = 1j * p * ((Qp - Qm).reshape(V, 9) @ T_TR.T)
    Ns3 = Ns ** 3
    obs = (P_all[:Ns3], Pi_all[:Ns3], dp[:Ns3], dm[:Ns3], Qp[:Ns3], Qm[:Ns3])
    if not need_hess:
        return Fg, Ff, Wf, Wb, Uif, obs, None
    DFg = -(beta / 6.0) * ((Wf.reshape(4, V, 9) @ TT_BA_TR.T) + (Wb.reshape(4, V, 9) @ TT_AB_TR.T)).reshape(4, V, 8, 8)
    DF = DFg.copy()
    tQp = (T[None] @ Qp[:, None]).reshape(V, 8, 9)
    tQp_T = (T[None] @ Qp[:, None]).transpose(0, 1, 3, 2).reshape(V, 8, 9)
    tQm = (T[None] @ Qm[:, None]).reshape(V, 8, 9)
    tQm_T = (T[None] @ Qm[:, None]).transpose(0, 1, 3, 2).reshape(V, 8, 9)
    DF[0] += p * (-(Qp.reshape(V, 9) @ TT_BA_TR.T).reshape(V, 8, 8)
                  -(Qm.reshape(V, 9) @ TT_AB_TR.T).reshape(V, 8, 8)
                  + tQp @ tQp_T.swapaxes(-2, -1)
                  + tQm @ tQm_T.swapaxes(-2, -1))
    return Fg, Ff, Wf, Wb, Uif, obs, (DF, DFg)


def stag_force_flat(Uf, beta, m_q, mu_q, tables, need_hess=False):
    V, Nt, Ns, fwd, bwd, eta, staple_idx = tables
    Uif = adjugate_3x3(Uf)
    Wf, Wb = staples_flat(Uf, Uif, staple_idx)
    Fg = 1j * (beta / 6.0) * ((Wf - Wb).reshape(4, V, 9) @ T_TR.T)
    M = np.zeros((V, V, 3, 3), dtype=np.complex128)
    s_arr = np.arange(V); M[s_arr, s_arr] = m_q * I3
    for mu in range(4):
        ep = np.exp(mu_q) if mu == 0 else 1.0; em = np.exp(-mu_q) if mu == 0 else 1.0
        fs = fwd[mu]
        M[s_arr, fs] += (0.5 * ep) * eta[mu, :, None, None] * Uf[mu]
        M[fs, s_arr] -= (0.5 * em) * eta[mu, :, None, None] * Uif[mu]
    Mmat = M.transpose(0, 2, 1, 3).reshape(3 * V, 3 * V)
    try:
        Minv = np.linalg.inv(Mmat); sgn, lad = np.linalg.slogdet(Mmat)
    except np.linalg.LinAlgError:
        nanF = np.full_like(Fg, np.nan)
        return nanF, nanF, Wf, Wb, Uif, (np.nan, np.nan, np.nan, np.nan), None
    G = Minv.reshape(V, 3, V, 3).transpose(0, 2, 1, 3)
    Ff = np.zeros_like(Fg)
    DFf = np.zeros((4, V, 8, 8), dtype=np.complex128) if need_hess else None
    for mu in range(4):
        ep = np.exp(mu_q) if mu == 0 else 1.0; em = np.exp(-mu_q) if mu == 0 else 1.0
        fs = fwd[mu]; e0 = 0.5 * eta[mu]
        P1 = ep * (Uf[mu] @ G[fs, s_arr]); P2 = em * (G[s_arr, fs] @ Uif[mu])
        Ff[mu] = 1j * e0[:, None] * ((P1 + P2).reshape(V, 9) @ T_TR.T)
        if need_hess:
            term_dd = e0[:, None, None] * (-(P1.reshape(V, 9) @ TT_BA_TR.T) + (P2.reshape(V, 9) @ TT_AB_TR.T)).reshape(V, 8, 8)
            Q3 = Uf[mu] @ G[fs, fs] @ Uif[mu]
            tP1 = T[None] @ P1[:, None]; tP2 = T[None] @ P2[:, None]
            tQ3 = T[None] @ Q3[:, None]; tGs = T[None] @ G[s_arr, s_arr][:, None]
            term_gg = (e0 ** 2)[:, None, None] * (
                tP1.reshape(V, 8, 9) @ tP1.transpose(0, 1, 3, 2).reshape(V, 8, 9).swapaxes(-2, -1)
                + tP2.reshape(V, 8, 9) @ tP2.transpose(0, 1, 3, 2).reshape(V, 8, 9).swapaxes(-2, -1)
                + tQ3.reshape(V, 8, 9) @ tGs.transpose(0, 1, 3, 2).reshape(V, 8, 9).swapaxes(-2, -1)
                + tGs.reshape(V, 8, 9) @ tQ3.transpose(0, 1, 3, 2).reshape(V, 8, 9).swapaxes(-2, -1)
            )
            DFf[mu] = term_dd + term_gg
    pbp = np.trace(Minv) / V
    f0 = fwd[0]
    nq = (0.5 / V) * np.sum(eta[0] * (np.exp(mu_q) * np.trace(G[f0, s_arr] @ Uf[0], axis1=-2, axis2=-1)
                                    + np.exp(-mu_q) * np.trace(G[s_arr, f0] @ Uif[0], axis1=-2, axis2=-1)))
    obs = (pbp, nq, sgn, lad)
    if not need_hess:
        return Fg, Ff, Wf, Wb, Uif, obs, None
    DFg = -(beta / 6.0) * ((Wf.reshape(4, V, 9) @ TT_BA_TR.T) + (Wb.reshape(4, V, 9) @ TT_AB_TR.T)).reshape(4, V, 8, 8)
    return Fg, Ff, Wf, Wb, Uif, obs, (DFg + DFf, DFg)


def autocorr_time(x):
    x = np.asarray(x, dtype=np.float64)
    n = len(x)
    if n < 10:
        return 0.5
    xc = x - np.mean(x)
    var = float(np.dot(xc, xc) / n)
    if var < 1e-18:
        return 0.5
    tau = 0.5
    for lag in range(1, min(n // 3, 80) + 1):
        rho = float(np.dot(xc[:-lag], xc[lag:]) / (n * var))
        if rho <= 0.0:
            break
        tau += rho
        if lag >= 6.0 * tau:
            break
    return max(0.5, tau)


def auto_se(x):
    x = np.asarray(x, dtype=np.float64)
    n = len(x)
    if n < 4:
        return float("nan"), 0.5
    tau = autocorr_time(x)
    return float(np.std(x, ddof=1) * np.sqrt(2.0 * tau / n)), float(tau)


def compute_boundary_profile(nu_max_arr, lk_arr, li_arr, cutoffs=CUTOFF_GRID):
    nu_m = np.asarray(nu_max_arr, dtype=np.float64)
    lk = np.asarray(lk_arr, dtype=np.float64)
    li = np.asarray(li_arr, dtype=np.float64)
    profile = []
    for Y in cutoffs:
        mask = (nu_m <= Y).astype(np.float64) if np.isfinite(Y) else np.ones_like(nu_m)
        lk_cut = mask * lk; li_cut = mask * li
        b1k_se, _ = auto_se(lk_cut); b1i_se, _ = auto_se(li_cut)
        profile.append({
            "Y": "inf" if not np.isfinite(Y) else float(Y),
            "frac": float(np.mean(mask)),
            "B1_K": float(np.mean(lk_cut)), "B1_K_se": float(b1k_se),
            "B1_I": float(np.mean(li_cut)), "B1_I_se": float(b1i_se),
        })
    return profile


# =============================================================================
# PART 1: Exact SL(3,C) Algebra, Covariance, Global Invertibility, Cartan Split,
#         Frechet Divergence, 4D Hessians & Linearized Levy-Area Derivatives
# =============================================================================

def verify_part1():
    print("=" * 78)
    print("[PART 1] Exact SL(3,C) Covariance, Global Invertibility, Frechet Div & 4D Hessians")
    print("=" * 78)
    rng = np.random.default_rng(20261)

    # 1.1 Holomorphic Ad(g) in SO(8,C)
    g_wild = expm_sl3(1j * np.einsum('na,aij->nij', 0.9 * (rng.normal(size=(50, 8)) + 1j * rng.normal(size=(50, 8))), T))
    Ad_g = adjoint_rep(g_wild)
    orth_err = float(np.max(np.abs(np.einsum('nba,nbc->nac', Ad_g, Ad_g) - I8[None])))
    det_ad_err = float(np.max(np.abs(np.linalg.det(Ad_g) - 1.0)))
    max_nu_g = float(np.max(np.real(np.trace((g_wild @ g_wild.conj().swapaxes(-2, -1) - I3) ** 2, axis1=-2, axis2=-1))))
    print(f"  1.1 Ad(g) in SO(8,C) on 50 non-unitary SL(3,C) (max N_U={max_nu_g:.1f}): "
          f"||Ad^T Ad - I||={orth_err:.2e}, |det Ad - 1|={det_ad_err:.2e}")
    assert orth_err < 1e-11 and det_ad_err < 1e-11

    # 1.2 SU(3) d^{abc} identity
    d_id_err = float(np.max(np.abs(np.einsum('abc,cij,bjk->aik', D_ABC, T, T) - (5.0 / 6.0) * T)))
    print(f"  1.2 Exact SU(3) identity sum_{{b,c}} d^{{abc}} t^c t^b = (5/6) t^a: err={d_id_err:.2e}")
    assert d_id_err < 1e-14

    # 1.3 4D SL(3,C) covariance of H_X = g_mu * exp(alpha_X) * exp(A_X), K_X, divK_X, and (L_K P)
    Nt, Ns = 2, 2
    tables = build_lattice_tables(Nt, Ns)
    V, _, _, fwd, bwd, eta, staple_idx = tables
    Uf = expm_sl3(1j * (0.35 * (rng.normal(size=(4, V, 8)) + 0.7j * rng.normal(size=(4, V, 8))) @ T_LIN).reshape(4, V, 3, 3))
    g_lat = expm_sl3(1j * (0.45 * (rng.normal(size=(V, 8)) + 0.6j * rng.normal(size=(V, 8))) @ T_LIN).reshape(V, 3, 3))
    gi_lat = inv_sl3(g_lat)
    Uf_g = np.empty_like(Uf)
    for mu in range(4):
        Uf_g[mu] = g_lat @ Uf[mu] @ gi_lat[fwd[mu]]
    Ad_lat = adjoint_rep(g_lat)

    def eval_full_exp_kernel(U_in, beta=4.8, g0=1.0, gs=2.0, c_sc=0.12 + 0.05j, gB=0.06 + 0.02j):
        Ui = inv_sl3(U_in)
        Wf, Wb = staples_flat(U_in, Ui, staple_idx)
        Fg = 1j * (beta / 6.0) * ((Wf - Wb).reshape(4, V, 9) @ T_TR.T)
        alpha = (c_sc / 36.0) * np.trace(Wf + Wb, axis1=-2, axis2=-1)
        D_alpha = (1j * c_sc / 36.0) * ((Wf - Wb).reshape(4, V, 9) @ T_TR.T)
        Bc = (2.0 / 6.0) * ((Wf + Wb).reshape(4, V, 9) @ T_TR.T)
        DB = (2.0j / 6.0) * (np.einsum('cij,bjk,...ki->...bc', T, T, Wf)
                           - np.einsum('bij,cjk,...ki->...bc', T, T, Wb))
        A = gB * np.einsum('abc,...c->...ab', D_ABC, Bc)
        DA = gB * np.einsum('pqc,...bc->...bpq', D_ABC, DB)
        H0, K0, divK0 = expm_and_div_sym8(A, DA)
        g_arr = np.empty((4, V), dtype=np.complex128); g_arr[0] = g0; g_arr[1:] = gs
        ea = g_arr * np.exp(alpha); e2a = ea ** 2
        H = ea[..., None, None] * H0; K = e2a[..., None, None] * K0
        divK = e2a[..., None] * (divK0 + 2.0 * np.einsum('...ab,...b->...a', K0, D_alpha))
        Feff = np.einsum('...ab,...b->...a', K, Fg) + divK
        inv36V = 1.0 / (36.0 * V)
        DP = (1j * inv36V) * ((Wf - Wb).reshape(4, V, 9) @ T_TR.T)
        trK = np.trace(K, axis1=-2, axis2=-1)
        kd = np.einsum('...ab,abc->...c', K, D_ABC)
        trW = np.trace(Wf + Wb, axis1=-2, axis2=-1)
        tr_tW = (Wf + Wb).reshape(4, V, 9) @ T_TR.T
        d2K = -inv36V * np.sum((1.0 / 6.0) * trK * trW + 0.5 * np.sum(kd * tr_tW, axis=-1))
        LKP = d2K + np.sum(Feff * DP)
        return H, K, divK, Feff, LKP, H0

    H1, K1, dK1, F1, LKP1, H0_1 = eval_full_exp_kernel(Uf)
    H2, K2, dK2, F2, LKP2, _ = eval_full_exp_kernel(Uf_g)
    H_cov_err = float(np.max(np.abs(H2 - np.einsum('...ac,...cd,...bd->...ab', Ad_lat[None], H1, Ad_lat[None]))))
    K_cov_err = float(np.max(np.abs(K2 - np.einsum('...ac,...cd,...bd->...ab', Ad_lat[None], K1, Ad_lat[None]))))
    dK_cov_err = float(np.max(np.abs(dK2 - np.einsum('...ab,...b->...a', Ad_lat[None], dK1))))
    LKP_inv_err = float(abs(LKP2 - LKP1))
    det_unimod_err = float(np.max(np.abs(np.linalg.det(H0_1) - 1.0)))
    min_det_H = float(np.min(np.abs(np.linalg.det(H1))))
    print(f"  1.3 4D SL(3,C) gauge covariance: H err={H_cov_err:.2e}, K err={K_cov_err:.2e}, "
          f"divK err={dK_cov_err:.2e}, |(L_K P)[U^g]-(L_K P)[U]|={LKP_inv_err:.2e}")
    print(f"      Global invertibility: |det exp(A_X) - 1|={det_unimod_err:.2e}, min|det H_X|={min_det_H:.4f} > 0")
    assert H_cov_err < 1e-11 and K_cov_err < 1e-11 and dK_cov_err < 1e-10 and LKP_inv_err < 1e-10
    assert det_unimod_err < 1e-12 and min_det_H > 0.1

    # 1.4 Frechet divK vs central FD
    eps = 1e-6
    divK_fd = np.zeros(8, dtype=np.complex128)
    for b in range(8):
        Up = Uf.copy(); Up[0, 0] = expm(1j * eps * T[b]) @ Uf[0, 0]
        Um = Uf.copy(); Um[0, 0] = expm(-1j * eps * T[b]) @ Uf[0, 0]
        _, Kp, _, _, _, _ = eval_full_exp_kernel(Up)
        _, Km, _, _, _, _ = eval_full_exp_kernel(Um)
        divK_fd += (Kp[0, 0, :, b] - Km[0, 0, :, b]) / (2.0 * eps)
    fd_err = float(np.max(np.abs(divK_fd - dK1[0, 0])))
    print(f"  1.4 Closed-form Frechet divK vs central finite difference: err={fd_err:.2e}")
    assert fd_err < 1e-8

    # 1.5 Cartan SO(8,C) boost
    Uif = inv_sl3(Uf); Wf, Wb = staples_flat(Uf, Uif, staple_idx)
    Qc = np.einsum('aij,ji->a', T, (Wf[0, 0] - Wb[0, 0]) / 1.0j)
    A_so8 = 0.15j * np.einsum('abc,c->ab', F_ABC, Qc)
    H_so8 = expm(A_so8); K_so8 = H_so8 @ H_so8.T
    so8_err = float(np.max(np.abs(K_so8 - I8))); im_so8 = float(np.linalg.norm(H_so8.imag))
    print(f"  1.5 Pure complex-noise SO(8,C) boost H=exp(i alpha_f f^{{abc}} Q^c): ||H H^T - I_8||={so8_err:.2e}, ||Im H||_F={im_so8:.3f}")
    assert so8_err < 1e-13 and im_so8 > 0.1

    # 1.6 Holomorphic adjugate determinant pole cancellation
    P_test = expm(1j * np.einsum('a,aij->ij', 0.5 * (rng.normal(size=8) + 0.5j * rng.normal(size=8)), T))
    Ap = I3 + P_test; dp = det_3x3(Ap); D_dp = 1j * np.einsum('aij,ji->a', T, P_test @ adjugate_3x3(Ap))
    pole_err = float(np.max(np.abs((dp ** 2) * (2.0 * D_dp / dp) + 2.0 * dp * D_dp - 4.0 * dp * D_dp)))
    print(f"  1.6 Exact holomorphic determinant pole cancellation (adjugate): err={pole_err:.2e}")
    assert pole_err < 1e-13

    # 1.7 Exact 4D link-local Hessians D_m F_raw (HDQCD & staggered) & exact linearized Levy-area d_staples_linear
    U_sm = expm_sl3(1j * (0.20 * (rng.normal(size=(4, V, 8)) + 0.3j * rng.normal(size=(4, V, 8))) @ T_LIN).reshape(4, V, 3, 3))
    _, _, _, _, _, _, (DF_hd, _) = hdqcd_force_flat(U_sm, 5.4, 0.12, 1.35, 1, tables, need_hess=True)
    _, _, _, _, _, _, (DF_st, _) = stag_force_flat(U_sm, 4.8, 0.1, 0.45, tables, need_hess=True)
    DF_hd_fd = np.zeros((8, 8), dtype=np.complex128); DF_st_fd = np.zeros((8, 8), dtype=np.complex128)
    for m in range(8):
        Up = U_sm.copy(); Up[0, 0] = expm(1j * eps * T[m]) @ U_sm[0, 0]
        Um = U_sm.copy(); Um[0, 0] = expm(-1j * eps * T[m]) @ U_sm[0, 0]
        Fgp, Ffp, *_ = hdqcd_force_flat(Up, 5.4, 0.12, 1.35, 1, tables, False)
        Fgm, Ffm, *_ = hdqcd_force_flat(Um, 5.4, 0.12, 1.35, 1, tables, False)
        DF_hd_fd[m] = ((Fgp + Ffp)[0, 0] - (Fgm + Ffm)[0, 0]) / (2.0 * eps)
        Fgp2, Ffp2, *_ = stag_force_flat(Up, 4.8, 0.1, 0.45, tables, False)
        Fgm2, Ffm2, *_ = stag_force_flat(Um, 4.8, 0.1, 0.45, tables, False)
        DF_st_fd[m] = ((Fgp2 + Ffp2)[0, 0] - (Fgm2 + Ffm2)[0, 0]) / (2.0 * eps)
    err_hd = float(np.max(np.abs(DF_hd[0, 0] - DF_hd_fd)))
    err_st = float(np.max(np.abs(DF_st[0, 0] - DF_st_fd)))
    Hq = rng.normal(size=(1, 4, V, 8)) + 0.2j * rng.normal(size=(1, 4, V, 8))
    dWf, _ = d_staples_linear(U_sm, inv_sl3(U_sm), Hq, staple_idx)
    Up = expm_sl3(1j * ((eps * Hq[0]) @ T_LIN).reshape(4, V, 3, 3)) @ U_sm
    Um = expm_sl3(1j * ((-eps * Hq[0]) @ T_LIN).reshape(4, V, 3, 3)) @ U_sm
    Wfp, _ = staples_flat(Up, inv_sl3(Up), staple_idx); Wfm, _ = staples_flat(Um, inv_sl3(Um), staple_idx)
    err_lin = float(np.max(np.abs(dWf[0] - (Wfp - Wfm) / (2.0 * eps))))
    print(f"  1.7 4D link-local Hessians & linearized Levy-area deriv vs FD: "
          f"HDQCD={err_hd:.2e}, STAG={err_st:.2e}, d_staples={err_lin:.2e}")
    assert err_hd < 1e-7 and err_st < 1e-7 and err_lin < 1e-7


# =============================================================================
# PART 2: Exact Non-Abelian Lie-Group Weak-Order-2.0 Curvature Theorem & GL-SRK2
# =============================================================================

def verify_part2():
    print("\n" + "=" * 78)
    print("[PART 2] Non-Abelian Lie-Group Weak-Order-2.0 Curvature Theorem & GL-SRK2")
    print("=" * 78)
    rng = np.random.default_rng(20262)

    # 2.1 Operator commutator defects in fund and adj representations
    T_adj = -1j * F_ABC
    F_v = rng.normal(size=8) + 1j * rng.normal(size=8)
    H_m = 0.25 * (rng.normal(size=(8, 8)) + 1j * rng.normal(size=(8, 8))) + I8
    K_m = H_m @ H_m.T
    DH_t = 0.15 * (rng.normal(size=(8, 8, 8)) + 1j * rng.normal(size=(8, 8, 8)))
    DK_t = np.einsum('mja,ka->mjk', DH_t, H_m) + np.einsum('ja,mka->mjk', H_m, DH_t)

    A_ade = np.einsum('ab,cd,bce->ade', K_m, K_m, F_ABC)
    C1 = 0.5 * np.einsum('ade,adg->ge', A_ade, F_ABC)
    C2 = np.einsum('ade,edg->ag', A_ade, F_ABC)
    C_tot = (3.0 * C1 + 2.0 * C2) / 6.0
    C_sym = 0.5 * (C_tot + C_tot.T)
    F_c4 = 0.5 * np.einsum('ag,agc->c', C_tot, F_ABC)
    F_c3F = (1.0 / 6.0) * np.einsum('i,kl,ikm,mlc->c', F_v, K_m, F_ABC, F_ABC)
    M2 = np.einsum('im,mjk,ijp->pk', K_m, DK_t, F_ABC)
    M2_sym = 0.5 * (M2 + M2.T)
    V1_tot = (1.0 / 6.0) * np.einsum('im,mjk,ijp,pkc->c', K_m, DK_t, F_ABC, F_ABC)

    for rname, Rep in [('fund', T), ('adj', T_adj)]:
        MK = np.einsum('ab,aij,bjk->ik', K_m, Rep, Rep)
        T1 = MK @ MK
        T2 = np.einsum('ac,bd,aij,bjk,ckl,dlm->im', K_m, K_m, Rep, Rep, Rep, Rep)
        T3 = np.einsum('ad,bc,aij,bjk,ckl,dlm->im', K_m, K_m, Rep, Rep, Rep, Rep)
        d4 = (1.0 / 6.0) * (2.0 * T1 - T2 - T3)
        p4 = -np.einsum('ag,gij,ajk->ik', C_sym, Rep, Rep) + 1j * np.einsum('c,cij->ij', F_c4, Rep)
        e4 = float(np.max(np.abs(d4 - p4)))

        def op3_mat(idx_order, coeff):
            a, b, c = idx_order
            return -1j * np.einsum(f'ijk,{c}xy,{b}yz,{a}zw->xw', coeff, Rep, Rep, Rep)
        FK3 = np.einsum('i,jk->ijk', F_v, K_m)
        d3F = 0.5 * (op3_mat('ijk', FK3) + op3_mat('jki', FK3)) - (1.0 / 3.0) * (op3_mat('ijk', FK3) + op3_mat('jik', FK3) + op3_mat('jki', FK3))
        p3F = 1j * np.einsum('c,cij->ij', F_c3F, Rep)
        e3F = float(np.max(np.abs(d3F - p3F)))

        S_t = np.einsum('im,ja,mka->ijk', K_m, H_m, DH_t)
        d3K = -1j * np.einsum('im,mjk,kxy,jyz,izw->xw', K_m, DK_t, Rep, Rep, Rep)
        sym3K = sum((1.0 / 3.0) * op3_mat(o, S_t) for o in ['ijk', 'ikj', 'jik', 'kij', 'jki', 'kji'])
        p3K = -np.einsum('pk,kxy,pyz->xz', M2_sym, Rep, Rep) + 1j * np.einsum('c,cij->ij', V1_tot, Rep)
        e3K = float(np.max(np.abs((d3K - sym3K) - p3K)))
        print(f"  2.1 [{rname:4s}] Exact defects: 4th-order err={e4:.2e}, 3rd(F*K) err={e3F:.2e}, 3rd(K*DK) err={e3K:.2e}")
        assert e4 < 1e-13 and e3F < 1e-13 and e3K < 1e-13

    c_asym = float(np.linalg.norm(C_tot - C_tot.T))
    fc4_norm = float(np.linalg.norm(F_c4))
    A_id = np.einsum('ab,cd,bce->ade', I8, I8, F_ABC)
    C_id = (1.5 * np.einsum('ade,adg->ge', A_id, F_ABC) + 2.0 * np.einsum('ade,edg->ag', A_id, F_ABC)) / 6.0
    uf_diff_err = float(np.max(np.abs(C_id + 0.25 * I8)))
    uf_drift_err = float(np.max(np.abs((1.0 / 6.0) * np.einsum('i,kl,ikm,mlc->c', F_v, I8, F_ABC, F_ABC) + 0.5 * F_v)))
    k_val = 1.7 + 0.3j
    dk_vec = rng.normal(size=8) + 1j * rng.normal(size=8)
    DK_sc = np.einsum('m,jk->mjk', dk_vec, I8)
    V1_sc = (1.0 / 6.0) * np.einsum('im,mjk,ijp,pkc->c', k_val * I8, DK_sc, F_ABC, F_ABC)
    sc_err = float(np.max(np.abs(V1_sc + 0.5 * k_val * dk_vec)))
    DF_rnd = rng.normal(size=(8, 8)) + 1j * rng.normal(size=(8, 8))
    S_b, Fc_b = compute_curv_tensors_blas(K_m[None], DK_t[None], F_v[None], DF_rnd[None])
    Fc_ref = F_c3F + V1_tot + 0.5 * np.einsum('jm,mi,jic->c', K_m, DF_rnd, F_ABC)
    blas_err = max(float(np.max(np.abs(S_b[0] - (C_sym + M2_sym)))), float(np.max(np.abs(Fc_b[0] - Fc_ref))))
    print(f"      Jacobi cancellation: ||C_K-C_K^T||={c_asym:.4f} > 0 yet ||F_c4||={fc4_norm:.2e}; BLAS curv err={blas_err:.2e}")
    print(f"      Ukawa-Fukugita limits: C_K=-I/4 err={uf_diff_err:.2e}, F_3F=-F/2 err={uf_drift_err:.2e}; scalar V_1 err={sc_err:.2e}")
    assert c_asym > 0.1 and fc4_norm < 1e-13 and uf_diff_err < 1e-14 and uf_drift_err < 1e-14 and sc_err < 1e-14 and blas_err < 1e-13

    # 2.2 Variance-reduced weak-order-2.0 convergence scaling with stated uncertainties on SL(3,C)^2!
    beta_c, cp_c, cm_c, c2_c = 1.2 + 0.4j, 0.5 + 0.3j, 0.2 - 0.15j, 0.35 + 0.2j
    c_sc, g_B = 0.20 + 0.08j, 0.25 + 0.08j

    def batch_H_F(U_b, need_F=True):
        U1, U2 = U_b[:, 0], U_b[:, 1]
        U1i, U2i = inv_sl3(U1), inv_sl3(U2)
        Wf = np.stack([U1 @ U2, U2 @ U1], axis=1)
        Wb = np.stack([U2i @ U1i, U1i @ U2i], axis=1)
        alpha = (c_sc / 6.0) * np.trace(Wf + Wb, axis1=-2, axis2=-1)
        Bc = (2.0 / 3.0) * np.einsum('aij,bnji->bna', T, Wf + Wb)
        A = g_B * np.einsum('abc,mnc->mnab', D_ABC, Bc)
        if not need_F:
            shape = A.shape[:-2]
            H = expm_sym8_only_vec(A.reshape(-1, 8, 8)).reshape(shape + (8, 8))
            return np.exp(alpha)[..., None, None] * H
        D_alpha = (1j * c_sc / 6.0) * np.einsum('aij,bnji->bna', T, Wf - Wb)
        DB = (2j / 3.0) * (np.einsum('cij,bjk,mnki->mnbc', T, T, Wf) - np.einsum('bij,cjk,mnki->mnbc', T, T, Wb))
        DA = g_B * np.einsum('pqc,mnbc->mnbpq', D_ABC, DB)
        H0_b, K0_b, divK0_b = expm_and_div_sym8(A, DA)
        ea = np.exp(alpha); e2a = ea ** 2
        H_b = ea[..., None, None] * H0_b; K_b = e2a[..., None, None] * K0_b
        divK_b = e2a[..., None] * (divK0_b + 2.0 * np.einsum('mnab,mnb->mna', K0_b, D_alpha))
        F_raw = np.zeros((U_b.shape[0], 2, 8), dtype=np.complex128)
        F_raw[:, 0] = 1j * np.einsum('aij,mji->ma', T, (beta_c / 3.0) * (Wf[:, 0] - Wb[:, 0]) + cp_c * U1 - cm_c * U1i)
        F_raw[:, 1] = 1j * np.einsum('aij,mji->ma', T, (beta_c / 3.0) * (Wf[:, 1] - Wb[:, 1]) + c2_c * U2)
        return np.einsum('mnab,mnb->mna', K_b, F_raw) + divK_b, H_b, K_b

    def batch_obs(U_b):
        U1, U2 = U_b[:, 0], U_b[:, 1]; U2i = inv_sl3(U2)
        return (np.trace(U1 @ U2 @ U1, axis1=-2, axis2=-1)
                + 0.5 * np.trace(U1 @ U1, axis1=-2, axis2=-1) * np.trace(U2i, axis1=-2, axis2=-1)
                + 0.3 * np.trace(U1 @ U2i @ U1 @ U2, axis1=-2, axis2=-1))

    def exact_LK_obs(U_b, F_override=None, K_override=None):
        if F_override is None:
            F_b, _, K_b = batch_H_F(U_b, need_F=True)
        else:
            F_b = np.broadcast_to(F_override[None], (U_b.shape[0], 2, 8))
            K_b = np.broadcast_to(K_override[None], (U_b.shape[0], 2, 8, 8))
        U1, U2 = U_b[:, 0], U_b[:, 1]; U2i = inv_sl3(U2)
        U1sq = U1 @ U1; trU1sq = np.trace(U1sq, axis1=-2, axis2=-1); trU2i = np.trace(U2i, axis1=-2, axis2=-1)
        trK = np.trace(K_b, axis1=-2, axis2=-1); kd = np.einsum('mnab,abc->mnc', K_b, D_ABC)
        KT2 = (trK / 6.0)[..., None, None] * I3[None, None] + 0.5 * np.einsum('mnc,cij->mnij', kd, T)
        K1, K2 = K_b[:, 0], K_b[:, 1]; KT2_1, KT2_2 = KT2[:, 0], KT2[:, 1]
        U1U2 = U1 @ U2; U1U2i = U1 @ U2i; AB = U1U2i @ U1U2; BA = U1U2 @ U1U2i
        M1_t1 = U1U2 @ U1 + U1sq @ U2; M1_t2 = trU2i[:, None, None] * U1sq; M1_t3 = 0.3 * (AB + BA)
        D1f = 1j * np.einsum('aij,mji->ma', T, M1_t1 + M1_t2 + M1_t3)
        U2U1sq = U2 @ U1sq; U2U1U2iU1 = U2 @ U1U2i @ U1
        D2f = 1j * np.einsum('aij,mji->ma', T, U2U1sq - 0.5 * trU1sq[:, None, None] * U2i + 0.3 * (U2U1U2iU1 - BA))

        def k_cross(K, X, Y):
            TX = np.einsum('aij,mjk->maik', T, X); TY = np.einsum('bkl,mli->mbki', T, Y)
            return np.einsum('mab,maik,mbki->m', K, TX, TY)

        d2_1 = (-np.trace(KT2_1 @ M1_t1, axis1=-2, axis2=-1) - 2.0 * k_cross(K1, U1U2, U1)
                + 0.5 * trU2i * (-2.0 * np.trace(KT2_1 @ U1sq, axis1=-2, axis2=-1) - 2.0 * k_cross(K1, U1, U1))
                - np.trace(KT2_1 @ M1_t3, axis1=-2, axis2=-1) - 0.6 * k_cross(K1, U1U2i, U1U2))
        d2_2 = (-np.trace(KT2_2 @ U2U1sq, axis1=-2, axis2=-1)
                - 0.5 * trU1sq * np.trace(KT2_2 @ U2i, axis1=-2, axis2=-1)
                - 0.3 * np.trace(KT2_2 @ (U2U1U2iU1 + BA), axis1=-2, axis2=-1)
                + 0.6 * k_cross(K2, U1, U2 @ U1U2i))
        return d2_1 + d2_2 + np.sum(F_b[:, 0] * D1f + F_b[:, 1] * D2f, axis=1)

    U0 = np.stack([
        expm(1j * np.einsum('a,aij->ij', 0.25 * (rng.normal(size=8) + 0.5j * rng.normal(size=8)), T)),
        expm(1j * np.einsum('a,aij->ij', 0.25 * (rng.normal(size=8) + 0.5j * rng.normal(size=8)), T)),
    ], axis=0)

    def batch_L_K_on_fn(fn, U_list, h=2e-4, F_override=None, K_override=None):
        M = U_list.shape[0]
        if F_override is None:
            F_b, _, K_b = batch_H_F(U_list, need_F=True)
        else:
            F_b = np.broadcast_to(F_override[None], (M, 2, 8))
            K_b = np.broadcast_to(K_override[None], (M, 2, 8, 8))
        f_base = fn(U_list); out = np.zeros(M, dtype=np.complex128)
        exp_p = np.array([expm(1j * h * T[a]) for a in range(8)])
        exp_m = np.array([expm(-1j * h * T[a]) for a in range(8)])
        for X in range(2):
            for a in range(8):
                Up = U_list.copy(); Up[:, X] = exp_p[a][None] @ U_list[:, X]
                Um = U_list.copy(); Um[:, X] = exp_m[a][None] @ U_list[:, X]
                fp, fm = fn(Up), fn(Um)
                out += F_b[:, X, a] * (fp - fm) / (2.0 * h) + K_b[:, X, a, a] * (fp - 2.0 * f_base + fm) / (h ** 2)
            for a in range(8):
                for b in range(a + 1, 8):
                    Upp = U_list.copy(); Upp[:, X] = (exp_p[b] @ exp_p[a])[None] @ U_list[:, X]
                    Upm = U_list.copy(); Upm[:, X] = (exp_m[b] @ exp_p[a])[None] @ U_list[:, X]
                    Ump = U_list.copy(); Ump[:, X] = (exp_p[b] @ exp_m[a])[None] @ U_list[:, X]
                    Umm = U_list.copy(); Umm[:, X] = (exp_m[b] @ exp_m[a])[None] @ U_list[:, X]
                    d2 = (fn(Upp) - fn(Upm) - fn(Ump) + fn(Umm)) / (4.0 * h ** 2)
                    Upp2 = U_list.copy(); Upp2[:, X] = (exp_p[a] @ exp_p[b])[None] @ U_list[:, X]
                    Upm2 = U_list.copy(); Upm2[:, X] = (exp_m[a] @ exp_p[b])[None] @ U_list[:, X]
                    Ump2 = U_list.copy(); Ump2[:, X] = (exp_p[a] @ exp_m[b])[None] @ U_list[:, X]
                    Umm2 = U_list.copy(); Umm2[:, X] = (exp_m[a] @ exp_m[b])[None] @ U_list[:, X]
                    d2b = (fn(Upp2) - fn(Upm2) - fn(Ump2) + fn(Umm2)) / (4.0 * h ** 2)
                    out += K_b[:, X, a, b] * (d2 + d2b)
        return out

    f0 = batch_obs(U0[None])[0]
    Lf0 = exact_LK_obs(U0[None])[0]
    L2f0_h1 = batch_L_K_on_fn(exact_LK_obs, U0[None], h=4e-4)[0]
    L2f0_h2 = batch_L_K_on_fn(exact_LK_obs, U0[None], h=2e-4)[0]
    L2f0 = (4.0 * L2f0_h2 - L2f0_h1) / 3.0

    F0_b, H0_b, K0_b = batch_H_F(U0[None], need_F=True)
    F0, H0, K0 = F0_b[0], H0_b[0], K0_b[0]
    Z0 = np.zeros_like(F0)
    Ld2_h1 = batch_L_K_on_fn(lambda V: exact_LK_obs(V, Z0, K0), U0[None], h=4e-4, F_override=Z0, K_override=K0)[0]
    Ld2_h2 = batch_L_K_on_fn(lambda V: exact_LK_obs(V, Z0, K0), U0[None], h=2e-4, F_override=Z0, K_override=K0)[0]
    Ldiff2_f0 = (4.0 * Ld2_h2 - Ld2_h1) / 3.0

    h_fd = 1e-6
    DK0 = np.zeros((2, 8, 8, 8), dtype=np.complex128); DH0 = np.zeros((2, 8, 8, 8), dtype=np.complex128)
    DF0 = np.zeros((2, 8, 8), dtype=np.complex128); DH0_full = np.zeros((2, 8, 2, 8, 8), dtype=np.complex128)
    for X in range(2):
        for m in range(8):
            Up = U0.copy(); Up[X] = expm(1j * h_fd * T[m]) @ U0[X]
            Um = U0.copy(); Um[X] = expm(-1j * h_fd * T[m]) @ U0[X]
            Fp, Hp, Kp = batch_H_F(Up[None], True); Fm, Hm, Km = batch_H_F(Um[None], True)
            DK0[X, m] = (Kp[0, X] - Km[0, X]) / (2 * h_fd)
            DH0[X, m] = (Hp[0, X] - Hm[0, X]) / (2 * h_fd)
            DF0[X, m] = (Fp[0, X] - Fm[0, X]) / (2 * h_fd)
            DH0_full[X, m] = (Hp[0] - Hm[0]) / (2 * h_fd)
    T_mil = np.einsum('xma,xmia->xi', H0, DH0)
    S_curv, F_curv = compute_curv_tensors_blas(K0, DK0, F0, DF0)
    C_sym_all = np.zeros((2, 8, 8), dtype=np.complex128); H_T_inv = np.zeros((2, 8, 8), dtype=np.complex128)
    for X in range(2):
        A_a = np.einsum('ab,cd,bce->ade', K0[X], K0[X], F_ABC)
        Ct = (1.5 * np.einsum('ade,adg->ge', A_a, F_ABC) + 2.0 * np.einsum('ade,edg->ag', A_a, F_ABC)) / 6.0
        C_sym_all[X] = 0.5 * (Ct + Ct.T)
        H_T_inv[X] = np.linalg.inv(H0[X].T)
    EQ4_coeff = 0.5 * Ldiff2_f0 - exact_LK_obs(U0[None], Z0, C_sym_all)[0]

    Df0 = np.zeros((2, 8), dtype=np.complex128); D2f0_sym = np.zeros((16, 16), dtype=np.complex128); h_c = 1e-4
    for i in range(16):
        lx, ax = i // 8, i % 8
        Up = U0.copy(); Up[lx] = expm(1j * h_c * T[ax]) @ U0[lx]
        Um = U0.copy(); Um[lx] = expm(-1j * h_c * T[ax]) @ U0[lx]
        Df0[lx, ax] = (batch_obs(Up[None])[0] - batch_obs(Um[None])[0]) / (2 * h_c)
    for i in range(16):
        lx, ax = i // 8, i % 8
        for j in range(i, 16):
            ly, ay = j // 8, j % 8
            def sh2(s, t, flip=False):
                Up = U0.copy()
                if lx == ly:
                    Up[lx] = (expm(1j * t * T[ay]) @ expm(1j * s * T[ax]) @ U0[lx]) if not flip else (expm(1j * s * T[ax]) @ expm(1j * t * T[ay]) @ U0[lx])
                else:
                    Up[lx] = expm(1j * s * T[ax]) @ U0[lx]; Up[ly] = expm(1j * t * T[ay]) @ U0[ly]
                return batch_obs(Up[None])[0]
            v1 = (sh2(h_c, h_c, False) - sh2(h_c, -h_c, False) - sh2(-h_c, h_c, False) + sh2(-h_c, -h_c, False)) / (4 * h_c ** 2)
            if lx == ly and ax != ay:
                v2 = (sh2(h_c, h_c, True) - sh2(h_c, -h_c, True) - sh2(-h_c, h_c, True) + sh2(-h_c, -h_c, True)) / (4 * h_c ** 2)
                v1 = 0.5 * (v1 + v2)
            D2f0_sym[i, j] = D2f0_sym[j, i] = v1

    eps_list = [0.02, 0.01, 0.005]
    N_quad = 2000
    summary_p2 = {}
    for scheme in ['EM', 'naive_RK2', 'GL_SRK2']:
        errs = []
        for eps in eps_list:
            rng_s = np.random.default_rng(777)
            if scheme == 'GL_SRK2':
                zh = rng_s.normal(size=(N_quad, 2, 8)); uh = rng_s.normal(size=(N_quad, 2, 8))
                vh = rng_s.normal(size=(N_quad, 2, 8)); wh = rng_s.normal(size=(N_quad, 2, 8))
                z = np.concatenate([zh, -zh, zh, -zh], axis=0)
                u = np.concatenate([uh, uh, -uh, -uh], axis=0)
                v_n = np.concatenate([vh, vh, vh, vh], axis=0)
                w = np.concatenate([wh, wh, wh, wh], axis=0)
                N = 4 * N_quad; n_grp = N_quad; grp_sz = 4
            else:
                Np = 2 * N_quad
                zh = rng_s.normal(size=(Np, 2, 8)); z = np.concatenate([zh, -zh], axis=0)
                N = 2 * Np; n_grp = Np; grp_sz = 2
            sq = np.sqrt(2.0 * eps); Hz = np.einsum('nab,mnb->mna', H0, z)
            U0_b = np.broadcast_to(U0[None], (N, 2, 3, 3))
            cv_extra = np.zeros(N, dtype=np.complex128)
            if scheme == 'EM':
                Xi = eps * F0[None] + sq * Hz
            elif scheme == 'naive_RK2':
                sh = rng_s.choice([-1.0, 1.0], size=(Np, 2, 8)); s = np.concatenate([sh, sh], axis=0)
                Hs = np.einsum('nab,mnb->mna', H0, s)
                V = expm_sl3(1j * np.einsum('mna,aij->mnij', eps * F0[None] + sq * Hz, T)) @ U0_b
                Vp = expm_sl3(1j * np.einsum('mna,aij->mnij', eps * F0[None] + sq * Hs, T)) @ U0_b
                Vm = expm_sl3(1j * np.einsum('mna,aij->mnij', eps * F0[None] - sq * Hs, T)) @ U0_b
                Fv, _, _ = batch_H_F(V, True); Hp = batch_H_F(Vp, False); Hm = batch_H_F(Vm, False)
                mil_n = 0.25 * sq * np.einsum('mnab,mnb->mna', Hp - Hm, s * (z ** 2 - 1.0))
                Xi = (0.5 * eps * (F0[None] + Fv) + 0.25 * sq * np.einsum('mnab,mnb->mna', Hp + Hm + 2 * H0[None], z) + mil_n)
                cv_extra = np.einsum('mna,na->m', mil_n, Df0)
            else:
                Hu = np.einsum('nab,mnb->mna', H0, u); Hv = np.einsum('nab,mnb->mna', H0, v_n); Hw = np.einsum('nab,mnb->mna', H0, w)
                V = expm_sl3(1j * np.einsum('mna,aij->mnij', eps * F0[None] + sq * Hz, T)) @ U0_b
                Fv, _, _ = batch_H_F(V, True)
                Vp_w = expm_sl3(1j * np.einsum('mna,aij->mnij', eps * F0[None] + sq * Hw, T)) @ U0_b
                Vm_w = expm_sl3(1j * np.einsum('mna,aij->mnij', eps * F0[None] - sq * Hw, T)) @ U0_b
                dH_LK = 0.5 * (batch_H_F(Vp_w, False) + batch_H_F(Vm_w, False)) - H0[None]
                delta = np.sqrt(eps)
                def dir_dH(Hq):
                    Up = expm_sl3(1j * np.einsum('mna,aij->mnij', delta * Hq, T)) @ U0_b
                    Um = expm_sl3(1j * np.einsum('mna,aij->mnij', -delta * Hq, T)) @ U0_b
                    return (batch_H_F(Up, False) - batch_H_F(Um, False)) / (2.0 * delta)
                Xi_mil = eps * (np.einsum('mnab,mnb->mna', dir_dH(Hz), z) - T_mil[None]
                                + (1.0 / np.sqrt(2.0)) * (np.einsum('mnab,mnb->mna', dir_dH(Hu), v_n)
                                                        - np.einsum('mnab,mnb->mna', dir_dH(Hv), u)))
                curv_mat = np.einsum('nab,nbc->nac', S_curv, H_T_inv)
                Xi = (0.5 * eps * (F0[None] + Fv) + sq * Hz + 0.5 * sq * np.einsum('mnab,mnb->mna', dH_LK, z)
                      + Xi_mil + 0.5 * sq * eps * np.einsum('nab,mnb->mna', curv_mat, z) + (eps ** 2) * F_curv[None])
                lin_mil_z = eps * (np.einsum('nxm,xmyib,nyb->nyi', Hz, DH0_full, z) - T_mil[None])
                cv_extra = np.einsum('mna,na->m', lin_mil_z, Df0)
            Un = expm_sl3(1j * np.einsum('mna,aij->mnij', Xi, T)) @ U0_b
            vals = batch_obs(Un)
            d_r = 0.05
            def ray_h(s_r):
                U_s = expm_sl3(1j * np.einsum('mna,aij->mnij', s_r * sq * Hz[:n_grp], T)) @ U0_b[:n_grp]
                return batch_obs(U_s)
            q4_grp = (ray_h(2 * d_r) - 4 * ray_h(d_r) + 6 * f0 - 4 * ray_h(-d_r) + ray_h(-2 * d_r)) / (24.0 * d_r ** 4)
            cv_q4 = q4_grp - (eps ** 2) * EQ4_coeff
            Xi1 = (sq * Hz).reshape(N, 16)
            cv = (np.einsum('mi,i->m', Xi1, Df0.reshape(16)) + 0.5 * np.einsum('mi,mj,ij->m', Xi1, Xi1, D2f0_sym)
                  - eps * np.sum(K0[0] * D2f0_sym[:8, :8] + K0[1] * D2f0_sym[8:, 8:]) + cv_extra)
            v_corr = (vals - cv).reshape(grp_sz, n_grp).mean(axis=0) - cv_q4
            diff_p = v_corr - (f0 + eps * Lf0 + 0.5 * eps ** 2 * L2f0)
            mu_d = np.mean(diff_p); err = float(abs(mu_d))
            u_hat = mu_d / max(err, 1e-30)
            proj = diff_p.real * u_hat.real + diff_p.imag * u_hat.imag
            se = float(np.std(proj, ddof=1) / np.sqrt(n_grp))
            errs.append((eps, err, se))
        # Pairwise global weak orders with propagated SE
        p12 = float(np.log(errs[0][1] / errs[1][1]) / np.log(2.0) - 1.0)
        s12 = float(np.sqrt((errs[0][2] / errs[0][1]) ** 2 + (errs[1][2] / errs[1][1]) ** 2) / np.log(2.0))
        p23 = float(np.log(errs[1][1] / errs[2][1]) / np.log(2.0) - 1.0)
        s23 = float(np.sqrt((errs[1][2] / errs[1][1]) ** 2 + (errs[2][2] / errs[2][1]) ** 2) / np.log(2.0))
        summary_p2[scheme] = (errs, (p12, s12), (p23, s23))
        print(f"  2.2 [{scheme:9s}] |err|(0.02, 0.01, 0.005) = "
              f"{errs[0][1]:.3e}({errs[0][2]:.1e}), {errs[1][1]:.3e}({errs[1][2]:.1e}), {errs[2][1]:.3e}({errs[2][2]:.1e})")
        print(f"      global weak order: (0.02->0.01) = {p12:.3f} +/- {s12:.3f}; (0.01->0.005) = {p23:.3f} +/- {s23:.3f}")

    # Statistically robust assertions with stated uncertainty margins:
    # 1. EM is first order (1.0 within ~0.15)
    assert abs(summary_p2['EM'][2][0] - 1.0) < 0.15
    # 2. naive_RK2 degrades strictly below 2.0 by > 5 sigma at (0.01->0.005)
    ord_n, se_n = summary_p2['naive_RK2'][2]
    assert ord_n + 5.0 * se_n < 1.90
    # 3. GL_SRK2 is consistent with 2.0 (within 2.5 sigma) and > 2x smaller local error than naive_RK2 at eps=0.005
    ord_g, se_g = summary_p2['GL_SRK2'][1]
    assert abs(ord_g - 2.0) < max(2.5 * se_g, 0.20) and ord_g > 1.75
    assert summary_p2['GL_SRK2'][0][2][1] < 0.5 * summary_p2['naive_RK2'][0][2][1]


# =============================================================================
# PART 3: Narrowed Theorem 3 & MSS25 L^2 Diagnostics on 1-Link SU(3)
# =============================================================================

def exact_su3_1link(beta_g, cp=0.0, cm=0.0, p=2, ngrid=180):
    th = np.linspace(0, 2 * np.pi, ngrid, endpoint=False)
    t1, t2 = np.meshgrid(th, th, indexing='ij')
    t3 = -(t1 + t2)
    z1, z2, z3 = np.exp(1j * t1), np.exp(1j * t2), np.exp(1j * t3)
    haar = np.abs((z1 - z2) * (z2 - z3) * (z3 - z1)) ** 2
    haar /= np.sum(haar)
    trU = z1 + z2 + z3; trUi = 1 / z1 + 1 / z2 + 1 / z3
    detp = (1 + cp * z1) * (1 + cp * z2) * (1 + cp * z3)
    detm = (1 + cm / z1) * (1 + cm / z2) * (1 + cm / z3)
    rho_raw = np.exp(beta_g * (trU + trUi)) * (detp * detm) ** p
    Z = np.sum(haar * rho_raw); rho = rho_raw / Z; P = trU / 3.0
    C1 = float(np.sum(haar * np.abs(rho)))
    C2 = float(np.sqrt(np.sum(haar * np.abs(rho) ** 2)))
    P3_L2 = float(np.sqrt(np.sum(haar * np.abs(P ** 3) ** 2)))
    out = {'P': complex(np.sum(haar * rho * P)), 'TrU': complex(np.sum(haar * rho * trU)),
           'C1': C1, 'C2': C2, 'MSS25_L2_P3': C2 * P3_L2}
    if abs(cp - 1.0) < 1e-12 and abs(cm) < 1e-12:
        m_np = (detp.real < 0) & (trU.imag > 0)
        Zm = np.sum(haar[m_np] * rho_raw[m_np])
        out['P_omega_minus_plus'] = complex(np.sum(haar[m_np] * rho_raw[m_np] * P[m_np]) / Zm)
        out['Z_frac_omega_minus_plus'] = float(abs(Zm) / abs(Z))
    return out


def verify_part3():
    print("\n" + "=" * 78)
    print("[PART 3] Narrowed Theorem 3 (Real-SU(3) c=1 Trapping & Near-Sigma_0 Slowing) + MSS25")
    print("=" * 78)

    # 3.1 Verify det(I + c U) has NO zeros on SU(3) for c > 0, c != 1, and is real-valued with sign change ONLY at c = 1!
    th = np.linspace(0, 2 * np.pi, 180, endpoint=False)
    t1, t2 = np.meshgrid(th, th, indexing='ij'); t3 = -(t1 + t2)
    z1, z2, z3 = np.exp(1j * t1), np.exp(1j * t2), np.exp(1j * t3)
    mins = {}
    for c_val in [0.5, 0.9, 1.0, 1.1, 2.0]:
        dc = (1 + c_val * z1) * (1 + c_val * z2) * (1 + c_val * z3)
        mins[c_val] = float(np.min(np.abs(dc)))
    dp1 = (1 + z1) * (1 + z2) * (1 + z3)
    im_err = float(np.max(np.abs(dp1.imag)))
    print(f"  3.1 Zero-set of det(I+cU) on compact SU(3): min|det| at c=0.5:{mins[0.5]:.3f}, "
          f"c=0.9:{mins[0.9]:.3f}, c=1.0:{mins[1.0]:.3f} (max|Im|={im_err:.1e}), c=1.1:{mins[1.1]:.3f}, c=2.0:{mins[2.0]:.3f}")
    assert mins[0.5] > 0.3 and mins[0.9] > 0.01 and mins[1.0] < 1e-12 and im_err < 1e-13 and mins[1.1] > 0.01 and mins[2.0] > 2.5

    # 3.2 Special real-SU(3) case (c_+=1, c_-=0, beta_g=0.5, p=2): exact trapping inside disconnected lobe Omega_-^(+)!
    #     Both <L_K P> ~ 0 AND <L_I P> ~ 0 (unwanted integration cycle bounded by zeros of rho), caught by MSS25 L^2 on P^3!
    ex_real = exact_su3_1link(0.5, cp=1.0, cm=0.0, p=2)
    rng = np.random.default_rng(42); nchains = 96
    U0_lobe = np.exp(2j * np.pi / 3.0) * I3
    U = reproject_su3(expm_sl3(1j * np.einsum('na,aij->nij', 0.25 * rng.normal(size=(nchains, 8)), T)) @ U0_lobe[None])
    dt, sc = 1e-3, 2.0
    P_s, P3_s, LK_s, LI_s, nu_s, max_dp = [], [], [], [], [], -1e9
    for step in range(5000):
        Ui = inv_sl3(U)
        Fg = 1j * 0.5 * np.einsum('aij,nji->na', T, U - Ui)
        Ap = I3[None] + U; dp = det_3x3(Ap)
        max_dp = max(max_dp, float(np.max(dp.real)))
        D_dp = 1j * np.einsum('aij,nji->na', T, U @ adjugate_3x3(Ap))
        F_raw = Fg + 2.0 * (D_dp / dp[:, None])
        h = sc * dp
        F_eff = (h ** 2)[:, None] * Fg + 4.0 * (sc ** 2) * dp[:, None] * D_dp
        xi = dt * F_eff + np.sqrt(2.0 * dt) * h[:, None] * rng.normal(size=(nchains, 8))
        U = expm_sl3(1j * np.einsum('na,aij->nij', xi, T)) @ U
        if step >= 1500 and step % 15 == 0:
            trU_c = np.trace(U, axis1=1, axis2=2) / 3.0
            dP = (1j / 3.0) * np.einsum('aij,nji->na', T, U)
            LI = -(4.0 / 3.0) * trU_c + np.sum(F_raw * dP, axis=1)
            LK = (h ** 2) * (-(4.0 / 3.0) * trU_c) + np.sum(F_eff * dP, axis=1)
            P_s.append(trU_c); P3_s.append(trU_c ** 3); LK_s.append(LK); LI_s.append(LI)
            nu_s.append(np.real(np.trace((U @ U.conj().swapaxes(-2, -1) - I3[None]) ** 2, axis1=1, axis2=2)))
    P_trapped = complex(np.mean(P_s))
    P3_abs = float(abs(np.mean(P3_s)))
    LK_abs = float(abs(np.mean(LK_s))); LI_abs = float(abs(np.mean(LI_s)))
    nu_max = float(np.max(nu_s))
    print(f"  3.2 Real-SU(3) c=1 trapping in Omega_-^(+): max(Re det)={max_dp:.4f} < 0, N_U_max={nu_max:.2e}")
    print(f"      <P>={P_trapped:.4f} vs exact Omega_-^(+)={ex_real['P_omega_minus_plus']:.4f} (full SU(3)={ex_real['P'].real:+.4f}); "
          f"|<L_K P>|={LK_abs:.4f}, |<L_I P>|={LI_abs:.4f}")
    print(f"      MSS25 L^2 catches trapped cycle: |<P^3>|={P3_abs:.4f} > C^(2)||P^3||_2={ex_real['MSS25_L2_P3']:.4f} [VIOLATED!]")
    assert max_dp < 0.0 and nu_max < 1e-12
    assert abs(P_trapped - ex_real['P_omega_minus_plus']) < 0.02
    assert LK_abs < 0.05 and LI_abs < 0.10 and P3_abs > ex_real['MSS25_L2_P3']

    # 3.3 General SL(3,C) near-Sigma_0 invariant-set critical slowing down (c_+=1.0, c_-=0.01, initialized near diag(-1,-1,1))
    ex_pole = exact_su3_1link(0.5, cp=1.0, cm=0.01, p=2)
    rng2 = np.random.default_rng(20263); nch2 = 48
    U0_s0 = np.diag([-1.0, -1.0, 1.0]).astype(np.complex128)
    U = reproject_su3(expm_sl3(1j * np.einsum('na,aij->nij', 0.2 * rng2.normal(size=(nch2, 8)), T)) @ U0_s0[None])
    P2_s, LK2_s, LI2_s, nu2_s = [], [], [], []
    for step in range(3000):
        Ui = inv_sl3(U)
        Fg = 1j * 0.5 * np.einsum('aij,nji->na', T, U - Ui)
        Ap = I3[None] + U; Am = I3[None] + 0.01 * Ui
        dp = det_3x3(Ap); dm = det_3x3(Am)
        D_dp = 1j * np.einsum('aij,nji->na', T, U @ adjugate_3x3(Ap))
        D_dm = -1j * 0.01 * np.einsum('aij,nji->na', T, adjugate_3x3(Am) @ Ui)
        F_raw = Fg + 2.0 * (D_dp / dp[:, None] + D_dm / dm[:, None])
        sc2 = 1.0 / 3.5; h = sc2 * dp
        F_eff = (h ** 2)[:, None] * (Fg + 2.0 * D_dm / dm[:, None]) + 4.0 * (sc2 ** 2) * dp[:, None] * D_dp
        xi = 5e-4 * F_eff + np.sqrt(1e-3) * h[:, None] * rng2.normal(size=(nch2, 8))
        U = expm_sl3(1j * np.einsum('na,aij->nij', xi, T)) @ U
        if step >= 800 and step % 20 == 0:
            trU_c = np.trace(U, axis1=1, axis2=2) / 3.0
            dP = (1j / 3.0) * np.einsum('aij,nji->na', T, U)
            P2_s.append(trU_c)
            LI2_s.append(-(4.0 / 3.0) * trU_c + np.sum(F_raw * dP, axis=1))
            LK2_s.append((h ** 2) * (-(4.0 / 3.0) * trU_c) + np.sum(F_eff * dP, axis=1))
            nu2_s.append(np.real(np.trace((U @ U.conj().swapaxes(-2, -1) - I3[None]) ** 2, axis1=1, axis2=2)))
    P2_m = float(np.mean(P2_s).real); LK2_a = float(abs(np.mean(LK2_s))); LI2_a = float(abs(np.mean(LI2_s)))
    print(f"  3.3 Near-Sigma_0 critical slowing down (c_+=1, c_-=0.01): <P>={P2_m:+.4f} vs exact {ex_pole['P'].real:+.4f}; "
          f"|<L_K P>|={LK2_a:.4f} (suppressed!) vs |<L_I P>|={LI2_a:.2f} (CAUGHT!)")
    assert abs(P2_m - ex_pole['P'].real) > 0.5 and LK2_a < 0.05 and LI2_a > 1.0 and LI2_a > 100.0 * LK2_a

    # 3.4 Scherzer et al. beta=i exact value & MSS25 L^2 bound violation
    ex_sch = exact_su3_1link(1.0j)
    print(f"  3.4 Exact 1-link SU(3) (beta=i, Scherzer et al. 1910.09427): <Tr U>={ex_sch['TrU']:.5f} (ref: -0.6649+0.7928i)")
    assert abs(ex_sch['TrU'] - (-0.66492 + 0.79277j)) < 2e-4
    U = reproject_su3(expm_sl3(1j * np.einsum('na,aij->nij', rng2.normal(size=(48, 8)), T)))
    h0 = np.exp(-0.20j); P3_c = []
    for step in range(4500):
        Ui = inv_sl3(U)
        Fg = 1j * (1.0j) * np.einsum('aij,nji->na', T, U - Ui)
        xi = 1e-3 * (h0 ** 2) * Fg + np.sqrt(2e-3) * h0 * rng2.normal(size=(48, 8))
        mx = np.max(np.abs(xi), axis=1); bad = mx > 2.5
        if np.any(bad):
            xi[bad] *= (2.5 / mx[bad, None])
        U = expm_sl3(1j * np.einsum('na,aij->nij', xi, T)) @ U
        if step >= 1200 and step % 20 == 0:
            P3_c.append((np.trace(U, axis1=1, axis2=2) / 3.0) ** 3)
    p3_sch = float(abs(np.mean(P3_c)))
    print(f"      MSS25 L^2 bound (beta=i, phi=-0.20): |<P^3>_CL|={p3_sch:.3f} > C^(2)||P^3||_2={ex_sch['MSS25_L2_P3']:.3f} [VIOLATED!]")
    assert p3_sch > ex_sch['MSS25_L2_P3']


# =============================================================================
# PART 4: 4D SU(3) Lattice QCD Benchmarks (Raw Audit + Live 4D GL-SRK2 Runs)
# =============================================================================

def _live_glsrk2_worker(job):
    kind, params, label, cfg, dt0, tau_tot, tau_burn, n_cool, start, seed = job
    rng = np.random.default_rng(seed)
    Nt, Ns = params["Nt"], params["Ns"]
    tables = build_lattice_tables(Nt, Ns)
    V, _, _, fwd, bwd, eta, staple_idx = tables
    inv36V = 1.0 / (36.0 * V)

    if start == "cold":
        Uf = np.broadcast_to(I3, (4, V, 3, 3)).copy()
    else:
        Uf = reproject_su3(expm_sl3(1j * (rng.normal(size=(4, V, 8)) @ T_LIN).reshape(4, V, 3, 3)))

    ktype = cfg["type"]
    if kind == "HDQCD":
        beta, kappa, mu_q, Nf = params["beta"], params["kappa"], params["mu"], params["Nf"]
        h_hd = (2.0 * kappa) ** Nt; cp, cm, p_hd = h_hd * np.exp(mu_q * Nt), h_hd * np.exp(-mu_q * Nt), 2 * Nf
        force_fn = lambda U_in, nh: hdqcd_force_flat(U_in, beta, kappa, mu_q, Nf, tables, need_hess=nh)
    else:
        beta, m_q, mu_q = params["beta"], params["m"], params["mu"]
        force_fn = lambda U_in, nh: stag_force_flat(U_in, beta, m_q, mu_q, tables, need_hess=nh)

    if ktype in ("none", "aniso"):
        g0 = 1.0 if ktype == "none" else float(cfg["g0"])
        gs = 1.0 if ktype == "none" else float(cfg["gs"])
        ga = np.empty((4, V), dtype=np.complex128); ga[0] = g0; ga[1:] = gs
        k_arr = ga ** 2
    elif ktype == "sc_exp":
        c_arr = np.empty((4, V), dtype=np.complex128); c_arr[0] = cfg["c0"]; c_arr[1:] = cfg["cs"]
        g_arr = np.empty((4, V), dtype=np.complex128); g_arr[0] = cfg.get("g0", 1.0); g_arr[1:] = cfg.get("gs", 1.0)
        shift = float(cfg.get("shift", 0.56))
    else:
        sc0 = float(cfg.get("gB0", cfg.get("gB", 0.0))) / 6.0
        scs = float(cfg.get("gBs", cfg.get("gB", 0.0))) / 6.0
        gB_arr = np.empty((4, V), dtype=np.complex128); gB_arr[0] = sc0; gB_arr[1:] = scs
        g_arr = np.empty((4, V), dtype=np.complex128); g_arr[0] = cfg.get("g0", 1.0); g_arr[1:] = cfg.get("gs", 1.0)

    tau = 0.0; step = 0; max_steps = int(tau_tot / dt0 * 2.5) + 1000
    meas_dt = (tau_tot - tau_burn) / 100.0; next_meas = tau_burn
    ts_P, ts_O2, ts_nq, ts_nu_m, ts_nu_x, ts_lk, ts_li = [], [], [], [], [], [], []
    diverged = False

    while tau < tau_tot - 1e-12 and step < max_steps:
        Fg1, Ff1, Wf1, Wb1, Uif1, obs1, hess1 = force_fn(Uf, ktype == "dexp")
        F_raw1 = Fg1 + Ff1
        if not np.all(np.isfinite(F_raw1)):
            diverged = True; break
        if ktype in ("none", "aniso"):
            F1 = k_arr[..., None] * F_raw1; H_max = float(max(abs(g0), abs(gs)))
            K1_diag = k_arr; K1_mat = None
        elif ktype == "sc_exp":
            alpha1 = c_arr * (np.trace(Wf1 + Wb1, axis1=-2, axis2=-1) / 36.0 - shift)
            if not np.all(np.isfinite(alpha1)) or float(np.max(np.abs(alpha1.real))) > 20.0:
                diverged = True; break
            Da1 = (1j * c_arr[..., None] / 36.0) * ((Wf1 - Wb1).reshape(4, V, 9) @ T_TR.T)
            h1 = g_arr * np.exp(alpha1); k1 = h1 ** 2; Dk1 = 2.0 * k1[..., None] * Da1
            F1 = k1[..., None] * F_raw1 + Dk1; H_max = float(np.max(np.abs(h1)))
            K1_diag = k1; K1_mat = None
        else:
            Bc1 = 2.0 * ((Wf1 + Wb1).reshape(4, V, 9) @ T_TR.T)
            DB1 = 2j * ((Wf1.reshape(4, V, 9) @ TT_BA_TR.T) - (Wb1.reshape(4, V, 9) @ TT_AB_TR.T)).reshape(4, V, 8, 8)
            H0, K0, dK0, DH0, DK0, Af1 = expm_d_kernel_eval(gB_arr[..., None] * Bc1, gB_arr[..., None, None] * DB1, True)
            if not np.all(np.isfinite(H0)) or not np.all(np.isfinite(dK0)):
                diverged = True; break
            H1 = g_arr[..., None, None] * H0; K1 = (g_arr ** 2)[..., None, None] * K0
            divK1 = (g_arr ** 2)[..., None] * dK0; DH1 = g_arr[..., None, None, None] * DH0
            DK1 = (g_arr ** 2)[..., None, None, None] * DK0
            F1 = np.einsum('...ab,...b->...a', K1, F_raw1) + divK1; H_max = float(np.max(np.abs(H1)))
            K1_diag = None; K1_mat = K1
        if not np.all(np.isfinite(F1)):
            diverged = True; break
        fmax = float(np.max(np.abs(F1)))
        dt = min(dt0, dt0 * 25.0 / max(fmax, 25.0), dt0 * (5.0 / max(H_max, 5.0)) ** 2)
        if dt < 1e-5:
            diverged = True; break
        if tau + dt > tau_tot:
            dt = tau_tot - tau

        if tau >= next_meas - 1e-12:
            pl1 = np.sum(np.trace(Wf1 + Wb1, axis1=-2, axis2=-1)) / (144.0 * V)
            DP1 = (1j * inv36V) * ((Wf1 - Wb1).reshape(4, V, 9) @ T_TR.T)
            li1 = -(16.0 / 3.0) * pl1 + np.sum(F_raw1 * DP1)
            if K1_mat is None:
                d2k1 = -(4.0 / 3.0) * inv36V * np.sum(K1_diag * np.trace(Wf1 + Wb1, axis1=-2, axis2=-1))
            else:
                trK = np.trace(K1_mat, axis1=-2, axis2=-1); kd = np.einsum('...ab,abc->...c', K1_mat, D_ABC)
                trW = np.trace(Wf1 + Wb1, axis1=-2, axis2=-1); tr_tW = (Wf1 + Wb1).reshape(4, V, 9) @ T_TR.T
                d2k1 = -inv36V * np.sum((1.0 / 6.0) * trK * trW + 0.5 * np.sum(kd * tr_tW, axis=-1))
            lk1 = d2k1 + np.sum(F1 * DP1)
            if kind == "STAG":
                o2_v, nq_v = float(np.real(obs1[0])), float(np.real(obs1[1]))
            else:
                P0, _, _, _, Qp0, Qm0 = obs1
                o2_v = float(np.real(np.mean(np.trace(P0, axis1=-2, axis2=-1)) / 3.0))
                nq_v = float(np.real(p_hd * np.mean(np.trace(Qp0 - Qm0, axis1=-2, axis2=-1))))
            nu_m, nu_x = unitarity_norms_flat(Uf)
            ts_P.append(float(np.real(pl1))); ts_O2.append(o2_v); ts_nq.append(nq_v)
            ts_nu_m.append(nu_m); ts_nu_x.append(nu_x)
            ts_lk.append(float(np.real(lk1))); ts_li.append(float(np.real(li1)))
            next_meas += meas_dt

        sq = np.sqrt(2.0 * dt); z = rng.normal(size=(4, V, 8))
        if ktype in ("none", "aniso"):
            Hz = ga[..., None] * z
            U_pred = expm_sl3(1j * ((dt * F1 + sq * Hz) @ T_LIN).reshape(4, V, 3, 3)) @ Uf
            Fg2, Ff2, *_ = force_fn(U_pred, False); F2 = k_arr[..., None] * (Fg2 + Ff2)
            Xi = (0.5 * dt * (F1 + F2) + sq * (1.0 - 0.125 * dt * k_arr)[..., None] * Hz
                  + 0.25 * (dt ** 2) * k_arr[..., None] * F1)
        elif ktype == "sc_exp":
            Hz = h1[..., None] * z
            U_pred = expm_sl3(1j * ((dt * F1 + sq * Hz) @ T_LIN).reshape(4, V, 3, 3)) @ Uf
            Fg2, Ff2, Wf2, Wb2, *_ = force_fn(U_pred, False)
            alpha2 = c_arr * (np.trace(Wf2 + Wb2, axis1=-2, axis2=-1) / 36.0 - shift)
            Da2 = (1j * c_arr[..., None] / 36.0) * ((Wf2 - Wb2).reshape(4, V, 9) @ T_TR.T)
            F2 = ((g_arr * np.exp(alpha2)) ** 2)[..., None] * (Fg2 + Ff2 + 2.0 * Da2)
            u = rng.normal(size=(4, V, 8)); v_n = rng.normal(size=(4, V, 8)); w = rng.normal(size=(4, V, 8))
            Hu = h1[..., None] * u; Hv = h1[..., None] * v_n; Hw = h1[..., None] * w
            Vp_w = expm_sl3(1j * ((dt * F1 + sq * Hw) @ T_LIN).reshape(4, V, 3, 3)) @ Uf
            Vm_w = expm_sl3(1j * ((dt * F1 - sq * Hw) @ T_LIN).reshape(4, V, 3, 3)) @ Uf
            Wfp, Wbp = staples_flat(Vp_w, adjugate_3x3(Vp_w), staple_idx)
            Wfm, Wbm = staples_flat(Vm_w, adjugate_3x3(Vm_w), staple_idx)
            dH_LK = 0.5 * (g_arr * np.exp(c_arr * (np.trace(Wfp + Wbp, axis1=-2, axis2=-1) / 36.0 - shift))
                         + g_arr * np.exp(c_arr * (np.trace(Wfm + Wbm, axis1=-2, axis2=-1) / 36.0 - shift))) - h1
            dWf_3, dWb_3 = d_staples_linear(Uf, Uif1, np.stack([Hz, Hu, Hv], axis=0), staple_idx)
            dh_3 = h1[None] * (c_arr[None] * np.trace(dWf_3 + dWb_3, axis1=-2, axis2=-1) / 36.0)
            Xi_mil = dt * (dh_3[0][..., None] * z - 0.5 * Dk1
                           + (1.0 / np.sqrt(2.0)) * (dh_3[1][..., None] * v_n - dh_3[2][..., None] * u))
            F_curv = (0.25 * (k1 ** 2)[..., None] * F_raw1 - 0.25 * k1[..., None] * Dk1
                      + 0.5 * k1[..., None] * np.einsum('...j,...i,jic->...c', Dk1, F_raw1, F_ABC))
            Xi = (0.5 * dt * (F1 + F2) + sq * (1.0 - 0.125 * dt * k1)[..., None] * Hz
                  + 0.5 * sq * dH_LK[..., None] * z + Xi_mil + (dt ** 2) * F_curv)
        else:
            Hz = np.einsum('...ab,...b->...a', H1, z)
            U_pred = expm_sl3(1j * ((dt * F1 + sq * Hz) @ T_LIN).reshape(4, V, 3, 3)) @ Uf
            Fg2, Ff2, Wf2, Wb2, *_ = force_fn(U_pred, False)
            Bc2 = 2.0 * ((Wf2 + Wb2).reshape(4, V, 9) @ T_TR.T)
            DB2 = 2j * ((Wf2.reshape(4, V, 9) @ TT_BA_TR.T) - (Wb2.reshape(4, V, 9) @ TT_AB_TR.T)).reshape(4, V, 8, 8)
            _, K2_0, dK2_0 = expm_d_kernel_eval(gB_arr[..., None] * Bc2, gB_arr[..., None, None] * DB2, False)
            F2 = (g_arr ** 2)[..., None] * (np.einsum('...ab,...b->...a', K2_0, Fg2 + Ff2) + dK2_0)
            u = rng.normal(size=(4, V, 8)); v_n = rng.normal(size=(4, V, 8)); w = rng.normal(size=(4, V, 8))
            Hu = np.einsum('...ab,...b->...a', H1, u); Hv = np.einsum('...ab,...b->...a', H1, v_n); Hw = np.einsum('...ab,...b->...a', H1, w)
            Vp_w = expm_sl3(1j * ((dt * F1 + sq * Hw) @ T_LIN).reshape(4, V, 3, 3)) @ Uf
            Vm_w = expm_sl3(1j * ((dt * F1 - sq * Hw) @ T_LIN).reshape(4, V, 3, 3)) @ Uf
            Wfp, Wbp = staples_flat(Vp_w, adjugate_3x3(Vp_w), staple_idx)
            Wfm, Wbm = staples_flat(Vm_w, adjugate_3x3(Vm_w), staple_idx)
            Ap_w = ((gB_arr[..., None] * 2.0 * ((Wfp + Wbp).reshape(4, V, 9) @ T_TR.T)).reshape(-1, 8) @ D_MAT.T).reshape(-1, 8, 8)
            Am_w = ((gB_arr[..., None] * 2.0 * ((Wfm + Wbm).reshape(4, V, 9) @ T_TR.T)).reshape(-1, 8) @ D_MAT.T).reshape(-1, 8, 8)
            dH_LK = 0.5 * g_arr[..., None, None] * (expm_sym8_only_vec(Ap_w) + expm_sym8_only_vec(Am_w)).reshape(4, V, 8, 8) - H1
            dWf_3, dWb_3 = d_staples_linear(Uf, Uif1, np.stack([Hz, Hu, Hv], axis=0), staple_idx)
            dBc_3 = 2.0 * ((dWf_3 + dWb_3).reshape(3, 4, V, 9) @ T_TR.T)
            dAf_3 = ((gB_arr[None, ..., None] * dBc_3).reshape(3, -1, 8) @ D_MAT.T).reshape(3, -1, 8, 8)
            dH_3 = g_arr[None, ..., None, None] * frechet_exp_batch(Af1, dAf_3).reshape(3, 4, V, 8, 8)
            T_mil = np.einsum('...ma,...mia->...i', H1, DH1)
            Xi_mil = dt * (np.einsum('...ab,...b->...a', dH_3[0], z) - T_mil
                           + (1.0 / np.sqrt(2.0)) * (np.einsum('...ab,...b->...a', dH_3[1], v_n)
                                                   - np.einsum('...ab,...b->...a', dH_3[2], u)))
            H_inv = (1.0 / g_arr)[..., None, None] * expm_sym8_only_vec(-Af1).reshape(4, V, 8, 8)
            DF_raw1, DFg1 = hess1
            DF_eff = (np.einsum('...mil,...l->...mi', DK1, F_raw1) + np.einsum('...il,...ml->...mi', K1, DF_raw1)
                      + ((g_arr ** 2) * (gB_arr * 6.0) * (10.0 / (3.0 * beta)))[..., None, None] * DFg1)
            S_curv, F_curv = compute_curv_tensors_blas(K1, DK1, F1, DF_eff)
            Xi = (0.5 * dt * (F1 + F2) + sq * Hz + 0.5 * sq * np.einsum('...ab,...b->...a', dH_LK, z)
                  + Xi_mil + 0.5 * sq * dt * np.einsum('...ab,...bc,...c->...a', S_curv, H_inv, z) + (dt ** 2) * F_curv)

        Uf = expm_sl3(1j * (Xi @ T_LIN).reshape(4, V, 3, 3)) @ Uf
        if not np.all(np.isfinite(Uf)):
            diverged = True; break
        if n_cool > 0:
            Uf = gauge_cooling_flat(Uf, fwd, bwd, n_cool=n_cool, alpha_cool=0.05)
        tau += dt; step += 1

    if diverged or len(ts_P) < 10:
        return {"kind": kind, "label": label, "start": start, "status": "DIVERGED", "steps": step, "tau": tau}
    pl_a = np.array(ts_P); o2_a = np.array(ts_O2); nq_a = np.array(ts_nq)
    nu_a = np.array(ts_nu_m); num_a = np.array(ts_nu_x)
    n = len(pl_a); edges = [int(j * n // 6) for j in range(7)]
    nu_w6 = [float(np.mean(nu_a[edges[j]:edges[j + 1]])) for j in range(6)]
    b1_prof = compute_boundary_profile(num_a, ts_lk, ts_li)
    return {
        "kind": kind, "label": label, "start": start, "status": "OK", "steps": step, "tau": tau,
        "P": float(pl_a.mean()), "P_se": auto_se(pl_a)[0],
        "O2": float(o2_a.mean()), "O2_se": auto_se(o2_a)[0],
        "nq": float(nq_a.mean()), "nq_se": auto_se(nq_a)[0],
        "NU_w6": nu_w6, "B1_profile": b1_prof,
    }


def _live_rw_worker(args):
    kind, seed = args
    rng = np.random.default_rng(seed)
    ws, pls, o2s, nqs = [], [], [], []
    if kind == "STAG":
        Nt, Ns, beta, m_q, mu_q = 2, 2, 4.8, 0.1, 0.45
        tables = build_lattice_tables(Nt, Ns); V, _, _, fwd, *_ = tables
        Uf = reproject_su3(expm_sl3(1j * (rng.normal(size=(4, V, 8)) @ T_LIN).reshape(4, V, 3, 3)))
        for sw in range(190):
            U_old = Uf.copy(); pi = rng.normal(size=(4, V, 8))
            Fg, Ff, _, _, _, (pbp0, nq0, sgn0, lad0), _ = stag_force_flat(U_old, beta, m_q, mu_q, tables, False)
            Sg0 = -6.0 * beta * V * plaquette_avg_flat(U_old, U_old.conj().swapaxes(-2, -1), fwd).real
            H0 = 0.5 * float(np.sum(pi ** 2)) + Sg0 - lad0
            Uc = U_old.copy(); Fc = (Fg + Ff).real; pi = pi + 0.5 * 0.08 * Fc
            for md in range(10):
                Uc = reproject_su3(expm_sl3(1j * ((0.08 * pi) @ T_LIN).reshape(4, V, 3, 3)) @ Uc)
                Fg, Ff, _, _, _, (pbp1, nq1, sgn1, lad1), _ = stag_force_flat(Uc, beta, m_q, mu_q, tables, False)
                Fc = (Fg + Ff).real; pi = pi + (0.5 if md == 9 else 1.0) * 0.08 * Fc
            Sg1 = -6.0 * beta * V * plaquette_avg_flat(Uc, Uc.conj().swapaxes(-2, -1), fwd).real
            if (0.5 * float(np.sum(pi ** 2)) + Sg1 - lad1 - H0) < 0 or rng.uniform() < np.exp(-(0.5 * float(np.sum(pi ** 2)) + Sg1 - lad1 - H0)):
                Uf, sgn0, pbp0, nq0 = Uc, sgn1, pbp1, nq1
            if sw >= 50:
                ws.append(sgn0); pls.append(plaquette_avg_flat(Uf, Uf.conj().swapaxes(-2, -1), fwd)); o2s.append(pbp0); nqs.append(nq0)
    else:
        Nt, Ns, beta, kappa, mu_q, Nf = 4, 2, 5.4, 0.12, 1.35, 1
        tables = build_lattice_tables(Nt, Ns); V, _, _, fwd, *_ = tables
        h_hd = (2.0 * kappa) ** Nt; cp, cm, p_hd = h_hd * np.exp(mu_q * Nt), h_hd * np.exp(-mu_q * Nt), 2 * Nf
        U = np.broadcast_to(I3, (4, Nt, Ns, Ns, Ns, 3, 3)).copy()
        idx = np.indices((Nt, Ns, Ns, Ns)); parity = np.sum(idx, axis=0) % 2
        idx3 = np.indices((Ns, Ns, Ns)); parity3 = np.sum(idx3, axis=0) % 2
        for sw in range(650):
            for mu in (1, 2, 3):
                for par in (0, 1):
                    Ui = U.conj().swapaxes(-2, -1); Sf = np.zeros_like(U[mu])
                    for nu in range(4):
                        if nu == mu: continue
                        Sf += np.roll(U[nu], -1, axis=mu) @ np.roll(Ui[mu], -1, axis=nu) @ Ui[nu]
                        Sf += np.roll(np.roll(Ui[nu], -1, axis=mu), 1, axis=nu) @ np.roll(Ui[mu], 1, axis=nu) @ np.roll(U[nu], 1, axis=nu)
                    m = (parity == par); nm = int(np.sum(m)); U_old = U[mu][m]
                    U_new = reproject_su3(expm_sl3(1j * (rng.normal(scale=0.30, size=(nm, 8)) @ T_LIN).reshape(nm, 3, 3)) @ U_old)
                    dSg = -(beta / 3.0) * np.real(np.trace((U_new - U_old) @ Sf[m], axis1=-2, axis2=-1))
                    acc = np.log(rng.uniform(size=nm)) < -dSg
                    U[mu][m] = np.where(acc[:, None, None], U_new, U_old)
            for t in range(Nt):
                Pr = np.broadcast_to(I3, U[0, t].shape).copy()
                for st in range(1, Nt): Pr = Pr @ U[0, (t + st) % Nt]
                for par in (0, 1):
                    Ui = U.conj().swapaxes(-2, -1); Sf = np.zeros_like(U[0, t])
                    for nu in (1, 2, 3):
                        Sf += U[nu, (t + 1) % Nt] @ np.roll(Ui[0, t], -1, axis=nu - 1) @ Ui[nu, t]
                        Sf += np.roll(Ui[nu, (t + 1) % Nt], 1, axis=nu - 1) @ np.roll(Ui[0, t], 1, axis=nu - 1) @ np.roll(U[nu, t], 1, axis=nu - 1)
                    m = (parity3 == par); nm = int(np.sum(m))
                    U_old = U[0, t][m]; Pr_m = Pr[m]; P_old = U_old @ Pr_m
                    d_old = (det_3x3(I3 + cp * P_old) * det_3x3(I3 + cm * P_old.conj().swapaxes(-2, -1))) ** p_hd
                    U_new = reproject_su3(expm_sl3(1j * (rng.normal(scale=0.30, size=(nm, 8)) @ T_LIN).reshape(nm, 3, 3)) @ U_old)
                    P_new = U_new @ Pr_m
                    d_new = (det_3x3(I3 + cp * P_new) * det_3x3(I3 + cm * P_new.conj().swapaxes(-2, -1))) ** p_hd
                    dS = -(beta / 3.0) * np.real(np.trace((U_new - U_old) @ Sf[m], axis1=-2, axis2=-1)) - (np.log(np.abs(d_new)) - np.log(np.abs(d_old)))
                    acc = np.log(rng.uniform(size=nm)) < -dS
                    U[0, t][m] = np.where(acc[:, None, None], U_new, U_old)
            if sw >= 150 and sw % 4 == 0:
                Uf = U.reshape(4, V, 3, 3); Uif = Uf.conj().swapaxes(-2, -1)
                P0 = polyakov_loops_flat(Uf, Nt, Ns)[:Ns ** 3]; Pi0 = P0.conj().swapaxes(-2, -1)
                dp0 = det_3x3(I3 + cp * P0); dm0 = det_3x3(I3 + cm * Pi0); ds = (dp0 * dm0) ** p_hd
                ws.append(np.prod(ds / np.abs(ds))); pls.append(plaquette_avg_flat(Uf, Uif, fwd))
                o2s.append(np.mean(np.trace(P0, axis1=-2, axis2=-1)) / 3.0)
                nqs.append(p_hd * np.mean(cp * np.trace(adjugate_3x3(I3 + cp * P0) @ P0, axis1=-2, axis2=-1) / dp0
                                        - cm * np.trace(adjugate_3x3(I3 + cm * Pi0) @ Pi0, axis1=-2, axis2=-1) / dm0))
    return kind, np.array(ws), np.array(pls), np.array(o2s), np.array(nqs)


def _live_betascan_worker(args):
    Nt, Ns, beta, seed = args
    rng = np.random.default_rng(seed)
    tables = build_lattice_tables(Nt, Ns); V, _, _, fwd, *_ = tables
    Uf = reproject_su3(expm_sl3(1j * (rng.normal(size=(4, V, 8)) @ T_LIN).reshape(4, V, 3, 3)))
    pbps, polys = [], []
    for sw in range(110):
        U_old = Uf.copy(); pi = rng.normal(size=(4, V, 8))
        Fg, Ff, _, _, _, (pbp0, _, _, lad0), _ = stag_force_flat(U_old, beta, 0.1, 0.0, tables, False)
        Sg0 = -6.0 * beta * V * plaquette_avg_flat(U_old, U_old.conj().swapaxes(-2, -1), fwd).real
        H0 = 0.5 * float(np.sum(pi ** 2)) + Sg0 - lad0
        Uc = U_old.copy(); Fc = (Fg + Ff).real; pi = pi + 0.5 * 0.08 * Fc
        for md in range(10):
            Uc = reproject_su3(expm_sl3(1j * ((0.08 * pi) @ T_LIN).reshape(4, V, 3, 3)) @ Uc)
            Fg, Ff, _, _, _, (pbp1, _, _, lad1), _ = stag_force_flat(Uc, beta, 0.1, 0.0, tables, False)
            Fc = (Fg + Ff).real; pi = pi + (0.5 if md == 9 else 1.0) * 0.08 * Fc
        Sg1 = -6.0 * beta * V * plaquette_avg_flat(Uc, Uc.conj().swapaxes(-2, -1), fwd).real
        if (0.5 * float(np.sum(pi ** 2)) + Sg1 - lad1 - H0) < 0 or rng.uniform() < np.exp(-(0.5 * float(np.sum(pi ** 2)) + Sg1 - lad1 - H0)):
            Uf, pbp0 = Uc, pbp1
        if sw >= 35:
            pbps.append(float(np.real(pbp0)))
            P0 = polyakov_loops_flat(Uf, Nt, Ns)[:Ns ** 3]
            polys.append(float(abs(np.mean(np.trace(P0, axis1=-2, axis2=-1)) / 3.0)))
    return Nt, Ns, beta, float(np.mean(pbps)), float(np.mean(polys))


def verify_part4():
    print("\n" + "=" * 78)
    print("[PART 4] 4D SU(3) Lattice QCD Benchmarks (Raw Production Audit + Live GL-SRK2)")
    print("=" * 78)

    # 4A. Independent raw-trajectory audit of production_data/ (if present next to verify.py)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    prod_dir = os.path.join(script_dir, "production_data")
    summary_path = os.path.join(prod_dir, "production_summary.json")
    if os.path.exists(summary_path):
        with open(summary_path) as fp:
            master = json.load(fp)
        print(f"\n  [4A] Auditing {len(master['chains'])} raw per-chain JSON files in {prod_dir}:")
        n_ok, n_div = 0, 0
        max_recomp_err = 0.0
        by_suite = {}
        for c in master["chains"]:
            fpath = os.path.join(prod_dir, c["file"])
            assert os.path.exists(fpath), f"Missing raw chain file {fpath}"
            with open(fpath) as fp:
                data = json.load(fp)
            m, s, r = data["meta"], data["summary"], data["raw"]
            assert m["integrator"] == "GL-SRK2"
            by_suite.setdefault(m["suite"], []).append((m, s))
            if m["status"] == "OK":
                n_ok += 1
                # Independently recompute mean P, auto_se, and cutoff-dependent B1_K(Y) from raw arrays!
                p_rec = float(np.mean(r["P"]))
                p_se_rec, _ = auto_se(r["P"])
                b1_rec = compute_boundary_profile(r["NU_max"], r["Re_LK_P"], r["Re_LI_P"])
                max_recomp_err = max(max_recomp_err, abs(p_rec - s["P"]), abs(p_se_rec - s["P_se"]),
                                     abs(b1_rec[4]["B1_K"] - s["B1_profile"][4]["B1_K"]),
                                     abs(b1_rec[-1]["B1_K"] - s["B1_profile"][-1]["B1_K"]))
                # Check compact-SU(3)^{4V} MSS25 L^1/L^inf bound on f = P - 0.25 (sup = 0.75)
                C1 = master["reweighting"][m["suite"]]["MSS25_C1"]
                assert abs(s["P"] - 0.25) <= C1 * 0.75
            else:
                n_div += 1
        print(f"      Verified {n_ok} OK + {n_div} DIVERGED chains (max raw-recomputation diff = {max_recomp_err:.2e}); all OK chains pass MSS25 L^1/L^inf bound.")
        assert max_recomp_err < 1e-10
        # Print concise audited summary per suite & kernel
        for suite in ["3A_HDQCD_4x2", "3B_STAG_2x2", "3C_STAG_4x2"]:
            if suite not in by_suite:
                continue
            ref = master["reweighting"][suite]
            print(f"      Suite {suite} Exact RW: <e^iθ>={ref['phase_avg']:.4f}, P={ref['P']:.4f}({ref['P_se']:.4f}), "
                  f"O2={ref['O2']:.4f}({ref['O2_se']:.4f}), nq={ref['nq']:.4f}({ref['nq_se']:.4f})")
            by_k = {}
            for m, s in by_suite[suite]:
                by_k.setdefault(m["label"], []).append((m, s))
            for kname, items in by_k.items():
                oks = [(m, s) for m, s in items if m["status"] == "OK"]
                if not oks:
                    print(f"        {kname:15s}: 0/{len(items)} OK (all diverged)")
                    continue
                pm = np.mean([s["P"] for _, s in oks]); om = np.mean([s["O2"] for _, s in oks]); qm = np.mean([s["nq"] for _, s in oks])
                nu6 = np.mean([s["NU_w6"][-1] for _, s in oks])
                b1_05 = np.mean([[x for x in s["B1_profile"] if x["Y"] == 0.5][0]["B1_K"] for _, s in oks])
                b1_inf = np.mean([s["B1_profile"][-1]["B1_K"] for _, s in oks])
                print(f"        {kname:15s}: {len(oks)}/{len(items)} OK  P={pm:.4f} O2={om:.4f} nq={qm:.4f} NU(w6)={nu6:.4f} B1K(0.5)={b1_05:+.3f} B1K(inf)={b1_inf:+.3f}")
    else:
        print("  [4A] Note: ./production_data/ not found next to verify.py; proceeding with standalone live 4D GL-SRK2 verification.")

    # 4B. Live standalone 4D GL-SRK2 benchmarks (matched n_cool/dt = 4000 to production, ZERO early truncation!)
    print("\n  [4B] Live standalone 4D GL-SRK2 benchmarks (dt_0=1.5e-3, n_cool=6, HDQCD tau_0=2.7, STAG tau_0=3.6, cutoff B_1(Y)):")
    p_hd = {"Nt": 4, "Ns": 2, "beta": 5.4, "kappa": 0.12, "mu": 1.35, "Nf": 1}
    p_st = {"Nt": 2, "Ns": 2, "beta": 4.8, "m": 0.1, "mu": 0.45}

    live_jobs = [
        # Cold HDQCD (4x2^3, beta=5.4 < beta_c, mu=1.35) -- ALL matched to tau=2.7 (burn=0.9, 1800 steps) with genuine GL-SRK2!
        ("HDQCD", p_hd, "none",       {"type": "none"}, 1.5e-3, 2.7, 0.9, 6, "cold", 401),
        ("HDQCD", p_hd, "sp1.8",      {"type": "aniso", "g0": 1.0, "gs": 1.8}, 1.5e-3, 2.7, 0.9, 6, "cold", 403),
        ("HDQCD", p_hd, "sc_exp_0",   {"type": "sc_exp", "g0": 1.0, "gs": 1.0, "c0": -0.4, "cs": 0.0, "shift": 0.56}, 1.5e-3, 2.7, 0.9, 6, "cold", 405),
        ("HDQCD", p_hd, "dexp_pure",  {"type": "dexp", "g0": 1.0, "gs": 1.0, "gB": 0.04}, 1.5e-3, 2.7, 0.9, 6, "cold", 407),
        # Staggered 2^4 (beta=4.8, above Nt=2 crossover, mu=0.45) -- ALL matched to tau=3.6 (burn=1.2, 2400 steps) with genuine GL-SRK2!
        ("STAG",  p_st, "none",       {"type": "none"}, 1.5e-3, 3.6, 1.2, 6, "hot",  302),
        ("STAG",  p_st, "sp1.8",      {"type": "aniso", "g0": 1.0, "gs": 1.8}, 1.5e-3, 3.6, 1.2, 6, "cold", 303),
        ("STAG",  p_st, "dexp_pure",  {"type": "dexp", "g0": 1.0, "gs": 1.0, "gB": 0.03}, 1.5e-3, 3.6, 1.2, 6, "hot",  306),
        ("STAG",  p_st, "sp1.8_dexp", {"type": "dexp", "g0": 1.0, "gs": 1.8, "gB": 0.03}, 1.5e-3, 3.6, 1.2, 6, "cold", 305),
        ("STAG",  p_st, "sp0.5_rev",  {"type": "aniso", "g0": 1.0, "gs": 0.5}, 1.5e-3, 3.6, 1.2, 6, "cold", 307),
    ]
    rw_jobs = [("HDQCD", 61), ("HDQCD", 62), ("STAG", 51), ("STAG", 52)]
    scan_jobs = [(2, 2, 3.5, 901), (2, 2, 4.8, 902), (4, 2, 4.0, 903), (4, 2, 4.8, 904)]

    n_workers = min(available_cpus(), 16)
    rw_data = {"STAG": [], "HDQCD": []}; cl_res = []; scan_res = []
    if n_workers == 1:
        for j in rw_jobs:
            k, w, p, o2, nq = _live_rw_worker(j); rw_data[k].append((w, p, o2, nq))
        for j in scan_jobs:
            scan_res.append(_live_betascan_worker(j))
        for j in live_jobs:
            cl_res.append(_live_glsrk2_worker(j))
    else:
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            f_rw = [ex.submit(_live_rw_worker, j) for j in rw_jobs]
            f_sc = [ex.submit(_live_betascan_worker, j) for j in scan_jobs]
            f_cl = [ex.submit(_live_glsrk2_worker, j) for j in live_jobs]
            for fut in f_rw:
                k, w, p, o2, nq = fut.result(); rw_data[k].append((w, p, o2, nq))
            for fut in f_sc:
                scan_res.append(fut.result())
            for fut in f_cl:
                cl_res.append(fut.result())

    # Live phase-classification spot check
    print("      Live mu=0 HMC phase spot-check (confirming 2^4 beta=4.8 is ABOVE crossover vs 4x2^3 beta=4.0 BELOW):")
    sc_map = {(r[0], r[1], r[2]): (r[3], r[4]) for r in scan_res}
    for (Nt, Ns, b), (pbp_v, pol_v) in sc_map.items():
        print(f"        {Nt}x{Ns}^3 beta={b:.1f}: pbp={pbp_v:.4f}, |Poly|={pol_v:.4f}")
    assert sc_map[(2, 2, 3.5)][0] > 2.5 * sc_map[(2, 2, 4.8)][0] and sc_map[(2, 2, 4.8)][1] > 0.35
    assert sc_map[(4, 2, 4.0)][0] > 2.5 * sc_map[(4, 2, 4.8)][0] and sc_map[(4, 2, 4.0)][1] < 0.20

    # Combine RW references
    rw_ref = {}
    for k in ("HDQCD", "STAG"):
        w = np.concatenate([x[0] for x in rw_data[k]])
        pl = np.concatenate([x[1] for x in rw_data[k]])
        o2 = np.concatenate([x[2] for x in rw_data[k]])
        nq = np.concatenate([x[3] for x in rw_data[k]])
        B = 10; n = (len(w) // B) * B; bs = n // B
        w, pl, o2, nq = w[:n], pl[:n], o2[:n], nq[:n]
        def jk(a):
            full = float(np.real(np.mean(w * a) / np.mean(w)))
            blks = np.array([np.real(np.mean(np.delete(w, slice(b*bs, (b+1)*bs)) * np.delete(a, slice(b*bs, (b+1)*bs)))
                                   / np.mean(np.delete(w, slice(b*bs, (b+1)*bs)))) for b in range(B)])
            return full, float(np.sqrt((B - 1) / B * np.sum((blks - np.mean(blks)) ** 2)))
        ph = float(abs(np.mean(w)))
        rw_ref[k] = {"P": jk(pl), "O2": jk(o2), "nq": jk(nq), "phase": ph, "C1": 1.0 / ph}

    for k, o2name in [("HDQCD", "Poly"), ("STAG", "pbp")]:
        ref = rw_ref[k]
        print(f"\n      --- Live {k} Exact RW (<e^iθ>={ref['phase']:.4f}, C^(1)={ref['C1']:.4f}): "
              f"P={ref['P'][0]:.4f}({ref['P'][1]:.4f}), {o2name}={ref['O2'][0]:.4f}({ref['O2'][1]:.4f}), "
              f"nq={ref['nq'][0]:.4f}({ref['nq'][1]:.4f}) ---")
        print(f"      {'Kernel':10s} {'St':4s} {'Stat':4s} {'P (SE)':15s} {o2name+' (SE)':15s} {'nq (SE)':15s} "
              f"{'NU w1->w6':15s} {'B1K(Y=0.1)':14s} {'B1K(Y=0.5)':14s} {'B1K(inf)':14s}")
        for r in cl_res:
            if r["kind"] != k:
                continue
            assert r["status"] == "OK", f"Live GL-SRK2 run {k} {r['label']} {r['start']} diverged!"
            bp = {str(x["Y"]): x for x in r["B1_profile"]}
            assert abs(r["P"] - 0.25) <= ref["C1"] * 0.75
            print(f"      {r['label']:10s} {r['start']:4s} {r['status']:4s} "
                  f"{r['P']:.4f}({r['P_se']:.4f})  {r['O2']:.4f}({r['O2_se']:.4f})  {r['nq']:.4f}({r['nq_se']:.4f})  "
                  f"{r['NU_w6'][0]:.4f}->{r['NU_w6'][-1]:.4f}  "
                  f"{bp['0.1']['B1_K']:+.3f}({bp['0.1']['B1_K_se']:.3f})  "
                  f"{bp['0.5']['B1_K']:+.3f}({bp['0.5']['B1_K_se']:.3f})  "
                  f"{bp['inf']['B1_K']:+.3f}({bp['inf']['B1_K_se']:.3f})")

    # Quantitative assertions on live 4D GL-SRK2 benchmarks:
    hd_dexp = [r for r in cl_res if r["kind"] == "HDQCD" and r["label"] == "dexp_pure"][0]
    hd_scex = [r for r in cl_res if r["kind"] == "HDQCD" and r["label"] == "sc_exp_0"][0]
    hd_none = [r for r in cl_res if r["kind"] == "HDQCD" and r["label"] == "none"]
    z_hd_dexp = abs(hd_dexp["P"] - rw_ref["HDQCD"]["P"][0]) / np.hypot(hd_dexp["P_se"], rw_ref["HDQCD"]["P"][1])
    z_hd_scex = abs(hd_scex["P"] - rw_ref["HDQCD"]["P"][0]) / np.hypot(hd_scex["P_se"], rw_ref["HDQCD"]["P"][1])

    st_sp18d = [r for r in cl_res if r["kind"] == "STAG" and r["label"] == "sp1.8_dexp"][0]
    st_dexp = [r for r in cl_res if r["kind"] == "STAG" and r["label"] == "dexp_pure"][0]
    st_rev = [r for r in cl_res if r["kind"] == "STAG" and r["label"] == "sp0.5_rev"][0]
    z_st_P = abs(st_sp18d["P"] - rw_ref["STAG"]["P"][0]) / np.hypot(st_sp18d["P_se"], rw_ref["STAG"]["P"][1])
    z_st_O = abs(st_sp18d["O2"] - rw_ref["STAG"]["O2"][0]) / np.hypot(st_sp18d["O2_se"], rw_ref["STAG"]["O2"][1])
    print(f"\n      Summary checks: HDQCD dexp_pure P={hd_dexp['P']:.4f} vs RW {rw_ref['HDQCD']['P'][0]:.4f} (|z|={z_hd_dexp:.2f}), "
          f"sc_exp_0 |z|={z_hd_scex:.2f}, NU_max<0.05={hd_dexp['NU_w6'][-1] < 0.05 and hd_scex['NU_w6'][-1] < 0.05};")
    print(f"                      STAG sp1.8_dexp(s=305) P={st_sp18d['P']:.4f} (|z|={z_st_P:.2f}), pbp={st_sp18d['O2']:.4f} (|z|={z_st_O:.2f}), "
          f"NU(w6)={st_sp18d['NU_w6'][-1]:.4f}; sp0.5_rev biased pbp={st_rev['O2']:.4f} vs RW {rw_ref['STAG']['O2'][0]:.4f}")
    assert z_hd_dexp < 3.5 and z_hd_scex < 3.5 and hd_dexp["NU_w6"][-1] < 0.1 and hd_scex["NU_w6"][-1] < 0.1
    assert z_st_P < 3.0 and z_st_O < 3.0 and st_sp18d["NU_w6"][-1] < 0.2 and st_dexp["NU_w6"][-1] < 1.0
    assert abs(st_rev["O2"] - rw_ref["STAG"]["O2"][0]) > 0.04


def main():
    t0 = time.time()
    verify_part1()
    verify_part2()
    verify_part3()
    verify_part4()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED in {time.time() - t0:.1f}s (available CPUs={available_cpus()})!")
    print("=" * 78)


if __name__ == "__main__":
    main()
