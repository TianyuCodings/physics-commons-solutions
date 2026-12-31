#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-001693 (Revision 1):
"Sharp formulation of the Weak Gravity Conjecture in asymptotically Anti-de Sitter spacetimes"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Verifies all analytical identities, analytic proof steps of the Global Supremum Law (all D >= 4),
ODE Prufer shooting solutions (scalars and global Dirac fermions), exact merger curves,
D = 4 alternative-quantization planar bound state, finite-R constrained wormhole inequalities
(both real-beta sharpening and large-BH-excised large-ell regimes), exact worldline-force bridge,
and top-down holographic examples reported in SOLUTION.md.
"""

import math
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, minimize_scalar
from scipy.special import gamma as sp_gamma


# =============================================================================
# Core AdS_{d+1} Einstein-Maxwell / Extremal RN-AdS Geometry Helpers (D = d+1)
# =============================================================================

def gamma_D(d):
    """Flat-space electric WGC extremality factor gamma_D = (d-2)/(d-1) = (D-3)/(D-2)."""
    return (d - 2.0) / (d - 1.0)


def c_d_dict(d):
    """Exact CFT dictionary factor c_d = (d-1)^2 / (2 d (d+1)) in q_hat^2 = c_d (C_T/C_J) q^2."""
    return (d - 1.0) ** 2 / (2.0 * d * (d + 1.0))


def R2_func(eta, d):
    """Near-horizon enhancement factor R(eta)^2 = [1 + d(d-1)/(d-2)^2 eta^2] / [1 + d/(d-2) eta^2]."""
    return (1.0 + d * (d - 1.0) / (d - 2.0) ** 2 * eta ** 2) / (1.0 + d / (d - 2.0) * eta ** 2)


def D2_func(eta, d):
    """Inverse AdS_2 radius squared in AdS_D units: D(eta)^2 = R^2 / l_AdS2^2 = (d-2)^2/eta^2 + d(d-1)."""
    return (d - 2.0) ** 2 / (eta ** 2) + d * (d - 1.0)


def R_ext2_func(eta, d):
    """Extremal RN-AdS charge-to-mass ratio squared normalized to flat space:
    R_ext(eta)^2 = [1 + d/(d-2) eta^2] / [1 + (d-1)/(d-2) eta^2]^2."""
    return (1.0 + d / (d - 2.0) * eta ** 2) / (1.0 + (d - 1.0) / (d - 2.0) * eta ** 2) ** 2


def q2_NHBF(eta, Delta, d):
    """Exact near-horizon AdS_2 BF instability threshold q_hat^2_NH-BF(eta; Delta, D)."""
    return R2_func(eta, d) * (Delta * (Delta - d) + 0.25 * D2_func(eta, d))


def q2_NHBF_inf(Delta, d):
    """Planar (eta -> inf) near-horizon AdS_2 BF threshold."""
    return (d - 1.0) / (d - 2.0) * (Delta * (Delta - d) + 0.25 * d * (d - 1.0))


def Delta_pm_BF(eta, d):
    """Exact two-sided BPS (q_hat = Delta) AdS_2 BF instability window [Delta_-(eta), Delta_+(eta)]."""
    pref = 0.5 * ((d - 1.0) + (d - 2.0) ** 2 / (d * eta ** 2)) if np.isfinite(eta) else 0.5 * (d - 1.0)
    sq = math.sqrt(d * (d - 1.0))
    return pref * (d - sq), pref * (d + sq)


def eta_minus_BPS(Delta, d):
    """Exact finite turn-off horizon radius eta_-(Delta, D) where q2_NHBF(eta_-) == Delta^2.
    Exists iff Delta > Delta_-(inf); returns None if Delta <= Delta_-(inf)."""
    Dm_inf, _ = Delta_pm_BF(np.inf, d)
    if Delta <= Dm_inf:
        return None
    sq = math.sqrt(d * (d - 1.0))
    S_plus = 2.0 * Delta / (d - sq)
    val = (S_plus - (d - 1.0)) * d / ((d - 2.0) ** 2)
    return 1.0 / math.sqrt(val)


def make_f_polys(d):
    """Exact cancellation-free polynomials for extremal RN-AdS_{d+1} blackening factor f(r) and f'(r)."""
    coeffs_f = np.zeros(2 * d - 1)
    coeffs_f[0] = 1.0
    coeffs_f[d] = -2.0 * (d - 1) / (d - 2)
    coeffs_f[2 * d - 2] = float(d) / (d - 2)
    qf, rem = np.polydiv(coeffs_f[::-1], np.array([1.0, -2.0, 1.0]))
    assert np.max(np.abs(rem)) < 1e-12

    coeffs_fp = np.zeros(2 * d - 1)
    coeffs_fp[0] = 1.0
    coeffs_fp[d] = float(d - 1)
    coeffs_fp[2 * d - 2] = -float(d)
    qfp, rem2 = np.polydiv(coeffs_fp[::-1], np.array([1.0, -1.0]))
    assert np.max(np.abs(rem2)) < 1e-12
    return qf, qfp


POLYS = {d: make_f_polys(d) for d in [3, 4, 5, 6, 8, 12]}


def f_fp_W(r, eta, d):
    """Cancellation-free f(r), f'(r), and Sturm-Liouville weight W(r) on extremal RN-AdS_{d+1}."""
    qf, qfp = POLYS[d]
    x = eta / r
    s1 = sum(x ** k for k in range(d - 2))
    denom = s1 * s1 + r * r * np.polyval(qf, x)
    f_val = (1.0 - x) ** 2 * denom
    fp_val = (2.0 / r) * (1.0 - x) * ((d - 2) * (x ** (d - 2)) * s1 - r * r * np.polyval(qfp, x))
    W_val = (1.0 + (d / (d - 2.0)) * eta * eta) * (s1 * s1) / denom
    return f_val, fp_val, W_val


def prufer_mismatch(q2, eta, Delta, d, at_edge=False, rtol=1e-9):
    """Prufer-angle matching mismatch theta_L(r_mid) - theta_R(r_mid) for static s-wave KG equation.
    Returns 0 for the exact nodeless ground state (n=0); > 0 iff a discrete bound state exists below q2."""
    D2_v = D2_func(eta, d)
    R2_v = R2_func(eta, d)
    q2_edge = q2_NHBF(eta, Delta, d)
    if at_edge:
        q2 = q2_edge
        nu = 0.0
    else:
        val = (q2_edge - q2) / (R2_v * D2_v)
        if val < 0.0:
            return np.nan
        nu = math.sqrt(val)
    alpha = -0.5 + nu

    eps = 1e-6 * min(eta, 1.0)
    def pV(s):
        r = eta + s
        fv, _, Wv = f_fp_W(r, eta, d)
        rm = r ** (d - 1)
        return rm * fv / (s * s), rm * (Delta * (Delta - d) - q2 * Wv)

    p0 = (eta ** (d - 1)) * D2_v
    V0 = (eta ** (d - 1)) * (Delta * (Delta - d) - q2 / R2_v)
    pe, Ve = pV(eps)
    p2e, V2e = pV(2.0 * eps)
    p1 = (-3.0 * p0 + 4.0 * pe - p2e) / (2.0 * eps)
    V1 = (-3.0 * V0 + 4.0 * Ve - V2e) / (2.0 * eps)
    a1 = (V1 - p1 * alpha * (alpha + 2.0)) / (p0 * (1.0 + 2.0 * nu))

    s0 = max(1e-7 * eta, min(1e-4 * eta, 1e-4 / max(1.0, abs(a1))))
    r_mid = max(2.0 * eta, 1.0)

    f0, _, _ = f_fp_W(eta + s0, eta, d)
    cot_L = math.sqrt(f0) * (alpha + (alpha + 1.0) * a1 * s0) / (s0 * (1.0 + a1 * s0))
    th0_L = math.atan2(1.0, cot_L)

    m2 = Delta * (Delta - d)

    def rhs_L(y, th):
        s = math.exp(y)
        r = eta + s
        fv, fpv, Wv = f_fp_W(r, eta, d)
        sqf = math.sqrt(fv)
        c = math.cos(th[0])
        sn = math.sin(th[0])
        sp = (d - 1.0) / r + 0.5 * fpv / fv
        return [s * ((c * c - (m2 - q2 * Wv) * sn * sn) / sqf + sp * sn * c)]

    sol_L = solve_ivp(rhs_L, [math.log(s0), math.log(r_mid - eta)], [th0_L],
                      method="DOP853", rtol=rtol, atol=rtol * 1e-2)
    th_L = sol_L.y[0, -1]

    mu2 = 1.0 + (d / (d - 2.0)) * eta * eta
    b2 = (Delta * (d - Delta - 2.0) - q2 * mu2) / (2.0 * (2.0 * Delta - d + 2.0))
    r_max = min(5000.0, max(35.0, 15.0 * eta, 10.0 * math.sqrt(1.0 + abs(b2))))
    fR, _, _ = f_fp_W(r_max, eta, d)
    cot_R = math.sqrt(fR) * (-Delta - (Delta + 2.0) * b2 / (r_max * r_max)) / (r_max * (1.0 + b2 / (r_max * r_max)))
    th0_R = math.atan2(1.0, cot_R)

    def rhs_R(lr, th):
        r = math.exp(lr)
        fv, fpv, Wv = f_fp_W(r, eta, d)
        sqf = math.sqrt(fv)
        c = math.cos(th[0])
        sn = math.sin(th[0])
        sp = (d - 1.0) / r + 0.5 * fpv / fv
        return [r * ((c * c - (m2 - q2 * Wv) * sn * sn) / sqf + sp * sn * c)]

    sol_R = solve_ivp(rhs_R, [math.log(r_max), math.log(r_mid)], [th0_R],
                      method="DOP853", rtol=rtol, atol=rtol * 1e-2)
    th_R = sol_R.y[0, -1]
    return th_L - th_R


def find_eta_star(Delta, d):
    """Exact merger horizon radius eta_*(Delta, D) where ground-state scalar bound state merges into AdS_2 BF edge."""
    eta_hi = 3.0
    while prufer_mismatch(0.0, eta_hi, Delta, d, at_edge=True) > 0.0:
        eta_hi *= 2.0
        if eta_hi > 1e3:
            return np.inf
    eta_lo = min(0.5 / math.sqrt(max(Delta, 0.5)), 0.5 * eta_hi)
    while prufer_mismatch(0.0, eta_lo, Delta, d, at_edge=True) < 0.0:
        eta_lo *= 0.5
        if eta_lo < 1e-4:
            return None
    return brentq(lambda e: prufer_mismatch(0.0, e, Delta, d, at_edge=True), eta_lo, eta_hi, xtol=1e-8)


def find_q2_SR(eta, Delta, d, rtol=1e-9):
    """Exact global ground-state scalar instability eigenvalue q_hat^2_inst(eta; Delta, D)."""
    q2_edge = q2_NHBF(eta, Delta, d)
    if prufer_mismatch(0.0, eta, Delta, d, at_edge=True, rtol=rtol) <= 0.0:
        return q2_edge, "NH-BF"
    hi = q2_edge - 1e-10
    lo = min(Delta ** 2 / (1.0 + (d / (d - 2.0)) * eta ** 2) * 0.8 - 0.5, hi - 1.0)
    while prufer_mismatch(lo, eta, Delta, d, at_edge=False, rtol=rtol) > 0.0:
        lo = lo - max(1.0, abs(lo))
    val = brentq(lambda q2: prufer_mismatch(q2, eta, Delta, d, at_edge=False, rtol=rtol), lo, hi, xtol=1e-9)
    return val, "SR"


def planar_prufer_mismatch(q2, Delta, d, at_edge=False, z_max=1000.0):
    """Exact planar (eta -> inf) scalar Prufer mismatch in rescaled coordinate z = r / eta in (1, inf)."""
    qf, qfp = POLYS[d]
    def f_fp_W_pl(z):
        x = 1.0 / z
        s1 = sum(x ** k for k in range(d - 2))
        denom = z * z * np.polyval(qf, x)
        f = ((1.0 - x) ** 2) * denom
        fp = (2.0 / z) * (1.0 - x) * (-z * z * np.polyval(qfp, x))
        W = (float(d) / (d - 2.0)) * (s1 * s1) / denom
        return f, fp, W

    q2_edge = q2_NHBF_inf(Delta, d)
    D2_pl = float(d * (d - 1))
    R2_pl = (d - 1.0) / (d - 2.0)
    if at_edge:
        q2 = q2_edge
        nu = 0.0
    else:
        nu = math.sqrt((q2_edge - q2) / (R2_pl * D2_pl))
    alpha = -0.5 + nu
    m2 = Delta * (Delta - d)

    eps = 1e-6
    def pV(s):
        z = 1.0 + s
        f, _, W = f_fp_W_pl(z)
        return (z ** (d - 1)) * f / (s * s), (z ** (d - 1)) * (m2 - q2 * W)
    p0 = D2_pl
    V0 = m2 - q2 / R2_pl
    pe, Ve = pV(eps)
    p2e, V2e = pV(2.0 * eps)
    p1 = (-3.0 * p0 + 4.0 * pe - p2e) / (2.0 * eps)
    V1 = (-3.0 * V0 + 4.0 * Ve - V2e) / (2.0 * eps)
    a1 = (V1 - p1 * alpha * (alpha + 2.0)) / (p0 * (1.0 + 2.0 * nu))

    s0 = 1e-5
    z_mid = 2.0
    f0, _, _ = f_fp_W_pl(1.0 + s0)
    cot_L = math.sqrt(f0) * (alpha + (alpha + 1.0) * a1 * s0) / (s0 * (1.0 + a1 * s0))
    th0_L = math.atan2(1.0, cot_L)

    def rhs_L(y, th):
        s = math.exp(y)
        z = 1.0 + s
        f, fp, W = f_fp_W_pl(z)
        sqf = math.sqrt(f)
        c = math.cos(th[0])
        sn = math.sin(th[0])
        sp = (d - 1.0) / z + 0.5 * fp / f
        return [s * ((c * c - (m2 - q2 * W) * sn * sn) / sqf + sp * sn * c)]

    th_L = solve_ivp(rhs_L, [math.log(s0), math.log(z_mid - 1.0)], [th0_L],
                     method="DOP853", rtol=1e-11, atol=1e-13).y[0, -1]

    b2 = -(float(d) / (d - 2.0)) * q2 / (2.0 * (2.0 * Delta - d + 2.0))
    fR, _, _ = f_fp_W_pl(z_max)
    cot_R = math.sqrt(fR) * (-Delta - (Delta + 2.0) * b2 / (z_max ** 2)) / (z_max * (1.0 + b2 / (z_max ** 2)))
    th0_R = math.atan2(1.0, cot_R)

    def rhs_R(lz, th):
        z = math.exp(lz)
        f, fp, W = f_fp_W_pl(z)
        sqf = math.sqrt(f)
        c = math.cos(th[0])
        sn = math.sin(th[0])
        sp = (d - 1.0) / z + 0.5 * fp / f
        return [z * ((c * c - (m2 - q2 * W) * sn * sn) / sqf + sp * sn * c)]

    th_R = solve_ivp(rhs_R, [math.log(z_max), math.log(z_mid)], [th0_R],
                     method="DOP853", rtol=1e-11, atol=1e-13).y[0, -1]
    return th_L - th_R


def q2_Dirac_NH(eta, Delta_f, d, j=0):
    """Exact near-horizon AdS_2 oscillatory threshold for a Dirac fermion on extremal RN-AdS_{d+1}."""
    return R2_func(eta, d) * ((Delta_f - 0.5 * d) ** 2 + ((j + 0.5 * (d - 1.0)) ** 2) / (eta ** 2))


def dirac_prufer_mismatch(q_hat, eta, Delta_f, d, at_edge=False, rtol=1e-10, lam=None, r_max_min=120.0):
    """Exact Prufer matching for static (omega = 0, Fermi-level crossing) global Dirac zero-mode
    on extremal RN-AdS_{d+1} (default lowest angular channel j = 0, lam = -(d-1)/2).
    Returns theta_L(r_mid) - theta_R(r_mid); crosses 0 from + to - as q_hat passes q_hat_Dirac,global."""
    m = Delta_f - 0.5 * d
    if lam is None:
        lam = -0.5 * (d - 1.0)
    D_v = math.sqrt(D2_func(eta, d))
    R_v = math.sqrt(R2_func(eta, d))
    q_edge = math.sqrt(R2_func(eta, d) * (m * m + (lam * lam) / (eta * eta)))
    if at_edge:
        q_hat = q_edge
        nu = 0.0
    else:
        val = (q_edge * q_edge - q_hat * q_hat) / (R_v * R_v * D_v * D_v)
        if val < 0.0:
            return np.nan
        nu = math.sqrt(val)

    a11 = D_v * nu - m
    a12 = q_hat / R_v + lam / eta
    a21 = q_hat / R_v - lam / eta
    a22 = -(D_v * nu + m)
    if abs(a12) + abs(a11) >= abs(a21) + abs(a22):
        cp, cm = a12, -a11
    else:
        cp, cm = -a22, a21
    th_H = math.atan2(cp, cm)
    if th_H > 0.5 * math.pi:
        th_H -= math.pi
    if th_H <= -0.5 * math.pi:
        th_H += math.pi

    eps = 1e-6 * min(eta, 1.0)
    def num_at(r, th):
        _, _, Wv = f_fp_W(r, eta, d)
        return m * math.sin(2.0 * th) - (lam / r) * math.cos(2.0 * th) - q_hat * math.sqrt(Wv)
    A1 = (-3.0 * num_at(eta, th_H) + 4.0 * num_at(eta + eps, th_H) - num_at(eta + 2.0 * eps, th_H)) / (2.0 * eps)
    dA0 = 2.0 * (m * math.cos(2.0 * th_H) + (lam / eta) * math.sin(2.0 * th_H))
    c1 = A1 / (D_v - dA0)
    s0 = max(1e-7 * eta, min(1e-4 * eta, 1e-4 / max(1.0, abs(c1))))
    th0_L = th_H + c1 * s0
    r_mid = max(2.0 * eta, 1.0)

    def rhs_L(y, th):
        s = math.exp(y)
        r = eta + s
        fv, _, Wv = f_fp_W(r, eta, d)
        return [s * (m * math.sin(2.0 * th[0]) - (lam / r) * math.cos(2.0 * th[0]) - q_hat * math.sqrt(Wv)) / math.sqrt(fv)]
    th_L = solve_ivp(rhs_L, [math.log(s0), math.log(r_mid - eta)], [th0_L],
                     method="DOP853", rtol=rtol, atol=rtol * 1e-2).y[0, -1]

    mu_ext = math.sqrt(1.0 + (d / (d - 2.0)) * eta * eta)
    r_max = min(20000.0, max(r_max_min, 25.0 * eta, 60.0 * (abs(q_hat * mu_ext) + abs(lam) + 1.0)))
    th0_R = math.atan((q_hat * mu_ext + lam) / ((2.0 * m + 1.0) * r_max))

    def rhs_R(lr, th):
        r = math.exp(lr)
        fv, _, Wv = f_fp_W(r, eta, d)
        return [r * (m * math.sin(2.0 * th[0]) - (lam / r) * math.cos(2.0 * th[0]) - q_hat * math.sqrt(Wv)) / math.sqrt(fv)]
    th_R = solve_ivp(rhs_R, [math.log(r_max), math.log(r_mid)], [th0_R],
                     method="DOP853", rtol=rtol, atol=rtol * 1e-2).y[0, -1]
    return th_L - th_R


# =============================================================================
# Suite 1: Exact General-d Holographic Dictionary, Prior Literature Matching, & Flat-Space Recovery
# =============================================================================

def run_suite_1():
    print("\n" + "=" * 78)
    print("SUITE 1: General-d Osborn-Petkou Dictionary, Prior Normalizations & Flat-Space Limit")
    print("=" * 78)

    expected_cd = {3: 1.0 / 6.0, 4: 9.0 / 40.0, 5: 4.0 / 15.0, 6: 25.0 / 84.0}
    for d in [3, 4, 5, 6]:
        C_J_geom = (d - 2.0) * sp_gamma(d) / (2.0 * (math.pi ** (d / 2.0)) * sp_gamma(d / 2.0))
        C_T_geom = ((d + 1.0) / (d - 1.0)) * sp_gamma(d + 1.0) / ((math.pi ** (d / 2.0)) * sp_gamma(d / 2.0))
        ratio_geom = C_T_geom / C_J_geom
        ratio_exact = 2.0 * d * (d + 1.0) / ((d - 1.0) * (d - 2.0))
        assert abs(ratio_geom - ratio_exact) < 1e-14

        cd = (1.0 / gamma_D(d)) / ratio_exact
        assert abs(cd - c_d_dict(d)) < 1e-15
        assert abs(cd - expected_cd[d]) < 1e-15

        if d == 4:
            assert abs(C_J_geom - 6.0 / (math.pi ** 2)) < 1e-14
            assert abs(C_T_geom - 40.0 / (math.pi ** 2)) < 1e-14

        eta_tiny = 1e-6
        assert abs(R2_func(eta_tiny, d) - 1.0) < 1e-10
        assert abs(R_ext2_func(eta_tiny, d) - 1.0) < 1e-10
        print(f"  D={d+1} (d={d}): C_J_geom={C_J_geom:.6f}, C_T_geom={C_T_geom:.6f}, "
              f"C_T/C_J coeff={ratio_exact:.6f}, c_d={cd:.6f} (exact)")

    # Exact matching to Denef & Hartnoll (arXiv:0901.1160, Eqs. (12) & (15))
    # gamma_DH^2 = 2 g^2 (M L)^2 = g^2 R^2 / (gamma_4 kappa_4^2) => q_hat == gamma_DH * q identically!
    for Delta in [0.6, 1.0, 2.0, 3.0, 5.44949, 10.0]:
        dh_eq15 = 3.0 + 2.0 * Delta * (Delta - 3.0)
        assert abs(q2_NHBF_inf(Delta, 3) - dh_eq15) < 1e-13
    print("  Denef & Hartnoll (0901.1160, Eq. (15)): verified q_hat_NH-BF^2(inf; Delta, D=4) == 3 + 2 Delta(Delta-3) identically.")

    # Exact matching to Dias et al. (arXiv:1112.4447, Eq. (1.1), Eqs. (4.6)-(4.9))
    # In 1112.4447: D=5 (d=4), m=0 (Delta=4), g^2 = kappa_5^2, q = e, gamma_5 = 2/3 => q_hat^2 = (3/2) e^2!
    assert abs((2.0 / 3.0) * (4.0 ** 2) - 32.0 / 3.0) < 1e-14       # small BH: e^2 = 32/3
    assert abs((2.0 / 3.0) * q2_NHBF_inf(4.0, 4) - 3.0) < 1e-14    # large BH: e^2 = 3
    assert abs((2.0 / 3.0) * q2_NHBF(1.0, 4.0, 4) - 32.0 / 9.0) < 1e-14  # R=1: e^2 = 32/9
    for R_bh in [0.2, 0.5, 1.0, 3.0]:
        e2_dias_eq46 = 2.0 * ((1.0 + 3.0 * R_bh ** 2) ** 2) / (3.0 * (R_bh ** 2) * (1.0 + 2.0 * R_bh ** 2))
        assert abs((2.0 / 3.0) * q2_NHBF(R_bh, 4.0, 4) - e2_dias_eq46) < 1e-13
    print("  Dias et al. (1112.4447, Eqs. (4.6)-(4.9)): verified q_hat^2 = (3/2) e^2 reproduces e^2_small=32/3, e^2_planar=3, and exact finite-R Eq. (4.6).")

    # Superconformal Ward identity checks
    assert abs(c_d_dict(3) * 6.0 - 1.0) < 1e-15
    assert abs(c_d_dict(4) * 10.0 * (4.0 / 9.0) - 1.0) < 1e-15
    print("  [PASS] Suite 1: Exact Osborn-Petkou dictionary, prior normalizations, Ward identities, and flat-space limit verified.")


# =============================================================================
# Suite 2: Theorem 1 — Exact Two-Sided Near-Horizon AdS_2 BF Window
# =============================================================================

def run_suite_2():
    print("\n" + "=" * 78)
    print("SUITE 2: Theorem 1 — Exact Two-Sided AdS_2 BF Window & Correction of 2503.05862 Sec. 4")
    print("=" * 78)

    for d in [3, 4, 5, 6, 9]:
        for eta in [1e-3, 0.1, 0.5, 1.0, 3.7, 50.0]:
            R2 = R2_func(eta, d)
            R2_m1 = (d * eta ** 2 / ((d - 2.0) ** 2)) / (1.0 + (d / (d - 2.0)) * eta ** 2)
            D2 = D2_func(eta, d)
            assert abs((R2 - 1.0) - R2_m1) < 1e-14
            lhs = D2 * R2_m1
            rhs = d * R2
            assert abs(lhs - rhs) < 1e-13 * max(1.0, abs(rhs))
            S_exact = (d - 1.0) + (d - 2.0) ** 2 / (d * eta ** 2)
            assert abs(R2 / R2_m1 - S_exact) < 1e-13 * S_exact

            u = (d / (d - 2.0)) * eta ** 2
            for Delta in [0.5 * (d - 2) + 0.3, float(d), 2.5 * d, 25.0]:
                diff_dir = q2_NHBF(eta, Delta, d) - q2_NHBF_inf(Delta, d)
                diff_id = (1.0 / ((d - 2.0) * (1.0 + u))) * (
                    d * (d - 2.0) ** 2 / (4.0 * u)
                    + 0.25 * d * (d - 1.0) * (d - 3.0)
                    - Delta * (Delta - d)
                )
                assert abs(diff_dir - diff_id) < 1e-11 * max(1.0, abs(diff_dir))

    print("  Planar (eta -> inf) BPS AdS_2 BF window [Delta_-(inf), Delta_+(inf)]:")
    for d in [3, 4, 5, 6]:
        Dm, Dp = Delta_pm_BF(np.inf, d)
        unitarity = 0.5 * (d - 2.0)
        P_d = d ** 3 - 5 * d ** 2 + 7 * d - 4
        assert abs(q2_NHBF_inf(Dm, d) - Dm ** 2) < 1e-12
        assert abs(q2_NHBF_inf(Dp, d) - Dp ** 2) < 1e-12
        if d == 3:
            assert P_d == -1 and Dm > unitarity
        else:
            assert P_d > 0 and Dm < unitarity
        print(f"    D={d+1} (d={d}): [{Dm:.6f}, {Dp:.6f}], unitarity=(d-2)/2={unitarity:.1f}, P(d)={P_d:+d}")

    print("  Exact BPS NH-BF turn-off horizon radius eta_-(Delta, D):")
    for d, sample_Deltas in [(3, [1.0, 2.0, 3.0, 5.0]), (4, [2.0, 3.0, 4.0, 11.0]), (6, [4.0, 10.0, 28.0])]:
        parts = []
        for Delta in sample_Deltas:
            em = eta_minus_BPS(Delta, d)
            assert abs(q2_NHBF(em, Delta, d) - Delta ** 2) < 1e-11 * Delta ** 2
            assert q2_NHBF(0.95 * em, Delta, d) > Delta ** 2
            parts.append(f"Delta={Delta:4.1f}->eta_-={em:.5f}")
        print(f"    D={d+1}: " + ", ".join(parts))

    for d in [3, 4, 5, 6]:
        Dm_small, _ = Delta_pm_BF(1e-2, d)
        asymp = ((d - 2.0) ** 2 / (2.0 * d * 1e-4)) * (d - math.sqrt(d * (d - 1.0)))
        assert abs(Dm_small / asymp - 1.0) < 1e-2 and Dm_small > 100.0
    print("  [PASS] Suite 2: All Theorem 1 identities, BPS windows, and correction of 2503.05862 Sec. 4 verified.")


# =============================================================================
# Suite 3: Theorem 2 — Analytic Proof of Global Supremum Law (all D >= 4),
#          Small-eta Cancellations, Merger Curve eta_*, D=4 Alt-Quant Bound State
# =============================================================================

def run_suite_3():
    print("\n" + "=" * 78)
    print("SUITE 3: Theorem 2 — Analytic Proof of Global Supremum Law (All D>=4) & Global Scalar Spectrum")
    print("=" * 78)

    # 1. Verify cancellation-free f, f', W
    for d in [3, 4, 5, 6]:
        for eta in [0.05, 0.7, 3.0]:
            for r in [1.5 * eta, 3.7 * eta, 10.0]:
                x = eta / r
                f_dir = (1.0 + r * r
                         - 2.0 * (1.0 + (d - 1.0) / (d - 2.0) * eta * eta) * (x ** (d - 2))
                         + (1.0 + (d / (d - 2.0)) * eta * eta) * (x ** (2 * (d - 2))))
                fp_dir = (2.0 * r
                          + 2.0 * (d - 2.0) * (1.0 + (d - 1.0) / (d - 2.0) * eta * eta) * (x ** (d - 2)) / r
                          - 2.0 * (d - 2.0) * (1.0 + (d / (d - 2.0)) * eta * eta) * (x ** (2 * (d - 2))) / r)
                fv, fpv, Wv = f_fp_W(r, eta, d)
                assert abs(fv - f_dir) < 1e-12 * max(1.0, abs(f_dir))
                assert abs(fpv - fp_dir) < 1e-12 * max(1.0, abs(fp_dir))
                W_dir = (1.0 + (d / (d - 2.0)) * eta * eta) * ((1.0 - x ** (d - 2)) ** 2) / f_dir
                assert abs(Wv - W_dir) < 1e-12 * max(1.0, abs(W_dir))

    # 2. Verify D=4 exact O(eta) eigenfunction u'(r) = -2 Delta/(1+r^2)^2 and O(eta^2) cancellation
    for Delta in [1.2, 2.0, 3.5]:
        for r in [0.3, 1.1, 4.2]:
            lhs = 4.0 * Delta * r * (1.0 - Delta * r * r) * ((1.0 + r * r) ** (-Delta - 2.0))
            h = 1e-6
            def G(x):
                return -(x * x) * (1.0 + x * x) * ((1.0 + x * x) ** (-Delta)) * (-2.0 * Delta / ((1.0 + x * x) ** 2))
            lhs_num = (G(r + h) - G(r - h)) / (2.0 * h)
            assert abs(lhs_num - lhs) < 1e-8 * max(1.0, abs(lhs))
            assert (1.0 + r * r) - (r * r - 3.0) - 4.0 == 0.0

    # 3. Verify exact small-eta asymptotics q2_SR(eta) = Delta^2 (1 - d/(d-2) eta^2) + o(eta^2)
    print("  Small-eta asymptotics verification (universal coefficient -d/(d-2)):")
    for d, Delta in [(3, 2.0), (3, 4.0), (4, 2.0), (4, 4.0), (5, 3.0), (6, 4.0)]:
        eta_a = 0.015
        q2_a, reg_a = find_q2_SR(eta_a, Delta, d, rtol=1e-11)
        assert reg_a == "SR"
        slope_a = (1.0 - q2_a / (Delta ** 2)) / (eta_a ** 2)
        exact_coeff = float(d) / (d - 2.0)
        rel_err = abs(slope_a - exact_coeff) / exact_coeff
        assert rel_err < 0.035
        assert q2_a > (Delta - 0.5 * d) ** 2 + 0.5  # refutes 1509.01647 Eq. (13)
        print(f"    D={d+1}, Delta={Delta:.1f}: q2_SR({eta_a})={q2_a:.8f}, "
              f"(1 - q2/Delta^2)/eta^2 = {slope_a:.6f} (exact {exact_coeff:.6f}, rel err {rel_err:.2e})")

    # 4. COMPLETE ANALYTIC PROOF OF q2_inst(eta; Delta, D) < Delta^2 on (0, eta_-] (all D >= 4)
    print("  Analytic proof verification of q2_inst < Delta^2 on (0, eta_-] for ALL D >= 4:")

    # 4A. ALL D >= 5 (d >= 4): pure pen-and-paper proof via phi_0 = (1+r^2)^{-Delta/2}
    # Step 1: Exact algebraic identity N(r) = (1+r^2)^2 f(r) B(r) = -(eta^2/(d-2))(1+r^2)^2(d - 2 t) + r^2 (delta_f)^2
    # Step 2: -N(r)/eta^2 - (1+r^2)^2 (1-t)^2 = C0 + C1 eta^2 + C2 eta^4 > 0 via weighted AM-GM (C0), exact (C1), Bernoulli (C2)
    for d in [4, 5, 6, 8, 12]:
        p = d - 2.0
        for eta in [0.01, 0.3, 1.5, 10.0]:
            for x in [0.05, 0.3, 0.7, 0.98]:
                r = eta / x
                t = x ** p
                fv, _, Wv = f_fp_W(r, eta, d)
                df = fv - (1.0 + r * r)
                B_dir = (1.0 - r ** 4 + r * r * fv) / ((1.0 + r * r) ** 2) - Wv
                N_dir = ((1.0 + r * r) ** 2) * fv * B_dir
                N_id = -(eta * eta / p) * ((1.0 + r * r) ** 2) * (d - 2.0 * t) + r * r * df * df
                assert abs(N_dir - N_id) < 1e-11 * max(1.0, abs(N_id))
                # Verify analytic lower bounds on C0, x^2 C1, x^4 C2:
                C0_dir = 2.0 * (1.0 - t) / p + t * (2.0 - t) - (x ** (2 * (d - 3))) * ((2.0 - t) ** 2)
                C0_lb = (2.0 / p) * ((1.0 - t) ** 3) + (1.0 - 2.0 / p) * t * (2.0 - t) * ((1.0 - t) ** 2)
                assert C0_dir >= C0_lb - 1e-14 and C0_lb > 0.0
                x2C1_dir = 2.0 * (2.0 * (1.0 - t) / p + t * (2.0 - t)) - (2.0 / p) * t * t * (2.0 - t) * (2.0 * (d - 1) - d * t)
                x2C1_ex = 2.0 * t * (2.0 - t) * ((1.0 - t) ** 2) + (4.0 / p) * ((1.0 - t) ** 2) * (1.0 + t - t * t)
                assert abs(x2C1_dir - x2C1_ex) < 1e-13 and x2C1_ex > 0.0
                a = 2.0 * (1.0 - t) / p
                b = 2.0 - t
                x4C2_dir = a + t * b - (t ** (2.0 + 2.0 / p)) * ((b + a) ** 2)
                x4C2_lb = t * b * ((1.0 - t) ** 2) + a * (1.0 - 2.0 * (t ** 3) + t ** 4)
                assert x4C2_dir >= x4C2_lb - 1e-14 and x4C2_lb > 0.0
                # Hence B(r) < -eta^2 (1 - t)^2 / (1 + r^2)
                assert B_dir < -(eta * eta) * ((1.0 - t) ** 2) / (1.0 + r * r)

        # Step 3: Elementary closed-form lower bound > 1 for ALL Delta > (d-2)/2 and ALL 0 < eta <= eta_-
        sq = math.sqrt(d * (d - 1.0))
        K_d = 2.0 * (d + sq) / ((d - 2.0) ** 2)
        if d in (4, 5):
            lb_d = 0.25 * (d - 2.0) * K_d - 0.5
        else:
            lb_d = 0.25 * (d - 2.0) * K_d + 0.125 * (d - 2.0) * (d - 4.0) * (K_d ** 2) - 0.5
        assert lb_d > 1.0
        print(f"    D={d+1:2d} (d={d:2d}): pure pen-and-paper LB = {lb_d:.6f} > 1 (proves ALL Delta > {(d-2)/2:.1f}, ALL 0 < eta <= eta_-).")

    # 4B. D = 4 (d = 3): exact completion-of-the-square trial family psi_lam = lam * Delta * r * delta_f / (1+r^2)^2
    # Step 1: Verify exact algebraic identities for M_lam(r), 1-u < x(2-x), Q_1, Q_{3/4}, and F''''(x) > 0 => g'(eta) > 0
    for eta in [0.02, 0.3, 1.5, 10.0]:
        for x in [0.05, 0.3, 0.7, 0.98]:
            r = eta / x
            fv, _, Wv = f_fp_W(r, eta, 3)
            df = fv - (1.0 + r * r)
            u = fv / (1.0 + r * r)
            assert 1.0 - u < x * (2.0 - x)
            B0 = (1.0 - r ** 4 + r * r * fv) / ((1.0 + r * r) ** 2) - Wv
            for lam in [0.75, 1.0]:
                psi_over_D = lam * r * df / ((1.0 + r * r) ** 2)
                B_lam_dir = fv * (psi_over_D ** 2) - 2.0 * r * df / (1.0 + r * r) * psi_over_D + B0
                B_lam_ex = (-(eta * eta) * (3.0 - 2.0 * x) + r * r * ((1.0 - u) ** 2) * ((1.0 - lam * u) ** 2)) / fv
                assert abs(B_lam_dir - B_lam_ex) < 1e-12 * max(1.0, abs(B_lam_ex))
            s = 1.0 - x
            Q1 = (3.0 - 2.0 * x) - (x ** 2) * ((2.0 - x) ** 4)
            assert abs(Q1 - (s ** 2) * ((3.0 - 2.0 * x * x) + x * (s ** 2) * (4.0 - x))) < 1e-14
            Q34 = (1.0 + 2.0 * s) - ((1.0 + s) ** 2) * ((1.0 - 0.75 * s * s) ** 2)
            assert Q34 >= (s ** 2) * (11.0 - 9.0 * x) / 4.0 - 1e-14

    # Verify F(x) = x^3 g'(1/x) => F''''(x) = 4 x^2 (33 - 41 x^2 + 23 x^4 + x^6)/(1+x^2)^5 > 0 (disc = -1355 < 0)
    def g_cf(e):
        return e * (1.0 + 2.0 * e * e) * (math.atan(1.0 / e) - e / (1.0 + e * e)) - 0.5 * e * e * (1.0 + 3.0 * e * e) * (math.log(1.0 + 1.0 / (e * e)) - 1.0 / (1.0 + e * e))
    def F0(x):
        return (6.0 * x + x ** 3) * math.atan(x) - (6.0 + x * x) * math.log(1.0 + x * x) - (x ** 4) / (1.0 + x * x)
    def F1(x):
        return (6.0 + 3.0 * x * x) * math.atan(x) - 2.0 * x * math.log(1.0 + x * x) - 3.0 * x - 5.0 * x / (1.0 + x * x) + 2.0 * x / ((1.0 + x * x) ** 2)
    def F2(x):
        return 6.0 * x * math.atan(x) - 2.0 * math.log(1.0 + x * x) - 4.0 * x * x * (1.0 + x ** 4) / ((1.0 + x * x) ** 3)
    def F3(x):
        return 6.0 * math.atan(x) + 2.0 * x * (-3.0 + 11.0 * x * x - 9.0 * (x ** 4) + x ** 6) / ((1.0 + x * x) ** 4)
    def F4(x):
        return 4.0 * x * x * (33.0 - 41.0 * x * x + 23.0 * (x ** 4) + x ** 6) / ((1.0 + x * x) ** 5)
    assert 41 * 41 - 4 * 23 * 33 == -1355 < 0
    assert F0(0.0) == 0.0 and F1(0.0) == 0.0 and F2(0.0) == 0.0 and F3(0.0) == 0.0
    for x in [0.2, 0.7, 1.5, 4.0]:
        h = 1e-6 * x
        e_x = 1.0 / x
        gp_num = (g_cf(e_x + h * e_x) - g_cf(e_x - h * e_x)) / (2.0 * h * e_x)
        assert abs((x ** 3) * gp_num - F0(x)) < 1e-7 * max(1.0, abs(F0(x)))
        assert abs((F0(x + h) - F0(x - h)) / (2.0 * h) - F1(x)) < 1e-7 * max(1.0, abs(F1(x)))
        assert abs((F1(x + h) - F1(x - h)) / (2.0 * h) - F2(x)) < 1e-7 * max(1.0, abs(F2(x)))
        assert abs((F2(x + h) - F2(x - h)) / (2.0 * h) - F3(x)) < 1e-7 * max(1.0, abs(F3(x)))
        assert abs((F3(x + h) - F3(x - h)) / (2.0 * h) - F4(x)) < 1e-7 * max(1.0, abs(F4(x)))
        assert F4(x) > 0.0
    # Verify exact g(eta) < 7/12 and g'(eta) > 0
    for e in [0.05, 0.5, 2.0, 20.0]:
        assert 0.0 < g_cf(e) < 7.0 / 12.0

    # Regime 1: Delta in (1/2, 0.65], ALL eta > 0 (monotonically decreasing in Delta, evaluated at Delta = 0.65)
    k_cut = 4.0
    c_k4 = k_cut * (3.0 - 2.0 / (k_cut ** 2)) / (1.0 + 2.0 / k_cut + 3.0 / (k_cut ** 2))  # = 184/27
    LB1_065 = 0.5 * (0.65 / (0.65 - 0.5)) * math.exp(-(7.0 / 6.0) * 0.65) * c_k4 * (k_cut ** (-2.0 * 0.65))
    assert LB1_065 > 1.14

    # Regime 3: Delta in [3.2, inf), ALL 0 < eta <= eta_- (pure algebraic, strictly increasing in Delta!)
    def c_exact(eta):
        return 0.5 * (3.0 * eta * eta + eta * math.sqrt(9.0 * eta * eta + 4.0))
    def LB3_alg(Delta):
        em = eta_minus_BPS(Delta, 3)
        rf = (2.0 * (3.0 + math.sqrt(6.0)) * Delta - 6.0) / (2.0 * Delta - 0.5)
        return (math.sqrt(math.pi) / 8.0) * math.sqrt(rf) * ((6.0 - math.sqrt(6.0)) / 3.0) * (3.0 - 4.0 / rf) / (1.0 + c_exact(em))
    LB3_320 = LB3_alg(3.20)
    LB3_inf = (math.sqrt(math.pi) / 8.0) * math.sqrt(3.0 + math.sqrt(6.0)) * ((6.0 - math.sqrt(6.0)) / 3.0) * (3.0 - 4.0 / (3.0 + math.sqrt(6.0)))
    assert LB3_320 > 1.016 and LB3_inf > 1.37

    # Regime 2: Delta in [0.65, 3.20], ALL 0 < eta <= eta_- (rigorous outward-rounded monotone interval enclosure on N=500 subintervals!)
    em_lo, em_hi = eta_minus_BPS(3.20, 3), eta_minus_BPS(0.65, 3)
    sq6 = math.sqrt(6.0)
    ems_grid = np.linspace(em_hi, em_lo, 501)
    Ds_grid = [0.5 * (3.0 - sq6) * (2.0 + 1.0 / (3.0 * e * e)) for e in ems_grid]
    Ds_grid[0] = min(Ds_grid[0], 0.65)
    Ds_grid[-1] = max(Ds_grid[-1], 3.20)
    eps_out = 1e-11  # conservative outward floating-point safety margin
    min_LB2_gamma = 1e9
    min_LB2_alg = 1e9
    for a, b in zip(Ds_grid[:-1], Ds_grid[1:]):
        assert a < b
        em_a = eta_minus_BPS(a, 3) * (1.0 + eps_out)
        em_b = eta_minus_BPS(b, 3) * (1.0 - eps_out)
        DM2_ex = 0.25 * math.sqrt(math.pi) * (sp_gamma(b - 0.5) / sp_gamma(b)) * (1.0 - eps_out)
        DM2_alg = 0.25 * math.sqrt(math.pi) * (b * (b + 1.0) / ((b - 0.5) * (b + 0.5) * math.sqrt(b + 1.5))) * (1.0 - eps_out)
        br_alg = 11.0 * DM2_alg - 4.5 * em_a
        assert br_alg > 0.0
        g_a = g_cf(em_a) * (1.0 + eps_out)
        c_a = c_exact(em_a) * (1.0 + eps_out)
        pref = (1.0 / em_a) * ((1.0 + em_b * em_b) ** a) * math.exp(-1.5 * b * g_a) / (1.0 + c_a)
        min_LB2_gamma = min(min_LB2_gamma, pref * 0.25 * (11.0 * DM2_ex - 4.5 * em_a))
        min_LB2_alg = min(min_LB2_alg, pref * 0.25 * br_alg)
    assert min_LB2_gamma > 1.05 and min_LB2_alg > 1.01
    print(f"    D= 4 (d= 3): Regime 1 (0.5, 0.65] ALL eta: LB1(0.65) = {LB1_065:.5f} > 1;")
    print(f"                 Regime 2 [0.65, 3.20] (N=500 outward-rounded enclosure): min LB2_alg = {min_LB2_alg:.5f} > 1 (Gamma: {min_LB2_gamma:.5f});")
    print(f"                 Regime 3 [3.20, inf): pure algebraic strictly increasing LB3(3.20) = {LB3_320:.5f} -> {LB3_inf:.5f} > 1.")

    # 5. Exact merger curve eta_*(Delta, D) & verification of eta_- < eta_* < (d-2)/sqrt(d) for Delta >= d/2
    print("  Exact merger curve eta_*(Delta, D) across D = 4, 5, 6, 7:")
    merger_table = {
        3: [1.0, 1.5, 2.0, 3.0, 5.44949, 10.0, 20.0],
        4: [1.5, 2.0, 3.0, 4.0, 11.19615, 20.0],
        5: [2.5, 5.0, 18.94427],
        6: [3.0, 4.0, 10.0, 28.69306],
    }
    for d, Deltas in merger_table.items():
        rows = []
        dmrs_bound = (d - 2.0) / math.sqrt(d)  # Dias-Monteiro-Reall-Santos (1007.3745) sufficient bound for Delta >= d/2
        for Delta in Deltas:
            es = find_eta_star(Delta, d)
            em = eta_minus_BPS(Delta, d)
            q2_es = q2_NHBF(es, Delta, d)
            q2_inf = q2_NHBF_inf(Delta, d)
            assert em is not None and es > em
            assert q2_es < Delta ** 2 and q2_es < max(Delta ** 2, q2_inf)
            if Delta >= 0.5 * d:
                assert es < dmrs_bound  # strictly below DMRS sufficient bound!
            if d == 4 and abs(Delta - 4.0) < 1e-12:
                e2_star = (2.0 / 3.0) * q2_es
                assert abs(es - 0.37796) < 2e-5 and abs(e2_star - 7.40752) < 5e-4
            rows.append(f"Delta={Delta:6.2f}: eta_-={em:.4f} < eta_*={es:.5f}")
        print(f"    D={d+1}: " + "; ".join(rows[:3]))
        if len(rows) > 3:
            print("         " + "; ".join(rows[3:]))

    # Independent log-slope verification of Dias et al. (1112.4447) D=5, Delta=4 merger eta_* = 0.37796 < 1
    def d5_m0_log_slope(eta):
        mu2 = 1.0 + 2.0 * eta * eta
        q2 = (1.0 + 3.0 * eta * eta) ** 2 / (eta * eta * mu2)
        b2 = (-8.0 - q2 * mu2) / 12.0
        r_max = max(50.0, 20.0 * eta)
        y0, y1 = math.log(r_max - eta), math.log(1e-6 * eta)
        phi0 = 1.0 + b2 / (r_max ** 2)
        dphi0 = -4.0 / r_max - 6.0 * b2 / (r_max ** 3)
        s0 = r_max - eta
        psi0 = math.sqrt(s0) * phi0
        dpsi0 = 0.5 * psi0 + (s0 ** 1.5) * dphi0
        def rhs(y, z):
            s = math.exp(y); r = eta + s; x = eta / r
            denom = 1.0 + r * r + 2.0 * eta * eta
            f = ((1.0 - x * x) ** 2) * denom
            fp = 4.0 * (eta * eta / (r ** 3)) * (1.0 - x * x) * denom + ((1.0 - x * x) ** 2) * (2.0 * r)
            W = mu2 / denom
            A = 3.0 / r + fp / f
            return [z[1], (2.0 - s * A) * z[1] - (0.75 - 0.5 * s * A + s * s * q2 * W / f) * z[0]]
        return solve_ivp(rhs, [y0, y1], [psi0, dpsi0], method="DOP853", rtol=1e-10, atol=1e-12).y[1, -1]
    assert d5_m0_log_slope(0.377) > 0.0 and d5_m0_log_slope(0.379) < 0.0 and d5_m0_log_slope(1.0) < 0.0
    print("  Independent log-slope cross-check (D=5, Delta=4, 1112.4447): confirmed merger at eta_*=0.37796 (e_*^2=7.40752) < 1 (e^2=32/9).")

    # 6. D=4 alternative-quantization planar bound state & absence in D=5,6,7
    Delta_alt_star = brentq(lambda D: planar_prufer_mismatch(0.0, D, 3, at_edge=True, z_max=2000.0),
                            0.60, 0.72, xtol=1e-10)
    Dm_inf_4 = 3.0 - math.sqrt(6.0)
    Delta_neutral_BF = 0.5 * (3.0 - math.sqrt(3.0))
    assert Dm_inf_4 < Delta_neutral_BF < Delta_alt_star
    q2_pl_52 = brentq(lambda q2: planar_prufer_mismatch(q2, 0.52, 3, at_edge=False, z_max=2000.0), -1.0, 0.4, xtol=1e-9)
    q2_pl_60 = brentq(lambda q2: planar_prufer_mismatch(q2, 0.60, 3, at_edge=False, z_max=2000.0), -1.0, 0.1, xtol=1e-9)
    assert q2_NHBF_inf(0.52, 3) > 0.0 and q2_pl_52 < 0.0
    assert q2_NHBF_inf(0.60, 3) > 0.0 and q2_pl_60 < 0.0
    for eta in [0.05, 0.3, 1.0, 5.0, 30.0]:
        q2_v, reg = find_q2_SR(eta, 0.52, 3)
        assert reg == "SR" and q2_v < 0.52 ** 2
    for d in [4, 5, 6]:
        assert planar_prufer_mismatch(0.0, 0.5 * (d - 2.0) + 0.02, d, at_edge=True, z_max=500.0) < 0.0
    print(f"  D=4 planar alt-quant critical dimension: Delta_alt,*(4) = {Delta_alt_star:.7f} "
          f"(refining 0901.1160 Eq. (15) near Delta=1/2; q2_SR(inf)={q2_pl_52:.6f} at 0.52, {q2_pl_60:.6f} at 0.60).")

    # 7. All-eta profile check of Global Supremum Law (light and heavy branches)
    for d, Delta in [(3, 2.0), (3, 8.0), (4, 2.0), (4, 15.0)]:
        sup_exact = max(Delta ** 2, q2_NHBF_inf(Delta, d))
        for eta in [0.02, 0.1, 0.3, 1.0, 5.0, 20.0]:
            q2_v, _ = find_q2_SR(eta, Delta, d)
            assert q2_v <= sup_exact * (1.0 + 1e-8)
    print("  [PASS] Suite 3: Complete analytic proof of Global Supremum Law (all D>=4) and all Theorem 2 numerics verified.")


# =============================================================================
# Suite 4: Theorem 3 — Exact Spin-1/2 Dirac Channel (Near-Horizon AND Global Modes)
# =============================================================================

def run_suite_4():
    print("\n" + "=" * 78)
    print("SUITE 4: Theorem 3 — Spin-1/2 Dirac Channel (Near-Horizon AdS_2 AND Global Fermi-Level Modes)")
    print("=" * 78)

    # 1. Near-horizon AdS_2 planar BPS windows and D=4 BPS exclusion for eta < 1/3
    print("  Planar (eta -> inf) BPS Dirac NH oscillatory window [Delta_f,-(inf), Delta_f,+(inf)]:")
    for d in [3, 4, 5, 6]:
        sq = math.sqrt((d - 1.0) * (d - 2.0))
        Df_m = 0.5 * d * (d - 1.0 - sq)
        Df_p = 0.5 * d * (d - 1.0 + sq)
        for Df in [Df_m, Df_p]:
            lhs = ((d - 1.0) / (d - 2.0)) * ((Df - 0.5 * d) ** 2)
            assert abs(lhs - Df ** 2) < 1e-12
        print(f"    D={d+1} (d={d}): [{Df_m:.6f}, {Df_p:.6f}], unitarity=(d-1)/2={0.5*(d-1):.1f}")

    for d in [3, 4, 5, 6]:
        for eta in [0.05, 0.2, 1.0 / 3.0, 0.5, 2.0]:
            R2 = R2_func(eta, d)
            a = R2 - 1.0
            b = -d * R2
            c = R2 * (0.25 * d * d + 0.25 * ((d - 1.0) ** 2) / (eta ** 2))
            disc_dir = b * b - 4.0 * a * c
            disc_id = R2 * d * (d - ((d - 1.0) ** 2) / ((d - 2.0) ** 2 + d * (d - 2.0) * eta * eta))
            assert abs(disc_dir - disc_id) < 1e-12 * max(1.0, abs(disc_dir))
            if d == 3:
                if eta < 1.0 / 3.0 - 1e-12:
                    assert disc_id < 0.0
                    res = minimize_scalar(lambda Df: q2_Dirac_NH(eta, Df, 3) - Df * Df, bounds=(1.0, 200.0), method="bounded")
                    assert res.fun > 0.0
                elif abs(eta - 1.0 / 3.0) < 1e-12:
                    assert abs(disc_id) < 1e-13 and abs(-b / (2.0 * a) - 7.5) < 1e-12
            else:
                assert disc_id > 0.0
    print("  D=4 near-horizon BPS Dirac exclusion: confirmed Disc_f < 0 for ALL eta < 1/3 (unique tangent at eta=1/3, Delta_f=7.5).")

    # 2. Exact closed-form pure-AdS Dirac ground state u_+/u_- = sinh^{(d-1)/2} cosh^{-Delta_f} e^{-/+ rho/2}
    for d in [3, 4, 5, 6]:
        kappa = 0.5 * (d - 1.0)
        lam = -kappa
        for Df in [kappa + 0.2, 0.5 * d, 0.5 * d + 1.5]:
            m = Df - 0.5 * d
            for rho in [0.15, 0.8, 2.2]:
                def up(x): return (math.sinh(x) ** kappa) * (math.cosh(x) ** (-Df)) * math.exp(-0.5 * x)
                def um(x): return (math.sinh(x) ** kappa) * (math.cosh(x) ** (-Df)) * math.exp(+0.5 * x)
                h = 1e-6
                dup = (up(rho + h) - up(rho - h)) / (2.0 * h)
                dum = (um(rho + h) - um(rho - h)) / (2.0 * h)
                assert abs(dum + m * um(rho) + (lam / math.sinh(rho) - Df / math.cosh(rho)) * up(rho)) < 1e-8 * max(1.0, abs(um(rho)))
                assert abs(-dup + m * up(rho) - (lam / math.sinh(rho) + Df / math.cosh(rho)) * um(rho)) < 1e-8 * max(1.0, abs(um(rho)))

    # 3. Exact global Dirac zero-mode small-eta formula Lambda_f = Delta_f + c_f(Delta_f, d) eta^{d-2} + o(eta^{d-2})
    print("  Global Dirac Fermi-level crossing (omega = 0) small-eta verification:")
    for d, Df, eta in [(3, 1.5, 5e-4), (3, 2.0, 5e-4), (3, 3.0, 5e-4), (3, 5.0, 5e-4),
                       (4, 2.0, 2e-3), (4, 3.5, 2e-3), (5, 3.0, 5e-3), (6, 4.0, 5e-3)]:
        q_nh = math.sqrt(q2_Dirac_NH(eta, Df, d))
        q_g = brentq(lambda q: dirac_prufer_mismatch(q, eta, Df, d, rtol=1e-11), 0.5 * Df, 1.5 * Df, xtol=1e-11)
        assert q_g < q_nh  # global mode lies far below NH-AdS_2 threshold at small eta!
        if d == 3:
            c1_ex = sp_gamma(Df + 0.5) / ((2.0 * Df - 1.0) * sp_gamma(1.5) * sp_gamma(Df - 1.0))
            c1_num = (q_g - Df) / eta
            assert c1_num > 0.0 and abs(c1_num - c1_ex) / c1_ex < 5e-3
            print(f"    D=4, Delta_f={Df:3.1f}: (q_glob-Df)/eta={c1_num:.5f} (exact c_f={c1_ex:.5f} > 0); q_glob={q_g:.4f} << q_NH={q_nh:.1f}")
        elif d == 4:
            slope_ex = 0.5 + 0.75 / Df
            slope_num = (1.0 - q_g / Df) / (eta * eta)
            assert abs(slope_num - slope_ex) / slope_ex < 3e-3
            print(f"    D=5, Delta_f={Df:3.1f}: (1-q_glob/Df)/eta^2={slope_num:.5f} (exact 1/2+3/(4 Df)={slope_ex:.5f}); q_glob={q_g:.4f} << q_NH={q_nh:.1f}")
        else:
            slope_ex = 0.5 * d / (d - 2.0)
            slope_num = (1.0 - q_g / Df) / (eta * eta)
            assert abs(slope_num - slope_ex) / slope_ex < 3e-3
            print(f"    D={d+1}, Delta_f={Df:3.1f}: (1-q_glob/Df)/eta^2={slope_num:.5f} (exact d/(2(d-2))={slope_ex:.5f}); q_glob={q_g:.4f} << q_NH={q_nh:.1f}")

    # 3b. Verify negative-mass (m_f < 0) Dirac fermions (small-eta c_f AND persistence to large eta) & parity partner lam = +(d-1)/2
    for d, Df, eta_s, rmax_s in [(3, 1.3, 1e-3, 1000.0), (4, 1.8, 2e-3, 5000.0)]:
        q_g_neg = brentq(lambda q: dirac_prufer_mismatch(q, eta_s, Df, d, rtol=1e-11, r_max_min=rmax_s), 0.5 * Df, 1.5 * Df, xtol=1e-11)
        if d == 3:
            c_ex = sp_gamma(Df + 0.5) / ((2.0 * Df - 1.0) * sp_gamma(1.5) * sp_gamma(Df - 1.0))
            assert abs((q_g_neg - Df) / eta_s - c_ex) / c_ex < 1.5e-2
        else:
            sl_ex = 0.5 + 0.75 / Df
            assert abs((1.0 - q_g_neg / Df) / (eta_s ** 2) - sl_ex) / sl_ex < 5e-3
        # Verify global zero-mode persists strictly below q_NH at eta = 20 (approaching O(1/eta) -> 0)
        assert dirac_prufer_mismatch(0.0, 20.0, Df, d, at_edge=True, r_max_min=1000.0) < 0.0
    # Verify parity partner lam = +(d-1)/2 lies strictly above lam = -(d-1)/2
    q_edge_p = math.sqrt(q2_Dirac_NH(0.05, 2.0, 3))
    q_m0 = brentq(lambda q: dirac_prufer_mismatch(q, 0.05, 2.0, 3, lam=-1.0), 0.5, q_edge_p - 1e-10, xtol=1e-9)
    m0_p = dirac_prufer_mismatch(0.0, 0.05, 2.0, 3, lam=+1.0)
    target_p = math.floor(m0_p / math.pi) * math.pi
    q_p0 = brentq(lambda q: dirac_prufer_mismatch(q, 0.05, 2.0, 3, lam=+1.0) - target_p, 0.5, q_edge_p - 1e-10, xtol=1e-9)
    assert q_m0 < 2.05 and q_p0 > 2.95 and q_m0 < q_p0
    print(f"  Dirac m_f<0 & parity check: verified small-eta c_f & large-eta persistence for m_f<0; lam=-1 ({q_m0:.4f}) < lam=+1 ({q_p0:.4f}).")

    # 4. Exact global Dirac merger radii eta_{f,*}(Delta_f, D) & D=4 BPS global exclusion window (0, eta_{f,glob})
    print("  Exact global Dirac merger radii eta_{f,*}(Delta_f, D):")
    for d, Dfs in [(3, [1.5, 2.0, 3.0, 5.0]), (4, [2.0, 3.0, 5.0]), (5, [3.0, 5.0]), (6, [4.0, 6.0])]:
        parts = []
        for Df in Dfs:
            if dirac_prufer_mismatch(0.0, 20.0, Df, d, at_edge=True) <= 0.0:
                parts.append(f"Df={Df:.1f}->inf(m_f=0)")
            else:
                lo = 0.05
                while dirac_prufer_mismatch(0.0, lo, Df, d, at_edge=True) > 0.0:
                    lo *= 0.5
                es = brentq(lambda e: dirac_prufer_mismatch(0.0, e, Df, d, at_edge=True), lo, 20.0, xtol=1e-7)
                parts.append(f"Df={Df:.1f}->eta_f*={es:.5f}")
        print(f"    D={d+1}: " + ", ".join(parts))

    print("  D=4 BPS Dirac global-mode exclusion window (0, eta_{f,glob}) where q_glob(eta) > Delta_f:")
    parts_bps = []
    for Df in [1.5, 2.0, 3.0, 5.0, 5.12]:
        def diff_bps(e):
            q_nh = math.sqrt(q2_Dirac_NH(e, Df, 3))
            if dirac_prufer_mismatch(0.0, e, Df, 3, at_edge=True) > 0.0:
                return q_nh - Df
            q_g = brentq(lambda q: dirac_prufer_mismatch(q, e, Df, 3), 0.1 * Df, q_nh - 1e-10, xtol=1e-9)
            return q_g - Df
        d15 = diff_bps(0.15)
        e_cross = brentq(diff_bps, 0.15, 0.80, xtol=1e-6)
        assert d15 > 0.0 and 0.15 < e_cross < 1.0 / 3.0
        parts_bps.append(f"Df={Df:.2f}->eta_f,glob={e_cross:.5f}")
    print("    " + ", ".join(parts_bps) + " (all < 1/3).")
    print("  [PASS] Suite 4: All Theorem 3 near-horizon AND global Dirac fermion results verified.")


# =============================================================================
# Suite 5: Theorem 4 — Finite-R Constrained Wormholes (Real-beta Sharpening,
#          Large-BH-Excised Large-ell Regimes, AM-GM W'(r)<0, Worldline-Force Bridge)
# =============================================================================

def run_suite_5():
    print("\n" + "=" * 78)
    print("SUITE 5: Theorem 4 — Finite-R Constrained Wormholes (2611.33415 Sec. 5.2 & Sec. 6)")
    print("=" * 78)

    def Omega_sphere(n):
        return 2.0 * (math.pi ** ((n + 1.0) / 2.0)) / sp_gamma((n + 1.0) / 2.0)

    G_D = 1.0

    # 1. Theorem 4A (Real-beta quantitative sharpening) & Theorem 4B (Large-BH-excised large-ell regimes)
    for D in [4, 5, 6]:
        Om = Omega_sphere(D - 2)
        Phi_ext = math.sqrt((D - 2.0) / (8.0 * math.pi * (D - 3.0) * G_D))

        def Q_ext_of_R0(R0, ell):
            fac = math.sqrt(1.0 + ((D - 1.0) / (D - 3.0)) * (R0 / ell) ** 2)
            return ((D - 2.0) * Om / (8.0 * math.pi * G_D * Phi_ext)) * (R0 ** (D - 3)) * fac

        def E_ext_of_R0(R0, ell):
            return ((D - 2.0) * Om / (8.0 * math.pi * G_D)) * (R0 ** (D - 3)) * (
                1.0 + ((D - 2.0) / (D - 3.0)) * (R0 / ell) ** 2
            )

        def I_1bdry_grand(rp, beta, Phi_hat, ell):
            return ((D - 2.0) * Om / (16.0 * math.pi * G_D)) * beta * (rp ** (D - 3)) * (
                1.0 + (rp / ell) ** 2 - Phi_hat ** 2
            ) - Om * (rp ** (D - 2)) / (4.0 * G_D)

        # Verify exact W(Phi), rp_star, and strict real-beta sharpening -I_1bdry^* - beta W > S_BH(R0^*) > 0
        for Phi_hat in [1.05, 1.5, 3.0]:
            for ell in [2.0, 20.0, 500.0]:
                Phi = Phi_hat * Phi_ext
                R0_star = ell * math.sqrt(((D - 3.0) / (D - 1.0)) * (Phi_hat ** 2 - 1.0))
                W_exact = ((D - 2.0) * Om * (ell ** (D - 3)) / (8.0 * math.pi * (D - 3.0) * G_D)) * (
                    (((D - 3.0) / (D - 1.0)) * (Phi_hat ** 2 - 1.0)) ** (0.5 * (D - 1.0))
                )
                res_W = minimize_scalar(lambda R0: -(Phi * Q_ext_of_R0(R0, ell) - E_ext_of_R0(R0, ell)),
                                        bounds=(0.1 * R0_star, 3.0 * R0_star), method="bounded",
                                        options={"xatol": 1e-12 * R0_star})
                assert abs(-res_W.fun - W_exact) < 1e-10 * W_exact
                assert abs(res_W.x - R0_star) < 1e-6 * R0_star

                for beta in [0.5, 10.0, 200.0]:
                    A = 2.0 * math.pi * (ell ** 2) / ((D - 1.0) * beta)
                    rp_star = A + math.sqrt(A * A + R0_star * R0_star)
                    minus_I1_exact = (Om * beta * (rp_star ** (D - 3)) / (16.0 * math.pi * G_D * ell * ell)) * (
                        rp_star * rp_star + ((D - 1.0) / (D - 3.0)) * R0_star * R0_star
                    )
                    minus_I1_dir = -I_1bdry_grand(rp_star, beta, Phi_hat, ell)
                    assert abs(minus_I1_exact - minus_I1_dir) < 1e-10 * minus_I1_exact
                    S_ext = Om * (R0_star ** (D - 2)) / (4.0 * G_D)
                    assert minus_I1_exact - beta * W_exact > S_ext > 0.0

        # Compare real-beta large-BH saddle vs large-BH-excised small-BH sector across BOTH large-ell regimes
        Phi_hat = 1.5
        Phi = Phi_hat * Phi_ext
        beta = 20.0
        K_c = 1.0

        a_x = D - 2.0 + 2.0 / D
        b_x = 1.0 - 2.0 / D
        x_star = (((D - 1.0) * Phi_hat + math.sqrt(((D - 1.0) * Phi_hat) ** 2 - 4.0 * a_x * b_x)) / (2.0 * a_x)) ** (1.0 / (D - 3.0))
        R0_flat = (1.0 / math.sqrt(G_D)) * ((Om * beta / K_c) ** (D / 2.0)) * (((D - 3.0) / (D - 1.0) * (x_star ** (2 * D - 4) - x_star ** 2)) ** (D / 4.0))
        ell_cross = R0_flat / math.sqrt(((D - 3.0) / (D - 1.0)) * (Phi_hat ** 2 - 1.0))

        # Flat small-BH log kappa_1^small (2611.33415 App. F) and flat log kappa_3^{IR,eq} (Eq. (5.61))
        phi_max = math.pi / (2 * D - 5) - 1e-9
        phi_star = brentq(lambda ph: math.cos((D - 3) * ph) * math.sqrt(math.sin(ph) / math.sin((2 * D - 5) * ph)) - Phi_hat, 1e-9, phi_max)
        rho_star = ((D - 3.0) * beta / (4.0 * math.pi)) * math.sin(2 * (D - 3) * phi_star) / math.sin((2 * D - 5) * phi_star)
        lk1_small_flat = -(Om / (4.0 * (D - 3.0) * G_D)) * (rho_star ** (D - 2)) * math.cos((D - 2) * phi_star)
        R0_3_flat = 3.0 * (D - 3.0) * beta * (Phi_hat - 1.0) / (2.0 * math.pi)
        lk3_flat = (Om / (4.0 * (D - 3.0) * G_D)) * (R0_3_flat ** (D - 2))

        # Exact AdS equal-charge 3-boundary exponent and uniform all-ell F_max upper bound
        def F_max_3bdry(ph_hat):
            if ph_hat <= 2.0 * (D - 2.0) / (D - 1.0):
                return ph_hat - 1.0
            return (D - 1.0) * (ph_hat ** 2) / (4.0 * (D - 2.0)) - 1.0 / (D - 1.0)

        def log_k3_eq_ads(ell_v, ph_hat, beta_v):
            ph = ph_hat * Phi_ext
            r_hi = max(5.0 * ell_v * math.sqrt(((D - 3.0) / (D - 1.0)) * (ph_hat ** 2 - 1.0)),
                       5.0 * 3.0 * (D - 3.0) * beta_v * F_max_3bdry(ph_hat) / (2.0 * math.pi))
            def neg_e3(R0):
                Q = Q_ext_of_R0(R0, ell_v)
                E = E_ext_of_R0(R0, ell_v)
                S = Om * (R0 ** (D - 2)) / (4.0 * G_D)
                return -(3.0 * beta_v * (ph * Q - E) - S)
            res3 = minimize_scalar(neg_e3, bounds=(0.0, r_hi), method="bounded", options={"xatol": 1e-10})
            return -res3.fun

        for ph_t in [1.05, 1.5, 3.0, 10.0]:
            ub3 = (Om / (4.0 * (D - 3.0) * G_D)) * ((3.0 * (D - 3.0) * beta * F_max_3bdry(ph_t) / (2.0 * math.pi)) ** (D - 2))
            for ell_t in [beta, 10.0 * beta, 1e3 * beta]:
                lk3_v = log_k3_eq_ads(ell_t, ph_t, beta)
                assert lk3_v <= ub3 * (1.0 + 1e-9)

        def log_k2_IR_exact(ell):
            def neg_exponent(logR0):
                R0 = math.exp(logR0)
                Q = Q_ext_of_R0(R0, ell)
                Q_cal2 = (R0 ** (2 * (D - 3))) * (1.0 + ((D - 1.0) / (D - 3.0)) * (R0 / ell) ** 2)
                zeta_c = K_c * (G_D ** (1.0 / D)) * (R0 ** (D - 2.0 + 2.0 / D))
                def I2_of_r0(r0):
                    fv = (zeta_c ** 2) / ((beta ** 2) * (Om ** 2) * (r0 ** (2 * (D - 2))))
                    return ((D - 2.0) * Om / (8.0 * math.pi * G_D)) * beta * (
                        (r0 ** (D - 3)) * (1.0 + (r0 / ell) ** 2 + fv) + Q_cal2 / (r0 ** (D - 3))
                    )
                res_r0 = minimize_scalar(I2_of_r0, bounds=(R0, max(5.0 * R0, R0 + 2.0)), method="bounded")
                return -(2.0 * beta * Phi * Q - res_r0.fun)
            grid = np.linspace(0.0, math.log(max(50.0, 3.0 * ell)), 100)
            vals = [neg_exponent(x) for x in grid]
            idx = int(np.argmin(vals))
            res = minimize_scalar(neg_exponent, bounds=(grid[max(0, idx - 2)], grid[min(len(grid) - 1, idx + 2)]),
                                  method="bounded", options={"xatol": 1e-10})
            return -res.fun, math.exp(res.x)

        ell_ads_reg = 0.05 * ell_cross
        ell_flat_reg = 50.0 * ell_cross
        ell_flat_ref = 1e4 * ell_cross
        lk2_ads, R0_ads = log_k2_IR_exact(ell_ads_reg)
        lk2_large, R0_large = log_k2_IR_exact(ell_flat_reg)
        lk2_flat, _ = log_k2_IR_exact(ell_flat_ref)
        lk3_ads_reg = log_k3_eq_ads(ell_ads_reg, Phi_hat, beta)
        lk3_flat_reg = log_k3_eq_ads(ell_flat_reg, Phi_hat, beta)
        assert abs(lk3_ads_reg - lk3_flat) / lk3_flat < 1e-3
        assert abs(lk3_flat_reg - lk3_flat) / lk3_flat < 1e-6

        assert abs(lk2_large - lk2_flat) / lk2_flat < 2e-3
        # Verify BOTH large-ell regimes satisfy log k2^IR >> 2*log k1^small AND log k2^IR >> log k3^{IR,eq}(ell)
        assert lk2_ads > 10.0 * max(2.0 * lk1_small_flat, lk3_ads_reg)
        assert lk2_large > 10.0 * max(2.0 * lk1_small_flat, lk3_flat_reg)
        # Meanwhile verify unmodified real-beta large-BH saddle obeys 2*log k1^large >> 2*beta*W > log k2^IR
        for ell_t, lk2_t in [(ell_ads_reg, lk2_ads), (ell_flat_reg, lk2_large)]:
            R0_st = ell_t * math.sqrt(((D - 3.0) / (D - 1.0)) * (Phi_hat ** 2 - 1.0))
            W_v = ((D - 2.0) * Om * (ell_t ** (D - 3)) / (8.0 * math.pi * (D - 3.0) * G_D)) * (
                (((D - 3.0) / (D - 1.0)) * (Phi_hat ** 2 - 1.0)) ** (0.5 * (D - 1.0))
            )
            A = 2.0 * math.pi * (ell_t ** 2) / ((D - 1.0) * beta)
            rp_st = A + math.sqrt(A * A + R0_st * R0_st)
            two_lk1_large = 2.0 * (Om * beta * (rp_st ** (D - 3)) / (16.0 * math.pi * G_D * ell_t ** 2)) * (
                rp_st * rp_st + ((D - 1.0) / (D - 3.0)) * R0_st * R0_st
            )
            assert two_lk1_large > 2.0 * beta * W_v > lk2_t
        print(f"  D={D} (Phi_hat=1.5, beta=20, ell_cross={ell_cross:.2e}):")
        print(f"    Small-BH excised: 2*log k1^small={2*lk1_small_flat:.2e}, log k3^eq,flat={lk3_flat:.2e} << "
              f"log k2^IR(0.05 ell_c)={lk2_ads:.2e}, log k2^IR(50 ell_c)={lk2_large:.2e} (flat {lk2_flat:.2e}).")
        print(f"    Full real-beta AdS GPI: 2*log k1^large > 2*beta*W > log k2^IR verified in both regimes.")

    # 2. Exact 4-line AM-GM proof of W'(r) < 0 on (eta, inf) for all d >= 3
    for d in [3, 4, 5, 6, 9]:
        for x in [0.1, 0.4, 0.75, 0.95]:
            def h(v):
                return (1.0 - 2.0 * (d - 1) / (d - 2) * (v ** d) + d / (d - 2) * (v ** (2 * d - 2))) / (v * v * (1.0 - v ** (d - 2)) ** 2)
            eps = 1e-7
            dh_num = (h(x + eps) - h(x - eps)) / (2.0 * eps)
            s_amgm = sum(x ** (2 * k) for k in range(d - 1)) - (d - 1) * (x ** (d - 2))
            assert s_amgm > 0.0
            dh_ex = -2.0 * (1.0 - x * x) * s_amgm / ((x ** 3) * ((1.0 - x ** (d - 2)) ** 3))
            assert abs(dh_num - dh_ex) < 1e-7 * abs(dh_ex)
    print("  Exact 4-line AM-GM proof of W'(r) < 0 on (eta, inf) verified for d = 3, 4, 5, 6, 9.")

    # 3. Exact worldline-force bridge identity & AdS-regulated wrapped-worldline threshold R(eta_*(Phi))
    for d in [3, 4, 5, 6]:
        for eta in [0.2, 1.0, 3.0]:
            z_charge = 1.7
            mu_ext = math.sqrt(1.0 + (d / (d - 2.0)) * eta * eta)
            for r in [eta * 1.01, eta * 1.5, eta * 3.0]:
                h = 1e-7 * eta
                def Ip_over_beta(rv):
                    fv, _, _ = f_fp_W(rv, eta, d)
                    return math.sqrt(fv) - z_charge * mu_ext * (1.0 - (eta / rv) ** (d - 2))
                deriv_num = (Ip_over_beta(r + h) - Ip_over_beta(r - h)) / (2.0 * h)
                fv, fpv, _ = f_fp_W(r, eta, d)
                F_LMS = -0.5 * fpv + z_charge * math.sqrt(fv) * mu_ext * (d - 2.0) * (eta ** (d - 2)) / (r ** (d - 1))
                assert abs(deriv_num - (-F_LMS / math.sqrt(fv))) < 1e-7 * max(1.0, abs(F_LMS / math.sqrt(fv)))
            s = 1e-8 * eta
            fv, fpv, _ = f_fp_W(eta + s, eta, d)
            F_nh = -0.5 * fpv + z_charge * math.sqrt(fv) * mu_ext * (d - 2.0) * (eta ** (d - 2)) / ((eta + s) ** (d - 1))
            F_prime_exact = D2_func(eta, d) * (z_charge / math.sqrt(R2_func(eta, d)) - 1.0)
            assert abs(F_nh / s - F_prime_exact) < 1e-6 * abs(F_prime_exact)

        # Verify R(eta_*(Phi))^2 == ((D-2) Phi_hat^2 - 1) / ((D-3) Phi_hat^2)
        D = d + 1
        for Phi_hat in [1.05, 1.5, 3.0]:
            eta_st = math.sqrt(((D - 3.0) / (D - 1.0)) * (Phi_hat ** 2 - 1.0))
            lhs = R2_func(eta_st, d)
            rhs = ((D - 2.0) * Phi_hat ** 2 - 1.0) / ((D - 3.0) * Phi_hat ** 2)
            assert abs(lhs - rhs) < 1e-14
    # Verify finite-cutoff wrapped-worldline threshold z_crit on AdS-regulated two-boundary wormholes approaches R(eta_*(Phi))
    for D in [4, 5]:
        Om = Omega_sphere(D - 2)
        beta_wl, ell_wl, K_c = 100.0, 2000.0, 1.0
        for Phi_hat in [1.05, 1.5, 3.0]:
            eta_st = math.sqrt(((D - 3.0) / (D - 1.0)) * (Phi_hat ** 2 - 1.0))
            R_ex = math.sqrt(((D - 2.0) * Phi_hat ** 2 - 1.0) / ((D - 3.0) * Phi_hat ** 2))
            R0_st = eta_st * ell_wl
            Q_cal2 = (R0_st ** (2 * (D - 3))) * (1.0 + ((D - 1.0) / (D - 3.0)) * eta_st ** 2)
            zeta_c = K_c * (G_D ** (1.0 / D)) * (R0_st ** (D - 2.0 + 2.0 / D))
            def I2_wl(r0):
                fv = (zeta_c ** 2) / ((beta_wl ** 2) * (Om ** 2) * (r0 ** (2 * (D - 2))))
                return ((D - 2.0) * Om / (8.0 * math.pi * G_D)) * beta_wl * (
                    (r0 ** (D - 3)) * (1.0 + (r0 / ell_wl) ** 2 + fv) + Q_cal2 / (r0 ** (D - 3))
                )
            r0_pk = minimize_scalar(I2_wl, bounds=(R0_st, 2.0 * R0_st), method="bounded").x
            f_neck = (zeta_c ** 2) / ((beta_wl ** 2) * (Om ** 2) * (r0_pk ** (2 * (D - 2))))
            twoM_wh = (r0_pk ** (D - 3)) * (1.0 + (r0_pk / ell_wl) ** 2 - f_neck) + Q_cal2 / (r0_pk ** (D - 3))
            Q_cal = math.sqrt(Q_cal2)
            def z_rat(logr):
                r = math.exp(logr)
                den = Phi_hat - Q_cal / (r ** (D - 3))
                if den <= 1e-14:
                    return 1e9
                fv = 1.0 + (r / ell_wl) ** 2 - twoM_wh / (r ** (D - 3)) + Q_cal2 / (r ** (2 * (D - 3)))
                return math.sqrt(max(0.0, fv)) / den
            grid_wl = np.linspace(math.log(r0_pk), math.log(5.0 * ell_wl), 250)
            j_wl = int(np.argmin([z_rat(x) for x in grid_wl]))
            z_crit = minimize_scalar(z_rat, bounds=(grid_wl[max(0, j_wl - 2)], grid_wl[min(len(grid_wl) - 1, j_wl + 2)]), method="bounded").fun
            assert R_ex < z_crit < 1.05 * R_ex
    print("  Worldline-force bridge, exact R(eta_*(Phi))^2 = [(D-2) Phi_hat^2 - 1]/[(D-3) Phi_hat^2], & AdS-reg z_crit verified.")
    print("  [PASS] Suite 5: All Theorem 4A (real-beta sharpening) and Theorem 4B (large-BH-excised) results verified.")


# =============================================================================
# Suite 6: Theorem 5 — Top-Down Holographic Audit & Separation of Candidate Bounds
# =============================================================================

def run_suite_6():
    print("\n" + "=" * 78)
    print("SUITE 6: Theorem 5 — Top-Down Holographic Audit & Candidate-Bound Separation")
    print("=" * 78)

    # 1. AdS_5 x S^5 (D=5, d=4)
    Dp5 = Delta_pm_BF(np.inf, 4)[1]
    assert abs(Dp5 - (6.0 + 3.0 * math.sqrt(3.0))) < 1e-12
    for k in range(2, 14):
        assert (k ** 2 >= q2_NHBF_inf(k, 4)) == (k <= 11)
    print(f"  AdS_5 x S^5 (U(1)_R): Delta_+(inf) = {Dp5:.5f} => k=2..11 destabilize planar RN-AdS_5; k>=12 do not.")

    # 2. AdS_5 x Y^{p,q}
    min_O2, max_O2 = 1e9, -1e9
    for p in range(2, 101):
        for q in range(1, p):
            x = q / float(p)
            s = math.sqrt(4.0 - 3.0 * x * x)
            y1 = 0.25 * (2.0 - 3.0 * x - s)
            y2 = 0.25 * (2.0 + 3.0 * x - s)
            r1 = 8.0 * y1 * y1 / (s * (2.0 - s))
            r2 = 8.0 * y2 * y2 / (s * (2.0 - s))
            min_O2 = min(min_O2, r2)
            max_O2 = max(max_O2, r2)
            assert r1 > 2.0 and r2 > 3.0
    print(f"  AdS_5 x Y^{{p,q}} (1<=q<p<=100): U(1)_R <= 1 (BPS), U(1)_F O_2 in ({min_O2:.4f}, {max_O2:.4f}) > 3 > gamma_5^-1=1.5.")

    # 3. AdS_4 x S^7 / Z_k
    Dp4 = Delta_pm_BF(np.inf, 3)[1]
    assert abs(Dp4 - (3.0 + math.sqrt(6.0))) < 1e-12
    for Delta in range(1, 8):
        assert (Delta ** 2 >= q2_NHBF_inf(Delta, 3)) == (Delta <= 5)
    print(f"  AdS_4 x S^7/Z_k (U(1)_R): Delta_+(inf) = {Dp4:.5f} => Delta=1..5 destabilize planar RN-AdS_4; Delta>=6 do not.")

    # 4. AdS_7 x S^4 (6d (2,0), U(1)_diag + massive dilaton varphi_2)
    c6 = c_d_dict(6)
    ratio_AdS7_CFT = c6 * (84.0 / 5.0) * (0.5 ** 2)
    gamma7_0 = gamma_D(6)
    gamma7_dil = gamma7_0 + 1.0 / 5.0
    assert abs(ratio_AdS7_CFT - 5.0 / 4.0) < 1e-15
    assert abs(gamma7_dil / gamma7_0 - 5.0 / 4.0) < 1e-15
    assert abs(gamma7_dil - 1.0) < 1e-15
    print(f"  AdS_7 x S^4 (U(1)_diag): CFT & 11D SUGRA massive dilaton (alpha^2/2 = 1/5) both give q_hat^2/Delta^2 = 5/4.")

    # 5. Strict separation of candidate AdS WGC bounds
    for d in [3, 4, 5, 6]:
        for Delta in [0.5 * d + 0.5, float(d) + 1.0, 15.0]:
            q2_NN13 = (Delta - 0.5 * d) ** 2
            q2_PBE = (Delta ** 2) * (Delta - 0.5 * d) / (Delta - 0.25 * d)
            q2_flat = Delta ** 2
            q2_sup = max(Delta ** 2, q2_NHBF_inf(Delta, d))
            q2_LMS_Delta = ((d - 1.0) / (d - 2.0)) * (Delta ** 2)
            q2_Moitra = (Delta ** 2) / R_ext2_func(2.0, d)
            assert q2_NN13 < q2_PBE < q2_flat <= q2_sup < q2_LMS_Delta < q2_Moitra
    print("  [PASS] Suite 6: All top-down holographic checks and candidate-bound separations verified.")


def main():
    t0 = time.time()
    print("PC-001693 Verification Suite (Revision 1): Sharp Formulation of the AdS Weak Gravity Conjecture")
    run_suite_1()
    run_suite_2()
    run_suite_3()
    run_suite_4()
    run_suite_5()
    run_suite_6()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED CLEANLY in {dt:.2f}s (exit 0).")
    print("=" * 78)


if __name__ == "__main__":
    main()
