#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-6698 (PC-006698):
Dependence of the QCD critical endpoint and conserved-charge cumulants
on nonzero isospin chemical potential.

Convention (PC-6698):
    mu_u = mu_B/3 + mu_I,  mu_d = mu_B/3 - mu_I,  mu_s = mu_B/3,
    so mu_I = (mu_u - mu_d)/2 and zero-T pion-condensation onset is |mu_I| = m_pi/2.
    Susceptibilities: chi_{n,m}^{BI} = d^{n+m}(p/T^4) / [d(mu_B/T)^n d(mu_I/T)^m].

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
"""

import math
import numpy as np
from scipy.linalg import block_diag
from scipy.optimize import brentq, minimize_scalar
from scipy.integrate import quad
from scipy.special import kn


# ============================================================================
# 1. Exact 1D Jet (Univariate Truncated Taylor Series) & 2D Bivariate Poly2D
# ============================================================================

class Jet:
    """Truncated Taylor series c[0] + c[1]*eps + ... + c[n-1]*eps^(n-1)."""
    def __init__(self, c):
        self.c = np.asarray(c, dtype=float)

    @property
    def n(self):
        return len(self.c)

    def __add__(self, o):
        if isinstance(o, Jet):
            return Jet(self.c + o.c)
        r = self.c.copy()
        r[0] += o
        return Jet(r)

    __radd__ = __add__

    def __neg__(self):
        return Jet(-self.c)

    def __sub__(self, o):
        return self + (-o)

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        if not isinstance(o, Jet):
            return Jet(self.c * o)
        n = self.n
        r = np.zeros(n)
        for k in range(n):
            r[k] = np.dot(self.c[:k + 1], o.c[k::-1])
        return Jet(r)

    __rmul__ = __mul__

    def __truediv__(self, o):
        if not isinstance(o, Jet):
            return Jet(self.c / o)
        n = self.n
        r = np.zeros(n)
        b0 = o.c[0]
        for k in range(n):
            s = self.c[k] - (np.dot(r[:k], o.c[k:0:-1]) if k > 0 else 0.0)
            r[k] = s / b0
        return Jet(r)

    def __rtruediv__(self, o):
        r = np.zeros(self.n)
        r[0] = o
        return Jet(r) / self

    def __pow__(self, p):
        n = self.n
        x0 = self.c[0]
        r = np.zeros(n)
        r[0] = x0 ** p
        for k in range(1, n):
            s = 0.0
            for j in range(1, k + 1):
                s += (p * j - (k - j)) * self.c[j] * r[k - j]
            r[k] = s / (k * x0)
        return Jet(r)


def jet_exp(x):
    r = np.zeros(x.n)
    r[0] = math.exp(x.c[0])
    for k in range(1, x.n):
        s = 0.0
        for j in range(1, k + 1):
            s += j * x.c[j] * r[k - j]
        r[k] = s / k
    return Jet(r)


def jet_tanh(x):
    if x.c[0] >= 0.0:
        e = jet_exp(-2.0 * x)
        return (1.0 - e) / (1.0 + e)
    e = jet_exp(2.0 * x)
    return (e - 1.0) / (e + 1.0)


def djet(j):
    """Exact derivative jet f'(T) from jet of f(T)."""
    return Jet(j.c[1:] * np.arange(1, j.n, dtype=float))


def jet_derivs(j):
    """Convert Taylor coefficients c[k] to derivatives k! * c[k]."""
    facts = np.array([math.factorial(k) for k in range(j.n)], dtype=float)
    return j.c * facts


class Poly2D:
    """Bivariate truncated polynomial sum_{i+j <= N} c[i,j] x^i y^j."""
    def __init__(self, c, N):
        self.N = N
        self.c = np.asarray(c, dtype=float)

    @staticmethod
    def const(val, N):
        c = np.zeros((N + 1, N + 1))
        c[0, 0] = val
        return Poly2D(c, N)

    @staticmethod
    def var_x(val, N):
        c = np.zeros((N + 1, N + 1))
        c[0, 0] = val
        if N >= 1:
            c[1, 0] = 1.0
        return Poly2D(c, N)

    @staticmethod
    def var_y(val, N):
        c = np.zeros((N + 1, N + 1))
        c[0, 0] = val
        if N >= 1:
            c[0, 1] = 1.0
        return Poly2D(c, N)

    def __add__(self, o):
        if isinstance(o, Poly2D):
            return Poly2D(self.c + o.c, self.N)
        r = self.c.copy()
        r[0, 0] += o
        return Poly2D(r, self.N)

    __radd__ = __add__

    def __neg__(self):
        return Poly2D(-self.c, self.N)

    def __sub__(self, o):
        return self + (-o)

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        if not isinstance(o, Poly2D):
            return Poly2D(self.c * o, self.N)
        N = self.N
        r = np.zeros((N + 1, N + 1))
        for i1 in range(N + 1):
            for j1 in range(N + 1 - i1):
                v = self.c[i1, j1]
                if v == 0.0:
                    continue
                rem = N - i1 - j1
                for i2 in range(rem + 1):
                    for j2 in range(rem + 1 - i2):
                        r[i1 + i2, j1 + j2] += v * o.c[i2, j2]
        return Poly2D(r, N)

    __rmul__ = __mul__


def compose_1d_jet(j1d, dT0):
    N = dT0.N
    res = Poly2D.const(j1d.c[0], N)
    pw = Poly2D.const(1.0, N)
    for k in range(1, min(len(j1d.c), N + 1)):
        pw = pw * dT0
        res = res + j1d.c[k] * pw
    return res


def poly2d_pow(p, alpha):
    N = p.N
    p0 = p.c[0, 0]
    d = (p - p0) * (1.0 / p0)
    d.c[0, 0] = 0.0
    res = Poly2D.const(1.0, N)
    term = Poly2D.const(1.0, N)
    for k in range(1, N + 1):
        term = term * d * ((alpha - (k - 1)) / k)
        res = res + term
    return res * (p0 ** alpha)


# ============================================================================
# 2. Published Continuum Lattice QCD Inputs (Shah et al. 2410.16206 & 2606.28282)
#    Anchored to Wuppertal-Budapest continuum data (Borsanyi et al. 2013, 2021;
#    Abuali et al. 2504.01881).
# ============================================================================

S_MEAN = np.array([5.65608, 6.43026, 163.681, 43.3516])
S_COV = np.array([
    [ 1.24081,  -0.133316, -1.5958,  13.4657],
    [-0.133316,  0.232124,  2.08816, -0.507437],
    [-1.5958,    2.08816,  24.4358, -14.2532],
    [13.4657,   -0.507437,-14.2532, 161.338]
])

CHIB_MEAN = np.array([3.60763, 0.750215, 21.1553, 0.330518, 0.758584])
CHIB_COV = np.array([
    [0.136045,   0.00112188,  0.630763,   0.000696749,  0.00126876],
    [0.00112188, 3.75329e-5,  0.00251407,-6.53388e-6,  -1.06728e-5],
    [0.630763,   0.00251407,  7.31758,    0.00923282,   0.0167017],
    [0.000696749,-6.53388e-6, 0.00923282, 2.23041e-5,   3.79904e-5],
    [0.00126876, -1.06728e-5, 0.0167017,  3.79904e-5,   6.64791e-5]
])

CHIQ_MEAN = np.array([0.71650, 0.75700, 6.0154, 0.62958, 6.688e-3])
CHIQ_COV = np.array([
    [ 1.615e-3, -1.486e-5,  1.044e-2, -3.088e-4,  5.615e-4],
    [-1.486e-5,  2.897e-5, -7.170e-4,  4.387e-5, -1.071e-4],
    [ 1.044e-2, -7.170e-4,  9.074e-2, -3.050e-3, -9.877e-4],
    [-3.088e-4,  4.387e-5, -3.050e-3,  1.282e-4,  5.986e-5],
    [ 5.615e-4, -1.071e-4, -9.877e-4,  5.986e-5,  1.619e+2]
])

CHIS_MEAN = np.array([0.83226, 0.82958, 8.0733, 0.85960, 0.61863])
CHIS_COV = np.array([
    [ 4.850e-4, -1.507e-4, -3.318e-3,  3.154e-4,  5.365e-4],
    [-1.507e-4,  6.716e-5,  1.429e-3, -1.240e-4, -2.208e-4],
    [-3.318e-3,  1.429e-3,  6.339e-2, -4.817e-3, -6.195e-3],
    [ 3.154e-4, -1.240e-4, -4.817e-3,  3.993e-4,  5.245e-4],
    [ 5.365e-4, -2.208e-4, -6.195e-3,  5.245e-4,  8.119e-4]
])

CHIQS_MEAN = np.array([0.33503, 0.86772, 7.6043, 0.28085])
CHIQS_D5 = 0.41437
CHIQS_COV = np.array([
    [ 9.760e-5,  2.356e-7,  8.808e-4, -1.273e-5],
    [ 2.356e-7,  6.876e-6, -1.870e-4,  5.619e-6],
    [ 8.808e-4, -1.870e-4,  1.506e-2, -2.773e-4],
    [-1.273e-5,  5.619e-6, -2.773e-4,  6.808e-6]
])

THETA0 = np.concatenate([S_MEAN, CHIB_MEAN, CHIQ_MEAN, CHIS_MEAN, CHIQS_MEAN])
SIGMA = block_diag(S_COV, CHIB_COV, CHIQ_COV, CHIS_COV, CHIQS_COV)
M_B, M_Q, M_S = 938.0 / 200.0, 0.70, 2.475


def unpack(th):
    return th[0:4], th[4:9], th[9:14], th[14:19], th[19:23]


def s_jet(Tj, p):
    a, b, T0, d = p
    return (Tj ** 3) * (a * jet_tanh((Tj - T0) / d) + b)


def chi_jet(Tj, p, mA, d5_fixed=None):
    x = Tj / 200.0
    if d5_fixed is None:
        d0, d1, d2, d3, d5 = p
    else:
        d0, d1, d2, d3 = p
        d5 = d5_fixed
    xr = x / d1
    t1 = d0 * ((2.0 * mA / math.pi) / x) ** 1.5 * jet_exp(-mA / x) / (1.0 + xr ** d2)
    t2 = d3 * jet_exp(-((d5 / x) ** 4)) / (1.0 + xr ** (-d2))
    return t1 + t2


def alpha_jets_BI(T, th, order=6):
    """Exact jets of alpha_2^B, alpha_2^I, s', F_B = T^2 chi_2^B, F_I = T^2 chi_2^I."""
    n = order + 2
    Tj = Jet(np.array([T, 1.0] + [0.0] * (n - 2)))
    ps, pB, pQ, pS, pQS = unpack(th)
    sp = djet(s_jet(Tj, ps))
    cB = chi_jet(Tj, pB, M_B)
    cQ = chi_jet(Tj, pQ, M_Q)
    cS = chi_jet(Tj, pS, M_S)
    cQS = chi_jet(Tj, pQS, M_S, d5_fixed=CHIQS_D5)
    cI = 4.0 * cQ - cB + cS - 4.0 * cQS
    FB = (Tj ** 2) * cB
    FI = (Tj ** 2) * cI
    return -djet(FB) / sp, -djet(FI) / sp, sp, Jet(FB.c[:-1]), Jet(FI.c[:-1])


def alpha_jet_BQS_ray(T, th, rQ=0.0, rS=0.0, order=4):
    """alpha_2(T) along (mu_B, mu_Q, mu_S) = mu_B * (1, rQ, rS) in BQS basis."""
    n = order + 2
    Tj = Jet(np.array([T, 1.0] + [0.0] * (n - 2)))
    ps, pB, pQ, pS, pQS = unpack(th)
    sp = djet(s_jet(Tj, ps))
    cB = chi_jet(Tj, pB, M_B)
    cQ = chi_jet(Tj, pQ, M_Q)
    cS = chi_jet(Tj, pS, M_S)
    cQS = chi_jet(Tj, pQS, M_S, d5_fixed=CHIQS_D5)
    cBS = 2.0 * cQS - cS
    cBQ = 0.5 * (cB + cBS)
    X2 = cB + (rQ ** 2) * cQ + (rS ** 2) * cS + 2.0 * rQ * cBQ + 2.0 * rS * cBS + 2.0 * rQ * rS * cQS
    return -djet((Tj ** 2) * X2) / sp


def lin_err(func, th0, cov):
    """Linear Gaussian error propagation via high-precision central Jacobian."""
    y0 = np.atleast_1d(func(th0))
    J = np.zeros((len(y0), len(th0)))
    for k in range(len(th0)):
        step = max(abs(th0[k]) * 1e-6, 1e-9)
        tp = th0.copy()
        tm = th0.copy()
        tp[k] += step
        tm[k] -= step
        J[:, k] = (np.atleast_1d(func(tp)) - np.atleast_1d(func(tm))) / (2.0 * step)
    cov_y = J @ cov @ J.T
    return y0, np.sqrt(np.maximum(np.diag(cov_y), 0.0)), cov_y


# ============================================================================
# 3. Constant-Entropy Contour (CEC) Solvers & Exact Bivariate Susceptibilities
# ============================================================================

def solve_BQS_ray(th, rQ=0.0, rS=0.0):
    T0c = brentq(lambda T: jet_derivs(alpha_jet_BQS_ray(T, th, rQ, rS, 3))[2], 134.0, 152.0, xtol=1e-13)
    d = jet_derivs(alpha_jet_BQS_ray(T0c, th, rQ, rS, 3))
    muBc = math.sqrt(-2.0 / d[1])
    Tc = T0c + 0.5 * d[0] * muBc ** 2
    T0c0 = brentq(lambda T: jet_derivs(alpha_jets_BI(T, th, 3)[0])[2], 134.0, 152.0, xtol=1e-13)
    d0 = jet_derivs(alpha_jets_BI(T0c0, th, 3)[0])
    muBc0 = math.sqrt(-2.0 / d0[1])
    Tc0 = T0c0 + 0.5 * d0[0] * muBc0 ** 2
    return np.array([T0c, Tc, muBc, Tc - Tc0, muBc - muBc0])


def solve_pure_isospin_muI(th, muI):
    def eq(T0):
        aBj, aIj = alpha_jets_BI(T0, th, 3)[:2]
        aB, aI = jet_derivs(aBj), jet_derivs(aIj)
        return -aB[2] * (2.0 + aI[1] * muI ** 2) + aI[2] * (muI ** 2) * aB[1]

    T0c = brentq(eq, 134.0, 152.0, xtol=1e-13)
    aBj, aIj = alpha_jets_BI(T0c, th, 3)[:2]
    aB, aI = jet_derivs(aBj), jet_derivs(aIj)
    muB2 = -(2.0 + aI[1] * muI ** 2) / aB[1]
    muBc = math.sqrt(muB2)
    Tc = T0c + 0.5 * aB[0] * muB2 + 0.5 * aI[0] * muI ** 2
    T0c0 = brentq(lambda T: jet_derivs(alpha_jets_BI(T, th, 3)[0])[2], 134.0, 152.0, xtol=1e-13)
    aB0 = jet_derivs(alpha_jets_BI(T0c0, th, 3)[0])
    muBc0 = math.sqrt(-2.0 / aB0[1])
    Tc0 = T0c0 + 0.5 * aB0[0] * muBc0 ** 2
    kp_m = aI[0] / (aB[0] * muBc)
    return np.array([T0c, Tc, muBc, Tc - Tc0, muBc - muBc0, kp_m])


def cec_susceptibilities(T, muB, muI, th, T0_init=None, N=6):
    """Exact bivariate derivatives of upper-limit CEC pressure P(T, muB, muI) up to order N."""
    if T0_init is None:
        def eq(T0):
            aB, aI = alpha_jets_BI(T0, th, 1)[:2]
            return T0 + 0.5 * aB.c[0] * muB ** 2 + 0.5 * aI.c[0] * muI ** 2 - T
        T0_0 = brentq(eq, 82.0, 178.0, xtol=1e-14, rtol=1e-14)
    else:
        T0_0 = T0_init

    aBj, aIj, spj, FBj, FIj = alpha_jets_BI(T0_0, th, order=N)
    muBp = Poly2D.var_x(muB, N)
    muIp = Poly2D.var_y(muI, N)
    muB2 = muBp * muBp
    muI2 = muIp * muIp
    D0 = 1.0 + 0.5 * aBj.c[1] * muB ** 2 + 0.5 * aIj.c[1] * muI ** 2

    dT0 = Poly2D.const(0.0, N)
    for deg in range(1, N + 1):
        res = dT0 + 0.5 * compose_1d_jet(aBj, dT0) * muB2 + 0.5 * compose_1d_jet(aIj, dT0) * muI2
        for i in range(deg + 1):
            j = deg - i
            dT0.c[i, j] = -res.c[i, j] / D0

    nB = muBp * compose_1d_jet(FBj, dT0)
    nI = muIp * compose_1d_jet(FIj, dT0)

    fact = [math.factorial(k) for k in range(N + 2)]
    out = {}
    for n in range(N + 1):
        for m in range(N + 1 - n):
            if n == 0 and m == 0:
                continue
            if n >= 1 and (n - 1 + m) <= N:
                v1 = fact[n - 1] * fact[m] * nB.c[n - 1, m] * (T ** (n + m - 4))
                out[(n, m)] = v1
                if m >= 1 and (n + m - 1) <= N:
                    v2 = fact[n] * fact[m - 1] * nI.c[n, m - 1] * (T ** (n + m - 4))
                    assert abs(v1 - v2) <= 1e-9 * max(1.0, abs(v1), abs(v2))
            elif m >= 1 and (m - 1) <= N:
                out[(0, m)] = fact[m - 1] * nI.c[0, m - 1] * (T ** (m - 4))
    return out, T0_0, D0


# ============================================================================
# 4. Exact 3D Ising Parametric Equation of State (Kos et al. 1603.04436 + SGZJ)
# ============================================================================

DELTA_SIGMA = 0.5181489   # Kos, Poland, Simmons-Duffin, Vichi (arXiv:1603.04436)
DELTA_EPS   = 1.412625    # Kos, Poland, Simmons-Duffin, Vichi (arXiv:1603.04436)
NU_IS       = 1.0 / (3.0 - DELTA_EPS)
BETA_IS     = NU_IS * DELTA_SIGMA
DELTA_IS    = (3.0 - DELTA_SIGMA) / DELTA_SIGMA
GAMMA_IS    = BETA_IS * (DELTA_IS - 1.0)
ALPHA_IS    = 2.0 - 3.0 * NU_IS
BD_IS       = BETA_IS * DELTA_IS

A_SGZJ = -0.76201
B_SGZJ =  0.00804
TH0_SQ = (-A_SGZJ - math.sqrt(A_SGZJ ** 2 - 4.0 * B_SGZJ)) / (2.0 * B_SGZJ)
TH0_IS = math.sqrt(TH0_SQ)
M0_IS  = (TH0_SQ - 1.0) ** BETA_IS / TH0_IS
H0_IS  = (M0_IS ** DELTA_IS) / (1.0 + A_SGZJ + B_SGZJ)

# Exact algebraic solution for P_th(theta) = g0 + g2 th^2 + g4 th^4 + g6 th^6
_rhs1 = 1.0
_rhs3 = 3.0 * A_SGZJ - 1.0 + 2.0 * BD_IS
_rhs5 = 5.0 * B_SGZJ - 3.0 * A_SGZJ + 2.0 * BD_IS * A_SGZJ
_rhs7 = B_SGZJ * (2.0 * BD_IS - 5.0)
G6_IS = _rhs7 / (2.0 * (2.0 - ALPHA_IS) - 6.0)
G4_IS = (_rhs5 - 6.0 * G6_IS) / (2.0 * (2.0 - ALPHA_IS) - 4.0)
G2_IS = (_rhs3 - 4.0 * G4_IS) / (2.0 * (2.0 - ALPHA_IS) - 2.0)
G0_IS = (_rhs1 - 2.0 * G2_IS) / (2.0 * (2.0 - ALPHA_IS))


def ising_R_theta(r, h):
    if h == 0.0:
        return (r, 0.0) if r > 0.0 else (-r / (TH0_SQ - 1.0), TH0_IS)
    sgn = 1.0 if h > 0.0 else -1.0
    ha = abs(h)
    if r == 0.0:
        return (ha / (H0_IS * (1.0 + A_SGZJ + B_SGZJ))) ** (1.0 / BD_IS), sgn
    if r > 0.0:
        target = ha / (H0_IS * (r ** BD_IS))
        th = brentq(
            lambda t: t * (1.0 + A_SGZJ * t ** 2 + B_SGZJ * t ** 4) - target * ((1.0 - t ** 2) ** BD_IS),
            0.0, 1.0, xtol=1e-15, rtol=1e-15
        )
        return r / (1.0 - th ** 2), sgn * th
    target = ha / (H0_IS * ((-r) ** BD_IS))
    th = brentq(
        lambda t: t * (1.0 + A_SGZJ * t ** 2 + B_SGZJ * t ** 4) - target * ((t ** 2 - 1.0) ** BD_IS),
        1.0, TH0_IS, xtol=1e-15, rtol=1e-15
    )
    return (-r) / (th ** 2 - 1.0), sgn * th


def ising_poly2d(r_p, h_p):
    """Exact Poly2D expansion of p_sing(r, h) in (dmuB, dmuI) up to degree N."""
    N = r_p.N
    R0, th0 = ising_R_theta(r_p.c[0, 0], h_p.c[0, 0])
    ht0 = th0 * (1.0 + A_SGZJ * th0 ** 2 + B_SGZJ * th0 ** 4)
    htp0 = 1.0 + 3.0 * A_SGZJ * th0 ** 2 + 5.0 * B_SGZJ * th0 ** 4
    J = np.array([
        [1.0 - th0 ** 2, -2.0 * R0 * th0],
        [H0_IS * BD_IS * (R0 ** (BD_IS - 1.0)) * ht0, H0_IS * (R0 ** BD_IS) * htp0]
    ])
    Jinv = np.linalg.inv(J)
    Rp = Poly2D.const(R0, N)
    thp = Poly2D.const(th0, N)
    for deg in range(1, N + 1):
        th2 = thp * thp
        th4 = th2 * th2
        F1 = Rp * (1.0 - th2) - r_p
        F2 = H0_IS * poly2d_pow(Rp, BD_IS) * thp * (1.0 + A_SGZJ * th2 + B_SGZJ * th4) - h_p
        for i in range(deg + 1):
            j = deg - i
            dR, dth = Jinv @ np.array([-F1.c[i, j], -F2.c[i, j]])
            Rp.c[i, j] += dR
            thp.c[i, j] += dth
    th2 = thp * thp
    th4 = th2 * th2
    th6 = th4 * th2
    return H0_IS * M0_IS * poly2d_pow(Rp, 2.0 - ALPHA_IS) * (G0_IS + G2_IS * th2 + G4_IS * th4 + G6_IS * th6)


def exact_complete_scaling_h0(r, a_p, b_p=0.0, include_f0=False):
    """
    Analytical Taylor derivatives of complete-scaling pressure:
      include_f0=False (true zero-ordering-field locus tilde_h = 0):
        w(h) = f(r + b_p*(w - f0), h + a_p*(w - f0))
      include_f0=True  (bare analytic curve h_bare = 0, keeping f(r,0) ~ r^{2-alpha}):
        w(h) = f(r + b_p*w, h + a_p*w)
    """
    A1 = A_SGZJ + BD_IS
    A2 = B_SGZJ + A_SGZJ * BD_IS + 0.5 * BD_IS * (BD_IS + 1.0)
    B1 = BETA_IS
    B2 = 0.5 * BETA_IS * (BETA_IS + 1.0)
    C1 = 1.0
    C3 = B1 - A1
    C5 = 3.0 * A1 ** 2 - A2 - 3.0 * B1 * A1 + B2

    f0 = H0_IS * M0_IS * G0_IS * (r ** (2.0 - ALPHA_IS))
    f2 = (M0_IS / H0_IS) * C1 * (r ** (-GAMMA_IS))
    f4 = 6.0 * (M0_IS / (H0_IS ** 3)) * C3 * (r ** (-GAMMA_IS - 2.0 * BD_IS))
    f6 = 120.0 * (M0_IS / (H0_IS ** 5)) * C5 * (r ** (-GAMMA_IS - 4.0 * BD_IS))
    f0r = (2.0 - ALPHA_IS) * f0 / r
    f2r = -GAMMA_IS * f2 / r
    f4r = -(GAMMA_IS + 2.0 * BD_IS) * f4 / r
    f0rr = (2.0 - ALPHA_IS) * (1.0 - ALPHA_IS) * f0 / (r ** 2)
    f2rr = -GAMMA_IS * (-GAMMA_IS - 1.0) * f2 / (r ** 2)

    def pmul(p, q, N=6):
        out = np.zeros(N + 1)
        for i in range(N + 1):
            for j in range(N + 1 - i):
                out[i + j] += p[i] * q[j]
        return out

    c = np.zeros(7)
    if not include_f0:
        for deg in range(2, 7):
            u = np.zeros(7)
            u[1] = 1.0
            u += a_p * c
            dr = b_p * c
            u2 = pmul(u, u)
            u4 = pmul(u2, u2)
            u6 = pmul(u4, u2)
            dr2 = pmul(dr, dr)
            rhs = (
                f0r * dr + 0.5 * f0rr * dr2
                + (f2 / 2.0) * u2 + (f2r / 2.0) * pmul(dr, u2) + (f2rr / 4.0) * pmul(dr2, u2)
                + (f4 / 24.0) * u4 + (f4r / 24.0) * pmul(dr, u4)
                + (f6 / 720.0) * u6
            )
            denom = 1.0 - b_p * f0r
            c[deg] = (rhs[deg] - b_p * f0r * c[deg]) / denom
    else:
        # Fixed-point iteration keeping full W = w(h) including W[0] ~ f0 ~ r^{2-alpha}
        c[0] = f0
        for _ in range(80):
            u = a_p * c
            u[1] += 1.0
            dr = b_p * c
            u2 = pmul(u, u)
            u4 = pmul(u2, u2)
            u6 = pmul(u4, u2)
            dr2 = pmul(dr, dr)
            c = (
                f0 * np.array([1.0, 0, 0, 0, 0, 0, 0])
                + f0r * dr + 0.5 * f0rr * dr2
                + (f2 / 2.0) * u2 + (f2r / 2.0) * pmul(dr, u2) + (f2rr / 4.0) * pmul(dr2, u2)
                + (f4 / 24.0) * u4 + (f4r / 24.0) * pmul(dr, u4)
                + (f6 / 720.0) * u6
            )

    facts = np.array([math.factorial(k) for k in range(7)], dtype=float)
    return c * facts, f0, f2, f4, f6


# ============================================================================
# MAIN VERIFICATION SUITE
# ============================================================================

def main():
    print("=" * 78)
    print("VERIFICATION SUITE FOR PC-6698 (PC-006698)")
    print("QCD Critical Endpoint & Conserved-Charge Cumulants at Nonzero Isospin mu_I")
    print("=" * 78)

    # ------------------------------------------------------------------
    # SECTION 1: Exact reproduction of Shah et al. (2410.16206, 2606.28282)
    # ------------------------------------------------------------------
    print("\n[SECTION 1] Reproduction of 2606.28282 Tables I & II + Convention Checks")
    table_checks = [
        ("Table I  muS/muB=-0.30", 0.0, -0.30, (140.2, 2.2, 107.5,  8.8, 534.5,  56.3,  -6.8,  2.9,  -67.6, 18.8)),
        ("Table I  muS/muB=+0.333",0.0,  0.333,(141.5, 1.8, 110.7, 10.1, 700.7,  97.0,  -3.6,  3.5,   98.6, 37.4)),
        ("Table II muQ/muB=-0.30", -0.30, 0.0, (140.7, 2.0,  97.6, 15.3, 725.7, 107.3, -16.7,  8.9,  123.7, 52.8)),
        ("Table II muQ/muB=-0.10", -0.10, 0.0, (140.8, 2.0, 112.5,  7.4, 625.4,  65.6,  -1.8,  0.7,   23.4,  5.5)),
        ("Table II muQ/muB= 0.00",  0.00, 0.0, (140.9, 1.9, 114.3,  6.9, 602.1,  62.0,   0.0,  0.0,    0.0,  0.0)),
        ("Table II muQ/muB=+0.20", +0.20, 0.0, (141.2, 1.9, 111.3,  8.7, 586.0,  70.2,  -3.0,  1.9,  -16.0,  9.4)),
    ]
    for name, rQ, rS, ref in table_checks:
        y, e, _ = lin_err(lambda th: solve_BQS_ray(th, rQ, rS), THETA0, SIGMA)
        print(f"  {name:23s}: T0c={y[0]:5.1f}±{e[0]:3.1f}, Tc={y[1]:5.1f}±{e[1]:4.1f}, "
              f"muBc={y[2]:5.1f}±{e[2]:5.1f}, dTc={y[3]:+5.1f}±{e[3]:3.1f}, dmuBc={y[4]:+6.1f}±{e[4]:4.1f}")
        assert abs(y[0] - ref[0]) < 0.15 and abs(y[1] - ref[2]) < 0.15 and abs(y[2] - ref[4]) < 0.25
        assert abs(e[1] - ref[3]) < 0.20 and abs(e[2] - ref[5]) < 0.25

    # Check Stefan-Boltzmann & HRG limits of chi_2^I = 4 chi_2^Q - chi_2^B + chi_2^S - 4 chi_11^QS
    # SB: chi2^B = 1/3, chi2^Q = 2/3, chi2^S = 1, chi11^QS = 1/3 => chi2^I = 2
    assert abs((4 * (2/3) - 1/3 + 1 - 4 * (1/3)) - 2.0) < 1e-15
    # Verify alpha_2^I'(T) > 0 everywhere on [110, 180] MeV (no pure-mu_I uncondensed CEP!)
    aI_primes = [jet_derivs(alpha_jets_BI(T, THETA0, 2)[1])[1] for T in np.linspace(110.0, 180.0, 71)]
    assert min(aI_primes) > 0.0
    print(f"  Verified: alpha_2^I'(T) strictly positive on [110, 180] MeV (min = {min(aI_primes):+.3e} MeV^-2)")
    print(f"  -> Pure-mu_I axis has NO uncondensed CEC critical point (pion-driven contour defocusing).")
    # Cross-check continuum WB chi_2^I(T) against ideal Bose pi+- gas & Brandt-Cuteri-Endrodi (2212.14016)
    mpi_ref = 135.0
    cI_strs = []
    for T_chk in [123.0, 140.94, 149.0, 163.0]:
        cI_val, cI_err, _ = lin_err(lambda th: np.array([alpha_jets_BI(T_chk, th, 1)[4].c[0] / (T_chk ** 2)]), THETA0, SIGMA)
        x_pi = mpi_ref / T_chk
        cI_bose = 4.0 * (1.0 / (math.pi ** 2)) * (x_pi ** 2) * sum(float(kn(2, k * x_pi)) for k in range(1, 25))
        assert cI_val[0] > cI_bose  # Heavier charged resonances enhance chi_2^I above pure pion gas
        cI_strs.append(f"T={T_chk:.0f}:{cI_val[0]:.3f}±{cI_err[0]:.3f} (pi-gas {cI_bose:.3f})")
    print("  Continuum WB chi_2^I(T) cross-check: " + ", ".join(cI_strs))

    # ------------------------------------------------------------------
    # SECTION 2: Pure-Isospin Curvatures & Geometric Invariants
    # ------------------------------------------------------------------
    print("\n[SECTION 2] Pure-Isospin Curvatures & Geometric Invariants (PC-6698 Basis)")

    def pure_iso_invariants(th):
        T0c = brentq(lambda T: jet_derivs(alpha_jets_BI(T, th, 4)[0])[2], 134.0, 152.0, xtol=1e-13)
        aBj, aIj, spj, FBj, FIj = alpha_jets_BI(T0c, th, 4)
        aB, aI, sp = jet_derivs(aBj), jet_derivs(aIj), jet_derivs(spj)
        muBc = math.sqrt(-2.0 / aB[1])
        Tc = T0c + 0.5 * aB[0] * muBc ** 2
        s_coex = aB[0] * muBc
        c_T0 = -2.0 * aI[2] / (muBc ** 2 * aB[3])
        c_B = 0.5 * muBc * aI[1]
        c_T = aI[0] + s_coex * c_B
        kp = aI[0] / s_coex        # kappa_perp = h_II / h_B = -(c_B - c_T / s_coex)
        kl = -c_B                  # kappa_par  = r_II / r_B (for vertical r-axis, r_T=0)
        Tckp = Tc * kp
        Tckl = Tc * kl
        k2_I_CEP = -0.5 * Tc * c_T
        k2_B_CEP = +0.5 * (Tc ** 2 / muBc) * c_B
        r_chi4I = 3.0 * (Tckp ** 2)
        lam_s = (aB[0] * (sp[1] / sp[0])) / aB[1]
        lam_g4 = (aB[0] * (aB[4] / aB[3])) / aB[1]
        r22_3_sym = Tc * (kl + 2.0 * kp) / 3.0
        r42_5_sym = Tc * (kl + 4.0 * kp) / 5.0
        r22_3_cec = Tc * (kl + (2.0 + lam_s) * kp) / (3.0 + lam_s)
        r42_5_cec = Tc * (kl + (4.0 + lam_s + 0.25 * lam_g4) * kp) / (5.0 + lam_s + 0.25 * lam_g4)
        rel_h0_is_sym = (1.0 + 2.0 * DELTA_IS / (DELTA_IS - 1.0)) * (kl + 4.0 * kp) / (kl + 2.0 * kp)
        rel_h0_mf_cec = (4.0 * kl + (16.0 + 4.0 * lam_s + lam_g4) * kp) / (kl + (2.0 + lam_s) * kp)
        aB156, aI156 = alpha_jets_BI(156.5, th, 1)[:2]
        k2_I_156 = -0.5 * 156.5 * aI156.c[0]
        k2_B_156 = -0.5 * 156.5 * aB156.c[0]
        # Exact identity checks
        assert abs(kp - (-(c_B - c_T / s_coex))) < 1e-14
        return np.array([
            T0c, Tc, muBc, s_coex,
            aB[0], aI[0], aB[1], aI[1],
            c_T0, c_T, c_B, kp, kl,
            Tckp, Tckl, k2_I_CEP, k2_B_CEP,
            r_chi4I, lam_s, lam_g4,
            r22_3_sym, r42_5_sym, r22_3_cec, r42_5_cec,
            rel_h0_is_sym, rel_h0_mf_cec,
            k2_I_156, k2_B_156
        ])

    inv_names = [
        "T_{0,c}^0 (MeV)", "T_c^0 (MeV)", "mu_{B,c}^0 (MeV)", "s_coex = (dT_coex/dmu_B)_c",
        "alpha_2^B(T_{0,c}^0) (MeV^-1)", "alpha_2^I(T_{0,c}^0) (MeV^-1)",
        "alpha_2^B'(T_{0,c}^0) (MeV^-2)", "alpha_2^I'(T_{0,c}^0) (MeV^-2)",
        "c_{T0} = d^2 T_{0,c}/dmu_I^2 (MeV^-1)", "c_T = d^2 T_c/dmu_I^2 (MeV^-1)",
        "c_B = d^2 mu_{B,c}/dmu_I^2 (MeV^-1)", "kappa_perp = h_II/h_B (MeV^-1)",
        "kappa_par = r_II/r_B [vertical] (MeV^-1)",
        "T_c^0 * kappa_perp", "T_c^0 * kappa_par",
        "kappa_2^{I,CEP} [T_c(mu_I)]", "kappa_2^{B,CEP} [mu_{B,c}(mu_I)]",
        "3*(T_c^0*kappa_perp)^2 [chi_4^I/chi_2^B]", "lambda_s (CEC s''/s' asym)",
        "lambda_{g4} (CEC aB''''/aB''' asym)",
        "T_c^0*(k_par+2*k_perp)/3 [sym h=0 chi22/chi3]",
        "T_c^0*(k_par+4*k_perp)/5 [sym h=0 chi42/chi5]",
        "CEC h=0 analytical chi22/chi3", "CEC h=0 analytical chi42/chi5",
        "3D Ising sym (a_p=0) h=0 (42/4)/(22/2)", "CEC MF analytical h=0 (42/4)/(22/2)",
        "kappa_2^{I,s}(156.5 MeV)", "kappa_2^{B,s}(156.5 MeV)"
    ]
    iv, ie, _ = lin_err(pure_iso_invariants, THETA0, SIGMA)
    for nm, v, er in zip(inv_names, iv, ie):
        print(f"  {nm:46s}: {v:+.6e} ± {er:.3e} ({abs(v/er):4.1f} sigma)")

    T0c0, Tc0, muBc0, s_coex = iv[0], iv[1], iv[2], iv[3]
    c_T, c_B, kp, kl = iv[9], iv[10], iv[11], iv[12]
    lam_s, lam_g4 = iv[18], iv[19]
    r22_3_sym, r42_5_sym, r22_3_cec, r42_5_cec = iv[20], iv[21], iv[22], iv[23]
    rel_h0_is_sym, rel_h0_mf_cec = iv[24], iv[25]

    # HotQCD 1812.08235 comparison (factor of 4 convention conversion)
    k2_hotqcd_pc = 4.0 * 0.026
    k2_hotqcd_pc_err = 4.0 * 0.004
    z_diff = abs(iv[15] - k2_hotqcd_pc) / math.hypot(ie[15], k2_hotqcd_pc_err)
    print(f"  HotQCD (1812.08235) converted to PC-6698: kappa_2^I(muB=0) = {k2_hotqcd_pc:.3f} ± {k2_hotqcd_pc_err:.3f} "
          f"(diff from kappa_2^{{I,CEP}}: {z_diff:.2f} sigma)")

    # Sensitivity of kappa_par(s_r) = -c_B + c_T / s_r to non-universal r-axis tilt s_r
    print("\n  Sensitivity of kappa_par(s_r) = -c_B + c_T / s_r:")
    for lbl, inv_sr in [
        ("Vertical (CEC, s_r = inf)", 0.0),
        ("Orthogonal (r perp h, 1/s_r = -s_coex)", -s_coex),
        ("Tilted +45 deg (s_r = +1)", +1.0),
        ("Tilted -45 deg (s_r = -1)", -1.0),
    ]:
        kl_s = -c_B + c_T * inv_sr
        r22_s = Tc0 * (kl_s + 2.0 * kp) / 3.0
        r42_s = Tc0 * (kl_s + 4.0 * kp) / 5.0
        rel_s = (1.0 + 2.0 * DELTA_IS / (DELTA_IS - 1.0)) * (kl_s + 4.0 * kp) / (kl_s + 2.0 * kp)
        print(f"    {lbl:42s}: k_par={kl_s:+.5f}, chi22/chi3={r22_s:+.4f}, chi42/chi5={r42_s:+.4f}, Ising(42/4)/(22/2)={rel_s:+.3f}")

    # ------------------------------------------------------------------
    # SECTION 3: Nonlinear Pure-Isospin Critical Curve & BEC Onset
    # ------------------------------------------------------------------
    print("\n[SECTION 3] Nonlinear Pure-Isospin Critical Curve (T_c(mu_I), mu_{B,c}(mu_I))")
    print("  mu_I [MeV] | T_{0,c} [MeV] |   T_c [MeV]   |  mu_{B,c} [MeV]  |  Delta T_c [MeV] | Delta mu_{B,c} [MeV] | Quad err (T, muB)")
    for muI in [0.0, 10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 67.5, 70.0, 100.0, 150.0, 200.0, 250.0, 300.0]:
        y, e, _ = lin_err(lambda th: solve_pure_isospin_muI(th, muI), THETA0, SIGMA)
        qT = 0.5 * c_T * muI ** 2
        qB = 0.5 * c_B * muI ** 2
        eT = abs(y[3] - qT) / abs(y[3]) * 100.0 if muI > 0 else 0.0
        eB = abs(y[4] - qB) / abs(y[4]) * 100.0 if muI > 0 else 0.0
        print(f"  {muI:9.1f}  | {y[0]:6.2f} ± {e[0]:4.2f} | {y[1]:6.2f} ± {e[1]:5.2f} | "
              f"{y[2]:6.2f} ± {e[2]:6.2f} | {y[3]:+7.2f} ± {e[3]:5.2f} | {y[4]:+8.2f} ± {e[4]:6.2f} | ({eT:4.2f}%, {eB:4.2f}%)")

    # Uncondensed Tc=0 termination point
    ym, em, _ = lin_err(
        lambda th: np.array([brentq(lambda m: solve_pure_isospin_muI(th, m)[1], 250.0, 420.0, xtol=1e-10)]),
        THETA0, SIGMA
    )
    y_max = solve_pure_isospin_muI(THETA0, ym[0])
    print(f"  Uncondensed T_c=0 termination: mu_I^max = {ym[0]:.2f} ± {em[0]:.2f} MeV "
          f"(mu_{{B,c}} = {y_max[2]:.2f} MeV, mu_I/mu_B = {ym[0]/y_max[2]:.3f}) >> m_pi/2 = 67.5 MeV.")

    # Baryon density at CEP0
    hc3 = 197.3269804 ** 3
    FB0 = alpha_jets_BI(T0c0, THETA0, 1)[3].c[0]
    _, T0_low, D_low = cec_susceptibilities(80.0, muBc0, 0.0, THETA0, N=2)
    FB_low = alpha_jets_BI(T0_low, THETA0, 1)[3].c[0]
    nB_cep_sub = muBc0 * (FB0 - FB_low) / hc3
    print(f"  Baryon density at CEP0 (T_low=80 MeV subtracted): n_B = {nB_cep_sub:.4f} fm^-3 ({nB_cep_sub/0.16:.3f} n_sat)")

    # ------------------------------------------------------------------
    # SECTION 4A: Machine-Precision Verification of Scaling Laws (CEC Mean Field)
    # ------------------------------------------------------------------
    print("\n[SECTION 4A] Verification of Universal Scaling Theorems on Nonlinear CEC EoS (Mean Field)")
    # Off h=0
    c_off, _, _ = cec_susceptibilities(Tc0, muBc0 - 1e-4, 0.0, THETA0, N=6)
    r22_off = c_off[(2, 2)] / c_off[(3, 0)]
    r42_off = c_off[(4, 2)] / c_off[(5, 0)]
    r4I_off = c_off[(0, 4)] / c_off[(2, 0)]
    print(f"  Off h=0 (dmuB=1e-4 MeV): chi22/chi3={r22_off:+.6f}, chi42/chi5={r42_off:+.6f} (theory Tc*kp={Tc0*kp:+.6f}), "
          f"chi4I/chi2B={r4I_off:+.6f} (theory 3(Tc*kp)^2={3*(Tc0*kp)**2:+.6f}), chi2I={c_off[(0,2)]:.5f} (finite)")
    assert abs(r22_off - Tc0 * kp) / (Tc0 * kp) < 1e-2
    assert abs(r42_off - Tc0 * kp) / (Tc0 * kp) < 1e-2
    assert abs(r4I_off - 3.0 * (Tc0 * kp) ** 2) / (3.0 * (Tc0 * kp) ** 2) < 2e-2

    # Right on h=0, r>0
    muB_h0 = muBc0 - 1e-3
    T_h0 = T0c0 + 0.5 * iv[4] * muB_h0 ** 2
    c_h0, _, _ = cec_susceptibilities(T_h0, muB_h0, 0.0, THETA0, T0_init=T0c0, N=6)
    r22_h0 = c_h0[(2, 2)] / c_h0[(3, 0)]
    r42_h0 = c_h0[(4, 2)] / c_h0[(5, 0)]
    rel_h0 = (c_h0[(4, 2)] / c_h0[(4, 0)]) / (c_h0[(2, 2)] / c_h0[(2, 0)])
    print(f"  On h=0  (dmuB=1e-3 MeV): chi22/chi3={r22_h0:+.6f} (analytic {r22_3_cec:+.6f}), "
          f"chi42/chi5={r42_h0:+.6f} (analytic {r42_5_cec:+.6f}), (42/4)/(22/2)={rel_h0:+.6f} (analytic {rel_h0_mf_cec:+.6f})")
    assert abs(r22_h0 - r22_3_cec) < 1e-4
    assert abs(r42_h0 - r42_5_cec) < 1e-4
    assert abs(rel_h0 - rel_h0_mf_cec) < 1e-3

    # Along shifted h(T, muB, muI) = 0 at fixed muB (T = T0c0 + 0.5*aB(T0c0)*muB^2 + 0.5*aI(T0c0)*muI^2)
    eps_I = 1e-3
    T_sh = T0c0 + 0.5 * iv[4] * muB_h0 ** 2 + 0.5 * iv[5] * eps_I ** 2
    c_sh, _, _ = cec_susceptibilities(T_sh, muB_h0, eps_I, THETA0, T0_init=T0c0, N=4)
    dln2_sh = 2.0 * (math.log(c_sh[(2, 0)]) - math.log(c_h0[(2, 0)])) / (eps_I ** 2)
    dln4_sh = 2.0 * (math.log(abs(c_sh[(4, 0)])) - math.log(abs(c_h0[(4, 0)]))) / (eps_I ** 2)
    ratio_sh_mf = dln4_sh / dln2_sh
    print(f"  Shifted h=0 (fixed muB): d2(ln|chi4B|)/d2(ln chi2B) = {ratio_sh_mf:.6f} (exact MF = 4.000000, dln2={dln2_sh:+.3e} < 0)")
    assert abs(ratio_sh_mf - 4.0) < 1e-3 and dln2_sh < 0.0

    # Nonzero mu_I rank-1 emergence
    for muI in [20.0, 40.0, 67.5]:
        ymI = solve_pure_isospin_muI(THETA0, muI)
        Tcm, muBcm, kpm = ymI[1], ymI[2], ymI[5]
        cm, _, _ = cec_susceptibilities(Tcm, muBcm - 1e-5, muI, THETA0, N=4)
        r11 = cm[(1, 1)] / cm[(2, 0)]
        r2I = cm[(0, 2)] / cm[(2, 0)]
        print(f"  Nonzero muI={muI:4.1f} MeV (dmuB=1e-5): chi11/chi2B={r11:+.6f} (kp*muI={kpm*muI:+.6f}), "
              f"chi2I/chi2B={r2I:+.6f} ((kp*muI)^2={(kpm*muI)**2:+.6f})")
        assert abs(r11 - kpm * muI) / abs(kpm * muI) < 1e-2
        assert abs(r2I - (kpm * muI) ** 2) / ((kpm * muI) ** 2) < 2e-2

    # First-order Maxwell equal-area construction & exact 2nd-order Clausius-Clapeyron jump identity
    def s_scalar(T0):
        a, b, T0s, d = unpack(THETA0)[0]
        return (T0 ** 3) * (a * math.tanh((T0 - T0s) / d) + b)

    def sp_scalar(T0):
        return alpha_jets_BI(T0, THETA0, 1)[2].c[0]

    def solve_coex(muB, muI=0.0):
        def D_fn(T0):
            aBj, aIj = alpha_jets_BI(T0, THETA0, 2)[:2]
            return 1.0 + 0.5 * jet_derivs(aBj)[1] * muB ** 2 + 0.5 * jet_derivs(aIj)[1] * muI ** 2
        s1 = brentq(D_fn, 124.0, T0c0, xtol=1e-13)
        s2 = brentq(D_fn, T0c0, 152.0, xtol=1e-13)
        def Ts_fn(T0):
            aBj, aIj = alpha_jets_BI(T0, THETA0, 1)[:2]
            return T0 + 0.5 * aBj.c[0] * muB ** 2 + 0.5 * aIj.c[0] * muI ** 2
        tmin, tmax = Ts_fn(s2), Ts_fn(s1)
        def mres(Tt):
            tl = brentq(lambda t: Ts_fn(t) - Tt, 102.0, s1, xtol=1e-13)
            th = brentq(lambda t: Ts_fn(t) - Tt, s2, 178.0, xtol=1e-13)
            # Exact integration by parts: int_{tl}^{th} (Ts - Tt) s' dt
            # = [t s(t) - Tt s(t) - 0.5*muB^2*F_B(t) - 0.5*muI^2*F_I(t)]_{tl}^{th} - int_{tl}^{th} s(t) dt
            int_s, _ = quad(s_scalar, tl, th, epsabs=1e-8, epsrel=1e-11)
            FBh, FIh = alpha_jets_BI(th, THETA0, 1)[3].c[0], alpha_jets_BI(th, THETA0, 1)[4].c[0]
            FBl, FIl = alpha_jets_BI(tl, THETA0, 1)[3].c[0], alpha_jets_BI(tl, THETA0, 1)[4].c[0]
            boundary = ((th - Tt) * s_scalar(th) - (tl - Tt) * s_scalar(tl)
                        - 0.5 * (muB ** 2) * (FBh - FBl) - 0.5 * (muI ** 2) * (FIh - FIl))
            return boundary - int_s
        T_coex = brentq(mres, tmin + 1e-6 * (tmax - tmin), tmax - 1e-6 * (tmax - tmin), xtol=1e-12)
        tl = brentq(lambda t: Ts_fn(t) - T_coex, 102.0, s1, xtol=1e-13)
        th = brentq(lambda t: Ts_fn(t) - T_coex, s2, 178.0, xtol=1e-13)
        return T_coex, tl, th

    print("  First-order Maxwell construction & 2nd-order Clausius-Clapeyron identity (muI=0):")
    for dmuB in [5.0, 20.0, 50.0]:
        muB = muBc0 + dmuB
        T_c, tl, th = solve_coex(muB, 0.0)
        T_cp, _, _ = solve_coex(muB, 0.05)
        d2Tc_dI2 = 2.0 * (T_cp - T_c) / (0.05 ** 2)
        Ds = s_scalar(th) - s_scalar(tl)
        FBh, FIh = alpha_jets_BI(th, THETA0, 1)[3].c[0], alpha_jets_BI(th, THETA0, 1)[4].c[0]
        FBl, FIl = alpha_jets_BI(tl, THETA0, 1)[3].c[0], alpha_jets_BI(tl, THETA0, 1)[4].c[0]
        DnB = muB * (FBh - FBl)
        DT2chi2I = FIh - FIl
        cc_rhs = -Ds * d2Tc_dI2
        rel_cc = abs(DT2chi2I - cc_rhs) / abs(DT2chi2I)
        print(f"    muB={muB:6.2f} (T_coex={T_c:6.2f}): T^2*Dchi2I={DT2chi2I:+.4e}, -Ds*d2T/dmuI2={cc_rhs:+.4e} "
              f"(rel_err={rel_cc:.2e}), T^2*Dchi2I/DnB={DT2chi2I/DnB:+.6f} (kp={kp:+.6f})")
        assert rel_cc < 1e-7

    # ------------------------------------------------------------------
    # SECTION 4B: Machine-Precision Verification of 3D Ising Theorems
    # ------------------------------------------------------------------
    print("\n[SECTION 4B] Verification of 3D-Ising Scaling Theorems (Kos et al. 1603.04436)")
    exp_shift_ratio = 1.0 + 2.0 * DELTA_IS / (DELTA_IS - 1.0)
    print(f"  3D Ising exponents: beta={BETA_IS:.6f}, delta={DELTA_IS:.6f}, gamma={GAMMA_IS:.6f}, "
          f"alpha={ALPHA_IS:.6f}, nu={NU_IS:.6f}, beta*delta={BD_IS:.6f}")
    print(f"  SGZJ normalization: th0={TH0_IS:.6f}, M0={M0_IS:.6f}, H0={H0_IS:.6f}, 1+2*delta/(delta-1)={exp_shift_ratio:.6f}")

    # Lattice-anchored linear mapping for 3D Ising verification
    h_T, h_B, h_II = 1.0 / Tc0, -s_coex / Tc0, kp * (-s_coex / Tc0)
    r_T, r_B, r_II = 0.0, -1.0 / muBc0, kl * (-1.0 / muBc0)
    P_scale = Tc0 ** 4

    def ising_chis(T, muB, muI, N=6):
        dT, dB = T - Tc0, muB - muBc0
        x = Poly2D.var_x(0.0, N)
        y = Poly2D.var_y(0.0, N)
        muIp = muI + y
        r_p = r_T * dT + r_B * (dB + x) + 0.5 * r_II * (muIp * muIp)
        h_p = h_T * dT + h_B * (dB + x) + 0.5 * h_II * (muIp * muIp)
        p_p = P_scale * ising_poly2d(r_p, h_p)
        fact = [math.factorial(k) for k in range(N + 2)]
        out = {}
        for n in range(N + 1):
            for m in range(N + 1 - n):
                if n == 0 and m == 0:
                    continue
                out[(n, m)] = fact[n] * fact[m] * p_p.c[n, m] * (T ** (n + m - 4))
        return out

    # Off h=0 (3D Ising)
    ci_off = ising_chis(Tc0, muBc0 - 1e-4, 0.0, N=6)
    i22_off = ci_off[(2, 2)] / ci_off[(3, 0)]
    i42_off = ci_off[(4, 2)] / ci_off[(5, 0)]
    i4I_off = ci_off[(0, 4)] / ci_off[(2, 0)]
    print(f"  3D Ising off h=0 (dmuB=1e-4): chi22/chi3={i22_off:+.6f}, chi42/chi5={i42_off:+.6f} (Tc*kp={Tc0*kp:+.6f}), "
          f"chi4I/chi2B={i4I_off:+.6f} (3(Tc*kp)^2={3*(Tc0*kp)**2:+.6f})")
    assert abs(i22_off - Tc0 * kp) / (Tc0 * kp) < 1e-2
    assert abs(i42_off - Tc0 * kp) / (Tc0 * kp) < 1e-2
    assert abs(i4I_off - 3.0 * (Tc0 * kp) ** 2) / (3.0 * (Tc0 * kp) ** 2) < 3e-2

    # On h=0, r>0, symmetric linear mapping (a_p = 0)
    ci_h0 = ising_chis(Tc0 - s_coex * 1e-2, muBc0 - 1e-2, 0.0, N=6)
    i22_h0 = ci_h0[(2, 2)] / ci_h0[(3, 0)]
    i42_h0 = ci_h0[(4, 2)] / ci_h0[(5, 0)]
    irel_h0 = (ci_h0[(4, 2)] / ci_h0[(4, 0)]) / (ci_h0[(2, 2)] / ci_h0[(2, 0)])
    print(f"  3D Ising on h=0 (a_p=0, dmuB=1e-2): chi22/chi3={i22_h0:+.6f} ({r22_3_sym:+.6f}), "
          f"chi42/chi5={i42_h0:+.6f} ({r42_5_sym:+.6f}), (42/4)/(22/2)={irel_h0:+.6f} ({rel_h0_is_sym:+.6f})")
    assert abs(i22_h0 - r22_3_sym) < 1e-4
    assert abs(i42_h0 - r42_5_sym) < 1e-4
    assert abs(irel_h0 - rel_h0_is_sym) < 1e-3

    # Shifted h=0 at fixed muB (3D Ising)
    T_sh_is = Tc0 - s_coex * 1e-2 + 0.5 * (c_T - s_coex * c_B) * (1e-3 ** 2)
    ci_sh = ising_chis(T_sh_is, muBc0 - 1e-2, 1e-3, N=4)
    dln2_is = 2.0 * (math.log(ci_sh[(2, 0)]) - math.log(ci_h0[(2, 0)])) / (1e-3 ** 2)
    dln4_is = 2.0 * (math.log(abs(ci_sh[(4, 0)])) - math.log(abs(ci_h0[(4, 0)]))) / (1e-3 ** 2)
    print(f"  3D Ising shifted h=0 (fixed muB): d2(ln|chi4B|)/d2(ln chi2B) = {dln4_is/dln2_is:.6f} (exact {exp_shift_ratio:.6f})")
    assert abs(dln4_is / dln2_is - exp_shift_ratio) < 1e-3

    # Complete scaling (a_p != 0, b_p != 0) on true zero-ordering-field locus tilde_h = 0 -> exact integer 5!
    # Also verify bare analytic curve h_bare = 0 (including singular f(r,0) ~ r^{2-alpha})!
    for ap_t, bp_t in [(0.1, 0.2), (0.3, 0.5)]:
        wd, _, _, _, _ = exact_complete_scaling_h0(1e-8, a_p=ap_t, b_p=bp_t, include_f0=False)
        cs_int5 = (wd[5] / wd[4]) / (wd[3] / wd[2])
        assert abs(cs_int5 - 5.0) < 2e-5
    wd1, _, _, _, _ = exact_complete_scaling_h0(1e-8, a_p=0.1, b_p=0.2, include_f0=False)
    cs_int5_1 = (wd1[5] / wd1[4]) / (wd1[3] / wd1[2])
    wd_bare, f0_b, f2_b, f4_b, f6_b = exact_complete_scaling_h0(1e-8, a_p=0.1, b_p=0.2, include_f0=True)
    cs_bare = (wd_bare[5] / wd_bare[4]) / (wd_bare[3] / wd_bare[2])
    cs_bare_th = (15.0 + (f0_b * f6_b) / (f2_b * f4_b)) / (3.0 + (f0_b * f4_b) / (f2_b ** 2))
    assert abs(cs_bare - cs_bare_th) < 1e-4
    print(f"  3D Ising Complete Scaling (a_p=0.1, b_p=0.2, r=1e-8) on tilde_h=0: "
          f"(w5/w4)/(w3/w2) = {cs_int5_1:.8f} (exact universal integer = 5.00000000; also verified at a_p=0.3, b_p=0.5)")
    print(f"  3D Ising Complete Scaling on bare h_bare=0 (with f0 ~ r^(2-alpha)): "
          f"(w5/w4)/(w3/w2) = {cs_bare:.6f} (universal theory = {cs_bare_th:.6f})")

    # Nonzero mu_I rank-1 emergence in 3D Ising
    for muI in [20.0, 40.0, 67.5]:
        ci_m = ising_chis(Tc0 + 0.5 * c_T * muI ** 2, muBc0 + 0.5 * c_B * muI ** 2 - 1e-6, muI, N=4)
        print(f"  3D Ising nonzero muI={muI:4.1f} MeV (dmuB=1e-6): "
              f"chi11/chi2B={ci_m[(1,1)]/ci_m[(2,0)]:+.6f} (kp*muI={kp*muI:+.6f}), "
              f"chi2I/chi2B={ci_m[(0,2)]/ci_m[(2,0)]:+.6f} ((kp*muI)^2={(kp*muI)**2:+.6f})")
        assert abs(ci_m[(1, 1)] / ci_m[(2, 0)] - kp * muI) / (kp * muI) < 5e-3
        assert abs(ci_m[(0, 2)] / ci_m[(2, 0)] - (kp * muI) ** 2) / ((kp * muI) ** 2) < 1e-2

    # ------------------------------------------------------------------
    # SECTION 5: Quantitative Benchmark Susceptibilities & Non-Monotonicity
    # ------------------------------------------------------------------
    print("\n[SECTION 5] Quantitative Benchmark Susceptibilities Near CEP0 (CEC EoS)")
    res_low, T0_low_v, D_low_v = cec_susceptibilities(80.0, muBc0, 0.0, THETA0, N=6)
    print(f"  T_low=80 MeV background check (T0_low={T0_low_v:.2f} MeV, D={D_low_v:.3f}): "
          f"chi2B_low={res_low[(2,0)]*(Tc0/80)**(-2):.2e}, chi4B_low={res_low[(4,0)]:.2e}, "
          f"chi22_low={res_low[(2,2)]:.2e}, chi42_low={res_low[(4,2)]*(Tc0/80)**2:.2e}")

    pts = [
        ("Hadronic (dT=-5, dmuB=-30)", Tc0 - 5.0, muBc0 - 30.0),
        ("Hadronic (dT=-2, dmuB=-20)", Tc0 - 2.0, muBc0 - 20.0),
        ("Hadronic (dT= 0, dmuB=-30)", Tc0,       muBc0 - 30.0),
        ("Hadronic (dT= 0, dmuB=-10)", Tc0,       muBc0 - 10.0),
        ("Hadronic (dT=-2, dmuB=  0)", Tc0 - 2.0, muBc0),
        ("QGP      (dT=+2, dmuB=  0)", Tc0 + 2.0, muBc0),
        ("QGP      (dT=+5, dmuB=-10)", Tc0 + 5.0, muBc0 - 10.0),
        ("On h=0   (dmuB=-30)",        T0c0 + 0.5 * iv[4] * (muBc0 - 30.0) ** 2, muBc0 - 30.0),
        ("On h=0   (dmuB=-10)",        T0c0 + 0.5 * iv[4] * (muBc0 - 10.0) ** 2, muBc0 - 10.0),
    ]
    for lbl, Tp, muBp in pts:
        c0, _, _ = cec_susceptibilities(Tp, muBp, 0.0, THETA0, N=6)
        c10, _, _ = cec_susceptibilities(Tp, muBp, 10.0, THETA0, N=4)
        c30, _, _ = cec_susceptibilities(Tp, muBp, 30.0, THETA0, N=4)
        f10 = 0.5 * (10.0 / Tp) ** 2
        f30 = 0.5 * (30.0 / Tp) ** 2
        d2_10_q = f10 * c0[(2, 2)] / c0[(2, 0)] * 100.0
        d4_10_q = f10 * c0[(4, 2)] / c0[(4, 0)] * 100.0
        d2_30_q = f30 * c0[(2, 2)] / c0[(2, 0)] * 100.0
        d4_30_q = f30 * c0[(4, 2)] / c0[(4, 0)] * 100.0
        d2_30_e = (c30[(2, 0)] - c0[(2, 0)]) / c0[(2, 0)] * 100.0
        d4_30_e = (c30[(4, 0)] - c0[(4, 0)]) / c0[(4, 0)] * 100.0
        print(f"  {lbl:27s}: chi2B={c0[(2,0)]:+.3e}, chi4B={c0[(4,0)]:+.3e}, chi22={c0[(2,2)]:+.3e}, "
              f"chi42={c0[(4,2)]:+.3e}, chi4I={c0[(0,4)]:+.3e}")
        print(f"     muI=10 MeV (O(muI^2)): dchi2B={d2_10_q:+6.2f}%, dchi4B={d4_10_q:+7.2f}% | "
              f"muI=30 MeV: dchi2B={d2_30_q:+6.1f}% (full {d2_30_e:+6.1f}%), "
              f"dchi4B={d4_30_q:+7.1f}% (full {d4_30_e:+7.1f}%), chi11(30)={c30[(1,1)]:+.3e}, chi2I(30)={c30[(0,2)]:.3f}")

    # Two-scale non-monotonicity & chi_4^B sign flip on h=0
    print("\n  Two-scale non-monotonicity (mu_I^turn) and chi_4^B sign flip (mu_I^flip) on h=0:")
    flips = []
    turns = []
    for dmuB in [30.0, 10.0, 1.0, 0.1]:
        muB = muBc0 - dmuB
        Th0 = T0c0 + 0.5 * iv[4] * muB ** 2
        mI_flip = brentq(lambda m: cec_susceptibilities(Th0, muB, m, THETA0, N=4)[0][(4, 0)], 0.05, 35.0, xtol=1e-9)
        res_pk = minimize_scalar(
            lambda m: -cec_susceptibilities(Th0, muB, m, THETA0, N=4)[0][(2, 0)],
            bounds=(0.0, mI_flip), method="bounded", options={"xatol": 1e-9}
        )
        mI_turn = res_pk.x
        c0 = cec_susceptibilities(Th0, muB, 0.0, THETA0, N=4)[0]
        cpk = cec_susceptibilities(Th0, muB, mI_turn, THETA0, N=4)[0]
        flips.append(mI_flip)
        turns.append(mI_turn)
        print(f"    dmuB=-{dmuB:4.1f} MeV (T={Th0:6.2f}): muI_turn={mI_turn:7.4f} MeV (+{(cpk[(2,0)]/c0[(2,0)]-1)*100:.2f}% peak), "
              f"muI_flip={mI_flip:7.4f} MeV (chi4B(0)={c0[(4,0)]:+.2e} -> 0)")
    # Verify asymptotic scaling exponents between dmuB=1.0 and dmuB=0.1 (factor of 10 in r):
    exp_turn = math.log10(turns[2] / turns[3])
    exp_flip = math.log10(flips[2] / flips[3])
    print(f"  Verified asymptotic scaling on h=0 (dmuB 1.0 -> 0.1 MeV): "
          f"muI_turn ~ r^{exp_turn:.4f} (exact MF: 1.0000), muI_flip ~ r^{exp_flip:.4f} (exact MF: 0.7500)")
    assert abs(exp_turn - 1.0) < 0.02 and abs(exp_flip - 0.75) < 0.02

    print("\nALL CHECKS PASSED SUCCESSFULLY (EXIT 0).")


if __name__ == "__main__":
    main()
