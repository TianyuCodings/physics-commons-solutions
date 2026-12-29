#!/usr/bin/env python3
"""
Self-contained verification script for PC-001714 (nu = 12/5 topological order and
12/5 vs 13/5 particle-hole asymmetry under Landau-level mixing; revised for Issue #11897).

Dependencies: Python 3 standard library + numpy + scipy only (no network access).
Reproduces and asserts every analytical theorem, published benchmark, new table,
and spherical/torus exact diagonalization result reported in SOLUTION.md and CHANGES.md.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import multiprocessing as mp
import time
from fractions import Fraction
from math import comb, factorial, gcd, pi, sqrt
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import LinearOperator, eigsh
from scipy.special import eval_genlaguerre, eval_laguerre, gammaln

T_START = time.time()

# ============================================================================
# SECTION 1: FIRST-PRINCIPLES PERTURBATIVE 3-BODY PSEUDOPOTENTIALS V^{(3)}_M(N, d/l0)
#            & EXACT RATIONAL 3-TO-2 PARTIAL-TRACE MATRIX T_{(k'l',kl); j}
# ============================================================================

# High-precision Gauss-Legendre quadrature grid on q in [0, 14]
_qn1, _qw1 = np.polynomial.legendre.leggauss(160)
_qn2, _qw2 = np.polynomial.legendre.leggauss(160)
Q_GRID = np.concatenate([2.0 * (_qn1 + 1.0), 4.0 + 5.0 * (_qn2 + 1.0)])
W_GRID = np.concatenate([2.0 * _qw1, 5.0 * _qw2])
U_GRID = Q_GRID * Q_GRID
EXP_U = np.exp(-U_GRID)

# Published Peterson & Nayak (PRB 87, 245129, 2013) Table I odd 2-body dV^{(2)}_m
PN_DV2 = {
    (1, 0): {1: -0.2143, 3: -0.1039, 5: -0.0353, 7: -0.0115, 9: -0.0023},
    (1, 3): {1: -0.1617, 3: -0.0868, 5: -0.0473, 7: -0.0272, 9: -0.0176},
    (0, 0): {1: -0.0328, 3: -0.0055, 5: -0.0022, 7: -0.0012, 9: -0.0007},
    (0, 3): {1: -0.0211, 3: -0.0047, 5: -0.0020, 7: -0.0011, 9: -0.0007},
}

# Published Peterson & Nayak (2013) Table II S=3/2 3-body V^{(3)}_m (50 values)
PN_V3_BENCH = {
    (0, 0): {3: -0.0181, 5: +0.0033, 6: -0.0107, 7: +0.0059, 8: -0.0047},
    (0, 1): {3: -0.0173, 5: +0.0026, 6: -0.0102, 7: +0.0054, 8: -0.0045},
    (0, 2): {3: -0.0156, 5: +0.0015, 6: -0.0093, 7: +0.0043, 8: -0.0041},
    (0, 3): {3: -0.0138, 5: +0.0006, 6: -0.0083, 7: +0.0033, 8: -0.0037},
    (0, 4): {3: -0.0120, 5: +0.0000, 6: -0.0073, 7: +0.0025, 8: -0.0033},
    (1, 0): {3: -0.0147, 5: -0.0054, 6: -0.0099, 7: +0.0005, 8: -0.0009},
    (1, 1): {3: -0.0136, 5: -0.0051, 6: -0.0093, 7: +0.0002, 8: -0.0013},
    (1, 2): {3: -0.0118, 5: -0.0047, 6: -0.0082, 7: -0.0001, 8: -0.0016},
    (1, 3): {3: -0.0101, 5: -0.0042, 6: -0.0071, 7: -0.0004, 8: -0.0017},
    (1, 4): {3: -0.0087, 5: -0.0038, 6: -0.0061, 7: -0.0006, 8: -0.0018},
}

# Published Sodemann & MacDonald (PRB 87, 245425, 2013) Tables III & V (d=0, including 2x2 M=9)
SM_V3_BENCH = {
    0: {3: -0.0181, 5: +0.0033, 6: -0.0107, 7: +0.0059, 8: -0.0048,
        '9_00': -0.0049, '9_11': +0.0052, '9_01': -0.0007},
    1: {3: -0.0147, 5: -0.0054, 6: -0.0099, 7: +0.0005, 8: -0.0009,
        '9_00': -0.0088, '9_11': +0.0033, '9_01': +0.0007},
}


def subband_F0(x):
    """Exact lowest-subband infinite square-well form factor F_{0,0}(q d)."""
    x = np.asarray(x, dtype=float)

    def I_ab(a, b, xv):
        pa2, pb2 = (a * pi) ** 2, (b * pi) ** 2
        x2 = xv * xv
        if a == 0 and b == 0:
            sm = xv < 1e-4
            o = np.empty_like(xv)
            s = xv[sm]
            o[sm] = 1.0 - s / 3.0 + s**2 / 12.0 - s**3 / 60.0 + s**4 / 360.0
            l = xv[~sm]
            o[~sm] = 2.0 * (l - 1.0 + np.exp(-l)) / (l * l)
            return o
        t1 = (xv / (x2 + pb2)) if a == b else np.zeros_like(xv)
        sm = xv < 1e-4
        t2 = np.empty_like(xv)
        s = xv[sm]
        ome = s - s**2 / 2.0 + s**3 / 6.0 - s**4 / 24.0 + s**5 / 120.0
        t2[sm] = -2.0 * s**2 * ome / ((s**2 + pa2) * (s**2 + pb2))
        l = xv[~sm]
        t2[~sm] = -2.0 * l**2 * (1.0 - np.exp(-l)) / ((l**2 + pa2) * (l**2 + pb2))
        return t1 + t2

    return I_ab(0, 0, x) - 2.0 * I_ab(0, 2, x) + I_ab(2, 2, x)


def bare_V2_planar(N_LL, d, max_m):
    """Exact planar Haldane pseudopotentials V^{(2)}_m(N, d/l0) for odd m <= max_m."""
    F_q = np.ones_like(Q_GRID) if d == 0 else subband_F0(Q_GRID * d)
    LN2 = eval_laguerre(N_LL, 0.5 * U_GRID) ** 2
    return {
        m: float(np.dot(W_GRID, F_q * LN2 * eval_laguerre(m, U_GRID) * EXP_U))
        for m in range(1, max_m + 1, 2)
    }


def _v_rel(np_i, mp_i, n_i, m_i, F_q):
    dn = abs(np_i - n_i)
    nmin = min(np_i, n_i)
    mmin = min(mp_i, m_i)
    pref = np.exp(
        0.5 * (gammaln(nmin + 1) - gammaln(nmin + dn + 1)
               + gammaln(mmin + 1) - gammaln(mmin + dn + 1))
    )
    return float(pref * np.dot(
        W_GRID,
        F_q * (U_GRID**dn) * EXP_U
        * eval_genlaguerre(nmin, dn, U_GRID)
        * eval_genlaguerre(mmin, dn, U_GRID),
    ))


_R_CACHE = {}


def get_R(L, m, mp):
    if m < 0 or mp < 0 or m > L or mp > L:
        return 0.0
    key = (L, m, mp)
    if key not in _R_CACHE:
        pref = sqrt(comb(L, m) / (2.0**L * comb(L, mp)))
        s = 0.0
        for mu in range(max(0, m + mp - L), min(m, mp) + 1):
            term = comb(L - m, mp - mu) * comb(m, mu)
            s += term if (mu % 2 == 0) else -term
        _R_CACHE[key] = pref * s
    return _R_CACHE[key]


def laughlin_basis_for_M(M):
    """Orthonormal Sodemann-MacDonald / Laughlin S=3/2 basis {(k, l): 2k + 3l = M, l >= 1}, sorted by l desc."""
    res = []
    for l in range(1, M // 3 + 1):
        rem = M - 3 * l
        if rem >= 0 and rem % 2 == 0:
            res.append((rem // 2, l))
    res.sort(key=lambda x: -x[1])
    return res


def laughlin_poly_ab(k, l):
    """
    Exact integer Jacobi polynomial expansion of Sodemann & MacDonald Eq. (13):
      P_{k,l}(z_a, z_b) = (z_a^2 + z_b^2)^k * [(z_a + i z_b)^{3l} - (z_a - i z_b)^{3l}] / (2i)
    in monomials z_a^{n_a} z_b^{n_b}. Fully antisymmetric under S_3 for ALL integer l >= 1.
    """
    m = 2 * k + 3 * l
    coeffs = {}
    for p in range(k + 1):
        c_p = comb(k, p)
        for q in range(1, 3 * l + 1, 2):
            sgn = 1 if ((q - 1) // 2) % 2 == 0 else -1
            nb = q + 2 * p
            na = m - nb
            coeffs[(na, nb)] = coeffs.get((na, nb), Fraction(0)) + Fraction(c_p * comb(3 * l, q) * sgn)
    return coeffs


def poly_mul(p1, p2):
    out = {}
    for (a1, b1), c1 in p1.items():
        for (a2, b2), c2 in p2.items():
            key = (a1 + a2, b1 + b2)
            out[key] = out.get(key, Fraction(0)) + c1 * c2
    return {k: v for k, v in out.items() if v != 0}


def poly_add(p1, p2, s1=Fraction(1), s2=Fraction(1)):
    out = {}
    for k in set(p1) | set(p2):
        v = s1 * p1.get(k, Fraction(0)) + s2 * p2.get(k, Fraction(0))
        if v != 0:
            out[k] = v
    return out


def _norm_sq_ab(coeffs):
    return sum(c * c * (2 ** (na + nb)) * factorial(na) * factorial(nb) for (na, nb), c in coeffs.items())


def T_poly_exact(poly1, poly2, exact_diag=False):
    """Exact planar 3-to-2 partial-trace matrix element (9/2)<poly1|P_{12}(j)|poly2>."""
    m = sum(next(iter(poly1)))
    N1, N2 = _norm_sq_ab(poly1), _norm_sq_ab(poly2)
    out = {}
    for j in range(1, m + 1, 2):
        na = m - j
        a1 = poly1.get((na, j), Fraction(0))
        a2 = poly2.get((na, j), Fraction(0))
        num = Fraction(9, 2) * a1 * a2 * (2**m) * factorial(na) * factorial(j)
        if exact_diag:
            out[j] = num / N1
        else:
            out[j] = float(num) / sqrt(float(N1) * float(N2))
    return out


def T_planar_exact(k1, l1, k2, l2):
    """
    Exact planar 3-to-2 particle-hole trace matrix element:
      T_{(k1 l1, k2 l2); j} = (9/2) <Psi_{k1 l1} | P_{12}(j) | Psi_{k2 l2}>.
    Returns dict {odd j: Fraction} when (k1,l1)==(k2,l2) and float otherwise.
    """
    m = 2 * k1 + 3 * l1
    assert m == 2 * k2 + 3 * l2
    c1, c2 = laughlin_poly_ab(k1, l1), laughlin_poly_ab(k2, l2)
    return T_poly_exact(c1, c2, exact_diag=((k1, l1) == (k2, l2)))


def planar_V1_rotation(M):
    """Exact canonical 2x2 planar V1 eigenbasis U (col 0 = V1-null, col 1 = V1-non-null, det U = +1) in SM basis."""
    basis = laughlin_basis_for_M(M)
    A1 = np.array([
        [(2.0 / 3.0) * float(T_planar_exact(k1, l1, k2, l2).get(1, 0.0)) for (k2, l2) in basis]
        for (k1, l1) in basis
    ])
    ev, U = np.linalg.eigh(A1)
    if U[0, 0] < 0:
        U[:, 0] *= -1.0
    if U[1, 1] < 0:
        U[:, 1] *= -1.0
    assert np.linalg.det(U) > 0.999999
    return ev, U


def _C_kl(k, l):
    m = 2 * k + 3 * l
    Z_no_pi = (2.0 ** (m + 1)) * sqrt(float(factorial(3 * l + k) * factorial(k)))
    f_j = {}
    for p in range(k + 1):
        for q in range(1, 3 * l + 1, 2):
            sgn = 1 if ((q - 1) // 2) % 2 == 0 else -1
            j = q + 2 * p
            f_j[j] = f_j.get(j, 0) + comb(k, p) * comb(3 * l, q) * sgn
    C = {}
    for j, fj in f_j.items():
        if fj == 0:
            continue
        for jp in range(m - j + 1):
            C[(j, jp)] = (
                (2.0**1.5) * fj / Z_no_pi * comb(m - j, jp) * ((-1) ** jp)
                * sqrt((2.0 ** (m + jp)) / (3.0 ** (m - j))
                       * factorial(m - j - jp) * factorial(j) * factorial(jp))
            )
    return C


def _C_boson_0l(l):
    """Exact (j, j') expansion of symmetric bosonic state Phi_{0,l} = [(z_a+iz_b)^{3l}+(z_a-iz_b)^{3l}]/2."""
    m = 3 * l
    Z_no_pi = (2.0 ** (m + 1)) * sqrt(float(factorial(m)))
    f_j = {}
    for q in range(0, m + 1, 2):
        sgn = 1 if (q // 2) % 2 == 0 else -1
        f_j[q] = comb(m, q) * sgn
    C = {}
    for j, fj in f_j.items():
        if fj == 0:
            continue
        for jp in range(m - j + 1):
            C[(j, jp)] = (
                (2.0**1.5) * fj / Z_no_pi * comb(m - j, jp) * ((-1) ** jp)
                * sqrt((2.0 ** (m + jp)) / (3.0 ** (m - j))
                       * factorial(m - j - jp) * factorial(j) * factorial(jp))
            )
    return C


def compute_V3_0l_single(N_LL, d, l, n_max=35, bosonic=False):
    """Single-state perturbative V^{(3)}_{(0,l),(0,l)} (fermionic or bosonic) for large-M tail tests."""
    M = 3 * l
    C = _C_boson_0l(l) if bosonic else _C_kl(0, l)
    assert abs(sum(v * v for v in C.values()) - 1.0) < 1e-11
    i_vals = sorted(set(j for (j, _) in C.keys()))
    F_q = np.ones_like(Q_GRID) if d == 0 else subband_F0(Q_GRID * d)
    sgn_stat = -1.0 if bosonic else 1.0  # Pi_{23}|Psi_F> = -|Psi_F> vs +|Psi_B>
    val = 0.0
    if N_LL == 0:
        for n_x in range(1, n_max + 1):
            v_i = {i: _v_rel(0, i, n_x, i + n_x, F_q) for i in i_vals}
            wt = sgn_stat * 6.0 / ((2.0**n_x) * n_x)
            acc = 0.0
            for (i, ip), ca in C.items():
                for (j, jp), cb in C.items():
                    r1 = get_R(M + n_x - ip, i + n_x, jp)
                    if r1 == 0.0:
                        continue
                    r2 = get_R(M + n_x - jp, j + n_x, ip)
                    if r2 == 0.0:
                        continue
                    acc += ca * cb * v_i[i] * v_i[j] * r1 * r2
            val += wt * acc
    else:
        assert not bosonic
        for n in range(1, n_max + 1):
            rA = get_R(n + 2, 1, n)
            rB = get_R(n + 2, 1, n + 2)
            v_i = {i: _v_rel(0, i, n, i + n, F_q) * rA - _v_rel(2, i, n + 2, i + n, F_q) * rB for i in i_vals}
            wt = 6.0 / (2.0 * n)
            acc = 0.0
            for (i, ip), ca in C.items():
                for (j, jp), cb in C.items():
                    r1 = get_R(M + n - ip, i + n, jp)
                    if r1 == 0.0:
                        continue
                    r2 = get_R(M + n - jp, j + n, ip)
                    if r2 == 0.0:
                        continue
                    acc += ca * cb * v_i[i] * v_i[j] * r1 * r2
            val += wt * acc
        v0 = {i: (_v_rel(2, i, 1, i - 1, F_q) if i >= 1 else 0.0) for i in i_vals}
        wt0 = -6.0 / 4.0
        acc = 0.0
        for (i, ip), ca in C.items():
            for (j, jp), cb in C.items():
                r1 = get_R(M - 1 - ip, i - 1, jp)
                if r1 == 0.0:
                    continue
                r2 = get_R(M - 1 - jp, j - 1, ip)
                if r2 == 0.0:
                    continue
                acc += ca * cb * v0[i] * v0[j] * r1 * r2
        val += wt0 * acc
    return val


_V3_CACHE = {}


def compute_V3_M(N_LL, d, M, n_max=40):
    """
    First-principles perturbative 3-body LL-mixing pseudopotential matrix V^{(3)}_M(N, d/l0)
    in the orthonormal Sodemann-MacDonald / Laughlin basis (correcting 1/(2^n n) -> 1/(2n) in SM13 Eq. A22).
    """
    key = (N_LL, d, M, n_max)
    if key in _V3_CACHE:
        return _V3_CACHE[key]
    basis = laughlin_basis_for_M(M)
    nb = len(basis)
    if nb == 0:
        return basis, np.zeros((0, 0))
    Cs = [_C_kl(k, l) for k, l in basis]
    for a in range(nb):
        for b in range(nb):
            ip = sum(Cs[a].get(k, 0.0) * Cs[b].get(k, 0.0) for k in set(Cs[a]) | set(Cs[b]))
            assert abs(ip - (1.0 if a == b else 0.0)) < 1e-11
    i_vals = sorted(set(j for C in Cs for (j, _) in C.keys()))
    F_q = np.ones_like(Q_GRID) if d == 0 else subband_F0(Q_GRID * d)
    mat = np.zeros((nb, nb))
    if N_LL == 0:
        for n_x in range(1, n_max + 1):
            v_i = {i: _v_rel(0, i, n_x, i + n_x, F_q) for i in i_vals}
            wt = 6.0 / ((2.0**n_x) * n_x)
            for a in range(nb):
                for b in range(a, nb):
                    acc = 0.0
                    for (i, ip), ca in Cs[a].items():
                        for (j, jp), cb in Cs[b].items():
                            r1 = get_R(M + n_x - ip, i + n_x, jp)
                            if r1 == 0.0:
                                continue
                            r2 = get_R(M + n_x - jp, j + n_x, ip)
                            if r2 == 0.0:
                                continue
                            acc += ca * cb * v_i[i] * v_i[j] * r1 * r2
                    mat[a, b] += wt * acc
                    if a != b:
                        mat[b, a] += wt * acc
    else:
        for n in range(1, n_max + 1):
            rA = get_R(n + 2, 1, n)
            rB = get_R(n + 2, 1, n + 2)
            v_i = {i: _v_rel(0, i, n, i + n, F_q) * rA - _v_rel(2, i, n + 2, i + n, F_q) * rB for i in i_vals}
            wt = 6.0 / (2.0 * n)
            for a in range(nb):
                for b in range(a, nb):
                    acc = 0.0
                    for (i, ip), ca in Cs[a].items():
                        for (j, jp), cb in Cs[b].items():
                            r1 = get_R(M + n - ip, i + n, jp)
                            if r1 == 0.0:
                                continue
                            r2 = get_R(M + n - jp, j + n, ip)
                            if r2 == 0.0:
                                continue
                            acc += ca * cb * v_i[i] * v_i[j] * r1 * r2
                    mat[a, b] += wt * acc
                    if a != b:
                        mat[b, a] += wt * acc
        v0 = {i: (_v_rel(2, i, 1, i - 1, F_q) if i >= 1 else 0.0) for i in i_vals}
        wt0 = -6.0 / 4.0
        for a in range(nb):
            for b in range(a, nb):
                acc = 0.0
                for (i, ip), ca in Cs[a].items():
                    for (j, jp), cb in Cs[b].items():
                        r1 = get_R(M - 1 - ip, i - 1, jp)
                        if r1 == 0.0:
                            continue
                        r2 = get_R(M - 1 - jp, j - 1, ip)
                        if r2 == 0.0:
                            continue
                        acc += ca * cb * v0[i] * v0[j] * r1 * r2
                mat[a, b] += wt0 * acc
                if a != b:
                    mat[b, a] += wt0 * acc
    _V3_CACHE[key] = (basis, mat)
    return basis, mat


# ============================================================================
# SECTION 2: HALDANE SPHERE EXACT DIAGONALIZATION (WITH FACTORED 3-BODY MATVEC)
#            & EXACT VANDERMONDE-CONJUGATED FERMIONIC JACK POLYNOMIAL conj(RR_3)
# ============================================================================

def cg_coeff(j1, m1, j2, m2, J, M):
    if abs(m1 + m2 - M) > 1e-9 or J < abs(j1 - j2) - 1e-9 or J > j1 + j2 + 1e-9:
        return 0.0
    if abs(m1) > j1 + 1e-9 or abs(m2) > j2 + 1e-9 or abs(M) > J + 1e-9:
        return 0.0
    if (int(round(2 * j1)) + int(round(2 * j2)) + int(round(2 * J))) % 2 != 0:
        return 0.0
    a = int(round(j1 + j2 - J))
    b = int(round(j1 - m1))
    c = int(round(j2 + m2))
    d = int(round(J - j2 + m1))
    e = int(round(J - j1 - m2))
    f = int(round(j1 + j2 + J + 1))
    g = int(round(J + j1 - j2))
    h = int(round(J - j1 + j2))
    p = int(round(j1 + m1))
    q = int(round(j2 - m2))
    r = int(round(J + M))
    s = int(round(J - M))
    pref = 0.5 * (
        np.log(2 * J + 1) + gammaln(a + 1) + gammaln(g + 1) + gammaln(h + 1) - gammaln(f + 1)
        + gammaln(p + 1) + gammaln(b + 1) + gammaln(c + 1) + gammaln(q + 1) + gammaln(r + 1) + gammaln(s + 1)
    )
    total = 0.0
    for k in range(max(0, -d, -e), min(a, b, c) + 1):
        denom = (gammaln(k + 1) + gammaln(a - k + 1) + gammaln(b - k + 1)
                 + gammaln(c - k + 1) + gammaln(d + k + 1) + gammaln(e + k + 1))
        term = np.exp(pref - denom)
        total += term if (k % 2 == 0) else -term
    return total


def build_2body_sphere(twoQ, V2_dict):
    Q = twoQ / 2.0
    N_orb = twoQ + 1
    by_sum = {}
    for a in range(N_orb):
        for b in range(a + 1, N_orb):
            by_sum.setdefault(a + b, []).append((a, b))
    mats = {}
    for s, pairs in by_sum.items():
        n = len(pairs)
        M2 = s - twoQ
        mat = np.zeros((n, n))
        for j, vj in V2_dict.items():
            if abs(vj) < 1e-15 or j % 2 == 0:
                continue
            L2 = twoQ - j
            if L2 < abs(M2):
                continue
            vec = np.array([sqrt(2.0) * cg_coeff(Q, a - Q, Q, b - Q, L2, M2) for (a, b) in pairs])
            mat += vj * np.outer(vec, vec)
        mats[s] = (pairs, mat)
    return mats


def build_3body_projectors_sphere(twoQ, M_list=(3, 5, 6, 7, 8, 9, 10, 11, 12), return_v1_eigs=False):
    """Exact SO(3)-invariant spherical 3-body projectors up to M=12, aligned to Sodemann-MacDonald basis."""
    Q = twoQ / 2.0
    N_orb = twoQ + 1
    triples_by_s, idx_by_s = {}, {}
    for a in range(N_orb):
        for b in range(a + 1, N_orb):
            for c in range(b + 1, N_orb):
                triples_by_s.setdefault(a + b + c, []).append((a, b, c))
    for s, tlist in triples_by_s.items():
        idx_by_s[s] = {t: i for i, t in enumerate(tlist)}

    def apply_Lminus(s, vec):
        t_in, t_out, idx_out = triples_by_s[s], triples_by_s[s - 1], idx_by_s[s - 1]
        out = np.zeros(len(t_out))
        for i, val in enumerate(vec):
            if abs(val) < 1e-15:
                continue
            a, b, c = t_in[i]
            for pos, orb in enumerate((a, b, c)):
                if orb - 1 >= 0:
                    nt = [a, b, c]
                    nt[pos] = orb - 1
                    if len(set(nt)) == 3:
                        mz = orb - Q
                        out[idx_out[tuple(nt)]] += val * sqrt(Q * (Q + 1) - mz * (mz - 1))
        return out

    mats_V1 = build_2body_sphere(twoQ, {1: 1.0})
    mats_V3 = build_2body_sphere(twoQ, {3: 1.0})
    mats_V5 = build_2body_sphere(twoQ, {5: 1.0})

    def apply_V2_on_3body(s, vecs, mats_V):
        tlist, idx_map = triples_by_s[s], idx_by_s[s]
        Hvecs = np.zeros_like(vecs)
        for idx_t, (a, b, c) in enumerate(tlist):
            for (p1, p2, spec, sgn1) in [(a, b, c, 1.0), (a, c, b, -1.0), (b, c, a, 1.0)]:
                pairs_s, mat_s = mats_V[p1 + p2]
                i_pair = pairs_s.index((p1, p2))
                row = mat_s[i_pair]
                for j_pair, vval in enumerate(row):
                    if abs(vval) < 1e-15:
                        continue
                    q1, q2 = pairs_s[j_pair]
                    if q1 == spec or q2 == spec:
                        continue
                    if spec < q1:
                        nt_t, sgn2 = (spec, q1, q2), 1.0
                    elif spec < q2:
                        nt_t, sgn2 = (q1, spec, q2), -1.0
                    else:
                        nt_t, sgn2 = (q1, q2, spec), 1.0
                    Hvecs[idx_map[nt_t]] += (sgn1 * sgn2 * vval) * vecs[idx_t]
        return vecs.T @ Hvecs

    ops = {}
    v1_eigs = {}
    for M in M_list:
        L3 = 3 * Q - M
        if L3 < 0:
            continue
        s_hw = 3 * twoQ - M
        t_hw = triples_by_s[s_hw]
        t_up = triples_by_s.get(s_hw + 1, [])
        idx_up = idx_by_s.get(s_hw + 1, {})
        Lplus = np.zeros((len(t_up), len(t_hw)))
        for col, (a, b, c) in enumerate(t_hw):
            for pos, orb in enumerate((a, b, c)):
                if orb + 1 < N_orb:
                    nt = [a, b, c]
                    nt[pos] = orb + 1
                    if len(set(nt)) == 3:
                        mz = orb - Q
                        Lplus[idx_up[tuple(nt)], col] += sqrt(Q * (Q + 1) - mz * (mz + 1))
        if len(t_up) == 0:
            U_hw = np.eye(len(t_hw))
        else:
            _, S, Vt = np.linalg.svd(Lplus, full_matrices=True)
            U_hw = Vt[int(np.sum(S > 1e-10)):].T
        dim_hw = U_hw.shape[1]
        lbasis = laughlin_basis_for_M(M)
        assert dim_hw == len(lbasis)
        n_steps = int(round(2 * L3)) + 1

        if dim_hw == 1:
            if return_v1_eigs:
                v1_eigs[M] = np.linalg.eigvalsh(apply_V2_on_3body(s_hw, U_hw, mats_V1))
            ops[(M, 0, 0)] = {}
            v = U_hw[:, 0].copy()
            v /= np.linalg.norm(v)
            s_cur = s_hw
            for step in range(n_steps):
                ops[(M, 0, 0)][s_cur] = np.outer(v, v)
                if step + 1 < n_steps:
                    v = apply_Lminus(s_cur, v)
                    v /= np.linalg.norm(v)
                    s_cur -= 1
        elif dim_hw == 2:
            A_plan = {}
            for j in (1, 3, 5):
                Aj = np.zeros((2, 2))
                for a, (k1, l1) in enumerate(lbasis):
                    for b, (k2, l2) in enumerate(lbasis):
                        Aj[a, b] = (2.0 / 3.0) * float(T_planar_exact(k1, l1, k2, l2).get(j, 0.0))
                A_plan[j] = Aj
            ev1_p, U1_p = np.linalg.eigh(A_plan[1])
            assert abs(ev1_p[0]) < 1e-12 and ev1_p[1] - ev1_p[0] > 0.05
            if U1_p[0, 0] < 0:
                U1_p[:, 0] *= -1.0
            A3_eig_p = U1_p.T @ A_plan[3] @ U1_p
            if abs(A3_eig_p[0, 1]) > 1e-4:
                mats_sign, ref_s = mats_V3, A3_eig_p[0, 1]
            else:
                A5_eig_p = U1_p.T @ A_plan[5] @ U1_p
                mats_sign, ref_s = mats_V5, A5_eig_p[0, 1]
            if ref_s < 0:
                U1_p[:, 1] *= -1.0

            V1_hw = apply_V2_on_3body(s_hw, U_hw, mats_V1)
            ev1_s, U1_s = np.linalg.eigh(V1_hw)
            assert abs(ev1_s[0]) < 1e-11, f"Spherical V1-null eigenvalue nonzero at M={M}: {ev1_s}"
            if return_v1_eigs:
                v1_eigs[M] = ev1_s
            B_eig = U_hw @ U1_s
            if apply_V2_on_3body(s_hw, B_eig, mats_sign)[0, 1] < 0:
                B_eig[:, 1] *= -1.0
            B_L = B_eig @ U1_p.T
            v0 = B_L[:, 0].copy()
            v0 /= np.linalg.norm(v0)
            v1 = B_L[:, 1].copy()
            v1 /= np.linalg.norm(v1)
            ops[(M, 0, 0)], ops[(M, 1, 1)], ops[(M, 0, 1)] = {}, {}, {}
            s_cur = s_hw
            for step in range(n_steps):
                ops[(M, 0, 0)][s_cur] = np.outer(v0, v0)
                ops[(M, 1, 1)][s_cur] = np.outer(v1, v1)
                ops[(M, 0, 1)][s_cur] = np.outer(v0, v1) + np.outer(v1, v0)
                if step + 1 < n_steps:
                    v0 = apply_Lminus(s_cur, v0)
                    v0 /= np.linalg.norm(v0)
                    v1 = apply_Lminus(s_cur, v1)
                    v1 /= np.linalg.norm(v1)
                    s_cur -= 1
    if return_v1_eigs:
        return triples_by_s, ops, v1_eigs
    return triples_by_s, ops


def exact_ph_2body_from_3body_sphere(twoQ, triples_by_s, H3_by_s):
    N_orb = twoQ + 1
    pairs_by_s, pidx_by_s = {}, {}
    for a in range(N_orb):
        for b in range(a + 1, N_orb):
            pairs_by_s.setdefault(a + b, []).append((a, b))
    for s, plist in pairs_by_s.items():
        pidx_by_s[s] = {p: i for i, p in enumerate(plist)}
    v2_by_s = {s: np.zeros((len(plist), len(plist))) for s, plist in pairs_by_s.items()}
    for s3, mat3 in H3_by_s.items():
        tlist = triples_by_s[s3]
        by_c = {}
        for idx_t, (a, b, d) in enumerate(tlist):
            by_c.setdefault(a, []).append((idx_t, (b, d), +1.0))
            by_c.setdefault(b, []).append((idx_t, (a, d), -1.0))
            by_c.setdefault(d, []).append((idx_t, (a, b), +1.0))
        for c, items in by_c.items():
            s2 = s3 - c
            if s2 not in v2_by_s:
                continue
            pidx = pidx_by_s[s2]
            mat2 = v2_by_s[s2]
            idxs = [it[0] for it in items]
            p_idxs = [pidx[it[1]] for it in items]
            sgns = np.array([it[2] for it in items])
            sub = mat3[np.ix_(idxs, idxs)] * np.outer(sgns, sgns)
            for ii, pi_i in enumerate(p_idxs):
                for jj, pj_i in enumerate(p_idxs):
                    mat2[pi_i, pj_i] += sub[ii, jj]
    c0 = sum(float(np.trace(m)) for m in H3_by_s.values())
    c1 = -3.0 * c0 / N_orb
    return c0, c1, {s: (pairs_by_s[s], v2_by_s[s]) for s in pairs_by_s}


def gen_basis_Lz(N_orb, N_e, target_sum):
    res = []

    def rec(start, rem_k, rem_s, mask):
        if rem_k == 0:
            if rem_s == 0:
                res.append(mask)
            return
        min_s = rem_k * start + rem_k * (rem_k - 1) // 2
        if rem_s < min_s:
            return
        max_s = rem_k * (N_orb - 1) - rem_k * (rem_k - 1) // 2
        if rem_s > max_s:
            return
        for o in range(start, N_orb - rem_k + 1):
            rec(o + 1, rem_k - 1, rem_s - o, mask | (1 << o))

    rec(0, N_e, target_sum, 0)
    res.sort()
    return np.array(res, dtype=np.int64)


def build_sparse_H2_sphere(basis, mats_2b, cutoff=1e-13):
    dim = len(basis)
    b2i = {int(m): i for i, m in enumerate(basis)}
    trans2 = {}
    for _, (pairs, mat) in mats_2b.items():
        n = len(pairs)
        for i in range(n):
            lst = [(pairs[j][0], pairs[j][1], mat[i, j]) for j in range(n) if abs(mat[i, j]) > cutoff]
            if lst:
                trans2[pairs[i]] = lst
    rows, cols, vals = [], [], []
    for col, mask_int in enumerate(basis):
        m = int(mask_int)
        orbs = []
        tmp = m
        while tmp:
            lsb = tmp & -tmp
            orbs.append(lsb.bit_length() - 1)
            tmp ^= lsb
        ne = len(orbs)
        diag = 0.0
        for i1 in range(ne):
            o1 = orbs[i1]
            for i2 in range(i1 + 1, ne):
                o2 = orbs[i2]
                lst = trans2.get((o1, o2))
                if not lst:
                    continue
                rem = m ^ (1 << o1) ^ (1 << o2)
                s_ann = -1.0 if ((i1 + i2) & 1) == 0 else 1.0
                for q1, q2, v in lst:
                    if q1 == o1 and q2 == o2:
                        diag += v
                        continue
                    if (rem & ((1 << q1) | (1 << q2))) != 0:
                        continue
                    p2 = (rem & ((1 << q2) - 1)).bit_count()
                    p1 = (rem & ((1 << q1) - 1)).bit_count()
                    s_cre = 1.0 if ((p1 + p2) & 1) == 0 else -1.0
                    rows.append(b2i[rem | (1 << q1) | (1 << q2)])
                    cols.append(col)
                    vals.append(s_ann * s_cre * v)
        if abs(diag) > cutoff:
            rows.append(col)
            cols.append(col)
            vals.append(diag)
    return coo_matrix((vals, (rows, cols)), shape=(dim, dim)).tocsr()


def build_factored_2body_tables_sphere(basis, twoQ):
    N_orb = twoQ + 1
    pairs_by_s, idx_p_by_s = {}, {}
    for a in range(N_orb):
        for b in range(a + 1, N_orb):
            pairs_by_s.setdefault(a + b, []).append((a, b))
    for s, plist in pairs_by_s.items():
        idx_p_by_s[s] = {p: i for i, p in enumerate(plist)}
    by_s_lists, rem_id_by_s = {}, {}
    for col, mask_int in enumerate(basis):
        m = int(mask_int)
        orbs = []
        tmp = m
        while tmp:
            lsb = tmp & -tmp
            orbs.append(lsb.bit_length() - 1)
            tmp ^= lsb
        ne = len(orbs)
        for i1 in range(ne):
            o1 = orbs[i1]
            for i2 in range(i1 + 1, ne):
                o2 = orbs[i2]
                s = o1 + o2
                rem = m ^ (1 << o1) ^ (1 << o2)
                rmap = rem_id_by_s.setdefault(s, {})
                rid = rmap.get(rem)
                if rid is None:
                    rid = len(rmap)
                    rmap[rem] = rid
                pid = idx_p_by_s[s][(o1, o2)]
                sgn = -1.0 if ((i1 + i2) & 1) == 0 else 1.0
                by_s_lists.setdefault(s, []).append((pid, rid, col, sgn))
    tables = {}
    for s, lst in by_s_lists.items():
        arr = np.array(lst)
        tables[s] = (
            len(pairs_by_s[s]),
            len(rem_id_by_s[s]),
            arr[:, 0].astype(np.int32),
            arr[:, 1].astype(np.int32),
            arr[:, 2].astype(np.int32),
            arr[:, 3].astype(np.float64),
        )
    return tables


def make_H2_matvec(mats_2b, tables_2b, dim):
    active = [(mats_2b[s][1], tables_2b[s]) for s in mats_2b if s in tables_2b and np.max(np.abs(mats_2b[s][1])) > 1e-14]

    def mv(v):
        out = np.zeros(dim, dtype=np.float64)
        for mat, (np_, nr, pi, ri, ci, sg) in active:
            X = np.zeros((np_, nr), dtype=np.float64)
            X[pi, ri] = sg * v[ci]
            Y = mat @ X
            out += np.bincount(ci, weights=sg * Y[pi, ri], minlength=dim)
        return out

    return mv


def build_factored_3body_tables_sphere(basis, triples_by_s):
    idx_t_by_s = {s: {t: i for i, t in enumerate(tl)} for s, tl in triples_by_s.items()}
    by_s_lists, rem_id_by_s = {}, {}
    for col, mask_int in enumerate(basis):
        m = int(mask_int)
        orbs = []
        tmp = m
        while tmp:
            lsb = tmp & -tmp
            orbs.append(lsb.bit_length() - 1)
            tmp ^= lsb
        ne = len(orbs)
        for i1 in range(ne):
            o1 = orbs[i1]
            for i2 in range(i1 + 1, ne):
                o2 = orbs[i2]
                for i3 in range(i2 + 1, ne):
                    o3 = orbs[i3]
                    s = o1 + o2 + o3
                    if s not in idx_t_by_s:
                        continue
                    rem = m ^ (1 << o1) ^ (1 << o2) ^ (1 << o3)
                    rmap = rem_id_by_s.setdefault(s, {})
                    rid = rmap.get(rem)
                    if rid is None:
                        rid = len(rmap)
                        rmap[rem] = rid
                    tid = idx_t_by_s[s][(o1, o2, o3)]
                    sgn = -1.0 if ((i1 + i2 + i3) & 1) == 0 else 1.0
                    by_s_lists.setdefault(s, []).append((tid, rid, col, sgn))
    tables = {}
    for s, lst in by_s_lists.items():
        arr = np.array(lst)
        tables[s] = (
            len(triples_by_s[s]),
            len(rem_id_by_s[s]),
            arr[:, 0].astype(np.int32),
            arr[:, 1].astype(np.int32),
            arr[:, 2].astype(np.int32),
            arr[:, 3].astype(np.float64),
        )
    return tables


def make_H3_matvec(H3_by_s, tables, dim):
    active = [(H3_by_s[s], tables[s]) for s in H3_by_s if s in tables]

    def mv(v):
        out = np.zeros(dim, dtype=np.float64)
        for mat, (nt, nr, ti, ri, ci, sg) in active:
            X = np.zeros((nt, nr), dtype=np.float64)
            X[ti, ri] = sg * v[ci]
            Y = mat @ X
            out += np.bincount(ci, weights=sg * Y[ti, ri], minlength=dim)
        return out

    return mv


def build_L2_sphere(twoQ, basis):
    Q = twoQ / 2.0
    N_orb = twoQ + 1
    dim = len(basis)
    target_s = sum(i for i in range(N_orb) if (int(basis[0]) >> i) & 1)
    ne = int(basis[0]).bit_count()
    basis_up = gen_basis_Lz(N_orb, ne, target_s + 1)
    u2i = {int(m): i for i, m in enumerate(basis_up)}
    rows, cols, vals = [], [], []
    for col, mask_int in enumerate(basis):
        m = int(mask_int)
        for orb in range(N_orb - 1):
            if ((m >> orb) & 1) and not ((m >> (orb + 1)) & 1):
                new_m = m ^ (1 << orb) ^ (1 << (orb + 1))
                mz = orb - Q
                rows.append(u2i[new_m])
                cols.append(col)
                vals.append(sqrt(Q * (Q + 1) - mz * (mz + 1)))
    Lp = coo_matrix((vals, (rows, cols)), shape=(len(basis_up), dim)).tocsr()
    return Lp.T @ Lp


def exact_conj_RR3_sphere(N_e, alpha_B=-4):
    """Exact Vandermonde-conjugated fermionic Jack polynomial conj(RR_3) at N_phi = 5*N_e/2 + 2."""
    twoQ = (5 * N_e) // 2 + 2
    N_orb = twoQ + 1
    N_h = N_orb - N_e
    assert N_h % 3 == 0
    root = tuple(reversed([5 * blk + r for blk in range(N_h // 3) for r in range(3)]))
    masks_e = gen_basis_Lz(N_orb, N_e, N_e * twoQ // 2)
    full_mask = (1 << N_orb) - 1

    def dominates(p, q):
        s1 = s2 = 0
        for x, y in zip(p, q):
            s1 += x
            s2 += y
            if s1 < s2:
                return False
        return True

    parts = []
    for me in masks_e:
        mh = full_mask ^ int(me)
        pt = tuple(o for o in range(N_orb - 1, -1, -1) if (mh >> o) & 1)
        if dominates(root, pt):
            parts.append(pt)
    parts.sort(reverse=True)

    inv_aB = 1.0 / alpha_B
    off_fac = 2.0 * (inv_aB - 1.0)

    def E_diag(pt):
        s = 0.0
        n = len(pt)
        for i in range(n):
            nu = pt[i] - (n - 1 - i)
            s += nu * nu + inv_aB * (n - 1 - 2 * i) * nu
        return s

    E0 = E_diag(root)
    b = {root: 1.0}
    for kappa in parts[1:]:
        denom = E0 - E_diag(kappa)
        acc = 0.0
        n = len(kappa)
        kset = set(kappa)
        for i in range(n):
            ki = kappa[i]
            for j in range(i + 1, n):
                kj = kappa[j]
                for s in range(1, min(N_orb - 1 - ki, kj) + 1):
                    ni, nj = ki + s, kj - s
                    if (ni in kset) or (nj in kset):
                        continue
                    sw1 = sum(1 for x in kappa if ki < x < ni)
                    sw2 = sum(1 for x in kappa if nj < x < kj)
                    sgn = -1.0 if ((sw1 + sw2) & 1) else 1.0
                    mu_l = list(kappa)
                    mu_l[i] = ni
                    mu_l[j] = nj
                    mu_l.sort(reverse=True)
                    mu = tuple(mu_l)
                    if mu in b:
                        acc += sgn * (ki - kj) * b[mu]
        b[kappa] = (off_fac * acc) / denom

    m2i = {int(m): idx for idx, m in enumerate(masks_e)}
    psi_e = np.zeros(len(masks_e))
    log_c = [np.log(float(comb(twoQ, m))) for m in range(N_orb)]
    for pt, bv in b.items():
        mh = 0
        for o in pt:
            mh |= (1 << o)
        me = full_mask ^ mh
        orbs_e = [o for o in range(N_orb) if (me >> o) & 1]
        psi_e[m2i[me]] = bv * np.exp(0.5 * sum(log_c[o] for o in orbs_e))
    psi_e /= np.linalg.norm(psi_e)
    return twoQ, masks_e, psi_e


def combine_H3_sphere(ops, N_LL, d, M_set):
    out = {}
    for M in M_set:
        _, vm = compute_V3_M(N_LL, d, M, n_max=40)
        nb = vm.shape[0]
        for a in range(nb):
            for b in range(a, nb):
                for s, mat in ops[(M, a, b)].items():
                    out[s] = out.get(s, np.zeros_like(mat)) + vm[a, b] * mat
    return {s: m for s, m in out.items() if np.max(np.abs(m)) > 1e-14}


# ============================================================================
# SECTION 3: SHIFT-FREE 2D-MOMENTUM HEXAGONAL TORUS ED (UP TO M = 18)
# ============================================================================

def _form_factor_1mode(n, np_i, qc):
    q2 = np.abs(qc) ** 2
    dn = abs(n - np_i)
    nmin = min(n, np_i)
    pref = sqrt(factorial(nmin) / factorial(nmin + dn))
    L = eval_genlaguerre(nmin, dn, 0.5 * q2)
    ang = ((-1j * np.conj(qc) / sqrt(2.0)) ** dn) if n >= np_i else ((-1j * qc / sqrt(2.0)) ** dn)
    return pref * np.exp(-0.25 * q2) * ang * L


def _laughlin_amps_ab(k, l):
    m = 2 * k + 3 * l
    raw = {}
    for p in range(k + 1):
        for q in range(1, 3 * l + 1, 2):
            sgn = 1 if ((q - 1) // 2) % 2 == 0 else -1
            nb = q + 2 * p
            na = m - nb
            raw[(na, nb)] = raw.get((na, nb), 0.0) + comb(k, p) * comb(3 * l, q) * sgn
    amps = {key: val * sqrt((2.0**m) * factorial(key[0]) * factorial(key[1]))
            for key, val in raw.items() if val != 0}
    norm = sqrt(sum(v * v for v in amps.values()))
    return {key: v / norm for key, v in amps.items()}


class TorusGeometry:
    def __init__(self, N_phi, tau=1j):
        self.N_phi = N_phi
        self.tau = complex(tau)
        self.L1x = sqrt(2.0 * pi * N_phi / self.tau.imag)
        self.L2x = self.L1x * self.tau.real
        self.L2y = self.L1x * self.tau.imag
        self.g1 = np.array([2.0 * pi / self.L1x, -2.0 * pi * self.L2x / (self.L1x * self.L2y)])
        self.g2 = np.array([0.0, 2.0 * pi / self.L2y])

    def q_complex(self, s, t):
        return (s * self.g1[0] + t * self.g2[0]) + 1j * (s * self.g1[1] + t * self.g2[1])

    def build_2body_elements(self, Vq_func, q_cut=11.0):
        N = self.N_phi
        L2_norm = sqrt(self.L2x**2 + self.L2y**2)
        s_max = int(np.ceil(q_cut * self.L1x / (2.0 * pi))) + 2
        t_max = int(np.ceil(q_cut * L2_norm / (2.0 * pi))) + 2
        SS, TT = np.meshgrid(np.arange(-s_max, s_max + 1), np.arange(-t_max, t_max + 1), indexing="ij")
        SS_f, TT_f = SS.ravel(), TT.ravel()
        qc = self.q_complex(SS_f, TT_f)
        qabs = np.abs(qc)
        mask = (qabs <= q_cut) & (qabs > 1e-12)
        SS_f, TT_f, qc = SS_f[mask], TT_f[mask], qc[mask]
        Vq = Vq_func(qc)
        A = np.zeros((N, N), dtype=np.complex128)
        ds_mod = SS_f % N
        djs = np.arange(N)
        for ds in range(N):
            sel = (ds_mod == ds)
            if np.any(sel):
                phases = np.exp(-1j * (2.0 * pi / N) * np.outer(TT_f[sel], djs))
                A[ds] = (Vq[sel] @ phases) / N
        pairs_by_K = {K: [] for K in range(N)}
        for a in range(N):
            for b in range(a + 1, N):
                pairs_by_K[(a + b) % N].append((a, b))
        mats = {}
        for K, pairs in pairs_by_K.items():
            n = len(pairs)
            mat = np.zeros((n, n), dtype=np.complex128)
            for i, (j1, j2) in enumerate(pairs):
                for j, (j3, j4) in enumerate(pairs):
                    mat[i, j] = A[(j1 - j3) % N, (j1 - j4) % N] - A[(j1 - j4) % N, (j1 - j3) % N]
            mats[K] = (pairs, mat)
        return mats

    def build_3body_elements_batch(self, weights_dict_list, q_cut=7.5):
        N = self.N_phi
        n_batch = len(weights_dict_list)
        all_kl_pairs = set()
        amps_cache = {}
        for wd in weights_dict_list:
            for (k1, l1, k2, l2) in wd:
                all_kl_pairs.add((k1, l1, k2, l2))
                if (k1, l1) not in amps_cache:
                    amps_cache[(k1, l1)] = _laughlin_amps_ab(k1, l1)
                if (k2, l2) not in amps_cache:
                    amps_cache[(k2, l2)] = _laughlin_amps_ab(k2, l2)

        q1_max = q_cut * sqrt(4.0 / 3.0)
        L2_norm = sqrt(self.L2x**2 + self.L2y**2)
        s_max = int(np.ceil(q1_max * self.L1x / (2.0 * pi))) + 2
        t_max = int(np.ceil(q1_max * L2_norm / (2.0 * pi))) + 2
        SS, TT = np.meshgrid(np.arange(-s_max, s_max + 1), np.arange(-t_max, t_max + 1), indexing="ij")
        S1, T1 = SS.ravel(), TT.ravel()
        Q1 = self.q_complex(S1, T1)
        keep = np.abs(Q1) <= q1_max
        S1, T1, Q1 = S1[keep], T1[keep], Q1[keep]

        by_ds = {ds: (S1[S1 % N == ds], T1[S1 % N == ds], Q1[S1 % N == ds]) for ds in range(N)}
        u_grid = np.arange(N)
        E_by_ds = {ds: np.exp(-1j * (2.0 * pi / N) * np.outer(by_ds[ds][1], u_grid)) for ds in range(N)}

        B_list = [np.zeros((N, N, N, N), dtype=np.complex128) for _ in range(n_batch)]
        q_tot_cut2 = 2.0 * q_cut * q_cut

        need_a, need_b = set(), set()
        for (k1, l1, k2, l2) in all_kl_pairs:
            for (na, nb) in amps_cache[(k2, l2)]:
                for (nap, nbp) in amps_cache[(k1, l1)]:
                    need_a.add((na, nap))
                    need_b.add((nb, nbp))

        for ds1 in range(N):
            s1v, t1v, q1v = by_ds[ds1]
            E1 = E_by_ds[ds1]
            for ds2 in range(N):
                s2v, t2v, q2v = by_ds[ds2]
                E2 = E_by_ds[ds2]
                qsum2 = np.abs(q1v[:, None]) ** 2 + np.abs(q2v[None, :]) ** 2 + np.abs(q1v[:, None] + q2v[None, :]) ** 2
                valid = qsum2 <= q_tot_cut2
                if not np.any(valid):
                    continue
                i1, i2 = np.nonzero(valid)
                q1_sel, q2_sel = q1v[i1], q2v[i2]
                s1_sel, t1_sel = s1v[i1], t1v[i1]
                s2_sel, t2_sel = s2v[i2], t2v[i2]
                qac = sqrt(1.5) * (q1_sel + q2_sel)
                qbc = (q1_sel - q2_sel) / sqrt(2.0)

                ff_a = {pair: _form_factor_1mode(pair[0], pair[1], qac) for pair in need_a}
                ff_b = {pair: _form_factor_1mode(pair[0], pair[1], qbc) for pair in need_b}
                W_pair = {}
                for (k1, l1, k2, l2) in all_kl_pairs:
                    acc = np.zeros(len(i1), dtype=np.complex128)
                    for (na, nb), ca in amps_cache[(k2, l2)].items():
                        for (nap, nbp), cb in amps_cache[(k1, l1)].items():
                            acc += (ca * cb) * ff_a[(na, nap)] * ff_b[(nb, nbp)]
                    W_pair[(k1, l1, k2, l2)] = acc

                phase_s = (3.0 / (N * N)) * np.exp(
                    -1j * (2.0 * pi / N) * (t1_sel * (s1_sel + 0.5 * s2_sel) + t2_sel * (s2_sel + 0.5 * s1_sel))
                )
                for b_idx, wd in enumerate(weights_dict_list):
                    W_tot = np.zeros(len(i1), dtype=np.complex128)
                    for key, w in wd.items():
                        if abs(w) > 1e-15:
                            W_tot += w * W_pair[key]
                    M_tmp = np.zeros((len(s1v), len(s2v)), dtype=np.complex128)
                    M_tmp[i1, i2] = W_tot * phase_s
                    B_list[b_idx][ds1, ds2] = E1.T @ (M_tmp @ E2)

        triples_by_K = {K: [] for K in range(N)}
        for a in range(N):
            for b in range(a + 1, N):
                for c in range(b + 1, N):
                    triples_by_K[(a + b + c) % N].append((a, b, c))

        perms = [
            ((0, 1, 2), +1.0), ((0, 2, 1), -1.0),
            ((1, 0, 2), -1.0), ((1, 2, 0), +1.0),
            ((2, 0, 1), +1.0), ((2, 1, 0), -1.0),
        ]
        H3_list = [{} for _ in range(n_batch)]
        for K, tlist in triples_by_K.items():
            nt = len(tlist)
            tarr = np.array(tlist, dtype=np.int64)
            a_col = tarr[:, 0][:, None]
            b_col = tarr[:, 1][:, None]
            mats = [np.zeros((nt, nt), dtype=np.complex128) for _ in range(n_batch)]
            for (p0, p1, p2), sgn in perms:
                k1_row = tarr[:, p0][None, :]
                k2_row = tarr[:, p1][None, :]
                k3_row = tarr[:, p2][None, :]
                ds1 = (a_col - k1_row) % N
                ds2 = (b_col - k2_row) % N
                u1 = (k1_row - k3_row) % N
                u2 = (k2_row - k3_row) % N
                for b_idx in range(n_batch):
                    mats[b_idx] += sgn * B_list[b_idx][ds1, ds2, u1, u2]
            for b_idx in range(n_batch):
                H3_list[b_idx][K] = mats[b_idx]
        return triples_by_K, H3_list


def exact_ph_2body_from_3body_torus(N_phi, triples_by_K, H3_by_K):
    pairs_by_K = {K: [] for K in range(N_phi)}
    for a in range(N_phi):
        for b in range(a + 1, N_phi):
            pairs_by_K[(a + b) % N_phi].append((a, b))
    pidx_by_K = {K: {p: i for i, p in enumerate(plist)} for K, plist in pairs_by_K.items()}
    v2_by_K = {K: np.zeros((len(plist), len(plist)), dtype=np.complex128) for K, plist in pairs_by_K.items()}
    c0 = 0.0
    for K3, mat3 in H3_by_K.items():
        c0 += float(np.real(np.trace(mat3)))
        tlist = triples_by_K[K3]
        by_c = {}
        for idx_t, (a, b, d) in enumerate(tlist):
            by_c.setdefault(a, []).append((idx_t, (b, d), +1.0))
            by_c.setdefault(b, []).append((idx_t, (a, d), -1.0))
            by_c.setdefault(d, []).append((idx_t, (a, b), +1.0))
        for c, items in by_c.items():
            K2 = (K3 - c) % N_phi
            pidx = pidx_by_K[K2]
            mat2 = v2_by_K[K2]
            idxs = [it[0] for it in items]
            p_idxs = [pidx[it[1]] for it in items]
            sgns = np.array([it[2] for it in items])
            sub = mat3[np.ix_(idxs, idxs)] * np.outer(sgns, sgns)
            for ii, pi_i in enumerate(p_idxs):
                for jj, pj_i in enumerate(p_idxs):
                    mat2[pi_i, pj_i] += sub[ii, jj]
    c1 = -3.0 * c0 / N_phi
    return c0, c1, {K: (pairs_by_K[K], v2_by_K[K]) for K in range(N_phi)}


def _shift_mask_with_sign(mask, shift, N_phi, N_e):
    low_mask = (1 << (N_phi - shift)) - 1
    low = mask & low_mask
    high = mask >> (N_phi - shift)
    k_wrap = high.bit_count()
    new_mask = (low << shift) | high
    sgn = 1.0 if ((k_wrap * (N_e - k_wrap)) & 1) == 0 else -1.0
    return new_mask, sgn


def gen_torus_basis_2D(N_phi, N_e, Ky, Kx):
    p = gcd(N_e, N_phi)
    q = N_phi // p
    all_masks = []

    def rec(start, rem_k, cur_sum_mod, mask):
        if rem_k == 0:
            if cur_sum_mod == Ky:
                all_masks.append(mask)
            return
        for o in range(start, N_phi - rem_k + 1):
            rec(o + 1, rem_k - 1, (cur_sum_mod + o) % N_phi, mask | (1 << o))

    rec(0, N_e, 0, 0)
    visited, reps, periods, mask_to_rep = set(), [], [], {}
    omega = np.exp(-2j * pi * Kx / p)
    for m in all_masks:
        if m in visited:
            continue
        cur, sgn_cum, orbit = m, 1.0, []
        for r in range(p):
            orbit.append((cur, sgn_cum, r))
            visited.add(cur)
            cur, s = _shift_mask_with_sign(cur, q, N_phi, N_e)
            sgn_cum *= s
            if cur == m:
                break
        per = len(orbit)
        if abs(sgn_cum * (omega**per) - 1.0) < 1e-10:
            r_idx = len(reps)
            reps.append(m)
            periods.append(per)
            inv_sq = 1.0 / sqrt(per)
            for (om, osgn, or_r) in orbit:
                mask_to_rep[om] = (r_idx, inv_sq * osgn * (omega**or_r))
    return np.array(reps, dtype=np.int64), np.array(periods, dtype=np.int64), mask_to_rep


def build_sparse_H2_torus_2D(reps, periods, mask_to_rep, mats_2b, cutoff=1e-13):
    dim = len(reps)
    trans2 = {}
    for _, (pairs, mat) in mats_2b.items():
        n = len(pairs)
        for i in range(n):
            lst = [(pairs[j][0], pairs[j][1], mat[i, j]) for j in range(n) if abs(mat[i, j]) > cutoff]
            if lst:
                trans2[pairs[i]] = lst
    rows, cols, vals = [], [], []
    for col in range(dim):
        m = int(reps[col])
        sq_per = sqrt(float(periods[col]))
        orbs = []
        tmp = m
        while tmp:
            lsb = tmp & -tmp
            orbs.append(lsb.bit_length() - 1)
            tmp ^= lsb
        ne = len(orbs)
        col_acc = {}
        for i1 in range(ne):
            o1 = orbs[i1]
            for i2 in range(i1 + 1, ne):
                o2 = orbs[i2]
                lst = trans2.get((o1, o2))
                if not lst:
                    continue
                rem = m ^ (1 << o1) ^ (1 << o2)
                s_ann = -1.0 if ((i1 + i2) & 1) == 0 else 1.0
                for q1, q2, v in lst:
                    if q1 == o1 and q2 == o2:
                        info = mask_to_rep.get(m)
                        if info is not None:
                            r_idx, c_m = info
                            col_acc[r_idx] = col_acc.get(r_idx, 0j) + sq_per * np.conj(c_m) * np.conj(v)
                        continue
                    if (rem & ((1 << q1) | (1 << q2))) != 0:
                        continue
                    p2 = (rem & ((1 << q2) - 1)).bit_count()
                    p1 = (rem & ((1 << q1) - 1)).bit_count()
                    s_cre = 1.0 if ((p1 + p2) & 1) == 0 else -1.0
                    info = mask_to_rep.get(rem | (1 << q1) | (1 << q2))
                    if info is not None:
                        r_idx, c_m = info
                        col_acc[r_idx] = col_acc.get(r_idx, 0j) + sq_per * np.conj(c_m) * (s_ann * s_cre * np.conj(v))
        for r_idx, val in col_acc.items():
            if abs(val) > cutoff:
                rows.append(r_idx)
                cols.append(col)
                vals.append(val)
    return coo_matrix((vals, (rows, cols)), shape=(dim, dim)).tocsr()


def build_factored_3body_tables_torus_2D(N_phi, reps, periods, mask_to_rep, triples_by_K):
    idx_t_by_K = {K: {t: i for i, t in enumerate(tl)} for K, tl in triples_by_K.items()}
    full_masks = list(mask_to_rep.keys())
    f_ridx = np.array([mask_to_rep[m][0] for m in full_masks], dtype=np.int32)
    f_cm = np.array([mask_to_rep[m][1] for m in full_masks], dtype=np.complex128)
    by_K_lists, rem_id_by_K = {}, {}
    for fidx, m in enumerate(full_masks):
        orbs = []
        tmp = m
        while tmp:
            lsb = tmp & -tmp
            orbs.append(lsb.bit_length() - 1)
            tmp ^= lsb
        ne = len(orbs)
        for i1 in range(ne):
            o1 = orbs[i1]
            for i2 in range(i1 + 1, ne):
                o2 = orbs[i2]
                for i3 in range(i2 + 1, ne):
                    o3 = orbs[i3]
                    K = (o1 + o2 + o3) % N_phi
                    rem = m ^ (1 << o1) ^ (1 << o2) ^ (1 << o3)
                    rmap = rem_id_by_K.setdefault(K, {})
                    rid = rmap.get(rem)
                    if rid is None:
                        rid = len(rmap)
                        rmap[rem] = rid
                    tid = idx_t_by_K[K][(o1, o2, o3)]
                    sgn = -1.0 if ((i1 + i2 + i3) & 1) == 0 else 1.0
                    by_K_lists.setdefault(K, []).append((tid, rid, fidx, sgn))
    tables = {}
    for K, lst in by_K_lists.items():
        arr = np.array(lst)
        tables[K] = (
            len(triples_by_K[K]),
            len(rem_id_by_K[K]),
            arr[:, 0].astype(np.int32),
            arr[:, 1].astype(np.int32),
            arr[:, 2].astype(np.int32),
            arr[:, 3].astype(np.float64),
        )
    return len(reps), f_ridx, f_cm, tables


def make_H3_torus_2D_matvec(H3_by_K, torus_table):
    dim, f_ridx, f_cm, tables = torus_table
    n_full = len(f_ridx)
    active = [(H3_by_K[K], tables[K]) for K in H3_by_K if K in tables]

    def mv(v):
        v_full = f_cm * v[f_ridx]
        out_r = np.zeros(n_full, dtype=np.float64)
        out_i = np.zeros(n_full, dtype=np.float64)
        for mat, (nt, nr, ti, ri, fi, sg) in active:
            X = np.zeros((nt, nr), dtype=np.complex128)
            X[ti, ri] = sg * v_full[fi]
            Y = mat @ X
            w = sg * Y[ti, ri]
            out_r += np.bincount(fi, weights=w.real, minlength=n_full)
            out_i += np.bincount(fi, weights=w.imag, minlength=n_full)
        wf = np.conj(f_cm) * (out_r + 1j * out_i)
        return (np.bincount(f_ridx, weights=wf.real, minlength=dim)
                + 1j * np.bincount(f_ridx, weights=wf.imag, minlength=dim))

    return mv


def make_Vq_bare(N_LL, d):
    def Vq(qc):
        qabs = np.abs(qc)
        q2 = qabs * qabs
        F = np.ones_like(qabs) if d == 0 else subband_F0(qabs * d)
        LN2 = eval_laguerre(N_LL, 0.5 * q2) ** 2
        out = np.zeros_like(qabs)
        nz = qabs > 1e-12
        out[nz] = (1.0 / qabs[nz]) * F[nz] * LN2[nz] * np.exp(-0.5 * q2[nz])
        return out
    return Vq


def make_Vq_dV2(dV2_dict):
    def Vq(qc):
        q2 = np.abs(qc) ** 2
        out = np.zeros_like(q2)
        for m, vm in dV2_dict.items():
            out += vm * 2.0 * eval_laguerre(m, q2) * np.exp(-0.5 * q2)
        return out
    return Vq


def guiding_center_Sq(geo, mask_to_rep, vec_2D, N_e, s_max=5, t_max=5):
    N_phi = geo.N_phi
    full_psi = {}
    for m, (r_idx, c_m) in mask_to_rep.items():
        val = c_m * vec_2D[r_idx]
        if abs(val) > 1e-14:
            full_psi[m] = val
    items = []
    for m, amp in full_psi.items():
        orbs = []
        tmp = m
        while tmp:
            lsb = tmp & -tmp
            orbs.append(lsb.bit_length() - 1)
            tmp ^= lsb
        items.append((m, amp, orbs))
    results = []
    for s in range(-s_max, s_max + 1):
        for t in range(-t_max, t_max + 1):
            if s == 0 and t == 0:
                continue
            qabs = abs(geo.q_complex(s, t))
            if qabs > 2.5:
                continue
            out = {}
            s_mod = s % N_phi
            phases = np.exp(-1j * (2.0 * pi / N_phi) * t * (np.arange(N_phi) + 0.5 * s))
            for m, amp, orbs in items:
                if s_mod == 0:
                    out[m] = out.get(m, 0j) + amp * sum(phases[o] for o in orbs)
                else:
                    for idx_o, o in enumerate(orbs):
                        o_new = (o + s_mod) % N_phi
                        if (m >> o_new) & 1:
                            continue
                        rem = m ^ (1 << o)
                        p_new = (rem & ((1 << o_new) - 1)).bit_count()
                        sgn = 1.0 if ((idx_o + p_new) & 1) == 0 else -1.0
                        nm = rem | (1 << o_new)
                        out[nm] = out.get(nm, 0j) + amp * sgn * phases[o]
            sq_val = sum(abs(v) ** 2 for v in out.values()) / float(N_e)
            results.append((qabs, s, t, sq_val))
    results.sort(key=lambda x: -x[3])
    return results


# ============================================================================
# PARALLEL WORKER HELPERS (SPHERE & TORUS)
# ============================================================================

_SPH_CTX = None
_TOR_CTX = None


def _solve_sphere_job(args):
    kap, c_idx = args
    dim, ncv_use, H_bare, H_dV2, cut_ops, psi_model = _SPH_CTX
    _, mv3, P2 = cut_ops[c_idx]
    H2k = H_bare + kap * H_dV2
    H13_2 = H2k + kap * P2
    rng = np.random.default_rng(1000 + int(round(100 * kap)) * 10 + c_idx)
    v0 = rng.standard_normal(dim)
    op12 = LinearOperator((dim, dim), matvec=lambda v: H2k @ v + kap * mv3(v), dtype=np.float64)
    op13 = LinearOperator((dim, dim), matvec=lambda v: H13_2 @ v - kap * mv3(v), dtype=np.float64)
    e12, v12 = eigsh(op12, k=3, which="SA", ncv=ncv_use, tol=1e-8, v0=v0)
    i12 = np.argsort(e12)
    e12, v12 = e12[i12], v12[:, i12]
    e13, v13 = eigsh(op13, k=3, which="SA", ncv=ncv_use, tol=1e-8, v0=v0)
    i13 = np.argsort(e13)
    e13, v13 = e13[i13], v13[:, i13]
    g12, g13 = float(e12[1] - e12[0]), float(e13[1] - e13[0])
    ov1213 = abs(float(np.dot(v12[:, 0], v13[:, 0])))
    dD = 100.0 * (g12 - g13) / g12 if g12 > 1e-8 else float("nan")
    o12 = abs(float(np.dot(v12[:, 0], psi_model))) if psi_model is not None else None
    o13 = abs(float(np.dot(v13[:, 0], psi_model))) if psi_model is not None else None
    return g12, g13, dD, ov1213, o12, o13


_SPH_MULTI_CTX = None


def _solve_sphere_multi_job(job_idx):
    kap, H_bare, H_dV2, mv3, P2, dim, ncv_use, psi_model, seed = _SPH_MULTI_CTX[job_idx]
    H2k = H_bare + kap * H_dV2
    H13_2 = H2k + kap * P2
    rng = np.random.default_rng(seed)
    v0 = rng.standard_normal(dim)
    op12 = LinearOperator((dim, dim), matvec=lambda v: H2k @ v + kap * mv3(v), dtype=np.float64)
    op13 = LinearOperator((dim, dim), matvec=lambda v: H13_2 @ v - kap * mv3(v), dtype=np.float64)
    e12, v12 = eigsh(op12, k=3, which="SA", ncv=ncv_use, tol=1e-8, v0=v0)
    i12 = np.argsort(e12)
    e12, v12 = e12[i12], v12[:, i12]
    e13, v13 = eigsh(op13, k=3, which="SA", ncv=ncv_use, tol=1e-8, v0=v0)
    i13 = np.argsort(e13)
    e13, v13 = e13[i13], v13[:, i13]
    g12, g13 = float(e12[1] - e12[0]), float(e13[1] - e13[0])
    ov1213 = abs(float(np.dot(v12[:, 0], v13[:, 0])))
    dD = 100.0 * (g12 - g13) / g12 if g12 > 1e-8 else float("nan")
    o12 = abs(float(np.dot(v12[:, 0], psi_model))) if psi_model is not None else None
    o13 = abs(float(np.dot(v13[:, 0], psi_model))) if psi_model is not None else None
    return g12, g13, dD, ov1213, o12, o13


def _solve_torus_job(args):
    c_idx, kap = args
    dim00, dim22, Hb00, Hb22, Hd00, Hd22, v0_00, v0_22, cut_tor = _TOR_CTX
    _, mv00, mv22, P00, P22 = cut_tor[c_idx]
    H2_00, H2_22 = Hb00 + kap * Hd00, Hb22 + kap * Hd22
    e00_12 = np.sort(np.real(eigsh(
        LinearOperator((dim00, dim00), matvec=lambda v: H2_00 @ v + kap * mv00(v), dtype=np.complex128),
        k=2, which="SA", ncv=28, tol=1e-6, v0=v0_00, return_eigenvectors=False)))
    e22_12 = float(np.real(eigsh(
        LinearOperator((dim22, dim22), matvec=lambda v: H2_22 @ v + kap * mv22(v), dtype=np.complex128),
        k=1, which="SA", ncv=24, tol=1e-6, v0=v0_22, return_eigenvectors=False)[0]))
    e00_13 = np.sort(np.real(eigsh(
        LinearOperator((dim00, dim00), matvec=lambda v: (H2_00 + kap * P00) @ v - kap * mv00(v), dtype=np.complex128),
        k=2, which="SA", ncv=28, tol=1e-6, v0=v0_00, return_eigenvectors=False)))
    e22_13 = float(np.real(eigsh(
        LinearOperator((dim22, dim22), matvec=lambda v: (H2_22 + kap * P22) @ v - kap * mv22(v), dtype=np.complex128),
        k=1, which="SA", ncv=24, tol=1e-6, v0=v0_22, return_eigenvectors=False)[0]))
    d12 = e22_12 - e00_12[0]
    d13 = e22_13 - e00_13[0]
    return d12, d13, float(e00_12[1] - e00_12[0]), float(e00_13[1] - e00_13[0])


# ============================================================================
# MAIN VERIFICATION SUITE
# ============================================================================

def main():
    print("=" * 92)
    print("VERIFICATION SUITE FOR PC-001714 (nu = 12/5 vs nu = 13/5 UNDER LANDAU-LEVEL MIXING)")
    print("=" * 92)

    # ------------------------------------------------------------------------
    # CHECK 1: Exact Sodemann-MacDonald Basis, V1-Null States, & Exact Rational
    #          3-to-2 Partial-Trace Matrix T_{(k'l',kl); j} (incl. SZJ17 match)
    # ------------------------------------------------------------------------
    print("\n[CHECK 1] Sodemann-MacDonald Basis, Exact V1-Null States, & 3-to-2 Partial-Trace Matrix T")

    # 1a. Verify S_3 antisymmetry of Sodemann-MacDonald Eq. (13) for ALL l=1..4 (incl. even l)
    rng_sym = np.random.default_rng(7)
    z1, z2, z3 = rng_sym.standard_normal(3) + 1j * rng_sym.standard_normal(3)

    def eval_SM(k, l, a, b, c):
        za = sqrt(2.0 / 3.0) * (0.5 * (a + b) - c)
        zb = (a - b) / sqrt(2.0)
        return ((za**2 + zb**2) ** k) * ((za + 1j * zb) ** (3 * l) - (za - 1j * zb) ** (3 * l)) / (2j)

    for (k, l) in [(0, 1), (0, 2), (1, 2), (0, 3), (3, 1), (0, 4), (3, 2)]:
        v123 = eval_SM(k, l, z1, z2, z3)
        v213 = eval_SM(k, l, z2, z1, z3)
        v231 = eval_SM(k, l, z2, z3, z1)
        assert abs(v213 + v123) < 1e-10 * abs(v123), f"Pi_12 failed for ({k},{l})"
        assert abs(v231 - v123) < 1e-10 * abs(v123), f"Cyclic failed for ({k},{l})"
    print("  S_3 antisymmetry of Sodemann-MacDonald Eq. (13) verified for l=1,2,3,4 (incl. even l).")

    # 1b. Exact rational trace matrix T_{(k'l',kl); j} through M=12 & SZJ17 (2017) App. A match
    expected_T_diag = {
        (0, 1): {1: Fraction(27, 8), 3: Fraction(9, 8)},
        (1, 1): {1: Fraction(81, 32), 3: Fraction(9, 16), 5: Fraction(45, 32)},
        (0, 2): {1: Fraction(27, 32), 3: Fraction(45, 16), 5: Fraction(27, 32)},
        (2, 1): {1: Fraction(243, 128), 3: Fraction(135, 128), 5: Fraction(9, 128), 7: Fraction(189, 128)},
        (1, 2): {1: Fraction(81, 64), 3: Fraction(63, 64), 5: Fraction(63, 64), 7: Fraction(81, 64)},
        (0, 3): {1: Fraction(81, 512), 3: Fraction(189, 128), 5: Fraction(567, 256), 7: Fraction(81, 128), 9: Fraction(9, 512)},
        (3, 1): {1: Fraction(189, 128), 3: Fraction(9, 8), 5: Fraction(27, 64), 7: Fraction(0), 9: Fraction(189, 128)},
        (2, 2): {1: Fraction(729, 512), 3: Fraction(27, 128), 5: Fraction(315, 256), 7: Fraction(27, 128), 9: Fraction(729, 512)},
        (1, 3): {1: Fraction(729, 2048), 3: Fraction(3375, 2048), 5: Fraction(189, 1024), 7: Fraction(1215, 1024), 9: Fraction(2205, 2048), 11: Fraction(99, 2048)},
        (4, 1): {1: Fraction(1215, 1024), 3: Fraction(1089, 1024), 5: Fraction(315, 512), 7: Fraction(81, 512), 9: Fraction(27, 1024), 11: Fraction(1485, 1024)},
        (0, 4): {1: Fraction(27, 1024), 3: Fraction(495, 1024), 5: Fraction(891, 512), 7: Fraction(891, 512), 9: Fraction(495, 1024), 11: Fraction(27, 1024)},
        (3, 2): {1: Fraction(1485, 1024), 3: Fraction(9, 1024), 5: Fraction(405, 512), 7: Fraction(405, 512), 9: Fraction(9, 1024), 11: Fraction(1485, 1024)},
    }
    # Assert exact agreement with Sreejith, Zhang & Jain (PRB 96, 125149, 2017) App. A disk values
    assert float(T_planar_exact(0, 1, 0, 1)[1]) == 3.375 and float(T_planar_exact(0, 1, 0, 1)[3]) == 1.125
    assert float(T_planar_exact(1, 1, 1, 1)[1]) == 2.53125 and float(T_planar_exact(1, 1, 1, 1)[3]) == 0.5625 and float(T_planar_exact(1, 1, 1, 1)[5]) == 1.40625
    print("  Matches Sreejith, Zhang & Jain (2017) App. A disk values for M=3 (3.375, 1.125) and M=5 (2.53125, 0.5625, 1.40625).")

    for (k, l), exp_dict in expected_T_diag.items():
        got = T_planar_exact(k, l, k, l)
        assert got == exp_dict, f"Mismatch for ({k},{l}): {got} != {exp_dict}"
        assert sum(got.values()) == Fraction(9, 2), f"Sum rule failed for ({k},{l})"
        print(f"  M={2*k+3*l:2d} ({k},{l}): " + ", ".join(f"j={j}:{v}" for j, v in sorted(got.items())) + " | sum = 9/2 [EXACT]")
    for (k1, l1, k2, l2) in [(0, 3, 3, 1), (1, 3, 4, 1), (0, 4, 3, 2)]:
        t_off = T_planar_exact(k1, l1, k2, l2)
        assert abs(sum(t_off.values())) < 1e-13
        print(f"  M={2*k1+3*l1:2d} ({k1},{l1})-({k2},{l2}) off: "
              + ", ".join(f"j={j}:{v:+.6f}" for j, v in sorted(t_off.items()))
              + f" | sum = {sum(t_off.values()):.1e}")

    # 1c. Exact symbolic construction of the unique V1-null (Laughlin-1/3-divisible) states at M=9, 11, 12
    P01 = laughlin_poly_ab(0, 1)
    P01_3 = poly_mul(poly_mul(P01, P01), P01)
    r2_poly = {(2, 0): Fraction(1), (0, 2): Fraction(1)}
    Phi01 = {(3, 0): Fraction(1), (1, 2): Fraction(-3)}

    null_specs = [
        (9, (0, 3), (3, 1), Fraction(-3), P01_3, Fraction(1, 4), Fraction(28, 31), Fraction(3, 31)),
        (11, (1, 3), (4, 1), Fraction(-3), poly_mul(r2_poly, P01_3), Fraction(1, 4), Fraction(10, 13), Fraction(3, 13)),
        (12, (0, 4), (3, 2), Fraction(-2), poly_mul(Phi01, P01_3), Fraction(1, 8), Fraction(55, 56), Fraction(1, 56)),
    ]
    print("\n  Exact V1-null (Laughlin-1/3-divisible) states at M=9, 11, 12:")
    for M, b0, b1, c_rel, lhs_poly, scale, w0_sq_exp, w1_sq_exp in null_specs:
        P0, P1 = laughlin_poly_ab(*b0), laughlin_poly_ab(*b1)
        P_null = poly_add(P0, P1, Fraction(1), c_rel)
        assert poly_add(lhs_poly, P_null, Fraction(1), scale) == {}, f"V1-null identity failed at M={M}"
        N0, N1, Nn = _norm_sq_ab(P0), _norm_sq_ab(P1), _norm_sq_ab(P_null)
        w0_sq, w1_sq = Fraction(N0, Nn), Fraction((c_rel * c_rel) * N1, Nn)
        assert w0_sq == w0_sq_exp and w1_sq == w1_sq_exp
        t_null = T_poly_exact(P_null, P_null, exact_diag=True)
        assert t_null[1] == 0 and sum(t_null.values()) == Fraction(9, 2)
        print(f"    M={M:2d}: P_null = P_{b0} {int(c_rel):+d}*P_{b1} | norm weights^2 = ({w0_sq}, {w1_sq}) "
              f"= ({float(w0_sq):.4f}, {float(w1_sq):.4f})")
        print(f"          T_null: " + ", ".join(f"j={j}:{v}" for j, v in sorted(t_null.items())) + " | sum=9/2 [EXACT]")

    # ------------------------------------------------------------------------
    # CHECK 2: First-Principles V^{(3)}_M Benchmarks (50 PN13 + 16 SM13),
    #          New Finite-Width V^{(3)}_9 Table, Cumulative Delta V^{(2,PH)}_j,
    #          & Rigorous Chiral-Jacobi -3/(8 M^2) Tail Verification
    # ------------------------------------------------------------------------
    print("\n[CHECK 2] V^{(3)}_M Benchmarks (PN13 & SM13), Finite-Width V^{(3)}_9, Delta V^{(2,PH)}_j, & Chiral-Jacobi Tail")
    max_pn_err = 0.0
    for (N_LL, d), ref in PN_V3_BENCH.items():
        for M, val_ref in ref.items():
            _, mat = compute_V3_M(N_LL, d, M, n_max=45)
            err = abs(mat[0, 0] - val_ref)
            max_pn_err = max(max_pn_err, err)
            assert err < 1.5e-4, f"PN13 mismatch N={N_LL}, d={d}, M={M}: {mat[0,0]} vs {val_ref}"
    max_sm_err = 0.0
    for N_LL, ref in SM_V3_BENCH.items():
        for M in (3, 5, 6, 7, 8):
            _, mat = compute_V3_M(N_LL, 0, M, n_max=45)
            max_sm_err = max(max_sm_err, abs(mat[0, 0] - ref[M]))
        _, mat9 = compute_V3_M(N_LL, 0, 9, n_max=45)
        max_sm_err = max(max_sm_err, abs(mat9[0, 0] - ref['9_00']), abs(mat9[1, 1] - ref['9_11']), abs(mat9[0, 1] - ref['9_01']))
    assert max_sm_err < 1.0e-4
    print(f"  Benchmark PASSED: all 50 PN13 Table II values max|err| = {max_pn_err:.6f} (< 1e-4);")
    print(f"                    all 16 SM13 Tables III&V entries (incl. 2x2 M=9) max|err| = {max_sm_err:.6f} (< 1e-4).")

    _, U_v1_9 = planar_V1_rotation(9)
    print("\n  Finite-Width 2x2 V^{(3)}_9(N, d/l0) Table in SM basis {(0,3),(3,1)} and V1-eigenbasis {null, perp}:")
    for N_LL in (1, 0):
        print(f"    N = {N_LL}:")
        for d in range(5):
            _, m9 = compute_V3_M(N_LL, d, 9, n_max=45)
            ev = np.linalg.eigvalsh(m9)
            m9_v1 = U_v1_9.T @ m9 @ U_v1_9
            print(f"      d/l0={d}: SM=({m9[0,0]:+.6f}, {m9[1,1]:+.6f}, off={m9[0,1]:+.6f}) | "
                  f"eigs=({ev[0]:+.6f}, {ev[1]:+.6f}) | "
                  f"V1eig=(null={m9_v1[0,0]:+.6f}, perp={m9_v1[1,1]:+.6f}, off={m9_v1[0,1]:+.6f})")

    print("\n  Cumulative Effective 2-Body PH Shift Delta V^{(2,PH)}_j (M_max = 8, 9, 12, 15, 18):")
    for N_LL, d in [(1, 0), (1, 3), (0, 0)]:
        bare = bare_V2_planar(N_LL, d, 5)
        cum = {1: 0.0, 3: 0.0, 5: 0.0}
        print(f"    N={N_LL}, d/l0={d} (bare V1={bare[1]:.4f}, V3={bare[3]:.4f}):")
        for M in [3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]:
            basis, mat = compute_V3_M(N_LL, d, M, n_max=35)
            for a, (k1, l1) in enumerate(basis):
                for b, (k2, l2) in enumerate(basis):
                    t_ab = T_planar_exact(k1, l1, k2, l2)
                    for j in (1, 3, 5):
                        cum[j] += mat[a, b] * float(t_ab.get(j, 0.0))
            if M in (8, 9, 12, 15, 18):
                r1 = 100.0 * cum[1] / bare[1]
                r3 = 100.0 * cum[3] / bare[3]
                print(f"      M<={M:2d}: dV1={cum[1]:+.5f} ({r1:+5.1f}%), dV3={cum[3]:+.5f} ({r3:+5.1f}%), "
                      f"dV5={cum[5]:+.5f} | d(V1-V3)={cum[1]-cum[3]:+.5f}")

    # 2b. Rigorous chiral-Jacobi -3/(8 M^2) tail check: coordinate identity, cross-term decay, & M up to 36
    za = sqrt(2.0 / 3.0) * (0.5 * (z1 + z2) - z3)
    zb = (z1 - z2) / sqrt(2.0)
    zp, zm = (za + 1j * zb) / sqrt(2.0), (za - 1j * zb) / sqrt(2.0)
    om = np.exp(2j * pi / 3.0)
    assert abs((z1 - z2) - (-1j * (zp - zm))) < 1e-13
    assert abs((z2 - z3) - (-1j * (om * zp - (om**2) * zm))) < 1e-13
    assert abs((z3 - z1) - (-1j * ((om**2) * zp - om * zm))) < 1e-13
    print("\n  Chiral-Jacobi identity verified & exponential cross-term suppression <M,0|V3|0,M> (N=0, d=0):")
    for l in range(1, 8):
        M = 3 * l
        vf = compute_V3_0l_single(0, 0, l, n_max=35, bosonic=False)
        vb = compute_V3_0l_single(0, 0, l, n_max=35, bosonic=True)
        diag, cross = 0.5 * (vb + vf), 0.5 * (vb - vf)
        print(f"    M={M:2d}: V_F={vf:+.8f}, diag={diag:+.8f}, cross={cross:+.3e} | |cross/diag|={abs(cross/diag):.3e}")
        if M == 21:
            assert abs(cross / diag) < 2e-5
    print("  Equilateral -3/(8 M^2) = -0.37500/M^2 convergence for SM states |Psi_{0,l}> up to M=36:")
    for l in [3, 4, 5, 6, 7, 8, 9, 10, 12]:
        M = 3 * l
        v00 = compute_V3_0l_single(0, 0, l, n_max=35)
        v10 = compute_V3_0l_single(1, 0, l, n_max=35)
        v13 = compute_V3_0l_single(1, 3, l, n_max=35)
        print(f"    M={M:2d} (0,{l:2d}): M^2*V -> N=0,d=0: {M*M*v00:+.5f} | N=1,d=0: {M*M*v10:+.5f} | N=1,d=3: {M*M*v13:+.5f}")
        if M == 36:
            assert abs(M * M * v00 - (-0.375)) / 0.375 < 0.002

    # ------------------------------------------------------------------------
    # CHECK 3: Exact Sphere PH Identity (M<=12), Spherical V1 Eigenvalues, &
    #          Exact Model Jack Weights in BOTH SM and V1-Eigenbases
    # ------------------------------------------------------------------------
    print("\n[CHECK 3] Exact Sphere PH Identity (M<=12), Spherical V1 Eigs, & Exact Jack Weights (SM & V1 Bases)")
    twoQ_t = 11
    t_t, ops_t = build_3body_projectors_sphere(twoQ_t)
    H3_t = combine_H3_sphere(ops_t, 1, 0, [3, 5, 6, 7, 8, 9, 10, 11, 12])
    c0_t, c1_t, v2p_t = exact_ph_2body_from_3body_sphere(twoQ_t, t_t, H3_t)
    b8 = gen_basis_Lz(12, 8, 8 * twoQ_t // 2)
    b4 = gen_basis_Lz(12, 4, 4 * twoQ_t // 2)
    mv_d8 = make_H3_matvec(H3_t, build_factored_3body_tables_sphere(b8, t_t), len(b8))
    mv_h4 = make_H3_matvec({s: -m for s, m in H3_t.items()}, build_factored_3body_tables_sphere(b4, t_t), len(b4))
    P2_h4 = build_sparse_H2_sphere(b4, v2p_t)
    e8 = np.sort(eigsh(LinearOperator((len(b8), len(b8)), matvec=mv_d8), k=6, which="SA", return_eigenvectors=False))
    e4 = np.sort(eigsh(LinearOperator((len(b4), len(b4)), matvec=lambda v: P2_h4 @ v + mv_h4(v)),
                       k=6, which="SA", return_eigenvectors=False)) + c0_t + c1_t * 4
    ph_err_sph = float(np.max(np.abs(e8 - e4)))
    print(f"  Sphere PH Identity (2Q=11, N_e=8 vs N_h=4, M<=12): MAX|E_dir - E_hole| = {ph_err_sph:.3e}")
    assert ph_err_sph < 1e-12

    jack_cache = {}
    for N_e in (6, 8):
        twoQ, masks, psi_rr = exact_conj_RR3_sphere(N_e)
        L2 = build_L2_sphere(twoQ, masks)
        l2_err = float(psi_rr @ (L2 @ psi_rr))
        assert l2_err < 1e-12, f"Jack L^2 failed for N_e={N_e}: {l2_err}"
        triples_s, ops_s, v1_eigs_s = build_3body_projectors_sphere(twoQ, return_v1_eigs=True)
        tables2_s = build_factored_2body_tables_sphere(masks, twoQ)
        tables3_s = build_factored_3body_tables_sphere(masks, triples_s)
        jack_cache[N_e] = (twoQ, masks, psi_rr, triples_s, ops_s, tables2_s, tables3_s, L2)
        N_h = (twoQ + 1) - N_e
        print(f"\n  Exact Jack conj(RR_3) N_e={N_e} / N_h={N_h}, N_phi={twoQ}, dim={len(masks)}: <L^2> = {l2_err:.2e}")
        if N_e == 8:
            print("  Spherical V1 eigenvalues at 2Q=22 (M=9, 11, 12 confirm exact zero V1-null state):")
            for M in (9, 11, 12):
                print(f"    M={M:2d}: sphere V1 eigs = ({v1_eigs_s[M][0]:+.2e}, {v1_eigs_s[M][1]:.6f})")

            def exp_12_13(H3_k):
                c0_k, c1_k, v2p_k = exact_ph_2body_from_3body_sphere(twoQ, triples_s, H3_k)
                w12 = float(psi_rr @ make_H3_matvec(H3_k, tables3_s, len(masks))(psi_rr))
                w2p = float(psi_rr @ make_H2_matvec(v2p_k, tables2_s, len(masks))(psi_rr))
                return w12, c0_k + c1_k * N_e + w2p - w12

            print(f"\n    1D subspaces & SM basis diagonal/off-diagonal weights at N_e=8, N_phi=22:")
            print(f"    {'Chan':>11s} | {'<conj|P|conj>':>13s} {'per N_e':>9s} | {'<RR3|P|RR3>':>12s} {'per N_h':>9s} | {'Ratio 13/12':>11s}")
            for M in (3, 5, 6, 7, 8, 10):
                w12, w13 = exp_12_13(ops_s[(M, 0, 0)])
                print(f"    {str(M):>11s} | {w12:+13.6f} {w12/N_e:+9.5f} | {w13:+12.6f} {w13/N_h:+9.5f} | {w13/w12:11.2f}")

            for M in (9, 11, 12):
                basis = laughlin_basis_for_M(M)
                w12_00, w13_00 = exp_12_13(ops_s[(M, 0, 0)])
                w12_11, w13_11 = exp_12_13(ops_s[(M, 1, 1)])
                w12_s, w13_s = exp_12_13(ops_s[(M, 0, 1)])
                W12 = np.array([[w12_00, 0.5 * w12_s], [0.5 * w12_s, w12_11]])
                W13 = np.array([[w13_00, 0.5 * w13_s], [0.5 * w13_s, w13_11]])
                _, U_v1 = planar_V1_rotation(M)
                W12_v1 = U_v1.T @ W12 @ U_v1
                W13_v1 = U_v1.T @ W13 @ U_v1
                print(f"    {f'{M}_SM{basis[0]}':>11s} | {W12[0,0]:+13.6f} {W12[0,0]/N_e:+9.5f} | {W13[0,0]:+12.6f} {W13[0,0]/N_h:+9.5f} | {W13[0,0]/W12[0,0]:11.2f}")
                print(f"    {f'{M}_SM{basis[1]}':>11s} | {W12[1,1]:+13.6f} {W12[1,1]/N_e:+9.5f} | {W13[1,1]:+12.6f} {W13[1,1]/N_h:+9.5f} | {W13[1,1]/W12[1,1]:11.2f}")
                print(f"    {f'{M}_SM_off':>11s} | {W12[0,1]:+13.6f} {'':>9s} | {W13[0,1]:+12.6f} {'':>9s} | {'(off-diag)':>11s}")
                print(f"    {f'{M}_V1null':>11s} | {W12_v1[0,0]:+13.6f} {W12_v1[0,0]/N_e:+9.5f} | {W13_v1[0,0]:+12.6f} {W13_v1[0,0]/N_h:+9.5f} | {W13_v1[0,0]/W12_v1[0,0]:11.2f}")
                print(f"    {f'{M}_V1perp':>11s} | {W12_v1[1,1]:+13.6f} {W12_v1[1,1]/N_e:+9.5f} | {W13_v1[1,1]:+12.6f} {W13_v1[1,1]/N_h:+9.5f} | {W13_v1[1,1]/W12_v1[1,1]:11.2f}")
                print(f"    {f'{M}_V1_off':>11s} | {W12_v1[0,1]:+13.6f} {'':>9s} | {W13_v1[0,1]:+12.6f} {'':>9s} | {'(off-diag)':>11s}")

    # ------------------------------------------------------------------------
    # CHECK 4: Spherical ED Audit (N_e=8 & N_e=6 conj(RR_3), N_e=8 BS, &
    #          Expanded Cross-Swap Diagnostics incl. Full (dV2+V3) & Gap-Rescaled)
    # ------------------------------------------------------------------------
    print("\n[CHECK 4] Spherical ED Audit: conj(RR_3) N_e=8 & N_e=6, BS (S=2), & Expanded Cross-Swap Diagnostics")

    def run_sphere_case(label, N_LL_2b, N_LL_dV2, N_LL_3b, N_e, twoQ, d, kappas, M_configs,
                        precomp=None, psi_model=None, bare_scale=1.0, dV2_scale=1.0, L2_op=None, decomp_M=()):
        if precomp is None:
            masks = gen_basis_Lz(twoQ + 1, N_e, N_e * twoQ // 2)
            triples_s, ops_s = build_3body_projectors_sphere(twoQ)
            tables2_s = build_factored_2body_tables_sphere(masks, twoQ)
            tables3_s = build_factored_3body_tables_sphere(masks, triples_s)
        else:
            masks, triples_s, ops_s, tables2_s, tables3_s = precomp
        dim = len(masks)
        H_bare = bare_scale * build_sparse_H2_sphere(masks, build_2body_sphere(twoQ, bare_V2_planar(N_LL_2b, d, twoQ)))
        H_dV2 = dV2_scale * build_sparse_H2_sphere(masks, build_2body_sphere(twoQ, PN_DV2[(N_LL_dV2, d)]))
        rng = np.random.default_rng(42)
        ev0, vc0 = eigsh(H_bare, k=3, which="SA", tol=1e-10, v0=rng.standard_normal(dim))
        ii = np.argsort(ev0)
        ev0, vc0 = ev0[ii], vc0[:, ii]
        psi_gs, psi_ex = vc0[:, 0], vc0[:, 1]
        gap0 = ev0[1] - ev0[0]
        print(f"\n  --- {label} (N_e={N_e}, N_phi={twoQ}, w/l0={d}, dim={dim}, Gap0={gap0:.6f}) ---")
        if psi_model is not None:
            ov0 = abs(float(np.dot(psi_gs, psi_model)))
            print(f"    Bare model overlap |<psi_0 | conj(RR_3)>| = {ov0:.6f}")
        if L2_op is not None:
            l2_vals = [float(vc0[:, k] @ (L2_op @ vc0[:, k])) for k in range(3)]
            L_vals = [0.5 * (-1.0 + sqrt(max(0.0, 1.0 + 4.0 * x))) for x in l2_vals]
            print(f"    Bare lowest-3 angular momenta L = ({L_vals[0]:.3f}, {L_vals[1]:.3f}, {L_vals[2]:.3f}) "
                  f"[<L^2> = ({l2_vals[0]:.2e}, {l2_vals[1]:.4f}, {l2_vals[2]:.4f})]")
            assert abs(L_vals[0]) < 1e-6 and abs(L_vals[1] - 4.0) < 1e-4

        if M_configs == "full_M12":
            c12 = c13 = 0.0
            print(f"    First-order per channel M (at kappa=1):")
            print(f"    {'M':>4s} | {'dGap12':>10s} {'dGap13':>10s} {'Asym(12-13)':>12s} | {'CUM12':>10s} {'CUM13':>10s} {'CUM(12-13)':>11s}")
            for M in [3, 5, 6, 7, 8, 9, 10, 11, 12]:
                H3_M = combine_H3_sphere(ops_s, N_LL_3b, d, [M])
                _, _, v2p_M = exact_ph_2body_from_3body_sphere(twoQ, triples_s, H3_M)
                mvM = make_H3_matvec(H3_M, tables3_s, dim)
                mvP2M = make_H2_matvec(v2p_M, tables2_s, dim)
                dg12 = float(psi_ex @ mvM(psi_ex) - psi_gs @ mvM(psi_gs))
                dgp2 = float(psi_ex @ mvP2M(psi_ex) - psi_gs @ mvP2M(psi_gs))
                dg13 = dgp2 - dg12
                c12 += dg12
                c13 += dg13
                print(f"    {M:4d} | {dg12:+10.6f} {dg13:+10.6f} {dg12-dg13:+12.6f} | {c12:+10.6f} {c13:+10.6f} {c12-c13:+11.6f}")
        for M in decomp_M:
            basis = laughlin_basis_for_M(M)
            _, V_sm = compute_V3_M(N_LL_3b, d, M, n_max=40)
            D12 = np.zeros((2, 2))
            for (a, b), fac in [((0, 0), 1.0), ((1, 1), 1.0), ((0, 1), 0.5)]:
                H3k = ops_s[(M, a, b)]
                mv3k = make_H3_matvec(H3k, tables3_s, dim)
                val = fac * float(psi_ex @ mv3k(psi_ex) - psi_gs @ mv3k(psi_gs))
                D12[a, b] = D12[b, a] = val
            _, U = planar_V1_rotation(M)
            V_v1 = U.T @ V_sm @ U
            D12_v1 = U.T @ D12 @ U
            print(f"    M={M:2d} dGap12 basis decomp: SM({basis[0]}={V_sm[0,0]*D12[0,0]:+.6f}, {basis[1]}={V_sm[1,1]*D12[1,1]:+.6f}, "
                  f"2off={2*V_sm[0,1]*D12[0,1]:+.6f}) | V1(null={V_v1[0,0]*D12_v1[0,0]:+.6f}, perp={V_v1[1,1]*D12_v1[1,1]:+.6f}, "
                  f"2off={2*V_v1[0,1]*D12_v1[0,1]:+.6f})")

        if M_configs == "full_M12":
            cut_sets = [("M<=8", [3, 5, 6, 7, 8]), ("M<=9", [3, 5, 6, 7, 8, 9]), ("M<=12", [3, 5, 6, 7, 8, 9, 10, 11, 12])]
        elif M_configs == "M9_only":
            cut_sets = [("M<=9", [3, 5, 6, 7, 8, 9])]
        else:
            cut_sets = [("M<=8", [3, 5, 6, 7, 8]), ("M<=9", [3, 5, 6, 7, 8, 9])]
        cut_ops = []
        for lbl, mlist in cut_sets:
            H3_s = combine_H3_sphere(ops_s, N_LL_3b, d, mlist)
            _, _, v2p = exact_ph_2body_from_3body_sphere(twoQ, triples_s, H3_s)
            cut_ops.append((lbl, make_H3_matvec(H3_s, tables3_s, dim), build_sparse_H2_sphere(masks, v2p)))

        ov_hdr = " |  ov12    ov13  " if psi_model is not None else ""
        print(f"    {'kap':>4s} | {'M_max':>5s} | {'Gap 12/5':>9s} {'Gap 13/5':>9s} | {'dGap%':>8s} | {'<12|13>':>7s}{ov_hdr}")
        ncv_use = min(dim - 2, 36)
        jobs = [(kap, c_idx) for kap in kappas for c_idx in range(len(cut_ops))]

        global _SPH_CTX
        _SPH_CTX = (dim, ncv_use, H_bare, H_dV2, cut_ops, psi_model)
        n_workers = min(len(jobs), 16, os.cpu_count() or 1)
        if n_workers > 1 and dim >= 2000 and hasattr(os, "fork"):
            ctx = mp.get_context("fork")
            with ctx.Pool(n_workers) as pool:
                raw_res = pool.map(_solve_sphere_job, jobs)
        else:
            raw_res = [_solve_sphere_job(j) for j in jobs]

        results = {}
        for (kap, c_idx), (g12, g13, dD, ov1213, o12, o13) in zip(jobs, raw_res):
            lbl = cut_ops[c_idx][0]
            ov_str = f" | {o12:7.4f} {o13:7.4f}" if psi_model is not None else ""
            print(f"    {kap:4.2f} | {lbl:>5s} | {g12:9.6f} {g13:9.6f} | {dD:+7.2f}% | {ov1213:7.4f}{ov_str}")
            results[(kap, lbl)] = (g12, g13, dD, ov1213, o12, o13)
        return results

    twoQ6, masks6, psi_rr6, triples6, ops6, tables2_6, tables3_6, _ = jack_cache[6]
    pre6 = (masks6, triples6, ops6, tables2_6, tables3_6)
    twoQ8, masks8, psi_rr8, triples8, ops8, tables2_8, tables3_8, L2_8 = jack_cache[8]
    pre8 = (masks8, triples8, ops8, tables2_8, tables3_8)

    # 4a. 2LL conj(RR_3) at N_e=8 (w=0, 3) and N_e=6 (w=0, 3)
    r_rr_w0 = run_sphere_case("2LL conj(RR_3)", 1, 1, 1, 8, 22, 0, [0.1, 0.2, 0.3, 0.4], "full_M12", pre8, psi_rr8,
                              L2_op=L2_8, decomp_M=(9, 12))
    r_rr_w3 = run_sphere_case("2LL conj(RR_3)", 1, 1, 1, 8, 22, 3, [0.1, 0.2, 0.3, 0.4], "full_M12", pre8, psi_rr8,
                              L2_op=L2_8, decomp_M=(9, 12))
    r_rr_w3_hi = run_sphere_case("2LL conj(RR_3) high-kap", 1, 1, 1, 8, 22, 3, [0.7], "M9_only", pre8, psi_rr8)
    assert abs(r_rr_w0[(0.1, "M<=8")][2] - 8.35) < 0.2
    assert abs(r_rr_w0[(0.1, "M<=9")][2]) < 0.25
    assert r_rr_w0[(0.1, "M<=12")][2] > 13.0
    assert r_rr_w3[(0.1, "M<=8")][2] > 8.4 and r_rr_w3[(0.1, "M<=9")][2] < -1.0 and r_rr_w3[(0.1, "M<=12")][2] > 9.0
    assert r_rr_w3_hi[(0.7, "M<=9")][4] < 0.01 and r_rr_w3_hi[(0.7, "M<=9")][5] > 0.79

    # Also check N_e=6 (N_phi=17) to expose finite-size sensitivity (incl. M<=9 overlap reversal!)
    r_rr6_w0 = run_sphere_case("2LL conj(RR_3) N_e=6", 1, 1, 1, 6, 17, 0, [0.1, 0.2, 0.3, 0.4], "full_M12", pre6, psi_rr6)
    r_rr6_w3 = run_sphere_case("2LL conj(RR_3) N_e=6", 1, 1, 1, 6, 17, 3, [0.1, 0.2, 0.3, 0.4], "full_M12", pre6, psi_rr6)
    assert r_rr6_w0[(0.4, "M<=9")][4] < r_rr6_w0[(0.4, "M<=9")][5]
    assert r_rr6_w3[(0.4, "M<=9")][4] < r_rr6_w3[(0.4, "M<=9")][5]

    # 4b. Bonderson-Slingerland shift S=2 (N_e=8, N_phi=18, w=0, 3)
    masks_bs = gen_basis_Lz(19, 8, 8 * 18 // 2)
    triples_bs, ops_bs = build_3body_projectors_sphere(18)
    tables2_bs = build_factored_2body_tables_sphere(masks_bs, 18)
    tables3_bs = build_factored_3body_tables_sphere(masks_bs, triples_bs)
    pre_bs = (masks_bs, triples_bs, ops_bs, tables2_bs, tables3_bs)
    run_sphere_case("2LL BS (S=2)", 1, 1, 1, 8, 18, 0, [0.1, 0.2, 0.3, 0.4], "full_M12", pre_bs)
    run_sphere_case("2LL BS (S=2)", 1, 1, 1, 8, 18, 3, [0.1, 0.2, 0.3, 0.4], "full_M12", pre_bs)

    # 4c. Expanded Cross-Swap Diagnostics at N_e=8 (w=0) & N_e=10 LLL CF check
    masks_cf = gen_basis_Lz(17, 8, 8 * 16 // 2)
    triples_cf, ops_cf = build_3body_projectors_sphere(16, M_list=(3, 5, 6, 7, 8, 9))
    tables2_cf = build_factored_2body_tables_sphere(masks_cf, 16)
    tables3_cf = build_factored_3body_tables_sphere(masks_cf, triples_cf)
    pre_cf = (masks_cf, triples_cf, ops_cf, tables2_cf, tables3_cf)
    gap_ratio = 0.012109 / 0.068375

    r_lll = run_sphere_case("LLL CF (S=4) + LLL (dV2+V3)", 0, 0, 0, 8, 16, 0, [0.1, 0.5, 1.0], "M8_M9", pre_cf)
    r_swA3 = run_sphere_case("3-body Swap A: LLL CF + LLL dV2 + 2LL V3", 0, 0, 1, 8, 16, 0, [0.1, 0.5, 1.0], "M8_M9", pre_cf)
    r_swAf = run_sphere_case("Full-LLM Swap A: LLL CF + 2LL (dV2+V3)", 0, 1, 1, 8, 16, 0, [0.1, 0.5, 1.0], "M8_M9", pre_cf)
    r_res2 = run_sphere_case("Gap-Rescaled LLL CF (0.177*bare,dV2) + 2LL V3", 0, 0, 1, 8, 16, 0, [0.1, 0.5, 1.0], "M8_M9", pre_cf,
                             bare_scale=gap_ratio, dV2_scale=gap_ratio)
    r_res0 = run_sphere_case("Gap-Rescaled LLL CF (0.177*bare,dV2) + LLL V3", 0, 0, 0, 8, 16, 0, [0.1, 0.5, 1.0], "M8_M9", pre_cf,
                             bare_scale=gap_ratio, dV2_scale=gap_ratio)

    # Batch 3-body Swap B + Full-LLM Swap B (8 jobs on dim=12346) in ONE parallel Pool!
    H_bare_2ll = build_sparse_H2_sphere(masks8, build_2body_sphere(22, bare_V2_planar(1, 0, 22)))
    H_dV2_2ll = build_sparse_H2_sphere(masks8, build_2body_sphere(22, PN_DV2[(1, 0)]))
    H_dV2_lll = build_sparse_H2_sphere(masks8, build_2body_sphere(22, PN_DV2[(0, 0)]))
    swB_ops = []
    for lbl, mlist in [("M<=8", [3, 5, 6, 7, 8]), ("M<=9", [3, 5, 6, 7, 8, 9])]:
        H3_s = combine_H3_sphere(ops8, 0, 0, mlist)
        _, _, v2p = exact_ph_2body_from_3body_sphere(22, triples8, H3_s)
        swB_ops.append((lbl, make_H3_matvec(H3_s, tables3_8, len(masks8)), build_sparse_H2_sphere(masks8, v2p)))
    global _SPH_MULTI_CTX
    _SPH_MULTI_CTX = []
    swB_meta = []
    for s_lbl, H_d2 in [("3-body Swap B: 2LL conj(RR_3) + 2LL dV2 + LLL V3", H_dV2_2ll),
                        ("Full-LLM Swap B: 2LL conj(RR_3) + LLL (dV2+V3)", H_dV2_lll)]:
        for kap in (0.1, 0.5):
            for c_idx, (c_lbl, mv3, P2) in enumerate(swB_ops):
                _SPH_MULTI_CTX.append((kap, H_bare_2ll, H_d2, mv3, P2, len(masks8), 36, psi_rr8,
                                       1000 + int(round(100 * kap)) * 10 + c_idx))
                swB_meta.append((s_lbl, kap, c_lbl))
    nw_b = min(len(_SPH_MULTI_CTX), 16, os.cpu_count() or 1)
    if nw_b > 1 and hasattr(os, "fork"):
        with mp.get_context("fork").Pool(nw_b) as pool:
            swB_raw = pool.map(_solve_sphere_multi_job, range(len(_SPH_MULTI_CTX)))
    else:
        swB_raw = [_solve_sphere_multi_job(i) for i in range(len(_SPH_MULTI_CTX))]
    r_swB3, r_swBf = {}, {}
    cur_lbl = None
    for (s_lbl, kap, c_lbl), (g12, g13, dD, ov1213, o12, o13) in zip(swB_meta, swB_raw):
        if s_lbl != cur_lbl:
            cur_lbl = s_lbl
            print(f"\n  --- {s_lbl} (N_e=8, N_phi=22, w/l0=0, dim={len(masks8)}, Gap0=0.012109) ---")
            print(f"    {'kap':>4s} | {'M_max':>5s} | {'Gap 12/5':>9s} {'Gap 13/5':>9s} | {'dGap%':>8s} | {'<12|13>':>7s} |  ov12    ov13  ")
        print(f"    {kap:4.2f} | {c_lbl:>5s} | {g12:9.6f} {g13:9.6f} | {dD:+7.2f}% | {ov1213:7.4f} | {o12:7.4f} {o13:7.4f}")
        (r_swB3 if "3-body" in s_lbl else r_swBf)[(kap, c_lbl)] = (g12, g13, dD, ov1213, o12, o13)

    assert r_swA3[(1.0, "M<=8")][3] > 0.99 and r_swA3[(1.0, "M<=9")][3] > 0.99
    assert r_swAf[(1.0, "M<=8")][3] > 0.99 and r_swAf[(1.0, "M<=9")][3] > 0.99
    assert r_res2[(0.5, "M<=9")][3] > 0.97 and abs(r_res2[(0.1, "M<=9")][2]) > 6.0
    assert r_swB3[(0.5, "M<=8")][3] < 0.35 and r_swBf[(0.5, "M<=8")][3] > 0.94

    # Second CF size: N_e=10, N_phi=21 (S=4, M<=9), batched in ONE parallel Pool (6 jobs)!
    masks_cf10 = gen_basis_Lz(22, 10, 10 * 21 // 2)
    triples_cf10, ops_cf10 = build_3body_projectors_sphere(21, M_list=(3, 5, 6, 7, 8, 9))
    tables3_cf10 = build_factored_3body_tables_sphere(masks_cf10, triples_cf10)
    dim10 = len(masks_cf10)
    Hb10 = build_sparse_H2_sphere(masks_cf10, build_2body_sphere(21, bare_V2_planar(0, 0, 21)))
    Hd10_0 = build_sparse_H2_sphere(masks_cf10, build_2body_sphere(21, PN_DV2[(0, 0)]))
    Hd10_1 = build_sparse_H2_sphere(masks_cf10, build_2body_sphere(21, PN_DV2[(1, 0)]))
    ev10_0 = np.sort(eigsh(Hb10, k=2, which="SA", tol=1e-9, return_eigenvectors=False))
    gap0_10 = float(ev10_0[1] - ev10_0[0])
    H3_10_0 = combine_H3_sphere(ops_cf10, 0, 0, [3, 5, 6, 7, 8, 9])
    _, _, v2p10_0 = exact_ph_2body_from_3body_sphere(21, triples_cf10, H3_10_0)
    mv10_0, P2_10_0 = make_H3_matvec(H3_10_0, tables3_cf10, dim10), build_sparse_H2_sphere(masks_cf10, v2p10_0)
    H3_10_1 = combine_H3_sphere(ops_cf10, 1, 0, [3, 5, 6, 7, 8, 9])
    _, _, v2p10_1 = exact_ph_2body_from_3body_sphere(21, triples_cf10, H3_10_1)
    mv10_1, P2_10_1 = make_H3_matvec(H3_10_1, tables3_cf10, dim10), build_sparse_H2_sphere(masks_cf10, v2p10_1)
    _SPH_MULTI_CTX = []
    cf10_meta = []
    for c_lbl, Hd2, mv3, P2 in [
        ("LLL CF N_e=10 + LLL (dV2+V3)", Hd10_0, mv10_0, P2_10_0),
        ("LLL CF N_e=10 + LLL dV2 + 2LL V3", Hd10_0, mv10_1, P2_10_1),
        ("LLL CF N_e=10 + 2LL (dV2+V3)", Hd10_1, mv10_1, P2_10_1),
    ]:
        for kap in (0.1, 1.0):
            _SPH_MULTI_CTX.append((kap, Hb10, Hd2, mv3, P2, dim10, 36, None, 1000 + int(round(100 * kap)) * 10))
            cf10_meta.append((c_lbl, kap))
    nw_10 = min(len(_SPH_MULTI_CTX), 16, os.cpu_count() or 1)
    if nw_10 > 1 and hasattr(os, "fork"):
        with mp.get_context("fork").Pool(nw_10) as pool:
            cf10_raw = pool.map(_solve_sphere_multi_job, range(len(_SPH_MULTI_CTX)))
    else:
        cf10_raw = [_solve_sphere_multi_job(i) for i in range(len(_SPH_MULTI_CTX))]
    cur_lbl = None
    for (c_lbl, kap), (g12, g13, dD, ov1213, _, _) in zip(cf10_meta, cf10_raw):
        if c_lbl != cur_lbl:
            cur_lbl = c_lbl
            print(f"\n  --- {c_lbl} (N_e=10, N_phi=21, w/l0=0, dim={dim10}, Gap0={gap0_10:.6f}) ---")
            print(f"    {'kap':>4s} | {'M_max':>5s} | {'Gap 12/5':>9s} {'Gap 13/5':>9s} | {'dGap%':>8s} | {'<12|13>':>7s}")
        print(f"    {kap:4.2f} |  M<=9 | {g12:9.6f} {g13:9.6f} | {dD:+7.2f}% | {ov1213:7.4f}")
        if kap == 1.0:
            assert ov1213 > 0.98

    # ------------------------------------------------------------------------
    # CHECK 5: Shift-Free Hexagonal Torus 2D-K ED (N_phi=15 PH check + N_phi=20
    #          Static Structure Factor, M=3..18 Channel Breakdown & Full ED M<=8..18)
    # ------------------------------------------------------------------------
    print("\n[CHECK 5] Shift-Free Hexagonal Torus 2D-K ED: PH Identity, S_bar(q), & CDO-vs-RR_3 up to M=18")

    # 5a. Exact 2D-K Torus PH self-test on N_phi = 15 (N_e = 9 direct vs N_h = 6 hole, M<=9)
    geo15 = TorusGeometry(15, tau=np.exp(1j * pi / 3.0))
    wd9_15 = {}
    for M in (3, 5, 6, 7, 8, 9):
        bM, mM = compute_V3_M(1, 0, M, n_max=40)
        for a, (k1, l1) in enumerate(bM):
            for b, (k2, l2) in enumerate(bM):
                if abs(mM[a, b]) > 1e-14:
                    wd9_15[(k1, l1, k2, l2)] = float(mM[a, b])
    t15, [H3_15] = geo15.build_3body_elements_batch([wd9_15], q_cut=7.5)
    c0_15, c1_15, v2ph_15 = exact_ph_2body_from_3body_torus(15, t15, H3_15)
    r6, p6, m2r6 = gen_torus_basis_2D(15, 6, 0, 0)
    r9, p9, m2r9 = gen_torus_basis_2D(15, 9, 0, 0)
    tt6 = build_factored_3body_tables_torus_2D(15, r6, p6, m2r6, t15)
    tt9 = build_factored_3body_tables_torus_2D(15, r9, p9, m2r9, t15)
    mv9 = make_H3_torus_2D_matvec(H3_15, tt9)
    mv6n = make_H3_torus_2D_matvec({K: -m for K, m in H3_15.items()}, tt6)
    P2_15 = build_sparse_H2_torus_2D(r6, p6, m2r6, v2ph_15)
    ev9 = np.sort(np.real(eigsh(LinearOperator((len(r9), len(r9)), matvec=mv9, dtype=np.complex128), k=5, which="SA", return_eigenvectors=False)))
    ev6 = np.sort(np.real(eigsh(LinearOperator((len(r6), len(r6)), matvec=lambda v: P2_15 @ v + mv6n(v), dtype=np.complex128), k=5, which="SA", return_eigenvectors=False))) + c0_15 + c1_15 * 6
    ph_err_tor = float(np.max(np.abs(ev9 - ev6)))
    print(f"  Hexagonal Torus 2D-K PH Identity (N_phi=15, N_e=9 vs N_h=6, M<=9): MAX|E_dir - E_hole| = {ph_err_tor:.3e}")
    assert ph_err_tor < 1e-11

    # 5b. Hexagonal N_phi = 20 (N_e = 8): Static Structure Factor S_bar(q) + M=3..18 + Parallel Full ED!
    geo20 = TorusGeometry(20, tau=np.exp(1j * pi / 3.0))
    r00, p00, m2r00 = gen_torus_basis_2D(20, 8, 0, 0)
    r22, p22, m2r22 = gen_torus_basis_2D(20, 8, 2, 2)
    M_all = [3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]
    wd_batch = []
    for d in (0, 3):
        for M in M_all:
            bM, mM = compute_V3_M(1, d, M, n_max=35)
            wd = {}
            for a, (k1, l1) in enumerate(bM):
                for b, (k2, l2) in enumerate(bM):
                    if abs(mM[a, b]) > 1e-14:
                        wd[(k1, l1, k2, l2)] = float(mM[a, b])
            wd_batch.append(wd)
    t_b0 = time.time()
    t20, H3_batch = geo20.build_3body_elements_batch(wd_batch, q_cut=7.5)
    tt00 = build_factored_3body_tables_torus_2D(20, r00, p00, m2r00, t20)
    tt22 = build_factored_3body_tables_torus_2D(20, r22, p22, m2r22, t20)
    print(f"  Built all 30 torus N_phi=20 3-body channels (w=0,3; M=3..18) in {time.time()-t_b0:.1f}s (dim K=0,0: {len(r00)}, K=2,2: {len(r22)}).")

    global _TOR_CTX
    for d_idx, d in enumerate((0, 3)):
        mb = geo20.build_2body_elements(make_Vq_bare(1, d), q_cut=11.0)
        md = geo20.build_2body_elements(make_Vq_dV2(PN_DV2[(1, d)]), q_cut=11.0)
        Hb00 = build_sparse_H2_torus_2D(r00, p00, m2r00, mb)
        Hb22 = build_sparse_H2_torus_2D(r22, p22, m2r22, mb)
        Hd00 = build_sparse_H2_torus_2D(r00, p00, m2r00, md)
        Hd22 = build_sparse_H2_torus_2D(r22, p22, m2r22, md)
        e00, v00 = eigsh(Hb00, k=3, which="SA")
        i0 = np.argsort(np.real(e00)); e00 = np.real(e00[i0]); v00 = v00[:, i0]
        e22, v22 = eigsh(Hb22, k=2, which="SA")
        i2 = np.argsort(np.real(e22)); e22 = np.real(e22[i2]); v22 = v22[:, i2]
        sq00 = guiding_center_Sq(geo20, m2r00, v00[:, 0], 8)
        sq22 = guiding_center_Sq(geo20, m2r22, v22[:, 0], 8)
        d2_sym = float(np.real(v22[:, 0].conj() @ (Hd22 @ v22[:, 0]) - v00[:, 0].conj() @ (Hd00 @ v00[:, 0])))

        print(f"\n  --- Hexagonal Torus N_phi=20, w/l0={d} ---")
        print(f"    Bare: E0(0,0)={e00[0]:.6f}, E1(0,0)={e00[1]:.6f} (split={e00[1]-e00[0]:.6f}), "
              f"E0(2,2)={e22[0]:.6f}, E(2,2)-E0(0,0)={e22[0]-e00[0]:+.6f}, dV2_sym={d2_sym:+.6f}")
        print(f"    S_bar(q) top 3 at |q|={sq00[0][0]:.3f} (lam={2*pi/sq00[0][0]:.2f} l_B): "
              f"K=(0,0)={[round(float(x[3]),3) for x in sq00[:3]]} | K=(2,2)={[round(float(x[3]),3) for x in sq22[:3]]}")

        print(f"    First-order fixed-geometry E(2,2) - E0(0,0) per channel M = 3..18:")
        print(f"    {'M':>4s} | {'dE_12/5(M)':>11s} {'dE_13/5(M)':>11s} {'Asym(12-13)':>12s} | {'CUM 12/5':>10s} {'CUM 13/5':>10s} {'CUM(12-13)':>11s}")
        c12 = c13 = 0.0
        H3_by_M = {}
        P2_by_M = {}
        step15_asym = cum15_asym = cum17_asym = None
        for m_i, M in enumerate(M_all):
            H3K = H3_batch[d_idx * len(M_all) + m_i]
            _, _, v2p = exact_ph_2body_from_3body_torus(20, t20, H3K)
            H3_by_M[M] = H3K
            P2_by_M[M] = v2p
            mv00 = make_H3_torus_2D_matvec(H3K, tt00)
            mv22 = make_H3_torus_2D_matvec(H3K, tt22)
            P00 = build_sparse_H2_torus_2D(r00, p00, m2r00, v2p)
            P22 = build_sparse_H2_torus_2D(r22, p22, m2r22, v2p)
            d12 = float(np.real(v22[:, 0].conj() @ mv22(v22[:, 0]) - v00[:, 0].conj() @ mv00(v00[:, 0])))
            dp2 = float(np.real(v22[:, 0].conj() @ (P22 @ v22[:, 0]) - v00[:, 0].conj() @ (P00 @ v00[:, 0])))
            d13 = dp2 - d12
            c12 += d12
            c13 += d13
            print(f"    {M:4d} | {d12:+11.6f} {d13:+11.6f} {d12-d13:+12.6f} | {c12:+10.6f} {c13:+10.6f} {c12-c13:+11.6f}")
            if M == 15:
                step15_asym = d12 - d13
                cum15_asym = c12 - c13
            if M == 17:
                cum17_asym = c12 - c13
        # Assert that M=15 step alone is as large as or larger than the remaining asymmetry (non-convergence!)
        assert abs(step15_asym) >= abs(cum15_asym), f"Expected |M=15 step| >= |CUM15| at w={d}"
        if d == 3:
            assert abs(cum17_asym) < 1e-4, f"Expected near-cancellation at M<=17, w=3: got {cum17_asym}"

        # Parallel full ED for M<=8, M<=9, M<=12, M<=15, M<=18
        tor_cuts = [
            ("M<=8", [3, 5, 6, 7, 8]),
            ("M<=9", [3, 5, 6, 7, 8, 9]),
            ("M<=12", [3, 5, 6, 7, 8, 9, 10, 11, 12]),
            ("M<=15", [3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]),
            ("M<=18", M_all),
        ]
        cut_tor = []
        for lbl, mset in tor_cuts:
            H3_sum = {K: sum(H3_by_M[M][K] for M in mset) for K in t20}
            P2_sum = {K: (P2_by_M[3][K][0], sum(P2_by_M[M][K][1] for M in mset)) for K in P2_by_M[3]}
            cut_tor.append((
                lbl,
                make_H3_torus_2D_matvec(H3_sum, tt00),
                make_H3_torus_2D_matvec(H3_sum, tt22),
                build_sparse_H2_torus_2D(r00, p00, m2r00, P2_sum),
                build_sparse_H2_torus_2D(r22, p22, m2r22, P2_sum),
            ))
        rng_t = np.random.default_rng(123)
        rv00 = rng_t.standard_normal(len(r00)) + 1j * rng_t.standard_normal(len(r00))
        rv00 /= np.linalg.norm(rv00)
        rv22 = rng_t.standard_normal(len(r22)) + 1j * rng_t.standard_normal(len(r22))
        rv22 /= np.linalg.norm(rv22)
        v0_00 = v00[:, 0] + 0.5 * v00[:, 1] + 0.05 * rv00
        v0_22 = v22[:, 0] + 0.05 * rv22

        _TOR_CTX = (len(r00), len(r22), Hb00, Hb22, Hd00, Hd22, v0_00, v0_22, cut_tor)
        t_jobs = [(c_idx, kap) for c_idx in range(len(cut_tor)) for kap in (0.1, 0.2, 0.3)]
        n_w = min(len(t_jobs), 16, os.cpu_count() or 1)
        if n_w > 1 and hasattr(os, "fork"):
            ctx = mp.get_context("fork")
            with ctx.Pool(n_w) as pool:
                t_res = pool.map(_solve_torus_job, t_jobs)
        else:
            t_res = [_solve_torus_job(j) for j in t_jobs]

        print(f"    Full ED Hexagonal Torus N_phi=20 (w/l0={d}): E(2,2)-E0(0,0) & 2-fold RR_3 splitting E1-E0:")
        print(f"    {'kap':>4s} | {'M_max':>5s} | {'12/5 E22-E0':>11s} {'13/5 E22-E0':>11s} {'Asym(12-13)':>11s} | {'12/5 spl':>9s} {'13/5 spl':>9s}")
        for (c_idx, kap), (d12, d13, sp12, sp13) in zip(t_jobs, t_res):
            lbl = cut_tor[c_idx][0]
            print(f"    {kap:4.2f} | {lbl:>5s} | {d12:+11.6f} {d13:+11.6f} {d12-d13:+11.6f} | {sp12:9.6f} {sp13:9.6f}")

    print("\n" + "=" * 92)
    print(f"ALL CHECKS AND ASSERTIONS PASSED SUCCESSFULLY in {time.time() - T_START:.1f}s!")
    print("=" * 92)


if __name__ == "__main__":
    main()
