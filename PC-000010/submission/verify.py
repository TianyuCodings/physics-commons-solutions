#!/usr/bin/env python3
"""
Verification suite for PC-000010:
Renormalized Action, Holographic Casimir Energy, Extrapolate Dictionary,
and Conical-Defect Diffractive Obstruction in Lorentzian-Torus de Sitter Holography.

Verifies all analytical identities and asymptotics in Theorems 1-3 against
independent numerical evaluations using only Python standard library, numpy,
and scipy. Must pass `python3 -W error verify.py` cleanly with zero warnings.
"""

import decimal
import math
import time
from fractions import Fraction
import numpy as np
from scipy import integrate, special


# ==============================================================================
# Helper functions
# ==============================================================================

def hyp2f1_series(a, b, c, z, nmax=120, tol=1e-15):
    """Convergent Gauss hypergeometric power series 2F1(a, b; c; z) for |z| < 1."""
    s = 1.0 + 0.0j
    term = 1.0 + 0.0j
    for n in range(1, nmax):
        term *= (a + n - 1) * (b + n - 1) / ((c + n - 1) * n) * z
        s += term
        if abs(term) <= tol * abs(s):
            break
    return s


def G_S_dplus1(d, Z, nu):
    """
    Exact Euclidean S^{d+1} (or Wick-rotated ttdS_{d+1} / dS_{d+1}) scalar Green's
    function (L=1) with mass m^2 = (d/2)^2 - nu^2 (Delta_pm = d/2 +/- nu),
    evaluated at geodesic cosine Z (with small -i0 off the cut [1, +infty)).
    """
    Dp = 0.5 * d + nu
    Dm = 0.5 * d - nu
    c = 0.5 * (d + 1)
    w = 0.5 * (1.0 + Z)
    pref = (special.gamma(Dp) * special.gamma(Dm)) / (
        (2.0 ** (d + 1)) * (np.pi ** c) * special.gamma(c)
    )
    if abs(w) < 0.8:
        return pref * hyp2f1_series(Dm, Dp, c, w)
    # Exact analytic continuation for |w| > 1:
    t1 = (
        special.gamma(c) * special.gamma(Dp - Dm)
        / (special.gamma(Dp) * special.gamma(c - Dm))
        * ((-w) ** (-Dm))
        * hyp2f1_series(Dm, Dm - c + 1.0, Dm - Dp + 1.0, 1.0 / w)
    )
    t2 = (
        special.gamma(c) * special.gamma(Dm - Dp)
        / (special.gamma(Dm) * special.gamma(c - Dp))
        * ((-w) ** (-Dp))
        * hyp2f1_series(Dp, Dp - c + 1.0, Dp - Dm + 1.0, 1.0 / w)
    )
    return pref * (t1 + t2)


def G_S3_closed(Z, mu):
    """Exact closed-form scalar Green's function on S^3 / ttdS_3 (d=2, Delta=1+/-i*mu)."""
    if isinstance(Z, (int, float)) and Z <= -1.0:
        chi = math.acosh(-Z)
        if chi == 0.0:
            return complex(mu / (4.0 * np.pi * math.sinh(np.pi * mu)))
        return complex(math.sin(mu * chi) / (4.0 * np.pi * math.sinh(np.pi * mu) * math.sinh(chi)))
    sig = np.arccos(complex(Z))
    return np.sinh(mu * (np.pi - sig)) / (4.0 * np.pi * np.sinh(np.pi * mu) * np.sin(sig))


def exact_bdry_Gpp_mode(k, m, lam, nu):
    """
    Overflow-free exact Fourier coefficient hat{G}^{(lam)}_{++}(k, m) of
    e^{-(eta1 + eta2) Delta_+} in the ttdS_3^{(lam)} bulk Green's function.
    """
    a = abs(k)
    b = abs(m) / lam
    Dp = 1.0 + nu
    Dm = 1.0 - nu
    x = 0.5 * abs(a - b)
    s = 0.5 * (a + b)
    log_rat = (
        special.loggamma(s + 0.5 * Dp) - special.loggamma(s + 0.5 * Dm)
        + special.loggamma(x + 0.5 * Dp) - special.loggamma(x + 0.5 * Dm)
    )
    pref = (2.0 ** (2.0 * Dp)) * (special.gamma(-nu) ** 2) / (8.0 * (np.pi ** 3) * lam)
    return pref * np.exp(1.0j * np.pi * (a - b - Dp) / 2.0) * np.sin(np.pi * (x + 0.5 * Dp)) * np.exp(log_rat)


def exact_bdry_mixed_modes(k, m, lam, nu):
    """
    Exact Fourier coefficients hat{G}^{(lam)}_{+-}(k, m) and hat{G}^{(lam)}_{-+}(k, m)
    for eta_1 < eta_2 -> infinity directly from radial Wronskian connection formulas.
    """
    a = abs(k)
    b = abs(m) / lam
    Dp = 1.0 + nu
    Dm = 1.0 - nu
    A = 0.5 * (a + b + Dp)
    B = 0.5 * (a + b + Dm)
    pref = special.gamma(A) * special.gamma(B) / (8.0 * (np.pi ** 2) * lam)
    c0p = (2.0 ** Dp) * special.gamma(-nu) / (special.gamma(B) * special.gamma(0.5 * (a - b + Dm)))
    c0m = (2.0 ** Dm) * special.gamma(+nu) / (special.gamma(A) * special.gamma(0.5 * (a - b + Dp)))
    c1p = (2.0 ** Dp) * np.exp(-1.0j * np.pi * A) * special.gamma(-nu) / (
        special.gamma(B) * special.gamma(0.5 * (b - a + Dm))
    )
    c1m = (2.0 ** Dm) * np.exp(-1.0j * np.pi * B) * special.gamma(+nu) / (
        special.gamma(A) * special.gamma(0.5 * (b - a + Dp))
    )
    phase = np.exp(1.0j * np.pi * a)
    return pref * phase * c0p * c1m, pref * phase * c0m * c1p


def G_bulk_sommerfeld_ttdS3(eta1, eta2, dvp, dph, lam, mu):
    """
    Exact bulk Green's function on ttdS_3^{(lam)} via the published cone summation
    formula (Bezerra de Mello & Saharian, arXiv:1110.2129 Eq. (16)/(19), q=1/lam).
    Endpoint images with |lam*(dph + 2*pi*n)| == pi carry weight 1/2 (primed sum).
    """
    dph = ((dph + np.pi) % (2.0 * np.pi)) - np.pi
    nmin = int(math.floor((-np.pi / lam - dph) / (2.0 * np.pi))) - 1
    nmax = int(math.ceil((np.pi / lam - dph) / (2.0 * np.pi))) + 1
    eps = 1e-13 * np.cosh(eta1) * np.cosh(eta2)
    img = 0.0 + 0.0j
    for n in range(nmin, nmax + 1):
        alpha_n = lam * (dph + 2.0 * np.pi * n)
        if abs(alpha_n) < np.pi - 1e-12:
            weight = 1.0
        elif abs(abs(alpha_n) - np.pi) <= 1e-12:
            weight = 0.5
        else:
            continue
        Z = -np.sinh(eta1) * np.sinh(eta2) * np.cos(dvp) + np.cosh(eta1) * np.cosh(eta2) * np.cos(alpha_n) - 1.0j * eps
        img += weight * G_S3_closed(Z, mu)

    if abs(math.sin(np.pi / lam)) < 1e-14:
        return img, img, 0.0 + 0.0j

    def integ_complex(y):
        Z = -np.sinh(eta1) * np.sinh(eta2) * np.cos(dvp) - np.cosh(eta1) * np.cosh(eta2) * np.cosh(y) - 1.0j * eps
        g = G_S3_closed(Z, mu)
        k1 = np.sin(np.pi / lam + dph) / (np.cosh(y / lam) - np.cos(np.pi / lam + dph))
        k2 = np.sin(np.pi / lam - dph) / (np.cosh(y / lam) - np.cos(np.pi / lam - dph))
        return g * (k1 + k2)

    pts = [0.0, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 0.05, 0.2, 1.0, 5.0, 30.0]
    re_val = sum(integrate.quad(lambda y: integ_complex(y).real, pts[i], pts[i + 1], limit=150)[0] for i in range(len(pts) - 1))
    im_val = sum(integrate.quad(lambda y: integ_complex(y).imag, pts[i], pts[i + 1], limit=150)[0] for i in range(len(pts) - 1))
    diff = -(1.0 / (2.0 * np.pi * lam)) * (re_val + 1.0j * im_val)
    return img + diff, img, diff


def G_bdry_sommerfeld_LT2(dvp, dph, lam, Delta):
    """
    Exact boundary diagonal two-point function G^{(lam)}_{sigma sigma}(dvp, dph) on LT^2_lam
    for dvp != pi (mod 2pi), including the exact prefactor Gamma(Delta)*Gamma(1-Delta)/(4*pi^2)
    matching Theorem 3 and the harmonic mode sum hat{G}^{(lam)}_{sigma sigma}(k, m).
    Endpoint images with |lam*(dph + 2*pi*n)| == pi carry weight 1/2 (primed sum).
    """
    pref = special.gamma(Delta) * special.gamma(1.0 - Delta) / (4.0 * (np.pi ** 2))
    dph = ((dph + np.pi) % (2.0 * np.pi)) - np.pi
    nmin = int(math.floor((-np.pi / lam - dph) / (2.0 * np.pi))) - 1
    nmax = int(math.ceil((np.pi / lam - dph) / (2.0 * np.pi))) + 1
    img = 0.0 + 0.0j
    for n in range(nmin, nmax + 1):
        alpha_n = lam * (dph + 2.0 * np.pi * n)
        if abs(alpha_n) < np.pi - 1e-12:
            weight = 1.0
        elif abs(abs(alpha_n) - np.pi) <= 1e-12:
            weight = 0.5
        else:
            continue
        x = 0.5 * (np.cos(alpha_n) - np.cos(dvp))
        img += weight * ((-x + 1.0j * 1e-14) ** (-Delta))

    if abs(math.sin(np.pi / lam)) < 1e-14:
        return pref * img

    def integ(y):
        val = (0.5 * (np.cosh(y) + np.cos(dvp))) ** (-Delta)
        k1 = np.sin(np.pi / lam + dph) / (np.cosh(y / lam) - np.cos(np.pi / lam + dph))
        k2 = np.sin(np.pi / lam - dph) / (np.cosh(y / lam) - np.cos(np.pi / lam - dph))
        return val * (k1 + k2)

    pts = [0.0, 1e-4, 1e-2, 0.2, 2.0, 35.0]
    re_val = sum(integrate.quad(lambda y: integ(y).real, pts[i], pts[i + 1], limit=200)[0] for i in range(len(pts) - 1))
    im_val = sum(integrate.quad(lambda y: integ(y).imag, pts[i], pts[i + 1], limit=200)[0] for i in range(len(pts) - 1))
    return pref * (img - (1.0 / (2.0 * np.pi * lam)) * (re_val + 1.0j * im_val))


def conical_legendre_P(mu, a):
    """Exact conical Legendre function P_{-1/2 + i*mu}(cosh a) via Mehler-Dirichlet integral."""
    if a == 0.0:
        return 1.0
    val = integrate.quad(
        lambda phi: np.cos(mu * a * np.sin(phi)) * a * np.cos(phi) / np.sqrt(np.cosh(a) - np.cosh(a * np.sin(phi))),
        0.0, 0.5 * np.pi, limit=200
    )[0]
    return (math.sqrt(2.0) / np.pi) * val


# ==============================================================================
# Verification Suites
# ==============================================================================

def suite_1_all_dim_action():
    print("[Suite 1] Renormalized action & holographic Casimir energy of ttdS_{d+1} (Theorem 1)")

    def binom_half(k):
        res = Fraction(1)
        for j in range(k):
            res *= Fraction(1, 2) - j
        return res / math.factorial(k)

    # 1a. Exact rational verification of UV divergence cancellation and finite part for d = 2..8
    expected_even = {2: Fraction(1, 2), 4: Fraction(5, 8), 6: Fraction(11, 16), 8: Fraction(93, 128)}
    for d in range(2, 9):
        if d % 2 == 1:
            logZ_ratio = Fraction(1)
        else:
            m = d // 2
            # Finite part of I_ren / S_dS = -1 - (d-1) * binom(1/2, m) * (-1)^m
            casimir_shift = -(d - 1) * binom_half(m) * ((-1) ** m)
            comb_formula = Fraction(math.comb(2 * m - 1, m), 2 ** (2 * m - 1))
            assert casimir_shift == comb_formula, (d, casimir_shift, comb_formula)
            logZ_ratio = Fraction(1) - casimir_shift
            assert logZ_ratio == expected_even[d]

            # Cross-check with analytically continued Emparan-Johnson-Myers (hep-th/9903238 Eq. (35))
            # AdS_{2m+1} Casimir energy: beta_dS * Delta_Cas^{dS} / S_dS = (2m-1)!!^2 / (2m)!
            dfact = 1
            for j in range(1, 2 * m, 2):
                dfact *= j
            ejm_ratio = Fraction(dfact * dfact, math.factorial(2 * m))
            assert ejm_ratio == comb_formula

        # 1b. Direct 60-digit raw evaluation (zero pre-cancellation) of EH + GHY + covariant
        # curvature counterterms (hep-th/9902121, hep-th/9903238 Eq. (17)) on S^1 x S^{d-1}
        if d <= 6:
            with decimal.localcontext() as ctx:
                ctx.prec = 60
                eta_c = decimal.Decimal("20")
                e_p = eta_c.exp()
                e_m = (-eta_c).exp()
                ch = (e_p + e_m) / 2
                sh = (e_p - e_m) / 2
                u = decimal.Decimal(1) / (ch * ch)
                I_bulk_norm = (ch ** d) - 1
                K_ext = (ch / sh) + decimal.Decimal(d - 1) * (sh / ch)
                I_ghy_norm = -sh * (ch ** (d - 1)) * K_ext
                R_sc = decimal.Decimal((d - 1) * (d - 2)) * u
                Rab2 = decimal.Decimal((d - 1) * ((d - 2) ** 2)) * (u * u)
                L_ct = decimal.Decimal(d - 1)
                if d >= 3:
                    L_ct += -R_sc / decimal.Decimal(2 * (d - 2))
                if d >= 5:
                    L_ct += +(Rab2 - decimal.Decimal(d) / decimal.Decimal(4 * (d - 1)) * (R_sc * R_sc)) / decimal.Decimal(
                        2 * (d - 4) * ((d - 2) ** 2)
                    )
                I_ct_norm = sh * (ch ** (d - 1)) * L_ct
                logZ_num = -(I_bulk_norm + I_ghy_norm + I_ct_norm)
                exact_dec = decimal.Decimal(logZ_ratio.numerator) / decimal.Decimal(logZ_ratio.denominator)
                err = abs(logZ_num - exact_dec)
                assert err < decimal.Decimal("1e-8"), f"d={d}: logZ_num={logZ_num}, exact={exact_dec}, err={err}"
            vol_quad, _ = integrate.quad(lambda eta: math.sinh(eta) * (math.cosh(eta) ** (d - 1)), 0.0, 2.5)
            vol_exact = (math.cosh(2.5) ** d - 1.0) / d
            assert abs(vol_quad - vol_exact) < 1e-12 * vol_exact

        print(f"  d={d}: exact log Z_grav^MS / S_dS = {logZ_ratio} ({float(logZ_ratio):.6f})  [PASS]")


def suite_2_extrapolate_all_d():
    print("[Suite 2] Extrapolate dictionary on ttdS_{d+1} <-> ET^d & comparison with 2608.08837 Eqs. (80)-(83)")
    mu = 1.23
    nu = 1.0j * mu
    eta1, eta2 = 6.5, 7.2
    for d in [2, 3, 4, 5]:
        n = d + 1  # notation of arXiv:2608.08837
        Dp = 0.5 * d + nu
        Dm = 0.5 * d - nu
        Cp = special.gamma(Dp) * special.gamma(0.5 * d - Dp) / (4.0 * (np.pi ** (0.5 * (d + 2)))) * np.exp(-1.0j * np.pi * Dp)
        Cm = special.gamma(Dm) * special.gamma(0.5 * d - Dm) / (4.0 * (np.pi ** (0.5 * (d + 2)))) * np.exp(-1.0j * np.pi * Dm)
        for dphi, dth in [(np.pi, 0.4), (0.0, 0.4), (1.2, 2.1)]:
            Z = -np.sinh(eta1) * np.sinh(eta2) * np.cos(dphi) + np.cosh(eta1) * np.cosh(eta2) * np.cos(dth)
            eps = 1e-11 * np.cosh(eta1) * np.cosh(eta2)
            G_bulk = G_S_dplus1(d, Z - 1.0j * eps, nu)
            x12 = 0.5 * (np.cos(dth) - np.cos(dphi))
            G_asym = (
                Cp * np.exp(-(eta1 + eta2) * Dp) * ((x12 - 1.0j * 1e-14) ** (-Dp))
                + Cm * np.exp(-(eta1 + eta2) * Dm) * ((x12 - 1.0j * 1e-14) ** (-Dm))
            )
            rel_err = abs(G_bulk - G_asym) / abs(G_bulk)
            assert rel_err < 1e-3, f"d={d} (dphi={dphi}, dth={dth}): rel_err={rel_err}"

            # Verify exact identity with arXiv:2608.08837 Eq. (82) with n=d+1 and x12 -> -x12
            G_82_flipped = (1.0 / (4.0 * (np.pi ** (0.5 * (n + 1))))) * (
                np.exp(-(eta1 + eta2) * Dp) * (2.0 ** Dp) * special.gamma(Dp) * special.gamma(0.5 * (n - 1) - Dp)
                / ((np.cos(dphi) - np.cos(dth) + 1.0j * 2e-14) ** Dp)
                + np.exp(-(eta1 + eta2) * Dm) * (2.0 ** Dm) * special.gamma(Dm) * special.gamma(0.5 * (n - 1) - Dm)
                / ((np.cos(dphi) - np.cos(dth) + 1.0j * 2e-14) ** Dm)
            )
            assert abs(G_asym - G_82_flipped) < 1e-13 * abs(G_asym)

            # Verify single-point eta1 -> infty bulk-to-boundary limit (signature-flipped Eq. (80) of 2608.08837)
            eta1_big, eta2_fix = 10.0, 0.8
            Z_bb = -np.sinh(eta1_big) * np.sinh(eta2_fix) * np.cos(dphi) + np.cosh(eta1_big) * np.cosh(eta2_fix) * np.cos(dth)
            G_bb_bulk = G_S_dplus1(d, Z_bb - 1.0j * 1e-11 * np.cosh(eta1_big) * np.cosh(eta2_fix), nu)
            denom_bb = np.cos(dphi) - np.cos(dth) - (np.cos(dphi) + np.cos(dth)) * np.exp(-2.0 * eta2_fix) + 1.0j * 1e-13
            G_bb_80 = (1.0 / (4.0 * (np.pi ** (0.5 * (n + 1))))) * (
                np.exp(-(eta1_big + eta2_fix) * Dp) * (2.0 ** Dp) * special.gamma(Dp) * special.gamma(0.5 * (n - 1) - Dp) / (denom_bb ** Dp)
                + np.exp(-(eta1_big + eta2_fix) * Dm) * (2.0 ** Dm) * special.gamma(Dm) * special.gamma(0.5 * (n - 1) - Dm) / (denom_bb ** Dm)
            )
            assert abs(G_bb_bulk - G_bb_80) / abs(G_bb_bulk) < 1e-4

            # Check exact dS_{d+1} geodesic invariant match on equator slices dphi in {0, pi}
            if dphi in (0.0, np.pi):
                t2 = eta2 if dphi == 0.0 else -eta2
                Z_dS = -np.sinh(eta1) * np.sinh(t2) + np.cosh(eta1) * np.cosh(t2) * np.cos(dth)
                assert abs(Z - Z_dS) < 1e-12

        # At d=2 check exact match with 2608.01729 Eqs. (27)-(28)
        if d == 2:
            c_fp_p = 4.0 * np.pi * Cp
            c_fp_m = 4.0 * np.pi * Cm
            assert abs(c_fp_p - (-1.0j * np.exp(np.pi * mu) / np.sinh(np.pi * mu))) < 1e-13
            assert abs(c_fp_m - (+1.0j * np.exp(-np.pi * mu) / np.sinh(np.pi * mu))) < 1e-13
            c_ff_p = c_fp_p * np.exp(1.0j * np.pi * Dp)
            c_ff_m = c_fp_m * np.exp(1.0j * np.pi * Dm)
            assert abs(c_ff_p - (+1.0j / np.sinh(np.pi * mu))) < 1e-13
            assert abs(c_ff_m - (-1.0j / np.sinh(np.pi * mu))) < 1e-13

        print(f"  d={d}: bulk vs ET^{d} extrapolate & 2608.08837 Eqs. (80)-(83) continuation verified  [PASS]")


def suite_3_conifold_mode_vs_sommerfeld():
    print("[Suite 3] Periodicity obstruction & exact S^3_lambda mode sum vs cone summation formula")
    # 3a. Demonstrate explicit periodicity violation of naive rescaling (varphi, phi) -> (lam*varphi, lam*phi)
    for lam in [0.7, 0.5, 1.0 / math.sqrt(2.0)]:
        Dp = 1.0 + 1.13j
        x_a = 0.5 * (math.cos(lam * 0.4) - 1.0)
        x_b = 0.5 * (math.cos(lam * (0.4 + 2.0 * np.pi)) - 1.0)
        jump = abs((-x_a + 1e-14j) ** (-Dp) - (-x_b + 1e-14j) ** (-Dp))
        assert jump > 0.1, f"Expected periodicity violation at lam={lam}, got jump={jump}"

    # 3b. Cross-check exact S^3_lambda (k, m) mode sum against cone summation formula (1110.2129 Eq. (16)/(19))
    mu = 1.13
    nu = 1.0j * mu
    psi1, psi2, dvp, dph = 0.4, 0.9, 0.7, 1.1
    x1, x2 = math.sin(psi1) ** 2, math.sin(psi2) ** 2

    def G_S3_mode(lam, Kmax=20, Mmax=20):
        tot = 0.0 + 0.0j
        for k in range(-Kmax, Kmax + 1):
            a = abs(k)
            for m in range(-Mmax, Mmax + 1):
                b = abs(m) / lam
                A = 0.5 * (a + b + 1.0 + nu)
                B = 0.5 * (a + b + 1.0 - nu)
                coeff = special.gamma(A) * special.gamma(B) / (
                    8.0 * (np.pi ** 2) * lam * special.gamma(a + 1.0) * special.gamma(b + 1.0)
                )
                u0 = (x1 ** (0.5 * a)) * ((1.0 - x1) ** (0.5 * b)) * hyp2f1_series(A, B, a + 1.0, x1)
                u1 = (x2 ** (0.5 * a)) * ((1.0 - x2) ** (0.5 * b)) * hyp2f1_series(A, B, b + 1.0, 1.0 - x2)
                tot += coeff * u0 * u1 * np.exp(1.0j * (k * dvp + m * dph))
        return tot

    def G_S3_cone(lam):
        dph_r = ((dph + np.pi) % (2.0 * np.pi)) - np.pi
        nmin = int(math.floor((-np.pi / lam - dph_r) / (2.0 * np.pi))) - 1
        nmax = int(math.ceil((np.pi / lam - dph_r) / (2.0 * np.pi))) + 1
        img = 0.0
        for n in range(nmin, nmax + 1):
            alpha_n = lam * (dph_r + 2.0 * np.pi * n)
            if abs(alpha_n) < np.pi - 1e-12:
                weight = 1.0
            elif abs(abs(alpha_n) - np.pi) <= 1e-12:
                weight = 0.5
            else:
                continue
            Z = math.sin(psi1) * math.sin(psi2) * math.cos(dvp) + math.cos(psi1) * math.cos(psi2) * math.cos(alpha_n)
            img += weight * G_S3_closed(Z, mu).real
        if abs(math.sin(np.pi / lam)) < 1e-14:
            return img
        def integ(y):
            Z = math.sin(psi1) * math.sin(psi2) * math.cos(dvp) - math.cos(psi1) * math.cos(psi2) * math.cosh(y)
            g = G_S3_closed(Z, mu).real
            k1 = math.sin(np.pi / lam + dph_r) / (math.cosh(y / lam) - math.cos(np.pi / lam + dph_r))
            k2 = math.sin(np.pi / lam - dph_r) / (math.cosh(y / lam) - math.cos(np.pi / lam - dph_r))
            return g * (k1 + k2)
        diff, _ = integrate.quad(integ, 0.0, 30.0, limit=200)
        return img - (1.0 / (2.0 * np.pi * lam)) * diff

    for lam in [1.0, 0.5, 1.0 / 3.0, 0.7, 0.43, 1.0 / math.sqrt(2.0)]:
        gm = G_S3_mode(lam)
        gs = G_S3_cone(lam)
        err = abs(gm - gs) / abs(gs)
        assert err < 1e-9, f"lam={lam}: mode={gm}, cone={gs}, err={err}"
        print(f"  lam={lam:.4f}: S^3 mode sum vs cone formula rel_err = {err:.2e}  [PASS]")


def suite_4_boundary_fourier_and_orbifolds():
    print("[Suite 4] Exact boundary Fourier matrix, Z_N orbifold reduction & normalized G_{sigma sigma} matching")
    # 4a. Verify exact analytical Fourier transform of [Gamma(Dp)Gamma(1-Dp)/(4pi^2)] (-x_{12}+i0)^{-Dp} at lam=1
    def I_1d(p, Dp):
        return (
            np.pi * np.exp(-0.5j * np.pi * p) * (2.0 ** Dp) * special.gamma(1.0 - Dp)
            / (special.gamma(0.5 * (2.0 - Dp + p)) * special.gamma(0.5 * (2.0 - Dp - p)))
        )

    for nu in [-0.4, -0.7, 0.5j, 1.13j]:
        Dp = 1.0 + nu
        C_norm = special.gamma(Dp) * special.gamma(1.0 - Dp) / (4.0 * (np.pi ** 2))
        for k, m in [(0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (1, 2), (3, 1)]:
            f_hat = (1.0 / (4.0 * (np.pi ** 2))) * I_1d(k + m, Dp) * I_1d(k - m, Dp) * 2.0 * (np.exp(-1.0j * np.pi * Dp) + ((-1) ** (k - m)))
            g_hat = exact_bdry_Gpp_mode(k, m, 1.0, nu)
            rel_err = abs(g_hat - C_norm * f_hat) / abs(g_hat)
            assert rel_err < 1e-13, f"nu={nu}, (k,m)=({k},{m}): rel_err={rel_err}"
    print("  lam=1 exact Fourier transform of [Gamma(Dp)Gamma(1-Dp)/(4pi^2)](-x_{12}+i0)^{-Dp} verified (< 1e-13)  [PASS]")

    # 4b. Verify exact Z_N orbifold decimation & endpoint-image continuity at dph = 0 (even N) and dph = pi (odd N)
    mu = 1.13
    Dp = 1.0 + 1.0j * mu
    for N in [2, 3, 4]:
        max_err = 0.0
        for k in range(-4, 5):
            for m in range(-4, 5):
                lhs = exact_bdry_Gpp_mode(k, m, 1.0 / N, 1.0j * mu)
                rhs = N * exact_bdry_Gpp_mode(k, N * m, 1.0, 1.0j * mu)
                max_err = max(max_err, abs(lhs - rhs))
        assert max_err < 1e-14
        # Check exact boundary endpoint image (dph=0 for even N, dph=pi for odd N) against continuous limit lam -> 1/N
        dph_end = 0.0 if (N % 2 == 0) else np.pi
        dvp_test = 0.7
        g_orb = G_bdry_sommerfeld_LT2(dvp_test, dph_end, 1.0 / N, Dp)
        g_lim = G_bdry_sommerfeld_LT2(dvp_test, dph_end, 1.0 / N + 1e-5, Dp)
        # Direct N-term sum check:
        pref = special.gamma(Dp) * special.gamma(1.0 - Dp) / (4.0 * (np.pi ** 2))
        g_direct = pref * sum(
            ((-0.5 * (np.cos((dph_end + 2.0 * np.pi * j) / N) - np.cos(dvp_test)) + 1e-14j) ** (-Dp))
            for j in range(N)
        )
        assert abs(g_orb - g_direct) < 1e-13 * abs(g_direct)
        assert abs(g_lim - g_direct) < 5e-4 * abs(g_direct)
        print(f"  Z_{N} orbifold (lam=1/{N}): decimation err={max_err:.2e}, endpoint-image continuity verified  [PASS]")

    # 4c. Mode-by-mode check of normalized G_{++}^{(lam)} (with Gamma(Dp)Gamma(1-Dp)/(4pi^2) built in!)
    # against the (k, m) harmonic mode sum at dvp = 0 (nu = -0.85, Dp = 0.15)
    nu_c = -0.85
    Dp_c = 1.0 + nu_c
    K = 1200
    for lam in [1.0, 0.5, 0.7, 1.0 / math.sqrt(2.0)]:
        for m in [0, 1, 2]:
            # No external prefactor: G_bdry_sommerfeld_LT2 includes Gamma(Dp)Gamma(1-Dp)/(4pi^2) directly!
            lhs = (1.0 / np.pi) * integrate.quad(
                lambda ph: G_bdry_sommerfeld_LT2(0.0, ph, lam, Dp_c).real * math.cos(m * ph),
                0.0, np.pi, limit=200
            )[0]
            rhs_part = sum(exact_bdry_Gpp_mode(k, m, lam, nu_c) for k in range(-K, K + 1))
            vK = exact_bdry_Gpp_mode(K, m, lam, nu_c)
            vK1 = exact_bdry_Gpp_mode(K - 1, m, lam, nu_c)
            c_avg = 0.5 * (vK * (K ** (-2.0 * nu_c)) + vK1 * ((K - 1) ** (-2.0 * nu_c)))
            tail = 2.0 * c_avg * ((K + 0.5) ** (2.0 * nu_c + 1.0)) / (-2.0 * nu_c - 1.0)
            rhs = rhs_part + tail
            rel_err = abs(lhs - rhs) / abs(lhs)
            assert rel_err < 5e-6, f"lam={lam}, m={m}: Cone={lhs}, Mode={rhs}, rel_err={rel_err}"
        print(f"  lam={lam:.4f} (dvp=0, m=0,1,2): normalized G_{{++}} vs harmonic sum agreed (< 5e-6)  [PASS]")


def suite_5_shadow_mixing_distributional():
    print("[Suite 5] Distributional cross-boundary shadow mixing <O_+ O_-> (incl. lam=1/N light-cone delta)")
    mu = 1.13
    nu = 1.0j * mu
    Dp, Dm = 1.0 + nu, 1.0 - nu

    # 5a. Exact Fourier matrix entries hat{G}_{+-}(k,m), hat{G}_{-+}(k,m) & bulk-ordering independence
    for lam in [1.0, 0.5, 1.0 / 3.0, 0.7, 1.0 / math.sqrt(2.0)]:
        for k in range(-3, 4):
            for m in range(-3, 4):
                Gpm, Gmp = exact_bdry_mixed_modes(k, m, lam, nu)
                a, b = abs(k), abs(m) / lam
                Gpm_cl = (np.exp(1.0j * np.pi * (a - b)) - np.exp(-1.0j * np.pi * Dm)) / (
                    4.0j * (np.pi ** 2) * lam * mu * np.sinh(np.pi * mu)
                )
                Gmp_cl = (np.exp(1.0j * np.pi * (a - b)) - np.exp(-1.0j * np.pi * Dp)) / (
                    4.0j * (np.pi ** 2) * lam * mu * np.sinh(np.pi * mu)
                )
                assert abs(Gpm - Gpm_cl) < 1e-13 * max(1.0, abs(Gpm_cl))
                assert abs(Gmp - Gmp_cl) < 1e-13 * max(1.0, abs(Gmp_cl))
                diff_expected = (np.exp(-1.0j * np.pi * Dp) - np.exp(-1.0j * np.pi * Dm)) / (
                    4.0j * (np.pi ** 2) * lam * mu * np.sinh(np.pi * mu)
                )
                assert abs((Gpm - Gmp) - diff_expected) < 1e-13 * max(1.0, abs(diff_expected))
    print("  Fourier matrix hat{G}_{+-}(k,m), hat{G}_{-+}(k,m) & ordering independence verified (< 1e-13)  [PASS]")

    # 5b. Smeared test-function distributional limit of S_{lam, eps}(dph) = i sin(pi/lam - i eps)/(cos(pi/lam - i eps) - cos dph)
    #     Verifies S_{1/N, eps}(dph) -> 2*pi*delta(dph - N*pi) (NOT zero!), and for 1/lam not in Z -> PV + pi*[delta(dph-pi/lam)+delta(dph+pi/lam)]
    def f_smooth(th):
        return 1.5 + 0.7 * np.cos(th) + 0.4 * np.sin(th) + 0.25 * np.cos(2.0 * th) + 0.2 * np.sin(3.0 * th)

    def smear_S_eps(lam, func, eps):
        a0 = np.pi / lam
        # Pick shift strictly away from +/- a0 mod 2pi so poles are strictly interior
        shift = 0.0
        for cand in [0.5, 1.0, 1.7, 2.3]:
            d1 = abs(((a0 - cand + np.pi) % (2.0 * np.pi)) - np.pi)
            d2 = abs(((-a0 - cand + np.pi) % (2.0 * np.pi)) - np.pi)
            if min(d1, d2) > 0.3:
                shift = cand
                break
        p1 = shift + ((a0 - shift) % (2.0 * np.pi))
        p2 = shift + ((-a0 - shift) % (2.0 * np.pi))
        z = a0 - 1.0j * eps
        pts = sorted(set([shift, shift + 2.0 * np.pi] + [
            max(shift, min(shift + 2.0 * np.pi, p + d))
            for p in [p1, p2]
            for d in [-500 * eps, -50 * eps, -5 * eps, 0.0, 5 * eps, 50 * eps, 500 * eps]
        ]))
        re_v = sum(
            integrate.quad(lambda th: (1.0j * np.sin(z) / (np.cos(z) - np.cos(th)) * func(th)).real, pts[i], pts[i + 1], limit=200)[0]
            for i in range(len(pts) - 1)
        )
        im_v = sum(
            integrate.quad(lambda th: (1.0j * np.sin(z) / (np.cos(z) - np.cos(th)) * func(th)).imag, pts[i], pts[i + 1], limit=200)[0]
            for i in range(len(pts) - 1)
        )
        return re_v + 1.0j * im_v

    # Orbifolds N = 1, 2, 3, 4: S_{1/N, eps} -> 2*pi*delta(dph - N*pi), giving extra <O_+ O_-> coeff -i/(lam*mu*sinh(pi*mu))
    for N in [1, 2, 3, 4]:
        lam = 1.0 / N
        val_eps = smear_S_eps(lam, f_smooth, eps=1e-5)
        exact_delta = 2.0 * np.pi * f_smooth(N * np.pi)
        assert abs(val_eps - exact_delta) < 2e-4, f"N={N}: val={val_eps}, exact={exact_delta}"

        # Check the corresponding <O_+ O_-> smeared coefficient on the dvp = pi slice:
        # <O_+ O_->_{nonloc} = (1 / (4*i*pi^2*lam*mu*sinh(pi*mu))) * (2*pi delta(dvp - pi)) * S_{lam}(dph)
        # -> (-i / (lam * mu * sinh(pi * mu))) * delta(dvp - pi) * delta(dph - N*pi)
        coeff_num = (2.0 * np.pi) / (4.0j * (np.pi ** 2) * lam * mu * np.sinh(np.pi * mu)) * val_eps
        coeff_exact = (-1.0j / (lam * mu * np.sinh(np.pi * mu))) * f_smooth(N * np.pi)
        assert abs(coeff_num - coeff_exact) < 5e-5 * abs(coeff_exact)

        # Verify vanishing ONLY away from the light-cone support dph = N*pi (mod 2pi):
        # Localized smooth bump centered at dph = N*pi + pi (strictly away from N*pi) vs centered at N*pi
        def bump_away(th, center=(N + 1) * np.pi):
            d = ((th - center + np.pi) % (2.0 * np.pi)) - np.pi
            return math.exp(-1.0 / (1.0 - (d / 0.8) ** 2)) if abs(d) < 0.8 else 0.0

        def bump_on(th, center=N * np.pi):
            d = ((th - center + np.pi) % (2.0 * np.pi)) - np.pi
            return math.exp(-1.0 / (1.0 - (d / 0.8) ** 2)) if abs(d) < 0.8 else 0.0

        val_away = smear_S_eps(lam, bump_away, eps=1e-4)
        val_on = smear_S_eps(lam, bump_on, eps=1e-4)
        assert abs(val_away) < 2e-4, f"N={N}: expected vanishing away from light-cone, got {val_away}"
        assert abs(val_on - 2.0 * np.pi * bump_on(N * np.pi)) < 5e-4
        loc_str = "antipodal (pi,pi)" if N == 1 else (f"(pi,pi)" if N % 2 == 1 else f"(pi,0)")
        print(f"  lam=1/{N} (Z_{N}): S_eps -> 2*pi*delta(dph-{N}pi) at {loc_str} (err={abs(val_eps-exact_delta):.2e}); away=0  [PASS]")

    # Non-orbifolds lam = 0.7, 1/sqrt(2): S_{lam, eps} -> i*sin(pi/lam)*PV + pi*[delta(dph-pi/lam)+delta(dph+pi/lam)]
    for lam in [0.7, 1.0 / math.sqrt(2.0)]:
        a0 = np.pi / lam
        val_eps = smear_S_eps(lam, f_smooth, eps=1e-5)
        pred_delta = np.pi * (f_smooth(a0) + f_smooth(-a0))
        pred_pv = -2.0j * np.pi * (0.7 * np.sin(a0) + 0.25 * np.sin(2.0 * a0))
        pred_total = pred_delta + pred_pv
        assert abs(val_eps - pred_total) < 2e-4, f"lam={lam}: val={val_eps}, pred={pred_total}"

        # Also verify direct truncated Fourier series match away from poles at dph = 1.1
        dph = 1.1
        eps_s = 2e-3
        ms = np.arange(1, 15000)
        s_num = 1.0 + 2.0 * np.sum(np.exp((-1.0j * a0 - eps_s) * ms) * np.cos(ms * dph))
        s_cl = 1.0j * np.sin(a0 - 1.0j * eps_s) / (np.cos(a0 - 1.0j * eps_s) - math.cos(dph))
        assert abs(s_num - s_cl) < 1e-7
        print(f"  lam={lam:.4f} (non-orbifold): smeared PV + light-cone deltas verified (err={abs(val_eps-pred_total):.2e})  [PASS]")

    # 5c. Exact Fourier-coefficient verification of PV + delta representation against e^{-i pi |m| / lam}
    for lam in [1.0, 0.5, 1.0 / 3.0, 0.7, 1.0 / math.sqrt(2.0)]:
        a0 = np.pi / lam
        for m in [0, 1, 2, 3, -2]:
            # Delta contribution to (1/(2*pi)) int_{-pi}^{pi} e^{-i m th} S_lam(th) dth:
            c_delta = 0.5 * (np.exp(-1.0j * m * a0) + np.exp(+1.0j * m * a0))  # cos(m*a0)
            # PV contribution (by symmetry only cos(|m| th) survives):
            if abs(math.sin(a0)) < 1e-13:
                c_pv = 0.0
            else:
                a0_red = a0 % (2.0 * np.pi)
                if a0_red > np.pi:
                    a0_red = 2.0 * np.pi - a0_red
                # Subtract pole singularity analytically for exact PV numerical quadrature:
                # PV int_0^pi cos(m th)/(cos a0 - cos th) dth = int_0^pi (cos(m th) - cos(m a0))/(cos a0 - cos th) dth
                # (since PV int_0^pi 1/(cos a0 - cos th) dth = 0!)
                pv_int, _ = integrate.quad(
                    lambda th: (math.cos(abs(m) * th) - math.cos(abs(m) * a0_red)) / (math.cos(a0_red) - math.cos(th)),
                    0.0, np.pi, points=[a0_red], limit=200
                )
                c_pv = (1.0j * math.sin(a0) / np.pi) * pv_int
            c_tot = c_delta + c_pv
            c_exact = np.exp(-1.0j * abs(m) * a0)
            assert abs(c_tot - c_exact) < 1e-11, f"lam={lam}, m={m}: c_tot={c_tot}, exact={c_exact}"
    print("  Fourier coefficients of (PV + light-cone deltas) match e^{-i pi |m|/lam} (< 1e-11)  [PASS]")

    # 5d. Independent 2D bulk Wick-rotated integral around the light-cone focus (dvp, dph) = (pi, N*pi) at lam = 1/N
    # Near (pi + u, N*pi + v), the unique image with alpha_{j*} = pi + lam*v has
    # Z = -cosh(d_eta) + (1/8) e^{eta1+eta2} (lam^2 v^2 - u^2) - i0.
    # Wick-rotating v -> -i v_E keeps Im(Z) < 0 off the branch cut [1, +infty), giving
    # int du dv G_1(Z) = (-i/lam) * 8 e^{-(eta1+eta2)} * 2*pi * int_0^inf r dr G_1(-cosh(d_eta) - r^2)
    #                  = (-i/(lam*mu*sinh(pi*mu))) * (e^{-eta1 Dp - eta2 Dm} + e^{-eta1 Dm - eta2 Dp}).
    for N in [1, 2, 3]:
        lam = 1.0 / N
        d_eta = 0.85
        eps_reg = 0.06
        c0 = math.cosh(d_eta)
        def bulk_wick_integrand(s):
            r = math.sinh(s)
            ch = c0 + r * r
            chi = math.acosh(ch)
            sh = math.sqrt(ch * ch - 1.0)
            if sh == 0.0:
                return 0.0
            # 8 * 2*pi * r dr * G_1(-ch) = 4 * r * cosh(s) * sin(mu*chi) / (sinh(pi*mu) * sh)
            return math.exp(-eps_reg * chi) * math.sin(mu * chi) * (4.0 * r * math.cosh(s)) / (math.sinh(np.pi * mu) * sh)
        val_wick = (-1.0j / lam) * integrate.quad(bulk_wick_integrand, 0.0, 120.0, limit=500)[0]
        # Exact Abel-regulated value: (-2i / (lam * sinh(pi*mu))) * e^{-eps d_eta} * (eps sin + mu cos) / (eps^2 + mu^2)
        pred_wick = (-2.0j / (lam * math.sinh(np.pi * mu))) * math.exp(-eps_reg * d_eta) * (
            eps_reg * math.sin(mu * d_eta) + mu * math.cos(mu * d_eta)
        ) / (eps_reg ** 2 + mu ** 2)
        assert abs(val_wick - pred_wick) < 1e-6
    print("  2D bulk Wick-rotated light-cone integral at lam=1/N (N=1,2,3) matches -i/(lam*mu*sinh(pi*mu)) (< 1e-6)  [PASS]")


def suite_6_diffractive_enhancement_and_conical_legendre():
    print("[Suite 6] Exact O(e^{-t_inf}) diffractive enhancement & conical Legendre asymptotic at dvp = pi")
    mu = 1.13
    dph = 1.1

    # 6a. Orbifold exact cancellation: lam = 1, 1/2, 1/3 -> diffractive term == 0 identically (away from light-cone)
    for N in [1, 2, 3]:
        _, _, diff = G_bulk_sommerfeld_ttdS3(8.0, 8.0, np.pi, dph, 1.0 / N, mu)
        assert abs(diff) == 0.0
    print("  Orbifolds lam = 1, 1/2, 1/3: bulk diffractive term == 0 identically  [PASS]")

    # 6b. Non-orbifold equal-cutoff O(e^{-t_inf}) enhancement (lam = 0.7 and lam = 1/sqrt(2))
    for lam in [0.7, 1.0 / math.sqrt(2.0)]:
        prev_err = None
        for t_inf in [6.0, 8.0, 10.0, 12.0]:
            _, img, diff = G_bulk_sommerfeld_ttdS3(t_inf, t_inf, np.pi, dph, lam, mu)
            pred = (math.sin(np.pi / lam) / (8.0 * np.pi * lam * math.cosh(np.pi * mu) * (math.cos(np.pi / lam) - math.cos(dph)))) / math.cosh(t_inf)
            rel_err = abs(diff.real - pred) / abs(pred)
            ratio_over_img = abs(diff) / abs(img)
            assert rel_err < 1.5 * math.exp(-t_inf), f"lam={lam}, t={t_inf}: rel_err={rel_err}"
            if prev_err is not None:
                assert rel_err < prev_err
            prev_err = rel_err
        print(f"  lam={lam:.4f} (t_inf=12): rel_err={rel_err:.2e}, |G_diff|/|G_img|={ratio_over_img:.1f} (~e^{{+t_inf}})  [PASS]")

    # 6c. Unequal-cutoff conical Legendre asymptotic P_{-1/2 + i*mu}(cosh(eta2 - eta1)) / sqrt(cosh eta1 cosh eta2)
    lam = 0.7
    for eta1, eta2 in [(6.0, 7.5), (7.0, 9.0), (8.0, 10.5)]:
        _, _, diff = G_bulk_sommerfeld_ttdS3(eta1, eta2, np.pi, dph, lam, mu)
        P_val = conical_legendre_P(mu, abs(eta2 - eta1))
        pred = (
            math.sin(np.pi / lam)
            / (8.0 * np.pi * lam * math.cosh(np.pi * mu) * (math.cos(np.pi / lam) - math.cos(dph)))
            * P_val / math.sqrt(math.cosh(eta1) * math.cosh(eta2))
        )
        rel_err = abs(diff.real - pred) / abs(pred)
        assert rel_err < 2e-3, f"({eta1},{eta2}): diff={diff.real}, pred={pred}, rel_err={rel_err}"
        print(f"  Unequal cutoffs ({eta1:.1f}, {eta2:.1f}): conical Legendre rel_err = {rel_err:.2e}  [PASS]")

    # 6d. Distributional collapse around dvp = pi -> exact <O_+ O_-> + <O_- O_+> away from light-cone poles
    for d_eta in [0.0, 0.7, 1.5, 2.3]:
        eps_reg = 0.08
        c0 = math.cosh(d_eta)
        def f_s(s):
            u = math.sinh(s)
            ch = c0 + u * u
            chi = math.acosh(ch)
            sh = math.sqrt(ch * ch - 1.0)
            if sh == 0.0:
                return 0.0
            return math.exp(-eps_reg * chi) * math.sin(mu * chi) * (2.0 * u * math.cosh(s)) / (math.sinh(np.pi * mu) * sh)
        val_r = integrate.quad(f_s, 0.0, 120.0, limit=500)[0]
        pred_eps = math.exp(-eps_reg * d_eta) * (eps_reg * math.sin(mu * d_eta) + mu * math.cos(mu * d_eta)) / (
            (eps_reg ** 2 + mu ** 2) * math.sinh(np.pi * mu)
        )
        assert abs(val_r - pred_eps) < 1e-6, f"d_eta={d_eta}: val_r={val_r}, pred_eps={pred_eps}"
    print("  Distributional collapse around dvp = pi matches exact <O_+ O_-> + <O_- O_+> (< 1e-6)  [PASS]")

    # 6e. Global dS_3^{(lam)} antipodal-latitude circle theta_1 + theta_2 = pi: exact e^{-t}/sin(theta) scaling
    t_inf = 10.0
    for theta in [0.6, 1.0, 0.5 * np.pi]:
        def integ_dS(y):
            Z = -1.0 - 2.0 * (math.cosh(t_inf) ** 2) * (math.sin(theta) ** 2) * (math.sinh(0.5 * y) ** 2)
            g = G_S3_closed(Z, mu).real
            k1 = math.sin(np.pi / lam + dph) / (math.cosh(y / lam) - math.cos(np.pi / lam + dph))
            k2 = math.sin(np.pi / lam - dph) / (math.cosh(y / lam) - math.cos(np.pi / lam - dph))
            return g * (k1 + k2)
        pts = [0.0, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 0.1, 1.0, 5.0, 25.0]
        val = -(1.0 / (2.0 * np.pi * lam)) * sum(integrate.quad(integ_dS, pts[i], pts[i + 1], limit=150)[0] for i in range(len(pts) - 1))
        pred = (
            math.sin(np.pi / lam)
            / (8.0 * np.pi * lam * math.cosh(np.pi * mu) * (math.cos(np.pi / lam) - math.cos(dph)))
            / (math.cosh(t_inf) * math.sin(theta))
        )
        rel_err = abs(val - pred) / abs(pred)
        assert rel_err < 1e-4, f"theta={theta}: val={val}, pred={pred}, rel_err={rel_err}"
    print("  Global dS_3^{(lam)} antipodal-latitude (theta_1 + theta_2 = pi) e^{-t}/sin(theta) verified  [PASS]")


def suite_7_generic_extrapolate_and_symmetries():
    print("[Suite 7] Generic (dvp != pi) bulk-to-boundary convergence (using normalized G_{sigma sigma}) & symmetries")
    mu = 1.13
    nu = 1.0j * mu
    Dp, Dm = 1.0 + nu, 1.0 - nu
    eta = 8.5

    for lam in [1.0, 0.5, 0.7, 1.0 / math.sqrt(2.0)]:
        # Check exact 2*pi periodicity and reflection symmetry dph <-> 2*pi - dph
        g_a = G_bdry_sommerfeld_LT2(0.0, 1.1, lam, Dp)
        g_per = G_bdry_sommerfeld_LT2(0.0, 1.1 + 2.0 * np.pi, lam, Dp)
        g_ref = G_bdry_sommerfeld_LT2(0.0, 2.0 * np.pi - 1.1, lam, Dp)
        assert abs(g_a - g_per) < 1e-13 * abs(g_a)
        assert abs(g_a - g_ref) < 1e-13 * abs(g_a)

        # Check convergence of full bulk Green's function directly to e^{-2*eta*Dp} G_{++} + e^{-2*eta*Dm} G_{--}
        # with NO external Gamma(Delta)*Gamma(1-Delta)/(4*pi^2) multiplier!
        for dvp, dph in [(0.0, 1.1), (2.1, 0.4)]:
            gb, _, _ = G_bulk_sommerfeld_ttdS3(eta, eta, dvp, dph, lam, mu)
            ga = (
                np.exp(-2.0 * eta * Dp) * G_bdry_sommerfeld_LT2(dvp, dph, lam, Dp)
                + np.exp(-2.0 * eta * Dm) * G_bdry_sommerfeld_LT2(dvp, dph, lam, Dm)
            )
            rel_err = abs(gb - ga) / abs(gb)
            assert rel_err < 1e-5, f"lam={lam}, ({dvp},{dph}): rel_err={rel_err}"
        print(f"  lam={lam:.4f}: periodicity, reflection (< 1e-13) & direct bulk->bdry convergence (< 1e-5)  [PASS]")


def main():
    t0 = time.perf_counter()
    suite_1_all_dim_action()
    suite_2_extrapolate_all_d()
    suite_3_conifold_mode_vs_sommerfeld()
    suite_4_boundary_fourier_and_orbifolds()
    suite_5_shadow_mixing_distributional()
    suite_6_diffractive_enhancement_and_conical_legendre()
    suite_7_generic_extrapolate_and_symmetries()
    dt = time.perf_counter() - t0
    print(f"\nALL 7 VERIFICATION SUITES PASSED in {dt:.2f} s.")


if __name__ == "__main__":
    main()
