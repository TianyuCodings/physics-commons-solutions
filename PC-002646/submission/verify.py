#!/usr/bin/env python3
"""
Verification script for PC-002646 (Revised):
Two-scale Hall-kinetic control-volume model for asymmetric collisionless reconnection.

Dependencies: Python 3 stdlib, numpy, scipy only (no network).
Reproduces every analytical limit, closure-validity check, symmetric and asymmetric
antiparallel full-PIC benchmark comparison, sensitivity scan, and numerical table
in SOLUTION.md.
"""

import time
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.special import erf


# =============================================================================
# 1. Core Theoretical Models
# =============================================================================

def R_sym_liu2017(S):
    """Symmetric low-beta R(S) relation of Liu et al. (2017, PRL 118, 085101)."""
    return S * ((1.0 - S**2) / (1.0 + S**2))**2 * np.sqrt(1.0 - S**2)


def S_hall_closure(mime, ne_over_nstar=1.0):
    """
    Symmetric low-beta Hall-depletion slope closure of Liu et al. (2022),
    applied as a closure assumption on the weak-field side (S_1 = S_Hall):
        eps_e = (m_e / m_i)^(1/4) * (n_{*e} / n_{*i})^(1/4),
        S_Hall = sqrt((1/3) * (1 - eps_e) / (1 + eps_e)).
    """
    eps_e = (1.0 / mime)**0.25 * (ne_over_nstar)**0.25
    S_hall = np.sqrt((1.0 / 3.0) * (1.0 - eps_e) / (1.0 + eps_e))
    return S_hall, eps_e


def li_liu_meso_inflow(S, beta_tot, beta_i):
    """
    Finite-beta mesoscale inflow force balance generalizing Li & Liu (2021, ApJ 912, 152, Eqs. 5 & 7):
        (1 - Bbar^2) + [beta_tot + beta_i*(sqrt(2*beta_i) + Bbar)] * C * (1 - Bbar)
            = eps(B_mid) * S^2 * (1 + Bbar)^2,
    where Bbar = B_xi / B_0, B_mid = (1 + Bbar)/2, C = 1/(sqrt(2*beta_i) + 1),
    eps(B) = 1 + (beta_i/2) * (1/B - 1/B^2) * [1 - C*(1 - B)].

    Returns (Bbar, eps_mid, eps_m).
    """
    if S <= 1e-14:
        return 1.0, 1.0, 1.0
    if beta_tot <= 1e-14:
        Bbar = (1.0 - S**2) / (1.0 + S**2)
        return Bbar, 1.0, 1.0

    C = 1.0 / (np.sqrt(2.0 * beta_i) + 1.0)

    def eps_func(B):
        return 1.0 + 0.5 * beta_i * (1.0 / B - 1.0 / B**2) * (1.0 - C * (1.0 - B))

    def residual(Bbar):
        B_mid = 0.5 * (1.0 + Bbar)
        eps_mid = eps_func(B_mid)
        lhs = (1.0 - Bbar**2) + (beta_tot + beta_i * (np.sqrt(2.0 * beta_i) + Bbar)) * C * (1.0 - Bbar)
        rhs = eps_mid * (S**2) * (1.0 + Bbar)**2
        return lhs - rhs

    Bbar = brentq(residual, 1e-7, 1.0, xtol=1e-13, rtol=1e-13)
    return Bbar, eps_func(0.5 * (1.0 + Bbar)), eps_func(Bbar)


def solve_S2_from_Bzm(Bzm, beta2, beta_i2, S1_hint=None, is_symmetric=False):
    """
    Solve flux-matching condition B_2bar(S_2) * S_2 = B_zm (in units of B_2)
    on the ascending branch S_2 in [0, s_peak].
    """
    if is_symmetric and S1_hint is not None:
        B2bar, eps2_mid, eps2_m = li_liu_meso_inflow(S1_hint, beta2, beta_i2)
        return S1_hint, B2bar, eps2_mid, eps2_m

    def flux_fn(s):
        B2bar, _, _ = li_liu_meso_inflow(s, beta2, beta_i2)
        return B2bar * s

    res_pk = minimize_scalar(lambda s: -flux_fn(s), bounds=(1e-5, 0.96), method="bounded",
                             options={"xatol": 1e-12})
    s_pk = res_pk.x
    max_flux = -res_pk.fun
    if Bzm > max_flux + 1e-12:
        raise RuntimeError(f"Bzm={Bzm:.6f} exceeds max_flux={max_flux:.6f}")
    if Bzm >= max_flux - 1e-12:
        S2 = s_pk
    else:
        S2 = brentq(lambda s: flux_fn(s) - Bzm, 0.0, s_pk, xtol=1e-13, rtol=1e-13)
    B2bar, eps2_mid, eps2_m = li_liu_meso_inflow(S2, beta2, beta_i2)
    return S2, B2bar, eps2_mid, eps2_m


def solve_model_I(b, nu, mime=1836.0, use_ne_offset=False):
    """
    Model I (Zero-beta / Cold-Outflow Diagnostic Baseline):
    Asymmetric generalization of Liu et al. (2022) neglecting upstream pressure balance.
    """
    ne_ratio = 1.0
    for _ in range(15):
        S1, eps_e = S_hall_closure(mime, ne_ratio)
        B1bar = (1.0 - S1**2) / (1.0 + S1**2)
        B1i = b * B1bar
        Bzm = B1i * S1
        S2, B2bar, _, _ = solve_S2_from_Bzm(
            Bzm, 0.0, 0.0, S1_hint=S1, is_symmetric=(abs(b - 1.0) < 1e-12)
        )
        B2i = B2bar
        nstar_i = (nu * B2i + 1.0 * B1i) / (B1i + B2i)
        if not use_ne_offset:
            break
        n_stag = nu if (nu / B1i >= 1.0 / B2i) else 1.0
        new_ratio = n_stag / nstar_i
        if abs(new_ratio - ne_ratio) < 1e-13:
            ne_ratio = new_ratio
            break
        ne_ratio = new_ratio

    Vout = np.sqrt((B1i * B2i - Bzm**2) / nstar_i)
    Bstar = 2.0 * b / (1.0 + b)
    nstar = (nu + b) / (1.0 + b)
    Vstar = np.sqrt(b / nstar)
    R = (Bzm * Vout) / (Bstar * Vstar)

    # Verify exact closed-form identity for R^(I)
    R_closed = (0.5 * (1.0 + b) * (B1bar**1.5) * (B2bar**0.5)
                * np.sqrt(nstar / nstar_i) * S1 * np.sqrt(1.0 - b * (B1bar / B2bar) * S1**2))
    assert abs(R - R_closed) < 1e-12, f"Closed-form mismatch: {R} vs {R_closed}"

    T1 = Bzm**2 * ((1.0 / B1bar + 1.0)**2 + (1.0 + eps_e)**2 + eps_e**2)
    T2 = Bzm**2 * ((1.0 / B2bar + 1.0)**2 + (1.0 + eps_e)**2 + eps_e**2)
    T_meso1 = b**2 - B1i**2
    T_meso2 = 1.0 - B2i**2

    Vi1 = S1 * Vout
    VAi1 = B1i / np.sqrt(nu)
    MAi1 = Vi1 / VAi1

    return dict(
        b=b, nu=nu, mime=mime, eps_e=eps_e, S1=S1, S2=S2,
        theta1_deg=np.degrees(np.arctan(S1)), theta2_deg=np.degrees(np.arctan(S2)),
        Seff=0.5 * (S1 + S2), SX=np.sqrt(S1 * S2),
        B1bar=B1bar, B2bar=B2bar, Bzm=Bzm,
        Vout=Vout, Vstar=Vstar, Vout_over_Vstar=Vout / Vstar,
        R=R, T1_over_T2=T1 / T2, Tmeso1_over_Tmeso2=T_meso1 / T_meso2,
        MAi1=MAi1, dP_dep_over_Pm1=T1 / (b**2),
    )


def solve_model_II(b, nu, beta2, mime=1836.0, fi1=0.5, fi2=0.5,
                   use_ne_offset=False, S1_override=None, equal_weights=False):
    """
    Model II (Primary Asymmetric Reconnection-Rate Prediction):
    Pressure-balanced kinetic Hall control-volume model enforcing upstream total
    pressure balance beta1 = (1 + beta2)/b^2 - 1 in mesoscale inflow force balance
    and asymmetric two-population ion-Fermi exhaust momentum balance, with weak-side
    slope closure S_1 = S_Hall (or optional S1_override for geometry-sensitivity tests).
    """
    beta1 = (1.0 + beta2) / (b**2) - 1.0
    beta_i1 = fi1 * beta1
    beta_i2 = fi2 * beta2

    ne_ratio = 1.0
    for _ in range(15):
        S1_hall, eps_e = S_hall_closure(mime, ne_ratio)
        S1 = S1_hall if S1_override is None else S1_override
        B1bar, eps1_mid, eps1_m = li_liu_meso_inflow(S1, beta1, beta_i1)
        B1i = b * B1bar
        Bzm = B1i * S1
        is_sym = (abs(b - 1.0) < 1e-12 and abs(fi1 - fi2) < 1e-12)
        S2, B2bar, eps2_mid, eps2_m = solve_S2_from_Bzm(
            Bzm, beta2, beta_i2, S1_hint=S1, is_symmetric=is_sym
        )
        B2i = B2bar
        nstar_i = (nu * B2i + 1.0 * B1i) / (B1i + B2i)
        if not use_ne_offset or S1_override is not None:
            break
        n_stag = nu if (nu / B1i >= 1.0 / B2i) else 1.0
        new_ratio = n_stag / nstar_i
        if abs(new_ratio - ne_ratio) < 1e-13:
            ne_ratio = new_ratio
            break
        ne_ratio = new_ratio

    # Volume-flux mixing weights w_j = V_{in,j}/(V_{in,1}+V_{in,2}) recover exact n_{*i}
    if equal_weights:
        w1, w2 = 0.5, 0.5
    else:
        w1 = B2i / (B1i + B2i)
        w2 = B1i / (B1i + B2i)

    vth1_sq = (beta_i1 * b**2 / 2.0) / nu if beta_i1 > 1e-15 else 1e-18
    vth2_sq = (beta_i2 * 1.0 / 2.0) / 1.0 if beta_i2 > 1e-15 else 1e-18
    eps_eff = (eps1_m * B1i + eps2_m * B2i) / (B1i + B2i)
    rhs_out = 0.5 * B1i * B2i * eps_eff - 0.5 * Bzm**2

    def fermi_dP(nj, vth_sq, V):
        arg = V / np.sqrt(2.0 * vth_sq)
        return nj * (V**2 + (V**2 + vth_sq) * erf(arg)
                     + V * np.sqrt(2.0 * vth_sq / np.pi) * np.exp(-arg**2))

    def fermi_n(nj, vth_sq, V):
        return nj * (1.0 + erf(V / np.sqrt(2.0 * vth_sq)))

    def out_residual(V):
        if V <= 0.0:
            return -rhs_out
        n_m = w1 * fermi_n(nu, vth1_sq, V) + w2 * fermi_n(1.0, vth2_sq, V)
        n_0 = w1 * nu + w2 * 1.0
        n_mid = 0.5 * (n_0 + n_m)
        dP = w1 * fermi_dP(nu, vth1_sq, V) + w2 * fermi_dP(1.0, vth2_sq, V)
        return 0.5 * n_mid * V**2 + dP - rhs_out

    if rhs_out <= 0.0:
        Vout = 0.0
    else:
        V_hi = 1.0
        while out_residual(V_hi) < 0.0:
            V_hi *= 2.0
        Vout = brentq(out_residual, 0.0, V_hi, xtol=1e-13, rtol=1e-13)

    Bstar = 2.0 * b / (1.0 + b)
    nstar = (nu + b) / (1.0 + b)
    Vstar = np.sqrt(b / nstar)
    R = (Bzm * Vout) / (Bstar * Vstar)

    T1 = Bzm**2 * (eps1_mid * (1.0 / B1bar + 1.0)**2 + (1.0 + eps_e)**2 + eps_e**2)
    T2 = Bzm**2 * (eps2_mid * (1.0 / B2bar + 1.0)**2 + (1.0 + eps_e)**2 + eps_e**2)
    T_meso1 = eps1_mid * (b + B1i)**2 * S1**2
    T_meso2 = eps2_mid * (1.0 + B2i)**2 * S2**2

    Vi1 = S1 * Vout
    VAi1 = B1i / np.sqrt(nu)
    MAi1 = Vi1 / VAi1
    SX = np.sqrt(S1 * S2)

    return dict(
        b=b, nu=nu, beta2=beta2, beta1=beta1, mime=mime, eps_e=eps_e,
        S1=S1, S2=S2, theta1_deg=np.degrees(np.arctan(S1)), theta2_deg=np.degrees(np.arctan(S2)),
        Seff=0.5 * (S1 + S2), SX=SX, R_sym_SX=R_sym_liu2017(SX),
        B1bar=B1bar, B2bar=B2bar, Bzm=Bzm,
        eps1_mid=eps1_mid, eps1_m=eps1_m, eps2_mid=eps2_mid, eps2_m=eps2_m, eps_eff=eps_eff,
        Vout=Vout, Vstar=Vstar, Vout_over_Vstar=Vout / Vstar,
        R=R, T1_over_T2=T1 / T2, Tmeso1_over_Tmeso2=T_meso1 / T_meso2,
        MAi1=MAi1, dP_dep_over_Pm1=T1 / (b**2),
    )


def solve_liu2018_max(b, nu):
    """Exact numerical maximization of Liu et al. (2018, GRL 45, 3311)."""
    s_pk = np.sqrt(np.sqrt(5.0) - 2.0)

    def R_of_S1(S1):
        B1i = b * (1.0 - S1**2) / (1.0 + S1**2)
        Bzm = B1i * S1
        if abs(b - 1.0) < 1e-12:
            S2 = S1
        else:
            S2 = brentq(lambda s: s * (1.0 - s**2) / (1.0 + s**2) - Bzm, 0.0, s_pk, xtol=1e-13)
        B2i = (1.0 - S2**2) / (1.0 + S2**2)
        nstar_i = (nu * B2i + 1.0 * B1i) / (B1i + B2i)
        val = B1i * B2i - Bzm**2
        if val <= 0.0:
            return 0.0
        Vout = np.sqrt(val / nstar_i)
        Bstar = 2.0 * b / (1.0 + b)
        nstar = (nu + b) / (1.0 + b)
        Vstar = np.sqrt(b / nstar)
        return (Bzm * Vout) / (Bstar * Vstar)

    res = minimize_scalar(lambda s: -R_of_S1(s), bounds=(1e-5, 0.98), method="bounded",
                          options={"xatol": 1e-12})
    S1_opt = res.x
    R_max = -res.fun
    B1i = b * (1.0 - S1_opt**2) / (1.0 + S1_opt**2)
    Bzm = B1i * S1_opt
    S2_opt = S1_opt if abs(b - 1.0) < 1e-12 else brentq(
        lambda s: s * (1.0 - s**2) / (1.0 + s**2) - Bzm, 0.0, s_pk, xtol=1e-13
    )
    B2i = (1.0 - S2_opt**2) / (1.0 + S2_opt**2)
    nstar_i = (nu * B2i + B1i) / (B1i + B2i)
    Vout = np.sqrt((B1i * B2i - Bzm**2) / nstar_i)
    MAi1 = (S1_opt * Vout) / (B1i / np.sqrt(nu))
    return S1_opt, S2_opt, R_max, MAi1


def check_side2_selection(b, beta2, mime, fi1=0.5, fi2=0.5):
    """
    Test whether setting S_2 = S_Hall (strong-side closure) admits a physical root
    S_1 in (0, 1) satisfying flux matching b * B1bar(S_1) * S_1 = B2bar(S_2) * S_2,
    and evaluate the resulting Side-1 IDR pressure buildup fraction
    Delta P_{zz,1}^{IDR} / [(B_{xi1}^2 - B_{xe1}^2)/(2 mu_0)] = 1 - (1/3)*(S_1 / S_Hall)^2.
    """
    S_hall, _ = S_hall_closure(mime)
    beta1 = (1.0 + beta2) / (b**2) - 1.0
    B2bar, _, _ = li_liu_meso_inflow(S_hall, beta2, fi2 * beta2)
    Bzm = B2bar * S_hall

    def f1(s):
        B1bar, _, _ = li_liu_meso_inflow(s, beta1, fi1 * beta1)
        return b * B1bar * s

    res_pk = minimize_scalar(lambda s: -f1(s), bounds=(1e-5, 0.999), method="bounded",
                             options={"xatol": 1e-11})
    s_pk, f_pk = res_pk.x, -res_pk.fun
    if Bzm > f_pk:
        return None
    S1_sol = brentq(lambda s: f1(s) - Bzm, 1e-6, s_pk, xtol=1e-12)
    B1bar, _, eps1_m = li_liu_meso_inflow(S1_sol, beta1, fi1 * beta1)
    b_i = (b * B1bar) / B2bar
    frac_dP1 = 1.0 - (1.0 / 3.0) * (S1_sol / S_hall)**2
    return dict(S1=S1_sol, S2=S_hall, b_i=b_i, eps1_m=eps1_m, frac_dP1=frac_dP1)


# =============================================================================
# 2. Run Comprehensive Verification Suite
# =============================================================================

def main():
    t0 = time.perf_counter()
    print("=" * 80)
    print("VERIFICATION SUITE FOR PC-002646 (REVISED): ASYMMETRIC COLLISIONLESS RECONNECTION")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # [1] Exact Closed-Form Extrema, Firehose Cutoff & Fold Thresholds
    # -------------------------------------------------------------------------
    print("\n[1] Exact Closed-Form Extrema, Firehose Cutoff & Fold Thresholds")
    S_sym_exact = np.sqrt((np.sqrt(89.0) - 9.0) / 4.0)
    R_sym_exact = R_sym_liu2017(S_sym_exact)
    S1_l18_num, _, R_l18_sym, _ = solve_liu2018_max(1.0, 1.0)
    assert abs(1.0 - 9.0 * S_sym_exact**2 - 2.0 * S_sym_exact**4) < 1e-14
    assert abs(S_sym_exact - S1_l18_num) < 1e-8
    assert abs(R_sym_exact - R_l18_sym) < 1e-12

    S_asym_exact = np.sqrt(np.sqrt(10.0) - 3.0)
    R_asym_exact = 0.5 * S_asym_exact * ((1.0 - S_asym_exact**2) / (1.0 + S_asym_exact**2))**1.5
    S1_l18_0, _, R_l18_0, _ = solve_liu2018_max(1e-5, 1.0)
    assert abs(1.0 - 6.0 * S_asym_exact**2 - S_asym_exact**4) < 1e-14
    assert abs(S_asym_exact - S1_l18_0) < 1e-4
    assert abs(R_asym_exact - R_l18_0) < 1e-4

    s_pk_0 = np.sqrt(np.sqrt(5.0) - 2.0)
    eps_fold = (1.0 - 3.0 * s_pk_0**2) / (1.0 + 3.0 * s_pk_0**2)
    mime_fold = eps_fold**(-4)
    S1_1836, eps_1836 = S_hall_closure(1836.0)
    S1_25, eps_25 = S_hall_closure(25.0)

    def s_pk_of_beta2(b2):
        res = minimize_scalar(lambda s: -li_liu_meso_inflow(s, b2, 0.5 * b2)[0] * s,
                              bounds=(0.1, 0.9), method="bounded", options={"xatol": 1e-11})
        return res.x
    beta2_fold = brentq(lambda b2: s_pk_of_beta2(b2) - S1_1836, 0.0, 0.1, xtol=1e-9)

    S_firehose_c = np.sqrt(np.sqrt(2.0) - 1.0)
    assert 1.0 / np.sqrt(3.0) < S_firehose_c

    S1_l18_03, S2_l18_03, R_l18_03, _ = solve_liu2018_max(0.3, 10.0)
    Tmeso_ratio_L18 = 1.0 / (1.0 - S_asym_exact**2)**2

    def li_liu_sym_R(S, beta0=0.001):
        return solve_model_II(1.0, 1.0, beta0, mime=1836.0, fi1=0.5, fi2=0.5, S1_override=S)["R"]
    res_ll21 = minimize_scalar(lambda s: -li_liu_sym_R(s, 0.001), bounds=(0.05, 0.8), method="bounded")
    R_ll21_lowb_max = -res_ll21.fun

    print(f"  Liu 2017 sym exact max:    S* = {S_sym_exact:.6f} ({np.degrees(np.arctan(S_sym_exact)):.3f} deg), R_max = {R_sym_exact:.6f}")
    print(f"  Liu 2018 b->0 exact max:   S1* = {S_asym_exact:.6f} ({np.degrees(np.arctan(S_asym_exact)):.3f} deg), R_max = {R_asym_exact:.6f}, Tmeso1/Tmeso2 = {Tmeso_ratio_L18:.4f}")
    print(f"  Liu 2018 (b=0.3, nu=10):   S1* = {S1_l18_03:.4f}, S2* = {S2_l18_03:.4f}, R_max = {R_l18_03:.4f}")
    print(f"  Li & Liu 2021 low-b max:   R_max(beta0=0.001) = {R_ll21_lowb_max:.4f} at S = {res_ll21.x:.4f}")
    print(f"  Zero-beta flux peak:       s_pk = {s_pk_0:.6f}, (m_i/m_e)_fold = {mime_fold:.2f}, beta2_fold(1836) = {beta2_fold:.5f}")
    print(f"  High-beta firehose cutoff: S_c = {S_firehose_c:.6f} (2*theta_c = {2*np.degrees(np.arctan(S_firehose_c)):.2f} deg) > 1/sqrt(3) = {1/np.sqrt(3):.6f}")

    # -------------------------------------------------------------------------
    # [2] Side-2 Selection Feasibility & Weak-Side Closure Validity Audit
    # -------------------------------------------------------------------------
    print("\n[2] Side-2 Selection (S_2 = S_Hall) Feasibility Audit (Closure Assumption Bounds)")
    inv_sqrt3 = 1.0 / np.sqrt(3.0)
    print(f"  Exact algebraic bounds for S_2 = S_Hall:")
    print(f"    S_1 = S_Hall/b_i > 1              iff b_i < S_Hall = {S1_1836:.4f} (mi/me=1836) or {S1_25:.4f} (mi/me=25)")
    print(f"    Delta P_zz,1^(IDR) < 0            iff b_i < 1/sqrt(3) = {inv_sqrt3:.4f} (independent of mi/me)")
    # Demonstrate explicit feasible Side-2 roots at moderate asymmetry
    feas_cases = [
        (25.0, 0.10, 0.95), (25.0, 0.10, 0.85), (25.0, 0.10, 0.75), (25.0, 0.10, 0.70),
        (25.0, 0.10, 0.60), (25.0, 0.10, 0.3333),
        (1836.0, 0.50, 0.95), (1836.0, 0.10, 0.70),
    ]
    n_feasible_pos_dP = 0
    for mime_c, b2_c, b_c in feas_cases:
        sol = check_side2_selection(b_c, b2_c, mime_c)
        if sol is not None:
            # Verify exact sign identity: frac_dP1 > 0 iff b_i > 1/sqrt(3)
            assert (sol["frac_dP1"] > 0.0) == (sol["b_i"] > inv_sqrt3)
            if sol["frac_dP1"] > 0.0 and sol["eps1_m"] > 0.0:
                n_feasible_pos_dP += 1
            print(f"    mi/me={mime_c:6.1f}, beta2={b2_c:.2f}, b={b_c:.4f}: FEASIBLE S1={sol['S1']:.4f}<1, "
                  f"b_i={sol['b_i']:.4f}, eps1_m={sol['eps1_m']:+.4f}, dP1_IDR/dPm1={sol['frac_dP1']:+.4f}")
        else:
            print(f"    mi/me={mime_c:6.1f}, beta2={b2_c:.2f}, b={b_c:.4f}: no root S1 in (0, 1)")
    assert n_feasible_pos_dP >= 5, "Must confirm feasible Side-2 roots exist at moderate asymmetry"

    # -------------------------------------------------------------------------
    # [3] Symmetric Limits: Liu et al. (2022) & Li & Liu (2021) VPIC Benchmarks
    # -------------------------------------------------------------------------
    print("\n[3] Symmetric Limits: Liu et al. (2022) & Li & Liu (2021) VPIC (m_i/m_e=400, f_i=0.5)")
    for mime, R_pub, dP_pub in [(1836.0, 0.157, 0.25), (400.0, 0.172, 0.283), (75.0, None, None), (25.0, None, None)]:
        rI = solve_model_I(1.0, 1.0, mime=mime)
        rII = solve_model_II(1.0, 1.0, 0.0, mime=mime)
        dP_xline = 1.0 - rI["dP_dep_over_Pm1"]
        dP_liu22 = (2.0 / 3.0 + (1.0 / 3.0 - rI["S1"]**2) * rI["eps_e"]**2) * (rI["B1bar"]**2)
        assert abs(dP_xline - dP_liu22) < 1e-12
        assert abs(rII["R"] / rI["R"] - np.sqrt(2.0 / 11.0)) < 1e-10
        if R_pub is not None:
            assert abs(rI["R"] - R_pub) < 0.002
            assert abs(dP_xline - dP_pub) < 0.005
        print(f"  Sym beta=0, mi/me={mime:6.1f}: eps_e={rI['eps_e']:.4f}, S={rI['S1']:.4f} ({rI['theta1_deg']:.2f} deg), "
              f"dP_X/Pm0={dP_xline:.4f}, R_I={rI['R']:.4f}, R_II={rII['R']:.4f} (ratio=sqrt(2/11)={np.sqrt(2/11):.4f})")

    # Vector-exact Li & Liu (2021, Fig. 5d) VPIC values + min-max time-averaging bars (m_i/m_e=400, f_i=0.5)
    benchmarks_sym = [
        (0.25, 0.0823, 0.0653, 0.1054, "Li & Liu 2021 Fig. 5d"),
        (1.00, 0.0719, 0.0606, 0.0813, "Li & Liu 2021 Fig. 5d"),
        (10.0, 0.0405, 0.0369, 0.0446, "Li & Liu 2021 Fig. 5d"),
        (40.0, 0.0267, 0.0166, 0.0381, "Li & Liu 2021 Fig. 5d"),
    ]
    r_l22_b001 = solve_model_II(1.0, 1.0, 0.01, mime=400.0, fi1=0.5, fi2=0.5)
    print(f"  beta0= 0.01: R_II={r_l22_b001['R']:.4f} (matches Liu 2022 Li-Liu estimate ~0.075; Fig. 1c VPIC Ey ~0.090)")
    for beta0, R_pic, R_lo, R_hi, ref in benchmarks_sym:
        r = solve_model_II(1.0, 1.0, beta0, mime=400.0, fi1=0.5, fi2=0.5)
        rel_err = 100.0 * (r["R"] - R_pic) / R_pic
        assert R_lo <= r["R"] <= R_hi, f"R_II={r['R']} outside VPIC range [{R_lo}, {R_hi}]"
        print(f"  beta0={beta0:5.2f}: Bxi/Bx0={r['B1bar']:.4f}, eps_m={r['eps1_m']:.4f}, Vout/VA={r['Vout']:.4f}, "
              f"R_II={r['R']:.4f} vs VPIC={R_pic:.4f} [{R_lo:.4f},{R_hi:.4f}] ({rel_err:+5.1f}%)")

    S_400, _ = S_hall_closure(400.0)
    C_hbeta_400 = (np.sqrt(np.pi) / 4.0) * S_400 * (1.0 - 2.0 * S_400**2 - S_400**4) / (1.0 + S_400**2)
    C_hbeta_1836 = (np.sqrt(np.pi) / 4.0) * S1_1836 * (1.0 - 2.0 * S1_1836**2 - S1_1836**4) / (1.0 + S1_1836**2)
    r_hb_asymp = solve_model_II(1.0, 1.0, 1e6, mime=1836.0, fi1=0.5, fi2=0.5)
    R_hb_pred = C_hbeta_1836 / np.sqrt(0.5 * 1e6)
    assert abs(r_hb_asymp["R"] / R_hb_pred - 1.0) < 3e-3
    print(f"  Exact high-beta symmetric law: R_II = {C_hbeta_1836:.4f}/sqrt(beta_i0) (1836), "
          f"{C_hbeta_400:.4f}/sqrt(beta_i0) (400); at beta0=1e6 ratio={r_hb_asymp['R']/R_hb_pred:.6f}")

    # -------------------------------------------------------------------------
    # [4] Direct Comparison of Model II (Primary Prediction) vs Five Published
    #     2D Antiparallel (B_g = 0, Zero Shear Flow) Asymmetric Full-PIC Runs
    # -------------------------------------------------------------------------
    print("\n[4] Direct Benchmark: Model II Own Rate E_X/(B*V*) vs Published Zero-Guide-Field Asymmetric Full-PIC")
    # Each tuple: (name, B1, B2, n1, n2, Te1, Ti1, Te2, Ti2, mime, (val_lo, val_hi, val_mid), already_in_BV_units)
    pic_runs = [
        ("Doss16 Set n (Table II)",  1.0, 1.0, 0.6,   0.2,   2/3,  4/3,  2.0,  4.0,  25.0, (0.097,   0.100,   0.099),   False),
        ("Doss16 Set B (Table II)",  0.5, 1.5, 0.2,   0.2,   7/3,  14/3, 2/3,  4/3,  25.0, (0.054,   0.065,   0.060),   False),
        ("Aunai13 Run FC (EPS F4)",  0.5, 1.5, 1.0,   1/3,   0.25, 1.25, 0.25, 1.25, 25.0, (0.02857, 0.02990, 0.02857), False),
        ("Zenitani17 (PDF Fig 2b)",  0.5, 1.5, 1.0,   1/3,   0.25, 1.25, 0.25, 1.25, 25.0, (0.02968, 0.03097, 0.02968), False),
        ("Liang24 MA=0 (Sec 3.1)",   0.5, 1.5, 4/3,   2/3,   0.5,  1.0,  0.5,  1.0,  25.0, (0.026,   0.031,   0.026),   True),
    ]
    print("  Run                      |   b   nu  beta2  beta1  f_i  | R_PIC (range)        | R_II(E1) R_II(E2) err(E1) |  R_I   R_L18  R_I/PIC")
    print("  " + "-" * 127)
    for name, B1, B2, n1, n2, Te1, Ti1, Te2, Ti2, mime, vals, is_R in pic_runs:
        P1 = n1 * (Te1 + Ti1)
        P2 = n2 * (Te2 + Ti2)
        assert abs((P1 + 0.5 * B1**2) - (P2 + 0.5 * B2**2)) < 1e-12, f"Pressure imbalance in {name}"
        b = B1 / B2
        nu = n1 / n2
        beta1 = 2.0 * P1 / B1**2
        beta2 = 2.0 * P2 / B2**2
        assert abs(beta1 - ((1.0 + beta2) / b**2 - 1.0)) < 1e-12
        fi1 = Ti1 / (Ti1 + Te1)
        fi2 = Ti2 / (Ti2 + Te2)
        Bstar = 2.0 * B1 * B2 / (B1 + B2)
        nstar = (n1 * B2 + n2 * B1) / (B1 + B2)
        Vstar = np.sqrt(B1 * B2 / nstar)
        BV = Bstar * Vstar
        R_lo, R_hi, R_mid = vals if is_R else (vals[0] / BV, vals[1] / BV, vals[2] / BV)

        rI = solve_model_I(b, nu, mime=mime)
        rII_1 = solve_model_II(b, nu, beta2, mime=mime, fi1=fi1, fi2=fi2, use_ne_offset=False)
        rII_2 = solve_model_II(b, nu, beta2, mime=mime, fi1=fi1, fi2=fi2, use_ne_offset=True)
        _, _, R_l18, _ = solve_liu2018_max(b, nu)
        err_pct = 100.0 * (rII_1["R"] - R_mid) / R_mid
        assert abs(rII_1["R"] - R_mid) < abs(rI["R"] - R_mid), f"Model II must beat Model I on {name}"
        print(f"  {name:24s} | {b:5.3f} {nu:4.1f} {beta2:5.3f} {beta1:6.2f} {fi1:4.2f} | "
              f"{R_mid:.4f} ({R_lo:.3f}-{R_hi:.3f}) |  {rII_1['R']:.4f}   {rII_2['R']:.4f}  {err_pct:+6.1f}% | "
              f"{rI['R']:.4f} {R_l18:.4f}  {rI['R']/R_mid:5.2f}x")

    # Liang 2024 geometry-decoupling diagnostic: measured IDR delta/L = 0.10
    S1_liang_obs = brentq(
        lambda s: solve_model_II(1/3, 2.0, 8/9, mime=25.0, fi1=2/3, fi2=2/3, S1_override=s)["Seff"] - 0.10,
        0.05, 0.30, xtol=1e-12
    )
    r_liang_obs = solve_model_II(1/3, 2.0, 8/9, mime=25.0, fi1=2/3, fi2=2/3, S1_override=S1_liang_obs)
    r_liang_hall = solve_model_II(1/3, 2.0, 8/9, mime=25.0, fi1=2/3, fi2=2/3)
    print(f"  Liang24 geometry check: Model II S_eff={r_liang_hall['Seff']:.4f} -> R={r_liang_hall['R']:.4f} ({100*(r_liang_hall['R']-0.026)/0.026:+.1f}%); "
          f"at measured delta/L=0.10 (S1={S1_liang_obs:.4f}, S2={r_liang_obs['S2']:.4f}) -> R={r_liang_obs['R']:.4f} "
          f"({100*(r_liang_obs['R']-0.026)/0.026:+.1f}% vs PIC 0.026)")

    # Secondary higher-mass-ratio cross-check: Hesse et al. (2021, arXiv:2007.03379, mi/me=100, Bg=0)
    B1_h, B2_h = 5.0 / 6.0, 7.0 / 6.0
    P2_h = 0.1
    P1_h = P2_h + 0.5 * (B2_h**2 - B1_h**2)
    n2_h, n1_h = 0.5 * P2_h, 2.0 * P1_h
    b_h, nu_h = B1_h / B2_h, n1_h / n2_h
    beta2_h = 2.0 * P2_h / B2_h**2
    Bstar_h = 2.0 * B1_h * B2_h / (B1_h + B2_h)
    nstar_h = (n1_h * B2_h + n2_h * B1_h) / (B1_h + B2_h)
    BV_h = Bstar_h * np.sqrt(B1_h * B2_h / nstar_h)
    rI_h = solve_model_I(b_h, nu_h, mime=100.0)
    rII_h1 = solve_model_II(b_h, nu_h, beta2_h, mime=100.0, fi1=5/6, fi2=5/6, use_ne_offset=False)
    rII_h2 = solve_model_II(b_h, nu_h, beta2_h, mime=100.0, fi1=5/6, fi2=5/6, use_ne_offset=True)
    print(f"  Secondary cross-check Hesse21 (mi/me=100, Bg=0, b=5/7, nu=52/3, beta2={beta2_h:.4f}, beta1={rII_h1['beta1']:.3f}): "
          f"R_II={rII_h1['R']:.4f}/{rII_h2['R']:.4f} (Ey={rII_h1['R']*BV_h:.4f}) vs R_I={rI_h['R']:.4f} (Ey={rI_h['R']*BV_h:.4f}); "
          f"raster Fig. 4b Ey~0.10-0.12 (R~0.08-0.09)")

    # Guide-field exclusion diagnostic: Aunai13 Run FG (Bgf=1) & Genestreti20 Run 2 (BM=-B1)
    BV_aunai = 0.75 * np.sqrt(0.75 / (5.0 / 6.0))
    R_fc_plat, R_fc_peak = 0.02857 / BV_aunai, 0.02990 / BV_aunai
    R_fg_plat, R_fg_peak = 0.04977 / BV_aunai, 0.05179 / BV_aunai
    assert (R_fg_plat / R_fc_plat - 1.0) > 0.70
    assert (R_fg_peak / R_fc_peak - 1.0) > 0.70
    assert abs(r_liang_obs["R"] - 0.0209) < 5e-4
    print(f"  Guide-field contrast Aunai13 FC (Bg=0) -> FG (Bg=1): plateau R={R_fc_plat:.4f} -> {R_fg_plat:.4f} "
          f"({100*(R_fg_plat/R_fc_plat-1):+.1f}%), peak R={R_fc_peak:.4f} -> {R_fg_peak:.4f} ({100*(R_fg_peak/R_fc_peak-1):+.1f}%)")
    rII_run2 = solve_model_II(1.0 / 3.0, 3.0, 4.0 / 9.0, mime=75.0, fi1=5/6, fi2=5/6)
    print(f"  EXCLUDED guide-field Run 2 (Genestreti20, BM=-B1, mi/me=75): Model II own R={rII_run2['R']:.4f} "
          f"!= proxy R_sym(S_X)={rII_run2['R_sym_SX']:.4f} (not used for validation)")

    # -------------------------------------------------------------------------
    # [5] Asymmetric Magnetopause Sweep (m_i/m_e = 1836), Sensitivity & Asymptotics
    # -------------------------------------------------------------------------
    print("\n[5] Theoretical Sweep at m_i/m_e=1836 (nu=10, beta2=0.1, f_i=0.5; Untested in PIC)")
    print("    b    beta1  |  R_L18   R_I    R_II  | B1i/B1  S2     S_eff   S_X  | T1/T2(I) T1/T2(II) | M_Ai1(I) M_Ai1(II)")
    b_list = [1.00, 0.70, 0.50, 0.40, 0.30, 0.20, 0.15, 0.10, 0.05, 0.01]
    R_II_mp = []
    for b in b_list:
        _, _, R_l18, _ = solve_liu2018_max(b, 10.0)
        rI = solve_model_I(b, 10.0, mime=1836.0)
        rII = solve_model_II(b, 10.0, 0.1, mime=1836.0)
        if b >= 0.30:
            R_II_mp.append(rII["R"])
        print(f"  {b:5.2f} {rII['beta1']:7.2f} | {R_l18:.4f} {rI['R']:.4f} {rII['R']:.4f} | "
              f"{rII['B1bar']:.4f} {rII['S2']:.4f} {rII['Seff']:.4f} {rII['SX']:.4f} | "
              f" {rI['T1_over_T2']:.3f}     {rII['T1_over_T2']:.3f}   |  {rI['MAi1']:6.3f}    {rII['MAi1']:.3f}")

    # Sensitivity to f_i across b in [0.3, 1.0] and to equal vs volume-flux mixing weights
    for fi_val in [0.5, 2.0 / 3.0, 5.0 / 6.0]:
        vals_fi = [solve_model_II(b, 10.0, 0.1, mime=1836.0, fi1=fi_val, fi2=fi_val)["R"] for b in [1.0, 0.7, 0.5, 0.4, 0.3]]
        m_fi = np.mean(vals_fi)
        sp_fi = (max(vals_fi) - min(vals_fi)) / (2.0 * m_fi)
        print(f"  Sensitivity f_i={fi_val:.3f} (b in [0.3,1.0]): mean R_II={m_fi:.4f} +/- {100*sp_fi:.1f}%")
    r_eq = solve_model_II(0.3, 10.0, 0.1, mime=1836.0, equal_weights=True)["R"]
    r_vol = solve_model_II(0.3, 10.0, 0.1, mime=1836.0, equal_weights=False)["R"]
    print(f"  Mixing-weight sensitivity (b=0.3, nu=10, beta2=0.1): volume-flux R={r_vol:.4f} vs equal-weight R={r_eq:.4f} ({100*(r_eq/r_vol-1):+.1f}%)")

    # Exact asymptotic laws
    C_b0_II = (np.sqrt(np.pi) / 8.0) * S1_1836 / np.sqrt(0.5 * 1.0)
    r_b0_II = solve_model_II(1e-4, 10.0, 0.0, mime=1836.0, fi1=0.5, fi2=0.5)
    R_b0_II_asymp = C_b0_II * np.sqrt(1e-4)
    assert abs(r_b0_II["R"] / R_b0_II_asymp - 1.0) < 5e-3

    R_b0_I_dense = 0.5 * S1_1836 * ((1.0 - S1_1836**2) / (1.0 + S1_1836**2))**1.5
    R_b0_I_tenuous = 0.5 * S1_1836 * ((1.0 - S1_1836**2) / (1.0 + S1_1836**2))
    r_b0_I_d = solve_model_I(1e-5, 10.0, mime=1836.0)
    r_b0_I_t = solve_model_I(1e-3, 1e-8, mime=1836.0)
    assert abs(r_b0_I_d["R"] - R_b0_I_dense) < 1e-4
    assert abs(r_b0_I_t["R"] - R_b0_I_tenuous) < 1e-3

    r_nu1 = solve_model_II(1.0, 1.0, 1e3, mime=1836.0)
    r_nu100 = solve_model_II(1.0, 100.0, 1e3, mime=1836.0)
    r_nu1e5 = solve_model_II(1.0, 1e5, 1e3, mime=1836.0)
    enh_100_pred = np.sqrt(2.0 * 101.0) / (np.sqrt(100.0) + 1.0)
    enh_100_num = r_nu100["R"] / r_nu1["R"]
    enh_inf_num = r_nu1e5["R"] / r_nu1["R"]
    assert abs(enh_100_num - enh_100_pred) < 5e-3
    assert abs(enh_inf_num - np.sqrt(2.0)) < 1e-2

    print(f"  Asymptotics (mi/me=1836): Model I b->0 (nu>>b)={R_b0_I_dense:.5f}, (nu<<b)={R_b0_I_tenuous:.5f}")
    print(f"  Model II b->0 (nu>>b, f_i1=0.5): R_II = {C_b0_II:.5f}*sqrt(b/(1+beta2)) "
          f"(at b=1e-4, beta2=0: num={r_b0_II['R']:.6f}, asymp={R_b0_II_asymp:.6f})")
    print(f"  High-beta density asymmetry (b=1, beta=1e3): nu=100 ratio={enh_100_num:.4f} "
          f"(exact={enh_100_pred:.4f}), nu=1e5={enh_inf_num:.4f} (limit sqrt(2)={np.sqrt(2):.4f})")

    # -------------------------------------------------------------------------
    # [6] Inflow Mach Check, Tension Residual, Mass-Ratio & Density Sweeps
    # -------------------------------------------------------------------------
    print("\n[6] Inflow Alfvén Mach Check, Tension Balance Residual & Parameter Scaling")
    M_asymp_f05 = (np.sqrt(np.pi) / (4.0 * np.sqrt(0.5))) * S1_1836
    max_M_II, max_M_I = 0.0, 0.0
    min_T_II, max_T_II = 1e9, 0.0
    max_T_I, max_Tmeso_I = 0.0, 0.0
    for b in np.geomspace(1e-3, 1.0, 25):
        for nu in np.geomspace(1e-2, 1e2, 25):
            rII = solve_model_II(b, nu, 0.05, mime=1836.0, fi1=0.5, fi2=0.5)
            rI = solve_model_I(b, nu, mime=1836.0)
            max_M_II = max(max_M_II, rII["MAi1"])
            max_M_I = max(max_M_I, rI["MAi1"])
            min_T_II = min(min_T_II, rII["T1_over_T2"])
            max_T_II = max(max_T_II, rII["T1_over_T2"])
            max_T_I = max(max_T_I, rI["T1_over_T2"])
            max_Tmeso_I = max(max_Tmeso_I, rI["Tmeso1_over_Tmeso2"])

    b_sonic_I = brentq(lambda bb: solve_model_I(bb, 10.0, mime=1836.0)["MAi1"] - 1.0, 0.05, 0.95, xtol=1e-10)
    b_sonic_L18 = brentq(lambda bb: solve_liu2018_max(bb, 10.0)[3] - 1.0, 0.05, 0.95, xtol=1e-10)

    res_pk_R = minimize_scalar(lambda bb: -solve_model_II(bb, 10.0, 0.1, mime=1836.0)["R"],
                               bounds=(0.2, 0.95), method="bounded", options={"xatol": 1e-8})
    b_peak_R = res_pk_R.x
    R_peak_mp = -res_pk_R.fun
    b_half = brentq(lambda bb: solve_model_II(bb, 10.0, 0.1, mime=1836.0)["R"] - 0.5 * R_peak_mp,
                    1e-3, b_peak_R, xtol=1e-10)

    r_b0_dep = solve_model_II(1e-4, 10.0, 0.1, mime=1836.0)
    dP_dep_asymp = S1_1836**2 * (4.0 / (1.0 + S1_1836**2) + (1.0 + eps_1836)**2 + eps_1836**2)
    assert abs(r_b0_dep["dP_dep_over_Pm1"] - dP_dep_asymp) < 2e-3
    assert max_M_II < M_asymp_f05 + 1e-3 < 0.32
    assert max_M_I > 15.0
    assert 0.84 < min_T_II and max_T_II < 1.08

    print(f"  Grid check (b in [1e-3,1], nu in [1e-2,1e2], beta2=0.05, f_i=0.5, mi/me=1836):")
    print(f"    Model II max M_Ai1 = {max_M_II:.4f} <= b->0 estimate {M_asymp_f05:.4f} (scales as f_i1^(-1/2))")
    print(f"    Model I  max M_Ai1 = {max_M_I:.2f}; super-Alfvenic threshold (nu=10): b_sonic(Model I)={b_sonic_I:.4f}, b_sonic(Liu18)={b_sonic_L18:.4f}")
    print(f"    Tension ratio T1/T2: Model I up to {max_T_I:.3f} (meso {max_Tmeso_I:.3f}) vs Model II in [{min_T_II:.3f}, {max_T_II:.3f}]")
    print(f"    Model II (nu=10, beta2=0.1, f_i=0.5): peak R={R_peak_mp:.4f} at b={b_peak_R:.3f}, 50% crossover at b_1/2={b_half:.4f}")
    print(f"    High-beta1 closure depletion (b->0): Delta P_dep/(B1^2/2mu0) = {r_b0_dep['dP_dep_over_Pm1']:.4f} (asymp {dP_dep_asymp:.4f})")

    # Birn et al. (2010) compressible factor r = kappa*(1+b)/(lam1 + lam2*b) for gamma=5/3 (kappa=5/2)
    kappa = 2.5
    birn_rows = []
    for b_val in [1.0, 0.5, 0.3, 0.1, 0.01]:
        b2 = 0.1
        b1 = (1.0 + b2) / b_val**2 - 1.0
        lam1 = (1.0 + kappa * b1) / (1.0 + b1)
        lam2 = (1.0 + kappa * b2) / (1.0 + b2)
        birn_rows.append((b_val, kappa * (1.0 + b_val) / (lam1 + lam2 * b_val)))
    print("    Birn et al. (2010) compressible factor r (gamma=5/3, beta2=0.1): "
          + ", ".join(f"b={bv:.2f}->r={rv:.3f}" for bv, rv in birn_rows))

    print("  Mass-ratio scaling (b=0.3, nu=3, beta2=0.1, f_i=0.5):")
    for mime in [25.0, 75.0, 100.0, 400.0, 1836.0]:
        rI = solve_model_I(0.3, 3.0, mime=mime)
        rII = solve_model_II(0.3, 3.0, 0.1, mime=mime)
        print(f"    mi/me={mime:6.1f}: eps_e={rII['eps_e']:.4f}, S1={rII['S1']:.4f}, S2={rII['S2']:.4f}, R_I={rI['R']:.4f}, R_II={rII['R']:.4f}")

    print("  Density sweep at b=0.3, beta2=0.1, mi/me=1836, f_i=0.5 (E1 vs E2):")
    for nu in [0.01, 0.1, 0.3, 1.0, 3.0, 10.0, 50.0]:
        rII_1 = solve_model_II(0.3, nu, 0.1, mime=1836.0, use_ne_offset=False)
        rII_2 = solve_model_II(0.3, nu, 0.1, mime=1836.0, use_ne_offset=True)
        print(f"    nu={nu:5.2f}: R_II(E1)={rII_1['R']:.4f}, R_II(E2)={rII_2['R']:.4f}, Vout/V*={rII_1['Vout_over_Vstar']:.4f}, M_Ai1={rII_1['MAi1']:.4f}")

    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 80)


if __name__ == "__main__":
    main()
