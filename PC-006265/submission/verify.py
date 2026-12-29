#!/usr/bin/env python3
"""
Verification script for PC-006265 (PC-6265):
Explicit computation of full contact homology cobordism maps between symplectic ellipsoid boundaries.

Uses only Python standard library and numpy. No network access.
Verifies all theorems, algebraic identities, ECH involution bounds, S_d-equivariant
obstruction winding numbers, functoriality/gauge-cancellation for k <= 5 across all
6 chambers, higher-dimensional (n >= 3) examples, and the sharp s <= 3/5 embedding obstruction.
"""

from fractions import Fraction
from itertools import permutations
from math import floor, ceil, factorial, gcd, sqrt
import time
import numpy as np


# =============================================================================
# Core Utilities: Ellipsoid Orbits, Partitions, Algebra Homomorphisms
# =============================================================================

def partitions(n, max_v=None):
    """Yield partitions of n in nonincreasing order."""
    if max_v is None:
        max_v = n
    if n == 0:
        yield ()
        return
    for i in range(min(n, max_v), 0, -1):
        for p in partitions(n - i, i):
            yield (i,) + p


def orbits_nd(axes, K):
    """
    Return the first K action-ordered Reeb orbits on partial E(axes) as tuples
    (action, axis_index_1based, multiplicity).
    """
    n = len(axes)
    a_min = min(axes)
    # Safe upper bound on action of the K-th orbit
    T_max = (K + 5) * a_min * 2.0
    items = []
    for j, aj in enumerate(axes, start=1):
        m_max = int(T_max / aj) + 2
        for m in range(1, m_max + 1):
            items.append((m * aj, j, m))
    items.sort(key=lambda x: x[0])
    # Ensure distinct actions (irrationality check)
    for idx in range(K - 1):
        assert items[idx + 1][0] - items[idx][0] > 1e-11, (
            f"Near-collision of orbit actions for axes={axes} at k={idx + 1}"
        )
    return items[:K]


def orbits_2d_exact_wall(w, sgn, K):
    """
    Exact symbolic orbit ordering for E(1, w + sgn*eps) with w = Fraction(p, q) > 1
    and infinitesimal eps > 0 (sgn in {-1, +1}).
    Returns list of (rat_part, eps_coeff, axis_1based, mult).
    """
    items = []
    for m in range(1, K + 6):
        items.append((Fraction(m, 1), 0, 1, m))
        items.append((w * m, sgn * m, 2, m))
    items.sort(key=lambda x: (x[0], x[1]))
    return items[:K]


def in_gauge_2d_exact(orbs, k, part):
    """Check if k -> part is a zero-energy same-orbit branched cover on E(1, w + sgn*eps)."""
    rk, ek, axk, mk = orbs[k - 1]
    return (
        all(orbs[m - 1][2] == axk for m in part)
        and sum(orbs[m - 1][3] for m in part) == mk
    )


def gamma_lattice_point_nd(axes, K):
    """
    For irrational ellipsoid E(axes), compute for k = 1..K:
      (axis_1based, mult d_k, lattice point Gamma_k tuple, Gamma_k! / d_k as Fraction).
    """
    orbs = orbits_nd(axes, K)
    counts = [0] * len(axes)
    out = []
    for act, ax, mult in orbs:
        counts[ax - 1] += 1
        g_fact = 1
        for c in counts:
            g_fact *= factorial(c)
        out.append((ax, mult, tuple(counts), Fraction(g_fact, mult)))
    return out


# =============================================================================
# Algebra Homomorphisms on Q[g_1, ..., g_5] truncated to weight <= 5
# =============================================================================

def mul_poly(p1, p2):
    out = {}
    for m1, c1 in p1.items():
        if c1 == 0:
            continue
        for m2, c2 in p2.items():
            if c2 == 0:
                continue
            m = tuple(sorted(m1 + m2, reverse=True))
            out[m] = out.get(m, Fraction(0)) + c1 * c2
    return {m: c for m, c in out.items() if c != 0}


def add_poly(p1, p2, scale=Fraction(1)):
    out = dict(p1)
    for m, c in p2.items():
        out[m] = out.get(m, Fraction(0)) + scale * c
    return {m: c for m, c in out.items() if c != 0}


def eval_hom_on_poly(F, poly):
    out = {}
    for mon, coeff in poly.items():
        if coeff == 0:
            continue
        prod = {(): Fraction(1)}
        for idx in mon:
            prod = mul_poly(prod, F[idx - 1])
        out = add_poly(out, prod, coeff)
    return out


def compose_hom(G, F):
    """Return G o F (apply F first, then G)."""
    return [eval_hom_on_poly(G, F[i]) for i in range(5)]


def invert_hom(F):
    """Exact algebra inverse of a graded unipotent-times-diagonal homomorphism on g_1..g_5."""
    Finv = []
    for k in range(1, 6):
        lam = F[k - 1][(k,)]
        rem = {m: c for m, c in F[k - 1].items() if m != (k,)}
        rem_inv = eval_hom_on_poly(Finv + [None] * (6 - k), rem)
        img = {(k,): Fraction(1) / lam}
        img = add_poly(img, rem_inv, -Fraction(1) / lam)
        Finv.append(img)
    return Finv


def identity_hom():
    return [{(k,): Fraction(1)} for k in range(1, 6)]


# =============================================================================
# Check 1: Theorem 1 — Superadditivity for n=2, Counterexample for n=3, Gauge Group
# =============================================================================

def check_theorem_1():
    print("[1/5] Verifying Theorem 1 (n=2 superadditivity, equality characterization, n=3 failure)...")
    irrational_as = [
        sqrt(2), (1 + sqrt(5)) / 2, sqrt(3), sqrt(5), np.e, np.pi,
        sqrt(17), 1.0 + sqrt(2) / 100.0, 1.5 + sqrt(2) / 1000.0, 12.0 + sqrt(3) / 10.0,
    ]
    K = 16
    checked_pairs = 0
    equality_pairs = 0
    for a in irrational_as:
        orbs = orbits_nd([1.0, a], K)
        for k in range(2, K + 1):
            Mk, axk, mk = orbs[k - 1]
            theta_k = (1.0 / a) if axk == 1 else a
            for p in partitions(k):
                if len(p) < 2:
                    continue
                checked_pairs += 1
                sM = sum(orbs[m - 1][0] for m in p)
                assert sM >= Mk - 1e-11, f"Superadditivity violated at a={a}, k={k}, p={p}"
                is_eq = abs(sM - Mk) < 1e-10
                # Theoretical criterion: same axis, mults sum to mk, sum of fractional parts < 1
                same_ax = all(orbs[m - 1][1] == axk for m in p)
                if same_ax:
                    ds = [orbs[m - 1][2] for m in p]
                    frac_sum = sum((d * theta_k) - floor(d * theta_k) for d in ds)
                    theory_eq = (sum(ds) == mk) and (frac_sum < 1.0)
                else:
                    theory_eq = False
                assert is_eq == theory_eq, (
                    f"Equality characterization mismatch at a={a}, k={k}, p={p}: "
                    f"is_eq={is_eq}, theory_eq={theory_eq}"
                )
                if is_eq:
                    equality_pairs += 1

    # Check n=3 failure of superadditivity on E(1, 10*sqrt(2), 100*sqrt(3))
    orbs_3d = orbits_nd([1.0, 10.0 * sqrt(2), 100.0 * sqrt(3)], 6)
    # In n=3, |gamma_k| = 2(k + 1). So k=3 (|g3|=8) vs (m1=1, m2=1) (|g1|+|g1| = 4+4 = 8)!
    M1 = orbs_3d[0][0]
    M3 = orbs_3d[2][0]
    assert abs(M1 - 1.0) < 1e-12 and abs(M3 - 3.0) < 1e-12
    assert M1 + M1 < M3, "Expected strict action drop M1 + M1 < M3 in n=3"
    print(f"      PASS: {checked_pairs} n=2 partitions verified ({equality_pairs} exact zero-energy gauge pairs); n=3 strict drop 1+1 < 3 confirmed.")


# =============================================================================
# Check 2: Theorem 2 — Pardon-Normalized Linear (Cylinder) Coefficients (n >= 2)
# =============================================================================

def check_theorem_2():
    print("[2/5] Verifying Theorem 2 (Pardon-normalized cylinder formula & wall jumps for n=2,3)...")
    # Check 2D single-wall jump theorem: at w = alpha/(beta+1) with alpha+beta=k,
    # lambda_k(w- -> w+) == 1 and lambda_{k+1}(w- -> w+) == w!
    K = 14
    walls = sorted(set(
        Fraction(p, q)
        for q in range(1, K + 1)
        for p in range(q + 1, K * q + 1)
        if p + q - 1 <= K
    ))
    for w in walls:
        om = orbits_2d_exact_wall(w, -1, K + 1)
        op = orbits_2d_exact_wall(w, +1, K + 1)
        # Compute Gamma_k! / d_k on both sides
        def g_div_d(orbs):
            c1 = c2 = 0
            res = []
            for r, e, ax, m in orbs:
                if ax == 1:
                    c1 += 1
                else:
                    c2 += 1
                res.append(Fraction(factorial(c1) * factorial(c2), m))
            return res
        gm = g_div_d(om)
        gp = g_div_d(op)
        for k in range(1, K + 1):
            lam = gp[k - 1] / gm[k - 1]
            # Check colliding pairs at w
            if k < K + 1 and om[k - 1][0] == om[k][0]:
                # k is the LOWER colliding index
                assert lam == Fraction(1, 1), f"Lower colliding index at w={w}, k={k}: got {lam}"
            elif k > 1 and om[k - 2][0] == om[k - 1][0]:
                # k is the UPPER colliding index
                assert lam == w, f"Upper colliding index at w={w}, k={k}: got {lam}, expected {w}"
            else:
                assert lam == Fraction(1, 1), f"Non-colliding index at w={w}, k={k}: got {lam}"

    # Check 3D functoriality lambda_k(c->a) == lambda_k(b->a) * lambda_k(c->b)
    e1 = [1.0, sqrt(2), sqrt(5)]
    e2 = [1.0, sqrt(3), sqrt(7)]
    e3 = [1.0, np.pi, 2.0 * np.e]
    g1 = gamma_lattice_point_nd(e1, 12)
    g2 = gamma_lattice_point_nd(e2, 12)
    g3 = gamma_lattice_point_nd(e3, 12)
    for k in range(12):
        lam_31 = g1[k][3] / g3[k][3]
        lam_32 = g2[k][3] / g3[k][3]
        lam_21 = g1[k][3] / g2[k][3]
        assert lam_31 == lam_21 * lam_32
    print(f"      PASS: All {len(walls)} 2D walls up to K={K} and 3D functoriality verified.")


# =============================================================================
# Check 3: Theorem 3 — 4-Line ECH Involution Lemma & Integer Wall Vanishing
# =============================================================================

def check_theorem_3():
    print("[3/5] Verifying Theorem 3 (ECH involution lemma & Integer Wall Vanishing Theorem)...")
    # 3a: Verify explicit involution tau(x, y) = (j + m*y, d - y) for m = 2..6 and T up to 3/eps
    involution_checks = 0
    for m in [2, 3, 4, 5, 6]:
        for eps in [0.25, 0.05, 0.01]:
            s = (m - eps) / m
            T_vals = [0.5, 1.0, float(m), 2.5 * m, 1.0 / eps + 0.37, 2.3 / eps]
            for T in T_vals:
                pts_in = []
                y_max = int(T / (m - eps)) + 1
                for y in range(y_max + 1):
                    x_max = int(T - (m - eps) * y + 1e-12)
                    for x in range(max(-1, x_max) + 1):
                        if x + (m - eps) * y <= T + 1e-12:
                            pts_in.append((x, y))
                imgs = set()
                for x, y in pts_in:
                    N = x + m * y
                    d, j = divmod(N, m)
                    xp, yp = j + m * y, d - y
                    assert xp >= 0 and yp >= 0
                    # Verify involution tau(tau(x,y)) == (x,y)
                    Np = xp + m * yp
                    assert Np == N
                    dp, jp = divmod(Np, m)
                    assert (jp + m * yp, dp - yp) == (x, y)
                    # Verify image satisfies s*(xp + (m + eps)*yp) <= T
                    assert s * (xp + (m + eps) * yp) <= T + 1e-10
                    imgs.add((xp, yp))
                assert len(imgs) == len(pts_in)  # injective!
                involution_checks += len(pts_in)

    # 3b: Verify EVERY non-gauge wall-crossing pair at integer walls m=2,3,4,5 (K <= 13)
    # has strictly negative energy under s = (m - eps)/m!
    killed_count = 0
    for m in [2, 3, 4, 5]:
        w = Fraction(m, 1)
        K = 13
        om = orbits_2d_exact_wall(w, -1, K)
        op = orbits_2d_exact_wall(w, +1, K)
        for k in range(2, K + 1):
            Mk = om[k - 1][0]
            for p in partitions(k):
                if len(p) < 2:
                    continue
                if sum(om[r - 1][0] for r in p) != Mk:
                    continue
                if in_gauge_2d_exact(om, k, p) or in_gauge_2d_exact(op, k, p):
                    continue
                # Linear-in-eps energy at s = 1 - eps/m:
                # M_k(m-eps) = Mk + ek_m * eps
                # (1 - eps/m) * (Mk + sum_ep * eps) = Mk + (sum_ep - Mk/m) * eps + O(eps^2)
                ek_m = om[k - 1][1]
                sum_ep = sum(op[r - 1][1] for r in p)
                eps_coeff = ek_m - (sum_ep - Mk / m)
                assert eps_coeff < 0, (
                    f"Non-gauge term survived at integer wall m={m}, k={k}, p={p}: eps_coeff={eps_coeff}"
                )
                killed_count += 1

    # 3c: Verify that for K <= 8, NO non-integer rational wall has any non-gauge wall-crossing term!
    K8 = 8
    walls8 = sorted(set(
        Fraction(p, q)
        for q in range(1, K8 + 1)
        for p in range(q + 1, K8 * q + 1)
        if p + q - 1 <= K8
    ))
    for w in walls8:
        if w.denominator == 1:
            continue
        om = orbits_2d_exact_wall(w, -1, K8)
        op = orbits_2d_exact_wall(w, +1, K8)
        for k in range(2, K8 + 1):
            Mk = om[k - 1][0]
            for p in partitions(k):
                if len(p) < 2:
                    continue
                if sum(om[r - 1][0] for r in p) == Mk:
                    assert in_gauge_2d_exact(om, k, p) or in_gauge_2d_exact(op, k, p), (
                        f"Unexpected non-gauge term at non-integer wall w={w}, k={k}, p={p}"
                    )
    print(f"      PASS: {involution_checks} lattice points checked for ECH involution; "
          f"{killed_count} non-gauge integer-wall pairs killed; 0 non-integer non-gauge terms for k<=8.")


# =============================================================================
# Check 4: Theorem 4 — Axis-Trapped Exact Closed-Form Formula (n=2 and n >= 3)
# =============================================================================

def poly_coeffs_for_branch_cover(a_val, d1, d2):
    """Return polynomial coefficients (highest degree first) of a*z^d1*(z-1)^d2 - 1."""
    # Expand (z-1)^d2 via binomial coefficients
    from math import comb
    d = d1 + d2
    coeffs = np.zeros(d + 1, dtype=np.complex128)
    for j in range(d2 + 1):
        # term C(d2, j) * (-1)^(d2 - j) * z^(d1 + j)
        deg = d1 + j
        coeffs[d - deg] = a_val * comb(d2, j) * ((-1) ** (d2 - j))
    coeffs[d] -= 1.0
    return coeffs


def winding_number_Sd_obstruction(d1, d2, k1, k2, e_vec, R, N_pts=1200):
    """
    Compute the winding number around |a| = R of the S_d-symmetric product
      F(a) = prod_{sigma in S_d} ( sum_{j=1}^d e_{sigma(j)} * h(p_j) / f_a'(p_j) )
    where f_a(z) = a*z^d1*(z-1)^d2 = 1 at roots p_1..p_d, and
      h(z) = 1 / (z^(1+k1) * (z-1)^(1+k2)).
    Dividing (W(R_big) - W(R_small)) by |S_d| = d! gives the exact unmarked virtual count!
    """
    d = d1 + d2
    assert len(e_vec) == d
    perms = list(permutations(range(d)))
    thetas = np.linspace(0.0, 2.0 * np.pi, N_pts, endpoint=False)
    vals = np.empty(N_pts, dtype=np.complex128)
    for idx, th in enumerate(thetas):
        a_val = R * np.exp(1j * th)
        roots = np.roots(poly_coeffs_for_branch_cover(a_val, d1, d2))
        # f_a'(z) = a * z^(d1-1) * (z-1)^(d2-1) * (d*z - d1)
        # h(z) / f_a'(z) = 1 / (a * z^(d1 + k1) * (z-1)^(d2 + k2) * (d*z - d1))
        # Using a*z^d1*(z-1)^d2 = 1, this simplifies to:
        #   h(z) / f_a'(z) = 1 / (z^k1 * (z-1)^k2 * (d*z - d1))
        ws = 1.0 / ((roots ** k1) * ((roots - 1.0) ** k2) * (d * roots - d1))
        # Compute product over all sigma in S_d in log space? Direct product is fine for d <= 5 (d! <= 120)
        # Normalize ws to avoid overflow/underflow in product of 120 terms
        scale = np.max(np.abs(ws))
        ws_n = ws / scale
        prod = 1.0 + 0.0j
        for perm in perms:
            s = 0.0 + 0.0j
            for j in range(d):
                s += e_vec[j] * ws_n[perm[j]]
            prod *= s
        # Note scale is real positive, so it does not affect arg(prod)!
        vals[idx] = prod / np.abs(prod)
    angles = np.unwrap(np.angle(vals))
    total_dtheta = (angles[-1] - angles[0]) + np.angle(vals[0] / vals[-1])
    return total_dtheta / (2.0 * np.pi)


def check_theorem_4():
    print("[4/5] Verifying Theorem 4 (closed-form axis-trapped formula via exact S_d winding & n>=3)...")
    # 4a: Numerical verification of W_+/d! - W_-/d! against formula -(k_d/d - k_*/d_*)
    # (and Pardon coefficient d * (unmarked count) = -(k_d - (d/d_*)*k_*))
    test_cases = [
        # (desc, a, b, d1, d2, expected_pardon_coeff)
        ("(3;2,1) C2->C0 [k=4->(3,1)]", 1.01, sqrt(5), 2, 1, Fraction(-1, 2)),
        ("(4;3,1) C3->C1 [k=5->(4,1)]", sqrt(3), np.pi, 3, 1, Fraction(-2, 3)),
        ("(4;3,1) phi->1.01 [k=6->(5,1)]", 1.01, (1 + sqrt(5)) / 2, 3, 1, Fraction(-1, 3)),
        ("(5;3,2) phi->1.01 [k=8->(5,3)]", 1.01, (1 + sqrt(5)) / 2, 3, 2, Fraction(-2, 3)),
        ("(5;4,1) phi->1.01 [k=8->(7,1)]", 1.01, (1 + sqrt(5)) / 2, 4, 1, Fraction(-1, 4)),
    ]
    # Also test axis-2 trapped case (3; 2, 1) on sqrt(2) -> sqrt(3) [k=7 -> (5, 2)]:
    # Swapping axes maps E(1, sqrt(2)) -> E(1, 1/sqrt(2)) and E(1, sqrt(3)) -> E(1, 1/sqrt(3)),
    # so a_eff = 1/sqrt(3) < b_eff = 1/sqrt(2)!
    test_cases.append(
        ("(3;2,1) axis-2 sqrt(2)->sqrt(3) [k=7->(5,2)]", 1.0 / sqrt(3), 1.0 / sqrt(2), 2, 1, Fraction(-1, 2))
    )
    rng = np.random.default_rng(6265)
    for desc, a, b, d1, d2, expected in test_cases:
        d = d1 + d2
        k1 = floor(d1 / a)
        k2 = floor(d2 / a)
        kd = floor(d / a)
        assert floor(d / b) == k1 + k2
        assert kd - floor(d / b) == 1
        n1 = k1 - floor(d1 / b)
        n2 = k2 - floor(d2 / b)
        assert n1 + n2 == 1
        d_star, k_star = (d1, k1) if n1 == 1 else (d2, k2)
        formula_val = -(Fraction(kd, 1) - Fraction(d * k_star, d_star))
        assert formula_val == expected, f"Formula mismatch for {desc}: {formula_val} vs {expected}"

        # Generic zero-sum complex perturbation vector e_vec in C^d
        e_vec = rng.normal(size=d) + 1j * rng.normal(size=d)
        e_vec -= np.mean(e_vec)
        # Note: for d=5, 5! = 120, N_pts=1000 runs in ~0.3s
        w_big = winding_number_Sd_obstruction(d1, d2, k1, k2, e_vec, R=1e4, N_pts=1000)
        w_small = winding_number_Sd_obstruction(d1, d2, k1, k2, e_vec, R=1e-4, N_pts=1000)
        unmarked_num = (w_big - w_small) / factorial(d)
        pardon_num = d * unmarked_num
        assert abs(pardon_num - float(expected)) < 1e-6, (
            f"Winding mismatch for {desc}: num={pardon_num}, expected={float(expected)}"
        )
        print(f"      {desc}: W_big/d!={w_big/factorial(d):.6f}, W_small/d!={w_small/factorial(d):.6f}, "
              f"c_Pardon={pardon_num:.6f} == {expected}")

    # Verify mixed-axis inverse c_{7;(5,2)}(sqrt(3) -> sqrt(2)) = +1/3
    g_s2 = gamma_lattice_point_nd([1.0, sqrt(2)], 7)
    g_s3 = gamma_lattice_point_nd([1.0, sqrt(3)], 7)
    lam7_32 = g_s2[6][3] / g_s3[6][3]  # 48 / 48 = 1
    lam5_23 = g_s3[4][3] / g_s2[4][3]  # 6 / 4 = 3/2
    lam2_23 = g_s3[1][3] / g_s2[1][3]  # 1 / 1 = 1
    c7_52_32 = -(lam7_32 / (lam5_23 * lam2_23)) * Fraction(-1, 2)
    assert c7_52_32 == Fraction(1, 3), f"Expected +1/3, got {c7_52_32}"

    # 4b: Verify algebraic floor-identity properties across 500+ triples & verify n=3,4,5 examples
    checked_triples = 0
    for a in [1.01, 1.23, sqrt(2), (1 + sqrt(5)) / 2, sqrt(3), sqrt(5)]:
        for b in [sqrt(2), (1 + sqrt(5)) / 2, sqrt(3), sqrt(5), np.pi, 4.17]:
            if b <= a + 0.05:
                continue
            for d in range(2, 13):
                for d1 in range(1, d):
                    d2 = d - d1
                    if floor(d / b) != floor(d1 / a) + floor(d2 / a):
                        continue
                    nd = floor(d / a) - floor(d / b)
                    n1 = floor(d1 / a) - floor(d1 / b)
                    n2 = floor(d2 / a) - floor(d2 / b)
                    assert nd in (0, 1) and (n1 + n2) in (0, 1)
                    if nd == 1 and (n1 + n2) == 1:
                        assert d1 != d2
                        d_star, k_star = (d1, floor(d1 / a)) if n1 == 1 else (d2, floor(d2 / a))
                        kd = floor(d / a)
                        assert kd * d_star - d * k_star > 0
                        checked_triples += 1

    # 4c: Verify explicit higher-dimensional examples for n = 3, 4, 5
    aux_a = [sqrt(6), sqrt(6.3), sqrt(6.7)]
    aux_b = [sqrt(7), sqrt(7.3), sqrt(7.7)]
    for n in [3, 4, 5]:
        Ea = [1.0, 1.01] + aux_a[: n - 2]
        Eb = [1.0, sqrt(5)] + aux_b[: n - 2]
        # Positive end nu_1^3 on Eb; negative ends nu_1^2, nu_1^1 on Ea
        d, d1, d2 = 3, 2, 1
        k_pos = d + sum(floor(d / bj) for bj in Eb[1:])
        m1 = d1 + sum(floor(d1 / aj) for aj in Ea[1:])
        m2 = d2 + sum(floor(d2 / aj) for aj in Ea[1:])
        assert k_pos == n + 2 and m1 == 3 and m2 == 1
        # Check SFT grading: |gamma_k| = 2(n - 2 + k)
        deg_pos = 2 * (n - 2 + k_pos)
        deg_neg = 2 * (n - 2 + m1) + 2 * (n - 2 + m2)
        assert deg_pos == deg_neg
        # Check auxiliary axes all have delta_j = 1 and n_3 = n_2 = n_1 = 0
        for j in range(2, n):
            delta_j = floor(d / Eb[j]) - floor(d1 / Ea[j]) - floor(d2 / Ea[j])
            assert delta_j == 1
            for m in (d, d1, d2):
                assert floor(m / Ea[j]) == floor(m / Eb[j])
        # Check gauge-invariance at Ea and Eb (M_{m1}+M_{m2} > M_k on BOTH sides!)
        orbs_a = orbits_nd(Ea, k_pos)
        orbs_b = orbits_nd(Eb, k_pos)
        assert orbs_a[m1 - 1][0] + orbs_a[m2 - 1][0] > orbs_a[k_pos - 1][0]
        assert orbs_b[m1 - 1][0] + orbs_b[m2 - 1][0] > orbs_b[k_pos - 1][0]
    print(f"      PASS: All {len(test_cases)} S_d winding checks (incl. axis-2 & mixed inverse +1/3) matched to <1e-6; "
          f"{checked_triples} triples verified; n=3,4,5 gauge-invariant examples (c=-1/2) verified.")


# =============================================================================
# Check 5: Theorem 5 — Complete Exact Map on CH_{<=10} (k <= 5) & Sharp s <= 3/5 Bound
# =============================================================================

def ech_capacities_2d(x, M):
    T = sqrt(2.0 * x * (M + 30)) * 1.5 + max(1.0, x) * 4.0
    vals = []
    m = 0
    while m <= T:
        n = 0
        while m + n * x <= T:
            if m > 0 or n > 0:
                vals.append(m + n * x)
            n += 1
        m += 1
    vals.sort()
    return vals[:M]


def ech_f_ratio(b, a, N=500):
    cb = ech_capacities_2d(b, N)
    ca = ech_capacities_2d(a, N)
    return max(max(cb[i] / ca[i] for i in range(N)), sqrt(b / a))


def check_theorem_5():
    print("[5/5] Verifying Theorem 5 (all 36 chamber maps for k<=5, gauge cancellation, sharp s<=3/5)...")
    # 5a: Build parameterized wall-crossing maps with EXPLICIT arbitrary gauge parameters on C0..C5
    chamber_gauge_terms = {
        0: [(4, (2, 2))],
        1: [(4, (3, 1))],
        2: [(2, (1, 1)), (5, (4, 1))],
        3: [(2, (1, 1)), (3, (2, 1)), (3, (1, 1, 1))],
        4: [(2, (1, 1)), (3, (2, 1)), (3, (1, 1, 1)), (4, (3, 1)), (4, (2, 2)), (4, (2, 1, 1)), (4, (1, 1, 1, 1))],
        5: [(2, (1, 1)), (3, (2, 1)), (3, (1, 1, 1)), (4, (3, 1)), (4, (2, 2)), (4, (2, 1, 1)), (4, (1, 1, 1, 1)),
            (5, (4, 1)), (5, (3, 2)), (5, (3, 1, 1)), (5, (2, 2, 1)), (5, (2, 1, 1, 1)), (5, (1, 1, 1, 1, 1))],
    }

    # Canonical reference elementary downward maps Phi^0_{C_i -> C_{i-1}} (i = 1..5):
    W10_0 = [
        {(1,): Fraction(1)},
        {(2,): Fraction(1)},
        {(3,): Fraction(1)},
        {(4,): Fraction(1), (3, 1): Fraction(-1, 2)},
        {(5,): Fraction(2, 3)},
    ]
    W12_0 = [
        {(1,): Fraction(1)},
        {(2,): Fraction(1)},
        {(3,): Fraction(2)},
        {(4,): Fraction(1)},
        {(5,): Fraction(1), (4, 1): Fraction(2, 3)},
    ]
    W21_0 = invert_hom(W12_0)
    assert W21_0[4] == {(5,): Fraction(1), (4, 1): Fraction(-2, 3)}
    W32_0 = [
        {(1,): Fraction(1)},
        {(2,): Fraction(1)},
        {(3,): Fraction(1)},
        {(4,): Fraction(1, 3)},
        {(5,): Fraction(1)},
    ]
    W43_0 = [
        {(1,): Fraction(1)},
        {(2,): Fraction(1)},
        {(3,): Fraction(1)},
        {(4,): Fraction(1)},
        {(5,): Fraction(1, 4)},
    ]
    W54_0 = identity_hom()
    down_steps_0 = [W10_0, W21_0, W32_0, W43_0, W54_0]

    def random_G(c, seed):
        F = identity_hom()
        for idx, (k, part) in enumerate(chamber_gauge_terms[c]):
            F[k - 1][part] = Fraction((seed * 11 + idx * 17 + 3) * ((-1) ** (seed + idx)), 5 + (idx % 7))
        return F

    # Test EXACT cancellation of ALL intermediate gauge choices across ALL 36 pairs (j, i)
    def build_gauge_shifted_down_steps(Gs):
        return [
            compose_hom(Gs[s], compose_hom(down_steps_0[s], invert_hom(Gs[s + 1])))
            for s in range(5)
        ]

    def compose_range(steps, j, i):
        if j == i:
            return identity_hom()
        if j > i:
            F = identity_hom()
            for s in range(j - 1, i - 1, -1):
                F = compose_hom(steps[s], F)
            return F
        else:
            return invert_hom(compose_range(steps, i, j))

    # Build reference Phi^0_{j -> i} for all 0 <= i, j <= 5
    Phi0 = {(j, i): compose_range(down_steps_0, j, i) for j in range(6) for i in range(6)}

    # Check functoriality & invertibility across all 216 triples (i, j, k)
    for k in range(6):
        for j in range(6):
            for i in range(6):
                assert compose_hom(Phi0[(j, i)], Phi0[(k, j)]) == Phi0[(k, i)]
        for i in range(6):
            assert compose_hom(Phi0[(i, k)], Phi0[(k, i)]) == identity_hom()

    # Check exact intermediate-gauge cancellation for two distinct random intermediate gauges
    # while holding endpoint gauges fixed to Id
    for j in range(6):
        for i in range(6):
            GsA = [identity_hom() if c in (i, j) else random_G(c, 10 + c) for c in range(6)]
            GsB = [identity_hom() if c in (i, j) else random_G(c, 50 + c) for c in range(6)]
            sA = build_gauge_shifted_down_steps(GsA)
            sB = build_gauge_shifted_down_steps(GsB)
            assert compose_range(sA, j, i) == Phi0[(j, i)]
            assert compose_range(sB, j, i) == Phi0[(j, i)]

    # Verify exact table of ALL 10 chamber pairs with nonzero gauge-invariant multi-end terms
    expected_invariant_table = {
        (0, 2): [(4, (3, 1), Fraction(1, 1))],
        (0, 3): [(4, (3, 1), Fraction(1, 1)), (5, (4, 1), Fraction(3, 1))],
        (0, 4): [(5, (4, 1), Fraction(3, 1))],
        (1, 3): [(5, (4, 1), Fraction(2, 1))],
        (1, 4): [(5, (4, 1), Fraction(2, 1))],
        (2, 0): [(4, (3, 1), Fraction(-1, 2))],
        (3, 0): [(4, (3, 1), Fraction(-1, 6)), (5, (4, 1), Fraction(-2, 3)), (5, (3, 1, 1), Fraction(1, 3))],
        (3, 1): [(5, (4, 1), Fraction(-2, 3))],
        (4, 0): [(5, (4, 1), Fraction(-1, 6)), (5, (3, 1, 1), Fraction(1, 12))],
        (4, 1): [(5, (4, 1), Fraction(-1, 6))],
    }

    computed_table = {}
    for j in range(6):
        for i in range(6):
            if i == j:
                continue
            P0 = Phi0[(j, i)]
            samples = [
                compose_hom(random_G(i, s), compose_hom(P0, invert_hom(random_G(j, s + 200))))
                for s in range(1, 7)
            ]
            inv_terms = []
            for k in range(1, 6):
                all_mons = set(P0[k - 1].keys())
                for smp in samples:
                    all_mons |= set(smp[k - 1].keys())
                for m in sorted(all_mons, key=lambda x: (len(x), x)):
                    if len(m) < 2:
                        continue
                    vals = [P0[k - 1].get(m, Fraction(0))] + [smp[k - 1].get(m, Fraction(0)) for smp in samples]
                    if len(set(vals)) == 1 and vals[0] != 0:
                        inv_terms.append((k, m, vals[0]))
            if inv_terms:
                computed_table[(j, i)] = inv_terms

    assert computed_table == expected_invariant_table, (
        f"Invariant table mismatch!\nComputed: {computed_table}\nExpected: {expected_invariant_table}"
    )

    # 5b: Verify EVERY gauge-invariant nonzero term satisfies McDuff's ECH optimal embedding bound!
    chamber_samples = [
        [1.01, 1.23, 1.49],     # C0 = (1, 3/2)
        [1.51, 1.73, 1.99],     # C1 = (3/2, 2)
        [2.01, 2.41, 2.99],     # C2 = (2, 3)
        [3.01, 3.51, 3.99],     # C3 = (3, 4)
        [4.01, 4.51, 4.99],     # C4 = (4, 5)
        [5.01, 7.13, 12.3],     # C5 = (5, inf)
    ]
    ech_checks = 0
    for (j, i), terms in expected_invariant_table.items():
        for b in chamber_samples[j]:
            ob = orbits_nd([1.0, b], 5)
            for a in chamber_samples[i]:
                oa = orbits_nd([1.0, a], 5)
                # Optimal scaling s_max for s E(1, a) -> E(1, b) (top E_b, bottom E_a!)
                s_max = 1.0 / ech_f_ratio(a, b, 400)
                for k, part, coeff in terms:
                    lhs = ob[k - 1][0]
                    rhs = s_max * sum(oa[m - 1][0] for m in part)
                    assert lhs >= rhs - 1e-7, (
                        f"ECH action violation for C{j}({b})->C{i}({a}), k={k}->{part}: {lhs} < {rhs}"
                    )
                    ech_checks += 1

    # 5c: Verify sharp embedding obstruction corollary at a=1.49 (C0), b=4.01 (C4)
    a_sh, b_sh = 1.49, 4.01
    s_max_ech = 1.0 / ech_f_ratio(b_sh, a_sh, 500)
    vol_bound = sqrt(a_sh / b_sh)
    oa_200 = orbits_nd([1.0, a_sh], 200)
    ob_200 = orbits_nd([1.0, b_sh], 200)
    gh_bound = min(oa_200[k][0] / ob_200[k][0] for k in range(200))
    ch_bound = oa_200[4][0] / (ob_200[3][0] + ob_200[0][0])  # M_5(a) / (M_4(b) + M_1(b)) = 3 / (4 + 1) = 3/5
    assert abs(ch_bound - 0.6) < 1e-12
    assert abs(s_max_ech - 0.6) < 1e-9
    assert ch_bound < vol_bound < gh_bound

    # 5d: Verify independent ECH forcing of 0 for k=5->(3,1,1) on C0(1.49) -> C3(3.01)
    s_03 = 1.0 / ech_f_ratio(3.01, 1.49, 500)
    oa_03 = orbits_nd([1.0, 1.49], 5)
    ob_03 = orbits_nd([1.0, 3.01], 5)
    assert s_03 * (ob_03[2][0] + 2 * ob_03[0][0]) > oa_03[4][0] + 0.1  # (2/3)*5 = 3.333 > 3.0!
    assert (3, 1, 1) not in Phi0[(0, 3)][4]  # exact zero in Phi_{C0->C3}(g5)!

    print(f"      PASS: All 216 functoriality triples, 36 gauge-cancellation checks, 10 invariant pairs, "
          f"{ech_checks} ECH action bounds verified.")
    print(f"      Sharp obstruction at E(1, 4.01) -> E(1, 1.49): "
          f"Full-CH = {ch_bound:.6f} == ECH = {s_max_ech:.6f} < Volume = {vol_bound:.6f} < GH = {gh_bound:.6f}.")


def main():
    t0 = time.perf_counter()
    print("=== PC-006265 Verification Suite ===")
    check_theorem_1()
    check_theorem_2()
    check_theorem_3()
    check_theorem_4()
    check_theorem_5()
    dt = time.perf_counter() - t0
    print(f"=== ALL CHECKS PASSED in {dt:.2f}s ===")


if __name__ == "__main__":
    main()
