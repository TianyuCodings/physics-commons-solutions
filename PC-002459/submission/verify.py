#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-002459 (PC-2459):
Complete fifth post-Newtonian gravitational-wave phase for compact binaries.

Uses Python 3 standard library + numpy + scipy ONLY, no network access.
Performs exact rational symbolic arithmetic (fractions.Fraction) over the
algebraic basis {nu, pi, gE, ln2, ln3, Lx/Lv/Lt, a6nu2, dF5_nu, dF5_ln}
to derive and cross-check every closed-form formula, term-by-term comparison
with Blumlein-Maier-Marquard-Schafer (arXiv:2110.13822 Eqs. 47, 81, 83) and
Porto-Riva (arXiv:2604.09545v3), gauge-invariance identity, exact agreement
with Chatziioannou-Poisson-Yunes (arXiv:1608.02899 Eqs. 40, 41, 42, 43, 45,
47, 49), exact algebraic reconciliation with Hegade K. R.-Ripley-Yunes
(arXiv:2407.02584 Eqs. 3c & 55) for nu = 0 and general nu (incorporating
gravitomagnetic absorption, Vines-Flanagan arXiv:1009.4919 frame precession,
fixed-Omega energy derivatives, and secular mass/spin evolution), three-way
horizon-absorption proof, numerical ODE verification, and LIGO/ET/LISA GW
cycle budget reported in SOLUTION.md.
"""
from fractions import Fraction
from collections import defaultdict
import math
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq


# ==============================================================================
# 0. Exact Rational Multivariate Polynomial & Truncated Power Series Engine
# ==============================================================================
class Poly:
    __slots__ = ("terms",)

    def __init__(self, terms=None):
        self.terms = {}
        if terms:
            for k, v in terms.items():
                v = Fraction(v)
                if v != 0:
                    self.terms[k] = v

    @staticmethod
    def const(c):
        return Poly({(): Fraction(c)})

    @staticmethod
    def var(name):
        return Poly({((name, 1),): Fraction(1)})

    def __add__(self, other):
        if not isinstance(other, Poly):
            other = Poly.const(other)
        out = dict(self.terms)
        for k, v in other.terms.items():
            nv = out.get(k, Fraction(0)) + v
            if nv == 0:
                out.pop(k, None)
            else:
                out[k] = nv
        return Poly(out)

    __radd__ = __add__

    def __neg__(self):
        return Poly({k: -v for k, v in self.terms.items()})

    def __sub__(self, other):
        if not isinstance(other, Poly):
            other = Poly.const(other)
        return self + (-other)

    def __rsub__(self, other):
        return Poly.const(other) - self

    def __mul__(self, other):
        if not isinstance(other, Poly):
            other = Poly.const(other)
        out = defaultdict(Fraction)
        for k1, v1 in self.terms.items():
            for k2, v2 in other.terms.items():
                d = dict(k1)
                for s, e in k2:
                    d[s] = d.get(s, 0) + e
                mk = tuple(sorted((s, e) for s, e in d.items() if e != 0))
                out[mk] += v1 * v2
        return Poly(out)

    __rmul__ = __mul__

    def __truediv__(self, other):
        if isinstance(other, (int, Fraction)):
            return self * Poly.const(Fraction(1) / Fraction(other))
        raise TypeError("Division only by rational scalar")

    def __pow__(self, n):
        assert isinstance(n, int) and n >= 0
        res = Poly.const(1)
        base = self
        while n:
            if n & 1:
                res = res * base
            base = base * base
            n >>= 1
        return res

    def __eq__(self, other):
        if not isinstance(other, Poly):
            other = Poly.const(other)
        return self.terms == other.terms

    def subs(self, mapping):
        res = Poly()
        for k, v in self.terms.items():
            term = Poly.const(v)
            for s, e in k:
                if s in mapping:
                    val = mapping[s]
                    if not isinstance(val, Poly):
                        val = Poly.const(val)
                    term = term * (val ** e)
                else:
                    term = term * Poly({((s, e),): Fraction(1)})
            res = res + term
        return res

    def diff_var(self, name):
        out = {}
        for k, v in self.terms.items():
            d = dict(k)
            if name in d:
                e = d[name]
                if e == 1:
                    del d[name]
                else:
                    d[name] = e - 1
                mk = tuple(sorted(d.items()))
                out[mk] = out.get(mk, Fraction(0)) + v * e
        return Poly(out)

    def collect_var(self, name):
        out = defaultdict(Poly)
        for k, v in self.terms.items():
            d = dict(k)
            e = d.pop(name, 0)
            mk = tuple(sorted(d.items()))
            out[e] = out[e] + Poly({mk: v})
        return dict(out)

    def eval_float(self, vals):
        s = 0.0
        for k, v in self.terms.items():
            t = float(v)
            for name, e in k:
                t *= vals[name] ** e
            s += t
        return s

    def __repr__(self):
        if not self.terms:
            return "0"
        parts = []
        for k in sorted(self.terms.keys(), key=lambda x: (len(x), x)):
            v = self.terms[k]
            s = str(v)
            if k:
                mon = "*".join(f"{name}^{e}" if e > 1 else name for name, e in k)
                parts.append(f"({s})*{mon}")
            else:
                parts.append(s)
        return " + ".join(parts)


class Series:
    def __init__(self, coeffs, max_deg):
        self.max_deg = max_deg
        self.c = {}
        for k, v in coeffs.items():
            if k <= max_deg:
                v = v if isinstance(v, Poly) else Poly.const(v)
                if v.terms:
                    self.c[k] = v

    @staticmethod
    def const(p, max_deg):
        return Series({0: p}, max_deg)

    def __add__(self, other):
        md = min(self.max_deg, other.max_deg)
        out = defaultdict(Poly)
        for k, v in self.c.items():
            if k <= md:
                out[k] = out[k] + v
        for k, v in other.c.items():
            if k <= md:
                out[k] = out[k] + v
        return Series(out, md)

    def __sub__(self, other):
        return self + other.scale(-1)

    def scale(self, s):
        sp = s if isinstance(s, Poly) else Poly.const(s)
        return Series({k: v * sp for k, v in self.c.items()}, self.max_deg)

    def __mul__(self, other):
        if not isinstance(other, Series):
            return self.scale(other)
        md = min(self.max_deg, other.max_deg)
        out = defaultdict(Poly)
        for k1, v1 in self.c.items():
            for k2, v2 in other.c.items():
                if k1 + k2 <= md:
                    out[k1 + k2] = out[k1 + k2] + v1 * v2
        return Series(out, md)

    def shift(self, n):
        return Series({k + n: v for k, v in self.c.items()}, self.max_deg + n)

    def coeff(self, k):
        return self.c.get(k, Poly())

    def inv(self):
        c0 = self.coeff(0)
        assert list(c0.terms.keys()) == [()], f"Non-scalar leading term: {c0}"
        a0 = c0.terms[()]
        eps = Series({k: v / a0 for k, v in self.c.items() if k > 0}, self.max_deg)
        res = Series.const(Fraction(1), self.max_deg)
        pw = Series.const(Fraction(1), self.max_deg)
        for n in range(1, self.max_deg + 1):
            pw = pw * eps
            res = res + pw.scale((-1) ** n)
        return res.scale(Fraction(1) / a0)

    def rpow(self, alpha):
        assert self.coeff(0) == Poly.const(1), f"Leading term not 1: {self.coeff(0)}"
        alpha = Fraction(alpha)
        eps = Series({k: v for k, v in self.c.items() if k > 0}, self.max_deg)
        res = Series.const(1, self.max_deg)
        pw = Series.const(1, self.max_deg)
        binom = Fraction(1)
        for n in range(1, self.max_deg + 1):
            binom = binom * (alpha - (n - 1)) / n
            pw = pw * eps
            res = res + pw.scale(binom)
        return res

    def log1p(self):
        assert self.coeff(0) == Poly.const(1)
        eps = Series({k: v for k, v in self.c.items() if k > 0}, self.max_deg)
        res = Series({}, self.max_deg)
        pw = Series.const(1, self.max_deg)
        for n in range(1, self.max_deg + 1):
            pw = pw * eps
            res = res + pw.scale(Fraction((-1) ** (n - 1), n))
        return res

    def diff_with_log(self, log_sym):
        out = {}
        for k, v in self.c.items():
            dv = v * Poly.const(k) + v.diff_var(log_sym)
            if dv.terms:
                out[k - 1] = dv
        return Series(out, self.max_deg - 1)


def solve_linear_Q(mat, rhs):
    """Exact Gaussian elimination over Q."""
    m, n = len(mat), len(mat[0])
    A = [row[:] + [rhs[i]] for i, row in enumerate(mat)]
    pivots = []
    r = 0
    for c in range(n):
        piv = next((i for i in range(r, m) if A[i][c] != 0), None)
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(n + 1)]
        pivots.append((r, c))
        r += 1
    for i in range(r, m):
        assert A[i][n] == 0, f"Inconsistent linear system at row {i}: {A[i][n]}"
    sol = [Fraction(0)] * n
    for ri, ci in pivots:
        sol[ci] = A[ri][n]
    return sol, len(pivots)


# Global symbolic variables
nu = Poly.var("nu")
pi = Poly.var("pi")
gE = Poly.var("gE")
ln2 = Poly.var("ln2")
ln3 = Poly.var("ln3")
Lu = Poly.var("Lu")
Lx = Poly.var("Lx")
Lv = Poly.var("Lv")
Lt = Poly.var("Lt")
a6nu2 = Poly.var("a6nu2")
dF5_nu = Poly.var("dF5_nu")
dF5_ln = Poly.var("dF5_ln")
X1 = Poly.var("X1")
X2 = Poly.const(1) - X1
nu_X = X1 * X2
Del_X = X1 - X2


def to_nu(p_X1):
    assert p_X1.subs({"X1": Poly.const(1) - X1}) == p_X1, f"Not symmetric: {p_X1}"
    rem = p_X1
    out = Poly()
    while rem.terms:
        by_x = rem.collect_var("X1")
        md = max(by_x.keys())
        if md == 0:
            out = out + by_x[0]
            break
        assert md % 2 == 0
        k = md // 2
        c_k = by_x[md] * Poly.const((-1) ** k)
        out = out + c_k * (nu ** k)
        rem = rem - c_k * (nu_X ** k)
    return out


# ==============================================================================
# 1. COMPLETE 5PN CIRCULAR BINDING ENERGY E(x), j(x) VS BMMS (2110.13822),
#    & IN-IN NON-HAMILTONIAN ANALYSIS (2604.09545v3)
# ==============================================================================
def verify_5pn_binding_energy():
    print("=" * 78)
    print("SECTION 1: 5PN CIRCULAR E(x), j(x) VS BMMS (2110.13822) & IN-IN DYNAMICS")
    print("=" * 78)

    # EOB circular potential A(u) = A_loc(u) + A_nonloc(u) from Bini-Damour-Geralico (2003.11891 Tables IV & VII)
    a4 = (Fraction(94, 3) - Fraction(41, 32) * pi**2) * nu
    a5_loc = ((Fraction(2275, 512) * pi**2 - Fraction(4237, 60)) * nu
              + (Fraction(41, 32) * pi**2 - Fraction(221, 6)) * nu**2)
    a5_nl = (Fraction(128, 5) * gE + Fraction(256, 5) * ln2 + Fraction(64, 5) * Lu) * nu
    a6_loc = (Fraction(-1026301, 1575) + Fraction(246367, 3072) * pi**2) * nu + a6nu2 * nu**2 + 4 * nu**3
    a6_nl = (
        (Fraction(-128, 5) - Fraction(14008, 105) * gE - Fraction(31736, 105) * ln2
         + Fraction(243, 7) * ln3 - Fraction(7004, 105) * Lu) * nu
        + (Fraction(64, 5) - Fraction(288, 5) * gE + Fraction(928, 35) * ln2
           - Fraction(972, 7) * ln3 - Fraction(144, 5) * Lu) * nu**2
    )

    A = Series({0: Poly.const(1), 1: Poly.const(-2), 2: Poly.const(0), 3: 2 * nu,
                4: a4, 5: a5_loc + a5_nl, 6: a6_loc + a6_nl}, 7)
    Ap = A.diff_with_log("Lu")
    uAp = Ap.shift(1)
    num_j2 = Series(Ap.scale(Fraction(-1, 2)).c, 5)
    den_j2 = Series((A + uAp.scale(Fraction(1, 2))).c, 5)
    J2_reg = num_j2 * den_j2.inv()
    one_plus_j2u2 = Series.const(1, 6) + J2_reg.shift(1)
    Heff2 = Series(A.c, 6) * one_plus_j2u2
    Heff = Heff2.rpow(Fraction(1, 2))
    Hhat2 = Series.const(1, 6) + (Heff - Series.const(1, 6)).scale(2 * nu)
    Hhat = Hhat2.rpow(Fraction(1, 2))

    # Verify exact circular-orbit frequency identity (M*Omega)^2 = u^3 * (-A'(u)/2) / Hhat^2
    Om2_direct = (Series(A.c, 5) * Series(A.c, 5) * J2_reg) * (Series(Hhat2.c, 5) * Series(Heff2.c, 5)).inv()
    Om2_simple = num_j2 * Series(Hhat2.c, 5).inv()
    for k in range(6):
        assert Om2_direct.coeff(k) == Om2_simple.coeff(k)

    x_over_u = Om2_simple.rpow(Fraction(1, 3))
    x_of_u = x_over_u.shift(1)

    def eval_at_u(S, u_ser, log_u_ser, max_deg):
        res = Series({}, max_deg)
        u_pow = Series.const(1, max_deg)
        for k in range(max_deg + 1):
            if k > 0:
                u_pow = u_pow * u_ser
            ck = S.coeff(k)
            if not ck.terms:
                continue
            by_L = ck.collect_var("Lu")
            ck_ser = Series({}, max_deg)
            for e, p in by_L.items():
                lp = Series.const(1, max_deg)
                for _ in range(e):
                    lp = lp * log_u_ser
                ck_ser = ck_ser + lp.scale(p)
            res = res + ck_ser * u_pow
        return res

    u_over_x = Series.const(1, 5)
    for _ in range(7):
        u_ser = u_over_x.shift(1)
        log_u_ser = Series.const(Lx, 5) + u_over_x.log1p()
        u_over_x = eval_at_u(x_over_u, u_ser, log_u_ser, 5).inv()

    u_ser = u_over_x.shift(1)
    log_u_ser = Series.const(Lx, 6) + Series(u_over_x.log1p().c, 6)
    x_chk = eval_at_u(x_of_u, u_ser, log_u_ser, 6)
    assert x_chk.coeff(1) == Poly.const(1)
    for k in [0, 2, 3, 4, 5, 6]:
        assert x_chk.coeff(k) == Poly()

    Hhat_x = eval_at_u(Hhat, u_ser, log_u_ser, 6)
    e_coeffs = {}
    for pn in range(6):
        by_nu = Hhat_x.coeff(pn + 1).collect_var("nu")
        assert 0 not in by_nu
        ek = Poly()
        for p, coeff in by_nu.items():
            ek = ek + (coeff * Poly.const(-2)) * (nu ** (p - 1))
        e_coeffs[pn] = ek

    # Also derive j(x) = x^{-1/2} sum_{n=0}^5 j_n(nu, ln x) x^n directly from EOB
    # and verify the exact conservative circular First Law: d(E/mu)/dx == x^{3/2} dj/dx
    J2_reg_x = eval_at_u(J2_reg, u_ser, log_u_ser, 5)
    j_x_factor = (J2_reg_x * u_over_x.inv()).rpow(Fraction(1, 2))
    j_coeffs = {pn: j_x_factor.coeff(pn) for pn in range(6)}
    for pn in range(6):
        lhs = Fraction(-1, 2) * (e_coeffs[pn] * Poly.const(pn + 1) + e_coeffs[pn].diff_var("Lx"))
        rhs = j_coeffs[pn] * Poly.const(Fraction(2 * pn - 1, 2)) + j_coeffs[pn].diff_var("Lx")
        assert lhs == rhs, f"Conservative circular First Law failed at {pn}PN"
    print("[PASS] Conservative circular First Law d(E/mu)/dx == x^{3/2} dj/dx verified identically 0PN-5PN.")

    # Cross-check 1: 0PN-4PN E(x) vs Blanchet et al. (2304.11185 Eq. 3)
    ref_E = {
        0: Poly.const(1),
        1: Fraction(-3, 4) - Fraction(1, 12) * nu,
        2: Fraction(-27, 8) + Fraction(19, 8) * nu - Fraction(1, 24) * nu**2,
        3: Fraction(-675, 64) + (Fraction(34445, 576) - Fraction(205, 96) * pi**2) * nu
           - Fraction(155, 96) * nu**2 - Fraction(35, 5184) * nu**3,
        4: Fraction(-3969, 128)
           + (Fraction(-123671, 5760) + Fraction(9037, 1536) * pi**2 + Fraction(896, 15) * gE
              + Fraction(448, 15) * (4 * ln2 + Lx)) * nu
           + (Fraction(-498449, 3456) + Fraction(3157, 576) * pi**2) * nu**2
           + Fraction(301, 1728) * nu**3 + Fraction(77, 31104) * nu**4,
    }
    for pn in range(5):
        assert e_coeffs[pn] == ref_E[pn], f"E(x) mismatch at {pn}PN"
    print("[PASS] 0PN-4PN E(x) matches Blanchet et al. (2304.11185 Eq. 3) identically.")

    # Cross-check 2: 5PN nu^0 vs Schwarzschild (1 - 2x)/sqrt(1 - 3x) - 1
    E_schw = (Series({0: Poly.const(1), 1: Poly.const(-2)}, 6)
              * Series({0: Poly.const(1), 1: Poly.const(-3)}, 6).rpow(Fraction(-1, 2))
              - Series.const(1, 6))
    assert e_coeffs[5].collect_var("nu")[0] == E_schw.coeff(6) * Poly.const(-2) == Poly.const(Fraction(-45927, 512))
    print("[PASS] 5PN nu^0 E(x) = -45927/512 matches Schwarzschild geodesic energy identically.")

    # Cross-check 3: 5PN ln(x) vs Blanchet-Foffa-Larrouturou-Sturani (1912.12359 Sec. IV)
    assert e_coeffs[5].collect_var("Lx")[1] == Fraction(-4988, 35) * nu + Fraction(-656, 5) * nu**2
    print("[PASS] 5PN ln(x) in E(x) = (-4988/35 nu - 656/5 nu^2) matches 1912.12359 Sec. IV identically.")

    # Cross-check 4: Exact Lagrange-inversion check of 5PN nu^5 = +1/512
    b5 = Fraction(3, 2) * Fraction(1, 2) * Fraction(-1, 2) * Fraction(-3, 2) * Fraction(-5, 2) / Fraction(120)
    assert e_coeffs[5].collect_var("nu")[5] == Poly.const(-2 * (Fraction(-1, 12) * b5 * (-1) ** 5)) == Poly.const(Fraction(1, 512))
    print("[PASS] 5PN nu^5 E(x) = +1/512 verified via exact Lagrange inversion.")

    # Cross-check 5: Exact term-by-term comparison with Blumlein, Maier, Marquard & Schafer
    # (arXiv:2110.13822, Nucl. Phys. B 983, 115900 (2022), Eqs. 47, 81, and 83)
    a6_BMMS = Fraction(-1749043, 1575) + Fraction(25911, 256) * pi**2  # 2110.13822 Eq. (47)
    j_BMMS_eq83 = {
        0: Poly.const(1),
        1: Fraction(1, 6) * (9 + nu),
        2: Fraction(1, 24) * (81 - 57 * nu + nu**2),
        3: (Fraction(135, 16) + Fraction(1, 144) * (-6889 + 246 * pi**2) * nu
            + Fraction(31, 24) * nu**2 + Fraction(7, 1296) * nu**3),
        4: (Fraction(2835, 128)
            + (Fraction(98869, 5760) - Fraction(128, 3) * gE - Fraction(6455, 1536) * pi**2
               - Fraction(256, 3) * ln2 - Fraction(64, 3) * Lx) * nu
            + Fraction(5, 3456) * (71207 - 2706 * pi**2) * nu**2
            - Fraction(215, 1728) * nu**3 - Fraction(55, 31104) * nu**4),
        5: (Fraction(15309, 256)
            + (Fraction(59112343, 44800) + Fraction(19952, 105) * gE - Fraction(126779, 768) * pi**2
               + Fraction(47344, 105) * ln2 - Fraction(486, 7) * ln3 + Fraction(9976, 105) * Lx) * nu
            + (Fraction(99980267, 50400) + Fraction(2624, 15) * gE - Fraction(289595, 1536) * pi**2
               + Fraction(6976, 105) * ln2 + Fraction(1944, 7) * ln3 + Fraction(1312, 15) * Lx) * nu**2
            + Fraction(1, 256) * (-25189 + 902 * pi**2) * nu**3
            - Fraction(55, 768) * nu**4 - Fraction(1, 768) * nu**5),
    }
    for pn in range(6):
        assert j_coeffs[pn].subs({"a6nu2": a6_BMMS}) == j_BMMS_eq83[pn], f"BMMS Eq. 83 mismatch at {pn}PN"

    # Also verify BMMS Eq. (81) local circular binding energy E^{circ,h}(j)/(mu c^2) through 5PN
    A_loc_BMMS = Series({0: Poly.const(1), 1: Poly.const(-2), 2: Poly.const(0), 3: 2 * nu,
                         4: a4, 5: a5_loc, 6: a6_loc.subs({"a6nu2": a6_BMMS})}, 7)
    Ap_l = A_loc_BMMS.diff_with_log("Lu")
    J2_l = Series(Ap_l.scale(Fraction(-1, 2)).c, 5) * Series((A_loc_BMMS + Ap_l.shift(1).scale(Fraction(1, 2))).c, 5).inv()
    Heff_l = (Series(A_loc_BMMS.c, 6) * (Series.const(1, 6) + J2_l.shift(1))).rpow(Fraction(1, 2))
    Hhat_l = (Series.const(1, 6) + (Heff_l - Series.const(1, 6)).scale(2 * nu)).rpow(Fraction(1, 2))
    y_over_u = J2_l.inv()  # (1/j^2) / u
    u_over_y = Series.const(1, 5)
    for _ in range(7):
        u_over_y = eval_at_u(y_over_u, u_over_y.shift(1), Series({}, 5), 5).inv()
    H_of_y = eval_at_u(Hhat_l, u_over_y.shift(1), Series({}, 6), 6)
    ref_BMMS_eq81 = {
        1: Poly.const(Fraction(-1, 2)),
        2: Fraction(-9, 8) - Fraction(1, 8) * nu,
        3: Fraction(-81, 16) + Fraction(7, 16) * nu - Fraction(1, 16) * nu**2,
        4: (Fraction(-3861, 128) + (Fraction(8833, 384) - Fraction(41, 64) * pi**2) * nu
            + Fraction(5, 64) * nu**2 - Fraction(5, 128) * nu**3),
        5: (Fraction(-53703, 256) + (Fraction(989911, 3840) - Fraction(6581, 1024) * pi**2) * nu
            + (Fraction(-8875, 768) + Fraction(41, 128) * pi**2) * nu**2
            + Fraction(3, 128) * nu**3 - Fraction(7, 256) * nu**4),
        6: (Fraction(-1648269, 1024) + (Fraction(3747183493, 1612800) - Fraction(31547, 1536) * pi**2) * nu
            + (Fraction(-400240439, 403200) + Fraction(132979, 2048) * pi**2) * nu**2
            + (Fraction(-3769, 3072) + Fraction(41, 512) * pi**2) * nu**3
            + Fraction(5, 1024) * nu**4 - Fraction(21, 1024) * nu**5),
    }
    for k in range(1, 7):
        by_nu = H_of_y.coeff(k).collect_var("nu")
        ek_j = sum((coeff * (nu ** (p - 1)) for p, coeff in by_nu.items()), Poly())
        assert ek_j == ref_BMMS_eq81[k], f"BMMS Eq. 81 mismatch at j^(-{2*k})"
    print("[PASS] Term-by-term match against Blumlein et al. (2110.13822 Eqs. 81 & 83) with a6_BMMS (Eq. 47): DIFF = 0 across 0PN-5PN.")

    # Porto & Riva (2604.09545v3 Secs. 4.3 & 6, Eqs. 4.49 & 6.8, anc-5PNFull.m) PB/Feynman and gamma-3 values for a_6^{nu^2}
    a6_PB = Fraction(-1718599, 1575) + Fraction(25911, 256) * pi**2
    a6_g3 = Fraction(-742757, 700) + (Fraction(25911, 256) - Fraction(907, 400)) * pi**2
    assert a6_g3 == Fraction(-742757, 700) + Fraction(633263, 6400) * pi**2
    e5_BMMS = e_coeffs[5].subs({"a6nu2": a6_BMMS})
    e5_PB = e_coeffs[5].subs({"a6nu2": a6_PB})
    e5_g3 = e_coeffs[5].subs({"a6nu2": a6_g3})
    j5_PB = j_coeffs[5].subs({"a6nu2": a6_PB})
    j5_g3 = j_coeffs[5].subs({"a6nu2": a6_g3})

    assert e5_BMMS.collect_var("nu")[2] == (
        Fraction(-300675521, 100800) + Fraction(289595, 1024) * pi**2
        - Fraction(1312, 5) * gE - Fraction(3488, 35) * ln2 - Fraction(2916, 7) * ln3 - Fraction(656, 5) * Lx
    )
    assert e5_PB.collect_var("nu")[2] == (
        Fraction(-294830273, 100800) + Fraction(289595, 1024) * pi**2
        - Fraction(1312, 5) * gE - Fraction(3488, 35) * ln2 - Fraction(2916, 7) * ln3 - Fraction(656, 5) * Lx
    )
    assert e5_g3.collect_var("nu")[2] == (
        Fraction(-285730289, 100800) + Fraction(7065731, 25600) * pi**2
        - Fraction(1312, 5) * gE - Fraction(3488, 35) * ln2 - Fraction(2916, 7) * ln3 - Fraction(656, 5) * Lx
    )
    assert (e5_g3 - e5_PB).collect_var("nu")[2] == Fraction(189583, 2100) - Fraction(2721, 400) * pi**2

    # Pinpoint exact analytical differences relative to BMMS (2110.13822 Eq. 83)
    assert a6_PB - a6_BMMS == Poly.const(Fraction(10148, 525))
    assert e5_PB - e5_BMMS == Fraction(10148, 175) * nu**2
    assert j5_PB - j_BMMS_eq83[5] == Fraction(-20296, 525) * nu**2
    assert j5_PB.collect_var("nu")[2] == (
        Fraction(98031851, 50400) - Fraction(289595, 1536) * pi**2
        + Fraction(2624, 15) * gE + Fraction(6976, 105) * ln2 + Fraction(1944, 7) * ln3 + Fraction(1312, 15) * Lx
    )
    assert a6_g3 - a6_BMMS == Fraction(311359, 6300) - Fraction(907, 400) * pi**2
    assert e5_g3 - e5_BMMS == (Fraction(311359, 2100) - Fraction(2721, 400) * pi**2) * nu**2
    assert j5_g3 - j_BMMS_eq83[5] == (Fraction(-311359, 3150) + Fraction(907, 200) * pi**2) * nu**2
    assert j5_g3.collect_var("nu")[2] == (
        Fraction(94998523, 50400) - Fraction(7065731, 38400) * pi**2
        + Fraction(2624, 15) * gE + Fraction(6976, 105) * ln2 + Fraction(1944, 7) * ln3 + Fraction(1312, 15) * Lx
    )
    print(f"[PASS] Exact BMMS -> Porto-Riva PB shift: Delta a6^nu2 = +10148/525, Delta e5 = +(10148/175)*nu^2, Delta j5 = -(20296/525)*nu^2.")
    print(f"[PASS] Exact BMMS -> Porto-Riva g3 shift: Delta a6^nu2 = +311359/6300 - (907/400)*pi^2, Delta e5 = (311359/2100 - 2721/400*pi^2)*nu^2.")

    print("\nExact 5PN circular binding energy e_5(nu) [E = -(M nu x / 2) sum e_n x^n]:")
    for p in range(6):
        print(f"  nu^{p} (general): {e_coeffs[5].collect_var('nu')[p]}")
    print(f"  nu^2 (BMMS 2110.13822): {e5_BMMS.collect_var('nu')[2]}")
    print(f"  nu^2 (PB 2604.09545):   {e5_PB.collect_var('nu')[2]}")
    print(f"  nu^2 (g3 2604.09545):   {e5_g3.collect_var('nu')[2]}")
    print(f"  nu^2 (PB - BMMS):       {(e5_PB - e5_BMMS).collect_var('nu')[2]}")
    print(f"  nu^2 (g3 - PB):         {(e5_g3 - e5_PB).collect_var('nu')[2]}")

    # Gauge-invariant non-Hamiltonian in-in circular energy & angular momentum from 2604.09545v3 Sec. 4.2 & anc-5PNFull.m
    E_FT = (Fraction(-1, 30), Fraction(31, 60), Fraction(23, 20))
    L_FT = (Fraction(7, 10), Fraction(46, 15))
    a_FT = (Fraction(5, 6), Fraction(-49, 20), Fraction(289, 30), Fraction(-23, 3), Fraction(184, 15))

    E_M = (Fraction(7, 27), Fraction(-55, 42), Fraction(-1219, 630))
    L_M = (Fraction(-178, 105), Fraction(-1403, 315))
    a_M = (Fraction(-67, 63), Fraction(1951, 630), Fraction(-5476, 315), Fraction(1058, 105), Fraction(-5612, 315))

    E_RR2 = (Fraction(118, 225), Fraction(643, 225), Fraction(3889, 225))
    L_RR2 = (Fraction(38, 5), Fraction(836, 45))
    a_RR2 = (Fraction(1994, 225), Fraction(1861, 225), Fraction(3382, 45), Fraction(-388, 75), Fraction(3344, 45))

    E_RRRR = (Fraction(-412, 525), Fraction(526, 175), Fraction(-2, 5))
    L_RRRR = (Fraction(-964, 525), Fraction(176, 15))
    a_RRRR = (Fraction(228, 175), Fraction(-6, 7), Fraction(100, 7), Fraction(-728, 15), Fraction(704, 15))

    # Verify -d(delta E)/dt == v . delta a identically for each isotropic sector AND total
    for Ep, ap in [(E_FT, a_FT), (E_M, a_M), (E_RR2, a_RR2), (E_RRRR, a_RRRR)]:
        assert 6 * Ep[0] + 2 * Ep[1] == ap[0]
        assert 5 * Ep[1] + 4 * Ep[2] == ap[1] + ap[2]
        assert 4 * Ep[2] == ap[3] + ap[4]

    E_iso_tot = tuple(sum(x) for x in zip(E_FT, E_M, E_RR2, E_RRRR))
    a_iso_tot = tuple(sum(x) for x in zip(a_FT, a_M, a_RR2, a_RRRR))
    assert E_iso_tot == (Fraction(-13, 378), Fraction(6389, 1260), Fraction(33809, 2100))
    assert a_iso_tot == (Fraction(6259, 630), Fraction(50783, 6300), Fraction(3431, 42), Fraction(-8977, 175), Fraction(12148, 105))

    # Solve -dE/dt == v . a_bh and -dL/dt == (r x a_bh) in background harmonic gauge (anc-5PNFull.m lines 40, 43, 46)
    def neg_dt_over_vn(a, m, k):
        out = {}
        def add(A_, M_, K_, c_):
            if c_ != 0:
                out[(A_, M_, K_)] = out.get((A_, M_, K_), Fraction(0)) + c_
        add(a + 1, m, k, Fraction(a))
        if m > 0:
            add(a + 2, m - 1, k, Fraction(2 * m))
        if k > 0:
            add(a + 2, m, k - 1, Fraction(2 * k))
            add(a + 1, m + 1, k - 1, Fraction(-2 * k))
            add(a + 1, m, k, Fraction(2 * k))
        return out

    monE = [(a, m, 6 - a - m) for a in [6, 5, 4, 3] for m in range(6 - a, -1, -1)]
    monTE = [(A_, M_, 7 - A_ - M_) for A_ in [7, 6, 5, 4] for M_ in range(7 - A_, -1, -1)]
    matE = [[Fraction(0)] * len(monE) for _ in monTE]
    tE_idx = {t: i for i, t in enumerate(monTE)}
    for j, (a, m, k) in enumerate(monE):
        for t, c in neg_dt_over_vn(a, m, k).items():
            matE[tE_idx[t]][j] = c

    monL = [(a, m, 5 - a - m) for a in [5, 4, 3] for m in range(5 - a, -1, -1)]
    monTL = [(A_, M_, 6 - A_ - M_) for A_ in [6, 5, 4] for M_ in range(6 - A_, -1, -1)]
    matL = [[Fraction(0)] * len(monL) for _ in monTL]
    tL_idx = {t: i for i, t in enumerate(monTL)}
    for j, (a, m, k) in enumerate(monL):
        for t, c in neg_dt_over_vn(a, m, k).items():
            matL[tL_idx[t]][j] = c

    bh_data = [
        ("FT",
         {(6,1,0): Fraction(88,15), (6,0,1): Fraction(1592,15), (5,2,0): Fraction(-188,5), (5,1,1): Fraction(-652,5),
          (5,0,2): Fraction(504), (4,3,0): Fraction(36), (4,2,1): Fraction(-288), (4,1,2): Fraction(112), (4,0,3): Fraction(252)},
         {(6,0,0): Fraction(-112), (5,1,0): Fraction(280), (5,0,1): Fraction(-616),
          (4,2,0): Fraction(-84), (4,1,1): Fraction(588), (4,0,2): Fraction(-616)},
         E_FT, L_FT, a_FT, Fraction(352, 45), Fraction(448, 45)),
        ("M",
         {(7,0,0): Fraction(-824,63), (6,1,0): Fraction(-2704,105), (6,0,1): Fraction(-37684,315), (5,2,0): Fraction(11120,63),
          (5,1,1): Fraction(-127856,105), (5,0,2): Fraction(6816,7), (4,3,0): Fraction(-4968,35), (4,2,1): Fraction(2190),
          (4,1,2): Fraction(-5244), (4,0,3): Fraction(3222)},
         {(6,0,0): Fraction(524,105), (5,1,0): Fraction(42884,105), (5,0,1): Fraction(-3196,7),
          (4,2,0): Fraction(-19266,35), (4,1,1): Fraction(13548,7), (4,0,2): Fraction(-1422)},
         E_M, L_M, a_M, Fraction(-2090, 189), Fraction(-128, 9)),
        ("RR2",
         {(7,0,0): Fraction(1792,75), (6,1,0): Fraction(19904,225), (6,0,1): Fraction(44096,225), (5,2,0): Fraction(-124736,225),
          (5,1,1): Fraction(300064,75), (5,0,2): Fraction(-48544,15), (4,3,0): Fraction(2688,5), (4,2,1): Fraction(-39936,5),
          (4,1,2): Fraction(92624,5), (4,0,3): Fraction(-11088)},
         {(6,0,0): Fraction(-1664,25), (5,1,0): Fraction(-122944,75), (5,0,1): Fraction(7808,5),
          (4,2,0): Fraction(11808,5), (4,1,1): Fraction(-39184,5), (4,0,2): Fraction(5488)},
         E_RR2, L_RR2, a_RR2, Fraction(952, 75), Fraction(4096, 225)),
    ]

    for name, nt, vt, Ep, Lp, ap, exp_E, exp_L in bh_data:
        va = dict(nt)
        for (A_, M_, K_), c in vt.items():
            va[(A_, M_ + 1, K_)] = va.get((A_, M_ + 1, K_), Fraction(0)) + c
        solE, rankE = solve_linear_Q(matE, [va.get(t, Fraction(0)) for t in monTE])
        solL, rankL = solve_linear_Q(matL, [vt.get(t, Fraction(0)) for t in monTL])
        assert rankE == 10 and rankL == 6
        da_bh = sum(c for (A_, M_, K_), c in nt.items() if K_ == 0)
        dE_bh = sum(solE[j] for j, (a, m, k) in enumerate(monE) if k == 0) - Fraction(2, 3) * da_bh
        dL_bh = sum(solL[j] for j, (a, m, k) in enumerate(monL) if k == 0) - Fraction(2, 3) * da_bh
        da_iso = ap[0] + ap[1] + ap[3]
        dE_iso = sum(Ep) - Fraction(2, 3) * da_iso
        dL_iso = sum(Lp) - Fraction(2, 3) * da_iso
        assert dE_bh == dE_iso == exp_E
        assert dL_bh == dL_iso == exp_L

    dE_RRRR = sum(E_RRRR) - Fraction(2, 3) * (a_RRRR[0] + a_RRRR[1] + a_RRRR[3])
    dL_RRRR = sum(L_RRRR) - Fraction(2, 3) * (a_RRRR[0] + a_RRRR[1] + a_RRRR[3])
    assert dE_RRRR == Fraction(10672, 315) and dL_RRRR == Fraction(1888, 45)

    dE_inin_tot = Fraction(352, 45) + Fraction(-2090, 189) + Fraction(952, 75) + dE_RRRR
    dL_inin_tot = Fraction(448, 45) + Fraction(-128, 9) + Fraction(4096, 225) + dL_RRRR
    assert dE_inin_tot == Fraction(204766, 4725)
    assert dL_inin_tot == Fraction(4192, 75)
    first_law_defect = 6 * dE_inin_tot - Fraction(9, 2) * dL_inin_tot
    assert first_law_defect == Fraction(13388, 1575)

    # Compare against PB Hamiltonian delta H_(iso) (2604.09545v3 Sec. 4.2, Eq. 4.45)
    dH_PB_circ = Fraction(-2973, 350) + Fraction(-7931, 450) + Fraction(5758, 3150)
    assert dH_PB_circ == Fraction(-38258, 1575)
    dE_PB_FTM2RR = -3 * dH_PB_circ
    assert dE_PB_FTM2RR == Fraction(38258, 525)
    delta_e5_inin_minus_PB = -2 * (dE_inin_tot - dE_PB_FTM2RR)
    assert delta_e5_inin_minus_PB == Fraction(279112, 4725)
    print("[PASS] Verified gauge invariance (harmonic == isotropic) of circular delta E and delta L for FT, M, RR2.")
    print(f"[PASS] Full in-in FT+M+2RR circular shifts: d(hatE)={dE_inin_tot}, d(hatL)={dL_inin_tot}, First-Law defect={first_law_defect}.")
    print(f"[PASS] In-in minus PB circular e_5 shift: Delta e_5 = +{delta_e5_inin_minus_PB} nu^2 (equiv Delta a6^nu2 = +{delta_e5_inin_minus_PB/3}).")

    # 2.5PN^2 quasi-circular radial inspiral energy (in Burke-Thorne/isotropic gauge aRRIso)
    vr = Fraction(-64, 5)
    aRR_r_coeff = -Fraction(8, 5) * (3 + 1 - Fraction(17, 3) - 3) * vr  # -(7168/75)
    dvr_dt_coeff = -3 * vr**2                                            # -(12288/25)
    dE_insp = Fraction(1, 2) * vr**2 - Fraction(2, 3) * (aRR_r_coeff - dvr_dt_coeff)
    assert dE_insp == Fraction(-8192, 45)
    print(f"[PASS] 2.5PN^2 quasi-circular radial-inspiral energy shift (isotropic gauge): {dE_insp} nu^2 x^6.")

    return e_coeffs, a6_BMMS, a6_PB, a6_g3, delta_e5_inin_minus_PB


# ==============================================================================
# 2. MASTER 5PN PHASING: psi(x), psi_22(x_22), Psi_SPA(v), x(tau), & 4PN EOB c_lm
# ==============================================================================
def verify_5pn_phasing(e_coeffs, a6_BMMS, a6_PB, a6_g3):
    print("\n" + "=" * 78)
    print("SECTION 2: MASTER 5PN PHASING (psi, psi_22, Psi_SPA, x(tau)) & 4PN EOB MODES")
    print("=" * 78)

    ep_coeffs = {}
    for n in range(6):
        en = e_coeffs[n]
        ep_coeffs[2 * n] = en * Poly.const(n + 1) + en.diff_var("Lx")
    ep_ser = Series(ep_coeffs, 10)

    # 0PN-4.5PN flux from Blanchet et al. (2304.11185 Eq. 4) + 5PN nu^0 from Fujita (1211.5535 App. A)
    F_coeffs = {
        0: Poly.const(1),
        2: Fraction(-1247, 336) - Fraction(35, 12) * nu,
        3: 4 * pi,
        4: Fraction(-44711, 9072) + Fraction(9271, 504) * nu + Fraction(65, 18) * nu**2,
        5: (Fraction(-8191, 672) - Fraction(583, 24) * nu) * pi,
        6: (Fraction(6643739519, 69854400) + Fraction(16, 3) * pi**2 - Fraction(1712, 105) * gE
            - Fraction(856, 105) * (4 * ln2 + Lx)
            + (Fraction(-134543, 7776) + Fraction(41, 48) * pi**2) * nu
            - Fraction(94403, 3024) * nu**2 - Fraction(775, 324) * nu**3),
        7: (Fraction(-16285, 504) + Fraction(214745, 1728) * nu + Fraction(193385, 3024) * nu**2) * pi,
        8: (Fraction(-323105549467, 3178375200) + Fraction(232597, 4410) * gE - Fraction(1369, 126) * pi**2
            + Fraction(39931, 294) * ln2 - Fraction(47385, 1568) * ln3 + Fraction(232597, 8820) * Lx
            + (Fraction(-1452202403629, 1466942400) + Fraction(41478, 245) * gE - Fraction(267127, 4608) * pi**2
               + Fraction(479062, 2205) * ln2 + Fraction(47385, 392) * ln3 + Fraction(20739, 245) * Lx) * nu
            + (Fraction(1607125, 6804) - Fraction(3157, 384) * pi**2) * nu**2
            + Fraction(6875, 504) * nu**3 + Fraction(5, 6) * nu**4),
        9: (Fraction(265978667519, 745113600) - Fraction(6848, 105) * gE - Fraction(3424, 105) * (4 * ln2 + Lx)
            + (Fraction(2062241, 22176) + Fraction(41, 12) * pi**2) * nu
            - Fraction(133112905, 290304) * nu**2 - Fraction(3719141, 38016) * nu**3) * pi,
        10: (Fraction(-2500861660823683, 2831932303200) + Fraction(916628467, 7858620) * gE
             - Fraction(83217611, 1122660) * ln2 - Fraction(424223, 6804) * pi**2
             + Fraction(47385, 196) * ln3 + Fraction(916628467, 15717240) * Lx
             + dF5_nu + dF5_ln * Lx),
    }
    F_ser = Series(F_coeffs, 10)
    Q_ser = ep_ser * F_ser.inv()

    # Integrate for time-domain psi(x)
    psi_coeffs = {}
    for k in range(11):
        by_L = Q_ser.coeff(k).collect_var("Lx")
        A = by_L.get(0, Poly())
        B = by_L.get(1, Poly())
        if k == 5:
            assert B == Poly()
            psi_coeffs[k] = A * Fraction(-5, 2) * Lx
        else:
            p1 = Fraction(k - 5, 2)
            psi_coeffs[k] = (A - B / p1 + B * Lx) * (Fraction(-5, 2) / p1)

    # Integrate for frequency-domain SPA phase Psi_SPA(v)
    spa_coeffs = {}
    for k in range(11):
        by_L = Q_ser.coeff(k).collect_var("Lx")
        A = by_L.get(0, Poly())
        B = by_L.get(1, Poly())
        fac = Fraction(20, 3)
        if k == 5:
            spa_coeffs[k] = fac * (-2 * A * Lv)
        elif k == 8:
            spa_coeffs[k] = fac * ((2 * A - Fraction(4, 3) * B) * Lv + 2 * B * Lv**2)
        else:
            r1 = Fraction(k - 8, 2)
            p1 = Fraction(k - 5, 2)
            spa_coeffs[k] = fac * ((A - B / r1 + 2 * B * Lv) / r1 - (A - B / p1 + 2 * B * Lv) / p1)

    # Cross-check 0PN-4.5PN psi(x) and Psi_SPA(v) vs Blanchet et al. (2304.11185 Eqs. 8 & 9)
    ref_psi = {
        0: Poly.const(1), 1: Poly(),
        2: Fraction(3715, 1008) + Fraction(55, 12) * nu,
        3: -10 * pi,
        4: Fraction(15293365, 1016064) + Fraction(27145, 1008) * nu + Fraction(3085, 144) * nu**2,
        5: (Fraction(38645, 1344) - Fraction(65, 16) * nu) * pi * Lx,
        6: (Fraction(12348611926451, 18776862720) - Fraction(160, 3) * pi**2 - Fraction(1712, 21) * gE
            - Fraction(856, 21) * (4 * ln2 + Lx)
            + (Fraction(-15737765635, 12192768) + Fraction(2255, 48) * pi**2) * nu
            + Fraction(76055, 6912) * nu**2 - Fraction(127825, 5184) * nu**3),
        7: (Fraction(77096675, 2032128) + Fraction(378515, 12096) * nu - Fraction(74045, 6048) * nu**2) * pi,
        8: (Fraction(2550713843998885153, 2214468081745920) - Fraction(9203, 126) * gE - Fraction(45245, 756) * pi**2
            - Fraction(252755, 2646) * ln2 - Fraction(78975, 1568) * ln3 - Fraction(9203, 252) * Lx
            + (Fraction(-680712846248317, 337983528960) - Fraction(488986, 1323) * gE + Fraction(109295, 1792) * pi**2
               - Fraction(1245514, 1323) * ln2 + Fraction(78975, 392) * ln3 - Fraction(244493, 1323) * Lx) * nu
            + (Fraction(7510073635, 24385536) - Fraction(11275, 1152) * pi**2) * nu**2
            + Fraction(1292395, 96768) * nu**3 - Fraction(5975, 768) * nu**4),
        9: (Fraction(-93098188434443, 150214901760) + Fraction(1712, 21) * gE + Fraction(80, 3) * pi**2
            + Fraction(856, 21) * (4 * ln2 + Lx)
            + (Fraction(1492917260735, 1072963584) - Fraction(2255, 48) * pi**2) * nu
            - Fraction(45293335, 1016064) * nu**2 - Fraction(10323755, 1596672) * nu**3) * pi,
    }
    ref_spa = {
        0: Poly.const(1), 1: Poly(),
        2: Fraction(3715, 756) + Fraction(55, 9) * nu,
        3: -16 * pi,
        4: Fraction(15293365, 508032) + Fraction(27145, 504) * nu + Fraction(3085, 72) * nu**2,
        5: (Fraction(38645, 252) - Fraction(65, 3) * nu) * pi * Lv,
        6: (Fraction(11583231236531, 4694215680) - Fraction(640, 3) * pi**2 - Fraction(6848, 21) * gE
            - Fraction(6848, 21) * (2 * ln2 + Lv)
            + (Fraction(-15737765635, 3048192) + Fraction(2255, 12) * pi**2) * nu
            + Fraction(76055, 1728) * nu**2 - Fraction(127825, 1296) * nu**3),
        7: (Fraction(77096675, 254016) + Fraction(378515, 1512) * nu - Fraction(74045, 756) * nu**2) * pi,
        8: ((Fraction(-2550713843998885153, 276808510218240) + Fraction(90490, 189) * pi**2 + Fraction(36812, 63) * gE
             + Fraction(1011020, 1323) * ln2 + Fraction(78975, 196) * ln3 + Fraction(18406, 63) * Lv
             + (Fraction(680712846248317, 42247941120) - Fraction(109295, 224) * pi**2 + Fraction(3911888, 1323) * gE
                + Fraction(9964112, 1323) * ln2 - Fraction(78975, 49) * ln3 + Fraction(1955944, 1323) * Lv) * nu
             + (Fraction(-7510073635, 3048192) + Fraction(11275, 144) * pi**2) * nu**2
             - Fraction(1292395, 12096) * nu**3 + Fraction(5975, 96) * nu**4) * Lv),
        9: (Fraction(105344279473163, 18776862720) - Fraction(640, 3) * pi**2 - Fraction(13696, 21) * gE
            - Fraction(13696, 21) * (2 * ln2 + Lv)
            + (Fraction(-1492917260735, 134120448) + Fraction(2255, 6) * pi**2) * nu
            + Fraction(45293335, 127008) * nu**2 + Fraction(10323755, 199584) * nu**3) * pi,
    }
    for k in range(10):
        assert psi_coeffs[k] == ref_psi[k], f"psi mismatch at {k/2}PN"
        assert spa_coeffs[k] == ref_spa[k], f"SPA mismatch at {k/2}PN"
    print("[PASS] 0PN-4.5PN psi(x) and Psi_SPA(v) match Blanchet et al. (2304.11185 Eqs. 8 & 9) identically.")

    # Verify exact 5PN identity: Psi_5^SPA(v) == -4 psi_5(x) - 4 [ln x]Q_5
    q5_L = Q_ser.coeff(10).collect_var("Lx").get(1, Poly())
    assert spa_coeffs[10] == (-4 * psi_coeffs[10] - 4 * q5_L).subs({"Lx": 2 * Lv})
    print("[PASS] Exact 5PN SPA-to-TD relation Psi_5^SPA = -4 psi_5 - 4 [ln x]Q_5 verified.")

    # Verify independent numerical quadrature of dpsi/dx at 5PN
    PI, GE, L2, L3 = math.pi, 0.5772156649015328606, math.log(2.0), math.log(3.0)
    a6_pb_num = float(Fraction(-1718599, 1575)) + float(Fraction(25911, 256)) * PI**2
    nu_t = 0.2
    x1_t, x2_t = 0.02, 0.10
    def q5_eval(x):
        vals = {"nu": nu_t, "pi": PI, "gE": GE, "ln2": L2, "ln3": L3, "Lx": math.log(x),
                "a6nu2": a6_pb_num, "dF5_nu": 12.345, "dF5_ln": -3.21}
        return Q_ser.coeff(10).eval_float(vals)
    def psi5_eval(x):
        vals = {"nu": nu_t, "pi": PI, "gE": GE, "ln2": L2, "ln3": L3, "Lx": math.log(x),
                "a6nu2": a6_pb_num, "dF5_nu": 12.345, "dF5_ln": -3.21}
        return -(x**2.5 / (32.0 * nu_t)) * psi_coeffs[10].eval_float(vals)
    num_int, _ = quad(lambda x: (5.0 / (64.0 * nu_t)) * (x**1.5) * q5_eval(x), x1_t, x2_t, epsabs=1e-14, epsrel=1e-13)
    ana_diff = psi5_eval(x2_t) - psi5_eval(x1_t)
    assert abs(num_int - ana_diff) < 1e-12
    print(f"[PASS] Independent scipy.integrate.quad check of 5PN psi_5(x): |num - ana| = {abs(num_int - ana_diff):.2e}.")

    # Exact 5PN x(tau) chirp expansion (extending 2304.11185 Eq. 6)
    C8 = Poly.var("C8")
    T_coeffs = {}
    for k in range(11):
        by_L = Q_ser.coeff(k).collect_var("Lx")
        A = by_L.get(0, Poly())
        B = by_L.get(1, Poly())
        if k == 8:
            T_coeffs[k] = -4 * A * Lx - 2 * B * Lx**2 + C8
        else:
            T_coeffs[k] = (A - B * Fraction(2, k - 8) + B * Lx) * Fraction(-8, k - 8)
    T_ser = Series(T_coeffs, 10)

    def eval_T(T_s, v_ser, lx_ser, max_deg):
        res = Series({}, max_deg)
        vp = Series.const(1, max_deg)
        for k in range(max_deg + 1):
            if k > 0:
                vp = vp * v_ser
            ck = T_s.coeff(k)
            if not ck.terms:
                continue
            by_L = ck.collect_var("Lx")
            ck_s = Series({}, max_deg)
            for e, p in by_L.items():
                lp = Series.const(1, max_deg)
                for _ in range(e):
                    lp = lp * lx_ser
                ck_s = ck_s + lp.scale(p)
            res = res + ck_s * vp
        return res

    X_rat = Series.const(1, 10)
    for _ in range(12):
        v_ser = X_rat.rpow(Fraction(1, 2)).shift(1).scale(Fraction(1, 2))
        lx_ser = Series.const(-2 * ln2 - Fraction(1, 4) * Lt, 10) + X_rat.log1p()
        X_rat = eval_T(T_ser, v_ser, lx_ser, 10).rpow(Fraction(1, 4))

    by_C8 = X_rat.coeff(8).collect_var("Lt").get(0, Poly()).collect_var("C8")
    assert by_C8[1] == Poly.const(Fraction(1, 1024))
    C8_val = by_C8[0] * Poly.const(-1024)
    X_rat_fixed = Series({k: v.subs({"C8": C8_val}) for k, v in X_rat.c.items()}, 10)

    # Verify 0PN-4.5PN x(tau) against 2304.11185 Eq. (6)
    ref_xtau = {
        0: Poly.const(1), 1: Poly(),
        2: Fraction(743, 4032) + Fraction(11, 48) * nu,
        3: Fraction(-1, 5) * pi,
        4: Fraction(19583, 254016) + Fraction(24401, 193536) * nu + Fraction(31, 288) * nu**2,
        5: (Fraction(-11891, 53760) + Fraction(109, 1920) * nu) * pi,
        6: (Fraction(-10052469856691, 6008596070400) + Fraction(1, 6) * pi**2 + Fraction(107, 420) * gE
            - Fraction(107, 3360) * (Lt - 8 * ln2)
            + (Fraction(3147553127, 780337152) - Fraction(451, 3072) * pi**2) * nu
            - Fraction(15211, 442368) * nu**2 + Fraction(25565, 331776) * nu**3),
        7: (Fraction(-113868647, 433520640) - Fraction(31821, 143360) * nu + Fraction(294941, 3870720) * nu**2) * pi,
        8: ((Fraction(-2518977598355703073, 3779358859513036800) + Fraction(9203, 215040) * gE
             + Fraction(9049, 258048) * pi**2 + Fraction(14873, 1128960) * ln2
             + Fraction(47385, 1605632) * ln3 - Fraction(9203, 3440640) * Lt
             + (Fraction(718143266031997, 576825222758400) + Fraction(244493, 1128960) * gE
                - Fraction(65577, 1835008) * pi**2 + Fraction(15761, 47040) * ln2
                - Fraction(47385, 401408) * ln3 - Fraction(244493, 18063360) * Lt) * nu
             + (Fraction(-1502014727, 8323596288) + Fraction(2255, 393216) * pi**2) * nu**2
             - Fraction(258479, 33030144) * nu**3 + Fraction(1195, 262144) * nu**4) * Lt),
        9: (Fraction(-9965202491753717, 5768252227584000) + Fraction(107, 600) * gE + Fraction(23, 600) * pi**2
            - Fraction(107, 4800) * (Lt - 8 * ln2)
            + (Fraction(8248609881163, 2746786775040) - Fraction(3157, 30720) * pi**2) * nu
            - Fraction(3590973803, 20808990720) * nu**2 - Fraction(520159, 1634992128) * nu**3) * pi,
    }
    for k in range(10):
        assert X_rat_fixed.coeff(k) == ref_xtau[k], f"x(tau) mismatch at {k/2}PN"
    print("[PASS] 0PN-4.5PN x(tau) matches Blanchet et al. (2304.11185 Eq. 6) identically.")

    # Non-tautological ODE + stationary-phase verification of 2.5PN arg(H_22) = -24 nu x^{5/2} -> 5PN (2,2) phase shift
    nu_m = 0.25
    x_mid = 0.02
    def rhs_m(t, y):
        return [(64.0 * nu_m / 5.0) * y[0]**5, y[0]**1.5]
    dt_win = 2.0
    sol_b = solve_ivp(rhs_m, (0.0, -dt_win), [x_mid, 0.0], method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True)
    sol_f = solve_ivp(rhs_m, (0.0, +dt_win), [x_mid, 0.0], method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True)
    def eval_ode(tv):
        return sol_b.sol(tv) if tv < 0.0 else sol_f.sol(tv)
    def psi22_of_t(tv):
        xv, pv = eval_ode(tv)
        return pv + 12.0 * nu_m * xv**2.5
    def x22_of_t(tv):
        h = 1e-2
        dpsi22_dt = (-psi22_of_t(tv + 2*h) + 8*psi22_of_t(tv + h) - 8*psi22_of_t(tv - h) + psi22_of_t(tv - 2*h)) / (12.0 * h)
        return dpsi22_dt**(2.0 / 3.0)
    t_22 = brentq(lambda tv: x22_of_t(tv) - x_mid, -1.0, 0.0, xtol=1e-14, rtol=1e-14)
    psi22_at_xmid = psi22_of_t(t_22)
    td_mod_num = -psi22_at_xmid / (x_mid**2.5 / (32.0 * nu_m)) / (nu_m**2)
    F2pi_m = 2.0 * x_mid**1.5
    Psi22_diff = F2pi_m * t_22 - 2.0 * psi22_at_xmid
    spa_mod_num = Psi22_diff / ((3.0 * x_mid**(-2.5) / (128.0 * nu_m)) * x_mid**5) / (nu_m**2)
    assert abs(td_mod_num - 256.0) / 256.0 < 1e-5, f"TD (2,2) mod mismatch: {td_mod_num}"
    assert abs(spa_mod_num - (-1024.0)) / 1024.0 < 1e-5, f"SPA (2,2) mod mismatch: {spa_mod_num}"
    print(f"[PASS] 5PN (2,2) mode phase shift from arg(H_22) = -24 nu x^{{5/2}} verified via ODE + stationary phase: TD={td_mod_num:+.6f} (+256), SPA={spa_mod_num:+.6f} (-1024).")

    # Extract exact 4PN EOB amplitude residuals c_22^{4PN}(nu) and c_21^{3PN}(nu) from 2407.00366 App. A
    eulerlog2 = gE + 2 * ln2 + Fraction(1, 2) * Lx
    eulerlog1 = gE + ln2 + Fraction(1, 2) * Lx
    E_adm = Series({0: Poly.const(1), 2: Fraction(-1, 2) * nu,
                    4: Fraction(3, 8) * nu + Fraction(1, 24) * nu**2,
                    6: Fraction(27, 16) * nu - Fraction(19, 16) * nu**2 + Fraction(1, 48) * nu**3}, 8)
    Heff = Series({0: Poly.const(1), 2: Poly.const(Fraction(-1, 2)),
                   4: Fraction(3, 8) + Fraction(1, 6) * nu, 6: Fraction(27, 16) - Fraction(11, 8) * nu,
                   8: Fraction(675, 128) + (Fraction(-4417, 144) + Fraction(205, 192) * pi**2) * nu
                      + Fraction(17, 12) * nu**2 - Fraction(1, 162) * nu**3}, 8)
    jhat = Series({0: Poly.const(1), 2: Fraction(3, 2) + Fraction(1, 6) * nu,
                   4: Fraction(27, 8) - Fraction(19, 8) * nu + Fraction(1, 24) * nu**2,
                   6: Fraction(135, 16) + (Fraction(-6889, 144) + Fraction(41, 24) * pi**2) * nu
                      + Fraction(31, 24) * nu**2 + Fraction(7, 1296) * nu**3}, 6)
    def T2m_sq(m, max_v):
        y = E_adm.shift(3).scale(2 * m)
        return Series.const(1, max_v) + y.scale(pi) + (y * y).scale(Fraction(1, 3) * pi**2 + Fraction(5, 4))

    F22_ex = Series({
        0: Poly.const(1), 2: Fraction(-107, 21) + Fraction(55, 21) * nu, 3: 4 * pi,
        4: Fraction(4784, 1323) - Fraction(87691, 5292) * nu + Fraction(5851, 1323) * nu**2,
        5: (Fraction(-428, 21) + Fraction(178, 21) * nu) * pi,
        6: (Fraction(99210071, 1091475) - Fraction(1712, 105) * gE + Fraction(16, 3) * pi**2
            - Fraction(856, 105) * (4 * ln2 + Lx)
            + (Fraction(1650941, 349272) + Fraction(41, 48) * pi**2) * nu
            - Fraction(669017, 19404) * nu**2 + Fraction(255110, 43659) * nu**3),
        7: (Fraction(19136, 1323) - Fraction(144449, 2646) * nu + Fraction(33389, 2646) * nu**2) * pi,
        8: (Fraction(-27956920577, 81265275) + Fraction(183184, 2205) * gE - Fraction(1712, 63) * pi**2
            + Fraction(91592, 2205) * (4 * ln2 + Lx)
            + (Fraction(440671815511, 57210753600) + Fraction(21152, 441) * gE + Fraction(87757, 16128) * pi**2
               + Fraction(10576, 441) * (4 * ln2 + Lx)) * nu
            + (Fraction(488191373, 4643730) - Fraction(205, 224) * pi**2) * nu**2
            - Fraction(249670210, 5108103) * nu**3 + Fraction(4763492, 729729) * nu**4),
    }, 8)
    rho22 = (F22_ex * (Heff * Heff * T2m_sq(2, 8)).inv()).rpow(Fraction(1, 4))
    for k in [1, 3, 5, 7]:
        assert rho22.coeff(k) == Poly()
    nu_c22_4PN = rho22.coeff(8) - (Fraction(-387216563023, 160190110080) + Fraction(9202, 2205) * eulerlog2)
    assert nu_c22_4PN.collect_var("nu")[1].collect_var("Lx")[1] == Poly.const(Fraction(8819, 882))

    def div_by_1m4nu(poly):
        by_nu = poly.collect_var("nu")
        mp = max(by_nu.keys()) if by_nu else 0
        q = {}
        for k in range(mp):
            q[k] = by_nu.get(k, Poly()) + (q[k - 1] * Poly.const(4) if k > 0 else Poly())
        assert by_nu.get(mp, Poly()) + (q[mp - 1] * Poly.const(4) if mp > 0 else Poly()) == Poly()
        return sum((v * (nu ** k) for k, v in q.items()), Poly())

    F21_raw = {
        0: Fraction(1, 36) - Fraction(1, 9) * nu,
        2: Fraction(-17, 504) + Fraction(11, 63) * nu - Fraction(10, 63) * nu**2,
        3: (Fraction(1, 18) - Fraction(2, 9) * nu) * pi,
        4: Fraction(-2215, 254016) - Fraction(13567, 63504) * nu + Fraction(65687, 63504) * nu**2 - Fraction(853, 5292) * nu**3,
        5: (Fraction(-17, 252) + Fraction(9, 28) * nu - Fraction(13, 63) * nu**2) * pi,
        6: (Fraction(15707221, 26195400) - Fraction(107, 945) * gE + Fraction(1, 27) * pi**2 - Fraction(107, 1890) * (2 * ln2 + Lx)
            + (Fraction(-17451737, 3742200) + Fraction(428, 945) * gE - Fraction(409, 6912) * pi**2 + Fraction(214, 945) * (2 * ln2 + Lx)) * nu
            + (Fraction(74234059, 8382528) - Fraction(205, 576) * pi**2) * nu**2
            + Fraction(965, 1134) * nu**3 - Fraction(70787, 523908) * nu**4),
    }
    F21_norm = Series({k: div_by_1m4nu(v * Poly.const(36)) for k, v in F21_raw.items()}, 6)
    rho21 = (F21_norm * (jhat * jhat * T2m_sq(1, 6)).inv()).rpow(Fraction(1, 4))
    for k in [1, 3, 5]:
        assert rho21.coeff(k) == Poly()
    nu_c21_3PN = rho21.coeff(6) - (Fraction(7613184941, 2607897600) - Fraction(107, 105) * eulerlog1)

    F4_MN_base = (
        nu * (Fraction(-5429939, 96768) * pi**2 + Fraction(196922, 2205) * gE - Fraction(2580408938233367, 3203802201600))
        + Fraction(4439809795, 14239120896) * nu**4 + Fraction(20946233683, 1456273728) * nu**3
        + (Fraction(54048871600249, 320380220160) - Fraction(136735, 24192) * pi**2) * nu**2
        + (Fraction(47385, 392) * nu - Fraction(47385, 1568)) * ln3
        + (Fraction(126302, 2205) * nu + Fraction(39931, 294)) * ln2
        + (Fraction(98461, 2205) * nu + Fraction(232597, 8820)) * Lx
        - Fraction(1369, 126) * pi**2 + Fraction(232597, 4410) * gE - Fraction(323105549467, 3178375200)
    )
    assert 4 * nu_c22_4PN + Fraction(1, 9) * (1 - 4 * nu) * nu_c21_3PN == F_coeffs[8] - F4_MN_base
    print("[PASS] Extracted exact c_22^{4PN}(nu) [containing +(8819/441) eulerlog_2(x)] and c_21^{3PN}(nu); matches 4PN flux identically.")

    # Assert exact PB, gamma-3, and BMMS substituted nu^2 coefficients of psi_5 and Psi_5^SPA
    psi5_nu2_BMMS = psi_coeffs[10].subs({"a6nu2": a6_BMMS}).collect_var("nu")[2]
    psi5_nu2_PB = psi_coeffs[10].subs({"a6nu2": a6_PB}).collect_var("nu")[2]
    psi5_nu2_g3 = psi_coeffs[10].subs({"a6nu2": a6_g3}).collect_var("nu")[2]
    spa5_nu2_BMMS = spa_coeffs[10].subs({"a6nu2": a6_BMMS}).collect_var("nu")[2]
    spa5_nu2_PB = spa_coeffs[10].subs({"a6nu2": a6_PB}).collect_var("nu")[2]
    spa5_nu2_g3 = spa_coeffs[10].subs({"a6nu2": a6_g3}).collect_var("nu")[2]
    assert (psi5_nu2_PB - psi5_nu2_BMMS) == Poly.const(Fraction(-60888, 175))
    assert (spa5_nu2_PB - spa5_nu2_BMMS) == Poly.const(Fraction(243552, 175))
    assert (psi5_nu2_g3 - psi5_nu2_PB) == Fraction(-189583, 350) + Fraction(8163, 200) * pi**2
    assert (spa5_nu2_g3 - spa5_nu2_PB) == Fraction(379166, 175) - Fraction(8163, 50) * pi**2

    print("\nExact 5PN psi_5 (coeff of x^5 in -x^{-5/2}/(32 nu){...}):")
    for p in range(6):
        print(f"  nu^{p}: {psi_coeffs[10].collect_var('nu')[p]}")
    print(f"  nu^2 (PB):        {psi5_nu2_PB}")
    print(f"  nu^2 (gamma-3):   {psi5_nu2_g3}")
    print(f"  nu^2 (PB - BMMS): {psi5_nu2_PB - psi5_nu2_BMMS}")
    print(f"  nu^2 (g3 - PB):   {psi5_nu2_g3 - psi5_nu2_PB}")

    print("\nExact 5PN Psi_5^SPA (coeff of v^{10} in +3 v^{-5}/(128 nu){...}):")
    for p in range(6):
        print(f"  nu^{p}: {spa_coeffs[10].collect_var('nu')[p]}")
    print(f"  nu^2 (PB):        {spa5_nu2_PB}")
    print(f"  nu^2 (gamma-3):   {spa5_nu2_g3}")
    print(f"  nu^2 (PB - BMMS): {spa5_nu2_PB - spa5_nu2_BMMS}")
    print(f"  nu^2 (g3 - PB):   {spa5_nu2_g3 - spa5_nu2_PB}")

    print("\nExact 4PN EOB amplitude residuals from 2407.00366 App. A:")
    print("  nu * c_22^{4PN}(nu):")
    for p, v in sorted(nu_c22_4PN.collect_var("nu").items()):
        print(f"    nu^{p}: {v}")
    print("  nu * c_21^{3PN}(nu):")
    for p, v in sorted(nu_c21_3PN.collect_var("nu").items()):
        print(f"    nu^{p}: {v}")

    print("\nExact 5PN x(tau) (ln tau)^2 coefficient (coeff of tau^{-5/4} (ln tau)^2):")
    for p, v in sorted(X_rat_fixed.coeff(10).collect_var("Lt")[2].collect_var("nu").items()):
        print(f"    nu^{p}: {v}")

    return Q_ser, psi_coeffs, spa_coeffs, X_rat_fixed


# ==============================================================================
# 3. 4PN + 5PN NONSPINNING BH HORIZON-ABSORPTION PHASE
#    (Direct Check vs Chatziioannou-Poisson-Yunes 1608.02899 Eqs. 40-49,
#     Exact Reconciliation vs Hegade-Ripley-Yunes 2407.02584 Eqs. 3c & 55,
#     Three-Way Exact Proof, Nonlinear ODE Verification, & Tidal Check)
# ==============================================================================
def verify_5pn_horizon_and_tidal():
    print("\n" + "=" * 78)
    print("SECTION 3: 5PN NONSPINNING BH HORIZON ABSORPTION (VS HRY 2407.02584) & TIDAL")
    print("=" * 78)

    # 3a. Direct term-by-term verification of Chatziioannou, Poisson & Yunes (arXiv:1608.02899)
    #     Eqs. (40), (41), (42), (43), (45), (47), and (49) in the nonspinning limit (chi = 0, sigma = 1, Omega_H = 0).
    #     In CPY notation: f = X1, f_ext = X2, eta = nu = X1*X2, x_CPY = (M_T * omega_orb)^{1/3} = v = x_PN^{1/2}.
    #     Eq. (40): Omega = eps * (v^3 / M_T) * [1 - eta v^2 + O(v^3)]
    #     Eq. (41): t = [1 + (1/2)*(2 f + 3 f_ext)*f_ext * v^2 + O(v^4)] * bar_t
    #     Eq. (43): <dM/dt> = Omega*(Omega_H - Omega)*C_x  --[chi=0]-->  -Omega^2 * C_x
    #     Eq. (45): C_x|_{chi=0} = -(16/5) M^2 f^2 eta^2 * (1+1) * v^{12} * {1 + (1/4)*[6 + 2 f (2 + 3 f)] v^2 + O(v^4)}
    Om_sq_CPY40 = Series({0: Poly.const(1), 1: -2 * nu_X}, 1)
    Cx_CPY45_chi0 = Series({0: Poly.const(1), 1: Fraction(1, 4) * (6 + 2 * X1 * (2 + 3 * X1))}, 1)
    dMdt_CPY_1pn = (Om_sq_CPY40 * Cx_CPY45_chi0).coeff(1)

    # Compare directly against Taylor & Poisson (0806.3052 Eq. 9.4) + harmonic-to-x + redshift Eq. (41) [0806.3052 Eq. 7.30]
    c_TP_V = -(5 * X1**2 + 12 * X1 * X2 + 6 * X2**2)
    c_V_to_x = 9 - 3 * nu_X
    c_z1 = -Fraction(1, 2) * (2 * X1 + 3 * X2) * X2  # 1PN inverse of CPY Eq. (41) / TP Eq. (7.30)
    fH1_1pn = c_TP_V + c_V_to_x + c_z1
    assert fH1_1pn == dMdt_CPY_1pn == Fraction(3, 2) + X1 + Fraction(3, 2) * X1**2 - 2 * nu_X
    assert fH1_1pn == Fraction(3, 2) - X1 + Fraction(7, 2) * X1**2

    # Also verify CPY Eqs. (40), (47), and (49) (<dM/dx_CPY> = -Omega^2 * C'_x at chi = 0) through relative 1PN!
    # C'_x|_{chi=0} = -(1/2)*M^3*f*eta*(1+1)*v^3*{1 + [1247/336 + (5/4)*(3 - f)*f]*v^2}
    # Since dv/dt = (1/(2v))*dx/dt = (32 nu / (5 M_T))*v^9 / Q(v) with Q_1 = 743/336 + (11/4)*nu,
    # <dM/dv> = <dM/dt>/(dv/dt) = M_T * f^4 * eta * v^9 * [1 + (fH1_1pn + Q_1)*v^2].
    Cxp_CPY49_chi0 = Series({0: Poly.const(1), 1: Fraction(1247, 336) + Fraction(5, 4) * (3 - X1) * X1}, 1)
    dMdv_CPY47_1pn = (Om_sq_CPY40 * Cxp_CPY49_chi0).coeff(1)
    Q1_1pn = Fraction(743, 336) + Fraction(11, 4) * nu_X
    assert dMdv_CPY47_1pn == fH1_1pn + Q1_1pn == Fraction(1247, 336) + Fraction(7, 4) * X1 + Fraction(3, 4) * X1**2
    print("[PASS] Exact symbolic agreement with Chatziioannou-Poisson-Yunes (1608.02899 Eqs. 40, 41, 43, 45): fH1_1pn =", fH1_1pn)
    print("[PASS] Exact symbolic agreement with CPY (1608.02899 Eqs. 40, 47, 49) <dM/dv> through 1PN: DIFF = 0.")

    # Numerical spot-checks of CPY Eqs. (40), (43), (45) vs Taylor-Poisson + redshift at q = 1, 4, 10
    for q_chk in [1, 4, 10]:
        f1 = Fraction(q_chk, 1 + q_chk)
        f2 = Fraction(1, 1 + q_chk)
        eta_chk = f1 * f2
        cpy_exact = Fraction(1, 4) * (6 + 2 * f1 * (2 + 3 * f1)) - 2 * eta_chk
        tp_z_exact = -(5 * f1**2 + 12 * f1 * f2 + 6 * f2**2) + (9 - 3 * eta_chk) - Fraction(1, 2) * (2 * f1 + 3 * f2) * f2
        assert cpy_exact == tp_z_exact
        assert abs(float(cpy_exact) - float(tp_z_exact)) < 1e-14

    # Sum over both BHs -> h_4(nu) and redshift-corrected h_5(nu) vs Nagar-Akcay (1112.2840 Sec. II)
    fH2_1pn = fH1_1pn.subs({"X1": X2})
    h4_nu = to_nu(X1**4 + X2**4)
    h5_nu = to_nu(X1**4 * fH1_1pn + X2**4 * fH2_1pn)
    h5_NA = to_nu(X1**4 * (c_TP_V + c_V_to_x) + X2**4 * (c_TP_V + c_V_to_x).subs({"X1": X2}))
    assert h4_nu == 1 - 4 * nu + 2 * nu**2
    assert h5_nu == 4 - 22 * nu + Fraction(59, 2) * nu**2 - 7 * nu**3
    assert h5_NA == 4 - 21 * nu + 27 * nu**2 - 8 * nu**3
    assert h5_nu - h5_NA == -nu + Fraction(5, 2) * nu**2 + nu**3
    print(f"[PASS] Barycentric 5PN horizon flux from CPY (1608.02899): h5(nu) = {h5_nu} (diff vs Nagar-Akcay 1112.2840: {h5_nu - h5_NA}).")

    # First Law identities: z_1 = 1 + (d(E - Om J)/dm_1)_Om, Om_1^prec = (d(E - Om J)/dS_1)_Om
    # and bar_omega_1 = (Om - Om_1^prec)/z_1 = Om (1 - nu x) (CPY Eq. 40 / TP Eq. 7.37)
    z1_1pn = -Fraction(1, 2) * (2 * X1 + 3 * X2) * X2
    Om1_prec = Fraction(1, 2) * (4 * X1 + 3 * X2) * X2
    assert -Om1_prec - z1_1pn == -nu_X
    print("[PASS] Exact First-Law identity (Omega - Omega_1^prec)/z_1 = Omega(1 - nu x) = bar_omega_1 verified.")

    # Secular mass & spin shifts as functions of observable x_I = (pi M_I f)^{2/3}
    dm1 = Fraction(1, 10) * X1**4 * nu_X
    dm2 = Fraction(1, 10) * X2**4 * nu_X
    dM = dm1 + dm2
    dnu_over_nu = Fraction(1, 10) * nu_X * (X1**3 + X2**3 - 2 * (X1**4 + X2**4))
    dxt_over_x = Fraction(2, 3) * dM
    dS1 = Fraction(1, 7) * X1**4 * nu_X
    dS2 = Fraction(1, 7) * X2**4 * nu_X
    dSl = dS1 + dS2
    Del_dSigl = Del_X * (Fraction(1, 7) * (X2**3 - X1**3) * nu_X)

    de5_mass = to_nu(dM + dnu_over_nu + dxt_over_x)
    de5_spin = to_nu(Fraction(14, 3) * dSl + 2 * Del_dSigl)
    de5_tot = de5_mass + de5_spin
    dj5_mass = to_nu(2 * dM + dnu_over_nu - Fraction(1, 2) * dxt_over_x)
    dj5_spin = to_nu(-Fraction(5, 4) * (Fraction(14, 3) * dSl + 2 * Del_dSigl))
    dj5_tot = dj5_mass + dj5_spin
    df5_mass = to_nu(2 * dnu_over_nu + 5 * dxt_over_x)
    df5_spin = to_nu(-4 * dSl - Fraction(5, 4) * Del_dSigl)
    df5_tot = df5_mass + df5_spin

    e1 = Fraction(-3, 4) - Fraction(1, 12) * nu
    ep1 = 2 * e1
    f1 = Fraction(-1247, 336) - Fraction(35, 12) * nu

    # Way 1: Total Bondi energy balance d(M + E)/dt = -F_inf
    Q_H4_1 = -h4_nu
    Q_H5_1 = 6 * de5_tot - (h5_nu + df5_tot) - (ep1 - 2 * f1) * h4_nu

    # Way 2: Total angular-momentum balance d(S_1 + S_2 + J_orb)/dt = -F_inf / Omega
    Q_H4_2 = -h4_nu
    Q_H5_2 = -9 * dj5_tot - (h5_nu + nu * h4_nu + df5_tot) - (ep1 - 2 * f1) * h4_nu

    # Way 3: Separated generalized balance law (partial_t E)_{m,S} = -F_inf - sum (1 - Gamma_{H,Omega}^i) F_H^i
    Gamma_FH = to_nu((Fraction(3, 2) * X2 + Fraction(1, 6) * nu_X) * X1**4
                     + (Fraction(3, 2) * X1 + Fraction(1, 6) * nu_X) * X2**4)
    assert 5 * de5_mass + Fraction(7, 2) * de5_spin == Gamma_FH
    Q_H4_3 = -h4_nu
    Q_H5_3 = (de5_mass + Fraction(5, 2) * de5_spin) - (h5_nu - Gamma_FH + df5_tot) - (ep1 - 2 * f1) * h4_nu

    assert Q_H4_1 == Q_H4_2 == Q_H4_3
    assert Q_H5_1 == Q_H5_2 == Q_H5_3
    print("[PASS] THREE-WAY PROOF (Bondi energy == angular momentum == Gamma_{H,Omega} balance): DIFF = 0.")

    psi_H4 = Fraction(-5, 3) * Q_H4_1
    psi_H5 = -Q_H5_1
    Psi_H4_log = Fraction(40, 3) * Q_H4_1
    Psi_H5 = 4 * Q_H5_1

    assert psi_H4 == Fraction(5, 3) - Fraction(20, 3) * nu + Fraction(10, 3) * nu**2
    assert Psi_H4_log == Fraction(-40, 3) + Fraction(160, 3) * nu - Fraction(80, 3) * nu**2
    assert psi_H5 == Fraction(1667, 168) - Fraction(18047, 420) * nu + Fraction(169, 6) * nu**2 + Fraction(106, 35) * nu**3
    assert Psi_H5 == Fraction(-1667, 42) + Fraction(18047, 105) * nu - Fraction(338, 3) * nu**2 - Fraction(424, 35) * nu**3

    # Direct check of Saketh et al. (2212.13095 Sec. V) nonspinning 4PN SPA horizon log coefficient:
    # At chi_s = chi_a = 0 (kappa_s = 1, kappa_a = 0):
    #   delta psi_8^(PN),a = -(5/27)*[-12*(2 nu^2 - 4 nu + 1)] = +(20/9)*(1 - 4 nu + 2 nu^2)
    #   delta psi_8^(PN),b = -(20/9)*[-(1 - 4 nu + 2 nu^2)]    = +(20/9)*(1 - 4 nu + 2 nu^2)
    #   delta psi_8^(PN),c = 0
    #   delta psi_{8(l)}^(PN) = -3*(delta psi_8^(PN),a + delta psi_8^(PN),b) = -(40/3)*(1 - 4 nu + 2 nu^2) multiplying v^8 ln(v)
    dpsi8_a_chi0 = Fraction(-5, 27) * (-12 * (1 - 4 * nu + 2 * nu**2))
    dpsi8_b_chi0 = Fraction(-20, 9) * (-(1 - 4 * nu + 2 * nu**2))
    dpsi8_l_Saketh = -3 * (dpsi8_a_chi0 + dpsi8_b_chi0)
    assert dpsi8_l_Saketh == Psi_H4_log
    print("[PASS] Exact match to Saketh et al. (2212.13095 Sec. V): delta psi_{8(l)}^{(PN)}|_{chi=0} = -(40/3)(1-4nu+2nu^2) == Psi_{H,4}^SPA.")

    print(f"  psi_H4(nu)      = {psi_H4}")
    print(f"  psi_H5(nu)      = {psi_H5}")
    print(f"  Psi_H5^SPA(nu)  = {Psi_H5}")
    print(f"  Equal-mass (1/4): psi_H4 = {psi_H4.subs({'nu': Fraction(1,4)})}, psi_H5 = {psi_H5.subs({'nu': Fraction(1,4)})}, Psi_H5 = {Psi_H5.subs({'nu': Fraction(1,4)})}")

    # Assert & display 6-mechanism breakdown of psi_H5(nu)
    m1_mix = (ep1 - 2 * f1) * h4_nu
    m2_fl5 = h5_nu
    m3_gm  = -to_nu((Fraction(1, 2) * X2 - Fraction(1, 6) * nu_X) * X1**4
                    + (Fraction(1, 2) * X1 - Fraction(1, 6) * nu_X) * X2**4)
    m4_gs  = -to_nu((X2 + Fraction(1, 3) * nu_X) * X1**4 + (X1 + Fraction(1, 3) * nu_X) * X2**4)
    m5_sm  = -(de5_mass - df5_mass)
    m6_ss  = -(Fraction(5, 2) * de5_spin - df5_spin)
    assert m1_mix + m2_fl5 + m3_gm + m4_gs + m5_sm + m6_ss == psi_H5
    print("  6-mechanism breakdown of psi_H5(nu):")
    for lbl, poly_m in [("(1) 4PNx1PN mixing", m1_mix), ("(2) 5PN hor flux  ", m2_fl5),
                        ("(3) mass growth   ", m3_gm),  ("(4) spin growth   ", m4_gs),
                        ("(5) sec mass shift", m5_sm),  ("(6) sec spin-up SO", m6_ss)]:
        eq_v = poly_m.subs({"nu": Fraction(1, 4)}).terms[()]
        print(f"    {lbl}: {poly_m}   [nu=1/4: {eq_v} = {float(eq_v):+.6f}]")

    # 3b. Exact algebraic & physical reconciliation with Hegade K. R., Ripley & Yunes
    #     (arXiv:2407.02584, Phys. Rev. D 110, 044041 (2024), Eqs. 2-3, 6, 15-17, 29-30,
    #      33-36, 41, 44-47, 53-55) and Vines & Flanagan (arXiv:1009.4919, Sec. III.B).
    print("\n  --- Reconciliation with Hegade K. R., Ripley & Yunes (arXiv:2407.02584 Eqs. 3c & 55) ---")
    Xi_BH = Fraction(32, 45)  # Schwarzschild BH electric quadrupolar dissipative deformability: 9 * Xi_BH == 32/5
    assert 9 * Xi_BH == Fraction(32, 5)
    f1_HRY = 8 * (1 - 4 * nu + 2 * nu**2)  # 2407.02584 Eq. (3a)
    f2_HRY = (Fraction(5996, 753) - Fraction(23536, 753) * nu
              + Fraction(3288, 251) * nu**2 + Fraction(1568, 753) * nu**3)  # 2407.02584 Eq. (3c)

    # HRY Eq. (55) at equal deformabilities Xi_1 = Xi_2 = Xi_BH = 32/45:
    Psi_H4_HRY = Fraction(-75, 32) * f1_HRY * Xi_BH
    Psi_H5_HRY = Fraction(-11295, 1792) * f2_HRY * Xi_BH
    psi_H5_HRY = Psi_H5_HRY / (-4)
    assert Psi_H4_HRY == Psi_H4_log
    assert Psi_H5_HRY == Fraction(-1499, 42) + Fraction(2942, 21) * nu - Fraction(411, 7) * nu**2 - Fraction(28, 3) * nu**3
    assert Psi_H5_HRY.subs({"nu": 0}) == Poly.const(Fraction(-1499, 42))
    assert Psi_H5.subs({"nu": 0}) == Poly.const(Fraction(-1667, 42))
    assert Psi_H5_HRY.subs({"nu": Fraction(1, 4)}) == Poly.const(Fraction(-251, 56))
    assert Psi_H5.subs({"nu": Fraction(1, 4)}) == Poly.const(Fraction(-83, 21))

    # Verify HRY Eq. (53) per-body expression matches Eq. (55) identically:
    Psi_H5_HRY_perbody = to_nu(Fraction(15, 448) * Xi_BH * (
        X1**4 * (-1415 - 280 * X1 + 196 * X1**2) + X2**4 * (-1415 - 280 * X2 + 196 * X2**2)
    ))
    assert Psi_H5_HRY_perbody == Psi_H5_HRY

    # Reconstruct HRY Eq. (36) -> Eq. (44a) -> Eq. (47) -> Eq. (55) from HRY Eqs. (33)-(35) & Appendix C (body 1, swap 1<->2):
    a5_HRY = Fraction(-9, 2) * X2 * (1 - X2 + 2 * X2**2)
    a7_HRY = Fraction(3, 2) * X2 * (-2 - 8 * X2 + X2**2)
    a8_HRY = Fraction(-3, 2) * X2 * (3 + X2 + 2 * X2**2)
    a10_HRY = -3 * X2**2
    a13_HRY = Fraction(-3, 2) * (-1 + X2) * X2
    alpha_num = (a5_HRY + a7_HRY) - 2 * (a8_HRY - a10_HRY) - 4 * a13_HRY
    by_X2_a = alpha_num.subs({"X1": 1 - Poly.var("t")}).collect_var("t")
    assert 0 not in by_X2_a
    alpha_div = sum((v * (X2 ** (k - 1)) for k, v in by_X2_a.items()), Poly()) * Fraction(1, 3)
    c_Q_HRY = -Fraction(1, 2) * (3 * X1 + 4 * X2) - z1_1pn  # uses correct dt/ds_1 = 1 + (1/2) X_2^2 v^2 + X_2 M/r
    c_FS_HRY = -Fraction(1, 2) * X2 * (4 - X2)              # HRY Eq. (34)
    c_FM_HRY = Fraction(1, 2) * X2**2 + X2                  # true -partial L_M / partial t
    HRY_eq36_circ_1 = 6 * (1 - Fraction(1, 3) * nu_X) + c_Q_HRY + alpha_div + c_FS_HRY + c_FM_HRY
    HRY_Fdiss_1 = 3 + X2**2 - 2 * X2 * (1 + X1)             # HRY Eq. (44a) for body 1
    assert HRY_eq36_circ_1 == HRY_Fdiss_1 == 2 - 2 * X1 + 3 * X1**2

    # Verify HRY Eq. (45a)-(45b) -> Eq. (47) (xdot) -> Eq. (55) (Psi_diss) identically:
    HRY_dEdM_1 = Fraction(1, 2) * (X2 - 2) * X2             # (dE_orb/dM_1)_{r,v} / x in HRY Eq. (45a)
    HRY_dEdS_1 = X2**2                                      # (dE_orb/dS_1)_{r,v} / (x^{5/2}/M) in HRY Eq. (45b)
    HRY_xdot_1 = HRY_Fdiss_1 + HRY_dEdM_1 + HRY_dEdS_1 + Fraction(9, 6) + Fraction(1, 6) * nu_X
    assert HRY_xdot_1 == Fraction(1, 6) * (27 + 15 * X2**2 - X2 * (18 + 11 * X1))  # HRY Eq. (47)
    Q_H5_HRY_1 = -(HRY_xdot_1 + 2 * Q1_1pn)
    assert to_nu(4 * (X1**4 * Q_H5_HRY_1 + X2**4 * Q_H5_HRY_1.subs({"X1": X2}))) == Psi_H5_HRY
    print("[PASS] Reconstructed HRY (2407.02584) Eqs. (33)-(36), (44a), (45), (47), (53), (55): DIFF = 0.")

    # Separate Taylor & Poisson (0806.3052 Eqs. 9.1-9.4) / Nagar & Akcay (1112.2840 Sec. II) into electric vs magnetic:
    #   Electric (dot{bar_E}_{ab}^2): 1 - (6 X_1^2 + 14 X_1 X_2 + 7 X_2^2)(M/r)
    #   Magnetic (dot{bar_B}_{ab}^2): +1 * (M/r)
    c_TP_elec_V = -(6 * X1**2 + 14 * X1 * X2 + 7 * X2**2)
    c_TP_mag_V = Poly.const(1)
    assert c_TP_elec_V + c_TP_mag_V == c_TP_V
    fH1_elec = c_TP_elec_V + c_V_to_x + c_z1
    fH1_mag = c_TP_mag_V
    assert fH1_elec == Fraction(1, 2) - X1 + Fraction(7, 2) * X1**2
    assert fH1_elec.subs({"X1": 1}) == Poly.const(3) and fH1_mag == Poly.const(1)
    assert fH1_elec + fH1_mag == fH1_1pn

    # Exact identity (B): HRY <F_diss> differs from barycentric electric <dm_1/dt> by EXACTLY +Omega_1^prec / Omega
    # because HRY used Vines & Flanagan's (1009.4919 Eq. 3.19b) R_A^i = 0 (KNR) frame rather than Fermi-Walker (H_A^i = 0):
    assert HRY_Fdiss_1 - fH1_elec == Om1_prec
    assert (alpha_div + c_FS_HRY + c_FM_HRY) == -Fraction(1, 2) * (3 * X1 + 4 * X2) - Om1_prec
    print("[PASS] Exact identity: HRY <F_diss>_{1PN}^{(1)} - Omega_1^prec/Omega == f_{H,1}^{elec} (Taylor-Poisson electric + redshift): DIFF = 0.")

    # Exact identities (C) & (D): fixed-(r,v) derivatives in HRY Eqs. (45a)-(45b) vs fixed-Omega derivatives from HRY's own EoM:
    Gamma_m1 = Fraction(1, 2) * X2 - Fraction(1, 6) * nu_X
    Gamma_s1 = X2 + Fraction(1, 3) * nu_X
    assert (-Gamma_m1) - HRY_dEdM_1 == Fraction(2, 3) * nu_X
    # From HRY Eq. (6) [a^i_{S_2}] + Eq. (30) [E_{orb,S}(r,v) = +X_1^2 (x^{5/2}/M) S_2]:
    #   delta r / r_0 = -(1/3)((3 - X_2)/X_2)(x^{3/2} S_2 / M^2) => (dE_N/dr)_Om * (dr/dS_2)_Om = -(2/3) X_1 (3 - X_2)(x^{5/2}/M)
    # Adding E_{orb,S}(r_0, v_0) = +X_1^2 gives X_1^2 - (2/3) X_1 (3 - X_2) == -(X_1 + (1/3) nu) identically!
    assert X1**2 - Fraction(2, 3) * X1 * (3 - X2) == -(X1 + Fraction(1, 3) * nu_X)
    assert (-Gamma_s1) - HRY_dEdS_1 == -Fraction(2, 3) * X2 * (3 - X1)

    # Complete 6-piece exact decomposition of Psi_{H,5}^{SPA}(nu) - Psi_{H,5}^{SPA,HRY}(nu) for ALL nu:
    d_mag = to_nu(X1**4 * fH1_mag + X2**4 * fH1_mag)
    d_prec = to_nu(X1**4 * (-Om1_prec) + X2**4 * (-Om1_prec.subs({"X1": X2})))
    d_dEdM = to_nu(X1**4 * (-Gamma_m1 - HRY_dEdM_1) + X2**4 * (-Gamma_m1 - HRY_dEdM_1).subs({"X1": X2}))
    d_dEdS = to_nu(X1**4 * (-Gamma_s1 - HRY_dEdS_1) + X2**4 * (-Gamma_s1 - HRY_dEdS_1).subs({"X1": X2}))
    d_secm = m5_sm
    d_secs = m6_ss

    assert -4 * d_mag == -4 + 16 * nu - 8 * nu**2
    assert -4 * d_prec == 8 * nu - 26 * nu**2 + 4 * nu**3
    assert -4 * d_dEdM == Fraction(-8, 3) * nu + Fraction(32, 3) * nu**2 - Fraction(16, 3) * nu**3
    assert -4 * d_dEdS == Fraction(16, 3) * nu - Fraction(40, 3) * nu**2 - Fraction(16, 3) * nu**3
    assert -4 * d_secm == Fraction(-4, 15) * nu + Fraction(2, 3) * nu**2 + Fraction(4, 15) * nu**3
    assert -4 * d_secs == Fraction(113, 21) * nu - Fraction(377, 21) * nu**2 + Fraction(76, 21) * nu**3

    diff_psi_HRY = d_mag + d_prec + d_dEdM + d_dEdS + d_secm + d_secs
    diff_Psi_HRY = -4 * diff_psi_HRY
    assert diff_psi_HRY == psi_H5 - psi_H5_HRY == 1 - Fraction(3337, 420) * nu + Fraction(1133, 84) * nu**2 + Fraction(73, 105) * nu**3
    assert diff_Psi_HRY == Psi_H5 - Psi_H5_HRY == -4 + Fraction(3337, 105) * nu - Fraction(1133, 21) * nu**2 - Fraction(292, 105) * nu**3
    assert diff_Psi_HRY.subs({"nu": 0}) == (-4 * d_mag).subs({"nu": 0}) == Poly.const(-4)
    assert diff_Psi_HRY.subs({"nu": Fraction(1, 4)}) == Poly.const(Fraction(89, 168))
    print("[PASS] Exact 6-piece reconciliation Psi_{H,5}^SPA - Psi_{H,5}^{SPA,HRY} == 0 residual for ALL nu:")
    print(f"    nu=0:   ours = {Psi_H5.subs({'nu':0})}, HRY = {Psi_H5_HRY.subs({'nu':0})}, diff = {diff_Psi_HRY.subs({'nu':0})} (100% gravitomagnetic absorption)")
    print(f"    nu=1/4: ours = {Psi_H5.subs({'nu':Fraction(1,4)})}, HRY = {Psi_H5_HRY.subs({'nu':Fraction(1,4)})}, diff = {diff_Psi_HRY.subs({'nu':Fraction(1,4)})}")
    for lbl, dp in [("(A) Gravitomagnetic absorption (B_ab^2)", -4 * d_mag),
                    ("(B) Geodetic precession in Q_A^{diss}  ", -4 * d_prec),
                    ("(C) Fixed-Om vs (r,v) dE/dM_A          ", -4 * d_dEdM),
                    ("(D) Fixed-Om vs (r,v) dE/dS_A          ", -4 * d_dEdS),
                    ("(E) Secular mass shift dm_i(x_I)       ", -4 * d_secm),
                    ("(F) Secular spin-up dS_i -> 1.5PN SO   ", -4 * d_secs)]:
        print(f"    {lbl}: {dp}  [nu=0: {dp.subs({'nu':0})}, nu=1/4: {dp.subs({'nu':Fraction(1,4)})}]")

    # Verify general per-body (Xi_A, Xi_A^{mag}) corrected 5PN dissipative tidal SPA phase formula:
    #   Psi_{diss,5}^{SPA} = (3 v^5 / (128 nu)) sum_A [ (3/448) Xi_A (-3469 - 5298 X_A + 1272 X_A^2) - (45/8) Xi_A^{mag} ] X_A^4
    Psi_elec_body_1 = Fraction(3, 448) * (-3469 - 5298 * X1 + 1272 * X1**2)
    Psi_mag_body_1 = Poly.const(Fraction(-45, 8))
    Psi_elec_only = to_nu(Xi_BH * (X1**4 * Psi_elec_body_1 + X2**4 * Psi_elec_body_1.subs({"X1": X2})))
    Psi_mag_only = to_nu(Xi_BH * (X1**4 * Psi_mag_body_1 + X2**4 * Psi_mag_body_1))
    assert Psi_elec_only == Fraction(-1499, 42) + Fraction(16367, 105) * nu - Fraction(314, 3) * nu**2 - Fraction(424, 35) * nu**3
    assert Psi_elec_only.subs({"nu": 0}) == Psi_H5_HRY.subs({"nu": 0}) == Poly.const(Fraction(-1499, 42))
    assert Psi_mag_only == -4 * d_mag
    assert Psi_elec_only + Psi_mag_only == Psi_H5
    print("[PASS] General per-body (Xi_A, Xi_A^{mag}) 5PN dissipative tidal phase verified (reduces to -1499/42 electric at nu=0, and exact Psi_{H,5}^SPA for BHs).")

    # Independent finite-difference numerical check of fixed-Omega derivatives (dE/dm_1)_Om and (dE/dS_1)_Om
    def E_orb_num(f_gw, m1_v, m2_v, S1_v, S2_v):
        M_v = m1_v + m2_v
        nu_v = m1_v * m2_v / (M_v * M_v)
        X1_v, X2_v = m1_v / M_v, m2_v / M_v
        Del_v = X1_v - X2_v
        x_v = (math.pi * M_v * f_gw) ** (2.0 / 3.0)
        Sl_v = S1_v + S2_v
        Sigl_v = S2_v / X2_v - S1_v / X1_v
        return -0.5 * M_v * nu_v * x_v * (1.0 + (-0.75 - nu_v / 12.0) * x_v + (x_v**1.5 / M_v**2) * ((14.0 / 3.0) * Sl_v + 2.0 * Del_v * Sigl_v))

    f_fd = 1.0e-5 / math.pi
    m1_fd, m2_fd = 0.7, 0.3
    x_fd = (math.pi * (m1_fd + m2_fd) * f_fd) ** (2.0 / 3.0)
    Om_fd = math.pi * f_fd
    eps_m, eps_S = 1.0e-7, 1.0e-1
    dEdm1_fd = (E_orb_num(f_fd, m1_fd + eps_m, m2_fd, 0.0, 0.0) - E_orb_num(f_fd, m1_fd - eps_m, m2_fd, 0.0, 0.0)) / (2.0 * eps_m)
    dEdS1_fd = (E_orb_num(f_fd, m1_fd, m2_fd, eps_S, 0.0) - E_orb_num(f_fd, m1_fd, m2_fd, -eps_S, 0.0)) / (2.0 * eps_S)
    Gm1_ana = 0.5 * m2_fd - (m1_fd * m2_fd) / 6.0
    Gs1_ana = m2_fd + (m1_fd * m2_fd) / 3.0
    assert abs((-dEdm1_fd / x_fd) - Gm1_ana) / Gm1_ana < 5.0 * x_fd
    assert abs((-dEdS1_fd / (x_fd * Om_fd)) - Gs1_ana) / Gs1_ana < 1.0e-9
    print(f"[PASS] Numerical finite-difference check of fixed-Omega (dE/dm_1, dE/dS_1): Gamma_m1={-dEdm1_fd/x_fd:.6f} ({Gm1_ana:.6f}), Gamma_S1={-dEdS1_fd/(x_fd*Om_fd):.6f} ({Gs1_ana:.6f}).")

    # Independent cancellation-free direct nonlinear ODE integration check (scipy.integrate.solve_ivp)
    for q_test in [1.0, 4.0, 10.0]:
        m1_0 = q_test / (1.0 + q_test)
        m2_0 = 1.0 / (1.0 + q_test)
        nu_0 = m1_0 * m2_0
        p4_v = psi_H4.eval_float({"nu": nu_0})
        p5_v = psi_H5.eval_float({"nu": nu_0})

        x_end = 1.0e-4
        x_start = 1.0e-5

        def eval_parts(xI, dm1_v, dm2_v, S1_v, S2_v):
            m1, m2 = m1_0 + dm1_v, m2_0 + dm2_v
            dM_v = dm1_v + dm2_v
            M = 1.0 + dM_v
            nu_c = m1 * m2 / (M * M)
            dnu_v = (m1_0 * dm2_v + m2_0 * dm1_v + dm1_v * dm2_v - nu_0 * (2.0 * dM_v + dM_v * dM_v)) / (M * M)
            X1_c, X2_c = m1 / M, m2 / M
            Del_c = X1_c - X2_c
            M23m1 = np.expm1((2.0 / 3.0) * np.log1p(dM_v))
            xt = xI * (1.0 + M23m1)
            Om = xI ** 1.5
            Sl_v = S1_v + S2_v
            Sigl_v = S2_v / X2_c - S1_v / X1_c

            f1_0 = -1247.0 / 336.0 - (35.0 / 12.0) * nu_0
            f1_c = -1247.0 / 336.0 - (35.0 / 12.0) * nu_c
            F_SO = (xt**1.5 / (M * M)) * (-4.0 * Sl_v - 1.25 * Del_c * Sigl_v)
            M103m1 = np.expm1((10.0 / 3.0) * np.log1p(dM_v))
            d_pref_F = (2.0 * nu_0 * dnu_v + dnu_v * dnu_v) * (1.0 + M103m1) + nu_0**2 * M103m1
            d_brack_F = (f1_c - f1_0) * xI + f1_c * xI * M23m1 + F_SO
            F_0_norm = nu_0**2 * (1.0 + f1_0 * xI)
            dF_inf_norm = d_pref_F * (1.0 + f1_c * xt + F_SO) + nu_0**2 * d_brack_F

            fH1 = 1.5 + X1_c + 1.5 * X1_c**2 - 2.0 * nu_c
            fH2 = 1.5 + X2_c + 1.5 * X2_c**2 - 2.0 * nu_c
            dm1_norm = X1_c**4 * nu_c**2 * (xt**9 / xI**5) * (1.0 + fH1 * xt)
            dm2_norm = X2_c**4 * nu_c**2 * (xt**9 / xI**5) * (1.0 + fH2 * xt)
            om_bar = Om * (1.0 - nu_c * xt)
            dS1_norm = dm1_norm / om_bar
            dS2_norm = dm2_norm / om_bar

            dE_dm1 = -0.5 * (X2_c - X1_c * X2_c / 3.0) * xt
            dE_dm2 = -0.5 * (X1_c - X1_c * X2_c / 3.0) * xt
            dE_dS1 = -(1.0 / 3.0) * (X2_c / M) * (4.0 * X1_c + 3.0 * X2_c) * xt**2.5
            dE_dS2 = -(1.0 / 3.0) * (X1_c / M) * (4.0 * X2_c + 3.0 * X1_c) * xt**2.5

            drhs_norm = (dF_inf_norm + (1.0 + dE_dm1) * dm1_norm + (1.0 + dE_dm2) * dm2_norm
                         + dE_dS1 * dS1_norm + dE_dS2 * dS2_norm)
            rhs_H_norm = F_0_norm + drhs_norm

            e1_0 = -0.75 - nu_0 / 12.0
            e1_c = -0.75 - nu_c / 12.0
            E_SO = (14.0 / 3.0) * Sl_v + 2.0 * Del_c * Sigl_v
            M53m1 = np.expm1((5.0 / 3.0) * np.log1p(dM_v))
            d_pref_E = dnu_v * (1.0 + M53m1) + nu_0 * M53m1
            d_brack_E = 2.0 * (e1_c - e1_0) * xI + 2.0 * e1_c * xI * M23m1 + 2.5 * (xt**1.5 / (M * M)) * E_SO
            E_0_norm = nu_0 * (1.0 + 2.0 * e1_0 * xI)
            dE_dxI_diff = d_pref_E * (1.0 + 2.0 * e1_c * xt + 2.5 * (xt**1.5 / (M * M)) * E_SO) + nu_0 * d_brack_E
            E_H_norm = E_0_norm + dE_dxI_diff

            ddpsi_dxI = (5.0 / 64.0) * (xI ** (-3.5)) * (dE_dxI_diff * F_0_norm - E_0_norm * drhs_norm) / (rhs_H_norm * F_0_norm)
            return [0.5 * E_H_norm * dm1_norm / rhs_H_norm,
                    0.5 * E_H_norm * dm2_norm / rhs_H_norm,
                    0.5 * E_H_norm * dS1_norm / rhs_H_norm,
                    0.5 * E_H_norm * dS2_norm / rhs_H_norm,
                    ddpsi_dxI]

        scales = np.array([x_end**5, x_end**5, x_end**3.5, x_end**3.5, x_end**1.5])
        y0 = np.array([0.1 * m1_0**4 * nu_0 * x_start**5, 0.1 * m2_0**4 * nu_0 * x_start**5,
                       (1.0 / 7.0) * m1_0**4 * nu_0 * x_start**3.5, (1.0 / 7.0) * m2_0**4 * nu_0 * x_start**3.5, 0.0]) / scales
        sol = solve_ivp(lambda xI, u: np.array(eval_parts(xI, *(u * scales)[:4])) / scales,
                        (x_start, x_end), y0, method="DOP853", rtol=1e-12, atol=1e-14)
        dpsi_ode = sol.y[4, -1] * scales[4]
        dpsi_4 = -(x_end**1.5 - x_start**1.5) / (32.0 * nu_0) * p4_v
        p5_num = (dpsi_ode - dpsi_4) / (-(x_end**2.5 - x_start**2.5) / (32.0 * nu_0))
        rel_err = abs(p5_num - p5_v) / abs(p5_v)
        assert rel_err < 1.0e-3, f"ODE 5PN check failed for q={q_test}: num={p5_num}, ana={p5_v}, rel={rel_err}"
        print(f"[PASS] Nonlinear ODE check (q={q_test:2.0f}, nu={nu_0:.4f}): psi_H5_ODE={p5_num:.6f} vs exact={p5_v:.6f} (O(x) rel_err={rel_err:.2e}).")

    # Verify 5PN leading quadrupolar tidal phase from E_tidal and F_tidal (matching Henry-Faye-Blanchet 2005.13367 Sec. VI)
    L1, L2 = Poly.var("L1"), Poly.var("L2")
    Lam_tilde = Fraction(16, 13) * ((1 + 11 * X2) * X1**4 * L1 + (1 + 11 * X1) * X2**4 * L2)
    e5_tid = -9 * (X2 * X1**4 * L1 + X1 * X2**4 * L2)
    f5_tid = 6 * ((1 + 2 * X2) * X1**4 * L1 + (1 + 2 * X1) * X2**4 * L2)
    Q5_tid = 6 * e5_tid - f5_tid
    psi5_tid = -Q5_tid
    Psi5_tid = 4 * Q5_tid
    assert psi5_tid == Fraction(39, 8) * Lam_tilde
    assert Psi5_tid == Fraction(-39, 2) * Lam_tilde
    print("[PASS] 5PN leading quadrupolar tidal phase verified from E_tidal & F_tidal: psi_5^tid = +(39/8) Lambda_tilde, Psi_5^SPA,tid = -(39/2) Lambda_tilde.")

    return psi_H4, psi_H5, Psi_H4_log, Psi_H5


# ==============================================================================
# 4. GW CYCLE BUDGETS (LIGO/Virgo, ET, LISA) — EXTENDING TABLE I OF 2304.11185
# ==============================================================================
def verify_gw_cycles(e_coeffs, psi_coeffs, psi_H4, psi_H5, a6_BMMS, a6_PB, a6_g3, delta_e5_inin_minus_PB):
    print("\n" + "=" * 78)
    print("SECTION 4: GW CYCLE BUDGETS (LIGO/Virgo, ET, LISA)")
    print("=" * 78)

    GMsun_c3 = 4.9254909476412675e-6  # exact IAU 2015 nominal GM_sun / c^3 [s]
    PI = math.pi
    GE = 0.5772156649015328606
    L2 = math.log(2.0)
    L3 = math.log(3.0)

    a6_BMMS_v = a6_BMMS.eval_float({"pi": PI})
    a6_PB_v = a6_PB.eval_float({"pi": PI})
    a6_g3_v = a6_g3.eval_float({"pi": PI})
    a6_in_v = a6_PB_v + float(delta_e5_inin_minus_PB) / 3.0

    # Pure E_5PN contribution to psi_5
    e5_L = e_coeffs[5].collect_var("Lx").get(1, Poly())
    e5_0 = e_coeffs[5].collect_var("Lx").get(0, Poly())
    psi5_E5 = -6 * e5_0 + Fraction(7, 5) * e5_L - 6 * e5_L * Lx

    # Verify Table I of 2304.11185 (4PN and 4.5PN entries match to <= 0.004 cycles)
    ref_4_45 = {
        "LIGO 1.4+1.4":  (-0.107, 0.098),
        "LIGO 10+10":    (-0.064, 0.118),
        "ET 1.4+1.4":    (-0.120, 0.140),
        "ET 500+500":    (-0.040, 0.100),
        "LISA 1e5+1e5":  (-0.120, 0.140),
        "LISA 1e7+1e7":  (-0.013, 0.065),
    }

    systems = [
        ("LIGO 1.4+1.4",        1.4,  1.4,   30.0,  1e3,  400.0),
        ("LIGO 10+10",          10.0, 10.0,  30.0,  1e3,  0.0),
        ("ET 1.4+1.4",          1.4,  1.4,   1.0,   1e4,  400.0),
        ("ET 500+500",          500., 500.,  1.0,   1e4,  0.0),
        ("LISA 1e5+1e5",        1e5,  1e5,   1e-4,  1e-1, 0.0),
        ("LISA 1e7+1e7",        1e7,  1e7,   1e-4,  1e-1, 0.0),
        ("ET 10+100 (q=10)",    10.0, 100.0, 1.0,   1e4,  0.0),
        ("LISA 1e4+1e5 (q=10)", 1e4,  1e5,   1e-4,  1e-1, 0.0),
        ("LISA 1e4+1e6 (q=100)",1e4,  1e6,   1e-4,  1e-1, 0.0),
    ]

    hdr = f"{'System':22s} | {'4PN':>7s} {'4.5PN':>7s} | {'5PN_kn(PB)':>10s} {'PB-BMMS':>8s} {'g3-PB':>8s} {'in-PB':>8s} {'E5(PB)':>8s} {'H22_5PN':>8s} {'Hor4PN':>8s} {'Hor5PN':>8s} {'Tidal':>8s}"
    print(hdr)
    print("-" * len(hdr))
    for name, m1, m2, fmin, fmax, lam in systems:
        M = m1 + m2
        nu_v = (m1 * m2) / (M * M)
        f_isco = 1.0 / (6.0**1.5 * PI * M * GMsun_c3)
        f_hi = min(fmax, f_isco)
        x_lo = (PI * M * GMsun_c3 * fmin) ** (2.0 / 3.0)
        x_hi = (PI * M * GMsun_c3 * f_hi) ** (2.0 / 3.0)

        def dN_order(poly, k_half, a6v=0.0):
            def f(x):
                vals = {"nu": nu_v, "pi": PI, "gE": GE, "ln2": L2, "ln3": L3, "Lx": math.log(x),
                        "a6nu2": a6v, "dF5_nu": 0.0, "dF5_ln": 0.0}
                return -(x ** (k_half / 2.0 - 2.5) / (32.0 * nu_v)) * poly.eval_float(vals)
            return (f(x_hi) - f(x_lo)) / PI

        n4 = dN_order(psi_coeffs[8], 8)
        n45 = dN_order(psi_coeffs[9], 9)
        if name in ref_4_45:
            assert abs(n4 - ref_4_45[name][0]) < 0.005, f"4PN cycle mismatch on {name}"
            assert abs(n45 - ref_4_45[name][1]) < 0.005, f"4.5PN cycle mismatch on {name}"

        n5_bmms = dN_order(psi_coeffs[10], 10, a6_BMMS_v)
        n5_pb = dN_order(psi_coeffs[10], 10, a6_PB_v)
        n5_g3 = dN_order(psi_coeffs[10], 10, a6_g3_v)
        n5_in = dN_order(psi_coeffs[10], 10, a6_in_v)
        n5_E5 = dN_order(psi5_E5, 10, a6_PB_v)
        n5_h22 = (-8.0 * nu_v * (x_hi**2.5 - x_lo**2.5)) / PI
        n4_H = dN_order(psi_H4, 8)
        n5_H = dN_order(psi_H5, 10)
        n5_tid = (-(x_hi**2.5 - x_lo**2.5) / (32.0 * nu_v) * (39.0 / 8.0) * lam) / PI

        print(f"{name:22s} | {n4:+7.3f} {n45:+7.3f} | {n5_pb:+10.5f} {n5_pb-n5_bmms:+8.5f} {n5_g3-n5_pb:+8.5f} {n5_in-n5_pb:+8.5f} {n5_E5:+8.5f} {n5_h22:+8.5f} {n4_H:+8.5f} {n5_H:+8.5f} {n5_tid:+8.4f}")

    print("\n[PASS] All 4PN & 4.5PN benchmark cycle counts match Blanchet et al. (2304.11185 Table I) within rounding.")


def main():
    t0 = time.time()
    e_coeffs, a6_BMMS, a6_PB, a6_g3, delta_e5_inin_minus_PB = verify_5pn_binding_energy()
    Q_ser, psi_coeffs, spa_coeffs, X_rat_fixed = verify_5pn_phasing(e_coeffs, a6_BMMS, a6_PB, a6_g3)
    psi_H4, psi_H5, Psi_H4_log, Psi_H5 = verify_5pn_horizon_and_tidal()
    verify_gw_cycles(e_coeffs, psi_coeffs, psi_H4, psi_H5, a6_BMMS, a6_PB, a6_g3, delta_e5_inin_minus_PB)
    print(f"\nALL VERIFICATION CHECKS PASSED (exit 0) in {time.time() - t0:.2f} s.")


if __name__ == "__main__":
    main()
