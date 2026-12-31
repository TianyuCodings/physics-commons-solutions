#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-003157 (PC-3157), Revision 2:
Exact nonlinear ITEF Cauchy-Schwarz helicity bound, coupled (Pi_E, Pi_H)
imbalanced transport and three-phase helicity-barrier diagram, finite-A_e vs
asymptotic thresholds, co-propagating KAW closure sensitivity against
Adkins, Meyrand & Squire (2025), transition-range Elsasser matching, and
shear-suppressed collisionless tearing bounds (fixed L_perp/d_i primary
ceilings with exponent 8/5, plus explicit fixed L_perp/rho_s comparison).

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
import numpy as np
from scipy.special import wofz, ive
from scipy.optimize import root, brentq

t0 = time.perf_counter()

# Physical constants (SI)
MI_ME = 1836.15267343
MP_KG = 1.67262192369e-27
E_C = 1.602176634e-19
KB = 1.380649e-23
MU0 = 4.0 * np.pi * 1e-7


def Z_func(xi):
    """Exact plasma dispersion function Z(xi) = i*sqrt(pi)*w(xi) on all of C."""
    return 1j * np.sqrt(np.pi) * wofz(xi)


def gamma0(a):
    """Gamma_0(a) = I_0(a) exp(-a)."""
    return ive(0, a)


def gamma1(a):
    """Gamma_1(a) = [I_0(a) - I_1(a)] exp(-a) = -d Gamma_0 / da."""
    return ive(0, a) - ive(1, a)


def gk_dispersion(wbar, kperp_rhoi, beta_i, tau=1.0, Z_charge=1.0, mass_ratio=MI_ME, itef=False):
    """
    Exact linear collisionless gyrokinetic 3x3 dispersion residual for
    wbar = omega / (|k_par| * v_A) and kperp_rhoi = k_perp * rho_i.
    Returns (residual, tuple_of_matrix_elements).
    """
    ai = 0.5 * kperp_rhoi**2
    if not np.isfinite(wbar) or abs(wbar) > 1e4:
        return 1e30 + 1e30j, (0.0,) * 13
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        xi_i = wbar / np.sqrt(beta_i)
        if xi_i.imag < -24.0 and ai > 20.0:
            Ri = -0.5 / (xi_i**2) - 0.75 / (xi_i**4)
        else:
            Ri = 1.0 + xi_i * Z_func(xi_i)
        G0i = gamma0(ai)
        G1i = gamma1(ai)
        if itef:
            ae = 0.0
            Re = 1.0 + 0j
            G0e = 1.0
            G1e = 1.0
        else:
            ae = ai * (Z_charge**2) / (mass_ratio * tau)
            xi_e = xi_i * np.sqrt(tau / mass_ratio)
            Re = 1.0 + xi_e * Z_func(xi_e)
            G0e = gamma0(ae)
            G1e = gamma1(ae)

        ci, ce = 1.0, tau / Z_charge
        di, de = 1.0, -1.0
        ti, te = 1.0, Z_charge / tau

        A = ci * (1.0 - G0i) + ce * (1.0 - G0e)
        B = ci * Ri * G0i + ce * Re * G0e
        C = di * G1i + de * G1e
        D = di * Ri * G1i + de * Re * G1e
        F = 2.0 / beta_i - 2.0 * (ti * (Ri - 1.0) * G1i + te * (Re - 1.0) * G1e)
        lhs = wbar**2 * (A * B + (B * C**2 + A * D**2) / F) - ai * (A + B + (C - D)**2 / F)
    if not np.isfinite(lhs):
        return 1e30 + 1e30j, (A, B, C, D, F, Ri, Re, G0i, G1i, G0e, G1e, ai, ae)
    return lhs, (A, B, C, D, F, Ri, Re, G0i, G1i, G0e, G1e, ai, ae)


def solve_kaw_curve(k_grid, beta_i, tau=1.0, Z_charge=1.0, mass_ratio=MI_ME, itef=False):
    """Smooth continuation of the Alfven/KAW root along k_grid = k_perp * rho_i."""
    w_arr = np.zeros(len(k_grid), dtype=complex)
    w_prev = 1.0 - 1e-5j
    for idx, k in enumerate(k_grid):
        scale = max(0.5 * k**2, 1e-12)

        def fun(xy):
            w = xy[0] + 1j * xy[1]
            res, _ = gk_dispersion(w, k, beta_i, tau, Z_charge, mass_ratio, itef)
            return [res.real / scale, res.imag / scale]

        sol = root(fun, [w_prev.real, w_prev.imag], tol=1e-13)
        w = sol.x[0] + 1j * sol.x[1]
        res, _ = gk_dispersion(w, k, beta_i, tau, Z_charge, mass_ratio, itef)
        if not sol.success or abs(res) / scale > 1e-8 or w.real <= 0:
            found = False
            for wr_try in [w_prev.real, k / np.sqrt(beta_i + 2.0 / (1.0 + Z_charge / tau)), 1.0]:
                for wi_try in [w_prev.imag, -0.05 * wr_try, -0.3 * wr_try]:
                    sol2 = root(fun, [wr_try, wi_try], tol=1e-13)
                    w2 = sol2.x[0] + 1j * sol2.x[1]
                    res2, _ = gk_dispersion(w2, k, beta_i, tau, Z_charge, mass_ratio, itef)
                    if sol2.success and abs(res2) / scale < 1e-8 and w2.real > 0 and w2.imag <= 1e-10:
                        w = w2
                        found = True
                        break
                if found:
                    break
            assert found, f"Gyrokinetic root failed at k={k}, beta_i={beta_i}, tau={tau}"
        w_arr[idx] = w
        w_prev = w
    return w_arr


def krehm_dispersion(wbar, kperp_rhoi, bn, tau=1.0, Z_charge=1.0):
    """
    Exact linear kinetic KREHM dispersion residual (Adkins, Meyrand & Squire 2025,
    Eqs. 13-14) in terms of wbar = (omega - i*gamma)/(|k_par|*v_A) and bn = beta_e*(m_i/m_e).
    """
    if not np.isfinite(wbar) or abs(wbar) > 1e4:
        return 1e30 + 1e30j
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        ai = 0.5 * kperp_rhoi**2
        G0 = gamma0(ai)
        taubar_inv = (Z_charge / tau) * (1.0 - G0)
        taubar = 1.0 / taubar_inv
        k2_de2 = (kperp_rhoi**2) * (Z_charge**2) / (tau * bn)
        k2_rhos2 = (kperp_rhoi**2) * (Z_charge / (2.0 * tau))
        vph_vA_sq = k2_rhos2 * (1.0 + taubar) / (1.0 + k2_de2)
        zeta = wbar / np.sqrt(bn / Z_charge)
        R_e = 1.0 + zeta * Z_func(zeta)
        dT_over_phi = -(2.0 * zeta**2 / k2_de2 - taubar) * (1.0 + 2.0 * (zeta**2 - 0.5) * R_e) * taubar_inv
        res = wbar**2 - vph_vA_sq * (1.0 - (taubar / (1.0 + taubar)) * dT_over_phi)
    if not np.isfinite(res):
        return 1e30 + 1e30j
    return res


def solve_krehm_curve(k_grid, bn, tau=1.0, Z_charge=1.0):
    """Smooth continuation of the KREHM Alfven/KAW root along k_grid = k_perp * rho_i."""
    w_arr = np.zeros(len(k_grid), dtype=complex)
    w_prev = 1.0 - 1e-5j
    for idx, k in enumerate(k_grid):
        scale = max(abs(w_prev)**2, 1.0)

        def fun(xy):
            res = krehm_dispersion(xy[0] + 1j * xy[1], k, bn, tau, Z_charge)
            return [res.real / scale, res.imag / scale]

        sol = root(fun, [w_prev.real, w_prev.imag], tol=1e-12)
        w = sol.x[0] + 1j * sol.x[1]
        res = krehm_dispersion(w, k, bn, tau, Z_charge)
        if abs(res) / scale > 1e-8 or w.real <= 0 or w.imag > 1e-10:
            found = False
            g0 = gamma0(0.5 * k**2)
            v_iso = np.sqrt(0.5 * k**2 * (Z_charge / tau) * (1.0 + tau / (Z_charge * (1.0 - g0)))
                            / (1.0 + (k**2) * (Z_charge**2) / (tau * bn)))
            for wr_try in [w_prev.real, v_iso, 1.0]:
                for wi_try in [w_prev.imag, -0.05 * wr_try, -0.25 * wr_try]:
                    sol2 = root(fun, [wr_try, wi_try], tol=1e-12)
                    w2 = sol2.x[0] + 1j * sol2.x[1]
                    res2 = krehm_dispersion(w2, k, bn, tau, Z_charge)
                    if abs(res2) / scale < 1e-8 and w2.real > 0 and w2.imag <= 1e-10:
                        w = w2
                        found = True
                        break
                if found:
                    break
            assert found, f"KREHM root failed at k={k}, bn={bn}, res={res}"
        w_arr[idx] = w
        w_prev = w
    return w_arr


def chi_min_theorem1(kperp_rhoi, beta_i, tau=1.0, Z_charge=1.0, include_de=False, mass_ratio=MI_ME):
    """Exact nonlinear Cauchy-Schwarz lower bound chi_min from Theorem 1 (ITEF; KREHM if include_de)."""
    a = 0.5 * kperp_rhoi**2
    g0 = gamma0(a)
    g1 = gamma1(a)
    de2_k2 = (kperp_rhoi**2) / (beta_i * mass_ratio) if include_de else 0.0
    br = (1.0 - g0) * (1.0 + (Z_charge / tau) * g0) / (1.0 + Z_charge / tau) + 0.5 * beta_i * (1.0 - g1)**2
    return np.sqrt(a / (br * (1.0 + de2_k2)))


def kappa_e_howes06(beta_i, tau=1.0, Z_charge=1.0, mass_ratio=MI_ME):
    """
    Known ERMHD electron Landau + TTD damping coefficient from Howes et al. (2006,
    ApJ 651, 590; arXiv:astro-ph/0511812, Eqs. 62-63; here with ion charge Z restored).
    """
    u = beta_i * (1.0 + Z_charge / tau)
    return (
        np.sqrt(np.pi / (8.0 * mass_ratio))
        * (Z_charge / np.sqrt(tau * (1.0 + Z_charge / tau)))
        * (1.0 + u + 0.5 * u**2)
        / (np.sqrt(beta_i) * (1.0 + 0.5 * u)**1.5)
    )


def howes06_eq63_over_eq62(kperp_rhoi, beta_i, tau=1.0, mass_ratio=MI_ME):
    """Direct evaluation of |Eq. (63) / Eq. (62)| from Howes et al. (2006) for Z=1."""
    Te_Ti = 1.0 / tau
    omega_norm = kperp_rhoi / np.sqrt(beta_i + 2.0 / (1.0 + Te_Ti))  # Eq. (62) / (|k_par| v_A)
    u = (1.0 + Te_Ti) * beta_i
    gamma_norm = (
        0.5 * (kperp_rhoi**2)
        * np.sqrt((np.pi / beta_i) * Te_Ti / mass_ratio)
        * (1.0 - 0.5 * (1.0 + u) / ((1.0 + 0.5 * u)**2))
    )  # |Eq. (63)| / (|k_par| v_A)
    return gamma_norm / omega_norm


def A_e_exact(beta_i, tau=1.0, Z_charge=1.0, c_val=1.0, mass_ratio=MI_ME):
    """Dimensionless sub-ion ERMHD dispersion-to-damping ratio A_e = [2 c kappa_e sqrt(beta_i + 2/(1+Z/tau))]^{-1}."""
    u = beta_i * (1.0 + Z_charge / tau)
    h = (1.0 + u + 0.5 * u**2) / (np.sqrt(u) * (1.0 + 0.5 * u))
    prod = np.sqrt(np.pi / (4.0 * mass_ratio)) * (Z_charge / np.sqrt(tau * (1.0 + Z_charge / tau))) * h
    return 1.0 / (2.0 * c_val * prod)


def evaluate_hb_functional(k_grid, wr, gw, c_val=1.0):
    """Evaluate exact coupled Bernoulli functional F(k), sigma_exist, sigma_pileup, and k_max."""
    lnk = np.log(k_grid)
    dlnchi = np.gradient(np.log(wr), lnk)
    dx = np.zeros_like(k_grid)
    dx[1:] = 0.5 * (gw[:-1] + gw[1:]) * np.diff(lnk) * 2.0 * c_val
    xk = np.cumsum(dx)
    chi_n = wr / wr[0]
    integ = chi_n * np.exp(-xk)
    cum = np.zeros_like(k_grid)
    cum[1:] = np.cumsum(0.5 * (integ[:-1] + integ[1:]) * dx[1:])
    Fk = integ - cum

    imax = int(np.argmax(Fk))
    fmax = float(Fk[imax])
    sig_ex = 1.0 / fmax if fmax > 1.0 else np.nan

    run_max = np.maximum.accumulate(Fk)
    mask_pu = (Fk >= run_max - 1e-12) & (dlnchi > 8.0 * c_val * gw)
    if np.any(mask_pu):
        fpu = float(np.max(Fk[mask_pu]))
        sig_pu = 1.0 / fpu if fpu > 1.0 else np.nan
    else:
        fpu = 1.0
        sig_pu = np.nan
    return Fk, xk, fmax, sig_ex, fpu, sig_pu, float(k_grid[imax])


def integrate_general_imbalance_ode(k_grid, wr, gw, sig0, c_val, alpha_co):
    """
    Integrate the general imbalance transport ODE
      d(sig)/d(lnk) = d(ln chi)/d(lnk)*sig - (gamma/omega_r)*omega_r*(tau_nl^+ - tau_nl^-)*(1 - sig^2)
    with omega_r*tau_nl^- = c and (omega_r*tau_nl^+)^{-1} = c^{-1}*[(1-sig)/(1+sig) + alpha_co*k^2/(1+k^2)].
    Returns (hit_barrier, k_hit).
    """
    lnk = np.log(k_grid)
    dlnchi = np.gradient(np.log(wr), lnk)
    fco = (k_grid**2) / (1.0 + k_grid**2)
    s = sig0
    for j in range(len(k_grid) - 1):
        dl = lnk[j + 1] - lnk[j]

        def rhs(sv, dch, gv, fc):
            if sv >= 1.0:
                return dch * sv
            wt_m = c_val
            wt_p = c_val / ((1.0 - sv) / (1.0 + sv) + alpha_co * fc)
            return dch * sv - gv * max(wt_p - wt_m, 0.0) * (1.0 - sv**2)

        k1 = rhs(s, dlnchi[j], gw[j], fco[j])
        dm = 0.5 * (dlnchi[j] + dlnchi[j + 1])
        gm = 0.5 * (gw[j] + gw[j + 1])
        fm = 0.5 * (fco[j] + fco[j + 1])
        k2 = rhs(min(s + 0.5 * dl * k1, 1.0), dm, gm, fm)
        k3 = rhs(min(s + 0.5 * dl * k2, 1.0), dm, gm, fm)
        k4 = rhs(min(s + dl * k3, 1.0), dlnchi[j + 1], gw[j + 1], fco[j + 1])
        s = s + (dl / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        if s >= 1.0:
            return True, float(k_grid[j + 1])
    return False, np.nan


def find_sig_crit_general(k_grid, wr, gw, c_val, alpha_co):
    """Find smallest sig0 in (0.01, 0.999) reaching sig=1 under the co-propagating-capped closure."""
    if not integrate_general_imbalance_ode(k_grid, wr, gw, 0.999, c_val, alpha_co)[0]:
        return np.nan
    lo, hi = 0.01, 0.999
    for _ in range(28):
        mid = 0.5 * (lo + hi)
        if integrate_general_imbalance_ode(k_grid, wr, gw, mid, c_val, alpha_co)[0]:
            hi = mid
        else:
            lo = mid
    return hi


# ==============================================================================
# SECTION 1: THEOREM 1 — EXACT NONLINEAR POINTWISE CAUCHY-SCHWARZ BOUND
# ==============================================================================
print("=" * 78)
print("SECTION 1: Theorem 1 — Exact Nonlinear ITEF Cauchy-Schwarz Bound & Dip Threshold")
print("=" * 78)

max_cons_diff = 0.0
max_attain_err = 0.0
max_ampere_err = 0.0
for tau in [0.5, 1.0, 2.0, 3.0]:
    Z = 1.0
    beta_dip_exact = 2.0 / 3.0 + (8.0 / 9.0) * (Z / tau) / (1.0 + Z / tau)
    for beta_i in [0.2, 0.8, 1.0, 1.5, 2.0, 5.0]:
        for k in [0.05, 0.3, 1.0, 2.5, 8.0]:
            a = 0.5 * k**2
            g0, g1 = gamma0(a), gamma1(a)
            chi_u = chi_min_theorem1(k, beta_i, tau=tau, Z_charge=Z)

            # 1a) Perpendicular-Ampere-constrained Schur complement
            Ginv = np.linalg.inv(np.array([[g0, g1], [g1, 2.0 * g1]]))
            T = np.array([[0.0, 0.0, 1.0], [(1.0 - g1) + (Z / tau) * (1.0 - g0), -2.0 / beta_i, -Z / tau]])
            Q3 = T.T @ Ginv @ T
            Q3[0, 0] += (1.0 - g0) + (Z / tau) * (1.0 - g0)**2
            Q3[0, 2] += -(Z / tau) * (1.0 - g0)
            Q3[2, 0] += -(Z / tau) * (1.0 - g0)
            Q3[2, 2] += Z / tau
            Q3[1, 1] += 2.0 / beta_i
            Q2 = Q3[:2, :2] - np.outer(Q3[:2, 2], Q3[2, :2]) / Q3[2, 2]
            v_vec = np.array([1.0 - g0, 1.0 - g1])
            chi_c = np.sqrt(a / float(v_vec @ np.linalg.solve(Q2, v_vec)))
            max_cons_diff = max(max_cons_diff, abs(chi_u - chi_c))

            # 1b) Explicit saturating state & perpendicular Ampere residual (Chandran+2026 Eq. 3.14)
            phi = 1.0
            a1 = (1.0 - g0) * (1.0 + Z / tau) / (1.0 + (Z / tau) * g0)
            a2 = 2.0 / beta_i
            a3 = 4.0 * a / beta_i
            lam_g = (Z / tau) * (1.0 - g0) / (1.0 + (Z / tau) * g0) * phi
            chi_B = ((1.0 - g1) / a2) / ((1.0 - g0) / a1) * phi
            A_k = np.sqrt((a1 * phi**2 + a2 * chi_B**2) / a3)
            m0, m1, g2_bar = lam_g * g0, lam_g * g1, lam_g**2 * g0
            W_k = 0.5 * (
                g2_bar + (1.0 - g0) * phi**2 + (Z / tau) * ((1.0 - g0) * phi - m0)**2
                + (2.0 / beta_i) * (2.0 * a * A_k**2 + chi_B**2)
            )
            vA_H_k = (2.0 / np.sqrt(beta_i)) * A_k * ((1.0 - g0) * phi + (1.0 - g1) * chi_B)
            max_attain_err = max(max_attain_err, abs(W_k / vA_H_k - chi_u))
            dn = -(1.0 - g0) * phi + m0
            amp_res = (2.0 / beta_i) * chi_B - (-(Z / tau) * dn + (1.0 - g1) * phi - m1)
            max_ampere_err = max(max_ampere_err, abs(amp_res))

    a_small = 1e-5
    slope_below = (chi_min_theorem1(np.sqrt(2 * a_small), beta_dip_exact - 0.02, tau=tau) - 1.0) / a_small
    slope_above = (chi_min_theorem1(np.sqrt(2 * a_small), beta_dip_exact + 0.02, tau=tau) - 1.0) / a_small
    assert slope_below > 0.0 and slope_above < 0.0
    print(f"tau={tau:3.1f}: beta_i^dip = {beta_dip_exact:.6f} | slope(-0.02)={slope_below:+.5f}, slope(+0.02)={slope_above:+.5f}")

assert max_cons_diff < 1e-12
assert max_attain_err < 1e-13
assert max_ampere_err < 1e-13
chi_ermhd_num = chi_min_theorem1(200.0, beta_i=1.5, tau=1.0, include_de=False)
chi_ermhd_ana = 200.0 / np.sqrt(1.5 + 1.0)
assert abs(chi_ermhd_num / chi_ermhd_ana - 1.0) < 1e-4
beta_test = 1e-3
chi_krehm_inf = chi_min_theorem1(1e4, beta_i=beta_test, tau=1.0, include_de=True)
chi_adkins = np.sqrt(beta_test * MI_ME / (beta_test + 1.0))
assert abs(chi_krehm_inf / chi_adkins - 1.0) < 1e-5
print(f"Max |chi_unconstrained - chi_perpAmpere_constrained| = {max_cons_diff:.2e}")
print(f"Max attainability error |W_k/(v_A H_mf,k) - chi_min| = {max_attain_err:.2e}")
print(f"Max perpendicular Ampere residual of optimal state   = {max_ampere_err:.2e}")
print(
    f"Min_k chi_min(tau=1): beta=1.0 -> {np.min(chi_min_theorem1(np.geomspace(0.05,5,200),1.0)):.5f}, "
    f"beta=1.5 -> {np.min(chi_min_theorem1(np.geomspace(0.05,5,200),1.5)):.5f}, "
    f"beta=2.0 -> {np.min(chi_min_theorem1(np.geomspace(0.05,5,200),2.0)):.5f}, "
    f"beta=5.0 -> {np.min(chi_min_theorem1(np.geomspace(0.05,5,200),5.0)):.5f}"
)

# ==============================================================================
# SECTION 2: LINEAR HELICITY-CONVERSION LEMMA & HOWES+2006 EQS. (62)-(63) CHECK
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 2: Linear Conversion Lemma (Chandran+26 Eq. 3.21) & Howes+06 Eqs. (62)-(63)")
print("=" * 78)

max_eq321_err = 0.0
for beta_i, k, tau in [(0.5, 1.0, 1.0), (1.0, 1.0, 1.0), (2.0, 1.2, 1.0), (1.0, 0.7, 2.0), (5.0, 1.5, 0.5)]:
    w = solve_kaw_curve(np.geomspace(0.01, k, 60), beta_i, tau=tau, itef=True)[-1]
    _, (A, B, C, D, F, Ri, Re, G0i, G1i, G0e, G1e, ai, ae) = gk_dispersion(w, k, beta_i, tau=tau, itef=True)
    lam = ai / (w**2)
    M = np.array([[A - lam, -lam, C], [-lam, B - lam, D], [-C, -D, F]], dtype=complex)
    _, _, vh = np.linalg.svd(M)
    v = vh[-1].conj()
    Phi, E, chi_B = v[0], -v[1], -v[2]
    Psi = Phi - E
    A_norm = np.sqrt(beta_i) / (2.0 * w) * Psi
    dn = tau * E
    bar_J0_gi = -(Ri - 1.0) * G1i * chi_B - Ri * G0i * (1.0 / tau) * dn
    bar_v2J1_gi = -(Ri - 1.0) * 2.0 * G1i * chi_B - Ri * G1i * (1.0 / tau) * dn
    H_mf = (2.0 / np.sqrt(beta_i)) * np.real(np.conj(A_norm) * ((1.0 - G0i) * Phi + (1.0 - G1i) * chi_B))
    dH_321 = -np.real(1j * (
        (1.0 / tau) * np.conj(G1i * chi_B) * dn
        + (1.0 / tau) * np.conj(dn) * bar_J0_gi
        + np.conj(chi_B) * bar_v2J1_gi
    ))
    expected = 2.0 * w.imag * H_mf
    rel_err = abs(dH_321 - expected) / abs(expected)
    max_eq321_err = max(max_eq321_err, rel_err)
    print(f"Eq.(3.21) check (beta={beta_i:3.1f}, k={k:3.1f}, tau={tau:3.1f}): "
          f"dH_321={dH_321:+.6e}, -2g*H={expected:+.6e}, rel_err={rel_err:.2e}")
assert max_eq321_err < 1e-13

# Explicit machine-precision verification that kappa_e(beta_i, tau; Z=1)*k*rho_i == |Eq.(63)/Eq.(62)| of Howes+06
max_howes_diff = 0.0
for beta_i in [0.01, 0.2, 0.5, 1.0, 2.0, 5.0]:
    for tau in [0.5, 1.0, 2.0, 3.0]:
        val_ours = kappa_e_howes06(beta_i, tau=tau, Z_charge=1.0) * 8.0
        val_h06 = howes06_eq63_over_eq62(8.0, beta_i, tau=tau)
        max_howes_diff = max(max_howes_diff, abs(val_ours - val_h06) / val_h06)
assert max_howes_diff < 1e-14
print(f"Howes et al. (2006) |Eq.(63)/Eq.(62)| vs kappa_e*k*rho_i (Z=1) max rel diff = {max_howes_diff:.2e}")

# Benchmarks: Boldyrev+2015 high-beta asymptotic, Adkins+2025 KREHM asymptotic, and Howes+2006 vs exact 2-species GK
w_b10 = solve_kaw_curve(np.geomspace(0.01, 10.0, 120), beta_i=10.0, tau=1.0, itef=True)[-1]
assert abs((-w_b10.imag / w_b10.real) / (1.0 / (4.0 * 10.0**2)) - 1.0) < 0.05
w_kr = solve_kaw_curve(np.geomspace(0.01, 0.1, 30), beta_i=0.01, tau=1.0, itef=False)[-1]
g_krehm_ana = (np.sqrt(np.pi) / 4.0) * np.sqrt(0.01 * MI_ME) * (0.1**2 / (0.01 * MI_ME))
assert abs(-w_kr.imag / g_krehm_ana - 1.0) < 0.01
print(f"Benchmarks passed: Boldyrev+15 (beta=10, k=10: g/w={-w_b10.imag/w_b10.real:.5f} vs 0.00250), "
      f"KREHM eLD (beta=0.01, k=0.1: -w_i={-w_kr.imag:.6e} vs {g_krehm_ana:.6e})")

print("Known Howes+06 Eqs.(62)-(63) ERMHD electron damping rate vs exact 2-species GK at k_perp*rho_i = 8:")
for beta_i, tau in [(0.2, 1.0), (0.5, 1.0), (1.0, 1.0), (2.0, 1.0), (5.0, 1.0), (1.0, 2.0), (1.0, 0.5)]:
    w8 = solve_kaw_curve(np.geomspace(0.01, 8.0, 100), beta_i, tau=tau, itef=False)[-1]
    gw_num = -w8.imag / w8.real
    gw_h06 = kappa_e_howes06(beta_i, tau) * 8.0
    rel = abs(gw_num / gw_h06 - 1.0)
    assert rel < 0.06
    print(f"  beta_i={beta_i:4.2f}, tau={tau:3.1f}: GK_exact={gw_num:.5f}, Howes06={gw_h06:.5f}, ratio={gw_num/gw_h06:.4f}")

# ==============================================================================
# SECTION 3: THEOREM 2 — COUPLED (Pi_E, Pi_H) TRANSPORT, 3-PHASE DIAGRAM & ADKINS+25
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3: Theorem 2 — Coupled Transport, Finite-A_e vs Asymptotics & Adkins+25")
print("=" * 78)

# 3a) Exact universal optimal total beta cubic & leading large-A_e asymptotic constants
roots_u = np.roots([1.0, 4.0, -2.0, -4.0])
u_opt = float(np.real(roots_u[np.isreal(roots_u) & (np.real(roots_u) > 0)][0]))
h_opt = (1.0 + u_opt + 0.5 * u_opt**2) / (np.sqrt(u_opt) * (1.0 + 0.5 * u_opt))
c_exist_const = 2.0 * np.exp(-0.5) - 1.0
c_pile_const = 1.5 * np.exp(-0.25) - 1.0
ratio_pile_exist_asym = (c_exist_const / c_pile_const)**2
shift_low_tau1_asym = np.pi / (4.0 * c_exist_const**2)  # leading large-A_e (sig_eps -> 0) limit for tau=Z=1, c=1
sig_min_coeff_ex_asym = (2.0 * h_opt / c_exist_const) * np.sqrt(np.pi / (4.0 * MI_ME))
sig_min_coeff_pu_asym = (2.0 * h_opt / c_pile_const) * np.sqrt(np.pi / (4.0 * MI_ME))
assert abs(u_opt**3 + 4 * u_opt**2 - 2 * u_opt - 4) < 1e-13
assert abs(ratio_pile_exist_asym - 1.60454) < 1e-4
print(f"Exact cubic root u_opt = beta_tot^opt = {u_opt:.8f}, h(u_opt) = {h_opt:.8f}")
print(f"  => beta_i^opt(tau=1) = {u_opt/2:.5f}, (tau=2) = {u_opt/1.5:.5f}, (tau=0.5) = {u_opt/3:.5f}")
print(f"Leading large-A_e (sig_eps->0) asymptotic shift (tau=Z=1): beta_e^low,exist / beta_e^iso -> {shift_low_tau1_asym:.3f} * c^2")
print(f"Leading large-A_e (sig_eps->0) pile-up/exist ratio       : beta_e^low,pile / beta_e^low,exist -> {ratio_pile_exist_asym:.4f}")
print(f"Leading large-A_e min-imbalance coeffs                   : sig_min,exist ~ {sig_min_coeff_ex_asym:.4f}*c*Z/sqrt(tau+Z), "
      f"sig_min,pile ~ {sig_min_coeff_pu_asym:.4f}*c*Z/sqrt(tau+Z)")

# 3b) Verify general (tau_nl^+ - tau_nl^-) identity (equal-tau invariance), Bernoulli RK4, & Phase II vs Phase III
k_grid = np.geomspace(1e-2, np.sqrt(MI_ME), 450)
lnk = np.log(k_grid)
w_b05 = solve_kaw_curve(k_grid, beta_i=0.5, tau=1.0, itef=False)
wr_05 = w_b05.real
gw_05 = -w_b05.imag / wr_05
dlnchi_05 = np.gradient(np.log(wr_05), lnk)
chi_n05 = wr_05 / wr_05[0]

# Equal-tau_nl check: integrate coupled (Pi_E, Pi_H) with tau_nl^+ = tau_nl^- = 2/omega_r -> sig/chi stays constant!
PiE, PiH = 1.0, 0.05  # small sig0 so sig stays < 1 everywhere
max_equal_tau_err = 0.0
for j in range(len(k_grid) - 1):
    dl = lnk[j + 1] - lnk[j]
    gm = 0.5 * (gw_05[j] + gw_05[j + 1])
    fac = np.exp(-4.0 * gm * dl)
    PiE *= fac
    PiH *= fac
    sig_cur = chi_n05[j + 1] * PiH / PiE
    max_equal_tau_err = max(max_equal_tau_err, abs(sig_cur / chi_n05[j + 1] - 0.05))
assert max_equal_tau_err < 1e-14 and PiE < 0.05  # strong damping, zero imbalance shift!
print(f"Equal-tau_nl invariance check (Pi_E damped to {PiE:.4e}): max |sig/chi - sig_eps| = {max_equal_tau_err:.2e}")

# Bernoulli closed-form vs RK4 in Phase I (sig0 = 0.20, c = 1.5)
c_test = 1.5
Fk_05, xk_05, fmax_05, sex_05, fpu_05, spu_05, _ = evaluate_hb_functional(k_grid, wr_05, gw_05, c_val=c_test)
sig0_p1 = 0.20
dx_05 = np.zeros_like(k_grid)
dx_05[1:] = 0.5 * (gw_05[:-1] + gw_05[1:]) * np.diff(lnk) * 2.0 * c_test
integ_05 = chi_n05 * np.exp(-xk_05)
cum_int = np.zeros_like(k_grid)
cum_int[1:] = np.cumsum(0.5 * (integ_05[:-1] + integ_05[1:]) * dx_05[1:])
sig_exact = 1.0 / ((np.exp(xk_05) / chi_n05) * (1.0 / sig0_p1 + cum_int))
sig_rk4 = np.zeros_like(k_grid)
sig_rk4[0] = sig0_p1
for j in range(len(k_grid) - 1):
    dl = lnk[j + 1] - lnk[j]
    s = sig_rk4[j]
    k1 = dlnchi_05[j] * s - 2 * c_test * gw_05[j] * s * (1 + s)
    dm = 0.5 * (dlnchi_05[j] + dlnchi_05[j + 1])
    gm = 0.5 * (gw_05[j] + gw_05[j + 1])
    k2 = dm * (s + 0.5 * dl * k1) - 2 * c_test * gm * (s + 0.5 * dl * k1) * (1 + s + 0.5 * dl * k1)
    k3 = dm * (s + 0.5 * dl * k2) - 2 * c_test * gm * (s + 0.5 * dl * k2) * (1 + s + 0.5 * dl * k2)
    k4 = dlnchi_05[j + 1] * (s + dl * k3) - 2 * c_test * gw_05[j + 1] * (s + dl * k3) * (1 + s + dl * k3)
    sig_rk4[j + 1] = s + (dl / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
rk4_err = float(np.max(np.abs(sig_exact - sig_rk4)))
assert rk4_err < 1e-4
print(f"Exact Bernoulli closed-form vs RK4 ODE max error (Phase I): {rk4_err:.2e}")


def trace_Eplus_near_kHB(sig0):
    inv_sig = (np.exp(xk_05) / chi_n05) * (1.0 / sig0 + cum_int)
    sig_arr = 1.0 / inv_sig
    idx_hit = int(np.where(sig_arr >= 1.0)[0][0])
    s_sub = sig_arr[:idx_hit]
    dlnPi = -0.5 * ((1 + s_sub[:-1]**2) / (1 - s_sub[:-1]) + (1 + s_sub[1:]**2) / (1 - s_sub[1:])) * dx_05[1:idx_hit]
    lnPi = np.concatenate([[0.0], np.cumsum(dlnPi)])
    Ep_factor = np.exp((2.0 / 3.0) * lnPi) * ((1.0 + s_sub)**(4.0 / 3.0)) / ((1.0 - s_sub)**(2.0 / 3.0))
    return float(Ep_factor[-1] / Ep_factor[-6]), float(dlnchi_05[idx_hit] / (8.0 * c_test * gw_05[idx_hit]))


ratio_p2, crit_p2 = trace_Eplus_near_kHB(0.38)
ratio_p3, crit_p3 = trace_Eplus_near_kHB(0.70)
assert crit_p2 < 1.0 and ratio_p2 < 1.0
assert crit_p3 > 1.0 and ratio_p3 > 1.0
print(f"Phase II check (sig=0.38, d_chi/(8c g/w)={crit_p2:.3f} < 1): E^+_near / E^+_mid = {ratio_p2:.3f} (< 1, absorbed!)")
print(f"Phase III check (sig=0.70, d_chi/(8c g/w)={crit_p3:.3f} > 1): E^+_near / E^+_mid = {ratio_p3:.3f} (> 1, pile-up!)")

# 3c) Finite-A_e vs Leading Asymptotic Low-beta_e Table + Honest Adkins+2025 Comparison
print("\nLow-beta_e Threshold Comparison [beta_e * (m_i/m_e), tau=Z=1]:")
print("  Columns: Leading large-A_e asym | Exact 2-stage transcendental | Exact KREHM | Exact 2-species GK")
bn_grid = np.geomspace(1.0, 1200.0, 72)
gk_low = []
kr_low = []
for bn in bn_grid:
    wg = solve_kaw_curve(k_grid, bn / MI_ME, tau=1.0, itef=False)
    wk = solve_krehm_curve(k_grid, bn, tau=1.0)
    gk_low.append((wg.real, -wg.imag / wg.real))
    kr_low.append((wk.real, -wk.imag / wk.real))

print(f"{'c':>3s} {'sig':>4s} {'iso':>5s} | {'Asym ex/pu (r)':>18s} | {'2st-ex ex/pu (r)':>18s} | "
      f"{'KREHM ex/pu (r)':>18s} | {'GK ex/pu (r)':>18s} | {'GK/iso':>6s}")
for c_val in [1.0, 1.5, 2.0]:
    gk_ex = np.array([evaluate_hb_functional(k_grid, wr, gw, c_val)[3] for wr, gw in gk_low])
    gk_pu = np.array([evaluate_hb_functional(k_grid, wr, gw, c_val)[5] for wr, gw in gk_low])
    kr_ex = np.array([evaluate_hb_functional(k_grid, wr, gw, c_val)[3] for wr, gw in kr_low])
    kr_pu = np.array([evaluate_hb_functional(k_grid, wr, gw, c_val)[5] for wr, gw in kr_low])
    gk_ex_f = np.where(np.isfinite(gk_ex), gk_ex, 2.0)
    gk_pu_f = np.where(np.isfinite(gk_pu), gk_pu, 2.0)
    kr_ex_f = np.where(np.isfinite(kr_ex), kr_ex, 2.0)
    kr_pu_f = np.where(np.isfinite(kr_pu), kr_pu, 2.0)
    im_ge, im_gp = int(np.argmin(gk_ex_f)), int(np.argmin(gk_pu_f))
    im_ke, im_kp = int(np.argmin(kr_ex_f)), int(np.argmin(kr_pu_f))

    def interp_bn(arr, im, target):
        sub = arr[:im + 1]
        bsub = bn_grid[:im + 1]
        if np.min(sub) > target:
            return np.nan
        return float(np.exp(np.interp(target, sub[::-1], np.log(bsub[::-1]))))

    for sig in [0.8, 0.6]:
        b_iso = 1.0 / (sig**2)
        pref = np.pi * (c_val**2) / 4.0
        b_as_ex = pref / (sig * c_exist_const)**2
        b_as_pu = pref / (sig * c_pile_const)**2
        Ae_ex = brentq(lambda A: A * (2.0 * np.exp(-0.5 + 1.0 / A) - 1.0) - 1.0 - 1.0 / sig, 2.0001, 1e5)
        Ae_pu = brentq(lambda A: A * (1.5 * np.exp(-0.25 + 1.0 / A) - 1.0) - 1.0 - 1.0 / sig, 4.0001, 1e5)
        b_2s_ex, b_2s_pu = pref * Ae_ex**2, pref * Ae_pu**2
        k_ex, k_pu = interp_bn(kr_ex_f, im_ke, sig), interp_bn(kr_pu_f, im_kp, sig)
        g_ex, g_pu = interp_bn(gk_ex_f, im_ge, sig), interp_bn(gk_pu_f, im_gp, sig)
        assert abs(b_as_ex / b_iso - shift_low_tau1_asym * c_val**2) < 1e-6
        if c_val == 1.0 and sig == 0.8:
            assert 17.0 < g_ex < 19.0 and 33.0 < g_pu < 36.0
        if c_val == 2.0 and sig == 0.8:
            assert 65.0 < g_ex < 72.0 and 58.0 < k_ex < 64.0

        def fmt_pair(a, b):
            if np.isfinite(a) and np.isfinite(b):
                return f"{a:5.1f}/{b:5.1f}({b/a:.2f})"
            if np.isfinite(a):
                return f"{a:5.1f}/  -  ( - )"
            return "  -  /  -  ( - )"

        print(f"{c_val:3.1f} {sig:4.1f} {b_iso:5.2f} | {fmt_pair(b_as_ex, b_as_pu):>18s} | "
              f"{fmt_pair(b_2s_ex, b_2s_pu):>18s} | {fmt_pair(k_ex, k_pu):>18s} | "
              f"{fmt_pair(g_ex, g_pu):>18s} | {g_ex/b_iso:6.2f}")

# Check convergence of exact 2-stage transcendental root to asymptotic limit as sig_eps -> 0
print("Convergence of exact 2-stage transcendental root to leading large-A_e limit (c=1.0, tau=Z=1):")
for sig in [0.8, 0.6, 0.3, 0.1, 0.03]:
    b_iso = 1.0 / sig**2
    Ae_ex = brentq(lambda A: A * (2.0 * np.exp(-0.5 + 1.0 / A) - 1.0) - 1.0 - 1.0 / sig, 2.0001, 1e6)
    Ae_pu = brentq(lambda A: A * (1.5 * np.exp(-0.25 + 1.0 / A) - 1.0) - 1.0 - 1.0 / sig, 4.0001, 1e6)
    b_ex, b_pu = (np.pi / 4.0) * Ae_ex**2, (np.pi / 4.0) * Ae_pu**2
    print(f"  sig_eps={sig:4.2f}: A_e^ex={Ae_ex:7.2f}, beta_ex/beta_iso={b_ex/b_iso:6.3f} (asym 17.301), "
          f"beta_pu/beta_ex={b_pu/b_ex:.4f} (asym 1.6045)")
assert abs(b_ex / b_iso - shift_low_tau1_asym) / shift_low_tau1_asym < 0.02
assert abs(b_pu / b_ex - ratio_pile_exist_asym) / ratio_pile_exist_asym < 0.005

# 3d) Co-propagating KAW closure diagnostic at calibrated c=2.0 (explaining Adkins+2025 disagreement!)
print("\nDirect comparison with Adkins, Meyrand & Squire (2025, arXiv:2504.16177, Sec. III.3, Figs. 10-11):")
print("  Paper places sig_eps=0.8 intermediate regime at 1.0 <= beta_e*(m_i/m_e) <= 16.5 (barrier-like fluxes above 16.5).")
print("  Visual Fig. 11 high-beta_e plateau of H/W is approached near 16.5-33.3 (sig=0.8) and 67.2-135.5 (sig=0.6).")
print("  Pure LGS07 model disagrees: calibrated c=2.0 onset is 60.9 (KREHM) / 68.3 (GK) for sig=0.8 (~3.7-4.1x above 16.5);")
print("  even uncalibrated c=1.0 onset is 17.5 (KREHM) / 18.0 (GK), leaving all of [1.0, 16.5] in unblocked Phase I.")

print("\nCo-propagating KAW closure diagnostic at calibrated c=2.0 (tau=1, exact KREHM & GK):")
k_diag = np.geomspace(1e-2, np.sqrt(MI_ME), 260)
bn_diag = np.geomspace(1.0, 400.0, 36)
kr_diag = [solve_krehm_curve(k_diag, bn, tau=1.0) for bn in bn_diag]
kr_diag = [(w.real, -w.imag / w.real) for w in kr_diag]
bi_diag = np.geomspace(0.2, 8.0, 20)
gk_hi_diag = [solve_kaw_curve(k_diag, b, tau=1.0, itef=False) for b in bi_diag]
gk_hi_diag = [(w.real, -w.imag / w.real) for w in gk_hi_diag]

for ac in [0.0, 0.1, 0.3, 0.5, 1.0]:
    sc_low = np.array([find_sig_crit_general(k_diag, wr, gw, 2.0, ac) for wr, gw in kr_diag])
    sc_low_f = np.where(np.isfinite(sc_low), sc_low, 2.0)
    bn80 = float(np.exp(np.interp(0.8, sc_low_f[::-1], np.log(bn_diag[::-1])))) if np.min(sc_low_f) <= 0.8 else np.nan
    bn60 = float(np.exp(np.interp(0.6, sc_low_f[::-1], np.log(bn_diag[::-1])))) if np.min(sc_low_f) <= 0.6 else np.nan
    sc_hi = np.array([find_sig_crit_general(k_diag, wr, gw, 2.0, ac) for wr, gw in gk_hi_diag])
    sc_hi_f = np.where(np.isfinite(sc_hi), sc_hi, 2.0)
    im_hi = int(np.argmin(sc_hi_f))
    if np.max(sc_hi_f[im_hi:]) >= 0.8:
        bup80 = float(np.exp(np.interp(0.8, sc_hi_f[im_hi:], np.log(bi_diag[im_hi:]))))
        bup_s = f"{bup80:.2f}"
    else:
        bup_s = ">8.0"
    print(f"  alpha_co={ac:.1f}: KREHM onset beta_e*(m_i/m_e) = {bn80:5.2f} (sig=0.8), {bn60:6.2f} (sig=0.6) "
          f"| high-beta_i sig_min={sc_hi_f[im_hi]:.3f}, beta_i^up(sig=0.8)={bup_s}")
assert bn80 < 2.0
g0_diag = gamma0(0.5 * k_diag**2)
kr_iso_diag = [
    (np.sqrt(0.5 * k_diag**2 * (1.0 + 1.0 / (1.0 - g0_diag)) / (1.0 + k_diag**2 / bn)), gw)
    for bn, (_, gw) in zip(bn_diag, kr_diag)
]
sc_iso_1 = np.array([find_sig_crit_general(k_diag, v, gw, 2.0, 1.0) for v, gw in kr_iso_diag])
bn80_iso = float(np.exp(np.interp(0.8, sc_iso_1[::-1], np.log(bn_diag[::-1]))))
bn60_iso = float(np.exp(np.interp(0.6, sc_iso_1[::-1], np.log(bn_diag[::-1]))))
print(f"  [Check] alpha_co=1.0 with isothermal v_ph(k): onset = {bn80_iso:.2f} (sig=0.8, iso=1.56), {bn60_iso:.2f} (sig=0.6, iso=2.78)")
assert 1.56 < bn80_iso < 3.0 and 2.78 < bn60_iso < 5.0

# 3e) Full Finite-beta_i Phase Boundary Table (tau=1, c=1.0, 1.5, 2.0) + 2-Stage Master Formula & Synergy
print("\nExact 2-Species GK Phase Boundaries (tau=1.0) & 2-Stage Analytical Master Formula (c=1.5):")
betas_tab = [0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 2.5, 3.0, 5.0]
w_cache_full = {}
w_cache_itef = {}
for b in betas_tab:
    w_cache_full[b] = solve_kaw_curve(k_grid, b, tau=1.0, itef=False)
    w_cache_itef[b] = solve_kaw_curve(k_grid, b, tau=1.0, itef=True)

print(f"{'beta_i':>6s} | {'c=1.0 ex/pu':>13s} | {'c=1.5 ex/pu':>13s} | {'c=2.0 ex/pu':>13s} | "
      f"{'F_full':>6s} {'F_2st':>6s} {'F_eOnl':>6s} {'F_iOnl':>6s} {'I_ion':>6s}")
max_2st_err = 0.0
for b in betas_tab:
    wf = w_cache_full[b]
    wi = w_cache_itef[b]
    wr = wf.real
    gw = -wf.imag / wr
    gw_i = np.maximum(-wi.imag / wi.real, 0.0)
    gw_e = np.maximum(gw - gw_i, 0.0)
    I_ion = float(np.trapezoid(gw_i[k_grid <= 12.0], lnk[k_grid <= 12.0]))

    res_c = {}
    for cv in [1.0, 1.5, 2.0]:
        _, _, fm, sex, fp, spu, _ = evaluate_hb_functional(k_grid, wr, gw, c_val=cv)
        res_c[cv] = (fm, sex, fp, spu)

    _, _, f_eonly, _, _, _, _ = evaluate_hb_functional(k_grid, wr, gw_e, c_val=1.5)
    _, _, f_ionly, _, _, _, _ = evaluate_hb_functional(k_grid, wr, gw_i, c_val=1.5)
    Ae = A_e_exact(b, tau=1.0, c_val=1.5)
    f_2st = max(1.0, np.exp(-3.0 * I_ion) * Ae * (2.0 * np.exp(-0.5 + 1.0 / Ae) - 1.0) - 1.0) if Ae > 2.0 else 1.0
    if 0.02 <= b <= 3.0:
        max_2st_err = max(max_2st_err, abs(f_2st - res_c[1.5][0]) / res_c[1.5][0])

    def pair_str(sex, spu):
        s1 = f"{sex:.3f}" if np.isfinite(sex) else "  -  "
        s2 = f"{spu:.3f}" if np.isfinite(spu) else "  -  "
        return f"{s1}/{s2}"

    print(f"{b:6.3f} | {pair_str(res_c[1.0][1], res_c[1.0][3]):>13s} | "
          f"{pair_str(res_c[1.5][1], res_c[1.5][3]):>13s} | "
          f"{pair_str(res_c[2.0][1], res_c[2.0][3]):>13s} | "
          f"{res_c[1.5][0]:6.3f} {f_2st:6.3f} {f_eonly:6.3f} {f_ionly:6.2f} {I_ion:6.4f}")

assert max_2st_err < 0.09
wf3, wi3 = w_cache_full[3.0], w_cache_itef[3.0]
gw3 = -wf3.imag / wf3.real
gw3_i = np.maximum(-wi3.imag / wi3.real, 0.0)
gw3_e = np.maximum(gw3 - gw3_i, 0.0)
f3_all = evaluate_hb_functional(k_grid, wf3.real, gw3, 1.5)[2]
f3_e = evaluate_hb_functional(k_grid, wf3.real, gw3_e, 1.5)[2]
f3_i = evaluate_hb_functional(k_grid, wf3.real, gw3_i, 1.5)[2]
assert f3_all <= 1.001 and f3_e > 2.0 and f3_i > 15.0
print(f"2-stage master formula max relative error across beta_i in [0.02, 3.0]: {100*max_2st_err:.2f}%")
print(f"Synergy verified at beta_i=3.0 (c=1.5): F_full={f3_all:.4f} (NO HB), while F_eOnly={f3_e:.2f}, F_iOnly={f3_i:.2f}!")

# 3f) Temperature-ratio tau scan of closed HB domain (exact 2-species GK vs 2-stage vs large-A_e asym)
print("\nTemperature-ratio tau dependence of closed HB domain (exact 2-species GK):")
b_scan = np.geomspace(4e-3, 10.0, 36)
tau_curves = {}
for tau in [0.5, 1.0, 2.0, 3.0]:
    kg_t = np.geomspace(1e-2, np.sqrt(MI_ME * tau), 280)
    tau_curves[tau] = (kg_t, [solve_kaw_curve(kg_t, b, tau=tau, itef=False) for b in b_scan])

for c_val in [1.0, 1.5, 2.0]:
    for tau in [0.5, 1.0, 2.0, 3.0]:
        kg_t, wt_list = tau_curves[tau]
        sc_ex, sc_pu = [], []
        for wt in wt_list:
            _, _, _, sx, _, sp, _ = evaluate_hb_functional(kg_t, wt.real, -wt.imag / wt.real, c_val=c_val)
            sc_ex.append(sx if np.isfinite(sx) else 2.0)
            sc_pu.append(sp if np.isfinite(sp) else 2.0)
        sc_ex, sc_pu = np.array(sc_ex), np.array(sc_pu)
        im = int(np.argmin(sc_ex))
        smin = sc_ex[im]
        smin_asym = sig_min_coeff_ex_asym * c_val / np.sqrt(tau + 1.0)
        Ae_opt = A_e_exact(u_opt / (1.0 + 1.0 / tau), tau=tau, c_val=c_val)
        f_opt_2st = Ae_opt * (2.0 * np.exp(-0.5 + 1.0 / Ae_opt) - 1.0) - 1.0
        smin_2st = 1.0 / f_opt_2st if f_opt_2st > 1.0 else np.nan
        sc_lgs = 2 * smin / (1 + smin**2)

        def interp_window(arr, target):
            ok = np.where(arr <= target)[0]
            if len(ok) == 0:
                return (np.nan, np.nan)
            i0, i1 = int(ok[0]), int(ok[-1])
            blo = b_scan[i0] if i0 == 0 else float(np.exp(np.interp(target, [arr[i0], arr[i0 - 1]], [np.log(b_scan[i0]), np.log(b_scan[i0 - 1])])))
            bhi = b_scan[i1] if i1 == len(b_scan) - 1 else float(np.exp(np.interp(target, [arr[i1], arr[i1 + 1]], [np.log(b_scan[i1]), np.log(b_scan[i1 + 1])])))
            return (blo, bhi)

        w80_ex = interp_window(sc_ex, 0.8)
        w80_pu = interp_window(sc_pu, 0.8)
        assert abs(smin / smin_asym - 1.0) < 0.08
        pu_str = f"[{w80_pu[0]:.4f}, {w80_pu[1]:.2f}]" if np.isfinite(w80_pu[0]) else "   none     "
        print(f"  c={c_val:.1f}, tau={tau:3.1f}: sig_min={smin:.3f} (2st={smin_2st:.3f}, asym={smin_asym:.3f}, sig_c^LGS={sc_lgs:.3f}) "
              f"at beta_i={b_scan[im]:.2f} | sig=0.8 ex:[{w80_ex[0]:.4f},{w80_ex[1]:.2f}] pu:{pu_str}")

# ==============================================================================
# SECTION 4: PROPOSITION 3 — TRANSITION-RANGE ELSASSER MATCHING
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: Proposition 3 — Transition-Range Energy Drop R_TK & High-Freq Break k_perp,2")
print("=" * 78)

for a_minus, lbl in [(5.0 / 3.0, "alpha_- = 5/3"), (1.5, "alpha_- = 3/2")]:
    print(f"  [{lbl}] (using McIntyre+2025 Fig. 6a visually digitized alpha_T: 3.50 -> 4.03):")
    for sig_c in [0.70, 0.75, 0.80, 0.85, 0.90]:
        rE = (1.0 + sig_c) / (1.0 - sig_c)
        k2_k1_low = rE ** (1.0 / (3.50 - a_minus))
        k2_k1_hi = rE ** (1.0 / (4.03 - a_minus))
        drop_pct = 100.0 * (1.0 - k2_k1_hi / k2_k1_low)
        r_tk = 1.0 - sig_c
        net_exp_40 = 0.25 - 1.0 / (4.03 - a_minus)
        print(f"    |sigma_c|={sig_c:.2f}: R_TK = {r_tk:.2f}, k2/k1 = {k2_k1_low:.2f} -> {k2_k1_hi:.2f} "
              f"(drop = {drop_pct:.1f}%), net |sig_c| exp(aT=4.03) = {net_exp_40:+.3f}")
drop_080 = 100.0 * (1.0 - (9.0**(1.0 / (4.03 - 5.0 / 3.0))) / (9.0**(1.0 / (3.50 - 5.0 / 3.0))))
assert 18.0 <= drop_080 <= 26.0

# ==============================================================================
# SECTION 5: PROPOSITION 4 — SHEAR-SUPPRESSED TEARING & MULTI-SPACECRAFT CHECKS
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 5: Proposition 4 — Shear-Suppressed Tearing Bounds & Spacecraft Checks")
print("=" * 78)

# 5a) Exact algebraic verification of lambda_D / rho_s = 1 ceiling under both conventions
max_err_fixed_Ldi = 0.0
max_err_fixed_Lrhos = 0.0
max_err_scale_invar = 0.0
for CD in [1.0, 4.7]:
    for L_di in [1e3, 1e4, 1e5]:
        for tau in [0.5, 1.0, 2.0]:
            for Z in [1.0, 2.0]:
                for M in [0.1, 0.3, 0.7, 1.0]:
                    # Fixed L_perp / d_i: lambda_D / rho_s ~ beta_e^(-5/18) * M^(4/9) => beta_e^rec ~ M^(8/5)
                    be_Ldi = (
                        2.0 * (CD**(18.0 / 5.0)) * (L_di**(2.0 / 5.0))
                        * ((Z / MI_ME)**(4.0 / 5.0)) * ((1.0 + tau / Z)**(4.0 / 5.0))
                        * (M**(8.0 / 5.0))
                    )
                    de_over_di = np.sqrt(Z / MI_ME)
                    rhos_over_di = np.sqrt(be_Ldi / 2.0)
                    lamD_over_di = CD * (L_di**(1.0 / 9.0)) * ((de_over_di * rhos_over_di)**(4.0 / 9.0)) * ((1.0 + tau / Z)**(2.0 / 9.0)) * (M**(4.0 / 9.0))
                    max_err_fixed_Ldi = max(max_err_fixed_Ldi, abs(lamD_over_di / rhos_over_di - 1.0))

                    # Check invariance of normalized ceiling ratio if dispersive threshold is rho_eff = f(tau,Z)*rho_s
                    f_disp = np.sqrt(1.0 + tau / Z)  # e.g., sqrt(rho_s^2 + rho_i^2/2) / rho_s
                    be_Ldi_eff_M = be_Ldi * (f_disp**(-18.0 / 5.0))
                    be_Ldi_eff_0 = (
                        2.0 * (CD**(18.0 / 5.0)) * (L_di**(2.0 / 5.0))
                        * ((Z / MI_ME)**(4.0 / 5.0)) * ((1.0 + tau / Z)**(4.0 / 5.0))
                        * (f_disp**(-18.0 / 5.0))
                    )
                    max_err_scale_invar = max(max_err_scale_invar, abs(be_Ldi_eff_M / be_Ldi_eff_0 - M**(8.0 / 5.0)))

                    # Artificially fixed L_perp / rho_s: lambda_D / rho_s ~ beta_e^(-2/9) * M^(4/9) => beta_e^rec ~ M^2
                    L_rhos = L_di
                    be_Lrhos = (
                        2.0 * (CD**(9.0 / 2.0)) * (L_rhos**0.5)
                        * (Z / MI_ME) * (1.0 + tau / Z) * (M**2)
                    )
                    de_over_rhos = np.sqrt(2.0 * Z / (be_Lrhos * MI_ME))
                    lamD_over_rhos = CD * (L_rhos**(1.0 / 9.0)) * (de_over_rhos**(4.0 / 9.0)) * ((1.0 + tau / Z)**(2.0 / 9.0)) * (M**(4.0 / 9.0))
                    max_err_fixed_Lrhos = max(max_err_fixed_Lrhos, abs(lamD_over_rhos - 1.0))

assert max_err_fixed_Ldi < 1e-14
assert max_err_fixed_Lrhos < 1e-14
assert max_err_scale_invar < 1e-14
print(f"Exact ceiling identity checks: fixed L_perp/d_i (exp 8/5) err={max_err_fixed_Ldi:.2e}, "
      f"fixed L_perp/rho_s (exp 2) err={max_err_fixed_Lrhos:.2e}, "
      f"rho_eff-invariance err={max_err_scale_invar:.2e}")

# 5b) Primary fixed L_perp/d_i ceilings (exponent 8/5) + fixed L_perp/rho_s comparison (exponent 2)
print("\nPrimary shear-suppressed reconnection ceilings at fixed L_perp/d_i [beta_e^rec(|sigma_c|, tau) / beta_e^rec(0, tau)]:")
print("  Case A (tau_sheet ~ tau_nl^-): [S_shear^max]^(8/5)")
print("  Case B (tau_sheet ~ tau_nl^+ ~ tau_nl^-/(1-r_A)): [1 + r_A^min * tau/Z]^(-8/5)")
for sig_c in [0.0, 0.4, 0.7, 0.85, 0.95]:
    smax = np.sqrt(1.0 - sig_c**2)
    rA_min = (1.0 - smax) / (1.0 + smax)
    vals = []
    for tau in [0.5, 1.0, 2.0]:
        S_max = 2.0 * smax / ((1.0 + tau) + (1.0 - tau) * smax)
        A85 = S_max ** (8.0 / 5.0)
        B85 = (1.0 + rA_min * tau) ** (-8.0 / 5.0)
        vals.append(f"tau={tau:.1f}: A={A85:.4f} ({1.0/A85:5.2f}x), B={B85:.4f} ({1.0/B85:4.2f}x)")
    print(f"  |sigma_c|={sig_c:.2f} (r_A^min={rA_min:.3f}) -> " + " | ".join(vals))

smax_85 = np.sqrt(1.0 - 0.85**2)
S_85 = 2.0 * smax_85 / (3.0 - smax_85)
rA_min_85 = (1.0 - smax_85) / (1.0 + smax_85)
smax_95 = np.sqrt(1.0 - 0.95**2)
S_95 = 2.0 * smax_95 / (3.0 - smax_95)
rA_min_95 = (1.0 - smax_95) / (1.0 + smax_95)

# Primary fixed L_perp/d_i (exponent 8/5) assertions
red_A85_085 = 1.0 / (S_85 ** (8.0 / 5.0))
red_B85_085 = 1.0 / ((1.0 + 2.0 * rA_min_85) ** (-8.0 / 5.0))
red_A85_095 = 1.0 / (S_95 ** (8.0 / 5.0))
red_B85_095 = 1.0 / ((1.0 + 2.0 * rA_min_95) ** (-8.0 / 5.0))
assert abs(red_A85_085 - 3.9171) < 1e-3
assert abs(red_B85_085 - 2.1636) < 1e-3
assert abs(red_A85_095 - 10.3317) < 1e-3
assert abs(red_B85_095 - 3.1492) < 1e-3

# Comparison remark: artificially fixed L_perp/rho_s (exponent 2)
red_A2_085 = 1.0 / (S_85 ** 2.0)
red_B2_085 = 1.0 / ((1.0 + 2.0 * rA_min_85) ** (-2.0))
red_A2_095 = 1.0 / (S_95 ** 2.0)
red_B2_095 = 1.0 / ((1.0 + 2.0 * rA_min_95) ** (-2.0))
assert abs(red_A2_085 - 5.5106) < 1e-3
assert abs(red_B2_085 - 2.6240) < 1e-3
assert abs(red_A2_095 - 18.5231) < 1e-3
assert abs(red_B2_095 - 4.1951) < 1e-3
print(f"  [Comparison if L_perp/rho_s held fixed instead (exp 2), tau=2]: "
      f"|sigma_c|=0.85 -> A={1/red_A2_085:.4f} ({red_A2_085:.2f}x), B={1/red_B2_085:.4f} ({red_B2_085:.2f}x); "
      f"|sigma_c|=0.95 -> A={1/red_A2_095:.4f} ({red_A2_095:.2f}x), B={1/red_B2_095:.4f} ({red_B2_095:.2f}x)")

# 5c) Vech et al. (2018, Table 1) covariance check retaining exact sqrt(1+tau/Z) from Mallet+2025 Eq. (1.2)
betas_w = np.geomspace(0.1, 3.0, 200)
tau_w = betas_w ** 0.317
beta_e_w = betas_w / tau_w
lam_D_vech = beta_e_w ** (2.0 / 9.0)  # fixed L_perp/d_i scaling of Vech+2018 tau-stripped lambda_D / d_i
s_vech = float(np.polyfit(np.log(betas_w), np.log(lam_D_vech), 1)[0])
s_vech_fixed_Lrhos = float(np.polyfit(np.log(betas_w), np.log(beta_e_w ** (5.0 / 18.0)), 1)[0])
obs_lamD_di_slope = 0.046 - (-0.107)  # Table 1: slope(f_b/f_lamD) - slope(f_b/f_di) = +0.153
assert abs(s_vech - obs_lamD_di_slope) < 0.002
print("\nVech et al. (2018, arXiv:1803.00065) Table 1 covariance check retaining Mallet+2025 Eq.(1.2) sqrt(1+tau/Z) prefactor:")
print(f"  Fixed L_perp/d_i lam_D_vech/d_i ~ beta_i^{s_vech:+.3f} vs Table 1 implied slope +{obs_lamD_di_slope:.3f} "
      f"(fixed L_perp/rho_s gives {s_vech_fixed_Lrhos:+.3f})")
print("  (obs f_b/f_lamD full=+0.046, steep subset=-0.0002; ratio f_b/f_lamD_vech is independent of L_perp convention)")
for rA in [0.0, 0.5, 0.95]:
    lam_m25 = lam_D_vech * ((np.sqrt(1.0 + tau_w) / (1.0 + rA * tau_w)) ** (4.0 / 9.0))
    s_m25 = float(np.polyfit(np.log(betas_w), np.log(lam_m25), 1)[0])
    print(f"    r_A={rA:.2f}: lam_D(r_A,tau)/d_i ~ beta_i^{s_m25:+.3f} => predicted f_b/f_lamD_vech slope = {s_vech - s_m25:+.3f}")

# 5d) Bruno & Trenchi (2014) Table 1 (8 fast-wind intervals, 0.42 - 5.3 au)
bt14 = [
    ("MESS 0.42", 0.42, 21.53, 22.58, 586, 670581, -1.58, -2.90, 0.848, 11.8),
    ("MESS 0.56", 0.56,  6.28,  6.25, 604, 218382, -1.58, -3.72, 0.534, 24.7),
    ("WIND 0.99a", 0.99, 3.89,  1.96, 604, 140390, -1.65, -3.26, 0.331, 46.3),
    ("WIND 0.99b", 0.99, 5.93,  3.98, 586, 327533, -1.64, -3.17, 0.387, 20.7),
    ("WIND 0.99c", 0.99, 4.81,  2.58, 632, 242000, -1.69, -3.45, 0.409, 38.7),
    ("ULYS 1.40", 1.40,  2.14,  1.25, 560, 107162, -1.76, -3.58, 0.192, 27.0),
    ("ULYS 3.20", 3.20, 0.737, 0.216, 732,  74060, -1.74, -2.59, 0.096, 49.0),
    ("ULYS 5.30", 5.30, 0.412, 0.087, 766,  48322, -1.68, -2.59, 0.065, 52.2),
]
R_a, fb_a, kb_a, kr_a, bp_a, kb_kr_a, kb_rho_a = [], [], [], [], [], [], []
for lbl, R, B_nT, n_cm3, Vsw, T_K, ir, dr, fb, th in bt14:
    B = B_nT * 1e-9
    n = n_cm3 * 1e6
    vA = B / np.sqrt(MU0 * n * MP_KG)
    vth = np.sqrt(2.0 * KB * T_K / MP_KG)
    Omega = E_C * B / MP_KG
    d_p = vA / Omega / 1e3
    rho_p = vth / Omega / 1e3
    beta_p = (vth / vA)**2
    kb = 2.0 * np.pi * fb / Vsw
    kr = 1.0 / (d_p + rho_p)
    R_a.append(R); fb_a.append(fb); kb_a.append(kb); kr_a.append(kr)
    bp_a.append(beta_p); kb_kr_a.append(kb / kr); kb_rho_a.append(kb * rho_p)

R_a = np.array(R_a)
p_fb = np.polyfit(np.log(R_a), np.log(fb_a), 1)
p_kb = np.polyfit(np.log(R_a), np.log(kb_a), 1)
p_kr = np.polyfit(np.log(R_a), np.log(kr_a), 1)
assert -1.20 < p_fb[0] < -0.95 and -1.20 < p_kb[0] < -1.00
print("\nBruno & Trenchi (2014, arXiv:1404.2191) Table 1 (8 fast-wind intervals, 0.42-5.3 au):")
print(f"  beta_p range = [{min(bp_a):.2f}, {max(bp_a):.2f}] (all inside HB beta_i window!)")
print(f"  Mean k_b*rho_p = {np.mean(kb_rho_a):.3f} +/- {np.std(kb_rho_a):.3f}, "
      f"mean k_b/k_r = {np.mean(kb_kr_a):.3f} +/- {np.std(kb_kr_a):.3f}")
print(f"  Unweighted OLS radial fits: f_b ~ R^{p_fb[0]:.3f}, k_b ~ R^{p_kb[0]:.3f}, k_r ~ R^{p_kr[0]:.3f} "
      "(published weighted fits: -1.09+/-0.11, -1.08+/-0.08, -1.06+/-0.10)")
print("  Dissipation-range slope DR: inner/1au (0.56-1.4 au, high |sig_c|): -3.17 to -3.72 -> "
      "outer (3.2-5.3 au, decayed |sig_c|): -2.59")

elapsed = time.perf_counter() - t0
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
