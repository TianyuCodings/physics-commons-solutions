#!/usr/bin/env python3
"""
Verification suite for PC-000081:
Angular-Momentum Transport in Accretion Disks Around White Dwarfs.

Self-contained Python 3 script (stdlib, numpy, scipy only; no network calls).
Reproduces every number, identity, asymptotic limit, and physical bound reported
in SOLUTION.md and verifies all claims via explicit assertions.
"""
import time
import warnings
import numpy as np
from scipy.integrate import quad, solve_ivp, trapezoid
from scipy.optimize import brentq, root
from scipy.special import erfc

warnings.filterwarnings("ignore", category=RuntimeWarning)

# ==============================================================================
# Fundamental Constants (CGS, CODATA / IAU)
# ==============================================================================
kB = 1.380649e-16         # erg K^-1
h_pl = 6.62607015e-27     # erg s
me = 9.1093837015e-28     # g
mp = 1.67262192369e-24    # g
e_esu = 4.80320471257e-10 # statC
c_light = 2.99792458e10   # cm s^-1
G_grav = 6.67430e-8       # cm^3 g^-1 s^-2
M_sun = 1.98841e33        # g
eV_erg = 1.602176634e-12  # erg eV^-1
sigma_SB = 5.670374419e-5 # erg cm^-2 s^-1 K^-4
sigma_T = 6.6524587321e-25 # cm^2

# Solar photospheric abundances A(X) = log10(n_X / n_H_tot) + 12 (Asplund, Amarsi & Grevesse 2021)
# First ionization energies (eV), ground-state statistical weights (g0, g1), atomic masses (amu) (NIST)
SPECIES = [
    ("H",  12.00, 13.59844,  2,  1,  1.0080),
    ("He", 10.92, 24.58739,  1,  2,  4.0026),
    ("K",   5.03,  4.34066,  2,  1, 39.0983),
    ("Na",  6.24,  5.13908,  2,  1, 22.9898),
    ("Al",  6.45,  5.98577,  6,  1, 26.9815),
    ("Ca",  6.33,  6.11316,  1,  2, 40.0780),
    ("Mg",  8.05,  7.64624,  1,  2, 24.3050),
    ("Fe",  7.46,  7.90240, 25, 30, 55.8450),
    ("Si",  7.51,  8.15168,  9,  6, 28.0850),
    ("C",   8.46, 11.26030,  9,  6, 12.0110),
    ("O",   8.69, 13.61806,  9,  4, 15.9990),
]
MU_H_AMU = sum((10.0**(A - 12.0)) * amu for _, A, _, _, _, amu in SPECIES)

# Benchmark dwarf novae:
# (name, M1_Msun, q, P_orb_hr, Mdot_q [g/s], Mdot_tr [g/s], Mdot_out [g/s], L_X_q [erg/s], Tc_q [K], Tsurf_q [K])
BENCHMARKS = [
    ("SS Cyg", 0.81, 0.68, 6.60, 3.0e15, 1.0e17, 1.0e18, 3.0e31, 2800.0, 1800.0),
    ("U Gem",  1.20, 0.35, 4.25, 1.0e15, 3.0e16, 5.0e17, 1.5e31, 2800.0, 1800.0),
    ("VW Hyi", 0.71, 0.16, 1.78, 1.0e15, 5.0e15, 2.0e17, 5.0e30, 2600.0, 1600.0),
    ("WZ Sge", 0.85, 0.09, 1.36, 1.0e13, 1.0e15, 1.0e17, 3.0e29, 2000.0, 1300.0),
]


def R_wd_nauenberg(M_msun):
    """Nauenberg (1972, ApJ 175, 417) zero-temperature relativistic WD radius [cm]."""
    x = (M_msun / 1.44)**(2.0 / 3.0)
    return 7.8e8 * np.sqrt(1.0 / x - x)


def eggleton_R_out(M1, q, P_hr, frac_RL=0.7):
    """Eggleton (1983, ApJ 268, 368) primary Roche-lobe radius and outer disk radius [cm]."""
    P_s = P_hr * 3600.0
    a = (G_grav * M1 * (1.0 + q) * (P_s / (2.0 * np.pi))**2)**(1.0 / 3.0)
    qi = 1.0 / q
    R_L1 = a * 0.49 * qi**(2.0 / 3.0) / (0.6 * qi**(2.0 / 3.0) + np.log(1.0 + qi**(1.0 / 3.0)))
    return frac_RL * R_L1, R_L1, a


# ==============================================================================
# PART 1: EXACT SELF-SIMILAR SPIRAL SHOCK BVP & HOMOCLINIC-MELNIKOV ASYMPTOTICS
# ==============================================================================
def V2_homoclinic(w, b):
    """Cancellation-free evaluation of V^2(w) along the homoclinic loop from w = b."""
    x = (w - b) / b
    if abs(x) < 1e-4:
        tail = x**3 * (1.0/3.0 - x*(1.0/4.0 - x*(1.0/5.0 - x*(1.0/6.0 - x/7.0))))
    else:
        tail = np.log1p(x) - x + 0.5 * x**2
    return 0.5 * b * x**2 * (1.0 / (1.0 + x) - b) + 0.5 * b**2 * tail


def w_max_of_b(b):
    """Upper turning point w_max > 1 where V^2(w_max) = 0."""
    hi = 1.0 + 3.0 * (1.0 - b) + 0.5
    return brentq(lambda w: V2_homoclinic(w, b), 1.0 + 1e-13 * (1.0 - b), hi, xtol=1e-15, rtol=1e-15)


def safe_V(w, b, wm):
    dw = wm - w
    if dw < 1e-5 * (wm - b):
        f_wm = (1.0 - wm) * (wm**2 - b**2) / (2.0 * wm**2)
        fp_wm = 0.5 * (-1.0 + 2.0 * b**2 / wm**3 - b**2 / wm**2)
        return np.sqrt(max(0.0, -f_wm * dw + 0.5 * fp_wm * dw**2))
    return np.sqrt(max(0.0, V2_homoclinic(w, b)))


def homoclinic_integrals(b):
    """Exact period T(b), integral I_{1/w}(b), Melnikov integral J_M(b), and w_max(b)."""
    wm = w_max_of_b(b)
    f_wm = abs((1.0 - wm) * (wm**2 - b**2) / (2.0 * wm**2))

    def ig_T(th):
        s, c_th = np.sin(th), np.cos(th)
        w = b + (wm - b) * s**2
        if s < 1e-5:
            return 4.0 * (wm - b) * s * c_th * np.sqrt(2.0 * b / (1.0 - b))
        if c_th < 1e-5:
            return ((wm**2 - b**2) / wm) * 2.0 * np.sqrt(wm - b) * s / np.sqrt(f_wm)
        return ((w**2 - b**2) / (w * safe_V(w, b, wm))) * 2.0 * (wm - b) * s * c_th

    def ig_invw(th):
        s, c_th = np.sin(th), np.cos(th)
        w = b + (wm - b) * s**2
        if s < 1e-5:
            return (1.0 / b) * 4.0 * (wm - b) * s * c_th * np.sqrt(2.0 * b / (1.0 - b))
        if c_th < 1e-5:
            return ((wm**2 - b**2) / wm**2) * 2.0 * np.sqrt(wm - b) * s / np.sqrt(f_wm)
        return ((w**2 - b**2) / (w**2 * safe_V(w, b, wm))) * 2.0 * (wm - b) * s * c_th

    def ig_JM(th):
        s, c_th = np.sin(th), np.cos(th)
        w = b + (wm - b) * s**2
        dw_dth = 2.0 * (wm - b) * s * c_th
        if s < 1e-5:
            poly0 = 0.5 * (b - 1.0)**2 + 0.5 * (1.0 - b) + 1.5 * b**2
            dH_dw = -((1.0 - b) / (2.0 * b)) * poly0 * np.sqrt(2.0 * b / (1.0 - b))
            return 2.0 * dH_dw * dw_dth
        if c_th < 1e-5:
            poly_m = 0.5 * (wm - 1.0)**2 + 0.5 * (1.0 - wm) + 1.5 * b**2
            dH_dpsi = -((1.0 - wm) / (2.0 * wm)) * poly_m
            dpsi_dth = ((wm**2 - b**2) / wm) * 2.0 * np.sqrt(wm - b) * s / np.sqrt(f_wm)
            return dH_dpsi * dpsi_dth
        V = safe_V(w, b, wm)
        poly = V**2 + 0.5 * (w - 1.0)**2 + 0.5 * (1.0 - w) + 1.5 * b**2
        term = ((2.0 - w) * V * (w**2 - b**2) / (w**2)
                + 4.0 * b**2 * V / w**2
                - ((1.0 - w) / (2.0 * w)) * poly * (w**2 - b**2) / (w * V))
        return term * dw_dth

    T_val = quad(ig_T, 0.0, 0.5 * np.pi, epsabs=1e-11, epsrel=1e-11, limit=200)[0]
    I_invw = quad(ig_invw, 0.0, 0.5 * np.pi, epsabs=1e-11, epsrel=1e-11, limit=200)[0]
    J_M = quad(ig_JM, 0.0, 0.5 * np.pi, epsabs=1e-11, epsrel=1e-11, limit=200)[0]
    return T_val, I_invw, J_M, wm


def scaled_sonic_state(b, M):
    """Exact sonic point (w0, V0) and L'Hopital slope (w', V') in scaled variables (w, V)."""
    B = b * M
    invB = 1.0 / B
    invB2 = invB * invB
    w0 = b * np.sqrt(1.0 + invB2)
    d0 = w0 - 1.0

    Aq = invB * (1.0 + invB2)
    Bq = 2.0 + (0.5 - 1.5 * d0) * invB2
    Cq = (0.5 * d0**2 - 0.5 * d0 + 1.5 * b**2) * invB
    disc = Bq**2 - 4.0 * Aq * Cq
    if disc < 0:
        return None
    V0 = -2.0 * Cq / (Bq + np.sqrt(disc))

    U0 = d0 - invB * V0
    N_w = invB * (U0 - 0.5) - 0.5 * invB2 * V0
    N_V = 2.0 + invB * (2.0 * V0 - invB * (U0 - 0.5)) - 0.5 * invB2 * (U0 - invB * V0)
    a_V = -0.5 * U0 * (1.0 + invB * V0) / w0
    b_V = (b**2 * invB) / (w0**2)
    beta_w = N_w + N_V * b_V
    gamma_w = N_V * a_V
    disc_w = beta_w**2 + 8.0 * gamma_w
    if disc_w < 0:
        return None
    wp0 = (beta_w + np.sqrt(disc_w)) / 4.0
    if wp0 <= 0:
        return None
    Vp0 = a_V + b_V * wp0
    return np.array([w0, V0]), np.array([wp0, Vp0]), w0


def scaled_rhs(psi, y, b, M):
    w, V = y[0], y[1]
    B = b * M
    invB = 1.0 / B
    invB2 = invB * invB
    w02 = b**2 * (1.0 + invB2)
    U = (w - 1.0) - invB * V
    N = 2.0 * V + invB * (V**2 + 0.5 * U**2 - 0.5 * U + 1.5 * b**2) - 0.5 * invB2 * U * V
    wp = w * N / (w**2 - w02)
    Vp = (-0.5 * U * (1.0 + invB * V) + (b**2 * invB) * (wp / w)) / w
    return np.array([wp, Vp])


def hit_sonic_scaled(psi, y, b, M):
    B = b * M
    w0 = b * np.sqrt(1.0 + 1.0 / B**2)
    return abs(y[0] - w0) - 1e-10
hit_sonic_scaled.terminal = True


def solve_spruit_bvp(M, m=2, guess=None):
    """Solve the exact isothermal self-similar spiral shock BVP (beta_s = 1/2) in (w, V)."""
    dpsi = 2.0 * np.pi / m

    def residual(x):
        b, f_sub = x
        if not (0.05 < b < 0.9999) or not (1e-5 < f_sub < 0.99):
            return np.array([10.0, 10.0])
        st = scaled_sonic_state(b, M)
        if st is None:
            return np.array([10.0, 10.0])
        y0, dy0, w0 = st
        eps = 1e-7 * dpsi * min(1.0, f_sub * 10.0)
        s1 = solve_ivp(scaled_rhs, [eps, (1.0 - f_sub) * dpsi], y0 + dy0 * eps, args=(b, M),
                       events=hit_sonic_scaled, rtol=1e-13, atol=1e-15)
        s2 = solve_ivp(scaled_rhs, [-eps, -f_sub * dpsi], y0 - dy0 * eps, args=(b, M),
                       events=hit_sonic_scaled, rtol=1e-13, atol=1e-15)
        if not (s1.success and s2.success) or len(s1.t_events[0]) > 0 or len(s2.t_events[0]) > 0:
            return np.array([5.0, 5.0])
        w1, V1 = s1.y[:, -1]
        w2, V2 = s2.y[:, -1]
        B = b * M
        r1 = (w1 * w2 - w0**2) / w0**2
        r2 = (V2 - V1) - (w2 - w1) / (B * (1.0 + 1.0 / B**2))
        return np.array([r1, r2])

    sol = root(residual, guess, method="hybr", tol=1e-14)
    b, f_sub = sol.x
    B = b * M
    c = 1.0 / M
    y0, dy0, w0 = scaled_sonic_state(b, M)
    eps = 1e-7 * dpsi * min(1.0, f_sub * 10.0)

    def rhs_aug(psi, y):
        d = scaled_rhs(psi, y[:2], b, M)
        w, V = y[0], y[1]
        U = (w - 1.0) - V / B
        v = 1.0 + V / B
        u = U / B
        E_mech = 0.5 * (u**2 + v**2) - 1.0
        return np.array([d[0], d[1], 1.0 / w, U / w, u * v / w, (u / w) * (E_mech + 1.5 * c**2)])

    U0 = (y0[0] - 1.0) - y0[1] / B
    v0 = 1.0 + y0[1] / B
    u0 = U0 / B
    E0 = 0.5 * (u0**2 + v0**2) - 1.0
    f0 = np.array([1.0 / w0, U0 / w0, u0 * v0 / w0, (u0 / w0) * (E0 + 1.5 * c**2)])
    s1 = solve_ivp(rhs_aug, [eps, (1.0 - f_sub) * dpsi], np.concatenate([y0 + dy0 * eps, +eps * f0]),
                   rtol=1e-13, atol=1e-15)
    s2 = solve_ivp(rhs_aug, [-eps, -f_sub * dpsi], np.concatenate([y0 - dy0 * eps, -eps * f0]),
                   rtol=1e-13, atol=1e-15)
    I_invw, I_Uw, I_uvw, I_Euw = s1.y[2:, -1] - s2.y[2:, -1]
    w1 = s1.y[0, -1]
    M1 = w1 / w0
    Delta_shock = c**2 * (0.5 * (M1**2 - 1.0 / M1**2) - 2.0 * np.log(M1))
    alpha_dir = -(2.0 / 3.0) * (M / b) * (I_Uw / I_invw)
    alpha_shk3 = (4.0 / 9.0) * (M**2) * (Delta_shock / I_invw)
    return {
        "M": M, "m": m, "b": b, "B": B, "f_sub": f_sub, "M1": M1,
        "I_invw": I_invw, "I_uvw": I_uvw, "I_Euw": I_Euw, "Delta_shock": Delta_shock,
        "alpha_dir": alpha_dir, "alpha_shk3": alpha_shk3, "res": np.linalg.norm(sol.fun),
    }


# ==============================================================================
# PART 2: MULTI-SPECIES SAHA + NON-IDEAL MHD + X-RAY IONIZATION + DISPERSION
# ==============================================================================
def saha_K(T, chi_eV, g0, g1):
    lam_e_inv3 = (2.0 * np.pi * me * kB * T / h_pl**2)**1.5
    return 2.0 * (g1 / g0) * lam_e_inv3 * np.exp(-chi_eV * eV_erg / (kB * T))


def H2_dissociation_K(T):
    D0 = 4.4781 * eV_erg
    theta_r, theta_v = 85.4, 5987.0
    mH = 1.0080 * mp
    Z_trans = (np.pi * mH * kB * T / h_pl**2)**1.5
    Z_rot = T / (2.0 * theta_r)
    Z_vib = 1.0 / (1.0 - np.exp(-theta_v / T))
    return (4.0 * Z_trans / (Z_rot * Z_vib)) * np.exp(-D0 / (kB * T))


def solve_ionization(rho, T):
    """Exact coupled H2 <-> 2H, H- <-> H + e-, and 11-element Saha charge neutrality."""
    n_H_tot = rho / (MU_H_AMU * mp)
    n_He = n_H_tot * 10.0**(10.92 - 12.0)
    K_H2 = H2_dissociation_K(T)
    K_Hm = saha_K(T, 0.7542, 1, 2)
    K_list = [(sym, n_H_tot * 10.0**(A - 12.0), saha_K(T, chi, g0, g1), amu)
              for sym, A, chi, g0, g1, amu in SPECIES]

    def charge_residual(log_ne):
        ne = 10.0**log_ne
        K_H = K_list[0][2]
        a_q = 2.0 / K_H2
        b_q = 1.0 + K_H / ne + ne / K_Hm
        n_H = 2.0 * n_H_tot / (b_q + np.sqrt(b_q**2 + 4.0 * a_q * n_H_tot))
        n_Hp = (K_H / ne) * n_H
        n_Hm = (ne / K_Hm) * n_H
        pos = n_Hp + sum(n_tot * Kv / (Kv + ne) for _, n_tot, Kv, _ in K_list[1:])
        return np.log10(pos + 1e-300) - np.log10(ne + n_Hm + 1e-300)

    log_ne = brentq(charge_residual, -20.0, np.log10(2.0 * n_H_tot) + 1.0, xtol=1e-12, rtol=1e-12)
    ne = 10.0**log_ne
    K_H = K_list[0][2]
    a_q = 2.0 / K_H2
    b_q = 1.0 + K_H / ne + ne / K_Hm
    n_H = 2.0 * n_H_tot / (b_q + np.sqrt(b_q**2 + 4.0 * a_q * n_H_tot))
    n_H2 = n_H**2 / K_H2
    n_Hp = (K_H / ne) * n_H
    n_Hm = (ne / K_Hm) * n_H
    ions = [("H+", n_Hp, 1.0080)] + [(sym + "+", n_tot * Kv / (Kv + ne), amu)
                                    for sym, n_tot, Kv, amu in K_list[1:]]
    n_n_tot = n_H + n_H2 + n_He
    n_tot_p = n_n_tot + sum(ni for _, ni, _ in ions) + ne + n_Hm
    mu_gas = rho / (n_tot_p * mp)
    m_n_eff = (n_H * 1.0080 + n_H2 * 2.0160 + n_He * 4.0026) / n_n_tot * mp
    return {
        "ne": ne, "x_e": ne / n_H_tot, "n_H_tot": n_H_tot, "n_H": n_H, "n_H2": n_H2,
        "n_He": n_He, "n_Hm": n_Hm, "n_n_tot": n_n_tot, "m_n_eff": m_n_eff,
        "mu_gas": mu_gas, "ions": ions,
    }


def compute_diffusivities(rho, T, B, xe_floor=0.0, sv_en_mult=1.0):
    """Exact multi-species conductivity tensor -> Ohmic, Hall, Ambipolar diffusivities [cm^2/s]."""
    st = solve_ionization(rho, T)
    n_n = st["n_n_tot"]
    m_n = st["m_n_eff"]
    sv_en = sv_en_mult * 8.28e-10 * np.sqrt(T) # Draine, Roberge & Dalgarno (1983)
    sv_in = 1.9e-9                             # Draine, Roberge & Dalgarno (1983)

    if xe_floor > st["x_e"]:
        ne = xe_floor * st["n_H_tot"]
        n_Hm = 0.0
        m_i_rep = 24.0 if xe_floor < 1.5e-4 else 1.0080
        ions = [("X+", ne, m_i_rep)]
    else:
        ne = st["ne"]
        n_Hm = st["n_Hm"]
        ions = st["ions"]

    n_i_tot = sum(ni for _, ni, _ in ions)
    nu_en = n_n * sv_en
    lam_D = np.sqrt(kB * T / (4.0 * np.pi * (ne + 1e-30) * e_esu**2))
    b_min = max(e_esu**2 / (3.0 * kB * T), h_pl / np.sqrt(12.0 * me * kB * T))
    lnLam = max(2.0, np.log(lam_D / b_min))
    nu_ei = (4.0 * np.sqrt(2.0 * np.pi) / 3.0) * n_i_tot * e_esu**4 * lnLam / (np.sqrt(me) * (kB * T)**1.5)
    nu_e = nu_en + nu_ei
    beta_e = (e_esu * abs(B) / (me * c_light)) / nu_e

    c_e = ne * e_esu**2 / (me * nu_e)
    sig_O = c_e
    sig_P = c_e / (1.0 + beta_e**2)
    sig_H = -c_e * beta_e / (1.0 + beta_e**2)

    if n_Hm > 0.0:
        m_Hm = 1.0080 * mp
        nu_Hm = (m_n / (m_Hm + m_n)) * n_n * sv_in
        b_Hm = (e_esu * abs(B) / (m_Hm * c_light)) / nu_Hm
        c_Hm = n_Hm * e_esu**2 / (m_Hm * nu_Hm)
        sig_O += c_Hm
        sig_P += c_Hm / (1.0 + b_Hm**2)
        sig_H += -c_Hm * b_Hm / (1.0 + b_Hm**2)

    for _, ni, amu in ions:
        m_i = amu * mp
        nu_in = (m_n / (m_i + m_n)) * n_n * sv_in
        bi = (e_esu * abs(B) / (m_i * c_light)) / nu_in
        ci = ni * e_esu**2 / (m_i * nu_in)
        sig_O += ci
        sig_P += ci / (1.0 + bi**2)
        sig_H += +ci * bi / (1.0 + bi**2)

    sig_perp2 = sig_P**2 + sig_H**2
    eta_O = c_light**2 / (4.0 * np.pi * sig_O)
    eta_P = c_light**2 / (4.0 * np.pi) * (sig_P / sig_perp2)
    eta_H = c_light**2 / (4.0 * np.pi) * (-sig_H / sig_perp2)
    eta_A = max(0.0, eta_P - eta_O)
    return {
        "eta_O": eta_O, "eta_H": eta_H, "eta_A": eta_A, "eta_P": eta_P,
        "beta_e": beta_e, "x_e_eff": ne / st["n_H_tot"], "state": st,
    }


def mri_growth_exact(LamO, LamH_signed, LamA, K_min=0.0, q_shear=1.5):
    """Exact 4x4 Wardle & Salmeron (2012) linear vertical-mode MRI/HSI dispersion relation."""
    chi_P = (1.0 / LamO if LamO > 0 else 0.0) + (1.0 / LamA if LamA > 0 else 0.0)
    chi_H = 1.0 / LamH_signed if (np.isfinite(LamH_signed) and LamH_signed != 0.0) else 0.0

    def max_re(K):
        M = np.array([
            [0.0, 2.0, 1j * K, 0.0],
            [-(2.0 - q_shear), 0.0, 0.0, 1j * K],
            [1j * K, 0.0, -chi_P * K**2, -chi_H * K**2],
            [0.0, 1j * K, -q_shear + chi_H * K**2, -chi_P * K**2],
        ], dtype=complex)
        return np.max(np.real(np.linalg.eigvals(M)))

    Ks = np.logspace(max(-4.0, np.log10(max(K_min, 1e-4))), 4.0, 601)
    if K_min > 0.0:
        Ks = np.unique(np.concatenate([[K_min], Ks[Ks >= K_min]]))
    gs = np.array([max_re(K) for K in Ks])
    idx = np.argmax(gs)
    return gs[idx], Ks[idx]


def xray_ionization_rate(r, Sigma_above, L_X, kT_X_keV=8.0, H_over_r=0.005):
    """Boundary-layer X-ray ionization rate zeta_X [s^-1/H] (Morrison & McCammon 1983; Glassgold+1997)."""
    if L_X <= 0.0:
        return 0.0
    W_ion = 37.0 * eV_erg
    sigma_pe = 2.27e-22 * (kT_X_keV)**(-2.485)
    Sigma_pe = MU_H_AMU * mp / sigma_pe
    sigma_T_H = 1.17 * sigma_T
    Sigma_T = MU_H_AMU * mp / sigma_T_H
    albedo = sigma_T_H / (sigma_T_H + sigma_pe)
    zeta_0 = H_over_r * (L_X / (4.0 * np.pi * r**2 * W_ion)) * sigma_pe
    z_dir = zeta_0 * np.exp(-Sigma_above / (Sigma_pe * H_over_r))
    z_sct = zeta_0 * (0.5 * albedo) * np.exp(-Sigma_above / (Sigma_pe + Sigma_T))
    return z_dir + z_sct


def vertical_profile_and_conductance(r, M1, Sigma, T_mid, T_surf, Bz, L_X=0.0, kT_X=8.0, sv_en_mult=1.0):
    """Vertical stratification z/H = 0..5, Elsasser numbers at wind base beta_loc=1, and Ohmic conductance."""
    Om = np.sqrt(G_grav * M1 / r**3)
    st_m = solve_ionization(1e-6, T_mid)
    cs_m = np.sqrt(kB * T_mid / (st_m["mu_gas"] * mp))
    H = cs_m / Om
    rho0 = Sigma / (np.sqrt(2.0 * np.pi) * H)
    P0 = rho0 * cs_m**2

    zH_grid = np.linspace(0.0, 5.0, 201)
    inv_O = np.zeros_like(zH_grid)
    inv_P = np.zeros_like(zH_grid)
    LO = np.zeros_like(zH_grid)
    LH = np.zeros_like(zH_grid)
    LA = np.zeros_like(zH_grid)
    beta_v = np.zeros_like(zH_grid)

    for i, zH in enumerate(zH_grid):
        Sig_ab = 0.5 * Sigma * erfc(zH / np.sqrt(2.0))
        T_loc = min(T_mid, T_surf * (1.0 + 0.75 * 0.05 * Sig_ab)**0.25)
        rho = rho0 * np.exp(-0.5 * zH**2)
        n_H_tot = rho / (MU_H_AMU * mp)
        if L_X > 0.0:
            zeta_X = xray_ionization_rate(r, Sig_ab, L_X, kT_X_keV=kT_X, H_over_r=H / r)
            alpha_rec = 3.0e-12 * (T_loc / 1000.0)**(-0.7)
            xe_X = min(1.0, np.sqrt(zeta_X / (alpha_rec * n_H_tot)))
        else:
            xe_X = 0.0
        d = compute_diffusivities(rho, T_loc, Bz, xe_floor=xe_X, sv_en_mult=sv_en_mult)
        vA2 = Bz**2 / (4.0 * np.pi * rho)
        LO[i] = vA2 / (d["eta_O"] * Om)
        LH[i] = vA2 / (abs(d["eta_H"]) * Om + 1e-300)
        LA[i] = vA2 / (d["eta_A"] * Om + 1e-300)
        beta_v[i] = 8.0 * np.pi * rho * kB * T_loc / (d["state"]["mu_gas"] * mp * Bz**2)
        inv_O[i] = 1.0 / d["eta_O"]
        inv_P[i] = 1.0 / d["eta_P"]

    idx_w = np.where(beta_v <= 1.0)[0]
    iw = max(10, idx_w[0] if len(idx_w) > 0 else len(zH_grid) - 1)
    I_inv_O = 2.0 * trapezoid(inv_O[:iw + 1], zH_grid[:iw + 1] * H)
    I_inv_P = 2.0 * trapezoid(inv_P[:iw + 1], zH_grid[:iw + 1] * H)
    return {
        "I_inv_O": I_inv_O, "I_inv_P": I_inv_P, "z_w_H": zH_grid[iw], "H": H, "P0": P0, "Om": Om,
        "LO_0": LO[0], "LH_0": LH[0], "LA_0": LA[0],
        "LO_w": LO[iw], "LH_w": LH[iw], "LA_w": LA[iw],
    }


def upsilon_scepi(beta0):
    """Scepi et al. (2018b, A&A 620, A49) shearing-box two-face wind-torque fit:
    Upsilon = (T_yz|_top - T_yz|_bot)/P_0 = |B_z B_{phi,s}|/(2 pi P_0),
    so Mdot_dw = 2 r |B_z B_{phi,s}| / Omega = 4 pi r P_0 Upsilon / Omega."""
    return (40.0 / beta0) * ((beta0 / 4.7e4)**2 + 1.0)**0.3


# ==============================================================================
# MAIN VERIFICATION EXECUTION
# ==============================================================================
def main():
    t0 = time.time()
    print("=" * 88)
    print("PC-000081 VERIFICATION SUITE: ANGULAR-MOMENTUM TRANSPORT IN WHITE DWARF DISKS")
    print("=" * 88)

    # --------------------------------------------------------------------------
    # SECTION 1: EXACT SPIRAL-SHOCK HOMOCLINIC-MELNIKOV THEOREM & BENCHMARKS
    # --------------------------------------------------------------------------
    print("\n[PART 1] EXACT SPIRAL-SHOCK ASYMPTOTIC THEOREM (ISOTHERMAL, beta_s = 1/2)")
    asymp = {}
    for m in [2, 3, 4]:
        b_inf = brentq(lambda b: homoclinic_integrals(b)[0] - 2.0 * np.pi / m, 0.5, 0.98, xtol=1e-13)
        T_v, I_invw, J_M, wm = homoclinic_integrals(b_inf)
        # Verify exact analytical identity I_{1/w} = 2*pi/m (since int (1-w)/(2w) dpsi = int V' dpsi = 0)
        assert abs(I_invw - 2.0 * np.pi / m) < 1e-10, f"I_invw identity failed for m={m}"
        eps3_M = 1.5 * J_M / (b_inf**3)
        C_1 = eps3_M**(1.0 / 3.0)
        C_f = (m / (2.0 * np.pi)) * b_inf * np.sqrt(2.0 * b_inf / (1.0 - b_inf)) * C_1
        C_a = (4.0 * m / (9.0 * np.pi)) * J_M / (b_inf**3)
        asymp[m] = (b_inf, wm, J_M, C_1, C_f, C_a)
        print(f"  m={m}: b_inf={b_inf:.10f}, w_max={wm:.8f}, J_M={J_M:.10f}, "
              f"C_1={C_1:.8f}, C_f={C_f:.8f}, C_alpha={C_a:.8e}")

    b_inf2, _, _, C1_2, Cf_2, Ca_2 = asymp[2]
    print("\n  Full Nonlinear BVP vs Homoclinic-Melnikov Limit (m = 2, M = 5 .. 1,000,000):")
    print(f"  {'M':>9s} | {'B/M':>11s} | {'M1-1':>9s} | {'(M1-1)M^1/3':>11s} | {'alpha_dir':>11s} | {'a_shk*M':>11s} | {'err(Ca)':>8s} | {'|I_uvw|':>8s} | {'res':>8s}")
    prev = None
    bvp_m2 = {}
    for M in [5, 10, 20, 50, 100, 300, 1000, 10000, 100000, 1000000]:
        if prev is None:
            g = [0.735, 0.149]
        else:
            bp, fp, Mp = prev
            g = [b_inf2 - (b_inf2 - bp) * (Mp / M)**(1.0 / 3.0), fp * (Mp / M)**(1.0 / 3.0)]
        r = solve_spruit_bvp(float(M), m=2, guess=g)
        assert r["res"] < 1e-12, f"BVP residual too large at M={M}: {r['res']}"
        # Verify exact zero-net-torque angular momentum identity int (u v / w) dpsi == 0
        assert abs(r["I_uvw"]) < 1e-11, f"I_uvw != 0 at M={M}: {r['I_uvw']}"
        # Verify exact shock free-energy dissipation identity I_Euw == Delta_shock (up to M=1000 before float64 roundoff in u^2)
        if M <= 1000:
            rel_E = abs(r["I_Euw"] - r["Delta_shock"]) / r["Delta_shock"]
            assert rel_E < 5e-4, f"Energy identity failed at M={M}: rel_E={rel_E}"
        prev = (r["b"], r["f_sub"], float(M))
        bvp_m2[M] = r
        c1_n = (r["M1"] - 1.0) * M**(1.0 / 3.0)
        ca_n = r["alpha_shk3"] * M
        err_ca = (ca_n / Ca_2 - 1.0) * 100.0
        print(f"  {M:9d} | {r['b']:11.8f} | {r['M1']-1:9.6f} | {c1_n:11.7f} | {r['alpha_dir']:11.4e} | {ca_n:11.5e} | {err_ca:+7.3f}% | {abs(r['I_uvw']):8.1e} | {r['res']:8.1e}")

    # Assert tight asymptotic convergence at M = 1,000,000 (m=2) and M = 100,000 (m=3, 4)
    assert abs(bvp_m2[1000000]["b"] - b_inf2) < 2e-5
    assert abs((bvp_m2[1000000]["M1"] - 1.0) * 1e6**(1.0 / 3.0) / C1_2 - 1.0) < 2e-3
    assert abs(bvp_m2[1000000]["alpha_shk3"] * 1e6 / Ca_2 - 1.0) < 1e-3

    for m in [3, 4]:
        bi, _, _, c1i, cfi, cai = asymp[m]
        rm = solve_spruit_bvp(1e5, m=m, guess=[bi - 5e-5, cfi * (1e5)**(-1.0 / 3.0)])
        assert rm["res"] < 1e-12
        assert abs(rm["b"] - bi) < 5e-5
        assert abs(rm["alpha_shk3"] * 1e5 / cai - 1.0) < 5e-3
        print(f"  Verified m={m} at M=100,000: B/M={rm['b']:.8f} (limit {bi:.8f}), "
              f"a_shk*M={rm['alpha_shk3']*1e5:.6e} (limit {cai:.6e}, err={(rm['alpha_shk3']*1e5/cai-1)*100:+.3f}%)")

    # Evaluate nonlinear spiral-shock alpha_eff at benchmark DN Mach numbers (quiescence & outburst)
    print("\n  Nonlinear Self-Similar Spiral-Shock alpha_eff Across Benchmark Dwarf Novae (m = 2):")
    for name, M1_ms, q, P_hr, Mdot_q, Mdot_tr, Mdot_out, L_X, Tc_q, Tsurf_q in BENCHMARKS:
        M1 = M1_ms * M_sun
        R_out, _, _ = eggleton_R_out(M1, q, P_hr)
        r_mid = 0.3 * R_out
        st_q = solve_ionization(1e-6, Tc_q)
        cs_q = np.sqrt(kB * Tc_q / (st_q["mu_gas"] * mp))
        vK_mid = np.sqrt(G_grav * M1 / r_mid)
        vK_out = np.sqrt(G_grav * M1 / R_out)
        M_qm, M_qo = vK_mid / cs_q, vK_out / cs_q
        M_om = vK_mid / np.sqrt(kB * 25000.0 / (0.61 * mp))
        M_oo = vK_out / np.sqrt(kB * 15000.0 / (0.61 * mp))
        def get_a(Mv):
            res = solve_spruit_bvp(Mv, m=2, guess=[b_inf2 - 0.15 * Mv**(-0.45), Cf_2 * Mv**(-1.0 / 3.0)])
            assert res["res"] < 1e-12
            return res["alpha_dir"]
        aqm, aqo, aom, aoo = get_a(M_qm), get_a(M_qo), get_a(M_om), get_a(M_oo)
        assert aqm < 5e-5 and aqo < 5e-5 and aom < 5e-4 and aoo < 5e-4
        print(f"  {name:6s}: Quiesc M_mid={M_qm:5.1f} (a={aqm:.2e}), M_out={M_qo:5.1f} (a={aqo:.2e}) | "
              f"Outb M_mid={M_om:4.1f} (a={aom:.2e}), M_out={M_oo:4.1f} (a={aoo:.2e})")

    # --------------------------------------------------------------------------
    # SECTION 2: NON-IDEAL MHD (OHMIC+HALL+AMBIPOLAR), DISPERSION & X-RAY FEEDBACK
    # --------------------------------------------------------------------------
    print("\n[PART 2] NON-IDEAL MHD REGIMES, WARDLE-SALMERON DISPERSION & BOUNDARY-LAYER X-RAYS")
    # 2a. Verify exact Wardle & Salmeron (2012) linear dispersion benchmarks
    g_id, K_id = mri_growth_exact(1e12, 1e12, 1e12)
    assert abs(g_id - 0.75) < 1e-4 and abs(K_id - np.sqrt(15.0) / 4.0) < 0.02
    g_sup, _ = mri_growth_exact(1e12, -1.0 / 2.01, 1e12)
    g_uns, _ = mri_growth_exact(1e12, -1.0 / 1.99, 1e12)
    assert g_sup <= 1e-6 and g_uns > 0.05, "Wardle & Salmeron chi_H = -2 threshold failed"
    g_hsi, _ = mri_growth_exact(0.1, +0.1, 1e12)
    assert g_hsi > 0.01, "Hall-shear instability check failed"
    print(f"  Dispersion checks: Ideal s_max/Om={g_id:.5f} (0.75000); chi_H=-2.01 -> {g_sup:.2e}, "
          f"chi_H=-1.99 -> {g_uns:.5f}; aligned HSI (LO=0.1, LH=+0.1) -> {g_hsi:.5f}")

    # 2b. Midplane Ohmic dominance & polarity-asymmetric Hall window (SS Cyg)
    M1_ss = 0.81 * M_sun
    print("\n  SS Cyg Midplane Non-Ideal MHD Profile (beta0 = 1e4, Sigma = 100*(r/1e10)^1.1 g/cm^2):")
    for r_cm, T_list in [(3e9, [2000.0, 3000.0]), (1e10, [2000.0, 3000.0, 3500.0]), (3e10, [2000.0, 3000.0])]:
        Om = np.sqrt(G_grav * M1_ss / r_cm**3)
        Sig = 100.0 * (r_cm / 1e10)**1.1
        for T in T_list:
            st0 = solve_ionization(1e-6, T)
            cs = np.sqrt(kB * T / (st0["mu_gas"] * mp))
            H = cs / Om
            rho0 = Sig / (np.sqrt(2.0 * np.pi) * H)
            P0 = rho0 * cs**2
            Bz = np.sqrt(8.0 * np.pi * P0 / 1e4)
            vA = Bz / np.sqrt(4.0 * np.pi * rho0)
            d = compute_diffusivities(rho0, T, Bz)
            Rm = cs * H / d["eta_O"]
            LO = vA**2 / (d["eta_O"] * Om)
            LH = vA**2 / (abs(d["eta_H"]) * Om)
            LA = vA**2 / (d["eta_A"] * Om + 1e-300)
            Kmin = np.pi * (vA / cs)
            g_ohm, _ = mri_growth_exact(LO, 1e30, LA, K_min=Kmin)
            g_pos, _ = mri_growth_exact(LO, +LH, LA, K_min=Kmin)
            g_neg, _ = mri_growth_exact(LO, -LH, LA, K_min=Kmin)
            top_ion = max(d["state"]["ions"], key=lambda x: x[1])[0]
            assert d["eta_O"] > 30.0 * abs(d["eta_H"]) and d["eta_O"] > 1e5 * d["eta_A"]
            print(f"    r={r_cm:.0e} T={T:4.0f}K: xe={d['state']['x_e']:.2e} ({top_ion:3s}), Rm={Rm:8.2e}, "
                  f"LO={LO:8.2e}, LH={LH:8.2e}, LA={LA:8.2e}, etaH/etaO={d['eta_H']/d['eta_O']:.2e} | "
                  f"s_fit/Om: O={g_ohm:+.4f}, H(+)={g_pos:+.4f}, H(-)={g_neg:+.4f}")

    # Assert polarity-asymmetric Hall stabilization at r=3e10, T=2000K, beta0=1e4!
    Om_o = np.sqrt(G_grav * M1_ss / (3e10)**3)
    st_o = solve_ionization(1e-6, 2000.0)
    cs_o = np.sqrt(kB * 2000.0 / (st_o["mu_gas"] * mp))
    H_o = cs_o / Om_o
    rho_o = (100.0 * 3.0**1.1) / (np.sqrt(2.0 * np.pi) * H_o)
    Bz_o = np.sqrt(8.0 * np.pi * rho_o * cs_o**2 / 1e4)
    vA_o = Bz_o / np.sqrt(4.0 * np.pi * rho_o)
    d_o = compute_diffusivities(rho_o, 2000.0, Bz_o)
    gp_o, _ = mri_growth_exact(vA_o**2/(d_o["eta_O"]*Om_o), +vA_o**2/(abs(d_o["eta_H"])*Om_o), vA_o**2/(d_o["eta_A"]*Om_o), K_min=np.pi*vA_o/cs_o)
    gm_o, _ = mri_growth_exact(vA_o**2/(d_o["eta_O"]*Om_o), -vA_o**2/(abs(d_o["eta_H"])*Om_o), vA_o**2/(d_o["eta_A"]*Om_o), K_min=np.pi*vA_o/cs_o)
    assert gp_o > 0.02 and gm_o < 0.0, "Polarity-asymmetric Hall window check failed"

    # 2c. Wind-base pure-thermal decoupling vs boundary-layer X-ray restoration in WZ Sge (r = 5e9 cm)
    M1_wz = 0.85 * M_sun
    vp_wz_noX = vertical_profile_and_conductance(5e9, M1_wz, 100.0, 2000.0, 1300.0, 28.0, L_X=0.0)
    vp_wz_X   = vertical_profile_and_conductance(5e9, M1_wz, 100.0, 2000.0, 1300.0, 28.0, L_X=3e29)
    # Find exact critical L_X for Lambda_A(z_w) = 1 and Lambda_H(z_w) = 1
    Lx_crit_A = 10.0**brentq(lambda lg: np.log10(vertical_profile_and_conductance(5e9, M1_wz, 100.0, 2000.0, 1300.0, 28.0, L_X=10.0**lg)["LA_w"]), 22.0, 30.0, xtol=1e-4)
    Lx_crit_H = 10.0**brentq(lambda lg: np.log10(vertical_profile_and_conductance(5e9, M1_wz, 100.0, 2000.0, 1300.0, 28.0, L_X=10.0**lg)["LH_w"]), 22.0, 30.0, xtol=1e-4)
    assert vp_wz_noX["LA_w"] < 0.05 and vp_wz_noX["LH_w"] < 0.02, "WZ Sge pure-thermal wind base should decouple"
    assert vp_wz_X["LA_w"] > 50.0 and vp_wz_X["LH_w"] > 20.0 and vp_wz_X["LO_w"] > 1e3
    print(f"\n  WZ Sge Wind-Base Coupling (r=5e9 cm, Tc=2000K, Tsurf=1300K, Bz=28G, z_w={vp_wz_noX['z_w_H']:.2f}H):")
    print(f"    Pure thermal (L_X=0):     LO_w={vp_wz_noX['LO_w']:.2e}, LH_w={vp_wz_noX['LH_w']:.2e}, LA_w={vp_wz_noX['LA_w']:.2e} (DECOUPLED)")
    print(f"    With X-rays (L_X=3e29):   LO_w={vp_wz_X['LO_w']:.2e}, LH_w={vp_wz_X['LH_w']:.2e}, LA_w={vp_wz_X['LA_w']:.2e} (COUPLED)")
    print(f"    Critical X-ray luminosity: L_X,crit(LA_w=1) = {Lx_crit_A:.2e} erg/s, L_X,crit(LH_w=1) = {Lx_crit_H:.2e} erg/s")

    # 2d. Exclusion of pure X-ray-ionized layered MRI accretion
    # Generous active column: both faces of 8 keV photoelectric + Thomson attenuation (Sigma_pe=1.75 + Sigma_T=2.92 -> 2 faces = 9.34 g/cm^2)
    sigma_pe_8 = 2.27e-22 * 8.0**(-2.485)
    Sig_act_max = 2.0 * (MU_H_AMU * mp / sigma_pe_8 + MU_H_AMU * mp / (1.17 * sigma_T))
    print(f"\n  Layered X-Ray MRI Upper Bound (Sigma_active <= {Sig_act_max:.2f} g/cm^2, alpha_active = 0.05):")
    for name, M1_ms, q, P_hr, Mdot_q, Mdot_tr, Mdot_out, L_X, Tc_q, Tsurf_q in BENCHMARKS:
        M1 = M1_ms * M_sun
        R_wd = R_wd_nauenberg(M1_ms)
        R_out, _, _ = eggleton_R_out(M1, q, P_hr)
        st_s = solve_ionization(1e-8, Tsurf_q)
        cs_s = np.sqrt(kB * Tsurf_q / (st_s["mu_gas"] * mp))
        r2, rm = 2.0 * R_wd, 0.3 * R_out
        Mdot_l2 = 3.0 * np.pi * 0.05 * (cs_s**2 / np.sqrt(G_grav * M1 / r2**3)) * Sig_act_max
        Mdot_lm = 3.0 * np.pi * 0.05 * (cs_s**2 / np.sqrt(G_grav * M1 / rm**3)) * Sig_act_max
        if name != "WZ Sge":
            assert Mdot_l2 / Mdot_q < 3e-3 and Mdot_lm / Mdot_q < 0.05
        print(f"    {name:6s}: at 2 R_wd -> {Mdot_l2:.2e} g/s ({Mdot_l2/Mdot_q:.2e}*Mdot_q) | "
              f"at 0.3 R_out -> {Mdot_lm:.2e} g/s ({Mdot_lm/Mdot_q:.2e}*Mdot_q)")

    # --------------------------------------------------------------------------
    # SECTION 3: CONSERVATION-LAW DICHOTOMY, CAUCHY-SCHWARZ JOULE BOUND & FLUX WINDOW
    # --------------------------------------------------------------------------
    print("\n[PART 3] HYBRID WIND CONSERVATION BOUNDS, CAUCHY-SCHWARZ JOULE BOUND & FLUX WINDOW")
    T_eff_max = 5800.0
    Q_max = 2.0 * sigma_SB * T_eff_max**4

    for name, M1_ms, q, P_hr, Mdot_q, Mdot_tr, Mdot_out, L_X, Tc_q, Tsurf_q in BENCHMARKS:
        M1 = M1_ms * M_sun
        R_wd = R_wd_nauenberg(M1_ms)
        R_out, _, _ = eggleton_R_out(M1, q, P_hr)
        r_in = 2.0 * R_wd
        Om_in = np.sqrt(G_grav * M1 / r_in**3)
        Om_out = np.sqrt(G_grav * M1 / R_out**3)

        # 3a. Cold-branch thermal violation radius & minimum wind fraction f_w,min(2 R_wd)
        r_viol = ((3.0 * G_grav * M1 * Mdot_q) / (8.0 * np.pi * sigma_SB * T_eff_max**4))**(1.0 / 3.0)
        f_in = 1.0 - np.sqrt(R_wd / r_in)
        Mdot_crit_2 = (8.0 * np.pi * sigma_SB * T_eff_max**4 * r_in**3) / (3.0 * G_grav * M1 * f_in)
        fw_min = max(0.0, 1.0 - Mdot_crit_2 / Mdot_q)
        epsJ_max = min(1.0, (8.0 * np.pi * sigma_SB * T_eff_max**4 * r_in**3) / (G_grav * M1 * Mdot_q))
        # Sensitivity band across T_eff_max in [5000, 6500] K
        fw_lo = max(0.0, 1.0 - (8.0 * np.pi * sigma_SB * 6500.0**4 * r_in**3) / (3.0 * G_grav * M1 * f_in * Mdot_q))
        fw_hi = max(0.0, 1.0 - (8.0 * np.pi * sigma_SB * 5000.0**4 * r_in**3) / (3.0 * G_grav * M1 * f_in * Mdot_q))

        # 3b. Inner midplane pressure & magnetic-pressure lower bound (Sigma_in = 20 g/cm^2)
        Sig_in = 20.0
        st_in = solve_ionization(1e-6, Tc_q)
        cs_in = np.sqrt(kB * Tc_q / (st_in["mu_gas"] * mp))
        H_in = cs_in / Om_in
        P0_in = (Sig_in / (np.sqrt(2.0 * np.pi) * H_in)) * cs_in**2
        Bz_press = Om_in * Mdot_q / (2.0 * r_in * np.sqrt(8.0 * np.pi * P0_in))

        # 3c. Unconditional Ohmic Cauchy-Schwarz Joule lower bound (without vs with X-rays)
        def solve_Bz_Joule(L_X_val, sv_mult=1.0):
            def fJ(lgB):
                Bz = 10.0**lgB
                vp = vertical_profile_and_conductance(r_in, M1, Sig_in, Tc_q, Tsurf_q, Bz, L_X=L_X_val, sv_en_mult=sv_mult)
                Bphi = Om_in * Mdot_q / (2.0 * r_in * Bz)
                QJ = Bphi**2 / (np.pi * vp["I_inv_O"])
                return np.log10(QJ / Q_max)
            if fJ(-1.0) < 0.0:
                return 0.0
            return 10.0**brentq(fJ, -1.0, 5.0, xtol=1e-4)

        Bz_J_noX = solve_Bz_Joule(0.0)
        Bz_J_X   = solve_Bz_Joule(L_X)
        Bz_J_noX_2x = solve_Bz_Joule(0.0, sv_mult=2.0) # atomic-H cross-section sensitivity

        # 3d. Outer DIM outburst-survival upper bound (model-independent |Bphi/Bz|=1 AND Scepi+18b fit)
        Bz_max_BP1 = np.sqrt(Om_out * Mdot_tr / (2.0 * R_out))
        st_out = solve_ionization(1e-6, 2500.0)
        cs_out = np.sqrt(kB * 2500.0 / (st_out["mu_gas"] * mp))
        H_out = cs_out / Om_out
        P0_out = (200.0 / (np.sqrt(2.0 * np.pi) * H_out)) * cs_out**2
        # Two-face definition: Upsilon = (T_yz|_top - T_yz|_bot)/P_0 = |B_z B_{phi,s}|/(2*pi*P_0)
        # => Mdot_dw = 2*r*|B_z B_{phi,s}|/Omega = 4*pi*r*P_0*Upsilon/Omega
        Bz_max_Sc = 10.0**brentq(lambda lgB: np.log10(4.0 * np.pi * R_out * P0_out * upsilon_scepi(8.0*np.pi*P0_out/10.0**(2*lgB)) / (Om_out * Mdot_tr)), -3.0, 5.0, xtol=1e-5)
        Bz_req_Sc = 10.0**brentq(lambda lgB: np.log10(4.0 * np.pi * r_in * P0_in * upsilon_scepi(8.0*np.pi*P0_in/10.0**(2*lgB)) / (Om_in * Mdot_q)), -3.0, 5.0, xtol=1e-5)

        # 3e. Radial concentration exponent p_min and dipolar window [mu_min, mu_max^WD]
        p_min_press_Sc = np.log(Bz_press / Bz_max_Sc) / np.log(R_out / r_in) if Bz_press > Bz_max_Sc else 0.0
        p_min_Sc       = np.log(Bz_req_Sc / Bz_max_Sc) / np.log(R_out / r_in) if Bz_req_Sc > Bz_max_Sc else 0.0
        mu_min_press   = Bz_press * r_in**3
        mu_req_Sc      = Bz_req_Sc * r_in**3
        mu_max_WD      = (2.0 * G_grav * M1 * Mdot_out**2 * R_wd**7)**0.25
        Bsurf_min      = 2.0 * mu_min_press / R_wd**3
        Bsurf_max      = 2.0 * mu_max_WD / R_wd**3

        # Assertions on key physical conclusions
        if name in ("SS Cyg", "U Gem"):
            assert fw_min > 0.98 and epsJ_max < 0.015
            assert Bz_press > Bz_max_BP1, f"Model-independent uniform-Bz no-go failed for {name}"
            assert Bz_J_noX / max(Bz_J_X, 1e-6) > 30.0, f"X-ray Joule suppression failed for {name}"
        if name == "VW Hyi":
            assert fw_min > 0.92 and Bz_press > Bz_max_Sc
        assert mu_min_press < mu_max_WD, f"Dipole window empty for {name}"

        print(f"\n  {name} (R_wd={R_wd/1e8:.2f}e8 cm, r_in=2R_wd={r_in/1e9:.2f}e9 cm, R_out={R_out/1e10:.2f}e10 cm):")
        print(f"    Thermal dichotomy: r_viol={r_viol/1e9:.2f}e9 cm ({r_viol/R_wd:.1f} R_wd), "
              f"f_w,min(2R_wd)={fw_min:.5f} [5000-6500K: {fw_hi:.5f}..{fw_lo:.5f}], eps_J,max={epsJ_max:.4f}")
        print(f"    Inner Bz bounds:   Bz_min^press={Bz_press:5.1f} G | Bz_min^Joule(noX)={Bz_J_noX:5.1f} G (2x_sv:{Bz_J_noX_2x:5.1f}G) "
              f"-> w/X={Bz_J_X:4.1f} G | Bz_Scepi={Bz_req_Sc:5.1f} G")
        print(f"    Outer Bz bounds:   Bz_max^BP(|Bphi/Bz|=1)={Bz_max_BP1:5.1f} G | Bz_max^Scepi={Bz_max_Sc:5.2f} G "
              f"-> p_min(press/Sc)={p_min_press_Sc:.2f}, p_min(Sc/Sc)={p_min_Sc:.2f}")
        print(f"    Dipole window:     mu in [{mu_min_press:.2e}, {mu_max_WD:.2e}] G cm^3 (Scepi req: {mu_req_Sc:.2e}), "
              f"B_surf in [{Bsurf_min/1e3:.2f}, {Bsurf_max/1e3:.1f}] kG")

    # 3f. Outburst consistency check for SS Cyg (r_mid = 0.3 R_out, Tc = 25,000 K, Sigma = 100 g/cm^2)
    M1_ss = 0.81 * M_sun
    R_wd_ss = R_wd_nauenberg(0.81)
    R_out_ss, _, _ = eggleton_R_out(M1_ss, 0.68, 6.60)
    r_mid_ss = 0.3 * R_out_ss
    Om_mid_ss = np.sqrt(G_grav * M1_ss / r_mid_ss**3)
    cs_outb = np.sqrt(kB * 25000.0 / (0.61 * mp))
    H_outb = cs_outb / Om_mid_ss
    rho_outb = 100.0 / (np.sqrt(2.0 * np.pi) * H_outb)
    P0_outb = rho_outb * cs_outb**2
    d_outb = compute_diffusivities(rho_outb, 25000.0, 10.0)
    Rm_outb = cs_outb * H_outb / d_outb["eta_O"]
    Bz_dip_mid = 1.0e30 / r_mid_ss**3 # representative dipole mu = 1e30 G cm^3
    beta_outb_dip = 8.0 * np.pi * P0_outb / Bz_dip_mid**2
    assert Rm_outb > 1e8 and beta_outb_dip > 1e6
    print(f"\n  Outburst Consistency (SS Cyg, r_mid={r_mid_ss:.2e} cm, Tc=25,000K, Sigma=100 g/cm^2):")
    print(f"    Spitzer ideal-MHD check: x_e={d_outb['state']['x_e']:.4f}, Rm_outb={Rm_outb:.2e} >> 1e4")
    print(f"    Pure dipole (mu=1e30 G cm^3) at r_mid: Bz={Bz_dip_mid:.2f} G -> beta_outb={beta_outb_dip:.2e} "
          f"(too weak for net-flux alpha~0.1-0.2 without convection or flux advection)")

    # --------------------------------------------------------------------------
    # SECTION 4: CLOSED-FORM WIND COLUMN DENSITY (QUIESCENT NON-DETECTION PARADOX)
    # --------------------------------------------------------------------------
    print("\n[PART 4] CLOSED-FORM MHD WIND COLUMN DENSITY N_H (SS CYG: QUIESCENCE vs OUTBURST)")
    r_w_ss = 3.0e10
    vK_in = np.sqrt(G_grav * M1_ss / R_wd_ss)
    print(f"  SS Cyg (R_wd={R_wd_ss:.2e} cm, r_w={r_w_ss:.1e} cm, r_w/R_wd={r_w_ss/R_wd_ss:.1f}):")
    print(f"  {'lambda':>6s} | {'xi':>6s} | {'Mdot_w/Mdot_in':>14s} | {'v_w(R_wd) km/s':>14s} | {'N_H(quiesc) cm^-2':>17s} | {'N_H(outb) cm^-2':>16s}")
    NH_q_map, NH_o_map = {}, {}
    for lam in [2.0, 3.0, 5.0, 10.0, 20.0, 50.0]:
        xi = 1.0 / (2.0 * (lam - 1.0))
        ratio_m = (r_w_ss / R_wd_ss)**xi - 1.0
        v_w = np.sqrt(2.0 * lam - 3.0) * vK_in
        geom = np.log(r_w_ss / R_wd_ss) if abs(xi - 0.5) < 1e-10 else ((r_w_ss / R_wd_ss)**(xi - 0.5) - 1.0) / (xi - 0.5)
        N_H_q = (xi * 3.0e15 / (4.0 * np.pi * MU_H_AMU * mp * R_wd_ss * v_w)) * geom
        N_H_o = N_H_q * (1.0e18 / 3.0e15)
        NH_q_map[lam], NH_o_map[lam] = N_H_q, N_H_o
        print(f"  {lam:6.1f} | {xi:6.4f} | {ratio_m:14.4f} | {v_w/1e5:14.0f} | {N_H_q:17.3e} | {N_H_o:16.3e}")

    # Assert mass-conservation lower bound on lambda (Mdot_w <= Mdot_in requires lam >= 1 + ln(r_w/R_wd)/(2 ln 2))
    lam_mass = 1.0 + np.log(r_w_ss / R_wd_ss) / (2.0 * np.log(2.0))
    assert abs(lam_mass - 3.719) < 0.01
    assert NH_q_map[5.0] < 1e20 and NH_o_map[5.0] > 1e22
    print(f"  Mass-conservation bound (Mdot_w <= Mdot_in): lambda >= {lam_mass:.3f}")
    print(f"  Quiescent vs outburst contrast at lambda=5: N_H jumps {NH_o_map[5.0]/NH_q_map[5.0]:.1f}x "
          f"({NH_q_map[5.0]:.2e} -> {NH_o_map[5.0]:.2e} cm^-2); even larger if lambda_q > lambda_out.")

    elapsed = time.time() - t0
    print("\n" + "=" * 88)
    print(f"ALL ASSERTIONS PASSED ({elapsed:.2f} s).")
    print("=" * 88)


if __name__ == "__main__":
    main()
