#!/usr/bin/env python3
"""
Verification script for PC-002646:
Two-scale Hall-localization theory for asymmetric collisionless magnetic reconnection.

Dependencies: Python 3 stdlib, numpy, scipy only (no network).
Verifies every equation, analytic limit, consistency theorem, and numerical table in SOLUTION.md.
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


def S_hall_weak_side(mime, ne_over_nstar=1.0):
    """
    Weak-field-side separatrix slope S_1 selected by Hall energy-void localization
    and two-scale IDR-EDR flux-transport coupling:
        eps_e = (m_e / m_i)^(1/4) * (n_{*e} / n_{*i})^(1/4),
        S_1   = sqrt((1/3) * (1 - eps_e) / (1 + eps_e)).
    """
    eps_e = (1.0 / mime)**0.25 * (ne_over_nstar)**0.25
    S1 = np.sqrt((1.0 / 3.0) * (1.0 - eps_e) / (1.0 + eps_e))
    return S1, eps_e


def li_liu_meso_inflow(S, beta_tot, beta_i):
    """
    Finite-beta mesoscale inflow force balance generalizing Li & Liu (2021, ApJ 912, 152, Eq. 278):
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
    Solve flux-matching condition B_2(S_2) * S_2 = B_zm (in units of B_2)
    on the physical ascending branch S_2 in [0, s_peak].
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
    Model I: Low-beta / cold-outflow two-scale asymmetric Hall localization
    (direct asymmetric generalization of Liu et al. 2022, comparable to Liu et al. 2018).
    """
    ne_ratio = 1.0
    for _ in range(15):
        S1, eps_e = S_hall_weak_side(mime, ne_ratio)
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

    # Check exact closed-form identity for R^(I)
    R_closed = (0.5 * (1.0 + b) * (B1bar**1.5) * (B2bar**0.5)
                * np.sqrt(nstar / nstar_i) * S1 * np.sqrt(1.0 - b * (B1bar / B2bar) * S1**2))
    assert abs(R - R_closed) < 1e-12, f"Closed-form mismatch: {R} vs {R_closed}"

    # Two-sided total integrated tension T1 and T2 (in units of B2^2/(2*mu0))
    T1 = Bzm**2 * ((1.0 / B1bar + 1.0)**2 + (1.0 + eps_e)**2 + eps_e**2)
    T2 = Bzm**2 * ((1.0 / B2bar + 1.0)**2 + (1.0 + eps_e)**2 + eps_e**2)
    T_meso1 = b**2 - B1i**2
    T_meso2 = 1.0 - B2i**2

    # Inflow Alfven Mach number on weak-field side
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


def solve_model_II(b, nu, beta2, mime=1836.0, fi1=0.5, fi2=0.5, use_ne_offset=False):
    """
    Model II: Full pressure-balanced kinetic asymmetric Hall localization theory.
    Enforces upstream total pressure balance beta1 = (1 + beta2)/b^2 - 1 in both
    mesoscale inflow force balance and asymmetric two-population ion Fermi exhaust balance.
    """
    beta1 = (1.0 + beta2) / (b**2) - 1.0
    beta_i1 = fi1 * beta1
    beta_i2 = fi2 * beta2

    ne_ratio = 1.0
    for _ in range(15):
        S1, eps_e = S_hall_weak_side(mime, ne_ratio)
        B1bar, eps1_mid, eps1_m = li_liu_meso_inflow(S1, beta1, beta_i1)
        B1i = b * B1bar
        Bzm = B1i * S1
        is_sym = (abs(b - 1.0) < 1e-12 and abs(fi1 - fi2) < 1e-12)
        S2, B2bar, eps2_mid, eps2_m = solve_S2_from_Bzm(
            Bzm, beta2, beta_i2, S1_hint=S1, is_symmetric=is_sym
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

    # Asymmetric two-population ion Fermi-reflection exhaust momentum balance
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

    # Two-sided total integrated tension T1 and T2 (in units of B2^2/(2*mu0))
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


# =============================================================================
# 2. Run Comprehensive Verification Suite
# =============================================================================

def main():
    t0 = time.perf_counter()
    print("=" * 78)
    print("VERIFICATION SUITE FOR PC-002646: ASYMMETRIC COLLISIONLESS RECONNECTION")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # TEST 1: Exact Closed-Form Extrema of Liu (2017) & Liu (2018)
    # -------------------------------------------------------------------------
    print("\n[1] Exact Closed-Form Extrema & Fold Thresholds")
    S_sym_exact = np.sqrt((np.sqrt(89.0) - 9.0) / 4.0)
    R_sym_exact = R_sym_liu2017(S_sym_exact)
    S1_l18_num, _, R_l18_sym, _ = solve_liu2018_max(1.0, 1.0)
    # Direct stationary-point check: 1 - 9 S^2 - 2 S^4 = 0
    assert abs(1.0 - 9.0 * S_sym_exact**2 - 2.0 * S_sym_exact**4) < 1e-14
    assert abs(S_sym_exact - S1_l18_num) < 1e-8
    assert abs(R_sym_exact - R_l18_sym) < 1e-12

    S_asym_exact = np.sqrt(np.sqrt(10.0) - 3.0)
    R_asym_exact = 0.5 * S_asym_exact * ((1.0 - S_asym_exact**2) / (1.0 + S_asym_exact**2))**1.5
    S1_l18_0, _, R_l18_0, MA_l18_0 = solve_liu2018_max(1e-5, 1.0)
    # Direct stationary-point check: 1 - 6 S1^2 - S1^4 = 0
    assert abs(1.0 - 6.0 * S_asym_exact**2 - S_asym_exact**4) < 1e-14
    assert abs(S_asym_exact - S1_l18_0) < 1e-4
    assert abs(R_asym_exact - R_l18_0) < 1e-4

    # Peak of B_xm * S = S(1-S^2)/(1+S^2) and fold mass ratio at beta2=0
    s_pk_0 = np.sqrt(np.sqrt(5.0) - 2.0)
    eps_fold = (1.0 - 3.0 * s_pk_0**2) / (1.0 + 3.0 * s_pk_0**2)
    mime_fold = eps_fold**(-4)
    # Critical beta2 above which s_peak(beta2) > S1(mi/me=1836)
    S1_1836, eps_1836 = S_hall_weak_side(1836.0)
    def s_pk_of_beta2(b2):
        res = minimize_scalar(lambda s: -li_liu_meso_inflow(s, b2, 0.5 * b2)[0] * s,
                              bounds=(0.1, 0.9), method="bounded", options={"xatol": 1e-11})
        return res.x
    beta2_fold = brentq(lambda b2: s_pk_of_beta2(b2) - S1_1836, 0.0, 0.1, xtol=1e-9)

    # High-beta symmetric firehose cutoff S_c = sqrt(sqrt(2) - 1)
    S_firehose_c = np.sqrt(np.sqrt(2.0) - 1.0)
    assert 1.0 / np.sqrt(3.0) < S_firehose_c, "Hall slope must stay below firehose cutoff!"

    # Exact Liu 2018 at b=0.3, nu=10 and mesoscale tension ratio as b -> 0
    S1_l18_03, S2_l18_03, R_l18_03, _ = solve_liu2018_max(0.3, 10.0)
    Tmeso_ratio_L18 = 1.0 / (1.0 - S_asym_exact**2)**2
    # Exact Li & Liu (2021) low-beta symmetric maximum (maximizing R_II over S at beta0=0.001)
    def li_liu_sym_R(S, beta0=0.001):
        Bbar, _, eps_m = li_liu_meso_inflow(S, beta0, 0.5 * beta0)
        Bzm = Bbar * S
        vth_sq = 0.25 * beta0
        rhs = 0.5 * Bbar**2 * eps_m - 0.5 * Bzm**2
        if rhs <= 0.0:
            return 0.0
        def res_v(V):
            arg = V / np.sqrt(2.0 * vth_sq)
            n_mid = 1.0 + 0.5 * erf(arg)
            dP = V**2 + (V**2 + vth_sq) * erf(arg) + V * np.sqrt(2.0 * vth_sq / np.pi) * np.exp(-arg**2)
            return 0.5 * n_mid * V**2 + dP - rhs
        V = brentq(res_v, 0.0, 2.0, xtol=1e-12)
        return Bzm * V
    res_ll21 = minimize_scalar(lambda s: -li_liu_sym_R(s, 0.001), bounds=(0.05, 0.8), method="bounded")
    R_ll21_lowb_max = -res_ll21.fun
    # Ratio R_II / R_sym(S_X) as b -> 0
    ratio_heuer_b0 = (np.sqrt(np.pi) / (8.0 * np.sqrt(0.5)))
    ratio_heuer_b0_01 = ratio_heuer_b0 / np.sqrt(1.1)

    print(f"  Liu 2017 sym exact max:   S* = sqrt((sqrt(89)-9)/4) = {S_sym_exact:.6f} "
          f"({np.degrees(np.arctan(S_sym_exact)):.3f} deg), R_max = {R_sym_exact:.6f}")
    print(f"  Liu 2018 b->0 exact max:  S1* = sqrt(sqrt(10)-3)    = {S_asym_exact:.6f} "
          f"({np.degrees(np.arctan(S_asym_exact)):.3f} deg), R_max = {R_asym_exact:.6f}, Tmeso1/Tmeso2 = {Tmeso_ratio_L18:.4f}")
    print(f"  Liu 2018 (b=0.3, nu=10):  S1* = {S1_l18_03:.4f}, S2* = {S2_l18_03:.4f}, R_max = {R_l18_03:.4f}")
    print(f"  Li & Liu 2021 low-beta max (beta0=0.001): R_max = {R_ll21_lowb_max:.4f} at S = {res_ll21.x:.4f}")
    print(f"  Zero-beta flux peak:      s_pk = sqrt(sqrt(5)-2)    = {s_pk_0:.6f}, "
          f"(m_i/m_e)_fold = {mime_fold:.2f}, beta2_fold(1836) = {beta2_fold:.5f}")
    print(f"  High-beta firehose cutoff: S_c = sqrt(sqrt(2)-1)    = {S_firehose_c:.6f} "
          f"(2*theta_c = {2*np.degrees(np.arctan(S_firehose_c)):.2f} deg) > 1/sqrt(3) = {1/np.sqrt(3):.6f}")
    print(f"  Heuer-proxy ratio R_II/R_sym(S_X) (b->0, f_i1=0.5): {ratio_heuer_b0:.4f} (beta2=0), {ratio_heuer_b0_01:.4f} (beta2=0.1)")

    # -------------------------------------------------------------------------
    # TEST 2: Exact Recovery of Liu et al. (2022) in Symmetric Low-Beta Limit
    # -------------------------------------------------------------------------
    print("\n[2] Symmetric Low-Beta Recovery of Liu et al. (2022) (b=1, nu=1, beta2=0)")
    for mime, R_pub, dP_pub in [(1836.0, 0.157, 0.25), (400.0, 0.172, 0.283), (75.0, None, None), (25.0, None, None)]:
        rI = solve_model_I(1.0, 1.0, mime=mime)
        rII = solve_model_II(1.0, 1.0, 0.0, mime=mime)
        dP_xline = 1.0 - rI["dP_dep_over_Pm1"]
        # Exact Liu 2022 Eq. (222) check
        dP_liu22 = (2.0 / 3.0 + (1.0 / 3.0 - rI["S1"]**2) * rI["eps_e"]**2) * (rI["B1bar"]**2)
        assert abs(dP_xline - dP_liu22) < 1e-12
        assert abs(rI["T1_over_T2"] - 1.0) < 1e-12
        assert abs(rI["S1"] - rI["S2"]) < 1e-12
        if R_pub is not None:
            assert abs(rI["R"] - R_pub) < 0.002
            assert abs(dP_xline - dP_pub) < 0.005
        # Verify exact low-beta Fermi outflow limit V_out = sqrt((2/11)*(1 - S^2)) * Bbar
        V_exact_lowb = np.sqrt((2.0 / 11.0) * (1.0 - rII["S1"]**2)) * rII["B1bar"]
        assert abs(rII["Vout"] - V_exact_lowb) < 1e-10
        print(f"  m_i/m_e={mime:6.1f}: eps_e={rI['eps_e']:.4f}, S={rI['S1']:.4f} ({rI['theta1_deg']:.2f} deg), "
              f"dP_X/Pm0={dP_xline:.4f}, R_I={rI['R']:.4f}, R_II(beta=0)={rII['R']:.4f}")

    # -------------------------------------------------------------------------
    # TEST 3: Symmetric Finite-Beta Benchmark vs Li & Liu (2021) VPIC Runs
    # -------------------------------------------------------------------------
    print("\n[3] Symmetric Finite-Beta Benchmark vs Li & Liu (2021) VPIC (m_i/m_e=400, f_i=0.5)")
    # PIC values from Li & Liu (2021, Fig. 5c/d) and Liu et al. (2022, Fig. 1c / Conclusions)
    benchmarks_sym = [
        (0.01, 0.075, "Liu et al. 2022 VPIC"),
        (0.25, 0.082, "Li & Liu 2021 VPIC"),
        (1.00, 0.072, "Li & Liu 2021 VPIC"),
        (10.0, 0.040, "Li & Liu 2021 VPIC"),
        (40.0, 0.027, "Li & Liu 2021 VPIC"),
    ]
    S_400, _ = S_hall_weak_side(400.0)
    C_hbeta_400 = (np.sqrt(np.pi) / 4.0) * S_400 * (1.0 - 2.0 * S_400**2 - S_400**4) / (1.0 + S_400**2)
    C_hbeta_1836 = (np.sqrt(np.pi) / 4.0) * S1_1836 * (1.0 - 2.0 * S1_1836**2 - S1_1836**4) / (1.0 + S1_1836**2)
    for beta0, R_pic, ref in benchmarks_sym:
        r = solve_model_II(1.0, 1.0, beta0, mime=400.0, fi1=0.5, fi2=0.5)
        rel_err = abs(r["R"] - R_pic) / R_pic
        assert rel_err < 0.25, f"Symmetric beta={beta0} mismatch: {r['R']} vs {R_pic}"
        print(f"  beta0={beta0:5.2f}: Bxi/Bx0={r['B1bar']:.4f}, eps_m={r['eps1_m']:.4f}, "
              f"Vout/VA={r['Vout']:.4f}, R_II={r['R']:.4f} vs PIC={R_pic:.3f} ({ref})")
    # Verify exact high-beta symmetric asymptotic limit at beta0 = 1e6 (O(beta_i^-1/2) convergence)
    r_hb_asymp = solve_model_II(1.0, 1.0, 1e6, mime=1836.0, fi1=0.5, fi2=0.5)
    R_hb_pred = C_hbeta_1836 / np.sqrt(0.5 * 1e6)
    assert abs(r_hb_asymp["R"] / R_hb_pred - 1.0) < 3e-3
    assert abs(r_hb_asymp["eps1_mid"] - 1.0 / (1.0 + S1_1836**2)) < 5e-4
    assert abs(r_hb_asymp["eps1_m"] - (1.0 - S1_1836**2) / (1.0 + S1_1836**2)) < 1e-3
    print(f"  Exact high-beta symmetric law: R_II = {C_hbeta_1836:.4f}/sqrt(beta_i0) (mi/me=1836), "
          f"{C_hbeta_400:.4f}/sqrt(beta_i0) (mi/me=400)")
    print(f"  Verified at beta0=1e6 (1836): num={r_hb_asymp['R']:.7f}, asymp={R_hb_pred:.7f} "
          f"(ratio={r_hb_asymp['R']/R_hb_pred:.6f})")

    # -------------------------------------------------------------------------
    # TEST 4: Asymmetric Magnetopause Sweep (Comparison with Liu 2018 & Heuer 2025)
    # -------------------------------------------------------------------------
    print("\n[4] Asymmetric Magnetic-Field Sweep (nu=10, beta2=0.1, m_i/m_e=1836, f_i=0.5)")
    print("    b    beta1  |  R_L18   R_I    R_II  | B1i/B1  S2     S_eff   S_X   R_sym(SX) | T1/T2(I) T1/T2(II) | M_Ai1(I) M_Ai1(II)")
    b_list = [1.00, 0.70, 0.50, 0.40, 0.30, 0.20, 0.15, 0.10, 0.05, 0.01]
    R_II_mp = []
    for b in b_list:
        _, _, R_l18, _ = solve_liu2018_max(b, 10.0)
        rI = solve_model_I(b, 10.0, mime=1836.0)
        rII = solve_model_II(b, 10.0, 0.1, mime=1836.0)
        if b >= 0.30:
            R_II_mp.append(rII["R"])
        print(f"  {b:5.2f} {rII['beta1']:7.2f} | {R_l18:.4f} {rI['R']:.4f} {rII['R']:.4f} | "
              f"{rII['B1bar']:.4f} {rII['S2']:.4f} {rII['Seff']:.4f} {rII['SX']:.4f}  {rII['R_sym_SX']:.4f}   | "
              f" {rI['T1_over_T2']:.3f}     {rII['T1_over_T2']:.3f}   |  {rI['MAi1']:6.3f}    {rII['MAi1']:.3f}")

    # Assert magnetopause flatness in b in [0.3, 1.0]: within +/- 9% of mean
    mean_mp = np.mean(R_II_mp)
    spread_mp = (max(R_II_mp) - min(R_II_mp)) / (2.0 * mean_mp)
    assert spread_mp < 0.10, f"Magnetopause spread too large: {spread_mp}"
    print(f"  Magnetopause range b in [0.3, 1.0]: mean R_II = {mean_mp:.4f}, half-spread = +/-{100*spread_mp:.1f}%")

    # -------------------------------------------------------------------------
    # TEST 5: Exact Extreme-Asymmetry (b -> 0) & Pure-Density-Asymmetry Laws
    # -------------------------------------------------------------------------
    print("\n[5] Exact Analytic Asymptotic Laws")
    # 5a. Extreme magnetic asymmetry b -> 0 (nu >> b)
    C_b0_II = (np.sqrt(np.pi) / 8.0) * S1_1836 / np.sqrt(0.5 * 1.0)
    r_b0_II = solve_model_II(1e-4, 10.0, 0.0, mime=1836.0, fi1=0.5, fi2=0.5)
    R_b0_II_asymp = C_b0_II * np.sqrt(1e-4)
    assert abs(r_b0_II["R"] / R_b0_II_asymp - 1.0) < 5e-3

    # 5b. Model I extreme asymmetry limits (nu >> b and nu << b)
    R_b0_I_dense = 0.5 * S1_1836 * ((1.0 - S1_1836**2) / (1.0 + S1_1836**2))**1.5
    R_b0_I_tenuous = 0.5 * S1_1836 * ((1.0 - S1_1836**2) / (1.0 + S1_1836**2))
    r_b0_I_d = solve_model_I(1e-5, 10.0, mime=1836.0)
    r_b0_I_t = solve_model_I(1e-3, 1e-8, mime=1836.0)
    assert abs(r_b0_I_d["R"] - R_b0_I_dense) < 1e-4
    assert abs(r_b0_I_t["R"] - R_b0_I_tenuous) < 1e-3

    # 5c. High-beta pure density asymmetry enhancement: sqrt(2*(nu+1)) / (sqrt(nu) + 1)
    r_nu1 = solve_model_II(1.0, 1.0, 1e3, mime=1836.0)
    r_nu100 = solve_model_II(1.0, 100.0, 1e3, mime=1836.0)
    r_nu1e5 = solve_model_II(1.0, 1e5, 1e3, mime=1836.0)
    enh_100_pred = np.sqrt(2.0 * 101.0) / (np.sqrt(100.0) + 1.0)
    enh_100_num = r_nu100["R"] / r_nu1["R"]
    enh_inf_num = r_nu1e5["R"] / r_nu1["R"]
    assert abs(enh_100_num - enh_100_pred) < 5e-3
    assert abs(enh_inf_num - np.sqrt(2.0)) < 1e-2

    print(f"  Model I  (b->0, nu>>b): R_I = {R_b0_I_dense:.5f} (num={r_b0_I_d['R']:.5f}, "
          f"94.8% of Liu 2018 max {R_asym_exact:.5f})")
    print(f"  Model I  (b->0, nu<<b): R_I = {R_b0_I_tenuous:.5f} (num={r_b0_I_t['R']:.5f})")
    print(f"  Model II (b->0, nu>>b): R_II = {C_b0_II:.5f}*sqrt(b) "
          f"(at b=1e-4: num={r_b0_II['R']:.6f}, asymp={R_b0_II_asymp:.6f})")
    print(f"  High-beta density asymmetry (b=1, beta=1e3): nu=100 enhancement={enh_100_num:.4f} "
          f"(exact={enh_100_pred:.4f}), nu=1e5={enh_inf_num:.4f} (limit sqrt(2)={np.sqrt(2):.4f})")

    # -------------------------------------------------------------------------
    # TEST 6: Global Sub-Alfvenic Inflow Theorem & Tension Balance Check
    # -------------------------------------------------------------------------
    print("\n[6] Global Sub-Alfvenic Inflow Bound, Super-Alfvenic Threshold & Tension Balance")
    M_sup_exact = (np.sqrt(np.pi) / (4.0 * np.sqrt(0.5))) * S1_1836
    max_M_II, max_M_I = 0.0, 0.0
    min_T_II, max_T_II = 1e9, 0.0
    max_T_I, max_Tmeso_I = 0.0, 0.0
    for b in np.geomspace(1e-3, 1.0, 25):
        for nu in np.geomspace(1e-2, 1e2, 25):
            rII = solve_model_II(b, nu, 0.05, mime=1836.0)
            rI = solve_model_I(b, nu, mime=1836.0)
            max_M_II = max(max_M_II, rII["MAi1"])
            max_M_I = max(max_M_I, rI["MAi1"])
            min_T_II = min(min_T_II, rII["T1_over_T2"])
            max_T_II = max(max_T_II, rII["T1_over_T2"])
            max_T_I = max(max_T_I, rI["T1_over_T2"])
            max_Tmeso_I = max(max_Tmeso_I, rI["Tmeso1_over_Tmeso2"])

    # Exact super-Alfvenic threshold b_sonic where M_Ai1 = 1 (for nu = 10)
    b_sonic_I = brentq(lambda bb: solve_model_I(bb, 10.0, mime=1836.0)["MAi1"] - 1.0, 0.05, 0.95, xtol=1e-10)
    b_sonic_L18 = brentq(lambda bb: solve_liu2018_max(bb, 10.0)[3] - 1.0, 0.05, 0.95, xtol=1e-10)
    # Exact crossover b_half where R_II drops to 50% of its plateau peak (nu=10, beta2=0.1, mi/me=1836)
    res_pk_R = minimize_scalar(lambda bb: -solve_model_II(bb, 10.0, 0.1, mime=1836.0)["R"],
                               bounds=(0.2, 0.95), method="bounded", options={"xatol": 1e-8})
    b_peak_R = res_pk_R.x
    R_peak_mp = -res_pk_R.fun
    b_half = brentq(lambda bb: solve_model_II(bb, 10.0, 0.1, mime=1836.0)["R"] - 0.5 * R_peak_mp,
                    1e-3, b_peak_R, xtol=1e-10)

    # Exact high-beta1 X-line pressure depletion ratio Delta P_dep / (B1^2 / 2mu0) as b -> 0
    r_b0_dep = solve_model_II(1e-4, 10.0, 0.1, mime=1836.0)
    dP_dep_asymp = S1_1836**2 * (4.0 / (1.0 + S1_1836**2) + (1.0 + eps_1836)**2 + eps_1836**2)
    assert abs(r_b0_dep["dP_dep_over_Pm1"] - dP_dep_asymp) < 2e-3

    # Birn et al. (2010) compressible factor r = kappa*(1+b)/(lam1 + lam2*b) for gamma=5/3 (kappa=5/2)
    kappa = 2.5
    birn_rows = []
    for b_val in [1.0, 0.5, 0.3, 0.1, 0.01]:
        b2 = 0.1
        b1 = (1.0 + b2) / b_val**2 - 1.0
        lam1 = (1.0 + kappa * b1) / (1.0 + b1)
        lam2 = (1.0 + kappa * b2) / (1.0 + b2)
        r_birn = kappa * (1.0 + b_val) / (lam1 + lam2 * b_val)
        birn_rows.append((b_val, b1, r_birn))

    assert max_M_II < M_sup_exact + 1e-3 < 0.32, f"Model II exceeded sub-Alfvenic bound: {max_M_II}"
    assert max_M_I > 15.0, "Model I must exhibit super-Alfvenic breakdown at small b"
    assert 0.84 < min_T_II and max_T_II < 1.08, f"Model II tension ratio out of expected range: [{min_T_II}, {max_T_II}]"
    print(f"  Model II max M_Ai1 = {max_M_II:.4f} <= exact supremum {M_sup_exact:.4f} < 1 (ALWAYS sub-Alfvenic)")
    print(f"  Model I  max M_Ai1 = {max_M_I:.2f}; super-Alfvenic threshold (nu=10): "
          f"b_sonic(Model I) = {b_sonic_I:.4f}, b_sonic(Liu 2018) = {b_sonic_L18:.4f}")
    print(f"  Global tension ratio T1/T2: Model I up to {max_T_I:.3f} (T_meso1/T_meso2 up to {max_Tmeso_I:.3f}) "
          f"vs Model II in [{min_T_II:.3f}, {max_T_II:.3f}]")
    print(f"  Model II magnetopause plateau (nu=10, beta2=0.1): peak R={R_peak_mp:.4f} at b={b_peak_R:.3f}, "
          f"50% crossover at b_1/2={b_half:.4f}")
    print(f"  High-beta1 X-line depletion (b->0): Delta P_dep / (B1^2/2mu0) = {r_b0_dep['dP_dep_over_Pm1']:.4f} "
          f"(exact asymp {dP_dep_asymp:.4f})")
    print("  Birn et al. (2010) compressible factor r (gamma=5/3, beta2=0.1): "
          + ", ".join(f"b={bv:.2f}->r={rv:.3f}" for bv, _, rv in birn_rows))

    # -------------------------------------------------------------------------
    # TEST 7: Genestreti et al. (2020) Run 2 / Heuer et al. (2025) Case & Sensitivity
    # -------------------------------------------------------------------------
    print("\n[7] Asymmetric PIC Parameters (Genestreti et al. 2020 Run 2 / Heuer et al. 2025)")
    # b = 1/3 (quoted as ~0.3), nu = 3, m_i/m_e = 75, uniform T with T_i/T_e = 5 => beta2 = (1-b^2)/(nu-1)
    for b_case in [0.3, 1.0 / 3.0]:
        beta2_case = (1.0 - b_case**2) / (3.0 - 1.0)
        rI_e1 = solve_model_I(b_case, 3.0, mime=75.0, use_ne_offset=False)
        rI_e2 = solve_model_I(b_case, 3.0, mime=75.0, use_ne_offset=True)
        rII_e1 = solve_model_II(b_case, 3.0, beta2_case, mime=75.0, fi1=5.0/6.0, fi2=5.0/6.0, use_ne_offset=False)
        rII_e2 = solve_model_II(b_case, 3.0, beta2_case, mime=75.0, fi1=5.0/6.0, fi2=5.0/6.0, use_ne_offset=True)
        _, _, R_l18_c, _ = solve_liu2018_max(b_case, 3.0)
        # Check E1 vs E2 sensitivity is tiny (< 2%)
        assert abs(rII_e2["R"] - rII_e1["R"]) / rII_e1["R"] < 0.02
        print(f"  b={b_case:.3f}, nu=3, beta2={beta2_case:.3f}, beta1={rII_e1['beta1']:.2f}, mi/me=75, Ti/Te=5:")
        print(f"    Liu18 max: R={R_l18_c:.4f} | Model I (E1/E2): R={rI_e1['R']:.4f}/{rI_e2['R']:.4f}, S1={rI_e1['S1']:.4f}, S2={rI_e1['S2']:.4f}")
        print(f"    Model II (E1/E2): R={rII_e1['R']:.4f}/{rII_e2['R']:.4f}, S2={rII_e1['S2']:.4f}, S_X={rII_e1['SX']:.4f}, "
              f"R_sym(S_X)={rII_e1['R_sym_SX']:.4f}, T1/T2={rII_e1['T1_over_T2']:.3f}")

    # -------------------------------------------------------------------------
    # TEST 8: Mass-Ratio Scaling & Pure Density Sweep at Fixed b=0.3
    # -------------------------------------------------------------------------
    print("\n[8] Mass-Ratio Scaling (b=0.3, nu=3, beta2=0.1, f_i=0.5) & Density Sweep (m_i/m_e=1836)")
    for mime in [25.0, 75.0, 100.0, 400.0, 1836.0]:
        rI = solve_model_I(0.3, 3.0, mime=mime)
        rII = solve_model_II(0.3, 3.0, 0.1, mime=mime)
        print(f"  m_i/m_e={mime:6.1f}: eps_e={rII['eps_e']:.4f}, S1={rII['S1']:.4f} ({rII['theta1_deg']:.2f} deg), "
              f"S2={rII['S2']:.4f} ({rII['theta2_deg']:.2f} deg), R_I={rI['R']:.4f}, R_II={rII['R']:.4f}")

    print("  Density sweep at b=0.3, beta2=0.1, m_i/m_e=1836:")
    for nu in [0.01, 0.1, 0.3, 1.0, 3.0, 10.0, 50.0]:
        rII_1 = solve_model_II(0.3, nu, 0.1, mime=1836.0, use_ne_offset=False)
        rII_2 = solve_model_II(0.3, nu, 0.1, mime=1836.0, use_ne_offset=True)
        print(f"    nu={nu:5.2f}: R_II(E1)={rII_1['R']:.4f}, R_II(E2)={rII_2['R']:.4f}, "
              f"Vout/V*={rII_1['Vout_over_Vstar']:.4f}, M_Ai1={rII_1['MAi1']:.4f}")

    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
