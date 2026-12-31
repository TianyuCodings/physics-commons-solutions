#!/usr/bin/env python3
"""
Independent self-contained verification script for PC-000040:
  Complete Off-Shell Positive Definiteness of the Entire Polar (l >= 1) Sector
  (Both Z2-Odd and Z2-Even) and Exact Darboux-Cokernel Resolution for 4D
  Constrained Two-Boundary Reissner-Nordstrom Wormholes.

Dependencies: Python 3 standard library + numpy + scipy ONLY. No network access.
Exit code: 0 if and only if all 8 verification blocks pass.

Verification blocks:
  [1] First-principles 4D Einstein-Maxwell (-sqrt(g)*R + sqrt(g)*F_dual^2) bulk
      action (both integrated and pointwise ADM+Maxwell equality with zero
      dropped radial total derivatives), full Gauss-Codazzi moving-brane
      boundary action, exact l=1 residual Regge-Wheeler diffeomorphism
      invariance (both static and dynamic w_n > 0, including rigid center-of-mass
      translation and exact kernel-saddle match), DIRECT end-to-end raw 4D
      geometric action vs. reduced Z2-even action on smooth non-zero-throat
      profiles (at both optimal xi and fixed xi=0 with dK!=0, including r0!=1),
      and raw 4D axial ADM+Maxwell+brane cancellation (-2/r0 + 2/r0 === 0).
  [2] Exact multivariate polynomial reduction (fractions.Fraction): shift/lapse
      elimination, canonical variable Y = H0 + (r*f'/(2f))*K, exact unified
      boundary identity I_bdy^{(2)} + I_{IBP,K} === (1/2)*r0*f0*Y0^2
      - (r0*L/2)*Y0*Kbar - (2Q/r0)*u40*Kbar + (r0/2)*A_K*Kbar^2 (covering BOTH
      Z2-odd exact xi-cancellation and Z2-even exact xi-absorption into
      Kbar = K0 + 2*xi/r0 with A_K > 0), exact C_KK > 0, P_{11} > 0, and
      det(P) = 4*r^2*f^4*(L-2)/CKK.
  [3] Theorem 2 (l = 1 polar, BOTH Z2-odd and Z2-even, zero gauge fixing):
      exact polynomial proof that Y decouples identically in BOTH bulk and
      Z2-even boundary term under phi = u4 - 2*Q*f/(r*f' + 2*r^2*w^2) * Y;
      235/235 strictly positive exact rational Bernstein coefficients for
      Z2-odd Q_{phi,clean} > 0; exact Z2-even b_phi(r0), near-extremal Riccati
      ODE 2*W'-W^2/p+q === 0, Riccati shift W_phi(r) = 8*f^2*u^4*E1 /
      (r*(E1 + 4*f*u^2)*CKK_1) with 704/704 strictly positive exact rational
      Bernstein coefficients for Q_{phi,eff} > 0.
  [4] Base cases (Q = 0, all l >= 2, BOTH Z2-odd and Z2-even):
      90/90 strictly positive Bernstein coeffs for Z2-odd Q_{Y,clean} > 0;
      exact Z2-even B_{clean,00}(r0; 0) = -4*r0*L^2*(L-2)/(9*(3*D_l+L-4)*CKK_0),
      exact Riccati shift W_Y(r) = 4*r0^2*f^2*L^2*(L-2)/(r*(3*D_l+L-4)*CKK_0)
      (also checked directly at r0 = 2.5), and 264/264 strictly positive
      Bernstein coeffs for Z2-even Q_{Y,eff} > 0.
  [5] General-symbolic (M, Q, L, W) large-r asymptotic diagonalization:
      exact Laurent series for all 10 entries of R_clean (both W = 0 and W > 0),
      proving D(r)^{-1} R_clean(r; Q) D(r)^{-1} = I_4 + O(r^{-1}) uniformly on
      Q in [0, Q_1] with (M, Q)-independent weights D(r)^2, PLUS exact symbolic
      Laurent boundedness of T(r) = A_P A_Y^{-1} proving rigorous large-r IBP
      decay of Psi_* and d_*Psi_* for both W = 0 and W > 0.
  [6] Self-contained exact 4D=4D solution-space isomorphism & zero-mode
      nonexistence certificates (l >= 2, BOTH Z2-odd and Z2-even):
      - Exact polynomial proof that all 5 bulk EL eqs of L_RN^{(2)} vanish
        identically on the 4-ODE RN system, exact |det(A_P)|, |det(A_Y)| > 0,
        exact symbolic derivation of (-d_*^2 + V^+ + w^2) Psi = 0 with V12===V21
        and exact Chandrasekhar match tr(V^+)===V1^++V2^+, det(V^+)===V1^+*V2^+.
      - Self-contained exact rational Sylvester Bernstein proof of
        V^+(r) > (3/2)*(f/r^2)*I_2 (106/106 pos tr + 185/185 pos det) and exact
        polynomial identities proving (3/2)*(f/r^2) < V_{1,2}^+(r) < M_{V,l}.
      - Z2-odd certificates: (c0, c1, alpha), 16/16 positive Bernstein proof of
        r0*c0/(1+alpha^2) >= L/2 + 2, gap poly, exact monotonicity proving
        2*c0*c1/(1+alpha^2)^2 >= 45 > 1.
      - Z2-even certificates: exact multivariate polynomial proof of Natural BC
        === T2(r0) @ Robin_BC(Zg, Ze) with det(T2) === r0*(L-2)/A_K > 0 (and
        det(T2_tilde) === 4*r0*sqrt(L-2)/(L*A_K) in Psi basis; also checked at
        r0 = 2.5), plus 28/28 positive exact rational Bernstein proof of
        3/2 + 2*u^2*(r*f' - 3*f - 2*f*u^2) >= 3/4 > 0 (so V^+ + diag(0, dV22)
        >= (3/4)*(f/r^2)*I_2 > 0 purely algebraically).
  [7] Direct P1 FEM coercivity check across l in {1,2,3,5}, Q/r0 <= 0.999,
      w_n*r0 in {0, 1, 10} for ALL 120 parameter points (60 Z2-odd Dirichlet +
      60 Z2-even free-boundary, confirming strict positivity despite indefinite
      throat boundary matrices in Z2-even).
  [8] Theorem 5 (Exact Darboux-Cokernel Theorem): exact symbolic l = 1 Darboux
      map (det T === P_phi, T_{01} < 0, T_{00} >= 1/7 via 100/100 Bernstein),
      Q = 0 Schwarzschild (l >= 2) and coupled 2-channel RN (l = 2) Darboux
      maps, direct sign-verified quadrature on phi(r0)=+1, explicit cokernel
      violation on #9380's trial functions and Robin ground states, and
      elimination of #9380's negative Robin eigenvalues upon projecting onto
      int W^T Psi dr = 0.
"""

from fractions import Fraction as F
import time
import numpy as np
from numpy.polynomial.legendre import leggauss, legval, legder
from scipy.integrate import quad
from scipy.linalg import eigh


# =============================================================================
# EXACT MULTIVARIATE POLYNOMIAL AND LAURENT SERIES ENGINE (stdlib Fraction)
# =============================================================================

class Poly:
    """Exact sparse multivariate polynomial over Q (fractions.Fraction)."""
    __slots__ = ("vars", "terms")

    def __init__(self, variables, terms=None):
        self.vars = tuple(variables)
        self.terms = {}
        if terms:
            for exp, coeff in terms.items():
                c = coeff if isinstance(coeff, F) else F(coeff)
                if c != 0:
                    self.terms[tuple(exp)] = c

    @staticmethod
    def const(variables, val):
        n = len(variables)
        return Poly(variables, {(0,) * n: F(val)}) if val != 0 else Poly(variables)

    @staticmethod
    def var(variables, name):
        idx = variables.index(name)
        exp = [0] * len(variables)
        exp[idx] = 1
        return Poly(variables, {tuple(exp): F(1)})

    def is_zero(self):
        return len(self.terms) == 0

    def __neg__(self):
        return Poly(self.vars, {e: -c for e, c in self.terms.items()})

    def __add__(self, other):
        if not isinstance(other, Poly):
            other = Poly.const(self.vars, other)
        res = dict(self.terms)
        for e, c in other.terms.items():
            nv = res.get(e, F(0)) + c
            if nv == 0:
                res.pop(e, None)
            else:
                res[e] = nv
        return Poly(self.vars, res)

    __radd__ = __add__

    def __sub__(self, other):
        if not isinstance(other, Poly):
            other = Poly.const(self.vars, other)
        return self + (-other)

    def __rsub__(self, other):
        return Poly.const(self.vars, other) + (-self)

    def __mul__(self, other):
        if not isinstance(other, Poly):
            c = F(other)
            if c == 0:
                return Poly(self.vars)
            return Poly(self.vars, {e: v * c for e, v in self.terms.items()})
        if self.is_zero() or other.is_zero():
            return Poly(self.vars)
        res = {}
        for e1, c1 in self.terms.items():
            for e2, c2 in other.terms.items():
                e = tuple(a + b for a, b in zip(e1, e2))
                nv = res.get(e, F(0)) + c1 * c2
                if nv == 0:
                    res.pop(e, None)
                else:
                    res[e] = nv
        return Poly(self.vars, res)

    __rmul__ = __mul__

    def __pow__(self, n):
        assert isinstance(n, int) and n >= 0
        res = Poly.const(self.vars, 1)
        base = self
        k = n
        while k > 0:
            if k & 1:
                res = res * base
            k >>= 1
            if k > 0:
                base = base * base
        return res

    def diff(self, var_name):
        idx = self.vars.index(var_name)
        res = {}
        for e, c in self.terms.items():
            if e[idx] > 0:
                ne = list(e)
                ne[idx] -= 1
                res[tuple(ne)] = c * e[idx]
        return Poly(self.vars, res)

    def subs(self, mapping):
        res = Poly(self.vars)
        var_polys = [mapping.get(v, Poly.var(self.vars, v)) for v in self.vars]
        for e, c in self.terms.items():
            term = Poly.const(self.vars, c)
            for idx, p in enumerate(e):
                if p > 0:
                    term = term * (var_polys[idx] ** p)
            res = res + term
        return res

    def __str__(self):
        if not self.terms:
            return "0"
        parts = []
        for e in sorted(self.terms.keys(), reverse=True):
            c = self.terms[e]
            mons = []
            for v, p in zip(self.vars, e):
                if p == 1:
                    mons.append(v)
                elif p > 1:
                    mons.append(f"{v}^{p}")
            if not mons:
                parts.append(str(c))
            elif c == 1:
                parts.append("*".join(mons))
            elif c == -1:
                parts.append("-" + "*".join(mons))
            else:
                parts.append(f"{c}*" + "*".join(mons))
        return " + ".join(parts).replace("+ -", "- ")


def _mat_mul(A, B, zero):
    n = len(A)
    return [[sum((A[i][k] * B[k][j] for k in range(n)), zero) for j in range(n)] for i in range(n)]


def _mat_tr(A):
    n = len(A)
    return [[A[j][i] for j in range(n)] for i in range(n)]


def _strip_var(p, idx):
    k = 0
    while not p.is_zero():
        if any(e[idx] == 0 for e in p.terms):
            break
        p = Poly(p.vars, {tuple(e[i] - (1 if i == idx else 0) for i in range(len(e))): c
                          for e, c in p.terms.items()})
        k += 1
    return k, p


class QLW:
    """Exact rational function p(M,Q,L,W) / (L^a * (L-2)^b * W^c)."""
    __slots__ = ("p", "a", "b", "c")
    V = ("M", "Q", "L", "W")

    def __init__(self, p, a=0, b=0, c=0):
        if not isinstance(p, Poly):
            p = Poly.const(QLW.V, p)
        if p.is_zero():
            self.p = p
            self.a = self.b = self.c = 0
        else:
            while a > 0 and all(e[2] >= 1 for e in p.terms):
                p = Poly(QLW.V, {(e[0], e[1], e[2] - 1, e[3]): v for e, v in p.terms.items()})
                a -= 1
            while c > 0 and all(e[3] >= 1 for e in p.terms):
                p = Poly(QLW.V, {(e[0], e[1], e[2], e[3] - 1): v for e, v in p.terms.items()})
                c -= 1
            self.p = p
            self.a = a
            self.b = b
            self.c = c

    def is_zero(self):
        return self.p.is_zero()

    def __neg__(self):
        return QLW(-self.p, self.a, self.b, self.c)

    def __add__(self, o):
        if isinstance(o, SeriesQLW):
            return NotImplemented
        if not isinstance(o, QLW):
            o = QLW(o)
        if self.is_zero():
            return o
        if o.is_zero():
            return self
        Lp = Poly.var(QLW.V, "L")
        Wp = Poly.var(QLW.V, "W")
        Lm2 = Lp - 2
        na, nb, nc = max(self.a, o.a), max(self.b, o.b), max(self.c, o.c)
        p1 = self.p * (Lp ** (na - self.a)) * (Lm2 ** (nb - self.b)) * (Wp ** (nc - self.c))
        p2 = o.p * (Lp ** (na - o.a)) * (Lm2 ** (nb - o.b)) * (Wp ** (nc - o.c))
        return QLW(p1 + p2, na, nb, nc)

    __radd__ = __add__

    def __sub__(self, o):
        if isinstance(o, SeriesQLW):
            return NotImplemented
        if not isinstance(o, QLW):
            o = QLW(o)
        return self + (-o)

    def __rsub__(self, o):
        if isinstance(o, SeriesQLW):
            return NotImplemented
        if not isinstance(o, QLW):
            o = QLW(o)
        return o + (-self)

    def __mul__(self, o):
        if isinstance(o, SeriesQLW):
            return NotImplemented
        if not isinstance(o, QLW):
            o = QLW(o)
        return QLW(self.p * o.p, self.a + o.a, self.b + o.b, self.c + o.c)

    __rmul__ = __mul__

    def inv_lead(self):
        """Invert leading Laurent coefficient c0 * L^da * (L-2)^db * W^dc."""
        p = self.p
        assert all(e[0] == 0 and e[1] == 0 for e in p.terms)
        dc = min(e[3] for e in p.terms)
        p = Poly(QLW.V, {(0, 0, e[2], e[3] - dc): v for e, v in p.terms.items()})
        assert all(e[3] == 0 for e in p.terms)
        da = min(e[2] for e in p.terms)
        p = Poly(QLW.V, {(0, 0, e[2] - da, 0): v for e, v in p.terms.items()})
        db = 0
        while True:
            val2 = sum(v * (F(2) ** e[2]) for e, v in p.terms.items())
            if val2 != 0:
                break
            deg = max(e[2] for e in p.terms)
            cs = [p.terms.get((0, 0, k, 0), F(0)) for k in range(deg + 1)]
            q = [F(0)] * deg
            rem = cs[deg]
            q[deg - 1] = rem
            for k in range(deg - 1, 0, -1):
                rem = cs[k] + 2 * rem
                q[k - 1] = rem
            assert cs[0] + 2 * rem == 0
            p = Poly(QLW.V, {(0, 0, k, 0): q[k] for k in range(deg) if q[k] != 0})
            db += 1
        assert len(p.terms) == 1 and (0, 0, 0, 0) in p.terms
        c0 = p.terms[(0, 0, 0, 0)]
        Lp = Poly.var(QLW.V, "L")
        Wp = Poly.var(QLW.V, "W")
        Lm2 = Lp - 2
        num = Poly.const(QLW.V, F(1) / c0)
        na, nb, nc = self.a - da, self.b - db, self.c - dc
        ra, pa = (-na, 0) if na < 0 else (0, na)
        rb, pb = (-nb, 0) if nb < 0 else (0, nb)
        rc, pc = (-nc, 0) if nc < 0 else (0, nc)
        return QLW(num * (Lp ** pa) * (Lm2 ** pb) * (Wp ** pc), ra, rb, rc)

    def simplify(self):
        p, a, b, c = self.p, self.a, self.b, self.c
        while b > 0:
            rem = Poly(QLW.V)
            for (em, eq, el, ew), v in p.terms.items():
                rem = rem + Poly(QLW.V, {(em, eq, 0, ew): v * (F(2) ** el)})
            if not rem.is_zero():
                break
            slices = {}
            for (em, eq, el, ew), v in p.terms.items():
                slices.setdefault((em, eq, ew), {})[el] = v
            new_t = {}
            for (em, eq, ew), d_el in slices.items():
                deg = max(d_el.keys())
                rem_c = d_el.get(deg, F(0))
                new_t[(em, eq, deg - 1, ew)] = rem_c
                for k in range(deg - 1, 0, -1):
                    rem_c = d_el.get(k, F(0)) + 2 * rem_c
                    if rem_c != 0:
                        new_t[(em, eq, k - 1, ew)] = rem_c
            p = Poly(QLW.V, new_t)
            b -= 1
        return QLW(p, a, b, c)

    def __eq__(self, o):
        if not isinstance(o, QLW):
            o = QLW(o)
        return (self - o).is_zero()

    def __str__(self):
        s = self.simplify()
        den_parts = []
        if s.a:
            den_parts.append(f"L^{s.a}" if s.a > 1 else "L")
        if s.b:
            den_parts.append(f"(L-2)^{s.b}" if s.b > 1 else "(L-2)")
        if s.c:
            den_parts.append(f"W^{s.c}" if s.c > 1 else "W")
        return f"({s.p})" if not den_parts else f"({s.p}) / ({'*'.join(den_parts)})"


class SeriesQLW:
    """Truncated Laurent series in eps = 1/r with coefficients in QLW."""
    def __init__(self, coeffs, order=10):
        self.order = order
        self.c = {k: v for k, v in coeffs.items() if k <= order and not v.is_zero()}

    @staticmethod
    def const(v, order=10):
        return SeriesQLW({0: v if isinstance(v, QLW) else QLW(v)}, order)

    @staticmethod
    def eps_pow(k, v=1, order=10):
        return SeriesQLW({k: v if isinstance(v, QLW) else QLW(v)}, order)

    def val(self):
        return min(self.c.keys()) if self.c else self.order + 1

    def lead(self):
        if not self.c:
            return None, QLW(0)
        k = min(self.c.keys())
        return k, self.c[k]

    def __neg__(self):
        return SeriesQLW({k: -v for k, v in self.c.items()}, self.order)

    def __add__(self, o):
        if not isinstance(o, SeriesQLW):
            o = SeriesQLW.const(o, self.order)
        ord_ = min(self.order, o.order)
        res = dict(self.c)
        for k, v in o.c.items():
            if k <= ord_:
                res[k] = res.get(k, QLW(0)) + v
        return SeriesQLW(res, ord_)

    __radd__ = __add__

    def __sub__(self, o):
        if not isinstance(o, SeriesQLW):
            o = SeriesQLW.const(o, self.order)
        return self + (-o)

    def __mul__(self, o):
        if not isinstance(o, SeriesQLW):
            o = SeriesQLW.const(o, self.order)
        v1, v2 = self.val(), o.val()
        ord_ = min(self.order + v2, o.order + v1)
        res = {}
        for k1, p1 in self.c.items():
            for k2, p2 in o.c.items():
                k = k1 + k2
                if k <= ord_:
                    res[k] = res.get(k, QLW(0)) + p1 * p2
        return SeriesQLW(res, ord_)

    __rmul__ = __mul__


def _s_inv(s):
    k0, c0 = s.lead()
    inv_c0 = c0.inv_lead()
    rel = s.order - k0
    u = SeriesQLW({k - k0: v * inv_c0 for k, v in s.c.items() if k > k0}, rel)
    res = SeriesQLW.const(1, rel)
    uk = SeriesQLW.const(1, rel)
    for _ in range(1, rel + 1):
        uk = uk * (-u)
        if not uk.c:
            break
        res = res + uk
    return SeriesQLW({k - k0: v * inv_c0 for k, v in res.c.items()}, rel - k0)


def _s_ddr(s):
    return SeriesQLW({k + 1: v * QLW(-k) for k, v in s.c.items() if k != 0 and k + 1 <= s.order + 1},
                     s.order + 1)


# =============================================================================
# SHARED NUMERICAL HELPERS FOR THE REDUCED POLAR ACTION & BOUNDARY MATRIX
# =============================================================================

def eval_L_RN_matrix(r, M, Q, L, w):
    """Exact 8x8 symmetric matrix of L_RN^{(2)} on [H0, K, u4, H0', K', u4', H2, H1t]."""
    f = 1.0 - 2.0 * M / r + Q * Q / (r * r)
    u = Q / r
    w2 = r * r * w * w
    Mm = np.zeros((8, 8))
    def ss(i, j, v):
        Mm[i, j] = v
        Mm[j, i] = v
    ss(0, 0, 0.5 * (1.0 - u * u))
    ss(0, 1, 0.25 * (L + 2.0))
    ss(0, 2, -u / r)
    ss(0, 3, 0.5 * r * f)
    ss(0, 4, 0.25 * r * (1.0 + f - u * u))
    ss(0, 6, 0.25 * L)
    ss(1, 1, 2.0 * u * u - 0.5 * w2 / f)
    ss(1, 2, -2.0 * u / r)
    ss(1, 3, r * f)
    ss(1, 6, 0.25 * (2.0 - L) - u * u - 0.5 * w2 / f)
    ss(1, 7, 0.5 * (1.0 - 3.0 * f - u * u) * w2 / (r * f))
    ss(2, 2, 2.0 / (r * r) + 2.0 * w * w / (L * f))
    ss(2, 6, u / r)
    ss(3, 4, 0.5 * r * r * f)
    ss(3, 6, -0.5 * r * f)
    ss(4, 4, -0.5 * r * r * f)
    ss(4, 6, 0.25 * r * (1.0 + f - u * u))
    ss(4, 7, -w2)
    ss(5, 5, 2.0 * f / L)
    ss(6, 6, -0.5 * (1.0 - u * u))
    ss(6, 7, w2 / r)
    ss(7, 7, 0.5 * L * w * w)
    return Mm


def eval_reduced_4x4(r, M, Q, L, w):
    """Exact 4x4 reduced bulk matrix on [Y, u4, Y', u4'] after eliminating (H1t, H2, K)."""
    f = 1.0 - 2.0 * M / r + Q * Q / (r * r)
    fp = 2.0 * M / (r * r) - 2.0 * Q * Q / (r ** 3)
    fpp = -4.0 * M / (r ** 3) + 6.0 * Q * Q / (r ** 4)
    u = Q / r
    w2 = r * r * w * w
    Mm = eval_L_RN_matrix(r, M, Q, L, w)
    if w != 0.0:
        M1 = Mm[:7, :7] - np.outer(Mm[:7, 7], Mm[7, :7]) / Mm[7, 7]
    else:
        M1 = Mm[:7, :7].copy()
    S = M1[:6, :6] - np.outer(M1[:6, 6], M1[6, :6]) / M1[6, 6]
    g = 0.5 * r * fp / f
    gp = 0.5 * (fp + r * fpp) / f - 0.5 * r * fp * fp / (f * f)
    T = np.zeros((6, 6))
    T[0, 0] = 1.0; T[0, 4] = -g
    T[1, 4] = 1.0
    T[2, 1] = 1.0
    T[3, 2] = 1.0; T[3, 4] = -gp; T[3, 5] = -g
    T[4, 5] = 1.0
    T[5, 3] = 1.0
    SYK = T.T @ S @ T
    S_Kp_Y = 0.25 * r * (L + 2.0 * f)
    dS_Kp_Y = 0.25 * (L + 2.0 * f + 2.0 * r * fp)
    S_Kp_u4 = Q / r
    dS_Kp_u4 = -Q / (r * r)
    num_KpK = 4.0 * w2 + L * (1.0 + f - u * u) + 2.0 * f * (1.0 - 3.0 * f + u * u)
    dnum_KpK = (8.0 * r * w * w + L * (fp + 2.0 * u * u / r)
                + 2.0 * fp * (1.0 - 6.0 * f + u * u) - 4.0 * f * u * u / r)
    dS_Kp_K = -((num_KpK + r * dnum_KpK) * f - r * num_KpK * fp) / (8.0 * f * f)
    A = SYK[:5, :5].copy()
    A[4, 4] -= dS_Kp_K
    A[4, 0] -= dS_Kp_Y; A[0, 4] = A[4, 0]
    A[4, 2] -= S_Kp_Y;  A[2, 4] = A[4, 2]
    A[4, 1] -= dS_Kp_u4; A[1, 4] = A[4, 1]
    A[4, 3] -= S_Kp_u4;  A[3, 4] = A[4, 3]
    Red = A[:4, :4] - np.outer(A[:4, 4], A[4, :4]) / A[4, 4]
    return Red, A[4, 4]


def eval_B_even(r0, Q, L, w):
    """Exact 2x2 Z2-even throat boundary matrix on [Y(r0), u4(r0)] after eliminating Kbar."""
    u = Q / r0
    f0 = (1.0 - u * u) / 3.0
    w2 = r0 * r0 * w * w
    AK = w2 / f0 + L - 1.0 + 2.0 * u * u
    c_YK = -0.5 * r0 * L
    c_uK = -2.0 * Q / r0
    c_KK = 0.5 * r0 * AK
    return np.array([
        [0.5 * r0 * f0 - (c_YK ** 2) / (4.0 * c_KK), -(c_YK * c_uK) / (4.0 * c_KK)],
        [-(c_YK * c_uK) / (4.0 * c_KK), -(c_uK ** 2) / (4.0 * c_KK)],
    ])


# =============================================================================
# BLOCK 1: FIRST-PRINCIPLES 4D BULK, POINTWISE ADM, MOVING-BRANE & DIFFEOS
# =============================================================================

def run_block_1():
    print("=" * 78)
    print("[BLOCK 1] First-principles 4D bulk, pointwise ADM, moving-brane & l=1 diffeo")
    print("=" * 78)

    # 1A: Full 4D bulk action int sqrt(g)*(-R + F_dual^2) vs L_RN^{(2)}
    for r0, Q, l, w in [(1.0, 0.5, 2, 1.0), (1.0, 0.5, 1, 1.0),
                        (1.0, 0.5, 2, 0.0), (3.0, 0.0, 2, 1.0)]:
        M = (r0 ** 2 + 2.0 * Q ** 2) / (3.0 * r0)
        L = l * (l + 1)
        ra, rb = r0 + 0.15, r0 + 0.95
        c_leg = np.zeros(l + 1)
        c_leg[l] = np.sqrt((2 * l + 1) / 2.0)
        c_dleg = legder(c_leg, 1)
        c_ddleg = legder(c_leg, 2)
        u_q, wu_q = leggauss(max(12, 2 * l + 6))
        sin_q = np.sqrt(1.0 - u_q ** 2)
        cos_q = u_q
        Y_q = legval(u_q, c_leg)
        dY_q = -sin_q * legval(u_q, c_dleg)
        ddY_q = (sin_q ** 2) * legval(u_q, c_ddleg) - cos_q * legval(u_q, c_dleg)
        if w > 0:
            n_t = 12
            phi_q = np.linspace(0.0, 2.0 * np.pi, n_t, endpoint=False)
            wphi_q = np.full(n_t, 1.0 / n_t)
            norm_t = 2.0
        else:
            phi_q = np.array([0.0])
            wphi_q = np.array([1.0])
            norm_t = 1.0
        cos_t = np.cos(phi_q)
        sin_t = np.sin(phi_q)

        cs = [0.7, -0.5, 0.9, 0.4, -0.6]
        ks = [1.0, 1.3, 0.8, 1.7, 1.1]

        def prof(r, idx):
            x = (r - ra) / (rb - ra)
            dx = 1.0 / (rb - ra)
            b = 64.0 * (x * (1.0 - x)) ** 3
            db = 64.0 * 3.0 * (x * (1.0 - x)) ** 2 * (1.0 - 2.0 * x) * dx
            ddb = 64.0 * (6.0 * x * (1.0 - x) * (1.0 - 2.0 * x) ** 2 - 6.0 * (x * (1.0 - x)) ** 2) * dx ** 2
            e = np.exp(-ks[idx] * x)
            de = -ks[idx] * dx * e
            dde = (ks[idx] * dx) ** 2 * e
            c0 = cs[idx]
            return c0 * b * e, c0 * (db * e + b * de), c0 * (ddb * e + 2.0 * db * de + b * dde)

        def L_4D_exact(it, iu, r, eps):
            c = cos_t[it]; s = sin_t[it]
            Y = Y_q[iu]; dY = dY_q[iu]; ddY = ddY_q[iu]
            st = sin_q[iu]; ct = cos_q[iu]
            H0, H0p, H0pp = prof(r, 0); H2, H2p, H2pp = prof(r, 1)
            K, Kp, Kpp = prof(r, 2); H1, H1p, H1pp = prof(r, 3)
            u4, u4p, _ = prof(r, 4)
            fv = 1.0 - 2.0 * M / r + Q * Q / (r * r)
            fpv = 2.0 * M / (r * r) - 2.0 * Q * Q / (r ** 3)
            fppv = -4.0 * M / (r ** 3) + 6.0 * Q * Q / (r ** 4)
            g = np.zeros((4, 4)); dg = np.zeros((4, 4, 4)); d2g = np.zeros((4, 4, 4, 4))

            def add_t(m, n, R0, R1, R2, T0, T1, T2, S0, S1, S2):
                pairs = [(m, n)] if m == n else [(m, n), (n, m)]
                for a, b in pairs:
                    g[a, b] += R0 * T0 * S0
                    dg[0, a, b] += R0 * T1 * S0; dg[1, a, b] += R1 * T0 * S0; dg[2, a, b] += R0 * T0 * S1
                    d2g[0, 0, a, b] += R0 * T2 * S0; d2g[1, 1, a, b] += R2 * T0 * S0; d2g[2, 2, a, b] += R0 * T0 * S2
                    d2g[0, 1, a, b] += R1 * T1 * S0; d2g[1, 0, a, b] += R1 * T1 * S0
                    d2g[0, 2, a, b] += R0 * T1 * S1; d2g[2, 0, a, b] += R0 * T1 * S1
                    d2g[1, 2, a, b] += R1 * T0 * S1; d2g[2, 1, a, b] += R1 * T0 * S1

            add_t(0, 0, fv, fpv, fppv, 1, 0, 0, 1, 0, 0)
            add_t(0, 0, -eps * fv * H0, -eps * (fpv * H0 + fv * H0p),
                  -eps * (fppv * H0 + 2 * fpv * H0p + fv * H0pp), c, -w * s, -w * w * c, Y, dY, ddY)
            invf = 1.0 / fv; invfp = -fpv / (fv * fv); invfpp = 2 * fpv * fpv / (fv ** 3) - fppv / (fv * fv)
            add_t(1, 1, invf, invfp, invfpp, 1, 0, 0, 1, 0, 0)
            add_t(1, 1, eps * H2 * invf, eps * (H2p * invf + H2 * invfp),
                  eps * (H2pp * invf + 2 * H2p * invfp + H2 * invfpp), c, -w * s, -w * w * c, Y, dY, ddY)
            add_t(0, 1, -eps * w * H1, -eps * w * H1p, -eps * w * H1pp, s, w * c, -w * w * s, Y, dY, ddY)
            add_t(2, 2, r * r, 2 * r, 2.0, 1, 0, 0, 1, 0, 0)
            add_t(2, 2, eps * r * r * K, eps * (2 * r * K + r * r * Kp),
                  eps * (2 * K + 4 * r * Kp + r * r * Kpp), c, -w * s, -w * w * c, Y, dY, ddY)
            s2 = st * st; ds2 = 2 * st * ct; d2s2 = 2 * (ct * ct - st * st)
            add_t(3, 3, r * r, 2 * r, 2.0, 1, 0, 0, s2, ds2, d2s2)
            SY = s2 * Y; dSY = ds2 * Y + s2 * dY; ddSY = d2s2 * Y + 2 * ds2 * dY + s2 * ddY
            add_t(3, 3, eps * r * r * K, eps * (2 * r * K + r * r * Kp),
                  eps * (2 * K + 4 * r * Kp + r * r * Kpp), c, -w * s, -w * w * c, SY, dSY, ddSY)

            ginv = np.linalg.inv(g)
            dginv = np.einsum("ij,ajk,kl->ail", -ginv, dg, ginv)
            T_ch = dg.transpose(1, 0, 2) + dg.transpose(1, 2, 0) - dg
            Gam = 0.5 * np.einsum("rl,lmn->rmn", ginv, T_ch)
            dT_ch = d2g.transpose(0, 2, 1, 3) + d2g.transpose(0, 2, 3, 1) - d2g
            dGam = 0.5 * (np.einsum("arl,lmn->armn", dginv, T_ch) + np.einsum("rl,almn->armn", ginv, dT_ch))
            Ric = (np.einsum("rrmn->mn", dGam) - np.einsum("nrmr->mn", dGam)
                   + np.einsum("rrl,lmn->mn", Gam, Gam) - np.einsum("rnl,lmr->mn", Gam, Gam))
            R_sc = np.sum(ginv * Ric)
            Fmat = np.zeros((4, 4))
            Fmat[2, 3] = Q * st + eps * u4 * c * st * Y; Fmat[3, 2] = -Fmat[2, 3]
            Fmat[1, 3] = -eps * (u4p / L) * c * st * dY; Fmat[3, 1] = -Fmat[1, 3]
            Fmat[0, 3] = +eps * w * (u4 / L) * s * st * dY; Fmat[3, 0] = -Fmat[0, 3]
            F2 = np.einsum("ab,cd,ac,bd->", ginv, ginv, Fmat, Fmat)
            return np.sqrt(np.linalg.det(g)) * (-R_sc + F2) / st

        sr_q, wsr_q = leggauss(12)
        r_q = 0.5 * (ra + rb) + 0.5 * (rb - ra) * sr_q
        wr_q = 0.5 * (rb - ra) * wsr_q
        I_f = 0.0; I_4d = 0.0; eps = 2e-3
        for ir in range(len(r_q)):
            rv = r_q[ir]
            H0, H0p, _ = prof(rv, 0); H2, _, _ = prof(rv, 1)
            K, Kp, _ = prof(rv, 2); H1, _, _ = prof(rv, 3); u4, u4p, _ = prof(rv, 4)
            vec = np.array([H0, K, u4, H0p, Kp, u4p, H2, H1])
            I_f += wr_q[ir] * (vec @ eval_L_RN_matrix(rv, M, Q, L, w) @ vec)
            acc = 0.0
            for it in range(len(phi_q)):
                for iu in range(len(u_q)):
                    v0 = L_4D_exact(it, iu, rv, 0.0)
                    vp = L_4D_exact(it, iu, rv, eps); vm = L_4D_exact(it, iu, rv, -eps)
                    v2p = L_4D_exact(it, iu, rv, 2 * eps); v2m = L_4D_exact(it, iu, rv, -2 * eps)
                    d2_half = (-(v2p + v2m) + 16.0 * (vp + vm) - 30.0 * v0) / (24.0 * eps * eps)
                    acc += wphi_q[it] * wu_q[iu] * d2_half
            I_4d += wr_q[ir] * norm_t * acc
        rel = abs(I_4d - I_f) / abs(I_f)
        print(f"  1A Bulk 4D (r0={r0}, Q={Q}, l={l}, w={w}): I_4D={I_4d:+.10f}, I_LRN2={I_f:+.10f}, rel={rel:.2e}")
        assert rel < 1e-8

    # 1B: Full 4D moving-brane boundary action I_bdy^{(2)} on general off-shell 10-vectors
    rng = np.random.default_rng(123)
    for r0, Q, l, w in [(1.0, 0.5, 2, 1.0), (1.0, 0.5, 1, 1.0), (3.0, 0.0, 2, 0.0)]:
        M = (r0 ** 2 + 2.0 * Q ** 2) / (3.0 * r0)
        L = l * (l + 1)
        f0 = 1.0 - 2.0 * M / r0 + Q * Q / (r0 * r0)
        c_leg = np.zeros(l + 1); c_leg[l] = np.sqrt((2 * l + 1) / 2.0)
        c_dleg = legder(c_leg, 1); c_ddleg = legder(c_leg, 2)
        u_q, wu_q = leggauss(max(12, 2 * l + 6))
        sin_q = np.sqrt(1.0 - u_q ** 2); cos_q = u_q
        Y_q = legval(u_q, c_leg)
        dY_q = -sin_q * legval(u_q, c_dleg)
        ddY_q = (sin_q ** 2) * legval(u_q, c_ddleg) - cos_q * legval(u_q, c_dleg)
        if w > 0:
            nphi = 12
            phi_q = np.linspace(0.0, 2.0 * np.pi, nphi, endpoint=False)
            wphi_q = np.full(nphi, 1.0 / nphi); norm_t = 2.0
        else:
            phi_q = np.array([0.0]); wphi_q = np.array([1.0]); norm_t = 1.0
        cos_t = np.cos(phi_q); sin_t = np.sin(phi_q)

        def eval_I_bdy_4d(eps_b, v):
            xi = v[9]; lam_half = -4.0 * np.sqrt(f0) / r0
            total = 0.0
            idxs = [0, 2, 3]
            for it in range(len(phi_q)):
                c = cos_t[it]; s = sin_t[it]
                for iu in range(len(u_q)):
                    Y = Y_q[iu]; dY = dY_q[iu]; ddY = ddY_q[iu]
                    sinth = sin_q[iu]; costh = cos_q[iu]
                    rb_v = r0 + eps_b * xi * c * Y
                    drb_t = -eps_b * xi * w * s * Y
                    drb_th = eps_b * xi * c * dY
                    d2rb_tt = -eps_b * xi * (w ** 2) * c * Y
                    d2rb_tth = -eps_b * xi * w * s * dY
                    d2rb_thth = eps_b * xi * c * ddY

                    def g_dg(rv):
                        dr = rv - r0
                        H0 = v[0] + v[5] * dr; H2 = v[1] + v[7] * dr
                        K = v[2] + v[6] * dr; H1t = v[3] + v[8] * dr
                        fv = 1.0 - 2.0 * M / rv + Q * Q / (rv * rv)
                        fpv = 2.0 * M / (rv * rv) - 2.0 * Q * Q / (rv ** 3)
                        g = np.zeros((4, 4))
                        g[0, 0] = fv * (1.0 - eps_b * H0 * c * Y)
                        g[1, 1] = (1.0 + eps_b * H2 * c * Y) / fv
                        g[0, 1] = g[1, 0] = -eps_b * w * H1t * s * Y
                        g[2, 2] = rv * rv * (1.0 + eps_b * K * c * Y)
                        g[3, 3] = g[2, 2] * sinth * sinth
                        dg = np.zeros((4, 4, 4))
                        dg[0, 0, 0] = fv * (eps_b * H0 * w * s * Y)
                        dg[0, 1, 1] = (-eps_b * H2 * w * s * Y) / fv
                        dg[0, 0, 1] = dg[0, 1, 0] = -eps_b * w * w * H1t * c * Y
                        dg[0, 2, 2] = rv * rv * (-eps_b * K * w * s * Y)
                        dg[0, 3, 3] = dg[0, 2, 2] * sinth * sinth
                        dg[1, 0, 0] = fpv * (1.0 - eps_b * H0 * c * Y) + fv * (-eps_b * v[5] * c * Y)
                        dg[1, 1, 1] = (eps_b * v[7] * c * Y) / fv - fpv * (1.0 + eps_b * H2 * c * Y) / (fv * fv)
                        dg[1, 0, 1] = dg[1, 1, 0] = -eps_b * w * v[8] * s * Y
                        dg[1, 2, 2] = 2.0 * rv * (1.0 + eps_b * K * c * Y) + rv * rv * (eps_b * v[6] * c * Y)
                        dg[1, 3, 3] = dg[1, 2, 2] * sinth * sinth
                        dg[2, 0, 0] = fv * (-eps_b * H0 * c * dY)
                        dg[2, 1, 1] = (eps_b * H2 * c * dY) / fv
                        dg[2, 0, 1] = dg[2, 1, 0] = -eps_b * w * H1t * s * dY
                        dg[2, 2, 2] = rv * rv * (eps_b * K * c * dY)
                        dg[2, 3, 3] = rv * rv * (2.0 * sinth * costh * (1.0 + eps_b * K * c * Y)
                                                 + sinth * sinth * eps_b * K * c * dY)
                        return g, dg

                    g, dg = g_dg(rb_v); ginv = np.linalg.inv(g)
                    T_ch = dg.transpose(1, 0, 2) + dg.transpose(1, 2, 0) - dg
                    Gam = 0.5 * np.einsum("rl,lmn->rmn", ginv, T_ch)
                    e = np.zeros((3, 4))
                    e[0, 0] = 1.0; e[0, 1] = drb_t; e[1, 2] = 1.0; e[1, 1] = drb_th; e[2, 3] = 1.0
                    h_m = e @ g @ e.T; hinv = np.linalg.inv(h_m)
                    sqh = np.sqrt(np.linalg.det(h_m)) / sinth
                    dPhi = np.array([drb_t, -1.0, drb_th, 0.0])
                    n_cov = dPhi / np.sqrt(dPhi @ ginv @ dPhi)
                    de1 = np.array([[d2rb_tt, d2rb_tth, 0.0], [d2rb_tth, d2rb_thth, 0.0], [0.0, 0.0, 0.0]])
                    Kmat = -np.einsum("r,rmn,am,bn->ab", n_cov, Gam, e, e) - n_cov[1] * de1
                    term_S = -2.0 * sqh * np.sum(hinv * Kmat) + lam_half * sqh

                    hr = g[np.ix_(idxs, idxs)]; hr_inv = np.linalg.inv(hr)
                    sqhr = np.sqrt(np.linalg.det(hr)) / sinth
                    N_r = 1.0 / np.sqrt(ginv[1, 1])
                    Kr_mat = -N_r * Gam[1][np.ix_(idxs, idxs)]
                    K_r = np.sum(hr_inv * Kr_mat)
                    term_Kr = -2.0 * sqhr * K_r

                    dNr = np.array([-0.5 * (N_r ** 3) * (-np.sum(np.outer(ginv[1, :], ginv[1, :]) * dg[al, :, :]))
                                    for al in idxs])
                    N_shift_con = hr_inv @ np.array([g[1, al] for al in idxs])
                    drb_vec = np.array([drb_t, drb_th, 0.0])
                    term_tang = 2.0 * sqhr * (drb_vec @ (hr_inv @ dNr - K_r * N_shift_con))

                    term_slab = 0.0
                    if abs(rb_v - r0) > 1e-15:
                        for sg in (-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0)):
                            rm = 0.5 * (r0 + rb_v) + 0.5 * (rb_v - r0) * sg
                            wm = 0.5 * (rb_v - r0)
                            gm, dgm = g_dg(rm); gm_inv = np.linalg.inv(gm)
                            dr_m = rm - r0
                            H0m = v[0] + v[5] * dr_m; H2m = v[1] + v[7] * dr_m
                            Km = v[2] + v[6] * dr_m; u4m = v[4]
                            fm = 1.0 - 2.0 * M / rm + Q * Q / (rm * rm)
                            R3_m = (2.0 + eps_b * ((L - 2.0) * Km - L * H0m + 2.0 * rm * rm * w * w / fm * Km) * c * Y) / (rm * rm)
                            hrm = gm[np.ix_(idxs, idxs)]; hrm_inv = np.linalg.inv(hrm)
                            sqhrm = np.sqrt(np.linalg.det(hrm)) / sinth
                            Nm = 1.0 / np.sqrt(gm_inv[1, 1])
                            T1 = dgm.transpose(1, 0, 2) + dgm.transpose(1, 2, 0) - dgm
                            Gam1 = 0.5 * np.einsum("l,lmn->mn", gm_inv[1, :], T1)
                            Krm = -Nm * Gam1[np.ix_(idxs, idxs)]
                            trK = np.sum(hrm_inv * Krm)
                            K2t = np.sum((hrm_inv @ Krm) * (hrm_inv @ Krm).T)
                            L_adm = -Nm * sqhrm * (R3_m + trK * trK - K2t)
                            em_m = ((2.0 / (rm * rm)) * np.sqrt(1.0 - eps_b * H0m * c * Y)
                                    * np.sqrt(1.0 + eps_b * H2m * c * Y) / (1.0 + eps_b * Km * c * Y)
                                    * (Q + eps_b * u4m * c * Y) ** 2)
                            term_slab -= wm * (L_adm + em_m)
                    total += wu_q[iu] * wphi_q[it] * (term_S + term_Kr + term_tang + term_slab)
            return norm_t * total

        v = rng.normal(size=10)
        eps_b = 1e-4
        I_bdy_num = (eval_I_bdy_4d(eps_b, v) + eval_I_bdy_4d(-eps_b, v) - 2.0 * eval_I_bdy_4d(0.0, v)) / (2.0 * eps_b ** 2)
        H0, H2, K, H1t, u4, H0p, Kp, H2p, H1tp, xi = v
        I_bdy_ex = (0.5 * r0 * f0 * H0 ** 2 + 2.0 * r0 * f0 * H0 * K
                    + (-L * H0 + (L - 6.0 * f0 + 2.0 * Q ** 2 / r0 ** 2 + 2.0 * r0 ** 2 * w ** 2 / f0) * K
                       - (4.0 * Q / r0 ** 2) * u4) * xi
                    + (2.0 / r0) * (r0 ** 2 * w ** 2 / f0 + L - 1.0 + 2.0 * Q ** 2 / r0 ** 2) * xi ** 2)
        rel = abs(I_bdy_num - I_bdy_ex) / max(1.0, abs(I_bdy_ex))
        print(f"  1B Bdy  4D (r0={r0}, Q={Q}, l={l}, w={w}): I_bdy_4D={I_bdy_num:+.10f}, exact={I_bdy_ex:+.10f}, rel={rel:.2e}")
        assert rel < 1e-6

    # 1C: Pointwise equality L_ADM^{(2)} + L_Max^{(2)} === L_RN^{(2)} (zero dropped radial total derivatives)
    #     AND exact l = 1 residual Regge-Wheeler diffeomorphism invariance I_bulk + I_bdy === 0!
    rng_pt = np.random.default_rng(42)
    for r0, Q, l, w, rv in [(1.0, 0.5, 2, 1.0, 1.37), (1.0, 0.8, 1, 0.7, 1.05)]:
        M = (r0 ** 2 + 2.0 * Q ** 2) / (3.0 * r0)
        L = l * (l + 1)
        v = rng_pt.normal(size=8)
        H0, K, u4, H0p, Kp, u4p, H2, H1t = v
        fv = 1.0 - 2.0 * M / rv + Q * Q / (rv * rv)
        fpv = 2.0 * M / (rv * rv) - 2.0 * Q * Q / (rv ** 3)
        c_leg = np.zeros(l + 1); c_leg[l] = np.sqrt((2 * l + 1) / 2.0)
        c_dleg = legder(c_leg, 1); c_ddleg = legder(c_leg, 2)
        u_q, wu_q = leggauss(max(12, 2 * l + 6))
        sin_q = np.sqrt(1.0 - u_q ** 2); cos_q = u_q
        Y_q = legval(u_q, c_leg)
        dY_q = -sin_q * legval(u_q, c_dleg)
        ddY_q = (sin_q ** 2) * legval(u_q, c_ddleg) - cos_q * legval(u_q, c_dleg)
        n_t = 12
        phi_q = np.linspace(0.0, 2.0 * np.pi, n_t, endpoint=False)
        wphi_q = np.full(n_t, 1.0 / n_t); norm_t = 2.0
        cos_t = np.cos(phi_q); sin_t = np.sin(phi_q)

        def eval_pt(it, iu, eps):
            c = cos_t[it]; s = sin_t[it]
            Y = Y_q[iu]; dY = dY_q[iu]; ddY = ddY_q[iu]
            st = sin_q[iu]; ct = cos_q[iu]
            h = np.zeros((3, 3)); dh = np.zeros((3, 3, 3)); d2h = np.zeros((3, 3, 3, 3))
            def add3(m, n, R0, T0, T1, T2, S0, S1, S2):
                pairs = [(m, n)] if m == n else [(m, n), (n, m)]
                for a, b in pairs:
                    h[a, b] += R0 * T0 * S0
                    dh[0, a, b] += R0 * T1 * S0; dh[1, a, b] += R0 * T0 * S1
                    d2h[0, 0, a, b] += R0 * T2 * S0; d2h[1, 1, a, b] += R0 * T0 * S2
                    d2h[0, 1, a, b] += R0 * T1 * S1; d2h[1, 0, a, b] += R0 * T1 * S1
            add3(0, 0, fv, 1, 0, 0, 1, 0, 0)
            add3(0, 0, -eps * fv * H0, c, -w * s, -w * w * c, Y, dY, ddY)
            add3(1, 1, rv * rv, 1, 0, 0, 1, 0, 0)
            add3(1, 1, eps * rv * rv * K, c, -w * s, -w * w * c, Y, dY, ddY)
            s2 = st * st; ds2 = 2 * st * ct; d2s2 = 2 * (ct * ct - st * st)
            add3(2, 2, rv * rv, 1, 0, 0, s2, ds2, d2s2)
            SY = s2 * Y; dSY = ds2 * Y + s2 * dY; ddSY = d2s2 * Y + 2 * ds2 * dY + s2 * ddY
            add3(2, 2, eps * rv * rv * K, c, -w * s, -w * w * c, SY, dSY, ddSY)
            hinv = np.linalg.inv(h)
            dhinv = np.einsum("ij,ajk,kl->ail", -hinv, dh, hinv)
            Tc = dh.transpose(1, 0, 2) + dh.transpose(1, 2, 0) - dh
            G3 = 0.5 * np.einsum("rl,lmn->rmn", hinv, Tc)
            dTc = d2h.transpose(0, 2, 1, 3) + d2h.transpose(0, 2, 3, 1) - d2h
            dG3 = 0.5 * (np.einsum("arl,lmn->armn", dhinv, Tc) + np.einsum("rl,almn->armn", hinv, dTc))
            Ric3 = (np.einsum("rrmn->mn", dG3) - np.einsum("nrmr->mn", dG3)
                    + np.einsum("rrl,lmn->mn", G3, G3) - np.einsum("rnl,lmr->mn", G3, G3))
            R3 = np.sum(hinv * Ric3)
            dh_dr = np.zeros((3, 3))
            dh_dr[0, 0] = fpv * (1.0 - eps * H0 * c * Y) - eps * fv * H0p * c * Y
            dh_dr[1, 1] = 2.0 * rv * (1.0 + eps * K * c * Y) + eps * rv * rv * Kp * c * Y
            dh_dr[2, 2] = dh_dr[1, 1] * s2
            N_cov = np.array([-eps * w * H1t * s * Y, 0.0, 0.0])
            dN_cov = np.zeros((3, 3))
            dN_cov[0, 0] = -eps * w * w * H1t * c * Y
            dN_cov[1, 0] = -eps * w * H1t * s * dY
            DN = dN_cov - np.einsum("cab,c->ab", G3, N_cov)
            grr = (1.0 + eps * H2 * c * Y) / fv
            N_r = np.sqrt(grr - N_cov @ hinv @ N_cov)
            K_ab = (dh_dr - DN - DN.T) / (2.0 * N_r)
            trK = np.sum(hinv * K_ab)
            K2 = np.sum((hinv @ K_ab) * (hinv @ K_ab).T)
            sqh = np.sqrt(np.linalg.det(h)) / st
            L_adm = -N_r * sqh * (R3 + trK * trK - K2)
            g4 = np.zeros((4, 4)); g4[1, 1] = grr; idxs = [0, 2, 3]
            for a in range(3):
                g4[1, idxs[a]] = g4[idxs[a], 1] = N_cov[a]
                for b in range(3):
                    g4[idxs[a], idxs[b]] = h[a, b]
            g4inv = np.linalg.inv(g4)
            Fmat = np.zeros((4, 4))
            Fmat[2, 3] = Q * st + eps * u4 * c * st * Y; Fmat[3, 2] = -Fmat[2, 3]
            Fmat[1, 3] = -eps * (u4p / L) * c * st * dY; Fmat[3, 1] = -Fmat[1, 3]
            Fmat[0, 3] = +eps * w * (u4 / L) * s * st * dY; Fmat[3, 0] = -Fmat[0, 3]
            F2 = np.einsum("ab,cd,ac,bd->", g4inv, g4inv, Fmat, Fmat)
            return L_adm + np.sqrt(np.linalg.det(g4)) * F2 / st

        eps = 2e-3; acc = 0.0
        for it in range(len(phi_q)):
            for iu in range(len(u_q)):
                v0 = eval_pt(it, iu, 0.0)
                vp = eval_pt(it, iu, eps); vm = eval_pt(it, iu, -eps)
                v2p = eval_pt(it, iu, 2 * eps); v2m = eval_pt(it, iu, -2 * eps)
                acc += wphi_q[it] * wu_q[iu] * (-(v2p + v2m) + 16.0 * (vp + vm) - 30.0 * v0) / (24.0 * eps * eps)
        L_adm_ex = norm_t * acc
        L_rn_ex = v @ eval_L_RN_matrix(rv, M, Q, L, w) @ v
        rel = abs(L_adm_ex - L_rn_ex) / abs(L_rn_ex)
        print(f"  1C Pointwise ADM+Max (Q={Q}, l={l}, w={w}, r={rv}): rel={rel:.2e} (zero radial IBP!)")
        assert rel < 1e-8

    # 1D: Exact l = 1 residual Regge-Wheeler diffeomorphism invariance (bulk + moving brane === 0,
    #     both static w = 0 AND dynamic w > 0, verifying exact phi === 0 and saddle match!)
    Q, r0 = 0.5, 1.0
    M = (r0 ** 2 + 2.0 * Q ** 2) / (3.0 * r0)
    f0 = (1.0 - Q * Q) / 3.0
    for tag, w_d, psi_fn, dpsi_fn, ddpsi_fn in [
        ("static localized psi=exp(-r)", 0.0, lambda r: np.exp(-r), lambda r: -np.exp(-r), lambda r: np.exp(-r)),
        ("static rigid trans psi=1/r", 0.0, lambda r: 1.0 / r, lambda r: -1.0 / (r * r), lambda r: 2.0 / (r ** 3)),
        ("dynamic w=1.3 psi=exp(-r)", 1.3, lambda r: np.exp(-r), lambda r: -np.exp(-r), lambda r: np.exp(-r)),
    ]:
        def fields_d(r):
            fv = 1.0 - 2.0 * M / r + Q * Q / (r * r)
            fpv = 2.0 * M / (r * r) - 2.0 * Q * Q / (r ** 3)
            fppv = -4.0 * M / (r ** 3) + 6.0 * Q * Q / (r ** 4)
            psi = psi_fn(r); psip = dpsi_fn(r); psipp = ddpsi_fn(r)
            eta = -r * r * psip
            etap = -(2.0 * r * psip + r * r * psipp)
            H0 = -(2.0 * r * r * w_d * w_d / fv) * psi - fpv * eta
            H0p = (-((4.0 * r * w_d * w_d * fv - 2.0 * r * r * w_d * w_d * fpv) / (fv * fv)) * psi
                   - (2.0 * r * r * w_d * w_d / fv) * psip - fppv * eta - fpv * etap)
            H2 = 2.0 * fv * etap + fpv * eta
            H1t = -2.0 * r * r * psip - (2.0 * r - r * r * fpv / fv) * psi
            K = (2.0 * fv / r) * eta - 2.0 * psi
            Kp = (2.0 * (fpv * r - fv) / (r * r)) * eta + (2.0 * fv / r) * etap - 2.0 * psip
            u4 = -2.0 * Q * psi; u4p = -2.0 * Q * psip
            return H0, H2, K, H1t, u4, H0p, Kp, u4p, eta
        I_bk, _ = quad(lambda r: (lambda H0, H2, K, H1t, u4, H0p, Kp, u4p, _:
                                  np.array([H0, K, u4, H0p, Kp, u4p, H2, H1t])
                                  @ eval_L_RN_matrix(r, M, Q, 2.0, w_d)
                                  @ np.array([H0, K, u4, H0p, Kp, u4p, H2, H1t]))(*fields_d(r)),
                       r0, np.inf)
        H0, H2, K, H1t, u4, H0p, Kp, u4p, eta0 = fields_d(r0)
        xi_d = -f0 * eta0
        AK_d = (r0 * r0 * w_d * w_d) / f0 + 1.0 + 2.0 * Q ** 2 / (r0 ** 2)
        I_bd = (0.5 * r0 * f0 * H0 ** 2 + 2.0 * r0 * f0 * H0 * K
                + (-2.0 * H0 + (2.0 - 6.0 * f0 + 2.0 * Q ** 2 / (r0 ** 2) + 2.0 * r0 * r0 * w_d * w_d / f0) * K
                   - (4.0 * Q / (r0 ** 2)) * u4) * xi_d
                + (2.0 / r0) * AK_d * xi_d ** 2)
        tot = I_bk + I_bd
        # Also verify fixed xi = 0 shifts rigid translation by exactly +(2/r0)*AK_d*xi_d^2 > 0:
        I_bd_xi0 = 0.5 * r0 * f0 * H0 ** 2 + 2.0 * r0 * f0 * H0 * K
        tot_xi0 = I_bk + I_bd_xi0
        shift_pred = (2.0 / r0) * AK_d * (xi_d ** 2)
        # Verify exact algebraic saddle equations (dL/dH2 === 0, dL/dH1t === 0, phi === 0) at r = 1.43:
        rv_chk = 1.43
        H0c, H2c, Kc, H1tc, u4c, H0pc, Kpc, u4pc, _ = fields_d(rv_chk)
        v8c = np.array([H0c, Kc, u4c, H0pc, Kpc, u4pc, H2c, H1tc])
        Mmc = eval_L_RN_matrix(rv_chk, M, Q, 2.0, w_d)
        fvc = 1.0 - 2.0 * M / rv_chk + Q * Q / (rv_chk ** 2)
        fpvc = 2.0 * M / (rv_chk ** 2) - 2.0 * Q * Q / (rv_chk ** 3)
        E1c = rv_chk * fpvc + 2.0 * rv_chk * rv_chk * w_d * w_d
        phic = u4c - (2.0 * Q * fvc / E1c) * (H0c + 0.5 * rv_chk * fpvc / fvc * Kc)
        assert abs(phic) < 1e-14 and abs(Mmc[6, :] @ v8c) < 1e-13 and abs(Mmc[7, :] @ v8c) < 1e-13
        assert abs(tot) < 1e-12 and abs(tot_xi0 - shift_pred) < 1e-12
        print(f"  1D l=1 diffeo ({tag}): I_tot(xi_d)={tot:+.2e}, I_tot(xi=0)={tot_xi0:+.8f} (pred={shift_pred:+.8f})")

    # 1E: DIRECT END-TO-END RAW 4D GEOMETRIC ACTION vs REDUCED Z2-EVEN ACTION I_{Q,even}^{half}[Y, u4]
    #     on smooth non-zero-throat off-shell Z2-even profiles (NO intermediate ADM/bdy formulas!):
    #     Tests BOTH exact algebraic saddle (optimal xi) AND fixed brane xi=0 with off-shell dK != 0 (including r0 = 2.5)!
    def get_saddle_K_H0(r, M_e, Q_e, L_e, w_e, Y, u4, Yp, u4p, dK=0.0):
        fv = 1.0 - 2.0 * M_e / r + Q_e * Q_e / (r * r)
        fpv = 2.0 * M_e / (r * r) - 2.0 * Q_e * Q_e / (r ** 3)
        fppv = -4.0 * M_e / (r ** 3) + 6.0 * Q_e * Q_e / (r ** 4)
        uv = Q_e / r; w2v = r * r * w_e * w_e
        Mm = eval_L_RN_matrix(r, M_e, Q_e, L_e, w_e)
        M1 = Mm[:7, :7] - np.outer(Mm[:7, 7], Mm[7, :7]) / Mm[7, 7] if w_e != 0.0 else Mm[:7, :7].copy()
        S = M1[:6, :6] - np.outer(M1[:6, 6], M1[6, :6]) / M1[6, 6]
        gv = 0.5 * r * fpv / fv; gpv = 0.5 * (fpv + r * fppv) / fv - 0.5 * r * fpv * fpv / (fv * fv)
        Tm = np.zeros((6, 6))
        Tm[0, 0] = 1.0; Tm[0, 4] = -gv; Tm[1, 4] = 1.0; Tm[2, 1] = 1.0
        Tm[3, 2] = 1.0; Tm[3, 4] = -gpv; Tm[3, 5] = -gv; Tm[4, 5] = 1.0; Tm[5, 3] = 1.0
        SYK = Tm.T @ S @ Tm
        S_Kp_Y = 0.25 * r * (L_e + 2.0 * fv); dS_Kp_Y = 0.25 * (L_e + 2.0 * fv + 2.0 * r * fpv)
        S_Kp_u4 = Q_e / r; dS_Kp_u4 = -Q_e / (r * r)
        num_KpK = 4.0 * w2v + L_e * (1.0 + fv - uv * uv) + 2.0 * fv * (1.0 - 3.0 * fv + uv * uv)
        dnum_KpK = (8.0 * r * w_e * w_e + L_e * (fpv + 2.0 * uv * uv / r)
                    + 2.0 * fpv * (1.0 - 6.0 * fv + uv * uv) - 4.0 * fv * uv * uv / r)
        dS_Kp_K = -((num_KpK + r * dnum_KpK) * fv - r * num_KpK * fpv) / (8.0 * fv * fv)
        A = SYK[:5, :5].copy()
        A[4, 4] -= dS_Kp_K; A[4, 0] -= dS_Kp_Y; A[0, 4] = A[4, 0]; A[4, 2] -= S_Kp_Y; A[2, 4] = A[4, 2]
        A[4, 1] -= dS_Kp_u4; A[1, 4] = A[4, 1]; A[4, 3] -= S_Kp_u4; A[3, 4] = A[4, 3]
        K_star = -(A[4, :4] @ np.array([Y, u4, Yp, u4p])) / A[4, 4]
        Kv = K_star + dK
        return Kv, Y - gv * Kv

    def get_saddle_H2_H1t(r, M_e, Q_e, L_e, w_e, H0, K, u4, H0p, Kp, u4p):
        Mm = eval_L_RN_matrix(r, M_e, Q_e, L_e, w_e)
        M1 = Mm[:7, :7] - np.outer(Mm[:7, 7], Mm[7, :7]) / Mm[7, 7] if w_e != 0.0 else Mm[:7, :7].copy()
        v6 = np.array([H0, K, u4, H0p, Kp, u4p])
        H2 = -(M1[6, :6] @ v6) / M1[6, 6]
        H1t = -(Mm[7, :7] @ np.array([H0, K, u4, H0p, Kp, u4p, H2])) / Mm[7, 7] if w_e != 0.0 else 0.0
        return H2, H1t

    def raw_4d_bulk_pt(r_val, f0v, df, d2f, M_e, Q_e, L_e, w_e, eps_e, c, s, Yv, dYv, ddYv, st, ct):
        H0, H2, K, H1, u4 = f0v; H0p, H2p, Kp, H1p, u4p = df; H0pp, H2pp, Kpp, H1pp, _ = d2f
        fv = 1.0 - 2.0 * M_e / r_val + Q_e * Q_e / (r_val * r_val)
        fpv = 2.0 * M_e / (r_val * r_val) - 2.0 * Q_e * Q_e / (r_val ** 3)
        fppv = -4.0 * M_e / (r_val ** 3) + 6.0 * Q_e * Q_e / (r_val ** 4)
        g = np.zeros((4, 4)); dg = np.zeros((4, 4, 4)); d2g = np.zeros((4, 4, 4, 4))
        def add_t(m, n, R0, R1, R2, T0, T1, T2, S0, S1, S2):
            pairs = [(m, n)] if m == n else [(m, n), (n, m)]
            for a, b in pairs:
                g[a, b] += R0 * T0 * S0
                dg[0, a, b] += R0 * T1 * S0; dg[1, a, b] += R1 * T0 * S0; dg[2, a, b] += R0 * T0 * S1
                d2g[0, 0, a, b] += R0 * T2 * S0; d2g[1, 1, a, b] += R2 * T0 * S0; d2g[2, 2, a, b] += R0 * T0 * S2
                d2g[0, 1, a, b] += R1 * T1 * S0; d2g[1, 0, a, b] += R1 * T1 * S0
                d2g[0, 2, a, b] += R0 * T1 * S1; d2g[2, 0, a, b] += R0 * T1 * S1
                d2g[1, 2, a, b] += R1 * T0 * S1; d2g[2, 1, a, b] += R1 * T0 * S1
        add_t(0, 0, fv, fpv, fppv, 1, 0, 0, 1, 0, 0)
        add_t(0, 0, -eps_e * fv * H0, -eps_e * (fpv * H0 + fv * H0p),
              -eps_e * (fppv * H0 + 2 * fpv * H0p + fv * H0pp), c, -w_e * s, -w_e * w_e * c, Yv, dYv, ddYv)
        invf = 1.0 / fv; invfp = -fpv / (fv * fv); invfpp = 2 * fpv * fpv / (fv ** 3) - fppv / (fv * fv)
        add_t(1, 1, invf, invfp, invfpp, 1, 0, 0, 1, 0, 0)
        add_t(1, 1, eps_e * H2 * invf, eps_e * (H2p * invf + H2 * invfp),
              eps_e * (H2pp * invf + 2 * H2p * invfp + H2 * invfpp), c, -w_e * s, -w_e * w_e * c, Yv, dYv, ddYv)
        add_t(0, 1, -eps_e * w_e * H1, -eps_e * w_e * H1p, -eps_e * w_e * H1pp, s, w_e * c, -w_e * w_e * s, Yv, dYv, ddYv)
        add_t(2, 2, r_val * r_val, 2 * r_val, 2.0, 1, 0, 0, 1, 0, 0)
        add_t(2, 2, eps_e * r_val * r_val * K, eps_e * (2 * r_val * K + r_val * r_val * Kp),
              eps_e * (2 * K + 4 * r_val * Kp + r_val * r_val * Kpp), c, -w_e * s, -w_e * w_e * c, Yv, dYv, ddYv)
        s2 = st * st; ds2 = 2 * st * ct; d2s2 = 2 * (ct * ct - st * st)
        add_t(3, 3, r_val * r_val, 2 * r_val, 2.0, 1, 0, 0, s2, ds2, d2s2)
        SY = s2 * Yv; dSY = ds2 * Yv + s2 * dYv; ddSY = d2s2 * Yv + 2 * ds2 * dYv + s2 * ddYv
        add_t(3, 3, eps_e * r_val * r_val * K, eps_e * (2 * r_val * K + r_val * r_val * Kp),
              eps_e * (2 * K + 4 * r_val * Kp + r_val * r_val * Kpp), c, -w_e * s, -w_e * w_e * c, SY, dSY, ddSY)
        ginv = np.linalg.inv(g)
        T_ch = dg.transpose(1, 0, 2) + dg.transpose(1, 2, 0) - dg
        Gam = 0.5 * np.einsum("rl,lmn->rmn", ginv, T_ch)
        dginv = np.einsum("ij,ajk,kl->ail", -ginv, dg, ginv)
        dT_ch = d2g.transpose(0, 2, 1, 3) + d2g.transpose(0, 2, 3, 1) - d2g
        dGam = 0.5 * (np.einsum("arl,lmn->armn", dginv, T_ch) + np.einsum("rl,almn->armn", ginv, dT_ch))
        Ric = (np.einsum("rrmn->mn", dGam) - np.einsum("nrmr->mn", dGam)
               + np.einsum("rrl,lmn->mn", Gam, Gam) - np.einsum("rnl,lmr->mn", Gam, Gam))
        R_sc = np.sum(ginv * Ric)
        Fmat = np.zeros((4, 4))
        Fmat[2, 3] = Q_e * st + eps_e * u4 * c * st * Yv; Fmat[3, 2] = -Fmat[2, 3]
        Fmat[1, 3] = -eps_e * (u4p / L_e) * c * st * dYv; Fmat[3, 1] = -Fmat[1, 3]
        Fmat[0, 3] = +eps_e * w_e * (u4 / L_e) * s * st * dYv; Fmat[3, 0] = -Fmat[0, 3]
        F2 = np.einsum("ab,cd,ac,bd->", ginv, ginv, Fmat, Fmat)
        return np.sqrt(np.linalg.det(g)) * (-R_sc + F2) / st, g, ginv, Gam

    for r0_e, Q_e, l_e, w_e, xi_mode in [
        (1.0, 0.5, 2, 1.0, "opt"),
        (1.0, 0.5, 2, 1.0, "xi0"),
        (1.0, 0.5, 2, 0.0, "opt"),
        (2.5, 1.3, 2, 0.7, "opt"),
        (1.0, 0.8, 1, 0.7, "opt"),
        (1.0, 0.8, 1, 0.7, "xi0"),
    ]:
        M_e = (r0_e ** 2 + 2.0 * Q_e ** 2) / (3.0 * r0_e)
        L_e = float(l_e * (l_e + 1))
        f0_e = (1.0 - Q_e * Q_e / (r0_e * r0_e)) / 3.0
        R_end = r0_e + 1.5 * r0_e

        def Y_u4_dK_e(r):
            x = (r - r0_e) / (R_end - r0_e); dx = 1.0 / (R_end - r0_e)
            b = (1.0 - x) ** 5; db = -5.0 * (1.0 - x) ** 4 * dx
            Y = (0.7 + 0.3 * x) * b; Yp = 0.3 * dx * b + (0.7 + 0.3 * x) * db
            u4 = (-0.5 + 0.4 * x) * b; u4p = 0.4 * dx * b + (-0.5 + 0.4 * x) * db
            dK = 0.25 * b if xi_mode == "xi0" else 0.0
            return Y, u4, Yp, u4p, dK

        def full_jet_e(r):
            h = 5e-4 * r0_e
            def b5(rr):
                def bv(rrr):
                    Y, u4, Yp, u4p, dK = Y_u4_dK_e(rrr)
                    Kv, H0v = get_saddle_K_H0(rrr, M_e, Q_e, L_e, w_e, Y, u4, Yp, u4p, dK)
                    return np.array([H0v, Kv, u4])
                v0 = bv(rr); vp1 = bv(rr + h); vm1 = bv(rr - h); vp2 = bv(rr + 2 * h); vm2 = bv(rr - 2 * h)
                dv = (-vp2 + 8 * vp1 - 8 * vm1 + vm2) / (12 * h)
                H2, H1t = get_saddle_H2_H1t(rr, M_e, Q_e, L_e, w_e, v0[0], v0[1], v0[2], dv[0], dv[1], dv[2])
                return np.array([v0[0], H2, v0[1], H1t, v0[2]])
            f0v = b5(r); fp1 = b5(r + h); fm1 = b5(r - h); fp2 = b5(r + 2 * h); fm2 = b5(r - 2 * h)
            df = (-fp2 + 8 * fp1 - 8 * fm1 + fm2) / (12 * h)
            d2f = (-fp2 + 16 * fp1 - 30 * f0v + 16 * fm1 - fm2) / (12 * h * h)
            return f0v, df, d2f

        Y0, u40, Yp0, u4p0, dK0 = Y_u4_dK_e(r0_e)
        K0_v, _ = get_saddle_K_H0(r0_e, M_e, Q_e, L_e, w_e, Y0, u40, Yp0, u4p0, dK0)
        AK_e = (r0_e * r0_e * w_e * w_e) / f0_e + L_e - 1.0 + 2.0 * Q_e * Q_e / (r0_e * r0_e)
        Kbar_star = (0.5 * r0_e * L_e * Y0 + (2.0 * Q_e / r0_e) * u40) / (r0_e * AK_e)
        xi_v = 0.5 * r0_e * (Kbar_star - K0_v) if xi_mode == "opt" else 0.0
        Kbar_v = K0_v + 2.0 * xi_v / r0_e

        sr_e, wsr_e = leggauss(18)
        r_qe = 0.5 * (r0_e + R_end) + 0.5 * (R_end - r0_e) * sr_e
        wr_qe = 0.5 * (R_end - r0_e) * wsr_e
        I_red_bk = 0.0; I_dK_sq = 0.0; cached_bk = []
        for rv, wv in zip(r_qe, wr_qe):
            Y, u4, Yp, u4p, dK = Y_u4_dK_e(rv)
            Red, cKK = eval_reduced_4x4(rv, M_e, Q_e, L_e, w_e)
            q4 = np.array([Y, u4, Yp, u4p])
            I_red_bk += wv * (q4 @ Red @ q4)
            I_dK_sq += wv * cKK * dK * dK
            cached_bk.append((rv, wv, *full_jet_e(rv)))
        I_even_h = I_red_bk + np.array([Y0, u40]) @ eval_B_even(r0_e, Q_e, L_e, w_e) @ np.array([Y0, u40])
        I_pred = I_even_h + I_dK_sq + 0.5 * r0_e * AK_e * (Kbar_v - Kbar_star) ** 2
        f0_r0, df_r0, d2f_r0 = full_jet_e(r0_e)

        def jet_near_r0(rv):
            dr = rv - r0_e
            return f0_r0 + df_r0 * dr + 0.5 * d2f_r0 * dr * dr, df_r0 + d2f_r0 * dr, d2f_r0

        c_leg = np.zeros(l_e + 1); c_leg[l_e] = np.sqrt((2 * l_e + 1) / 2.0)
        c_dleg = legder(c_leg, 1); c_ddleg = legder(c_leg, 2)
        u_q, wu_q = leggauss(max(12, 2 * l_e + 6))
        sin_q = np.sqrt(1.0 - u_q ** 2); cos_q = u_q
        Y_q = legval(u_q, c_leg); dY_q = -sin_q * legval(u_q, c_dleg)
        ddY_q = sin_q ** 2 * legval(u_q, c_ddleg) - cos_q * legval(u_q, c_dleg)
        if w_e > 0:
            n_t = 10; phi_q = np.linspace(0.0, 2.0 * np.pi, n_t, endpoint=False)
            wphi_q = np.full(n_t, 1.0 / n_t); norm_t = 2.0
        else:
            n_t = 1; phi_q = np.array([0.0]); wphi_q = np.array([1.0]); norm_t = 1.0
        cos_t = np.cos(phi_q); sin_t = np.sin(phi_q)
        lam_half_e = -4.0 * np.sqrt(f0_e) / r0_e

        def eval_raw_4d_even(eps_e):
            tot = 0.0
            for it in range(n_t):
                c = cos_t[it]; s = sin_t[it]
                for iu in range(len(u_q)):
                    Yv = Y_q[iu]; dYv = dY_q[iu]; ddYv = ddY_q[iu]; st = sin_q[iu]; ct = cos_q[iu]
                    rb = r0_e + eps_e * xi_v * c * Yv
                    drb_t = -eps_e * xi_v * w_e * s * Yv; drb_th = eps_e * xi_v * c * dYv
                    d2rb_tt = -eps_e * xi_v * w_e * w_e * c * Yv
                    d2rb_tth = -eps_e * xi_v * w_e * s * dYv; d2rb_thth = eps_e * xi_v * c * ddYv
                    bk = 0.0
                    for rv, wrv, f0v, df, d2f in cached_bk:
                        val, _, _, _ = raw_4d_bulk_pt(rv, f0v, df, d2f, M_e, Q_e, L_e, w_e, eps_e, c, s, Yv, dYv, ddYv, st, ct)
                        bk += wrv * val
                    if abs(rb - r0_e) > 1e-15:
                        for sg in (-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0)):
                            rm = 0.5 * (r0_e + rb) + 0.5 * (rb - r0_e) * sg
                            f0m, dfm, d2fm = jet_near_r0(rm)
                            val, _, _, _ = raw_4d_bulk_pt(rm, f0m, dfm, d2fm, M_e, Q_e, L_e, w_e, eps_e, c, s, Yv, dYv, ddYv, st, ct)
                            bk -= 0.5 * (rb - r0_e) * val
                    f0b, dfb, d2fb = jet_near_r0(rb)
                    _, g, ginv, Gam = raw_4d_bulk_pt(rb, f0b, dfb, d2fb, M_e, Q_e, L_e, w_e, eps_e, c, s, Yv, dYv, ddYv, st, ct)
                    e_mat = np.zeros((3, 4)); e_mat[0, 0] = 1.0; e_mat[0, 1] = drb_t; e_mat[1, 2] = 1.0; e_mat[1, 1] = drb_th; e_mat[2, 3] = 1.0
                    h_m = e_mat @ g @ e_mat.T; hinv = np.linalg.inv(h_m)
                    sqh = np.sqrt(np.linalg.det(h_m)) / st
                    dPhi = np.array([drb_t, -1.0, drb_th, 0.0])
                    n_cov = dPhi / np.sqrt(dPhi @ ginv @ dPhi)
                    de1 = np.array([[d2rb_tt, d2rb_tth, 0.0], [d2rb_tth, d2rb_thth, 0.0], [0.0, 0.0, 0.0]])
                    Kmat = -np.einsum("r,rmn,am,bn->ab", n_cov, Gam, e_mat, e_mat) - n_cov[1] * de1
                    bd = -2.0 * sqh * np.sum(hinv * Kmat) + lam_half_e * sqh
                    tot += wphi_q[it] * wu_q[iu] * (bk + bd)
            return norm_t * tot

        eps_e = 2e-3
        v0 = eval_raw_4d_even(0.0); vp = eval_raw_4d_even(eps_e); vm = eval_raw_4d_even(-eps_e)
        v2p = eval_raw_4d_even(2 * eps_e); v2m = eval_raw_4d_even(-2 * eps_e)
        I_raw_2 = (-(v2p + v2m) + 16.0 * (vp + vm) - 30.0 * v0) / (24.0 * eps_e * eps_e)
        rel = abs(I_raw_2 - I_pred) / max(1.0, abs(I_pred))
        assert rel < 1e-7 and (xi_mode == "opt" or I_raw_2 > I_even_h)
        print(f"  1E End-to-end raw 4D Z2-even (r0={r0_e},Q={Q_e},l={l_e},w={w_e},{xi_mode}): raw4D={I_raw_2:+.10f}, pred={I_pred:+.10f}, rel={rel:.2e}")

    # 1F: First-principles 4D axial ADM+Maxwell+brane check closing #9380's unverified boundary cancellation:
    #     L_ADM+Max_ax = L_9380_ax + d/dr((2/r)*h0^2) + d/dr((4iQ/r^2)*h0*a), and I_brane_ax === +(2/r0)*h0(r0)^2
    #     cancels -2/r0*h0(r0)^2 identically for BOTH Z2-even (h0(r0) free, a(r0)=0) and Z2-odd (h0(r0)=0)!
    rng_ax = np.random.default_rng(17)
    for r0_a, Q_a, l_a, w_a in [(1.0, 0.5, 2, 1.0), (2.5, 1.3, 3, 0.7), (1.0, 0.5, 2, 0.0)]:
        M_a = (r0_a ** 2 + 2.0 * Q_a ** 2) / (3.0 * r0_a); L_a = float(l_a * (l_a + 1)); q_a = L_a - 2.0
        f0_a = (1.0 - Q_a * Q_a / (r0_a * r0_a)) / 3.0
        c_leg = np.zeros(l_a + 1); c_leg[l_a] = np.sqrt((2 * l_a + 1) / 2.0)
        c_dleg = legder(c_leg, 1); c_ddleg = legder(c_leg, 2)
        u_q, wu_q = leggauss(max(14, 2 * l_a + 6))
        sin_q = np.sqrt(1.0 - u_q ** 2); cos_q = u_q
        dY_q = -sin_q * legval(u_q, c_dleg); ddY_q = sin_q ** 2 * legval(u_q, c_ddleg) - cos_q * legval(u_q, c_dleg)
        Sphi_q = -sin_q * dY_q; dSphi_q = -cos_q * dY_q - sin_q * ddY_q
        if w_a > 0:
            n_t = 10; phi_q = np.linspace(0.0, 2.0 * np.pi, n_t, endpoint=False)
            wphi_q = np.full(n_t, 1.0 / n_t); norm_t = 2.0
        else:
            n_t = 1; phi_q = np.array([0.0]); wphi_q = np.array([1.0]); norm_t = 1.0
        cos_t = np.cos(phi_q); sin_t = np.sin(phi_q)
        h0_v, h1_v, a_v, h0p_v, ap_v = rng_ax.normal(size=5)
        if w_a == 0.0:
            h1_v = 0.0
        rv_a = r0_a + 0.37

        def eval_ax_4d(it, iu, eps_a, r_val):
            c = cos_t[it]; s = sin_t[it]; st = sin_q[iu]; ct = cos_q[iu]
            Sp = Sphi_q[iu]; dSp = dSphi_q[iu]
            fv_ = 1.0 - 2.0 * M_a / r_val + Q_a * Q_a / (r_val * r_val)
            fpv_ = 2.0 * M_a / (r_val * r_val) - 2.0 * Q_a * Q_a / (r_val ** 3)
            h = np.zeros((3, 3)); h[0, 0] = fv_; h[1, 1] = r_val * r_val; h[2, 2] = r_val * r_val * st * st
            h[0, 2] = h[2, 0] = eps_a * h0_v * c * Sp
            dh = np.zeros((3, 3, 3))
            dh[0, 0, 2] = dh[0, 2, 0] = -eps_a * h0_v * w_a * s * Sp
            dh[1, 0, 2] = dh[1, 2, 0] = eps_a * h0_v * c * dSp
            dh[1, 2, 2] = r_val * r_val * 2.0 * st * ct
            d2h = np.zeros((3, 3, 3, 3))
            d2h[0, 0, 0, 2] = d2h[0, 0, 2, 0] = -eps_a * h0_v * w_a * w_a * c * Sp
            d2h[0, 1, 0, 2] = d2h[0, 1, 2, 0] = d2h[1, 0, 0, 2] = d2h[1, 0, 2, 0] = -eps_a * h0_v * w_a * s * dSp
            ddSp = (ct / st) * dSp - L_a * Sp
            d2h[1, 1, 0, 2] = d2h[1, 1, 2, 0] = eps_a * h0_v * c * ddSp
            d2h[1, 1, 2, 2] = r_val * r_val * 2.0 * (ct * ct - st * st)
            hinv = np.linalg.inv(h); dhinv = np.einsum("ij,ajk,kl->ail", -hinv, dh, hinv)
            Tc = dh.transpose(1, 0, 2) + dh.transpose(1, 2, 0) - dh
            G3 = 0.5 * np.einsum("rl,lmn->rmn", hinv, Tc)
            dTc = d2h.transpose(0, 2, 1, 3) + d2h.transpose(0, 2, 3, 1) - d2h
            dG3 = 0.5 * (np.einsum("arl,lmn->armn", dhinv, Tc) + np.einsum("rl,almn->armn", hinv, dTc))
            Ric3 = (np.einsum("rrmn->mn", dG3) - np.einsum("nrmr->mn", dG3)
                    + np.einsum("rrl,lmn->mn", G3, G3) - np.einsum("rnl,lmr->mn", G3, G3))
            R3 = np.sum(hinv * Ric3)
            dh_dr = np.zeros((3, 3)); dh_dr[0, 0] = fpv_; dh_dr[1, 1] = 2 * r_val; dh_dr[2, 2] = 2 * r_val * st * st
            dh_dr[0, 2] = dh_dr[2, 0] = eps_a * h0p_v * c * Sp
            N_cov = np.array([0.0, 0.0, eps_a * h1_v * s * Sp])
            dN_cov = np.zeros((3, 3)); dN_cov[0, 2] = eps_a * h1_v * w_a * c * Sp; dN_cov[1, 2] = eps_a * h1_v * s * dSp
            DN = dN_cov - np.einsum("cab,c->ab", G3, N_cov)
            N_r = np.sqrt(1.0 / fv_ - N_cov @ hinv @ N_cov)
            K_ab = (dh_dr - DN - DN.T) / (2.0 * N_r)
            trK = np.sum(hinv * K_ab); K2 = np.sum((hinv @ K_ab) * (hinv @ K_ab).T)
            sqh = np.sqrt(np.linalg.det(h)) / st
            L_adm = -N_r * sqh * (R3 + trK * trK - K2)
            L_brane = (-4.0 * np.sqrt(f0_a) / r0_a) * sqh
            g4 = np.zeros((4, 4)); g4[1, 1] = 1.0 / fv_; idxs = [0, 2, 3]
            for i in range(3):
                g4[1, idxs[i]] = g4[idxs[i], 1] = N_cov[i]
                for j in range(3):
                    g4[idxs[i], idxs[j]] = h[i, j]
            g4inv = np.linalg.inv(g4)
            Fmat = np.zeros((4, 4), dtype=complex)
            Fmat[1, 0] = -1j * Q_a / (r_val * r_val); Fmat[0, 1] = -Fmat[1, 0]
            Fmat[1, 3] = eps_a * ap_v * c * Sp; Fmat[3, 1] = -Fmat[1, 3]
            Fmat[0, 3] = -eps_a * w_a * a_v * s * Sp; Fmat[3, 0] = -Fmat[0, 3]
            Fmat[2, 3] = eps_a * a_v * c * dSp; Fmat[3, 2] = -Fmat[2, 3]
            F2 = np.einsum("ab,cd,ac,bd->", g4inv, g4inv, Fmat, Fmat)
            return L_adm + np.sqrt(np.linalg.det(g4)) * F2 / st, L_brane

        eps_a = 1e-3; acc_bk = 0.0j; acc_br = 0.0j
        for it in range(n_t):
            for iu in range(len(u_q)):
                b0, br0 = eval_ax_4d(it, iu, 0.0, rv_a)[0], eval_ax_4d(it, iu, 0.0, r0_a)[1]
                bp, brp = eval_ax_4d(it, iu, eps_a, rv_a)[0], eval_ax_4d(it, iu, eps_a, r0_a)[1]
                bm, brm = eval_ax_4d(it, iu, -eps_a, rv_a)[0], eval_ax_4d(it, iu, -eps_a, r0_a)[1]
                b2p, br2p = eval_ax_4d(it, iu, 2 * eps_a, rv_a)[0], eval_ax_4d(it, iu, 2 * eps_a, r0_a)[1]
                b2m, br2m = eval_ax_4d(it, iu, -2 * eps_a, rv_a)[0], eval_ax_4d(it, iu, -2 * eps_a, r0_a)[1]
                acc_bk += wphi_q[it] * wu_q[iu] * (-(b2p + b2m) + 16 * (bp + bm) - 30 * b0) / (24 * eps_a * eps_a)
                acc_br += wphi_q[it] * wu_q[iu] * (-(br2p + br2m) + 16 * (brp + brm) - 30 * br0) / (24 * eps_a * eps_a)
        L4_ax = norm_t * acc_bk / L_a
        Br_ax = (norm_t * acc_br / L_a).real
        fv_a = 1.0 - 2.0 * M_a / rv_a + Q_a * Q_a / (rv_a * rv_a)
        X_a = h0p_v - w_a * h1_v - 2.0 * h0_v / rv_a
        L_pred_ax = (0.5 * X_a * X_a + q_a / (2 * fv_a * rv_a * rv_a) * h0_v * h0_v
                     + q_a * fv_a / (2 * rv_a * rv_a) * h1_v * h1_v
                     + 2 * fv_a * ap_v * ap_v + 2 * (w_a * w_a / fv_a + L_a / (rv_a * rv_a)) * a_v * a_v
                     + (4.0 / rv_a) * h0_v * h0p_v - (2.0 / (rv_a * rv_a)) * h0_v * h0_v
                     + (4j * Q_a / (rv_a * rv_a)) * (h0_v * ap_v + w_a * h1_v * a_v))
        err_bk = abs(L4_ax - L_pred_ax) / abs(L_pred_ax)
        err_br = abs(Br_ax - (2.0 / r0_a) * h0_v * h0_v) / max(1.0, abs(Br_ax))
        assert err_bk < 1e-8 and err_br < 1e-8
        print(f"  1F Axial 4D ADM+Max+brane (r0={r0_a},Q={Q_a},l={l_a},w={w_a}): bulk_rel={err_bk:.2e}, brane+(IBP)=+{Br_ax:.6f}-{2/r0_a*h0_v**2:.6f} (rel={err_br:.2e})")
    print("  [PASS] Block 1 passed.\n")


# =============================================================================
# BLOCK 2: EXACT POLYNOMIAL OFF-SHELL REDUCTION (BOTH Z2-ODD AND Z2-EVEN)
# =============================================================================

def run_block_2():
    print("=" * 78)
    print("[BLOCK 2] Exact polynomial off-shell reduction (BOTH Z2-odd and Z2-even)")
    print("=" * 78)
    V = ("f", "u", "L", "w2")
    f, u, L, w2 = [Poly.var(V, s) for s in V]
    O, Z = Poly.const(V, 1), Poly.const(V, 0)
    def D_op(p):
        return (O - f - u * u) * p.diff("f") - u * p.diff("u") + 2 * w2 * p.diff("w2")

    rfp = O - f - u * u
    D_lap = L * (O - u * u) + 4 * w2
    CKK_num = D_lap * D_lap + 2 * f * (L - 4 + 8 * u * u) * D_lap + f * f * L * L

    M0 = [[Z] * 7 for _ in range(7)]
    def ss(i, j, val):
        M0[i][j] = val; M0[j][i] = val
    ss(0, 0, f * L * (O - u * u))
    ss(0, 1, F(1, 2) * f * L * (L + 2))
    ss(0, 2, -2 * f * L * u)
    ss(0, 3, f * f * L)
    ss(0, 4, F(1, 2) * f * L * (O + f - u * u))
    ss(0, 6, F(1, 2) * f * L * L)
    ss(1, 1, 4 * f * L * u * u - L * w2)
    ss(1, 2, -4 * f * L * u)
    ss(1, 3, 2 * f * f * L)
    ss(1, 6, f * L * (O - F(1, 2) * L - 2 * u * u) - L * w2)
    ss(2, 2, 4 * f * L + 4 * w2)
    ss(2, 6, 2 * f * L * u)
    ss(3, 4, f * f * L)
    ss(3, 6, -f * f * L)
    ss(4, 4, -f * f * L)
    ss(4, 6, F(1, 2) * f * L * (O + f - u * u))
    ss(5, 5, 4 * f * f)
    ss(6, 6, -f * L * (O - u * u))

    v2f = [Z, O - 3 * f - u * u, Z, Z, -2 * f, Z, 2 * f]
    M1 = [[f * M0[i][j] - w2 * v2f[i] * v2f[j] for j in range(7)] for i in range(7)]
    assert (M1[6][6] + f * f * D_lap).is_zero()
    print("  2A: Exact c_{H2,H2}^{eff} = -D_lap / (2*L) < 0 verified identically.")

    b_p = []
    for i in range(6):
        kf_i, q_i = _strip_var(M1[i][6], 0)
        assert M1[i][6].is_zero() or kf_i >= 1
        b_p.append(Z if M1[i][6].is_zero() else q_i * (f ** (kf_i - 1)))
    S_num = [[D_lap * M1[i][j] + b_p[i] * b_p[j] for j in range(6)] for i in range(6)]

    g_num = rfp
    gp_num = D_op(rfp) * f - rfp * D_op(f)
    T = [[Z] * 6 for _ in range(6)]
    T[0][0] = 2 * f * f; T[0][4] = -f * g_num
    T[1][4] = 2 * f * f
    T[2][1] = 2 * f * f
    T[3][2] = 2 * f * f; T[3][4] = -gp_num; T[3][5] = -f * g_num
    T[4][5] = 2 * f * f
    T[5][3] = 2 * f * f
    SYK_sc = _mat_mul(_mat_tr(T), _mat_mul(S_num, T, Z), Z)

    assert SYK_sc[5][5].is_zero() and SYK_sc[5][2].is_zero() and SYK_sc[5][3].is_zero()
    print("  2B: SYK[K',K'] === SYK[K',Y'] === SYK[K',u4'] === 0 verified identically.")

    N_KpK = -(4 * w2 + L * (O + f - u * u) + 2 * f * (O - 3 * f + u * u))
    assert (SYK_sc[5][0] - 2 * (f ** 6) * L * D_lap * (L + 2 * f)).is_zero()
    assert (SYK_sc[5][1] - 8 * (f ** 6) * L * D_lap * u).is_zero()
    assert (SYK_sc[5][4] - (f ** 5) * L * D_lap * N_KpK).is_zero()
    print("  2C: Closed-form S_{K',Y}, S_{K',u4}, S_{K',K} (exact D_lap cancellation) verified.")

    # 2D: EXACT UNIFIED BOUNDARY IDENTITY FOR ARBITRARY (Y0, u40, K0, xi) AT THROAT!
    # Covers BOTH Z2-odd (Y0 = u40 = Kbar = 0 => exact xi-cancellation === 0)
    # AND Z2-even (unrestricted Y0, u40, K0, xi => exact absorption of xi into Kbar = K0 + 2*xi/r0)!
    Vb = ("u", "L", "w2", "Y0", "u40", "K0", "xi")
    ub, Lb, w2b, Y0, u40, K0, xib = [Poly.var(Vb, s) for s in Vb]
    Ob = Poly.const(Vb, 1)
    f0b = F(1, 3) * (Ob - ub * ub)
    H0b = Y0 - K0
    I_bdy_f0 = (
        F(1, 2) * f0b * f0b * H0b * H0b
        + 2 * f0b * f0b * H0b * K0
        + (-Lb * f0b * H0b + (f0b * (Lb - 6 * f0b + 2 * ub * ub) + 2 * w2b) * K0 - 4 * ub * f0b * u40) * xib
        + 2 * (w2b + f0b * (Lb - Ob + 2 * ub * ub)) * xib * xib
    )
    S_KpY_f0 = F(1, 4) * f0b * (Lb + 2 * f0b)
    S_Kpu4_f0 = ub * f0b
    S_KpK_f0 = -F(1, 8) * (4 * w2b + Lb * (Ob + f0b - ub * ub) + 2 * f0b * (Ob - 3 * f0b + ub * ub))
    I_ibp_f0 = -2 * S_KpY_f0 * K0 * Y0 - 2 * S_Kpu4_f0 * K0 * u40 - S_KpK_f0 * K0 * K0
    Kbar = K0 + 2 * xib
    AK_f0 = w2b + f0b * (Lb - Ob + 2 * ub * ub)
    I_target_f0 = F(1, 2) * f0b * f0b * Y0 * Y0 - F(1, 2) * Lb * f0b * Y0 * Kbar - 2 * ub * f0b * u40 * Kbar + F(1, 2) * AK_f0 * Kbar * Kbar
    assert (I_bdy_f0 + I_ibp_f0 - I_target_f0).is_zero()
    print("  2D: Unified exact throat identity I_bdy^{(2)} + I_{IBP,K} === (1/2)*r0*f0*Y0^2")
    print("      - (r0*L/2)*Y0*Kbar - (2Q/r0)*u40*Kbar + (r0/2)*A_K*Kbar^2 verified!")
    print("      -> Z2-odd (Y0=u40=Kbar=0): exact xi-cancellation === 0.")
    print("      -> Z2-even (free Y0,u40,K0,xi): xi absorbed identically into Kbar = K0 + 2*xi/r0 (A_K > 0).")

    dKpK_num = (N_KpK + D_op(N_KpK)) * f - N_KpK * D_op(f)
    CKK_sc = SYK_sc[4][4] - (f ** 4) * L * D_lap * dKpK_num
    assert (4 * CKK_sc - (f ** 4) * L * L * CKK_num).is_zero()
    print("  2E: Exact C_KK = L * [D_lap^2 + 2f(L-4+8u^2)D_lap + f^2*L^2] / (32*f^2*D_lap) > 0 verified.")

    AKYp_sc = SYK_sc[4][2] - 2 * (f ** 6) * L * D_lap * (L + 2 * f)
    assert SYK_sc[4][3].is_zero()
    assert (CKK_num - 16 * f * u * u * D_lap - (D_lap * D_lap + 2 * f * (L - 4) * D_lap + f * f * L * L)).is_zero()
    lhs_det = (f ** 12) * (L ** 4) * CKK_num - (AKYp_sc ** 2) - 16 * (f ** 13) * (L ** 4) * (u ** 2) * D_lap
    rhs_det = 4 * (f ** 13) * (L ** 4) * D_lap * (L - 2)
    assert (lhs_det - rhs_det).is_zero()
    print("  2F: Exact P_{11} > 0 and det(P) = 4*r^2*f^4*(L-2)/CKK_num verified identically.")
    print("  [PASS] Block 2 passed.\n")


# =============================================================================
# BLOCK 3: THEOREM 2 (l = 1 POLAR — BOTH Z2-ODD AND Z2-EVEN, BERNSTEIN PROOFS)
# =============================================================================

def run_block_3():
    print("=" * 78)
    print("[BLOCK 3] Theorem 2: l = 1 polar pointwise positivity (BOTH Z2-odd & Z2-even)")
    print("=" * 78)
    V = ("f", "u", "w2")
    f, u, w = [Poly.var(V, s) for s in V]
    O, Z = Poly.const(V, 1), Poly.const(V, 0)
    def D_op(p):
        return (O - f - u * u) * p.diff("f") - u * p.diff("u") + 2 * w * p.diff("w2")

    rfp = O - f - u * u
    D1 = O - u * u + 2 * w
    E1 = rfp + 2 * w
    CKK_p = E1 * E1 + 8 * f * u * u * D1

    M0 = [[Z] * 7 for _ in range(7)]
    def ss(i, j, val):
        M0[i][j] = val; M0[j][i] = val
    ss(0, 0, 2 * f * (O - u * u)); ss(0, 1, 4 * f); ss(0, 2, -4 * f * u)
    ss(0, 3, 2 * f * f); ss(0, 4, f * (O + f - u * u)); ss(0, 6, 2 * f)
    ss(1, 1, 8 * f * u * u - 2 * w); ss(1, 2, -8 * f * u); ss(1, 3, 4 * f * f)
    ss(1, 6, -4 * f * u * u - 2 * w); ss(2, 2, 8 * f + 4 * w); ss(2, 6, 4 * f * u)
    ss(3, 4, 2 * f * f); ss(3, 6, -2 * f * f); ss(4, 4, -2 * f * f)
    ss(4, 6, f * (O + f - u * u)); ss(5, 5, 4 * f * f); ss(6, 6, -2 * f * (O - u * u))

    v2f = [Z, O - 3 * f - u * u, Z, Z, -2 * f, Z, 2 * f]
    M1 = [[f * M0[i][j] - w * v2f[i] * v2f[j] for j in range(7)] for i in range(7)]
    b_p = []
    for i in range(6):
        kf_i, q_i = _strip_var(M1[i][6], 0)
        assert M1[i][6].is_zero() or kf_i >= 1
        b_p.append(Z if M1[i][6].is_zero() else q_i * (f ** (kf_i - 1)))
    S_num = [[2 * D1 * M1[i][j] + b_p[i] * b_p[j] for j in range(6)] for i in range(6)]

    g_num = rfp; gp_num = D_op(rfp) * f - rfp * D_op(f)
    T = [[Z] * 6 for _ in range(6)]
    T[0][0] = 2 * f * f; T[0][4] = -f * g_num
    T[1][4] = 2 * f * f; T[2][1] = 2 * f * f
    T[3][2] = 2 * f * f; T[3][4] = -gp_num; T[3][5] = -f * g_num
    T[4][5] = 2 * f * f; T[5][3] = 2 * f * f
    SYK_sc = _mat_mul(_mat_tr(T), _mat_mul(S_num, T, Z), Z)

    A_sc = [[SYK_sc[i][j] for j in range(5)] for i in range(5)]
    A_sc[4][4] = 4 * (f ** 4) * CKK_p
    A_sc[4][0] = A_sc[4][0] - 32 * (f ** 6) * D1 * (O - F(1, 2) * u * u); A_sc[0][4] = A_sc[4][0]
    A_sc[4][2] = A_sc[4][2] - 16 * (f ** 6) * D1 * (O + f); A_sc[2][4] = A_sc[4][2]
    A_sc[4][1] = A_sc[4][1] + 32 * (f ** 6) * D1 * u; A_sc[1][4] = A_sc[4][1]
    A_sc[4][3] = A_sc[4][3] - 32 * (f ** 6) * D1 * u; A_sc[3][4] = A_sc[4][3]
    Red_sc = [[A_sc[i][j] * A_sc[4][4] - A_sc[i][4] * A_sc[4][j] for j in range(4)] for i in range(4)]

    # 3A: Bulk Y-decoupling in phi = u4 - (2*Q*f/E1)*Y
    al_num = 2 * u * f
    alp_num = (al_num + D_op(al_num)) * E1 - al_num * D_op(E1)
    U = [[Z] * 4 for _ in range(4)]
    U[0][2] = E1 * E1
    U[1][0] = E1 * E1; U[1][2] = al_num * E1
    U[2][3] = E1 * E1
    U[3][1] = E1 * E1; U[3][2] = alp_num; U[3][3] = al_num * E1
    Sphi_sc = _mat_mul(_mat_tr(U), _mat_mul(Red_sc, U, Z), Z)
    DEN = 128 * (f ** 10) * D1 * CKK_p * (E1 ** 4)

    assert Sphi_sc[3][1].is_zero() and Sphi_sc[3][3].is_zero()
    assert (Sphi_sc[2][1] - Sphi_sc[3][0]).is_zero()
    assert (Sphi_sc[2][0] * DEN - (D_op(Sphi_sc[3][0]) * DEN - Sphi_sc[3][0] * D_op(DEN))).is_zero()
    assert (Sphi_sc[2][2] * DEN - ((Sphi_sc[3][2] + D_op(Sphi_sc[3][2])) * DEN - Sphi_sc[3][2] * D_op(DEN))).is_zero()
    print("  3A: Complete BULK decoupling of Y(r) in phi = u4 - 2*Q*f/(r*f'+2*r^2*w^2) * Y verified.")

    # 3B: Exact P_phi, C_phi, and Z2-odd Q_{phi,clean}
    assert (Red_sc[3][3] - 128 * (f ** 11) * D1 * E1 * E1).is_zero()
    k13, q13 = _strip_var(Red_sc[1][3], 0)
    k11, q11 = _strip_var(Red_sc[1][1], 0)
    assert k13 == 11 and k11 == 9
    Vd = ("f", "u", "D")
    fd, ud, Dd = [Poly.var(Vd, s) for s in Vd]
    Od = Poly.const(Vd, 1)
    def to_D(p):
        res = Poly(Vd)
        for (ef, eu, ew), c in p.terms.items():
            res = res + Poly.const(Vd, c) * (fd ** ef) * (ud ** eu) * ((F(1, 2) * (Dd - Od + ud * ud)) ** ew)
        return res
    q13_D = to_D(q13); q11_D = to_D(q11)
    assert all(e[2] >= 1 for e in q13_D.terms) and all(e[2] >= 1 for e in q11_D.terms)
    C_phi_num = Poly(Vd, {(e[0], e[1], e[2] - 1): c for e, c in q13_D.terms.items()})
    Q_phi_num = Poly(Vd, {(e[0], e[1], e[2] - 1): c for e, c in q11_D.terms.items()})
    assert (C_phi_num - (-512 * ud * ud * (fd + Dd))).is_zero()
    print("  3B: Exact P_phi = f*E1^2/CKK_1 > 0 and C_phi = -4*f*u^2*(f+D1)/(r*CKK_1) verified.")

    def D_D(p):
        return (Od - fd - ud * ud) * p.diff("f") - ud * p.diff("u") + 2 * (Dd - Od + 2 * ud * ud) * p.diff("D")
    E1_D = Dd - fd
    CKK_D = E1_D * E1_D + 8 * fd * ud * ud * Dd
    C_full = fd * C_phi_num
    dC_num = (-C_full + D_D(C_full)) * CKK_D - C_full * D_D(CKK_D)
    Q_clean_num = Q_phi_num * CKK_D - fd * dC_num

    # Helper: Bernstein expansion on wormhole simplex (y, yb, s, sb, w)
    V4 = ("f", "z", "u2", "w")
    f4, z4, u2_4, w4 = [Poly.var(V4, s) for s in V4]
    V5 = ("y", "yb", "s", "sb", "w")
    yp, ybp, sp, sbp, wp = [Poly.var(V5, s) for s in V5]
    f_wh = F(1, 3) * ybp * (sp * sp + 4 * sp * sbp + 3 * sbp * sbp) + yp * sbp * sbp
    z_wh = F(2, 3) * sp * (ybp * (sp + sbp) + 3 * yp * sbp)
    u2_wh = yp * sp * sp
    one_wh = (yp + ybp) * ((sp + sbp) ** 2)

    def to_wormhole_simplex(p_f_u_D):
        raw4 = Poly(V4)
        for (ef, eu, eD), c in p_f_u_D.terms.items():
            assert eu % 2 == 0
            raw4 = raw4 + Poly.const(V4, c) * (f4 ** ef) * (u2_4 ** (eu // 2)) * ((f4 + z4 + 2 * w4) ** eD)
        by_w = {}
        for (ef, ez, eu2, ew), c in raw4.terms.items():
            by_w.setdefault(ew, []).append(((ef, ez, eu2), c))
        res_wh = Poly(V5)
        for ew, lst in by_w.items():
            maxd = max(ef + ez + eu2 for (ef, ez, eu2), _ in lst)
            for (ef, ez, eu2), c in lst:
                rem = maxd - (ef + ez + eu2)
                res_wh = res_wh + Poly.const(V5, c) * (f_wh ** ef) * (z_wh ** ez) * (u2_wh ** eu2) * (one_wh ** rem) * (wp ** ew)
        return res_wh

    # 3C: Z2-odd Bernstein proof of Q_{phi,clean} > 0
    res_odd = to_wormhole_simplex(Q_clean_num)
    pos_odd = [c for c in res_odd.terms.values() if c > 0]
    neg_odd = [c for c in res_odd.terms.values() if c < 0]
    assert len(neg_odd) == 0 and len(pos_odd) > 0
    pure_odd = {e: c for e, c in res_odd.terms.items() if e[0] == 0 and e[3] == 0 and e[4] == 0}
    assert len(pure_odd) > 0 and all(c > 0 for c in pure_odd.values())
    print(f"  3C: [Z2-ODD]  Bernstein certificate for Q_{{phi,clean}} > 0: {len(pos_odd)}/{len(pos_odd)} POS, 0 NEG!")
    print(f"                Pure strict-positivity term (y=0, sb=0, w=0): {pure_odd}")

    # 3D: Z2-EVEN complete boundary Y0-decoupling, exact b_phi(r0), Riccati shift W_phi(r), and 704/704 Bernstein proof!
    Vuw = ("u", "w2")
    uu, ww = [Poly.var(Vuw, s) for s in Vuw]
    Ouw = Poly.const(Vuw, 1)
    f0_uw = F(1, 3) * (Ouw - uu * uu)
    def eval_th(p):
        res = Poly(Vuw)
        for (ef, eu, ew), c in p.terms.items():
            res = res + Poly.const(Vuw, c) * (f0_uw ** ef) * (uu ** eu) * (ww ** ew)
        return res
    S32_th = eval_th(Sphi_sc[3][2])
    S30_th = eval_th(Sphi_sc[3][0])
    S10_th = eval_th(Sphi_sc[1][0])
    DEN_th = eval_th(DEN)
    E1_th = 2 * f0_uw + 2 * ww
    AK_f0 = ww + f0_uw * (Ouw + 2 * uu * uu)
    B_pp_num = -2 * uu * uu * f0_uw
    B_pY_num = -uu * f0_uw * (E1_th + 4 * uu * uu * f0_uw)
    B_YY_num = (f0_uw * (AK_f0 - Ouw) * E1_th * E1_th
                - 8 * uu * uu * f0_uw * f0_uw * E1_th
                - 16 * (uu ** 4) * (f0_uw ** 3))
    assert (B_YY_num * DEN_th - 2 * AK_f0 * E1_th * E1_th * S32_th).is_zero()
    assert (B_pY_num * DEN_th - AK_f0 * E1_th * S30_th).is_zero()
    assert (2 * AK_f0 - (E1_th + 4 * f0_uw * uu * uu)).is_zero()
    CKK1_th = E1_th * E1_th + 8 * f0_uw * uu * uu * (f0_uw + E1_th)
    b_phi_num = 4 * f0_uw * f0_uw * uu * uu * E1_th * (Ouw - 2 * uu * uu)  # over AK_f0 * CKK1_th
    assert ((B_pp_num * DEN_th - AK_f0 * S10_th) * CKK1_th - b_phi_num * DEN_th).is_zero()
    # Check boundary residual b_phi(r0) + W_phi(r0) = 24*f0^3*u0^2*E10 / (r0*(E10+4*f0*u0^2)*CKK10) >= 0:
    # Since 2*AK_f0 = E1_th + 4*f0*u^2:
    #   b_phi = 8*f0^2*u^2*E1*(1 - 2*u^2) / ((E1+4*f0*u^2)*CKK1)
    #   W_phi(r0) = 8*f0^2*u^4*E1 / ((E1+4*f0*u^2)*CKK1)
    #   sum = 8*f0^2*u^2*E1*(1 - u^2) / ((E1+4*f0*u^2)*CKK1) = 24*f0^3*u^2*E1 / ((E1+4*f0*u^2)*CKK1) >= 0!
    assert (8 * f0_uw * f0_uw * uu * uu * E1_th * (Ouw - 2 * uu * uu)
            + 8 * f0_uw * f0_uw * (uu ** 4) * E1_th
            - 24 * (f0_uw ** 3) * uu * uu * E1_th).is_zero()

    # Check near-extremal throat scaling-limit Riccati ODE 2*W'(s) - W(s)^2/p(s) + q(s) === 0:
    Vs = ("s",)
    ss_v = Poly.var(Vs, "s")
    Ds = ss_v * ss_v + 8 * ss_v + 8
    Ws_n = 8 * ss_v; Ws_d = (ss_v + 4) * Ds
    Wsp_n = Ws_n.diff("s") * Ws_d - Ws_n * Ws_d.diff("s")
    assert (2 * Wsp_n - 64 * Ds + 32 * ss_v * ((ss_v + 4) ** 2)).is_zero()
    assert F(8 * 2, (2 + 4) * (4 + 16 + 8)) == F(2, 21)

    # Exact Bernstein certificate for Q_{phi,eff} = Q_{phi,clean} + W_phi' - W_phi^2 / P_phi > 0!
    DenW = E1_D + 4 * fd * ud * ud
    W_base = 8 * fd * fd * (ud ** 4)
    W_num = W_base * E1_D
    Den_tot = DenW * CKK_D
    Wp_num = (-W_num + D_D(W_num)) * Den_tot - W_num * D_D(Den_tot)
    Q_eff_num = Q_clean_num * DenW * DenW + 128 * fd * Wp_num - 128 * W_base * W_base * CKK_D
    res_ev = to_wormhole_simplex(Q_eff_num)
    pos_ev = [c for c in res_ev.terms.values() if c > 0]
    neg_ev = [c for c in res_ev.terms.values() if c < 0]
    assert len(neg_ev) == 0 and len(pos_ev) > 0
    pure_ev = {e: c for e, c in res_ev.terms.items() if e[0] == 0 and e[3] == 0 and e[4] == 0}
    assert len(pure_ev) > 0 and all(c > 0 for c in pure_ev.values())
    print("  3D: [Z2-EVEN] Complete BOUNDARY Y0-decoupling (Y0^2 === 0, phi0*Y0 === 0), exact b_phi(r0),")
    print("                near-extremal Riccati ODE 2*W'-W^2/p+q === 0 (W(2)=2/21), and")
    print("                b_phi(r0) + W_phi(r0) = 24*f0^3*u0^2*E10 / (r0*(E10+4*f0*u0^2)*CKK1) >= 0 verified!")
    print(f"                Bernstein certificate for Q_{{phi,eff}} > 0: {len(pos_ev)}/{len(pos_ev)} POS, 0 NEG!")
    print(f"                Pure strict-positivity term (y=0, sb=0, w=0): {pure_ev}")
    print("  [PASS] Block 3 passed.\n")


# =============================================================================
# BLOCK 4: BASE CASES (Q = 0, ALL l >= 2 — BOTH Z2-ODD AND Z2-EVEN)
# =============================================================================

def run_block_4():
    print("=" * 78)
    print("[BLOCK 4] Q = 0, all l >= 2 base cases (BOTH Z2-odd and Z2-even Bernstein)")
    print("=" * 78)
    Vd = ("f", "L", "D")
    fd, Ld, Dd = [Poly.var(Vd, s) for s in Vd]
    Od = Poly.const(Vd, 1)
    def D_d(p):
        return (Od - fd) * p.diff("f") + 2 * (Dd - Ld) * p.diff("D")
    def ddr(p):
        return F(3, 2) * (Od - fd) * D_d(p)

    CKKd = Dd * Dd + 2 * fd * (Ld - 4) * Dd + fd * fd * Ld * Ld
    N_KYd = -F(1, 2) * fd * Ld * Ld + (3 * fd - F(1, 2) * Ld - Od) * Dd
    br_Cd = (-F(1, 2) * Ld * Ld + Dd) * CKKd - Ld * N_KYd * (fd * Ld - Dd)
    br_Qd = (F(1, 4) * (Ld ** 3) + Dd) * CKKd - Ld * N_KYd * N_KYd
    assert all(e[2] >= 1 for e in br_Cd.terms) and all(e[2] >= 1 for e in br_Qd.terms)
    C_num_d = Poly(Vd, {(e[0], e[1], e[2] - 1): c for e, c in br_Cd.terms.items()})
    Q_raw_d = Poly(Vd, {(e[0], e[1], e[2] - 1): c for e, c in br_Qd.terms.items()})
    fC = fd * C_num_d
    dC_num_d = (fC + D_d(fC)) * CKKd - fC * D_d(CKKd)
    Q_clean_num_d = Q_raw_d * CKKd - dC_num_d  # Q_{Y,clean} = Q_clean_num_d / (2 * CKK^2)

    Vt = ("t", "tb", "s", "w")
    t, tb, sp, wp = [Poly.var(Vt, x) for x in Vt]
    def to_bern_Q0(poly_fLD):
        max_df = max(e[0] for e in poly_fLD.terms)
        Qb = Poly(Vt)
        for (ef, eL, eD), c in poly_fLD.terms.items():
            rem_f = max_df - ef
            Qb = Qb + (Poly.const(Vt, c) * ((t + F(1, 3) * tb) ** ef) * ((t + tb) ** rem_f)
                       * ((sp + 6) ** eL) * ((sp + 6 + 4 * wp) ** eD))
        return Qb, max_df

    # 4A: Z2-odd Q = 0 Bernstein certificate
    Q_bern_odd, max_df_odd = to_bern_Q0(Q_clean_num_d)
    pos_o = [c for c in Q_bern_odd.terms.values() if c > 0]
    neg_o = [c for c in Q_bern_odd.terms.values() if c < 0]
    assert len(neg_o) == 0 and len(pos_o) > 0
    c_th_o = Q_bern_odd.terms.get((0, max_df_odd, 0, 0), F(0))
    c_inf_o = Q_bern_odd.terms.get((max_df_odd, 0, 0, 0), F(0))
    assert c_th_o > 0 and c_inf_o > 0
    print(f"  4A: [Z2-ODD]  Bernstein certificate for Q_{{Y,clean}} > 0 (f in [1/3,1], L>=6, w>=0):")
    print(f"                {len(pos_o)}/{len(pos_o)} strictly positive rational coeffs, 0 negative! (endpoints: {c_th_o}, {c_inf_o})")

    # 4B: Z2-even Q = 0 exact B_{clean,00}(r0; 0) & Riccati shift W_Y(r) Bernstein certificate!
    # At throat f = 1/3 (r0 = 1): AK4 = 3*D + L - 4 = 4*AK, B_even[0,0] = 1/6 - L^2/(2*AK4), C_Y(r0) = C_num_d(1/3)/(6*CKK0)
    VL = ("L", "D")
    Lp, Dp = [Poly.var(VL, s) for s in VL]
    def at_f13(p):
        res = Poly(VL)
        for (ef, eL, eD), c in p.terms.items():
            res = res + Poly.const(VL, c * (F(1, 3) ** ef)) * (Lp ** eL) * (Dp ** eD)
        return res
    CKK0_th = at_f13(CKKd)
    Cnum0_th = at_f13(C_num_d)
    AK4_th = 3 * Dp + Lp - 4
    # 6 * AK4 * CKK0 * B_{clean,00} === -(8/3)*L^2*(L - 2) => B_{clean,00} = -4*L^2*(L-2)/(9*AK4*CKK0)!
    B_num_th = AK4_th * CKK0_th - 3 * Lp * Lp * CKK0_th - AK4_th * Cnum0_th
    assert (B_num_th + F(8, 3) * Lp * Lp * (Lp - 2)).is_zero()

    # Riccati shift W_Y(r) = 4*r0^2*f^2*L^2*(L-2) / (r*(3*D + L - 4)*CKK), with r0/r = (3/2)*(1 - f):
    # At r = r0 (f = 1/3): W_Y(r0) = 4*r0*(1/9)*L^2*(L-2)/(AK4*CKK0) = -B_{clean,00}(r0; 0) IDENTICALLY!
    AK4 = 3 * Dd + Ld - 4
    inv_r = F(3, 2) * (Od - fd)
    W_num = 4 * fd * fd * Ld * Ld * (Ld - 2) * inv_r
    Den_W = AK4 * CKKd
    Wp_num = ddr(W_num) * Den_W - W_num * ddr(Den_W)
    W2_over_P_num = 8 * fd * (Ld ** 3) * (Ld - 2) * (inv_r ** 4) * CKKd
    assert (2 * (fd ** 3) * Ld * (Ld - 2) * W2_over_P_num - W_num * W_num * inv_r * inv_r * CKKd).is_zero()
    Q_eff_even_num = Q_clean_num_d * AK4 * AK4 + 2 * Wp_num - 2 * W2_over_P_num

    Q_bern_ev, max_df_ev = to_bern_Q0(Q_eff_even_num)
    pos_e = [c for c in Q_bern_ev.terms.values() if c > 0]
    neg_e = [c for c in Q_bern_ev.terms.values() if c < 0]
    assert len(neg_e) == 0 and len(pos_e) > 0
    c_th_e = Q_bern_ev.terms.get((0, max_df_ev, 0, 0), F(0))
    c_inf_e = Q_bern_ev.terms.get((max_df_ev, 0, 0, 0), F(0))
    assert c_th_e > 0 and c_inf_e > 0
    # Direct dimensional check at r0 = 2.5, L = 12, w = 0.7:
    r0_c, L_c, w_c = 2.5, 12.0, 0.7
    M_c = r0_c / 3.0; f0_c = 1.0 / 3.0; Dl_c = L_c + 4.0 * r0_c * r0_c * w_c * w_c
    CKK0_c = Dl_c * Dl_c + 2.0 * f0_c * (L_c - 4.0) * Dl_c + f0_c * f0_c * L_c * L_c
    Red0_c, _ = eval_reduced_4x4(r0_c, M_c, 0.0, L_c, w_c)
    Be0_c = eval_B_even(r0_c, 0.0, L_c, w_c)
    Bclean_c = Be0_c[0, 0] - Red0_c[0, 2]
    Bclean_form = -4.0 * r0_c * L_c * L_c * (L_c - 2.0) / (9.0 * (3.0 * Dl_c + L_c - 4.0) * CKK0_c)
    WY_c = 4.0 * r0_c * r0_c * f0_c * f0_c * L_c * L_c * (L_c - 2.0) / (r0_c * (3.0 * Dl_c + L_c - 4.0) * CKK0_c)
    assert abs(Bclean_c - Bclean_form) < 1e-14 and abs(Bclean_c + WY_c) < 1e-14
    print("  4B: [Z2-EVEN] Exact B_{clean,00}(r0; Q=0) = -4*r0*L^2*(L-2) / (9*(3*D_l+L-4)*CKK_0) verified (incl. r0=2.5)!")
    print(f"                Riccati shift W_Y(r) = 4*r0^2*f^2*L^2*(L-2)/(r*(3*D_l+L-4)*CKK_0) cancels B_{{clean,00}} identically;")
    print(f"                Bernstein cert for Q_{{Y,eff}} > 0: {len(pos_e)}/{len(pos_e)} POS, 0 NEG! (endpoints: {c_th_e}, {c_inf_e})")
    print("  [PASS] Block 4 passed.\n")


# =============================================================================
# BLOCK 5: GENERAL-SYMBOLIC (M, Q, L, W) LARGE-r ASYMPTOTIC DIAGONALIZATION
# =============================================================================

def run_block_5():
    print("=" * 78)
    print("[BLOCK 5] General-symbolic (M, Q, L, W) large-r asymptotic diagonalization")
    print("=" * 78)
    V = QLW.V
    Mp, Qp, Lp, Wp = [QLW(Poly.var(V, x)) for x in V]

    for is_dynamic in (False, True):
        Wv = Wp if is_dynamic else QLW(0)
        ORD = 11
        eps = SeriesQLW.eps_pow(1, 1, ORD)
        r_s = SeriesQLW.eps_pow(-1, 1, ORD)
        S0 = SeriesQLW({}, ORD); S1 = SeriesQLW.const(1, ORD)
        f_s = SeriesQLW({0: QLW(1), 1: -2 * Mp, 2: Qp * Qp}, ORD)
        fp_s = SeriesQLW({2: 2 * Mp, 3: -2 * Qp * Qp}, ORD)
        u_s = SeriesQLW({1: Qp}, ORD)
        w2_s = SeriesQLW.eps_pow(-2, Wv, ORD) if is_dynamic else S0
        inv_f = _s_inv(f_s)
        inv_L = QLW(1, a=1)

        Mm = [[S0] * 8 for _ in range(8)]
        def ss(i, j, val):
            Mm[i][j] = val; Mm[j][i] = val
        ss(0, 0, QLW(F(1, 2)) * (S1 - u_s * u_s))
        ss(0, 1, SeriesQLW.const(QLW(F(1, 4)) * (Lp + QLW(2)), ORD))
        ss(0, 2, -u_s * eps)
        ss(0, 3, QLW(F(1, 2)) * r_s * f_s)
        ss(0, 4, QLW(F(1, 4)) * r_s * (S1 + f_s - u_s * u_s))
        ss(0, 6, SeriesQLW.const(QLW(F(1, 4)) * Lp, ORD))
        ss(1, 1, QLW(2) * u_s * u_s - QLW(F(1, 2)) * w2_s * inv_f)
        ss(1, 2, QLW(-2) * u_s * eps)
        ss(1, 3, r_s * f_s)
        ss(1, 6, SeriesQLW.const(QLW(F(1, 4)) * (QLW(2) - Lp), ORD) - u_s * u_s - QLW(F(1, 2)) * w2_s * inv_f)
        ss(1, 7, QLW(F(1, 2)) * (S1 - QLW(3) * f_s - u_s * u_s) * inv_f * w2_s * eps)
        ss(2, 2, QLW(2) * eps * eps + SeriesQLW.const(QLW(2) * inv_L * Wv, ORD) * inv_f)
        ss(2, 6, u_s * eps)
        ss(3, 4, QLW(F(1, 2)) * r_s * r_s * f_s)
        ss(3, 6, QLW(-F(1, 2)) * r_s * f_s)
        ss(4, 4, QLW(-F(1, 2)) * r_s * r_s * f_s)
        ss(4, 6, QLW(F(1, 4)) * r_s * (S1 + f_s - u_s * u_s))
        ss(4, 7, -w2_s)
        ss(5, 5, SeriesQLW.const(QLW(2) * inv_L, ORD) * f_s)
        ss(6, 6, QLW(-F(1, 2)) * (S1 - u_s * u_s))
        ss(6, 7, w2_s * eps)
        ss(7, 7, SeriesQLW.const(QLW(F(1, 2)) * Lp * Wv, ORD))

        if is_dynamic:
            inv77 = SeriesQLW.const(QLW(2, a=1, c=1), ORD)
            M1 = [[Mm[i][j] - Mm[i][7] * Mm[7][j] * inv77 for j in range(7)] for i in range(7)]
        else:
            M1 = [[Mm[i][j] for j in range(7)] for i in range(7)]
        inv66 = _s_inv(M1[6][6])
        S = [[M1[i][j] - M1[i][6] * M1[6][j] * inv66 for j in range(6)] for i in range(6)]

        g_s = QLW(F(1, 2)) * r_s * fp_s * inv_f
        gp_s = _s_ddr(g_s)
        T = [[S0] * 6 for _ in range(6)]
        T[0][0] = S1; T[0][4] = -g_s; T[1][4] = S1; T[2][1] = S1
        T[3][2] = S1; T[3][4] = -gp_s; T[3][5] = -g_s; T[4][5] = S1; T[5][3] = S1
        SYK = _mat_mul(_mat_tr(T), _mat_mul(S, T, S0), S0)
        A = [[SYK[i][j] for j in range(5)] for i in range(5)]
        A[4][4] = A[4][4] - _s_ddr(SYK[5][4])
        A[4][0] = A[4][0] - _s_ddr(SYK[5][0]); A[0][4] = A[4][0]
        A[4][2] = A[4][2] - SYK[5][0]; A[2][4] = A[4][2]
        A[4][1] = A[4][1] - _s_ddr(SYK[5][1]); A[1][4] = A[4][1]
        A[4][3] = A[4][3] - SYK[5][1]; A[3][4] = A[4][3]
        invKK = _s_inv(A[4][4])
        Red = [[A[i][j] - A[i][4] * A[4][j] * invKK for j in range(4)] for i in range(4)]

        Cs00 = Red[0][2]; Cs11 = Red[1][3]
        Cs01 = QLW(F(1, 2)) * (Red[0][3] + Red[1][2])
        Ca01 = QLW(F(1, 2)) * (Red[0][3] - Red[1][2])
        Rc = [[S0] * 4 for _ in range(4)]
        Rc[0][0] = Red[0][0] - _s_ddr(Cs00)
        Rc[1][1] = Red[1][1] - _s_ddr(Cs11)
        Rc[0][1] = Red[0][1] - _s_ddr(Cs01); Rc[1][0] = Rc[0][1]
        Rc[0][3] = Ca01; Rc[3][0] = Ca01
        Rc[1][2] = -Ca01; Rc[2][1] = -Ca01
        Rc[2][2] = Red[2][2]; Rc[3][3] = Red[3][3]
        Rc[2][3] = Red[2][3]; Rc[3][2] = Red[2][3]

        if not is_dynamic:
            expected = {
                (0, 0): (0, QLW(F(1, 2)) * Lp),
                (1, 1): (2, QLW(2)),
                (2, 2): (-2, QLW(F(1, 2))),
                (3, 3): (0, QLW(2, a=1)),
                (0, 1): (2, QLW(-2) * Qp),
                (0, 3): (2, -Mp * Qp * QLW(1, b=1)),
                (1, 2): (2, Mp * Qp * QLW(1, b=1)),
                (2, 3): (1, QLW(-2) * Mp * Qp * QLW(1, b=1)),
            }
            diag_pow = [0, 2, -2, 0]
            tag = "STATIC (W = 0)"
        else:
            expected = {
                (0, 0): (2, QLW(F(1, 8)) * Lp * (Lp - QLW(2)) * QLW(1, c=1)),
                (1, 1): (0, QLW(2) * Wp * QLW(1, a=1)),
                (2, 2): (2, QLW(F(1, 8)) * Lp * (Lp - QLW(2)) * QLW(1, c=2)),
                (3, 3): (0, QLW(2, a=1)),
                (0, 1): (2, -Qp),
                (0, 3): (3, Qp * QLW(1, c=1)),
                (1, 2): (3, -Qp * QLW(1, c=1)),
                (2, 3): (2, -Qp * QLW(1, c=1)),
            }
            diag_pow = [2, 0, 2, 0]
            tag = "DYNAMIC (W > 0)"

        print(f"  5{'B' if is_dynamic else 'A'}: {tag} exact general-symbolic (M, Q, L, W) leading entries:")
        assert Rc[0][2].lead()[1].is_zero() and Rc[1][3].lead()[1].is_zero()
        for (i, j), (k_exp, c_exp) in expected.items():
            k_act, c_act = Rc[i][j].lead()
            assert k_act == k_exp and c_act == c_exp, f"Mismatch at ({i},{j}): got ({k_act}, {c_act})"
            if i != j:
                norm_decay = k_act - 0.5 * (diag_pow[i] + diag_pow[j])
                assert norm_decay >= 1.0
            print(f"      Rc[{i},{j}] = {c_act} * r^({-k_act:+d}) + O(r^({-k_act-1:+d}))")

    # 5C-5D: Exact general-symbolic Laurent boundedness of T(r) = A_P @ A_Y^{-1}:
    #        STATIC:  ||diag(r^-1, r^-1, 1, 1) * T(r) * D(r)^{-1}||_op = O(1) => r^-1*Psi_*, d_*Psi_* in L^2
    #        DYNAMIC: ||T(r) * D(r)^{-1}||_op = O(1) => Psi_*, d_*Psi_* in L^2 (H^1 directly!)
    def _inv4_series(Ms, ord_):
        A = [[Ms[i][j] for j in range(4)] for i in range(4)]
        I = [[SeriesQLW.const(1 if i == j else 0, ord_) for j in range(4)] for i in range(4)]
        for col in range(4):
            piv = min(range(col, 4), key=lambda rr: A[rr][col].val())
            A[col], A[piv] = A[piv], A[col]
            I[col], I[piv] = I[piv], I[col]
            inv_p = _s_inv(A[col][col])
            for j in range(4):
                A[col][j] = A[col][j] * inv_p
                I[col][j] = I[col][j] * inv_p
            for rr in range(4):
                if rr != col and A[rr][col].c:
                    fac = A[rr][col]
                    for j in range(4):
                        A[rr][j] = A[rr][j] - fac * A[col][j]
                        I[rr][j] = I[rr][j] - fac * I[col][j]
        return I

    for is_dynamic in (False, True):
        ORD_T = 6
        Wv = Wp if is_dynamic else QLW(0)
        eps = SeriesQLW.eps_pow(1, 1, ORD_T); eps2 = SeriesQLW.eps_pow(2, 1, ORD_T)
        eps3 = SeriesQLW.eps_pow(3, 1, ORD_T); eps4 = SeriesQLW.eps_pow(4, 1, ORD_T)
        r_s = SeriesQLW.eps_pow(-1, 1, ORD_T)
        S0 = SeriesQLW({}, ORD_T); S1 = SeriesQLW.const(1, ORD_T)
        f_s = SeriesQLW({0: QLW(1), 1: -2 * Mp, 2: Qp * Qp}, ORD_T)
        fp_s = SeriesQLW({2: 2 * Mp, 3: -2 * Qp * Qp}, ORD_T)
        inv_f = _s_inv(f_s)
        n_q = QLW(F(1, 2)) * (Lp - QLW(2))
        Lam_s = SeriesQLW({0: n_q, 1: QLW(3) * Mp, 2: QLW(-2) * Qp * Qp}, ORD_T)
        Lamp_s = SeriesQLW({2: QLW(-3) * Mp, 3: QLW(4) * Qp * Qp}, ORD_T)
        inv_Lam = _s_inv(Lam_s)
        g_s = QLW(F(1, 2)) * r_s * fp_s * inv_f
        gp_s = _s_ddr(g_s)
        inv_L = QLW(1, a=1)
        A_Y = [[S0] * 4 for _ in range(4)]; A_P = [[S0] * 4 for _ in range(4)]
        for col in range(4):
            K = S1 if col == 0 else S0; H1t = S1 if col == 1 else S0
            u4 = S1 if col == 2 else S0; u5 = S1 if col == 3 else S0
            H = ((n_q * eps2 + SeriesQLW.const(Wv, ORD_T) * inv_f + QLW(F(1, 2)) * fp_s * eps
                  - QLW(F(1, 4)) * fp_s * fp_s * inv_f + QLW(2) * Qp * Qp * eps4) * K
                 - (QLW(F(1, 4)) * Lp * fp_s * eps2 + SeriesQLW.const(Wv, ORD_T) * eps) * H1t
                 - QLW(4) * Qp * inv_L * eps3 * u5 - QLW(2) * Qp * eps4 * u4) * r_s * r_s * inv_Lam
            Kp = H * eps - (eps - QLW(F(1, 2)) * fp_s * inv_f) * K + QLW(F(1, 2)) * Lp * eps2 * H1t
            Hp = Kp - fp_s * inv_f * H + SeriesQLW.const(Wv, ORD_T) * inv_f * H1t - QLW(4) * Qp * inv_L * eps2 * inv_f * u5
            H1tp = (H + K - QLW(4) * Qp * inv_L * eps2 * u4 - fp_s * H1t) * inv_f
            Zg = (r_s * K - f_s * H1t) * inv_Lam
            dZg = f_s * ((K + r_s * Kp - fp_s * H1t - f_s * H1tp) * inv_Lam - (r_s * K - f_s * H1t) * Lamp_s * inv_Lam * inv_Lam)
            P1h = QLW(F(1, 4)) * Lp * Zg; dP1h = QLW(F(1, 4)) * Lp * dZg
            P2 = u4 - QLW(F(1, 2)) * Lp * Qp * eps * Zg
            dP2 = u5 - QLW(F(1, 2)) * Lp * Qp * eps * dZg + QLW(F(1, 2)) * Lp * Qp * f_s * eps2 * Zg
            A_Y[0][col] = H + g_s * K; A_Y[1][col] = u4
            A_Y[2][col] = Hp + gp_s * K + g_s * Kp; A_Y[3][col] = u5 * inv_f
            A_P[0][col] = P1h; A_P[1][col] = P2; A_P[2][col] = dP1h; A_P[3][col] = dP2
        T_fwd = _mat_mul(A_P, _inv4_series(A_Y, ORD_T), S0)
        row_w = [0, 0, 0, 0] if is_dynamic else [1, 1, 0, 0]
        col_w = [-1, 0, -1, 0] if is_dynamic else [0, -1, 1, 0]
        for i in range(4):
            for j in range(4):
                assert T_fwd[i][j].val() + row_w[i] + col_w[j] >= 0
        if not is_dynamic:
            print("  5C: STATIC  (W = 0) exact symbolic ||diag(r^-1,r^-1,1,1)*T(r)*D(r)^-1||_op = O(1) (16/16 entries)!")
        else:
            print("  5D: DYNAMIC (W > 0) exact symbolic ||T(r)*D(r)^-1||_op = O(1) (16/16 entries) => Psi_* in H^1 directly!")
    print("  [PASS] Block 5 passed.\n")


# =============================================================================
# BLOCK 6: 4D=4D ISOMORPHISM & ZERO-MODE NONEXISTENCE (BOTH PARITIES, l >= 2)
# =============================================================================

def run_block_6():
    print("=" * 78)
    print("[BLOCK 6] 4D=4D isomorphism & zero-mode nonexistence (BOTH parities, l >= 2)")
    print("=" * 78)

    # 6A: Exact symbolic proof that all 5 bulk Euler-Lagrange eqs of L_RN^{(2)} vanish on the
    #     4-ODE linearized RN system (with H0 = H2 = H) AND exact |det(A_P)|, |det(A_Y)| > 0!
    V = ("f", "u", "L", "w2")
    f, u, L, w2 = [Poly.var(V, s) for s in V]
    O, Z = Poly.const(V, 1), Poly.const(V, 0)
    def D_op(p):
        return (O - f - u * u) * p.diff("f") - u * p.diff("u") + 2 * w2 * p.diff("w2")
    fp = O - f - u * u
    fpp = D_op(fp) - fp
    Lam = F(1, 2) * (L + O - 3 * f - u * u)
    Lamp = F(1, 2) * (-3 * O + 3 * f + 5 * u * u)
    SCL = 4 * L * (f ** 2) * Lam

    for col in range(4):
        K = SCL if col == 0 else Z
        H1t = SCL if col == 1 else Z
        u4 = SCL if col == 2 else Z
        u5 = SCL if col == 3 else Z
        if col == 0:
            H = L * f * (4 * f * (F(1, 2) * L - O + F(1, 2) * fp + 2 * u * u) + 4 * w2 - fp * fp)
        elif col == 1:
            H = -4 * L * (f ** 2) * (F(1, 4) * fp * L + w2)
        elif col == 2:
            H = -8 * L * (f ** 2) * u
        else:
            H = -16 * (f ** 2) * u
        f_Kp = f * H - (f - F(1, 2) * fp) * K + F(1, 2) * f * L * H1t
        f_Hp = f_Kp - fp * H + w2 * H1t - (16 * f * f * Lam * u if col == 3 else Z)
        f_H1tp = H + K - (16 * f * f * Lam * u if col == 2 else Z) - fp * H1t
        f_u5p = (f * L + w2) * u4 - f * L * u * K

        el_H1t = (O - 3 * f - u * u) * w2 * f * K - 2 * f * w2 * f_Kp + 2 * f * f * w2 * H + f * f * L * w2 * H1t
        el_H2 = (f * (L - 2 + 2 * u * u) * f * H + (f * (2 - L - 4 * u * u) - 2 * w2) * f * K
                 + 4 * f * f * u * u4 - 2 * f * f * f_Hp + f * (O + f - u * u) * f_Kp + 4 * f * f * w2 * H1t)
        el_u4 = 4 * f_u5p + 4 * f * L * u * K - 4 * (f * L + w2) * u4
        f2_Kpp = (f * f_Hp - f * f * H + (f * f + F(1, 2) * f * fpp - F(1, 2) * fp * fp) * K
                  - (f - F(1, 2) * fp) * f_Kp - f * f * L * H1t + F(1, 2) * f * L * f_H1tp)
        f_dpH0 = f * (2 * f + 2 * fp) * K + (4 * f + fp) * f_Kp + f2_Kpp
        f_dLH0 = (f * (O - u * u + F(1, 2) * L) * f * H + F(1, 2) * f * (L + 2) * f * K
                  - 2 * f * f * u * u4 + f * f * f_Hp + F(1, 2) * f * (O + f - u * u) * f_Kp)
        el_H0 = f * f_dpH0 - f_dLH0
        Lf_dpK = L * ((2 * f + 2 * fp) * f * H + 2 * f * f_Hp - 2 * f * w2 * H1t - w2 * f_H1tp) - 4 * u * f_u5p
        Lf_dLK = L * (2 * (f * (O - u * u) - F(1, 2) * w2) * H + 2 * (2 * f * u * u - F(1, 2) * w2) * K
                      - 4 * f * u * u4 + 2 * f * f_Hp + (O - 3 * f - u * u) * w2 * H1t)
        el_K = Lf_dpK - Lf_dLK
        assert el_H1t.is_zero() and el_H2.is_zero() and el_u4.is_zero() and el_H0.is_zero() and el_K.is_zero()

    # Exact det[(K, H1t) -> (Zg, d_*Zg)] === f / Lam_RN > 0:
    m00 = 2 * Lam; m01 = -2 * f * Lam
    m10 = Lam * (fp - 2 * f) - 2 * f * Lamp; m11 = f * L * Lam + 2 * f * f * Lamp
    assert (m00 * m11 - m01 * m10 - 4 * f * (Lam ** 3)).is_zero()

    # Exact self-contained symbolic derivation of (-d_*^2 + V^+(r) + w^2*I_2) Psi = 0 from the 4-ODE RN system,
    # proving symmetry V_{12}^+ === V_{21}^+ (w^2-independent) AND exact Chandrasekhar match tr(V^+)===V1^++V2^+, det(V^+)===V1^+*V2^+!
    H_c = [
        L * (4 * f * (F(1, 2) * L - O + F(1, 2) * fp + 2 * u * u) + 4 * w2 - fp * fp),
        -4 * L * f * (F(1, 4) * fp * L + w2),
        -8 * L * f * u,
        -16 * f * u,
    ]
    rKp_c = [H_c[0] - 4 * L * (f - F(1, 2) * fp) * Lam, H_c[1] + 2 * L * L * f * Lam, H_c[2], H_c[3]]
    rH1hp_c = [H_c[0] + 4 * L * f * Lam, H_c[1] - 4 * L * f * (fp + f) * Lam, H_c[2] - 16 * f * u * Lam, H_c[3]]
    ru4hp_c = [Z, Z, -4 * L * f * Lam, 4 * L * Lam]
    ru5p_c = [-4 * L * L * f * u * Lam, Z, 4 * L * (w2 + f * L) * Lam, Z]
    M_evo = [[f * c for c in rKp_c], rH1hp_c, [f * c for c in ru4hp_c], [f * c for c in ru5p_c]]
    D_evo = 4 * L * f * f * Lam
    Zg_n = [O, -f, Z, Z]
    Ze_n = [-F(1, 2) * L * u, F(1, 2) * L * u * f, Lam, Z]
    num_A = [rKp_c[j] - rH1hp_c[j] for j in range(4)]
    dZg_n = [4 * L * f * Lam + num_A[0] - 4 * L * f * Lamp,
             -4 * L * f * (f + fp) * Lam + num_A[1] + 4 * L * f * f * Lamp,
             num_A[2], num_A[3]]
    dZg_d = 4 * L * Lam * Lam
    dZe_n = [-F(1, 2) * L * u * (dZg_n[0] - 4 * L * f * Lam),
             -F(1, 2) * L * u * (dZg_n[1] + 4 * L * f * f * Lam),
             -F(1, 2) * L * u * dZg_n[2],
             dZg_d - F(1, 2) * L * u * dZg_n[3]]
    ddZg_n = [Z] * 4; ddZe_n = [Z] * 4
    for j in range(4):
        t1 = D_op(dZg_n[j]) * D_evo + sum((dZg_n[i] * M_evo[i][j] for i in range(4)), Z)
        ddZg_n[j] = t1 * dZg_d - dZg_n[j] * D_op(dZg_d) * D_evo
        s1 = D_op(dZe_n[j]) * D_evo + sum((dZe_n[i] * M_evo[i][j] for i in range(4)), Z)
        ddZe_n[j] = s1 * dZg_d - dZe_n[j] * D_op(dZg_d) * D_evo
    den_dd = 64 * (L ** 3) * f * (Lam ** 5)
    rhs1 = [ddZg_n[j] - w2 * Zg_n[j] * 64 * (L ** 3) * f * (Lam ** 4) for j in range(4)]
    rhs2 = [ddZe_n[j] - w2 * Ze_n[j] * 64 * (L ** 3) * f * (Lam ** 4) for j in range(4)]
    assert rhs1[3].is_zero() and rhs2[3].is_zero()
    assert (rhs1[1] + f * rhs1[0]).is_zero() and (rhs2[1] + f * rhs2[0]).is_zero()
    for j in range(4):
        assert rhs1[j].diff("w2").is_zero() and rhs2[j].diff("w2").is_zero()
    V11_num = rhs1[0] * Lam + F(1, 2) * L * u * rhs1[2]
    V12_bar = F(1, 4) * L * rhs1[2]
    V21_lhs = 4 * (rhs2[0] * Lam + F(1, 2) * L * u * rhs2[2])
    V22_num = rhs2[2]
    assert (V21_lhs - L * (L - 2) * V12_bar).is_zero()
    S1_ch = 2 * (L - 2) + 3 * (O - f + u * u)
    P1_ch = 2 * (L - 2) * Lam
    A_ch = (L - 2) * (L - O - f + u * u)
    B_ch = 2 * ((L - 2) ** 2) * f
    tr_ch_num = 2 * fp * P1_ch * P1_ch + A_ch * S1_ch * P1_ch + B_ch * (S1_ch * S1_ch - 2 * P1_ch)
    det_ch_num = (fp * fp * P1_ch * P1_ch + fp * A_ch * S1_ch * P1_ch + fp * B_ch * (S1_ch * S1_ch - 2 * P1_ch)
                  + A_ch * A_ch * P1_ch + A_ch * B_ch * S1_ch + B_ch * B_ch)
    assert ((V11_num + V22_num) * P1_ch * P1_ch - tr_ch_num * f * den_dd).is_zero()
    assert ((V11_num * V22_num - (L - 2) * V12_bar * V12_bar) * P1_ch * P1_ch - det_ch_num * f * f * den_dd * den_dd).is_zero()
    print("  6A: Exact symbolic 4D=4D isomorphism & Schrödinger reduction:")
    print("      all 5 bulk EL eqs === 0 on 4-ODE RN system (4/4 cols); det[(K,H1t)->(Zg,d_*Zg)] === f/Lam_RN > 0;")
    print("      (-d_*^2 + V^+ + w^2) Psi = 0 derived symbolically with V12 === V21 & exact Chandrasekhar tr/det match!")

    # 6B: Z2-odd exact rational verification of (c_0, c_1, alpha) from linearized RN 4-ODEs at r = r0
    for yv, Lv, Wv in [(F(0), F(6), F(0)), (F(1, 4), F(6), F(0)), (F(1, 4), F(6), F(1, 9)),
                       (F(9, 25), F(12), F(1)), (F(4, 5), F(20), F(2)), (F(16, 25), F(30), F(5, 4))]:
        f0 = (1 - yv) / 3; fp0 = 2 * f0; Lam0 = Lv / 2; Lamp0 = -1 + 2 * yv; n = Lv / 2 - 1
        for mode in ("K1_u50", "K0_H1t1"):
            if mode == "K0_H1t1" and yv == 0:
                continue
            if mode == "K1_u50":
                Kv = F(1); u5t = F(0)
                H1tv = (Lv - 1 + 2 * yv + Wv / f0) / (f0 * Lv / 2 + Wv)
            else:
                Kv = F(0); H1tv = F(1)
                u5t = -(Lv / (4 * yv)) * (f0 * Lv / 2 + Wv) * H1tv
            Hv = -Kv
            rhs_H = (n + Wv / f0 + 2 * yv) * Kv - (f0 * Lv / 2 + Wv) * H1tv - (4 * yv / Lv) * u5t
            assert rhs_H / (Lv / 2) == Hv
            Kpv = Hv - (1 - fp0 / (2 * f0)) * Kv + (Lv / 2) * H1tv
            H1tpv = (Hv + Kv - fp0 * H1tv) / f0
            Zg = (Kv - f0 * H1tv) / Lam0
            dZg = f0 * ((Kv + Kpv - fp0 * H1tv - f0 * H1tpv) / Lam0 - (Kv - f0 * H1tv) * Lamp0 / (Lam0 ** 2))
            combo = dZg / Zg - (8 * yv / (Lv * (Lv - 2))) * (u5t / Zg) + (4 * yv / (Lv - 2)) * (dZg / Zg - f0)
            c0_ex = (3 * Lv ** 3 - 3 * Lv ** 2 * (1 - 2 * yv) - 2 * Lv * (1 - 5 * yv + 4 * yv ** 2)
                     + 4 * (1 - 5 * yv + 8 * yv ** 2 - 4 * yv ** 3)) / (3 * Lv * (Lv - 2))
            c1_ex = Lv / ((Lv - 2) * f0)
            assert combo == -(c0_ex + c1_ex * Wv)
    print("  6B: [Z2-ODD]  Exact (c0, c1, alpha) Robin BC verified identically from linearized RN ODEs.")

    # 6C: Z2-odd 16/16 positive Bernstein proof of r0*c0 / (1 + alpha^2) >= L/2 + 2
    V2 = ("y", "yb", "s")
    yp, ybp, sp = [Poly.var(V2, x) for x in V2]
    Lp = sp + 6; one = yp + ybp
    c0_num = (3 * (Lp ** 3) * (one ** 3) - 3 * (Lp ** 2) * (one ** 2) * (one - 2 * yp)
              - 2 * Lp * one * (one ** 2 - 5 * yp * one + 4 * yp * yp)
              + 4 * (one ** 3 - 5 * yp * one ** 2 + 8 * yp * yp * one - 4 * (yp ** 3)))
    rhs_1 = 3 * Lp * (F(1, 2) * Lp + 2) * ((Lp - 2) * one + 4 * yp) * (one ** 2)
    diff_1 = c0_num - rhs_1
    assert all(c > 0 for c in diff_1.terms.values())
    print(f"  6C: [Z2-ODD]  r0*c0/(1+alpha^2) >= L/2 + 2 certified by {len(diff_1.terms)}/{len(diff_1.terms)} positive Bernstein coeffs.")

    # 6D: Z2-odd gap polynomial and exact polynomial proof of 2*c0*c1/(1+alpha^2)^2 >= 45 > 1 (for all L >= 6, y in [0,1))
    Vk = ("k",)
    kp = Poly.var(Vk, "k")
    lp = kp + 2; Lpk = lp * (lp + 1)
    gap_poly = ((Lpk + 4) ** 2) * (lp ** 2) - 4 * ((lp + 1) * (lp + 2) * (lp ** 2) + 4 * (lp + 2))
    assert all(c > 0 for c in gap_poly.terms.values())
    # Exact monotonicity: (L-2) - (1-y)(L-2+4y) = y*(L-6+4y) >= 0 => c1/(r0*(1+a^2)) >= 3*L/(L-2);
    # and 3*L*(L+4)/(L-2) >= 45 <=> L^2 + 4L - 15(L-2) = sL^2 + sL >= 0 for sL = L - 6 >= 0!
    assert (Lp * Lp + 4 * Lp - 15 * (Lp - 2) - (sp * sp + sp)).is_zero()
    assert ((Lp - 2) * one * one - ybp * ((Lp - 2) * one + 4 * yp) - yp * (sp * one + 4 * yp)).is_zero()
    print(f"  6D: [Z2-ODD]  4*l^2*[(L/2+2)^2 - M_{{V,l}}*r0^2] = {gap_poly} > 0; 2*c0*c1/(1+alpha^2)^2 >= 45 > 1 (exact!).")

    # 6E: 100% SELF-CONTAINED EXACT RATIONAL SYLVESTER BERNSTEIN PROOF OF V^+(r) > (3/2)*(f/r^2)*I_2
    #     + exact polynomial identities for (3/2)*(f/r^2) < V_{1,2}^+(r) < M_{V,l} + dense numerical cross-check!
    tr_A_num = tr_ch_num - 3 * P1_ch * P1_ch
    det_A_num = 4 * det_ch_num - 6 * tr_ch_num + 9 * P1_ch * P1_ch
    V5s = ("y", "yb", "s", "sb", "sL")
    y5, yb5, s5, sb5, sL5 = [Poly.var(V5s, x) for x in V5s]
    f_wh5 = F(1, 3) * yb5 * (s5 * s5 + 4 * s5 * sb5 + 3 * sb5 * sb5) + y5 * sb5 * sb5
    u2_wh5 = y5 * s5 * s5
    one_wh5 = (y5 + yb5) * ((s5 + sb5) ** 2)

    def _to_wh5(p_fuL):
        V3t = ("f", "u2", "sL")
        f3, u23, sL3 = [Poly.var(V3t, x) for x in V3t]
        p3 = Poly(V3t)
        for (ef, eu, eL, ew), c in p_fuL.terms.items():
            assert ew == 0 and eu % 2 == 0
            p3 = p3 + Poly.const(V3t, c) * (f3 ** ef) * (u23 ** (eu // 2)) * ((sL3 + 6) ** eL)
        by_sL = {}
        for (ef, eu2, esL), c in p3.terms.items():
            by_sL.setdefault(esL, []).append(((ef, eu2), c))
        res = Poly(V5s)
        for esL, lst in by_sL.items():
            maxd = max(ef + eu2 for (ef, eu2), _ in lst)
            for (ef, eu2), c in lst:
                res = res + Poly.const(V5s, c) * (f_wh5 ** ef) * (u2_wh5 ** eu2) * (one_wh5 ** (maxd - ef - eu2)) * (sL5 ** esL)
        return res

    tr_wh = _to_wh5(tr_A_num)
    det_wh = _to_wh5(det_A_num)
    assert all(c > 0 for c in tr_wh.terms.values()) and all(c > 0 for c in det_wh.terms.values())
    # Verify all algebraic identities of the elementary upper/lower bound proof (3/2)*(f/r^2) < V_{1,2}^+(r) < M_{V,l}:
    Valg = ("l", "u")
    ll_a, uu_a = [Poly.var(Valg, x) for x in Valg]
    n_a = F(1, 2) * (ll_a - 1) * (ll_a + 2)
    assert (9 + 8 * n_a - (2 * ll_a + 1) ** 2).is_zero()
    assert (2 * n_a + (2 * ll_a + 4) - (ll_a + 1) * (ll_a + 2)).is_zero()
    assert (4 * n_a * (n_a + 1) - (ll_a - 1) * ll_a * (ll_a + 1) * (ll_a + 2)).is_zero()
    assert (2 * n_a - 2 * (ll_a - 1) - ll_a * (ll_a - 1)).is_zero()
    assert ((18 * uu_a * uu_a + 8 * n_a) ** 2 - 36 * uu_a * uu_a * (9 * uu_a * uu_a + 8 * n_a) - 64 * n_a * n_a).is_zero()
    # Dense numerical sanity cross-check:
    max_ratio = 0.0
    min_scaled_V = float("inf")
    for l in [2, 3, 4, 5, 10, 25]:
        n = l * (l + 1) / 2.0 - 1.0
        MV_r02 = (l + 1) * (l + 2) + 4.0 * (l + 2) / (l * l)
        for y in [0.0, 0.1, 0.5, 0.9, 0.99, 0.9999]:
            M = (1.0 + 2.0 * y) / 3.0
            for sigma in np.linspace(0.01, 1.0, 100):
                r = 1.0 / sigma; w_m = M * sigma; u2 = y * sigma * sigma
                fv = 1.0 - 2.0 * w_m + u2; rfpv = 2.0 * (w_m - u2)
                sq = np.sqrt(9.0 * w_m * w_m + 8.0 * n * u2)
                for al in (3.0 * w_m + sq, 3.0 * w_m - sq):
                    denom = 2.0 * n + al
                    assert denom > 0
                    scaled_v = (4.0 * n * (n + 1.0) + al * rfpv) / denom - 4.0 * n * al * fv / (denom * denom)
                    Vj = (fv / (r * r)) * scaled_v
                    assert scaled_v > 1.5
                    min_scaled_V = min(min_scaled_V, scaled_v)
                    max_ratio = max(max_ratio, Vj / MV_r02)
    assert max_ratio < 1.0 and min_scaled_V > 1.5
    print(f"  6E: Self-contained Sylvester Bernstein proof of V^+ > (3/2)*(f/r^2)*I_2:")
    print(f"      tr: {len(tr_wh.terms)}/{len(tr_wh.terms)} POS (min={min(tr_wh.terms.values())}), det: {len(det_wh.terms)}/{len(det_wh.terms)} POS (min={min(det_wh.terms.values())});")
    print(f"      all 5 algebraic bound identities exact; dense check min((r^2/f)V_j^+)={min_scaled_V:.6f}, max(V_j^+/M_{{V,l}})={max_ratio:.6f}.")

    # 6F: [Z2-EVEN] EXACT MULTIVARIATE POLYNOMIAL PROOF OF NATURAL BC === T2(r0) @ (d_*Psi - R_even Psi)
    #     AND 28/28 PURE-RATIONAL BERNSTEIN PROOF OF V^+ + diag(0, Delta V_22) >= (3/4)*(f/r^2)*I_2!
    D_lap = L * (O - u * u) + 4 * w2
    CKK_num = D_lap * D_lap + 2 * f * (L - 4 + 8 * u * u) * D_lap + f * f * L * L
    M0 = [[Z] * 7 for _ in range(7)]
    def ss(i, j, val): M0[i][j] = val; M0[j][i] = val
    ss(0, 0, f * L * (O - u * u)); ss(0, 1, F(1, 2) * f * L * (L + 2)); ss(0, 2, -2 * f * L * u)
    ss(0, 3, f * f * L); ss(0, 4, F(1, 2) * f * L * (O + f - u * u)); ss(0, 6, F(1, 2) * f * L * L)
    ss(1, 1, 4 * f * L * u * u - L * w2); ss(1, 2, -4 * f * L * u); ss(1, 3, 2 * f * f * L)
    ss(1, 6, f * L * (O - F(1, 2) * L - 2 * u * u) - L * w2); ss(2, 2, 4 * f * L + 4 * w2); ss(2, 6, 2 * f * L * u)
    ss(3, 4, f * f * L); ss(3, 6, -f * f * L); ss(4, 4, -f * f * L)
    ss(4, 6, F(1, 2) * f * L * (O + f - u * u)); ss(5, 5, 4 * f * f); ss(6, 6, -f * L * (O - u * u))
    v2f = [Z, O - 3 * f - u * u, Z, Z, -2 * f, Z, 2 * f]
    M1 = [[f * M0[i][j] - w2 * v2f[i] * v2f[j] for j in range(7)] for i in range(7)]
    b_p = []
    for i in range(6):
        kf_i, q_i = _strip_var(M1[i][6], 0)
        b_p.append(Z if M1[i][6].is_zero() else q_i * (f ** (kf_i - 1)))
    S_num = [[D_lap * M1[i][j] + b_p[i] * b_p[j] for j in range(6)] for i in range(6)]
    g_num = fp; gp_num = D_op(fp) * f - fp * D_op(f)
    Tm = [[Z] * 6 for _ in range(6)]
    Tm[0][0] = 2 * f * f; Tm[0][4] = -f * g_num; Tm[1][4] = 2 * f * f; Tm[2][1] = 2 * f * f
    Tm[3][2] = 2 * f * f; Tm[3][4] = -gp_num; Tm[3][5] = -f * g_num; Tm[4][5] = 2 * f * f; Tm[5][3] = 2 * f * f
    SYK_sc = _mat_mul(_mat_tr(Tm), _mat_mul(S_num, Tm, Z), Z)
    A_sc = [[SYK_sc[i][j] for j in range(5)] for i in range(5)]
    A_sc[4][4] = F(1, 4) * (f ** 4) * L * L * CKK_num
    A_sc[4][0] = A_sc[4][0] - 2 * (f ** 6) * L * D_lap * (L + 2 * f + 2 * fp); A_sc[0][4] = A_sc[4][0]
    A_sc[4][2] = A_sc[4][2] - 2 * (f ** 6) * L * D_lap * (L + 2 * f);          A_sc[2][4] = A_sc[4][2]
    A_sc[4][1] = A_sc[4][1] + 8 * (f ** 6) * L * D_lap * u;                    A_sc[1][4] = A_sc[4][1]
    A_sc[4][3] = A_sc[4][3] - 8 * (f ** 6) * L * D_lap * u;                    A_sc[3][4] = A_sc[4][3]

    V3 = ("u", "L", "w2")
    uu, LL, ww = [Poly.var(V3, s) for s in V3]
    O3, Z3 = Poly.const(V3, 1), Poly.const(V3, 0)
    f0 = F(1, 3) * (O3 - uu * uu)
    def to_th(p):
        res = Poly(V3)
        for (ef, eu, eL, ew), c in p.terms.items():
            res = res + Poly.const(V3, c) * (f0 ** ef) * (uu ** eu) * (LL ** eL) * (ww ** ew)
        return res
    A_th = [[to_th(A_sc[i][j]) for j in range(5)] for i in range(5)]
    Dlap_th = LL * (O3 - uu * uu) + 4 * ww
    CKK_th = Dlap_th * Dlap_th + 2 * f0 * (LL - 4 + 8 * uu * uu) * Dlap_th + f0 * f0 * LL * LL
    DEN_Red = 2 * (f0 ** 10) * (LL ** 3) * Dlap_th * CKK_th
    Red_th_sc = [[A_th[i][j] * A_th[4][4] - A_th[i][4] * A_th[4][j] for j in range(4)] for i in range(4)]
    AK_f0 = ww + f0 * (LL - O3 + 2 * uu * uu)
    Be_8AK = [[4 * f0 * AK_f0 - f0 * LL * LL, -4 * f0 * LL * uu], [-4 * f0 * LL * uu, -16 * f0 * uu * uu]]
    gp0_2f0 = -2 * O3 + 4 * uu * uu
    Lamp0 = -O3 + 2 * uu * uu
    T2_sc = [
        [-LL * LL * (LL - 2) * f0, 8 * LL * uu * f0],
        [-4 * LL * (LL - 2) * uu * f0, -16 * (AK_f0 - 2 * uu * uu * f0)],
    ]
    for col in range(4):
        K_v = 4 * (LL ** 2) * (f0 ** 2) if col == 0 else Z3
        H1_v = 4 * (LL ** 2) * (f0 ** 2) if col == 1 else Z3
        u4_v = 4 * (LL ** 2) * (f0 ** 2) if col == 2 else Z3
        u5_v = 4 * (LL ** 2) * (f0 ** 2) if col == 3 else Z3
        if col == 0:
            H0_v = 8 * LL * f0 * (f0 * (F(1, 2) * LL - O3 + 2 * uu * uu) + ww)
        elif col == 1:
            H0_v = -8 * LL * (f0 ** 2) * (F(1, 2) * f0 * LL + ww)
        elif col == 2:
            H0_v = -16 * LL * (f0 ** 2) * uu
        else:
            H0_v = -32 * (f0 ** 2) * uu
        Kp_v = H0_v + F(1, 2) * LL * H1_v
        if col == 1:
            H0p_v = Kp_v - 2 * H0_v + 4 * (LL ** 2) * f0 * ww
        elif col == 3:
            H0p_v = Kp_v - 2 * H0_v - 16 * LL * f0 * uu
        else:
            H0p_v = Kp_v - 2 * H0_v
        Y0_v = H0_v + K_v
        Yp0_v = H0p_v + Kp_v + (2 * (LL ** 2) * f0 * gp0_2f0 if col == 0 else Z3)
        u4p0_v = 4 * (LL ** 2) * f0 if col == 3 else Z3
        vec_v = [Y0_v, u4_v, Yp0_v, u4p0_v]
        res_Y_sc = (-8 * AK_f0 * sum((Red_th_sc[2][k] * vec_v[k] for k in range(4)), Z3)
                    + DEN_Red * (Be_8AK[0][0] * Y0_v + Be_8AK[0][1] * u4_v))
        res_u4_sc = (-8 * AK_f0 * sum((Red_th_sc[3][k] * vec_v[k] for k in range(4)), Z3)
                     + DEN_Red * (Be_8AK[1][0] * Y0_v + Be_8AK[1][1] * u4_v))
        f0H1tp_v = H0_v + K_v - (16 * LL * (f0 ** 2) * uu if col == 2 else Z3) - 2 * f0 * H1_v
        Zg_v = 8 * LL * (f0 ** 2) if col == 0 else (-8 * LL * (f0 ** 3) if col == 1 else Z3)
        L_dZg_v = 2 * f0 * (K_v + Kp_v - 2 * f0 * H1_v - f0H1tp_v) - 2 * f0 * Lamp0 * Zg_v
        Ze_v = u4_v - F(1, 2) * LL * uu * Zg_v
        L_dZe_v = LL * u5_v - F(1, 2) * LL * uu * L_dZg_v + F(1, 2) * (LL ** 2) * uu * f0 * Zg_v
        L2_E1 = LL * L_dZg_v - 2 * f0 * LL * Zg_v - 8 * f0 * uu * Ze_v
        L2_E2 = LL * L_dZe_v - F(1, 2) * (LL ** 2) * (LL - 2) * f0 * uu * Zg_v + 4 * f0 * uu * uu * LL * Ze_v
        assert ((LL ** 3) * res_Y_sc - DEN_Red * (T2_sc[0][0] * L2_E1 + T2_sc[0][1] * L2_E2)).is_zero()
        assert ((LL ** 3) * res_u4_sc - DEN_Red * (T2_sc[1][0] * L2_E1 + T2_sc[1][1] * L2_E2)).is_zero()
    det_T2_sc = T2_sc[0][0] * T2_sc[1][1] - T2_sc[0][1] * T2_sc[1][0]
    assert (det_T2_sc - 16 * (LL ** 2) * AK_f0 * f0 * (LL - 2)).is_zero()
    # Direct dimensional check of r0-restored Natural_BC === T2(r0) @ Robin_BC(Zg, Ze) === T2_tilde(r0) @ (d_*Psi - R_even Psi) at r0 = 2.5:
    r0_n, Q_n, L_n, w_n = 2.5, 0.9, 12.0, 0.7
    M_n = (r0_n ** 2 + 2 * Q_n ** 2) / (3 * r0_n); f0_n = (1 - Q_n ** 2 / r0_n ** 2) / 3; fp0_n = 2 * f0_n / r0_n
    fpp0_n = -4 * M_n / r0_n ** 3 + 6 * Q_n ** 2 / r0_n ** 4; u0_n = Q_n / r0_n
    AK_n = r0_n ** 2 * w_n ** 2 / f0_n + L_n - 1 + 2 * u0_n ** 2; Lam0_n = L_n / 2; Lamp0_n = -3 * M_n / r0_n ** 2 + 4 * Q_n ** 2 / r0_n ** 3
    g0_n = r0_n * fp0_n / (2 * f0_n); gp0_n = (fp0_n + r0_n * fpp0_n) / (2 * f0_n) - r0_n * fp0_n ** 2 / (2 * f0_n ** 2)
    Red_n, _ = eval_reduced_4x4(r0_n, M_n, Q_n, L_n, w_n); Be_n = eval_B_even(r0_n, Q_n, L_n, w_n)
    Kn, H1tn, u4n, u5n = 0.7, -0.4, 0.5, -0.3
    Hn = (((L_n / 2 - 1) / r0_n ** 2 + w_n ** 2 / f0_n + fp0_n / (2 * r0_n) - fp0_n ** 2 / (4 * f0_n) + 2 * Q_n ** 2 / r0_n ** 4) * Kn
          - (fp0_n * L_n / (4 * r0_n ** 2) + w_n ** 2 / r0_n) * H1tn - (4 * Q_n / (L_n * r0_n ** 3)) * u5n - (2 * Q_n / r0_n ** 4) * u4n) / (Lam0_n / r0_n ** 2)
    Kpn = Hn / r0_n - (1 / r0_n - fp0_n / (2 * f0_n)) * Kn + (L_n / (2 * r0_n ** 2)) * H1tn
    Hpn = Kpn - (fp0_n / f0_n) * Hn + (w_n ** 2 / f0_n) * H1tn - (4 * Q_n / (L_n * r0_n ** 2 * f0_n)) * u5n
    H1tpn = ((Hn + Kn) - (4 * Q_n / (L_n * r0_n ** 2)) * u4n - fp0_n * H1tn) / f0_n
    Y0n = Hn + g0_n * Kn; Yp0n = Hpn + gp0_n * Kn + g0_n * Kpn; u4p0n = u5n / f0_n
    res_n = 2.0 * (-(Red_n @ np.array([Y0n, u4n, Yp0n, u4p0n]))[2:4] + Be_n @ np.array([Y0n, u4n]))
    Zgn = (r0_n * Kn - f0_n * H1tn) / Lam0_n
    dZgn = f0_n * ((Kn + r0_n * Kpn - fp0_n * H1tn - f0_n * H1tpn) / Lam0_n - (r0_n * Kn - f0_n * H1tn) * Lamp0_n / (Lam0_n ** 2))
    Zen = u4n - (L_n * Q_n / (2 * r0_n)) * Zgn
    dZen = u5n - (L_n * Q_n / (2 * r0_n)) * dZgn + (L_n * Q_n * f0_n / (2 * r0_n ** 2)) * Zgn
    E_Z = np.array([dZgn - (2 * f0_n / (L_n * r0_n)) * (Zgn + (4 * u0_n / L_n) * Zen),
                    dZen - (2 * f0_n / (L_n * r0_n)) * ((L_n * (L_n - 2) * u0_n / 4.0) * Zgn - 2 * u0_n ** 2 * Zen)])
    T2_n = np.array([[-r0_n * L_n * (L_n - 2) / (4 * AK_n), +2 * r0_n * u0_n / AK_n],
                     [-(L_n - 2) * u0_n / AK_n, -(4 / L_n) * (1 - 2 * u0_n ** 2 / AK_n)]])
    assert np.linalg.norm(res_n - T2_n @ E_Z) < 1e-13
    assert abs(np.linalg.det(T2_n) - r0_n * (L_n - 2) / AK_n) < 1e-13
    print("  6F: [Z2-EVEN] Exact multivariate polynomial identity Natural_BC === T2(r0) @ Robin_BC(Zg, Ze)")
    print("                verified identically on all 4 basis cols (and at r0=2.5); det(T2) === r0*(L-2)/A_K > 0!")

    # 6G: Pure-rational Bernstein proof of 3/2 + 2*u^2*(r*f' - 3*f - 2*f*u^2) >= 3/4 > 0!
    V4 = ("y", "yb", "s", "sb")
    y4, yb4, s4, sb4 = [Poly.var(V4, x) for x in V4]
    f_wh4 = F(1, 3) * yb4 * (s4 * s4 + 4 * s4 * sb4 + 3 * sb4 * sb4) + y4 * sb4 * sb4
    z_wh4 = F(2, 3) * s4 * (yb4 * (s4 + sb4) + 3 * y4 * sb4)
    u2_wh4 = y4 * s4 * s4
    one_wh4 = (y4 + yb4) * ((s4 + sb4) ** 2)
    pot_margin = F(3, 4) * (one_wh4 ** 3) + 2 * u2_wh4 * (z_wh4 * one_wh4 - 3 * f_wh4 * one_wh4 - 2 * f_wh4 * u2_wh4)
    assert all(c > 0 for c in pot_margin.terms.values())
    print(f"  6G: [Z2-EVEN] Pure-rational Bernstein proof: 3/2 + 2*u^2*(r*f' - 3*f - 2*f*u^2) >= 3/4")
    print(f"                certified by {len(pot_margin.terms)}/{len(pot_margin.terms)} strictly positive coeffs (min = {min(pot_margin.terms.values())})!")
    print("  [PASS] Block 6 passed.\n")


# =============================================================================
# BLOCK 7: DIRECT P1 FEM COERCIVITY CHECK (BOTH Z2-ODD & Z2-EVEN, 120 POINTS)
# =============================================================================

def run_block_7():
    print("=" * 78)
    print("[BLOCK 7] Direct P1 FEM coercivity check (BOTH Z2-odd and Z2-even, 120 pts)")
    print("=" * 78)
    r0 = 1.0
    gp, gw = leggauss(4)

    # 7A: l = 1 Z2-odd Dirichlet FEM (15 points)
    N1 = 120
    s_grid = np.linspace(0.0, 1.0, N1 + 1)
    r_grid_1 = r0 + 15.0 * (s_grid ** 4)
    min_l1_odd = float("inf")
    for Q in [0.0, 0.5, 0.9, 0.99, 0.999]:
        M = (r0 ** 2 + 2.0 * Q ** 2) / (3.0 * r0)
        for w in [0.0, 1.0, 10.0]:
            ndof = N1 - 1
            Kmat = np.zeros((ndof, ndof)); Mmat = np.zeros((ndof, ndof))
            for e in range(N1):
                ra, rb = r_grid_1[e], r_grid_1[e + 1]; h = rb - ra
                for sg, wg0 in zip(gp, gw):
                    rv = 0.5 * (ra + rb) + 0.5 * h * sg; wg = 0.5 * h * wg0
                    Red, _ = eval_reduced_4x4(rv, M, Q, 2.0, w)
                    P_p = Red[3, 3]; C_p = Red[1, 3]; Q_p = Red[1, 1]
                    Ns = [(rb - rv) / h, (rv - ra) / h]; dNs = [-1.0 / h, 1.0 / h]
                    nodes = [e - 1, e]
                    for a in range(2):
                        ga = nodes[a]
                        if ga < 0 or ga >= ndof:
                            continue
                        for b in range(2):
                            gb = nodes[b]
                            if gb < 0 or gb >= ndof:
                                continue
                            Kmat[ga, gb] += wg * (P_p * dNs[a] * dNs[b]
                                                  + C_p * (Ns[a] * dNs[b] + dNs[a] * Ns[b])
                                                  + Q_p * Ns[a] * Ns[b])
                            Mmat[ga, gb] += wg * Ns[a] * Ns[b]
            lam0 = eigh(Kmat, Mmat, eigvals_only=True, subset_by_index=[0, 0])[0]
            min_l1_odd = min(min_l1_odd, lam0)
            assert lam0 > 0.0
    print(f"  7A: [l=1 Z2-ODD]  15/15 pts strictly positive! min(lam_0) = {min_l1_odd:.6e} > 0.")

    # 7B: l >= 2 Z2-odd Dirichlet FEM (45 points)
    N2 = 100
    s_grid2 = np.linspace(0.0, 1.0, N2 + 1)
    r_grid_2 = r0 + 12.0 * (s_grid2 ** 4)
    min_l2_odd = float("inf"); worst_odd = None
    for l in [2, 3, 5]:
        L = float(l * (l + 1))
        for Q in [0.0, 0.5, 0.9, 0.99, 0.999]:
            M = (r0 ** 2 + 2.0 * Q ** 2) / (3.0 * r0)
            for w in [0.0, 1.0, 10.0]:
                ndof = 2 * (N2 - 1)
                Kmat = np.zeros((ndof, ndof)); Mmat = np.zeros((ndof, ndof))
                for e in range(N2):
                    ra, rb = r_grid_2[e], r_grid_2[e + 1]; h = rb - ra
                    for sg, wg0 in zip(gp, gw):
                        rv = 0.5 * (ra + rb) + 0.5 * h * sg; wg = 0.5 * h * wg0
                        Red, cKK = eval_reduced_4x4(rv, M, Q, L, w)
                        assert cKK > 0.0
                        N0 = (rb - rv) / h; N1v = (rv - ra) / h; dN0 = -1.0 / h; dN1 = 1.0 / h
                        B = np.array([[N0, 0.0, N1v, 0.0], [0.0, N0, 0.0, N1v],
                                      [dN0, 0.0, dN1, 0.0], [0.0, dN0, 0.0, dN1]])
                        Ke = wg * (B.T @ Red @ B); Me = wg * (B[:2, :].T @ B[:2, :])
                        gmap = []
                        if e >= 1:
                            gmap += [(2 * (e - 1), 0), (2 * (e - 1) + 1, 1)]
                        if e + 1 <= N2 - 1:
                            gmap += [(2 * e, 2), (2 * e + 1, 3)]
                        for g1, l1 in gmap:
                            for g2, l2 in gmap:
                                Kmat[g1, g2] += Ke[l1, l2]; Mmat[g1, g2] += Me[l1, l2]
                lam0 = eigh(Kmat, Mmat, eigvals_only=True, subset_by_index=[0, 0])[0]
                if lam0 < min_l2_odd:
                    min_l2_odd = lam0; worst_odd = (l, Q, w)
                assert lam0 > 0.0
    print(f"  7B: [l>=2 Z2-ODD] 45/45 pts strictly positive! min(lam_0) = {min_l2_odd:.6e} at (l,Q,w)={worst_odd}.")

    # 7C: l = 1 Z2-even free-boundary FEM (15 points, including negative b_phi(r0) regime Q/r0 > 1/sqrt(2))
    N1e = 140
    s_grid1e = np.linspace(0.0, 1.0, N1e + 1)
    r_grid_1e = r0 + 15.0 * (s_grid1e ** 3)
    min_l1_ev = float("inf"); worst_l1_ev = None; min_Be11 = float("inf")
    for Q in [0.0, 0.5, 0.9, 0.99, 0.999]:
        M = (r0 ** 2 + 2.0 * Q ** 2) / (3.0 * r0)
        for w in [0.0, 1.0, 10.0]:
            ndof = N1e  # node 0 (r0) FREE
            Kmat = np.zeros((ndof, ndof)); Mmat = np.zeros((ndof, ndof))
            for e in range(N1e):
                ra, rb = r_grid_1e[e], r_grid_1e[e + 1]; h = rb - ra
                for sg, wg0 in zip(gp, gw):
                    rv = 0.5 * (ra + rb) + 0.5 * h * sg; wg = 0.5 * h * wg0
                    Red, _ = eval_reduced_4x4(rv, M, Q, 2.0, w)
                    P_p = Red[3, 3]; C_p = Red[1, 3]; Q_p = Red[1, 1]
                    Ns = [(rb - rv) / h, (rv - ra) / h]; dNs = [-1.0 / h, 1.0 / h]
                    for a in range(2):
                        ga = e + a
                        if ga >= ndof:
                            continue
                        for b in range(2):
                            gb = e + b
                            if gb >= ndof:
                                continue
                            Kmat[ga, gb] += wg * (P_p * dNs[a] * dNs[b]
                                                  + C_p * (Ns[a] * dNs[b] + dNs[a] * Ns[b])
                                                  + Q_p * Ns[a] * Ns[b])
                            Mmat[ga, gb] += wg * Ns[a] * Ns[b]
            Be = eval_B_even(r0, Q, 2.0, w)
            min_Be11 = min(min_Be11, Be[1, 1])
            Kmat[0, 0] += Be[1, 1]
            lam0 = eigh(Kmat, Mmat, eigvals_only=True, subset_by_index=[0, 0])[0]
            if lam0 < min_l1_ev:
                min_l1_ev = lam0; worst_l1_ev = (Q, w)
            assert lam0 > 0.0
    print(f"  7C: [l=1 Z2-EVEN] 15/15 pts strictly positive (despite min B_even[1,1]={min_Be11:+.4f})!")
    print(f"                    min(lam_0) = {min_l1_ev:.6e} at (Q,w)={worst_l1_ev}.")

    # 7D: l >= 2 Z2-even free-boundary FEM (45 points, verifying strict positivity despite indefinite B_even)
    N2e = 140
    s_grid2e = np.linspace(0.0, 1.0, N2e + 1)
    r_grid_2e = r0 + 15.0 * (s_grid2e ** 2.5)
    min_l2_ev = float("inf"); worst_ev = None; min_Be_eig = float("inf")
    for l in [2, 3, 5]:
        L = float(l * (l + 1))
        for Q in [0.0, 0.5, 0.9, 0.99, 0.999]:
            M = (r0 ** 2 + 2.0 * Q ** 2) / (3.0 * r0)
            for w in [0.0, 1.0, 10.0]:
                ndof = 2 * N2e  # node 0 (r0) FREE
                Kmat = np.zeros((ndof, ndof)); Mmat = np.zeros((ndof, ndof))
                for e in range(N2e):
                    ra, rb = r_grid_2e[e], r_grid_2e[e + 1]; h = rb - ra
                    for sg, wg0 in zip(gp, gw):
                        rv = 0.5 * (ra + rb) + 0.5 * h * sg; wg = 0.5 * h * wg0
                        Red, cKK = eval_reduced_4x4(rv, M, Q, L, w)
                        assert cKK > 0.0
                        N0 = (rb - rv) / h; N1v = (rv - ra) / h; dN0 = -1.0 / h; dN1 = 1.0 / h
                        B = np.array([[N0, 0.0, N1v, 0.0], [0.0, N0, 0.0, N1v],
                                      [dN0, 0.0, dN1, 0.0], [0.0, dN0, 0.0, dN1]])
                        Ke = wg * (B.T @ Red @ B); Me = wg * (B[:2, :].T @ B[:2, :])
                        gmap = [(2 * e, 0), (2 * e + 1, 1)]
                        if e + 1 < N2e:
                            gmap += [(2 * (e + 1), 2), (2 * (e + 1) + 1, 3)]
                        for g1, l1 in gmap:
                            for g2, l2 in gmap:
                                Kmat[g1, g2] += Ke[l1, l2]; Mmat[g1, g2] += Me[l1, l2]
                Be = eval_B_even(r0, Q, L, w)
                min_Be_eig = min(min_Be_eig, np.linalg.eigvalsh(Be)[0])
                Kmat[0:2, 0:2] += Be
                lam0 = eigh(Kmat, Mmat, eigvals_only=True, subset_by_index=[0, 0])[0]
                if lam0 < min_l2_ev:
                    min_l2_ev = lam0; worst_ev = (l, Q, w)
                assert lam0 > 0.0
    print(f"  7D: [l>=2 Z2-EVEN] 45/45 pts strictly positive (despite min B_even eig={min_Be_eig:+.4f})!")
    print(f"                     min(lam_0) = {min_l2_ev:.6e} at (l,Q,w)={worst_ev}.")
    print("  [PASS] Block 7 passed.\n")


# =============================================================================
# BLOCK 8: THEOREM 5 (EXACT DARBOUX-COKERNEL RESOLUTION OF #9380 NEGATIVE MODES)
# =============================================================================

def run_block_8():
    print("=" * 78)
    print("[BLOCK 8] Theorem 5: Exact Darboux-Cokernel resolution of #9380 negative modes")
    print("=" * 78)

    # 8A: Exact Bernstein proof of T_{00} >= 1/7 > 0 on entire wormhole (l = 1)
    V5 = ("y", "yb", "s", "sb", "w")
    yp, ybp, sp, sbp, wp = [Poly.var(V5, x) for x in V5]
    f_wh = F(1, 3) * ybp * (sp * sp + 4 * sp * sbp + 3 * sbp * sbp) + yp * sbp * sbp
    z_wh = F(2, 3) * sp * (ybp * (sp + sbp) + 3 * yp * sbp)
    u2_wh = yp * sp * sp
    one_wh = (yp + ybp) * ((sp + sbp) ** 2)
    E_wh = z_wh + 2 * wp * one_wh
    D_wh = f_wh + E_wh
    CKK_wh = E_wh * E_wh * one_wh + 8 * f_wh * u2_wh * D_wh
    Lam_wh = F(3, 2) * z_wh + u2_wh
    T00_wh = Lam_wh * CKK_wh - 4 * u2_wh * f_wh * (E_wh * one_wh + 4 * f_wh * u2_wh)
    excess = 7 * T00_wh - Lam_wh * CKK_wh
    assert all(c > 0 for c in excess.terms.values())
    print(f"  8A: Sharp bound T00 >= 1/7 certified by {len(excess.terms)}/{len(excess.terms)} positive Bernstein coeffs (0 neg).")

    Q, r0, w = 0.5, 1.0, 0.0
    M = (r0 ** 2 + 2.0 * Q ** 2) / (3.0 * r0)

    def T_l1_exact(r):
        f = 1.0 - 2.0 * M / r + Q * Q / (r * r)
        u = Q / r; rfp = 2.0 * M / r - 2.0 * Q * Q / (r * r)
        E1 = rfp + 2.0 * r * r * w * w; D1 = f + E1
        CKK = E1 * E1 + 8.0 * f * u * u * D1
        Lam = 1.5 * rfp + u * u
        T00 = (Lam * CKK - 4.0 * u * u * f * (E1 + 4.0 * f * u * u)) / (Lam * CKK)
        T01 = -4.0 * r * u * u * f * f * E1 / (Lam * CKK)
        P_phi = f * E1 * E1 / CKK
        return T00, T01, P_phi, f

    for rv in [1.0, 1.5, 3.0]:
        f = 1.0 - 2.0 * M / rv + Q * Q / (rv * rv)
        fp = 2.0 * M / (rv * rv) - 2.0 * Q * Q / (rv ** 3)
        Lam = 3.0 * M / rv - 2.0 * Q * Q / (rv * rv)
        Lamp = -3.0 * M / (rv * rv) + 4.0 * Q * Q / (rv ** 3)
        E1 = rv * fp + 2.0 * rv * rv * w * w
        A_phi = np.zeros((2, 2)); A_Z = np.zeros((2, 2))
        for col, (u4v, u5v) in enumerate([(1.0, 0.0), (0.0, 1.0)]):
            H1t = -4.0 * Q * (u5v + u4v / rv) / E1
            Kp = H1t / (rv * rv)
            Hp = Kp + (w * w / f) * H1t - (2.0 * Q / (rv * rv * f)) * u5v
            H1tp = (-2.0 * Q * u4v / (rv * rv) - fp * H1t) / f
            Yp = Hp + (rv * fp / (2.0 * f)) * Kp
            phip = u5v / f - (2.0 * Q * f / E1) * Yp
            Ze = u4v + (Q * f / (rv * Lam)) * H1t
            dZe = (u5v - (Q * f / rv) * ((rv * Kp - fp * H1t - f * H1tp) / Lam
                                         - (-f * H1t) * Lamp / (Lam * Lam))
                   + (Q * f / (rv * rv)) * (-f * H1t) / Lam)
            A_phi[:, col] = [u4v, phip]
            A_Z[:, col] = [Ze, dZe]
        T_num = A_Z @ np.linalg.inv(A_phi)
        T00, T01, P_phi, _ = T_l1_exact(rv)
        assert abs(T_num[0, 0] - T00) < 1e-12 and abs(T_num[0, 1] - T01) < 1e-12
        assert abs(np.linalg.det(T_num) - P_phi) < 1e-12
    print("  8B: l = 1 exact Darboux matrix T(r) and det(T) === P_phi verified to < 1e-12.")

    # 8C: #9380 l = 1 Robin operator (Q=1/2, r0=1, w=0)
    N_l1 = 300; rs_max = 10.0
    rs_g = np.linspace(0.0, rs_max, N_l1 + 1); h1 = rs_g[1] - rs_g[0]
    r_g = np.zeros(N_l1 + 1); r_g[0] = r0
    for i in range(N_l1):
        def ff(rr):
            return 1.0 - 2.0 * M / rr + Q * Q / (rr * rr)
        k1 = ff(r_g[i]); k2 = ff(r_g[i] + 0.5 * h1 * k1)
        k3 = ff(r_g[i] + 0.5 * h1 * k2); k4 = ff(r_g[i] + h1 * k3)
        r_g[i + 1] = r_g[i] + (h1 / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

    def V_l1(r):
        f = 1.0 - 2.0 * M / r + Q * Q / (r * r)
        return (2.0 * f * (9.0 * M * M * r ** 4 - 18.0 * M * M * Q * Q * r ** 2
                           + 16.0 * M * Q ** 4 * r - 4.0 * Q ** 6)
                / (r ** 4 * (3.0 * M * r - 2.0 * Q * Q) ** 2))

    kappa1 = 25.0 / 8.0
    ndof1 = N_l1
    H1 = np.zeros((ndof1, ndof1)); M1m = np.zeros((ndof1, ndof1))
    gp2 = [-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0)]
    for e in range(N_l1):
        ra, rb = rs_g[e], rs_g[e + 1]
        for sg in gp2:
            xv = 0.5 * (ra + rb) + 0.5 * h1 * sg; wg = 0.5 * h1
            rv = 0.5 * (r_g[e] + r_g[e + 1]) + 0.5 * (r_g[e + 1] - r_g[e]) * sg
            Vv = V_l1(rv)
            Ns = [(rb - xv) / h1, (xv - ra) / h1]; dNs = [-1.0 / h1, 1.0 / h1]
            for a in range(2):
                ga = e + a
                if ga >= ndof1:
                    continue
                for b in range(2):
                    gb = e + b
                    if gb >= ndof1:
                        continue
                    H1[ga, gb] += wg * (dNs[a] * dNs[b] + Vv * Ns[a] * Ns[b])
                    M1m[ga, gb] += wg * Ns[a] * Ns[b]
    H1[0, 0] -= kappa1
    vals1_unc, vecs1_unc = eigh(H1, M1m)

    log_mu1 = np.zeros(N_l1 + 1); W1f = np.zeros(N_l1 + 1)
    for i in range(N_l1):
        def integrand_mu(rr):
            t0, t1, _, fv = T_l1_exact(rr)
            return fv * t0 / (-t1)
        rm = 0.5 * (r_g[i] + r_g[i + 1])
        log_mu1[i + 1] = log_mu1[i] + (h1 / 6.0) * (integrand_mu(r_g[i]) + 4.0 * integrand_mu(rm) + integrand_mu(r_g[i + 1]))
    for i, rr in enumerate(r_g):
        _, t1, _, fv = T_l1_exact(rr)
        W1f[i] = fv / ((-t1) * np.exp(log_mu1[i]))
    assert np.all(W1f > 0.0)

    c1_vec = np.zeros(ndof1)
    for e in range(N_l1):
        ra, rb = rs_g[e], rs_g[e + 1]
        for sg in gp2:
            xv = 0.5 * (ra + rb) + 0.5 * h1 * sg; wg = 0.5 * h1
            wv = 0.5 * (W1f[e] + W1f[e + 1]) + 0.5 * (W1f[e + 1] - W1f[e]) * sg
            Ns = [(rb - xv) / h1, (xv - ra) / h1]
            for a in range(2):
                if e + a < ndof1:
                    c1_vec[e + a] += wg * wv * Ns[a]

    # Direct sign sanity check: for phi(r) = exp(-(r - r0)) with phi(r0) = +1, int W(r)*Z_e(r) dr === +phi(r0) = +1!
    def _log_mu_ex(rv):
        val, _ = quad(lambda rr: (lambda t0, t1, _, __: t0 / (-t1))(*T_l1_exact(rr)), r0, rv)
        return val
    def _int_sanity(rv):
        t0, t1, _, _ = T_l1_exact(rv)
        ph = np.exp(-(rv - r0)); Ze_s = (t0 - t1) * ph
        return Ze_s / ((-t1) * np.exp(_log_mu_ex(rv)))
    phi0_sanity, _ = quad(_int_sanity, r0, 15.0)
    assert abs(phi0_sanity - 1.0) < 1e-10

    Z_trial = np.exp(-kappa1 * rs_g[:-1])
    phi0_trial = +(c1_vec @ Z_trial)
    v0_l1 = vecs1_unc[:, 0] / vecs1_unc[0, 0]
    phi0_gs = +(c1_vec @ v0_l1)
    assert phi0_trial > 0.5 and phi0_gs > 0.5

    w_func1 = np.linalg.solve(M1m, c1_vec)
    v0_1raw = vecs1_unc[:, 0]
    cos_ov1 = abs(w_func1 @ M1m @ v0_1raw) / np.sqrt((w_func1 @ M1m @ w_func1) * (v0_1raw @ M1m @ v0_1raw))
    assert cos_ov1 > 0.995
    ch1 = c1_vec / np.linalg.norm(c1_vec)
    uh1 = ch1.copy(); uh1[0] += 1.0 if ch1[0] >= 0 else -1.0; uh1 /= np.linalg.norm(uh1)
    H1p = H1 - 2.0 * np.outer(uh1, uh1 @ H1); H1p = H1p - 2.0 * np.outer(H1p @ uh1, uh1)
    M1p = M1m - 2.0 * np.outer(uh1, uh1 @ M1m); M1p = M1p - 2.0 * np.outer(M1p @ uh1, uh1)
    vals1_phys = eigh(H1p[1:, 1:], M1p[1:, 1:], eigvals_only=True)
    assert vals1_unc[0] < -8.0 and vals1_phys[0] > 0.2 and abs(vals1_phys[0] - vals1_unc[1]) < 1e-4
    print(f"  8C: l = 1 RN (Q=1/2, r0=1, w=0, rs_max={rs_max}):")
    print(f"      Sign check on phi=exp(-(r-r0)) [phi(r0)=+1]: int W*Z_e dr = {phi0_sanity:+.10f}")
    print(f"      #9380 trial exp(-3.125*r*): phi(r0) = {phi0_trial:+.6f} != 0 (unphysical!)")
    print(f"      #9380 Robin ground state (E0={vals1_unc[0]:+.6f}): phi(r0) = {phi0_gs:+.6f} != 0 (unphysical!)")
    print(f"      Cokernel vs negative Robin eigenstate overlap: cos(theta) = {cos_ov1:.6f}")
    print(f"      Unconstrained Robin eigs[:3] = {np.round(vals1_unc[:3], 6)}")
    print(f"      Physical hyperplane (int W*Z_e dr = 0) eigs[:3] = {np.round(vals1_phys[:3], 6)} > 0!")

    # 8D: Schwarzschild Q = 0, l >= 2 Darboux map
    for L_s, w_s in [(6.0, 0.0), (6.0, 1.0), (12.0, 0.0)]:
        Ms = 1.0
        for rv in [3.0, 4.5, 9.0]:
            f = 1.0 - 2.0 * Ms / rv; fp = 2.0 * Ms / (rv * rv); fpp = -4.0 * Ms / (rv ** 3)
            n = L_s / 2.0 - 1.0; Lam = n + 3.0 * Ms / rv; Lamp = -3.0 * Ms / (rv * rv)
            A_Y = np.zeros((2, 2)); A_Z = np.zeros((2, 2))
            for col, (Kv, H1t) in enumerate([(1.0, 0.0), (0.0, 1.0)]):
                H = ((n / (rv * rv) + w_s * w_s / f + fp / (2.0 * rv) - fp * fp / (4.0 * f)) * Kv
                     - (fp * L_s / (4.0 * rv * rv) + w_s * w_s / rv) * H1t) / (Lam / (rv * rv))
                Kp = H / rv - (1.0 / rv - fp / (2.0 * f)) * Kv + (L_s / (2.0 * rv * rv)) * H1t
                Hp = Kp - (fp / f) * H + (w_s * w_s / f) * H1t
                H1tp = (H + Kv - fp * H1t) / f
                g = rv * fp / (2.0 * f); gp = (fp + rv * fpp) / (2.0 * f) - rv * fp * fp / (2.0 * f * f)
                Zg = (rv * Kv - f * H1t) / Lam
                dZg = f * ((Kv + rv * Kp - fp * H1t - f * H1tp) / Lam - (rv * Kv - f * H1t) * Lamp / (Lam * Lam))
                A_Y[:, col] = [H + g * Kv, Hp + gp * Kv + g * Kp]
                A_Z[:, col] = [Zg, dZg]
            Ts = A_Z @ np.linalg.inv(A_Y)
            D_l = L_s + 4.0 * rv * rv * w_s * w_s
            CKK_s = D_l * D_l + 2.0 * f * (L_s - 4.0) * D_l + f * f * L_s * L_s
            P_Y = 2.0 * rv * rv * (f ** 3) * L_s * (L_s - 2.0) / CKK_s
            assert Ts[0, 0] > 0.0 and Ts[0, 1] < 0.0
            assert abs((L_s * (L_s - 2.0) / 8.0) * np.linalg.det(Ts) / P_Y - 1.0) < 1e-11
    print("  8D: Q = 0 Schwarzschild (l >= 2, xi != 0) Darboux map: T00 > 0, T01 < 0, (L(L-2)/8)*det(T)/P_Y = 1.")

    # 8E: Coupled 2-channel RN l = 2 Darboux map & projected 2-channel Robin spectrum
    L2 = 6.0; x2 = r0 / Q; alpha2 = 2.0 / (x2 * np.sqrt(L2 - 2.0))
    c0_2 = (3 * L2 ** 3 * x2 ** 6 - 3 * L2 ** 2 * x2 ** 6 + 6 * L2 ** 2 * x2 ** 4
            - 2 * L2 * x2 ** 6 + 10 * L2 * x2 ** 4 - 8 * L2 * x2 ** 2
            + 4 * x2 ** 6 - 20 * x2 ** 4 + 32 * x2 ** 2 - 16) / (3 * L2 * x2 ** 6 * (L2 - 2) * r0)

    def get_rn_l2_map(rr):
        f = 1.0 - 2.0 * M / rr + Q * Q / (rr * rr)
        fp = 2.0 * M / (rr * rr) - 2.0 * Q * Q / (rr ** 3)
        fpp = -4.0 * M / (rr ** 3) + 6.0 * Q * Q / (rr ** 4)
        n = L2 / 2.0 - 1.0; Lam = n + 3.0 * M / rr - 2.0 * Q * Q / (rr * rr)
        Lamp = -3.0 * M / (rr * rr) + 4.0 * Q * Q / (rr ** 3)
        g = rr * fp / (2.0 * f); gp = (fp + rr * fpp) / (2.0 * f) - rr * fp * fp / (2.0 * f * f)
        A_Y = np.zeros((4, 4)); A_P = np.zeros((4, 4))
        for col in range(4):
            st = np.zeros(4); st[col] = 1.0
            K, H1t, u4, u5 = st
            H = ((n / rr ** 2 + fp / (2 * rr) - fp ** 2 / (4 * f) + 2 * Q ** 2 / rr ** 4) * K
                 - (fp * L2 / (4 * rr ** 2)) * H1t - (4 * Q / (L2 * rr ** 3)) * u5 - (2 * Q / rr ** 4) * u4) / (Lam / rr ** 2)
            Kp = H / rr - (1 / rr - fp / (2 * f)) * K + (L2 / (2 * rr ** 2)) * H1t
            Hp = Kp - (fp / f) * H - (4 * Q / (L2 * rr ** 2 * f)) * u5
            H1tp = ((H + K) - (4 * Q / (L2 * rr ** 2)) * u4 - fp * H1t) / f
            Zg = (rr * K - f * H1t) / Lam
            dZg = f * ((K + rr * Kp - fp * H1t - f * H1tp) / Lam - (rr * K - f * H1t) * Lamp / (Lam * Lam))
            P1 = (L2 * np.sqrt(L2 - 2.0) / 4.0) * Zg
            dP1 = (L2 * np.sqrt(L2 - 2.0) / 4.0) * dZg
            P2 = u4 - (L2 * Q / (2.0 * rr)) * Zg
            dP2 = u5 - (L2 * Q / (2.0 * rr)) * dZg + (L2 * Q * f / (2.0 * rr * rr)) * Zg
            A_Y[:, col] = [H + g * K, u4, Hp + gp * K + g * Kp, u5 / f]
            A_P[:, col] = [P1, P2, dP1, dP2]
        return A_P @ np.linalg.inv(A_Y)

    for rv in [1.0, 1.5, 3.0, 10.0]:
        T4 = get_rn_l2_map(rv)
        Red, _ = eval_reduced_4x4(rv, M, Q, L2, 0.0)
        detP = np.linalg.det(Red[2:4, 2:4])
        assert abs(((2.0 / L2) ** 2) * np.linalg.det(T4) / detP - 1.0) < 1e-10
        assert T4[0, 0] > 0.0 and T4[0, 2] < 0.0
        beta_r = 2.0 * Q / (rv * np.sqrt(L2 - 2.0))
        row_u4 = T4[1, :] + beta_r * T4[0, :]
        assert np.linalg.norm(row_u4 - np.array([0.0, 1.0, 0.0, 0.0])) < 1e-12

    def V_l2_mat(r):
        f = 1.0 - 2.0 * M / r + Q * Q / (r * r); fp = 2.0 * M / (r * r) - 2.0 * Q * Q / (r ** 3)
        n = L2 / 2.0 - 1.0; sq = np.sqrt(9.0 * M * M + 4.0 * Q * Q * (L2 - 2.0))
        al1 = (3.0 * M + sq) / r; al2 = (3.0 * M - sq) / r
        V1 = (f / (r * r)) * ((4 * n * (n + 1) + al1 * r * fp) / (2 * n + al1) - 4 * n * al1 * f / (2 * n + al1) ** 2)
        V2 = (f / (r * r)) * ((4 * n * (n + 1) + al2 * r * fp) / (2 * n + al2) - 4 * n * al2 * f / (2 * n + al2) ** 2)
        c2 = 3.0 * M / sq
        ct = np.sqrt(0.5 * (1.0 + c2)); st = np.sqrt(0.5 * (1.0 - c2))
        R = np.array([[ct, -st], [st, ct]])
        return R @ np.diag([V1, V2]) @ R.T

    N_f = 200; rs_f = np.linspace(0.0, 8.0, N_f + 1); h2 = rs_f[1] - rs_f[0]
    r_f = np.zeros(N_f + 1); r_f[0] = r0
    for i in range(N_f):
        def ff(rr):
            return 1.0 - 2.0 * M / rr + Q * Q / (rr * rr)
        k1 = ff(r_f[i]); k2 = ff(r_f[i] + 0.5 * h2 * k1)
        k3 = ff(r_f[i] + 0.5 * h2 * k2); k4 = ff(r_f[i] + h2 * k3)
        r_f[i + 1] = r_f[i] + (h2 / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

    ndof2 = 1 + 2 * (N_f - 1)
    H2 = np.zeros((ndof2, ndof2)); M2m = np.zeros((ndof2, ndof2))
    for e in range(N_f):
        ra, rb = rs_f[e], rs_f[e + 1]
        for sg in gp2:
            xv = 0.5 * (ra + rb) + 0.5 * h2 * sg; wg = 0.5 * h2
            rv = 0.5 * (r_f[e] + r_f[e + 1]) + 0.5 * (r_f[e + 1] - r_f[e]) * sg
            Vm = V_l2_mat(rv)
            N0 = (rb - xv) / h2; N1v = (xv - ra) / h2; dN0 = -1.0 / h2; dN1 = 1.0 / h2
            Nmat = np.array([[N0, 0.0, N1v, 0.0], [0.0, N0, 0.0, N1v]])
            dNmat = np.array([[dN0, 0.0, dN1, 0.0], [0.0, dN0, 0.0, dN1]])
            Ke = wg * (dNmat.T @ dNmat + Nmat.T @ Vm @ Nmat)
            Me = wg * (Nmat.T @ Nmat)
            entries = [(0, 0, 1.0), (0, 1, -alpha2)] if e == 0 else [(1 + 2 * (e - 1), 0, 1.0), (1 + 2 * (e - 1) + 1, 1, 1.0)]
            if e + 1 < N_f:
                entries += [(1 + 2 * e, 2, 1.0), (1 + 2 * e + 1, 3, 1.0)]
            for g1, l1, c1 in entries:
                for g2, l2, c2 in entries:
                    H2[g1, g2] += c1 * c2 * Ke[l1, l2]
                    M2m[g1, g2] += c1 * c2 * Me[l1, l2]
    H2[0, 0] -= c0_2
    vals2_unc, vecs2_unc = eigh(H2, M2m)

    a_f = np.zeros(N_f + 1); b_f = np.zeros(N_f + 1); c_f = np.zeros(N_f + 1); d_f = np.zeros(N_f + 1)
    for i, rr in enumerate(r_f):
        T4 = get_rn_l2_map(rr)
        a_f[i], c_f[i], b_f[i], d_f[i] = T4[0, 0], T4[0, 1], T4[0, 2], T4[0, 3]
    log_mu2 = np.zeros(N_f + 1)
    for i in range(N_f):
        def g_rs(rr):
            T4 = get_rn_l2_map(rr)
            return (1.0 - 2.0 * M / rr + Q * Q / (rr * rr)) * T4[0, 0] / (-T4[0, 2])
        rm = 0.5 * (r_f[i] + r_f[i + 1])
        log_mu2[i + 1] = log_mu2[i] + (h2 / 6.0) * (g_rs(r_f[i]) + 4.0 * g_rs(rm) + g_rs(r_f[i + 1]))
    mu_inv2 = np.exp(-log_mu2)
    dbm = d_f * mu_inv2 / (-b_f)
    ddbm_drs = np.gradient(dbm, h2, edge_order=2)
    f_arr = 1.0 - 2.0 * M / r_f + Q * Q / (r_f * r_f)
    g_u_f = -f_arr * c_f * mu_inv2 / (-b_f) + ddbm_drs
    beta_f = 2.0 * Q / (r_f * np.sqrt(L2 - 2.0))
    W1f2 = f_arr * mu_inv2 / (-b_f) + g_u_f * beta_f
    W2f2 = g_u_f

    c2_vec = np.zeros(ndof2)
    for e in range(N_f):
        ra, rb = rs_f[e], rs_f[e + 1]
        for sg in gp2:
            xv = 0.5 * (ra + rb) + 0.5 * h2 * sg; wg = 0.5 * h2
            w1v = 0.5 * (W1f2[e] + W1f2[e + 1]) + 0.5 * (W1f2[e + 1] - W1f2[e]) * sg
            w2v = 0.5 * (W2f2[e] + W2f2[e + 1]) + 0.5 * (W2f2[e + 1] - W2f2[e]) * sg
            N0 = (rb - xv) / h2; N1v = (xv - ra) / h2
            if e == 0:
                c2_vec[0] += wg * (w1v - alpha2 * w2v) * N0
            else:
                c2_vec[1 + 2 * (e - 1)] += wg * w1v * N0
                c2_vec[1 + 2 * (e - 1) + 1] += wg * w2v * N0
            if e + 1 < N_f:
                c2_vec[1 + 2 * e] += wg * w1v * N1v
                c2_vec[1 + 2 * e + 1] += wg * w2v * N1v

    kappa2 = c0_2 / (1.0 + alpha2 ** 2)
    psi_trial = np.zeros(ndof2); psi_trial[0] = 1.0
    for i in range(1, N_f):
        ev = np.exp(-kappa2 * rs_f[i])
        psi_trial[1 + 2 * (i - 1)] = ev
        psi_trial[1 + 2 * (i - 1) + 1] = -alpha2 * ev
    Y0_trial = +(c2_vec @ psi_trial)
    assert Y0_trial > 0.8

    w_func2 = np.linalg.solve(M2m, c2_vec)
    v0_2 = vecs2_unc[:, 0]
    cos_ov = abs(w_func2 @ M2m @ v0_2) / np.sqrt((w_func2 @ M2m @ w_func2) * (v0_2 @ M2m @ v0_2))
    assert cos_ov > 0.995

    ch2 = c2_vec / np.linalg.norm(c2_vec)
    uh2 = ch2.copy(); uh2[0] += 1.0 if ch2[0] >= 0 else -1.0; uh2 /= np.linalg.norm(uh2)
    H2p = H2 - 2.0 * np.outer(uh2, uh2 @ H2); H2p = H2p - 2.0 * np.outer(H2p @ uh2, uh2)
    M2p = M2m - 2.0 * np.outer(uh2, uh2 @ M2m); M2p = M2p - 2.0 * np.outer(M2p @ uh2, uh2)
    vals2_phys = eigh(H2p[1:, 1:], M2p[1:, 1:], eigvals_only=True)
    assert vals2_unc[0] < -40.0 and vals2_phys[0] > 0.4
    print(f"  8E: Coupled 2-channel l = 2 RN (Q=1/2, r0=1, w=0):")
    print(f"      (2/L)^2*det(T4)/det(P) = 1 & algebraic u4 = Psi2 + (2Q/(r*sqrt(L-2)))*Psi1 verified.")
    print(f"      #9380 trial (1,-alpha)^T exp(-6.6083*r*): Y(r0) = {Y0_trial:+.6f} != 0 (unphysical!)")
    print(f"      Cokernel vs negative Robin eigenstate overlap: cos(theta) = {cos_ov:.6f} (99.90%!)")
    print(f"      Unconstrained Robin eigs[:4] = {np.round(vals2_unc[:4], 6)}")
    print(f"      Physical hyperplane (int W^T Psi dr = 0) eigs[:4] = {np.round(vals2_phys[:4], 6)} > 0!")
    print("  [PASS] Block 8 passed.\n")


if __name__ == "__main__":
    t0 = time.time()
    run_block_1()
    run_block_2()
    run_block_3()
    run_block_4()
    run_block_5()
    run_block_6()
    run_block_7()
    run_block_8()
    dt = time.time() - t0
    print("=" * 78)
    print(f"ALL 8 VERIFICATION BLOCKS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)
