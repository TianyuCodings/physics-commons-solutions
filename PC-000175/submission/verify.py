#!/usr/bin/env python3
"""
Self-contained verification script for PC-000175 (PC-175):
Nonperturbative ultraviolet fate of Standard Model hypercharge.

Verifies every algebraic identity, representation-theoretic bound, null-cone
polynomial isomorphism, Wick/Poincare factorization step, nonperturbative
spectral bound (for the physical effective charge s D_T(s)), exact 1-loop
MS-bar -> Gell-Mann-Low scheme-matching audit, perturbative logistic
illustrations, and Standard Model chiral anomaly cancellation reported in
SOLUTION.md and CHANGES.md.

Dependencies: Python 3 standard library, numpy, scipy only (no network calls).
"""

import math
import time
from fractions import Fraction
from itertools import combinations_with_replacement, permutations

import numpy as np
from scipy import integrate
from scipy.special import gamma as sp_gamma


def banner(title: str) -> None:
    print(f"\n{'=' * 76}")
    print(f"  {title}")
    print(f"{'=' * 76}")


# =============================================================================
# MODULE 1: Theorem 1 — Universal Scale-Invariant 4D Kallen-Lehmann Bounds
# =============================================================================

def spin_matrices(j: float):
    """Return SU(2) generators (Jx, Jy, Jz, Jp, Jm) for spin j (dim = 2j+1)."""
    dim = int(round(2 * j + 1))
    ms = np.array([j - idx for idx in range(dim)], dtype=np.complex128)
    Jz = np.diag(ms)
    Jp = np.zeros((dim, dim), dtype=np.complex128)
    for idx in range(1, dim):
        m = ms[idx].real
        Jp[idx - 1, idx] = math.sqrt((j - m) * (j + m + 1.0))
    Jm = Jp.conj().T
    Jx = 0.5 * (Jp + Jm)
    Jy = -0.5j * (Jp - Jm)
    return Jx, Jy, Jz, Jp, Jm


def sl2c_rep(j1: float, j2: float):
    """
    Construct SL(2, C) generators on (j1, j2) in the basis
    D^{(j1, j2)}(g) = Sym^{2j1}(g) (x) Sym^{2j2}((g^dag)^{-1}):
      - SU(2) rotations: J_i = A_i + B_i (Hermitian, unitary action)
      - Boosts: i K_i = A_i - B_i (Hermitian, positive boost action)
      - ISO(2) stabilizer of p_0 = (1,0,0,1): X_1 = A_+ - B_-, X_2 = i(A_+ + B_-)
    """
    Ax, Ay, Az, Ap, Am = spin_matrices(j1)
    Bx, By, Bz, Bp, Bm = spin_matrices(j2)
    I1 = np.eye(Ax.shape[0], dtype=np.complex128)
    I2 = np.eye(Bx.shape[0], dtype=np.complex128)
    A = [np.kron(M, I2) for M in (Ax, Ay, Az, Ap, Am)]
    B = [np.kron(I1, M) for M in (Bx, By, Bz, Bp, Bm)]
    return A, B


def verify_module_1():
    banner("MODULE 1: Theorem 1 — Scale-Invariant 4D Kallen-Lehmann Unitarity Bounds")

    # 1A. Invariant hyperboloid volume V(sigma^2) on K = {M <= p^0 <= 2M}
    v_min_exact = math.pi * (2.0 * math.sqrt(3.0) - math.log(2.0 + math.sqrt(3.0)))
    v_max_exact = 3.0 * math.pi
    v_min_quad, _ = integrate.quad(lambda E: 2.0 * math.pi * math.sqrt(E * E - 1.0), 1.0, 2.0)
    v_max_quad, _ = integrate.quad(lambda E: 2.0 * math.pi * E, 1.0, 2.0)
    assert abs(v_min_quad - v_min_exact) < 1e-12
    assert abs(v_max_quad - v_max_exact) < 1e-12

    sig2_grid = np.linspace(0.0, 1.0, 21)
    v_vals = [
        integrate.quad(lambda E: 2.0 * math.pi * math.sqrt(max(0.0, E * E - s2)), 1.0, 2.0)[0]
        for s2 in sig2_grid
    ]
    assert all(v_vals[i] >= v_vals[i + 1] - 1e-12 for i in range(len(v_vals) - 1))
    assert abs(v_vals[0] - v_max_exact) < 1e-12 and abs(v_vals[-1] - v_min_exact) < 1e-12
    print(f"  V(M^2)/M^2 = pi*(2*sqrt(3) - ln(2+sqrt(3))) = {v_min_exact:.12f} (quad err {abs(v_min_quad - v_min_exact):.2e})")
    print(f"  V(0)/M^2   = 3*pi                           = {v_max_exact:.12f} (quad err {abs(v_max_quad - v_max_exact):.2e})")

    # 1B. Check ALL nontrivial irreducible (j1, j2) with 0 < j1 + j2 <= 3
    reps = []
    for two_j1 in range(0, 7):
        for two_j2 in range(0, 7):
            if 0 < two_j1 + two_j2 <= 6:
                reps.append((two_j1 / 2.0, two_j2 / 2.0))

    max_cg_err = 0.0
    max_bw_err = 0.0
    max_comm_err = 0.0
    min_trace_margin = float("inf")
    rng = np.random.default_rng(20261228)

    print(f"  Testing {len(reps)} irreducible SL(2,C) representations with 0 < j1+j2 <= 3:")
    key_table = []
    for j1, j2 in reps:
        two_j1, two_j2 = int(round(2 * j1)), int(round(2 * j2))
        (Ax, Ay, Az, Ap, Am), (Bx, By, Bz, Bp, Bm) = sl2c_rep(j1, j2)
        dim = Ax.shape[0]
        assert dim == (two_j1 + 1) * (two_j2 + 1)

        max_comm_err = max(
            max_comm_err,
            np.linalg.norm(Ax @ Ay - Ay @ Ax - 1j * Az),
            np.linalg.norm(Bx @ By - By @ Bx - 1j * Bz),
            np.linalg.norm(Ax @ Bx - Bx @ Ax),
        )

        # ISO(2) nilpotent generators X1 = A_+ - B_-, X2 = i(A_+ + B_-)
        X1 = Ap - Bm
        X2 = 1j * (Ap + Bm)
        max_comm_err = max(max_comm_err, np.linalg.norm(X1 @ X2 - X2 @ X1))

        nil_ord = two_j1 + two_j2 + 1
        assert np.linalg.norm(np.linalg.matrix_power(X1, nil_ord)) < 1e-10
        assert np.linalg.norm(np.linalg.matrix_power(X2, nil_ord)) < 1e-10

        stacked = np.vstack([X1, X2])
        _, svals, vh = np.linalg.svd(stacked)
        null_dim = int(np.sum(svals < 1e-10))
        assert null_dim == 1, f"({j1},{j2}): expected null_dim=1, got {null_dim}"
        v_max = vh[-1].conj()
        expected_idx = two_j2
        assert abs(abs(v_max[expected_idx]) - 1.0) < 1e-12

        bw_op = 2.0 * (Az - Bz)
        bw = float(np.real(v_max.conj() @ bw_op @ v_max))
        max_bw_err = max(max_bw_err, abs(bw - 2.0 * (j1 + j2)))

        Jx, Jy, Jz = Ax + Bx, Ay + By, Az + Bz
        J2 = Jx @ Jx + Jy @ Jy + Jz @ Jz
        s_min = abs(j1 - j2)
        n_spins = int(round(j1 + j2 - s_min)) + 1
        s_list = [s_min + n for n in range(n_spins)]
        c_sum = 0.0
        c_dict = {}

        for s in s_list:
            Pi_s = np.eye(dim, dtype=np.complex128)
            for s2 in s_list:
                if abs(s2 - s) > 1e-9:
                    Pi_s = Pi_s @ (J2 - s2 * (s2 + 1.0) * np.eye(dim)) / (s * (s + 1.0) - s2 * (s2 + 1.0))
            assert np.linalg.norm(Pi_s @ Pi_s - Pi_s) < 1e-10
            assert np.linalg.norm(Pi_s - Pi_s.conj().T) < 1e-10
            assert abs(np.real(np.trace(Pi_s)) - (2.0 * s + 1.0)) < 1e-10

            c_num = float(np.real(v_max.conj() @ Pi_s @ v_max))
            c_exact = (
                int(round(2 * s + 1))
                * math.factorial(two_j1)
                * math.factorial(two_j2)
                / (
                    math.factorial(int(round(j1 + j2 - s)))
                    * math.factorial(int(round(j1 + j2 + s + 1)))
                )
            )
            assert c_exact > 0.0
            max_cg_err = max(max_cg_err, abs(c_num - c_exact))
            c_sum += c_exact
            c_dict[s] = c_exact

            for eta in (0.5, 1.2, 2.0):
                diag_boost = np.exp(eta * np.real(np.diag(Az - Bz)))
                B_mat = np.diag(diag_boost)
                Pi_boost = B_mat @ Pi_s @ B_mat
                eigs = np.linalg.eigvalsh(0.5 * (Pi_boost + Pi_boost.conj().T))
                assert eigs[0] >= -1e-10
                tr_boost = float(np.real(np.trace(Pi_boost)))
                lb = c_exact * math.exp(2.0 * (j1 + j2) * eta)
                margin = (tr_boost - lb) / lb
                min_trace_margin = min(min_trace_margin, margin)
                assert tr_boost >= lb - 1e-10 * lb

        assert abs(c_sum - 1.0) < 1e-12
        if (j1, j2) in [(0.5, 0.0), (0.5, 0.5), (1.0, 0.0), (0.5, 1.5), (1.0, 1.0), (1.5, 1.5)]:
            key_table.append((j1, j2, dim, j1 + j2 + 1.0, c_dict))

    assert max_comm_err < 1e-12
    assert max_bw_err < 1e-12
    assert max_cg_err < 1e-11
    print(f"  All {len(reps)} reps verified: max algebra err = {max_comm_err:.2e}, max boost-wt err = {max_bw_err:.2e}, max CG err = {max_cg_err:.2e}")
    print(f"  Min relative boosted-trace excess (Tr Pi^(s) - LB)/LB = {min_trace_margin:.6e} (>= 0)")
    print("  Key representation summary:")
    for j1, j2, dim, dmin, c_dict in key_table:
        c_str = ", ".join(f"s={s:g}:{val:.6f}" for s, val in c_dict.items())
        print(f"    ({j1:g}, {j2:g}) dim={dim:2d}  Re(Delta)_min={dmin:g}  c_(j1,j2,s)=[{c_str}]")

    # 1C. Verify massless (1,0) Maxwell null-state identity p^(a ad) M_(ab, gd dd) = 0 on p^2 = 0
    sigma = [
        np.eye(2, dtype=np.complex128),
        np.array([[0, 1], [1, 0]], dtype=np.complex128),
        np.array([[0, -1j], [1j, 0]], dtype=np.complex128),
        np.array([[1, 0], [0, -1]], dtype=np.complex128),
    ]
    eps = np.array([[0, 1], [-1, 0]], dtype=np.complex128)
    max_maxwell_err = 0.0
    for _ in range(20):
        vec = rng.normal(size=3)
        p0 = float(np.linalg.norm(vec))
        p_mat = p0 * sigma[0] + vec[0] * sigma[1] + vec[1] * sigma[2] + vec[2] * sigma[3]
        p_up = eps @ p_mat @ eps.T
        for ad in range(2):
            for b in range(2):
                for gd in range(2):
                    for dd in range(2):
                        val = sum(
                            p_up[a, ad] * (p_mat[a, gd] * p_mat[b, dd] + p_mat[b, gd] * p_mat[a, dd])
                            for a in range(2)
                        )
                        max_maxwell_err = max(max_maxwell_err, abs(val))
    assert max_maxwell_err < 1e-13
    print(f"  Massless (1,0) Maxwell null-state identity p^(a ad) M_(ab,gd dd) = 0: max err = {max_maxwell_err:.2e}")

    # 1D. Verify complex-Delta phase cancellation lambda^Delta * lambda^{Delta^*} = lambda^{2 Re Delta}
    # and 2x2 Jordan-block impossibility at saturation (Re Delta = j1+j2+1) and at Delta = 0 for (0,0):
    # e^{tau N} Z e^{tau N^dag} = Z for all tau with N = [[0,1],[0,0]], Z >= 0 => Z_22 = 0
    for lam_t, delta_c in ((2.3, 1.0 + 0.7j), (0.6, 2.0 - 1.3j)):
        assert abs((lam_t ** delta_c) * (lam_t ** np.conj(delta_c)) - (lam_t ** (2.0 * delta_c.real))) < 1e-14
    N_jb = np.array([[0.0, 1.0], [0.0, 0.0]])
    for z22 in (0.1, 1.0):
        Z_test = np.array([[2.0, 0.3], [0.3, z22]])
        M_p = (np.eye(2) + N_jb) @ Z_test @ (np.eye(2) + N_jb.T)
        M_m = (np.eye(2) - N_jb) @ Z_test @ (np.eye(2) - N_jb.T)
        quad_coeff = 0.5 * (M_p[0, 0] + M_m[0, 0]) - Z_test[0, 0]
        assert abs(quad_coeff - z22) < 1e-14
    print("  Complex-Delta phase cancellation & dilatation Jordan-block obstruction at saturation (Z_vv = 0): VERIFIED.")
    return {"n_reps": len(reps), "v_min": v_min_exact, "v_max": v_max_exact}


# =============================================================================
# MODULE 2: Theorem 2 — Maxwell Null-Cone Polynomial Isomorphism & Positivity
# =============================================================================

def verify_module_2():
    banner("MODULE 2: Theorem 2 — Maxwell Null-Cone Polynomial Isomorphism & T^(1) Positivity")

    rng = np.random.default_rng(175)
    eta = np.diag([-1.0, 1.0, 1.0, 1.0])
    pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    pair_idx = {p: i for i, p in enumerate(pairs)}
    triples = [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)]

    eps4 = np.zeros((4, 4, 4, 4))
    for perm in permutations(range(4)):
        inv = sum(1 for i in range(4) for j in range(i + 1, 4) if perm[i] > perm[j])
        eps4[perm] = 1.0 if inv % 2 == 0 else -1.0

    max_dual_id_err = 0.0
    min_T1_eig = float("inf")
    min_Tt1_eig = float("inf")
    for _ in range(50):
        vec = rng.normal(size=3)
        sigma = rng.uniform(0.0, 2.0)
        p0 = math.sqrt(float(np.dot(vec, vec)) + sigma * sigma)
        p_up = np.array([p0, vec[0], vec[1], vec[2]])
        p_low = eta @ p_up
        p2 = float(p_up @ p_low)

        T1_4 = np.zeros((4, 4, 4, 4))
        T2_4 = np.zeros((4, 4, 4, 4))
        for m in range(4):
            for n in range(4):
                for r in range(4):
                    for s in range(4):
                        T1_4[m, n, r, s] = (
                            p_low[m] * p_low[r] * eta[n, s]
                            - p_low[m] * p_low[s] * eta[n, r]
                            - p_low[n] * p_low[r] * eta[m, s]
                            + p_low[n] * p_low[s] * eta[m, r]
                        )
                        T2_4[m, n, r, s] = eta[m, r] * eta[n, s] - eta[m, s] * eta[n, r]
        T1_up = np.einsum("ai,bj,gk,dl,ijkl->abgd", eta, eta, eta, eta, T1_4)
        Tt1_4 = 0.25 * np.einsum("mnab,rsgd,abgd->mnrs", eps4, eps4, T1_up)

        max_dual_id_err = max(max_dual_id_err, float(np.max(np.abs((T1_4 - Tt1_4) - p2 * T2_4))))

        M1 = np.array([[T1_4[m, n, r, s] for (r, s) in pairs] for (m, n) in pairs])
        Mt1 = np.array([[Tt1_4[m, n, r, s] for (r, s) in pairs] for (m, n) in pairs])
        min_T1_eig = min(min_T1_eig, float(np.min(np.linalg.eigvalsh(M1))))
        min_Tt1_eig = min(min_Tt1_eig, float(np.min(np.linalg.eigvalsh(Mt1))))

    assert max_dual_id_err < 1e-12
    assert min_T1_eig >= -1e-12 and min_Tt1_eig >= -1e-12
    print(f"  Identity T^(1) - Ttilde^(1) = p^2 T^(2): max err = {max_dual_id_err:.2e}")
    print(f"  Min 6x6 eigenvalues over 50 momenta in Vbar_+: T^(1)={min_T1_eig:.2e}, Ttilde^(1)={min_Tt1_eig:.2e} (>= 0)")

    # 2B. Exact Maxwell null-cone polynomial isomorphism for degrees d = 0..5
    N_pts = 900
    v = rng.normal(size=(N_pts, 3))
    v = v / np.linalg.norm(v, axis=1, keepdims=True) * rng.uniform(0.6, 1.8, size=(N_pts, 1))
    P_pts = np.hstack([np.linalg.norm(v, axis=1, keepdims=True), v])

    def monomials(d):
        return list(combinations_with_replacement(range(4), d))

    def eval_monomials(pts, mons):
        M = np.ones((pts.shape[0], len(mons)))
        for j, m in enumerate(mons):
            for idx in m:
                M[:, j] *= pts[:, idx]
        return M

    results_d = []
    print("  Degree d | dim(poly mod p^2) | dim(P_d^Max) | 2(d-1)(d+1) | dim(span [F, d^k F]) | subspace residual")
    for d in range(0, 6):
        mons = monomials(d)
        Phi = eval_monomials(P_pts, mons)
        U, s, _ = np.linalg.svd(Phi, full_matrices=False)
        r_poly = int(np.sum(s > 1e-9))
        assert r_poly == (d + 1) ** 2
        B = U[:, :r_poly]

        n_vars = 6 * r_poly
        n_check = min(N_pts, max(250, 8 * n_vars))
        p_up = P_pts[:n_check]
        p_low = p_up @ eta
        B_sub = B[:n_check]

        A_eq = np.zeros((8 * n_check, n_vars))
        for nu in range(4):
            for mu in range(4):
                if mu == nu:
                    continue
                c_idx = pair_idx[(mu, nu)] if mu < nu else pair_idx[(nu, mu)]
                sgn = 1.0 if mu < nu else -1.0
                A_eq[nu * n_check : (nu + 1) * n_check, c_idx * r_poly : (c_idx + 1) * r_poly] += (
                    sgn * p_up[:, mu : mu + 1] * B_sub
                )
        for ti, (l, m, n) in enumerate(triples):
            for a, b, c in ((l, m, n), (m, n, l), (n, l, m)):
                c_idx = pair_idx[(b, c)] if b < c else pair_idx[(c, b)]
                sgn = 1.0 if b < c else -1.0
                A_eq[(4 + ti) * n_check : (5 + ti) * n_check, c_idx * r_poly : (c_idx + 1) * r_poly] += (
                    sgn * p_low[:, a : a + 1] * B_sub
                )

        _, s_eq, Vt_eq = np.linalg.svd(A_eq, full_matrices=False)
        dim_sol = int(np.sum(s_eq < 1e-8))
        expected = 0 if d < 2 else 2 * (d - 1) * (d + 1)
        assert dim_sol == expected

        if dim_sol > 0:
            V_null = Vt_eq[-dim_sol:].T
            Sol_eval = np.zeros((6 * n_check, dim_sol))
            for c_idx in range(6):
                Sol_eval[c_idx * n_check : (c_idx + 1) * n_check, :] = (
                    B_sub @ V_null[c_idx * r_poly : (c_idx + 1) * r_poly, :]
                )
            Q_sol, _ = np.linalg.qr(Sol_eval)

        if d < 2:
            dim_span = 0
            subspace_res = 0.0
        else:
            k = d - 2
            mons_k = monomials(k)
            Phi_k = eval_monomials(p_up, mons_k)
            cols = []
            for r, s_i in pairs:
                T_col = np.zeros((6, n_check))
                for mn_idx, (m, n) in enumerate(pairs):
                    T_col[mn_idx] = (
                        p_low[:, m] * p_low[:, r] * eta[n, s_i]
                        - p_low[:, m] * p_low[:, s_i] * eta[n, r]
                        - p_low[:, n] * p_low[:, r] * eta[m, s_i]
                        + p_low[:, n] * p_low[:, s_i] * eta[m, r]
                    )
                for mk_idx in range(len(mons_k)):
                    cols.append((T_col * Phi_k[:, mk_idx]).reshape(-1))
            M_span = np.column_stack(cols)
            U_sp, s_sp, _ = np.linalg.svd(M_span, full_matrices=False)
            dim_span = int(np.sum(s_sp > 1e-8))
            assert dim_span == expected
            Q_sp = U_sp[:, :dim_span]
            subspace_res = float(np.linalg.norm(Q_sp - Q_sol @ (Q_sol.T @ Q_sp)))
            assert subspace_res < 1e-10

        results_d.append((d, r_poly, dim_sol, dim_span, subspace_res))
        print(f"    {d:2d}     |        {r_poly:3d}        |     {dim_sol:3d}      |     {expected:3d}     |         {dim_span:3d}          |  {subspace_res:.2e}")

    print("  Exact null-cone polynomial isomorphism VERIFIED for all d = 0..5.")
    return results_d


# =============================================================================
# MODULE 3: Theorem 3 — Wick Leibniz Rule, Poincare Lemma, Multi-Maxwell Jacobi
# =============================================================================

def verify_module_3():
    banner("MODULE 3: Theorem 3 — Wick Leibniz, Poincare Factorization & Multi-Maxwell Jacobi")

    # 3A. Exact Wick Leibniz rule in a truncated bosonic Fock space
    N_cut = 10
    a1 = np.zeros((N_cut, N_cut), dtype=np.complex128)
    for n in range(1, N_cut):
        a1[n - 1, n] = math.sqrt(n)
    a1d = a1.conj().T
    I1 = np.eye(N_cut, dtype=np.complex128)
    a = np.kron(a1, I1)
    ad = np.kron(a1d, I1)
    b = np.kron(I1, a1)
    bd = np.kron(I1, a1d)

    alpha1, beta1, alpha2, beta2 = 1.7, 0.6, 0.9, 1.3
    c_val = alpha1 * beta2 - beta1 * alpha2
    F_plus, F_minus = beta1 * bd, alpha1 * a
    z_plus, z_minus = beta2 * ad, alpha2 * b
    F_op = F_plus + F_minus
    z_op = z_plus + z_minus

    keep = [i * N_cut + j for i in range(N_cut) for j in range(N_cut) if i + j <= 4]

    def wick_z_power(m: int):
        res = np.zeros_like(z_op)
        for r in range(m + 1):
            res += math.comb(m, r) * (np.linalg.matrix_power(z_plus, r) @ np.linalg.matrix_power(z_minus, m - r))
        return res

    max_leibniz_err = 0.0
    for m in range(1, 5):
        zm = wick_z_power(m)
        zm1 = wick_z_power(m - 1)
        lhs = F_op @ zm - zm @ F_op
        rhs = m * c_val * zm1
        err = np.linalg.norm((lhs - rhs)[np.ix_(keep, keep)])
        max_leibniz_err = max(max_leibniz_err, float(err))
    assert max_leibniz_err < 1e-13
    print(f"  Exact Wick Leibniz rule [F, :z^m:] = m*[F,z]*:z^(m-1): (m=1..4): max err = {max_leibniz_err:.2e}")

    # 3B. Algebraic Poincare lemma reconstruction on multi-variable polynomials in (z_A, zbar_B) (x) A_X
    rng = np.random.default_rng(314159)
    terms = {}
    for n1 in range(3):
        for n2 in range(3):
            for m1 in range(3):
                for m2 in range(3):
                    tot = n1 + n2 + m1 + m2
                    if 1 <= tot <= 4:
                        M = rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))
                        terms[(n1, n2, m1, m2)] = 0.5 * (M + M.conj().T)

    partials = [{} for _ in range(4)]
    for exp_tup, coeff in terms.items():
        for k in range(4):
            if exp_tup[k] > 0:
                new_exp = list(exp_tup)
                new_exp[k] -= 1
                partials[k][tuple(new_exp)] = exp_tup[k] * coeff

    max_jacobi_err = 0.0
    for j in range(4):
        for k in range(j + 1, 4):
            all_keys = set()
            for e in partials[j]:
                if e[k] > 0:
                    ne = list(e); ne[k] -= 1; all_keys.add(tuple(ne))
            for e in partials[k]:
                if e[j] > 0:
                    ne = list(e); ne[j] -= 1; all_keys.add(tuple(ne))
            for ne in all_keys:
                ej = list(ne); ej[k] += 1; ej = tuple(ej)
                ek = list(ne); ek[j] += 1; ek = tuple(ek)
                dj = ej[k] * partials[j].get(ej, np.zeros((3, 3)))
                dk = ek[j] * partials[k].get(ek, np.zeros((3, 3)))
                max_jacobi_err = max(max_jacobi_err, float(np.linalg.norm(dj - dk)))
    assert max_jacobi_err < 1e-14

    Q_rec = {}
    for k in range(4):
        for e, coeff in partials[k].items():
            m = sum(e) + 1
            new_e = list(e); new_e[k] += 1; new_e = tuple(new_e)
            Q_rec[new_e] = Q_rec.get(new_e, np.zeros((3, 3), dtype=np.complex128)) + coeff / m

    max_poincare_err = max(
        float(np.linalg.norm(Q_rec.get(e, np.zeros((3, 3))) - terms.get(e, np.zeros((3, 3)))))
        for e in set(Q_rec) | set(terms)
    )
    assert max_poincare_err < 1e-14
    print(f"  Algebraic Poincare-lemma reconstruction (4 vars, deg<=4, A_X=M_3(C)): Jacobi err = {max_jacobi_err:.2e}, recon err = {max_poincare_err:.2e}")

    # 3C. Genuine r=3 Multi-Maxwell Jacobi test, 3-mode Fock reconstruction, 6-pt Wick factorization & Pythagoras
    # (i) Dotted-spinor index-raising symmetry: A_{rs} B^{rs} = +A^{rs} B_{rs} via antisymmetric eps^{rr'}
    eps2 = np.array([[0.0, 1.0], [-1.0, 0.0]], dtype=np.complex128)
    max_spinor_sym_err = 0.0
    for _ in range(20):
        A_r = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
        B_r = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
        A_dot = 0.5 * (A_r + A_r.T)
        B_dot = 0.5 * (B_r + B_r.T)
        A_up = eps2 @ A_dot @ eps2.T
        B_up = eps2 @ B_dot @ eps2.T
        max_spinor_sym_err = max(max_spinor_sym_err, float(abs(np.sum(A_dot * B_up) - np.sum(A_up * B_dot))))
    assert max_spinor_sym_err < 1e-14

    # (ii) Jacobi defect [F^(a)(p1), [F^(b)(p2), O]] - [F^(b)(p2), [F^(a)(p1), O]] = (kappa_{ba} - kappa_{ab}) S
    lam1 = np.array([1.2 + 0.3j, -0.7 + 0.5j], dtype=np.complex128)
    tlam1 = np.array([0.8 - 0.4j, 1.1 + 0.2j], dtype=np.complex128)
    lam2 = np.array([-0.5 + 0.9j, 1.3 - 0.1j], dtype=np.complex128)
    tlam2 = np.array([1.0 + 0.6j, -0.9 + 0.3j], dtype=np.complex128)
    K1 = np.einsum("a,b,g,d->abgd", lam1, lam1, tlam1, tlam1)
    K2 = np.einsum("m,n,g,d->mngd", lam2, lam2, tlam2, tlam2)
    K1_up = np.einsum("gr,ds,abrs->abgd", eps2, eps2, K1)
    K2_up = np.einsum("gr,ds,mnrs->mngd", eps2, eps2, K2)
    S_12 = np.einsum("mngd,abgd->abmn", K2, K1_up)
    S_21 = np.einsum("abgd,mngd->abmn", K1, K2_up)
    assert np.linalg.norm(S_12) > 1.0 and np.linalg.norm(S_12 - S_21) < 1e-14

    def jacobi_defect(Kmat):
        t1 = Kmat.T[:, :, None, None, None, None] * S_12[None, None, :, :, :, :]
        t2 = Kmat[:, :, None, None, None, None] * S_21[None, None, :, :, :, :]
        return t1 - t2

    kappa_raw = rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))
    kappa = 0.5 * (kappa_raw + kappa_raw.T)
    kappa_anti = 0.5 * (kappa_raw - kappa_raw.T)
    J_raw = jacobi_defect(kappa_raw)
    J_raw_exp = (kappa_raw.T - kappa_raw)[:, :, None, None, None, None] * S_12[None, None, :, :, :, :]
    err_jacobi_formula = float(np.linalg.norm(J_raw - J_raw_exp))
    norm_J_raw = float(np.linalg.norm(J_raw))
    norm_J_anti = float(np.linalg.norm(jacobi_defect(kappa_anti)))
    err_J_sym = float(np.linalg.norm(jacobi_defect(kappa)))
    assert err_jacobi_formula < 1e-13 and norm_J_raw > 1.0 and norm_J_anti > 1.0 and err_J_sym < 1e-13

    # (iii) Explicit 3-species (6-mode, 210-dim total-occ <= 4) Fock-space verification of Q_Max:
    #       [F^(a), Q_Max] = sum_b kappa_{ab} K^(0) Fbar^(b) and Hilbert-Schmidt norm ||Q_Max|0>||^2
    fock_states = []
    for n0 in range(5):
        for m0 in range(5 - n0):
            for n1 in range(5 - n0 - m0):
                for m1 in range(5 - n0 - m0 - n1):
                    for n2 in range(5 - n0 - m0 - n1 - m1):
                        for m2 in range(5 - n0 - m0 - n1 - m1 - n2):
                            fock_states.append((n0, m0, n1, m1, n2, m2))
    dim3 = len(fock_states)
    assert dim3 == math.comb(6 + 4, 4)  # 210 states
    idx_map = {st: i for i, st in enumerate(fock_states)}
    keep3 = [i for i, st in enumerate(fock_states) if sum(st) <= 1]  # 7 states (vac + 6 single-photon)
    assert len(keep3) == 7

    ann_ops = []
    cre_ops = []
    for mode in range(6):
        op_a = np.zeros((dim3, dim3), dtype=np.complex128)
        for j, st in enumerate(fock_states):
            if st[mode] > 0:
                dst = list(st)
                dst[mode] -= 1
                op_a[idx_map[tuple(dst)], j] = math.sqrt(st[mode])
        ann_ops.append(op_a)
        cre_ops.append(op_a.conj().T)

    c_ann = [ann_ops[2 * a] for a in range(3)]
    c_dag = [cre_ops[2 * a] for a in range(3)]
    d_ann = [ann_ops[2 * a + 1] for a in range(3)]
    d_dag = [cre_ops[2 * a + 1] for a in range(3)]

    a1_c, b1_c = 1.4 + 0.2j, 0.5 - 0.1j
    a2_c, b2_c = 1.1 - 0.3j, 0.4 + 0.2j
    K0_val = a1_c * np.conj(a2_c) - b1_c * np.conj(b2_c)
    assert abs(K0_val) > 1.0

    F_x = [a1_c * c_ann[a] + b1_c * d_dag[a] for a in range(3)]
    Fbar_p = [np.conj(a2_c) * c_dag[a] for a in range(3)]
    Fbar_m = [np.conj(b2_c) * d_ann[a] for a in range(3)]
    Fbar_0 = [Fbar_p[a] + Fbar_m[a] for a in range(3)]

    # Verify c-number Maxwell commutation relations on keep3
    for a in range(3):
        for b in range(3):
            assert np.linalg.norm((F_x[a] @ F_x[b] - F_x[b] @ F_x[a])[:, keep3]) < 1e-14
            assert np.linalg.norm((Fbar_0[a] @ Fbar_0[b] - Fbar_0[b] @ Fbar_0[a])[:, keep3]) < 1e-14
            exp_comm = (K0_val if a == b else 0.0) * np.eye(dim3)[:, keep3]
            assert np.linalg.norm((F_x[a] @ Fbar_0[b] - Fbar_0[b] @ F_x[a])[:, keep3] - exp_comm) < 1e-14

    def wick_Fbar_pair(a, b):
        return (Fbar_p[a] @ Fbar_p[b] + Fbar_p[a] @ Fbar_m[b]
                + Fbar_p[b] @ Fbar_m[a] + Fbar_m[a] @ Fbar_m[b])

    Q_hol = np.zeros((dim3, dim3), dtype=np.complex128)
    for a in range(3):
        for b in range(3):
            Q_hol += 0.5 * kappa[a, b] * wick_Fbar_pair(a, b)
    Q_max_3 = Q_hol + Q_hol.conj().T

    max_qmax_comm_err = 0.0
    for a in range(3):
        rhs_a = sum(kappa[a, b] * K0_val * Fbar_0[b] for b in range(3))
        lhs_hol = F_x[a] @ Q_hol - Q_hol @ F_x[a]
        lhs_full = F_x[a] @ Q_max_3 - Q_max_3 @ F_x[a]
        max_qmax_comm_err = max(
            max_qmax_comm_err,
            float(np.linalg.norm((lhs_hol - rhs_a)[:, keep3])),
            float(np.linalg.norm((lhs_full - rhs_a)[:, keep3])),
        )
    assert max_qmax_comm_err < 1e-13

    # Verify non-symmetric kappa_raw fails to reproduce sum_b kappa_raw[a,b] K0 Fbar^(b)
    Q_raw = sum(0.5 * kappa_raw[a, b] * wick_Fbar_pair(a, b) for a in range(3) for b in range(3))
    raw_mismatch = max(
        float(np.linalg.norm((F_x[a] @ Q_raw - Q_raw @ F_x[a] - sum(kappa_raw[a, b] * K0_val * Fbar_0[b] for b in range(3)))[:, keep3]))
        for a in range(3)
    )
    assert raw_mismatch > 1.0

    # Verify <0|Q_Max|0> = 0 and exact Hilbert-Schmidt norm ||Q_Max|0>||^2 = 1/2 (|a2|^4 + |b2|^4) sum |kappa_ab|^2
    vac3 = np.zeros(dim3, dtype=np.complex128); vac3[0] = 1.0
    assert abs(np.vdot(vac3, Q_max_3 @ vac3)) < 1e-15
    hs_norm_expected = 0.5 * (abs(a2_c) ** 4 + abs(b2_c) ** 4) * float(np.sum(np.abs(kappa) ** 2))
    err_hs_norm = float(abs(np.linalg.norm(Q_max_3 @ vac3) ** 2 - hs_norm_expected))
    assert err_hs_norm < 1e-13

    # 6-point Wick factorization & Q_Max perp A_X Pythagoras orthogonality
    dF, dX = 8, 3
    a_f = np.zeros((dF, dF), dtype=np.complex128)
    for n in range(1, dF):
        a_f[n - 1, n] = math.sqrt(n)
    ad_f = a_f.conj().T
    IF, IX = np.eye(dF), np.eye(dX)
    Fs = [np.kron(rng.normal() * a_f + rng.normal() * ad_f, IX) for _ in range(4)]
    Xs = [np.kron(IF, rng.normal(size=(dX, dX)) + 1j * rng.normal(size=(dX, dX))) for _ in range(2)]
    vac_F = np.zeros(dF, dtype=np.complex128); vac_F[0] = 1.0
    vac_X = np.zeros(dX, dtype=np.complex128); vac_X[0] = 1.0
    vac = np.kron(vac_F, vac_X)
    for F_i in Fs:
        for X_j in Xs:
            assert np.linalg.norm(F_i @ X_j - X_j @ F_i) < 1e-15
    full_corr = np.vdot(vac, Fs[0] @ Fs[1] @ Fs[2] @ Fs[3] @ Xs[0] @ Xs[1] @ vac)

    def w2(i, j):
        return np.vdot(vac, Fs[i] @ Fs[j] @ vac)

    wick_F = w2(0, 1) * w2(2, 3) + w2(0, 2) * w2(1, 3) + w2(0, 3) * w2(1, 2)
    corr_X = np.vdot(vac, Xs[0] @ Xs[1] @ vac)
    fact_err = abs(full_corr - wick_F * corr_X)
    assert fact_err < 1e-13

    # Verify orthogonality ||Q|0>||^2 + ||R|0>||^2 = ||(Q+R)|0>||^2 for normal-ordered quadratic Q in F and R in A_X
    Q_quad = np.kron(0.7 * (ad_f @ ad_f + a_f @ a_f + 2.0 * ad_f @ a_f), IX)  # <0|Q_quad|0> = 0
    assert abs(np.vdot(vac, Q_quad @ vac)) < 1e-15
    R_X = Xs[0]
    O_sum = Q_quad + R_X
    pyth_err = abs(
        np.linalg.norm(O_sum @ vac) ** 2
        - (np.linalg.norm(Q_quad @ vac) ** 2 + np.linalg.norm(R_X @ vac) ** 2)
    )
    assert pyth_err < 1e-13
    print(f"  Multi-Maxwell (r=3): dotted-spinor sym err={max_spinor_sym_err:.2e}, Jacobi defect ||J(raw)||={norm_J_raw:.2f} vs ||J(sym)||={err_J_sym:.2e} (formula err={err_jacobi_formula:.2e})")
    print(f"  3-species Fock Q_Max (210-dim): [F^(a), Q_Max] err={max_qmax_comm_err:.2e} (raw mismatch={raw_mismatch:.2f}), HS-norm err={err_hs_norm:.2e}")
    print(f"  6-pt Wick factorization (err={fact_err:.2e}) & Q_Max perp A_X Pythagoras (err={pyth_err:.2e}): VERIFIED.")

    # 3D. Scalar commutator threshold table: Delta_O >= 2k + 4
    print("  Scalar commutator threshold Delta_O >= 2k + 4:")
    for k in range(4):
        j1, j2 = k / 2.0, (k + 2) / 2.0
        d_c_min = j1 + j2 + 1.0
        d_O_min = d_c_min + (k + 2)
        assert d_c_min == k + 2 and d_O_min == 2 * k + 4
        print(f"    k={k}: C^(k) in ({j1:g}, {j2:g}), dim={(k+1)*(k+3):2d}, Delta(C^(k)) >= {d_c_min:g} => Delta_O >= {d_O_min:g}")


# =============================================================================
# MODULE 4: Theorem 4 — Physical Effective Charge s D_T(s) Bounds & Scheme Audit
# =============================================================================

def eval_spectral_observables(s_vals, Z, poles, cont_rho=None, cont_min=0.0):
    """
    Evaluate gbar^2(s) = s D_T(s), gamma_B(s) = d ln gbar^2 / d ln s,
    gbar^2''(s), gbar^2'''(s), and g_*^2 = Z + sum w_i + int cont_rho(sig2) d sig2
    for a positive spectral measure d mu(sig2) = Z delta(sig2) + rho(sig2) d sig2.
    """
    g2 = np.zeros_like(s_vals, dtype=float)
    dg2_dlns = np.zeros_like(s_vals, dtype=float)
    d2g2_ds2 = np.zeros_like(s_vals, dtype=float)
    d3g2_ds3 = np.zeros_like(s_vals, dtype=float)
    gstar2 = float(Z)

    for w, m2 in poles:
        gstar2 += w
        u = s_vals / (s_vals + m2)
        g2 += w * u
        dg2_dlns += w * u * (1.0 - u)
        d2g2_ds2 += -2.0 * w * m2 / (s_vals + m2) ** 3
        d3g2_ds3 += 6.0 * w * m2 / (s_vals + m2) ** 4

    g2 += Z

    if cont_rho is not None:
        w_cont, _ = integrate.quad(cont_rho, cont_min, np.inf, limit=200)
        gstar2 += w_cont
        for idx, s in enumerate(s_vals):
            g2[idx] += integrate.quad(lambda x: cont_rho(x) * s / (s + x), cont_min, np.inf, limit=200)[0]
            dg2_dlns[idx] += integrate.quad(
                lambda x: cont_rho(x) * s * x / (s + x) ** 2, cont_min, np.inf, limit=200
            )[0]
            d2g2_ds2[idx] += integrate.quad(
                lambda x: -2.0 * cont_rho(x) * x / (s + x) ** 3, cont_min, np.inf, limit=200
            )[0]
            d3g2_ds3[idx] += integrate.quad(
                lambda x: 6.0 * cont_rho(x) * x / (s + x) ** 4, cont_min, np.inf, limit=200
            )[0]

    gamma_B = dg2_dlns / g2
    return g2, gamma_B, d2g2_ds2, d3g2_ds3, gstar2


def verify_module_4():
    banner("MODULE 4: Theorem 4 — Effective-Charge s D_T(s) Bounds & Scheme-Matching Audit")

    s_vals = np.array([0.05, 0.3, 1.0, 4.0, 20.0, 150.0])

    # 4A. Free Maxwell edge case (rho=0, Z>0): gamma_B = 0 = 1 - Z/gbar^2, d2g2/ds2 = 0, 2-pt LB = Z
    g2_fm, gam_fm, d2_fm, d3_fm, gstar2_fm = eval_spectral_observables(s_vals, Z=0.5, poles=[])
    assert float(np.max(np.abs(g2_fm - 0.5))) < 1e-15
    assert float(np.max(np.abs(gam_fm))) < 1e-15 and float(np.max(np.abs(1.0 - 0.5 / g2_fm))) < 1e-15
    assert float(np.max(np.abs(d2_fm))) < 1e-15 and float(np.max(np.abs(d3_fm))) < 1e-15
    lb_2pt_fm = g2_fm[1] * g2_fm[4] * (s_vals[4] - s_vals[1]) / (s_vals[4] * g2_fm[1] - s_vals[1] * g2_fm[4])
    assert abs(lb_2pt_fm - gstar2_fm) < 1e-14
    print(f"  Free Maxwell edge case (rho=0, Z=0.5): gamma_B = 1 - Z/gbar^2 = 0.0, d^2 gbar^2/ds^2 = 0.0, 2-pt LB = {lb_2pt_fm:.12f}")

    # 4A'. Single massive Proca pole: D_T(s) = g_*^2 / (s + M^2) => EXACT saturation of Z=0 logistic bound
    g2, gam, d2, d3, gstar2 = eval_spectral_observables(s_vals, Z=0.0, poles=[(2.5, 1.7)])
    sat_err = float(np.max(np.abs(gam - (1.0 - g2 / gstar2))))
    assert sat_err < 1e-14
    g1_v, g2_v, s1_v, s2_v = g2[1], g2[4], s_vals[1], s_vals[4]
    lb_2pt = g1_v * g2_v * (s2_v - s1_v) / (s2_v * g1_v - s1_v * g2_v)
    assert abs(lb_2pt - gstar2) < 1e-13
    print(f"  Single massive pole (Z=0, g_*^2=2.5, M^2=1.7): exact logistic saturation err = {sat_err:.2e}, 2-pt LB = {lb_2pt:.12f}")

    # 4B. Massless pole Z > 0 + single massive pole => EXACT saturation of Z>0 refined logistic bound
    Z_ref = 0.4
    g2_z, gam_z, _, _, gstar2_z = eval_spectral_observables(s_vals, Z=Z_ref, poles=[(2.1, 1.7)])
    gam_z_bound = (1.0 - Z_ref / g2_z) * (1.0 - (g2_z - Z_ref) / (gstar2_z - Z_ref))
    sat_z_err = float(np.max(np.abs(gam_z - gam_z_bound)))
    lb_z_exact = Z_ref + ((g2_z - Z_ref) ** 2) / ((g2_z - Z_ref) - g2_z * gam_z)
    lb_0 = g2_z / (1.0 - gam_z)
    diff_id = (Z_ref * g2_z * gam_z ** 2) / ((1.0 - gam_z) * (g2_z * (1.0 - gam_z) - Z_ref))
    assert sat_z_err < 1e-14
    assert float(np.max(np.abs(lb_z_exact - gstar2_z))) < 1e-13
    assert float(np.max(np.abs((lb_z_exact - lb_0) - diff_id))) < 1e-13
    assert np.all(lb_z_exact > lb_0)
    print(f"  Massless+massive pole (Z=0.4, w=2.1, g_*^2=2.5): exact Z>0 logistic saturation err = {sat_z_err:.2e}, excess over Z=0 LB in [{diff_id.min():.6f}, {diff_id.max():.6f}]")

    # 4C. Composite non-degenerate spectral measure: Z=0.12 + 2 poles + continuous 2-particle threshold
    Z_comp = 0.12
    rho_thresh = lambda x: 0.4 * math.sqrt(max(0.0, x - 4.0)) / (x * x)
    g2, gam, d2, d3, gstar2 = eval_spectral_observables(
        s_vals, Z=Z_comp, poles=[(0.5, 0.8), (0.9, 6.0)], cont_rho=rho_thresh, cont_min=4.0
    )
    assert np.all(gam > 0.0) and np.all(gam < 1.0 - Z_comp / g2) and np.all(gam < 1.0)
    assert np.all(gam < (1.0 - Z_comp / g2) * (1.0 - (g2 - Z_comp) / (gstar2 - Z_comp)) - 1e-9)
    assert np.all(d2 < 0.0) and np.all(d3 > 0.0)
    lb_1pt_0 = g2 / (1.0 - gam)
    lb_1pt_Z = Z_comp + ((g2 - Z_comp) ** 2) / ((g2 - Z_comp) - g2 * gam)
    assert np.all(lb_1pt_0 < lb_1pt_Z) and np.all(lb_1pt_Z < gstar2)
    for i in range(len(s_vals) - 1):
        assert g2[i] < g2[i + 1] < (s_vals[i + 1] / s_vals[i]) * g2[i]
        lb_ij = g2[i] * g2[i + 1] * (s_vals[i + 1] - s_vals[i]) / (s_vals[i + 1] * g2[i] - s_vals[i] * g2[i + 1])
        assert lb_ij < gstar2
    print(
        f"  Composite spectral measure (Z=0.12 + 2 poles + threshold): g_*^2 = {gstar2:.8f}, "
        f"gamma_B in [{gam.min():.6f}, {gam.max():.6f}], max Z=0 LB = {lb_1pt_0.max():.8f}, max Z>0 LB = {lb_1pt_Z.max():.8f} < g_*^2"
    )

    # 4D. Direct 1-loop physical-propagator ansatz D_T^(1L)(s) = 1 / [s * (b_Y/(16 pi^2)) ln(Lambda_GML^2 / s)]
    bY_frac = Fraction(41, 6)
    bYY_frac = Fraction(199, 18)
    bY = float(bY_frac)
    bYY = float(bYY_frac)
    pi2 = math.pi ** 2

    gY2_ceil_1L = 16.0 * pi2 / bY  # = 96 pi^2 / 41
    delta_log10_1L = 0.5 / math.log(10.0)
    eps_s = 1e-7
    res_num = eps_s * (1.0 / ((1.0 + eps_s) * (bY / (16.0 * pi2)) * math.log(1.0 / (1.0 + eps_s))))
    res_exact = -16.0 * pi2 / bY
    assert abs(res_num - res_exact) / abs(res_exact) < 1e-6
    print(f"  Direct 1-loop physical-propagator ansatz D_T^(1L)(s):")
    print(f"    Spacelike Landau ghost residue * Lambda_GML^2 = -96*pi^2/41 = {res_exact:.10f} (< 0, num check {res_num:.10f})")
    print(f"    Crosses gamma_B=1 at gbar_Y^2 = 96*pi^2/41 = {gY2_ceil_1L:.10f} (gap = 1/(2 ln 10) = {delta_log10_1L:.8f} decades below Lambda_GML)")

    # 4E. Exact 1-loop MS-bar -> GML (s D_T(s)) scheme-matching audit (reproducing Reviewer Request 1!)
    # Verify BOTH Feynman-parameter integrals AND d = 4 - 2*eps dimensional-regularization O(eps) coefficients:
    I_ferm, _ = integrate.quad(lambda u: 6.0 * u * (1.0 - u) * math.log(u * (1.0 - u)), 0.0, 1.0)
    I_scal, _ = integrate.quad(lambda u: 3.0 * ((1.0 - 2.0 * u) ** 2) * math.log(u * (1.0 - u)), 0.0, 1.0)
    assert abs(I_ferm - (-5.0 / 3.0)) < 1e-12
    assert abs(I_scal - (-8.0 / 3.0)) < 1e-12

    # Independent dim-reg check via Beta functions in d = 4 - 2*eps:
    # Fermion: 6 * B(2-eps, 2-eps) = B(2-eps, 2-eps) / B(2,2) = 1 + (5/3) eps + O(eps^2)
    # Scalar:  3 * B(1-eps, 1-eps) / (3 - 2*eps) = 1 + (8/3) eps + O(eps^2)
    e_dr = 1e-6
    dr_ferm_slope = ((6.0 * sp_gamma(2.0 - e_dr) ** 2 / sp_gamma(4.0 - 2.0 * e_dr)) - 1.0) / e_dr
    dr_scal_slope = ((3.0 * sp_gamma(1.0 - e_dr) ** 2 / (sp_gamma(2.0 - 2.0 * e_dr) * (3.0 - 2.0 * e_dr))) - 1.0) / e_dr
    assert abs(dr_ferm_slope - 5.0 / 3.0) < 1e-5
    assert abs(dr_scal_slope - 8.0 / 3.0) < 1e-5

    c_gml_frac = Fraction(20, 3) * Fraction(5, 3) + Fraction(1, 6) * Fraction(8, 3)  # = 104/9
    assert c_gml_frac == Fraction(104, 9)
    c_gml = float(c_gml_frac)
    ratio_cb_frac = c_gml_frac / bY_frac  # = 208/123 > 1
    assert ratio_cb_frac == Fraction(208, 123)

    # Low-energy SM NNLO input from Buttazzo et al. arXiv:1307.3536:
    Mt = 173.34
    gY_Mt_ms = 0.35830
    log10_LP_MS_1L = math.log10(Mt) + (8.0 * pi2) / (bY * gY_Mt_ms ** 2 * math.log(10.0))
    log10_MS_gam1 = log10_LP_MS_1L - delta_log10_1L

    # At g_{Y,MS}^2 = 96 pi^2 / 41 (where gamma_MS^(1L) = 1, log10(mu/GeV) = 41.110145):
    g2_eff_at_ms_gam1_frac = Fraction(16, 1) / (bY_frac + c_gml_frac)  # = 288/331
    assert g2_eff_at_ms_gam1_frac == Fraction(288, 331)
    g2_eff_at_ms_gam1 = float(g2_eff_at_ms_gam1_frac) * pi2
    gam_eff_1L_at_ms_gam1_frac = bY_frac / (bY_frac + c_gml_frac)  # = 123/331
    assert gam_eff_1L_at_ms_gam1_frac == Fraction(123, 331)
    gam_eff_1L_at_ms_gam1 = float(gam_eff_1L_at_ms_gam1_frac)
    gam_eff_2L_at_ms_gam1 = gam_eff_1L_at_ms_gam1 + bYY * (g2_eff_at_ms_gam1 / (16.0 * pi2)) ** 2

    # At the 1-loop MS-bar Landau pole (log10(mu/GeV) = 41.327292, 1/g_{Y,MS}^2 -> 0):
    g2_eff_at_ms_LP_frac = Fraction(16, 1) / c_gml_frac  # = 18/13
    assert g2_eff_at_ms_LP_frac == Fraction(18, 13)
    g2_eff_at_ms_LP = float(g2_eff_at_ms_LP_frac) * pi2
    gam_eff_1L_at_ms_LP_frac = bY_frac / c_gml_frac  # = 123/208
    assert gam_eff_1L_at_ms_LP_frac == Fraction(123, 208)
    gam_eff_1L_at_ms_LP = float(gam_eff_1L_at_ms_LP_frac)

    # Scale where 1-loop matched GML effective charge reaches gamma_eff^(1L) = 1:
    shift_LP_decades = float(ratio_cb_frac) / (2.0 * math.log(10.0))
    log10_LP_GML_1L = log10_LP_MS_1L + shift_LP_decades
    log10_GML_gam1 = log10_LP_GML_1L - delta_log10_1L
    assert log10_GML_gam1 > log10_LP_MS_1L

    # Direct check via 1/gbar^2(s) = 1/gbar^2(M_t^2) - (bY/(16 pi^2)) ln(s/M_t^2)
    gbar2_Mt = 1.0 / (1.0 / (gY_Mt_ms ** 2) + c_gml / (16.0 * pi2))
    log10_LP_GML_1L_check = math.log10(Mt) + (8.0 * pi2) / (bY * gbar2_Mt * math.log(10.0))
    assert abs(log10_LP_GML_1L - log10_LP_GML_1L_check) < 1e-12

    print(f"  1-loop MS-bar -> GML matching (I_ferm={I_ferm:.10f}, I_scal={I_scal:.10f}, c_GML={c_gml_frac}={c_gml:.10f}, c_GML/b_Y={ratio_cb_frac}={float(ratio_cb_frac):.6f}):")
    print(f"    1L MS-bar gamma=1: g_MS^2 = 96*pi^2/41 = {gY2_ceil_1L:.6f} at log10(mu/GeV) = {log10_MS_gam1:.6f}")
    print(f"      -> 1L-matched GML at same scale: gbar_Y^2 = (288/331)*pi^2 = {g2_eff_at_ms_gam1:.6f}, gamma_eff^(1L) = 123/331 = {gam_eff_1L_at_ms_gam1:.6f} (< 1; 2L term: {gam_eff_2L_at_ms_gam1:.6f})")
    print(f"    1L MS-bar pole: log10(Lambda_L^MS/GeV) = {log10_LP_MS_1L:.6f}")
    print(f"      -> 1L-matched GML at MS-bar pole: gbar_Y^2 = (18/13)*pi^2 = {g2_eff_at_ms_LP:.6f}, gamma_eff^(1L) = 123/208 = {gam_eff_1L_at_ms_LP:.6f} (< 1)")
    print(f"    1L-matched GML reaches gamma_eff^(1L)=1 at log10(sqrt(s)/GeV) = {log10_GML_gam1:.6f} (+{log10_GML_gam1 - log10_LP_MS_1L:.6f} decades ABOVE MS-bar pole {log10_LP_MS_1L:.6f})")
    print(f"    1L-matched GML pole at log10(Lambda_L^GML/GeV) = {log10_LP_GML_1L:.6f} (+{shift_LP_decades:.6f} decades above MS-bar pole)")

    # 4F. Pure-U(1)_Y 2-loop GML extrapolation (illustrative only; scheme-independent b_Y, b_YY)
    x0_gml = gbar2_Mt / (16.0 * pi2)
    x_ceil_2L = (-bY + math.sqrt(bY ** 2 + 4.0 * bYY)) / (2.0 * bYY)
    g2_ceil_2L = 16.0 * pi2 * x_ceil_2L

    def antideriv_2L(x):
        return 0.5 * (-1.0 / (bY * x) - (bYY / bY ** 2) * math.log(x) + (bYY / bY ** 2) * math.log(bY + bYY * x))

    t_LP_2L_gml = 0.5 * (1.0 / (bY * x0_gml) + (bYY / bY ** 2) * math.log(bYY * x0_gml / (bY + bYY * x0_gml)))
    t_ceil_2L_gml = antideriv_2L(x_ceil_2L) - antideriv_2L(x0_gml)
    t_ceil_2L_quad, _ = integrate.quad(lambda x: 1.0 / (2.0 * x * x * (bY + bYY * x)), x0_gml, x_ceil_2L)
    assert abs(t_ceil_2L_gml - t_ceil_2L_quad) < 1e-11
    log10_LP_2L_gml = math.log10(Mt) + t_LP_2L_gml / math.log(10.0)
    log10_ceil_2L_gml = math.log10(Mt) + t_ceil_2L_gml / math.log(10.0)
    print(f"  Pure-U(1)_Y 2-loop GML extrapolation (strong-coupling illustration only):")
    print(f"    gamma_B^(2L)(GML)=1 at gbar_Y^2 = {g2_ceil_2L:.6f}, log10(sqrt(s)/GeV) = {log10_ceil_2L_gml:.6f} (2L GML pole at {log10_LP_2L_gml:.6f}, gap = {log10_LP_2L_gml - log10_ceil_2L_gml:.6f} decades)")

    # 4G. Perturbative illustrations (massless 1L matching + pure-U(1)_Y 2L gamma_B)
    # of Theorem 4's logistic inequality (NOT nonperturbative bounds)
    gam_Mt_1L = (bY / (16.0 * pi2)) * gbar2_Mt
    gam_Mt_2L = gam_Mt_1L + bYY * (gbar2_Mt / (16.0 * pi2)) ** 2
    gstar2_illust_Mt = gbar2_Mt / (1.0 - gam_Mt_2L)

    x_bench = 0.1  # alpha_{1,MS-bar}/(4pi) = 0.1
    gY2_ms_bench = (3.0 / 5.0) * 16.0 * pi2 * x_bench
    gY2_gml_bench = 1.0 / (1.0 / gY2_ms_bench + c_gml / (16.0 * pi2))
    gam_1L_gml_bench = (bY / (16.0 * pi2)) * gY2_gml_bench
    gam_2L_gml_bench = gam_1L_gml_bench + bYY * (gY2_gml_bench / (16.0 * pi2)) ** 2
    gstar2_illust_bench = gY2_gml_bench / (1.0 - gam_2L_gml_bench)
    assert gY2_gml_bench < gY2_ms_bench

    print("  Perturbative illustrations of logistic inequality g_(Y,*)^2 >= gbar_Y^2 / (1 - gamma_B) [illustrations only, NOT nonperturbative bounds]:")
    print(f"    At weak scale sqrt(s)=M_t={Mt} GeV (g_Y,MS={gY_Mt_ms:.5f}, g_MS^2={gY_Mt_ms**2:.6f} -> gbar_Y^2={gbar2_Mt:.6f}, gamma_B^(2L)={gam_Mt_2L:.6f}):")
    print(f"      g_(Y,*)^2 >= {gstar2_illust_Mt:.6f} (g_(Y,*) >= {math.sqrt(gstar2_illust_Mt):.6f})")
    print(f"    At benchmark alpha_(1,MS)/(4pi)=0.1 (g_MS^2={gY2_ms_bench:.6f} -> gbar_Y^2={gY2_gml_bench:.6f}, gamma_B^(1L)={gam_1L_gml_bench:.6f}, gamma_B^(2L)={gam_2L_gml_bench:.6f}):")
    print(f"      g_(Y,*)^2 >= {gstar2_illust_bench:.6f} (g_(Y,*) >= {math.sqrt(gstar2_illust_bench):.6f}, alpha_(Y,*) >= {gstar2_illust_bench/(4.0*math.pi):.6f})")

    return {
        "g2_eff_at_ms_gam1": g2_eff_at_ms_gam1,
        "gam_eff_1L_at_ms_gam1": gam_eff_1L_at_ms_gam1,
        "log10_LP_MS_1L": log10_LP_MS_1L,
        "log10_GML_gam1": log10_GML_gam1,
        "gstar2_illust_bench": gstar2_illust_bench,
    }


# =============================================================================
# MODULE 5: Chiral Standard Model Anomaly Cancellation & GFERG WT Identity
# =============================================================================

def verify_module_5():
    banner("MODULE 5: Chiral SM Anomaly Cancellation for Non-Anomalous GFERG WT Identity")

    weyl_gen = [
        ("Q_L",   3, Fraction(1, 2),  Fraction(1, 1), 2, Fraction(1, 2), Fraction(1, 6)),
        ("u_R^c", 3, Fraction(1, 2), -Fraction(1, 1), 1, Fraction(0, 1), Fraction(-2, 3)),
        ("d_R^c", 3, Fraction(1, 2), -Fraction(1, 1), 1, Fraction(0, 1), Fraction(1, 3)),
        ("L_L",   1, Fraction(0, 1),  Fraction(0, 1), 2, Fraction(1, 2), Fraction(-1, 2)),
        ("e_R^c", 1, Fraction(0, 1),  Fraction(0, 1), 1, Fraction(0, 1), Fraction(1, 1)),
    ]
    N_g = 3
    n_weyl_gen = sum(d3 * d2 for _, d3, _, _, d2, _, _ in weyl_gen)
    A_Y = sum(d3 * d2 * Y for _, d3, _, _, d2, _, Y in weyl_gen)
    A_Y3 = sum(d3 * d2 * (Y ** 3) for _, d3, _, _, d2, _, Y in weyl_gen)
    A_SU2_Y = sum(d3 * T2 * Y for _, d3, _, _, d2, T2, Y in weyl_gen)
    A_SU3_Y = sum(T3 * d2 * Y for _, d3, T3, _, d2, _, Y in weyl_gen)
    A_SU3_3 = sum(A3 * d2 for _, d3, _, A3, d2, _, _ in weyl_gen)
    n_su2_doublets = N_g * sum(d3 for _, d3, _, _, d2, _, _ in weyl_gen if d2 == 2)

    assert n_weyl_gen == 15
    assert A_Y == 0 and A_Y3 == 0 and A_SU2_Y == 0 and A_SU3_Y == 0 and A_SU3_3 == 0
    assert n_su2_doublets == 12 and n_su2_doublets % 2 == 0

    S2_W = N_g * sum(d3 * d2 * (Y ** 2) for _, d3, _, _, d2, _, Y in weyl_gen)
    S4_W = N_g * sum(d3 * d2 * (Y ** 4) for _, d3, _, _, d2, _, Y in weyl_gen)
    S2_H = 2 * Fraction(1, 2) ** 2
    S4_H = 2 * Fraction(1, 2) ** 4
    bY = Fraction(2, 3) * S2_W + Fraction(1, 3) * S2_H
    bYY = 2 * S4_W + 4 * S4_H
    assert S2_W == Fraction(10, 1) and S4_W == Fraction(95, 18)
    assert bY == Fraction(41, 6) and bYY == Fraction(199, 18)
    print(f"  SM 15 Weyl/gen (N_g={N_g}): A_Y={A_Y}, A_Y^3={A_Y3}, A_[SU(2)^2 Y]={A_SU2_Y}, A_[SU(3)^2 Y]={A_SU3_Y}, A_[SU(3)^3]={A_SU3_3}")
    print(f"  Witten SU(2)_L doublets = {n_su2_doublets} (even); non-Abelian gluons/W bosons carry Y = 0 => linear U(1)_Y gradient flow")
    print(f"  Exact pure-U(1)_Y 1L/2L beta coeffs: b_Y = {bY} (b_1 = {Fraction(3,5)*bY}), b_YY = {bYY} (C_11 = {Fraction(9,25)*bYY})")


# =============================================================================
# MODULE 6: Finite-Difference Subtraction Elimination (Nagao-Suzuki Eq. 3.10)
# =============================================================================

def verify_module_6():
    banner("MODULE 6: Finite-Difference Subtraction Elimination Check (Eq. 3.10)")

    max_pf_err = 0.0
    for n in range(1, 7):
        for a, h in ((0.7, 1.3), (2.4, 5.0), (0.2, 10.0)):
            lhs = sum(((-1) ** j) * math.comb(n, j) / (a + j * h) for j in range(n + 1))
            prod_denom = 1.0
            for j in range(n + 1):
                prod_denom *= (a + j * h)
            rhs = math.factorial(n) * (h ** n) / prod_denom
            max_pf_err = max(max_pf_err, abs(lhs - rhs) / abs(rhs))
    assert max_pf_err < 1e-13

    def D_exact(a):
        if abs(a - 1.0) < 1e-12:
            return 0.5
        return 1.0 / (a - 1.0) - math.log(a) / ((a - 1.0) ** 2)

    s0 = 1.5
    D_true = D_exact(s0)
    D_true_q, _ = integrate.quad(lambda x: (1.0 / (1.0 + x) ** 2) / (s0 + x), 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    assert abs(D_true - D_true_q) < 1e-12
    n = 3
    h_vals = [10.0, 100.0, 1000.0, 10000.0]
    errs = []
    for h in h_vals:
        def integrand(x):
            f = (1.0 / (1.0 + x) ** 2) / (s0 + x)
            for j in range(1, n + 1):
                f *= (j * h) / (s0 + x + j * h)
            return f
        rhs_val, _ = integrate.quad(integrand, 0.0, np.inf, limit=400, epsabs=1e-13, epsrel=1e-13)
        lhs_val = sum(((-1) ** j) * math.comb(n, j) * D_exact(s0 + j * h) for j in range(n + 1))
        assert abs(lhs_val - rhs_val) < 1e-11
        errs.append(abs(rhs_val - D_true))
    assert errs[-1] < 1e-3 and all(errs[i + 1] < errs[i] for i in range(len(errs) - 1))
    print(f"  Partial-fraction identity (n=1..6): max rel err = {max_pf_err:.2e}")
    print(f"  Monotone convergence (n=3, s={s0}, D_T={D_true:.10f}): |Delta_h^3 - D_T| = {[f'{e:.2e}' for e in errs]}")


def main():
    t0 = time.perf_counter()
    verify_module_1()
    verify_module_2()
    verify_module_3()
    verify_module_4()
    verify_module_5()
    verify_module_6()
    dt = time.perf_counter() - t0
    print(f"\n{'=' * 76}")
    print(f"  ALL 6 VERIFICATION MODULES PASSED (runtime: {dt:.3f} s)")
    print(f"{'=' * 76}")


if __name__ == "__main__":
    main()
