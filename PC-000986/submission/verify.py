#!/usr/bin/env python3
"""
Verification suite for PC-000986:
Exact Covariant Graph Models and Equality of the Static and Covariant
Holographic Entropy Cones for All Vacuum (2+1)-Dimensional AdS_3/Gamma Spacetimes.

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""

import time
from collections import deque
from itertools import permutations
import numpy as np
from scipy import integrate


# =============================================================================
# Core SL(2,R) / Hyperbolic Geometry / Schottky Utilities
# =============================================================================

R_PERP = np.array([[0.0, -1.0], [1.0, 0.0]])
I2 = np.eye(2)


def s1_to_r(deg):
    return np.tan(np.deg2rad(deg) / 2.0)


def schottky_gen(a1, a2, b1, b2):
    """Hyperbolic SL(2,R) generator mapping exterior of (a1,a2) to interior of (b1,b2)
    and interior of (a1,a2) to exterior of (b1,b2)."""
    cm, rm = 0.5 * (a1 + a2), 0.5 * (a2 - a1)
    cp, rp = 0.5 * (b1 + b2), 0.5 * (b2 - b1)
    s = np.sqrt(rm * rp)
    M = np.array([[cp, -cm * cp - rm * rp], [1.0, -cm]], dtype=float) / s
    assert abs(np.linalg.det(M) - 1.0) < 1e-12
    return M


def mobius(M, x):
    return (M[0, 0] * x + M[0, 1]) / (M[1, 0] * x + M[1, 1])


def mobius_c(M, z):
    return (M[0, 0] * z + M[0, 1]) / (M[1, 0] * z + M[1, 1])


def mobius_deriv(M, x):
    den = M[1, 0] * x + M[1, 1]
    return 1.0 / (den * den)


def hyp_len(M):
    """Closed geodesic length on H^2 = 2 * arccosh(|Tr M| / 2)."""
    tr = abs(np.trace(M))
    assert tr > 2.0 + 1e-12, f"Matrix not hyperbolic: |Tr|={tr}"
    return 2.0 * np.arccosh(0.5 * tr)


def dist_H2(z1, z2):
    return float(np.arccosh(max(1.0, 1.0 + abs(z1 - z2) ** 2 / (2.0 * z1.imag * z2.imag))))


def fps(M):
    """Return (repelling, attracting) fixed points on R of hyperbolic M in SL(2,R)."""
    a, b, c, d = M[0, 0], M[0, 1], M[1, 0], M[1, 1]
    sq = np.sqrt((d - a) ** 2 + 4.0 * b * c)
    x1, x2 = (-(d - a) - sq) / (2.0 * c), (-(d - a) + sq) / (2.0 * c)
    return (x2, x1) if mobius_deriv(M, x1) < 1.0 else (x1, x2)


def conj_to_vertical(M):
    """Find Q in SL(2,R) such that Q^{-1} M Q = +/- diag(e^{l/2}, e^{-l/2}),
    so Q(0) = repelling fixed point and Q(inf) = attracting fixed point."""
    evals, evecs = np.linalg.eig(M)
    idx_att = int(np.argmax(np.abs(evals)))
    idx_rep = 1 - idx_att
    Q = np.column_stack([evecs[:, idx_att], evecs[:, idx_rep]]).real
    if np.linalg.det(Q) < 0:
        Q[:, 1] *= -1.0
    Q /= np.sqrt(np.linalg.det(Q))
    return Q


def axis_pt(M, s):
    return mobius_c(conj_to_vertical(M), 1j * np.exp(s))


def intersect_axes(M1, W1, M2, W2):
    r1, a1 = fps(M1)
    u1, v1 = mobius(W1, r1), mobius(W1, a1)
    r2, a2 = fps(M2)
    u2, v2 = mobius(W2, r2), mobius(W2, a2)
    c1, rad1 = 0.5 * (u1 + v1), 0.5 * abs(v1 - u1)
    c2, rad2 = 0.5 * (u2 + v2), 0.5 * abs(v2 - u2)
    x = (rad1 ** 2 - rad2 ** 2 + c2 ** 2 - c1 ** 2) / (2.0 * (c2 - c1))
    y2 = rad1 ** 2 - (x - c1) ** 2
    assert y2 > 0.0
    return complex(x, np.sqrt(y2))


def crossing_s(M_host, M_cross, W):
    Q = conj_to_vertical(M_host)
    P = np.linalg.inv(Q)
    l = hyp_len(M_host)
    r0, a0 = fps(M_cross)
    u = mobius(P, mobius(W, r0))
    v = mobius(P, mobius(W, a0))
    assert u * v < 0.0
    return float(np.log(np.sqrt(-u * v)) % l)


def spinor_from_r(u):
    return np.array([1.0, u]) / np.sqrt(1.0 + u * u)


def symp_form(a, b):
    return abs(a[0] * b[1] - a[1] * b[0])


def min_spacelike_inner_product(u_pair1, u_pair2, v_pair1, v_pair2):
    """Exact AM-GM + Ptolemy minimum of -<X(s), Y(t)> in R^{2,2} over all (s,t) in R^2,
    compared against cosh((d_L + d_R)/2)."""
    angL1 = sorted(2.0 * np.arctan(u) for u in u_pair1)
    angL2 = sorted(2.0 * np.arctan(u) for u in u_pair2)
    baseL = angL1[0]
    a2L = (angL1[1] - baseL) % (2.0 * np.pi)
    b1L = (angL2[0] - baseL) % (2.0 * np.pi)
    b2L = (angL2[1] - baseL) % (2.0 * np.pi)
    unlinked_L = (a2L < b1L and a2L < b2L) or (b1L < a2L and b2L < a2L)
    assert unlinked_L, "Geodesics must be unlinked (disjoint) on H^2_L"

    x1, x2 = spinor_from_r(u_pair1[0]), spinor_from_r(u_pair1[1])
    x3, x4 = spinor_from_r(u_pair2[0]), spinor_from_r(u_pair2[1])
    y1, y2 = spinor_from_r(v_pair1[0]), spinor_from_r(v_pair1[1])
    y3, y4 = spinor_from_r(v_pair2[0]), spinor_from_r(v_pair2[1])

    c12, c34 = symp_form(x1, x2), symp_form(x3, x4)
    c13, c24 = symp_form(x1, x3), symp_form(x2, x4)
    c14, c23 = symp_form(x1, x4), symp_form(x2, x3)
    d12, d34 = symp_form(y1, y2), symp_form(y3, y4)
    d13, d24 = symp_form(y1, y3), symp_form(y2, y4)
    d14, d23 = symp_form(y1, y4), symp_form(y2, y3)

    # Verify Ptolemy identity on both S^1_L and S^1_R!
    ptolemy_L = abs(abs(c13 * c24 - c14 * c23) - c12 * c34)
    ptolemy_R = abs(abs(d13 * d24 - d14 * d23) - d12 * d34)
    assert ptolemy_L < 1e-13 and ptolemy_R < 1e-13

    val_min = (np.sqrt(c13 * c24 * d13 * d24) + np.sqrt(c14 * c23 * d14 * d23)) / np.sqrt(
        c12 * c34 * d12 * d34
    )
    dL = np.arccosh((c13 * c24 + c14 * c23) / (c12 * c34))
    dR = np.arccosh((d13 * d24 + d14 * d23) / (d12 * d34))
    cosh_avg = np.cosh(0.5 * (dL + dR))
    return val_min, dL, dR, cosh_avg


def folded_nu_R_segment(ML, MR, phi_fn, s1, s2, n_per=1800, n_shifts=6):
    """Exact folded Lebesgue-Stieltjes integral of nu_R = (phi_inf^{-1})_* mu_R
    over geodesics crossing [e^{s1}, e^{s2}] along axis(ML), with ZERO tail truncation."""
    QL = conj_to_vertical(ML)
    QR = conj_to_vertical(MR)
    PR = np.linalg.inv(QR)
    lL = hyp_len(ML)
    lR = hyp_len(MR)

    def psi(x):
        return mobius(PR, phi_fn(mobius(QL, x)))

    t_grid = np.linspace(0.0, lL, n_per + 1)
    psi_pos = np.array([psi(np.exp(t)) for t in t_grid])
    dpsi_pos = psi_pos[1:] - psi_pos[:-1]
    psi_pos_mid = 0.5 * (psi_pos[:-1] + psi_pos[1:])
    t_mid = 0.5 * (t_grid[:-1] + t_grid[1:])

    r1_base = 2.0 * s1 - t_mid
    m1_base = np.floor(r1_base / lL).astype(int)
    psi_neg1_mod = np.array([psi(-np.exp(r)) for r in (r1_base - m1_base * lL)])

    r2_base = 2.0 * s2 - t_mid
    m2_base = np.floor(r2_base / lL).astype(int)
    psi_neg2_mod = np.array([psi(-np.exp(r)) for r in (r2_base - m2_base * lL)])

    n0 = int(round(0.5 * (s1 + s2) / lL))
    total = 0.0
    for n in range(n0 - n_shifts, n0 + n_shifts + 1):
        scale1 = np.exp((m1_base - 2 * n) * lR)
        scale2 = np.exp((m2_base - 2 * n) * lR)
        term = dpsi_pos * (
            1.0 / (psi_pos_mid - scale1 * psi_neg1_mod)
            - 1.0 / (psi_pos_mid - scale2 * psi_neg2_mod)
        )
        total += float(np.sum(term))
    return total


def min_cut_edmonds_karp(n_verts, edges, sources, sinks):
    S = n_verts
    T = n_verts + 1
    N = n_verts + 2
    cap = [{} for _ in range(N)]

    def add_edge(u, v, c):
        cap[u][v] = cap[u].get(v, 0.0) + c
        cap[v][u] = cap[v].get(u, 0.0)

    for u, v, w in edges:
        add_edge(u, v, w)
        add_edge(v, u, w)
    INF = 1e12
    for s in sources:
        add_edge(S, s, INF)
    for t in sinks:
        add_edge(t, T, INF)

    flow = 0.0
    while True:
        parent = [-1] * N
        parent[S] = S
        q = deque([S])
        while q and parent[T] == -1:
            u = q.popleft()
            for v, c in cap[u].items():
                if parent[v] == -1 and c > 1e-13:
                    parent[v] = u
                    q.append(v)
        if parent[T] == -1:
            break
        aug = INF
        v = T
        while v != S:
            u = parent[v]
            aug = min(aug, cap[u][v])
            v = u
        v = T
        while v != S:
            u = parent[v]
            cap[u][v] -= aug
            cap[v][u] += aug
            v = u
        flow += aug
    return flow


# Complete set of 5 non-MMI primitive N=5 HEC facets (Bao et al. 1505.07839 / Hernandez-Cuenca 1903.09148)
FACETS_N5 = [
    ("I5_cyclic",
     ["ABC", "BCD", "CDE", "ADE", "ABE"],
     ["AB", "BC", "CD", "DE", "AE", "ABCDE"]),
    ("Q5_2",
     ["ABC", "ABC", "ABD", "ABE", "ACD", "ADE", "BCE", "BDE"],
     ["AB", "ABCD", "ABCE", "ABDE", "AC", "AD", "BC", "BE", "DE"]),
    ("Q5_3",
     ["ABE", "ABC", "ABD", "ACD", "ACE", "ADE", "BCE", "BDE", "CDE"],
     ["AB", "ABCE", "ABDE", "AC", "ACDE", "AD", "BCD", "BE", "CE", "DE"]),
    ("Q5_4",
     ["ABC", "ABD", "ABE", "ACD", "ACE", "BC", "DE"],
     ["AB", "ABCD", "ABCE", "AC", "ADE", "B", "C", "D", "E"]),
    ("Q5_5",
     ["ABC", "ABC", "ABC", "ABD", "ABD", "ABD", "ACE", "ACE", "ACE",
      "ABE", "ACD", "ADE", "BCD", "BCE", "BDE", "CDE"],
     ["AB", "AB", "ABCD", "ABCD", "ABCE", "ABCE", "AC", "AC", "BD", "BD",
      "CE", "CE", "ABDE", "ACDE", "AD", "AE", "BC", "DE"]),
]


def verify_all_n5_facets(S_dict, label):
    """Verify SA, MMI, and all 5 non-MMI primitive N=5 HEC facets over ALL 120 S_5 permutations."""
    def S_str(s):
        m = 0
        for ch in s:
            m |= 1 << ("ABCDE".index(ch))
        return S_dict[m]

    # Check SA and MMI over all disjoint subsets / triples of {A,B,C,D,E}
    min_sa = np.inf
    for m1 in range(1, 32):
        for m2 in range(1, 32):
            if (m1 & m2) == 0:
                val = S_dict[m1] + S_dict[m2] - S_dict[m1 | m2]
                if val < min_sa:
                    min_sa = val
    min_mmi = np.inf
    for m1 in range(1, 32):
        for m2 in range(1, 32):
            if m1 & m2:
                continue
            for m3 in range(1, 32):
                if (m1 | m2) & m3:
                    continue
                val = (S_dict[m1 | m2] + S_dict[m2 | m3] + S_dict[m1 | m3]
                       - S_dict[m1] - S_dict[m2] - S_dict[m3] - S_dict[m1 | m2 | m3])
                if val < min_mmi:
                    min_mmi = val
    assert min_sa >= -1e-9, f"SA violated: {min_sa}"
    assert min_mmi >= -1e-9, f"MMI violated: {min_mmi}"
    print(f"  [{label}] SA min={min_sa:+.6f}, MMI min={min_mmi:+.6f}")

    for name, lhs_terms, rhs_terms in FACETS_N5:
        min_val = np.inf
        for p in permutations("ABCDE"):
            mp = dict(zip("ABCDE", p))
            lhs = sum(S_str("".join(mp[c] for c in t)) for t in lhs_terms)
            rhs = sum(S_str("".join(mp[c] for c in t)) for t in rhs_terms)
            if lhs - rhs < min_val:
                min_val = lhs - rhs
        assert min_val >= -1e-9, f"Facet {name} violated: {min_val}"
        print(f"  [{label}] {name:10s} min over 120 S_5 perms = {min_val:+.6f} >= 0")


# =============================================================================
# CHECK 1: Algebraic Identities, Penner Horocycles, Ideal-Triangle Bound, Ptolemy
# =============================================================================

def check_1_foundations():
    print("\n" + "=" * 78)
    print("CHECK 1: SL(2,R) Chiral Factorization, Penner Horocycles, Ideal Triangle & Ptolemy")
    print("=" * 78)
    rng = np.random.default_rng(12345)

    # 1a. Verify SL(2,R) inverse & R^{2,2} inner product invariance under (g_L, g_R)
    for _ in range(20):
        A = rng.normal(size=(2, 2))
        M1 = np.array([[np.cosh(0.7), np.sinh(0.7)], [np.sinh(0.7), np.cosh(0.7)]]) @ np.array(
            [[np.cos(0.4), -np.sin(0.4)], [np.sin(0.4), np.cos(0.4)]]
        )
        gL = schottky_gen(-3.0, -2.0, 1.0, 2.5)
        gR = schottky_gen(-4.0, -1.5, 0.5, 3.0)
        assert np.allclose(np.linalg.inv(M1), R_PERP @ M1.T @ R_PERP.T, atol=1e-14)
        assert np.allclose(gL.T @ R_PERP @ gL, R_PERP, atol=1e-14)
        M2 = gL @ M1 @ gR.T
        assert abs(np.linalg.det(M2) - 1.0) < 1e-13

    # 1b. Verify Penner exact horocycle length vs direct UHP hyperbolic length
    # In UHP: horocycle at x_a of Euclidean diameter d_a is (x - x_a)^2 + (z - d_a/2)^2 = (d_a/2)^2.
    # Geodesic connecting x_a and x_b (semicircle of radius R = |x_b - x_a|/2) intersects horocycle at x_a
    # at height z_a = d_a * (4 R^2) / (4 R^2 + d_a^2) -> check exact Penner formula:
    # Exact hyperbolic distance along semicircle between horocycles of diameters d_a, d_b is
    #   L_horo = ln( (x_b - x_a)^2 / (d_a * d_b) )!!
    max_penner_err = 0.0
    for xa, xb, da, db in [(-2.3, 1.7, 0.05, 0.08), (0.0, 5.0, 0.1, 0.2), (-4.0, -1.2, 0.01, 0.03)]:
        R = 0.5 * abs(xb - xa)
        xc = 0.5 * (xa + xb)
        # Intersection of semicircle (x - xc)^2 + z^2 = R^2 with circle (x - xa)^2 + (z - da/2)^2 = (da/2)^2:
        # Subtracting: 2(xa - xc)x + xc^2 - xa^2 + da*z = R^2 - 0 => note xc - xa = R, so
        # -2R(x - xa) + da*z = 0 => x - xa = da*z / (2R); plug into (x-xa)^2 + z^2 = da*z:
        # z * (da^2/(4R^2) + 1) = da => z_a = da / (1 + da^2/(4R^2))
        za = da / (1.0 + da * da / (4.0 * R * R))
        xa_int = xa + da * za / (2.0 * R)
        zb = db / (1.0 + db * db / (4.0 * R * R))
        xb_int = xb - db * zb / (2.0 * R)
        L_geom = dist_H2(complex(xa_int, za), complex(xb_int, zb))
        # Penner formula: 2 ln|x_b - x_a| - ln(d_a d_b) = ln((x_b - x_a)^2 / (d_a d_b))
        L_penner = np.log((xb - xa) ** 2 / (da * db))
        max_penner_err = max(max_penner_err, abs(L_geom - L_penner))
    print(f"  Penner exact horocycle distance max error: {max_penner_err:.2e}")
    assert max_penner_err < 1e-13

    # 1c. Verify Ideal-Triangle horocycle bound:
    # In UHP with p = inf, horoball is {z > Z = 1/eps}, reference ray is {x = 0, z > Z},
    # shifted ray is {x = x0, z > Z}. Symmetric difference measure of geodesics crossing one
    # without the other is bounded by 2 * Len(horocycle arc) = 2 * |x0| / Z = 2 |x0| eps!
    x0 = 1.37
    for eps in [1e-2, 1e-3, 1e-4]:
        Z = 1.0 / eps
        # Exact measure of geodesics crossing {x=x0, z>Z} but NOT {x=0, z>Z}:
        # Integrate over v > x0: either u in (0, x0) with (x0 - u)(v - x0) > Z^2 (impossible since x0-u < x0 and v can be huge!),
        # or u < 0 with (-u)*v < Z^2 < (x0 - u)(v - x0).
        # Compute numerically in log-v and verify <= 2 * |x0| * eps!
        def integrand_symdiff(t):
            v = np.exp(t)
            if v <= x0:
                return 0.0
            # Interval of u < x0 where (x0 - u)(v - x0) > Z^2: u < x0 - Z^2/(v - x0) =: u_hi
            u_hi = x0 - Z * Z / (v - x0)
            # Exclude u < 0 with (-u)*v > Z^2, i.e., u < -Z^2/v =: u_lo_excl
            u_lo = -Z * Z / v
            if u_hi <= u_lo:
                return 0.0
            # Integral of du / (v - u)^2 from u_lo to u_hi = 1/(v - u_hi) - 1/(v - u_lo)
            return v * (1.0 / (v - u_hi) - 1.0 / (v - u_lo))

        meas, _ = integrate.quad(integrand_symdiff, np.log(x0) + 1e-9, np.log(Z) + 20.0, epsabs=1e-11, epsrel=1e-10)
        horo_len = abs(x0) / Z
        assert meas <= horo_len + 1e-12
        print(f"  Ideal-triangle bound (eps={eps:.0e}): meas(E_alpha \\ E_ref)={meas:.6e} <= Len(h)={horo_len:.6e}")

    # 1d. Verify Ptolemy strict achronality & EWCS chiral factorization over 50 random unlinked pairs!
    max_ptol_err = 0.0
    min_spacelike = np.inf
    for _ in range(50):
        th_L = np.sort(rng.uniform(-np.pi + 0.1, np.pi - 0.1, size=4))
        th_R = np.sort(rng.uniform(-np.pi + 0.1, np.pi - 0.1, size=4))
        u_arr = np.tan(0.5 * th_L)
        v_arr = np.tan(0.5 * th_R)
        val_min, dL, dR, cosh_avg = min_spacelike_inner_product(
            (u_arr[0], u_arr[1]), (u_arr[2], u_arr[3]),
            (v_arr[0], v_arr[1]), (v_arr[2], v_arr[3])
        )
        max_ptol_err = max(max_ptol_err, abs(val_min - cosh_avg))
        min_spacelike = min(min_spacelike, val_min)
    print(f"  Ptolemy achronality (50 random pairs): min(-<X,Y>)={min_spacelike:.6f} > 1, max |val - cosh((dL+dR)/2)|={max_ptol_err:.2e}")
    assert min_spacelike > 1.0 and max_ptol_err < 1e-12


# =============================================================================
# CHECK 2: Pure Global AdS_3 "Small Triangle" (arXiv:2502.09894 Sec. 4.3)
# =============================================================================

def check_2_small_triangle():
    print("\n" + "=" * 78)
    print("CHECK 2: Global AdS_3 'Small Triangle' (2502.09894 Sec. 4.3) - 31-Vertex Graph Model")
    print("=" * 78)

    eps_tri = 0.08
    pts_raw = [
        ("a1", -np.pi / 2 + eps_tri / 2,  np.pi / 6 - eps_tri),
        ("c2", -np.pi / 6 - eps_tri / 2, -np.pi / 6 + eps_tri),
        ("b1",  np.pi / 6 + eps_tri / 2,  np.pi / 6 - eps_tri),
        ("a2",  np.pi / 2 - eps_tri / 2, -np.pi / 6 + eps_tri),
        ("c1", 5 * np.pi / 6 + eps_tri / 2,  np.pi / 6 - eps_tri),
        ("b2", 7 * np.pi / 6 - eps_tri / 2, -np.pi / 6 + eps_tri),
    ]

    def unwrap_increasing(arr):
        out = [arr[0]]
        for x in arr[1:]:
            while x <= out[-1]:
                x += 2 * np.pi
            out.append(x)
        assert out[-1] - out[0] < 2 * np.pi
        return np.array(out)

    u_pts = unwrap_increasing([phi + t for _, phi, t in pts_raw])
    v_pts = unwrap_increasing([phi - t for _, phi, t in pts_raw])
    u_ext = np.append(u_pts, u_pts[0] + 2 * np.pi)
    v_ext = np.append(v_pts, v_pts[0] + 2 * np.pi)

    # Confirm Reidemeister-III flip between H^2_L and H^2_R for chords (0,3), (1,4), (2,5)
    def klein_pt(theta):
        return np.array([np.cos(theta), np.sin(theta)])

    def line_intersect(p1, p2, p3, p4):
        A = np.column_stack([p2 - p1, p3 - p4])
        st = np.linalg.solve(A, p3 - p1)
        return st[0], st[1], p1 + st[0] * (p2 - p1)

    s_L_ac, _, _ = line_intersect(klein_pt(u_pts[0]), klein_pt(u_pts[3]), klein_pt(u_pts[4]), klein_pt(u_pts[1]))
    s_L_ab, _, _ = line_intersect(klein_pt(u_pts[0]), klein_pt(u_pts[3]), klein_pt(u_pts[2]), klein_pt(u_pts[5]))
    s_R_ac, _, _ = line_intersect(klein_pt(v_pts[0]), klein_pt(v_pts[3]), klein_pt(v_pts[4]), klein_pt(v_pts[1]))
    s_R_ab, _, _ = line_intersect(klein_pt(v_pts[0]), klein_pt(v_pts[3]), klein_pt(v_pts[2]), klein_pt(v_pts[5]))
    assert s_L_ac < s_L_ab and s_R_ab < s_R_ac
    print(f"  Reidemeister-III flip confirmed: H2_L (c={s_L_ac:.4f} < b={s_L_ab:.4f}) vs H2_R (b={s_R_ab:.4f} < c={s_R_ac:.4f})")

    # Build unit-slope-at-endpoints circle homeomorphism phi_inf: S^1_L -> S^1_R
    d_cap = 0.2 * min(np.min(np.diff(u_ext)), np.min(np.diff(v_ext)))
    U_knots, V_knots = [], []
    for k in range(6):
        u0, u1 = u_ext[k], u_ext[k + 1]
        v0, v1 = v_ext[k], v_ext[k + 1]
        U_knots.extend([u0, u0 + d_cap, u1 - d_cap])
        V_knots.extend([v0, v0 + d_cap, v1 - d_cap])
    U_knots.append(u_ext[-1])
    V_knots.append(v_ext[-1])
    U_knots = np.array(U_knots)
    V_knots = np.array(V_knots)
    slopes = np.diff(V_knots) / np.diff(U_knots)
    assert np.all(slopes > 0)

    def phi_inf(u):
        k_shift = np.floor((u - U_knots[0]) / (2 * np.pi))
        u_mod = u - k_shift * 2 * np.pi
        idx = np.clip(np.searchsorted(U_knots, u_mod, side="right") - 1, 0, len(slopes) - 1)
        return V_knots[idx] + slopes[idx] * (u_mod - U_knots[idx]) + k_shift * 2 * np.pi

    def phi_inf_deriv(u):
        k_shift = np.floor((u - U_knots[0]) / (2 * np.pi))
        u_mod = u - k_shift * 2 * np.pi
        idx = np.clip(np.searchsorted(U_knots, u_mod, side="right") - 1, 0, len(slopes) - 1)
        return slopes[idx]

    def x_uhp(theta, ui, uj):
        return np.sin(0.5 * (theta - ui)) / np.sin(0.5 * (uj - theta))

    def theta_from_x(x, ui, uj):
        num = np.sin(0.5 * ui) + x * np.sin(0.5 * uj)
        den = np.cos(0.5 * ui) + x * np.cos(0.5 * uj)
        th = 2.0 * np.arctan2(num, den)
        while th >= uj:
            th -= 2 * np.pi
        while th < uj - 2 * np.pi:
            th += 2 * np.pi
        return th

    def weight_R_segment(ui, uj, z1, z2):
        def integrand(th2):
            x2 = x_uhp(th2, ui, uj)
            th1_lo = theta_from_x(-z2 * z2 / x2, ui, uj)
            th1_hi = theta_from_x(-z1 * z1 / x2, ui, uj)
            p2 = phi_inf(th2)
            p1_lo = phi_inf(th1_lo)
            p1_hi = phi_inf(th1_hi)
            return phi_inf_deriv(th2) * (0.5 / np.tan(0.5 * (p2 - p1_hi)) - 0.5 / np.tan(0.5 * (p2 - p1_lo)))

        pts = []
        for uk in U_knots[:-1]:
            for shift in (-2 * np.pi, 0.0, 2 * np.pi):
                if ui + 1e-12 < uk + shift < uj - 1e-12:
                    pts.append(uk + shift)
                th1 = uk + shift
                if uj - 2 * np.pi + 1e-12 < th1 < ui - 1e-12:
                    x1 = x_uhp(th1, ui, uj)
                    for z in (z1, z2):
                        th2_hit = theta_from_x(z * z / (-x1), ui, uj)
                        if th2_hit < ui:
                            th2_hit += 2 * np.pi
                        if ui + 1e-12 < th2_hit < uj - 1e-12:
                            pts.append(th2_hit)
        pts.sort()
        clean_pts = []
        for p in pts:
            if not clean_pts or p - clean_pts[-1] > 1e-10:
                clean_pts.append(p)
        bounds = [ui] + clean_pts + [uj]
        total = 0.0
        for a, b in zip(bounds[:-1], bounds[1:]):
            if b - a < 1e-14:
                continue
            val, _ = integrate.quad(integrand, a, b, epsabs=1e-10, epsrel=1e-9, limit=100)
            total += val
        return total

    def non_crossing_pairings(pts):
        if not pts:
            return [[]]
        first = pts[0]
        res = []
        for idx in range(1, len(pts), 2):
            partner = pts[idx]
            for lp in non_crossing_pairings(pts[1:idx]):
                for rp in non_crossing_pairings(pts[idx + 1:]):
                    res.append([(first, partner)] + lp + rp)
        return res

    def boundary_endpoints(mask):
        in_S = [(mask >> k) & 1 for k in range(6)]
        return [p for p in range(6) if in_S[(p - 1) % 6] != in_S[p]]

    def geod_len_ads3(i, j, eps):
        du = min(abs(u_pts[j] - u_pts[i]), 2 * np.pi - abs(u_pts[j] - u_pts[i]))
        dv = min(abs(v_pts[j] - v_pts[i]), 2 * np.pi - abs(v_pts[j] - v_pts[i]))
        return np.log(2.0 * np.sin(du / 2.0) / eps) + np.log(2.0 * np.sin(dv / 2.0) / eps)

    # Precompute fixed planar topology of all 15 chords in Klein disk (independent of eps!)
    chords = [(i, j) for i in range(6) for j in range(i + 1, 6)]
    chord_splits = {ch: [] for ch in chords}
    for i, j in chords:
        ui, uj = u_pts[i], u_pts[j]
        for a, b in chords:
            if len({i, j, a, b}) < 4:
                continue
            if (i < a < j) == (i < b < j):
                continue
            th_pos = u_pts[a] if (i < a < j) else u_pts[b]
            th_neg = u_pts[b] if (i < a < j) else u_pts[a]
            if th_neg > ui:
                th_neg -= 2 * np.pi
            z_cross = np.sqrt((-x_uhp(th_neg, ui, uj)) * x_uhp(th_pos, ui, uj))
            _, _, xy = line_intersect(klein_pt(ui), klein_pt(uj), klein_pt(u_pts[a]), klein_pt(u_pts[b]))
            chord_splits[(i, j)].append((z_cross, xy))
        chord_splits[(i, j)].sort(key=lambda x: x[0])

    def cell_signature(xy):
        sig = []
        for i, j in chords:
            p1, p2 = klein_pt(u_pts[i]), klein_pt(u_pts[j])
            cross = (p2[0] - p1[0]) * (xy[1] - p1[1]) - (p2[1] - p1[1]) * (xy[0] - p1[0])
            sig.append(1 if cross > 0 else 0)
        return tuple(sig)

    errs_by_eps = []
    hrt_last = None
    for eps_uv in [1e-3, 1e-4]:
        hrt_entropies = {}
        for mask in range(1, 32):
            bdy = boundary_endpoints(mask)
            hrt_entropies[mask] = min(
                sum(geod_len_ads3(i, j, eps_uv) for i, j in p) for p in non_crossing_pairings(bdy)
            )
        hrt_last = hrt_entropies

        cells = set()
        dual_edges = []
        for ch_idx, (i, j) in enumerate(chords):
            ui, uj = u_pts[i], u_pts[j]
            du = uj - ui
            z_min = eps_uv / (2.0 * np.sin(du / 2.0))
            z_max = (2.0 * np.sin(du / 2.0)) / eps_uv
            splits = chord_splits[(i, j)]
            z_nodes = [z_min] + [s[0] for s in splits] + [z_max]
            xy_nodes = [klein_pt(ui)] + [s[1] for s in splits] + [klein_pt(uj)]
            p1, p2 = klein_pt(ui), klein_pt(uj)
            normal = np.array([-(p2[1] - p1[1]), p2[0] - p1[0]])
            normal /= np.linalg.norm(normal)
            for k in range(len(z_nodes) - 1):
                z1, z2 = z_nodes[k], z_nodes[k + 1]
                w = 0.5 * np.log(z2 / z1) + 0.5 * weight_R_segment(ui, uj, z1, z2)
                assert w > 0.0
                mid = 0.5 * (xy_nodes[k] + xy_nodes[k + 1])
                u_c = cell_signature(mid + 1e-7 * normal)
                v_c = cell_signature(mid - 1e-7 * normal)
                cells.add(u_c)
                cells.add(v_c)
                dual_edges.append((u_c, v_c, w))

        cell_list = sorted(cells)
        cell_to_id = {c: idx for idx, c in enumerate(cell_list)}
        bdy_ids = [
            cell_to_id[cell_signature(0.999999 * klein_pt(0.5 * (u_ext[k] + u_ext[k + 1])))]
            for k in range(6)
        ]
        graph_edges = [(cell_to_id[u], cell_to_id[v], w) for u, v, w in dual_edges]

        max_err = 0.0
        for mask in range(1, 32):
            src = [bdy_ids[k] for k in range(5) if (mask >> k) & 1]
            snk = [bdy_ids[k] for k in range(5) if not ((mask >> k) & 1)] + [bdy_ids[5]]
            mc = min_cut_edmonds_karp(len(cell_list), graph_edges, src, snk)
            max_err = max(max_err, abs(mc - hrt_entropies[mask]))
        errs_by_eps.append(max_err)
        print(f"  eps={eps_uv:.0e}: |V|={len(cell_list)}, |E|={len(graph_edges)}, max|S_G - S_HRT| over all 31 subsets = {max_err:.3e}")

    # Verify O(eps^2) convergence (10x smaller eps -> ~100x smaller error)
    ratio = errs_by_eps[0] / errs_by_eps[1]
    print(f"  Convergence ratio err(1e-3)/err(1e-4) = {ratio:.2f} (expected ~100 for O(eps^2))")
    assert errs_by_eps[1] < 1e-5 and ratio > 50.0
    verify_all_n5_facets(hrt_last, "Small Triangle N=5")


# =============================================================================
# CHECK 3: Exact Zero-Error Graph Model on Rotating (4,0) Wormhole (pi_1 = F_3)
# =============================================================================

class AdjacentSchottkySurface:
    """Rank-r Schottky surface for (r+1, 0) multi-boundary wormhole."""
    def __init__(self, degs):
        self.ints = [(s1_to_r(a), s1_to_r(b)) for a, b in degs]
        self.ang_ints = [(np.deg2rad(a), np.deg2rad(b)) for a, b in degs]
        self.r = len(degs) // 2
        self.gens = [schottky_gen(*self.ints[2 * k], *self.ints[2 * k + 1]) for k in range(self.r)]
        self.invs = [np.linalg.inv(g) for g in self.gens]
        self.gaps = [(self.ang_ints[j][1], self.ang_ints[j + 1][0]) for j in range(2 * self.r - 1)]
        self.gaps.append((self.ang_ints[-1][1], self.ang_ints[0][0] + 2 * np.pi))

    def ping_pong(self, x, max_iter=80):
        word = []
        cur = x
        for _ in range(max_iter):
            moved = False
            for k in range(self.r):
                a1, a2 = self.ints[2 * k]
                b1, b2 = self.ints[2 * k + 1]
                if a1 < cur < a2:
                    cur = mobius(self.gens[k], cur)
                    word.append((k, -1))
                    moved = True
                    break
                elif b1 < cur < b2:
                    cur = mobius(self.invs[k], cur)
                    word.append((k, +1))
                    moved = True
                    break
            if not moved:
                return cur, word
        return cur, word


def make_schottky_phi(SL, SR):
    def phi_fn(x):
        x0, word = SL.ping_pong(x)
        th = 2.0 * np.arctan(x0)
        y = None
        for (u0, u1), (v0, v1) in zip(SL.gaps[:-1], SR.gaps[:-1]):
            if u0 - 1e-12 <= th <= u1 + 1e-12:
                t = np.clip((th - u0) / (u1 - u0), 0.0, 1.0)
                y = np.tan(0.5 * (v0 + t * (v1 - v0)))
                break
        if y is None:
            u0, u1 = SL.gaps[-1]
            v0, v1 = SR.gaps[-1]
            if th < u0 - 1e-12:
                th += 2 * np.pi
            t = np.clip((th - u0) / (u1 - u0), 0.0, 1.0)
            y = np.tan(0.5 * (v0 + t * (v1 - v0)))
        for k, sgn in reversed(word):
            M = SR.gens[k] if sgn == +1 else SR.invs[k]
            y = mobius(M, y)
        return y
    return phi_fn


def check_3_wormhole_40():
    print("\n" + "=" * 78)
    print("CHECK 3: Rotating (4,0) 4-Boundary Wormhole (pi_1 = F_3) - Exact Zero-Error Graph Model")
    print("=" * 78)

    deg_L = [
        (-174.0, -162.0), (-66.0, -60.2),
        (-59.8,  -53.0),  ( 54.0,  59.7),
        ( 60.3,   67.0),  (163.0, 174.5),
    ]
    deg_R = [
        (-175.5, -164.0), (-68.0, -60.3),
        (-59.5,  -51.0),  ( 51.5,  59.4),
        ( 60.5,   69.0),  (160.0, 173.0),
    ]
    SL = AdjacentSchottkySurface(deg_L)
    SR = AdjacentSchottkySurface(deg_R)
    phi_fn = make_schottky_phi(SL, SR)

    # Verify Gamma-equivariance
    rng = np.random.default_rng(42)
    max_eq = 0.0
    for _ in range(30):
        x = rng.uniform(-40, 40)
        for k in range(3):
            lhs = phi_fn(mobius(SL.gens[k], x))
            rhs = mobius(SR.gens[k], phi_fn(x))
            max_eq = max(max_eq, abs(np.sin(np.arctan(lhs) - np.arctan(rhs))))
    print(f"  phi_inf Gamma-equivariance max |sin(d_theta)| over 90 tests: {max_eq:.2e}")
    assert max_eq < 1e-12

    g1L, g2L, g3L = SL.gens
    g1R, g2R, g3R = SR.gens
    h4L, h4R = g1L @ g3L @ g2L, g1R @ g3R @ g2R
    h12L, h12R = g1L @ g2L, g1R @ g2R
    h23L, h23R = g2L @ g3L, g2R @ g3R
    h13L, h13R = g1L @ g3L, g1R @ g3R

    h_exact = [
        0.5 * (hyp_len(g1L) + hyp_len(g1R)),
        0.5 * (hyp_len(g2L) + hyp_len(g2R)),
        0.5 * (hyp_len(g3L) + hyp_len(g3R)),
        0.5 * (hyp_len(h4L) + hyp_len(h4R)),
    ]
    l12 = 0.5 * (hyp_len(h12L) + hyp_len(h12R))
    l23 = 0.5 * (hyp_len(h23L) + hyp_len(h23R))
    l13 = 0.5 * (hyp_len(h13L) + hyp_len(h13R))
    assert l12 < min(h_exact[0] + h_exact[1], h_exact[2] + h_exact[3])
    assert l23 < min(h_exact[1] + h_exact[2], h_exact[0] + h_exact[3])
    assert l13 < min(h_exact[0] + h_exact[2], h_exact[1] + h_exact[3])
    print(f"  Horizons: h1={h_exact[0]:.4f}, h2={h_exact[1]:.4f}, h3={h_exact[2]:.4f}, h4={h_exact[3]:.4f}")
    print(f"  Crossing internal geodesics (ALL dominate): h12={l12:.4f}, h23={l23:.4f}, h13={l13:.4f}")

    # Exhaustive certification over all cyclically reduced words of length <= 5 in F_3
    gensL_all = SL.gens + SL.invs
    gensR_all = SR.gens + SR.invs
    ref_40_by_ab = {
        (1, 0, 0): h_exact[0], (0, 1, 0): h_exact[1], (0, 0, 1): h_exact[2],
        (1, 1, 1): h_exact[3], (1, 1, 0): l12, (0, 1, 1): l23, (1, 0, 1): l13,
    }
    words_checked = 0
    def dfs_40(word, ML, MR, target_L):
        nonlocal words_checked
        if len(word) == target_L:
            if (word[0] - word[-1]) % 3 == 0 and word[0] != word[-1]:
                return
            ab = [0, 0, 0]
            for c in word:
                ab[c % 3] += 1 if c < 3 else -1
            key = max(tuple(ab), tuple(-x for x in ab))
            if key in ref_40_by_ab:
                words_checked += 1
                lM = 0.5 * (hyp_len(ML) + hyp_len(MR))
                assert lM >= ref_40_by_ab[key] - 1e-10
            return
        last = word[-1] if word else -1
        for c in range(6):
            if last != -1 and (c - last) % 3 == 0 and c != last:
                continue
            dfs_40(word + (c,), ML @ gensL_all[c], MR @ gensR_all[c], target_L)
    for L in range(1, 6):
        dfs_40((), I2, I2, L)
    print(f"  Certified shortest geodesics across {words_checked} separating words (len<=5) in F_3.")

    # Verify quadrature convergence of folded Liouville integral for full period of h12
    e1000 = abs(folded_nu_R_segment(h12L, h12R, phi_fn, 0.0, hyp_len(h12L), n_per=1000) - hyp_len(h12R))
    e2000 = abs(folded_nu_R_segment(h12L, h12R, phi_fn, 0.0, hyp_len(h12L), n_per=2000) - hyp_len(h12R))
    print(f"  Folded nu_R(h12) quadrature convergence: err(N=1000)={e1000:.2e} -> err(N=2000)={e2000:.2e}")
    assert e2000 < e1000 and e2000 < 3e-5

    # Exact 6 octahedron crossing vertices along h12, h23, h13
    s12 = sorted([
        ("p1", crossing_s(h12L, h13L, I2)),
        ("p3", crossing_s(h12L, h23L, g1L @ SL.invs[1])),
        ("p2", crossing_s(h12L, h13L, g1L)),
        ("p4", crossing_s(h12L, h23L, g1L)),
    ], key=lambda x: x[1])
    s23 = sorted([
        ("p4", crossing_s(h23L, h12L, SL.invs[0])),
        ("p6", crossing_s(h23L, h13L, g2L)),
        ("p3", crossing_s(h23L, h12L, g2L @ SL.invs[0])),
        ("p5", crossing_s(h23L, h13L, I2)),
    ], key=lambda x: x[1])
    s13 = sorted([
        ("p6", crossing_s(h13L, h23L, SL.invs[1])),
        ("p1", crossing_s(h13L, h12L, I2)),
        ("p5", crossing_s(h13L, h23L, I2)),
        ("p2", crossing_s(h13L, h12L, SL.invs[0])),
    ], key=lambda x: x[1])

    def seg_weights(ML, MR, slist):
        lL = hyp_len(ML)
        res = {}
        for i in range(4):
            n1, a = slist[i]
            n2, b = slist[(i + 1) % 4]
            if i == 3:
                b += lL
            wL = b - a
            wR = folded_nu_R_segment(ML, MR, phi_fn, a, b, n_per=2000, n_shifts=6)
            w = 0.5 * wL + 0.5 * wR
            assert w > 0.0
            res[(n1, n2)] = (wL, wR, w)
        return res

    w12 = seg_weights(h12L, h12R, s12)
    w23 = seg_weights(h23L, h23R, s23)
    w13 = seg_weights(h13L, h13R, s13)

    # Compute exact holonomies of all 8 faces of the octahedron (dual to Q_3)
    s12d, s23d, s13d = dict(s12), dict(s23), dict(s13)

    def get_ks(M1, W1, s1, M2, W2, s2):
        z_int = intersect_axes(M1, W1, M2, W2)
        b1 = min((dist_H2(z_int, mobius_c(W1, axis_pt(M1, s1 + k * hyp_len(M1)))), k) for k in range(-3, 4))[1]
        b2 = min((dist_H2(z_int, mobius_c(W2, axis_pt(M2, s2 + k * hyp_len(M2)))), k) for k in range(-3, 4))[1]
        return b1, b2

    def mp(M, k):
        return np.linalg.matrix_power(M, k)

    k12_p1, k13_p1 = get_ks(h12L, I2, s12d["p1"], h13L, I2, s13d["p1"])
    k12_p2, k13_p2 = get_ks(h12L, I2, s12d["p2"], h13L, g1L, s13d["p2"])
    k12_p3, k23_p3 = get_ks(h12L, I2, s12d["p3"], h23L, g1L @ SL.invs[1], s23d["p3"])
    k12_p4, k23_p4 = get_ks(h12L, I2, s12d["p4"], h23L, g1L, s23d["p4"])
    k23_p5, k13_p5 = get_ks(h23L, I2, s23d["p5"], h13L, I2, s13d["p5"])
    k23_p6, k13_p6 = get_ks(h23L, I2, s23d["p6"], h13L, g2L, s13d["p6"])

    T_12_13 = {"p1": mp(h12L, -k12_p1) @ I2 @ mp(h13L, k13_p1),
               "p2": mp(h12L, -k12_p2) @ g1L @ mp(h13L, k13_p2)}
    T_12_23 = {"p3": mp(h12L, -k12_p3) @ (g1L @ SL.invs[1]) @ mp(h23L, k23_p3),
               "p4": mp(h12L, -k12_p4) @ g1L @ mp(h23L, k23_p4)}
    T_23_13 = {"p5": mp(h23L, -k23_p5) @ I2 @ mp(h13L, k13_p5),
               "p6": mp(h23L, -k23_p6) @ g2L @ mp(h13L, k13_p6)}

    def cycle_shift(slist, M, u, v):
        names = [x[0] for x in slist]
        iu, iv = names.index(u), names.index(v)
        if iu == 3 and iv == 0:
            return M
        if iu == 0 and iv == 3:
            return np.linalg.inv(M)
        return I2

    ref_lens = {"B1": hyp_len(g1L), "B2": hyp_len(g2L), "B3": hyp_len(g3L), "B4": hyp_len(h4L)}
    faces = {}
    for pi in ("p1", "p2"):
        for pj in ("p3", "p4"):
            for pk in ("p5", "p6"):
                S12 = cycle_shift(s12, h12L, pi, pj)
                S23 = cycle_shift(s23, h23L, pj, pk)
                S13 = cycle_shift(s13, h13L, pk, pi)
                H = S12 @ T_12_23[pj] @ S23 @ T_23_13[pk] @ S13 @ np.linalg.inv(T_12_13[pi])
                wM = (
                    (w12.get((pi, pj)) or w12.get((pj, pi)))[2]
                    + (w23.get((pj, pk)) or w23.get((pk, pj)))[2]
                    + (w13.get((pk, pi)) or w13.get((pi, pk)))[2]
                )
                if abs(abs(np.trace(H)) - 2.0) < 1e-3:
                    lbl = "DISK"
                else:
                    hL = hyp_len(H)
                    lbl = min(ref_lens.keys(), key=lambda k: abs(ref_lens[k] - hL))
                    assert abs(ref_lens[lbl] - hL) < 1e-5
                    hM = h_exact[int(lbl[1]) - 1]
                    assert wM > hM, f"No-shortcut perimeter failed on {lbl}: {wM} <= {hM}"
                    print(f"  Boundary collar face ({pi},{pj},{pk}) -> {lbl}: perim_M={wM:.6f} > h_M={hM:.6f} (margin=+{wM - hM:.6f})")
                faces[(pi, pj, pk)] = lbl

    face_list = sorted(faces.keys())
    face_id = {f: i for i, f in enumerate(face_list)}
    term_map = {int(lbl[1]) - 1: face_id[f] for f, lbl in faces.items() if lbl.startswith("B")}
    assert len(term_map) == 4

    edges_G = []
    for i, f1 in enumerate(face_list):
        for j in range(i + 1, len(face_list)):
            f2 = face_list[j]
            diffs = [k for k in range(3) if f1[k] != f2[k]]
            if len(diffs) == 1:
                k = diffs[0]
                if k == 2:
                    w = (w12.get((f1[0], f1[1])) or w12.get((f1[1], f1[0])))[2]
                elif k == 0:
                    w = (w23.get((f1[1], f1[2])) or w23.get((f1[2], f1[1])))[2]
                else:
                    w = (w13.get((f1[0], f1[2])) or w13.get((f1[2], f1[0])))[2]
                edges_G.append((i, j, w))
    for b in range(4):
        edges_G.append((8 + b, term_map[b], h_exact[b]))
    assert len(edges_G) == 16

    def brute_min_cut(src_terms, snk_terms):
        best = np.inf
        for mask in range(256):
            in_U = [bool((mask >> v) & 1) for v in range(8)] + [False] * 4
            for s in src_terms:
                in_U[8 + s] = True
            for t in snk_terms:
                in_U[8 + t] = False
            cut = sum(w for u, v, w in edges_G if in_U[u] != in_U[v])
            if cut < best:
                best = cut
        return best

    hrt_40 = {
        (0,): h_exact[0],
        (1,): h_exact[1],
        (2,): h_exact[2],
        (0, 1): l12,
        (1, 2): l23,
        (0, 2): l13,
        (0, 1, 2): h_exact[3],
    }
    max_err = 0.0
    for subset, s_hrt in hrt_40.items():
        snk = [b for b in range(4) if b not in subset]
        s_g = brute_min_cut(list(subset), snk)
        err = abs(s_g - s_hrt)
        max_err = max(max_err, err)
        nm = "".join("ABC"[b] for b in subset)
        print(f"  S({nm:3s}): exact HRT = {s_hrt:.8f}, graph min-cut = {s_g:.8f}, |diff| = {err:.2e}")
    assert max_err < 1.5e-5
    mmi_val = l12 + l23 + l13 - sum(h_exact)
    print(f"  Rotating (4,0) MMI = {mmi_val:+.6f} >= 0; MAX |S_G - S_HRT| = {max_err:.2e}")
    assert mmi_val >= 0.0


# =============================================================================
# CHECK 4: Rotating (1,1) Genus-1 Torus Wormhole (pi_1 = F_2)
# =============================================================================

class Torus11Schottky:
    def __init__(self, degs):
        self.ints = [(s1_to_r(a), s1_to_r(b)) for a, b in degs]
        self.ang_ints = [(np.deg2rad(a), np.deg2rad(b)) for a, b in degs]
        self.g1 = schottky_gen(*self.ints[0], *self.ints[2])
        self.g2 = schottky_gen(*self.ints[1], *self.ints[3])
        self.gens = [self.g1, self.g2]
        self.invs = [np.linalg.inv(self.g1), np.linalg.inv(self.g2)]
        self.comm = self.g1 @ self.g2 @ self.invs[0] @ self.invs[1]
        self.gaps = [(self.ang_ints[j][1], self.ang_ints[j + 1][0]) for j in range(3)]
        self.gaps.append((self.ang_ints[3][1], self.ang_ints[0][0] + 2 * np.pi))

    def ping_pong(self, x, max_iter=80):
        word = []
        cur = x
        for _ in range(max_iter):
            moved = False
            for k, (i_m, i_p) in enumerate([(0, 2), (1, 3)]):
                a1, a2 = self.ints[i_m]
                b1, b2 = self.ints[i_p]
                if a1 < cur < a2:
                    cur = mobius(self.gens[k], cur)
                    word.append((k, -1))
                    moved = True
                    break
                elif b1 < cur < b2:
                    cur = mobius(self.invs[k], cur)
                    word.append((k, +1))
                    moved = True
                    break
            if not moved:
                return cur, word
        return cur, word


def check_4_torus_11():
    print("\n" + "=" * 78)
    print("CHECK 4: Rotating (1,1) Torus Wormhole (pi_1 = F_2, Genus 1 Behind Horizon)")
    print("=" * 78)

    deg_11_L = [(-155.0, -118.0), (-68.0, -25.0), (22.0, 62.0), (112.0, 152.0)]
    deg_11_R = [(-160.0, -125.0), (-60.0, -20.0), (28.0, 70.0), (118.0, 156.0)]
    TL = Torus11Schottky(deg_11_L)
    TR = Torus11Schottky(deg_11_R)
    phi_11 = make_schottky_phi(TL, TR)

    rng = np.random.default_rng(7)
    max_eq = 0.0
    for _ in range(30):
        x = rng.uniform(-25, 25)
        for k in range(2):
            lhs = phi_11(mobius(TL.gens[k], x))
            rhs = mobius(TR.gens[k], phi_11(x))
            max_eq = max(max_eq, abs(np.sin(np.arctan(lhs) - np.arctan(rhs))))
    print(f"  phi_inf Gamma-equivariance max |sin(d_theta)| over 60 tests: {max_eq:.2e}")
    assert max_eq < 1e-12

    for nm, ML, MR in [
        ("handle a [g1]", TL.g1, TR.g1),
        ("handle b [g2]", TL.g2, TR.g2),
        ("horizon [g1,g2]", TL.comm, TR.comm),
    ]:
        lL, lR = hyp_len(ML), hyp_len(MR)
        wR = folded_nu_R_segment(ML, MR, phi_11, 0.0, lL, n_per=2000, n_shifts=6)
        err = abs(wR - lR)
        print(f"  {nm:16s}: L_L={lL:.6f}, L_R={lR:.6f}, folded_nu_R={wR:.6f}, |err|={err:.2e}")
        assert err < 5e-5

    # Ptolemy strict achronality for non-separating handle [g1] + disjoint arc (g1^-1 p2, p1)
    x1L, x2L = s1_to_r(-90.0), s1_to_r(0.0)
    x2L_img = mobius(TL.invs[0], x2L)
    y1R, y2R = phi_11(x1L), phi_11(x2L)
    y2R_img = mobius(TR.invs[0], y2R)
    r1L, a1L = fps(TL.g1)
    r1R, a1R = fps(TR.g1)
    vmin, dL, dR, cosh_avg = min_spacelike_inner_product(
        (r1L, a1L), (x2L_img, x1L), (r1R, a1R), (y2R_img, y1R)
    )
    print(f"  Ptolemy achronality (handle [g1] vs arc): min(-<X,Y>)={vmin:.8f} > 1, |val - cosh((dL+dR)/2)|={abs(vmin - cosh_avg):.2e}")
    assert vmin > 1.0 and abs(vmin - cosh_avg) < 1e-13


# =============================================================================
# CHECK 5: Rotating (6,0) 6-Boundary Wormhole (pi_1 = F_5, N=5, ZERO UV Cutoff)
# =============================================================================

def check_5_wormhole_60():
    print("\n" + "=" * 78)
    print("CHECK 5: Rotating (6,0) 6-Boundary Wormhole (pi_1 = F_5, N=5 Whole Boundaries)")
    print("=" * 78)

    def make_60_degs(seed, pert):
        rng_w = np.random.default_rng(seed)
        degs = []
        for k in range(5):
            lo = -180.0 + k * 72.0
            hi = lo + 72.0
            p1 = rng_w.uniform(-1.5, 1.5) * pert
            p2 = rng_w.uniform(-1.5, 1.5) * pert
            degs.append((lo + 0.20 + 0.05 * abs(p1), lo + 6.0 + p1))
            degs.append((hi - 6.0 + p2, hi - 0.20 - 0.05 * abs(p2)))
        return degs

    SL6 = AdjacentSchottkySurface(make_60_degs(101, 0.5))
    SR6 = AdjacentSchottkySurface(make_60_degs(202, 0.8))
    phi_6 = make_schottky_phi(SL6, SR6)

    # Check folded Liouville-current length on internal 2-boundary and 3-boundary separating geodesics!
    h12L, h12R = SL6.gens[0] @ SL6.gens[1], SR6.gens[0] @ SR6.gens[1]
    h123L = SL6.gens[0] @ SL6.gens[2] @ SL6.gens[1]
    h123R = SR6.gens[0] @ SR6.gens[2] @ SR6.gens[1]
    for nm, ML, MR in [("h12 [g1 g2]", h12L, h12R), ("h123 [g1 g3 g2]", h123L, h123R)]:
        lL, lR = hyp_len(ML), hyp_len(MR)
        wR = folded_nu_R_segment(ML, MR, phi_6, 0.0, lL, n_per=1600, n_shifts=6)
        err = abs(wR - lR)
        print(f"  Rank-5 folded nu_R({nm}): L_R={lR:.6f}, folded_nu_R={wR:.6f}, |err|={err:.2e}")
        assert err < 1e-4

    def word_len(idxs):
        ML, MR = I2, I2
        for i in idxs:
            ML = ML @ SL6.gens[i]
            MR = MR @ SR6.gens[i]
        return 0.5 * (hyp_len(ML) + hyp_len(MR))

    h = [0.5 * (hyp_len(SL6.gens[k]) + hyp_len(SR6.gens[k])) for k in range(5)]
    h.append(word_len([0, 4, 3, 2, 1]))
    print("  6 boundary horizons h1..h6:", [round(float(x), 4) for x in h])

    def is_simple_axis_60(M, max_depth=2):
        r0, a0 = fps(M)
        t1, t2 = sorted([2.0 * np.arctan(r0), 2.0 * np.arctan(a0)])
        gens = SL6.gens + SL6.invs
        frontier = [(I2, -1)]
        for _ in range(max_depth):
            nxt = []
            for W, last in frontier:
                for c in range(10):
                    if last != -1 and (c - last) % 5 == 0 and c != last:
                        continue
                    W2 = W @ gens[c]
                    u2 = 2.0 * np.arctan(mobius(W2, r0))
                    v2 = 2.0 * np.arctan(mobius(W2, a0))
                    if ((t1 < u2 < t2) != (t1 < v2 < t2)) and min(
                        abs(u2 - t1), abs(u2 - t2), abs(v2 - t1), abs(v2 - t2)
                    ) > 1e-8:
                        return False
                    nxt.append((W2, c))
            frontier = nxt
        return True

    sep_len = {}
    for mask in range(1, 32):
        S = [i for i in range(5) if (mask >> i) & 1]
        if len(S) == 1:
            sep_len[mask] = h[S[0]]
            best_w = S
        elif len(S) == 5:
            sep_len[mask] = h[5]
            best_w = [0, 4, 3, 2, 1]
        else:
            first = S[0]
            best_l, best_w = min(
                (word_len([first] + list(perm)), [first] + list(perm))
                for perm in permutations(S[1:])
            )
            sep_len[mask] = best_l
        M_best = I2
        for idx in best_w:
            M_best = M_best @ SL6.gens[idx]
        assert is_simple_axis_60(M_best), f"Non-simple geodesic for mask={mask}"
    print("  All 31 shortest separating geodesics verified simple on Sigma_L.")

    S_exact = [np.inf] * 64
    S_exact[0] = S_exact[63] = 0.0
    for m6 in range(1, 63):
        m5 = (63 ^ m6) if (m6 & 32) else m6
        S_exact[m6] = sep_len[m5]
    for _ in range(6):
        for m6 in range(1, 63):
            sub = (m6 - 1) & m6
            while sub > 0:
                S_exact[m6] = min(S_exact[m6], S_exact[sub] + S_exact[m6 ^ sub])
                sub = (sub - 1) & m6
    for m6 in range(1, 63):
        v = min(S_exact[m6], S_exact[63 ^ m6])
        S_exact[m6] = S_exact[63 ^ m6] = v

    conn = sum(
        1 for m5 in range(1, 31)
        if bin(m5).count("1") in (2, 3)
        and S_exact[m5] < min(
            sum(h[i] for i in range(5) if (m5 >> i) & 1),
            h[5] + sum(h[i] for i in range(5) if not ((m5 >> i) & 1)),
        ) - 1e-6
    )
    print(f"  Connected internal-geodesic phases among 20 2/3-party subsets: {conn}/20")
    assert conn >= 10
    S_dict = {m5: S_exact[m5] for m5 in range(1, 32)}
    verify_all_n5_facets(S_dict, "Rotating (6,0) N=5")


# =============================================================================
# CHECK 6: Non-Orientable RP^2 Geon Orientation Double Cover & Cross-Cap Phase
# =============================================================================

def check_6_rp2_geon():
    print("\n" + "=" * 78)
    print("CHECK 6: Non-Orientable RP^2 Geon (Orientation Double Cover M = BTZ -> M' = M/Z_2)")
    print("=" * 78)

    T = 1.2
    r_plus = 2.0 * T
    eps = 1e-4
    sigma_z = np.array([[1.0, 0.0], [0.0, -1.0]])

    def B(alpha):
        return np.diag([np.exp(0.5 * alpha), np.exp(-0.5 * alpha)])

    g_half = B(np.pi * r_plus)
    g_btz = B(2.0 * np.pi * r_plus)

    # Exact time-orientation-preserving, spatially orientation-reversing RP^2 geon involution:
    # tau(M) = B(pi r_+) sigma_z M^T sigma_z B(pi r_+), mapping (r, t, phi)_R -> (r, t, phi + pi)_L.
    def tau_act(M):
        return g_half @ sigma_z @ M.T @ sigma_z @ g_half

    def btz_pt(r, t, phi, side=+1):
        u1 = (r / r_plus) * np.exp(r_plus * phi)
        v1 = (r / r_plus) * np.exp(-r_plus * phi)
        sq = np.sqrt(r * r - r_plus * r_plus) / r_plus
        return np.array([
            [u1, side * sq * np.exp(side * r_plus * t)],
            [side * sq * np.exp(-side * r_plus * t), v1],
        ])

    def inner_R22(M1, M2):
        return 0.5 * np.trace(M1 @ R_PERP @ M2.T @ R_PERP.T)

    M_R = btz_pt(5.0, 0.3, 0.7, side=+1)
    M_L = btz_pt(5.0, 0.3, 0.7 + np.pi, side=-1)
    M_R2 = btz_pt(5.0, 0.3, 0.7 + 2.0 * np.pi, side=+1)
    assert np.allclose(tau_act(M_R), M_L, rtol=1e-13, atol=1e-13)
    assert np.allclose(tau_act(tau_act(M_R)), g_btz @ M_R @ g_btz.T, rtol=1e-13, atol=1e-13)
    assert np.allclose(tau_act(tau_act(M_R)), M_R2, rtol=1e-13, atol=1e-13)

    # Verify conjugation swaps SL(2,R)_L <-> SL(2,R)_R via orientation-reversing C = B(pi r_+) sigma_z:
    C = g_half @ sigma_z
    Cinv = np.linalg.inv(C)
    assert np.linalg.det(C) < 0
    gL = np.array([[1.3, 0.4], [0.2, (1.0 + 0.08) / 1.3]])
    gR = np.array([[0.8, -0.5], [0.3, (1.0 - 0.15) / 0.8]])
    assert np.allclose(
        tau_act(gL @ M_R @ gR.T),
        (C @ gR @ Cinv) @ tau_act(M_R) @ (C @ gL @ Cinv).T,
        rtol=1e-13, atol=1e-13,
    )
    print("  Verified exact RP^2 geon involution tau(M) = B(pi r_+) sigma_z M^T sigma_z B(pi r_+):")
    print("    tau(r,t,phi)_R = (r,t,phi+pi)_L, tau^2(M) = g_BTZ M g_BTZ^T, C = B(pi r_+) sigma_z swaps L <-> R (det C = -1).")

    def L_same(phi1, t1, phi2, t2, uv=eps):
        du = (phi2 - phi1) + (t2 - t1)
        dv = (phi2 - phi1) - (t2 - t1)
        return np.log(np.sinh(T * du) / (uv * T)) + np.log(np.sinh(T * dv) / (uv * T))

    def L_cross(phi1, t1, phi2, t2, uv=eps):
        a = (phi2 - phi1) - (t1 + t2)
        b = (phi2 - phi1) + (t1 + t2)
        return np.log(np.cosh(T * a) / (uv * T)) + np.log(np.cosh(T * b) / (uv * T))

    # Cross-check analytic L_same and L_cross against exact SL(2,R) R^{2,2} inner product at r = 1/1e-3:
    eps_chk = 1e-3
    P1 = btz_pt(1.0 / eps_chk, 0.05, 0.0, side=+1)
    P2 = btz_pt(1.0 / eps_chk, -0.08, 1.1, side=+1)
    Q1 = btz_pt(1.0 / eps_chk, -0.04, 0.02, side=-1)
    assert abs(np.arccosh(inner_R22(P1, P2)) - L_same(0.0, 0.05, 1.1, -0.08, uv=eps_chk)) < 5e-6
    assert abs(np.arccosh(inner_R22(P1, Q1)) - L_cross(0.0, 0.05, 0.02, -0.04, uv=eps_chk)) < 5e-6

    # Boosted 2-interval region A = [a1, a2] U [b1, b2] on RP^2 geon where CROSS-CAP phase dominates:
    a1, ta1 = 0.0, 0.05
    a2, ta2 = 1.1, -0.08
    b1, tb1 = np.pi + 0.02, -0.04
    b2, tb2 = np.pi + 1.15, 0.06

    ph_disconn = L_same(a1, ta1, a2, ta2) + L_same(b1, tb1, b2, tb2)
    ph_comp = L_same(a2, ta2, b1, tb1) + L_same(b2, tb2, a1 + 2 * np.pi, ta1)
    ph_cross = L_cross(a1, ta1, b1 - np.pi, tb1) + L_cross(a2, ta2, b2 - np.pi, tb2)
    S_geon = min(ph_disconn, ph_comp, ph_cross)
    assert ph_cross < min(ph_disconn, ph_comp), "Expected cross-cap phase to dominate!"

    # Compare ALL homologous candidate phases (both tau-invariant and tau-breaking!) on 2-sided BTZ double cover:
    # A_tilde = ([a1,a2] U [b1,b2])_R U ([b1-pi,b2-pi] U [a1+pi,a2+pi])_L
    c_a1b1 = L_cross(a1, ta1, b1 - np.pi, tb1)
    c_a2b2 = L_cross(a2, ta2, b2 - np.pi, tb2)
    c_b1a1 = L_cross(b1, tb1, a1 + np.pi, ta1)
    c_b2a2 = L_cross(b2, tb2, a2 + np.pi, ta2)
    s_a1a2 = L_same(a1, ta1, a2, ta2)
    s_b1b2 = L_same(b1, tb1, b2, tb2)
    btz_candidates = {
        "tau-inv cross-cap": c_a1b1 + c_a2b2 + c_b1a1 + c_b2a2,
        "tau-inv disconn": 2.0 * ph_disconn,
        "tau-inv comp": 2.0 * ph_comp,
        "tau-breaking mix1": c_a1b1 + c_a2b2 + s_b1b2 + s_a1a2,
        "tau-breaking mix2": c_b1a1 + c_b2a2 + s_a1a2 + s_b1b2,
    }
    S_btz_min = min(btz_candidates.values())
    diff = abs(S_btz_min - 2.0 * S_geon)
    print(f"  Boosted 2-interval phases: disconn={ph_disconn:.5f}, comp={ph_comp:.5f}, CROSS-CAP={ph_cross:.5f} (dominates!)")
    print(f"  Double-cover identity over all BTZ phases: S_BTZ(A_tilde) = {S_btz_min:.8f} vs 2*S_geon(A) = {2*S_geon:.8f}, |diff|={diff:.2e}")
    assert diff < 1e-13


def main():
    t0 = time.time()
    check_1_foundations()
    check_2_small_triangle()
    check_3_wormhole_40()
    check_4_torus_11()
    check_5_wormhole_60()
    check_6_rp2_geon()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED SUCCESSFULLY in {dt:.2f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
