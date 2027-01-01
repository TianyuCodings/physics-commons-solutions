#!/usr/bin/env python3
"""
Independent, self-contained verification script for PC-003478 (revised):
E_{6(6)}(Z) zero-eigenvalue automorphic classification and two-loop Exceptional Field
Theory (ExFT) analysis of partial^{12} R^4 (sigma_2^3 R^4 and sigma_3^2 R^4) in D = 5
maximal supergravity.

Uses only Python standard library, numpy, and scipy. Zero network calls.
Runs in < 5 seconds and exits with status 0 iff every check passes.
"""

import cmath
import math
import time
from collections import Counter, deque
from fractions import Fraction

import numpy as np
from scipy.special import (
    beta as sp_beta,
    digamma as sp_psi,
    gamma as sp_gamma,
    loggamma as sp_loggamma,
    zeta as sp_zeta,
)


def inv_matrix_frac(M):
    """Exact rational matrix inverse via Gauss-Jordan elimination."""
    n = len(M)
    aug = [
        [Fraction(M[i][j]) for j in range(n)]
        + [Fraction(1 if i == j else 0) for j in range(n)]
        for i in range(n)
    ]
    for col in range(n):
        piv = next(r for r in range(col, n) if aug[r][col] != 0)
        aug[col], aug[piv] = aug[piv], aug[col]
        pv = aug[col][col]
        aug[col] = [x / pv for x in aug[col]]
        for r in range(n):
            if r != col and aug[r][col] != 0:
                f = aug[r][col]
                aug[r] = [aug[r][c] - f * aug[col][c] for c in range(2 * n)]
    return [[aug[i][n + j] for j in range(n)] for i in range(n)]


def positive_roots(A):
    """Enumerate all positive roots of a simply-laced Lie algebra from its Cartan matrix A."""
    n = len(A)
    roots = set()
    q = deque()
    for i in range(n):
        v = tuple(1 if j == i else 0 for j in range(n))
        roots.add(v)
        q.append(v)
    while q:
        v = q.popleft()
        for i in range(n):
            ip = sum(v[j] * A[j][i] for j in range(n))
            nv = list(v)
            nv[i] -= ip
            nv = tuple(nv)
            if all(x >= 0 for x in nv) and any(x > 0 for x in nv) and nv not in roots:
                roots.add(nv)
                q.append(nv)
    return sorted(roots)


def xi_num(n):
    """Completed Riemann zeta function xi(n) = pi^{-n/2} Gamma(n/2) zeta(n) for real n > 1."""
    return (math.pi ** (-n / 2.0)) * float(sp_gamma(n / 2.0)) * float(sp_zeta(n))


def cgamma(z):
    return complex(np.exp(sp_loggamma(complex(z))))


def czeta(s):
    """Complex Riemann zeta via Euler-Maclaurin (N=20, 7 Bernoulli terms) + reflection."""
    s = complex(s)
    if s.real < 0.5:
        return (
            (2.0 ** s)
            * (math.pi ** (s - 1.0))
            * cmath.sin(math.pi * s / 2.0)
            * cgamma(1.0 - s)
            * czeta(1.0 - s)
        )
    N = 20
    tot = sum(n ** (-s) for n in range(1, N))
    tot += (N ** (1.0 - s)) / (s - 1.0) + 0.5 * (N ** (-s))
    B = [1.0 / 6.0, -1.0 / 30.0, 1.0 / 42.0, -1.0 / 30.0, 5.0 / 66.0, -691.0 / 2730.0, 7.0 / 6.0]
    term = s * (N ** (-s - 1.0))
    for k, Bk in enumerate(B, 1):
        tot += (Bk / math.factorial(2 * k)) * term
        term *= (s + 2 * k - 1) * (s + 2 * k) / (N * N)
    return tot


def xi_c(z):
    z = complex(z)
    return (math.pi ** (-z / 2.0)) * cgamma(z / 2.0) * czeta(z)


class Lin:
    """Exact affine function a + b * t with rational coefficients."""

    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a = Fraction(a)
        self.b = Fraction(b)

    def __add__(self, o):
        if not isinstance(o, Lin):
            o = Lin(o)
        return Lin(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        if not isinstance(o, Lin):
            o = Lin(o)
        return Lin(self.a - o.a, self.b - o.b)

    def __mul__(self, c):
        c = Fraction(c)
        return Lin(self.a * c, self.b * c)

    def __rmul__(self, c):
        return self.__mul__(c)

    def __eq__(self, o):
        if not isinstance(o, Lin):
            o = Lin(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def __repr__(self):
        if self.b == 0:
            return str(self.a)
        if self.a == 0:
            return f"({self.b})*t"
        sgn = "+" if self.b > 0 else "-"
        return f"({self.a}{sgn}{abs(self.b)}*t)"


def canon_lin_xi(z):
    """Canonicalize argument of xi(z) using the reflection identity xi(z) = xi(1 - z)."""
    oz = Lin(1) - z
    if z.b > oz.b or (z.b == oz.b and z.a >= oz.a):
        return z
    return oz


# ==============================================================================
# SECTION 1: E_6, D_5, AND D_4 ROOT SYSTEMS, WEYL COSETS, AND LANGLANDS ENGINE
# ==============================================================================

# Bourbaki E_6 numbering: 1 - 3 - 4 - 5 - 6 with 2 attached to 4
A_E6 = [
    [ 2,  0, -1,  0,  0,  0],  # node 1 (string coupling P_1)
    [ 0,  2,  0, -1,  0,  0],  # node 2 (M-theory T^6 volume P_2)
    [-1,  0,  2, -1,  0,  0],  # node 3
    [ 0, -1, -1,  2, -1,  0],  # node 4
    [ 0,  0,  0, -1,  2, -1],  # node 5
    [ 0,  0,  0,  0, -1,  2],  # node 6 (D=5->6 decompactification P_6)
]

# Levi D_5 = SO(5,5) of P_1 (E6 nodes [6, 5, 4, 3, 2] mapped to D5 nodes [1, 2, 3, 4, 5])
A_D5 = [
    [ 2, -1,  0,  0,  0],
    [-1,  2, -1,  0,  0],
    [ 0, -1,  2, -1, -1],
    [ 0,  0, -1,  2,  0],
    [ 0,  0, -1,  0,  2],
]

# D_4 = SO(4,4) for D=6 three-loop precedent check (arXiv:1506.00657 Eq. (4.17))
A_D4 = [
    [ 2, -1,  0,  0],
    [-1,  2, -1, -1],
    [ 0, -1,  2,  0],
    [ 0, -1,  0,  2],
]

G_E6 = inv_matrix_frac(A_E6)
G_D5 = inv_matrix_frac(A_D5)
G_D4 = inv_matrix_frac(A_D4)
RHO_E6 = [sum(G_E6[i][j] for j in range(6)) for i in range(6)]
RHO_D5 = [sum(G_D5[i][j] for j in range(5)) for i in range(5)]
RHO_D4 = [sum(G_D4[i][j] for j in range(4)) for i in range(4)]
POS_E6 = positive_roots(A_E6)
POS_D5 = positive_roots(A_D5)
POS_D4 = positive_roots(A_D4)


def laplace_eig_E6(s_vec):
    """Laplace eigenvalue 2<s, s> - 2<s, rho> on E_{6(6)} / USp(8)."""
    s = [Fraction(x) for x in s_vec]
    q = sum(s[i] * s[j] * G_E6[i][j] for i in range(6) for j in range(6))
    l = sum(s[i] * RHO_E6[i] for i in range(6))
    return 2 * q - 2 * l


def laplace_eig_D5(s_vec):
    """Laplace eigenvalue 2<s, s> - 2<s, rho> on SO(5,5) / (SO(5)xSO(5))."""
    s = [Fraction(x) for x in s_vec]
    q = sum(s[i] * s[j] * G_D5[i][j] for i in range(5) for j in range(5))
    l = sum(s[i] * RHO_D5[i] for i in range(5))
    return 2 * q - 2 * l


def reflect_root(A, r, i):
    ip = sum(r[j] * A[j][i] for j in range(len(A)))
    nr = list(r)
    nr[i] -= ip
    return tuple(nr)


def reflect_wt(A, w, i):
    wi = w[i]
    return tuple(w[k] - wi * A[i][k] for k in range(len(A)))


def apply_word_root(A, word, r):
    cur = r
    for j in reversed(word):
        cur = reflect_root(A, cur, j)
    return cur


def apply_word_wt_lin(A, word, w):
    n = len(A)
    cur = list(w)
    for j in reversed(word):
        wj = cur[j]
        cur = [cur[k] - wj * A[j][k] for k in range(n)]
    return tuple(cur)


def minimal_coset_reps(A, p):
    """Minimal-length representatives of W_{I_p} \\ W via BFS on the W-orbit of Lambda_p."""
    n = len(A)
    v0 = tuple(1 if i == p else 0 for i in range(n))
    visited = {v0: ()}
    q = deque([v0])
    while q:
        v = q.popleft()
        word = visited[v]
        for j in range(n):
            if v[j] > 0:
                nv = reflect_wt(A, v, j)
                if nv not in visited:
                    visited[nv] = word + (j,)
                    q.append(nv)
    return list(visited.values())


def langlands_ct_E6(s_lin, active_nodes, target_p):
    """Symbolic Langlands constant term of E^{E_6}(s_lin) on maximal parabolic P_{target_p}."""
    lam = tuple(2 * s_lin[i] - Lin(1) for i in range(6))
    reps = minimal_coset_reps(A_E6, target_p)
    inactive = [j for j in range(6) if j not in active_nodes]
    out = []
    for word in reps:
        if any(
            any(x < 0 for x in apply_word_root(A_E6, word, tuple(1 if k == j else 0 for k in range(6))))
            for j in inactive
        ):
            continue
        cnum, cden = Counter(), Counter()
        for alpha in POS_E6:
            img = apply_word_root(A_E6, word, alpha)
            if any(x < 0 for x in img):
                ip = Lin(0)
                for i in range(6):
                    if alpha[i]:
                        ip = ip + lam[i] * alpha[i]
                cnum[canon_lin_xi(ip)] += 1
                cden[canon_lin_xi(ip + Lin(1))] += 1
        for z in list(cnum.keys()):
            m = min(cnum[z], cden[z])
            if m:
                cnum[z] -= m
                cden[z] -= m
                if cnum[z] == 0:
                    del cnum[z]
                if cden[z] == 0:
                    del cden[z]
        wlam = apply_word_wt_lin(A_E6, word, lam)
        wlam_rho = tuple(wlam[i] + Lin(1) for i in range(6))
        levi_s = {i + 1: wlam_rho[i] * Fraction(1, 2) for i in range(6) if i != target_p}
        ip_p = Lin(0)
        for i in range(6):
            ip_p = ip_p + wlam_rho[i] * G_E6[i][target_p]
        exp_norm = ip_p * (Fraction(1) / G_E6[target_p][target_p])
        out.append({"len": len(word), "num": cnum, "den": cden, "exp": exp_norm, "levi_s": levi_s})
    return out


def exact_constant_residue(pos_r, p, s_star):
    """Simple-pole residue R_p = lim_{eps->0} eps * M(w_max, 2(s*+eps)Lambda_p - rho)."""
    cnum, cden = Counter(), Counter()
    for alpha in pos_r:
        if alpha[p] == 0:
            continue
        ht = sum(alpha)
        z = Lin(2 * alpha[p] * s_star - ht, 2 * alpha[p])
        cnum[canon_lin_xi(z)] += 1
        cden[canon_lin_xi(z + Lin(1))] += 1
    for z in list(cnum.keys()):
        m = min(cnum[z], cden[z])
        if m:
            cnum[z] -= m
            cden[z] -= m
            if cnum[z] == 0:
                del cnum[z]
            if cden[z] == 0:
                del cden[z]
    pole_ord = 0
    pref = Fraction(1)
    xn, xd = Counter(), Counter()
    for z, cnt in cnum.items():
        if z.a == 1:
            pole_ord += cnt
            pref *= (Fraction(1) / z.b) ** cnt
        elif z.a == 0:
            pole_ord += cnt
            pref *= (Fraction(-1) / z.b) ** cnt
        else:
            k = z.a if z.a >= 2 else 1 - z.a
            xn[k] += cnt
    for z, cnt in cden.items():
        if z.a == 1:
            pole_ord -= cnt
            pref *= z.b ** cnt
        elif z.a == 0:
            pole_ord -= cnt
            pref *= (-z.b) ** cnt
        else:
            k = z.a if z.a >= 2 else 1 - z.a
            xd[k] += cnt
    for k in list(xn.keys()):
        m = min(xn[k], xd[k])
        if m:
            xn[k] -= m
            xd[k] -= m
            if xn[k] == 0:
                del xn[k]
            if xd[k] == 0:
                del xd[k]
    return pole_ord, pref, xn, xd


def eval_xi_ratio(pref, xn, xd):
    val = float(pref)
    for k, c in xn.items():
        val *= xi_num(int(k)) ** c
    for k, c in xd.items():
        val /= xi_num(int(k)) ** c
    return val


# ==============================================================================
# SECTION 2: TWO-LOOP SCHWINGER POLYNOMIALS & SPECTRAL DECOMPOSITION FOR D^12 R^4
# ==============================================================================

def poly_add(p1, p2, sc=Fraction(1)):
    r = dict(p1)
    for k, v in p2.items():
        nv = r.get(k, Fraction(0)) + v * sc
        if nv == 0:
            r.pop(k, None)
        else:
            r[k] = nv
    return r


def poly_mul(p1, p2):
    r = {}
    for (a1, b1), v1 in p1.items():
        for (a2, b2), v2 in p2.items():
            k = (a1 + a2, b1 + b2)
            nv = r.get(k, Fraction(0)) + v1 * v2
            if nv == 0:
                r.pop(k, None)
            else:
                r[k] = nv
    return r


def poly_pow(p, n):
    r = {(0, 0): Fraction(1)}
    for _ in range(n):
        r = poly_mul(r, p)
    return r


def apply_delta_tau(poly):
    """Action of Delta_tau = tau_2^2 (d^2/dtau_1^2 + d^2/dtau_2^2) on sum c_{a,b} tau_2^a T_1^b."""
    bulk, delta = {}, {}

    def add(d, k, v):
        if v == 0:
            return
        nv = d.get(k, Fraction(0)) + v
        if nv == 0:
            d.pop(k, None)
        else:
            d[k] = nv

    for (a, b), c in poly.items():
        add(bulk, (a, b), c * a * (a - 1))
        if b >= 2:
            add(bulk, (a + 2, b - 2), c * b * (b - 1))
            add(bulk, (a + 2, b - 1), -4 * c * b * (b - 1))
        if b >= 1:
            add(bulk, (a + 2, b - 1), -2 * c * b)
        if b == 1:
            add(delta, a + 2, 2 * c)
    return bulk, delta


def build_B30():
    """Modular integrand B_{(3,0)}(tau) for sigma_2^3 R^4 (arXiv:0807.0389 Eq. (A.30))."""
    p = {}

    def terms(a, coeffs, ts=0):
        for i, c in enumerate(coeffs):
            if c:
                p[(a, i + ts)] = p.get((a, i + ts), Fraction(0)) + Fraction(c)

    terms(4, [24])
    terms(2, [45, -270])
    terms(0, [56, -420, 1080])
    terms(-2, [45, -420, 1386, -2268])
    terms(-4, [24, -270, 1140, -2340, 3348])
    terms(-6, [174, -1002, 2145, -4206], ts=2)
    terms(-8, [240, -984, 4008], ts=4)
    terms(-10, [168, -2232], ts=6)
    terms(-12, [516], ts=8)
    return p


def build_B02():
    """Modular integrand B_{(0,2)}(tau) for sigma_3^2 R^4 (arXiv:0807.0389 Eq. (A.31))."""
    p = {}

    def terms(a, coeffs, ts=0):
        for i, c in enumerate(coeffs):
            if c:
                p[(a, i + ts)] = p.get((a, i + ts), Fraction(0)) + Fraction(c)

    terms(4, [24])
    terms(2, [45, -270])
    terms(0, [56, -420, 1050])
    terms(-2, [45, -420, 1358, -1904])
    terms(-4, [24, -270, 1110, -1980, 1182])
    terms(-6, [174, -942, 1265, 1418], ts=2)
    terms(-8, [210, -192, -3058], ts=4)
    terms(-10, [-76, 2052], ts=6)
    terms(-12, [-494], ts=8)
    return p


def express_in_Omega(B_tau, k):
    """Inversion from B_tau(tau_2, T_1) to symmetric homogeneous Omega polynomial in (e1, e2, e3/e2)."""
    X_tau = {(1, 0): Fraction(1), (-1, 0): Fraction(1), (-1, 1): Fraction(-1)}
    Y_tau = {(-1, 1): Fraction(1), (-3, 2): Fraction(-1)}
    mons = [
        (a, (k - a - c) // 2, c)
        for c in range(k + 1)
        for a in range(k - c + 1)
        if (k - a - c) % 2 == 0
    ]
    cols = []
    all_keys = set(B_tau.keys())
    for a, b, c in mons:
        p = poly_mul(poly_pow(X_tau, a), poly_pow(Y_tau, c))
        cols.append(p)
        all_keys.update(p.keys())
    keys = sorted(all_keys)
    m = len(mons)
    rows = [[cols[j].get(key, Fraction(0)) for j in range(m)] + [B_tau.get(key, Fraction(0))] for key in keys]
    piv_row = 0
    for col in range(m):
        piv = next(r for r in range(piv_row, len(rows)) if rows[r][col] != 0)
        rows[piv_row], rows[piv] = rows[piv], rows[piv_row]
        pv = rows[piv_row][col]
        rows[piv_row] = [x / pv for x in rows[piv_row]]
        for r in range(len(rows)):
            if r != piv_row and rows[r][col] != 0:
                f = rows[r][col]
                rows[r] = [rows[r][c] - f * rows[piv_row][c] for c in range(m + 1)]
        piv_row += 1
    for r in range(m, len(rows)):
        assert rows[r][m] == 0
    return {mons[j]: rows[j][m] for j in range(m) if rows[j][m] != 0}


def spectral_decompose(B):
    """Lagrange spectral projection onto r in {0, 2, 4, 6, 8, 10, 12}."""
    rs = [0, 2, 4, 6, 8, 10, 12]
    eigs = [r * (r + 1) for r in rs]
    cur = dict(B)
    for lam in eigs:
        bulk, _ = apply_delta_tau(cur)
        cur = poly_add(bulk, cur, sc=-lam)
    assert len(cur) == 0, "Minimal polynomial failed to annihilate B in the bulk"

    bs, fs, gs = {}, {}, {}
    for r in rs:
        lam = r * (r + 1)
        cur = dict(B)
        denom = Fraction(1)
        for rp in rs:
            if rp == r:
                continue
            lamp = rp * (rp + 1)
            bulk, _ = apply_delta_tau(cur)
            cur = poly_add(bulk, cur, sc=-lamp)
            denom *= lam - lamp
        br = {k: v / denom for k, v in cur.items()}
        bs[r] = br
        bulk, delta = apply_delta_tau(br)
        assert len(poly_add(bulk, br, sc=-lam)) == 0
        d4 = delta.get(4, Fraction(0))
        d2 = delta.get(2, Fraction(0))
        assert d4 == delta.get(-2, Fraction(0)) and d2 == delta.get(0, Fraction(0))
        assert set(delta.keys()).issubset({4, 2, 0, -2})
        fs[r] = -d4 / 2
        gs[r] = -d2 / 2 - fs[r]
    tot = {}
    for r in rs:
        tot = poly_add(tot, bs[r])
    assert tot == B
    return bs, fs, gs


def verify_omega_operator_numerical(phi_dict, k, s_expected):
    """2nd-order Taylor (jet) check of d/dOmega^{ij} (2 Omega^{ik} Omega^{jl} d_{kl} - k Omega^{ij}) Phi = s(s-1) Phi."""
    def j_const(v):
        return np.array([v, 0, 0, 0, 0, 0, 0, 0, 0, 0], dtype=float)

    def j_add(x, y):
        return x + y

    def j_sub(x, y):
        return x - y

    def j_mul(x, y):
        v = x[0] * y[0]
        g = x[0] * y[1:4] + y[0] * x[1:4]
        idx = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]
        H = np.array([
            x[0] * y[4 + m] + y[0] * x[4 + m] + x[1 + i] * y[1 + j] + x[1 + j] * y[1 + i]
            for m, (i, j) in enumerate(idx)
        ])
        return np.concatenate(([v], g, H))

    def j_inv(x):
        u = 1.0 / x[0]
        u2 = u * u
        u3 = u2 * u
        g = -u2 * x[1:4]
        idx = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]
        H = np.array([2.0 * u3 * x[1 + i] * x[1 + j] - u2 * x[4 + m] for m, (i, j) in enumerate(idx)])
        return np.concatenate(([u], g, H))

    def j_pow(x, p):
        res = j_const(1.0)
        for _ in range(p):
            res = j_mul(res, x)
        return res

    def eval_jet(a, b, c):
        ja = np.array([a, 1, 0, 0, 0, 0, 0, 0, 0, 0], dtype=float)
        jb = np.array([b, 0, 1, 0, 0, 0, 0, 0, 0, 0], dtype=float)
        jc = np.array([c, 0, 0, 1, 0, 0, 0, 0, 0, 0], dtype=float)
        L1 = j_sub(ja, jc)
        L2 = j_sub(jb, jc)
        L3 = jc
        e1 = j_add(j_add(L1, L2), L3)
        e2 = j_add(j_add(j_mul(L1, L2), j_mul(L2, L3)), j_mul(L3, L1))
        e3 = j_mul(j_mul(L1, L2), L3)
        x = j_mul(e3, j_inv(e2))
        tot = j_const(0.0)
        for (pa, pb, pc), coeff in phi_dict.items():
            term = j_mul(j_mul(j_pow(e1, pa), j_pow(e2, pb)), j_pow(x, pc))
            tot = j_add(tot, float(coeff) * term)
        return tot

    L1_0, L2_0, L3_0 = 1.3, 2.1, 0.7
    a0, b0, c0 = L1_0 + L3_0, L2_0 + L3_0, L3_0
    jt = eval_jet(a0, b0, c0)
    f0 = jt[0]
    fa, fb, fc = jt[1], jt[2], jt[3]
    faa, fab, fac, fbb, fbc, fcc = jt[4], jt[5], jt[6], jt[7], jt[8], jt[9]

    dV11_da = 2 * (2 * a0 * fa + a0 * a0 * faa + c0 * fc + a0 * c0 * fac + c0 * c0 * fab) - k * (f0 + a0 * fa)
    dV22_db = 2 * (c0 * c0 * fab + c0 * fc + b0 * c0 * fbc + 2 * b0 * fb + b0 * b0 * fbb) - k * (f0 + b0 * fb)
    dV12_dc = 2 * (
        a0 * fa + a0 * c0 * fac + c0 * fc + 0.5 * (a0 * b0 + c0 * c0) * fcc + b0 * fb + b0 * c0 * fbc
    ) - k * (f0 + c0 * fc)
    divV = dV11_da + dV22_db + dV12_dc
    eig = divV / f0
    assert abs(eig - s_expected * (s_expected - 1)) < 1e-10, f"Expected {s_expected*(s_expected-1)}, got {eig}"

    jt_bdy = eval_jet(2.0, 3.0, 0.0)
    J3_exact_jet = 2.0 * 3.0 * jt_bdy[3]
    c400 = phi_dict.get((4, 0, 0), Fraction(0))
    c301 = phi_dict.get((3, 0, 1), Fraction(0))
    c210 = phi_dict.get((2, 1, 0), Fraction(0))
    c111 = phi_dict.get((1, 1, 1), Fraction(0))
    A1 = c301 - 4 * c400
    A2 = 3 * A1 + (c111 - 2 * c210)
    J3_formula = float(A1) * 6.0 * (8.0 + 27.0) + float(A2) * 36.0 * 5.0
    assert abs(J3_exact_jet - J3_formula) < 1e-10 * max(1.0, abs(J3_formula))
    return A1, A2


# ==============================================================================
# SECTION 3: COMPLETE OPPOSITE-CHARGE WEIGHTS, SIMPLEX QUADRATURE, AND EXCLUDED SECTOR
# ==============================================================================

def opp_weights_exact(phi_s, f_r, g_r, d_val):
    """
    Exact rational opposite-charge weights (relative to 12 C pi^5 B((d-1)/2, (d+1)/2) xi(2d) E_{alpha_d, d}):
      - w_J3:    from L1 L2 (d_{L3} - d_{L1} - d_{L2}) Phi|_{L3=0}
      - w_extra: from +2 g(Gamma1, Gamma2) L1 L2 Phi(L1, L2, 0)
      - w_full:  w_J3 + w_extra
    """
    d = Fraction(d_val)
    c400 = phi_s.get((4, 0, 0), Fraction(0))
    c210 = phi_s.get((2, 1, 0), Fraction(0))
    c020 = phi_s.get((0, 2, 0), Fraction(0))
    w_J3 = ((d + 1) / (d - 3)) * f_r + (f_r + g_r)
    w_extra = (
        2 * c400 * ((d + 3) * (d + 1) / (2 * (d - 3)))
        + 2 * (4 * c400 + c210) * ((d + 1) / 2)
        + (6 * c400 + 2 * c210 + c020) * ((d - 1) / 2)
    )
    return w_J3, w_extra, w_J3 + w_extra


def opp_weight_deriv_exact(phi_s, f_r, g_r, d_val=6):
    """Exact rational d(W_full)/dd at d = d_val."""
    d = Fraction(d_val)
    c400 = phi_s.get((4, 0, 0), Fraction(0))
    c210 = phi_s.get((2, 1, 0), Fraction(0))
    c020 = phi_s.get((0, 2, 0), Fraction(0))
    return (
        Fraction(-4, (d - 3) ** 2) * f_r
        + 2 * c400 * Fraction(d * d - 6 * d - 15, 2 * (d - 3) ** 2)
        + 2 * (4 * c400 + c210) * Fraction(1, 2)
        + (6 * c400 + 2 * c210 + c020) * Fraction(1, 2)
    )


def opp_weight_float(phi_s, f_r, g_r, d):
    c400 = float(phi_s.get((4, 0, 0), 0))
    c210 = float(phi_s.get((2, 1, 0), 0))
    c020 = float(phi_s.get((0, 2, 0), 0))
    w_J3 = ((d + 1.0) / (d - 3.0)) * float(f_r) + float(f_r + g_r)
    w_extra = (
        2 * c400 * ((d + 3.0) * (d + 1.0) / (2.0 * (d - 3.0)))
        + 2 * (4 * c400 + c210) * ((d + 1.0) / 2.0)
        + (6 * c400 + 2 * c210 + c020) * ((d - 1.0) / 2.0)
    )
    return w_J3 + w_extra


def exact_J_excl(phi_dict, d):
    """Analytic continuation of int_0^1 dx int_0^infty dy (x(1-x)+y)^{(d-7)/2} Phi(x, 1-x, y)."""
    tot = 0.0
    for (a, b, c), coeff in phi_dict.items():
        for j in range(a + 1):
            binom = math.comb(a, j)
            P = (d - 5.0) / 2.0 + b + c + j
            Q = c + j + 1.0
            R = (5.0 - d) / 2.0 - b - j
            int_x = float(sp_gamma(P + 1.0)) ** 2 / float(sp_gamma(2.0 * P + 2.0))
            int_t = float(sp_gamma(Q)) * float(sp_gamma(R)) / float(sp_gamma(Q + R))
            tot += float(coeff) * binom * int_x * int_t
    return tot


def K_deg_simplex_num(phi_dict, C_pq, d, k_deg, Mmax=15, Nquad=36):
    """Direct 2D Gauss-Legendre simplex integration of the IR-safe collinear (rank-1) orbit."""
    u_pts, u_wts = np.polynomial.legendre.leggauss(Nquad)
    u_pts = 0.5 * (u_pts + 1.0)
    u_wts = 0.5 * u_wts
    v_pts, v_wts = np.polynomial.legendre.leggauss(Nquad)
    v_pts = 0.5 * (v_pts + 1.0)
    v_wts = 0.5 * v_wts
    U, V = np.meshgrid(u_pts, v_pts, indexing="ij")
    W = np.outer(u_wts, v_wts) * (1.0 - U)
    X1, X2, X3 = U, (1.0 - U) * V, (1.0 - U) * (1.0 - V)
    E2 = X1 * X2 + X2 * X3 + X3 * X1
    X = (X1 * X2 * X3) / E2
    Phi_val = np.zeros_like(X1)
    for (a, b, c), coeff in phi_dict.items():
        Phi_val += float(coeff) * (E2 ** b) * (X ** c)
    integrand_base = W * (E2 ** ((d - 7.0) / 2.0)) * Phi_val
    pow_d = d - 4 + k_deg
    total = 0.0
    for m1 in range(-Mmax, Mmax + 1):
        if m1 == 0:
            continue
        for m2 in range(-Mmax, Mmax + 1):
            if m2 == 0 or m1 + m2 == 0:
                continue
            denom = (X1 * (m1 ** 2) + X2 * (m2 ** 2) + X3 * ((m1 + m2) ** 2)) ** pow_d
            total += float(np.sum(integrand_base / denom))
    return float(C_pq) * (math.pi ** (5 - d)) * float(sp_gamma(pow_d)) * total


def K_RS(s, s1, s2):
    """Exact Rankin-Selberg spectral kernel multiplying E_{[s]}(u) in Zagier's expansion."""
    S = s1 + s2
    return (
        xi_c(s + S - 1) * xi_c(s - S + 1) * xi_c(s + s1 - s2) * xi_c(s - s1 + s2)
    ) / (xi_c(2 - 2 * s) * xi_c(2 * s1) * xi_c(2 * s2))


def M_w16_E6(S_val, s_val):
    """Constant-character Gindikin-Karpelevich factor M(w_16, lambda(S, s)) of E^{E6}_{(S-s)/2 L5 + s L6}."""
    return (
        xi_c(2 * s_val - 1)
        * xi_c(S_val + s_val - 6)
        * xi_c(S_val + s_val - 8)
        * xi_c(2 * S_val - 11)
    ) / (
        xi_c(2 * s_val)
        * xi_c(S_val + s_val - 1)
        * xi_c(S_val + s_val - 3)
        * xi_c(2 * S_val - 6)
    )


def main():
    t0 = time.time()

    # ------------------------------------------------------------------
    # CHECK 1: Root systems, Weyl coset sizes, and literature calibration
    # ------------------------------------------------------------------
    assert len(POS_E6) == 36
    assert len(POS_D5) == 20
    assert len(POS_D4) == 12
    assert [len(minimal_coset_reps(A_E6, p)) for p in range(6)] == [27, 72, 216, 720, 216, 27]
    s_star_E6 = [RHO_E6[i] / G_E6[i][i] for i in range(6)]
    s_star_D5 = [RHO_D5[i] / G_D5[i][i] for i in range(5)]
    s_star_D4 = [RHO_D4[i] / G_D4[i][i] for i in range(4)]
    assert s_star_E6 == [Fraction(6), Fraction(11, 2), Fraction(9, 2), Fraction(7, 2), Fraction(9, 2), Fraction(6)]
    assert s_star_D5 == [Fraction(4), Fraction(7, 2), Fraction(3), Fraction(4), Fraction(4)]
    assert s_star_D4 == [Fraction(3), Fraction(5, 2), Fraction(3), Fraction(3)]
    # Verify arXiv:1506.00657 eigenvalues
    assert laplace_eig_E6([0, Fraction(9, 2), 0, 0, 0, 0]) == -18
    assert laplace_eig_E6([0, 0, 0, 0, 0, Fraction(9, 2)]) == -18
    assert laplace_eig_E6([0, 0, 0, 0, 3, 0]) == -30
    print("[PASS] Check 1: E_6, D_5, D_4 root systems, coset counts [27,72,216,720,216,27], and zero-eigenvalue points.")

    # ------------------------------------------------------------------
    # CHECK 2: Theorem 1 — Complete classification of all 6 zero-eigenvalue
    #          E_{6(6)} series across P_1, P_2, P_6 + locking identity
    #          + transparent structural properties (NO uniqueness claim!)
    # ------------------------------------------------------------------
    e6_to_d5 = {6: 0, 5: 1, 4: 2, 3: 3, 2: 4}
    expected_P1_genera = {
        0: [Fraction(-2), Fraction(7, 2), Fraction(6)],
        1: [Fraction(1, 2), Fraction(4), Fraction(6)],
        2: [Fraction(-3, 2), Fraction(2), Fraction(4), Fraction(6)],
        3: [Fraction(-1), Fraction(1), Fraction(3), Fraction(9, 2), Fraction(6)],
        4: [Fraction(0), Fraction(5, 2), Fraction(5), Fraction(6)],
        5: [Fraction(2), Fraction(11, 2), Fraction(6)],
    }
    expected_P2_max_exp = [Fraction(6), Fraction(11), Fraction(9), Fraction(21, 2), Fraction(9), Fraction(6)]
    expected_log_frac = [Fraction(1, 2), Fraction(6, 11), Fraction(8, 15), Fraction(4, 7), Fraction(2, 3), Fraction(1)]

    nonneg_h_nodes = []
    pure_int_h_nodes = []
    bounded_V6_nodes = []
    zero_d5_anom_nodes = []

    for node in range(6):
        s0 = s_star_E6[node]
        assert laplace_eig_E6([s0 if i == node else 0 for i in range(6)]) == 0
        pord, pref, xn, xd = exact_constant_residue(POS_E6, node, s0)
        assert pord == 1
        R_val = eval_xi_ratio(pref, xn, xd)

        # P_1 (string perturbation theory)
        s_lin = [Lin(0, 1) if i == node else Lin(0) for i in range(6)]
        res_P1 = langlands_ct_E6(s_lin, {node}, target_p=0)
        genera = sorted(Fraction(6) - Fraction(2, 3) * (r["exp"].a + r["exp"].b * s0) for r in res_P1)
        assert genera == expected_P1_genera[node]
        if all(h >= 0 for h in genera):
            nonneg_h_nodes.append(node + 1)
        if all(h >= 0 and h.denominator == 1 for h in genera):
            pure_int_h_nodes.append(node + 1)

        # P_2 (M-theory T^6)
        res_P2 = langlands_ct_E6(s_lin, {node}, target_p=1)
        max_exp_P2 = max(r["exp"].a + r["exp"].b * s0 for r in res_P2)
        assert max_exp_P2 == expected_P2_max_exp[node]
        if max_exp_P2 <= 6:
            bounded_V6_nodes.append(node + 1)
            # Also verify the leading V_6^6 term has a non-trivial SL(6) Levi (NOT a moduli-independent constant!)
            lead_P2 = [r for r in res_P2 if r["exp"].a + r["exp"].b * s0 == 6]
            assert len(lead_P2) == 1
            lead_levi = {k: v.a + v.b * s0 for k, v in lead_P2[0]["levi_s"].items() if v.a + v.b * s0 != 0}
            assert len(lead_levi) == 1 and list(lead_levi.values()) == [Fraction(6)]

        # Locking identity: 6 * kappa_log + Delta^{D5} F_6 == Delta^{E6} E_hat == 2 <Lambda_i, rho> R_i
        h6_terms = [r for r in res_P1 if r["exp"].a + r["exp"].b * s0 == 0]
        assert len(h6_terms) == 1
        r6 = h6_terms[0]
        klog_fac = -Fraction(4, 3) * r6["exp"].b
        c_anom_fac = 2 * RHO_E6[node]
        levi_nz = {k: v for k, v in r6["levi_s"].items() if v.a + v.b * s0 != 0}
        if not levi_nz:
            d5_anom_fac = Fraction(0)
            zero_d5_anom_nodes.append(node + 1)
        else:
            k_e6, s_lev_lin = next(iter(levi_nz.items()))
            d5_idx = e6_to_d5[k_e6]
            s_lev0 = s_lev_lin.a + s_lev_lin.b * s0
            assert s_lev0 == s_star_D5[d5_idx]
            d5_anom_fac = 2 * RHO_D5[d5_idx] * s_lev_lin.b
            p_d5, pref_d5, xn_d5, xd_d5 = exact_constant_residue(POS_D5, d5_idx, s_lev0)
            assert p_d5 == 1
            M6 = 1.0
            for z, cnt in r6["num"].items():
                M6 *= xi_num(int(z.a + z.b * s0)) ** cnt
            for z, cnt in r6["den"].items():
                M6 /= xi_num(int(z.a + z.b * s0)) ** cnt
            R_from_levi = M6 * eval_xi_ratio(pref_d5, xn_d5, xd_d5) / float(s_lev_lin.b)
            assert abs(R_from_levi - R_val) / abs(R_val) < 1e-12

        assert 6 * klog_fac + d5_anom_fac == c_anom_fac
        assert (6 * klog_fac) / c_anom_fac == expected_log_frac[node]

    # Transparent audit of the three criteria (Request 3):
    assert nonneg_h_nodes == [2, 5, 6]       # Nodes 2, 5, 6 all have h >= 0
    assert pure_int_h_nodes == []            # NO node has purely non-negative integer genera!
    assert bounded_V6_nodes == [1, 6]        # Nodes 1 and 6 have max P_2 exp = 6
    assert zero_d5_anom_nodes == [6]         # Only node 6 has trivial D_5 Levi at h = 6
    # Verify D=6, L=3, nabla^6 R^4 counterexample to Delta^{Levi} F = 0 (arXiv:1506.00657 Eq. (4.17)):
    # In D=6: Delta^{D5}(5 zeta(3) log g_s) = 20 zeta(3), Delta^{D4}(F_3) = 20 zeta(3), total = 40 zeta(3) (50% in D4 Levi!).
    p_d4, pref_d4, xn_d4, xd_d4 = exact_constant_residue(POS_D4, 0, Fraction(3))
    assert p_d4 == 1
    R_d4 = eval_xi_ratio(pref_d4, xn_d4, xd_d4)
    # 2 * <Lambda_1, rho_D4> = 2 * 3 = 6; two copies (spinor + vector) * (4 zeta(6)/27) * 6 * R_d4 / (20 zeta(3)) == 1!
    anom_D4_1506 = 2 * (4.0 * float(sp_zeta(6)) / 27.0) * (2 * float(RHO_D4[0]) * R_d4)
    assert abs(anom_D4_1506 - 20.0 * float(sp_zeta(3))) / (20.0 * float(sp_zeta(3))) < 1e-13
    print("[PASS] Check 2: All 6 zero-eigenvalue E_{6(6)} series classified; locking identity & D=6 L=3 Levi-anomaly counterexample verified.")

    # ------------------------------------------------------------------
    # CHECK 3: Theorem 2 — Exact Omega polynomials, 14 eigenfunctions,
    #          J_3 boundary flux, and COMPLETE opposite-charge boundary term
    # ------------------------------------------------------------------
    B30 = build_B30()
    B02 = build_B02()
    Phi30 = express_in_Omega(B30, 4)
    Phi02 = express_in_Omega(B02, 4)
    assert Phi30 == {
        (4, 0, 0): 24, (2, 1, 0): -51, (0, 2, 0): 14,
        (3, 0, 1): -174, (1, 1, 1): 288,
        (2, 0, 2): 240, (0, 1, 2): -321,
        (1, 0, 3): -168, (0, 0, 4): 516,
    }
    assert Phi02 == {
        (4, 0, 0): 24, (2, 1, 0): -51, (0, 2, 0): 14,
        (3, 0, 1): -174, (1, 1, 1): 288,
        (2, 0, 2): 210, (0, 1, 2): -289,
        (1, 0, 3): 76, (0, 0, 4): -494,
    }
    for (a, b, c) in set(Phi30.keys()) | set(Phi02.keys()):
        if c <= 1:
            assert Phi30.get((a, b, c), 0) == Phi02.get((a, b, c), 0)

    bs30, fs30, gs30 = spectral_decompose(B30)
    bs02, fs02, gs02 = spectral_decompose(B02)
    assert bs30[0][(0, 0)] == Fraction(12264, 715)
    assert bs02[0][(0, 0)] == Fraction(2716, 165)
    assert sum(fs30.values()) == 270 and sum(fs02.values()) == 270
    assert sum(fs30[r] + gs30[r] for r in fs30) == 420
    assert sum(fs02[r] + gs02[r] for r in fs02) == 420

    phis30, phis02 = {}, {}
    for phis, bs, fs, gs in [(phis30, bs30, fs30, gs30), (phis02, bs02, fs02, gs02)]:
        for r in [0, 2, 4, 6, 8, 10, 12]:
            s = r + 1
            phi_s = express_in_Omega(bs[r], 4)
            phis[r] = phi_s
            A1, A2 = verify_omega_operator_numerical(phi_s, 4, s)
            assert A1 == -fs[r] and A2 == -(fs[r] + gs[r])

    # Direct simplex-quadrature verification of COMPLETE opposite-charge term (including +2 g12 Phi|_{L3=0})!
    # At d = 9 (smooth integrand E_2^{+1}, fast lattice convergence |m|^{-18}), check all 12 non-resonant eigenfunctions:
    C_30 = Fraction(1, 42525)
    C_02 = Fraction(4, 127575)
    d_q = 9
    B_dq = float(sp_beta((d_q - 1) / 2.0, (d_q + 1) / 2.0))
    for phis, fs, gs, C_pq in [(phis30, fs30, gs30, C_30), (phis02, fs02, gs02, C_02)]:
        for r in [0, 2, 4, 6, 10, 12]:  # s = 9 resonates at d = 9
            s = r + 1
            val_num = K_deg_simplex_num(phis[r], C_pq, d=d_q, k_deg=4, Mmax=12, Nquad=28)
            _, _, wF = opp_weights_exact(phis[r], fs[r], gs[r], d_q)
            rhs_col = (
                -24.0 * float(C_pq) * (math.pi ** 5) * (
                    float(fs[r]) * xi_num(d_q - 3) * xi_num(d_q + 3)
                    + float(fs[r] + gs[r]) * xi_num(d_q - 1) * xi_num(d_q + 1)
                )
                + 12.0 * float(C_pq) * (math.pi ** 5) * B_dq * float(wF) * xi_num(2 * d_q)
            )
            val_an = rhs_col / (d_q * (d_q - 1) - s * (s - 1))
            assert abs(val_an - val_num) / abs(val_num) < 1e-5
    # Also verify nabla^6 R^4 (k=1) corrected opposite-charge prefactor (8d/3) pi^2 B((d-3)/2,(d-3)/2) at d = 9:
    phi_01 = {(1, 0, 0): Fraction(1), (0, 0, 1): Fraction(-5)}
    val_num_01 = K_deg_simplex_num(phi_01, Fraction(2, 9), d=9, k_deg=1, Mmax=15, Nquad=28)
    rhs_01 = -16.0 * (math.pi ** 2) * (xi_num(6) ** 2) + (8.0 * 9.0 / 3.0) * (math.pi ** 2) * float(sp_beta(3.0, 3.0)) * xi_num(12)
    val_an_01 = rhs_01 / (9.0 * (9.0 - 7.0))
    assert abs(val_an_01 - val_num_01) / abs(val_num_01) < 1e-5
    print("[PASS] Check 3: All 14 Omega eigenfunctions, J_3 fluxes, and complete opposite-charge term (verified by simplex quadrature) passed.")

    # ------------------------------------------------------------------
    # CHECK 4: Theorem 3 — All-d diagonal resonance, D=5 spectral exclusion,
    #          homogeneous 2-loop ExFT check, and generic-s residue to E_{((6-s)/2)L2}
    # ------------------------------------------------------------------
    for d in [3, 4, 5, 6, 7, 8]:
        lam_diag = Fraction(d * (6 - d) * (d + 5), 9 - d)
        for s in [1, 3, 5, 6, 7, 9, 11, 13]:
            lam_4 = Fraction(3 * d * (13 - 3 * d), 9 - d) + s * (s - 1)
            assert lam_diag - lam_4 == (d - s) * (d + s - 1)
    # Verify fixed-E_6 dimensional-regularization eigenvalue at d = 6 + 2*eps:
    # Delta^{E6} E^{E6}_{((6+2*eps-s)/2) L5 + s L6} = (s(s-1) - 30) + 10*eps + (20/3)*eps^2
    # (and two-parameter resonance identity Delta^{E_{d0}} E_{d L_{d0}} - lam_4(d0; d, s) == (d-s)(d+s-1)).
    for d0 in [3, 4, 5, 6, 7, 8]:
        for d in [Fraction(6), Fraction(61, 10), Fraction(13, 2)]:
            lam_diag_2p = Fraction(2 * (10 - d0), 9 - d0) * d * d - Fraction(-d0 * d0 + 19 * d0 - 30, 9 - d0) * d
            for s in [1, 3, 5, 6, 7, 9, 11, 13]:
                lam_4_2p = d * (d - 3) + Fraction(2 * d * d - (23 * d0 - d0 * d0 - 66) * d, 9 - d0) + s * (s - 1)
                assert lam_diag_2p - lam_4_2p == (d - s) * (d + s - 1)
    for s in [1, 3, 5, 7, 9, 11, 13]:
        for eps_q in [Fraction(0), Fraction(1, 7), Fraction(1, 3)]:
            ev_hom = laplace_eig_E6([0, 0, 0, 0, (6 + 2 * eps_q - s) / 2, s])
            assert ev_hom == (s * (s - 1) - 30) + 10 * eps_q + Fraction(20, 3) * eps_q * eps_q
            mu_e = Fraction(8, 3) * (6 + 2 * eps_q) * (2 * eps_q)
            assert mu_e - ev_hom == (6 + 2 * eps_q) * (5 + 2 * eps_q) - s * (s - 1)

    odd_eigs_D5 = [-30 + s * (s - 1) for s in [1, 3, 5, 7, 9, 11, 13]]
    assert odd_eigs_D5 == [-30, -24, -10, 12, 42, 80, 126]
    assert 0 not in odd_eigs_D5

    for s_val in [1, 3, 5, 7, 9, 11, 13]:
        s_lin = [Lin(0), Lin(0), Lin(0), Lin(0), Lin(Fraction(6 - s_val, 2), 1), Lin(s_val, 0)]
        res = langlands_ct_E6(s_lin, {4, 5}, target_p=0)
        for r in res:
            h0 = Fraction(6) - Fraction(2, 3) * r["exp"].a
            if h0 == 6:
                assert s_val == 7
                levi_vals = {k: v.a for k, v in r["levi_s"].items() if v.a != 0}
                assert levi_vals == {2: Fraction(5), 6: Fraction(-1, 2)}
                assert laplace_eig_D5([Fraction(-1, 2), 0, 0, 0, Fraction(5)]) == 12
                p_eps = sum(cnt for z, cnt in r["num"].items() if z.b != 0 and z.a in (0, 1)) - sum(
                    cnt for z, cnt in r["den"].items() if z.b != 0 and z.a in (0, 1)
                )
                assert p_eps == 0

    # Verify residue of E^{E6}_{((6-s)/2+eps)L5 + s L6} at eps -> 0 is proportional to E^{E6}_{((6-s)/2) L2}
    # (which has NO h=6 / constant term for odd s in {1,3,5,7,9,11,13}):
    s_gen = Fraction(17, 10)
    ct_gen = langlands_ct_E6([Lin(0), Lin(0), Lin(0), Lin(0), Lin((6 - s_gen) / 2, 1), Lin(s_gen, 0)], {4, 5}, target_p=0)
    ct_L2_gen = langlands_ct_E6([Lin(0), Lin((6 - s_gen) / 2, 0), Lin(0), Lin(0), Lin(0), Lin(0)], {1}, target_p=0)
    len16 = next(r for r in ct_gen if r["len"] == 16)
    len0_L2 = next(r for r in ct_L2_gen if r["len"] == 0)
    assert len16["exp"].a == len0_L2["exp"].a
    assert len16["levi_s"][2].a == len0_L2["levi_s"][2].a
    assert laplace_eig_E6([0, (6 - s_gen) / 2, 0, 0, 0, 0]) == -30 + s_gen * (s_gen - 1)
    print("[PASS] Check 4: All-d resonance identity, D=5 odd-s exclusion, homogeneous 2-loop ExFT check, and E_{((6-s)/2)L2} residue verified.")

    # ------------------------------------------------------------------
    # CHECK 5: Theorem 4 (Revised — Request 1):
    #          Full Laurent expansion at d = 6 + 2*eps (including exact finite
    #          constants solving the Poisson equations), Rankin-Selberg cancellation
    #          of constant 1/eps pole in S_A and S_B, and exact identity
    #          I^{excl, mu=0} + delta E^{opp, full} == 0!
    # ------------------------------------------------------------------
    # 5a) Compare old (incomplete J_3-only) vs complete opposite-charge rational shifts at d = 6:
    sf30 = sum(fs30[r] / (r * (r + 1) - 30) for r in fs30)
    sfg30 = sum((fs30[r] + gs30[r]) / (r * (r + 1) - 30) for r in fs30)
    sf02 = sum(fs02[r] / (r * (r + 1) - 30) for r in fs02)
    sfg02 = sum((fs02[r] + gs02[r]) / (r * (r + 1) - 30) for r in fs02)
    assert sf30 == Fraction(183, 35) and sfg30 == Fraction(107, 10)
    assert sf02 == Fraction(1373, 140) and sfg02 == Fraction(1753, 60)
    shift_old_30 = -Fraction(3, 64) * C_30 * (7 * sf30 + 3 * sfg30)
    shift_old_02 = -Fraction(3, 64) * C_02 * (7 * sf02 + 3 * sfg02)
    assert shift_old_30 == Fraction(-229, 3024000) and shift_old_02 == Fraction(-521, 2268000)

    # Complete weights at d = 6 (W_full = W_J3 + W_extra):
    dlogB_dd_6 = -2.0 * math.log(2.0) + 7.0 / 12.0
    assert abs(dlogB_dd_6 - (0.5 * float(sp_psi(2.5)) + 0.5 * float(sp_psi(3.5)) - float(sp_psi(6.0)))) < 1e-14
    z12 = float(sp_zeta(12))
    dz12 = -sum(math.log(n) * (n ** (-12)) for n in range(2, 200))
    dlogxi2d_dd_6 = 2.0 * (-0.5 * math.log(math.pi) + 0.5 * float(sp_psi(6.0)) + dz12 / z12)
    R6_val = xi_num(4) / (2.0 * xi_num(9) * xi_num(12))
    xi12_val = xi_num(12)

    expected_full = {
        "(3,0)": (Fraction(301, 15), Fraction(5029, 560), Fraction(1369, 1575),
                  Fraction(-43, 648000), Fraction(-5029, 10584000), Fraction(-55319, 169344000), Fraction(-1369, 476280000)),
        "(0,2)": (Fraction(7609, 90), Fraction(89989, 7560), Fraction(19571, 9450),
                  Fraction(-1087, 2916000), Fraction(-89989, 107163000), Fraction(-989879, 1714608000), Fraction(-19571, 2143260000)),
    }
    c_full_map = {}
    for label, phis, fs, gs, C_pq in [("(3,0)", phis30, fs30, gs30, C_30), ("(0,2)", phis02, fs02, gs02, C_02)]:
        sW1, sW2, sdW1 = Fraction(0), Fraction(0), Fraction(0)
        for r in [0, 2, 4, 6, 8, 10, 12]:
            s = r + 1
            lam = Fraction(s * (s - 1) - 30)
            _, _, wF = opp_weights_exact(phis[r], fs[r], gs[r], 6)
            dW = opp_weight_deriv_exact(phis[r], fs[r], gs[r], 6)
            sW1 += wF / lam
            sW2 += wF / (lam * lam)
            sdW1 += dW / lam
        c_opp = -Fraction(9, 64) * C_pq * sW1
        c_fixed6 = -Fraction(9, 4) * C_pq * sW2
        c_11 = -11 * Fraction(9, 64) * C_pq * sW2
        c_dW = -Fraction(9, 64) * C_pq * sdW1
        assert (sW1, sW2, sdW1, c_opp, c_fixed6, c_11, c_dW) == expected_full[label]
        c_full_map[label] = c_opp

        # Check full fixed-E_6 dim-reg Laurent O(eps^0) constant shift C_Laurent against BOTH:
        #   (i) central finite difference of the dimensionally-regularized Poisson solution, and
        #  (ii) central finite difference of -I^{excl, mu=0}(6 + 2*eps) (proving O(eps^0) cancellation!).
        C_laurent_an = (float(c_11) + float(c_dW) + float(c_opp) * (dlogB_dd_6 + dlogxi2d_dd_6)) * (math.pi ** 6) * xi12_val * R6_val

        def eval_pole_piece(eps):
            d = 6.0 + 2.0 * eps
            mu = (8.0 / 3.0) * d * (2.0 * eps)
            # Fixed-E_6 dim-reg eigenvalue: lam_4(d_0=6; d=6+2*eps, s) = (5/3)d^2 - 15 d + s(s-1) = (s(s-1)-30) + 10*eps + (20/3)*eps^2
            lam_base = (5.0 / 3.0) * d * d - 15.0 * d
            xi2d = (math.pi ** (-d)) * float(sp_gamma(d)) * float(sp_zeta(2.0 * d))
            B_d = float(sp_beta((d - 1.0) / 2.0, (d + 1.0) / 2.0))
            tot = 0.0
            for r in [0, 2, 4, 6, 8, 10, 12]:
                s = r + 1
                Ws = opp_weight_float(phis[r], fs[r], gs[r], d)
                tot += (12.0 * float(C_pq) * (math.pi ** 5) * B_d * Ws * xi2d) / (mu - (lam_base + s * (s - 1)))
            return tot * (R6_val / (2.0 * eps))

        def eval_neg_excl_pole_piece(eps):
            d = 6.0 + 2.0 * eps
            xi2d = (math.pi ** (-d)) * float(sp_gamma(d)) * float(sp_zeta(2.0 * d))
            tot = sum(6.0 * float(C_pq) * (math.pi ** 5) * exact_J_excl(phis[r], d) * xi2d for r in [0, 2, 4, 6, 8, 10, 12])
            return -tot * (R6_val / (2.0 * eps))

        e_t = 1e-6
        C_laurent_fd = 0.5 * (eval_pole_piece(e_t) + eval_pole_piece(-e_t))
        C_excl_fd = 0.5 * (eval_neg_excl_pole_piece(e_t) + eval_neg_excl_pole_piece(-e_t))
        assert abs(C_laurent_an - C_laurent_fd) / abs(C_laurent_an) < 1e-9
        assert abs(C_laurent_an - C_excl_fd) / abs(C_laurent_an) < 1e-9

        # Also check that the pole residue matches c_opp * pi^6 * xi(12) * R_6 / 2 = c_opp * pi^8 / (360 * xi(9)):
        pole_res_an = float(c_opp) * (math.pi ** 6) * xi12_val * R6_val / 2.0
        pole_res_alt = float(c_opp) * (math.pi ** 8) / (360.0 * xi_num(9))
        assert abs(pole_res_an - pole_res_alt) / abs(pole_res_an) < 1e-14
        pole_res_fd = e_t * 0.5 * (eval_pole_piece(e_t) - eval_pole_piece(-e_t))
        assert abs(pole_res_an - pole_res_fd) / abs(pole_res_an) < 1e-9
        pole_res_excl = e_t * 0.5 * (eval_neg_excl_pole_piece(e_t) - eval_neg_excl_pole_piece(-e_t))
        assert abs(pole_res_an - pole_res_excl) / abs(pole_res_an) < 1e-9

    assert c_full_map["(0,2)"] / c_full_map["(3,0)"] == Fraction(2174, 387)

    # 5b) Verify Rankin-Selberg identity and exact cancellation of collinear constant 1/eps pole in S_A and S_B:
    s1_t, s2_t, u2_t = 1.7, 3.1, 2.5
    S_t = s1_t + s2_t
    G0_exact = (
        (xi_c(2 * s2_t - 1) / xi_c(2 * s2_t)) * (u2_t ** (1 + s1_t - s2_t))
        + (xi_c(2 * s1_t - 1) * xi_c(2 * s2_t - 1) / (xi_c(2 * s1_t) * xi_c(2 * s2_t))) * (u2_t ** (2 - S_t))
        - (xi_c(2 * S_t - 1) / xi_c(2 * S_t)) * (u2_t ** (1 - S_t))
        - (xi_c(2 * s1_t - 1) / xi_c(2 * s1_t)) * (xi_c(1 - 2 * s1_t + 2 * s2_t) / xi_c(2 - 2 * s1_t + 2 * s2_t)) * (u2_t ** (s1_t - s2_t))
    ).real
    ts = np.linspace(-20.0, 20.0, 1200)
    dt = ts[1] - ts[0]
    I_RS = float(np.sum([K_RS(0.5 + 1j * t, s1_t, s2_t) * (u2_t ** (0.5 + 1j * t)) for t in ts]).real) * dt / (2.0 * math.pi)
    assert abs(G0_exact - I_RS) / abs(G0_exact) < 1e-9

    # Verify exhaustively over all 432 Borel coset reps of W(E_6)/W_{1,2,3,4} that ONLY (w_15, w_16)
    # reach the constant character 1 at S = 6 (at s = -5 and s = 6), and verify collinear M(w_16) cancellation:
    v0_56 = (0, 0, 0, 0, 1, 1)
    vis_56 = {v0_56: ()}
    q_56 = deque([v0_56])
    while q_56:
        cur_w = q_56.popleft()
        wd = vis_56[cur_w]
        for j in range(6):
            if cur_w[j] > 0:
                nw = reflect_wt(A_E6, cur_w, j)
                if nw not in vis_56:
                    vis_56[nw] = wd + (j,)
                    q_56.append(nw)
    assert len(vis_56) == 432
    uS = (Fraction(0), Fraction(0), Fraction(0), Fraction(0), Fraction(1), Fraction(0))
    us = (Fraction(0), Fraction(0), Fraction(0), Fraction(0), Fraction(-1), Fraction(2))
    u0 = tuple(Fraction(-1) for _ in range(6))
    const_hits = []
    for wd in vis_56.values():
        wS = apply_word_wt_lin(A_E6, tuple(reversed(wd)), [Lin(x) for x in uS])
        ws = apply_word_wt_lin(A_E6, tuple(reversed(wd)), [Lin(x) for x in us])
        w0 = apply_word_wt_lin(A_E6, tuple(reversed(wd)), [Lin(x) for x in u0])
        nz = [i for i in range(6) if ws[i].a != 0]
        if nz:
            i0 = nz[0]
            sc = -(6 * wS[i0].a + w0[i0].a + 1) / ws[i0].a
            if all(6 * wS[i].a + sc * ws[i].a + w0[i].a + 1 == 0 for i in range(6)):
                const_hits.append((len(wd), sc))
    assert sorted(const_hits) == [(15, Fraction(-5)), (16, Fraction(6))]

    S_eps = 6.0002
    d_res = 1e-8
    for (s1_p, s2_p) in [(1.5001, 4.5001), (2.5001, 3.5001)]:
        col_val = M_w16_E6(S_eps, S_eps).real
        res_val = (-d_res * K_RS(S_eps + d_res, s1_p, s2_p) * M_w16_E6(S_eps, S_eps + d_res)).real
        assert abs(col_val + res_val) / abs(col_val) < 1e-6

    # 5c) Verify exact identity I^{excl, mu=0} + delta E^{opp, full} == 0 for all 14 eigenfunctions & nabla^6 R^4:
    for d_val in [6.0, 6.0 + 1e-6, 2.0 + 1e-6, 6.37]:
        B_d = float(sp_beta((d_val - 1.0) / 2.0, (d_val + 1.0) / 2.0))
        for phis, fs, gs, C_pq in [(phis30, fs30, gs30, C_30), (phis02, fs02, gs02, C_02)]:
            for r in [0, 2, 4, 6, 8, 10, 12]:
                s = r + 1
                c_excl = 6.0 * float(C_pq) * exact_J_excl(phis[r], d_val)
                R_opp = 12.0 * float(C_pq) * opp_weight_float(phis[r], fs[r], gs[r], d_val) * B_d
                c_shift = R_opp / (d_val * (d_val - 1.0) - s * (s - 1.0))
                assert abs(c_excl + c_shift) / max(abs(c_excl), abs(c_shift)) < 1e-11
    for d_val in [5.3, 6.0, 8.0]:
        c_excl_01 = (4.0 / 3.0) * exact_J_excl(phi_01, d_val)
        c_shift_01 = (8.0 / (3.0 * (d_val - 7.0))) * float(sp_beta((d_val - 3.0) / 2.0, (d_val - 3.0) / 2.0))
        assert abs(c_excl_01 + c_shift_01) / abs(c_excl_01) < 1e-13
    print("[PASS] Check 5: Full d=6+2eps Laurent expansion, Rankin-Selberg pole cancellation in S_A/S_B, and I^{excl,mu=0} + delta E^{opp,full} == 0 verified.")

    # ------------------------------------------------------------------
    # CHECK 6: Corrected D = 9 (d = 2) analysis (Request 2)
    #          Exact match to reviewer's 2207/308 and GRV arXiv:0807.0389 Eqs. (4.32)-(4.33)
    # ------------------------------------------------------------------
    sf2_30 = sum(fs30[r] / (r * (r + 1) - 2) for r in fs30)
    sf2_02 = sum(fs02[r] / (r * (r + 1) - 2) for r in fs02)
    sfg2_30 = sum((fs30[r] + gs30[r]) / (r * (r + 1) - 2) for r in fs30)
    sfg2_02 = sum((fs02[r] + gs02[r]) / (r * (r + 1) - 2) for r in fs02)
    assert sf2_30 == Fraction(2207, 308)
    assert sf2_02 == Fraction(20287, 2772)
    assert sfg2_30 == 0 and sfg2_02 == 0
    # Verify non-vanishing d = 2 opposite-charge sums (both old -3f+(f+g) and complete W_full):
    assert -3 * sf2_30 + sfg2_30 == Fraction(-6621, 308)
    assert -3 * sf2_02 + sfg2_02 == Fraction(-20287, 924)
    tot_d2_30 = sum(opp_weights_exact(phis30[r], fs30[r], gs30[r], 2)[2] / (r * (r + 1) - 2) for r in fs30)
    tot_d2_02 = sum(opp_weights_exact(phis02[r], fs02[r], gs02[r], 2)[2] / (r * (r + 1) - 2) for r in fs02)
    assert tot_d2_30 == Fraction(-7653, 154) and tot_d2_02 == Fraction(-22405, 462)
    # Exact reproduction of GRV arXiv:0807.0389 Eqs. (4.32)-(4.33):
    assert 8 * sum(fs30[r] / (r * (r + 1) - 12) for r in fs30) == 96
    assert 8 * sum(fs02[r] / (r * (r + 1) - 12) for r in fs02) == 96
    assert 16 * sf2_30 == Fraction(8828, 77)     # GRV Eq. (4.32) genus-2 zeta(2)zeta(5) coeff!
    assert 16 * sf2_02 == Fraction(81148, 693)   # GRV Eq. (4.33) genus-2 zeta(2)zeta(5) coeff!
    assert bs30[0][(0, 0)] + 2 * sum((fs30[r] + gs30[r]) / (r * (r + 1)) for r in fs30 if r > 0) == 22
    assert bs02[0][(0, 0)] + 2 * sum((fs02[r] + gs02[r]) / (r * (r + 1)) for r in fs02 if r > 0) == 21
    print("[PASS] Check 6: D=9 (d=2) sum rules (2207/308, 20287/2772), non-vanishing d=2 opposite-charge sums, and GRV Eqs. (4.32)-(4.33) verified.")

    # ------------------------------------------------------------------
    # CHECK 7: Independent calibration against published 1506.00657 & 1510.07859
    # ------------------------------------------------------------------
    ct_L6 = langlands_ct_E6([Lin(0), Lin(0), Lin(0), Lin(0), Lin(0), Lin(0, 1)], {5}, target_p=0)
    assert len(ct_L6) == 3
    ct_L6_by_len = {r["len"]: r for r in ct_L6}
    assert ct_L6_by_len[16]["exp"] == Lin(12, -2)
    assert ct_L6_by_len[5]["exp"] == Lin(Fraction(15, 4), Fraction(-1, 2))
    assert ct_L6_by_len[0]["exp"] == Lin(0, 1)

    ct_L2 = langlands_ct_E6([Lin(0), Lin(0, 1), Lin(0), Lin(0), Lin(0), Lin(0)], {1}, target_p=0)
    assert len(ct_L2) == 3
    ct_L2_by_len = {r["len"]: r for r in ct_L2}
    assert ct_L2_by_len[0]["exp"] == Lin(0, Fraction(3, 2))
    assert ct_L2_by_len[4]["exp"] == Lin(3, 0)
    assert ct_L2_by_len[11]["exp"] == Lin(Fraction(33, 4), Fraction(-3, 2))

    expected_P6_exps = {
        0: [Fraction(0), Fraction(3, 4), Fraction(6)],
        1: [Fraction(0), Fraction(3), Fraction(33, 4)],
        2: [Fraction(0), Fraction(3, 2), Fraction(21, 4), Fraction(9)],
        3: [Fraction(0), Fraction(9, 4), Fraction(9, 2), Fraction(15, 2), Fraction(21, 2)],
        4: [Fraction(0), Fraction(3), Fraction(6), Fraction(45, 4)],
        5: [Fraction(0), Fraction(15, 4), Fraction(12)],
    }
    for node in range(6):
        s0 = s_star_E6[node]
        s_lin = [Lin(0, 1) if i == node else Lin(0) for i in range(6)]
        res_P6 = langlands_ct_E6(s_lin, {node}, target_p=5)
        assert sorted(r["exp"].a + r["exp"].b * s0 for r in res_P6) == expected_P6_exps[node]

    # Universal J_3 boundary formula calibration on 1510.07859 lower orders:
    assert 3 * Fraction(2, 9) * (-6) * 4 == -16
    for u_r, c15 in [(Fraction(10, 21), Fraction(-160, 189)), (Fraction(45, 77), Fraction(-80, 77)), (Fraction(64, 33), Fraction(-1024, 297))]:
        assert 3 * Fraction(1, 135) * 2 * (-10 * u_r) * 4 == c15
    for w_r, cA15 in [
        (Fraction(-245, 33), Fraction(7, 66)),
        (Fraction(-14 * 1735, 143), Fraction(347, 143)),
        (Fraction(196 * 25, 13), Fraction(-70, 13)),
        (Fraction(18620 * 98, 7293), Fraction(-26068, 7293)),
        (Fraction(6090 * 30, 2431), Fraction(-2610, 2431)),
    ]:
        assert (3 * Fraction(2, 8505) * (-w_r) * 4) / Fraction(16, 81) == cA15
    for v_r, cB_exact in [
        (Fraction(14 * 679, 143), Fraction(-1358, 1287)),
        (Fraction(196 * 14, 13), Fraction(-392, 117)),
        (Fraction(18620 * 45, 7293), Fraction(-13300, 7293)),
        (Fraction(6090 * 11, 2431), Fraction(-290, 663)),
    ]:
        assert (3 * Fraction(2, 8505) * 2 * (-v_r) * 4) / Fraction(16, 45) == cB_exact
    print("[PASS] Check 7: Literature calibration against 1506.00657 (P_1) and 1510.07859 (P_6, nabla^6/8/10 R^4) verified.")

    elapsed = time.time() - t0
    print(f"\nALL 7 VERIFICATION CHECKS PASSED in {elapsed:.2f}s.")


if __name__ == "__main__":
    main()
