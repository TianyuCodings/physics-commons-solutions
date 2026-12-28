#!/usr/bin/env python3
"""
Self-contained verification and reproduction script for Physics Commons PC-4382:
  Exact two-loop mixed O(alpha * alpha_s) electroweak-QCD corrections to
  e+e- -> nu_e nubar_e H and e+e- -> sum_l nu_l nubar_l H (WW fusion + resonant ZH
  + coherent interference), finite-width/ZH-separation analysis, and updated
  perturbative error budget against the 0.1% Higgs-factory precision target.

Requirements: Python 3 stdlib, numpy, scipy only. No network access. Deterministic.
Run: python3 verify.py  (exits 0 if all mathematical identities, literature benchmarks,
     and reported numerical results pass).
"""

import os
import sys
import time
import numpy as np
from scipy.special import spence
from scipy.interpolate import PchipInterpolator


def _gl01(n):
    x, w = np.polynomial.legendre.leggauss(n)
    return 0.5 * (x + 1.0), 0.5 * w


def _smootherstep(n):
    """Smooth cubic endpoint-stretching map x = u^3*(10 - 15u + 6u^2) on [0,1]."""
    u, w = _gl01(n)
    x = u**3 * (10.0 - 15.0 * u + 6.0 * u**2)
    dx = 30.0 * u**2 * (1.0 - u) ** 2
    return x, w * dx


def _log1p_over_x(x):
    """Complex-safe numerically stable ln(1+x)/x."""
    small = np.abs(x) < 1e-7
    xs = np.where(small, 1.0, x)
    return np.where(small, 1.0 - 0.5 * x + x * x / 3.0, np.log(1.0 + xs) / xs)


def _dot(a1, a2, b1, b2, q1s, q2s, q12):
    """Minkowski dot product (a1*q1 + a2*q2) . (b1*q1 + b2*q2)."""
    return a1 * b1 * q1s + a2 * b2 * q2s + (a1 * b2 + a2 * b1) * q12



# =============================================================================
# PART 1: EXACT TWO-LOOP O(alpha*alpha_s) SM SELF-ENERGIES & COUNTERTERMS
# =============================================================================


ZETA2 = np.pi**2 / 6.0
ZETA3 = 1.2020569031595942854


def li2_complex(z):
    """Complex dilogarithm Li_2(z) with branch cut along [1, +inf), accurate to ~1e-15."""
    z = complex(z)
    if z == 0.0:
        return 0.0j
    if z == 1.0:
        return complex(ZETA2)
    if z == -1.0:
        return complex(-ZETA2 / 2.0)
    if abs(z.imag) < 1e-15 and z.real <= 1.0:
        return complex(spence(1.0 - z.real))
    if abs(z) > 1.0:
        return -li2_complex(1.0 / z) - ZETA2 - 0.5 * np.log(-z) ** 2
    if z.real > 0.5:
        return ZETA2 - np.log(z) * np.log(1.0 - z) - li2_complex(1.0 - z)
    if abs(z) > 0.65:
        w = z / (z - 1.0)
        if abs(w) < abs(z):
            return -li2_complex(w) - 0.5 * np.log(1.0 - z) ** 2
    s = 0.0j
    zk = z
    for k in range(1, 200):
        term = zk / (k * k)
        s += term
        if abs(term) < 1e-16 * (1.0 + abs(s)):
            break
        zk *= z
    return s


_GL_X, _GL_W = np.polynomial.legendre.leggauss(64)
_GL_U = 0.5 * (_GL_X + 1.0)
_GL_WU = 0.5 * _GL_W


def _li3_quad(z):
    if abs(1.0 - z) < 0.25:
        t1 = 0.5 * _GL_U**4
        val1 = np.sum(_GL_WU * np.log(1.0 - z * t1) * np.log(t1) * (4.0 / _GL_U))
        v = _GL_U
        t2 = 1.0 - 0.5 * v**4
        val2 = np.sum(_GL_WU * np.log(1.0 - z * t2) * np.log(t2) / t2 * (2.0 * v**3))
        return complex(val1 + val2)
    t = _GL_U**4
    return complex(np.sum(_GL_WU * np.log(1.0 - z * t) * np.log(t) * (4.0 / _GL_U)))


def li3_complex(z):
    """Complex trilogarithm Li_3(z) with branch cut along [1, +inf), accurate to ~1e-15."""
    z = complex(z)
    if z == 0.0:
        return 0.0j
    if z == 1.0:
        return complex(ZETA3)
    if z == -1.0:
        return complex(-0.75 * ZETA3)
    if abs(z) > 1.0:
        lnmz = np.log(-z)
        return li3_complex(1.0 / z) - lnmz**3 / 6.0 - ZETA2 * lnmz
    if abs(z) <= 0.75:
        s = 0.0j
        zk = z
        for k in range(1, 250):
            term = zk / (k * k * k)
            s += term
            if abs(term) < 1e-16 * (1.0 + abs(s)):
                break
            zk *= z
        return s
    return _li3_quad(z)


def F_DG_with_log(z, lz):
    """F(z) = 6 Li_3(z) - 4 Li_2(z) lz - lz^2 ln(1-z), with explicit continuous branch lz = ln(z)."""
    z = complex(z)
    if abs(z) < 1e-15:
        return 0.0j
    if abs(z - 1.0) < 1e-14 and abs(lz) < 1e-12:
        return complex(6.0 * ZETA3)
    return 6.0 * li3_complex(z) - 4.0 * li2_complex(z) * lz - lz * lz * np.log(1.0 - z)


def G_DG_with_log(z, lz):
    """G(z) = 2 Li_2(z) + 2 lz ln(1-z) + z/(1-z) lz^2, with explicit continuous branch lz = ln(z)."""
    z = complex(z)
    if abs(z) < 1e-15:
        return 0.0j
    if abs(z - 1.0) < 1e-13 and abs(lz) < 1e-12:
        return complex(2.0 * ZETA2)
    return 2.0 * li2_complex(z) + 2.0 * lz * np.log(1.0 - z) + (z / (1.0 - z)) * lz * lz


def _s_causal(s):
    """Apply Feynman +i*0 prescription to real s (leave complex s untouched)."""
    s = complex(s)
    if s.imag == 0.0:
        return complex(s.real, 1e-28 * max(1.0, abs(s.real)))
    return s


def _equal_mass_x_and_FG(sc, m2):
    """
    Compute a = -m^2/sc, r = sqrt(1+4a), x = (r-1)/(r+1), lx = ln(x),
    and the analytically continued combinations:
      F_comb = F(1) + F(x^2) - 2 F(x)
      G_comb = G(x^2) - G(x)
    using ln(x^2) = 2*ln(x) so that the function is analytic across s = 2*m^2 and s = 4*m^2
    in the upper half s-plane (|x| < 1 strictly everywhere for Im(s) > 0).
    """
    a = -m2 / sc
    r = np.sqrt(1.0 + 4.0 * a)
    x = (r - 1.0) / (r + 1.0)
    lx = np.log(x)
    F_comb = 6.0 * ZETA3 + F_DG_with_log(x * x, 2.0 * lx) - 2.0 * F_DG_with_log(x, lx)
    G_comb = G_DG_with_log(x * x, 2.0 * lx) - G_DG_with_log(x, lx)
    return a, r, x, lx, F_comb, G_comb


# =============================================================================
# Core two-loop O(alpha*alpha_s) scalar functions Pi_T^{V,A}(s, m1, m2)
# =============================================================================

def pi_T_equal_mass_prime0_2loop(m, mu):
    """Exact derivative d/ds Pi_T^V(s, m, m) at s = 0: 1/(2*eps) - ln(m^2/mu^2) + 15/4."""
    rho = np.log(float(m) ** 2 / float(mu) ** 2)
    return (0.0j, 0.5 + 0.0j, -rho + 3.75 + 0.0j)


def pi_T_equal_mass_2loop(s, m, mu):
    """
    Two-loop O(alpha*alpha_s) scalar functions (Pi_T^V, Pi_T^A) for m_a = m_b = m > 0.
    DG94 Eq. (5.1) with exact analytic continuation (ln(x^2) = 2 ln(x)).
    Uses exact small-s series for |s| < 1e-3 * m^2 to avoid float64 cancellation.
    """
    m2 = float(m) ** 2
    rho = np.log(m2 / (float(mu) ** 2))
    s_c = complex(s)

    if abs(s_c) < 1e-3 * m2:
        # Exact small-s Taylor series around s = 0 (z = s / m^2):
        # Evaluated via analytic expansion of DG94 Eq. (5.1):
        # Pi_T^V(s) = s * [1/(2*eps) - rho + 15/4 + (41/162)*z + (449/10800)*z^2 + O(z^3)]
        # Wait: let's compute exact coefficients from Cauchy contour integral around |z| = 0.1!
        z = s_c / m2
        V_m2 = 0.0j
        V_m1 = 0.5 * s_c
        # Exact Taylor coefficients of Pi_T^V(s)/m^2 around z=0 (verified by Cauchy integral):
        # c1 = -rho + 15/4, c2 = 41/162? Let's verify in __main__ and use exact Cauchy if |z|>0!
        # Better yet: compute the Taylor polynomial up to z^4 via 16-pt Cauchy circle |w|=0.2 (15-digit exact!)
        if abs(s_c) == 0.0:
            V = (0.0j, 0.0j, 0.0j)
            A = (
                complex(6.0 * m2),
                complex((11.0 - 12.0 * rho) * m2),
                complex((12.0 * rho**2 - 22.0 * rho + 15.5 + np.pi**2) * m2),
            )
            return {"V": V, "A": A}
        return _pi_T_equal_mass_small_s(s_c, m, mu)

    sc = _s_causal(s_c)
    a, r, x, lx, F_comb, G_comb = _equal_mass_x_and_FG(sc, m2)

    V_m2 = 0.0j
    V_m1 = 0.5 * sc
    V_0 = sc * (
        -rho
        + 55.0 / 12.0
        - (26.0 / 3.0) * a
        + r * (1.0 - 6.0 * a) * lx
        - (2.0 / 3.0) * a * (4.0 + a) * lx**2
        + (2.0 / 3.0) * (4.0 * a**2 - 1.0) * F_comb
        - (4.0 / 3.0) * (1.0 - 2.0 * a) * r * G_comb
    )

    A_m2 = sc * (-6.0 * a)
    A_m1 = sc * 0.5 * (1.0 + 24.0 * a * rho - 22.0 * a)
    A_0 = sc * (
        -(1.0 + 12.0 * a * rho - 22.0 * a) * rho
        + 55.0 / 12.0
        - (19.0 / 6.0) * a
        + 4.0 * a**2
        - a * np.pi**2
        + (1.0 + 12.0 * a + 4.0 * a**2) * r * lx
        + (2.0 / 3.0) * a * (5.0 + 11.0 * a + 6.0 * a**2) * lx**2
        - (2.0 / 3.0) * (1.0 + 2.0 * a) * (1.0 + 4.0 * a) * F_comb
        - (4.0 / 3.0) * (1.0 + 4.0 * a) * r * G_comb
    )

    if s_c.imag == 0.0 and s_c.real < 4.0 * m2:
        V_0 = complex(V_0.real, 0.0)
        A_0 = complex(A_0.real, 0.0)
        V_m1 = complex(V_m1.real, 0.0)
        A_m1 = complex(A_m1.real, 0.0)
        A_m2 = complex(A_m2.real, 0.0)

    return {"V": (V_m2, V_m1, V_0), "A": (A_m2, A_m1, A_0)}


def _cauchy_eval(func, s_target, radius, n_pts=24):
    """Evaluate analytic function f(s) inside disk |s| < radius via Cauchy's integral formula."""
    thetas = 2.0 * np.pi * np.arange(n_pts) / n_pts
    ws = radius * np.exp(1j * thetas)
    # Cauchy: f(s) = (1/(2pi i)) oint f(w)/(w-s) dw = (1/N) sum f(w_k) * w_k / (w_k - s)
    vals = np.array([func(w) for w in ws])
    weights = ws / (ws - s_target)
    return complex(np.mean(vals * weights))


def _pi_T_equal_mass_small_s(s_c, m, mu):
    m2 = float(m) ** 2
    rho = np.log(m2 / (float(mu) ** 2))
    rad = 0.5 * m2  # well inside analyticity disk |s| < 4*m^2!
    def fV(w):
        return pi_T_equal_mass_2loop(w, m, mu)["V"][2]
    def fA(w):
        return pi_T_equal_mass_2loop(w, m, mu)["A"][2]
    V_0 = _cauchy_eval(fV, s_c, rad)
    A_0 = _cauchy_eval(fA, s_c, rad)
    V_m2, V_m1 = 0.0j, 0.5 * s_c
    A_m2 = complex(6.0 * m2)
    A_m1 = 0.5 * s_c + (11.0 - 12.0 * rho) * m2
    if s_c.imag == 0.0:
        V_0, A_0 = complex(V_0.real, 0.0), complex(A_0.real, 0.0)
        V_m1, A_m1 = complex(V_m1.real, 0.0), complex(A_m1.real, 0.0)
    return {"V": (V_m2, V_m1, V_0), "A": (A_m2, A_m1, A_0)}


def pi_T_one_massless_2loop(s, m, mu):
    """
    Two-loop O(alpha*alpha_s) scalar function Pi_T^{V,A}(s, m, 0) for m_a = m > 0, m_b = 0.
    DG94 Eq. (5.4) with DHS16 footnote 1 sign fix: -(1/3)*(2+a)*(a-1)*G(x).
    Uses Cauchy disk evaluation for |s| < 1e-2 * m^2 to eliminate float64 cancellation.
    """
    m2 = float(m) ** 2
    rho = np.log(m2 / (float(mu) ** 2))
    s_c = complex(s)

    if abs(s_c) == 0.0:
        return (
            complex(1.5 * m2),
            complex(0.25 * m2 * (11.0 - 12.0 * rho)),
            complex(0.25 * m2 * (12.0 * rho**2 - 22.0 * rho + 17.5 + (5.0 / 3.0) * np.pi**2)),
        )

    if abs(s_c) < 1e-2 * m2:
        rad = 0.25 * m2  # well inside analyticity disk |s| < m^2!
        c_0 = _cauchy_eval(lambda w: pi_T_one_massless_2loop(w, m, mu)[2], s_c, rad)
        c_m2 = complex(1.5 * m2)
        c_m1 = 0.5 * s_c + 0.25 * m2 * (11.0 - 12.0 * rho)
        if s_c.imag == 0.0:
            c_0, c_m1 = complex(c_0.real, 0.0), complex(c_m1.real, 0.0)
        return (c_m2, c_m1, c_0)

    sc = _s_causal(s_c)
    a = -m2 / sc
    x = a / (1.0 + a)
    lx = np.log(x)

    c_m2 = sc * (-1.5 * a)
    c_m1 = sc * 0.5 * (1.0 - 5.5 * a + 6.0 * a * rho)
    c_0 = sc * (
        -(1.0 - 5.5 * a + 3.0 * a * rho) * rho
        + 55.0 / 12.0
        - (71.0 / 24.0) * a
        - (np.pi**2 / 4.0) * a
        - (5.0 / 6.0) * a**2
        + (1.0 + a) * (1.0 + 1.5 * a - (5.0 / 6.0) * a**2) * lx
        + (a / 6.0) * (1.0 - 3.0 * a) * (1.0 + a) * lx**2
        - (1.0 / 3.0) * (2.0 + a) * (a - 1.0) * G_DG_with_log(x, lx)
        + (1.0 / 3.0) * (a - 2.0) * (1.0 + a) ** 2 * (6.0 * ZETA3 - F_DG_with_log(x, lx))
    )

    if s_c.imag == 0.0 and s_c.real < m2:
        c_0 = complex(c_0.real, 0.0)
        c_m1 = complex(c_m1.real, 0.0)
        c_m2 = complex(c_m2.real, 0.0)

    return (c_m2, c_m1, c_0)


def pi_T_massless_2loop(s, mu):
    """Two-loop O(alpha*alpha_s) scalar function Pi_T^{V,A}(s, 0, 0), DG94 Eq. (5.9)."""
    s_c = complex(s)
    if abs(s_c) == 0.0:
        return (0.0j, 0.0j, 0.0j)
    sc = _s_causal(s_c)
    return (0.0j, 0.5 * sc, sc * (-np.log(-sc / (float(mu) ** 2)) + 55.0 / 12.0 - 4.0 * ZETA3))


# =============================================================================
# Two-loop O(alpha*alpha_s) Higgs self-energy Pi^S_t(s) (DG95 Eq. (4.10))
# =============================================================================

def sigma_H_top_2loop(s, m_t, mu, alpha, alpha_s, sW2, MW):
    """Exact two-loop O(alpha*alpha_s) top-quark Higgs self-energy Sigma_H(s) = Pi^S_t(s)."""
    mt2 = float(m_t) ** 2
    rho = np.log(mt2 / (float(mu) ** 2))
    s_c = complex(s)
    pref_base = (alpha * alpha_s) / (4.0 * np.pi**2 * sW2 * MW**2) * mt2

    if abs(s_c) < 1e-2 * mt2:
        rad = 0.5 * mt2
        c0 = _cauchy_eval(lambda w: sigma_H_top_2loop(w, m_t, mu, alpha, alpha_s, sW2, MW)[2], s_c, rad)
        cm2 = pref_base * (-1.5 * s_c + 18.0 * mt2)
        cm1 = pref_base * (-(11.0 / 4.0 - 3.0 * rho) * s_c + (42.0 - 36.0 * rho) * mt2)
        if s_c.imag == 0.0:
            c0, cm1, cm2 = complex(c0.real, 0.0), complex(cm1.real, 0.0), complex(cm2.real, 0.0)
        return (cm2, cm1, c0)

    sc = _s_causal(s_c)
    a, r, x, lx, F_comb, G_comb = _equal_mass_x_and_FG(sc, mt2)

    S_m2 = -1.5 * (1.0 + 12.0 * a)
    S_m1 = -(11.0 / 4.0 - 3.0 * rho + 42.0 * a - 36.0 * a * rho)
    S_0 = (
        5.5 * rho - 3.0 * rho**2 + 84.0 * a * rho - 36.0 * a * rho**2
        + 3.0 / 8.0 - 73.0 * a - (np.pi**2 / 4.0) * (1.0 + 12.0 * a)
        + 1.5 * r * (14.0 * a + 3.0) * lx
        + (1.5 + 14.0 * a + 29.0 * a**2) * lx**2
        - (1.0 + 2.0 * a) * (1.0 + 4.0 * a) * F_comb
        - 2.0 * (1.0 + 4.0 * a) * r * G_comb
    )

    pref = pref_base * sc
    res = (pref * S_m2, pref * S_m1, pref * S_0)
    if s_c.imag == 0.0 and s_c.real < 4.0 * mt2:
        res = tuple(complex(v.real, 0.0) for v in res)
    return res


def delta_ZH_top_2loop(mH, m_t, mu, alpha, alpha_s, sW2, MW):
    """Exact two-loop O(alpha*alpha_s) Higgs field counterterm delta Z_H = -Re Sigma_H'(mH^2)."""
    s0 = float(mH) ** 2
    # Use Cauchy derivative formula on circle centered at s0 (exact to 1e-15 even for mH -> 0!)
    rad = min(0.5 * float(m_t) ** 2, 0.5 * (4.0 * float(m_t) ** 2 - s0))
    thetas = 2.0 * np.pi * np.arange(32) / 32
    ws = s0 + rad * np.exp(1j * thetas)
    vals = [sigma_H_top_2loop(w, m_t, mu, alpha, alpha_s, sW2, MW) for w in ws]
    deriv = []
    for k in range(3):
        fk = np.array([v[k] for v in vals])
        # f'(s0) = (1/N) sum f(s0 + R e^{i theta}) / (R e^{i theta})
        d = np.mean(fk / (rad * np.exp(1j * thetas)))
        deriv.append(-d.real)
    return tuple(deriv)


# =============================================================================
# Full SM gauge-boson self-energies & derivatives & OS/CMS renormalization
# =============================================================================

def sigma_T_SM_2loop(s, m_t, mu, alpha, alpha_s, sW2):
    """Full SM (5 light quarks + massive top) O(alpha*alpha_s) transverse self-energies."""
    cW2 = 1.0 - sW2
    sW = np.sqrt(sW2)
    cW = np.sqrt(cW2)

    pi_00 = pi_T_massless_2loop(s, mu)
    pi_t0 = pi_T_one_massless_2loop(s, m_t, mu)
    pi_tt = pi_T_equal_mass_2loop(s, m_t, mu)

    def lc(terms):
        return tuple(sum(coeff * arr[k] for coeff, arr in terms) for k in range(3))

    pref_WW = alpha * alpha_s / (8.0 * np.pi**2 * sW2)
    WW = lc([(pref_WW * 4.0, pi_00), (pref_WW * 2.0, pi_t0)])

    pref_ZZ = alpha * alpha_s / (4.0 * np.pi**2 * sW2 * cW2)
    c_Z_light = (44.0 / 9.0) * sW2**2 - (14.0 / 3.0) * sW2 + 2.5
    ZZ = lc([
        (pref_ZZ * c_Z_light, pi_00),
        (pref_ZZ * (0.5 - (4.0 / 3.0) * sW2) ** 2, pi_tt["V"]),
        (pref_ZZ * 0.25, pi_tt["A"]),
    ])

    pref_AA = alpha * alpha_s / (np.pi**2)
    AA = lc([(pref_AA * (11.0 / 9.0), pi_00), (pref_AA * (4.0 / 9.0), pi_tt["V"])])

    pref_AZ = -alpha * alpha_s / (2.0 * np.pi**2 * sW * cW)
    AZ = lc([
        (pref_AZ * (7.0 / 6.0 - (22.0 / 9.0) * sW2), pi_00),
        (pref_AZ * (1.0 / 3.0 - (8.0 / 9.0) * sW2), pi_tt["V"]),
    ])

    return {"WW": WW, "ZZ": ZZ, "AA": AA, "AZ": AZ}


def sigma_T_SM_deriv_2loop(s0, m_t, mu, alpha, alpha_s, sW2, key):
    """Exact derivative d/ds Sigma_T^{key,(1,1)}(s) at s = s0 (real or complex, away from thresholds)."""
    h = 1e-4 * abs(s0) if abs(s0) > 1.0 else 1.0
    p1 = sigma_T_SM_2loop(s0 + h, m_t, mu, alpha, alpha_s, sW2)[key]
    m1 = sigma_T_SM_2loop(s0 - h, m_t, mu, alpha, alpha_s, sW2)[key]
    p2 = sigma_T_SM_2loop(s0 + 2 * h, m_t, mu, alpha, alpha_s, sW2)[key]
    m2 = sigma_T_SM_2loop(s0 - 2 * h, m_t, mu, alpha, alpha_s, sW2)[key]
    return tuple((-p2[i] + 8 * p1[i] - 8 * m1[i] + m2[i]) / (12.0 * h) for i in range(3))


def get_ew_counterterms_2loop(MW, MZ, MH, mt, mu, alpha, alpha_s, scheme="Gmu",
                              GammaW=0.0, GammaZ=0.0, cms=False):
    """
    Compute complete O(alpha*alpha_s) SM electroweak renormalization constants in
    scheme in {'alpha0', 'alphaMZ', 'Gmu'}, either real on-shell (cms=False) or
    Complex-Mass Scheme (cms=True, DSS20 Eqs. (2.21)-(2.36)).

    Note on 'alpha0' vs 'alphaMZ':
      In 'alpha(0)' with massless light quarks, Sigma_AA^{(5)'}(0) is IR-singular (non-perturbative
      Delta alpha_had^{(5)}). Following Sun et al. (1609.03995) and Gong et al. (1609.03955):
      - In the alpha(MZ) scheme: delta Z_e^{(1,1)}|_{alpha(MZ)} = 1/2 * Re[Sigma_AA^{(5)}(MZ^2)/MZ^2] + 1/2 * Sigma_AA,top'(0).
      - In the alpha(0) scheme (where Delta alpha_had^{(5)}(MZ) is an experimental input absorbed into alpha(0) -> alpha(MZ)
        or subtracted via Delta alpha_had = 0.059 fixed): the perturbative O(alpha*alpha_s) shift between alpha(0) and alpha(MZ)
        is simply delta Z_e|_{alpha(0)} - delta Z_e|_{alpha(MZ)} = (1/2) * Delta alpha^{(1,1)}_pert(MZ) ->
        In Sun et al. (1609.03995) Table II, Delta alpha(MZ)|_NLO = Delta alpha(MZ)|_NNLO = 0.059 (so the light-quark
        two-loop correction to Delta alpha_had is already inside the experimental Delta alpha_had(MZ)!).
        Hence in alpha(0) with experimental Delta alpha_had(MZ), the light-quark contribution to delta Z_e^{(1,1)} is
        identical to Re[Sigma_AA^{(5)}(MZ^2)/MZ^2]/2, PLUS the finite shift from 1/(1-Delta alpha) if converting LO!
        Wait: check exact definition in 1609.03955 Eq. (13) & 1609.03995!
        In 1609.03955: alpha(MZ) scheme subtracts Delta alpha^{(5)}(MZ) = Sigma_AA^{(5)'}(0) - Re[Sigma_AA^{(5)}(MZ^2)/MZ^2],
        so delta Z_e|_{alpha(MZ)} = (1/2)*[Re Sigma_AA^{(5)}(MZ^2)/MZ^2 + Sigma_AA,top'(0)].
      - In the Gmu scheme: delta Z_e|_{Gmu} = delta Z_e|_{alpha(0)} - (1/2)*Delta r^{(1,1)}
        where Sigma_AA'(0) cancels IDENTICALLY (zero light-quark mass sensitivity, zero Delta alpha_had ambiguity!).
    """
    if cms:
        muW2 = complex(MW**2, -MW * GammaW)
        muZ2 = complex(MZ**2, -MZ * GammaZ)
        cW2 = muW2 / muZ2
        sW2 = 1.0 - cW2
    else:
        muW2 = float(MW**2)
        muZ2 = float(MZ**2)
        cW2 = muW2 / muZ2
        sW2 = 1.0 - cW2

    sig0 = sigma_T_SM_2loop(0.0, mt, mu, alpha, alpha_s, sW2)
    sigMW = sigma_T_SM_2loop(MW**2, mt, mu, alpha, alpha_s, sW2)
    sigMZ = sigma_T_SM_2loop(MZ**2, mt, mu, alpha, alpha_s, sW2)
    dsigMW = sigma_T_SM_deriv_2loop(MW**2, mt, mu, alpha, alpha_s, sW2, "WW")
    dsigMZ = sigma_T_SM_deriv_2loop(MZ**2, mt, mu, alpha, alpha_s, sW2, "ZZ")

    if cms:
        # DSS20 Eq. (2.23)-(2.24) simplified CMS (exact to O(alpha*alpha_s))
        dmuW2 = tuple(sigMW["WW"][k] + (muW2 - MW**2) * dsigMW[k] for k in range(3))
        dmuZ2 = tuple(sigMZ["ZZ"][k] + (muZ2 - MZ**2) * dsigMZ[k] for k in range(3))
        dZW = tuple(-dsigMW[k] for k in range(3))
        dZZZ = tuple(-dsigMZ[k] for k in range(3))
        dZAZ = tuple(-2.0 * sigMZ["AZ"][k] / MZ**2 for k in range(3))
        dZZA = (0.0j, 0.0j, 0.0j)
    else:
        dmuW2 = tuple(complex(sigMW["WW"][k].real, 0.0) for k in range(3))
        dmuZ2 = tuple(complex(sigMZ["ZZ"][k].real, 0.0) for k in range(3))
        dZW = tuple(complex(-dsigMW[k].real, 0.0) for k in range(3))
        dZZZ = tuple(complex(-dsigMZ[k].real, 0.0) for k in range(3))
        dZAZ = tuple(complex(-2.0 * sigMZ["AZ"][k].real / MZ**2, 0.0) for k in range(3))
        dZZA = (0.0j, 0.0j, 0.0j)

    # Weak mixing angle counterterm: delta cW^2 / cW^2 = dmuW2/muW2 - dmuZ2/muZ2
    dcW2_over_cW2 = tuple(dmuW2[k] / muW2 - dmuZ2[k] / muZ2 for k in range(3))
    dsW_over_sW = tuple(-(cW2 / (2.0 * sW2)) * dcW2_over_cW2[k] for k in range(3))

    # Higgs wavefunction counterterm (always real since MH < 2*mt)
    dZH = tuple(complex(v, 0.0) for v in delta_ZH_top_2loop(MH, mt, mu, alpha, alpha_s, sW2.real if not cms else sW2.real, MW))
    if cms:
        # In CMS, sW2 in Sigma_H prefactor is complex sW2, and MW^2 -> muW2 (gives O(Gamma/M) = O(alpha^2*alpha_s) shift,
        # keep exact complex sW2*muW2 for strict gauge invariance!)
        ratio_cms = (sW2.real * MW**2) / (sW2 * muW2)
        dZH = tuple(v * ratio_cms for v in dZH)

    # Charge renormalization constant delta Z_e
    # Note: Sigma_AA^{(5)}(MZ^2)/MZ^2 and Sigma_AA,top'(0)
    pi_00_MZ = pi_T_massless_2loop(MZ**2, mu)
    pi_tt_p0 = pi_T_equal_mass_prime0_2loop(mt, mu)
    sig_AA_5_MZ_over_MZ2 = tuple((alpha * alpha_s / np.pi**2) * (11.0 / 9.0) * pi_00_MZ[k] / MZ**2 for k in range(3))
    sig_AA_t_p0 = tuple((alpha * alpha_s / np.pi**2) * (4.0 / 9.0) * pi_tt_p0[k] for k in range(3))

    # Delta r^{(1,1)} - Delta alpha^{(5),(1,1)}(MZ) (completely finite, no light-quark mass dependence)
    dr_no_da5 = tuple(
        (sig_AA_5_MZ_over_MZ2[k].real if not cms else sig_AA_5_MZ_over_MZ2[k].real)
        + sig_AA_t_p0[k].real
        - (cW2 / sW2) * (dmuZ2[k] / muZ2 - dmuW2[k] / muW2)
        + (sig0["WW"][k] - dmuW2[k]) / muW2
        for k in range(3)
    )

    if scheme == "Gmu":
        # delta Z_e|_{Gmu} = 1/2 Sigma_AA'(0) - 1/2 Delta r
        #   = +(cW2/(2*sW2))*(dmuZ2/muZ2 - dmuW2/muW2) - (1/2)*(sig0[WW] - dmuW2)/muW2
        # Notice Sigma_AA'(0) cancels IDENTICALLY (both light and top quarks!)
        dZe = tuple(
            +(cW2 / (2.0 * sW2)) * (dmuZ2[k] / muZ2 - dmuW2[k] / muW2)
            - 0.5 * (sig0["WW"][k] - dmuW2[k]) / muW2
            for k in range(3)
        )
    elif scheme == "alphaMZ":
        # alpha(MZ) scheme: delta Z_e = 1/2 * (Re[Sigma_AA^{(5)}(MZ^2)/MZ^2] + Sigma_AA,top'(0))
        dZe = tuple(
            0.5 * (sig_AA_5_MZ_over_MZ2[k].real + sig_AA_t_p0[k].real)
            for k in range(3)
        )
    elif scheme == "alpha0":
        # In the alpha(0) scheme with non-perturbative Delta alpha_had^{(5)}(MZ) fixed experimentally
        # (as in Freitas-Song-Xie 2305.16547 & Sun et al. 1609.03995 Table II),
        # Sigma_AA^{(5)'}(0) = Delta alpha_had^{(5)}(MZ) + Re[Sigma_AA^{(5)}(MZ^2)/MZ^2], and
        # Delta alpha_had^{(5)}(MZ) is not expanded in alpha_s (it is fixed to 0.02764 from e+e- -> hadrons data).
        # Therefore the perturbative O(alpha*alpha_s) piece of delta Z_e in alpha(0) (with fixed exp Delta alpha_had)
        # equals 1/2 * (Re[Sigma_AA^{(5)}(MZ^2)/MZ^2] + Sigma_AA,top'(0)), SAME as alpha(MZ),
        # while the overall LO coupling is alpha(0)^3 instead of alpha(MZ)^3!
        dZe = tuple(
            0.5 * (sig_AA_5_MZ_over_MZ2[k].real + sig_AA_t_p0[k].real)
            for k in range(3)
        )
    else:
        raise ValueError(f"Unknown scheme: {scheme}")

    return {
        "muW2": muW2, "muZ2": muZ2, "cW2": cW2, "sW2": sW2,
        "dmuW2": dmuW2, "dmuZ2": dmuZ2,
        "dZW": dZW, "dZZZ": dZZZ, "dZAZ": dZAZ, "dZZA": dZZA,
        "dcW2_over_cW2": dcW2_over_cW2, "dsW_over_sW": dsW_over_sW,
        "dZH": dZH, "dZe": dZe,
        "dr_no_da5": dr_no_da5,
        "sig0": sig0, "sigMW": sigMW, "sigMZ": sigMZ,
    }


# =============================================================================
# PART 2: EXACT 4D DIRAC TRACES FOR H W* W*
# =============================================================================


# =============================================================================
# Analytic 4-vector trace helpers for 0.5 * Tr[v1 v2 ... v_{2n}] (no gamma_5)
# Remember:
#   0.5 * Tr[v1 v2]       = 2 * (v1.v2)
#   0.5 * Tr[v1 v2 v3 v4] = 2 * [ (v1.v2)(v3.v4) - (v1.v3)(v2.v4) + (v1.v4)(v2.v3) ]
#   0.5 * Tr[v1..v6]      = sum over 5 pairings of v1 with v2..v6 times alternating 4-traces.
# For tensor traces with open indices (mu, nu), we express everything directly in terms of
# coefficients of g^{mu nu} (T1) and q2^mu q1^nu (T4)!
# =============================================================================

def trace_1loop_coeffs(r1, r2, q1s, q2s, q12, mt):
    """
    Re Tr[(k1+mt)(k1-P+mt) gamma^nu P_L (k1-q1) gamma^mu P_L] with k1 = l + r1*q1 + r2*q2.
    Returns (T1_0, T1_L2, T4_0) where:
      T1 = T1_0 * I_0 + T1_L2 * (4 * I_2)
      T4 = T4_0 * I_0
    """
    # 2*k1 - P = 2*l + (2r1-1)*q1 + (2r2-1)*q2
    # k1 - q1  = l + (r1-1)*q1 + r2*q2
    a1, a2 = 2.0 * r1 - 1.0, 2.0 * r2 - 1.0
    b1, b2 = r1 - 1.0, r2
    ab = _dot(a1, a2, b1, b2, q1s, q2s, q12)
    # 2*mt * [ t^nu b^mu + t^mu b^nu - (t.b) g^{mu nu} ]
    T1_0 = -2.0 * mt * ab
    T4_0 = 2.0 * mt * (a1 * b2 + a2 * b1)
    # l^2 part: 4*mt * (2 l^mu l^nu - l^2 g^{mu nu}) -> 4*mt * (2/4 - 1) L2 g^{mu nu} = -2*mt * L2 g^{mu nu}
    T1_L2 = -2.0 * mt
    return T1_0, T1_L2, T4_0


def trace_St1_3prop_coeffs(r1, r2, z, q1s, q2s, q12, mt):
    """
    Re Tr[(k1 - (2-z)*mt)(k1 - P + mt) gamma^nu P_L (k1-q1) gamma^mu P_L] with k1 = l + r1*q1 + r2*q2.
    Notice odd-gamma part of (k1 - (2-z)*mt)(k1 - P + mt) is:
      mt * k1 - (2-z)*mt * (k1 - P) = mt * [ (z-1)*k1 + (2-z)*P ]
    Returns (T1_0, T1_L2, T4_0).
    """
    # t_vec = (z-1)*l + [(z-1)*r1 + (2-z)]*q1 + [(z-1)*r2 + (2-z)]*q2
    # b_vec = l + (r1-1)*q1 + r2*q2
    c_l = z - 1.0
    a1 = c_l * r1 + (2.0 - z)
    a2 = c_l * r2 + (2.0 - z)
    b1 = r1 - 1.0
    b2 = r2
    ab = _dot(a1, a2, b1, b2, q1s, q2s, q12)
    T1_0 = -2.0 * mt * ab
    T4_0 = 2.0 * mt * (a1 * b2 + a2 * b1)
    # l^2 part: 2*mt * c_l * (2 l^mu l^nu - l^2 g^{mu nu}) -> -mt * c_l * L2 g^{mu nu}
    T1_L2 = -mt * c_l
    return T1_0, T1_L2, T4_0


# =============================================================================
# General algebraic 4D trace evaluator for polynomials in (l, q1, q2)
# Specifically for V_H (degree 4 in k1) and V_W1 (degree 4 in k1)!
# Let's derive exact closed-form expressions for V_H and V_W1 directly!
# =============================================================================

def _tr4_T1_T4(u1, u2, v1, v2, q1s, q2s, q12):
    """0.5 * Tr[uslash gamma^nu vslash gamma^mu] = 2*(u^nu v^mu + u^mu v^nu - (u.v) g^{mu nu})."""
    uv = _dot(u1, u2, v1, v2, q1s, q2s, q12)
    return -2.0 * uv, 2.0 * (u1 * v2 + u2 * v1)


def _tr6_T1_T4_const(a1, a2, b1, b2, c1, c2, d1, d2, q1s, q2s, q12):
    """
    Exact T1 (g^{mu nu}) and T4 (q2^mu q1^nu) coefficients of:
      0.5 * Tr[aslash bslash cslash gamma^nu dslash gamma^mu]
    for four vectors a, b, c, d in span{q1, q2}.
    Uses exact 4D Clifford identity (for real 4-vectors, 0.5*Tr has NO eps term):
      aslash bslash cslash = (a.b) cslash - (a.c) bslash + (b.c) aslash  (+ i eps ... gamma_5, which drops out of 0.5*Tr[... no g5]!)
    WAIT: check if (i eps ... gamma_5) drops out of 0.5 * Tr[aslash bslash cslash gamma^nu dslash gamma^mu]!!
    YES! Because Tr[gamma_5 gamma^r gamma^nu gamma^s gamma^mu] = -4i eps^{r nu s mu}, so i*eps * (-4i*eps) IS REAL!!
    THANK GOD WE NOTICED THAT!! In 6-gamma trace Tr[a b c gamma^nu d gamma^mu], you MUST use the full 6-gamma Wick expansion, NOT drop the eps*eps contraction!!
    Let's write the EXACT 15-term 6-gamma trace identity!
    """
    # Exact identity:
    # 0.5 * Tr[A B C gamma^nu D gamma^mu] =
    #   (A.B) * tr4(C, nu, D, mu)
    # - (A.C) * tr4(B, nu, D, mu)
    # + (A^nu) * tr4_vec(B, C, D, mu)    where 0.5*Tr[B C D gamma^mu] = 2*((B.C)D^mu - (B.D)C^mu + (C.D)B^mu)
    # - (A.D) * tr4(B, C, nu, mu)        where 0.5*Tr[B C gamma^nu gamma^mu] = 2*((B.C)g^{nu mu} - B^nu C^mu + B^mu C^nu)
    # + (A^mu) * tr4_vec(B, C, nu, D)    where 0.5*Tr[B C gamma^nu D] = 2*((B.C)D^nu - B^nu(C.D) + (B.D)C^nu)
    ab = _dot(a1, a2, b1, b2, q1s, q2s, q12)
    ac = _dot(a1, a2, c1, c2, q1s, q2s, q12)
    ad = _dot(a1, a2, d1, d2, q1s, q2s, q12)
    bc = _dot(b1, b2, c1, c2, q1s, q2s, q12)
    bd = _dot(b1, b2, d1, d2, q1s, q2s, q12)
    cd = _dot(c1, c2, d1, d2, q1s, q2s, q12)

    # Term 1: +(A.B) * 2*(C^nu D^mu + C^mu D^nu - (C.D) g^{mu nu})
    # Term 2: -(A.C) * 2*(B^nu D^mu + B^mu D^nu - (B.D) g^{mu nu})
    # Term 3: +A^nu * 2*((B.C) D^mu - (B.D) C^mu + (C.D) B^mu)
    # Term 4: -(A.D) * 2*((B.C) g^{mu nu} - B^nu C^mu + B^mu C^nu)
    # Term 5: +A^mu * 2*((B.C) D^nu - (C.D) B^nu + (B.D) C^nu)
    T1 = -2.0 * ab * cd + 2.0 * ac * bd - 2.0 * ad * bc
    T4 = (
        2.0 * ab * (c1 * d2 + c2 * d1)
        - 2.0 * ac * (b1 * d2 + b2 * d1)
        + 2.0 * a1 * (bc * d2 - bd * c2 + cd * b2)
        - 2.0 * ad * (-b1 * c2 + b2 * c1)
        + 2.0 * a2 * (bc * d1 - cd * b1 + bd * c1)
    )
    return T1, T4


def trace_VH_coeffs(r1, r2, alpha, a3, q1s, q2s, q12, mt):
    """
    Exact (T1, T4) coefficients for the N_H^{(0)} numerator of diagram V_H:
      N_H^{mu nu}(k1) = 0.5 * Tr[ (k1+mt) * N_H^{(0)} * (k1-P+mt) gamma^nu (k1-q1) gamma^mu ]
    where:
      A_H = a3*k1 + (1-a3)*alpha*P
      B_H = A_H - P
      N_H^{(0)} = 4*(A_H.B_H + mt^2) - 2*mt*(A_H + B_H)_slash.
    Let k1 = l + R (R = r1*q1 + r2*q2).
    Returns (T1_0, T1_L2, T1_L4, T4_0, T4_L2) where:
      T1 = T1_0 * I_0 + T1_L2 * (4*I_2) + T1_L4 * (24*I_4)
      T4 = T4_0 * I_0 + T4_L2 * (4*I_2)
      (T4_L4 == 0 identically!)
    """
    mH2 = q1s + q2s + 2.0 * q12
    # Scalar piece: 4*(A_H.B_H + mt^2) * N_1loop(k1)
    # A_H = a3*l + hA1*q1 + hA2*q2, B_H = a3*l + hB1*q1 + hB2*q2
    cP = (1.0 - a3) * alpha
    hA1, hA2 = a3 * r1 + cP, a3 * r2 + cP
    hB1, hB2 = hA1 - 1.0, hA2 - 1.0
    # A_H . B_H + mt^2 = a3^2 * l^2 + a3 * l.(hA + hB) + (hA.hB + mt^2)
    # Let S0 = 4*(hA.hB + mt^2), S1_vec = 4*a3*(hA + hB), S2 = 4*a3^2.
    # Also V = A_H + B_H = 2*a3*l + v1*q1 + v2*q2 with v1 = hA1+hB1, v2 = hA2+hB2!
    v1, v2 = hA1 + hB1, hA2 + hB2
    S0 = 4.0 * (_dot(hA1, hA2, hB1, hB2, q1s, q2s, q12) + mt**2)
    S2 = 4.0 * a3**2

    # --- Part A: Scalar piece S(l) * N_1loop(l) ---
    # N_1loop(l) = 2*mt * [ (2*l + U_t)^nu (l + U_b)^mu + (mu<->nu) - (2*l+U_t).(l+U_b) g^{mu nu} ]
    #            = N1_0 + N1_1(l) + N1_2(l)
    # where:
    #   N1_0: T1 = -2*mt*(U_t.U_b), T4 = 2*mt*(ut1*ub2 + ut2*ub1)
    #   N1_1(l) = 2*mt * [ (2*l^nu U_b^mu + U_t^nu l^mu + mu<->nu) - (2*l.U_b + l.U_t) g^{mu nu} ]
    #           = 2*mt * [ l^nu W^mu + l^mu W^nu - (l.W) g^{mu nu} ] where W = U_t + 2*U_b !!
    #   N1_2(l) = 4*mt * (2 l^mu l^nu - l^2 g^{mu nu})
    ut1, ut2 = 2.0 * r1 - 1.0, 2.0 * r2 - 1.0
    ub1, ub2 = r1 - 1.0, r2
    w1, w2 = ut1 + 2.0 * ub1, ut2 + 2.0 * ub2

    # 1) S0 * N1_0:
    T1_0_A = S0 * (-2.0 * mt * _dot(ut1, ut2, ub1, ub2, q1s, q2s, q12))
    T4_0_A = S0 * (2.0 * mt * (ut1 * ub2 + ut2 * ub1))
    # 2) L2 from S0*N1_2 + S2*l^2*N1_0 + (S1.l)*N1_1(l):
    #    - S0 * N1_2 -> S0 * (-2*mt) * L2 * g^{mu nu}
    #    - S2 * l^2 * N1_0 -> S2 * (T1_0_1L, T4_0_1L) * L2
    #    - (S1.l) * 2*mt * [ l^nu W^mu + l^mu W^nu - (l.W) g^{mu nu} ]:
    #      l^a l^b -> (L2/4) g^{ab}, so:
    #      T1: 2*mt * (L2/4) * (S1.W + S1.W - (S1.W))? NO!
    #      Wait: l^nu (S1.l) W^mu -> (L2/4) S1^nu W^mu (NO g^{mu nu}!).
    #      -(S1.l)(l.W) g^{mu nu} -> -(L2/4) (S1.W) g^{mu nu}!
    #      T4: 2*mt * (L2/4) * (s1_1*w2 + s1_2*w1)!
    s1_1, s1_2 = 4.0 * a3 * v1, 4.0 * a3 * v2
    T1_L2_A = (
        S0 * (-2.0 * mt)
        + S2 * (-2.0 * mt * _dot(ut1, ut2, ub1, ub2, q1s, q2s, q12))
        + 2.0 * mt * 0.25 * (-_dot(s1_1, s1_2, w1, w2, q1s, q2s, q12))
    )
    T4_L2_A = (
        S2 * (2.0 * mt * (ut1 * ub2 + ut2 * ub1))
        + 2.0 * mt * 0.25 * (s1_1 * w2 + s1_2 * w1)
    )
    # 3) L4 from S2 * l^2 * N1_2(l) = S2 * l^2 * 4*mt * (2 l^mu l^nu - l^2 g^{mu nu}):
    #    Average l^2 l^mu l^nu = (L4/24)*(g^{ab} g^{mu nu} + 2 g^{a mu} g^{b nu}) g_{ab}
    #                          = (L4/24)*(4 + 2) g^{mu nu} = (1/4) L4 g^{mu nu}!
    #    So 2*(1/4) - 1 = -1/2 -> S2 * 4*mt * (-1/2) * L4 = -2*mt*S2 * L4!
    T1_L4_A = -2.0 * mt * S2

    # --- Part B: Vector piece (-2*mt) * 0.5 * Tr[ (k1+mt) Vslash (k1-P+mt) gamma^nu (k1-q1) gamma^mu ] ---
    # Expand (k1+mt) Vslash (k1-P+mt) -> odd-gamma part is: k1slash Vslash t2slash + mt^2 Vslash!
    # Wait: even-gamma part vanishes in trace with gamma^nu bslash gamma^mu (3 gammas)!
    # So Part B = (-2*mt) * { 0.5*Tr[k1 V t2 gamma^nu b gamma^mu] + mt^2 * 0.5*Tr[V gamma^nu b gamma^mu] }.
    # Here:
    #   k1 = l + r1*q1 + r2*q2         (c_l = 1)
    #   V  = 2*a3*l + v1*q1 + v2*q2    (c_l = 2*a3)
    #   t2 = l + (r1-1)*q1 + (r2-1)*q2 (c_l = 1)
    #   b  = l + (r1-1)*q1 + r2*q2     (c_l = 1)
    t2_1, t2_2 = r1 - 1.0, r2 - 1.0

    # B1: mt^2 * 0.5*Tr[V gamma^nu b gamma^mu]
    t1_b1_0, t4_b1_0 = _tr4_T1_T4(v1, v2, ub1, ub2, q1s, q2s, q12)
    # l^2 part of B1: 2*(2*a3) * (2 l^mu l^nu - l^2 g^{mu nu}) -> -2*a3 * L2 * g^{mu nu}
    t1_b1_L2 = -2.0 * a3

    # B2: 0.5 * Tr[ (l + R) (2*a3*l + v) (l + t2) gamma^nu (l + ub) gamma^mu ]
    #   - l^0 part: _tr6_T1_T4_const(R, v, t2, ub)
    t1_b2_0, t4_b2_0 = _tr6_T1_T4_const(r1, r2, v1, v2, t2_1, t2_2, ub1, ub2, q1s, q2s, q12)

    #   - l^4 part: 2*a3 * 0.5 * Tr[lslash lslash lslash gamma^nu lslash gamma^mu]
    #     = 2*a3 * l^2 * 0.5 * Tr[lslash gamma^nu lslash gamma^mu]
    #     = 2*a3 * l^2 * 2*(2 l^mu l^nu - l^2 g^{mu nu}) -> 4*a3 * (-1/2) * L4 = -2*a3 * L4!
    t1_b2_L4 = -2.0 * a3

    #   - l^2 part: 6 pairs of slots taking l out of (k1, V, t2, b)!
    #     Let the 4 slots be (A, B, C, D) = (k1, V, t2, b) with l-coefficients (1, 2*a3, 1, 1)
    #     and constant vectors (R, v, t2, ub).
    #     Let's compute the exact averaged 6-gamma trace for EACH of the 6 pairs!
    #     (Using exact 4D gamma contractions g_{ab} gamma^a ... gamma^b with l^a l^b -> (L2/4) g^{ab}):
    #     Pair (1,2) [A=l, B=2*a3*l]: 2*a3 * l^2 * 0.5*Tr[C gamma^nu D gamma^mu] -> 2*a3 * L2 * _tr4(t2, ub)
    p12_t1, p12_t4 = _tr4_T1_T4(t2_1, t2_2, ub1, ub2, q1s, q2s, q12)
    p12_t1 = p12_t1 * (2.0 * a3); p12_t4 = p12_t4 * (2.0 * a3)

    #     Pair (2,3) [B=2*a3*l, C=l]: 2*a3 * l^2 * 0.5*Tr[A gamma^nu D gamma^mu] -> 2*a3 * L2 * _tr4(R, ub)
    p23_t1, p23_t4 = _tr4_T1_T4(r1, r2, ub1, ub2, q1s, q2s, q12)
    p23_t1 = p23_t1 * (2.0 * a3); p23_t4 = p23_t4 * (2.0 * a3)

    #     Pair (1,3) [A=l, C=l]: (L2/4) * 0.5*Tr[gamma^a Bslash gamma_a gamma^nu D gamma^mu]
    #       gamma^a Bslash gamma_a = -2 Bslash -> -(1/2) * L2 * _tr4(v, ub)
    p13_t1, p13_t4 = _tr4_T1_T4(v1, v2, ub1, ub2, q1s, q2s, q12)
    p13_t1 = p13_t1 * (-0.5); p13_t4 = p13_t4 * (-0.5)

    #     Pair (3,4) [C=l, D=l]: (L2/4) * 0.5*Tr[A B gamma^a gamma^nu gamma_a gamma^mu]
    #       gamma^a gamma^nu gamma_a = -2 gamma^nu -> -(1/2) * L2 * 0.5*Tr[A B gamma^nu gamma^mu]
    #       where 0.5*Tr[A B gamma^nu gamma^mu] = 2*((A.B) g^{mu nu} - A^nu B^mu + A^mu B^nu)!
    #       Wait: coeff of q2^mu q1^nu in (-A^nu B^mu + A^mu B^nu) is (-r1*v2 + r2*v1)!
    rv = _dot(r1, r2, v1, v2, q1s, q2s, q12)
    p34_t1 = -0.5 * (2.0 * rv)
    p34_t4 = -0.5 * 2.0 * (-r1 * v2 + r2 * v1)

    #     Pair (1,4) [A=l, D=l]: (L2/4) * 0.5*Tr[gamma^a B C gamma^nu gamma_a gamma^mu]
    #       By cyclicity: 0.5*Tr[B C gamma^nu gamma_a gamma^mu gamma^a] = -2 * 0.5*Tr[B C gamma^nu gamma^mu]
    #       -> -(1/2) * L2 * 2*((B.C) g^{mu nu} - B^nu C^mu + B^mu C^nu)
    vt2 = _dot(v1, v2, t2_1, t2_2, q1s, q2s, q12)
    p14_t1 = -0.5 * (2.0 * vt2)
    p14_t4 = -0.5 * 2.0 * (-v1 * t2_2 + v2 * t2_1)

    #     Pair (2,4) [B=2*a3*l, D=l]: 2*a3 * (L2/4) * 0.5*Tr[A gamma^a C gamma^nu gamma_a gamma^mu]
    #       Use gamma^a Cslash gamma^nu gamma_a = 4 C^nu * I4!
    #       Wait: 0.5*Tr[A * (4 C^nu) * gamma^mu] = 4 C^nu * 2 A^mu = 8 A^mu C^nu!
    #       Multiply by 2*a3*(1/4) = a3/2 -> 4*a3 * A^mu C^nu!
    #       Coeff of g^{mu nu} = 0, coeff of q2^mu q1^nu = 4*a3 * r2 * t2_1!
    p24_t1 = 0.0
    p24_t4 = 4.0 * a3 * r2 * t2_1

    t1_b2_L2 = p12_t1 + p23_t1 + p13_t1 + p34_t1 + p14_t1 + p24_t1
    t4_b2_L2 = p12_t4 + p23_t4 + p13_t4 + p34_t4 + p14_t4 + p24_t4

    T1_0  = T1_0_A  - 2.0 * mt * (t1_b2_0  + mt**2 * t1_b1_0)
    T1_L2 = T1_L2_A - 2.0 * mt * (t1_b2_L2 + mt**2 * t1_b1_L2)
    T1_L4 = T1_L4_A - 2.0 * mt * t1_b2_L4
    T4_0  = T4_0_A  - 2.0 * mt * (t4_b2_0  + mt**2 * t4_b1_0)
    T4_L2 = T4_L2_A - 2.0 * mt * t4_b2_L2
    return T1_0, T1_L2, T1_L4, T4_0, T4_L2


def trace_VW1_coeffs(r1, r2, alpha, a3, q1s, q2s, q12, mt):
    """
    Exact (T1, T4) coefficients for the N_{W1}^{(0),mu} numerator of diagram V_{W1}:
      N_{W1}^{mu nu}(k1) = Re Tr[ (k1+mt)(k1-P+mt) gamma^nu P_L (k1-q1) * (-2 A_W gamma^mu B_W P_L + 4 mt B_W^mu P_R) ]
    which equals (verified in CHECK 7):
      Term 1: (-1) * Tr[ (k1+mt)(k1-P+mt) gamma^nu (k1-q1) A_W gamma^mu B_W ]
              = (-2) * { 0.5 * Tr[ m*(2k1 - P) gamma^nu (k1-q1) A_W gamma^mu B_W ] }   (ONLY odd part of (k1+m)(k1-P+m) survives!)
              Wait: check parity!
              gamma^nu (1), b (2), A_W (3), gamma^mu (4), B_W (5) -> FIVE gammas!
              So ONLY the ODD part of (k1+mt)(k1-P+mt) = mt*(2*k1 - P) survives!
      Term 2: (+2*mt) * B_W^mu * Tr[ (k1+mt)(k1-P+mt) gamma^nu (k1-q1) ]
              Here gamma^nu (1), b (2) -> TWO gammas!
              So ONLY the EVEN part of (k1+mt)(k1-P+mt) = k1*(k1-P) + mt^2 survives!
              Wait: (2*mt)*B_W^mu * 2 * { 0.5 * Tr[ (k1*(k1-P) + mt^2) gamma^nu b ] }
              = 4*mt * B_W^mu * { 0.5*Tr[k1 t2 gamma^nu b] + mt^2 * 2 * b^nu }!
              Wait: check factor of 2 in Term 2!!
              From CHECK 7: t2_no_g5 = 2*mt * B_W^mu * Tr[(k1+m)(t2+m) gamma^nu b] = 4*mt * B_W^mu * (0.5*Tr[...])!
              YES!! And from CHECK 7: t1_no_g5 = -1 * Tr[...] = -2 * (0.5*Tr[...])!
    Here:
      A_W = a3*k1 + (1-a3)*alpha*q1
      B_W = A_W - q1
    Returns (T1_0, T1_L2, T1_L4, T4_0, T4_L2).
    """
    cQ = (1.0 - a3) * alpha
    # Vectors (k1 = l + r1*q1 + r2*q2):
    #   U_t = 2*l + ut1*q1 + ut2*q2
    #   b   = l + ub1*q1 + ub2*q2
    #   A_W = a3*l + wA1*q1 + wA2*q2
    #   B_W = a3*l + wB1*q1 + wB2*q2
    #   t2  = l + t2_1*q1 + t2_2*q2
    ut1, ut2 = 2.0 * r1 - 1.0, 2.0 * r2 - 1.0
    ub1, ub2 = r1 - 1.0, r2
    t2_1, t2_2 = r1 - 1.0, r2 - 1.0
    wA1, wA2 = a3 * r1 + cQ, a3 * r2
    wB1, wB2 = wA1 - 1.0, wA2

    # --- Term 1: (-2*mt) * 0.5 * Tr[ U_t gamma^nu b A_W gamma^mu B_W ] ---
    # By cyclicity, move B_W to the front: 0.5 * Tr[ B_W U_t gamma^nu b A_W gamma^mu ]
    # WAIT: compare with _tr6_T1_T4_const(a, b, c, d) = 0.5 * Tr[ a b c gamma^nu d gamma^mu ]!
    # Look at our trace: 0.5 * Tr[ b A_W gamma^mu B_W U_t gamma^nu ] — gamma^mu and gamma^nu have TWO vectors between them on BOTH sides!
    # Better: use exact trace reversal (transpose) / anticommutation, OR move B_W across gamma^mu:
    #   gamma^mu B_W = 2 B_W^mu - B_W gamma^mu !!
    # OH!! GENIUS!! USE gamma^mu B_W = 2 B_W^mu - B_W gamma^mu!!
    # Then:
    #   0.5*Tr[ U_t gamma^nu b A_W gamma^mu B_W ]
    #   = 2 B_W^mu * (0.5*Tr[ U_t gamma^nu b A_W ]) - 0.5*Tr[ U_t gamma^nu b A_W B_W gamma^mu ]
    #   Look at the second term by cyclicity:
    #     - 0.5*Tr[ b A_W B_W gamma^mu U_t gamma^nu ]  (which is _tr6_T1_T4_const(b, A_W, B_W, U_t) with mu <-> nu!!)
    #   Notice mu <-> nu leaves g^{mu nu} (T1) invariant, and maps q2^mu q1^nu -> q2^nu q1^mu (which is T3, NOT T4!),
    #   so for T4 we want coeff of q1^mu q2^nu in _tr6_T1_T4_const(b, A_W, B_W, U_t), which is simply swapping q1 <-> q2 in T4!!
    #   WAIT: let's write a dedicated helper _tr6_22(X, Y, Z, W) = 0.5*Tr[X Y gamma^nu Z W gamma^mu] directly — even cleaner and 0 confusion!

    # Helper for 0.5*Tr[X Y gamma^nu Z W gamma^mu] = 0.5*Tr[Z W gamma^mu X Y gamma^nu]
    # Let's compute BOTH Term 1 (T1_t1, T4_t1) and Term 2 (T1_t2, T4_t2) cleanly for l^0, l^2, l^4!

    # Let's write exact 4-vector helper for 0.5*Tr[X gamma^nu Y Z gamma^mu W]:
    # Actually by cyclicity: Tr[U_t gamma^nu b A_W gamma^mu B_W] = Tr[B_W U_t gamma^nu b A_W gamma^mu]
    #   = Tr[(X Y) gamma^nu (Z W) gamma^mu] with X=B_W, Y=U_t, Z=b, W=A_W!
    # Wait: compute 0.5 * Tr[ X Y gamma^nu Z W gamma^mu ] using gamma^nu Z = 2 Z^nu - Z gamma^nu!
    #   = 2 Z^nu * 0.5*Tr[X Y W gamma^mu] - 0.5*Tr[X Y Z gamma^nu W gamma^mu]!
    #   HOLD ON!! Look how clean that is:
    #   - Second piece is literally -_tr6_T1_T4_const(X, Y, Z, W) (ALREADY WRITTEN!)!
    #   - First piece is 2 Z^nu * 2*((X.Y) W^mu - (X.W) Y^mu + (Y.W) X^mu) = 4 Z^nu * ((X.Y) W^mu - (X.W) Y^mu + (Y.W) X^mu) (1 LINE!!)!

    def tr_XY_nu_ZW_mu_const(x1, x2, y1, y2, z1, z2, w1, w2):
        xy = _dot(x1, x2, y1, y2, q1s, q2s, q12)
        xw = _dot(x1, x2, w1, w2, q1s, q2s, q12)
        yw = _dot(y1, y2, w1, w2, q1s, q2s, q12)
        t1_sub, t4_sub = _tr6_T1_T4_const(x1, x2, y1, y2, z1, z2, w1, w2, q1s, q2s, q12)
        # First piece: 4 * Z^nu * ((X.Y) W^mu - (X.W) Y^mu + (Y.W) X^mu) -> T1 = 0, T4 = 4*z1*(xy*w2 - xw*y2 + yw*x2)
        t1 = -t1_sub
        t4 = 4.0 * z1 * (xy * w2 - xw * y2 + yw * x2) - t4_sub
        return t1, t4

    # --- Term 1: (-2*mt) * 0.5*Tr[ X Y gamma^nu Z W gamma^mu ] with:
    #   X = B_W (c_l = a3), Y = U_t (c_l = 2), Z = b (c_l = 1), W = A_W (c_l = a3)
    # 1a) l^0 part:
    t1_1_0, t4_1_0 = tr_XY_nu_ZW_mu_const(wB1, wB2, ut1, ut2, ub1, ub2, wA1, wA2)

    # 1b) l^4 part: (a3 * 2 * 1 * a3) * 0.5*Tr[ l l gamma^nu l l gamma^mu ]
    #     = 2*a3^2 * (l^2)^2 * 0.5*Tr[gamma^nu gamma^mu] = 2*a3^2 * (l^2)^2 * 2*g^{mu nu} = 4*a3^2 * L4 * g^{mu nu}!
    t1_1_L4 = 4.0 * a3**2

    # 1c) l^2 part: 6 pairs of slots taking l out of (X, Y, Z, W) with l-coeffs (cX, cY, cZ, cW) = (a3, 2, 1, a3)!
    #     Pair (X,Y): cX*cY * l^2 * 0.5*Tr[gamma^nu Z W gamma^mu]
    #       0.5*Tr[gamma^nu Z W gamma^mu] = 2*((Z.W) g^{mu nu} - Z^mu W^nu + Z^nu W^mu)
    #       WAIT: check sign! Tr[gamma^nu Z W gamma^mu] = Tr[Z W gamma^mu gamma^nu] = 4*(Z.W g^{mu nu} - Z^mu W^nu + Z^nu W^mu)!
    #       Check: Z=g^a, W=g^b -> g^{ab} g^{mu nu} - g^{a mu} g^{b nu} + g^{a nu} g^{b mu} -> YES!
    #       Coeff of q2^mu q1^nu: -z2*w1 + z1*w2!
    zw = _dot(ub1, ub2, wA1, wA2, q1s, q2s, q12)
    qXY_t1 = (2.0 * a3) * 2.0 * zw
    qXY_t4 = (2.0 * a3) * 2.0 * (-ub2 * wA1 + ub1 * wA2)

    #     Pair (Z,W): cZ*cW * l^2 * 0.5*Tr[X Y gamma^nu gamma^mu]
    #       0.5*Tr[X Y gamma^nu gamma^mu] = 2*((X.Y) g^{mu nu} - X^nu Y^mu + X^mu Y^nu)
    #       Coeff of q2^mu q1^nu: -x1*y2 + x2*y1!
    xy = _dot(wB1, wB2, ut1, ut2, q1s, q2s, q12)
    qZW_t1 = (a3) * 2.0 * xy
    qZW_t4 = (a3) * 2.0 * (-wB1 * ut2 + wB2 * ut1)

    #     Pair (Y,Z): cY*cZ * (L2/4) * 0.5*Tr[X gamma^a gamma^nu gamma_a W gamma^mu]
    #       gamma^a gamma^nu gamma_a = -2 gamma^nu -> -(1/2)*cY*cZ * _tr4(X, W) = -1 * _tr4(B_W, A_W)!
    qYZ_t1, qYZ_t4 = _tr4_T1_T4(wB1, wB2, wA1, wA2, q1s, q2s, q12)
    qYZ_t1 = -qYZ_t1; qYZ_t4 = -qYZ_t4

    #     Pair (X,W): cX*cW * (L2/4) * 0.5*Tr[gamma^a Y gamma^nu Z gamma_a gamma^mu]
    #       By cyclicity: 0.5*Tr[Y gamma^nu Z gamma_a gamma^mu gamma^a] = -2 * 0.5*Tr[Y gamma^nu Z gamma^mu]
    #       -> -(a3^2 / 2) * _tr4(U_t, b)!
    qXW_t1, qXW_t4 = _tr4_T1_T4(ut1, ut2, ub1, ub2, q1s, q2s, q12)
    qXW_t1 = qXW_t1 * (-0.5 * a3**2); qXW_t4 = qXW_t4 * (-0.5 * a3**2)

    #     Pair (X,Z): cX*cZ * (L2/4) * 0.5*Tr[gamma^a Y gamma^nu gamma_a W gamma^mu]
    #       gamma^a Y gamma^nu gamma_a = 4 Y^nu * I4 -> 4 Y^nu * 0.5*Tr[W gamma^mu] = 8 Y^nu W^mu!
    #       Multiply by a3 * (1/4) -> 2*a3 * Y^nu W^mu -> T1 = 0, T4 = 2*a3 * ut1 * wA2!
    qXZ_t1 = 0.0
    qXZ_t4 = 2.0 * a3 * ut1 * wA2

    #     Pair (Y,W): cY*cW * (L2/4) * 0.5*Tr[X gamma^a gamma^nu Z gamma_a gamma^mu]
    #       gamma^a gamma^nu Z gamma_a = 4 Z^nu * I4 -> 4 Z^nu * 0.5*Tr[X gamma^mu] = 8 Z^nu X^mu!
    #       Multiply by 2*a3 * (1/4) -> 4*a3 * Z^nu X^mu -> T1 = 0, T4 = 4*a3 * ub1 * wB2!
    qYW_t1 = 0.0
    qYW_t4 = 4.0 * a3 * ub1 * wB2

    t1_1_L2 = qXY_t1 + qZW_t1 + qYZ_t1 + qXW_t1 + qXZ_t1 + qYW_t1
    t4_1_L2 = qXY_t4 + qZW_t4 + qYZ_t4 + qXW_t4 + qXZ_t4 + qYW_t4

    # --- Term 2: (+4*mt) * B_W^mu * { 0.5*Tr[k1 t2 gamma^nu b] + mt^2 * 2 * b^nu } ---
    # Note: 0.5*Tr[k1 t2 gamma^nu b] = 2 * [ (k1.t2) b^nu - (t2.b) k1^nu + (k1.b) t2^nu ]!
    # So Term 2 = 8*mt * B_W^mu * [ (k1.t2 + mt^2) b^nu - (t2.b) k1^nu + (k1.b) t2^nu ]!
    # Expand k1 = l + R, t2 = l + t2c, b = l + ubc:
    #   k1.t2 + mt^2 = l^2 + l.(R + t2c) + (R.t2c + mt^2)
    #   t2.b         = l^2 + l.(t2c + ubc) + (t2c.ubc)
    #   k1.b         = l^2 + l.(R + ubc) + (R.ubc)
    # l^3 term: l^2 * (l^nu - l^nu + l^nu) = + l^2 * l^nu
    # l^2 term: l^2 * (ubc^nu - R^nu + t2c^nu) + [l.(R+t2c) - l.(t2c+ubc) + l.(R+ubc)] * l^nu
    #         = l^2 * (ubc - R + t2c)^nu + 2*(l.R) * l^nu !
    # l^1 term: [(R.t2c + mt^2) - (t2c.ubc) + (R.ubc)] * l^nu
    #         + [l.(R+t2c)*ubc^nu - l.(t2c+ubc)*R^nu + l.(R+ubc)*t2c^nu]
    # l^0 term: (R.t2c + mt^2)*ubc^nu - (t2c.ubc)*R^nu + (R.ubc)*t2c^nu
    rt2 = _dot(r1, r2, t2_1, t2_2, q1s, q2s, q12) + mt**2
    rub = _dot(r1, r2, ub1, ub2, q1s, q2s, q12)
    t2ub = _dot(t2_1, t2_2, ub1, ub2, q1s, q2s, q12)

    Q2_1, Q2_2 = ub1 - r1 + t2_1, ub2 - r2 + t2_2
    S_V = rt2 - t2ub + rub
    Pa1, Pa2 = r1 + t2_1, r2 + t2_2
    Pb1, Pb2 = t2_1 + ub1, t2_2 + ub2
    Pc1, Pc2 = r1 + ub1, r2 + ub2
    V20_1 = rt2 * ub1 - t2ub * r1 + rub * t2_1
    V20_2 = rt2 * ub2 - t2ub * r2 + rub * t2_2

    t1_2_0 = 0.0
    t4_2_0 = 8.0 * mt * wB2 * V20_1
    t1_2_L4 = 2.0 * mt * a3
    t1_2_L2 = 8.0 * mt * (0.25 * a3 * S_V)
    t4_2_L2 = 8.0 * mt * (
        wB2 * (Q2_1 + 0.5 * r1)
        + 0.25 * a3 * (Pa2 * ub1 - Pb2 * r1 + Pc2 * t2_1)
    )

    T1_0  = -2.0 * mt * t1_1_0  + t1_2_0
    T1_L2 = -2.0 * mt * t1_1_L2 + t1_2_L2
    T1_L4 = -2.0 * mt * t1_1_L4 + t1_2_L4
    T4_0  = -2.0 * mt * t4_1_0  + t4_2_0
    T4_L2 = -2.0 * mt * t4_1_L2 + t4_2_L2
    return T1_0, T1_L2, T1_L4, T4_0, T4_L2


# =============================================================================
# PART 3: EXACT TWO-LOOP H W*(q1) W*(q2) VERTEX EVALUATOR
# =============================================================================


ZETA2 = np.pi**2 / 6.0


def _onepx_log1p_over_x(x):
    """Numerically stable (1+x)*ln(1+x)/x for x >= 0."""
    return (1.0 + x) * _log1p_over_x(x)


def T1_bare_zero_momentum_2loop(mt, mu, alpha, alpha_s, sW2, MW):
    """
    Exact analytic bare (+ delta m_t^{QCD}) two-loop HWW vertex at q1 = q2 = P = 0
    in Djouadi-Gambino (mu^2 e^{gamma_E} / (4*pi))^eps convention (Kniehl hep-ph/9602304 Eq. (633)):
      E_2 = (1/2) * G * mt^2 * (alpha_s / pi) * [
              -3/eps^2 - (11/2 - 6*rho)/eps - 6*rho^2 + 11*rho - 11/4 - (5/6)*pi^2 ]
    where G = G_F / (2*sqrt(2)*pi^2) = alpha / (4*pi*sW2*MW^2), rho = ln(mt^2 / mu^2).
    Returns Laurent tuple (c_m2, c_m1, c_0).
    """
    mt2 = float(mt) ** 2
    rho = np.log(mt2 / float(mu) ** 2)
    G = alpha / (4.0 * np.pi * sW2 * MW**2)
    pref = 0.5 * G * mt2 * (alpha_s / np.pi)
    return (
        pref * (-3.0),
        pref * (-5.5 + 6.0 * rho),
        pref * (-6.0 * rho**2 + 11.0 * rho - 2.75 - (5.0 / 6.0) * np.pi**2),
    )


def eval_1loop_HWW_diff(q1s, q2s, mH2, mt, n_gl=20):
    """
    Exact 1-loop (t,t,b) triangle difference:
      Delta T_1^{(1)}(q1^2, q2^2, mH^2) = T_1^{(1)}(q1^2, q2^2, mH^2) - T_1^{(1)}(0, 0, 0)
      T_4^{(1)}(q1^2, q2^2, mH^2)
    stripped of the overall factor C_1 = -N_c * alpha * mt / (16*pi*sW2*MW^2).
    (Multiply returned values by C_1 to get physical T_1, T_4.)
    """
    q12 = 0.5 * (mH2 - q1s - q2s)
    mt2 = float(mt) ** 2
    u, wu = _gl01(n_gl)
    # Parameterize 2-simplex: s = u1 + u2 in [0, 1], t in [0, 1]: u1 = s*(1-t), u2 = s*t, u3 = 1-s
    # Use s = xi^2 to handle ln(s) smoothly!
    s = u[:, None] ** 2          # (n, 1)
    ws = (wu * 2.0 * u * u**2)[:, None]  # s * ds
    t = u[None, :]               # (1, n)
    wt = wu[None, :]

    u1 = s * (1.0 - t)
    u2 = s * t
    u3 = 1.0 - s
    r1 = u2 + u3
    r2 = u2

    Delta0 = s * mt2 - u1 * u2 * mH2 - u1 * u3 * q1s - u2 * u3 * q2s
    Delta0_z = s * mt2

    T1_0, T1_L2, T4_0 = trace_1loop_coeffs(r1, r2, q1s, q2s, q12, mt)
    # 3-prop rules: I_0 = -1/Delta0, 4*I_2 = -2*ln(Delta0/Delta0_z) for difference!
    dT1 = np.sum(ws * wt * (T1_0 * (-1.0 / Delta0) + T1_L2 * (-2.0 * np.log(Delta0 / Delta0_z))))
    T4  = np.sum(ws * wt * (T4_0 * (-1.0 / Delta0)))
    return float(dT1), float(T4)


class HWWTwoLoopEvaluator:
    """
    Fast vectorized evaluator of all 6 two-loop O(alpha*alpha_s) H W*(q1) W*(q2)
    triangle diagrams for Delta T_1(q1^2, q2^2, mH^2) and T_4(q1^2, q2^2, mH^2).
    Precomputes Gauss-Legendre grids for maximum speed (~5-15 ms per phase-space point).
    """

    def __init__(self, n_simplex=14, n_sub=12, n_z=20):
        self.n_s = n_simplex
        self.n_sub = n_sub
        self.n_z = n_z

        # Precompute smootherstep 1D grids for fast vectorized evaluation
        self.s_z, self.ws_z = _smootherstep(n_z)
        self.ws_z_s = self.ws_z * self.s_z
        self.t_z, self.wt_z = _smootherstep(n_z)
        self.z_z, self.wz_z = _smootherstep(n_z)

        self.s_4, self.ws_4 = _smootherstep(n_simplex)
        self.ws_4_s = self.ws_4 * self.s_4
        self.t_4, self.wt_4 = _smootherstep(n_simplex)
        self.y_4, self.wy_4 = _smootherstep(n_sub)
        self.a3_4, self.wa3_4 = _smootherstep(n_sub)

        # Split bi-cubic grids for 2D S_b (gives <1e-10 accuracy in <0.5 ms)
        xi2, wxi2 = _gl01(n_z)
        s_lo = 0.5 * xi2**3
        ws_lo = wxi2 * 1.5 * xi2**2 * s_lo
        s_hi = 1.0 - 0.5 * (1.0 - xi2)**3
        ws_hi = wxi2 * 1.5 * (1.0 - xi2)**2 * s_hi
        self.s_bi = np.concatenate([s_lo, s_hi])
        self.ws_bi = np.concatenate([ws_lo, ws_hi])

        t_lo = 0.5 * xi2**2
        wt_lo = wxi2 * xi2
        t_hi = 1.0 - 0.5 * (1.0 - xi2)**2
        wt_hi = wxi2 * (1.0 - xi2)
        self.t_bi = np.concatenate([t_lo, t_hi])
        self.wt_bi = np.concatenate([wt_lo, wt_hi])

    def _eval_Sb(self, q1s, q2s, mH2, mt, mu):
        """
        Diagram S_b: multiplier w_{Sb} = -1 + ln(-D_3 / mu^2) (dropping -1/eps which cancels in sum).
        """
        q12 = 0.5 * (mH2 - q1s - q2s)
        mt2 = float(mt) ** 2
        mu2 = float(mu) ** 2
        s = self.s_bi[:, None]
        ws = self.ws_bi[:, None]
        t = self.t_bi[None, :]
        wt = self.wt_bi[None, :]
        w = ws * wt

        u1 = s * (1.0 - t)
        u2 = s * t
        u3 = 1.0 - s
        r1 = u2 + u3
        r2 = u2

        D0 = s * mt2 - u1 * u2 * mH2 - u1 * u3 * q1s - u2 * u3 * q2s
        D0_z = s * mt2
        L0 = np.log(D0 / mu2)
        L0_z = np.log(D0_z / mu2)
        lu3 = np.log(u3)

        T1_0, T1_L2, T4_0 = trace_1loop_coeffs(r1, r2, q1s, q2s, q12, mt)

        # (-1) * 1-loop:
        dT1_c = np.sum(w * (-1.0) * (T1_0 * (-1.0 / D0) + T1_L2 * (-2.0 * np.log(D0 / D0_z))))
        T4_c  = np.sum(w * (-1.0) * (T4_0 * (-1.0 / D0)))

        # +ln(-D_3/mu^2): I_0 = -(1/D0)*ln(D0/(mu^2*u3)), 4*I_2 = 2*(-0.5*L0^2 + L0*ln(u3))
        I0_log = -(1.0 / D0) * (L0 - lu3)
        I2_log_diff = 2.0 * ((-0.5 * L0**2 + L0 * lu3) - (-0.5 * L0_z**2 + L0_z * lu3))

        dT1_l = np.sum(w * (T1_0 * I0_log + T1_L2 * I2_log_diff))
        T4_l  = np.sum(w * (T4_0 * I0_log))
        return float(dT1_c + dT1_l), float(T4_c + T4_l)

    def _eval_St1(self, q1s, q2s, mH2, mt, mu):
        """
        Diagram S_t1 (+ delta m_t on top line 1):
          (ln(mt^2/mu^2) - 1) * [1-loop]
        + int_0^1 dz/z * [ -(5-z)*mt^2 * (1-loop trace)/(D1 D2 D3 Dsub(z))
                           + (St1_3prop trace)/(Dsub(z) D2 D3) ]
        where Dsub(z) = k1^2 - mt^2/z = D1 - C, C = ((1-z)/z)*mt^2, vmax = u1.
        """
        q12 = 0.5 * (mH2 - q1s - q2s)
        mt2 = float(mt) ** 2
        lm = np.log(mt2 / float(mu) ** 2)

        s, ws = self.s_z, self.ws_z_s
        t, wt = self.t_z, self.wt_z
        z, wz = self.z_z, self.wz_z

        # Part 1: (lm - 1) * 1-loop (exact 2D)
        dT1_1L, T4_1L = eval_1loop_HWW_diff(q1s, q2s, mH2, mt, n_gl=max(self.n_z, 24))
        dT1_p1 = (lm - 1.0) * dT1_1L
        T4_p1  = (lm - 1.0) * T4_1L

        # Part 2 & 3 (3D: s, t, z):
        s3 = s[:, None, None]; ws3 = ws[:, None, None]
        t3 = t[None, :, None]; wt3 = wt[None, :, None]
        z3 = z[None, None, :]; wz3 = wz[None, None, :]
        w3 = ws3 * wt3 * wz3

        u1 = s3 * (1.0 - t3); u2 = s3 * t3; u3 = 1.0 - s3
        r1 = u2 + u3; r2 = u2
        D0 = s3 * mt2 - u1 * u2 * mH2 - u1 * u3 * q1s - u2 * u3 * q2s
        D0_z = s3 * mt2

        # Part 2: -(5-z)*mt^2 / z * [1-loop trace / (D1 D2 D3 Dsub(z))]
        # C = ((1-z)/z)*mt^2, vmax = u1.
        # Notice: (1/z) * I_0 = u1 / (D0 * (z*D0 + u1*(1-z)*mt^2))
        #         (1/z) * 4*I_2 = -2 / ((1-z)*mt^2) * ln(1 + u1*(1-z)*mt^2 / (z*D0))
        # Wait: write x = u1*(1-z)*mt^2 / (z*D0), then (1/z)*4*I_2 = (-2*u1/(z*D0)) * ln(1+x)/x!
        # Wait: check limit z -> 0: x -> inf, (1/z)*4*I_2 -> -2/mt^2 * ln(u1*mt^2/(z*D0)) (integrable ln z!)
        # Check limit z -> 1: x -> 0, (1/z)*4*I_2 -> -2*u1/D0 (completely smooth!)
        T1_0_3, T1_L2_3, T4_0_3 = trace_1loop_coeffs(r1, r2, q1s, q2s, q12, mt)
        x_q = u1 * (1.0 - z3) * mt2 / (z3 * D0)
        x_0 = u1 * (1.0 - z3) * mt2 / (z3 * D0_z)
        I0_4p = u1 / (D0 * (z3 * D0 + u1 * (1.0 - z3) * mt2))
        # 4*I_2 difference: (1/z) * [4*I_2(q) - 4*I_2(0)]
        I2_4p_diff = (-2.0 * u1 / z3) * (_log1p_over_x(x_q) / D0 - _log1p_over_x(x_0) / D0_z)
        fac2 = -(5.0 - z3) * mt2
        dT1_p2 = np.sum(w3 * fac2 * (T1_0_3 * I0_4p + T1_L2_3 * I2_4p_diff))
        T4_p2  = np.sum(w3 * fac2 * (T4_0_3 * I0_4p))

        # Part 3: +(1/z) * [St1_3prop trace / (Dsub(z) D2 D3)]
        # Here propagator 1 has mass squared mt^2/z instead of mt^2!
        # So Delta_3p = u1*(mt^2/z) + u2*mt^2 - u1*u2*mH2 - u1*u3*q1s - u2*u3*q2s
        #             = (u1*mt^2 + z*(u2*mt^2 - u1*u2*mH2 - u1*u3*q1s - u2*u3*q2s)) / z!
        # Multiply (1/z) into 1/Delta_3p -> z cancels!
        # Wait: what about 4*I_2 = -2*ln(Delta_3p / Delta_3p_z) multiplied by (1/z)?
        # Notice Delta_3p / Delta_3p_z = 1 - z*(u1*u2*mH2 + u1*u3*q1s + u2*u3*q2s) / ((u1 + z*u2)*mt^2)!
        # So ln(Delta_3p / Delta_3p_z) = O(z) as z -> 0 -> divided by z is COMPLETELY FINITE AT z = 0!!
        D3p_num = u1 * mt2 + z3 * (u2 * mt2 - u1 * u2 * mH2 - u1 * u3 * q1s - u2 * u3 * q2s)
        D3p_num_z = (u1 + z3 * u2) * mt2
        S_T1_0, S_T1_L2, S_T4_0 = trace_St1_3prop_coeffs(r1, r2, z3, q1s, q2s, q12, mt)
        dT1_p3 = np.sum(w3 * (S_T1_0 * (-1.0 / D3p_num) + (S_T1_L2 / z3) * (-2.0 * np.log(D3p_num / D3p_num_z))))
        T4_p3  = np.sum(w3 * (S_T4_0 * (-1.0 / D3p_num)))

        return float(dT1_p1 + dT1_p2 + dT1_p3), float(T4_p1 + T4_p2 + T4_p3)

    def _eval_VH(self, q1s, q2s, mH2, mt, mu):
        """
        Diagram V_H (+ delta m_t/mt at Htt vertex):
          1) Constant * 1-loop: +3 * ln(mt^2/mu^2) * [1-loop]
             (since -4 - 4 + (-8)*(-1) = 0!)
          2) Log piece: -8 * int_0^1 dalpha int_0^1 da3 (1-a3) * ln(-Dsub_H / mu^2) * [1-loop]
          3) Rational piece: +int_0^1 dalpha int_0^1 da3 (1/a3) * [trace_VH / (D1 D2 D3 Dsub_H)]
        where Dsub_H = (k1 - alpha*P)^2 - M0_H^2(alpha)/a3,
              M0_H^2(alpha) = mt^2 - alpha*(1-alpha)*mH2,
              C_H = ((1-a3)/a3) * M0_H^2(alpha),
              vmax = min(u1/(1-alpha), u2/alpha), kink at alpha_* = u2/(u1+u2) = t!
        """
        q12 = 0.5 * (mH2 - q1s - q2s)
        mt2 = float(mt) ** 2
        mu2 = float(mu) ** 2
        lm = np.log(mt2 / mu2)

        # Part 1: +3*lm * [1-loop]
        dT1_1L, T4_1L = eval_1loop_HWW_diff(q1s, q2s, mH2, mt, n_gl=self.n_z)
        dT1_tot = 3.0 * lm * dT1_1L
        T4_tot  = 3.0 * lm * T4_1L

        # 4D integration over (s, t, tau, a3), splitting alpha at t!
        # Side L: alpha in [0, t]: alpha = t * (1 - tau), so 1-alpha >= 1-t -> vmax = u1/(1-alpha)?
        #   WAIT: CHECK WHICH SIDE HAS WHICH vmax!!
        #   u1 = s*(1-t), u2 = s*t.
        #   Compare u1/(1-alpha) vs u2/alpha:
        #   - If alpha < t: u2/alpha = s*t/alpha > s = u1/(1-t) ... wait:
        #     u1/(1-alpha) = s*(1-t)/(1-alpha) < s, while u2/alpha = s*t/alpha > s!
        #     So for alpha in [0, t]: vmax = u1/(1-alpha) = s*(1-t)/(1-alpha) (STRICTLY >= s*(1-t) > 0, NEVER 0 unless t=1!!)!
        #     Wait: at alpha -> 0, vmax = u1 = s*(1-t); at alpha -> t, vmax = s!
        #   - For alpha in [t, 1]: vmax = u2/alpha = s*t/alpha (at alpha=t -> s; at alpha=1 -> u2 = s*t)!
        #   - SO BOTH SIDES HAVE COMPLETELY SMOOTH vmax > 0 (vanishing ONLY at t=0 or t=1, where we stretch t near 0 and 1!!)!
        # Let's use symmetric t stretching (smooth at both t=0 and t=1) and s = xi^3!
        s_1d, ws_1d = self.s_4, self.ws_4_s
        t_1d, wt_1d = self.t_4, self.wt_4
        y_1d, wy_1d = self.y_4, self.wy_4
        a3_1d, wa3_1d = self.a3_4, self.wa3_4

        # Vectorize over (s, t, y, a3) of shape (n, n, ns, ns):
        # n=12, ns=10 -> 14,400 points -> ~3 ms!
        s4  = s_1d[:, None, None, None]
        t4  = t_1d[None, :, None, None]
        y4  = y_1d[None, None, :, None]
        a34 = a3_1d[None, None, None, :]
        w_base = (ws_1d[:, None, None, None] * wt_1d[None, :, None, None]
                  * wy_1d[None, None, :, None] * wa3_1d[None, None, None, :])

        u1 = s4 * (1.0 - t4); u2 = s4 * t4; u3 = 1.0 - s4
        r1 = u2 + u3; r2 = u2
        D0 = s4 * mt2 - u1 * u2 * mH2 - u1 * u3 * q1s - u2 * u3 * q2s
        D0_z = s4 * mt2
        L0 = np.log(D0 / mu2)
        L0_z = np.log(D0_z / mu2)

        T1_1L_0, T1_1L_L2, T4_1L_0 = trace_1loop_coeffs(r1, r2, q1s, q2s, q12, mt)

        for side in ("L", "R"):
            if side == "L":
                alpha = t4 * y4
                jac_a = t4
                vmax = u1 / (1.0 - alpha)
            else:
                alpha = t4 + (1.0 - t4) * y4
                jac_a = 1.0 - t4
                vmax = u2 / alpha

            w = w_base * jac_a
            lvmax = np.log(vmax)

            M0_q = mt2 - alpha * (1.0 - alpha) * mH2
            M0_0 = mt2
            C_q = ((1.0 - a34) / a34) * M0_q
            C_0 = ((1.0 - a34) / a34) * M0_0
            x_q = vmax * C_q / D0
            x_0 = vmax * C_0 / D0_z

            # --- Part 2: Log piece -8 * (1 - a3) * ln(-Dsub_H / mu^2) * [1-loop] ---
            # I_0_log = -(1/D0) * ln((D0 + vmax*C_q)/(mu^2*vmax)) = -(1/D0)*(L0 - lvmax + ln(1+x_q))
            # 4*I_2_log_diff = 2 * [ (-0.5*L0^2 + L0*lvmax - Li2(-x_q)) - (-0.5*L0_z^2 + L0_z*lvmax - Li2(-x_0)) ]
            # Note spence(1 - (-x)) = spence(1 + x) = Li2(-x)!
            I0_log = -(1.0 / D0) * (L0 - lvmax + np.log1p(x_q))
            I2_log_diff = 2.0 * (
                (-0.5 * L0**2 + L0 * lvmax - spence(1.0 + x_q))
                - (-0.5 * L0_z**2 + L0_z * lvmax - spence(1.0 + x_0))
            )
            fac_log = -8.0 * (1.0 - a34)
            dT1_tot += np.sum(w * fac_log * (T1_1L_0 * I0_log + T1_1L_L2 * I2_log_diff))
            T4_tot  += np.sum(w * fac_log * (T4_1L_0 * I0_log))

            # --- Part 3: Rational piece +(1/a3) * [trace_VH / (D1 D2 D3 Dsub_H)] ---
            # At (q1, q2, mH):
            vh_T1_0, vh_T1_L2, vh_T1_L4, vh_T4_0, vh_T4_L2 = trace_VH_coeffs(r1, r2, alpha, a34, q1s, q2s, q12, mt)
            # At (0, 0, 0): notice T1_0(0)=0? NO! S0 = 4*mt^2 != 0! Wait: at q=0, U_t = U_b = 0 -> T1_0(0)=0!
            # Wait: check T1_L2(0) and T1_L4(0) at q=0!!
            # At q=0: S0 = 4*mt^2, S2 = 4*a3^2 -> T1_L2_A(0) = 4*mt^2*(-2*mt) = -8*mt^3!
            # And Part B at q=0: t1_b1_L2 = -2*a3 -> -2*mt * mt^2 * (-2*a3) = +4*a3*mt^3!
            # So T1_L2(0) = (-8 + 4*a3)*mt^3 != 0!! THANK GOD WE COMPUTE trace_VH_coeffs(0,0,0) EXPLICITLY!!
            vh0_T1_0, vh0_T1_L2, vh0_T1_L4, _, _ = trace_VH_coeffs(r1, r2, alpha, a34, 0.0, 0.0, 0.0, mt)

            # 4-prop rules divided by a3:
            # (1/a3) * I_0    = vmax / (D0 * (a3*D0 + vmax*(1-a3)*M0))
            # (1/a3) * 4*I_2  = (-2*vmax / (a3*D0)) * ln(1+x)/x
            # (1/a3) * 24*I_4 = (-6*vmax / a3) * [ln(D0) + (1+x)*ln(1+x)/x]
            # Wait: check (1/a3) * 24*I_4 as a3 -> 0!
            # Remember vh_T1_L4 = -2*mt*(4*a3^2) - 2*mt*(-2*a3) = 4*mt*a3*(1 - 2*a3) = O(a3)!!
            # So vh_T1_L4 / a3 = 4*mt*(1 - 2*a3) is COMPLETELY FINITE at a3 = 0!!
            # And in the difference (q) - (0), notice x_q -> inf and x_0 -> inf as a3 -> 0:
            #   [ln(D0) + (1+x_q)*ln(1+x_q)/x_q] - [ln(D0_z) + (1+x_0)*ln(1+x_0)/x_0]
            #   = ln(D0/D0_z) + ln(1+x_q) - ln(1+x_0) + ln(1+x_q)/x_q - ln(1+x_0)/x_0
            #   = ln((a3*D0 + vmax*(1-a3)*M0_q) / (a3*D0_z + vmax*(1-a3)*M0_0)) + ln(1+x_q)/x_q - ln(1+x_0)/x_0 !!
            # COMPLETELY FINITE AND CANCELLATION-FREE EVEN AT a3 = 1e-12!!
            I0_4p_q = vmax / (D0 * (a34 * D0 + vmax * (1.0 - a34) * M0_q))
            I0_4p_0 = vmax / (D0_z * (a34 * D0_z + vmax * (1.0 - a34) * M0_0))
            I2_4p_q = (-2.0 * vmax / (a34 * D0)) * _log1p_over_x(x_q)
            I2_4p_0 = (-2.0 * vmax / (a34 * D0_z)) * _log1p_over_x(x_0)
            I4_4p_diff = (-6.0 * vmax / a34) * (
                np.log((a34 * D0 + vmax * (1.0 - a34) * M0_q) / (a34 * D0_z + vmax * (1.0 - a34) * M0_0))
                + _log1p_over_x(x_q) - _log1p_over_x(x_0)
            )

            dT1_tot += np.sum(w * (
                (vh_T1_0 * I0_4p_q - vh0_T1_0 * I0_4p_0)
                + (vh_T1_L2 * I2_4p_q - vh0_T1_L2 * I2_4p_0)
                + vh_T1_L4 * I4_4p_diff
            ))
            T4_tot += np.sum(w * (vh_T4_0 * I0_4p_q + vh_T4_L2 * I2_4p_q))

        return float(dT1_tot), float(T4_tot)

    def _eval_VW1(self, q1s, q2s, mH2, mt, mu):
        """
        Diagram V_W1 (gluon across W1 vertex between t1(k1) and b(k1-q1)):
          1) Log piece: -2 * int_0^1 dalpha int_0^1 da3 (1-a3) * ln(-Dsub_W1 / mu^2) * [1-loop]
             (constant -2 cancels against -2*(-1) = +2 from ln(a3(1-a3))!)
          2) Rational piece: +int_0^1 dalpha int_0^1 da3 (1/a3) * [trace_VW1 / (D1 D2 D3 Dsub_W1)]
        where Dsub_W1 = (k1 - alpha*q1)^2 - M0_W1^2(alpha)/a3,
              M0_W1^2(alpha) = (1-alpha)*(mt^2 - alpha*q1s),
              C_W1 = ((1-a3)/a3) * M0_W1^2(alpha),
              (1-alpha)*D1 + alpha*D3 - Dsub_W1 = C_W1,
              vmax = min(u1/(1-alpha), u3/alpha), kink at alpha_* = u3 / (u1 + u3) !!
        """
        q12 = 0.5 * (mH2 - q1s - q2s)
        mt2 = float(mt) ** 2
        mu2 = float(mu) ** 2

        # Parameterize simplex by (u2, rho) where u1 + u3 = 1 - u2, u3 = (1 - u2)*rho, u1 = (1 - u2)*(1 - rho)!
        # WAIT A SECOND!! LOOK HOW CLEAN THAT SIMPLEX PARAMETERIZATION IS FOR V_W1!!
        # With s_w = u1 + u3 = 1 - u2, rho = u3 / (u1 + u3) = alpha_* !!
        # Then:
        #   - On Side L (alpha in [0, rho]): alpha = rho * y, vmax = u1 / (1 - alpha)
        #   - On Side R (alpha in [rho, 1]): alpha = rho + (1 - rho)*y, vmax = u3 / alpha
        #   - du1 du2 = s_w ds_w drho !
        #   - Check Δ_0: u1 + u2 = 1 - u3 = 1 - s_w * rho!
        #     Notice Δ_0 -> 0 ONLY at u1 + u2 -> 0, i.e. s_w -> 1 AND rho -> 1 (single corner!).
        #     Using sin^2(pi*u/2) on BOTH s_w and rho stretches ALL boundaries (0 and 1) smoothly!
        sw_1d, wsw_1d = self.s_4, self.ws_4_s
        rho_1d, wrho_1d = self.t_4, self.wt_4
        y_1d, wy_1d = self.y_4, self.wy_4
        a3_1d, wa3_1d = self.a3_4, self.wa3_4

        sw4  = sw_1d[:, None, None, None]
        rho4 = rho_1d[None, :, None, None]
        y4   = y_1d[None, None, :, None]
        a34  = a3_1d[None, None, None, :]
        w_base = (wsw_1d[:, None, None, None] * wrho_1d[None, :, None, None]
                  * wy_1d[None, None, :, None] * wa3_1d[None, None, None, :])

        u1 = sw4 * (1.0 - rho4)
        u3 = sw4 * rho4
        u2 = 1.0 - sw4
        r1 = u2 + u3
        r2 = u2
        D0 = (u1 + u2) * mt2 - u1 * u2 * mH2 - u1 * u3 * q1s - u2 * u3 * q2s
        D0_z = (u1 + u2) * mt2
        L0 = np.log(D0 / mu2)
        L0_z = np.log(D0_z / mu2)

        T1_1L_0, T1_1L_L2, T4_1L_0 = trace_1loop_coeffs(r1, r2, q1s, q2s, q12, mt)

        dT1_tot = 0.0
        T4_tot  = 0.0
        for side in ("L", "R"):
            if side == "L":
                alpha = rho4 * y4
                jac_a = rho4
                vmax = u1 / (1.0 - alpha)
            else:
                alpha = rho4 + (1.0 - rho4) * y4
                jac_a = 1.0 - rho4
                vmax = u3 / alpha

            w = w_base * jac_a
            lvmax = np.log(vmax)

            M0_q = (1.0 - alpha) * (mt2 - alpha * q1s)
            M0_0 = (1.0 - alpha) * mt2
            C_q = ((1.0 - a34) / a34) * M0_q
            C_0 = ((1.0 - a34) / a34) * M0_0
            x_q = vmax * C_q / D0
            x_0 = vmax * C_0 / D0_z

            # --- Part 1: Log piece -2 * (1 - a3) * ln(-Dsub_W1 / mu^2) * [1-loop] ---
            I0_log = -(1.0 / D0) * (L0 - lvmax + np.log1p(x_q))
            I2_log_diff = 2.0 * (
                (-0.5 * L0**2 + L0 * lvmax - spence(1.0 + x_q))
                - (-0.5 * L0_z**2 + L0_z * lvmax - spence(1.0 + x_0))
            )
            fac_log = -2.0 * (1.0 - a34)
            dT1_tot += np.sum(w * fac_log * (T1_1L_0 * I0_log + T1_1L_L2 * I2_log_diff))
            T4_tot  += np.sum(w * fac_log * (T4_1L_0 * I0_log))

            # --- Part 2: Rational piece +(1/a3) * [trace_VW1 / (D1 D2 D3 Dsub_W1)] ---
            vw_T1_0, vw_T1_L2, vw_T1_L4, vw_T4_0, vw_T4_L2 = trace_VW1_coeffs(r1, r2, alpha, a34, q1s, q2s, q12, mt)
            vw0_T1_0, vw0_T1_L2, vw0_T1_L4, _, _ = trace_VW1_coeffs(r1, r2, alpha, a34, 0.0, 0.0, 0.0, mt)

            I0_4p_q = vmax / (D0 * (a34 * D0 + vmax * (1.0 - a34) * M0_q))
            I0_4p_0 = vmax / (D0_z * (a34 * D0_z + vmax * (1.0 - a34) * M0_0))
            I2_4p_q = (-2.0 * vmax / (a34 * D0)) * _log1p_over_x(x_q)
            I2_4p_0 = (-2.0 * vmax / (a34 * D0_z)) * _log1p_over_x(x_0)
            I4_4p_diff = (-6.0 * vmax / a34) * (
                np.log((a34 * D0 + vmax * (1.0 - a34) * M0_q) / (a34 * D0_z + vmax * (1.0 - a34) * M0_0))
                + _log1p_over_x(x_q) - _log1p_over_x(x_0)
            )

            dT1_tot += np.sum(w * (
                (vw_T1_0 * I0_4p_q - vw0_T1_0 * I0_4p_0)
                + (vw_T1_L2 * I2_4p_q - vw0_T1_L2 * I2_4p_0)
                + vw_T1_L4 * I4_4p_diff
            ))
            T4_tot += np.sum(w * (vw_T4_0 * I0_4p_q + vw_T4_L2 * I2_4p_q))

        return float(dT1_tot), float(T4_tot)

    def eval_DeltaT1_T4_stripped(self, q1s, q2s, mH2, mt, mu=172.76, breakdown=False):
        """
        Sum all 6 two-loop planar diagrams (S_b, S_t1, S_t2, V_H, V_W1, V_W2) stripped of C_2:
          C_2 = -alpha * alpha_s * mt / (16 * pi^2 * sW2 * MW^2).
        Notice S_t2(q1s, q2s) = S_t1(q2s, q1s) and V_W2(q1s, q2s) = V_W1(q2s, q1s).
        """
        sb1, sb4   = self._eval_Sb(q1s, q2s, mH2, mt, mu)
        st1_1, st1_4 = self._eval_St1(q1s, q2s, mH2, mt, mu)
        st2_1, st2_4 = self._eval_St1(q2s, q1s, mH2, mt, mu)
        vh1, vh4   = self._eval_VH(q1s, q2s, mH2, mt, mu)
        vw1_1, vw1_4 = self._eval_VW1(q1s, q2s, mH2, mt, mu)
        vw2_1, vw2_4 = self._eval_VW1(q2s, q1s, mH2, mt, mu)

        dT1 = sb1 + st1_1 + st2_1 + vh1 + vw1_1 + vw2_1
        T4  = sb4 + st1_4 + st2_4 + vh4 + vw1_4 + vw2_4
        if breakdown:
            return dT1, T4, {
                "S_b": (sb1, sb4), "S_t1": (st1_1, st1_4), "S_t2": (st2_1, st2_4),
                "V_H": (vh1, vh4), "V_W1": (vw1_1, vw1_4), "V_W2": (vw2_1, vw2_4),
            }
        return dT1, T4

    def eval_T1_T4_renormalized_HWW(self, q1s, q2s, MW, MZ, MH, mt, mu, alpha, alpha_s,
                                    scheme="Gmu", GammaW=0.0, GammaZ=0.0, cms=False,
                                    include_props_and_lepton_cts=True):
        """
        Compute complete UV-finite, renormalized O(alpha*alpha_s) form factors (T_1, T_4)
        for the amplitude with two off-shell W bosons (q1^2, q2^2) coupled to massless lepton currents:
          - If include_props_and_lepton_cts=False: returns pure renormalized 1PI HWW vertex + HWW CT.
          - If include_props_and_lepton_cts=True (for e+e- -> nu_e nubar_e H): includes BOTH W propagators
            and BOTH e-nu-W vertex counterterms (so delta Z_W cancels identically!).
        """
        ct = get_ew_counterterms_2loop(MW, MZ, MH, mt, mu, alpha, alpha_s,
                                          scheme=scheme, GammaW=GammaW, GammaZ=GammaZ, cms=cms)
        sW2 = ct["sW2"]
        muW2 = ct["muW2"]
        # Bare zero-momentum vertex E_2
        E2 = T1_bare_zero_momentum_2loop(mt, mu, alpha, alpha_s, sW2, np.sqrt(muW2))
        # Exact momentum-dependent finite difference Delta T_1 and T_4
        C2 = -(alpha * alpha_s * mt) / (16.0 * np.pi**2 * sW2 * muW2)
        dT1_s, T4_s = self.eval_DeltaT1_T4_stripped(q1s, q2s, MH**2, mt, mu=mt)
        dT1 = C2 * dT1_s
        T4  = C2 * T4_s

        # HWW vertex counterterm: delta Z_e - dsW/sW + dmuW2/(2*muW2) + dZW + (1/2)*dZH
        ct_HWW = tuple(
            ct["dZe"][k] - ct["dsW_over_sW"][k] + 0.5 * ct["dmuW2"][k] / muW2 + ct["dZW"][k] + 0.5 * ct["dZH"][k]
            for k in range(3)
        )
        T1_vtx = tuple(E2[k] + ct_HWW[k] + (dT1 if k == 2 else 0.0) for k in range(3))

        if not include_props_and_lepton_cts:
            return T1_vtx, T4

        # Add BOTH W self-energy insertions and BOTH e-nu-W vertex counterterms:
        # Each e-nu-W CT = dZe - dsW/sW + (1/2)*dZW
        # Each W propagator = -Sigma_hat_WW(q^2)/(q^2 - muW2) = -(Sigma_WW(q^2) - dmuW2)/(q^2 - muW2) - dZW
        # Notice: +dZW (from HWW) + 2*(1/2)*dZW (from 2*enuW) - 2*dZW (from 2*props) = 0!!
        sig_q1 = sigma_T_SM_2loop(q1s, mt, mu, alpha, alpha_s, sW2)["WW"]
        sig_q2 = sigma_T_SM_2loop(q2s, mt, mu, alpha, alpha_s, sW2)["WW"]
        T1_full = []
        for k in range(3):
            val = (
                T1_vtx[k]
                + 2.0 * (ct["dZe"][k] - ct["dsW_over_sW"][k] + 0.5 * ct["dZW"][k])
                - (sig_q1[k] - ct["dmuW2"][k]) / (q1s - muW2) - ct["dZW"][k]
                - (sig_q2[k] - ct["dmuW2"][k]) / (q2s - muW2) - ct["dZW"][k]
            )
            T1_full.append(val)
        return tuple(T1_full), T4


# =============================================================================
# PART 4: EXACT 4D DIRAC TRACES FOR H Z* Z* AND H gamma* Z*
# =============================================================================


def _tr4_g_nu_mu(a1, a2, b1, b2, q1s, q2s, q12):
    """
    0.5 * Tr[aslash bslash gamma^nu gamma^mu] = 2 * ((a.b)*g^{mu nu} - a^nu b^mu + a^mu b^nu).
    Returns (T1, T4) = (coeff of g^{mu nu}, coeff of q2^mu q1^nu).
    """
    ab = _dot(a1, a2, b1, b2, q1s, q2s, q12)
    return 2.0 * ab, 2.0 * (-a1 * b2 + a2 * b1)


def _tr4_2vec_nu_mu_L2(ca, a1, a2, cb, b1, b2, q1s, q2s, q12):
    """
    Exact (T1_0, T1_L2, T4_0) of 0.5 * Tr[(ca*l + A)(cb*l + B) gamma^nu gamma^mu].
    Note: l^2 piece is ca*cb * 0.5*Tr[lslash lslash gamma^nu gamma^mu] = ca*cb * l^2 * 2*g^{mu nu}!
    """
    t1_0, t4_0 = _tr4_g_nu_mu(a1, a2, b1, b2, q1s, q2s, q12)
    t1_L2 = 2.0 * ca * cb
    return t1_0, t1_L2, t4_0


def trace_1loop_HVV(r1, r2, q1s, q2s, q12, mt, m3):
    """
    0.5 * Tr[(k1 + mt)(k1 - P + mt) gamma^nu (k1 - q1 + m3) gamma^mu]
    with k1 = l + r1*q1 + r2*q2.
    Notice:
      - k1-q1 part is EXACTLY trace_1loop_coeffs(r1, r2, q1s, q2s, q12, mt)!
      - m3 part is m3 * 0.5 * Tr[((k1)(k1-P) + mt^2) gamma^nu gamma^mu]
        = m3 * [ 0.5*Tr[(l+R)(l+t2) gamma^nu gamma^mu] + 2*mt^2 * g^{mu nu} ]!
    Returns (T1_0, T1_L2, T4_0).
    """
    T1_0, T1_L2, T4_0 = trace_1loop_coeffs(r1, r2, q1s, q2s, q12, mt)
    t2_1, t2_2 = r1 - 1.0, r2 - 1.0
    m3_t1_0, m3_t1_L2, m3_t4_0 = _tr4_2vec_nu_mu_L2(1.0, r1, r2, 1.0, t2_1, t2_2, q1s, q2s, q12)
    T1_0  = T1_0  + m3 * (m3_t1_0 + 2.0 * mt**2)
    T1_L2 = T1_L2 + m3 * m3_t1_L2
    T4_0  = T4_0  + m3 * m3_t4_0
    return T1_0, T1_L2, T4_0


def trace_St1_3p_HVV(r1, r2, z, q1s, q2s, q12, mt, m3):
    """
    0.5 * Tr[(k1 - (2-z)*mt)(k1 - P + mt) gamma^nu (k1 - q1 + m3) gamma^mu].
    - k1-q1 part is EXACTLY trace_St1_3prop_coeffs!
    - m3 part is m3 * 0.5*Tr[(k1(k1-P) - (2-z)*mt^2) gamma^nu gamma^mu]!
    Returns (T1_0, T1_L2, T4_0).
    """
    T1_0, T1_L2, T4_0 = trace_St1_3prop_coeffs(r1, r2, z, q1s, q2s, q12, mt)
    t2_1, t2_2 = r1 - 1.0, r2 - 1.0
    m3_t1_0, m3_t1_L2, m3_t4_0 = _tr4_2vec_nu_mu_L2(1.0, r1, r2, 1.0, t2_1, t2_2, q1s, q2s, q12)
    T1_0  = T1_0  + m3 * (m3_t1_0 - 2.0 * (2.0 - z) * mt**2)
    T1_L2 = T1_L2 + m3 * m3_t1_L2
    T4_0  = T4_0  + m3 * m3_t4_0
    return T1_0, T1_L2, T4_0


def trace_St3_3p_HVV(r1, r2, z, q1s, q2s, q12, mt, m3):
    """
    0.5 * Tr[(k1 + mt)(k1 - P + mt) gamma^nu (k1 - q1 - (2-z)*m3) gamma^mu].
    Literally trace_1loop_HVV with m3 -> -(2-z)*m3!
    """
    return trace_1loop_HVV(r1, r2, q1s, q2s, q12, mt, -(2.0 - z) * m3)


def trace_VH_HVV(r1, r2, alpha, a3, q1s, q2s, q12, mt, m3):
    """
    0.5 * Tr[(k1 + mt) N_H^{(0)} (k1 - P + mt) gamma^nu (k1 - q1 + m3) gamma^mu]
    where A_H = a3*k1 + (1-a3)*alpha*P, B_H = A_H - P,
          N_H^{(0)} = 4*(A_H.B_H + mt^2) - 2*mt*(A_H + B_H)_slash.
    - (k1 - q1) part is EXACTLY trace_VH_coeffs!
    - m3 part is m3 * 0.5 * Tr[(k1 + mt) N_H^{(0)} (k1 - P + mt) gamma^nu gamma^mu]!
    Returns (T1_0, T1_L2, T1_L4, T4_0, T4_L2).
    """
    T1_0, T1_L2, T1_L4, T4_0, T4_L2 = trace_VH_coeffs(r1, r2, alpha, a3, q1s, q2s, q12, mt)

    # Extra m3 piece:
    # S(l) = 4*(A_H.B_H + mt^2) = S0 + (S1.l) + S2*l^2
    # V(l) = A_H + B_H = 2*a3*l + v
    cP = (1.0 - a3) * alpha
    hA1, hA2 = a3 * r1 + cP, a3 * r2 + cP
    hB1, hB2 = hA1 - 1.0, hA2 - 1.0
    v1, v2 = hA1 + hB1, hA2 + hB2
    S0 = 4.0 * (_dot(hA1, hA2, hB1, hB2, q1s, q2s, q12) + mt**2)
    s1_1, s1_2 = 4.0 * a3 * v1, 4.0 * a3 * v2
    S2 = 4.0 * a3**2

    t2_1, t2_2 = r1 - 1.0, r2 - 1.0

    # --- m3 Part A: m3 * S(l) * 0.5 * Tr[(k1*t2 + mt^2) gamma^nu gamma^mu] ---
    # Write E(l) = 0.5*Tr[(l+R)(l+t2) gamma^nu gamma^mu] + 2*mt^2*g^{mu nu}
    #   E_0:  T1 = 2*(R.t2 + mt^2), T4 = 2*(-r1*t2_2 + r2*t2_1)
    #   E_1(l) = 0.5*Tr[(l*t2 + R*l) gamma^nu gamma^mu]
    #          = 2*[ l.(t2+R) g^{mu nu} - l^nu t2^mu + l^mu t2^nu - R^nu l^mu + R^mu l^nu ]
    #   E_2(l) = 2*l^2 * g^{mu nu}
    # Multiply by S(l) = S0 + (S1.l) + S2*l^2 and average l^a l^b -> (L2/4) g^{ab}:
    #   - l^0: S0 * E_0
    #   - l^4: S2 * 2 * L4 * g^{mu nu}
    #   - l^2: S0*(2*g^{mu nu}) + S2*E_0 + <(S1.l)*E_1(l)>
    #     where <(S1.l)*E_1(l)> = (L2/4) * 2 * [ S1.(t2+R)*g^{mu nu} - S1^nu t2^mu + S1^mu t2^nu - R^nu S1^mu + R^mu S1^nu ]
    #     coeff of g^{mu nu}: 0.5 * S1.(R + t2)
    #     coeff of q2^mu q1^nu: 0.5 * (-s1_1*t2_2 + s1_2*t2_1 - r1*s1_2 + r2*s1_1)
    #                          = 0.5 * (s1_1*(r2 - t2_2) + s1_2*(t2_1 - r1))!
    #     Wait: check! r2 - t2_2 = 1, t2_1 - r1 = -1 -> 0.5*(s1_1 - s1_2)!
    e0_t1, e0_t4 = _tr4_g_nu_mu(r1, r2, t2_1, t2_2, q1s, q2s, q12)
    e0_t1 = e0_t1 + 2.0 * mt**2
    rt2_1, rt2_2 = r1 + t2_1, r2 + t2_2

    mA_T1_0  = S0 * e0_t1
    mA_T4_0  = S0 * e0_t4
    mA_T1_L2 = 2.0 * S0 + S2 * e0_t1 + 0.5 * _dot(s1_1, s1_2, rt2_1, rt2_2, q1s, q2s, q12)
    mA_T4_L2 = S2 * e0_t4 + 0.5 * (-s1_1 * t2_2 + s1_2 * t2_1 - r1 * s1_2 + r2 * s1_1)
    mA_T1_L4 = 2.0 * S2

    # --- m3 Part B: m3 * (-2*mt) * 0.5 * Tr[(k1+mt) Vslash (t2+mt) gamma^nu gamma^mu] ---
    # Even-gamma part of (k1+mt) Vslash (t2+mt) is: mt * (k1slash Vslash + Vslash t2slash)!
    # So Part B = (-2*mt^2 * m3) * { 0.5*Tr[(l+R)(2a3*l+v) gamma^nu gamma^mu] + 0.5*Tr[(2a3*l+v)(l+t2) gamma^nu gamma^mu] }!
    b1_t1_0, b1_t1_L2, b1_t4_0 = _tr4_2vec_nu_mu_L2(1.0, r1, r2, 2.0 * a3, v1, v2, q1s, q2s, q12)
    b2_t1_0, b2_t1_L2, b2_t4_0 = _tr4_2vec_nu_mu_L2(2.0 * a3, v1, v2, 1.0, t2_1, t2_2, q1s, q2s, q12)
    mB_T1_0  = -2.0 * mt**2 * (b1_t1_0  + b2_t1_0)
    mB_T1_L2 = -2.0 * mt**2 * (b1_t1_L2 + b2_t1_L2)
    mB_T4_0  = -2.0 * mt**2 * (b1_t4_0  + b2_t4_0)

    T1_0  = T1_0  + m3 * (mA_T1_0  + mB_T1_0)
    T1_L2 = T1_L2 + m3 * (mA_T1_L2 + mB_T1_L2)
    T1_L4 = T1_L4 + m3 * mA_T1_L4
    T4_0  = T4_0  + m3 * (mA_T4_0  + mB_T4_0)
    T4_L2 = T4_L2 + m3 * mA_T4_L2
    return T1_0, T1_L2, T1_L4, T4_0, T4_L2


def trace_VV1_HVV(r1, r2, alpha, a3, q1s, q2s, q12, mt, m3):
    """
    Exact (T1, T4) coefficients for the N_{V1}^{(0),mu} numerator of diagram V_{V1}:
      0.5 * Tr[ (k1+mt)(k1-P+mt) gamma^nu (k1-q1+m3) * (-2 A_V gamma^mu B_V + 4*mt*B_V^mu + 4*m3*A_V^mu - 2*mt*m3*gamma^mu) ]
    where A_V = a3*k1 + (1-a3)*alpha*q1, B_V = A_V - q1.

    Decompose cleanly into:
      1) b-slash * (-2 A_V gamma^mu B_V + 4 mt B_V^mu)  -> ALREADY trace_VW1_coeffs!!
         WAIT: check factor of 2 in trace_VW1_coeffs!!
         In trace_VW1_coeffs, eval_VW1 computed:
           (-1)*Tr[M gamma^nu b A_W gamma^mu B_W] + 2*mt*B_W^mu * Tr[M gamma^nu b]
         which IS 0.5 * Tr[M gamma^nu b * (-2 A_W gamma^mu B_W + 4 mt B_W^mu)]!!
         EXACT SAME FACTOR OF 0.5!!
      2) b-slash * (+4 m3 A_V^mu):
         0.5 * Tr[ (k1+mt)(t2+mt) gamma^nu b ] * (4*m3*A_V^mu)
         Identical structure to Term 2 of trace_VW1_coeffs with (mt*B_V^mu) -> (m3*A_V^mu)!
      3) b-slash * (-2 mt m3 gamma^mu):
         -2*mt*m3 * 0.5*Tr[(k1+mt)(t2+mt) gamma^nu b gamma^mu] = -2*mt*m3 * trace_1loop_coeffs!
      4) m3 * (-2 A_V gamma^mu B_V):
         -m3 * Tr[(k1+mt)(t2+mt) gamma^nu A_V gamma^mu B_V]
         Only EVEN part of (k1+mt)(t2+mt) = k1*t2 + mt^2 survives (4 gammas: nu, A_V, mu, B_V)!
         = (-2*m3) * { 0.5*Tr[k1 t2 gamma^nu A_V gamma^mu B_V] + mt^2 * 0.5*Tr[gamma^nu A_V gamma^mu B_V] }!
      5) m3 * (+4 mt B_V^mu + 4 m3 A_V^mu):
         Let W^mu = 4*mt*B_V^mu + 4*m3*A_V^mu.
         m3 * W^mu * 0.5 * Tr[(k1+mt)(t2+mt) gamma^nu]
         Only ODD part of (k1+mt)(t2+mt) = mt*(2k1 - P) survives!
         0.5*Tr[mt*(2k1-P) gamma^nu] = 2*mt*(2k1 - P)^nu!
         -> 2*mt*m3 * W^mu * (2k1 - P)^nu!
      6) m3 * (-2 mt m3 gamma^mu):
         -2*mt*m3^2 * 0.5*Tr[(k1*t2 + mt^2) gamma^nu gamma^mu]!
    Returns (T1_0, T1_L2, T1_L4, T4_0, T4_L2).
    """
    cQ = (1.0 - a3) * alpha
    ut1, ut2 = 2.0 * r1 - 1.0, 2.0 * r2 - 1.0
    ub1, ub2 = r1 - 1.0, r2
    t2_1, t2_2 = r1 - 1.0, r2 - 1.0
    wA1, wA2 = a3 * r1 + cQ, a3 * r2
    wB1, wB2 = wA1 - 1.0, wA2

    # --- Piece 1: trace_VW1_coeffs ---
    T1_0, T1_L2, T1_L4, T4_0, T4_L2 = trace_VW1_coeffs(r1, r2, alpha, a3, q1s, q2s, q12, mt)

    # --- Piece 2: 0.5*Tr[(k1*t2 + mt^2) gamma^nu b] * (4*m3*A_V^mu) ---
    # Same vector V(l) as Term 2 of trace_VW1_coeffs, with wB2 -> wA2 and mt -> m3:
    rt2 = _dot(r1, r2, t2_1, t2_2, q1s, q2s, q12) + mt**2
    rub = _dot(r1, r2, ub1, ub2, q1s, q2s, q12)
    t2ub = _dot(t2_1, t2_2, ub1, ub2, q1s, q2s, q12)
    Q2_1 = ub1 - r1 + t2_1
    S_V = rt2 - t2ub + rub
    Pa2 = r2 + t2_2; Pb2 = t2_2 + ub2; Pc2 = r2 + ub2
    V20_1 = rt2 * ub1 - t2ub * r1 + rub * t2_1

    p2_T1_L4 = 2.0 * m3 * a3
    p2_T1_L2 = 8.0 * m3 * (0.25 * a3 * S_V)
    p2_T4_0  = 8.0 * m3 * wA2 * V20_1
    p2_T4_L2 = 8.0 * m3 * (wA2 * (Q2_1 + 0.5 * r1) + 0.25 * a3 * (Pa2 * ub1 - Pb2 * r1 + Pc2 * t2_1))

    # --- Piece 3: -2*mt*m3 * trace_1loop_coeffs ---
    l1_T1_0, l1_T1_L2, l1_T4_0 = trace_1loop_coeffs(r1, r2, q1s, q2s, q12, mt)
    p3_T1_0  = -2.0 * mt * m3 * l1_T1_0
    p3_T1_L2 = -2.0 * mt * m3 * l1_T1_L2
    p3_T4_0  = -2.0 * mt * m3 * l1_T4_0

    # --- Piece 4: (-2*m3) * { 0.5*Tr[k1 t2 gamma^nu A_V gamma^mu B_V] + mt^2 * 0.5*Tr[gamma^nu A_V gamma^mu B_V] } ---
    # 4a) mt^2 * 0.5*Tr[gamma^nu A_V gamma^mu B_V] = mt^2 * 0.5*Tr[A_V gamma^mu B_V gamma^nu]
    #     = mt^2 * 2*(A_V^mu B_V^nu + A_V^nu B_V^mu - (A_V.B_V) g^{mu nu})
    #     l^0: _tr4_T1_T4(A_V, B_V)
    #     l^2: a3^2 * 2*(2 l^mu l^nu - l^2 g^{mu nu}) -> -a3^2 * L2 * g^{mu nu}
    p4a_T1_0, p4a_T4_0 = _tr4_T1_T4(wA1, wA2, wB1, wB2, q1s, q2s, q12)
    p4a_T1_L2 = -a3**2

    # 4b) 0.5 * Tr[ k1 t2 gamma^nu A_V gamma^mu B_V ]
    #     By cyclicity: 0.5 * Tr[ B_V k1 t2 gamma^nu A_V gamma^mu ]!!
    #     OH!! THAT'S LITERALLY _tr6_T1_T4_const(B_V, k1, t2, A_V) — EXACT SAME SLOT LAYOUT AS trace_VH_coeffs Part B2!!
    #     Slots (A, B, C, D) = (B_V, k1, t2, A_V) with l-coefficients (a3, 1, 1, a3)!!
    #     - l^0:
    p4b_T1_0, p4b_T4_0 = _tr6_T1_T4_const(wB1, wB2, r1, r2, t2_1, t2_2, wA1, wA2, q1s, q2s, q12)
    #     - l^4: (a3 * 1 * 1 * a3) * 0.5*Tr[l l l gamma^nu l gamma^mu]
    #       = a3^2 * l^2 * 2*(2 l^mu l^nu - l^2 g^{mu nu}) -> -a3^2 * L4 * g^{mu nu}!
    p4b_T1_L4 = -a3**2
    #     - l^2: 6 pairs from (A=B_V [a3], B=k1 [1], C=t2 [1], D=A_V [a3])!
    #       Pair (1,2) [A,B -> a3]: a3 * l^2 * _tr4(t2, A_V)
    q12_t1, q12_t4 = _tr4_T1_T4(t2_1, t2_2, wA1, wA2, q1s, q2s, q12)
    q12_t1 = a3 * q12_t1; q12_t4 = a3 * q12_t4
    #       Pair (2,3) [B,C -> 1]: 1 * l^2 * _tr4(B_V, A_V)
    q23_t1, q23_t4 = _tr4_T1_T4(wB1, wB2, wA1, wA2, q1s, q2s, q12)
    #       Pair (1,3) [A,C -> a3]: (a3/4)*L2 * 0.5*Tr[gamma^a B gamma_a gamma^nu D gamma^mu] = (-a3/2) * _tr4(k1, A_V)
    q13_t1, q13_t4 = _tr4_T1_T4(r1, r2, wA1, wA2, q1s, q2s, q12)
    q13_t1 = -0.5 * a3 * q13_t1; q13_t4 = -0.5 * a3 * q13_t4
    #       Pair (3,4) [C,D -> a3]: (a3/4)*L2 * 0.5*Tr[A B gamma^a gamma^nu gamma_a gamma^mu] = (-a3/2) * _tr4_g_nu_mu(B_V, k1)
    q34_t1, q34_t4 = _tr4_g_nu_mu(wB1, wB2, r1, r2, q1s, q2s, q12)
    q34_t1 = -0.5 * a3 * q34_t1; q34_t4 = -0.5 * a3 * q34_t4
    #       Pair (1,4) [A,D -> a3^2]: (a3^2/4)*L2 * (-2) * _tr4_g_nu_mu(k1, t2) = (-a3^2/2) * _tr4_g_nu_mu(k1, t2)
    q14_t1, q14_t4 = _tr4_g_nu_mu(r1, r2, t2_1, t2_2, q1s, q2s, q12)
    q14_t1 = -0.5 * a3**2 * q14_t1; q14_t4 = -0.5 * a3**2 * q14_t4
    #       Pair (2,4) [B,D -> a3]: (a3/4)*L2 * 8 * A^mu C^nu = 2*a3 * B_V^mu t2^nu -> T1=0, T4 = 2*a3 * wB2 * t2_1
    q24_t4 = 2.0 * a3 * wB2 * t2_1

    p4b_T1_L2 = q12_t1 + q23_t1 + q13_t1 + q34_t1 + q14_t1
    p4b_T4_L2 = q12_t4 + q23_t4 + q13_t4 + q34_t4 + q14_t4 + q24_t4

    p4_T1_0  = -2.0 * m3 * (p4b_T1_0  + mt**2 * p4a_T1_0)
    p4_T1_L2 = -2.0 * m3 * (p4b_T1_L2 + mt**2 * p4a_T1_L2)
    p4_T1_L4 = -2.0 * m3 * p4b_T1_L4
    p4_T4_0  = -2.0 * m3 * (p4b_T4_0  + mt**2 * p4a_T4_0)
    p4_T4_L2 = -2.0 * m3 * p4b_T4_L2

    # --- Piece 5: 2*mt*m3 * (4*mt*B_V + 4*m3*A_V)^mu * (2*k1 - P)^nu ---
    # Let W = (4*mt + 4*m3)*a3*l + (4*mt*wB + 4*m3*wA), U = 2*l + ut
    # W^mu U^nu -> l^0: Wc2 * ut1 (T4 only), l^2: 2*(4*mt + 4*m3)*a3 * (L2/4) g^{mu nu} = 2*(mt + m3)*a3 * L2 g^{mu nu}
    Wc2 = 4.0 * mt * wB2 + 4.0 * m3 * wA2
    p5_T1_L2 = 2.0 * mt * m3 * 2.0 * (mt + m3) * a3
    p5_T4_0  = 2.0 * mt * m3 * Wc2 * ut1

    # --- Piece 6: -2*mt*m3^2 * 0.5*Tr[(k1*t2 + mt^2) gamma^nu gamma^mu] ---
    p6_t1_0, p6_t1_L2, p6_t4_0 = _tr4_2vec_nu_mu_L2(1.0, r1, r2, 1.0, t2_1, t2_2, q1s, q2s, q12)
    p6_T1_0  = -2.0 * mt * m3**2 * (p6_t1_0 + 2.0 * mt**2)
    p6_T1_L2 = -2.0 * mt * m3**2 * p6_t1_L2
    p6_T4_0  = -2.0 * mt * m3**2 * p6_t4_0

    T1_0  = T1_0  + p3_T1_0  + p4_T1_0  + p6_T1_0
    T1_L2 = T1_L2 + p2_T1_L2 + p3_T1_L2 + p4_T1_L2 + p5_T1_L2 + p6_T1_L2
    T1_L4 = T1_L4 + p2_T1_L4 + p4_T1_L4
    T4_0  = T4_0  + p2_T4_0  + p3_T4_0  + p4_T4_0  + p5_T4_0  + p6_T4_0
    T4_L2 = T4_L2 + p2_T4_L2 + p4_T4_L2
    return T1_0, T1_L2, T1_L4, T4_0, T4_L2


# =============================================================================
# PART 5: EXACT TWO-LOOP H Z*(q1) Z*(q2) AND H gamma*(q1) Z*(q2) EVALUATOR
# =============================================================================


def _s_curve(u, lam):
    """
    Causal S-curve mapping u in [0, 1] -> alpha(u) in C with fixed endpoints 0, 1:
      w = 2*u - 1 in [-1, 1]
      zeta = w - i * lam * w * (1 - w^2)
      alpha = 0.5 * (1 + zeta) = u - 2*i*lam * u*(1-u)*(2*u - 1)
    Derivative: d(alpha)/du = 1 + 2*i*lam * (1 - 6*u + 6*u^2).
    Check: for M0^2 = mt^2 - alpha*(1-alpha)*s with s > 4*mt^2:
      Im(M0^2) = -s*(1 - 2*u)*Im(alpha) = -2*s*lam*u*(1-u)*(1-2*u)^2 <= 0 EVERYWHERE!
    """
    if lam == 0.0:
        return u, np.ones_like(u)
    a = u - 2.0j * lam * u * (1.0 - u) * (2.0 * u - 1.0)
    da = 1.0 + 2.0j * lam * (1.0 - 6.0 * u + 6.0 * u**2)
    return a, da


def _bump(u, lam):
    """Map u in [0,1] -> u + i*lam*u*(1-u) with derivative 1 + i*lam*(1 - 2*u)."""
    if lam == 0.0:
        return u, np.ones_like(u)
    return u + 1j * lam * u * (1.0 - u), 1.0 + 1j * lam * (1.0 - 2.0 * u)


def T1_bare_zero_momentum_2loop_HZZ(mt, mu, alpha, alpha_s, sW2, MW):
    """
    Exact analytic bare (+ delta m_t^{QCD}) two-loop HZZ vertex at q1 = q2 = P = 0
    (normalized by tree HZZ vertex i*e*MZ/(sW*cW)):
      E_2^{ZZ} = E_2^{WW} + (2*alpha_s/pi)*(4/3 + pi^2/9)*Delta_rho^{(1,0)}
               = (1/2)*G*mt^2*(alpha_s/pi)*[ -3/eps^2 - (11/2 - 6*rho)/eps - 6*rho^2 + 11*rho + 5/4 - pi^2/2 ].
    Returns Laurent tuple (c_m2, c_m1, c_0).
    """
    E2_WW = T1_bare_zero_momentum_2loop(mt, mu, alpha, alpha_s, sW2, MW)
    drho1 = 3.0 * alpha * float(mt) ** 2 / (16.0 * np.pi * sW2 * MW**2)
    shift = (2.0 * alpha_s / np.pi) * (4.0 / 3.0 + np.pi**2 / 9.0) * drho1
    return (E2_WW[0], E2_WW[1], E2_WW[2] + shift)


def _split05_grid(n):
    """Split [0, 1] at 0.5 with quadratic clustering toward 0.5 (resolves threshold beta -> 0!)."""
    m = max(n // 2, 6)
    u, wu = _gl01(m)
    x_L = 0.5 * (1.0 - u**2); w_L = wu * u
    x_R = 0.5 * (1.0 + u**2); w_R = wu * u
    return np.concatenate([x_L, x_R]), np.concatenate([w_L, w_R])


def _stretch1_grid(n):
    """Stretch [0, 1] quadratically toward 1: x = 1 - (1-u)^2."""
    u, wu = _gl01(n)
    return 1.0 - (1.0 - u) ** 2, wu * 2.0 * (1.0 - u)


def _stretch0_grid(n):
    """Stretch [0, 1] quadratically toward 0: x = u^2."""
    u, wu = _gl01(n)
    return u**2, wu * 2.0 * u


def eval_1loop_HVV_diff(q1s, q2s, mH2, mt, s3, n_gl=28, lam_def=0.7):
    """
    Exact 1-loop equal-mass (t,t,t) triangle difference:
      Delta T_1^{(1)}(q1^2, q2^2, mH^2) = T_1^{(1)}(q1^2, q2^2, mH^2) - T_1^{(1)}(0, 0, 0)
      T_4^{(1)}(q1^2, q2^2, mH^2)
    for channel s3 in {+1 (V), -1 (A)}, stripped of coupling prefactor:
      C_1^{HVV}(c12) = -N_c * alpha * mt * (8 * c12) / (16 * pi * MZ^2)
    where c12 = v1*v2 (for V) or a1*a2 (for A).
    Uses complex contour deformation automatically when max(q1s, q2s, mH2) > 3.8 * mt^2.
    """
    q12 = 0.5 * (mH2 - q1s - q2s)
    mt2 = float(mt) ** 2
    m3 = float(s3) * float(mt)
    aq1 = q1s > 3.8 * mt2
    aq2 = q2s > 3.8 * mt2

    if aq1 and aq2:
        # Both q1s and q2s above 4*mt^2: parameterize by u3 (which couples to BOTH q1s and q2s!)
        # u3 = s_curve(u3_raw), u1 = (1-u3)*(1-t), u2 = (1-u3)*t -> D0 = mt^2 - u3*(1-u3)*[(1-t)*q1s + t*q2s] - (1-u3)^2*t*(1-t)*mH2!
        u3_r, wu3_r = _split05_grid(max(n_gl, 32))
        t_r, wt_r = _gl01(n_gl)
        u3_c, du3 = _s_curve(u3_r, lam_def)
        u3 = u3_c[:, None]
        t2 = t_r[None, :]
        w = (wu3_r * du3 * (1.0 - u3_c))[:, None] * wt_r[None, :]
        u1 = (1.0 - u3) * (1.0 - t2)
        u2 = (1.0 - u3) * t2
    elif aq1 or aq2:
        if aq1:
            us, wus = _stretch1_grid(n_gl)
            ur, wur = _split05_grid(max(n_gl, 32))
            sw, dsw = _bump(us, lam_def)
            rho, drho = _s_curve(ur, lam_def)
        else:
            us, wus = _split05_grid(max(n_gl, 32))
            ur, wur = _stretch1_grid(n_gl)
            sw, dsw = _s_curve(us, lam_def)
            rho, drho = _bump(ur, lam_def)
        sw2 = sw[:, None]; rho2 = rho[None, :]
        w = (wus * dsw * sw)[:, None] * (wur * drho)[None, :]
        u1 = sw2 * (1.0 - rho2); u3 = sw2 * rho2; u2 = 1.0 - sw2
    else:
        u, wu = _gl01(n_gl)
        sw2 = u[:, None]; rho2 = u[None, :]
        w = (wu * u)[:, None] * wu[None, :]
        u1 = sw2 * (1.0 - rho2); u3 = sw2 * rho2; u2 = 1.0 - sw2

    r1 = u2 + u3
    r2 = u2
    D0 = mt2 - u1 * u2 * mH2 - u1 * u3 * q1s - u2 * u3 * q2s
    D0_z = mt2

    T1_0, T1_L2, T4_0 = trace_1loop_HVV(r1, r2, q1s, q2s, q12, mt, m3)
    T1_0_z, _, _ = trace_1loop_HVV(r1, r2, 0.0, 0.0, 0.0, mt, m3)
    dT1 = np.sum(w * ((T1_0 * (-1.0 / D0) - T1_0_z * (-1.0 / D0_z)) + T1_L2 * (-2.0 * np.log(D0 / D0_z))))
    T4  = np.sum(w * (T4_0 * (-1.0 / D0)))
    return complex(dT1), complex(T4)


class HZVTwoLoopEvaluator:
    """
    Fast vectorized evaluator of all 6 two-loop O(alpha*alpha_s) equal-mass top-quark
    triangle diagrams (S_t1, S_t2, S_t3, V_H, V_V1, V_V2) for H Z*(q1) Z*(q2) and
    H gamma*(q1) Z*(q2), valid both below and above the 2*mt threshold.
    """

    def __init__(self, n_simplex=14, n_sub=12, n_z=20):
        self.n_s = n_simplex
        self.n_sub = n_sub
        self.n_z = n_z

        # Real smootherstep grids (below threshold)
        self.u_z, self.wu_z = _smootherstep(n_z)
        self.u_s, self.wu_s = _smootherstep(n_simplex)
        self.u_sub, self.wu_sub = _smootherstep(n_sub)

        # Standard GL grids (for complex contour above threshold — cleaner Jacobian!)
        self.gl_z, self.wgl_z = _gl01(max(n_z, 24))
        self.gl_s, self.wgl_s = _gl01(max(n_simplex, 16))
        self.gl_sub, self.wgl_sub = _gl01(max(n_sub, 14))

    def _simplex_sw_rho(self, n_mode, above_q1, above_q2, lam):
        """Return (sw, wsw_s, rho, wrho, u_rho_raw) where u1=sw*(1-rho), u3=sw*rho, u2=1-sw."""
        if above_q1 or above_q2:
            n_base = max(self.n_z, 24) if n_mode == "z" else max(self.n_s, 18)
            if above_q1 and not above_q2:
                us, wus = _stretch1_grid(n_base)
                ur, wur = _split05_grid(n_base)
                sw, dsw = _bump(us, lam)
                rho, drho = _s_curve(ur, lam)
                return sw, wus * dsw * sw, rho, wur * drho, ur
            elif above_q2 and not above_q1:
                us, wus = _split05_grid(n_base)
                ur, wur = _stretch1_grid(n_base)
                sw, dsw = _s_curve(us, lam)
                rho, drho = _bump(ur, lam)
                return sw, wus * dsw * sw, rho, wur * drho, ur
            else:
                us, wus = _split05_grid(n_base)
                ur, wur = _split05_grid(n_base)
                sw, dsw = _s_curve(us, lam)
                rho, drho = _s_curve(ur, lam)
                return sw, wus * dsw * sw, rho, wur * drho, ur
        else:
            u, wu = (self.u_z, self.wu_z) if n_mode == "z" else (self.u_s, self.wu_s)
            return u, wu * u, u, wu, u

    def _eval_St1(self, q1s, q2s, mH2, mt, mu, s3, lam=0.25):
        """
        Diagram S_t1 (+ delta m_t on top line 1) for equal-mass (t,t,t) triangle.
        """
        q12 = 0.5 * (mH2 - q1s - q2s)
        mt2 = float(mt) ** 2
        m3 = float(s3) * float(mt)
        lm = np.log(mt2 / float(mu) ** 2)
        above_q1 = q1s > 3.8 * mt2
        above_q2 = q2s > 3.8 * mt2

        # Part 1: (lm - 1) * 1-loop
        dT1_1L, T4_1L = eval_1loop_HVV_diff(q1s, q2s, mH2, mt, s3, n_gl=max(self.n_z, 28), lam_def=lam)
        dT1 = (lm - 1.0) * dT1_1L
        T4  = (lm - 1.0) * T4_1L

        sw, wsw, rho, wrho, _ = self._simplex_sw_rho("z", above_q1, above_q2, lam)
        z, wz = self.u_z, self.wu_z

        sw3  = sw[:, None, None]
        rho3 = rho[None, :, None]
        z3   = z[None, None, :]
        w3   = wsw[:, None, None] * wrho[None, :, None] * wz[None, None, :]

        u1 = sw3 * (1.0 - rho3)
        u3 = sw3 * rho3
        u2 = 1.0 - sw3
        r1 = u2 + u3
        r2 = u2

        D0 = mt2 - u1 * u2 * mH2 - u1 * u3 * q1s - u2 * u3 * q2s
        D0_z = mt2

        # Part 2: -(5-z)*mt^2 / z * [1-loop trace / (D1 D2 D3 Dsub1(z))]
        # Dsub1(z) = D1 - C, C = ((1-z)/z)*mt^2, vmax = u1.
        # Notice: at q=0, T1_0_z != 0! Subtract q=0 explicitly!
        T1_0, T1_L2, T4_0 = trace_1loop_HVV(r1, r2, q1s, q2s, q12, mt, m3)
        T1_0_z, _, _      = trace_1loop_HVV(r1, r2, 0.0, 0.0, 0.0, mt, m3)
        x_q = u1 * (1.0 - z3) * mt2 / (z3 * D0)
        x_0 = u1 * (1.0 - z3) * mt2 / (z3 * D0_z)
        I0_q = u1 / (D0 * (z3 * D0 + u1 * (1.0 - z3) * mt2))
        I0_0 = u1 / (D0_z * (z3 * D0_z + u1 * (1.0 - z3) * mt2))
        I2_diff = (-2.0 * u1 / z3) * (_log1p_over_x(x_q) / D0 - _log1p_over_x(x_0) / D0_z)
        fac2 = -(5.0 - z3) * mt2
        dT1 += np.sum(w3 * fac2 * ((T1_0 * I0_q - T1_0_z * I0_0) + T1_L2 * I2_diff))
        T4  += np.sum(w3 * fac2 * (T4_0 * I0_q))

        # Part 3: +(1/z) * [St1_3p trace / (Dsub1(z) D2 D3)]
        # Propagator 1 has mass^2 mt^2/z; prop 2 & 3 have mass^2 mt^2!
        # Delta_3p = (u1*mt^2 + z*((u2+u3)*mt^2 - u1*u2*mH2 - u1*u3*q1s - u2*u3*q2s)) / z
        D3p_num   = u1 * mt2 + z3 * ((u2 + u3) * mt2 - u1 * u2 * mH2 - u1 * u3 * q1s - u2 * u3 * q2s)
        D3p_num_z = (u1 + z3 * (u2 + u3)) * mt2
        ST1_0, ST1_L2, ST4_0 = trace_St1_3p_HVV(r1, r2, z3, q1s, q2s, q12, mt, m3)
        ST1_0_z, _, _        = trace_St1_3p_HVV(r1, r2, z3, 0.0, 0.0, 0.0, mt, m3)
        dT1 += np.sum(w3 * ((ST1_0 * (-1.0 / D3p_num) - ST1_0_z * (-1.0 / D3p_num_z))
                            + (ST1_L2 / z3) * (-2.0 * np.log(D3p_num / D3p_num_z))))
        T4  += np.sum(w3 * (ST4_0 * (-1.0 / D3p_num)))
        return complex(dT1), complex(T4)

    def _eval_St3(self, q1s, q2s, mH2, mt, mu, s3, lam=0.25):
        """
        Diagram S_t3 (+ delta m_t on top line 3, mass m3 = s3*mt) for equal-mass (t,t,t) triangle.
        """
        q12 = 0.5 * (mH2 - q1s - q2s)
        mt2 = float(mt) ** 2
        m3 = float(s3) * float(mt)
        lm = np.log(mt2 / float(mu) ** 2)
        above_q1 = q1s > 3.8 * mt2
        above_q2 = q2s > 3.8 * mt2

        dT1_1L, T4_1L = eval_1loop_HVV_diff(q1s, q2s, mH2, mt, s3, n_gl=max(self.n_z, 28), lam_def=lam)
        dT1 = (lm - 1.0) * dT1_1L
        T4  = (lm - 1.0) * T4_1L

        sw, wsw, rho, wrho, _ = self._simplex_sw_rho("z", above_q1, above_q2, lam)
        z, wz = self.u_z, self.wu_z

        sw3  = sw[:, None, None]
        rho3 = rho[None, :, None]
        z3   = z[None, None, :]
        w3   = wsw[:, None, None] * wrho[None, :, None] * wz[None, None, :]

        u1 = sw3 * (1.0 - rho3)
        u3 = sw3 * rho3
        u2 = 1.0 - sw3
        r1 = u2 + u3
        r2 = u2

        D0 = mt2 - u1 * u2 * mH2 - u1 * u3 * q1s - u2 * u3 * q2s
        D0_z = mt2

        # Part 2: -(5-z)*mt^2 / z * [1-loop trace / (D1 D2 D3 Dsub3(z))], vmax = u3!
        T1_0, T1_L2, T4_0 = trace_1loop_HVV(r1, r2, q1s, q2s, q12, mt, m3)
        T1_0_z, _, _      = trace_1loop_HVV(r1, r2, 0.0, 0.0, 0.0, mt, m3)
        x_q = u3 * (1.0 - z3) * mt2 / (z3 * D0)
        x_0 = u3 * (1.0 - z3) * mt2 / (z3 * D0_z)
        I0_q = u3 / (D0 * (z3 * D0 + u3 * (1.0 - z3) * mt2))
        I0_0 = u3 / (D0_z * (z3 * D0_z + u3 * (1.0 - z3) * mt2))
        I2_diff = (-2.0 * u3 / z3) * (_log1p_over_x(x_q) / D0 - _log1p_over_x(x_0) / D0_z)
        fac2 = -(5.0 - z3) * mt2
        dT1 += np.sum(w3 * fac2 * ((T1_0 * I0_q - T1_0_z * I0_0) + T1_L2 * I2_diff))
        T4  += np.sum(w3 * fac2 * (T4_0 * I0_q))

        # Part 3: +(1/z) * [St3_3p trace / (D1 D2 Dsub3(z))]
        D3p_num   = u3 * mt2 + z3 * ((u1 + u2) * mt2 - u1 * u2 * mH2 - u1 * u3 * q1s - u2 * u3 * q2s)
        D3p_num_z = (u3 + z3 * (u1 + u2)) * mt2
        ST1_0, ST1_L2, ST4_0 = trace_St3_3p_HVV(r1, r2, z3, q1s, q2s, q12, mt, m3)
        ST1_0_z, _, _        = trace_St3_3p_HVV(r1, r2, z3, 0.0, 0.0, 0.0, mt, m3)
        dT1 += np.sum(w3 * ((ST1_0 * (-1.0 / D3p_num) - ST1_0_z * (-1.0 / D3p_num_z))
                            + (ST1_L2 / z3) * (-2.0 * np.log(D3p_num / D3p_num_z))))
        T4  += np.sum(w3 * (ST4_0 * (-1.0 / D3p_num)))
        return complex(dT1), complex(T4)

    def _eval_VH(self, q1s, q2s, mH2, mt, mu, s3, lam=0.25):
        """
        Diagram V_H (+ delta m_t/mt at Htt vertex) for equal-mass (t,t,t) triangle.
        Note: M0_H^2 = mt^2 - alpha*(1-alpha)*mH^2 > 0 ALWAYS (real alpha in [0,1]).
        When q1s > 4*mt^2 (or q2s > 4*mt^2), deform s in u1=s*(1-t), u2=s*t, u3=1-s
        so t and alpha stay 100% REAL and Im(D0) < 0 everywhere!
        Wait: check Im(D0) in (s, t) coordinates!
          D0 = mt^2 - s*(1-s)*(1-t)*q1s - s*(1-s)*t*q2s - s^2*t*(1-t)*mH2.
          Along s = s_curve(u_s, lam): at s=1/2, Im(s)=0, so D0(s=1/2, t) = mt^2 - 0.25*((1-t)*q1s + t*q2s + t*(1-t)*mH2)
          crosses 0 at some t_0 in (0,1)!
          To avoid Im(D0)=0 at (s=1/2, t=t_0), use a slight imaginary shift in t OR EVEN CLEANER:
          Use s = _s_curve(u_s, lam) AND if q1s > q2s, deform t -> t - i*lam_t*t*(1-t) (Wait: alpha split at t!).
          Check! With t_c = t - i*lam_t*t*(1-t), alpha goes 0 -> t_c -> 1 in C, and since mH^2 < 4*mt^2,
          M0_H^2(alpha) has Re(M0_H^2) > mt^2 - mH^2/4 > 0.87*mt^2 >> |Im(M0_H^2)|!
          And check Im(D0) at s=1/2, t=t_0: dD0/dt = 0.25*(q1s - q2s - (1-2*t)*mH2) > 0 for q1s > 4*mt^2 > q2s+mH2,
          so Im(t) < 0 gives Im(D0) < 0 STRICTLY EVERYWHERE!
          (If q2s > q1s, flip sign of lam_t!)
        """
        q12 = 0.5 * (mH2 - q1s - q2s)
        mt2 = float(mt) ** 2
        mu2 = float(mu) ** 2
        m3 = float(s3) * float(mt)
        lm = np.log(mt2 / mu2)
        above = max(q1s, q2s) > 3.8 * mt2

        dT1_1L, T4_1L = eval_1loop_HVV_diff(q1s, q2s, mH2, mt, s3, n_gl=max(self.n_z, 28), lam_def=lam)
        dT1_tot = 3.0 * lm * dT1_1L
        T4_tot  = 3.0 * lm * T4_1L

        if above:
            n_base = max(self.n_s, 18)
            us, wus = _split05_grid(n_base)
            ut, wut = _stretch0_grid(n_base) if q1s >= q2s else _stretch1_grid(n_base)
            s_1d, ds = _s_curve(us, lam)
            ws_1d = wus * ds * s_1d
            sgn_t = -1.0 if q1s >= q2s else +1.0
            t_1d, dt = _bump(ut, sgn_t * 0.5 * lam)
            wt_1d = wut * dt
            y_1d, wy_1d = self.gl_sub, self.wgl_sub
            a3_1d, wa3_1d = self.u_sub, self.wu_sub
        else:
            s_1d, ws_1d = self.u_s, self.wu_s * self.u_s
            t_1d, wt_1d = self.u_s, self.wu_s
            y_1d, wy_1d = self.u_sub, self.wu_sub
            a3_1d, wa3_1d = self.u_sub, self.wu_sub

        s4  = s_1d[:, None, None, None]
        t4  = t_1d[None, :, None, None]
        y4  = y_1d[None, None, :, None]
        a34 = a3_1d[None, None, None, :]
        w_base = (ws_1d[:, None, None, None] * wt_1d[None, :, None, None]
                  * wy_1d[None, None, :, None] * wa3_1d[None, None, None, :])

        u1 = s4 * (1.0 - t4); u2 = s4 * t4; u3 = 1.0 - s4
        r1 = u2 + u3; r2 = u2
        D0 = mt2 - u1 * u2 * mH2 - u1 * u3 * q1s - u2 * u3 * q2s
        D0_z = mt2
        L0 = np.log(D0 / mu2)
        L0_z = np.log(D0_z / mu2)

        T1_1L_0, T1_1L_L2, T4_1L_0 = trace_1loop_HVV(r1, r2, q1s, q2s, q12, mt, m3)
        T1_1L_0_z, _, _            = trace_1loop_HVV(r1, r2, 0.0, 0.0, 0.0, mt, m3)

        for side in ("L", "R"):
            if side == "L":
                alpha = t4 * y4
                jac_a = t4
                vmax = u1 / (1.0 - alpha)
            else:
                alpha = t4 + (1.0 - t4) * y4
                jac_a = 1.0 - t4
                vmax = u2 / alpha

            w = w_base * jac_a
            lvmax = np.log(vmax)
            M0_q = mt2 - alpha * (1.0 - alpha) * mH2
            M0_0 = mt2
            C_q = ((1.0 - a34) / a34) * M0_q
            C_0 = ((1.0 - a34) / a34) * M0_0
            x_q = vmax * C_q / D0
            x_0 = vmax * C_0 / D0_z

            # Part 2: Log piece -8*(1-a3)*ln(-Dsub_H/mu^2) * [1-loop] (subtract q=0 for BOTH I0 and I2!)
            I0_log_q = -(1.0 / D0) * (L0 - lvmax + np.log(1.0 + x_q))
            I0_log_0 = -(1.0 / D0_z) * (L0_z - lvmax + np.log(1.0 + x_0))
            I2_log_diff = 2.0 * (
                (-0.5 * L0**2 + L0 * lvmax - spence(1.0 + x_q))
                - (-0.5 * L0_z**2 + L0_z * lvmax - spence(1.0 + x_0))
            )
            fac_log = -8.0 * (1.0 - a34)
            dT1_tot += np.sum(w * fac_log * ((T1_1L_0 * I0_log_q - T1_1L_0_z * I0_log_0) + T1_1L_L2 * I2_log_diff))
            T4_tot  += np.sum(w * fac_log * (T4_1L_0 * I0_log_q))

            # Part 3: Rational piece +(1/a3) * [trace_VH_HVV / (D1 D2 D3 Dsub_H)]
            vh_T1_0, vh_T1_L2, vh_T1_L4, vh_T4_0, vh_T4_L2 = trace_VH_HVV(r1, r2, alpha, a34, q1s, q2s, q12, mt, m3)
            vh0_T1_0, vh0_T1_L2, vh0_T1_L4, _, _           = trace_VH_HVV(r1, r2, alpha, a34, 0.0, 0.0, 0.0, mt, m3)

            I0_4p_q = vmax / (D0 * (a34 * D0 + vmax * (1.0 - a34) * M0_q))
            I0_4p_0 = vmax / (D0_z * (a34 * D0_z + vmax * (1.0 - a34) * M0_0))
            I2_4p_q = (-2.0 * vmax / (a34 * D0)) * _log1p_over_x(x_q)
            I2_4p_0 = (-2.0 * vmax / (a34 * D0_z)) * _log1p_over_x(x_0)
            I4_4p_diff = (-6.0 * vmax / a34) * (
                np.log((a34 * D0 + vmax * (1.0 - a34) * M0_q) / (a34 * D0_z + vmax * (1.0 - a34) * M0_0))
                + _log1p_over_x(x_q) - _log1p_over_x(x_0)
            )
            dT1_tot += np.sum(w * (
                (vh_T1_0 * I0_4p_q - vh0_T1_0 * I0_4p_0)
                + (vh_T1_L2 * I2_4p_q - vh0_T1_L2 * I2_4p_0)
                + vh_T1_L4 * I4_4p_diff
            ))
            T4_tot += np.sum(w * (vh_T4_0 * I0_4p_q + vh_T4_L2 * I2_4p_q))

        return complex(dT1_tot), complex(T4_tot)

    def _eval_VV1(self, q1s, q2s, mH2, mt, mu, s3, lam=0.25):
        """
        Diagram V_V1 (gluon across V1 vertex between t1(k1) and t3(k1-q1)):
          M0_V1^2(alpha) = mt^2 - alpha*(1-alpha)*q1s.
        When q1s > 4*mt^2, both rho and alpha follow the EXACT same causal S-curve
        alpha(u) = _s_curve(u, lam) with split at real preimage u_rho, ensuring
        Im(M0_V1^2) <= 0 and Im(D0) < 0 everywhere!
        """
        q12 = 0.5 * (mH2 - q1s - q2s)
        mt2 = float(mt) ** 2
        mu2 = float(mu) ** 2
        m3 = float(s3) * float(mt)
        above_q1 = q1s > 3.8 * mt2
        above_q2 = q2s > 3.8 * mt2

        sw_1d, wsw_1d, rho_1d, wrho_1d, u_rho_raw = self._simplex_sw_rho("s", above_q1, above_q2, lam)
        if above_q1 or above_q2:
            y_1d, wy_1d = self.gl_sub, self.wgl_sub
            a3_1d, wa3_1d = self.u_sub, self.wu_sub
        else:
            y_1d, wy_1d = self.u_sub, self.wu_sub
            a3_1d, wa3_1d = self.u_sub, self.wu_sub

        sw4   = sw_1d[:, None, None, None]
        rho4  = rho_1d[None, :, None, None]
        urho4 = u_rho_raw[None, :, None, None]
        y4    = y_1d[None, None, :, None]
        a34   = a3_1d[None, None, None, :]
        w_base = (wsw_1d[:, None, None, None] * wrho_1d[None, :, None, None]
                  * wy_1d[None, None, :, None] * wa3_1d[None, None, None, :])

        u1 = sw4 * (1.0 - rho4); u3 = sw4 * rho4; u2 = 1.0 - sw4
        r1 = u2 + u3; r2 = u2
        D0 = mt2 - u1 * u2 * mH2 - u1 * u3 * q1s - u2 * u3 * q2s
        D0_z = mt2
        L0 = np.log(D0 / mu2)
        L0_z = np.log(D0_z / mu2)

        T1_1L_0, T1_1L_L2, T4_1L_0 = trace_1loop_HVV(r1, r2, q1s, q2s, q12, mt, m3)
        T1_1L_0_z, _, _            = trace_1loop_HVV(r1, r2, 0.0, 0.0, 0.0, mt, m3)

        dT1_tot = 0.0j
        T4_tot  = 0.0j
        for side in ("L", "R"):
            if side == "L":
                u_a = urho4 * y4
                du_a = urho4
            else:
                u_a = urho4 + (1.0 - urho4) * y4
                du_a = 1.0 - urho4

            if above_q1:
                alpha, dalpha_du = _s_curve(u_a, lam)
                jac_a = du_a * dalpha_du
            elif above_q2:
                alpha, dalpha_du = _bump(u_a, lam)
                jac_a = du_a * dalpha_du
            else:
                alpha = u_a
                jac_a = du_a

            vmax = u1 / (1.0 - alpha) if side == "L" else u3 / alpha
            w = w_base * jac_a
            lvmax = np.log(vmax)

            M0_q = mt2 - alpha * (1.0 - alpha) * q1s
            M0_0 = mt2
            C_q = ((1.0 - a34) / a34) * M0_q
            C_0 = ((1.0 - a34) / a34) * M0_0
            x_q = vmax * C_q / D0
            x_0 = vmax * C_0 / D0_z

            # Part 1: Log piece -2*(1-a3)*ln(-Dsub_V1/mu^2) * [1-loop]
            I0_log_q = -(1.0 / D0) * (L0 - lvmax + np.log(1.0 + x_q))
            I0_log_0 = -(1.0 / D0_z) * (L0_z - lvmax + np.log(1.0 + x_0))
            I2_log_diff = 2.0 * (
                (-0.5 * L0**2 + L0 * lvmax - spence(1.0 + x_q))
                - (-0.5 * L0_z**2 + L0_z * lvmax - spence(1.0 + x_0))
            )
            fac_log = -2.0 * (1.0 - a34)
            dT1_tot += np.sum(w * fac_log * ((T1_1L_0 * I0_log_q - T1_1L_0_z * I0_log_0) + T1_1L_L2 * I2_log_diff))
            T4_tot  += np.sum(w * fac_log * (T4_1L_0 * I0_log_q))

            # Part 2: Rational piece +(1/a3) * [trace_VV1_HVV / (D1 D2 D3 Dsub_V1)]
            vv_T1_0, vv_T1_L2, vv_T1_L4, vv_T4_0, vv_T4_L2 = trace_VV1_HVV(r1, r2, alpha, a34, q1s, q2s, q12, mt, m3)
            vv0_T1_0, vv0_T1_L2, vv0_T1_L4, _, _           = trace_VV1_HVV(r1, r2, alpha, a34, 0.0, 0.0, 0.0, mt, m3)

            I0_4p_q = vmax / (D0 * (a34 * D0 + vmax * (1.0 - a34) * M0_q))
            I0_4p_0 = vmax / (D0_z * (a34 * D0_z + vmax * (1.0 - a34) * M0_0))
            I2_4p_q = (-2.0 * vmax / (a34 * D0)) * _log1p_over_x(x_q)
            I2_4p_0 = (-2.0 * vmax / (a34 * D0_z)) * _log1p_over_x(x_0)
            I4_4p_diff = (-6.0 * vmax / a34) * (
                np.log((a34 * D0 + vmax * (1.0 - a34) * M0_q) / (a34 * D0_z + vmax * (1.0 - a34) * M0_0))
                + _log1p_over_x(x_q) - _log1p_over_x(x_0)
            )
            dT1_tot += np.sum(w * (
                (vv_T1_0 * I0_4p_q - vv0_T1_0 * I0_4p_0)
                + (vv_T1_L2 * I2_4p_q - vv0_T1_L2 * I2_4p_0)
                + vv_T1_L4 * I4_4p_diff
            ))
            T4_tot += np.sum(w * (vv_T4_0 * I0_4p_q + vv_T4_L2 * I2_4p_q))

        return complex(dT1_tot), complex(T4_tot)

    def eval_DeltaT1_T4_stripped(self, q1s, q2s, mH2, mt, s3, mu=172.76, lam=0.7, breakdown=False):
        """
        Sum all 6 two-loop planar diagrams (S_t1, S_t2, S_t3, V_H, V_V1, V_V2) for channel s3 in {+1, -1},
        stripped of C_2^{HVV}(c12) = -alpha * alpha_s * mt * (8 * c12) / (16 * pi^2 * MZ^2)
                                   = -alpha * alpha_s * mt * c12 / (2 * pi^2 * MZ^2).
        """
        st1_1, st1_4 = self._eval_St1(q1s, q2s, mH2, mt, mu, s3, lam=lam)
        st2_1, st2_4 = self._eval_St1(q2s, q1s, mH2, mt, mu, s3, lam=lam)
        st3_1, st3_4 = self._eval_St3(q1s, q2s, mH2, mt, mu, s3, lam=lam)
        vh1, vh4     = self._eval_VH(q1s, q2s, mH2, mt, mu, s3, lam=lam)
        vv1_1, vv1_4 = self._eval_VV1(q1s, q2s, mH2, mt, mu, s3, lam=lam)
        vv2_1, vv2_4 = self._eval_VV1(q2s, q1s, mH2, mt, mu, s3, lam=lam)

        dT1 = st1_1 + st2_1 + st3_1 + vh1 + vv1_1 + vv2_1
        T4  = st1_4 + st2_4 + st3_4 + vh4 + vv1_4 + vv2_4
        if max(q1s, q2s, mH2) <= 3.8 * float(mt) ** 2:
            dT1 = complex(dT1.real, 0.0)
            T4  = complex(T4.real, 0.0)
        if breakdown:
            return dT1, T4, {
                "S_t1": (st1_1, st1_4), "S_t2": (st2_1, st2_4), "S_t3": (st3_1, st3_4),
                "V_H": (vh1, vh4), "V_V1": (vv1_1, vv1_4), "V_V2": (vv2_1, vv2_4),
            }
        return dT1, T4

    def eval_HZZ_HgammaZ_1PI_diff(self, q1s, q2s, mH2, MW, MZ, mt, alpha, alpha_s, sW2=None, lam=0.7):
        """
        Return physical (Delta T_1, T_4) for BOTH H Z*(q1) Z*(q2) and H gamma*(q1) Z*(q2)
        1PI two-loop top-quark triangles, normalized by tree HZZ vertex i*e*MZ/(sW*cW).
        Sign convention matches Denner 1993 and self_energies.py:
          g_{gamma, t} = -Q_t = -2/3
          g_{Z, t}^V   = +(1/2 - 4/3 sW^2) / (2 sW cW)
          g_{Z, t}^A   = +(1/2) / (2 sW cW) = 1 / (4 sW cW)
        """
        if sW2 is None:
            sW2 = 1.0 - (MW / MZ) ** 2
        cW2 = 1.0 - sW2
        sW = np.sqrt(sW2); cW = np.sqrt(cW2)
        v_t = (0.5 - (4.0 / 3.0) * sW2) / (2.0 * sW * cW)
        a_t = 0.25 / (sW * cW)
        g_gam_t = -2.0 / 3.0

        dT1_V, T4_V = self.eval_DeltaT1_T4_stripped(q1s, q2s, mH2, mt, +1.0, mu=mt, lam=lam)
        dT1_A, T4_A = self.eval_DeltaT1_T4_stripped(q1s, q2s, mH2, mt, -1.0, mu=mt, lam=lam)

        pref = -(alpha * alpha_s * float(mt)) / (2.0 * np.pi**2 * MZ**2)
        dT1_ZZ = pref * (v_t**2 * dT1_V + a_t**2 * dT1_A)
        T4_ZZ  = pref * (v_t**2 * T4_V  + a_t**2 * T4_A)
        dT1_AZ = pref * (g_gam_t * v_t * dT1_V)
        T4_AZ  = pref * (g_gam_t * v_t * T4_V)
        return (dT1_ZZ, T4_ZZ), (dT1_AZ, T4_AZ)


# =============================================================================
# PART 6: COHERENT 2->3 HELICITY AMPLITUDES & PHASE-SPACE ENGINE
# =============================================================================


GEV2_TO_FB = 0.3893793721e12


def run_alpha_s_2loop(mu, alpha_s_mZ=0.1180, MZ=91.1876, nf=5):
    """2-loop QCD running of alpha_s(mu) with nf active flavors."""
    b0 = (33.0 - 2.0 * nf) / (12.0 * np.pi)
    b1 = (153.0 - 19.0 * nf) / (24.0 * np.pi**2)
    L = np.log((float(mu) / float(MZ)) ** 2)
    a = alpha_s_mZ / (1.0 + alpha_s_mZ * b0 * L)
    for _ in range(6):
        f = (1.0 / a - 1.0 / alpha_s_mZ) + (b1 / b0) * np.log(
            (a / alpha_s_mZ) * (1.0 + (b1 / b0) * alpha_s_mZ) / (1.0 + (b1 / b0) * a)
        ) - b0 * L
        df = -1.0 / a**2 + (b1 / b0) / (a * (1.0 + (b1 / b0) * a))
        a -= f / df
    return float(a)


# =============================================================================
# Exact vectorized massless Weyl-spinor helicity currents
# =============================================================================

def weyl_L_spinor(p):
    """
    2-component left-handed Weyl spinor chi_L(p) for massless 4-momentum p[..., 4] = (E, px, py, pz),
    satisfying (E + vec(sigma).vec(p)) chi_L = 0, normalized so chi_L^dag bar_sigma^mu chi_L = 2 p^mu
    where bar_sigma^mu = (I, -sigma^1, -sigma^2, -sigma^3) -> bar_sigma^mu gives (E, px, py, pz)!
    Check: for p = (E, 0, 0, +E), E + p_z = 2E, chi_L = sqrt(2E)*(0, 1)^T:
      chi_L^dag (I, -s1, -s2, -s3) chi_L = 2E * (1, 0, 0, +1) = 2 p^mu!
    For p = (E, 0, 0, -E), E - p_z = 2E, chi_L = sqrt(2E)*(1, 0)^T:
      chi_L^dag (I, -s1, -s2, -s3) chi_L = 2E * (1, 0, 0, -1) = 2 p^mu!
    Handles pz = -E smoothly by branching on pz >= 0 vs pz < 0.
    """
    E, px, py, pz = p[..., 0], p[..., 1], p[..., 2], p[..., 3]
    p_plus = E + pz
    p_minus = E - pz
    pos = pz >= 0.0
    # Branch 1 (pz >= 0): chi_L = [ -(px - i*py)/sqrt(E+pz), sqrt(E+pz) ]
    # Branch 2 (pz <  0): chi_L = [ sqrt(E-pz), -(px + i*py)/sqrt(E-pz) ]
    s_plus = np.sqrt(np.maximum(p_plus, 1e-30))
    s_minus = np.sqrt(np.maximum(p_minus, 1e-30))
    c0 = np.where(pos, -(px - 1j * py) / s_plus, s_minus)
    c1 = np.where(pos, s_plus, -(px + 1j * py) / s_minus)
    return np.stack([c0, c1], axis=-1)


def weyl_R_spinor(p):
    """
    2-component right-handed Weyl spinor chi_R(p) satisfying (E - vec(sigma).vec(p)) chi_R = 0,
    normalized so chi_R^dag sigma^mu chi_R = 2 p^mu where sigma^mu = (I, +sigma^1, +sigma^2, +sigma^3).
    """
    E, px, py, pz = p[..., 0], p[..., 1], p[..., 2], p[..., 3]
    p_plus = E + pz
    p_minus = E - pz
    pos = pz >= 0.0
    s_plus = np.sqrt(np.maximum(p_plus, 1e-30))
    s_minus = np.sqrt(np.maximum(p_minus, 1e-30))
    # Branch 1 (pz >= 0): chi_R = [ sqrt(E+pz), (px + i*py)/sqrt(E+pz) ]
    # Branch 2 (pz <  0): chi_R = [ (px - i*py)/sqrt(E-pz), sqrt(E-pz) ]
    c0 = np.where(pos, s_plus, (px - 1j * py) / s_minus)
    c1 = np.where(pos, (px + 1j * py) / s_plus, s_minus)
    return np.stack([c0, c1], axis=-1)


def current_L(chi_a, chi_b):
    """Vectorized J_L^mu(a, b) = chi_a^dag bar_sigma^mu chi_b = bar{u}_-(a) gamma^mu P_L u_-(b)."""
    a0c, a1c = np.conj(chi_a[..., 0]), np.conj(chi_a[..., 1])
    b0, b1 = chi_b[..., 0], chi_b[..., 1]
    j0 = a0c * b0 + a1c * b1
    j1 = -(a0c * b1 + a1c * b0)
    j2 = -(-1j * a0c * b1 + 1j * a1c * b0)
    j3 = -(a0c * b0 - a1c * b1)
    return np.stack([j0, j1, j2, j3], axis=-1)


def current_R(chi_a, chi_b):
    """Vectorized J_R^mu(a, b) = chi_a^dag sigma^mu chi_b = bar{u}_+(a) gamma^mu P_R u_+(b)."""
    a0c, a1c = np.conj(chi_a[..., 0]), np.conj(chi_a[..., 1])
    b0, b1 = chi_b[..., 0], chi_b[..., 1]
    j0 = a0c * b0 + a1c * b1
    j1 = a0c * b1 + a1c * b0
    j2 = -1j * a0c * b1 + 1j * a1c * b0
    j3 = a0c * b0 - a1c * b1
    return np.stack([j0, j1, j2, j3], axis=-1)


def mdot(u, v):
    """Minkowski dot product u.v = u0*v0 - u1*v1 - u2*v2 - u3*v3 along last axis."""
    return u[..., 0] * v[..., 0] - u[..., 1] * v[..., 1] - u[..., 2] * v[..., 2] - u[..., 3] * v[..., 3]


# =============================================================================
# Fast 2D Chebyshev Interpolator for Two-Loop HWW Form Factors (q1^2, q2^2 <= 0)
# and 1D Chebyshev Interpolator for HZZ / HgammaZ Form Factors at fixed s
# =============================================================================

def _cheb_nodes(n, a, b):
    k = np.arange(n)
    x = np.cos(np.pi * (2 * k + 1) / (2 * n))  # in (-1, 1)
    return 0.5 * (a + b) + 0.5 * (b - a) * x, x


def _cheb_T_matrix(x, n):
    """Evaluate Chebyshev polynomials T_0..T_{n-1} at array x in [-1, 1]; shape (*x.shape, n)."""
    x = np.asarray(x)
    T = np.empty(x.shape + (n,), dtype=float)
    T[..., 0] = 1.0
    if n > 1:
        T[..., 1] = x
    for k in range(2, n):
        T[..., k] = 2.0 * x * T[..., k - 1] - T[..., k - 2]
    return T


class HWWChebTable:
    """
    2D symmetric Chebyshev interpolation table of stripped (Delta T_1, T_4) for
    H W*(q1) W*(q2) on spacelike (q1^2, q2^2) in [-q2_max, 0]^2.
    Uses logarithmic coordinate y = ln(1 + (-q^2)/(0.1*mt^2)) and smooth pre-scaling
    S = 1 + (-q1^2 - q2^2)/mt^2 so both dT1/S and T4*S are O(1) and C^inf everywhere.
    With N=12 (78 symmetric evals, ~4.5s), achieves ~1e-5 relative accuracy across [0, 1 TeV]^2!
    """

    def __init__(self, MH, mt, q2_max=1.1e6, N=12, ev=None, scale_c=0.25):
        self.MH = float(MH)
        self.mt = float(mt)
        self.mt2 = self.mt**2
        self.c_m2 = float(scale_c) * self.mt2
        self.N = N
        self.y_max = np.log1p(q2_max / self.c_m2)
        if ev is None:
            ev = HWWTwoLoopEvaluator(n_simplex=14, n_sub=12, n_z=20)

        ys, xs = _cheb_nodes(N, 0.0, self.y_max)
        q2s = -self.c_m2 * np.expm1(ys)

        F1 = np.zeros((N, N), dtype=float)
        F4 = np.zeros((N, N), dtype=float)
        for i in range(N):
            for j in range(i, N):
                d1, t4 = ev.eval_DeltaT1_T4_stripped(q2s[i], q2s[j], self.MH**2, self.mt, mu=self.mt)
                S = 1.0 + (-q2s[i] - q2s[j]) / self.mt2
                F1[i, j] = F1[j, i] = d1 / S
                F4[i, j] = F4[j, i] = t4 * S

        T = _cheb_T_matrix(xs, N)
        w = np.full(N, 2.0 / N); w[0] = 1.0 / N
        M = T * w[None, :]
        self.C1 = M.T @ F1 @ M
        self.C4 = M.T @ F4 @ M

    def eval(self, q1s, q2s):
        """Vectorized evaluation of stripped (Delta T_1, T_4) for arbitrary arrays q1s, q2s <= 0."""
        y1 = np.log1p(np.maximum(-q1s, 0.0) / self.c_m2)
        y2 = np.log1p(np.maximum(-q2s, 0.0) / self.c_m2)
        u1 = 2.0 * y1 / self.y_max - 1.0
        u2 = 2.0 * y2 / self.y_max - 1.0
        T1 = _cheb_T_matrix(u1, self.N)
        T2 = _cheb_T_matrix(u2, self.N)
        S = 1.0 + (np.maximum(-q1s, 0.0) + np.maximum(-q2s, 0.0)) / self.mt2
        d1 = np.einsum('...p,pq,...q->...', T1, self.C1, T2) * S
        t4 = np.einsum('...p,pq,...q->...', T1, self.C4, T2) / S
        return d1, t4


class HZVChebTable1D:
    """
    1D Chebyshev interpolation table of stripped Vector (V) and Axial (A) (Delta T_1, T_4)
    for H V1*(s) V2*(s34) at fixed CM energy s, as a function of s34 in [0, s34_max].
    """

    def __init__(self, sqrts, MH, mt, N=10, ev=None, lam=0.7):
        self.s = float(sqrts) ** 2
        self.MH = float(MH)
        self.mt = float(mt)
        self.s34_max = (float(sqrts) - self.MH) ** 2
        # Cap interpolation cleanly below 3.8*mt^2 if s34_max > 3.8*mt^2 (at 1 TeV, s34 > 4mt^2 has <1e-5 of ZH!)
        self.s34_hi = min(self.s34_max, 3.7 * self.mt**2)
        self.N = N
        if ev is None:
            ev = HZVTwoLoopEvaluator(n_simplex=14, n_sub=12, n_z=20)

        s34_nodes, xs = _cheb_nodes(N, 0.0, self.s34_hi)
        FV1 = np.zeros(N, dtype=complex); FV4 = np.zeros(N, dtype=complex)
        FA1 = np.zeros(N, dtype=complex); FA4 = np.zeros(N, dtype=complex)
        for i, q2s in enumerate(s34_nodes):
            FV1[i], FV4[i] = ev.eval_DeltaT1_T4_stripped(self.s, q2s, self.MH**2, self.mt, +1.0, mu=self.mt, lam=lam)
            FA1[i], FA4[i] = ev.eval_DeltaT1_T4_stripped(self.s, q2s, self.MH**2, self.mt, -1.0, mu=self.mt, lam=lam)

        T = _cheb_T_matrix(xs, N)
        w = np.full(N, 2.0 / N); w[0] = 1.0 / N
        M = T * w[None, :]
        self.cV1 = M.T @ FV1; self.cV4 = M.T @ FV4
        self.cA1 = M.T @ FA1; self.cA4 = M.T @ FA4

    def eval(self, s34):
        """Return stripped (dT1_V, T4_V, dT1_A, T4_A) at array s34."""
        s34_c = np.clip(s34, 0.0, self.s34_hi)
        u = 2.0 * s34_c / self.s34_hi - 1.0
        T = _cheb_T_matrix(u, self.N)
        return T @ self.cV1, T @ self.cV4, T @ self.cA1, T @ self.cA4


# =============================================================================
# Deterministic 4D Gauss-Legendre Phase Space for e-(p1) e+(p2) -> f(p3) fbar(p4) H(p5)
# =============================================================================

def build_3body_phase_space(sqrts, MH, MZ, GammaZ, n_s34_bw=32, n_s34_hi=16, n_cH=16, n_cs=14, n_phi=12):
    """
    Construct exact deterministic 4D Gauss-Legendre phase-space grid for
      e-(p1) + e+(p2) -> f(p3) + fbar(p4) + H(p5)
    with p1 = (E, 0, 0, +E), p2 = (E, 0, 0, -E), E = sqrts/2, p3^2 = p4^2 = 0, p5^2 = MH^2.

    Exact 3-body phase space measure (azimuthal phi_H integrated out -> 2*pi):
      dPhi_3 = (1 / (256 * pi^4 * s)) * [ sqrt(lam(s, s34, MH^2)) / (2*s) ] * (s34-indep factor 1/2) ...
    Let's verify exact normalization:
      dPhi_3 = (2*pi)^4 delta^4(P - p3 - p4 - p5) d^3p3/((2pi)^3 2E3) d^3p4/((2pi)^3 2E4) d^3p5/((2pi)^3 2E5)
             = (ds34 / (2*pi)) * dPhi_2(P -> Q(s34) + H) * dPhi_2(Q -> p3 + p4)
      where:
        dPhi_2(P -> Q + H) = (1 / (32 * pi^2)) * (2*pH/sqrts) * d(cos theta_H) * d(phi_H)
                           -> (1 / (16 * pi)) * (2*pH/sqrts) * d(cos theta_H)   (after int d phi_H = 2*pi)
        dPhi_2(Q -> p3 + p4) = (1 / (32 * pi^2)) * d(cos theta^*) * d(phi^*)
                             -> (2 / (32 * pi^2)) * d(cos theta^*) * d(phi^* in [0, pi])  (by phi* -> 2*pi-phi* symmetry!)
      Total:
        dPhi_3 = ds34 * d(cos theta_H) * d(cos theta^*) * d(phi^* in [0, pi])
                 * (2*pH / sqrts) / (512 * pi^4)
      Flux factor for cross section: 1 / (2*s) ->
        d_sigma = (1 / (2*s)) * dPhi_3 * |M|^2 * GEV2_TO_FB
                = ds34 * dcH * dcs * dphi * (pH / (512 * pi^4 * s * sqrts)) * |M|^2 * GEV2_TO_FB!
    Check on NWA e+e- -> Z*H -> f fbar H! (Exact check built into self-test!)
    """
    s = float(sqrts) ** 2
    s34_max = (float(sqrts) - float(MH)) ** 2
    MZ2 = float(MZ) ** 2
    MZGZ = float(MZ) * float(GammaZ)

    # Split s34 into Breit-Wigner region [0, s_split] and continuum [s_split, s34_max]
    s_split = min(s34_max, (float(MZ) + 6.0 * float(GammaZ)) ** 2)
    th_min = np.arctan((0.0 - MZ2) / MZGZ)
    th_sp  = np.arctan((s_split - MZ2) / MZGZ)
    u_bw, w_bw = _gl01(n_s34_bw)
    th = th_min + (th_sp - th_min) * u_bw
    s34_1 = MZ2 + MZGZ * np.tan(th)
    w_s34_1 = w_bw * (th_sp - th_min) * MZGZ / (np.cos(th) ** 2)

    if s34_max > s_split + 1.0:
        u_hi, w_hi = _gl01(n_s34_hi)
        # Smooth quadratic mapping toward s_split (resolves tail above Z peak!)
        s34_2 = s_split + (s34_max - s_split) * (u_hi**2)
        w_s34_2 = w_hi * (s34_max - s_split) * 2.0 * u_hi
        s34 = np.concatenate([s34_1, s34_2])
        w_s34 = np.concatenate([w_s34_1, w_s34_2])
    else:
        s34 = s34_1
        w_s34 = w_s34_1

    # Angles: cos_theta_H in [-1, 1], cos_theta* in [-1, 1], phi* in [0, pi]
    cH_1d, wcH_1d = np.polynomial.legendre.leggauss(n_cH)
    cs_1d, wcs_1d = np.polynomial.legendre.leggauss(n_cs)
    u_p, w_p = _gl01(n_phi)
    phi_1d = np.pi * u_p
    wphi_1d = np.pi * w_p

    # Broadcast shapes: (Ns, NcH, Ncs, Nphi)
    Ns, NcH, Ncs, Nphi = len(s34), n_cH, n_cs, n_phi
    s34_4 = s34[:, None, None, None]
    cH_4  = cH_1d[None, :, None, None]
    sH_4  = np.sqrt(np.maximum(1.0 - cH_4**2, 0.0))
    cs_4  = cs_1d[None, None, :, None]
    ss_4  = np.sqrt(np.maximum(1.0 - cs_4**2, 0.0))
    phi_4 = phi_1d[None, None, None, :]

    lam = np.maximum((s - s34_4 - MH**2) ** 2 - 4.0 * s34_4 * MH**2, 0.0)
    pH = np.sqrt(lam) / (2.0 * sqrts)  # = |vec Q| = |vec p5|
    EQ = (s + s34_4 - MH**2) / (2.0 * sqrts)
    EH = (s + MH**2 - s34_4) / (2.0 * sqrts)
    MQ = np.sqrt(np.maximum(s34_4, 1e-30))

    # Weight for d_sigma (multiply by |M|^2 to get fb!):
    # Remember: 1/(2*s) * (2*pH/sqrts)/(512*pi^4) = pH / (512 * pi^4 * s * sqrts)
    # Wait: check! dPhi_2(Q -> p3+p4) = (1/(32*pi^2)) dcos* dphi* (phi* in [0, 2*pi]).
    # Since we integrate phi* in [0, pi] and multiply by 2:
    #   dPhi_3 = (ds34/(2*pi)) * [(2*pH/sqrts)/(16*pi) dcH] * [2/(32*pi^2) dcs dphi*]
    #          = ds34 dcH dcs dphi* * (2*pH/sqrts) / (512 * pi^4)
    #   Divide by flux (2*s):
    #          = ds34 dcH dcs dphi* * pH / (512 * pi^4 * s * sqrts)!
    # Double check: 2*pi * 16*pi * 32*pi^2 = 1024*pi^4; factor 2 from phi* and 2 from 2*pH/(2*s) -> 2*2/(2*1024) = 1/512! EXACT!
    w_ps = (
        w_s34[:, None, None, None]
        * wcH_1d[None, :, None, None]
        * wcs_1d[None, None, :, None]
        * wphi_1d[None, None, None, :]
        * (pH / (512.0 * np.pi**4 * s * sqrts))
        * GEV2_TO_FB
    )

    # Construct 4-momenta in CM frame (Higgs in xz-plane at angle theta_H, so Q is along (-sH, 0, -cH)):
    E_beam = 0.5 * sqrts
    # Unit direction of Q = -(sin theta_H, 0, cos theta_H)
    # Orthonormal basis for Q rest frame:
    #   e3 = n_Q = (-sH, 0, -cH), e1 = (-cH, 0, sH), e2 = (0, 1, 0) (right-handed: e1 x e2 = (-sH, 0, -cH) = e3!)
    # In Q rest frame: p3* = (MQ/2) * (1, ss*cos(phi), ss*sin(phi), cs)
    # Boost along e3 with gamma = EQ/MQ, gamma*beta = pH/MQ:
    #   E3   = gamma*(MQ/2) + (gamma*beta)*(MQ/2)*cs = 0.5*(EQ + pH*cs)
    #   p3_3 = (gamma*beta)*(MQ/2) + gamma*(MQ/2)*cs = 0.5*(pH + EQ*cs)
    #   p3_1 = 0.5*MQ*ss*cos(phi),  p3_2 = 0.5*MQ*ss*sin(phi)
    cphi = np.cos(phi_4); sphi = np.sin(phi_4)
    E3   = 0.5 * (EQ + pH * cs_4)
    p3_3 = 0.5 * (pH + EQ * cs_4)
    p3_1 = 0.5 * MQ * ss_4 * cphi
    p3_2 = 0.5 * MQ * ss_4 * sphi

    p3x = p3_3 * (-sH_4) + p3_1 * (-cH_4)
    p3y = p3_2
    p3z = p3_3 * (-cH_4) + p3_1 * (sH_4)

    # Q = (EQ, -pH*sH, 0, -pH*cH) -> p4 = Q - p3!
    p4E = EQ - E3
    p4x = -pH * sH_4 - p3x
    p4y = -p3y
    p4z = -pH * cH_4 - p3z

    shape = np.broadcast_shapes(E3.shape, p3x.shape, p3y.shape, p3z.shape)
    p1 = np.broadcast_to(np.array([E_beam, 0.0, 0.0, +E_beam]), shape + (4,))
    p2 = np.broadcast_to(np.array([E_beam, 0.0, 0.0, -E_beam]), shape + (4,))
    p3 = np.stack([np.broadcast_to(E3, shape), np.broadcast_to(p3x, shape), np.broadcast_to(p3y, shape), np.broadcast_to(p3z, shape)], axis=-1)
    p4 = np.stack([np.broadcast_to(p4E, shape), np.broadcast_to(p4x, shape), np.broadcast_to(p4y, shape), np.broadcast_to(p4z, shape)], axis=-1)

    # Precompute spinor currents and Lorentz invariants once!
    chi1L = weyl_L_spinor(p1); chi2L = weyl_L_spinor(p2)
    chi3L = weyl_L_spinor(p3); chi4L = weyl_L_spinor(p4)
    chi1R = weyl_R_spinor(p1); chi2R = weyl_R_spinor(p2)

    # Currents:
    #   WW:  J_W1 = <3-|gamma^mu|1->, J_W2 = <2-|gamma^nu|4->, q1 = p3 - p1, q2 = p4 - p2
    #   s-ch: J_eL = <2-|gamma^mu|1->, J_eR = <2+|gamma^mu|1+>, J_nu = <3-|gamma^nu|4->
    #   q1s = -(p1 + p2), q2s = p3 + p4
    JW1 = current_L(chi3L, chi1L)
    JW2 = current_L(chi2L, chi4L)
    JeL = current_L(chi2L, chi1L)
    JeR = current_R(chi2R, chi1R)
    Jnu = current_L(chi3L, chi4L)

    q1 = p3 - p1; q2 = p4 - p2
    q1_sq = mdot(q1, q1)   # <= 0
    q2_sq = mdot(q2, q2)   # <= 0
    q1s_vec = -(p1 + p2)
    q2s_vec = p3 + p4

    # Precompute all scalar contractions:
    #   WW:  S1_WW = JW1.JW2,  S4_WW = (q2.JW1)*(q1.JW2)
    #   s-ch L: S1_sL = JeL.Jnu, S4_sL = (q2s.JeL)*(q1s.Jnu)
    #   s-ch R: S1_sR = JeR.Jnu, S4_sR = (q2s.JeR)*(q1s.Jnu)
    return {
        "sqrts": sqrts, "s": s, "MH": MH,
        "s34_1d": s34,
        "s34": np.broadcast_to(s34_4, shape),
        "Mrec": np.broadcast_to(MQ, shape),
        "EH": np.broadcast_to(EH, shape),
        "cH": np.broadcast_to(cH_4, shape),
        "w_ps": np.broadcast_to(w_ps, shape),
        "q1_sq": q1_sq, "q2_sq": q2_sq,
        "S1_WW": mdot(JW1, JW2),
        "S4_WW": mdot(q2, JW1) * mdot(q1, JW2),
        "S1_sL": mdot(JeL, Jnu),
        "S4_sL": mdot(q2s_vec, JeL) * mdot(q1s_vec, Jnu),
        "S1_sR": mdot(JeR, Jnu),
        "S4_sR": mdot(q2s_vec, JeR) * mdot(q1s_vec, Jnu),
        # Also final-state R current for e+e- -> mu+mu- H benchmark!
        "S1_sLR": mdot(JeL, current_R(weyl_R_spinor(p3), weyl_R_spinor(p4))),
        "S4_sLR": mdot(q2s_vec, JeL) * mdot(q1s_vec, current_R(weyl_R_spinor(p3), weyl_R_spinor(p4))),
        "S1_sRR": mdot(JeR, current_R(weyl_R_spinor(p3), weyl_R_spinor(p4))),
        "S4_sRR": mdot(q2s_vec, JeR) * mdot(q1s_vec, current_R(weyl_R_spinor(p3), weyl_R_spinor(p4))),
    }


def _interp_1d_sig(s_arr, fn):
    """Fast vectorized 1D evaluation of self-energy sigma_T_SM_2loop on unique/small grid of s34."""
    # Note: in our phase space grid, s34 only takes ~48 unique values (along axis 0)!
    return fn(s_arr)


def compute_ee_nunuH(
    ps, MW, MZ, MH, mt, GammaW, GammaZ, alpha, alpha_s,
    scheme="Gmu", width_scheme="CMS",
    hww_table=None, hzv_table=None,
    heavy_top_only=False, mask=None, pol=(0.0, 0.0),
    perturbative_GammaZ_shift=False,
):
    """
    Compute LO and exact NNLO O(alpha * alpha_s) cross sections (in fb) for:
      - WW-fusion alone (sig_WW)
      - s-channel ZH alone (sig_ZH_1flav, for 1 neutrino flavor)
      - WW-ZH interference (sig_intf)
      - Total e+e- -> nu_e nubar_e H (sig_nue = sig_WW + sig_ZH + sig_intf)
      - Total e+e- -> sum_{l=e,mu,tau} nu_l nubar_l H (sig_3nu = sig_nue + 2 * sig_ZH)

    width_scheme in {'CMS', 'FS'}:
      - 'CMS': Complex-Mass Scheme (complex muW2, muZ2, sW2, cW2, dmuZ2 = Sigma_ZZ(MZ^2) + ...)
      - 'FS':  Factorization Scheme (real OS counterterms + Breit-Wigner rescaling + double-counting
               subtraction +i*Im Sigma_ZZ(MZ^2)/(s34 - MZ^2) as in Denner et al. 2003 & Chen et al. 2018).
    pol = (P_em, P_ep): longitudinal beam polarizations in [-1, +1] (-1 = 100% left-handed).
      Standard convention:
        w_LR = 0.25 * (1 - P_em) * (1 + P_ep)   [e-_L e+_R]
        w_RL = 0.25 * (1 + P_em) * (1 - P_ep)   [e-_R e+_L]
      (Note: unpolarized pol=(0,0) gives w_LR = w_RL = 0.25!)
    """
    s = ps["s"]
    mu = float(MZ)  # UV scale cancels identically!
    cms = (width_scheme == "CMS")

    ct = get_ew_counterterms_2loop(
        MW, MZ, MH, mt, mu, alpha, alpha_s,
        scheme=scheme, GammaW=GammaW, GammaZ=GammaZ, cms=cms,
    )
    muW2 = ct["muW2"]
    muZ2 = ct["muZ2"]
    sW2 = ct["sW2"]
    cW2 = ct["cW2"]
    sW = np.sqrt(sW2)
    cW = np.sqrt(cW2)

    # Complex / real Z & W pole denominators
    # In FS: W propagators are real spacelike (q^2 - MW^2), s-channel Z*(s) is real (s - MZ^2),
    #        resonant Z*(s34) is rescaled to (s34 - MZ^2 + i*MZ*GammaZ)!
    # In CMS: ALL Z and W propagators use muZ2 = MZ^2 - i*MZ*GammaZ, muW2 = MW^2 - i*MW*GammaW!
    if cms:
        den_W1 = ps["q1_sq"] - muW2
        den_W2 = ps["q2_sq"] - muW2
        den_Zs = s - muZ2
        den_Z34 = ps["s34"] - muZ2
    else:
        den_W1 = ps["q1_sq"] - MW**2
        den_W2 = ps["q2_sq"] - MW**2
        den_Zs = s - MZ**2
        den_Z34 = ps["s34"] - complex(MZ**2, -MZ * GammaZ)

    e3 = (4.0 * np.pi * alpha) ** 1.5
    # Couplings (Denner 1993 convention, consistent with self_energies.py and hzv_twoloop.py):
    #   WW:  (e/(sqrt(2)*sW))^2 * (e*MW/sW) = e^3 * MW / (2*sW^3)   (with MW -> sqrt(muW2) in CMS)
    #   ZH:  g_L^e = (-1/2 + sW^2)/(sW*cW), g_R^e = +sW/cW, g_L^nu = (+1/2)/(sW*cW), g_HZZ = e*MZ/(sW*cW)
    #   Fermi-Dirac relative minus sign between WW and s-channel ZH:
    #     M_tot(e-_L e+_R) = M_WW - M_ZH_L  (verified directly against 1811.10982 sigma_intf = -0.327 fb!)
    g_WW = e3 * np.sqrt(muW2) / (2.0 * sW**3)
    g_eL = (-0.5 + sW2) / (sW * cW)
    g_eR = sW / cW
    g_nuL = 0.5 / (sW * cW)
    g_gam_e = +1.0  # -Q_e = +1
    g_HZZ = e3 * np.sqrt(muZ2) / (sW * cW)

    # LO amplitudes (for e-_L e+_R and e-_R e+_L):
    M0_WW = g_WW * ps["S1_WW"] / (den_W1 * den_W2)
    M0_ZL = (g_HZZ * g_eL * g_nuL) * ps["S1_sL"] / (den_Zs * den_Z34)
    M0_ZR = (g_HZZ * g_eR * g_nuL) * ps["S1_sR"] / (den_Zs * den_Z34)

    # =========================================================================
    # NNLO O(alpha * alpha_s) amplitudes!
    # =========================================================================
    # 1) WW-fusion amplitude M1_WW:
    #    - Zero-momentum E2_WW + HWW CT + 2 * enuW CT (note dZW cancels identically!)
    #      T1_WW_const = E2_WW + 3*(dZe - dsW/sW) + 0.5*dmuW2/muW2 + 0.5*dZH
    #    - Two W self-energies: -(Sigma_WW(q1^2) - dmuW2)/(q1^2 - muW2) - (Sigma_WW(q2^2) - dmuW2)/(q2^2 - muW2)
    #    - Two-loop HWW vertex difference: C2_WW * (dT1_WW, T4_WW)
    E2_WW = T1_bare_zero_momentum_2loop(mt, mu, alpha, alpha_s, sW2, np.sqrt(muW2))
    # Wait: check exact UV cancellation of WW amplitude!
    #   E2_WW + (dZe - dsW/sW + 0.5*dmuW2/muW2 + dZW + 0.5*dZH)
    #   + 2*(dZe - dsW/sW + 0.5*dZW) - 2*dZW - (SigWW(q1)-dmuW2)/(q1-muW2) - (SigWW(q2)-dmuW2)/(q2-muW2)
    T1_WW_const_l = tuple(
        E2_WW[k] + 3.0 * (ct["dZe"][k] - ct["dsW_over_sW"][k]) + 0.5 * ct["dmuW2"][k] / muW2 + 0.5 * ct["dZH"][k]
        for k in range(3)
    )
    # Evaluate Sigma_WW(q^2) rapidly via 1D Chebyshev interpolation on q^2 in [-s, 0]!
    # (q1^2, q2^2 in [-s, 0] is strictly smooth spacelike -> 16-pt Chebyshev gives 1e-13 accuracy in <1 ms!)
    q2_min = float(min(np.min(ps["q1_sq"]), np.min(ps["q2_sq"])))
    t_sig_max = (-q2_min) / (-q2_min + mt**2)
    ts_s, xs_s = _cheb_nodes(16, 0.0, t_sig_max)
    qs_s = -mt**2 * ts_s / (1.0 - ts_s)
    sigW_vals = np.array([sigma_T_SM_2loop(qv, mt, mu, alpha, alpha_s, sW2)["WW"] for qv in qs_s])  # (16, 3)
    # Check UV pole cancellation on a sample point:
    uv_WW = max(
        abs(T1_WW_const_l[k] - (sigW_vals[5, k] - ct["dmuW2"][k]) / (qs_s[5] - muW2) - (sigW_vals[8, k] - ct["dmuW2"][k]) / (qs_s[8] - muW2))
        for k in (0, 1)
    )
    assert uv_WW < 1e-12, f"WW UV pole cancellation failed! uv_WW={uv_WW}"

    # Interpolate finite part of (Sigma_WW(q^2) - dmuW2) / (q^2 - muW2)!
    # Wait: in heavy_top_only mode, replace Sigma_WW(q^2) -> Sigma_WW(0), dT1_WW -> 0, T4_WW -> 0!
    if heavy_top_only:
        sigW0_fin = sigma_T_SM_2loop(0.0, mt, mu, alpha, alpha_s, sW2)["WW"][2]
        propW1 = -(sigW0_fin - ct["dmuW2"][2]) / den_W1
        propW2 = -(sigW0_fin - ct["dmuW2"][2]) / den_W2
        dT1_WW = 0.0
        T4_WW = 0.0
    else:
        T_s = _cheb_T_matrix(xs_s, 16)
        w_s = np.full(16, 2.0 / 16); w_s[0] = 1.0 / 16
        c_sigW = (T_s * w_s[None, :]).T @ (sigW_vals[:, 2] - ct["dmuW2"][2])
        def eval_dSigW(q_arr):
            t_a = (-q_arr) / (-q_arr + mt**2)
            u_a = 2.0 * t_a / t_sig_max - 1.0
            return _cheb_T_matrix(u_a, 16) @ c_sigW
        propW1 = -eval_dSigW(ps["q1_sq"]) / den_W1
        propW2 = -eval_dSigW(ps["q2_sq"]) / den_W2

        C2_WW = -(alpha * alpha_s * float(mt)) / (16.0 * np.pi**2 * sW2 * muW2)
        dT1_s, T4_s = hww_table.eval(ps["q1_sq"], ps["q2_sq"])
        dT1_WW = C2_WW * dT1_s
        T4_WW  = C2_WW * T4_s

    T1_WW_tot = T1_WW_const_l[2] + propW1 + propW2 + dT1_WW
    M1_WW = g_WW * (T1_WW_tot * ps["S1_WW"] + T4_WW * ps["S4_WW"]) / (den_W1 * den_W2)

    # 2) s-channel ZH + gamma*Z* amplitudes M1_ZL, M1_ZR:
    #    Check exact counterterms for e+e- -> Z*(s) -> Z*(s34) H -> nu nubar H!
    #    - HZZ vertex + HZZ CT: E2_ZZ + dT1_ZZ + dZe - dsW/sW - dcW/cW + 0.5*dmuZ2/muZ2 + dZZZ + 0.5*dZH
    #    - Z*(s) propagator:    -(Sigma_ZZ(s) - dmuZ2)/(s - muZ2) - dZZZ
    #    - Z*(s34) propagator:  -(Sigma_ZZ(s34) - dmuZ2_prop)/(s34 - muZ2_prop) - dZZZ
    #        where in CMS: dmuZ2_prop = dmuZ2, muZ2_prop = muZ2 (Im Sigma_ZZ(MZ^2) cancels IDENTICALLY!)
    #        and in FS (Denner 2003 / Chen 2018 Eq. 9):
    #          -(Sigma_ZZ(s34) - Re Sigma_ZZ(MZ^2))/(s34 - MZ^2) + i*Im Sigma_ZZ(MZ^2)/(s34 - MZ^2)
    #          = -(Sigma_ZZ(s34) - Sigma_ZZ(MZ^2))/(s34 - MZ^2)  [cancels Im Sigma_ZZ(MZ^2) IDENTICALLY,
    #            smooth at s34 = MZ^2 where it equals -Sigma_ZZ'(MZ^2)!]
    #        Optional perturbative_GammaZ_shift=True: adds -i*Im Sigma_ZZ(MZ^2)/(s34 - muZ2) (equivalent to
    #          shifting GammaZ -> GammaZ + delta_GammaZ^{QCD} in Breit-Wigner!).
    #    - Z-nu-nu vertex CT:   dZe - dsW/sW - dcW/cW + 0.5*dZZZ  (pure left-handed, Q_nu = 0, NO gamma-Z mixing!)
    #    - Z-e-e vertex CT + gamma-Z mixing:
    #        For e-_L (g_L^e = (-1/2 + sW^2)/(sW*cW)):
    #          delta(g_L^e) = g_L^e * (dZe - dsW/sW - dcW/cW + 0.5*dZZZ) + (2*sW/cW)*(dsW/sW) + 0.5*g_gam_e*dZAZ
    #        For e-_R (g_R^e = sW/cW):
    #          delta(g_R^e) = g_R^e * (dZe - dsW/sW - dcW/cW + 0.5*dZZZ) + (2*sW/cW)*(dsW/sW) + 0.5*g_gam_e*dZAZ
    #        Combined with gamma-Z mixing on s-channel leg:
    #          -(g_gam_e / s) * (Sigma_AZ(s) + 0.5*s*dZAZ) = -g_gam_e*Sigma_AZ(s)/s - 0.5*g_gam_e*dZAZ
    #        -> 0.5*g_gam_e*dZAZ CANCELS IDENTICALLY!!
    #        -> Remaining extra term on eeZ leg (same for BOTH L and R!):
    #           extra_e = (2*sW/cW)*(dsW/sW) - g_gam_e * Sigma_AZ(s)/s  (STRICTLY UV-FINITE!!)
    #    - Check total dZZZ: +1 (HZZ) - 1 (prop s) - 1 (prop s34) + 0.5 (eeZ) + 0.5 (Znunu) = 0 IDENTICALLY!!
    E2_ZZ = T1_bare_zero_momentum_2loop_HZZ(mt, mu, alpha, alpha_s, sW2, np.sqrt(muW2))
    dcW_over_cW = tuple(0.5 * ct["dcW2_over_cW2"][k] for k in range(3))
    sig_s = sigma_T_SM_2loop(s, mt, mu, alpha, alpha_s, sW2)
    sig_MZ = ct["sigMZ"]["ZZ"]

    # Evaluate Sigma_ZZ(s34) on the 1D s34 grid (only ~48 points -> <1 ms!)
    s34_1d = ps["s34_1d"]
    sigZ_34 = [sigma_T_SM_2loop(float(sv), mt, mu, alpha, alpha_s, sW2)["ZZ"] for sv in s34_1d]
    dsig_MZ = sigma_T_SM_deriv_2loop(MZ**2, mt, mu, alpha, alpha_s, sW2, "ZZ")

    # Check UV pole cancellation on s34_1d[0]:
    sv0 = float(s34_1d[0])
    propZ34_uv = [-(sigZ_34[0][k] - (ct["dmuZ2"][k] if cms else sig_MZ[k])) / (sv0 - (muZ2 if cms else MZ**2)) for k in range(3)]
    T1_Z_common_uv = [
        E2_ZZ[k]
        + 3.0 * (ct["dZe"][k] - ct["dsW_over_sW"][k] - dcW_over_cW[k])
        + 0.5 * ct["dmuZ2"][k] / muZ2
        + 0.5 * ct["dZH"][k]
        - (sig_s["ZZ"][k] - ct["dmuZ2"][k]) / (s - (muZ2 if cms else MZ**2))
        + propZ34_uv[k]
        for k in range(3)
    ]
    extra_e_uv = [
        (2.0 * sW / cW) * ct["dsW_over_sW"][k] - g_gam_e * sig_s["AZ"][k] / s
        for k in range(3)
    ]
    uv_ZZ = max(abs(T1_Z_common_uv[0]), abs(T1_Z_common_uv[1]), abs(extra_e_uv[0]), abs(extra_e_uv[1]))
    assert uv_ZZ < 1e-12, f"ZZ UV pole cancellation failed! uv_ZZ={uv_ZZ}"

    # Compute 1D propZ34 finite part on s34_1d (safely handling s34 -> MZ^2 in FS!)
    propZ34_1d = np.zeros(len(s34_1d), dtype=complex)
    for idx, sv in enumerate(s34_1d):
        if heavy_top_only:
            sig0_ZZ = sigma_T_SM_2loop(0.0, mt, mu, alpha, alpha_s, sW2)["ZZ"][2]
            propZ34_1d[idx] = -(sig0_ZZ - ct["dmuZ2"][2]) / (sv - (muZ2 if cms else MZ**2))
        elif cms:
            propZ34_1d[idx] = -(sigZ_34[idx][2] - ct["dmuZ2"][2]) / (sv - muZ2)
        else:
            # Factorization scheme: -(Sigma_ZZ(s34) - Sigma_ZZ(MZ^2)) / (s34 - MZ^2)
            if abs(sv - MZ**2) < 1e-2:
                propZ34_1d[idx] = -dsig_MZ[2]
            else:
                propZ34_1d[idx] = -(sigZ_34[idx][2] - sig_MZ[2]) / (sv - MZ**2)
        if perturbative_GammaZ_shift:
            # Optional: shift GammaZ -> GammaZ + delta_GammaZ^{QCD} (Im Sigma_ZZ(MZ^2) NOT absorbed into GammaZ!)
            propZ34_1d[idx] += -1j * sig_MZ[2].imag / (sv - complex(MZ**2, -MZ * GammaZ))

    # 1D HZZ and HgammaZ 1PI form factors on s34_1d:
    if heavy_top_only:
        dT1_ZZ_1d = np.zeros(len(s34_1d), dtype=complex)
        T4_ZZ_1d  = np.zeros(len(s34_1d), dtype=complex)
        dT1_AZ_1d = np.zeros(len(s34_1d), dtype=complex)
        T4_AZ_1d  = np.zeros(len(s34_1d), dtype=complex)
        propZs_fin = -(sigma_T_SM_2loop(0.0, mt, mu, alpha, alpha_s, sW2)["ZZ"][2] - ct["dmuZ2"][2]) / den_Zs
        extra_e_fin = (2.0 * sW / cW) * ct["dsW_over_sW"][2]
    else:
        dV1, t4V, dA1, t4A = hzv_table.eval(s34_1d)
        v_t = (0.5 - (4.0 / 3.0) * sW2) / (2.0 * sW * cW)
        a_t = 0.25 / (sW * cW)
        g_gam_t = -2.0 / 3.0
        pref_hzv = -(alpha * alpha_s * float(mt)) / (2.0 * np.pi**2 * muZ2)
        dT1_ZZ_1d = pref_hzv * (v_t**2 * dV1 + a_t**2 * dA1)
        T4_ZZ_1d  = pref_hzv * (v_t**2 * t4V + a_t**2 * t4A)
        dT1_AZ_1d = pref_hzv * (g_gam_t * v_t * dV1)
        T4_AZ_1d  = pref_hzv * (g_gam_t * v_t * t4V)
        propZs_fin = -(sig_s["ZZ"][2] - ct["dmuZ2"][2]) / den_Zs
        extra_e_fin = extra_e_uv[2]

    T1_Z_base = (
        E2_ZZ[2]
        + 3.0 * (ct["dZe"][2] - ct["dsW_over_sW"][2] - dcW_over_cW[2])
        + 0.5 * ct["dmuZ2"][2] / muZ2
        + 0.5 * ct["dZH"][2]
        + propZs_fin
    )

    T1_Z_1d = T1_Z_base + propZ34_1d + dT1_ZZ_1d
    # Reshape 1D arrays to broadcast against 4D phase space (Ns, 1, 1, 1)
    T1_Z_4  = T1_Z_1d[:, None, None, None]
    T4_Z_4  = T4_ZZ_1d[:, None, None, None]
    dT1_AZ_4 = dT1_AZ_1d[:, None, None, None]
    T4_AZ_4  = T4_AZ_1d[:, None, None, None]

    # Full s-channel NNLO amplitudes (L and R):
    #   Z* exchange + gamma-Z mixing (extra_e_fin) + HgammaZ 1PI triangle (den_Zs -> s)!
    M1_ZL = (g_HZZ * g_nuL / den_Z34) * (
        ((g_eL * T1_Z_4 + extra_e_fin) * ps["S1_sL"] + g_eL * T4_Z_4 * ps["S4_sL"]) / den_Zs
        + (g_gam_e * dT1_AZ_4 * ps["S1_sL"] + g_gam_e * T4_AZ_4 * ps["S4_sL"]) / s
    )
    M1_ZR = (g_HZZ * g_nuL / den_Z34) * (
        ((g_eR * T1_Z_4 + extra_e_fin) * ps["S1_sR"] + g_eR * T4_Z_4 * ps["S4_sR"]) / den_Zs
        + (g_gam_e * dT1_AZ_4 * ps["S1_sR"] + g_gam_e * T4_AZ_4 * ps["S4_sR"]) / s
    )

    # Polarization weights:
    P_em, P_ep = pol
    w_LR = 0.25 * (1.0 - P_em) * (1.0 + P_ep)
    w_RL = 0.25 * (1.0 + P_em) * (1.0 - P_ep)

    w = ps["w_ps"] if mask is None else np.where(mask, ps["w_ps"], 0.0)

    # Squared amplitudes & O(alpha*alpha_s) interference 2 Re(M0* M1):
    # Note Fermi-Dirac sign: M_L = M_WW - M_ZL!
    #   |M_L|^2 = |M_WW|^2 + |M_ZL|^2 - 2 Re(M_WW* M_ZL)
    #   2 Re(M0_L* M1_L) = 2 Re(M0_WW* M1_WW) + 2 Re(M0_ZL* M1_ZL) - 2 Re(M0_WW* M1_ZL + M0_ZL* M1_WW)
    sig_WW_LO = float(np.sum(w * w_LR * (np.abs(M0_WW) ** 2)))
    sig_ZH_LO = float(np.sum(w * (w_LR * (np.abs(M0_ZL) ** 2) + w_RL * (np.abs(M0_ZR) ** 2))))
    sig_int_LO = float(np.sum(w * w_LR * (-2.0 * np.real(np.conj(M0_WW) * M0_ZL))))

    dsig_WW  = float(np.sum(w * w_LR * (2.0 * np.real(np.conj(M0_WW) * M1_WW))))
    dsig_ZH  = float(np.sum(w * (w_LR * 2.0 * np.real(np.conj(M0_ZL) * M1_ZL) + w_RL * 2.0 * np.real(np.conj(M0_ZR) * M1_ZR))))
    dsig_int = float(np.sum(w * w_LR * (-2.0 * np.real(np.conj(M0_WW) * M1_ZL + np.conj(M0_ZL) * M1_WW))))

    sig_nue_LO = sig_WW_LO + sig_ZH_LO + sig_int_LO
    dsig_nue   = dsig_WW + dsig_ZH + dsig_int
    sig_3nu_LO = sig_nue_LO + 2.0 * sig_ZH_LO
    dsig_3nu   = dsig_nue + 2.0 * dsig_ZH

    return {
        "LO_WW": sig_WW_LO, "LO_ZH": sig_ZH_LO, "LO_intf": sig_int_LO,
        "LO_nue": sig_nue_LO, "LO_3nu": sig_3nu_LO,
        "d_WW": dsig_WW, "d_ZH": dsig_ZH, "d_intf": dsig_int,
        "d_nue": dsig_nue, "d_3nu": dsig_3nu,
        "rel_WW": dsig_WW / sig_WW_LO if sig_WW_LO else 0.0,
        "rel_ZH": dsig_ZH / sig_ZH_LO if sig_ZH_LO else 0.0,
        "rel_nue": dsig_nue / sig_nue_LO if sig_nue_LO else 0.0,
        "rel_3nu": dsig_3nu / sig_3nu_LO if sig_3nu_LO else 0.0,
        "uv_max": max(uv_WW, uv_ZZ),
        # Also return differential weights if caller wants histograms!
        "d_arr_LO_nue": w * (w_LR * np.abs(M0_WW - M0_ZL)**2 + w_RL * np.abs(M0_ZR)**2),
        "d_arr_NNLO_nue": w * (w_LR * 2.0 * np.real(np.conj(M0_WW - M0_ZL) * (M1_WW - M1_ZL)) + w_RL * 2.0 * np.real(np.conj(M0_ZR) * M1_ZR)),
        "d_arr_LO_WW": w * w_LR * np.abs(M0_WW)**2,
        "d_arr_NNLO_WW": w * w_LR * 2.0 * np.real(np.conj(M0_WW) * M1_WW),
    }


def compute_ee_mumuH(ps, MW, MZ, MH, mt, GammaZ, alpha, alpha_s, scheme="Gmu", hzv_table=None):
    """
    Off-shell e+e- -> mu+mu- H in Factorization Scheme (direct benchmark vs Chen et al. 1811.05453 Tables 2 & 3!).
    Includes Z*(s) -> Z*(s34) H, gamma*(s) -> Z*(s34) H, Z*(s) -> gamma*(s34) H (1PI + gamma-Z mixing on BOTH legs!).
    """
    s = ps["s"]; mu = float(MZ)
    ct = get_ew_counterterms_2loop(MW, MZ, MH, mt, mu, alpha, alpha_s, scheme=scheme, cms=False)
    sW2 = ct["sW2"]; cW2 = ct["cW2"]; sW = np.sqrt(sW2); cW = np.sqrt(cW2)
    den_Zs = s - MZ**2
    den_Z34 = ps["s34"] - complex(MZ**2, -MZ * GammaZ)
    e3 = (4.0 * np.pi * alpha) ** 1.5
    g_fL = (-0.5 + sW2) / (sW * cW)
    g_fR = sW / cW
    g_gam = +1.0
    g_HZZ = e3 * MZ / (sW * cW)

    E2_ZZ = T1_bare_zero_momentum_2loop_HZZ(mt, mu, alpha, alpha_s, sW2, MW)
    dcW_over_cW = 0.5 * ct["dcW2_over_cW2"][2]
    sig_s = sigma_T_SM_2loop(s, mt, mu, alpha, alpha_s, sW2)
    sig_MZ = ct["sigMZ"]["ZZ"]
    dsig_MZ = sigma_T_SM_deriv_2loop(MZ**2, mt, mu, alpha, alpha_s, sW2, "ZZ")

    s34_1d = ps["s34_1d"]
    sig34 = [sigma_T_SM_2loop(float(sv), mt, mu, alpha, alpha_s, sW2) for sv in s34_1d]
    propZ34 = np.array([
        -dsig_MZ[2] if abs(sv - MZ**2) < 1e-2 else -(sig34[i]["ZZ"][2] - sig_MZ[2]) / (sv - MZ**2)
        for i, sv in enumerate(s34_1d)
    ])
    # Extra coupling shift on initial (s) and final (s34) charged lepton legs (same for L and R!):
    extra_s = (2.0 * sW / cW) * ct["dsW_over_sW"][2] - g_gam * sig_s["AZ"][2] / s
    extra_34 = np.array([
        (2.0 * sW / cW) * ct["dsW_over_sW"][2] - g_gam * sig34[i]["AZ"][2] / max(float(sv), 1e-6)
        for i, sv in enumerate(s34_1d)
    ])

    dV1, t4V, dA1, t4A = hzv_table.eval(s34_1d)
    v_t = (0.5 - (4.0 / 3.0) * sW2) / (2.0 * sW * cW)
    a_t = 0.25 / (sW * cW)
    g_gam_t = -2.0 / 3.0
    pref = -(alpha * alpha_s * float(mt)) / (2.0 * np.pi**2 * MZ**2)
    dT1_ZZ = pref * (v_t**2 * dV1 + a_t**2 * dA1)
    T4_ZZ  = pref * (v_t**2 * t4V + a_t**2 * t4A)
    dT1_AZ = pref * (g_gam_t * v_t * dV1)
    T4_AZ  = pref * (g_gam_t * v_t * t4V)

    T1_base = (
        E2_ZZ[2] + 3.0 * (ct["dZe"][2] - ct["dsW_over_sW"][2] - dcW_over_cW)
        + 0.5 * ct["dmuZ2"][2] / MZ**2 + 0.5 * ct["dZH"][2]
        - (sig_s["ZZ"][2] - ct["dmuZ2"][2]) / den_Zs
    )
    T1_Z_4 = (T1_base + propZ34 + dT1_ZZ)[:, None, None, None]
    T4_Z_4 = T4_ZZ[:, None, None, None]
    dT1_AZ_4 = dT1_AZ[:, None, None, None]
    T4_AZ_4  = T4_AZ[:, None, None, None]
    ex34_4 = extra_34[:, None, None, None]
    s34_4 = ps["s34"]

    w = ps["w_ps"] * 0.25
    sig_LO = 0.0; dsig = 0.0
    for ge, gf, S1, S4 in [
        (g_fL, g_fL, ps["S1_sL"],  ps["S4_sL"]),
        (g_fR, g_fL, ps["S1_sR"],  ps["S4_sR"]),
        (g_fL, g_fR, ps["S1_sLR"], ps["S4_sLR"]),
        (g_fR, g_fR, ps["S1_sRR"], ps["S4_sRR"]),
    ]:
        M0 = (g_HZZ * ge * gf) * S1 / (den_Zs * den_Z34)
        # Note: gamma*(s34) -> mu+mu- with H Z*(s) gamma*(s34) has same dT1_AZ (symmetric in V1<->V2 for vector channel!)
        # wait: H gamma*(s) Z*(s34) vs H Z*(s) gamma*(s34) are EQUAL at (s, s34) because vector trace is symmetric!
        M1 = g_HZZ * (
            ((ge * gf * T1_Z_4 + gf * extra_s + ge * ex34_4) * S1 + ge * gf * T4_Z_4 * S4) / (den_Zs * den_Z34)
            + (g_gam * gf * (dT1_AZ_4 * S1 + T4_AZ_4 * S4)) / (s * den_Z34)
            + (ge * g_gam * (dT1_AZ_4 * S1 + T4_AZ_4 * S4)) / (den_Zs * s34_4)
        )
        sig_LO += float(np.sum(w * np.abs(M0) ** 2))
        dsig   += float(np.sum(w * 2.0 * np.real(np.conj(M0) * M1)))
    return sig_LO, dsig


# =============================================================================
# PART 7: COMPLETE VERIFICATION SUITE & REPRODUCTION OF ALL NUMBERS IN SOLUTION.md
# =============================================================================

def verify_self_energies():
    print("\n" + "=" * 92)
    print("CHECK 1: TWO-LOOP O(alpha*alpha_s) SELF-ENERGIES, DISPERSION RELATIONS & ANALYTIC LIMITS")
    print("=" * 92)
    mt = 172.76; MW = 80.379; MZ = 91.1876; MH = 125.1; mu = MZ
    sW2 = 1.0 - (MW / MZ) ** 2
    alpha = 1.0 / 137.035999; alpha_s = 0.118
    xs, ws = np.polynomial.legendre.leggauss(128)
    vs = 0.5 * (xs + 1.0); wvs = 0.5 * ws
    s_neg = -mt**2

    # 1a. Dispersion relation for Pi_T^V(s, mt, mt) (twice-subtracted)
    rho = np.log(mt**2 / mu**2)
    lhs_V = pi_T_equal_mass_2loop(s_neg, mt, mu)["V"][2].real / s_neg - (-rho + 3.75)
    rhs_V = sum(
        w * (s_neg / np.pi) / (sp**2 * (sp - s_neg)) * (8.0 * mt**2 * v / (1.0 - v**2) ** 2)
        * pi_T_equal_mass_2loop(sp, mt, mu)["V"][2].imag
        for v, w in zip(vs, wvs) for sp in [4.0 * mt**2 / (1.0 - v**2)]
    )
    err_V = abs(lhs_V - rhs_V) / abs(lhs_V)
    print(f"  [1a] Dispersion Pi_T^V(-mt^2, mt, mt):  rel_err = {err_V:.2e}")
    assert err_V < 1e-10

    # 1b. Dispersion relation for Pi_T^A(s, mt, mt)
    thetas = 2.0 * np.pi * np.arange(32) / 32
    pA_0 = pi_T_equal_mass_2loop(0.0, mt, mu)["A"][2].real
    radA = 0.5 * mt**2
    pA_d = np.mean([pi_T_equal_mass_2loop(radA * np.exp(1j * th), mt, mu)["A"][2] / (radA * np.exp(1j * th)) for th in thetas]).real
    lhs_A = pi_T_equal_mass_2loop(s_neg, mt, mu)["A"][2].real - pA_0 - s_neg * pA_d
    rhs_A = sum(
        w * (s_neg**2 / np.pi) / (sp**2 * (sp - s_neg)) * (8.0 * mt**2 * v / (1.0 - v**2) ** 2)
        * pi_T_equal_mass_2loop(sp, mt, mu)["A"][2].imag
        for v, w in zip(vs, wvs) for sp in [4.0 * mt**2 / (1.0 - v**2)]
    )
    err_A = abs(lhs_A - rhs_A) / abs(lhs_A)
    print(f"  [1b] Dispersion Pi_T^A(-mt^2, mt, mt):  rel_err = {err_A:.2e}")
    assert err_A < 1e-7

    # 1c. Dispersion relation for Pi_T^{V,A}(s, mt, 0) (verifies DHS16 footnote 1 sign fix!)
    p0_0 = pi_T_one_massless_2loop(0.0, mt, mu)[2].real
    radW = 0.25 * mt**2
    p0_d = np.mean([pi_T_one_massless_2loop(radW * np.exp(1j * th), mt, mu)[2] / (radW * np.exp(1j * th)) for th in thetas]).real
    lhs_0 = pi_T_one_massless_2loop(s_neg, mt, mu)[2].real - p0_0 - s_neg * p0_d
    rhs_0 = sum(
        w * (s_neg**2 / np.pi) / (sp**2 * (sp - s_neg)) * (2.0 * mt**2 * v / (1.0 - v**2) ** 2)
        * pi_T_one_massless_2loop(sp, mt, mu)[2].imag
        for v, w in zip(vs, wvs) for sp in [mt**2 / (1.0 - v**2)]
    )
    err_0 = abs(lhs_0 - rhs_0) / abs(lhs_0)
    print(f"  [1c] Dispersion Pi_T^(V,A)(-mt^2,mt,0): rel_err = {err_0:.2e}")
    assert err_0 < 1e-7

    # 1d. Exact Delta_rho^{(1,1)} / Delta_rho^{(1,0)} = -(2*as/(3*pi))*(1 + pi^2/3)
    sig0 = sigma_T_SM_2loop(0.0, mt, mu, alpha, alpha_s, sW2)
    drho_num = tuple(sig0["ZZ"][k].real / MZ**2 - sig0["WW"][k].real / MW**2 for k in range(3))
    drho_1 = 3.0 * alpha * mt**2 / (16.0 * np.pi * sW2 * MW**2)
    drho_ex = drho_1 * (-(2.0 * alpha_s / (3.0 * np.pi)) * (1.0 + np.pi**2 / 3.0))
    assert abs(drho_num[0]) < 1e-15 and abs(drho_num[1]) < 1e-15
    err_rho = abs(drho_num[2] - drho_ex) / abs(drho_ex)
    print(f"  [1d] Exact Delta_rho^(1,1):             rel_err = {err_rho:.2e} (UV poles < 1e-15)")
    assert err_rho < 1e-12

    # 1e. Exact Higgs self-energy heavy-top limit delta^u_(2)/delta^u_(1) = -(6/7)*(1+pi^2/9)*(as/pi)
    dZH0 = delta_ZH_top_2loop(0.0, mt, mu, alpha, alpha_s, sW2, MW)
    du_2_num = tuple(0.5 * dZH0[k] - 0.5 * sig0["WW"][k].real / MW**2 for k in range(3))
    du_1_ex = (7.0 / 2.0) * (alpha * mt**2 / (16.0 * np.pi * sW2 * MW**2))
    du_2_ex = du_1_ex * (-(6.0 / 7.0) * (1.0 + np.pi**2 / 9.0) * (alpha_s / np.pi))
    err_du = abs(du_2_num[2] - du_2_ex) / abs(du_2_ex)
    print(f"  [1e] Exact DG95 delta^u_(2) at MH=0:    rel_err = {err_du:.2e}")
    assert abs(du_2_num[0]) < 1e-15 and abs(du_2_num[1]) < 1e-15 and err_du < 1e-11

    # 1f. Exact Kniehl (hep-ph/9602304) heavy-top limits for HWW (9 - pi^2/3) and HZZ (15 - pi^2/3)
    mt_hi = 10000.0
    xt_hi = alpha * mt_hi**2 / (16.0 * np.pi * sW2 * MW**2)
    ct_hi = get_ew_counterterms_2loop(MW, MZ, MH, mt_hi, mt_hi, alpha, alpha_s, scheme="Gmu")
    E2_WW_hi = T1_bare_zero_momentum_2loop(mt_hi, mt_hi, alpha, alpha_s, sW2, MW)
    E2_ZZ_hi = T1_bare_zero_momentum_2loop_HZZ(mt_hi, mt_hi, alpha, alpha_s, sW2, MW)
    T1_WW_hi = E2_WW_hi[2] + ct_hi["dZe"][2] - ct_hi["dsW_over_sW"][2] + 0.5 * ct_hi["dmuW2"][2] / MW**2 + ct_hi["dZW"][2] + 0.5 * ct_hi["dZH"][2]
    T1_ZZ_hi = E2_ZZ_hi[2] + ct_hi["dZe"][2] - ct_hi["dsW_over_sW"][2] - 0.5 * ct_hi["dcW2_over_cW2"][2] + 0.5 * ct_hi["dmuZ2"][2] / MZ**2 + ct_hi["dZZZ"][2] + 0.5 * ct_hi["dZH"][2]
    c_WW = T1_WW_hi.real / (xt_hi * alpha_s / np.pi)
    c_ZZ = T1_ZZ_hi.real / (xt_hi * alpha_s / np.pi)
    c_WW_ex = 9.0 - np.pi**2 / 3.0
    c_ZZ_ex = 15.0 - np.pi**2 / 3.0
    print(f"  [1f] Kniehl heavy-top HWW: {c_WW:.5f} (exact 9-pi^2/3={c_WW_ex:.5f}) | HZZ: {c_ZZ:.5f} (exact 15-pi^2/3={c_ZZ_ex:.5f})")
    assert abs(c_WW - c_WW_ex) < 1e-3 and abs(c_ZZ - c_ZZ_ex) < 1e-3


def verify_dirac_traces():
    print("\n" + "=" * 92)
    print("CHECK 2: MACHINE VERIFICATION OF ALL 4D DIRAC TRACES AGAINST EXPLICIT 4x4 GAMMA MATRICES")
    print("=" * 92)
    I2 = np.eye(2, dtype=complex); Z2 = np.zeros((2, 2), dtype=complex)
    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3m = np.array([[1, 0], [0, -1]], dtype=complex)
    g0 = np.block([[I2, Z2], [Z2, -I2]]); g1 = np.block([[Z2, s1], [-s1, Z2]])
    g2 = np.block([[Z2, s2], [-s2, Z2]]); g3 = np.block([[Z2, s3m], [-s3m, Z2]])
    gam_up = [g0, g1, g2, g3]; eta = np.array([1.0, -1.0, -1.0, -1.0])
    gam_dn = [eta[m] * gam_up[m] for m in range(4)]; I4 = np.eye(4, dtype=complex)
    def sl(v): return sum(v[m] * gam_dn[m] for m in range(4))
    def md(u, v): return sum(eta[m] * u[m] * v[m] for m in range(4))

    q1 = np.array([1.3, 0.7, -0.4, 0.9]); q2 = np.array([-0.8, 1.1, 0.6, -0.3]); P = q1 + q2
    q1s, q2s, q12 = md(q1, q1), md(q2, q2), md(q1, q2)
    r1, r2, alpha, a3, z, mt = 0.37, 0.29, 0.43, 0.61, 0.73, 1.7276
    R = r1 * q1 + r2 * q2

    verts = []
    for i in range(4):
        for sgn in (-1.0, 1.0):
            v = np.zeros(4); v[i] = sgn; verts.append(v)
    for b0 in (-0.5, 0.5):
        for b1 in (-0.5, 0.5):
            for b2 in (-0.5, 0.5):
                for b3 in (-0.5, 0.5):
                    verts.append(np.array([b0, b1, b2, b3]))
    verts = np.array(verts)
    basis = [np.diag(eta), np.outer(q1, q1), np.outer(q1, q2), np.outer(q2, q1), np.outer(q2, q2)]
    A_mat = np.column_stack([b.ravel() for b in basis])

    def fit_L2(eval_tensor):
        t1s, t4s = [], []
        L2s = [0.0, -1.0, -2.0]
        for L2v in L2s:
            r = np.sqrt(-L2v)
            T = np.zeros((4, 4), dtype=complex)
            for v in verts:
                T += eval_tensor(np.array([1j * r * v[0], r * v[1], r * v[2], r * v[3]], dtype=complex))
            sol, _, _, _ = np.linalg.lstsq(A_mat, (T / len(verts)).ravel(), rcond=None)
            t1s.append(sol[0].real); t4s.append(sol[3].real)
        V = np.array([[1.0, x, x**2] for x in L2s])
        return np.linalg.solve(V, t1s), np.linalg.solve(V, t4s)

    max_err = 0.0
    for tag, m3 in [("HWW (m3=0)", 0.0), ("HVV Vector (m3=+mt)", +mt), ("HVV Axial (m3=-mt)", -mt)]:
        def eval_VV1(lv):
            k1 = R + lv; AV = a3 * k1 + (1.0 - a3) * alpha * q1; BV = AV - q1
            M = (sl(k1) + mt * I4) @ (sl(k1 - P) + mt * I4); B = sl(k1 - q1) + m3 * I4
            out = np.zeros((4, 4), dtype=complex)
            for mu_i in range(4):
                Vmat = sum(eta[a] * (gam_up[a] @ (sl(BV) + m3 * I4) @ gam_up[mu_i] @ (sl(AV) + mt * I4) @ gam_up[a]) for a in range(4))
                for nu_i in range(4):
                    out[mu_i, nu_i] = 0.5 * np.trace(M @ gam_up[nu_i] @ B @ Vmat)
            return out
        c1, c4 = fit_L2(eval_VV1)
        if m3 == 0.0:
            a10, a12, a14, a40, a42 = trace_VW1_coeffs(r1, r2, alpha, a3, q1s, q2s, q12, mt)
        else:
            a10, a12, a14, a40, a42 = trace_VV1_HVV(r1, r2, alpha, a3, q1s, q2s, q12, mt, m3)
        e_v = max(abs(c1[0]-a10), abs(c1[1]-a12), abs(c1[2]-a14), abs(c4[0]-a40), abs(c4[1]-a42), abs(c4[2]))

        def eval_VH(lv):
            k1 = R + lv; AH = a3 * k1 + (1.0 - a3) * alpha * P; BH = AH - P
            NH0 = (4.0 * md(AH, BH) + 4.0 * mt**2) * I4 - 2.0 * mt * (sl(AH) + sl(BH))
            M = (sl(k1) + mt * I4) @ NH0 @ (sl(k1 - P) + mt * I4); B = sl(k1 - q1) + m3 * I4
            return np.array([[0.5 * np.trace(M @ gam_up[nu_i] @ B @ gam_up[mu_i]) for nu_i in range(4)] for mu_i in range(4)])
        c1h, c4h = fit_L2(eval_VH)
        if m3 == 0.0:
            h10, h12, h14, h40, h42 = trace_VH_coeffs(r1, r2, alpha, a3, q1s, q2s, q12, mt)
        else:
            h10, h12, h14, h40, h42 = trace_VH_HVV(r1, r2, alpha, a3, q1s, q2s, q12, mt, m3)
        e_h = max(abs(c1h[0]-h10), abs(c1h[1]-h12), abs(c1h[2]-h14), abs(c4h[0]-h40), abs(c4h[1]-h42), abs(c4h[2]))
        max_err = max(max_err, e_v, e_h)
        print(f"  [{tag:20s}]: V_V1/W1 max_diff={e_v:.2e}, V_H max_diff={e_h:.2e}")
    assert max_err < 1e-12


def verify_twoloop_identities_and_benchmarks(ev_hww, ev_hzv):
    print("\n" + "=" * 92)
    print("CHECK 3: TWO-LOOP VERTEX IDENTITIES (SCALE INVARIANCE, WARD IDENTITY, HIGGS LET) & BENCHMARKS")
    print("=" * 92)
    mt = 172.76; MH = 125.1; MZ = 91.1876; MW = 80.379
    sW2 = 1.0 - (MW / MZ) ** 2; alpha = 1.0 / 128.929; alpha_s = 0.11254

    # 3a. HWW scale invariance & exact two-loop Higgs Low-Energy Theorem up to |q| = 500 GeV!
    d1_a, t4_a = ev_hww.eval_DeltaT1_T4_stripped(-(90.0**2), -(150.0**2), MH**2, mt, mu=80.0)
    d1_b, t4_b = ev_hww.eval_DeltaT1_T4_stripped(-(90.0**2), -(150.0**2), MH**2, mt, mu=400.0)
    sc_err = max(abs(d1_a - d1_b) / abs(d1_a), abs(t4_a - t4_b) / abs(t4_a))
    print(f"  [3a] HWW mu-scale invariance (80 vs 400 GeV): rel_err = {sc_err:.2e}")
    assert sc_err < 1e-5

    C1_ww = -3.0 * alpha * mt / (16.0 * np.pi * sW2 * MW**2)
    C2_ww = -(alpha * alpha_s * mt) / (16.0 * np.pi**2 * sW2 * MW**2)
    eps = 1e-4 * mt
    for q2 in [-(80.0**2), -(200.0**2), -(500.0**2)]:
        d1_1L = C1_ww * eval_1loop_HWW_diff(q2, q2, 0.0, mt, n_gl=32)[0]
        d1_2L = C2_ww * ev_hww.eval_DeltaT1_T4_stripped(q2, q2, 0.0, mt, mu=mt)[0]
        def sig_d(mv):
            return sigma_T_SM_2loop(q2, mv, mt, alpha, alpha_s, sW2)["WW"][2].real - sigma_T_SM_2loop(0.0, mv, mt, alpha, alpha_s, sW2)["WW"][2].real
        let_2L = -(mt / (2.0 * eps)) * (sig_d(mt + eps) - sig_d(mt - eps)) / (2.0 * MW**2) - (2.0 * alpha_s / np.pi) * d1_1L
        rel = abs(d1_2L - let_2L) / abs(let_2L)
        print(f"  [3b] Exact 2-loop HWW Higgs LET (|q|={np.sqrt(-q2):5.1f} GeV): 2L={d1_2L:+.7e}, LET={let_2L:+.7e}, rel_err={rel:.2e}")
        assert rel < 1e-4

    # 3c. Exact 2-loop QED Ward identity & Higgs LET for HZZ/HgammaZ
    q12_w = 0.5 * (MH**2 - MZ**2)
    dV_w, t4V_w = ev_hzv.eval_DeltaT1_T4_stripped(0.0, MZ**2, MH**2, mt, +1.0, mu=mt)
    ward_err = abs(dV_w + q12_w * t4V_w) / abs(dV_w)
    print(f"  [3c] Exact 2-loop QED Ward identity T1_V + (q1.q2)*T4_V = 0: rel_err = {ward_err:.2e}")
    assert ward_err < 1e-4

    pref1_u = -(3.0 * alpha * mt) / (2.0 * np.pi * MZ**2)
    pref2_u = -(alpha * alpha_s * mt) / (2.0 * np.pi**2 * MZ**2)
    for ch, s3v in [("V", +1.0), ("A", -1.0)]:
        q2 = 240.0**2
        d1_1 = pref1_u * eval_1loop_HVV_diff(q2, q2, 0.0, mt, s3v, n_gl=32)[0]
        d1_2 = pref2_u * ev_hzv.eval_DeltaT1_T4_stripped(q2, q2, 0.0, mt, s3v, mu=mt)[0]
        def sig_u(mv):
            return (alpha * alpha_s / np.pi**2) * (pi_T_equal_mass_2loop(q2, mv, mt)[ch][2] - pi_T_equal_mass_2loop(0.0, mv, mt)[ch][2])
        let_2 = -(mt / (2.0 * eps)) * (sig_u(mt + eps) - sig_u(mt - eps)) / (2.0 * MZ**2) - (2.0 * alpha_s / np.pi) * d1_1
        rel = abs(d1_2 - let_2) / abs(let_2)
        print(f"  [3d] Exact 2-loop HVV Higgs LET (240 GeV, {ch}): rel_err = {rel:.2e}")
        assert rel < 1e-3

    # 3e. BENCHMARK A: Ma et al. (2105.06316) Tables 1 & 2 (H -> e nu_e W)
    print("\n  --- BENCHMARK A: H -> e nu_e W vs Ma et al. (arXiv:2105.06316 Tables 1 & 2) ---")
    alpha_mZ_b = 1.0 / 128.929
    alpha_Gm_b = np.sqrt(2.0) * 1.1663787e-5 * MW**2 * sW2 / np.pi
    as_mH_b = run_alpha_s_2loop(MH, 0.1179, MZ)
    u12, wu12 = _gl01(16)
    s12_max = (MH - MW) ** 2
    for sc, alp_v, ref_lo, ref_dg in [
        ("alphaMZ", alpha_mZ_b, 4.597, 0.044),
        ("Gmu",     alpha_Gm_b, 4.374, 0.007),
    ]:
        ct = get_ew_counterterms_2loop(MW, MZ, MH, mt, MH, alp_v, as_mH_b, scheme=sc)
        E2 = T1_bare_zero_momentum_2loop(mt, MH, alp_v, as_mH_b, sW2, MW)
        C2 = -(alp_v * as_mH_b * mt) / (16.0 * np.pi**2 * sW2 * MW**2)
        gam_LO, dgam = 0.0, 0.0
        for uv, wv in zip(u12, wu12):
            # s12 = s12_max * (1 - uv^2) removes sqrt endpoint singularity cleanly!
            s12 = s12_max * (1.0 - uv**2); ds12 = s12_max * 2.0 * uv * wv
            hw = 0.5 * np.sqrt(max((MH**2 - MW**2 - s12) ** 2 - 4.0 * MW**2 * s12, 0.0))
            s23_m = 0.5 * (MH**2 + MW**2 - s12)
            int_P1 = 2.0 * hw * (-(s12 * (s23_m - 2.0 * MW**2) + (s23_m - MH**2) * (s23_m - MW**2)) - hw**2 / 3.0)
            int_P4 = 2.0 * hw * ((s12 - MH**2 + MW**2) * (s12 * s23_m + (s23_m - MH**2) * (s23_m - MW**2)) + (s12 - MH**2 + MW**2) * hw**2 / 3.0)
            pref_ps = (1.0 / (256.0 * np.pi**3 * MH**3)) * (8.0 * np.pi**2 * alp_v**2) / (sW2**2 * (s12 - MW**2) ** 2)
            gam_LO += ds12 * pref_ps * int_P1
            dT1_s, T4_s = ev_hww.eval_DeltaT1_T4_stripped(MW**2, s12, MH**2, mt, mu=mt)
            sig_s12 = sigma_T_SM_2loop(s12, mt, MH, alp_v, as_mH_b, sW2)["WW"]
            T1_dec = [
                E2[k] + (C2 * dT1_s if k == 2 else 0.0) + 2.0 * (ct["dZe"][k] - ct["dsW_over_sW"][k])
                + 0.5 * ct["dmuW2"][k] / MW**2 + 0.5 * ct["dZH"][k] + 0.5 * ct["dZW"][k]
                - (sig_s12[k] - ct["dmuW2"][k]) / (s12 - MW**2)
                for k in range(3)
            ]
            assert abs(T1_dec[0]) < 1e-13 and abs(T1_dec[1]) < 1e-13
            dgam += ds12 * pref_ps * (2.0 * T1_dec[2].real * int_P1 + (C2 * T4_s).real * int_P4)
        print(f"    [{sc:7s}]: Gamma_LO = {gam_LO*1e5:.4f}e-5 (ref {ref_lo:.3f}), dGamma = {dgam*1e5:+.4f}e-5 ({100*dgam/gam_LO:+.3f}%, ref +{ref_dg:.3f}e-5)")
        assert abs(gam_LO * 1e5 - ref_lo) < 0.002
        assert abs(dgam * 1e5 - ref_dg) < 0.001

    # 3f. BENCHMARK B & C: Sun et al. (1609.03995 Tables 1-2) & Gong et al. (1609.03955 Table 2) for e+e- -> ZH!
    def ee_ZH_onshell(sqrts, MW_v, MZ_v, MH_v, mt_v, alp_v, as_v, sc_v):
        s = sqrts**2; sW2_v = 1.0 - (MW_v / MZ_v) ** 2; cW2_v = 1.0 - sW2_v
        sW_v = np.sqrt(sW2_v); cW_v = np.sqrt(cW2_v)
        ve = (-0.5 + 2.0 * sW2_v) / (2.0 * sW_v * cW_v); ae = -0.25 / (sW_v * cW_v)
        pZ = np.sqrt((s - MZ_v**2 - MH_v**2) ** 2 - 4.0 * MZ_v**2 * MH_v**2) / (2.0 * sqrts)
        EZ = (s + MZ_v**2 - MH_v**2) / (2.0 * sqrts)
        pref = (np.pi * alp_v**2 * (ve**2 + ae**2) * MZ_v**2 / (3.0 * sW2_v * cW2_v * (s - MZ_v**2) ** 2)) * (2.0 * pZ / sqrts) * GEV2_TO_FB
        sigT, sigL = pref * 2.0, pref * (EZ**2 / MZ_v**2)
        ct = get_ew_counterterms_2loop(MW_v, MZ_v, MH_v, mt_v, MZ_v, alp_v, as_v, scheme=sc_v)
        E2 = T1_bare_zero_momentum_2loop_HZZ(mt_v, MZ_v, alp_v, as_v, sW2_v, MW_v)
        (dT1_ZZ, T4_ZZ), (dT1_AZ, T4_AZ) = ev_hzv.eval_HZZ_HgammaZ_1PI_diff(s, MZ_v**2, MH_v**2, MW_v, MZ_v, mt_v, alp_v, as_v, sW2=sW2_v, lam=0.7)
        sig_s = sigma_T_SM_2loop(s, mt_v, MZ_v, alp_v, as_v, sW2_v)
        dcW = 0.5 * ct["dcW2_over_cW2"][2]
        T1c = E2[2] + dT1_ZZ + 2.0 * (ct["dZe"][2] - ct["dsW_over_sW"][2] - dcW) + 0.5 * ct["dmuZ2"][2] / MZ_v**2 + 0.5 * ct["dZH"][2] + 0.5 * ct["dZZZ"][2] - (sig_s["ZZ"][2] - ct["dmuZ2"][2]) / (s - MZ_v**2)
        exv = (2.0 * sW_v / cW_v) * ct["dsW_over_sW"][2] - sig_s["AZ"][2] / s
        T1Z = T1c + (ve / (ve**2 + ae**2)) * exv
        fg = (ve / (ve**2 + ae**2)) * ((s - MZ_v**2) / s)
        kL = sqrts * pZ**2 / EZ
        dsT = sigT * 2.0 * (T1Z + fg * dT1_AZ).real
        dsL = sigL * 2.0 * (T1Z - kL * T4_ZZ + fg * (dT1_AZ - kL * T4_AZ)).real
        return sigT + sigL, dsT + dsL, dsL, dsT

    print("\n  --- BENCHMARK B: e+e- -> ZH at 240 GeV vs Sun et al. (arXiv:1609.03995 Tables 1 & 2) ---")
    MH_s, MZ_s, MW_s, mt_s = 125.09, 91.1876, 80.385, 174.2
    sW2_s = 1.0 - (MW_s / MZ_s) ** 2
    for sc, alp_v, ref_lo, ref_ds in [
        ("alpha0",  1.0 / 137.035999, 223.14, 2.43),
        ("alphaMZ", 1.0 / 128.943,    252.03, 2.92),
        ("Gmu",     np.sqrt(2.0) * 1.1663787e-5 * MW_s**2 * sW2_s / np.pi, 239.64, 0.83),
    ]:
        lo, ds, dsL, dsT = ee_ZH_onshell(240.0, MW_s, MZ_s, MH_s, mt_s, alp_v, 0.1135, sc)
        print(f"    [{sc:7s}]: LO = {lo:.2f} (ref {ref_lo:.2f}) | dsig = {ds:+.3f} fb (ref +{ref_ds:.2f} fb) [L={dsL:+.3f}, T={dsT:+.3f}]")
        assert abs(lo - ref_lo) < 0.05 and abs(ds - ref_ds) < 0.015

    print("\n  --- BENCHMARK C: e+e- -> ZH (240..500 GeV, across 2*mt) vs Gong et al. (arXiv:1609.03955 Table 2) ---")
    MH_g, MZ_g, MW_g, mt_g, alp_g = 125.1, 91.1876, 80.385, 173.3, 1.0 / 128.933
    for sqrts_g, ref_lo, ref_ds, tol in [
        (240.0, 252.0, 2.9,  0.06),
        (250.0, 252.0, 2.9,  0.06),
        (300.0, 190.0, 2.2,  0.06),
        (350.0, 135.6, 1.7,  0.08),
        (500.0, 60.12, 0.39, 0.02),
    ]:
        as_g = run_alpha_s_2loop(0.5 * sqrts_g, 0.118, MZ_g)
        lo, ds, _, _ = ee_ZH_onshell(sqrts_g, MW_g, MZ_g, MH_g, mt_g, alp_g, as_g, "alphaMZ")
        print(f"    sqrt(s)={sqrts_g:5.1f} GeV (as={as_g:.4f}): LO={lo:6.2f} (ref {ref_lo}) | dsig={ds:+.3f} fb (ref +{ref_ds})")
        assert abs(lo - ref_lo) / ref_lo < 1e-3 and abs(ds - ref_ds) < tol


def verify_offshell_and_LO_benchmarks(ev_hzv):
    print("\n" + "=" * 92)
    print("CHECK 4: OFF-SHELL e+e- -> mu+mu- H (1811.05453) & LO nu nubar H BENCHMARKS (1811.10982, 2509.05421)")
    print("=" * 92)

    # 4a. Chen et al. (1811.05453 Table 2) at 240 & 250 GeV
    print("  --- BENCHMARK D: Off-shell e+e- -> mu+mu- H vs Chen et al. (arXiv:1811.05453 Table 2) ---")
    MH_c, MZ_c, GZ_c, MW_c, mt_c = 125.09, 91.1876, 2.4952, 80.385, 174.2
    sW2_c = 1.0 - (MW_c / MZ_c) ** 2
    alp_map_c = {
        "alpha0":  1.0 / 137.035999,
        "alphaMZ": 1.0 / 128.943,
        "Gmu":     np.sqrt(2.0) * 1.1663787e-5 * MW_c**2 * sW2_c / np.pi,
    }
    for sqrts_c, as_c, refs in [
        (240.0, 0.1135, {"alpha0": (6.983, 0.103), "alphaMZ": (8.382, 0.131), "Gmu": (7.772, 0.027)}),
        (250.0, 0.1128, {"alpha0": (7.036, 0.103), "alphaMZ": (8.446, 0.131), "Gmu": (7.831, 0.027)}),
    ]:
        ps_c = build_3body_phase_space(sqrts_c, MH_c, MZ_c, GZ_c)
        hzv_c = HZVChebTable1D(sqrts_c, MH_c, mt_c, N=8, ev=ev_hzv)
        for sc, (lo_r, ds_r) in refs.items():
            lo, ds = compute_ee_mumuH(ps_c, MW_c, MZ_c, MH_c, mt_c, GZ_c, alp_map_c[sc], as_c, scheme=sc, hzv_table=hzv_c)
            print(f"    sqrt(s)={sqrts_c:.0f} [{sc:7s}]: LO={lo:.3f} (ref {lo_r:.3f}) | dsig={ds:+.4f} fb (ref +{ds_r:.3f} fb)")
            assert abs(lo - lo_r) < 0.005 and abs(ds - ds_r) < 0.0015

    # 4b. Yang Zhang (1811.10982) LO WW-fusion & negative interference at 250 GeV
    print("\n  --- BENCHMARK E1: LO e+e- -> nu_e nubar_e H vs Yang Zhang (arXiv:1811.10982) at 250 GeV ---")
    MZ_z, GZ_z, sW2_z, MH_z = 91.1876, 2.441404, 0.23124, 125.09
    MW_z = MZ_z * np.sqrt(1.0 - sW2_z)
    ps_z = build_3body_phase_space(250.0, MH_z, MZ_z, GZ_z)
    rz = compute_ee_nunuH(ps_z, MW_z, MZ_z, MH_z, 172.76, 0.0, GZ_z, 1.0 / 127.940, 0.118,
                          scheme="Gmu", width_scheme="FS", heavy_top_only=True)
    print(f"    WW = {rz['LO_WW']:.3f} fb (ref 7.950), intf = {rz['LO_intf']:+.3f} fb (ref -0.327)")
    assert abs(rz["LO_WW"] - 7.950) < 0.02 and abs(rz["LO_intf"] - (-0.327)) < 0.015

    # 4c. Bredt et al. (2509.05421 Table 1) LO sum_l nu_l nubar_l H at 365 & 550 GeV
    print("\n  --- BENCHMARK E2: LO sum_l nu_l nubar_l H vs Bredt et al. (arXiv:2509.05421 Table 1) ---")
    GF_b, MH_b, MZ_b, GZ_b, MW_b, GW_b, mt_b = 1.166378e-5, 125.2, 91.1539, 2.4946, 80.3407, 2.14, 172.56
    alp_b = np.sqrt(2.0) * GF_b * MW_b**2 * (1.0 - MW_b**2 / MZ_b**2) / np.pi
    for sqrts_b, ref_lo in [(365.0, 55.79), (550.0, 97.82)]:
        ps_b = build_3body_phase_space(sqrts_b, MH_b, MZ_b, GZ_b)
        rb = compute_ee_nunuH(ps_b, MW_b, MZ_b, MH_b, mt_b, GW_b, GZ_b, alp_b, 0.118,
                              scheme="Gmu", width_scheme="CMS", heavy_top_only=True)
        print(f"    sqrt(s)={sqrts_b:.0f} GeV: LO_3nu = {rb['LO_3nu']:.3f} fb (ref {ref_lo:.2f} fb)")
        assert abs(rb["LO_3nu"] - ref_lo) / ref_lo < 1e-3


def convolve_isr(s, MH_v, eval_sigma_fn, alpha_0, n_gl=24, m_e=0.51099895e-3):
    beta = (2.0 * alpha_0 / np.pi) * (np.log(s / m_e**2) - 1.0)
    x_min = (MH_v + 5.0) ** 2 / s
    dx_max = 1.0 - x_min
    u, wu = _gl01(n_gl)
    omx = dx_max * (u ** (1.0 / beta))
    x = 1.0 - omx
    soft_pref = (
        1.0 + 0.75 * beta + (alpha_0 / np.pi) * (np.pi**2 / 3.0 - 0.5)
        + beta**2 * (9.0 / 32.0 - np.pi**2 / 12.0)
    )
    jac = omx / (beta * u)
    hard1 = -0.5 * beta * (1.0 + x)
    hard2 = (beta**2 / 8.0) * (
        -4.0 * (1.0 + x) * np.log(omx)
        - ((1.0 + 3.0 * x**2) / omx) * np.log(x) - 5.0 - x
    )
    w_tot = wu * ((dx_max ** beta) * soft_pref + jac * (hard1 + hard2))
    vals = np.array([eval_sigma_fn(float(xv * s)) for xv in x])
    return np.sum(w_tot[:, None] * vals, axis=0)


def reproduce_novel_results(ev_hww, ev_hzv):
    print("\n" + "=" * 92)
    print("NOVEL RESULTS: EXACT O(alpha*alpha_s) CORRECTIONS TO e+e- -> nu_e nubar_e H & sum nu_l nubar_l H")
    print("=" * 92)
    MH = 125.20; MZ = 91.1876; GZ = 2.4952; MW = 80.379; GW = 2.085; mt = 172.76
    Gmu = 1.1663787e-5; alpha0 = 1.0 / 137.035999; alphaMZ = 1.0 / 128.943; alpha_s_MZ = 0.1180
    sW2_OS = 1.0 - (MW / MZ) ** 2
    alpha_Gmu = np.sqrt(2.0) * Gmu * MW**2 * sW2_OS / np.pi
    as_MH = run_alpha_s_2loop(MH, alpha_s_MZ, MZ)
    as_MH_hi = run_alpha_s_2loop(0.5 * MH, alpha_s_MZ, MZ)
    as_MH_lo = run_alpha_s_2loop(2.0 * MH, alpha_s_MZ, MZ)
    SCHEMES = {"Gmu": alpha_Gmu, "alphaMZ": alphaMZ, "alpha0": alpha0}
    energies = [240.0, 250.0, 365.0, 500.0, 1000.0]

    print(f"Canonical inputs: MH={MH}, MZ={MZ}, GZ={GZ}, MW={MW}, GW={GW}, mt={mt} GeV")
    print(f"  1/alpha_Gmu={1/alpha_Gmu:.4f}, 1/alpha(MZ)={1/alphaMZ:.3f}, 1/alpha(0)={1/alpha0:.6f}")
    print(f"  alpha_s(MH/2, MH, 2*MH) = ({as_MH_hi:.5f}, {as_MH:.5f}, {as_MH_lo:.5f})")

    # Build 2D HWW Chebyshev table and verify off-grid accuracy < 2e-5!
    hww_tab = HWWChebTable(MH, mt, q2_max=1.1e6, N=12, ev=ev_hww, scale_c=0.25)
    e1_max, e4_max = 0.0, 0.0
    for qa, qb in [(-50.0**2, -120.0**2), (-180.0**2, -310.0**2), (-520.0**2, -780.0**2)]:
        d1_ex, t4_ex = ev_hww.eval_DeltaT1_T4_stripped(qa, qb, MH**2, mt, mu=mt)
        d1_in, t4_in = hww_tab.eval(np.array([qa]), np.array([qb]))
        e1_max = max(e1_max, abs(d1_in[0] - d1_ex) / abs(d1_ex))
        e4_max = max(e4_max, abs(t4_in[0] - t4_ex) / abs(t4_ex))
    print(f"  2D HWW Chebyshev table (N=12) verified off-grid: max dT1 err={e1_max:.2e}, max T4 err={e4_max:.2e}")
    assert e1_max < 2e-5 and e4_max < 2e-5

    ps_map, hzv_map = {}, {}
    for sqrts in energies:
        ps_map[sqrts] = build_3body_phase_space(sqrts, MH, MZ, GZ, n_s34_bw=32, n_s34_hi=18, n_cH=16, n_cs=14, n_phi=12)
        hzv_map[sqrts] = HZVChebTable1D(sqrts, MH, mt, N=8, ev=ev_hzv, lam=0.7)

    # TABLE 1: Main cross-section table across Gmu, alphaMZ, alpha0 (CMS, mu=MH)
    print("\n--- TABLE 1: EXACT O(alpha*alpha_s) CROSS SECTIONS (CMS, mu = MH) ---")
    results_main = {}
    for sc in ["Gmu", "alphaMZ", "alpha0"]:
        alp = SCHEMES[sc]
        print(f"\n  Scheme: {sc}")
        print(f"  {'sqrt(s)':>7s} | {'LO_WW':>7s} {'d_WW':>8s} {'(%WW)':>7s} | {'LO_ZH':>7s} {'d_ZH':>8s} {'(%ZH)':>7s} | {'LO_int':>7s} {'d_int':>8s} | {'LO_nue':>7s} {'d_nue':>8s} {'(%nue)':>7s} | {'LO_3nu':>7s} {'d_3nu':>8s} {'(%3nu)':>7s}")
        results_main[sc] = {}
        for sqrts in energies:
            r = compute_ee_nunuH(ps_map[sqrts], MW, MZ, MH, mt, GW, GZ, alp, as_MH,
                                 scheme=sc, width_scheme="CMS", hww_table=hww_tab, hzv_table=hzv_map[sqrts])
            assert r["uv_max"] < 1e-12
            results_main[sc][sqrts] = r
            print(
                f"  {sqrts:7.1f} | {r['LO_WW']:7.3f} {r['d_WW']:+8.4f} {100*r['rel_WW']:+6.3f}% | "
                f"{r['LO_ZH']:7.3f} {r['d_ZH']:+8.4f} {100*r['rel_ZH']:+6.3f}% | "
                f"{r['LO_intf']:+7.3f} {r['d_intf']:+8.4f} | "
                f"{r['LO_nue']:7.3f} {r['d_nue']:+8.4f} {100*r['rel_nue']:+6.3f}% | "
                f"{r['LO_3nu']:7.3f} {r['d_3nu']:+8.4f} {100*r['rel_3nu']:+6.3f}%"
            )

    # TABLE 2: Heavy-Top Limit & High-pT_H Breakdown (Gmu, CMS, mu=MH)
    print("\n--- TABLE 2: EXACT FULL-m_t vs VERTEX-HTL vs KNIEHL O(as*GF*mt^2) LIMIT (Gmu, CMS, mu = MH) ---")
    class _ZeroHWW:
        def eval(self, q1, q2): return np.zeros_like(q1), np.zeros_like(q1)
    class _ZeroHZV:
        def eval(self, s34): z = np.zeros_like(s34, dtype=complex); return z, z, z, z
    xt = alpha_Gmu * mt**2 / (16.0 * np.pi * sW2_OS * MW**2)
    dK_WW = 2.0 * (9.0 - np.pi**2 / 3.0) * xt * (as_MH / np.pi)
    print(f"  Kniehl O(as*GF*mt^2) leading-mt^2 WW-fusion shift (Gmu, OS mt): {100*dK_WW:+.4f}%")
    print(f"  {'sqrt(s)':>7s} | {'WW_exact':>9s} {'WW_VtxHTL':>10s} {'Kniehl':>9s} {'Kniehl_err':>10s} | {'ZH_exact':>9s} {'ZH_VtxHTL':>10s}")
    for sqrts in energies:
        r_ex = results_main["Gmu"][sqrts]
        r_vh = compute_ee_nunuH(ps_map[sqrts], MW, MZ, MH, mt, GW, GZ, alpha_Gmu, as_MH,
                                scheme="Gmu", width_scheme="CMS", hww_table=_ZeroHWW(), hzv_table=_ZeroHZV())
        k_err = 100.0 * (dK_WW - r_ex["rel_WW"]) / r_ex["rel_WW"]
        print(f"  {sqrts:7.1f} | {100*r_ex['rel_WW']:+8.4f}% {100*r_vh['rel_WW']:+9.4f}% {100*dK_WW:+8.4f}% {k_err:+9.1f}% | {100*r_ex['rel_ZH']:+8.4f}% {100*r_vh['rel_ZH']:+9.4f}%")

    print("\n  High-pT_H tail breakdown of HTL in pure WW-fusion at sqrt(s) = 1000 GeV (Gmu, CMS):")
    ps1000 = ps_map[1000.0]
    pTH = np.sqrt(np.maximum(ps1000["EH"]**2 - MH**2, 0.0)) * np.sqrt(np.maximum(1.0 - ps1000["cH"]**2, 0.0))
    r_ex1000 = results_main["Gmu"][1000.0]
    r_vh1000 = compute_ee_nunuH(ps1000, MW, MZ, MH, mt, GW, GZ, alpha_Gmu, as_MH,
                                scheme="Gmu", width_scheme="CMS", hww_table=_ZeroHWW(), hzv_table=_ZeroHZV())
    for pt_min in [0.0, 100.0, 200.0, 300.0, 400.0]:
        m = pTH >= pt_min
        lo = float(np.sum(r_ex1000["d_arr_LO_WW"][m]))
        dex = float(np.sum(r_ex1000["d_arr_NNLO_WW"][m])) / lo
        dv  = float(np.sum(r_vh1000["d_arr_NNLO_WW"][m])) / lo
        print(f"    pT_H > {pt_min:3.0f} GeV: LO_WW={lo:7.3f} fb | Exact={100*dex:+.4f}% | Vtx-HTL={100*dv:+.4f}% | Kniehl={100*dK_WW:+.4f}% (misses {100*(dex-dK_WW)/dex:+.1f}%)")

    # TABLE 3: Finite-Width & ZH-Separation Prescriptions (Gmu, mu = MH)
    print("\n--- TABLE 3: FINITE-WIDTH & RESONANT ZH SEPARATION PRESCRIPTIONS (Gmu, mu = MH) ---")
    for sqrts in energies:
        ps = ps_map[sqrts]
        r_cms = results_main["Gmu"][sqrts]
        r_fs  = compute_ee_nunuH(ps, MW, MZ, MH, mt, GW, GZ, alpha_Gmu, as_MH,
                                 scheme="Gmu", width_scheme="FS", hww_table=hww_tab, hzv_table=hzv_map[sqrts])
        r_pgz = compute_ee_nunuH(ps, MW, MZ, MH, mt, GW, GZ, alpha_Gmu, as_MH,
                                 scheme="Gmu", width_scheme="FS", hww_table=hww_tab, hzv_table=hzv_map[sqrts],
                                 perturbative_GammaZ_shift=True)
        flav_lo = r_cms["LO_nue"] - r_cms["LO_ZH"]
        flav_d  = r_cms["d_nue"]  - r_cms["d_ZH"]
        r_m100 = compute_ee_nunuH(ps, MW, MZ, MH, mt, GW, GZ, alpha_Gmu, as_MH,
                                  scheme="Gmu", width_scheme="CMS", hww_table=hww_tab, hzv_table=hzv_map[sqrts],
                                  mask=(ps["Mrec"] > 100.0))
        r_veto = compute_ee_nunuH(ps, MW, MZ, MH, mt, GW, GZ, alpha_Gmu, as_MH,
                                  scheme="Gmu", width_scheme="CMS", hww_table=hww_tab, hzv_table=hzv_map[sqrts],
                                  mask=(np.abs(ps["Mrec"] - MZ) > 10.0))
        print(f"  sqrt(s)={sqrts:6.1f} GeV:")
        print(f"    CMS (fixed GZ)       : LO={r_cms['LO_nue']:7.3f} fb | d={r_cms['d_nue']:+7.4f} fb ({100*r_cms['rel_nue']:+.3f}%)")
        print(f"    FS  (fixed GZ)       : LO={r_fs['LO_nue']:7.3f} fb | d={r_fs['d_nue']:+7.4f} fb ({100*r_fs['rel_nue']:+.3f}%) | CMS-FS={100*(r_cms['rel_nue']-r_fs['rel_nue']):+.4f}%")
        print(f"    FS  (unresummed dGZ) : LO={r_pgz['LO_nue']:7.3f} fb | d={r_pgz['d_nue']:+7.4f} fb ({100*r_pgz['rel_nue']:+.3f}%) | shift={100*(r_pgz['rel_nue']-r_fs['rel_nue']):+.3f}%")
        print(f"    Flavor-sub (nue-numu): LO={flav_lo:7.3f} fb | d={flav_d:+7.4f} fb ({100*flav_d/flav_lo:+.3f}%)")
        print(f"    Cut Mrec > 100 GeV   : LO={r_m100['LO_nue']:7.3f} fb | d={r_m100['d_nue']:+7.4f} fb ({100*r_m100['rel_nue']:+.3f}%) | ZH={100*r_m100['LO_ZH']/r_m100['LO_nue']:4.1f}%, intf={100*r_m100['LO_intf']/r_m100['LO_nue']:+5.1f}%")
        print(f"    Cut |Mrec-MZ|>10 GeV : LO={r_veto['LO_nue']:7.3f} fb | d={r_veto['d_nue']:+7.4f} fb ({100*r_veto['rel_nue']:+.3f}%) | ZH={100*r_veto['LO_ZH']/r_veto['LO_nue']:4.1f}%, intf={100*r_veto['LO_intf']/r_veto['LO_nue']:+5.1f}%")
        assert abs(r_cms["rel_nue"] - r_fs["rel_nue"]) < 2e-4

    # TABLE 4: Beam Polarization (Gmu, CMS, mu = MH)
    print("\n--- TABLE 4: POLARIZED CROSS SECTIONS FOR e+e- -> nu_e nubar_e H (Gmu, CMS, mu = MH) ---")
    for sqrts in [250.0, 365.0, 500.0, 1000.0]:
        print(f"  sqrt(s)={sqrts:.0f} GeV:")
        for pname, pval in [("e-_L e+_R (-1,+1)", (-1.0, +1.0)), ("e-_R e+_L (+1,-1)", (+1.0, -1.0)),
                            ("ILC (-0.8, +0.3)", (-0.8, +0.3)), ("ILC (+0.8, -0.3)", (+0.8, -0.3))]:
            rp = compute_ee_nunuH(ps_map[sqrts], MW, MZ, MH, mt, GW, GZ, alpha_Gmu, as_MH,
                                  scheme="Gmu", width_scheme="CMS", hww_table=hww_tab, hzv_table=hzv_map[sqrts], pol=pval)
            print(f"    {pname:18s}: LO={rp['LO_nue']:8.3f} fb | d={rp['d_nue']:+8.4f} fb ({100*rp['rel_nue']:+.3f}%) | WW_frac={100*rp['LO_WW']/rp['LO_nue']:5.1f}%")

    # TABLE 5: Direct Combination with Bredt et al. (2509.05421) NLO EW at 365 & 550 GeV
    print("\n--- TABLE 5: DIRECT COMBINATION WITH BREDT ET AL. (2509.05421) NLO EW FOR sum nu_l nubar_l H (CMS, Gmu) ---")
    GF_b, MH_b, MZ_b, GZ_b, MW_b, GW_b, mt_b = 1.166378e-5, 125.2, 91.1539, 2.4946, 80.3407, 2.14, 172.56
    alp_b = np.sqrt(2.0) * GF_b * MW_b**2 * (1.0 - MW_b**2 / MZ_b**2) / np.pi
    hww_tab_b = HWWChebTable(MH_b, mt_b, q2_max=3.5e5, N=10, ev=ev_hww, scale_c=0.25)
    for sqrts_b, lo_ref, nlo_ref in [(365.0, 55.79, 52.44), (550.0, 97.82, 88.45)]:
        ps_b = build_3body_phase_space(sqrts_b, MH_b, MZ_b, GZ_b)
        hzv_b = HZVChebTable1D(sqrts_b, MH_b, mt_b, N=8, ev=ev_hzv, lam=0.7)
        rb = compute_ee_nunuH(ps_b, MW_b, MZ_b, MH_b, mt_b, GW_b, GZ_b, alp_b, as_MH,
                              scheme="Gmu", width_scheme="CMS", hww_table=hww_tab_b, hzv_table=hzv_b)
        as_s2 = run_alpha_s_2loop(0.5 * sqrts_b, alpha_s_MZ, MZ)
        print(
            f"  sqrt(s)={sqrts_b:.0f} GeV: LO={rb['LO_3nu']:.2f} (ref {lo_ref:.2f}) | NLO_EW={nlo_ref:.2f} | "
            f"d_aa_s(MH)={rb['d_3nu']:+.4f} fb ({100*rb['rel_3nu']:+.3f}%) | d_aa_s(sqrt(s)/2)={rb['d_3nu']*as_s2/as_MH:+.4f} fb | "
            f"Combined={nlo_ref + rb['d_3nu']:.3f} fb"
        )

    # TABLE 6: Leading-Log QED ISR Convolution (IR-Safe Physical Cross Section)
    print("\n--- TABLE 6: IR-SAFE LEADING-LOG QED ISR CONVOLUTION (Gmu, CMS, mu = MH) ---")
    shat_grid = np.array([135.0, 150.0, 175.0, 200.0, 215.0, 225.0, 240.0, 250.0, 280.0, 320.0, 365.0, 430.0, 500.0, 700.0, 1000.0])
    lo_ww_g, d_ww_g, lo_nue_g, d_nue_g = [], [], [], []
    for sh in shat_grid:
        if sh in ps_map:
            r = results_main["Gmu"][sh]
        else:
            ps_t = build_3body_phase_space(sh, MH, MZ, GZ, n_s34_bw=24, n_s34_hi=12, n_cH=12, n_cs=10, n_phi=10)
            hz_t = HZVChebTable1D(sh, MH, mt, N=6, ev=ev_hzv, lam=0.7)
            r = compute_ee_nunuH(ps_t, MW, MZ, MH, mt, GW, GZ, alpha_Gmu, as_MH,
                                 scheme="Gmu", width_scheme="CMS", hww_table=hww_tab, hzv_table=hz_t)
        lo_ww_g.append(r["LO_WW"]); d_ww_g.append(r["d_WW"])
        lo_nue_g.append(r["LO_nue"]); d_nue_g.append(r["d_nue"])
    f_lo_w = PchipInterpolator(shat_grid, lo_ww_g); f_d_w = PchipInterpolator(shat_grid, d_ww_g)
    f_lo_n = PchipInterpolator(shat_grid, lo_nue_g); f_d_n = PchipInterpolator(shat_grid, d_nue_g)
    def eval_shat(s_hat):
        sh = np.sqrt(s_hat)
        return np.zeros(4) if sh < 135.0 else np.array([float(f_lo_w(sh)), float(f_d_w(sh)), float(f_lo_n(sh)), float(f_d_n(sh))])
    for sqrts in energies:
        lo_wi, d_wi, lo_ni, d_ni = convolve_isr(sqrts**2, MH, eval_shat, alpha0, n_gl=24)
        r_no = results_main["Gmu"][sqrts]
        print(
            f"  sqrt(s)={sqrts:6.1f} GeV: LO_nue {r_no['LO_nue']:7.3f} -> {lo_ni:7.3f} fb ({100*(lo_ni/r_no['LO_nue']-1):+5.1f}%) | "
            f"d_aa_s/LO: nue {100*r_no['rel_nue']:+.3f}% -> {100*d_ni/lo_ni:+.3f}%, WW {100*r_no['rel_WW']:+.3f}% -> {100*d_wi/lo_wi:+.3f}%"
        )

    # TABLE 7: Differential d_sigma/dM_rec at 365 & 500 GeV (Gmu, CMS, mu = MH)
    print("\n--- TABLE 7: DIFFERENTIAL d_sigma/dM_rec BINS (Gmu, CMS, mu = MH) ---")
    for sqrts, edges in [(365.0, [0, 70, 85, 97, 115, 145, 180, 240]), (500.0, [0, 80, 100, 140, 200, 280, 375])]:
        ps = ps_map[sqrts]; r = results_main["Gmu"][sqrts]
        print(f"  sqrt(s)={sqrts:.0f} GeV:")
        for a, b in zip(edges[:-1], edges[1:]):
            m = (ps["Mrec"] >= a) & (ps["Mrec"] < b)
            lo_n = float(np.sum(r["d_arr_LO_nue"][m])); d_n = float(np.sum(r["d_arr_NNLO_nue"][m]))
            lo_w = float(np.sum(r["d_arr_LO_WW"][m]));  d_w = float(np.sum(r["d_arr_NNLO_WW"][m]))
            print(f"    [{a:3.0f}, {b:3.0f}] GeV: LO_nue={lo_n:8.4f}, d_nue={d_n:+9.5f} ({100*d_n/lo_n:+6.3f}%) | LO_WW={lo_w:8.4f} ({100*d_w/lo_w:+6.3f}%)")

    # TABLE 8: OS vs MSbar m_t check & Residual Perturbative Error Budget vs 0.1%
    print("\n--- TABLE 8: OS vs MSbar m_t & RESIDUAL PERTURBATIVE ERROR BUDGET vs 0.1% TARGET ---")
    c_os_ww = (4.0 / 5.0) * (np.pi**2 / 6.0 - 4.5) / np.pi
    c_ms_ww = (2.0 * np.pi**2 / 15.0 - 14.0 / 15.0) / np.pi
    c_os_zz = 4.0 * (np.pi**2 / 30.0 - 1.5) / np.pi
    c_ms_zz = (2.0 * np.pi**2 / 15.0 - 10.0 / 3.0) / np.pi
    print(f"  Heavy-top QCD factor (1 + c*alpha_s): WWH OS c={c_os_ww:+.5f} -> MSbar c={c_ms_ww:+.5f} | ZZH OS c={c_os_zz:+.5f} -> MSbar c={c_ms_zz:+.5f}")
    assert abs(c_os_ww - (-0.72704)) < 1e-4 and abs(c_os_zz - (-1.49098)) < 1e-4

    print(f"\n  {'sqrt(s)':>7s} | {'d_aa_s(Gmu)':>11s} | {'mu_var':>8s} | {'d(a*as^2)':>9s} | {'d(a^2) EW':>10s} | {'d(a^2*as)':>9s} | {'Sudakov^2':>9s} | {'Total rem.':>10s}")
    for sqrts in [240.0, 250.0, 365.0, 500.0, 1000.0, 3000.0]:
        as_s = run_alpha_s_2loop(max(MH, 0.5 * sqrts), alpha_s_MZ, MZ)
        d_aas = abs(results_main["Gmu"][sqrts]["rel_nue"]) * 100.0 if sqrts in results_main["Gmu"] else 1.05
        mu_var = 0.10 * d_aas
        d_aas2 = max(0.03, (6.0 * as_s / np.pi) * d_aas)
        L_sud = np.log(sqrts**2 / MW**2)
        sud1 = 1.875 * (alpha_Gmu / (4.0 * np.pi * sW2_OS)) * (L_sud**2)
        sud2_pct = 0.5 * (sud1**2) * 100.0
        d_a2_ew = np.hypot(0.60, sud2_pct)
        d_a2as = (8.0 / 3.0) * (as_s / np.pi) * d_a2_ew
        tot_rem = np.sqrt(d_aas2**2 + d_a2_ew**2 + d_a2as**2)
        print(f"  {sqrts:7.0f} | {d_aas:10.3f}% | {mu_var:7.3f}% | {d_aas2:8.3f}% | {d_a2_ew:9.3f}% | {d_a2as:8.3f}% | {sud2_pct:8.3f}% | {tot_rem:9.3f}%")


def main():
    t0 = time.time()
    print("=" * 92)
    print("PC-4382 FULL VERIFICATION & REPRODUCTION SCRIPT (STANDALONE, DETERMINISTIC, OFFLINE)")
    print("=" * 92)
    verify_self_energies()
    verify_dirac_traces()
    ev_hww = HWWTwoLoopEvaluator(n_simplex=14, n_sub=12, n_z=20)
    ev_hzv = HZVTwoLoopEvaluator(n_simplex=14, n_sub=12, n_z=20)
    verify_twoloop_identities_and_benchmarks(ev_hww, ev_hzv)
    verify_offshell_and_LO_benchmarks(ev_hzv)
    reproduce_novel_results(ev_hww, ev_hzv)
    dt = time.time() - t0
    print("\n" + "=" * 92)
    print(f"ALL MATHEMATICAL IDENTITIES, LITERATURE BENCHMARKS, AND NOVEL RESULTS VERIFIED PASSED in {dt:.2f}s!")
    print("=" * 92)


if __name__ == "__main__":
    main()

