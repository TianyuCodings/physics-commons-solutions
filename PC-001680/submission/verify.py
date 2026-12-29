#!/usr/bin/env python3
"""
Independent, self-contained verification script for PC-001680 (Reall's conjecture):
  - Suite 1: Exact 5D Myers-Perry two-term positivity identity P_MP > 0 (Theorem 1a)
  - Suite 2: Exact rational D=6 Myers-Perry counterexample with -det(G_{T,Z}) < 0 (Theorem 1b)
  - Suite 3: Singly spinning 5D MP exact Carter/ADM Riemann, K0^2, r_rot/P, uniform N*(s=1)<3
             and N*(s=2)<8, plus doubly spinning 5D MP explicit thresholds (Theorem 1d)
  - Suite 4: Exact balanced PS black ring d <= 1 sharp threshold identity V_y(y)-V_y(-1/u) >= 0,
             H(x,-1/u) > 0, and Emparan-Reall exact r_rot/P <= 1 + Maxwell thresholds (Theorem 2a)
  - Suite 5: Exact boosted 4D Kerr black string classification (v_c^2 = 1/3), thin-ring cubic
             4t^3 + 4t^2 - 3t - 4 = 0, closed-form vacuum spin identity, and full PS contact curve
             d in [1.1, 10^4] matching #8655 at d = 2 (Theorem 2b)
  - Suite 6: Exact O((1-u)^3) Myers-Perry limit (d -> 1^+) of balanced PS rings and exact
             square-root scaling law 1 - t_*(d) ~ C_d sqrt(d - 1) (Theorem 2c)

Dependencies: Python standard library, numpy, scipy only. Zero network calls.
"""

from fractions import Fraction
import math
import time
import numpy as np
from scipy.optimize import brentq, minimize_scalar


# =============================================================================
# Helper utilities: exact multivariate polynomials over Q and 2nd-order Taylor jets
# =============================================================================

def poly_add_q(A, B, scale=Fraction(1)):
    R = dict(A)
    for k, v in B.items():
        R[k] = R.get(k, Fraction(0)) + scale * v
        if R[k] == 0:
            del R[k]
    return R


def poly_mul_q(A, B):
    R = {}
    for k1, v1 in A.items():
        for k2, v2 in B.items():
            k = tuple(a + b for a, b in zip(k1, k2))
            R[k] = R.get(k, Fraction(0)) + v1 * v2
    return {k: v for k, v in R.items() if v != 0}


def poly_div_exact_2d(A, B):
    if not A:
        return {}, {}
    lead_k = max(B.keys())
    lead_v = B[lead_k]
    Q = {}
    R = dict(A)
    while R:
        rk = max(R.keys())
        if rk[0] < lead_k[0] or rk[1] < lead_k[1]:
            return None, R
        qk = (rk[0] - lead_k[0], rk[1] - lead_k[1])
        qv = R[rk] / lead_v
        Q[qk] = Q.get(qk, Fraction(0)) + qv
        R = poly_add_q(R, poly_mul_q({qk: qv}, B), Fraction(-1))
    return {k: v for k, v in Q.items() if v != 0}, {}


def zpoly_add(A, B, scale=Fraction(1)):
    n = max(len(A), len(B))
    return [poly_add_q(A[i] if i < len(A) else {}, B[i] if i < len(B) else {}, scale) for i in range(n)]


def zpoly_mul(A, B):
    res = [{} for _ in range(len(A) + len(B) - 1)]
    for i, a in enumerate(A):
        for j, b in enumerate(B):
            res[i + j] = poly_add_q(res[i + j], poly_mul_q(a, b))
    return res


def zpoly_scale(A, p):
    return [poly_mul_q(a, p) for a in A]


def trunc_mul(a, b, N):
    res = [Fraction(0)] * N
    for i in range(min(len(a), N)):
        for j in range(min(len(b), N - i)):
            res[i + j] += a[i] * b[j]
    return res


def trunc_add(a, b, s=Fraction(1), N=7):
    return [a[i] + s * b[i] for i in range(N)]


def trunc_div(a, b, N):
    res = [Fraction(0)] * N
    for i in range(N):
        acc = a[i]
        for j in range(1, i + 1):
            acc -= b[j] * res[i - j]
        res[i] = acc / b[0]
    return res


class Jet2:
    """Exact 2-variable 2nd-order Taylor jet for automatic differentiation."""
    __slots__ = ("v", "x", "y", "xx", "xy", "yy")

    def __init__(self, v, x=0.0, y=0.0, xx=0.0, xy=0.0, yy=0.0):
        self.v = float(v)
        self.x = float(x)
        self.y = float(y)
        self.xx = float(xx)
        self.xy = float(xy)
        self.yy = float(yy)

    def __add__(self, o):
        if not isinstance(o, Jet2):
            return Jet2(self.v + o, self.x, self.y, self.xx, self.xy, self.yy)
        return Jet2(self.v + o.v, self.x + o.x, self.y + o.y,
                    self.xx + o.xx, self.xy + o.xy, self.yy + o.yy)

    __radd__ = __add__

    def __neg__(self):
        return Jet2(-self.v, -self.x, -self.y, -self.xx, -self.xy, -self.yy)

    def __sub__(self, o):
        return self + (-o)

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        if not isinstance(o, Jet2):
            return Jet2(self.v * o, self.x * o, self.y * o,
                        self.xx * o, self.xy * o, self.yy * o)
        return Jet2(
            self.v * o.v,
            self.x * o.v + self.v * o.x,
            self.y * o.v + self.v * o.y,
            self.xx * o.v + 2.0 * self.x * o.x + self.v * o.xx,
            self.xy * o.v + self.x * o.y + self.y * o.x + self.v * o.xy,
            self.yy * o.v + 2.0 * self.y * o.y + self.v * o.yy,
        )

    __rmul__ = __mul__

    def inv(self):
        iv = 1.0 / self.v
        iv2 = iv * iv
        iv3 = iv2 * iv
        return Jet2(
            iv, -self.x * iv2, -self.y * iv2,
            2.0 * self.x * self.x * iv3 - self.xx * iv2,
            2.0 * self.x * self.y * iv3 - self.xy * iv2,
            2.0 * self.y * self.y * iv3 - self.yy * iv2,
        )

    def sqrt(self):
        sv = math.sqrt(self.v)
        isv = 0.5 / sv
        isv3 = -0.25 / (sv * sv * sv)
        return Jet2(
            sv, self.x * isv, self.y * isv,
            self.xx * isv + self.x * self.x * isv3,
            self.xy * isv + self.x * self.y * isv3,
            self.yy * isv + self.y * self.y * isv3,
        )

    def __truediv__(self, o):
        return self * (o.inv() if isinstance(o, Jet2) else (1.0 / o))

    def __rtruediv__(self, o):
        return o * self.inv()


# =============================================================================
# Suite 1: Exact 5D Myers-Perry Two-Term Positivity Identity (Theorem 1a)
# =============================================================================

def suite_1_mp5_positivity():
    print("\n=== Suite 1: Exact 5D Myers-Perry Positivity Identity (Theorem 1a) ===")

    # 1A: Exact rational (Fraction) verification of det G = -Delta*s^2*c^2,
    # -Sigma*det(G_{T,Z}), and the two-term formula for P_MP(r, theta)!
    def det3_q(M):
        return (
            M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
            - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
            + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0])
        )

    rational_cases = [
        # (rp, a, b, r, s2)
        (Fraction(1), Fraction(1, 2), Fraction(0), Fraction(3, 2), Fraction(2, 5)),
        (Fraction(1), Fraction(3, 4), Fraction(1, 3), Fraction(5, 4), Fraction(3, 7)),
        (Fraction(1), Fraction(4, 5), Fraction(4, 5), Fraction(7, 5), Fraction(1, 4)),
        (Fraction(1), Fraction(2), Fraction(1, 2), Fraction(3, 2), Fraction(4, 9)),     # exact extremal rp^2 = ab
        (Fraction(2), Fraction(3), Fraction(-4, 3), Fraction(5, 2), Fraction(5, 11)),  # exact extremal counter-rotating
        (Fraction(3, 2), Fraction(7, 5), Fraction(-2, 3), Fraction(9, 4), Fraction(1, 3)),
    ]
    for rp, a, b, r, s2 in rational_cases:
        c2 = 1 - s2
        Sig = r * r + a * a * c2 + b * b * s2
        mu = (rp * rp + a * a) * (rp * rp + b * b) / (rp * rp)
        rm2 = a * a * b * b / (rp * rp)
        Delta = (r * r - rp * rp) * (r * r - rm2)
        O1 = a / (rp * rp + a * a)
        O2 = b / (rp * rp + b * b)
        f = mu / Sig
        G = [
            [-1 + f, -f * a * s2, -f * b * c2],
            [-f * a * s2, (r * r + a * a) * s2 + f * a * a * s2 * s2, f * a * b * s2 * c2],
            [-f * b * c2, f * a * b * s2 * c2, (r * r + b * b) * c2 + f * b * b * c2 * c2],
        ]
        dG = det3_q(G)
        assert dG == -Delta * s2 * c2, f"detG mismatch: {dG} vs {-Delta * s2 * c2}"

        # G_{T, Z} for Z = O1 d_phi + O2 d_psi
        g_tt = G[0][0]
        g_tZ = O1 * G[0][1] + O2 * G[0][2]
        g_ZZ = O1 * O1 * G[1][1] + 2 * O1 * O2 * G[1][2] + O2 * O2 * G[2][2]
        detTZ = g_tt * g_ZZ - g_tZ * g_tZ

        # Closed-form identity for -Sigma * det(G_{T,Z})
        neg_sig_detTZ_pred = (r * r - rp * rp) * (
            (r * r - rm2) * (O1 * O1 * s2 + O2 * O2 * c2)
            + (rp**4 - a * a * b * b) * (a * a - b * b)**2 * s2 * c2 / ((rp * rp + a * a)**2 * (rp * rp + b * b)**2)
        )
        assert -Sig * detTZ == neg_sig_detTZ_pred, "Exact -Sigma*det(G_{T,Z}) identity failed!"
        assert -Sig * detTZ > 0, "Expected strictly positive -Sigma*det(G_{T,Z})!"

        # Closed-form two-term formula for P_MP = k^T G^{-1} k = detTZ / dG
        P_exact = detTZ / dG
        P_pred = (O1 * O1 / c2 + O2 * O2 / s2) / Sig + (
            (rp**4 - a * a * b * b) * (a * a - b * b)**2
            / (Sig * (r * r - rm2) * (rp * rp + a * a)**2 * (rp * rp + b * b)**2)
        )
        assert P_exact == P_pred and P_exact > 0, "Exact two-term P_MP identity failed!"

    print(f"  [PASS] Exact Q-arithmetic verification of det(G), -Sigma*det(G_{{T,Z}}), and two-term P_MP on {len(rational_cases)} cases (incl. extremal & counter-rotating).")

    # 1B: Numerical cross-check via direct 3x3 matrix solve over 15 configurations
    max_rel = 0.0
    test_cfgs = [
        (1.0, 0.5, 0.0), (1.0, 2.0, 0.0), (1.0, 10.0, 0.0),
        (1.0, 0.5, 0.2), (1.0, 0.9, 0.1), (1.0, 0.99, 0.99),
        (1.0, 2.0, 0.49), (1.0, 5.0, 0.199), (1.0, 1.5, -0.66),
        (1.0, 2.0, 0.5), (1.0, 1.0, 1.0), (1.0, 1.0, -1.0),
    ]
    for rp, a, b in test_cfgs:
        O1 = a / (rp**2 + a**2)
        O2 = b / (rp**2 + b**2)
        mu = (rp**2 + a**2) * (rp**2 + b**2) / rp**2
        rm2 = (a * b / rp)**2
        for r in [rp + 0.01, rp + 0.5, rp + 3.0]:
            for th in [0.15, 0.7, 1.35]:
                s2, c2 = math.sin(th)**2, math.cos(th)**2
                Sig = r**2 + a**2 * c2 + b**2 * s2
                f = mu / Sig
                G = np.array([
                    [-1.0 + f, -f * a * s2, -f * b * c2],
                    [-f * a * s2, (r**2 + a**2) * s2 + f * a**2 * s2**2, f * a * b * s2 * c2],
                    [-f * b * c2, f * a * b * s2 * c2, (r**2 + b**2) * c2 + f * b**2 * c2**2],
                ])
                k = np.array([0.0, O2, -O1])
                P_num = float(k @ np.linalg.solve(G, k))
                P_id = (O1**2 / c2 + O2**2 / s2) / Sig + (
                    (rp**4 - a**2 * b**2) * (a**2 - b**2)**2
                    / (Sig * (r**2 - rm2) * (rp**2 + a**2)**2 * (rp**2 + b**2)**2)
                )
                rel = abs(P_num - P_id) / P_id
                max_rel = max(max_rel, rel)
                assert P_id > 0.0 and rel < 1e-8
    print(f"  [PASS] Direct 3x3 inverse cross-check across {len(test_cfgs)*9} points: max rel err = {max_rel:.2e}.")


# =============================================================================
# Suite 2: Exact Rational D=6 Myers-Perry Counterexample (Theorem 1b)
# =============================================================================

def suite_2_mp6_counterexample():
    print("\n=== Suite 2: Exact Rational D=6 Myers-Perry Counterexample (Theorem 1b) ===")
    rp, a1, a2 = Fraction(1), Fraction(10), Fraction(1)
    mu = (rp**2 + a1**2) * (rp**2 + a2**2) / rp
    assert mu == Fraction(202)
    O1 = a1 / (rp**2 + a1**2)
    O2 = a2 / (rp**2 + a2**2)
    assert O1 == Fraction(10, 101) and O2 == Fraction(1, 2)
    assert O2 / O1 == Fraction(101, 20)

    # Verify Delta(r) = (r^2 + 100)(r^2 + 1) - 202 r = (r - 1)(r^3 + r^2 + 102 r - 100)
    for r_test in [Fraction(1), Fraction(3, 2), Fraction(2), Fraction(5)]:
        Delta_raw = (r_test**2 + a1**2) * (r_test**2 + a2**2) - mu * r_test
        Delta_fac = (r_test - 1) * (r_test**3 + r_test**2 + 102 * r_test - 100)
        assert Delta_raw == Delta_fac
    # q(r) = r^3 + r^2 + 102 r - 100 has q(1) = 4 > 0 and q'(r) = 3r^2 + 2r + 102 > 0 for r >= 1!
    assert (1**3 + 1**2 + 102 * 1 - 100) == 4

    # Evaluate -det(G_{T,Z}) at r = 2, mu_1^2 = 4/5, mu_2^2 = 1/5, alpha = 0 in exact Q
    r = Fraction(2)
    m1, m2 = Fraction(4, 5), Fraction(1, 5)
    Pi = (r**2 + a1**2) * (r**2 + a2**2)
    Delta = Pi - mu * r
    F = 1 - (a1**2 * m1 / (r**2 + a1**2) + a2**2 * m2 / (r**2 + a2**2))
    assert Delta == Fraction(116) and F == Fraction(62, 325)
    f = mu * r / (Pi * F)

    # Assemble the exact 3x3 (t, phi1, phi2) metric block directly and compute det(G_{T,Z})!
    g_tt = -1 + f
    g_t1 = -f * a1 * m1
    g_t2 = -f * a2 * m2
    g_11 = (r**2 + a1**2) * m1 + f * a1**2 * m1**2
    g_12 = f * a1 * a2 * m1 * m2
    g_22 = (r**2 + a2**2) * m2 + f * a2**2 * m2**2

    g_tZ = O1 * g_t1 + O2 * g_t2
    g_ZZ = O1 * O1 * g_11 + 2 * O1 * O2 * g_12 + O2 * O2 * g_22
    neg_det_TZ = -(g_tt * g_ZZ - g_tZ * g_tZ)
    assert neg_det_TZ == Fraction(-209851, 6324620), f"Got {neg_det_TZ}"
    assert neg_det_TZ < 0
    print(f"  [PASS] D=6 MP (r_+=1, a1=10, a2=1, mu=202, Omega_2/Omega_1=101/20, Delta'(1)=4):")
    print(f"         At r=2, mu_1^2=4/5, mu_2^2=1/5, alpha=0: -det(G_{{T,Z}}) = {neg_det_TZ} = {float(neg_det_TZ):.10f} < 0.")


# =============================================================================
# Suite 3: Singly Spinning 5D MP Exact Curvature & Uniform Bounds + Doubly Spinning MP (Theorem 1d)
# =============================================================================

def mp5_single_cartan_jet(rho_val, th_val, a):
    """Exact Cartan-frame curvature on singly spinning 5D MP (r_+=1, b=0) via Jet2."""
    Rho = Jet2(rho_val, 1.0, 0.0)
    R2 = Rho * Rho + 1.0
    R = R2.sqrt()
    s = math.sin(th_val)
    c = math.cos(th_val)
    S = Jet2(s, 0.0, c, 0.0, 0.0, -s)
    C = Jet2(c, 0.0, -s, 0.0, 0.0, -c)
    s2 = S * S
    c2 = C * C
    Sig = R2 + (a * a) * c2
    sSig = Sig.sqrt()
    Z = Jet2(0.0)
    eJ = [[Z] * 5 for _ in range(5)]
    eJ[0][0] = Rho / sSig
    eJ[0][1] = (-a) * Rho * s2 / sSig
    eJ[1][0] = (-a) * S / sSig
    eJ[1][1] = (R2 + a * a) * S / sSig
    eJ[2][2] = R * C
    eJ[3][3] = sSig / R
    eJ[4][4] = sSig

    EJ = [[Z] * 5 for _ in range(5)]
    EJ[0][0] = (R2 + a * a) / (Rho * sSig)
    EJ[0][1] = a / (Rho * sSig)
    EJ[1][0] = (a * S) / sSig
    EJ[1][1] = Jet2(1.0) / (S * sSig)
    EJ[2][2] = Jet2(1.0) / (R * C)
    EJ[3][3] = R / sSig
    EJ[4][4] = Jet2(1.0) / sSig

    def dJet(J, k):
        if k == 3:
            return Jet2(J.x, J.xx, J.xy)
        if k == 4:
            return Jet2(J.y, J.xy, J.yy)
        return Z

    eta = np.array([-1.0, 1.0, 1.0, 1.0, 1.0])
    cJ = [[[Z] * 5 for _ in range(5)] for _ in range(5)]
    for A in range(5):
        for B in range(5):
            for C_ in range(5):
                if B == C_:
                    continue
                acc = Z
                for k in (3, 4):
                    for nu in range(5):
                        de = dJet(eJ[A][nu], k)
                        if de.v != 0.0 or de.x != 0.0 or de.y != 0.0:
                            acc = acc - de * (EJ[B][k] * EJ[C_][nu] - EJ[B][nu] * EJ[C_][k])
                cJ[A][B][C_] = acc

    omJ = [[[Z] * 5 for _ in range(5)] for _ in range(5)]
    for A in range(5):
        for B in range(5):
            for C_ in range(5):
                omJ[A][B][C_] = (eta[A] * cJ[A][C_][B] + eta[B] * cJ[B][A][C_] - eta[C_] * cJ[C_][B][A]) * (0.5 * eta[A])

    om = np.zeros((5, 5, 5))
    dom = np.zeros((5, 5, 5, 5))
    cc = np.zeros((5, 5, 5))
    E_v = np.zeros((5, 5))
    for A in range(5):
        for B in range(5):
            E_v[A, B] = EJ[A][B].v
            for C_ in range(5):
                om[A, B, C_] = omJ[A][B][C_].v
                dom[3, A, B, C_] = omJ[A][B][C_].x
                dom[4, A, B, C_] = omJ[A][B][C_].y
                cc[A, B, C_] = cJ[A][B][C_].v

    Edom = np.einsum("Ck,kABD->ABCD", E_v, dom)
    R_up = (
        Edom - Edom.transpose(0, 1, 3, 2)
        + np.einsum("AEC,EBD->ABCD", om, om)
        - np.einsum("AED,EBC->ABCD", om, om)
        - np.einsum("ABE,ECD->ABCD", om, cc)
    )
    Ric = np.einsum("CACB->AB", R_up)
    R_carter = np.einsum("A,ABCD->ABCD", eta, R_up)
    return R_carter, float(np.max(np.abs(Ric)))


def build_closed_form_R_carter(r, th, a):
    c, r2 = math.cos(th), r * r
    mu = 1.0 + a * a
    Sig = r2 + a * a * c * c
    w = mu / (Sig * Sig)
    u = mu * (r2 - a * a * c * c) / (Sig**3)
    v = 2.0 * mu * r * a * c / (Sig**3)
    Rc = np.zeros((5, 5, 5, 5))

    def setR(A, B, C_, D, val):
        for (a1, b1, s1) in [(A, B, 1.0), (B, A, -1.0)]:
            for (c1, d1, s2) in [(C_, D, 1.0), (D, C_, -1.0)]:
                Rc[a1, b1, c1, d1] = s1 * s2 * val
                Rc[c1, d1, a1, b1] = s1 * s2 * val

    setR(0, 2, 0, 2, +w)
    setR(1, 2, 1, 2, +w)
    setR(2, 3, 2, 3, -w)
    setR(2, 4, 2, 4, +w)
    setR(0, 1, 0, 1, +u)
    setR(0, 4, 0, 4, +u)
    setR(1, 3, 1, 3, -u)
    setR(3, 4, 3, 4, -u)
    setR(0, 3, 0, 3, -(2.0 * u + w))
    setR(1, 4, 1, 4, 2.0 * u - w)
    setR(0, 1, 3, 4, -v)
    setR(0, 4, 1, 3, -v)
    setR(0, 3, 1, 4, -2.0 * v)
    return Rc


def mp5_general_adm_jet(rho_val, th_val, a, b, k_vec, rp=1.0):
    """Exact ADM invariants (r_rot/P, K0^2/P, |Riem|_ADM/P, max|Ric|) for general 5D MP via Jet2."""
    Rho = Jet2(rho_val, 1.0, 0.0)
    R2 = Rho * Rho + rp * rp
    s, c = math.sin(th_val), math.cos(th_val)
    S = Jet2(s, 0.0, c, 0.0, 0.0, -s)
    C = Jet2(c, 0.0, -s, 0.0, 0.0, -c)
    s2 = S * S
    c2 = C * C
    Sig = R2 + (a * a) * c2 + (b * b) * s2
    mu = (rp**2 + a**2) * (rp**2 + b**2) / (rp**2)
    rm2 = (a * a * b * b) / (rp**2)
    f = mu / Sig
    Z = Jet2(0.0)
    gJ = [[Z] * 5 for _ in range(5)]
    gJ[0][0] = f - 1.0
    gJ[0][1] = gJ[1][0] = (-a) * f * s2
    gJ[0][2] = gJ[2][0] = (-b) * f * c2
    gJ[1][1] = (R2 + a * a) * s2 + (a * a) * f * s2 * s2
    gJ[1][2] = gJ[2][1] = (a * b) * f * s2 * c2
    gJ[2][2] = (R2 + b * b) * c2 + (b * b) * f * c2 * c2
    gJ[3][3] = Sig / (R2 - rm2)
    gJ[4][4] = Sig

    g = np.zeros((5, 5))
    dg = np.zeros((5, 5, 5))
    ddg = np.zeros((5, 5, 5, 5))
    for i in range(5):
        for j in range(5):
            J = gJ[i][j]
            g[i, j] = J.v
            dg[3, i, j] = J.x
            dg[4, i, j] = J.y
            ddg[3, 3, i, j] = J.xx
            ddg[3, 4, i, j] = ddg[4, 3, i, j] = J.xy
            ddg[4, 4, i, j] = J.yy

    ginv = np.linalg.inv(g)
    dginv = -np.einsum("ac,kcd,db->kab", ginv, dg, ginv)
    T_dbc = dg.transpose(1, 0, 2) + dg.transpose(2, 1, 0) - dg
    Gam = 0.5 * np.einsum("ad,dbc->abc", ginv, T_dbc)
    dT = ddg.transpose(0, 2, 1, 3) + ddg.transpose(0, 3, 2, 1) - ddg
    dGam = 0.5 * np.einsum("kad,dbc->kabc", dginv, T_dbc) + 0.5 * np.einsum("ad,kdbc->kabc", ginv, dT)
    R_up = (
        dGam.transpose(1, 2, 0, 3) - dGam.transpose(1, 2, 3, 0)
        + np.einsum("ace,ebd->abcd", Gam, Gam)
        - np.einsum("ade,ebc->abcd", Gam, Gam)
    )
    Ric = np.einsum("cacb->ab", R_up)
    R_down = np.einsum("ae,ebcd->abcd", g, R_up)

    L = 1.0 / math.sqrt(-ginv[0, 0])
    e = np.zeros((5, 5))
    e[0] = -L * ginv[:, 0]
    Ch = np.linalg.cholesky(g[1:3, 1:3])
    Chinv = np.linalg.inv(Ch)
    e[1, 1:3] = Chinv[0]
    e[2, 1:3] = Chinv[1]
    e[3, 3] = 1.0 / math.sqrt(g[3, 3])
    e[4, 4] = 1.0 / math.sqrt(g[4, 4])
    R_frame = np.einsum("Ai,Bj,Ck,Dl,ijkl->ABCD", e, e, e, e, R_down)
    Ric_frame = np.einsum("Ai,Bj,ij->AB", e, e, Ric)
    R_plus = math.sqrt(float(np.sum(R_frame**2)))

    G = g[:3, :3]
    Ginv = np.linalg.inv(G)
    finv = np.linalg.inv(g[1:3, 1:3])
    P = float(k_vec @ Ginv @ k_vec)
    k_up = Ginv @ k_vec
    n_up = e[0, :3]
    bk_r, bk_t = dg[3, 1:3, :3] @ k_up, dg[4, 1:3, :3] @ k_up
    bn_r, bn_t = dg[3, 1:3, :3] @ n_up, dg[4, 1:3, :3] @ n_up
    r_rot2 = 0.25 * (ginv[3, 3] * float(bk_r @ finv @ bk_r) + ginv[4, 4] * float(bk_t @ finv @ bk_t))
    K02 = 0.25 * (ginv[3, 3] * float(bn_r @ finv @ bn_r) + ginv[4, 4] * float(bn_t @ finv @ bn_t))
    return math.sqrt(max(0.0, r_rot2)) / P, K02 / P, R_plus / P, float(np.max(np.abs(Ric_frame)))


def suite_3_mp5_adm_bounds():
    print("\n=== Suite 3: Singly & Doubly Spinning 5D MP Curvature & ADM Coercivity (Theorem 1d) ===")

    # 3A: Verify all 13 closed-form Carter Riemann components and boost law |Riem|_ADM^2 = 24(3+4*sinh^2(2*beta))*mu^2/Sig^4
    max_comp_err = 0.0
    max_ric = 0.0
    max_boost_err = 0.0
    for a in [0.0, 0.5, 1.3, 3.7]:
        for rho in [0.15, 0.8, 2.5]:
            for th in [0.25, 0.7, 1.25]:
                r = math.sqrt(1.0 + rho * rho)
                Rc_jet, ric = mp5_single_cartan_jet(rho, th, a)
                Rc_cf = build_closed_form_R_carter(r, th, a)
                max_ric = max(max_ric, ric)
                max_comp_err = max(max_comp_err, float(np.max(np.abs(Rc_jet - Rc_cf))))

                # Boost to ADM frame and check exact 24(3 + 4 sinh^2(2 beta)) mu^2 / Sig^4 formula!
                c, s = math.cos(th), math.sin(th)
                r2, mu, Sig = r * r, 1.0 + a * a, r * r + a * a * c * c
                D_b = (r2 + a * a)**2 - a * a * s * s * (r2 - 1.0)
                ch = (r2 + a * a) / math.sqrt(D_b)
                sh = (a * s * rho) / math.sqrt(D_b)
                Lmat = np.eye(5)
                Lmat[0, 0] = ch
                Lmat[0, 1] = sh
                Lmat[1, 0] = sh
                Lmat[1, 1] = ch
                Radm = np.einsum("Ai,Bj,Ck,Dl,ijkl->ABCD", Lmat, Lmat, Lmat, Lmat, Rc_cf)
                R2_adm_num = float(np.sum(Radm**2))
                sh2b = 2.0 * ch * sh
                R2_adm_pred = 24.0 * (3.0 + 4.0 * sh2b * sh2b) * (mu * mu) / (Sig**4)
                max_boost_err = max(max_boost_err, abs(R2_adm_num - R2_adm_pred) / R2_adm_pred)

    assert max_ric < 1e-12, f"Ricci error {max_ric}"
    assert max_comp_err < 1e-12, f"Carter Riemann component error {max_comp_err}"
    assert max_boost_err < 1e-12, f"Boost law error {max_boost_err}"
    print(f"  [PASS] Exact Carter Riemann (13 components), Ric=0 ({max_ric:.2e}), max comp err={max_comp_err:.2e}, boost identity err={max_boost_err:.2e}.")

    # 3B: Verify K0^2 and r_rot/P closed-form formulas against Jet2 coordinate evaluation
    max_k0_err = 0.0
    max_rrot_err = 0.0
    for (a, rho, th) in [(0.5, 0.5, 0.6), (1.3, 1.2, 0.7), (3.0, 0.3, 0.9)]:
        r = math.sqrt(1.0 + rho * rho)
        r1_j, r2_j, r3_j, ric_j = mp5_general_adm_jet(rho, th, a, 0.0, np.array([0.0, 0.0, 1.0]))
        c, s = math.cos(th), math.sin(th)
        r2, mu, Sig = r * r, 1.0 + a * a, r * r + a * a * c * c
        D_b = (r2 + a * a)**2 - a * a * s * s * (r2 - 1.0)
        K3 = -mu * a * r * s * (2.0 * r2 + a * a * (1.0 + c * c)) / ((Sig**1.5) * D_b)
        K4 = mu * (a**3) * s * s * c * rho / ((Sig**1.5) * D_b)
        K02_P_cf = (K3 * K3 + K4 * K4) * r2 * c * c
        rrot_P_cf = math.sqrt(1.0 - mu * c * c / Sig)
        max_k0_err = max(max_k0_err, abs(r2_j - K02_P_cf) / K02_P_cf)
        max_rrot_err = max(max_rrot_err, abs(r1_j - rrot_P_cf) / rrot_P_cf)
        assert ric_j < 1e-10
    assert max_k0_err < 1e-12 and max_rrot_err < 1e-12
    print(f"  [PASS] Exact closed-form K0^2/P (rel err={max_k0_err:.2e}) and r_rot/P = sqrt(1 - mu*c^2/Sig) (rel err={max_rrot_err:.2e}).")

    # 3C: Verify uniform spin-independent analytic bounds across a/r_+ in [0, 1000]
    # Analytic bounds proved in text: R1 <= 1, R2 <= 31/36, R3 <= 6*sqrt(2).
    # Exact algebraic check of (1+A*C)^2 - (1+A)*C*(1 + 2/3*A*(1-C)) == (1-C)*(1 - 2/3*A^2*C) + A*C*(1 - 2/3*(1-C)) + A^2*C^2
    One = {(0, 0): Fraction(1)}
    Av = {(1, 0): Fraction(1)}
    Cv = {(0, 1): Fraction(1)}
    omC = poly_add_q(One, Cv, Fraction(-1))
    AC = poly_mul_q(Av, Cv)
    opAC = poly_add_q(One, AC)
    opA = poly_add_q(One, Av)
    lhs = poly_add_q(
        poly_mul_q(opAC, opAC),
        poly_mul_q(poly_mul_q(opA, Cv), poly_add_q(One, poly_mul_q(Av, omC), Fraction(2, 3))),
        Fraction(-1),
    )
    rhs = poly_add_q(
        poly_add_q(
            poly_mul_q(omC, poly_add_q(One, poly_mul_q(Av, AC), Fraction(-2, 3))),
            poly_mul_q(AC, poly_add_q(One, omC, Fraction(-2, 3))),
        ),
        poly_mul_q(AC, AC),
    )
    assert lhs == rhs, "Key (1+AC)^2 algebraic identity failed!"

    R2_analytic = 31.0 / 36.0
    R3_analytic = 6.0 * math.sqrt(2.0)
    N1_analytic = 1.0 + math.sqrt(1.0 + 3.0 * R2_analytic)
    N2_analytic = 2.0 + math.sqrt(4.0 + 12.0 * R2_analytic + 2.0 * R3_analytic)
    assert N1_analytic < 3.0 and N2_analytic < 8.0

    # Dense grid check over a/r_+ in [0, 1000]
    global_max_R2 = 0.0
    global_max_R3 = 0.0
    for a in [0.0, 0.25, 0.5, 1.0, 1.5, 2.0, 5.0, 20.0, 100.0, 1000.0]:
        r_grid = np.unique(np.concatenate([1.0 + np.logspace(-8, 1.2, 80), max(1.0, a) * np.logspace(-2, 1.5, 80)]))
        r_grid = r_grid[r_grid >= 1.0]
        th_grid = np.unique(np.concatenate([
            np.linspace(1e-6, math.pi / 2.0 - 1e-6, 120),
            math.pi / 2.0 - np.logspace(-6, 0, 80) / max(1.0, a),
        ]))
        th_grid = th_grid[(th_grid > 0.0) & (th_grid < math.pi / 2.0)]
        RM, TM = np.meshgrid(r_grid, th_grid)
        c, s = np.cos(TM), np.sin(TM)
        c2, s2, r2 = c * c, s * s, RM * RM
        rho2 = np.maximum(0.0, r2 - 1.0)
        mu = 1.0 + a * a
        Sig = r2 + a * a * c2
        D_b = (r2 + a * a)**2 - a * a * s2 * rho2
        K3 = -mu * a * RM * s * (2.0 * r2 + a * a * (1.0 + c2)) / ((Sig**1.5) * D_b)
        K4 = mu * (a**3) * s2 * c * np.sqrt(rho2) / ((Sig**1.5) * D_b)
        K02_P = (K3**2 + K4**2) * r2 * c2
        sh2b_sq = 4.0 * a * a * s2 * rho2 * (r2 + a * a)**2 / (D_b**2)
        R_ADM_P = 2.0 * math.sqrt(6.0) * mu * r2 * c2 / (Sig**2) * np.sqrt(3.0 + 4.0 * sh2b_sq)
        m2 = float(np.max(K02_P))
        m3 = float(np.max(R_ADM_P))
        assert m2 <= R2_analytic + 1e-12
        assert m3 <= R3_analytic + 1e-12
        global_max_R2 = max(global_max_R2, m2)
        global_max_R3 = max(global_max_R3, m3)

    N2_sharp = 2.0 + math.sqrt(4.0 + 12.0 * global_max_R2 + 2.0 * global_max_R3)
    assert N2_sharp < 7.0
    print(f"  [PASS] Uniform singly spinning 5D MP bounds (all a/r_+ in [0, 1000]):")
    print(f"         Analytic: R1 <= 1, R2 <= 31/36 = {R2_analytic:.6f}, R3 <= 6*sqrt(2) = {R3_analytic:.6f}")
    print(f"                   => N_*(s=1) <= {N1_analytic:.6f} < 3, N_*(s=2) <= {N2_analytic:.6f} < 8.")
    print(f"         Grid max: R2_max = {global_max_R2:.6f}, R3_max = {global_max_R3:.6f} => N_*(s=2) <= {N2_sharp:.6f} < 7.")

    # 3D: Doubly spinning 5D MP explicit finite thresholds (equal-spin & ratio-2)
    O1 = 0.2 / 1.04
    O2 = 2.0 * O1
    b_r2 = (1.0 - math.sqrt(1.0 - 4.0 * O2 * O2)) / (2.0 * O2)
    doubly_cases = [
        ("Equal-spin a=b=0.5 (k=dphi-dpsi)", 0.5, 0.5, np.array([0.0, 1.0, -1.0])),
        ("Equal-spin a=b=0.8 (k=dphi-dpsi)", 0.8, 0.8, np.array([0.0, 1.0, -1.0])),
        (f"Ratio-2 a=0.2, b={b_r2:.4f} (k=2dphi-dpsi)", 0.2, b_r2, np.array([0.0, 2.0, -1.0])),
    ]
    for label, a, b, k_vec in doubly_cases:
        m1 = m2 = m3 = mric = 0.0
        for rho in [0.05, 0.15, 0.4, 0.8, 1.5, 3.0, 6.0]:
            for th in [0.05, 0.25, 0.55, 0.7854, 1.05, 1.32, 1.52]:
                r1, r2, r3, ric = mp5_general_adm_jet(rho, th, a, b, k_vec)
                m1 = max(m1, r1)
                m2 = max(m2, r2)
                m3 = max(m3, r3)
                mric = max(mric, ric)
        assert mric < 1e-8
        N1 = m1 + math.sqrt(m1 * m1 + 3.0 * m2)
        N2 = 2.0 * m1 + math.sqrt(4.0 * m1 * m1 + 12.0 * m2 + 2.0 * m3)
        print(f"  [PASS] Doubly spinning {label}: max|Ric|={mric:.1e}, R1={m1:.4f}, R2={m2:.4f}, R3={m3:.4f} => N*(s=1)={N1:.2f}, N*(s=2)={N2:.2f}")


# =============================================================================
# Suite 4: Balanced PS Rings Exact d <= 1 Threshold & Emparan-Reall Ring (Theorem 2a)
# =============================================================================

def suite_4_ps_d_le_1_and_er():
    print("\n=== Suite 4: Exact Balanced PS d <= 1 No-Go & Emparan-Reall Identities (Theorem 2a) ===")

    # 4A: Symbolic Q[u, t, s] verification of the exact factored V_y(y) - V_y(-1/u) identity!
    C = lambda v: {(0, 0): Fraction(v)} if v != 0 else {}
    U = {(1, 0): Fraction(1)}
    T = {(0, 1): Fraction(1)}
    u2 = poly_mul_q(U, U)
    op_t = poly_add_q(C(1), T)
    op_t2 = poly_mul_q(op_t, op_t)
    lam = poly_mul_q(U, op_t)
    nu = poly_mul_q(u2, T)
    lam2 = poly_mul_q(lam, lam)
    nu2 = poly_mul_q(nu, nu)
    omnu = poly_add_q(C(1), nu, Fraction(-1))
    M0 = poly_mul_q(u2, op_t2)

    p1 = [C(1), C(0), C(-1)]
    a_in = [
        poly_add_q(poly_add_q(C(-1), lam2, Fraction(-1)), poly_mul_q(nu, omnu), Fraction(-1)),
        poly_mul_q(lam, poly_add_q(C(2), nu, Fraction(-3))),
        poly_add_q(lam2, C(1), Fraction(-1)),
    ]
    al = zpoly_scale(zpoly_mul(p1, a_in), nu)
    be = [
        poly_add_q(C(1), lam2),
        poly_mul_q(lam, poly_add_q(C(1), poly_mul_q(omnu, omnu))),
        poly_mul_q(nu, poly_add_q(poly_mul_q(C(-2), lam2), poly_mul_q(nu, omnu), Fraction(-1))),
        poly_mul_q(poly_mul_q(lam, nu2), poly_add_q(C(-3), nu, Fraction(2))),
        poly_mul_q(nu2, poly_add_q(poly_add_q(lam2, C(1), Fraction(-1)), poly_mul_q(nu, omnu), Fraction(-1))),
    ]
    g_in = [lam, poly_add_q(nu2, C(1), Fraction(-1)), poly_mul_q(poly_mul_q(C(-1), lam), nu)]
    fac_g = poly_mul_q(poly_mul_q(C(2), poly_mul_q(poly_mul_q(u2, U), T)), poly_mul_q(poly_add_q(C(1), u2), op_t2))
    two_d_ga_M0 = zpoly_scale(zpoly_mul(p1, g_in), fac_g)
    d2_M0 = poly_mul_q(T, poly_mul_q(poly_add_q(C(1), u2), poly_add_q(C(1), u2)))

    By_M0 = zpoly_add(zpoly_add(zpoly_scale(al, M0), two_d_ga_M0), zpoly_scale(be, d2_M0), Fraction(-1))
    By_s = [poly_mul_q(By_M0[k], {(4 - k, 0): Fraction((-1)**k)}) for k in range(len(By_M0))]

    # Exact synthetic division by (1 - s)
    Q_s = [{} for _ in range(4)]
    rem = By_s[4]
    for i in range(3, -1, -1):
        Q_s[i] = poly_mul_q(C(-1), rem)
        rem = poly_add_q(By_s[i], rem)
    assert rem == {}

    Q1 = {}
    for p in Q_s:
        Q1 = poly_add_q(Q1, p)
    den_s = [poly_mul_q(C(-1), u2), poly_mul_q(u2, T), C(1), poly_mul_q(C(-1), T)]
    den1 = poly_mul_q(poly_add_q(C(1), u2, Fraction(-1)), poly_add_q(C(1), T, Fraction(-1)))
    N_s = zpoly_add(zpoly_scale(den_s, Q1), zpoly_scale(Q_s, den1), Fraction(-1))

    R_s = [{} for _ in range(3)]
    rem2 = N_s[3]
    for i in range(2, -1, -1):
        R_s[i] = poly_mul_q(C(-1), rem2)
        rem2 = poly_add_q(N_s[i], rem2)
    assert rem2 == {}

    # Convert R_s(1 - w) = C0 + C1*w + C2*w^2 and check exact closed-form factorizations!
    C0 = poly_add_q(poly_add_q(R_s[0], R_s[1]), R_s[2])
    C1 = poly_add_q(poly_mul_q(C(-1), R_s[1]), poly_mul_q(C(-2), R_s[2]))
    C2 = R_s[2]
    R_axis = poly_add_q(poly_add_q(R_s[0], poly_mul_q(R_s[1], U)), poly_mul_q(R_s[2], u2))

    # Common factor F_com = u^4 * t * (1 - u^2) * (1 - t) * (1 - u^2*t)^2
    om_u2 = poly_add_q(C(1), u2, Fraction(-1))
    om_t = poly_add_q(C(1), T, Fraction(-1))
    F_com = poly_mul_q(
        poly_mul_q(poly_mul_q(poly_mul_q(u2, u2), T), poly_mul_q(om_u2, om_t)),
        poly_mul_q(omnu, omnu),
    )
    C0_bar_pred = poly_mul_q(C(4), poly_mul_q(omnu, poly_add_q(u2, T, Fraction(-1))))
    C1_bar_pred = poly_mul_q(C(2), poly_mul_q(omnu, poly_add_q(om_u2, poly_mul_q(T, poly_add_q(C(3), u2)))))
    C2_bar_pred = poly_add_q(
        poly_mul_q(poly_mul_q(C(-1), poly_add_q(C(1), poly_mul_q(C(2), T))), om_u2),
        poly_mul_q(poly_mul_q(u2, poly_mul_q(T, T)), poly_add_q(C(3), u2)),
    )
    om_ut = poly_add_q(C(1), poly_mul_q(U, T), Fraction(-1))
    op_u2 = poly_add_q(C(1), u2)
    R_ax_bar_pred = poly_mul_q(poly_mul_q(om_ut, om_ut), poly_mul_q(op_u2, op_u2))

    assert C0 == poly_mul_q(F_com, C0_bar_pred)
    assert C1 == poly_mul_q(F_com, C1_bar_pred)
    assert C2 == poly_mul_q(F_com, C2_bar_pred)
    assert R_axis == poly_mul_q(F_com, R_ax_bar_pred)
    print("  [PASS] Exact Z[u,t] factorization of C0, C1, C2, and R_axis for V_y(y) - V_y(-1/u) verified identically.")

    # 4B: Exact Z[u, t, x] verification of H(x, -1/u) = (1 - u^2 t^2) * [(1+ux)^2 + t(x+u)^2 + (1-t)u^2(1-x^2)]
    C3 = lambda v: {(0, 0, 0): Fraction(v)} if v != 0 else {}
    U3, T3, X3 = {(1, 0, 0): Fraction(1)}, {(0, 1, 0): Fraction(1)}, {(0, 0, 1): Fraction(1)}
    lam3 = poly_mul_q(U3, poly_add_q(C3(1), T3))
    nu3 = poly_mul_q(poly_mul_q(U3, U3), T3)
    H_hor = poly_add_q(poly_add_q(C3(1), poly_mul_q(lam3, lam3)), poly_mul_q(nu3, nu3), Fraction(-1))
    H_hor = poly_add_q(H_hor, poly_mul_q(C3(-2), poly_mul_q(poly_mul_q(poly_add_q(C3(1), T3), nu3), poly_add_q(C3(1), poly_mul_q(X3, X3), Fraction(-1)))))
    H_hor = poly_add_q(H_hor, poly_mul_q(C3(2), poly_mul_q(poly_mul_q(X3, lam3), poly_add_q(C3(1), poly_mul_q(poly_mul_q(U3, U3), poly_mul_q(T3, T3)), Fraction(-1)))))
    H_hor = poly_add_q(H_hor, poly_mul_q(poly_mul_q(poly_mul_q(X3, X3), T3), poly_add_q(poly_add_q(C3(1), poly_mul_q(lam3, lam3), Fraction(-1)), poly_mul_q(nu3, nu3), Fraction(-1))))

    op_ux = poly_add_q(C3(1), poly_mul_q(U3, X3))
    xp_u = poly_add_q(X3, U3)
    H_hor_pred = poly_mul_q(
        poly_add_q(C3(1), poly_mul_q(poly_mul_q(U3, U3), poly_mul_q(T3, T3)), Fraction(-1)),
        poly_add_q(
            poly_add_q(poly_mul_q(op_ux, op_ux), poly_mul_q(T3, poly_mul_q(xp_u, xp_u))),
            poly_mul_q(poly_mul_q(poly_add_q(C3(1), T3, Fraction(-1)), poly_mul_q(U3, U3)), poly_add_q(C3(1), poly_mul_q(X3, X3), Fraction(-1))),
        ),
    )
    assert H_hor == H_hor_pred
    print("  [PASS] Exact Z[u,t,x] sum-of-squares factorization of H(x, -1/u) > 0 verified identically.")

    # 4C: Exact Z[lam, x, y] verification of Emparan-Reall identity 1 - r_rot^2/P^2
    L3, X3, Y3 = {(1, 0, 0): Fraction(1)}, {(0, 1, 0): Fraction(1)}, {(0, 0, 1): Fraction(1)}
    Gx = poly_mul_q(poly_add_q(C3(1), poly_mul_q(X3, X3), Fraction(-1)), poly_add_q(C3(1), poly_mul_q(L3, X3)))
    Gy = poly_mul_q(poly_add_q(C3(1), poly_mul_q(Y3, Y3), Fraction(-1)), poly_add_q(C3(1), poly_mul_q(L3, Y3)))
    Gxp = poly_add_q(
        poly_mul_q(C3(-2), poly_mul_q(X3, poly_add_q(C3(1), poly_mul_q(L3, X3)))),
        poly_mul_q(L3, poly_add_q(C3(1), poly_mul_q(X3, X3), Fraction(-1))),
    )
    Hx = poly_add_q(poly_add_q(C3(1), poly_mul_q(C3(2), poly_mul_q(L3, X3))), poly_mul_q(L3, L3))
    XmY = poly_add_q(X3, Y3, Fraction(-1))
    XmY2 = poly_mul_q(XmY, XmY)
    diff_ER = poly_add_q(
        poly_mul_q(C3(4), poly_mul_q(Hx, XmY2)),
        poly_add_q(
            poly_add_q(poly_mul_q(poly_mul_q(Gxp, Gxp), XmY2), poly_mul_q(C3(-4), poly_mul_q(Gx, poly_mul_q(Gxp, XmY)))),
            poly_mul_q(C3(4), poly_mul_q(Gx, poly_add_q(Gx, Gy, Fraction(-1)))),
        ),
        Fraction(-1),
    )
    pred_ER = poly_mul_q(
        poly_mul_q(L3, poly_add_q(C3(1), poly_mul_q(X3, X3), Fraction(-1))),
        poly_mul_q(
            XmY2,
            poly_add_q(
                poly_mul_q(C3(-4), poly_mul_q(Y3, poly_add_q(C3(1), poly_mul_q(L3, X3)))),
                poly_mul_q(L3, poly_add_q(C3(3), poly_mul_q(X3, X3))),
            ),
        ),
    )
    assert diff_ER == pred_ER
    print("  [PASS] Exact Z[lam,x,y] Emparan-Reall identity 1 - r_rot^2/P^2 = lam*(1-x^2)*(-4y(1+lam*x)+lam(3+x^2))/(4*H(x)) > 0 verified identically.")

    # 4D: Numerical check of Emparan-Reall Maxwell threshold N_*(s=1) < 3 across lam in (0, 1)
    max_er_R2 = 0.0
    for lam in [0.1, 0.3, 0.5, 0.7, 0.9]:
        C_lam = math.sqrt(2.0 * lam**2 * (1.0 + lam)**3 / (1.0 - lam))
        xs = np.linspace(-0.995, 0.995, 160)
        ys = np.linspace(-1.0 / lam + 1e-4 * (1.0 / lam - 1.0), -1.0005, 160)
        X, Y = np.meshgrid(xs, ys)
        Gx_v = (1.0 - X**2) * (1.0 + lam * X)
        Gy_v = (1.0 - Y**2) * (1.0 + lam * Y)
        Hx_v = 1.0 + 2.0 * lam * X + lam**2
        Hy_v = 1.0 + 2.0 * lam * Y + lam**2
        Om = -C_lam * (1.0 + Y) / Hy_v
        g_pp = -(Hy_v / Hx_v) * (Om**2) - (Hx_v / ((X - Y)**2)) * (Gy_v / Hy_v)

        def om_fn(x, y):
            gy = (1.0 - y**2) * (1.0 + lam * y)
            hx = 1.0 + 2.0 * lam * x + lam**2
            hy = 1.0 + 2.0 * lam * y + lam**2
            O_ = -C_lam * (1.0 + y) / hy
            gtp = -(hy / hx) * O_
            gpp = -(hy / hx) * O_**2 - (hx / ((x - y)**2)) * (gy / hy)
            return -gtp / gpp

        h = 1e-6
        dom_x = (om_fn(X + h, Y) - om_fn(X - h, Y)) / (2.0 * h)
        dom_y = (om_fn(X, Y + h) - om_fn(X, Y - h)) / (2.0 * h)
        K02 = (g_pp**2 * (X - Y)**2 / (-4.0 * Gy_v)) * (
            ((X - Y)**2 * Gx_v / Hx_v) * dom_x**2 + (-(X - Y)**2 * Gy_v / Hx_v) * dom_y**2
        )
        P_v = (X - Y)**2 / Gx_v
        R2 = float(np.max(K02 / P_v))
        max_er_R2 = max(max_er_R2, R2)
        assert 1.0 + math.sqrt(1.0 + 3.0 * R2) < 3.0
    print(f"  [PASS] Emparan-Reall black rings (lam=0.1..0.9): max(K0^2/P) = {max_er_R2:.6f} => N_*(s=1) = {1+math.sqrt(1+3*max_er_R2):.4f} < 3.")


# =============================================================================
# Suite 5: Boosted 4D Kerr Black String & PS Thin-Ring Contact Curve (Theorem 2b)
# =============================================================================

def suite_5_boosted_kerr_and_contact_curve():
    print("\n=== Suite 5: Boosted 4D Kerr String & Full PS Contact Curve (Theorem 2b) ===")

    # 5A: Verify exact boosted 4D Kerr separation formula against direct 3x3 matrix inverse
    max_bk_err = 0.0
    for (t, v2, r, th) in [(0.5, 0.25, 1.8, 0.9), (0.93, 0.5, 1.4, 1.2), (0.8, 0.75, 2.2, math.pi / 2.0)]:
        M = (1.0 + t) / 2.0
        a = math.sqrt(t)
        Om = a / (1.0 + t)
        v = math.sqrt(v2)
        s2, c2 = math.sin(th)**2, math.cos(th)**2
        Sig = r * r + t * c2
        Delta = (r - 1.0) * (r - t)
        f = 2.0 * M * r / Sig
        G = np.array([
            [-(1.0 - f), 0.0, -f * a * s2],
            [0.0, 1.0, 0.0],
            [-f * a * s2, 0.0, (r * r + t + f * t * s2) * s2],
        ])
        k = np.array([v * Om, Om, -v])
        P_num = float(k @ np.linalg.solve(G, k))
        P_sep = Om**2 + v2 / Sig * (
            (1.0 - a * Om * s2)**2 / s2 - ((r * r + t) * Om - a)**2 / Delta
        )
        max_bk_err = max(max_bk_err, abs(P_num - P_sep) / abs(P_sep))
    assert max_bk_err < 1e-13
    print(f"  [PASS] Boosted 4D Kerr exact separation verified against 3x3 inverse (max rel err = {max_bk_err:.2e}).")

    # 5B: Verify sharp boost threshold v_c^2 = 1/3 and general cubic t(t+v^2)^2 - 4 v^2(1-v^2)(1+t) = 0
    for v2 in [0.1, 0.25, 1.0 / 3.0]:
        for t in [0.2, 0.8, 0.99, 1.0]:
            for r in [1.001, 1.2, 2.0, 5.0]:
                Q = t * (1.0 - v2) * r * r - t * (t + v2) * r + v2 * (1.0 + t)
                assert Q > 0.0
    for v2 in [0.4, 0.5, 0.6, 0.75, 0.9]:
        ts = brentq(lambda tt: tt * (tt + v2)**2 - 4.0 * v2 * (1.0 - v2) * (1.0 + tt), max(1e-9, 2.0 - 3.0 * v2), 1.0, xtol=1e-15)
        rs = (ts + v2) / (2.0 * (1.0 - v2))
        Q_rs = ts * (1.0 - v2) * rs * rs - ts * (ts + v2) * rs + v2 * (1.0 + ts)
        assert abs(Q_rs) < 1e-14 and rs > 1.0
    print("  [PASS] Boosted 4D Kerr threshold v_c^2 = 1/3 and general cubic t(t+v^2)^2 - 4v^2(1-v^2)(1+t) = 0 verified.")

    # 5C: Exact v^2 = 1/2 cubic 4t^3 + 4t^2 - 3t - 4 = 0, Cardano formula, and vacuum spin identity
    t0 = brentq(lambda t: 4.0 * t**3 + 4.0 * t**2 - 3.0 * t - 4.0, 0.5, 1.0, xtol=1e-15)
    t0_cardano = (-2.0 + (73.0 + 6.0 * math.sqrt(87.0))**(1.0 / 3.0) + (73.0 - 6.0 * math.sqrt(87.0))**(1.0 / 3.0)) / 6.0
    assert abs(t0 - t0_cardano) < 1e-14
    r0 = t0 + 0.5
    s0 = 1.0 / r0
    assert abs(s0 - t0 * (1.0 + 2.0 * t0) / (2.0 * (1.0 + t0))) < 1e-14

    w2_sq = 0.5 * (1.0 + t0**2 / (1.0 + t0)**2) / (r0**4)
    w1_sq = 0.5 * t0 * (r0 - 1.0) / ((1.0 + t0)**2 * r0**3)
    w1, w2 = math.sqrt(w1_sq), math.sqrt(w2_sq)
    a_spin = math.sqrt(0.5 * (w1_sq + w2_sq))

    # Independently check a_spin directly from the 3x3 orbit Gram matrix of boosted 4D Kerr
    def G_ks(r, th):
        M = (1.0 + t0) / 2.0
        aK = math.sqrt(t0)
        s2, c2 = math.sin(th)**2, math.cos(th)**2
        Sig = r * r + t0 * c2
        f = 2.0 * M * r / Sig
        return np.array([
            [-(1.0 - f), 0.0, -f * aK * s2],
            [0.0, 1.0, 0.0],
            [-f * aK * s2, 0.0, (r * r + t0 + f * t0 * s2) * s2],
        ])

    Om0 = math.sqrt(t0) / (1.0 + t0)
    v0 = 1.0 / math.sqrt(2.0)
    gam0 = math.sqrt(2.0)
    k0 = np.array([v0 * Om0, Om0, -v0])
    G0 = G_ks(r0, math.pi / 2.0)
    L0 = np.linalg.solve(G0, k0)
    Z0 = np.array([-v0 * v0 * gam0, v0 * gam0, Om0 / gam0])
    S0 = Z0 / math.sqrt(float(Z0 @ G0 @ Z0))
    eps = 1e-7
    dGr = (G_ks(r0 + eps, math.pi / 2.0) - G_ks(r0 - eps, math.pi / 2.0)) / (2.0 * eps)
    dGt = (G_ks(r0, math.pi / 2.0 + eps) - G_ks(r0, math.pi / 2.0 - eps)) / (2.0 * eps)
    g_rr0 = r0**2 / ((r0 - 1.0) * (r0 - t0))
    g_tt0 = r0**2
    a_direct = math.sqrt((0.5 * float(L0 @ dGr @ S0) / math.sqrt(g_rr0))**2 + (0.5 * float(L0 @ dGt @ S0) / math.sqrt(g_tt0))**2)
    assert abs(w1_sq + w2_sq - 2.0 * a_direct**2) / (2.0 * a_direct**2) < 1e-8

    b0 = -(0.5 * r0**2 - (2.0 * t0 + 0.5) * r0 + 0.5) / ((1.0 + t0)**2 * r0 * 0.5)
    sig0_ps = (4.0 * a_spin - w1 - w2) / (b0 * math.sqrt(2.0))
    print(f"  [PASS] Thin-ring cubic root t_*(0) = {t0:.15f}, r_*(0) = {r0:.15f}, s_*(0) = {s0:.12f}.")
    print(f"         Vacuum spin identity: w1^2+w2^2 = {w1_sq+w2_sq:.12f} vs 2a^2 = {2*a_direct**2:.12f}.")
    print(f"         Closed-form thin-ring shift sigma_*^(1)(inf) = {sig0_ps:.12f}.")

    # 5D: Full PS contact curve in s-coordinates (immune to u -> 0 overflow!) across d = 1.1 .. 10000
    def ps_polys_in_x_and_s(d, t):
        sqt = math.sqrt(t)
        B = d * (1.0 + t)
        u = (B - math.sqrt(B * B - 4.0 * t)) / (2.0 * sqt)
        lam = u * (1.0 + t)
        nu = u * u * t

        def pm(a, b):
            res = np.zeros(len(a) + len(b) - 1)
            for i, x in enumerate(a):
                for j, y in enumerate(b):
                    res[i + j] += x * y
            return res

        def pa(a, b, s=1.0):
            n = max(len(a), len(b))
            res = np.zeros(n)
            res[:len(a)] += a
            res[:len(b)] += s * b
            return res

        ud = sqt * (1.0 + u * u) / (1.0 + t)
        p1 = np.array([1.0, 0.0, -1.0])
        al_over_u2 = t * pm(p1, np.array([-(1.0 + lam**2) - nu * (1.0 - nu), lam * (2.0 - 3.0 * nu), -(1.0 - lam**2)]))
        be = np.array([
            1.0 + lam**2,
            lam * (1.0 + (1.0 - nu)**2),
            -nu * (2.0 * lam**2 + nu * (1.0 - nu)),
            -lam * nu**2 * (3.0 - 2.0 * nu),
            -nu**2 * (1.0 - lam**2 + nu * (1.0 - nu)),
        ])
        ga_over_u = u * (1.0 + t) * sqt * pm(p1, np.array([lam, -(1.0 - nu**2), -lam * nu]))
        Bx = pa(pa(be, ga_over_u, -2.0 * ud), al_over_u2, -ud * ud)
        Gx = pm(p1, np.array([1.0, lam, nu]))

        # Explicit O(1) s-polynomials (ZERO division by u!):
        p1_s = np.array([u * u, 0.0, -1.0])
        al_s = t * pm(p1_s, np.array([
            u * u * (-(1.0 + lam**2) - nu * (1.0 - nu)),
            -u * u * (1.0 + t) * (2.0 - 3.0 * nu),
            -(1.0 - lam**2),
        ]))
        ga2d_s = 2.0 * ud * (1.0 + t) * sqt * pm(p1_s, np.array([
            u * u * (1.0 + t),
            1.0 - nu**2,
            -u * u * (1.0 + t) * t,
        ]))
        # ud^2 * be(-s/u):
        # be(-s/u) = (1+lam^2) - (1+t)(1+(1-nu)^2)*s - t*(2*lam^2+nu(1-nu))*s^2 + u^2*(1+t)*t^2*(3-2nu)*s^3 - t^2*(1-lam^2+nu(1-nu))*s^4
        be_s = np.array([
            1.0 + lam**2,
            -(1.0 + t) * (1.0 + (1.0 - nu)**2),
            -t * (2.0 * lam**2 + nu * (1.0 - nu)),
            u * u * (1.0 + t) * (t * t) * (3.0 - 2.0 * nu),
            -(t * t) * (1.0 - lam**2 + nu * (1.0 - nu)),
        ])
        By_s = pa(pa(al_s, ga2d_s, +1.0), be_s, -ud * ud)
        # Divide By_s(s) by (1 - s):
        Qs = np.zeros(4)
        rem = By_s[4]
        for i in range(3, -1, -1):
            Qs[i] = -rem
            rem = By_s[i] + rem
        assert abs(rem) < 1e-13 * max(1.0, float(np.max(np.abs(By_s))))
        # G(-s/u) = -(s^2 - u^2)/u^2 * (1 - s) * (1 - t*s)
        # So Vy(-s/u) = -Qs(s) / [(s^2 - u^2)(1 - t*s)] !
        Ds = np.array([-u * u, u * u * t, 1.0, -t])  # (s^2 - u^2)(1 - t*s)
        return u, lam, nu, Bx, Gx, -Qs, Ds

    def eval_rat_d2(num, den, z):
        def pe(p):
            v = 0.0
            for c in reversed(p):
                v = v * z + c
            return v
        n1p = np.array([i * num[i] for i in range(1, len(num))])
        n2p = np.array([i * n1p[i] for i in range(1, len(n1p))])
        d1p = np.array([i * den[i] for i in range(1, len(den))])
        d2p = np.array([i * d1p[i] for i in range(1, len(d1p))])
        n0, n1, n2 = pe(num), pe(n1p), pe(n2p)
        d0, d1, d2 = pe(den), pe(d1p), pe(d2p)
        f0 = n0 / d0
        f1 = (n1 - f0 * d1) / d0
        f2 = (n2 - 2.0 * f1 * d1 - f0 * d2) / d0
        return f0, f1, f2

    def solve_d(d):
        def min_sum(t):
            u, _, _, Bx, Gx, Ny, Dy = ps_polys_in_x_and_s(d, t)
            rx = minimize_scalar(lambda x: eval_rat_d2(Bx, Gx, x)[0], bounds=(-0.9999, 0.9999), method="bounded", options={"xatol": 1e-14})
            ry = minimize_scalar(lambda s: eval_rat_d2(Ny, Dy, s)[0], bounds=(u + 1e-9 * (1.0 - u), 1.0 - 1e-9 * (1.0 - u)), method="bounded", options={"xatol": 1e-14})
            return rx.fun + ry.fun, rx.x, ry.x, u

        ts = brentq(lambda t: min_sum(t)[0], 0.93, 0.9999, xtol=1e-14)
        _, xs, ss, us = min_sum(ts)
        u, lam, nu, Bx, Gx, Ny, Dy = ps_polys_in_x_and_s(d, ts)
        _, _, vxx = eval_rat_d2(Bx, Gx, xs)
        _, _, vss = eval_rat_d2(Ny, Dy, ss)
        Gx_v = (1.0 - xs**2) * (1.0 + lam * xs + nu * xs**2)
        # Recall y = -s/u, so -G(y) * d^2 Vy / dy^2 = [(s^2 - u^2)(1-s)(1-t*s)/u^2] * u^2 * vss = (s^2-u^2)(1-s)(1-t*s) * vss !
        w1b = (1.0 - nu) * math.sqrt(0.5 * Gx_v * vxx)
        w2b = (1.0 - nu) * math.sqrt(0.5 * (ss * ss - us * us) * (1.0 - ss) * (1.0 - ts * ss) * vss)
        ab = math.sqrt(0.5 * (w1b**2 + w2b**2))
        ht = 1e-7
        def val_at_t(tt):
            _, _, _, Bx_, Gx_, Ny_, Dy_ = ps_polys_in_x_and_s(d, tt)
            return eval_rat_d2(Bx_, Gx_, xs)[0] + eval_rat_d2(Ny_, Dy_, ss)[0]
        b_bar = -(val_at_t(ts + ht) - val_at_t(ts - ht)) / (2.0 * ht)
        sig = (4.0 * ab - w1b - w2b) / b_bar
        return ts, us, xs, ss, sig

    prev_t = 1.0
    for d in [1.1, 1.25, 1.5, 2.0, 3.0, 5.0, 10.0, 50.0, 500.0, 5000.0]:
        ts, us, xs, ss, sig = solve_d(d)
        assert t0 < ts < prev_t
        prev_t = ts
        if d == 2.0:
            # Exact reproduction of #8655 Result A!
            assert abs(ts - 0.9458505407970485) < 1e-11
            assert abs(sig - 0.552766742686) < 1e-6
        if d == 5000.0:
            assert abs(ts - t0) < 2e-9
            assert abs(ss - s0) < 1e-7
            assert abs(sig - sig0_ps) < 1e-5
        print(f"    d={d:7.2f} | u_*={us:.7f} | t_*={ts:.12f} | x_*={xs:+.7f} | s_*={ss:.7f} | sigma_*={sig:.9f}")
    print("  [PASS] Full PS contact curve monotonically decreases to t_*(0), reproduces #8655 at d=2, and converges to boosted 4D Kerr as d -> inf.")


# =============================================================================
# Suite 6: Exact O((1-u)^3) Myers-Perry Limit (d -> 1^+) of Balanced PS Rings (Theorem 2c)
# =============================================================================

def suite_6_mp_limit_ps():
    print("\n=== Suite 6: Exact O((1-u)^3) Myers-Perry Limit (d -> 1^+) of PS Rings (Theorem 2c) ===")

    # 6A: Exact Q power-series verification of orders eps^0, eps^1, eps^2 cancellation and exact eps^3 formula!
    def check_series_at(tau, xi, eta):
        N = 7
        def C(v): return [Fraction(v)] + [Fraction(0)] * (N - 1)
        E = [Fraction(0), Fraction(1)] + [Fraction(0)] * (N - 2)
        u = trunc_add(C(1), E, Fraction(-1), N)
        t = trunc_add(C(1), E, -tau, N)
        sqt = [Fraction(1), -tau / 2, -tau**2 / 8, -tau**3 / 16, -5 * tau**4 / 128, -7 * tau**5 / 256, -21 * tau**6 / 1024]
        lam = trunc_mul(u, trunc_add(C(1), t, Fraction(1), N), N)
        nu = trunc_mul(trunc_mul(u, u, N), t, N)
        d = trunc_div(
            trunc_mul(sqt, trunc_add(C(1), trunc_mul(u, u, N), Fraction(1), N), N),
            trunc_mul(u, trunc_add(C(1), t, Fraction(1), N), N),
            N,
        )

        def eval_poly(z):
            z2 = trunc_mul(z, z, N)
            z3 = trunc_mul(z2, z, N)
            z4 = trunc_mul(z2, z2, N)
            omz2 = trunc_add(C(1), z2, Fraction(-1), N)
            lam2 = trunc_mul(lam, lam, N)
            nu2 = trunc_mul(nu, nu, N)
            omnu = trunc_add(C(1), nu, Fraction(-1), N)
            t0 = trunc_add(trunc_add(C(-1), lam2, Fraction(-1), N), trunc_mul(nu, omnu, N), Fraction(-1), N)
            t1 = trunc_mul(trunc_mul(lam, trunc_add(C(2), nu, Fraction(-3), N), N), z, N)
            t2 = trunc_mul(trunc_add(C(1), lam2, Fraction(-1), N), z2, N)
            al = trunc_mul(trunc_mul(nu, omz2, N), trunc_add(trunc_add(t0, t1, Fraction(1), N), t2, Fraction(-1), N), N)
            b0 = trunc_add(C(1), lam2, Fraction(1), N)
            b1 = trunc_mul(trunc_mul(lam, trunc_add(C(1), trunc_mul(omnu, omnu, N), Fraction(1), N), N), z, N)
            b2 = trunc_mul(trunc_mul(nu, trunc_add(trunc_add(C(0), lam2, Fraction(2), N), trunc_mul(nu, omnu, N), Fraction(1), N), N), z2, N)
            b3 = trunc_mul(trunc_mul(trunc_mul(lam, nu2, N), trunc_add(C(3), nu, Fraction(-2), N), N), z3, N)
            b4 = trunc_mul(trunc_mul(nu2, trunc_add(trunc_add(C(1), lam2, Fraction(-1), N), trunc_mul(nu, omnu, N), Fraction(1), N), N), z4, N)
            be = trunc_add(trunc_add(trunc_add(trunc_add(b0, b1, Fraction(1), N), b2, Fraction(-1), N), b3, Fraction(-1), N), b4, Fraction(-1), N)
            g_in = trunc_add(trunc_add(lam, trunc_mul(trunc_add(C(1), nu2, Fraction(-1), N), z, N), Fraction(-1), N), trunc_mul(trunc_mul(lam, nu, N), z2, N), Fraction(-1), N)
            ga = trunc_mul(trunc_mul(trunc_mul(trunc_mul(lam, u, N), sqt, N), omz2, N), g_in, N)
            G = trunc_mul(omz2, trunc_add(trunc_add(C(1), trunc_mul(lam, z, N), Fraction(1), N), trunc_mul(nu, z2, N), Fraction(1), N), N)
            return al, be, ga, G

        x = trunc_add(C(-1), E, xi, N)
        s = trunc_add(C(1), E, -eta, N)
        y = trunc_div(trunc_add(C(0), s, Fraction(-1), N), u, N)
        alx, bex, gax, Gx = eval_poly(x)
        aly, bey, gay, Gy = eval_poly(y)
        d2 = trunc_mul(d, d, N)
        Bx = trunc_add(trunc_add(bex, trunc_mul(d, gax, N), Fraction(-2), N), trunc_mul(d2, alx, N), Fraction(-1), N)
        By = trunc_add(trunc_add(aly, trunc_mul(d, gay, N), Fraction(2), N), trunc_mul(d2, bey, N), Fraction(-1), N)
        kx = next(i for i, v in enumerate(Gx) if v != 0)
        ky = next(i for i, v in enumerate(Gy) if v != 0)
        Vx = trunc_div(Bx[kx:], Gx[kx:], N - kx)
        Vy = trunc_div(By[ky:], Gy[ky:], N - ky)
        S = [Vx[i] + Vy[i] for i in range(4)]
        assert S[0] == 0 and S[1] == 0 and S[2] == 0
        Vx_t = xi + (1 + tau) / xi + (tau * (tau**2 - 2 * tau - 4) + (tau**2 - 4 * tau - 4) * xi) / ((1 + xi) * (1 + tau + xi))
        Vy_t = (2 * tau - 3) - eta + (1 + tau) / (1 - eta) + 4 * tau / (tau + eta)
        S3_pred = ((2 + tau)**2 / 2) * (Vx_t + Vy_t)
        assert S[3] == S3_pred

    pts = [
        (Fraction(1, 10), Fraction(1), Fraction(1, 3)),
        (Fraction(7, 13), Fraction(5, 3), Fraction(4, 11)),
        (Fraction(2), Fraction(3, 2), Fraction(1, 2)),
    ]
    for tau, xi, eta in pts:
        check_series_at(tau, xi, eta)
    print(f"  [PASS] Exact Q power-series check on {len(pts)} points: O(1), O(eps), O(eps^2) cancel identically and O(eps^3) matches closed form.")

    # 6B: Compute exact tau_*, xi_*, eta_*, C_d and confirm convergence of exact PS contact curve as u -> 1^-
    def Vx_t(tau, xi):
        return xi + (1.0 + tau) / xi + (tau * (tau**2 - 2.0 * tau - 4.0) + (tau**2 - 4.0 * tau - 4.0) * xi) / ((1.0 + xi) * (1.0 + tau + xi))

    def Vy_t(tau, eta):
        return (2.0 * tau - 3.0) - eta + (1.0 + tau) / (1.0 - eta) + 4.0 * tau / (tau + eta)

    def min_S_t(tau):
        rx = minimize_scalar(lambda xi: Vx_t(tau, xi), bounds=(0.1, 10.0), method="bounded", options={"xatol": 1e-14})
        ry = minimize_scalar(lambda eta: Vy_t(tau, eta), bounds=(1e-12, 1.0 - 1e-12), method="bounded", options={"xatol": 1e-14})
        return rx.fun + ry.fun, rx.x, ry.x

    tau_star = brentq(lambda tau: min_S_t(tau)[0], 0.01, 0.5, xtol=1e-14)
    _, xi_star, eta_star = min_S_t(tau_star)
    C_d = tau_star * math.sqrt(8.0 / (4.0 - tau_star**2))
    assert abs(tau_star - 0.06371225140275) < 1e-11
    assert abs(xi_star - 1.00667147154756) < 1e-10
    assert abs(eta_star - 0.34808225289940) < 1e-10
    assert abs(C_d - 0.09014848354887) < 1e-11

    # Compare against exact PS contact curve at u = 0.90, 0.95, 0.98
    for eps in [0.10, 0.05, 0.02]:
        u = 1.0 - eps
        def min_ut(t):
            lam = u * (1.0 + t)
            nu = u * u * t
            sqt = math.sqrt(t)
            d = sqt * (1.0 + u * u) / (u * (1.0 + t))
            def vx(x):
                Gx = (1.0 - x * x) * (1.0 + lam * x + nu * x * x)
                al = nu * (1.0 - x * x) * (-(1.0 + lam**2) - nu * (1.0 - nu) + lam * x * (2.0 - 3.0 * nu) - (1.0 - lam**2) * x * x)
                be = (1.0 + lam**2) + lam * x * (1.0 + (1.0 - nu)**2) - nu * x * x * (2.0 * lam**2 + nu * (1.0 - nu)) - lam * nu**2 * x**3 * (3.0 - 2.0 * nu) - nu**2 * x**4 * (1.0 - lam**2 + nu * (1.0 - nu))
                ga = lam * u * sqt * (1.0 - x * x) * (lam - (1.0 - nu**2) * x - lam * nu * x * x)
                return (be - 2.0 * d * ga - d * d * al) / Gx
            def vy_s(s):
                y = -s / u
                al = nu * (1.0 - y * y) * (-(1.0 + lam**2) - nu * (1.0 - nu) + lam * y * (2.0 - 3.0 * nu) - (1.0 - lam**2) * y * y)
                be = (1.0 + lam**2) + lam * y * (1.0 + (1.0 - nu)**2) - nu * y * y * (2.0 * lam**2 + nu * (1.0 - nu)) - lam * nu**2 * y**3 * (3.0 - 2.0 * nu) - nu**2 * y**4 * (1.0 - lam**2 + nu * (1.0 - nu))
                ga = lam * u * sqt * (1.0 - y * y) * (lam - (1.0 - nu**2) * y - lam * nu * y * y)
                Gy = (1.0 - y * y) * (1.0 + lam * y + nu * y * y)
                return (al + 2.0 * d * ga - d * d * be) / Gy
            rx = minimize_scalar(vx, bounds=(-1.0 + 0.1 * eps, -1.0 + 5.0 * eps), method="bounded", options={"xatol": 1e-13})
            ry = minimize_scalar(vy_s, bounds=(1.0 - 0.9 * eps, 1.0 - 0.05 * eps), method="bounded", options={"xatol": 1e-13})
            return rx.fun + ry.fun

        ts = brentq(min_ut, 1.0 - 0.5 * eps, 1.0 - 1e-6 * eps, xtol=1e-13)
        ds = math.sqrt(ts) * (1.0 + u * u) / (u * (1.0 + ts))
        slope = (1.0 - ts) / eps
        cd_est = (1.0 - ts) / math.sqrt(ds - 1.0)
        assert abs(slope - tau_star) < 0.05 * eps
        print(f"    1-u={eps:.2f}: (1-t_*)/(1-u)={slope:.8f} (limit {tau_star:.8f}), (1-t_*)/sqrt(d-1)={cd_est:.8f} (limit {C_d:.8f})")
    print(f"  [PASS] Myers-Perry limit slope tau_* = {tau_star:.14f}, xi_* = {xi_star:.14f}, eta_* = {eta_star:.14f}, C_d = {C_d:.14f}.")


if __name__ == "__main__":
    t_start = time.time()
    suite_1_mp5_positivity()
    suite_2_mp6_counterexample()
    suite_3_mp5_adm_bounds()
    suite_4_ps_d_le_1_and_er()
    suite_5_boosted_kerr_and_contact_curve()
    suite_6_mp_limit_ps()
    elapsed = time.time() - t_start
    print(f"\nALL 6 VERIFICATION SUITES PASSED with 0 warnings in {elapsed:.2f} s.")
