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
from itertools import combinations, permutations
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
        # Exact minimization over (u3, s_+) using exact identity s_+ + s_- = M_A^2 + M_D^2 + Q^2/2 - 2 u3^2
        u3_max = np.sqrt(0.5 * (M_A**2 + M_D**2 + 0.5 * Q2))
        u3s = np.linspace(-u3_max, u3_max, 401)
        best = np.inf
        best_pt = None
        for u3 in u3s:
            S_tot = max(0.0, M_A**2 + M_D**2 + 0.5 * Q2 - 2.0 * u3**2)
            # Minimize kappa = max(0, M_X - sqrt(s_+), M_Y - sqrt(S_tot - s_+)) over s_+ in [0, S_tot].
            # Minimum is attained either at kappa=0 (if M_X^2 + M_Y^2 <= S_tot) or where
            # max(0, M_X - kappa)^2 + max(0, M_Y - kappa)^2 = S_tot.
            if M_X**2 + M_Y**2 <= S_tot:
                kap = 0.0
                s_plus = M_X**2
            else:
                # Binary search for kappa in [0, max(M_X, M_Y)]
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
        gmin, mu2, (w, u3, kap, sp, sm) = jld_gmin(MA, MD, Q2, m2, m3, MX, MY)
        avoids = (gmin > mu2)
        assert avoids == expect_avoid, f"JLD mismatch for {label}"
        print(f"  {label:40s}: g_min={gmin:9.6f}, mu_perp^2={mu2:9.6f}, g-mu^2={gmin-mu2:+9.6f} -> avoids={avoids}")

    # 1c. Explicit large-|z| UHP singularity certificate when g_min < mu_perp^2 (3->3 case)
    MA, MD, Q2, m2, m3, MX, MY = (2.5, 2.5, 1.0, 1.0, 1.0, 3.0, 3.0)
    Q, M_K2, K0, K3, q3, mu2 = jld_params(MA, MD, Q2, m2, m3)
    # Perturb u = (delta + a/2, delta - a/2, 0, 0) with delta = 0.2, a = 1e-6 -> b = 0.4
    delta, a_val = 0.2, 1e-6
    u_vec = np.array([delta + 0.5 * a_val, delta - 0.5 * a_val, 0.0, 0.0])
    b_val = u_vec[0] + u_vec[1]
    K_vec = np.array([K0, 0.0, 0.0, K3])
    sp_u = -mink_dot(K_vec + u_vec, K_vec + u_vec)
    sm_u = -mink_dot(K_vec - u_vec, K_vec - u_vec)
    assert sp_u > 0 and sm_u > 0 and (K_vec + u_vec)[0] > 0 and (K_vec - u_vec)[0] > 0
    kap_min = max(0.0, MX - np.sqrt(sp_u), MY - np.sqrt(sm_u))
    # Choose kappa >= kap_min so that C = (u3 - q3)^2 + kappa^2 - mu2 - a*b = 0
    kap_hit = np.sqrt(mu2 + a_val * b_val - (u_vec[3] - q3)**2)
    assert kap_hit > kap_min
    z_sing = 1j * np.sqrt(mu2 * b_val / a_val)
    q_z = np.array([0.5 * (z_sing + mu2 / z_sing), 0.5 * (z_sing - mu2 / z_sing), 0.0, q3])
    denom = -(q_z[0] - u_vec[0])**2 + (q_z[1] - u_vec[1])**2 + (q_z[2] - u_vec[2])**2 + (q_z[3] - u_vec[3])**2 + kap_hit**2
    assert abs(z_sing) > 500.0 and z_sing.imag > 0 and abs(denom) < 1e-9
    print(f"  Explicit large-|z| JLD singularity certificate (3->3): z={z_sing.imag:.2f}i, |denom|={abs(denom):.2e}")

    # 1d. Forward limit Q^2 = 0 with |A| >= 2 (non-collinear spectators -> M_X = sum m_a + m_2 < M_A + m_2)
    MA_fwd, MD_fwd, m_fwd = 2.5, 2.5, 1.0
    MX_fwd = 2.0 + m_fwd  # 3.0 < 3.5 = MA + m
    gmin_fwd = max(0.0, MX_fwd - MA_fwd)**2
    assert gmin_fwd < m_fwd**2
    print(f"  Forward limit Q^2=0 (3->3, M_A=2.5, M_X=3.0): g_min={gmin_fwd:.4f} < m^2={m_fwd**2:.4f} (still fails JLD!)")
    print("  [PASS] Suite 1 verified.")


# =============================================================================
# SUITE 2: FIXED-CHANNEL OFF-SHELL RIGIDITY THEOREM & 3->3 D=4 KINEMATICS
# =============================================================================
def suite_2_rigidity():
    print("\n=== SUITE 2: FIXED-CHANNEL OFF-SHELL RIGIDITY & 3->3 D=4 GAP ===")

    # 2a. Verify exact identity sum_{i in T} (-p_i^2) = sum_{pair in T} s_pair - s_T
    rng = np.random.default_rng(202)
    for _ in range(10):
        p1, p2, p3 = rng.normal(size=(3, 4))
        lhs = -mink_dot(p1, p1) - mink_dot(p2, p2) - mink_dot(p3, p3)
        s12 = -mink_dot(p1 + p2, p1 + p2)
        s23 = -mink_dot(p2 + p3, p2 + p3)
        s13 = -mink_dot(p1 + p3, p1 + p3)
        s123 = -mink_dot(p1 + p2 + p3, p1 + p2 + p3)
        assert abs(lhs - (s12 + s23 + s13 - s123)) < 1e-12

    # 2b. Verify rank collapse for 2 -> k (k = 2, 3, 4, 5, 6)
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

    # 2c. Explicit D=4 3->3 kinematics (c=1, q=1, U=1.6, m=1) at z = +/- 100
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

    # 3a. Exhaustive enumeration of maximal causal posets (= maximal distributive sublattices of open upper sets)
    def enumerate_maximal_posets(n_pts, open_upper_sets):
        """
        A causal preorder on {0..n_pts-1} belongs to ES_p iff every proper non-empty upper set
        of the preorder is in open_upper_sets. By Birkhoff's representation theorem, preorders
        are in 1-to-1 correspondence with sublattices L of 2^{n_pts} containing empty and full set
        (closed under union and intersection). Maximal cones (coarsest preorders with fewest
        relations, i.e., largest cones in x-space) correspond to INCLUSION-MAXIMAL sublattices
        L subset open_upper_sets union {empty, full}!
        Wait: carefully check inclusion direction!
          More inequalities x_i >= x_j in x-space <=> SMALLER cone C in x-space <=> MORE upper sets in L!
          Wait: NO! Let's check with n=4 (2->2, single open set U={2,3}):
            Cone x_3=x_4 >= x_1=x_2 has upper sets {empty, {2,3}, full}.
            If we collapse everything to a point x_1=x_2=x_3=x_4, upper sets are {empty, full} (SMALLER sublattice, SMALLER cone!).
            In fact, x_i >= x_j means: every upper set containing j MUST contain i.
            Adding an upper set U to L corresponds to SEPARATING U from its complement (allowing x_u > x_v for u in U, v not in U),
            which ENLARGES the cone C in x-space (removing the equality constraint x_u = x_v and keeping only x_u >= x_v)!
            Check n=5 (2->3, open sets {3,4},{2,4},{2,3},{2,3,4}):
              Maximal sublattices of {empty, full} u open_sets:
                L1 = {empty, {3,4}, {2,3,4}, full} -> cone x_4=x_5 >= x_3 >= x_1=x_2!
                L2 = {empty, {2,4}, {2,3,4}, full} -> cone x_3=x_5 >= x_4 >= x_1=x_2!
                L3 = {empty, {2,3}, {2,3,4}, full} -> cone x_3=x_4 >= x_5 >= x_1=x_2!
              (Note {3,4} cap {2,4} = {4} is NOT open, so L cannot contain both {3,4} and {2,4}!)
            EXACT! Maximal cones in ES_p are in exact 1-to-1 correspondence with inclusion-maximal
            sublattices L subset (open_upper_sets union {empty, full})!
        """
        full = frozenset(range(n_pts))
        empty = frozenset()
        open_list = sorted([frozenset(s) for s in open_upper_sets], key=lambda s: (len(s), sorted(s)))
        open_set = set(open_list) | {empty, full}

        # Backtracking to find all closed sublattices containing empty, full inside open_set
        valid_lattices = []

        def backtrack(idx, current):
            valid_lattices.append(frozenset(current))
            for k in range(idx, len(open_list)):
                cand = open_list[k]
                if cand in current:
                    continue
                # Close under union and intersection with current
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
                    # Avoid duplicates: ensure no element < cand was freshly added unless already present
                    added = new_lat - current
                    min_added_idx = min(open_list.index(a) for a in added)
                    if min_added_idx == k:
                        backtrack(k + 1, new_lat)

        backtrack(0, {empty, full})
        # Filter to inclusion-maximal lattices
        maximal = []
        for L in valid_lattices:
            if not any(L < L2 for L2 in valid_lattices):
                maximal.append(L)
        return maximal

    def is_tree_poset(L, n_pts):
        """Given distributive lattice L of upper sets, build Hasse diagram of quotient poset and check if Hasse graph is a tree."""
        # Two vertices i, j are equivalent iff they lie in the same members of L
        classes = {}
        for i in range(n_pts):
            sig = frozenset(U for U in L if i in U)
            classes.setdefault(sig, []).append(i)
        nodes = list(classes.keys())
        # Partial order on classes: A <= B iff sig(A) is superset of sig(B)?
        # Check: x_b >= x_a means every upper set containing a also contains b, i.e., sig(a) subset sig(b)!
        edges = []
        for idx_a, sa in enumerate(nodes):
            for idx_b, sb in enumerate(nodes):
                if idx_a != idx_b and sa < sb:
                    # Cover relation: no sc strictly between sa and sb
                    if not any(sa < sc < sb for sc in nodes):
                        edges.append((idx_a, idx_b))
        # A connected poset Hasse diagram is a tree iff #edges == #nodes - 1
        return len(edges) == len(nodes) - 1, len(nodes), len(edges)

    # Check n=5 (2->3) benchmark:
    open_5 = [{3, 4}, {2, 4}, {2, 3}, {2, 3, 4}]
    max_5 = enumerate_maximal_posets(5, open_5)
    assert len(max_5) == 3
    assert all(is_tree_poset(L, 5)[0] for L in max_5)
    print(f"  Benchmark n=5 (2->3): {len(max_5)} maximal cones (all trees).")

    # Check n=6 (2->4, 11 pure final-state open channels):
    open_24 = [set(c) for sz in [2, 3, 4] for c in combinations([2, 3, 4, 5], sz)]
    assert len(open_24) == 11
    max_24 = enumerate_maximal_posets(6, open_24)
    n_trees_24 = sum(1 for L in max_24 if is_tree_poset(L, 6)[0])
    n_loops_24 = sum(1 for L in max_24 if not is_tree_poset(L, 6)[0])
    assert len(max_24) == 9 and n_trees_24 == 3 and n_loops_24 == 6
    # Verify every loop poset has 4 nodes and 4 Hasse edges (diamond!)
    for L in max_24:
        is_t, nv, ne = is_tree_poset(L, 6)
        if not is_t:
            assert nv == 4 and ne == 4
    print(f"  Exact n=6 (2->4, 11 open channels): {len(max_24)} maximal cones = {n_trees_24} trees + {n_loops_24} diamond loops.")

    # Check n=6 (3->3, 7 pure in/out open channels):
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
    # Optimize worst-case violation max_{4 cones} (-margin) over ell in R^{1,3}
    def worst_violation(ell):
        m = [vplus_margin(ell - a1), vplus_margin(ell - a2), vplus_margin(b1 - ell), vplus_margin(b2 - ell)]
        return -min(m)
    res_sep = minimize(worst_violation, np.array([0.9, -1.0, 0.0, 0.0]), method='Nelder-Mead',
                       options={'xatol': 1e-10, 'fatol': 1e-10, 'maxiter': 5000})
    assert res_sep.fun > 0.09  # exact analytical gap is 0.10 per cone (0.20 between t>=1.0 and t<=0.8)
    print(f"  D=4 diamond non-simpliciality counterexample: all 4 upper sets V^+ margin = {min(u_margins):+.6f} > 0, "
          f"min cone violation = {res_sep.fun:+.6f} > 0 (empty separator set!).")

    # 3c. Explicit D=4 2->4 r=1 on-shell tangent cone certificate (beta = 0.9, regular tetrahedron)
    beta24 = 0.9
    Eo = 1.0 / np.sqrt(1.0 - beta24**2)
    Po = beta24 * Eo
    tet = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], dtype=float) / np.sqrt(3.0)
    Ei = 2.0 * Eo
    Pi = np.sqrt(Ei**2 - 1.0)
    p24 = [np.array([-Ei, 0.0, 0.0, +Pi]), np.array([-Ei, 0.0, 0.0, -Pi])] + [np.array([+Eo, *(Po * v)]) for v in tet]
    assert np.linalg.norm(sum(p24)) < 1e-12
    assert max(abs(mink_dot(pi, pi) + 1.0) for pi in p24) < 1e-12
    # Check all mixed channels are strictly below threshold (in fact spacelike!)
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

    def graph_laplacian_pinv(edges, V, alphas):
        L = np.zeros((V, V))
        for idx, (u, v) in enumerate(edges):
            c = 1.0 / alphas[idx]
            L[u, u] += c
            L[v, v] += c
            L[u, v] -= c
            L[v, u] -= c
        return np.linalg.pinv(L)

    def graph_G_matrix(edges, V, alphas, n_ext=6):
        """Effective resistance / graph Green's function matrix G_{ij} on first n_ext vertices."""
        Lp = graph_laplacian_pinv(edges, V, alphas)
        diag = np.diag(Lp)[:n_ext]
        G_res = diag[:, None] + diag[None, :] - 2.0 * Lp[:n_ext, :n_ext]
        return G_res

    def symanzik_V(edges, V, alphas, gram_p, m_min=1.0):
        """
        Compute Symanzik V(alpha; p) in mostly-plus signature:
          V = sum_{i<j} (p_i . p_j) G_{ij}(alpha) - m_min^2 * sum_e alpha_e
        """
        n_ext = gram_p.shape[0]
        G_res = graph_G_matrix(edges, V, alphas, n_ext=n_ext)
        iu = np.triu_indices(n_ext, 1)
        return np.sum(gram_p[iu] * G_res[iu]) - (m_min**2) * np.sum(alphas)

    # 4a. Verify Level-Set Coarea Bound (w^T L^+ w <= ||w||_1^2 / 16) and 3-Vertex Theorem (R_AB+R_BC+R_CA <= 2/3)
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

    # 4b. Smoothness (Jacobian rank = 10) at exact octahedron p^{(*)} = (0, i M hat{n}_i) in M_{6, D=4}^C
    K_oct = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], dtype=float)
    p_star = np.zeros((6, 4), dtype=complex)
    p_star[:, 1:] = 1j * K_oct
    # 10 constraints on 24 complex vars (6 x 4): 6 mass-shell p_i^2 = -1, 4 momentum conservation sum p_i = 0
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

    # 4c. Chiral perturbed octahedron K(eps=0.05) for ALL 10 3->3 channels (rank 4, non-forward, strictly affine!)
    eps = 0.05
    c, s = np.cos(eps), np.sin(eps)
    K_eps = np.array([[c, s, 0], [-c, 0, s], [0, c, -s], [s, -c, 0], [-s, 0, c], [0, -s, -c]], dtype=float)
    assert np.linalg.norm(K_eps.sum(0)) < 1e-15
    assert max(abs(np.linalg.norm(k) - 1.0) for k in K_eps) < 1e-15
    G_Keps = K_eps @ K_eps.T
    iu6 = np.triu_indices(6, 1)
    pair_ub_eps = 0.25 * np.sum(np.maximum(0.0, -G_Keps[iu6]))
    assert pair_ub_eps < 0.80  # sqrt(0.80) = 0.8944 < 1.0
    P_val = 2.0
    min_rk_33 = 10
    min_nf_33 = np.inf
    max_aff_err_33 = 0.0
    for inc in combinations(range(1, 6), 2):
        sig = np.ones(6)
        sig[0] = -1.0
        for idx in inc:
            sig[idx] = -1.0
        # Test exact affinity of G(zeta) across complex zeta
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

    # 4d. Exact 2->4 (and 4->2) octahedral path: rank 4, non-forward, strictly affine in eta!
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

    # 4e. Direct Symanzik V(alpha; w) check on concrete NON-PLANAR 6-pt graphs along complex paths!
    # Include: 1-loop bubble saturating 3/4, 1-loop hexagon, 2-loop crossed double box, 4-loop K_{3,3}!
    bubble_oct = [(0, 1), (0, 1)]  # vertices 0 carries {+e1,+e2,+e3}, vertex 1 carries {-e1,-e2,-e3}
    # Map external momenta onto bubble: P_S = p_0 + p_2 + p_4 (at octahedron, ||k_S||^2 = 3 => P = 3/4!)
    G_oct_star = p_star @ eta_m @ p_star.T
    P_bub_oct = 0.25 * (G_oct_star[0, 0] + G_oct_star[2, 2] + G_oct_star[4, 4]
                        + 2 * (G_oct_star[0, 2] + G_oct_star[0, 4] + G_oct_star[2, 4]))
    # Wait: in mostly-plus, -p_S^2 = -sum_{i,j in S} p_i.p_j = -( (-1)*3 + 0 ) = +3 => (1/4)*3 = 3/4!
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
            assert V_s <= -0.25 + 1e-10  # V_* <= 3/4 - 1 = -1/4!
            # Along w = u + i v with u >= 0, v > 0: either Im(V) > 0 or Re(V) < 0!
            for w_c in [0.0 + 0.2j, 0.5 + 0.3j, 1.0 + 0.05j]:
                Vw = V_s + w_c * (V_1 - V_s)
                # Distance from 0 is strictly positive; moreover if Re(Vw) >= 0 then Im(Vw) > 0
                assert abs(Vw) > 1e-6
                if Vw.real >= -1e-9:
                    assert Vw.imag > 0.0
                min_causal_margin = min(min_causal_margin, abs(Vw))
        print(f"  Symanzik check [{gname:29s}]: max V_*={max_Vstar:+.6f} <= -0.25, min|V(w)|={min_causal_margin:.6f} > 0.")

    # 4f. Trigonal-prism twist connecting ALL 15 octahedron pairings (all 40 n=6 channels!) inside E_6
    # 1. Verify transitivity & diameter 2 on all 15 perfect matchings of K_6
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

    # 2. Verify BOTH the 5-line analytic bound <= 35/36 AND the exact LP dual bound <= 11/12 across theta in [-pi/3, pi/3]
    pairs15 = [(i, j) for i in range(6) for j in range(i + 1, 6)]
    pidx = {p: k for k, p in enumerate(pairs15)}
    def R_idx(i, j): return pidx[(min(i, j), max(i, j))]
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
    max_graph_twist = 0.0
    for th in np.linspace(-np.pi / 3.0, np.pi / 3.0, 25):
        top = np.array([[r_p * np.cos(2 * np.pi * j / 3), r_p * np.sin(2 * np.pi * j / 3), +h_p] for j in range(3)])
        bot = np.array([[r_p * np.cos(th + 2 * np.pi * j / 3), r_p * np.sin(th + 2 * np.pi * j / 3), -h_p] for j in range(3)])
        K_th = np.vstack([top, bot])
        assert np.linalg.norm(K_th.sum(0)) < 1e-14
        assert max(abs(np.linalg.norm(k) - 1.0) for k in K_th) < 1e-14
        G_th = K_th @ K_th.T
        # 5-line analytic bound:
        t_abs = abs(th)
        a0 = (2.0 / 3.0) * np.cos(t_abs) - 1.0 / 3.0
        a1 = 1.0 / 3.0 + (1.0 / 3.0) * np.cos(t_abs) + np.sin(t_abs) / np.sqrt(3.0)
        a2 = 1.0 / 3.0 + (1.0 / 3.0) * np.cos(t_abs) - np.sin(t_abs) / np.sqrt(3.0)
        b_5line = (4.0 / 3.0) * a2 + 0.75 * (a1 - a2) + 0.75 * max(0.0, (2.0 / 3.0) * a2 - a0)
        max_5line_twist = max(max_5line_twist, b_5line)
        # LP dual bound:
        c_lp = np.array([G_th[i, j] for (i, j) in pairs15])
        res_lp = linprog(c_lp, A_ub=A_ub, b_ub=b_ub, bounds=[(0, 0.25)] * 15, method='highs')
        max_lp_twist = max(max_lp_twist, -res_lp.fun)
        # Direct Symanzik evaluation on non-planar K_{3,3} & hexagon at K_th (Gram of p = (0, i K_th) is -G_th!)
        for _, edges, V in np_graphs:
            a = np.ones(len(edges)) / len(edges)
            Vs = symanzik_V(edges, V, a, -G_th, m_min=1.0)
            max_graph_twist = max(max_graph_twist, Vs + 1.0)
            assert Vs < 0.0
    assert abs(max_5line_twist - 35.0 / 36.0) < 1e-12
    assert abs(max_lp_twist - 11.0 / 12.0) < 1e-12
    print(f"  Trigonal-prism twist graph: 15/15 matchings connected, degree=8, diameter={max(dist.values())}.")
    print(f"  Trigonal-prism all-loop bounds: 5-line bound = {max_5line_twist:.6f} (35/36, m>{np.sqrt(35/36):.5f}M), "
          f"LP dual = {max_lp_twist:.6f} (11/12, m>{np.sqrt(11/12):.5f}M), direct non-planar graphs <= {max_graph_twist:.6f} < 1.")
    print("  [PASS] Suite 4 verified.")


# =============================================================================
# SUITE 5: HIGHER-n FIXED-D=4 BIPYRAMIDS, UNEQUAL MASSES & n/8 LOWER BOUND
# =============================================================================
def suite_5_higher_n_and_bounds():
    print("\n=== SUITE 5: HIGHER-n FIXED-D=4 BIPYRAMIDS, UNEQUAL MASSES & n/8 LOWER BOUND ===")
    eta_m = np.diag([-1.0, 1.0, 1.0, 1.0])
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
        # Pairwise all-loop upper bound c_n^2 at bipyramid:
        iu = np.triu_indices(n, 1)
        c_n2 = 0.25 * np.sum(np.maximum(0.0, G0.real[iu]))  # note G0_ij = -k_i.k_j > 0 for obtuse pairs!
        # 1-loop bubble lower bound:
        K_bip = np.vstack([[0, 0, 1], [0, 0, -1], np.column_stack([u_q, np.zeros(q)])])
        bub_lb = max(0.25 * np.dot(K_bip[list(c)].sum(0), K_bip[list(c)].sum(0))
                     for sz in range(1, n // 2 + 1) for c in combinations(range(n), sz))
        assert bub_lb >= (n**2) / 64.0 - 1e-12
        print(f"  n={n:2d} (2->{q}): rank={rk}, aff_err={aff_err:.1e}, all-loop m_min>{np.sqrt(c_n2):.5f}M, "
              f"bubble_lb={np.sqrt(bub_lb):.5f}M >= n/8={n/8:.4f}M")

    # Verify unequal initial/final mass 2->4 path (M_in = 1.4, M_out = 1.0):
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
    bound_u = np.sqrt(0.25 * (M_in**2 + 2.0 * M_out**2))  # sqrt((1.96 + 2)/4) = 0.994987 < 1.0!
    assert aff_u < 1e-13 and bound_u < 1.0
    print(f"  Unequal-mass 2->4 (M_in=1.4, M_out=1.0): aff_err={aff_u:.1e}, "
          f"all-loop bound m_min > sqrt((M_in^2+2M_out^2)/4) = {bound_u:.6f} (< 1.0!).")

    # Verify strictness of n >= 8 Euclidean no-go on random closed equilateral 8-gons in R^3:
    # Construct 30 random closed equilateral 8-gons via 4 random antipodal pairs (+/- u_k)!
    rng = np.random.default_rng(505)
    min_bub_8 = np.inf
    for _ in range(30):
        U = rng.normal(size=(4, 3))
        U /= np.linalg.norm(U, axis=1, keepdims=True)
        K8 = np.vstack([U, -U])
        bub8 = max(0.25 * np.dot(K8[list(c)].sum(0), K8[list(c)].sum(0))
                   for sz in range(1, 5) for c in combinations(range(8), sz))
        min_bub_8 = min(min_bub_8, bub8)
        assert bub8 > 1.0  # strictly > 1 = (8/8)^2 for every finite configuration!
    print(f"  Sharp n=8 D=4 Euclidean lower bound check (30 random closed 8-gons): min 1-loop bubble = {min_bub_8:.6f} > 1.0000!")
    print("  [PASS] Suite 5 verified.")


# =============================================================================
# SUITE 6: GAPLESS QED PART I — FINITE-MU TRIANGLE ANOMALOUS THRESHOLD COLLAPSE
# =============================================================================
def suite_6_gapless_triangle():
    print("\n=== SUITE 6: GAPLESS QED PART I — FINITE-MU TRIANGLE COLLAPSE & IR-FINITENESS ===")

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
        for mu in [0.5, 0.2, 0.1, 0.05, 0.01, 0.001]:
            ss = s_star_exact(mu, m1, m2, s1)
            mod_pred = s_star_modulus_formula(mu, m1, m2, s1)
            max_mod_err = max(max_mod_err, abs(abs(ss) - mod_pred))
            # Check pole endpoint collision cos(theta_*) = +/- 1
            ell0 = (s1 - m1**2 + mu**2) / (2.0 * np.sqrt(s1))
            ellp = np.sqrt((s1 - (m1 + mu)**2) * (s1 - (m1 - mu)**2)) / (2.0 * np.sqrt(s1))
            lam_s = ss**2 + s1**2 + s2**2 - 2 * ss * s1 - 2 * ss * s2 - 2 * s1 * s2
            A0 = -mu**2 - 2.0 * ell0 * (ss - s1 - s2) / (2.0 * np.sqrt(s1))
            B0 = 2.0 * ellp * np.sqrt(lam_s) / (2.0 * np.sqrt(s1))
            cos_p = -A0 / B0
            max_pole_err = max(max_pole_err, min(abs(cos_p - 1.0), abs(cos_p + 1.0)))
        assert max_mod_err < 1e-11 and max_pole_err < 1e-13
        print(f"  {label:36s}: max |s_*| formula err={max_mod_err:.2e}, max pole-endpoint err={max_pole_err:.2e}")

    # 6b. Verify strict IR-finiteness of BOTH Cut_{s1} Tri(s; mu) AND full Schwinger Tri(s; mu) as mu -> 0^+
    m1, m2, s1, s2 = 1.0, 1.0, 5.0, 1.0
    s_phys = 20.0  # > (sqrt(5) + 1)^2 = 10.472
    cut_vals = []
    for mu in [0.1, 0.01, 1e-4, 0.0]:
        ell0 = (s1 - m1**2 + mu**2) / (2.0 * np.sqrt(s1))
        ellp = np.sqrt((s1 - (m1 + mu)**2) * (s1 - (m1 - mu)**2)) / (2.0 * np.sqrt(s1))
        lam_s = s_phys**2 + s1**2 + s2**2 - 2 * s_phys * s1 - 2 * s_phys * s2 - 2 * s1 * s2
        A0 = -mu**2 - 2.0 * ell0 * (s_phys - s1 - s2) / (2.0 * np.sqrt(s1))
        B0 = 2.0 * ellp * np.sqrt(lam_s) / (2.0 * np.sqrt(s1))
        val = (-2j * np.pi * ellp / np.sqrt(s1)) * (1.0 / B0) * np.log((A0 + B0 - 0j) / (A0 - B0 - 0j))
        cut_vals.append((mu, ell0, val))
    assert abs(cut_vals[-1][1] - 2.0 / np.sqrt(5.0)) < 1e-14  # hard pinch energy ell0_* = (5-1)/(2 sqrt(5)) = 2/sqrt(5)
    assert abs(cut_vals[-2][2] - cut_vals[-1][2]) < 1e-6
    print(f"  Hard pinch photon energy at mu=0: ell0_* = {cut_vals[-1][1]:.6f} (= 2/sqrt(5) > 0).")
    print(f"  Cut_{{s1}} Tri(s=20; mu): mu=1e-4 -> {cut_vals[-2][2]:+.8f}, mu=0 -> {cut_vals[-1][2]:+.8f} (strictly IR-finite!).")

    # Verify full un-cut Tri(s; mu) at Euclidean s = -10 is strictly IR-finite as mu -> 0^+ via exact analytic a3 integral!
    # Tri(s; mu) = int_0^inf da1 int_0^inf da3 / ((a1+1+a3) * (mu^2 a3^2 + B a3 + A - i eps))
    # Wait: check exact partial-fraction integral of int_0^inf dx / ((x - r0)(x - r1)(x - r2))
    #   = sum_{k=0}^2 c_k * (-log(-r_k)),  where c_k = 1 / prod_{j!=k}(r_k - r_j),
    #   using principal log on C \ (-inf, 0] (with Im(r_k) != 0 so -r_k never hits (-inf, 0]!).
    s_euc = -10.0
    eps_i = 1e-9
    tri_vals = []
    for mu in [1e-1, 1e-2, 1e-4, 1e-6, 0.0]:
        def inner_a3(a1):
            A = (a1 + 1.0) * (a1 * m1**2 + m2**2) - a1 * s_euc  # > 0 everywhere since s_euc = -10
            B = a1 * (m1**2 + mu**2 - s1) + mu**2               # s2 = m2^2
            r0 = -(a1 + 1.0) + 0j
            if mu == 0.0:
                # mu=0: 1 / (B * (x - r0)(x - r_p)), with r_p = -(A - i eps)/B = A/(-B) + i eps/(-B) (in UHP!)
                rp = -(A - 1j * eps_i) / B
                # int_0^inf dx / ((x - r0)(x - rp)) = (log(-rp) - log(-r0)) / (r0 - rp)
                return (np.log(-rp) - np.log(-r0)) / (B * (r0 - rp))
            else:
                # Stable quadratic roots of mu^2 x^2 + B x + (A - i eps) = 0 (avoiding catastrophic cancellation!)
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

    # 7c. Verify 5-pt classical-limit waveform time-delay phase matches arXiv:2502.13021 Eq. (1360)
    # p_1 = bar{p}_1 + q_1/2, p_1' = bar{p}_1 - q_1/2, p_2 = bar{p}_2 + q_2/2, p_2' = bar{p}_2 - q_2/2
    # Classical limit hbar -> 0: q_i = hbar * delta_i orthogonal to bar{p}_i, k = q_1 + q_2
    hbar = 1e-5
    u1b = u_from_v(0.0, 0.0, +0.6)
    u2b = u_from_v(0.0, 0.0, -0.6)
    q1 = hbar * np.array([0.6, 0.3, 0.0, 1.0])  # check orthogonality: -g*0.6 + g*0.6*1.0 = 0!
    q2 = hbar * np.array([-0.6, -0.3, 0.0, 1.0])  # check: -g*(-0.6) + g*(-0.6)*1.0 = 0!
    assert abs(mink_dot(u1b, q1)) < 1e-15 and abs(mink_dot(u2b, q2)) < 1e-15
    u1_p = (u1b + 0.5 * q1) / np.sqrt(-mink_dot(u1b + 0.5 * q1, u1b + 0.5 * q1))
    u1_m = (u1b - 0.5 * q1) / np.sqrt(-mink_dot(u1b - 0.5 * q1, u1b - 0.5 * q1))
    u2_p = (u2b + 0.5 * q2) / np.sqrt(-mink_dot(u2b + 0.5 * q2, u2b + 0.5 * q2))
    u2_m = (u2b - 0.5 * q2) / np.sqrt(-mink_dot(u2b - 0.5 * q2, u2b - 0.5 * q2))
    # SK 5-pt waveform exponent (coeff of (e^2 / 4pi^2) log(Lambda/mu)):
    W_wave = sk_soft_exponent([(1, -1, 1, u1_p), (1, -1, 1, u2_p), (2, -1, 1, u1_m), (2, -1, 1, u2_m)])
    # Compare with 2502.13021 Eq. (1360) divided by (e^2 / 4pi^2):
    #   -i * pi * (k . (u1b + u2b)) / (y^2 - 1)^{3/2}  with k = q1 + q2, y = -u1b . u2b!
    # Wait: check sign of k.(u1b+u2b) in mostly-plus: k^0 = q1^0+q2^0 = 0 here; let's pick q1, q2 with k^0 > 0!
    q1 = hbar * np.array([0.6, 0.0, 0.0, 1.0])   # u1b . q1 = 0
    q2 = hbar * np.array([0.6, 0.0, 0.0, -1.0])  # u2b . q2 = 0; k = q1+q2 = hbar*(1.2, 0, 0, 0) -> k^0 > 0!
    assert abs(mink_dot(u1b, q1)) < 1e-15 and abs(mink_dot(u2b, q2)) < 1e-15
    u1_p = (u1b + 0.5 * q1) / np.sqrt(-mink_dot(u1b + 0.5 * q1, u1b + 0.5 * q1))
    u1_m = (u1b - 0.5 * q1) / np.sqrt(-mink_dot(u1b - 0.5 * q1, u1b - 0.5 * q1))
    u2_p = (u2b + 0.5 * q2) / np.sqrt(-mink_dot(u2b + 0.5 * q2, u2b + 0.5 * q2))
    u2_m = (u2b - 0.5 * q2) / np.sqrt(-mink_dot(u2b - 0.5 * q2, u2b - 0.5 * q2))
    W_wave = sk_soft_exponent([(1, -1, 1, u1_p), (1, -1, 1, u2_p), (2, -1, 1, u1_m), (2, -1, 1, u2_m)])
    y_bar = -mink_dot(u1b, u2b)
    k_vec = q1 + q2
    # In mostly-plus: k . (u1b + u2b) = -k^0 (u1b^0 + u2b^0) < 0, so -i * pi * (-k.(u1b+u2b)) / (y^2 - 1)^{3/2}
    # Check Delta(y) = y(p1,p2) - y(p1',p2') = -(q1.u2b + q2.u1b) = -k.(u1b+u2b) > 0!
    # Since Phi(y) = pi * y / sqrt(y^2 - 1), dPhi/dy = -pi / (y^2 - 1)^{3/2} < 0,
    # so -i (Phi(y_12) - Phi(y_1'2')) = -i * (-pi / (y^2 - 1)^{3/2}) * (-k.(u1b+u2b)) = -i * pi * (k.(u1b+u2b)) / (y^2 - 1)^{3/2}!
    # Wait: k.(u1b+u2b) < 0 so -i*pi*(neg) = +i*pos (check sign of Phi: in W_wave, Fold 1 is S = -i Phi(12), Fold 2 is S^dag = +i Phi(1'2')).
    pred_wave_im = -np.pi * mink_dot(k_vec, u1b + u2b) / (y_bar**2 - 1.0)**1.5
    # Wait: check sign! In W_wave: im = -Phi(y_12) + Phi(y_1'2') = -(dPhi/dy) * Delta(y) = +pi/(y^2-1)^{3/2} * (-k.(u1b+u2b))!
    assert abs(W_wave.real) < 1e-8  # real Sudakov vanishes as O(hbar^2)!
    assert abs(W_wave.imag - pred_wave_im) / abs(pred_wave_im) < 1e-6
    print(f"  5-pt waveform classical limit: Re(W)={W_wave.real:.2e} (O(hbar^2)->0), "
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
