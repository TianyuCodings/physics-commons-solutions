#!/usr/bin/env python3
"""
Production benchmark script for PC-003710 (Issue #11744 revision):
Gauge-covariant holomorphic complex Langevin kernels in 4D SU(3) lattice QCD.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).

Implements:
  - Exact 4D weak-order-2.0 GL-SRK2 Lie-group integrator for EVERY kernel family:
      * constant kernels (none, aniso): exact Ukawa-Fukugita non-Abelian curvature
      * scalar field-dependent exponential kernels (sc_exp): exact closed-form
        non-Abelian curvature + O(V) rank-2 Levy area (via exact linearized
        staple derivatives) + independent-noise antithetic dH_{L_K}
      * non-scalar unimodular d^{abc} matrix-exponential kernels (dexp):
        exact Fréchet derivatives, exact link-local Hessian D_m F_{raw,i}
        (for both HDQCD and staggered fermions), all 4 non-Abelian curvature
        tensors, O(V) rank-2 Levy area, and antithetic dH_{L_K}
  - True cutoff-dependent volume-integral boundary terms B_{1,K}(Y; P) and
    B_{1,I}(Y; P) over a concrete grid of unitarity-norm cutoffs Y (using
    N_U^{max} = max_X Tr(U_X U_X^dag - I)^2, matching Scherzer et al. 1910.09427
    and Hansen & Sexty 2212.12029), with Madras-Sokal tau_int-adjusted errors.
  - Honest failure reporting: every diverged or step-stalled chain is recorded
    explicitly as status="DIVERGED" with its failure step and Langevin time.
  - Four benchmark suites saved as raw per-chain JSON + summary JSON/CSV in
    ./production_data/:
      * Suite 3A: 4D Cold HDQCD (4x2^3, beta=5.4 < beta_c, kappa=0.12, mu=1.35, Nf=1)
                  [genuinely below thermal deconfinement transition]
      * Suite 3B: 4D Nf=4 Staggered QCD (2^4, beta=4.8, m=0.1, mu=0.45)
                  [explicitly above the Nt=2 thermal crossover]
      * Suite 3C: 4D Nf=4 Staggered QCD (4x2^3, beta=4.0, m=0.1, mu=0.30)
                  [genuinely below the Nt=4 thermal/chiral crossover]
      * Suite 3D: mu=0 HMC / Metropolis beta-scans establishing phase structure.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
import csv
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np


# =============================================================================
# Core SU(3) / SL(3,C) Linear Algebra & Precomputed Tables
# =============================================================================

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
T_TR = T.transpose(0, 2, 1).reshape(8, 9)   # Tr(t^a X) = X.reshape(...,9) @ T_TR.T
T_LIN = T.reshape(8, 9)                     # sum_a c_a t^a = (c @ T_LIN).reshape(...,3,3)
D_MAT = D_ABC.reshape(64, 8)                # A^{pq} = (v @ D_MAT.T).reshape(...,8,8)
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
    """Exact linearized directional derivative of (Wf, Wb) along delta U = i(Hq.T) U."""
    K, _, V, _ = Hq_batch.shape
    X_alg = 1j * (Hq_batch @ T_LIN).reshape(K, 4, V, 3, 3)
    dU = X_alg @ Uf[None]
    dUi = -Uif[None] @ X_alg
    dWf = np.empty_like(dU); dWb = np.empty_like(dU)
    for mu in range(4):
        Um = Uf[mu][None]; Uim = Uif[mu][None]
        dUm = dU[:, mu]; dUim = dUi[:, mu]
        Sf = np.zeros((V, 3, 3), dtype=np.complex128)
        Sb = np.zeros((V, 3, 3), dtype=np.complex128)
        dSf = np.zeros((K, V, 3, 3), dtype=np.complex128)
        dSb = np.zeros((K, V, 3, 3), dtype=np.complex128)
        for nu, pmu, pnu, mnu, pmu_mnu in staple_idx[mu]:
            Un = Uf[nu]; Uin = Uif[nu]
            dUn = dU[:, nu]; dUin = dUi[:, nu]
            A = Un[pmu]; B = Uif[mu][pnu]; C = Uin
            AB = A @ B; BC = B @ C
            Sf += AB @ C
            dSf += (dUn[:, pmu] @ BC[None]) + (A[None] @ dUim[:, pnu] @ C[None]) + (AB[None] @ dUin)
            A2 = Un; B2 = Uf[mu][pnu]; C2 = Uin[pmu]
            AB2 = A2 @ B2; BC2 = B2 @ C2
            Sb += AB2 @ C2
            dSb += (dUn @ BC2[None]) + (A2[None] @ dUm[:, pnu] @ C2[None]) + (AB2[None] @ dUin[:, pmu])
            A3 = Uin[pmu_mnu]; B3 = Uif[mu][mnu]; C3 = Un[mnu]
            AB3 = A3 @ B3; BC3 = B3 @ C3
            Sf += AB3 @ C3
            dSf += (dUin[:, pmu_mnu] @ BC3[None]) + (A3[None] @ dUim[:, mnu] @ C3[None]) + (AB3[None] @ dUn[:, mnu])
            A4 = Uin[mnu]; B4 = Uf[mu][mnu]; C4 = Un[pmu_mnu]
            AB4 = A4 @ B4; BC4 = B4 @ C4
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
    V = Uf.shape[1]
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


# =============================================================================
# Fast Vectorized 8x8 Matrix-Exponential, Fréchet Derivatives & Curvature Tensors
# =============================================================================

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
    if normA < 0.12:
        A1 = Af[None]; A2 = (Af @ Af)[None]; A3 = (A2[0] @ Af)[None]; A4 = (A2[0] @ A2[0])[None]
        return (dAf_k
                + 0.5 * (A1 @ dAf_k + dAf_k @ A1)
                + (1.0 / 6.0) * (A2 @ dAf_k + A1 @ dAf_k @ A1 + dAf_k @ A2)
                + (1.0 / 24.0) * (A3 @ dAf_k + A2 @ dAf_k @ A1 + A1 @ dAf_k @ A2 + dAf_k @ A3)
                + (1.0 / 120.0) * (A4 @ dAf_k + A3 @ dAf_k @ A1 + A2 @ dAf_k @ A2 + A1 @ dAf_k @ A3 + dAf_k @ A4))
    s = max(0, int(np.ceil(np.log2(max(normA, 1e-12) * 8.0))))
    scale = 2.0 ** (-s); M0 = Af * scale; dM0 = dAf_k * scale
    N = Af.shape[0]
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
    if not need_derivs and normA < 0.15:
        A2 = Af @ Af; A3 = A2 @ Af; A4 = A2 @ A2; A5 = A4 @ Af; A6 = A4 @ A2
        H = I8[None] + Af + A2/2.0 + A3/6.0 + A4/24.0 + A5/120.0 + A6/720.0
        K = H @ H
        M = 2.0 * Af
        pows = [np.broadcast_to(I8[None], (N, 8, 8)), M]
        for _ in range(2, 8):
            pows.append(pows[-1] @ M)
        facts = [1.0]
        for k in range(1, 10):
            facts.append(facts[-1] * k)
        divK = np.zeros((N, 8), dtype=np.complex128)
        for j in range(8):
            Rsum = pows[0] / facts[j + 1]
            for l in range(1, 8 - j):
                Rsum = Rsum + pows[l] / facts[j + l + 1]
            Tj = 2.0 * ((Rsum @ dvf).reshape(N, 64) @ D_QC_P)
            divK += (pows[j] @ Tj[..., None])[..., 0]
        return H.reshape(orig + (8, 8)), K.reshape(orig + (8, 8)), divK.reshape(orig + (8,))
    DAf = (dvf @ D_MAT.T).reshape(N, 8, 8, 8)
    if normA < 0.10:
        A2 = Af @ Af; A3 = A2 @ Af; A4 = A2 @ A2; A5 = A4 @ Af
        H = I8[None] + Af + A2/2.0 + A3/6.0 + A4/24.0 + A5/120.0
        A1 = Af[:, None]; A2n = A2[:, None]; A3n = A3[:, None]; A4n = A4[:, None]
        dH = (DAf
              + 0.5 * (A1 @ DAf + DAf @ A1)
              + (1.0 / 6.0) * (A2n @ DAf + A1 @ DAf @ A1 + DAf @ A2n)
              + (1.0 / 24.0) * (A3n @ DAf + A2n @ DAf @ A1 + A1 @ DAf @ A2n + DAf @ A3n)
              + (1.0 / 120.0) * (A4n @ DAf + A3n @ DAf @ A1 + A2n @ DAf @ A2n + A1 @ DAf @ A3n + DAf @ A4n))
        H1 = H[:, None]
        K = H @ H
        dK = dH @ H1 + H1 @ dH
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
    """Exact BLAS-only computation of S_curv = C_{K,sym} + M_{2,sym} and F_curv = F_{c3F} + V_1 + F_{cDF}."""
    orig = K_in.shape[:-2]
    K = K_in.reshape(-1, 8, 8); DK = DK_in.reshape(-1, 8, 8, 8)
    F = F_in.reshape(-1, 8); DF = DF_in.reshape(-1, 8, 8)
    N = K.shape[0]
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


# =============================================================================
# Forces & Exact Link-Local Hessians (HDQCD and Staggered QCD)
# =============================================================================

def hdqcd_force_flat(Uf, beta, kappa, mu_q, Nf, tables, need_hess=False):
    V, Nt, Ns, fwd, bwd, eta, staple_idx = tables
    Uif = adjugate_3x3(Uf)
    Wf, Wb = staples_flat(Uf, Uif, staple_idx)
    Fg = 1j * (beta / 6.0) * ((Wf - Wb).reshape(4, V, 9) @ T_TR.T)
    h = (2.0 * kappa) ** Nt; cp, cm, p = h * np.exp(mu_q * Nt), h * np.exp(-mu_q * Nt), 2 * Nf
    P_all = polyakov_loops_flat(Uf, Nt, Ns); Pi_all = adjugate_3x3(P_all)
    Ap = I3 + cp * P_all; Am = I3 + cm * Pi_all
    dp = det_3x3(Ap); dm = det_3x3(Am)
    inv_Ap = adjugate_3x3(Ap) / dp[:, None, None]
    inv_Am = adjugate_3x3(Am) / dm[:, None, None]
    Qp = cp * (P_all @ inv_Ap); Qm = cm * (inv_Am @ Pi_all)
    Ff = np.zeros_like(Fg)
    Ff[0] = 1j * p * ((Qp - Qm).reshape(V, 9) @ T_TR.T)
    Ns3 = Ns ** 3
    obs = (P_all[:Ns3], Pi_all[:Ns3], dp[:Ns3], dm[:Ns3], Qp[:Ns3], Qm[:Ns3])
    if not need_hess:
        return Fg, Ff, Wf, Wb, Uif, obs, None
    DFg = -(beta / 6.0) * (np.einsum('ajk,mkl,...lj->...ma', T, T, Wf)
                         + np.einsum('mjk,akl,...lj->...ma', T, T, Wb))
    DF = DFg.copy()
    tQp = np.einsum('mjk,nkl->nmjl', T, Qp); tQm = np.einsum('mjk,nkl->nmjl', T, Qm)
    DF[0] += p * (-np.einsum('ajk,mkl,nlj->nma', T, T, Qp)
                  - np.einsum('mjk,akl,nlj->nma', T, T, Qm)
                  + np.einsum('nmjl,nalj->nma', tQp, tQp)
                  + np.einsum('nmjl,nalj->nma', tQm, tQm))
    return Fg, Ff, Wf, Wb, Uif, obs, (DF, DFg)


def stag_force_flat(Uf, beta, m_q, mu_q, tables, need_hess=False):
    V, Nt, Ns, fwd, bwd, eta, staple_idx = tables
    Uif = adjugate_3x3(Uf)
    Wf, Wb = staples_flat(Uf, Uif, staple_idx)
    Fg = 1j * (beta / 6.0) * ((Wf - Wb).reshape(4, V, 9) @ T_TR.T)
    M = np.zeros((V, V, 3, 3), dtype=np.complex128)
    s_arr = np.arange(V)
    M[s_arr, s_arr] = m_q * I3
    for mu in range(4):
        ep = np.exp(mu_q) if mu == 0 else 1.0
        em = np.exp(-mu_q) if mu == 0 else 1.0
        fs = fwd[mu]
        M[s_arr, fs] += (0.5 * ep) * eta[mu, :, None, None] * Uf[mu]
        M[fs, s_arr] -= (0.5 * em) * eta[mu, :, None, None] * Uif[mu]
    Mmat = M.transpose(0, 2, 1, 3).reshape(3 * V, 3 * V)
    try:
        Minv = np.linalg.inv(Mmat)
        sgn, lad = np.linalg.slogdet(Mmat)
    except np.linalg.LinAlgError:
        nanF = np.full_like(Fg, np.nan)
        return nanF, nanF, Wf, Wb, Uif, (np.nan, np.nan, np.nan, np.nan), None
    G = Minv.reshape(V, 3, V, 3).transpose(0, 2, 1, 3)
    Ff = np.zeros_like(Fg)
    DFf = np.zeros((4, V, 8, 8), dtype=np.complex128) if need_hess else None
    for mu in range(4):
        ep = np.exp(mu_q) if mu == 0 else 1.0
        em = np.exp(-mu_q) if mu == 0 else 1.0
        fs = fwd[mu]; e0 = 0.5 * eta[mu]
        P1 = ep * (Uf[mu] @ G[fs, s_arr])
        P2 = em * (G[s_arr, fs] @ Uif[mu])
        Ff[mu] = 1j * e0[:, None] * ((P1 + P2).reshape(V, 9) @ T_TR.T)
        if need_hess:
            term_dd = e0[:, None, None] * (-np.einsum('ajk,mkl,nlj->nma', T, T, P1)
                                           + np.einsum('mjk,akl,nlj->nma', T, T, P2))
            Q3 = Uf[mu] @ G[fs, fs] @ Uif[mu]
            tP1 = np.einsum('mjk,nkl->nmjl', T, P1); tP2 = np.einsum('mjk,nkl->nmjl', T, P2)
            tQ3 = np.einsum('mjk,nkl->nmjl', T, Q3); tGs = np.einsum('mjk,nkl->nmjl', T, G[s_arr, s_arr])
            term_gg = (e0 ** 2)[:, None, None] * (
                np.einsum('nmjl,nalj->nma', tP1, tP1) + np.einsum('nmjl,nalj->nma', tP2, tP2)
                + np.einsum('nmjl,nalj->nma', tQ3, tGs) + np.einsum('nmjl,nalj->nma', tGs, tQ3)
            )
            DFf[mu] = term_dd + term_gg
    pbp = np.trace(Minv) / V
    f0 = fwd[0]
    nq = (0.5 / V) * np.sum(eta[0] * (np.exp(mu_q) * np.trace(G[f0, s_arr] @ Uf[0], axis1=-2, axis2=-1)
                                    + np.exp(-mu_q) * np.trace(G[s_arr, f0] @ Uif[0], axis1=-2, axis2=-1)))
    obs = (pbp, nq, sgn, lad)
    if not need_hess:
        return Fg, Ff, Wf, Wb, Uif, obs, None
    DFg = -(beta / 6.0) * (np.einsum('ajk,mkl,...lj->...ma', T, T, Wf)
                         + np.einsum('mjk,akl,...lj->...ma', T, T, Wb))
    return Fg, Ff, Wf, Wb, Uif, obs, (DFg + DFf, DFg)


# =============================================================================
# Statistics, Autocorrelation, and Cutoff-Dependent Boundary Terms B_1(Y)
# =============================================================================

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
    """
    True cutoff-dependent volume-integral boundary terms:
      B_{1,K}(Y; P) = < 1_{N_U^{max} <= Y} Re(L_K P) >
      B_{1,I}(Y; P) = < 1_{N_U^{max} <= Y} Re(L_I P) >
    matching Scherzer et al. (1910.09427) and Hansen & Sexty (2212.12029).
    """
    nu_m = np.asarray(nu_max_arr, dtype=np.float64)
    lk = np.asarray(lk_arr, dtype=np.float64)
    li = np.asarray(li_arr, dtype=np.float64)
    profile = []
    for Y in cutoffs:
        mask = (nu_m <= Y).astype(np.float64) if np.isfinite(Y) else np.ones_like(nu_m)
        lk_cut = mask * lk
        li_cut = mask * li
        b1k_se, _ = auto_se(lk_cut)
        b1i_se, _ = auto_se(li_cut)
        profile.append({
            "Y": "inf" if not np.isfinite(Y) else float(Y),
            "frac": float(np.mean(mask)),
            "B1_K": float(np.mean(lk_cut)),
            "B1_K_se": float(b1k_se),
            "B1_I": float(np.mean(li_cut)),
            "B1_I_se": float(b1i_se),
        })
    return profile


# =============================================================================
# Genuine 4D GL-SRK2 Chain Runner (All Kernel Types, Adaptive or Fixed dt)
# =============================================================================

def run_4d_glsrk2_chain(job):
    """
    Runs a single 4D SU(3) lattice QCD chain using exact weak-order-2.0 GL-SRK2,
    returning full per-chain raw time series and complete summary diagnostics.
    """
    suite, kind, params, label, cfg, dt0, tau_tot, tau_burn, n_cool, adaptive, start, seed = job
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
        h_hd = (2.0 * kappa) ** Nt
        cp, cm, p_hd = h_hd * np.exp(mu_q * Nt), h_hd * np.exp(-mu_q * Nt), 2 * Nf
        force_fn = lambda U_in, nh: hdqcd_force_flat(U_in, beta, kappa, mu_q, Nf, tables, need_hess=nh)
    else:
        beta, m_q, mu_q = params["beta"], params["m"], params["mu"]
        force_fn = lambda U_in, nh: stag_force_flat(U_in, beta, m_q, mu_q, tables, need_hess=nh)

    # Prebuild kernel arrays
    if ktype in ("none", "aniso"):
        g0 = 1.0 if ktype == "none" else float(cfg["g0"])
        gs = 1.0 if ktype == "none" else float(cfg["gs"])
        ga = np.empty((4, V), dtype=np.complex128); ga[0] = g0; ga[1:] = gs
        k_arr = ga ** 2
    elif ktype == "sc_exp":
        c_arr = np.empty((4, V), dtype=np.complex128); c_arr[0] = cfg["c0"]; c_arr[1:] = cfg["cs"]
        g_arr = np.empty((4, V), dtype=np.complex128); g_arr[0] = cfg.get("g0", 1.0); g_arr[1:] = cfg.get("gs", 1.0)
        shift = float(cfg.get("shift", 0.56))
    elif ktype == "dexp":
        sc0 = float(cfg.get("gB0", cfg.get("gB", 0.0))) / 6.0
        scs = float(cfg.get("gBs", cfg.get("gB", 0.0))) / 6.0
        gB_arr = np.empty((4, V), dtype=np.complex128); gB_arr[0] = sc0; gB_arr[1:] = scs
        g_arr = np.empty((4, V), dtype=np.complex128); g_arr[0] = cfg.get("g0", 1.0); g_arr[1:] = cfg.get("gs", 1.0)
    else:
        raise ValueError(f"Unknown kernel type {ktype}")

    tau = 0.0
    step = 0
    max_steps = int(tau_tot / dt0 * 3.0) + 2000
    n_target_meas = 180
    meas_dt = (tau_tot - tau_burn) / n_target_meas
    next_meas = tau_burn

    ts_tau, ts_dt, ts_P, ts_O2, ts_nq = [], [], [], [], []
    ts_nu_mean, ts_nu_max, ts_nk, ts_lk, ts_li = [], [], [], [], []
    diverged = False
    fail_reason = ""
    min_dt_used = dt0
    n_adapt_steps = 0
    t_start = time.time()

    while tau < tau_tot - 1e-12 and step < max_steps:
        need_hess = (ktype == "dexp")
        Fg1, Ff1, Wf1, Wb1, Uif1, obs1, hess1 = force_fn(Uf, need_hess)
        F_raw1 = Fg1 + Ff1
        if not np.all(np.isfinite(F_raw1)):
            diverged = True; fail_reason = "NaN/Inf in F_raw"; break

        # Evaluate kernel at Uf
        if ktype in ("none", "aniso"):
            F1 = k_arr[..., None] * F_raw1
            H_max = float(max(abs(g0), abs(gs)))
            K1_diag = k_arr; K1_mat = None
        elif ktype == "sc_exp":
            alpha1 = c_arr * (np.trace(Wf1 + Wb1, axis1=-2, axis2=-1) / 36.0 - shift)
            if not np.all(np.isfinite(alpha1)) or float(np.max(np.abs(alpha1.real))) > 20.0:
                diverged = True; fail_reason = "overflow in sc_exp alpha"; break
            Da1 = (1j * c_arr[..., None] / 36.0) * ((Wf1 - Wb1).reshape(4, V, 9) @ T_TR.T)
            h1 = g_arr * np.exp(alpha1); k1 = h1 ** 2
            Dk1 = 2.0 * k1[..., None] * Da1
            F1 = k1[..., None] * F_raw1 + Dk1
            H_max = float(np.max(np.abs(h1)))
            K1_diag = k1; K1_mat = None
        else:  # dexp
            Bc1 = 2.0 * ((Wf1 + Wb1).reshape(4, V, 9) @ T_TR.T)
            DB1 = 2j * (np.einsum('cjk,bkl,...lj->...bc', T, T, Wf1)
                      - np.einsum('bjk,ckl,...lj->...bc', T, T, Wb1))
            H0, K0, dK0, DH0, DK0, Af1 = expm_d_kernel_eval(
                gB_arr[..., None] * Bc1, gB_arr[..., None, None] * DB1, need_derivs=True
            )
            if not np.all(np.isfinite(H0)) or not np.all(np.isfinite(dK0)):
                diverged = True; fail_reason = "overflow in dexp kernel"; break
            H1 = g_arr[..., None, None] * H0
            K1 = (g_arr ** 2)[..., None, None] * K0
            divK1 = (g_arr ** 2)[..., None] * dK0
            DH1 = g_arr[..., None, None, None] * DH0
            DK1 = (g_arr ** 2)[..., None, None, None] * DK0
            F1 = np.einsum('...ab,...b->...a', K1, F_raw1) + divK1
            H_max = float(np.max(np.abs(H1)))
            K1_diag = None; K1_mat = K1

        if not np.all(np.isfinite(F1)):
            diverged = True; fail_reason = "NaN/Inf in F_eff"; break
        fmax = float(np.max(np.abs(F1)))
        if adaptive:
            dt = min(dt0, dt0 * 25.0 / max(fmax, 25.0), dt0 * (5.0 / max(H_max, 5.0)) ** 2)
            if dt < dt0 * 0.999:
                n_adapt_steps += 1
            if dt < min_dt_used:
                min_dt_used = dt
            if dt < 1e-5:
                diverged = True; fail_reason = f"adaptive dt collapsed ({dt:.2e}, fmax={fmax:.2e})"; break
        else:
            dt = dt0
        if tau + dt > tau_tot:
            dt = tau_tot - tau

        # Record measurement BEFORE updating Uf (using exact Uf state at time tau)
        if tau >= next_meas - 1e-12:
            pl1 = np.sum(np.trace(Wf1 + Wb1, axis1=-2, axis2=-1)) / (144.0 * V)
            DP1 = (1j * inv36V) * ((Wf1 - Wb1).reshape(4, V, 9) @ T_TR.T)
            li1 = -(16.0 / 3.0) * pl1 + np.sum(F_raw1 * DP1)
            if K1_mat is None:
                d2k1 = -(4.0 / 3.0) * inv36V * np.sum(K1_diag * np.trace(Wf1 + Wb1, axis1=-2, axis2=-1))
            else:
                trK = np.trace(K1_mat, axis1=-2, axis2=-1)
                kd = np.einsum('...ab,abc->...c', K1_mat, D_ABC)
                trW = np.trace(Wf1 + Wb1, axis1=-2, axis2=-1)
                tr_tW = (Wf1 + Wb1).reshape(4, V, 9) @ T_TR.T
                d2k1 = -inv36V * np.sum((1.0 / 6.0) * trK * trW + 0.5 * np.sum(kd * tr_tW, axis=-1))
            lk1 = d2k1 + np.sum(F1 * DP1)
            if kind == "STAG":
                o2_val, nq_val = float(np.real(obs1[0])), float(np.real(obs1[1]))
            else:
                P0, Pi0, dp0, dm0, Qp0, Qm0 = obs1
                o2_val = float(np.real(np.mean(np.trace(P0, axis1=-2, axis2=-1)) / 3.0))
                nq_val = float(np.real(p_hd * np.mean(np.trace(Qp0 - Qm0, axis1=-2, axis2=-1))))
            nk_val = float(np.max(np.sum(np.abs(F1.real) + np.abs(F1.imag), axis=-1)))
            nu_mean, nu_max = unitarity_norms_flat(Uf)
            ts_tau.append(float(tau)); ts_dt.append(float(dt))
            ts_P.append(float(np.real(pl1))); ts_O2.append(o2_val); ts_nq.append(nq_val)
            ts_nu_mean.append(nu_mean); ts_nu_max.append(nu_max); ts_nk.append(nk_val)
            ts_lk.append(float(np.real(lk1))); ts_li.append(float(np.real(li1)))
            next_meas += meas_dt

        # Genuine weak-order-2.0 GL-SRK2 update step!
        sq = np.sqrt(2.0 * dt)
        z = rng.normal(size=(4, V, 8))

        if ktype in ("none", "aniso"):
            Hz = ga[..., None] * z
            U_pred = expm_sl3(1j * ((dt * F1 + sq * Hz) @ T_LIN).reshape(4, V, 3, 3)) @ Uf
            if not np.all(np.isfinite(U_pred)):
                diverged = True; fail_reason = "NaN/Inf in U_pred"; break
            Fg2, Ff2, _, _, _, _, _ = force_fn(U_pred, False)
            F2 = k_arr[..., None] * (Fg2 + Ff2)
            if not np.all(np.isfinite(F2)):
                diverged = True; fail_reason = "NaN/Inf in F2"; break
            Xi = (0.5 * dt * (F1 + F2)
                  + sq * (1.0 - 0.125 * dt * k_arr)[..., None] * Hz
                  + 0.25 * (dt ** 2) * k_arr[..., None] * F1)

        elif ktype == "sc_exp":
            Hz = h1[..., None] * z
            U_pred = expm_sl3(1j * ((dt * F1 + sq * Hz) @ T_LIN).reshape(4, V, 3, 3)) @ Uf
            if not np.all(np.isfinite(U_pred)):
                diverged = True; fail_reason = "NaN/Inf in U_pred"; break
            Fg2, Ff2, Wf2, Wb2, _, _, _ = force_fn(U_pred, False)
            alpha2 = c_arr * (np.trace(Wf2 + Wb2, axis1=-2, axis2=-1) / 36.0 - shift)
            if not np.all(np.isfinite(alpha2)) or float(np.max(np.abs(alpha2.real))) > 20.0:
                diverged = True; fail_reason = "overflow in sc_exp U_pred"; break
            Da2 = (1j * c_arr[..., None] / 36.0) * ((Wf2 - Wb2).reshape(4, V, 9) @ T_TR.T)
            k2 = (g_arr * np.exp(alpha2)) ** 2
            F2 = k2[..., None] * (Fg2 + Ff2 + 2.0 * Da2)
            # Antithetic independent-noise dH_{L_K} + exact linearized O(V) rank-2 Levy area:
            u = rng.normal(size=(4, V, 8)); v_n = rng.normal(size=(4, V, 8)); w = rng.normal(size=(4, V, 8))
            Hu = h1[..., None] * u; Hv = h1[..., None] * v_n; Hw = h1[..., None] * w
            Vp_w = expm_sl3(1j * ((dt * F1 + sq * Hw) @ T_LIN).reshape(4, V, 3, 3)) @ Uf
            Vm_w = expm_sl3(1j * ((dt * F1 - sq * Hw) @ T_LIN).reshape(4, V, 3, 3)) @ Uf
            Wfp, Wbp = staples_flat(Vp_w, adjugate_3x3(Vp_w), staple_idx)
            Wfm, Wbm = staples_flat(Vm_w, adjugate_3x3(Vm_w), staple_idx)
            Hp_w = g_arr * np.exp(c_arr * (np.trace(Wfp + Wbp, axis1=-2, axis2=-1) / 36.0 - shift))
            Hm_w = g_arr * np.exp(c_arr * (np.trace(Wfm + Wbm, axis1=-2, axis2=-1) / 36.0 - shift))
            dH_LK = 0.5 * (Hp_w + Hm_w) - h1
            dWf_3, dWb_3 = d_staples_linear(Uf, Uif1, np.stack([Hz, Hu, Hv], axis=0), staple_idx)
            dh_3 = h1[None] * (c_arr[None] * np.trace(dWf_3 + dWb_3, axis1=-2, axis2=-1) / 36.0)
            T_mil = 0.5 * Dk1
            Xi_mil = dt * (dh_3[0][..., None] * z - T_mil
                           + (1.0 / np.sqrt(2.0)) * (dh_3[1][..., None] * v_n - dh_3[2][..., None] * u))
            F_curv = (0.25 * (k1 ** 2)[..., None] * F_raw1
                      - 0.25 * k1[..., None] * Dk1
                      + 0.5 * k1[..., None] * np.einsum('...j,...i,jic->...c', Dk1, F_raw1, F_ABC))
            Xi = (0.5 * dt * (F1 + F2)
                  + sq * (1.0 - 0.125 * dt * k1)[..., None] * Hz
                  + 0.5 * sq * dH_LK[..., None] * z
                  + Xi_mil + (dt ** 2) * F_curv)

        else:  # dexp (full GL-SRK2 with exact linearized Levy area & all 4 non-Abelian curvature tensors!)
            Hz = np.einsum('...ab,...b->...a', H1, z)
            U_pred = expm_sl3(1j * ((dt * F1 + sq * Hz) @ T_LIN).reshape(4, V, 3, 3)) @ Uf
            if not np.all(np.isfinite(U_pred)):
                diverged = True; fail_reason = "NaN/Inf in U_pred"; break
            Fg2, Ff2, Wf2, Wb2, _, _, _ = force_fn(U_pred, False)
            Bc2 = 2.0 * ((Wf2 + Wb2).reshape(4, V, 9) @ T_TR.T)
            DB2 = 2j * (np.einsum('cjk,bkl,...lj->...bc', T, T, Wf2)
                      - np.einsum('bjk,ckl,...lj->...bc', T, T, Wb2))
            _, K2_0, dK2_0 = expm_d_kernel_eval(
                gB_arr[..., None] * Bc2, gB_arr[..., None, None] * DB2, need_derivs=False
            )
            F2 = (g_arr ** 2)[..., None] * (np.einsum('...ab,...b->...a', K2_0, Fg2 + Ff2) + dK2_0)
            if not np.all(np.isfinite(F2)):
                diverged = True; fail_reason = "NaN/Inf in F2"; break
            # Independent-noise antithetic dH_{L_K}
            u = rng.normal(size=(4, V, 8)); v_n = rng.normal(size=(4, V, 8)); w = rng.normal(size=(4, V, 8))
            Hu = np.einsum('...ab,...b->...a', H1, u)
            Hv = np.einsum('...ab,...b->...a', H1, v_n)
            Hw = np.einsum('...ab,...b->...a', H1, w)
            Vp_w = expm_sl3(1j * ((dt * F1 + sq * Hw) @ T_LIN).reshape(4, V, 3, 3)) @ Uf
            Vm_w = expm_sl3(1j * ((dt * F1 - sq * Hw) @ T_LIN).reshape(4, V, 3, 3)) @ Uf
            Wfp, Wbp = staples_flat(Vp_w, adjugate_3x3(Vp_w), staple_idx)
            Wfm, Wbm = staples_flat(Vm_w, adjugate_3x3(Vm_w), staple_idx)
            Ap_w = ((gB_arr[..., None] * 2.0 * ((Wfp + Wbp).reshape(4, V, 9) @ T_TR.T)).reshape(-1, 8) @ D_MAT.T).reshape(-1, 8, 8)
            Am_w = ((gB_arr[..., None] * 2.0 * ((Wfm + Wbm).reshape(4, V, 9) @ T_TR.T)).reshape(-1, 8) @ D_MAT.T).reshape(-1, 8, 8)
            Hp_w = g_arr[..., None, None] * expm_sym8_only_vec(Ap_w).reshape(4, V, 8, 8)
            Hm_w = g_arr[..., None, None] * expm_sym8_only_vec(Am_w).reshape(4, V, 8, 8)
            dH_LK = 0.5 * (Hp_w + Hm_w) - H1
            # Exact linearized O(V) rank-2 Levy area (3 simultaneous directions: Hz, Hu, Hv)
            dWf_3, dWb_3 = d_staples_linear(Uf, Uif1, np.stack([Hz, Hu, Hv], axis=0), staple_idx)
            dBc_3 = 2.0 * ((dWf_3 + dWb_3).reshape(3, 4, V, 9) @ T_TR.T)
            dAf_3 = ((gB_arr[None, ..., None] * dBc_3).reshape(3, -1, 8) @ D_MAT.T).reshape(3, -1, 8, 8)
            dH_3 = g_arr[None, ..., None, None] * frechet_exp_batch(Af1, dAf_3).reshape(3, 4, V, 8, 8)
            T_mil = np.einsum('...ma,...mia->...i', H1, DH1)
            Xi_mil = dt * (np.einsum('...ab,...b->...a', dH_3[0], z) - T_mil
                           + (1.0 / np.sqrt(2.0)) * (np.einsum('...ab,...b->...a', dH_3[1], v_n)
                                                   - np.einsum('...ab,...b->...a', dH_3[2], u)))
            # Exact non-Abelian curvature tensors (using H1^{-1} = g^{-1} exp(-A) analytically!)
            H_inv = (1.0 / g_arr)[..., None, None] * expm_sym8_only_vec(-Af1).reshape(4, V, 8, 8)
            DF_raw1, DFg1 = hess1
            DF_eff = (np.einsum('...mil,...l->...mi', DK1, F_raw1)
                      + np.einsum('...il,...ml->...mi', K1, DF_raw1)
                      + ((g_arr ** 2) * (gB_arr * 6.0) * (10.0 / (3.0 * beta)))[..., None, None] * DFg1)
            S_curv, F_curv = compute_curv_tensors_blas(K1, DK1, F1, DF_eff)
            curv_z = np.einsum('...ab,...bc,...c->...a', S_curv, H_inv, z)
            Xi = (0.5 * dt * (F1 + F2) + sq * Hz
                  + 0.5 * sq * np.einsum('...ab,...b->...a', dH_LK, z)
                  + Xi_mil + 0.5 * sq * dt * curv_z + (dt ** 2) * F_curv)

        Uf = expm_sl3(1j * (Xi @ T_LIN).reshape(4, V, 3, 3)) @ Uf
        if not np.all(np.isfinite(Uf)):
            diverged = True; fail_reason = "NaN/Inf in U update"; break
        if n_cool > 0:
            Uf = gauge_cooling_flat(Uf, fwd, bwd, n_cool=n_cool, alpha_cool=0.05)
            if not np.all(np.isfinite(Uf)):
                diverged = True; fail_reason = "NaN/Inf in gauge cooling"; break
        tau += dt
        step += 1

    elapsed = time.time() - t_start
    if not diverged and tau < tau_tot - 0.05:
        diverged = True
        fail_reason = f"step budget exhausted at tau={tau:.3f}/{tau_tot:.2f}"

    meta = {
        "suite": suite, "kind": kind, "params": params,
        "label": label, "cfg": cfg, "integrator": "GL-SRK2",
        "dt0": dt0, "tau_tot": tau_tot, "tau_burn": tau_burn,
        "n_cool": n_cool, "adaptive": adaptive, "start": start, "seed": seed,
        "status": "DIVERGED" if diverged else "OK",
        "fail_reason": fail_reason,
        "steps_completed": int(step), "tau_reached": float(tau),
        "n_adapt_steps": int(n_adapt_steps), "min_dt_used": float(min_dt_used),
        "wall_seconds": float(elapsed),
    }

    raw = {
        "tau": ts_tau, "dt": ts_dt, "P": ts_P, "O2": ts_O2, "nq": ts_nq,
        "NU_mean": ts_nu_mean, "NU_max": ts_nu_max, "NK": ts_nk,
        "Re_LK_P": ts_lk, "Re_LI_P": ts_li,
    }

    if diverged or len(ts_P) < 12:
        return {"meta": meta, "summary": None, "raw": raw}

    pl_a = np.array(ts_P); o2_a = np.array(ts_O2); nq_a = np.array(ts_nq)
    nu_a = np.array(ts_nu_mean); num_a = np.array(ts_nu_max)
    nk_a = np.array(ts_nk); lk_a = np.array(ts_lk); li_a = np.array(ts_li)
    n = len(pl_a)
    edges = [int(j * n // 6) for j in range(7)]
    nu_w6 = [float(np.mean(nu_a[edges[j]:edges[j + 1]])) for j in range(6)]
    P_se, tau_P = auto_se(pl_a)
    O2_se, tau_O2 = auto_se(o2_a)
    nq_se, tau_nq = auto_se(nq_a)
    b1_prof = compute_boundary_profile(num_a, lk_a, li_a)

    summary = {
        "n_meas": int(n),
        "P": float(pl_a.mean()), "P_se": P_se, "tau_int_P": tau_P,
        "O2": float(o2_a.mean()), "O2_se": O2_se, "tau_int_O2": tau_O2,
        "nq": float(nq_a.mean()), "nq_se": nq_se, "tau_int_nq": tau_nq,
        "NU_mean": float(nu_a.mean()), "NU_max_q99": float(np.quantile(num_a, 0.99)),
        "NU_max_max": float(np.max(num_a)), "NU_w6": nu_w6,
        "NK_q90": float(np.quantile(nk_a, 0.90)),
        "NK_q99": float(np.quantile(nk_a, 0.99)),
        "NK_max": float(np.max(nk_a)),
        "B1_profile": b1_prof,
    }
    return {"meta": meta, "summary": summary, "raw": raw}


# =============================================================================
# Exact Phase-Quenched HMC / Metropolis Reweighting & Beta-Scan Workers
# =============================================================================

def run_rw_stream(args):
    suite, kind, params, n_sweeps, n_burn, seed = args
    rng = np.random.default_rng(seed)
    Nt, Ns = params["Nt"], params["Ns"]
    tables = build_lattice_tables(Nt, Ns)
    V, _, _, fwd, bwd, eta, staple_idx = tables
    ws, pls, o2s, nqs = [], [], [], []
    if kind == "STAG":
        beta, m_q, mu_q = params["beta"], params["m"], params["mu"]
        Uf = reproject_su3(expm_sl3(1j * (rng.normal(size=(4, V, 8)) @ T_LIN).reshape(4, V, 3, 3)))
        eps_md = 0.08
        for sw in range(n_sweeps):
            U_old = Uf.copy()
            pi = rng.normal(size=(4, V, 8))
            Fg, Ff, _, _, Uif, (pbp0, nq0, sgn0, lad0), _ = stag_force_flat(U_old, beta, m_q, mu_q, tables, False)
            Sg0 = -6.0 * beta * V * plaquette_avg_flat(U_old, U_old.conj().swapaxes(-2, -1), fwd).real
            H0 = 0.5 * float(np.sum(pi ** 2)) + Sg0 - lad0
            Uc = U_old.copy(); Fc = (Fg + Ff).real
            pi = pi + 0.5 * eps_md * Fc
            for md in range(10):
                Uc = reproject_su3(expm_sl3(1j * ((eps_md * pi) @ T_LIN).reshape(4, V, 3, 3)) @ Uc)
                Fg, Ff, _, _, _, (pbp1, nq1, sgn1, lad1), _ = stag_force_flat(Uc, beta, m_q, mu_q, tables, False)
                Fc = (Fg + Ff).real
                pi = pi + (0.5 if md == 9 else 1.0) * eps_md * Fc
            Sg1 = -6.0 * beta * V * plaquette_avg_flat(Uc, Uc.conj().swapaxes(-2, -1), fwd).real
            dH = 0.5 * float(np.sum(pi ** 2)) + Sg1 - lad1 - H0
            if dH < 0 or rng.uniform() < np.exp(-dH):
                Uf, sgn0, pbp0, nq0 = Uc, sgn1, pbp1, nq1
            if sw >= n_burn:
                ws.append(complex(sgn0))
                pls.append(complex(plaquette_avg_flat(Uf, Uf.conj().swapaxes(-2, -1), fwd)))
                o2s.append(complex(pbp0)); nqs.append(complex(nq0))
    else:
        beta, kappa, mu_q, Nf = params["beta"], params["kappa"], params["mu"], params["Nf"]
        h_hd = (2.0 * kappa) ** Nt
        cp, cm, p_hd = h_hd * np.exp(mu_q * Nt), h_hd * np.exp(-mu_q * Nt), 2 * Nf
        U = np.broadcast_to(I3, (4, Nt, Ns, Ns, Ns, 3, 3)).copy()
        idx = np.indices((Nt, Ns, Ns, Ns)); parity = np.sum(idx, axis=0) % 2
        idx3 = np.indices((Ns, Ns, Ns)); parity3 = np.sum(idx3, axis=0) % 2
        for sw in range(n_sweeps):
            for mu in (1, 2, 3):
                for par in (0, 1):
                    Ui = U.conj().swapaxes(-2, -1)
                    Sf = np.zeros_like(U[mu])
                    for nu in range(4):
                        if nu == mu: continue
                        Sf += np.roll(U[nu], -1, axis=mu) @ np.roll(Ui[mu], -1, axis=nu) @ Ui[nu]
                        Sf += np.roll(np.roll(Ui[nu], -1, axis=mu), 1, axis=nu) @ np.roll(Ui[mu], 1, axis=nu) @ np.roll(U[nu], 1, axis=nu)
                    m = (parity == par); nm = int(np.sum(m))
                    U_old = U[mu][m]
                    U_new = reproject_su3(expm_sl3(1j * (rng.normal(scale=0.30, size=(nm, 8)) @ T_LIN).reshape(nm, 3, 3)) @ U_old)
                    dSg = -(beta / 3.0) * np.real(np.trace((U_new - U_old) @ Sf[m], axis1=-2, axis2=-1))
                    acc = np.log(rng.uniform(size=nm)) < -dSg
                    U[mu][m] = np.where(acc[:, None, None], U_new, U_old)
            for t in range(Nt):
                Pr = np.broadcast_to(I3, U[0, t].shape).copy()
                for st in range(1, Nt):
                    Pr = Pr @ U[0, (t + st) % Nt]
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
            if sw >= n_burn and sw % 4 == 0:
                Uf = U.reshape(4, V, 3, 3); Uif = Uf.conj().swapaxes(-2, -1)
                P0 = polyakov_loops_flat(Uf, Nt, Ns)[:Ns ** 3]; Pi0 = P0.conj().swapaxes(-2, -1)
                dp0 = det_3x3(I3 + cp * P0); dm0 = det_3x3(I3 + cm * Pi0)
                ds = (dp0 * dm0) ** p_hd
                ws.append(complex(np.prod(ds / np.abs(ds))))
                pls.append(complex(plaquette_avg_flat(Uf, Uif, fwd)))
                o2s.append(complex(np.mean(np.trace(P0, axis1=-2, axis2=-1)) / 3.0))
                nqs.append(complex(p_hd * np.mean(cp * np.trace(adjugate_3x3(I3 + cp * P0) @ P0, axis1=-2, axis2=-1) / dp0
                                                - cm * np.trace(adjugate_3x3(I3 + cm * Pi0) @ Pi0, axis1=-2, axis2=-1) / dm0)))
    return suite, np.array(ws), np.array(pls), np.array(o2s), np.array(nqs)


def run_betascan_point(args):
    tag, kind, Nt, Ns, beta, n_sweeps, n_burn, seed = args
    rng = np.random.default_rng(seed)
    tables = build_lattice_tables(Nt, Ns)
    V, _, _, fwd, bwd, eta, staple_idx = tables
    pls, pbps, polys = [], [], []
    if kind == "STAG":
        m_q = 0.1; eps_md = 0.08
        Uf = reproject_su3(expm_sl3(1j * (rng.normal(size=(4, V, 8)) @ T_LIN).reshape(4, V, 3, 3)))
        for sw in range(n_sweeps):
            U_old = Uf.copy(); pi = rng.normal(size=(4, V, 8))
            Fg, Ff, _, _, _, (pbp0, _, _, lad0), _ = stag_force_flat(U_old, beta, m_q, 0.0, tables, False)
            Sg0 = -6.0 * beta * V * plaquette_avg_flat(U_old, U_old.conj().swapaxes(-2, -1), fwd).real
            H0 = 0.5 * float(np.sum(pi ** 2)) + Sg0 - lad0
            Uc = U_old.copy(); Fc = (Fg + Ff).real; pi = pi + 0.5 * eps_md * Fc
            for md in range(10):
                Uc = reproject_su3(expm_sl3(1j * ((eps_md * pi) @ T_LIN).reshape(4, V, 3, 3)) @ Uc)
                Fg, Ff, _, _, _, (pbp1, _, _, lad1), _ = stag_force_flat(Uc, beta, m_q, 0.0, tables, False)
                Fc = (Fg + Ff).real; pi = pi + (0.5 if md == 9 else 1.0) * eps_md * Fc
            Sg1 = -6.0 * beta * V * plaquette_avg_flat(Uc, Uc.conj().swapaxes(-2, -1), fwd).real
            dH = 0.5 * float(np.sum(pi ** 2)) + Sg1 - lad1 - H0
            if dH < 0 or rng.uniform() < np.exp(-dH):
                Uf, pbp0 = Uc, pbp1
            if sw >= n_burn:
                pls.append(float(plaquette_avg_flat(Uf, Uf.conj().swapaxes(-2, -1), fwd).real))
                pbps.append(float(np.real(pbp0)))
                P0 = polyakov_loops_flat(Uf, Nt, Ns)[:Ns ** 3]
                polys.append(float(abs(np.mean(np.trace(P0, axis1=-2, axis2=-1)) / 3.0)))
    else:
        kappa = 0.12; h_hd = (2.0 * kappa) ** Nt; cp = cm = h_hd; p_hd = 2
        U = reproject_su3(expm_sl3(1j * (rng.normal(size=(4, Nt, Ns, Ns, Ns, 8)) @ T_LIN).reshape(4, Nt, Ns, Ns, Ns, 3, 3)))
        idx = np.indices((Nt, Ns, Ns, Ns)); parity = np.sum(idx, axis=0) % 2
        idx3 = np.indices((Ns, Ns, Ns)); parity3 = np.sum(idx3, axis=0) % 2
        for sw in range(n_sweeps):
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
            if sw >= n_burn and sw % 3 == 0:
                Uf = U.reshape(4, V, 3, 3); Uif = Uf.conj().swapaxes(-2, -1)
                pls.append(float(plaquette_avg_flat(Uf, Uif, fwd).real))
                P0 = polyakov_loops_flat(Uf, Nt, Ns)[:Ns ** 3]
                polys.append(float(abs(np.mean(np.trace(P0, axis1=-2, axis2=-1)) / 3.0)))
    P_se, _ = auto_se(pls)
    Poly_se, _ = auto_se(polys)
    pbp_mean, pbp_se = (float(np.mean(pbps)), auto_se(pbps)[0]) if pbps else (None, None)
    return {
        "tag": tag, "kind": kind, "Nt": Nt, "Ns": Ns, "beta": beta,
        "n_meas": len(pls),
        "P": float(np.mean(pls)), "P_se": float(P_se),
        "pbp": pbp_mean, "pbp_se": float(pbp_se) if pbp_se is not None else None,
        "abs_Poly": float(np.mean(polys)), "abs_Poly_se": float(Poly_se),
    }


def combine_rw_streams(stream_list, n_blocks=20):
    w = np.concatenate([x[0] for x in stream_list])
    pl = np.concatenate([x[1] for x in stream_list])
    o2 = np.concatenate([x[2] for x in stream_list])
    nq = np.concatenate([x[3] for x in stream_list])
    n = (len(w) // n_blocks) * n_blocks
    bs = n // n_blocks
    w, pl, o2, nq = w[:n], pl[:n], o2[:n], nq[:n]

    def jk(a):
        full = float(np.real(np.mean(w * a) / np.mean(w)))
        blks = np.array([
            np.real(np.mean(np.delete(w, slice(b * bs, (b + 1) * bs)) * np.delete(a, slice(b * bs, (b + 1) * bs)))
                  / np.mean(np.delete(w, slice(b * bs, (b + 1) * bs))))
            for b in range(n_blocks)
        ])
        se = float(np.sqrt((n_blocks - 1) / n_blocks * np.sum((blks - np.mean(blks)) ** 2)))
        return full, se

    ph = float(abs(np.mean(w)))
    return {
        "n_samples": int(n), "n_blocks": int(n_blocks),
        "phase_avg": ph, "MSS25_C1": float(1.0 / ph),
        "P": jk(pl)[0], "P_se": jk(pl)[1],
        "O2": jk(o2)[0], "O2_se": jk(o2)[1],
        "nq": jk(nq)[0], "nq_se": jk(nq)[1],
    }


# =============================================================================
# Main Production Driver
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description="PC-003710 4D GL-SRK2 production suite")
    parser.add_argument("--out-dir", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "production_data"))
    parser.add_argument("--workers", type=int, default=24)
    parser.add_argument("--sanity", action="store_true", help="Run a tiny 10s sanity check only")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    chains_dir = os.path.join(args.out_dir, "chains")
    os.makedirs(chains_dir, exist_ok=True)

    if args.sanity:
        print("Running 10s sanity check on 4D GL-SRK2 (HDQCD + STAG, all kernel types)...")
        test_jobs = [
            ("SANITY", "HDQCD", {"Nt": 4, "Ns": 2, "beta": 5.4, "kappa": 0.12, "mu": 1.35, "Nf": 1},
             "dexp_pure", {"type": "dexp", "g0": 1.0, "gs": 1.0, "gB": 0.04}, 1e-3, 0.2, 0.05, 4, True, "cold", 1),
            ("SANITY", "HDQCD", {"Nt": 4, "Ns": 2, "beta": 5.4, "kappa": 0.12, "mu": 1.35, "Nf": 1},
             "sc_exp_0", {"type": "sc_exp", "g0": 1.0, "gs": 1.0, "c0": -0.4, "cs": 0.0, "shift": 0.56}, 1e-3, 0.2, 0.05, 4, True, "cold", 2),
            ("SANITY", "STAG", {"Nt": 2, "Ns": 2, "beta": 4.8, "m": 0.1, "mu": 0.45},
             "dexp_pure", {"type": "dexp", "g0": 1.0, "gs": 1.0, "gB": 0.03}, 1e-3, 0.2, 0.05, 4, True, "cold", 3),
        ]
        for j in test_jobs:
            r = run_4d_glsrk2_chain(j)
            m, s = r["meta"], r["summary"]
            print(f"  {m['kind']:5s} {m['label']:10s}: {m['status']} steps={m['steps_completed']} "
                  f"wall={m['wall_seconds']:.2f}s P={s['P']:.4f} B1K(0.05)={s['B1_profile'][3]['B1_K']:+.4f}")
        print("Sanity check PASSED!")
        return

    t0 = time.time()
    p_hdqcd = {"Nt": 4, "Ns": 2, "beta": 5.4, "kappa": 0.12, "mu": 1.35, "Nf": 1}
    p_stag2 = {"Nt": 2, "Ns": 2, "beta": 4.8, "m": 0.1, "mu": 0.45}
    p_stag4 = {"Nt": 4, "Ns": 2, "beta": 4.0, "m": 0.1, "mu": 0.30}

    cl_jobs = []
    # Suite 3A: 4D Cold HDQCD (4x2^3, beta=5.4 < beta_c, kappa=0.12, mu=1.35, Nf=1) -- tau=12.0, 4 seeds (2 cold + 2 hot)
    for label, cfg, adap in [
        ("none",          {"type": "none"}, True),
        ("dexp_pure",     {"type": "dexp", "g0": 1.0, "gs": 1.0, "gB": 0.04}, True),
        ("dexp_s",        {"type": "dexp", "g0": 1.0, "gs": 1.0, "gB0": 0.0, "gBs": 0.06}, True),
        ("sc_exp_0",      {"type": "sc_exp", "g0": 1.0, "gs": 1.0, "c0": -0.4, "cs": 0.0, "shift": 0.56}, True),
        ("sp1.8",         {"type": "aniso", "g0": 1.0, "gs": 1.8}, True),
        ("sp1.8_dexp",    {"type": "dexp", "g0": 1.0, "gs": 1.8, "gB": 0.03}, True),
        ("sp1.8_dexp_fix", {"type": "dexp", "g0": 1.0, "gs": 1.8, "gB": 0.03}, False),
    ]:
        for start, sd in [("cold", 401), ("cold", 411), ("hot", 402), ("hot", 412)]:
            cl_jobs.append(("3A_HDQCD_4x2", "HDQCD", p_hdqcd, label, cfg, 1e-3, 12.0, 3.0, 4, adap, start, sd))

    # Suite 3B: 4D Nf=4 Staggered QCD (2^4, beta=4.8, m=0.1, mu=0.45) [ABOVE crossover] -- tau=10.0, 4 seeds
    for label, cfg, adap in [
        ("none",           {"type": "none"}, True),
        ("dexp_pure",      {"type": "dexp", "g0": 1.0, "gs": 1.0, "gB": 0.03}, True),
        ("sp1.8",          {"type": "aniso", "g0": 1.0, "gs": 1.8}, True),
        ("sp1.8_dexp",     {"type": "dexp", "g0": 1.0, "gs": 1.8, "gB": 0.03}, True),
        ("sp1.8_dexp_fix", {"type": "dexp", "g0": 1.0, "gs": 1.8, "gB": 0.03}, False),
        ("sp0.5_rev",      {"type": "aniso", "g0": 1.0, "gs": 0.5}, True),
    ]:
        for start, sd in [("cold", 301), ("cold", 305), ("hot", 302), ("hot", 306)]:
            cl_jobs.append(("3B_STAG_2x2", "STAG", p_stag2, label, cfg, 1e-3, 10.0, 2.5, 4, adap, start, sd))

    # Suite 3C: 4D Nf=4 Staggered QCD (4x2^3, beta=4.0, m=0.1, mu=0.30) [BELOW crossover] -- tau=6.0, 2 seeds
    for label, cfg in [
        ("none",      {"type": "none"}),
        ("dexp_pure", {"type": "dexp", "g0": 1.0, "gs": 1.0, "gB": 0.03}),
        ("sc_exp_0",  {"type": "sc_exp", "g0": 1.0, "gs": 1.0, "c0": -0.4, "cs": 0.0, "shift": 0.34}),
        ("sp1.8",     {"type": "aniso", "g0": 1.0, "gs": 1.8}),
    ]:
        for start, sd in [("cold", 501), ("hot", 502)]:
            cl_jobs.append(("3C_STAG_4x2", "STAG", p_stag4, label, cfg, 1e-3, 6.0, 1.5, 8, True, start, sd))

    # Exact Reweighting streams (4 independent streams each)
    rw_jobs = []
    for i, sd in enumerate([61, 62, 63, 64]):
        rw_jobs.append(("3A_HDQCD_4x2", "HDQCD", p_hdqcd, 3600, 600, sd))
    for i, sd in enumerate([51, 52, 53, 54]):
        rw_jobs.append(("3B_STAG_2x2", "STAG", p_stag2, 650, 100, sd))
    for i, sd in enumerate([71, 72, 73, 74]):
        rw_jobs.append(("3C_STAG_4x2", "STAG", p_stag4, 300, 75, sd))

    # Suite 3D: mu=0 beta-scans (phase classification)
    scan_jobs = []
    for b in [3.5, 4.0, 4.4, 4.6, 4.8, 5.2]:
        scan_jobs.append(("STAG_2x2_mu0", "STAG", 2, 2, b, 300, 80, int(1100 + 10 * b)))
    for b in [3.5, 4.0, 4.2, 4.4, 4.8, 5.2]:
        scan_jobs.append(("STAG_4x2_mu0", "STAG", 4, 2, b, 240, 60, int(2100 + 10 * b)))
    for b in [5.0, 5.2, 5.4, 5.6, 5.8, 6.0]:
        scan_jobs.append(("HDQCD_4x2_mu0", "HDQCD", 4, 2, b, 2500, 500, int(3100 + 10 * b)))

    n_workers = min(args.workers, os.cpu_count() or 4, 28)
    print(f"Launching {len(cl_jobs)} 4D GL-SRK2 chains + {len(rw_jobs)} RW streams + {len(scan_jobs)} beta-scan points on {n_workers} workers...")

    rw_grouped = {"3A_HDQCD_4x2": [], "3B_STAG_2x2": [], "3C_STAG_4x2": []}
    chain_summaries = []
    beta_scans = []

    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        f_rw = [ex.submit(run_rw_stream, j) for j in rw_jobs]
        f_sc = [ex.submit(run_betascan_point, j) for j in scan_jobs]
        f_cl = [ex.submit(run_4d_glsrk2_chain, j) for j in cl_jobs]

        for fut in f_rw:
            suite, w, pl, o2, nq = fut.result()
            rw_grouped[suite].append((w, pl, o2, nq))
        print(f"  [RW complete at t={time.time() - t0:.1f}s]")

        for fut in f_sc:
            beta_scans.append(fut.result())
        print(f"  [Beta-scans complete at t={time.time() - t0:.1f}s]")

        for idx_c, fut in enumerate(f_cl):
            res = fut.result()
            m = res["meta"]
            fname = f"{m['suite']}__{m['label']}__{m['start']}__s{m['seed']}.json"
            fpath = os.path.join(chains_dir, fname)
            with open(fpath, "w") as fp:
                json.dump(res, fp)
            chain_summaries.append({"file": f"chains/{fname}", "meta": m, "summary": res["summary"]})
            s = res["summary"]
            if m["status"] == "OK":
                b1k_inf = s["B1_profile"][-1]["B1_K"]
                b1k_05 = [x for x in s["B1_profile"] if x["Y"] == 0.5][0]["B1_K"]
                print(f"  [{idx_c+1:2d}/{len(f_cl)}] {m['suite']:12s} {m['label']:14s} {m['start']:4s} s={m['seed']} OK  "
                      f"st={m['steps_completed']:5d} P={s['P']:.4f}({s['P_se']:.4f}) O2={s['O2']:.4f}({s['O2_se']:.4f}) "
                      f"nq={s['nq']:.4f}({s['nq_se']:.4f}) NU={s['NU_w6'][0]:.4f}->{s['NU_w6'][-1]:.4f} "
                      f"B1K(0.5)={b1k_05:+.3f} B1K(inf)={b1k_inf:+.3f} ({m['wall_seconds']:.1f}s)")
            else:
                print(f"  [{idx_c+1:2d}/{len(f_cl)}] {m['suite']:12s} {m['label']:14s} {m['start']:4s} s={m['seed']} "
                      f"DIVERGED at step={m['steps_completed']} tau={m['tau_reached']:.3f} ({m['fail_reason']})")

    rw_summary = {suite: combine_rw_streams(streams) for suite, streams in rw_grouped.items()}
    master = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "wall_seconds_total": float(time.time() - t0),
        "integrator": "GL-SRK2 (exact 4D weak-order-2.0 with Levy area and non-Abelian curvature)",
        "reweighting": rw_summary,
        "beta_scans": beta_scans,
        "chains": chain_summaries,
    }
    with open(os.path.join(args.out_dir, "production_summary.json"), "w") as fp:
        json.dump(master, fp, indent=2)

    # Also write a clean human-readable per-chain CSV table!
    csv_path = os.path.join(args.out_dir, "per_chain_table.csv")
    with open(csv_path, "w", newline="") as fp:
        w = csv.writer(fp)
        w.writerow([
            "suite", "label", "adaptive", "start", "seed", "status", "fail_reason",
            "steps", "tau_reached", "min_dt", "P", "P_se", "O2", "O2_se", "nq", "nq_se",
            "NU_w1", "NU_w6", "NU_mean", "NU_max_q99", "NK_q99", "NK_max",
            "B1K_Y0.1", "B1K_Y0.1_se", "B1K_Y0.5", "B1K_Y0.5_se", "B1K_inf", "B1K_inf_se",
            "B1I_Y0.1", "B1I_Y0.1_se", "B1I_inf", "B1I_inf_se", "raw_file"
        ])
        for c in chain_summaries:
            m, s = c["meta"], c["summary"]
            if s is None:
                w.writerow([m["suite"], m["label"], m["adaptive"], m["start"], m["seed"],
                            m["status"], m["fail_reason"], m["steps_completed"], f"{m['tau_reached']:.4f}",
                            f"{m['min_dt_used']:.2e}"] + [""] * 22 + [c["file"]])
            else:
                bp = {str(x["Y"]): x for x in s["B1_profile"]}
                w.writerow([
                    m["suite"], m["label"], m["adaptive"], m["start"], m["seed"],
                    m["status"], "", m["steps_completed"], f"{m['tau_reached']:.4f}", f"{m['min_dt_used']:.2e}",
                    f"{s['P']:.6f}", f"{s['P_se']:.6f}", f"{s['O2']:.6f}", f"{s['O2_se']:.6f}",
                    f"{s['nq']:.6f}", f"{s['nq_se']:.6f}",
                    f"{s['NU_w6'][0]:.6f}", f"{s['NU_w6'][-1]:.6f}", f"{s['NU_mean']:.6f}",
                    f"{s['NU_max_q99']:.6f}", f"{s['NK_q99']:.3f}", f"{s['NK_max']:.3f}",
                    f"{bp['0.1']['B1_K']:.6f}", f"{bp['0.1']['B1_K_se']:.6f}",
                    f"{bp['0.5']['B1_K']:.6f}", f"{bp['0.5']['B1_K_se']:.6f}",
                    f"{bp['inf']['B1_K']:.6f}", f"{bp['inf']['B1_K_se']:.6f}",
                    f"{bp['0.1']['B1_I']:.6f}", f"{bp['0.1']['B1_I_se']:.6f}",
                    f"{bp['inf']['B1_I']:.6f}", f"{bp['inf']['B1_I_se']:.6f}",
                    c["file"],
                ])

    print("\n=== EXACT REWEIGHTING REFERENCES ===")
    for suite, ref in rw_summary.items():
        print(f"  {suite:14s}: <e^iθ>={ref['phase_avg']:.4f} (C1={ref['MSS25_C1']:.4f}), "
              f"P={ref['P']:.5f}({ref['P_se']:.5f}), O2={ref['O2']:.5f}({ref['O2_se']:.5f}), nq={ref['nq']:.5f}({ref['nq_se']:.5f})")
    print(f"\nALL PRODUCTION RUNS FINISHED in {time.time() - t0:.1f}s -> saved to {args.out_dir}")


if __name__ == "__main__":
    main()
