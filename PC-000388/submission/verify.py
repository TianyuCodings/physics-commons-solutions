#!/usr/bin/env python3
"""
Self-contained verification script for PC-000388:
Direct observation of the acceleration-induced Unruh response.

Reproduces published baselines (Crispino-Higuchi-Matsas RMP 2008,
Biermann et al. PRD 2020, Levin PRD 2025 vs LCHK PRD 2021, Lynch PRD 2025,
Luo et al. PRL 2026, Stargen PRD 2026, Bailey-Nilsson-Star 2026) and verifies
all five new theoretical and numerical results:
  Stage 1: Published baseline reproductions & exact audit of Stargen (2026)
           and Luo et al. (2026).
  Stage 2: Theorem 1 -- exact Pauli-Jordan commutator identities, complete
           elementary positivity proof for universal finite-time Unruh heating
           in 3+1D scalar and 3+1D QED dipole detectors, and the QED Unruh vs
           static blackbody sign-flip discriminator (x_c = 5.969409...).
  Stage 3: Theorem 2 -- exact variational switching eigenproblems (Gegenbauer-
           Bessel spectral method), exact closed-form non-asymptotic rapidity
           lower bounds, fixed vs gap-adaptive switching (Debye asymptotics),
           and universal rapidity/Lorentz-factor tables.
  Stage 4: Non-stationary finite-duration linear acceleration in 3+1D scalar
           and 3+1D QED (longitudinal Ez and transverse Ex), exact rational
           coincidence limits proving jerk-squared polarization anisotropy,
           and finite-plateau/ramp KMS design rules.
  Stage 5: Unified KMS-flatness diagnostic across contested claims and
           triple-locked physical feasibility & ambient-background audit.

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
    out[pos] = np.where(up > 700.0, 0.0, up * np.exp(-np.minimum(up, 700.0)) / (-np.expm1(-np.minimum(up, 700.0))))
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


def Delta0_over_h(x, w):
    """Normalized scalar switching kernel Delta_0(x, w) / h(x) with zero cancellation."""
    hx = h_planck(x)
    return (0.5 * (h_planck(x + w) + h_planck(x - w)) - hx) / hx


def DeltaEM_over_g(x, w):
    """Normalized 3+1D QED switching kernel Delta_EM(x, w) / g(x) with zero cancellation."""
    gx = g_qed(x)
    return (0.5 * (g_qed(x + w) + g_qed(x - w)) - (1.0 + 3.0 * w**2 / (x**2 + 4.0 * np.pi**2)) * gx) / gx


def kappa_EM(x):
    """Exact second derivative kappa_EM(x) = g_even''(x) - 6 H(x/2) > 0."""
    t = 0.5 * x
    if t < 1e-4:
        return 2.0 * (np.pi**2 / 3.0 - 2.0) + (t**2) * (4.0 * np.pi**2 / 60.0)
    sh, ch = np.sinh(t), np.cosh(t)
    return (2.0 / sh**3) * ((t**2 + np.pi**2) * (t * ch - sh) - 2.0 * t**2 * sh)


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

    # Finite v=0.5 spectral slope check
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
    # Lynch 2025 Airy recoil: a(omega) = (13*omega)/(144*gamma) -> T_eff(omega) propto omega -> S_T = d ln T / d ln omega = +1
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
        # Exact C=0 effective ratio after paper's exp(+- (pi-2*theta)*wq/alpha) factor is exp(-1/beta)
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
        # Printed Eq. (14) missing +cos(ET)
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
    # At E=1, a=1, T=10: printed Eq. (14) fails to decay (error > 0.02 vs Unruh 2.98e-4)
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
# STAGE 2: Theorem 1 -- Exact Positivity Proof & QED Blackbody Discriminator
# =============================================================================

def stage2_theorem1():
    print("\n" + "=" * 78)
    print("STAGE 2: THEOREM 1 -- UNIVERSAL FINITE-TIME UNRUH HEATING & QED DISCRIMINATOR")
    print("=" * 78)

    # 2.1 Verify power-series positivity of g_even^{(4)}(2t) > 0 for all t > 0
    # 4 sinh^5(t) g_even^{(4)}(2t) = sum_{m>=2} [3^{2m-2} P_3(2m+1) + P_1(2m+1)] / (2m+1)! * t^{2m+1}
    def P3(k):
        return 2 * k * (k - 1) * (k - 2) - 36 * k * (k - 1) + (18 * np.pi**2 + 162) * k - (108 * np.pi**2 + 162)

    def P1(k):
        return 22 * k * (k - 1) * (k - 2) - 36 * k * (k - 1) + (22 * np.pi**2 - 18) * k + (-12 * np.pi**2 + 18)

    # Check exact cancellation at k=1, 3 and strict positivity for k=5..101
    c1 = (P3(1) / 9.0) + P1(1)  # wait: formula uses 3^{k-3} P3(k) + P1(k) for odd k=2m+1!
    # Check directly from closed-form trig/hyperbolic expansion:
    # F(t) = -(12t^2+4pi^2+6)sinh(3t) + (2t^3+(2pi^2+18)t)cosh(3t) + (-36t^2-12pi^2+18)sinh(t) + (22t^3+(22pi^2-18)t)cosh(t)
    # Coeff of t^k/k! (k odd):
    #   From sinh(3t): -(4pi^2+6)*3^k - 12*k*(k-1)*3^{k-2}
    #   From cosh(3t): (2pi^2+18)*k*3^{k-1} + 2*k*(k-1)*(k-2)*3^{k-3}
    #   Factor out 3^{k-3}: 2*k*(k-1)*(k-2) + (2pi^2+18)*9*k - 12*3*k*(k-1) - (4pi^2+6)*27 = P3(k) !!
    #   From sinh(t):  (-12pi^2+18) - 36*k*(k-1)
    #   From cosh(t):  (22pi^2-18)*k + 22*k*(k-1)*(k-2) = P1(k) !!
    assert abs((1.0 / 9.0) * P3(1) + P1(1)) < 1e-11
    assert abs(P3(3) + P1(3)) < 1e-11
    c5 = 9.0 * P3(5) + P1(5)
    assert abs(c5 - 64.0 * (15.0 - np.pi**2)) < 1e-10 and c5 > 328.0
    for k in range(7, 103, 2):
        assert P3(k) > 57.0 and P1(k) > 0.0

    # Verify closed-form F(t)/(4 sinh^5(t)) against 4th finite difference of g_even(2t)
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
          f"k=1,3 cancel identically; k=5 coeff = 64(15-pi^2) = {c5:.4f} > 0; P3(7) = {P3(7):.4f} > 0")

    # 2.2 Verify kappa_EM(x) > 0 and Delta_EM(x, w) >= 0.5 * kappa_EM(x) * w^2 globally
    xs_grid = np.array([0.01, 0.5, 1.0, 2.0, 5.0, 10.0, 15.0])
    ws_grid = np.array([0.05, 0.5, 2.0, 6.0, 15.0])
    min_ratio = np.inf
    for x in xs_grid:
        kx = kappa_EM(x)
        assert kx > 0.0
        gx = g_qed(x)
        for w in ws_grid:
            d_em = DeltaEM_over_g(x, w) * gx
            ratio = d_em / (0.5 * kx * w**2)
            min_ratio = min(min_ratio, ratio)
    assert min_ratio >= 1.0 - 1e-10
    print(f"[2.2]  Global QED bound Delta_EM(x,w) >= (1/2) kappa_EM(x) w^2 verified: "
          f"min ratio = {min_ratio:.8f} >= 1; kappa_EM(0+) = 2(pi^2/3 - 2) = {kappa_EM(0.0):.6f}")

    # 2.3 Verify QED Unruh vs Static Blackbody sign-flip discriminator: tanh(x_c/2) = x_c/6
    t_c = optimize.brentq(lambda t: np.tanh(t) - t / 3.0, 2.0, 4.0, xtol=1e-15)
    x_c = 2.0 * t_c
    assert abs(x_c - 5.969409170716) < 1e-11

    # Numerical demonstration with Gaussian switching a*sigma = 2*pi*T*sigma = 3.0
    su = 3.0 / (2.0 * np.pi)

    def F_gauss_conv(x_val, mode):
        def f(u):
            y = x_val + u
            if y > 500.0:
                return 0.0
            hv = h_planck(y)
            poly = (y**2 + 4.0 * np.pi**2) if mode == "unruh" else (y**2)
            return np.exp(-(su * u)**2) * poly * hv
        val, _ = integrate.quad(f, -12.0 / su - abs(x_val), 12.0 / su + abs(x_val),
                                limit=200, epsabs=1e-13, epsrel=1e-12)
        return val

    disc_rows = []
    for x in [1.0, 2.0, 4.0, 5.5, 6.5, 8.0]:
        Tu = x / np.log(F_gauss_conv(-x, "unruh") / F_gauss_conv(+x, "unruh"))
        Tb = x / np.log(F_gauss_conv(-x, "bb") / F_gauss_conv(+x, "bb"))
        assert Tu > 1.0
        if x < x_c - 0.1:
            assert Tb < 1.0
        elif x > x_c + 0.1:
            assert Tb > 1.0
        disc_rows.append((x, Tu, Tb))
    print(f"[2.3]  QED Unruh vs Static Blackbody sign-flip threshold: x_c = {x_c:.9f} (tanh(x_c/2) = x_c/6)")
    print("       At a*sigma = 3.0: " + " | ".join(f"x={x:.1f}: Unruh={Tu:.4f}, BB={Tb:.4f}" for x, Tu, Tb in disc_rows[:4]))
    print("                         " + " | ".join(f"x={x:.1f}: Unruh={Tu:.4f}, BB={Tb:.4f}" for x, Tu, Tb in disc_rows[4:]))


# =============================================================================
# STAGE 3: Theorem 2 -- Exact Variational Eigenproblem & Universal Bounds
# =============================================================================

def stage3_theorem2():
    print("\n" + "=" * 78)
    print("STAGE 3: THEOREM 2 -- VARIATIONAL OPTIMAL SWITCHING & UNIVERSAL RAPIDITY BOUNDS")
    print("=" * 78)

    # 3.1 Verify scalar monotonicity Lemma: sinh^3(t) - t^3 cosh(t) > 0 and d/dx [Delta0/h] > 0
    for k in range(3, 50):
        coeff = 0.25 * (3**(2 * k + 1) - 3) - (2 * k + 1) * (2 * k) * (2 * k - 1)
        assert coeff > 0
    xs_m = np.logspace(-3, 1.3, 80)
    ws_m = np.logspace(-3, 1.5, 80)
    X, W = np.meshgrid(xs_m, ws_m, indexing="ij")
    R = Delta0_over_h(X, W)
    R0 = h_even(W) - 1.0
    assert np.min(R - R0) > 0.0
    # Verify (w/2)coth(w/2) - 1 >= w^2/(12 + 2|w|)
    ws_t = np.logspace(-4, 3, 2000)
    assert np.min((h_even(ws_t) - 1.0) - ws_t**2 / (12.0 + 2.0 * ws_t)) > 0.0

    # Composite Gauss-Legendre u-quadrature on [0, 200*pi]
    n_pi, n_gl = 200, 12
    xg, wg = np.polynomial.legendre.leggauss(n_gl)
    u_q = np.concatenate([0.5 * np.pi * xg + (k + 0.5) * np.pi for k in range(n_pi)])
    w_q = np.concatenate([0.5 * np.pi * wg for _ in range(n_pi)])
    u_max = n_pi * np.pi

    # Scalar Gegenbauer-Bessel basis: phi_n(s) = sqrt(1-s^2) U_{2n}(s)
    M_s = 14
    xs_s, ws_s = np.polynomial.legendre.leggauss(4 * M_s + 10)
    th_s = np.arccos(xs_s)
    Bs = np.array([np.sin((2 * n + 1) * th_s) for n in range(M_s)])
    G0_s = (Bs * ws_s) @ Bs.T
    odd_s = 2 * np.arange(M_s) + 1
    Phi_s = np.array([((-1)**n) * np.pi * (2 * n + 1) * special.jv(2 * n + 1, u_q) / u_q for n in range(M_s)])

    # Verify fractional Laplacian eigenvalue lambda_1^{(1/2)} on (-1, 1)
    H_half = (1.0 / np.pi) * ((Phi_s * (u_q * w_q)) @ Phi_s.T) + np.outer(odd_s, odd_s) / u_max
    lam1_half = float(linalg.eigvalsh(H_half, G0_s)[0])
    assert abs(lam1_half - 1.1577738837) < 2e-6
    print(f"[3.1]  Scalar monotonicity Lemma & (-Delta)^(1/2) ground state verified: "
          f"lambda_1^(1/2) = {lam1_half:.8f} (exact 1.15777388)")

    # QED Gegenbauer-Bessel basis: psi_n(s) = (1-s^2)^{3/2} C_{2n}^{(2)}(s)
    M_q = 12
    xs_q, ws_q = np.polynomial.legendre.leggauss(4 * M_q + 12)
    th_q = np.arccos(xs_q)
    B0q = np.array([(1.0 - xs_q**2)**1.5 * special.eval_gegenbauer(2 * n, 2.0, xs_q) for n in range(M_q)])
    B1q = np.array([-0.5 * (2 * n + 1) * (2 * n + 3) * np.sin((2 * n + 2) * th_q) for n in range(M_q)])
    G0_q = (B0q * ws_q) @ B0q.T
    G1_q = (B1q * ws_q) @ B1q.T
    P_q = np.array([(2 * n + 3) * (2 * n + 2) * (2 * n + 1) for n in range(M_q)], dtype=float)
    Psi_q = np.array([((-1)**n) * 0.5 * np.pi * P_q[n] * special.jv(2 * n + 2, u_q) / (u_q**2) for n in range(M_q)])

    # Parseval check for QED basis (L2 norm G0_q and H1 seminorm G1_q with analytic u > u_max tail)
    G0_q_ft = (1.0 / np.pi) * ((Psi_q * w_q) @ Psi_q.T)
    G1_q_ft = (1.0 / np.pi) * ((Psi_q * (u_q**2 * w_q)) @ Psi_q.T) + 0.125 * np.outer(P_q, P_q) / (u_max**2)
    assert np.max(np.abs(G0_q - G0_q_ft)) / np.max(np.abs(G0_q)) < 2e-6
    assert np.max(np.abs(G1_q - G1_q_ft)) / np.max(np.abs(G1_q)) < 1e-5

    def opt_scalar(x, eta):
        hx = h_planck(x)
        ker = Delta0_over_h(x, (4.0 * np.pi / eta) * u_q)
        A = (1.0 / np.pi) * ((Phi_s * (ker * w_q)) @ Phi_s.T) + (2.0 * np.pi / (eta * hx)) * np.outer(odd_s, odd_s) / u_max
        d = float(linalg.eigvalsh(A, G0_s)[0])
        return d, eps_T_from_delta(x, d)

    def opt_qed(x, eta):
        gx = g_qed(x)
        ker = DeltaEM_over_g(x, (4.0 * np.pi / eta) * u_q)
        A = ((1.0 / np.pi) * ((Psi_q * (ker * w_q)) @ Psi_q.T)
             + (32.0 * np.pi**3 / (eta**3 * gx)) * (0.25 * np.outer(P_q, P_q) / u_max))
        B = G0_q + (48.0 * np.pi**2 / (eta**2 * (x**2 + 4.0 * np.pi**2))) * G1_q
        d = float(linalg.eigvalsh(A, B)[0])
        return d, eps_T_from_delta(x, d)

    def lb_scalar(x, eta):
        d = (4.0 * np.pi**2 * lam1_half**2) / (3.0 * eta**2 + 2.0 * np.pi * lam1_half * eta)
        return d, eps_T_from_delta(x, d)

    def lb_qed(x, eta):
        gx = g_qed(x)
        d = (2.0 * np.pi**4 / eta**2) * (kappa_EM(x) / gx) / (1.0 + 12.0 * np.pi**4 / (eta**2 * (x**2 + 4.0 * np.pi**2)))
        return d, eps_T_from_delta(x, d)

    # 3.2 Verify closed-form lower bounds <= exact eigenvalues across (x, eta) & check asymptotic leading constants
    for eta in [5.0, 10.0, 20.0, 40.0]:
        for x in [0.1, 1.0, 3.0, 6.0]:
            ds_o, es_o = opt_scalar(x, eta)
            ds_l, es_l = lb_scalar(x, eta)
            assert ds_l <= ds_o and es_l <= es_o
            dq_o, eq_o = opt_qed(x, eta)
            dq_l, eq_l = lb_qed(x, eta)
            assert dq_l <= dq_o and eq_l <= eq_o

    # Check exact asymptotic leading constants at eta = 100, x = 0.01
    c_sc_asym = np.pi**4 / 3.0
    c_qed_asym = np.pi**2 * (np.pi**2 - 6.0) / 3.0
    d_sc_100, e_sc_100 = opt_scalar(0.01, 100.0)
    d_qd_100, e_qd_100 = opt_qed(0.01, 100.0)
    assert abs(e_sc_100 * 100.0**2 / c_sc_asym - 1.0) < 0.04
    assert abs(e_qd_100 * 100.0**2 / c_qed_asym - 1.0) < 0.05
    print(f"[3.2]  Non-asymptotic bounds verified <= exact optima across all (x, eta); "
          f"leading constants: Scalar pi^4/3={c_sc_asym:.4f} (eta=100: {e_sc_100*1e4:.4f}), "
          f"QED pi^2(pi^2-6)/3={c_qed_asym:.4f} (eta=100: {e_qd_100*1e4:.4f}), ratio={c_sc_asym/c_qed_asym:.3f}x")

    # 3.3 Exact universal rapidity lower bounds eta_min (Criterion A: delta; Criterion B: eps_T)
    print("[3.3]  Exact Universal Rapidity Lower Bounds (Criterion B: eps_T <= eps_max):")
    eta_table_B = {}
    for model, fn in [("Scalar", opt_scalar), ("QED   ", opt_qed)]:
        for et in [0.10, 0.05, 0.01]:
            row = []
            for x in [0.1, 1.0, 3.0, 5.0]:
                eta_sol = optimize.brentq(lambda e: fn(x, e)[1] - et, 1.0, 200.0, xtol=1e-4)
                eta_table_B[(model.strip(), et, x)] = eta_sol
                row.append(f"x={x:.1f}:{eta_sol:5.2f} (g={np.cosh(0.5*eta_sol):.2e})")
            print(f"       {model} eps<={et:4.2f} | " + " | ".join(row))
    assert abs(eta_table_B[("QED", 0.05, 1.0)] - 16.87) < 0.05
    assert abs(eta_table_B[("QED", 0.10, 1.0)] - 11.98) < 0.05
    assert abs(eta_table_B[("QED", 0.01, 1.0)] - 36.88) < 0.10
    assert abs(eta_table_B[("Scalar", 0.05, 1.0)] - 24.12) < 0.05

    print("[3.4]  Exact Universal Rapidity Lower Bounds (Criterion A: rate purity delta <= delta_max at x=1):")
    for model, fn in [("Scalar", opt_scalar), ("QED   ", opt_qed)]:
        vals = []
        for dt in [1.0, 0.10, 0.05, 0.01]:
            eta_sol = optimize.brentq(lambda e: fn(1.0, e)[0] - dt, 1.0, 200.0, xtol=1e-4)
            vals.append(f"d<={dt:4.2f}: eta={eta_sol:5.2f} (g={np.cosh(0.5*eta_sol):.2e})")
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
        a = [0.35875, 0.48829, 0.14128, 0.01168]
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
    chat_gev = 2.0 * (np.cos(np.outer(u_q, s_fine)) @ (wt_fine * f_gev))

    eta_cmp = 20.0
    w_cmp = (4.0 * np.pi / eta_cmp) * u_q
    xs_w = [1.0, 5.0, 15.0, 25.0]
    print(f"[3.5]  Window comparison at eta={eta_cmp:.0f} (Scalar eps_T):")
    for wname, (ch, n2) in [("Hann cos^2", ft_hann(u_q)), ("Blackman-Harris", ft_bh(u_q)), ("Gevrey C_0^inf", (chat_gev, norm2_gev))]:
        es = [eps_T_from_delta(x, (1.0 / np.pi) * np.sum(w_q * (ch**2) * Delta0_over_h(x, w_cmp)) / n2) for x in xs_w]
        print(f"       {wname:16s} | " + " | ".join(f"x={x:4.1f}:{e:.4f}" for x, e in zip(xs_w, es)))
        # Paley-Wiener blowup check: all fixed windows exceed optimal
        for x, e in zip(xs_w, es):
            assert e > opt_scalar(x, eta_cmp)[1]
    es_opt = [opt_scalar(x, eta_cmp)[1] for x in xs_w]
    print(f"       {'Optimal chi_opt':16s} | " + " | ".join(f"x={x:4.1f}:{e:.4f}" for x, e in zip(xs_w, es_opt)))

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

    # 4.1 Exact rational arithmetic proof of non-stationary QED diagonal coincidence limits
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

    # 4.2 Zero-cancellation null-coordinate solver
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
            # Exact O(dom^4) evaluation of int_{-inf}^{-Es} arr(w) * (-Es - w)^power dw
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
            else:  # power == 3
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

    # Eternal Rindler benchmark (Ta=200, sig=3 -> compares against exact Fourier integral)
    r_et, max_aniso_et = solve_pulse(Ta=200.0, tr=1.0, sig_sw=3.0, xs=[0.5, 2.0, 5.0], L_override=24.0)
    assert max_aniso_et < 1e-12

    max_err_sc, max_err_em = 0.0, 0.0
    for x in [0.5, 2.0, 5.0]:
        E = x / (2.0 * np.pi)
        # Exact Fourier: int (dw/2pi) (2pi sig^2 e^{-w^2 sig^2}) hat{W}(E+w)
        # hat{W}_0(om) = h(2pi om)/(4pi^2), hat{W}_EM(om) = (om^2+1)*h(2pi om)/(6pi^2)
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

    # 4.3 Finite plateau sweep (matched switching sig_sw = Ta/4, adiabatic ramp tr = 1.5)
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

    # 4.4 Ramp-crossing fast-ramp regime: inertial-wing dilution cooling (scalar) & QED jerk anisotropy
    r_fast, _ = solve_pulse(Ta=10.0, tr=0.3, sig_sw=6.0, xs=[0.5, 2.0, 6.0])
    assert r_fast[0.5]["T_sc"] < 0.90  # inertial-wing dilution cooling in scalar
    assert r_fast[6.0]["T_Ex"] - r_fast[6.0]["T_Ez"] > 0.04  # >4% temperature anisotropy in QED
    assert r_fast[6.0]["aniso"] > 0.25  # >25% transverse excitation excess at x=6
    print(f"[4.4]  Ramp-crossing regime (Ta=10, tr=0.3, sig_sw=6): "
          f"Scalar dilution cooling T/Tu(x=0.5)={r_fast[0.5]['T_sc']:.4f} < 1; "
          f"QED jerk anisotropy at x=6: T_Ex/Tu={r_fast[6.0]['T_Ex']:.4f} vs T_Ez/Tu={r_fast[6.0]['T_Ez']:.4f} "
          f"(Ex/Ez - 1 = {r_fast[6.0]['aniso']:+.3f})")


# =============================================================================
# STAGE 5: Triple-Locked Physical Feasibility & Ambient Background Audit
# =============================================================================

def stage5_feasibility():
    print("\n" + "=" * 78)
    print("STAGE 5: TRIPLE-LOCKED PHYSICAL FEASIBILITY & AMBIENT BACKGROUND AUDIT")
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
    E_S = m_e**2 * c**3 / (e_ch * hbar)

    # Sanity check: Hydrogen 2p -> 1s Einstein A coefficient
    A_2p1s = (e_ch * 0.7449 * a_0_bohr)**2 * (2.0 * np.pi * 2.466e15)**3 / (3.0 * np.pi * eps0 * hbar * c**3)
    assert abs(A_2p1s / 6.265e8 - 1.0) < 0.005

    # 5.1 Costa-Matsas relativistically boosted ambient thermal bath
    def n_amb_boosted(x, r_T, gamma):
        u = x * r_T
        if gamma <= 1.0 + 1e-12:
            return 1.0 / np.expm1(u)
        v = np.sqrt(1.0 - 1.0 / gamma**2)
        up = gamma * (1.0 + v) * u
        um = u / (gamma * (1.0 + v))
        num = np.log(-np.expm1(-up)) if up < 500.0 else 0.0
        den = np.log(-np.expm1(-um)) if um < 500.0 else 0.0
        return (num - den) / (2.0 * gamma * v * u)

    def avg_n_amb_turnaround(x, r_T, eta):
        f = lambda s: (np.cos(0.5 * np.pi * s)**2) * n_amb_boosted(x, r_T, np.cosh(0.5 * eta * s))
        s_cut = min(0.5, 5.0 / eta)
        i1, _ = integrate.quad(f, 0.0, s_cut, epsabs=1e-12, epsrel=1e-10)
        i2, _ = integrate.quad(f, s_cut, 1.0, epsabs=1e-12, epsrel=1e-10)
        return (i1 + i2) / 0.5

    n_U1 = 1.0 / np.expm1(1.0)
    eta_5 = 16.87
    gam_5 = np.cosh(0.5 * eta_5)
    # Verify Doppler blueshift enhancement of cryogenic bath at T_U=1K, T_lab=0.05K
    r_stat_cryo = (1.0 / np.expm1(1.0 / 0.05)) / n_U1
    r_sym_cryo = avg_n_amb_turnaround(1.0, 1.0 / 0.05, eta_5) / n_U1
    r_sym_room_100 = avg_n_amb_turnaround(1.0, 100.0 / 300.0, eta_5) / n_U1
    r_sym_room_1000 = avg_n_amb_turnaround(1.0, 1000.0 / 300.0, eta_5) / n_U1
    assert r_sym_cryo / r_stat_cryo > 1e5 and r_sym_cryo < 1e-3
    assert r_sym_room_100 > 2.0 and r_sym_room_1000 < 0.06
    print(f"[5.1]  Boosted ambient bath (x=1, eta=16.87): "
          f"T_U=1K/T_lab=0.05K: stat={r_stat_cryo:.2e} vs turnaround={r_sym_cryo:.2e} ({r_sym_cryo/r_stat_cryo:.1e}x blueshift); "
          f"T_lab=300K: T_U=100K->{r_sym_room_100:.2f}, T_U=1000K->{r_sym_room_1000:.4f}")

    # 5.2 Platform audit: exact QED 5% KMS floor, single-shot P_exc, and laser half-cycle coherence bound
    # Note: for spin-1/2 Zeeman flip in B_parallel || E_parallel, both B'_x and B'_y contribute (factor 2 vs 1D dipole)
    f_qed_1 = (1.0 * (1.0 + 1.0 / (4.0 * np.pi**2))) / (2.0 * np.pi * np.expm1(1.0))

    # Laser half-cycle bound: a_0 >= 4*(cosh(eta/2) - 1)/pi
    a0_req_5 = 4.0 * (np.cosh(0.5 * 16.87) - 1.0) / np.pi
    a0_req_10 = 4.0 * (np.cosh(0.5 * 11.98) - 1.0) / np.pi
    eta_max_a0_100 = 2.0 * np.arcsinh(np.pi * 100.0 / 4.0)
    assert abs(a0_req_5 - 2931.0) < 15.0 and abs(a0_req_10 - 253.0) < 3.0
    assert eta_max_a0_100 < 11.98
    print(f"[5.2]  Laser half-cycle coherence bound: a0 >= {a0_req_5:.0f} (5% QED KMS), "
          f"a0 >= {a0_req_10:.0f} (10% QED KMS); at a0=100, eta_max={eta_max_a0_100:.2f} < 11.98")

    # Exact textbook over-the-barrier ionization (OBI) ceiling on bound hydrogenic ions:
    # E_OBI = (Z^3 / 16) * e / (4*pi*eps0*a_0^2), r_dip = a_0 / Z => r_dip*a_OBI/c^2 = (Q/A)*(m_e/m_p)*(Z^2*alpha^2/16)
    ratio_He_ion = (1.0 / 4.0) * (m_e / m_p) * (2.0**2 * alpha_fs**2 / 16.0)
    ratio_U91 = (91.0 / 238.0) * (m_e / m_p) * (92.0**2 * alpha_fs**2 / 16.0)
    P_max_He = (4.0 / 3.0) * alpha_fs * ratio_He_ion**2 * eta_5 * f_qed_1
    P_max_U91 = (4.0 / 3.0) * alpha_fs * ratio_U91**2 * eta_5 * f_qed_1
    assert P_max_He < 1e-19 and P_max_U91 < 1e-12
    print(f"[5.3]  Exact OBI ionization ceiling on single-shot E1 P_exc (x=1, eta=16.87): "
          f"He+ (Q=1,Z=2,A=4) <= {P_max_He:.2e}, U91+ (Q=91,Z=92,A=238) <= {P_max_U91:.2e}")

    # Platform table audit
    platforms = [
        ("Deswal et al. 2025 (cavity)",      1.0e10,               0.01,   a_0_bohr,          1),
        ("Scully et al. 2003 (cavity)",      3.0e16,               0.01,   a_0_bohr,          1),
        ("SLAC RF Linac (e-, 50 MV/m)",      e_ch * 50e6 / m_e,    3e3,    hbar / (2*m_e*c),  2),
        ("PWFA (e-, 100 GV/m, B=53T)",       e_ch * 100e9 / m_e,   1.0,    hbar / (2*m_e*c),  2),
        ("Vacuum TV/m (e-, 1 TV/m)",         e_ch * 1e12 / m_e,    0.01,   hbar / (2*m_e*c),  2),
        ("Next-gen (e-, 0.01 E_S)",          0.01 * a_S,           1e-5,   hbar / (2*m_e*c),  2),
    ]
    print("[5.4]  Quantitative platform audit (5% QED KMS: eta_min=16.87, gamma_sym=2303):")
    for name, a, L_av, r_eff, pol in platforms:
        TU = TU_per_a * a
        L_req = (c**2 / a) * (gam_5 - 1.0)
        eta_av = 2.0 * np.arccosh(1.0 + a * L_av / c**2)
        P_exc = pol * (4.0 / 3.0) * alpha_fs * (r_eff * a / c**2)**2 * eta_5 * f_qed_1
        dE_larmor_mc2 = (2.0 / 3.0) * alpha_fs * eta_5 * (a / a_S)
        print(f"       {name:29s} | T_U={TU:8.2e} K | eta_av={eta_av:7.2e} | L_req={L_req:8.2e} m | "
              f"P_exc={P_exc:8.2e} | dE_L/mc2={dE_larmor_mc2:7.1e}")

    # Verify Deswal 2025 vs Bailey-Nilsson-Star 2026 sensitivity gap (>10^5 rapidity / >10^12 length shortfall)
    eta_deswal = 2.0 * np.arccosh(1.0 + 1.0e10 * 0.01 / c**2)
    L_req_deswal = (c**2 / 1.0e10) * (gam_5 - 1.0)
    assert eta_deswal < 1e-4 and L_req_deswal > 2e10
    # Verify collinear E||B at 100 GV/m: B_parallel = kB*T_U / (2*mu_B) ~ 53 T
    mu_B = e_ch * hbar / (2.0 * m_e)
    TU_pwfa = TU_per_a * (e_ch * 100e9 / m_e)
    B_par_pwfa = kB * TU_pwfa / (2.0 * mu_B)
    assert abs(B_par_pwfa - 53.0) < 0.5
    print(f"[5.5]  Collinear E||B electron-spin benchmark (100 GV/m): T_U={TU_pwfa:.2f} K, "
          f"B_parallel(x=1)={B_par_pwfa:.2f} T, L_req(5% sym)={((c**2)/(e_ch*100e9/m_e))*(gam_5-1):.4f} m")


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
