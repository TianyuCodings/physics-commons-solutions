#!/usr/bin/env python3
"""
Independent verification script for PC-006695 (revision addressing Issue #12978):
"Conformal manifold of theta_B-dependent universality classes and exact marginality
 of baryon density in massless hot QCD"

Verifies every analytical identity, matrix, eigenvalue, integral, and numerical value
claimed in SOLUTION.md and CHANGES.md using only Python stdlib + numpy + scipy (no network).

Sections:
  1. One-loop all-s pure-L^{2s} singlet scalar spectrum and high-gradient breakdown
     in the (2+eps)D SU(N_f) PCM:
       (a) s=2 (4-derivative): Method 1 (covariant background-field Schwinger-DeWitt heat kernel,
           d_ext=2 & 4, term-by-term Ia/Ib/III_M/III_F) == Method 2 (direct 1-loop 4-point
           momentum-space Feynman diagrams in exponential coordinates U=exp(i g pi), N_f=2,3,4)
           == closed-form C(N_f) for N_f=2..6.
       (b) Closed-form s=2 left eigenoperators, SU(3) Cayley-Hamilton decoupling, and
           O(N) NLSM cross-check (N=3,4,5,6,10).
       (c) d=2 operator identity C_hat = (1/4)(J_A^2 - s N_f) (machine precision for N_f=2..6)
           and Casimir C_2(s*theta) = s N_f + s(s-1) on rank-1 nilpotent highest-weight
           polynomials (tr(M A))^s for N_f=2..6, s=2..6.
       (d) Complete 6-derivative (s=3) pure-L^6 spectrum in d=2 for N_f=2..6, cleanly separating
           the G_3D-singlet (C,S,R)=(+,+,+) sector (ranks 2,5,8,9,10) from the single (C,S,R)=(-,+,-)
           2D pseudoscalar operator (gamma_1 = +1 for N_f >= 3), plus general-d evanescent invariance
           checks on both O(N) NLSM (computed directly from the d-dim heat kernel, N=4,5,6,10) and
           SU(3) PCM (3 evanescent s=3 operators).
       (e) Complete (C,S,R)=(+,+,+) pure-L^{2s} heat-kernel spectra for s=2..6 (4..12 derivatives)
           at N_f=2 (O(4), reproducing Wegner / Castilla-Chakravarty eigenvalues) and N_f=3
           (complete Procesi bases of ranks 3,5,10,15,28, cross-checked against Freudenthal
           decomposition of Sym^s(8)).
       (f) Direct heat-kernel verification of the closed (s+1)-dimensional Cartan generating
           subspace H_s from det(I - x A - y B - w A B)^{-1} for ALL N_f=2..6 and s=2..6:
           reality, (C,S,R)=(+,+,+) invariance, closure under C_hat, spectrum
           {s - k - k(k-1)/N_f}, lowest eigenvalue gamma_{1,min}^{(2s)} = -s(s-1)/N_f,
           and naive one-loop marginality crossings d_m^{(s)}(N_f) -> 2^+ as s -> infinity.
  2. Non-perturbative Anomaly-OPE holonomy sum rule for SU(N_f)_{theta_B}:
       (a) Conservation and Bose symmetry of parity-odd <J_mu J_nu O_Delta>.
       (b) Analytic star-triangle formula C(Delta) & A(Delta) -> A(3) = 2 pi^4 / 3
           verified against both star-triangle decomposition and numerical quadrature for Delta in (2.2, 2.8).
       (c) Independent physical verification via 4D AdS_4 axion-Maxwell Witten diagram
           (I_raw/pi^2 = -3/8, confirming d(kappa)/d(theta_B) = -(8 pi^5 / 3) c_{J_L J_L O_B}^{odd}).
  3. Explicit d = 3 two-loop conformal perturbation theory exact-marginality sum rule:
       (a) Constant A^(3) = 9 pi / 8 + 9 pi / 8 = 9 pi / 4 (and reproduction of d = 4 A^(4) from arXiv:1709.01749).
       (b) 3D conformal blocks verified against 3D Casimir PDE and free 3D scalar correlator.
       (c) 3D integrated blocks G_{Delta, l}^{(3)} verified via 3D Delta=3 GFF sum rule,
           pole residue lim_{Delta->3} (Delta - 3) G_{Delta, 0}^{(3)} = 4 pi, and alternating
           signs up to spin l = 10.
       (d) Heuristic asymptotic OPE tail scale estimates Delta_*^(3) (and d=4 reproduction ~ 16.3),
           explicitly framed as heuristic asymptotic estimates per arXiv:1709.01749 Eq. (2.25).
  4. Algebraic no-go for Delta_0 <= 6 Skyrme 3-form multiplet recombination partners in
     SU(N_f) PCM (N_f = 2, 3, 4, 5): 5x6 descendant reduction matrix including div(K_1).
  5. Sharp N_f = 2 quantitative tests:
       (a) All-N 2-loop (4-eps)D anomalous dimension of B_tilde^{(N)} in O(N) Wilson-Fisher
           (verified via Feynman-parameter simplex identity, N=2 conservation, and N=3 benchmark
            -15/484 from arXiv:2507.12518 Eq. (15)), yielding N=4: Delta = 7 - 2 eps - (1/12) eps^2.
       (b) 5-loop (2+eps)D SU(2)_0 == O(4) NLSM series from arXiv:2612.12675 Eqs. (4.1)-(4.2),
           reproduction of arXiv:2603.09977 Supplemental Table I, and 4-/5-loop Pade-Borel analysis.
"""

import os

for _blas_var in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[_blas_var] = "1"

import time
from fractions import Fraction
from itertools import combinations_with_replacement, permutations
import numpy as np
from scipy import integrate
from scipy.optimize import brentq
from scipy.special import eval_legendre, factorial, gamma, poch, zeta


def su_n_generators(N):
    """Hermitian traceless generators T^a of SU(N) with tr(T^a T^b) = 1/2 delta^{ab}."""
    gens = []
    for i in range(N):
        for j in range(i + 1, N):
            M = np.zeros((N, N), dtype=complex)
            M[i, j] = 0.5
            M[j, i] = 0.5
            gens.append(M)
    for i in range(N):
        for j in range(i + 1, N):
            M = np.zeros((N, N), dtype=complex)
            M[i, j] = -0.5j
            M[j, i] = 0.5j
            gens.append(M)
    for k in range(1, N):
        M = np.zeros((N, N), dtype=complex)
        for i in range(k):
            M[i, i] = 1.0
        M[k, k] = -float(k)
        M /= np.sqrt(2.0 * k * (k + 1.0))
        gens.append(M)
    gens = np.array(gens)
    dim = len(gens)
    assert dim == N * N - 1
    gram = np.einsum("aij,bji->ab", gens, gens).real
    assert np.allclose(gram, 0.5 * np.eye(dim), atol=1e-13)
    comm = np.einsum("aik,bkj->abij", gens, gens) - np.einsum("bik,akj->abij", gens, gens)
    f = (-2j * np.einsum("abij,cji->abc", comm, gens)).real
    cas = np.einsum("acd,bcd->ab", f, f)
    assert np.allclose(cas, N * np.eye(dim), atol=1e-12)
    return gens, f


# ==============================================================================
# SECTION 1: ALL-s PURE-L^{2s} SINGLET SCALARS IN (2+eps)D SU(N_f) PCM
# ==============================================================================

def C_exact_4deriv(N):
    """Exact closed-form 4x4 1-loop matrix C(N_f) for {O1, O2, O3, O4} (N_f >= 4)."""
    return np.array([
        [0.0,       0.0,    1.0,  -1.0],
        [N / 4.0,  -N / 2.0, 0.5, -0.5],
        [3.0 / 8.0, -0.25,  0.0,  -N / 8.0],
        [0.25,     -0.5,    0.0,  -N / 4.0],
    ])


def C_method1_pcm(N, d_ext=2, d_loop=2.0, return_parts=False):
    """Method 1: Covariant background-field Schwinger-DeWitt heat kernel for SU(N) PCM."""
    gens, f = su_n_generators(N)
    dim = N * N - 1
    X = 1j * gens
    rng = np.random.default_rng(100 + N + 10 * d_ext)
    ns = 18
    Os = np.zeros((ns, 4))
    Res = np.zeros((ns, 4))
    Parts = np.zeros((4, ns, 4))  # Ia, Ib, III_M, III_F

    for s in range(ns):
        L_vec = rng.normal(size=(d_ext, dim))
        L = 1j * np.einsum("ma,aij->mij", L_vec, gens)
        B = np.einsum("mik,mkj->ij", L, L)
        trL2 = np.trace(B).real
        S_mn = L_vec @ L_vec.T
        Os[s] = [
            trL2**2,
            0.25 * np.sum(S_mn**2),
            np.trace(B @ B).real,
            np.einsum("mij,njk,mkl,nli->", L, L, L, L).real,
        ]

        calL = np.einsum("abc,mc->mab", f, L_vec)
        M = 0.25 * np.einsum("mac,mcb->ab", calL, calL)
        F = -0.25 * (
            np.einsum("mac,ncb->mnab", calL, calL)
            - np.einsum("nac,mcb->mnab", calL, calL)
        )

        V1 = -2.0 * trL2 * L_vec
        H1_tr = 2.0 * np.einsum("ma,mb->ab", L_vec, L_vec) - 2.0 * d_loop * trL2 * np.eye(dim)
        H1 = 2.0 * np.einsum("ma,nb->mnab", L_vec, L_vec) - 2.0 * trL2 * np.einsum(
            "mn,ab->mnab", np.eye(d_ext), np.eye(dim)
        )

        V2 = S_mn @ L_vec
        H2_tr = np.trace(S_mn) * np.eye(dim) + (1.0 + d_loop) * np.einsum("ma,mb->ab", L_vec, L_vec)
        H2 = (
            np.einsum("mn,ab->mnab", S_mn, np.eye(dim))
            + np.einsum("na,mb->mnab", L_vec, L_vec)
            + np.einsum("mn,qa,qb->mnab", np.eye(d_ext), L_vec, L_vec)
        )

        LB_BL = np.einsum("mik,kj->mij", L, B) + np.einsum("ik,mkj->mij", B, L)
        V3 = 2.0 * np.einsum("mij,aji->ma", LB_BL, X).real
        XL_LX = np.einsum("aik,mkj->maij", X, L) + np.einsum("mik,akj->maij", L, X)
        XX_sym = np.einsum("aik,bkj->abij", X, X) + np.einsum("bik,akj->abij", X, X)
        H3_tr = (
            2.0 * np.einsum("maij,mbji->ab", XL_LX, XL_LX).real
            + 2.0 * d_loop * np.einsum("ij,abji->ab", B, XX_sym).real
        )
        H3 = (
            2.0 * np.einsum("maij,nbji->mnab", XL_LX, XL_LX).real
            + 2.0 * np.einsum("mn,ij,abji->mnab", np.eye(d_ext), B, XX_sym).real
        )

        LML = np.einsum("nik,mkl,nlj->mij", L, L, L)
        V4 = 4.0 * np.einsum("mij,aji->ma", LML, X).real
        H4_tr = (
            4.0 * d_loop * np.einsum("aij,pjk,bkl,pli->ab", X, L, X, L).real
            + 4.0 * np.einsum("aij,bjk,ki->ab", X, X, B).real
            + 4.0 * np.einsum("aij,jk,bki->ab", X, B, X).real
        )
        H4 = (
            4.0 * np.einsum("mn,aij,pjk,bkl,pli->mnab", np.eye(d_ext), X, L, X, L).real
            + 4.0 * np.einsum("aij,bjk,mkl,nli->mnab", X, X, L, L).real
            + 4.0 * np.einsum("aij,njk,mkl,bli->mnab", X, L, L, X).real
        )

        for idx, (V, H, Htr) in enumerate([(V1, H1, H1_tr), (V2, H2, H2_tr), (V3, H3, H3_tr), (V4, H4, H4_tr)]):
            termIa = 0.125 * np.einsum("mnab,map,nbp->", H, calL, calL)
            termIb = -0.25 * np.einsum("ma,acb,mcb->", V, f, calL)
            termIII_M = -(0.5 / d_loop) * np.einsum("ab,ab->", Htr, M)
            termIII_F = +0.25 * np.einsum("mnab,mnab->", H, F)
            Parts[0, s, idx] = termIa
            Parts[1, s, idx] = termIb
            Parts[2, s, idx] = termIII_M
            Parts[3, s, idx] = termIII_F
            Res[s, idx] = termIa + termIb + termIII_M + termIII_F

    if N == 2:
        cols = [0, 1]
    elif N == 3:
        cols = [0, 1, 3]
    else:
        cols = [0, 1, 2, 3]
    C_T, _, _, _ = np.linalg.lstsq(Os[:, cols], Res[:, cols], rcond=None)
    C = C_T.T
    err = np.max(np.abs(Os[:, cols] @ C_T - Res[:, cols]))
    assert err < 1e-10, f"Method 1 fit error too large for N={N}: {err}"
    if return_parts:
        part_mats = [np.linalg.lstsq(Os[:, cols], Parts[p][:, cols], rcond=None)[0].T for p in range(4)]
        return C, part_mats
    return C


def bubble_scalar_UV(P, vecs_k, vecs_q, has_kq=0):
    """Exact UV pole (coeff of I_div = -1/(2 pi eps)) in d=2 for 1-loop massless bubble integrals."""
    P2 = np.dot(P, P)
    if has_kq == 2:
        assert len(vecs_k) == 0 and len(vecs_q) == 0
        return -0.5 * P2
    if has_kq == 1:
        res = 0.5 * P2 * bubble_scalar_UV(P, vecs_k, vecs_q, 0)
        if len(vecs_q) == 0:
            prod_Pv = 1.0
            for v in vecs_k:
                prod_Pv *= np.dot(P, v)
            res += -0.5 * prod_Pv
        if len(vecs_k) == 0:
            prod_Pw = 1.0
            for w in vecs_q:
                prod_Pw *= np.dot(P, w)
            res += -0.5 * prod_Pw
        return res

    nk, nq = len(vecs_k), len(vecs_q)
    if nk + nq < 2:
        return 0.0
    if nk == 1 and nq == 1:
        return -0.5 * np.dot(vecs_k[0], vecs_q[0])
    if nk == 2 and nq == 0:
        return +0.5 * np.dot(vecs_k[0], vecs_k[1])
    if nk == 0 and nq == 2:
        return +0.5 * np.dot(vecs_q[0], vecs_q[1])
    if nk == 2 and nq == 1:
        v1, v2 = vecs_k
        w = vecs_q[0]
        return -0.25 * (
            np.dot(v1, w) * np.dot(P, v2)
            - np.dot(v1, v2) * np.dot(P, w)
            + np.dot(w, v2) * np.dot(P, v1)
        )
    if nk == 1 and nq == 2:
        v = vecs_k[0]
        w1, w2 = vecs_q
        return -0.25 * (
            np.dot(v, w1) * np.dot(P, w2)
            - np.dot(w1, w2) * np.dot(P, v)
            + np.dot(v, w2) * np.dot(P, w1)
        )
    if nk == 3 and nq == 0:
        v1, v2, v3 = vecs_k
        return 0.25 * (
            np.dot(v1, v2) * np.dot(P, v3)
            + np.dot(v1, v3) * np.dot(P, v2)
            + np.dot(v2, v3) * np.dot(P, v1)
        )
    if nk == 0 and nq == 3:
        w1, w2, w3 = vecs_q
        return 0.25 * (
            np.dot(w1, w2) * np.dot(P, w3)
            + np.dot(w1, w3) * np.dot(P, w2)
            + np.dot(w2, w3) * np.dot(P, w1)
        )
    if nk == 2 and nq == 2:
        v1, v2 = vecs_k
        w1, w2 = vecs_q
        s4 = (
            np.dot(v1, w1) * np.dot(v2, w2)
            + np.dot(v1, v2) * np.dot(w1, w2)
            + np.dot(v1, w2) * np.dot(w1, v2)
        )
        l2 = (
            -(1.0 / 6.0) * np.dot(v1, w1) * np.dot(P, v2) * np.dot(P, w2)
            + (1.0 / 3.0) * np.dot(v1, v2) * np.dot(P, w1) * np.dot(P, w2)
            - (1.0 / 6.0) * np.dot(v1, w2) * np.dot(P, w1) * np.dot(P, v2)
            - (1.0 / 6.0) * np.dot(w1, v2) * np.dot(P, v1) * np.dot(P, w2)
            + (1.0 / 3.0) * np.dot(w1, w2) * np.dot(P, v1) * np.dot(P, v2)
            - (1.0 / 6.0) * np.dot(v2, w2) * np.dot(P, v1) * np.dot(P, w1)
        )
        return -(P2 / 24.0) * s4 + 0.5 * l2
    if nk == 3 and nq == 1:
        v1, v2, v3 = vecs_k
        w = vecs_q[0]
        s4 = (
            np.dot(v1, v2) * np.dot(v3, w)
            + np.dot(v1, v3) * np.dot(v2, w)
            + np.dot(v2, v3) * np.dot(v1, w)
        )
        l2 = (
            +(1.0 / 6.0) * np.dot(v1, v2) * np.dot(P, v3) * np.dot(P, w)
            + (1.0 / 6.0) * np.dot(v1, v3) * np.dot(P, v2) * np.dot(P, w)
            + (1.0 / 6.0) * np.dot(v2, v3) * np.dot(P, v1) * np.dot(P, w)
            - (1.0 / 3.0) * np.dot(v1, w) * np.dot(P, v2) * np.dot(P, v3)
            - (1.0 / 3.0) * np.dot(v2, w) * np.dot(P, v1) * np.dot(P, v3)
            - (1.0 / 3.0) * np.dot(v3, w) * np.dot(P, v1) * np.dot(P, v2)
        )
        return +(P2 / 24.0) * s4 + 0.5 * l2
    if nk == 1 and nq == 3:
        return bubble_scalar_UV(P, vecs_q, vecs_k, 0)
    raise ValueError(f"Unhandled nk={nk}, nq={nq}")


def C_method2_feynman_pcm(N):
    """Method 2: Direct 1-loop 4-point Feynman diagrams in exponential coordinates U = exp(i g pi)."""
    gens, f = su_n_generators(N)
    dim = N * N - 1
    T2 = np.einsum("aik,bkj->abij", gens, gens)
    tr4 = np.einsum("abij,cdji->abcd", T2, T2)
    F4 = np.einsum("eab,ecd->abcd", f, f)
    perms24 = list(permutations(range(4)))

    def tree_O(ps, cols):
        out = np.zeros(4, dtype=complex)
        for perm in perms24:
            p0, p1, p2, p3 = [ps[k] for k in perm]
            a0, a1, a2, a3 = [cols[k] for k in perm]
            d01 = np.dot(p0, p1)
            d23 = np.dot(p2, p3)
            d02 = np.dot(p0, p2)
            d13 = np.dot(p1, p3)
            if a0 == a1 and a2 == a3:
                out[0] += 0.25 * d01 * d23
            if a0 == a2 and a1 == a3:
                out[1] += 0.25 * d01 * d23
            t4 = tr4[a0, a1, a2, a3]
            out[2] += t4 * d01 * d23
            out[3] += t4 * d02 * d13
        return out

    def tadpole_O(ps, cols):
        out = -(2.0 * N / 3.0) * tree_O(ps, cols)
        for perm in perms24:
            p0, p1, p2, p3 = [ps[k] for k in perm]
            a = [cols[k] for k in perm]
            d01 = np.dot(p0, p1)
            d23 = np.dot(p2, p3)
            d02 = np.dot(p0, p2)
            d13 = np.dot(p1, p3)
            for u in range(4):
                for v in range(u + 1, 4):
                    F_uv = 0.25 * F4[a[u], :, a[v], :]

                    def contract_delta(p_pair1, p_pair2):
                        if (u, v) == p_pair1:
                            return np.trace(F_uv) if a[p_pair2[0]] == a[p_pair2[1]] else 0.0
                        if (u, v) == p_pair2:
                            return np.trace(F_uv) if a[p_pair1[0]] == a[p_pair1[1]] else 0.0
                        if u in p_pair1:
                            other_u = p_pair1[1] if p_pair1[0] == u else p_pair1[0]
                            other_v = p_pair2[1] if p_pair2[0] == v else p_pair2[0]
                        else:
                            other_u = p_pair2[1] if p_pair2[0] == u else p_pair2[0]
                            other_v = p_pair1[1] if p_pair1[0] == v else p_pair1[0]
                        return F_uv[a[other_u], a[other_v]]

                    out[0] += 0.25 * contract_delta((0, 1), (2, 3)) * d01 * d23
                    out[1] += 0.25 * contract_delta((0, 2), (1, 3)) * d01 * d23
                    idx = [a[0], a[1], a[2], a[3]]
                    idx[u] = slice(None)
                    idx[v] = slice(None)
                    val_tr4 = np.sum(F_uv * tr4[tuple(idx)])
                    out[2] += val_tr4 * d01 * d23
                    out[3] += val_tr4 * d02 * d13
        return out

    def bubble_O(ps, cols):
        out = np.zeros(4, dtype=complex)
        pairs = [(0, 1, 2, 3), (0, 2, 1, 3), (0, 3, 1, 2), (1, 2, 0, 3), (1, 3, 0, 2), (2, 3, 0, 1)]
        pair_to_kind = {(0, 1): 0, (0, 2): 1, (0, 3): 2, (1, 2): 3, (1, 3): 4, (2, 3): 5}

        def pairing_id(x, y):
            p = (min(x, y), max(x, y))
            if p in ((0, 1), (2, 3)):
                return 0
            if p in ((0, 2), (1, 3)):
                return 1
            return 2

        for r, s, t, u in pairs:
            pr, ps_, pt, pu = ps[r], ps[s], ps[t], ps[u]
            ar, as_, at, au = cols[r], cols[s], cols[t], cols[u]
            P = pr + ps_

            V_mat = np.zeros((6, dim, dim))
            for perm in perms24:
                i0, i1, i2, i3 = perm
                knd = pair_to_kind[(min(i1, i3), max(i1, i3))]
                sgn = (-1 if i1 >= 2 else 1) * (-1 if i3 >= 2 else 1)
                idx = [None] * 4
                pos_c1 = pos_c2 = None
                for slot, leg in enumerate(perm):
                    if leg == 0:
                        idx[slot] = ar
                    elif leg == 1:
                        idx[slot] = as_
                    elif leg == 2:
                        idx[slot] = slice(None)
                        pos_c1 = slot
                    else:
                        idx[slot] = slice(None)
                        pos_c2 = slot
                M = F4[tuple(idx)]
                if pos_c1 > pos_c2:
                    M = M.T
                V_mat[knd] += -(1.0 / 24.0) * sgn * M

            O_mat = np.zeros((4, 3, dim, dim), dtype=complex)
            for perm in perms24:
                i0, i1, i2, i3 = perm
                pid_01 = pairing_id(i0, i1)
                pid_02 = pairing_id(i0, i2)

                def d_mat(x, y, z, w):
                    def leg_val(lg):
                        return at if lg == 0 else (au if lg == 1 else -1)
                    if {x, y} == {2, 3}:
                        return np.eye(dim) if leg_val(z) == leg_val(w) else np.zeros((dim, dim))
                    if {z, w} == {2, 3}:
                        return np.eye(dim) if leg_val(x) == leg_val(y) else np.zeros((dim, dim))
                    M = np.zeros((dim, dim))
                    if 2 in (x, y):
                        c1_val = leg_val(y if x == 2 else x)
                        c2_val = leg_val(w if z == 3 else z)
                    else:
                        c2_val = leg_val(y if x == 3 else x)
                        c1_val = leg_val(w if z == 2 else z)
                    M[c1_val, c2_val] = 1.0
                    return M

                O_mat[0, pid_01] += 0.25 * d_mat(i0, i1, i2, i3)
                O_mat[1, pid_01] += 0.25 * d_mat(i0, i2, i1, i3)
                idx = [None] * 4
                pos_c1 = pos_c2 = None
                for slot, leg in enumerate(perm):
                    if leg == 0:
                        idx[slot] = at
                    elif leg == 1:
                        idx[slot] = au
                    elif leg == 2:
                        idx[slot] = slice(None)
                        pos_c1 = slot
                    else:
                        idx[slot] = slice(None)
                        pos_c2 = slot
                M4 = tr4[tuple(idx)]
                if pos_c1 > pos_c2:
                    M4 = M4.T
                O_mat[2, pid_01] += M4
                O_mat[3, pid_02] += M4

            I_bub = np.zeros((6, 3), dtype=complex)
            pr_ps = np.dot(pr, ps_)
            pt_pu = np.dot(pt, pu)
            I_bub[0, 0] = pr_ps * pt_pu * bubble_scalar_UV(P, [], [], 1)
            I_bub[0, 1] = pr_ps * bubble_scalar_UV(P, [pt], [pu], 0)
            I_bub[0, 2] = pr_ps * bubble_scalar_UV(P, [pu], [pt], 0)
            I_bub[1, 0] = pt_pu * bubble_scalar_UV(P, [pr], [], 1)
            I_bub[1, 1] = bubble_scalar_UV(P, [pr, pt], [pu], 0)
            I_bub[1, 2] = bubble_scalar_UV(P, [pr, pu], [pt], 0)
            I_bub[2, 0] = pt_pu * bubble_scalar_UV(P, [], [pr], 1)
            I_bub[2, 1] = bubble_scalar_UV(P, [pt], [pr, pu], 0)
            I_bub[2, 2] = bubble_scalar_UV(P, [pu], [pr, pt], 0)
            I_bub[3, 0] = pt_pu * bubble_scalar_UV(P, [ps_], [], 1)
            I_bub[3, 1] = bubble_scalar_UV(P, [ps_, pt], [pu], 0)
            I_bub[3, 2] = bubble_scalar_UV(P, [ps_, pu], [pt], 0)
            I_bub[4, 0] = pt_pu * bubble_scalar_UV(P, [], [ps_], 1)
            I_bub[4, 1] = bubble_scalar_UV(P, [pt], [ps_, pu], 0)
            I_bub[4, 2] = bubble_scalar_UV(P, [pu], [ps_, pt], 0)
            I_bub[5, 0] = pt_pu * bubble_scalar_UV(P, [], [], 2)
            I_bub[5, 1] = bubble_scalar_UV(P, [pt], [pu], 1)
            I_bub[5, 2] = bubble_scalar_UV(P, [pu], [pt], 1)

            color_overlap = np.einsum("kab,opab->okp", V_mat, O_mat)
            out += 0.5 * np.einsum("okp,kp->o", color_overlap, I_bub)
        return out

    rng = np.random.default_rng(2026 + N)
    ns = 10
    Trees = np.zeros((ns, 4), dtype=complex)
    Loops = np.zeros((ns, 4), dtype=complex)
    for s in range(ns):
        th = rng.uniform(0.2, 2.8)
        ph = rng.uniform(0.0, 2.0 * np.pi)
        p0 = np.array([1j, 0.0, 0.0, 1.0])
        p1 = np.array([1j, 0.0, 0.0, -1.0])
        p2 = np.array([-1j, np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)])
        p3 = -p0 - p1 - p2
        ps = [p0, p1, p2, p3]
        cols = rng.integers(0, dim, size=4)
        T = tree_O(ps, cols)
        while np.linalg.norm(T) < 1e-6:
            cols = rng.integers(0, dim, size=4)
            T = tree_O(ps, cols)
        Trees[s] = T
        Loops[s] = tadpole_O(ps, cols) + bubble_O(ps, cols) - (N / 3.0) * T

    idx = [0, 1] if N == 2 else ([0, 1, 3] if N == 3 else [0, 1, 2, 3])
    C_T, _, _, _ = np.linalg.lstsq(Trees[:, idx], Loops[:, idx], rcond=None)
    err = np.max(np.abs(Trees[:, idx] @ C_T - Loops[:, idx]))
    assert err < 1e-11, f"Method 2 fit error too large for N={N}: {err}"
    return C_T.T.real


def apply_C_d2_batch(eval_batch_fn, L_vec, f, N, s_deg):
    """Exact evaluation of the d=2 heat-kernel contraction operator C_hat on any homogeneous
    degree-(s,s) pure-L^{2s} operator vector via exact polynomial interpolation along K's eigenbasis."""
    dim = N * N - 1
    c0 = eval_batch_fn(L_vec[None, :, :])[0]
    calL = np.einsum("abc,mc->mab", f, L_vec)
    M = 0.25 * np.einsum("mac,mcb->ab", calL, calL)
    F = -0.25 * (
        np.einsum("mac,ncb->mnab", calL, calL)
        - np.einsum("nac,mcb->mnab", calL, calL)
    )
    K = (
        0.125 * np.einsum("map,nbp->manb", calL, calL)
        - 0.25 * np.einsum("mn,ab->manb", np.eye(2), M)
        + 0.25 * np.einsum("mnab->manb", F)
    ).reshape(2 * dim, 2 * dim)
    ev, vecs = np.linalg.eigh(K)
    ts = np.linspace(0.3, 1.2, s_deg)
    V = np.column_stack([ts**(2 * k) for k in range(1, s_deg + 1)])
    w_c2 = np.linalg.inv(V)[0]
    us = vecs.T.reshape(2 * dim, 2, dim)
    L_plus = L_vec[None, None, :, :] + ts[None, :, None, None] * us[:, None, :, :]
    L_minus = L_vec[None, None, :, :] - ts[None, :, None, None] * us[:, None, :, :]
    all_L = np.concatenate([L_plus.reshape(-1, 2, dim), L_minus.reshape(-1, 2, dim)], axis=0)
    vals = eval_batch_fn(all_L)
    n_half = 2 * dim * s_deg
    v_plus = vals[:n_half].reshape(2 * dim, s_deg, -1)
    v_minus = vals[n_half:].reshape(2 * dim, s_deg, -1)
    ev_s = 0.5 * (v_plus + v_minus) - c0[None, None, :]
    d2 = 2.0 * np.einsum("t,kto->ko", w_c2, ev_s)
    return -(0.5 * s_deg * N) * c0 + np.einsum("k,ko->o", ev, d2)


def eval_cartan_batch(L_vecs, gens, s_deg):
    """Vectorized evaluation of Q_{s,r}(A, B) = [x^r y^r w^{s-r}] det(I - x A - y B - w A B)^{-1}
    spanning the exact closed (s+1)-dimensional Cartan subspace H_s (r = 0..s)."""
    B_sz = L_vecs.shape[0]
    N = gens.shape[1]
    L = 1j * np.einsum("bma,aij->bmij", L_vecs, gens)
    A = L[:, 0] - 1j * L[:, 1]
    B = L[:, 0] + 1j * L[:, 1]
    AB = A @ B
    I_N = np.broadcast_to(np.eye(N, dtype=complex), (B_sz, N, N))
    W = {(0, 0, 0): I_N}
    p = {}
    for k in range(1, 2 * s_deg + 1):
        for dw in range(min(k, s_deg) + 1):
            for dx in range(min(k - dw, s_deg - dw) + 1):
                dy = k - dw - dx
                if dy < 0 or dy > s_deg - dw:
                    continue
                M = np.zeros((B_sz, N, N), dtype=complex)
                if dx > 0 and (dx - 1, dy, dw) in W:
                    M += A @ W[(dx - 1, dy, dw)]
                if dy > 0 and (dx, dy - 1, dw) in W:
                    M += B @ W[(dx, dy - 1, dw)]
                if dw > 0 and (dx, dy, dw - 1) in W:
                    M += AB @ W[(dx, dy, dw - 1)]
                W[(dx, dy, dw)] = M
                p[(dx, dy, dw)] = np.trace(M, axis1=1, axis2=2) / k
    H = {(0, 0, 0): np.ones(B_sz, dtype=complex)}
    for k in range(1, 2 * s_deg + 1):
        for dw in range(min(k, s_deg) + 1):
            for dx in range(min(k - dw, s_deg - dw) + 1):
                dy = k - dw - dx
                if dy < 0 or dy > s_deg - dw:
                    continue
                acc = np.zeros(B_sz, dtype=complex)
                for (a, b, c), pv in p.items():
                    if a <= dx and b <= dy and c <= dw and (dx - a, dy - b, dw - c) in H:
                        acc += (a + b + c) * pv * H[(dx - a, dy - b, dw - c)]
                H[(dx, dy, dw)] = acc / k
    return np.stack([H[(r, r, s_deg - r)] for r in range(s_deg + 1)], axis=-1)


def decompose_sym_adj_su3(s_deg):
    """Exact decomposition of Sym^s(8) for SU(3) via Freudenthal weight multiplicities."""
    ws = []
    for i in range(3):
        for j in range(3):
            if i != j:
                v = [0, 0, 0]
                v[i] = 1
                v[j] = -1
                ws.append(tuple(v))
    ws.extend([(0, 0, 0), (0, 0, 0)])
    mult = {}
    for comb in combinations_with_replacement(range(len(ws)), s_deg):
        w = tuple(sum(ws[c][k] for c in comb) for k in range(3))
        mult[w] = mult.get(w, 0) + 1

    pos_roots = [(1, -1, 0), (0, 1, -1), (1, 0, -1)]
    rho = (1, 0, -1)

    def ip(x, y):
        return x[0] * y[0] + x[1] * y[1] + x[2] * y[2]

    def irrep_weights(p, q):
        w_hw = ((2 * p + q) // 3, (-p + q) // 3, (-p - 2 * q) // 3)
        c_hw = ip((w_hw[0] + 1, w_hw[1], w_hw[2] - 1), (w_hw[0] + 1, w_hw[1], w_hw[2] - 1))
        wmult = {w_hw: 1}
        by_level = {0: {w_hw}}
        for lvl in range(1, 2 * (p + q) + 1):
            cands = set()
            for w in by_level[lvl - 1]:
                for r in [(1, -1, 0), (0, 1, -1)]:
                    wn = (w[0] - r[0], w[1] - r[1], w[2] - r[2])
                    sw = sorted(wn, reverse=True)
                    if sw[0] <= w_hw[0] and sw[0] + sw[1] <= w_hw[0] + w_hw[1]:
                        cands.add(wn)
            if not cands:
                break
            by_level[lvl] = cands
            for w in cands:
                wr = (w[0] + rho[0], w[1] + rho[1], w[2] + rho[2])
                denom = c_hw - ip(wr, wr)
                if denom == 0:
                    wmult[w] = 1
                    continue
                num = 0
                for a in pos_roots:
                    k = 1
                    while True:
                        wp = (w[0] + k * a[0], w[1] + k * a[1], w[2] + k * a[2])
                        if wp in wmult:
                            num += 2 * wmult[wp] * ip(wp, a)
                            k += 1
                        else:
                            break
                assert num % denom == 0
                m = num // denom
                if m > 0:
                    wmult[w] = m
        return wmult

    rem = dict(mult)
    irreps = {}
    while rem:
        doms = [w for w, m in rem.items() if m > 0 and w[0] >= w[1] >= w[2]]
        if not doms:
            assert all(m == 0 for m in rem.values())
            break
        hw = max(doms, key=lambda w: (w[0] - w[2], w[0]))
        m_hw = rem[hw]
        p, q = hw[0] - hw[1], hw[1] - hw[2]
        irreps[(p, q)] = m_hw
        for w, mw in irrep_weights(p, q).items():
            rem[w] = rem.get(w, 0) - m_hw * mw
            assert rem[w] >= 0
            if rem[w] == 0:
                del rem[w]
    return irreps


def verify_section1():
    print("=" * 72)
    print("SECTION 1: All-s Pure-L^{2s} Singlet Scalars in (2+eps)D SU(N_f) PCM")
    print("=" * 72)

    # 1a. Verify s=2 (4-deriv): Method 1 == Method 2 == Analytic C(N_f) for N_f = 2..6
    C_N2_exact = np.array([[1.0, -1.0], [1.0, -1.5]])
    C_N3_exact = np.array([[0.25, 0.5, -1.5], [0.875, -1.25, -0.75], [0.25, -0.5, -0.75]])

    for N in [2, 3, 4, 5, 6]:
        C1_d2, parts_d2 = C_method1_pcm(N, d_ext=2, return_parts=True)
        C1_d4 = C_method1_pcm(N, d_ext=4)
        assert np.allclose(C1_d2, C1_d4, atol=1e-10)
        C_ref = C_N2_exact if N == 2 else (C_N3_exact if N == 3 else C_exact_4deriv(N))
        assert np.allclose(C1_d2, C_ref, atol=1e-10)
        if N >= 4:
            Ia_ref = 0.5 * N * np.eye(4)
            Ib_ref = -float(N) * np.eye(4)
            IIIM_ref = np.array([
                [N / 2.0,   0.0,   0.5,             -0.5],
                [N / 4.0,   0.0,   0.75,            -0.75],
                [3.0 / 8.0, -0.25, 3.0 * N / 8.0,   0.0],
                [0.25,      -0.5,  N / 4.0,         0.0],
            ])
            IIIF_ref = np.array([
                [0.0, 0.0, 0.5,       -0.5],
                [0.0, 0.0, -0.25,     +0.25],
                [0.0, 0.0, N / 8.0,   -N / 8.0],
                [0.0, 0.0, -N / 4.0,  +N / 4.0],
            ])
            assert np.allclose(parts_d2[0], Ia_ref, atol=1e-10)
            assert np.allclose(parts_d2[1], Ib_ref, atol=1e-10)
            assert np.allclose(parts_d2[2], IIIM_ref, atol=1e-10)
            assert np.allclose(parts_d2[3], IIIF_ref, atol=1e-10)
            assert np.allclose(Ia_ref + Ib_ref + IIIM_ref + IIIF_ref, C_ref, atol=1e-14)
        if N <= 4:
            C2 = C_method2_feynman_pcm(N)
            assert np.allclose(C2, C_ref, atol=1e-11)
        evals = np.sort(np.linalg.eigvals(C_ref).real)
        gamma1 = np.sort(-(4.0 / N) * evals)
        expected_g = (
            np.array([-1.0, 2.0]) if N == 2 else
            (np.array([-2.0 / 3.0, 1.0, 2.0]) if N == 3 else
             np.array([-2.0 / N, 2.0 / N, 1.0, 2.0]))
        )
        assert np.allclose(gamma1, expected_g, atol=1e-12)
        print(f"  s=2 N_f={N}: Method1(d=2,4) & {'Method2 & ' if N <= 4 else ''}Analytic match (<1e-10) | "
              f"gamma_1={np.round(gamma1, 4)}")

    # 1b. Exact closed-form s=2 left eigenoperators + Cayley-Hamilton + O(N) cross-check
    for N in [4, 5, 6, 10, 50]:
        C = C_exact_4deriv(N)
        v4 = np.array([-0.5, 1.0, 0.0, 0.0])
        v3 = np.array([1.0 / N, -2.0 / N, 0.0, 1.0])
        v2 = np.array([-0.5 + 1.0 / (2.0 * (N - 1) * (N - 2)), -1.0 / ((N - 1) * (N - 2)), 1.0, -(N - 4.0) / (2.0 * (N - 2))])
        v1 = np.array([0.5 - 1.0 / (2.0 * (N + 1) * (N + 2)), 1.0 / ((N + 1) * (N + 2)), 1.0, -(N + 4.0) / (2.0 * (N + 2))])
        assert np.allclose(v4 @ C, (-N / 2.0) * v4)
        assert np.allclose(v3 @ C, (-N / 4.0) * v3)
        assert np.allclose(v2 @ C, (-0.5) * v2)
        assert np.allclose(v1 @ C, (+0.5) * v1)
    v_CH = np.array([-0.25, -0.5, 1.0, 0.5])
    assert np.allclose(v_CH @ C_exact_4deriv(3), -0.5 * v_CH)

    rng = np.random.default_rng(123)
    for N in [3, 4, 5, 6, 10]:
        dim = N - 1
        Os = np.zeros((15, 2))
        Res = np.zeros((15, 2))
        for s in range(15):
            v = rng.normal(size=(2, dim))
            S0 = v @ v.T
            trS = np.trace(S0)
            Os[s] = [trS**2, np.sum(S0**2)]
            M = -trS * np.eye(dim) + v.T @ v
            F = np.einsum("mi,nj->mnij", v, v) - np.einsum("ni,mj->mnij", v, v)
            G = -0.5 * np.einsum("mn,ij->mnij", np.eye(2), M) + 0.5 * F
            Res[s, 0] = 2.0 * trS * (-(dim - 1) * trS + np.einsum("mmii->", G)) + 4.0 * np.einsum("mi,nj,mnij->", v, v, G)
            Res[s, 1] = 2.0 * np.sum(S0 * (-(dim - 1) * S0 + np.einsum("mnii->mn", G))) + (
                2.0 * np.einsum("mi,mj,nnij->", v, v, G) + 2.0 * np.einsum("mi,nj,nmij->", v, v, G)
            )
        C_on = np.linalg.lstsq(Os, Res, rcond=None)[0].T
        g_on = np.sort(-(1.0 / (N - 2.0)) * np.linalg.eigvals(C_on).real)
        assert np.allclose(g_on, np.array([-2.0 / (N - 2.0), 2.0]), atol=1e-11)
    print("  s=2 closed-form eigenoperators, SU(3) CH null vector, and O(N) NLSM check verified.")

    # 1c. Exact d=2 operator identity C_hat = (1/4)(J_A^2 - s N_f) and C_2(s*theta) = s N_f + s(s-1)
    J_tr = np.array([[1.0, 1.0], [-1j, 1j]])
    max_k_err = 0.0
    max_c2_err = 0.0
    for N in [2, 3, 4, 5, 6]:
        gens, f = su_n_generators(N)
        dim = N * N - 1
        rng_c = np.random.default_rng(42 + N)
        Lv = rng_c.normal(size=(2, dim))
        calL = np.einsum("abc,mc->mab", f, Lv)
        M = 0.25 * np.einsum("mac,mcb->ab", calL, calL)
        F = -0.25 * (np.einsum("mac,ncb->mnab", calL, calL) - np.einsum("nac,mcb->mnab", calL, calL))
        K = (
            0.125 * np.einsum("map,nbp->manb", calL, calL)
            - 0.25 * np.einsum("mn,ab->manb", np.eye(2), M)
            + 0.25 * np.einsum("mnab->manb", F)
        )
        K_AB = np.einsum("mp,nq,manb->paqb", J_tr, J_tr, K)
        calA = np.einsum("abc,c->ab", f, Lv[0] - 1j * Lv[1])
        calB = np.einsum("abc,c->ab", f, Lv[0] + 1j * Lv[1])
        err_k = max(
            np.max(np.abs(K_AB[0, :, 0, :] - 0.125 * (calA @ calA.T))),
            np.max(np.abs(K_AB[1, :, 1, :] - 0.125 * (calB @ calB.T))),
            np.max(np.abs(K_AB[0, :, 1, :] - 0.25 * (calA @ calB.T))),
            np.max(np.abs(K_AB[1, :, 0, :] - 0.25 * (calB @ calA.T))),
        )
        max_k_err = max(max_k_err, err_k)

        # Verify C_2(A)[(tr(M_nil A))^s] = (s N_f + s(s-1)) (tr(M_nil A))^s for s=2..6
        L = 1j * np.einsum("ma,aij->mij", Lv, gens)
        A0 = L[0] - 1j * L[1]
        u = rng_c.normal(size=N) + 1j * rng_c.normal(size=N)
        v = rng_c.normal(size=N) + 1j * rng_c.normal(size=N)
        v = v - (np.dot(v, u) / np.dot(u.conj(), u)) * u.conj()
        M_nil = np.outer(u, v)
        val0 = np.trace(M_nil @ A0)
        t1 = sum((np.trace(M_nil @ (Tc @ A0 - A0 @ Tc)))**2 for Tc in gens)
        t2 = sum(np.trace(M_nil @ (Tc @ (Tc @ A0 - A0 @ Tc) - (Tc @ A0 - A0 @ Tc) @ Tc)) for Tc in gens)
        for s_deg in [2, 3, 4, 5, 6]:
            c2_val = (s_deg * (s_deg - 1) * val0**(s_deg - 2) * t1 + s_deg * val0**(s_deg - 1) * t2) / (val0**s_deg)
            max_c2_err = max(max_c2_err, abs(c2_val - (s_deg * N + s_deg * (s_deg - 1))))
    assert max_k_err < 1e-14 and max_c2_err < 1e-12
    print(f"  Exact operator identity C_hat=(J_A^2 - s N_f)/4 (err={max_k_err:.1e}) & "
          f"C_2(s*theta)=s N_f+s(s-1) for N_f=2..6, s=2..6 (err={max_c2_err:.1e}).")

    # 1d. Complete s=3 (6-deriv) pure-L^6 G_3D-singlet (C+,S+,R+) spectrum for N_f = 2..6
    def eval_s3_batch(L_vecs, gens):
        L = 1j * np.einsum("bma,aij->bmij", L_vecs, gens)
        A = L[:, 0] - 1j * L[:, 1]
        B = L[:, 0] + 1j * L[:, 1]
        A2, B2, AB, BA = A @ A, B @ B, A @ B, B @ A
        A3, B3 = A2 @ A, B2 @ B
        tr = lambda X: np.trace(X, axis1=1, axis2=2)
        tAB, tA2, tB2, tA3, tB3 = tr(AB), tr(A2), tr(B2), tr(A3), tr(B3)
        ops_even = np.stack([
            (tAB**3).real,
            (tA2 * tB2 * tAB).real,
            (tA3 * tB3).real,
            (tr(A2 @ B) * tr(A @ B2)).real,
            (tA2 * tr(B3 @ A) + tB2 * tr(A3 @ B)).real,
            (tAB * tr(A2 @ B2)).real,
            (tAB * tr(AB @ AB)).real,
            tr(A3 @ B3).real,
            (tr(A2 @ B @ A @ B2) + tr(B2 @ A @ B @ A2)).real,
            (tr(A2 @ B2 @ AB) + tr(B2 @ A2 @ BA)).real,
            tr(AB @ AB @ AB).real,
        ], axis=-1)
        op_odd = (tr(A2 @ B @ A @ B2) - tr(B2 @ A @ B @ A2)).real[:, None]
        return ops_even, op_odd

    expected_s3_even = {
        2: [-3.0, 2.0],
        3: [-2.0, 1.0 / 3.0, 1.0, 2.0, 3.0],
        4: [-1.5, 0.0, 0.5, 1.0, 2.0, 2.0, 2.0, 3.0],
        5: [-1.2, 0.0, 0.6, 1.0, 1.4, 2.0, 2.0, 2.0, 3.0],
        6: [-1.0, 0.0, 2.0 / 3.0, 1.0, 1.0, 4.0 / 3.0, 2.0, 2.0, 2.0, 3.0],
    }
    for N in [2, 3, 4, 5, 6]:
        gens, f = su_n_generators(N)
        dim = N * N - 1
        rng_s3 = np.random.default_rng(77 + N)
        ns = 16
        Oe = np.zeros((ns, 11))
        Re = np.zeros((ns, 11))
        Oo = np.zeros((ns, 1))
        Ro = np.zeros((ns, 1))
        for i in range(ns):
            Lv = rng_s3.normal(size=(2, dim))
            Oe[i], Oo[i] = eval_s3_batch(Lv[None, :, :], gens)
            Re[i] = apply_C_d2_batch(lambda lvs, g=gens: eval_s3_batch(lvs, g)[0], Lv, f, N, 3)
            Ro[i] = apply_C_d2_batch(lambda lvs, g=gens: eval_s3_batch(lvs, g)[1], Lv, f, N, 3)
        _, sv, vt = np.linalg.svd(Oe)
        rk = int(np.sum(sv > 1e-8 * sv[0]))
        Vr = vt[:rk]
        Ce = np.linalg.lstsq(Oe @ Vr.T, Re @ Vr.T, rcond=None)[0].T
        ge = np.sort(-(4.0 / N) * np.linalg.eigvals(Ce).real)
        assert rk == len(expected_s3_even[N]) and np.allclose(ge, expected_s3_even[N], atol=1e-7)
        if N >= 3:
            co = np.linalg.lstsq(Oo, Ro, rcond=None)[0][0, 0]
            assert abs(-(4.0 / N) * co - 1.0) < 1e-7
        else:
            assert np.linalg.norm(Oo) < 1e-12
    print("  s=3 (6-deriv) (C+,S+,R+) ranks {2,5,8,9,10} for N_f=2..6 verified (+1 (C-,S+,R-) op at gamma_1=+1 for N_f>=3).")

    # General-d evanescent invariance check:
    # (i) Direct d-dimensional O(N) NLSM s=3 heat-kernel calculation (basis: t1^3, t1*t2, t3; N >= 4)
    #     with d_loop = 2 in the 1/eps pole residue (at N=3, rank(G) <= 2 so E_6 == 0 identically).
    for N in [4, 5, 6, 10]:
        dim_on = N - 1
        rng_ev = np.random.default_rng(88 + N)
        ns_ev = 20
        Os_ev = np.zeros((ns_ev, 3))
        Res_ev = np.zeros((ns_ev, 3))
        d_loop_on = 2.0
        for idx_s in range(ns_ev):
            v = rng_ev.normal(size=(3, dim_on))
            G_m = v @ v.T
            G2_m = G_m @ G_m
            t1, t2, t3 = np.trace(G_m), np.trace(G2_m), np.trace(G2_m @ G_m)
            Os_ev[idx_s] = [t1**3, t1 * t2, t3]
            # Exact d-dimensional O(N) heat-kernel contraction evaluated at d = d_loop_on = 2 (1/eps pole):
            # Term1+Term2: -(N-2)*s*O + ((N-2)/d)*t1*(dO/dG_{mm})
            # Term3: 2*(d^2O/(dG_{mp}dG_{nq}))*[-(1/d)*delta_{mn}*(-t1*G_{pq}+G^2_{pq}) + 0.5*(G_{pm}G_{nq}-G_{pn}G_{mq})]
            r1 = (12.0 / d_loop_on + 6.0) * (t1**3 - t1 * t2)
            r2 = (
                -3.0 * (N - 2) * t1 * t2
                + (N - 2) / d_loop_on * t1 * (d_loop_on * t2 + 2.0 * t1**2)
                - (2.0 / d_loop_on) * (4.0 * (-t1 * t2 + t3) + (d_loop_on + 1.0) * t1 * (-t1**2 + t2))
                + (-t1**3 + 5.0 * t1 * t2 - 4.0 * t3)
            )
            r3 = (
                -3.0 * (N - 2) * t3
                + 3.0 * (N - 2) / d_loop_on * t1 * t2
                - (3.0 / d_loop_on) * ((d_loop_on + 2.0) * (-t1 * t2 + t3) + t1 * (-t1**2 + t2))
                + 3.0 * (t3 - t1 * t2)
            )
            Res_ev[idx_s] = [r1, r2, r3]
        C3_on = np.linalg.lstsq(Os_ev, Res_ev, rcond=None)[0].T
        C3_on_ref = np.array([
            [12.0, -12.0, 0.0],
            [float(N), 10.0 - 2.0 * N, -8.0],
            [1.5, 1.5 * N - 1.5, 3.0 - 3.0 * N],
        ])
        assert np.allclose(C3_on, C3_on_ref, atol=1e-11)
        v_ev = np.array([0.5, -1.5, 1.0])
        assert np.allclose(v_ev @ C3_on, (15.0 - 3.0 * N) * v_ev, atol=1e-11)
        g_on3 = np.sort(-np.linalg.eigvals(C3_on).real / (N - 2.0))
        assert np.allclose(g_on3, np.sort([-6.0 / (N - 2.0), 3.0 - 9.0 / (N - 2.0), 2.0]), atol=1e-11)

    # (ii) Direct SU(3) s=3 evanescent invariance check in d_ext=3 (rank_d3=8 vs rank_d2=5 => 3 evanescent ops)
    def eval_Od_s3_batch(L_vecs, gens):
        L = 1j * np.einsum("bma,aij->bmij", L_vecs, gens)
        tr2 = np.einsum("bmij,bnji->bmn", L, L).real
        t1 = np.einsum("bmm->b", tr2)
        T1 = t1**3
        T2 = t1 * np.einsum("bmn,bmn->b", tr2, tr2)
        T3 = np.einsum("bmn,bnr,brm->b", tr2, tr2, tr2)
        B_m = np.einsum("bmik,bmkj->bij", L, L)
        tr3 = np.einsum("bmij,bnjk,brki->bmnr", L, L, L)
        D1 = np.einsum("bmmn,bnrr->b", tr3, tr3).real
        D2 = np.einsum("bmnr,bmnr->b", tr3, tr3).real
        D3 = np.einsum("bmnr,bmrn->b", tr3, tr3).real
        E1 = t1 * np.einsum("bij,bji->b", B_m, B_m).real
        E2 = t1 * np.einsum("bmij,bnjk,bmkl,bnli->b", L, L, L, L).real
        E3 = np.einsum("bmn,bmik,bnkj,bji->b", tr2, L, L, B_m).real
        E4 = np.einsum("bmn,bmij,brjk,bnkl,brli->b", tr2, L, L, L, L).real
        S1 = np.einsum("bij,bjk,bki->b", B_m, B_m, B_m).real
        S2 = np.einsum("bij,bmjk,bnkl,bmlq,bnqi->b", B_m, L, L, L, L).real
        S3 = np.einsum("bmij,bjk,bmkl,bli->b", L, B_m, L, B_m).real
        S4 = np.einsum("bmij,bnjk,bmkl,brlq,bnqp,brpi->b", L, L, L, L, L, L).real
        S5 = np.einsum("bmij,bnjk,brkl,bmlq,bnqp,brpi->b", L, L, L, L, L, L).real
        return np.stack([T1, T2, T3, D1, D2, D3, E1, E2, E3, E4, S1, S2, S3, S4, S5], axis=-1)

    gens3_ev, f3_ev = su_n_generators(3)
    rng_ev3 = np.random.default_rng(143)
    L2_ev = np.zeros((30, 3, 8))
    L2_ev[:, :2, :] = rng_ev3.normal(size=(30, 2, 8))
    L3_ev = rng_ev3.normal(size=(30, 3, 8))
    M2_ev = eval_Od_s3_batch(L2_ev, gens3_ev)
    M3_ev = eval_Od_s3_batch(L3_ev, gens3_ev)
    _, sv3_ev, vt3_ev = np.linalg.svd(M3_ev)
    rk3_ev = int(np.sum(sv3_ev > 1e-8 * sv3_ev[0]))
    B3_ev = vt3_ev[:rk3_ev]
    _, sv2_ev, vt2_ev = np.linalg.svd(M2_ev @ B3_ev.T)
    rk2_ev = int(np.sum(sv2_ev > 1e-8 * sv2_ev[0]))
    assert rk2_ev == 5 and rk3_ev == 8
    evan_basis = vt2_ev[rk2_ev:] @ B3_ev  # (3, 15) exact evanescent operators in SU(3)
    assert np.max(np.abs(M2_ev @ evan_basis.T)) < 1e-11
    assert np.min(np.linalg.svd(M3_ev @ evan_basis.T, compute_uv=False)) > 1.0
    # Verify explicitly at L_3 = 0 that calL[2] == 0 and F[2,:] == 0 (so Ia and III_F only differentiate L_1, L_2),
    # while the perpendicular d^2 E / (dL_3^a dL_3^b) M^{ab} piece is nonzero (multiplied by d - 2 = eps in dim reg).
    Lv0_ev = np.zeros((3, 8))
    Lv0_ev[:2, :] = rng_ev3.normal(size=(2, 8))
    calL_ev = np.einsum("abc,mc->mab", f3_ev, Lv0_ev)
    M_ev = 0.25 * np.einsum("mac,mcb->ab", calL_ev, calL_ev)
    F_ev = -0.25 * (np.einsum("mac,ncb->mnab", calL_ev, calL_ev) - np.einsum("nac,mcb->mnab", calL_ev, calL_ev))
    assert np.max(np.abs(calL_ev[2])) == 0.0 and np.max(np.abs(F_ev[2])) == 0.0
    evM, vecM = np.linalg.eigh(M_ev)
    ts_ev = np.array([0.4, 0.8, 1.2])
    w_c2_ev = np.linalg.inv(np.column_stack([ts_ev**2, ts_ev**4, ts_ev**6]))[0]
    perp_L = np.zeros((8 * 3, 3, 8))
    for k_ev in range(8):
        for j_ev, t_ev in enumerate(ts_ev):
            perp_L[k_ev * 3 + j_ev, :2, :] = Lv0_ev[:2, :]
            perp_L[k_ev * 3 + j_ev, 2, :] = t_ev * vecM[:, k_ev]
    vals_perp = (eval_Od_s3_batch(perp_L, gens3_ev) @ evan_basis.T).reshape(8, 3, 3)
    d2_perp = 2.0 * np.einsum("t,kto->ko", w_c2_ev, vals_perp)
    perp_IIIM = -0.25 * np.einsum("k,ko->o", evM, d2_perp)
    assert np.min(np.abs(perp_IIIM)) > 1e-2  # nonzero perpendicular contraction, suppressed by (d-2)=eps in dim reg
    c_ev_d2 = apply_C_d2_batch(
        lambda lvs: eval_Od_s3_batch(np.pad(lvs, ((0, 0), (0, 1), (0, 0))), gens3_ev) @ evan_basis.T,
        Lv0_ev[:2, :], f3_ev, 3, 3
    )
    assert np.max(np.abs(c_ev_d2)) / np.max(np.abs(M3_ev @ evan_basis.T)) < 1e-11
    print("  General-d evanescent checks: O(N) s=3 (N=4,5,6,10) E_6 left eigenoperator gamma_1=3-9/(N-2) & SU(3) s=3 (3 evanescent ops) verified.")

    # 1e. Complete (C+,S+,R+) pure-L^{2s} spectra for s=2..6 at N_f=2 (O(4)) and N_f=3 (SU(3))
    gens2, f2 = su_n_generators(2)
    for s_deg in [2, 3, 4, 5, 6]:
        nb = s_deg // 2 + 1
        def eval_n2_batch(L_vecs, sd=s_deg):
            L = 1j * np.einsum("bma,aij->bmij", L_vecs, gens2)
            A = L[:, 0] - 1j * L[:, 1]
            B = L[:, 0] + 1j * L[:, 1]
            H = np.trace(A @ B, axis1=1, axis2=2).real
            AB2 = (np.trace(A @ A, axis1=1, axis2=2) * np.trace(B @ B, axis1=1, axis2=2)).real
            return np.stack([H**(sd - 2 * k) * (AB2**k) for k in range(sd // 2 + 1)], axis=-1)
        rng_n2 = np.random.default_rng(200 + s_deg)
        ns = nb + 6
        Os = np.zeros((ns, nb))
        Res = np.zeros((ns, nb))
        for i in range(ns):
            Lv = rng_n2.normal(size=(2, 3))
            Os[i] = eval_n2_batch(Lv[None, :, :])[0]
            Res[i] = apply_C_d2_batch(eval_n2_batch, Lv, f2, 2, s_deg)
        C_T = np.linalg.lstsq(Os, Res, rcond=None)[0]
        assert np.max(np.abs(Os @ C_T - Res)) / np.max(np.abs(Res)) < 1e-11
        g1 = np.sort(-2.0 * np.linalg.eigvals(C_T.T).real)
        pred = np.sort([s_deg - j * (j + 1) / 2.0 for j in range(s_deg, -1, -2)])
        assert np.allclose(g1, pred, atol=1e-7)
        dm = Fraction(2) + Fraction(2 * (s_deg - 1) * 2, 2 + s_deg * (s_deg - 1))
        print(f"  N_f=2 full pure-L^{2*s_deg:2d} (s={s_deg}): rank={nb}, gamma_1={np.round(g1, 4)}, "
              f"naive 1-loop d_m={dm} ({float(dm):.4f})")

    # Complete Procesi (C+,S+,R+) basis for N_f=3, s=2..6, cross-checked against Freudenthal Sym^s(8)
    gens3, f3 = su_n_generators(3)
    degs_n3 = [(2, 0), (1, 1), (0, 2), (3, 0), (2, 1), (1, 2), (0, 3), (2, 2)]
    swap_n3 = [2, 1, 0, 6, 5, 4, 3, 7]
    for s_deg in [2, 3, 4, 5, 6]:
        mons = []
        def rec(idx, dA, dB, exps):
            if dA == s_deg and dB == s_deg:
                mons.append(tuple(exps + [0] * (8 - len(exps))))
                return
            if idx == 8:
                return
            a, b = degs_n3[idx]
            max_k = min((s_deg - dA) // a if a > 0 else 99, (s_deg - dB) // b if b > 0 else 99)
            for k in range(max_k + 1):
                rec(idx + 1, dA + k * a, dB + k * b, exps + [k])
        rec(0, 0, 0, [])
        pairs = []
        seen = set()
        for m in mons:
            ms = tuple(m[swap_n3[i]] for i in range(8))
            key = min(m, ms)
            if key not in seen:
                seen.add(key)
                pairs.append((m, ms))

        def eval_n3_batch(L_vecs, prs=pairs):
            L = 1j * np.einsum("bma,aij->bmij", L_vecs, gens3)
            A = L[:, 0] - 1j * L[:, 1]
            B = L[:, 0] + 1j * L[:, 1]
            A2, B2 = A @ A, B @ B
            tr = lambda X: np.trace(X, axis1=1, axis2=2)
            gs = [tr(A2), tr(A @ B), tr(B2), tr(A2 @ A), tr(A2 @ B), tr(A @ B2), tr(B2 @ B), tr(A2 @ B2)]
            cols_out = []
            for m, ms in prs:
                v1 = np.ones(L_vecs.shape[0], dtype=complex)
                v2 = np.ones(L_vecs.shape[0], dtype=complex)
                for j in range(8):
                    if m[j]:
                        v1 *= gs[j]**m[j]
                    if ms[j]:
                        v2 *= gs[j]**ms[j]
                cols_out.append((0.5 * (v1 + v2)).real)
            return np.stack(cols_out, axis=-1)

        rng_n3 = np.random.default_rng(300 + s_deg)
        M_test = eval_n3_batch(rng_n3.normal(size=(len(pairs) + 12, 2, 8)))
        _, sv, vt = np.linalg.svd(M_test)
        rk = int(np.sum(sv > 1e-8 * sv[0]))
        Vr = vt[:rk]
        ns = rk + 6
        Os = np.zeros((ns, rk))
        Res = np.zeros((ns, rk))
        for i in range(ns):
            Lv = rng_n3.normal(size=(2, 8))
            Os[i] = eval_n3_batch(Lv[None, :, :])[0] @ Vr.T
            Res[i] = apply_C_d2_batch(eval_n3_batch, Lv, f3, 3, s_deg) @ Vr.T
        C_T = np.linalg.lstsq(Os, Res, rcond=None)[0]
        assert np.max(np.abs(Os @ C_T - Res)) / np.max(np.abs(Res)) < 1e-11
        g1 = np.sort(-(4.0 / 3.0) * np.linalg.eigvals(C_T.T).real)

        # Cross-check EVERY eigenvalue and multiplicity against exact Freudenthal Sym^s(8) decomposition
        irreps = decompose_sym_adj_su3(s_deg)
        pred_g = []
        for (p, q), m in irreps.items():
            c2 = (p * p + p * q + q * q + 3 * p + 3 * q) / 3.0
            ev_g = s_deg - c2 / 3.0
            if p == q:
                pred_g.extend([ev_g] * (m * (m + 1) // 2))
            elif p > q:
                pred_g.extend([ev_g] * (m * m))
        pred_g = np.sort(pred_g)
        assert rk == len(pred_g) and np.allclose(g1, pred_g, atol=1e-6)
        dm = Fraction(2) + Fraction(2 * (s_deg - 1) * 3, 3 + s_deg * (s_deg - 1))
        n_neg = int(np.sum(g1 < -1e-6))
        print(f"  N_f=3 full pure-L^{2*s_deg:2d} (s={s_deg}): rank={rk:2d}, #neg={n_neg}, "
              f"gamma_1_min={g1[0]:+.4f} (-{s_deg*(s_deg-1)}/3), naive 1-loop d_m={dm} ({float(dm):.4f})")

    # 1f. Closed Cartan generating subspace H_s for ALL N_f = 2..6, s = 2..6
    max_sym_err = 0.0
    max_fit_err = 0.0
    max_eig_err = 0.0
    for N in [2, 3, 4, 5, 6]:
        gens, f = su_n_generators(N)
        dim = N * N - 1
        # Check exact reality and (C,S,R)=(+,+,+) invariance of Q_{s,r}
        rng_sym = np.random.default_rng(500 + N)
        Lv0 = rng_sym.normal(size=(2, dim))
        L0 = 1j * np.einsum("ma,aij->mij", Lv0, gens)
        LT = np.swapaxes(L0, 1, 2)
        LvC = (-2j * np.einsum("mij,aji->ma", LT, gens)).real
        LvR = Lv0.copy()
        LvR[1] = -LvR[1]
        LvS = -Lv0
        for s_deg in [2, 3, 4, 5, 6]:
            qs = eval_cartan_batch(np.stack([Lv0, LvC, LvR, LvS], axis=0), gens, s_deg)
            scale = np.max(np.abs(qs[0]))
            max_sym_err = max(
                max_sym_err,
                np.max(np.abs(qs[0].imag)) / scale,
                np.max(np.abs(qs[0] - qs[1])) / scale,
                np.max(np.abs(qs[0] - qs[2])) / scale,
                np.max(np.abs(qs[0] - qs[3])) / scale,
            )
            # Heat-kernel closure & exact spectrum check on H_s
            rng_h = np.random.default_rng(1000 + 20 * N + s_deg)
            ns = s_deg + 6
            Os = np.zeros((ns, s_deg + 1))
            Res = np.zeros((ns, s_deg + 1))
            fn = lambda lvs, g=gens, sd=s_deg: eval_cartan_batch(lvs, g, sd).real
            for i in range(ns):
                Lv = rng_h.normal(size=(2, dim))
                Os[i] = fn(Lv[None, :, :])[0]
                Res[i] = apply_C_d2_batch(fn, Lv, f, N, s_deg)
            _, sv, vt = np.linalg.svd(Os)
            rk = int(np.sum(sv > 1e-8 * sv[0]))
            Vr = vt[:rk]
            C_T = np.linalg.lstsq(Os @ Vr.T, Res @ Vr.T, rcond=None)[0]
            rel_err = np.max(np.abs((Os @ Vr.T) @ C_T - (Res @ Vr.T))) / np.max(np.abs(Res @ Vr.T))
            g1 = np.sort(-(4.0 / N) * np.linalg.eigvals(C_T.T).real)
            ks = range(s_deg, -1, -2) if N == 2 else range(s_deg + 1)
            pred = np.sort([s_deg - k - k * (k - 1) / float(N) for k in ks])
            eig_err = np.max(np.abs(g1 - pred))
            max_fit_err = max(max_fit_err, rel_err)
            max_eig_err = max(max_eig_err, eig_err)
            assert rel_err < 1e-11 and eig_err < 1e-6
    assert max_sym_err < 1e-14
    print(f"  Cartan subspace H_s (all 25 pairs N_f=2..6, s=2..6): (C+,S+,R+) & reality err={max_sym_err:.1e}, "
          f"closure err={max_fit_err:.1e}, eig err={max_eig_err:.1e} (gamma_1_min = -s(s-1)/N_f).")

    # Verify naive 1-loop d_m^{(s)}(N_f) table for N_f=4..6, s=2..6 and first s with d_m^{(s)} < 3
    for N in [4, 5, 6]:
        entries = []
        for s_deg in [2, 3, 4, 5, 6]:
            g_min = Fraction(-s_deg * (s_deg - 1), N)
            dm = Fraction(2) + Fraction(2 * (s_deg - 1) * N, N + s_deg * (s_deg - 1))
            entries.append(f"s={s_deg}:({g_min}, d_m={dm}={float(dm):.3f})")
        print(f"  N_f={N} naive 1-loop (gamma_1_min, d_m): " + ", ".join(entries))
    first_below3 = []
    for N in [2, 3, 4, 5, 6]:
        s_hit = next(s for s in range(2, 30) if 2 + Fraction(2 * (s - 1) * N, N + s * (s - 1)) < 3)
        dm_hit = 2 + Fraction(2 * (s_hit - 1) * N, N + s_hit * (s_hit - 1))
        first_below3.append(f"N_f={N}: s={s_hit} (d_m={dm_hit}={float(dm_hit):.4f})")
    print("  First s with naive 1-loop d_m^{(s)} < 3: " + "; ".join(first_below3) + ".")


# ==============================================================================
# SECTION 2: EXACT ANOMALY-OPE HOLONOMY SUM RULE
# ==============================================================================

def verify_section2():
    print("\n" + "=" * 72)
    print("SECTION 2: Non-Perturbative Anomaly-OPE Holonomy Sum Rule")
    print("=" * 72)

    eps3 = np.zeros((3, 3, 3))
    for p in permutations(range(3)):
        inv = sum(1 for i in range(3) for j in range(i + 1, 3) if p[i] > p[j])
        eps3[p] = -1.0 if inv % 2 else 1.0

    def T_odd(x1, x2, x3, D):
        x12, x13, x23 = x1 - x2, x1 - x3, x2 - x3
        r12, r13, r23 = np.linalg.norm(x12), np.linalg.norm(x13), np.linalg.norm(x23)
        I12 = np.eye(3) - 2.0 * np.outer(x12, x12) / r12**2
        Zhat1 = (x12 / r12**2 - x13 / r13**2) * (r12 * r13 / r23)
        return np.einsum("mab,an,b->mn", eps3, I12, Zhat1) / (r12**(4.0 - D) * r13**D * r23**D)

    x1 = np.array([0.37, -0.52, 0.81])
    x2 = np.array([0.11, 0.29, -0.44])
    x3 = np.array([-0.63, 0.17, 0.22])
    h = 1e-6
    for D in [2.0, 2.5, 3.0, 3.5]:
        div1 = sum(
            ((T_odd(x1 + h * np.eye(3)[m], x2, x3, D) - T_odd(x1 - h * np.eye(3)[m], x2, x3, D)) / (2 * h))[m, :]
            for m in range(3)
        )
        assert np.linalg.norm(div1) < 1e-9
        assert np.allclose(T_odd(x1, x2, x3, D), T_odd(x2, x1, x3, D).T, atol=1e-14)
    print("  Parity-odd <J_mu J_nu O_Delta> conservation & Bose symmetry verified for general Delta.")

    def C_analytic(D):
        return (
            np.pi**1.5
            * ((2.0 - D) / (D - 1.0))
            * gamma(2.0 - D / 2.0)
            * gamma(1.0 - D / 2.0)
            * gamma(D - 1.5)
            / (gamma((D - 1.0) / 2.0) * gamma((D + 1.0) / 2.0) * gamma(3.0 - D))
        )

    def A_analytic(D):
        return C_analytic(D) * (np.pi**1.5 * 2.0**(3.0 - D) / D) * gamma((3.0 - D) / 2.0) / gamma(D / 2.0)

    def C_numeric(D):
        def s_coeffs(alpha, K=8):
            cs = [2.0]
            prod = 1.0
            for k in range(1, K + 1):
                prod *= (alpha - (2 * k - 1)) * (alpha - 2 * k) / ((2 * k) * (2 * k + 1))
                cs.append(2.0 * prod)
            return cs

        s1 = s_coeffs(3.0 - D)
        s2 = s_coeffs(1.0 - D)
        d_diff = [s1[k] - s2[k] + s2[k - 1] for k in range(1, len(s1))]

        def f_comb(t):
            if t == 0.0:
                return 0.0
            if t < 0.05:
                t2 = t * t
                t_sum = 0.0
                t_diff = 0.0
                tp = t
                for k in range(len(s1)):
                    s2_eff = s2[k] - (s2[k - 1] if k > 0 else 0.0)
                    t_sum += (s1[k] + s2_eff) * tp
                    if k >= 1:
                        t_diff += d_diff[k - 1] * tp
                    tp *= t2
                return np.pi * ((t**(2 * D - 5)) * t_sum + (t**(-D)) * t_diff)
            a, b = 1.0 - t, 1.0 + t
            t1 = (b**(3 - D) - a**(3 - D)) / (3 - D)
            t2 = (1.0 - t**2) * (b**(1 - D) - a**(1 - D)) / (1 - D)
            return np.pi * ((t**(-D)) * (t1 - t2) + (t**(2 * D - 5)) * (t1 + t2))

        val1, _ = integrate.quad(f_comb, 0.0, 0.5, epsabs=1e-12, epsrel=1e-12, limit=200)
        val2, _ = integrate.quad(lambda s: 2.0 * s * f_comb(1.0 - s * s), 0.0, np.sqrt(0.5),
                                 epsabs=1e-12, epsrel=1e-12, limit=200)
        return val1 + val2

    # Verify T_{01}^{(Delta)}(e_3, 0, y) == (|y|^2 - y.e_3) / (|y|^{Delta+1} |e_3 - y|^{Delta+1})
    # and the exact 3D star-triangle identity C(Delta) = J((D-1)/2, (D+1)/2) - 1/2 J((D+1)/2, (D+1)/2).
    def star_tri_3d(a, b):
        return (
            np.pi**1.5 * gamma(1.5 - a) * gamma(1.5 - b) * gamma(a + b - 1.5)
            / (gamma(a) * gamma(b) * gamma(3.0 - a - b))
        )

    e3_pt = np.array([0.0, 0.0, 1.0])
    zero_pt = np.zeros(3)
    y_test = np.array([0.41, -0.73, 0.29])
    for D in [2.2, 2.5, 2.8]:
        t01_val = T_odd(e3_pt, zero_pt, y_test, D)[0, 1]
        integrand_val = (np.dot(y_test, y_test) - y_test[2]) / (
            np.linalg.norm(y_test)**(D + 1.0) * np.linalg.norm(e3_pt - y_test)**(D + 1.0)
        )
        assert abs(t01_val - integrand_val) < 1e-14
        st_val = star_tri_3d(0.5 * (D - 1.0), 0.5 * (D + 1.0)) - 0.5 * star_tri_3d(0.5 * (D + 1.0), 0.5 * (D + 1.0))
        ca, cn = C_analytic(D), C_numeric(D)
        assert abs(st_val - ca) < 1e-13 and abs(ca - cn) < 1e-11, f"C({D}) mismatch: {st_val} vs {ca} vs {cn}"
    A3_lim = A_analytic(3.0 - 1e-9)
    A3_exact = 2.0 * np.pi**4 / 3.0
    assert abs(A3_lim - A3_exact) < 1e-6
    print(f"  Star-triangle A(Delta->3) = {A3_lim:.10f} == 2*pi^4/3 = {A3_exact:.10f} (exact).")

    def F_vec(X, n):
        R2 = np.sum(X**2, axis=0)
        R4, R6 = R2**2, R2**3
        F = np.zeros((4, 4) + R2.shape)
        for M in range(4):
            for N_idx in range(M + 1, 4):
                def dA(m, k):
                    t1 = ((1.0 if m == 0 else 0.0) * (1.0 if k == n else 0.0)
                          - (1.0 if m == n else 0.0) * (1.0 if k == 0 else 0.0)) / R4
                    t2 = -4.0 * X[m] * (X[0] * (1.0 if k == n else 0.0) - X[n] * (1.0 if k == 0 else 0.0)) / R6
                    return 0.5 * (t1 + t2)
                val = dA(M, N_idx) - dA(N_idx, M)
                F[M, N_idx] = val
                F[N_idx, M] = -val
        return F

    n_gl = 40
    xs, ws = np.polynomial.legendre.leggauss(n_gl)
    ts = 0.5 * (xs + 1.0)
    wt = 0.5 * ws
    z_v, z_w = ts / (1.0 - ts), wt / (1.0 - ts)**2
    r_v, r_w = ts / (1.0 - ts), wt / (1.0 - ts)**2
    y3_v = np.concatenate([0.5 + 0.5 * ts, 1.0 + ts / (1.0 - ts)])
    y3_w = np.concatenate([0.5 * wt, wt / (1.0 - ts)**2])
    Z, R, Y3 = np.meshgrid(z_v, r_v, y3_v, indexing="ij")
    W0, W1, W2 = np.meshgrid(z_w, r_w, y3_w, indexing="ij")
    F1 = F_vec(np.array([Z, R, np.zeros_like(Z), Y3 - 1.0]), 1)
    F2 = F_vec(np.array([Z, R, np.zeros_like(Z), Y3]), 2)
    contr = np.zeros_like(Z)
    for p in permutations(range(4)):
        inv = sum(1 for i in range(4) for j in range(i + 1, 4) if p[i] > p[j])
        contr += (-1.0 if inv % 2 else 1.0) * F1[p[0], p[1]] * F2[p[2], p[3]]
    I_raw = 4.0 * np.pi * np.sum(W0 * W1 * W2 * R * (Z**3) * contr)
    c_JJO_ads = I_raw / (2.0 * np.pi**8)
    c_JJO_pred = -3.0 / (16.0 * np.pi**6)
    ratio = c_JJO_ads / c_JJO_pred
    assert abs(ratio - 1.0) < 2e-6, f"AdS4 ratio mismatch: {ratio}"
    print(f"  AdS_4 Axion-Maxwell Witten diagram: I_raw/pi^2 = {I_raw/np.pi**2:.8f} (exact -3/8), "
          f"c_JJO_AdS / c_JJO_pred = {ratio:.8f}.")


# ==============================================================================
# SECTION 3: EXPLICIT d = 3 TWO-LOOP CPT EXACT-MARGINALITY SUM RULE
# ==============================================================================

def verify_section3():
    print("\n" + "=" * 72)
    print("SECTION 3: Explicit d = 3 Two-Loop CPT Exact-Marginality Sum Rule")
    print("=" * 72)

    def build_3d_block_coeffs(Delta, l, Nmax=18):
        Jmax = l + Nmax
        j_list = list(range(0, Jmax + 1, 2))
        nj = len(j_list)
        eta_q, w_q = np.polynomial.legendre.leggauss(Jmax + 10)
        phi_q = np.arccos(eta_q)
        P_mat = np.array([eval_legendre(j, eta_q) for j in j_list])
        sin_q = np.sin(phi_q)
        dP_dphi = np.zeros_like(P_mat)
        for idx, j in enumerate(j_list):
            if j > 0:
                dP_dphi[idx] = -j * (eval_legendre(j - 1, eta_q) - eta_q * P_mat[idx]) / sin_q
        proj = np.array([(2 * j + 1) / 2.0 * w_q * P_mat[idx] for idx, j in enumerate(j_list)])
        Kmax = Nmax // 2
        M_cos = {k: proj @ (np.cos(2 * k * phi_q)[None, :] * P_mat).T for k in range(1, Kmax + 1)}
        M_sinD = {k: proj @ (np.sin(2 * k * phi_q)[None, :] * dP_dphi).T for k in range(1, Kmax + 1)}
        C_target = Delta * (Delta - 3.0) + l * (l + 1.0)
        coeffs = {0: np.zeros(nj)}
        coeffs[0][l // 2] = 1.0
        for n in range(2, Nmax + 1, 2):
            rhs = np.zeros(nj)
            for k in range(1, n // 2 + 1):
                v_prev = coeffs[n - 2 * k]
                a_prev = Delta + (n - 2 * k)
                rhs += 2.0 * (a_prev * (v_prev + 2.0 * (M_cos[k] @ v_prev)) + 2.0 * (M_sinD[k] @ v_prev))
            v_n = np.zeros(nj)
            a_cur = Delta + n
            for idx, j in enumerate(j_list):
                if j <= l + n:
                    v_n[idx] = rhs[idx] / (a_cur * (a_cur - 3.0) + j * (j + 1.0) - C_target)
            coeffs[n] = v_n
        return j_list, coeffs

    nr1, nr2, nu = 50, 40, 36
    xs1, ws1 = np.polynomial.legendre.leggauss(nr1)
    t1, wt1 = 0.5 * (xs1 + 1.0), 0.5 * ws1
    r1, wr1 = 0.5 * (t1**2), t1 * wt1
    xs2, ws2 = np.polynomial.legendre.leggauss(nr2)
    r2, wr2 = 0.5 + 0.25 * (xs2 + 1.0), 0.25 * ws2
    xu, wu = np.polynomial.legendre.leggauss(nu)

    zs_l, w3_l, w4_l = [], [], []
    for r_val, wr_val in list(zip(r1, wr1)) + list(zip(r2, wr2)):
        u_max = 1.0 if r_val <= 0.5 else 0.5 / r_val
        u_vals = -1.0 + (u_max + 1.0) * 0.5 * (xu + 1.0)
        wu_vals = (u_max + 1.0) * 0.5 * wu
        sin_th = np.sqrt(np.maximum(0.0, 1.0 - u_vals**2))
        zs_l.append(r_val * (u_vals + 1j * sin_th))
        w3_l.append(2.0 * np.pi * (r_val**2) * wr_val * wu_vals)
        w4_l.append(4.0 * np.pi * (r_val**3) * sin_th * wr_val * wu_vals)

    Z_g = np.concatenate(zs_l)
    W3 = np.concatenate(w3_l)
    W4 = np.concatenate(w4_l)
    R_z = np.abs(Z_g)
    R_1mz = np.abs(1.0 - Z_g)
    ratio_4rho_z = 4.0 / (1.0 + np.sqrt(1.0 - Z_g))**2
    r_ratio = np.abs(ratio_4rho_z)
    rho_g = 0.25 * Z_g * ratio_4rho_z
    r_rho = np.abs(rho_g)
    eta_g = rho_g.real / r_rho
    P_cache = {j: eval_legendre(j, eta_g) for j in range(0, 36, 2)}

    # 3a. Verify int_D d^3x = int_D d^3x/|1-x|^6 = 9 pi / 8 => A^(3) = 9 pi / 4, and d = 4 A^(4) from arXiv:1709.01749
    V3_exact = 9.0 * np.pi / 8.0
    V3_vol = np.sum(W3)
    V3_inv = np.sum(W3 / R_1mz**6)
    assert abs(V3_vol - V3_exact) < 1e-12 and abs(V3_inv - V3_exact) < 1e-11
    A3_exact = 9.0 * np.pi / 4.0
    A3_num = V3_vol + V3_inv
    assert abs(A3_num - A3_exact) < 1e-11
    A4_exact = np.pi / 24.0 * (9.0 * np.sqrt(3.0) + 16.0 * np.pi)
    A4_num = np.sum(W4 * (1.0 / R_1mz**8 + 1.0))
    assert abs(A4_num - A4_exact) < 5e-4
    print(f"  A^(3) = 9*pi/8 + 9*pi/8 = 9*pi/4 = {A3_exact:.10f} (grid diff = {abs(A3_num - A3_exact):.2e}).")

    def G_int_3d(Delta, l, Nmax=18):
        j_list, coeffs = build_3d_block_coeffs(Delta, l, Nmax)
        higher = np.zeros_like(r_rho)
        r_pow = r_rho**2
        for n in range(2, Nmax + 1, 2):
            s = np.zeros_like(r_rho)
            for idx, j in enumerate(j_list):
                c = coeffs[n][idx]
                if abs(c) > 1e-16:
                    s += c * P_cache[j]
            higher += r_pow * s
            r_pow = r_pow * (r_rho**2)
        if l == 0:
            diff_n0 = np.expm1(Delta * np.log(r_ratio)) + (r_ratio**Delta) * higher
            mask_in = R_z < 0.5
            if Delta < 3.0:
                return (
                    np.sum(W3 * (R_z**(Delta - 6.0) * diff_n0 - 1.0 / (R_1mz**(6.0 - Delta))))
                    - np.sum(W3[~mask_in] / (R_z[~mask_in]**Delta))
                    - 4.0 * np.pi * (0.5**(3.0 - Delta)) / (3.0 - Delta)
                )
            else:
                return (
                    np.sum(W3 * (R_z**(Delta - 6.0) * diff_n0))
                    + np.sum(W3[~mask_in] / (R_z[~mask_in]**(6.0 - Delta)))
                    + 4.0 * np.pi * (0.5**(Delta - 3.0)) / (Delta - 3.0)
                )
        g_val = (R_z**Delta) * (r_ratio**Delta) * (P_cache[l] + higher)
        return np.sum(W3 * g_val / (R_z**6))

    z_test = 0.25 + 0.15j

    def eval_block_pt(Delta, l, z_pt, Nmax=18):
        j_list, coeffs = build_3d_block_coeffs(Delta, l, Nmax)
        r_p = abs(z_pt)
        ratio_p = 4.0 / (1.0 + np.sqrt(1.0 - z_pt))**2
        rho_p = 0.25 * z_pt * ratio_p
        rr_p = abs(rho_p)
        e_p = rho_p.real / rr_p
        val = eval_legendre(l, e_p)
        rp = rr_p**2
        for n in range(2, Nmax + 1, 2):
            val += rp * sum(coeffs[n][i] * eval_legendre(j, e_p) for i, j in enumerate(j_list))
            rp *= rr_p**2
        return (r_p**Delta) * (abs(ratio_p)**Delta) * val

    def check_casimir_pde(Delta, l, z0=0.22 + 0.17j, h=1e-5):
        def g_fn(z):
            return eval_block_pt(Delta, l, z, Nmax=20)
        x0, y0 = z0.real, z0.imag
        g0 = g_fn(z0)
        gx = (g_fn(complex(x0 + h, y0)) - g_fn(complex(x0 - h, y0))) / (2 * h)
        gy = (g_fn(complex(x0, y0 + h)) - g_fn(complex(x0, y0 - h))) / (2 * h)
        gxx = (g_fn(complex(x0 + h, y0)) - 2 * g0 + g_fn(complex(x0 - h, y0))) / (h * h)
        gyy = (g_fn(complex(x0, y0 + h)) - 2 * g0 + g_fn(complex(x0, y0 - h))) / (h * h)
        gxy = (
            g_fn(complex(x0 + h, y0 + h)) - g_fn(complex(x0 + h, y0 - h))
            - g_fn(complex(x0 - h, y0 + h)) + g_fn(complex(x0 - h, y0 - h))
        ) / (4 * h * h)
        dz = 0.5 * (gx - 1j * gy)
        dzb = 0.5 * (gx + 1j * gy)
        dzz = 0.25 * (gxx - gyy - 2j * gxy)
        dzbzb = 0.25 * (gxx - gyy + 2j * gxy)
        zb = np.conj(z0)
        D2g = (
            2.0 * (z0**2 * (1.0 - z0) * dzz - z0**2 * dz)
            + 2.0 * (zb**2 * (1.0 - zb) * dzbzb - zb**2 * dzb)
            + 2.0 * (z0 * zb / (z0 - zb)) * ((1.0 - z0) * dz - (1.0 - zb) * dzb)
        )
        C_ex = Delta * (Delta - 3.0) + l * (l + 1.0)
        assert abs(D2g.real / g0 - C_ex) < 1e-6 and abs(D2g.imag) < 1e-10

    check_casimir_pde(1.66, 0)
    check_casimir_pde(3.0, 2)
    check_casimir_pde(5.0, 4)

    def gff_c2(D_phi, n, l):
        nu_d = 0.5
        num = 2.0 * (poch(D_phi - nu_d, n)**2) * (poch(D_phi, l + n)**2)
        den = (
            gamma(l + 1) * gamma(n + 1) * poch(l + nu_d + 1, n)
            * poch(2 * D_phi + n - 2 * nu_d - 1, n)
            * poch(2 * D_phi + 2 * n + l - 1, l)
            * poch(2 * D_phi + n + l - nu_d - 1, n)
        )
        conv = (4.0**l) * (gamma(l + 1)**2) / gamma(2 * l + 1)
        return (num / den) * conv

    G_free_phi = 1.0 + abs(z_test) + abs(z_test) / abs(1.0 - z_test)
    G_free_phi_blocks = 1.0 + sum(
        gff_c2(0.5, 0, l) * eval_block_pt(1.0 + l, l, z_test, Nmax=16)
        for l in range(0, 14, 2)
    )
    assert abs(G_free_phi - G_free_phi_blocks) < 1e-13
    assert abs(gff_c2(0.5, 0, 2) - 0.25) < 1e-14
    print("  3D conformal blocks verified against 3D Casimir PDE & free 3D scalar <phi^4> (C_{phi phi T}^2 = 1/4).")

    s_gff = sum(
        gff_c2(3.0, n, l) * G_int_3d(6 + 2 * n + l, l, Nmax=16)
        for n in range(10) for l in range(0, 14, 2) if 6 + 2 * n + l <= 24
    )
    assert abs(s_gff - A3_exact) / A3_exact < 2e-6
    print(f"  3D GFF (Delta=3) sum rule check: {s_gff:.8f} vs 9*pi/4 = {A3_exact:.8f} (rel err {abs(s_gff-A3_exact)/A3_exact:.2e}).")

    res_m = (2.999 - 3.0) * G_int_3d(2.999, 0)
    res_p = (3.001 - 3.0) * G_int_3d(3.001, 0)
    assert abs(0.5 * (res_m + res_p) - 4.0 * np.pi) < 1e-4
    G_T = G_int_3d(3.0, 2)
    G_E_166 = G_int_3d(1.66, 0)
    G_E_176 = G_int_3d(1.76, 0)
    G_E_194 = G_int_3d(1.94, 0)
    G_40 = G_int_3d(4.0, 0)
    G_54 = G_int_3d(5.0, 4)
    assert G_T < 0 and G_E_166 < 0 and G_40 > 0 and G_54 > 0
    # Verify alternating sign (-1)^{l/2} for spins l = 2, 4, 6, 8, 10
    spin_signs = {}
    for l_sp in [2, 4, 6, 8, 10]:
        val_ub = G_int_3d(l_sp + 1.0, l_sp, Nmax=16)
        val_hi = G_int_3d(l_sp + 3.0, l_sp, Nmax=16)
        expected_sgn = 1 if (l_sp // 2) % 2 == 0 else -1
        assert val_ub * expected_sgn > 0 and val_hi * expected_sgn > 0
        spin_signs[l_sp] = val_ub
    print(f"  Pole residue lim(D-3)G_{{D,0}} = {0.5*(res_m+res_p):.6f} (exact 4*pi = {4*np.pi:.6f}).")
    print(f"  Key blocks: G_{{1.66,0}}={G_E_166:.4f}, G_{{1.76,0}}={G_E_176:.4f}, G_{{1.94,0}}={G_E_194:.4f}, "
          f"G_{{3,2}}={G_T:.6f}, G_{{4,0}}={G_40:.4f}, G_{{5,4}}={G_54:.6f}.")
    print(f"  Spin alternating-sign check (Delta=l+1): "
          + ", ".join(f"G_{{{l+1},{l}}}={spin_signs[l]:+.5f}" for l in [2, 4, 6, 8, 10]) + ".")

    # 3d. Heuristic asymptotic OPE tail scale estimates Delta_*^(3) (not rigorous upper bounds)
    Ds4 = brentq(lambda Ds: np.sum(W4 / R_z**8 * (2.0**16 * Ds**16 / gamma(17.0)) * r_rho**Ds) - A4_exact, 10.0, 25.0)
    Ds3 = brentq(lambda Ds: np.sum(W3 / R_z**6 * (2.0**12 * Ds**12 / gamma(13.0)) * r_rho**Ds) - A3_exact, 8.0, 25.0)
    assert abs(Ds4 - 16.258) < 0.05
    assert abs(Ds3 - 9.849) < 0.01
    print(f"  Heuristic asymptotic OPE tail scale estimates: d=4 Delta_* ~ {Ds4:.3f} (arXiv:1709.01749: 16.3), "
          f"d=3 Delta_* ~ {Ds3:.3f}.")
    for label, ct_ratio in [("O(4) benchmark (N_f=2)", 3.8), ("SU(3) benchmark (N_f=3)", 8.0), ("SU(4) benchmark (N_f=4)", 15.0)]:
        rhs_T = A3_exact + (9.0 / ct_ratio) * abs(G_T)
        ds_T = brentq(lambda Ds: np.sum(W3 / R_z**6 * (2.0**12 * Ds**12 / gamma(13.0)) * r_rho**Ds) - rhs_T, 7.0, 25.0)
        print(f"    With T_munu (C_T/C_{{T,free}}={ct_ratio:.1f}, {label}): heuristic estimate Delta_*^(3) ~ {ds_T:.3f}")


# ==============================================================================
# SECTION 4: EXACT ALGEBRAIC NO-GO FOR Delta_0 <= 6 SKYRME RECOMBINATION PARTNERS
# ==============================================================================

def verify_section4():
    print("\n" + "=" * 72)
    print("SECTION 4: Exact Absence of Delta_0 <= 6 Skyrme 3-Form Recombination Primaries")
    print("=" * 72)

    perms4 = []
    for p in permutations(range(4)):
        inv = sum(1 for i in range(4) for j in range(i + 1, 4) if p[i] > p[j])
        perms4.append((p, -1.0 if inv % 2 else 1.0))

    def antisym4(fn):
        return sum(sgn * fn(*p) for p, sgn in perms4)

    def comm(X, Y):
        return X @ Y - Y @ X

    expected_M = np.array([
        [0.0,   2.0,  0.0, 0.0, 0.0, 1.0],
        [0.0,   0.0,  1.0, 0.0, 0.0, 0.0],
        [0.0,   0.0, -1.0, 0.0, 0.0, 3.0],
        [-0.25, 0.0,  0.0, 1.0, 0.0, 0.0],
        [0.25,  0.0,  0.0, 0.0, 1.0, 0.0],
    ])
    expected_ranks = {2: 1, 3: 4, 4: 5, 5: 5}

    for N in [2, 3, 4, 5]:
        gens, _ = su_n_generators(N)
        dim = N * N - 1
        d = 5
        rng = np.random.default_rng(314 + N)
        ns = 20
        O_vals = np.zeros((ns, 5), dtype=complex)
        Desc_vals = np.zeros((ns, 6), dtype=complex)
        for s in range(ns):
            L_c = rng.normal(size=(d, dim))
            L = 1j * np.einsum("ma,aij->mij", L_c, gens)
            S_c = rng.normal(size=(d, d, dim))
            S_c = 0.5 * (S_c + np.swapaxes(S_c, 0, 1))
            trS = np.einsum("mma->a", S_c)
            for m in range(d):
                S_c[m, m, :] -= trS / d
            S = 1j * np.einsum("mna,aij->mnij", S_c, gens)

            def R(m0, a, m1):
                return -0.25 * comm(comm(L[m0], L[a]), L[m1])

            O_vals[s] = antisym4(lambda m0, m1, m2, m3: np.array([
                sum(np.trace(S[a, m0] @ L[a]) * np.trace(L[m1] @ L[m2] @ L[m3]) for a in range(d)),
                sum(np.trace(S[a, m0] @ L[m1]) * np.trace(L[a] @ L[m2] @ L[m3]) for a in range(d)),
                sum(np.trace(L[a] @ L[m0]) * np.trace(S[a, m1] @ L[m2] @ L[m3]) for a in range(d)),
                sum(np.trace(S[a, m0] @ L[a] @ L[m1] @ L[m2] @ L[m3])
                    + np.trace(S[a, m0] @ L[m1] @ L[m2] @ L[m3] @ L[a]) for a in range(d)),
                sum(np.trace(S[a, m0] @ L[m1] @ L[a] @ L[m2] @ L[m3])
                    + np.trace(S[a, m0] @ L[m1] @ L[m2] @ L[a] @ L[m3]) for a in range(d)),
            ]))
            Desc_vals[s] = antisym4(lambda m0, m1, m2, m3: np.array([
                sum(np.trace(R(m0, a, m1) @ S[a, m2] @ L[m3]) + np.trace(S[a, m1] @ R(m0, a, m2) @ L[m3]) for a in range(d)),
                sum(2.0 * np.trace(S[m0, a] @ L[a]) * np.trace(L[m1] @ L[m2] @ L[m3]) for a in range(d)),
                sum(np.trace(S[m0, a] @ L[m1]) * np.trace(L[a] @ L[m2] @ L[m3])
                    + np.trace(L[a] @ L[m1]) * np.trace(S[m0, a] @ L[m2] @ L[m3]) for a in range(d)),
                sum(np.trace(S[m0, a] @ L[a] @ L[m1] @ L[m2] @ L[m3])
                    + np.trace(L[a] @ S[m0, a] @ L[m1] @ L[m2] @ L[m3]) for a in range(d)),
                sum(np.trace(S[m0, a] @ L[m1] @ L[a] @ L[m2] @ L[m3])
                    + np.trace(L[a] @ L[m1] @ S[m0, a] @ L[m2] @ L[m3]) for a in range(d)),
                sum(np.trace(L[a] @ S[a, m0]) * np.trace(L[m1] @ L[m2] @ L[m3])
                    + np.trace(L[a] @ L[m0]) * (np.trace(S[a, m1] @ L[m2] @ L[m3])
                                                + np.trace(L[m1] @ S[a, m2] @ L[m3])
                                                + np.trace(L[m1] @ L[m2] @ S[a, m3])) for a in range(d)),
            ]))

        rO = int(np.sum(np.linalg.svd(O_vals, compute_uv=False) > 1e-8))
        rD = int(np.sum(np.linalg.svd(Desc_vals, compute_uv=False) > 1e-8))
        rB = int(np.sum(np.linalg.svd(np.hstack([O_vals, Desc_vals]), compute_uv=False) > 1e-8))
        assert rO == expected_ranks[N] and rD == rO and rB == rO
        if N >= 4:
            M = np.linalg.lstsq(O_vals, Desc_vals, rcond=None)[0].real
            assert np.allclose(M, expected_M, atol=1e-11)
        print(f"  N_f={N}: dim(6-deriv 4-forms) = {rO}, dim(descendants dJ + divK) = {rD}, # primaries = 0.")


# ==============================================================================
# SECTION 5: SHARP N_f = 2 TESTS (2-LOOP 4-eps B_tilde & 5-LOOP 2+eps SU(2)_0)
# ==============================================================================

def verify_section5():
    print("\n" + "=" * 72)
    print("SECTION 5: Sharp N_f = 2 Quantitative Tests (O(4) WF & 5-Loop SU(2)_0)")
    print("=" * 72)

    for N in [2, 3, 4, 5]:
        I = np.eye(N)
        S = np.einsum("ab,cd->abcd", I, I) + np.einsum("ac,bd->abcd", I, I) + np.einsum("ad,bc->abcd", I, I)
        C_sun = np.einsum("acde,bcde->ab", S, S)[0, 0]
        T = np.einsum("abcd,efcd->aebf", S, S)
        A_anti = 0.5 * (T - np.swapaxes(T, 0, 1))
        P_anti = 0.5 * (np.einsum("ac,bd->abcd", I, I) - np.einsum("ad,bc->abcd", I, I))
        C_op = A_anti[0, 1, 0, 1] / P_anti[0, 1, 0, 1]
        assert np.allclose(A_anti, C_op * P_anti)
        assert abs(C_sun - 3 * (N + 2)) < 1e-12 and abs(C_op - (N + 2)) < 1e-12

    def G_fn(a, b, d):
        return gamma(a + b - d / 2) * gamma(d / 2 - a) * gamma(d / 2 - b) / (gamma(a) * gamma(b) * gamma(d - a - b))

    eps_t = 1e-5
    d_t = 4.0 - eps_t
    pref = G_fn(1, 1, d_t) * gamma(eps_t) / gamma(eps_t / 2.0)
    val_simplex, _ = integrate.dblquad(
        lambda y, x: (x**(eps_t / 2.0)) * ((y * (1 - y) + (1 - x - y) * (x + y))**(-eps_t)),
        0.0, 1.0, lambda x: 0.0, lambda x: 1.0 - x, epsabs=1e-11, epsrel=1e-11
    )
    pole_coeff = eps_t * pref * val_simplex
    assert abs(pole_coeff - 0.5) < 1e-4

    c2_N2 = Fraction(-2 * 0 * 4, 4 * 10**2)
    c2_N3 = Fraction(-3 * 1 * 5, 4 * 11**2)
    c2_N4 = Fraction(-4 * 2 * 6, 4 * 12**2)
    assert c2_N2 == Fraction(0)
    assert c2_N3 == Fraction(-15, 484)
    assert c2_N4 == Fraction(-1, 12)
    print(f"  2-loop O(N) WF B_tilde^(N): simplex pole={pole_coeff:+.6f} (+1/2); "
          f"N=2: {c2_N2}, N=3: {c2_N3} (matches 2507.12518 Eq. (15)), N=4: {c2_N4} => Delta_B4(d=3) = {float(5 + c2_N4):.6f}.")

    z3 = zeta(3)
    pi4 = np.pi**4

    def series_mul(a, b, order):
        c = np.zeros(order + 1)
        for i in range(len(a)):
            for j in range(len(b)):
                if i + j <= order:
                    c[i + j] += a[i] * b[j]
        return c

    def series_pow(a, p, order):
        res = np.zeros(order + 1)
        res[0] = 1.0
        for _ in range(p):
            res = series_mul(res, a, order)
        return res

    N = 4
    bs = [
        0.0, 0.0,
        -2.0 * (N - 2),
        -4.0 * (N - 2),
        -2.0 * (N - 2) * (N + 2),
        (1.0 / 3.0) * (N - 2) * (4 * N**2 - 8 * N * (9 * z3 + 11) + 8 * (27 * z3 + 17)),
        (1.0 / 30.0) * (N - 2) * (
            30 * N**3 * (2 * z3 - 1) + N**2 * (9 * pi4 + 1440 * z3 - 110)
            - 5 * N * (9 * pi4 + 4644 * z3 + 464) + 2 * (27 * pi4 + 27300 * z3 + 2660)
        ),
    ]
    g = np.zeros(6)
    g[1] = -1.0 / bs[2]
    for n in range(2, 6):
        g[n] = -sum(bs[k] * series_pow(g, k - 1, 5)[n] for k in range(3, 7)) / bs[2]
    bp = np.zeros(6)
    bp[1] = 1.0
    for k in range(2, 7):
        bp += k * bs[k] * series_pow(g, k - 1, 5)
    DE = bp.copy()
    DE[0] += 2.0
    DE[1] += 1.0

    cs = [
        0.0,
        (N - 1),
        0.0,
        3.0 * (N - 1) * (N - 2),
        -(1.0 / 3.0) * (N - 1) * (N - 2) * (N * (6 * z3 + 8) - (18 * z3 + 40)),
        (1.0 / 60.0) * (N - 1) * (N - 2) * (
            N**2 * (2 * pi4 + 180 * z3 + 150) - N * (7 * pi4 + 1800 * z3 - 210) + (3 * pi4 + 3780 * z3 - 540)
        ),
    ]
    DU = sum(cs[k] * series_pow(g, k, 5) for k in range(1, 6))

    DE_exact = np.array([
        2.0, 0.0, -0.5, -0.25,
        -(5.0 / 16.0 + 9.0 * z3 / 16.0),
        -(5.0 / 16.0 + 53.0 * z3 / 32.0) + 3.0 * pi4 / 640.0,
    ])
    DU_exact = np.array([
        0.0, 0.75, -0.375, 0.375,
        -(27.0 / 64.0 + 3.0 * z3 / 16.0),
        15.0 / 32.0 - 3.0 * z3 / 32.0 + pi4 / 640.0,
    ])
    assert np.allclose(DE, DE_exact, atol=1e-13)
    assert np.allclose(DU, DU_exact, atol=1e-13)

    def pade(c, m, n):
        if n == 0:
            return c[:m + 1].copy(), np.array([1.0])
        A = np.zeros((n, n))
        b = np.zeros(n)
        for i in range(1, n + 1):
            b[i - 1] = -c[m + i]
            for j in range(1, n + 1):
                idx = m + i - j
                A[i - 1, j - 1] = c[idx] if idx >= 0 else 0.0
        q = np.concatenate([[1.0], np.linalg.solve(A, b)])
        p = np.array([sum(q[j] * c[k - j] for j in range(min(k, n) + 1)) for k in range(m + 1)])
        return p, q

    def pb_eval(coeffs, m, n, eps=1.0):
        b = np.array([coeffs[k] / factorial(k) for k in range(m + n + 1)])
        p, q = pade(b, m, n)
        roots = np.roots(q[::-1]) if n > 0 else np.array([])
        other_args = [abs(np.angle(r)) for r in roots if not (abs(r.imag) < 1e-10 and r.real > 0) and abs(r) > 1e-12]
        safe_th = min([0.1] + [0.5 * a for a in other_args if a > 1e-6])
        ei = np.exp(1j * safe_th)

        def f(t):
            z = t * ei
            num = sum(p[k] * z**k for k in range(len(p)))
            den = sum(q[k] * z**k for k in range(len(q)))
            return (ei / eps) * np.exp(-z / eps) * (num / den)

        re_v, _ = integrate.quad(lambda t: f(t).real, 0.0, np.inf, epsabs=1e-11, epsrel=1e-11, limit=200)
        im_v, _ = integrate.quad(lambda t: f(t).imag, 0.0, np.inf, epsabs=1e-11, epsrel=1e-11, limit=200)
        return re_v, abs(im_v), roots

    r31, i31, _ = pb_eval(DE[:5], 3, 1)
    r22, i22, _ = pb_eval(DE[:5], 2, 2)
    r13, i13, _ = pb_eval(DE[:5], 1, 3)
    assert abs(r31 - 1.64) < 0.01 and abs(i31 - 0.05) < 0.01
    assert abs(r22 - 1.94) < 0.01 and abs(i22 - 0.56) < 0.01
    assert abs(r13 - 1.76) < 0.01 and abs(i13 - 0.01) < 0.01

    DE_32 = pb_eval(DE, 3, 2)
    DE_23 = pb_eval(DE, 2, 3)
    DU_31_4 = pb_eval(DU[:5], 3, 1)
    DU_22_4 = pb_eval(DU[:5], 2, 2)
    DU_13_4 = pb_eval(DU[:5], 1, 3)
    DU_41 = pb_eval(DU, 4, 1)
    DU_32 = pb_eval(DU, 3, 2)
    DU_23 = pb_eval(DU, 2, 3)
    DU_14 = pb_eval(DU, 1, 4)
    assert abs(DE_32[0] - 1.9516) < 1e-3 and abs(DE_23[0] - 1.9556) < 1e-3
    assert abs(DU_32[0] - 0.5602) < 1e-3 and abs(DU_23[0] - 0.6074) < 1e-3
    assert DU_41[0] < 0.5 and DU_14[0] < 0.5

    def pos_poles(roots):
        return sorted([float(r.real) for r in roots if abs(r.imag) < 1e-8 and r.real > 0])

    assert len(pos_poles(DU_31_4[2])) == 0 and len(pos_poles(DU_22_4[2])) == 0 and len(pos_poles(DU_13_4[2])) == 0
    p_DE32 = pos_poles(DE_32[2])[0]
    p_DE23 = pos_poles(DE_23[2])[0]
    p_DU32 = pos_poles(DU_32[2])[0]
    p_DU23_all = pos_poles(DU_23[2])
    assert len(p_DU23_all) == 2
    assert abs(p_DE32 - 2.012) < 1e-3 and abs(p_DE23 - 2.023) < 1e-3
    assert abs(p_DU32 - 0.885) < 1e-3 and abs(p_DU23_all[0] - 1.336) < 1e-3 and abs(p_DU23_all[1] - 9.814) < 1e-3
    print(f"  4-loop SU(2)_0 DE (reproducing 2603.09977 Supp. Table I): "
          f"[3/1]={r31:.2f}+-{i31:.2f}, [2/2]={r22:.2f}+-{i22:.2f}, [1/3]={r13:.2f}+-{i13:.2f}")
    print(f"  5-loop SU(2)_0 DE: [3/2]={DE_32[0]:.4f}+-{DE_32[1]:.4f} (pole {p_DE32:.3f}), "
          f"[2/3]={DE_23[0]:.4f}+-{DE_23[1]:.4f} (pole {p_DE23:.3f})")
    print(f"  4-loop SU(2)_0 DU (pole-free on R+): [3/1]={DU_31_4[0]:.4f}, [2/2]={DU_22_4[0]:.4f}, [1/3]={DU_13_4[0]:.4f}")
    print(f"  5-loop SU(2)_0 DU: [4/1]={DU_41[0]:.4f}, [3/2]={DU_32[0]:.4f}+-{DU_32[1]:.4f} (pole {p_DU32:.3f}), "
          f"[2/3]={DU_23[0]:.4f}+-{DU_23[1]:.4f} (poles {p_DU23_all[0]:.3f}, {p_DU23_all[1]:.3f}), [1/4]={DU_14[0]:.4f}")


if __name__ == "__main__":
    t0 = time.time()
    verify_section1()
    verify_section2()
    verify_section3()
    verify_section4()
    verify_section5()
    print("\n" + "=" * 72)
    print(f"ALL VERIFICATIONS PASSED SUCCESSFULLY in {time.time() - t0:.2f}s.")
    print("=" * 72)
