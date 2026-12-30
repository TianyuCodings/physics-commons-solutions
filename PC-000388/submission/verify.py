#!/usr/bin/env python3
"""
Self-contained verification script for PC-000388 (Revision Round 1):
Direct observation of the acceleration-induced Unruh response.

Reproduces published baselines (Crispino-Higuchi-Matsas RMP 2008,
Costa-Matsas PRD 1995, Biermann et al. PRD 2020, Levin PRD 2025 vs
LCHK PRD 2021, Lynch PRD 2025, Luo et al. PRL 2026, Stargen PRD 2026,
Bailey-Nilsson-Star 2026) and verifies all five theoretical and numerical
results, including all Revision Round 1 checks:
  Stage 1: Published baseline reproductions & exact audits of Stargen (2026)
           and Luo et al. (2026).
  Stage 2: Theorem 1 & Theorem 1b -- exact Pauli-Jordan commutator identities,
           elementary positivity proof for universal finite-time Unruh heating
           in 3+1D scalar and 3+1D QED dipole detectors, and the restricted
           static QED blackbody cooling theorem (reproducing heating at fast
           Gaussian switching sigma*T = 0.1, 0.02; proving the global cubic
           remainder bound Delta_BB(x,w) <= (1/2) kappa_BB(x) w^2 + (M3/6)|w|^3,
           the universal H^{3/2}/H^1 Sobolev cooling condition, the band-limited
           support condition |w| <= w_*(x), and the exact Gaussian phase diagram).
  Stage 3: Theorem 2 -- proven closed-form analytical rapidity lower bounds
           vs. converged finite-basis Rayleigh-Ritz numerical estimates (upper
           bounds on the exact optimum) across x in [0.1, 5.0], basis-size
           convergence checks (M = 4..24 QED, M = 6..28 scalar), fixed vs.
           gap-adaptive switching (Debye asymptotics).
  Stage 4: Non-stationary finite-duration linear acceleration in 3+1D scalar
           and 3+1D QED (longitudinal Ez and transverse Ex), exact rational
           coincidence limits proving jerk-squared polarization anisotropy,
           and finite-plateau/ramp KMS design rules.
  Stage 5: Unified KMS-flatness diagnostic, triple-locked physical feasibility,
           and exact ambient thermal background audit (Costa-Matsas scalar
           boosted bath, transverse EM dipole boosted bath, and exact
           accelerated 3+1D QED Bessel-K0 thermal-burst mode sum) establishing
           exact environment-temperature ceilings at 100 GV/m and 1 TV/m.

Dependencies: Python 3 stdlib, numpy, scipy only. No network, no file I/O.
"""

import os

# Pin BLAS/OpenMP threads BEFORE importing numpy/scipy
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
from fractions import Fraction
import numpy as np
from scipy import integrate, interpolate, linalg, optimize, special


# =============================================================================
# Shared Elementary Functions (Zero-Cancellation Safe Implementations)
# =============================================================================

def h_planck(u):
    """Dimensionless Planck factor h(u) = u / (exp(u) - 1), overflow/cancellation safe."""
    u = np.asarray(u, dtype=float)
    scalar = (u.ndim == 0)
    u = np.atleast_1d(u)
    out = np.empty_like(u)
    small = np.abs(u) < 1e-6
    us = u[small]
    out[small] = 1.0 - 0.5 * us + us**2 / 12.0 - us**4 / 720.0
    pos = (~small) & (u > 0.0)
    up = u[pos]
    out[pos] = np.where(
        up > 700.0, 0.0,
        up * np.exp(-np.minimum(up, 700.0)) / (-np.expm1(-np.minimum(up, 700.0)))
    )
    neg = (~small) & (u < 0.0)
    un = u[neg]
    out[neg] = un / np.expm1(un)
    return float(out[0]) if scalar else out


def h_even(u):
    """Even part h_even(u) = (u/2) coth(u/2), overflow/cancellation safe."""
    u = np.abs(np.asarray(u, dtype=float))
    scalar = (u.ndim == 0)
    u = np.atleast_1d(u)
    out = np.empty_like(u)
    small = u < 1e-5
    us = u[small]
    out[small] = 1.0 + us**2 / 12.0 - us**4 / 720.0
    ul = u[~small]
    em = np.exp(-np.minimum(ul, 700.0))
    out[~small] = 0.5 * ul * (1.0 + em) / (-np.expm1(-np.minimum(ul, 700.0)))
    return float(out[0]) if scalar else out


def g_qed(u):
    """3+1D QED Rindler spectral factor g(u) = (u^2 + 4*pi^2) * h(u)."""
    return (u**2 + 4.0 * np.pi**2) * h_planck(u)


def g_qed_even(u):
    """Even part g_even(u) = (u^2 + 4*pi^2) * (u/2) coth(u/2)."""
    return (u**2 + 4.0 * np.pi**2) * h_even(u)


def g_bb(u):
    """Static 3+1D QED blackbody spectral factor g_BB(u) = u^2 * h(u) = u^3/(e^u - 1)."""
    return (u**2) * h_planck(u)


def g_bb_even(u):
    """Even part g_BB,even(u) = (u^3/2) coth(u/2)."""
    return (u**2) * h_even(u)


def Delta0_over_h(x, w):
    """Normalized scalar switching kernel Delta_0(x, w) / h(x)."""
    hx = h_planck(x)
    return (0.5 * (h_planck(x + w) + h_planck(x - w)) - hx) / hx


def DeltaEM_over_g(x, w):
    """Normalized 3+1D QED switching kernel Delta_EM(x, w) / g(x)."""
    gx = g_qed(x)
    return (0.5 * (g_qed(x + w) + g_qed(x - w)) - (1.0 + 3.0 * w**2 / (x**2 + 4.0 * np.pi**2)) * gx) / gx


def Delta_bb(x, w):
    """Static 3+1D QED blackbody switching excess kernel Delta_BB(x, w)."""
    return 0.5 * (g_bb_even(x + w) + g_bb_even(x - w)) - (1.0 + 3.0 * w**2 / (x**2)) * g_bb_even(x)


def kappa_EM(x):
    """Exact second derivative kappa_EM(x) = g_even''(x) - 6 H(x/2) > 0."""
    t = 0.5 * x
    if t < 1e-4:
        return 2.0 * (np.pi**2 / 3.0 - 2.0) + (t**2) * (4.0 * np.pi**2 / 60.0)
    sh, ch = np.sinh(t), np.cosh(t)
    return (2.0 / sh**3) * ((t**2 + np.pi**2) * (t * ch - sh) - 2.0 * t**2 * sh)


def kappa_BB(x):
    """Exact second derivative kappa_BB(x) = g_BB,even''(x) - (6/x^2) g_BB,even(x)."""
    t = 0.5 * x
    if t < 1e-4:
        return -4.0 + 4.0 * t**2 / 15.0
    sh, ch = np.sinh(t), np.cosh(t)
    return (2.0 * t**2 / sh**3) * (t * ch - 3.0 * sh)


def eps_T_from_delta(x, delta):
    """Exact relative temperature excess eps_T = (T_eff - T_U) / T_U from rate excess delta."""
    if x < 1e-6:
        return delta
    inv_ratio = 1.0 - (1.0 / x) * np.log((1.0 + delta) / (1.0 + delta * np.exp(-x)))
    return 1.0 / inv_ratio - 1.0


# =============================================================================
# STAGE 1: Published Baseline Reproductions & Exact Corrections
# =============================================================================

def stage1_baselines():
    print("=" * 78)
    print("STAGE 1: PUBLISHED BASELINE REPRODUCTIONS & AUDITS")
    print("=" * 78)

    # 1.1 Crispino-Higuchi-Matsas (RMP 2008, 0710.5373) & Biermann et al. (PRD 2020, 2007.09523)
    def P1_unruh(g):
        return np.tanh(0.5 * np.pi * g)

    def P2_DK(g):
        gt = 0.5 * (g - 2.0)
        if abs(gt) < 1e-12:
            return 8.0 / (5.0 * np.sqrt(3.0))
        s = np.sign(gt)
        F1 = (1.0 + 41.0 * gt / 45.0 - 23.0 * gt**2 / 18.0 - 8.0 * gt**3 / 15.0 + 14.0 * gt**4 / 15.0
              - (8.0 * s / (5.0 * np.sqrt(3.0))) * (1.0 + 11.0 * gt / 12.0 - 17.0 * gt**2 / 12.0
                                                    - 13.0 * gt**3 / 24.0 + gt**4))
        F2 = (8.0 / (5.0 * np.sqrt(3.0))) * (1.0 + 14.0 * gt / 3.0 + 8.0 * gt**2
                                             + 23.0 * gt**3 / 3.0 + 10.0 * gt**4 / 3.0 + 2.0 * gt**5 / 3.0)
        return F2 / (F1 * np.exp(-np.sqrt(12.0) * abs(gt)) + s * F2)

    g_e = 2.00231930436
    p1_ge, p2_ge = P1_unruh(g_e), P2_DK(g_e)
    p2_st = P2_DK(2.0)
    assert abs(p2_st - 8.0 / (5.0 * np.sqrt(3.0))) < 1e-14
    assert abs(p2_ge - 0.924353) < 1e-5
    assert abs(p1_ge - 0.996299) < 1e-5
    assert abs(P2_DK(1.2) - 0.004729) < 1e-5
    assert P2_DK(0.5) < -0.95 and P1_unruh(0.5) > 0.65
    print(f"[1.1a] Storage ring (0710.5373): P_ST={p2_st:.6f}, P2(g_e)={p2_ge:.6f} vs P1(g_e)={p1_ge:.6f}; "
          f"P2(1.2)={P2_DK(1.2):.6f}, P2(0.5)={P2_DK(0.5):+.6f}")

    # Circular ultra-relativistic T_circ/T_U & finite-v exact integral (2007.09523)
    def T_circ_ur_over_TU(x):
        c = np.sqrt(3.0) / np.pi
        return x / np.logaddexp(0.0, c * x + np.log(2.0 * c * x))

    xs_c = np.logspace(-2, 2.5, 2000)
    tc_ur = np.array([T_circ_ur_over_TU(x) for x in xs_c])
    dlnT_dlnx = np.gradient(np.log(tc_ur), np.log(xs_c))
    peak_ST_ur = float(np.max(dlnT_dlnx))
    x_peak_ST = float(xs_c[np.argmax(dlnT_dlnx)])
    kms_ur_band = float(np.max(np.abs(tc_ur[(xs_c >= 0.1) & (xs_c <= 20.0)] - 1.0)))
    assert abs(T_circ_ur_over_TU(1e-4) - np.pi / (2.0 * np.sqrt(3.0))) < 1e-4
    assert abs(T_circ_ur_over_TU(1e4) - np.pi / np.sqrt(3.0)) < 1e-2

    def F_circ_3d(E, v):
        gam = 1.0 / np.sqrt(1.0 - v**2)
        om_g = 1.0 / (v * gam)
        R = v**2 * gam**2

        def rem(s):
            if s < 1e-4:
                wreg = 1.0 / (48.0 * np.pi**2)
            else:
                denom = (gam * s)**2 - 4.0 * R**2 * np.sin(0.5 * om_g * s)**2
                wreg = -(1.0 / (4.0 * np.pi**2)) * (1.0 / denom - 1.0 / s**2)
            return wreg - (v**2 / (4.0 * np.pi**2)) / (s**2 + 1.0)

        tot = 0.0
        for a_i, b_i in [(0.0, 10.0), (10.0, 40.0), (40.0, 150.0), (150.0, 600.0)]:
            val, _ = integrate.quad(rem, a_i, b_i, weight="cos", wvar=abs(E),
                                    limit=200, epsabs=1e-11, epsrel=1e-10)
            tot += val
        f_inert = -E / (2.0 * np.pi) if E < 0 else 0.0
        return f_inert + 2.0 * tot + (v**2 / (4.0 * np.pi)) * np.exp(-abs(E))

    tc_v99 = []
    for x in [0.5, 2.0, 5.0]:
        E = x / (2.0 * np.pi)
        fp = F_circ_3d(+E, 0.99)
        fm = F_circ_3d(-E, 0.99)
        assert abs((fm - fp) - E / (2.0 * np.pi)) < 1e-9
        tc_v99.append(x / np.log(fm / fp))
    assert abs(tc_v99[0] - T_circ_ur_over_TU(0.5)) < 3e-3
    assert abs(tc_v99[2] - T_circ_ur_over_TU(5.0)) < 3e-3

    xs_v5 = np.array([0.4, 0.5, 1.0, 2.0, 5.0])
    tc_v5 = []
    for x in xs_v5:
        E = x / (2.0 * np.pi)
        fp = F_circ_3d(+E, 0.5)
        fm = fp + E / (2.0 * np.pi)
        tc_v5.append(x / np.log(fm / fp))
    tc_v5 = np.array(tc_v5)
    st_v5_est = np.max(np.diff(np.log(tc_v5)) / np.diff(np.log(xs_v5)))
    assert st_v5_est > 0.25
    print(f"[1.1b] Circular 3+1D (0710.5373 / 2007.09523): T_circ/T_U sweeps {np.pi/(2*np.sqrt(3)):.4f} -> "
          f"{np.pi/np.sqrt(3):.4f}, peak S_T(v->1)={peak_ST_ur:.4f} at x={x_peak_ST:.2f}, "
          f"Delta_KMS([0.1,20])={kms_ur_band:.4f}; v=0.99 matches UR to <0.25%; v=0.5 S_T_max={st_v5_est:.3f}")

    # 1.2 Levin (PRD 2025, 2409.12398) vs LCHK (PRD 2021, 1903.00043) & Lynch (PRD 2025, 2505.21292)
    max_pv_err = 0.0
    for r in [0.0, 0.1, 0.5, 1.0, 2.0]:
        im_val, _ = integrate.quad(lambda y: np.sin(r * y) / np.sinh(0.5 * y), 0.0, 60.0,
                                   limit=200, epsabs=1e-13, epsrel=1e-12)
        exact_val = np.pi * np.tanh(np.pi * r)
        max_pv_err = max(max_pv_err, abs(im_val - exact_val))
    assert max_pv_err < 1e-12
    print(f"[1.2]  CERN-NA63 (2409.12398 vs 1903.00043): PV integral max err={max_pv_err:.2e} "
          f"(Levin S_tr(0)=0 vs LCHK S_LCHK(0)=alpha*a^2/3); Lynch (2505.21292) a(w) propto w => S_T = +1.000")

    # 1.3 Luo et al. (PRL 2026, 2510.24163): C=0 exact & C=1 complex-argument audit
    wq = 2.0 * np.pi * 200e3
    wp = 2.0 * np.pi * 25e3
    g0 = 2.0 * np.pi * 5e3
    Td = 0.2e-3
    theta = np.arctan(wp * Td)

    luo_ratios = {}
    for beta in [0.1, 0.5, 1.0, 5.0, 20.0]:
        alpha = 2.0 * np.pi * wq * beta
        pref = (g0**2 / (wp**2 + Td**(-2))) * (2.0 * np.pi * wq / alpha)
        P_exc_0 = pref * np.exp((np.pi - 2.0 * theta) * wq / alpha) / np.expm1(2.0 * np.pi * wq / alpha)
        P_emi_0 = pref * np.exp((2.0 * theta - np.pi) * wq / alpha) / (-np.expm1(-2.0 * np.pi * wq / alpha))
        eta_eff_0 = (P_exc_0 / np.exp((np.pi - 2.0 * theta) * wq / alpha)) / (
            P_emi_0 / np.exp((2.0 * theta - np.pi) * wq / alpha))
        assert abs(eta_eff_0 - np.exp(-1.0 / beta)) < 1e-13

        def amp_C1(sign):
            re_f = lambda s: np.exp(-s) * np.real(np.exp(1j * wp * Td * s) * (alpha * Td * s + 1.0)**(sign * 1j * wq / alpha))
            im_f = lambda s: np.exp(-s) * np.imag(np.exp(1j * wp * Td * s) * (alpha * Td * s + 1.0)**(sign * 1j * wq / alpha))
            vr, _ = integrate.quad(re_f, 0.0, 30.0, limit=400, epsabs=1e-11, epsrel=1e-10)
            vi, _ = integrate.quad(im_f, 0.0, 30.0, limit=400, epsabs=1e-11, epsrel=1e-10)
            return (g0 * Td)**2 * (vr**2 + vi**2)

        P_exc_1, P_emi_1 = amp_C1(+1), amp_C1(-1)
        luo_ratios[beta] = (P_exc_1 / P_emi_1) / (P_exc_0 / P_emi_0)
    assert abs(luo_ratios[0.1] - 19.02923) < 1e-3
    assert abs(luo_ratios[0.5] - 1.17938) < 1e-3
    assert abs(luo_ratios[1.0] - 1.05351) < 1e-3
    assert abs(luo_ratios[5.0] - 1.00298) < 1e-3
    print(f"[1.3]  Trapped ion (2510.24163): C=0 exact eta_eff=exp(-1/beta) to 1e-13; "
          f"C=1/C=0 ratio = {luo_ratios[0.1]:.2f}x (beta=0.1), {luo_ratios[0.5]:.4f} (beta=0.5), "
          f"{luo_ratios[1.0]:.4f} (beta=1.0), {luo_ratios[5.0]:.5f} (beta=5.0)")

    # 1.4 Stargen (PRD 113, 065007, 2026; 2501.09676): exact boxcar rate & correction of Eq. (14)
    def dotF_quad(E, a, T):
        si, _ = special.sici(E * T)
        f_inert = (E / (2.0 * np.pi)) * (-(1.0 if E < 0 else 0.0) + np.cos(E * T) / (np.pi * E * T)
                                         + si / np.pi - 0.5 * np.sign(E))

        def w_reg(u):
            if u < 1e-5:
                return (a**2 / (48.0 * np.pi**2)) * (1.0 - (a * u)**2 / 20.0)
            return -(1.0 / (4.0 * np.pi**2)) * (a**2 / (4.0 * np.sinh(0.5 * a * u)**2) - 1.0 / u**2)

        val, _ = integrate.quad(lambda u: np.cos(E * u) * w_reg(u), 0.0, T, limit=200, epsabs=1e-13, epsrel=1e-12)
        return f_inert + 2.0 * val

    def dotF_exact_series(E, a, T):
        unruh = (E / (2.0 * np.pi)) / np.expm1(2.0 * np.pi * E / a)
        r = E / a
        z = np.exp(-a * T)
        s = 0.0j
        zn = 1.0
        for n in range(1, 500):
            zn *= z
            term = (n / (n + 1j * r)) * zn
            s += term
            if abs(term) < 1e-16:
                break
        return unruh + (a / (2.0 * np.pi**2)) * np.real(np.exp(-1j * E * T) * s)

    def dotF_stargen_printed(E, a, T):
        r = E / a
        z = np.exp(-a * T)
        f1 = 1.0 + 0j
        zn = 1.0
        for n in range(1, 500):
            zn *= z
            term = (1j * r / (n + 1j * r)) * zn
            f1 += term
            if abs(term) < 1e-16:
                break
        NT = (a / (2.0 * np.pi * E)) * (np.cos(E * T) / np.tanh(0.5 * a * T) - 2.0 * np.real(np.exp(-1j * E * T) * f1))
        return (E / (2.0 * np.pi)) * (1.0 / np.expm1(2.0 * np.pi * E / a) + NT)

    max_st_corr_err = 0.0
    for (E, a, T) in [(1.0, 1.0, 2.0), (1.0, 1.0, 5.0), (1.0, 1.0, 10.0), (5.0, 1.0, 4.0), (0.3, 1.0, 3.0)]:
        q_val = dotF_quad(E, a, T)
        s_val = dotF_exact_series(E, a, T)
        max_st_corr_err = max(max_st_corr_err, abs(q_val - s_val))
    assert max_st_corr_err < 1e-14
    err_printed_T10 = abs(dotF_stargen_printed(1.0, 1.0, 10.0) - dotF_quad(1.0, 1.0, 10.0))
    assert err_printed_T10 > 0.02
    print(f"[1.4]  Stargen (2501.09676) Eq. (14) correction: exact series matches quadrature to {max_st_corr_err:.2e}; "
          f"printed Eq. (14) misses +cos(ET) (err={err_printed_T10:.4f} at aT=10 vs Unruh=2.98e-4)")

    # 1.5 Bailey-Nilsson-Star (2026, 2609.33029): KMS-contour shift reproduction of Figs. 2-4
    def Gamma_std_massive(mu, Om, asig):
        pref = (mu / (8.0 * np.pi**2)) * np.exp(-np.pi * Om + np.pi**2 / (4.0 * asig**2))
        freq = Om - np.pi / (2.0 * asig**2)

        def integrand(s):
            c = np.cosh(0.5 * s)
            arg = 2.0 * mu * c
            if arg > 600.0:
                return 0.0
            return np.exp(-s**2 / (4.0 * asig**2)) * np.cos(freq * s) * special.k1(arg) / c

        val, _ = integrate.quad(integrand, 0.0, min(40.0, 10.0 * asig), limit=150, epsabs=1e-11, epsrel=1e-10)
        return 2.0 * pref * val

    xh, wh = np.polynomial.hermite.hermgauss(50)

    def Gamma_LV(m_a, Om, asig, delta, kappa, vc=0.0):
        vs = vc + asig * xh
        vals = np.array([
            Gamma_std_massive(m_a * np.sqrt(1.0 + delta * np.cosh(2.0 * v) + kappa * np.sinh(2.0 * v)), Om, asig)
            / (1.0 + delta * np.cosh(2.0 * v) + kappa * np.sinh(2.0 * v))
            for v in vs
        ])
        return float(np.sum(wh * vals) / np.sqrt(np.pi))

    asig_ref = 10.0
    g_m1 = Gamma_LV(1.0, 0.0, asig_ref, 0.0, 0.0)
    g_m12 = Gamma_LV(1.2, 0.0, asig_ref, 0.0, 0.0)
    g_lv2_0 = Gamma_LV(1.0, 0.0, asig_ref, 6.7e-7, 0.0, vc=0.0)
    g_lv2_4 = Gamma_LV(1.0, 0.0, asig_ref, 6.7e-7, 0.0, vc=4.0)
    g_lv2_8 = Gamma_LV(1.0, 0.0, asig_ref, 6.7e-7, 0.0, vc=8.0)
    g_m12_09 = Gamma_LV(1.2, 0.9, asig_ref, 0.0, 0.0)
    g_lv2_09 = Gamma_LV(1.0, 0.9, asig_ref, 6.7e-7, 0.0)
    disc_09 = (g_m12_09 - g_lv2_09) / g_m12_09
    assert 0.0045 < g_m1 < 0.0052 and 0.0030 < g_m12 < 0.0035
    assert g_lv2_0 > g_lv2_4 > g_lv2_8 > 0.0018
    assert disc_09 > 0.05
    print(f"[1.5]  Bailey-Nilsson-Star (2609.33029, a*sig={asig_ref:.0f}): Gamma(0) m=1:{g_m1:.5f}, m=1.2:{g_m12:.5f}, "
          f"LV2(vc=0,4,8)={g_lv2_0:.5f},{g_lv2_4:.5f},{g_lv2_8:.5f}; disc(Om/a=0.9)={disc_09:+.4f}")


# =============================================================================
# STAGE 2: Theorem 1 & Theorem 1b -- Unruh Heating & Restricted Blackbody Cooling
# =============================================================================

def stage2_theorem1():
    print("\n" + "=" * 78)
    print("STAGE 2: THEOREM 1 & 1b -- UNRUH HEATING & RESTRICTED BLACKBODY COOLING")
    print("=" * 78)

    # 2.1 Exact power-series proof of g_even^{(4)}(2t) > 0 for all t > 0
    def P3(k):
        return 2 * k * (k - 1) * (k - 2) - 36 * k * (k - 1) + (18 * np.pi**2 + 162) * k - (108 * np.pi**2 + 162)

    def P1(k):
        return 22 * k * (k - 1) * (k - 2) - 36 * k * (k - 1) + (22 * np.pi**2 - 18) * k + (-12 * np.pi**2 + 18)

    assert abs((1.0 / 9.0) * P3(1) + P1(1)) < 1e-11
    assert abs(P3(3) + P1(3)) < 1e-11
    c5 = 9.0 * P3(5) + P1(5)
    assert abs(c5 - 64.0 * (15.0 - np.pi**2)) < 1e-10 and c5 > 328.0
    for k in range(7, 103, 2):
        assert P3(k) > 57.0 and P1(k) > 0.0
    # Verify exact derivatives P3'(k) = 6(k-7)^2 + 18*pi^2 - 92 > 0 and P1'(k) = 66(k-17/11)^2 + 22*pi^2 - 1052/11 > 0
    for k_f in [1.0, 5.0, 7.0, 12.0]:
        h_k = 1e-6
        dP3_num = (P3(k_f + h_k) - P3(k_f - h_k)) / (2.0 * h_k)
        dP1_num = (P1(k_f + h_k) - P1(k_f - h_k)) / (2.0 * h_k)
        dP3_ana = 6.0 * (k_f - 7.0)**2 + 18.0 * np.pi**2 - 92.0
        dP1_ana = 66.0 * (k_f - 17.0 / 11.0)**2 + 22.0 * np.pi**2 - 1052.0 / 11.0
        assert abs(dP3_num - dP3_ana) < 1e-6 and dP3_ana > 0.0
        assert abs(dP1_num - dP1_ana) < 1e-5 and dP1_ana > 0.0

    def F_num(t):
        return (-(12 * t**2 + 4 * np.pi**2 + 6) * np.sinh(3 * t)
                + (2 * t**3 + (2 * np.pi**2 + 18) * t) * np.cosh(3 * t)
                + (-36 * t**2 - 12 * np.pi**2 + 18) * np.sinh(t)
                + (22 * t**3 + (22 * np.pi**2 - 18) * t) * np.cosh(t))

    for x in [0.5, 1.5, 4.0]:
        t = 0.5 * x
        g4_ana = F_num(t) / (4.0 * np.sinh(t)**5)
        h = 1e-2
        g4_fd = (g_qed_even(x + 2 * h) - 4 * g_qed_even(x + h) + 6 * g_qed_even(x)
                 - 4 * g_qed_even(x - h) + g_qed_even(x - 2 * h)) / h**4
        assert abs(g4_ana - g4_fd) / abs(g4_ana) < 1e-4 and g4_ana > 0.0
    print(f"[2.1]  Exact power-series proof of g_even^(4)(2t) > 0 verified: "
          f"k=1,3 cancel; k=5 coeff = 64(15-pi^2) = {c5:.4f} > 0; P3(7) = {P3(7):.4f} > 0")

    # 2.2 Global QED bound Delta_EM(x, w) >= (1/2) kappa_EM(x) w^2
    xs_grid = np.array([0.01, 0.5, 1.0, 2.0, 5.0, 10.0, 15.0])
    ws_grid = np.array([0.05, 0.5, 2.0, 6.0, 15.0])
    min_ratio = np.inf
    for x in xs_grid:
        kx = kappa_EM(x)
        assert kx > 0.0
        gx = g_qed(x)
        for w in ws_grid:
            d_em = DeltaEM_over_g(x, w) * gx
            min_ratio = min(min_ratio, d_em / (0.5 * kx * w**2))
    assert min_ratio >= 1.0 - 1e-10
    print(f"[2.2]  Global QED bound Delta_EM(x,w) >= (1/2) kappa_EM(x) w^2 verified: "
          f"min ratio = {min_ratio:.8f} >= 1; kappa_EM(0+) = {kappa_EM(0.0):.6f}")

    # 2.3 Theorem 1b: Exact static blackbody derivatives, global M3 bound, and fast-switching heating vs cooling
    t_c = optimize.brentq(lambda t: np.tanh(t) - t / 3.0, 2.0, 4.0, xtol=1e-15)
    x_c = 2.0 * t_c
    assert abs(x_c - 5.969409170716) < 1e-11

    def g_bb_3(u):
        """Exact odd third derivative g_BB,even'''(u)."""
        u = np.asarray(u, dtype=float)
        scalar = (u.ndim == 0)
        u1 = np.atleast_1d(u)
        sgn = np.sign(u1)
        t = 0.5 * np.abs(u1)
        out = np.empty_like(t)
        sm = t < 1e-3
        us = 2.0 * t[sm]
        out[sm] = 2.0 * us - (1.0 / 6.0) * us**3 + (1.0 / 120.0) * us**5
        bg = t > 40.0
        out[bg] = 3.0
        md = (~sm) & (~bg)
        tm = t[md]
        sh, ch = np.sinh(tm), np.cosh(tm)
        c, s2 = ch / sh, 1.0 / sh**2
        out[md] = 3.0 * c - 9.0 * tm * s2 + 9.0 * tm**2 * c * s2 - tm**3 * s2 * (s2 + 2.0 * c**2)
        res = sgn * out
        return float(res[0]) if scalar else res

    def g_bb_4(u):
        """Exact fourth derivative g_BB,even^(4)(u), overflow- and cancellation-safe for all u >= 0."""
        t = 0.5 * abs(u)
        if t < 0.05:
            # g_BB,even(u) = u^2 + u^4/12 - u^6/720 + u^8/30240 - u^10/1209600 + ...
            # 4th derivative: 2 - u^2/2 + u^4/18 - u^6/240 + ...
            uu = 2.0 * t
            return 2.0 - 0.5 * uu**2 + uu**4 / 18.0 - uu**6 / 240.0
        if t > 200.0:
            return 0.0
        em2 = np.exp(-2.0 * t)
        em4 = em2 * em2
        em6 = em4 * em2
        num = (0.5 * (2 * t**3 - 12 * t**2 + 18 * t - 6)
               + 0.5 * (22 * t**3 - 36 * t**2 - 18 * t + 18) * em2
               + 0.5 * (22 * t**3 + 36 * t**2 - 18 * t - 18) * em4
               + 0.5 * (2 * t**3 + 12 * t**2 + 18 * t + 6) * em6)
        # 4 sinh^5(t) = (1/8) e^{5t} (1 - e^{-2t})^5 -> ratio carries e^{-2t}
        return (8.0 * em2 * num) / ((-np.expm1(-2.0 * t))**5)

    # Verify all 4 exponential polynomial coeffs of g_bb_4(2t) are strictly positive for t >= 4 (u >= 8)
    for t in [4.0, 4.5, 5.0, 10.0, 50.0]:
        assert (2 * t**3 - 12 * t**2 + 18 * t - 6) > 0.0
        assert (22 * t**3 - 36 * t**2 - 18 * t + 18) > 0.0
        assert (22 * t**3 + 36 * t**2 - 18 * t - 18) > 0.0
        assert (2 * t**3 + 12 * t**2 + 18 * t + 6) > 0.0
        assert g_bb_4(2.0 * t) > 0.0

    # Locate exact zeros of g_bb_4 on [0, 8] and certify 0 <= g_bb_3(u) <= M3 and |g_bb_4(u)| <= 2
    u1_bb = optimize.brentq(g_bb_4, 2.5, 4.0, xtol=1e-14)
    u2_bb = optimize.brentq(g_bb_4, 6.0, 8.0, xtol=1e-14)
    M3 = g_bb_3(u1_bb)
    m2_bb = g_bb_3(u2_bb)
    u_cert = np.linspace(0.0, 8.0, 8001)
    g3_cert = g_bb_3(u_cert)
    g4_cert = np.array([g_bb_4(u) for u in u_cert])
    assert np.min(g3_cert) >= 0.0 and np.max(g3_cert) <= M3 + 1e-12
    assert np.max(np.abs(g4_cert)) <= 2.0 + 1e-12
    assert np.all(g4_cert[(u_cert > 0.0) & (u_cert < u1_bb - 1e-3)] > 0.0)
    assert np.all(g4_cert[(u_cert > u1_bb + 1e-3) & (u_cert < u2_bb - 1e-3)] < 0.0)
    assert np.all(g4_cert[u_cert > u2_bb + 1e-3] > 0.0)
    assert abs(M3 - 3.2955234334) < 1e-7
    assert abs(m2_bb - 2.97448787) < 1e-6
    assert g_bb_3(8.0) < 3.0  # increasing toward 3 on [8, inf)

    # Verify global pointwise upper bound Delta_BB(x, w) <= (1/2) kappa_BB(x) w^2 + (M3/6) |w|^3
    # via zero-cancellation Taylor integral remainder R(x,w)/w^3 = (1/4) int_0^1 (1-z)^2 [g'''(x+wz) - g'''(x-wz)] dz
    xg32, wg32 = np.polynomial.legendre.leggauss(32)
    z32, wz32 = 0.5 * (xg32 + 1.0), 0.5 * wg32
    max_R_over_w3 = 0.0
    for x in [0.01, 0.5, 1.0, 2.0, 4.0, 5.9, 8.0]:
        for w in [0.01, 0.5, 2.0, 5.0, 10.0, 50.0, 500.0]:
            r_w3 = 0.25 * float(np.sum(wz32 * (1.0 - z32)**2 * (g_bb_3(x + w * z32) - g_bb_3(x - w * z32))))
            max_R_over_w3 = max(max_R_over_w3, r_w3)
            assert r_w3 <= M3 / 6.0
    print(f"[2.3a] Theorem 1b global bound verified: M3 = g_BB'''({u1_bb:.6f}) = {M3:.8f}, "
          f"M3/6 = {M3/6.0:.6f}, 3/M3 = {3.0/M3:.6f}; max R(x,w)/w^3 = {max_R_over_w3:.6f} <= M3/6")

    # Verify unique positive root w_*(x) of Delta_BB(x, w) = 0 for x in (0, x_c) and exact identity Delta_BB(x, x) = -2x^3/sinh(x)
    wstar_vals = {}
    for x in [0.001, 1.0, 3.0, 5.0, 5.969]:
        ws_root = optimize.brentq(lambda w: Delta_bb(x, w), 1e-4, 20.0, xtol=1e-13)
        wstar_vals[x] = ws_root
        assert ws_root >= x_c - 1e-9
        w_in = np.linspace(1e-4, ws_root - 1e-4, 400)
        w_out = np.linspace(ws_root + 1e-4, 60.0, 400)
        assert np.all(Delta_bb(x, w_in) < 0.0) and np.all(Delta_bb(x, w_out) > 0.0)
        assert abs(Delta_bb(x, x) - (-2.0 * x**3 / np.sinh(x))) < 1e-12
    print(f"[2.3b] Band-limited cooling threshold w_*(x) > x_c={x_c:.6f}: "
          f"w_*(0+)={wstar_vals[0.001]:.4f}, w_*(1)={wstar_vals[1.0]:.4f}, "
          f"w_*(3)={wstar_vals[3.0]:.4f}, w_*(5)={wstar_vals[5.0]:.4f}, w_*(x_c-)={wstar_vals[5.969]:.4f}")

    # Direct quadrature for Gaussian switching chi(tau) = exp(-tau^2/(2*sigma^2))
    # (|chi_hat(w)|^2 propto exp(-(sigma*T)^2 * w^2))
    def T_eff_gauss(x_val, sigT, mode):
        def F(sgn):
            # Split at y = 0 (i.e. w = -sgn*x_val) for zero-warning machine precision
            lim = max(12.0 / sigT + abs(x_val), 35.0)
            pts = [-sgn * x_val]

            def f(w):
                y = sgn * x_val + w
                if y > 500.0:
                    return 0.0
                poly = (y**2 + 4.0 * np.pi**2) if mode == "unruh" else (y**2)
                return np.exp(-(sigT * w)**2) * poly * h_planck(y)

            val, _ = integrate.quad(f, -lim, lim, points=pts, limit=250, epsabs=1e-12, epsrel=1e-11)
            return val
        return x_val / np.log(F(-1.0) / F(+1.0))

    # Reproduce reviewer's fast-switching heating check at x=1: sigma*T = 0.1 (~1.88) and 0.02 (~9.4)
    Tbb_01 = T_eff_gauss(1.0, 0.1, "bb")
    Tbb_002 = T_eff_gauss(1.0, 0.02, "bb")
    Tu_01 = T_eff_gauss(1.0, 0.1, "unruh")
    assert abs(Tbb_01 - 1.884364) < 1e-4 and Tbb_01 > 1.0
    assert abs(Tbb_002 - 9.403113) < 1e-3 and Tbb_002 > 1.0
    assert Tu_01 > 1.0

    # Exact Gaussian crossover sigma_c(x)*T using zero-cancellation composite GL on Delta_bb
    xg24, wg24 = np.polynomial.legendre.leggauss(24)

    def delta_bb_gauss_gl(x_val, sigT):
        w_max = max(10.0 / sigT, x_val + 10.0)
        edges = sorted(set([0.0, min(x_val, w_max), min(2.0 / sigT, w_max), min(5.0 / sigT, w_max), w_max]))
        tot = 0.0
        for a_i, b_i in zip(edges[:-1], edges[1:]):
            wn = 0.5 * (b_i - a_i) * xg24 + 0.5 * (b_i + a_i)
            wt = 0.5 * (b_i - a_i) * wg24
            tot += float(np.sum(wt * np.exp(-(sigT * wn)**2) * Delta_bb(x_val, wn)))
        return tot

    sig_c = {}
    sig_suff = {}
    for x in [0.01, 1.0, 2.0, 3.0, 4.0, 5.0, 5.969]:
        sc = optimize.brentq(lambda s: delta_bb_gauss_gl(x, s), 0.10, 0.30, xtol=1e-12)
        ss = 2.0 * M3 / (3.0 * np.sqrt(np.pi) * abs(kappa_BB(x)))
        assert sc < ss  # proven Sobolev sufficient threshold strictly implies cooling
        assert delta_bb_gauss_gl(x, ss) < 0.0
        sig_c[x] = sc
        sig_suff[x] = ss

    # Check re-entrant Gaussian cooling ceiling x_max_gauss above x_c
    def min_delta_g(x_val):
        ss = np.linspace(0.20, 0.32, 60)
        vals = [delta_bb_gauss_gl(x_val, s) for s in ss]
        i0 = int(np.argmin(vals))
        res = optimize.minimize_scalar(lambda s: delta_bb_gauss_gl(x_val, s),
                                       bounds=(ss[max(0, i0 - 1)], ss[min(len(ss) - 1, i0 + 1)]),
                                       method="bounded")
        return res.fun

    x_max_gauss = optimize.brentq(min_delta_g, 6.8, 6.9, xtol=1e-10)
    assert abs(x_max_gauss - 6.856650) < 1e-4

    # Check benchmark a*sigma = 2*pi*sigma*T = 3.0 (sigma*T = 0.4775 > 0.3510 proven Sobolev bound at x=1!)
    su = 3.0 / (2.0 * np.pi)
    assert su > sig_suff[1.0]
    Tu_3 = T_eff_gauss(1.0, su, "unruh")
    Tb_3 = T_eff_gauss(1.0, su, "bb")
    assert abs(Tu_3 - 1.0699) < 1e-4 and abs(Tb_3 - 0.5356) < 1e-4

    # Compactly supported windows at x=1: exact cooling eta_c = 2*pi*T_dur*T vs Sobolev proven bound
    n_pi_c, n_gl_c = 200, 12
    xgc, wgc = np.polynomial.legendre.leggauss(n_gl_c)
    u_c = np.concatenate([0.5 * np.pi * xgc + (k + 0.5) * np.pi for k in range(n_pi_c)])
    w_c = np.concatenate([0.5 * np.pi * wgc for _ in range(n_pi_c)])

    def ft_hann_u(u):
        out = np.empty_like(u)
        near = np.abs(u - np.pi) < 1e-5
        out[near] = 0.5 - (u[near] - np.pi) / (2.0 * np.pi)
        uo = u[~near]
        out[~near] = (np.sin(uo) / uo) * (np.pi**2 / (np.pi**2 - uo**2))
        return out

    def ft_poly2_u(u):
        out = np.empty_like(u)
        sm = np.abs(u) < 1e-2
        us = u[sm]
        out[sm] = 16.0 / 15.0 - 16.0 * us**2 / 105.0 + 4.0 * us**4 / 945.0
        ul = u[~sm]
        out[~sm] = 16.0 * ((3.0 - ul**2) * np.sin(ul) - 3.0 * ul * np.cos(ul)) / (ul**5)
        return out

    def ft_bh_u(u):
        # Exact zero-endpoint 4-term Blackman-Harris (a0 - a1 + a2 - a3 = 0, chi in H^{5/2}_0([-1,1]))
        a = [0.35875, 0.48829, 0.14128, 0.01174]
        res = np.zeros_like(u)
        for k, ak in enumerate(a):
            if k == 0:
                res += ak * 2.0 * np.sin(u) / u
            else:
                kp = k * np.pi
                near = np.abs(u - kp) < 1e-5
                term = np.empty_like(u)
                term[near] = 1.0
                uo = u[~near]
                term[~near] = ((-1)**k) * 2.0 * uo * np.sin(uo) / (uo**2 - kp**2)
                res += ak * term
        return res

    win_bb = {}
    for wname, ft_fn in [("Hann", ft_hann_u), ("(1-s^2)^2", ft_poly2_u), ("BH", ft_bh_u)]:
        ch2 = ft_fn(u_c)**2
        sob_u = float(np.sum(w_c * ch2 * u_c**3) / np.sum(w_c * ch2 * u_c**2))
        eta_c_w = optimize.brentq(lambda et: float(np.sum(w_c * ch2 * Delta_bb(1.0, (4.0 * np.pi / et) * u_c))),
                                  0.5, 40.0, xtol=1e-8)
        eta_s_w = (4.0 * np.pi * sob_u) * (M3 / (3.0 * abs(kappa_BB(1.0))))
        assert eta_c_w < eta_s_w
        win_bb[wname] = (eta_c_w, eta_s_w)

    print(f"[2.3c] Gaussian BB fast-switching heating (x=1): sigma*T=0.1 -> T_eff/T={Tbb_01:.4f}, "
          f"sigma*T=0.02 -> T_eff/T={Tbb_002:.4f}")
    print(f"       Exact Gaussian crossover sigma_c*T: x->0+:{sig_c[0.01]:.5f}, x=1:{sig_c[1.0]:.5f} (2pi*sc={2*np.pi*sig_c[1.0]:.4f}), "
          f"x->x_c-:{sig_c[5.969]:.5f}; x_max_gauss={x_max_gauss:.4f}")
    print(f"       Sobolev proven Gaussian cooling bound: x=1: sigma*T > {sig_suff[1.0]:.4f} (2pi*s > {2*np.pi*sig_suff[1.0]:.3f}), "
          f"x=2: > {sig_suff[2.0]:.4f}, x=3: > {sig_suff[3.0]:.4f}")
    print(f"       At 2pi*sigma*T = 3.0 (sigma*T={su:.4f} > {sig_suff[1.0]:.4f}), x=1: Unruh={Tu_3:.4f} (>1) vs BB={Tb_3:.4f} (<1)")
    print(f"       Compact windows (x=1, eta=2pi*T_dur*T): "
          + " | ".join(f"{k}: exact eta_c={v[0]:.2f}, Sobolev suff>{v[1]:.2f}" for k, v in win_bb.items()))


# =============================================================================
# STAGE 3: Theorem 2 -- Proven Lower Bounds vs. Rayleigh-Ritz Optimal Estimates
# =============================================================================

def stage3_theorem2():
    print("\n" + "=" * 78)
    print("STAGE 3: THEOREM 2 -- PROVEN LOWER BOUNDS VS. RAYLEIGH-RITZ ESTIMATES")
    print("=" * 78)

    # 3.1 Verify scalar monotonicity Lemma & (-Delta)^(1/2) ground state
    for k in range(3, 50):
        coeff = 0.25 * (3**(2 * k + 1) - 3) - (2 * k + 1) * (2 * k) * (2 * k - 1)
        assert coeff > 0
    xs_m = np.logspace(-3, 1.3, 80)
    ws_m = np.logspace(-3, 1.5, 80)
    X, W = np.meshgrid(xs_m, ws_m, indexing="ij")
    assert np.min(Delta0_over_h(X, W) - (h_even(W) - 1.0)) > 0.0
    ws_t = np.logspace(-4, 3, 2000)
    assert np.min((h_even(ws_t) - 1.0) - ws_t**2 / (12.0 + 2.0 * ws_t)) > 0.0

    # Composite Gauss-Legendre u-quadrature on [0, 800*pi] (outside Fresnel zone up to M=28)
    n_pi, n_gl = 800, 10
    xg, wg = np.polynomial.legendre.leggauss(n_gl)
    u_q = np.concatenate([0.5 * np.pi * xg + (k + 0.5) * np.pi for k in range(n_pi)])
    w_q = np.concatenate([0.5 * np.pi * wg for _ in range(n_pi)])
    u_max = n_pi * np.pi

    def make_scalar_rr(M_s):
        xs_s, ws_s = np.polynomial.legendre.leggauss(4 * M_s + 10)
        th_s = np.arccos(xs_s)
        Bs = np.array([np.sin((2 * n + 1) * th_s) for n in range(M_s)])
        G0_s = (Bs * ws_s) @ Bs.T
        odd_s = 2 * np.arange(M_s) + 1
        Phi_s = np.array([((-1)**n) * np.pi * (2 * n + 1) * special.jv(2 * n + 1, u_q) / u_q for n in range(M_s)])

        def opt(x, eta):
            hx = h_planck(x)
            ker = Delta0_over_h(x, (4.0 * np.pi / eta) * u_q)
            A = (1.0 / np.pi) * ((Phi_s * (ker * w_q)) @ Phi_s.T) + (2.0 * np.pi / (eta * hx)) * np.outer(odd_s, odd_s) / u_max
            d = float(linalg.eigvalsh(A, G0_s)[0])
            return d, eps_T_from_delta(x, d)

        return opt, G0_s, Phi_s, odd_s

    def make_qed_rr(M_q):
        xs_q, ws_q = np.polynomial.legendre.leggauss(4 * M_q + 12)
        th_q = np.arccos(xs_q)
        B0q = np.array([(1.0 - xs_q**2)**1.5 * special.eval_gegenbauer(2 * n, 2.0, xs_q) for n in range(M_q)])
        B1q = np.array([-0.5 * (2 * n + 1) * (2 * n + 3) * np.sin((2 * n + 2) * th_q) for n in range(M_q)])
        G0_q = (B0q * ws_q) @ B0q.T
        G1_q = (B1q * ws_q) @ B1q.T
        P_q = np.array([(2 * n + 3) * (2 * n + 2) * (2 * n + 1) for n in range(M_q)], dtype=float)
        Psi_q = np.array([((-1)**n) * 0.5 * np.pi * P_q[n] * special.jv(2 * n + 2, u_q) / (u_q**2) for n in range(M_q)])

        def opt(x, eta):
            gx = g_qed(x)
            ker = DeltaEM_over_g(x, (4.0 * np.pi / eta) * u_q)
            A = ((1.0 / np.pi) * ((Psi_q * (ker * w_q)) @ Psi_q.T)
                 + (32.0 * np.pi**3 / (eta**3 * gx)) * (0.25 * np.outer(P_q, P_q) / u_max))
            B = G0_q + (48.0 * np.pi**2 / (eta**2 * (x**2 + 4.0 * np.pi**2))) * G1_q
            d = float(linalg.eigvalsh(A, B)[0])
            return d, eps_T_from_delta(x, d)

        return opt, G0_q, G1_q, Psi_q, P_q

    opt_scalar, G0_s, Phi_s, odd_s = make_scalar_rr(14)
    opt_scalar_28, _, _, _ = make_scalar_rr(28)
    opt_qed, G0_q, G1_q, Psi_q, P_q = make_qed_rr(12)
    opt_qed_24, _, _, _, _ = make_qed_rr(24)

    # Fractional Laplacian eigenvalue lambda_1^{(1/2)} on (-1, 1)
    H_half = (1.0 / np.pi) * ((Phi_s * (u_q * w_q)) @ Phi_s.T) + np.outer(odd_s, odd_s) / u_max
    lam1_half = float(linalg.eigvalsh(H_half, G0_s)[0])
    assert abs(lam1_half - 1.1577738837) < 2e-6
    print(f"[3.1]  Scalar monotonicity Lemma & (-Delta)^(1/2) ground state verified: "
          f"lambda_1^(1/2) = {lam1_half:.8f} (exact 1.15777388)")

    # Parseval check for QED basis
    G0_q_ft = (1.0 / np.pi) * ((Psi_q * w_q) @ Psi_q.T)
    G1_q_ft = (1.0 / np.pi) * ((Psi_q * (u_q**2 * w_q)) @ Psi_q.T) + 0.125 * np.outer(P_q, P_q) / (u_max**2)
    assert np.max(np.abs(G0_q - G0_q_ft)) / np.max(np.abs(G0_q)) < 2e-6
    assert np.max(np.abs(G1_q - G1_q_ft)) / np.max(np.abs(G1_q)) < 1e-5

    def lb_scalar(x, eta):
        d = (4.0 * np.pi**2 * lam1_half**2) / (3.0 * eta**2 + 2.0 * np.pi * lam1_half * eta)
        return d, eps_T_from_delta(x, d)

    def lb_qed(x, eta):
        gx = g_qed(x)
        d = (2.0 * np.pi**4 / eta**2) * (kappa_EM(x) / gx) / (1.0 + 12.0 * np.pi**4 / (eta**2 * (x**2 + 4.0 * np.pi**2)))
        return d, eps_T_from_delta(x, d)

    # 3.2 Verify two-sided sandwich: LB <= exact infimum <= RR(M_hi) <= RR(M_lo)
    for eta in [5.0, 10.0, 20.0, 40.0]:
        for x in [0.1, 1.0, 3.0, 5.0]:
            ds_l, es_l = lb_scalar(x, eta)
            ds_14, es_14 = opt_scalar(x, eta)
            ds_28, es_28 = opt_scalar_28(x, eta)
            assert ds_l <= ds_28 <= ds_14 + 1e-12 and es_l <= es_28 <= es_14 + 1e-12
            dq_l, eq_l = lb_qed(x, eta)
            dq_12, eq_12 = opt_qed(x, eta)
            dq_24, eq_24 = opt_qed_24(x, eta)
            assert dq_l <= dq_24 <= dq_12 + 1e-12 and eq_l <= eq_24 <= eq_12 + 1e-12

    c_sc_asym = np.pi**4 / 3.0
    c_qed_asym = np.pi**2 * (np.pi**2 - 6.0) / 3.0
    _, e_sc_100 = opt_scalar(0.01, 100.0)
    _, e_qd_100 = opt_qed(0.01, 100.0)
    assert abs(e_sc_100 * 100.0**2 / c_sc_asym - 1.0) < 0.04
    assert abs(e_qd_100 * 100.0**2 / c_qed_asym - 1.0) < 0.05
    print(f"[3.2]  Two-sided sandwich LB <= exact inf <= RR(2M) <= RR(M) verified across all (x, eta); "
          f"leading constants: Scalar pi^4/3={c_sc_asym:.4f}, QED pi^2(pi^2-6)/3={c_qed_asym:.4f} (ratio={c_sc_asym/c_qed_asym:.3f}x)")

    # 3.3 Full comparison table: Proven Closed-Form Lower Bounds eta_LB vs. Rayleigh-Ritz Estimates eta_RR
    print("[3.3]  Criterion B (eps_T <= eps_max): Proven Analytical Lower Bound [eta_LB] vs. Rayleigh-Ritz Upper Estimate [eta_RR]:")
    max_conv_qed, max_conv_sc = 0.0, 0.0
    for model, fn_lb, fn_rr, fn_rr2 in [
        ("QED   ", lb_qed, opt_qed, opt_qed_24),
        ("Scalar", lb_scalar, opt_scalar, opt_scalar_28),
    ]:
        for et in [0.10, 0.05, 0.01]:
            row = []
            for x in [0.1, 1.0, 3.0, 5.0]:
                e_lb = optimize.brentq(lambda e: fn_lb(x, e)[1] - et, 0.5, 200.0, xtol=1e-7)
                e_rr = optimize.brentq(lambda e: fn_rr(x, e)[1] - et, 1.0, 200.0, xtol=1e-7)
                e_rr2 = optimize.brentq(lambda e: fn_rr2(x, e)[1] - et, 1.0, 200.0, xtol=1e-7)
                assert e_lb < e_rr2 <= e_rr + 1e-4
                diff = abs(e_rr - e_rr2)
                if model.strip() == "QED":
                    max_conv_qed = max(max_conv_qed, diff)
                else:
                    max_conv_sc = max(max_conv_sc, diff)
                row.append(f"x={x:.1f}: LB={e_lb:5.2f}, RR={e_rr2:5.2f}")
            print(f"       {model} eps<={et:4.2f} | " + " | ".join(row))
    assert max_conv_qed < 3e-4 and max_conv_sc < 1e-3
    # Verify commutator-weighted duty factor of smooth H^{3/2}_0 QED optimal window chi_opt at x=1, eta=16.867
    def qed_opt_duty(x_val, eta_val):
        gx = g_qed(x_val)
        ker = DeltaEM_over_g(x_val, (4.0 * np.pi / eta_val) * u_q)
        A = ((1.0 / np.pi) * ((Psi_q * (ker * w_q)) @ Psi_q.T)
             + (32.0 * np.pi**3 / (eta_val**3 * gx)) * (0.25 * np.outer(P_q, P_q) / u_max))
        B = G0_q + (48.0 * np.pi**2 / (eta_val**2 * (x_val**2 + 4.0 * np.pi**2))) * G1_q
        _, evecs = linalg.eigh(A, B)
        c_opt = evecs[:, 0]
        c0 = sum(c_opt[n] * special.eval_gegenbauer(2 * n, 2.0, 0.0) for n in range(len(P_q)))
        c_opt = c_opt / c0
        return 0.5 * float(c_opt @ (G0_q @ c_opt)), 0.5 * float(c_opt @ (B @ c_opt))

    l2_d1, ref_d1 = qed_opt_duty(1.0, 16.867)
    assert abs(l2_d1 - 0.4568) < 2e-3 and abs(ref_d1 - 0.5064) < 2e-3
    print(f"       Basis-doubling convergence (M=12->24 QED, M=14->28 Scalar): "
          f"max |Delta eta_RR| = {max_conv_qed:.2e} (QED), {max_conv_sc:.2e} (Scalar); "
          f"chi_opt(x=1,eta=16.87) duty ||chi||^2/eta={l2_d1:.4f}, F_ref/(eta*W)={ref_d1:.4f}")

    # 3.4 Criterion A (rate purity delta <= delta_max at x=1): Proven LB vs RR estimate
    print("[3.4]  Criterion A (rate purity delta <= delta_max at x=1): Proven LB vs. Rayleigh-Ritz Estimate:")
    qed_lb_sat = (1.0 + 4.0 * np.pi**2) * kappa_EM(1.0) / (6.0 * g_qed(1.0))
    assert abs(qed_lb_sat - 0.695167) < 1e-5
    for model, fn_lb, fn_rr in [("Scalar", lb_scalar, opt_scalar_28), ("QED   ", lb_qed, opt_qed_24)]:
        vals = []
        for dt in [1.0, 0.10, 0.05, 0.01]:
            e_rr = optimize.brentq(lambda e: fn_rr(1.0, e)[0] - dt, 1.0, 200.0, xtol=1e-5)
            if model.strip() == "QED" and dt >= qed_lb_sat:
                vals.append(f"d<={dt:4.2f}: LB=n/a, RR={e_rr:5.2f}")
            else:
                e_lb = optimize.brentq(lambda e: fn_lb(1.0, e)[0] - dt, 0.5, 200.0, xtol=1e-5)
                assert e_lb < e_rr
                vals.append(f"d<={dt:4.2f}: LB={e_lb:5.2f}, RR={e_rr:5.2f}")
        print(f"       {model} | " + " | ".join(vals))

    # 3.5 Fixed compact window comparison vs optimal at eta = 20 (Scalar)
    def ft_hann(u):
        out = np.empty_like(u)
        near = np.abs(u - np.pi) < 1e-5
        out[near] = 0.5 - (u[near] - np.pi) / (2.0 * np.pi)
        uo = u[~near]
        out[~near] = (np.sin(uo) / uo) * (np.pi**2 / (np.pi**2 - uo**2))
        return out, 0.75

    def ft_bh(u):
        # Exact zero-endpoint 4-term Blackman-Harris (a0 - a1 + a2 - a3 = 0, chi in H^{5/2}_0([-1,1]))
        a = [0.35875, 0.48829, 0.14128, 0.01174]
        norm2 = 2.0 * a[0]**2 + sum(ak**2 for ak in a[1:])
        res = np.zeros_like(u)
        for k, ak in enumerate(a):
            if k == 0:
                res += ak * 2.0 * np.sin(u) / u
            else:
                kp = k * np.pi
                near = np.abs(u - kp) < 1e-5
                term = np.empty_like(u)
                term[near] = 1.0
                uo = u[~near]
                term[~near] = ((-1)**k) * 2.0 * uo * np.sin(uo) / (uo**2 - kp**2)
                res += ak * term
        return res, norm2

    xg16, wg16 = np.polynomial.legendre.leggauss(16)
    s_fine = np.concatenate([0.5 / 32.0 * xg16 + (j + 0.5) / 32.0 for j in range(32)])
    wt_fine = np.concatenate([0.5 / 32.0 * wg16 for _ in range(32)])
    f_gev = np.exp(-1.0 / (1.0 - s_fine**2))
    norm2_gev = 2.0 * np.sum(wt_fine * f_gev**2)
    # Gevrey C_0^inf FT decays as exp(-sqrt(2u)) (< 1e-15 for u >= 200*pi); avoid spatial-grid aliasing above 200*pi
    chat_gev = np.zeros_like(u_q)
    u_gev_mask = u_q < 200.0 * np.pi
    chat_gev[u_gev_mask] = 2.0 * (np.cos(np.outer(u_q[u_gev_mask], s_fine)) @ (wt_fine * f_gev))

    eta_cmp = 20.0
    w_cmp = (4.0 * np.pi / eta_cmp) * u_q
    xs_w = [1.0, 5.0, 15.0, 25.0]
    print(f"[3.5]  Window comparison at eta={eta_cmp:.0f} (Scalar eps_T):")
    for wname, (ch, n2) in [("Hann cos^2", ft_hann(u_q)), ("Blackman-Harris", ft_bh(u_q)), ("Gevrey C_0^inf", (chat_gev, norm2_gev))]:
        es = [eps_T_from_delta(x, (1.0 / np.pi) * np.sum(w_q * (ch**2) * Delta0_over_h(x, w_cmp)) / n2) for x in xs_w]
        print(f"       {wname:16s} | " + " | ".join(f"x={x:4.1f}:{e:.4f}" for x, e in zip(xs_w, es)))
        for x, e in zip(xs_w, es):
            assert e > opt_scalar(x, eta_cmp)[1]
    es_opt = [opt_scalar(x, eta_cmp)[1] for x in xs_w]
    print(f"       {'RR chi_opt':16s} | " + " | ".join(f"x={x:4.1f}:{e:.4f}" for x, e in zip(xs_w, es_opt)))

    # 3.6 Exact Debye saddle-point large-x saturation for gap-adaptive (1-s^2)^{gamma*x}
    def Phi_debye(z):
        if z < 1.0:
            r = np.sqrt(1.0 - z**2)
            return r - 1.0 - np.log(0.5 * (1.0 + r))
        return -(1.0 - np.log(2.0)) - np.log(z)

    s_deb = 2.0 * np.pi / 20.0
    res_deb = optimize.minimize_scalar(
        lambda g: max(-1.0 + 2.0 * g * np.log(1.0 + s_deb**2), 2.0 * g * Phi_debye(1.0 / (2.0 * s_deb * g))),
        bounds=(1e-4, 5.0), method="bounded"
    )
    eps_deb_20 = -1.0 / res_deb.fun - 1.0
    assert abs(eps_deb_20 - 0.03981) < 1e-4
    print(f"[3.6]  Gap-adaptive (1-s^2)^(gamma*x) large-x Debye saturation at eta=20: "
          f"gamma_opt={res_deb.x:.4f}, eps_T(x->inf)={eps_deb_20:.5f}")


# =============================================================================
# STAGE 4: Non-Stationary Finite-Duration Acceleration & QED Jerk Anisotropy
# =============================================================================

def stage4_nonstationary():
    print("\n" + "=" * 78)
    print("STAGE 4: NON-STATIONARY FINITE-DURATION ACCELERATION & QED JERK ANISOTROPY")
    print("=" * 78)

    def poly_mul(p, q, deg):
        out = [Fraction(0)] * (deg + 1)
        for i in range(min(len(p), deg + 1)):
            for j in range(min(len(q), deg + 1 - i)):
                out[i + j] += p[i] * q[j]
        return out

    def poly_exp(p, deg):
        out = [Fraction(0)] * (deg + 1)
        out[0] = Fraction(1)
        term = [Fraction(0)] * (deg + 1)
        term[0] = Fraction(1)
        for k in range(1, deg + 1):
            term = [x / k for x in poly_mul(term, p, deg)]
            for i in range(deg + 1):
                out[i] += term[i]
        return out

    def poly_inv(p, deg):
        out = [Fraction(0)] * (deg + 1)
        out[0] = Fraction(1)
        for k in range(1, deg + 1):
            out[k] = -sum(p[j] * out[k - j] for j in range(1, k + 1))
        return out

    for (a, b, c, d) in [(1, 0, 0, 0), (0, 1, 0, 0), (1, 0, 1, 0), (2, 3, 5, 7)]:
        a, b, c, d = map(Fraction, (a, b, c, d))
        eu = poly_exp([Fraction(0), a, b / 2, c / 6, d / 24, Fraction(0), Fraction(0)], 6)
        ev = poly_exp([Fraction(0), -a, -b / 2, -c / 6, -d / 24, Fraction(0), Fraction(0)], 6)
        dU_s = [eu[2 * m] / (Fraction(4)**m * (2 * m + 1)) for m in range(3)]
        dV_s = [ev[2 * m] / (Fraction(4)**m * (2 * m + 1)) for m in range(3)]
        P_s2 = poly_mul(dU_s, dV_s, 2)
        invP = poly_inv(P_s2, 2)
        invP2 = poly_mul(invP, invP, 2)
        assert invP2[1] + a * a / 6 == 0
        kz = invP2[2] + (a * c - b * b) / 24
        em = poly_exp([Fraction(0), -b / 8, -d / 384], 2)
        ep = poly_exp([Fraction(0), +b / 8, +d / 384], 2)
        t1 = poly_mul(poly_mul(dU_s, em, 2), poly_mul(dU_s, em, 2), 2)
        t2 = poly_mul(poly_mul(dV_s, ep, 2), poly_mul(dV_s, ep, 2), 2)
        avg = [(t1[k] + t2[k]) / 2 for k in range(3)]
        Ex_ser = poly_mul(avg, poly_mul(invP2, invP, 2), 2)
        assert Ex_ser[1] + a * a / 6 == 0
        kx = Ex_ser[2] + (a * c - b * b) / 24
        assert kz == Fraction(11, 720) * a**4 - Fraction(2, 45) * b**2 + Fraction(1, 30) * a * c
        assert kx == Fraction(11, 720) * a**4 - Fraction(11, 360) * b**2 + Fraction(1, 30) * a * c
        assert kx - kz == Fraction(1, 72) * b**2
    print("[4.1]  Exact rational coincidence proof passed:")
    print("       pi^2 K_Ez(tau,tau) = (11/720)a^4 - (2/45)(a')^2 + (1/30)a a''")
    print("       pi^2 K_Ex(tau,tau) = (11/720)a^4 - (11/360)(a')^2 + (1/30)a a''")
    print("       <E'_x^2 - E'_z^2>_reg = +(a')^2 / (72 pi^2) >= 0 (exact jerk-squared anisotropy)")

    def eta_pulse(tau, a0, Ta, tr):
        y1, y2 = (tau + 0.5 * Ta) / tr, (tau - 0.5 * Ta) / tr
        lc1 = np.abs(y1) + np.log1p(np.exp(-2.0 * np.abs(y1)))
        lc2 = np.abs(y2) + np.log1p(np.exp(-2.0 * np.abs(y2)))
        return 0.5 * a0 * tr * (lc1 - lc2)

    def a_pulse(tau, a0, Ta, tr):
        return 0.5 * a0 * (np.tanh((tau + 0.5 * Ta) / tr) - np.tanh((tau - 0.5 * Ta) / tr))

    def da_pulse(tau, a0, Ta, tr):
        return 0.5 * (a0 / tr) * (1.0 / np.cosh((tau + 0.5 * Ta) / tr)**2 - 1.0 / np.cosh((tau - 0.5 * Ta) / tr)**2)

    def dda_pulse(tau, a0, Ta, tr):
        y1, y2 = (tau + 0.5 * Ta) / tr, (tau - 0.5 * Ta) / tr
        return -(a0 / tr**2) * (np.tanh(y1) / np.cosh(y1)**2 - np.tanh(y2) / np.cosh(y2)**2)

    def build_null_increments(tau_grid, et_fn):
        N = len(tau_grid)
        xg, wg = np.polynomial.legendre.leggauss(8)
        du_cell = np.empty(N - 1)
        dv_cell = np.empty(N - 1)
        for k in range(N - 1):
            t0, t1 = tau_grid[k], tau_grid[k + 1]
            ts = 0.5 * (t1 - t0) * xg + 0.5 * (t1 + t0)
            ws = 0.5 * (t1 - t0) * wg
            et = et_fn(ts)
            du_cell[k] = np.sum(ws * np.exp(et))
            dv_cell[k] = np.sum(ws * np.exp(-et))
        dU = np.zeros((N, N))
        dV = np.zeros((N, N))
        for j in range(N - 1):
            cU = np.cumsum(du_cell[j:])
            cV = np.cumsum(dv_cell[j:])
            dU[j + 1:, j] = cU
            dU[j, j + 1:] = -cU
            dV[j + 1:, j] = cV
            dV[j, j + 1:] = -cV
        return dU, dV

    def solve_pulse(Ta, tr, sig_sw, xs, a0=1.0, L_override=None):
        L = L_override if L_override is not None else max(6.5 * sig_sw, 0.5 * Ta + 5.0 * tr)
        N = max(321, int(2.0 * L / 0.11) + 1)
        if N % 2 == 0:
            N += 1
        tau = np.linspace(-L, L, N)
        dt = tau[1] - tau[0]
        chi = np.exp(-0.5 * (tau / sig_sw)**2)
        et_fn = lambda t: eta_pulse(t, a0, Ta, tr)
        et_vec = et_fn(tau)
        a_vec = a_pulse(tau, a0, Ta, tr)
        da_vec = da_pulse(tau, a0, Ta, tr)
        dda_vec = dda_pulse(tau, a0, Ta, tr)
        chi_a = a_vec * chi

        dU, dV = build_null_increments(tau, et_fn)
        S = tau[:, None] - tau[None, :]
        P = dU * dV
        mask = np.abs(S) > 1e-12
        A_prod = np.outer(a_vec, a_vec)

        K_sc = np.zeros_like(S)
        K_sc[mask] = (-1.0 / (4.0 * np.pi**2)) * (1.0 / P[mask] - 1.0 / S[mask]**2)
        np.fill_diagonal(K_sc, a_vec**2 / (48.0 * np.pi**2))

        K_Ez = np.zeros_like(S)
        K_Ez[mask] = (1.0 / np.pi**2) * (1.0 / P[mask]**2 - 1.0 / S[mask]**4 + (A_prod[mask] / 6.0) / S[mask]**2)
        np.fill_diagonal(K_Ez, (1.0 / np.pi**2) * ((11.0 / 720.0) * a_vec**4 - (2.0 / 45.0) * da_vec**2 + (1.0 / 30.0) * a_vec * dda_vec))

        E_sum = et_vec[:, None] + et_vec[None, :]
        t1 = (dU * np.exp(-0.5 * E_sum))**2
        t2 = (dV * np.exp(+0.5 * E_sum))**2
        K_Ex = np.zeros_like(S)
        K_Ex[mask] = (1.0 / np.pi**2) * (0.5 * (t1[mask] + t2[mask]) / P[mask]**3 - 1.0 / S[mask]**4 + (A_prod[mask] / 6.0) / S[mask]**2)
        np.fill_diagonal(K_Ex, (1.0 / np.pi**2) * ((11.0 / 720.0) * a_vec**4 - (11.0 / 360.0) * da_vec**2 + (1.0 / 30.0) * a_vec * dda_vec))

        Nfft = 1
        while Nfft < 8 * N:
            Nfft *= 2
        chi_pad = np.zeros(Nfft)
        chi_pad[:N] = chi
        chia_pad = np.zeros(Nfft)
        chia_pad[:N] = chi_a
        om = np.fft.fftshift(2.0 * np.pi * np.fft.fftfreq(Nfft, d=dt))
        dom = om[1] - om[0]
        chat2 = np.fft.fftshift((np.abs(np.fft.fft(chi_pad)) * dt)**2)
        chihat_a2 = np.fft.fftshift((np.abs(np.fft.fft(chia_pad)) * dt)**2)
        cs_chi = interpolate.CubicSpline(om, chat2)
        cs_chia = interpolate.CubicSpline(om, chihat_a2)
        xg6, wg6 = np.polynomial.legendre.leggauss(6)

        def halfline_moment(cs, arr, Es, power):
            k = int(np.searchsorted(om, -Es)) - 1
            if k < 2:
                return 0.0
            ok = om[:k + 1]
            u = -Es - ok
            f = arr[:k + 1] * (u**power)
            trap = (np.sum(f) - 0.5 * f[0] - 0.5 * f[-1]) * dom
            b = om[k]
            ub = -Es - b
            c0, c1, c2, c3 = cs(b), cs(b, 1), cs(b, 2), cs(b, 3)
            if power == 1:
                fp_b = c1 * ub - c0
                fppp_b = c3 * ub - 3.0 * c2
            else:
                fp_b = c1 * ub**3 - 3.0 * c0 * ub**2
                fppp_b = c3 * ub**3 - 9.0 * c2 * ub**2 + 18.0 * c1 * ub - 6.0 * c0
            em_corr = -(dom**2 / 12.0) * fp_b + (dom**4 / 720.0) * fppp_b
            ws = 0.5 * (-Es - b) * xg6 + 0.5 * (-Es + b)
            wts = 0.5 * (-Es - b) * wg6
            rem = float(np.sum(wts * cs(ws) * ((-Es - ws)**power)))
            return float(trap + em_corr + rem)

        out = {}
        for x in xs:
            E = x * a0 / (2.0 * np.pi)
            res = {}
            for sign, tag in [(+1, "exc"), (-1, "deexc")]:
                Es = sign * E
                v = chi * np.exp(-1j * Es * tau)
                reg_sc = float(np.real(np.conj(v) @ (K_sc @ v)) * dt**2)
                reg_Ez = float(np.real(np.conj(v) @ (K_Ez @ v)) * dt**2)
                reg_Ex = float(np.real(np.conj(v) @ (K_Ex @ v)) * dt**2)
                sing_sc = halfline_moment(cs_chi, chat2, Es, 1) / (4.0 * np.pi**2)
                sing_em1 = halfline_moment(cs_chi, chat2, Es, 3) / (6.0 * np.pi**2)
                sing_em2 = halfline_moment(cs_chia, chihat_a2, Es, 1) / (6.0 * np.pi**2)
                res[tag] = (sing_sc + reg_sc, sing_em1 + sing_em2 + reg_Ez, sing_em1 + sing_em2 + reg_Ex)
            out[x] = {
                "F_exc": res["exc"],
                "T_sc": x / np.log(res["deexc"][0] / res["exc"][0]),
                "T_Ez": x / np.log(res["deexc"][1] / res["exc"][1]),
                "T_Ex": x / np.log(res["deexc"][2] / res["exc"][2]),
                "aniso": res["exc"][2] / res["exc"][1] - 1.0,
            }
        return out, float(np.max(np.abs(K_Ex - K_Ez)))

    r_et, max_aniso_et = solve_pulse(Ta=200.0, tr=1.0, sig_sw=3.0, xs=[0.5, 2.0, 5.0], L_override=24.0)
    assert max_aniso_et < 1e-12

    max_err_sc, max_err_em = 0.0, 0.0
    for x in [0.5, 2.0, 5.0]:
        E = x / (2.0 * np.pi)
        ex_sc, _ = integrate.quad(lambda w: np.exp(-(w * 3.0)**2) * h_planck(2 * np.pi * (E + w)),
                                  -4.0, 4.0, epsabs=1e-13, epsrel=1e-12)
        ex_sc *= 9.0 / (4.0 * np.pi**2)
        ex_em, _ = integrate.quad(lambda w: np.exp(-(w * 3.0)**2) * ((E + w)**2 + 1.0) * h_planck(2 * np.pi * (E + w)),
                                  -4.0, 4.0, epsabs=1e-13, epsrel=1e-12)
        ex_em *= 9.0 / (6.0 * np.pi**2)
        max_err_sc = max(max_err_sc, abs(r_et[x]["F_exc"][0] - ex_sc) / ex_sc)
        max_err_em = max(max_err_em, abs(r_et[x]["F_exc"][1] - ex_em) / ex_em)
        max_err_em = max(max_err_em, abs(r_et[x]["F_exc"][2] - ex_em) / ex_em)
    assert max_err_sc < 1e-10 and max_err_em < 2e-10
    print(f"[4.2]  Eternal Rindler null-coordinate benchmark (a*sig=3): "
          f"scalar max rel err={max_err_sc:.2e}, QED Ez/Ex max rel err={max_err_em:.2e}, "
          f"isotropy |K_Ex-K_Ez|={max_aniso_et:.2e}")

    xs_ns = [0.5, 2.0, 6.0]
    print("[4.3]  Finite-duration plateau sweep (a0*tr=1.5, matched Gaussian sig_sw=Ta/4):")
    for Ta in [8.0, 12.0, 16.0, 24.0]:
        r, _ = solve_pulse(Ta=Ta, tr=1.5, sig_sw=Ta / 4.0, xs=xs_ns)
        print(f"       Ta={Ta:4.1f} | Sc T/Tu: " + " ".join(f"{r[x]['T_sc']:.4f}" for x in xs_ns)
              + " | Ez T/Tu: " + " ".join(f"{r[x]['T_Ez']:.4f}" for x in xs_ns)
              + " | Ex T/Tu: " + " ".join(f"{r[x]['T_Ex']:.4f}" for x in xs_ns))
        if Ta == 16.0:
            assert 1.03 < r[2.0]["T_Ez"] < 1.04 and 1.07 < r[2.0]["T_sc"] < 1.09
        if Ta == 24.0:
            assert r[2.0]["T_Ez"] < 1.02 and r[2.0]["T_sc"] < 1.04

    r_fast, _ = solve_pulse(Ta=10.0, tr=0.3, sig_sw=6.0, xs=[0.5, 2.0, 6.0])
    assert r_fast[0.5]["T_sc"] < 0.90
    assert r_fast[6.0]["T_Ex"] - r_fast[6.0]["T_Ez"] > 0.04
    assert r_fast[6.0]["aniso"] > 0.25
    print(f"[4.4]  Ramp-crossing regime (Ta=10, tr=0.3, sig_sw=6): "
          f"Scalar dilution cooling T/Tu(x=0.5)={r_fast[0.5]['T_sc']:.4f} < 1; "
          f"QED jerk anisotropy at x=6: T_Ex/Tu={r_fast[6.0]['T_Ex']:.4f} vs T_Ez/Tu={r_fast[6.0]['T_Ez']:.4f} "
          f"(Ex/Ez - 1 = {r_fast[6.0]['aniso']:+.3f})")


# =============================================================================
# STAGE 5: Physical Feasibility & Exact Environment-Temperature Audit
# =============================================================================

def stage5_feasibility():
    print("\n" + "=" * 78)
    print("STAGE 5: PHYSICAL FEASIBILITY & EXACT AMBIENT TEMPERATURE AUDIT")
    print("=" * 78)

    hbar = 1.054571817e-34
    c = 2.99792458e8
    kB = 1.380649e-23
    e_ch = 1.602176634e-19
    eps0 = 8.8541878128e-12
    alpha_fs = e_ch**2 / (4.0 * np.pi * eps0 * hbar * c)
    m_e = 9.1093837015e-31
    m_p = 1.67262192369e-27
    a_0_bohr = 5.29177210903e-11
    TU_per_a = hbar / (2.0 * np.pi * c * kB)
    a_S = m_e * c**3 / hbar
    mu_B = e_ch * hbar / (2.0 * m_e)

    # Sanity check: Hydrogen 2p -> 1s Einstein A coefficient
    A_2p1s = (e_ch * 0.7449 * a_0_bohr)**2 * (2.0 * np.pi * 2.466e15)**3 / (3.0 * np.pi * eps0 * hbar * c**3)
    assert abs(A_2p1s / 6.265e8 - 1.0) < 0.005

    # 5.1 Boosted ambient thermal bath:
    #   (a) Costa-Matsas (PRD 52, 3466, 1995; gr-qc/9412030) Eq. (2.6) scalar occupation
    #   (b) Exact Lorentz-transformed transverse EM dipole (B'_x, B'_y) occupation
    #   (c) Exact accelerated Rindler 3+1D QED & scalar Bessel-K0 thermal-burst mode sum
    def n_amb_scalar(x, r_T, gamma):
        u = x * r_T
        if gamma <= 1.0 + 1e-12:
            return 1.0 / np.expm1(u)
        v = np.sqrt(1.0 - 1.0 / gamma**2)
        up = gamma * (1.0 + v) * u
        um = u / (gamma * (1.0 + v))
        num = np.log(-np.expm1(-up)) if up < 500.0 else 0.0
        den = np.log(-np.expm1(-um)) if um < 500.0 else 0.0
        return (num - den) / (2.0 * gamma * v * u)

    xg16, wg16 = np.polynomial.legendre.leggauss(16)

    def n_amb_em_perp(x, r_T, gamma):
        u = x * r_T
        if gamma <= 1.0 + 1e-12:
            return 1.0 / np.expm1(u)
        v = np.sqrt(1.0 - 1.0 / gamma**2)
        pts = [0.0]
        p = min(0.25 / gamma**2, 0.1)
        while p < 2.0:
            pts.append(p)
            p *= 3.0
        pts.append(2.0)
        pts = np.array(pts)
        a, b = pts[:-1, None], pts[1:, None]
        t = (0.5 * (b - a) * xg16[None, :] + 0.5 * (b + a)).ravel()
        w = (0.5 * (b - a) * wg16[None, :]).ravel()
        mu_p = t - 1.0
        arg = gamma * (1.0 / (gamma**2 * (1.0 + v)) + v * t) * u
        ex = np.where(arg > 500.0, 0.0, 0.375 * (1.0 + mu_p**2) / np.expm1(np.minimum(arg, 500.0)))
        return float(np.sum(w * ex))

    def avg_turnaround(fn, x, r_T, eta):
        xg, wg = np.polynomial.legendre.leggauss(24)
        s_cut = min(0.5, 5.0 / eta)
        tot = 0.0
        for a_i, b_i in [(0.0, s_cut), (s_cut, 1.0)]:
            sn = 0.5 * (b_i - a_i) * xg + 0.5 * (b_i + a_i)
            wn = 0.5 * (b_i - a_i) * wg
            vals = np.array([fn(x, r_T, np.cosh(0.5 * eta * s)) for s in sn])
            tot += float(np.sum(wn * (np.cos(0.5 * np.pi * sn)**2) * vals))
        return tot / 0.5

    def K_inu_and_deriv(nu, q):
        t_max = np.arccosh(max(1.0, 40.0 / q + 1.0)) + 0.5
        n_steps = max(40, int(np.ceil(t_max / min(0.1, 0.5 / max(1.0, nu)))) + 1)
        t = np.linspace(0.0, t_max, n_steps)
        h = t[1] - t[0]
        ch = np.cosh(t)
        em = np.exp(-q * ch)
        cn = np.cos(nu * t)
        w = np.ones_like(t)
        w[0] = 0.5
        w[-1] = 0.5
        return float(h * np.sum(w * em * cn)), float(-h * np.sum(w * em * ch * cn))

    def sum_K0(z):
        if z > 40.0:
            return float(special.k0(z))
        if z > 0.2:
            n = np.arange(1, int(np.ceil(40.0 / z)) + 3, dtype=float)
            return float(np.sum(special.k0(n * z)))
        xi_max = np.arccosh(40.0 / z + 1.0) + 0.5
        xi = np.linspace(0.0, xi_max, 120)
        h = xi[1] - xi[0]
        arg = z * np.cosh(xi)
        vals = np.where(arg > 500.0, 0.0, 1.0 / np.expm1(np.minimum(arg, 500.0)))
        w = np.ones_like(xi)
        w[0] = 0.5
        w[-1] = 0.5
        return float(h * np.sum(w * vals))

    def F_tot_bessel_1D(x, r_T, mode="qed"):
        """Exact eternal-Rindler thermal-burst integral (strictly positive, zero cancellation)."""
        nu = x / (2.0 * np.pi)
        beta = 2.0 * np.pi * r_T
        q_scale = 1.0 / (beta + 2.0)

        def integrand(q):
            if q <= 0.0 or q > 150.0 or beta * q > 500.0:
                return 0.0
            K0, Kp = K_inu_and_deriv(nu, q)
            sk0 = sum_K0(beta * q)
            return (q**3) * (Kp**2 + (nu / q)**2 * K0**2) * sk0 if mode == "qed" else q * (K0**2) * sk0

        pts = [0.0, 0.3 * q_scale, 2.0 * q_scale, 10.0 * q_scale, 45.0 * q_scale]
        tot = sum(integrate.quad(integrand, a, b, epsabs=1e-13, epsrel=1e-10, limit=120)[0]
                  for a, b in zip(pts[:-1], pts[1:]))
        pref = np.cosh(np.pi * nu) / (np.pi**2) if mode == "qed" else 2.0 * np.cosh(np.pi * nu) / (np.pi**2)
        return pref * tot

    # Cross-check Cauchy contour shift identity for K_{i*nu} mode integrals to < 1e-14
    nu_chk, q_chk = 0.7, 1.3
    t_chk = np.linspace(-8.0, 8.0, 4001)
    dt_chk = t_chk[1] - t_chk[0]
    u_a, u_b = t_chk - 0.4j, t_chk - 0.5j * np.pi
    I0_a = np.sum(np.exp(-1j * nu_chk * u_a - 1j * q_chk * np.sinh(u_a))) * dt_chk
    I0_b = np.sum(np.exp(-1j * nu_chk * u_b - 1j * q_chk * np.sinh(u_b))) * dt_chk
    assert abs(I0_a - I0_b) < 1e-14

    n_U1 = 1.0 / np.expm1(1.0)
    eta_5_rr = 16.867
    eta_5_lb = 14.964
    gam_5_rr = np.cosh(0.5 * eta_5_rr)
    gam_5_lb = np.cosh(0.5 * eta_5_lb)

    # Cryogenic blueshift check at T_U=1 K, T_lab=0.05 K
    r_stat_cryo = (1.0 / np.expm1(1.0 / 0.05)) / n_U1
    r_sym_cryo = avg_turnaround(n_amb_scalar, 1.0, 1.0 / 0.05, eta_5_rr) / n_U1
    assert r_sym_cryo / r_stat_cryo > 1e5 and r_sym_cryo < 1e-3

    # Exact environment-temperature audit at 100 GV/m (T_U = 71.32 K) & 1 TV/m (T_U = 713.20 K)
    a_100 = e_ch * 100e9 / m_e
    TU_100 = TU_per_a * a_100
    TU_1000 = 10.0 * TU_100

    sc_300_x1 = avg_turnaround(n_amb_scalar, 1.0, TU_100 / 300.0, eta_5_rr) / n_U1
    em_300_x1 = avg_turnaround(n_amb_em_perp, 1.0, TU_100 / 300.0, eta_5_rr) / n_U1
    assert abs(sc_300_x1 - 3.050) < 0.01 and abs(em_300_x1 - 3.420) < 0.01

    print(f"[5.1a] Cryogenic turnaround blueshift (T_U=1K, T_lab=0.05K, x=1, eta=16.87): "
          f"stat={r_stat_cryo:.2e} vs sym={r_sym_cryo:.2e} ({r_sym_cryo/r_stat_cryo:.1e}x)")
    print(f"[5.1b] Exact environment-temperature audit at 100 GV/m (T_U={TU_100:.2f} K, eta=16.87):")

    ceilings = {}
    for x in [1.0, 5.0]:
        Ex = x / (2.0 * np.pi)
        n_Ux = 1.0 / np.expm1(x)
        W_Uq = (Ex * (Ex**2 + 1.0)) / (3.0 * np.pi * np.expm1(x))
        W_Us = Ex / (2.0 * np.pi * np.expm1(x))
        rows = []
        for Tl in [300.0, 77.0, 20.0, 4.2]:
            rT = TU_100 / Tl
            sc = avg_turnaround(n_amb_scalar, x, rT, eta_5_rr) / n_Ux
            em = avg_turnaround(n_amb_em_perp, x, rT, eta_5_rr) / n_Ux
            rq = F_tot_bessel_1D(x, rT, "qed") / (0.5 * eta_5_rr * W_Uq)
            rs = F_tot_bessel_1D(x, rT, "scalar") / (0.5 * eta_5_rr * W_Us)
            eTq = eps_T_from_delta(x, rq)
            rows.append((Tl, sc, em, rq, eTq, rs))
            print(f"       x={x:.0f}, T_lab={Tl:5.1f} K | CM scalar n/nU={sc:8.4e} | EM_perp n/nU={em:8.4e} | "
                  f"QED burst/U={rq:8.4e} (dT/T_U={eTq:8.4e}) | Sc burst/U={rs:8.4e}")

        def qed_eT(Tl):
            rq = F_tot_bessel_1D(x, TU_100 / Tl, "qed") / (0.5 * eta_5_rr * W_Uq)
            return eps_T_from_delta(x, rq)

        T5_sc = optimize.brentq(lambda Tl: avg_turnaround(n_amb_scalar, x, TU_100 / Tl, eta_5_rr) / n_Ux - 0.05, 1.0, 300.0, xtol=1e-3)
        T1_sc = optimize.brentq(lambda Tl: avg_turnaround(n_amb_scalar, x, TU_100 / Tl, eta_5_rr) / n_Ux - 0.01, 1.0, 300.0, xtol=1e-3)
        T5_q = optimize.brentq(lambda Tl: qed_eT(Tl) - 0.05, 1.0, 300.0, xtol=1e-3)
        T1_q = optimize.brentq(lambda Tl: qed_eT(Tl) - 0.01, 1.0, 300.0, xtol=1e-3)
        ceilings[x] = (T5_sc, T1_sc, T5_q, T1_q)
        print(f"       x={x:.0f} T_lab ceilings: scalar n/nU<=5%:{T5_sc:.2f} K, <=1%:{T1_sc:.2f} K | "
              f"QED burst dT/T_U<=5%:{T5_q:.2f} K, <=1%:{T1_q:.2f} K")

    assert 20.5 < ceilings[1.0][0] < 21.2 and 14.5 < ceilings[5.0][0] < 15.2
    assert 31.0 < ceilings[5.0][2] < 32.5 and 13.5 < ceilings[5.0][3] < 14.2

    # Room-temperature (300 K) scaling: 1 TV/m (T_U = 713.2 K) and E_parallel required for <=1% QED bias across x in [1, 5]
    E_1pct_300K_TVm = 0.1 * (300.0 / ceilings[5.0][3])
    eT_1TV_x1 = eps_T_from_delta(1.0, F_tot_bessel_1D(1.0, TU_1000 / 300.0, "qed") / (0.5 * eta_5_rr * ((1.0 / (2.0 * np.pi)) * ((1.0 / (2.0 * np.pi))**2 + 1.0) / (3.0 * np.pi * np.expm1(1.0)))))
    eT_1TV_x5 = eps_T_from_delta(5.0, F_tot_bessel_1D(5.0, TU_1000 / 300.0, "qed") / (0.5 * eta_5_rr * ((5.0 / (2.0 * np.pi)) * ((5.0 / (2.0 * np.pi))**2 + 1.0) / (3.0 * np.pi * np.expm1(5.0)))))
    L_uni_g200 = (c**2 / a_100) * (np.cosh(6.0 + eta_5_rr) - np.cosh(6.0))
    # Exact unidirectional-ramp ambient occupation average on xi in [6, 6 + eta_5_rr] (sin^2 window) at 100 GV/m, 300 K
    xg_u, wg_u = np.polynomial.legendre.leggauss(32)
    sn_u, wn_u = 0.5 * (xg_u + 1.0), 0.5 * wg_u
    w_sin2 = np.sin(np.pi * sn_u)**2
    gams_u = np.cosh(6.0 + eta_5_rr * sn_u)
    uni_sc_x1 = float(np.sum(wn_u * w_sin2 * np.array([n_amb_scalar(1.0, TU_100 / 300.0, g) for g in gams_u])) / (0.5 * n_U1))
    uni_sc_x5 = float(np.sum(wn_u * w_sin2 * np.array([n_amb_scalar(5.0, TU_100 / 300.0, g) for g in gams_u])) / (0.5 / np.expm1(5.0)))
    uni_em_x1 = float(np.sum(wn_u * w_sin2 * np.array([n_amb_em_perp(1.0, TU_100 / 300.0, g) for g in gams_u])) / (0.5 * n_U1))
    uni_em_x5 = float(np.sum(wn_u * w_sin2 * np.array([n_amb_em_perp(5.0, TU_100 / 300.0, g) for g in gams_u])) / (0.5 / np.expm1(5.0)))
    assert uni_sc_x1 < 0.002 and uni_sc_x5 < 0.025 and uni_em_x5 < 0.035
    print(f"[5.1c] Room-temperature (300 K) scaling: 1 TV/m gives QED dT/T_U={eT_1TV_x1:.4f} (x=1), {eT_1TV_x5:.4f} (x=5); "
          f"<=1% across [1,5] requires E >= {E_1pct_300K_TVm:.2f} TV/m (T_U >= {TU_100 * 10.0 * E_1pct_300K_TVm:.0f} K)")
    L_100_rr_cm = ((c**2 / a_100) * (gam_5_rr - 1.0)) * 1e2
    print(f"       Unidirectional ramp (100 GV/m, 300 K, gamma_in=cosh(6)=202): L_uni = {L_uni_g200:.2e} m (vs {L_100_rr_cm:.2f} cm turnaround); "
          f"ramp-avg n/nU = {uni_sc_x1:.4f}/{uni_sc_x5:.4f} (CM scalar x=1/5), {uni_em_x1:.4f}/{uni_em_x5:.4f} (EM_perp x=1/5)")

    # 5.2 Exact sinusoidal laser half-cycle impulse bound: Delta p = 2 m_e c sinh(eta/2) <= 2 a_0 m_e c => a_0 >= sinh(eta/2)
    f_qed_1 = (1.0 * (1.0 + 1.0 / (4.0 * np.pi**2))) / (2.0 * np.pi * np.expm1(1.0))
    assert abs(f_qed_1 - 0.094970675) < 1e-7
    eta_10_lb, eta_10_rr = 9.853, 11.983
    a0_5_lb = np.sinh(0.5 * eta_5_lb)
    a0_5_rr = np.sinh(0.5 * eta_5_rr)
    a0_10_lb = np.sinh(0.5 * eta_10_lb)
    a0_10_rr = np.sinh(0.5 * eta_10_rr)
    eta_max_a0_100 = 2.0 * np.arcsinh(100.0)
    assert eta_max_a0_100 < eta_5_lb and eta_max_a0_100 < eta_10_rr
    print(f"[5.2]  Laser half-cycle impulse bound a0 >= sinh(eta/2) (x=1 QED, f_QED(1)={f_qed_1:.5f}): "
          f"5% KMS: a0 >= {a0_5_lb:.0f} (proven LB) / {a0_5_rr:.0f} (RR opt); "
          f"10% KMS: a0 >= {a0_10_lb:.1f} (proven LB) / {a0_10_rr:.0f} (RR opt); "
          f"a0=100 -> eta_max={eta_max_a0_100:.2f}")

    # 5.3 Exact over-the-barrier ionization (OBI) ceiling on bound hydrogenic ions (at eta_RR=16.87 and eta_LB=14.96)
    ratio_He_ion = (1.0 / 4.0) * (m_e / m_p) * (2.0**2 * alpha_fs**2 / 16.0)
    ratio_U91 = (91.0 / 238.0) * (m_e / m_p) * (92.0**2 * alpha_fs**2 / 16.0)
    P_max_He = (4.0 / 3.0) * alpha_fs * ratio_He_ion**2 * eta_5_rr * f_qed_1
    P_max_U91 = (4.0 / 3.0) * alpha_fs * ratio_U91**2 * eta_5_rr * f_qed_1
    assert P_max_He < 1e-19 and P_max_U91 < 1e-12
    print(f"[5.3]  Exact OBI ionization ceiling on single-shot E1 P_exc (x=1, eta_RR=16.87): "
          f"He+ <= {P_max_He:.2e}, U91+ <= {P_max_U91:.2e}")

    # 5.4 Platform audit table (quoting BOTH proven LB L_req and RR optimal L_req)
    platforms = [
        ("Deswal et al. 2025 (cavity)",      1.0e10,               0.01,   a_0_bohr,          1),
        ("Scully et al. 2003 (cavity)",      3.0e16,               0.01,   a_0_bohr,          1),
        ("SLAC RF Linac (e-, 50 MV/m)",      e_ch * 50e6 / m_e,    3e3,    hbar / (2*m_e*c),  2),
        ("Cryo-vacuum 100 GV/m (e- spin)",   e_ch * 100e9 / m_e,   1.0,    hbar / (2*m_e*c),  2),
        ("Vacuum 1 TV/m (e- spin)",          e_ch * 1e12 / m_e,    0.01,   hbar / (2*m_e*c),  2),
        ("Next-gen 0.01 E_S (e- spin)",      0.01 * a_S,           1e-5,   hbar / (2*m_e*c),  2),
    ]
    print(f"[5.4]  Quantitative platform audit (5% QED KMS at x=1: proven LB eta={eta_5_lb:.2f}/gam={gam_5_lb:.0f}; "
          f"RR opt eta={eta_5_rr:.2f}/gam={gam_5_rr:.0f}):")
    for name, a, L_av, r_eff, pol in platforms:
        TU = TU_per_a * a
        L_req_lb = (c**2 / a) * (gam_5_lb - 1.0)
        L_req_rr = (c**2 / a) * (gam_5_rr - 1.0)
        eta_av = 2.0 * np.arccosh(1.0 + a * L_av / c**2)
        P_exc = pol * (4.0 / 3.0) * alpha_fs * (r_eff * a / c**2)**2 * eta_5_rr * f_qed_1
        dE_larmor_mc2 = (2.0 / 3.0) * alpha_fs * eta_5_rr * (a / a_S)
        print(f"       {name:31s} | T_U={TU:8.2e} K | eta_av={eta_av:7.2e} | "
              f"L_LB={L_req_lb:8.2e} m | L_RR={L_req_rr:8.2e} m | P_exc={P_exc:8.2e} | dE_L/mc2={dE_larmor_mc2:7.1e}")

    # Verify Deswal 2025 shortfall & collinear E||B 100 GV/m benchmark
    eta_deswal = 2.0 * np.arccosh(1.0 + 1.0e10 * 0.01 / c**2)
    L_req_deswal_lb = (c**2 / 1.0e10) * (gam_5_lb - 1.0)
    L_req_deswal_rr = (c**2 / 1.0e10) * (gam_5_rr - 1.0)
    assert eta_deswal < 1e-4 and L_req_deswal_lb > 7.9e9 and L_req_deswal_rr > 2.0e10
    B_par_100 = kB * TU_100 / (2.0 * mu_B)
    L_100_lb = (c**2 / a_100) * (gam_5_lb - 1.0)
    L_100_rr = (c**2 / a_100) * (gam_5_rr - 1.0)
    assert abs(B_par_100 - 53.09) < 0.05
    print(f"[5.5]  Collinear E||B electron-spin benchmark (100 GV/m): T_U={TU_100:.2f} K, "
          f"B_parallel(x=1)={B_par_100:.2f} T, L_LB={L_100_lb*1e3:.2f} mm, L_RR={L_100_rr*1e2:.2f} cm; "
          f"requires T_lab <= {ceilings[5.0][2]:.1f} K (<=5% QED bias) / <= {ceilings[5.0][3]:.1f} K (<=1% QED bias) across x in [1,5]")


def main():
    t0 = time.perf_counter()
    stage1_baselines()
    stage2_theorem1()
    stage3_theorem2()
    stage4_nonstationary()
    stage5_feasibility()
    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED (elapsed: {elapsed:.2f} s)")
    print("=" * 78)


if __name__ == "__main__":
    main()
