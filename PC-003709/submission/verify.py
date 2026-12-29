#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-003709 (PC-3709, revision of #11743):
  Positive worldline and gauge-flux weights for four-dimensional lattice QCD.

Uses ONLY Python standard library, numpy, and scipy (zero network calls).
Verifies all four theorems:
  - Theorem 1: Pure-SU(3) & U(3) topological sign obstruction (disproof of
    arXiv:1911.08389 Sec. VI in d=4), d=2 orientable positivity, universal
    SU(N) Mobius-cap identity, explicit 19-plaquette periodic 2^4 (-3^{-21})
    and 25-plaquette open 3x3x2x2 (-3^{-23}) negative Wilson-plaquette
    certificates, and abstract 3-link identity (-1/9, both exact Fraction and MC).
  - Theorem 2: Worst-case #P-hardness of exact evaluation of contracted 4D
    pure-SU(3) plaquette weights G_{n_p, nbar_p} (Challenge #6215): exact
    fundamental-rep Weingarten W_22 verification (Fraction arithmetic, no
    character theory assumed) of punctured cubes, cylinder/pants bridges, and
    K_2 = 16785411/16777216; exact 4D coordinate embedding compile_graph_to_4d
    with full topological checks on K2, P3, K3, C4, K4, K5, K3,3; exact
    single-call base-(8^C, 3^r) decoding of all bivariate subgraph counts
    N_{k,q}(G) (including #IS and #k-CLIQUE).
  - Theorem 3: O(beta^2) gauge-tensor positivity (sharp in the sigma_f = +1
    sector), beta=0 mu=0 baryon-loop sign obstruction, and O(beta^3) negative
    color-tensor contraction despite sigma_f = +1 in 4D staggered QCD:
      * Exact 5 single-monomial positive 1-link SU(3) operators O_{d,b};
      * All-orders Type I Schur positivity (138 closed configs, plus k=1,2
        external baryon pairs with 0 mixed-sign Schur expansions);
      * Type II-planar / II-L / III closed-bubble positivity across all 4
        plaquette orientations (s1, s2) in {+1,-1}^2 (0 negative terms),
        external-baryon zero gauge-tensor sign-conflict checks for k=1,2,3
        pairs, raw 18x18 Dirac-det MC cross-check, and chiral-condensate
        estimator check;
      * Explicit beta=0, mu=0 baryon-loop sign obstruction on the 6-link
        spatial cube-corner cycle C_6: sigma_f(C_6) = -1, raw 21x21 Dirac-det
        weight w_{baryon,C6} = -(2m)^3 < 0 (and -1 on C_6 at m=0), confirming
        the O(beta^2) contraction removes only gauge-tensor signs and is NOT a
        globally nonnegative representation, plus baryon-bag resummation check
        det D(C_6; M, 0) = (2M)^6 + 6(2M)^4 + 9(2M)^2 >= 0;
      * Raw 21x21 Dirac-det + exact Weyl & 9-link SU(3)^9 Haar verification of
        the O(beta^3) 3-cube-corner even-flux dimer+diquark certificate, which
        has sigma_f = +1 (consistent with arXiv:1911.08389 Sec. IV.C) yet a
        strictly negative contracted color-tensor weight G_corner = -2/9
        (sum_rho prod_x T_x^rho = -128/9 in Eq. (27) normalization).
  - Theorem 4: Exact finite-mu_B baryon-bag positivity boundary at beta=0
    (with baryon mass M = 4 m^3 = (2m)^3/2 as in arXiv:1802.09417): exact
    closed-form eigenvalue product formula for arbitrary spatial-cylinder bags
    S x Z_{N_t} (N_t even, M>=0, mu_B in R) and exact negative bag family
    B_{N_t+2} (det = 2 - 2 cosh(N_t mu_B) at M=0, and exact mass polynomial
    for B_6 at N_t=4).
"""

import itertools
import math
import time
from collections import defaultdict
from fractions import Fraction

import numpy as np
from scipy.stats import unitary_group


def rand_suN(N, size, rng):
    """Draw Haar-random SU(N) matrices via unitary_group + unit-det projection."""
    U = unitary_group.rvs(N, size=size, random_state=rng)
    if size == 1:
        U = U[None, :, :]
    det = np.linalg.det(U)
    # Uniformly choose one of the N-th roots of det to preserve SU(N) Haar invariance
    k = rng.integers(0, N, size=len(det))
    ang = (np.angle(det) + 2.0 * np.pi * k) / N
    phase = np.exp(-1j * ang)
    return U * phase[:, None, None]


def su3_weyl_grid(n_pts=16):
    """Exact quadrature grid for SU(3) class functions of degree < n_pts."""
    t = 2.0 * np.pi * np.arange(n_pts) / n_pts
    t1, t2 = np.meshgrid(t, t, indexing="ij")
    z1 = np.exp(1j * t1)
    z2 = np.exp(1j * t2)
    z3 = np.exp(-1j * (t1 + t2))
    delta = (z1 - z2) * (z2 - z3) * (z3 - z1)
    w = (np.abs(delta) ** 2) / (6.0 * n_pts * n_pts)
    return z1, z2, z3, w


# =============================================================================
# THEOREM 1: Pure-SU(3) & U(3) Topological Sign Obstruction
# =============================================================================
PERIODIC_24_19 = [
    ((0, 0, 0, 0), (1, 2), -1),
    ((0, 0, 0, 0), (2, 3), -1),
    ((0, 0, 0, 1), (0, 3), +1),
    ((0, 0, 0, 1), (1, 2), -1),
    ((0, 0, 0, 1), (1, 3), -1),
    ((0, 0, 1, 0), (0, 2), -1),
    ((0, 0, 1, 0), (2, 3), -1),
    ((0, 0, 1, 1), (0, 1), +1),
    ((0, 0, 1, 1), (0, 3), -1),
    ((0, 0, 1, 1), (1, 2), +1),
    ((0, 0, 1, 1), (1, 3), +1),
    ((0, 1, 0, 1), (0, 1), +1),
    ((0, 1, 0, 1), (1, 2), +1),
    ((0, 1, 0, 1), (2, 3), -1),
    ((0, 1, 1, 1), (0, 2), +1),
    ((1, 0, 1, 1), (0, 1), +1),
    ((1, 0, 1, 1), (2, 3), -1),
    ((1, 1, 1, 1), (0, 1), +1),
    ((1, 1, 1, 1), (1, 2), +1),
]

OPEN_3322_25 = [
    ((0, 0, 0, 0), (0, 1), -1),
    ((0, 0, 0, 0), (0, 3), +1),
    ((0, 0, 0, 0), (1, 3), -1),
    ((0, 0, 0, 1), (0, 1), +1),
    ((0, 1, 0, 0), (0, 1), -1),
    ((0, 1, 0, 0), (1, 3), -1),
    ((0, 1, 0, 1), (0, 2), +1),
    ((0, 1, 0, 1), (1, 2), -1),
    ((0, 1, 1, 1), (0, 1), +1),
    ((0, 2, 0, 0), (0, 3), -1),
    ((0, 2, 0, 1), (0, 2), -1),
    ((1, 0, 0, 0), (1, 2), -1),
    ((1, 0, 0, 0), (1, 3), -1),
    ((1, 0, 0, 0), (2, 3), -1),
    ((1, 0, 0, 1), (0, 1), -1),
    ((1, 0, 0, 1), (0, 2), +1),
    ((1, 0, 1, 0), (1, 3), -1),
    ((1, 0, 1, 1), (0, 1), +1),
    ((1, 1, 0, 0), (1, 3), +1),
    ((1, 1, 0, 0), (2, 3), +1),
    ((1, 1, 0, 1), (0, 1), -1),
    ((1, 1, 1, 1), (0, 1), +1),
    ((1, 2, 0, 1), (0, 2), -1),
    ((2, 0, 0, 1), (1, 2), +1),
    ((2, 1, 0, 1), (1, 2), +1),
]


def exact_reduce_11_plaquettes(shape, periodic, plaq_list):
    """
    Exact sequential SU(3) (1,1)-link integration:
      int dU Tr(U A) Tr(U^dag B) = (1/3) Tr(A B),
      int dU Tr(U A U^dag B)     = (1/3) Tr(A) Tr(B),
    plus exact unitarity U U^dag = I and Tr(I) = 3.
    Verifies Z_3-flux conservation on every link before reducing.
    """
    def shift(pt, ax):
        q = list(pt)
        if periodic:
            q[ax] = (q[ax] + 1) % shape[ax]
        else:
            q[ax] += 1
            assert q[ax] < shape[ax], f"Out-of-bounds shift on open box: {pt}, ax={ax}"
        return tuple(q)

    traces = []
    link_flux = defaultdict(int)
    for x, (mu, nu), ori in plaq_list:
        assert ori in (+1, -1)
        e0 = (x, mu)
        e1 = (shift(x, mu), nu)
        e2 = (shift(x, nu), mu)
        e3 = (x, nu)
        tr = [(e0, +1), (e1, +1), (e2, -1), (e3, -1)]
        if ori == -1:
            tr = [(e, -s) for (e, s) in reversed(tr)]
        for e, s in tr:
            link_flux[e] += s
        traces.append(tr)

    for e, fl in link_flux.items():
        assert fl % 3 == 0, f"Z_3 violation on link {e}: net flux {fl}"

    factor = Fraction(1, 1)
    while True:
        changed = False
        new_traces = []
        for tr in traces:
            while len(tr) >= 2:
                cancelled = False
                for i in range(len(tr)):
                    j = (i + 1) % len(tr)
                    if tr[i][0] == tr[j][0] and tr[i][1] + tr[j][1] == 0:
                        tr = tr[:i] + tr[j + 1:] if i < j else tr[1:-1]
                        cancelled = True
                        changed = True
                        break
                if not cancelled:
                    break
            if len(tr) == 0:
                factor *= 3
                changed = True
            else:
                new_traces.append(tr)
        traces = new_traces

        occ = defaultdict(list)
        for ti, tr in enumerate(traces):
            for pos, (e, s) in enumerate(tr):
                occ[e].append((ti, pos, s))

        target = None
        for e, lst in occ.items():
            if len(lst) == 2 and lst[0][2] + lst[1][2] == 0:
                target = (e, lst)
                break
        if target is None:
            if not changed:
                break
            continue

        e, lst = target
        (t1, p1, s1), (t2, p2, s2) = lst
        if s1 == -1:
            (t1, p1, s1), (t2, p2, s2) = (t2, p2, s2), (t1, p1, s1)
        factor *= Fraction(1, 3)
        if t1 != t2:
            A = traces[t1][p1 + 1:] + traces[t1][:p1]
            B = traces[t2][p2 + 1:] + traces[t2][:p2]
            hi, lo = max(t1, t2), min(t1, t2)
            traces.pop(hi)
            traces.pop(lo)
            traces.append(A + B)
        else:
            tr = traces.pop(t1)
            rot = tr[p1:] + tr[:p1]
            p2_new = (p2 - p1) % len(tr)
            traces.append(rot[1:p2_new])
            traces.append(rot[p2_new + 1:])

    assert len(traces) == 2, f"Expected 2 remaining traces, got {len(traces)}"
    short, long_ = (traces[0], traces[1]) if len(traces[0]) < len(traces[1]) else (traces[1], traces[0])
    assert len(long_) == 2 * len(short) and len(short) > 0
    assert len({e for (e, _) in short}) == len(short), "Word W repeats a link!"
    doubled = short + short
    assert any(long_ == doubled[r:] + doubled[:r] for r in range(len(long_))), "Long trace is not W^2!"
    return -factor, len(short)


def verify_theorem_1(rng):
    print("=" * 72)
    print("THEOREM 1: Pure-SU(3) & U(3) Topological Sign Obstruction")
    print("=" * 72)

    # 1a. Exact Weyl quadrature for SU(3) Mobius-cap identity int Tr(W) Tr(W^2) = -1
    z1, z2, z3, w = su3_weyl_grid(16)
    tr1 = z1 + z2 + z3
    tr2 = z1**2 + z2**2 + z3**2
    val_su3 = np.sum(w * tr1 * tr2)
    assert abs(val_su3 - (-1.0)) < 1e-14, f"SU(3) Mobius cap failed: {val_su3}"
    print(f"  [PASS] Exact SU(3) Weyl integral int Tr(W)Tr(W^2) = {val_su3.real:+.15f} (exact -1)")

    # 1b. Exact 3D Weyl quadrature for U(3): int_{U(3)} (Tr W^2)^2 (Tr W^dag)^4 = -1
    Nu = 12
    tu = 2.0 * np.pi * np.arange(Nu) / Nu
    a1, a2, a3 = np.meshgrid(tu, tu, tu, indexing="ij")
    u1, u2, u3 = np.exp(1j * a1), np.exp(1j * a2), np.exp(1j * a3)
    du = (u1 - u2) * (u2 - u3) * (u3 - u1)
    wu = (np.abs(du) ** 2) / (6.0 * Nu**3)
    val_u3 = np.sum(wu * ((u1**2 + u2**2 + u3**2) ** 2) * (np.conj(u1 + u2 + u3) ** 4))
    assert abs(val_u3 - (-1.0)) < 1e-13, f"U(3) negative identity failed: {val_u3}"
    print(f"  [PASS] Exact U(3) Weyl integral int (Tr W^2)^2 (Tr W^dag)^4 = {val_u3.real:+.15f} (exact -1)")

    # 1c. Haar MC cross-check of universal SU(N) identity int (Tr W)^{N-2} Tr(W^2) = -1 for N=2,3,4,5
    for N in (2, 3, 4, 5):
        n_mc = 40000
        W = rand_suN(N, n_mc, rng)
        trW = np.trace(W, axis1=-2, axis2=-1)
        trW2 = np.trace(W @ W, axis1=-2, axis2=-1)
        vals = (trW ** (N - 2)) * trW2
        mean = vals.real.mean()
        err = vals.real.std() / np.sqrt(n_mc)
        assert abs(mean - (-1.0)) < 5.0 * err + 0.02, f"SU({N}) MC failed: {mean} +/- {err}"
        print(f"  [PASS] SU({N}) Haar MC int (Tr W)^{N-2} Tr(W^2) = {mean:+.5f} +/- {err:.5f} (exact -1)")

    # 1d. Abstract 3-link SU(3) identity: int dA dB dC Tr(AB) Tr(BC) Tr(CA) Tr(ABC) = -1/9
    #     Exact Fraction verification via int dU U_{i1 j1} U_{i2 j2} U_{i3 j3} = (1/6) eps_{i1 i2 i3} eps_{j1 j2 j3}
    def eps3(i, j, k):
        if i == j or j == k or i == k:
            return 0
        return 1 if (i, j, k) in ((0, 1, 2), (1, 2, 0), (2, 0, 1)) else -1

    perms3 = [((i, j, k), eps3(i, j, k)) for i, j, k in itertools.permutations(range(3))]
    tot3 = 0
    for (a1, a2, a3), ea in perms3:
        for (j1, j2, j3), ej in perms3:
            for p, q, k3 in itertools.product(range(3), repeat=3):
                e1 = eps3(j2, j3, p)
                if e1 == 0: continue
                e2 = eps3(a2, k3, q)
                if e2 == 0: continue
                e3 = eps3(j1, k3, q)
                if e3 == 0: continue
                e4 = eps3(a1, a3, p)
                if e4 == 0: continue
                tot3 += ea * ej * e1 * e2 * e3 * e4
    val3_exact = Fraction(tot3, 6**3)
    assert val3_exact == Fraction(-1, 9)

    n_mc = 80000
    A = rand_suN(3, n_mc, rng)
    B = rand_suN(3, n_mc, rng)
    C = rand_suN(3, n_mc, rng)
    v3 = (
        np.trace(A @ B, axis1=-2, axis2=-1)
        * np.trace(B @ C, axis1=-2, axis2=-1)
        * np.trace(C @ A, axis1=-2, axis2=-1)
        * np.trace(A @ B @ C, axis1=-2, axis2=-1)
    )
    m3, e3 = v3.real.mean(), v3.real.std() / np.sqrt(n_mc)
    assert abs(m3 - (-1.0 / 9.0)) < 4.5 * e3, f"3-link identity failed: {m3} +/- {e3}"
    print(f"  [PASS] Abstract 3-link SU(3): exact Fraction = {val3_exact} (-24/216), MC = {m3:+.6f} +/- {e3:.6f}")

    # 1e. Exact reduction of BOTH explicit 4D Wilson-plaquette negative certificates
    val_per, wlen_per = exact_reduce_11_plaquettes((2, 2, 2, 2), True, PERIODIC_24_19)
    assert val_per == Fraction(-1, 3**21), f"Periodic 2^4 mismatch: {val_per}"
    print(f"  [PASS] Periodic 2^4 (19 plaquettes): exact G = {val_per} = -3^-21 (|W|={wlen_per})")

    val_open, wlen_open = exact_reduce_11_plaquettes((3, 3, 2, 2), False, OPEN_3322_25)
    assert val_open == Fraction(-1, 3**23), f"Open 3x3x2x2 mismatch: {val_open}"
    print(f"  [PASS] Open 3x3x2x2 (25 plaquettes): exact G = {val_open} = -3^-23 (|W|={wlen_open})")

    # 1f. Verify d=2 orientable positivity: all character multiplicities c_lambda(n, nbar) >= 0
    trb = np.conj(tr1)
    irreps_low = [
        np.ones_like(z1), tr1, trb, tr1 * trb - 1,
        tr1**2 - trb, trb**2 - tr1,
        tr1**3 - 2 * tr1 * trb + 1, trb**3 - 2 * tr1 * trb + 1,
        tr1**2 * trb - trb**2 - tr1, tr1 * trb**2 - tr1**2 - trb,
    ]
    for n in range(4):
        for nb in range(4 - n):
            fn = (tr1 ** n) * (trb ** nb)
            for ch in irreps_low:
                ip = np.sum(w * fn * np.conj(ch))
                assert abs(ip.imag) < 1e-13 and ip.real >= -1e-13
                assert abs(ip.real - round(ip.real)) < 1e-12
    print("  [PASS] d=2 orientable character multiplicities c_lambda(n, nbar) in Z_{>=0} verified.")


# =============================================================================
# THEOREM 2: Worst-Case #P-Hardness of Contracted 4D Pure-SU(3) Weights
# =============================================================================
def build_wg22_exact():
    """Exact SU(3) (2,2) Weingarten tensor W_{22}[i1,j1,i2,j2,k1,l1,k2,l2] over Q."""
    W = np.zeros((3, 3, 3, 3, 3, 3, 3, 3), dtype=object)
    W[:] = Fraction(0)
    w11, w2 = Fraction(1, 8), Fraction(-1, 24)
    for i1 in range(3):
        for j1 in range(3):
            for i2 in range(3):
                for j2 in range(3):
                    W[i1, j1, i2, j2, i1, j1, i2, j2] += w11
                    W[i1, j1, i2, j2, i2, j2, i1, j1] += w11
                    W[i1, j1, i2, j2, i1, j2, i2, j1] += w2
                    W[i1, j1, i2, j2, i2, j1, i1, j2] += w2
    return W


def cube_faces_4d(base, dirs):
    faces = []
    for i in range(3):
        d_fix = dirs[i]
        other = tuple(d for d in dirs if d != d_fix)
        faces.append((base, other))
        b2 = list(base)
        b2[d_fix] += 1
        faces.append((tuple(b2), other))
    return faces


def plaq_edges_4d(plaq):
    orig, (a1, a2) = plaq
    o1 = list(orig); o1[a1] += 1
    o2 = list(orig); o2[a2] += 1
    return [(orig, a1), (tuple(o1), a2), (tuple(o2), a1), (orig, a2)]


def plaq_verts_4d(plaq):
    orig, (a1, a2) = plaq
    res = []
    for d1 in (0, 1):
        for d2 in (0, 1):
            v = list(orig); v[a1] += d1; v[a2] += d2
            res.append(tuple(v))
    return res


def sym_diff_faces(cubes):
    cnt = defaultdict(int)
    for c in cubes:
        for f in cube_faces_4d(*c):
            cnt[f] += 1
    return {f for f, k in cnt.items() if k % 2 == 1}


def compile_graph_to_4d(n, edges, r=1, min_target_C=0):
    """
    Explicit coordinate embedding of arbitrary simple graph G=({0..n-1}, E)
    into a 2-complex Sigma(G) of (n_p, nbar_p)=(1,1) plaquettes in Z^4.
    Verifies all topological invariants (S_v = S^2, connected P_v, exact link
    degrees 2 internal / 3 seam, vertex-disjoint shared plaquettes, uniform C).
    """
    m = len(edges)
    edges = [(min(u, v), max(u, v)) for (u, v) in edges]
    deg = [0] * n
    for u, v in edges:
        deg[u] += 1
        deg[v] += 1

    y_max = max(2, 3 * m - 2)
    z_max = max(1, 2 * r - 1)
    vertex_cubes = [set() for _ in range(n)]
    for v in range(n):
        Xv = 3 * v
        for y in range(y_max):
            for z in range(z_max):
                vertex_cubes[v].add(((Xv, y, z, 0), (0, 1, 2)))

    shared_plaqs = {}
    for j, (u, v) in enumerate(edges):
        Xu, Xv, Yj = 3 * u, 3 * v, 3 * j
        for s in range(r):
            zs = 2 * s
            vertex_cubes[u].add(((Xu + 1, Yj, zs, 0), (1, 2, 3)))
            for x in range(Xu + 1, Xv):
                vertex_cubes[u].add(((x, Yj, zs, 1), (0, 1, 2)))
            vertex_cubes[u].add(((Xv, Yj, zs, 0), (1, 2, 3)))
            shared_plaqs[(j, s)] = ((Xv, Yj, zs, 0), (1, 2))

    surfaces = [sym_diff_faces(vertex_cubes[v]) for v in range(n)]
    min_C = max(len(S) for S in surfaces) - 2 + 6
    C = max(min_C, min_target_C)
    if C % 2 == 1:
        C += 1

    for v in range(n):
        Xv = 3 * v
        diff = (C + 2) - len(surfaces[v])
        assert diff >= 0 and diff % 2 == 0
        if diff % 4 == 2:
            vertex_cubes[v].add(((Xv, 0, -1, 0), (0, 1, 2)))
            vertex_cubes[v].add(((Xv, 1, -1, 0), (0, 1, 2)))
            diff -= 6
        assert diff >= 0 and diff % 4 == 0
        for k in range(1, diff // 4 + 1):
            vertex_cubes[v].add(((Xv, -k, 0, 0), (0, 1, 2)))
        surfaces[v] = sym_diff_faces(vertex_cubes[v])
        assert len(surfaces[v]) == C + 2

    for v in range(n):
        S = surfaces[v]
        ecnt = defaultdict(int)
        verts = set()
        for p in S:
            for e in plaq_edges_4d(p): ecnt[e] += 1
            for vt in plaq_verts_4d(p): verts.add(vt)
        assert all(k == 2 for k in ecnt.values())
        assert len(verts) - len(ecnt) + len(S) == 2

    edge_lookup = {(u, v): j for j, (u, v) in enumerate(edges)}
    for u in range(n):
        verts_u = {vt for p in surfaces[u] for vt in plaq_verts_4d(p)}
        for v in range(u + 1, n):
            shared_f = surfaces[u] & surfaces[v]
            verts_v = {vt for p in surfaces[v] for vt in plaq_verts_4d(p)}
            shared_vt = verts_u & verts_v
            if (u, v) in edge_lookup:
                j = edge_lookup[(u, v)]
                exp_f = {shared_plaqs[(j, s)] for s in range(r)}
                exp_vt = {vt for p in exp_f for vt in plaq_verts_4d(p)}
                assert shared_f == exp_f and shared_vt == exp_vt and len(exp_vt) == 4 * r
            else:
                assert len(shared_f) == 0 and len(shared_vt) == 0

    Sigma = set().union(*surfaces)
    all_shared = set(shared_plaqs.values())
    seam_edges = {e for p in all_shared for e in plaq_edges_4d(p)}
    assert len(seam_edges) == 4 * m * r
    global_ecnt = defaultdict(int)
    for p in Sigma:
        for e in plaq_edges_4d(p): global_ecnt[e] += 1
    for e, k in global_ecnt.items():
        assert k == (3 if e in seam_edges else 2)

    for v in range(n):
        P_v = surfaces[v] - all_shared
        assert len(P_v) == C + 2 - r * deg[v]
        e2p = defaultdict(list)
        for p in P_v:
            for e in plaq_edges_4d(p):
                if e not in seam_edges:
                    e2p[e].append(p)
        start = next(iter(P_v))
        seen = {start}
        q = [start]
        while q:
            cur = q.pop()
            for e in plaq_edges_4d(cur):
                for nxt in e2p.get(e, []):
                    if nxt not in seen:
                        seen.add(nxt); q.append(nxt)
        assert len(seen) == len(P_v)

    return Sigma, C, len(Sigma), len(global_ecnt)


def verify_theorem_2(rng):
    print("\n" + "=" * 72)
    print("THEOREM 2: Worst-Case #P-Hardness of Contracted 4D Pure-SU(3) Weights")
    print("=" * 72)

    W22 = build_wg22_exact()
    W22_f = W22.astype(float)
    chi8 = lambda M: (np.abs(np.trace(M)) ** 2 - 1.0).real
    X, Y, W1, W2, W3 = rand_suN(3, 5, rng)

    val_merge = np.einsum("abcdefgh,ba,cd,fe,gh->", W22_f, X, Y.conj(), X.conj(), Y)
    pred_merge = 1.0 + (1.0 / 8.0) * chi8(X @ Y)
    assert abs(val_merge - pred_merge) < 1e-14

    val_cyl = np.einsum("abhgdcef,bc,da,fg,eh->", W22_f, W1, W2.conj().T, W1.conj(), W2)
    pred_cyl = 1.0 + (1.0 / 8.0) * chi8(W1) * chi8(W2)
    assert abs(val_cyl - pred_cyl) < 1e-14

    T2 = np.einsum("abcdefgh,bf,hd->aecg", W22_f, W3, W3.conj())
    val_pants = np.einsum("abcdefgh,pa,bf,qg,hd,epqc->", W22_f, W1, W2, W1.conj(), W2.conj(), T2)
    pred_pants = 1.0 + (1.0 / 64.0) * chi8(W1) * chi8(W2) * chi8(W3)
    assert abs(val_pants - pred_pants) < 1e-14
    print(f"  [PASS] Raw W_22 merge/cylinder/pants errors: "
          f"{abs(val_merge-pred_merge):.2e}, {abs(val_cyl-pred_cyl):.2e}, {abs(val_pants-pred_pants):.2e}")

    M_step = np.zeros((3, 3, 3, 3), dtype=object)
    M_step[:] = Fraction(0)
    for e in range(3):
        for f in range(3):
            for a in range(3):
                for c in range(3):
                    s = Fraction(0)
                    for i1 in range(3):
                        for k1 in range(3):
                            s += W22[i1, i1, f, c, k1, k1, e, a]
                    M_step[e, f, a, c] = s

    C_tens = np.zeros((3, 3, 3, 3), dtype=object)
    C_tens[:] = Fraction(0)
    for a in range(3):
        for c in range(3):
            C_tens[a, a, c, c] = Fraction(1)
    for _ in range(4):
        C_new = np.zeros((3, 3, 3, 3), dtype=object)
        C_new[:] = Fraction(0)
        for e in range(3):
            for b in range(3):
                for f in range(3):
                    for d in range(3):
                        s = Fraction(0)
                        for a in range(3):
                            for c in range(3):
                                s += M_step[e, f, a, c] * C_tens[a, b, c, d]
                        C_new[e, b, f, d] = s
        C_tens = C_new

    alpha, beta = C_tens[0, 1, 0, 1], C_tens[0, 0, 1, 1]
    assert alpha == Fraction(1365, 4096) and beta == Fraction(1, 4096)
    for a in range(3):
        for b in range(3):
            for c in range(3):
                for d in range(3):
                    exp_v = (alpha if (a == c and b == d) else 0) + (beta if (a == b and c == d) else 0)
                    assert C_tens[a, b, c, d] == exp_v

    a0, a1 = Fraction(1) - Fraction(1, 8**4), Fraction(1, 8**4)
    G_K2_raw = a0 * a0 * 1 + 2 * a0 * a1 * 2 + a1 * a1 * 6
    G_K2_thm = Fraction(1) + 2 * Fraction(1, 8**4) + 3 * Fraction(1, 8**8)
    assert G_K2_raw == G_K2_thm == Fraction(16785411, 16777216)
    print(f"  [PASS] Exact Fraction W_22 punctured cube (alpha={alpha}, beta={beta}) & G(K2) = {G_K2_raw}")

    z1, z2, z3, w = su3_weyl_grid(16)
    c1 = np.ones_like(z1)
    c8 = np.abs(z1 + z2 + z3) ** 2 - 1.0
    A_mat = np.array([
        [np.sum(w * c1 * c1 * (1 + c8)).real, np.sum(w * c1 * c8 * (1 + c8)).real],
        [np.sum(w * c8 * c1 * (1 + c8)).real, np.sum(w * c8 * c8 * (1 + c8)).real],
    ])
    assert np.max(np.abs(A_mat - np.array([[1.0, 1.0], [1.0, 3.0]]))) < 1e-13
    print("  [PASS] Exact SU(3) seam matrix A = [[1, 1], [1, 3]] verified to 1e-13.")

    graphs = [
        ("K2", 2, [(0, 1)], 1),
        ("P3", 3, [(0, 1), (1, 2)], 1),
        ("K3", 3, [(0, 1), (1, 2), (0, 2)], 2),
        ("C4", 4, [(0, 1), (1, 2), (2, 3), (0, 3)], 2),
        ("K4", 4, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)], 2),
        ("K5", 5, [(i, j) for i in range(5) for j in range(i + 1, 5)], 2),
        ("K3,3", 6, [(i, j) for i in range(3) for j in range(3, 6)], 2),
    ]
    for name, n, edges, r in graphs:
        _, C, nP, nE = compile_graph_to_4d(n, edges, r=r)
        print(f"  [PASS] 4D embed {name:4s} (r={r}): C={C}, |Sigma|={nP} plaqs, |E|={nE} links")

    for name, n, edges in [
        ("K4", 4, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]),
        ("K3,3", 6, [(i, j) for i in range(3) for j in range(3, 6)]),
    ]:
        m = len(edges)
        r = n + 1
        C_req = math.ceil((n + r * m * math.log2(3)) / 3.0) + 2
        _, C, nP, nE = compile_graph_to_4d(n, edges, r=r, min_target_C=C_req)
        assert 8**C > (2**n) * (3 ** (r * m))
        base8 = 8**C
        base3 = 3**r
        num = 0
        truth = defaultdict(int)
        for mask in range(1 << n):
            k = mask.bit_count()
            q = sum(1 for (u, v) in edges if ((mask >> u) & 1) and ((mask >> v) & 1))
            truth[(k, q)] += 1
            num += (3 ** (r * q)) * (base8 ** (n - k))

        rem = num
        decoded = {}
        for k in range(n, -1, -1):
            ck = rem % base8
            rem //= base8
            q_rem, q = ck, 0
            while q_rem > 0:
                cnt = q_rem % base3
                if cnt > 0:
                    decoded[(k, q)] = cnt
                q_rem //= base3
                q += 1
        assert rem == 0 and decoded == dict(truth)
        n_is = sum(decoded.get((k, 0), 0) for k in range(n + 1))
        print(f"  [PASS] Single-call decode {name:4s}: r={r}, C={C}, |Sigma|={nP} plaqs, #IS={n_is}, exact N_{{k,q}} match!")


# =============================================================================
# THEOREM 3: O(beta^2) Gauge-Tensor Positivity (Sharp in sigma_f = +1 Sector),
#            beta=0 mu=0 Baryon-Loop Sign Obstruction, and O(beta^3) Negative
#            Color-Tensor Contraction Despite sigma_f = +1
# =============================================================================
def verify_theorem_3(rng):
    print("\n" + "=" * 72)
    print("THEOREM 3: O(beta^2) Gauge-Tensor Positivity (sigma_f=+1 Sector),")
    print("           beta=0 mu=0 Baryon-Loop Sign, and O(beta^3) Tensor Obstruction")
    print("=" * 72)

    # 3a. Exact algebraic verification of all 5 1-link SU(3) operators O_{d,b}
    z1_w, z2_w, z3_w, w_w = su3_weyl_grid(12)
    f_val, b_val = 0.65, 0.85

    def coeff_op_mat(X_, Y_, C_, D_, q, p, r):
        K = 4
        om = np.exp(2j * np.pi * np.arange(K) / K)
        tot = 0j
        for i1 in range(K):
            for i2 in range(K):
                for i3 in range(K):
                    for i4 in range(K):
                        ff, bb, tx, ty = om[i1], om[i2], om[i3], om[i4]
                        A6 = np.zeros((6, 6), dtype=complex)
                        A6[:3, :3] = X_ + tx * np.eye(3)
                        A6[3:, 3:] = Y_ + ty * np.eye(3)
                        A6[:3, 3:] = C_ + ff * np.eye(3)
                        A6[3:, :3] = D_ - bb * np.eye(3)
                        tot += np.linalg.det(A6) * (ff ** (-q)) * (bb ** (-p)) * (tx ** (-r)) * (ty ** (-r))
        return (tot / (K**4)) * math.factorial(q) * math.factorial(p) * (math.factorial(r) ** 2)

    def eval_5op(X_, Y_, C_, D_):
        return (
            (1 / 3) * (b_val**1) * coeff_op_mat(X_, Y_, C_, D_, 0, 1, 0)
            + (1 / 6) * (f_val**1 * b_val**2) * coeff_op_mat(X_, Y_, C_, D_, 0, 1, 1)
            + (1 / 6) * (f_val**2) * coeff_op_mat(X_, Y_, C_, D_, 2, 0, 0)
            + (1 / 36) * (f_val**2 * b_val**3) * coeff_op_mat(X_, Y_, C_, D_, 2, 3, 0)
            + (1 / 18) * (f_val**3 * b_val**1) * coeff_op_mat(X_, Y_, C_, D_, 3, 1, 0)
        )

    xs, ys, cs, ds = 1.3, 0.9, 0.4, -0.3
    det_ws = (xs * ys - (cs + f_val * z1_w) * (ds - b_val * np.conj(z1_w))) * (
        xs * ys - (cs + f_val * z2_w) * (ds - b_val * np.conj(z2_w))
    ) * (xs * ys - (cs + f_val * z3_w) * (ds - b_val * np.conj(z3_w)))
    exact_weyl_s = np.sum(w_w * det_ws * (z1_w + z2_w + z3_w))
    pred_s = eval_5op(xs * np.eye(3), ys * np.eye(3), cs * np.eye(3), ds * np.eye(3))
    assert abs(exact_weyl_s - pred_s) < 1e-13, f"Exact scalar 5-op err: {abs(exact_weyl_s - pred_s)}"

    X = rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))
    Y = rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))
    C = rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))
    D = rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))
    n_mc = 120000
    W = rand_suN(3, n_mc, rng)
    M6 = np.zeros((n_mc, 6, 6), dtype=complex)
    M6[:, :3, :3] = X
    M6[:, 3:, 3:] = Y
    M6[:, :3, 3:] = C + f_val * W
    M6[:, 3:, :3] = D - b_val * W.conj().transpose(0, 2, 1)
    vals = np.linalg.det(M6) * np.trace(W, axis1=-2, axis2=-1)
    mc6, err6 = vals.mean(), np.abs(vals - vals.mean()).std() / np.sqrt(n_mc)
    pred6 = eval_5op(X, Y, C, D)
    z6 = abs(mc6 - pred6) / err6
    assert z6 < 4.0, f"5-op 6x6 test failed: z={z6}"
    print(f"  [PASS] 5 exact 1-link SU(3) operators O_{{d,b}}: exact Weyl err = {abs(exact_weyl_s-pred_s):.2e}, generic 6x6 MC z = {z6:.2f} sigma")

    # 3b. Type I all-orders Schur positivity: closed (k=0, 138 configs) AND external baryons (k=1, 2)
    z1, z2, z3, w = su3_weyl_grid(16)
    tr, trb = z1 + z2 + z3, np.conj(z1 + z2 + z3)
    irreps = {
        "(0,0)": np.ones_like(z1), "(1,0)": tr, "(0,1)": trb, "(1,1)": tr * trb - 1,
        "(2,0)": tr**2 - trb, "(0,2)": trb**2 - tr,
        "(3,0)": tr**3 - 2 * tr * trb + 1, "(0,3)": trb**3 - 2 * tr * trb + 1,
        "(2,1)": tr**2 * trb - trb**2 - tr, "(1,2)": tr * trb**2 - tr**2 - trb,
    }
    zs = [z1, z2, z3]
    coords_1p = [(0, 0), (1, 0), (0, 1), (1, 1)]
    links_1p = [(0, 1, 0), (2, 3, 0), (0, 2, 1), (1, 3, 1)]
    adj_1p = {}
    for li, (u, v, ax) in enumerate(links_1p):
        eta = 1 if sum(coords_1p[u][:ax]) % 2 == 0 else -1
        q_f = +1 if li == 2 else 0
        q_b = -1 if li == 2 else 0
        adj_1p[(u, v)] = (+eta, li, "F", q_f)
        adj_1p[(v, u)] = (-eta, li, "B", q_b)

    type1_counts = {}
    for k in (0, 1, 2):
        total_cfg = 0
        for x_in in itertools.combinations(range(4), k):
            rem_nodes = [i for i in range(4) if i not in x_in]
            for x_out in itertools.combinations(rem_nodes, k):
                rem_r = [i for i in range(4) if i not in x_in]
                rem_c = [j for j in range(4) if j not in x_out]
                pos_c = {v: idx for idx, v in enumerate(rem_c)}
                b1 = []
                for pc in itertools.permutations(rem_c):
                    p_idx = [pos_c[v] for v in pc]
                    vis = [False] * len(p_idx)
                    sgn = 1
                    for i in range(len(p_idx)):
                        if not vis[i]:
                            cyc = 0; cur = i
                            while not vis[cur]: vis[cur] = True; cur = p_idx[cur]; cyc += 1
                            if cyc % 2 == 0: sgn = -sgn
                    ok = True; mfb = [0] * 12; q_tot = 0
                    for rr, cc in zip(rem_r, pc):
                        if rr == cc:
                            mfb[rr] = 1
                        elif (rr, cc) in adj_1p:
                            es, li, kind, qv = adj_1p[(rr, cc)]
                            sgn *= es; q_tot += qv
                            mfb[4 + (li if kind == "F" else 4 + li)] = 1
                        else:
                            ok = False; break
                    if ok:
                        b1.append((tuple(mfb), sgn, q_tot))
                if not b1:
                    continue
                groups = defaultdict(list)
                for a_ in b1:
                    for b_ in b1:
                        for c_ in b1:
                            key = tuple(a_[0][i] + b_[0][i] + c_[0][i] for i in range(12))
                            groups[key].append((a_[1] * b_[1] * c_[1], (a_[2], b_[2], c_[2])))
                for lst in groups.values():
                    total_cfg += 1
                    fn = np.zeros_like(z1, dtype=complex)
                    for sgn3, qs in lst:
                        term = np.full_like(z1, float(sgn3), dtype=complex)
                        for c, v in enumerate(qs):
                            if v == 1: term = term * zs[c]
                            elif v == -1: term = term * np.conj(zs[c])
                        fn += term
                    sgns = set()
                    recon = np.zeros_like(z1, dtype=complex)
                    for ch in irreps.values():
                        ip = np.sum(w * fn * np.conj(ch))
                        r = round(ip.real)
                        assert abs(ip.imag) < 1e-12 and abs(ip.real - r) < 1e-12
                        if r != 0:
                            sgns.add(1 if r > 0 else -1)
                        recon += r * ch
                    assert np.max(np.abs(fn - recon)) < 1e-12
                    if k == 0:
                        assert sgns <= {1}, "Closed Type I negative Schur coeff!"
                    else:
                        assert len(sgns) <= 1, f"Type I k={k} mixed-sign Schur expansion!"
        type1_counts[k] = total_cfg
    assert type1_counts == {0: 138, 1: 96, 2: 12}
    print(f"  [PASS] Type I (all orders in beta): k=0 ({type1_counts[0]} configs, all Schur >=0); "
          f"k=1,2 ext-baryons ({type1_counts[1]}, {type1_counts[2]} configs, 0 mixed-sign Schur).")

    # 3c. Type II-planar, Type II-L (3D), Type III (4D):
    #     closed-bubble all-+1 1-color proof across ALL 4 plaquette orientations (s1,s2) in {+1,-1}^2,
    #     plus external-baryon zero gauge-tensor sign-conflict checks for k = 1, 2, 3 pairs!
    ops_pos = [(0, 1, 0, Fraction(1, 3)), (0, 1, 1, Fraction(1, 6)),
               (2, 0, 0, Fraction(1, 6)), (2, 3, 0, Fraction(1, 36)), (3, 1, 0, Fraction(1, 18))]
    ops_neg = [(1, 0, 0, Fraction(1, 3)), (1, 0, 1, Fraction(1, 6)),
               (0, 2, 0, Fraction(1, 6)), (3, 2, 0, Fraction(1, 36)), (1, 3, 0, Fraction(1, 18))]

    def fall(nn, rr):
        return 0 if rr > nn else math.factorial(nn) // math.factorial(nn - rr)

    def analyze_2plaq_bubble(name, coords, links, nt_links):
        n = len(coords)
        adj = {}
        for li, (u, v, ax) in enumerate(links):
            eta = 1 if sum(coords[u][:ax]) % 2 == 0 else -1
            zi = nt_links.get(li, None)
            adj[(u, v)] = (+eta, li, "F", zi)
            adj[(v, u)] = (-eta, li, "B", (zi[0], -zi[1]) if zi else None)

        terms1 = []
        for perm in itertools.permutations(range(n)):
            sgn = 1
            vis = [False] * n
            for i in range(n):
                if not vis[i]:
                    cyc = 0; cur = i
                    while not vis[cur]: vis[cur] = True; cur = perm[cur]; cyc += 1
                    if cyc % 2 == 0: sgn = -sgn
            ok = True
            exps = [0] * (n + 4)
            for i in range(n):
                j = perm[i]
                if i == j:
                    exps[i] = 1
                elif (i, j) in adj:
                    es, li, kind, zi = adj[(i, j)]
                    sgn *= es
                    if zi is not None:
                        pid, _ = zi
                        exps[n + 2 * pid + (0 if kind == "F" else 1)] = 1
                else:
                    ok = False; break
            if ok:
                terms1.append((tuple(exps), sgn))
        assert set(s for _, s in terms1) == {1}, f"{name} has negative 1-color term!"

        p_ends = {}
        p_slink = {}
        for li, (pid, s_link) in nt_links.items():
            p_ends[pid] = (links[li][0], links[li][1])
            p_slink[pid] = s_link
        u0, v0 = p_ends[0]
        u1, v1 = p_ends[1]

        ori_results = {}
        for ori0 in (+1, -1):
            for ori1 in (+1, -1):
                op0 = ops_pos if (ori0 * p_slink[0]) == +1 else ops_neg
                op1 = ops_pos if (ori1 * p_slink[1]) == +1 else ops_neg
                exact_closed = Fraction(0)
                pos_c = neg_c = 0
                for t1_ in terms1:
                    for t2_ in terms1:
                        for t3_ in terms1:
                            e = [t1_[0][k] + t2_[0][k] + t3_[0][k] for k in range(n + 4)]
                            ef0, eb0, ef1, eb1 = e[n], e[n + 1], e[n + 2], e[n + 3]
                            for qF0, qB0, r0, c0 in op0:
                                if ef0 != qF0 or eb0 != qB0 or r0 > e[u0] or r0 > e[v0]: continue
                                for qF1, qB1, r1, c1 in op1:
                                    if ef1 != qF1 or eb1 != qB1 or r1 > e[u1] or r1 > e[v1]: continue
                                    r_site = defaultdict(int)
                                    r_site[u0] += r0; r_site[v0] += r0; r_site[u1] += r1; r_site[v1] += r1
                                    if any(r_site[s] > e[s] for s in r_site): continue
                                    fac_m = 1
                                    for s in range(n):
                                        fac_m *= fall(e[s], r_site[s])
                                    w_t = (c0 * c1 * math.factorial(qF0) * math.factorial(qB0)
                                           * math.factorial(qF1) * math.factorial(qB1) * fac_m)
                                    if w_t > 0: pos_c += 1
                                    elif w_t < 0: neg_c += 1
                                    exact_closed += w_t
                assert neg_c == 0 and pos_c > 0
                ori_results[(ori0, ori1)] = (exact_closed, pos_c)

        # External baryons for k = 1, 2, 3 disjoint incoming/outgoing pairs
        baryon_counts = {}
        for k_pairs in (1, 2, 3):
            baryon_configs = 0
            for x_in in itertools.combinations(range(n), k_pairs):
                rem_nodes = [i for i in range(n) if i not in x_in]
                for x_out in itertools.combinations(rem_nodes, k_pairs):
                    rem_r = [i for i in range(n) if i not in x_in]
                    rem_c = [j for j in range(n) if j not in x_out]
                    pos_c = {v: idx for idx, v in enumerate(rem_c)}
                    s1_by_mfb = defaultdict(set)
                    for pc in itertools.permutations(rem_c):
                        p_idx = [pos_c[v] for v in pc]
                        vis = [False] * len(p_idx)
                        sgn = 1
                        for i in range(len(p_idx)):
                            if not vis[i]:
                                cyc = 0; cur = i
                                while not vis[cur]: vis[cur] = True; cur = p_idx[cur]; cyc += 1
                                if cyc % 2 == 0: sgn = -sgn
                        ok = True; mfb = [0] * (n + 2 * len(links))
                        for rr, cc in zip(rem_r, pc):
                            if rr == cc:
                                mfb[rr] = 1
                            elif (rr, cc) in adj:
                                es, li, kind, _ = adj[(rr, cc)]
                                sgn *= es
                                mfb[n + (li if kind == "F" else len(links) + li)] = 1
                            else:
                                ok = False; break
                        if ok:
                            s1_by_mfb[tuple(mfb)].add(sgn)
                    if not s1_by_mfb:
                        continue
                    uniq_b1 = [(mfb, s) for mfb, ss in s1_by_mfb.items() for s in ss]
                    signs3 = defaultdict(set)
                    for a_ in uniq_b1:
                        for b_ in uniq_b1:
                            for c_ in uniq_b1:
                                key3 = tuple(a_[0][i] + b_[0][i] + c_[0][i] for i in range(len(a_[0])))
                                signs3[key3].add(a_[1] * b_[1] * c_[1])
                    for sset in signs3.values():
                        assert len(sset) == 1, f"{name} k={k_pairs} external baryon sign conflict!"
                    baryon_configs += len(signs3)
            baryon_counts[k_pairs] = baryon_configs

        pp, pm = ori_results[(+1, +1)], ori_results[(+1, -1)]
        assert ori_results[(-1, -1)] == pp and ori_results[(-1, +1)] == pm
        print(f"  [PASS] {name:16s}: {len(terms1)}/all +1 1-color; all 4 oris 0 neg "
              f"((+,+)={pp[0]}[{pp[1]}], (+,-)={pm[0]}[{pm[1]}]); "
              f"ext-baryons k=1,2,3: {baryon_counts[1]}/{baryon_counts[2]}/{baryon_counts[3]} (0 conflicts)")
        return pp[0]

    exact_IIp = analyze_2plaq_bubble(
        "Type II-planar",
        [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)],
        [(0, 1, 0), (1, 2, 0), (3, 4, 0), (4, 5, 0), (0, 3, 1), (1, 4, 1), (2, 5, 1)],
        {4: (0, -1), 6: (1, +1)},
    )
    assert exact_IIp == Fraction(689, 3)

    exact_IIL = analyze_2plaq_bubble(
        "Type II-L (3D)",
        [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1)],
        [(0, 1, 0), (2, 3, 0), (4, 5, 0), (0, 2, 1), (1, 3, 1), (0, 4, 2), (1, 5, 2)],
        {3: (0, -1), 5: (1, -1)},
    )
    assert exact_IIL == Fraction(356, 3)

    exact_III = analyze_2plaq_bubble(
        "Type III (4D)",
        [(0, 0, 0, 0), (1, 0, 0, 0), (0, 1, 0, 0), (1, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1), (0, 0, 1, 1)],
        [(0, 1, 0), (2, 3, 0), (0, 2, 1), (1, 3, 1), (0, 4, 2), (5, 6, 2), (0, 5, 3), (4, 6, 3)],
        {2: (0, -1), 6: (1, -1)},
    )
    assert exact_III == Fraction(216, 1)

    # Cross-check Type II-planar exact 689/3 against RAW NON-DIAGONAL SU(3)^2 MC of 18x18 det D(m=0.5, W1, W2)
    n_mc = 60000
    U1 = rand_suN(3, n_mc, rng)
    U2 = rand_suN(3, n_mc, rng)
    D18 = np.zeros((n_mc, 18, 18), dtype=complex)
    I3 = np.eye(3)
    for i in range(6):
        D18[:, 3 * i:3 * i + 3, 3 * i:3 * i + 3] = I3
    for u, v, eta in [(0, 1, 1), (1, 2, 1), (3, 4, 1), (4, 5, 1), (1, 4, -1)]:
        D18[:, 3 * u:3 * u + 3, 3 * v:3 * v + 3] = eta * I3
        D18[:, 3 * v:3 * v + 3, 3 * u:3 * u + 3] = -eta * I3
    D18[:, 0:3, 9:12] = U1.conj().transpose(0, 2, 1)
    D18[:, 9:12, 0:3] = -U1
    D18[:, 6:9, 15:18] = U2
    D18[:, 15:18, 6:9] = -U2.conj().transpose(0, 2, 1)
    v18 = np.linalg.det(D18) * np.trace(U1, axis1=-2, axis2=-1) * np.trace(U2, axis1=-2, axis2=-1)
    m18, e18 = v18.real.mean(), v18.real.std() / np.sqrt(n_mc)
    z18 = abs(m18 - float(exact_IIp)) / e18
    assert z18 < 4.0, f"Raw 18x18 MC mismatch: {m18} +/- {e18} vs {float(exact_IIp)}"
    print(f"  [PASS] Raw 18x18 non-commuting SU(3)^2 MC = {m18:.3f} +/- {e18:.3f} vs exact 689/3 = {float(exact_IIp):.3f} (z={z18:.2f})")

    # Chiral-condensate estimator check on Type II-planar contracted bubble
    def eval_IIp_poly(two_m):
        coords_p = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)]
        links_p = [(0, 1, 0), (1, 2, 0), (3, 4, 0), (4, 5, 0), (0, 3, 1), (1, 4, 1), (2, 5, 1)]
        nt_p = {4: (0, -1), 6: (1, +1)}
        adj_p = {}
        for li, (u, v, ax) in enumerate(links_p):
            eta = 1 if sum(coords_p[u][:ax]) % 2 == 0 else -1
            zi = nt_p.get(li, None)
            adj_p[(u, v)] = (+eta, zi, "F")
            adj_p[(v, u)] = (-eta, zi, "B")
        t1_list = []
        for perm in itertools.permutations(range(6)):
            ok = True; exps = [0] * 10
            for i in range(6):
                j = perm[i]
                if i == j: exps[i] = 1
                elif (i, j) in adj_p:
                    _, zi, kind = adj_p[(i, j)]
                    if zi is not None: exps[6 + 2 * zi[0] + (0 if kind == "F" else 1)] = 1
                else: ok = False; break
            if ok: t1_list.append(tuple(exps))
        ops_n = [(1, 0, 0, 1/3), (1, 0, 1, 1/6), (0, 2, 0, 1/6), (3, 2, 0, 1/36), (1, 3, 0, 1/18)]
        ops_p = [(0, 1, 0, 1/3), (0, 1, 1, 1/6), (2, 0, 0, 1/6), (2, 3, 0, 1/36), (3, 1, 0, 1/18)]
        Z_val = 0.0; dZ_est = 0.0
        for a_ in t1_list:
            for b_ in t1_list:
                for c_ in t1_list:
                    e = [a_[k] + b_[k] + c_[k] for k in range(10)]
                    for qF0, qB0, r0, c0 in ops_n:
                        if e[6] != qF0 or e[7] != qB0 or r0 > e[0] or r0 > e[3]: continue
                        for qF1, qB1, r1, c1 in ops_p:
                            if e[8] != qF1 or e[9] != qB1 or r1 > e[2] or r1 > e[5]: continue
                            nM = sum(e[:6]) - 2 * r0 - 2 * r1
                            w0 = (c0 * c1 * math.factorial(qF0) * math.factorial(qB0)
                                  * math.factorial(qF1) * math.factorial(qB1)
                                  * fall(e[0], r0) * fall(e[3], r0) * fall(e[2], r1) * fall(e[5], r1))
                            term = w0 * (two_m ** nM)
                            Z_val += term
                            if nM > 0:
                                dZ_est += nM * w0 * (two_m ** (nM - 1))
        return Z_val, dZ_est

    zm0, dz_est = eval_IIp_poly(1.4)
    eps = 1e-12
    dz_cs = eval_IIp_poly(1.4 + 1j * eps)[0].imag / eps
    assert abs(dz_est - dz_cs) / abs(dz_est) < 1e-12
    print(f"  [PASS] Type II-planar chiral-condensate estimator <n_M/(2m)> verified vs complex-step: rel err = {abs(dz_est-dz_cs)/abs(dz_est):.2e}")

    # 3d. Explicit beta = 0, mu = 0 baryon-loop sign obstruction on the 6-link cube-corner cycle C_6:
    #     Proves O(beta^2) gauge-tensor contraction is NOT a globally nonnegative representation!
    coords7 = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1)]
    links9 = [
        (0, 1, 0), (0, 2, 1), (0, 3, 2),
        (1, 4, 1), (1, 5, 2), (2, 4, 0),
        (2, 6, 2), (3, 5, 0), (3, 6, 1),
    ]
    eta7 = lambda s, ax: 1 if sum(coords7[s][:ax]) % 2 == 0 else -1
    # Directed 6-cycle C_6: 1 -> 4 -> 2 -> 6 -> 3 -> 5 -> 1 (spatial, omega = 0, L = 6, A = 3)
    c6_steps = [(3, +1), (5, -1), (6, +1), (8, -1), (7, +1), (4, -1)]
    prod_eta_c6 = 1
    n_minus_c6 = 0
    for li, d_step in c6_steps:
        u, _, ax = links9[li]
        prod_eta_c6 *= eta7(u, ax)
        if d_step == -1:
            n_minus_c6 += 1
    sigma_f_c6 = prod_eta_c6 * ((-1) ** (1 + n_minus_c6 + 0))  # Eq. (34) of arXiv:1911.08389
    assert prod_eta_c6 == -1 and n_minus_c6 == 3 and sigma_f_c6 == -1

    # Direct raw 21x21 Dirac determinant on 5 random SU(3)^9 gauge configs at beta = 0, mu = 0:
    # Monomer m_0 = 3 at site 0 + single baryon loop (f_l = +-3) along C_6 -> exact weight -(2m)^3 < 0
    max_b_err = 0.0
    for m_val in (0.5, 0.7):
        for _ in range(5):
            U_rand = list(rand_suN(3, 9, rng))
            D_b21 = np.zeros((21, 21), dtype=np.complex128)
            D_b21[0:3, 0:3] = (2.0 * m_val) * np.eye(3)
            for li, d_step in c6_steps:
                u, v, ax = links9[li]
                e_ph = eta7(u, ax)
                if d_step == +1:
                    D_b21[3 * u:3 * u + 3, 3 * v:3 * v + 3] = (+e_ph) * U_rand[li]
                else:
                    D_b21[3 * v:3 * v + 3, 3 * u:3 * u + 3] = (-e_ph) * U_rand[li].conj().T
            w_b = np.linalg.det(D_b21)
            max_b_err = max(max_b_err, abs(w_b - (-(2.0 * m_val) ** 3)))
    assert max_b_err < 1e-12
    # Also on the 6-site cycle C_6 alone (18x18 Dirac matrix, m = 0, beta = 0, mu = 0): exact weight = -1
    U_c6 = list(rand_suN(3, 9, rng))
    c6_sites = [1, 4, 2, 6, 3, 5]
    c6_pos = {s: i for i, s in enumerate(c6_sites)}
    D_b18 = np.zeros((18, 18), dtype=np.complex128)
    for li, d_step in c6_steps:
        u, v, ax = links9[li]
        iu, iv = c6_pos[u], c6_pos[v]
        e_ph = eta7(u, ax)
        if d_step == +1:
            D_b18[3 * iu:3 * iu + 3, 3 * iv:3 * iv + 3] = (+e_ph) * U_c6[li]
        else:
            D_b18[3 * iv:3 * iv + 3, 3 * iu:3 * iu + 3] = (-e_ph) * U_c6[li].conj().T
    w_b18 = np.linalg.det(D_b18)
    assert abs(w_b18 - (-1.0)) < 1e-12

    # Contrast with Gattringer's baryon-bag determinant on C_6 at mu_B = 0 (resums +2 dimers and -2 loops!)
    for M_val in (0.0, 0.4, 1.0):
        D_bag_c6 = np.zeros((6, 6), dtype=float)
        for i in range(6):
            D_bag_c6[i, i] = 2.0 * M_val
        for li, _ in c6_steps:
            u, v, ax = links9[li]
            iu, iv = c6_pos[u], c6_pos[v]
            e_ph = eta7(u, ax)
            D_bag_c6[iu, iv] = +e_ph
            D_bag_c6[iv, iu] = -e_ph
        det_c6 = np.linalg.det(D_bag_c6)
        poly_c6 = (2.0 * M_val) ** 6 + 6.0 * (2.0 * M_val) ** 4 + 9.0 * (2.0 * M_val) ** 2
        assert abs(det_c6 - poly_c6) < 1e-12 and det_c6 >= -1e-14
    print(f"  [PASS] beta=0, mu=0 baryon loop on 6-link corner cycle C_6: sigma_f(C_6) = -1, "
          f"exact w = -(2m)^3 (err={max_b_err:.2e}; -1 on C_6 at m=0); "
          f"baryon-bag det D(C_6; M, 0) = (2M)^6+6(2M)^4+9(2M)^2 >= 0.")

    # 3e. Sharp O(beta^3) color-tensor obstruction in the sigma_f = +1 sector (7-site, 9-link 3-cube corner):
    #     M=(1,0,0,1,1,1,1), F=(1,1,0,2,0,0,2,2,0), B=(1,1,0,0,2,2,0,0,2)
    M_c = (1, 0, 0, 1, 1, 1, 1)
    F_c = (1, 1, 0, 2, 0, 0, 2, 2, 0)
    B_c = (1, 1, 0, 0, 2, 2, 0, 0, 2)
    flux_c = tuple(F_c[i] - B_c[i] for i in range(9))
    k_c = tuple(min(F_c[i], B_c[i]) for i in range(9))
    # Verify all net fluxes are even (no single or triple quark fluxes -> C_1 = C_3 = empty -> sigma_f = +1!)
    assert all(f in (0, +2, -2) for f in flux_c), f"Odd flux found: {flux_c}"
    # Verify Grassmann constraint m_x + sum_{inc} (k_l + |f_l|/2) = 3 and flux conservation at every site
    for s in range(7):
        occ_s = M_c[s]
        div_s = 0
        for li, (u, v, _) in enumerate(links9):
            if u == s:
                occ_s += k_c[li] + abs(flux_c[li]) // 2
                div_s += flux_c[li]
            elif v == s:
                occ_s += k_c[li] + abs(flux_c[li]) // 2
                div_s -= flux_c[li]
        assert occ_s == 3 and div_s == 0
    # Verify Eq. (27) combinatorial denominator: prod_l k_l!(k_l+|f_l|)! * prod_x m_x! = 64
    comb_den = math.prod(math.factorial(k_c[i]) * math.factorial(k_c[i] + abs(flux_c[i])) for i in range(9))
    comb_den *= math.prod(math.factorial(m_) for m_ in M_c)
    assert comb_den == 64

    def build_D21(U_list, x0, y0, x1, y1):
        D = np.zeros((21, 21), dtype=np.complex128)
        for s in (0, 3, 4, 5, 6):
            D[3 * s:3 * s + 3, 3 * s:3 * s + 3] = np.eye(3)
        D[0:3, 3:6] = x0 * U_list[0]
        D[3:6, 0:3] = -y0 * U_list[0].conj().T
        D[0:3, 6:9] = x1 * U_list[1]
        D[6:9, 0:3] = -y1 * U_list[1].conj().T
        D[3:6, 12:15] = -1.0 * U_list[3]
        D[15:18, 3:6] = +1.0 * U_list[4].conj().T
        D[12:15, 6:9] = -1.0 * U_list[5].conj().T
        D[6:9, 18:21] = -1.0 * U_list[6]
        D[9:12, 15:18] = +1.0 * U_list[7]
        D[18:21, 9:12] = -1.0 * U_list[8].conj().T
        return D

    def extract_raw_21(U_list):
        roots = [1.0, 1j, -1.0, -1j]
        s = 0j
        for xa in roots:
            for yb in roots:
                for xc in roots:
                    for yd in roots:
                        s += np.linalg.det(build_D21(U_list, xa, yb, xc, yd)) * np.conj(xa * yb * xc * yd)
        return s / 256.0

    U_id = [np.eye(3, dtype=np.complex128) for _ in range(9)]
    c_id = extract_raw_21(U_id)
    assert abs(c_id - (-6.0)) < 1e-12
    max_d21 = 0.0
    for _ in range(5):
        U = list(rand_suN(3, 9, rng))
        Ud = [u.conj().T for u in U]
        c_raw = extract_raw_21(U)
        X3 = U[3] @ Ud[5]
        Y3 = U[6] @ Ud[8] @ U[7] @ Ud[4]
        c_form = np.trace((X3 @ Y3).conj()) - np.trace(Ud[0] @ U[1] @ X3.conj().T) * np.trace(Ud[1] @ U[0] @ Y3.conj().T)
        max_d21 = max(max_d21, abs(c_raw - c_form))
    assert max_d21 < 1e-12
    print(f"  [PASS] O(beta^3) 3-cube corner (even flux in {{0,+-2}} -> sigma_f=+1, comb_den=64): "
          f"raw 21x21 G_ferm(I) = -6, max diff on 5 random SU(3)^9 = {max_d21:.2e}")

    # Direct 9-link SU(3) Haar MC of int dU^9 Tr(U_p1) Tr(U_p2) Tr(U_p3^dag) G_ferm(U) = +1/9 - 1/3 = -2/9
    n_mc = 80000
    U9 = [rand_suN(3, n_mc, rng) for _ in range(9)]
    Ud9 = [u.conj().transpose(0, 2, 1) for u in U9]
    Up1 = U9[0] @ U9[3] @ Ud9[5] @ Ud9[1]
    Up2 = U9[1] @ U9[6] @ Ud9[8] @ Ud9[2]
    Up3d = U9[2] @ U9[7] @ Ud9[4] @ Ud9[0]
    G_gauge = (
        np.trace(Up1, axis1=-2, axis2=-1)
        * np.trace(Up2, axis1=-2, axis2=-1)
        * np.trace(Up3d, axis1=-2, axis2=-1)
    )
    Xb = U9[3] @ Ud9[5]
    Yb = U9[6] @ Ud9[8] @ U9[7] @ Ud9[4]
    G_ferm = (
        np.trace((Xb @ Yb).conj(), axis1=-2, axis2=-1)
        - np.trace(Ud9[0] @ U9[1] @ Xb.conj().transpose(0, 2, 1), axis1=-2, axis2=-1)
        * np.trace(Ud9[1] @ U9[0] @ Yb.conj().transpose(0, 2, 1), axis1=-2, axis2=-1)
    )
    prod_mc = G_gauge * G_ferm
    m_c, e_c = prod_mc.real.mean(), prod_mc.real.std() / np.sqrt(n_mc)
    assert abs(m_c - (-2.0 / 9.0)) < 4.0 * e_c
    tn_val = Fraction(comb_den, 1) * Fraction(-2, 9)
    assert tn_val == Fraction(-128, 9)
    print(f"  [PASS] O(beta^3) 9-link SU(3) Haar MC = {m_c:+.6f} +/- {e_c:.6f} "
          f"(exact G_corner = -2/9 = {-2/9:+.6f}; DOI TN sum_rho prod T_x^rho = {tn_val} < 0 despite sigma_f=+1)")


# =============================================================================
# THEOREM 4: Exact Finite-mu_B Baryon-Bag Positivity Boundary at beta = 0
# =============================================================================
def build_baryon_bag_matrix(sites, shape, M, mu_B, time_axis=0):
    d = len(shape)
    idx = {s: i for i, s in enumerate(sites)}
    n = len(sites)
    D = np.zeros((n, n), dtype=float)
    for i, x in enumerate(sites):
        D[i, i] = 2.0 * M
        for mu in range(d):
            eta = 1.0 if sum(x[:mu]) % 2 == 0 else -1.0
            nx = list(x)
            bc = 1.0
            nx[mu] += 1
            if nx[mu] == shape[mu]:
                nx[mu] = 0
                if mu == time_axis:
                    bc = -1.0
            nx = tuple(nx)
            if nx in idx:
                j = idx[nx]
                if mu == time_axis:
                    D[i, j] += eta * bc * np.exp(mu_B)
                    D[j, i] -= eta * bc * np.exp(-mu_B)
                else:
                    D[i, j] += eta * bc
                    D[j, i] -= eta * bc
    return D


def verify_theorem_4(rng):
    print("\n" + "=" * 72)
    print("THEOREM 4: Exact Finite-mu_B Baryon-Bag Positivity Boundary (beta=0)")
    print("=" * 72)

    # 4-pre. Verify 1-site baryon mass relation M = 4 m^3 = (2m)^3/2 (arXiv:1802.09417 Eq. (17)):
    #        det(2m I_3) = (2m)^3 = 2 M => M = 4 m^3
    for m_q in (0.0, 0.3, 0.5, 1.2):
        det_1site = np.linalg.det(2.0 * m_q * np.eye(3))
        M_baryon = 4.0 * (m_q ** 3)
        assert abs(det_1site - 2.0 * M_baryon) < 1e-14

    # 4a. Arbitrary spatial-cylinder bags S x Z_{N_t}
    max_rel = 0.0
    min_ratio_4S = 1e9
    for Nt in (2, 4, 6):
        shape_s = (3, 3, 2)
        shape = (Nt,) + shape_s
        all_s = [(x, y, z) for x in range(3) for y in range(3) for z in range(2)]
        for _ in range(5):
            k = int(rng.integers(2, 10))
            S = [all_s[i] for i in sorted(rng.choice(len(all_s), size=k, replace=False))]
            sites = [(t,) + s for t in range(Nt) for s in S]
            s_map = {s: i for i, s in enumerate(S)}
            DS = np.zeros((len(S), len(S)), dtype=float)
            for i, s in enumerate(S):
                for jax in range(3):
                    eta_s = 1.0 if sum(s[:jax]) % 2 == 0 else -1.0
                    ns = list(s); ns[jax] = (ns[jax] + 1) % shape_s[jax]; ns = tuple(ns)
                    if ns in s_map:
                        j = s_map[ns]
                        DS[i, j] += eta_s
                        DS[j, i] -= eta_s
            lams = np.linalg.eigvalsh(1j * DS)
            for M, mu_B in [(0.0, 1.3), (0.35, 0.8), (1.1, 2.0)]:
                D = build_baryon_bag_matrix(sites, shape, M, mu_B, time_axis=0)
                det_num = np.linalg.det(D)
                E = np.arcsinh(0.5 * np.sqrt(4.0 * M * M + lams**2))
                det_form = np.prod(2.0 * np.cosh(Nt * E) + 2.0 * np.cosh(Nt * mu_B))
                assert det_num >= (4.0 ** len(S)) * (1.0 - 1e-12)
                min_ratio_4S = min(min_ratio_4S, det_num / (4.0 ** len(S)))
                rel = abs(det_num - det_form) / max(1.0, abs(det_form))
                max_rel = max(max_rel, rel)
    assert max_rel < 1e-11

    S_test = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1)]
    Nt_t, M_t, mu_t = 4, 0.4, 0.9
    sites_t = [(t,) + s for t in range(Nt_t) for s in S_test]
    s_map = {s: i for i, s in enumerate(S_test)}
    DS_t = np.zeros((len(S_test), len(S_test)))
    for i, s in enumerate(S_test):
        for jax in range(3):
            eta_s = 1.0 if sum(s[:jax]) % 2 == 0 else -1.0
            ns = list(s); ns[jax] = (ns[jax] + 1) % 3; ns = tuple(ns)
            if ns in s_map:
                j = s_map[ns]; DS_t[i, j] += eta_s; DS_t[j, i] -= eta_s
    lams_t = np.linalg.eigvalsh(1j * DS_t)
    E_t = np.arcsinh(0.5 * np.sqrt(4.0 * M_t**2 + lams_t**2))
    nB_exact = np.sum(np.sinh(Nt_t * mu_t) / (np.cosh(Nt_t * E_t) + np.cosh(Nt_t * mu_t))) / len(S_test)
    eps = 1e-6
    d_plus = np.log(np.linalg.det(build_baryon_bag_matrix(sites_t, (Nt_t, 3, 3, 3), M_t, mu_t + eps)))
    d_minus = np.log(np.linalg.det(build_baryon_bag_matrix(sites_t, (Nt_t, 3, 3, 3), M_t, mu_t - eps)))
    nB_fd = (d_plus - d_minus) / (2.0 * eps * Nt_t * len(S_test))
    assert abs(nB_exact - nB_fd) < 1e-9
    print(f"  [PASS] 45 random 4D spatial cylinders (Nt=2,4,6, M=4m^3>=0, mu_B!=0): "
          f"max rel err = {max_rel:.3e}, min det/4^|S| = {min_ratio_4S:.3f}; "
          f"n_B estimator err = {abs(nB_exact-nB_fd):.2e}")

    # 4b. Minimal negative bag family B_{N_t+2} for N_t = 4, 6, 8
    for Nt in (4, 6, 8):
        bag = [(0, 0), (1, 0), (1, 1)] + [(t, 1) for t in range(2, Nt - 1)] + [(Nt - 1, 1), (Nt - 1, 0)]
        for mu_B in (0.0, 0.5, 1.0):
            det_v = np.linalg.det(build_baryon_bag_matrix(bag, (Nt, 4), M=0.0, mu_B=mu_B, time_axis=0))
            pred = 2.0 - 2.0 * np.cosh(Nt * mu_B)
            assert abs(det_v - pred) < 1e-11 * max(1.0, abs(pred))
            if mu_B > 0:
                assert det_v < 0.0
        print(f"  [PASS] Negative bag B_{Nt+2} (Nt={Nt}, M=0): det == 2 - 2 cosh({Nt}*mu_B) < 0 verified.")

    bag6 = [(0, 0), (1, 0), (1, 1), (2, 1), (3, 1), (3, 0)]
    for M, mu_B in [(0.0, 0.7), (0.5, 1.2), (1.0, 1.5)]:
        det_v = np.linalg.det(build_baryon_bag_matrix(bag6, (4, 4), M=M, mu_B=mu_B, time_axis=0))
        poly = (2 * M) ** 6 + 6 * (2 * M) ** 4 + 9 * (2 * M) ** 2 + 2 - 2 * np.cosh(4 * mu_B)
        assert abs(det_v - poly) < 1e-12 * max(1.0, abs(poly))
    print("  [PASS] Minimal 6-site bag B_6 (Nt=4) exact polynomial (2M)^6+6(2M)^4+9(2M)^2+2-2cosh(4*mu_B) verified.")


def main():
    t0 = time.time()
    rng = np.random.default_rng(20261227)
    verify_theorem_1(rng)
    verify_theorem_2(rng)
    verify_theorem_3(rng)
    verify_theorem_4(rng)
    print("\n" + "=" * 72)
    print(f"ALL VERIFICATIONS PASSED in {time.time() - t0:.2f}s (exit 0).")
    print("=" * 72)


if __name__ == "__main__":
    main()
