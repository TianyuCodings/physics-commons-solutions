#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-008398:
  Finite third-order QED correction D_p to the parapositronium (1^1S_0)
  total photonic annihilation width.

Verifies:
  Part I  : Gauge-invariant 3-loop hard vacuum-polarization subsectors
            D_p^(3L, VP-1PR) (n_h^2, double-bubble) and
            D_p^(3L, VP-1PI) (n_h, Kallen-Sabry) to 15 digits, including
            exact pointwise R_xi gauge invariance, analytic limits,
            2-loop Abreu et al. (2206.03848) benchmark, and 2-loop muon VP.
  Part II : Complete analytic spin-singlet (1^1S_0) third-order pNRQED
            bound-state, O(alpha v^2) derivative, cross-term, and 3-loop
            anomalous-dimension / IR-pole assembly in HV MSbar (with explicit
            NDR comparison), benchmarked against 1^3S_1 (1312.4791, 1402.0876,
            2409.05960) and verified via 5 exact rational acid tests.
  Part III: Complete numerical decomposition of D_p (including published
            ultrasoft constant delta^us = 18.8646(17) and NLO 4-gamma width)
            and corresponding shift to Gamma_p in us^-1.

Dependencies: Python standard library + numpy + scipy only.
Zero network access, zero external file I/O.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import time
from fractions import Fraction
import numpy as np
from scipy import integrate, special

PI = math.pi
LN2 = math.log(2.0)
LN3 = math.log(3.0)
GAMMA_E = 0.57721566490153286060651209008240243
ZETA3 = float(special.zeta(3.0))

# =============================================================================
# PART I: 3-LOOP HARD VACUUM-POLARIZATION SUBSECTORS OF D_p
# =============================================================================

_gn64, _gw64 = np.polynomial.legendre.leggauss(64)
_u64, _w64 = 0.5 * (_gn64 + 1.0), 0.5 * _gw64

_gn96, _gw96 = np.polynomial.legendre.leggauss(96)
_u96, _w96 = 0.5 * (_gn96 + 1.0), 0.5 * _gw96


def _split_01(y0, u, w, p=4):
    """Split [0, 1] at y0 with power mapping on [0, y0] and log mapping on [y0, 1]."""
    y1 = y0 * (u ** p)
    dy1 = p * y0 * (u ** (p - 1)) * w
    L = -np.log(y0)
    y2 = y0 * np.exp(L * u)
    dy2 = y2 * L * w
    return np.concatenate([y1, y2]), np.concatenate([dy1, dy2])


def K_1loop(tau, u=_u64, w=_w64):
    """
    On-shell renormalized 1-loop p-Ps -> 2gamma amplitude with a single virtual
    photon of squared mass lambda^2 = tau * m_e^2 (divided by alpha/pi).
    Sum of box (S1), vertex (S2), internal self-energy (S3), and on-shell
    counterterms (dZ2 - dm/m).
    """
    if tau >= 1.0:
        y0 = min(0.5, 2.0 / tau)
        y, dy = _split_01(y0, u, w, p=4)
        x = 1.0 - y
    else:
        x, dy = _split_01(min(0.5, 2.0 * math.sqrt(tau)), u, w, p=4)
        y = 1.0 - x
    k1d = 0.25 * np.sum(dy * (
        6.0 * np.log1p(x * (2.0 - x) / (tau * y))
        - (2.0 + 4.0 * x) * np.log1p((x * x) / (tau * y))
        + 4.0 * x * (1.0 - x * x) / (x * x + y * tau)
    ))

    # Vertex (2 identical diagrams S2)
    if tau >= 1.0:
        z, dz = _split_01(min(0.5, 2.0 / tau), u, w, p=5)
        r = 1.0 - z
    else:
        r, dz = _split_01(min(0.5, 2.0 * math.sqrt(tau)), u, w, p=5)
        z = 1.0 - r
    R = r[:, None]
    Z = z[:, None]
    S = u[None, :]
    W = dz[:, None] * w[None, :]
    X = R * S
    Y = R * (1.0 - S)
    num_q = X * X + Y * (2.0 - Y)
    Delta = num_q + Z * tau
    k_s2 = 0.5 * np.sum(W * R * (
        -2.0 * np.log1p(num_q / (Z * tau))
        - (-4.0 * X + 2.0 * X * X - 2.0 * Y * Y) / Delta
    ))

    # Box (S1_box): resolve xi ~ 2/tau, t ~ 2/sqrt(tau) for large tau,
    # and (1-xi) ~ tau, (1-t) ~ sqrt(tau) for small tau
    if tau >= 1.0:
        xi, dxi = _split_01(min(0.5, 2.0 / tau), u, w, p=4)
        omxi = 1.0 - xi
        t, dt = _split_01(min(0.5, 2.0 / np.sqrt(tau)), u, w, p=4)
        Xb = 1.0 - t * t
    else:
        omxi, dxi = _split_01(min(0.5, 2.0 * tau), u, w, p=4)
        xi = 1.0 - omxi
        omt, dt = _split_01(min(0.5, 2.0 * np.sqrt(tau)), u, w, p=4)
        t = 1.0 - omt
        Xb = omt * (2.0 - omt)
    T = t[:, None]
    RHO = T * T
    Xb = Xb[:, None]
    XI = xi[None, :]
    OMXI = omxi[None, :]
    Wb = dt[:, None] * dxi[None, :]
    B = OMXI * (2.0 - RHO * OMXI) + tau * XI
    sB = np.sqrt(B)
    k_box = 2.0 * np.sum(Wb * (
        T * Xb / (B * (RHO * B + Xb * Xb))
        + np.arctan2(Xb, T * sB) / (B * sB)
    ))
    return float(k1d + k_s2 + k_box)


def verify_Rxi_gauge_invariance():
    """
    Pointwise algebraic check that replacing the virtual photon propagator
    -g_{ab} by longitudinal q_a q_b * f(q^2) vanishes identically in the sum
    S1(box) + S2(vertices) + S3(internal SE) + dZ2(on-shell) for arbitrary
    complex 4-momentum q (even in q).
    """
    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    Z2, I2, I4 = np.zeros((2, 2), dtype=complex), np.eye(2, dtype=complex), np.eye(4, dtype=complex)
    gam = [
        np.block([[I2, Z2], [Z2, -I2]]),
        np.block([[Z2, s1], [-s1, Z2]]),
        np.block([[Z2, s2], [-s2, Z2]]),
        np.block([[Z2, s3], [-s3, Z2]]),
    ]
    g5 = 1j * gam[0] @ gam[1] @ gam[2] @ gam[3]
    slash = lambda v: v[0] * gam[0] - v[1] * gam[1] - v[2] * gam[2] - v[3] * gam[3]
    dot = lambda a, b: a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3]
    Sprop = lambda qv: (slash(qv) + I4) / (dot(qv, qv) - 1.0)

    p = np.array([1., 0., 0., 0.], dtype=complex)
    k1 = np.array([1., 0., 0., 1.], dtype=complex)
    k2 = np.array([1., 0., 0., -1.], dtype=complex)
    es1 = slash(np.array([0., 1., 0., 0.], dtype=complex))
    es2 = slash(np.array([0., 0., 1., 0.], dtype=complex))
    Proj = 0.5 * (I4 + gam[0]) @ g5
    M0 = es2 @ Sprop(p - k1) @ es1 + es1 @ Sprop(p - k2) @ es2
    M0_tr = np.trace(M0 @ Proj)

    def long_amp(q):
        qs = slash(q)
        S1 = (qs @ Sprop(-p - q) @ es2 @ Sprop(p - q - k1) @ es1 @ Sprop(p - q) @ qs
              + qs @ Sprop(-p - q) @ es1 @ Sprop(p - q - k2) @ es2 @ Sprop(p - q) @ qs)
        S2_1 = (es2 @ Sprop(p - k1) @ qs @ Sprop(p - k1 - q) @ es1 @ Sprop(p - q) @ qs
                + es1 @ Sprop(p - k2) @ qs @ Sprop(p - k2 - q) @ es2 @ Sprop(p - q) @ qs)
        S2_2 = (qs @ Sprop(-p - q) @ es2 @ Sprop(p - k1 - q) @ qs @ Sprop(p - k1) @ es1
                + qs @ Sprop(-p - q) @ es1 @ Sprop(p - k2 - q) @ qs @ Sprop(p - k2) @ es2)
        S3 = (es2 @ Sprop(p - k1) @ qs @ Sprop(p - k1 - q) @ qs @ Sprop(p - k1) @ es1
              + es1 @ Sprop(p - k2) @ qs @ Sprop(p - k2 - q) @ qs @ Sprop(p - k2) @ es2)
        return np.trace((S1 + S2_1 + S2_2 + S3 - M0) @ Proj) / M0_tr

    rng = np.random.default_rng(2026)
    max_res = max(abs(0.5 * (long_amp(q) + long_amp(-q)))
                  for q in (rng.normal(size=4) + 1j * rng.normal(size=4) for _ in range(12)))
    assert max_res < 1e-14, f"Gauge invariance failed: {max_res}"
    return max_res


def _Li2(x):
    return special.spence(1.0 - x)


def w_1L_s(v, s):
    """1-loop QED VP spectral weight (-g_1L(v)) with s = 1 - v."""
    omv2 = s * (2.0 - s)
    return v * v * (1.0 - v * v / 3.0) / omv2


def w_1PR_s(v, s):
    """2-loop 1PR double-bubble VP spectral weight (-g_1PR(v)) with s = 1 - v."""
    omv2 = s * (2.0 - s)
    L = np.log((1.0 + v) / s)
    return -(2.0 * v * v * (1.0 - v * v / 3.0) / omv2) * (
        8.0 / 9.0 - v * v / 3.0 - 0.5 * v * (1.0 - v * v / 3.0) * L
    )


def w_1PI_s(v, s):
    """2-loop 1PI Kallen-Sabry VP spectral weight (-g_1PI(v)) with s = 1 - v."""
    omv2 = s * (2.0 - s)
    p = s / (1.0 + v)
    lp = np.log((1.0 + v) / s)
    l2 = np.log((1.0 + v) / 2.0)
    lv = np.log(v)
    R1 = 0.5 * v * (3.0 - v * v)
    term_dilog = ((1.0 + v * v) / v) * (
        4.0 * _Li2(p) + 2.0 * _Li2(-p) + 3.0 * l2 * lp - 2.0 * lv * lp
    )
    log_s_part = (-np.log(s)) * s * (33.0 - 39.0 * v - 17.0 * v * v + 7.0 * v**3) / 16.0
    non_s_part = (
        R1 * (term_dilog - 3.0 * np.log(4.0 / (2.0 - s)) - 4.0 * lv)
        + (33.0 + 22.0 * v * v - 7.0 * v**4) / 16.0 * np.log(1.0 + v)
        + (3.0 / 8.0) * v * (5.0 - 3.0 * v * v)
    )
    return (2.0 * v / omv2) * ((log_s_part + non_s_part) / 3.0)


def integrate_spectral(weight_fn, u=_u64, w=_w64, use_quad=True):
    """Evaluate int_0^1 dv w(v) K_1loop(4/(1-v^2)) using s = 1 - v = t^4."""
    def integrand_t(t):
        s = t**4
        v = 1.0 - s
        if v <= 0.0 or s <= 0.0:
            return 0.0
        tau = 4.0 / (s * (2.0 - s))
        return 4.0 * (t**3) * weight_fn(v, s) * K_1loop(tau, u=u, w=w)

    if use_quad:
        val, err = integrate.quad(integrand_t, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13, limit=200)
        return float(val), float(err)
    vals = np.array([integrand_t(ti) for ti in _u96])
    return float(np.sum(_w96 * vals)), 0.0


def verify_spectral_moments():
    """Verify exact Uehling low-q^2 slope moments of w_1L, w_1PR, w_1PI."""
    def mom(wfn):
        def f(t):
            s = t**4
            v = 1.0 - s
            if v <= 0.0 or s <= 0.0:
                return 0.0
            tau = 4.0 / (s * (2.0 - s))
            return 4.0 * (t**3) * wfn(v, s) / tau
        val, _ = integrate.quad(f, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13, limit=200)
        return float(val)

    m_1L = mom(w_1L_s)
    m_1PR = mom(w_1PR_s)
    m_1PI = mom(w_1PI_s)
    # Exact QED slopes: Pi_R^(1)(q^2) ~ (a/pi)*(1/15)*(q^2/m^2),
    # [Pi_R^(1)]^2 ~ O(q^4) => slope = 0, Pi_R^(2,1PI)(q^2) ~ (a/pi)^2*(41/162)*(q^2/m^2)
    assert abs(m_1L - 1.0 / 15.0) < 1e-15
    assert abs(m_1PR - 0.0) < 1e-15
    assert abs(m_1PI - 41.0 / 162.0) < 1e-14
    # Direct dispersion check of [Pi_R^(1)(-Q^2)]^2 at Q^2 = 5 m_e^2
    Q2 = 5.0
    vQ = math.sqrt(1.0 + 4.0 / Q2)
    Pi1_exact = (8.0 / 9.0 - vQ**2 / 3.0 - 0.5 * vQ * (1.0 - vQ**2 / 3.0) * math.log((vQ + 1.0) / (vQ - 1.0)))
    def disp_1PR(t):
        s = t**4
        v = 1.0 - s
        if v <= 0.0 or s <= 0.0:
            return 0.0
        tau = 4.0 / (s * (2.0 - s))
        return 4.0 * (t**3) * w_1PR_s(v, s) * Q2 / (Q2 + tau)
    pi1sq_disp, _ = integrate.quad(disp_1PR, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13, limit=200)
    err_disp = abs(pi1sq_disp - Pi1_exact**2)
    assert err_disp < 1e-13
    return m_1L, m_1PR, m_1PI, err_disp


def run_part1():
    print("=" * 76)
    print("PART I: 3-LOOP HARD VACUUM-POLARIZATION SUBSECTORS OF D_p")
    print("=" * 76)
    gauge_res = verify_Rxi_gauge_invariance()
    print(f"[I.1] Pointwise R_xi gauge invariance residual (12 complex q) : {gauge_res:.2e}")

    # Small-tau check against Coulomb pi/sqrt(tau) + Harris-Brown c_p^(1) = pi^2/8 - 5/2
    cp1_exact = PI**2 / 8.0 - 2.5
    k_small = K_1loop(1e-6)
    k_sub = k_small - PI / math.sqrt(1e-6)
    assert abs(k_sub - cp1_exact) < 5e-4
    print(f"[I.2] Small-tau K_1loop(1e-6) - pi/sqrt(tau) = {k_sub:+.8f} (c_p^(1) = {cp1_exact:+.8f}, diff={k_sub-cp1_exact:+.2e})")

    # Large-tau decoupling check
    k_hi1 = 1e5 * K_1loop(1e5)
    k_hi2 = 1e6 * K_1loop(1e6)
    assert abs(k_hi1 - k_hi2) < 5e-3
    print(f"[I.3] Heavy-photon decoupling: tau*K_1loop(1e6) = {k_hi2:+.7f}")

    # Spectral moments & direct dispersion check
    m1L, m1PR, m1PI, err_disp = verify_spectral_moments()
    print(f"[I.4] Spectral moments: 1L={m1L:.15f} (1/15), 1PR={m1PR:+.2e} (0), 1PI={m1PI:.15f} (41/162)")
    print(f"      Dispersion check [Pi_R^(1)(-5m^2)]^2 err = {err_disp:.2e}")

    # Cross-check spectral weights w_1L, w_1PR, w_1PI against Adkins et al. (1506.03835) Eqs. (126,136,149)
    def adkins_kern(v, s):
        omv2 = s * (2.0 - s)
        # Use log1p to avoid cancellation near s = 1 - v -> 0
        t1 = (2.0 - v) * (1.0 + v)**2 * math.log1p(-0.5 * s)
        t2 = -(2.0 + v) * s * s * math.log(0.5 * s)
        t3 = 2.0 * v**3 * math.log1p(-s)
        t4 = 2.0 * v * omv2
        return (t1 + t2 + t3 + t4) / (2.0 * v * omv2)

    def adk_int(wfn):
        # Split [0, 1] at v = 0.5: v = 0.5*u^4 on [0, 0.5], s = 0.5*u^4 on [0.5, 1]
        u = _u96
        w = _w96
        v1 = 0.5 * (u**4)
        dv1 = 2.0 * (u**3) * w
        s2 = 0.5 * (u**4)
        ds2 = 2.0 * (u**3) * w
        val1 = sum(-dw * wfn(vi, 1.0 - vi) * adkins_kern(vi, 1.0 - vi) for vi, dw in zip(v1, dv1))
        val2 = sum(-dw * wfn(1.0 - si, si) * adkins_kern(1.0 - si, si) for si, dw in zip(s2, ds2))
        return float(val1 + val2)
    z2, z4 = PI**2 / 6.0, PI**4 / 90.0
    a4 = sum(1.0 / (k**4 * 2.0**k) for k in range(1, 70))
    dE_1L_ex = -z2 / 6.0
    dE_1b_ex = ZETA3 / 6.0 - (2.0 / 3.0) * z2 * LN2 + (19.0 / 36.0) * z2 - 41.0 / 108.0
    dE_1a_ex = (-65.0 / 24.0 * z4 + 10.0 / 3.0 * z2 * LN2**2 - LN2**4 / 18.0 - 4.0 / 3.0 * a4
                + 161.0 / 96.0 * ZETA3 - 39.0 / 8.0 * z2 * LN2 + 475.0 / 192.0 * z2 - 43.0 / 96.0)
    e_1L, e_1b, e_1a = abs(adk_int(w_1L_s) - dE_1L_ex), abs(adk_int(w_1PR_s) - dE_1b_ex), abs(adk_int(w_1PI_s) - dE_1a_ex)
    assert e_1L < 1e-13 and e_1b < 1e-13 and e_1a < 1e-12
    print(f"      Adkins et al. (1506.03835) benchmarks: err(1L)={e_1L:.1e}, err(1PR)={e_1b:.1e}, err(1PI)={e_1a:.1e}")

    # 2-loop benchmark vs Abreu et al. (2206.03848) Eq. (158)
    b2_A, e2_A = integrate_spectral(w_1L_s, _u64, _w64, use_quad=True)
    b2_B, _ = integrate_spectral(w_1L_s, _u96, _w96, use_quad=False)
    ref_abreu = 0.22367201327357266787
    assert abs(b2_A - b2_B) < 1e-15
    assert abs(b2_A - ref_abreu) < 1e-15
    print(f"[I.5] 2-loop VP benchmark B^(2L)_vac:")
    print(f"      Method A (quad+GL64) = {b2_A:+.16f} (est err {e2_A:.1e})")
    print(f"      Method B (GL96+GL96) = {b2_B:+.16f} (|A-B| = {abs(b2_A-b2_B):.2e})")
    print(f"      Abreu 2206.03848 ref = {ref_abreu:+.16f} (|A-ref| = {abs(b2_A-ref_abreu):.2e})")

    # NEW: 3-loop 1PR double-bubble (n_h^2) and 1PI Kallen-Sabry (n_h)
    b3_1PR_A, e1PR_A = integrate_spectral(w_1PR_s, _u64, _w64, use_quad=True)
    b3_1PR_B, _ = integrate_spectral(w_1PR_s, _u96, _w96, use_quad=False)
    assert abs(b3_1PR_A - b3_1PR_B) < 1e-15

    b3_1PI_A, e1PI_A = integrate_spectral(w_1PI_s, _u64, _w64, use_quad=True)
    b3_1PI_B, _ = integrate_spectral(w_1PI_s, _u96, _w96, use_quad=False)
    assert abs(b3_1PI_A - b3_1PI_B) < 1e-15

    D_1PR = 2.0 * b3_1PR_A
    D_1PI = 2.0 * b3_1PI_A
    D_VP = D_1PR + D_1PI

    print(f"[I.6] NEW 3-loop VP-1PR (n_h^2 double-bubble):")
    print(f"      B^(3L)_VP-1PR        = {b3_1PR_A:+.16f} (|A-B| = {abs(b3_1PR_A-b3_1PR_B):.2e})")
    print(f"      D_p^(3L, VP-1PR)     = {D_1PR:+.16f}")
    print(f"[I.7] NEW 3-loop VP-1PI (n_h Kallen-Sabry):")
    print(f"      B^(3L)_VP-1PI        = {b3_1PI_A:+.16f} (|A-B| = {abs(b3_1PI_A-b3_1PI_B):.2e})")
    print(f"      D_p^(3L, VP-1PI)     = {D_1PI:+.16f}")
    print(f"[I.8] Total direct 3-loop hard VP: D_p^(3L, VP) = {D_VP:+.16f}")

    # Bonus: 2-loop muon-VP shift to B_p (CODATA m_mu/m_e = 206.7682830)
    r_mu = 206.7682830
    def b2_mu_int(t):
        s = t**4
        v = 1.0 - s
        if v <= 0.0 or s <= 0.0:
            return 0.0
        tau = 4.0 * r_mu**2 / (s * (2.0 - s))
        return 4.0 * (t**3) * w_1L_s(v, s) * K_1loop(tau)
    b2_mu, _ = integrate.quad(b2_mu_int, 0.0, 1.0, epsabs=1e-16, epsrel=1e-12, limit=200)
    alpha_val = 7.2973525693e-3
    print(f"[I.9] 2-loop muon-VP shift to B_p: {2.0*b2_mu:+.12e} (equiv {2.0*b2_mu/(alpha_val/PI):+.6e} in (a/pi)^3)")
    return D_1PR, D_1PI, D_VP


# =============================================================================
# PART II: ANALYTIC SPIN-SINGLET (1^1S_0) THIRD-ORDER pNRQED ASSEMBLY
# =============================================================================

Z4 = (Fraction(0), Fraction(0), Fraction(0), Fraction(0))

def v_add(a, b, s=Fraction(1)):
    return tuple(x + s * y for x, y in zip(a, b))

def v_scale(a, s):
    return tuple(s * x for x in a)

def v_float(v):
    return float(v[0]) + float(v[1]) * LN2 + float(v[2]) * (LN2**2) + float(v[3]) * (PI**2)

def laurent_contour(fn, r=0.02, N=64):
    z = r * np.exp(2j * np.pi * np.arange(N) / N)
    vals = np.array([fn(zi) for zi in z])
    return np.mean(vals * z), np.mean(vals), np.mean(vals / z)


def V_hard_1loop(e, scheme, CF=1.0, CA=0.0, TF=0.0):
    """
    d-dimensional 1-loop hard 1/m^2 potential from Beneke, Kiyo, Schuller
    (1312.4791 Eqs. 3360-3391) projected onto 1^3S_1, 1^1S_0 (NDR), or 1^1S_0 (HV).
    """
    pref = 4.0 * np.exp(GAMMA_E * e) * special.gamma(e)
    Vd = pref * (
        CA * (12 * e**3 - 44 * e**2 + 21 * e - 13) / (-96 * e**2 + 24)
        + CF * (12 * e**4 - 32 * e**3 - 63 * e**2 - 4 * e + 3) / (6 * (2 * e - 1) * (2 * e + 1) * (2 * e + 3))
        - (2.0 * TF / 15.0) * e
    )
    Vhf = pref * (CA * (2 * e**2 - 1) - 2 * CF * e * (2 * e + 1)) / (4 * e - 2)
    Vs = pref * (-CA / 8.0 + (e / (4 * e + 2)) * CF)
    ds = 3.0 - 2.0 * e
    if scheme == "3S1":
        Ts = 8.0 * (1.0 + e - 2.0 * e**2)
    elif scheme == "1S0_NDR":
        Ts = -8.0 * (3.0 - 2.0 * e) * (1.0 - e)
    elif scheme == "1S0_HV":
        Ts = -4.0 * (6.0 + 14.0 * e + 4.0 * e**2)
    else:
        raise ValueError(scheme)
    return -0.5 * Vd + (Ts / 16.0) * Vs - (Ts / (16.0 * ds)) * Vhf


def K_2gamma(e):
    """Exact all-orders-in-eps 1-loop 2gamma-annihilation box integral."""
    return np.exp(GAMMA_E * e) * special.gamma(e) * (
        (4.0**(-e)) * np.exp(1j * np.pi * e) * (special.gamma(1.0 - e)**2) / special.gamma(2.0 - 2.0 * e) - 1.0
    )


def verify_2gamma_identities():
    """
    Verify:
      (a) All-d algebraic propagator identity |q|^2/(D1 D2 D3^2) = (1/4)[1/(D1 D2) - 1/D3^2]
          for threshold kinematics p = (1, 0, 0, 0), D1 = q^2, D2 = (2p-q)^2, D3 = (p-q)^2 - 1;
      (b) Exact all-d optical theorem Im K(eps) = pi * Phi_2(d) / Phi_2(4);
      (c) Complex Cauchy expansion of v_{m,p}^{(1, 2gamma, HV)}(eps).
    """
    rng = np.random.default_rng(137)
    max_alg = 0.0
    for _ in range(20):
        q0 = rng.normal() + 1j * rng.normal()
        qvec = rng.normal(size=3) + 1j * rng.normal(size=3)
        q2_spatial = np.sum(qvec * qvec)
        D1 = q0**2 - q2_spatial
        D2 = (2.0 - q0)**2 - q2_spatial
        D3 = (1.0 - q0)**2 - q2_spatial - 1.0
        # Notice D1 + D2 = 2*D3 + 4 and D1*D2 - D3^2 = -4*q2_spatial? Check exact:
        # D1 = q0^2 - q^2, D2 = 4 - 4q0 + q0^2 - q^2, D3 = q0^2 - 2q0 - q^2 = (D1 + D2)/2 - 2
        # => D3^2 - D1*D2 = ((D1+D2)/2 - 2)^2 - D1*D2 = ((D1-D2)/2)^2 - 2(D1+D2) + 4
        # Wait: (D1-D2)/2 = 2q0 - 2 => ((D1-D2)/2)^2 = 4q0^2 - 8q0 + 4;
        # -2(D1+D2) + 4 = -4q0^2 + 8q0 + 4q^2 - 4 => sum = +4*q^2!!
        # Therefore 4*q^2 / (D1*D2*D3^2) = (D3^2 - D1*D2)/(D1*D2*D3^2) = 1/(D1*D2) - 1/D3^2!!
        lhs = q2_spatial / (D1 * D2 * D3**2)
        rhs = 0.25 * (1.0 / (D1 * D2) - 1.0 / (D3**2))
        max_alg = max(max_alg, abs(lhs - rhs))
    assert max_alg < 1e-14

    # All-d optical theorem check at real eps = 0.13
    e_test = 0.13
    im_K = K_2gamma(e_test).imag
    # 2-body phase-space ratio Phi_2(4-2e)/Phi_2(4) with (mu^2 e^gE)^e / Gamma(1-e) factor:
    # Im[e^{gE e} Gamma(e) 4^{-e} e^{i pi e} Gamma(1-e)^2 / Gamma(2-2e)]
    # = e^{gE e} * [pi / (e * Gamma(1-e))] * 4^{-e} * Gamma(1-e)^2 / Gamma(2-2e)
    # Using Gamma(e) * sin(pi e) = pi / Gamma(1-e)
    phi2_ratio = np.exp(GAMMA_E * e_test) * (4.0**(-e_test)) * special.gamma(1.0 - e_test) / special.gamma(2.0 - 2.0 * e_test)
    opt_ratio = im_K / (PI * phi2_ratio)
    assert abs(opt_ratio - 1.0) < 1e-14

    # Cauchy expansion of v_{m,p}^{(1, 2gamma, HV)}(e) = 2 * (3/(3-2e)) * K_2gamma(e)
    cm1, c0, c1 = laurent_contour(lambda e: 2.0 * (3.0 / (3.0 - 2.0 * e)) * K_2gamma(e), r=0.05)
    ex_c0 = 4.0 * (1.0 - LN2)
    ex_c1 = 32.0 / 3.0 - (32.0 / 3.0) * LN2 + 4.0 * (LN2**2) - (4.0 / 3.0) * (PI**2)
    assert abs(cm1) < 1e-14
    assert abs(c0.real - ex_c0) < 1e-13
    assert abs(c0.imag - 2.0 * PI) < 1e-13
    assert abs(c1.real - ex_c1) < 1e-13
    return max_alg, opt_ratio, c0.real, c1.real


def run_part2():
    print("\n" + "=" * 76)
    print("PART II: ANALYTIC 1^1S_0 THIRD-ORDER pNRQED ASSEMBLY & 3-LOOP RG")
    print("=" * 76)

    # [II.1] Spin-triplet benchmark vs 1312.4791 Eq. (3673) & Baker et al. 1402.0876 Eq. (282)
    for name, cf, ca, tf, ex0, ex1 in [
        ("C_F", 1, 0, 0, -1.0 / 3.0, -10.0 + PI**2 / 36.0),
        ("C_A", 0, 1, 0, -29.0 / 9.0, 379.0 / 54.0 + PI**2 / 24.0),
        ("T_F", 0, 0, 1, 4.0 / 15.0, 0.0),
    ]:
        _, c0, c1 = laurent_contour(lambda e: V_hard_1loop(e, "3S1", cf, ca, tf))
        assert abs(c0.real - ex0) < 1e-12 and abs(c1.real - ex1) < 1e-12

    # Exact Fraction reproduction of Baker et al. (1402.0876) Eq. (282) for 1^3S_1
    # (using Marquard et al. 1401.3005 Eq. 109 derivative coeff -23/18)
    f3nC_3S1_pi2 = (Fraction(-44, 9) - Fraction(25, 6) + Fraction(35, 12)
                    + Fraction(3, 2) - Fraction(14, 3) + Fraction(1, 5))
    cross_3S1_pi2 = Fraction(85, 18)
    deriv_3S1_pi2 = Fraction(-23, 18)
    assert f3nC_3S1_pi2 + cross_3S1_pi2 + deriv_3S1_pi2 == Fraction(-1019, 180)
    print("[II.1] Spin-triplet benchmarks (1312.4791 Eq. 3673 & 1402.0876 Eq. 282): EXACT (0/1)")

    # [II.2] HV vs NDR spin-singlet scheme shift in f_{2,p}^{nC}
    f2_3S1 = Fraction(89, 72)
    dv0_0 = Fraction(2, 3)
    dv0_p_NDR = Fraction(-1, 2) - Fraction(-5, 18)
    dv0_p_HV = Fraction(3, 2) - Fraction(-5, 18)
    f2_1S0_NDR = f2_3S1 + 3 * dv0_0 + Fraction(1, 2) * dv0_p_NDR
    f2_1S0_HV = f2_3S1 + 3 * dv0_0 + Fraction(1, 2) * dv0_p_HV
    assert f2_1S0_NDR == Fraction(25, 8) and f2_1S0_HV == Fraction(33, 8)
    print(f"[II.2] Spin-singlet f_{{2,p}}^{{nC}}/(16 pi^2): NDR = {f2_1S0_NDR}, HV = {f2_1S0_HV} (CMY99/Abreu22 exact)")

    # [II.3] d-dimensional 1-loop spin-singlet non-annihilation potential
    for sch, ex0, ex1 in [
        ("1S0_HV", -5.0 / 3.0, 70.0 / 9.0 + PI**2 / 36.0),
        ("1S0_NDR", -5.0 / 3.0, 106.0 / 9.0 + PI**2 / 36.0),
    ]:
        cm1, c0, c1 = laurent_contour(lambda e: V_hard_1loop(e, sch, 1, 0, 0))
        assert abs(cm1.real - 1.0 / 3.0) < 1e-12
        assert abs(c0.real - ex0) < 1e-12
        assert abs(c1.real - ex1) < 1e-12
    print("[II.3] 1-loop non-annihilation v_{m,p}^{(1)}(eps): HV (70/9 + pi^2/36), NDR (106/9 + pi^2/36) verified")

    # [II.4] d-dimensional 1-loop 2-gamma annihilation potential
    max_alg, opt_ratio, c0_2g, c1_2g = verify_2gamma_identities()
    print(f"[II.4] 1-loop 2gamma annihilation v_{{m,p}}^{{(1,2g,HV)}}(eps):")
    print(f"       All-d propagator identity max err = {max_alg:.2e}, optical theorem ratio = {opt_ratio:.15f}")
    print(f"       Re c0 = {c0_2g:+.12f} (4(1-ln2)), Re c1 = {c1_2g:+.12f} (32/3 - 32/3 ln2 + 4 ln^2 2 - 4/3 pi^2)")

    # [II.5] Exact rational assembly & 5-way acid test
    dvm0 = (Fraction(8, 3), Fraction(-4, 1), Fraction(0), Fraction(0))
    dvm1_HV = (Fraction(256, 9), Fraction(-32, 3), Fraction(4), Fraction(-4, 3))

    base_L1sq = (Fraction(7, 6), Fraction(0), Fraction(0), Fraction(0))
    base_L1 = (Fraction(-3, 2) + Fraction(14, 3) - Fraction(7, 3) + Fraction(2, 15), Fraction(0), Fraction(0), Fraction(0))
    base_LmL1 = (Fraction(1, 3), Fraction(0), Fraction(0), Fraction(0))
    base_Lmsq = (Fraction(1, 12), Fraction(0), Fraction(0), Fraction(0))
    base_Lm = (Fraction(1, 12) + Fraction(2, 3) - Fraction(1, 3) + Fraction(1, 15), Fraction(0), Fraction(0), Fraction(0))
    base_c0 = (f3nC_3S1_pi2, Fraction(0), Fraction(0), Fraction(-109, 864))

    f3nC_L1sq = base_L1sq
    f3nC_L1 = v_add(base_L1, v_scale(dvm0, Fraction(1, 2)))
    f3nC_LmL1 = base_LmL1
    f3nC_Lmsq = base_Lmsq
    f3nC_Lm = v_add(base_Lm, v_scale(dvm0, Fraction(1, 4)))
    f3nC_c0 = v_add(v_add(base_c0, v_scale(dvm0, Fraction(3, 4))), v_scale(dvm1_HV, Fraction(1, 8)))

    # Expand L_1 = L_m - la (where L_m = ln(mu/m_e), la = ln(alpha) = -L):
    nC_lasq = f3nC_L1sq
    nC_laLm = v_add(v_scale(f3nC_L1sq, Fraction(-2)), v_scale(f3nC_LmL1, Fraction(-1)))
    nC_Lmsq = v_add(v_add(f3nC_L1sq, f3nC_LmL1), f3nC_Lmsq)
    nC_la = v_scale(f3nC_L1, Fraction(-1))
    nC_Lm = v_add(f3nC_L1, f3nC_Lm)

    # Ultrasoft (Beneke, Kiyo, Penin 0706.2733 Eq. 13, C_F=1, C_A=0, n=1):
    us_lasq = (Fraction(-8, 3), Fraction(0), Fraction(0), Fraction(0))
    us_laLm = (Fraction(8, 3), Fraction(0), Fraction(0), Fraction(0))
    us_Lmsq = (Fraction(-1, 3), Fraction(0), Fraction(0), Fraction(0))
    us_la = (Fraction(-16, 9), Fraction(8), Fraction(0), Fraction(0))
    us_Lm = (Fraction(3, 1), Fraction(-6), Fraction(0), Fraction(0))

    # O(alpha v^2) derivative term (Jia et al. 1104.1418 / Guo et al. 1104.3138):
    deriv_Lm = (Fraction(-2, 3), Fraction(0), Fraction(0), Fraction(0))
    deriv_c0 = (Fraction(-49, 36), Fraction(2, 3), Fraction(0), Fraction(5, 48))

    # Cross-term A_p * [f_{2,p}^{nC, HV}(mu) + Re c_p^(2)(mu)]:
    Ap_v = (Fraction(-5), Fraction(0), Fraction(0), Fraction(1, 4))
    cross_la = v_scale(Ap_v, Fraction(-2))
    cross_Lm = v_scale(Ap_v, Fraction(1))
    cross_f2_c0 = v_scale(Ap_v, Fraction(33, 8))

    # 5-WAY EXACT RATIONAL ACID TEST
    tot_lasq = v_add(nC_lasq, us_lasq)
    tot_laLm = v_add(nC_laLm, us_laLm)
    tot_la = v_add(v_add(nC_la, us_la), cross_la)
    Cp_got = v_scale(tot_la, Fraction(-1))
    Cp_exact = (Fraction(-533, 90), Fraction(-10, 1), Fraction(0), Fraction(1, 2))

    tot_Lmsq = v_add(nC_Lmsq, us_Lmsq)
    tot_Lm_pure = v_add(v_add(nC_Lm, us_Lm), deriv_Lm)
    tot_Lm_full = v_add(tot_Lm_pure, cross_Lm)

    # Independent EFT UV poles from 0705.4518 Eq. (602) + Delta v_m/(8e) + 0706.2733 Eq. (13):
    pole_e2_EFT = Fraction(-7, 72) + Fraction(1, 6)
    pole_e1Lm_EFT = Fraction(1, 12) + Fraction(1, 3)
    pole_e1_EFT = v_add(
        (Fraction(-17, 40) + Fraction(19, 18), Fraction(-1, 1), Fraction(0), Fraction(0)),
        v_scale(dvm0, Fraction(1, 8)),
    )
    # Pure 3-loop IR poles of c_p^(3): must equal -1/2 * pole_EFT, and 6*P_2 = P_{1,Lm}, 12*P_1 = -tot_Lm_pure!
    P2_c3 = -pole_e2_EFT / 2
    P1Lm_c3 = -pole_e1Lm_EFT / 2
    P1_c3 = v_scale(pole_e1_EFT, Fraction(-1, 2))

    assert tot_lasq == (Fraction(-3, 2), Fraction(0), Fraction(0), Fraction(0))
    assert tot_laLm == Z4
    assert Cp_got == Cp_exact
    assert P2_c3 == Fraction(-5, 144)
    assert P1Lm_c3 == 6 * P2_c3 == Fraction(-5, 24)
    assert v_scale(P1_c3, Fraction(12)) == v_scale(tot_Lm_pure, Fraction(-1))
    assert Fraction(-36) * P2_c3 == tot_Lmsq[0] == Fraction(5, 4)

    print("[II.5] 5-Way Exact Rational Acid Test (ALL 0/1 error):")
    print(f"       (1) L^2 coeff       = {tot_lasq[0]}  (Karshenboim 1993: -3/2)")
    print(f"       (2) ln(a)*ln(mu/m)  = {tot_laLm[0]}  (RG consistency: 0)")
    print(f"       (3) L coeff C_p     = {Cp_got[0]} + ({Cp_got[1]}) ln2 + ({Cp_got[3]}) pi^2 = {v_float(Cp_got):+.15f}")
    print(f"       (4) 3-loop IR poles = pi^2 * [ {P2_c3}/e^2 + ({P1_c3[0]} + {P1_c3[1]} ln2 + ({P1Lm_c3}) L_m)/e - c_p^(1)/(4e) ]")
    print(f"       (5) 2 Re c_p^(3)(mu) running = pi^2 * [ {-tot_Lmsq[0]} L_m^2 + ({-tot_Lm_full[0]} + {-tot_Lm_full[1]} ln2 + ({-tot_Lm_full[3]}) pi^2) L_m ]")

    # Verify exact closed-form constants at mu = m_e (HV MSbar)
    assert f3nC_c0 == (Fraction(-71, 20), Fraction(-13, 3), Fraction(1, 2), Fraction(-253, 864))
    assert deriv_c0 == (Fraction(-49, 36), Fraction(2, 3), Fraction(0), Fraction(5, 48))
    assert cross_f2_c0 == (Fraction(-165, 8), Fraction(0), Fraction(0), Fraction(33, 32))
    sum_an = v_add(v_add(f3nC_c0, deriv_c0), cross_f2_c0)
    assert sum_an == (Fraction(-9193, 360), Fraction(-11, 3), Fraction(1, 2), Fraction(91, 108))

    # Explicit HV -> NDR shift in non-annihilation f_3^{nC} (+pi^2/2) and cross-term f_2^{nC} (-A_p pi^2)
    shift_nC_NDR_minus_HV = Fraction(1, 2) * (PI**2)
    print(f"[II.6] Analytic mu = m_e constants (HV MSbar, in (alpha/pi)^3 units):")
    print(f"       D_p^(nC,1S0,HV) = (-71/20 - 13/3 ln2 + 1/2 ln^2 2) pi^2 - 253/864 pi^4 = {v_float(f3nC_c0)*PI**2:+.12f}")
    print(f"       D_p^(deriv)     = (-49/36 + 2/3 ln2) pi^2 + 5/48 pi^4                  = {v_float(deriv_c0)*PI**2:+.12f}")
    print(f"       D_p^(cross,f2)  = -165/8 pi^2 + 33/32 pi^4                             = {v_float(cross_f2_c0)*PI**2:+.12f}")
    print(f"       Analytic sum    = (-9193/360 - 11/3 ln2 + 1/2 ln^2 2) pi^2 + 91/108 pi^4 = {v_float(sum_an)*PI**2:+.12f}")
    print(f"       (NDR - HV shift in non-annihilation D_p^(nC) = +pi^2/2 = {shift_nC_NDR_minus_HV:+.12f})")
    return v_float(f3nC_c0) * PI**2, v_float(deriv_c0) * PI**2, v_float(cross_f2_c0) * PI**2, v_float(sum_an) * PI**2


# =============================================================================
# PART III: COMPLETE NUMERICAL ASSEMBLY OF D_p AND DELTA GAMMA_p
# =============================================================================

def run_part3(D_1PR, D_1PI, D_VP, D_nC, D_deriv, D_cross_f2, D_an_sum):
    print("\n" + "=" * 76)
    print("PART III: COMPLETE ASSEMBLY OF KNOWN D_p SUBSECTORS AT mu = m_e (HV MSbar)")
    print("=" * 76)
    A_p = PI**2 / 4.0 - 5.0
    # 2-loop hard amplitude Re c_p^(2)(m_e) from Abreu et al. (2206.03848 Eqs. 152-158)
    A2_reg = -21.10789796731067145661
    B2_lbl_re = 0.64696557211233073992
    B2_vac = 0.22367201327357266787
    Re_cp2 = A2_reg + B2_lbl_re + B2_vac
    # Cross-check Abreu et al. Eq. (177) B_{2gamma}
    B_2g = 0.25 * A_p**2 + 2.0 * Re_cp2 + (107.0 / 24.0) * PI**2
    assert abs(B_2g - 5.1309798210659600230) < 1e-14

    D_cross_c2 = A_p * Re_cp2

    # Published spin-independent QED ultrasoft constant (Baker et al. 1402.0876 Eq. 282)
    delta_us, delta_us_err = 18.8646, 0.0017
    D_us, D_us_err = PI**2 * delta_us, PI**2 * delta_us_err

    # Published 4-gamma tree (Lee 1712.05173 Eq. 570) + NLO factor (Adkins & Pfahl 1999)
    B_4g = 112.0 / 5.0 - 1.5 * PI**2 + 0.3 * ZETA3 + PI**4 / 24.0 + (697.0 / 15.0) * PI**2 * LN2 - (152.0 / 5.0) * PI**2 * LN3
    assert abs(B_4g - 0.2742920313372566) < 1e-12
    D_4g, D_4g_err = -14.5 * B_4g, 0.6 * B_4g

    D_2g_known = D_an_sum + D_cross_c2 + D_us + D_VP
    D_tot_known = D_2g_known + D_4g
    D_tot_err = math.hypot(D_us_err, D_4g_err)

    # Physical width conversion (Abreu et al. 2206.03848: Gamma_0 = 8032.502933 us^-1)
    alpha = 7.2973525693e-3
    Gamma_0 = 8032.502933
    unit_D = Gamma_0 * (alpha / PI)**3

    print(f"  B_2gamma cross-check (Abreu 2206.03848) = {B_2g:+.16f}")
    print(f"  B_4gamma cross-check (Lee   1712.05173) = {B_4g:+.16f}")
    print(f"  Re c_p^(2)(m_e)                         = {Re_cp2:+.16f}")
    print("-" * 76)
    print(f"  D_p^(nC, 1S0, HV)(m_e)     [NEW]        = {D_nC:+14.9f}")
    print(f"  D_p^(deriv)(m_e)           [NEW in D_p] = {D_deriv:+14.9f}")
    print(f"  D_p^(cross, f2)(m_e)       [NEW]        = {D_cross_f2:+14.9f}")
    print(f"  D_p^(cross, c2)(m_e)       [NEW]        = {D_cross_c2:+14.9f}")
    print(f"  D_p^(us)(m_e)              [Baker 2014] = {D_us:+14.6f} +/- {D_us_err:.6f}")
    print(f"  D_p^(3L, VP-1PR) (n_h^2)   [NEW]        = {D_1PR:+14.12f}")
    print(f"  D_p^(3L, VP-1PI) (n_h)     [NEW]        = {D_1PI:+14.12f}")
    print("-" * 76)
    print(f"  Known 2-gamma subtotal (excl. c_p0^3)   = {D_2g_known:+14.6f} +/- {D_us_err:.6f}")
    print(f"  D_p^(4gamma)               [AP99 + L18] = {D_4g:+14.6f} +/- {D_4g_err:.6f}")
    print("=" * 76)
    print(f"  D_p = {D_tot_known:+.4f} +/- {D_tot_err:.4f} + 2 c_{{p,0}}^{{(3,non-VP)}}(m_e)")
    print(f"  1 unit of D_p              = {unit_D:.6e} us^-1")
    print(f"  Delta Gamma_p (3-loop VP)  = {D_VP * unit_D:+.6e} us^-1")
    print(f"  Delta Gamma_p (known D_p)  = {D_tot_known * unit_D:+.6e} +/- {D_tot_err * unit_D:.2e} us^-1")


if __name__ == "__main__":
    t0 = time.perf_counter()
    D_1PR, D_1PI, D_VP = run_part1()
    D_nC, D_deriv, D_cross_f2, D_an_sum = run_part2()
    run_part3(D_1PR, D_1PI, D_VP, D_nC, D_deriv, D_cross_f2, D_an_sum)
    print(f"\nALL CHECKS PASSED in {time.perf_counter() - t0:.2f} s.")
