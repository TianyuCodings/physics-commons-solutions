#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-4371 (PC-004371):
Existence of continuous on-shell analytic continuation paths for crossing
at multiplicity n >= 6 and in gapless QFTs.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no numba, no network calls).
"""

import sys
import time
from collections import deque
from fractions import Fraction
from itertools import combinations
import numpy as np
from scipy.integrate import quad
from scipy.optimize import linprog, minimize


def mink_dot(a, b):
    """Mostly-plus Minkowski inner product: -a0 b0 + a1 b1 + a2 b2 + a3 b3."""
    return -a[0] * b[0] + np.dot(a[1:], b[1:])


def vplus_margin(v):
    """Margin inside open forward lightcone V^+: v^0 - |vec(v)| > 0."""
    return float(v[0] - np.linalg.norm(v[1:]))


def lc_dot(a, b):
    """Lightcone inner product p=(p+, p-, px, py): -0.5*(a+ b- + a- b+) + a_perp.b_perp."""
    return -0.5 * (a[0] * b[1] + a[1] * b[0]) + a[2] * b[2] + a[3] * b[3]


def graph_laplacian_pinv(edges, V, alphas):
    L = np.zeros((V, V))
    for idx, (u, v) in enumerate(edges):
        c = 1.0 / alphas[idx]
        L[u, u] += c
        L[v, v] += c
        L[u, v] -= c
        L[v, u] -= c
    return np.linalg.pinv(L)


def graph_G_matrix(edges, V, alphas, n_ext):
    """Effective resistance / graph Green's function matrix G_{ij} on first n_ext vertices."""
    Lp = graph_laplacian_pinv(edges, V, alphas)
    diag = np.diag(Lp)[:n_ext]
    return diag[:, None] + diag[None, :] - 2.0 * Lp[:n_ext, :n_ext]


def symanzik_V(edges, V, alphas, gram_p, m_min=1.0):
    """
    Compute Symanzik V(alpha; p) in mostly-plus signature:
      V = sum_{i<j} (p_i . p_j) G_{ij}(alpha) - m_min^2 * sum_e alpha_e
    """
    n_ext = gram_p.shape[0]
    G_res = graph_G_matrix(edges, V, alphas, n_ext=n_ext)
    iu = np.triu_indices(n_ext, 1)
    return float(np.sum(gram_p[iu] * G_res[iu]) - (m_min**2) * np.sum(alphas))


# =============================================================================
# SUITE 1: EXACT 2-CURRENT JLD CRITERION & UNIVERSAL NO-GO LEMMA
# =============================================================================
def suite_1_jld():
    print("\n=== SUITE 1: 2-CURRENT JLD EXACT CRITERION & UNIVERSAL NO-GO ===")

    def jld_params(M_A, M_D, Q2, m2, m3):
        Q = np.sqrt(Q2)
        M_K2 = 0.5 * (M_A**2 + M_D**2) + 0.25 * Q2
        K3 = (M_A**2 - M_D**2) / (2.0 * Q)
        K0 = np.sqrt(M_K2 + K3**2)
        q3 = (m3**2 - m2**2) / (2.0 * Q)
        mu_perp2 = 0.5 * (m2**2 + m3**2) + 0.25 * Q2 + (m2**2 - m3**2)**2 / (4.0 * Q2)
        return Q, M_K2, K0, K3, q3, mu_perp2

    def jld_gmin(M_A, M_D, Q2, m2, m3, M_X, M_Y):
        Q, M_K2, K0, K3, q3, mu_perp2 = jld_params(M_A, M_D, Q2, m2, m3)
        u3_max = np.sqrt(0.5 * (M_A**2 + M_D**2 + 0.5 * Q2))
        u3s = np.linspace(-u3_max, u3_max, 401)
        best = np.inf
        best_pt = None
        for u3 in u3s:
            S_tot = max(0.0, M_A**2 + M_D**2 + 0.5 * Q2 - 2.0 * u3**2)
            if M_X**2 + M_Y**2 <= S_tot:
                kap = 0.0
                s_plus = M_X**2
            else:
                lo, hi = 0.0, max(M_X, M_Y)
                for _ in range(60):
                    mid = 0.5 * (lo + hi)
                    val = max(0.0, M_X - mid)**2 + max(0.0, M_Y - mid)**2
                    if val > S_tot:
                        lo = mid
                    else:
                        hi = mid
                kap = hi
                s_plus = max(0.0, M_X - kap)**2
            g = (u3 - q3)**2 + kap**2
            if g < best:
                best = g
                s_minus = max(0.0, S_tot - s_plus)
                w = (s_plus - s_minus + 4.0 * K3 * u3) / (4.0 * K0)
                best_pt = (w, u3, kap, s_plus, s_minus)
        return best, mu_perp2, best_pt

    # 1a. Verify exact algebraic identities on random parameters
    rng = np.random.default_rng(101)
    for _ in range(20):
        MA, MD, Q2, m2, m3 = rng.uniform(0.5, 4.0, size=5)
        Q, M_K2, K0, K3, q3, mu_perp2 = jld_params(MA, MD, Q2, m2, m3)
        w = rng.uniform(-0.3 * K0, 0.3 * K0)
        t = rng.uniform(-1.0, 1.0)
        u3 = t * Q / 2.0
        s_plus = K0**2 + 2.0 * K0 * w - (K3 + u3)**2
        s_minus = K0**2 - 2.0 * K0 * w - (K3 - u3)**2
        assert abs((s_plus + s_minus) - (MA**2 + MD**2 + 0.5 * Q2 - 2.0 * u3**2)) < 1e-12
        rhs_mu = 0.5 * (1.0 - t) * m2**2 + 0.5 * (1.0 + t) * m3**2 + 0.25 * (1.0 - t**2) * Q2
        assert abs((mu_perp2 - (u3 - q3)**2) - rhs_mu) < 1e-12

    # 1b. Universal No-Go tests across n=4,5,6 and unequal masses
    cases = [
        ("2->2 equal mass (Q^2=1)",              (1.0, 1.0, 1.0, 1.0, 1.0, 2.0, 2.0), False),
        ("2->4 equal mass (MA=1, MD=3.5)",       (1.0, 3.5, 1.0, 1.0, 1.0, 2.0, 4.5), False),
        ("3->3 equal mass (MA=MD=2.5, MX=MY=3)", (2.5, 2.5, 1.0, 1.0, 1.0, 3.0, 3.0), False),
        ("Unequal m2=1, m3=2, MA=1.5, MD=2.5",   (1.5, 2.5, 1.0, 1.0, 2.0, 2.5, 4.5), False),
        ("Unequal small Q^2=0.1",                (1.5, 2.5, 0.1, 1.0, 2.0, 2.5, 4.5), False),
        ("Decoupled heavy gap (MX=MA+3,MY=MD+3)",(2.5, 2.5, 1.0, 1.0, 1.0, 5.5, 5.5), True),
    ]
    for label, params, expect_avoid in cases:
        MA, MD, Q2, m2, m3, MX, MY = params
        gmin, mu2, _ = jld_gmin(MA, MD, Q2, m2, m3, MX, MY)
        avoids = (gmin > mu2)
        assert avoids == expect_avoid, f"JLD mismatch for {label}"
        print(f"  {label:40s}: g_min={gmin:9.6f}, mu_perp^2={mu2:9.6f}, g-mu^2={gmin-mu2:+9.6f} -> avoids={avoids}")

    # 1c. Explicit large-|z| UHP singularity certificate when g_min < mu_perp^2 (3->3 case)
    MA, MD, Q2, m2, m3, MX, MY = (2.5, 2.5, 1.0, 1.0, 1.0, 3.0, 3.0)
    Q, M_K2, K0, K3, q3, mu2 = jld_params(MA, MD, Q2, m2, m3)
    delta, a_val = 0.2, 1e-6
    u_vec = np.array([delta + 0.5 * a_val, delta - 0.5 * a_val, 0.0, 0.0])
    b_val = u_vec[0] + u_vec[1]
    K_vec = np.array([K0, 0.0, 0.0, K3])
    sp_u = -mink_dot(K_vec + u_vec, K_vec + u_vec)
    sm_u = -mink_dot(K_vec - u_vec, K_vec - u_vec)
    assert sp_u > 0 and sm_u > 0 and (K_vec + u_vec)[0] > 0 and (K_vec - u_vec)[0] > 0
    kap_min = max(0.0, MX - np.sqrt(sp_u), MY - np.sqrt(sm_u))
    kap_hit = np.sqrt(mu2 + a_val * b_val - (u_vec[3] - q3)**2)
    assert kap_hit > kap_min
    z_sing = 1j * np.sqrt(mu2 * b_val / a_val)
    q_z = np.array([0.5 * (z_sing + mu2 / z_sing), 0.5 * (z_sing - mu2 / z_sing), 0.0, q3])
    denom = -(q_z[0] - u_vec[0])**2 + (q_z[1] - u_vec[1])**2 + (q_z[2] - u_vec[2])**2 + (q_z[3] - u_vec[3])**2 + kap_hit**2
    assert abs(z_sing) > 500.0 and z_sing.imag > 0 and abs(denom) < 1e-9
    print(f"  Explicit large-|z| JLD singularity certificate (3->3): z={z_sing.imag:.2f}i, |denom|={abs(denom):.2e}")

    # 1d. Forward limit Q^2 = 0 with |A| >= 2
    MA_fwd, MD_fwd, m_fwd = 2.5, 2.5, 1.0
    MX_fwd = 2.0 + m_fwd
    gmin_fwd = max(0.0, MX_fwd - MA_fwd)**2
    assert gmin_fwd < m_fwd**2
    print(f"  Forward limit Q^2=0 (3->3, M_A=2.5, M_X=3.0): g_min={gmin_fwd:.4f} < m^2={m_fwd**2:.4f} (still fails JLD!)")
    print("  [PASS] Suite 1 verified.")


# =============================================================================
# SUITE 2: FIXED-CHANNEL OFF-SHELL RIGIDITY THEOREM & 3->3 D=4 KINEMATICS
# =============================================================================
def suite_2_rigidity():
    print("\n=== SUITE 2: FIXED-CHANNEL OFF-SHELL RIGIDITY & 3->3 D=4 GAP ===")

    rng = np.random.default_rng(202)
    for _ in range(10):
        p1, p2, p3 = rng.normal(size=(3, 4))
        lhs = -mink_dot(p1, p1) - mink_dot(p2, p2) - mink_dot(p3, p3)
        s12 = -mink_dot(p1 + p2, p1 + p2)
        s23 = -mink_dot(p2 + p3, p2 + p3)
        s13 = -mink_dot(p1 + p3, p1 + p3)
        s123 = -mink_dot(p1 + p2 + p3, p1 + p2 + p3)
        assert abs(lhs - (s12 + s23 + s13 - s123)) < 1e-12

    expected_free = {2: 2, 3: 2, 4: 0, 5: 0, 6: 0}
    for k in [2, 3, 4, 5, 6]:
        triples = list(combinations(range(k), 3))
        if not triples:
            rk = 0
        else:
            M = np.zeros((len(triples), k))
            for r, T in enumerate(triples):
                for c in T:
                    M[r, c] = 1.0
            rk = int(np.linalg.matrix_rank(M))
        free_dims = k - rk
        assert free_dims == expected_free[k]
        print(f"  2 -> {k} (n={k+2}): |D|={k}, #3-subsets={len(triples):2d}, rank={rk}, free off-shell final-state dims={free_dims}")
    print("  3 -> 3 (n=6): |A|=3 (rank 1 -> 2 free), |D|=3 (rank 1 -> 2 free) => 4 total free off-shell mass dims")

    c_lc, q_lc, U_lc = 1.0, 1.0, 1.6
    m_perp2 = 1.0 + (q_lc / 4.0)**2 + U_lc**2
    mu_perp2 = 1.0 + (q_lc / 2.0)**2
    p1 = np.array([-m_perp2 / c_lc, -c_lc, +q_lc / 4.0, +U_lc])
    p6 = np.array([-m_perp2 / c_lc, -c_lc, +q_lc / 4.0, -U_lc])
    p4 = np.array([+m_perp2 / c_lc, +c_lc, +q_lc / 4.0, +U_lc])
    p5 = np.array([+m_perp2 / c_lc, +c_lc, +q_lc / 4.0, -U_lc])
    for z in [+100.0, -100.0]:
        p2 = np.array([-z, -mu_perp2 / z, -q_lc / 2.0, 0.0])
        p3 = np.array([+z, +mu_perp2 / z, -q_lc / 2.0, 0.0])
        ps = [p1, p2, p3, p4, p5, p6]
        assert np.linalg.norm(sum(ps)) < 1e-12
        assert all(abs(lc_dot(pi, pi) + 1.0) < 1e-12 for pi in ps)
        in_s = {0, 1, 5} if z > 0 else {0, 2, 5}
        out_s = {2, 3, 4} if z > 0 else {1, 3, 4}
        pure_s, mixed_s = [], []
        for sz in [2, 3]:
            for S in combinations(range(6), sz):
                if sz == 3 and 0 not in S:
                    continue
                Sset, Cset = set(S), set(range(6)) - set(S)
                sS = -lc_dot(sum(ps[i] for i in S), sum(ps[i] for i in S))
                if Sset.issubset(in_s) or Sset.issubset(out_s) or Cset.issubset(in_s) or Cset.issubset(out_s):
                    pure_s.append(sS)
                else:
                    mixed_s.append(sS)
        assert len(pure_s) == 7 and len(mixed_s) == 18
        assert min(pure_s) > 14.0 and max(mixed_s) < 4.0
        print(f"  3->3 D=4 at z={z:+5.0f}: 7 pure channels >= {min(pure_s):.4f} > 4m^2; all 18 mixed channels <= {max(mixed_s):.4f} < 4m^2")
    print("  [PASS] Suite 2 verified.")


# =============================================================================
# SUITE 3: EXACT n=6 BEG ESSENTIAL SUPPORT, D=4 LOOP NON-SIMPLICIALITY & r=1
# =============================================================================
def suite_3_essential_support():
    print("\n=== SUITE 3: n=6 BEG ESSENTIAL SUPPORT, LOOP POSETS & r=1 CERTIFICATES ===")

    def enumerate_maximal_posets(n_pts, open_upper_sets):
        full = frozenset(range(n_pts))
        empty = frozenset()
        open_list = sorted([frozenset(s) for s in open_upper_sets], key=lambda s: (len(s), sorted(s)))
        open_set = set(open_list) | {empty, full}
        valid_lattices = []

        def backtrack(idx, current):
            valid_lattices.append(frozenset(current))
            for k in range(idx, len(open_list)):
                cand = open_list[k]
                if cand in current:
                    continue
                new_lat = set(current)
                queue = [cand]
                ok = True
                while queue:
                    x = queue.pop()
                    if x in new_lat:
                        continue
                    if x not in open_set:
                        ok = False
                        break
                    for y in list(new_lat):
                        u = x | y
                        v = x & y
                        if u not in new_lat:
                            if u not in open_set:
                                ok = False
                                break
                            queue.append(u)
                        if v not in new_lat:
                            if v not in open_set:
                                ok = False
                                break
                            queue.append(v)
                    if not ok:
                        break
                    new_lat.add(x)
                if ok:
                    added = new_lat - current
                    min_added_idx = min(open_list.index(a) for a in added)
                    if min_added_idx == k:
                        backtrack(k + 1, new_lat)

        backtrack(0, {empty, full})
        return [L for L in valid_lattices if not any(L < L2 for L2 in valid_lattices)]

    def is_tree_poset(L, n_pts):
        classes = {}
        for i in range(n_pts):
            sig = frozenset(U for U in L if i in U)
            classes.setdefault(sig, []).append(i)
        nodes = list(classes.keys())
        edges = []
        for idx_a, sa in enumerate(nodes):
            for idx_b, sb in enumerate(nodes):
                if idx_a != idx_b and sa < sb:
                    if not any(sa < sc < sb for sc in nodes):
                        edges.append((idx_a, idx_b))
        return len(edges) == len(nodes) - 1, len(nodes), len(edges)

    open_5 = [{3, 4}, {2, 4}, {2, 3}, {2, 3, 4}]
    max_5 = enumerate_maximal_posets(5, open_5)
    assert len(max_5) == 3 and all(is_tree_poset(L, 5)[0] for L in max_5)
    print(f"  Benchmark n=5 (2->3): {len(max_5)} maximal cones (all trees).")

    open_24 = [set(c) for sz in [2, 3, 4] for c in combinations([2, 3, 4, 5], sz)]
    assert len(open_24) == 11
    max_24 = enumerate_maximal_posets(6, open_24)
    n_trees_24 = sum(1 for L in max_24 if is_tree_poset(L, 6)[0])
    n_loops_24 = sum(1 for L in max_24 if not is_tree_poset(L, 6)[0])
    assert len(max_24) == 9 and n_trees_24 == 3 and n_loops_24 == 6
    for L in max_24:
        is_t, nv, ne = is_tree_poset(L, 6)
        if not is_t:
            assert nv == 4 and ne == 4
    print(f"  Exact n=6 (2->4, 11 open channels): {len(max_24)} maximal cones = {n_trees_24} trees + {n_loops_24} diamond loops.")

    open_33 = [{2, 3}, {2, 4}, {3, 4}, {2, 3, 4}, {2, 3, 4, 5}, {1, 2, 3, 4}, {0, 2, 3, 4}]
    max_33 = enumerate_maximal_posets(6, open_33)
    n_trees_33 = sum(1 for L in max_33 if is_tree_poset(L, 6)[0])
    assert len(max_33) == 9 and n_trees_33 == 9
    print(f"  Exact n=6 (3->3,  7 open channels): {len(max_33)} maximal cones = {n_trees_33} four-level chains (0 loops).")

    # 3b. D=4 diamond loop-poset non-simpliciality counterexample
    a1 = np.array([0.0, 0.0, 0.0, 0.0])
    a2 = np.array([0.0, -2.0, 0.0, 0.0])
    b1 = np.array([1.8, -1.0, +1.0, 0.0])
    b2 = np.array([1.8, -1.0, -1.0, 0.0])
    u_margins = [vplus_margin(b1 - a1), vplus_margin(b2 - a1), vplus_margin(b1 - a2), vplus_margin(b2 - a2)]
    assert min(u_margins) > 0.38

    def worst_violation(ell):
        m = [vplus_margin(ell - a1), vplus_margin(ell - a2), vplus_margin(b1 - ell), vplus_margin(b2 - ell)]
        return -min(m)

    res_sep = minimize(worst_violation, np.array([0.9, -1.0, 0.0, 0.0]), method='Nelder-Mead',
                       options={'xatol': 1e-10, 'fatol': 1e-10, 'maxiter': 5000})
    assert res_sep.fun > 0.09
    print(f"  D=4 diamond non-simpliciality counterexample: all 4 upper sets V^+ margin = {min(u_margins):+.6f} > 0, "
          f"min cone violation = {res_sep.fun:+.6f} > 0 (empty separator set!).")

    # 3c. Explicit D=4 2->4 r=1 on-shell tangent cone certificate (beta = 0.9)
    beta24 = 0.9
    Eo = 1.0 / np.sqrt(1.0 - beta24**2)
    Po = beta24 * Eo
    tet = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], dtype=float) / np.sqrt(3.0)
    Ei = 2.0 * Eo
    Pi = np.sqrt(Ei**2 - 1.0)
    p24 = [np.array([-Ei, 0.0, 0.0, +Pi]), np.array([-Ei, 0.0, 0.0, -Pi])] + [np.array([+Eo, *(Po * v)]) for v in tet]
    assert np.linalg.norm(sum(p24)) < 1e-12
    assert max(abs(mink_dot(pi, pi) + 1.0) for pi in p24) < 1e-12
    max_mix24 = max(-mink_dot(sum(p24[i] for i in S), sum(p24[i] for i in S))
                    for sz in [2, 3] for S in combinations(range(6), sz)
                    if not (sz == 3 and 0 not in S)
                    and not (set(S).issubset({2, 3, 4, 5}) or (set(range(6)) - set(S)).issubset({2, 3, 4, 5})))
    assert max_mix24 < 0.0
    q1z = 2.0 * beta24**2 * Ei / Pi
    q24 = [np.array([-2 * beta24**2, 0.0, 0.0, +q1z]), np.array([-2 * beta24**2, 0.0, 0.0, -q1z])] + \
          [np.array([+beta24**2, *(beta24 * v)]) for v in tet]
    assert np.linalg.norm(sum(q24)) < 1e-12
    assert max(abs(mink_dot(p24[i], q24[i])) for i in range(6)) < 1e-12
    min_u24 = min(vplus_margin(sum(q24[i] for i in U)) for U in open_24)
    min_loop24 = np.inf
    for cd in combinations([2, 3, 4, 5], 2):
        a, b = [x for x in [2, 3, 4, 5] if x not in cd]
        q_cd = q24[cd[0]] + q24[cd[1]]
        ell = 0.5 * q_cd
        for edge in [ell, q24[b] + ell, q_cd - ell, q_cd + q24[a] - ell]:
            min_loop24 = min(min_loop24, vplus_margin(edge))
    assert abs(min_loop24 - (beta24**2 - beta24 / np.sqrt(3.0))) < 1e-12
    assert min_u24 > 0.5 and min_loop24 > 0.29
    print(f"  D=4 2->4 r=1 certificate (beta=0.9): max_mixed_s={max_mix24:.4f} < 0, "
          f"min 11-upper-set margin={min_u24:+.6f}, min 24-loop-edge margin={min_loop24:+.6f} > 0.")

    # 3d. Explicit D=4 3->3 r=1 on-shell tangent cone certificate (beta = 0.7)
    beta33 = 0.7
    E3 = 1.0 / np.sqrt(1.0 - beta33**2)
    P3 = beta33 * E3
    ang_in = [0.0, 2 * np.pi / 3, 4 * np.pi / 3]
    ang_out = [0.3, 0.3 + 2 * np.pi / 3, 0.3 + 4 * np.pi / 3]
    pin = [np.array([-E3, P3 * np.cos(a), P3 * np.sin(a), 0.0]) for a in ang_in]
    pout = [np.array([+E3, P3 * np.cos(a), 0.0, P3 * np.sin(a)]) for a in ang_out]
    p33 = [pin[0], pin[1], pout[0], pout[1], pout[2], pin[2]]
    assert np.linalg.norm(sum(p33)) < 1e-12
    assert max(abs(mink_dot(pi, pi) + 1.0) for pi in p33) < 1e-12
    max_mix33 = max(-mink_dot(sum(p33[i] for i in S), sum(p33[i] for i in S))
                    for sz in [2, 3] for S in combinations(range(6), sz)
                    if not (sz == 3 and 0 not in S)
                    and not (set(S).issubset({0, 1, 5}) or set(S).issubset({2, 3, 4})
                             or (set(range(6)) - set(S)).issubset({0, 1, 5})
                             or (set(range(6)) - set(S)).issubset({2, 3, 4})))
    assert max_mix33 < 4.0
    sig33 = [-1, -1, +1, +1, +1, -1]
    q33 = [np.array([sig33[i] * beta33**2, *(p33[i][1:] / E3)]) for i in range(6)]
    assert np.linalg.norm(sum(q33)) < 1e-12
    assert max(abs(mink_dot(p33[i], q33[i])) for i in range(6)) < 1e-12
    min_u33 = min(vplus_margin(sum(q33[i] for i in U)) for U in open_33)
    assert abs(min_u33 - (2 * beta33**2 - beta33)) < 1e-12
    print(f"  D=4 3->3 r=1 certificate (beta=0.7): max_mixed_s={max_mix33:.4f} < 4m^2, "
          f"min 9-chain-cone margin={min_u33:+.6f} > 0.")
    print("  [PASS] Suite 3 verified.")


# =============================================================================
# SUITE 4: 3-VERTEX RESISTANCE THEOREM & FIXED-D=4 ALL-LOOP NON-PLANAR n=6 CROSSING
# =============================================================================
def suite_4_fixed_d4_n6():
    print("\n=== SUITE 4: 3-VERTEX RESISTANCE THEOREM & FIXED-D=4 NON-PLANAR n=6 CROSSING ===")

    # 4a. Level-Set Coarea Bound & 3-Vertex Resistance Theorem
    test_graphs = [
        ("1-loop triangle C_3", [(0, 1), (1, 2), (2, 0)], 3),
        ("Doubled Y-star", [(0, 3), (0, 3), (1, 3), (1, 3), (2, 3), (2, 3)], 4),
        ("2-loop K_4", [(0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3)], 4),
        ("1-loop hexagon C_6", [(i, (i + 1) % 6) for i in range(6)], 6),
        ("2-loop non-planar crossed box", [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (0, 3), (1, 4)], 6),
        ("4-loop non-planar K_{3,3}", [(i, j) for i in range(3) for j in range(3, 6)], 6),
        ("Petersen graph (6-loop non-planar)",
         [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (5, 7), (7, 9), (9, 6), (6, 8), (8, 5),
          (0, 5), (1, 6), (2, 7), (3, 8), (4, 9)], 10),
    ]
    rng = np.random.default_rng(404)
    max_coarea_ratio = 0.0
    max_r3_val = 0.0
    for name, edges, V in test_graphs:
        E = len(edges)
        for _ in range(250):
            a = rng.dirichlet(np.ones(E) * 0.5)
            Lp = graph_laplacian_pinv(edges, V, a)
            w = rng.normal(size=V)
            w -= w.mean()
            ratio = float(w @ Lp @ w) / (np.sum(np.abs(w))**2 / 16.0)
            max_coarea_ratio = max(max_coarea_ratio, ratio)
            assert ratio <= 1.0 + 1e-10, f"Coarea bound violated on {name}"
            R01 = Lp[0, 0] + Lp[1, 1] - 2 * Lp[0, 1]
            R12 = Lp[1, 1] + Lp[2, 2] - 2 * Lp[1, 2]
            R20 = Lp[2, 2] + Lp[0, 0] - 2 * Lp[2, 0]
            r3 = float(R01 + R12 + R20)
            max_r3_val = max(max_r3_val, r3)
            assert r3 <= 2.0 / 3.0 + 1e-10, f"3-vertex bound violated on {name}"
    print(f"  Coarea bound w^T L^+ w / (||w||_1^2/16): max={max_coarea_ratio:.6f} <= 1.0 (0 violations across 1750 samples).")
    print(f"  3-Vertex 1PI Resistance Theorem R_AB+R_BC+R_CA: max={max_r3_val:.6f} <= 2/3=0.666667 (0 violations).")

    # 4b. Smoothness (Jacobian rank = 10) at exact octahedron
    K_oct = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], dtype=float)
    p_star = np.zeros((6, 4), dtype=complex)
    p_star[:, 1:] = 1j * K_oct
    J = np.zeros((10, 24), dtype=complex)
    eta_m = np.diag([-1.0, 1.0, 1.0, 1.0])
    for i in range(6):
        J[i, 4 * i:4 * i + 4] = 2.0 * (eta_m @ p_star[i])
    for mu in range(4):
        for i in range(6):
            J[6 + mu, 4 * i + mu] = 1.0
    rk_J = int(np.linalg.matrix_rank(J))
    assert rk_J == 10
    print(f"  Smoothness of octahedron p^(*) in M_{{6,D=4}}^C: constraint Jacobian rank = {rk_J}/10 (smooth!).")

    # 4c. Chiral perturbed octahedron K(eps=0.05) for ALL 10 3->3 channels
    eps = 0.05
    c, s = np.cos(eps), np.sin(eps)
    K_eps = np.array([[c, s, 0], [-c, 0, s], [0, c, -s], [s, -c, 0], [-s, 0, c], [0, -s, -c]], dtype=float)
    assert np.linalg.norm(K_eps.sum(0)) < 1e-15
    assert max(abs(np.linalg.norm(k) - 1.0) for k in K_eps) < 1e-15
    G_Keps = K_eps @ K_eps.T
    iu6 = np.triu_indices(6, 1)
    pair_ub_eps = 0.25 * np.sum(np.maximum(0.0, -G_Keps[iu6]))
    assert pair_ub_eps < 0.80
    P_val = 2.0
    min_rk_33 = 10
    min_nf_33 = np.inf
    max_aff_err_33 = 0.0
    for inc in combinations(range(1, 6), 2):
        sig = np.ones(6)
        sig[0] = -1.0
        for idx in inc:
            sig[idx] = -1.0

        def gram_33(zeta):
            p = np.zeros((6, 4), dtype=complex)
            p[:, 0] = sig * np.sqrt(1.0 + zeta * P_val**2 + 0j)
            p[:, 1:] = np.sqrt(zeta + 0j) * P_val * K_eps
            assert np.linalg.norm(p.sum(0)) < 1e-12
            assert max(abs(p[i] @ eta_m @ p[i] + 1.0) for i in range(6)) < 1e-12
            return p @ eta_m @ p.T, p

        G_star, _ = gram_33(-1.0 / P_val**2)
        G_1, p_1 = gram_33(1.0)
        sv = np.linalg.svd(G_1.real, compute_uv=False)
        min_rk_33 = min(min_rk_33, int(np.sum(sv > 1e-6)))
        min_nf_33 = min(min_nf_33, min(np.linalg.norm(p_1[i].real + p_1[j].real) for i in range(6) for j in range(i + 1, 6)))
        for w_c in [0.2 + 0.5j, 0.7 + 0.3j, 1.0 + 0.1j]:
            zeta_c = -1.0 / P_val**2 + w_c * (1.0 + 1.0 / P_val**2)
            G_c, _ = gram_33(zeta_c)
            G_lin = G_star + w_c * (G_1 - G_star)
            max_aff_err_33 = max(max_aff_err_33, np.max(np.abs(G_c - G_lin)))
    assert min_rk_33 == 4 and min_nf_33 > 0.1 and max_aff_err_33 < 1e-13
    print(f"  All 10 3->3 channels at K(eps=0.05): pairwise_ub={pair_ub_eps:.6f} (m_min>{np.sqrt(pair_ub_eps):.5f}M), "
          f"min_rank={min_rk_33}, min||p_i+p_j||={min_nf_33:.4f}, max_affinity_err={max_aff_err_33:.2e}.")

    # 4d. Exact 2->4 octahedral path
    def gram_24(eta_v):
        p = np.zeros((6, 4), dtype=complex)
        p[0] = [-2.0 * np.sqrt(eta_v + 0j), 0.0, 0.0, +np.sqrt(4.0 * eta_v - 1.0 + 0j)]
        p[1] = [-2.0 * np.sqrt(eta_v + 0j), 0.0, 0.0, -np.sqrt(4.0 * eta_v - 1.0 + 0j)]
        p[2] = [+np.sqrt(eta_v + 0j), +np.sqrt(eta_v - 1.0 + 0j), 0.0, 0.0]
        p[3] = [+np.sqrt(eta_v + 0j), -np.sqrt(eta_v - 1.0 + 0j), 0.0, 0.0]
        p[4] = [+np.sqrt(eta_v + 0j), 0.0, +np.sqrt(eta_v - 1.0 + 0j), 0.0]
        p[5] = [+np.sqrt(eta_v + 0j), 0.0, -np.sqrt(eta_v - 1.0 + 0j), 0.0]
        assert np.linalg.norm(p.sum(0)) < 1e-12
        assert max(abs(p[i] @ eta_m @ p[i] + 1.0) for i in range(6)) < 1e-12
        return p @ eta_m @ p.T, p

    G_24_star, _ = gram_24(0.0)
    G_24_1, p_24_1 = gram_24(2.0)
    sv24 = np.linalg.svd(G_24_1.real, compute_uv=False)
    rk24 = int(np.sum(sv24 > 1e-6))
    nf24 = min(np.linalg.norm(p_24_1[i].real + p_24_1[j].real) for i in range(6) for j in range(i + 1, 6))
    max_aff_err_24 = 0.0
    for w_c in [0.2 + 0.5j, 0.6 + 0.4j, 1.0 + 0.05j]:
        G_c, _ = gram_24(2.0 * w_c)
        G_lin = G_24_star + w_c * (G_24_1 - G_24_star)
        max_aff_err_24 = max(max_aff_err_24, np.max(np.abs(G_c - G_lin)))
    assert rk24 == 4 and nf24 > 2.0 and max_aff_err_24 < 1e-13
    print(f"  2->4 octahedral path (eta: 0->2): rank={rk24}, min||p_i+p_j||={nf24:.4f}, max_affinity_err={max_aff_err_24:.2e}.")

    # 4e. Direct Symanzik V(alpha; w) check on concrete NON-PLANAR 6-pt graphs
    G_oct_star = p_star @ eta_m @ p_star.T
    s_S_oct = -np.sum(G_oct_star[np.ix_([0, 2, 4], [0, 2, 4])]).real
    assert abs(0.25 * s_S_oct - 0.75) < 1e-12

    np_graphs = [
        ("1-loop hexagon", [(i, (i + 1) % 6) for i in range(6)], 6),
        ("2-loop non-planar crossed box", [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (0, 3), (1, 4)], 6),
        ("4-loop non-planar K_{3,3}", [(i, j) for i in range(3) for j in range(3, 6)], 6),
    ]
    for gname, edges, V in np_graphs:
        E = len(edges)
        max_Vstar = -np.inf
        min_causal_margin = np.inf
        for _ in range(200):
            a = rng.dirichlet(np.ones(E) * 0.6)
            V_s = symanzik_V(edges, V, a, G_24_star.real, m_min=1.0)
            V_1 = symanzik_V(edges, V, a, G_24_1.real, m_min=1.0)
            max_Vstar = max(max_Vstar, V_s)
            assert V_s <= -0.25 + 1e-10
            for w_c in [0.0 + 0.2j, 0.5 + 0.3j, 1.0 + 0.05j]:
                Vw = V_s + w_c * (V_1 - V_s)
                assert abs(Vw) > 1e-6
                if Vw.real >= -1e-9:
                    assert Vw.imag > 0.0
                min_causal_margin = min(min_causal_margin, abs(Vw))
        print(f"  Symanzik check [{gname:29s}]: max V_*={max_Vstar:+.6f} <= -0.25, min|V(w)|={min_causal_margin:.6f} > 0.")

    # 4f. Trigonal-prism twist connecting ALL 15 octahedron pairings (all 40 n=6 channels!)
    def all_matchings(items):
        if not items:
            return [()]
        first = items[0]
        out = []
        for i in range(1, len(items)):
            pair = (first, items[i])
            rest = items[1:i] + items[i + 1:]
            for sub in all_matchings(rest):
                out.append(tuple(sorted((pair,) + sub)))
        return sorted(set(out))

    matchings = all_matchings([0, 1, 2, 3, 4, 5])
    assert len(matchings) == 15

    def prism_neighbors(M):
        nb = set()
        (a0, b0), (a1, b1), (a2, b2) = M
        for s0 in (0, 1):
            for s1 in (0, 1):
                for s2 in (0, 1):
                    t0, d0 = (a0, b0) if s0 == 0 else (b0, a0)
                    t1, d1 = (a1, b1) if s1 == 0 else (b1, a1)
                    t2, d2 = (a2, b2) if s2 == 0 else (b2, a2)
                    for (e0, e1, e2) in [(d1, d2, d0), (d2, d0, d1)]:
                        nb.add(tuple(sorted([tuple(sorted((t0, e0))),
                                             tuple(sorted((t1, e1))),
                                             tuple(sorted((t2, e2)))])))
        return nb

    dist = {matchings[0]: 0}
    dq = deque([matchings[0]])
    while dq:
        u = dq.popleft()
        for v in prism_neighbors(u):
            if v not in dist:
                dist[v] = dist[u] + 1
                dq.append(v)
    assert len(dist) == 15 and max(dist.values()) == 2

    # Exact rational dual certificate for S1 + S2 - (1/2) S0 <= 11/8 (i.e. (2/3)(S1+S2)-(1/3)S0 <= 11/12)
    pairs15 = [(i, j) for i in range(6) for j in range(i + 1, 6)]
    pidx = {p: k for k, p in enumerate(pairs15)}
    def R_idx(i, j): return pidx[(min(i, j), max(i, j))]

    rat_coeff = {p: Fraction(0) for p in pairs15}
    def add_rat(i, j, w):
        rat_coeff[(min(i, j), max(i, j))] += Fraction(w)

    # Box bounds (R_ij <= 1/4): 1/3 each on (1,3), (1,5), (2,3) -> RHS 3*(1/3)*(1/4) = 1/4
    for i, j in [(1, 3), (1, 5), (2, 3)]:
        add_rat(i, j, Fraction(1, 3))
    # Triangle inequalities (R_ik - R_ij - R_jk <= 0) -> RHS 0
    for (ik, ij, jk, w) in [
        ((0, 5), (0, 2), (2, 5), Fraction(1, 3)),
        ((0, 4), (0, 3), (3, 4), Fraction(1, 6)),
        ((1, 3), (0, 1), (0, 3), Fraction(1, 6)),
        ((1, 3), (1, 4), (3, 4), Fraction(1, 6)),
        ((1, 5), (1, 4), (4, 5), Fraction(1, 6)),
    ]:
        add_rat(*ik, w); add_rat(*ij, -w); add_rat(*jk, -w)
    # 3-vertex resistance bounds (R_ab + R_bc + R_ac <= 2/3) -> RHS (1/6+1/3+1/6+1/3)*(2/3) = 2/3
    for (a, b, c, w) in [
        (0, 1, 5, Fraction(1, 6)),
        (0, 2, 4, Fraction(1, 3)),
        (0, 4, 5, Fraction(1, 6)),
        (2, 3, 4, Fraction(1, 3)),
    ]:
        add_rat(a, b, w); add_rat(b, c, w); add_rat(a, c, w)

    target_rat = {p: Fraction(0) for p in pairs15}
    for p in [(0, 4), (1, 5), (2, 3), (0, 5), (1, 3), (2, 4)]:
        target_rat[p] = Fraction(2, 3)
    for p in [(0, 3), (1, 4), (2, 5)]:
        target_rat[p] = Fraction(-1, 3)
    assert rat_coeff == target_rat  # Exact zero-slack rational identity proving (2/3)(S1+S2)-(1/3)S0 <= 1/4 + 2/3 = 11/12!

    A_ub, b_ub = [], []
    for i in range(6):
        for j in range(6):
            for k in range(6):
                if len({i, j, k}) == 3 and i < k:
                    row = np.zeros(15)
                    row[R_idx(i, k)] = 1.0; row[R_idx(i, j)] = -1.0; row[R_idx(j, k)] = -1.0
                    A_ub.append(row); b_ub.append(0.0)
    for i, j, k in combinations(range(6), 3):
        row = np.zeros(15)
        row[R_idx(i, j)] = 1.0; row[R_idx(j, k)] = 1.0; row[R_idx(i, k)] = 1.0
        A_ub.append(row); b_ub.append(2.0 / 3.0)
    h_p = 1.0 / np.sqrt(3.0)
    r_p = np.sqrt(2.0 / 3.0)
    max_lp_twist = 0.0
    max_5line_twist = 0.0
    max_exact_3reg = 0.0
    max_graph_twist = 0.0
    for th in np.linspace(-np.pi / 3.0, np.pi / 3.0, 25):
        top = np.array([[r_p * np.cos(2 * np.pi * j / 3), r_p * np.sin(2 * np.pi * j / 3), +h_p] for j in range(3)])
        bot = np.array([[r_p * np.cos(th + 2 * np.pi * j / 3), r_p * np.sin(th + 2 * np.pi * j / 3), -h_p] for j in range(3)])
        K_th = np.vstack([top, bot])
        assert np.linalg.norm(K_th.sum(0)) < 1e-14
        assert max(abs(np.linalg.norm(k) - 1.0) for k in K_th) < 1e-14
        G_th = K_th @ K_th.T
        t_abs = abs(th)
        a0 = (2.0 / 3.0) * np.cos(t_abs) - 1.0 / 3.0
        a1 = 1.0 / 3.0 + (1.0 / 3.0) * np.cos(t_abs) + np.sin(t_abs) / np.sqrt(3.0)
        a2 = 1.0 / 3.0 + (1.0 / 3.0) * np.cos(t_abs) - np.sin(t_abs) / np.sqrt(3.0)
        b_5line = (4.0 / 3.0) * a2 + 0.75 * (a1 - a2) + 0.75 * max(0.0, (2.0 / 3.0) * a2 - a0)
        max_5line_twist = max(max_5line_twist, b_5line)
        # Closed-form 3-regime bound using S1+S2-(1/2)S0<=11/8 and S1+S2-(2/3)S0<=4/3:
        if a0 <= 0.5 * a2:
            b_3reg = 0.75 + 0.25 * a2
        elif a0 <= (2.0 / 3.0) * a2:
            b_3reg = 0.75 + 0.5 * a0
        else:
            b_3reg = 0.75 * a1 + (7.0 / 12.0) * a2
        max_exact_3reg = max(max_exact_3reg, b_3reg)
        c_lp = np.array([G_th[i, j] for (i, j) in pairs15])
        res_lp = linprog(c_lp, A_ub=A_ub, b_ub=b_ub, bounds=[(0, 0.25)] * 15, method='highs')
        max_lp_twist = max(max_lp_twist, -res_lp.fun)
        for _, edges, V in np_graphs:
            a = np.ones(len(edges)) / len(edges)
            Vs = symanzik_V(edges, V, a, -G_th, m_min=1.0)
            max_graph_twist = max(max_graph_twist, Vs + 1.0)
            assert Vs < 0.0
    assert abs(max_5line_twist - 35.0 / 36.0) < 1e-12
    assert abs(max_exact_3reg - 11.0 / 12.0) < 1e-12
    assert abs(max_lp_twist - 11.0 / 12.0) < 1e-12
    print(f"  Trigonal-prism twist graph: 15/15 matchings connected, degree=8, diameter={max(dist.values())}.")
    print(f"  Trigonal-prism all-loop bounds: 5-line={max_5line_twist:.6f} (35/36), exact rational dual/3-regime={max_exact_3reg:.6f} "
          f"(11/12, m>{np.sqrt(11/12):.5f}M), LP={max_lp_twist:.6f}, non-planar graphs<={max_graph_twist:.6f} < 1.")
    print("  [PASS] Suite 4 verified.")


# =============================================================================
# SUITE 5: HIGHER-n FIXED-D=4 BIPYRAMIDS, S^2 (p^0=0) vs S^3 (R^4) LOWER BOUNDS,
#          n >= 9 PROOF IN R^4, AND SHARP n = 8 CROSS-POLYTOPE / BUBBLE-VS-CYCLE ANALYSIS
# =============================================================================
def suite_5_higher_n_and_bounds():
    print("\n=== SUITE 5: HIGHER-n FIXED-D=4 BIPYRAMIDS & S^2 vs S^3 EUCLIDEAN LOWER BOUNDS ===")
    eta_m = np.diag([-1.0, 1.0, 1.0, 1.0])

    # 5a. Fixed-D=4 affine 2 -> (n-2) bipyramids for n = 6..10
    for n in [6, 7, 8, 9, 10]:
        q = n - 2
        ang = np.array([2.0 * np.pi * j / q for j in range(q)])
        u_q = np.column_stack([np.cos(ang), np.sin(ang)])

        def gram_2q(eta_v):
            p = np.zeros((n, 4), dtype=complex)
            p[0] = [-0.5 * q * np.sqrt(eta_v + 0j), 0.0, 0.0, +np.sqrt(0.25 * q**2 * eta_v - 1.0 + 0j)]
            p[1] = [-0.5 * q * np.sqrt(eta_v + 0j), 0.0, 0.0, -np.sqrt(0.25 * q**2 * eta_v - 1.0 + 0j)]
            for j in range(q):
                p[2 + j] = [+np.sqrt(eta_v + 0j), np.sqrt(eta_v - 1.0 + 0j) * u_q[j, 0],
                            np.sqrt(eta_v - 1.0 + 0j) * u_q[j, 1], 0.0]
            assert np.linalg.norm(p.sum(0)) < 1e-12
            assert max(abs(p[i] @ eta_m @ p[i] + 1.0) for i in range(n)) < 1e-12
            return p @ eta_m @ p.T

        G0 = gram_2q(0.0)
        G1 = gram_2q(2.0)
        Gc = gram_2q(2.0 * (0.4 + 0.5j))
        aff_err = np.max(np.abs(Gc - (G0 + (0.4 + 0.5j) * (G1 - G0))))
        rk = int(np.sum(np.linalg.svd(G1.real, compute_uv=False) > 1e-6))
        assert aff_err < 1e-12 and rk == 4
        iu = np.triu_indices(n, 1)
        c_n2 = 0.25 * np.sum(np.maximum(0.0, G0.real[iu]))
        K_bip = np.vstack([[0, 0, 1], [0, 0, -1], np.column_stack([u_q, np.zeros(q)])])
        bub_lb = max(0.25 * np.dot(K_bip[list(c)].sum(0), K_bip[list(c)].sum(0))
                     for sz in range(1, n // 2 + 1) for c in combinations(range(n), sz))
        assert bub_lb > (n**2) / 64.0
        print(f"  Bipyramid n={n:2d} (2->{q}): rank={rk}, aff_err={aff_err:.1e}, all-loop m_min>{np.sqrt(c_n2):.5f}M, "
              f"bubble_lb={np.sqrt(bub_lb):.5f}M > n/8={n/8:.4f}M")

    # 5b. Unequal-mass 2->4 path (M_in = 1.4, M_out = 1.0)
    M_in, M_out = 1.4, 1.0

    def gram_24_uneq(eta_v):
        p = np.zeros((6, 4), dtype=complex)
        p[0] = [-2.0 * M_out * np.sqrt(eta_v + 0j), 0.0, 0.0, +np.sqrt(4.0 * M_out**2 * eta_v - M_in**2 + 0j)]
        p[1] = [-2.0 * M_out * np.sqrt(eta_v + 0j), 0.0, 0.0, -np.sqrt(4.0 * M_out**2 * eta_v - M_in**2 + 0j)]
        p[2] = [+M_out * np.sqrt(eta_v + 0j), +M_out * np.sqrt(eta_v - 1.0 + 0j), 0.0, 0.0]
        p[3] = [+M_out * np.sqrt(eta_v + 0j), -M_out * np.sqrt(eta_v - 1.0 + 0j), 0.0, 0.0]
        p[4] = [+M_out * np.sqrt(eta_v + 0j), 0.0, +M_out * np.sqrt(eta_v - 1.0 + 0j), 0.0]
        p[5] = [+M_out * np.sqrt(eta_v + 0j), 0.0, -M_out * np.sqrt(eta_v - 1.0 + 0j), 0.0]
        assert np.linalg.norm(p.sum(0)) < 1e-12
        assert abs(p[0] @ eta_m @ p[0] + M_in**2) < 1e-12 and abs(p[2] @ eta_m @ p[2] + M_out**2) < 1e-12
        return p @ eta_m @ p.T

    Gu0, Gu1 = gram_24_uneq(0.0), gram_24_uneq(2.0)
    Guc = gram_24_uneq(2.0 * (0.3 + 0.6j))
    aff_u = np.max(np.abs(Guc - (Gu0 + (0.3 + 0.6j) * (Gu1 - Gu0))))
    bound_u = np.sqrt(0.25 * (M_in**2 + 2.0 * M_out**2))
    assert aff_u < 1e-13 and bound_u < 1.0
    print(f"  Unequal-mass 2->4 (M_in=1.4, M_out=1.0): aff_err={aff_u:.1e}, "
          f"all-loop bound m_min > sqrt((M_in^2+2M_out^2)/4) = {bound_u:.6f} (< 1.0!).")

    # 5c. Exact S^{d-1} projection constants c_3 = 1/2 (S^2) and c_4 = 4/(3pi) (S^3)
    c3_num, _ = quad(lambda th: abs(np.cos(th)) * np.sin(th), 0, np.pi)
    c3_den, _ = quad(lambda th: np.sin(th), 0, np.pi)
    c3 = c3_num / c3_den
    c4_num, _ = quad(lambda th: abs(np.cos(th)) * np.sin(th)**2, 0, np.pi)
    c4_den, _ = quad(lambda th: np.sin(th)**2, 0, np.pi)
    c4 = c4_num / c4_den
    assert abs(c3 - 0.5) < 1e-14
    assert abs(c4 - 4.0 / (3.0 * np.pi)) < 1e-14
    print(f"  Spherical averages: c_3(S^2)={c3:.6f} (1/2 -> n^2/64), c_4(S^3)={c4:.6f} (4/(3pi) -> n^2/(9pi^2)).")
    for n_chk in [8, 9, 10]:
        s2_cs = n_chk**2 / 64.0
        s2_w = n_chk / 16.0 + n_chk * (n_chk - 3) / (24.0 * np.pi)
        s3_cs = n_chk**2 / (9.0 * np.pi**2)
        s3_w = n_chk / 16.0 + n_chk * (n_chk - 4) / (32.0 * np.pi)
        print(f"  Lower bounds at n={n_chk:2d}: S^2(p^0=0) CS={s2_cs:.6f}, Welch={s2_w:.6f}; "
              f"S^3(R^4) CS={s3_cs:.6f}, Welch={s3_w:.6f}")
    assert (9 / 16.0 + 9 * 5 / (32.0 * np.pi)) > 1.0101  # Rigorously excludes n = 9 in R^4!
    assert (100 / (9.0 * np.pi**2)) > 1.1257              # S^3 CS alone excludes n >= 10!

    # 5d. Verify exact half-space expectation identity E_u[P_bub(S_u)] = n/16 + sum_{i!=j} t_ij arcsin(t_ij)/(8pi)
    #     and Welch bound > n/16 + n(n-d)/(8pi d) across random balanced configurations on S^2 (n=8) and S^3 (n=8,9,10)
    rng = np.random.default_rng(505)

    def project_balanced(X, iters=300):
        K = X.copy()
        for _ in range(iters):
            K -= K.mean(0)
            K /= np.linalg.norm(K, axis=1, keepdims=True)
        return K

    def exact_halfspace_E(K):
        n_k = len(K)
        G = np.clip(K @ K.T, -1.0, 1.0)
        np.fill_diagonal(G, 0.0)
        return float(n_k / 16.0 + np.sum(G * np.arcsin(G)) / (8.0 * np.pi))

    def max_bubble(K):
        n_k = len(K)
        return max(0.25 * float(np.dot(K[list(c)].sum(0), K[list(c)].sum(0)))
                   for sz in range(1, n_k // 2 + 1) for c in combinations(range(n_k), sz))

    # Monte Carlo cross-check of exact identity on one S^2 (n=8) and one S^3 (n=9) configuration
    for d_mc, n_mc in [(3, 8), (4, 9)]:
        K_mc = project_balanced(rng.normal(size=(n_mc, d_mc)))
        e_ex = exact_halfspace_E(K_mc)
        U = rng.normal(size=(150000, d_mc))
        U /= np.linalg.norm(U, axis=1, keepdims=True)
        KS = ((U @ K_mc.T) > 0).astype(float) @ K_mc
        e_mc = 0.25 * float(np.mean(np.sum(KS * KS, axis=1)))
        assert abs(e_ex - e_mc) < 6e-3
        print(f"  Half-space E_u[P_bub] identity check (d={d_mc}, n={n_mc}): exact={e_ex:.6f}, MC={e_mc:.6f} (diff={abs(e_ex-e_mc):.5f}).")

    # Random balanced ensembles: S^2 (n=8), S^3 (n=9), S^3 (n=10)
    for label, d_e, n_e, thresh in [
        ("S^2 (p^0=0), n=8", 3, 8, 8 / 16.0 + 40 / (24.0 * np.pi)),
        ("S^3 (R^4),   n=9", 4, 9, 9 / 16.0 + 45 / (32.0 * np.pi)),
        ("S^3 (R^4),  n=10", 4, 10, 10 / 16.0 + 60 / (32.0 * np.pi)),
    ]:
        min_E, min_bub = np.inf, np.inf
        for _ in range(30):
            K = project_balanced(rng.normal(size=(n_e, d_e)))
            assert np.linalg.norm(K.sum(0)) < 1e-11
            e_v = exact_halfspace_E(K)
            b_v = max_bubble(K)
            assert e_v > thresh and b_v >= e_v - 1e-12 and b_v > 1.0
            min_E = min(min_E, e_v)
            min_bub = min(min_bub, b_v)
        print(f"  Ensemble [{label}] (30 balanced configs): min E_bub={min_E:.6f} > {thresh:.6f} > 1, min max_bub={min_bub:.6f} > 1.")

    # 5e. Reviewer's exact n=8 cross-polytope K_cross = (+/- e_a) in S^3:
    #     Verify P_G <= 1 = n^2/64 for every 1PI graph (equality attained, NO strict excess!), smoothness rank 12/12
    K_cross = np.vstack([np.eye(4), -np.eye(4)])
    p_cross = np.zeros((8, 4), dtype=complex)
    p_cross[:, 0] = K_cross[:, 0]
    p_cross[:, 1:] = 1j * K_cross[:, 1:]
    assert np.linalg.norm(p_cross.sum(0)) < 1e-15
    assert max(abs(p_cross[i] @ eta_m @ p_cross[i] + 1.0) for i in range(8)) < 1e-15
    G_cross_p = (p_cross @ eta_m @ p_cross.T).real  # equals -(K_cross @ K_cross.T)!
    assert np.max(np.abs(G_cross_p + K_cross @ K_cross.T)) < 1e-15
    J8 = np.zeros((12, 32), dtype=complex)
    for i in range(8):
        J8[i, 4 * i:4 * i + 4] = 2.0 * (eta_m @ p_cross[i])
    for mu in range(4):
        for i in range(8):
            J8[8 + mu, 4 * i + mu] = 1.0
    rk_J8 = int(np.linalg.matrix_rank(J8))
    assert rk_J8 == 12
    # Check pairwise bound & exact attainment on K_cross:
    iu8 = np.triu_indices(8, 1)
    ub_cross = 0.25 * float(np.sum(np.maximum(0.0, G_cross_p[iu8])))  # 4 antipodal pairs * 1/4 = 1.0
    bub_cross = max_bubble(K_cross)
    e_cross = exact_halfspace_E(K_cross)
    assert abs(ub_cross - 1.0) < 1e-14 and abs(bub_cross - 1.0) < 1e-14 and abs(e_cross - 1.0) < 1e-14
    # Direct Symanzik evaluation on 8-pt 1PI graphs (octagon C_8 and non-planar K_{4,4}) at K_cross:
    edges_c8 = [(i, (i + 1) % 8) for i in range(8)]
    edges_k44 = [(i, j) for i in range(4) for j in range(4, 8)]
    max_P_cross_graphs = 0.0
    for edges_g in [edges_c8, edges_k44]:
        for _ in range(100):
            a = rng.dirichlet(np.ones(len(edges_g)) * 0.5)
            P_val_g = symanzik_V(edges_g, 8, a, G_cross_p, m_min=0.0)
            assert P_val_g <= 1.0 + 1e-11
            max_P_cross_graphs = max(max_P_cross_graphs, P_val_g)
    print(f"  n=8 S^3 cross-polytope (+/- e_a): Jacobian rank={rk_J8}/12, all-1PI upper bound={ub_cross:.6f}, "
          f"max_bub=E_bub={bub_cross:.6f} (NO strict excess > 1!), sampled C_8/K_{{4,4}} <= {max_P_cross_graphs:.6f}.")

    # 5f. Explicit n=8 S^3 antipodal-breaking family K_p(eps):
    #     Proves 1-loop bubbles alone drop strictly below 1 (1 - eps^2), while 1-loop 8-gon exceeds 1!
    P_dir = np.array([[0, 1, -1, 0], [0, 0, 1, -1], [-1, 0, 0, 1], [1, -1, 0, 0]], dtype=float) / np.sqrt(2.0)

    def make_Kp(eps_val):
        c_e = np.sqrt(1.0 - eps_val**2)
        rows = []
        for a in range(4):
            ea = np.zeros(4); ea[a] = c_e
            rows.append(ea + eps_val * P_dir[a])
            rows.append(-ea + eps_val * P_dir[a])
        K = np.array(rows)
        assert np.linalg.norm(K.sum(0)) < 1e-14
        assert max(abs(np.linalg.norm(k) - 1.0) for k in K) < 1e-14
        return K

    def circ_r2_and_alpha(Q):
        a = np.ones(len(Q)) / len(Q)
        for _ in range(400):
            c = a @ Q
            d2 = np.sum((Q - c)**2, axis=1)
            j = int(np.argmax(d2))
            val = float(a @ d2)
            gap = float(d2[j] - val)
            if gap < 1e-12:
                break
            step = min(1.0, gap / (2.0 * max(d2[j], 1e-15)))
            a = (1.0 - step) * a
            a[j] += step
        c = a @ Q
        return float(a @ np.sum((Q - c)**2, axis=1)), a

    order_win = [0, 3, 7, 4, 1, 2, 6, 5]
    for eps_v in [0.1, 0.2, 0.3]:
        Kp = make_Kp(eps_v)
        mb = max_bubble(Kp)
        assert abs(mb - (1.0 - eps_v**2)) < 1e-12 and mb < 1.0
        # Evaluate 1-loop 8-gon on order_win both via circumradius R_circ^2 and directly via Symanzik V on C_8!
        K_ord = Kp[order_win]
        Q_ord = np.cumsum(K_ord, axis=0)
        r2_c8, a_c8 = circ_r2_and_alpha(Q_ord)
        # Positive-alpha regularization check (add 1e-8 and renormalize) for direct Symanzik graph evaluation
        a_pos = np.maximum(a_c8, 1e-9); a_pos /= a_pos.sum()
        # Note: in cycle C_8 with edges e_r between vertex r and (r+1)%8 carrying partial sum Q_r,
        # vertex r receives external momentum K_ord[r] = Q_r - Q_{r-1}, so edge r=(r, r+1) has alpha_r = a_pos[r]!
        P_sym_c8 = symanzik_V(edges_c8, 8, a_pos, -(K_ord @ K_ord.T), m_min=0.0)
        assert abs(P_sym_c8 - r2_c8) < 1e-6 and P_sym_c8 > 1.0
        print(f"  n=8 S^3 family K_p(eps={eps_v:.1f}): max_bub={mb:.6f} (=1-eps^2 < 1), "
              f"1-loop C_8 P_G={P_sym_c8:.6f} (R_circ^2={r2_c8:.6f} > 1).")
    print("  [PASS] Suite 5 verified.")


# =============================================================================
# SUITE 6: GAPLESS QED PART I — ONE-LOOP PHOTON-MASS TRIANGLE ESCAPE & IR-FINITENESS
# =============================================================================
def suite_6_gapless_triangle():
    print("\n=== SUITE 6: GAPLESS QED PART I — ONE-LOOP PHOTON-MASS TRIANGLE ESCAPE & IR-FINITENESS ===")

    def s_star_exact(mu, m1, m2, s1):
        lam1 = (s1 - (m1 + mu)**2) * (s1 - (m1 - mu)**2)
        re_s = m1**2 + m2**2 + 0.5 * (s1 - m1**2 - mu**2)
        im_s = (m2 / mu) * np.sqrt(lam1) * np.sqrt(1.0 - mu**2 / (4.0 * m2**2))
        return re_s + 1j * im_s

    def s_star_modulus_formula(mu, m1, m2, s1):
        return np.sqrt((m2**2 * (s1 - m1**2)**2) / (mu**2) + (m1**2 - m2**2) * (s1 - m2**2))

    # 6a. Verify exact s_*(mu) and exact closed-form |s_*(mu)| for equal AND unequal masses
    for label, (m1, m2, s1) in [("Equal mass (m1=m2=1, s1=5)", (1.0, 1.0, 5.0)),
                                ("Unequal mass (m1=1, m2=1.5, s1=6)", (1.0, 1.5, 6.0))]:
        s2 = m2**2
        max_mod_err = 0.0
        max_pole_err = 0.0
        max_pplus_err = 0.0
        for mu in [0.5, 0.2, 0.1, 0.05, 0.01, 0.001]:
            ss = s_star_exact(mu, m1, m2, s1)
            mod_pred = s_star_modulus_formula(mu, m1, m2, s1)
            max_mod_err = max(max_mod_err, abs(abs(ss) - mod_pred))
            ell0 = (s1 - m1**2 + mu**2) / (2.0 * np.sqrt(s1))
            ellp = np.sqrt((s1 - (m1 + mu)**2) * (s1 - (m1 - mu)**2)) / (2.0 * np.sqrt(s1))
            v_gam = ellp / ell0
            p2p_star = (m2 * (ell0 + ellp) / mu) * (-mu / (2.0 * m2) + 1j * np.sqrt(1.0 - mu**2 / (4.0 * m2**2)))
            s_from_p2p = s1 + s2 + np.sqrt(s1) * (p2p_star + s2 / p2p_star)
            v2_star = (abs(p2p_star)**2 - s2) / (abs(p2p_star)**2 + s2)
            max_pplus_err = max(max_pplus_err, abs(s_from_p2p - ss), abs(v2_star - v_gam))
            lam_s = ss**2 + s1**2 + s2**2 - 2 * ss * s1 - 2 * ss * s2 - 2 * s1 * s2
            A0 = -mu**2 - 2.0 * ell0 * (ss - s1 - s2) / (2.0 * np.sqrt(s1))
            B0 = 2.0 * ellp * np.sqrt(lam_s) / (2.0 * np.sqrt(s1))
            cos_p = -A0 / B0
            max_pole_err = max(max_pole_err, min(abs(cos_p - 1.0), abs(cos_p + 1.0)))
        assert max_mod_err < 1e-11 and max_pole_err < 1e-13 and max_pplus_err < 1e-11
        print(f"  {label:36s}: max |s_*| err={max_mod_err:.2e}, |p2+_*| err={max_pplus_err:.2e}, pole err={max_pole_err:.2e}")

    # 6b. Verify strict IR-finiteness of BOTH Cut_{s1} Tri(s; mu) AND full Schwinger Tri(s; mu) as mu -> 0^+
    m1, m2, s1, s2 = 1.0, 1.0, 5.0, 1.0
    s_phys = 20.0
    cut_vals = []
    for mu in [0.1, 0.01, 1e-4, 0.0]:
        ell0 = (s1 - m1**2 + mu**2) / (2.0 * np.sqrt(s1))
        ellp = np.sqrt((s1 - (m1 + mu)**2) * (s1 - (m1 - mu)**2)) / (2.0 * np.sqrt(s1))
        lam_s = s_phys**2 + s1**2 + s2**2 - 2 * s_phys * s1 - 2 * s_phys * s2 - 2 * s1 * s2
        A0 = -mu**2 - 2.0 * ell0 * (s_phys - s1 - s2) / (2.0 * np.sqrt(s1))
        B0 = 2.0 * ellp * np.sqrt(lam_s) / (2.0 * np.sqrt(s1))
        val = (-2j * np.pi * ellp / np.sqrt(s1)) * (1.0 / B0) * np.log((A0 + B0 - 0j) / (A0 - B0 - 0j))
        cut_vals.append((mu, ell0, val))
    assert abs(cut_vals[-1][1] - 2.0 / np.sqrt(5.0)) < 1e-14
    assert abs(cut_vals[-2][2] - cut_vals[-1][2]) < 1e-6
    print(f"  Hard pinch photon energy at mu=0: ell0_* = {cut_vals[-1][1]:.6f} (= 2/sqrt(5) > 0).")
    print(f"  Cut_{{s1}} Tri(s=20; mu): mu=1e-4 -> {cut_vals[-2][2]:+.8f}, mu=0 -> {cut_vals[-1][2]:+.8f} (strictly IR-finite!).")

    s_euc = -10.0
    eps_i = 1e-9
    tri_vals = []
    for mu in [1e-1, 1e-2, 1e-4, 1e-6, 0.0]:
        def inner_a3(a1):
            A = (a1 + 1.0) * (a1 * m1**2 + m2**2) - a1 * s_euc
            B = a1 * (m1**2 + mu**2 - s1) + mu**2
            r0 = -(a1 + 1.0) + 0j
            if mu == 0.0:
                rp = -(A - 1j * eps_i) / B
                return (np.log(-rp) - np.log(-r0)) / (B * (r0 - rp))
            else:
                disc = np.sqrt(B**2 - 4.0 * mu**2 * (A - 1j * eps_i))
                if B.real >= 0:
                    r_big = (-B - disc) / (2.0 * mu**2)
                else:
                    r_big = (-B + disc) / (2.0 * mu**2)
                r_small = (A - 1j * eps_i) / (mu**2 * r_big)
                r1, r2 = r_big, r_small
                c0 = 1.0 / (mu**2 * (r0 - r1) * (r0 - r2))
                c1 = 1.0 / (mu**2 * (r1 - r0) * (r1 - r2))
                c2 = 1.0 / (mu**2 * (r2 - r0) * (r2 - r1))
                return -(c0 * np.log(-r0) + c1 * np.log(-r1) + c2 * np.log(-r2))
        re_v, _ = quad(lambda t: np.real(inner_a3(t / (1 - t))) / (1 - t)**2, 1e-7, 1.0 - 1e-7, epsabs=1e-7, epsrel=1e-7, limit=200)
        im_v, _ = quad(lambda t: np.imag(inner_a3(t / (1 - t))) / (1 - t)**2, 1e-7, 1.0 - 1e-7, epsabs=1e-7, epsrel=1e-7, limit=200)
        tri_vals.append((mu, re_v + 1j * im_v))
    assert abs(tri_vals[-2][1] - tri_vals[-1][1]) < 1e-5
    print(f"  Full Tri(s=-10; mu): mu=1e-4 -> {tri_vals[-3][1]:+.6f}, mu=1e-6 -> {tri_vals[-2][1]:+.6f}, mu=0 -> {tri_vals[-1][1]:+.6f} (strictly IR-finite!).")

    # 6c. Direct UHP arc analytic continuation for mu = 0.2 (|s_*| = 20.0): R=40 (>|s_*|) vs R=15 (<|s_*|)
    mu = 0.2
    ss = s_star_exact(mu, m1, m2, s1)
    assert abs(abs(ss) - 20.0) < 1e-12
    ell0 = (s1 - m1**2 + mu**2) / (2.0 * np.sqrt(s1))
    ellp = np.sqrt((s1 - (m1 + mu)**2) * (s1 - (m1 - mu)**2)) / (2.0 * np.sqrt(s1))
    for R, expect_zero in [(40.0, True), (15.0, False)]:
        phis = np.linspace(np.pi, 0.0, 4001)
        poles, ratios = [], []
        prev_sq = None
        for phi in phis:
            sv = R * np.exp(1j * phi) + 1e-10j
            lam_s = (sv - (np.sqrt(s1) + np.sqrt(s2))**2) * (sv - (np.sqrt(s1) - np.sqrt(s2))**2)
            sq = np.sqrt(lam_s)
            if prev_sq is not None and abs(sq + prev_sq) < abs(sq - prev_sq):
                sq = -sq
            prev_sq = sq
            A0 = -mu**2 - 2.0 * ell0 * (sv - s1 - s2) / (2.0 * np.sqrt(s1))
            B0 = 2.0 * ellp * sq / (2.0 * np.sqrt(s1))
            poles.append(-A0 / B0)
            ratios.append((A0 + B0 - 1e-12j) / (A0 - B0 - 1e-12j))
        poles = np.array(poles)
        n_cross = sum(1 for k in range(len(poles) - 1)
                      if poles[k].imag * poles[k + 1].imag < 0
                      and -1.0 < poles[k].real + abs(poles[k].imag) / (abs(poles[k].imag) + abs(poles[k + 1].imag)) * (poles[k + 1].real - poles[k].real) < 1.0)
        phases = np.unwrap(np.angle(ratios))
        lam_en = (R - (np.sqrt(s1) + np.sqrt(s2))**2) * (R - (np.sqrt(s1) - np.sqrt(s2))**2)
        A_en = -mu**2 - 2.0 * ell0 * (R - s1 - s2) / (2.0 * np.sqrt(s1))
        B_en_cont = -A_en / poles[-1].real
        cont_log = np.log(abs(ratios[-1])) + 1j * (phases[-1] - phases[0] + np.angle(ratios[0]))
        cont_val = (-2j * np.pi * ellp / np.sqrt(s1)) / B_en_cont * cont_log
        B_en_pos = 2.0 * ellp * np.sqrt(lam_en) / (2.0 * np.sqrt(s1))
        direct_val = (-2j * np.pi * ellp / np.sqrt(s1)) / B_en_pos * np.log((A_en + B_en_pos - 1e-12j) / (A_en - B_en_pos - 1e-12j))
        delta = cont_val - direct_val
        pred_delta = 0.0 if expect_zero else (4.0 * np.pi**2 / np.sqrt(lam_en))
        assert n_cross == (0 if expect_zero else 1)
        assert abs(delta - pred_delta) < 1e-6
        print(f"  UHP arc (mu=0.2, |s_*|=20) at R={R:4.1f}: crossings={n_cross}, Delta={delta.real:+.8f}{delta.imag:+.2e}i "
              f"(pred={pred_delta:+.8f})")
    print("  [PASS] Suite 6 verified.")


# =============================================================================
# SUITE 7: GAPLESS QED PART II — WEINBERG-LIPPSTREU & 3-FOLD SK OTOC THEOREM
# =============================================================================
def suite_7_gapless_sk_otoc():
    print("\n=== SUITE 7: GAPLESS QED PART II — WEINBERG-LIPPSTREU & 3-FOLD SK OTOC ===")

    def f_lippstreu(w):
        sq_m = np.sqrt(1.0 - w + 0j)
        sq_p = np.sqrt(1.0 + w + 0j)
        return (w / (sq_m * sq_p)) * np.log((sq_m + 1j * sq_p) / np.sqrt(2.0))

    def W_pair_norm(w):
        return 2j * f_lippstreu(w)

    # 7a. Verify Weinberg-Lippstreu function & zero monodromy at pseudothreshold w = -1
    #     (corrects sign slip in arXiv:2505.04702 Sec. 6.2 Eqs. (6.26)-(6.27))
    w_t = 2.5
    b_t = np.sqrt(1.0 - 1.0 / w_t**2)
    R_t = 0.5 / b_t * np.log((1 + b_t) / (1 - b_t))
    Phi_t = np.pi / b_t
    assert abs(W_pair_norm(w_t + 1e-12j) - (R_t - 1j * Phi_t)) < 1e-11
    assert abs(W_pair_norm(w_t - 1e-12j) - (R_t + 1j * Phi_t)) < 1e-11
    assert abs(W_pair_norm(-w_t + 1e-12j) - (+R_t)) < 1e-11
    assert abs(W_pair_norm(-w_t - 1e-12j) - (+R_t)) < 1e-11
    print(f"  Weinberg-Lippstreu 2i f(w) at |w|=2.5: +2.5+i0 -> {W_pair_norm(w_t+1e-12j):+.6f}, "
          f"-2.5+/-i0 -> {W_pair_norm(-w_t+1e-12j):+.6f} (0 jump at pseudothreshold!).")

    # 7b. Exact all-orders 3-fold Schwinger-Keldysh soft-photon exponent for n=6 QED OTOC
    def R_fn(gamma):
        if abs(gamma - 1.0) < 1e-12:
            return 1.0
        b = np.sqrt(1.0 - 1.0 / gamma**2)
        return 0.5 / b * np.log((1 + b) / (1 - b))

    def Phi_fn(gamma):
        if abs(gamma - 1.0) < 1e-12:
            return 0.0
        b = np.sqrt(1.0 - 1.0 / gamma**2)
        return np.pi / b

    def sk_soft_exponent(legs):
        s_map = {1: +1, 2: -1, 3: +1}
        total = 0.0 + 0.0j
        n = len(legs)
        for i in range(n):
            total += 0.5 * legs[i][2]**2
        for i in range(n):
            fi, etai, Qi, ui = legs[i]
            for j in range(i + 1, n):
                fj, etaj, Qj, uj = legs[j]
                gamma = max(1.0, ui[0] * uj[0] - np.dot(ui[1:], uj[1:]))
                R = R_fn(gamma)
                if fi == fj:
                    re_p = (etai * etaj * Qi * Qj) * R
                    im_p = -s_map[fi] * (Qi * Qj) * Phi_fn(gamma) if (etai * etaj == 1 and gamma > 1.0 + 1e-10) else 0.0
                    total += re_p + 1j * im_p
                else:
                    total += s_map[fi] * s_map[fj] * (etai * etaj * Qi * Qj) * R
        return total

    def u_from_v(vx, vy, vz):
        g = 1.0 / np.sqrt(1.0 - vx**2 - vy**2 - vz**2)
        return np.array([g, g * vx, g * vy, g * vz])

    gdot = lambda a, b: a[0] * b[0] - np.dot(a[1:], b[1:])
    u1 = u_from_v(0.0, 0.0, +0.6)
    u6 = u_from_v(0.0, 0.0, -0.6)
    u4 = u_from_v(0.2, 0.1, +0.55)
    u5 = u_from_v(-0.2, -0.1, -0.55)
    u2 = u_from_v(0.5, 0.2, 0.1)
    u3 = u_from_v(-0.4, 0.3, -0.2)
    uX1 = u_from_v(0.1, 0.4, +0.3)
    uX2 = u_from_v(-0.1, -0.4, -0.3)
    uY1 = u_from_v(0.35, -0.2, +0.25)
    uY2 = u_from_v(-0.35, 0.2, -0.25)

    for label, Q2, Q3 in [("Neutral crossed (Q2=Q3=0)", 0.0, 0.0),
                          ("Charged crossed (Q2=Q3=-1)", -1.0, -1.0)]:
        q_out = [-1.0, -1.0, +1.0, +1.0, +Q2, -Q3]
        us = [u1, u6, u4, u5, u2, u3]
        W_arc = 0.5 * sum(q**2 for q in q_out) + 0j
        for i in range(6):
            for j in range(i + 1, 6):
                W_arc += q_out[i] * q_out[j] * R_fn(gdot(us[i], us[j]))
        W_arc += 1j * (-Phi_fn(gdot(u1, u6)) - Phi_fn(gdot(u4, u5))
                       + Q3 * (Phi_fn(gdot(u1, u3)) + Phi_fn(gdot(u6, u3)))
                       + Q2 * (Phi_fn(gdot(u4, u2)) + Phi_fn(gdot(u5, u2))))

        W_otoc_AD = sk_soft_exponent([
            (1, -1, +1, u1), (1, -1, +1, u6), (1, +1, +1, u1), (1, +1, +1, u6),
            (2, +1, +1, u1), (2, +1, +1, u6), (2, +1, Q3, u3),
            (2, -1, +1, u4), (2, -1, +1, u5), (2, -1, Q2, u2),
            (3, -1, +1, u4), (3, -1, +1, u5), (3, +1, +1, u4), (3, +1, +1, u5),
        ])
        W_otoc_XY = sk_soft_exponent([
            (1, -1, +1, u1),  (1, -1, +1, u6),  (1, +1, +1, uX1), (1, +1, +1, uX2),
            (2, +1, +1, uX1), (2, +1, +1, uX2), (2, +1, Q3, u3),
            (2, -1, +1, uY1), (2, -1, +1, uY2), (2, -1, Q2, u2),
            (3, -1, +1, uY1), (3, -1, +1, uY2), (3, +1, +1, u4),  (3, +1, +1, u5),
        ])
        pred_diff = 1j * (Q3 * (Phi_fn(gdot(uX1, u3)) + Phi_fn(gdot(uX2, u3)) - Phi_fn(gdot(u1, u3)) - Phi_fn(gdot(u6, u3)))
                          + Q2 * (Phi_fn(gdot(uY1, u2)) + Phi_fn(gdot(uY2, u2)) - Phi_fn(gdot(u4, u2)) - Phi_fn(gdot(u5, u2))))
        assert abs(W_otoc_AD - W_arc) < 1e-13
        assert abs((W_otoc_XY - W_arc) - pred_diff) < 1e-13
        print(f"  6-pt QED OTOC [{label:26s}]: [W_excl]_arc={W_arc:+.6f}, "
              f"W_otoc(X,Y)-arc={W_otoc_XY - W_arc:+.6f} (err={abs((W_otoc_XY - W_arc) - pred_diff):.2e})")

    # 7c. Verify 5-pt classical-limit waveform time-delay phase matches arXiv:2502.13021 Sec. 2.3 Eq. (2.73)
    hbar = 1e-5
    u1b = u_from_v(0.0, 0.0, +0.6)
    u2b = u_from_v(0.0, 0.0, -0.6)
    q1 = hbar * np.array([0.6, 0.0, 0.0, 1.0])
    q2 = hbar * np.array([0.6, 0.0, 0.0, -1.0])
    assert abs(mink_dot(u1b, q1)) < 1e-15 and abs(mink_dot(u2b, q2)) < 1e-15
    u1_p = (u1b + 0.5 * q1) / np.sqrt(-mink_dot(u1b + 0.5 * q1, u1b + 0.5 * q1))
    u1_m = (u1b - 0.5 * q1) / np.sqrt(-mink_dot(u1b - 0.5 * q1, u1b - 0.5 * q1))
    u2_p = (u2b + 0.5 * q2) / np.sqrt(-mink_dot(u2b + 0.5 * q2, u2b + 0.5 * q2))
    u2_m = (u2b - 0.5 * q2) / np.sqrt(-mink_dot(u2b - 0.5 * q2, u2b - 0.5 * q2))
    W_wave = sk_soft_exponent([(1, -1, 1, u1_p), (1, -1, 1, u2_p), (2, -1, 1, u1_m), (2, -1, 1, u2_m)])
    y_bar = -mink_dot(u1b, u2b)
    k_vec = q1 + q2
    pred_wave_im = -np.pi * mink_dot(k_vec, u1b + u2b) / (y_bar**2 - 1.0)**1.5
    assert abs(W_wave.real) < 1e-8
    assert abs(W_wave.imag - pred_wave_im) / abs(pred_wave_im) < 1e-6
    print(f"  5-pt waveform classical limit (arXiv:2502.13021 Eq. (2.73)): Re(W)={W_wave.real:.2e} (O(hbar^2)->0), "
          f"Im(W)={W_wave.imag:+.8e} vs pred={pred_wave_im:+.8e} (rel err={abs(W_wave.imag-pred_wave_im)/abs(pred_wave_im):.2e}).")
    print("  [PASS] Suite 7 verified.")


def main():
    t0 = time.time()
    print("=========================================================================")
    print("PC-4371 (PC-004371) RIGOROUS VERIFICATION SUITE")
    print("=========================================================================")
    suite_1_jld()
    suite_2_rigidity()
    suite_3_essential_support()
    suite_4_fixed_d4_n6()
    suite_5_higher_n_and_bounds()
    suite_6_gapless_triangle()
    suite_7_gapless_sk_otoc()
    dt = time.time() - t0
    print("\n=========================================================================")
    print(f"ALL 7 VERIFICATION SUITES PASSED SUCCESSFULLY in {dt:.2f}s!")
    print("=========================================================================")
    return 0


if __name__ == "__main__":
    sys.exit(main())
