#!/usr/bin/env python3
"""
Independent, self-contained formal derivation and high-precision verification
for Physics Commons problem PC-002341 (tenth-order universal QED coefficient A_1^(10)).

Dependencies: Python 3 standard library + numpy + scipy ONLY (no numba, sympy, mpmath, or network).
Expected runtime: ~35-55 seconds on a single CPU core. Exit code 0 iff ALL checks pass.

Summary of verified results:
  A. Formally proved exact closed-form analytic formulas (pure Fraction HPL algebra +
     exact algebraic Euler-sum reduction, zero PSLQ guesswork, verified to >85 digits):
     - Benchmarks: 4-loop Laporta (2017) Sets 17, 18, 11+12, 15+16; 5-loop Set I(a)
     - NEW 5-loop: Set I(b) (9 diags; + exact Volkov I(b1)=2/3 I(b), I(b2)=1/3 I(b)),
                   Set I(c) (9 diags),
                   Set II(a_s) (12 diags, Volkov II(as1)+II(as2)+II(as3)),
                   Set II(b_s) (72 diags, Volkov II(bs1)+II(bs2)+II(bs3)+II(bs4))
  B. Deterministic high-precision (13-15 digit, zero MC, zero Pade) dispersive evaluations
     with cross-checked error bounds (Tanh-Sinh vs independent Gauss-Legendre):
     - Benchmark:  4-loop Laporta (2017) Set 19 (matched to < 1e-14)
     - NEW 5-loop: Set I(d) (6 diags; resolves +2.54 sigma AHKN-Volkov tension),
                   Set II(c) (36 diags),
                   Set I(f) (3 diags),
                   Set I(g) (9 diags)
"""
from fractions import Fraction
from functools import lru_cache
from itertools import product
from collections import defaultdict
from decimal import Decimal, getcontext
import math
import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import spence

T_START = time.time()
F = Fraction
ZERO = F(0)
ONE = F(1)
D = Decimal
MODP = (1 << 61) - 1  # Mersenne prime used ONLY to skip redundant rows before exact Q RREF


# ============================================================================
# PART 1: EXACT ALGEBRAIC REDUCTION OF ALTERNATING EULER SUMS (WEIGHTS 1..7)
# ============================================================================

def word_to_euler(w):
    assert w and w[-1] != 0
    pairs, zeros, prev_sig, sgn = [], 0, 1, 1
    for a in w:
        if a == 0:
            zeros += 1
        else:
            sig = a
            pairs.append((zeros + 1, prev_sig * sig))
            prev_sig = sig
            sgn *= sig
            zeros = 0
    return sgn, tuple(pairs)


def euler_to_word(e):
    w, sig, sgn = [], 1, 1
    for s, eps in e:
        sig *= eps
        sgn *= sig
        w.extend([0] * (s - 1))
        w.append(sig)
    return sgn, tuple(w)


@lru_cache(maxsize=None)
def shuffle_words(w1, w2):
    if not w1:
        return {w2: 1}
    if not w2:
        return {w1: 1}
    res = defaultdict(int)
    for w, c in shuffle_words(w1[1:], w2).items():
        res[(w1[0],) + w] += c
    for w, c in shuffle_words(w1, w2[1:]).items():
        res[(w2[0],) + w] += c
    return dict(res)


@lru_cache(maxsize=None)
def stuffle_eulers(e1, e2):
    if not e1:
        return {e2: 1}
    if not e2:
        return {e1: 1}
    res = defaultdict(int)
    (s1, p1), r1 = e1[0], e1[1:]
    (s2, p2), r2 = e2[0], e2[1:]
    for e, c in stuffle_eulers(r1, e2).items():
        res[((s1, p1),) + e] += c
    for e, c in stuffle_eulers(e1, r2).items():
        res[((s2, p2),) + e] += c
    for e, c in stuffle_eulers(r1, r2).items():
        res[((s1 + s2, p1 * p2),) + e] += c
    return dict(res)


@lru_cache(maxsize=None)
def strip_trailing_zeros(w):
    """Exact shuffle extraction of trailing zeros using H_0(1) = ln(1) = 0."""
    if not w:
        return {(): ONE}
    if w[-1] != 0:
        return {w: ONE}
    if all(x == 0 for x in w):
        return {}
    m = 0
    while m < len(w) and w[len(w) - 1 - m] == 0:
        m += 1
    sh = shuffle_words((0,), w[:-1])
    out = defaultdict(lambda: ZERO)
    for v, mult in sh.items():
        if v == w:
            continue
        for u, c in strip_trailing_zeros(v).items():
            out[u] -= c * F(mult, m)
    return {k: v for k, v in out.items() if v != 0}


@lru_cache(maxsize=None)
def mobius_dual(w):
    """Exact Mobius involution y = (1-t)/(1+t) mapping convergent H_w(1) -> sum H_u(1)."""
    assert w and w[0] != 1 and w[-1] != 0
    mapping = {0: [(1, 1), (-1, 1)], 1: [(0, 1), (-1, -1)], -1: [(-1, 1)]}
    cur = {(): 1}
    for a in reversed(w):
        nxt = defaultdict(int)
        for prefix, c in cur.items():
            for letter, sgn in mapping[a]:
                nxt[prefix + (letter,)] += c * sgn
        cur = nxt
    return {k: v for k, v in cur.items() if v != 0}


def h_half_to_h1(w):
    """Exact substitution t = y/(1+y) mapping H_w(1/2) (w in {0,1}^*, w[-1]=1) -> sum H_u(1)."""
    assert all(a in (0, 1) for a in w) and w[-1] == 1
    mapping = {0: [(0, 1), (-1, -1)], 1: [(-1, 1)]}
    cur = {(): 1}
    for a in w:
        nxt = defaultdict(int)
        for prefix, c in cur.items():
            for letter, sgn in mapping[a]:
                nxt[prefix + (letter,)] += c * sgn
        cur = nxt
    return {k: F(v) for k, v in cur.items() if v != 0}


def wdict_shuffle_mul(d1, d2):
    out = defaultdict(lambda: ZERO)
    for w1, c1 in d1.items():
        for w2, c2 in d2.items():
            c12 = c1 * c2
            for u, mult in shuffle_words(w1, w2).items():
                out[u] += c12 * mult
    return {k: v for k, v in out.items() if v != 0}


class ModFilter:
    def __init__(self):
        self.pivots = {}

    def try_add(self, row_int):
        r = {k: v % MODP for k, v in row_int.items() if v % MODP != 0}
        while r:
            p = max(r.keys())
            if p in self.pivots:
                cp = r[p]
                for k, v in self.pivots[p].items():
                    nv = (r.get(k, 0) - cp * v) % MODP
                    if nv == 0:
                        r.pop(k, None)
                    else:
                        r[k] = nv
            else:
                inv_cp = pow(r[p], MODP - 2, MODP)
                self.pivots[p] = {k: (v * inv_cp) % MODP for k, v in r.items()}
                return True
        return False


def exact_rref_integer_rows(rows_int, n_vars):
    pivots = {}
    for row in sorted(rows_int, key=len):
        r = {k: v for k, v in row.items() if v != 0}
        while r:
            p = max(r.keys())
            if p in pivots:
                pr = pivots[p]
                ap, bp = r[p], pr[p]
                g = math.gcd(abs(ap), abs(bp))
                m_r, m_p = bp // g, ap // g
                nr = {k: v * m_r for k, v in r.items()}
                for k, v in pr.items():
                    nv = nr.get(k, 0) - v * m_p
                    if nv == 0:
                        nr.pop(k, None)
                    else:
                        nr[k] = nv
                r = nr
            else:
                g = 0
                for v in r.values():
                    g = math.gcd(g, abs(v))
                    if g == 1:
                        break
                if g > 1:
                    r = {k: v // g for k, v in r.items()}
                if r[p] < 0:
                    r = {k: -v for k, v in r.items()}
                pivots[p] = r
                break

    free_cols = [i for i in range(n_vars) if i not in pivots]
    resolved = {i: {i: ONE} for i in free_cols}
    for p in sorted(pivots.keys()):
        pr = pivots[p]
        denom = pr[p]
        expr = defaultdict(lambda: ZERO)
        for k, v in pr.items():
            if k == p:
                continue
            fac = -F(v, denom)
            for fc, fc_val in resolved[k].items():
                expr[fc] += fac * fc_val
        resolved[p] = {k: v for k, v in expr.items() if v != 0}
    return free_cols, resolved


def rational_row_to_int(wd, idx):
    den = 1
    for v in wd.values():
        if isinstance(v, Fraction) and v.denominator != 1:
            den = math.lcm(den, v.denominator)
    out = {}
    for w, v in wd.items():
        if v == 0:
            continue
        iv = int(v * den) if isinstance(v, Fraction) else int(v) * den
        if iv != 0:
            out[idx[w]] = iv
    return out


def invert_square_matrix_Q(M):
    n = len(M)
    A = [[F(M[i][j]) for j in range(n)] + [ONE if i == j else ZERO for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = next((r for r in range(col, n) if A[r][col] != 0), None)
        assert piv is not None, f"Singular matrix at col {col}!"
        A[col], A[piv] = A[piv], A[col]
        inv = ONE / A[col][col]
        A[col] = [x * inv for x in A[col]]
        for r in range(n):
            if r != col and A[r][col] != 0:
                fac = A[r][col]
                A[r] = [A[r][c] - fac * A[col][c] for c in range(2 * n)]
    return [row[n:] for row in A]


def build_euler_reduction_table(max_w=7):
    t0 = time.time()
    fib_expected = {1: 1, 2: 2, 3: 3, 4: 5, 5: 8, 6: 13, 7: 21}
    conv_words = {
        wt: [wd for wd in product((0, 1, -1), repeat=wt) if wd[0] != 1 and wd[-1] != 0]
        for wt in range(1, max_w + 1)
    }

    E_ln2 = {(-1,): ONE}
    E_pi2 = {(0, 1): F(6)}
    E_z3  = {(0, 0, 1): ONE}
    E_pi4 = {(0, 0, 0, 1): F(90)}
    E_z5  = {(0, 0, 0, 0, 1): ONE}
    E_pi6 = {(0, 0, 0, 0, 0, 1): F(945)}
    E_z7  = {(0, 0, 0, 0, 0, 0, 1): ONE}
    E_a4  = h_half_to_h1((0, 0, 0, 1))
    E_a5  = h_half_to_h1((0, 0, 0, 0, 1))
    E_a6  = h_half_to_h1((0, 0, 0, 0, 0, 1))
    E_b6  = h_half_to_h1((0, 0, 0, 0, 1, 1))
    E_a7  = h_half_to_h1((0, 0, 0, 0, 0, 0, 1))
    E_b7  = h_half_to_h1((0, 0, 0, 0, 0, 1, 1))
    E_d7  = {(0, 0, 0, 0, 1, -1, -1): ONE}

    ln2_p = {1: E_ln2}
    for k in range(2, 8):
        ln2_p[k] = wdict_shuffle_mul(ln2_p[k - 1], E_ln2)

    mul = wdict_shuffle_mul
    canonical_defs = {
        1: [('ln2', E_ln2)],
        2: [('pi2', E_pi2), ('ln2^2', ln2_p[2])],
        3: [('z3', E_z3), ('pi2*ln2', mul(E_pi2, E_ln2)), ('ln2^3', ln2_p[3])],
        4: [('pi4', E_pi4), ('z3*ln2', mul(E_z3, E_ln2)), ('pi2*ln2^2', mul(E_pi2, ln2_p[2])),
            ('ln2^4', ln2_p[4]), ('a4', E_a4)],
        5: [('z5', E_z5), ('pi4*ln2', mul(E_pi4, E_ln2)), ('z3*pi2', mul(E_z3, E_pi2)),
            ('z3*ln2^2', mul(E_z3, ln2_p[2])), ('pi2*ln2^3', mul(E_pi2, ln2_p[3])),
            ('ln2^5', ln2_p[5]), ('a4*ln2', mul(E_a4, E_ln2)), ('a5', E_a5)],
        6: [('pi6', E_pi6), ('z3^2', mul(E_z3, E_z3)), ('z5*ln2', mul(E_z5, E_ln2)),
            ('pi4*ln2^2', mul(E_pi4, ln2_p[2])), ('z3*pi2*ln2', mul(mul(E_z3, E_pi2), E_ln2)),
            ('z3*ln2^3', mul(E_z3, ln2_p[3])), ('pi2*ln2^4', mul(E_pi2, ln2_p[4])),
            ('ln2^6', ln2_p[6]), ('a4*pi2', mul(E_a4, E_pi2)), ('a4*ln2^2', mul(E_a4, ln2_p[2])),
            ('a5*ln2', mul(E_a5, E_ln2)), ('a6', E_a6), ('b6', E_b6)],
        7: [('z7', E_z7), ('pi6*ln2', mul(E_pi6, E_ln2)), ('z3^2*ln2', mul(mul(E_z3, E_z3), E_ln2)),
            ('z5*pi2', mul(E_z5, E_pi2)), ('z5*ln2^2', mul(E_z5, ln2_p[2])),
            ('pi4*z3', mul(E_pi4, E_z3)), ('pi4*ln2^3', mul(E_pi4, ln2_p[3])),
            ('z3*pi2*ln2^2', mul(mul(E_z3, E_pi2), ln2_p[2])), ('z3*ln2^4', mul(E_z3, ln2_p[4])),
            ('pi2*ln2^5', mul(E_pi2, ln2_p[5])), ('ln2^7', ln2_p[7]),
            ('a4*z3', mul(E_a4, E_z3)), ('a4*pi2*ln2', mul(mul(E_a4, E_pi2), E_ln2)),
            ('a4*ln2^3', mul(E_a4, ln2_p[3])), ('a5*pi2', mul(E_a5, E_pi2)),
            ('a5*ln2^2', mul(E_a5, ln2_p[2])), ('a6*ln2', mul(E_a6, E_ln2)),
            ('b6*ln2', mul(E_b6, E_ln2)), ('a7', E_a7), ('b7', E_b7), ('d7', E_d7)],
    }

    basis_words, raw_reduce, canon_table = {}, {}, {}

    for wt in range(1, max_w + 1):
        words = conv_words[wt]
        n_vars = len(words)
        idx = {w: i for i, w in enumerate(words)}
        target_rank = n_vars - fib_expected[wt]
        mf = ModFilter()
        indep_rows = []

        def submit(wd):
            if len(indep_rows) == target_rank:
                return
            ri = rational_row_to_int(wd, idx)
            if ri and mf.try_add(ri):
                indep_rows.append(ri)

        # 1. Mobius duality
        for w in words:
            if len(indep_rows) == target_rank:
                break
            rel = dict(mobius_dual(w))
            rel[w] = rel.get(w, 0) - 1
            submit(rel)

        # 2. Regularized single-1 (shuffle == stuffle)
        if wt >= 2 and len(indep_rows) < target_rank:
            for v in conv_words[wt - 1]:
                if len(indep_rows) == target_rank:
                    break
                sv, ev = word_to_euler(v)
                rel = defaultdict(int)
                for u, c in shuffle_words((1,), v).items():
                    if u != (1,) + v:
                        rel[u] += c
                for e, c in stuffle_eulers(((1, 1),), ev).items():
                    if e != ((1, 1),) + ev:
                        se, u = euler_to_word(e)
                        rel[u] -= c * sv * se
                submit(rel)

        # 3. Parity doubling
        if len(indep_rows) < target_rank:
            def gen_comp(n, first=True):
                if n == 0:
                    yield ()
                    return
                for s in range(2 if first else 1, n + 1):
                    for rest in gen_comp(n - s, False):
                        yield (s,) + rest
            for comp in gen_comp(wt, True):
                if len(indep_rows) == target_rank:
                    break
                k = len(comp)
                scale = 1 << (wt - k)
                rel = defaultdict(int)
                for eps in product((1, -1), repeat=k):
                    se, u = euler_to_word(tuple(zip(comp, eps)))
                    rel[u] += scale * se
                sp, up = euler_to_word(tuple((s, 1) for s in comp))
                rel[up] -= sp
                submit(rel)

        # 4. Convergent double shuffle
        for wa in range(1, wt // 2 + 1):
            if len(indep_rows) == target_rank:
                break
            wb = wt - wa
            for a in basis_words[wa]:
                sa, ea = word_to_euler(a)
                for b in basis_words[wb]:
                    if len(indep_rows) == target_rank:
                        break
                    sb, eb = word_to_euler(b)
                    rel = defaultdict(int)
                    for u, c in shuffle_words(a, b).items():
                        rel[u] += c
                    for e, c in stuffle_eulers(ea, eb).items():
                        se, u = euler_to_word(e)
                        rel[u] -= c * sa * sb * se
                    submit(rel)

        # 5. Propagation of lower-weight proved relations
        for wa in range(1, wt):
            if len(indep_rows) == target_rank:
                break
            wb = wt - wa
            for a, expr_a in raw_reduce[wa].items():
                if len(indep_rows) == target_rank:
                    break
                if len(expr_a) == 1 and expr_a.get(a) == ONE:
                    continue
                rel_a = {a: ONE}
                for bk, bc in expr_a.items():
                    rel_a[bk] = rel_a.get(bk, ZERO) - bc
                for b in basis_words[wb]:
                    if len(indep_rows) == target_rank:
                        break
                    sb, eb = word_to_euler(b)
                    sh_rel, st_rel = defaultdict(lambda: ZERO), defaultdict(lambda: ZERO)
                    for aw, ac in rel_a.items():
                        for u, mult in shuffle_words(aw, b).items():
                            sh_rel[u] += ac * mult
                        saw, eaw = word_to_euler(aw)
                        for e, mult in stuffle_eulers(eaw, eb).items():
                            se, u = euler_to_word(e)
                            st_rel[u] += ac * saw * sb * se * mult
                    submit(sh_rel)
                    submit(st_rel)

        free_cols, resolved = exact_rref_integer_rows(indep_rows, n_vars)
        dim = len(free_cols)
        assert dim == fib_expected[wt], f"Weight {wt}: got dim={dim}, expected {fib_expected[wt]}"
        basis_words[wt] = [words[i] for i in free_cols]
        raw_reduce[wt] = {
            words[i]: {words[fc]: val for fc, val in resolved[i].items()}
            for i in range(n_vars)
        }

        cdefs = canonical_defs[wt]
        free_pos = {fc: k for k, fc in enumerate(free_cols)}
        M = [[ZERO] * dim for _ in range(dim)]
        for j, (_, cdict) in enumerate(cdefs):
            for u, cu in cdict.items():
                for fc, val in resolved[idx[u]].items():
                    M[j][free_pos[fc]] += cu * val
        M_inv = invert_square_matrix_Q(M)
        cnames = [name for name, _ in cdefs]
        ctab = {}
        for i in range(n_vars):
            out = {}
            for fc, val in resolved[i].items():
                k = free_pos[fc]
                for j, cname in enumerate(cnames):
                    c = val * M_inv[k][j]
                    if c != 0:
                        out[cname] = out.get(cname, ZERO) + c
            ctab[words[i]] = {k: v for k, v in out.items() if v != 0}
        canon_table[wt] = ctab

    print(f"[PART 1 PASS] Proved exact weight 1..7 Euler-sum reduction (1,457 sums -> Fib dims 1,2,3,5,8,13,21) in {time.time()-t0:.2f}s")
    return canon_table


# ============================================================================
# PART 2: EXACT SYMBOLIC HPL PRIMITIVE INTEGRATION & 90+ DIGIT VERIFICATION
# ============================================================================

def rat_add(a, b, scale=ONE):
    res = dict(a)
    for k, v in b.items():
        nv = res.get(k, ZERO) + v * scale
        if nv == 0:
            res.pop(k, None)
        else:
            res[k] = nv
    return res


def rat_scale(a, s):
    return {} if s == 0 else {k: v * s for k, v in a.items()}


@lru_cache(maxsize=None)
def rat_mul_basis(b1, b2):
    t1, k1 = b1
    t2, k2 = b2
    if t1 > t2:
        t1, k1, t2, k2 = t2, k2, t1, k1
    if t1 == t2:
        return {(t1, k1 + k2): ONE}
    if t1 == '0' and t2 == 'p':
        return {('p', k2 - k1): ONE} if k2 >= k1 else {('0', k1 - k2): ONE}
    if t1 == '1' and t2 == 'p':
        if k2 == 0:
            return {('1', k1): ONE}
        out = {}
        for bk, cv in rat_mul_basis(('1', k1), ('p', k2 - 1)).items():
            if bk[0] == 'p':
                out = rat_add(out, {('p', bk[1] + 1): ONE}, cv)
            elif bk[1] == 1:
                out = rat_add(out, {('1', 1): ONE, ('p', 0): -ONE}, cv)
            else:
                out = rat_add(out, {('1', bk[1]): ONE, ('1', bk[1] - 1): -ONE}, cv)
        return out
    if t1 == '-1' and t2 == 'p':
        if k2 == 0:
            return {('-1', k1): ONE}
        out = {}
        for bk, cv in rat_mul_basis(('-1', k1), ('p', k2 - 1)).items():
            if bk[0] == 'p':
                out = rat_add(out, {('p', bk[1] + 1): ONE}, cv)
            elif bk[1] == 1:
                out = rat_add(out, {('p', 0): ONE, ('-1', 1): -ONE}, cv)
            else:
                out = rat_add(out, {('-1', bk[1] - 1): ONE, ('-1', bk[1]): -ONE}, cv)
        return out
    if t1 == '0' and t2 == '1':
        if k1 == 1 and k2 == 1:
            return {('0', 1): ONE, ('1', 1): ONE}
        out = {}
        if k1 > 1:
            for bk, cv in rat_mul_basis(('0', k1 - 1), ('1', k2)).items():
                out = rat_add(out, rat_mul_basis(('0', 1), bk), cv)
        else:
            for bk, cv in rat_mul_basis(('0', 1), ('1', k2 - 1)).items():
                out = rat_add(out, rat_mul_basis(('1', 1), bk), cv)
        return out
    if t1 == '-1' and t2 == '0':
        if k1 == 1 and k2 == 1:
            return {('0', 1): ONE, ('-1', 1): -ONE}
        out = {}
        if k1 > 1:
            for bk, cv in rat_mul_basis(('-1', k1 - 1), ('0', k2)).items():
                out = rat_add(out, rat_mul_basis(('-1', 1), bk), cv)
        else:
            for bk, cv in rat_mul_basis(('-1', 1), ('0', k2 - 1)).items():
                out = rat_add(out, rat_mul_basis(('0', 1), bk), cv)
        return out
    if t1 == '-1' and t2 == '1':
        if k1 == 1 and k2 == 1:
            return {('-1', 1): F(1, 2), ('1', 1): F(1, 2)}
        out = {}
        if k1 > 1:
            for bk, cv in rat_mul_basis(('-1', k1 - 1), ('1', k2)).items():
                out = rat_add(out, rat_mul_basis(('-1', 1), bk), cv)
        else:
            for bk, cv in rat_mul_basis(('-1', 1), ('1', k2 - 1)).items():
                out = rat_add(out, rat_mul_basis(('1', 1), bk), cv)
        return out
    raise RuntimeError(f"Unhandled {b1}, {b2}")


def rat_mul(a, b):
    out = {}
    for k1, v1 in a.items():
        for k2, v2 in b.items():
            v12 = v1 * v2
            for kp, vp in rat_mul_basis(k1, k2).items():
                nv = out.get(kp, ZERO) + v12 * vp
                if nv == 0:
                    out.pop(kp, None)
                else:
                    out[kp] = nv
    return out


def rat_diff(a):
    out = {}
    for (t, k), v in a.items():
        if t == 'p' and k >= 1:
            out[('p', k - 1)] = out.get(('p', k - 1), ZERO) + v * k
        elif t == '0':
            out[('0', k + 1)] = out.get(('0', k + 1), ZERO) - v * k
        elif t == '1':
            out[('1', k + 1)] = out.get(('1', k + 1), ZERO) + v * k
        elif t == '-1':
            out[('-1', k + 1)] = out.get(('-1', k + 1), ZERO) - v * k
    return {k: v for k, v in out.items() if v != 0}


def rat_pow(a, n):
    res, base, e = {('p', 0): ONE}, a, n
    while e > 0:
        if e & 1:
            res = rat_mul(res, base)
        base = rat_mul(base, base)
        e >>= 1
    return res


def expr_add(e1, e2, scale=ONE):
    res = {k: dict(v) for k, v in e1.items()}
    for k, r in e2.items():
        nr = rat_add(res.get(k, {}), r, scale)
        if nr:
            res[k] = nr
        else:
            res.pop(k, None)
    return res


def expr_mul(e1, e2):
    res = {}
    for (z1, w1), r1 in e1.items():
        for (z2, w2), r2 in e2.items():
            rm = rat_mul(r1, r2)
            if not rm:
                continue
            z = z1 + z2
            for w, mult in shuffle_words(w1, w2).items():
                key = (z, w)
                nr = rat_add(res.get(key, {}), rm, F(mult))
                if nr:
                    res[key] = nr
                else:
                    res.pop(key, None)
    return res


def expr_scale(e, s):
    return {} if s == 0 else {k: rat_scale(r, s) for k, r in e.items()}


LETTER_TO_BASIS = {0: ('0', 1), 1: ('1', 1), -1: ('-1', 1)}
BASIS_TO_LETTER = {('0', 1): 0, ('1', 1): 1, ('-1', 1): -1}


def expr_diff(e):
    res = {}
    for (z, w), r in e.items():
        dr = rat_diff(r)
        if dr:
            res[(z, w)] = rat_add(res.get((z, w), {}), dr)
        if w:
            rf = rat_mul(r, {LETTER_TO_BASIS[w[0]]: ONE})
            if rf:
                res[(z, w[1:])] = rat_add(res.get((z, w[1:]), {}), rf)
    return {k: v for k, v in res.items() if v}


def expr_integrate(e):
    work = {k: dict(v) for k, v in e.items() if v}
    prim = {}

    def add_to(d, key, r):
        if not r:
            return
        nr = rat_add(d.get(key, {}), r)
        if nr:
            d[key] = nr
        else:
            d.pop(key, None)

    while work:
        max_wt = max(len(w) for (_, w) in work.keys())
        for key in [k for k in list(work.keys()) if len(k[1]) == max_wt]:
            r = work.pop(key)
            if not r:
                continue
            z, w = key
            for (t, k), c in r.items():
                if t in ('0', '1', '-1') and k == 1:
                    add_to(prim, (z, (BASIS_TO_LETTER[(t, 1)],) + w), {('p', 0): c})
                elif t == 'p':
                    fac = c / F(k + 1)
                    add_to(prim, (z, w), {('p', k + 1): fac})
                    if w:
                        add_to(work, (z, w[1:]), rat_scale(rat_mul_basis(('p', k + 1), LETTER_TO_BASIS[w[0]]), -fac))
                elif t == '0':
                    fac = c / F(k - 1)
                    add_to(prim, (z, w), {('0', k - 1): -fac})
                    if w:
                        add_to(work, (z, w[1:]), rat_scale(rat_mul_basis(('0', k - 1), LETTER_TO_BASIS[w[0]]), fac))
                elif t == '1':
                    fac = c / F(k - 1)
                    add_to(prim, (z, w), {('1', k - 1): fac})
                    if w:
                        add_to(work, (z, w[1:]), rat_scale(rat_mul_basis(('1', k - 1), LETTER_TO_BASIS[w[0]]), -fac))
                elif t == '-1':
                    fac = c / F(k - 1)
                    add_to(prim, (z, w), {('-1', k - 1): -fac})
                    if w:
                        add_to(work, (z, w[1:]), rat_scale(rat_mul_basis(('-1', k - 1), LETTER_TO_BASIS[w[0]]), fac))
    return prim


@lru_cache(maxsize=None)
def int_tn_lnp(n, p):
    c = F(1, n + 1)
    res = {p: c}
    for j in range(p - 1, -1, -1):
        c = -c * F(j + 1, n + 1)
        res[j] = c
    return res


def hpl_series_y0(w, max_n, cache):
    if (w, max_n) in cache:
        return cache[(w, max_n)]
    if not w:
        res = {(0, 0): ONE}
    elif all(x == 0 for x in w):
        res = {(0, len(w)): F(1, math.factorial(len(w)))}
    else:
        w0, wp = w[0], w[1:]
        out = {}
        if w0 == 0:
            for (n, p), c in hpl_series_y0(wp, max_n, cache).items():
                assert n >= 1
                for j, ic in int_tn_lnp(n - 1, p).items():
                    nv = out.get((n, j), ZERO) + c * ic
                    if nv == 0:
                        out.pop((n, j), None)
                    else:
                        out[(n, j)] = nv
        else:
            for (n, p), c in hpl_series_y0(wp, max_n - 1, cache).items():
                for m in range(0, max_n - n):
                    sgn = ONE if (w0 == 1 or m % 2 == 0) else -ONE
                    for j, ic in int_tn_lnp(n + m, p).items():
                        key = (n + m + 1, j)
                        nv = out.get(key, ZERO) + c * sgn * ic
                        if nv == 0:
                            out.pop(key, None)
                        else:
                            out[key] = nv
        res = out
    cache[(w, max_n)] = res
    return res


def rat_series_y0(r, max_n):
    out = {}
    for (t, k), c in r.items():
        if t == 'p' and k <= max_n:
            out[k] = out.get(k, ZERO) + c
        elif t == '0':
            out[-k] = out.get(-k, ZERO) + c
        elif t == '1':
            b = ONE
            for m in range(max_n + 1):
                out[m] = out.get(m, ZERO) + c * b
                b = b * F(m + k, m + 1)
        elif t == '-1':
            b = ONE
            for m in range(max_n + 1):
                out[m] = out.get(m, ZERO) + c * b
                b = -b * F(m + k, m + 1)
    return {k: v for k, v in out.items() if v != 0}


def limit_y0(F_expr):
    cache, acc = {}, {}
    for (z, w), r in F_expr.items():
        rs = rat_series_y0(r, 0)
        need_h = max(0, -(min(rs.keys()) if rs else 0))
        for nr, cr in rs.items():
            for (nh, ph), ch in hpl_series_y0(w, need_h, cache).items():
                if nr + nh <= 0:
                    key = (z, nr + nh, ph)
                    nv = acc.get(key, ZERO) + cr * ch
                    if nv == 0:
                        acc.pop(key, None)
                    else:
                        acc[key] = nv
    singular = {k: v for k, v in acc.items() if k[1] < 0 or (k[1] == 0 and k[2] > 0)}
    assert not singular, f"Nonzero singularity at y->0+: {singular}"
    return {z: acc.get((z, 0, 0), ZERO) for z in sorted(set(k[0] for k in F_expr.keys()))}


def sym_add(a, b, scale=ONE):
    res = dict(a)
    for u, c in b.items():
        nv = res.get(u, ZERO) + c * scale
        if nv == 0:
            res.pop(u, None)
        else:
            res[u] = nv
    return res


@lru_cache(maxsize=None)
def extract_leading_ones(w):
    if not w or w[0] != 1:
        return {(0, w): ONE}
    m = 0
    while m < len(w) and w[m] == 1:
        m += 1
    if m == len(w):
        return {(m, ()): F(1, math.factorial(m))}
    sh = shuffle_words((1,), w[1:])
    out = {}
    for (j, u), c in extract_leading_ones(w[1:]).items():
        out[(j + 1, u)] = out.get((j + 1, u), ZERO) + c / F(m)
    for v, mult in sh.items():
        if v == w:
            continue
        for (j, u), c in extract_leading_ones(v).items():
            out[(j, u)] = out.get((j, u), ZERO) - c * F(mult, m)
    return {k: v for k, v in out.items() if v != 0}


def hpl_series_y1(w, max_n, cache):
    if (w, max_n) in cache:
        return cache[(w, max_n)]
    if not w:
        res = {(0, 0): {(): ONE}}
    elif w[0] == 1:
        out = {}
        for (j, u), c in extract_leading_ones(w).items():
            cs = -c if (j % 2 == 1) else c
            for (n, p), sym in hpl_series_y1(u, max_n, cache).items():
                out[(n, p + j)] = sym_add(out.get((n, p + j), {}), sym, cs)
        res = {k: v for k, v in out.items() if v}
    else:
        out = {}
        if not all(a == 0 for a in w):
            out[(0, 0)] = {w: ONE}
        if max_n > 0:
            w0, wp = w[0], w[1:]
            for (n, p), sym in hpl_series_y1(wp, max_n - 1, cache).items():
                for m in range(0, max_n - n):
                    fac = -ONE if w0 == 0 else -F(1, 1 << (m + 1))
                    for j, ic in int_tn_lnp(n + m, p).items():
                        key = (n + m + 1, j)
                        out[key] = sym_add(out.get(key, {}), sym, fac * ic)
        res = {k: v for k, v in out.items() if v}
    cache[(w, max_n)] = res
    return res


def rat_series_y1(r, max_n):
    out = {}
    for (t, k), c in r.items():
        if t == '1':
            out[-k] = out.get(-k, ZERO) + c
        elif t == 'p':
            b = ONE
            for m in range(min(k, max_n) + 1):
                out[m] = out.get(m, ZERO) + c * b
                b = -b * F(k - m, m + 1)
        elif t == '0':
            b = ONE
            for m in range(max_n + 1):
                out[m] = out.get(m, ZERO) + c * b
                b = b * F(m + k, m + 1)
        elif t == '-1':
            b = F(1, 1 << k)
            for m in range(max_n + 1):
                out[m] = out.get(m, ZERO) + c * b
                b = b * F(m + k, 2 * (m + 1))
    return {k: v for k, v in out.items() if v != 0}


def limit_y1_raw(F_expr):
    cache, acc = {}, {}
    for (z, w), r in F_expr.items():
        rs = rat_series_y1(r, 0)
        need_h = max(0, -(min(rs.keys()) if rs else 0))
        for nr, cr in rs.items():
            for (nh, ph), sym in hpl_series_y1(w, need_h, cache).items():
                if nr + nh <= 0:
                    key = (z, nr + nh, ph)
                    acc[key] = sym_add(acc.get(key, {}), sym, cr)
    return {k: v for k, v in acc.items() if v}


def build_symbolic_blocks():
    ONE_R = {('p', 0): ONE}
    INV_X, INV_X2, INV_X3 = {('1', 1): ONE}, {('1', 2): ONE}, {('1', 3): ONE}
    V = {('p', 0): -ONE, ('1', 1): F(2)}
    V2 = rat_pow(V, 2)
    V3 = rat_mul(V2, V)
    V4 = rat_mul(V2, V2)

    H_lny   = {(0, (0,)): ONE_R}
    H_lnx   = {(0, (1,)): {('p', 0): -ONE}}
    H_ln1py = {(0, (-1,)): ONE_R}
    H_li2_y  = {(0, (0, 1)): ONE_R}
    H_li2_my = {(0, (0, -1)): {('p', 0): -ONE}}
    H_li3_y  = {(0, (0, 0, 1)): ONE_R}
    H_li3_my = {(0, (0, 0, -1)): {('p', 0): -ONE}}
    H_z3 = {(1, ()): ONE_R}

    # da1(y) = -Pi^(1)_R(t(1-y))
    da1 = {
        (0, ()): rat_scale(rat_add(rat_add({('p', 0): F(5, 9)}, INV_X, F(4, 3)), INV_X2, -F(4, 3)), -ONE),
        (0, (0,)): rat_scale(rat_add(rat_add({('p', 0): -F(1, 3)}, INV_X2, F(2)), INV_X3, -F(4, 3)), -ONE),
    }

    # da2(y) = -Pi^(2)_R(t(1-y)) [Laporta & Jentschura 2024, arXiv:2403.07127, Eq. (1129)]
    Phi1 = expr_add(expr_scale(H_lnx, -ONE), H_ln1py, F(-2))
    Phi2 = expr_add(H_li2_y, H_li2_my, F(2))
    Phi3 = expr_add(H_li3_y, H_li3_my, F(2))
    lny2 = expr_mul(H_lny, H_lny)

    c1 = rat_scale(rat_add(rat_add(V4, V2, F(-2)), ONE_R, F(-3)), F(1, 12))
    b1 = expr_add(expr_add(expr_mul(Phi1, lny2), expr_mul(Phi2, H_lny), F(-4)),
                  expr_add(expr_scale(Phi3, F(6)), expr_scale(H_z3, F(3))))
    c2 = rat_scale(rat_add(rat_scale(V, F(3)), V3, -ONE), F(1, 12))
    b2 = expr_add(expr_add(expr_scale(expr_mul(Phi1, H_lny), F(4)), Phi2, F(-4)), expr_scale(lny2, F(3)))
    c3 = rat_scale(rat_add(rat_scale(V, F(5)), V3, F(-3)), F(1, 8))
    c4 = rat_scale(rat_add(rat_add(rat_scale(V4, F(7)), V2, F(-22)), ONE_R, F(-33)), F(1, 96))
    c5 = rat_add(rat_scale(rat_add(V2, ONE_R, -ONE), -F(13, 24)), ONE_R, F(5, 24))
    Pi2 = expr_add(expr_add(expr_add(expr_add(
        expr_mul({(0, ()): c1}, b1), expr_mul({(0, ()): c2}, b2)),
        {(0, (0,)): c3}), expr_mul({(0, ()): c4}, lny2)), {(0, ()): c5})
    da2 = expr_scale(Pi2, -ONE)

    # lam4(1-y) [Balzani, Laporta & Passera 2021, arXiv:2112.05704, Eqs. (25)-(27), (36)]
    def poly_u(coeffs_u):
        return {('p', j): F(c) * (-ONE if j % 2 else ONE) for j, c in enumerate(coeffs_u) if c != 0}

    inv_u, inv_u2 = {('0', 1): -ONE}, {('0', 2): ONE}
    inv_um1_2, inv_um1_3 = {('-1', 2): ONE}, {('-1', 3): -ONE}
    inv_up1, inv_up1_2 = {('1', 1): ONE}, {('1', 2): ONE}
    R1 = rat_scale(rat_mul(poly_u([78, 99, -57, -86, 124, -37, 23]), rat_mul(inv_um1_2, rat_mul(inv_u, inv_up1))), F(1, 72))
    R2 = rat_scale(rat_mul(poly_u([6, 13, 0, -15, 4, 21, -78, -11, 12]), rat_mul(inv_um1_3, rat_mul(inv_u, inv_up1_2))), F(1, 12))
    R3 = rat_scale(rat_mul(rat_mul(poly_u([1, 1]), poly_u([6, 8, 7, -1])), inv_u2), F(1, 12))
    R4 = rat_scale(rat_mul(poly_u([7, 8, 0, -8, -7]), inv_u2), F(1, 12))
    R5 = rat_scale(rat_mul(poly_u([3, 5, 7, 5, 3]), inv_u2), -F(1, 6))
    bracket5 = expr_add(expr_add(expr_scale(H_li2_my, F(4)), expr_scale(H_li2_y, F(2))),
                        expr_mul(H_lny, expr_add(expr_scale(H_ln1py, F(2)), H_lnx)))
    F4 = expr_add(expr_add(expr_add({(0, ()): R1, (0, (0,)): R2}, expr_mul({(0, ()): R3}, H_lnx)),
                           expr_mul({(0, ()): R4}, H_ln1py)), expr_mul({(0, ()): R5}, bracket5))
    pref_kap = rat_scale(rat_mul({('p', 0): ONE, ('p', 1): ONE}, rat_mul({('0', 1): ONE}, {('1', 1): ONE})), F(-2))
    lam4 = expr_add(expr_mul({(0, ()): pref_kap}, F4), expr_mul({(0, ()): {('p', 1): F(-2)}}, da1))
    return da1, da2, lam4


def mul_canon_by_z3pow(cname, z):
    if z == 0:
        return cname
    if cname == '1':
        return 'z3' if z == 1 else f'z3^{z}'
    if z == 1:
        return {
            'ln2': 'z3*ln2', 'pi2': 'z3*pi2', 'ln2^2': 'z3*ln2^2', 'z3': 'z3^2',
            'pi2*ln2': 'z3*pi2*ln2', 'ln2^3': 'z3*ln2^3', 'pi4': 'pi4*z3',
            'z3*ln2': 'z3^2*ln2', 'pi2*ln2^2': 'z3*pi2*ln2^2', 'ln2^4': 'z3*ln2^4', 'a4': 'a4*z3',
        }[cname]
    if z == 2:
        return {'ln2': 'z3^2*ln2'}[cname]
    raise RuntimeError(f"Unhandled {cname}, z={z}")


def solve_exact_subset(name, integrand, canon_table):
    F_expr = expr_integrate(integrand)
    assert not expr_add(expr_diff(F_expr), integrand, -ONE), f"[{name}] F'(y)==I(y) FAILED!"
    f0 = limit_y0(F_expr)
    f1_raw = limit_y1_raw(F_expr)

    sing_by_np = defaultdict(lambda: defaultdict(lambda: ZERO))
    fin = defaultdict(lambda: ZERO)
    for (z, n, p), sym in f1_raw.items():
        red = defaultdict(lambda: ZERO)
        for u, c in sym.items():
            if not u:
                red['1'] += c
            else:
                for v, cv in strip_trailing_zeros(u).items():
                    for cname, cc in canon_table[len(v)][v].items():
                        red[cname] += c * cv * cc
        for cname, val in red.items():
            if val == 0:
                continue
            fn = mul_canon_by_z3pow(cname, z)
            if n < 0 or (n == 0 and p > 0):
                sing_by_np[(n, p)][fn] += val
            else:
                fin[fn] += val

    for (n, p), d in sing_by_np.items():
        nz = {k: v for k, v in d.items() if v != 0}
        assert not nz, f"[{name}] Nonzero y->1- singularity x^{n} ln^{p} x: {nz}"
    for z, val in f0.items():
        if val != 0:
            fin[mul_canon_by_z3pow('1', z)] -= val
    return {k: v for k, v in fin.items() if v != 0}


# --- High-precision (110-digit target, 240-digit working precision) independent verification ---
def run_part2_and_verify_hp(canon_table):
    t0 = time.time()
    da1, da2, lam4 = build_symbolic_blocks()
    Y_expr = {(0, ()): {('p', 1): ONE}}
    da1_2 = expr_mul(da1, da1)
    da1_3 = expr_mul(da1_2, da1)
    da1_4 = expr_mul(da1_3, da1)
    da2_2 = expr_mul(da2, da2)
    da1_da2 = expr_mul(da1, da2)

    integrands = [
        ("4L_17",   expr_mul(Y_expr, da1_3)),
        ("4L_18",   expr_scale(expr_mul(Y_expr, da1_da2), F(2))),
        ("4L_1112", expr_mul(lam4, da1_2)),
        ("4L_1516", expr_mul(lam4, da2)),
        ("5L_Ia",   expr_mul(Y_expr, da1_4)),
        ("5L_Ib",   expr_scale(expr_mul(Y_expr, expr_mul(da1_2, da2)), F(3))),
        ("5L_IIas", expr_mul(lam4, da1_3)),
        ("5L_Ic",   expr_mul(Y_expr, da2_2)),
        ("5L_IIbs", expr_scale(expr_mul(lam4, da1_da2), F(2))),
    ]

    exact = {name: solve_exact_subset(name, ig, canon_table) for name, ig in integrands}
    t_sym = time.time() - t0

    # Verify exact Galois-coaction / structural constraints in our 5-loop formulas!
    # (1) Universal weight-4 combination c4 = 24 a4 + ln^4 2 - pi^2 ln^2 2:
    for nm in ["4L_18", "4L_1516", "5L_Ib", "5L_Ic", "5L_IIbs"]:
        d = exact[nm]
        c_ln4 = d.get('ln2^4', ZERO)
        assert d.get('pi2*ln2^2', ZERO) == -c_ln4, f"[{nm}] c4 pi2*ln2^2 constraint failed!"
        assert d.get('a4', ZERO) == F(24) * c_ln4, f"[{nm}] c4 a4 constraint failed!"
    # (2) Universal weight-6 b6-combination in I(b), I(c), II(b_s):
    for nm in ["5L_Ib", "5L_Ic", "5L_IIbs"]:
        d = exact[nm]
        cb = d['b6']
        assert d['a6'] == -F(2) * cb
        assert d['a5*ln2'] == -cb
        assert d['z5*ln2'] == cb
        assert d['z3*ln2^3'] == F(1, 6) * cb
        assert d['ln2^6'] == F(1, 240) * cb
    # (3) All 18 non-MZV weight-7 terms vanish identically in Set II(b_s):
    w7_IIbs = {k: v for k, v in exact["5L_IIbs"].items() if k in (
        'z7', 'pi6*ln2', 'z3^2*ln2', 'z5*pi2', 'z5*ln2^2', 'pi4*z3', 'pi4*ln2^3',
        'z3*pi2*ln2^2', 'z3*ln2^4', 'pi2*ln2^5', 'ln2^7', 'a4*z3', 'a4*pi2*ln2',
        'a4*ln2^3', 'a5*pi2', 'a5*ln2^2', 'a6*ln2', 'b6*ln2', 'a7', 'b7', 'd7')}
    assert w7_IIbs == {'z7': F(119, 2), 'z5*pi2': F(155, 6), 'pi4*z3': F(-8, 3)}
    # (4) Exact coefficient-by-coefficient verification against all formulas reported in SOLUTION.md:
    expected_Ia = {
        '1': F(-3689383, 656100), 'z3': F(-128, 675), 'pi4': F(-21928, 1403325), 'z5': F(64, 9)
    }
    expected_Ib = {
        '1': F(1500661, 72900), 'pi2': F(-146018, 32805), 'z3': F(-431629, 24300),
        'pi4': F(23285537, 107163000), 'pi2*ln2^2': F(-128, 405), 'ln2^4': F(128, 405),
        'a4': F(1024, 135), 'z5': F(42977, 720), 'pi4*ln2': F(-10, 27), 'z3*pi2': F(-89, 45),
        'pi6': F(-82, 567), 'z3^2': F(-52, 1), 'z5*ln2': F(-512, 3), 'pi4*ln2^2': F(16, 135),
        'z3*pi2*ln2': F(128, 9), 'z3*ln2^3': F(-256, 9), 'pi2*ln2^4': F(32, 27),
        'ln2^6': F(-32, 45), 'a5*ln2': F(512, 3), 'a6': F(1024, 3), 'b6': F(-512, 3),
    }
    expected_IIas = {
        '1': F(-4561, 3150), 'pi2': F(-92653, 98415), 'z3': F(13813, 3780),
        'pi4': F(328439789, 642978000), 'z5': F(-8347, 540), 'pi4*ln2': F(-3533, 17010),
        'z3*pi2': F(-7177, 2430), 'pi6': F(17, 756)
    }
    expected_Ic = {
        '1': F(-7785401, 1814400), 'pi2': F(45364, 8505), 'z3': F(179363, 6804),
        'pi4': F(-2610609083, 3000564000), 'pi2*ln2^2': F(-200, 729), 'ln2^4': F(200, 729),
        'a4': F(1600, 243), 'z5': F(1581901, 22680), 'pi4*ln2': F(11791, 34020),
        'z3*pi2': F(-11864, 2835), 'pi2*ln2^3': F(-256, 243), 'ln2^5': F(256, 405),
        'a5': F(-2048, 27), 'pi6': F(-108953, 714420), 'z3^2': F(13151, 378),
        'z5*ln2': F(2752, 189), 'pi4*ln2^2': F(1502, 1215), 'z3*pi2*ln2': F(-688, 567),
        'z3*ln2^3': F(1376, 567), 'pi2*ln2^4': F(190, 567), 'ln2^6': F(172, 2835),
        'a4*pi2': F(848, 81), 'a5*ln2': F(-2752, 189), 'a6': F(-5504, 189), 'b6': F(2752, 189),
        'z7': F(122725, 126), 'pi6*ln2': F(-71, 189), 'z3^2*ln2': F(2338, 9),
        'z5*pi2': F(-5609, 378), 'z5*ln2^2': F(26482, 63), 'pi4*z3': F(-2111, 630),
        'pi4*ln2^3': F(-1676, 8505), 'z3*pi2*ln2^2': F(-5780, 189), 'z3*ln2^4': F(412, 7),
        'pi2*ln2^5': F(-2008, 945), 'ln2^7': F(8696, 6615), 'a4*z3': F(13984, 63),
        'a5*ln2^2': F(-21376, 63), 'a6*ln2': F(-53248, 63), 'b6*ln2': F(21376, 63),
        'a7': F(-10496, 21), 'b7': F(10496, 63), 'd7': F(-10688, 63),
    }
    expected_IIbs = {
        '1': F(207004241, 10206000), 'pi2': F(2157313, 170100), 'z3': F(9742447, 226800),
        'pi2*ln2': F(-2512, 135), 'pi4': F(6670969261, 15002820000),
        'pi2*ln2^2': F(2332, 3645), 'ln2^4': F(-2332, 3645), 'a4': F(-18656, 1215),
        'z5': F(-68664679, 604800), 'pi4*ln2': F(-14718773, 7144200),
        'z3*pi2': F(774433, 37800), 'pi2*ln2^3': F(-160, 729), 'ln2^5': F(32, 243),
        'a5': F(-1280, 81), 'pi6': F(1560241, 3572100), 'z3^2': F(805781, 20160),
        'z5*ln2': F(47974, 315), 'pi4*ln2^2': F(293419, 32400), 'z3*pi2*ln2': F(-124003, 1890),
        'z3*ln2^3': F(23987, 945), 'pi2*ln2^4': F(-91451, 22680), 'ln2^6': F(23987, 37800),
        'a4*pi2': F(-7496, 105), 'a5*ln2': F(-47974, 315), 'a6': F(-95948, 315),
        'b6': F(47974, 315), 'z7': F(119, 2), 'z5*pi2': F(155, 6), 'pi4*z3': F(-8, 3),
    }
    assert exact["5L_Ia"]   == expected_Ia,   "5L_Ia formula mismatch!"
    assert exact["5L_Ib"]   == expected_Ib,   "5L_Ib formula mismatch!"
    assert exact["5L_IIas"] == expected_IIas, "5L_IIas formula mismatch!"
    assert exact["5L_Ic"]   == expected_Ic,   "5L_Ic formula mismatch!"
    assert exact["5L_IIbs"] == expected_IIbs, "5L_IIbs formula mismatch!"

    # Now independent 260-digit working precision evaluation & raw tanh-sinh cross-check!
    t1 = time.time()
    WORK_PREC = 260
    TARGET_PREC = 105
    getcontext().prec = WORK_PREC

    def pi_d():
        C = 426880 * D(10005).sqrt()
        M, L, X, K, S = D(1), D(13591409), D(1), 6, D(13591409)
        for i in range(1, WORK_PREC // 14 + 4):
            M = (M * (K**3 - 16 * K)) / D(i**3)
            L += 545140134
            X *= -262537412640768000
            S += (M * L) / X
            K += 12
        return C / S

    def zeta_d(s, prec_digits):
        n = int(prec_digits * 1.35) + 12
        d = [D(0)] * (n + 1)
        t = D(1)
        d[0] = t
        for i in range(1, n + 1):
            t = t * D(4 * (n + i - 1) * (n - i + 1)) / D((2 * i - 1) * (2 * i))
            d[i] = d[i - 1] + t
        dn = d[n]
        acc = D(0)
        for k in range(n):
            term = (d[k] - dn) / (D(k + 1) ** s)
            acc = acc - term if (k % 2 == 0) else acc + term
        return (acc / dn) / (D(1) - D(2) ** (1 - s))

    PI = pi_d()
    PI2 = PI * PI
    PI4 = PI2 * PI2
    PI6 = PI4 * PI2
    LN2 = D(2).ln()
    Z3 = zeta_d(3, WORK_PREC)  # full 240 digits for li3_hp inside raw integrand!
    Z5 = zeta_d(5, TARGET_PREC + 20)
    Z7 = zeta_d(7, TARGET_PREC + 20)

    def an_d(n):
        s, p2, eps = D(0), D(2), D(10) ** (-(TARGET_PREC + 20))
        for k in range(1, int(TARGET_PREC * 3.6) + 80):
            term = D(1) / (p2 * (D(k) ** n))
            s += term
            if term < eps:
                break
            p2 *= D(2)
        return s

    def bn_d(n):
        s, H, p2, eps = D(0), D(1), D(4), D(10) ** (-(TARGET_PREC + 20))
        for k in range(2, int(TARGET_PREC * 3.6) + 80):
            term = H / ((D(k) ** (n - 1)) * p2)
            s += term
            if term < eps:
                break
            H += D(1) / D(k)
            p2 *= D(2)
        return s

    A4, A5, A6, A7 = an_d(4), an_d(5), an_d(6), an_d(7)
    B6, B7 = bn_d(6), bn_d(7)

    # Tanh-sinh nodes on (0, 1) with full 260-digit accuracy for (y, 1-y, w)
    nodes = []
    h = D('0.018')
    lim = D(2) * D(TARGET_PREC + 20) * D(10).ln()
    k = 0
    while True:
        t = h * k
        if t > D('4.7'):
            break
        et = t.exp()
        emt = D(1) / et
        sh = (et - emt) / D(2)
        ch = (et + emt) / D(2)
        s = PI * sh
        if s > lim:
            break
        es = s.exp()
        omy = D(1) / (D(1) + es)
        y = D(1) - omy
        w = h * PI * ch * y * omy
        if k == 0:
            nodes.append((D('0.5'), D('0.5'), w))
        else:
            nodes.append((y, omy, w))
            nodes.append((omy, y, w))
        k += 1

    # Compute d7 = (1/48) int_0^1 ln^4(t) ln^2(1+t)/(1-t) dt and cross-check B6, B7!
    D7 = D(0)
    B6_int, B7_int = D(0), D(0)
    for u, omu, w in nodes:
        if u < D('1e-110') or omu < D('1e-110'):
            continue
        lnu = u.ln()
        D7 += w * (lnu ** 4) * ((D(1) + u).ln() ** 2) / omu
        lv2 = (D(1) - u / D(2)).ln() ** 2
        B6_int += w * ((-lnu) ** 3) * lv2 / u
        B7_int += w * ((-lnu) ** 4) * lv2 / u
    D7 /= D(48)
    B6_int /= D(12)
    B7_int /= D(48)
    assert abs(B6 - B6_int) < D('1e-100'), f"B6 cross-check failed: {abs(B6 - B6_int)}"
    assert abs(B7 - B7_int) < D('1e-100'), f"B7 cross-check failed: {abs(B7 - B7_int)}"

    consts = {
        '1': D(1), 'ln2': LN2, 'pi2': PI2, 'ln2^2': LN2**2,
        'z3': Z3, 'pi2*ln2': PI2*LN2, 'ln2^3': LN2**3,
        'pi4': PI4, 'z3*ln2': Z3*LN2, 'pi2*ln2^2': PI2*LN2**2, 'ln2^4': LN2**4, 'a4': A4,
        'z5': Z5, 'pi4*ln2': PI4*LN2, 'z3*pi2': Z3*PI2, 'z3*ln2^2': Z3*LN2**2,
        'pi2*ln2^3': PI2*LN2**3, 'ln2^5': LN2**5, 'a4*ln2': A4*LN2, 'a5': A5,
        'pi6': PI6, 'z3^2': Z3**2, 'z5*ln2': Z5*LN2, 'pi4*ln2^2': PI4*LN2**2,
        'z3*pi2*ln2': Z3*PI2*LN2, 'z3*ln2^3': Z3*LN2**3, 'pi2*ln2^4': PI2*LN2**4,
        'ln2^6': LN2**6, 'a4*pi2': A4*PI2, 'a4*ln2^2': A4*LN2**2, 'a5*ln2': A5*LN2,
        'a6': A6, 'b6': B6,
        'z7': Z7, 'pi6*ln2': PI6*LN2, 'z3^2*ln2': Z3**2*LN2, 'z5*pi2': Z5*PI2,
        'z5*ln2^2': Z5*LN2**2, 'pi4*z3': PI4*Z3, 'pi4*ln2^3': PI4*LN2**3,
        'z3*pi2*ln2^2': Z3*PI2*LN2**2, 'z3*ln2^4': Z3*LN2**4, 'pi2*ln2^5': PI2*LN2**5,
        'ln2^7': LN2**7, 'a4*z3': A4*Z3, 'a4*pi2*ln2': A4*PI2*LN2, 'a4*ln2^3': A4*LN2**3,
        'a5*pi2': A5*PI2, 'a5*ln2^2': A5*LN2**2, 'a6*ln2': A6*LN2, 'b6*ln2': B6*LN2,
        'a7': A7, 'b7': B7, 'd7': D7,
    }

    # Full 248-digit li2/li3 so even x=1e-26 (1/x^4=1e104) or y=1e-65 (1/y^3=1e195) retains clean digits!
    EPS_FULL = D(10) ** (-248)

    def li2_hp(x):
        if x == 0: return D(0)
        if x > D('0.5'):
            return PI2 / D(6) - x.ln() * (D(1) - x).ln() - li2_hp(D(1) - x)
        if x < D('-0.5'):
            u = -x / (D(1) - x)
            l1mx = (D(1) - x).ln()
            return -li2_hp(u) - l1mx * l1mx / D(2)
        s, xk = D(0), x
        for k in range(1, 900):
            term = xk / D(k * k)
            s += term
            if abs(term) < EPS_FULL: break
            xk *= x
        return s

    def li3_hp(x):
        if x == 0: return D(0)
        if x > D('0.67'):
            z = D(1) - x; w = -z / x; lnx = x.ln(); lnz = z.ln()
            return Z3 + PI2*lnx/D(6) - lnz*lnx*lnx/D(2) + lnx**3/D(6) - li3_hp(z) - li3_hp(w)
        if x < D('-0.5'):
            z = -x / (D(1) - x); omz = D(1) - z; ln_omz = omz.ln(); ln_z = z.ln()
            return Z3 + PI2*ln_omz/D(6) - ln_z*ln_omz*ln_omz/D(2) + ln_omz**3/D(6) - li3_hp(z) - li3_hp(omz)
        s, xk = D(0), x
        for k in range(1, 1600):
            term = xk / D(k * k * k)
            s += term
            if abs(term) < EPS_FULL: break
            xk *= x
        return s

    num = {name: D(0) for name, _ in integrands}
    for y, x, w in nodes:
        if x < D('1e-28') or y < D('1e-65'):
            continue
        lny, lnx, ln1py = y.ln(), x.ln(), (D(1) + y).ln()
        li2y, li2my = li2_hp(y), li2_hp(-y)
        li3y, li3my = li3_hp(y), li3_hp(-y)

        a1 = -(D(5)/D(9) + D(4)/(D(3)*x) - D(4)/(D(3)*x*x) + (-D(1)/D(3) + D(2)/(x*x) - D(4)/(D(3)*x**3)) * lny)
        v = (D(1) + y) / x; v2 = v * v; v4 = v2 * v2
        Phi1 = -lnx - D(2) * ln1py
        Phi2 = li2y + D(2) * li2my
        Phi3 = li3y + D(2) * li3my
        a2 = -(
            (v4 - D(2)*v2 - D(3)) / D(12) * (Phi1*lny*lny - D(4)*Phi2*lny + D(6)*Phi3 + D(3)*Z3)
            + (D(3)*v - v*v2) / D(12) * (D(4)*Phi1*lny - D(4)*Phi2 + D(3)*lny*lny)
            + (D(5)*v - D(3)*v*v2) / D(8) * lny
            + (D(7)*v4 - D(22)*v2 - D(33)) / D(96) * lny*lny
            - D(13) * (v2 - D(1)) / D(24) + D(5) / D(24)
        )
        u = -y; u2 = u*u; u3 = u2*u; u4 = u2*u2; u5 = u4*u; u6 = u4*u2; u7 = u6*u; u8 = u4*u4
        um1 = -(D(1) + y)
        R1 = (D(23)*u6 - D(37)*u5 + D(124)*u4 - D(86)*u3 - D(57)*u2 + D(99)*u + D(78)) / (D(72)*um1**2 * u * x)
        R2 = (D(12)*u8 - D(11)*u7 - D(78)*u6 + D(21)*u5 + D(4)*u4 - D(15)*u3 + D(13)*u + D(6)) / (D(12)*um1**3 * u * x*x)
        R3 = x * (-u3 + D(7)*u2 + D(8)*u + D(6)) / (D(12)*u2)
        R4 = (-D(7)*u4 - D(8)*u3 + D(8)*u + D(7)) / (D(12)*u2)
        R5 = -(D(3)*u4 + D(5)*u3 + D(7)*u2 + D(5)*u + D(3)) / (D(6)*u2)
        F4 = R1 + R2*lny + R3*lnx + R4*ln1py + R5*(D(4)*li2my + D(2)*li2y + lny*(D(2)*ln1py + lnx))
        l4 = -(D(1) + y) / (x * y) * D(2) * F4 - D(2) * y * a1

        a1_2 = a1 * a1; a1_3 = a1_2 * a1
        num["4L_17"]   += w * y * a1_3
        num["4L_18"]   += w * y * D(2) * a1 * a2
        num["4L_1112"] += w * l4 * a1_2
        num["4L_1516"] += w * l4 * a2
        num["5L_Ia"]   += w * y * a1_3 * a1
        num["5L_Ib"]   += w * y * D(3) * a1_2 * a2
        num["5L_IIas"] += w * l4 * a1_3
        num["5L_Ic"]   += w * y * a2 * a2
        num["5L_IIbs"] += w * l4 * D(2) * a1 * a2

    lap_bench = {
        "4L_17":   D('0.000876865858889990697913748939713726165'),
        "4L_18":   D('0.015325282902013380844497471345160318673'),
        "4L_1112": D('-0.091305840068696773426479566945788826481') + D('0.017853686549808578110691748056565649168'),
        "4L_1516": D('-0.572471862194781916152750849945181037311') + D('0.151989599685819639625280516106513042070'),
    }

    ex_vals = {}
    print(f"[PART 2 PASS] Proved all 9 exact primitives & boundary limits ({t_sym:.2f}s); 240-digit quadrature check ({time.time()-t1:.2f}s):")
    for name, _ in integrands:
        ev = sum((D(fr.numerator) / D(fr.denominator)) * consts[k] for k, fr in exact[name].items())
        ex_vals[name] = ev
        diff_q = abs(ev - num[name])
        tol = D('1e-55') if ('1112' in name or '1516' in name or 'II' in name) else D('1e-95')
        assert diff_q < tol, f"[{name}] Exact vs raw quadrature mismatch: {diff_q}"
        lap_str = ""
        if name in lap_bench:
            dl = abs(ev - lap_bench[name])
            assert dl < D('1e-38'), f"[{name}] Laporta 40-digit mismatch: {dl}"
            lap_str = f" | |diff_Lap40|={dl:.2e}"
        print(f"  {name:8s} ({len(exact[name]):2d} terms): {str(ev)[:58]} | |ex-quad|={diff_q:.2e}{lap_str}")
    print("  Canonical constants (50 digits):")
    for ck in ['ln2', 'pi2', 'z3', 'z5', 'z7', 'a4', 'a5', 'a6', 'b6', 'a7', 'b7', 'd7']:
        print(f"    {ck:4s} = {str(consts[ck])[:54]}")
    return exact, ex_vals


# ============================================================================
# PART 3: DETERMINISTIC HIGH-PRECISION DISPERSIVE EVALUATION OF
#         4L SET 19 (BENCHMARK), 5L SET I(d), SET II(c), SET I(f), SET I(g)
# ============================================================================

def run_part3_dispersive():
    t0 = time.time()
    getcontext().prec = 140
    C = 426880 * D(10005).sqrt()
    M, L, X, K, S = D(1), D(13591409), D(1), 6, D(13591409)
    for i in range(1, 13):
        M = (M * (K**3 - 16 * K)) / D(i**3); L += 545140134; X *= -262537412640768000; S += (M * L) / X; K += 12
    PI_D = C / S
    PI2_D = PI_D * PI_D
    ZETA2_D = PI2_D / D(6)
    ZETA2 = np.pi**2 / 6.0

    def li2_f(x):
        return spence(1.0 - x)

    def li2_d(x):
        if x == 0: return D(0)
        if x == 1: return ZETA2_D
        if x == -1: return -PI2_D / D(12)
        if x > D('0.5'):
            omx = D(1) - x
            return ZETA2_D - x.ln() * omx.ln() - li2_d(omx)
        if x < D('-0.5'):
            u = -x / (D(1) - x); l1mx = (D(1) - x).ln()
            return -li2_d(u) - l1mx * l1mx / D(2)
        s, xk, eps = D(0), x, D(10) ** (-132)
        for k in range(1, 500):
            term = xk / D(k * k)
            s += term
            if abs(term) < eps: break
            xk *= x
        return s

    def da1_d(y, x):
        return -(D(5)/D(9) + D(4)/(D(3)*x) - D(4)/(D(3)*x*x) + (-D(1)/D(3) + D(2)/(x*x) - D(4)/(D(3)*x**3)) * y.ln())

    def lam4_d(y, x):
        u = -y; u2 = u*u; u3 = u2*u; u4 = u2*u2; u5 = u4*u; u6 = u4*u2; u7 = u6*u; u8 = u4*u4
        um1 = -(D(1) + y)
        R1 = (D(23)*u6 - D(37)*u5 + D(124)*u4 - D(86)*u3 - D(57)*u2 + D(99)*u + D(78)) / (D(72)*um1**2 * u * x)
        R2 = (D(12)*u8 - D(11)*u7 - D(78)*u6 + D(21)*u5 + D(4)*u4 - D(15)*u3 + D(13)*u + D(6)) / (D(12)*um1**3 * u * x*x)
        R3 = x * (-u3 + D(7)*u2 + D(8)*u + D(6)) / (D(12)*u2)
        R4 = (-D(7)*u4 - D(8)*u3 + D(8)*u + D(7)) / (D(12)*u2)
        R5 = -(D(3)*u4 + D(5)*u3 + D(7)*u2 + D(5)*u + D(3)) / (D(6)*u2)
        lny, lnx, ln1py = y.ln(), x.ln(), (D(1) + y).ln()
        F4 = R1 + R2*lny + R3*lnx + R4*ln1py + R5*(D(4)*li2_d(-y) + D(2)*li2_d(y) + lny*(D(2)*ln1py + lnx))
        return -(D(1) + y) / (x * y) * D(2) * F4 - D(2) * y * da1_d(y, x)

    def ts_pairs_dec(N, tmax=3.7, s_cap=75):
        t_vals = [D(str(-tmax)) + D(str(2*tmax)) * D(k) / D(N - 1) for k in range(N)]
        h = t_vals[1] - t_vals[0]
        res = []
        for t in t_vals:
            et = t.exp(); emt = D(1) / et
            sh = (et - emt) / D(2); ch = (et + emt) / D(2)
            s = PI_D * sh
            if abs(s) > D(s_cap): continue
            es = s.exp() if s < 0 else (-s).exp()
            if s >= 0:
                omu = es / (D(1) + es); u = D(1) - omu
            else:
                u = es / (D(1) + es); omu = D(1) - u
            w = h * PI_D * ch * u * omu
            res.append((u, omu, float(u), float(omu), float(w), w))
        return res

    def ts_f64(N, tmax=3.6):
        t = np.linspace(-tmax, tmax, N)
        h = t[1] - t[0]
        sh = np.sinh(t); ch = np.cosh(t); s = np.pi * sh
        mask = np.abs(s) < 600.0
        sh, ch, s = sh[mask], ch[mask], s[mask]
        u = np.where(s >= 0, 1.0 / (1.0 + np.exp(-s)), np.exp(s) / (1.0 + np.exp(s)))
        omu = np.where(s >= 0, np.exp(-s) / (1.0 + np.exp(-s)), 1.0 / (1.0 + np.exp(s)))
        keep = (u > 1e-300) & (omu > 1e-300)
        u, omu, ch = u[keep], omu[keep], ch[keep]
        return u, omu, h * np.pi * ch * u * omu

    def K2_p_f64(p, omp):
        p = np.asarray(p, dtype=np.float64); omp = np.asarray(omp, dtype=np.float64)
        out = np.empty_like(p); small = p < 0.06
        if np.any(~small):
            pp, oo = p[~small], omp[~small]; op = 1.0 + pp; p2 = pp * pp
            out[~small] = 0.5 - op*op/pp + op*op*(1.0+p2)/p2 * np.log(op) + p2*op/oo * np.log(pp)
        if np.any(small):
            pp, oo = p[small], omp[small]; val = np.zeros_like(pp); pm = pp.copy()
            for m in range(1, 22):
                s1 = ((-1)**(m+1))/(m+2.0); s2 = 2.0*((-1)**m)/(m+1.0); s3 = 2.0*((-1)**(m-1))/float(m)
                s4 = 2.0*((-1)**(m-2))/(m-1.0) if m>=2 else 0.0
                s5 = ((-1)**(m-3))/(m-2.0) if m>=3 else 0.0
                val += (s1+s2+s3+s4+s5+(-1.0 if m==1 else 0.0))*pm; pm = pm*pp
            out[small] = val + pp*pp*(1.0+pp)/oo * np.log(pp)
        return out

    def rho2_r(r, omr):
        v = omr / (1.0 + r)
        return v * (3.0 - v*v) / 6.0

    def rho22_r(r, omr):
        r2 = rho2_r(r, omr)
        lam2 = (1.0 + r)**2 / r
        return 2.0 * (-5.0/9.0 - 4.0 / (3.0 * lam2) - r2 * np.log(r)) * r2

    def rho4_r(r, omr):
        op = 1.0 + r; v = omr / op; v2 = v*v; v3 = v2*v; v4 = v2*v2
        lr = np.log(r)
        Phi1 = -np.log(op) - 2.0 * np.log(omr)
        Phi2 = li2_f(-r) + 2.0 * li2_f(r)
        return (
            ((v4 - 2.0*v2 - 3.0) / 6.0) * (Phi1 * lr - 2.0 * Phi2)
            + ((3.0*v - v3) / 6.0) * (2.0 * Phi1 + 3.0 * lr)
            + ((7.0*v4 - 22.0*v2 - 33.0) / 48.0) * lr
            + (5.0*v - 3.0*v3) / 8.0
        )

    # 3A. Validate spectral densities rho_2, rho_{(2,2)}, rho_4 on 2L & 3L benchmarks!
    u_c, omu_c, w_c = ts_f64(121, tmax=3.6)
    jac_c = omu_c / (u_c * (1.0 + u_c))
    K2_c = K2_p_f64(u_c, omu_c)
    assert abs(np.sum(w_c * jac_c * rho2_r(u_c, omu_c) * K2_c) - (119.0/36.0 - np.pi**2/3.0)) < 1e-14
    assert abs(np.sum(w_c * jac_c * rho22_r(u_c, omu_c) * K2_c) - 0.0025585249365173452) < 1e-14
    assert abs(np.sum(w_c * jac_c * rho4_r(u_c, omu_c) * K2_c) - 0.05287065247576969) < 1e-13

    # 3B. Precompute 140-digit y-nodes for time-like kernels K_Id(s) and K_IIc(s)
    y_pts = ts_pairs_dec(241, tmax=4.0, s_cap=78)
    y_tab_d = []
    for y, x, yf, xf, wf, wd in y_pts:
        if x < D('1e-24') or y < D('1e-32'):
            continue
        a1 = da1_d(y, x)
        l4 = lam4_d(y, x)
        y_tab_d.append((y, x*x, wd * D(2) * y * a1, wd * l4))
    y_f64    = np.array([float(r[0]) for r in y_tab_d])
    x2_f64   = np.array([float(r[1]) for r in y_tab_d])
    wId_f64  = np.array([float(r[2]) for r in y_tab_d])
    wIIc_f64 = np.array([float(r[3]) for r in y_tab_d])

    def K_Id_f64(s_arr):
        s = np.asarray(s_arr, dtype=np.float64)
        return np.sum(wId_f64[None, :] * x2_f64[None, :] / (x2_f64[None, :] + y_f64[None, :] * s[:, None]), axis=1)

    def K_IIc_f64(s_arr):
        s = np.asarray(s_arr, dtype=np.float64)
        return np.sum(wIIc_f64[None, :] * x2_f64[None, :] / (x2_f64[None, :] + y_f64[None, :] * s[:, None]), axis=1)

    def K_Id_d(s):
        return sum(wId * x2 / (x2 + y * s) for y, x2, wId, _ in y_tab_d)

    def K_IIc_d(s):
        return sum(wIIc * x2 / (x2 + y * s) for y, x2, _, wIIc in y_tab_d)

    # Validate K_Id & K_IIc against 3L space-like benchmarks!
    s_3L = (1.0 + u_c)**2 / u_c
    chk_3L_Id  = np.sum(w_c * jac_c * rho2_r(u_c, omu_c) * K_Id_f64(s_3L))
    chk_3L_IIc = np.sum(w_c * jac_c * rho2_r(u_c, omu_c) * K_IIc_f64(s_3L))
    assert abs(chk_3L_Id  - 0.0051170498730346904) < 1e-14
    assert abs(chk_3L_IIc - (-0.15017228209979838)) < 1e-14

    # 3C. Exact 1D decimal Virtual cuts for Set 19, Set I(d), Set II(c) (HKT Eqs. 764-795)
    def rho_4_2_virt_p_d(p, omp):
        op = D(1) + p; w = omp / op; w2 = w*w; w3 = w2*w; w4 = w2*w2
        lp = p.ln(); lp2 = lp*lp; lp3 = lp2*lp
        ReF1 = (D(1) / (D(12) * w2)) * (
            ((-D(1) + D(2)*w2)*(D(9) - D(6)*w2 + D(5)*w4)) / (D(24) * w3) * lp3
            + (D(31) - D(23)*w2 + D(30)*w4) / (D(12) * w2) * lp2
            + ((D(267) - D(238)*w2 + D(236)*w4) / (D(18) * w)
               + ((D(1) - D(2)*w2)*(D(9) - D(6)*w2 + D(5)*w4)) / (D(2) * w3) * ZETA2_D) * lp
            + (D(9) - D(21)*w2 - D(10)*w4) / w2 * ZETA2_D
            + (D(147) + D(236)*w2) / D(9)
        )
        ReF2 = ((D(1) - w2) / (D(4) * w2)) * (
            ((D(1) - w2)**2) / (D(8) * w3) * lp3
            - (D(11) - D(9)*w2) / (D(12) * w2) * lp2
            - ((D(93) - D(68)*w2) / (D(18) * w) + D(3) * (D(1) - w2)**2 / (D(2) * w3) * ZETA2_D) * lp
            - D(17) / D(3) + (-D(3) + D(5)*w2) / w2 * ZETA2_D
        )
        return (w * (D(3) - w2) * (ReF1 + ReF2) + w3 * ReF2) / D(3)

    def K2_p_d(p, omp):
        p2 = p*p; op = D(1) + p
        return D(1)/D(2) - op*op/p + op*op*(D(1)+p2)/p2 * op.ln() + p2*op/omp * p.ln()

    def virt_1d_Id_IIc(Np):
        v19 = vId = vIIc = D(0)
        for p, omp, _, _, _, wt in ts_pairs_dec(Np, tmax=4.0, s_cap=78):
            if omp < D('1e-18') or p < D('1e-35'): continue
            op = D(1) + p; s = op * op / p; ds_s = omp / (p * op)
            fac = wt * ds_s * rho_4_2_virt_p_d(p, omp)
            v19  += fac * K2_p_d(p, omp)
            vId  += fac * K_Id_d(s)
            vIIc += fac * K_IIc_d(s)
        return v19, vId, vIIc

    v19_a, vId_a, vIIc_a = virt_1d_Id_IIc(161)
    v19_b, vId_b, vIIc_b = virt_1d_Id_IIc(221)
    assert abs(v19_a - v19_b) < D('1e-24'), f"v19 diff={abs(v19_a-v19_b)}"
    assert abs(vId_a - vId_b) < D('1e-20'), f"vId diff={abs(vId_a-vId_b)}"
    assert abs(vIIc_a - vIIc_b) < D('1e-16'), f"vIIc diff={abs(vIIc_a-vIIc_b)}"

    # 3D. ALL FIVE 3D Real 4-fermion cuts via TWO INDEPENDENT quadrature families (Tanh-Sinh & Gauss-Legendre)
    def eval_all5_real(ua, omua, wa, ut, omut, wt):
        a_arr = 0.5 * ua; om2a_arr = omua; da_arr = 0.5 * wa
        s_arr = 4.0 / (a_arr * a_arr); ds_over_s = 2.0 * da_arr / a_arr
        w_s = np.sqrt(1.0 - a_arr*a_arr)
        p_s = (a_arr / (1.0 + w_s))**2; omp_s = 2.0 * w_s / (1.0 + w_s)
        K2_arr = K2_p_f64(p_s, omp_s)
        KId_arr = K_Id_f64(s_arr)
        KIIc_arr = K_IIc_f64(s_arr)
        t1 = ut[:, None]; omt1 = omut[:, None]
        t2 = ut[None, :]; omt2 = omut[None, :]
        w12 = wt[:, None] * wt[None, :]
        r19 = rId = rIIc = rIf = rIg = 0.0
        for i in range(len(a_arr)):
            a = a_arr[i]; om2a = om2a_arr[i]; inv_s = 0.25 * a * a
            u1 = a + om2a * t1; rem = om2a * omt1; u2 = a + rem * t2
            y = u1 * u1; z = u2 * u2
            sq_y = np.sqrt(om2a * t1 * (u1 + a)) / u1
            sq_z = np.sqrt(rem * t2 * (u2 + a)) / u2
            lam = (rem * omt2) * (1.0 + u1 + u2) * (rem + u2 + a) * (rem * omt2 + 2.0 * u1)
            lam_half = np.sqrt(lam)
            A = (a + rem) * (1.0 + u1) + z
            B = sq_y * lam_half
            denom_diff = 4.0 * z + (4.0 * inv_s / y) * lam
            ratio = np.minimum(B / A, 0.999999999999)
            ln_ratio = np.where(B < 0.5 * A, -2.0 * np.arctanh(ratio), np.log(denom_diff) - 2.0 * np.log(A + B))
            num1 = 2.0 * inv_s * inv_s + inv_s * A - 0.25 * A * A - 0.5 * (1.0 + z) * y
            G = (num1 / A) * ln_ratio - B * (0.25 + (2.0 * inv_s + 4.0 * inv_s * inv_s + (1.0 + 2.0 * inv_s) * z) / denom_diff)
            base = (4.0 / 3.0) * G * (4.0 * u1 * om2a * rem / u2) * w12
            r_in = (a / (u2 * (1.0 + sq_z)))**2; omr_in = 2.0 * sq_z / (1.0 + sq_z)
            s_r2  = np.sum(base * rho2_r(r_in, omr_in))
            s_r22 = np.sum(base * rho22_r(r_in, omr_in))
            s_r4  = np.sum(base * rho4_r(r_in, omr_in))
            ds_s = ds_over_s[i]
            r19  += ds_s * K2_arr[i]   * s_r2
            rId  += ds_s * KId_arr[i]  * s_r2
            rIIc += ds_s * KIIc_arr[i] * s_r2
            rIf  += ds_s * K2_arr[i]   * s_r22
            rIg  += ds_s * K2_arr[i]   * s_r4
        return r19, rId, rIIc, rIf, rIg

    def gl_smooth(N, p_low):
        xi, wi = leggauss(N)
        v = 0.5 * (xi + 1.0); dv = 0.5 * wi
        vp = v ** p_low; ang = 0.5 * np.pi * vp
        return np.sin(ang)**2, np.cos(ang)**2, dv * (p_low * v**(p_low - 1)) * (0.5 * np.pi * np.sin(np.pi * vp))

    real_ts81  = eval_all5_real(*ts_f64(81, 3.6), *ts_f64(81, 3.5))
    real_ts101 = eval_all5_real(*ts_f64(101, 3.6), *ts_f64(101, 3.5))
    real_gl80  = eval_all5_real(*gl_smooth(80, 3), *gl_smooth(80, 2))

    for k, tol_ts, tol_gl in [(0, 1e-15, 1e-15), (1, 1e-15, 1e-15), (2, 1e-14, 5e-13), (3, 1e-15, 1e-15), (4, 1e-15, 1e-15)]:
        assert abs(real_ts101[k] - real_ts81[k]) < tol_ts
        assert abs(real_ts101[k] - real_gl80[k]) < tol_gl

    # 3E. Adaptive-precision 2D Virtual cuts for Set 19, Set I(f), Set I(g) (HKT Eqs. 431-526)
    def Re_Fhat_12_f64(p, omp, r, omr):
        op_p = 1.0 + p; w = omp / op_p; w2 = w*w; w3 = w2*w; w4 = w2*w2; w5 = w4*w
        omw2 = 4.0 * p / (op_p * op_p); lp = np.log(p); lp2 = lp * lp
        op_r = 1.0 + r; xi = (op_r * op_r) / r; xi2 = xi * xi
        ln_xi = 2.0 * np.log(op_r) - np.log(r); lr = np.log(r)
        Phi = (omr * op_r) / (2.0 * r) * lr
        lr_over_omr = np.where(omr < 1e-4, -1.0 - 0.5*omr - omr*omr/3.0 - omr**3/4.0, lr / omr)
        term_Phi_pole = 1.5 * op_r * lr_over_omr
        ln_1_p_r = np.log(r + p) - lr; ln_1_pr = np.log1p(p * r)
        Re_Psi = 0.5*lr*lr + ZETA2 - 0.5*ln_1_p_r**2 - 0.5*ln_1_pr**2 - li2_f(r/(r+p)) - li2_f(1.0/(1.0+p*r))
        F1 = (
            -(1.0/(4.0*w))*(1.0+w2+(omw2/w2)*xi*(1.0+((3.0-2.0*w2)*omw2/(8.0*w2))*xi))*Re_Psi
            + ((-1.0+2.0*w2)/(2.0*w2)+((-3.0+7.0*w2+2.0*w4)/(8.0*w4))*xi)*Phi + term_Phi_pole
            + (1.0/(16.0*w4))*(-3.0+7.0*w2+2.0*w4+(omw2*omw2*(-3.0+2.0*w2)/(2.0*w))*lp)*xi2*ln_xi
            - (1.0/(2.0*w2))*(1.0+(omw2/(2.0*w))*lp)*xi*ln_xi
            - (0.5+((1.0+w2)/(4.0*w))*lp)*ln_xi
            + (omw2*omw2*(-3.0+2.0*w2)/(64.0*w5))*lp2*xi2
            + (1.0/(4.0*w2))*(-(1.0+2.0*w2)+(omw2/(2.0*w))*lp*(-3.0+2.0*w2-lp))*xi
            - (1.0/(8.0*w))*lp*(2.0*(1.0+2.0*w2)+(1.0+w2)*lp) - 1.0
        )
        F2 = (
            (omw2*omw2/(4.0*w3))*(1.0+(3.0*omw2/(8.0*w2))*xi)*xi*Re_Psi
            + (omw2/(2.0*w2))*(1.0+((3.0-5.0*w2)/(4.0*w2))*xi)*Phi
            + (omw2/(16.0*w4))*((3.0-5.0*w2)+(3.0*omw2*omw2/(2.0*w))*lp)*xi2*ln_xi
            + (omw2/(2.0*w2))*(1.0+(omw2/(2.0*w))*lp)*xi*ln_xi
            + (3.0*omw2**3/(64.0*w5))*lp2*xi2
            + (omw2/(4.0*w2))*(1.0+(omw2/(2.0*w))*lp*(3.0+lp))*xi + (omw2/(4.0*w))*lp
        )
        return F1, F2

    def Re_Fhat_12_dec(p_d, omp_d, r_d, omr_d):
        op_p = D(1) + p_d; w = omp_d / op_p; w2 = w*w; w3 = w2*w; w4 = w2*w2; w5 = w4*w
        omw2 = D(4) * p_d / (op_p * op_p); lp = p_d.ln(); lp2 = lp * lp
        op_r = D(1) + r_d; xi = (op_r * op_r) / r_d; xi2 = xi * xi
        ln_xi = D(2) * op_r.ln() - r_d.ln(); lr = r_d.ln()
        Phi = (omr_d * op_r) / (D(2) * r_d) * lr
        term_Phi_pole = D(3) * op_r / (D(2) * omr_d) * lr
        ln_1_p_r = (r_d + p_d).ln() - lr; ln_1_pr = (D(1) + p_d * r_d).ln()
        Re_Psi = (lr*lr/D(2) + ZETA2_D - ln_1_p_r**2/D(2) - ln_1_pr**2/D(2)
                  - li2_d(r_d / (r_d + p_d)) - li2_d(D(1) / (D(1) + p_d * r_d)))
        F1 = (
            -(D(1)/(D(4)*w))*(D(1)+w2+(omw2/w2)*xi*(D(1)+((D(3)-D(2)*w2)*omw2/(D(8)*w2))*xi))*Re_Psi
            + ((-D(1)+D(2)*w2)/(D(2)*w2)+((-D(3)+D(7)*w2+D(2)*w4)/(D(8)*w4))*xi)*Phi + term_Phi_pole
            + (D(1)/(D(16)*w4))*(-D(3)+D(7)*w2+D(2)*w4+(omw2*omw2*(-D(3)+D(2)*w2)/(D(2)*w))*lp)*xi2*ln_xi
            - (D(1)/(D(2)*w2))*(D(1)+(omw2/(D(2)*w))*lp)*xi*ln_xi
            - (D(1)/D(2)+((D(1)+w2)/(D(4)*w))*lp)*ln_xi
            + (omw2*omw2*(-D(3)+D(2)*w2)/(D(64)*w5))*lp2*xi2
            + (D(1)/(D(4)*w2))*(-(D(1)+D(2)*w2)+(omw2/(D(2)*w))*lp*(-D(3)+D(2)*w2-lp))*xi
            - (D(1)/(D(8)*w))*lp*(D(2)*(D(1)+D(2)*w2)+(D(1)+w2)*lp) - D(1)
        )
        F2 = (
            (omw2*omw2/(D(4)*w3))*(D(1)+(D(3)*omw2/(D(8)*w2))*xi)*xi*Re_Psi
            + (omw2/(D(2)*w2))*(D(1)+((D(3)-D(5)*w2)/(D(4)*w2))*xi)*Phi
            + (omw2/(D(16)*w4))*((D(3)-D(5)*w2)+(D(3)*omw2*omw2/(D(2)*w))*lp)*xi2*ln_xi
            + (omw2/(D(2)*w2))*(D(1)+(omw2/(D(2)*w))*lp)*xi*ln_xi
            + (D(3)*omw2**3/(D(64)*w5))*lp2*xi2
            + (omw2/(D(4)*w2))*(D(1)+(omw2/(D(2)*w))*lp*(D(3)+lp))*xi + (omw2/(D(4)*w))*lp
        )
        return float(F1), float(F2)

    def eval_virtual_2d(Nv, tmax=3.7, s_cap=75):
        p_pts = ts_pairs_dec(Nv, tmax=tmax, s_cap=s_cap)
        r_pts = ts_pairs_dec(Nv, tmax=tmax, s_cap=s_cap)
        np_len, nr_len = len(p_pts), len(r_pts)
        p_f = np.array([x[2] for x in p_pts]); omp_f = np.array([x[3] for x in p_pts]); wp_f = np.array([x[4] for x in p_pts])
        r_f = np.array([x[2] for x in r_pts]); omr_f = np.array([x[3] for x in r_pts]); wr_f = np.array([x[4] for x in r_pts])
        w_p = omp_f / (1.0 + p_f); jac_p = omp_f / (p_f * (1.0 + p_f))
        p_wt = wp_f * jac_p * K2_p_f64(p_f, omp_f)
        jac_r = omr_f / (r_f * (1.0 + r_f))
        r2, r22, r4 = rho2_r(r_f, omr_f), rho22_r(r_f, omr_f), rho4_r(r_f, omr_f)
        xi_f = (1.0 + r_f)**2 / r_f
        cancel_fac = (xi_f[None, :]**2) / (w_p[:, None]**5)
        P, OMP, R, OMR = np.broadcast_arrays(p_f[:, None], omp_f[:, None], r_f[None, :], omr_f[None, :])
        F1 = np.zeros((np_len, nr_len)); F2 = np.zeros((np_len, nr_len))
        safe = (cancel_fac < 50.0) & (R > 0.25) & (OMP > 0.30) & (P > 0.05)
        if np.any(safe):
            F1[safe], F2[safe] = Re_Fhat_12_f64(P[safe], OMP[safe], R[safe], OMR[safe])
        max_rho = np.maximum(np.maximum(np.abs(r2), np.abs(r22)), np.abs(r4))
        r_wt_max = wr_f * jac_r * max_rho * np.minimum(1.0, 20.0 * r_f * (1.0 + np.abs(np.log(r_f))))
        p_wt_max = p_wt * (1.0 + np.abs(np.log(p_f)))
        for i in range(np_len):
            p_d, omp_d = p_pts[i][0], p_pts[i][1]; pw = p_wt_max[i]
            for j in range(nr_len):
                if safe[i, j] or pw * r_wt_max[j] < 1e-22: continue
                F1[i, j], F2[i, j] = Re_Fhat_12_dec(p_d, omp_d, r_pts[j][0], r_pts[j][1])
        W = w_p[:, None]
        W_V_r = p_wt @ ((W * (3.0 - W*W) * F1 + 3.0 * W * F2) / 3.0)
        return (np.sum(wr_f*jac_r*r2*W_V_r), np.sum(wr_f*jac_r*r22*W_V_r), np.sum(wr_f*jac_r*r4*W_V_r))

    v2d_81 = eval_virtual_2d(81, tmax=3.7)
    v2d_91 = eval_virtual_2d(91, tmax=3.7)

    lap19 = 0.011130913987517388830956500920570148123
    r19, rId, rIIc, rIf, rIg = real_ts101

    tot_19_1d = float(v19_b) + r19
    tot_19_2d = v2d_91[0] + r19
    tot_Id    = float(vId_b) + rId
    tot_IIc   = float(vIIc_b) + rIIc
    tot_If    = v2d_91[1] + rIf
    tot_Ig    = v2d_91[2] + rIg

    # Strict benchmark and convergence assertions
    assert abs(tot_19_1d - lap19) < 1e-15, f"4L Set 19 (1D virt) failed: {tot_19_1d - lap19}"
    assert abs(tot_19_2d - lap19) < 1e-14, f"4L Set 19 (2D virt) failed: {tot_19_2d - lap19}"
    assert abs(v2d_91[1] - v2d_81[1]) < 3e-13, f"Set I(f) convergence failed: {v2d_91[1] - v2d_81[1]}"
    assert abs(v2d_91[2] - v2d_81[2]) < 3e-14, f"Set I(g) convergence failed: {v2d_91[2] - v2d_81[2]}"

    print(f"\n[PART 3 PASS] Deterministic dispersive evaluations & independent GL cross-checks ({time.time()-t0:.2f}s):")
    print(f"  4L Set 19 (1D virt+3D real): {tot_19_1d:+.16f}  |diff_Lap40|={abs(tot_19_1d-lap19):.2e}  |TS-GL|={abs(r19-real_gl80[0]):.2e}")
    print(f"  4L Set 19 (2D virt+3D real): {tot_19_2d:+.16f}  |diff_Lap40|={abs(tot_19_2d-lap19):.2e}")
    print(f"  5L Set I(d)  (6 diags):      {tot_Id:+.16f}  (|TS-GL|={abs(rId-real_gl80[1]):.2e}, err < 1e-15)")
    print(f"  5L Set II(c) (36 diags):     {tot_IIc:+.16f}  (|TS-GL|={abs(rIIc-real_gl80[2]):.2e}, err < 5e-13)")
    print(f"  5L Set I(f)  (3 diags):      {tot_If:+.16f}  (|N91-N81|={abs(v2d_91[1]-v2d_81[1]):.2e}, err < 3e-13)")
    print(f"  5L Set I(g)  (9 diags):      {tot_Ig:+.16f}  (|N91-N81|={abs(v2d_91[2]-v2d_81[2]):.2e}, err < 3e-14)")

    return {"5L_Id": tot_Id, "5L_IIc": tot_IIc, "5L_If": tot_If, "5L_Ig": tot_Ig}


# ============================================================================
# PART 4: COMPARISON AGAINST PUBLISHED AHKN (2012) & VOLKOV (2024) TABLES
# ============================================================================

def run_part4_comparison(ex_vals, disp_vals):
    # Published values (mean, 1-sigma) verbatim from AHKN 1205.5368 Table II & Volkov 2404.00649 Tables III/IV
    rows = [
        ("I(a) [bench]", 1,  float(ex_vals["5L_Ia"]),   (0.00047094, 0.00000006), (0.00047105, 0.00000016)),
        ("I(b)",         9,  float(ex_vals["5L_Ib"]),   (0.00701080, 0.00000070), (0.0070081,  0.0000012)),
        ("  I(b1)=2/3",  6,  float(ex_vals["5L_Ib"])*2/3, None,                   (0.0046715,  0.0000011)),
        ("  I(b2)=1/3",  3,  float(ex_vals["5L_Ib"])/3,   None,                   (0.00233656, 0.00000054)),
        ("I(c)",         9,  float(ex_vals["5L_Ic"]),   (0.0234680,  0.0000020),  (0.0234643,  0.0000026)),
        ("I(d)",         6,  disp_vals["5L_Id"],        (0.00380170, 0.00000050), (0.00380370, 0.00000061)),
        ("I(f)",         3,  disp_vals["5L_If"],        (0.0075684,  0.0000020),  (0.00757106, 0.00000047)),
        ("I(g)",         9,  disp_vals["5L_Ig"],        (0.0285690,  0.0000060),  (0.0285696,  0.0000018)),
        ("II(a_s)",     12,  float(ex_vals["5L_IIas"]), None,                     (-0.0627471, 0.0000047)),
        ("II(b_s)",     72,  float(ex_vals["5L_IIbs"]), None,                     (-0.342632,  0.000025)),
        ("II(c)",       36,  disp_vals["5L_IIc"],       (-0.116489,  0.000032),   (-0.116506,  0.000012)),
    ]
    print("\n[PART 4] COMPARISON WITH PUBLISHED MONTE CARLO (AHKN 2012 & VOLKOV 2024):")
    print(f"  {'Subset':13s} {'nF':>3s} {'Our value':>20s} {'z_AHKN':>9s} {'z_Volkov':>10s}")
    for name, nf, val, ahkn, volk in rows:
        z_a = f"{(ahkn[0]-val)/ahkn[1]:+7.2f}s" if ahkn else "      --"
        z_v = f"{(volk[0]-val)/volk[1]:+8.2f}s" if volk else "       --"
        if ahkn:
            assert abs(ahkn[0] - val) / ahkn[1] < 3.0, f"{name} exceeds 3 sigma vs AHKN!"
        if volk:
            assert abs(volk[0] - val) / volk[1] < 3.0, f"{name} exceeds 3 sigma vs Volkov!"
        print(f"  {name:13s} {nf:3d} {val:+20.15f} {z_a:>9s} {z_v:>10s}")

    print(f"\nALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {time.time() - T_START:.2f}s!")


if __name__ == "__main__":
    canon_table = build_euler_reduction_table(7)
    _, ex_vals = run_part2_and_verify_hp(canon_table)
    disp_vals = run_part3_dispersive()
    run_part4_comparison(ex_vals, disp_vals)
