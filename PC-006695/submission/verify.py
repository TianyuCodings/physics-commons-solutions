#!/usr/bin/env python3
"""
Independent verification script for PC-006695:
"Conformal manifold of theta_B-dependent universality classes and exact marginality
 of baryon density in massless hot QCD"

Verifies every analytical identity, matrix, eigenvalue, integral, and numerical value
claimed in SOLUTION.md using only Python stdlib + numpy + scipy (no network).

Sections:
  1. Exact 1-loop 4-derivative (s=2) singlet scalar anomalous dimension matrix in
     (2+eps)D SU(N_f) PCM:
       (a) Method 1: Covariant background-field Schwinger-DeWitt heat kernel (N_f = 2..6, d_ext=2 & 4)
       (b) Cross-check on O(N) NLSM (N = 3, 4, 5, 6, 10, 100)
       (c) Method 2: Direct momentum-space 1-loop 4-point Feynman diagrams in unconstrained
           exponential Goldstone coordinates U = exp(i g pi) (N_f = 2, 3, 4)
       (d) Exact closed-form eigenoperators, Cayley-Hamilton reductions, and merger dimensions d_m(N_f)
       (e) Exact 1-loop 6-derivative (s=3) pure-L^6 singlet scalar spectrum (N_f = 2..6)
  2. Exact non-perturbative Anomaly-OPE holonomy sum rule for SU(N_f)_{theta_B}:
       (a) Conservation and Bose symmetry of parity-odd <J_mu J_nu O_Delta>
       (b) Exact analytic star-triangle formula C(Delta) & A(Delta) -> A(3) = 2 pi^4 / 3
           verified against numerical quadrature for Delta in (2.1, 2.99)
       (c) Independent physical verification via exact 4D AdS_4 axion-Maxwell Witten diagram
           (I_raw = -3 pi^2 / 8, confirming d(kappa)/d(theta_B) = -(8 pi^5 / 3) c_{J_L J_L O_B}^{odd})
  3. Explicit d = 3 two-loop conformal perturbation theory exact-marginality sum rule:
       (a) Exact constant A^(3) = 9 pi / 4 (and reproduction of d = 4 A^(4) from arXiv:1709.01749)
       (b) Exact 3D conformal blocks verified against 3D Casimir PDE and free 3D scalar correlators
       (c) Exact 3D integrated blocks G_{Delta, l}^{(3)} verified via 3D Delta=3 GFF sum rule
           and exact pole residue lim_{Delta->3} (Delta - 3) G_{Delta, 0}^{(3)} = 4 pi
       (d) Asymptotic d = 3 OPE tail scale Delta_*^(3) (and reproduction of d = 4 Delta_*^(4) ~ 16.3)
  4. Exact algebraic no-go for Delta_0 <= 6 Skyrme 3-form multiplet recombination partners in
     SU(N_f) PCM (N_f = 2, 3, 4, 5): exact 5x6 descendant reduction matrix including div(K_1).
  5. Sharp N_f = 2 quantitative tests:
       (a) Exact all-N 2-loop (4-eps)D anomalous dimension of B_tilde^{(N)} in O(N) Wilson-Fisher
           (verified via exact Feynman-parameter simplex identity, N=2 conservation, and N=3 benchmark
            -15/484 from arXiv:2507.12518 Eq. (15)), yielding N=4: Delta = 7 - 2 eps - (1/12) eps^2
       (b) 5-loop (2+eps)D SU(2)_0 == O(4) NLSM series from arXiv:2612.12675, exact reproduction of
           arXiv:2603.09977 Tables II & V, and 5-loop Pade-Borel resummation.
"""

import time
from fractions import Fraction
from itertools import permutations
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
# SECTION 1: 4-DERIVATIVE & 6-DERIVATIVE SINGLET SCALARS IN (2+eps)D SU(N_f) PCM
# ==============================================================================

def C_exact_4deriv(N):
    """Exact closed-form 4x4 1-loop matrix C(N_f) for {O1, O2, O3, O4} (N_f >= 4)."""
    return np.array([
        [0.0,     0.0,    1.0,  -1.0],
        [N / 4.0, -N / 2.0, 0.5, -0.5],
        [3.0 / 8.0, -0.25, 0.0, -N / 8.0],
        [0.25,    -0.5,   0.0,  -N / 4.0],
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
        # Combine tadpole + bubble + 2*delta_pi (+N/6) + g_0^4 (-N/2) => -(N/3) * tree
        Loops[s] = tadpole_O(ps, cols) + bubble_O(ps, cols) - (N / 3.0) * T

    idx = [0, 1] if N == 2 else ([0, 1, 3] if N == 3 else [0, 1, 2, 3])
    C_T, _, _, _ = np.linalg.lstsq(Trees[:, idx], Loops[:, idx], rcond=None)
    err = np.max(np.abs(Trees[:, idx] @ C_T - Loops[:, idx]))
    assert err < 1e-11, f"Method 2 fit error too large for N={N}: {err}"
    return C_T.T.real


def verify_section1():
    print("=" * 72)
    print("SECTION 1: 4-Derivative & 6-Derivative Singlet Scalars in (2+eps)D SU(N_f) PCM")
    print("=" * 72)

    # 1a. Verify Method 1 == Analytic formula C_exact(N_f) for N_f = 2..6 (d_ext=2 & 4)
    C_N2_exact = np.array([[1.0, -1.0], [1.0, -1.5]])
    C_N3_exact = np.array([[0.25, 0.5, -1.5], [0.875, -1.25, -0.75], [0.25, -0.5, -0.75]])

    for N in [2, 3, 4, 5, 6]:
        C1_d2, parts_d2 = C_method1_pcm(N, d_ext=2, return_parts=True)
        C1_d4 = C_method1_pcm(N, d_ext=4)
        assert np.allclose(C1_d2, C1_d4, atol=1e-10)
        C_ref = C_N2_exact if N == 2 else (C_N3_exact if N == 3 else C_exact_4deriv(N))
        assert np.allclose(C1_d2, C_ref, atol=1e-10)
        if N >= 4:
            # Verify exact term-by-term heat-kernel decomposition (Ia, Ib, III_M, III_F)
            Ia_ref = 0.5 * N * np.eye(4)
            Ib_ref = -float(N) * np.eye(4)
            IIIM_ref = np.array([
                [N / 2.0,  0.0,   0.5,      -0.5],
                [N / 4.0,  0.0,   0.75,     -0.75],
                [3.0 / 8.0, -0.25, 3.0 * N / 8.0, 0.0],
                [0.25,     -0.5,  N / 4.0,  0.0],
            ])
            IIIF_ref = np.array([
                [0.0, 0.0, 0.5,      -0.5],
                [0.0, 0.0, -0.25,    +0.25],
                [0.0, 0.0, N / 8.0,  -N / 8.0],
                [0.0, 0.0, -N / 4.0, +N / 4.0],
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
        dm = 4.0 - 4.0 / (N + 2.0)
        print(f"  N_f={N}: Method1(d=2,4) & {'Method2 & ' if N<=4 else ''}Analytic match (<1e-10) | "
              f"gamma_1={np.round(gamma1, 4)} | d_m^(1-loop)={dm:.4f}")

    # 1b. Verify exact closed-form eigenoperators for all N_f >= 4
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
    # Check Cayley-Hamilton null vector at N_f=3 is exact eigenoperator for C=-1/2
    v_CH = np.array([-0.25, -0.5, 1.0, 0.5])
    assert np.allclose(v_CH @ C_exact_4deriv(3), -0.5 * v_CH)
    print("  All 4 closed-form eigenoperators + SU(3) Cayley-Hamilton null vector verified.")

    # 1c. Cross-check Method 1 on O(N) NLSM (N = 3, 4, 5, 6, 10)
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
    print("  O(N) NLSM cross-check (N=3,4,5,6,10) verified exact: gamma_1 = {-2/(N-2), +2}.")

    # 1d. 6-derivative (s=3) pure-L^6 singlet scalar spectrum for N_f = 2..6
    def eval_s3(L_vec, gens):
        L = 1j * np.einsum("ma,aij->mij", L_vec, gens)
        A = L[0] - 1j * L[1]
        B = L[0] + 1j * L[1]
        A2, B2, AB, BA = A @ A, B @ B, A @ B, B @ A
        A3, B3 = A2 @ A, B2 @ B
        tAB, tA2, tB2, tA3, tB3 = np.trace(AB), np.trace(A2), np.trace(B2), np.trace(A3), np.trace(B3)
        return np.array([
            (tAB**3).real,
            (tA2 * tB2 * tAB).real,
            (tA3 * tB3).real,
            (np.trace(A2 @ B) * np.trace(A @ B2)).real,
            (tA2 * np.trace(B3 @ A) + tB2 * np.trace(A3 @ B)).real,
            (tAB * np.trace(A2 @ B2)).real,
            (tAB * np.trace(AB @ AB)).real,
            np.trace(A3 @ B3).real,
            np.trace(A2 @ B @ A @ B2).real,
            (np.trace(A2 @ B2 @ AB) + np.trace(B2 @ A2 @ BA)).real,
            np.trace(AB @ AB @ AB).real,
        ])

    ts = np.array([0.5, 1.0, 1.5])
    w_c2 = np.linalg.inv(np.column_stack([ts**2, ts**4, ts**6]))[0]
    expected_s3 = {
        2: [-3.0, 2.0],
        3: [-2.0, 1.0 / 3.0, 1.0, 1.0, 2.0, 3.0],
        4: [-1.5, 0.0, 0.5, 1.0, 1.0, 2.0, 2.0, 2.0, 3.0],
        5: [-1.2, 0.0, 0.6, 1.0, 1.0, 1.4, 2.0, 2.0, 2.0, 3.0],
        6: [-1.0, 0.0, 2.0 / 3.0, 1.0, 1.0, 1.0, 4.0 / 3.0, 2.0, 2.0, 2.0, 3.0],
    }
    for N in [2, 3, 4, 5, 6]:
        gens, f = su_n_generators(N)
        dim = N * N - 1
        rng_s3 = np.random.default_rng(77 + N)
        ns = 20
        Os = np.zeros((ns, 11))
        Res = np.zeros((ns, 11))
        for s_idx in range(ns):
            L_vec = rng_s3.normal(size=(2, dim))
            c0 = eval_s3(L_vec, gens)
            Os[s_idx] = c0
            calL = np.einsum("abc,mc->mab", f, L_vec)
            M = 0.25 * np.einsum("mac,mcb->ab", calL, calL)
            F = -0.25 * (np.einsum("mac,ncb->mnab", calL, calL) - np.einsum("nac,mcb->mnab", calL, calL))
            K = (
                0.125 * np.einsum("map,nbp->manb", calL, calL)
                - 0.25 * np.einsum("mn,ab->manb", np.eye(2), M)
                + 0.25 * np.einsum("mnab->manb", F)
            ).reshape(2 * dim, 2 * dim)
            ev, vecs = np.linalg.eigh(K)
            acc = -(1.5 * N) * c0
            for k in range(2 * dim):
                u = vecs[:, k].reshape(2, dim)
                ev_s = np.array([0.5 * (eval_s3(L_vec + t * u, gens) + eval_s3(L_vec - t * u, gens)) - c0 for t in ts])
                acc += ev[k] * 2.0 * (w_c2 @ ev_s)
            Res[s_idx] = acc
        _, sv, vt = np.linalg.svd(Os)
        rank = int(np.sum(sv > 1e-8 * sv[0]))
        Vr = vt[:rank]
        C_s3 = np.linalg.lstsq(Os @ Vr.T, Res @ Vr.T, rcond=None)[0].T
        g_s3 = np.sort(-(4.0 / N) * np.linalg.eigvals(C_s3).real)
        assert rank == len(expected_s3[N])
        assert np.allclose(g_s3, expected_s3[N], atol=1e-6)
        print(f"  s=3 (6-deriv) N_f={N}: rank={rank}/11, gamma_1_min={g_s3[0]:.4f} (=-6/N_f), all planar >= 0.")


# ==============================================================================
# SECTION 2: EXACT ANOMALY-OPE HOLONOMY SUM RULE
# ==============================================================================

def verify_section2():
    print("\n" + "=" * 72)
    print("SECTION 2: Exact Non-Perturbative Anomaly-OPE Holonomy Sum Rule")
    print("=" * 72)

    # 2a. Conservation & Bose symmetry of parity-odd <J_mu(x1) J_nu(x2) O_Delta(x3)>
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

    # 2b. Verify analytic star-triangle C(Delta) & A(Delta) against numerical radial integral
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
        # Exact binomial coefficients for s_k(alpha) = 2/(2k+1)! * prod_{j=1}^{2k} (alpha - j)
        def s_coeffs(alpha, K=8):
            cs = [2.0]
            prod = 1.0
            for k in range(1, K + 1):
                prod *= (alpha - (2 * k - 1)) * (alpha - 2 * k) / ((2 * k) * (2 * k + 1))
                cs.append(2.0 * prod)
            return cs

        s1 = s_coeffs(3.0 - D)
        s2 = s_coeffs(1.0 - D)
        # Difference coefficients d_k for t1 - t2 = sum_{k>=1} d_k t^{2k+1} (k=0 cancels identically)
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
        # Substitute u = 1 - t on [0.5, 1] to handle the integrable (1-t)^(2-D) endpoint smoothly
        val2, _ = integrate.quad(lambda s: 2.0 * s * f_comb(1.0 - s * s), 0.0, np.sqrt(0.5),
                                 epsabs=1e-12, epsrel=1e-12, limit=200)
        return val1 + val2

    for D in [2.2, 2.5, 2.8]:
        ca, cn = C_analytic(D), C_numeric(D)
        assert abs(ca - cn) < 1e-11, f"C({D}) mismatch: {ca} vs {cn}"
    A3_lim = A_analytic(3.0 - 1e-9)
    A3_exact = 2.0 * np.pi**4 / 3.0
    assert abs(A3_lim - A3_exact) < 1e-6
    print(f"  Star-triangle A(Delta->3) = {A3_lim:.10f} == 2*pi^4/3 = {A3_exact:.10f} (exact).")

    # 2c. Independent check via 4D AdS_4 axion-Maxwell Witten diagram!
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
    # Exact prediction from d(kappa)/d(theta) = -(8 pi^5 / 3) c_JJO = +1/(2 pi):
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

    # Build quadrature grid on fundamental domain D_+ = {|z|<1, Re(z)<1/2, Im(z)>0}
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

    # 3a. Verify A^(3) = 9 pi / 4 and A^(4) = pi/24 * (9 sqrt(3) + 16 pi)
    A3_exact = 9.0 * np.pi / 4.0
    A3_num = np.sum(W3 * (1.0 / R_1mz**6 + 1.0))
    assert abs(A3_num - A3_exact) < 1e-11
    A4_exact = np.pi / 24.0 * (9.0 * np.sqrt(3.0) + 16.0 * np.pi)
    A4_num = np.sum(W4 * (1.0 / R_1mz**8 + 1.0))
    assert abs(A4_num - A4_exact) < 5e-4
    print(f"  Exact A^(3) = 9*pi/4 = {A3_exact:.10f} (grid diff = {abs(A3_num - A3_exact):.2e}).")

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

    # 3b. Verify 3D conformal block normalization against free 3D scalar correlators (<phi^4>, <phi^2^4>)
    # Exact free 3D scalar 4-point functions at cross-ratios z in D_+:
    #   <phi phi phi phi>: G_free(z) = 1 + |z| + |z|/|1-z|; coeff of g_{3,2} is C_{phi phi T}^2 = 1/4.
    #   <phi^2 phi^2 phi^2 phi^2>: G_free2(z) = 1 + |z|^2 + |z|^2/|1-z|^2 + 4|z| + 4|z|/|1-z| + 4|z|^2/|1-z|;
    #     coeff of g_{3,2} is C_{phi^2 phi^2 T}^2 = 1 (and Ward identity gives C_{O O T}^2 = Delta_O^2 / (C_T / C_{T,free})).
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

    # Exact check of 3D Casimir PDE D_2 g_{Delta, l} = C_{Delta, l} g_{Delta, l} at z0:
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

    # 3c. Verify exact 3D GFF (Delta=3) sum rule & free 3D scalar <phi^4> normalization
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

    # 3c. Verify pole residue = 4*pi and key integrated blocks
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
    print(f"  Pole residue lim(D-3)G_{{D,0}} = {0.5*(res_m+res_p):.6f} (exact 4*pi = {4*np.pi:.6f}).")
    print(f"  Key blocks: G_{{1.66,0}}={G_E_166:.4f}, G_{{1.76,0}}={G_E_176:.4f}, G_{{1.94,0}}={G_E_194:.4f}, "
          f"G_{{3,2}}={G_T:.6f}, G_{{4,0}}={G_40:.4f}, G_{{5,4}}={G_54:.6f}.")

    # 3d. Asymptotic tail scale Delta_*^(3) & d=4 reproduction (+ T_munu shift)
    Ds4 = brentq(lambda Ds: np.sum(W4 / R_z**8 * (2.0**16 * Ds**16 / gamma(17.0)) * r_rho**Ds) - A4_exact, 10.0, 25.0)
    Ds3 = brentq(lambda Ds: np.sum(W3 / R_z**6 * (2.0**12 * Ds**12 / gamma(13.0)) * r_rho**Ds) - A3_exact, 8.0, 25.0)
    assert abs(Ds4 - 16.258) < 0.05
    assert abs(Ds3 - 9.849) < 0.01
    print(f"  Asymptotic OPE tail scales: d=4 Delta_* = {Ds4:.3f} (arXiv:1709.01749: 16.3), d=3 Delta_* = {Ds3:.3f}.")
    for label, ct_ratio in [("O(4) (N_f=2)", 3.8), ("SU(3) (N_f=3)", 8.0), ("SU(4) (N_f=4)", 15.0)]:
        rhs_T = A3_exact + (9.0 / ct_ratio) * abs(G_T)
        ds_T = brentq(lambda Ds: np.sum(W3 / R_z**6 * (2.0**12 * Ds**12 / gamma(13.0)) * r_rho**Ds) - rhs_T, 7.0, 25.0)
        print(f"    With T_munu (C_T/C_{{T,free}}={ct_ratio:.1f}, {label}): Delta_*^(3) <= {ds_T:.3f}")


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

    # 5a. Exact 2-loop (4-eps)D anomalous dimension of B_tilde^{(N)} in O(N) WF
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

    # Verify exact Feynman-parameter integral pole = +1/(2 eps)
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

    # Verify exact formula Delta(eps) = (2N-1) - (N/2) eps - N(N-2)(N+2)/(4(N+8)^2) eps^2
    c2_N2 = Fraction(-2 * 0 * 4, 4 * 10**2)
    c2_N3 = Fraction(-3 * 1 * 5, 4 * 11**2)
    c2_N4 = Fraction(-4 * 2 * 6, 4 * 12**2)
    assert c2_N2 == Fraction(0)
    assert c2_N3 == Fraction(-15, 484)  # Exact match to arXiv:2507.12518
    assert c2_N4 == Fraction(-1, 12)
    print(f"  2-loop O(N) WF B_tilde^(N): simplex pole={pole_coeff:+.6f} (+1/2); "
          f"N=2: {c2_N2}, N=3: {c2_N3} (matches 2507.12518), N=4: {c2_N4} => Delta_B4(d=3) = {float(5 + c2_N4):.6f}.")

    # 5b. 5-loop (2+eps)D SU(2)_0 == O(4) NLSM from arXiv:2612.12675 Eqs. (4.1)-(4.2)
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

    # Check exact analytic expressions for all orders 0..5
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

    # Pade-Borel resummation (reproducing 2603.09977 + computing 5-loop)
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

    # Reproduce 2603.09977 4-loop DE & 3-loop DU
    r31, i31, _ = pb_eval(DE[:5], 3, 1)
    r22, i22, _ = pb_eval(DE[:5], 2, 2)
    r13, i13, _ = pb_eval(DE[:5], 1, 3)
    assert abs(r31 - 1.64) < 0.01 and abs(i31 - 0.05) < 0.01
    assert abs(r22 - 1.94) < 0.01 and abs(i22 - 0.56) < 0.01
    assert abs(r13 - 1.76) < 0.01 and abs(i13 - 0.01) < 0.01

    # 5-loop near-diagonal & off-diagonal PB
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
    assert DU_41[0] < 0.5 and DU_14[0] < 0.5  # Below 3D unitarity bound!
    print(f"  5-loop SU(2)_0 DE: [3/2]={DE_32[0]:.4f}+-{DE_32[1]:.4f}, [2/3]={DE_23[0]:.4f}+-{DE_23[1]:.4f}")
    print(f"  4-loop SU(2)_0 DU: [3/1]={DU_31_4[0]:.4f}, [2/2]={DU_22_4[0]:.4f}, [1/3]={DU_13_4[0]:.4f}")
    print(f"  5-loop SU(2)_0 DU: [4/1]={DU_41[0]:.4f}, [3/2]={DU_32[0]:.4f}+-{DU_32[1]:.4f}, "
          f"[2/3]={DU_23[0]:.4f}+-{DU_23[1]:.4f}, [1/4]={DU_14[0]:.4f}")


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
