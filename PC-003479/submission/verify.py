#!/usr/bin/env python3
"""Independent verification script for Physics Commons PC-003479 (PC-3479, Revision 1):
Four-point ultraviolet finiteness of pure 4D N=6 and N=8 supergravity at L=N-1 loops.

Dependencies: Python 3 standard library, numpy, scipy only (no network).

Verifies 6 mathematical/computational suites:
  Suite 1: Refutation of arXiv:2312.06794 local-U(N) breaking in arXiv:1105.6087 harmonic
           superspace (exact flag-bundle covariance for N=4,5,6,8 with all N^2 local params free).
  Suite 2: Verification of arXiv:1105.6087 normal-ordering Berezinian (vanishing superspace volume)
           and exact S_4 Weingarten Haar integrals (Eqs. 4.8, 4.16, 4.17).
  Suite 3: Complete O(lambda) deformed twisted self-duality & supersymmetry audit (arXiv:2304.10514):
           - 3A: All-orders-in-scalars symplectic, Maurer-Cartan, all-orders master doublet,
                 spinor Dirac/RS, scalar Noether (Dirac + RS), spacetime-dependent V(x) S_vec,
                 nonlinear Pauli shift d(S^cl+lam S^CT)/dO^+ = -Fcal^{+def}, and local-eps(x)
                 de Wit-Nicolai Pauli bilinear cancellation identities (n_v = 10, 16, 28).
           - 3B: Non-tautological O(lambda) M- and Mbar-cancellation for a multi-term counterterm
                 S^CT (including F^+ X F^-, F^+ Z F^+, and fermionic linear-in-F^+/- terms) computed
                 directly from delta A_mu^I and Delta G^+/- = -2 dS^CT/dF^+/- without inserting M
                 by hand, PLUS explicit negative controls confirming that replacing M -> M_rand in
                 hat_delta chi or Mbar -> Mbar_rand in hat_delta psibar FAILS at O(1).
           - 3C: Complete all-4-legs off-shell (p_i^2 != 0) treatment of delta F^-, delta F^+,
                 delta X (both delta Rbar and off-shell delta R), and the fermionic terms of the
                 linearized Freedman-Tonni D^{2k} R^4 counterterm (arXiv:1101.1672 Eq. 6.8) across
                 partitions (0188), (0278), (0368), and (1268)_I, proving zero-parameter exact
                 local polynomial EOM decompositions compatible with G-invariance/covariance.
           - 3D: Non-tautological O(lambda) 3-way commutator [delta_G^def, delta_S^def]|_{EOM^def} = 0
                 directly on Freedman-Tonni partitions (1268)_I (all 3 terms nonzero on Fcal^{+def}_3,
                 and local vector deformation on Fcalb^{-def}_2), (0368) (deformed Dirac EOM on
                 Fcal^{+def}_3), and (0278) (deformed RS EOM on Fcalb^{-def}_2), solving the actual
                 deformed fermion EOMs and curling actual vector deformations delta^(1) A_mu without
                 inserting M by hand, with negative controls omitting each term and replacing M -> M_rand.
           - 3E: Exact all-orders-in-lambda unitary-gauge G-covariance of Fcal^{+def} vs O(lambda)
                 breakdown of Fcal^{+cl} for n_v = 10, 16, 28 (N=5,6,8).
  Suite 4: Exact Littlewood-Pieri plethysm for N=6, L=5 (n_C(2q)=p_3(q), n_S(2q-1)) vs
           N=5, L=4 and N=8, L=7, plus Dobrev-Petkova SU(2,2|6) unitarity bounds.
  Suite 5: Exact 4-point N=6, L=5 superamplitude dictionary between (J1,J2), (I1,I3),
           (I^6_1, I^6_2), and (s^2, tu), proving I^6_1 + 32 I^6_2 is the N=8 truncation.
  Suite 6: Exact 5-point SSL (S_1..S_4) and 6-point NMHV (O_1..O_3) on-shell superamplitudes,
           direct numerical soft-scalar limit p_6 -> 0, codimension-1 SO*(12) obstruction
           (c_3 = 2 c_2 <=> 2 a_++ - 2 a_+- - a_nf = 0), and unique cancelling counterterm.
"""

import time
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, permutations
from math import comb
import numpy as np
from scipy.linalg import expm

T_START = time.time()


# ==============================================================================
# SUITE 1: LOCAL U(N) GAUGE INVARIANCE OF 1105.6087 HARMONIC SUPERSPACE
# ==============================================================================
def suite_1_harmonic_bundle():
    print("\n=== SUITE 1: LOCAL U(N) COVARIANCE OF (N,1,1) HARMONIC SUPERSPACE (2312.06794 AUDIT) ===")
    rng = np.random.default_rng(101)
    for N in [4, 5, 6, 8]:
        Xu = rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N))
        u = expm(0.5 * (Xu - Xu.conj().T))
        Xg = rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N))
        g = expm(0.5 * (Xg - Xg.conj().T))
        g_inv = g.conj().T
        Xom = rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N))
        Om = 0.5 * (Xom - Xom.conj().T)
        Xdg = rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N))
        dA_g = 0.5 * (Xdg - Xdg.conj().T) @ g

        h = np.zeros((N, N), dtype=complex)
        h[0, 0] = np.exp(1j * rng.uniform(0, 2 * np.pi))
        Xm = rng.normal(size=(N - 2, N - 2)) + 1j * rng.normal(size=(N - 2, N - 2))
        h[1:N - 1, 1:N - 1] = expm(0.5 * (Xm - Xm.conj().T))
        h[N - 1, N - 1] = np.exp(1j * rng.uniform(0, 2 * np.pi))

        u_p = h @ u @ g_inv

        chi = np.zeros((N, N, N), dtype=complex)
        chib = np.zeros((N, N, N), dtype=complex)
        for i in range(N):
            for j in range(i + 1, N):
                for k in range(j + 1, N):
                    val = rng.normal() + 1j * rng.normal()
                    valb = rng.normal() + 1j * rng.normal()
                    for sgn, (a, b, c) in [(+1, (i, j, k)), (-1, (i, k, j)), (-1, (j, i, k)),
                                           (+1, (j, k, i)), (+1, (k, i, j)), (-1, (k, j, i))]:
                        chi[a, b, c] = sgn * val
                        chib[a, b, c] = sgn * valb

        def build_R(chi_, chib_):
            J = np.einsum('ikm,jlm->ikjl', chib_, chi_)
            Jtr1 = np.einsum('kmjm->kj', J)
            Jtr2 = np.einsum('mnmn->', J)
            H = 0.5 * Jtr1 - (1.0 / 16.0) * np.eye(N) * Jtr2
            G = -(1.0 / 48.0) * Jtr2
            d = np.eye(N)
            return (-J
                    + np.einsum('ij,kl->ikjl', d, H)
                    + 0.5 * np.einsum('kl,ij->ikjl', d, H)
                    - np.einsum('kj,il->ikjl', d, H)
                    - np.einsum('il,kj->ikjl', d, H)
                    - (0.5 * np.einsum('ij,kl->ikjl', d, d) + 2.0 * np.einsum('kj,il->ikjl', d, d)) * G)

        R_base = build_R(chi, chib)
        u_inv = u.conj().T
        R_hat = np.einsum('i,j,Ik,ikjl,lJ->IJ', u[0, :], u_inv[:, N - 1], u, R_base, u_inv)

        chi_p = np.einsum('abc,ai,bj,ck->ijk', chi, g_inv, g_inv, g_inv)
        chib_p = np.einsum('ia,jb,kc,abc->ijk', g, g, g, chib)
        R_base_p = build_R(chi_p, chib_p)
        u_p_inv = u_p.conj().T
        R_hat_p = np.einsum('i,j,Ik,ikjl,lJ->IJ', u_p[0, :], u_p_inv[:, N - 1], u_p, R_base_p, u_p_inv)

        h_wt = [1] + [0] * (N - 2) + [-1]
        f_up_before = max(abs(R_hat[I, J]) for I in range(N) for J in range(N) if h_wt[I] > h_wt[J])
        f_up_after = max(abs(R_hat_p[I, J]) for I in range(N) for J in range(N) if h_wt[I] > h_wt[J])

        phase_1N = h[0, 0] * np.conj(h[N - 1, N - 1])
        R_hat_exp = phase_1N * (h @ R_hat @ h.conj().T)
        R_err = np.linalg.norm(R_hat_p - R_hat_exp) / np.linalg.norm(R_hat_exp)

        B_orig = np.einsum('i,j,ikl,jkl->', u[0, :], u_inv[:, N - 1], chib, chi)
        B_p = np.einsum('i,j,ikl,jkl->', u_p[0, :], u_p_inv[:, N - 1], chib_p, chi_p)
        B_err = abs(B_p - phase_1N * B_orig) / abs(B_orig)

        dA_ginv = -g_inv @ dA_g @ g_inv
        Om_p = g @ Om @ g_inv + dA_g @ g_inv
        om_orig = u @ Om @ u_inv
        om_p = (h @ u @ dA_ginv @ g @ u_inv @ h.conj().T) + (u_p @ Om_p @ u_p_inv)
        conn_err = np.linalg.norm(om_p - h @ om_orig @ h.conj().T) / np.linalg.norm(om_orig)

        print(f"  N={N}: f_+ before={f_up_before:.2e}, after full local U({N})={f_up_after:.2e} | "
              f"R_cov={R_err:.2e} | B_cov={B_err:.2e} | conn_cov={conn_err:.2e}")
        assert f_up_before < 1e-13 and f_up_after < 1e-13
        assert R_err < 1e-13 and B_err < 1e-13 and conn_err < 1e-13
    print("  [PASS] Suite 1: All N^2 local U(N) gauge symmetries are strictly unbroken.")


# ==============================================================================
# SUITE 2: 1105.6087 BEREZINIAN NORMAL ORDERING & EXACT S_4 WEINGARTEN INTEGRALS
# ==============================================================================
def suite_2_bhs_berezinian_and_weingarten():
    print("\n=== SUITE 2: 1105.6087 NORMAL-ORDERING BEREZINIAN & WEINGARTEN HARMONIC INTEGRALS ===")
    rng = np.random.default_rng(123)
    B = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))

    def gmul(a, b):
        res = np.zeros(16, dtype=complex)
        for ma in range(16):
            if a[ma] == 0:
                continue
            for mb in range(16):
                if b[mb] == 0 or (ma & mb):
                    continue
                inv = sum(bin(mb & ((1 << i) - 1)).count('1') for i in range(4) if (ma >> i) & 1)
                res[ma | mb] += (-1 if (inv & 1) else 1) * a[ma] * b[mb]
        return res

    gen = [np.zeros(16, dtype=complex) for _ in range(4)]
    for i in range(4):
        gen[i][1 << i] = 1.0
    X = sum(B[a, bd] * gmul(gen[a], gen[2 + bd]) for a in range(2) for bd in range(2))
    X2 = gmul(X, X)

    def apply_D(a, state):
        out = np.zeros_like(state)
        out[1 + a] += state[0]
        if a == 0:
            out[5] += state[2]
        else:
            out[5] -= state[1]
        for bd in range(2):
            out[7 + 2 * a + bd] += state[3 + bd]
        out[13 + a] += state[6]
        for bd in range(2):
            out[11 + bd] += state[7 + 2 + bd] if a == 0 else -state[7 + bd]
        out[15] += state[14] if a == 0 else -state[13]
        return out

    def apply_Dbar(bd, state):
        def KL(a, bd_, g, d):
            return 0.5 * (d == a) * B[g, bd_] - 0.5 * (d == g) * B[a, bd_]
        def KR(a, bd_, gd, dd):
            return -0.5 * (dd == bd_) * B[a, gd] + 0.5 * (dd == gd) * B[a, bd_]

        out = np.zeros_like(state)
        out[3 + bd] += state[0]
        for a in range(2):
            out[7 + 2 * a + bd] -= state[1 + a]
        if bd == 0:
            out[6] += state[4]
        else:
            out[6] -= state[3]
        out[11 + bd] += state[5]
        for d in range(2):
            out[1 + d] += KL(0, bd, 1, d) * state[5]
        for a in range(2):
            for gd in range(2):
                st = state[7 + 2 * a + gd]
                for dd in range(2):
                    out[3 + dd] += KR(a, bd, gd, dd) * st
                if bd == 0 and gd == 1:
                    out[13 + a] -= st
                elif bd == 1 and gd == 0:
                    out[13 + a] += st
        for gd in range(2):
            st = state[11 + gd]
            for d in range(2):
                out[7 + 2 * d + gd] += KL(0, bd, 1, d) * st
            for dd in range(2):
                out[7 + 2 + dd] += KR(0, bd, gd, dd) * st
                out[7 + dd] -= KR(1, bd, gd, dd) * st
            if bd == 0 and gd == 1:
                out[15] += st
            elif bd == 1 and gd == 0:
                out[15] -= st
        for a in range(2):
            out[6] += (KR(a, bd, 0, 0) + KR(a, bd, 1, 1)) * state[13 + a]
        st = state[15]
        for d in range(2):
            out[13 + d] += KL(0, bd, 1, d) * st
        out[14] += (KR(0, bd, 0, 0) + KR(0, bd, 1, 1)) * st
        out[13] -= (KR(1, bd, 0, 0) + KR(1, bd, 1, 1)) * st
        return out

    def apply_op(op_fn, gen_offset, state):
        out = np.zeros_like(state)
        st_s = state.copy()
        for m in range(16):
            if bin(m).count('1') & 1:
                st_s[:, m] *= -1
        for k in range(2):
            d_st = op_fn(k, st_s)
            for idx in range(16):
                out[idx] += gmul(gen[gen_offset + k], d_st[idx])
        return out

    def exp_op(op, state):
        res, cur = state.copy(), state.copy()
        for k in range(1, 5):
            cur = op(cur) / k
            res += cur
        return res

    phi = np.zeros((16, 16), dtype=complex)
    phi[0, 0] = 1.0
    comm_err = np.linalg.norm(
        apply_Dbar(0, apply_Dbar(1, apply_D(0, apply_D(1, phi))))
        - apply_D(0, apply_D(1, apply_Dbar(0, apply_Dbar(1, phi))))
    )
    eA = lambda s: apply_op(apply_D, 0, s)
    eC = lambda s: apply_op(apply_Dbar, 2, s)
    LHS = 0.5 * (exp_op(eA, exp_op(eC, phi)) + exp_op(eC, exp_op(eA, phi)))
    eAC = exp_op(lambda s: eA(s) + eC(s), phi)
    top_LHS = LHS[:, 15]
    top_eAC = eAC[:, 15]
    X_eAC = np.array([gmul(X, eAC[i])[15] for i in range(16)])
    X2_eAC = np.array([gmul(X2, eAC[i])[15] for i in range(16)])
    sol, _, _, _ = np.linalg.lstsq(np.column_stack([X_eAC, X2_eAC]), top_LHS - top_eAC, rcond=None)
    bch_res = np.linalg.norm(top_LHS - (top_eAC + sol[0] * X_eAC + sol[1] * X2_eAC))
    print(f"  BCH normal ordering: ||[(D^1)^2,(Dbar_N)^2]Phi||={comm_err:.2e}, "
          f"k1={sol[0].real:+.12f} (-1/6={-1/6:+.12f}), k2={sol[1].real:+.2e} (vol=0), res={bch_res:.2e}")
    assert comm_err < 1e-14 and abs(sol[0] + 1.0 / 6.0) < 1e-14 and abs(sol[1]) < 1e-14 and bch_res < 1e-14

    perms4 = list(permutations(range(4)))
    idx4 = {p: i for i, p in enumerate(perms4)}
    comp = lambda p, q: tuple(p[q[i]] for i in range(4))
    inv4 = lambda p: tuple(p.index(i) for i in range(4))

    def ncyc(p):
        seen, c = [False] * 4, 0
        for i in range(4):
            if not seen[i]:
                c += 1
                j = i
                while not seen[j]:
                    seen[j] = True
                    j = p[j]
        return c

    def wg4(N):
        G = np.array([[N ** ncyc(comp(inv4(pi), pj)) for pj in perms4] for pi in perms4], dtype=float)
        Wg = np.linalg.inv(G)
        id_i = idx4[(0, 1, 2, 3)]
        return {p: Wg[id_i, idx4[p]] for p in perms4}

    stab = [(0, 1, 2, 3), (1, 0, 2, 3), (0, 1, 3, 2), (1, 0, 3, 2)]
    for N in [4, 5, 6, 8]:
        Wg = wg4(N)
        sums = {2: 0.0, 1: 0.0, 0: 0.0}
        for tau in perms4:
            m = sum(1 for x in (0, 1) if tau[x] in (0, 1))
            sums[m] += sum(Wg[comp(inv4(s), tau)] for s in stab)
        pref = 4.0 / ((N - 1) * N ** 2 * (N + 2) * (N + 3))
        bhs = {2: pref * (N + 2), 1: pref * (-4.0), 0: pref * (2.0 / (N + 1))}
        max_rel = max(abs(sums[m] / bhs[m] - 1.0) for m in (2, 1, 0))
        assert max_rel < 1e-12
    print("  1105.6087 Eq. (4.8) Weingarten U(N) check (N=4,5,6,8): exact match (max rel err < 1e-12)")

    Wg6 = wg4(6)
    eps6 = np.zeros((6, 6, 6, 6, 6, 6), dtype=float)
    for p in permutations(range(6)):
        inv = sum(1 for i in range(6) for j in range(i + 1, 6) if p[i] > p[j])
        eps6[p] = -1.0 if (inv & 1) else 1.0

    iw_P1 = {s: 4 ** ncyc(s) for s in perms4}
    iw_P2 = {s: (4 ** (1 if s[0] == 1 else 2) if (s[2] == 2 and s[3] == 3) else 0) for s in perms4}
    iw_P3 = {s: (1 if ({s[0], s[2]} == {0, 2} and {s[1], s[3]} == {1, 3}) else 0) for s in perms4}
    pi0 = (2, 0, 1, 3)
    iw_P4 = {s: 4 ** ncyc(comp(pi0, s)) for s in perms4}

    def haar6(iw, w_, wb_):
        lbl = ['a', 'b', 'c', 'd']
        Cw = {t: np.einsum(f'ab,cd,{lbl[t[0]]+lbl[t[1]]},{lbl[t[2]]+lbl[t[3]]}->', w_, w_, wb_, wb_) for t in perms4}
        return sum(iw[s] * Wg6[comp(inv4(s), t)] * Cw[t] for s in perms4 if iw[s] for t in perms4)

    rows_I13, vals1, vals2 = [], [], []
    for _ in range(3):
        A = rng.normal(size=(6, 6)) + 1j * rng.normal(size=(6, 6))
        w_ = 0.5 * (A - A.T)
        wb_ = w_.conj()
        W4 = 0.5 * np.einsum('ijklmn,mn->ijkl', eps6, w_)
        Wb4 = 0.5 * np.einsum('ijklmn,mn->ijkl', eps6, wb_)
        i1 = (np.einsum('ijkl,ijkl->', W4, Wb4)) ** 2
        i3 = np.einsum('ijkl,klpq,pqmn,mnij->', W4, Wb4, W4, Wb4)
        rows_I13.append([i1, i3])
        p1, p2, p3, p4 = [haar6(iw, w_, wb_) for iw in (iw_P1, iw_P2, iw_P3, iw_P4)]
        vals1.append(16 * p1 + 64 * p2 + 64 * p3)
        vals2.append(p1 + (4.0 / 3.0) * p4)
    rows_I13 = np.array(rows_I13)
    c1 = np.linalg.lstsq(rows_I13, vals1, rcond=None)[0].real
    c2 = np.linalg.lstsq(rows_I13, vals2, rcond=None)[0].real
    err1 = np.linalg.norm(945 * c1 - np.array([23.0, 12.0]))
    err2 = np.linalg.norm(30240 * c2 - np.array([23.0, -58.0]))
    det12 = 23 * (-58) - 12 * 23
    print(f"  1105.6087 Eq. (4.16) 945*I^6_1 = [{945*c1[0]:.6f}, {945*c1[1]:.6f}] (exact [23, 12], err={err1:.2e})")
    print(f"  1105.6087 Eq. (4.17) 30240*I^6_2 = [{30240*c2[0]:.6f}, {30240*c2[1]:.6f}] (exact [23, -58], err={err2:.2e}, det={det12})")
    assert err1 < 1e-10 and err2 < 1e-10 and det12 == -1610
    print("  [PASS] Suite 2: 1105.6087 Berezinian and harmonic integrals verified.")


# ==============================================================================
# SUITE 3: COMPLETE O(lambda) DEFORMED DUALITY & SUSY AUDIT (arXiv:2304.10514)
# ==============================================================================
def suite_3_deformed_tdc_audit():
    print("\n=== SUITE 3: COMPLETE O(lambda) DEFORMED DUALITY & OFF-SHELL SUSY AUDIT (2304.10514) ===")
    rng = np.random.default_rng(2026)

    # 2-component Weyl spinor conventions, metric (+,-,-,-), eps^{0123} = +1
    eta = np.diag([1.0, -1.0, -1.0, -1.0])
    s0 = np.eye(2, dtype=complex)
    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    sig_up = np.array([s0, s1, s2, s3])     # (sigma^mu)_{a ad}
    sigb_up = np.array([s0, -s1, -s2, -s3]) # (sigb^mu)^{ad a}
    sig_dn = np.einsum('mn,nab->mab', eta, sig_up)
    sigb_dn = np.einsum('mn,nab->mab', eta, sigb_up)
    eps_up = np.array([[0, 1], [-1, 0]], dtype=complex)  # eps^{ab}
    eps_dn = np.array([[0, -1], [1, 0]], dtype=complex)  # eps_{ab}
    eps4 = np.zeros((4, 4, 4, 4))
    for perm in permutations(range(4)):
        inv = sum(1 for i in range(4) for j in range(i + 1, 4) if perm[i] > perm[j])
        eps4[perm] = -1.0 if (inv & 1) else 1.0

    sig_mn = np.zeros((4, 4, 2, 2), dtype=complex)
    sigb_mn = np.zeros((4, 4, 2, 2), dtype=complex)
    for m in range(4):
        for n in range(4):
            sig_mn[m, n] = 0.25 * (sig_up[m] @ sigb_up[n] - sig_up[n] @ sigb_up[m]) @ eps_dn
            sigb_mn[m, n] = eps_dn @ (0.25 * (sigb_up[m] @ sig_up[n] - sigb_up[n] @ sig_up[m]))

    def p_dn_mat(p): return np.einsum('m,mad->ad', p, sig_up)
    def p_up_mat(p): return np.einsum('m,mxy->xy', p, sigb_up)
    def raise1(v): return np.einsum('ab,b->a', eps_up, v)
    def raise2(T): return np.einsum('ac,bd,cd->ab', eps_up, eps_up, T)
    def raise3(T): return np.einsum('ax,by,cz,xyz->abc', eps_up, eps_up, eps_up, T)
    def raise4(T): return np.einsum('ax,by,cz,dw,xyzw->abcd', eps_up, eps_up, eps_up, eps_up, T)

    def build_weyl(p, h):
        R_mnrs = -0.5 * (
            np.einsum('m,r,ns->mnrs', p, p, h) - np.einsum('m,s,nr->mnrs', p, p, h)
            - np.einsum('n,r,ms->mnrs', p, p, h) + np.einsum('n,s,mr->mnrs', p, p, h)
        )
        R_sd = 0.25 * np.einsum('mnrs,mnab,rscd->abcd', R_mnrs, sig_mn, sig_mn)
        R_asd = 0.25 * np.einsum('mnrs,mnab,rscd->abcd', R_mnrs, sigb_mn, sigb_mn)
        C_sd = sum(R_sd.transpose(perm) for perm in permutations(range(4))) / 24.0
        C_asd = sum(R_asd.transpose(perm) for perm in permutations(range(4))) / 24.0
        R_nr = np.einsum('ms,mnrs->nr', eta, R_mnrs)
        G_nr = R_nr - 0.5 * eta * np.einsum('nr,nr->', eta, R_nr)
        return C_sd, C_asd, G_nr

    def build_psi_fs(p, psi_mu_a):
        psi_rs = 1j * (np.einsum('r,sa->rsa', p, psi_mu_a) - np.einsum('s,ra->rsa', p, psi_mu_a))
        raw = 0.5 * np.einsum('rsa,rsbc->abc', psi_rs, sig_mn)
        E_RS = 0.5 * np.einsum('mnrs,nxa,rsa->mx', eps4, sigb_dn, psi_rs)
        return sum(raw.transpose(perm) for perm in permutations(range(3))) / 6.0, E_RS

    def build_psib_fs(p, psib_mu_up):
        psib_dn = np.einsum('xy,my->mx', eps_dn, psib_mu_up)
        psib_rs_dn = 1j * (np.einsum('r,sx->rsx', p, psib_dn) - np.einsum('s,rx->rsx', p, psib_dn))
        raw = 0.5 * np.einsum('rsx,rsyz->xyz', psib_rs_dn, sigb_mn)
        psib_rs_up = 1j * (np.einsum('r,sx->rsx', p, psib_mu_up) - np.einsum('s,rx->rsx', p, psib_mu_up))
        E_RS_b = 0.5 * np.einsum('mnrs,nax,rsx->ma', eps4, sig_dn, psib_rs_up)
        return sum(raw.transpose(perm) for perm in permutations(range(3))) / 6.0, E_RS_b

    def build_F(p, A_mu):
        F_mn = 1j * (np.outer(p, A_mu) - np.outer(A_mu, p))
        Fp = 0.5 * np.einsum('mn,mnab->ab', F_mn, sig_mn)
        Fm = 0.5 * np.einsum('mn,mnxy->xy', F_mn, sigb_mn)
        F_up = np.einsum('mr,ns,rs->mn', eta, eta, F_mn)
        E_Max = 1j * np.einsum('m,mn->n', p, F_up)
        return Fp, Fm, E_Max

    def delta_psi_from_h(p, h, eps_a):
        om = 0.5j * (np.einsum('r,ms->mrs', p, h) - np.einsum('s,mr->mrs', p, h))
        S_rs = np.einsum('rsac,cb->rsab', sig_mn, eps_up)
        return 0.5 * np.einsum('mrs,rsab,b->ma', om, S_rs, eps_a)

    def delta_psib_from_Fm(Fm_dn, eps_a):
        dpsib_dn = np.einsum('xy,myb,b->mx', Fm_dn, sigb_dn, eps_a)
        return np.einsum('xy,my->mx', eps_up, dpsib_dn)

    def delta_h_from_psib(psib_up, eps_a):
        eps_up_a = raise1(eps_a)
        return np.einsum('a,mad,nd->mn', eps_up_a, sig_dn, psib_up) + np.einsum('a,nad,md->mn', eps_up_a, sig_dn, psib_up)

    def rand_sp(n, scale=0.35):
        A = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
        L = scale * 0.5 * (A - A.conj().T)
        B = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
        S = scale * 0.5 * (B + B.T)
        return expm(np.block([[L, S], [S.conj(), L.conj()]]))

    def rand_alg_sp(n):
        A = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
        L = 0.5 * (A - A.conj().T)
        B = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
        S = 0.5 * (B + B.T)
        return np.block([[L, S], [S.conj(), L.conj()]])

    # --------------------------------------------------------------------------
    # 3A: 2-spinor Dirac, Rarita-Schwinger, local-eps(x) Pauli bilinear, and
    #     spacetime-dependent symplectic identities (n_v = 10, 16, 28)
    # --------------------------------------------------------------------------
    p_vec = rng.normal(size=4)
    q_vec = rng.normal(size=4)  # nonzero momentum for local SUSY parameter eps(x)
    eps_a = rng.normal(size=2) + 1j * rng.normal(size=2)
    eps_up_a = raise1(eps_a)
    chib_t = rng.normal(size=2) + 1j * rng.normal(size=2)
    psi_t = rng.normal(size=(4, 2)) + 1j * rng.normal(size=(4, 2))

    # Dirac spinor identity: [d(eps sig chib)]^+_{ab} = -(i d.sig chib)_{(a} eps_{b)}
    V_chi_t = np.einsum('a,mad,d->m', eps_up_a, sig_dn, chib_t)
    dFp_t, _, _ = build_F(p_vec, V_chi_t)
    eom_t = np.einsum('m,mad,d->a', 1j * p_vec, sig_up, chib_t)
    dirac_id_err = np.max(np.abs(dFp_t + 0.5 * (np.outer(eom_t, eps_a) + np.outer(eps_a, eom_t))))

    # Rarita-Schwinger spinor identity: E_RS^{m ad} (Y^-_{ad bd} sigb_m^{bd b} eps_b) = -2i Y^{- ad bd} [d(eps psi)]^-_{ad bd}
    V_psi_t = np.einsum('a,ma->m', eps_up_a, psi_t)
    _, dFm_psi_t, _ = build_F(p_vec, V_psi_t)
    _, E_RS_t = build_psi_fs(p_vec, psi_t)
    Y_raw = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
    Ym_t = 0.5 * (Y_raw + Y_raw.T)
    Ym_t_up = raise2(Ym_t)
    lhs_rs = np.einsum('mx,xy,myb,b->', E_RS_t, Ym_t, sigb_dn, eps_a)
    rhs_rs = -2j * np.einsum('xy,xy->', Ym_t_up, dFm_psi_t)
    rs_id_err = abs(lhs_rs - rhs_rs) / abs(rhs_rs)

    # Local eps(x) cancellation against de Wit-Nicolai Pauli bilinears O^+, Ob^- (d_mu eps != 0)
    dFp_loc, _, _ = build_F(q_vec + p_vec, V_chi_t)
    loc_chi_part = dFp_loc + 0.5 * (np.outer(eom_t, eps_a) + np.outer(eps_a, eom_t))
    d_psi_la = np.outer(1j * q_vec, eps_a)
    O_plus_var = 0.5 * (np.einsum('la,lbd,d->ab', d_psi_la, sig_up, chib_t)
                        + np.einsum('lb,lad,d->ab', d_psi_la, sig_up, chib_t))
    loc_eps_chi_err = np.linalg.norm(loc_chi_part + O_plus_var) / np.linalg.norm(O_plus_var)

    _, dFm_loc, _ = build_F(q_vec + p_vec, V_psi_t)
    loc_psi_part = dFm_loc - dFm_psi_t
    d_psi_up = np.outer(1j * q_vec, eps_up_a)
    Ob_minus_var = 0.5 * (np.einsum('ma,na,mnxy->xy', d_psi_up, psi_t, sigb_mn)
                          - np.einsum('na,ma,mnxy->xy', d_psi_up, psi_t, sigb_mn))
    loc_eps_psi_err = np.linalg.norm(loc_psi_part - Ob_minus_var) / np.linalg.norm(Ob_minus_var)

    # Exact 2-spinor scalar Noether identities (spacetime-dependent V(x) matching Hillmann 0911.5225 Eq. 3.6):
    # (1) Dirac Noether: (F^+ eps)^a (sig^m sigb^n)_a^b psi_{m b} Pb_n = 2 F^{+ab}[Pb wedge (eps psi)]^+_{ab} + F^{+ab} dO^+|_{dchib = Pb eps}
    # (2) RS Noether:    (F^- sigb_m eps)_x (sigb^n sig^m)^x_d chib^d P_n = -2 F^{-xy}[P wedge (eps sig chib)]^-_{xy} = -2 F^{-xy} (P.sigb eps)_{(x} chib_{y)}
    P_vec = rng.normal(size=4) + 1j * rng.normal(size=4)
    Yp_raw = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
    Yp_t = 0.5 * (Yp_raw + Yp_raw.T)
    Yp_t_up = raise2(Yp_t)
    PJ_p_noeth = 0.5 * np.einsum('mn,mnab->ab', np.outer(P_vec, V_psi_t) - np.outer(V_psi_t, P_vec), sig_mn)
    dchib_P = np.einsum('n,ndc,c->d', P_vec, sigb_up, eps_a)
    dOp_P = 0.5 * (np.einsum('ma,mbd,d->ab', psi_t, sig_up, dchib_P) + np.einsum('mb,mad,d->ab', psi_t, sig_up, dchib_P))
    noeth_dirac_lhs = np.einsum('a,mad,ndb,mb,n->', np.einsum('ab,b->a', Yp_t_up, eps_a), sig_up, sigb_up, psi_t, P_vec)
    noeth_dirac_rhs = 2.0 * np.einsum('ab,ab->', Yp_t_up, PJ_p_noeth) + np.einsum('ab,ab->', Yp_t_up, dOp_P)
    noeth_dirac_err = abs(noeth_dirac_lhs - noeth_dirac_rhs) / abs(noeth_dirac_lhs)

    PJ_m_noeth = 0.5 * np.einsum('mn,mnxy->xy', np.outer(P_vec, V_chi_t) - np.outer(V_chi_t, P_vec), sigb_mn)
    dpsib_noeth = np.einsum('xu,uy,myb,b->mx', eps_up, Ym_t, sigb_dn, eps_a)
    noeth_rs_lhs = np.einsum('mx,xz,n,nza,mad,d->', dpsib_noeth, eps_dn, P_vec, sigb_up, sig_up, chib_t)
    noeth_rs_rhs = -2.0 * np.einsum('xy,xy->', Ym_t_up, PJ_m_noeth)
    noeth_rs_err = abs(noeth_rs_lhs - noeth_rs_rhs) / abs(noeth_rs_lhs)

    print(f"  [3A] 2-spinor identities: Dirac={dirac_id_err:.2e}, RS={rs_id_err:.2e}, "
          f"Noether(Dirac={noeth_dirac_err:.2e}, RS={noeth_rs_err:.2e}) | "
          f"local eps(x) Pauli: O^+={loc_eps_chi_err:.2e}, Ob^-={loc_eps_psi_err:.2e}")
    assert max(dirac_id_err, rs_id_err, noeth_dirac_err, noeth_rs_err, loc_eps_chi_err, loc_eps_psi_err) < 1e-14

    # --------------------------------------------------------------------------
    # 3B, 3D, 3E: Run across N=5 (n_v=10), N=6 (n_v=16), N=8 (n_v=28)
    # --------------------------------------------------------------------------
    def F_arr_from_A(p_v, A_arr):
        Fmn = 1j * (np.einsum('m,In->Imn', p_v, A_arr) - np.einsum('n,Im->Imn', p_v, A_arr))
        return (0.5 * np.einsum('Imn,mnab->Iab', Fmn, sig_mn),
                0.5 * np.einsum('Imn,mnxy->Ixy', Fmn, sigb_mn))

    def rand_null():
        lam = rng.normal(size=2) + 1j * rng.normal(size=2)
        lt = rng.normal(size=2) + 1j * rng.normal(size=2)
        P_m = np.outer(lam, lt)
        pk = np.array([0.5 * np.einsum('xa,ax->', sigb_dn[m], P_m) for m in range(4)])
        return pk, lam, lt

    def onshell_pol(lam, lt):
        q = rng.normal(size=2) + 1j * rng.normal(size=2)
        em = np.array([0.5 * np.einsum('xa,ax->', sigb_dn[m], np.outer(lam, q)) for m in range(4)])
        ep = np.array([0.5 * np.einsum('xa,ax->', sigb_dn[m], np.outer(q, lt)) for m in range(4)])
        return em, ep

    # Precompute non-tautological Freedman-Tonni kinematics for Suite 3D (shared across n_v=10,16,28)
    # (1) Partition (1268)_I on Fcal^{+def}_3 (legs 1,2,4 on-shell, leg 3 off-shell p3^2 != 0): ALL 3 TERMS NONZERO!
    p1_a, l1_a, lt1_a = rand_null(); p2_a, l2_a, lt2_a = rand_null(); p4_a, l4_a, lt4_a = rand_null()
    p3_a = -(p1_a + p2_a + p4_a)
    _, ep1_a = onshell_pol(l1_a, lt1_a); _, ep2_a = onshell_pol(l2_a, lt2_a); em4_a, _ = onshell_pol(l4_a, lt4_a)
    psib1_a = np.outer(ep1_a, raise1(lt1_a)); psib1_a_asd, E_RSb1_a = build_psib_fs(p1_a, psib1_a)
    _, Fm2_a, E_Max2_a = build_F(p2_a, ep2_a); Fm2_a_up = raise2(Fm2_a); Fm2_a_mix = np.einsum('yu,uz->yz', eps_up, Fm2_a)
    h4_a = np.outer(em4_a, em4_a); R4_a, _, G4_a = build_weyl(p4_a, h4_a)
    assert max(np.linalg.norm(E_RSb1_a), np.linalg.norm(E_Max2_a), np.linalg.norm(G4_a)) < 1e-12
    assert abs(p3_a @ eta @ p3_a) > 1e-3
    d3_a_up = 1j * p_up_mat(p3_a)
    _, dRb1_a, _ = build_weyl(p1_a, delta_h_from_psib(psib1_a, eps_a))
    dpsi4_a_sd, _ = build_psi_fs(p4_a, delta_psi_from_h(p4_a, h4_a, eps_a))
    p2p4_a = np.einsum('m,mn,n->', 1j * p2_a, eta, 1j * p4_a)
    Y1_1268 = np.einsum('wxyz,wx,yc,zd,abcd->ab', dRb1_a, Fm2_a_up, d3_a_up, d3_a_up, R4_a)
    Y1_1268 = 0.5 * (Y1_1268 + Y1_1268.T)
    Y4b_1268 = 2.0 * p2p4_a * np.einsum('wxy,wx,yc,abc->ab', psib1_a_asd, Fm2_a_up, d3_a_up, dpsi4_a_sd)
    Y4b_1268 = 0.5 * (Y4b_1268 + Y4b_1268.T)
    W3_1268_chi = np.einsum('wxy,yz,wa,xb,zd,abcd->c', psib1_a_asd, Fm2_a_mix, d3_a_up, d3_a_up, d3_a_up, R4_a)
    K_zc_1268 = np.einsum('wxy,yz,wa,xb,d,abcd->zc', psib1_a_asd, Fm2_a_mix, d3_a_up, d3_a_up, eps_up_a, R4_a)
    Jbar3_1268 = np.einsum('zc,mzc->m', K_zc_1268, sigb_dn)

    # (2) Partition (0368) on Fcal^{+def}_3 (legs 1,2,4 on-shell, leg 3 off-shell): deformed Dirac EOM cancels dY_3
    h1_a = np.outer(ep1_a, ep1_a); _, Rb1_a, G1_a = build_weyl(p1_a, h1_a)
    chib2_a = raise1(lt2_a)
    assert np.linalg.norm(G1_a) < 1e-12 and np.linalg.norm(p_dn_mat(p2_a) @ chib2_a) < 1e-12
    _, dFm2_0368, _ = build_F(p2_a, np.einsum('a,max,x->m', eps_up_a, sig_dn, chib2_a))
    Y1_0368_t = np.einsum('wxyz,wx,yc,zd,abcd->ab', Rb1_a, raise2(dFm2_0368), d3_a_up, d3_a_up, R4_a)
    Y1_0368_t = 0.5 * (Y1_0368_t + Y1_0368_t.T)
    K3_0368_da = np.einsum('wxyz,wa,z,xb,yc,bcd->da', Rb1_a, 1j * p_up_mat(p2_a), chib2_a, d3_a_up, d3_a_up, dpsi4_a_sd)
    Y3_0368_t = np.einsum('da,ac->dc', K3_0368_da, eps_dn); Y3_0368_t = 0.5 * (Y3_0368_t + Y3_0368_t.T)
    W2_0368_chi = np.einsum('wxyz,w,xb,yc,zd,abcd->a', Rb1_a, chib2_a, d3_a_up, d3_a_up, d3_a_up, R4_a)

    # (3) Partition (0278) on Fcalb^{-def}_2 (legs 1,3,4 on-shell, leg 2 off-shell): deformed RS EOM cancels dYb_2
    p1_b, l1_b, lt1_b = rand_null(); p3_b, l3_b, lt3_b = rand_null(); p4_b, l4_b, lt4_b = rand_null()
    p2_b = -(p1_b + p3_b + p4_b)
    _, ep1_b = onshell_pol(l1_b, lt1_b); em3_b, _ = onshell_pol(l3_b, lt3_b); em4_b, _ = onshell_pol(l4_b, lt4_b)
    h1_b = np.outer(ep1_b, ep1_b); _, Rb1_b, G1_b = build_weyl(p1_b, h1_b)
    h4_b = np.outer(em4_b, em4_b); R4_b, _, G4_b = build_weyl(p4_b, h4_b)
    psi3_b = np.outer(em3_b, l3_b); psi3_b_sd, E_RS3_b = build_psi_fs(p3_b, psi3_b)
    psi3_b_up = raise3(psi3_b_sd); psi3_b_mix = np.einsum('ax,by,xyc->abc', eps_up, eps_up, psi3_b_sd)
    assert max(np.linalg.norm(G1_b), np.linalg.norm(G4_b), np.linalg.norm(E_RS3_b)) < 1e-12
    assert abs(p2_b @ eta @ p2_b) > 1e-3
    d2_b_up, d3_b_up, d3_b_dn = 1j * p_up_mat(p2_b), 1j * p_up_mat(p3_b), 1j * p_dn_mat(p3_b)
    dFp3_b, _, _ = build_F(p3_b, np.einsum('a,ma->m', eps_up_a, psi3_b))
    dpsi4_b_sd, _ = build_psi_fs(p4_b, delta_psi_from_h(p4_b, h4_b, eps_a))
    Yb3_0278 = np.einsum('wxyz,yc,zd,ab,abcd->wx', Rb1_b, d3_b_up, d3_b_up, raise2(dFp3_b), R4_b)
    Yb3_0278 = 0.5 * (Yb3_0278 + Yb3_0278.T)
    Yb4_0278 = np.einsum('wxyz,yc,zd,abc,abd->wx', Rb1_b, d2_b_up, d2_b_up, psi3_b_mix, dpsi4_b_sd)
    Yb4_0278 = 0.5 * (Yb4_0278 + Yb4_0278.T)
    W2_RS_0278 = np.zeros((4, 2), dtype=complex)
    for m_i in range(4):
        for u_i in range(2):
            e_mu = np.zeros((4, 2), dtype=complex); e_mu[m_i, u_i] = 1.0
            W2_RS_0278[m_i, u_i] = np.einsum('wxyz,wxy,zd,abc,abcd->', Rb1_b, raise3(build_psib_fs(p2_b, e_mu)[0]), d3_b_up, psi3_b_up, R4_b)
    E_RS_target_0278 = W2_RS_0278 @ np.linalg.inv(eps_dn)
    M_RS_op = np.zeros((8, 8), dtype=complex)
    for m_i in range(4):
        for a_i in range(2):
            e_ma = np.zeros((4, 2), dtype=complex); e_ma[m_i, a_i] = 1.0
            M_RS_op[:, 2 * m_i + a_i] = build_psi_fs(p2_b, e_ma)[1].reshape(-1)
    psi2_def_0278 = np.linalg.lstsq(M_RS_op, E_RS_target_0278.reshape(-1), rcond=None)[0].reshape(4, 2)
    assert np.linalg.norm(build_psi_fs(p2_b, psi2_def_0278)[1] - E_RS_target_0278) / np.linalg.norm(E_RS_target_0278) < 1e-13

    # (4) Partition (1268)_I on Fcalb^{-def}_2 (legs 1,3,4 on-shell, leg 2 off-shell): local vector deform J2 cancels dYb_2
    psib1_b = np.outer(ep1_b, raise1(lt1_b)); psib1_b_asd, E_RSb1_b = build_psib_fs(p1_b, psib1_b)
    Fp3_b, _, E_Max3_b = build_F(p3_b, em3_b); Fp3_b_up = raise2(Fp3_b)
    assert max(np.linalg.norm(E_RSb1_b), np.linalg.norm(E_Max3_b)) < 1e-12
    _, dRb1_b, _ = build_weyl(p1_b, delta_h_from_psib(psib1_b, eps_a))
    p2p4_b = np.einsum('m,mn,n->', 1j * p2_b, eta, 1j * p4_b)
    Yb1_1268 = np.einsum('wxyz,yc,zd,ab,abcd->wx', dRb1_b, d3_b_up, d3_b_up, Fp3_b_up, R4_b); Yb1_1268 = 0.5 * (Yb1_1268 + Yb1_1268.T)
    K_w3_b = np.einsum('wxy,wa,xb,zd,ce,e,abcd->yz', psib1_b_asd, d3_b_up, d3_b_up, d3_b_up, Fp3_b_up, eps_a, R4_b)
    Yb3_1268 = np.einsum('yz,zx->yx', K_w3_b, eps_dn); Yb3_1268 = 0.5 * (Yb3_1268 + Yb3_1268.T)
    Yb4b_1268 = 2.0 * p2p4_b * np.einsum('wxy,yc,ab,abc->wx', psib1_b_asd, d3_b_up, Fp3_b_up, dpsi4_b_sd); Yb4b_1268 = 0.5 * (Yb4b_1268 + Yb4b_1268.T)
    d3_b_e_upw = np.einsum('wu,eu->ew', eps_up, d3_b_dn)
    K2_cx_b = -np.einsum('e,ew,wxz,zd,ab,abcd->cx', eps_up_a, d3_b_e_upw, psib1_b_asd, d3_b_up, Fp3_b_up, R4_b)
    M_sc_wx_b = np.einsum('wxz,zd,ab,c,abcd->wx', psib1_b_asd, d3_b_up, Fp3_b_up, eps_up_a, R4_b); M_sc_wx_b = 0.5 * (M_sc_wx_b + M_sc_wx_b.T)
    J2_1268 = (-np.einsum('cx,mxc->m', K2_cx_b, sigb_dn)
               + np.einsum('ax,mxa->m', np.einsum('ac,wc,wx->ax', eps_dn, d2_b_up, M_sc_wx_b), sigb_dn))

    for label, n in [("N=5 (n_v=10)", 10), ("N=6 (n_v=16)", 16), ("N=8 (n_v=28)", 28)]:
        V = rand_sp(n, scale=0.35)
        u, v = V[:n, :n], V[:n, n:]
        ub, vb = u.conj(), v.conj()
        N_mat = np.linalg.inv(ub + vb) @ (ub - vb)
        Nb_mat = N_mat.conj()
        M_cal = (u + v) @ np.linalg.inv(ub + vb)
        Mb_cal = M_cal.conj()
        CF = np.linalg.inv(ub + vb).T
        CFb = CF.conj()

        # Symplectic, spacetime-dependent scalar, and all-orders master doublet identities
        MC = rand_alg_sp(n)
        Q_c, P_c = MC[:n, :n], MC[:n, n:]
        dV = MC @ V
        du, dv = dV[:n, :n], dV[:n, n:]
        dub, dvb = du.conj(), dv.conj()
        dN_mat = -np.linalg.inv(ub + vb) @ (dub + dvb) @ N_mat + np.linalg.inv(ub + vb) @ (dub - dvb)
        dNb = -np.linalg.inv(u + v) @ (du + dv) @ Nb_mat + np.linalg.inv(u + v) @ (du - dv)
        dCF = -(np.linalg.inv(ub + vb) @ (dub + dvb) @ np.linalg.inv(ub + vb)).T

        # All-orders master identity: delta^cl Fcal^+ = delta^doub Fcal^+ - M * (delta^doub T^+ - delta^cl O^+)
        Fp_m = rng.normal(size=n) + 1j * rng.normal(size=n)
        Op_m = rng.normal(size=n) + 1j * rng.normal(size=n)
        Gp_m = N_mat @ Fp_m + 2.0 * np.linalg.inv(ub + vb) @ Op_m
        F12_m = np.concatenate([0.5 * (Gp_m + Fp_m), 0.5 * (Gp_m - Fp_m)])
        dFp_m = rng.normal(size=n) + 1j * rng.normal(size=n)
        dGp_doub_m = rng.normal(size=n) + 1j * rng.normal(size=n)
        dOp_m = rng.normal(size=n) + 1j * rng.normal(size=n)
        dGp_cl_m = 2.0 * np.linalg.inv(ub + vb) @ (
            dOp_m - 0.5 * (dub + dvb) @ Gp_m + 0.5 * (dub - dvb) @ Fp_m + 0.5 * (ub - vb) @ dFp_m
        )
        dFT_cl_m = dV @ F12_m + V @ np.concatenate([0.5 * (dGp_cl_m + dFp_m), 0.5 * (dGp_cl_m - dFp_m)])
        dFT_doub_m = dV @ F12_m + V @ np.concatenate([0.5 * (dGp_doub_m + dFp_m), 0.5 * (dGp_doub_m - dFp_m)])
        master_id_err = np.linalg.norm(dFT_cl_m[:n] - (dFT_doub_m[:n] - M_cal @ (dFT_doub_m[n:] - dOp_m))) / np.linalg.norm(dFT_cl_m[:n])

        # Spacetime-dependent V(x) check: delta S_vec|_{chib} = -int Fcal^+ [D Jbar]^+ - int Fcalb^- [P^T wedge Jbar]^- (ZERO M, Mbar!)
        p1_s, q_s = rng.normal(size=4), rng.normal(size=4); p2_s = -(p1_s + q_s)
        A1_s = rng.normal(size=(n, 4)) + 1j * rng.normal(size=(n, 4))
        Jb_s = rng.normal(size=(n, 4)) + 1j * rng.normal(size=(n, 4))
        Fp1_s, Fm1_s = F_arr_from_A(p1_s, A1_s)
        Fp1_s_up = np.einsum('ac,bd,Icd->Iab', eps_up, eps_up, Fp1_s)
        Fm1_s_up = np.einsum('ac,bd,Icd->Iab', eps_up, eps_up, Fm1_s)
        dFp_s0, dFm_s0 = F_arr_from_A(p2_s, np.einsum('IA,Am->Im', (u + v).T, Jb_s))
        dFp_s1, dFm_s1 = F_arr_from_A(p2_s + q_s, np.einsum('IA,Am->Im', (du + dv).T, Jb_s))
        dSvec_Vdep = -0.5 * (np.einsum('Iab,IJ,Jab->', Fp1_s_up, dN_mat, dFp_s0) + np.einsum('Ixy,IJ,Jxy->', Fm1_s_up, dNb, dFm_s0)
                             + np.einsum('Iab,IJ,Jab->', Fp1_s_up, N_mat, dFp_s1) + np.einsum('Ixy,IJ,Jxy->', Fm1_s_up, Nb_mat, dFm_s1))
        DJ0_sp, _ = F_arr_from_A(p2_s, Jb_s)
        DJ1_smn = 1j * (np.einsum('m,AB,Bn->Amn', q_s, Q_c.T, Jb_s) - np.einsum('n,AB,Bm->Amn', q_s, Q_c.T, Jb_s))
        DJ1_sp = 0.5 * np.einsum('Amn,mnab->Aab', DJ1_smn, sig_mn)
        PJ_smn = 1j * (np.einsum('m,AB,Bn->Amn', q_s, P_c.T, Jb_s) - np.einsum('n,AB,Bm->Amn', q_s, P_c.T, Jb_s))
        PJ_sm = 0.5 * np.einsum('Amn,mnxy->Axy', PJ_smn, sigb_mn)
        dSvec_exp = -(np.einsum('AI,Iab,Aab->', CF, Fp1_s_up, DJ1_sp)
                      + np.einsum('AI,Iab,Aab->', dCF, Fp1_s_up, DJ0_sp)
                      + np.einsum('AI,Ixy,Axy->', CFb, Fm1_s_up, PJ_sm))
        vdep_svec_err = abs(dSvec_Vdep - dSvec_exp) / abs(dSvec_Vdep)

        # Non-tautological nonlinear Pauli shift check: differentiate L_tot(F^+, O^+) = -1/4 F^+ G^{+cl} - 1/2 Fcal^{+cl} O^+ - 1/2 lam Y Fcal^{+cl}
        # directly w.r.t. O^+ (exact central difference for quadratic polynomial) and verify dL_tot/dO^+ == -Fcal^{+def}
        Y_pauli = rng.normal(size=n) + 1j * rng.normal(size=n)
        lam_p = 1e-3
        def L_tot_pauli(Op_):
            Gp_loc = N_mat @ Fp_m + 2.0 * np.linalg.inv(ub + vb) @ Op_
            Fcp_loc = CF @ Fp_m + M_cal @ Op_
            return -0.25 * (Fp_m @ Gp_loc) - 0.5 * (Fcp_loc @ Op_) - 0.5 * lam_p * (Y_pauli @ Fcp_loc)
        dL_dOp_num = np.array([0.5 * (L_tot_pauli(Op_m + np.eye(n)[k]) - L_tot_pauli(Op_m - np.eye(n)[k])) for k in range(n)])
        Fc_def_pauli = (CF @ Fp_m + M_cal @ Op_m) + 0.5 * lam_p * (M_cal @ Y_pauli)
        pauli_shift_err = np.linalg.norm(dL_dOp_num + Fc_def_pauli) / np.linalg.norm(Fc_def_pauli)

        alg_max = max(
            np.linalg.norm(M_cal - M_cal.T),
            np.linalg.norm(M_cal @ Mb_cal - np.eye(n)),
            np.linalg.norm((M_cal @ ub - v) - CF),
            np.linalg.norm((u + v) @ (N_mat + Nb_mat) - 2.0 * CF),
            np.linalg.norm(CF @ (u + v).T - M_cal),
            np.linalg.norm(CF @ (ub + vb).T - np.eye(n)),
            np.linalg.norm(CFb @ (u + v).T - np.eye(n)),
            np.linalg.norm(CFb @ (ub + vb).T - Mb_cal),
            np.linalg.norm(CF @ (du + dv).T - (M_cal @ Q_c.T + P_c.T)),
            np.linalg.norm(CF @ (dub + dvb).T - (Q_c.conj().T + M_cal @ P_c.conj().T)),
            np.linalg.norm(dNb + 2.0 * CFb.T @ P_c @ CFb),
            master_id_err,
            vdep_svec_err,
            pauli_shift_err,
        )

        # --- [3B] NON-TAUTOLOGICAL O(lambda) M- AND Mbar-CANCELLATION + NEGATIVE CONTROLS ---
        p = rng.normal(size=4)
        A_mp = rng.normal(size=(n, 4)) + 1j * rng.normal(size=(n, 4))
        chib_p = rng.normal(size=(n, 2)) + 1j * rng.normal(size=(n, 2))
        psi_p = rng.normal(size=(n, 4, 2)) + 1j * rng.normal(size=(n, 4, 2))
        Fp_mp, Fm_mp = F_arr_from_A(-p, A_mp)
        Fp_mp_up = np.einsum('ac,bd,Icd->Iab', eps_up, eps_up, Fp_mp)
        Fm_mp_up = np.einsum('ac,bd,Icd->Iab', eps_up, eps_up, Fm_mp)
        Fc_p_mp = np.einsum('AI,Iab->Aab', CF, Fp_mp)
        Fc_m_mp = np.einsum('AI,Ixy->Axy', CFb, Fm_mp)
        Fc_p_mp_up = np.einsum('ac,bd,Acd->Aab', eps_up, eps_up, Fc_p_mp)

        # Classical delta A_mu^I -> calibrate c_D (= +i) and c_RS (= +i/2) directly from delta^cl(S_vec + S_Dirac + S_RS) = 0
        dA_chi = np.einsum('IA,Am->Im', (u + v).T, np.einsum('a,mad,Ad->Am', eps_up_a, sig_dn, chib_p))
        dA_psi = np.einsum('IA,Am->Im', (ub + vb).T, np.einsum('a,Ama->Am', eps_up_a, psi_p))
        dFp_chi, dFm_chi = F_arr_from_A(p, dA_chi)
        dFp_psi, dFm_psi = F_arr_from_A(p, dA_psi)

        dS_vec_chi = -0.5 * (np.einsum('Iab,IJ,Jab->', Fp_mp_up, N_mat, dFp_chi)
                             + np.einsum('Ixy,IJ,Jxy->', Fm_mp_up, Nb_mat, dFm_chi))
        dS_vec_psi = -0.5 * (np.einsum('Iab,IJ,Jab->', Fp_mp_up, N_mat, dFp_psi)
                             + np.einsum('Ixy,IJ,Jxy->', Fm_mp_up, Nb_mat, dFm_psi))

        p_sig = np.einsum('m,mad->ad', p, sig_up)
        E_Dirac_p = -np.einsum('ad,Ad->Aa', p_sig, chib_p)
        c_D = -dS_vec_chi / np.einsum('Aa,Aab,b->', E_Dirac_p, Fc_p_mp_up, eps_a)

        psi_rs_p = 1j * (np.einsum('r,Asa->Arsa', p, psi_p) - np.einsum('s,Ara->Arsa', p, psi_p))
        E_RS_p = 0.5 * np.einsum('mnrs,nxa,Arsa->Amx', eps4, sigb_dn, psi_rs_p)
        c_RS = -dS_vec_psi / np.einsum('Amx,Axy,myb,b->', E_RS_p, Fc_m_mp, sigb_dn, eps_a)
        assert abs(c_D - 1j) < 1e-12 and abs(c_RS - 0.5j) < 1e-12

        # Multi-term S^CT = -1/2 Fcal^+ X Fcalb^- + 1/2 Fcal^+ Z Fcal^+ + Fcal^+ J_f + Fcalb^- Jb_f
        X_raw = rng.normal(size=(n, n, 2, 2, 2, 2)) + 1j * rng.normal(size=(n, n, 2, 2, 2, 2))
        X_op = 0.25 * (X_raw + X_raw.transpose(0, 1, 3, 2, 4, 5)
                       + X_raw.transpose(0, 1, 2, 3, 5, 4) + X_raw.transpose(0, 1, 3, 2, 5, 4))
        Z_raw = rng.normal(size=(n, n, 2, 2, 2, 2)) + 1j * rng.normal(size=(n, n, 2, 2, 2, 2))
        Z_op = 0.125 * (Z_raw + Z_raw.transpose(1, 0, 4, 5, 2, 3)
                        + Z_raw.transpose(0, 1, 3, 2, 4, 5) + Z_raw.transpose(1, 0, 5, 4, 2, 3)
                        + Z_raw.transpose(0, 1, 2, 3, 5, 4) + Z_raw.transpose(1, 0, 4, 5, 3, 2)
                        + Z_raw.transpose(0, 1, 3, 2, 5, 4) + Z_raw.transpose(1, 0, 5, 4, 3, 2))
        Jf_r = rng.normal(size=(n, 2, 2)) + 1j * rng.normal(size=(n, 2, 2))
        Jf = 0.5 * (Jf_r + Jf_r.transpose(0, 2, 1))
        Jbf_r = rng.normal(size=(n, 2, 2)) + 1j * rng.normal(size=(n, 2, 2))
        Jbf = 0.5 * (Jbf_r + Jbf_r.transpose(0, 2, 1))

        def eval_S_CT(Fp_v, Fm_v):
            Fcp_v_up = np.einsum('ac,bd,AI,Icd->Aab', eps_up, eps_up, CF, Fp_v)
            Fcm_v_up = np.einsum('ac,bd,AI,Icd->Aab', eps_up, eps_up, CFb, Fm_v)
            return (-0.5 * np.einsum('Aab,ABabxy,Bxy->', Fcp_v_up, X_op, Fc_m_mp)
                    - 0.5 * np.einsum('Aab,ABabxy,Bxy->', Fc_p_mp_up, X_op, np.einsum('AI,Ixy->Axy', CFb, Fm_v))
                    + np.einsum('Aab,ABabcd,Bcd->', Fcp_v_up, Z_op, Fc_p_mp)
                    + np.einsum('Aab,Aab->', Fcp_v_up, Jf)
                    + np.einsum('Axy,Axy->', Fcm_v_up, Jbf))

        # Direct variation of S^CT via actual delta A_mu^I (NO M inserted!)
        dS_CT_Fp_chi = eval_S_CT(dFp_chi, np.zeros_like(dFm_chi))
        dS_CT_Fm_psi = eval_S_CT(np.zeros_like(dFp_psi), dFm_psi)

        # Direct functional derivatives dS^CT/dF^{+ I ab} and dS^CT/dF^{- I xy} -> Delta G^+/- -> hat Fcal^+/- (NO M inserted!)
        dS_dFp_I = np.zeros((n, 2, 2), dtype=complex)
        dS_dFm_I = np.zeros((n, 2, 2), dtype=complex)
        for I in range(n):
            for a in range(2):
                for b in range(2):
                    e_ab = np.zeros((n, 2, 2), dtype=complex)
                    e_ab[I, a, b] = 1.0
                    e_low = np.einsum('ca,db,Iab->Icd', eps_dn, eps_dn, e_ab)
                    dS_dFp_I[I, a, b] = eval_S_CT(e_low, np.zeros_like(e_low))
                    dS_dFm_I[I, a, b] = eval_S_CT(np.zeros_like(e_low), e_low)
        dS_dFp_I = 0.5 * (dS_dFp_I + dS_dFp_I.transpose(0, 2, 1))
        dS_dFm_I = 0.5 * (dS_dFm_I + dS_dFm_I.transpose(0, 2, 1))

        Delta_Gp = -2.0 * dS_dFp_I
        Delta_Gm = -2.0 * dS_dFm_I
        hat_Fc_p = 0.5 * np.einsum('AI,Iab->Aab', u + v, Delta_Gp)
        hat_Fc_m = 0.5 * np.einsum('AI,Ixy->Axy', ub + vb, Delta_Gm)
        hat_Fc_p_up = np.einsum('ac,bd,Acd->Aab', eps_up, eps_up, hat_Fc_p)

        hat_dS_Dirac = c_D * np.einsum('Aa,Aab,b->', E_Dirac_p, hat_Fc_p_up, eps_a)
        hat_dS_RS = c_RS * np.einsum('Amx,Axy,myb,b->', E_RS_p, hat_Fc_m, sigb_dn, eps_a)
        err_Dirac = abs(hat_dS_Dirac + dS_CT_Fp_chi) / abs(hat_dS_Dirac)
        err_RS = abs(hat_dS_RS + dS_CT_Fm_psi) / abs(hat_dS_RS)

        # Negative controls: replace M -> M_rand in hat_delta chi and Mbar -> Mbar_rand in hat_delta psibar!
        Y_vec = -np.einsum('AI,Iab->Aab', ub + vb, dS_dFp_I)
        Yb_vec = -np.einsum('AI,Ixy->Axy', u + v, dS_dFm_I)
        Mr_raw = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
        M_rand = 0.5 * (Mr_raw + Mr_raw.T)
        hat_Fc_p_fake_up = np.einsum('ac,bd,AB,Bcd->Aab', eps_up, eps_up, M_rand, Y_vec)
        neg_Dirac = abs(c_D * np.einsum('Aa,Aab,b->', E_Dirac_p, hat_Fc_p_fake_up, eps_a) + dS_CT_Fp_chi) / abs(dS_CT_Fp_chi)
        hat_Fc_m_fake = np.einsum('AB,Bxy->Axy', M_rand.conj(), Yb_vec)
        neg_RS = abs(c_RS * np.einsum('Amx,Axy,myb,b->', E_RS_p, hat_Fc_m_fake, sigb_dn, eps_a) + dS_CT_Fm_psi) / abs(dS_CT_Fm_psi)

        # --- [3D] NON-TAUTOLOGICAL 3-WAY COMMUTATOR [delta_G^def, delta_S^def]|_{EOM^def} = 0 ---
        # Computed directly on Freedman-Tonni partitions (1268)_I, (0368), (0278) across all n_v channels,
        # without inserting M by hand: Term(iii) = 1/2 (u+v) delta(Delta G^+), Term(i) from actual solved
        # deformed Dirac/RS EOM, Term(ii) from actual curled local vector deformation tilde_delta A_mu!
        g_ch = rng.normal(size=n) + 1j * rng.normal(size=n)  # generic H-covariant channel vector

        # 3D.1: Partition (1268)_I on Fcal^{+def}_3 (ALL THREE TERMS NONZERO!)
        #   Term (i): deformed Dirac EOM (i p3.sig) chib_def = g_ch * W3_1268_chi -> delta^cl A_3 -> CF @ dF^+
        chib_def_1268 = np.einsum('A,d->Ad', g_ch, np.linalg.solve(1j * p_dn_mat(p3_a), W3_1268_chi))
        dA_dir_1268 = np.einsum('IA,Am->Im', (u + v).T, np.einsum('a,mad,Ad->Am', eps_up_a, sig_dn, chib_def_1268))
        dFp_dir_1268, _ = F_arr_from_A(p3_a, dA_dir_1268)
        t1_1268_p = np.einsum('AI,Iab->Aab', CF, dFp_dir_1268)
        #   Term (ii): actual local vector deformation tilde_delta A_3 = +(u+v)^T (g_ch * Jbar3_1268) -> CF @ dF^+
        tdA_vec_1268 = np.einsum('IA,Am->Im', (u + v).T, np.outer(g_ch, Jbar3_1268))
        tdFp_vec_1268, _ = F_arr_from_A(p3_a, tdA_vec_1268)
        t2_1268_p = np.einsum('AI,Iab->Aab', CF, tdFp_vec_1268)
        #   Term (iii): direct 1/2 (u+v) * (2 CF^T delta Y_3) from L^{(0268)} + L^{(1267)_b} (NO M inserted!)
        dDeltaGp_1268 = 2.0 * np.einsum('AI,A,ab->Iab', CF, g_ch, Y1_1268 + Y4b_1268)
        t3_1268_p = 0.5 * np.einsum('AI,Iab->Aab', u + v, dDeltaGp_1268)
        comm_1268_p = np.linalg.norm(t1_1268_p + t2_1268_p + t3_1268_p) / np.linalg.norm(t3_1268_p)
        comm_1268_p_noeom = np.linalg.norm(t2_1268_p + t3_1268_p) / np.linalg.norm(t3_1268_p)
        comm_1268_p_novec = np.linalg.norm(t1_1268_p + t3_1268_p) / np.linalg.norm(t3_1268_p)
        t3_1268_rand = np.einsum('AB,B,ab->Aab', M_rand, g_ch, Y1_1268 + Y4b_1268)
        comm_1268_p_mrand = np.linalg.norm(t1_1268_p + t2_1268_p + t3_1268_rand) / np.linalg.norm(t3_1268_p)

        # 3D.2: Partition (0368) on Fcal^{+def}_3 (deformed Dirac EOM from L^{(0358)} cancels dY_3, zero Jbar)
        chib_def_0368 = np.einsum('A,d->Ad', g_ch, np.linalg.solve(1j * p_dn_mat(p3_a), W2_0368_chi))
        dA_dir_0368 = np.einsum('IA,Am->Im', (u + v).T, np.einsum('a,mad,Ad->Am', eps_up_a, sig_dn, chib_def_0368))
        t1_0368_p = np.einsum('AI,Iab->Aab', CF, F_arr_from_A(p3_a, dA_dir_0368)[0])
        t3_0368_p = 0.5 * np.einsum('AI,Iab->Aab', u + v, 2.0 * np.einsum('AI,A,ab->Iab', CF, g_ch, Y1_0368_t - Y3_0368_t))
        comm_0368_p = np.linalg.norm(-t1_0368_p + t3_0368_p) / np.linalg.norm(t3_0368_p)
        comm_0368_p_noeom = np.linalg.norm(t3_0368_p) / np.linalg.norm(t1_0368_p)

        # 3D.3: Partition (0278) on Fcalb^{-def}_2 (actual solved deformed RS EOM from L^{(0178)} cancels dYb_2)
        psi2_ch = np.einsum('A,ma->Ama', g_ch, psi2_def_0278)
        dA_rs_0278 = np.einsum('IA,Am->Im', (ub + vb).T, np.einsum('a,Ama->Am', eps_up_a, psi2_ch))
        t1_0278_m = (-2j) * np.einsum('AI,Ixy->Axy', CFb, F_arr_from_A(p2_b, dA_rs_0278)[1])
        t3_0278_m = 0.5 * np.einsum('AI,Ixy->Axy', ub + vb, 2.0 * np.einsum('AI,A,xy->Ixy', CFb, g_ch, Yb3_0278 - Yb4_0278))
        comm_0278_m = np.linalg.norm(-t1_0278_m + t3_0278_m) / np.linalg.norm(t3_0278_m)
        comm_0278_m_noeom = np.linalg.norm(t3_0278_m) / np.linalg.norm(t1_0278_m)

        # 3D.4: Partition (1268)_I on Fcalb^{-def}_2 (actual local vector deform J2 cancels dYb_2, zero RS EOM)
        tdA_vec_1268_m = np.einsum('IA,Am->Im', (ub + vb).T, np.outer(g_ch, J2_1268))
        t2_1268_m = np.einsum('AI,Ixy->Axy', CFb, F_arr_from_A(p2_b, tdA_vec_1268_m)[1])
        t3_1268_m = 0.5 * np.einsum('AI,Ixy->Axy', ub + vb, 2.0 * np.einsum('AI,A,xy->Ixy', CFb, g_ch, Yb1_1268 - Yb3_1268 + Yb4b_1268))
        comm_1268_m = np.linalg.norm(-t2_1268_m + t3_1268_m) / np.linalg.norm(t3_1268_m)
        comm_1268_m_novec = np.linalg.norm(t3_1268_m) / np.linalg.norm(t2_1268_m)

        # --- [3E] UNITARY-GAUGE ALL-ORDERS-IN-lambda G-COVARIANCE OF Fcal^{+def} ---
        B0 = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
        phi = 0.25 * 0.5 * (B0 + B0.T)
        V_u = expm(np.block([[np.zeros((n, n)), phi], [phi.conj(), np.zeros((n, n))]]))
        E_full = rand_sp(n, scale=0.25)
        V_tilde = V_u @ np.linalg.inv(E_full)
        U_s, _, Vh_s = np.linalg.svd(V_tilde[:n, :n])
        U_comp = (U_s @ Vh_s).conj().T
        V_u_p = np.block([[U_comp, np.zeros((n, n))], [np.zeros((n, n)), U_comp.conj()]]) @ V_tilde
        herm_err = np.linalg.norm(V_u_p - V_u_p.conj().T)

        lam_val, x0 = 1e-4, 1.7 + 0.4j
        Fp_u = rng.normal(size=n) + 1j * rng.normal(size=n)
        Fm_u = Fp_u.conj()

        def solve_def(Vm, Fp_, Fm_):
            u_, v_ = Vm[:n, :n], Vm[:n, n:]
            ub_, vb_ = u_.conj(), v_.conj()
            N_ = np.linalg.inv(ub_ + vb_) @ (ub_ - vb_)
            CF_ = np.linalg.inv(ub_ + vb_).T
            M_ = (u_ + v_) @ np.linalg.inv(ub_ + vb_)
            denom = 1.0 - 0.25 * (lam_val ** 2) * (abs(x0) ** 2)
            Fc_cl = CF_ @ Fp_
            Fb_cl = CF_.conj() @ Fm_
            Fc_def = (Fc_cl + 0.5 * lam_val * x0 * (M_ @ Fb_cl)) / denom
            Fb_def = (Fb_cl + 0.5 * lam_val * np.conj(x0) * (M_.conj() @ Fc_cl)) / denom
            Gp_ = N_ @ Fp_ + lam_val * x0 * (np.linalg.inv(ub_ + vb_) @ Fb_def)
            return Gp_, Fc_def, Fc_cl

        Gp, Fc_def, Fc_cl = solve_def(V_u, Fp_u, Fm_u)
        F12_p = E_full @ np.concatenate([0.5 * (Gp + Fp_u), 0.5 * (Gp - Fp_u)])
        Fp_p_u = F12_p[:n] - F12_p[n:]
        _, Fc_def_p, Fc_cl_p = solve_def(V_u_p, Fp_p_u, Fp_p_u.conj())
        cov_def_err = np.linalg.norm(Fc_def_p - U_comp @ Fc_def) / np.linalg.norm(Fc_def)
        cov_cl_break = np.linalg.norm(Fc_cl_p - U_comp @ Fc_cl) / np.linalg.norm(Fc_cl)

        print(f"  [3B/D/E] {label}: alg_id={alg_max:.2e} (master={master_id_err:.2e}, V(x)_Svec={vdep_svec_err:.2e}, Pauli={pauli_shift_err:.2e})")
        print(f"           Dirac_cancel={err_Dirac:.2e} (M_rand={neg_Dirac:.2e}) | RS_cancel={err_RS:.2e} (Mbar_rand={neg_RS:.2e})")
        print(f"           3-way comm (1268)_I F^+={comm_1268_p:.2e} (noEOM={comm_1268_p_noeom:.2e}, noVec={comm_1268_p_novec:.2e}, M_rand={comm_1268_p_mrand:.2e})")
        print(f"           comm (0368) F^+={comm_0368_p:.2e} | (0278) F^-={comm_0278_m:.2e} | (1268)_I F^-={comm_1268_m:.2e} | G_cov(F^def)={cov_def_err:.2e} vs F^cl={cov_cl_break:.2e}")
        assert alg_max < 1e-12 and err_Dirac < 1e-12 and err_RS < 1e-12 and herm_err < 1e-12
        assert neg_Dirac > 0.1 and neg_RS > 0.1
        assert max(comm_1268_p, comm_0368_p, comm_0278_m, comm_1268_m) < 1e-12
        assert min(comm_1268_p_noeom, comm_1268_p_novec, comm_1268_p_mrand, comm_0368_p_noeom, comm_0278_m_noeom, comm_1268_m_novec) > 0.1
        assert cov_def_err < 1e-13 and cov_cl_break > 1e-6

    # --------------------------------------------------------------------------
    # 3C: COMPLETE ALL-4-LEGS OFF-SHELL (p_i^2 != 0) AUDIT OF FREEDMAN-TONNI
    #     D^{2k} R^4 SECTORS TOUCHING L^{(0268)}: delta R, (0188), (0278), (0368), (1268)_I
    # --------------------------------------------------------------------------
    # 3C.1: Off-shell delta_eps C_{abcd} inside delta_eps X = delta_eps(Rbar d^2 R)
    p_off = rng.normal(size=4)
    psib_off = rng.normal(size=(4, 2)) + 1j * rng.normal(size=(4, 2))
    dCsd_off, _, _ = build_weyl(p_off, delta_h_from_psib(psib_off, eps_a))
    _, E_RS_b_off = build_psib_fs(p_off, psib_off)
    E_RS_b_dn = np.einsum('mn,na->ma', eta, E_RS_b_off)
    cand_dC = np.einsum('m,mnab,c,nd->abcd', 1j * p_off, sig_mn, eps_a, E_RS_b_dn)
    cand_dC_sym = sum(cand_dC.transpose(perm) for perm in permutations(range(4))) / 24.0
    err_dR_off = np.linalg.norm(dCsd_off + 1j * cand_dC_sym) / np.linalg.norm(dCsd_off)

    # Exact off-shell Box identity: Box F^+_{ab} = d_{a w} (d^{w c} F^+_{c b})
    A_off = rng.normal(size=4) + 1j * rng.normal(size=4)
    Fp_off, _, _ = build_F(p_off, A_off)
    box_p = np.einsum('m,mn,n->', 1j * p_off, eta, 1j * p_off)
    err_box_Fp = np.linalg.norm(box_p * Fp_off - np.einsum('aw,wc,cb->ab', 1j * p_dn_mat(p_off), 1j * p_up_mat(p_off), Fp_off)) / np.linalg.norm(box_p * Fp_off)

    # Generate fully off-shell 4-point configuration (all p_i^2 != 0, sum p_i = 0)
    p1, p2, p3 = rng.normal(size=4), rng.normal(size=4), rng.normal(size=4)
    p4 = -(p1 + p2 + p3)
    d1_up, d2_up, d3_up, d4_up = [1j * p_up_mat(pk) for pk in (p1, p2, p3, p4)]
    d1_dn, d2_dn, d3_dn, d4_dn = [1j * p_dn_mat(pk) for pk in (p1, p2, p3, p4)]
    h1 = 0.5 * (lambda M: M + M.T)(rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4)))
    h2 = 0.5 * (lambda M: M + M.T)(rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4)))
    h3 = 0.5 * (lambda M: M + M.T)(rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4)))
    h4 = 0.5 * (lambda M: M + M.T)(rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4)))
    psib1 = rng.normal(size=(4, 2)) + 1j * rng.normal(size=(4, 2))
    psi3 = rng.normal(size=(4, 2)) + 1j * rng.normal(size=(4, 2))
    chib2 = rng.normal(size=2) + 1j * rng.normal(size=2)
    A2 = rng.normal(size=4) + 1j * rng.normal(size=4)
    A3 = rng.normal(size=4) + 1j * rng.normal(size=4)

    _, Rb1, _ = build_weyl(p1, h1)
    _, Rb2, _ = build_weyl(p2, h2); Rb2_up = raise4(Rb2)
    R3, _, _ = build_weyl(p3, h3); R3_up = raise4(R3)
    R4, _, _ = build_weyl(p4, h4); R4_up = raise4(R4)
    psib1_asd, _ = build_psib_fs(p1, psib1); psib1_up = raise3(psib1_asd)
    psi3_sd, _ = build_psi_fs(p3, psi3); psi3_up = raise3(psi3_sd)
    psi3_mix = np.einsum('ax,by,xyc->abc', eps_up, eps_up, psi3_sd)
    _, Fm2, _ = build_F(p2, A2); Fm2_up = raise2(Fm2); Fm2_mix = np.einsum('yu,uz->yz', eps_up, Fm2)
    Fp3, _, _ = build_F(p3, A3); Fp3_up = raise2(Fp3); Fp3_mix = np.einsum('de,ea->da', eps_up, Fp3)

    div_Rb1 = np.einsum('wa,wxyz->axyz', d1_up, Rb1)
    div_R3 = np.einsum('ze,eabc->zabc', d3_up, R3)
    div_R4 = np.einsum('ze,eabc->zabc', d4_up, R4)
    div_psib1 = np.einsum('wa,wxy->axy', d1_up, psib1_asd)
    div_psi3_c = np.einsum('zc,abc->zab', d3_up, psi3_mix)
    div_Fp3 = np.einsum('za,ac,bc->zb', d3_up, Fp3, eps_up)
    div_Fm2_cx = np.einsum('yc,yu,ux->cx', d2_up, eps_dn, Fm2_up)

    # 3C.2: Partition (0188) [L^{(0088)} + L^{(0178)}] — zero-parameter all-4-legs off-shell identity
    _, dRb1, _ = build_weyl(p1, delta_h_from_psib(psib1, eps_a))
    S1_0188 = np.einsum('wxyz,wxyz,abcd,abcd->', dRb1, Rb2_up, R3, R4_up)
    dpsi3_up = raise3(build_psi_fs(p3, delta_psi_from_h(p3, h3, eps_a))[0])
    dpsi4_sd = build_psi_fs(p4, delta_psi_from_h(p4, h4, eps_a))[0]
    dpsi4_up = raise3(dpsi4_sd)
    S2_0188 = (np.einsum('wxyz,wxy,zd,abc,abcd->', Rb2, psib1_up, d3_up, dpsi3_up, R4)
               + np.einsum('wxyz,wxy,zd,abc,abcd->', Rb2, psib1_up, d4_up, dpsi4_up, R3))
    E_h2_0188 = np.einsum('e,ew,xyz,wxyz,abcd,abcd->', eps_up_a, d2_dn, psib1_asd, Rb2_up, R3, R4_up)
    E_h3_0188 = np.einsum('wxyz,wxy,zabc,d,dabc->', Rb2, psib1_up, div_R3, eps_a, R4_up)
    E_h4_0188 = np.einsum('wxyz,wxy,zabc,d,dabc->', Rb2, psib1_up, div_R4, eps_a, R3_up)
    err_0188 = abs((S1_0188 - S2_0188) - (E_h2_0188 - E_h3_0188 - E_h4_0188)) / abs(S1_0188)

    # 3C.3: Partition (0368) [delta Fm|_chib in L^{(0268)} + L^{(0358)} + L^{(0367)}] — zero-parameter all-4-legs off-shell identity
    dA2_c = np.einsum('a,max,x->m', eps_up_a, sig_dn, chib2)
    _, dFm2_c, _ = build_F(p2, dA2_c); dFm2_c_up = raise2(dFm2_c)
    T1_0368 = np.einsum('wxyz,wx,yc,zd,ab,abcd->', Rb1, dFm2_c_up, d3_up, d3_up, Fp3_up, R4)
    T2_0368 = np.einsum('wxyz,w,xb,yc,zd,ae,e,abcd->', Rb1, chib2, d3_up, d3_up, d3_up, Fp3_up, eps_a, R4)
    T3_0368 = np.einsum('wxyz,wa,z,xb,yc,da,bcd->', Rb1, d2_up, chib2, d3_up, d3_up, Fp3_mix, dpsi4_sd)
    Eh1a_0368 = np.einsum('axyz,z,xb,yc,da,e,ebcd->', div_Rb1, chib2, d3_up, d3_up, Fp3_mix, eps_up_a, R4)
    Eh1b_0368 = np.einsum('fxyz,f,z,xb,yc,de,ebcd->', div_Rb1, eps_a, chib2, d3_up, d3_up, Fp3_up, R4)
    Eh4_0368 = np.einsum('wxyz,z,xb,yc,da,a,wbcd->', Rb1, chib2, d3_up, d3_up, Fp3_mix, eps_up_a, div_R4)
    err_0368 = abs((T1_0368 + T2_0368 - T3_0368) - (Eh1a_0368 - Eh1b_0368 + Eh4_0368)) / abs(T1_0368)

    # 3C.4: Partition (0278) [delta Fp|_psi in L^{(0268)} + L^{(0178)} + L^{(0277)}] — zero-parameter all-4-legs off-shell identity
    dpsib2_up = raise3(build_psib_fs(p2, delta_psib_from_Fm(Fm2, eps_a))[0])
    V2_0278 = np.einsum('wxyz,wxy,zd,abc,abcd->', Rb1, dpsib2_up, d3_up, psi3_up, R4)
    dA3_p = np.einsum('a,ma->m', eps_up_a, psi3)
    dFp3_p, _, _ = build_F(p3, dA3_p); dFp3_p_up = raise2(dFp3_p)
    V3_0278 = np.einsum('wxyz,wx,yc,zd,ab,abcd->', Rb1, Fm2_up, d3_up, d3_up, dFp3_p_up, R4)
    V4_0278 = np.einsum('wxyz,yc,zd,wx,abc,abd->', Rb1, d2_up, d2_up, Fm2_up, psi3_mix, dpsi4_sd)
    diff_dFp3_up = raise2(dFp3_p - np.einsum('c,cab->ab', eps_up_a, psi3_sd))
    E_RS3a = np.einsum('wxyz,wx,yc,zd,ab,abcd->', Rb1, Fm2_up, d3_up, d3_up, diff_dFp3_up, R4)
    E_RS3b = np.einsum('wxyz,wx,zd,yab,e,eabd->', Rb1, Fm2_up, d2_up, div_psi3_c, eps_up_a, R4)
    E_RS3d = np.einsum('wxyz,wx,zd,yab,e,eabd->', Rb1, Fm2_up, d3_up, div_psi3_c, eps_up_a, R4)
    E_h1A = np.einsum('cwxz,wx,zd,abc,e,eabd->', div_Rb1, Fm2_up, d2_up, psi3_mix, eps_up_a, R4)
    E_h1B = np.einsum('fwxz,f,wx,zd,abe,eabd->', div_Rb1, eps_a, Fm2_up, d2_up, psi3_up, R4)
    E_h1C = np.einsum('dwxy,wx,yf,f,abe,eabd->', div_Rb1, Fm2_up, d2_up, eps_a, psi3_up, R4)
    E_h1D = np.einsum('dwxy,wx,yf,f,abe,eabd->', div_Rb1, Fm2_up, d3_up, eps_a, psi3_up, R4)
    E_h4A = np.einsum('wxyz,wx,zd,abc,c,yabd->', Rb1, Fm2_up, d2_up, psi3_mix, eps_up_a, div_R4)
    E_h4B = np.einsum('wxyz,wx,yf,f,abe,zeab->', Rb1, Fm2_up, d2_up, eps_a, psi3_up, div_R4)
    E_h4C = np.einsum('wxyz,wx,yf,f,abe,zeab->', Rb1, Fm2_up, d3_up, eps_a, psi3_up, div_R4)
    rhs_0278 = E_RS3a + E_RS3b + E_RS3d + E_h1A - E_h1B + E_h1C + E_h1D + E_h4A + E_h4B + E_h4C
    err_0278 = abs((-V2_0278 + V3_0278 - V4_0278) - rhs_0278) / abs(V3_0278)

    # 3C.5: Partition (1268)_I [delta X|_{delta Rbar} in L^{(0268)} + L^{(1258)} + L^{(1267)_b}] — zero-parameter all-4-legs off-shell identity
    p2p4 = np.einsum('m,mn,n->', 1j * p2, eta, 1j * p4)
    d1_sq = np.einsum('m,mn,n->', 1j * p1, eta, 1j * p1)
    d2_sq = np.einsum('m,mn,n->', 1j * p2, eta, 1j * p2)
    d4_sq = np.einsum('m,mn,n->', 1j * p4, eta, 1j * p4)
    W1_1268 = np.einsum('wxyz,wx,yc,zd,ab,abcd->', dRb1, Fm2_up, d3_up, d3_up, Fp3_up, R4)
    W3_1268 = np.einsum('wxy,yz,wa,xb,zd,ce,e,abcd->', psib1_asd, Fm2_mix, d3_up, d3_up, d3_up, Fp3_up, eps_a, R4)
    W4b_1268 = p2p4 * np.einsum('wxy,wx,yc,ab,abc->', psib1_asd, Fm2_up, d3_up, Fp3_up, dpsi4_sd)
    M_sc = np.einsum('wxz,wx,zd,ab,c,abcd->', psib1_asd, Fm2_up, d3_up, Fp3_up, eps_up_a, R4)
    E_RS1_ab = np.einsum('e,exz,xy,yc,zd,ab,abcd->', eps_a, div_psib1, Fm2_mix, d3_up, d3_up, Fp3_up, R4)
    d3_e_upw = np.einsum('wu,eu->ew', eps_up, d3_dn)
    E_Max2_T2 = -np.einsum('e,ew,cx,wxz,zd,ab,abcd->', eps_up_a, d3_e_upw, div_Fm2_cx, psib1_asd, d3_up, Fp3_up, R4)
    E_RS1_T2 = np.einsum('e,eu,ux,cxz,zd,ab,abcd->', eps_up_a, d3_dn, Fm2_up, div_psib1, d3_up, Fp3_up, R4)
    E_h4_T2 = np.einsum('e,eu,ux,wxz,zd,ab,wabd->', eps_up_a, d3_dn, Fm2_up, psib1_asd, d3_up, Fp3_up, div_R4)
    E_h4_Td4 = -np.einsum('e,ey,wxz,wx,zd,ab,yabd->', eps_up_a, d3_dn, psib1_asd, Fm2_up, d3_up, Fp3_up, div_R4)
    E_Max3_1 = np.einsum('wxy,yz,wa,xb,zc,d,abcd->', psib1_asd, Fm2_mix, d3_up, d3_up, div_Fp3, eps_up_a, R4)
    rhs_1268 = (-0.5 * E_RS1_ab + E_RS1_T2 + (d1_sq - d2_sq - d4_sq) * M_sc
                + E_Max2_T2 + E_Max3_1 + E_h4_Td4 + E_h4_T2)
    err_1268 = abs((W1_1268 - W3_1268 + 2.0 * W4b_1268) - rhs_1268) / abs(W1_1268)

    # Confirm P_k(-2 d_i.d_j) commutes with all off-shell identities (e.g. D^4 R^4 and D^8 R^4)!
    s12, s13, s14 = [-2.0 * np.einsum('m,mn,n->', 1j * p1, eta, 1j * pj) for pj in (p2, p3, p4)]
    P4 = s12 ** 2 + s13 ** 2 + s14 ** 2
    P8 = (s12 ** 2 + s13 ** 2 + s14 ** 2) ** 2
    err_D8_0368 = abs(P8 * (T1_0368 + T2_0368 - T3_0368) - P8 * (Eh1a_0368 - Eh1b_0368 + Eh4_0368)) / abs(P8 * T1_0368)
    err_D4_1268 = abs(P4 * (W1_1268 - W3_1268 + 2.0 * W4b_1268) - P4 * rhs_1268) / abs(P4 * W1_1268)

    print(f"  [3C] All-4-legs OFF-SHELL (p_i^2 != 0) zero-parameter local EOM identities:")
    print(f"       delta_eps R (RS EOM)={err_dR_off:.2e}, Box F^+={err_box_Fp:.2e} | "
          f"(0188)={err_0188:.2e}, (0368)={err_0368:.2e}, (0278)={err_0278:.2e}, (1268)_I={err_1268:.2e}")
    print(f"       D^4R^4 (1268)_I={err_D4_1268:.2e}, D^8R^4 (0368)={err_D8_0368:.2e}")
    assert max(err_dR_off, err_box_Fp, err_0188, err_0368, err_0278, err_1268, err_D4_1268, err_D8_0368) < 1e-12
    print("  [PASS] Suite 3: Complete O(lambda) cancellation, off-shell EOM removal, 3-way commutator, "
          "negative controls, and unitary-gauge G-covariance verified.")


# ==============================================================================
# SUITE 4: EXACT LITTLEWOOD-PIERI PLETHYSM & SU(2,2|N) COMPARISON (N=5,6,8)
# ==============================================================================
def suite_4_plethysm_and_unitarity():
    print("\n=== SUITE 4: EXACT LITTLEWOOD-PIERI PLETHYSM & SU(2,2|6) UNITARITY BOUNDS ===")

    def dim_suN(lam, N):
        num, den = 1, 1
        for i in range(N):
            for j in range(i + 1, N):
                num *= (lam[i] - lam[j] + j - i)
                den *= (j - i)
        return num // den

    z1_15, z2_15, R_15 = Fraction(2, 3), Fraction(1, 3), Fraction(-1, 3)
    assert 2 * z1_15 + R_15 == 1 and 2 * z2_15 - R_15 == 1
    Delta_long_1 = 2
    Delta_long_15 = int(max(2 + 2 * z1_15 + R_15, 2 + 2 * z2_15 - R_15))
    assert Delta_long_15 == 3

    expected_nC = {1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 7, 7: 8, 8: 10, 9: 12, 10: 14}
    expected_nS = {1: 1, 2: 2, 3: 4, 4: 6, 5: 9, 6: 12, 7: 16, 8: 20, 9: 25, 10: 30}
    print("  q  | n=2q | dim Sym^q(15)  | N=6 n_C(2q) | N=6 n_S(2q-1) | N=5 n_C,n_S | SU(2,2|6) multiplet status")
    for q in range(1, 11):
        triples = [(q - b - c, b, c)
                   for c in range(q // 3 + 1)
                   for b in range(c, (q - c) // 2 + 1)
                   if q - b - c >= b >= c >= 0]
        tot_dim = sum(dim_suN((a, a, b, b, c, c), 6) for a, b, c in triples)
        assert tot_dim == comb(15 + q - 1, q)
        n_C = len(triples)

        triples_prev = [(q - 1 - b - c, b, c)
                        for c in range((q - 1) // 3 + 1)
                        for b in range(c, (q - 1 - c) // 2 + 1)
                        if q - 1 - b - c >= b >= c >= 0]
        curr_set = set(triples)
        n_S = sum(
            ((a + 1, b, c) in curr_set) + ((a, b + 1, c) in curr_set) + ((a, b, c + 1) in curr_set)
            for a, b, c in triples_prev
        )
        assert n_C == expected_nC[q] and n_S == expected_nS[q]
        assert dim_suN((q, 0, 0, 0, 0), 5) == comb(5 + q - 1, q)

        dC, dS = 2 * q, 2 * q - 1
        stC = f"C:D={dC}>2(long)" if dC > Delta_long_1 else f"C:D={dC}=2(thresh)"
        stS = f"S:D={dS}>3(long)" if dS > Delta_long_15 else (f"S:D={dS}=3(thresh)" if dS == Delta_long_15 else "S:D=1(free)")
        if q <= 8:
            print(f"  {q:2d} | {2*q:4d} | {tot_dim:14d} | {n_C:11d} | {n_S:13d} |    1, 1     | {stC}, {stS}")
    assert expected_nC[3] == 3 and expected_nS[3] == 4
    print("  [PASS] Suite 4: Plethysm verified through q=10; N=6 overdetermination begins at n=6 (3 < 4).")


# ==============================================================================
# SHARED ON-SHELL N=6 SUPERAMPLITUDE ENGINE (SUITES 5 & 6)
# ==============================================================================
PAIRS6 = list(combinations(range(6), 2))
PAIR_IDX = {p: i for i, p in enumerate(PAIRS6)}


def _perm_sign(seq):
    inv = sum(1 for i in range(len(seq)) for j in range(i + 1, len(seq)) if seq[i] > seq[j])
    return -1 if (inv & 1) else 1


PHI_MASK = np.zeros(15, dtype=np.uint8)
PHI_SGN = np.zeros(15, dtype=np.int8)
PSI_MASK = np.zeros(15, dtype=np.uint8)
for _i, (_e, _f) in enumerate(PAIRS6):
    _comp = tuple(a for a in range(6) if a not in (_e, _f))
    PHI_MASK[_i] = 0b111111 ^ (1 << _e) ^ (1 << _f)
    PHI_SGN[_i] = _perm_sign(_comp + (_e, _f))
    PSI_MASK[_i] = (1 << _e) | (1 << _f)

INV_PARITY = np.zeros((64, 64), dtype=np.uint8)
for _mi in range(64):
    for _mj in range(64):
        _inv = sum(bin(_mi & ~((1 << (aj + 1)) - 1)).count('1') for aj in range(6) if (_mj >> aj) & 1)
        INV_PARITY[_mi, _mj] = _inv & 1


def canon_pair(x, y):
    return (PAIR_IDX[(x, y)], +1) if x < y else (PAIR_IDX[(y, x)], -1)


def gen_kinematics(n, rng):
    lam = rng.normal(size=(n, 2)) + 1j * rng.normal(size=(n, 2))
    lt = rng.normal(size=(n, 2)) + 1j * rng.normal(size=(n, 2))
    P_rest = sum(np.outer(lam[i], lt[i]) for i in range(n - 2))
    sol = -np.linalg.solve(np.column_stack([lam[n - 2], lam[n - 1]]), P_rest)
    lt[n - 2], lt[n - 1] = sol[0], sol[1]
    assert np.linalg.norm(sum(np.outer(lam[i], lt[i]) for i in range(n))) < 1e-12
    ang = np.array([[lam[i, 0] * lam[j, 1] - lam[i, 1] * lam[j, 0] for j in range(n)] for i in range(n)])
    sq = np.array([[lt[i, 0] * lt[j, 1] - lt[i, 1] * lt[j, 0] for j in range(n)] for i in range(n)])
    return lam, lt, ang, sq


def gen_soft_6pt(lam5, lt5, rng, eps):
    l6 = rng.normal(size=2) + 1j * rng.normal(size=2)
    lt6 = rng.normal(size=2) + 1j * rng.normal(size=2)
    lam6 = np.vstack([lam5, np.sqrt(eps) * l6])
    lt6_a = np.vstack([lt5, np.sqrt(eps) * lt6])
    dlt = -np.linalg.solve(np.column_stack([lam6[3], lam6[4]]), np.outer(lam6[5], lt6_a[5]))
    lt6_a[3] += dlt[0]
    lt6_a[4] += dlt[1]
    assert np.linalg.norm(sum(np.outer(lam6[i], lt6_a[i]) for i in range(6))) < 1e-12
    ang = np.array([[lam6[i, 0] * lam6[j, 1] - lam6[i, 1] * lam6[j, 0] for j in range(6)] for i in range(6)])
    sq = np.array([[lt6_a[i, 0] * lt6_a[j, 1] - lt6_a[i, 1] * lt6_a[j, 0] for j in range(6)] for i in range(6)])
    return ang, sq


def build_F_table(T_bits, ang, sq, n):
    F = np.zeros((6, 1 << n), dtype=complex)
    for a in range(6):
        Tb = T_bits[a]
        popT = bin(Tb).count('1')
        for Sb in range(1 << n):
            if bin(Sb).count('1') != popT:
                continue
            S = [i for i in range(n) if (Sb >> i) & 1]
            after_Q = {}
            for ip in range(len(S)):
                for iq in range(ip + 1, len(S)):
                    p, q = S[ip], S[iq]
                    sgn = -1 if ((ip + iq - 1) & 1) else 1
                    rem = Sb ^ (1 << p) ^ (1 << q)
                    after_Q[rem] = after_Q.get(rem, 0.0 + 0j) + sgn * sq[p, q]
            tot = 0.0 + 0j
            for rem, c in after_Q.items():
                if rem & (~Tb):
                    continue
                diff = Tb ^ rem
                pair = [i for i in range(n) if (diff >> i) & 1]
                if len(pair) != 2:
                    continue
                i, j = pair
                inv = sum((1 for k in range(i) if (rem >> k) & 1)) + sum((1 for k in range(j) if (rem >> k) & 1))
                tot += c * (-1 if (inv & 1) else 1) * ang[i, j]
            F[a, Sb] = tot
    return F


def eval_vec(idx_arr, w_arr, n_phi, F_tab):
    N, n = idx_arr.shape
    masks = np.empty((N, n), dtype=np.uint8)
    sgn = np.ones(N, dtype=np.int8)
    for leg in range(n_phi):
        masks[:, leg] = PHI_MASK[idx_arr[:, leg]]
        sgn *= PHI_SGN[idx_arr[:, leg]]
    for leg in range(n_phi, n):
        masks[:, leg] = PSI_MASK[idx_arr[:, leg]]
    val = np.ones(N, dtype=complex)
    for a in range(6):
        sb = np.zeros(N, dtype=np.int32)
        for leg in range(n):
            sb |= ((masks[:, leg] >> a) & 1).astype(np.int32) << leg
        val *= F_tab[a, sb]
    nz = np.nonzero(val)[0]
    if len(nz) == 0:
        return 0.0 + 0j
    m = masks[nz]
    par = np.zeros(len(nz), dtype=np.uint8)
    for i in range(n):
        for j in range(i + 1, n):
            par ^= INV_PARITY[m[:, i], m[:, j]]
    return np.sum(w_arr[nz] * sgn[nz] * (1 - 2 * par.astype(np.int8)) * val[nz])


# ==============================================================================
# SUITE 5: EXACT 4-POINT N=6, L=5 DICTIONARY & N=8 TRUNCATION IDENTITY
# ==============================================================================
def suite_5_four_point_dictionary():
    print("\n=== SUITE 5: EXACT 4-POINT N=6, L=5 DICTIONARY & N=8 TRUNCATION IDENTITY ===")
    rng = np.random.default_rng(505)
    rJ1, wJ1 = [], []
    for p1 in range(15):
        for p2 in range(15):
            rJ1.append([p1, p2, p1, p2]); wJ1.append(8.0)
            rJ1.append([p1, p2, p2, p1]); wJ1.append(8.0)
    rJ1, wJ1 = np.array(rJ1, dtype=np.int32), np.array(wJ1, dtype=float)

    rJ2, wJ2 = [], []
    for a in range(6):
        for b in range(6):
            if b == a: continue
            p1, s1 = canon_pair(a, b)
            for c in range(6):
                if c == b: continue
                q1, t1 = canon_pair(b, c)
                for d in range(6):
                    if d == c or d == a: continue
                    p2, s2 = canon_pair(c, d)
                    q2, t2 = canon_pair(d, a)
                    s = float(s1 * t1 * s2 * t2)
                    for l0, l1 in [(0, 1), (1, 0)]:
                        for l2, l3 in [(2, 3), (3, 2)]:
                            row = [0, 0, 0, 0]
                            row[l0], row[l1], row[l2], row[l3] = p1, p2, q1, q2
                            rJ2.append(row); wJ2.append(s)
    rJ2, wJ2 = np.array(rJ2, dtype=np.int32), np.array(wJ2, dtype=float)

    T4g = [(1 << 2) | (1 << 3)] * 6
    A4, B4 = [], []
    for _ in range(4):
        _, _, ang, sq = gen_kinematics(4, rng)
        F4 = build_F_table(T4g, ang, sq, 4)
        s, t, u = ang[0, 1] * sq[1, 0], ang[0, 3] * sq[3, 0], ang[0, 2] * sq[2, 0]
        pref = (sq[0, 1] ** 4) * (ang[2, 3] ** 4)
        A4.append([s ** 2, t * u])
        B4.append([eval_vec(rJ1, wJ1, 2, F4) / pref, eval_vec(rJ2, wJ2, 2, F4) / pref])
    A4, B4 = np.array(A4), np.array(B4)
    C4 = np.linalg.lstsq(A4, B4, rcond=None)[0].real
    exp_C4 = np.array([[-1920.0, -600.0], [1440.0, -1440.0]])
    err_C4 = np.linalg.norm(C4 - exp_C4)
    print(f"  J1=(Tr M)^2 -> ({C4[0,0]:.2f}) s^2 + ({C4[1,0]:.2f}) tu; "
          f"J2=Tr(M^2) -> ({C4[0,1]:.2f}) s^2 + ({C4[1,1]:.2f}) tu (err={err_C4:.2e})")
    assert err_C4 < 1e-8

    I1_stu = 144 * exp_C4[:, 0]
    I3_stu = 8 * exp_C4[:, 0] + 32 * exp_C4[:, 1]
    I6_1_stu = (23 * I1_stu + 12 * I3_stu) / 945.0
    I6_2_stu = (23 * I1_stu - 58 * I3_stu) / 30240.0
    comb_N8 = I6_1_stu + 32.0 * I6_2_stu
    print(f"  I_1   -> {I1_stu.tolist()} . [s^2, tu];  I_3   -> {I3_stu.tolist()} . [s^2, tu]")
    print(f"  I^6_1 -> {I6_1_stu.tolist()} . [s^2, tu];  I^6_2 -> {I6_2_stu.tolist()} . [s^2, tu]")
    print(f"  I^6_1 + 32 I^6_2 -> {comb_N8.tolist()} . [s^2, tu] = -5888 (s^2 + t^2 + u^2) (N=8 truncation!)")
    assert np.allclose(I6_1_stu, [-7168.0, 4608.0], atol=1e-12)
    assert np.allclose(I6_2_stu, [-144.0, 224.0], atol=1e-12)
    assert np.allclose(comb_N8, [-11776.0, 11776.0], atol=1e-12)
    print("  [PASS] Suite 5: Exact 4-point N=6 L=5 dictionary and I^6_1 + 32 I^6_2 identity verified.")


# ==============================================================================
# SUITE 6: 5-PT SSL, 6-PT NMHV, DIRECT SOFT LIMIT, & CODIMENSION-1 OBSTRUCTION
# ==============================================================================
def suite_6_ssl_and_6pt():
    print("\n=== SUITE 6: 5-PT SSL (S_1..S_4), 6-PT NMHV (O_1..O_3), SOFT LIMIT & OBSTRUCTION ===")
    rng = np.random.default_rng(606)

    u_f, v_f = 0, 1
    p_uv = PAIR_IDX[(u_f, v_f)]
    perms_phi = list(permutations([0, 1, 2]))
    perms_psi5 = [(3, 4), (4, 3)]

    r1, w1, r2, w2, r3, w3, r4, w4 = [], [], [], [], [], [], [], []
    for p1 in range(15):
        for p2 in range(15):
            for la, lb, lc in perms_phi:
                for lx, ly in perms_psi5:
                    row = [0] * 5
                    row[la], row[lb], row[lc], row[lx], row[ly] = p1, p2, p_uv, p1, p2
                    r1.append(row); w1.append(4.0)
    for a in range(6):
        for b in range(6):
            if b == a: continue
            p1, s1 = canon_pair(a, b)
            for c in range(6):
                if c == b: continue
                q1, t1 = canon_pair(b, c)
                for d in range(6):
                    if d == c or d == a: continue
                    p2, s2 = canon_pair(c, d)
                    q2, t2 = canon_pair(d, a)
                    s = float(s1 * t1 * s2 * t2)
                    for la, lb, lc in perms_phi:
                        for lx, ly in perms_psi5:
                            row = [0] * 5
                            row[la], row[lb], row[lc], row[lx], row[ly] = p1, p2, p_uv, q1, q2
                            r2.append(row); w2.append(s)
    for c in range(6):
        if c == u_f: continue
        pb, sb = canon_pair(u_f, c)
        for d in range(6):
            if d == c or d == v_f: continue
            qy, ty = canon_pair(c, d)
            pc, sc = canon_pair(d, v_f)
            s = -2.0 * sb * ty * sc
            for p1 in range(15):
                for la, lb, lc in perms_phi:
                    for lx, ly in perms_psi5:
                        row = [0] * 5
                        row[la], row[lb], row[lc], row[lx], row[ly] = p1, pb, pc, p1, qy
                        r3.append(row); w3.append(s)
    for a in range(6):
        if a == u_f: continue
        p1, s1 = canon_pair(u_f, a)
        for b in range(6):
            if b == a: continue
            q1, t1 = canon_pair(a, b)
            for c in range(6):
                if c == b: continue
                p2, s2 = canon_pair(b, c)
                for d in range(6):
                    if d == c or d == v_f: continue
                    q2, t2 = canon_pair(c, d)
                    p3, s3 = canon_pair(d, v_f)
                    s = float(s1 * t1 * s2 * t2 * s3)
                    for la, lb, lc in perms_phi:
                        for lx, ly in perms_psi5:
                            row = [0] * 5
                            row[la], row[lb], row[lc], row[lx], row[ly] = p1, p2, p3, q1, q2
                            r4.append(row); w4.append(s)
    S_ops = [(np.array(r, dtype=np.int32), np.array(w, dtype=float))
             for r, w in [(r1, w1), (r2, w2), (r3, w3), (r4, w4)]]

    T_4g1s = [(1 << 3) | (1 << 4) if a in (0, 1) else (1 << 2) | (1 << 3) | (1 << 4) for a in range(6)]
    K_mat, S_mat, ss2_vec = [], [], []
    for _ in range(8):
        _, _, ang, sq = gen_kinematics(5, rng)
        s = np.array([[ang[i, j] * sq[j, i] for j in range(5)] for i in range(5)])
        F5 = build_F_table(T_4g1s, ang, sq, 5)
        sv = [eval_vec(r, w, 3, F5) for r, w in S_ops]
        pref = (sq[0, 1] ** 4) * (ang[3, 4] ** 4)
        K_pp = pref * (s[0, 1] ** 2 + s[0, 2] ** 2 + s[1, 2] ** 2)
        K_mm = pref * (s[3, 4] ** 2)
        K_pm = pref * (s[0, 3] ** 2 + s[0, 4] ** 2 + s[1, 3] ** 2 + s[1, 4] ** 2 + s[2, 3] ** 2 + s[2, 4] ** 2)
        K_nf = (sq[0, 1] ** 4) * (ang[3, 4] ** 2) * sum(
            (sq[i, j] ** 2) * ang[i, 3] * ang[i, 4] * ang[j, 3] * ang[j, 4] for i, j in [(0, 1), (0, 2), (1, 2)]
        )
        K_mat.append([K_pp, K_mm, K_pm, K_nf])
        S_mat.append(sv)
        ss2_vec.append(K_pp + K_mm + K_pm)
    K_mat, S_mat, ss2_vec = np.array(K_mat), np.array(S_mat), np.array(ss2_vec)

    M_KS_exact = np.array([
        [-432, -576,  432,   72],
        [-976, -872, -872, -556],
        [-384,  384, -120,  120],
        [ -96,   96,   96,  -96],
    ], dtype=float)
    rel_S_err = np.linalg.norm(K_mat @ M_KS_exact - S_mat) / np.linalg.norm(S_mat)
    det_KS = round(np.linalg.det(M_KS_exact))
    sv_S = np.linalg.svd(S_mat / np.linalg.norm(S_mat, axis=1, keepdims=True), compute_uv=False)
    print(f"  5-pt SSL rank=4 check: sv ratios={[round(float(x/sv_S[0]), 5) for x in sv_S]}, det(M_KS)={det_KS}")
    print(f"  Exact integer expansion S_1..S_4 in [K_++, K_--, K_+-, K_nf]: rel_err = {rel_S_err:.2e}")
    assert rel_S_err < 1e-14 and det_KS != 0

    obs_K = np.array([2.0, 0.0, -2.0, -1.0])
    obs_on_S = obs_K @ M_KS_exact
    assert np.allclose(obs_on_S, [0.0, -2016.0, 1008.0, 0.0], atol=1e-12)
    print(f"  Obstruction functional (2 a_++ - 2 a_+- - a_nf) on [S1,S2,S3,S4] = {obs_on_S.astype(int).tolist()} (== 1008*(c3-2c2))")

    c_n8_exact = np.array([-19 / 9408, -1 / 28224, -1 / 14112, 3 / 1568])
    c_n8_fit = np.linalg.lstsq(S_mat, ss2_vec, rcond=None)[0].real
    err_n8 = np.linalg.norm(c_n8_fit - c_n8_exact) / np.linalg.norm(c_n8_exact)
    print(f"  N=8 D^4R^4 SSL in [S1..S4]: exact=[-19/9408, -1/28224, -1/14112, 3/1568], "
          f"c3/c2={c_n8_fit[2]/c_n8_fit[1]:.12f}, err={err_n8:.2e}")
    assert err_n8 < 1e-12 and abs(c_n8_fit[2] / c_n8_fit[1] - 2.0) < 1e-12

    perms_psi6 = list(permutations([3, 4, 5]))
    iO1, wO1 = [], []
    for p0 in range(15):
        for p1 in range(15):
            for p2 in range(15):
                for x, y, z in perms_psi6:
                    row = [p0, p1, p2, 0, 0, 0]
                    row[x], row[y], row[z] = p0, p1, p2
                    iO1.append(row); wO1.append(-48.0)

    cyc4_m = defaultdict(int)
    for a in range(6):
        for b in range(6):
            if b == a: continue
            pb, sb = canon_pair(a, b)
            for c in range(6):
                if c == b: continue
                qy, ty = canon_pair(b, c)
                for d in range(6):
                    if d == c or d == a: continue
                    pc, sc = canon_pair(c, d)
                    qz, tz = canon_pair(d, a)
                    cyc4_m[(pb, qy, pc, qz)] += sb * ty * sc * tz
    iO2, wO2 = [], []
    for pa in range(15):
        for (pb, qy, pc, qz), s4 in cyc4_m.items():
            if not s4: continue
            wt = -4.0 * s4
            for la, lb, lc in [(0, 1, 2), (1, 0, 2), (2, 0, 1)]:
                for lx, ly, lz in perms_psi6:
                    row = [0] * 6
                    row[la], row[lb], row[lc], row[lx], row[ly], row[lz] = pa, pb, pc, pa, qy, qz
                    iO2.append(row); wO2.append(wt)

    cyc6_m = defaultdict(int)
    for i0 in range(6):
        for i1 in range(6):
            if i1 == i0: continue
            p0, s0 = canon_pair(i0, i1)
            for i2 in range(6):
                if i2 == i1: continue
                q0, t0 = canon_pair(i1, i2)
                for i3 in range(6):
                    if i3 == i2: continue
                    p1, s1 = canon_pair(i2, i3)
                    for i4 in range(6):
                        if i4 == i3: continue
                        q1, t1 = canon_pair(i3, i4)
                        for i5 in range(6):
                            if i5 == i4 or i5 == i0: continue
                            p2, s2 = canon_pair(i4, i5)
                            q2, t2 = canon_pair(i5, i0)
                            cyc6_m[(p0, q0, p1, q1, p2, q2)] += s0 * t0 * s1 * t1 * s2 * t2
    iO3, wO3 = [], []
    for (p0, q0, p1, q1, p2, q2), s6 in cyc6_m.items():
        if not s6: continue
        wt = 3.0 * s6
        for lb, lc in [(1, 2), (2, 1)]:
            for lx, ly, lz in perms_psi6:
                row = [0] * 6
                row[0], row[lb], row[lc], row[lx], row[ly], row[lz] = p0, p1, p2, q0, q1, q2
                iO3.append(row); wO3.append(wt)

    O_ops = [(np.array(iO1, dtype=np.int32), np.array(wO1, dtype=float)),
             (np.array(iO2, dtype=np.int32), np.array(wO2, dtype=float)),
             (np.array(iO3, dtype=np.int32), np.array(wO3, dtype=float))]

    T_6g = [(1 << 3) | (1 << 4) | (1 << 5)] * 6
    T_4g2s = [(1 << 3) | (1 << 4) | (1 << 5) if a in (0, 1) else (1 << 2) | (1 << 3) | (1 << 4) for a in range(6)]
    T_6s = [(1 << 1) | (1 << 2) | (1 << 5) if a in (0, 1) else
            ((1 << 0) | (1 << 2) | (1 << 3) if a in (2, 3) else (1 << 0) | (1 << 1) | (1 << 4)) for a in range(6)]
    T_5s = [(1 << 1) | (1 << 2) if a in (0, 1) else
            ((1 << 0) | (1 << 2) | (1 << 3) if a in (2, 3) else (1 << 0) | (1 << 1) | (1 << 4)) for a in range(6)]

    M_6g, M_4g2s, M_6s, r6_v = [], [], [], []
    for _ in range(8):
        _, _, ang, sq = gen_kinematics(6, rng)
        M_6g.append([eval_vec(r, w, 3, build_F_table(T_6g, ang, sq, 6)) for r, w in O_ops])
        M_4g2s.append([eval_vec(r, w, 3, build_F_table(T_4g2s, ang, sq, 6)) for r, w in O_ops])
        M_6s.append([eval_vec(r, w, 3, build_F_table(T_6s, ang, sq, 6)) for r, w in O_ops])
        r6_v.append((sq[0, 1] * sq[1, 2] * sq[2, 0] * ang[3, 4] * ang[4, 5] * ang[5, 3]) ** 2)
    M_6g, M_4g2s, M_6s, r6_v = map(np.array, (M_6g, M_4g2s, M_6s, r6_v))

    g6_ratios = np.mean(M_6g / r6_v[:, None], axis=0).real
    g6_err = np.max(np.abs(M_6g / r6_v[:, None] - np.array([25920.0, -25920.0, 25920.0])))
    sv_4g2s = np.linalg.svd(M_4g2s / np.linalg.norm(M_4g2s, axis=1, keepdims=True), compute_uv=False)
    sv_6s = np.linalg.svd(M_6s / np.linalg.norm(M_6s, axis=1, keepdims=True), compute_uv=False)
    print(f"  6-pt NMHV 6-graviton <+++---> coeffs = {[round(float(x), 4) for x in g6_ratios]} (err={g6_err:.2e})")
    print(f"  6-pt NMHV rank=3 check (row-normalized): <++phi--phibar> sv ratios={[round(float(x/sv_4g2s[0]), 6) for x in sv_4g2s]}, "
          f"<phi^3 phibar^3> sv ratios={[round(float(x/sv_6s[0]), 5) for x in sv_6s]}")
    assert g6_err < 1e-8 and sv_4g2s[2] / sv_4g2s[0] > 1e-4 and sv_6s[2] / sv_6s[0] > 1e-3

    lam5, lt5, ang5, sq5 = gen_kinematics(5, rng)
    S5_4g = np.array([eval_vec(r, w, 3, build_F_table(T_4g1s, ang5, sq5, 5)) for r, w in S_ops])
    S5_sc = np.array([eval_vec(r, w, 3, build_F_table(T_5s, ang5, sq5, 5)) for r, w in S_ops])
    exp_4g = -2.0 * np.array([3 * S5_4g[0], S5_4g[1] + 2 * S5_4g[2], 3 * S5_4g[3]])
    exp_sc = -2.0 * np.array([3 * S5_sc[0], S5_sc[1] + 2 * S5_sc[2], 3 * S5_sc[3]])
    for eps in [1e-5, 1e-7]:
        ang6, sq6 = gen_soft_6pt(lam5, lt5, rng, eps)
        O6_4g = np.array([eval_vec(r, w, 3, build_F_table(T_4g2s, ang6, sq6, 6)) for r, w in O_ops])
        O6_sc = np.array([eval_vec(r, w, 3, build_F_table(T_6s, ang6, sq6, 6)) for r, w in O_ops])
        err_4g = np.max(np.abs(O6_4g / exp_4g - 1.0))
        err_sc = np.max(np.abs(O6_sc / exp_sc - 1.0))
        print(f"  Soft limit p_6=eps*q (eps={eps:.0e}): max rel err vs -2*(3S1, S2+2S3, 3S4) = "
              f"{err_4g:.2e} (<++phi--phibar>), {err_sc:.2e} (<phi^3 phibar^3>)")
        assert err_4g < 500 * eps and err_sc < 500 * eps

    alpha_cancel = np.array([-19.0, -1.0, 18.0]) / 56448.0
    ssl_cancel = -2.0 * (3 * alpha_cancel[0] * S_mat[:, 0]
                         + alpha_cancel[1] * (S_mat[:, 1] + 2 * S_mat[:, 2])
                         + 3 * alpha_cancel[2] * S_mat[:, 3])
    cancel_ssl_err = np.linalg.norm(ssl_cancel + ss2_vec) / np.linalg.norm(ss2_vec)
    grav6_cancel = alpha_cancel @ np.array([25920.0, -25920.0, 25920.0])
    print(f"  Unique cancelling 6-pt CT (-19 O_1 - O_2 + 18 O_3)/56448: "
          f"SSL cancellation err={cancel_ssl_err:.2e}, 6-graviton R^6 coeff={grav6_cancel:.2e} (EXACT ZERO!)")
    assert cancel_ssl_err < 1e-14 and abs(grav6_cancel) < 1e-12
    print("  [PASS] Suite 6: Full 5-pt SSL & 6-pt NMHV classification and obstruction theorem verified.")


if __name__ == "__main__":
    suite_1_harmonic_bundle()
    suite_2_bhs_berezinian_and_weingarten()
    suite_3_deformed_tdc_audit()
    suite_4_plethysm_and_unitarity()
    suite_5_four_point_dictionary()
    suite_6_ssl_and_6pt()
    print(f"\nALL 6 VERIFICATION SUITES PASSED IN {time.time() - T_START:.2f}s (EXIT 0).")
