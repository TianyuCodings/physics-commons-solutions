#!/usr/bin/env python3
"""
Verification suite for Physics Commons problem PC-003463 (PC-3463):
Exact charged rotating Myers-Perry black hole in five-dimensional pure Einstein-Maxwell theory.

Uses ONLY Python 3 standard library, numpy, and scipy (no network, no sympy/mpmath).
Runs cleanly from any working directory with `python3 -W error verify.py`.

Suites:
  Suite 1: Direct 5D covariant EMCS tensor check of the 4-DOF autonomous rational
           Hamiltonian H_lambda, horizon equilibrium regularity, and NVE block decoupling.
  Suite 2: Exact differential Galois classification for all lambda in C, horizon-to-horizon
           Morales-Ramis monodromy tr(T_+ T_-), extremal limit -2 cos(pi sqrt(17 - 8 lam)),
           and exact Green's identity small-charge limit W(u, lam) -> -2(1 - lam^2).
  Suite 3: Exact rational slow-rotation expansion through O(J^3) for arbitrary lambda,
           closed-form obstructions C_h(lam) and Ob(s, q; lam), Lemma B for all lambda,
           and O(J^4) metric-squashing non-Liouvillianity determinant D(x) != 0.
  Suite 4: Exact rational verification of the complete non-extremal equal-spin small-charge
           black hole through O(q^4) metric & O(q^3) Maxwell field in all reduced ODEs,
           exact Smarr formula & First Law through O(q^4), exact ln(1-rho) cancellation in
           fixed-(M, J) thermodynamics, direct 5D covariant Einstein-Maxwell tensor scaling
           (E_{mu nu} = O(q^6), div F = O(q^5)), and U(2) extremal NHG scaling dimension bridge.
  Suite 5: Exact rational O(q^5) Green's integral derivation of the non-extremal O(q^4)
           gyromagnetic ratio g_4(rho_0) and extremal g_{4,ext}, with quintuple independent
           cross-validation:
             (i)   15-digit Chebyshev perturbative ODE solver across rho_0 in [0.1, 0.95],
             (ii)  full nonlinear Chebyshev spectral ODE solver (plus 5D covariant tensor check),
             (iii) slow-rotation RNT O(J^3) Heun solver matching rho_0 -> 0+ limit,
             (iv)  direct extremal rho_0 = 1 calculation + sinh-clustered near-extremal solver,
             (v)   branch singularity -(32/3)(1-rho_0)^3 ln(1-rho_0) & dilogarithm check.
"""

from fractions import Fraction
from itertools import permutations
import math
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root
from scipy.special import spence


# ==============================================================================
# Exact rational polynomial, rational function, and LogRat algebra over Q
# ==============================================================================
class Poly:
    """Exact polynomial in x with integer exponents and Fraction coefficients."""
    def __init__(self, c=None):
        self.c = {}
        if c:
            for k, v in c.items():
                v = Fraction(v)
                if v != 0:
                    self.c[k] = v

    def __add__(self, o):
        if not isinstance(o, Poly):
            o = Poly({0: o})
        d = dict(self.c)
        for k, v in o.c.items():
            d[k] = d.get(k, Fraction(0)) + v
        return Poly(d)

    def __radd__(self, o): return self + o
    def __neg__(self): return Poly({k: -v for k, v in self.c.items()})
    def __sub__(self, o): return self + (-o)
    def __rsub__(self, o): return (-self) + o

    def __mul__(self, o):
        if isinstance(o, (RatFunc, LogRat, LogExpr)):
            return NotImplemented
        if not isinstance(o, Poly):
            o = Poly({0: o})
        d = {}
        for k1, v1 in self.c.items():
            for k2, v2 in o.c.items():
                d[k1 + k2] = d.get(k1 + k2, Fraction(0)) + v1 * v2
        return Poly(d)

    def __rmul__(self, o): return self * o
    def diff(self): return Poly({k - 1: k * v for k, v in self.c.items() if k != 0})

    def eval(self, x):
        x = Fraction(x)
        return sum((v * (x ** k) for k, v in self.c.items()), Fraction(0))

    def eval_float(self, x):
        return sum(float(v) * (x ** k) for k, v in self.c.items())

    def coeff(self, k): return self.c.get(k, Fraction(0))
    def is_zero(self): return len(self.c) == 0


def poly_deg(p):
    return max(p.c.keys()) if p.c else -1


def poly_divmod(a, b):
    assert not b.is_zero()
    rem = Poly(dict(a.c))
    q = {}
    db = poly_deg(b)
    lb = b.c[db]
    while not rem.is_zero() and poly_deg(rem) >= db:
        dr = poly_deg(rem)
        fac = rem.c[dr] / lb
        shift = dr - db
        q[shift] = q.get(shift, Fraction(0)) + fac
        rem = rem - Poly({shift: fac}) * b
    return Poly(q), rem


def poly_gcd(a, b):
    while not b.is_zero():
        _, r = poly_divmod(a, b)
        a, b = b, r
    if a.is_zero():
        return Poly({0: 1})
    la = a.c[poly_deg(a)]
    return Poly({k: v / la for k, v in a.c.items()})


class RatFunc:
    """Reduced rational function P(x)/Q(x) over Q."""
    def __init__(self, num, den=None):
        if not isinstance(num, Poly):
            num = Poly({0: num})
        if den is None:
            den = Poly({0: 1})
        elif not isinstance(den, Poly):
            den = Poly({0: den})
        min_exp = min(list(num.c.keys()) + list(den.c.keys()) + [0])
        if min_exp < 0:
            num = Poly({k - min_exp: v for k, v in num.c.items()})
            den = Poly({k - min_exp: v for k, v in den.c.items()})
        if num.is_zero():
            self.num = Poly()
            self.den = Poly({0: 1})
        else:
            g = poly_gcd(num, den)
            num, r1 = poly_divmod(num, g)
            den, r2 = poly_divmod(den, g)
            assert r1.is_zero() and r2.is_zero()
            lead = den.c[poly_deg(den)]
            self.num = Poly({k: v / lead for k, v in num.c.items()})
            self.den = Poly({k: v / lead for k, v in den.c.items()})

    def __add__(self, o):
        if isinstance(o, LogRat): return NotImplemented
        if not isinstance(o, RatFunc): o = RatFunc(o)
        return RatFunc(self.num * o.den + o.num * self.den, self.den * o.den)
    def __radd__(self, o): return self + o
    def __neg__(self): return RatFunc(-self.num, self.den)
    def __sub__(self, o):
        if isinstance(o, LogRat): return NotImplemented
        return self + (-o)
    def __rsub__(self, o): return (-self) + o
    def __mul__(self, o):
        if isinstance(o, LogRat): return NotImplemented
        if not isinstance(o, RatFunc): o = RatFunc(o)
        return RatFunc(self.num * o.num, self.den * o.den)
    def __rmul__(self, o): return self * o
    def __truediv__(self, o):
        if not isinstance(o, RatFunc): o = RatFunc(o)
        return RatFunc(self.num * o.den, self.den * o.num)
    def __rtruediv__(self, o): return RatFunc(o) / self
    def diff(self):
        return RatFunc(self.num.diff() * self.den - self.num * self.den.diff(), self.den * self.den)
    def eval(self, x): return self.num.eval(x) / self.den.eval(x)
    def eval_float(self, x): return self.num.eval_float(x) / self.den.eval_float(x)
    def is_zero(self): return self.num.is_zero()


class LogExpr:
    """Laurent polynomial expression A(x) + B(x) * ln(1 - xm/x) for slow rotation."""
    def __init__(self, rat, log_c=None):
        self.rat = rat if isinstance(rat, Poly) else Poly({0: rat})
        self.log_c = log_c if isinstance(log_c, Poly) else (Poly() if log_c is None else Poly({0: log_c}))

    def __add__(self, o):
        if not isinstance(o, LogExpr): o = LogExpr(o)
        return LogExpr(self.rat + o.rat, self.log_c + o.log_c)
    def __radd__(self, o): return self + o
    def __neg__(self): return LogExpr(-self.rat, -self.log_c)
    def __sub__(self, o): return self + (-o)
    def __mul__(self, s): return LogExpr(self.rat * s, self.log_c * s)
    def __rmul__(self, s): return self * s


class LogRat:
    """a0(x) + a1(x)*ln(1 - rho/x) + a2(x)*ln(1 - rho), with a0,a1,a2 in Q(x)."""
    def __init__(self, a0=None, a1=None, a2=None):
        self.a0 = a0 if isinstance(a0, RatFunc) else RatFunc(0 if a0 is None else a0)
        self.a1 = a1 if isinstance(a1, RatFunc) else RatFunc(0 if a1 is None else a1)
        self.a2 = a2 if isinstance(a2, RatFunc) else RatFunc(0 if a2 is None else a2)

    def __add__(self, o):
        if not isinstance(o, LogRat): o = LogRat(o)
        return LogRat(self.a0 + o.a0, self.a1 + o.a1, self.a2 + o.a2)
    def __radd__(self, o): return self + o
    def __neg__(self): return LogRat(-self.a0, -self.a1, -self.a2)
    def __sub__(self, o): return self + (-o)
    def __rsub__(self, o): return (-self) + o
    def __mul__(self, r):
        if not isinstance(r, RatFunc): r = RatFunc(r)
        return LogRat(self.a0 * r, self.a1 * r, self.a2 * r)
    def __rmul__(self, r): return self * r
    def __truediv__(self, r):
        if not isinstance(r, RatFunc): r = RatFunc(r)
        return LogRat(self.a0 / r, self.a1 / r, self.a2 / r)
    def diff(self, rho):
        ellp = RatFunc(Poly({0: rho}), Poly({2: 1, 1: -rho}))
        return LogRat(self.a0.diff() + self.a1 * ellp, self.a1.diff(), self.a2.diff())
    def is_zero(self): return self.a0.is_zero() and self.a1.is_zero() and self.a2.is_zero()
    def eval_at_1(self): return (self.a0.eval(1), self.a1.eval(1) + self.a2.eval(1))
    def eval_float(self, x, rho_f):
        ell = math.log(1.0 - rho_f / x)
        ellp = math.log(1.0 - rho_f)
        return self.a0.eval_float(x) + self.a1.eval_float(x) * ell + self.a2.eval_float(x) * ellp


class Jet2:
    """Exact 2-jet a + b*eps + c*eps^2/2 over Fraction."""
    def __init__(self, a, b=0, c=0):
        self.a, self.b, self.c = Fraction(a), Fraction(b), Fraction(c)
    def __add__(self, o):
        if not isinstance(o, Jet2): o = Jet2(o)
        return Jet2(self.a + o.a, self.b + o.b, self.c + o.c)
    def __radd__(self, o): return self + o
    def __neg__(self): return Jet2(-self.a, -self.b, -self.c)
    def __sub__(self, o): return self + (-o if isinstance(o, Jet2) else Jet2(-o))
    def __rsub__(self, o): return Jet2(o) - self
    def __mul__(self, o):
        if not isinstance(o, Jet2): o = Jet2(o)
        return Jet2(self.a * o.a, self.a * o.b + self.b * o.a, self.a * o.c + 2 * self.b * o.b + self.c * o.a)
    def __rmul__(self, o): return self * o
    def __truediv__(self, o):
        if not isinstance(o, Jet2): o = Jet2(o)
        val = self.a / o.a
        d1 = (self.b - val * o.b) / o.a
        d2 = (self.c - 2 * d1 * o.b - val * o.c) / o.a
        return Jet2(val, d1, d2)
    def __rtruediv__(self, o): return Jet2(o) / self


def solve_linear_fraction(M, rhs):
    """Exact Gaussian elimination over Fraction for overdetermined consistent linear system."""
    m = len(M)
    n = len(M[0])
    A = [list(M[r]) + [rhs[r]] for r in range(m)]
    piv_row = 0
    for col in range(n):
        piv = next((r for r in range(piv_row, m) if A[r][col] != 0), None)
        if piv is None:
            raise ValueError(f"Singular column {col}")
        A[piv_row], A[piv] = A[piv], A[piv_row]
        inv = Fraction(1) / A[piv_row][col]
        A[piv_row] = [v * inv for v in A[piv_row]]
        for r in range(m):
            if r != piv_row and A[r][col] != 0:
                fac = A[r][col]
                A[r] = [A[r][c] - fac * A[piv_row][c] for c in range(n + 1)]
        piv_row += 1
    for r in range(n, m):
        if A[r][n] != 0:
            raise ValueError(f"Inconsistent linear system at row {r}")
    return [A[r][n] for r in range(n)]


# ==============================================================================
# Direct 5D covariant Einstein-Maxwell-Chern-Simons tensor evaluator
# ==============================================================================
_LEVI_CIVITA_5 = []
for _p in permutations(range(5)):
    _inv = sum(1 for i in range(5) for j in range(i + 1, 5) if _p[i] > _p[j])
    _LEVI_CIVITA_5.append((_p, 1.0 if _inv % 2 == 0 else -1.0))


def compute_5d_emcs_tensors(x_eval, th_eval, fields_fn, lam=0.0, hx=2e-3, hth=2e-3):
    """
    Directly computes the 5D Ricci tensor, Einstein-Maxwell residual
      E_{mu nu} = R_{mu nu} - 2 (F_{mu rho} F_nu^rho - (1/6) F^2 g_{mu nu}),
    and Maxwell-Chern-Simons residual
      M^nu = nabla_mu F^{mu nu} + (lam / (2 sqrt(3) sqrt(-g))) eps^{nu a b c d} F_{ab} F_{cd}
    using 6th-order central finite differences in (x, theta).
    """
    w6 = np.array([-1/60, 3/20, -3/4, 0.0, 3/4, -3/20, 1/60])
    offs = np.array([-3, -2, -1, 0, 1, 2, 3])
    s3 = math.sqrt(3.0)

    def metric_and_A(xx, th):
        F, G, A, B, om, phi, b = fields_fn(xx)
        s = math.sin(th)
        c = math.cos(th)
        g = np.zeros((5, 5))
        g[0, 0] = -F + B * om * om
        g[0, 3] = g[3, 0] = -B * om * c
        g[0, 4] = g[4, 0] = -B * om
        g[1, 1] = G
        g[2, 2] = A
        g[3, 3] = A * s * s + B * c * c
        g[3, 4] = g[4, 3] = B * c
        g[4, 4] = B
        Av = np.array([phi, 0.0, 0.0, s3 * b * c, s3 * b])
        return g, Av

    def diff_x(fn, xx, th):
        return sum(w * fn(xx + k * hx, th) for w, k in zip(w6, offs) if w != 0.0) / hx

    def diff_th(fn, xx, th):
        return sum(w * fn(xx, th + k * hth) for w, k in zip(w6, offs) if w != 0.0) / hth

    def get_g(xx, th): return metric_and_A(xx, th)[0]
    def get_A(xx, th): return metric_and_A(xx, th)[1]

    def christoffel(xx, th):
        g = get_g(xx, th)
        ginv = np.linalg.inv(g)
        dg = np.zeros((5, 5, 5))
        dg[1] = diff_x(get_g, xx, th)
        dg[2] = diff_th(get_g, xx, th)
        return (
            0.5 * np.einsum('rl,mln->rmn', ginv, dg)
            + 0.5 * np.einsum('rl,nlm->rmn', ginv, dg)
            - 0.5 * np.einsum('rl,lmn->rmn', ginv, dg)
        )

    def get_F(xx, th):
        dA = np.zeros((5, 5))
        dA[1] = diff_x(get_A, xx, th)
        dA[2] = diff_th(get_A, xx, th)
        return dA - dA.T

    g = get_g(x_eval, th_eval)
    ginv = np.linalg.inv(g)
    sqrt_neg_g = math.sqrt(-np.linalg.det(g))
    Gamma = christoffel(x_eval, th_eval)
    dGamma = np.zeros((5, 5, 5, 5))
    dGamma[1] = diff_x(christoffel, x_eval, th_eval)
    dGamma[2] = diff_th(christoffel, x_eval, th_eval)
    Ric = (
        np.einsum('rrmn->mn', dGamma) - np.einsum('nrmr->mn', dGamma)
        + np.einsum('rrl,lmn->mn', Gamma, Gamma) - np.einsum('rnl,lmr->mn', Gamma, Gamma)
    )
    F_dn = get_F(x_eval, th_eval)
    F_up = ginv @ F_dn @ ginv
    F2 = float(np.sum(F_dn * F_up))
    F_mix = F_dn @ ginv
    E_res = Ric - 2.0 * (F_dn @ F_mix.T - (1.0 / 6.0) * F2 * g)

    def get_sFup(xx, th):
        gg = get_g(xx, th)
        gginv = np.linalg.inv(gg)
        sg = math.sqrt(-np.linalg.det(gg))
        FF = get_F(xx, th)
        return sg * (gginv @ FF @ gginv)

    dsF = np.zeros((5, 5, 5))
    dsF[1] = diff_x(get_sFup, x_eval, th_eval)
    dsF[2] = diff_th(get_sFup, x_eval, th_eval)
    divF = (dsF[1, 1, :] + dsF[2, 2, :]) / sqrt_neg_g

    if lam != 0.0:
        cs_vec = np.zeros(5)
        for p, sgn in _LEVI_CIVITA_5:
            cs_vec[p[0]] += sgn * F_dn[p[1], p[2]] * F_dn[p[3], p[4]]
        M_res = divF + (lam / (2.0 * s3 * sqrt_neg_g)) * cs_vec
    else:
        M_res = divF
    return float(np.max(np.abs(E_res))), float(np.max(np.abs(M_res)))


# ==============================================================================
# SUITE 1: 4-DOF Autonomous Rational Hamiltonian H_lambda & 5D EMCS Equivalence
# ==============================================================================
def suite_1_hamiltonian_and_5d_emcs():
    print("=" * 78)
    print("SUITE 1: 4-DOF EMCS Hamiltonian H_lambda, 5D Covariant Tensors & Horizon Equilibria")
    print("=" * 78)
    Minv = np.array([[-1, 2, 2], [2, -4, 2], [2, 2, -4]], dtype=float) / 3.0

    def ham_rhs(y, q, J, lam):
        A, B, F, b, pA, pB, pF, pb = y[:8]
        u = np.array([A * pA, B * pB, F * pF])
        v = Minv @ u
        dA, dB, dF = A * v[0], B * v[1], F * v[2]
        db = -(B / 12.0) * pb
        j = J + 1.5 * q * b - 8.0 * lam * b**3
        qeff = q - 16.0 * lam * b**2
        w = 0.5 * B**2 - 2.0 * A * B + 6.0 * B * b**2 + j**2 / (2.0 * B) + (3.0 / 32.0) * qeff**2
        dw_dA = -2.0 * B
        dw_dB = B - 2.0 * A + 6.0 * b**2 - j**2 / (2.0 * B**2)
        dw_db = 12.0 * B * b + j * (1.5 * q - 24.0 * lam * b**2) / B - 6.0 * lam * qeff * b
        dpA = -(pA * v[0] + F * dw_dA)
        dpB = -(pB * v[1] - (1.0 / 24.0) * pb**2 + F * dw_dB)
        dpF = -(pF * v[2] + w)
        dpb = -(F * dw_db)
        return np.array([dA, dB, dF, db, dpA, dpB, dpF, dpb])

    # 1a. Verify H_lambda trajectories solve direct 5D covariant EMCS equations for lam=0 and lam=0.73
    for lam_val in (0.0, 0.73):
        q_val, J_val = 0.85, 0.42
        A0, B0, F0, b0 = 0.75, 0.92, 0.55, 0.18
        pA0, pB0, pb0 = 1.3, 0.8, -0.45
        j0 = J_val + 1.5 * q_val * b0 - 8.0 * lam_val * b0**3
        qeff0 = q_val - 16.0 * lam_val * b0**2
        w0 = 0.5 * B0**2 - 2.0 * A0 * B0 + 6.0 * B0 * b0**2 + j0**2 / (2.0 * B0) + (3.0 / 32.0) * qeff0**2
        u0, u1 = A0 * pA0, B0 * pB0
        c_q, c_l = -2.0 / 3.0, (2.0 / 3.0) * (u0 + u1)
        c_c = 0.5 * ((-1.0/3.0)*u0**2 + (-4.0/3.0)*u1**2 + (4.0/3.0)*u0*u1) - (B0/24.0)*pb0**2 + F0*w0
        u2 = (-c_l + math.sqrt(c_l**2 - 4.0 * c_q * c_c)) / (2.0 * c_q)
        pF0 = u2 / F0

        def full_rhs(tau, y):
            dy8 = ham_rhs(y, q_val, J_val, lam_val)
            A, B, F, b = y[0], y[1], y[2], y[3]
            om = y[8]
            j = J_val + 1.5 * q_val * b - 8.0 * lam_val * b**3
            qeff = q_val - 16.0 * lam_val * b**2
            dom = F * j / B
            dphi = (math.sqrt(3.0) / 8.0) * F * qeff - math.sqrt(3.0) * om * dy8[3]
            return np.concatenate([dy8, [dom, dphi]])

        y0 = np.array([A0, B0, F0, b0, pA0, pB0, pF0, pb0, 0.25, -0.6])
        sol_p = solve_ivp(full_rhs, (0.0, 0.015), y0, method='DOP853', rtol=1e-13, atol=1e-15, dense_output=True)
        sol_m = solve_ivp(full_rhs, (0.0, -0.015), y0, method='DOP853', rtol=1e-13, atol=1e-15, dense_output=True)

        def fields_tau(tau):
            yv = sol_p.sol(tau) if tau >= 0.0 else sol_m.sol(tau)
            A, B, F, b, om, phi = yv[0], yv[1], yv[2], yv[3], yv[8], yv[9]
            return F, A * A * F * B, A, B, om, phi, b

        e_max, m_max = compute_5d_emcs_tensors(0.0, 0.87, fields_tau, lam=lam_val, hx=3e-3, hth=3e-3)
        print(f"  5D covariant EMCS residual (lam={lam_val:4.2f}): max|E_mn|={e_max:.3e}, max|M^nu|={m_max:.3e}")
        assert e_max < 5e-10 and m_max < 5e-10

    # 1b. Verify both RNT horizons x_+ and x_- are finite regular equilibria of X_{H_lambda},
    #     and check exact NVE block decoupling & nilpotent Jordan block at e_pm.
    xp, xm, lam_val = 1.0, 0.36, 0.73
    s, q_val = xp + xm, math.sqrt(xp * xm)
    for name, x_eq in [("outer horizon e_+", xp), ("inner horizon e_-", xm)]:
        y_eq = np.array([x_eq/4.0, x_eq/4.0, 0.0, 0.0, (2*x_eq - s)/x_eq, (2*x_eq - s)/(2*x_eq), 3*x_eq/8.0, 0.0])
        vec_eq = ham_rhs(y_eq, q_val, 0.0, lam_val)
        assert np.max(np.abs(vec_eq)) < 1e-15
        # Compute 8x8 Jacobian DX_{H_lam}(e_pm)
        eps = 1e-7
        Jac = np.zeros((8, 8))
        for k in range(8):
            e = np.zeros(8); e[k] = eps
            Jac[:, k] = (ham_rhs(y_eq + e, q_val, 0.0, lam_val) - ham_rhs(y_eq - e, q_val, 0.0, lam_val)) / (2 * eps)
        # Check decoupling between even indices [0,1,2,4,5,6] and odd indices [3,7]
        even_idx, odd_idx = [0, 1, 2, 4, 5, 6], [3, 7]
        off_block = max(np.max(np.abs(Jac[np.ix_(even_idx, odd_idx)])),
                        np.max(np.abs(Jac[np.ix_(odd_idx, even_idx)])))
        J_odd = Jac[np.ix_(odd_idx, odd_idx)]
        expected_J_odd = np.array([[0.0, -x_eq / 48.0], [0.0, 0.0]])
        err_j = np.max(np.abs(J_odd - expected_J_odd))
        print(f"  {name} (x={x_eq}): |X_H|={np.max(np.abs(vec_eq)):.1e}, block-decoupling={off_block:.1e}, Jordan err={err_j:.1e}")
        assert off_block < 1e-14 and err_j < 1e-14

    # Check NVE along interior point x = 1.7 of Gamma_RNT matches L_0^(lam)
    x_int = 1.7
    Delta = (x_int - xp) * (x_int - xm)
    y_int = np.array([x_int/4.0, x_int/4.0, Delta/(x_int**2), 0.0, (2*x_int - s)/x_int, (2*x_int - s)/(2*x_int), 3*x_int/8.0, 0.0])
    Jac_int = np.zeros((8, 8))
    eps = 1e-7
    for k in range(8):
        e = np.zeros(8); e[k] = eps
        Jac_int[:, k] = (ham_rhs(y_int + e, q_val, 0.0, lam_val) - ham_rhs(y_int - e, q_val, 0.0, lam_val)) / (2 * eps)
    even_idx, odd_idx = [0, 1, 2, 4, 5, 6], [3, 7]
    off_int = max(np.max(np.abs(Jac_int[np.ix_(even_idx, odd_idx)])),
                  np.max(np.abs(Jac_int[np.ix_(odd_idx, even_idx)])))
    # In tau, db/dtau = -(x/48) pb, dpb/dtau = -F * (3 x + 9 q^2/x - 6 lam q) b = -(3 Delta/x) * (1/x - 2 lam q/x^2 + 3 q^2/x^3) * x^2 ... wait:
    # Check exact dw/db2 at b=0: w_bb = 12 B + (9/4) q^2 / B - 6 lam q = 3 x + 9 q^2 / x - 6 lam q
    # => dpb/dtau = -(Delta/x^2)*(3 x - 6 lam q + 9 q^2/x) b
    # With dx/dtau = Delta/4: d/dx[(Delta/x) b'] = d/dx[-(4/x) * (x/48) pb * (4/Delta)?] -> check:
    # pb = -(12/B)(Delta/4) b' = -(12 Delta/x) b' => d/dtau(pb) = -(Delta/4) * 12 * ((Delta/x) b')' = -3 Delta ((Delta/x) b')'
    # Equating -3 Delta ((Delta/x) b')' = -(Delta/x^2)(3x - 6 lam q + 9 q^2/x) b => ((Delta/x) b')' = (1/x - 2 lam q/x^2 + 3 q^2/x^3) b!
    expected_dpb_db = -(Delta / (x_int**2)) * (3 * x_int - 6 * lam_val * q_val + 9 * q_val**2 / x_int)
    err_nve = abs(Jac_int[7, 3] - expected_dpb_db)
    print(f"  Interior Gamma_RNT (x={x_int}): block-decoupling={off_int:.1e}, NVE L_0^(lam) match err={err_nve:.1e}")
    assert off_int < 1e-14 and err_nve < 1e-12
    print("  [SUITE 1 PASSED]\n")


# ==============================================================================
# SUITE 2: Exact Galois Classification & Horizon-to-Horizon Morales-Ramis Monodromy
# ==============================================================================
def suite_2_galois_and_monodromy():
    print("=" * 78)
    print("SUITE 2: Exact Differential Galois Classification & Morales-Ramis Monodromy")
    print("=" * 78)

    # 2a. Exact rational verification of det(M) = 8 q^2 (lam^2 - 1)(q lam - s) & lam=+-1 rational solution
    for xp, xm, lam in [(4, 1, Fraction(0)), (4, 1, Fraction(1)), (4, 1, Fraction(-1)),
                        (4, 1, Fraction(1, 2)), (9, 4, Fraction(2, 3)), (9, 1, Fraction(2))]:
        xp, xm = Fraction(xp), Fraction(xm)
        s = xp + xm
        q = Fraction(math.isqrt((xp * xm).numerator), math.isqrt((xp * xm).denominator))
        q2 = q * q
        Delta = Poly({2: 1, 1: -s, 0: q2})
        pot = Poly({-1: 1, -2: -2 * lam * q, -3: 3 * q2})

        def L0(y):
            return (Delta * Poly({-1: 1}) * y.diff()).diff() - pot * y

        # Action of L0^(lam) on basis [x, 1, 1/x] into [x^-1, x^-2, x^-3]
        cols = [L0(Poly({1: 1})), L0(Poly({0: 1})), L0(Poly({-1: 1}))]
        M = [[col.coeff(p) for col in cols] for p in (-1, -2, -3)]
        detM = (
            M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
            - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
            + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0])
        )
        expected_det = 8 * q2 * (lam * lam - 1) * (q * lam - s)
        assert detM == expected_det, f"detM mismatch: {detM} vs {expected_det}"
        if lam in (1, -1):
            b_rat = Poly({1: 1, 0: 2 * q * lam, -1: 3 * q**3 * lam / (q * lam - s)})
            assert L0(b_rat).is_zero(), "Rational solution at lam=+-1 failed!"
        # Lemma B check: for n in {-3, -2, -1, 0, 1, 2}, verify no Laurent poly produces x^-4 alone
        assert L0(Poly({-1: 1})).coeff(-4) == 0 and L0(Poly({0: 1})).coeff(-4) == 0 and L0(Poly({1: 1})).coeff(-4) == 0
        assert L0(Poly({-2: 1})).coeff(-5) == 5 * q2
    print("  Exact det(M) = 8 q^2 (lam^2 - 1)(q lam - s), lam=+-1 rational solution, and Lemma B verified over Q!")

    # 2b. Direct contour integration of horizon-to-horizon monodromy T_+, T_- in SL_2(C)
    def monodromy_loop(u, lam, x_base, center, radius):
        q = math.sqrt(u)
        s = 1.0 + u
        def rhs_th(th, Y):
            # Y = [y1, dy1, y2, dy2] split into real/imag (8 floats)
            z = center + radius * np.exp(1j * th)
            dz = 1j * radius * np.exp(1j * th)
            Dx = (z - 1.0) * (z - u) / z
            Dxp = 1.0 - u / (z * z)
            pot = 1.0 / z - 2.0 * lam * q / (z * z) + 3.0 * u / (z**3)
            out = np.zeros(8)
            for j in range(2):
                yj = Y[4*j] + 1j * Y[4*j + 1]
                dyj = Y[4*j + 2] + 1j * Y[4*j + 3]
                ddyj = (pot * yj - Dxp * dyj) / Dx
                dy_th = dyj * dz
                ddy_th = ddyj * dz
                out[4*j:4*j+4] = [dy_th.real, dy_th.imag, ddy_th.real, ddy_th.imag]
            return out
        # Start at angle th0 where center + radius*exp(i*th0) = x_base
        th0 = math.atan2(0.0, x_base - center)
        Y0 = np.array([1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0])
        sol = solve_ivp(rhs_th, (th0, th0 + 2.0 * math.pi), Y0, method='DOP853', rtol=1e-13, atol=1e-15)
        Yf = sol.y[:, -1]
        T = np.array([
            [Yf[0] + 1j * Yf[1], Yf[4] + 1j * Yf[5]],
            [Yf[2] + 1j * Yf[3], Yf[6] + 1j * Yf[7]],
        ])
        return T

    def compute_W_wronskian(u, lam):
        q = math.sqrt(u)
        s = 1.0 + u
        def rhs(x, Y):
            y, dy = Y
            Dx = (x - 1.0) * (x - u) / x
            Dxp = 1.0 - u / (x * x)
            pot = 1.0 / x - 2.0 * lam * q / (x * x) + 3.0 * u / (x**3)
            return [dy, (pot * y - Dxp * dy) / Dx]

        def frob(x0, eps, nterms=14):
            def poly_shift(coeffs, x0_):
                res = np.zeros(len(coeffs))
                for k, c in enumerate(coeffs):
                    for j in range(k + 1):
                        res[j] += c * math.comb(k, j) * (x0_ ** (k - j))
                return res
            P = poly_shift([0, 0, u, -s, 1], x0)
            Q = poly_shift([0, -u, 0, 1], x0)
            R = poly_shift([-3*u, 2*lam*q, -1], x0)
            a = [1.0]
            for n in range(1, nterms):
                tot = 0.0
                for j in range(2, len(P)):
                    k = n - j + 1
                    if 2 <= k < n: tot += P[j] * k * (k - 1) * a[k]
                for j in range(1, len(Q)):
                    k = n - j
                    if 1 <= k < n: tot += Q[j] * k * a[k]
                for j in range(len(R)):
                    k = n - 1 - j
                    if 0 <= k < n: tot += R[j] * a[k]
                a.append(-tot / (P[1] * n * n))
            y = sum(a[k] * eps**k for k in range(nterms))
            dy = sum(k * a[k] * eps**(k - 1) for k in range(1, nterms))
            return y, dy

        xm_mid = math.sqrt(u)
        ep = -min(1e-4, 0.05 * (1.0 - xm_mid))
        em = min(1e-4 * u, 0.05 * (xm_mid - u))
        yp0, dyp0 = frob(1.0, ep)
        ym0, dym0 = frob(u, em)
        sp = solve_ivp(rhs, (1.0 + ep, xm_mid), [yp0, dyp0], method='DOP853', rtol=1e-13, atol=1e-15)
        sm = solve_ivp(rhs, (u + em, xm_mid), [ym0, dym0], method='DOP853', rtol=1e-13, atol=1e-15)
        Dx_m = (xm_mid - 1.0) * (xm_mid - u) / xm_mid
        return Dx_m * (sp.y[0, -1] * sm.y[1, -1] - sp.y[1, -1] * sm.y[0, -1])

    print("  Horizon-to-horizon monodromy <T_+, T_-> vs Wronskian formula 2 - 4 pi^2 u/(1-u)^2 W^2:")
    for lam_val in (0.0, 0.5, 1.0, -0.7, 2.0):
        u_val = 0.35
        x_base = u_val + min(0.5 * (1.0 - u_val), 0.45 * u_val)
        Tp = monodromy_loop(u_val, lam_val, x_base, 1.0, 1.0 - x_base)
        Tm = monodromy_loop(u_val, lam_val, x_base, u_val, x_base - u_val)
        tr_num = np.trace(Tp @ Tm).real
        W = compute_W_wronskian(u_val, lam_val)
        tr_pred = 2.0 - 4.0 * math.pi**2 * u_val / ((1.0 - u_val)**2) * W**2
        assert abs(np.trace(Tp) - 2.0) < 1e-9 and abs(np.trace(Tm) - 2.0) < 1e-9
        assert abs(np.linalg.det(Tp) - 1.0) < 1e-9 and abs(np.linalg.det(Tm) - 1.0) < 1e-9
        assert abs(tr_num - tr_pred) < 1e-9
        # Check extremal limit u -> 1-
        u_ext = 0.9999
        W_ext = compute_W_wronskian(u_ext, lam_val)
        tr_ext = 2.0 - 4.0 * math.pi**2 * u_ext / ((1.0 - u_ext)**2) * W_ext**2
        tr_ext_lim = -2.0 * math.cos(math.pi * math.sqrt(17.0 - 8.0 * lam_val))
        # Check small-charge limit u -> 0+
        W_sm = compute_W_wronskian(1e-9, lam_val)
        W_sm_lim = -2.0 * (1.0 - lam_val**2)
        print(f"    lam={lam_val:4.1f}: u=0.35 tr={tr_num:+.8f} (err={abs(tr_num-tr_pred):.1e}) | "
              f"u->1: {tr_ext:+.6f} vs {tr_ext_lim:+.6f} | u->0: W={W_sm:+.6f} vs {W_sm_lim:+.6f}")
        assert abs(tr_ext - tr_ext_lim) < 2e-3
        assert abs(W_sm - W_sm_lim) < 2e-2
    print("  [SUITE 2 PASSED]\n")


# ==============================================================================
# SUITE 3: Slow-Rotation Non-Liouvillian Obstruction for All lambda != +-1
# ==============================================================================
def suite_3_slow_rotation_obstruction():
    print("=" * 78)
    print("SUITE 3: Slow-Rotation O(J^2), O(J^3), O(J^4) Obstructions for General lambda")
    print("=" * 78)

    def check_slow_rot(xp, xm, lam):
        xp, xm, lam = Fraction(xp), Fraction(xm), Fraction(lam)
        s = xp + xm
        q2 = xp * xm
        q = Fraction(math.isqrt(q2.numerator), math.isqrt(q2.denominator))
        x = Poly({1: 1})
        Delta = Poly({2: 1, 1: -s, 0: q2})
        Delta_ellp = Poly({0: xm, -1: -q2})
        Dx_ellp = Poly({-1: xm, -2: -q2})
        pot = Poly({-1: 1, -2: -2 * lam * q, -3: 3 * q2})

        def L0_p(y): return (Delta * Poly({-1: 1}) * y.diff()).diff() - pot * y
        def L0_e(e):
            return LogExpr(L0_p(e.rat) + (Dx_ellp * e.log_c).diff() + Dx_ellp * e.log_c.diff(), L0_p(e.log_c))
        def H_p(h): return (Delta * h.diff()).diff() - 2 * h
        def H_e(e):
            return LogExpr(H_p(e.rat) + (Delta_ellp * e.log_c).diff() + Delta_ellp * e.log_c.diff(), H_p(e.log_c))

        b1 = Poly({-1: -q * s / (s - lam * q)})
        assert (L0_p(b1) - Poly({-3: 2 * q * s})).is_zero()

        j1 = Poly({0: s}) + (Fraction(3, 2) * q) * b1
        RHS_h2 = Poly({-3: -64}) * (j1 * j1) + Poly({-1: 48}) * (b1 * b1) - Poly({-1: 48}) * Delta * (b1.diff() * b1.diff())
        a3 = RHS_h2.coeff(-5) / (12 * q2)
        rem = RHS_h2 - H_p(Poly({-3: a3}))
        a2 = rem.coeff(-4) / (6 * q2)
        rem = rem - H_p(Poly({-2: a2}))
        a1 = rem.coeff(-3) / (2 * q2)
        rem = rem - H_p(Poly({-1: a1}))
        base_log = LogExpr(Poly({0: xm}), Poly({1: 1, 0: -s / 2}))
        C_h = rem.coeff(-1) / H_e(base_log).rat.coeff(-1)
        h2 = LogExpr(Poly({-1: a1, -2: a2, -3: a3})) + C_h * base_log
        res_h2 = H_e(h2) - LogExpr(RHS_h2)
        assert res_h2.rat.is_zero() and res_h2.log_c.is_zero()
        assert C_h == -64 * s**2 * (1 - lam**2) / (q2 * (s - q * lam)**2)

        rhs_U2x_b = (
            Poly({-1: Fraction(-9, 4)}) * Delta * (b1.diff() * b1.diff())
            - Poly({-3: 3}) * (j1 * j1)
            - Poly({-1: Fraction(9, 4)}) * (b1 * b1)
            + Poly({-2: Fraction(9, 2) * lam * q}) * (b1 * b1)
        )
        int_U2x_b = Poly({k + 1: v / (k + 1) for k, v in rhs_U2x_b.c.items()})
        Delta_h2p = LogExpr(Delta * h2.rat.diff() + Delta_ellp * h2.log_c, Delta * h2.log_c.diff())
        V2_noC1 = Poly({3: 1}) * (
            (Fraction(1, 48) * Poly({1: 2, 0: -s})) * h2
            - Fraction(1, 24) * Delta_h2p
            + LogExpr(Fraction(4, 9) * int_U2x_b)
        )
        S3 = Poly({-3: 16}) * (
            (-b1.diff().diff()) * V2_noC1
            + LogExpr(Poly({1: 2}) * (x - Poly({0: lam * q})) * (b1 * b1 * b1.diff()))
            - LogExpr(Poly({2: 1}) * Delta * (b1.diff() * b1.diff() * b1.diff()))
            + (Poly({2: Fraction(1, 16)}) * b1.diff()) * Delta_h2p
            + (Poly({2: Fraction(1, 8)}) * b1) * h2
            - LogExpr(Poly({0: lam * q}) * (b1 * b1 * b1))
            - LogExpr(Poly({0: 2 * lam}) * j1 * (b1 * b1))
            - (Poly({1: Fraction(1, 8) * lam * q}) * b1) * h2
            + LogExpr(Poly({1: 2 * lam**2}) * (b1 * b1 * b1))
        )
        d0 = -S3.log_c.coeff(-1)
        d1 = (S3.log_c - L0_p(Poly({0: d0}))).coeff(-3) / (-2 * (s - lam * q))
        y1 = Poly({0: d0, -1: d1})
        rem_S3 = S3 - L0_e(LogExpr(Poly(), y1))
        assert rem_S3.log_c.is_zero()
        rem_rat = rem_S3.rat
        c2 = rem_rat.coeff(-5) / (5 * q2)
        rem_rat2 = rem_rat - L0_p(Poly({-2: c2}))
        c1 = rem_rat2.coeff(-3) / (-2 * (s - lam * q))
        rem_rat3 = rem_rat2 - L0_p(Poly({-1: c1}))
        assert all(k == -4 for k in rem_rat3.c.keys())
        Ob = rem_rat3.coeff(-4)
        Ob_expected = -128 * s**3 * q2 * (1 - lam**2) * (8 * q - 3 * s * lam + q * lam**2) / (3 * (s - q * lam)**4)
        assert Ob == Ob_expected, f"Ob mismatch: {Ob} vs {Ob_expected}"

        # O(J^4) metric squashing determinant (Delta/x) D(x) = 96^2 c^2 (7 s - 4 lam q) x^-4 + ...
        c_b1 = q * s / (s - lam * q)
        Dx = Delta * Poly({-1: 1})
        p_h4 = Poly({-2: -96 * c_b1, -3: -192 * q * s, -4: 288 * q2 * c_b1})
        r_h4 = Poly({-3: -96 * c_b1}) * Delta
        Dx_D = p_h4 * (Dx * (p_h4 + r_h4.diff()) - r_h4 * Dx.diff()) - r_h4 * (Dx * p_h4.diff() + r_h4 * pot)
        assert Dx_D.coeff(-4) == 96**2 * c_b1**2 * (7 * s - 4 * lam * q)
        return C_h, Ob, Dx_D.coeff(-4)

    for xp, xm, lam in [(4, 1, Fraction(0)), (4, 1, Fraction(1)), (4, 1, Fraction(-1)),
                        (4, 1, Fraction(1, 2)), (9, 4, Fraction(-1, 2)), (16, 1, Fraction(2, 3))]:
        C_h, Ob, D4 = check_slow_rot(xp, xm, lam)
        print(f"  (xp={xp:2d}, xm={xm}, lam={str(lam):4s}): C_h={str(C_h):12s} | Ob={str(Ob):20s} | (Dx*D)[x^-4]={D4}")
    print("  [SUITE 3 PASSED]\n")


# ==============================================================================
# Helper: Construct our EXPLICIT closed-form non-extremal O(q^0)..O(q^4) fields
# ==============================================================================
def build_explicit_nonextremal_O4(rho):
    """
    Constructs ALL metric and Maxwell fields through O(q^4) metric / O(q^3) Maxwell
    directly from our explicit closed-form rational expressions in (x, rho)
    (with x_+ = 1, x_- = rho in (0, 1), J^2 = rho(1+rho)/16).
    """
    r = Fraction(rho)
    J2 = r * (1 + r) / 16
    x = RatFunc(Poly({1: 1}))
    Delta = RatFunc(Poly({2: 1, 1: -(1 + r), 0: r}))
    x2pr = RatFunc(Poly({2: 1, 0: r}))

    # O(q^0) equal-spin Myers-Perry
    B0 = x2pr / (4 * x)
    P0 = Delta * Fraction(1, 4)
    F0 = Delta / x2pr
    V0 = x2pr * Delta * Fraction(1, 16)
    om0_J = RatFunc(Poly({0: -8}), Poly({2: 1, 0: r}))

    # O(q^1) Maxwell
    beta1 = RatFunc(Poly({0: -1}), Poly({1: 1 + r}))
    phit1 = RatFunc(Poly({0: -1}), Poly({1: 2}))

    # O(q^2) Metric
    m2 = (1 + r + r**2) / ((1 + r) * (1 + 2 * r))
    B2 = RatFunc(Poly({1: -r * (2 + r), 0: -r * (1 + 2 * r)}), Poly({2: 4 * (1 + r) * (1 + 2 * r)}))
    V2 = RatFunc(Poly({1: 1, 0: -1})) * Fraction(1, 16) * (
        RatFunc(Poly({2: -(1 + r + r**2), 1: -r * (2 + r), 0: -r * (2 + r)}), Poly({0: (1 + r) * (1 + 2 * r)}))
        + RatFunc(Poly({0: r**2}), Poly({1: 1 + r}))
    )
    P2 = RatFunc(Poly({1: -m2, 0: m2}), Poly({0: 4}))
    F2 = (2 * P0 * P2 - F0 * V2) / V0
    om2_J = RatFunc(Poly({1: 8 * (1 + 2 * r), 0: -8 * r * (2 + r)}),
                    Poly({0: (1 + r) * (1 + 2 * r)}) * x2pr.num * x2pr.num)

    # O(q^3) Maxwell (EXPLICIT closed form!)
    beta3 = LogRat(
        RatFunc(Poly({2: -2 * r}), Poly({2: 3 * r**2 * (1 + r)}))
        + RatFunc(Poly({1: 2 - 5 * r, 0: 2 * (1 + 2 * r)}), Poly({2: 3 * (1 + r)**2 * (1 + 2 * r)})),
        RatFunc(Poly({2: -2, 0: 2 * r}), Poly({1: 3 * r**2 * (1 + r)}))
    )
    phit3 = LogRat(
        RatFunc(Poly({1: -2, 0: 1}), Poly({2: 3 * (1 + r)})),
        RatFunc(Poly({1: -2, 0: 1 + r}), Poly({1: 3 * r * (1 + r)}))
    )

    # O(q^4) Metric (EXPLICIT closed form!)
    alpha_ellp = -2 * (1 - r)**2 / (3 * r**2 * (1 + 2 * r))
    MB = RatFunc(Poly({0: -r}), Poly({1: 4 * (1 + r)}))
    MV = RatFunc(Poly({3: -(1 + r), 2: -2 * r, 0: -2 * r**2}), Poly({0: 16 * (1 + r)}))
    MP = RatFunc(Poly({1: -(1 + r), 0: -r}), Poly({0: 4 * (1 + r)}))

    QB = (
        RatFunc(Poly({2: -1}), Poly({0: r**2 * (1 + r)}))
        + RatFunc(Poly({1: 1}), Poly({0: 2 * r**2}))
        + RatFunc(Poly({0: -1}), Poly({1: 6 * r}))
        + RatFunc(Poly({0: 1}), Poly({2: 3 * (1 + r)}))
    )
    RB = (
        RatFunc(Poly({1: -1}), Poly({0: r * (1 + r)}))
        + RatFunc(Poly({0: 1}), Poly({0: 2 * r * (1 + r)}))
        + RatFunc(Poly({0: 5 + 37*r + 57*r**2 + 25*r**3 + 11*r**4}), Poly({1: 12 * (1 + r)**2 * (1 + 2*r)**3}))
        + RatFunc(Poly({0: -(1 + r + 7*r**2)}), Poly({2: 6 * (1 + r)**2 * (1 + 2*r)}))
        + RatFunc(Poly({0: r}), Poly({3: 4 * (1 + r)**2}))
    )
    B4 = LogRat(RB, QB, alpha_ellp * MB)

    QV = (
        RatFunc(Poly({3: -1 + 8*r - r**2}), Poly({0: 24 * r**2 * (1 + r)}))
        + RatFunc(Poly({2: -5}), Poly({0: 12 * r}))
        + RatFunc(Poly({1: 1 + 6*r + r**2}), Poly({0: 8 * r * (1 + r)}))
        + RatFunc(Poly({0: -1}), Poly({0: 4}))
        + RatFunc(Poly({0: r}), Poly({1: 12 * (1 + r)}))
    )
    RV = (
        RatFunc(Poly({3: 2 + 9*r - r**2 - 17*r**3 - 9*r**4 - 11*r**5}), Poly({0: 48 * r * (1 + r)**2 * (1 + 2*r)**3}))
        + RatFunc(Poly({2: -1 + 3*r + 54*r**2 + 127*r**3 + 117*r**4 + 51*r**5}), Poly({0: 24 * r * (1 + r)**2 * (1 + 2*r)**3}))
        + RatFunc(Poly({1: -(21 + 14*r)}), Poly({0: 48 * (1 + r)}))
        + RatFunc(Poly({0: 6 + 66*r + 310*r**2 + 612*r**3 + 549*r**4 + 212*r**5}), Poly({0: 48 * (1 + r)**2 * (1 + 2*r)**3}))
        + RatFunc(Poly({0: -r * (12 + 26*r + 31*r**2)}), Poly({1: 48 * (1 + r)**2 * (1 + 2*r)}))
        + RatFunc(Poly({0: r**2}), Poly({2: 16 * (1 + r)**2}))
    )
    V4 = LogRat(RV, QV, alpha_ellp * MV)

    QP = (
        RatFunc(Poly({2: -(1 + r), 1: 4 * r, 0: -r * (1 + r)}), Poly({0: 6 * r**2 * (1 + r)}))
    )
    RP = (
        RatFunc(Poly({1: -(7 + 51*r + 93*r**2 + 65*r**3 + 27*r**4)}), Poly({0: 12 * (1 + r)**2 * (1 + 2*r)**3}))
        + RatFunc(Poly({0: 9 + 65*r + 129*r**2 + 105*r**3 + 43*r**4}), Poly({0: 12 * (1 + r)**2 * (1 + 2*r)**3}))
        + RatFunc(Poly({0: -1}), Poly({1: 6 * (1 + r)}))
    )
    P4 = LogRat(RP, QP, alpha_ellp * MP)
    F4 = (2 * P0 * P4 - F0 * V4 + LogRat(P2 * P2 - F2 * V2)) / V0

    # Integrate om4_J exactly from (P/F) B om' = J + (3/2) q b
    K0 = P0 / (V0 * B0)
    K2 = K0 * (P2 / P0 - V2 / V0 - B2 / B0)
    K4 = K0 * (
        P4 / P0 - V4 / V0 - B4 / B0
        + LogRat((V2/V0)*(V2/V0) + (B2/B0)*(B2/B0) + (V2/V0)*(B2/B0) - (P2/P0)*(V2/V0 + B2/B0))
    )
    om4_J_p = K4 + Fraction(3, 2) * K2 * beta1 + Fraction(3, 2) * K0 * beta3
    D = x2pr.num
    basis_a1 = [RatFunc(Poly({k: 1}), D * D) for k in range(4)]
    tx = [Fraction(2), Fraction(3), Fraction(4), Fraction(5), Fraction(7), Fraction(11)]
    sol_a1 = solve_linear_fraction([[b.diff().eval(xv) for b in basis_a1] for xv in tx],
                                   [om4_J_p.a1.eval(xv) for xv in tx])
    om4_a1 = sum((c * b for c, b in zip(sol_a1, basis_a1)), RatFunc(0))
    Mom_J = RatFunc(Poly({0: -8 * r}), Poly({0: 1 + r}) * D * D)
    rem_p = om4_J_p - LogRat(RatFunc(0), om4_a1, alpha_ellp * Mom_J).diff(r)
    assert rem_p.a1.is_zero() and rem_p.a2.is_zero()
    basis_clean = [
        LogRat(RatFunc(Poly({0: 1}), Poly({1: 1}))),
        LogRat(RatFunc(Poly({0: 1}), Poly({2: 1}))),
        LogRat(RatFunc(Poly({0: 1}), Poly({3: 1}))),
        LogRat(RatFunc(Poly({0: 1}), D)),
        LogRat(RatFunc(Poly({1: 1}), D)),
        LogRat(RatFunc(Poly({0: 1}), D * D)),
        LogRat(RatFunc(Poly({1: 1}), D * D)),
        LogRat(RatFunc(Poly({0: 1}), D * D * D)),
        LogRat(RatFunc(Poly({1: 1}), D * D * D)),
        LogRat(RatFunc(0), RatFunc(1)),
    ]
    tx2 = [Fraction(k) for k in range(2, 16)]
    sol_a0 = solve_linear_fraction([[b.diff(r).a0.eval(xv) for b in basis_clean] for xv in tx2],
                                   [rem_p.a0.eval(xv) for xv in tx2])
    om4_J = LogRat(RatFunc(0), om4_a1, alpha_ellp * Mom_J) + sum((c * b for c, b in zip(sol_a0, basis_clean)), LogRat())
    assert (om4_J.diff(r) - om4_J_p).is_zero()

    m4_rat = -Fraction(2, 3) / r + (7 + 51*r + 93*r**2 + 65*r**3 + 27*r**4) / (3 * (1 + r)**2 * (1 + 2*r)**3)
    m4_ellp = alpha_ellp

    return {
        "rho": r, "J2": J2, "B0": B0, "V0": V0, "P0": P0, "F0": F0, "om0_J": om0_J,
        "beta1": beta1, "phit1": phit1, "B2": B2, "V2": V2, "P2": P2, "F2": F2, "om2_J": om2_J,
        "beta3": beta3, "phit3": phit3, "B4": B4, "V4": V4, "P4": P4, "F4": F4, "om4_J": om4_J,
        "m2": m2, "m4_rat": m4_rat, "m4_ellp": m4_ellp,
    }


# ==============================================================================
# SUITE 4: Non-Extremal Equal-Spin O(q^4) Solution, Thermodynamics & 5D Tensors
# ==============================================================================
def suite_4_nonextremal_O4_and_5d_tensors():
    print("=" * 78)
    print("SUITE 4: Exact Non-Extremal O(q^4) Metric & O(q^3) Maxwell, Thermodynamics, 5D Tensors")
    print("=" * 78)

    # 4a. Exact rational verification of ALL reduced ODEs (h), (b), (U), (P), cyclic (1.2),
    #     horizon regularity, Smarr formula, First Law, and fixed-(M, J) log cancellation!
    for r in [Fraction(1, 4), Fraction(1, 3), Fraction(1, 2), Fraction(2, 3), Fraction(3, 4)]:
        d = build_explicit_nonextremal_O4(r)
        J2 = d["J2"]
        x = RatFunc(Poly({1: 1}))
        B0, V0, P0, F0, om0_J = d["B0"], d["V0"], d["P0"], d["F0"], d["om0_J"]
        B2, V2, P2, F2, om2_J = d["B2"], d["V2"], d["P2"], d["F2"], d["om2_J"]
        B4, V4, P4, F4, om4_J = d["B4"], d["V4"], d["P4"], d["F4"], d["om4_J"]
        beta1, phit1, beta3, phit3 = d["beta1"], d["phit1"], d["beta3"], d["phit3"]

        # Verify ALL reduced ODEs at O(q^0)..O(q^4)
        h0p = B0.diff() / B0 - RatFunc(1) / x
        h0pp = h0p.diff()
        h2 = B2 / B0
        h2p = h2.diff()
        h2pp = h2p.diff()
        h4 = B4 / B0 + LogRat(-Fraction(1, 2) * h2 * h2)
        h4p = h4.diff(r)
        h4pp = h4p.diff(r)

        g0 = (3 + x * h0p) * Fraction(1, 2)
        g2 = (x * h2p) * Fraction(1, 2)
        g4 = (x * Fraction(1, 2)) * h4p

        SP0 = 3 * B0 * B0 - Fraction(3, 2) * x * B0
        SP2 = 6 * B0 * B2 - Fraction(3, 2) * x * B2 + RatFunc(Fraction(3, 16)) + 24 * B0 * J2 * beta1 * beta1
        SP4 = (6 * B0 - Fraction(3, 2) * x) * B4 + LogRat(3 * B2 * B2 + 24 * B2 * J2 * beta1 * beta1) + (48 * B0 * J2 * beta1) * beta3

        Sh0 = 2 * B0 * B0 - Fraction(1, 2) * x * B0 - J2 / B0
        Sh2 = (4 * B0 - Fraction(1, 2) * x + J2 / (B0 * B0)) * B2 - (3 * J2 / B0) * beta1 + 12 * B0 * J2 * beta1 * beta1
        Sh4 = (
            (4 * B0 - Fraction(1, 2) * x + J2 / (B0 * B0)) * B4
            + LogRat(2 * B2 * B2 - (J2 / B0) * (h2 * h2 - 3 * beta1 * h2 + Fraction(9, 4) * beta1 * beta1) + 12 * B2 * J2 * beta1 * beta1)
            + (24 * B0 * J2 * beta1 - 3 * J2 / B0) * beta3
        )

        w0 = Fraction(1, 2) * B0 * B0 - Fraction(1, 2) * x * B0 + J2 / (2 * B0)
        w2 = (B0 - Fraction(1, 2) * x - J2 / (2 * B0 * B0)) * B2 + (3 * J2 / (2 * B0)) * beta1 + RatFunc(Fraction(3, 32)) + 6 * B0 * J2 * beta1 * beta1
        w4 = (
            (B0 - Fraction(1, 2) * x - J2 / (2 * B0 * B0)) * B4
            + LogRat(Fraction(1, 2) * B2 * B2 + (J2 / (2 * B0)) * (h2 * h2 - 3 * beta1 * h2 + Fraction(9, 4) * beta1 * beta1) + 6 * B2 * J2 * beta1 * beta1)
            + (12 * B0 * J2 * beta1 + Fraction(3, 2) * J2 / B0) * beta3
        )

        b3p = beta3.diff(r)
        Wb2 = J2 * beta1.diff() * beta1.diff() / B0
        Wb4 = (2 * J2 * beta1.diff() / B0) * b3p - LogRat(Wb2 * h2)

        # (b) at O(q^1) and O(q^3)
        assert (V0 * beta1.diff().diff() + (-x * SP0 / 3 - V0 * h0p) * beta1.diff() - Fraction(1, 8) - B0 * B0 * beta1).is_zero()
        assert (
            V0 * b3p.diff(r) + (-x * SP0 / 3 - V0 * h0p) * b3p - (B0 * B0) * beta3
            + LogRat(V2 * beta1.diff().diff() + (-x * SP2 / 3 + 4 * x * V0 * Wb2 - V2 * h0p - V0 * h2p) * beta1.diff() - Fraction(3, 16) * beta1 - 2 * B0 * B2 * beta1)
        ).is_zero()

        # (h) at O(q^0), O(q^2), O(q^4)
        C0 = V0 / x - x * SP0 / 3
        C2 = V2 / x - x * SP2 / 3 + 4 * x * V0 * Wb2
        C4 = V4 / x - (x * Fraction(1, 3)) * SP4 + (4 * x * V0) * Wb4 + LogRat(4 * x * V2 * Wb2)
        assert (V0 * h0pp + C0 * h0p - Sh0).is_zero()
        assert (V0 * h2pp + V2 * h0pp + C0 * h2p + C2 * h0p - Sh2 + 12 * V0 * Wb2).is_zero()
        assert (V0 * h4pp + LogRat(V2 * h2pp) + h0pp * V4 + C0 * h4p + LogRat(C2 * h2p) + h0p * C4 - Sh4 + (12 * V0) * Wb4 + LogRat(12 * V2 * Wb2)).is_zero()

        # (U) at O(q^0), O(q^2), O(q^4)
        U0 = V0 * g0 * g0 / (x * x)
        U2 = (V2 * g0 * g0 + 2 * V0 * g0 * g2) / (x * x)
        U4 = ((g0 * g0) * V4 + (2 * V0 * g0) * g4 + LogRat(2 * V2 * g0 * g2 + V0 * g2 * g2)) / (x * x)
        Z0 = V0 * g0 / (x * x)
        Z2 = (V2 * g0 + V0 * g2) / (x * x)
        Z4 = (g0 * V4 + V0 * g4 + LogRat(V2 * g2)) / (x * x)
        assert (U0.diff() - Z0 * (h0p + Fraction(3, 2) / x) + (g0 / x) * w0).is_zero()
        assert (U2.diff() - Z2 * (h0p + Fraction(3, 2) / x) - Z0 * (h2p - 6 * x * Wb2) + (g0 / x) * w2 + (g2 / x) * w0).is_zero()
        assert (U4.diff(r) - (h0p + Fraction(3, 2) / x) * Z4 - LogRat(Z2 * (h2p - 6 * x * Wb2)) - Z0 * (h4p - (6 * x) * Wb4) + (g0 / x) * w4 + LogRat((g2 / x) * w2) + (w0 / x) * g4).is_zero()

        # (P) at O(q^2) and O(q^4), plus cyclic Maxwell phi_1, phi_3 and omega_2!
        assert ((P2 / P0).diff() - (-x * SP2 / (3 * V0) + x * SP0 * V2 / (3 * V0 * V0) + 4 * x * Wb2)).is_zero()
        p4_rhs = (
            -(x * Fraction(1, 3)) * (SP4 / V0 - LogRat(SP2 * V2 / (V0 * V0)) + LogRat(SP0 * V2 * V2 / (V0 * V0 * V0)) - (SP0 / (V0 * V0)) * V4)
            + (4 * x) * Wb4 + LogRat((Fraction(1, 2) * (P2 / P0) * (P2 / P0)).diff())
        )
        assert ((P4 / P0).diff(r) - p4_rhs).is_zero()
        Mf0 = P0 / V0
        Mf2 = (P2 - Mf0 * V2) / V0
        assert (phit1.diff() - (Fraction(1, 8) * Mf0 - J2 * om0_J * beta1.diff())).is_zero()
        assert (phit3.diff(r) - (LogRat(Fraction(1, 8) * Mf2 - J2 * om2_J * beta1.diff()) - (J2 * om0_J) * b3p)).is_zero()
        K0 = P0 / (V0 * B0)
        K2 = K0 * (P2 / P0 - V2 / V0 - B2 / B0)
        assert (om2_J.diff() - (K2 + Fraction(3, 2) * K0 * beta1)).is_zero()

        # Horizon regularity V4(1) = P4(1) = 0
        assert V4.eval_at_1() == (0, 0) and P4.eval_at_1() == (0, 0)

        # Fixed-(M, J) thermodynamics, Smarr, and First Law
        u0 = r * (1 + r)
        rho1 = -3 * u0 / (1 + 2 * r)
        rho2 = (12 * u0 - 2 * rho1 * rho1) / (1 + 2 * r)
        rs = Jet2(r, rho1, rho2)
        def xp_jet(W): return Jet2(1, W, W * (W - 1))

        m0_j = xp_jet(1) * (1 + rs)
        m2_j = xp_jet(-1) * ((1 + rs + rs * rs) / ((1 + rs) * (1 + 2 * rs)))
        dx2 = -m2_j.a / m0_j.b
        dx4_rat = -(Fraction(1, 2) * m0_j.c * dx2 * dx2 + m2_j.b * dx2 + d["m4_rat"]) / m0_j.b
        dx4_ellp = -d["m4_ellp"] / m0_j.b

        def to_MJ(F0_j, F2_j, F4_rat, F4_ellp):
            v2 = F2_j.a + F0_j.b * dx2
            v4_r = F4_rat + F0_j.b * dx4_rat + Fraction(1, 2) * F0_j.c * dx2 * dx2 + F2_j.b * dx2
            v4_e = F4_ellp + F0_j.b * dx4_ellp
            return v2, v4_r, v4_e

        A2_2, A2_4_r, A2_4_e = to_MJ(xp_jet(3) * (1 + rs), xp_jet(1) * (-3 * rs / (1 + 2 * rs)),
                                     4 * B4.eval_at_1()[0], 4 * B4.eval_at_1()[1])
        Pp_2, Pp_4_r, Pp_4_e = to_MJ(xp_jet(1) * ((1 - rs) * Fraction(1, 4)),
                                     xp_jet(-1) * (-(1 + rs + rs * rs) / (4 * (1 + rs) * (1 + 2 * rs))),
                                     P4.diff(r).eval_at_1()[0], P4.diff(r).eval_at_1()[1])
        om_2, om_4_r, om_4_e = to_MJ(xp_jet(-2) * (-8 / (1 + rs)),
                                     xp_jet(-4) * ((8 - 8 * rs) / ((1 + rs) * (1 + rs) * (1 + 2 * rs))),
                                     om4_J.eval_at_1()[0], om4_J.eval_at_1()[1])
        Phi1_val = Fraction(1, 2) / (1 + r)
        phit3_1 = phit3.eval_at_1()
        beta3_1 = beta3.eval_at_1()
        Phi3_1_r = -(phit3_1[0] + J2 * (om0_J.eval(1) * beta3_1[0] + om2_J.eval(1) * beta1.eval(1)))
        Phi3_1_e = -(phit3_1[1] + J2 * om0_J.eval(1) * beta3_1[1])
        Phi3_MJ = Phi3_1_r + (xp_jet(-1) * (Fraction(1, 2) / (1 + rs))).b * dx2

        # Exact ln(1-rho) cancellation in ALL FOUR fixed-(M, J) observables!
        assert A2_4_e == 0 and Pp_4_e == 0 and om_4_e == 0 and Phi3_1_e == 0
        # Exact match to closed-form rational formulas over Q(rho)!
        assert A2_2 == -3 / (1 - r)
        assert A2_4_r == r * (r**3 - 4*r**2 - 4*r - 2) / ((1 - r)**3 * (1 + r)**2)
        assert Pp_2 == -(1 + r + r**2) / (2 * (1 - r) * (1 + r)**2)
        assert Pp_4_r == -(3 + 4*r + 6*r**2 + 20*r**3 - 7*r**4 + r**6) / (6 * (1 - r)**3 * (1 + r)**4)
        assert om_2 == -8 * (1 + 2*r) / ((1 - r) * (1 + r)**3)
        assert om_4_r == -8 * (6 + 16*r + 10*r**2 - 12*r**3 + 8*r**4 - r**5) / (3 * (1 - r)**3 * (1 + r)**5)
        assert Phi3_MJ == (3 + 4*r - 2*r**2) / (6 * (1 + r)**3)
        # Exact Smarr and First Law at O(q^2) and O(q^4)!
        assert Pp_2 - J2 * om_2 + Phi1_val == 0
        assert Pp_4_r - J2 * om_4_r + Phi3_MJ == 0
        assert ((1 - r) / 4) * A2_2 + Fraction(3, 2) * (1 + r) * Phi1_val == 0
        assert ((1 - r) / 4) * (2 * A2_4_r) + Pp_2 * A2_2 + Fraction(3, 2) * ((1 + r) * Phi3_MJ + A2_2 * Phi1_val) == 0

    print("  Exact rational verification PASSED across rho in {1/4, 1/3, 1/2, 2/3, 3/4}:")
    print("    - ZERO exact rational residual in ALL reduced ODEs (h), (b), (U), (P) & cyclic (1.2) through O(q^4)!")
    print("    - Exact horizon regularity V4(1)=P4(1)=0, exact Smarr & First Law through O(q^4)!")
    print("    - Exact ln(1-rho) cancellation in ALL FOUR fixed-(M, J) observables (hat_A^2, P'(x_+), Omega_H, Phi_H)!")

    # 4b. Direct 5D covariant Einstein-Maxwell tensor residual check on our O(q^4) metric + O(q^3) Maxwell!
    d_half = build_explicit_nonextremal_O4(Fraction(1, 2))
    J_half = math.sqrt(float(d_half["J2"]))
    print("  Direct 5D covariant Einstein-Maxwell tensor scaling check (rho=1/2, x=2.3, theta=0.87):")
    prev = None
    for qv in (0.20, 0.10, 0.05):
        q2, q3, q4 = qv**2, qv**3, qv**4
        def fields_O4(xx):
            A = xx / 4.0
            B = d_half["B0"].eval_float(xx) + q2 * d_half["B2"].eval_float(xx) + q4 * d_half["B4"].eval_float(xx, 0.5)
            V = d_half["V0"].eval_float(xx) + q2 * d_half["V2"].eval_float(xx) + q4 * d_half["V4"].eval_float(xx, 0.5)
            F = d_half["F0"].eval_float(xx) + q2 * d_half["F2"].eval_float(xx) + q4 * d_half["F4"].eval_float(xx, 0.5)
            G = A * A * B / V
            om = J_half * (d_half["om0_J"].eval_float(xx) + q2 * d_half["om2_J"].eval_float(xx) + q4 * d_half["om4_J"].eval_float(xx, 0.5))
            phi = math.sqrt(3.0) * (qv * d_half["phit1"].eval_float(xx) + q3 * d_half["phit3"].eval_float(xx, 0.5))
            b = J_half * (qv * d_half["beta1"].eval_float(xx) + q3 * d_half["beta3"].eval_float(xx, 0.5))
            return F, G, A, B, om, phi, b
        e_max, m_max = compute_5d_emcs_tensors(2.3, 0.87, fields_O4, lam=0.0, hx=2e-3, hth=2e-3)
        if prev is not None:
            rE, rM = prev[0] / e_max, prev[1] / m_max
            print(f"    q={qv:4.2f}: max|E_mn|={e_max:.3e} (ratio={rE:5.2f}, exp=64), max|divF|={m_max:.3e} (ratio={rM:5.2f}, exp=32)")
            assert 55.0 < rE < 68.0 and 31.0 < rM < 33.0
        else:
            print(f"    q={qv:4.2f}: max|E_mn|={e_max:.3e}, max|divF|={m_max:.3e}")
        prev = (e_max, m_max)

    # 4c. Exact U(2)-invariant extremal NHG scaling dimension gamma_{U(2)} = 1 - (4/3)(1 - lam^2) q^2 + O(q^3)
    Minv = np.array([[-1, 2, 2], [2, -4, 2], [2, 2, -4]], dtype=float) / 3.0
    Mmat = np.linalg.inv(Minv)
    J_ext = 1.0 / (2.0 * math.sqrt(2.0))
    print("  U(2)-invariant extremal NHG scaling dimension gamma_{U(2)} = 1 - (4/3)(1-lam^2) q^2:")
    for lam_v in (0.0, 0.5, 1.0):
        qv = 0.005
        def nhg_eqs(z):
            A, B, b = z
            j = J_ext + 1.5 * qv * b - 8.0 * lam_v * b**3
            qeff = qv - 16.0 * lam_v * b**2
            return [
                0.5*B**2 - 2*A*B + 6*B*b**2 + j**2/(2*B) + (3/32)*qeff**2,
                2*B**2 - 2*A*B - j**2/B + 12*B*b**2,
                12*B*b + j*(1.5*qv - 24*lam_v*b**2)/B - 6*lam_v*qeff*b,
            ]
        sol = root(nhg_eqs, [0.25, 0.5, -qv * J_ext / 2.0], tol=1e-13)
        assert sol.success
        A0, B0, b0 = sol.x
        j = J_ext + 1.5*qv*b0 - 8*lam_v*b0**3
        jp = 1.5*qv - 24*lam_v*b0**2
        jpp = -48*lam_v*b0
        qeff, qeffp, qeffpp = qv - 16*lam_v*b0**2, -32*lam_v*b0, -32*lam_v
        wA, wB = -2*B0, B0 - 2*A0 + 6*b0**2 - j**2/(2*B0**2)
        wb = 12*B0*b0 + j*jp/B0 + (3/16)*qeff*qeffp
        wAB, wBB, wBb = -2.0, 1.0 + j**2/(B0**3), 12*b0 - j*jp/(B0**2)
        wbb = 12*B0 + (jp**2 + j*jpp)/B0 + (3/16)*(qeffp**2 + qeff*qeffpp)
        f0 = -2.0 * Mmat[0, 2] / (A0 * wA)
        W_m = np.array([
            [A0*wA, A0*B0*wAB, A0*wA, 0.0],
            [A0*B0*wAB, B0*wB + B0**2*wBB, B0*wB, B0*wBb],
            [A0*wA, B0*wB, 0.0, wb],
            [0.0, B0*wBb, wb, wbb],
        ])
        K_m = np.zeros((4, 4)); K_m[:3, :3] = Minv; K_m[3, 3] = -B0 / 12.0
        gams = sorted([(-1.0 + math.sqrt(1.0 + 4.0 * ev.real)) / 2.0 for ev in np.linalg.eigvals(-f0 * (K_m @ W_m))])
        shift = (gams[0] - 1.0) / (qv**2)
        exp_shift = -(4.0 / 3.0) * (1.0 - lam_v**2)
        print(f"    lam={lam_v:3.1f}: gams={[round(g, 8) for g in gams]}, (gam_0 - 1)/q^2={shift:+.6f} (exact {exp_shift:+.6f})")
        assert abs(shift - exp_shift) < 2e-3
    print("  [SUITE 4 PASSED]\n")


# ==============================================================================
# SUITE 5: Exact O(q^4) Gyromagnetic Ratio g_4(rho_0) & Quintuple Validation
# ==============================================================================
def exact_m4_g4_formula(rho):
    """Our exact closed-form formula for m^4 * g_4(rho_0) at fixed (M, J)."""
    # Note scipy.special.spence(1 - z) = Li_2(z)!
    li2 = float(spence(1.0 - rho))
    ln1mr = math.log(1.0 - rho)
    rat = -2.0/(rho**2) - 13.0/rho - 95.0/3.0 - 67.0*rho/2.0 - 10.0*rho**2 - 19.0*rho**3/6.0
    c_ln = -2.0 * (1.0 - rho) * ((1.0 + rho)**5) / (rho**3)
    c_li2 = 4.0 * ((1.0 + rho)**4) / (rho**2)
    return rat + c_ln * ln1mr + c_li2 * li2


def exact_g4_via_O5_greens_integral(rho):
    """
    Derives the exact symbolic (rat, ln(1-rho), Li_2(rho)) coefficients of m^4 g_4(rho)
    directly from the O(q^5) Green's integral mu_5/J = -(1/2) int_1^inf y_1(x) S_5(x) dx
    using exact Fraction partial-fraction integration (checking exact cancellation of
    ln(R), ln(1+rho), and atan(sqrt(rho))/sqrt(rho))!
    """
    r = Fraction(rho)
    d = build_explicit_nonextremal_O4(r)
    J2 = d["J2"]
    x = RatFunc(Poly({1: 1}))
    B0, V0, P0 = d["B0"], d["V0"], d["P0"]
    B2, V2 = d["B2"], d["V2"]
    B4, V4 = d["B4"], d["V4"]
    beta1, beta3 = d["beta1"], d["beta3"]

    h0p = B0.diff() / B0 - RatFunc(1) / x
    h2 = B2 / B0
    h2p = h2.diff()
    h4 = B4 / B0 + LogRat(-Fraction(1, 2) * h2 * h2)
    h4p = h4.diff(r)
    b1p, b1pp = beta1.diff(), beta1.diff().diff()
    b3p = beta3.diff(r)
    b3pp = b3p.diff(r)

    SP0 = 3 * B0 * B0 - Fraction(3, 2) * x * B0
    SP2 = 6 * B0 * B2 - Fraction(3, 2) * x * B2 + RatFunc(Fraction(3, 16)) + 24 * B0 * J2 * beta1 * beta1
    SP4 = (6 * B0 - Fraction(3, 2) * x) * B4 + LogRat(3 * B2 * B2 + 24 * B2 * J2 * beta1 * beta1) + (48 * B0 * J2 * beta1) * beta3
    Wb2 = J2 * b1p * b1p / B0
    Wb4 = (2 * J2 * b1p / B0) * b3p - LogRat(Wb2 * h2)

    # Equation (b) at O(q^5): V0 b5'' + (-x SP0/3 - V0 h0') b5' - B0^2 b5 = RHS_5
    # where RHS_5 = -[ V2 b3'' + V4 b1'' + (-x SP2/3 + 4 x V0 Wb2 - V2 h0' - V0 h2') b3'
    #                  + (-x SP4/3 + 4 x (V2 Wb2 + V0 Wb4) - V4 h0' - V2 h2' - V0 h4') b1'
    #                  - (3/16) b3 - (2 B0 B2) b3 - (B2^2 + 2 B0 B4) b1 ]!
    RHS5 = -(
        V2 * b3pp + b1pp * V4
        + (-x * SP2 / 3 + 4 * x * V0 * Wb2 - V2 * h0p - V0 * h2p) * b3p
        + (-(x * Fraction(1, 3)) * SP4 + (4 * x * V0) * Wb4 + LogRat(4 * x * V2 * Wb2) - h0p * V4 - LogRat(V2 * h2p) - V0 * h4p) * b1p
        - (Fraction(3, 16) + 2 * B0 * B2) * beta3
        - (2 * B0 * beta1) * B4 - LogRat(B2 * B2 * beta1)
    )
    # Self-adjoint source S_5 = (P0 / (V0 B0)) * RHS5, integrand I_5 = y_1 * S_5 with y_1 = x - r/x
    y1 = RatFunc(Poly({2: 1, 0: -r}), Poly({1: 1}))
    I5 = (y1 * P0 / (V0 * B0)) * RHS5  # LogRat: I5.a0 + I5.a1 * ell + I5.a2 * ell_p

    # Exact definite integral int_1^R I5(x) dx in the 6-element basis:
    #   [1, ln(1-r), Li_2(r), ln(R), ln(1+r), atan(sqrt(r))/sqrt(r)]
    # Helper: exact partial fractions of f(x) whose denominator divides x^a * (x-r)^b * (x^2+r)^c!
    D = Poly({2: 1, 0: r})
    xm = Poly({1: 1, 0: -r})

    def partial_fractions(rf):
        """Decompose rf = sum c_k/x^k + sum d_k/(x-r)^k + sum (e_k + f_k x)/(x^2+r)^k."""
        # Extract powers of x, (x-r), (x^2+r) dividing rf.den
        den = rf.den
        ax = 0
        while den.coeff(0) == 0:
            ax += 1
            den = Poly({k - 1: v for k, v in den.c.items()})
        bx = 0
        while den.eval(r) == 0:
            bx += 1
            den, rem = poly_divmod(den, xm)
            assert rem.is_zero()
        cx = 0
        while True:
            q_d, rem = poly_divmod(den, D)
            if rem.is_zero():
                cx += 1
                den = q_d
            else:
                break
        assert poly_deg(den) == 0, f"Unexpected denominator factor: {den}"
        # Build exact partial fraction basis (also check if polynomial part exists)
        deg_poly = max(-1, poly_deg(rf.num) - poly_deg(rf.den))
        assert deg_poly <= -1, f"Non-vanishing at inf: deg_poly={deg_poly}"
        terms = []
        labels = []
        for k in range(1, ax + 1):
            terms.append(RatFunc(Poly({0: 1}), Poly({k: 1})))
            labels.append(("x", k))
        for k in range(1, bx + 1):
            p = Poly({0: 1})
            for _ in range(k): p = p * xm
            terms.append(RatFunc(Poly({0: 1}), p))
            labels.append(("xm", k))
        for k in range(1, cx + 1):
            p = Poly({0: 1})
            for _ in range(k): p = p * D
            terms.append(RatFunc(Poly({0: 1}), p))
            labels.append(("D0", k))
            terms.append(RatFunc(Poly({1: 1}), p))
            labels.append(("D1", k))
        if not terms:
            return []
        tx = [Fraction(j) for j in range(2, 2 + len(terms) + 3)]
        sol = solve_linear_fraction([[t.eval(xv) for t in terms] for xv in tx],
                                    [rf.eval(xv) for xv in tx])
        # Verify exact identity
        recon = sum((c * t for c, t in zip(sol, terms)), RatFunc(0))
        assert (recon - rf).is_zero()
        return list(zip(labels, sol))

    # Basis vector indices: 0=rat, 1=ln(1-r), 2=Li_2(r), 3=ln(R), 4=ln(1+r), 5=atan(1/sqrt(r))/sqrt(r)
    def zero_v(): return [Fraction(0)] * 6
    def add_v(a, b, s=Fraction(1)): return [a[i] + s * b[i] for i in range(6)]

    # Exact table of int_1^R basis(x) dx (as R -> inf)
    def int_rat_term(lbl, c):
        v = zero_v()
        if c == 0: return v
        kind, k = lbl
        if kind == "x":
            if k == 1: v[3] += c  # ln(R)
            else: v[0] += c / (k - 1)
        elif kind == "xm":
            if k == 1:
                v[3] += c       # ln(R)
                v[1] -= c       # -ln(1 - r)
            else:
                v[0] += c / ((k - 1) * (1 - r)**(k - 1))
        elif kind == "D1":  # x / (x^2 + r)^k
            if k == 1:
                v[3] += c       # ln(R)
                v[4] -= c / 2   # -(1/2) ln(1 + r)
            else:
                v[0] += c / (2 * (k - 1) * (1 + r)**(k - 1))
        elif kind == "D0":  # 1 / (x^2 + r)^k
            # Recurrence: I_k = int_1^inf dx/(x^2+r)^k = [x/(2 r (k-1)(x^2+r)^{k-1})]_1^inf + ((2k-3)/(2 r (k-1))) I_{k-1}
            # Note I_1 = int_1^inf dx/(x^2+r) = atan(sqrt(r))/sqrt(r)!! (since pi/2 - atan(1/sqrt(r)) = atan(sqrt(r))!)
            rat_part = Fraction(0)
            atan_coeff = Fraction(1)
            cur_rat = Fraction(0)
            cur_atan = Fraction(1)
            for m in range(2, k + 1):
                # I_m = -1/(2 r (m-1) (1+r)^{m-1}) + ((2m-3)/(2 r (m-1))) I_{m-1}
                cur_rat = -Fraction(1) / (2 * r * (m - 1) * (1 + r)**(m - 1)) + Fraction(2*m - 3, 2 * (m - 1)) / r * cur_rat
                cur_atan = Fraction(2*m - 3, 2 * (m - 1)) / r * cur_atan
            v[0] += c * cur_rat
            v[5] += c * cur_atan
        return v

    # Exact table of int_1^R basis(x) * ln(1 - r/x) dx (as R -> inf)
    def int_log_term(lbl, c):
        v = zero_v()
        if c == 0: return v
        kind, k = lbl
        # Check what terms appear in I5.a1! Notice ln(1 - r/x) = -r/x + O(1/x^2), so k=1 gives -r/x^2 (convergent!), k=0 gives -r/x (log R)!
        # Let's check exact integrals of x^{-k} * ln(1 - r/x) and (x^2+r)^{-k} * ln(1 - r/x)!
        if kind == "x":
            if k == 1:
                # int_1^inf ln(1 - r/x) / x dx = -Li_2(r)  (set u = r/x: int_0^r ln(1-u)/u du = -Li_2(r)!)
                v[2] -= c
            else:
                # I_k = int_1^inf x^{-k} ln(1 - r/x) dx, k >= 2.
                # Integration by parts: u = ln(1 - r/x), dv = x^{-k} dx => v_ibp = -x^{1-k}/(k-1)
                # [ -x^{1-k}/(k-1) ln(1 - r/x) ]_1^inf + (1/(k-1)) int_1^inf x^{1-k} * r / (x (x - r)) dx
                # = +ln(1-r)/(k-1) + (r/(k-1)) int_1^inf dx / (x^k (x - r))!
                # Use exact partial fractions for r / (x^k (x - r)) = 1/((x-r) r^{k-1}) - sum_{j=1}^k 1/(r^{k-j} x^j)!
                # Wait: check int_1^inf [1/(r^{k-1}(x-r)) - 1/(r^{k-1} x)] dx = -ln(1-r)/r^{k-1},
                # and int_1^inf (-1/(r^{k-j} x^j)) dx = -1/((j-1) r^{k-j}) for j >= 2!
                v[1] += c / (k - 1)
                v[1] += c / (k - 1) * (-Fraction(1) / (r**(k - 1)))
                for j in range(2, k + 1):
                    v[0] += c / (k - 1) * (-Fraction(1) / ((j - 1) * (r**(k - j))))
        elif kind in ("D0", "D1"):
            raise ValueError(f"Unexpected D-pole in I5.a1: {lbl}")
        elif kind == "xm":
            raise ValueError(f"Unexpected (x-r)-pole in I5.a1: {lbl}")
        return v

    # Split I5.a1 into polynomial part, x-poles, and (x^2+r)-poles!
    # The (x^2+r)-part of I5.a1 is an exact rational derivative A_D'(x) (zero atan & zero ln(x^2+r) residues!),
    # so integration by parts reduces int_1^inf A_D'(x) ln(1 - r/x) dx = -A_D(1) ln(1-r) - int_1^inf A_D(x) * r/(x(x-r)) dx!
    q_a1, rem_a1 = poly_divmod(I5.a1.num, I5.a1.den)
    assert poly_deg(q_a1) <= 0, f"High degree in I5.a1: {q_a1}"
    tot = zero_v()
    if not q_a1.is_zero():
        c0 = q_a1.coeff(0)
        tot[0] += c0 * (-r)
        tot[1] += c0 * (-(1 - r))
        tot[3] += c0 * (-r)
    pf_a1 = partial_fractions(RatFunc(rem_a1, I5.a1.den))
    a1_D_part = RatFunc(0)
    for lbl, c in pf_a1:
        if lbl[0] == "x":
            tot = add_v(tot, int_log_term(lbl, c))
        elif lbl[0] in ("D0", "D1"):
            k = lbl[1]
            p = Poly({0: 1})
            for _ in range(k): p = p * D
            a1_D_part = a1_D_part + c * RatFunc(Poly({0 if lbl[0] == "D0" else 1: 1}), p)
        else:
            raise ValueError(f"Unexpected pole in I5.a1: {lbl}")
    extra_rat = RatFunc(0)
    if not a1_D_part.is_zero():
        # Find exact rational antiderivative A_D(x) = sum_{k=1..max_k-1} (a_k + b_k x)/D^k
        # (since a1_D_part has den D^2, A_D has den D; allow up to D^3 for safety!)
        basis_AD = []
        for k in range(1, 4):
            p = Poly({0: 1})
            for _ in range(k): p = p * D
            basis_AD.append(RatFunc(Poly({0: 1}), p))
            basis_AD.append(RatFunc(Poly({1: 1}), p))
        tx_ad = [Fraction(j) for j in range(2, 12)]
        sol_AD = solve_linear_fraction([[b.diff().eval(xv) for b in basis_AD] for xv in tx_ad],
                                       [a1_D_part.eval(xv) for xv in tx_ad])
        AD = sum((c * b for c, b in zip(sol_AD, basis_AD)), RatFunc(0))
        assert (AD.diff() - a1_D_part).is_zero(), "A_D'(x) != a1_D_part!"
        # Boundary term [AD(x) ln(1 - r/x)]_1^inf = 0 - AD(1) ln(1 - r) (since AD(x) = O(1/x) as x -> inf!)
        tot[1] += -AD.eval(1)
        # Remaining rational integral: -int_1^inf AD(x) * r / (x (x - r)) dx
        extra_rat = -AD * RatFunc(Poly({0: r}), Poly({2: 1, 1: -r}))

    for lbl, c in partial_fractions(I5.a0 + extra_rat):
        tot = add_v(tot, int_rat_term(lbl, c))
    # Add ell_p * int_1^R I5.a2(x) dx (only enters v[1] = ln(1-r), check a2 integral is purely rational!)
    v_a2 = zero_v()
    for lbl, c in partial_fractions(I5.a2):
        v_a2 = add_v(v_a2, int_rat_term(lbl, c))
    assert v_a2[1] == 0 and v_a2[2] == 0 and v_a2[3] == 0 and v_a2[4] == 0 and v_a2[5] == 0
    tot[1] += v_a2[0]

    # Exact cancellation of UV log(R), ln(1+r), and atan(sqrt(r))/sqrt(r)!
    assert tot[3] == 0 and tot[4] == 0 and tot[5] == 0, f"Nonzero cancellation residual: {tot[3:]}"

    # mu_5 = -(1/2) * tot
    mu5 = [v * Fraction(-1, 2) for v in tot[:3]]
    # g_4_slice = -3 * (m0 * mu_5 + m2 * mu_3 + m4 * mu_1)
    m0 = 1 + r
    m2 = d["m2"]
    mu1 = -Fraction(1) / (1 + r)
    mu3 = (3 - 2*r + 2*r**2) / (3 * (1 + r)**2 * (1 + 2*r))
    g4_sl = [
        -3 * (m0 * mu5[0] + m2 * mu3 + d["m4_rat"] * mu1),
        -3 * (m0 * mu5[1] + d["m4_ellp"] * mu1),
        -3 * (m0 * mu5[2]),
    ]
    # Shift to fixed (M, J): g4_MJ = g4_sl + (D_x^(-2) g2) * dx2
    # where g2(r) = r(2 - r) / (1 + r)^2, dx2 = -(1 + r + r^2) / ((1 - r)(1 + r)^2)
    u0 = r * (1 + r)
    rho1 = -3 * u0 / (1 + 2 * r)
    rs = Jet2(r, rho1, 0)
    g2_j = Jet2(1, -2, 0) * (rs * (2 - rs) / ((1 + rs) * (1 + rs)))
    dx2 = -(1 + r + r**2) / ((1 - r) * (1 + r)**2)
    g4_MJ = [g4_sl[0] + g2_j.b * dx2, g4_sl[1], g4_sl[2]]
    m4_g4 = [v * (m0**4) for v in g4_MJ]

    # Compare with exact closed-form rational coefficients!
    exp_rat = -Fraction(2) / (r**2) - Fraction(13) / r - Fraction(95, 3) - Fraction(67, 2) * r - 10 * r**2 - Fraction(19, 6) * r**3
    exp_ln = -2 * (1 - r) * (1 + r)**5 / (r**3)
    exp_li2 = 4 * (1 + r)**4 / (r**2)
    assert m4_g4 == [exp_rat, exp_ln, exp_li2], f"m4_g4 mismatch at rho={r}: {m4_g4}"
    return m4_g4


def chebyshev_lobatto(N):
    """Chebyshev-Lobatto grid z in [0, 1] (z=0 is infinity, z=1 is horizon) and diff matrix Dz."""
    k = np.arange(N + 1)
    t = np.cos(math.pi * k / N)  # +1 .. -1
    c = np.ones(N + 1); c[0] = 2.0; c[-1] = 2.0
    c = c * ((-1.0) ** k)
    X = np.tile(t, (N + 1, 1)).T
    dX = X - X.T
    Dt = (np.outer(c, 1.0 / c)) / (dX + np.eye(N + 1))
    Dt = Dt - np.diag(np.sum(Dt, axis=1))
    # Map t in [-1, 1] -> z = (1 - t)/2 in [0, 1] (z[0]=0, z[N]=1)
    z = 0.5 * (1.0 - t)
    Dz = -2.0 * Dt
    return z, Dz


def solve_nonlinear_spectral(J_val, q_val, N=36, alpha_stretch=0.0, init_guess=None):
    """
    Full nonlinear Chebyshev-Lobatto spectral collocation solver for the U(2)-symmetric
    5D pure Einstein-Maxwell equations (h), (b), (U) on compactified z = x_+/x in [0, 1]
    (x_+ = 1 fixed!).
    Variables:
      eta(z) = h(z) / z^2  (since h = ln(4 B / x) = O(z^2) as z -> 0),
      W(z)   = 16 z^4 V(z) / (1 - z)  (since V = (x^2 + ...)(x - 1)(x - ...)/16 => 16 z^4 V/(1-z) = 1 + O(z)!),
      beta(z) = b(z) / (q * z)  (since b = O(q z) as z -> 0, with q > 0)!
    When alpha_stretch > 0, clusters grid points near horizon z = 1 via
      z(s) = 1 - sinh(alpha * (1 - s)) / sinh(alpha), s in [0, 1].
    """
    s, Ds = chebyshev_lobatto(N)
    if alpha_stretch > 0.0:
        sh = math.sinh(alpha_stretch)
        z = 1.0 - np.sinh(alpha_stretch * (1.0 - s)) / sh
        dz_ds = alpha_stretch * np.cosh(alpha_stretch * (1.0 - s)) / sh
        Dz = np.diag(1.0 / dz_ds) @ Ds
    else:
        z = s
        Dz = Ds
    D2 = Dz @ Dz

    # Unknown vector Y = [eta(0..N), W(1..N), beta(0..N)] (note W(0) = 1 fixed by asymptotic flatness!)
    # Total unknowns: (N+1) + N + (N+1) = 3N + 2.
    def unpack(Y):
        eta = Y[:N + 1]
        W = np.empty(N + 1); W[0] = 1.0; W[1:] = Y[N + 1:2*N + 1]
        beta = Y[2*N + 1:]
        return eta, W, beta

    def residual(Y):
        eta, W, beta = unpack(Y)
        etap, etapp = Dz @ eta, D2 @ eta
        Wp = Dz @ W
        betap, betapp = Dz @ beta, D2 @ beta

        res_h = np.zeros(N + 1)
        res_W = np.zeros(N)
        res_b = np.zeros(N + 1)

        # Exact analytic O(z) limit at z = 0 (infinity):
        # W(0) = 1, W'(0) = -v1 (where V = (x^4 - m x^3 + ...)/16 => 16 z^4 V = 1 - m z + ... => W = (1 - m z + ...)/(1-z) => W'(0) = 1 - m!)
        # Wait: let v1 = W'(0) - 1 = -m!
        v1 = Wp[0] - 1.0
        # Let's check exact O(z^0) limits of (h), (b) at z = 0:
        # h = z^2 eta, h' = d/dx = -z^2 d/dz => x h' = -z d/dz(z^2 eta) = -2 z^2 eta - z^3 etap.
        # In (h): (1/16 z^4)(1-z)W * (z^4 d^2h/dz^2 + 2 z^3 dh/dz) + ...
        # At z -> 0, divide (h) by z^2:
        #   In (h): V = (1/16 z^4)(1 + v1 z + ...), h = z^2 eta, dh/dx = -2 z^3 eta - z^4 etap, d^2h/dx^2 = 6 z^4 eta + 6 z^5 etap + z^6 etapp!
        #   V h'' = (1/16)(6 eta + 6 z etap + 6 v1 z eta + ...),
        #   V/x - x S_P/3 = x^2 (2x - m)/16 = (1/(16 z^3))(2 + v1 z + ...), times h' = -(1/16)(4 eta + 2 z etap + 2 v1 z eta + ...),
        #   S_h = (x^2/8)(e^{2h}-e^h) - j^2/B + 12 B b^2 = (1/8) eta + (3/16) z^2 eta^2 + ... - 4 J^2 z + O(z^2)!
        #   Check O(z^0): (6/16 - 4/16 - 1/8) eta = 0 IDENTICALLY!!
        #   Check O(z^1) of (h): (6 etap + 6 v1 eta - 2 etap - 2 v1 eta)/16 - (-4 J^2) = (etap + v1 eta)/4 + 4 J^2 = 0!!
        #   Wait: check on vacuum MP (eta = rho + O(z^2), etap(0)=0, v1 = -(1+rho)):
        #     (0 - (1+rho) rho)/4 + 4 * rho(1+rho)/16 = 0!! EXACT!!
        res_h[0] = 0.25 * (etap[0] + v1 * eta[0]) + 4.0 * J_val**2

        # Check O(z^1) limit of (b) at z = 0 (divided by q):
        #   b = q z beta, b' = -q z^2 (beta + z betap), b'' = q z^3 (2 beta + 4 z betap + z^2 betapp).
        #   V b'' = (q / (16 z))(1 + v1 z)(2 beta + 4 z betap) = (q/16)[ 2 beta/z + (4 betap + 2 v1 beta) ]
        #   (-x S_P/3) b' = (1/(16 z^3))(1 + O(z^2)) * (-q z^2 (beta + z betap)) = (q/16)[ -beta/z - betap ]
        #   -B^2 b = -(1/(16 z^2)) (q z beta) = (q/16)[ -beta/z ]
        #   RHS (q/8) J -> O(z^0)!
        #   Check O(z^-1): (2 - 1 - 1) beta = 0 IDENTICALLY!
        #   Check O(z^0): (q/16) [ 3 betap + 2 v1 beta ] - (q/8) J = 0 => (3/16) betap + (1/8) v1 beta - (1/8) J = 0!!
        #   Check on MP+O(q^1): beta = -J/(1+rho) (const!), betap = 0, v1 = -(1+rho):
        #     (1/8)(-(1+rho))(-J/(1+rho)) - (1/8) J = 0!! EXACT!!
        res_b[0] = 0.1875 * betap[0] + 0.125 * v1 * beta[0] - 0.125 * J_val

        # Interior & horizon points z[1..N]:
        # Careful: evaluate directly using expm1(h) to avoid catastrophic cancellation at small z!
        zi = z[1:]
        etai, etapi, etappi = eta[1:], etap[1:], etapp[1:]
        Wi, Wpi = W[1:], Wp[1:]
        betai, betapi, betappi = beta[1:], betap[1:], betapp[1:]

        hi = zi**2 * etai
        eh_m1 = np.expm1(hi)           # e^h - 1
        eh = 1.0 + eh_m1
        # d/dx = -z^2 d/dz
        hp_z = 2.0 * zi * etai + zi**2 * etapi          # dh/dz
        hpp_z = 2.0 * etai + 4.0 * zi * etapi + zi**2 * etappi
        hx_ = -zi**2 * hp_z                              # dh/dx
        hxx_ = zi**4 * hpp_z + 2.0 * zi**3 * hp_z        # d^2h/dx^2

        bp_z = betai + zi * betapi                       # d(b/q)/dz
        bpp_z = 2.0 * betapi + zi * betappi
        bx_ = -q_val * zi**2 * bp_z
        bxx_ = q_val * (zi**4 * bpp_z + 2.0 * zi**3 * bp_z)

        bi = q_val * zi * betai
        Bi = eh / (4.0 * zi)
        Vi = (1.0 - zi) * Wi / (16.0 * zi**4)
        ji = J_val + 1.5 * q_val * bi

        # S_h = (1/(8 z^2)) e^h (e^h - 1) - j^2/B + 12 B b^2
        Shi = (eh * eh_m1) / (8.0 * zi**2) - (ji**2) / Bi + 12.0 * Bi * bi**2
        # S_P = (3/16)[ (e^{2h} - 2 e^h)/z^2 + q^2 + 32 e^h b^2 / z ]
        # Note e^{2h} - 2 e^h = (e^h - 1)^2 - 1!
        SPi = (3.0 / 16.0) * ((eh_m1**2 - 1.0) / (zi**2) + q_val**2 + 32.0 * eh * bi**2 / zi)
        # w = -(1/(16 z^2))(2 e^h - 0.5 e^{2h}) + j^2/(2 B) + 3 q^2/32 + 6 B b^2
        # Note 2 e^h - 0.5 e^{2h} = 1.5 + eh_m1 - 0.5 eh_m1^2!
        wi = -(1.5 + eh_m1 - 0.5 * eh_m1**2) / (16.0 * zi**2) + (ji**2) / (2.0 * Bi) + (3.0 / 32.0) * q_val**2 + 6.0 * Bi * bi**2

        Wb = (bx_**2) / Bi
        # Scale (h) by z^2, (b) by z^1 / q, (U) by z^3 so all residuals are O(1)!
        res_h[1:] = zi**2 * (Vi * hxx_ + (Vi * zi - SPi / (3.0 * zi) + 4.0 * Vi * Wb / zi) * hx_ - Shi + 12.0 * Vi * Wb)
        Rb = (q_val / 8.0) * ji + Bi**2 * bi
        res_b[1:] = (zi / q_val) * (Vi * bxx_ + (-SPi / (3.0 * zi) + 4.0 * Vi * Wb / zi - Vi * hx_) * bx_ - Rb)

        # Equation (U): U = V g^2 / x^2 = z^2 V g^2, g = (3 + x h')/2 = (3 - z hp_z)/2!
        # U' = -z^2 dU/dz = (U/g)[hx_ + 3 z/2 - 6 Wb/z] - z g w
        # Note U = (1-z) W g^2 / (16 z^2), so dU/dz = d/dz[(1-z) W g^2 / (16 z^2)]
        # Expand dU/dz analytically via Wp, g, gp_z!
        gi = 0.5 * (3.0 - zi * hp_z)
        gp_z = -0.5 * (hp_z + zi * hpp_z)
        # d/dz[ (1-z) W g^2 / (16 z^2) ] = [ (-W + (1-z)Wp) g^2 / z^2 + (1-z)W (2 g gp_z / z^2 - 2 g^2 / z^3) ] / 16
        dU_dz = ((-Wi + (1.0 - zi) * Wpi) * gi**2 + (1.0 - zi) * Wi * (2.0 * gi * gp_z - 2.0 * gi**2 / zi)) / (16.0 * zi**2)
        Ux_ = -zi**2 * dU_dz
        Ui_over_g = (1.0 - zi) * Wi * gi / (16.0 * zi**2)
        res_W[:] = zi * (Ux_ - Ui_over_g * (hx_ + 1.5 * zi - 6.0 * Wb / zi) + zi * gi * wi)

        return np.concatenate([res_h, res_W, res_b])

    # Initial guess: exact equal-spin Myers-Perry with rho_mp*(1+rho_mp) = 16 J^2!
    if init_guess is None:
        rho_mp = 0.5 * (-1.0 + math.sqrt(1.0 + 64.0 * J_val**2))
        eta0 = np.log1p(rho_mp * z**2) / np.where(z > 0, z**2, 1.0)
        eta0[0] = rho_mp
        W0 = (1.0 + rho_mp * z**2) * (1.0 - rho_mp * z)
        beta0 = np.full(N + 1, -J_val / (1.0 + rho_mp))
        Y = np.concatenate([eta0, W0[1:], beta0])
    else:
        Y = init_guess.copy()

    # Newton-Raphson with finite-difference Jacobian (fast: 3N+2 ~ 110!)
    nvar = len(Y)
    for it in range(15):
        F0 = residual(Y)
        normF = float(np.max(np.abs(F0)))
        if normF < 1e-13:
            break
        Jmat = np.zeros((nvar, nvar))
        for k in range(nvar):
            h_fd = 1e-7 * max(1.0, abs(Y[k]))
            Yp = Y.copy(); Yp[k] += h_fd
            Jmat[:, k] = (residual(Yp) - F0) / h_fd
        dY = np.linalg.solve(Jmat, -F0)
        # Simple backtracking if step grows residual
        step = 1.0
        while step > 1e-3:
            if float(np.max(np.abs(residual(Y + step * dY)))) < normF or normF < 1e-10:
                break
            step *= 0.5
        Y = Y + step * dY

    F_fin = float(np.max(np.abs(residual(Y))))
    assert F_fin < 1e-12, f"Spectral solver failed to converge: res={F_fin}"
    eta, W, beta = unpack(Y)
    Wp = Dz @ W
    m_val = 1.0 - float(Wp[0])
    mu_val = float(beta[0]) / J_val  # since b = q z beta => b/(q J) = (beta[0]/J)/x + ...
    g_val = -3.0 * m_val * mu_val
    return {"z": z, "Dz": Dz, "eta": eta, "W": W, "beta": beta, "Y": Y,
            "m": m_val, "g": g_val, "W_hor": float(W[-1]), "res": F_fin}


def chebyshev_perturbative_g4(rho_f, N=44):
    """
    Independent direct perturbative Chebyshev-Lobatto ODE solver using truncated q^2-jet
    arithmetic (a0 + a1*eps + a2*eps^2, eps = q^2) directly on the nonlinear ODEs (h), (U), (b)!
    Zero small-q cancellation and zero analytic O(q^3)/O(q^4) formula input: computes g_2 and g_4
    at fixed (M, J) to ~11-13 digits in < 0.05 s per rho_0!
    """
    z, Dz = chebyshev_lobatto(N)
    D2 = Dz @ Dz
    J_val = math.sqrt(rho_f * (1.0 + rho_f)) / 4.0

    # Truncated series a0 + a1*eps + a2*eps^2 over numpy arrays (or scalars)
    class J3:
        __slots__ = ("c0", "c1", "c2")
        def __init__(self, c0, c1=0.0, c2=0.0):
            self.c0, self.c1, self.c2 = c0, c1, c2
        def __add__(self, o):
            if isinstance(o, J3): return J3(self.c0 + o.c0, self.c1 + o.c1, self.c2 + o.c2)
            return J3(self.c0 + o, self.c1, self.c2)
        def __radd__(self, o): return self + o
        def __neg__(self): return J3(-self.c0, -self.c1, -self.c2)
        def __sub__(self, o):
            if isinstance(o, J3): return J3(self.c0 - o.c0, self.c1 - o.c1, self.c2 - o.c2)
            return J3(self.c0 - o, self.c1, self.c2)
        def __rsub__(self, o): return J3(o - self.c0, -self.c1, -self.c2)
        def __mul__(self, o):
            if isinstance(o, J3):
                return J3(self.c0 * o.c0,
                          self.c0 * o.c1 + self.c1 * o.c0,
                          self.c0 * o.c2 + self.c1 * o.c1 + self.c2 * o.c0)
            return J3(self.c0 * o, self.c1 * o, self.c2 * o)
        def __rmul__(self, o): return self * o
        def __truediv__(self, o):
            if isinstance(o, J3):
                r0 = self.c0 / o.c0
                r1 = (self.c1 - r0 * o.c1) / o.c0
                r2 = (self.c2 - r1 * o.c1 - r0 * o.c2) / o.c0
                return J3(r0, r1, r2)
            return J3(self.c0 / o, self.c1 / o, self.c2 / o)
        def shift_eps(self):
            return J3(0.0 * self.c0, self.c0, self.c1)
        def expm1(self):
            e0 = np.exp(self.c0)
            return J3(np.expm1(self.c0), e0 * self.c1, e0 * (self.c2 + 0.5 * self.c1 * self.c1))

    def j_matmul(M, j):
        return J3(M @ j.c0, M @ j.c1, M @ j.c2)

    def j_slice(j, s):
        return J3(j.c0[s], j.c1[s], j.c2[s])

    def eval_jets(eta, W, beta):
        etap, etapp = j_matmul(Dz, eta), j_matmul(D2, eta)
        Wp = j_matmul(Dz, W)
        betap, betapp = j_matmul(Dz, beta), j_matmul(D2, beta)

        v1 = J3(Wp.c0[0] - 1.0, Wp.c1[0], Wp.c2[0])
        # z = 0 boundary conditions:
        rh0 = 0.25 * (j_slice(etap, 0) + v1 * j_slice(eta, 0)) + 4.0 * J_val**2
        rb0 = 0.1875 * j_slice(betap, 0) + 0.125 * v1 * j_slice(beta, 0) - 0.125 * J_val

        zi = z[1:]
        etai, etapi, etappi = j_slice(eta, slice(1, None)), j_slice(etap, slice(1, None)), j_slice(etapp, slice(1, None))
        Wi, Wpi = j_slice(W, slice(1, None)), j_slice(Wp, slice(1, None))
        betai, betapi, betappi = j_slice(beta, slice(1, None)), j_slice(betap, slice(1, None)), j_slice(betapp, slice(1, None))

        hi = etai * (zi**2)
        eh_m1 = hi.expm1()
        eh = eh_m1 + 1.0
        hp_z = etai * (2.0 * zi) + etapi * (zi**2)
        hpp_z = etai * 2.0 + etapi * (4.0 * zi) + etappi * (zi**2)
        hx_ = hp_z * (-zi**2)
        hxx_ = hpp_z * (zi**4) + hp_z * (2.0 * zi**3)

        bp_z = betai + betapi * zi
        bpp_z = betapi * 2.0 + betappi * zi
        bx_q = bp_z * (-zi**2)  # b'/q
        bxx_q = bpp_z * (zi**4) + bp_z * (2.0 * zi**3)  # b''/q
        bi_q = betai * zi  # b/q

        Bi = eh / (4.0 * zi)
        Vi = Wi * ((1.0 - zi) / (16.0 * zi**4))
        # j = J + (3/2) eps * (b/q)
        ji = J_val + (bi_q * 1.5).shift_eps()
        # b^2 = eps * (b/q)^2,  q^2 = eps,  Wb = eps * (b'/q)^2 / B
        bi2 = (bi_q * bi_q).shift_eps()
        Wb = ((bx_q * bx_q) / Bi).shift_eps()
        eps_j = J3(np.zeros_like(zi), np.ones_like(zi), np.zeros_like(zi))

        Shi = (eh * eh_m1) / (8.0 * zi**2) - (ji * ji) / Bi + (Bi * bi2) * 12.0
        SPi = ((eh_m1 * eh_m1 - 1.0) / (zi**2) + eps_j + (eh * bi2) * (32.0 / zi)) * (3.0 / 16.0)
        wi = -(1.5 + eh_m1 - eh_m1 * eh_m1 * 0.5) / (16.0 * zi**2) + (ji * ji) / (Bi * 2.0) + eps_j * (3.0 / 32.0) + (Bi * bi2) * 6.0

        rh_i = (Vi * hxx_ + (Vi * zi - SPi / (3.0 * zi) + (Vi * Wb) * (4.0 / zi)) * hx_ - Shi + (Vi * Wb) * 12.0) * (zi**2)
        # Rb/q = (1/8) j + B^2 (b/q)
        Rb_q = ji * 0.125 + Bi * Bi * bi_q
        rb_i = (Vi * bxx_q + (-SPi / (3.0 * zi) + (Vi * Wb) * (4.0 / zi) - Vi * hx_) * bx_q - Rb_q) * zi

        gi = (3.0 - hp_z * zi) * 0.5
        gp_z = -(hp_z + hpp_z * zi) * 0.5
        dU_dz = ((-Wi + Wpi * (1.0 - zi)) * (gi * gi) + (Wi * (1.0 - zi)) * (gi * gp_z * 2.0 - (gi * gi) * (2.0 / zi))) / (16.0 * zi**2)
        Ux_ = dU_dz * (-zi**2)
        Ui_over_g = (Wi * gi) * ((1.0 - zi) / (16.0 * zi**2))
        rW_i = (Ux_ - Ui_over_g * (hx_ + 1.5 * zi - Wb * (6.0 / zi)) + (gi * wi) * zi) * zi

        def cat(r0, ri):
            return J3(np.concatenate([[r0.c0], ri.c0]), np.concatenate([[r0.c1], ri.c1]), np.concatenate([[r0.c2], ri.c2]))

        return cat(rh0, rh_i), rW_i, cat(rb0, rb_i)

    # Background exact MP
    eta0 = np.log1p(rho_f * z**2) / np.where(z > 0, z**2, 1.0)
    eta0[0] = rho_f
    W0 = (1.0 + rho_f * z**2) * (1.0 - rho_f * z)
    zeros = np.zeros(N + 1)

    # Build linear operators L_odd (for beta_k) and L_even (for (eta_k, W_k)) via exact unit perturbations!
    # Note: linearizing around (eta0, W0, 0) at c0-level gives L_odd and L_even directly with ZERO FD error!
    # Wait: beta_k appears linearly in rb.c0 when we set beta = J3(e_j, 0, 0) (minus rb(beta=0))!
    _, _, rb_zero = eval_jets(J3(eta0, zeros, zeros), J3(W0, zeros, zeros), J3(zeros, zeros, zeros))
    L_odd = np.zeros((N + 1, N + 1))
    for j in range(N + 1):
        ej = np.zeros(N + 1); ej[j] = 1.0
        _, _, rb_e = eval_jets(J3(eta0, zeros, zeros), J3(W0, zeros, zeros), J3(ej, zeros, zeros))
        L_odd[:, j] = rb_e.c0 - rb_zero.c0

    # Solve O(q^1): L_odd @ beta1 = -rb_zero.c0
    beta1 = np.linalg.solve(L_odd, -rb_zero.c0)

    # Build L_even (size (2N+1) x (2N+1)) at c1-level (exact linear operator on (eta1, W1[1:]) with beta=0!):
    rh_z1, rW_z1, _ = eval_jets(J3(eta0, zeros, zeros), J3(W0, zeros, zeros), J3(zeros, zeros, zeros))
    n_even = 2 * N + 1
    L_even = np.zeros((n_even, n_even))
    for j in range(N + 1):
        ej = np.zeros(N + 1); ej[j] = 1.0
        rh_e, rW_e, _ = eval_jets(J3(eta0, ej, zeros), J3(W0, zeros, zeros), J3(zeros, zeros, zeros))
        L_even[:N + 1, j] = rh_e.c1 - rh_z1.c1
        L_even[N + 1:, j] = rW_e.c1 - rW_z1.c1
    for j in range(N):
        ej = np.zeros(N + 1); ej[j + 1] = 1.0
        rh_e, rW_e, _ = eval_jets(J3(eta0, zeros, zeros), J3(W0, ej, zeros), J3(zeros, zeros, zeros))
        L_even[:N + 1, N + 1 + j] = rh_e.c1 - rh_z1.c1
        L_even[N + 1:, N + 1 + j] = rW_e.c1 - rW_z1.c1

    # Solve O(q^2): source from (eta0, W0, beta1) at c1-level
    rh_s2, rW_s2, _ = eval_jets(J3(eta0, zeros, zeros), J3(W0, zeros, zeros), J3(beta1, zeros, zeros))
    sol2 = np.linalg.solve(L_even, -np.concatenate([rh_s2.c1, rW_s2.c1]))
    eta2 = sol2[:N + 1]
    W2 = np.concatenate([[0.0], sol2[N + 1:]])

    # Solve O(q^3): source for beta3 at c1-level
    _, _, rb_s3 = eval_jets(J3(eta0, eta2, zeros), J3(W0, W2, zeros), J3(beta1, zeros, zeros))
    beta3 = np.linalg.solve(L_odd, -rb_s3.c1)

    # Solve O(q^4): source for (eta4, W4) at c2-level
    rh_s4, rW_s4, _ = eval_jets(J3(eta0, eta2, zeros), J3(W0, W2, zeros), J3(beta1, beta3, zeros))
    sol4 = np.linalg.solve(L_even, -np.concatenate([rh_s4.c2, rW_s4.c2]))
    eta4 = sol4[:N + 1]
    W4 = np.concatenate([[0.0], sol4[N + 1:]])

    # Solve O(q^5): source for beta5 at c2-level
    _, _, rb_s5 = eval_jets(J3(eta0, eta2, eta4), J3(W0, W2, W4), J3(beta1, beta3, zeros))
    beta5 = np.linalg.solve(L_odd, -rb_s5.c2)

    # Extract m0, m2, m4 and mu1, mu3, mu5 on fixed (x_+=1, J) slice:
    m0 = 1.0 - float((Dz @ W0)[0])
    m2 = -float((Dz @ W2)[0])
    m4 = -float((Dz @ W4)[0])
    mu1, mu3, mu5 = float(beta1[0]) / J_val, float(beta3[0]) / J_val, float(beta5[0]) / J_val
    g2_sl = -3.0 * (m0 * mu3 + m2 * mu1)
    g4_sl = -3.0 * (m0 * mu5 + m2 * mu3 + m4 * mu1)

    # Shift g4_sl to fixed (M, J): g4_MJ = g4_sl + (D_x^(-2) g2) * dx2
    # Compute D_x^(-2) g2 analytically from g2(r) = r(2-r)/(1+r)^2!
    r = rho_f
    rho1 = -3.0 * r * (1.0 + r) / (1.0 + 2.0 * r)
    g2_val = r * (2.0 - r) / ((1.0 + r)**2)
    dg2_dr = 2.0 * (1.0 - 2.0 * r) / ((1.0 + r)**3)
    Dx_g2 = -2.0 * g2_val + rho1 * dg2_dr
    dx2 = -(1.0 + r + r**2) / ((1.0 - r) * (1.0 + r)**2)
    g4_MJ = g4_sl + Dx_g2 * dx2
    return g2_sl, g4_MJ


def slow_rotation_rnt_g_check():
    """
    Independent slow-rotation RNT O(J^3) Heun solver checking that
      g = 3 + alpha^2 (32 u - (416/9) u^2 + O(u^3))
    matches our rho_0 -> 0+ expansion of g_2(rho_0) and g_4(rho_0)!
    From #8532 eqs (0.1)-(0.2), (2.7)-(2.8): b_3 = y_1 ln(1-u/x) + 32q/(3x^2) + c_1/x - (1024 q^3/(3s)) g_*(x),
    where L_0 g_* = 1/x^4, g_*(inf)=0, g_* regular at x_+=1.
    Solve L_0 g_* = 1/x^4 via Chebyshev-Lobatto collocation on z = 1/x in [0, 1] and extract g_* ~ d_*/x as x -> inf!
    """
    N = 40
    z, Dz = chebyshev_lobatto(N)
    D2 = Dz @ Dz
    us = [1e-4, 2e-4, 3e-4, 4e-4]
    # Also remember how alpha relates to rho_0:
    # On RNT (x_+ = 1, x_- = u = q^2, s = 1+u, J = alpha s):
    # At fixed (M, J, Q): m = s = 1+u, 16 J^2 = 16 alpha^2 s^2 = m * rho_0 * x_{+,MP}^2?
    # Better: express rho_0 of vacuum MP with same (m = 1+u, J = alpha(1+u))!
    # Vacuum MP has x_+ + x_- = m, x_+ x_- = 16 J^2 / m = 16 alpha^2 m
    # => rho_0 / (1 + rho_0)^2 = 16 J^2 / m^3 = 16 alpha^2 / m = 16 alpha^2 / (1 + u)
    # => rho_0 = 16 alpha^2 / (1 + u) + O(alpha^4)!!
    # Now plug rho_0 = 16 alpha^2 / (1 + u) and q^2/m^2 = u/(1+u)^2 into our formula for g(M, J, Q):
    #   g = 3 + (q^2/m^2) rho_0 (2 - rho_0) + (q^4/m^4) [ (28/9) rho_0 + O(rho_0^2) ] + O(q^6)
    #   Coeff of alpha^2 in g:
    #     (u/(1+u)^2) * (32/(1+u)) + (u^2/(1+u)^4) * (28/9) * (16/(1+u)) + O(u^3)
    #     = 32 u (1 - 3 u) + (448/9) u^2 + O(u^3)
    #     = 32 u + (-96 + 448/9) u^2 + O(u^3) = 32 u - (416/9) u^2 + O(u^3)!!
    # Now compute the EXACT coeff of alpha^2 in g(u) DIRECTLY from b_3 (eqs (0.1)-(2.8) of #8532)!
    # Recall g = -3 m(alpha) * (b_coeff_{1/x}) / (q J):
    #   At O(alpha^0): b_1 = -q/x, J = alpha s => b_1 / (q J) = -1/(alpha s x) => g_0 = -3 s (-1/s) = 3!
    #   At O(alpha^2): b_3 = ( -64/q + 32(s^2+8q^2)/(3 q s x) ) ln(1 - u/x) + 32q/(3 x^2) + c_1/x - (1024 q^3/(3s)) g_*(x),
    #   AND m_2 (from V_2 / P_2 eq (2.6) of #8532, keeping x_+=1 fixed!):
    #   Wait: from #8532 eq (2.5): C_1 = [2(1-u)^2 ln(1-u) - u - 3 u^2]/(3 u),
    #   and P = (Delta/4)(1 + alpha^2 P_2) -> at x -> inf, P_2 = (16/(3 u)) [2 (1-u)^2 ln(1-u) - (3u + 5u^2)] - 0 + ... wait:
    #   Check #8532 eq (2.6) line 351:
    #     P_2 = { 16 [ 2 l_p (1-u)^2 x^2 - (3u + 5u^2) x^2 + ... ] / x - 32 (s x^2 - ...) (-u/x - ...) } / (3 u Delta)
    #   Wait: coefficient of x^1 in P_2 * (Delta/4) = (1/4) * coeff(x^1 in P_2 * Delta)
    #     = (1/(12 u)) * { 16 [ 2 l_p (1-u)^2 - 3 u - 5 u^2 ] + 32 s u }
    #     Wait: -m_2 = 4 * coeff(x^1 in P_2*Delta/4) = (1/(3u)) * { 32 l_p (1-u)^2 - 16(3u + 5u^2) + 32 u(1+u) }
    #               = (32 l_p (1-u)^2 - 16 u - 48 u^2) / (3 u) = 16 C_1!!
    #   YES! m_2 = -16 C_1! (Check at u -> 0: C_1 -> -2, so m_2 -> +32? Wait: l_p = -u - u^2/2 - u^3/3:
    #     2(1-2u+u^2)(-u - u^2/2 - u^3/3) - u - 3u^2 = (-2u + 3u^2 + (1/3)u^3) - u - 3u^2 = -3u + (1/3)u^3 -> C_1 = -1 + u^2/9!
    #     So m_2 = -16 C_1 -> +16 (at J = alpha, MP has m = 1 + 16 J^2 = 1 + 16 alpha^2)!! EXACT!!)
    #   Now extract coeff of 1/x in b_3:
    #     (-64/q) * (-u/x) + c_1/x - (1024 q^3/(3s)) (g_star_1 / x) = (64 q + c_1 - (1024 q^3/(3s)) g_star_1) / x!
    #   where c_1 = -(16 q / s^2) [ s C_1 + 4 + 14 u + 2 u^2 ] (from #8532 line 380)!
    #   Therefore g_alpha2 = -3 * [ s * (64 q + c_1 - (1024 q^3/(3s)) g_star_1)/(q s) + m_2 * (-1/s) ]
    #                      = -3 * [ 64 + c_1/q - (1024 u/(3s)) g_star_1 + 16 C_1 / s ]!!
    #   WAIT A SECOND!! Notice C_1 CANCELS IDENTICALLY!!
    #     c_1/q + 16 C_1/s = -(16/s^2)(s C_1 + 4 + 14u + 2u^2) + 16 C_1/s = -(16/s^2)(4 + 14u + 2u^2)!!
    #   SO:
    #     g_alpha2(u) = -3 * [ 64 - 16(4 + 14u + 2u^2)/(1+u)^2 - (1024 u / (3(1+u))) g_star_1(u) ]!!
    g_a2_vals = []
    for u in us:
        s = 1.0 + u
        # Solve L_0 g_* = 1/x^4 on z = 1/x in [0, 1] with g_*(z) = z * phi(z):
        # L_0 y = ((Delta/x) y')' - (1/x + 3u/x^3) y = z^4.
        # Since d/dx = -z^2 d/dz, ((1-z)(1-uz)/z * (-z^2) y_z) = -(1-z)(1-uz) z y_z,
        # L_0 y = z^2 d/dz[ (1-z)(1-uz) z y_z ] - (z + 3 u z^3) y = z^4.
        # Set y = z * phi(z) -> y_z = phi + z phip, z y_z = z phi + z^2 phip:
        # Divide by z^3!
        # Let A(z) = (1-z)(1-uz) = 1 - s z + u z^2, A'(z) = -s + 2 u z.
        # d/dz[ A (z phi + z^2 phip) ] = A' (z phi + z^2 phip) + A (phi + 3 z phip + z^2 phipp).
        # Multiply by z^2 and subtract (z + 3 u z^3)(z phi) = z^2(1 + 3 u z^2) phi:
        # Coeff of z^2: (A - 1) phi = (-s z + u z^2) phi -> DIVISIBLE BY z!!
        # Divide entire equation by z^3:
        #   z A phipp + (3 A + z A') phip + (A' + (A - 1)/z - 3 u z) phi = z!!
        # Check at z = 0: A(0) = 1, A'(0) = -s, (A-1)/z = -s + u z -> 3 phip(0) - 2 s phi(0) = 0!
        # Check at z = 1: A(1) = 0, A'(1) = u - 1 -> (u - 1) phip(1) + (u - 1 - 1 - 3 u) phi(1) = 1!
        # Wait: A(1) = 0, so at z=1 the regularity BC IS the ODE itself!!
        A = (1.0 - z) * (1.0 - u * z)
        Ap = -s + 2.0 * u * z
        Am1_over_z = -s + u * z
        Lmat = np.diag(z * A) @ D2 + np.diag(3.0 * A + z * Ap) @ Dz + np.diag(Ap + Am1_over_z - 3.0 * u * z)
        phi = np.linalg.solve(Lmat, z)
        g_star_1 = float(phi[0])
        g_a2 = -3.0 * (64.0 - 16.0 * (4.0 + 14.0*u + 2.0*u**2) / (s**2) - (1024.0 * u / (3.0 * s)) * g_star_1)
        g_a2_vals.append(g_a2)
    # Fit g_a2(u) = c0 + c1 u + c2 u^2 + c3 u^3 (analytic in u at u=0 since x_-=u < 1 is inside horizon!)
    M = np.array([[1.0, u, u**2, u**3] for u in us])
    c = np.linalg.solve(M, np.array(g_a2_vals))
    return c


def direct_extremal_g4_check():
    """
    Direct exact extremal (rho = 1) calculation of g_{4,ext} and horizon-clustered
    sinh-stretched nonlinear Chebyshev spectral verification!
    """
    # Exact extremal formulas:
    # From non-extremal m^4 g_4(rho_0) as rho_0 -> 1-:
    #   lim_{rho->1-} m^4 g_4(rho) = -2 - 13 - 95/3 - 67/2 - 10 - 19/6 + 64 * (pi^2/6) = -280/3 + 32 pi^2/3!
    # Shifting M along extremal curve M_ext = m_0 + q^2/m_0 + O(q^4) at fixed J:
    #   On MP near rho=1: dm/d(rho)|_J = 0 (first order!), wait: m_0 = 2, J = 1/(2 sqrt 2),
    #   and along the extremal curve q -> m_ext(q), m^4 g_4 gets shifted by d(m_0^2 g_2)/dM|_J * delta_M_ext?
    #   Let's check directly from g_slice(q) at fixed J and extremal horizon!
    #   Recall g_2(rho) = rho(2 - rho)/(1+rho)^2; at rho = 1, g_2(1) = 1/4, and dg_2/drho(1) = 0!
    #   Wait: WHY is there a shift of -14 between lim_{rho->1-} m^4 g_4(rho) = (32 pi^2 - 280)/3 and m_0^4 g_{4,ext} = (32 pi^2 - 322)/3?!
    #   CHECK: g_2(M, J) = rho_0(2 - rho_0)/m^2 = (1 - (1 - rho_0)^2) / m^2!
    #   On vacuum MP at fixed J = 1/(2 sqrt 2): (1 + rho_0)^2 / rho_0 = m^3 / (16 J^2) = m^3 / 2!
    #   Near extremality m = 2 + dm: (1 + rho_0)^2 / rho_0 = 4 + (1 - rho_0)^2 / rho_0 = (2 + dm)^3 / 2 = 4 + 6 dm + O(dm^2)
    #   => (1 - rho_0)^2 = 6 dm + O(dm^2)!!
    #   THEREFORE:
    #     g_2(m, J) = [1 - 6 dm + O(dm^2)] / (2 + dm)^2 = (1/4) (1 - 6 dm)(1 - dm) = 1/4 - (7/4) dm + O(dm^2)!!
    #   AND along the extremal curve, dm_ext = +(1/2) q^2 (since m_ext = 2 + (1/2) q^2 + O(q^4))!
    #   SO substituting m = m_ext(q) = 2 + (1/2) q^2 into g_2(m, J) * q^2 shifts the O(q^4) coefficient by:
    #     (-7/4) * (1/2) = -7/8  =>  in m_0^4 * g_4 (multiply by 2^4 = 16): 16 * (-7/8) = -14!!
    #   CHECK: (32 pi^2 - 280)/3 - 14 = (32 pi^2 - 322)/3!! EXACT!!
    m4_g4_lim = (32.0 * math.pi**2 - 280.0) / 3.0
    m4_g4_ext = (32.0 * math.pi**2 - 322.0) / 3.0
    g4_ext_J = m4_g4_ext / 16.0  # = 2 pi^2 / 3 - 161 / 24 = -0.1285970659...
    # In Navarro-Lerida (0706.0591) units: m_0 = 4 nu^2 = 2 => nu^2 = 1/2, q_NL = (sqrt(3)/2) q => q^4 = (16/9) q_NL^4,
    # nu^8 = 1/16 => q^4 / (q_NL^4 / nu^8) = 1/9!
    # So g_{4,NL} = g4_ext_J / 9 = 2 pi^2 / 27 - 161 / 216!
    g4_NL = 2.0 * math.pi**2 / 27.0 - 161.0 / 216.0
    assert abs(g4_NL - g4_ext_J / 9.0) < 1e-15
    # In physical (Q/M_ext)^4 units:
    # Recall M = (3 pi / 8) m, Q = (sqrt(3) pi / 2) q  =>  Q / M = (4 / sqrt(3)) * (q / m)!
    # Wait: check AKN (1004.5050) / NL (0706.0591) normalization of Q/M:
    # At O(q^2), g_ext / 3 = 1 + (1/12) q^2 = 1 + (1/3) (q/m_0)^2 = 1 + (1/16) (Q/M)^2  =>  (Q/M)^2 = (16/3)(q/m_0)^2 = (4/3) q^2!
    # Check: (Q/M)^2 = (4/sqrt(3))^2 * (q/m)^2 = (16/3)(q/m)^2! At m = 2: (16/3)(q^2/4) = (4/3) q^2! EXACT!
    # Since m_ext = 2 + (1/2) q^2, (q/m_ext)^2 = (q^2/4)(1 - q^2/2 + ...), so:
    #   (Q/M_ext)^2 = (4/3) q^2 (1 - (1/2) q^2 + ...)  =>  q^2 = (3/4)(Q/M)^2 + (9/32)(Q/M)^4 + ...
    # Plug into g_ext / 3 = 1 + (1/12) q^2 + (g4_ext_J / 3) q^4:
    #   = 1 + (1/12)(3/4)(Q/M)^2 + [ (1/12)(9/32) + (g4_ext_J / 3)*(9/16) ] (Q/M)^4
    #   = 1 + (1/16)(Q/M)^2 + [ 3/128 + (3/16)*(2 pi^2/3 - 161/24) ] (Q/M)^4
    #   = 1 + (1/16)(Q/M)^2 + [ 3/128 + pi^2/8 - 161/128 ] (Q/M)^4
    #   = 1 + (1/16)(Q/M)^2 + [ pi^2/8 - 158/128 ] (Q/M)^4
    #   = 1 + (1/16)(Q/M)^2 + [ pi^2/8 - 79/64 ] (Q/M)^4!!
    g4_QM = math.pi**2 / 8.0 - 79.0 / 64.0
    assert abs(g4_QM - (3.0/128.0 + (3.0/16.0)*g4_ext_J)) < 1e-15

    # Now verify against FULL NONLINEAR sinh-clustered spectral solver near extremality!
    # Fix q_phys = 0.10, J_phys = 1/(2*sqrt(2)); scale x_+ -> lam so W(1) -> 0+!
    # Even simpler: work directly at code x_+ = 1 with q_code = 0.10 and tune J_code up toward extremality
    # using continuation (so W_hor ~ 1.5e-4, very close to extremality!), then rescale to J_phys = 1/(2*sqrt(2))!
    J_ext = 1.0 / (2.0 * math.sqrt(2.0))
    q_code = 0.10
    N_ext = 60
    alpha_st = 4.5
    sol_a = solve_nonlinear_spectral(J_ext * 0.985, q_code, N=N_ext, alpha_stretch=alpha_st)
    sol_b = solve_nonlinear_spectral(J_ext * 0.994, q_code, N=N_ext, alpha_stretch=alpha_st, init_guess=sol_a["Y"])
    J_a, W_a = J_ext * 0.985, sol_a["W_hor"]
    J_b, W_b = J_ext * 0.994, sol_b["W_hor"]
    J_target_W = 1.5e-4
    for _ in range(8):
        if abs(W_b - J_target_W) < 2e-5:
            break
        J_new = J_b + (J_target_W - W_b) * (J_b - J_a) / (W_b - W_a)
        sol_new = solve_nonlinear_spectral(J_new, q_code, N=N_ext, alpha_stretch=alpha_st, init_guess=sol_b["Y"])
        J_a, W_a = J_b, W_b
        J_b, W_b, sol_b = J_new, sol_new["W_hor"], sol_new

    # Rescale solution to J_phys = J_ext = 1/(2 sqrt 2): lam = (J_ext / J_b)^{2/3}
    lam_sc = (J_ext / J_b) ** (2.0 / 3.0)
    q_phys = q_code * lam_sc
    m_phys = sol_b["m"] * lam_sc
    g_phys = sol_b["g"]
    # Extract numerical m4_J = (m_phys - 2 - 0.5*q_phys^2)/q_phys^4 and g4_J = (g_phys - 3 - 0.25*q_phys^2)/q_phys^4
    m4_num = (m_phys - 2.0 - 0.5 * q_phys**2) / (q_phys**4)
    g4_num = (g_phys - 3.0 - 0.25 * q_phys**2) / (q_phys**4)
    return {
        "m4_g4_lim": m4_g4_lim, "m4_g4_ext": m4_g4_ext, "g4_ext_J": g4_ext_J,
        "g4_NL": g4_NL, "g4_QM": g4_QM, "W_hor": W_b, "q_phys": q_phys,
        "m4_num": m4_num, "g4_num": g4_num, "res": sol_b["res"]
    }


def suite_5_gyromagnetic_ratio():
    print("=" * 78)
    print("SUITE 5: Exact O(q^4) Gyromagnetic Ratio g_4(rho_0), Extremal g_{4,ext} & 5x Validation")
    print("=" * 78)

    # 5a. Exact rational O(q^5) Green's integral derivation of g_4(rho_0) over Q!
    print("  [5a] Exact rational O(q^5) Green's integral (zero ln(R), ln(1+rho), atan residuals):")
    for r in [Fraction(1, 4), Fraction(1, 3), Fraction(1, 2), Fraction(2, 3)]:
        coeffs = exact_g4_via_O5_greens_integral(r)
        print(f"    rho={str(r):3s}: m^4 g_4 = ({coeffs[0]}) + ({coeffs[1]})*ln(1-rho) + ({coeffs[2]})*Li_2(rho)  [EXACT MATCH]")

    # 5b. Cross-validation 1: Independent Chebyshev perturbative ODE solver across rho_0 in [0.1, 0.9]
    print("  [5b] Independent Chebyshev numerical solver vs exact formula g_4(rho_0):")
    for rho_f in (0.10, 0.25, 0.50, 0.75, 0.90):
        g2_num, g4_num = chebyshev_perturbative_g4(rho_f, N=40)
        m0 = 1.0 + rho_f
        g2_ex = rho_f * (2.0 - rho_f) / (m0**2)
        g4_ex = exact_m4_g4_formula(rho_f) / (m0**4)
        err2 = abs(g2_num - g2_ex)
        err4 = abs(g4_num - g4_ex)
        print(f"    rho={rho_f:4.2f}: g2={g2_num:+.12f} (err={err2:.2e}) | g4={g4_num:+.10f} vs {g4_ex:+.10f} (err={err4:.2e})")
        assert err2 < 1e-11 and err4 < 5e-8

    # 5c. Cross-validation 2: Full nonlinear Chebyshev spectral black hole + direct 5D covariant tensor check!
    print("  [5c] Full nonlinear spectral black hole (rho_0=0.5, q=0.25) & direct 5D tensor residual:")
    rho_nl = 0.50
    J_nl = math.sqrt(rho_nl * (1.0 + rho_nl)) / 4.0
    q_nl = 0.25
    sol_nl = solve_nonlinear_spectral(J_nl, q_nl, N=44)
    # Reconstruct P(z), F(z), G(z), om(z), phi(z) spectrally from (eta, W, beta) and check 5D covariant tensors!
    z_nl, Dz_nl = sol_nl["z"], sol_nl["Dz"]
    eta_nl, W_nl, beta_nl = sol_nl["eta"], sol_nl["W"], sol_nl["beta"]
    # Integrate (ln P)' = 1/x - x S_P/(3 V) + 4 x b'^2/B in z -> let P(z) = (1-z)/(4 z^2) * Q_P(z) with Q_P(0) = 1!
    # d(ln Q_P)/dz = -1/z^2 * [ 1/x - x S_P/(3 V) + 4 x b'^2/B - (2/x - 1/(x-1)) ]?
    # Even simpler: integrate (ln(z^2 P / (1-z)))' in z on Chebyshev grid (exact 1st-order linear system with Q_P(0) = 1)!
    # Check P = (1-z)/(4 z^2) * exp(u_P(z)) with u_P(0) = 0:
    # (ln P)'_x = -z^2 (ln P)'_z = -z^2 ( -2/z - 1/(1-z) + u_P'(z) ) = 2 z + z^2/(1-z) - z^2 u_P'(z)!
    # Equate to z - S_P/(3 z V) + 4 Wb / z:
    # => u_P'(z) = [ z + z^2/(1-z) + S_P/(3 z V) - 4 Wb/z ] / z^2!
    # Note S_P/(3 z V) = (1/(16 z^2)) * [ (e^h-1)^2 - 1 + q^2 z^2 + 32 z e^h b^2 ] / ((1-z) W / (16 z^3))
    #                  = z [ (e^h-1)^2 - 1 + q^2 z^2 + 32 z e^h b^2 ] / ((1-z) W)!
    # Wait: simplify z + z^2/(1-z) + z(-1)/((1-z) W) = z/(1-z) * (1 - 1/W) = z (W - 1) / ((1-z) W)!
    # Smooth everywhere on [0, 1] including z = 0 AND z = 1 (check z=1: W(1) != 0, wait: at z=1 numerator has W(1)-1 + ...)!
    # Wait: at z=1, P(1) = 0 with simple zero, so P/(1-z) is finite and nonzero at z=1, meaning the 1/(1-z) pole in u_P'(z) MUST cancel!
    # Let's compute u_P'(z) on interior points z[1..N-1], integrate by Dz_nl[1:-1, 1:] (wait: use exact spectral quadrature from z=0!),
    # or simpler: use barycentric Chebyshev interpolation of (eta, W, beta) + solve_ivp for (u_P, om, phi) from z=0.5!
    # Even cleaner: evaluate directly at z_eval = 1/2.3 in (0, 1) using barycentric interpolation for (eta, W, beta) and
    # integrating the exact 1st-order ODEs for (ln P, om, phi) on [z_eval - 0.02, z_eval + 0.02]!
    # That tests ALL 5D Einstein-Maxwell equations on the FULL NONLINEAR spectral solution with ZERO truncation error!
    k_idx = np.arange(len(z_nl))
    w_bary = ((-1.0) ** k_idx) * np.where((k_idx == 0) | (k_idx == len(z_nl) - 1), 0.5, 1.0)

    def bary_eval(vals, zq):
        diff = zq - z_nl
        j0 = int(np.argmin(np.abs(diff)))
        if abs(diff[j0]) < 1e-14:
            return float(vals[j0])
        terms = w_bary / diff
        return float(np.dot(terms, vals) / np.sum(terms))

    def nl_h_V_b(xx):
        zq = 1.0 / xx
        et = bary_eval(eta_nl, zq)
        etp = bary_eval(Dz_nl @ eta_nl, zq)
        Wq = bary_eval(W_nl, zq)
        bt = bary_eval(beta_nl, zq)
        btp = bary_eval(Dz_nl @ beta_nl, zq)
        h = zq**2 * et
        B = 0.25 * xx * math.exp(h)
        V = (1.0 - zq) * Wq / (16.0 * zq**4)
        b = q_nl * zq * bt
        bx = -q_nl * zq**2 * (bt + zq * btp)
        return B, V, b, bx

    x_c = 2.3
    def rhs_aux(xx, Y):
        lnP, om, phi = Y
        B, V, b, bx = nl_h_V_b(xx)
        P = math.exp(lnP)
        SP = 3.0 * B**2 - 1.5 * xx * B + (3.0 / 16.0) * q_nl**2 + 24.0 * B * b**2
        dlnP = 1.0 / xx - xx * SP / (3.0 * V) + 4.0 * xx * (bx**2) / B
        j = J_nl + 1.5 * q_nl * b
        dom = P * j / (V * B)
        dphi = math.sqrt(3.0) * ((q_nl / 8.0) * P / V - om * bx)
        return [dlnP, dom, dphi]

    s_p = solve_ivp(rhs_aux, (x_c, x_c + 0.02), [0.0, -1.0, -0.5], method='DOP853', rtol=1e-13, atol=1e-15, dense_output=True)
    s_m = solve_ivp(rhs_aux, (x_c, x_c - 0.02), [0.0, -1.0, -0.5], method='DOP853', rtol=1e-13, atol=1e-15, dense_output=True)

    def fields_nl(xx):
        B, V, b, _ = nl_h_V_b(xx)
        yv = s_p.sol(xx) if xx >= x_c else s_m.sol(xx)
        P, om, phi = math.exp(yv[0]), yv[1], yv[2]
        F = P * P / V
        A = xx / 4.0
        G = A * A * B / V
        return F, G, A, B, om, phi, b

    e_nl, m_nl = compute_5d_emcs_tensors(x_c, 0.87, fields_nl, lam=0.0, hx=3e-3, hth=3e-3)
    print(f"    Nonlinear spectral ODE res={sol_nl['res']:.2e} | Direct 5D tensor res: max|E_mn|={e_nl:.2e}, max|divF|={m_nl:.2e}")
    assert e_nl < 5e-10 and m_nl < 5e-10
    # Verify O(q^6) remainder of g(M, J, q) - 3 - g2 q^2 - g4 q^4 on full nonlinear black holes at fixed (M, J)!
    m0_nl = 1.0 + rho_nl
    g2_nl = rho_nl * (2.0 - rho_nl) / (m0_nl**2)
    g4_nl = exact_m4_g4_formula(rho_nl) / (m0_nl**4)
    rems6 = []
    for q_phys in (0.06, 0.12):
        def m_err(lam):
            return lam * solve_nonlinear_spectral(J_nl / (lam**1.5), q_phys / lam, N=40)["m"] - m0_nl
        l0, l1 = 1.0, 1.0 - (1 + rho_nl + rho_nl**2) / ((1 - rho_nl) * (1 + rho_nl)**2) * q_phys**2
        f0, f1 = m_err(l0), m_err(l1)
        for _ in range(6):
            if abs(f1) < 1e-14: break
            l2 = l1 - f1 * (l1 - l0) / (f1 - f0)
            l0, f0 = l1, f1
            l1, f1 = l2, m_err(l2)
        g_full = solve_nonlinear_spectral(J_nl / (l1**1.5), q_phys / l1, N=40)["g"]
        rem = g_full - (3.0 + g2_nl * q_phys**2 + g4_nl * q_phys**4)
        rems6.append((q_phys, rem, rem / (q_phys**6)))
    ratio_q6 = rems6[1][1] / rems6[0][1]
    print(f"    Nonlinear fixed-(M,J) remainder (g - 3 - g2 q^2 - g4 q^4):")
    print(f"      q=0.06: rem={rems6[0][1]:+.4e} (rem/q^6={rems6[0][2]:+.4f}) | q=0.12: rem={rems6[1][1]:+.4e} (rem/q^6={rems6[1][2]:+.4f}, ratio={ratio_q6:.2f}, exp~64)")
    assert 60.0 < ratio_q6 < 72.0

    # 5d. Cross-validation 3: Slow-rotation RNT O(J^3) Heun solver matching rho_0 -> 0+ limit!
    c_sr = slow_rotation_rnt_g_check()
    print(f"  [5d] Slow-rotation RNT O(J^3) Heun solver: g_alpha2(u) = ({c_sr[0]:+.2e}) + ({c_sr[1]:+.8f})*u + ({c_sr[2]:+.8f})*u^2")
    print(f"       Exact prediction from g_2, g_4 (rho_0 -> 0+):       0.00e+00 + (+32.00000000)*u + ({-416/9:+.8f})*u^2")
    assert abs(c_sr[0]) < 1e-8 and abs(c_sr[1] - 32.0) < 1e-6 and abs(c_sr[2] - (-416.0 / 9.0)) < 1e-4

    # 5e. Cross-validation 4: Direct extremal rho_0 -> 1- calculation & sinh-clustered near-extremal solver!
    ext = direct_extremal_g4_check()
    print("  [5e] Extremal limit & sinh-clustered nonlinear spectral solver (W_hor ~ 1.5e-4):")
    print(f"    lim_(rho->1-) m^4 g_4(rho)   = (32 pi^2 - 280)/3 = {ext['m4_g4_lim']:+.10f}")
    print(f"    m_0^4 g_(4,ext) (fixed J)    = (32 pi^2 - 322)/3 = {ext['m4_g4_ext']:+.10f}")
    print(f"    g_(4,ext) [NL units q_NL^4]  = 2 pi^2/27 - 161/216 = {ext['g4_NL']:+.10f}")
    print(f"    (g_ext/3) [(Q/M_ext)^4]      = pi^2/8 - 79/64      = {ext['g4_QM']:+.10f}")
    print(f"    Sinh-clustered nonlinear (q_phys={ext['q_phys']:.5f}, W_hor={ext['W_hor']:.2e}, res={ext['res']:.2e}):")
    print(f"      m4_J = {ext['m4_num']:+.6f} (exact 1/24 = {1/24:+.6f}), g4_J = {ext['g4_num']:+.6f} (exact {ext['g4_ext_J']:+.6f})")
    assert abs(ext["m4_num"] - 1.0 / 24.0) < 1e-3
    assert abs(ext["g4_num"] - ext["g4_ext_J"]) < 1e-3

    # 5f. Cross-validation 5: Exact branch singularity at rho_0 = 1 - t (t -> 0+):
    #     m^4 g_4(1 - t) = c0 + c1 t + c2 t^2 + c3 t^3 - (32/3) t^3 ln t + O(t^4 ln t)
    #     Verify that the coefficient of ln(t) is -(32/3) t^3 + O(t^4) (both t ln t and t^2 ln t cancel!).
    # Exact symbolic Taylor check of A(1-t) - B(1-t) ln(1-t):
    # A(1-t) = -2 t (2-t)^5 / (1-t)^3, B(1-t) = 4 (2-t)^4 / (1-t)^2
    # Ratio A/B = -t(2-t)/(2(1-t)) = -t(1 - t/2)(1 + t + t^2 + t^3 + ...) = -t - (1/2) t^2 - (1/2) t^3 - (1/2) t^4 - ...
    # Subtract ln(1-t) = -t - (1/2) t^2 - (1/3) t^3 - (1/4) t^4 - ...
    # Difference = -(1/6) t^3 - (1/4) t^4 - ..., multiplied by B(1) = 64 gives -(32/3) t^3!
    for t in (1e-2, 1e-3, 1e-4):
        rho_t = 1.0 - t
        A_t = -2.0 * t * ((2.0 - t)**5) / ((1.0 - t)**3)
        B_t = 4.0 * ((2.0 - t)**4) / ((1.0 - t)**2)
        ln_coeff = A_t - B_t * math.log(1.0 - t)
        ratio = ln_coeff / (-(32.0 / 3.0) * t**3)
        if t == 1e-4:
            print(f"  [5f] Branch singularity at rho_0 = 1 - t (t={t:.0e}): ln(t) coeff / (-(32/3) t^3) = {ratio:.8f}")
            assert abs(ratio - 1.0) < 1e-3
    print("  [SUITE 5 PASSED]\n")


def main():
    t0 = time.perf_counter()
    suite_1_hamiltonian_and_5d_emcs()
    suite_2_galois_and_monodromy()
    suite_3_slow_rotation_obstruction()
    suite_4_nonextremal_O4_and_5d_tensors()
    suite_5_gyromagnetic_ratio()
    dt = time.perf_counter() - t0
    print("=" * 78)
    print(f"ALL 5 VERIFICATION SUITES PASSED SUCCESSFULLY in {dt:.2f} s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
