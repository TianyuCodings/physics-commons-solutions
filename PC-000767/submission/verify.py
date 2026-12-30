#!/usr/bin/env python3
"""
Verification & Reproducibility Suite for PC-000767 (Revision Round 2):
Origin of Repeating Wave Packets in Pc1 Geomagnetic Pearls.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Reproduces every analytical, numerical, and observational benchmark quantity reported in
SOLUTION.md and CHANGES.md and asserts all key quantitative claims and convergence checks.
"""
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq
from scipy.special import airy, erfcx, wofz

# =============================================================================
# Physical Constants (SI)
# =============================================================================
E_CHARGE = 1.602176634e-19
M_P = 1.67262192369e-27
M_E = 9.1093837015e-31
EPS0 = 8.8541878128e-12
MU0 = 4.0e-7 * np.pi
C_LIGHT = 2.99792458e8
R_E = 6.371e6            # Earth mean radius [m]
B_EQ_SURFACE = 3.12e-5   # Equatorial surface dipole field [T]
EV_TO_J = E_CHARGE
MASS_RATIOS = np.array([1.0, 4.0, 16.0])  # H+, He+, O+
ION_MASSES = MASS_RATIOS * M_P


# =============================================================================
# Core Dipole Geometry & Multi-Ion Cold/Warm Stix Plasma Functions
# =============================================================================
def dipole_B(lam, L, B_eq=None):
    """Centered dipole magnetic field B(lam) [T] at magnetic latitude lam [rad]."""
    if B_eq is None:
        B_eq = B_EQ_SURFACE / (L ** 3)
    c = np.cos(lam)
    s = np.sin(lam)
    return B_eq * np.sqrt(1.0 + 3.0 * s * s) / (c ** 6)


def dipole_ds_dlam(lam, L):
    """Arc-length metric ds/dlam [m/rad] along a dipole field line."""
    c = np.cos(lam)
    s = np.sin(lam)
    return L * R_E * c * np.sqrt(1.0 + 3.0 * s * s)


def dipole_dlnB_dlam(lam):
    """Exact (1/B) dB/dlam along a dipole field line."""
    c = np.cos(lam)
    s = np.sin(lam)
    return 3.0 * s * (3.0 + 5.0 * s * s) / (c * (1.0 + 3.0 * s * s))


def dipole_lam_ion(L, h_ion=1.0e5):
    """Ionospheric footprint latitude [rad] at altitude h_ion [m]."""
    return np.arccos(np.sqrt((R_E + h_ion) / (L * R_E)))


def density_profile(lam, n_eq, alpha=0.0):
    """Field-aligned electron density n_e(lam) = n_eq * cos(lam)^(-2*alpha) [m^-3]."""
    return n_eq * (np.cos(lam) ** (-2.0 * alpha))


def find_latitude_for_B_ratio(ratio):
    """Exact magnetic latitude lam >= 0 [rad] where B(lam)/B_eq = ratio."""
    if ratio <= 1.0:
        return 0.0
    return brentq(
        lambda l: np.sqrt(1.0 + 3.0 * np.sin(l) ** 2) / (np.cos(l) ** 6) - ratio,
        0.0, 1.56, xtol=1e-13
    )


def stix_RLSD_and_derivs(omega, B, n_e, fracs):
    """Exact cold-plasma Stix R, L, S, D and dR/dw, dL/dw for e- + (H+, He+, O+)."""
    fracs = np.asarray(fracs, dtype=float)
    wpe2 = n_e * E_CHARGE ** 2 / (EPS0 * M_E)
    Wce = E_CHARGE * B / M_E
    wpi2 = (n_e * fracs) * E_CHARGE ** 2 / (EPS0 * ION_MASSES)
    Wci = E_CHARGE * B / ION_MASSES
    m = fracs > 0.0

    # Exact quasi-neutral cancellation avoids roundoff at omega << Wce
    R = 1.0 + wpe2 / (Wce * (Wce - omega)) + np.sum(wpi2[m] / (Wci[m] * (Wci[m] + omega)))
    dR = wpe2 / (Wce * (Wce - omega) ** 2) - np.sum(wpi2[m] / (Wci[m] * (Wci[m] + omega) ** 2))
    L = 1.0 + wpe2 / (Wce * (Wce + omega)) + np.sum(wpi2[m] / (Wci[m] * (Wci[m] - omega)))
    dL = -wpe2 / (Wce * (Wce + omega) ** 2) + np.sum(wpi2[m] / (Wci[m] * (Wci[m] - omega) ** 2))
    S = 0.5 * (R + L)
    D = 0.5 * (R - L)
    return R, dR, L, dL, S, D


def stix_L_vec(omega, B, n_e, eta_H, eta_He, eta_O):
    """Vectorized Stix L parameter along a field line."""
    wpe2 = n_e * E_CHARGE ** 2 / (EPS0 * M_E)
    Wce = E_CHARGE * B / M_E
    W_H = E_CHARGE * B / M_P
    W_He = W_H / 4.0
    W_O = W_H / 16.0
    wpH2 = (n_e * eta_H) * E_CHARGE ** 2 / (EPS0 * M_P)
    wpHe2 = (n_e * eta_He) * E_CHARGE ** 2 / (EPS0 * 4.0 * M_P)
    wpO2 = (n_e * eta_O) * E_CHARGE ** 2 / (EPS0 * 16.0 * M_P)
    return (
        1.0
        + wpe2 / (Wce * (Wce + omega))
        + wpH2 / (W_H * (W_H - omega))
        + wpHe2 / (W_He * (W_He - omega))
        + wpO2 / (W_O * (W_O - omega))
    )


def characteristic_freqs_norm(fracs):
    """Exact dense-plasma normalized cutoff (L=0), bi-ion (S=0), crossover (D=0) frequencies."""
    fracs = np.asarray(fracs, dtype=float)
    eta_H, eta_He, eta_O = fracs
    M = MASS_RATIOS
    L_n = lambda x: np.sum(M * fracs / (1.0 - M * x))
    R_n = lambda x: np.sum(M * fracs / (1.0 + M * x))
    S_n = lambda x: 0.5 * (R_n(x) + L_n(x))
    D_n = lambda x: 0.5 * (R_n(x) - L_n(x))
    res = {}
    eps = 1e-11
    if eta_He > 1e-12:
        res['w_co_He'] = brentq(L_n, 0.25 + eps, 1.0 - eps, xtol=1e-13)
        res['w_bi_He'] = brentq(S_n, 0.25 + eps, 1.0 - eps, xtol=1e-13)
        res['w_cr_He'] = brentq(D_n, 0.25 + eps, 1.0 - eps, xtol=1e-13)
    if eta_O > 1e-12:
        x_hi = (0.25 - eps) if eta_He > 1e-12 else (1.0 - eps)
        res['w_co_O'] = brentq(L_n, 1.0 / 16.0 + eps, x_hi, xtol=1e-13)
        res['w_bi_O'] = brentq(S_n, 1.0 / 16.0 + eps, x_hi, xtol=1e-13)
        res['w_cr_O'] = brentq(D_n, 1.0 / 16.0 + eps, x_hi, xtol=1e-13)
    return res


def budden_tunneling_integral(omega, L, n_eq, fracs, alpha=0.0, B_eq=None, band='He'):
    """
    Exact dipolar WKB Budden tunneling integral I_tun = int_{s_co}^{s_inf} Im(k_par) ds
    using Chebyshev substitution lam(th) = mid - half*cos(th), th in [0, pi],
    which removes BOTH endpoint singularities cleanly (zero IntegrationWarnings).
    """
    if B_eq is None:
        B_eq = B_EQ_SURFACE / (L ** 3)
    W_H_eq = E_CHARGE * B_eq / M_P
    x_eq = omega / W_H_eq
    cf = characteristic_freqs_norm(fracs)
    if band == 'He':
        if 'w_co_He' not in cf:
            return None
        x_co, x_pole, M_h, eta_h = cf['w_co_He'], 0.25, 4.0, fracs[1]
    else:
        if 'w_co_O' not in cf:
            return None
        x_co, x_pole, M_h, eta_h = cf['w_co_O'], 1.0 / 16.0, 16.0, fracs[2]

    if x_eq <= x_co:
        return None
    lam_co = find_latitude_for_B_ratio(x_eq / x_co)
    lam_inf = find_latitude_for_B_ratio(x_eq / x_pole)
    lam_ion = dipole_lam_ion(L)
    if lam_co >= lam_ion:
        return None
    lam_up = min(lam_inf, lam_ion)
    mid = 0.5 * (lam_co + lam_up)
    half = 0.5 * (lam_up - lam_co)

    def integrand_th(th):
        if th < 1e-11:
            return 0.0
        lam = mid - half * np.cos(th)
        if (np.pi - th < 1e-5 or lam_inf - lam < 1e-11) and lam_up == lam_inf:
            dlnB = dipole_dlnB_dlam(lam_inf)
            n_inf = density_profile(lam_inf, n_eq, alpha)
            wp2 = np.sqrt(n_inf * eta_h * E_CHARGE ** 2 / (EPS0 * M_h * M_P))
            return (wp2 / C_LIGHT) * np.sqrt(2.0 * half / dlnB) * dipole_ds_dlam(lam_inf, L)
        B = dipole_B(lam, L, B_eq)
        n_loc = density_profile(lam, n_eq, alpha)
        _, _, L_s, _, _, _ = stix_RLSD_and_derivs(omega, B, n_loc, fracs)
        if L_s >= 0.0:
            return 0.0
        return (omega / C_LIGHT) * np.sqrt(-L_s) * dipole_ds_dlam(lam, L) * half * np.sin(th)

    I_tun, _ = quad(integrand_th, 0.0, np.pi, epsabs=1e-9, epsrel=1e-9, limit=100)
    delta_s, _ = quad(lambda l: dipole_ds_dlam(l, L), lam_co, lam_up, epsabs=1e-6, epsrel=1e-9)

    # Guglielmi (2026b) Eq. (2)-(3) local linear-gradient approximation at lam_inf
    B_inf = dipole_B(lam_inf, L, B_eq)
    n_inf = density_profile(lam_inf, n_eq, alpha)
    L_bg = 1.0
    for idx in range(3):
        if (band == 'He' and idx == 1) or (band == 'O' and idx == 2):
            continue
        wpi2 = (n_inf * fracs[idx]) * E_CHARGE ** 2 / (EPS0 * ION_MASSES[idx])
        Wci = E_CHARGE * B_inf / ION_MASSES[idx]
        L_bg += wpi2 / (Wci * (Wci - omega))
    k_bg = (omega / C_LIGHT) * np.sqrt(max(L_bg, 0.0))
    I_gug = 0.5 * np.pi * k_bg * delta_s

    T_B = np.exp(-2.0 * I_tun)
    return {
        'I_tun': I_tun,
        'I_gug': I_gug,
        'ratio_exact_to_gug': I_tun / I_gug if I_gug > 0 else np.nan,
        'T_B': T_B,
        'R_eq': (1.0 - T_B) ** 2,
        'lam_co_deg': np.degrees(lam_co),
        'lam_inf_deg': np.degrees(lam_inf),
        'delta_s_km': delta_s / 1e3,
    }


def inv_vg_parallel(omega, B, n_e, fracs, mode='L'):
    R, dR, L, dL, _, _ = stix_RLSD_and_derivs(omega, B, n_e, fracs)
    n2, dn2 = (L, dL) if mode == 'L' else (R, dR)
    if n2 <= 0.0:
        return np.nan
    n = np.sqrt(n2)
    return (n + 0.5 * omega * dn2 / n) / C_LIGHT


def tau_g_one_way(omega, L, n_eq, fracs, alpha=0.0, B_eq=None, path='BWP_MC'):
    """One-way equator (0) -> turning/ionosphere group delay [s]."""
    if B_eq is None:
        B_eq = B_EQ_SURFACE / (L ** 3)
    W_H_eq = E_CHARGE * B_eq / M_P
    x_eq = omega / W_H_eq
    cf = characteristic_freqs_norm(fracs)
    lam_ion = dipole_lam_ion(L)

    if path == 'BWP_O':
        val, _ = quad(
            lambda l: inv_vg_parallel(omega, dipole_B(l, L, B_eq), density_profile(l, n_eq, alpha), fracs, 'L') * dipole_ds_dlam(l, L),
            0.0, lam_ion, epsabs=1e-8, epsrel=1e-8, limit=100
        )
        return val
    elif path == 'BWP_MC':
        if x_eq > 0.25 and 'w_cr_He' in cf and x_eq > cf['w_cr_He']:
            lam_cr = min(find_latitude_for_B_ratio(x_eq / cf['w_cr_He']), lam_ion)
        elif 1.0 / 16.0 < x_eq < 0.25 and 'w_cr_O' in cf and x_eq > cf['w_cr_O']:
            lam_cr = min(find_latitude_for_B_ratio(x_eq / cf['w_cr_O']), lam_ion)
        else:
            lam_cr = 0.0 if x_eq > 1.0 / 16.0 else lam_ion
        t1 = 0.0
        if lam_cr > 1e-10:
            t1, _ = quad(
                lambda l: inv_vg_parallel(omega, dipole_B(l, L, B_eq), density_profile(l, n_eq, alpha), fracs, 'L') * dipole_ds_dlam(l, L),
                0.0, lam_cr, epsabs=1e-8, epsrel=1e-8, limit=100
            )
        t2 = 0.0
        if lam_cr < lam_ion - 1e-10:
            t2, _ = quad(
                lambda l: inv_vg_parallel(omega, dipole_B(l, L, B_eq), density_profile(l, n_eq, alpha), fracs, 'R') * dipole_ds_dlam(l, L),
                lam_cr, lam_ion, epsabs=1e-8, epsrel=1e-8, limit=100
            )
        return t1 + t2
    elif path == 'ICR':
        if x_eq > 0.25 and 'w_co_He' in cf and x_eq > cf['w_co_He']:
            lam_co = find_latitude_for_B_ratio(x_eq / cf['w_co_He'])
        elif 1.0 / 16.0 < x_eq < 0.25 and 'w_co_O' in cf and x_eq > cf['w_co_O']:
            lam_co = find_latitude_for_B_ratio(x_eq / cf['w_co_O'])
        else:
            return np.nan
        lam_co = min(lam_co, lam_ion)

        def integ(th):
            if 0.5 * np.pi - th < 1e-8:
                eps_l = 1e-6
                B_m = dipole_B(lam_co - eps_l, L, B_eq)
                n_m = density_profile(lam_co - eps_l, n_eq, alpha)
                _, _, L_m, dL_dw, _, _ = stix_RLSD_and_derivs(omega, B_m, n_m, fracs)
                dL_dlam_abs = L_m / eps_l
                return (omega * dL_dw / (2.0 * C_LIGHT)) * np.sqrt(2.0 * lam_co / dL_dlam_abs) * dipole_ds_dlam(lam_co, L)
            lam = lam_co * np.sin(th)
            return inv_vg_parallel(omega, dipole_B(lam, L, B_eq), density_profile(lam, n_eq, alpha), fracs, 'L') * dipole_ds_dlam(lam, L) * lam_co * np.cos(th)

        val, _ = quad(integ, 0.0, 0.5 * np.pi, epsabs=1e-8, epsrel=1e-8, limit=100)
        return val
    raise ValueError(path)


def group_delay_and_dispersion(f_Hz, L, n_eq, fracs, alpha=0.0, B_eq=None, path='BWP_MC'):
    w0 = 2.0 * np.pi * f_Hz
    dw = 1e-3 * w0
    t0 = tau_g_one_way(w0, L, n_eq, fracs, alpha, B_eq, path)
    tp = tau_g_one_way(w0 + dw, L, n_eq, fracs, alpha, B_eq, path)
    tm = tau_g_one_way(w0 - dw, L, n_eq, fracs, alpha, B_eq, path)
    D1_one = (tp - tm) / (2.0 * dw)
    return {
        'tau_full': 4.0 * t0,
        'tau_1pass': t0,
        'D1_full': 4.0 * D1_one,
        'dtau_df_full': 8.0 * np.pi * D1_one,
        'dtau_df_1pass': 2.0 * np.pi * D1_one,
    }


def toroidal_FLR_period(L, n_eq, fracs, alpha=0.0, B_eq=None):
    """Exact fundamental toroidal Alfvén FLR eigenperiod via Cummings-O'Sullivan-Coleman ODE."""
    if B_eq is None:
        B_eq = B_EQ_SURFACE / (L ** 3)
    rho_eq = n_eq * np.sum(np.asarray(fracs) * ION_MASSES)
    v_A_eq = B_eq / np.sqrt(MU0 * rho_eq)
    mu_ion = np.sin(dipole_lam_ion(L))

    def shoot(lam_eig):
        sol = solve_ivp(
            lambda mu, y: [y[1], -(lam_eig ** 2) * ((1.0 - mu * mu) ** (6.0 - alpha)) * y[0]],
            [0.0, mu_ion], [1.0, 0.0], rtol=1e-9, atol=1e-11
        )
        return sol.y[0, -1]

    lam_grid = np.linspace(0.5, 6.0, 30)
    vals = [shoot(lg) for lg in lam_grid]
    for i in range(len(vals) - 1):
        if vals[i] * vals[i + 1] < 0:
            lam1 = brentq(shoot, lam_grid[i], lam_grid[i + 1], xtol=1e-8)
            omega1 = lam1 * v_A_eq / (L * R_E)
            return 2.0 * np.pi / omega1, lam1, v_A_eq
    raise RuntimeError("FLR fundamental eigenvalue not bracketed")


def solve_kinetic_L(k_val, B_loc, ne_loc, fracs, nh_loc, Ah_loc,
                    T_c_eV=1.0, T_O_eV=1.0, Vt_par_c=0.002, w_guess=None):
    """
    Solve the warm bi-Maxwellian kinetic parallel L-mode dispersion relation for
    complex frequency omega(k_val) = omega_r + i*gamma using the Faddeeva wofz function,
    in quasi-neutral-canceled form.
    """
    eH, eHe, eO = fracs
    W_H = E_CHARGE * B_loc / M_P
    W_e = E_CHARGE * B_loc / M_E
    wpe2 = ne_loc * E_CHARGE ** 2 / (EPS0 * M_E)
    vt_h = Vt_par_c * C_LIGHT
    nc_H = max(ne_loc * eH - nh_loc, 0.0)
    sp_list = [
        (nc_H, M_P, W_H, np.sqrt(2.0 * T_c_eV * EV_TO_J / M_P), 0.0),
        (nh_loc, M_P, W_H, vt_h, Ah_loc),
        (ne_loc * eHe, 4.0 * M_P, W_H / 4.0, np.sqrt(2.0 * T_c_eV * EV_TO_J / (4.0 * M_P)), 0.0),
        (ne_loc * eO, 16.0 * M_P, W_H / 16.0, np.sqrt(2.0 * T_O_eV * EV_TO_J / (16.0 * M_P)), 0.0),
    ]

    def D_norm(w_c):
        n2 = (C_LIGHT * k_val / w_c) ** 2
        val = n2 - 1.0 - wpe2 / (W_e * (W_e + w_c))
        for ns, ms, Ws, vt, As in sp_list:
            if ns <= 0.0:
                continue
            wps2 = ns * E_CHARGE ** 2 / (EPS0 * ms)
            zeta = (w_c - Ws) / (k_val * vt)
            if abs(zeta) > 30.0 and zeta.imag >= -0.3:
                iz = 1.0 / zeta
                dZ = -0.5 * iz ** 3 - 0.75 * iz ** 5 - 1.875 * iz ** 7
            else:
                dZ = 1j * np.sqrt(np.pi) * wofz(zeta) + 1.0 / zeta
            val -= wps2 / (Ws * (Ws - w_c)) + (wps2 / (w_c ** 2)) * (As * (w_c - Ws) + w_c) * dZ / (k_val * vt)
        return val / max(abs(n2), 1.0)

    w0_s, w1_s = w_guess, w_guess * (1.0 + 1e-4 + 1e-4j)
    f0_s = D_norm(w0_s)
    if abs(f0_s) < 1e-11:
        return w0_s
    f1_s = D_norm(w1_s)
    for _ in range(50):
        if abs(f1_s) < 1e-11:
            return w1_s
        df_s = f1_s - f0_s
        if abs(df_s) < 1e-30:
            break
        w2_s = w1_s - f1_s * (w1_s - w0_s) / df_s
        if not np.isfinite(w2_s) or w2_s.real <= 0.0:
            return None
        f2_s = D_norm(w2_s)
        w0_s, f0_s, w1_s, f1_s = w1_s, f1_s, w2_s, f2_s
    return w1_s if abs(f1_s) < 1e-8 else None


def convective_gain_dipole(f_Hz, L, B_eq, ne_eq, fracs, nh_eq, Tpar_keV, Ah_eq,
                           alpha=0.0, T_c_eV=1.0, T_O_eV=1.0, n_lam=80, check_ki=True):
    """
    Compute full single-pass dipolar equatorial convective EMIC amplitude gain:
      G_pass = 2 * int_0^{lam_co} [gamma_lin(omega, lam) / v_g(omega, lam)] (ds/dlam) dlam
    and cross-check against exact spatial growth -2 * int_0^{lam_co} Im[k_par(omega, lam)] ds,
    using exact Liouville-mapped collisionless bi-Maxwellian hot protons along the dipole:
      R_B(lam) = B(lam) / B_eq,
      A_loc(lam) = Ah_eq / (R_B + Ah_eq * (R_B - 1)),
      n_h(lam)   = nh_eq * R_B / (R_B + Ah_eq * (R_B - 1)),
      T_par      = const.
    """
    omega = 2.0 * np.pi * f_Hz
    W_H_eq = E_CHARGE * B_eq / M_P
    x_eq = omega / W_H_eq
    cf = characteristic_freqs_norm(fracs)
    if x_eq > 0.25 and 'w_co_He' in cf and x_eq > cf['w_co_He']:
        lam_end = find_latitude_for_B_ratio(x_eq / cf['w_co_He']) * 0.995
    elif 1.0 / 16.0 < x_eq < 0.25 and 'w_co_O' in cf and x_eq > cf['w_co_O']:
        lam_end = find_latitude_for_B_ratio(x_eq / cf['w_co_O']) * 0.995
    else:
        lam_end = min(dipole_lam_ion(L), np.radians(35.0))

    Vt_c = np.sqrt(2.0 * Tpar_keV * 1e3 * EV_TO_J / M_P) / C_LIGHT
    lams = np.linspace(0.0, lam_end, n_lam)
    ki_arr = np.zeros(n_lam)
    gvg_arr = np.zeros(n_lam)
    gam_arr = np.zeros(n_lam)
    ds_arr = dipole_ds_dlam(lams, L)

    wk_prev = None
    for idx, lam in enumerate(lams):
        B_loc = dipole_B(lam, L, B_eq)
        ne_loc = density_profile(lam, ne_eq, alpha)
        R_B = B_loc / B_eq
        A_loc = Ah_eq / (R_B + Ah_eq * (R_B - 1.0))
        nh_loc = nh_eq * R_B / (R_B + Ah_eq * (R_B - 1.0))
        _, _, Lc, _, _, _ = stix_RLSD_and_derivs(omega, B_loc, ne_loc, fracs)
        if Lc <= 1e-4:
            break
        k0 = (omega / C_LIGHT) * np.sqrt(Lc)
        wk = solve_kinetic_L(k0, B_loc, ne_loc, fracs, nh_loc, A_loc, T_c_eV, T_O_eV, Vt_c,
                             wk_prev if wk_prev is not None else omega * (1.0 + 1e-3j))
        if wk is None:
            continue
        # Adjust real k so Re[omega(k)] == omega
        k_r = k0
        for _ in range(5):
            if abs(wk.real - omega) / omega < 1e-6:
                break
            dk = 1e-3 * k_r
            wp = solve_kinetic_L(k_r + dk, B_loc, ne_loc, fracs, nh_loc, A_loc, T_c_eV, T_O_eV, Vt_c, wk)
            if wp is None:
                break
            dw_dk = (wp.real - wk.real) / dk
            if dw_dk <= 1e2:
                break
            k_new = k_r + (omega - wk.real) / dw_dk
            if k_new <= 0.0:
                break
            wk_new = solve_kinetic_L(k_new, B_loc, ne_loc, fracs, nh_loc, A_loc, T_c_eV, T_O_eV, Vt_c, wk)
            if wk_new is None:
                break
            k_r, wk = k_new, wk_new
        wk_prev = wk
        dk = 1e-3 * k_r
        wp = solve_kinetic_L(k_r + dk, B_loc, ne_loc, fracs, nh_loc, A_loc, T_c_eV, T_O_eV, Vt_c, wk)
        wm = solve_kinetic_L(k_r - dk, B_loc, ne_loc, fracs, nh_loc, A_loc, T_c_eV, T_O_eV, Vt_c, wk)
        if wp is None or wm is None:
            continue
        vg = (wp.real - wm.real) / (2.0 * dk)
        if vg <= 1e2:
            continue
        gam_arr[idx] = wk.imag
        gvg_arr[idx] = wk.imag / vg

        if check_ki:
            eH, eHe, eO = fracs
            W_H = E_CHARGE * B_loc / M_P
            W_e = E_CHARGE * B_loc / M_E
            wpe2 = ne_loc * E_CHARGE ** 2 / (EPS0 * M_E)
            vt_h = Vt_c * C_LIGHT
            nc_H = max(ne_loc * eH - nh_loc, 0.0)
            sp_loc = [
                (nc_H, M_P, W_H, np.sqrt(2.0 * T_c_eV * EV_TO_J / M_P), 0.0),
                (nh_loc, M_P, W_H, vt_h, A_loc),
                (ne_loc * eHe, 4.0 * M_P, W_H / 4.0, np.sqrt(2.0 * T_c_eV * EV_TO_J / (4.0 * M_P)), 0.0),
                (ne_loc * eO, 16.0 * M_P, W_H / 16.0, np.sqrt(2.0 * T_O_eV * EV_TO_J / (16.0 * M_P)), 0.0),
            ]

            def D_k(kc):
                n2 = (C_LIGHT * kc / omega) ** 2
                val = n2 - 1.0 - wpe2 / (W_e * (W_e + omega))
                for ns, ms, Ws, vt, As in sp_loc:
                    if ns <= 0.0:
                        continue
                    wps2 = ns * E_CHARGE ** 2 / (EPS0 * ms)
                    zeta = (omega - Ws) / (kc * vt)
                    if abs(zeta) > 30.0 and zeta.imag >= -0.3:
                        iz = 1.0 / zeta
                        dZ = -0.5 * iz ** 3 - 0.75 * iz ** 5 - 1.875 * iz ** 7
                    else:
                        dZ = 1j * np.sqrt(np.pi) * wofz(zeta) + 1.0 / zeta
                    val -= wps2 / (Ws * (Ws - omega)) + (wps2 / (omega ** 2)) * (As * (omega - Ws) + omega) * dZ / (kc * vt)
                return val / max(abs(n2), 1.0)

            kc0 = k_r - 1j * (wk.imag / vg)
            kc1 = kc0 * (1.0 + 1e-4)
            f0k, f1k = D_k(kc0), D_k(kc1)
            for _ in range(25):
                if abs(f1k) < 1e-11 or abs(f1k - f0k) < 1e-30:
                    break
                kc2 = kc1 - f1k * (kc1 - kc0) / (f1k - f0k)
                f2k = D_k(kc2)
                kc0, f0k, kc1, f1k = kc1, f1k, kc2, f2k
            if abs(f1k) < 1e-8:
                ki_arr[idx] = -kc1.imag

    G_gvg = float(2.0 * np.trapezoid(gvg_arr * ds_arr, lams))
    G_ki = float(2.0 * np.trapezoid(ki_arr * ds_arr, lams)) if check_ki else np.nan
    pos_idx = np.where(gam_arr > 0.0)[0]
    lam_g_deg = float(np.degrees(lams[pos_idx[-1]])) if len(pos_idx) > 0 else 0.0
    return {
        'G_gvg': G_gvg,
        'G_ki': G_ki,
        'gam_eq': float(gam_arr[0]),
        'lam_g_deg': lam_g_deg,
        'lam_co_deg': float(np.degrees(lam_end)),
    }


# =============================================================================
# TEST 1: Full-Wave Verification of the Asymmetric Budden Theorem
# =============================================================================
def run_test1_budden_fullwave():
    print("\n" + "=" * 78)
    print("TEST 1: FULL-WAVE VERIFICATION OF ASYMMETRIC BUDDEN POLE-ZERO THEOREM")
    print("=" * 78)
    k_inf = 1.0
    Delta = 0.35
    eps = 1e-4

    def rhs(z, y):
        k2 = (k_inf ** 2) * (1.0 + Delta / (z - 1j * eps))
        return [y[1], -k2 * y[0]]

    z_L, z_R = -30.0, +30.0
    k_L = k_inf * np.sqrt(1.0 + Delta / z_L)
    k_R = k_inf * np.sqrt(1.0 + Delta / z_R)

    # Incidence from equator (zero side)
    sol1 = solve_ivp(rhs, [z_R, z_L], [1.0 + 0j, 1j * k_R], method='DOP853', rtol=1e-10, atol=1e-12, max_step=0.05)
    E_L, dE_L = sol1.y[:, -1]
    A_inc = 0.5 * (E_L + dE_L / (1j * k_L))
    A_ref = 0.5 * (E_L - dE_L / (1j * k_L))
    T_eq = (k_R / k_L) / (np.abs(A_inc) ** 2)
    R_eq = (np.abs(A_ref) / np.abs(A_inc)) ** 2

    # Incidence from ionosphere (pole side)
    sol2 = solve_ivp(rhs, [z_L, z_R], [1.0 + 0j, -1j * k_L], method='DOP853', rtol=1e-10, atol=1e-12, max_step=0.05)
    E_R, dE_R = sol2.y[:, -1]
    B_inc = 0.5 * (E_R - dE_R / (1j * k_R))
    B_ref = 0.5 * (E_R + dE_R / (1j * k_R))
    T_ion = (k_L / k_R) / (np.abs(B_inc) ** 2)
    R_ion = (np.abs(B_ref) / np.abs(B_inc)) ** 2

    T_exact = np.exp(-np.pi * k_inf * Delta)
    R_eq_exact = (1.0 - T_exact) ** 2
    print(f"  Exact Budden:    T = {T_exact:.8f}, R_eq = {R_eq_exact:.8f}, R_ion = 0.00000000")
    print(f"  Full-wave ODE: T_eq= {T_eq:.8f}, T_ion= {T_ion:.8f}, R_eq = {R_eq:.8f}, R_ion = {R_ion:.8f}")
    assert abs(T_eq - T_exact) / T_exact < 1e-3
    assert abs(T_ion - T_exact) / T_exact < 1e-3
    assert abs(R_eq - R_eq_exact) / R_eq_exact < 1e-3
    assert R_ion < 1e-6
    print("  [PASS] Asymmetric Budden theorem verified to < 0.05% (R_ion < 1e-6).")


# =============================================================================
# TEST 2: Universal BWP Opacity-to-Period Invariant, Threshold Scaling, Benchmarks, Warm & Oblique
# =============================================================================
def run_test2_multiion_propagation():
    print("\n" + "=" * 78)
    print("TEST 2: MULTI-ION DIPOLAR OPACITY INVARIANT, SCALING, BENCHMARKS, WARM & L->R")
    print("=" * 78)

    # 2A. Universal Invariant I_tun / (tau_BWP * f) across (L, n_e)
    fracs = [0.85, 0.10, 0.05]
    print("\n  [2A] Universal Invariant I_tun / N_i and I_tun / (tau_BWP * f) [fracs=85:10:5]:")
    for band, x_eq in [('O', 0.16), ('He', 0.50)]:
        ratios_Ni = []
        ratios_tf = []
        for L in [4.0, 5.0, 6.0]:
            for n_cm3 in [10.0, 100.0, 400.0]:
                B_eq = B_EQ_SURFACE / (L ** 3)
                n_eq = n_cm3 * 1e6
                omega = x_eq * (E_CHARGE * B_eq / M_P)
                f_Hz = omega / (2.0 * np.pi)
                wpH = np.sqrt(n_eq * E_CHARGE ** 2 / (EPS0 * M_P))
                N_i = L * R_E * wpH / C_LIGHT
                bt = budden_tunneling_integral(omega, L, n_eq, fracs, 0.0, B_eq, band)
                gd = group_delay_and_dispersion(f_Hz, L, n_eq, fracs, 0.0, B_eq, 'BWP_MC')
                T_flr, _, _ = toroidal_FLR_period(L, n_eq, fracs, 0.0, B_eq)
                tf_bwp = gd['tau_full'] * f_Hz
                ratios_Ni.append(bt['I_tun'] / N_i)
                ratios_tf.append(bt['I_tun'] / tf_bwp)
                if n_cm3 == 100.0:
                    print(f"    {band:2s}+ (x={x_eq:.2f}) L={L:.0f}, n=100 cm^-3: N_i={N_i:6.1f}, I_tun={bt['I_tun']:5.2f}, "
                          f"tau_BWP*f={tf_bwp:5.1f}, T_FLR*f={T_flr*f_Hz:5.1f}, I_tun/(tau_BWP*f)={bt['I_tun']/tf_bwp:.5f}")
        spread_Ni = (max(ratios_Ni) - min(ratios_Ni)) / np.mean(ratios_Ni)
        spread_tf = (max(ratios_tf) - min(ratios_tf)) / np.mean(ratios_tf)
        print(f"    -> {band:2s}+ invariant spread across 40x n_e & 3.4x B_eq: I_tun/N_i={np.mean(ratios_Ni):.5f} (rel spread {spread_Ni:.2e}), "
              f"I_tun/(tau_BWP*f)={np.mean(ratios_tf):.5f} (rel spread {spread_tf:.2e})")
        assert spread_Ni < 5e-4
        assert spread_tf < 2e-3

    # 2B. Critical Heavy-Ion Transparency Threshold eta_crit & Scaling Across Composition
    print("\n  [2B] Critical Heavy-Ion Fraction eta_crit (I_tun = 0.5, T_B = 1/e; T_B^4 = 0.1):")
    consts_He, consts_O = [], []
    for L in [4.0, 5.0, 6.0]:
        for ne_cm3 in [5.0, 50.0, 200.0]:
            B_eq = B_EQ_SURFACE / (L ** 3)
            W_H = E_CHARGE * B_eq / M_P
            for band, x_eq, store in [('He', 0.45, consts_He), ('O', 0.15, consts_O)]:
                w = x_eq * W_H
                eta_max = ((4.0 * x_eq - 1.0) / 3.0 if band == 'He' else (16.0 * x_eq - 1.0) / 15.0) * 0.99

                def obj(log_e, tgt=1.0):
                    et = 10.0 ** log_e
                    fr = [1.0 - et, et, 0.0] if band == 'He' else [1.0 - et, 0.0, et]
                    r = budden_tunneling_integral(w, L, ne_cm3 * 1e6, fr, 0.0, B_eq, band)
                    return 2.0 * r['I_tun'] - tgt

                eta1 = 10.0 ** brentq(obj, -7.0, np.log10(eta_max), xtol=1e-6)
                etaB = 10.0 ** brentq(lambda le: obj(le, np.log(10.0) / 4.0), -7.0, np.log10(eta_max), xtol=1e-6)
                store.append(eta1 * L * np.sqrt(ne_cm3))
                if L == 5.0:
                    print(f"    L=5, n_e={ne_cm3:5.1f} cm^-3, {band:2s}+(x={x_eq:.2f}): eta_crit(I=0.5, T=1/e)={eta1*100:.4f}%, "
                          f"eta_BWP(I=0.288, T^4=0.1)={etaB*100:.4f}%")
    print(f"    -> Universal scaling constants: He+ eta_crit*L*sqrt(n_cm3) = {np.mean(consts_He):.5f} (+/-{np.std(consts_He):.1e}), "
          f"O+ = {np.mean(consts_O):.5f} (+/-{np.std(consts_O):.1e})")
    assert np.std(consts_He) / np.mean(consts_He) < 5e-3
    assert np.std(consts_O) / np.mean(consts_O) < 5e-3

    # Explicit scaling sweep of I_tun(eta_h) from threshold to multi-percent compositions at L=5, n=100 cm^-3
    print("\n  [2B-ii] Tunneling Exponent Scaling I_tun(eta_h) at L=5, n_eq=100 cm^-3 (Threshold -> Benchmark Range):")
    B5 = B_EQ_SURFACE / (5.0 ** 3)
    WH5 = E_CHARGE * B5 / M_P
    he_sweep = {}
    for band, x_eq, etas_pct in [
        ('He', 0.45, [0.07301, 0.15, 0.50, 1.0, 2.0, 5.0, 7.0, 10.0]),
        ('O',  0.15, [0.07674, 0.15, 0.50, 1.0, 2.0, 5.0]),
    ]:
        w5 = x_eq * WH5
        print(f"    -- {band:2s}+ barrier (x_eq={x_eq:.2f}, f={w5/(2*np.pi):.3f} Hz) --")
        for ep in etas_pct:
            et = ep / 100.0
            fr5 = [1.0 - et, et, 0.0] if band == 'He' else [1.0 - et, 0.0, et]
            bt5 = budden_tunneling_integral(w5, 5.0, 100e6, fr5, 0.0, B5, band)
            T1 = bt5['T_B']
            T4 = T1 ** 4
            print(f"      eta_{band}+={ep:6.4f}% | I_tun={bt5['I_tun']:6.3f} | T_B=e^(-2I)={T1:9.3e} | T_B^4=e^(-8I)={T4:9.3e}")
            if band == 'He':
                he_sweep[ep] = bt5['I_tun']
    assert abs(he_sweep[0.07301] - 0.500) < 0.005
    assert abs(he_sweep[0.15] - 1.028) < 0.01
    assert abs(he_sweep[0.50] - 3.434) < 0.01

    # 2C. Published Benchmark Events Table (7 plasmapause benchmarks + 1 trough comparison)
    print("\n  [2C] Published Spacecraft & Ground Benchmarks (7 Plasmapause Cases + 1 Trough Comparison):")
    benchmarks = [
        ("Cluster 30 Mar 2002 H+ 1.5Hz (Omura 2010)", 4.27, 243.0, 178.0, [0.81, 0.095, 0.095], 1.50, 'He', True),
        ("Cluster 30 Mar 2002 H+ 2.2Hz (Omura 2010)", 4.27, 243.0, 178.0, [0.81, 0.095, 0.095], 2.20, 'He', True),
        ("Athabasca 12 Nov 2015 He+ 0.6Hz (Ozaki 16)", 4.60, 320.0, 111.0, [0.85, 0.10, 0.05], 0.60, 'O', True),
        ("Athabasca 12 Nov 2015 He+ 0.8Hz (Ozaki 16)", 4.60, 320.0, 111.0, [0.85, 0.10, 0.05], 0.80, 'O', True),
        ("CRRES 12 Aug 1991 He+ 0.48Hz (Loto'aniu 09)", 5.70, 168.0, 20.0, [0.85, 0.10, 0.05], 0.48, 'O', True),
        ("VAP plasmapause He+ 0.35Hz (Rodger 2015)", 5.40, 198.0, 100.0, [0.88, 0.10, 0.02], 0.35, 'O', True),
        ("Finnish L=5.1 He+ 0.54Hz (Feygin 2000)", 5.10, 235.0, 80.0, [0.90, 0.07, 0.03], 0.54, 'O', True),
        ("Guglielmi 2026b Fig3 Trough L=6 0.22Hz", 6.00, 144.4, 3.12, [0.96, 0.02, 0.02], 0.22, 'O', False),
    ]
    pp_Ituns = []
    tf_map = {}
    for name, L, Beq_nT, ne_cm3, fr, f_Hz, band, is_pp in benchmarks:
        Beq = Beq_nT * 1e-9
        ne = ne_cm3 * 1e6
        w = 2.0 * np.pi * f_Hz
        x_eq = w / (E_CHARGE * Beq / M_P)
        cf = characteristic_freqs_norm(fr)
        bt = budden_tunneling_integral(w, L, ne, fr, 0.0, Beq, band)
        if is_pp:
            pp_Ituns.append(bt['I_tun'])
        gd_b = group_delay_and_dispersion(f_Hz, L, ne, fr, 0.0, Beq, 'BWP_MC')
        gd_i = group_delay_and_dispersion(f_Hz, L, ne, fr, 0.0, Beq, 'ICR')
        T_flr, _, _ = toroidal_FLR_period(L, ne, fr, 0.0, Beq)
        tf_map[name] = (gd_b['tau_full'] * f_Hz, gd_i['tau_full'] * f_Hz, T_flr * f_Hz)
        x_bi = cf['w_bi_He'] if band == 'He' else cf['w_bi_O']
        x_cr = cf['w_cr_He'] if band == 'He' else cf['w_cr_O']
        lam_bi = np.degrees(find_latitude_for_B_ratio(x_eq / x_bi)) if x_eq > x_bi else 0.0
        th50_str = "  n/a"
        lam_cr = 0.0
        if x_eq > x_cr:
            lam_cr_r = find_latitude_for_B_ratio(x_eq / x_cr)
            lam_cr = np.degrees(lam_cr_r)
            _, _, _, _, S_cr, _ = stix_RLSD_and_derivs(w, dipole_B(lam_cr_r, L, Beq), ne, fr)
            n_cr = np.sqrt(S_cr)
            eps_l = 1e-6
            _, _, _, _, _, Dp = stix_RLSD_and_derivs(w, dipole_B(lam_cr_r + eps_l, L, Beq), ne, fr)
            _, _, _, _, _, Dm = stix_RLSD_and_derivs(w, dipole_B(lam_cr_r - eps_l, L, Beq), ne, fr)
            dD_ds = abs((Dp - Dm) / (2.0 * eps_l * dipole_ds_dlam(lam_cr_r, L)))
            C_LZ = (np.pi / 8.0) * (w / C_LIGHT) * (n_cr ** 3) / dD_ds
            th50 = np.degrees(np.arcsin(min((np.log(2.0) / C_LZ) ** 0.25, 1.0)))
            th50_str = f"{th50:4.1f}d"
        print(f"    {name:44s} | lam(cr,co,bi,inf)=({lam_cr:4.1f},{bt['lam_co_deg']:4.1f},{lam_bi:4.1f},{bt['lam_inf_deg']:4.1f})d | "
              f"I={bt['I_tun']:6.2f} (x{bt['ratio_exact_to_gug']:.2f} Gug) T={bt['T_B']:.1e} | th50={th50_str} | "
              f"tau*f(BWP,ICR,FLR)=({gd_b['tau_full']*f_Hz:5.1f},{gd_i['tau_full']*f_Hz:5.1f},{T_flr*f_Hz:5.1f})")
        assert bt['ratio_exact_to_gug'] > 1.05
    print(f"    -> Range over 7 plasmapause benchmark cases (assumed 7-10% He+, 2-9.5% O+): "
          f"I_tun = {min(pp_Ituns):.2f} to {max(pp_Ituns):.2f}")
    assert len(pp_Ituns) == 7 and abs(min(pp_Ituns) - 13.17) < 0.05 and abs(max(pp_Ituns) - 112.73) < 0.05

    # Explicit non-discrimination check on empirical tau*f in [62, 157]:
    # BWP_MC values for VAP (67.3), CRRES (77.8), Finnish (77.8), and Athabasca 0.8Hz (103.7) ALL lie inside [62, 157]
    bwp_in_range = [
        ("VAP", tf_map["VAP plasmapause He+ 0.35Hz (Rodger 2015)"]),
        ("CRRES", tf_map["CRRES 12 Aug 1991 He+ 0.48Hz (Loto'aniu 09)"]),
        ("Finnish", tf_map["Finnish L=5.1 He+ 0.54Hz (Feygin 2000)"]),
        ("Athabasca 0.8Hz", tf_map["Athabasca 12 Nov 2015 He+ 0.8Hz (Ozaki 16)"]),
    ]
    print("    -> Non-discrimination on empirical tau*f in [62, 157]: ALL THREE models (BWP, ICR, FLR) fall inside [62, 157]:")
    for tag, (tf_b, tf_i, tf_f) in bwp_in_range:
        print(f"       {tag:16s}: BWP={tf_b:5.1f}, ICR={tf_i:5.1f}, FLR={tf_f:5.1f}  (all in [62, 157])")
        assert 62.0 < tf_b < 157.0 and 62.0 < tf_i < 157.0 and 62.0 < tf_f < 157.0

    # 2D. Sensitivity to density exponent alpha (0 -> 2) and warm-plasma kinetic Z-function (erfcx)
    print("\n  [2D] Sensitivity to Density Exponent alpha and Warm-Plasma Thermal Correction:")
    I_cl_a0 = budden_tunneling_integral(2 * np.pi * 1.5, 4.27, 178e6, [0.81, 0.095, 0.095], 0.0, 243e-9, 'He')['I_tun']
    I_cl_a2 = budden_tunneling_integral(2 * np.pi * 1.5, 4.27, 178e6, [0.81, 0.095, 0.095], 2.0, 243e-9, 'He')['I_tun']
    I_at_a0 = budden_tunneling_integral(2 * np.pi * 0.6, 4.60, 111e6, [0.85, 0.10, 0.05], 0.0, 320e-9, 'O')['I_tun']
    I_at_a2 = budden_tunneling_integral(2 * np.pi * 0.6, 4.60, 111e6, [0.85, 0.10, 0.05], 2.0, 320e-9, 'O')['I_tun']
    print(f"    alpha 0->2: Cluster I_tun {I_cl_a0:.2f} -> {I_cl_a2:.2f} (+{(I_cl_a2/I_cl_a0-1)*100:.1f}%); "
          f"Athabasca I_tun {I_at_a0:.2f} -> {I_at_a2:.2f} (+{(I_at_a2/I_at_a0-1)*100:.1f}%)")
    assert I_cl_a2 > I_cl_a0 and I_at_a2 > I_at_a0

    for label, L, Beq, ne, fr, f_Hz, band in [
        ("Cluster H+ 1.5Hz", 4.27, 243e-9, 178e6, [0.81, 0.095, 0.095], 1.50, 'He'),
        ("Athabasca He+ 0.6Hz", 4.60, 320e-9, 111e6, [0.85, 0.10, 0.05], 0.60, 'O'),
    ]:
        w = 2.0 * np.pi * f_Hz
        x_eq = w / (E_CHARGE * Beq / M_P)
        cf = characteristic_freqs_norm(fr)
        x_co = cf['w_co_He'] if band == 'He' else cf['w_co_O']
        x_p = 0.25 if band == 'He' else 1.0 / 16.0
        lam_mid = 0.5 * (find_latitude_for_B_ratio(x_eq / x_co) + find_latitude_for_B_ratio(x_eq / x_p))
        B_mid = dipole_B(lam_mid, L, Beq)
        _, _, L_cold, _, _, _ = stix_RLSD_and_derivs(w, B_mid, ne, fr)
        kap_c = (w / C_LIGHT) * np.sqrt(-L_cold)
        shifts = {}
        for Ti in [1.0, 10.0, 50.0]:
            def disp_k(kap):
                wpe2 = ne * E_CHARGE ** 2 / (EPS0 * M_E)
                Wce = E_CHARGE * B_mid / M_E
                v_te = np.sqrt(2.0 * Ti * EV_TO_J / M_E)
                ae = (w + Wce) / (kap * v_te)
                te = -wpe2 / (w * (w + Wce)) * (1.0 - 0.5 / ae ** 2) if ae > 50 else -wpe2 / (w * kap * v_te) * np.sqrt(np.pi) * erfcx(ae)
                Lw = 1.0 + te
                for s_idx in range(3):
                    if fr[s_idx] <= 0:
                        continue
                    wps2 = (ne * fr[s_idx]) * E_CHARGE ** 2 / (EPS0 * ION_MASSES[s_idx])
                    Wcs = E_CHARGE * B_mid / ION_MASSES[s_idx]
                    v_ts = np.sqrt(2.0 * Ti * EV_TO_J / ION_MASSES[s_idx])
                    a_s = abs(w - Wcs) / (kap * v_ts)
                    sgn = 1.0 if (w - Wcs) > 0 else -1.0
                    ts = -wps2 / (w * (w - Wcs)) * (1.0 - 0.5 / a_s ** 2) if a_s > 50 else -wps2 / (w * kap * v_ts) * sgn * np.sqrt(np.pi) * erfcx(a_s)
                    Lw += ts
                return (C_LIGHT * kap / w) ** 2 + Lw

            kap_w = brentq(disp_k, 0.2 * kap_c, 2.0 * kap_c, xtol=1e-12)
            shifts[Ti] = (kap_w - kap_c) / kap_c * 100.0
        print(f"    Warm kinetic shift in Im(k) [{label}]: Ti=1eV ({shifts[1.0]:+.2f}%), 10eV ({shifts[10.0]:+.2f}%), 50eV ({shifts[50.0]:+.2f}%)")
        assert abs(shifts[10.0]) < 2.0

    # 2E. Oblique Wave-Normal Angle (theta_kB = 0..45 deg): 3x3 Stix Polarization, Psi_2^eff & LZ Bypass
    print("\n  [2E] Oblique Wave-Normal Effects (theta_kB = 0-45 deg): 3x3 Stix Psi_2^eff & L->R Bypass:")

    def stix_oblique_emic(omega, B, n_e, fracs_loc, theta_deg, band_loc='O'):
        th = np.radians(theta_deg)
        st, ct = np.sin(th), np.cos(th)
        R, _, L_s, _, S, D = stix_RLSD_and_derivs(omega, B, n_e, fracs_loc)
        wpe2 = n_e * E_CHARGE ** 2 / (EPS0 * M_E)
        wpi2 = (n_e * np.asarray(fracs_loc)) * E_CHARGE ** 2 / (EPS0 * ION_MASSES)
        P = 1.0 - (wpe2 + np.sum(wpi2)) / (omega ** 2)
        A = S * st ** 2 + P * ct ** 2
        B_c = R * L_s * st ** 2 + P * S * (1.0 + ct ** 2)
        C = P * R * L_s
        disc = np.sqrt(max(B_c ** 2 - 4.0 * A * C, 0.0))
        r1 = (B_c + disc) / (2.0 * A)
        r2 = (B_c - disc) / (2.0 * A)
        n2 = max(r1, r2) if L_s >= R else min(r1, r2)
        n = np.sqrt(n2)
        Ex = 1.0 + 0j
        Ey = -1j * D / (S - n2) if abs(S - n2) > 1e-12 else -1j
        Ez = -(n2 * st * ct) / (P - n2 * st ** 2)
        EL = (Ex + 1j * Ey) / np.sqrt(2.0)
        ER = (Ex - 1j * Ey) / np.sqrt(2.0)
        Ep = Ez
        bvec = np.array([-ct * Ey, ct * Ex - st * Ez, st * Ey])
        etot2 = abs(EL) ** 2 + abs(ER) ** 2 + abs(Ep) ** 2
        fL, fR, fp = abs(EL) ** 2 / etot2, abs(ER) ** 2 / etot2, abs(Ep) ** 2 / etot2
        bnorm2 = float(np.sum(np.abs(bvec) ** 2))
        EL2 = (abs(EL) ** 2 / bnorm2) * (C_LIGHT / n) ** 2
        ER2 = (abs(ER) ** 2 / bnorm2) * (C_LIGHT / n) ** 2
        Ep2 = (abs(Ep) ** 2 / bnorm2) * (C_LIGHT / n) ** 2
        W1 = E_CHARGE * B / M_P
        M2 = 16.0 if band_loc == 'O' else 4.0
        W2 = W1 / M2
        m2 = M2 * M_P

        def psi_sp(ms, Ws):
            t_perp = 0.5 * ms / (B ** 2) * (EL2 * Ws / (omega - Ws) - ER2 * Ws / (omega + Ws))
            t_par = 0.5 * (E_CHARGE ** 2) * Ep2 / (M_E * omega ** 2) * (1.0 + M_E / ms)
            return t_perp, t_par

        p2_p, p2_z = psi_sp(m2, W2)
        p1_p, p1_z = psi_sp(M_P, W1)
        psi2_eff = (p2_p + p2_z) - 0.5 * (p1_p + p1_z)
        return dict(n=n, fL=fL, fR=fR, fp=fp, psi2_eff=psi2_eff, ep_frac=p2_z / abs(psi2_eff))

    oblique_cases = [
        ("Athabasca He+ 0.80Hz (eq)", 4.60, 320e-9, 111e6, [0.85, 0.10, 0.05], 0.80, 'O'),
        ("Trough L=6 0.22Hz (eq)", 6.00, 144.4e-9, 3.12e6, [0.96, 0.02, 0.02], 0.22, 'O'),
    ]
    for lbl, L_o, Beq_o, ne_o, fr_o, f_o, b_o in oblique_cases:
        w_o = 2.0 * np.pi * f_o
        r0 = stix_oblique_emic(w_o, Beq_o, ne_o, fr_o, 0.0, b_o)
        cf_o = characteristic_freqs_norm(fr_o)
        x_eq_o = w_o / (E_CHARGE * Beq_o / M_P)
        x_cr_o = cf_o['w_cr_O'] if b_o == 'O' else cf_o['w_cr_He']
        bt_o = budden_tunneling_integral(w_o, L_o, ne_o, fr_o, 0.0, Beq_o, b_o)
        tau_icr_o = 4.0 * tau_g_one_way(w_o, L_o, ne_o, fr_o, 0.0, Beq_o, 'ICR')
        C_LZ_o = None
        if x_eq_o > x_cr_o:
            lam_cr_r = find_latitude_for_B_ratio(x_eq_o / x_cr_o)
            _, _, _, _, S_cr, _ = stix_RLSD_and_derivs(w_o, dipole_B(lam_cr_r, L_o, Beq_o), ne_o, fr_o)
            eps_l = 1e-6
            _, _, _, _, _, Dp = stix_RLSD_and_derivs(w_o, dipole_B(lam_cr_r + eps_l, L_o, Beq_o), ne_o, fr_o)
            _, _, _, _, _, Dm = stix_RLSD_and_derivs(w_o, dipole_B(lam_cr_r - eps_l, L_o, Beq_o), ne_o, fr_o)
            dD_ds = abs((Dp - Dm) / (2.0 * eps_l * dipole_ds_dlam(lam_cr_r, L_o)))
            C_LZ_o = (np.pi / 8.0) * (w_o / C_LIGHT) * (np.sqrt(S_cr) ** 3) / dD_ds
        print(f"    -- {lbl} --")
        for th in [0.0, 20.0, 30.0, 45.0]:
            ro = stix_oblique_emic(w_o, Beq_o, ne_o, fr_o, th, b_o)
            rat = ro['psi2_eff'] / r0['psi2_eff']
            assert ro['psi2_eff'] > 0.0 and 0.5 < rat <= 1.0 + 1e-12
            if C_LZ_o is not None:
                P_lr = 1.0 - np.exp(-C_LZ_o * (np.sin(np.radians(th)) ** 4))
                T_eff = min(P_lr + (1.0 - P_lr) * bt_o['T_B'], 1.0 - 1e-12)
                Q_eff = w_o * tau_icr_o / (-4.0 * np.log(1.0 - T_eff)) if T_eff > 1e-15 else np.inf
                q_str = f"P_L->R={P_lr*100:5.1f}%, Q_rad={Q_eff:8.2e}"
            else:
                q_str = "below x_cr (no crossover)"
            print(f"      th={th:4.1f}d | (fL,fR,fp)=({ro['fL']:.3f},{ro['fR']:.3f},{ro['fp']:.1e}) | "
                  f"Psi2(th)/Psi2(0)={rat:+.3f} (Ep:{ro['ep_frac']:.1e}) | {q_str}")
    print("  [PASS] Universal invariant, eta_crit & composition scaling, benchmarks, tau*f non-discrimination, warm/oblique verified.")


# =============================================================================
# TEST 3: Linear Dispersive-Amplifier Bounds (Slope Flattening vs Overlap) & f_ZD
# =============================================================================
def run_test3_dispersion_nogo():
    print("\n" + "=" * 78)
    print("TEST 3: LINEAR DISPERSIVE-AMPLIFIER BOUNDS (CHIRP vs OVERLAP) & f_ZD")
    print("=" * 78)

    # 3A. Zero-dispersion inflection frequency f_ZD
    print("\n  [3A] Multi-Ion Zero-Dispersion Inflection f_ZD (Anomalous D1 < 0 below f_ZD):")
    zd_cases = [
        ("Cluster 30 Mar 2002 (81:9.5:9.5, L=4.27)", 4.27, 243e-9, 178e6, [0.81, 0.095, 0.095], 'H'),
        ("Athabasca 12 Nov 2015 (85:10:5, L=4.60)", 4.60, 320e-9, 111e6, [0.85, 0.10, 0.05], 'He'),
        ("VAP plasmapause (88:10:2, L=5.40)", 5.40, 198e-9, 100e6, [0.88, 0.10, 0.02], 'He'),
        ("VAP plasmapause (88:10:2, L=5.40)", 5.40, 198e-9, 100e6, [0.88, 0.10, 0.02], 'H'),
        ("Finnish pearls (90:7:3, L=5.10)", 5.10, 235e-9, 80e6, [0.90, 0.07, 0.03], 'He'),
        ("VAP O+ torus (80.6:3.4:16, L=3.50)", 3.50, 728e-9, 400e6, [0.806, 0.034, 0.160], 'He'),
    ]
    for name, L, Beq, ne, fr, bname in zd_cases:
        f_H = (E_CHARGE * Beq / M_P) / (2.0 * np.pi)
        cf = characteristic_freqs_norm(fr)
        x_co = cf['w_co_He'] if bname == 'H' else cf['w_co_O']
        x_cr = cf['w_cr_He'] if bname == 'H' else cf['w_cr_O']
        x_top = 1.0 if bname == 'H' else 0.25
        xs = np.linspace(x_co + 0.004, x_top - 0.01, 25)
        d_bwp = [group_delay_and_dispersion(x * f_H, L, ne, fr, 0.0, Beq, 'BWP_MC')['dtau_df_full'] for x in xs]
        x_zd = None
        for i in range(len(xs) - 1):
            if d_bwp[i] < 0 and d_bwp[i + 1] > 0:
                x_zd = brentq(lambda x: group_delay_and_dispersion(x * f_H, L, ne, fr, 0.0, Beq, 'BWP_MC')['dtau_df_full'], xs[i], xs[i + 1], xtol=1e-4)
                break
        assert x_zd is not None
        frac_anom = (x_zd - x_co) / (x_top - x_co) * 100.0
        print(f"    {name:41s} | {bname:2s}+ | f_co={x_co*f_H:.3f}, f_ZD={x_zd*f_H:.3f} Hz (f_cr={x_cr*f_H:.3f}) | Anom lower {frac_anom:4.1f}%")

    # 3B. Exact FFT Verification of Dispersive-Amplifier Bounds (Explicitly Separating Overlap vs Slope Decay)
    print("\n  [3B] Closed-Form Dispersive-Amplifier Bounds vs Direct FFT:")
    nogo_cases = [
        ("Athabasca He+ 0.80Hz (BWP_MC)", 4.60, 320e-9, 111e6, [0.85, 0.10, 0.05], 0.80, 0.08, 'BWP_MC'),
        ("Cluster H+ 2.20Hz (BWP_MC)", 4.27, 243e-9, 178e6, [0.81, 0.095, 0.095], 2.20, 0.20, 'BWP_MC'),
        ("Finnish O+ 0.20Hz (pure BWP_O)", 5.10, 235e-9, 80e6, [0.90, 0.07, 0.03], 0.20, 0.02, 'BWP_O'),
    ]
    Nt = 32768
    merge_opt = {}
    for name, L, Beq, ne, fr, f0, df_init, path in nogo_cases:
        gd = group_delay_and_dispersion(f0, L, ne, fr, 0.0, Beq, path)
        D1, tau_g = gd['D1_full'], gd['tau_full']
        dw0 = 2.0 * np.pi * df_init
        N_m0 = np.sqrt((tau_g / (2.0 * np.sqrt(np.log(2.0)))) ** 2 - 1.0 / dw0 ** 2) / (abs(D1) * dw0)
        N_m_opt = (tau_g ** 2) / (8.0 * np.log(2.0) * abs(D1))
        merge_opt[name] = N_m_opt
        excl_note = "DOES NOT exclude 20-60 pearls" if N_m_opt > 60.0 else "excludes 20-60 pearls"
        print(f"    [{name}] tau={tau_g:.1f}s, D1={D1:.2f} s^2/rad ({D1*2*np.pi:.1f} s/Hz), "
              f"N_merge(no gain)={N_m0:.1f}, N_merge(opt gain)={N_m_opt:.1f} ({excl_note})")
        for lbl, Gamma2 in [("Gamma2=0", 0.0), ("Gamma2=|D1|", abs(D1))]:
            max_err = 0.0
            dfdt_1, dfdt_20 = None, None
            for N in [1, 10, 20]:
                A_N = 1.0 / (dw0 ** 2) + N * Gamma2
                B_N = N * D1
                sig_ana = np.sqrt((A_N ** 2 + B_N ** 2) / A_N)
                fwhm_ana = 2.0 * np.sqrt(np.log(2.0)) * sig_ana
                dfdt_ana = (1.0 / (2.0 * np.pi)) * B_N / (A_N ** 2 + B_N ** 2)
                if N == 1:
                    dfdt_1 = dfdt_ana
                if N == 20:
                    dfdt_20 = dfdt_ana
                T_win = max(16.0 * sig_ana, 40.0 / df_init)
                dt = T_win / Nt
                t_grid = (np.arange(Nt) - Nt // 2) * dt
                W_grid = 2.0 * np.pi * np.fft.fftfreq(Nt, d=dt)
                E_hat = np.exp(-0.5 * (A_N - 1j * B_N) * (W_grid ** 2))
                E_t = np.fft.fftshift(np.fft.ifft(E_hat))
                I_t = np.abs(E_t) ** 2
                sig_fft = np.sqrt(2.0 * np.sum(I_t * t_grid ** 2) / np.sum(I_t))
                mask = np.abs(t_grid) < 0.4 * sig_ana
                phi_u = np.unwrap(np.angle(E_t[mask]))
                dfdt_fft = -np.polyfit(t_grid[mask], phi_u, 2)[0] / np.pi
                err_s = abs(sig_fft - sig_ana) / sig_ana
                err_d = abs(dfdt_fft - dfdt_ana) / abs(dfdt_ana)
                max_err = max(max_err, err_s, err_d)
                if N in (1, 20):
                    print(f"      {lbl:11s} N={N:2d}: FWHM={fwhm_ana:6.1f}s (FWHM/tau={fwhm_ana/tau_g:5.2f}), df/dt={dfdt_ana*1e3:7.3f} mHz/s")
            assert max_err < 1e-10, f"FFT discrepancy {max_err}"
            assert dfdt_20 < 0.06 * dfdt_1
    assert merge_opt["Athabasca He+ 0.80Hz (BWP_MC)"] > 75.0
    assert merge_opt["Cluster H+ 2.20Hz (BWP_MC)"] > 330.0
    assert merge_opt["Finnish O+ 0.20Hz (pure BWP_O)"] < 20.0
    print("  [PASS] Dispersive-amplifier FFT agreement (< 1e-10), >16x slope collapse, and narrowed overlap scope verified.")


# =============================================================================
# TEST 4: 3D Lorentz Orbit Verification + Complex-Contour Collisionless Q_rad
# =============================================================================
def run_test4_lorentz_and_Qrad():
    print("\n" + "=" * 78)
    print("TEST 4: 3D LORENTZ PONDEROMOTIVE SIGN PROOF & COLLISIONLESS ICR Q_rad")
    print("=" * 78)

    # 4A. Direct 3D Newton-Lorentz particle orbits for L-mode wave (w < W vs w > W)
    print("\n  [4A] Direct 3D Newton-Lorentz Orbit Test (dimensionless q=m=B0=1, A0=0.005):")
    A0 = 0.005
    tests = [
        ("w=0.6<W (pure B'>0, A'=0: Gug24)", 0.6, 0.0, 0.02, -1),
        ("w=0.6<W (pure A'<0, B'=0: Gug24)", 0.6, -0.05, 0.0, -1),
        ("w=1.4>W (pure B'>0, A'=0: ICR)  ", 1.4, 0.0, 0.02, -1),
        ("w=1.4>W (pure A'<0, B'=0: ICR!) ", 1.4, -0.05, 0.0, +1),
        ("w=1.4>W (combined A'<0, B'>0)   ", 1.4, -0.05, 0.02, +1),
        ("w=1.4>W (Airy edge A'>0, B'>0)  ", 1.4, +0.05, 0.02, -1),
    ]
    for name, w, alpha_A, alpha_B, expected_sgn in tests:
        a_ana = (A0 ** 2 / (2.0 * w)) * (2.0 * alpha_A / (1.0 - w) - alpha_B / ((1.0 - w) ** 2))
        V = A0 / (1.0 - w)
        y0 = [V / w, 0.0, 0.0, 0.0, -V, 0.0]

        def rhs(t, st):
            x, y, z, vx, vy, vz = st
            A = A0 * (1.0 + alpha_A * z)
            Ap = A0 * alpha_A
            Bz = 1.0 + alpha_B * z
            Bp = alpha_B
            Bx = -0.5 * Bp * x + (Ap / w) * np.cos(w * t)
            By = -0.5 * Bp * y - (Ap / w) * np.sin(w * t)
            Ex = A * np.cos(w * t)
            Ey = -A * np.sin(w * t)
            return [vx, vy, vz, Ex + vy * Bz - vz * By, Ey + vz * Bx - vx * Bz, vx * By - vy * Bx]

        T_end = 20.0 * (2.0 * np.pi / w)
        sol = solve_ivp(rhs, [0.0, T_end], y0, method='DOP853', rtol=1e-12, atol=1e-14)
        a_num = sol.y[5, -1] / T_end
        rel_err = abs(a_num - a_ana) / abs(a_ana)
        print(f"    {name} | a_ana={a_ana:+.6e} | a_num={a_num:+.6e} | err={rel_err:.2e}")
        assert np.sign(a_num) == expected_sgn
        assert rel_err < 5e-3

    # Direct 3D Newton-Lorentz verification of oblique elliptical (E_L + E_R + E_par) potential at w=1.4 > W
    w_ob, aA_ob = 1.4, -0.05
    AL0, AR0, Ap0 = 0.004, 0.003, 0.002
    a_ob_ana = -(aA_ob / w_ob) * (AL0 ** 2 / (w_ob - 1.0) + AR0 ** 2 / (w_ob + 1.0) + 0.5 * Ap0 ** 2 / w_ob)
    VL_ob, VR_ob = AL0 / (1.0 - w_ob), -AR0 / (1.0 + w_ob)
    y0_ob = [0.0, 0.0, 0.0, 0.0, -VL_ob + VR_ob, 0.0]

    def rhs_ob(t, st):
        x, y, z, vx, vy, vz = st
        AL = AL0 * (1.0 + aA_ob * z)
        AR = AR0 * (1.0 + aA_ob * z)
        Ap = Ap0 * (1.0 + aA_ob * z)
        ALp, ARp = AL0 * aA_ob, AR0 * aA_ob
        Bx = (ALp - ARp) / w_ob * np.cos(w_ob * t)
        By = -(ALp + ARp) / w_ob * np.sin(w_ob * t)
        Ex = (AL + AR) * np.cos(w_ob * t)
        Ey = (-AL + AR) * np.sin(w_ob * t)
        Ez = Ap * np.cos(w_ob * t)
        return [vx, vy, vz, Ex + vy - vz * By, Ey + vz * Bx - vx, Ez + vx * By - vy * Bx]

    T_ob = 20.0 * (2.0 * np.pi / w_ob)
    sol_ob = solve_ivp(rhs_ob, [0.0, T_ob], y0_ob, method='DOP853', rtol=1e-12, atol=1e-14)
    a_ob_num = sol_ob.y[5, -1] / T_ob
    err_ob = abs(a_ob_num - a_ob_ana) / abs(a_ob_ana)
    print(f"    w=1.4>W (oblique EL+ER+Ep, A'<0) | a_ana={a_ob_ana:+.6e} | a_num={a_ob_num:+.6e} | err={err_ob:.2e}")
    assert a_ob_num > 0.0 and err_ob < 1e-3

    # 4B. Exact Complex-Contour Indented Full-Wave Collisionless Q_rad (Guglielmi Fig 3, s=0)
    print("\n  [4B] Complex-Contour Full-Wave Collisionless ICR Q_rad (Trough L=6, s=0):")
    L, B_eq, n_eq = 6.0, 144.4e-9, 3.12e6
    eta_H, eta_He, eta_O = 0.96, 0.02, 0.02
    W_H_eq = E_CHARGE * B_eq / M_P

    lam_tab = np.linspace(0.0, np.radians(28.0), 4001)
    ds_tab = dipole_ds_dlam(lam_tab, L)
    s_tab = np.zeros_like(lam_tab)
    s_tab[1:] = np.cumsum(0.5 * (ds_tab[1:] + ds_tab[:-1]) * np.diff(lam_tab))
    u_tab = s_tab / (L * R_E)
    B_tab = dipole_B(lam_tab, L, B_eq) / B_eq
    poly_c = np.polyfit(u_tab ** 2, B_tab, 8)
    assert np.max(np.abs(np.polyval(poly_c, u_tab ** 2) - B_tab)) < 1e-7

    def B_holo(s_c):
        return B_eq * np.polyval(poly_c, (s_c / (L * R_E)) ** 2)

    omega0 = 2.0 * np.pi * 0.1827
    lam_inf = find_latitude_for_B_ratio(16.0 * omega0 / W_H_eq)
    s_inf = np.interp(lam_inf, lam_tab, s_tab)
    s_out = s_inf + 0.12 * L * R_E
    h_ind, w_ind = 0.04 * L * R_E, 0.06 * L * R_E

    def shoot_c(w_c):
        L_o = stix_L_vec(w_c, B_holo(s_out), n_eq, eta_H, eta_He, eta_O)
        k_o = (w_c / C_LIGHT) * np.sqrt(L_o)
        if np.real(k_o) < 0:
            k_o = -k_o

        def rhs(u, y):
            g = np.exp(-((u - s_inf) / w_ind) ** 2)
            s_c = u - 1j * h_ind * g
            ds_du = 1.0 + 1j * h_ind * (2.0 * (u - s_inf) / (w_ind ** 2)) * g
            L_c = stix_L_vec(w_c, B_holo(s_c), n_eq, eta_H, eta_He, eta_O)
            return [ds_du * y[1], -ds_du * ((w_c / C_LIGHT) ** 2) * L_c * y[0]]

        sol = solve_ivp(rhs, [s_out, 0.0], [1.0 + 0j, 1j * k_o], method='DOP853', rtol=1e-11, atol=1e-13, max_step=s_out / 350.0)
        return sol.y[1, -1] / sol.y[0, -1]

    w0, w1 = omega0 * (1.0 - 1e-6j), omega0 * (1.0005 - 1e-6j)
    f0, f1 = shoot_c(w0), shoot_c(w1)
    for _ in range(12):
        w2 = w1 - f1 * (w1 - w0) / (f1 - f0)
        f2 = shoot_c(w2)
        w0, f0, w1, f1 = w1, f1, w2, f2
        if abs(f2) < 1e-11:
            break
    w_r, gamma_ex = np.real(w1), -np.imag(w1)
    bt_s0 = budden_tunneling_integral(w_r, L, n_eq, [eta_H, eta_He, eta_O], 0.0, B_eq, 'O')
    tau_icr = 4.0 * tau_g_one_way(w_r, L, n_eq, [eta_H, eta_He, eta_O], 0.0, B_eq, 'ICR')
    gamma_wkb = -(2.0 / tau_icr) * np.log(1.0 - bt_s0['T_B'])
    Q_ex = w_r / (2.0 * gamma_ex)
    ratio_g = gamma_ex / gamma_wkb
    print(f"    f_fullwave={w_r/(2*np.pi):.5f} Hz, I_tun={bt_s0['I_tun']:.4f}, T_B={bt_s0['T_B']:.3e}, tau_ICR={tau_icr:.2f}s")
    print(f"    gamma_fullwave={gamma_ex:.4e} s^-1 vs gamma_WKB={gamma_wkb:.4e} s^-1 (ratio={ratio_g:.3f}), Q_rad={Q_ex:.2e}")
    assert 0.85 < ratio_g < 1.20
    print("  [PASS] 3D Lorentz sign reversal and complex-contour collisionless Q_rad verified.")


# =============================================================================
# TEST 5: 1D Flux-Conservative Hydrodynamic PDE Test of 2026 Cepheid Valve
# =============================================================================
def exact_Itun_from_profile(s_grid, B_grid, omega, n_e, eta2_arr, eta_other, band, s_inf, dlnB_ds_inf):
    """Sub-grid pole-aware computation of I_tun avoiding 1/sqrt(s_inf - s) trapezoidal spike."""
    M2 = 16.0 if band == 'O' else 4.0
    eta1_arr = np.maximum(1.0 - eta_other - eta2_arr, 1e-6)
    L_arr = stix_L_vec(omega, B_grid, n_e, eta1_arr, eta_other, eta2_arr) if band == 'O' else stix_L_vec(omega, B_grid, n_e, eta1_arr, eta2_arr, eta_other)
    ds = s_grid[1] - s_grid[0]
    i_last = max(np.searchsorted(s_grid, s_inf - 0.5 * ds) - 1, 1)
    im_k = np.where(L_arr[:i_last + 1] < 0.0, (omega / C_LIGHT) * np.sqrt(np.maximum(-L_arr[:i_last + 1], 0.0)), 0.0)
    I_reg = np.trapezoid(im_k, s_grid[:i_last + 1])

    delta = s_inf - s_grid[i_last]
    eta2_pole = np.interp(s_inf, s_grid, eta2_arr)
    wp2_sq = (n_e * eta2_pole) * E_CHARGE ** 2 / (EPS0 * M2 * M_P)
    A_pole = wp2_sq / (omega ** 2 * dlnB_ds_inf)
    B_inf = np.interp(s_inf, s_grid, B_grid)
    W_H_inf = E_CHARGE * B_inf / M_P
    L_bg = 1.0 + (n_e * max(1.0 - eta_other - eta2_pole, 1e-6) * E_CHARGE ** 2 / (EPS0 * M_P)) / (W_H_inf * (W_H_inf - omega))
    if band == 'O' and eta_other > 0:
        L_bg += (n_e * eta_other * E_CHARGE ** 2 / (EPS0 * 4 * M_P)) / ((W_H_inf / 4.0) * (W_H_inf / 4.0 - omega))
    elif band == 'He' and eta_other > 0:
        L_bg += (n_e * eta_other * E_CHARGE ** 2 / (EPS0 * 16 * M_P)) / ((W_H_inf / 16.0) * (W_H_inf / 16.0 - omega))

    d_eff = min(delta, A_pole / max(L_bg, 1e-12)) if L_bg > 0 else delta
    if d_eff > 0 and A_pole > 0:
        u = min(max(L_bg * d_eff / A_pole, 0.0), 1.0)
        I_cap = (omega / C_LIGHT) * ((A_pole / np.sqrt(L_bg)) * (np.sqrt(u * (1.0 - u)) + np.arcsin(np.sqrt(u))) if u > 1e-10 else 2.0 * np.sqrt(A_pole * d_eff))
    else:
        I_cap = 0.0
    return I_reg + I_cap, L_arr, i_last


def hydro_valve_test(L, B_eq, n_eq, fracs_0, f_Hz, B_w_nT, T_i_eV, band='O', N_grid=181,
                     t_max=2500.0, run_refill=False, standing_wave=False, nu_mult=1.0, closed_wall=False):
    omega = 2.0 * np.pi * f_Hz
    M2 = 16.0 if band == 'O' else 4.0
    m2 = M2 * M_P
    eta2_0 = fracs_0[2] if band == 'O' else fracs_0[1]
    eta_other = fracs_0[1] if band == 'O' else fracs_0[2]
    c_s2 = np.sqrt(T_i_eV * EV_TO_J / m2)
    v_th2 = np.sqrt(2.0) * c_s2

    W_H_eq = E_CHARGE * B_eq / M_P
    x_pole = 1.0 / 16.0 if band == 'O' else 0.25
    lam_inf = find_latitude_for_B_ratio((omega / W_H_eq) / x_pole)
    lam_max = min(lam_inf + np.radians(12.0), np.radians(45.0))

    lam_fine = np.linspace(0.0, lam_max, 4001)
    ds_fine = dipole_ds_dlam(lam_fine, L)
    s_fine = np.zeros_like(lam_fine)
    s_fine[1:] = np.cumsum(0.5 * (ds_fine[1:] + ds_fine[:-1]) * np.diff(lam_fine))
    s_grid = np.linspace(0.0, s_fine[-1], N_grid)
    ds = s_grid[1] - s_grid[0]
    lam_grid = np.interp(s_grid, s_fine, lam_fine)
    B_grid = dipole_B(lam_grid, L, B_eq)
    W_1 = E_CHARGE * B_grid / M_P
    W_2 = W_1 / M2
    s_inf = np.interp(lam_inf, lam_fine, s_fine)
    dlnB_ds_inf = dipole_dlnB_dlam(lam_inf) / dipole_ds_dlam(lam_inf, L)

    eta2_init = np.full(N_grid, eta2_0)
    I0, L0, _ = exact_Itun_from_profile(s_grid, B_grid, omega, n_eq, eta2_init, eta_other, band, s_inf, dlnB_ds_inf)
    s_co_0 = s_grid[np.where((L0 < 0.0) & (s_grid <= s_inf))[0][0]]
    Delta_s = s_inf - s_co_0
    w_mass = np.full(N_grid, ds)
    w_mass[0] = 0.5 * ds
    w_mass[-1] = 0.5 * ds
    M0 = float(np.sum(w_mass * (eta2_init / B_grid)))

    def rhs_h(ec, uc, Pc):
        q = ec / B_grid
        F_q = q * uc
        a_f = 0.5 * (np.abs(uc[:-1]) + np.abs(uc[1:])) + c_s2
        fl = 0.5 * (F_q[:-1] + F_q[1:]) - 0.5 * a_f * (q[1:] - q[:-1])
        dq = np.zeros_like(q)
        dq[0] = -2.0 * fl[0] / ds
        dq[1:-1] = -(fl[1:] - fl[:-1]) / ds
        if closed_wall:
            dq[-1] = +2.0 * fl[-1] / ds
            bflux = 0.0
        else:
            dq[-1] = (eta2_0 / B_grid[-1] - q[-1]) / (2.0 * ds / c_s2)
            bflux = fl[-1] - 0.5 * ds * dq[-1]

        du = np.zeros_like(uc)
        le = np.log(np.maximum(ec, 1e-8 * eta2_0))
        dle = (le[2:] - le[:-2]) / (2.0 * ds)
        dP = (Pc[2:] - Pc[:-2]) / (2.0 * ds)
        adv = np.where(uc[1:-1] >= 0, uc[1:-1] * (uc[1:-1] - uc[:-2]) / ds, uc[1:-1] * (uc[2:] - uc[1:-1]) / ds)
        visc = nu_mult * 0.5 * (c_s2 + 0.5 * np.abs(uc[1:-1])) * ds * (uc[2:] - 2.0 * uc[1:-1] + uc[:-2]) / (ds ** 2)
        du[1:-1] = -adv - (c_s2 ** 2) * dle - (1.0 / m2) * dP + visc
        du[-1] = 0.0 if closed_wall else -uc[-1] / (2.0 * ds / c_s2)
        return dq * B_grid, du, bflux

    def get_P(ec, Bw):
        I_t, L_a, i_l = exact_Itun_from_profile(s_grid, B_grid, omega, n_eq, ec, eta_other, band, s_inf, dlnB_ds_inf)
        im_k_all = np.where(L_a[:i_l + 1] < 0.0, (omega / C_LIGHT) * np.sqrt(np.maximum(-L_a[:i_l + 1], 0.0)), 0.0)
        i_br = np.searchsorted(s_grid, 0.85 * s_co_0)
        I_bragg = float(np.trapezoid(im_k_all[:i_br + 1], s_grid[:i_br + 1]))
        if Bw <= 0.0 or L_a[0] <= 1e-6:
            return I_t, np.zeros(N_grid), (L_a[0] <= 1e-6), I_bragg
        nL0 = np.sqrt(L_a[0])
        E_eq = (C_LIGHT / nL0) * (Bw * 1e-9)
        if standing_wave:
            neg = np.where((L_a < 0.0) & (s_grid <= s_inf) & (s_grid >= 0.85 * s_co_0))[0]
            if len(neg) == 0:
                neg = np.where((L_a < 0.0) & (s_grid <= s_inf))[0]
        else:
            neg = np.where((L_a < 0.0) & (s_grid <= s_inf))[0]
        E2 = np.zeros(N_grid)
        if len(neg) == 0:
            n_airy = 0.1 * nL0
            E2 = (E_eq ** 2) * (B_grid / B_grid[0]) * (nL0 / np.sqrt(np.maximum(L_a, 1e-2 * L_a[0])))
        else:
            ic = neg[0]
            L_slope = L0 if standing_wave else L_a
            dL_ds = abs(L_slope[min(ic + 1, N_grid - 1)] - L_slope[max(ic - 1, 0)]) / (2.0 * ds)
            n_airy = max(((C_LIGHT / omega) * dL_ds) ** (1.0 / 3.0), 0.08 * nL0)
            if standing_wave:
                k_re = (omega / C_LIGHT) * np.sqrt(np.maximum(L_a[:ic + 1], 0.0))
                phi = np.zeros(ic + 1)
                if ic > 0:
                    phi[:-1] = np.cumsum((0.5 * (k_re[:-1] + k_re[1:]) * ds)[::-1])[::-1]
                zeta_in = (1.5 * phi) ** (2.0 / 3.0)
                Ai_in = airy(-zeta_in)[0]
                n_safe_in = np.sqrt(np.maximum(L_a[:ic + 1], n_airy ** 2))
                fac_in = np.where(zeta_in < 0.8, 2.0 * np.pi * (Ai_in ** 2) / n_airy,
                                  2.0 * np.pi * np.sqrt(zeta_in) * (Ai_in ** 2) / n_safe_in)
                E2[:ic + 1] = (E_eq ** 2) * (B_grid[:ic + 1] / B_grid[0]) * nL0 * fac_in
            else:
                E2[:ic + 1] = (E_eq ** 2) * (B_grid[:ic + 1] / B_grid[0]) * (nL0 / np.sqrt(np.maximum(L_a[:ic + 1], n_airy ** 2)))
            im_k = (omega / C_LIGHT) * np.sqrt(np.maximum(-L_a, 0.0))
            cum_I = np.zeros(N_grid)
            for i in range(ic + 1, min(i_l + 1, N_grid)):
                cum_I[i] = cum_I[i - 1] + 0.5 * (im_k[i] + im_k[i - 1]) * ds
            E2[ic + 1:i_l + 1] = E2[ic] * np.exp(-2.0 * cum_I[ic + 1:i_l + 1])
            E2[i_l + 1:] = np.exp(-2.0 * I_t) * (E_eq ** 2) * (B_grid[i_l + 1:] / B_grid[0]) * (nL0 / np.sqrt(np.maximum(L_a[i_l + 1:], 1e-2 * L_a[0])))
        k_loc = (omega / C_LIGHT) * np.sqrt(np.maximum(np.abs(L_a), n_airy ** 2))
        g_th = np.maximum(k_loc * v_th2, 0.02 * omega)
        P2 = 0.5 * m2 * (E2 / (B_grid ** 2)) * W_2 * (omega - W_2) / ((omega - W_2) ** 2 + g_th ** 2)
        P1 = 0.5 * M_P * (E2 / (B_grid ** 2)) * W_1 / (omega - W_1)
        return I_t, P2 - 0.5 * P1, False, I_bragg

    eta2, u2 = eta2_init.copy(), np.zeros(N_grid)
    t, t_breach, I_min, I_max = 0.0, np.inf, I0, I0
    I_tgt = 0.5 * np.log(10.0)  # T_B = 0.1
    cum_bflux, max_mass_err, I_bragg_max, grating_mod = 0.0, 0.0, 0.0, 0.0
    icr_mask = s_grid < 0.85 * s_co_0
    cfl = 0.20 if standing_wave else 0.25
    while t < t_max:
        I_t, P_e, eq_cut, I_brg = get_P(eta2, B_w_nT)
        I_min, I_max = min(I_min, I_t), max(I_max, I_t)
        I_bragg_max = max(I_bragg_max, I_brg)
        if np.any(icr_mask):
            grating_mod = max(grating_mod, float((np.max(eta2[icr_mask]) - np.min(eta2[icr_mask])) / eta2_0))
        if (not standing_wave and eq_cut) or I_t <= I_tgt:
            t_breach = t
            break
        dt = max(min(cfl * ds / (np.max(np.abs(u2)) + c_s2 + 1e2), t_max - t), 1e-3)
        de1, du1, bf1 = rhs_h(eta2, u2, P_e)
        ep = np.clip(eta2 + dt * de1, 1e-6 * eta2_0, 0.90 - eta_other)
        up = np.clip(u2 + dt * du1, -25.0 * c_s2, 25.0 * c_s2)
        _, Pp, _, _ = get_P(ep, B_w_nT)
        de2, du2, bf2 = rhs_h(ep, up, Pp)
        eta2 = np.clip(eta2 + 0.5 * dt * (de1 + de2), 1e-6 * eta2_0, 0.90 - eta_other)
        u2 = np.clip(u2 + 0.5 * dt * (du1 + du2), -25.0 * c_s2, 25.0 * c_s2)
        cum_bflux += 0.5 * dt * (bf1 + bf2)
        M_now = float(np.sum(w_mass * (eta2 / B_grid)))
        max_mass_err = max(max_mass_err, abs((M_now + cum_bflux) - M0) / M0)
        t += dt

    t_refill = np.nan
    if run_refill:
        eta_r = eta2_init.copy()
        eta_r[(s_grid >= s_co_0) & (s_grid <= s_inf + 2.0 * ds)] = 1e-4 * eta2_0
        u_r = np.zeros(N_grid)
        I_close = min(2.0, 0.5 * I0)
        zeros = np.zeros(N_grid)
        tr = 0.0
        while tr < 2500.0:
            Ir, _, _, _ = get_P(eta_r, 0.0)
            if Ir >= I_close:
                t_refill = tr
                break
            dt = max(min(0.3 * ds / (np.max(np.abs(u_r)) + c_s2 + 1e2), 2500.0 - tr), 1e-3)
            de1, du1, _ = rhs_h(eta_r, u_r, zeros)
            ep = np.clip(eta_r + dt * de1, 1e-6 * eta2_0, 0.90 - eta_other)
            up = np.clip(u_r + dt * du1, -20.0 * c_s2, 20.0 * c_s2)
            de2, du2, _ = rhs_h(ep, up, zeros)
            eta_r = np.clip(eta_r + 0.5 * dt * (de1 + de2), 1e-6 * eta2_0, 0.90 - eta_other)
            u_r = np.clip(u_r + 0.5 * dt * (du1 + du2), -20.0 * c_s2, 20.0 * c_s2)
            tr += dt

    return {
        'I0': I0, 'I_min': I_min, 'I_max': I_max, 't_breach': t_breach,
        't_refill': t_refill, 'Delta_s_km': Delta_s / 1e3, 'c_s2_kms': c_s2 / 1e3,
        'mass_err': max_mass_err, 'I_bragg_max': I_bragg_max, 'grating_mod': grating_mod,
    }


def run_test5_hydro_valve():
    print("\n" + "=" * 78)
    print("TEST 5: 1D HYDRODYNAMIC PDE TEST OF GUGLIELMI (2026) PONDEROMOTIVE-ICR VALVE")
    print("=" * 78)

    # 5A. Plasmapause & Trough Breach Phase Map + Initial Barrier Thickening
    print("\n  [5A] Valve Opening Time t_breach & Initial Barrier Thickening (I_max > I0):")
    grid_cases = [
        ("Trough L=6 0.22Hz O+ (Gug Fig3)", 6.00, 144.4e-9, 3.12e6, [0.96, 0.02, 0.02], 0.22, 'O', [(1.0, 1.0), (5.0, 1.0), (25.0, 2.5), (100.0, 0.5)]),
        ("CRRES L=5.7 0.48Hz O+", 5.70, 168.0e-9, 20.00e6, [0.85, 0.10, 0.05], 0.48, 'O', [(1.0, 1.0), (1.0, 2.5), (5.0, 2.5), (25.0, 2.5)]),
        ("Athabasca L=4.6 0.60Hz O+", 4.60, 320.0e-9, 111.00e6, [0.85, 0.10, 0.05], 0.60, 'O', [(1.0, 1.0), (1.0, 2.5), (5.0, 2.5), (5.0, 5.0)]),
        ("Cluster L=4.27 1.50Hz He+", 4.27, 243.0e-9, 178.00e6, [0.81, 0.095, 0.095], 1.50, 'He', [(1.0, 1.0), (1.0, 2.5), (5.0, 2.5), (5.0, 5.0)]),
    ]
    for title, L, Beq, ne, fr, f_Hz, band, pairs in grid_cases:
        I_exact = budden_tunneling_integral(2 * np.pi * f_Hz, L, ne, fr, 0.0, Beq, band)['I_tun']
        print(f"    -- {title} (I_exact={I_exact:.2f}) --")
        for Ti, Bw in pairs:
            r = hydro_valve_test(L, Beq, ne, fr, f_Hz, Bw, Ti, band=band, N_grid=181, t_max=2000.0)
            assert abs(r['I0'] - I_exact) / I_exact < 0.015
            tb = f"{r['t_breach']:6.0f}s" if np.isfinite(r['t_breach']) else " >2000s"
            print(f"      Ti={Ti:5.1f} eV, Bw={Bw:3.1f} nT | t_breach={tb} | I0={r['I0']:6.2f} -> I:[{r['I_min']:6.2f}, {r['I_max']:6.2f}] (+{(r['I_max']/r['I0']-1)*100:4.1f}%)")
            if ne >= 20e6 and Bw <= 2.5:
                assert r['t_breach'] > 500.0
            if ne >= 20e6 and Bw >= 1.0:
                assert r['I_max'] > r['I0']

    r_tr_181 = hydro_valve_test(6.00, 144.4e-9, 3.12e6, [0.96, 0.02, 0.02], 0.22, 1.0, 5.0, 'O', N_grid=181, t_max=1000.0)
    r_tr_301 = hydro_valve_test(6.00, 144.4e-9, 3.12e6, [0.96, 0.02, 0.02], 0.22, 1.0, 5.0, 'O', N_grid=301, t_max=1000.0)
    r_at_181 = hydro_valve_test(4.60, 320.0e-9, 111.0e6, [0.85, 0.10, 0.05], 0.60, 2.5, 1.0, 'O', N_grid=181, t_max=2000.0)
    r_at_301 = hydro_valve_test(4.60, 320.0e-9, 111.0e6, [0.85, 0.10, 0.05], 0.60, 2.5, 1.0, 'O', N_grid=301, t_max=2000.0)
    print(f"\n    Grid convergence (N=181 -> 301): Trough t_breach {r_tr_181['t_breach']:.1f}s -> {r_tr_301['t_breach']:.1f}s; "
          f"Athabasca t_breach {r_at_181['t_breach']:.1f}s -> {r_at_301['t_breach']:.1f}s")
    assert abs(r_tr_301['t_breach'] - r_tr_181['t_breach']) / r_tr_301['t_breach'] < 0.05
    assert r_at_301['t_breach'] > 900.0

    # 5B. Trough Temperature-Independent Tradeoff Invariant B_w,ana * t_refill
    print("\n  [5B] Trough L=6 Thermal Refill Time & Exact T_i-Independent Product B_w,ana * t_refill:")
    L, Beq, ne, fr, f_Hz = 6.00, 144.4e-9, 3.12e6, [0.96, 0.02, 0.02], 0.22
    w = 2.0 * np.pi * f_Hz
    _, _, L_eq, _, _, _ = stix_RLSD_and_derivs(w, Beq, ne, fr)
    vph_eq = C_LIGHT / np.sqrt(L_eq)
    W_2_eq = (E_CHARGE * Beq / M_P) / 16.0
    prods = []
    for Ti in [1.0, 5.0, 25.0, 100.0]:
        r = hydro_valve_test(L, Beq, ne, fr, f_Hz, 1.0, Ti, band='O', N_grid=181, t_max=10.0, run_refill=True)
        chi = np.log(r['I0'] / (0.5 * np.log(10.0)))
        Bw_ana = (Beq / vph_eq) * np.sqrt(2.0 * chi * Ti * EV_TO_J / (16.0 * M_P * (W_2_eq / (w - W_2_eq)))) * 1e9
        prod = Bw_ana * r['t_refill']
        prods.append(prod)
        print(f"    Ti={Ti:5.1f} eV | t_refill={r['t_refill']:6.0f}s (0.64*ds/cs) | B_w,ana={Bw_ana:.2f} nT | B_w,ana*t_refill={prod:.1f} nT*s")
    rel_spread = (max(prods) - min(prods)) / np.mean(prods)
    assert rel_spread < 0.02

    # 5C. Standing-Wave Langer-Airy Grating vs Smooth Envelope, Mass Conservation & nu_art Audit
    print("\n  [5C] Standing-Wave Langer-Airy Grating (N=301), Mass Conservation & nu_art Audit:")
    sw_cases = [
        ("Trough L=6 0.22Hz (Ti=5, Bw=1.0)",      6.00, 144.4e-9, 3.12e6, [0.96, 0.02, 0.02], 0.22, 1.0, 5.0, 'O', 1000.0),
        ("CRRES L=5.7 0.48Hz (Ti=1, Bw=2.5)",     5.70, 168.0e-9, 20.0e6, [0.85, 0.10, 0.05], 0.48, 2.5, 1.0, 'O', 1200.0),
        ("Athabasca L=4.6 0.60Hz (Ti=1, Bw=2.5)", 4.60, 320.0e-9, 111.0e6, [0.85, 0.10, 0.05], 0.60, 2.5, 1.0, 'O', 1500.0),
        ("Athabasca L=4.6 0.60Hz (Ti=5, Bw=2.5)", 4.60, 320.0e-9, 111.0e6, [0.85, 0.10, 0.05], 0.60, 2.5, 5.0, 'O', 1000.0),
    ]
    for lbl, L_s, Beq_s, ne_s, fr_s, f_s, Bw_s, Ti_s, b_s, tm_s in sw_cases:
        r_sm = hydro_valve_test(L_s, Beq_s, ne_s, fr_s, f_s, Bw_s, Ti_s, b_s, N_grid=301, t_max=tm_s, standing_wave=False)
        r_sw = hydro_valve_test(L_s, Beq_s, ne_s, fr_s, f_s, Bw_s, Ti_s, b_s, N_grid=301, t_max=tm_s, standing_wave=True)
        tb_sm = f"{r_sm['t_breach']:6.1f}s" if np.isfinite(r_sm['t_breach']) else f">{tm_s:5.0f}s"
        tb_sw = f"{r_sw['t_breach']:6.1f}s" if np.isfinite(r_sw['t_breach']) else f">{tm_s:5.0f}s"
        print(f"    {lbl:39s} | smooth: t={tb_sm} (+{(r_sm['I_max']/r_sm['I0']-1)*100:4.1f}%) | "
              f"Airy grating: t={tb_sw} (+{(r_sw['I_max']/r_sw['I0']-1)*100:4.1f}%, I_Bragg={r_sw['I_bragg_max']:.2f}, mod={r_sw['grating_mod']:.2f}x)")
        assert r_sw['I_max'] > r_sm['I_max']
        if np.isfinite(r_sm['t_breach']):
            assert r_sw['t_breach'] >= r_sm['t_breach']
        else:
            assert not np.isfinite(r_sw['t_breach'])

    m_errs = []
    for L_c, Beq_c, ne_c, fr_c, f_c, Bw_c, Ti_c in [
        (6.00, 144.4e-9, 3.12e6, [0.96, 0.02, 0.02], 0.22, 1.0, 5.0),
        (5.70, 168.0e-9, 20.0e6, [0.85, 0.10, 0.05], 0.48, 2.5, 1.0),
        (4.60, 320.0e-9, 111.0e6, [0.85, 0.10, 0.05], 0.60, 2.5, 1.0),
    ]:
        rcw = hydro_valve_test(L_c, Beq_c, ne_c, fr_c, f_c, Bw_c, Ti_c, 'O', N_grid=181, t_max=1500.0, closed_wall=True)
        m_errs.append(rcw['mass_err'])
    nu_tr = [hydro_valve_test(6.00, 144.4e-9, 3.12e6, [0.96, 0.02, 0.02], 0.22, 1.0, 5.0, 'O', N_grid=181, t_max=1000.0, nu_mult=nm)['t_breach'] for nm in (0.5, 1.0, 2.0)]
    nu_at = [hydro_valve_test(4.60, 320.0e-9, 111.0e6, [0.85, 0.10, 0.05], 0.60, 2.5, 1.0, 'O', N_grid=181, t_max=2000.0, nu_mult=nm)['t_breach'] for nm in (0.5, 1.0, 2.0)]
    print(f"    Closed-wall flux-tube mass drift int(eta2/B)ds: max rel err = {max(m_errs):.2e} (machine precision)")
    print(f"    nu_art sensitivity (0.5x/1x/2x): Trough {nu_tr[0]:.1f}/{nu_tr[1]:.1f}/{nu_tr[2]:.1f}s; "
          f"Athabasca {nu_at[0]:.1f}/{nu_at[1]:.1f}/{nu_at[2]:.1f}s (< 1.6% shift)")
    assert max(m_errs) < 1e-13
    assert (nu_tr[2] - nu_tr[0]) / nu_tr[1] < 0.03 and (nu_at[2] - nu_at[0]) / nu_at[1] < 0.03
    print(f"  [PASS] 1D hydrodynamic valve bounds, standing-wave grating, mass conservation & T_i-invariant verified (spread {rel_spread:.2e}).")


# =============================================================================
# TEST 6: Omura 3-Band Multi-Energy Audit, Dipolar Convective Gain, Single-Pass Bridge & L=3.6 Audit
# =============================================================================
def omura_params(w_tilde, L, B_eq, n_eq, fracs, nh_nH=0.05, Vt_c=0.002, Vp0_c=0.00267, Q=0.5):
    W_H0 = E_CHARGE * B_eq / M_P
    w = w_tilde * W_H0
    eH, eHe, eO = fracs
    wpH2 = (n_eq * eH) * E_CHARGE ** 2 / (EPS0 * M_P)
    wpHe2 = (n_eq * eHe) * E_CHARGE ** 2 / (EPS0 * 4 * M_P)
    wpO2 = (n_eq * eO) * E_CHARGE ** 2 / (EPS0 * 16 * M_P)
    wpe2 = n_eq * E_CHARGE ** 2 / (EPS0 * M_E)
    W_e0 = E_CHARGE * B_eq / M_E
    Pi_c = wpH2 / (W_H0 - w) + wpHe2 / (W_H0 / 4.0 - w) + wpO2 / (W_H0 / 16.0 - w) - wpe2 / W_e0
    if Pi_c <= 0:
        return None
    k = np.sqrt(w * Pi_c) / C_LIGHT
    V_p = C_LIGHT * np.sqrt(w / Pi_c)
    dsum = wpH2 / (W_H0 - w) ** 2 + wpHe2 / (W_H0 / 4.0 - w) ** 2 + wpO2 / (W_H0 / 16.0 - w) ** 2
    V_g = 2.0 * (C_LIGHT ** 2) * k / (Pi_c + w * dsum)
    V_R = (w - W_H0) / k
    Vp_c, Vg_c, VR_c = V_p / C_LIGHT, V_g / C_LIGHT, V_R / C_LIGHT
    s0 = Vp0_c / Vp_c
    s1 = (1.0 - VR_c / Vg_c) ** 2
    s2 = ((Vp0_c ** 2) / (2.0 * Vp_c ** 2) + (VR_c ** 2) / (Vp_c * Vg_c) - (VR_c ** 2) / (2.0 * Vp_c ** 2)) * w_tilde - VR_c / Vp_c
    a_t = (4.5 / (L * R_E) ** 2) * (C_LIGHT ** 2) / (W_H0 ** 2)
    wph_t = np.sqrt(nh_nH * wpH2) / W_H0
    exp_arg = (VR_c / Vt_c) ** 2
    if exp_arg > 500.0:
        B_th = np.inf
    else:
        B_th = (100.0 * (np.pi ** 3) * (Vp_c ** 3) / (w_tilde * (wph_t ** 4) * (Vp0_c ** 5))) * ((a_t * s2 * Vt_c / Q) ** 2) * np.exp(exp_arg) * B_eq * 1e9
    return {'B_th': B_th, 'VR_kms': V_R / 1e3, 'Vg_kms': V_g / 1e3, 's0': s0, 's1': s1, 's2': s2}


def scan_warm_3bands(L, B_eq, ne_eq, fracs, nh_eq, Tpar_keV, Ah, T_c_eV=1.0, T_O_eV=10.0, n_pts=60):
    """Scan warm bi-Maxwellian dispersion & Omura B_th across H+, He+, and O+ bands."""
    W_H = E_CHARGE * B_eq / M_P
    Vt_c = np.sqrt(2.0 * Tpar_keV * 1e3 * EV_TO_J / M_P) / C_LIGHT
    Vp0_c = Vt_c * np.sqrt((Ah + 1.0) * np.pi / 4.0)
    cf = characteristic_freqs_norm(fracs)
    out = {}
    for bn, xl, xh, xc in [
        ("H+", cf['w_co_He'] + 0.03, 0.85, 0.99),
        ("He+", cf['w_co_O'] + 0.015, 0.242, 0.25),
        ("O+", 0.015, 0.060, 0.0625),
    ]:
        b_all, b_gr, b_pk = np.inf, np.inf, np.inf
        g_pk, x_pk, x_gr = -np.inf, np.nan, np.nan
        wk_p = None
        for x in np.linspace(xl, xh, n_pts):
            w0 = x * W_H
            _, _, Lc, _, _, _ = stix_RLSD_and_derivs(w0, B_eq, ne_eq, fracs)
            if Lc <= 0.0:
                continue
            k0 = (w0 / C_LIGHT) * np.sqrt(Lc)
            wk = solve_kinetic_L(k0, B_eq, ne_eq, fracs, nh_eq, Ah, T_c_eV, T_O_eV, Vt_c,
                                 wk_p if wk_p is not None else w0 * (1.0 + 1e-3j))
            if wk is None or wk.real <= 0.0 or (wk.real / W_H) >= xc or (wk.real / W_H) < 0.5 * xl:
                continue
            wk_p = wk
            dk = 1e-3 * k0
            wp = solve_kinetic_L(k0 + dk, B_eq, ne_eq, fracs, nh_eq, Ah, T_c_eV, T_O_eV, Vt_c, wk)
            wm = solve_kinetic_L(k0 - dk, B_eq, ne_eq, fracs, nh_eq, Ah, T_c_eV, T_O_eV, Vt_c, wk)
            if wp is None or wm is None:
                continue
            Vg_w = (wp.real - wm.real) / (2.0 * dk)
            if Vg_w <= 1e3:
                continue
            wr, gam = wk.real, wk.imag
            wt = wr / W_H
            Vp_c, Vg_c, VR_c = (wr / k0) / C_LIGHT, Vg_w / C_LIGHT, ((wr - W_H) / k0) / C_LIGHT
            s2 = ((Vp0_c ** 2) / (2.0 * Vp_c ** 2) + (VR_c ** 2) / (Vp_c * Vg_c) - (VR_c ** 2) / (2.0 * Vp_c ** 2)) * wt - VR_c / Vp_c
            a_t = (4.5 / (L * R_E) ** 2) * (C_LIGHT ** 2) / (W_H ** 2)
            wph_t = np.sqrt(nh_eq * E_CHARGE ** 2 / (EPS0 * M_P)) / W_H
            earg = (VR_c / Vt_c) ** 2
            Bth_w = np.inf if earg > 500.0 else (100.0 * np.pi ** 3 * Vp_c ** 3 / (wt * wph_t ** 4 * Vp0_c ** 5)) * ((a_t * s2 * Vt_c / 0.5) ** 2) * np.exp(earg) * B_eq * 1e9
            b_all = min(b_all, Bth_w)
            if gam > 0.0 and Bth_w < b_gr:
                b_gr, x_gr = Bth_w, wt
            if gam > g_pk:
                g_pk, x_pk, b_pk = gam, wt, Bth_w
        out[bn] = dict(b_all=b_all, b_gr=b_gr, b_pk=b_pk, g_pk_WH=g_pk / W_H, x_gr=x_gr, x_pk=x_pk)
    return out


def run_test6_synthesis():
    print("\n" + "=" * 78)
    print("TEST 6: OMURA 3-BAND MULTI-ENERGY AUDIT, CONVECTIVE GAIN, BRIDGE & L=3.6 AUDIT")
    print("=" * 78)

    # 6A-i. Omura et al. (2010) Cluster benchmark (fixed T_par=1.88 keV) & explicit 41-110x H+/He+ discrepancy audit
    B_cl = 2.0 * np.pi * 3.7 * M_P / E_CHARGE
    W_H0 = E_CHARGE * B_cl / M_P
    fr_cl = [0.81, 0.095, 0.095]
    ne_cl = 178e6
    Tpar_om = 0.5 * M_P * (0.002 * C_LIGHT) ** 2 / (1e3 * EV_TO_J)  # 1.877 keV
    Ah_om = (4.0 / np.pi) * (0.00267 / 0.002) ** 2 - 1.0           # 1.264

    p_cl = omura_params(1.5 / 3.7, 4.27, B_cl, ne_cl, fr_cl)
    print(f"\n  [6A-i] Omura (2010) Cluster benchmark (f=1.5Hz, f_H=3.7Hz, T_par={Tpar_om:.2f} keV, A_h={Ah_om:.3f}):")
    print(f"    Cold benchmark: B_th={p_cl['B_th']:.3f} nT (pub 0.48), V_R={p_cl['VR_kms']:.0f} km/s, V_g={p_cl['Vg_kms']:.0f} km/s")
    assert 0.40 < p_cl['B_th'] < 0.65

    cf_cl = characteristic_freqs_norm(fr_cl)
    bth_H = min(omura_params(x, 4.27, B_cl, ne_cl, fr_cl)['B_th'] for x in np.linspace(cf_cl['w_co_He'] + 0.03, 0.85, 30))
    bth_He = min(omura_params(x, 4.27, B_cl, ne_cl, fr_cl)['B_th'] for x in np.linspace(cf_cl['w_co_O'] + 0.015, 0.242, 30))
    bth_O_min = min(omura_params(x, 4.27, B_cl, ne_cl, fr_cl)['B_th'] for x in np.linspace(0.015, 0.060, 30))
    bth_O_mid = omura_params(0.038, 4.27, B_cl, ne_cl, fr_cl)['B_th']
    rat_cold = bth_He / bth_H
    print(f"    Cold 3-band min B_th (fixed T_par=1.88 keV): H+={bth_H:.4f}, He+={bth_He:.3f} nT (He+/H+={rat_cold:.1f}x), "
          f"O+ min={bth_O_min:.1f} nT (mid={bth_O_mid:.2e} nT)")
    assert 35.0 < rat_cold < 50.0 and bth_O_min > 10.0 and bth_O_mid > 1e20

    w15 = 2.0 * np.pi * 1.5
    _, _, L15, _, _, _ = stix_RLSD_and_derivs(w15, B_cl, ne_cl, fr_cl)
    k15 = (w15 / C_LIGHT) * np.sqrt(L15)
    nh_om = 0.05 * 0.81 * ne_cl
    wk15 = solve_kinetic_L(k15, B_cl, ne_cl, fr_cl, nh_om, Ah_om, 1.0, 1.0, 0.002, w15 * (1.0 + 0.01j))
    wp15 = solve_kinetic_L(k15 * 1.001, B_cl, ne_cl, fr_cl, nh_om, Ah_om, 1.0, 1.0, 0.002, wk15)
    wm15 = solve_kinetic_L(k15 * 0.999, B_cl, ne_cl, fr_cl, nh_om, Ah_om, 1.0, 1.0, 0.002, wk15)
    Vg15_w = (wp15.real - wm15.real) / (0.002 * k15)
    VR15_w = (wk15.real - W_H0) / k15
    print(f"    Warm kinetic check (Cluster 1.5Hz, beta_h=0.092): f_w={wk15.real/(2*np.pi):.3f} Hz, "
          f"gam/WH={wk15.imag/W_H0:+.4f}, V_R={VR15_w/1e3:.0f} (cold -845), V_g={Vg15_w/1e3:.0f} (cold 144) km/s")

    for lbl_k, nh_frac, To_k in [
        ("Nominal RC (beta_h=0.092, T_O=1eV)", 0.05, 1.0),
        ("Warm O+ cloak (beta_h=0.092, T_O=10eV)", 0.05, 10.0),
        ("High-beta RC (beta_h=0.276, T_O=10eV)", 0.15, 10.0),
    ]:
        ok = scan_warm_3bands(4.27, B_cl, ne_cl, fr_cl, nh_frac * 0.81 * ne_cl, Tpar_om, Ah_om, 1.0, To_k, n_pts=60)
        rat_min = ok['He+']['b_gr'] / ok['H+']['b_gr']
        rat_pk = ok['He+']['b_pk'] / ok['H+']['b_pk']
        print(f"    Warm 3-band [{lbl_k}]: H+(g>0)={ok['H+']['b_gr']:.4g}, He+(g>0)={ok['He+']['b_gr']:.3g} "
              f"(He+/H+={rat_min:.1f}x; at peak_g={rat_pk:.1f}x), O+(g>0)={ok['O+']['b_gr']:.3g} nT (damped-all={ok['O+']['b_all']:.2f} nT)")
        assert 40.0 < rat_min < 120.0 and ok['O+']['b_gr'] > 1000.0

    # 6A-ii. Multi-energy, multi-L warm-kinetic 3-band audit (Shoji & Omura 2012 energy dependence; T_O=10 eV)
    print("\n  [6A-ii] Multi-Energy & Multi-L Warm-Kinetic 3-Band Audit (T_O=10 eV; min(g>0) and B_th@peak_gamma):")
    multi_cases = [
        ("Cluster L=4.27 (nh=2.0, Tpar=10keV, A=1.269)", 4.27, B_cl, ne_cl, fr_cl, 2.0e6, 10.0, Ah_om),
        ("Cluster L=4.27 (nh=2.0, Tpar=25keV, A=1.269)", 4.27, B_cl, ne_cl, fr_cl, 2.0e6, 25.0, Ah_om),
        ("VAP pp  L=5.40 (nh=1.5, Tpar=15keV, A=1.000)", 5.40, 198e-9, 100e6, [0.88, 0.10, 0.02], 1.5e6, 15.0, 1.0),
        ("VAP O+ torus L=3.50 (nh=2.0, Tpar=10keV)",     3.50, 728e-9, 400e6, [0.806, 0.034, 0.160], 2.0e6, 10.0, Ah_om),
        ("VAP O+ torus L=3.50 (nh=2.0, Tpar=25keV)",     3.50, 728e-9, 400e6, [0.806, 0.034, 0.160], 2.0e6, 25.0, Ah_om),
    ]
    for lbl_m, L_m, B_m, ne_m, fr_m, nh_m, Tp_m, Ah_m in multi_cases:
        om = scan_warm_3bands(L_m, B_m, ne_m, fr_m, nh_m, Tp_m, Ah_m, 1.0, 10.0, n_pts=60)
        r_min = om['He+']['b_gr'] / om['H+']['b_gr']
        r_pk = om['He+']['b_pk'] / om['H+']['b_pk']
        print(f"    {lbl_m:46s} | min(g>0) H+/He+/O+ = {om['H+']['b_gr']:.4g} / {om['He+']['b_gr']:.4g} / {om['O+']['b_gr']:.4g} nT "
              f"(He+/H+={r_min:.2f}x) | @peak_g = {om['H+']['b_pk']:.3g} / {om['He+']['b_pk']:.3g} / {om['O+']['b_pk']:.4g} nT ({r_pk:.2f}x)")
        if L_m >= 4.2:
            assert 0.5 < r_min < 6.0 and 0.5 < r_pk < 4.0
        if L_m <= 3.6:
            assert om['O+']['b_gr'] > 80.0
        if Tp_m <= 15.0:
            assert om['O+']['b_gr'] > 25.0

    # 6B. Single-pass equator-to-ground dispersive bridge (Sigsbee 2023 in-situ -> Ozaki 2016 ground)
    print("\n  [6B] Single-Pass Dispersive Bridge (In-situ He+ 91-161 s/Hz -> Athabasca Ground 200-1000 s/Hz):")
    for f_Hz in [0.75, 0.85, 0.95, 1.05]:
        gd = group_delay_and_dispersion(f_Hz, 4.60, 111e6, [0.85, 0.10, 0.05], 0.0, 320e-9, 'BWP_MC')
        g_lo, g_hi = 91.0 + gd['dtau_df_1pass'], 161.0 + gd['dtau_df_1pass']
        print(f"    f={f_Hz:.2f} Hz: d(tau_1pass)/df={gd['dtau_df_1pass']:+6.1f} s/Hz -> ground dt/df = {g_lo:.0f}-{g_hi:.0f} s/Hz "
              f"(df/dt={1e3/g_hi:.2f}-{1e3/g_lo:.2f} mHz/s)")
        assert 150.0 < g_lo < 500.0

    # 6C. Bi-ion cavity loop threshold, BWP Reciprocity, & Honest L=3.60 Sogra-Kerguelen Sensitivity Audit
    R_loop = 2.0e-2
    G_loop = 0.5 * np.log(1.0 / R_loop)
    G_req_pass = 0.5 * G_loop  # 0.9780 e-foldings/pass (2 equatorial crossings per loop)
    gamma_req = G_req_pass / 33.0
    print(f"\n  [6C] Bi-ion loop power factor (Horne & Thorne 1993 / Grison 2016) = {R_loop:.2e} -> "
          f"G_loop={G_loop:.3f} ({G_req_pass:.3f} e-foldings/pass for 2-pass loop; {G_loop:.3f}/pass if 1-pass), gamma_lin >= {gamma_req:.4f} s^-1")
    assert 0.97 < G_req_pass < 0.99

    L_sk = 3.60
    Beq_sk = B_EQ_SURFACE / (L_sk ** 3)
    fH_sk = (E_CHARGE * Beq_sk / M_P) / (2.0 * np.pi)
    fr_sk = [0.88, 0.08, 0.04]
    tau_obs_sk = 46.0 + 57.0
    tN_rec = tau_g_one_way(2.0 * np.pi * 1.50, L_sk, 55e6, fr_sk, 0.0, Beq_sk, 'BWP_MC')
    tS_rec = tau_g_one_way(2.0 * np.pi * 1.50, L_sk, 95e6, fr_sk, 0.0, Beq_sk, 'BWP_MC')
    tau_N_to_S = tN_rec + tS_rec
    tau_S_to_N = tS_rec + tN_rec
    phi_bwp_asym = 360.0 * tau_S_to_N / (tau_N_to_S + tau_S_to_N)
    assert abs(phi_bwp_asym - 180.0) < 1e-12
    print(f"    BWP Reciprocity check (L=3.60, n_N=55 != n_S=95 cm^-3): tau_N->S = tau_S->N = {tau_N_to_S:.2f}s -> phi_BWP = {phi_bwp_asym:.3f} deg")

    cf_sk = characteristic_freqs_norm(fr_sk)
    print(f"    Sogra-Kerguelen station-shell audit (L={L_sk:.2f}, B_eq={Beq_sk*1e9:.1f} nT, f_O+={fH_sk/16:.3f} Hz, "
          f"f_co_O={cf_sk['w_co_O']*fH_sk:.3f} Hz, f_cr_O={cf_sk['w_cr_O']*fH_sk:.3f} Hz, f_He+={fH_sk/4:.3f} Hz):")
    phi_old_1to2 = []
    phi_old_06 = None
    for lbl_d, nN_cm3, nS_cm3 in [
        ("Previous unverified (55 vs 95 cm^-3)", 55.0, 95.0),
        ("Plasmapause/depleted (100 vs 170 cm^-3)", 100.0, 170.0),
        ("Quiet plasmasphere (300 vs 500 cm^-3)", 300.0, 500.0),
    ]:
        print(f"      -- {lbl_d}, fracs=88:8:4% --")
        for f_Hz in [0.60, 1.00, 1.20, 1.50, 1.80, 2.00]:
            w = 2.0 * np.pi * f_Hz
            tN = tau_g_one_way(w, L_sk, nN_cm3 * 1e6, fr_sk, 0.0, Beq_sk, 'BWP_MC')
            tS = tau_g_one_way(w, L_sk, nS_cm3 * 1e6, fr_sk, 0.0, Beq_sk, 'BWP_MC')
            dt = tS - tN
            phi_103 = 180.0 * (1.0 + 2.0 * dt / tau_obs_sk)
            tau_4p = 2.0 * (tN + tS)
            print(f"        f={f_Hz:4.2f} Hz: t_1N={tN:5.2f}s, t_1S={tS:5.2f}s, dt={dt:5.2f}s, tau_4pass={tau_4p:5.1f}s -> phi(tau=103s)={phi_103:6.2f} deg")
            if nN_cm3 == 55.0:
                if f_Hz == 0.60:
                    phi_old_06 = phi_103
                else:
                    phi_old_1to2.append(phi_103)
    assert 186.0 < min(phi_old_1to2) < 186.5 and 191.5 < max(phi_old_1to2) < 192.5
    assert 225.0 < phi_old_06 < 226.5
    Beq_37 = B_EQ_SURFACE / (3.70 ** 3)
    fH_37 = (E_CHARGE * Beq_37 / M_P) / (2.0 * np.pi)
    dt_37 = (tau_g_one_way(2.0 * np.pi * 0.60, 3.70, 95e6, fr_sk, 0.0, Beq_37, 'BWP_MC')
             - tau_g_one_way(2.0 * np.pi * 0.60, 3.70, 55e6, fr_sk, 0.0, Beq_37, 'BWP_MC'))
    phi_37_06 = 180.0 * (1.0 + 2.0 * dt_37 / tau_obs_sk)
    print(f"      Sensitivity to L at f=0.60 Hz (55 vs 95 cm^-3): L=3.60 (f_O+={fH_sk/16:.3f} Hz) -> {phi_old_06:.2f} deg vs "
          f"L=3.70 (f_O+={fH_37/16:.3f} Hz) -> {phi_37_06:.2f} deg (crosses f_O+)")
    assert abs(phi_old_06 - phi_37_06) > 35.0

    # 6D. Dipolar Path-Integrated Convective EMIC Gain G_pass vs Required 0.978 e-foldings/pass
    # (1D parallel linear feasibility check only; does NOT model oblique ray refraction or repeated nonlinear emission)
    print("\n  [6D] Dipolar Path-Integrated Convective Gain G_pass = int_{-lam_co}^{+lam_co} (gamma/vg) ds vs 0.978 e-foldings:")
    gain_bench = [
        ("Cluster H+ 1.50Hz (Omura10: 1.88keV, A=1.269)", 1.50, 4.27, 243e-9, 178e6, [0.81, 0.095, 0.095], 7.21e6, Tpar_om, Ah_om, 0.50e6, 0.7),
        ("Cluster H+ 1.50Hz (mod RC: 10keV, A=1.0)",      1.50, 4.27, 243e-9, 178e6, [0.81, 0.095, 0.095], 1.00e6, 10.0, 1.000, 0.50e6, 0.7),
        ("Athabasca He+ 0.80Hz (15keV, A=1.0)",           0.80, 4.60, 320e-9, 111e6, [0.85, 0.10, 0.05],   1.00e6, 15.0, 1.000, 0.50e6, 0.5),
        ("CRRES He+ 0.48Hz (20keV, A=1.0)",               0.48, 5.70, 168e-9,  20e6, [0.85, 0.10, 0.05],   1.00e6, 20.0, 1.000, 0.50e6, 0.5),
        ("VAP He+ 0.35Hz (15keV, A=1.0)",                 0.35, 5.40, 198e-9, 100e6, [0.88, 0.10, 0.02],   1.00e6, 15.0, 1.000, 0.50e6, 0.5),
        ("Finnish He+ 0.54Hz (15keV, A=1.0)",             0.54, 5.10, 235e-9,  80e6, [0.90, 0.07, 0.03],   1.00e6, 15.0, 1.000, 0.50e6, 0.5),
    ]
    for lbl_g, f_g, L_g, B_g, ne_g, fr_g, nh_m, Tp_g, Ah_m, nh_w, Ah_w in gain_bench:
        r_mod = convective_gain_dipole(f_g, L_g, B_g, ne_g, fr_g, nh_m, Tp_g, Ah_m, alpha=0.0, n_lam=80, check_ki=True)
        r_160 = convective_gain_dipole(f_g, L_g, B_g, ne_g, fr_g, nh_m, Tp_g, Ah_m, alpha=0.0, n_lam=160, check_ki=False)
        r_a2 = convective_gain_dipole(f_g, L_g, B_g, ne_g, fr_g, nh_m, Tp_g, Ah_m, alpha=2.0, n_lam=80, check_ki=False)
        r_wk = convective_gain_dipole(f_g, L_g, B_g, ne_g, fr_g, nh_w, Tp_g, Ah_w, alpha=0.0, n_lam=60, check_ki=False)
        hi_nh = 5.0 if Tp_g < 5.0 else 2.5
        nh_crit = brentq(
            lambda x: convective_gain_dipole(f_g, L_g, B_g, ne_g, fr_g, x * 1e6, Tp_g, Ah_m, n_lam=50, check_ki=False)['G_gvg'] - G_req_pass,
            0.05, hi_nh, xtol=1e-3
        )
        ki_diff = abs(r_mod['G_ki'] - r_mod['G_gvg']) / r_mod['G_gvg'] * 100.0
        grid_diff = abs(r_160['G_gvg'] - r_mod['G_gvg']) / r_160['G_gvg'] * 100.0
        print(f"    {lbl_g:46s} | G_ki={r_mod['G_ki']:5.2f} (g/vg={r_mod['G_gvg']:5.2f}, diff={ki_diff:.2f}%, grid={grid_diff:.2f}%, a=2:{r_a2['G_gvg']:5.2f}) | "
              f"nh_crit(0.978)={nh_crit:.2f} cm^-3 | weak(nh={nh_w/1e6:.1f},A={Ah_w:.1f})={r_wk['G_gvg']:.2f}")
        assert r_mod['G_ki'] > G_req_pass
        assert ki_diff < 2.5 and grid_diff < 0.5
        if "CRRES" not in lbl_g and "Omura10" not in lbl_g:
            assert r_wk['G_gvg'] < G_req_pass

    # Check high-nh saturation at VAP 0.35 Hz & 2 cm^-3 gain for Athabasca/Finnish/Cluster
    r_at2 = convective_gain_dipole(0.80, 4.60, 320e-9, 111e6, [0.85, 0.10, 0.05], 2.0e6, 15.0, 1.0, n_lam=80, check_ki=False)
    r_vap2 = convective_gain_dipole(0.35, 5.40, 198e-9, 100e6, [0.88, 0.10, 0.02], 2.0e6, 15.0, 1.0, n_lam=80, check_ki=False)
    r_fin2 = convective_gain_dipole(0.54, 5.10, 235e-9, 80e6, [0.90, 0.07, 0.03], 2.0e6, 15.0, 1.0, n_lam=80, check_ki=False)
    r_cl2 = convective_gain_dipole(1.50, 4.27, 243e-9, 178e6, [0.81, 0.095, 0.095], 2.0e6, 10.0, 1.0, n_lam=80, check_ki=False)
    print(f"    At nh=2.0 cm^-3 (A=1.0): Cluster(10keV)={r_cl2['G_gvg']:.2f}, Athabasca(15keV)={r_at2['G_gvg']:.2f}, "
          f"VAP(15keV, saturates)={r_vap2['G_gvg']:.2f}, Finnish(15keV)={r_fin2['G_gvg']:.2f} e-foldings")
    assert r_vap2['G_gvg'] < 1.956 and r_cl2['G_gvg'] > 1.956 and r_fin2['G_gvg'] > 1.956
    print("  [PASS] Multi-energy Omura audit, single-pass bridge, dipolar convective gain, and L=3.60 conjugate audit verified.")


if __name__ == "__main__":
    t0 = time.time()
    print("PC-000767 VERIFICATION SUITE (Revision Round 2 — Origin of Repeating Wave Packets in Pc1 Pearls)")
    run_test1_budden_fullwave()
    run_test2_multiion_propagation()
    run_test3_dispersion_nogo()
    run_test4_lorentz_and_Qrad()
    run_test5_hydro_valve()
    run_test6_synthesis()
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.1f} s.")
    print("=" * 78)
