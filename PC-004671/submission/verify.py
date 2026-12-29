#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-004671:
  Theorem A: Complete classification/exclusion of all 3-rod double black holes
             P_{p,q} = {x_1, x_2 >= 0, p x_1 + q x_2 >= a} (gcd(p,q)=1).
  Theorem B: Universal magnetic-plane area bound and complete classification/
             exclusion of all spin single-horizon N-rod diagrams (N >= 3, q >= 1).

Dependencies: Python 3 standard library, numpy, scipy ONLY (no sympy, no network).
All theorem-critical algebra, Sturm root counts, and inequalities use exact
rational arithmetic (fractions.Fraction) with ZERO floating-point dependencies.
Floating-point routines are used strictly for independent cross-checks of
4D Riemannian curvature, 2D Stokes quadrature, and 5D Clifford Lichnerowicz matrices.
"""

import math
import sys
import time
from fractions import Fraction
import numpy as np


# ==============================================================================
# EXACT POLYNOMIAL ARITHMETIC OVER Q (fractions.Fraction) + STURM ROOT COUNTER
# ==============================================================================

def p_trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p

def p_add(a, b):
    n = max(len(a), len(b))
    out = [Fraction(0)] * n
    for i, c in enumerate(a):
        out[i] += c
    for i, c in enumerate(b):
        out[i] += c
    return p_trim(out)

def p_sub(a, b):
    n = max(len(a), len(b))
    out = [Fraction(0)] * n
    for i, c in enumerate(a):
        out[i] += c
    for i, c in enumerate(b):
        out[i] -= c
    return p_trim(out)

def p_mul(a, b):
    if not a or not b:
        return []
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        if ca == 0:
            continue
        for j, cb in enumerate(b):
            if cb == 0:
                continue
            out[i + j] += ca * cb
    return p_trim(out)

def p_scale(a, s):
    s = Fraction(s)
    if s == 0:
        return []
    return p_trim([c * s for c in a])

def p_pow(a, e):
    res = [Fraction(1)]
    base = p_trim(a)
    while e > 0:
        if e & 1:
            res = p_mul(res, base)
        base = p_mul(base, base)
        e >>= 1
    return res

def p_deriv(a):
    if len(a) <= 1:
        return []
    return p_trim([a[i] * i for i in range(1, len(a))])

def p_eval(a, x):
    x = Fraction(x)
    res = Fraction(0)
    for c in reversed(a):
        res = res * x + c
    return res

def p_divmod(a, b):
    a = p_trim(a)
    b = p_trim(b)
    assert b, "Polynomial division by zero"
    db = len(b) - 1
    lb = b[-1]
    q = [Fraction(0)] * max(0, len(a) - db)
    r = list(a)
    while len(r) - 1 >= db and r:
        shift = len(r) - 1 - db
        coef = r[-1] / lb
        q[shift] = coef
        for i in range(db + 1):
            r[shift + i] -= coef * b[i]
        r = p_trim(r)
    return p_trim(q), r

def p_gcd(a, b):
    a, b = p_trim(a), p_trim(b)
    while b:
        _, r = p_divmod(a, b)
        a, b = b, r
    if a:
        a = p_scale(a, Fraction(1) / a[-1])
    return a

def p_squarefree(a):
    a = p_trim(a)
    if not a:
        return []
    g = p_gcd(a, p_deriv(a))
    if len(g) <= 1:
        return a
    q, r = p_divmod(a, g)
    assert not r
    return q

def p_primitive_int(a):
    """Return primitive integer polynomial with positive leading coefficient."""
    a = p_trim(a)
    if not a:
        return []
    lcm_d = 1
    for c in a:
        lcm_d = math.lcm(lcm_d, c.denominator)
    ints = [int(c * lcm_d) for c in a]
    g = 0
    for v in ints:
        g = math.gcd(g, abs(v))
    ints = [v // g for v in ints]
    if ints[-1] < 0:
        ints = [-v for v in ints]
    return ints

def sturm_chain(p):
    sf = p_squarefree(p)
    if len(sf) <= 1:
        return [sf]
    chain = [sf, p_deriv(sf)]
    while len(chain[-1]) > 1:
        _, r = p_divmod(chain[-2], chain[-1])
        if not r:
            break
        # Normalize remainder by positive rational to keep numerators small
        r = p_scale(r, -Fraction(1))
        m = max(abs(c) for c in r)
        if m > 0:
            r = p_scale(r, Fraction(1) / m)
        chain.append(r)
    return chain

def sign_variations(vals):
    nz = [v for v in vals if v != 0]
    cnt = 0
    for i in range(len(nz) - 1):
        if (nz[i] > 0) != (nz[i + 1] > 0):
            cnt += 1
    return cnt

def sturm_count_half_open(p, lo, hi):
    """
    Exact count of distinct real roots of polynomial p in the half-open
    interval (lo, hi], using exact Sturm sequences over Q.
    Handles roots at lo or hi by factoring out (x - lo) and (x - hi) first.
    """
    lo, hi = Fraction(lo), Fraction(hi)
    assert lo < hi
    sf = p_squarefree(p)
    if len(sf) <= 1:
        return 0
    count = 0
    # Factor out (x - hi) if hi is a root (included in (lo, hi])
    if p_eval(sf, hi) == 0:
        count += 1
        sf, r = p_divmod(sf, [-hi, Fraction(1)])
        assert not r
    # Factor out (x - lo) if lo is a root (excluded from (lo, hi])
    if p_eval(sf, lo) == 0:
        sf, r = p_divmod(sf, [-lo, Fraction(1)])
        assert not r
    if len(sf) <= 1:
        return count
    chain = sturm_chain(sf)
    v_lo = sign_variations([p_eval(q, lo) for q in chain])
    v_hi = sign_variations([p_eval(q, hi) for q in chain])
    return count + (v_lo - v_hi)

def exact_bisect(p, lo, hi, tol=Fraction(1, 10**14)):
    """Exact rational bisection of a single simple root of p in (lo, hi)."""
    lo, hi = Fraction(lo), Fraction(hi)
    flo = p_eval(p, lo)
    fhi = p_eval(p, hi)
    assert flo * fhi < 0, f"No sign change on [{lo}, {hi}]"
    while hi - lo > tol:
        mid = (lo + hi) / 2
        fmid = p_eval(p, mid)
        if fmid == 0:
            return mid, mid
        if (flo > 0) == (fmid > 0):
            lo, flo = mid, fmid
        else:
            hi, fhi = mid, fmid
    return lo, hi


# ==============================================================================
# SHARED HELPER FUNCTIONS
# ==============================================================================

def G_fn(b):
    return b * (b + 6)

def d_fn(b):
    return 2 * b**2 + Fraction(4, 9) * b**3

def det2(u, v):
    return u[0] * v[1] - u[1] * v[0]

def E_ml_poly(m, l):
    """
    Exact polynomial 6 * E_{m,l}(k) in Q[k], where:
      n = m - 1, lam = l*(l+1), X = n^2 - k*lam, V = 1 + 2*k,
      6 E_{m,l}(k) = 3 X^4 + 12 k X^3 + (12 k^2 - 10 V n^2) X^2
                     + 4 V (2 - 3 k) n^2 X + V n^2 (3 V n^2 - 4).
    """
    n = m - 1
    lam = l * (l + 1)
    k = [Fraction(0), Fraction(1)]
    X = [Fraction(n * n), Fraction(-lam)]
    V = [Fraction(1), Fraction(2)]
    n2 = Fraction(n * n)

    t1 = p_scale(p_pow(X, 4), 3)
    t2 = p_mul(p_scale(k, 12), p_pow(X, 3))
    c3 = p_sub(p_scale(p_pow(k, 2), 12), p_scale(V, 10 * n2))
    t3 = p_mul(c3, p_pow(X, 2))
    c4 = p_mul(p_scale(V, 4 * n2), [Fraction(2), Fraction(-3)])
    t4 = p_mul(c4, X)
    c5 = p_sub(p_scale(V, 3 * n2), [Fraction(4)])
    t5 = p_mul(p_scale(V, n2), c5)
    return p_add(p_add(p_add(t1, t2), p_add(t3, t4)), t5)


# ==============================================================================
# SUITE 1: 4D TORIC KAHLER GEOMETRY & CORNER INDICIAL ALGEBRA
# ==============================================================================

def suite_1_geometry_and_indicial():
    print("\n=== SUITE 1: 4D Toric Kahler Master PDE & Corner Indicial Algebra ===")

    # 1.1 EXACT RATIONAL 4D Riemannian curvature check vs 8th-order Abreu master PDE:
    #     E_4D(g) = Delta_h( (1/2) Delta_h R + (2/3) R_{ab} R^{ab} - (1/3) R^2 ) + nabla^a (R_{ab} nabla^b R)
    #     vs E_Abr(g) = div(U grad Lambda + B U grad R),  Lambda = (1/2) div(U grad R) - (8/3) det B
    #     Using exact truncated bivariate Taylor jets in Q[[x, y]] through degree 6 (ZERO roundoff!).
    MAXD = 6
    def j_zero():
        return {}
    def j_const(c):
        c = Fraction(c)
        return {(0, 0): c} if c != 0 else {}
    def j_add(a, b, deg=MAXD):
        out = dict(a)
        for k, v in b.items():
            if k[0] + k[1] <= deg:
                nv = out.get(k, Fraction(0)) + v
                if nv == 0:
                    out.pop(k, None)
                else:
                    out[k] = nv
        return out
    def j_sub(a, b, deg=MAXD):
        out = dict(a)
        for k, v in b.items():
            if k[0] + k[1] <= deg:
                nv = out.get(k, Fraction(0)) - v
                if nv == 0:
                    out.pop(k, None)
                else:
                    out[k] = nv
        return out
    def j_scale(a, s):
        s = Fraction(s)
        if s == 0:
            return {}
        return {k: v * s for k, v in a.items()}
    def j_mul(a, b, deg=MAXD):
        out = {}
        for (i1, j1), v1 in a.items():
            for (i2, j2), v2 in b.items():
                if i1 + j1 + i2 + j2 <= deg:
                    key = (i1 + i2, j1 + j2)
                    out[key] = out.get(key, Fraction(0)) + v1 * v2
        return {k: v for k, v in out.items() if v != 0}
    def j_inv(a, deg=MAXD):
        a0 = a.get((0, 0), Fraction(0))
        assert a0 != 0
        inv0 = Fraction(1) / a0
        # 1 / (a0 * (1 + r)) = inv0 * sum (-r)^k
        r = {k: v * inv0 for k, v in a.items() if k != (0, 0) and k[0] + k[1] <= deg}
        res = j_const(1)
        term = j_const(1)
        for _ in range(1, deg + 1):
            term = j_scale(j_mul(term, r, deg), -1)
            if not term:
                break
            res = j_add(res, term, deg)
        return j_scale(res, inv0)
    def j_diff(a, axis):
        out = {}
        for (i, j), v in a.items():
            if axis == 0 and i > 0:
                out[(i - 1, j)] = v * i
            elif axis == 1 and j > 0:
                out[(i, j - 1)] = v * j
        return out
    def j_eval0(a):
        return a.get((0, 0), Fraction(0))

    # Non-symmetric strictly convex rational potential g(x, y) through degree 8
    # (Hessian H through degree 6, strictly positive definite at origin: H(0) = [[3, 1], [1, 2]])
    g_jet = {
        (2, 0): Fraction(3, 2), (1, 1): Fraction(1), (0, 2): Fraction(1),
        (3, 0): Fraction(1, 5), (2, 1): Fraction(-1, 3), (1, 2): Fraction(2, 7), (0, 3): Fraction(1, 4),
        (4, 0): Fraction(1, 7), (3, 1): Fraction(1, 6), (2, 2): Fraction(-1, 5), (1, 3): Fraction(1, 8), (0, 4): Fraction(1, 9),
        (5, 0): Fraction(-1, 11), (4, 1): Fraction(1, 9), (3, 2): Fraction(1, 7), (2, 3): Fraction(-1, 6), (1, 4): Fraction(1, 10), (0, 5): Fraction(1, 13),
        (6, 0): Fraction(1, 13), (5, 1): Fraction(-1, 12), (4, 2): Fraction(1, 11), (3, 3): Fraction(1, 8), (2, 4): Fraction(-1, 9), (1, 5): Fraction(1, 14), (0, 6): Fraction(1, 15),
        (7, 0): Fraction(1, 17), (6, 1): Fraction(1, 16), (5, 2): Fraction(-1, 15), (4, 3): Fraction(1, 14), (3, 4): Fraction(1, 13), (2, 5): Fraction(-1, 12), (1, 6): Fraction(1, 11), (0, 7): Fraction(1, 19),
        (8, 0): Fraction(-1, 19), (6, 2): Fraction(1, 17), (4, 4): Fraction(1, 13), (2, 6): Fraction(-1, 15), (0, 8): Fraction(1, 21),
    }
    H = [[j_diff(j_diff(g_jet, i), j) for j in range(2)] for i in range(2)]
    detH = j_sub(j_mul(H[0][0], H[1][1], 6), j_mul(H[0][1], H[1][0], 6), 6)
    inv_detH = j_inv(detH, 6)
    U = [
        [j_mul(H[1][1], inv_detH, 6), j_scale(j_mul(H[0][1], inv_detH, 6), -1)],
        [j_scale(j_mul(H[1][0], inv_detH, 6), -1), j_mul(H[0][0], inv_detH, 6)],
    ]

    # 4D block metric h4 = diag(H, U), hinv = diag(U, H) (det h4 = 1 identically!)
    h4 = [[j_zero() for _ in range(4)] for _ in range(4)]
    hinv = [[j_zero() for _ in range(4)] for _ in range(4)]
    for i in range(2):
        for j in range(2):
            h4[i][j] = H[i][j]
            h4[i+2][j+2] = U[i][j]
            hinv[i][j] = U[i][j]
            hinv[i+2][j+2] = H[i][j]

    # Direct 4D Christoffel symbols Gamma^c_{ab} (deg 5)
    dh4 = [[[j_diff(h4[a][b], mu) if mu < 2 else j_zero() for b in range(4)] for a in range(4)] for mu in range(4)]
    Gam = [[[j_zero() for _ in range(4)] for _ in range(4)] for _ in range(4)]
    for c in range(4):
        for a in range(4):
            for b in range(a, 4):
                acc = j_zero()
                for d in range(4):
                    if not hinv[c][d]:
                        continue
                    t = j_sub(j_add(dh4[a][b][d], dh4[b][a][d], 5), dh4[d][a][b], 5)
                    if t:
                        acc = j_add(acc, j_mul(hinv[c][d], t, 5), 5)
                acc = j_scale(acc, Fraction(1, 2))
                Gam[c][a][b] = acc
                Gam[c][b][a] = acc

    # Direct 4D Ricci tensor R_{ab} (deg 4)
    Ric = [[j_zero() for _ in range(4)] for _ in range(4)]
    for a in range(4):
        for b in range(a, 4):
            acc = j_zero()
            for c in range(4):
                if c < 2 and Gam[c][a][b]:
                    acc = j_add(acc, j_diff(Gam[c][a][b], c), 4)
                if b < 2 and Gam[c][a][c]:
                    acc = j_sub(acc, j_diff(Gam[c][a][c], b), 4)
                for d in range(4):
                    if Gam[c][c][d] and Gam[d][a][b]:
                        acc = j_add(acc, j_mul(Gam[c][c][d], Gam[d][a][b], 4), 4)
                    if Gam[c][b][d] and Gam[d][a][c]:
                        acc = j_sub(acc, j_mul(Gam[c][b][d], Gam[d][a][c], 4), 4)
            Ric[a][b] = acc
            Ric[b][a] = acc

    # Direct 4D scalar R, R^{ab}, R_{ab} R^{ab} (deg 4)
    R_4d = j_zero()
    for a in range(4):
        for b in range(4):
            if hinv[a][b] and Ric[a][b]:
                R_4d = j_add(R_4d, j_mul(hinv[a][b], Ric[a][b], 4), 4)
    Ric_up = [[j_zero() for _ in range(4)] for _ in range(4)]
    for a in range(4):
        for b in range(4):
            acc = j_zero()
            for c in range(4):
                for d in range(4):
                    if hinv[a][c] and hinv[b][d] and Ric[c][d]:
                        acc = j_add(acc, j_mul(j_mul(hinv[a][c], hinv[b][d], 4), Ric[c][d], 4), 4)
            Ric_up[a][b] = acc
    Ric2_4d = j_zero()
    for a in range(4):
        for b in range(4):
            if Ric[a][b] and Ric_up[a][b]:
                Ric2_4d = j_add(Ric2_4d, j_mul(Ric[a][b], Ric_up[a][b], 4), 4)

    def lap4(f, deg):
        # For toric scalar f, Delta_h f = d_i (h^{ij} d_j f) since sqrt(det h4) = 1
        out = j_zero()
        for i in range(2):
            flux_i = j_zero()
            for j in range(2):
                flux_i = j_add(flux_i, j_mul(hinv[i][j], j_diff(f, j), deg + 1), deg + 1)
            out = j_add(out, j_diff(flux_i, i), deg)
        return out

    # Direct 4D master PDE: Delta_h((1/2) Delta_h R + (2/3) Ric^2 - (1/3) R^2) + nabla^a(R_{ab} nabla^b R)
    lam_4d = j_add(
        j_scale(lap4(R_4d, 2), Fraction(1, 2)),
        j_sub(j_scale(Ric2_4d, Fraction(2, 3)), j_scale(j_mul(R_4d, R_4d, 2), Fraction(1, 3)), 2),
        2,
    )
    termA_4d = lap4(lam_4d, 0)
    # nabla^a (R_{ab} nabla^b R) = d_i (R^{ij} d_j R) since sqrt(det h4)=1 and R is toric
    termB_4d = j_zero()
    for i in range(2):
        fl = j_zero()
        for j in range(2):
            fl = j_add(fl, j_mul(Ric_up[i][j], j_diff(R_4d, j), 1), 1)
        termB_4d = j_add(termB_4d, j_diff(fl, i), 0)
    E_4d_0 = j_eval0(j_add(termA_4d, termB_4d, 0))

    # Abreu master PDE: p_i = -(1/2) d_j U_{ij}, B_{ij} = d_j p_i, R = 2 tr B,
    #                   Lambda = (1/2) div(U grad R) - (8/3) det B, E = div(U grad Lambda + B U grad R)
    p_ab = [j_scale(j_add(j_diff(U[i][0], 0), j_diff(U[i][1], 1), 5), Fraction(-1, 2)) for i in range(2)]
    B_ab = [[j_diff(p_ab[i], j) for j in range(2)] for i in range(2)]
    R_ab = j_scale(j_add(B_ab[0][0], B_ab[1][1], 4), 2)
    assert R_4d == R_ab, "Exact 4D scalar curvature != 2 tr B!"
    detB = j_sub(j_mul(B_ab[0][0], B_ab[1][1], 4), j_mul(B_ab[0][1], B_ab[1][0], 4), 4)
    lam_ab = j_sub(j_scale(lap4(R_ab, 2), Fraction(1, 2)), j_scale(detB, Fraction(8, 3)), 2)
    assert lam_4d == lam_ab, "Exact 4D Lambda != (1/2) div(U grad R) - (8/3) det B!"
    # Check Ric_up[:2,:2] == B U
    for i in range(2):
        for j in range(2):
            BU_ij = j_add(j_mul(B_ab[i][0], U[0][j], 4), j_mul(B_ab[i][1], U[1][j], 4), 4)
            assert Ric_up[i][j] == BU_ij, f"Exact R^{i}{j} != (BU)_{i}{j}!"
    E_ab_flux = [j_zero(), j_zero()]
    for i in range(2):
        for j in range(2):
            E_ab_flux[i] = j_add(E_ab_flux[i], j_mul(U[i][j], j_diff(lam_ab, j), 1), 1)
            BU_ij = j_add(j_mul(B_ab[i][0], U[0][j], 1), j_mul(B_ab[i][1], U[1][j], 1), 1)
            E_ab_flux[i] = j_add(E_ab_flux[i], j_mul(BU_ij, j_diff(R_ab, j), 1), 1)
    E_ab_0 = j_eval0(j_add(j_diff(E_ab_flux[0], 0), j_diff(E_ab_flux[1], 1), 0))
    assert E_4d_0 == E_ab_0 and E_4d_0 != 0
    print(f"  [PASS] EXACT rational 4D Riemannian vs 8th-order Abreu PDE on generic deg-8 jet: "
          f"E_4D(0) == E_Abreu(0) == {float(E_4d_0):.6f} (exact difference = 0 over Q!)")

    # 1.2 Direct exact rational check that linearizing the 8th-order Abreu PDE around
    #     the equal-parameter cone U_0 = [[r, w], [w, (1-k)w^2/r + k r]] on u = r^m P_l(w/r)
    #     gives E'_{g_0}[r^m P_l(z)] == r^{m-4} E_{m,l}(k) P_l(z) EXACTLY over Q!
    def d_add(A, B, deg=MAXD):
        return (j_add(A[0], B[0], deg), j_add(A[1], B[1], deg))
    def d_sub(A, B, deg=MAXD):
        return (j_sub(A[0], B[0], deg), j_sub(A[1], B[1], deg))
    def d_scale(A, s):
        return (j_scale(A[0], s), j_scale(A[1], s))
    def d_mul(A, B, deg=MAXD):
        return (j_mul(A[0], B[0], deg), j_add(j_mul(A[0], B[1], deg), j_mul(A[1], B[0], deg), deg))
    def d_diff(A, ax):
        return (j_diff(A[0], ax), j_diff(A[1], ax))
    def matmul_j(A, B, deg=6):
        return [[j_add(j_mul(A[i][0], B[0][j], deg), j_mul(A[i][1], B[1][j], deg), deg) for j in range(2)] for i in range(2)]

    # Build Legendre polynomials P_0..P_4 in Q[z]
    Pl_list = [[Fraction(1)], [Fraction(0), Fraction(1)]]
    for n_ in range(1, 4):
        t1 = p_scale(p_mul([Fraction(0), Fraction(1)], Pl_list[-1]), 2 * n_ + 1)
        t2 = p_scale(Pl_list[-2], n_)
        Pl_list.append(p_scale(p_sub(t1, t2), Fraction(1, n_ + 1)))

    r0_t, w0_t = Fraction(2), Fraction(1)
    r_j = {(0, 0): r0_t, (1, 0): Fraction(1)}
    w_j = {(0, 0): w0_t, (0, 1): Fraction(1)}
    inv_r = j_inv(r_j, 6)
    lin_checks = 0
    for k_t in [Fraction(1, 3), Fraction(2, 5)]:
        U0 = [
            [r_j, w_j],
            [w_j, j_add(j_scale(j_mul(j_mul(w_j, w_j, 6), inv_r, 6), 1 - k_t), j_scale(r_j, k_t), 6)],
        ]
        for m in range(2, 6):
            for l in range(0, m):
                u_j = {}
                for jd, coef in enumerate(Pl_list[l]):
                    if coef == 0:
                        continue
                    term = {(0, 0): coef}
                    for _ in range(jd):
                        term = j_mul(term, w_j, 8)
                    for _ in range(m - jd):
                        term = j_mul(term, r_j, 8)
                    u_j = j_add(u_j, term, 8)
                Hu = [[j_diff(j_diff(u_j, i), j) for j in range(2)] for i in range(2)]
                U1 = matmul_j(matmul_j(U0, Hu, 6), U0, 6)
                Ud = [[(U0[i][j], j_scale(U1[i][j], -1)) for j in range(2)] for i in range(2)]
                pd = [d_scale(d_add(d_diff(Ud[i][0], 0), d_diff(Ud[i][1], 1), 5), Fraction(-1, 2)) for i in range(2)]
                Bd = [[d_diff(pd[i], j) for j in range(2)] for i in range(2)]
                Rd = d_scale(d_add(Bd[0][0], Bd[1][1], 4), 2)
                def div_Ud_grad(f, deg):
                    fl = [d_add(d_mul(Ud[i][0], d_diff(f, 0), deg + 1), d_mul(Ud[i][1], d_diff(f, 1), deg + 1), deg + 1)
                          for i in range(2)]
                    return d_add(d_diff(fl[0], 0), d_diff(fl[1], 1), deg)
                detBd = d_sub(d_mul(Bd[0][0], Bd[1][1], 4), d_mul(Bd[0][1], Bd[1][0], 4), 4)
                Lamd = d_sub(d_scale(div_Ud_grad(Rd, 2), Fraction(1, 2)), d_scale(detBd, Fraction(8, 3)), 2)
                flx = []
                for i in range(2):
                    f1 = d_add(d_mul(Ud[i][0], d_diff(Lamd, 0), 1), d_mul(Ud[i][1], d_diff(Lamd, 1), 1), 1)
                    BUgR = ({}, {})
                    for j in range(2):
                        BUij = d_add(d_mul(Bd[i][0], Ud[0][j], 1), d_mul(Bd[i][1], Ud[1][j], 1), 1)
                        BUgR = d_add(BUgR, d_mul(BUij, d_diff(Rd, j), 1), 1)
                    flx.append(d_add(f1, BUgR, 1))
                E_dual = d_add(d_diff(flx[0], 0), d_diff(flx[1], 1), 0)
                assert j_eval0(E_dual[0]) == 0
                pred = (r0_t**(m - 4)) * (p_eval(E_ml_poly(m, l), k_t) / 6) * p_eval(Pl_list[l], w0_t / r0_t)
                assert j_eval0(E_dual[1]) == pred, f"Linearized PDE mismatch at k={k_t}, m={m}, l={l}"
                lin_checks += 1
    print(f"  [PASS] Direct exact linearization of 8th-order Abreu PDE matches E_{{m,l}}(k) on all {lin_checks} (k,m,l) tests over Q")

    # Check low exact factorizations used in proofs:
    e21 = E_ml_poly(2, 1)
    # 6 E_{2,1} = 32 k^2 (1 - k)
    assert e21 == [Fraction(0), Fraction(0), Fraction(32), Fraction(-32)]
    e31 = E_ml_poly(3, 1)
    # 6 E_{3,1} = 32 (1 - k) (4 k^2 - 30 k + 9)
    assert e31 == p_scale(p_mul([Fraction(1), Fraction(-1)], [Fraction(9), Fraction(-30), Fraction(4)]), 32)
    e43 = E_ml_poly(4, 3)
    # 6 E_{4,3} = 576 (1 - k) (23 - 135 k + 213 k^2 - 75 k^3)
    assert e43 == p_scale(p_mul([Fraction(1), Fraction(-1)], [Fraction(23), Fraction(-135), Fraction(213), Fraction(-75)]), 576)
    e32 = E_ml_poly(3, 2)
    # 6 E_{3,2} = 288 (1 - k) (1 - 10 k + 22 k^2 - 6 k^3)
    assert e32 == p_scale(p_mul([Fraction(1), Fraction(-1)], [Fraction(1), Fraction(-10), Fraction(22), Fraction(-6)]), 288)
    # Check E_{m,0} = m^2 (m-2)^2 (m-1)^2 (3(m-1)^2 - 4 - 8k) / 6 for m = 2..7
    for m in range(2, 8):
        lhs = E_ml_poly(m, 0)
        rhs = p_scale([Fraction(3*(m-1)**2 - 4), Fraction(-8)], (m*(m-2)*(m-1))**2)
        assert lhs == rhs
    # Check E_{10,9}: verify primitive cubic factor 1912 - 6828 k + 7869 k^2 - 2904 k^3 divides 6 E_{10,9}(k)
    e109 = E_ml_poly(10, 9)
    fac109 = [Fraction(1912), Fraction(-6828), Fraction(7869), Fraction(-2904)]
    q109, r109 = p_divmod(e109, fac109)
    assert not r109, "Primitive cubic factor failed to divide E_{10,9}"
    # Check q109 is just c * (1 - k)
    q109_2, r109_2 = p_divmod(q109, [Fraction(1), Fraction(-1)])
    assert not r109_2 and len(q109_2) == 1
    print("  [PASS] Exact rational factorizations of E_{2,1}, E_{3,1}, E_{4,3}, E_{3,2}, E_{10,9}, and E_{m,0}")

    # 1.3 Independent verification of the nonlinear top-degree resultant certificate P(m) mod 7
    #     from the 2x2 matrix series (7)-(8), proving deg(p_m) <= m - 1 for all m >= 2.
    #     We evaluate the Sylvester resultant of 6*e_1/C and 3*e_2/(2C) in k at integer m = 2..30
    #     and interpolate/check P(m) mod 7 at m = 0..6!
    def top_degree_polys(m_val):
        """Return (6*e1/C, 3*e2/(2C)) as polynomials in Q[k] for integer m_val >= 2."""
        m = Fraction(m_val)
        # Matrix polynomial entries in Q[k]
        # A = [[1, 1], [1, 1-k]], H1 = [[0, 0], [0, m(m-1)]]
        Z = []
        ONE = [Fraction(1)]
        OMK = [Fraction(1), Fraction(-1)]
        mm1 = m * (m - 1)
        A = [[ONE, ONE], [ONE, OMK]]
        H1 = [[Z, Z], [Z, [mm1]]]

        def mat_mul_p(X, Y):
            return [[p_add(p_mul(X[i][0], Y[0][j]), p_mul(X[i][1], Y[1][j])) for j in range(2)] for i in range(2)]
        def mat_neg_p(X):
            return [[p_scale(X[i][j], -1) for j in range(2)] for i in range(2)]

        C0 = A
        C1 = mat_neg_p(mat_mul_p(A, mat_mul_p(H1, A)))
        C2 = mat_mul_p(A, mat_mul_p(H1, mat_mul_p(A, mat_mul_p(H1, A))))
        Cs = [C0, C1, C2]

        def b_vec(h, j):
            return [Fraction(-h - j), Fraction(j) * m]

        p_list, B_list, S_list = [], [], []
        for j in range(3):
            bj = b_vec(1, j)
            b1 = [bj[0] + 1, bj[1] + 1]
            # p_j = -1/2 * (C_j * (b_{1,j} + 1) + diagvec(C_j))
            pj = []
            for i in range(2):
                v = p_add(p_scale(Cs[j][i][0], b1[0]), p_scale(Cs[j][i][1], b1[1]))
                v = p_add(v, Cs[j][i][i])
                pj.append(p_scale(v, Fraction(-1, 2)))
            p_list.append(pj)
            # B_j = p_j b_{1,j}^T + diag(p_j)
            Bj = [[p_scale(pj[i], bj[col]) for col in range(2)] for i in range(2)]
            Bj[0][0] = p_add(Bj[0][0], pj[0])
            Bj[1][1] = p_add(Bj[1][1], pj[1])
            B_list.append(Bj)
            S_list.append(p_scale(p_add(Bj[0][0], Bj[1][1]), 2))

        def Q_op(h, f_list):
            out = []
            for j in range(3):
                vec = [Z, Z]
                for i in range(j + 1):
                    b_rem = b_vec(h, j - i)
                    for row in range(2):
                        tmp = p_add(p_scale(Cs[i][row][0], b_rem[0]), p_scale(Cs[i][row][1], b_rem[1]))
                        vec[row] = p_add(vec[row], p_mul(tmp, f_list[j - i]))
                out.append(vec)
            return out

        def D_op(h, v_list):
            out = []
            for j in range(3):
                bj = b_vec(h, j)
                out.append(p_add(p_scale(v_list[j][0], bj[0] + 1), p_scale(v_list[j][1], bj[1] + 1)))
            return out

        Q1S = Q_op(1, S_list)
        D2Q1S = D_op(2, Q1S)
        # det(sum B_j Y^j) truncated to order 2
        detB = []
        for j in range(3):
            acc = Z
            for i in range(j + 1):
                acc = p_add(acc, p_sub(p_mul(B_list[i][0][0], B_list[j-i][1][1]),
                                       p_mul(B_list[i][0][1], B_list[j-i][1][0])))
            detB.append(acc)
        L_list = [p_sub(p_scale(D2Q1S[j], Fraction(1, 2)), p_scale(detB[j], Fraction(8, 3))) for j in range(3)]
        Q2L = Q_op(2, L_list)
        # B * Q1S convolution
        BQ1S = []
        for j in range(3):
            vec = [Z, Z]
            for i in range(j + 1):
                for row in range(2):
                    vec[row] = p_add(vec[row], p_add(p_mul(B_list[i][row][0], Q1S[j-i][0]),
                                                     p_mul(B_list[i][row][1], Q1S[j-i][1])))
            BQ1S.append(vec)
        tot_flux = [[p_add(Q2L[j][row], BQ1S[j][row]) for row in range(2)] for j in range(3)]
        e0, e1, e2 = D_op(3, tot_flux)
        assert not e0
        # Divide by C = m^2 (m-1)^2 (k - 1)
        C_poly = p_scale([Fraction(-1), Fraction(1)], (m * (m - 1))**2)
        f1, r1 = p_divmod(p_scale(e1, 6), C_poly)
        f2, r2 = p_divmod(p_scale(e2, Fraction(3, 2)), C_poly)
        assert not r1 and not r2
        return f1, f2

    def sylvester_resultant(f, g):
        """Exact Sylvester resultant of polynomials f, g in Q[k] using Bareiss determinant."""
        df, dg = len(f) - 1, len(g) - 1
        n = df + dg
        M = [[Fraction(0)] * n for _ in range(n)]
        for i in range(dg):
            for j in range(df + 1):
                M[i][i + j] = f[df - j]
        for i in range(df):
            for j in range(dg + 1):
                M[dg + i][i + j] = g[dg - j]
        # Exact Gaussian elimination over Q
        det = Fraction(1)
        for col in range(n):
            piv = None
            for r in range(col, n):
                if M[r][col] != 0:
                    piv = r
                    break
            if piv is None:
                return Fraction(0)
            if piv != col:
                M[col], M[piv] = M[piv], M[col]
                det = -det
            det *= M[col][col]
            pv = M[col][col]
            for r in range(col + 1, n):
                if M[r][col] != 0:
                    fac = M[r][col] / pv
                    for c in range(col + 1, n):
                        M[r][c] -= fac * M[col][c]
        return det

    # Interpolate R(m) / (m+1)^2 (degree 20 polynomial in m) from 21 integer samples m = 2..22
    xs = [Fraction(m) for m in range(2, 23)]
    ys = []
    for m_val in range(2, 23):
        f1, f2 = top_degree_polys(m_val)
        res = sylvester_resultant(f1, f2)
        ys.append(res / Fraction((m_val + 1)**2))
    # Verify degree 20 by checking m=23 matches Lagrange interpolation!
    def lagrange_eval(xs_, ys_, x0_):
        tot = Fraction(0)
        for i in range(len(xs_)):
            num, den = Fraction(1), Fraction(1)
            for j in range(len(xs_)):
                if i != j:
                    num *= (x0_ - xs_[j])
                    den *= (xs_[i] - xs_[j])
            tot += ys_[i] * num / den
        return tot
    f1_23, f2_23 = top_degree_polys(23)
    res_23 = sylvester_resultant(f1_23, f2_23) / Fraction(24**2)
    assert lagrange_eval(xs, ys, Fraction(23)) == res_23, "Resultant degree > 20!"
    # Reconstruct polynomial P(m) in monomial basis via Newton divided differences
    dd = list(ys)
    for k in range(1, len(xs)):
        for i in range(len(xs) - 1, k - 1, -1):
            dd[i] = (dd[i] - dd[i - 1]) / (xs[i] - xs[i - k])
    P_poly = []
    basis = [Fraction(1)]
    for k in range(len(xs)):
        P_poly = p_add(P_poly, p_scale(basis, dd[k]))
        basis = p_mul(basis, [-xs[k], Fraction(1)])
    P_int = p_primitive_int(P_poly)
    assert len(P_int) == 21, f"Expected deg 20, got {len(P_int)-1}"
    mod7 = tuple(sum(c * (r**i) for i, c in enumerate(P_int)) % 7 for r in range(7))
    assert mod7 == (5, 1, 3, 1, 3, 3, 3), f"Unexpected P(m) mod 7: {mod7}"
    assert all(v != 0 for v in mod7)
    print(f"  [PASS] Top-degree resultant P_20(m): deg=20, P(0..6) mod 7 = {mod7} (no integer roots => deg p_m <= m-1)")


# ==============================================================================
# SUITE 2: GENERAL N-ROD MULTI-HORIZON STOKES FORMULAS & UNIVERSAL Q_T' IDENTITY
# ==============================================================================

def compute_Nrod_charges(vecs, h_indices, b_vals):
    """Exact Stokes computation for any convex N-rod diagram over Q."""
    N = len(vecs)
    p = []
    q_list = []
    for j in range(N - 1):
        a1, b1 = vecs[j]
        a2, b2 = vecs[j + 1]
        qj = det2(vecs[j], vecs[j + 1])
        q_list.append(qj)
        s1, s2 = a1 + b1 - 1, a2 + b2 - 1
        p.append((Fraction(b2 * s1 - b1 * s2, qj), Fraction(-a2 * s1 + a1 * s2, qj)))

    Q_T = Fraction(0)
    LT1 = Fraction(0)
    LT2 = Fraction(0)
    for j in range(N - 2):
        area2 = p[j][0] * p[j + 1][1] - p[j][1] * p[j + 1][0]
        Q_T += 2 * area2
        LT1 += Fraction(4, 9) * area2 * (p[j][0] + p[j + 1][0])
        LT2 += Fraction(4, 9) * area2 * (p[j][1] + p[j + 1][1])

    Q, L1, L2 = Q_T, LT1, LT2
    for j in h_indices:
        bj = b_vals[j]
        qj = q_list[j]
        a1, b1 = vecs[j]
        a2, b2 = vecs[j + 1]
        Gj = G_fn(bj)
        dj = d_fn(bj)
        Q += Gj / qj
        L1 += -Fraction(b2 - b1, qj**2) * dj + Fraction(2, 3) * p[j][0] * Gj / qj
        L2 += -Fraction(a1 - a2, qj**2) * dj + Fraction(2, 3) * p[j][1] * Gj / qj
    return Q_T, LT1, LT2, Q, L1, L2

def compute_QT_universal_formula(vecs):
    """Our universal closed-form magnetic-plane area identity for arbitrary N >= 3."""
    N = len(vecs)
    q = [det2(vecs[j], vecs[j + 1]) for j in range(N - 1)]
    a1, b1 = vecs[1]
    aL, bL = vecs[N - 2]
    term = Fraction(1 - a1 - b1, b1) + Fraction(1 - aL - bL, aL)
    for j in range(1, N - 1):
        term += Fraction(1, q[j - 1]) + Fraction(1, q[j]) - Fraction(det2(vecs[j - 1], vecs[j + 1]), q[j - 1] * q[j])
    return 2 * term

def suite_2_stokes_and_QT():
    print("\n=== SUITE 2: General N-Rod Multi-Horizon Stokes Identities & Universal Q_T' ===")

    # 2.1 Exact verification of CCLP equal-parameter reference charges & Fefferman-Graham BPS relation
    #     Using LNO / #8890 eq. (14) and Fefferman-Graham expansion at l=1, s=4:
    #       Q_R' = (1-k)(5k+1)/k^2 = G(b) where b = (1-k)/k
    #       L_R' = -(2/9) b^2 (2b + 9) = -d(b)
    #       M_R' = 16 pi G_5 E / (sqrt(3) S) = 2(1-k)(31k^2+19k+4)/(9k^3) = 2 Q_R' - 2 L_R'
    for k_val in [Fraction(1, 2), Fraction(1, 3), Fraction(2, 7), Fraction(3, 5)]:
        b = Fraction(1) / k_val - 1
        QR = (1 - k_val) * (5 * k_val + 1) / k_val**2
        LR = -Fraction(2, 9) * (1 - k_val)**2 * (7 * k_val + 2) / k_val**3
        assert QR == G_fn(b) and LR == -d_fn(b)
        # Direct asymptotic expansion of g(T,T) and g^{RR} in eq. (11), s=4, l=1:
        # h0 = (1-k)/12, R^2 = 4(r+h0)/k => r = (k/4) R^2 - h0.
        # Compute Laurent coefficients mu (coeff of R^{-2} in g(T,T)) and b_fg (coeff of R^{-2} in g^{RR})
        # analytically in Q(k):
        # g^{RR} = r^2(1+4r)/(k(r+h0)^2) = (k/4 R^2 - h0)^2 (1 + k R^2 - 4 h0) / (k * (k/4)^2 R^4)
        #        = (1 - 4 h0 / (k R^2))^2 (k R^2 + 1 - 4 h0) / k
        #        = (1 - 8 h0/(k R^2) + 16 h0^2/(k^2 R^4)) (R^2 + (1 - 4 h0)/k)
        # Coeff of R^2: 1. Coeff of R^0: (1 - 4h0)/k - 8h0/k = (1 - 12h0)/k = 1 (since 12h0 = 1-k)!
        # Coeff of R^{-2}: b_fg = 16 h0^2 / k^2 - 8 h0 (1 - 4 h0) / k^2 = (48 h0^2 - 8 h0) / k^2!
        h0 = (1 - k_val) / 12
        b_fg = (48 * h0**2 - 8 * h0) / k_val**2
        # For g(T, T) = -f^2 (1 + 2W/k)^2 + 4 V_r / (k^2 f), where f^{-1} = 1 + (1-k)/(12r) = 1 + h0/r = (r+h0)/r,
        # V_r = r(1+4r), W = 2 r + (1-k)/2 + (1-k)^2/(48r) = 2r + 6 h0 + 3 h0^2 / r.
        # Express in u = 1 / R^2 (with r = k/(4u) - h0, r+h0 = k/(4u)):
        # Evaluate via exact polynomial series in u up to u^2!
        # Let f_s = r/(r+h0) = 1 - (4 h0 / k) u.
        # Let X = 1 + 2W/k = (1/u) + (1 + 12 h0/k) + (6 h0^2 / k) / r? Wait: 2W/k = (4/k)r + 12h0/k + (6 h0^2/k)/r.
        # So f * (1 + 2W/k) = (r + (4/k) r^2 + (12 h0/k) r + 6 h0^2/k) / (r + h0)
        #   = [ (4/k) r^2 + (1 + 12h0/k) r + 6 h0^2/k ] / (k / (4u))!
        # Substitute r = k/(4u) - h0 into numerator:
        #   (4/k)(k^2/(16 u^2) - k h0/(2u) + h0^2) + (1 + 12h0/k)(k/(4u) - h0) + 6 h0^2/k
        #   = (k/4) u^{-2} + (k/4 + h0) u^{-1} + (-h0 - 2 h0^2/k).
        # Divide by k/(4u) => f*(1 + 2W/k) = u^{-1} + (1 + 4 h0/k) + (-4 h0/k - 8 h0^2/k^2) u!
        c0 = 1 + 4 * h0 / k_val
        c1 = -4 * h0 / k_val - 8 * h0**2 / k_val**2
        # Square of f*(1 + 2W/k): coeff of u^1 is 2*c0*c1 + 0? Wait: (u^{-1} + c0 + c1 u)^2
        #   = u^{-2} + 2 c0 u^{-1} + (c0^2 + 2 c1) + 2 c0 c1 u + O(u^2)!
        sq_u1 = 2 * c0 * c1
        # Second term: 4 V_r / (k^2 f) = (4/k^2) r(1+4r)(r+h0)/r = (4/k^2)(1+4r)(r+h0)
        #   = (4/k^2)(1 + k/u - 4 h0)(k/(4u)) = u^{-2} + ((1 - 4 h0)/k) u^{-1} (ZERO coeff of u^1!)
        mu = -sq_u1
        # 16 pi G_5 E = 8 pi^2 (mu + b_fg/4); divide by sqrt(3) * S = pi^2 / 3 => M_R' = 24 * (mu + b_fg/4)
        MR_fg = 24 * (mu + b_fg / 4)
        MR_bps = 2 * QR - 2 * LR
        assert MR_fg == MR_bps, f"BPS mismatch at k={k_val}: FG={MR_fg}, BPS={MR_bps}"
    print("  [PASS] CCLP equal-parameter fluxes (Q_R', L_R') and Fefferman-Graham BPS identity M' = 2Q' - 2L'")

    # 2.2 Direct 2D numerical quadrature test of N-rod multi-horizon Stokes formulas!
    #     For a polygon in the magnetic plane with rod lines v_j . Psi = s_j (in units c=1)
    #     and curved smooth horizon arcs replacing virtual vertices p_j for j in H,
    #     construct an explicit smooth map (u, v) -> Psi(u, v) on each triangulated/curved sector
    #     and integrate K0' * dPsi1 ^ dPsi2 and (8/3) * Psi_i * dPsi1 ^ dPsi2 directly via
    #     2D Gauss-Legendre quadrature, verifying exact match with compute_Nrod_charges!
    gl_x, gl_w = np.polynomial.legendre.leggauss(24)
    # Map [-1, 1] -> [0, 1]
    u_pts = 0.5 * (gl_x + 1.0)
    u_wts = 0.5 * gl_w

    def quad_magnetic_region(vecs, h_indices, h_amps):
        """
        Compute I_Q = 4 * int_D dPsi1 ^ dPsi2 and I_L = (8/3) * int_D Psi dPsi1 ^ dPsi2
        by direct 2D Gauss-Legendre quadrature over the star-shaped magnetic image D
        whose boundary consists of:
          - straight rod segments along v_j . Psi = s_j,
          - at each horizon corner j in h_indices, a smooth horizon arc
            Psi(z) = p_j + M_j^{-1} Psi_R(z)  (z in [-1, 1])
            where Psi_R(z) = (h_j (1 - z), h_j (1 + z)) for an equal-parameter CCLP arc!
            (Check: on rod 0 of reference, Psi_{R,1} = 0 at z=+1 -> Psi_R(+1) = (0, 2 h_j);
             on rod 1 of reference, Psi_{R,2} = 0 at z=-1 -> Psi_R(-1) = (2 h_j, 0)!
             Signed area of reference loop (0,0)->(0,2h)->(2h,0)->(0,0) is -2 h^2,
             centroid is (2h/3, 2h/3)! Wait: let's add a nonlinear bump sin(pi*(z+1)/2)
             along the diagonal to test CURVED horizon arcs too!)
        Actually, let's test BOTH the exact straight CCLP horizon arc AND a general curved
        arc Psi_R(z) = (h_j*(1-z) + eps*(1-z^2), h_j*(1+z) + eps*(1-z^2))!
        """
        N = len(vecs)
        p = []
        Ms = []
        for j in range(N - 1):
            a1, b1 = vecs[j]
            a2, b2 = vecs[j + 1]
            qj = det2(vecs[j], vecs[j + 1])
            s1, s2 = a1 + b1 - 1, a2 + b2 - 1
            p.append(np.array([(b2*s1 - b1*s2)/qj, (-a2*s1 + a1*s2)/qj], dtype=float))
            Ms.append(np.array([[a1, b1], [a2, b2]], dtype=float))

        # Build explicit piecewise smooth boundary curve gamma(t) from (0,0) around rods & horizon arcs back to (0,0)
        # Orientation: (0,0) -> near p_0 -> [arc 0 if 0 in H] -> near p_1 -> ... -> p_{N-2} -> (0,0)
        # Star-triangulate from origin (0,0): for any boundary segment gamma(s), s in [0,1],
        # map (r, s) in [0,1]^2 -> r * gamma(s) has Jacobian det = r * det(gamma(s), gamma'(s))!
        # Wait: check orientation sign! For gamma(s) from p_0=(0,1) to p_1=(q,0):
        # det(gamma, gamma') = 0*(0-1) - 1*(q-0) = -q!
        # int_0^1 r dr * (-q) = -q/2 = signed area!
        # And int_0^1 int_0^1 (r * gamma(s)) * r * det(gamma, gamma') dr ds = (1/3) int_0^1 gamma(s) det(gamma, gamma') ds!
        # Let's evaluate via FULL 2D quadrature over (r, s) in [0, 1]^2 (NOT reducing to 1D!) so we directly
        # integrate dPsi1 ^ dPsi2 and Psi_i dPsi1 ^ dPsi2 over the 2D domain!
        def integrate_segment(seg_fn, seg_deriv):
            IQ = 0.0
            IL = np.zeros(2)
            for ir, r in enumerate(u_pts):
                wr = u_wts[ir]
                for is_, s in enumerate(u_pts):
                    ws = u_wts[is_]
                    g = seg_fn(s)
                    gp = seg_deriv(s)
                    # Map F(r, s) = r * g(s) => dF/dr = g(s), dF/ds = r * g'(s)
                    jac = r * (g[0] * gp[1] - g[1] * gp[0])
                    w = wr * ws
                    IQ += 4.0 * w * jac
                    IL += (8.0 / 3.0) * w * (r * g) * jac
            return IQ, IL

        # Assemble exact segments in order around boundary:
        # At corner j in H: reference arc runs from Psi_R(+1) = (0, 2h) (on rod j) to Psi_R(-1) = (2h, 0) (on rod j+1)
        # With s in [0,1], z = 1 - 2s: Psi_R(s) = (2 h s, 2 h (1 - s)) + eps * 4 s (1 - s) * (1, 1).
        # Wait: check which direction the reference arc adds to the polygon!
        # Reference black hole has rods (1,0) and (0,1), vertex (0,0), outer boundary (0,0)->(0,2h)->(2h,0)->(0,0)?
        # Wait: for CCLP, Q_R > 0 while Q_T < 0!
        # Look at #8890 L852 & L872:
        #   - Polygon (0,0)->p_0->p_1->(0,0) has negative area (-q/2) -> Q_T = -2q < 0.
        #   - Replacing vertex p_j by arc from (on rod j) to (on rod j+1) SUBTRACTS the triangle
        #     (p_j -> p_j + M_j^{-1}(0,2h) -> p_j + M_j^{-1}(2h,0) -> p_j) which has NEGATIVE area -2h^2/q_j,
        #     so removing it ADDS +2h^2/q_j (positive Q_R/q_j)!
        #   - Let's check exact coordinates of endpoints!
        #     Rod j is v_j . Psi = s_j. Point p_j + M_j^{-1}(0, 2h) satisfies:
        #       v_j . (p_j + M_j^{-1}(0, 2h)) = s_j + 0 = s_j (ON ROD j!),
        #       v_{j+1} . (p_j + M_j^{-1}(0, 2h)) = s_{j+1} + 2h!
        #     Point p_j + M_j^{-1}(2h, 0) satisfies:
        #       v_j . (...) = s_j + 2h,
        #       v_{j+1} . (...) = s_{j+1} + 0 = s_{j+1} (ON ROD j+1!).
        #   YES!! So going along rod j from previous point to p_j + M_j^{-1}(0, 2h),
        #   then along the horizon arc from M_j^{-1}(0, 2h) to M_j^{-1}(2h, 0),
        #   then along rod j+1 from p_j + M_j^{-1}(2h, 0) to the next corner!
        IQ_tot = 0.0
        IL_tot = np.zeros(2)
        # Track the entry and exit points at each corner j = 0..N-2
        corners_in = []
        corners_out = []
        arc_data = {}
        for j in range(N - 1):
            if j in h_indices:
                h_j, eps_j = h_amps[j]
                Minv = np.linalg.inv(Ms[j])
                pt_in = p[j] + Minv @ np.array([0.0, 2.0 * h_j])
                pt_out = p[j] + Minv @ np.array([2.0 * h_j, 0.0])
                corners_in.append(pt_in)
                corners_out.append(pt_out)
                arc_data[j] = (p[j], Minv, h_j, eps_j)
            else:
                corners_in.append(p[j])
                corners_out.append(p[j])

        # Segment from (0,0) to corners_in[0] has det(g, g') = 0 (lies on ray through origin), same for last segment.
        # Integrate each horizon arc and each rod segment corners_out[j] -> corners_in[j+1]:
        for j in range(N - 1):
            if j in h_indices:
                pj, Minv, hj, ej = arc_data[j]
                def arc_fn(s, pj=pj, Minv=Minv, hj=hj, ej=ej):
                    pr = np.array([2.0 * hj * s + ej * 4.0 * s * (1.0 - s),
                                   2.0 * hj * (1.0 - s) + ej * 4.0 * s * (1.0 - s)])
                    return pj + Minv @ pr
                def arc_der(s, Minv=Minv, hj=hj, ej=ej):
                    prp = np.array([2.0 * hj + ej * 4.0 * (1.0 - 2.0 * s),
                                    -2.0 * hj + ej * 4.0 * (1.0 - 2.0 * s)])
                    return Minv @ prp
                iq, il = integrate_segment(arc_fn, arc_der)
                IQ_tot += iq
                IL_tot += il
            if j < N - 2:
                A, B = corners_out[j], corners_in[j + 1]
                iq, il = integrate_segment(lambda s, A=A, B=B: A + s * (B - A), lambda s, A=A, B=B: B - A)
                IQ_tot += iq
                IL_tot += il

        # Compute exact analytical prediction from Stokes decomposition:
        # Reference loop (0,0)->(0,2h)->arc->(2h,0)->(0,0) with eps bump:
        # Exact reference integral for Psi_R(s) = (2hs + 4es(1-s), 2h(1-s) + 4es(1-s)):
        #   Q_loop = 4 * Area(0 -> arc(0) -> arc(1) -> 0)
        #   Wait: arc(s) goes from (0,2h) to (2h,0) with Jacobian det(arc, arc') = -4 h^2 - 8 h e (1 - 2s)?
        #   Let's compute reference Q_ref and L_ref by direct 2D quad on the bare reference corner [(1,0),(0,1)]!
        #   Notice: if we replace the vertex p_j by arc, the DIFFERENCE (Q_poly_with_arc - Q_T) MUST equal
        #   sum_{j in H} (-Q_ref_j / q_j) [wait: Q_ref_j of the excised region is negative, so -Q_ref_j > 0!]
        #   and (L_poly_with_arc - L_T) MUST equal sum_{j in H} (M_j^{-1} (-L_ref_j) / q_j + (2/3) p_j (-Q_ref_j) / q_j)!
        Q_T, LT1, LT2, _, _, _ = compute_Nrod_charges(vecs, [], {})
        Q_pred = float(Q_T)
        L_pred = np.array([float(LT1), float(LT2)])
        for j in h_indices:
            pj, Minv, hj, ej = arc_data[j]
            qj = abs(np.linalg.det(Ms[j]))
            # Bare reference corner (0,0) -> (0, 2h) -> arc_R -> (2h, 0) -> (0,0):
            # Subtracted region is bounded by (0,0)->(0,2h)->arc_R(s)->(2h,0)->(0,0),
            # so keeping the arc INCREASES the polygon integral by - (integral of excised corner)!
            # Excised corner boundary reversed = (0,0) -> (2h,0) -> arc_R(1-s) -> (0,2h) -> (0,0):
            def ref_arc(s, hj=hj, ej=ej):
                return np.array([2.0 * hj * s + ej * 4.0 * s * (1.0 - s),
                                 2.0 * hj * (1.0 - s) + ej * 4.0 * s * (1.0 - s)])
            def ref_der(s, hj=hj, ej=ej):
                return np.array([2.0 * hj + ej * 4.0 * (1.0 - 2.0 * s),
                                 -2.0 * hj + ej * 4.0 * (1.0 - 2.0 * s)])
            iq_ref, il_ref = integrate_segment(ref_arc, ref_der)
            # In the polygon integral, the arc runs in the SAME direction as ref_arc,
            # so adding the excised corner (which has boundary (0,0)->(0,2h)->arc_R->(2h,0)->(0,0))
            # has integral iq_ref (negative!); thus removing the excised corner from the virtual polygon
            # changes the integral by -iq_ref!
            # Wait: check sign! For polygon (0,0)->p0->p1->(0,0), p0=(0,1), p1=(q,0):
            # Adding arc near p0 replaces p0 by pt_in (on rod 0) -> pt_out (on rod 1), which REMOVES
            # a small triangle near p0, making the polygon SMALLER (LESS negative -> MORE positive)!
            # Wait: on our polygon, det(p0, p1) < 0, and det(arc, arc') around p0 is ALSO < 0,
            # wait: let's check sign directly!
            # For bare corner (0,0), virtual polygon has area 0; with arc, boundary is (0,0)->(0,2h)->(2h,0)->(0,0),
            # which has IQ = iq_ref < 0! Wait: in (16), Q - Q_H = K0 int_P dPsi1 ^ dPsi2,
            # so the POLYGON bulk integral is NEGATIVE and Q_R = Q_H + K0 int_{P_R} dPsi1^dPsi2!
            # And the DIFFERENCE between the polygon with horizon arcs and the virtual polygon is
            # EXACTLY +iq_ref / q_j (Wait: + or -? Let's test!).
            # Actually, for the virtual polygon (0,0)->p0->p1->(0,0), the boundary goes clockwise;
            # near p0, the excised triangle has vertices p0, pt_in, pt_out:
            # p0->pt_in is along +M^{-1}(0, 2h), pt_in->pt_out is arc_R, pt_out->p0 is along -M^{-1}(2h, 0).
            # Replacing p0->pt_in->p0 by pt_in->pt_out changes the line integral by +(excised triangle with arc_R)!
            # So Q_poly_with_arc - Q_T == +iq_ref / q_j!
            Q_pred += iq_ref / qj
            L_pred += (Minv @ il_ref) / qj + (2.0 / 3.0) * pj * (iq_ref / qj)
        return abs(IQ_tot - Q_pred), np.max(np.abs(IL_tot - L_pred))

    quad_tests = [
        ([(1,0), (1,1), (0,1)], [0, 1], {0: (0.15, 0.03), 1: (0.20, -0.04)}),
        ([(1,0), (1,2), (0,1)], [0, 1], {0: (0.12, 0.02), 1: (0.18, 0.05)}),
        ([(1,0), (1,3), (0,1)], [0, 1], {0: (0.10, -0.02), 1: (0.14, 0.03)}),
        ([(1,0), (2,3), (0,1)], [0, 1], {0: (0.11, 0.04), 1: (0.13, -0.03)}),
        ([(1,0), (2,1), (1,2), (0,1)], [1], {1: (0.16, 0.04)}),
        ([(1,0), (2,1), (3,2), (0,1)], [2], {2: (0.14, -0.05)}),
        ([(1,0), (2,1), (3,2), (2,3), (1,2), (0,1)], [2], {2: (0.12, 0.03)}),
    ]
    max_q_err, max_l_err = 0.0, 0.0
    for vecs, h_idx, h_amps in quad_tests:
        eq, el = quad_magnetic_region(vecs, h_idx, h_amps)
        max_q_err = max(max_q_err, eq)
        max_l_err = max(max_l_err, el)
    assert max_q_err < 1e-12 and max_l_err < 1e-12, f"2D Stokes quadrature error: {max_q_err}, {max_l_err}"
    print(f"  [PASS] Direct 2D Gauss-Legendre Stokes quadrature on 7 multi-rod/curved-arc polygons: "
          f"|dQ|={max_q_err:.1e}, |dL|={max_l_err:.1e}")

    # 2.3 Verify universal closed-form Q_T' formula on arbitrary spin and non-spin N-rod fans
    # Generate general convex fans (including non-smooth / multi-horizon / non-spin)
    fan_count = 0
    # Test all 3-rod (p,q) up to 15
    for p in range(1, 16):
        for q in range(1, 16):
            if math.gcd(p, q) == 1:
                vecs = [(1, 0), (p, q), (0, 1)]
                qt1 = compute_Nrod_charges(vecs, [], {})[0]
                qt2 = compute_QT_universal_formula(vecs)
                assert qt1 == qt2 == Fraction(-2 * (p + q - 1)**2, p * q)
                fan_count += 1
    # Test 4-, 5-, 6-, 7-, 8-rod general convex fans (both spin and non-spin)
    rng = np.random.default_rng(123)
    for N in range(4, 10):
        for _ in range(200):
            # Pick N-2 primitive positive vectors with strictly increasing slopes
            pts = set()
            while len(pts) < N - 2:
                a, b = int(rng.integers(1, 15)), int(rng.integers(1, 15))
                g = math.gcd(a, b)
                pts.add((a // g, b // g))
            mid = sorted(pts, key=lambda v: Fraction(v[1], v[0]))
            # Deduplicate identical slopes
            if len({Fraction(v[1], v[0]) for v in mid}) < N - 2:
                continue
            vecs = [(1, 0)] + mid + [(0, 1)]
            qt1 = compute_Nrod_charges(vecs, [], {})[0]
            qt2 = compute_QT_universal_formula(vecs)
            assert qt1 == qt2
            fan_count += 1
    print(f"  [PASS] Universal closed-form Q_T' identity verified exactly over Q on {fan_count} convex N-rod fans (N=3..9)")


# ==============================================================================
# SUITE 3: 5D CLIFFORD-ALGEBRA VERIFICATION OF FRACTIONAL SPIN-C & SCALED SPIN
# ==============================================================================

def suite_3_clifford_lichnerowicz():
    print("\n=== SUITE 3: 5D Clifford-Algebra Fractional Spin-c & Scaled Spin Lichnerowicz ===")

    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    I2 = np.eye(2, dtype=complex)
    I4 = np.eye(4, dtype=complex)

    g0 = np.kron(s1, I2)
    g1 = 1j * np.kron(s2, s1)
    g2 = 1j * np.kron(s2, s2)
    g3 = 1j * np.kron(s2, s3)
    g4 = g0 @ g1 @ g2 @ g3
    gammas = [g0, g1, g2, g3, g4]
    eta = np.diag([1, -1, -1, -1, -1])

    for a in range(5):
        for b in range(5):
            assert np.allclose(gammas[a] @ gammas[b] + gammas[b] @ gammas[a], 2 * eta[a, b] * I4)
    assert np.allclose(g0.conj().T, g0)
    for i in range(1, 5):
        assert np.allclose(gammas[i].conj().T, -gammas[i])

    # Check commuting angular sign projectors J12, J34 and J12*J34 = g0
    J12 = 1j * g0 @ g1 @ g2
    J34 = 1j * g0 @ g3 @ g4
    assert np.allclose(J12 @ J12, I4) and np.allclose(J34 @ J34, I4)
    assert np.allclose(J12 @ J34, J34 @ J12) and np.allclose(J12 @ J34, g0)

    def g2m(j, k):
        return np.zeros((4, 4), dtype=complex) if j == k else gammas[j] @ gammas[k]
    def g3m(i, j, k):
        return np.zeros((4, 4), dtype=complex) if len({i, j, k}) < 3 else gammas[i] @ gammas[j] @ gammas[k]

    a1 = 1.0 / (2.0 * np.sqrt(3.0))
    a2 = 2.0 * a1
    b1 = 1.0 / (4.0 * np.sqrt(3.0))
    b2 = 4.0 * b1

    def build_C(K, e, B, t_, u_, v_, lam_sign=+1):
        C = []
        for i in range(1, 5):
            CK = 0.5 * t_ * sum(K[i-1, j-1] * gammas[j] @ g0 for j in range(1, 5))
            CL = 0.5j * lam_sign * gammas[i]
            CE = u_ * (a1 * sum(e[j-1] * g2m(i, j) @ g0 for j in range(1, 5)) + a2 * e[i-1] * g0)
            CB = v_ * (b1 * sum(B[j-1, k-1] * g3m(i, j, k) for j in range(1, 5) for k in range(1, 5))
                       + b2 * sum(B[i-1, j-1] * gammas[j] for j in range(1, 5)))
            C.append(CK + CL + CE + CB)
        return C

    # Verify exact derivative contractions (div K, div e, Bianchi)
    rng = np.random.default_rng(2026)
    dK = rng.normal(size=(4, 4, 4))
    dK = 0.5 * (dK + dK.transpose(0, 2, 1))
    for a in range(4):
        dK[a] -= np.trace(dK[a]) / 4.0 * np.eye(4)
    de = rng.normal(size=(4, 4))
    Qpot = rng.normal(size=(4, 4, 4))
    Qpot = 0.5 * (Qpot + Qpot.transpose(0, 2, 1))
    dB = np.zeros((4, 4, 4))
    for i in range(4):
        for j in range(4):
            for k in range(4):
                dB[i, j, k] = Qpot[k, i, j] - Qpot[j, i, k]

    dCK = sum(g2m(i, j) @ (0.5 * sum(dK[i-1, j-1, k-1] * gammas[k] @ g0 for k in range(1, 5)))
              for i in range(1, 5) for j in range(1, 5))
    divK = np.einsum('iij->j', dK)
    assert np.max(np.abs(dCK - 0.5 * sum(divK[j-1] * gammas[j] @ g0 for j in range(1, 5)))) < 1e-14

    dCE = sum(g2m(i, j) @ (a1 * sum(de[i-1, k-1] * g2m(j, k) @ g0 for k in range(1, 5)) + a2 * de[i-1, j-1] * g0)
              for i in range(1, 5) for j in range(1, 5))
    assert np.max(np.abs(dCE - 3.0 * a1 * np.trace(de) * g0)) < 1e-14

    dCB = sum(g2m(i, j) @ (b1 * sum(dB[i-1, k-1, l-1] * g3m(j, k, l) for k in range(1, 5) for l in range(1, 5))
                           + b2 * sum(dB[i-1, j-1, k-1] * gammas[k] for k in range(1, 5)))
              for i in range(1, 5) for j in range(1, 5))
    assert np.max(np.abs(dCB)) < 1e-14

    # Exact rational check of Lichnerowicz sufficient conditions (93) for all tuples used in Theorems A & B:
    #   |u|, |v|, |t| <= 1,  (t - u*v)^2 <= (1 - u^2)(1 - v^2),  2|u - v^2| <= 1 - v^2
    exact_tuples = [
        ("fractional spin-c (1,3)", Fraction(-1, 3), Fraction(-1, 3), Fraction(1)),
        ("scaled spin t=4/5",       Fraction(0), Fraction(1, 2), Fraction(4, 5)),
        ("scaled spin t=19/22",     Fraction(0), Fraction(1, 2), Fraction(19, 22)),
        ("scaled spin t=71/82",     Fraction(0), Fraction(1, 2), Fraction(71, 82)),
        ("uncharged spin",          Fraction(0), Fraction(0), Fraction(1)),
        ("canonical spin-c",        Fraction(1), Fraction(1), Fraction(1)),
    ]
    for label, vr, ur, tr in exact_tuples:
        assert abs(vr) <= 1 and abs(ur) <= 1 and abs(tr) <= 1
        assert (tr - ur * vr)**2 <= (1 - ur**2) * (1 - vr**2), f"Condition 1 failed for {label}"
        assert 2 * abs(ur - vr**2) <= 1 - vr**2, f"Condition 2 failed for {label}"
        # Also verify (-u) where applicable (v=0)
        if vr == 0:
            assert (tr + ur * vr)**2 <= (1 - ur**2) * (1 - vr**2)
            assert 2 * abs(-ur - vr**2) <= 1 - vr**2

    # Numerical Clifford matrix check across 50 random EMCS data sets for direct AND formal adjoint operators
    test_tuples = [
        ("(-1/3,-1/3,1)", -1/3, -1/3, 1.0),
        ("(0,+1/2,sqrt3/2)", 0.0, 0.5, math.sqrt(3)/2),
        ("(0,-1/2,sqrt3/2)", 0.0, -0.5, math.sqrt(3)/2),
        ("(0,0,1)", 0.0, 0.0, 1.0),
        ("(1,1,1)", 1.0, 1.0, 1.0),
    ]
    for label, v_, u_, t_ in test_tuples:
        max_fd, max_err, max_adj_err = 0.0, 0.0, 0.0
        min_ev, min_ev_adj = 1e9, 1e9
        for _ in range(50):
            Mtmp = rng.normal(size=(4, 4))
            K = 0.5 * (Mtmp + Mtmp.T); K -= np.trace(K) / 4.0 * np.eye(4)
            e = rng.normal(size=4)
            Btmp = rng.normal(size=(4, 4))
            B = 0.5 * (Btmp - Btmp.T)
            K2, e2, B2 = np.sum(K*K), np.sum(e*e), 0.5 * np.sum(B*B)
            p_vec = B @ e
            P_pf = B[0,1]*B[2,3] - B[0,2]*B[1,3] + B[0,3]*B[1,2]
            F_B = sum(B[i-1, j-1] * g2m(i, j) for i in range(1, 5) for j in range(1, 5))
            p_mat = sum(p_vec[i-1] * g0 @ gammas[i] for i in range(1, 5))
            P_mat = P_pf * g0

            C_op = build_C(K, e, B, t_, u_, v_, +1)
            T_op = sum(gammas[i] @ C_op[i-1] for i in range(1, 5))
            fd = max(np.max(np.abs(gammas[i] @ T_op + T_op.conj().T @ gammas[i] + C_op[i-1] - C_op[i-1].conj().T))
                     for i in range(1, 5))
            max_fd = max(max_fd, fd)
            alg = T_op.conj().T @ T_op - sum(Ci.conj().T @ Ci for Ci in C_op)
            M_dir = (-3 + K2/4 + e2/2 + B2/2) * I4 - (0.5j * np.sqrt(3) * v_) * F_B - t_ * p_mat - 2 * u_ * P_mat + alg
            M_92 = ((1 - t_**2)/4 * K2 + (1 - u_**2)/2 * e2 + (1 - v_**2)/2 * B2) * I4 - (t_ - u_*v_) * p_mat - 2 * (u_ - v_**2) * P_mat
            max_err = max(max_err, np.max(np.abs(M_dir - M_92)))
            min_ev = min(min_ev, float(np.linalg.eigvalsh(M_dir)[0]))

            # Formal adjoint D^* on SAME spin-c bundle: (-t, u, -v, lam=-1)
            C_adj = build_C(K, e, B, -t_, u_, -v_, -1)
            T_adj = sum(gammas[i] @ C_adj[i-1] for i in range(1, 5))
            assert np.max(np.abs(T_adj - T_op.conj().T)) < 1e-14
            alg_adj = T_adj.conj().T @ T_adj - sum(Ci.conj().T @ Ci for Ci in C_adj)
            M_adj_dir = (-3 + K2/4 + e2/2 + B2/2) * I4 - (0.5j * np.sqrt(3) * v_) * F_B + t_ * p_mat - 2 * u_ * P_mat + alg_adj
            M_adj_92 = ((1 - t_**2)/4 * K2 + (1 - u_**2)/2 * e2 + (1 - v_**2)/2 * B2) * I4 + (t_ - u_*v_) * p_mat - 2 * (u_ - v_**2) * P_mat
            max_adj_err = max(max_adj_err, np.max(np.abs(M_adj_dir - M_adj_92)))
            min_ev_adj = min(min_ev_adj, float(np.linalg.eigvalsh(M_adj_dir)[0]))

        assert max_fd < 1e-14 and max_err < 1e-13 and max_adj_err < 1e-13
        assert min_ev > -1e-12 and min_ev_adj > -1e-12
        print(f"  [PASS] {label:16s}: |err_fd|={max_fd:.1e}, |err_M|={max_err:.1e}, |err_M*|={max_adj_err:.1e}, "
              f"min_eig={min_ev:+.2e}, min_eig*={min_ev_adj:+.2e}")


# ==============================================================================
# SUITE 4: EXACT RATIONAL STURM ROOT ISOLATION & HIGH-N POSITIVITY OVER Q
# ==============================================================================

def suite_4_sturm_resonances():
    print("\n=== SUITE 4: Exact Rational Sturm Sequence & Resonance Isolation over Q ===")

    # 4.1 Exact rational positivity proof for all n = m - 1 >= 12, 1 <= l <= n, 0 < k <= 7/10:
    #     6 E_{m,l}(k) = X^2 (3 X^2 - 10 V n^2) + 4 X (3 k X^2 + V (2 - 3k) n^2)
    #                    + 12 k^2 X^2 + V n^2 (3 V n^2 - 4)
    kmax = Fraction(7, 10)
    Vmax = 1 + 2 * kmax  # 12/5
    xmin = (1 - kmax) * 12 - kmax  # 29/10
    term1_margin = 3 * xmin**2 - 10 * Vmax
    term2_margin_hi = 3 * Fraction(2, 3) * xmin**2 + Vmax * (2 - 3 * kmax)
    assert xmin == Fraction(29, 10) and term1_margin == Fraction(123, 100) > 0
    assert term2_margin_hi == Fraction(829, 50) > 0
    print(f"  [PASS] High-n positivity (n>=12, 0<k<=7/10): X/n >= {xmin}, "
          f"3(X/n)^2 - 10V >= {term1_margin} > 0, 3k(X/n)^2 + V(2-3k) >= {term2_margin_hi} > 0")

    # 4.2 Exact Sturm root scans over ALL modes 1 <= l <= n <= 11 (i.e. m = 2..12)
    def scan_modes(lo, hi, parity="odd"):
        lo, hi = Fraction(lo), Fraction(hi)
        assert Fraction(0) <= lo < hi <= kmax
        found = []
        for m in range(2, 13):
            for l in range(1, m):
                if parity == "odd" and l % 2 == 0:
                    continue
                if parity == "even" and l % 2 == 1:
                    continue
                cnt = sturm_count_half_open(E_ml_poly(m, l), lo, hi)
                for _ in range(cnt):
                    found.append((m, l))
        return found

    scans = [
        ("Odd in (0, 5/16]",           Fraction(0),       Fraction(5, 16),     "odd", [(4, 3)]),
        ("Odd in (0, 5/11]",           Fraction(0),       Fraction(5, 11),     "odd", [(4, 3), (3, 1)]),
        ("Odd in (25/38, 25/37]",      Fraction(25, 38),  Fraction(25, 37),    "odd", []),
        ("Odd in (100/159, 1000/1473]",Fraction(100, 159),Fraction(1000, 1473),"odd", [(10, 9)]),
        ("All in (0, 1/7]",            Fraction(0),       Fraction(1, 7),      "all", []),
        ("All in (0, 5/22]",           Fraction(0),       Fraction(5, 22),     "all", [(3, 2)]),
        ("All in (0, 1/3]",            Fraction(0),       Fraction(1, 3),      "all", [(3, 2), (4, 3), (3, 1)]),
    ]
    for name, lo, hi, parity, expected in scans:
        got = scan_modes(lo, hi, parity)
        assert sorted(got) == sorted(expected), f"Sturm scan {name}: got {got}, expected {expected}"
        print(f"  [PASS] Sturm {name:30s}: {got}")

    # 4.3 Exact rational brackets for all 5 key resonance roots via primitive factors
    #     k_e = k_{(3,2)}, k_o = k_{(4,3)}, k_{(3,1)}, k_{(6,5)}, k_{(10,9)}
    roots_spec = [
        ("k_e = k_(3,2)",   [Fraction(1), Fraction(-10), Fraction(22), Fraction(-6)],         Fraction(1, 7),  Fraction(1, 6)),
        ("k_o = k_(4,3)",   [Fraction(23), Fraction(-135), Fraction(213), Fraction(-75)],     Fraction(2, 7),  Fraction(3, 10)),
        ("k_(3,1)",         [Fraction(9), Fraction(-30), Fraction(4)],                        Fraction(3, 10), Fraction(1, 3)),
        ("k_(6,5)",         E_ml_poly(6, 5),                                                  Fraction(47,100),Fraction(48,100)),
        ("k_(10,9)",        [Fraction(1912), Fraction(-6828), Fraction(7869), Fraction(-2904)],Fraction(65,100),Fraction(66,100)),
    ]
    brackets = {}
    for name, poly, lo0, hi0 in roots_spec:
        lo, hi = exact_bisect(poly, lo0, hi0, tol=Fraction(1, 10**14))
        b_lo = Fraction(1) / hi - 1
        b_hi = Fraction(1) / lo - 1
        brackets[name] = (lo, hi, b_lo, b_hi)
        print(f"  [PASS] {name:14s}: k in ({float(lo):.14f}, {float(hi):.14f}), b in ({float(b_lo):.12f}, {float(b_hi):.12f})")

    # Verify exact rational bounds used in Theorems A & B:
    # k_e > 1/7 => b_e < 6 => G(b_e) < 72
    assert p_eval([Fraction(1), Fraction(-10), Fraction(22), Fraction(-6)], Fraction(1, 7)) == Fraction(1, 343) > 0
    assert brackets["k_e = k_(3,2)"][0] > Fraction(1, 7) and brackets["k_e = k_(3,2)"][3] < 6
    # k_o > 2/7 => b_o < 5/2 => G(b_o) < 85/4, d(b_o) < 175/9
    assert p_eval([Fraction(23), Fraction(-135), Fraction(213), Fraction(-75)], Fraction(2, 7)) == Fraction(23, 343) > 0
    assert brackets["k_o = k_(4,3)"][0] > Fraction(2, 7) and brackets["k_o = k_(4,3)"][3] < Fraction(5, 2)
    # b_o in (247398/100000, 247399/100000)
    assert brackets["k_o = k_(4,3)"][2] > Fraction(247398, 100000)
    assert brackets["k_o = k_(4,3)"][3] < Fraction(247399, 100000)
    # All odd resonances beyond {k_o, k_(3,1)} have k > 5/11 => b < 6/5
    assert brackets["k_(6,5)"][0] > Fraction(5, 11) and brackets["k_(6,5)"][3] < Fraction(6, 5)
    return brackets


# ==============================================================================
# SUITE 5: EXACT RATIONAL CERTIFICATION OF THEOREM A (ALL 3-ROD DOUBLE BHS)
# ==============================================================================

def suite_5_theorem_A(brackets):
    print("\n=== SUITE 5: Theorem A — Complete Exact Rational Proof for All 3-Rod Double BHs ===")

    def coeffs_W(p, q, w0, w1, w2):
        """Exact coefficients of W = w0*I_sum + w1*I1 + w2*I2 = C0 + f1(b1) + f2(b2)."""
        s = p + q - 1
        aL1, aL2, aQ = Fraction(w0 + w1), Fraction(w0 + w2), Fraction(-2 * (w1 + w2))
        QT = Fraction(-2 * s**2, p * q)
        LT1 = Fraction(-4 * s**3, 9 * p**2 * q)
        LT2 = Fraction(-4 * s**3, 9 * p * q**2)
        C0 = aL1 * LT1 + aL2 * LT2 + aQ * QT
        cG1 = aQ * Fraction(1, q) + aL2 * Fraction(2 * s, 3 * q**2)
        cd1 = aL1 * Fraction(-1, q) + aL2 * Fraction(p - 1, q**2)
        cG2 = aQ * Fraction(1, p) + aL1 * Fraction(2 * s, 3 * p**2)
        cd2 = aL1 * Fraction(q - 1, p**2) + aL2 * Fraction(-1, p)
        f1 = [6 * cG1, cG1 + 2 * cd1, Fraction(4, 9) * cd1]
        f2 = [6 * cG2, cG2 + 2 * cd2, Fraction(4, 9) * cd2]
        return C0, f1, f2, (cG1, cd1, cG2, cd2)

    def exact_min_cubic(f, lo, hi):
        """Exact rational minimum of f(b) = c1*b + c2*b^2 + c3*b^3 on [lo, hi] when concave or monotone."""
        c1, c2, c3 = f
        ev = lambda b: c1 * b + c2 * b**2 + c3 * b**3
        ev_d = lambda b: c1 + 2 * c2 * b + 3 * c3 * b**2
        ev_dd = lambda b: 2 * c2 + 6 * c3 * b
        if ev_dd(lo) <= 0 and ev_dd(hi) <= 0:
            return min(ev(lo), ev(hi)), "concave"
        pts = [lo, hi]
        if c3 != 0:
            b_inf = -c2 / (3 * c3)
            if lo < b_inf < hi:
                pts.append(b_inf)
        vd = [ev_d(x) for x in pts]
        if all(v >= 0 for v in vd):
            return ev(lo), "increasing"
        if all(v <= 0 for v in vd):
            return ev(hi), "decreasing"
        raise AssertionError(f"Cubic {f} is neither concave nor monotone on [{lo}, {hi}]")

    # 5.1 Universal exclusion for ALL p + q >= 12 (s = p + q - 1 >= 11):
    #     p I1 + q I2 has cG1 = -(4s+6)/(3q) < 0, cd1 = -1/q < 0, cG2 = -(4s+6)/(3p) < 0, cd2 = -1/p < 0,
    #     hence strictly decreasing on [0, 5/2]^2 with exact minimum at (5/2, 5/2):
    #     18 p q (p I1 + q I2)(5/2, 5/2) = 56 s^3 - 438 s^2 - 1625 s - 1115.
    P_s = [Fraction(-1115), Fraction(-1625), Fraction(-438), Fraction(56)]
    # Shift s = 11 + t (t >= 0) to prove P_s(11 + t) > 0 for all t >= 0 with all positive coefficients!
    # Taylor expansion at s = 11:
    P_s_d1 = p_deriv(P_s)
    P_s_d2 = p_deriv(P_s_d1)
    P_s_d3 = p_deriv(P_s_d2)
    t_coeffs = [p_eval(P_s, 11), p_eval(P_s_d1, 11), p_eval(P_s_d2, 11) / 2, p_eval(P_s_d3, 11) / 6]
    assert t_coeffs == [Fraction(2548), Fraction(9067), Fraction(1410), Fraction(56)]
    assert all(c > 0 for c in t_coeffs)
    # Cross-check exact formula on sample coprime pairs with p+q >= 12
    for (p, q) in [(1, 11), (2, 11), (3, 10), (5, 7), (4, 9), (7, 13)]:
        s = p + q - 1
        C0, f1, f2, cGd = coeffs_W(p, q, 0, p, q)
        assert all(c < 0 for c in cGd)
        m1, _ = exact_min_cubic(f1, Fraction(0), Fraction(5, 2))
        m2, _ = exact_min_cubic(f2, Fraction(0), Fraction(5, 2))
        assert C0 + m1 + m2 == p_eval(P_s, s) / Fraction(18 * p * q) > 0
    print(f"  [PASS] All p+q >= 12: 18pq(pI1+qI2)_min = 2548 + 9067(s-11) + 1410(s-11)^2 + 56(s-11)^3 >= 2548 > 0")

    # 5.2 Universal exclusion for ALL (1, q) with q >= 5:
    #     3 I1 + (q-3) I2 has cG2 = 0, cd2 = 2q > 0, cG1 = -(4q+6)/(3q) < 0, cd1 = -3/q < 0,
    #     exact minimum at (b1, b2) = (5/2, 0):
    #     18 q W(5/2, 0) = 40 q^3 + 24 q^2 - 510 q - 1815.
    P_q = [Fraction(-1815), Fraction(-510), Fraction(24), Fraction(40)]
    q_coeffs = [p_eval(P_q, 5), p_eval(p_deriv(P_q), 5), p_eval(p_deriv(p_deriv(P_q)), 5) / 2, Fraction(40)]
    assert q_coeffs == [Fraction(1235), Fraction(2730), Fraction(624), Fraction(40)]
    assert all(c > 0 for c in q_coeffs)
    for q in [5, 6, 7, 10, 15]:
        C0, f1, f2, (cG1, cd1, cG2, cd2) = coeffs_W(1, q, 0, 3, q - 3)
        assert cG1 < 0 and cd1 < 0 and cG2 == 0 and cd2 == 2 * q > 0
        m1, _ = exact_min_cubic(f1, Fraction(0), Fraction(5, 2))
        m2, _ = exact_min_cubic(f2, Fraction(0), Fraction(5, 2))
        assert m2 == 0 and C0 + m1 + m2 == p_eval(P_q, q) / Fraction(18 * q) > 0
    print(f"  [PASS] All (1,q), q >= 5: 18q(3I1+(q-3)I2)_min = 1235 + 2730(q-5) + 624(q-5)^2 + 40(q-5)^3 >= 1235 > 0")

    # 5.3 All 10 finite coprime pairs with 2 <= p < q, p + q <= 11, (p, q) != (2, 3)
    # Verify complete partition of ALL coprime pairs 1 <= p <= q with p + q <= 11:
    all_mid_pairs = [(p, q) for p in range(2, 12) for q in range(p + 1, 12 - p)
                     if math.gcd(p, q) == 1 and (p, q) != (2, 3)]
    all_small_pairs = [(p, q) for p in range(1, 12) for q in range(p, 12 - p) if math.gcd(p, q) == 1]
    assert set(all_small_pairs) == (
        set(all_mid_pairs)
        | {(1, q) for q in range(5, 11)}
        | {(2, 3), (1, 4), (1, 3), (1, 2), (1, 1)}
    ), "Partition of p+q <= 11 incomplete!"
    certs_10 = [
        ((2, 5), (1, 0, 1), Fraction(259, 150)),
        ((2, 7), (0, 1, 0), Fraction(55, 42)),
        ((2, 9), (0, 1, 0), Fraction(485, 162)),
        ((3, 4), (6, 1, 3), Fraction(421, 432)),
        ((3, 5), (2, 0, 1), Fraction(392, 2025)),
        ((3, 7), (0, 1, 0), Fraction(181, 126)),
        ((3, 8), (0, 1, 0), Fraction(3565, 1296)),
        ((4, 5), (2, 1, 1), Fraction(163, 75)),
        ((4, 7), (0, 1, 1), Fraction(10805, 7056)),
        ((5, 6), (1, 1, 1), Fraction(136, 81)),
    ]
    assert [pair for pair, _, _ in certs_10] == all_mid_pairs
    for (p, q), (w0, w1, w2), exp_min in certs_10:
        C0, f1, f2, _ = coeffs_W(p, q, w0, w1, w2)
        m1, t1 = exact_min_cubic(f1, Fraction(0), Fraction(5, 2))
        m2, t2 = exact_min_cubic(f2, Fraction(0), Fraction(5, 2))
        tot = C0 + m1 + m2
        assert tot == exp_min and tot > 0, f"Pair ({p},{q}): got {tot}, expected {exp_min}"
    print("  [PASS] All 10 finite pairs 2<=p<q, p+q<=11, (p,q)!=(2,3) certified via exact concave/monotone spin-c weights")

    # 5.4 Exact rational two-step exclusion of (2, 3) (pure spin-c)
    #     I_sum = -320/81 + h1(b1) + (2/3) G(b2) <= 0, h1(b1) = (8/27)G1 - (2/9)d1 concave
    h1_23 = lambda b: Fraction(8, 27) * G_fn(b) - Fraction(2, 9) * d_fn(b)
    assert h1_23(Fraction(0)) == 0 and h1_23(Fraction(5, 2)) == Fraction(160, 81) > 0
    # Concave h1 >= 0 on [0, 5/2] => (2/3) G2 <= 320/81 => G2 <= 160/27 < G(7/8) => b2 < 7/8
    assert G_fn(Fraction(7, 8)) - Fraction(160, 27) == Fraction(155, 1728) > 0
    # Case 2a: b2 in [0, 1/2], W = I2 + (33/20)*I_sum = 208/81 + f1(b1) + f2(b2)
    C0_2a, f1_2a, f2_2a, _ = coeffs_W(2, 3, Fraction(33, 20), 0, 1)
    m1_2a, t1_2a = exact_min_cubic(f1_2a, Fraction(0), Fraction(5, 2))
    m2_2a, t2_2a = exact_min_cubic(f2_2a, Fraction(0), Fraction(1, 2))
    assert t1_2a == "concave" and t2_2a == "concave"
    assert C0_2a + m1_2a + m2_2a == Fraction(19, 162) > 0
    # Case 2b: b2 in [1/2, 7/8], I_sum <= 0 => h1(b1) <= 320/81 - (2/3)G(1/2) = 289/162
    assert Fraction(320, 81) - Fraction(2, 3) * G_fn(Fraction(1, 2)) == Fraction(289, 162)
    assert h1_23(Fraction(4, 3)) == Fraction(4096, 2187) > Fraction(289, 162)
    assert h1_23(Fraction(5, 2)) == Fraction(160, 81) > Fraction(289, 162)
    # Concavity of h1 => h1 > 289/162 on [4/3, 5/2] => b1 < 4/3!
    # Check W = I2 + (7/4)*I_sum on [0, 4/3] x [1/2, 7/8]:
    C0_2b, f1_2b, f2_2b, _ = coeffs_W(2, 3, Fraction(7, 4), 0, 1)
    m1_2b, t1_2b = exact_min_cubic(f1_2b, Fraction(0), Fraction(4, 3))
    m2_2b, t2_2b = exact_min_cubic(f2_2b, Fraction(1, 2), Fraction(7, 8))
    assert t1_2b == "concave" and t2_2b == "concave"
    assert C0_2b + m1_2b + m2_2b == Fraction(46883, 20736) > 0
    print(f"  [PASS] (2,3) excluded (pure spin-c): Case 2a min = 19/162 > 0, Case 2b min = 46883/20736 > 0")

    # 5.5 Exact rational exclusion of (1, 4) (spin, s=4):
    #     W = 2(L1' + L2') + 4(L2' - Q') - Q' = 136/9 - (1/4)G1 - (1/2)d1 + (1/3)G2 <= 0
    #     Cross-check against exact compute_Nrod_charges on [(1,0),(1,4),(0,1)]!
    vecs_14 = [(1, 0), (1, 4), (0, 1)]
    for b1t, b2t in [(Fraction(0), Fraction(0)), (Fraction(5, 2), Fraction(0)), (Fraction(1), Fraction(2))]:
        _, _, _, Q, L1, L2 = compute_Nrod_charges(vecs_14, [0, 1], {0: b1t, 1: b2t})
        W_val = 2 * (L1 + L2) + 4 * (L2 - Q) - Q
        W_form = Fraction(136, 9) - Fraction(1, 4) * G_fn(b1t) - Fraction(1, 2) * d_fn(b1t) + Fraction(1, 3) * G_fn(b2t)
        assert W_val == W_form
    min_14 = Fraction(136, 9) - Fraction(1, 4) * G_fn(Fraction(5, 2)) - Fraction(1, 2) * d_fn(Fraction(5, 2))
    assert min_14 == Fraction(11, 144) > 0
    print(f"  [PASS] (1,4) excluded (uncharged spin): exact min on [0,5/2]^2 = {min_14} > 0")

    # 5.6 Exact rational exclusion of (1, 3) (non-spin, s=3) via fractional spin-c (v,u,t) = (-1/3,-1/3,1) + Sturm:
    #     v = -1/3 admissible since v*s = -1 in Z and -1 == 3 (mod 2)!
    #     3 L2' - 2 Q' = 8 - 2 G(b2) - 3 d(b2) <= 0  (b1 cancels identically!)
    vecs_13 = [(1, 0), (1, 3), (0, 1)]
    for b1t, b2t in [(Fraction(0), Fraction(1)), (Fraction(5, 2), Fraction(12, 25))]:
        _, _, _, Q, L1, L2 = compute_Nrod_charges(vecs_13, [0, 1], {0: b1t, 1: b2t})
        assert 3 * L2 - 2 * Q == 8 - 2 * G_fn(b2t) - 3 * d_fn(b2t)
        assert L1 + L2 == Fraction(-16, 3) + Fraction(2, 9) * G_fn(b1t) - Fraction(1, 3) * d_fn(b1t) + 2 * G_fn(b2t) + d_fn(b2t)
    assert 8 - 2 * G_fn(Fraction(12, 25)) - 3 * d_fn(Fraction(12, 25)) == Fraction(3896, 15625) > 0
    # Hence b2 > 12/25 => k2 < 25/37!
    # From I_sum <= 0: h1(b1) = (2/9)G1 - (1/3)d1 concave, min on [0,5/2] is h1(5/2) = -95/54 => 2G2 + d2 <= 383/54
    h1_13_end = Fraction(2, 9) * G_fn(Fraction(5, 2)) - Fraction(1, 3) * d_fn(Fraction(5, 2))
    assert h1_13_end == Fraction(-95, 54)
    assert Fraction(16, 3) - h1_13_end == Fraction(383, 54)
    assert 2 * G_fn(Fraction(13, 25)) + d_fn(Fraction(13, 25)) - Fraction(383, 54) == Fraction(245953, 843750) > 0
    # Hence b2 < 13/25 => k2 > 25/38! Combined with Suite 4 (S_odd cap (25/38, 25/37] = empty) => EXCLUDED!
    print("  [PASS] (1,3) excluded (fractional spin-c v=u=-1/3, t=1 + Sturm): k2 in (25/38, 25/37) empty")

    # 5.7 Exact rational pinning of (1, 2) (spin, s=2) to unique algebraic pair (k_o, k_{(10,9)}):
    vecs_12 = [(1, 0), (1, 2), (0, 1)]
    def Ft_12(b1, b2, t):
        return (Fraction(-4, 3) - Fraction(8, 9) * t
                + (1 - 2 * t) / 6 * G_fn(b1) + (1 - t) / 2 * d_fn(b1)
                + (4 * t - 1) / 3 * G_fn(b2) + 2 * t * d_fn(b2))
    # Cross-check Ft_12 == Q' - (1-t)L1' - (1+t)L2'
    for b1t, b2t, tt in [(Fraction(1), Fraction(1, 2), Fraction(19, 22)), (Fraction(2), Fraction(1, 3), Fraction(71, 82))]:
        _, _, _, Q, L1, L2 = compute_Nrod_charges(vecs_12, [0, 1], {0: b1t, 1: b2t})
        assert Q - (1 - tt) * L1 - (1 + tt) * L2 == Ft_12(b1t, b2t, tt)
        assert L1 + L2 == Fraction(-8, 3) + G_fn(b1t) / 3 - d_fn(b1t) / 2 + Fraction(4, 3) * G_fn(b2t)
    h12 = lambda b: G_fn(b) / 3 - d_fn(b) / 2  # concave: h12''(b) = -4/3 - (8/3)b < 0
    t1 = Fraction(19, 22)
    assert t1**2 < Fraction(3, 4) and 7 - 8 * t1 == Fraction(1, 11) > 0  # strictly convex in b1, increasing in b2
    # Subcase A: b1 in [0, 9/5]
    assert h12(Fraction(9, 5)) == Fraction(18, 125) > 0  # => h12 >= 0 on [0,9/5] => G2 <= 2 < G(8/25) => b2 < 8/25
    assert G_fn(Fraction(8, 25)) - 2 == Fraction(14, 625) > 0
    assert Ft_12(Fraction(0), Fraction(8, 25), t1) == Fraction(-104288, 1546875) < 0
    assert Ft_12(Fraction(9, 5), Fraction(8, 25), t1) == Fraction(-3559951, 3093750) < 0
    # Subcase B: b1 in [9/5, 11/5]
    assert h12(Fraction(11, 5)) == Fraction(-1342, 1125)
    G2_ub_B = (Fraction(8, 3) - h12(Fraction(11, 5))) * Fraction(3, 4)
    assert G2_ub_B == Fraction(2171, 750) and G_fn(Fraction(9, 20)) - G2_ub_B == Fraction(47, 6000) > 0
    assert Ft_12(Fraction(9, 5), Fraction(9, 20), t1) == Fraction(-3961, 99000) < 0
    assert Ft_12(Fraction(11, 5), Fraction(9, 20), t1) == Fraction(-15913, 99000) < 0
    # Hence b1 > 11/5 => k1 < 5/16 => k1 = k_o uniquely (Suite 4)!
    # At k1 = k_o: b_o in (247398/100000, 247399/100000)
    bo_lo, bo_hi = Fraction(247398, 100000), Fraction(247399, 100000)
    assert brackets["k_o = k_(4,3)"][2] > bo_lo and brackets["k_o = k_(4,3)"][3] < bo_hi
    # h12 strictly decreases for b > 1, so G2 <= (3/4)*(8/3 - h12(bo_hi)) < G(59/100) => b2 < 59/100 => k2 > 100/159
    G2_ub_ko = (Fraction(8, 3) - h12(bo_hi)) * Fraction(3, 4)
    assert G_fn(Fraction(59, 100)) > G2_ub_ko
    # Lower bound via t2 = 71/82: 7 - 8*t2 = 3/41 > 0 (convex in b1)
    t2 = Fraction(71, 82)
    assert t2**2 < Fraction(3, 4) and 7 - 8 * t2 == Fraction(3, 41) > 0
    assert Ft_12(bo_lo, Fraction(473, 1000), t2) < 0 and Ft_12(bo_hi, Fraction(473, 1000), t2) < 0
    # Hence b2 > 473/1000 => k2 < 1000/1473 => k2 = k_{(10,9)} uniquely (Suite 4)!
    # Sharpness check: verify (k_o, k_{(10,9)}) satisfies ALL allowed spin & spin-c bounds strictly
    bo_mid = float((brackets["k_o = k_(4,3)"][2] + brackets["k_o = k_(4,3)"][3]) / 2)
    b109_mid = float((brackets["k_(10,9)"][2] + brackets["k_(10,9)"][3]) / 2)
    Q12 = -4 + bo_mid*(bo_mid+6)/2 + b109_mid*(b109_mid+6)
    L1_12 = -16/9 - (2*bo_mid**2 + 4/9*bo_mid**3)/2 + (2*b109_mid**2 + 4/9*b109_mid**3) + (4/3)*b109_mid*(b109_mid+6)
    L2_12 = -8/9 + bo_mid*(bo_mid+6)/3 - (2*b109_mid**2 + 4/9*b109_mid**3)
    M12 = 2 * Q12 - L1_12 - L2_12
    assert L1_12 + L2_12 < -0.54 and M12 - abs(Q12) - (math.sqrt(3)/2)*(abs(L1_12) + abs(L2_12)) > 0.54
    print(f"  [PASS] (1,2) pinned uniquely to (k_o, k_(10,9)); sharpness: L1'+L2'={L1_12+L2_12:+.4f}, "
          f"scaled-spin margin={M12 - abs(Q12) - (math.sqrt(3)/2)*(abs(L1_12)+abs(L2_12)):+.4f}")

    # 5.8 Exact rational restriction of the named two-sphere diagram (1, 1) (x1 + x2 >= a):
    vecs_11 = [(1, 0), (1, 1), (0, 1)]
    fsum = lambda b: Fraction(2, 3) * G_fn(b) - d_fn(b)  # concave: fsum''(b) = -8/3 - (8/3)b < 0
    g11 = lambda b: Fraction(5, 3) * G_fn(b) + Fraction(1, 2) * d_fn(b)  # strictly convex
    for b1t, b2t in [(Fraction(1, 4), Fraction(1, 5)), (Fraction(2), Fraction(1))]:
        _, _, _, Q, L1, L2 = compute_Nrod_charges(vecs_11, [0, 1], {0: b1t, 1: b2t})
        assert L1 + L2 == Fraction(-8, 9) + fsum(b1t) + fsum(b2t)
        assert (L1 + L2) / 2 - 2 * Q == Fraction(32, 9) - g11(b1t) - g11(b2t)
    assert fsum(Fraction(1, 4)) == Fraction(131, 144) > Fraction(8, 9)
    assert fsum(Fraction(6, 5)) == Fraction(264, 125) > Fraction(8, 9)
    # On [0, 6/5]^2, concavity forces b1, b2 < 1/4 and (131/36)(b1 + b2) <= 8/9 => b1 + b2 <= 32/131
    # Convexity of g11 on [0, 1/4] gives g11(b) <= 4 * g11(1/4) * b
    slope_g11 = 4 * g11(Fraction(1, 4))
    lb_11 = Fraction(32, 9) - slope_g11 * Fraction(32, 131)
    assert lb_11 == Fraction(124, 131) > 0
    # Equal-parameter (1,1): fsum(b) <= 4/9; fsum(1/4)=131/144 > 4/9 and fsum(7/4)=19/36 > 4/9
    assert fsum(Fraction(7, 4)) - Fraction(4, 9) == Fraction(13, 144) > 0
    # Together with [0, 6/5]^2 exclusion, equal-parameter requires b > 7/4 => k < 4/11 < 5/11 => {k_o, k_(3,1)}!
    print(f"  [PASS] (1,1) two-sphere: [0,6/5]^2 excluded ((I1+I2)/2 >= {lb_11} > 0) => "
          f"min(k1,k2) in {{k_o, k_(3,1)}}; equal-param => k1=k2 in {{k_o, k_(3,1)}}")


# ==============================================================================
# SUITE 6: EXACT RATIONAL CERTIFICATION OF THEOREM B (ALL SPIN SINGLE-HORIZON)
# ==============================================================================

def suite_6_theorem_B(brackets):
    print("\n=== SUITE 6: Theorem B — Complete Exact Rational Classification of Spin Single-Horizon N-Rod Diagrams ===")

    # 6.1 Verify exact algebraic identity -Q_T'*q - 8(q-1) == 2*(D_L + D_R) with D_L, D_R >= 0
    #     and exact bounds on 4,488 spin single-horizon N-rod chains (h=0, r=0, and h,r >= 1).
    def make_left_spin_chain(a1, cs):
        vecs = [(1, 0), (a1, 1)]
        for c in cs:
            vp, vc = vecs[-2], vecs[-1]
            vecs.append((c * vc[0] - vp[0], c * vc[1] - vp[1]))
        return vecs

    left_chains = [[(1, 0)]]
    for a1 in [2, 4, 6]:
        left_chains.append(make_left_spin_chain(a1, []))
        for c1 in [2, 4, 6]:
            left_chains.append(make_left_spin_chain(a1, [c1]))
            for c2 in [2, 4]:
                left_chains.append(make_left_spin_chain(a1, [c1, c2]))
                for c3 in [2, 4]:
                    left_chains.append(make_left_spin_chain(a1, [c1, c2, c3]))

    cnt = 0
    min_q_all = 10**9
    min_nonmin_val = 10**9
    min_nonmin_sym_q = 10**9
    min_nonmin_sym_val = 10**9

    for lc in left_chains:
        for rc_base in left_chains:
            if len(lc) == 1 and len(rc_base) == 1:
                continue
            rc = [(y, x) for (x, y) in reversed(rc_base)]
            vecs = lc + rc
            N = len(vecs)
            h = len(lc) - 1
            r = N - 2 - h
            q = det2(vecs[h], vecs[h + 1])
            QT = compute_QT_universal_formula(vecs)
            # Check spin condition on every finite rod
            assert all((v[0] + v[1] - 1) % 2 == 0 for v in vecs[1:-1])
            # Check D_L and D_R
            DL = 0
            if h >= 1:
                e_L = [vecs[1][0] - 2] + [det2(vecs[j-1], vecs[j+1]) - 2 for j in range(1, h)]
                dh = vecs[h][0] - vecs[h][1]
                DL = sum(e_L[j] * (q - det2(vecs[j], vecs[h+1])) for j in range(h)) - (dh - 1)
            DR = 0
            if r >= 1:
                e_R = {N - 1: vecs[N - 2][1] - 2}
                for k in range(h + 2, N - 1):
                    e_R[k] = det2(vecs[k-1], vecs[k+1]) - 2
                dh1 = vecs[h + 1][1] - vecs[h + 1][0]
                DR = sum(e_R[k] * (q - det2(vecs[h], vecs[k])) for k in range(h + 2, N)) - (dh1 - 1)

            assert -QT * q - 8 * (q - 1) == 2 * (DL + DR)
            assert DL >= 0 and DR >= 0 and q >= h + r + 1 >= 2
            min_q_all = min(min_q_all, q)
            is_min = (all(lc[j] == (j + 1, j) for j in range(1, len(lc))) and
                      all(rc_base[j] == (j + 1, j) for j in range(1, len(rc_base))))
            if is_min:
                assert DL == 0 and DR == 0 and q == h + r + 1
            else:
                assert DL + DR >= 4
                val = int(-QT * q)
                min_nonmin_val = min(min_nonmin_val, val)
                if lc == rc_base:
                    min_nonmin_sym_q = min(min_nonmin_sym_q, q)
                    min_nonmin_sym_val = min(min_nonmin_sym_val, val)
            cnt += 1

    assert min_q_all == 2
    assert min_nonmin_val == 32 and Fraction(32) > G_fn(Fraction(5, 2))
    assert min_nonmin_sym_q == 15 and min_nonmin_sym_val == 192 and Fraction(192) > G_fn(Fraction(6))
    print(f"  [PASS] Exact identity -Q_T'*q - 8(q-1) = 2(D_L + D_R) verified on {cnt} spin chains: "
          f"min q={min_q_all}, non-min >= {min_nonmin_val} > 85/4, sym non-min q>={min_nonmin_sym_q}, -Q_T'*q>={min_nonmin_sym_val} > 72")

    # 6.2 Exclusion of the two asymmetric minimal spin chains with 8(q-1) < 85/4 (i.e. q in {2, 3}):
    #     (a) (h,r) = (0,1): N=3, q=2, [(1,0),(1,2),(0,1)] (reproducing #8890 Eq. (91a))
    vecs_01 = [(1, 0), (1, 2), (0, 1)]
    for bt in [Fraction(0), Fraction(1), Fraction(5, 2), Fraction(4)]:
        _, _, _, Q, L1, L2 = compute_Nrod_charges(vecs_01, [0], {0: bt})
        F_45 = Q - L1 - L2 - Fraction(4, 5) * (L2 - L1)
        assert 90 * F_45 == (bt - 4) * (4 * bt**2 + 25 * bt + 46)
    # Clearly < 0 for all b in [0, 5/2] (in fact all b < 4)
    #     (b) (h,r) = (2,0): N=4, q=3, [(1,0),(2,1),(3,2),(0,1)] (NEW!)
    vecs_20 = [(1, 0), (2, 1), (3, 2), (0, 1)]
    for bt in [Fraction(0), Fraction(1, 2), Fraction(1), Fraction(5, 2), Fraction(10)]:
        _, _, _, Q, L1, L2 = compute_Nrod_charges(vecs_20, [2], {2: bt})
        assert 81 * (Q - L1) == -(4 * bt**3 + 15 * bt**2 - 18 * bt + 304)
    # Exact global maximum of 81*(Q' - L1') for b >= 0 is at b = 1/2 (deriv -6(2b-1)(b+3)):
    bm = Fraction(1, 2)
    max_20 = -(4 * bm**3 + 15 * bm**2 - 18 * bm + 304)
    assert max_20 == Fraction(-1197, 4) < 0
    print(f"  [PASS] Asymmetric minimal chains excluded: (0,1) via 90 F_(4/5)=(b-4)(4b^2+25b+46)<0; "
          f"(2,0) via 81(Q'-L1') <= {max_20} < 0 for all b>=0")

    # 6.3 Symmetric minimal spin chains v(m, m) (N = 2m+2, q = 2m+1):
    #     Q' >= 0 => G(b) >= -Q_T'*q = 16m.
    #     Since b < 6 => G(b) < 72, all m >= 5 (16m >= 80 > 72) are excluded!
    assert 16 * 5 == 80 > G_fn(Fraction(6))
    #     For m = 2, 3, 4: G(b) >= 32 > G(17/5) = 799/25 => b > 17/5 => k < 5/22 => k = k_e uniquely (Suite 4)!
    assert G_fn(Fraction(17, 5)) == Fraction(799, 25) < 32
    #     For m = 1 (N=4, q=3): G(b) >= 16 = G(2) => b >= 2 => k <= 1/3 => k in {k_e, k_o, k_(3,1)} (Suite 4)!
    assert G_fn(Fraction(2)) == 16
    #     Verify sharpness: all 6 remaining algebraic points on v(m,m) (m=1..4) satisfy Q' > 0, L1' = L2' < 0!
    surviving = [
        (1, "k_e",     brackets["k_e = k_(3,2)"][2], brackets["k_e = k_(3,2)"][3]),
        (1, "k_o",     brackets["k_o = k_(4,3)"][2], brackets["k_o = k_(4,3)"][3]),
        (1, "k_(3,1)", brackets["k_(3,1)"][2],       brackets["k_(3,1)"][3]),
        (2, "k_e",     brackets["k_e = k_(3,2)"][2], brackets["k_e = k_(3,2)"][3]),
        (3, "k_e",     brackets["k_e = k_(3,2)"][2], brackets["k_e = k_(3,2)"][3]),
        (4, "k_e",     brackets["k_e = k_(3,2)"][2], brackets["k_e = k_(3,2)"][3]),
    ]
    for m, rname, blo, bhi in surviving:
        vecs = [(1, 0)] + [(j + 1, j) for j in range(1, m + 1)] + [(j, j + 1) for j in range(m, 0, -1)] + [(0, 1)]
        q = 2 * m + 1
        QT, LT1, LT2, _, _, _ = compute_Nrod_charges(vecs, [], {})
        assert QT == Fraction(-16 * m, q) and LT1 == LT2
        # Exact rational monotonicity bounds over [blo, bhi]:
        Q_lb = QT + G_fn(blo) / q
        L_ub = LT1 + (Fraction(4 * m, 3) * G_fn(bhi) - d_fn(blo)) / (q**2)
        assert Q_lb > Fraction(65, 100) and L_ub < Fraction(-32, 100), (
            f"Unexpected sign at v({m},{m}) {rname}: Q_lb={float(Q_lb)}, L_ub={float(L_ub)}")
        bmid = 0.5 * (float(blo) + float(bhi))
        Qm = float(QT) + bmid * (bmid + 6) / q
        Lm = float(LT1) + (4 * m / 3 * bmid * (bmid + 6) - (2 * bmid**2 + 4 / 9 * bmid**3)) / (q**2)
        print(f"    v({m},{m}) [N={2*m+2:2d}, q={q}] at {rname:7s}: Q'={Qm:+9.5f}, L'={Lm:+9.5f}, M'={2*Qm-2*Lm:+9.5f}")
    print("  [PASS] Symmetric minimal chains v(m,m): m>=5 excluded (80>72); m=2,3,4 pinned to k_e; "
          "m=1 pinned to {k_e, k_o, k_(3,1)}; all 6 points certified Q'>0, L'<0 over Q")


# ==============================================================================
# MAIN ENTRY POINT
# ==============================================================================

def main():
    t0 = time.time()
    print("PC-004671 Verification Suite (stdlib + numpy + scipy only; exact Q arithmetic for all proof steps)")
    suite_1_geometry_and_indicial()
    suite_2_stokes_and_QT()
    suite_3_clifford_lichnerowicz()
    brackets = suite_4_sturm_resonances()
    suite_5_theorem_A(brackets)
    suite_6_theorem_B(brackets)
    dt = time.time() - t0
    print(f"\nALL 6 VERIFICATION SUITES PASSED in {dt:.2f}s.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
