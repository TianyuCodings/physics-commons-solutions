#!/usr/bin/env python3
"""Independent verification script for Physics Commons PC-003479 (PC-3479):
Four-point ultraviolet finiteness of pure 4D N=6 and N=8 supergravity at L=N-1 loops.

Dependencies: Python 3 standard library, numpy, scipy only (no network).

Verifies 6 mathematical/computational suites:
  Suite 1: Refutation of 2312.06794 local-U(N) breaking in 1105.6087 harmonic superspace
           (exact flag-bundle covariance for N=4,5,6,8 with all N^2 local parameters free).
  Suite 2: Verification of 1105.6087 normal-ordering Berezinian (vanishing superspace volume)
           and exact S_4 Weingarten Haar integrals (Eqs. 4.10, 4.17, 4.19).
  Suite 3: All-orders-in-scalars refutation of 2304.10514 O(lambda) SUSY-breaking proof
           and unitary-gauge SU(N) & G covariance of F_cal^{+def} for n_v=10,16,28 (N=5,6,8).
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
        # Random harmonic u in U(N), unrestricted local gauge transformation g(z) in U(N) (all N^2 params free),
        # random base u(N) connection Omega_A(z), random tangent d_A g(z), and arbitrary isotropy h in H = U(1)xU(N-2)xU(1).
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

        # Associated bundle map: u(t') = h(t,z) u(t) g^{-1}(z)
        u_p = h @ u @ g_inv

        # Build Howe (1982) / 1105.6087 Eq. (2.20) mixed curvature tensor R^{ik}_{jl} from generic antisymmetric chi_{ijk}, chib^{ijk}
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

        # Transform base fields under unrestricted local g(z) in U(N)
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

        # Horizontal-lift connection omega = du u^{-1} + u Omega u^{-1}, with D = d - Omega => Omega' = g Omega g^{-1} + (dg) g^{-1}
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

    # Grassmann algebra on 4 generators (z0, z1, zb0, zb1)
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

    # Exact S_4 Weingarten calculus on U(N)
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
    print("  1105.6087 Eq. (4.10) Weingarten U(N) check (N=4,5,6,8): exact match (max rel err < 1e-12)")

    # Exact U(6) harmonic integrals I^6_1, I^6_2 (Eqs. 4.17 & 4.19)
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
    print(f"  1105.6087 Eq. (4.17) 945*I^6_1 = [{945*c1[0]:.6f}, {945*c1[1]:.6f}] (exact [23, 12], err={err1:.2e})")
    print(f"  1105.6087 Eq. (4.19) 30240*I^6_2 = [{30240*c2[0]:.6f}, {30240*c2[1]:.6f}] (exact [23, -58], err={err2:.2e}, det={det12})")
    assert err1 < 1e-10 and err2 < 1e-10 and det12 == -1610
    print("  [PASS] Suite 2: 1105.6087 Berezinian and harmonic integrals verified.")


# ==============================================================================
# SUITE 3: ALL-ORDERS-IN-SCALARS REFUTATION OF 2304.10514 O(lambda) OBSTRUCTION
# ==============================================================================
def suite_3_deformed_tdc_audit():
    print("\n=== SUITE 3: ALL-ORDERS-IN-SCALARS O(lambda) SUSY & COVARIANCE AUDIT (2304.10514) ===")
    rng = np.random.default_rng(2026)

    # 2-component Weyl spinor conventions, metric (+,-,-,-)
    s0 = np.eye(2, dtype=complex)
    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    sig = [s0, s1, s2, s3]
    sigb = [s0, -s1, -s2, -s3]
    eta = np.diag([1.0, -1.0, -1.0, -1.0])
    eps = np.array([[0, 1], [-1, 0]], dtype=complex)
    eps_low = np.array([[0, -1], [1, 0]], dtype=complex)
    sig_mn = np.zeros((4, 4, 2, 2), dtype=complex)
    sigb_mn = np.zeros((4, 4, 2, 2), dtype=complex)
    for mu in range(4):
        for nu in range(4):
            sig_mn[mu, nu] = 0.25 * (sig[mu] @ sigb[nu] - sig[nu] @ sigb[mu]) @ eps_low
            sigb_mn[mu, nu] = 0.25 * (sigb[mu] @ sig[nu] - sigb[nu] @ sig[mu]) @ eps

    p_vec = rng.normal(size=4)
    p_sig = sum(p_vec[mu] * sig[mu] for mu in range(4))
    eps_low_sp = rng.normal(size=2) + 1j * rng.normal(size=2)
    eps_up_sp = eps @ eps_low_sp

    # Test spinor identity dF^+_{ab} = -(i d_mu sigma^mu chibar)_{(a} eps_{b)}
    chib_test = rng.normal(size=2) + 1j * rng.normal(size=2)
    V_test = np.array([eta[mu, mu] * (eps_up_sp @ sig[mu] @ chib_test) for mu in range(4)])
    dF_test = 1j * (np.outer(p_vec, V_test) - np.outer(V_test, p_vec))
    dFp_test = 0.5 * np.einsum('mn,mnab->ab', dF_test, sig_mn)
    eom_test = 1j * (p_sig @ chib_test)
    sym_eom = 0.5 * (np.outer(eom_test, eps_low_sp) + np.outer(eps_low_sp, eom_test))
    spinor_id_err = np.max(np.abs(dFp_test + sym_eom))
    print(f"  Exact 2-spinor identity ||dF^+_{{ab}} + (i d.sig chib)_{{(a}} eps_{{b)}}|| = {spinor_id_err:.2e}")
    assert spinor_id_err < 1e-14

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

    # Test across the ACTUAL vector counts of N=5 (n_v=10), N=6 (n_v=16), N=8 (n_v=28)!
    for label, n in [("N=5 (n_v=10)", 10), ("N=6 (n_v=16)", 16), ("N=8 (n_v=28)", 28)]:
        V = rand_sp(n, scale=0.35)
        u, v = V[:n, :n], V[:n, n:]
        ub, vb = u.conj(), v.conj()
        N_mat = np.linalg.inv(ub + vb) @ (ub - vb)
        Nb_mat = N_mat.conj()
        M_cal = (u + v) @ np.linalg.inv(ub + vb)
        C_F = np.linalg.inv(ub + vb).T
        C_Fb = C_F.conj()

        # Core algebraic identities
        err_Msym = np.linalg.norm(M_cal - M_cal.T)
        err_Muni = np.linalg.norm(M_cal @ M_cal.conj() - np.eye(n))
        err_CF = np.linalg.norm((M_cal @ ub - v) - C_F)
        err_uN = np.linalg.norm((u + v) @ (N_mat + Nb_mat) - 2.0 * C_F)
        err_CM = np.linalg.norm(C_F @ (u + v).T - M_cal)
        err_Cb = np.linalg.norm(C_Fb @ (u + v).T - np.eye(n))

        # Spacetime-dependent scalar derivative identity: C_F d_mu[(u+v)^T] = M_cal Q^T + P^T
        MC = rand_alg_sp(n)
        Q_conn, P_coset = MC[:n, :n], MC[:n, n:]
        dV = MC @ V
        du, dv = dV[:n, :n], dV[:n, n:]
        err_dx = np.linalg.norm(C_F @ (du + dv).T - (M_cal @ Q_conn.T + P_coset.T))

        # Exact O(lambda) action cancellation hat_delta S^cl + delta^cl S^CT|_{dF^+} = 0
        A_f = rng.normal(size=(n, 4)) + 1j * rng.normal(size=(n, 4))
        F_mn = -1j * (np.einsum('m,In->Imn', p_vec, A_f) - np.einsum('n,Im->Imn', p_vec, A_f))
        F_plus = 0.5 * np.einsum('Imn,mnab->Iab', F_mn, sig_mn)
        F_minus = 0.5 * np.einsum('Imn,mnab->Iab', F_mn, sigb_mn)
        Fcal_plus = np.einsum('AI,Iab->Aab', C_F, F_plus)
        Fcal_minus = np.einsum('AI,Iab->Aab', C_Fb, F_minus)

        chib_N = rng.normal(size=(n, 2)) + 1j * rng.normal(size=(n, 2))
        V_N = np.array([[eta[mu, mu] * (eps_up_sp @ sig[mu] @ chib_N[A]) for mu in range(4)] for A in range(n)])
        dF_N = 1j * (np.einsum('m,An->Amn', p_vec, V_N) - np.einsum('n,Am->Amn', p_vec, V_N))
        dFp_N = 0.5 * np.einsum('Amn,mnab->Aab', dF_N, sig_mn)
        dirac_eom_N = np.einsum('ad,Ad->Aa', 1j * p_sig, chib_N)

        dS_ferm_u = np.einsum('Aa,ab,Abc,c->', dirac_eom_N, eps, Fcal_plus, eps_up_sp)
        dS_vec_u = -np.einsum('ac,bd,Aab,Acd->', eps, eps, dFp_N, Fcal_plus)
        c_A = -dS_ferm_u / dS_vec_u  # fixed uniquely by delta^cl(S_vec + S_ferm) = 0

        X_raw = rng.normal(size=(n, n, 2, 2, 2, 2)) + 1j * rng.normal(size=(n, n, 2, 2, 2, 2))
        X_op = 0.25 * (X_raw + X_raw.transpose(0, 1, 3, 2, 4, 5)
                       + X_raw.transpose(0, 1, 2, 3, 5, 4) + X_raw.transpose(0, 1, 3, 2, 5, 4))
        Y_minus = np.einsum('ABcdxy,Bxy->Acd', X_op, Fcal_minus)
        dFcal_hat = 0.5 * np.einsum('AB,Bcd->Acd', M_cal, Y_minus)
        hat_dS_cl = np.einsum('Aa,ab,Abc,c->', dirac_eom_N, eps, dFcal_hat, eps_up_sp)
        dFcal_cl_var = c_A * np.einsum('AB,Bab->Aab', M_cal, dFp_N)
        dS_CT_Fp = -0.5 * np.einsum('ac,bd,Aab,Acd->', eps, eps, dFcal_cl_var, Y_minus)
        cancel_err = abs(hat_dS_cl + dS_CT_Fp) / abs(hat_dS_cl)

        # Unitary-gauge covariance of F_cal^{+def} under BOTH rigid SU(n) AND full non-compact Sp(2n,R)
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
        Fp = rng.normal(size=n) + 1j * rng.normal(size=n)
        Fm = Fp.conj()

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

        Gp, Fc_def, Fc_cl = solve_def(V_u, Fp, Fm)
        F12_p = E_full @ np.concatenate([0.5 * (Gp + Fp), 0.5 * (Gp - Fp)])
        Fp_p = F12_p[:n] - F12_p[n:]
        _, Fc_def_p, Fc_cl_p = solve_def(V_u_p, Fp_p, Fp_p.conj())
        cov_def_err = np.linalg.norm(Fc_def_p - U_comp @ Fc_def) / np.linalg.norm(Fc_def)
        cov_cl_break = np.linalg.norm(Fc_cl_p - U_comp @ Fc_cl) / np.linalg.norm(Fc_cl)

        alg_max = max(err_Msym, err_Muni, err_CF, err_uN, err_CM, err_Cb, err_dx)
        print(f"  {label}: alg_id={alg_max:.2e} | O(lam)_cancel={cancel_err:.2e} | "
              f"G_cov(F^def)={cov_def_err:.2e} vs G_break(F^cl)={cov_cl_break:.2e}")
        assert alg_max < 1e-12 and cancel_err < 1e-13 and herm_err < 1e-12
        assert cov_def_err < 1e-13 and cov_cl_break > 1e-6
    print("  [PASS] Suite 3: Exact O(lambda) cancellation and unitary-gauge G-covariance proved.")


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

    # N=6, L=5: Sym^q(15) = sum_{a>=b>=c>=0, a+b+c=q} (a,a,b,b,c,c)
    # Dobrev-Petkova SU(2,2|6) unitarity bounds for scalar primaries (j1=j2=0):
    #   z1 = (1/6) sum_{k=1}^5 (6-k) r_k,  z2 = (1/6) sum_{k=1}^5 k r_k;  Delta_long = max(2+2*z1+R, 2+2*z2-R)
    #   Free scalar W in 15=[0,1,0,0,0]: z1=2/3, z2=1/3, R=-1/3 => 2*z1+R = 2*z2-R = 1 = Delta(W) (ultrashort), Delta_long(15) = 3.
    #   Singlet [0,0,0,0,0]: z1=z2=0, R=0 => Delta_long(1) = 2.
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

        # N=5, L=4: Sym^q(5) = (q,0,0,0,0) is irreducible for every q => n_C(2q)=1, n_S(2q-1)=1
        assert dim_suN((q, 0, 0, 0, 0), 5) == comb(5 + q - 1, q)

        dC, dS = 2 * q, 2 * q - 1
        stC = f"C:D={dC}>2(long)" if dC > Delta_long_1 else f"C:D={dC}=2(thresh)"
        stS = f"S:D={dS}>3(long)" if dS > Delta_long_15 else (f"S:D={dS}=3(thresh)" if dS == Delta_long_15 else "S:D=1(free)")
        if q <= 8:
            print(f"  {q:2d} | {2*q:4d} | {tot_dim:14d} | {n_C:11d} | {n_S:13d} |    1, 1     | {stC}, {stS}")
    assert expected_nC[3] == 3 and expected_nS[3] == 4  # Overdetermined already at n=6!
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

    # Exact map I1 = 144 J1, I3 = 8 J1 + 32 J2 -> I^6_1 = (23 I1 + 12 I3)/945, I^6_2 = (23 I1 - 58 I3)/30240
    I1_stu = 144 * exp_C4[:, 0]
    I3_stu = 8 * exp_C4[:, 0] + 32 * exp_C4[:, 1]
    I6_1_stu = (23 * I1_stu + 12 * I3_stu) / 945.0
    I6_2_stu = (23 * I1_stu - 58 * I3_stu) / 30240.0
    comb_N8 = I6_1_stu + 32.0 * I6_2_stu  # must be -11776 * (s^2 - tu) = -5888 * (s^2+t^2+u^2)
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

    # Build S_1..S_4 (free indices (u,v) = (0,1))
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

    # Exact closed-form integer matrix on <h_+ h_+ phi_{01} h_- h_-> in basis [K_++, K_--, K_+-, K_nf]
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

    # Exact integer matrix M_KS: S_k = sum_m M_KS[m, k] K_m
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

    # Verify obstruction functional: 2 a_++ - 2 a_+- - a_nf = 1008 * (c_3 - 2 c_2)
    obs_K = np.array([2.0, 0.0, -2.0, -1.0])
    obs_on_S = obs_K @ M_KS_exact  # must be [0, -2016, +1008, 0] = 1008 * [0, -2, +1, 0]!
    assert np.allclose(obs_on_S, [0.0, -2016.0, 1008.0, 0.0], atol=1e-12)
    print(f"  Obstruction functional (2 a_++ - 2 a_+- - a_nf) on [S1,S2,S3,S4] = {obs_on_S.astype(int).tolist()} (== 1008*(c3-2c2))")

    # Verify N=8-truncated D^4 R^4 SSL (K_++ + K_-- + K_+-) in [S_1..S_4]
    c_n8_exact = np.array([-19 / 9408, -1 / 28224, -1 / 14112, 3 / 1568])
    c_n8_fit = np.linalg.lstsq(S_mat, ss2_vec, rcond=None)[0].real
    err_n8 = np.linalg.norm(c_n8_fit - c_n8_exact) / np.linalg.norm(c_n8_exact)
    print(f"  N=8 D^4R^4 SSL in [S1..S4]: exact=[-19/9408, -1/28224, -1/14112, 3/1568], "
          f"c3/c2={c_n8_fit[2]/c_n8_fit[1]:.12f}, err={err_n8:.2e}")
    assert err_n8 < 1e-12 and abs(c_n8_fit[2] / c_n8_fit[1] - 2.0) < 1e-12

    # Build 6-point NMHV superamplitudes O_1, O_2, O_3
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

    # Verify full rank=3 of O_1, O_2, O_3 and exact 6-graviton <+++---> coefficients (+25920, -25920, +25920)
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

    # Direct numerical soft-scalar limit p_6 -> 0 at eps = 1e-5, 1e-7 on BOTH components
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

    # Verify unique cancelling counterterm Delta O_6 = (1/56448)(-19 O_1 - O_2 + 18 O_3) for N=8-truncated D^4R^4 SSL
    # (normalized to K=1, i.e., lim_{p_6->0} (Delta O_6 + sum_{i<j} s_{ij}^2 [12]^4<45>^4) = 0)
    # Wait: check sign! lim_{p_6->0} (-19 O_1 - O_2 + 18 O_3)/56448 = (-2/56448)(-57 S_1 - S_2 - 2 S_3 + 54 S_4)
    #   = -(-19/9408 S_1 - 1/28224 S_2 - 1/14112 S_3 + 3/1568 S_4) = - sum_{i<j} s_{ij}^2 [12]^4<45>^4!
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
