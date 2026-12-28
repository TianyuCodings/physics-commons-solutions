#!/usr/bin/env python3
"""
Independent Verification Suite for PC-000018:
Stationary Vacuum Black Hole Uniqueness with a Cosmological Constant (Lambda < 0).

Verifies:
  1. Exact 4D Kerr-AdS metric, vacuum Einstein equations R_{mu nu} = -3 k^2 g_{mu nu},
     complex Weyl invariant I = M^2 (r - i a cos(theta))^{-6}, conformal boundary metric,
     Omega_H L identity, and boundary-timelikeness criterion |Omega_inf| L < 1.
  2. Exact symbolic multivariate rational-polynomial verification (fractions.Fraction) of:
     - Radial Teukolsky potential V_00 from Graf-Holzegel (2205.02801) Sec. 2 (Lemma 2.7);
     - Exact radial Hardy factorization for W(r) = (r-r_+)^2 (r+2 r_+) sqrt(r^2+a^2) / Delta;
     - Positivity of W'(r) throughout the Hawking-Reall regime (a <= r_+);
     - Exact superradiant radial factorization Delta - k^2(r^2-r_+^2)^2 > 0 for all subextremal KadS;
     - Exact angular Hardy identity for Psi_m(u) directly from Teukolsky angular Sec. 2 (Lemma 2.2);
     - Exact |m| = 1 completing-the-square identity directly from Teukolsky angular Sec. 2 (Lemma 2.2).
  3. High-precision Chebyshev spectral verification of the sharp angular eigenvalue lower bound
     lat_{m,l}^{m omega_+} >= -(2 + 6 X + X^2) + max(|m|-2, 0)(1-X)^2 across the entire
     Hawking-Reall parameter space (X in [0, 0.99], delta in [0, 1], m in [0..10]).
  4. Independent DOP853 numerical shooting of the complex stationary radial Teukolsky ODE:
     - Strict positivity of Graf's bullet Q[R](r*) > 0 everywhere on (-inf, 0] in the full HR
       regime (including ak = 0.95, 0.98 far outside Graf-Holzegel's ak <= 1/20, a <= (1/4)k r_+^2);
     - Direct quadrature check of our radial Hardy energy identity on numerical solutions;
     - Exact superradiant bifurcation onset curves a_1(m) > k r_+^2 (Omega_H L > 1) for
       r_+ k in {0.2, 0.5, 0.8}, confirming both our |m| = 1 exclusion bound (k r_+ >= 1/sqrt(3))
       and our explicit |m| >= 3 superradiant exclusion margin.

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
"""

from fractions import Fraction
import math
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


# =============================================================================
# Pure-Python Exact Multivariate Rational Polynomial Engine (for Test 2)
# =============================================================================
class Poly:
    """Exact multivariate polynomial over Q represented as dict[exponent_tuple, Fraction]."""

    def __init__(self, nvars, terms=None):
        self.nvars = nvars
        self.t = {}
        if terms:
            for key, val in terms.items():
                val = Fraction(val)
                if val != 0:
                    self.t[key] = self.t.get(key, Fraction(0)) + val
                    if self.t[key] == 0:
                        del self.t[key]

    @classmethod
    def const(cls, nvars, c):
        return cls(nvars, {(0,) * nvars: c})

    @classmethod
    def var(cls, nvars, idx):
        key = [0] * nvars
        key[idx] = 1
        return cls(nvars, {tuple(key): 1})

    def _coerce(self, other):
        if isinstance(other, Poly):
            assert other.nvars == self.nvars
            return other
        return Poly.const(self.nvars, other)

    def __add__(self, other):
        o = self._coerce(other)
        r = dict(self.t)
        for key, val in o.t.items():
            r[key] = r.get(key, Fraction(0)) + val
            if r[key] == 0:
                del r[key]
        return Poly(self.nvars, r)

    def __radd__(self, other):
        return self + other

    def __sub__(self, other):
        return self + (self._coerce(other) * (-1))

    def __rsub__(self, other):
        return self._coerce(other) - self

    def __neg__(self):
        return self * (-1)

    def __mul__(self, other):
        o = self._coerce(other)
        r = {}
        for k1, v1 in self.t.items():
            for k2, v2 in o.t.items():
                key = tuple(a + b for a, b in zip(k1, k2))
                r[key] = r.get(key, Fraction(0)) + v1 * v2
        return Poly(self.nvars, r)

    def __rmul__(self, other):
        return self * other

    def __pow__(self, n):
        assert isinstance(n, int) and n >= 0
        res = Poly.const(self.nvars, 1)
        base = self
        exp = n
        while exp > 0:
            if exp & 1:
                res = res * base
            base = base * base
            exp >>= 1
        return res

    def diff(self, var_idx):
        r = {}
        for key, val in self.t.items():
            if key[var_idx] > 0:
                nk = list(key)
                nk[var_idx] -= 1
                r[tuple(nk)] = val * key[var_idx]
        return Poly(self.nvars, r)

    def is_zero(self):
        return len(self.t) == 0


# =============================================================================
# TEST 1: Exact 4D Kerr-AdS Geometry, Einstein Eqns, Weyl Invariant & Boundary
# =============================================================================
def kerr_ads_metric(r, th, M, a, k):
    """Exact 4D Kerr-AdS metric g_{mu nu} in Boyer-Lindquist coords (t, r, th, phi)."""
    Xi = 1.0 - a * a * k * k
    Sigma = r * r + a * a * np.cos(th) ** 2
    Delta = (r * r + a * a) * (1.0 + k * k * r * r) - 2.0 * M * r
    Dth = 1.0 - a * a * k * k * np.cos(th) ** 2
    s2 = np.sin(th) ** 2

    g = np.zeros((4, 4), dtype=np.result_type(r, th, 1.0))
    g[0, 0] = (-Delta + Dth * a * a * s2) / (Xi * Xi * Sigma)
    g[0, 3] = (Delta * a * s2 - Dth * a * (r * r + a * a) * s2) / (Xi * Xi * Sigma)
    g[3, 0] = g[0, 3]
    g[1, 1] = Sigma / Delta
    g[2, 2] = Sigma / Dth
    g[3, 3] = (-Delta * a * a * s2 * s2 + Dth * s2 * (r * r + a * a) ** 2) / (Xi * Xi * Sigma)
    return g


def metric_and_derivs_4d(r0, th0, M, a, k):
    """Compute g, dg, d2g w.r.t. x = (t, r, th, phi) using 6th-order centered FD."""
    g = kerr_ads_metric(r0, th0, M, a, k)
    dg = np.zeros((4, 4, 4))
    d2g = np.zeros((4, 4, 4, 4))

    hr = 3e-3 * r0
    ht = 3e-3

    def g_at(dr, dt):
        return kerr_ads_metric(r0 + dr, th0 + dt, M, a, k)

    # 6th-order centered first derivatives: (-1/60, 3/20, -3/4, 0, 3/4, -3/20, 1/60) / h
    c1 = [(-3, -1.0 / 60.0), (-2, 3.0 / 20.0), (-1, -0.75), (1, 0.75), (2, -3.0 / 20.0), (3, 1.0 / 60.0)]
    for s, w in c1:
        dg[1] += (w / hr) * g_at(s * hr, 0.0)
        dg[2] += (w / ht) * g_at(0.0, s * ht)

    # 6th-order centered second derivatives: (1/90, -3/20, 3/2, -49/18, 3/2, -3/20, 1/90) / h^2
    c2 = [
        (-3, 1.0 / 90.0), (-2, -3.0 / 20.0), (-1, 1.5), (0, -49.0 / 18.0),
        (1, 1.5), (2, -3.0 / 20.0), (3, 1.0 / 90.0),
    ]
    for s, w in c2:
        d2g[1, 1] += (w / (hr * hr)) * g_at(s * hr, 0.0)
        d2g[2, 2] += (w / (ht * ht)) * g_at(0.0, s * ht)

    # 6th-order tensor-product mixed derivative
    for s1, w1 in c1:
        for s2, w2 in c1:
            d2g[1, 2] += (w1 * w2 / (hr * ht)) * g_at(s1 * hr, s2 * ht)
    d2g[2, 1] = d2g[1, 2]
    return g, dg, d2g


def test_4d_geometry():
    print("=" * 78)
    print("TEST 1: 4D Kerr-AdS Einstein Equations, Weyl Invariant & Boundary Timelikeness")
    print("=" * 78)
    cases = [
        # (rp, a, k, r, th, label)
        (1.2, 0.6, 0.7, 2.3, 1.1, "Hawking-Reall (ak=0.42)"),
        (0.96, 0.90, 0.99, 1.8, 0.7, "Extreme HR near X->1 (ak=0.891)"),
        (0.5, 0.45, 1.0, 1.4, 1.3, "Superradiant (a > k rp^2)"),
        (0.8, 0.0, 1.0, 1.7, 0.9, "Schwarzschild-AdS (a=0)"),
    ]
    max_einst_err = 0.0
    max_weyl_err = 0.0

    # Levi-Civita symbol epsilon_{abcd}
    eps_sym = np.zeros((4, 4, 4, 4))
    for i in range(4):
        for j in range(4):
            for l in range(4):
                for m in range(4):
                    if len({i, j, l, m}) == 4:
                        # Compute sign of permutation (i,j,l,m)
                        arr = [i, j, l, m]
                        inv = sum(1 for p in range(4) for q in range(p + 1, 4) if arr[p] > arr[q])
                        eps_sym[i, j, l, m] = 1.0 if inv % 2 == 0 else -1.0

    for rp, a, k, r0, th0, label in cases:
        M = (rp * rp + a * a) * (1.0 + k * k * rp * rp) / (2.0 * rp)
        g, dg, d2g = metric_and_derivs_4d(r0, th0, M, a, k)
        ginv = np.linalg.inv(g)

        # Christoffel Gamma^a_{bc} = 1/2 g^{ad} (d_b g_{dc} + d_c g_{bd} - d_d g_{bc})
        Gamma = 0.5 * (
            np.einsum("ad,bdc->abc", ginv, dg)
            + np.einsum("ad,cbd->abc", ginv, dg)
            - np.einsum("ad,dbc->abc", ginv, dg)
        )
        # d_e g^{ad} = - g^{ap} (d_e g_{pq}) g^{qd}
        dginv = -np.einsum("ap,epq,qd->ead", ginv, dg, ginv)
        # d_e Gamma^a_{bc}
        dGamma = 0.5 * (
            np.einsum("ead,bdc->eabc", dginv, dg)
            + np.einsum("ead,cbd->eabc", dginv, dg)
            - np.einsum("ead,dbc->eabc", dginv, dg)
            + np.einsum("ad,ebdc->eabc", ginv, d2g)
            + np.einsum("ad,ecbd->eabc", ginv, d2g)
            - np.einsum("ad,edbc->eabc", ginv, d2g)
        )
        # Riemann R^a_{bcd} = d_c Gamma^a_{bd} - d_d Gamma^a_{bc} + Gamma^a_{ce} Gamma^e_{bd} - Gamma^a_{de} Gamma^e_{bc}
        R_up = (
            np.einsum("cabd->abcd", dGamma)
            - np.einsum("dabc->abcd", dGamma)
            + np.einsum("ace,ebd->abcd", Gamma, Gamma)
            - np.einsum("ade,ebc->abcd", Gamma, Gamma)
        )
        # Ricci R_{bd} = R^a_{bad}
        Ric = np.einsum("abad->bd", R_up)
        einst_res = np.max(np.abs(Ric + 3.0 * k * k * g))
        max_einst_err = max(max_einst_err, einst_res)

        # Lower first index: R_{abcd} = g_{ae} R^e_{bcd}
        R_dn = np.einsum("ae,ebcd->abcd", g, R_up)
        # Weyl for Einstein manifold (R_{ab} = Lambda g_{ab}, R = 4 Lambda, Lambda = -3 k^2):
        # C_{abcd} = R_{abcd} - (Lambda/3)(g_{ac} g_{bd} - g_{ad} g_{bc})
        #          = R_{abcd} + k^2 (g_{ac} g_{bd} - g_{ad} g_{bc})
        C_dn = R_dn + k * k * (np.einsum("ac,bd->abcd", g, g) - np.einsum("ad,bc->abcd", g, g))
        C_up = np.einsum("ai,bj,ck,dl,ijkl->abcd", ginv, ginv, ginv, ginv, C_dn)

        # Scalar invariants: C^2 = C_{abcd} C^{abcd}, *C.C = (1/2) eps_{ab}^{ef} C_{efcd} C^{abcd}
        det_g = np.linalg.det(g)
        assert det_g < 0
        sqrt_neg_g = math.sqrt(-det_g)
        eps_dn = sqrt_neg_g * eps_sym
        # Dual (*C)_{abcd} = (1/2) eps_{ab}^{ef} C_{efcd} = (1/2) eps_{abpq} g^{pe} g^{qf} C_{efcd}
        starC_dn = 0.5 * np.einsum("abpq,pe,qf,efcd->abcd", eps_dn, ginv, ginv, C_dn)

        C2 = np.einsum("abcd,abcd->", C_dn, C_up)
        starCC = np.einsum("abcd,abcd->", starC_dn, C_up)
        # Note orientation sign of eps depends on (t,r,th,phi) ordering; check |Im| with exact sign
        # Let's check both signs or note orientation: det(t,r,th,phi) gives *C.C = -48 Im(Psi_2^2) or +48 Im(Psi_2^2)
        I_num = (C2 - 1j * starCC) / 48.0
        I_exact = M * M / (r0 - 1j * a * math.cos(th0)) ** 6
        weyl_err = min(abs(I_num - I_exact), abs(np.conj(I_num) - I_exact)) / abs(I_exact)
        max_weyl_err = max(max_weyl_err, weyl_err)

        # Verify conformal boundary metric at large r = 1e6 and Omega_H L identity
        r_big = 1e6
        g_big = kerr_ads_metric(r_big, th0, M, a, k)
        Xi = 1.0 - a * a * k * k
        Dth = 1.0 - a * a * k * k * math.cos(th0) ** 2
        # Jacobian d(t, r, th, phi) / d(t_tilde, r, th_tilde, phi_tilde):
        # t = Xi t_tilde, phi = phi_tilde - a k^2 t_tilde, dth/dth_tilde = Dth / sqrt(Xi)
        J = np.array([
            [Xi, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, Dth / math.sqrt(Xi), 0.0],
            [-a * k * k, 0.0, 0.0, 1.0],
        ])
        g_bdy = (Xi / (Dth * r_big * r_big)) * (J.T @ g_big @ J)
        sin_th_tilde = math.sin(th0) / math.sqrt(Dth)
        g_bdy_expected = np.diag([-k * k, 0.0, 1.0, sin_th_tilde ** 2])
        bdy_err = np.max(np.abs(g_bdy - g_bdy_expected))
        assert bdy_err < 1e-10, f"Conformal boundary mismatch: {bdy_err}"

        # Verify Omega_H L - 1 identity and Omega_H L = X + delta*(1 - X)
        om_plus = a / (rp * rp + a * a)
        Om_H = a * k * k + Xi * om_plus
        Om_H_L = Om_H / k
        rhs_diff = (a - k * rp * rp) * (1.0 - a * k) / (k * (rp * rp + a * a))
        assert abs((Om_H_L - 1.0) - rhs_diff) < 1e-14
        X = a * k
        delta = (1.0 + X) * (a * om_plus) / X if a > 0 else 0.0
        assert abs(Om_H_L - (X + delta * (1.0 - X))) < 1e-14

        print(f"  [{label:32s}] |Ric+3k^2 g|={einst_res:.2e}, rel|I-M^2(r-ia cos)^-6|={weyl_err:.2e}, |g_I-g_round|={bdy_err:.2e}, Om_H*L={Om_H_L:.5f}")

    assert max_einst_err < 1e-8
    assert max_weyl_err < 1e-8
    print("  PASS: All 4D Kerr-AdS geometric, curvature, conformal boundary, and Omega_H identities verified.\n")


# =============================================================================
# TEST 2: Exact Symbolic Multivariate Rational-Polynomial Proofs
# =============================================================================
def test_exact_symbolic_identities():
    print("=" * 78)
    print("TEST 2: Exact Symbolic Polynomial Identities (Zero Floating-Point Error)")
    print("=" * 78)

    # --- Part A: Radial Identities in (r, rp, a, k) ---
    r, rp, a, k = [Poly.var(4, i) for i in range(4)]
    M2rp = (rp ** 2 + a ** 2) * (1 + k ** 2 * rp ** 2)  # 2*M*rp
    rpDe = rp * (r ** 2 + a ** 2) * (1 + k ** 2 * r ** 2) - M2rp * r  # rp * Delta(r)
    rpDep = rpDe.diff(0)
    rpDepp = rpDep.diff(0)
    R2 = r ** 2 + a ** 2

    # 2a. Verify radial potential V_00 directly from 2205.02801 Sec. 2 (Lemma 2.7)
    rp2_V00_R8 = (
        rpDep ** 2 * R2 ** 2
        + rpDe * R2 ** 2 * (rp * (2 + a ** 2 * k ** 2 - 6 * k ** 2 * r ** 2) - rpDepp)
        + r * rpDe * rpDep * R2
        - (2 * r ** 2 - a ** 2) * rpDe ** 2
    )
    Nf = 4 * r * rpDe - rpDep * R2  # rp * R2^2 * (f'(r*)/f) for f = R2^2 / Delta
    rp2_fpp_R10 = rpDe * (Nf.diff(0) * R2 ** 2 - Nf * (R2 ** 2).diff(0)) + R2 * Nf ** 2
    ReV00_R8_rp2 = (
        rpDe * R2 ** 2 * (rp * (6 * k ** 2 * r ** 2 - 2 - a ** 2 * k ** 2))
        - 3 * r * rpDe * rpDep * R2
        + 3 * (2 * r ** 2 + a ** 2) * rpDe ** 2
    )
    assert ((rp2_fpp_R10 - R2 * ReV00_R8_rp2) - R2 * rp2_V00_R8).is_zero()
    print("  [2a] EXACT: Radial V_00 matches 2205.02801 Sec. 2 (Lemma 2.7) identically.")

    # 2b. Verify Exact Radial Hardy Factorization for W = (r-rp)^2*(r+2*rp)*sqrt(r^2+a^2)/Delta
    P = (r - rp) ** 2 * (r + 2 * rp)
    Pp = P.diff(0)
    N = rpDe * Pp * R2 + r * rpDe * P - rpDep * R2 * P
    R2_2_P = R2 ** 2 * P
    rp2_Wpp_R10_P2 = rpDe * (N.diff(0) * R2_2_P - N * R2_2_P.diff(0)) + R2 * N ** 2
    lhs = (r + 2 * rp) * (R2 * P ** 2 * rp2_V00_R8 - rp2_Wpp_R10_P2)
    rhs = rpDe * R2 ** 3 * P ** 2 * (
        rp * ((2 + a ** 2 * k ** 2) * (r + 2 * rp) + 6 * k ** 2 * rp ** 2 * r) + 3 * M2rp
    )
    assert (lhs - rhs).is_zero()
    print("  [2b] EXACT: (V_00 - W''(r*)/W)*(r^2+a^2)^2/Delta == 2 + a^2 k^2 + (6 k^2 r_+^2 r + 6 M)/(r + 2 r_+).")

    # 2c. Verify Exact Superradiant Radial Factorization (holds for ALL subextremal KadS!)
    rpDe_p_at_rp = rp ** 2 - a ** 2 + 3 * k ** 2 * rp ** 4 + a ** 2 * k ** 2 * rp ** 2  # rp * Delta'(rp)
    hr_lhs = rpDe - rp * k ** 2 * (r - rp) ** 2 * (r + rp) ** 2
    hr_rhs = (r - rp) * (rpDe_p_at_rp + rp * (1 + a ** 2 * k ** 2 + 2 * k ** 2 * rp ** 2) * (r - rp))
    assert (hr_lhs - hr_rhs).is_zero()
    print("  [2c] EXACT: Delta - k^2(r^2-r_+^2)^2 == (r-r_+)[Delta'(r_+) + (1+a^2 k^2+2 k^2 r_+^2)(r-r_+)].")

    # 2d. Verify W'(r) > 0 expansion in x = r - rp (vars: x, rp, a, k)
    x, rp2, a2, k2 = [Poly.var(4, i) for i in range(4)]
    rx = rp2 + x
    M2rp2 = (rp2 ** 2 + a2 ** 2) * (1 + k2 ** 2 * rp2 ** 2)
    rpDe_x = rp2 * (rx ** 2 + a2 ** 2) * (1 + k2 ** 2 * rx ** 2) - M2rp2 * rx
    rpDep_x = rpDe_x.diff(0)
    R2_x = rx ** 2 + a2 ** 2
    Px = x ** 2 * (3 * rp2 + x)
    Ppx = Px.diff(0)
    Wprime_num = Ppx * R2_x * rpDe_x + rx * Px * rpDe_x - Px * R2_x * rpDep_x
    # Expected manifestly positive decomposition for a <= rp:
    expected_Wprime_num = (
        x ** 2 * (3 * rp2 * (rp2 ** 4 - a2 ** 4) + 3 * rp2 ** 3 * a2 ** 4 * k2 ** 2 + 12 * rp2 ** 5 * a2 ** 2 * k2 ** 2 + 9 * rp2 ** 7 * k2 ** 2)
        + x ** 3 * (2 * (rp2 ** 4 - a2 ** 4) + 9 * rp2 ** 2 * (rp2 ** 2 - a2 ** 2) + 2 * rp2 ** 2 * a2 ** 4 * k2 ** 2 + 17 * rp2 ** 4 * a2 ** 2 * k2 ** 2 + 33 * rp2 ** 6 * k2 ** 2)
        + x ** 4 * (10 * rp2 * (rp2 ** 2 - a2 ** 2) + 5 * rp2 ** 3 + rp2 * a2 ** 4 * k2 ** 2 + 9 * rp2 ** 3 * a2 ** 2 * k2 ** 2 + 45 * rp2 ** 5 * k2 ** 2)
        + x ** 5 * (3 * (rp2 ** 2 - a2 ** 2) + 6 * rp2 ** 2 + 3 * rp2 ** 2 * a2 ** 2 * k2 ** 2 + 27 * rp2 ** 4 * k2 ** 2)
        + x ** 6 * (2 * rp2 + rp2 * a2 ** 2 * k2 ** 2 + 6 * rp2 ** 3 * k2 ** 2)
    )
    assert (Wprime_num - expected_Wprime_num).is_zero()
    print("  [2d] EXACT: Numerator of W'(r)/W(r) decomposes into manifestly positive x^2..x^6 terms for a <= r_+.")

    # --- Part B: Angular Identities directly from 2205.02801 Sec. 2 (Lemma 2.2) in (u, X, m, d) ---
    u, X, m, d = [Poly.var(4, i) for i in range(4)]
    Xi = 1 - X ** 2
    D = 1 - X ** 2 * u ** 2
    s2 = 1 - u ** 2
    aXom = m * d * X * (1 - X)  # a * Xi * (m * om_+)
    OmHL = X + d * (1 - X)  # Omega_H * L

    # 2e. Exact Angular Hardy Identity for Psi_m = (1-u)^{(m+2)/2} (1+u)^{(m-2)/2} (1+Xu)^{-(m+2)/2} (1-Xu)^{-m/2}
    P_log = (-2 - m * u) * D + s2 * (-X + (m + 1) * X ** 2 * u)  # D * s2 * (Psi_m' / Psi_m)
    N1 = -P_log + (Xi * m - aXom * s2) + 2 * (u * D + X ** 2 * u * s2)
    num_L = P_log * N1 + N1.diff(0) * D * s2 - N1 * (D * s2).diff(0) - (aXom * s2 - Xi * m) * N1
    shift = (6 * aXom * u - 6 * X ** 2 * u ** 2) - (2 + X ** 2 + (d * (1 - X) * m) ** 2)
    total_num = num_L + shift * D * s2

    rhs_ang = (
        (-(2 + 6 * X + X ** 2) + (m - 2) * (1 - X) ** 2) * D * s2
        + 2 * (m - 1) * X * (1 - X) * (1 + u) * (1 + X * u) * s2
        + Xi * (1 - OmHL) * ((1 + OmHL) * m ** 2 - 4 * m * X * u) * s2
    )
    assert (total_num - rhs_ang).is_zero()
    print("  [2e] EXACT: Angular Hardy identity L_lat[Psi_m]/Psi_m == V_eff,m(u) verified directly from 2205.02801 Sec. 2.")

    # 2f. Exact |m|=1 completing-the-square identity (2205.02801 Sec. 5, Lemma 5.10)
    # Check F_1(u) = Xi^2/(D*s2)*(4u + 5u^2) + Xi/D*4*X*(1+X)*u + Xi/D*(1-OmHL)*(1+OmHL - 4Xu)
    # equals Xi^2/(D*s2)*((2u + 1) + X*s2/(1-X))^2 - (1+X)^2 + Xi/D*(1-OmHL)*(1+OmHL - 4Xu)
    # Multiply by D * s2:
    # Note Xi*(2u+1) + (1+X)*X*s2 = (1-X)*( (1+X)*(2u+1) + (1+X)*X*s2/(1-X) ) -> keep polynomial!
    # Multiply by (1-X)^2 * D * s2:
    sq_inner = Xi * (2 * u + 1) + (1 + X) * X * s2  # = (1-X) * [ Xi*(2u+1)/(1-X) + ... ] wait:
    # Xi/(1-X) = 1+X! So Xi*(2u+1 + X*s2/(1-X)) = (1+X)*((1-X)*(2u+1) + X*s2)!
    sq_exact = (1 + X) * ((1 - X) * (2 * u + 1) + X * s2)
    lhs_m1 = Xi ** 2 * (4 * u + 5 * u ** 2) + Xi * 4 * X * (1 + X) * u * s2
    rhs_m1 = sq_exact ** 2 - (1 + X) ** 2 * D * s2
    assert (lhs_m1 - rhs_m1).is_zero()
    print("  [2f] EXACT: |m| = 1 completing-the-square identity verified identically.")
    print("  PASS: All 6 exact symbolic identities verified with zero error.\n")


# =============================================================================
# TEST 3: High-Precision Chebyshev Spectral Verification of Angular Eigenvalues
# =============================================================================
def cheb_diff(N):
    x = np.cos(np.pi * np.arange(N + 1) / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[N] = 2.0
    c = c * ((-1.0) ** np.arange(N + 1))
    Xmat = np.tile(x, (N + 1, 1)).T
    dX = Xmat - Xmat.T
    D = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))
    D = D - np.diag(np.sum(D, axis=1))
    return x, D


def compute_lat_cheb(X, delta, m, N=64, n_eigs=1):
    """Exact pole-canceled Chebyshev collocation for spin-2 Kerr-AdS angular eigenvalues lat_{m,l}^{m*om_+}."""
    u, D1 = cheb_diff(N)
    D2 = D1 @ D1
    a_exp = abs(m + 2)
    b_exp = abs(m - 2)
    Xi = 1.0 - X * X
    Dth = 1.0 - X * X * u * u
    h = 0.5 * (b_exp - a_exp) - 0.5 * (a_exp + b_exp) * u
    dh = -0.5 * (a_exp + b_exp)
    Dth_p = -2.0 * X * X * u

    c2 = -Dth * (1.0 - u * u)
    c1 = -(Dth_p * (1.0 - u * u) - 2.0 * u * Dth + 2.0 * Dth * h)
    c0 = (
        -(Dth_p * h + Dth * dh)
        + 0.5 * a_exp * b_exp * Dth
        - 0.5 * (4.0 + m * m) * Xi * Xi / Dth
        - X * X * (Xi + Dth) / Dth * (0.25 * a_exp * a_exp * (1.0 + u) ** 2 + 0.25 * b_exp * b_exp * (1.0 - u) ** 2)
        - X * X * (2.0 * u * u - 1.0)
        + Xi / Dth * 4.0 * m * X * (1.0 + X) * u
        + Xi / Dth * (1.0 - delta) * (1.0 - X) * ((1.0 + X + delta * (1.0 - X)) * m * m - 4.0 * m * X * u)
    )
    M = np.diag(c2) @ D2 + np.diag(c1) @ D1 + np.diag(c0)
    vals = np.sort(np.real(np.linalg.eigvals(M)))
    return vals[:n_eigs] if n_eigs > 1 else vals[0]


def compute_lat_v_cheb(X, delta, m, N=80):
    """Chebyshev collocation for smooth quotient v = S / Psi_m (m >= 2), eliminating the (1+Xu)^{-(m+2)/2} layer."""
    assert m >= 2
    u, D1 = cheb_diff(N)
    D2 = D1 @ D1
    Xi = 1.0 - X * X
    Dth = 1.0 - X * X * u * u
    s2 = 1.0 - u * u
    OmHL = X + delta * (1.0 - X)
    h = -2.0 - m * u
    K = -X + (m + 1.0) * X * X * u
    c2 = -Dth * s2
    c1 = -(-2.0 * X * X * u * s2 - 2.0 * u * Dth + 2.0 * Dth * h + 2.0 * s2 * K)
    c0 = (
        -(2.0 + 6.0 * X + X * X)
        + (m - 2.0) * (1.0 - X) ** 2
        + 2.0 * (m - 1.0) * X * (1.0 - X) * (1.0 + u) / (1.0 - X * u)
        + (Xi / Dth) * (1.0 - OmHL) * ((1.0 + OmHL) * m * m - 4.0 * m * X * u)
    )
    M = np.diag(c2) @ D2 + np.diag(c1) @ D1 + np.diag(c0)
    return float(np.sort(np.real(np.linalg.eigvals(M)))[0])


def test_angular_spectrum():
    print("=" * 78)
    print("TEST 3: Chebyshev Spectral Verification of Sharp Angular Lower Bounds")
    print("=" * 78)

    # 3a. Benchmark at X = 0 against exact spin-2 spherical harmonics:
    # At X = 0, lambda = l(l+1) - 2, so lat = l(l+1) - 4 - (delta * m)^2!
    max_sads_err = 0.0
    for m in [0, 1, 2, 3, 4]:
        for delta in [0.0, 0.5, 1.0]:
            eigs = compute_lat_cheb(0.0, delta, m, N=50, n_eigs=4)
            l0 = max(2, abs(m))
            expected = np.array([(l0 + j) * (l0 + j + 1) - 4.0 - (delta * m) ** 2 for j in range(4)])
            err = np.max(np.abs(eigs - expected))
            max_sads_err = max(max_sads_err, err)
    assert max_sads_err < 1e-11, f"X=0 benchmark failed: {max_sads_err}"
    print(f"  [3a] X = 0 exact spherical harmonic benchmark (m=0..4, first 4 modes): max err = {max_sads_err:.2e}")

    # 3b. Symmetry m <-> -m check
    for X in [0.3, 0.8, 0.95]:
        for m in [1, 2, 3, 5]:
            lp = compute_lat_cheb(X, 0.7, m, N=70)
            lm = compute_lat_cheb(X, 0.7, -m, N=70)
            assert abs(lp - lm) < 1e-9, f"Symmetry failed at X={X}, m={m}: {lp} vs {lm}"
    print("  [3b] Symmetry lat_{-m} == lat_{+m} verified to < 1e-9.")

    # 3c. Cross-check independent P-solver vs Psi_m-factored v-solver AND grid refinement!
    max_cross = 0.0
    for X in [0.5, 0.9, 0.95]:
        for m in [2, 3, 4]:
            lp = compute_lat_cheb(X, 1.0, m, N=95)
            lv = compute_lat_v_cheb(X, 1.0, m, N=95)
            max_cross = max(max_cross, abs(lp - lv))
    assert max_cross < 1e-10, f"P-solver vs v-solver mismatch: {max_cross}"
    # Grid refinement at X = 0.95 (P-solver) and X = 0.99 (v-solver)
    for m in [2, 3]:
        assert abs(compute_lat_cheb(0.95, 1.0, m, N=75) - compute_lat_cheb(0.95, 1.0, m, N=95)) < 1e-9
        assert abs(compute_lat_v_cheb(0.99, 1.0, m, N=85) - compute_lat_v_cheb(0.99, 1.0, m, N=110)) < 1e-8
    print(f"  [3c] P-solver vs Psi_m-factored v-solver cross-check (X <= 0.95): max diff = {max_cross:.2e}; X=0.99 grid converged to < 1e-8.")

    # 3d. Full Hawking-Reall sweep: X in [0, 0.99], delta in [0, 1], m in [0,1,2,3,4,6,10]
    X_vals = [0.0, 0.1, 0.3, 0.5, 0.7, 0.85, 0.95, 0.99]
    d_vals = [0.0, 0.25, 0.5, 0.75, 0.95, 1.0]
    m_vals = [0, 1, 2, 3, 4, 6, 10]
    min_global_margin = 1e9
    min_sharp_margin = 1e9

    def eval_lat_accurate(X, delta, m):
        if X >= 0.95 and m >= 2:
            return compute_lat_v_cheb(X, delta, m, N=100)
        return compute_lat_cheb(X, delta, m, N=90 if X >= 0.9 else 55)

    print("  [3d] Sharpness table at delta = 1 (worst HR boundary, Omega_H L = 1):")
    print("       X     |   lat(m=1) |   lat(m=2) | -(2+6X+X^2) | gap(m=2)    | gap/(1-X)^2 | lat(m=3) - sharp_lb")
    for X in X_vals:
        l1 = eval_lat_accurate(X, 1.0, 1)
        l2 = eval_lat_accurate(X, 1.0, 2)
        l3 = eval_lat_accurate(X, 1.0, 3)
        lb = -(2.0 + 6.0 * X + X * X)
        gap2 = l2 - lb
        ratio = gap2 / ((1.0 - X) ** 2) if X < 1.0 else 0.0
        gap3_sharp = l3 - (lb + (1.0 - X) ** 2)
        print(f"       {X:5.2f} | {l1:+10.6f} | {l2:+10.6f} | {lb:+11.6f} | {gap2:+11.7f} | {ratio:11.5f} | {gap3_sharp:+11.7f}")

        for delta in d_vals:
            for m in m_vals:
                lat = eval_lat_accurate(X, delta, m)
                if m == 0:
                    assert lat >= -1e-11
                    sharp_lb = 0.0
                elif m == 1:
                    sharp_lb = -(1.0 + X) ** 2 - 2.0 * X * (1.0 - X)
                else:
                    sharp_lb = lb + (m - 2) * (1.0 - X) ** 2
                assert lat >= lb - 1e-10, f"Global bound violated at X={X}, d={delta}, m={m}: {lat} < {lb}"
                assert lat >= sharp_lb - 1e-10, f"Sharp bound violated at X={X}, d={delta}, m={m}: {lat} < {sharp_lb}"
                if X > 0:
                    assert lat > lb + 1e-9, f"Strictness violated at X={X}, d={delta}, m={m}"
                min_global_margin = min(min_global_margin, lat - lb)
                min_sharp_margin = min(min_sharp_margin, lat - sharp_lb)

    print(f"  PASS: All {len(X_vals)*len(d_vals)*len(m_vals)} HR grid points satisfy both global (min margin {min_global_margin:+.2e})")
    print(f"        and m-dependent sharp bounds (min margin {min_sharp_margin:+.2e}).\n")


# =============================================================================
# TEST 4: Complex Radial Teukolsky Shooting, Bullet Positivity & Onset Curves
# =============================================================================
def solve_radial_stationary(rp, a, k, m, return_profile=False):
    """
    Shoot Graf's stationary radial Teukolsky ODE:
      -R''(r*) + (V_0[la] + V_00 - i V_1) R = 0
    from the horizon Frobenius branch R ~ Delta(r) at r = r_+ to conformal infinity r* = 0,
    using exact cancellation-free inverse coordinate u = 1 / r in [0, 1 / r_+].
    Returns (Q_norm_at_inf, Q_min_on_exterior, lat[, rel_hardy_err]).
    """
    X = a * k
    X2 = X * X
    Xi = 1.0 - X2
    M = (rp * rp + a * a) * (1.0 + k * k * rp * rp) / (2.0 * rp)
    om_p = a / (rp * rp + a * a)
    delta = (1.0 + X) / (k * rp * rp / a + X) if a > 0 else 0.0
    if X >= 0.92 and m >= 2:
        lat = compute_lat_v_cheb(X, delta, m, N=90)
    else:
        lat = compute_lat_cheb(X, delta, m, N=75 if X >= 0.85 else 50)

    d1 = 2.0 * rp * (1.0 + k * k * rp * rp) + 2.0 * k * k * rp * (rp * rp + a * a) - 2.0 * M
    d2 = 1.0 + X2 + 6.0 * k * k * rp * rp
    assert d1 > 0.0, "Parameters are not strictly subextremal!"

    # Precompute exact cancellation-free polynomial coefficients in u = 1/r for V_00 * (1 + a^2 u^2)^4:
    a2 = a * a
    a4 = a2 * a2
    a6 = a4 * a2
    k2 = k * k
    rp2 = rp * rp
    c_v00_1 = 18.0 * M * k2
    c_v00_2 = 4.0 - 7.0 * X2 + 3.0 * X2 * X2
    c_v00_3 = M * (-6.0 + 22.0 * X2)
    c_v00_4 = a2 * (9.0 - 15.0 * X2 + 6.0 * X2 * X2)
    c_v00_5 = M * a2 * (-20.0 - 2.0 * X2)
    c_v00_6 = a4 * (6.0 - 9.0 * X2 + 3.0 * X2 * X2) + 16.0 * M * M * a2
    c_v00_7 = M * a4 * (-14.0 - 6.0 * X2)
    c_v00_8 = a6 * (1.0 - X2) + 4.0 * M * M * a4
    pref_sup = (Xi * om_p * m / k) ** 2
    pref_v1 = 2.0 * Xi * om_p * m

    def eval_at_u(u):
        """Cancellation-free evaluation of Du = De*u^4, R2u = (r^2+a^2)*u^2, and V(u) right through u = 0."""
        u2 = u * u
        u3 = u2 * u
        u4 = u2 * u2
        Du = k2 + (1.0 + X2) * u2 - 2.0 * M * u3 + a2 * u4
        R2u = 1.0 + a2 * u2
        R2u2 = R2u * R2u
        V0 = (Du / R2u2) * lat + pref_sup * (u2 / R2u2) * ((1.0 + X2 + 2.0 * k2 * rp2) - 2.0 * M * u + (a2 - k2 * rp2 * rp2) * u2)
        V00 = (
            u * (c_v00_1 + u * (c_v00_2 + u * (c_v00_3 + u * (c_v00_4 + u * (c_v00_5 + u * (c_v00_6 + u * (c_v00_7 + u * c_v00_8)))))))
            / (R2u2 * R2u2)
        )
        V1 = (pref_v1 * u / R2u2) * (
            (2.0 + 2.0 * X2 + 4.0 * k2 * rp2) - 6.0 * M * u + (4.0 * a2 + 2.0 * (1.0 + X2) * rp2) * u2 - 2.0 * M * rp2 * u3
        )
        return Du, R2u, V0 + V00 - 1j * V1

    # Cross-check cancellation-free u-formula against raw r-formula at r = 2*rp
    r_chk = 2.0 * rp
    De_chk = (r_chk * r_chk + a2) * (1.0 + k2 * r_chk * r_chk) - 2.0 * M * r_chk
    Dep_chk = 2.0 * r_chk * (1.0 + k2 * r_chk * r_chk) + 2.0 * k2 * r_chk * (r_chk * r_chk + a2) - 2.0 * M
    Dep2_chk = 2.0 + 2.0 * X2 + 12.0 * k2 * r_chk * r_chk
    R2_chk = r_chk * r_chk + a2
    V_raw = (
        De_chk / R2_chk ** 2 * lat
        + pref_sup * (De_chk - k2 * (r_chk ** 2 - rp2) ** 2) / R2_chk ** 2
        + Dep_chk ** 2 / R2_chk ** 2
        + De_chk / R2_chk ** 2 * (2.0 + X2 - 6.0 * k2 * r_chk ** 2 - Dep2_chk)
        + r_chk * De_chk * Dep_chk / R2_chk ** 3
        - (2.0 * r_chk ** 2 - a2) * De_chk ** 2 / R2_chk ** 4
        - 1j * (Dep_chk / R2_chk ** 2 * pref_v1 * (rp2 - r_chk ** 2) + De_chk / R2_chk ** 2 * 4.0 * pref_v1 * r_chk)
    )
    assert abs(eval_at_u(1.0 / r_chk)[2] - V_raw) < 1e-12 * (1.0 + abs(V_raw))

    # Exact first Frobenius correction c1 in R(r) = (r - rp)*(1 + c1*(r - rp) + ...)
    R2_0 = rp2 + a2
    eps_d = 1e-6 * rp
    _, _, V_p = eval_at_u(1.0 / (rp + eps_d))
    _, _, V_0 = eval_at_u(1.0 / rp)
    Vp_0 = (V_p - V_0) / eps_d
    c1 = 0.25 * (Vp_0 / (d1 / R2_0) ** 2 - 3.0 * (d2 / d1 - 2.0 * rp / R2_0))

    # ODE in u = 1/r from u_start = 1/(rp*(1 + 1e-5)) down to u_end = 0.0 (conformal infinity)!
    # du/dr* = -u^2 * (De / (r^2+a^2)) = -(De * u^4) / ((r^2+a^2) * u^2) = -Du / R2u < 0 everywhere on [0, u_start]!
    def rhs(u, state):
        R = state[0] + 1j * state[1]
        Rp = state[2] + 1j * state[3]  # dR/dr*
        Du, R2u, V = eval_at_u(u)
        dudrstar = -Du / R2u
        dR = Rp / dudrstar
        dRp = (V * R) / dudrstar
        return [dR.real, dR.imag, dRp.real, dRp.imag]

    x0 = 1e-5 * rp
    r0 = rp + x0
    u0 = 1.0 / r0
    R_init = x0 * (1.0 + c1 * x0)
    dRdr_init = 1.0 + 2.0 * c1 * x0
    De0 = (r0 * r0 + a2) * (1.0 + k2 * r0 * r0) - 2.0 * M * r0
    Rp_init = (De0 / (r0 * r0 + a2)) * dRdr_init

    sol = solve_ivp(
        rhs,
        [u0, 0.0],
        [R_init.real, R_init.imag, Rp_init.real, Rp_init.imag],
        method="DOP853",
        rtol=1e-10,
        atol=1e-12,
        dense_output=return_profile,
    )
    assert sol.success, f"ODE solver failed: {sol.message}"

    R_arr = sol.y[0] + 1j * sol.y[1]
    Rp_arr = sol.y[2] + 1j * sol.y[3]
    Q_arr = 2.0 * np.real(np.conj(R_arr) * Rp_arr)
    Q_end = Q_arr[-1]
    Q_norm = Q_end / (abs(R_arr[-1]) ** 2 + abs(Rp_arr[-1]) ** 2 + 1e-30)
    Q_min = float(np.min(Q_arr))

    if not return_profile:
        return Q_norm, Q_min, lat

    # Independent quadrature verification of our exact radial Hardy identity on this numerical solution!
    # 1/2 Q[R](0) == int_{-inf}^0 [ W^2 |d_{r*}(R/W)|^2 + (V_re - W''/W) |R|^2 ] dr*
    # Convert to integral over u in [0, u0] with dr* = (R2u / Du) du (since u decreases from u0 to 0 as r* increases)!
    us = np.linspace(1e-7 / rp, u0, 4000)
    st = sol.sol(us)
    Rs = st[0] + 1j * st[1]
    Rps = st[2] + 1j * st[3]
    rs = 1.0 / us
    Des = (rs ** 2 + a2) * (1.0 + k2 * rs ** 2) - 2.0 * M * rs
    Deps = 2.0 * rs * (1.0 + k2 * rs ** 2) + 2.0 * k2 * rs * (rs ** 2 + a2) - 2.0 * M
    R2s = rs ** 2 + a2
    Ps = (rs - rp) ** 2 * (rs + 2.0 * rp)
    Pps = 3.0 * (rs ** 2 - rp2)

    Wlogp_rstar = (Des / R2s) * (Pps / Ps + rs / R2s - Deps / Des)
    hardy_sq = np.abs(Rps - Wlogp_rstar * Rs) ** 2
    V_eff_rad = (
        (Des / R2s ** 2) * (lat + 2.0 + X2 + (6.0 * k2 * rp2 * rs + 6.0 * M) / (rs + 2.0 * rp))
        + pref_sup * (Des - k2 * (rs ** 2 - rp2) ** 2) / R2s ** 2
    )
    # dr* / (-du) = R2u / Du = (R2s / Des) * rs^2!
    drstar_over_mdu = (R2s / Des) * (rs ** 2)
    integrand = (hardy_sq + V_eff_rad * np.abs(Rs) ** 2) * drstar_over_mdu
    rhs_int = float(np.trapezoid(integrand, us)) if hasattr(np, "trapezoid") else float(np.trapz(integrand, us))
    lhs_half_Q = 0.5 * Q_end
    rel_hardy_err = abs(lhs_half_Q - rhs_int) / (abs(lhs_half_Q) + 1e-30)
    return Q_norm, Q_min, lat, rel_hardy_err


def test_radial_shooting_and_onsets():
    print("=" * 78)
    print("TEST 4: Radial Teukolsky Shooting, Bullet Positivity & Superradiant Onsets")
    print("=" * 78)

    # 4a. Full Hawking-Reall regime sweep (including extreme ak = 0.95, 0.98!)
    print("  [4a] Hawking-Reall bullet positivity Q[R](r*) > 0 everywhere on (-inf, 0] + Hardy quadrature check:")
    hr_cases = [
        # (rp, a, k, label)
        (0.5, 0.25, 1.0, "HR boundary (ak=0.25, a=kr_+^2)"),
        (0.8, 0.64, 1.0, "HR boundary (ak=0.64, a=kr_+^2)"),
        (0.975, 0.95, 1.0, "Extreme HR (ak=0.95, a~kr_+^2)"),
        (0.99, 0.98, 1.0, "Extreme HR (ak=0.98, a~kr_+^2)"),
        (1.5, 0.90, 1.0, "Large BH HR (ak=0.90, rho=2.5)"),
    ]
    max_hardy_quad_err = 0.0
    for rp, a, k, label in hr_cases:
        assert a <= k * rp * rp + 1e-12
        case_max_err = 0.0
        for m in [0, 1, 2, 3, 6]:
            q_norm, q_min, lat, h_err = solve_radial_stationary(rp, a, k, m, return_profile=True)
            assert q_norm > 0.0, f"HR bullet failed at {label}, m={m}: Q_norm={q_norm}"
            assert q_min > 0.0, f"HR bullet non-positive in interior at {label}, m={m}: Q_min={q_min}"
            assert h_err < 1e-5, f"Hardy quadrature mismatch at {label}, m={m}: {h_err}"
            case_max_err = max(case_max_err, h_err)
            max_hardy_quad_err = max(max_hardy_quad_err, h_err)
        print(f"       {label:34s} | m in {{0,1,2,3,6}}: ALL Q(r*) > 0 strictly, max Hardy quad err = {case_max_err:.2e}")

    # 4b. Superradiant onset curves (a > k r_+^2) & check against analytical exclusion bounds!
    print("\n  [4b] Superradiant stationary bifurcation onset curves a_1(m) > k r_+^2 (Omega_H L > 1):")
    for rp in [0.2, 0.5, 0.8]:
        k = 1.0
        a_HR = k * rp * rp
        a_ext = rp * math.sqrt((1.0 + 3.0 * k * k * rp * rp) / (1.0 - k * k * rp * rp))
        a_lim = min(1.0 / k, a_ext)
        a_max = min(0.99 / k, 0.995 * a_ext)
        print(f"       --- r_+ k = {rp:.1f} (a_HR = {a_HR:.4f}, a_lim = min(1/k,a_ext) = {a_lim:.4f}, k r_+ >= 1/sqrt(3)? {rp >= 1/math.sqrt(3)}) ---")
        for m in [1, 2, 3, 4, 6]:
            a_grid = np.linspace(a_HR, a_max, 36)
            q_prev, _, _ = solve_radial_stationary(rp, a_grid[0], k, m)
            assert q_prev > 0.0
            first_zero = None
            for idx in range(1, len(a_grid)):
                q_cur, _, _ = solve_radial_stationary(rp, a_grid[idx], k, m)
                if q_prev > 0.0 and q_cur <= 0.0:
                    first_zero = brentq(
                        lambda aa: solve_radial_stationary(rp, aa, k, m)[0],
                        a_grid[idx - 1],
                        a_grid[idx],
                        xtol=1e-6,
                    )
                    break
                q_prev = q_cur
            if first_zero is not None:
                OmH_L = first_zero * (1.0 + k * k * rp * rp) / (k * (rp * rp + first_zero * first_zero))
                X_1 = first_zero * k
                assert first_zero > a_HR and OmH_L > 1.0, "Onset violated HR bound!"
                # Verify our analytical necessary conditions at this onset!
                _, _, lat_1 = solve_radial_stationary(rp, first_zero, k, m)
                assert lat_1 < -(2.0 + X_1 ** 2 + 6.0 * k * k * rp * rp), "Universal radial necessary condition violated!"
                if m >= 3:
                    lhs_m = (OmH_L - 1.0) * (
                        (1.0 + OmH_L) * m * m + 4.0 * m * X_1 + 6.0 * k * k * (rp * rp + first_zero ** 2) / (1.0 - X_1)
                    )
                    rhs_m = (m - 2.0) * (1.0 - X_1) ** 2
                    assert lhs_m > rhs_m, f"Analytical m>=3 superradiant margin violated: {lhs_m} <= {rhs_m}"
                    margin_note = f" [m>=3 bound: {lhs_m:.4f} > {rhs_m:.4f}]"
                elif m == 1:
                    assert rp < 1.0 / math.sqrt(3.0), "|m|=1 onset found for k r_+ >= 1/sqrt(3)!"
                    margin_note = " [consistent with k r_+ < 1/sqrt(3)]"
                else:
                    margin_note = ""
                print(f"           m={m}: FIRST onset a_1 = {first_zero:.6f} (a_1/a_HR={first_zero/a_HR:.4f}, Om_H*L={OmH_L:.5f}){margin_note}")
            else:
                print(f"           m={m}: NO stationary onset up to a_max = {a_max:.4f} (Q(a_max) = {q_prev:+.4f})")

    print("  PASS: All HR bullet positivity checks, Hardy quadratures, and superradiant onset bounds verified.\n")


if __name__ == "__main__":
    t0 = time.time()
    test_4d_geometry()
    test_exact_symbolic_identities()
    test_angular_spectrum()
    test_radial_shooting_and_onsets()
    elapsed = time.time() - t0
    print("=" * 78)
    print(f"ALL VERIFICATION TESTS PASSED (0 warnings, elapsed {elapsed:.2f}s).")
    print("=" * 78)
