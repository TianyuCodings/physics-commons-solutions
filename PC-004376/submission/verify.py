#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons problem PC-004376:
Large-N chiral-limit pion charge radius (b_1 m_rho^2, kappa_3 = L_9) and
large-N form-factor bootstrap bounds with 5-loop pQCD/OPE matching,
exact rational all-J all-u dual certificates for Theorem 3 (Model 2), and
post-June-2026 continuum+chiral TEK lattice inputs.

Dependencies: Python 3 standard library + numpy + scipy ONLY (offline, no numba).
"""
import os

# Enforce single-threaded BLAS before importing numpy/scipy
for _env in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_env, "1")

import math
import time
from fractions import Fraction
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import linprog, minimize_scalar, brentq, curve_fit
from scipy.special import zeta
from scipy.integrate import solve_ivp

MAX_WORKERS = min(16, max(1, os.cpu_count() or 1))


# =============================================================================
# 1. EXACT RATIONAL NULL CONSTRAINTS & POLYNOMIAL / STURM / BERNSTEIN ENGINE
# =============================================================================

def P_deriv_1_exact(J, r):
    """Exact rational r-th derivative of Legendre polynomial P_J(z) at z=1."""
    if r < 0 or r > J:
        return Fraction(0)
    num = 1
    for j in range(r):
        num *= (J * (J + 1) - j * (j + 1))
    return Fraction(num, (2**r) * math.factorial(r))


def poch_exact(x, n):
    res = 1
    for k in range(n):
        res *= (x + k)
    return res


def X_null_exact(n, l, J):
    t1 = Fraction(2**(n - l), math.factorial(n - l)) * P_deriv_1_exact(J, n - l)
    t2 = Fraction(2**l, math.factorial(l)) * P_deriv_1_exact(J, l)
    return t1 - t2


def Y_null_exact(n, k, J):
    s1 = Fraction(0)
    for l in range(k + 1):
        s1 += Fraction((-1)**(n - l) * poch_exact(k - l + 1, n - k) * (2**l),
                       math.factorial(n - k) * math.factorial(l)) * P_deriv_1_exact(J, l)
    s2 = -Fraction((2**(n - k)) * ((-1)**J), math.factorial(n - k)) * P_deriv_1_exact(J, n - k)
    s3 = Fraction(0)
    for i in range(n - k + 1):
        s3 -= Fraction((-1)**(n - i) * poch_exact(n - k - i + 1, k) * (2**i) * ((-1)**J),
                       math.factorial(k) * math.factorial(i)) * P_deriv_1_exact(J, i)
    return s1 + s2 + s3


# Exact rational univariate polynomial utilities (lowest-degree first: c[0] + c[1]*x + ...)
def poly_trim(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


def poly_add(a, b):
    n = max(len(a), len(b))
    out = [Fraction(0)] * n
    for i, c in enumerate(a):
        out[i] += c
    for i, c in enumerate(b):
        out[i] += c
    return poly_trim(out)


def poly_scale(p, s):
    return poly_trim([c * s for c in p])


def poly_eval(p, x):
    val = Fraction(0)
    for c in reversed(p):
        val = val * x + c
    return val


def poly_deriv(p):
    if len(p) <= 1:
        return [Fraction(0)]
    return poly_trim([p[i] * i for i in range(1, len(p))])


def poly_rem(a, b):
    a = poly_trim(a)
    b = poly_trim(b)
    db = len(b) - 1
    assert b[-1] != 0
    while len(a) - 1 >= db and not (len(a) == 1 and a[0] == 0):
        coeff = a[-1] / b[-1]
        shift = len(a) - 1 - db
        for i in range(db + 1):
            a[shift + i] -= coeff * b[i]
        a = poly_trim(a)
    return a


def poly_gcd(a, b):
    a, b = poly_trim(a), poly_trim(b)
    while not (len(b) == 1 and b[0] == 0):
        a, b = b, poly_rem(a, b)
    lc = a[-1]
    return [c / lc for c in a]


def sturm_chain(p):
    """Exact rational Sturm sequence for square-free polynomial p in Q[x]."""
    p = poly_trim(p)
    dp = poly_deriv(p)
    g = poly_gcd(p, dp)
    assert len(g) == 1, "Polynomial is not square-free in Q[x]"
    chain = [p, dp]
    while len(chain[-1]) > 1:
        r = poly_rem(chain[-2], chain[-1])
        if len(r) == 1 and r[0] == 0:
            break
        chain.append([-c for c in r])
    return chain


def sign_variations(vals):
    nz = [1 if v > 0 else -1 for v in vals if v != 0]
    return sum(1 for i in range(len(nz) - 1) if nz[i] * nz[i + 1] < 0)


def is_strictly_positive_exact(p, a, b):
    """Exact rational proof via Sturm's theorem that p(x) > 0 on [a, b] (or [a, +inf) if b is None)."""
    p = poly_trim(p)
    if poly_eval(p, a) <= 0:
        return False
    if b is not None:
        if poly_eval(p, b) <= 0:
            return False
    else:
        if p[-1] <= 0:
            return False
    if len(p) == 1:
        return p[0] > 0
    chain = sturm_chain(p)
    va = [poly_eval(q, a) for q in chain]
    vb = [q[-1] for q in chain] if b is None else [poly_eval(q, b) for q in chain]
    return (sign_variations(va) - sign_variations(vb)) == 0


def P_deriv_1_poly_q(r):
    """Exact rational polynomial in q = J(J+1) equal to P_J^{(r)}(1) identically for ALL integer J >= 0."""
    # P_J^{(r)}(1) = prod_{j=0}^{r-1} (q - j(j+1)) / (2^r r!)
    p = [Fraction(1)]
    for j in range(r):
        c0 = Fraction(-j * (j + 1))
        new_p = [Fraction(0)] * (len(p) + 1)
        for k, c in enumerate(p):
            new_p[k] += c * c0
            new_p[k + 1] += c
        p = new_p
    return poly_scale(p, Fraction(1, (2**r) * math.factorial(r)))


def null_poly_q_exact(n, kind, sub, parity):
    """Exact rational polynomial in q = J(J+1) equal to N_i(J) for ALL J >= 0 of given parity (0=even, 1=odd)."""
    s_par = 1 if parity == 0 else -1
    if kind == 'X':
        p1 = poly_scale(P_deriv_1_poly_q(n - sub), Fraction(2**(n - sub), math.factorial(n - sub)))
        p2 = poly_scale(P_deriv_1_poly_q(sub), Fraction(2**sub, math.factorial(sub)))
        res = poly_add(p1, poly_scale(p2, Fraction(-1)))
    else:
        res = [Fraction(0)]
        for l in range(sub + 1):
            c = Fraction((-1)**(n - l) * poch_exact(sub - l + 1, n - sub) * (2**l),
                         math.factorial(n - sub) * math.factorial(l))
            res = poly_add(res, poly_scale(P_deriv_1_poly_q(l), c))
        c2 = -Fraction((2**(n - sub)) * s_par, math.factorial(n - sub))
        res = poly_add(res, poly_scale(P_deriv_1_poly_q(n - sub), c2))
        for i in range(n - sub + 1):
            c3 = -Fraction((-1)**(n - i) * poch_exact(n - sub - i + 1, sub) * (2**i) * s_par,
                           math.factorial(sub) * math.factorial(i))
            res = poly_add(res, poly_scale(P_deriv_1_poly_q(i), c3))
    return poly_trim(res)


def bernstein_tau_polys_exact(a_par, eps0):
    """
    Exact Bernstein decomposition in eps = 1/q = eps0 * t, t in [0, 1]:
      P_J(u) = sum_{j=0}^d Q_j(tau) eps^j = sum_{r=0}^d C(d, r) t^r (1-t)^(d-r) B_r(tau),
    where B_r(tau) = sum_{j=0}^r (C(r, j) / C(d, j)) eps0^j Q_j(tau).
    Strict positivity of every B_r(tau) on [0, +inf) proves P_J(u) > 0 for all q >= 1/eps0 and all u >= 0.
    """
    d = len(a_par) - 1
    Q = [[a_par[k][j] if k >= j else Fraction(0) for k in range(d + 1)] for j in range(d + 1)]
    B_list = []
    for r in range(d + 1):
        Br = [Fraction(0)] * (d + 1)
        for j in range(r + 1):
            fac = Fraction(math.comb(r, j), math.comb(d, j)) * (eps0 ** j)
            for k in range(d + 1):
                Br[k] += fac * Q[j][k]
        B_list.append(poly_trim(Br))
    return B_list


def verify_exact_rational_dual_certificate(n_max, M_rat, specs_lams, J0):
    """
    100% exact rational (fractions.Fraction) proof that the dual functional (M_rat, specs_lams) satisfies:
      (1) M + F(J, u) > 0          for all integer J != 1 (J >= 0) and all u in [0, 1],
      (2) M + F(1, u) > u^2        for all u in [0, 1],
      (3) F(1, u) >= 0             for all u in [0, 1] (with F(1, u)/u > 0 on [0, 1]),
      (4) P_inf(tau) > 0           for all tau >= 0,
    using exact Sturm chains for J < J0 and exact multivariate Bernstein-in-(1/q) + Sturm-in-tau for all J >= J0.
    By Theorem 3 (Dual Reduction Lemma), this proves H_tail^{(A)}(t; S0; n) <= max(M_rat, 1/t)
    for ALL n >= n_max, ALL S0 >= 1, and ALL t > 0!
    """
    # Build exact q-polynomials directly from P_J^{(r)}(1) and cross-check on J=0..30
    polys_q = {0: [], 1: []}
    for (n, kind, sub), lam in specs_lams:
        p0 = null_poly_q_exact(n, kind, sub, 0)
        p1 = null_poly_q_exact(n, kind, sub, 1)
        for J in range(31):
            val = X_null_exact(n, sub, J) if kind == 'X' else Y_null_exact(n, sub, J)
            assert poly_eval(p0 if J % 2 == 0 else p1, Fraction(J * (J + 1))) == val
        polys_q[0].append((n, lam, p0))
        polys_q[1].append((n, lam, p1))

    # Assemble a_par[k][j]: coefficient of tau^k * eps^j in P_J(u)
    def build_a(parity):
        a = [[Fraction(0)] * (k + 1) for k in range(n_max)]
        a[0][0] = M_rat
        for n, lam, pq in polys_q[parity]:
            k = n - 1
            for m, c in enumerate(pq):
                assert 0 <= m <= k
                a[k][k - m] += lam * c
        return a

    a_even, a_odd = build_a(0), build_a(1)
    P_inf_even = [a_even[k][0] for k in range(n_max)]
    P_inf_odd = [a_odd[k][0] for k in range(n_max)]
    assert P_inf_even == P_inf_odd
    assert is_strictly_positive_exact(P_inf_even, Fraction(0), None), "P_inf(tau) failed Sturm!"

    # All-J tail certification for every integer J >= J0 (even and odd parities separately)
    eps0 = Fraction(1, J0 * (J0 + 1))
    for parity, a_par in ((0, a_even), (1, a_odd)):
        B_list = bernstein_tau_polys_exact(a_par, eps0)
        for r, Br in enumerate(B_list):
            assert is_strictly_positive_exact(Br, Fraction(0), None), (
                f"Bernstein tail polynomial B_{r} failed for parity={parity} at J0={J0}"
            )

    # Exact finite-J certification for J = 0 .. J0 - 1
    def P_J_poly(J):
        coeffs = [Fraction(0)] * n_max
        coeffs[0] = M_rat
        for (n, kind, sub), lam in specs_lams:
            val = X_null_exact(n, sub, J) if kind == 'X' else Y_null_exact(n, sub, J)
            coeffs[n - 1] += lam * val
        return poly_trim(coeffs)

    # J = 1 checks: F(1, u) = u * F1_div_u(u) >= 0 and P_1(u) - u^2 > 0 on [0, 1]
    P1 = P_J_poly(1)
    F1_div_u = P1[1:]
    P1_minus_u2 = list(P1) + [Fraction(0)] * max(0, 3 - len(P1))
    P1_minus_u2[2] -= Fraction(1)
    assert is_strictly_positive_exact(F1_div_u, Fraction(0), Fraction(1)), "F(1,u)/u failed!"
    assert is_strictly_positive_exact(P1_minus_u2, Fraction(0), Fraction(1)), "P_1(u) - u^2 failed!"

    for J in range(0, J0):
        if J == 1:
            continue
        assert is_strictly_positive_exact(P_J_poly(J), Fraction(0), Fraction(1)), f"P_{J}(u) failed!"

    return True


# Explicit exact rational dual certificates for Theorem 3 (n_0 = 3, 5, 7)
CERT_N3 = (
    3,
    Fraction(81, 103),
    [
        ((2, 'Y', 1), Fraction(72, 515)),
        ((3, 'X', 1), Fraction(17, 515)),
        ((3, 'Y', 1), Fraction(-9, 1030)),
    ],
)

CERT_N5 = (
    5,
    Fraction(38837, 50000),  # 0.77674
    10,  # J0 = 10
    [
        ((2, 'Y', 1), Fraction(51260, 348367)),
        ((3, 'X', 1), Fraction(40109, 910744)),
        ((3, 'Y', 1), Fraction(-3235, 164178)),
        ((4, 'X', 1), Fraction(-9344, 957269)),
        ((4, 'Y', 1), Fraction(-2339, 242912)),
        ((4, 'Y', 2), Fraction(1475, 152379)),
        ((5, 'X', 1), Fraction(1006, 815953)),
        ((5, 'X', 2), Fraction(845, 976978)),
        ((5, 'Y', 1), Fraction(-9382, 942747)),
        ((5, 'Y', 2), Fraction(9178, 906281)),
    ],
)

CERT_N7 = (
    7,
    Fraction(194169, 250000),  # 0.776676
    16,  # J0 = 16
    [
        ((2, 'Y', 1), Fraction(778582462, 4794485545)),
        ((3, 'X', 1), Fraction(163995307, 2397612654)),
        ((3, 'Y', 1), Fraction(-88868095, 6045502662)),
        ((4, 'X', 1), Fraction(-162958034, 7264249693)),
        ((4, 'Y', 1), Fraction(9702599, 1683044508)),
        ((4, 'Y', 2), Fraction(-46952369, 8397012288)),
        ((5, 'X', 1), Fraction(1, 180)),
        ((5, 'X', 2), Fraction(44641831, 6787664669)),
        ((5, 'Y', 1), Fraction(-14471069, 5355668302)),
        ((5, 'Y', 2), Fraction(30668258, 9877096365)),
        ((6, 'X', 1), Fraction(-4630554, 5398432397)),
        ((6, 'X', 2), Fraction(-16361886, 8850639791)),
        ((6, 'Y', 1), Fraction(-12074887, 3222942095)),
        ((6, 'Y', 2), Fraction(25, 6864)),
        ((6, 'Y', 3), Fraction(-2950419, 1640192971)),
        ((7, 'X', 1), Fraction(378693, 5856835072)),
        ((7, 'X', 2), Fraction(2490470, 8638901043)),
        ((7, 'X', 3), Fraction(-4285971, 6055193906)),
        ((7, 'Y', 1), Fraction(13614467, 8757523077)),
        ((7, 'Y', 2), Fraction(-250, 162591)),
        ((7, 'Y', 3), Fraction(4495629, 6370458793)),
    ],
)


# =============================================================================
# 2. CERTIFIED PRIMAL-DUAL LP BOOTSTRAP ENGINE
# =============================================================================

class NullCache:
    """Exact rational null constraint table for finite J=0..J_cap and exact J->inf limit."""
    def __init__(self, n_max, J_cap=60):
        self.n_max = n_max
        self.J_cap = J_cap
        self.specs = []
        for n in range(2, n_max + 1):
            for l in range(1, (n - 1)//2 + 1):
                self.specs.append((n, 'X', l))
            for k in range(1, n//2 + 1):
                self.specs.append((n, 'Y', k))
        self.n_nc = len(self.specs)
        self.levels = np.array([s[0] for s in self.specs], dtype=int)
        self.N_J = np.zeros((self.n_nc, J_cap + 1), dtype=float)
        self.c_inf = np.zeros(self.n_nc, dtype=float)
        self.row_ref = np.ones(self.n_nc, dtype=float)

        for idx, (n, kind, sub) in enumerate(self.specs):
            for J in range(J_cap + 1):
                val = X_null_exact(n, sub, J) if kind == 'X' else Y_null_exact(n, sub, J)
                self.N_J[idx, J] = float(val)
            if kind == 'Y' and n == 2 and sub == 1:
                self.c_inf[idx] = -1.0
            elif kind == 'X' and sub == 1:
                self.c_inf[idx] = 1.0 / (math.factorial(n - 1) ** 2)
            ref = max(abs(self.N_J[idx, J]) for J in range(1, min(10, J_cap + 1)))
            self.row_ref[idx] = ref if ref > 0 else 1.0

        self.N_J_norm = self.N_J / self.row_ref[:, None]
        self.c_inf_norm = self.c_inf / self.row_ref
        self.x_max_idx = ([i for i, s in enumerate(self.specs) if s == (n_max, 'X', 1)][0]
                          if n_max >= 3 else None)


class BootstrapLP:
    """
    Equilibrated primal-dual LP for Schur-complement-reduced 2x2 spin-1 form-factor SDP:
      maximize_w  int_{u in [1/S0, 1]} (beta - sigma*u)^2 w_1(u)             [Model 1: SVZ]
      maximize_w  int_{u >= 1/S0} u^2 w_1(u) + (1/t) int_{u < 1/S0} w_1(u)   [Model 2: UV-free]
    Includes exact J -> inf impact-parameter columns (tau = u J(J+1)) and recession ray e_{X(n_max,1)}.
    """
    def __init__(self, cache, S0, Delta2=None, M_rho_star=None, M_even_min=None,
                 n_u_in=18, n_u_out=14, use_raw_Delta2=False):
        self.cache = cache
        self.S0 = float(S0)
        self.u_cut = 1.0 / self.S0
        self.M_rho_star = M_rho_star
        self.M_even_min = M_even_min
        self.u_gap = (1.0 / (M_rho_star**2)) if M_rho_star is not None else 1.0
        self.u_even = (1.0 / (M_even_min**2)) if M_even_min is not None else 1.0
        self.use_raw_Delta2 = use_raw_Delta2

        if Delta2 is None:
            self.d2_mode = 'none'; self.d2_lo = self.d2_hi = None
        elif isinstance(Delta2, (tuple, list)):
            self.d2_mode = 'interval'; self.d2_lo, self.d2_hi = float(Delta2[0]), float(Delta2[1])
        else:
            self.d2_mode = 'eq'; self.d2_lo = self.d2_hi = float(Delta2)

        t_in = 0.5 * (1.0 - np.cos(np.linspace(0, math.pi, n_u_in)))
        u_in = self.u_cut + (1.0 - self.u_cut) * t_in
        t_out = 0.5 * (1.0 - np.cos(np.linspace(0, math.pi, n_u_out)))
        u_out = self.u_cut * t_out[:-1]
        u_base = np.unique(np.concatenate([u_out, u_in]))

        fin_J, fin_u = [], []
        J_init = sorted(set(list(range(0, min(22, cache.J_cap) + 1)) +
                            [J for J in [24, 25, 28, 29, 36, 37, 44, 45, 52, 53, cache.J_cap - 1, cache.J_cap]
                             if J <= cache.J_cap]))
        taus_imp = np.geomspace(0.05, 500.0, 20)
        for J in J_init:
            u_max_J = self.u_even if ((J % 2 == 0) and M_even_min is not None) else 1.0
            if J == 1 and M_rho_star is not None:
                us = np.unique(np.concatenate([[1.0], u_base[u_base <= self.u_gap + 1e-12], [self.u_gap]]))
            elif (J % 2 == 0) and M_even_min is not None:
                us = np.unique(np.concatenate([u_base[u_base <= self.u_even + 1e-12], [self.u_even]]))
            else:
                us = u_base if J <= 20 else np.array([0.0, u_max_J])
            if J >= 8:
                u_imp = taus_imp / (J * (J + 1))
                u_imp = u_imp[u_imp <= u_max_J]
                us = np.unique(np.concatenate([us, u_imp, [u_max_J]]))
            fin_J.append(np.full(len(us), J, dtype=int))
            fin_u.append(us)

        self.fin_J = np.concatenate(fin_J)
        self.fin_u = np.concatenate(fin_u)
        self.inf_tau = np.concatenate([[0.0], np.geomspace(0.02, 1000.0, 32)])
        self._rebuild_matrix()

    def _rebuild_matrix(self):
        c = self.cache
        pows = (c.levels - 1)[:, None]
        nc_fin = c.N_J_norm[:, self.fin_J] * (self.fin_u[None, :] ** pows) if c.n_nc > 0 else np.zeros((0, len(self.fin_J)))
        if self.use_raw_Delta2:
            d2_fin = (4.0 - self.fin_J * (self.fin_J + 1.0)) * self.fin_u
            d2_inf = -self.inf_tau
        else:
            d2_fin = np.where((self.fin_J % 2) == 0, 4.0 * self.fin_u, 0.0)
            d2_inf = np.zeros(len(self.inf_tau))
        nc_inf = c.c_inf_norm[:, None] * (self.inf_tau[None, :] ** pows) if c.n_nc > 0 else np.zeros((0, len(self.inf_tau)))

        n_fin = len(self.fin_J); n_inf = len(self.inf_tau)
        if c.x_max_idx is not None:
            nc_ray = np.zeros((c.n_nc, 1)); nc_ray[c.x_max_idx, 0] = 1.0
            nc_mat = np.hstack([nc_fin, nc_inf, nc_ray])
            norm_row = np.concatenate([np.ones(n_fin + n_inf), [0.0]])
            self.d2_arr = np.concatenate([d2_fin, d2_inf, [0.0]])
            self.J_arr = np.concatenate([self.fin_J, np.full(n_inf, -1, dtype=int), [-2]])
            self.u_arr = np.concatenate([self.fin_u, self.inf_tau, [0.0]])
        else:
            nc_mat = np.hstack([nc_fin, nc_inf])
            norm_row = np.ones(n_fin + n_inf)
            self.d2_arr = np.concatenate([d2_fin, d2_inf])
            self.J_arr = np.concatenate([self.fin_J, np.full(n_inf, -1, dtype=int)])
            self.u_arr = np.concatenate([self.fin_u, self.inf_tau])

        self.mask_in = (self.J_arr == 1) & (self.u_arr >= self.u_cut - 1e-12)
        self.mask_out = (self.J_arr == 1) & (self.u_arr < self.u_cut - 1e-12)

        if self.d2_mode == 'none':
            A_raw = np.vstack([norm_row[None, :], nc_mat]) if c.n_nc > 0 else norm_row[None, :]
            b_eq = np.zeros(1 + c.n_nc); b_eq[0] = 1.0
            off = 1; A_ub_raw = b_ub = None
        elif self.d2_mode == 'eq':
            A_raw = np.vstack([norm_row[None, :], self.d2_arr[None, :], nc_mat])
            b_eq = np.zeros(2 + c.n_nc); b_eq[0] = 1.0; b_eq[1] = self.d2_lo
            off = 2; A_ub_raw = b_ub = None
        else:
            A_raw = np.vstack([norm_row[None, :], nc_mat])
            b_eq = np.zeros(1 + c.n_nc); b_eq[0] = 1.0
            off = 1
            A_ub_raw = np.vstack([self.d2_arr[None, :], -self.d2_arr[None, :]])
            b_ub = np.array([self.d2_hi, -self.d2_lo], dtype=float)

        self.off = off
        self.cscale = np.maximum(1.0, np.max(np.abs(A_raw), axis=0))
        self.A_eq = A_raw / self.cscale[None, :]
        self.b_eq = b_eq
        self.rscale = np.ones(self.A_eq.shape[0], dtype=float)
        for r in range(off, self.A_eq.shape[0]):
            rm = np.max(np.abs(self.A_eq[r, :]))
            if rm > 0:
                self.rscale[r] = rm
                self.A_eq[r, :] /= rm
        if A_ub_raw is not None:
            self.A_ub = A_ub_raw / self.cscale[None, :]
            self.b_ub = b_ub
        else:
            self.A_ub = self.b_ub = None

    def solve_obj(self, obj_vec):
        c_sc = -obj_vec / self.cscale
        res = linprog(c_sc, A_ub=self.A_ub, b_ub=self.b_ub, A_eq=self.A_eq, b_eq=self.b_eq,
                      bounds=(0, None), method='highs-ds')
        if not res.success or abs(float(np.dot(self.b_eq, (-res.eqlin.marginals)/self.rscale))
                                  + (float(np.dot(self.b_ub, -res.ineqlin.marginals)) if self.d2_mode == 'interval' else 0.0)
                                  - max(0.0, -float(res.fun))) > 1e-10:
            res2 = linprog(c_sc, A_ub=self.A_ub, b_ub=self.b_ub, A_eq=self.A_eq, b_eq=self.b_eq,
                           bounds=(0, None), method='highs')
            if res2.success:
                res = res2
        if not res.success:
            res = linprog(c_sc, A_ub=self.A_ub, b_ub=self.b_ub, A_eq=self.A_eq, b_eq=self.b_eq,
                          bounds=(0, None), method='highs-ipm')
        assert res.success, f"LP failed: {res.message}"
        Hp = max(0.0, -float(res.fun))
        y_eq = (-res.eqlin.marginals) / self.rscale
        if self.d2_mode == 'interval':
            u_ub = -res.ineqlin.marginals
            Hd = float(np.dot(self.b_eq, y_eq) + np.dot(self.b_ub, u_ub))
            y_d2 = float(u_ub[0] - u_ub[1])
        elif self.d2_mode == 'eq':
            Hd = float(np.dot(self.b_eq, y_eq)); y_d2 = float(y_eq[1])
        else:
            Hd = float(np.dot(self.b_eq, y_eq)); y_d2 = 0.0
        return Hp, Hd, abs(Hd - Hp), y_eq[0], y_d2, y_eq[self.off:]

    def solve_H_fast(self, beta, sigma=1.0):
        obj = np.zeros(len(self.u_arr), dtype=float)
        obj[self.mask_in] = (beta - sigma * self.u_arr[self.mask_in]) ** 2
        Hp, Hd, gap, _, _, _ = self.solve_obj(obj)
        return Hp, Hd, gap

    def solve_H_tail_fast(self, t):
        obj = np.zeros(len(self.u_arr), dtype=float)
        obj[self.mask_in] = self.u_arr[self.mask_in] ** 2
        obj[self.mask_out] = 1.0 / t
        Hp, Hd, gap, _, _, _ = self.solve_obj(obj)
        return Hp, Hd, gap

    def certify_continuous(self, mode='svz', beta=1.0, sigma=1.0, t=1.0, max_cuts=12, tol=1e-7):
        """Cutting-plane dual certification over all J=0..J_cap, continuous u, and J->inf tau."""
        u_chk = np.unique(np.concatenate([
            np.linspace(0.0, 1.0, 201),
            self.u_cut + (1.0 - self.u_cut) * 0.5 * (1 - np.cos(np.linspace(0, math.pi, 60))),
            self.u_cut * 0.5 * (1 - np.cos(np.linspace(0, math.pi, 60))),
        ]))
        tau_chk = np.concatenate([[0.0], np.geomspace(1e-3, 3000.0, 400)])

        for it in range(max_cuts):
            obj = np.zeros(len(self.u_arr), dtype=float)
            if mode == 'svz':
                obj[self.mask_in] = (beta - sigma * self.u_arr[self.mask_in]) ** 2
            else:
                obj[self.mask_in] = self.u_arr[self.mask_in] ** 2
                obj[self.mask_out] = 1.0 / t
            Hp, Hd, lp_gap, y0, y_d2, y_nc = self.solve_obj(obj)

            coeffs_J = np.zeros((self.cache.J_cap + 1, self.cache.n_max), dtype=float)
            coeffs_J[:, 0] = y0
            if self.d2_mode != 'none':
                coeffs_J[0::2, 1] += 4.0 * y_d2
            for idx, n in enumerate(self.cache.levels):
                coeffs_J[:, n - 1] += y_nc[idx] * self.cache.N_J_norm[idx, :]

            worst = 0.0; cuts = []
            for J in range(self.cache.J_cap + 1):
                u_max_J = self.u_even if ((J % 2 == 0) and self.M_even_min is not None) else 1.0
                if J == 1 and self.M_rho_star is not None:
                    us = np.concatenate([[1.0], u_chk[u_chk <= self.u_gap], [self.u_gap]])
                elif (J % 2 == 0) and self.M_even_min is not None:
                    us = np.concatenate([u_chk[u_chk <= self.u_even], [self.u_even]])
                else:
                    us = u_chk
                if J >= 8:
                    u_ip = tau_chk / (J * (J + 1))
                    us = np.concatenate([us, u_ip[u_ip <= u_max_J]])
                c = coeffs_J[J]
                vals = np.zeros_like(us)
                for k in range(self.cache.n_max - 1, -1, -1):
                    vals = vals * us + c[k]
                if J == 1:
                    m_in = us >= self.u_cut - 1e-12
                    if mode == 'svz':
                        vals[m_in] -= (beta - sigma * us[m_in]) ** 2
                    else:
                        vals[m_in] -= us[m_in] ** 2
                        vals[~m_in] -= 1.0 / t
                im = int(np.argmin(vals)); mv = float(vals[im])
                if mv < -tol:
                    cuts.append(('fin', J, float(us[im]), mv))
                if mv < worst:
                    worst = mv

            c_inf = np.zeros(self.cache.n_max, dtype=float)
            c_inf[0] = y0
            for idx, n in enumerate(self.cache.levels):
                c_inf[n - 1] += y_nc[idx] * self.cache.c_inf_norm[idx]
            vals_inf = np.zeros_like(tau_chk)
            for k in range(self.cache.n_max - 1, -1, -1):
                vals_inf = vals_inf * tau_chk + c_inf[k]
            im = int(np.argmin(vals_inf)); mv = float(vals_inf[im])
            if mv < -tol:
                cuts.append(('inf', float(tau_chk[im]), 0.0, mv))
            if mv < worst:
                worst = mv

            if not cuts:
                return Hp, Hd + max(0.0, -worst), lp_gap, max(0.0, -worst), it + 1
            cuts.sort(key=lambda x: x[3])
            add_fJ, add_fu, add_it = [], [], []
            for ct in cuts[:60]:
                if ct[0] == 'fin':
                    add_fJ.append(ct[1]); add_fu.append(ct[2])
                else:
                    add_it.append(ct[1])
            if add_fJ:
                self.fin_J = np.concatenate([self.fin_J, np.array(add_fJ, dtype=int)])
                self.fin_u = np.concatenate([self.fin_u, np.array(add_fu, dtype=float)])
            if add_it:
                self.inf_tau = np.concatenate([self.inf_tau, np.array(add_it, dtype=float)])
            self._rebuild_matrix()

        return Hp, Hd + max(0.0, -worst), lp_gap, max(0.0, -worst), max_cuts


def solve_b1_multi_R(lp, R_eps_list, xatol=1e-3):
    """Evaluate sqrt(H_+(beta)) once on a compact grid + bounded golden refinement per (R, eps0, eps1)."""
    H0, _, _ = lp.solve_H_fast(1.0, 0.0)
    b0_max = math.sqrt(2.0 * H0)

    # Exact analytic shortcut when only the isolated rho (u=1) lies inside [m_rho, Lam] (Theorem 2)
    in_us = lp.u_arr[lp.mask_in]
    if len(in_us) == 1 and abs(in_us[0] - 1.0) < 1e-12:
        out = []
        for R, eps0, eps1 in R_eps_list:
            s = R * math.sqrt(H0)
            if s < 1.0 - eps0 - 1e-12:
                out.append(None)
            else:
                b1_up = (1.0 + eps0 if s >= 1.0 + eps0 else s) + eps1
                b1_lo = (1.0 - eps0) - eps1
                out.append({'b1_min': b1_lo, 'b1_max': b1_up,
                            'beta_up': 1.0 if s >= 1.0 + eps0 else 0.0,
                            'beta_lo': 1.0, 'b0_max': b0_max})
        return out

    memo = {}
    def sH(b):
        key = round(float(b), 6)
        if key not in memo:
            H, _, _ = lp.solve_H_fast(float(b), +1.0)
            memo[key] = math.sqrt(H)
        return memo[key]

    bgrid = np.linspace(0.1, 1.15, 11)
    sh_grid = np.array([sH(b) for b in bgrid])

    out = []
    for R, eps0, eps1 in R_eps_list:
        if R * math.sqrt(H0) < 1.0 - eps0 - 1e-12:
            out.append(None)
            continue
        vals_up = bgrid + np.abs(bgrid) * eps0 + R * sh_grid
        iu = int(np.argmin(vals_up))
        lo_u = float(bgrid[max(0, iu - 1)]) if iu > 0 else -0.5
        hi_u = float(bgrid[min(len(bgrid) - 1, iu + 1)]) if iu < len(bgrid) - 1 else 2.2
        ru = minimize_scalar(lambda b: b + abs(b) * eps0 + R * sH(b),
                             bounds=(lo_u, hi_u), method='bounded', options={'xatol': xatol})

        vals_lo = -bgrid + np.abs(bgrid) * eps0 + R * sh_grid
        il = int(np.argmin(vals_lo))
        lo_l = float(bgrid[max(0, il - 1)]) if il > 0 else -0.5
        hi_l = float(bgrid[min(len(bgrid) - 1, il + 1)]) if il < len(bgrid) - 1 else 2.2
        rl = minimize_scalar(lambda b: -b + abs(b) * eps0 + R * sH(b),
                             bounds=(lo_l, hi_l), method='bounded', options={'xatol': xatol})

        out.append({'b1_min': -rl.fun - eps1, 'b1_max': ru.fun + eps1,
                    'beta_up': ru.x, 'beta_lo': rl.x, 'b0_max': b0_max})
    return out


def solve_model2_multi(lp, pairs, xatol=2e-3):
    """Evaluate Model 2 H_tail(t) once on a compact log-t grid + local refinement."""
    memo = {}
    def Ht(lt):
        key = round(float(lt), 5)
        if key not in memo:
            H, _, _ = lp.solve_H_tail_fast(math.exp(float(lt)))
            memo[key] = H
        return memo[key]
    lt_grid = np.linspace(0.0, 0.85, 8)
    ht_grid = np.array([Ht(lt) for lt in lt_grid])
    out = []
    for Cm1, Cp1 in pairs:
        vals = np.sqrt((Cm1 + np.exp(lt_grid) * Cp1) * ht_grid)
        im = int(np.argmin(vals))
        lo = float(lt_grid[max(0, im - 1)]) if im > 0 else -2.0
        hi = float(lt_grid[min(len(lt_grid) - 1, im + 1)]) if im < len(lt_grid) - 1 else 3.0
        opt = minimize_scalar(lambda lt: math.sqrt((Cm1 + math.exp(lt) * Cp1) * Ht(lt)),
                              bounds=(lo, hi), method='bounded', options={'xatol': xatol})
        out.append((opt.fun, math.exp(opt.x)))
    return out


# =============================================================================
# 3. 5-LOOP LARGE-N PQCD + OPE MATCHING MODULE
# =============================================================================

z3, z4, z5, z7 = float(zeta(3)), float(zeta(4)), float(zeta(5)), float(zeta(7))

# 5-loop pure-YM MS-bar beta function (Herzog et al., arXiv:1701.01404) at N->inf
BAR_BETA = np.array([
    (11.0 / 3.0) / 4.0,
    (34.0 / 3.0) / 16.0,
    (2857.0 / 54.0) / 64.0,
    ((150653.0 / 486.0 - 44.0 / 9.0 * z3) + (1.0 / 24.0) * (-80.0 / 9.0 + 704.0 / 3.0 * z3)) / 256.0,
    ((8296235.0 / 3888.0 - 1630.0 / 81.0 * z3 + 121.0 / 6.0 * z4 - 1045.0 / 9.0 * z5)
     + (1.0 / 24.0) * (-514.0 / 3.0 + 18716.0 / 3.0 * z3 - 968.0 * z4 - 15400.0 / 3.0 * z5)) / 1024.0,
])

# 5-loop non-singlet Adler function (Baikov, Chetyrkin, Kuhn, arXiv:1001.3606) at N->inf
C_ADLER = np.array([
    3.0 / 8.0,
    -3.0 / 128.0 + 0.5 * (123.0 / 32.0 - 11.0 * z3 / 4.0),
    -69.0 / 1024.0 + 0.25 * (-127.0 / 64.0 - 143.0 * z3 / 16.0 + 55.0 * z5 / 4.0)
        + 0.5 * (90445.0 / 3456.0 - 2737.0 * z3 / 144.0 - 55.0 * z5 / 24.0),
    (1.0 / 48.0) * (3.0 / 16.0 - z3 / 4.0 - 5.0 * z5 / 4.0)
        + (1.0 / 16.0) * (4157.0 / 2048.0 + 3.0 * z3 / 8.0)
        + (1.0 / 8.0) * (-253.0 / 32.0 - 139.0 * z3 / 128.0 + 2255.0 * z5 / 32.0 - 1155.0 * z7 / 16.0)
        + (1.0 / 4.0) * (-592141.0 / 18432.0 - 43925.0 * z3 / 384.0 + 6505.0 * z5 / 48.0 + 1155.0 * z7 / 32.0)
        + (1.0 / 2.0) * (52207039.0 / 248832.0 - 456223.0 * z3 / 3456.0 - 77995.0 * z5 / 1152.0
                         + 605.0 * z3**2 / 32.0 - 385.0 * z7 / 64.0),
])


def _build_rge_dense():
    b = BAR_BETA
    b0, b1, b2, b3 = b[0], b[1], b[2], b[3]
    L_ref = 34.0; ll = math.log(L_ref)
    a_ref = (1.0 / (b0 * L_ref) - (b1 / b0**3) * ll / L_ref**2
             + ((b1 / b0)**2 * (ll**2 - ll - 1.0) + b2 / b0) / (b0**3 * L_ref**3)
             + ((b1 / b0)**3 * (-ll**3 + 2.5 * ll**2 + 2.0 * ll - 0.5)
                - 3.0 * (b1 * b2 / b0**2) * ll + 0.5 * (b3 / b0)) / (b0**4 * L_ref**4))
    def rhs(L, y):
        a = y[0]; val = 0.0; p = a * a
        for bk in b:
            val -= bk * p; p *= a
        return [val]
    sol = solve_ivp(rhs, [L_ref, 1.2], [a_ref], rtol=1e-12, atol=1e-14,
                    method='DOP853', dense_output=True)
    return sol.sol


_RGE_SOL = _build_rge_dense()
_TH_FULL, _W_FULL = np.polynomial.legendre.leggauss(48)
_TH_FULL = _TH_FULL * math.pi; _W_FULL = _W_FULL * 0.5
_TH_POS, _W_POS = np.polynomial.legendre.leggauss(48)
_TH_POS = 0.5 * math.pi * (_TH_POS + 1.0); _W_POS = 0.5 * _W_POS


def bar_lam(mu_over_LMS):
    return float(_RGE_SOL(2.0 * math.log(mu_over_LMS))[0])


def FOPT_K(Lam_over_LMS, mu_over_Lam=1.0, order=4, ell=1, tail=False):
    if order == 0:
        return 1.0
    a_mu = bar_lam(mu_over_Lam * Lam_over_LMS)
    b0, b1, b2 = BAR_BETA[0], BAR_BETA[1], BAR_BETA[2]
    c1, c2, c3, c4 = C_ADLER[0], C_ADLER[1], C_ADLER[2], C_ADLER[3]
    L = -2.0 * math.log(mu_over_Lam) + 1j * _TH_FULL
    wt = 1.0 - ((-1)**ell) * np.exp((1j if not tail else -1j) * ell * _TH_FULL)
    D = np.ones_like(L, dtype=complex)
    if order >= 1:
        D += c1 * a_mu
    if order >= 2:
        D += (c2 - c1 * b0 * L) * (a_mu**2)
    if order >= 3:
        D += (c3 + c1 * (b0**2 * L**2 - b1 * L) - 2.0 * c2 * b0 * L) * (a_mu**3)
    if order >= 4:
        D += (c4 - 3.0 * c3 * b0 * L + c2 * (3.0 * b0**2 * L**2 - 2.0 * b1 * L)
              + c1 * (-b0**3 * L**3 + 2.5 * b0 * b1 * L**2 - b2 * L)) * (a_mu**4)
    val = np.sum(_W_FULL * wt * D)
    assert abs(val.imag) < 1e-13
    return float(val.real)


def CIPT_K(Lam_over_LMS, order=4, ell=1, tail=False):
    if order == 0:
        return 1.0
    a0 = bar_lam(Lam_over_LMS)
    b = BAR_BETA
    def rhs(th, y):
        a = y[0] + 1j * y[1]; val = 0j; p = a * a
        for bk in b:
            val -= 1j * bk * p; p *= a
        return [val.real, val.imag]
    sol = solve_ivp(rhs, [0.0, float(_TH_POS[-1])], [a0, 0.0],
                    t_eval=_TH_POS, rtol=1e-10, atol=1e-12, method='DOP853')
    a_pos = sol.y[0] + 1j * sol.y[1]
    D_pos = np.ones_like(a_pos, dtype=complex)
    p = a_pos.copy()
    for k in range(order):
        D_pos += C_ADLER[k] * p; p *= a_pos
    wt = 1.0 - ((-1)**ell) * np.exp((1j if not tail else -1j) * ell * _TH_POS)
    return float(np.sum(_W_POS * np.real(wt * D_pos)))


def pqcd_envelope(Lam, LMS_cent=0.297, LMS_err=0.019, tail=False):
    vals = []
    for lms in [LMS_cent - LMS_err, LMS_cent, LMS_cent + LMS_err]:
        r = Lam / lms
        vals.append(CIPT_K(r, order=4, tail=tail))
        mu_lo = max(0.7, 2.2 / r)
        for mu_r in [mu_lo, 1.0, math.sqrt(2.0), 2.0]:
            vals.append(FOPT_K(r, mu_r, order=4, tail=tail))
    r0 = Lam / LMS_cent
    f5 = FOPT_K(r0, 1.0, order=4, tail=tail)
    c5 = CIPT_K(r0, order=4, tail=tail)
    f4 = FOPT_K(r0, 1.0, order=3, tail=tail)
    c4 = CIPT_K(r0, order=3, tail=tail)
    vals.extend([f4, c4])
    a_lam = bar_lam(r0)
    d_g2 = 0.5 * 0.22 * BAR_BETA[0] * (a_lam**2) / (Lam**4)
    return {'fopt5': f5, 'cipt5': c5, 'fopt4': f4, 'cipt4': c4,
            'K_min': min(vals) - d_g2, 'K_max': max(vals) + d_g2,
            'd_g2': d_g2, 'bar_lam': a_lam}


def K_2606_2L(Lam):
    return 1.0 + 9.0 / (22.0 * math.log((Lam / 0.30) ** 2))


def bl_eps(Lam, fpi_val=0.07078, LMS=0.297, chi_F=1.0):
    a_lam = bar_lam(Lam / LMS)
    eps0 = chi_F * 18.0 * (math.pi**2) * a_lam * (fpi_val**2) / (Lam**2)
    return eps0, eps0 / (Lam**2)


# =============================================================================
# 4. WORKER FUNCTIONS FOR PARALLEL EXECUTION (CAPPED <= 16 CORES)
# =============================================================================

_WORKER_CACHES = {}


def _get_cache(n_max, J_cap):
    key = (n_max, J_cap)
    if key not in _WORKER_CACHES:
        _WORKER_CACHES[key] = NullCache(n_max, J_cap)
    return _WORKER_CACHES[key]


def _worker_b0_conv(Lam):
    c7 = _get_cache(7, 60)
    c8 = _get_cache(8, 45)
    c9 = _get_cache(9, 30)
    lp7 = BootstrapLP(c7, Lam**2)
    if Lam == 1.0:
        Hp7, _, g7 = lp7.solve_H_fast(1.0, 0.0)
        # Certified exactly for all J, u by exact rational CERT_N7 (M_7 = 194169/250000)
        Hc7 = float(CERT_N7[1])
        v7 = 0.0
    else:
        Hp7, Hc7, g7, v7, _ = lp7.certify_continuous('svz', 1.0, 0.0)
    Hp8, _, g8 = BootstrapLP(c8, Lam**2).solve_H_fast(1.0, 0.0)
    Hp9, _, g9 = BootstrapLP(c9, Lam**2).solve_H_fast(1.0, 0.0)
    return Lam, Hp7, Hc7, g7, v7, Hp8, g8, Hp9, g9


def _worker_b0_grid_point(args):
    tag, Lam, kw = args
    c9 = _get_cache(9, 30)
    H, _, g = BootstrapLP(c9, Lam**2, **kw).solve_H_fast(1.0, 0.0)
    assert g < 1e-10, f"LP gap too large for {tag} Lam={Lam}: g={g}"
    return tag, Lam, math.sqrt(2.0 * H)


def _worker_model1_point(args):
    cname, ckw, Lam, fpi_c, fpi_e = args
    c9 = _get_cache(9, 30)
    env = pqcd_envelope(Lam)
    lp = BootstrapLP(c9, Lam**2, n_u_in=18, n_u_out=14, **ckw)
    R_F5 = Lam * math.sqrt(env['fopt5']) / (2 * math.sqrt(6) * math.pi * fpi_c)
    R_C5 = Lam * math.sqrt(env['cipt5']) / (2 * math.sqrt(6) * math.pi * fpi_c)
    R_wd = Lam * math.sqrt(env['K_max']) / (2 * math.sqrt(6) * math.pi * (fpi_c - fpi_e))
    e0, e1 = bl_eps(Lam, fpi_c, 0.297, 1.0)
    rF, rC, rW, rBL = solve_b1_multi_R(lp, [(R_F5, 0, 0), (R_C5, 0, 0), (R_wd, 0, 0), (R_wd, e0, e1)])
    return cname, Lam, rF, rC, rW, rBL


def _worker_model2_point(args):
    Lam, fpi_c, fpi_e = args
    c9 = _get_cache(9, 30)
    S0 = Lam**2
    pref_c = 1.0 / (24.0 * (math.pi**2) * (fpi_c**2))
    pref_w = 1.0 / (24.0 * (math.pi**2) * ((fpi_c - fpi_e)**2))
    em = pqcd_envelope(Lam, tail=False)
    ep = pqcd_envelope(Lam, tail=True)
    Cm1_c = S0 * em['fopt5'] * pref_c; Cp1_c = (ep['fopt5'] / S0) * pref_c
    Cm1_w = S0 * em['K_max'] * pref_w; Cp1_w = (ep['K_max'] / S0) * pref_w
    lpA = BootstrapLP(c9, S0, n_u_in=18, n_u_out=14)
    bA_num, tA = solve_model2_multi(lpA, [(Cm1_c, Cp1_c)])[0]
    lpB = BootstrapLP(c9, S0, Delta2=(0.394, 0.478), M_even_min=1.137, n_u_in=18, n_u_out=14)
    (bB_c, tB), (bB_w, _) = solve_model2_multi(lpB, [(Cm1_c, Cp1_c), (Cm1_w, Cp1_w)])
    lpC = BootstrapLP(c9, S0, Delta2=0.436, M_even_min=1.195, M_rho_star=2.412, n_u_in=18, n_u_out=14)
    (bC_c, tC), _ = solve_model2_multi(lpC, [(Cm1_c, Cp1_c), (Cm1_w, Cp1_w)])
    return Lam, Cm1_c, Cp1_c, bA_num, tA, bB_c, bB_w, tB, bC_c, tC


def _worker_cert6_m1(args):
    cname, ckw, Lam, fpi_c = args
    c7 = _get_cache(7, 60)
    env = pqcd_envelope(Lam)
    R = Lam * math.sqrt(env['fopt5']) / (2 * math.sqrt(6) * math.pi * fpi_c)
    lp7 = BootstrapLP(c7, Lam**2, **ckw)
    r7 = solve_b1_multi_R(lp7, [(R, 0.0, 0.0)])[0]
    _, Hc_u, g_u, v_u, it_u = lp7.certify_continuous('svz', r7['beta_up'], +1.0)
    _, Hc_l, g_l, v_l, it_l = lp7.certify_continuous('svz', r7['beta_lo'], +1.0)
    b_up = r7['beta_up'] + R * math.sqrt(Hc_u)
    b_lo = r7['beta_lo'] - R * math.sqrt(Hc_l)
    return cname, Lam, b_lo, b_up, g_u, g_l, v_u, v_l, it_u, it_l


def _worker_crossing_scale(args):
    name, target, mode, ckw, fpi_dir, fpi_c, fpi_e = args
    c9 = _get_cache(9, 30)

    def b1_max_only(Lam):
        lp = BootstrapLP(c9, Lam**2, n_u_in=14, n_u_out=10, **ckw)
        if mode == '1L_dir':
            R = Lam / (2 * math.sqrt(6) * math.pi * fpi_dir)
        elif mode == 'F5':
            R = Lam * math.sqrt(pqcd_envelope(Lam)['fopt5']) / (2 * math.sqrt(6) * math.pi * fpi_c)
        else:
            R = Lam * math.sqrt(pqcd_envelope(Lam)['K_max']) / (2 * math.sqrt(6) * math.pi * (fpi_c - fpi_e))
        memo = {}
        def sH(b):
            key = round(float(b), 5)
            if key not in memo:
                memo[key] = math.sqrt(lp.solve_H_fast(float(b), +1.0)[0])
            return memo[key]
        # Convex objective b + R*sqrt(H_+(b)) achieves its global min on b in [0.15, 0.95]
        ru = minimize_scalar(lambda b: b + R * sH(b), bounds=(0.15, 0.95),
                             method='bounded', options={'xatol': 2e-3})
        return float(ru.fun)

    val = brentq(lambda L: b1_max_only(L) - target, 1.40, 2.25, xtol=1e-3)
    return name, mode, bool(ckw), val


def _worker_model2_nconv(args):
    nm, Cm1_17, Cp1_17 = args
    c_nm = _get_cache(nm, 40 if nm <= 7 else 30)
    lpB_nm = BootstrapLP(c_nm, 1.7**2, Delta2=(0.394, 0.478), M_even_min=1.137, n_u_in=16, n_u_out=12)
    bB_nm, tB_nm = solve_model2_multi(lpB_nm, [(Cm1_17, Cp1_17)])[0]
    return nm, bB_nm, tB_nm


def _worker_m1_extra(args):
    tag, Lam, R_list = args
    c9 = _get_cache(9, 30)
    lp = BootstrapLP(c9, Lam**2, n_u_in=18, n_u_out=14)
    return tag, solve_b1_multi_R(lp, R_list)


def _worker_cert6_m2(args):
    cname, ckw, Lam, fpi_c = args
    c7 = _get_cache(7, 60)
    S0 = Lam**2
    pref_c = 1.0 / (24.0 * (math.pi**2) * (fpi_c**2))
    em = pqcd_envelope(Lam, tail=False); ep = pqcd_envelope(Lam, tail=True)
    Cm1 = S0 * em['fopt5'] * pref_c; Cp1 = (ep['fopt5'] / S0) * pref_c
    lp7 = BootstrapLP(c7, S0, **ckw)
    _, tstar = solve_model2_multi(lp7, [(Cm1, Cp1)])[0]
    _, Hc_t, g_t, v_t, it_t = lp7.certify_continuous('tail', t=tstar)
    b_cert = math.sqrt((Cm1 + tstar * Cp1) * Hc_t)
    return cname, Lam, b_cert, g_t, v_t, it_t, tstar


# =============================================================================
# 5. MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t0 = time.time()
    print("=" * 84)
    print(f"PC-004376 STANDALONE VERIFICATION SUITE (workers={MAX_WORKERS}, BLAS=1)")
    print("=" * 84)

    cache7 = NullCache(n_max=7, J_cap=60)
    cache9 = NullCache(n_max=9, J_cap=30)
    fpi_c, fpi_e = 0.07078, 0.00267
    fpi_dir, fpi_dir_e = 0.0713, 0.0034
    fpi_ovl, fpi_ovl_e = 0.0774, 0.0070

    # -------------------------------------------------------------------------
    # CHECK 1: Exact algebraic identities & analytic benchmarks
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Exact null-constraint algebra & analytic constants")
    for J in range(61):
        lhs = 4 - J * (J + 1) - int(Y_null_exact(2, 1, J))
        rhs = 4 if (J % 2 == 0) else 0
        assert lhs == rhs, f"Identity failed at J={J}: {lhs} != {rhs}"

    lp_even = BootstrapLP(cache7, 1.7**2, Delta2=0.436, M_even_min=1.195, use_raw_Delta2=False)
    lp_raw = BootstrapLP(cache7, 1.7**2, Delta2=0.436, M_even_min=1.195, use_raw_Delta2=True)
    H_even, _, g_even = lp_even.solve_H_fast(1.0, 0.0)
    H_raw, _, g_raw = lp_raw.solve_H_fast(1.0, 0.0)
    row_ident_err = float(np.max(np.abs(
        lp_raw.d2_arr - lp_even.d2_arr - (lp_even.A_eq[2, :] * lp_even.rscale[2] * lp_even.cscale * cache7.row_ref[0])
    )))
    assert row_ident_err < 1e-12 and abs(H_even - H_raw) < 1e-11
    assert g_even < 1e-12 and g_raw < 1e-12

    H_su = (math.log(512.0) - 6.0) / (1.0 - math.log(2.0))
    b_su = math.sqrt(2.0 * H_su)
    assert abs(b_su - 1.24633387) < 1e-7
    print(f"  PASS: 4 - J(J+1) - Y(2,1,J) = 4*1_{{J even}} verified for J=0..60;")
    print(f"        row_ident_err = {row_ident_err:.2e}, LP Delta2 diff = {abs(H_even - H_raw):.2e}, "
          f"su-pole = {b_su:.8f}, H_su = {H_su:.8f}")

    # -------------------------------------------------------------------------
    # CHECK 2: 5-loop large-N pQCD + OPE vanishing theorem (Table 1)
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] 5-loop large-N pQCD Adler/beta coefficients, LO OPE vanishing & Table 1")
    for d in [2, 3, 4, 5]:
        I_m1 = np.sum(_W_FULL * (1.0 + np.exp(1j * _TH_FULL)) * np.exp(-1j * d * _TH_FULL))
        I_p1 = np.sum(_W_FULL * (1.0 + np.exp(-1j * _TH_FULL)) * np.exp(-1j * d * _TH_FULL))
        assert abs(I_m1) < 1e-14 and abs(I_p1) < 1e-14
    assert abs(BAR_BETA[0] - 11.0 / 12.0) < 1e-15
    assert abs(BAR_BETA[1] - 17.0 / 24.0) < 1e-15
    assert abs(BAR_BETA[2] - 2857.0 / 3456.0) < 1e-15
    assert abs(C_ADLER[0] - 0.375) < 1e-15
    assert abs(C_ADLER[1] - 0.24560926) < 1e-7
    assert abs(C_ADLER[2] - 0.78847005) < 1e-7
    assert abs(C_ADLER[3] - 1.92002503) < 1e-7

    LMS_mrho = 0.639 / (1.2068 * 1.783)
    dLMS_mrho = LMS_mrho * math.sqrt((0.036 / 0.639)**2 + (0.0046 / 1.2068)**2 + (0.047 / 1.783)**2)
    butti_LMS = 0.6375 / (1.2068 * 1.783)
    dbutti_LMS = butti_LMS * math.sqrt((0.0088 / 0.6375)**2 + (0.0046 / 1.2068)**2 + (0.047 / 1.783)**2)
    assert abs(LMS_mrho - 0.2970) < 5e-4 and abs(dLMS_mrho - 0.0185) < 5e-4

    print(f"  {'Lam/M':>6} | {'bar_lam':>7} | {'2606_2L':>7} | {'FOPT4':>7} | {'FOPT5':>7} | {'CIPT5':>7} | "
          f"{'[K_min, K_max]':>17} | {'dK_G2':>7} | {'K+1^UV':>7} | {'eps0_BL':>7}")
    for Lam in [1.2, 1.4, 1.7, 2.0, 2.412, 3.0, 4.0, 6.0, 10.0]:
        env = pqcd_envelope(Lam)
        env_uv = pqcd_envelope(Lam, tail=True)
        e0_bl, _ = bl_eps(Lam, fpi_c, 0.297, 1.0)
        assert env['K_min'] <= env['cipt5'] <= env['fopt5'] <= env['K_max']
        print(f"  {Lam:6.3f} | {env['bar_lam']:7.4f} | {K_2606_2L(Lam):7.4f} | {env['fopt4']:7.4f} | "
              f"{env['fopt5']:7.4f} | {env['cipt5']:7.4f} | [{env['K_min']:.4f}, {env['K_max']:.4f}] | "
              f"{env['d_g2']:7.5f} | {env_uv['fopt5']:7.4f} | {e0_bl:7.4f}")
    print(f"  PASS: LO OPE vanishing (<1e-14), 5L Adler/beta verified; "
          f"LMS/m_rho = {LMS_mrho:.4f} +/- {dLMS_mrho:.4f} (Butti upd: {butti_LMS:.4f} +/- {dbutti_LMS:.4f})")

    # -------------------------------------------------------------------------
    # CHECK 3: Theorem 3 (Model 2) — EXACT RATIONAL ALL-J ALL-u DUAL CERTIFICATES
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] Theorem 3 (Model 2): EXACT rational all-J, all-u dual certificates (n_0=3, 5, 7)")
    t_thm3 = time.time()

    # 3a. Exact n_0 = 3 pen-and-paper integer certificate + exact matching rational primal
    _, M3, lams3 = CERT_N3
    lam_Y21, lam_X31, lam_Y31 = lams3[0][1], lams3[1][1], lams3[2][1]
    assert M3 == Fraction(81, 103)
    for J in range(201):
        q = J * (J + 1)
        A = int(2060 * M3)
        B = int(2060 * lam_Y21 * Y_null_exact(2, 1, J))
        C = int(2060 * (lam_X31 * X_null_exact(3, 1, J) + lam_Y31 * Y_null_exact(3, 1, J)))
        assert A == 1620
        if J == 0:
            assert (B, C) == (0, 0)
        elif J == 1:
            assert (B, C) == (576, -136) and A + B + C == 2060
            # F(1,u) = 8 u (72 - 17 u) / 2060 >= 0; P1(u) - u^2 = 4(1-u)(405 + 549 u) / 2060 >= 0
        elif J == 2:
            assert (B, C) == (-1728, 108) and A + B + C == 0
        elif J == 3:
            assert (B, C) == (-2304, 684) and A + B + C == 0
        elif J == 4:
            assert (B, C) == (-5760, 5120) and B * B - 4 * A * C == 0
        else:
            disc = B * B - 4 * A * C
            assert C > 0 and disc < 0
            if J % 2 == 0:
                assert disc == 27216 * q * (20 - q)
            else:
                assert disc == -27216 * q * q + 347328 * q + 627264
    # Exact P_inf(tau): 2060 P_inf(tau) = 1620 - 288 tau + 17 tau^2; disc = 288^2 - 4*1620*17 = -27216 < 0
    assert 288**2 - 4 * 1620 * 17 == -27216 < 0
    # Verify exact matching rational primal for n_max = 3:
    primal_n3 = [
        (1, Fraction(1), Fraction(81, 103)),
        (2, Fraction(1), Fraction(1665, 12257)),
        (3, Fraction(1), Fraction(63, 1751)),
        (4, Fraction(9, 16), Fraction(512, 12257)),
    ]
    assert sum(w for _, _, w in primal_n3) == 1
    assert sum(w * u * Y_null_exact(2, 1, J) for J, u, w in primal_n3) == 0
    assert sum(w * (u**2) * X_null_exact(3, 1, J) for J, u, w in primal_n3) == 0
    assert sum(w * (u**2) * Y_null_exact(3, 1, J) for J, u, w in primal_n3) == 0
    assert all(w > 0 for _, _, w in primal_n3)
    print(f"  PASS [n_0=3]: Exact pen-and-paper integer certificate & matching primal proved H_tail(n=3) = max(81/103, 1/t) identically!")
    print(f"                M_3 = 81/103 = {float(M3):.10f} (excess over H_su = {float(M3)-H_su:+.3e}, sqrt_ratio = {math.sqrt(float(M3)/H_su):.8f})")

    # 3b. Exact rational Sturm + Bernstein all-J certificate at n_0 = 5 (J0 = 10)
    n5, M5, J0_5, lams5 = CERT_N5
    assert verify_exact_rational_dual_certificate(n5, M5, lams5, J0_5)
    print(f"  PASS [n_0=5]: Exact Q[u,tau] Sturm (J=0..{J0_5-1}) + Bernstein-in-1/q (all J>={J0_5}) certificate verified!")
    print(f"                M_5 = {M5} = {float(M5):.10f} (excess over H_su = {float(M5)-H_su:+.3e}, sqrt_ratio = {math.sqrt(float(M5)/H_su):.8f})")

    # 3c. Exact rational Sturm + Bernstein all-J certificate at n_0 = 7 (J0 = 16)
    n7, M7, J0_7, lams7 = CERT_N7
    assert verify_exact_rational_dual_certificate(n7, M7, lams7, J0_7)
    print(f"  PASS [n_0=7]: Exact Q[u,tau] Sturm (J=0..{J0_7-1}) + Bernstein-in-1/q (all J>={J0_7}) certificate verified in {time.time()-t_thm3:.2f}s!")
    print(f"                M_7 = {M7} = {float(M7):.10f} (excess over H_su = {float(M7)-H_su:+.3e}, sqrt_ratio = {math.sqrt(float(M7)/H_su):.9f})")

    # 3d. Numerical check of finite-n_max progression of H_0(1; n_max) and H_tail^{(A)}(t; S0; n_max)
    print("  Finite-n_max progression of H_0(1; n_max) and H_tail^{(A)}(t; S0=1.7^2; n_max):")
    for nm in [3, 4, 5, 6, 7, 8, 9]:
        c_nm = NullCache(nm, 60 if nm <= 7 else (45 if nm == 8 else 30))
        H0_nm, _, _ = BootstrapLP(c_nm, 1.0).solve_H_fast(1.0, 0.0)
        lp_t = BootstrapLP(c_nm, 1.7**2, n_u_in=16, n_u_out=12)
        max_diff_H0 = max(abs(lp_t.solve_H_tail_fast(tv)[0] - max(H0_nm, 1.0 / tv))
                          for tv in [0.8, 1.2, 1.0 / H_su, 1.5, 3.0])
        assert H0_nm >= H_su - 1e-10
        if nm >= 3:
            assert H0_nm <= float(M3) + 1e-9
        if nm >= 5:
            assert H0_nm <= float(M5) + 1e-9
        if nm >= 7:
            assert H0_nm <= float(M7) + 1e-9
        print(f"    n_max={nm}: H_0(1)={H0_nm:.10f} (excess over H_su={H0_nm-H_su:+.3e}) | max|H_tail - max(H_0,1/t)|={max_diff_H0:.2e}")

    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as pool:
        # ---------------------------------------------------------------------
        # CHECK 4: 2606.19420 baseline, n_max={7,8,9} convergence, Theorem 1, & Table 2
        # ---------------------------------------------------------------------
        print("\n[CHECK 4] arXiv:2606.19420 baseline, n_max={7,8,9} convergence, Theorem 1 & Table 2")
        b0_conv_res = list(pool.map(_worker_b0_conv, [1.0, 1.24, 1.7, 2.412, 3.0, 6.0]))
        for Lam, Hp7, Hc7, g7, v7, Hp8, g8, Hp9, g9 in b0_conv_res:
            b7, b7c, b8, b9 = math.sqrt(2 * Hp7), math.sqrt(2 * Hc7), math.sqrt(2 * Hp8), math.sqrt(2 * Hp9)
            assert g7 < 1e-12 and g8 < 1e-12 and g9 < 1e-12
            assert b7 + 1e-5 >= b8 and b8 + 1e-5 >= b9
            if Lam == 1.0:
                assert abs(b9 - b_su) < 1e-5 and v7 == 0.0
            if Lam in (1.24, 1.7, 3.0):
                assert v7 < 1e-7
            tag_cert = "exact-Q" if Lam == 1.0 else f"viol={v7:.1e}"
            print(f"  Lam={Lam:5.3f}: b0_max n=7 [{b7:.6f}, {b7c:.6f}] ({tag_cert}) | n=8 {b8:.6f} | n=9 {b9:.6f} (LPgap={g9:.1e})")

        # Verify Theorem 1 (analytic no-NC bound) against numerical zero-NC LP:
        Lam_test = 1.7; S0_t = Lam_test**2; R_test = Lam_test / (2 * math.sqrt(6) * math.pi * fpi_dir)
        b1_noNC_hi = 0.5 * (1 + 1 / S0_t) + 0.5 * (1 - 1 / S0_t) * R_test
        b1_noNC_lo = 0.5 * (1 + 1 / S0_t) - 0.5 * (1 - 1 / S0_t) * R_test
        lp_noNC = BootstrapLP(NullCache(1, 10), S0_t)
        r_noNC = solve_b1_multi_R(lp_noNC, [(R_test, 0.0, 0.0)], xatol=1e-5)[0]
        assert abs(b1_noNC_hi - r_noNC['b1_max']) < 1e-4 and abs(b1_noNC_lo - r_noNC['b1_min']) < 1e-4
        print(f"  Theorem 1 (no-NC at Lam=1.7, 1L): analytic=[{b1_noNC_lo:.4f}, {b1_noNC_hi:.4f}] vs LP=[{r_noNC['b1_min']:.4f}, {r_noNC['b1_max']:.4f}]")

        # 1-loop baseline b1 at Lam=1.24, 1.70, 2.00 + BC+GMOR 1L at 1.70 + Overlap TEK 5L at 1.70 (parallel):
        R_1L_124_dir = 1.24 / (2 * math.sqrt(6) * math.pi * fpi_dir)
        R_1L_170_dir = 1.70 / (2 * math.sqrt(6) * math.pi * fpi_dir)
        R_1L_200_dir = 2.00 / (2 * math.sqrt(6) * math.pi * fpi_dir)
        R_1L_170_bc  = 1.70 / (2 * math.sqrt(6) * math.pi * fpi_c)
        env_170 = pqcd_envelope(1.70)
        R_F5_170_ovl = 1.70 * math.sqrt(env_170['fopt5']) / (2 * math.sqrt(6) * math.pi * fpi_ovl)
        extra_res = dict(pool.map(_worker_m1_extra, [
            ('124', 1.24, [(R_1L_124_dir, 0, 0)]),
            ('170', 1.70, [(R_1L_170_dir, 0, 0), (R_1L_170_bc, 0, 0), (R_F5_170_ovl, 0, 0)]),
            ('200', 2.00, [(R_1L_200_dir, 0, 0)]),
        ]))
        r_1L_124 = extra_res['124'][0]
        r_1L_170, r_1L_170_bc, r_F5_170_ovl = extra_res['170']
        r_1L_200 = extra_res['200'][0]
        assert r_1L_200['b1_min'] > 0.0
        print(f"  1-loop baseline (fpi=0.0713): Lam=1.24 -> [{r_1L_124['b1_min']:.3f}, {r_1L_124['b1_max']:.3f}], "
              f"Lam=1.70 -> [{r_1L_170['b1_min']:.3f}, {r_1L_170['b1_max']:.3f}], Lam=2.00 -> b1_min={r_1L_200['b1_min']:.4f} (>0)")
        print(f"  1-loop BC+GMOR (0.07078) at Lam=1.70: [{r_1L_170_bc['b1_min']:.3f}, {r_1L_170_bc['b1_max']:.3f}] | "
              f"Overlap TEK 5L FOPT at Lam=1.70: [{r_F5_170_ovl['b1_min']:.3f}, {r_F5_170_ovl['b1_max']:.3f}]")

        # Compute full Table 2 (all 7 rows x all 5 columns) in parallel
        lam_grid = np.array([1.001, 1.06, 1.12, 1.18, 1.24, 1.30, 1.38, 1.50, 1.70, 2.00, 2.40])
        grid_tasks = []
        for L in lam_grid:
            grid_tasks.append(('A', float(L), {}))
            grid_tasks.append(('Bc', float(L), dict(Delta2=0.436, M_even_min=1.195)))
            grid_tasks.append(('Bb', float(L), dict(Delta2=(0.394, 0.478), M_even_min=1.137)))
        grid_tasks.append(('Cc_bel', 1.5, dict(Delta2=0.436, M_even_min=1.195, M_rho_star=2.412)))
        grid_tasks.append(('Cb_bel', 1.5, dict(Delta2=(0.394, 0.478), M_even_min=1.137, M_rho_star=2.268)))

        grid_res = list(pool.map(_worker_b0_grid_point, grid_tasks))
        b0_map = {'A': {}, 'Bc': {}, 'Bb': {}}
        b0_Cc_bel = b0_Cb_bel = None
        for tag, L, val in grid_res:
            if tag in b0_map:
                b0_map[tag][L] = val
            elif tag == 'Cc_bel':
                b0_Cc_bel = val
            else:
                b0_Cb_bel = val
        b0_A = np.array([b0_map['A'][float(L)] for L in lam_grid])
        b0_Bc = np.array([b0_map['Bc'][float(L)] for L in lam_grid])
        b0_Bb = np.array([b0_map['Bb'][float(L)] for L in lam_grid])

        def lmin(b0g, fpi_val, K_mode, mrs=None, b0bel=None):
            def fn(Lam):
                b0m = b0bel if (mrs is not None and Lam < mrs) else float(np.interp(Lam, lam_grid, b0g))
                if K_mode == '1L': K = 1.0
                elif K_mode == '2606_2L': K = K_2606_2L(Lam)
                elif K_mode == 'F5': K = FOPT_K(Lam / 0.297, 1.0, 4)
                elif K_mode == 'C5': K = CIPT_K(Lam / 0.297, 4)
                elif K_mode == 'Kmax': K = pqcd_envelope(Lam)['K_max']
                elif K_mode == 'Kmin': K = pqcd_envelope(Lam)['K_min']
                return b0m - 4 * math.sqrt(3) * math.pi * fpi_val / (Lam * math.sqrt(K))
            return 1.001 if fn(1.001) >= 0 else brentq(fn, 1.001, 2.40, xtol=1e-4)

        table2_specs = [
            ("Config A, Wilson direct 0.0713(34)",    b0_A,  fpi_dir, fpi_dir_e, True,  None,  None),
            ("Config A, Wilson BC+GMOR 0.07078(267)", b0_A,  fpi_c,   fpi_e,     True,  None,  None),
            ("Config A, Overlap TEK 0.0774(70)",      b0_A,  fpi_ovl, fpi_ovl_e, True,  None,  None),
            ("Config B (1sig TEK box)",               b0_Bb, fpi_c,   fpi_e,     False, None,  None),
            ("Config B (central TEK)",                b0_Bc, fpi_c,   fpi_e,     False, None,  None),
            ("Config C (1sig TEK box, rho*>=2.268)",  b0_Bb, fpi_c,   fpi_e,     False, 2.268, b0_Cb_bel),
            ("Config C (central TEK, rho*=2.412)",    b0_Bc, fpi_c,   fpi_e,     False, 2.412, b0_Cc_bel),
        ]
        print(f"  Table 2 (Lambda_min / m_rho, n_max=9):")
        print(f"  {'Configuration':40s} | {'1L':>6} | {'2606 2L':>7} | {'5L FOPT':>7} | {'5L CIPT':>7} | {'Full 1sig Band':>15}")
        t2_out = {}
        for label, b0g, fv, fe, do2L, mrs, bbel in table2_specs:
            v1 = lmin(b0g, fv, '1L', mrs, bbel)
            v2 = lmin(b0g, fv, '2606_2L', mrs, bbel) if do2L else None
            vF = lmin(b0g, fv, 'F5', mrs, bbel)
            vC = lmin(b0g, fv, 'C5', mrs, bbel)
            vlo = lmin(b0g, fv - fe, 'Kmax', mrs, bbel)
            vhi = lmin(b0g, fv + fe, 'Kmin', mrs, bbel)
            t2_out[label] = (v1, v2, vF, vC, vlo, vhi)
            s2 = f"{v2:7.3f}" if v2 is not None else "    ---"
            print(f"  {label:40s} | {v1:6.3f} | {s2} | {vF:7.3f} | {vC:7.3f} | [{vlo:.3f}, {vhi:.3f}]")

        l_2606_1L = t2_out["Config A, Wilson direct 0.0713(34)"][0]
        l_2606_1L_lo = lmin(b0_A, fpi_dir - fpi_dir_e, '1L')
        l_2606_1L_hi = lmin(b0_A, fpi_dir + fpi_dir_e, '1L')
        l_2606_2L = t2_out["Config A, Wilson direct 0.0713(34)"][1]
        assert abs(l_2606_1L - 1.239) < 0.005 and abs(l_2606_2L - 1.157) < 0.005
        assert t2_out["Config C (1sig TEK box, rho*>=2.268)"][2] > t2_out["Config B (1sig TEK box)"][2] > t2_out["Config A, Wilson BC+GMOR 0.07078(267)"][2]
        print(f"  PASS: 2606 repro 1L={l_2606_1L:.3f} +/- {0.5*(l_2606_1L_hi-l_2606_1L_lo):.3f} (pub 1.24 +/- 0.06), "
              f"2L={l_2606_2L:.3f} ({l_2606_2L*775.26:.0f} MeV, pub ~900 MeV)")

        # ---------------------------------------------------------------------
        # CHECK 5: Two-sided b1 m_rho^2 bounds (Model 1 SVZ), Theorem 2 & Table 3
        # ---------------------------------------------------------------------
        print("\n[CHECK 5] Two-sided b1 m_rho^2 bounds across Config A, B, C (n_max=9, Table 3 Model 1)")
        m1_lams = [1.24, 1.4, 1.7, 2.0, 2.268, 2.412, 3.0, 6.0]
        m1_configs = [
            ("Config A (2606 baseline)",             dict(),                                                          m1_lams),
            ("Config B (TEK 1sig box)",              dict(Delta2=(0.394, 0.478), M_even_min=1.137),                   m1_lams),
            ("Config C (TEK 1sig box, rho*>=2.268)", dict(Delta2=(0.394, 0.478), M_even_min=1.137, M_rho_star=2.268), m1_lams),
            ("Config C (TEK central, rho*=2.412)",   dict(Delta2=0.436, M_even_min=1.195, M_rho_star=2.412),          [2.412, 2.58]),
        ]
        m1_tasks = [(cn, kw, L, fpi_c, fpi_e) for cn, kw, llist in m1_configs for L in llist]
        m1_res = list(pool.map(_worker_model1_point, m1_tasks))

        m1_by_cfg = {}
        for cn, L, rF, rC, rW, rBL in m1_res:
            m1_by_cfg.setdefault(cn, []).append((L, rF, rC, rW, rBL))

        for cn, _, _ in m1_configs:
            print(f"  --- {cn} ---")
            for L, rF, rC, rW, rBL in m1_by_cfg[cn]:
                assert rF is not None and rW['b1_max'] >= rF['b1_max'] - 1e-4 and rBL['b1_max'] >= rW['b1_max'] - 1e-4
                if "rho*>=2.268" in cn and L < 2.268:
                    assert abs(rF['b1_min'] - 1.0) < 1e-9 and abs(rF['b1_max'] - 1.0) < 1e-9
                print(f"    Lam={L:5.3f}: FOPT5=[{rF['b1_min']:6.3f}, {rF['b1_max']:6.3f}] | "
                      f"CIPT5=[{rC['b1_min']:6.3f}, {rC['b1_max']:6.3f}] | "
                      f"1sig=[{rW['b1_min']:6.3f}, {rW['b1_max']:6.3f}] | "
                      f"+BL=[{rBL['b1_min']:6.3f}, {rBL['b1_max']:6.3f}]")

        mapB = {L: rF for L, rF, _, _, _ in m1_by_cfg["Config B (TEK 1sig box)"]}
        mapC = {L: rF for L, rF, _, _, _ in m1_by_cfg["Config C (TEK 1sig box, rho*>=2.268)"]}
        max_bc_diff = max(max(abs(mapB[L]['b1_max'] - mapC[L]['b1_max']),
                              abs(mapB[L]['b1_min'] - mapC[L]['b1_min'])) for L in [2.268, 2.412, 3.0, 6.0])
        assert max_bc_diff < 1e-4
        print(f"  PASS: Theorem 2 verified (exact VMD collapse below m_rho*, max |Config B - Config C| above m_rho* = {max_bc_diff:.2e})")

        # ---------------------------------------------------------------------
        # CHECK 6: Model 2 (F(s)-UV-free) certified Config A & finite-n_max TEK bounds (Table 3 Model 2)
        # ---------------------------------------------------------------------
        print("\n[CHECK 6] Model 2 (F(s)-UV-truncation-free) certified Config A & finite-n_max TEK bounds (Table 3 Model 2)")
        m2_lams = [1.2, 1.4, 1.7, 2.0, 2.412, 3.0]
        m2_res = list(pool.map(_worker_model2_point, [(L, fpi_c, fpi_e) for L in m2_lams]))

        print(f"  {'Lam/M':>6} | {'A(M3=81/103)':>12} | {'A(M5 cert)':>10} | {'A(M7 cert)':>10} | {'A(H_su ref)':>11} | "
              f"{'A(LP n=9)':>9} | {'B(1sig box)':>11} | {'B(full 1s)':>10} | {'C(cent)':>8}")
        for Lam, Cm1_c, Cp1_c, bA_num, tA, bB_c, bB_w, tB, bC_c, tC in m2_res:
            bA_M3 = math.sqrt(float(M3) * Cm1_c + Cp1_c)
            bA_M5 = math.sqrt(float(M5) * Cm1_c + Cp1_c)
            bA_M7 = math.sqrt(float(M7) * Cm1_c + Cp1_c)
            bA_su = math.sqrt(H_su * Cm1_c + Cp1_c)
            assert bA_su - 1e-6 <= bA_num <= bA_M7 + 5e-4
            assert bA_M7 <= bA_M5 <= bA_M3
            assert bC_c <= bB_c + 1e-4 <= bA_M7 + 1e-4
            print(f"  {Lam:6.3f} | {bA_M3:12.4f} | {bA_M5:10.4f} | {bA_M7:10.4f} | {bA_su:11.4f} | "
                  f"{bA_num:9.4f} | {bB_c:11.4f} | {bB_w:10.4f} | {bC_c:8.4f}")

        em17 = pqcd_envelope(1.7, tail=False); ep17 = pqcd_envelope(1.7, tail=True)
        pref_c = 1.0 / (24.0 * (math.pi**2) * (fpi_c**2))
        Cm1_17 = (1.7**2) * em17['fopt5'] * pref_c; Cp1_17 = (ep17['fopt5'] / (1.7**2)) * pref_c
        conv_B = list(pool.map(_worker_model2_nconv, [(nm, Cm1_17, Cp1_17) for nm in [3, 5, 7, 9]]))
        for i in range(len(conv_B) - 1):
            assert conv_B[i][1] + 5e-4 >= conv_B[i + 1][1]
        print("  Model 2 Config B (1sig box, Lam=1.7) n_max convergence: " +
              ", ".join(f"n={nm}: {val:.4f} (t*={tv:.2f})" for nm, val, tv in conv_B))

        # ---------------------------------------------------------------------
        # CHECK 7: Continuous-spectrum primal-dual certificates (n_max=7)
        # ---------------------------------------------------------------------
        print("\n[CHECK 7] Continuous-spectrum dual certificates over J=0..60, u in [0,1], J->inf tau (n_max=7)")
        m1_cert_tasks = [
            ("Config A",               dict(),                                                            1.7, fpi_c),
            ("Config B (TEK box)",     dict(Delta2=(0.394, 0.478), M_even_min=1.137),                     1.7, fpi_c),
            ("Config B (TEK box)",     dict(Delta2=(0.394, 0.478), M_even_min=1.137),                     3.0, fpi_c),
            ("Config C (TEK central)", dict(Delta2=0.436, M_even_min=1.195, M_rho_star=2.412),            3.0, fpi_c),
        ]
        m2_cert_tasks = [
            ("Config B (TEK box)",     dict(Delta2=(0.394, 0.478), M_even_min=1.137),                     1.7, fpi_c),
            ("Config C (TEK 1sig)",    dict(Delta2=(0.394, 0.478), M_even_min=1.137, M_rho_star=2.268),   3.0, fpi_c),
        ]
        c6_m1 = list(pool.map(_worker_cert6_m1, m1_cert_tasks))
        c6_m2 = list(pool.map(_worker_cert6_m2, m2_cert_tasks))
        for cname, Lam, b_lo, b_up, g_u, g_l, v_u, v_l, it_u, it_l in c6_m1:
            assert v_u < 1e-7 and v_l < 1e-7 and g_u < 1e-11 and g_l < 1e-11
            print(f"  [Model 1] {cname:24s} Lam={Lam:4.2f}: b1 in [{b_lo:.6f}, {b_up:.6f}] (up_viol={v_u:.1e}, lo_viol={v_l:.1e}, it={it_u}/{it_l})")
        for cname, Lam, b_cert, g_t, v_t, it_t, tstar in c6_m2:
            assert v_t < 1e-7 and g_t < 1e-11
            print(f"  [Model 2] {cname:24s} Lam={Lam:4.2f}: |b1 m_rho^2| <= {b_cert:.6f} (viol={v_t:.1e}, it={it_t}, t*={tstar:.2f})")

        # ---------------------------------------------------------------------
        # CHECK 8: Benchmarks (PDG, GTB 2611.16824), Crossing Scales & DeGrand 2412.14143 Fits
        # ---------------------------------------------------------------------
        print("\n[CHECK 8] Benchmarks, crossing scales Lambda_cross/m_rho & DeGrand (arXiv:2412.14143) fits")
        b1_pdg = 6.703 / 6.0; db1_pdg = 0.082 / 6.0
        b1_gtb_tek = 6.05 / (96 * math.pi**2 * fpi_c**2)
        db1_gtb_tek = b1_gtb_tek * math.sqrt((0.65 / 6.05)**2 + (2 * fpi_e / fpi_c)**2)
        fpi_gtb = 0.42 * 0.140 / 0.78
        dfpi_gtb = fpi_gtb * math.sqrt((0.04 / 0.42)**2 + (0.05 / 0.78)**2)
        b1_gtb_fpi = 6.05 / (96 * math.pi**2 * fpi_gtb**2)
        db1_gtb_fpi = b1_gtb_fpi * math.sqrt((0.65 / 6.05)**2 + (2 * dfpi_gtb / fpi_gtb)**2)
        b1_gtb_dir = (0.473 / (0.19732698**2)) * (0.78**2) / 6.0
        db1_gtb_dir = b1_gtb_dir * math.sqrt((0.061 / 0.473)**2 + (2 * 0.05 / 0.78)**2)
        assert abs(b1_pdg - 1.1172) < 1e-4
        assert abs(b1_gtb_tek - 1.2747) < 1e-3 and abs(db1_gtb_tek - 0.167) < 2e-3
        assert abs(b1_gtb_fpi - 1.124) < 2e-3 and abs(db1_gtb_fpi - 0.285) < 3e-3
        assert abs(b1_gtb_dir - 1.2316) < 1e-3 and abs(db1_gtb_dir - 0.224) < 2e-3
        print(f"  Benchmarks: VMD=1.000 | PDG(N=3)={b1_pdg:.4f}+/-{db1_pdg:.4f} | "
              f"GTB(ell6+TEK)={b1_gtb_tek:.3f}+/-{db1_gtb_tek:.3f} | "
              f"GTB(ell6+GTB_fpi)={b1_gtb_fpi:.3f}+/-{db1_gtb_fpi:.3f} | "
              f"GTB(direct)={b1_gtb_dir:.3f}+/-{db1_gtb_dir:.3f}")

        ckw_B = dict(Delta2=(0.394, 0.478), M_even_min=1.137)
        cross_specs = [
            (f"PDG ({b1_pdg:.4f})", b1_pdg),
            (f"GTB ell6+TEK ({b1_gtb_tek:.4f})", b1_gtb_tek),
            (f"GTB direct ({b1_gtb_dir:.4f})", b1_gtb_dir),
        ]
        cross_tasks = []
        for name, target in cross_specs:
            for mode, ckw in [('1L_dir', {}), ('F5', {}), ('1sig', {}), ('F5', ckw_B)]:
                cross_tasks.append((name, target, mode, ckw, fpi_dir, fpi_c, fpi_e))
        cross_res = list(pool.map(_worker_crossing_scale, cross_tasks))
        cross_map = {(name, mode, isB): val for name, mode, isB, val in cross_res}
        for name, _ in cross_specs:
            print(f"  Crossing Lam_cross/m_rho [{name:21s}]: "
                  f"A(1L)={cross_map[(name,'1L_dir',False)]:.3f}, "
                  f"A(5L)={cross_map[(name,'F5',False)]:.3f}, "
                  f"A(1sig)={cross_map[(name,'1sig',False)]:.3f}, "
                  f"B(5L)={cross_map[(name,'F5',True)]:.3f}")

    # Published Tables I-IV of T. DeGrand (arXiv:2412.14143), 16^3 x 48, p0 = pi/8
    p0 = 2.0 * math.pi / 16.0
    degrand = {
        3: dict(mPS=0.328, mV=0.531, dmV=0.005, Elatt={0: 0.325, 1: 0.497, 2: 0.649, 3: 0.759, 4: 0.89},
                pts=[(1, 0.73, 0.03, 0.68, 0.05), (2, 0.51, 0.09, 0.58, 0.10), (3, 0.51, 0.05, 0.53, 0.09), (4, 0.36, 0.07, 0.30, 0.08)]),
        4: dict(mPS=0.341, mV=0.529, dmV=0.003, Elatt={0: 0.339, 1: 0.532, 2: 0.650, 3: 0.798, 4: 0.90},
                pts=[(1, 0.57, 0.03, 0.68, 0.04), (2, 0.48, 0.02, 0.48, 0.03), (3, 0.52, 0.06, 0.51, 0.08), (4, 0.27, 0.09, 0.36, 0.12)]),
        5: dict(mPS=0.323, mV=0.534, dmV=0.003, Elatt={0: 0.320, 1: 0.512, 2: 0.638, 3: 0.788, 4: 0.87},
                pts=[(1, 0.68, 0.02, 0.74, 0.04), (2, 0.58, 0.02, 0.61, 0.03), (3, 0.57, 0.05, 0.63, 0.04), (4, 0.45, 0.12, 0.31, 0.09)]),
    }
    for disp_mode in ("continuum", "lattice_E"):
        vals_dg, errs_dg = [], []
        for Nc in [3, 4, 5]:
            d = degrand[Nc]; Q2s, Fs, dFs = [], [], []
            for n2, f0, df0, fx, dfx in d['pts']:
                p2 = n2 * p0**2
                if disp_mode == "continuum":
                    E = math.sqrt(d['mPS']**2 + p2)
                    Q2 = p2 - (E - d['mPS'])**2
                else:
                    Q2 = p2 - (d['Elatt'][n2] - d['Elatt'][0])**2
                Q2s.extend([Q2, Q2]); Fs.extend([f0, fx]); dFs.extend([df0, dfx])
            Q2s, Fs, dFs = map(np.array, (Q2s, Fs, dFs))
            popt, pcov = curve_fit(lambda q, b1: 1.0 / (1.0 + b1 * q), Q2s, Fs,
                                   p0=[1.0 / d['mV']**2], sigma=dFs, absolute_sigma=True)
            b1, db1 = popt[0], math.sqrt(pcov[0, 0])
            b1mV2 = b1 * d['mV']**2
            db1mV2 = math.sqrt((db1 * d['mV']**2)**2 + (2 * b1 * d['mV'] * d['dmV'])**2)
            chi2 = float(np.sum(((Fs - 1.0 / (1.0 + b1 * Q2s)) / dFs)**2))
            vals_dg.append(b1mV2); errs_dg.append(db1mV2)
            if disp_mode == "continuum":
                print(f"  DeGrand N_c={Nc} (m_pi/m_V={d['mPS']/d['mV']:.3f}): b1*m_V^2 = {b1mV2:.3f} +/- {db1mV2:.3f} (chi2/7 = {chi2:.2f})")
        ys, es = np.array(vals_dg), np.array(errs_dg); w = 1.0 / es**2
        mc = float(np.sum(w * ys) / np.sum(w)); ec = 1.0 / math.sqrt(float(np.sum(w)))
        c2 = float(np.sum(w * (ys - mc)**2)); S_pdg = math.sqrt(c2 / 2.0)
        if disp_mode == "continuum":
            assert abs(mc - 1.073) < 0.005 and abs(ec * S_pdg - 0.132) < 0.005
            print(f"  DeGrand const fit (continuum E): b1*m_V^2 = {mc:.3f} +/- {ec:.3f} (PDG-scaled +/- {ec*S_pdg:.3f}, chi2/2={c2:.2f})")
        else:
            print(f"  DeGrand const fit (lattice E):   b1*m_V^2 = {mc:.3f} +/- {ec:.3f} (PDG-scaled +/- {ec*S_pdg:.3f}, chi2/2={c2:.2f})")

    elapsed = time.time() - t0
    print("\n" + "=" * 84)
    print(f"ALL 8 VERIFICATION CHECKS PASSED (exit 0) in {elapsed:.2f} s")
    print("=" * 84)


if __name__ == "__main__":
    main()
