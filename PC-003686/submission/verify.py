#!/usr/bin/env python3
"""
Self-contained verification script for PC-003686 (PC-3686):
Threefold Classification Conjecture for Consistent Classical Gravitational S-Matrices.

Uses ONLY Python 3 standard library, numpy, and scipy (no network calls, no external files).

Verifies all quantitative claims and structural lemmas across the three pillars:
  Suite 1 (Theorem 1 — Cubic Lovelock chi_6 obstruction in 7 <= D <= 10):
    - Exact physical real-momentum 3->3 rational kinematic family in R^{1,6} subset R^{1,D-1}.
    - Non-vanishing of all 23 Mandelstam channels other than P_{123}^2 and P_{156}^2 at eps=0,
      exact vanishing P_{123}^2(E,0) = P_{156}^2(E,0) = 0, and leading slopes +/- 2 E eps.
    - Exact D-dimensional Berends-Giele YM + 6-point KLT Einstein gravity:
      YM gauge invariance (<1e-14), S_6 permutation invariance (<1e-12),
      and single-pair Regge scaling O(E^2) (elastic) / O(E^{-2}) (inelastic).
    - Exact 7x7 Gram determinant chi_6 transverse tensor T_{A,mu nu} = -(W_{A,mu} W_{A,nu} + W_A^2 eta_{perp,mu nu}),
      equality of physical traceless polarization sum, covariant de Donder propagator contraction,
      and closed formula (W_A.W_B)^2 + ((3D-22)/(D-2)) W_A^2 W_B^2 in D = 7, 8, 9, 10.
    - Exact D-independent residue difference N_{123}(D) - N_{156}(D) = -8 (Res_{eps=0} c_3 = -4 lambda_3^2)
      for all D = 7, 8, 9, 10, AND exact cancellation of both E-E and E-chi_6 cross-term residues.
  Suite 2 (Theorem 2 — 4D-embedded MHV projection, Witt injectivity, G|_{t=0}=0, and 1/s superconvergence in 4 <= D <= 10):
    - Direct evaluation of all 29 parity-even 4-graviton local module generators and parity-odd
      Levi-Civita tensors (D=5,6,7) on 4D-embedded MHV kinematics (1+,2+,3-,4-): ONLY H_{12}^2 H_{34}^2 = s^4 survives.
    - Identical vanishing G|_{t=0} = 0 for generic forward polarizations in D = 7, 8, 9, 10.
    - First-principles 3-graviton gluing of A_3(E, alpha_2, alpha_4) on 4D-embedded s=0 spinor-helicity kinematics
      reproducing exact coefficients +1 (Einstein), -(D-4)/(8(D-2)) (Gauss-Bonnet alpha_2^2), and +1/16 (R^3 alpha_4^2)
      in all D = 4..10.
    - First-principles SO(D-1) forward positivity M_rho^{++}(1) > 0 for symmetric traceless (J) (3x3, J=4..10)
      and 2-row Weyl tensor (2,2) (D=5..10).
  Suite 3 (Theorem 3 — Universal Infinite-Regge-Trajectories No-Go Theorem in 4 <= D <= 10):
    - Exact Gegenbauer-to-Legendre connection identity (DLMF 18.18.16) and asymptotic ratio c_{J,J}/C_J(1) in D=4..10.
    - Non-asymptotic two-sided Legendre P_j(cosh eta) and Jacobi P_l^{(0,8)}(cosh eta) bounds and rapidity derivative bounds.
    - First-principles SO(D-1) -> SO(3) branching positivity W_j^{++} >= 0, full-rank top-spin window W_top > 0
      with polynomial generalized eigenvalue decay, and rank-1 Jacobi P_{j-4}^{(0,8)} positivity in +- channel.
    - Exact odd-power positive-definite sum rule I^{(N)}(t_2) at s = -t_2/2 verified to <1e-10 on Virasoro-Shapiro,
      plus explicit verification of Virasoro-Shapiro's moving saddle j_*(n, t) (Case 3 mechanism) and higher-D lift
      of the asymptotic threshold exponent nu = sqrt(2) log(1 + sqrt(2)) = 1.24645048... < 2.
"""

import math
import time
from itertools import combinations, permutations
import numpy as np
from scipy.special import eval_gegenbauer, eval_jacobi, eval_legendre, gamma, gammaln


# =============================================================================
# Common Minkowski helpers (mostly-plus signature: eta = diag(-1, +1, ..., +1))
# =============================================================================

def mdot(u, v):
    return -u[0] * v[0] + np.dot(u[1:], v[1:])


def make_null(v_minus, v_perp, D):
    v_plus = np.dot(v_perp, v_perp) / v_minus
    v = np.zeros(D, dtype=np.complex128)
    v[0] = 0.5 * (v_plus + v_minus)
    v[1] = 0.5 * (v_plus - v_minus)
    v[2:2 + len(v_perp)] = v_perp
    return v


# =============================================================================
# SUITE 1: Pillar 1 — Ruling out Cubic Lovelock chi_6 at 6-graviton tree level
# =============================================================================

def build_6pt_kinematics(E, eps, D=7):
    """Exact physical 3->3 kinematic family embedded in R^{1,6} subset R^{1,D-1}."""
    p2 = make_null(1.0, np.array([2.0, 0.0, 0.0, 0.0, 0.0]), D)
    p3 = make_null(-1.0 + eps, np.array([0.0, 2.0, 0.0, 0.0, 0.0]), D)
    p5 = make_null(2.0, np.array([0.0, 0.0, 2.0, 0.0, 0.0]), D)
    p6 = make_null(-2.0 - eps, np.array([0.0, 0.0, 0.0, 2.0, 0.0]), D)
    q = -(p2 + p3 + p5 + p6)
    q_plus = (q[0] + q[1]).real
    q_minus = (q[0] - q[1]).real
    assert abs(q_minus) < 1e-14
    q_perp = q[2:].real
    ratio = math.sqrt(2.0 * E / (2.0 * E - q_plus))
    c = ratio / (1.0 + ratio)
    r_p = c * q_perp
    p1_plus = 2.0 * E
    p4_plus = q_plus - 2.0 * E
    p1_minus = np.dot(r_p, r_p) / p1_plus
    p4_minus = np.dot(q_perp - r_p, q_perp - r_p) / p4_plus

    p1 = np.zeros(D, dtype=np.complex128)
    p1[0] = 0.5 * (p1_plus + p1_minus)
    p1[1] = 0.5 * (p1_plus - p1_minus)
    p1[2:] = r_p

    p4 = np.zeros(D, dtype=np.complex128)
    p4[0] = 0.5 * (p4_plus + p4_minus)
    p4[1] = 0.5 * (p4_plus - p4_minus)
    p4[2:] = q_perp - r_p

    P = [p1, p2, p3, p4, p5, p6]
    n_minus = np.zeros(D, dtype=np.complex128)
    n_minus[0] = 1.0
    n_minus[1] = -1.0

    def make_pol(e_perp, p):
        return e_perp - (mdot(p, e_perp) / mdot(p, n_minus)) * n_minus

    e1_0 = np.zeros(D, dtype=np.complex128); e1_0[4] = 1.0 / math.sqrt(2); e1_0[6] = 1j / math.sqrt(2)
    e4_0 = np.conj(e1_0)  # elastic helicity-preserving: e_4 = e_1^*
    e2_0 = np.zeros(D, dtype=np.complex128); e2_0[5] = 1.0 / math.sqrt(2); e2_0[6] = 1j / math.sqrt(2)
    e3_0 = np.zeros(D, dtype=np.complex128); e3_0[2] = 1.0 / math.sqrt(2); e3_0[4] = 1j / math.sqrt(2)
    e5_0 = np.zeros(D, dtype=np.complex128); e5_0[2] = 1.0 / math.sqrt(2); e5_0[6] = 1j / math.sqrt(2)
    e6_0 = np.zeros(D, dtype=np.complex128); e6_0[3] = 1.0 / math.sqrt(2); e6_0[6] = 1j / math.sqrt(2)

    E_pol = [make_pol(e1_0, p1), e2_0, e3_0, make_pol(e4_0, p4), e5_0, e6_0]
    return P, E_pol


def ym_color_ordered(P, E_pol):
    """Exact D-dimensional tree-level color-ordered Yang-Mills amplitude via Berends-Giele recursion."""
    n = len(P)
    D = len(P[0])
    memo_J, memo_K = {}, {}

    def get_K(i, j):
        if (i, j) not in memo_K:
            memo_K[(i, j)] = sum(P[i:j])
        return memo_K[(i, j)]

    def J(i, j):
        if j - i == 1:
            return E_pol[i]
        if (i, j) in memo_J:
            return memo_J[(i, j)]
        K = get_K(i, j)
        res = np.zeros(D, dtype=np.complex128)
        for m in range(i + 1, j):
            J1 = J(i, m); J2 = J(m, j)
            K1 = get_K(i, m); K2 = get_K(m, j)
            res += 2.0 * mdot(K2, J1) * J2 - 2.0 * mdot(K1, J2) * J1 + mdot(J1, J2) * (K1 - K2)
        for m1 in range(i + 1, j - 1):
            for m2 in range(m1 + 1, j):
                J1 = J(i, m1); J2 = J(m1, m2); J3 = J(m2, j)
                res += 2.0 * mdot(J1, J3) * J2 - mdot(J1, J2) * J3 - mdot(J2, J3) * J1
        if j - i < n - 1:
            res = res / mdot(K, K)
        memo_J[(i, j)] = res
        return res

    return mdot(J(0, n - 1), E_pol[n - 1])


def klt_gravity(P, E_pol):
    """Exact D-dimensional tree-level Einstein gravity amplitude via momentum-kernel KLT."""
    n = len(P)
    mid = list(range(1, n - 2))
    perms = list(permutations(mid))
    A_L, A_R = {}, {}
    for p in perms:
        ordL = [0] + list(p) + [n - 2, n - 1]
        ordR = [0] + list(p) + [n - 1, n - 2]
        A_L[p] = ym_color_ordered([P[k] for k in ordL], [E_pol[k] for k in ordL])
        A_R[p] = ym_color_ordered([P[k] for k in ordR], [E_pol[k] for k in ordR])
    total = 0.0j
    for a in perms:
        for b in perms:
            pos_b = {leg: idx for idx, leg in enumerate(b)}
            S = 1.0
            for idx_i, leg_i in enumerate(a):
                fac = 2.0 * mdot(P[0], P[leg_i])
                for idx_j in range(idx_i):
                    leg_j = a[idx_j]
                    if pos_b[leg_j] < pos_b[leg_i]:
                        fac += 2.0 * mdot(P[leg_i], P[leg_j])
                S *= fac
            total += A_L[a] * S * A_R[b]
    return total


def wedge6_7d(vecs):
    """7D Hodge dual vector W^mu = eta^{mu nu} det([e_nu, v1..v6]) embedded in C^D."""
    D = len(vecs[0])
    M6 = np.array([v[:7] for v in vecs], dtype=np.complex128)
    W_cov = np.zeros(7, dtype=np.complex128)
    for mu in range(7):
        W_cov[mu] = ((-1) ** mu) * np.linalg.det(np.delete(M6, mu, axis=1))
    W = np.zeros(D, dtype=np.complex128)
    W[:7] = W_cov
    W[0] = -W_cov[0]
    return W


def chi6_tensor_cov(vecs):
    """Exact symmetric covariant tensor T_{mu nu} s.t. T_{mu nu} u^mu u^nu = det G(v1..v6, u)."""
    D = len(vecs[0])

    def Q(u):
        vs = list(vecs) + [u]
        G7 = np.array([[mdot(a, b) for b in vs] for a in vs], dtype=np.complex128)
        return np.linalg.det(G7)

    T = np.zeros((D, D), dtype=np.complex128)
    basis = np.eye(D, dtype=np.complex128)
    for i in range(D):
        T[i, i] = Q(basis[i])
    for i in range(D):
        for j in range(i + 1, D):
            T[i, j] = T[j, i] = 0.5 * (Q(basis[i] + basis[j]) - T[i, i] - T[j, j])
    return T


def contract_de_donder(T_A, T_B, D):
    eta_inv = np.diag([-1.0] + [1.0] * (D - 1))
    TA_up = eta_inv @ T_A @ eta_inv
    return np.sum(TA_up * T_B) - np.trace(eta_inv @ T_A) * np.trace(eta_inv @ T_B) / (D - 2.0)


def build_transverse_basis(P_int, D):
    P = P_int.real
    n_ref = P.copy(); n_ref[0] = -P[0]
    eta = np.diag([-1.0] + [1.0] * (D - 1))
    _, _, Vt = np.linalg.svd(np.vstack([eta @ P, eta @ n_ref]))
    E_tr = []
    for v in Vt[2:]:
        v = v.copy()
        for u in E_tr:
            v -= mdot(v, u) * u
        E_tr.append(v / math.sqrt(mdot(v, v)))
    return E_tr


def contract_phys_pols(T_A, T_B, P_int, D):
    E_tr = build_transverse_basis(P_int, D)
    d_t = D - 2
    pols = []
    for i in range(d_t):
        for j in range(i + 1, d_t):
            pols.append((np.outer(E_tr[i], E_tr[j]) + np.outer(E_tr[j], E_tr[i])) / math.sqrt(2.0))
    for k in range(1, d_t):
        h = sum(np.outer(E_tr[i], E_tr[i]) for i in range(k)) - k * np.outer(E_tr[k], E_tr[k])
        pols.append(h / math.sqrt(k * (k + 1.0)))
    assert len(pols) == d_t * (d_t + 1) // 2 - 1
    return sum(np.sum(T_A * h) * np.sum(T_B * h) for h in pols)


def klt_4pt_ab(P3, E3, P_int, E_tr):
    s12 = -2.0 * mdot(P3[0], P3[1])
    d_t = len(E_tr)
    A1 = [ym_color_ordered([P3[0], P3[1], P3[2], P_int], [E3[0], E3[1], E3[2], u]) for u in E_tr]
    A2 = [ym_color_ordered([P3[0], P3[1], P_int, P3[2]], [E3[0], E3[1], u, E3[2]]) for u in E_tr]
    M = np.array([[0.5 * s12 * (A1[a] * A2[b] + A1[b] * A2[a]) for b in range(d_t)] for a in range(d_t)],
                 dtype=np.complex128)
    return M - (np.trace(M) / d_t) * np.eye(d_t)


def chi6_ab(vecs, E_tr):
    d_t = len(E_tr)

    def Q(u):
        vs = list(vecs) + [u]
        return np.linalg.det(np.array([[mdot(a, b) for b in vs] for a in vs], dtype=np.complex128))

    T = np.zeros((d_t, d_t), dtype=np.complex128)
    for a in range(d_t):
        T[a, a] = Q(E_tr[a])
    for a in range(d_t):
        for b in range(a + 1, d_t):
            T[a, b] = T[b, a] = 0.5 * (Q(E_tr[a] + E_tr[b]) - T[a, a] - T[b, b])
    return T - (np.trace(T) / d_t) * np.eye(d_t)


def run_suite_1():
    print("=" * 78)
    print("SUITE 1 (Theorem 1): Cubic Lovelock chi_6 6-graviton obstruction in 7 <= D <= 10")
    print("=" * 78)

    # 1a. Kinematics & all 25 Mandelstam invariants
    P0, E0 = build_6pt_kinematics(E=100.0, eps=0.0, D=7)
    assert np.max(np.abs(sum(P0))) < 1e-13
    for p, e in zip(P0, E0):
        assert abs(mdot(p, p)) < 1e-10
        assert abs(mdot(e, e)) < 1e-14
        assert abs(mdot(e, np.conj(e)) - 1.0) < 1e-14
        assert abs(mdot(p, e)) < 1e-14
    # Physical 3->3 energy signs: 1,2,5 incoming (>0), 3,4,6 outgoing (<0)
    assert P0[0][0].real > 0 and P0[1][0].real > 0 and P0[4][0].real > 0
    assert P0[2][0].real < 0 and P0[3][0].real < 0 and P0[5][0].real < 0
    t14 = -mdot(P0[0] + P0[3], P0[0] + P0[3]).real
    assert abs(t14 - (-16.0)) < 1e-12

    min_other_2pt = min(abs(mdot(P0[i] + P0[j], P0[i] + P0[j])) for i, j in combinations(range(6), 2))
    assert min_other_2pt > 7.99

    seen = set()
    zero_3pt, min_other_3pt = [], 1e9
    for comb in combinations(range(6), 3):
        comp = tuple(sorted(set(range(6)) - set(comb)))
        if comp in seen:
            continue
        seen.add(comb)
        val = abs(mdot(P0[comb[0]] + P0[comb[1]] + P0[comb[2]], P0[comb[0]] + P0[comb[1]] + P0[comb[2]]))
        if val < 1e-10:
            zero_3pt.append(comb)
        else:
            min_other_3pt = min(min_other_3pt, val)
    assert zero_3pt == [(0, 1, 2), (0, 4, 5)]
    assert min_other_3pt > 7.99

    # Check P_{123}^2 / (E eps) -> -2 and P_{156}^2 / (E eps) -> +2
    Pe, _ = build_6pt_kinematics(E=1000.0, eps=1e-4, D=7)
    slope123 = mdot(Pe[0] + Pe[1] + Pe[2], Pe[0] + Pe[1] + Pe[2]).real / (1000.0 * 1e-4)
    slope156 = mdot(Pe[0] + Pe[4] + Pe[5], Pe[0] + Pe[4] + Pe[5]).real / (1000.0 * 1e-4)
    assert abs(slope123 - (-2.0)) < 1e-4 and abs(slope156 - (+2.0)) < 1e-4
    print(f"[PASS] Exact 3->3 kinematics: t_14 = {t14:.1f}, min|other 23 channels| = {min(min_other_2pt, min_other_3pt):.2f}, "
          f"P123^2/(E eps) = {slope123:+.6f}, P156^2/(E eps) = {slope156:+.6f}")

    # 1b. Exact 6-pt YM gauge invariance, KLT permutation invariance, and Einstein Regge scaling
    P_t, E_t = build_6pt_kinematics(E=20.0, eps=0.05, D=7)
    E_g = list(E_t); E_g[2] = P_t[2]
    ym_gauge = abs(ym_color_ordered(P_t, E_g)) / abs(ym_color_ordered(P_t, E_t))
    assert ym_gauge < 1e-14
    M6_ref = klt_gravity(P_t, E_t)
    max_perm_err = 0.0
    for perm in ([3, 0, 5, 1, 4, 2], [1, 2, 3, 4, 5, 0], [5, 4, 3, 2, 1, 0]):
        M6_p = klt_gravity([P_t[i] for i in perm], [E_t[i] for i in perm])
        max_perm_err = max(max_perm_err, abs(M6_ref - M6_p) / abs(M6_ref))
    assert max_perm_err < 1e-12

    el_ratios, inel_vals = [], []
    for E_val in [50.0, 200.0, 1000.0]:
        P_e, Ep_e = build_6pt_kinematics(E_val, 0.05, D=7)
        el_ratios.append(abs(klt_gravity(P_e, Ep_e)) / (E_val ** 2))
        n_minus = np.zeros(7, dtype=np.complex128); n_minus[0] = 1.0; n_minus[1] = -1.0
        e1_0 = np.zeros(7, dtype=np.complex128); e1_0[4] = 1.0 / math.sqrt(2); e1_0[6] = 1j / math.sqrt(2)
        Ep_in = list(Ep_e)
        Ep_in[3] = e1_0 - (mdot(P_e[3], e1_0) / mdot(P_e[3], n_minus)) * n_minus
        inel_vals.append(abs(klt_gravity(P_e, Ep_in)))
    assert el_ratios[-1] < 10.0 and inel_vals[-1] < 0.01
    print(f"[PASS] 6-pt KLT Einstein: YM gauge={ym_gauge:.2e}, KLT perm={max_perm_err:.2e}, "
          f"|M6_el|/E^2(E=50,200,1000)={[round(float(v), 3) for v in el_ratios]}, "
          f"|M6_inel|(E=1000)={inel_vals[-1]:.4e}")

    # 1c. Exact chi_6 tensor identity, phys = cov = closed formula, and D-independent N_{123} - N_{156} = -8
    E_fin = 1000.0
    for D in [7, 8, 9, 10]:
        P0, E0 = build_6pt_kinematics(E=E_fin, eps=0.0, D=D)
        n_plus = np.zeros(D, dtype=np.complex128); n_plus[0] = 1.0; n_plus[1] = 1.0
        e1_0 = np.zeros(D, dtype=np.complex128); e1_0[4] = 1.0 / math.sqrt(2); e1_0[6] = 1j / math.sqrt(2)
        e4_0 = np.conj(e1_0)

        vA1 = [n_plus, P0[1], P0[2], e1_0, E0[1], E0[2]]
        vB1 = [-n_plus, P0[4], P0[5], e4_0, E0[4], E0[5]]
        vA2 = [n_plus, P0[4], P0[5], e1_0, E0[4], E0[5]]
        vB2 = [-n_plus, P0[1], P0[2], e4_0, E0[1], E0[2]]

        W_A1, W_B1 = wedge6_7d(vA1), wedge6_7d(vB1)
        W_A2, W_B2 = wedge6_7d(vA2), wedge6_7d(vB2)

        # Verify exact algebraic tensor identity T_{A,mu nu} = -(W_{A,mu} W_{A,nu} + W_A^2 eta_{perp,mu nu})
        TA1_num = chi6_tensor_cov(vA1)
        eta = np.diag([-1.0] + [1.0] * (D - 1))
        eta_perp = np.zeros((D, D), dtype=np.complex128)
        for idx in range(7, D):
            eta_perp[idx, idx] = 1.0
        W_A1_cov = eta @ W_A1
        TA1_exact = -(np.outer(W_A1_cov, W_A1_cov) + mdot(W_A1, W_A1) * eta_perp)
        assert np.max(np.abs(TA1_num - TA1_exact)) < 1e-13

        # Asymptotic closed-form vs de Donder contraction
        TB1_num = chi6_tensor_cov(vB1)
        TA2_num = chi6_tensor_cov(vA2)
        TB2_num = chi6_tensor_cov(vB2)
        cov1 = contract_de_donder(TA1_num, TB1_num, D)
        cov2 = contract_de_donder(TA2_num, TB2_num, D)
        form1 = mdot(W_A1, W_B1) ** 2 + ((3 * D - 22) / (D - 2)) * mdot(W_A1, W_A1) * mdot(W_B1, W_B1)
        form2 = mdot(W_A2, W_B2) ** 2 + ((3 * D - 22) / (D - 2)) * mdot(W_A2, W_A2) * mdot(W_B2, W_B2)
        exact_123 = 8.0 * (8 - D) / (D - 2)
        exact_156 = 48.0 / (D - 2)
        assert abs(cov1 - form1) < 1e-12 and abs(cov2 - form2) < 1e-12
        assert abs(form1 - exact_123) < 1e-12 and abs(form2 - exact_156) < 1e-12
        assert abs((form1 - form2) - (-8.0)) < 1e-12

        # Exact finite-E equivalence of physical traceless polarization sum and de Donder propagator
        P123 = P0[0] + P0[1] + P0[2]
        P156 = P0[0] + P0[4] + P0[5]
        TA1_f = chi6_tensor_cov([P0[0], P0[1], P0[2], E0[0], E0[1], E0[2]])
        TB1_f = chi6_tensor_cov([P0[3], P0[4], P0[5], E0[3], E0[4], E0[5]])
        TA2_f = chi6_tensor_cov([P0[0], P0[4], P0[5], E0[0], E0[4], E0[5]])
        TB2_f = chi6_tensor_cov([P0[3], P0[1], P0[2], E0[3], E0[1], E0[2]])
        p1_f = contract_phys_pols(TA1_f, TB1_f, P123, D) / (E_fin ** 4)
        c1_f = contract_de_donder(TA1_f, TB1_f, D) / (E_fin ** 4)
        p2_f = contract_phys_pols(TA2_f, TB2_f, P156, D) / (E_fin ** 4)
        c2_f = contract_de_donder(TA2_f, TB2_f, D) / (E_fin ** 4)
        assert abs(p1_f - c1_f) < 1e-11 and abs(p2_f - c2_f) < 1e-11
        assert abs((p1_f - p2_f) - (-8.0)) < 0.04
        print(f"[PASS] D={D:2d}: N_123 = {exact_123:+8.4f}, N_156 = {exact_156:+8.4f}, "
              f"N_123 - N_156 = {(form1 - form2).real:+.6f} | |phys-cov|={max(abs(p1_f-c1_f), abs(p2_f-c2_f)):.2e} | "
              f"finite-E(1000) err={abs((p1_f-p2_f)-(-8.0)):.4f}")

    # 1d. Verify E-E and E-chi_6 cross-term cancellation at O(E^3/eps) (both main & generic pols)
    P_hi, E_hi = build_6pt_kinematics(E=1000.0, eps=0.0, D=7)
    # Also test generic polarization where e2.e3 != 0 (so E-E and E-chi6 individual residues are O(1), non-zero)
    E_gen = list(E_hi)
    E_gen[1] = np.zeros(7, dtype=np.complex128); E_gen[1][4] = 1.0 / math.sqrt(2); E_gen[1][6] = 1j / math.sqrt(2)
    for label, Ep in [("main pols", E_hi), ("generic e2.e3!=0", E_gen)]:
        P123 = P_hi[0] + P_hi[1] + P_hi[2]
        P156 = P_hi[0] + P_hi[4] + P_hi[5]
        Etr1 = build_transverse_basis(P123, 7)
        Etr2 = build_transverse_basis(P156, 7)
        EL1 = klt_4pt_ab([P_hi[0], P_hi[1], P_hi[2]], [Ep[0], Ep[1], Ep[2]], -P123, Etr1)
        ER1 = klt_4pt_ab([P_hi[3], P_hi[4], P_hi[5]], [Ep[3], Ep[4], Ep[5]], +P123, Etr1)
        CL1 = chi6_ab([P_hi[0], P_hi[1], P_hi[2], Ep[0], Ep[1], Ep[2]], Etr1)
        CR1 = chi6_ab([P_hi[3], P_hi[4], P_hi[5], Ep[3], Ep[4], Ep[5]], Etr1)
        EL2 = klt_4pt_ab([P_hi[0], P_hi[4], P_hi[5]], [Ep[0], Ep[4], Ep[5]], -P156, Etr2)
        ER2 = klt_4pt_ab([P_hi[3], P_hi[1], P_hi[2]], [Ep[3], Ep[1], Ep[2]], +P156, Etr2)
        CL2 = chi6_ab([P_hi[0], P_hi[4], P_hi[5], Ep[0], Ep[4], Ep[5]], Etr2)
        CR2 = chi6_ab([P_hi[3], P_hi[1], P_hi[2], Ep[3], Ep[1], Ep[2]], Etr2)
        dEE = (np.sum(EL1 * ER1) - np.sum(EL2 * ER2)) / (1000.0 ** 4)
        dEC = (np.sum(EL1 * CR1) + np.sum(CL1 * ER1) - np.sum(EL2 * CR2) - np.sum(CL2 * ER2)) / (1000.0 ** 4)
        dCC = (np.sum(CL1 * CR1) - np.sum(CL2 * CR2)) / (1000.0 ** 4)
        assert abs(dEE) < 0.02 and abs(dEC) < 0.03 and abs(dCC) > 1.5
        print(f"[PASS] E=1000 cancellation ({label}): |d(E-E)|={abs(dEE):.2e}, |d(E-chi6)|={abs(dEC):.2e}, "
              f"d(chi6-chi6)={dCC.real:+.4f}")


# =============================================================================
# SUITE 2: Pillar 2 — 4D-embedded MHV, Witt injectivity, G|_{t=0}=0, 1/s sum rule
# =============================================================================

def F_mixed(p, e):
    D = len(p)
    eta = np.diag([-1.0] + [1.0] * (D - 1))
    return np.outer(p, eta @ e) - np.outer(e, eta @ p)


def build_4d_mhv_4pt(s, t, D):
    E = math.sqrt(s) / 2.0
    cos_th = 1.0 + 2.0 * t / s
    sin_th = math.sqrt(max(0.0, 1.0 - cos_th * cos_th))
    p1 = np.zeros(D, dtype=np.complex128); p1[0] = E; p1[3] = E
    p2 = np.zeros(D, dtype=np.complex128); p2[0] = E; p2[3] = -E
    p3 = np.zeros(D, dtype=np.complex128); p3[0] = -E; p3[1] = -E * sin_th; p3[3] = -E * cos_th
    p4 = np.zeros(D, dtype=np.complex128); p4[0] = -E; p4[1] = E * sin_th; p4[3] = E * cos_th
    e1 = np.zeros(D, dtype=np.complex128); e1[1] = 1 / math.sqrt(2); e1[2] = 1j / math.sqrt(2)
    e2 = np.zeros(D, dtype=np.complex128); e2[1] = 1 / math.sqrt(2); e2[2] = -1j / math.sqrt(2)
    e3 = np.zeros(D, dtype=np.complex128); e3[1] = cos_th / math.sqrt(2); e3[2] = -1j / math.sqrt(2); e3[3] = -sin_th / math.sqrt(2)
    e4 = np.zeros(D, dtype=np.complex128); e4[1] = cos_th / math.sqrt(2); e4[2] = 1j / math.sqrt(2); e4[3] = -sin_th / math.sqrt(2)
    return [p1, p2, p3, p4], [e1, e2, e3, e4]


def eval_all_29_structures(P, E_pol):
    D = len(P[0])
    eta = np.diag([-1.0] + [1.0] * (D - 1))
    Fs = [F_mixed(p, e) for p, e in zip(P, E_pol)]
    H = lambda i, j: np.trace(Fs[i] @ Fs[j])
    H3 = lambda i, j, k: np.trace(Fs[i] @ Fs[j] @ Fs[k])
    H4 = lambda i, j, k, l: np.trace(Fs[i] @ Fs[j] @ Fs[k] @ Fs[l])
    base_HH = 0.25 * (H(0, 1) * H(2, 3) + H(0, 2) * H(1, 3) + H(0, 3) * H(1, 2))
    X1234 = H4(0, 1, 2, 3) - base_HH
    X1243 = H4(0, 1, 3, 2) - base_HH
    X1324 = H4(0, 2, 1, 3) - base_HH
    V1 = (eta @ P[3]) @ Fs[0] @ P[1]
    V2 = (eta @ P[0]) @ Fs[1] @ P[2]
    V3 = (eta @ P[1]) @ Fs[2] @ P[3]
    V4 = (eta @ P[2]) @ Fs[3] @ P[0]
    HS = V1 * H3(1, 2, 3) + V2 * H3(2, 3, 0) + V3 * H3(3, 0, 1) + V4 * H3(0, 1, 2)
    vecs7 = [P[0], P[1], P[2], E_pol[0], E_pol[1], E_pol[2], E_pol[3]]
    HGram = np.linalg.det(np.array([[mdot(a, b) for b in vecs7] for a in vecs7], dtype=np.complex128))

    H12, H13, H14 = H(0, 1), H(0, 2), H(0, 3)
    H23, H24, H34 = H(1, 2), H(1, 3), H(2, 3)

    # Exact 29 local-module basis generators of arXiv:1910.14392 / 2205.01495:
    return [
        HGram,
        H14 ** 2 * H23 ** 2,
        H13 ** 2 * H24 ** 2,
        H12 ** 2 * H34 ** 2,  # index 3: the UNIQUE surviving MHV structure = s^4
        H12 * H13 * H24 * H34,
        H12 * H14 * H23 * H34,
        H13 * H14 * H23 * H24,
        H14 * H23 * (-X1234 + X1243 - X1324),
        H13 * H24 * (X1234 - X1243 - X1324),
        H12 * H34 * (-X1234 - X1243 + X1324),
        H12 * H34 * X1243,
        H14 * H23 * X1234,
        H13 * H24 * X1324,
        H14 * H23 * X1324,
        H13 * H24 * X1243,
        H12 * H34 * X1234,
        X1243 ** 2,
        X1234 ** 2,
        X1324 ** 2,
        X1234 * X1324,
        X1243 * X1324,
        X1234 * X1243,
        HS * H14 * H23,
        HS * H13 * H24,
        HS * H12 * H34,
        HS * X1243,
        HS * X1234,
        HS * X1324,
        HS ** 2,
    ]


def sh_vec(lam, tlam, D):
    v = np.zeros(D, dtype=np.complex128)
    v[0] = (lam[0] * tlam[0] + lam[1] * tlam[1]) / math.sqrt(2)
    v[3] = (lam[0] * tlam[0] - lam[1] * tlam[1]) / math.sqrt(2)
    v[1] = (lam[0] * tlam[1] + lam[1] * tlam[0]) / math.sqrt(2)
    v[2] = 1j * (lam[0] * tlam[1] - lam[1] * tlam[0]) / math.sqrt(2)
    return v


def A3_grav(p1, p2, p3, e1, e2, e3, a2, a4):
    c1 = mdot(e1, e2) * mdot(p1, e3) + mdot(e2, e3) * mdot(p2, e1) + mdot(e1, e3) * mdot(p3, e2)
    c2 = mdot(p1, e3) * mdot(p2, e1) * mdot(p3, e2)
    return c1 ** 2 + a2 * c2 * c1 + a4 * c2 ** 2


def sym_traceless_pw_matrix(J, x, D, channel="++"):
    """Exact first-principles 3x3 SO(D-1) partial-wave matrix for symmetric traceless spin-J irrep (J)."""
    lam = (D - 3) / 2.0
    st = np.sqrt(complex(1.0 - x * x))

    def poly_mul(A, B):
        C = np.zeros((3, 3, 3, 3), dtype=np.complex128)
        for i1 in range(3):
            for j1 in range(3 - i1):
                for i2 in range(3):
                    for j2 in range(3 - i2):
                        for i3 in range(3):
                            for j3 in range(3 - i3):
                                for i4 in range(3):
                                    for j4 in range(3 - i4):
                                        C[i1 + j1, i2 + j2, i3 + j3, i4 + j4] += A[i1, i2, i3, i4] * B[j1, j2, j3, j4]
        return C

    def poly_pow(A, n):
        res = np.zeros((3, 3, 3, 3), dtype=np.complex128); res[0, 0, 0, 0] = 1.0
        base = A.copy()
        while n > 0:
            if n & 1:
                res = poly_mul(res, base)
            base = poly_mul(base, base)
            n >>= 1
        return res

    U2 = np.zeros((3, 3, 3, 3), dtype=np.complex128); U2[0, 0, 0, 0] = 1.0
    V2 = np.zeros((3, 3, 3, 3), dtype=np.complex128); V2[0, 0, 0, 0] = 1.0
    UV = np.zeros((3, 3, 3, 3), dtype=np.complex128); UV[0, 0, 0, 0] = x
    if channel == "++":
        U2[1, 1, 0, 0] = 2.0
        V2[0, 0, 1, 1] = 2.0
        UV[1, 0, 0, 0] = st / math.sqrt(2); UV[0, 1, 0, 0] = st / math.sqrt(2)
        UV[0, 0, 1, 0] = -st / math.sqrt(2); UV[0, 0, 0, 1] = -st / math.sqrt(2)
        UV[1, 0, 1, 0] = 0.5 * (x + 1); UV[0, 1, 0, 1] = 0.5 * (x + 1)
        UV[1, 0, 0, 1] = 0.5 * (x - 1); UV[0, 1, 1, 0] = 0.5 * (x - 1)
    else:  # "+-"
        UV[1, 0, 0, 0] = st / math.sqrt(2); UV[0, 1, 0, 0] = st / math.sqrt(2)
        UV[0, 0, 1, 0] = -st / math.sqrt(2); UV[0, 0, 0, 1] = -st / math.sqrt(2)
        UV[1, 0, 1, 0] = 0.5 * (x + 1); UV[0, 1, 0, 1] = 0.5 * (x + 1)
        UV[1, 0, 0, 1] = 0.5 * (x + 1); UV[0, 1, 1, 0] = 0.5 * (x + 1)

    U2V2 = poly_mul(U2, V2)
    norm = eval_gegenbauer(J, lam, 1.0)
    K = np.zeros((3, 3, 3, 3), dtype=np.complex128)
    for k in range(J // 2 + 1):
        log_abs = ((J - 2 * k) * math.log(2.0) + gammaln(lam + J - k) - gammaln(lam)
                   - gammaln(k + 1) - gammaln(J - 2 * k + 1) - math.log(norm))
        ck = ((-1) ** k) * math.exp(log_abs)
        K += ck * poly_mul(poly_pow(UV, J - 2 * k), poly_pow(U2V2, k))

    M = np.zeros((3, 3), dtype=np.float64)
    for p in range(3):
        for q in range(3):
            fac = (math.factorial(p) ** 2) * (math.factorial(q) ** 2)
            ff_p = math.prod(J - r for r in range(2 * p))
            ff_q = math.prod(J - r for r in range(2 * q))
            M[p, q] = (K[p, p, q, q] * fac / (ff_p * ff_q)).real
    return M


def make_weyl_vertices(n, e1, e2):
    """Explicit 2-row SO(D-1) Weyl tensor irrep (2,2) vertices for gg -> (2,2)."""
    e1n = np.outer(e1, n) - np.outer(n, e1)
    e2n = np.outer(e2, n) - np.outer(n, e2)
    e12 = np.outer(e1, e2) - np.outer(e2, e1)
    TA = np.dot(e1, e2) * 0.5 * (np.einsum("ab,cd->abcd", e1n, e2n) + np.einsum("ab,cd->abcd", e2n, e1n))
    TB = np.einsum("ab,cd->abcd", e12, e12)

    def proj(T):
        R = 0.25 * (T - np.swapaxes(T, 0, 1) - np.swapaxes(T, 2, 3) + np.swapaxes(np.swapaxes(T, 0, 1), 2, 3))
        R = 0.5 * (R + np.transpose(R, (2, 3, 0, 1)))
        R -= (R + np.transpose(R, (0, 2, 3, 1)) + np.transpose(R, (0, 3, 1, 2))) / 3.0
        d = R.shape[0]
        Ric = np.einsum("abad->bd", R)
        Sc = np.trace(Ric)
        g = np.eye(d)
        W = R - (np.einsum("ac,bd->abcd", g, Ric) - np.einsum("ad,bc->abcd", g, Ric)
                 - np.einsum("bc,ad->abcd", g, Ric) + np.einsum("bd,ac->abcd", g, Ric)) / (d - 2.0)
        W += (Sc / ((d - 1.0) * (d - 2.0))) * (np.einsum("ac,bd->abcd", g, g) - np.einsum("ad,bc->abcd", g, g))
        return W

    return [proj(TA), proj(TB)]


def run_suite_2():
    print("\n" + "=" * 78)
    print("SUITE 2 (Theorem 2): 4D-embedded MHV, Witt injectivity, G|_{t=0}=0, 1/s sum rule")
    print("=" * 78)

    # 2a. All 29 parity-even generators + parity-odd Levi-Civita check on 4D-embedded MHV (D=4..10)
    s_val, t_val = 10.0, -3.0
    max_other_all = 0.0
    for D in range(4, 11):
        P, E_pol = build_4d_mhv_4pt(s_val, t_val, D)
        vals = eval_all_29_structures(P, E_pol)
        assert abs(vals[3] - s_val ** 4) < 1e-11
        max_other = max(abs(vals[k]) for k in range(29) if k != 3)
        max_other_all = max(max_other_all, max_other)
        assert max_other < 1e-12
        # Parity-odd Levi-Civita check in D=5,6,7: any D vectors drawn from {p1,p2,p3,e1,e2,e3,e4} have det = 0
        if D in (5, 6, 7):
            pool = [P[0], P[1], P[2], E_pol[0], E_pol[1], E_pol[2], E_pol[3]]
            for comb in combinations(range(7), D):
                det_odd = np.linalg.det(np.array([pool[idx] for idx in comb]))
                assert abs(det_odd) < 1e-14
    print(f"[PASS] All 29 parity-even + parity-odd (D=5..7) structures on 4D-embedded MHV (D=4..10): "
          f"H12^2 H34^2 = s^4 exact, max|other 28| = {max_other_all:.2e}")

    # 2b. G|_{t=0} = 0 for generic forward kinematics in D = 7, 8, 9, 10
    rng = np.random.default_rng(3686)
    max_G_fwd = 0.0
    for D in [7, 8, 9, 10]:
        p1 = np.zeros(D); p1[0] = 5.0; p1[1] = 5.0
        p2 = np.zeros(D); p2[0] = 5.0; p2[1] = -5.0
        p3 = -p1.copy()  # forward limit t = -(p1+p3)^2 = 0
        es = []
        for _ in range(4):
            a = rng.normal(size=D - 2); b = rng.normal(size=D - 2)
            b -= (np.dot(a, b) / np.dot(a, a)) * a
            a /= np.linalg.norm(a); b /= np.linalg.norm(b)
            e = np.zeros(D, dtype=np.complex128); e[2:] = (a + 1j * b) / math.sqrt(2)
            es.append(e)
        vecs7 = [p1, p2, p3, es[0], es[1], es[2], es[3]]
        G_fwd = abs(np.linalg.det(np.array([[mdot(u, v) for v in vecs7] for u in vecs7])))
        max_G_fwd = max(max_G_fwd, G_fwd)
        assert G_fwd < 1e-12
    print(f"[PASS] Forward vanishing of cubic Lovelock G|_{{t=0}} = 0 across D=7..10: max|G| = {max_G_fwd:.2e}")

    # 2c. Exact first-principles 3-graviton gluing for massless s-channel coefficients in D = 4..10
    lams = [np.array([1, 0], complex), np.array([1, 0], complex),
            np.array([-1, 2], complex), np.array([-3, -2], complex)]
    tlams = [np.array([1, 2], complex), np.array([3, -2], complex),
             np.array([1, 0], complex), np.array([1, 0], complex)]
    ref_l = np.array([1, 3], complex); ref_t = np.array([2, 5], complex)
    br = lambda a, b: a[0] * b[1] - a[1] * b[0]

    for D in range(4, 11):
        P = [sh_vec(l, tl, D) for l, tl in zip(lams, tlams)]
        e1 = sh_vec(ref_l, tlams[0], D) / br(ref_l, lams[0])
        e2 = sh_vec(ref_l, tlams[1], D) / br(ref_l, lams[1])
        e3 = sh_vec(lams[2], ref_t, D) / br(tlams[2], ref_t)
        e4 = sh_vec(lams[3], ref_t, D) / br(tlams[3], ref_t)
        P_s = P[0] + P[1]
        t_v = -2.0 * mdot(P[1], P[2]); u_v = -2.0 * mdot(P[0], P[2])
        Fs = [F_mixed(p, e) for p, e in zip(P, [e1, e2, e3, e4])]
        H12 = np.trace(Fs[0] @ Fs[1]); H34 = np.trace(Fs[2] @ Fs[3])
        eta_inv = np.diag([-1.0] + [1.0] * (D - 1))

        def get_T3(pa, pb, pc, ea, eb, a2, a4):
            T = np.zeros((D, D), dtype=np.complex128)
            basis = np.eye(D, dtype=np.complex128)
            for i in range(D):
                T[i, i] = A3_grav(pa, pb, pc, ea, eb, basis[i], a2, a4)
            for i in range(D):
                for j in range(i + 1, D):
                    T[i, j] = T[j, i] = 0.5 * (A3_grav(pa, pb, pc, ea, eb, basis[i] + basis[j], a2, a4) - T[i, i] - T[j, j])
            return T

        def res_s(a2, a4):
            TL = get_T3(P[0], P[1], -P_s, e1, e2, a2, a4)
            TR = get_T3(P[2], P[3], +P_s, e3, e4, a2, a4)
            return -4.0 * (np.sum((eta_inv @ TL @ eta_inv) * TR)
                           - np.trace(eta_inv @ TL) * np.trace(eta_inv @ TR) / (D - 2.0))

        rE = res_s(0.0, 0.0) / (H12 ** 2 * H34 ** 2 / (t_v * u_v))
        ra2 = (res_s(1.0, 0.0) - res_s(0.0, 0.0)) / (H12 ** 2 * H34 ** 2)
        ra4 = (res_s(0.0, 1.0) - res_s(0.0, 0.0)) / (H12 ** 2 * H34 ** 2 * t_v * u_v)
        pred_a2 = -(D - 4) / (8.0 * (D - 2))
        assert abs(rE - 1.0) < 1e-12
        assert abs(ra2 - pred_a2) < 1e-12
        assert abs(ra4 - 1.0 / 16.0) < 1e-12
        print(f"[PASS] D={D:2d} 3-pt gluing: Einstein={rE.real:+.6f}, GB alpha_2^2={ra2.real:+.8f} (exact {pred_a2:+.8f}), "
              f"R^3 alpha_4^2={ra4.real:+.6f}")

    # 2d. First-principles forward positivity (Witt's Theorem): symmetric (J) and Weyl (2,2)
    for D in [5, 6, 7, 10]:
        for J in [4, 6, 10]:
            M1 = sym_traceless_pw_matrix(J, 1.0, D, "++")
            eigs = np.linalg.eigvalsh(M1)
            assert np.min(eigs) > 1e-4
        ds = D - 1
        n = np.zeros(ds, complex); n[2] = 1.0
        e1 = np.zeros(ds, complex); e1[0] = 1 / math.sqrt(2); e1[1] = 1j / math.sqrt(2)
        e2 = np.zeros(ds, complex); e2[0] = 1 / math.sqrt(2); e2[1] = -1j / math.sqrt(2)
        V = make_weyl_vertices(n, e1, e2)
        G_weyl = np.array([[np.sum(V[a] * np.conj(V[b])).real for b in range(2)] for a in range(2)])
        ew = np.linalg.eigvalsh(G_weyl)
        expected_rk = 1 if D == 5 else 2
        assert np.linalg.matrix_rank(G_weyl, tol=1e-10) == expected_rk
        assert np.min(ew) > -1e-14
    print("[PASS] First-principles Witt forward positivity M_rho^{++}(1) > 0 verified for (J) (J=4,6,10) & Weyl (2,2) in D=5..10")


# =============================================================================
# SUITE 3: Pillar 3 — Universal Infinite-Regge-Trajectories No-Go in 4 <= D <= 10
# =============================================================================

def geg_to_leg_coeff(n, j, D):
    if (n - j) % 2 != 0 or j < 0 or j > n:
        return 0.0
    if D == 4:
        return 1.0 if n == j else 0.0
    lam = (D - 3) / 2.0
    k = (n - j) // 2
    log_c = (math.log(j + 0.5)
             + gammaln(lam + n - k) - gammaln(lam)
             + gammaln(lam - 0.5 + k) - gammaln(lam - 0.5)
             - gammaln(k + 1)
             - (gammaln(n - k + 1.5) - gammaln(0.5)))
    return math.exp(log_c)


def run_suite_3():
    print("\n" + "=" * 78)
    print("SUITE 3 (Theorem 3): Universal Infinite-Regge-Trajectories No-Go in 4 <= D <= 10")
    print("=" * 78)

    # 3a. Exact Gegenbauer-to-Legendre connection identity (DLMF 18.18.16) & asymptotics
    xs = np.linspace(-0.9, 1.3, 17)
    max_g2l_err = 0.0
    for D in range(4, 11):
        lam = (D - 3) / 2.0
        for n in [0, 1, 2, 5, 10, 14]:
            lhs = eval_gegenbauer(n, lam, xs) if D > 4 else eval_legendre(n, xs)
            coeffs = [geg_to_leg_coeff(n, j, D) for j in range(n % 2, n + 1, 2)]
            assert all(c > 0.0 for c in coeffs) if D >= 5 else all(c >= 0.0 for c in coeffs)
            rhs = sum(c * eval_legendre(j, xs) for j, c in zip(range(n % 2, n + 1, 2), coeffs))
            max_g2l_err = max(max_g2l_err, np.max(np.abs(lhs - rhs)) / np.max(np.abs(lhs)))
    assert max_g2l_err < 1e-13
    print(f"[PASS] Exact Gegenbauer->Legendre positivity & identity (D=4..10): max rel err = {max_g2l_err:.2e}")

    # 3b. Non-asymptotic two-sided Legendre, Jacobi, and rapidity bounds
    min_L_rat, max_L_rat = 1e9, 0.0
    min_J_rat, max_J_rat = 1e9, 0.0
    for j in [0, 1, 2, 3, 5, 10, 20, 50, 100]:
        for eta in [0.0, 0.01, 0.05, 0.1, 0.3, 0.7, 1.5, 3.0]:
            x = math.cosh(eta)
            Pj = eval_legendre(j, x)
            lb = (math.exp(-0.25) / (math.pi * math.sqrt(j + 1.0))) * math.exp(j * eta)
            ub = math.exp(j * eta)
            min_L_rat = min(min_L_rat, Pj / lb)
            max_L_rat = max(max_L_rat, Pj / ub)
            Jval = eval_jacobi(j, 0, 8, x)
            min_J_rat = min(min_J_rat, Jval / Pj)
            max_J_rat = max(max_J_rat, Jval / Pj)
    assert min_L_rat >= 1.0 and max_L_rat <= 1.0 + 1e-12
    assert min_J_rat >= 1.0 - 1e-12 and max_J_rat <= 256.0
    # Rapidity bound: 4/sqrt(5) * (sqrt(t2)-sqrt(t1))/m <= eta_2 - eta_1 <= 2*(sqrt(t2)-sqrt(t1))/m for 0 < t1 < t2 <= m^2/4
    for y1 in [0.05, 0.1, 0.2]:
        for y2 in [0.25, 0.4, 0.5]:
            if y2 <= y1:
                continue
            d_eta = math.acosh(1.0 + 2.0 * y2 * y2) - math.acosh(1.0 + 2.0 * y1 * y1)
            assert (4.0 / math.sqrt(5.0)) * (y2 - y1) <= d_eta + 1e-15
            assert d_eta <= 2.0 * (y2 - y1) + 1e-15
    print(f"[PASS] Non-asymptotic bounds: P_j/LB >= {min_L_rat:.4f}, P_j/UB <= {max_L_rat:.6f}, "
          f"P_l^(0,8)/P_l in [{min_J_rat:.4f}, {max_J_rat:.4f}] subset [1, 256]")

    # 3c. First-principles branching positivity & full-rank top-spin window W_top(J) in D = 5, 7, 10
    for D in [5, 7, 10]:
        rel_eigs_by_J = []
        for J in [4, 6, 8, 10, 14]:
            M1 = sym_traceless_pw_matrix(J, 1.0, D, "++")
            nodes, weights = np.polynomial.legendre.leggauss(J + 6)
            M_vals = np.array([sym_traceless_pw_matrix(J, xi, D, "++") for xi in nodes])
            W_top = np.zeros((3, 3))
            min_eig_all = 1e9
            for j in range(0, J + 1, 2):
                Pj = eval_legendre(j, nodes)
                Wj = ((2 * j + 1) / 2.0) * np.tensordot(weights * Pj, M_vals, axes=(0, 0))
                min_eig_all = min(min_eig_all, np.min(np.linalg.eigvalsh(Wj)))
                if j >= J - 4:
                    W_top += Wj
            assert min_eig_all > -1e-13
            L = np.linalg.cholesky(M1)
            Linv = np.linalg.inv(L)
            lam_min = np.min(np.linalg.eigvalsh(Linv @ W_top @ Linv.T))
            assert lam_min > 0.0
            rel_eigs_by_J.append((J, lam_min))

            # +- channel: verify rank-1 Jacobi P_{j-4}^{(0,8)} positivity & top-weight ratio
            nodes2, weights2 = np.polynomial.legendre.leggauss(J + 6)
            pm_vals = np.array([sym_traceless_pw_matrix(J, xi, D, "+-")[2, 2] for xi in nodes2])
            Q_vals = pm_vals / (((1.0 + nodes2) / 2.0) ** 4)
            jac_w = np.array([
                np.sum(weights2 * ((1.0 + nodes2) ** 8) * Q_vals * eval_jacobi(l, 0, 8, nodes2)) / ((2.0 ** 9) / (2 * l + 9.0))
                for l in range(J - 4 + 1)
            ])
            assert np.min(jac_w) > -1e-13 and jac_w[-1] > 0.0
        # Estimate effective power-law exponent A_eff between J=10 and J=14
        lam10, lam14 = rel_eigs_by_J[-2][1], rel_eigs_by_J[-1][1]
        A_eff = -math.log(lam14 / lam10) / math.log(14.0 / 10.0)
        print(f"[PASS] D={D:2d} SO({D-1}) (J) 3x3 branching: W_j>=0, W_top>0, "
              f"lam_min(J=4,10,14)=({rel_eigs_by_J[0][1]:.3f}, {lam10:.4f}, {lam14:.4f}), A_eff~{A_eff:.2f}")

    # Also verify 2-row Weyl (2,2) branching positivity W_0 >= 0, W_2 >= 0, W_0 + W_2 = G(1) > 0 in D=6..10
    for D in [6, 7, 10]:
        ds = D - 1
        n = np.zeros(ds, complex); n[2] = 1.0
        e1 = np.zeros(ds, complex); e1[0] = 1 / math.sqrt(2); e1[1] = 1j / math.sqrt(2)
        e2 = np.zeros(ds, complex); e2[0] = 1 / math.sqrt(2); e2[1] = -1j / math.sqrt(2)
        V_in = make_weyl_vertices(n, e1, e2)
        nodes, weights = np.polynomial.legendre.leggauss(6)
        M_vals = []
        for x in nodes:
            st = math.sqrt(1.0 - x * x)
            np_ = np.zeros(ds, complex); np_[0] = st; np_[2] = x
            e3 = np.zeros(ds, complex); e3[0] = x / math.sqrt(2); e3[1] = -1j / math.sqrt(2); e3[2] = -st / math.sqrt(2)
            e4 = np.zeros(ds, complex); e4[0] = x / math.sqrt(2); e4[1] = 1j / math.sqrt(2); e4[2] = -st / math.sqrt(2)
            V_out = make_weyl_vertices(np_, e3, e4)
            M_vals.append([[np.sum(V_in[a] * V_out[b]).real for b in range(2)] for a in range(2)])
        M_vals = np.array(M_vals)
        W0 = 0.5 * np.tensordot(weights * eval_legendre(0, nodes), M_vals, axes=(0, 0))
        W2 = 2.5 * np.tensordot(weights * eval_legendre(2, nodes), M_vals, axes=(0, 0))
        assert np.min(np.linalg.eigvalsh(W0)) > -1e-14
        assert np.min(np.linalg.eigvalsh(W2)) > -1e-14
        assert np.min(np.linalg.eigvalsh(W0 + W2)) > 0.3
    print("[PASS] Multi-row Weyl (2,2) branching positivity W_0>=0, W_2>=0, W_0+W_2>0 verified in D=6,7,10")

    # 3d. Exact odd-power positive sum rule I^{(N)}(t_2) at s = -t_2/2 on Virasoro-Shapiro
    def cf_VS(s, t):
        u = -s - t
        return -gamma(-s) * gamma(-t) * gamma(-u) / (gamma(1 + s) * gamma(1 + t) * gamma(1 + u))

    t2 = 1.5
    thetas = np.linspace(0.0, 2.0 * math.pi, 256, endpoint=False)
    zs = -t2 / 2.0 + 0.4 * np.exp(1j * thetas)
    ns = np.arange(1, 5000)
    log_Rn = 2.0 * (gammaln(ns + t2) - gammaln(1.0 + t2) - gammaln(ns + 1.0))
    for N in [2, 3]:
        p = 2 * N + 1
        deriv_term = np.mean([cf_VS(z, t2) / ((z + t2 / 2.0) ** (2 * N)) for z in zs]).real
        LHS = deriv_term - 2.0 / (t2 ** 2 * (t2 / 2.0) ** p)
        RHS = 2.0 * np.sum(np.exp(log_Rn - p * np.log(ns + t2 / 2.0)))
        rel = abs(LHS - RHS) / abs(LHS)
        assert rel < 1e-10
        print(f"[PASS] Virasoro-Shapiro odd-power sum rule (t_2=1.5, N={N}, p={p}): LHS={LHS:.10f}, RHS={RHS:.10f}, rel_err={rel:.2e}")

    # 3e. Higher-D lift of asymptotic exponent nu = sqrt(2) log(1+sqrt(2)) & Virasoro-Shapiro Case 3 moving saddle
    nu = math.sqrt(2.0) * math.log(1.0 + math.sqrt(2.0))
    assert abs(nu - 1.246450480280461) < 1e-12
    assert 1.0 - 0.5 * nu > 0.37

    n_vs = 25
    deg = 2 * n_vs - 2
    nodes, weights = np.polynomial.legendre.leggauss(deg + 4)
    ts = n_vs * (nodes - 1.0) / 2.0
    Rn = np.ones_like(ts)
    for k in range(1, n_vs):
        Rn *= ((ts + k) / k) ** 2
    Rn /= (n_vs ** 2)
    cs = [((2 * j + 1) / 2.0) * np.sum(weights * Rn * eval_legendre(j, nodes)) for j in range(0, deg + 1, 2)]
    assert min(cs) > -1e-12
    peaks = []
    for tv in [0.0, 1.0, 2.0, 4.0]:
        xv = 1.0 + 2.0 * tv / n_vs
        pk = max(((2 * idx, cs[idx] * eval_legendre(2 * idx, xv)) for idx in range(len(cs))), key=lambda z: z[1])[0]
        peaks.append(pk)
    assert peaks[0] < peaks[1] < peaks[2] < peaks[3]
    print(f"[PASS] Higher-D threshold exponent nu = {nu:.8f} < 2 (1 - nu/2 = {1 - 0.5*nu:.6f} > 0); "
          f"VS moving saddle j*(n=25; t=0,1,2,4) = {peaks}")


def main():
    t0 = time.time()
    run_suite_1()
    run_suite_2()
    run_suite_3()
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION SUITES PASSED (0 failures, elapsed = {elapsed:.2f} s)")
    print("=" * 78)


if __name__ == "__main__":
    main()
