#!/usr/bin/env python3
"""
Verification script for PC-000063:
Variational Adjoint Fold-Bifurcation Theory of the Core-Collapse Supernova Accretion Shock:
Fast Neutrino Flavor Conversion Bifurcation, Radial Heating Sensitivity Kernels,
and Inter-Code Explodability Disagreement Bounds.

Dependencies: Python 3 standard library, numpy, scipy only (no network).
"""
import time
import numpy as np
from scipy.integrate import solve_ivp, quad, trapezoid, simpson
from scipy.optimize import brentq
from scipy.special import gamma as gamma_fn

# =============================================================================
# CODATA 2022 / PDG 2024 / AME2020 Physical Constants (CGS + MeV)
# =============================================================================
G_NEWTON = 6.67430e-8            # cm^3 g^-1 s^-2
M_SUN = 1.98847e33               # g
C_LIGHT = 2.99792458e10          # cm s^-1
HBAR_C = 1.973269804e-11         # MeV cm
MEV_TO_ERG = 1.602176634e-6      # erg MeV^-1
M_U = 1.6605390666e-24           # g
M_U_MEV = 931.49410242           # MeV
G_F = 1.1663788e-11              # MeV^-2  (G_F / (hbar c)^3)
COS_THETA_C = 0.97373            # |V_ud|
G_A = 1.2754                     # PDG 2024 axial-vector coupling
F1 = 1.0
F2 = 3.70589                     # kappa_p - kappa_n = mu_p - mu_n - 1
M_E = 0.510998950                # MeV
M_N = 939.5654205                # MeV
M_P = 938.2720882                # MeV
Q_NP = M_N - M_P                 # 1.2933323 MeV
M_AVG = 0.5 * (M_N + M_P)        # 938.918754 MeV

SIGMA_PREF = (G_F**2 * COS_THETA_C**2 / np.pi) * (1.0 + 3.0 * G_A**2) * HBAR_C**2
A_RAD_MEV = (np.pi**2 / 15.0) * MEV_TO_ERG / (HBAR_C**3)
K_NUC_MEV = MEV_TO_ERG / M_U
F3_0 = 7.0 * np.pi**4 / 120.0
F5_0 = 31.0 * np.pi**6 / 252.0
Q_MINUS_TH = (C_LIGHT / (2.0 * np.pi**2 * HBAR_C**3)) * SIGMA_PREF * F5_0 * MEV_TO_ERG / M_U

B_ALPHA = 28.2957                                              # MeV (He-4 binding energy)
EPS_ALPHA_DISS = (B_ALPHA / 4.0) * MEV_TO_ERG / M_U            # 7.073925 MeV/nuc
EPS_FE_TO_ALPHA = (8.7903 - B_ALPHA / 4.0) * MEV_TO_ERG / M_U  # 1.716375 MeV/nuc (56Fe -> 14 alpha)

# Exact O(E/M_N) weak-magnetism + recoil coefficients (Llewellyn Smith 1972; Horowitz 2002)
def wm_linear_coeffs(g_a):
    recoil = -(2.0 * F1**2 + 10.0 * g_a**2) / (F1**2 + 3.0 * g_a**2)
    wm = 4.0 * g_a * (F1 + F2) / (F1**2 + 3.0 * g_a**2)
    return recoil + wm, -(recoil - wm)

# =============================================================================
# Tree-Level Relativistic Charged-Current Cross Sections & Pinched Moments
# =============================================================================
_GL3_X, _GL3_W = np.polynomial.legendre.leggauss(3)

def sigma_cc_tree(E, is_nu=True, include_wm=True, include_Q=True, g_a=G_A):
    """Tree-level relativistic Llewellyn Smith (1972) / Strumia & Vissani (2003) cross section [cm^2]."""
    pref_ga = (G_F**2 * COS_THETA_C**2 / np.pi) * (1.0 + 3.0 * g_a**2) * HBAR_C**2
    if not include_Q:
        if not include_wm:
            return pref_ga * E**2
        eps = E / M_AVG
        sign = +1.0 if is_nu else -1.0
        def integrand(mu):
            r = 1.0 / (1.0 + eps * (1.0 - mu))
            t_M2 = -2.0 * eps**2 * r * (1.0 - mu)
            tau = -t_M2 / 4.0
            su_M2 = 4.0 * eps + t_M2
            A = 4.0 * tau * ((1.0 + tau) * g_a**2 - (1.0 - tau) * F1**2
                             + tau * (1.0 - tau) * F2**2 + 4.0 * tau * F1 * F2)
            B = 4.0 * tau * g_a * (F1 + F2)
            C = 0.25 * (g_a**2 + F1**2 + tau * F2**2)
            return (A + sign * su_M2 * B + su_M2**2 * C) * (r**2) / (4.0 * eps**2 * (F1**2 + 3.0 * g_a**2))
        corr, _ = quad(integrand, -1.0, 1.0, epsabs=1e-12, epsrel=1e-10)
        return pref_ga * E**2 * corr

    if is_nu:
        M_i, M_f = M_N, M_P
    else:
        M_i, M_f = M_P, M_N
        E_thr = ((M_N + M_E)**2 - M_P**2) / (2.0 * M_P)
        if E <= E_thr:
            return 0.0

    if not include_wm:
        E_l = E + Q_NP if is_nu else E - Q_NP
        if E_l <= M_E:
            return 0.0
        return pref_ga * E_l * np.sqrt(E_l**2 - M_E**2)

    s = M_i**2 + 2.0 * M_i * E
    lam = (s - (M_f + M_E)**2) * (s - (M_f - M_E)**2)
    if lam <= 0.0:
        return 0.0
    p_cm_f = np.sqrt(lam) / (2.0 * np.sqrt(s))
    E_cm_l = (s + M_E**2 - M_f**2) / (2.0 * np.sqrt(s))
    p_cm_i = (s - M_i**2) / (2.0 * np.sqrt(s))
    t_mid = M_E**2 - 2.0 * p_cm_i * E_cm_l
    dt_half = 2.0 * p_cm_i * p_cm_f

    # Exact 3-point Gauss-Legendre quadrature (exact to machine precision for degree-3 polynomial in t)
    t = t_mid + dt_half * _GL3_X
    M = M_AVG
    sign = +1.0 if is_nu else -1.0
    Delta = M_N - M_P
    su = 2.0 * s + t - M_i**2 - M_f**2 - M_E**2
    A = ((t - M_E**2) * (F1**2 * (4.0*M**2 + t + M_E**2)
                         + g_a**2 * (-4.0*M**2 + t + M_E**2)
                         + F2**2 * (t**2 / (4.0*M**2) + t + M_E**2)
                         + 2.0 * F1 * F2 * (2.0*t + M_E**2))
         - Delta**2 * ((4.0*F1**2 + t*F2**2/M**2) * (M**2 + 0.25*(t - M_E**2))
                       + 4.0*g_a**2 * (M**2 - 0.25*(t - M_E**2))
                       + 2.0 * F1 * F2 * (2.0*t - M_E**2)))
    B = -4.0 * t * g_a * (F1 + F2)
    C = F1**2 + g_a**2 - (t / (4.0 * M**2)) * F2**2
    pref = (G_F**2 * COS_THETA_C**2 * HBAR_C**2) / (8.0 * np.pi * (s - M_i**2)**2)
    return float(pref * dt_half * np.sum(_GL3_W * (A + sign * su * B + su**2 * C)))

def gamma_spec(E, E_mean, alpha):
    x = (alpha + 1.0) * E / E_mean
    return ((alpha + 1.0) / E_mean) * (x**alpha) * np.exp(-x) / gamma_fn(alpha + 1.0)

_MOM_CACHE = {}

def compute_heating_moments(E_e, E_eb, E_x, a_e=3.0, a_eb=3.0, a_x=2.3, include_wm=True, include_Q=True):
    key = (round(E_e, 10), round(E_eb, 10), round(E_x, 10), a_e, a_eb, a_x, include_wm, include_Q)
    if key in _MOM_CACHE:
        return _MOM_CACHE[key]
    def H_int(E_m, a, is_nu):
        E_min = 0.0 if (is_nu or not include_Q) else ((M_N + M_E)**2 - M_P**2) / (2.0 * M_P)
        val, _ = quad(lambda E: gamma_spec(E, E_m, a) * (E / E_m)
                      * sigma_cc_tree(E, is_nu, include_wm, include_Q),
                      E_min, 25.0 * E_m, epsabs=1e-55, epsrel=1e-10, limit=120)
        return val
    def S_int(E_m, a, is_nu):
        E_min = 0.0 if (is_nu or not include_Q) else ((M_N + M_E)**2 - M_P**2) / (2.0 * M_P)
        val, _ = quad(lambda E: gamma_spec(E, E_m, a)
                      * sigma_cc_tree(E, is_nu, include_wm, include_Q),
                      E_min, 25.0 * E_m, epsabs=1e-55, epsrel=1e-10, limit=120)
        return val
    res = dict(
        H_ee=H_int(E_e, a_e, True), H_ex=H_int(E_x, a_x, True),
        H_ebeb=H_int(E_eb, a_eb, False), H_ebx=H_int(E_x, a_x, False),
        S_ee=S_int(E_e, a_e, True), S_ex=S_int(E_x, a_x, True),
        S_ebeb=S_int(E_eb, a_eb, False), S_ebx=S_int(E_x, a_x, False),
    )
    _MOM_CACHE[key] = res
    return res

def mu_flux(r, R_nu):
    x = np.minimum(R_nu / r, 0.999999999)
    return 0.5 * (1.0 + np.sqrt(1.0 - x**2))

def exact_local_Lambda_crit(E_e, E_eb, E_x, a_e, a_eb, a_x,
                            mu_e, mu_eb, mu_x, Ye=0.5, L_eb_over_Le=1.0,
                            ffc_mode='eln', include_wm=True, include_Q=True):
    """Exact closed-form local FFC bifurcation luminosity ratio Lambda_L^* = (L_x / L_e)^*."""
    m = compute_heating_moments(E_e, E_eb, E_x, a_e, a_eb, a_x, include_wm, include_Q)
    r_eb = L_eb_over_Le
    if ffc_mode == 'sym':
        num = (1.0 - Ye) * m['H_ee'] / mu_e + Ye * r_eb * m['H_ebeb'] / mu_eb
        den = ((1.0 - Ye) * m['H_ex'] + Ye * m['H_ebx']) / mu_x
        return num / den
    nu_eb = r_eb * E_e / E_eb
    eta_x = E_e / E_x
    A2 = eta_x * ((1.0 - Ye) * m['H_ex'] + Ye * m['H_ebx']) / mu_x
    A1 = (((1.0 - Ye) * nu_eb * m['H_ex'] + Ye * m['H_ebx']) / mu_x
          + eta_x * ((1.0 - Ye) * m['H_ee'] / mu_e + Ye * r_eb * m['H_ebeb'] / mu_eb))
    A0 = (1.0 - Ye) * nu_eb * m['H_ee'] / mu_e + Ye * r_eb * m['H_ebeb'] / mu_eb
    disc = np.sqrt(A1**2 - 4.0 * A2 * A0)
    return (A1 - disc) / (2.0 * A2)

# =============================================================================
# Thermodynamically Consistent EOS (Model A: X=1, Model B: Saha NSE)
# =============================================================================
def saha_X_free(rho, T):
    n_B = rho / M_U
    lam2 = 2.0 * np.pi * HBAR_C**2 / (M_U_MEV * T)
    log_C = -np.log(8.0) + 3.0 * np.log(n_B) + 4.5 * np.log(lam2) + B_ALPHA / T
    if log_C > 80.0:
        return np.exp(-0.25 * log_C)
    if log_C < -80.0:
        return 1.0
    C = np.exp(log_C)
    X = min(1.0, (1.0 / C)**0.25) if C > 1.0 else 1.0 / (1.0 + C)
    for _ in range(12):
        f = C * X**4 + X - 1.0
        df = 4.0 * C * X**3 + 1.0
        dX = f / df
        X -= dX
        if abs(dX) < 1e-15 * max(X, 1e-30):
            break
    return np.clip(X, 1e-30, 1.0)

def eos_nse(rho, T, use_nse=False):
    if use_nse:
        X = saha_X_free(rho, T)
        fac = X * (1.0 - X) / (4.0 - 3.0 * X)
        X_rho = -3.0 * fac / rho
        X_T = fac * (4.5 + B_ALPHA / T) / T
    else:
        X = 1.0; X_rho = 0.0; X_T = 0.0

    Y_bar = 0.25 * (1.0 + 3.0 * X)
    Y_rho = 0.75 * X_rho
    Y_T = 0.75 * X_T

    P_rel = (11.0 / 12.0) * A_RAD_MEV * T**4
    P_bar = Y_bar * K_NUC_MEV * rho * T
    P = P_bar + P_rel

    eps_bar = 1.5 * Y_bar * K_NUC_MEV * T
    eps_rel = 3.0 * P_rel / rho
    eps_bind = EPS_ALPHA_DISS * X if use_nse else 0.0
    eps = eps_bar + eps_rel + eps_bind

    P_rho = K_NUC_MEV * T * (Y_bar + rho * Y_rho)
    P_T = K_NUC_MEV * rho * (Y_bar + T * Y_T) + 4.0 * P_rel / T

    eps_rho = 1.5 * K_NUC_MEV * T * Y_rho - 3.0 * P_rel / rho**2 + (EPS_ALPHA_DISS * X_rho if use_nse else 0.0)
    eps_T = 1.5 * K_NUC_MEV * (Y_bar + T * Y_T) + 12.0 * P_rel / (rho * T) + (EPS_ALPHA_DISS * X_T if use_nse else 0.0)

    cs2 = P_rho + (P_T / eps_T) * (P / rho**2 - eps_rho)
    return dict(P=P, eps=eps, X=X, Y_bar=Y_bar, P_rho=P_rho, P_T=P_T,
                eps_rho=eps_rho, eps_T=eps_T, cs2=cs2, gamma_ad=rho * cs2 / P)

# =============================================================================
# Nonlinear Steady-State Accretion-Shock BVP & Backward Adjoint Solver
# =============================================================================
class CCSNAccretionBVP:
    def __init__(self, M_pns=1.4*M_SUN, R_pns=35e5, Mdot=0.3*M_SUN,
                 E_e=11.0, E_eb=13.5, E_x=16.5, a_e=3.0, a_eb=3.0, a_x=2.3,
                 R_nu_e=None, R_nu_eb=None, R_nu_x=None,
                 Lambda_L=0.5, L_eb_over_Le=1.0,
                 use_nse=False, eps_fe_alpha=EPS_FE_TO_ALPHA, f_ff=1.0, Ye=0.5,
                 include_wm=True, include_Q=True,
                 ffc_strength=0.0, ffc_mode='eln', r_ffc=0.0, ffc_width=2e5,
                 xi_ffc=None, alpha_turb=0.0, q_mult_fn=None):
        self.M_pns = M_pns
        self.R_pns = R_pns
        self.Mdot = Mdot
        self.E_e, self.E_eb, self.E_x = E_e, E_eb, E_x
        self.a_e, self.a_eb, self.a_x = a_e, a_eb, a_x
        self.R_nu_e = R_pns if R_nu_e is None else R_nu_e
        self.R_nu_eb = 0.90 * R_pns if R_nu_eb is None else R_nu_eb
        self.R_nu_x = 0.72 * R_pns if R_nu_x is None else R_nu_x
        self.Lambda_L = Lambda_L
        self.L_eb_over_Le = L_eb_over_Le
        self.use_nse = use_nse
        self.eps_fe_alpha = eps_fe_alpha if use_nse else 0.0
        self.f_ff = f_ff
        self.Ye = Ye
        self.ffc_strength = ffc_strength
        self.ffc_mode = ffc_mode
        self.r_ffc = r_ffc
        self.ffc_width = ffc_width
        self.xi_ffc = xi_ffc
        self._current_Rs = None
        self.alpha_turb = alpha_turb
        self.q_mult_fn = q_mult_fn

        self.mom = compute_heating_moments(E_e, E_eb, E_x, a_e, a_eb, a_x, include_wm, include_Q)
        self.kappa_abs = ((1.0 - Ye) * self.mom['S_ee'] + Ye * self.mom['S_ebeb']) / M_U

        if ffc_mode == 'sym':
            self.dP_max = 2.0 / 3.0
            self.dPbar_max = 2.0 / 3.0
        elif ffc_mode == 'eln':
            N_e = 1.0 / E_e
            N_eb = L_eb_over_Le / E_eb
            N_x = Lambda_L / E_x
            if N_e >= N_eb and N_eb > N_x:
                self.dPbar_max = 2.0 / 3.0
                self.dP_max = (2.0 / 3.0) * (N_eb - N_x) / (N_e - N_x)
            elif N_eb > N_e and N_e > N_x:
                self.dP_max = 2.0 / 3.0
                self.dPbar_max = (2.0 / 3.0) * (N_e - N_x) / (N_eb - N_x)
            else:
                self.dP_max = 2.0 / 3.0
                self.dPbar_max = 2.0 / 3.0
        else:
            raise ValueError(f"Unknown ffc_mode: {ffc_mode}")

    def ffc_activation(self, r):
        if self.ffc_strength == 0.0:
            return 0.0
        r_cut = self.xi_ffc * self._current_Rs if self.xi_ffc is not None else self.r_ffc
        if r_cut <= 0.0:
            return self.ffc_strength
        if self.ffc_width <= 0.0:
            return self.ffc_strength if r >= r_cut else 0.0
        return self.ffc_strength * 0.5 * (1.0 + np.tanh((r - r_cut) / self.ffc_width))

    def q_plus_and_ratio(self, r, L_e, X_free=1.0):
        mu_e = mu_flux(r, self.R_nu_e)
        mu_eb = mu_flux(r, self.R_nu_eb)
        mu_x = mu_flux(r, self.R_nu_x)
        pref = X_free * L_e / (4.0 * np.pi * r**2 * M_U)
        m = self.mom
        Ye = self.Ye
        Lam = self.Lambda_L
        r_eb = self.L_eb_over_Le
        q0 = pref * ((1.0 - Ye) * (m['H_ee'] / mu_e) + Ye * r_eb * (m['H_ebeb'] / mu_eb))
        act = self.ffc_activation(r)
        if act == 0.0:
            R_H = 1.0
            q_val = q0
        else:
            dP = act * self.dP_max
            dPbar = act * self.dPbar_max
            q_ffc = pref * (
                (1.0 - Ye) * ((1.0 - dP) * m['H_ee'] / mu_e + dP * Lam * m['H_ex'] / mu_x)
                + Ye * ((1.0 - dPbar) * r_eb * m['H_ebeb'] / mu_eb + dPbar * Lam * m['H_ebx'] / mu_x)
            )
            q_val = q_ffc
            R_H = q_ffc / q0
        if self.q_mult_fn is not None:
            q_val *= self.q_mult_fn(r)
        return q_val, R_H

    def shock_jump(self, R_s):
        u1 = self.f_ff * np.sqrt(2.0 * G_NEWTON * self.M_pns / R_s)
        rho1 = self.Mdot / (4.0 * np.pi * R_s**2 * u1)
        at = self.alpha_turb
        def res(beta):
            rho2 = beta * rho1
            P2 = rho1 * u1**2 * (1.0 - 1.0 / beta) / (1.0 + at)
            T_hi = (12.0 * P2 / (11.0 * A_RAD_MEV))**0.25 * 2.0 + 1.0
            T2 = brentq(lambda T: eos_nse(rho2, T, self.use_nse)['P'] - P2, 1e-5, T_hi, xtol=1e-13, rtol=1e-13)
            th = eos_nse(rho2, T2, self.use_nse)
            return th['eps'] + (1.0 + 2.5 * at) * th['P'] / rho2 + 0.5 * (u1 / beta)**2 + self.eps_fe_alpha - 0.5 * u1**2
        beta = brentq(res, 1.05, 250.0, xtol=1e-13, rtol=1e-13)
        rho2 = beta * rho1
        P2 = rho1 * u1**2 * (1.0 - 1.0 / beta) / (1.0 + at)
        T_hi = (12.0 * P2 / (11.0 * A_RAD_MEV))**0.25 * 2.0 + 1.0
        T2 = brentq(lambda T: eos_nse(rho2, T, self.use_nse)['P'] - P2, 1e-5, T_hi, xtol=1e-13, rtol=1e-13)
        return rho2, T2, beta

    def rhs_log(self, z, w, L_e):
        r = self.R_pns * np.exp(z)
        rho = np.exp(w[0]); T = np.exp(w[1])
        u = self.Mdot / (4.0 * np.pi * r**2 * rho)
        th = eos_nse(rho, T, self.use_nse)
        X_free = th['X']
        qp, _ = self.q_plus_and_ratio(r, L_e, X_free)
        qm = X_free * Q_MINUS_TH * T**6
        q_net = qp - qm
        at = self.alpha_turb
        P_eff = (1.0 + at) * th['P']
        Pe_rho = (1.0 + at) * th['P_rho']
        Pe_T = (1.0 + at) * th['P_T']
        ee_rho = th['eps_rho'] + 1.5 * at * (th['P_rho'] / rho - th['P'] / rho**2)
        ee_T = th['eps_T'] + 1.5 * at * (th['P_T'] / rho)
        a11 = Pe_rho - u**2
        a12 = Pe_T
        b1 = 2.0 * rho * u**2 / r - G_NEWTON * self.M_pns * rho / r**2
        a21 = ee_rho - P_eff / rho**2
        a22 = ee_T
        b2 = -q_net / u
        det = a11 * a22 - a12 * a21
        drho = (b1 * a22 - b2 * a12) / det
        dT = (a11 * b2 - a21 * b1) / det
        dtau = -self.kappa_abs * X_free * rho
        return np.array([r * drho / rho, r * dT / T, r * dtau])

    def dF_dqnet(self, z, w):
        r = self.R_pns * np.exp(z)
        rho = np.exp(w[0]); T = np.exp(w[1])
        u = self.Mdot / (4.0 * np.pi * r**2 * rho)
        th = eos_nse(rho, T, self.use_nse)
        at = self.alpha_turb
        P_eff = (1.0 + at) * th['P']
        Pe_rho = (1.0 + at) * th['P_rho']
        Pe_T = (1.0 + at) * th['P_T']
        ee_rho = th['eps_rho'] + 1.5 * at * (th['P_rho'] / rho - th['P'] / rho**2)
        ee_T = th['eps_T'] + 1.5 * at * (th['P_T'] / rho)
        a11 = Pe_rho - u**2
        a12 = Pe_T
        a21 = ee_rho - P_eff / rho**2
        a22 = ee_T
        det = a11 * a22 - a12 * a21
        drho_dq = a12 / (u * det)
        dT_dq = -a11 / (u * det)
        return np.array([r * drho_dq / rho, r * dT_dq / T, 0.0])

    def jacobian_w(self, z, w, L_e):
        J = np.zeros((3, 3))
        eps = 1e-7
        for j in range(3):
            dw = np.zeros(3); dw[j] = eps
            J[:, j] = (self.rhs_log(z, w + dw, L_e) - self.rhs_log(z, w - dw, L_e)) / (2.0 * eps)
        return J

    def integrate(self, R_s, L_e, dense_output=False, rtol=1e-10, atol=1e-12):
        self._current_Rs = R_s
        rho2, T2, _ = self.shock_jump(R_s)
        z_s = np.log(R_s / self.R_pns)
        def stop_tau(z, w): return 50.0 - w[2]
        stop_tau.terminal = True; stop_tau.direction = -1
        def stop_sonic(z, w):
            r = self.R_pns * np.exp(z); rho = np.exp(w[0]); T = np.exp(w[1])
            u = self.Mdot / (4.0 * np.pi * r**2 * rho)
            th = eos_nse(rho, T, self.use_nse)
            cs2_eff = (1.0 + self.alpha_turb) * th['cs2']
            return (cs2_eff - u**2) / cs2_eff - 1e-4
        stop_sonic.terminal = True; stop_sonic.direction = -1
        return solve_ivp(lambda z, w: self.rhs_log(z, w, L_e),
                         (z_s, 0.0), [np.log(rho2), np.log(T2), 0.0],
                         method='DOP853', rtol=rtol, atol=atol,
                         events=[stop_tau, stop_sonic], dense_output=dense_output)

    def solve_adjoint(self, R_s, L_e, n_grid=700):
        self._current_Rs = R_s
        rt = 1e-10 if self.use_nse else 1e-11
        at = 1e-12 if self.use_nse else 1e-13
        sol_fwd = self.integrate(R_s, L_e, dense_output=True, rtol=rt, atol=at)
        z_s = np.log(R_s / self.R_pns)

        def adj_rhs(z, psi):
            w = sol_fwd.sol(z)
            J = self.jacobian_w(z, w, L_e)
            return -(J.T @ psi)

        def adj_jac(z, psi):
            w = sol_fwd.sol(z)
            return -self.jacobian_w(z, w, L_e).T

        meth = 'BDF' if self.use_nse else 'DOP853'
        extra_kw = {'jac': adj_jac} if meth == 'BDF' else {}
        sol_adj = solve_ivp(adj_rhs, (0.0, z_s), np.array([0.0, 0.0, 1.0]),
                            method=meth, rtol=rt*10, atol=at*10, dense_output=True, **extra_kw)

        eps_z = 1e-5
        rho2_p, T2_p, _ = self.shock_jump(R_s * np.exp(eps_z))
        rho2_m, T2_m, _ = self.shock_jump(R_s * np.exp(-eps_z))
        dw2_dz = np.array([(np.log(rho2_p) - np.log(rho2_m)) / (2.0 * eps_z),
                           (np.log(T2_p) - np.log(T2_m)) / (2.0 * eps_z), 0.0])
        self._current_Rs = R_s
        F_zs = self.rhs_log(z_s, sol_fwd.sol(z_s), L_e)
        dB_dzs = float(np.dot(sol_adj.sol(z_s), dw2_dz - F_zs))

        z_grid = np.linspace(0.0, z_s, n_grid)
        r_grid = self.R_pns * np.exp(z_grid)
        raw_K = np.zeros(n_grid)
        qp_grid = np.zeros(n_grid); qm_grid = np.zeros(n_grid); RH_grid = np.zeros(n_grid)
        X_grid = np.zeros(n_grid); cs2_vesc2 = np.zeros(n_grid); cT2_vesc2 = np.zeros(n_grid)
        rho_grid = np.zeros(n_grid); T_grid = np.zeros(n_grid); u_grid = np.zeros(n_grid)

        if self.xi_ffc is not None and self.ffc_strength != 0.0:
            vol_dzs = np.zeros(n_grid)
            ez = 1e-4
            for i, z in enumerate(z_grid):
                w = sol_fwd.sol(z); psi = sol_adj.sol(z)
                self._current_Rs = R_s * np.exp(ez)
                Fp = self.rhs_log(z, w, L_e)
                self._current_Rs = R_s * np.exp(-ez)
                Fm = self.rhs_log(z, w, L_e)
                vol_dzs[i] = float(np.dot(psi, (Fp - Fm) / (2.0 * ez)))
            self._current_Rs = R_s
            dB_dzs -= trapezoid(vol_dzs, z_grid)

        for i, z in enumerate(z_grid):
            w = sol_fwd.sol(z); psi = sol_adj.sol(z); r = r_grid[i]
            rho = np.exp(w[0]); T = np.exp(w[1])
            rho_grid[i] = rho; T_grid[i] = T
            u_grid[i] = self.Mdot / (4.0 * np.pi * r**2 * rho)
            th = eos_nse(rho, T, self.use_nse)
            X = th['X']; X_grid[i] = X
            qp, RH = self.q_plus_and_ratio(r, L_e, X)
            qm = X * Q_MINUS_TH * T**6
            raw_K[i] = float(np.dot(psi, self.dF_dqnet(z, w)))
            qp_grid[i] = qp; qm_grid[i] = qm; RH_grid[i] = RH
            vesc2 = 2.0 * G_NEWTON * self.M_pns / r
            cs2_vesc2[i] = (1.0 + self.alpha_turb) * th['cs2'] / vesc2
            cT2_vesc2[i] = (1.0 + self.alpha_turb) * (th['P'] / rho) / vesc2

        dB_dlnL = -simpson(raw_K * qp_grid, x=z_grid)
        w_tilde_H = (raw_K * qp_grid) / (-dB_dlnL)
        return dict(
            z_grid=z_grid, r_grid=r_grid, rho=rho_grid, T=T_grid, u=u_grid, X=X_grid,
            w_tilde_H=w_tilde_H, w_H_r=w_tilde_H / r_grid, raw_K=raw_K,
            qp=qp_grid, qm=qm_grid, RH=RH_grid,
            cs2_vesc2=cs2_vesc2, cT2_vesc2=cT2_vesc2,
            tau0=sol_fwd.y[2, -1], dB_dzs=dB_dzs, dB_dlnL=dB_dlnL,
            sol_fwd=sol_fwd, sol_adj=sol_adj
        )

    def find_fold_fast(self, L_guess, Rs_guess, max_iter=20, tol=1e-8):
        """
        Fast Newton-Raphson on the fold system F1(z_s, lnL)=tau0-2/3=0, F2=d(tau0)/dz_s=0
        using DOP853 forward shooting.
        """
        z_s = np.log(Rs_guess / self.R_pns)
        lnL = np.log(L_guess)
        rt = 1e-11
        at = 1e-13
        B_zL = None
        for it in range(max_iter):
            Rs = self.R_pns * np.exp(z_s)
            L_e = np.exp(lnL)
            eps_f = 2.0e-4
            t0 = self.integrate(Rs, L_e, rtol=rt, atol=at).y[2, -1]
            tp = self.integrate(Rs * np.exp(eps_f), L_e, rtol=rt, atol=at).y[2, -1]
            tm = self.integrate(Rs * np.exp(-eps_f), L_e, rtol=rt, atol=at).y[2, -1]
            F1 = t0 - 2.0 / 3.0
            F2 = (tp - tm) / (2.0 * eps_f)
            if abs(F1) < tol and abs(F2) < tol:
                return L_e, Rs, {'tau0': t0, 'dB_dzs': F2}
            eps = 1.5e-3
            if B_zL is None or it % 3 == 0 or max(abs(F1), abs(F2)) > 0.02:
                sp = self.integrate(Rs * np.exp(eps), L_e, rtol=rt, atol=at).y[2, -1]
                sm = self.integrate(Rs * np.exp(-eps), L_e, rtol=rt, atol=at).y[2, -1]
                B_zz = (sp - 2.0 * t0 + sm) / (eps**2)
                tLp = self.integrate(Rs, L_e * np.exp(eps), rtol=rt, atol=at).y[2, -1]
                tLm = self.integrate(Rs, L_e * np.exp(-eps), rtol=rt, atol=at).y[2, -1]
                B_L = (tLp - tLm) / (2.0 * eps)
                tpp = self.integrate(Rs * np.exp(eps), L_e * np.exp(eps), rtol=rt, atol=at).y[2, -1]
                tpm = self.integrate(Rs * np.exp(eps), L_e * np.exp(-eps), rtol=rt, atol=at).y[2, -1]
                tmp = self.integrate(Rs * np.exp(-eps), L_e * np.exp(eps), rtol=rt, atol=at).y[2, -1]
                tmm = self.integrate(Rs * np.exp(-eps), L_e * np.exp(-eps), rtol=rt, atol=at).y[2, -1]
                B_zL = (tpp - tpm - tmp + tmm) / (4.0 * eps**2)
            J2 = np.array([[F2, B_L], [B_zz, B_zL]])
            step = -np.linalg.solve(J2, np.array([F1, F2]))
            scale = min(1.0, 0.35 / max(abs(step[0]), abs(step[1]), 1e-12))
            z_s += scale * step[0]
            lnL += scale * step[1]
        Rs = self.R_pns * np.exp(z_s)
        L_e = np.exp(lnL)
        return L_e, Rs, {'tau0': self.integrate(Rs, L_e, rtol=1e-12, atol=1e-14).y[2, -1], 'dB_dzs': F2}

def main():
    t0 = time.time()
    print("==============================================================================")
    print("PC-000063 VERIFICATION SUITE")
    print("==============================================================================")

    # =========================================================================
    # SECTION 1: Standard Model Weak Magnetism & Exact ELN-Conserving FFC (Thm 1)
    # =========================================================================
    print("\n[SECTION 1] Standard Model Weak Magnetism & Exact ELN-Conserving FFC (Theorem 1)")
    cp_02, cm_02 = wm_linear_coeffs(1.26)
    cp_24, cm_24 = wm_linear_coeffs(G_A)
    eps_test = 1e-5
    E_tiny = eps_test * M_AVG
    pref_02 = (G_F**2 * COS_THETA_C**2 / np.pi) * (1.0 + 3.0 * 1.26**2) * HBAR_C**2
    cp_02_num = (sigma_cc_tree(E_tiny, True, True, False, 1.26) / (pref_02 * E_tiny**2) - 1.0) / eps_test
    cm_02_num = -(sigma_cc_tree(E_tiny, False, True, False, 1.26) / (pref_02 * E_tiny**2) - 1.0) / eps_test
    cp_24_num = (sigma_cc_tree(E_tiny, True, True, False, G_A) / (SIGMA_PREF * E_tiny**2) - 1.0) / eps_test
    cm_24_num = -(sigma_cc_tree(E_tiny, False, True, False, G_A) / (SIGMA_PREF * E_tiny**2) - 1.0) / eps_test
    assert abs(cp_02 - cp_02_num) < 1e-4 and abs(cm_02 - cm_02_num) < 1e-3
    assert abs(cp_24 - cp_24_num) < 1e-4 and abs(cm_24 - cm_24_num) < 1e-3
    print(f"  WM O(E/M_N) (g_A=1.26, Horowitz 2002): c_+ = {cp_02:.6f} (num {cp_02_num:.6f}), c_- = {cm_02:.6f} (num {cm_02_num:.6f})")
    print(f"  WM O(E/M_N) (g_A=1.2754, PDG 2024)   : c_+ = {cp_24:.6f} (num {cp_24_num:.6f}), c_- = {cm_24:.6f} (num {cm_24_num:.6f})")

    sig_nu_10 = sigma_cc_tree(10.0, True, True, True)
    sig_nb_10 = sigma_cc_tree(10.0, False, True, True)
    q_plus_ref = (1.0 / (4.0 * np.pi * (1e7)**2 * M_U)) * SIGMA_PREF * (F5_0 / F3_0) * (4.0**2) * 1e52
    q_minus_2MeV = Q_MINUS_TH * (2.0**6)
    print(f"  Tree-level cross sections (10 MeV): sigma(nu_e n) = {sig_nu_10:.5e} cm^2, sigma(nubar_e p) = {sig_nb_10:.5e} cm^2")
    print(f"  SM heating benchmark (L_52=1, T_nu=4 MeV, r=100 km, <mu>=1): {q_plus_ref:.4e} erg g^-1 s^-1")
    print(f"  SM thermal cooling benchmark (T=2 MeV): {q_minus_2MeV:.4e} erg g^-1 s^-1 ({q_minus_2MeV*M_U/MEV_TO_ERG:.2f} MeV s^-1 nuc^-1)")

    # Exact ELN-flux conservation & local quadratic bifurcation threshold Lambda_L^*(r)
    E_e, E_eb, E_x = 11.0, 13.5, 16.5
    a_e, a_eb, a_x = 3.0, 3.0, 2.3
    R_e, R_eb, R_x = 35.0e5, 31.5e5, 25.2e5
    r_ref = 65.0e5
    mu_e, mu_eb, mu_x = mu_flux(r_ref, R_e), mu_flux(r_ref, R_eb), mu_flux(r_ref, R_x)
    mom_naive = compute_heating_moments(E_e, E_eb, E_x, a_e, a_eb, a_x, False, False)
    mom_Q     = compute_heating_moments(E_e, E_eb, E_x, a_e, a_eb, a_x, False, True)
    mom_SM    = compute_heating_moments(E_e, E_eb, E_x, a_e, a_eb, a_x, True, True)

    Lam_naive_g1 = exact_local_Lambda_crit(E_e, E_eb, E_x, a_e, a_eb, a_x, 1.0, 1.0, 1.0, 0.5, 1.0, 'sym', False, False)
    Lam_SM_g1    = exact_local_Lambda_crit(E_e, E_eb, E_x, a_e, a_eb, a_x, 1.0, 1.0, 1.0, 0.5, 1.0, 'sym', True, True)
    Lam_SM_geo   = exact_local_Lambda_crit(E_e, E_eb, E_x, a_e, a_eb, a_x, mu_e, mu_eb, mu_x, 0.5, 1.0, 'sym', True, True)
    Lam_SM_eln   = exact_local_Lambda_crit(E_e, E_eb, E_x, a_e, a_eb, a_x, mu_e, mu_eb, mu_x, 0.5, 1.0, 'eln', True, True)

    # Verify exact ELN conservation and amplitude-independence of Lam_SM_eln across Delta Pbar in [0.1, 2/3]
    N_e, N_eb, N_x_star = 1.0 / E_e, 1.0 / E_eb, Lam_SM_eln / E_x
    for dPbar in [0.10, 0.35, 2.0 / 3.0]:
        dP = dPbar * (N_eb - N_x_star) / (N_e - N_x_star)
        P_ee, Pbar_ee = 1.0 - dP, 1.0 - dPbar
        Ne_f = P_ee * N_e + dP * N_x_star
        Neb_f = Pbar_ee * N_eb + dPbar * N_x_star
        Nx_f = 0.5 * dP * N_e + (1.0 - 0.5 * dP) * N_x_star
        Nxb_f = 0.5 * dPbar * N_eb + (1.0 - 0.5 * dPbar) * N_x_star
        assert abs((Ne_f - Neb_f) - (N_e - N_eb)) < 1e-15
        assert abs(Nx_f - Nxb_f) < 1e-15
        dq = (0.5 * (dP * (Lam_SM_eln * mom_SM['H_ex'] / mu_x - mom_SM['H_ee'] / mu_e))
              + 0.5 * (dPbar * (Lam_SM_eln * mom_SM['H_ebx'] / mu_x - mom_SM['H_ebeb'] / mu_eb)))
        assert abs(dq) / (mom_SM['H_ee'] / mu_e) < 1e-14

    # Self-consistent beta-equilibrium Y_e^eq fixed point under maximal ELN-conserving FFC (Delta Pbar = 2/3)
    lam_e0 = (mom_SM['S_ee'] / E_e) / mu_e
    lam_eb0 = (mom_SM['S_ebeb'] / E_eb) / mu_eb
    Ye_eq_0 = lam_e0 / (lam_e0 + lam_eb0)
    Lam_SM_eln_Ye0 = exact_local_Lambda_crit(E_e, E_eb, E_x, a_e, a_eb, a_x, mu_e, mu_eb, mu_x, Ye_eq_0, 1.0, 'eln', True, True)
    def Ye_eq_ffc(Lam, dPbar=2.0/3.0):
        N_x_v = Lam / E_x
        dP_v = dPbar * (N_eb - N_x_v) / (N_e - N_x_v)
        lam_ef = (1.0 - dP_v) * (mom_SM['S_ee'] / E_e) / mu_e + dP_v * Lam * (mom_SM['S_ex'] / E_x) / mu_x
        lam_ebf = (1.0 - dPbar) * (mom_SM['S_ebeb'] / E_eb) / mu_eb + dPbar * Lam * (mom_SM['S_ebx'] / E_x) / mu_x
        return lam_ef / (lam_ef + lam_ebf)
    Lam_SM_eln_Ye = brentq(
        lambda L: exact_local_Lambda_crit(E_e, E_eb, E_x, a_e, a_eb, a_x, mu_e, mu_eb, mu_x, Ye_eq_ffc(L), 1.0, 'eln', True, True) - L,
        0.40, 0.70, xtol=1e-13
    )
    Ye_eq_f = Ye_eq_ffc(Lam_SM_eln_Ye)
    assert abs(exact_local_Lambda_crit(E_e, E_eb, E_x, a_e, a_eb, a_x, mu_e, mu_eb, mu_x, Ye_eq_f, 1.0, 'eln', True, True) - Lam_SM_eln_Ye) < 1e-12

    print(f"  Spectral moment ratios (E=11/13.5/16.5 MeV, a=3/3/2.3):")
    print(f"    Naive E^2: H_ex/H_ee = {mom_naive['H_ex']/mom_naive['H_ee']:.4f}, H_ebx/H_ebeb = {mom_naive['H_ebx']/mom_naive['H_ebeb']:.4f}")
    print(f"    Full SM  : H_ex/H_ee = {mom_SM['H_ex']/mom_SM['H_ee']:.4f}, H_ebx/H_ebeb = {mom_SM['H_ebx']/mom_SM['H_ebeb']:.4f} (WM cuts nubar_e gain by {(mom_SM['H_ebx']/mom_SM['H_ebeb'])/(mom_Q['H_ebx']/mom_Q['H_ebeb'])-1:+.2%})")
    print(f"  At r=65 km (R_e/eb/x=35/31.5/25.2 km): <mu_e>={mu_e:.4f}, <mu_eb>={mu_eb:.4f}, <mu_x>={mu_x:.4f}, g_e={mu_e/mu_x:.4f}, g_eb={mu_eb/mu_x:.4f}")
    print(f"  Local Lambda_L^* hierarchy (fixed-Ye amplitude-independent to <1e-14):")
    print(f"    Naive E^2 (g=1, sym, Ye=0.5)              = {Lam_naive_g1:.5f}")
    print(f"    Full SM   (g=1, sym, Ye=0.5)              = {Lam_SM_g1:.5f}")
    print(f"    Full SM + geometric dilution (sym)        = {Lam_SM_geo:.5f}")
    print(f"    Full SM + geo + ELN-conserving (Ye=0.5)   = {Lam_SM_eln:.5f}")
    print(f"    Full SM + geo + ELN + unpert Ye^eq        = {Lam_SM_eln_Ye0:.5f} (Ye^eq,0 = {Ye_eq_0:.4f})")
    print(f"    Full SM + geo + ELN + self-consist Ye^eq  = {Lam_SM_eln_Ye:.5f} (Ye^eq shifts {Ye_eq_0:.4f} -> {Ye_eq_f:.4f} at dPbar=2/3)")

    # =========================================================================
    # SECTION 2: EOS Maxwell Check, Nonlinear BVP Fold & Adjoint Kernel (Thm 2)
    # =========================================================================
    print("\n[SECTION 2] EOS Maxwell Identity, Nonlinear BVP Folds & Adjoint Kernel w_H(r) (Theorem 2)")
    for rho_t, T_t in [(1e8, 0.9), (1e9, 1.2), (1e9, 2.0), (1e10, 3.0)]:
        for use_nse in [False, True]:
            th = eos_nse(rho_t, T_t, use_nse)
            lhs = th['eps_rho']
            rhs = (th['P'] - T_t * th['P_T']) / rho_t**2
            rel = abs(lhs - rhs) / abs(rhs)
            assert rel < 1e-14, f"Maxwell violation: {rel}"
    print("  Thermodynamic Maxwell identity (Model A & Model B Saha NSE): verified to < 1e-14.")

    results = {}
    for key, use_nse, Lg, Rsg, name in [
        ('A', False, 3.50e52, 283e5, "Model A (Free nucleons + rel e+-/photons, X=1)"),
        ('B', True,  9.96e52, 207e5, "Model B (Saha NSE Fe->alpha<->2p+2n)"),
    ]:
        bvp = CCSNAccretionBVP(M_pns=1.4*M_SUN, R_pns=35e5, Mdot=0.3*M_SUN, use_nse=use_nse)
        L_c, Rs_c, _ = bvp.find_fold_fast(Lg, Rsg, tol=1e-9)
        adj = bvp.solve_adjoint(Rs_c, L_c, n_grid=801)

        # Verify boundary condition, fold orthogonality, sum rule, and Bernoulli+heating conservation!
        assert abs(adj['tau0'] - 2.0 / 3.0) < 1e-8
        assert abs(adj['dB_dzs']) < 1e-7
        sum_w = simpson(adj['w_tilde_H'], x=adj['z_grid'])
        assert abs(sum_w - 1.0) < 1e-10

        # Bernoulli+heating conservation check: B_E(R_s) - B_E(R_pns) = int_0^{z_s} (-q_net * r / u) dz
        r_g_arr = adj['r_grid']
        z_s_c = np.log(Rs_c / bvp.R_pns)
        def B_E_at(z):
            w = adj['sol_fwd'].sol(z); r = bvp.R_pns * np.exp(z)
            rh = np.exp(w[0]); T = np.exp(w[1])
            u = bvp.Mdot / (4.0 * np.pi * r**2 * rh)
            th = eos_nse(rh, T, use_nse)
            return th['eps'] + th['P'] / rh + 0.5 * u**2 - G_NEWTON * bvp.M_pns / r
        def q_over_u_z(z):
            w = adj['sol_fwd'].sol(z); r = bvp.R_pns * np.exp(z)
            rh = np.exp(w[0]); T = np.exp(w[1])
            u = bvp.Mdot / (4.0 * np.pi * r**2 * rh)
            X = eos_nse(rh, T, use_nse)['X']
            qp, _ = bvp.q_plus_and_ratio(r, L_c, X)
            qm = X * Q_MINUS_TH * T**6
            return -(qp - qm) * r / u
        dBE_direct = B_E_at(z_s_c) - B_E_at(0.0)
        dBE_integ, _ = quad(q_over_u_z, 0.0, z_s_c, epsabs=1e-5, epsrel=1e-10, limit=200)
        cons_err = abs(dBE_direct - dBE_integ) / abs(dBE_direct)
        assert cons_err < 1e-7, f"Energy conservation err {cons_err}"

        r_km = r_g_arr / 1e5
        idx_g = np.where((adj['qp'] - adj['qm'])[5:] > 0)[0][0] + 5
        r_g_km = r_km[idx_g]
        frac_cool = trapezoid(adj['w_tilde_H'][:idx_g+1], adj['z_grid'][:idx_g+1])
        frac_gain = trapezoid(adj['w_tilde_H'][idx_g:], adj['z_grid'][idx_g:])

        # Central-FD second derivative B_zz from adjoint dB/dz_s and fold constant A_fold
        h_z = 1e-3
        adj_p = bvp.solve_adjoint(Rs_c * np.exp(h_z), L_c, n_grid=400)
        adj_m = bvp.solve_adjoint(Rs_c * np.exp(-h_z), L_c, n_grid=400)
        B_zz = (adj_p['dB_dzs'] - adj_m['dB_dzs']) / (2.0 * h_z)
        B_L = adj['dB_dlnL']
        A_fold = np.sqrt(abs(B_L) / (2.0 * abs(B_zz)))

        # Gogilashvili & Murphy (2022) FEC diagnostics at fold
        tau_g = trapezoid(bvp.kappa_abs * adj['X'][idx_g:] * adj['rho'][idx_g:], r_g_arr[idx_g:])
        Ltilde_taug = (2.0 * L_c * tau_g * bvp.R_pns) / (G_NEWTON * bvp.Mdot * bvp.M_pns)
        kappa_tilde = bvp.kappa_abs * bvp.Mdot / np.sqrt(G_NEWTON * bvp.M_pns * bvp.R_pns)

        results[key] = dict(bvp=bvp, L_c=L_c, Rs_c=Rs_c, adj=adj, idx_g=idx_g, r_g_km=r_g_km,
                            frac_cool=frac_cool, frac_gain=frac_gain, B_L=B_L, B_zz=B_zz, A_fold=A_fold)

        print(f"\n  --- {name} ---")
        print(f"    L_e,crit = {L_c/1e52:.6f}e52 erg/s, R_s^* = {Rs_c/1e5:.3f} km, r_gain = {r_g_km:.3f} km")
        print(f"    tau(R_pns) = {adj['tau0']:.9f}, dB/dz_s = {adj['dB_dzs']:.2e}, sum(w_H) = {sum_w:.12f}, E-cons err = {cons_err:.2e}")
        print(f"    X_free: R_pns={adj['X'][0]:.4f}, r_g={adj['X'][idx_g]:.4f}, R_s^*={adj['X'][-1]:.4f}")
        print(f"    Sensitivity split: Cooling layer [R_pns, r_g] = {frac_cool*100:.2f}% | Gain layer [r_g, R_s^*] = {frac_gain*100:.2f}%")
        print(f"    Antesonic: max(c_s^2/v_esc^2) = {np.max(adj['cs2_vesc2']):.5f}, max(c_T^2/v_esc^2) = {np.max(adj['cT2_vesc2']):.5f}")
        print(f"    FEC diagnostics: tau_g = {tau_g:.5f}, Ltilde*tau_g = {Ltilde_taug:.4f}, kappa_tilde = {kappa_tilde:.4f}")
        print(f"    Fold curvatures: B_L = {B_L:.5f}, B_zz = {B_zz:.5f}, A_fold = {A_fold:.5f}")
        W_list = []
        for frac_r, tag in [(r_g_km/(Rs_c/1e5), "r_gain"), (0.50, "0.50Rs*"), (0.75, "0.75Rs*"), (0.85, "0.85Rs*")]:
            ic = np.argmin(np.abs(r_g_arr - frac_r * Rs_c))
            Wc = trapezoid(adj['w_tilde_H'][ic:], adj['z_grid'][ic:])
            W_list.append(f"{tag}({r_km[ic]:.1f}km,rho={adj['rho'][ic]:.2e}):{Wc*100:.2f}%")
        print("    W_cum: " + " | ".join(W_list))

    # Direct central-FD verification of the exact Adjoint Envelope Theorem on localized Gaussian heating bumps (Model A)
    print("\n  Adjoint Envelope Theorem verification (central FD, eps=1e-3, Model A):")
    L_A, Rs_A, adjA = results['A']['L_c'], results['A']['Rs_c'], results['A']['adj']
    eps_b = 1e-3
    for r0_km, sig_km, tag in [(50.0, 8.0, "Cooling layer (50 km)"),
                               (100.0, 15.0, "Inner gain layer (100 km)"),
                               (200.0, 25.0, "Outer gain layer (200 km)")]:
        bp = CCSNAccretionBVP(M_pns=1.4*M_SUN, R_pns=35e5, Mdot=0.3*M_SUN, use_nse=False,
                              q_mult_fn=lambda r, r0=r0_km*1e5, s=sig_km*1e5: 1.0 + eps_b*np.exp(-0.5*((r-r0)/s)**2))
        bm = CCSNAccretionBVP(M_pns=1.4*M_SUN, R_pns=35e5, Mdot=0.3*M_SUN, use_nse=False,
                              q_mult_fn=lambda r, r0=r0_km*1e5, s=sig_km*1e5: 1.0 - eps_b*np.exp(-0.5*((r-r0)/s)**2))
        Lp, _, _ = bp.find_fold_fast(L_A, Rs_A, tol=1e-9)
        Lm, _, _ = bm.find_fold_fast(L_A, Rs_A, tol=1e-9)
        dL_fd = (Lp - Lm) / (2.0 * L_A)
        pert = eps_b * np.exp(-0.5 * ((adjA['r_grid'] - r0_km*1e5) / (sig_km*1e5))**2)
        dL_adj = -simpson(adjA['w_tilde_H'] * pert, x=adjA['z_grid'])
        rel_err = abs(dL_fd - dL_adj) / abs(dL_fd)
        assert rel_err < 2e-4, f"Adjoint mismatch {rel_err}"
        print(f"    {tag:26s}: central FD = {dL_fd:+.8e}, adjoint = {dL_adj:+.8e}, rel_err = {rel_err:.2e}")

    # =========================================================================
    # SECTION 3: Adjoint-Resummed Nonlinear FFC Law & Radial Sign-Inversion (Thm 3)
    # =========================================================================
    print("\n[SECTION 3] Adjoint-Resummed Nonlinear FFC Shift (1/R_bar_H) & Radial Sign-Inversion (Theorem 3)")
    for key, use_nse, label in [('A', False, "Model A (X=1)"), ('B', True, "Model B (Saha NSE)")]:
        L_c, Rs_c, adj = results[key]['L_c'], results[key]['Rs_c'], results[key]['adj']
        r_g = results[key]['r_g_km'] * 1e5
        print(f"\n  --- {label}: Exact ELN-Conserving 3-Flavor FFC ---")
        # Global adjoint crossover Lambda_L^glob for Deep (R_pns), Gain (r_g), Outer (0.75 R_s^*)
        Lam_globs = {}
        for tag, r_ffc_v in [('deep', 0.0), ('gain', r_g), ('outer', 0.75*Rs_c)]:
            def adj_zero(Lam):
                bt = CCSNAccretionBVP(M_pns=1.4*M_SUN, R_pns=35e5, Mdot=0.3*M_SUN, use_nse=use_nse,
                                      Lambda_L=Lam, ffc_strength=1.0, ffc_mode='eln', r_ffc=r_ffc_v, ffc_width=0.0)
                RH = np.array([bt.q_plus_and_ratio(r, L_c, 1.0)[1] for r in adj['r_grid']])
                return trapezoid(adj['w_tilde_H'] * (RH - 1.0), adj['z_grid'])
            Lam_globs[tag] = brentq(adj_zero, 0.35, 0.80, xtol=1e-8)
        assert Lam_globs['deep'] > Lam_globs['gain'] > Lam_globs['outer']
        results[key]['Lam_globs'] = Lam_globs
        print(f"    Adjoint global bifurcation thresholds: Deep={Lam_globs['deep']:.5f} > Gain={Lam_globs['gain']:.5f} > Outer(0.75Rs*)={Lam_globs['outer']:.5f}")

        # Direct nonlinear BVP confirmation of Radial Sign-Inversion at Lambda_L = 0.5165!
        Lam_inv = 0.5165
        b_d = CCSNAccretionBVP(M_pns=1.4*M_SUN, R_pns=35e5, Mdot=0.3*M_SUN, use_nse=use_nse,
                               Lambda_L=Lam_inv, ffc_strength=1.0, ffc_mode='eln', r_ffc=0.0)
        b_g = CCSNAccretionBVP(M_pns=1.4*M_SUN, R_pns=35e5, Mdot=0.3*M_SUN, use_nse=use_nse,
                               Lambda_L=Lam_inv, ffc_strength=1.0, ffc_mode='eln', r_ffc=r_g, ffc_width=1.5e5)
        L_d, _, _ = b_d.find_fold_fast(L_c, Rs_c, tol=1e-8)
        L_g, _, _ = b_g.find_fold_fast(L_c, Rs_c, tol=1e-8)
        dL_d, dL_g = L_d / L_c - 1.0, L_g / L_c - 1.0
        assert dL_d > 0.0 and dL_g < 0.0, f"Expected radial sign inversion: {dL_d}, {dL_g}"
        print(f"    Radial Sign-Inversion at Lambda_L={Lam_inv:.4f}: Deep dL/L = {dL_d*100:+.4f}% (hinders) vs Gain dL/L = {dL_g*100:+.4f}% (helps)")

        # Nonlinear BVP vs Adjoint-Resummed (1/R_bar_H - 1) across Lambda_L in {0.35, 0.50, 0.65, 0.80}
        print("    Lam  | Deep NL vs 1/Rbar-1 (err)    | Gain NL vs 1/Rbar-1 (err)")
        for Lam in [0.35, 0.50, 0.65, 0.80]:
            cols = []
            for r_ffc_v, w_sm, max_pp in [(0.0, 0.0, 0.05), (r_g, 1.5e5, 0.50)]:
                b = CCSNAccretionBVP(M_pns=1.4*M_SUN, R_pns=35e5, Mdot=0.3*M_SUN, use_nse=use_nse,
                                     Lambda_L=Lam, ffc_strength=1.0, ffc_mode='eln', r_ffc=r_ffc_v, ffc_width=w_sm)
                RH = np.array([b.q_plus_and_ratio(r, L_c, 1.0)[1] for r in adj['r_grid']])
                Rbar = trapezoid(adj['w_tilde_H'] * RH, adj['z_grid'])
                dL_res = 1.0 / Rbar - 1.0
                L_f, _, _ = b.find_fold_fast(L_c * (1.0 + dL_res), Rs_c, tol=1e-7)
                dL_nl = L_f / L_c - 1.0
                err_pp = abs(dL_nl - dL_res) * 100.0
                assert err_pp < max_pp, f"Resummed error too large: {err_pp} pp"
                cols.append(f"{dL_nl*100:+6.2f}% vs {dL_res*100:+6.2f}% ({err_pp:4.2f}pp)")
            print(f"    {Lam:4.2f} | " + " | ".join(cols))

    # Shock-relative outer FFC (Wang & Burrows 2025a: r_ffc = xi_ffc * R_s) for Model B
    print("\n  Model B Shock-Relative Outer FFC (r_ffc = xi_ffc * R_s, Wang & Burrows 2025a):")
    L_B, Rs_B, adjB = results['B']['L_c'], results['B']['Rs_c'], results['B']['adj']
    for xi_ffc in [0.75, 0.85]:
        for Lam in [0.35, 0.80]:
            b = CCSNAccretionBVP(M_pns=1.4*M_SUN, R_pns=35e5, Mdot=0.3*M_SUN, use_nse=True,
                                 Lambda_L=Lam, ffc_strength=1.0, ffc_mode='eln', xi_ffc=xi_ffc, ffc_width=3.0e5)
            b._current_Rs = Rs_B
            RH = np.array([b.q_plus_and_ratio(r, L_B, 1.0)[1] for r in adjB['r_grid']])
            Rbar = trapezoid(adjB['w_tilde_H'] * RH, adjB['z_grid'])
            dL_res = 1.0 / Rbar - 1.0
            L_f, Rs_f, adj_f = b.find_fold_fast(L_B * (1.0 + dL_res), Rs_B, tol=1e-7)
            dL_nl = L_f / L_B - 1.0
            assert abs(adj_f['dB_dzs']) < 1e-6
            assert abs(dL_nl - dL_res) * 100.0 < 2.0
            print(f"    xi_ffc={xi_ffc:.2f}, Lam={Lam:.2f}: NL={dL_nl*100:+6.2f}% vs Resummed={dL_res*100:+6.2f}% (err={abs(dL_nl-dL_res)*100:.2f}pp, Rs*={Rs_f/1e5:.1f} km)")

    # =========================================================================
    # SECTION 4: Parameter Exponents, Blackbody EOS Sign-Reversal, Explodability
    #            Valley Convexity Bound & Fold-Bottleneck Scaling (Theorem 4)
    # =========================================================================
    print("\n[SECTION 4] Parameter Exponents, EOS Sign-Reversal, Valley Bound & Fold Bottleneck (Theorem 4)")
    for key, use_nse, label in [('A', False, "Model A"), ('B', True, "Model B (NSE)")]:
        bvp = results[key]['bvp']; L_c = results[key]['L_c']; Rs_c = results[key]['Rs_c']; adj = results[key]['adj']
        z_s = np.log(Rs_c / bvp.R_pns)
        psi_zs = adj['sol_adj'].sol(z_s)
        dpar = 1e-4

        def adj_exp(pname):
            kp = dict(M_pns=bvp.M_pns, R_pns=bvp.R_pns, Mdot=bvp.Mdot, use_nse=use_nse)
            km = dict(M_pns=bvp.M_pns, R_pns=bvp.R_pns, Mdot=bvp.Mdot, use_nse=use_nse)
            kp[pname] *= np.exp(dpar); km[pname] *= np.exp(-dpar)
            bp, bm = CCSNAccretionBVP(**kp), CCSNAccretionBVP(**km)
            rp, Tp, _ = bp.shock_jump(bp.R_pns * np.exp(z_s))
            rm, Tm, _ = bm.shock_jump(bm.R_pns * np.exp(z_s))
            dw2 = np.array([(np.log(rp)-np.log(rm))/(2*dpar), (np.log(Tp)-np.log(Tm))/(2*dpar), 0.0])
            integ = np.array([float(np.dot(adj['sol_adj'].sol(z),
                              (bp.rhs_log(z, adj['sol_fwd'].sol(z), L_c) - bm.rhs_log(z, adj['sol_fwd'].sol(z), L_c))/(2*dpar)))
                              for z in adj['z_grid']])
            return -(float(np.dot(psi_zs, dw2)) - simpson(integ, x=adj['z_grid'])) / adj['dB_dlnL']

        S_Mdot_adj = adj_exp('Mdot')
        S_M_adj = adj_exp('M_pns')
        S_R_adj = adj_exp('R_pns')
        df = 2e-3
        L_mp, _, _ = CCSNAccretionBVP(M_pns=bvp.M_pns, R_pns=bvp.R_pns, Mdot=bvp.Mdot*np.exp(df), use_nse=use_nse).find_fold_fast(L_c, Rs_c, tol=1e-7)
        L_mm, _, _ = CCSNAccretionBVP(M_pns=bvp.M_pns, R_pns=bvp.R_pns, Mdot=bvp.Mdot*np.exp(-df), use_nse=use_nse).find_fold_fast(L_c, Rs_c, tol=1e-7)
        S_Mdot_fd = np.log(L_mp / L_mm) / (2.0 * df)
        L_Mp, _, _ = CCSNAccretionBVP(M_pns=bvp.M_pns*np.exp(df), R_pns=bvp.R_pns, Mdot=bvp.Mdot, use_nse=use_nse).find_fold_fast(L_c, Rs_c, tol=1e-7)
        L_Mm, _, _ = CCSNAccretionBVP(M_pns=bvp.M_pns*np.exp(-df), R_pns=bvp.R_pns, Mdot=bvp.Mdot, use_nse=use_nse).find_fold_fast(L_c, Rs_c, tol=1e-7)
        S_M_fd = np.log(L_Mp / L_Mm) / (2.0 * df)
        L_Rp, _, _ = CCSNAccretionBVP(M_pns=bvp.M_pns, R_pns=bvp.R_pns*np.exp(df), Mdot=bvp.Mdot, use_nse=use_nse).find_fold_fast(L_c, Rs_c, tol=1e-7)
        L_Rm, _, _ = CCSNAccretionBVP(M_pns=bvp.M_pns, R_pns=bvp.R_pns*np.exp(-df), Mdot=bvp.Mdot, use_nse=use_nse).find_fold_fast(L_c, Rs_c, tol=1e-7)
        S_R_fd = np.log(L_Rp / L_Rm) / (2.0 * df)
        assert abs(S_Mdot_adj - S_Mdot_fd) < 2e-4 and abs(S_M_adj - S_M_fd) < 2e-4 and abs(S_R_adj - S_R_fd) < 5e-4

        # Turbulence check at alpha_turb = 0.14 (<Ma^2> ~ 0.30)
        b_t = CCSNAccretionBVP(M_pns=1.4*M_SUN, R_pns=35e5, Mdot=0.3*M_SUN, use_nse=use_nse, alpha_turb=0.14)
        L_t, Rs_t, _ = b_t.find_fold_fast(0.75 * L_c, 1.25 * Rs_c, tol=1e-7)
        print(f"  {label:13s}: S_Mdot={S_Mdot_adj:.5f} (FD {S_Mdot_fd:.5f}), S_M={S_M_adj:.5f} (FD {S_M_fd:.5f}), "
              f"S_R={S_R_adj:.5f} (FD {S_R_fd:.5f}), turb(a_t=0.14) dL/L={(L_t/L_c-1)*100:+.2f}%")

    # Blackbody-coupled critical curves & EOS PNS-contraction sign-reversal (SFHo R=30 km vs DD2 R=38 km)
    E_e0, E_eb0, E_x0 = 11.0, 13.5, 16.5
    L_ref, R_ref = 3.5e52, 35e5
    def solve_bb_fold(Mdot_msun, R_pns_km, use_nse, L_init=None, Rs_init=None):
        R_pns = R_pns_km * 1e5; Mdot = Mdot_msun * M_SUN
        L_cur = (7.25e52 if use_nse else 3.50e52) if L_init is None else L_init
        Rs_cur = (193e5 if use_nse else 283e5) if Rs_init is None else Rs_init
        for _ in range(12):
            sc = ((L_cur / L_ref) * (R_ref / R_pns)**2)**0.25
            b = CCSNAccretionBVP(M_pns=1.4*M_SUN, R_pns=R_pns, Mdot=Mdot,
                                 E_e=E_e0*sc, E_eb=E_eb0*sc, E_x=E_x0*sc, use_nse=use_nse)
            L_new, Rs_new, _ = b.find_fold_fast(L_cur, Rs_cur, tol=1e-7)
            if abs(L_new - L_cur) / L_cur < 1e-6:
                return L_new, Rs_new, E_e0 * sc
            L_cur = L_cur * (L_new / L_cur)**(2.0 / 3.0)
            Rs_cur = Rs_new
        return L_cur, Rs_cur, E_e0 * ((L_cur / L_ref) * (R_ref / R_pns)**2)**0.25

    S_Mdot_BB_map = {}
    S_R_BB_map = {}
    print("\n  Blackbody-coupled critical curves & EOS contraction (SFHo R=30 km vs DD2 R=38 km):")
    for key, use_nse, label in [('A', False, "Model A (X=1)"), ('B', True, "Model B (Saha NSE)")]:
        L0, Rs0, E0 = solve_bb_fold(0.30, 35.0, use_nse)
        Lp, _, _ = solve_bb_fold(0.30 * 1.03, 35.0, use_nse, L_init=L0, Rs_init=Rs0)
        Lm, _, _ = solve_bb_fold(0.30 * 0.97, 35.0, use_nse, L_init=L0, Rs_init=Rs0)
        s_md = np.log(Lp / Lm) / np.log(1.03 / 0.97)
        L_30, _, E_30 = solve_bb_fold(0.30, 30.0, use_nse, L_init=L0, Rs_init=Rs0)
        L_38, _, E_38 = solve_bb_fold(0.30, 38.0, use_nse, L_init=L0, Rs_init=Rs0)
        s_r = np.log(L_38 / L_30) / np.log(38.0 / 30.0)
        S_Mdot_BB_map[key] = s_md; S_R_BB_map[key] = s_r
        print(f"    {label:18s}: L_c^BB={L0/1e52:.4f}e52, Rs*={Rs0/1e5:.2f} km, <E_e>={E0:.2f} MeV, S_Mdot^BB={s_md:.4f}")
        print(f"      EOS 30->38 km: L_c^BB={L_30/1e52:.4f}e52 (<E_e>={E_30:.2f}) -> {L_38/1e52:.4f}e52 (<E_e>={E_38:.2f}), shift={(L_38/L_30-1)*100:+.2f}%, S_R^BB={s_r:+.4f}")
    assert S_R_BB_map['A'] < -0.5 and S_R_BB_map['B'] > 0.0, "Expected nuclear-dissociation sign reversal of S_R^BB"

    # Explodability Valley Convexity Theorem & Global Non-Asymptotic Flip-Window Bound
    s_B = S_Mdot_BB_map['B']
    curv_B = s_B * (1.0 - s_B)
    assert 0.0 < curv_B <= 0.25
    GM_R_Msun = G_NEWTON * 1.4 * M_SUN / 35e5 * M_SUN
    L_e_core, L_x_core, zeta_acc = 1.6e52, 1.8e52, 0.30
    Lam_B_deep = results['B']['Lam_globs']['deep']
    Lam_B_gain = results['B']['Lam_globs']['gain']
    Mdot_valley = (s_B / (1.0 - s_B)) * L_e_core / (zeta_acc * GM_R_Msun)
    Mdot_bif_deep = (L_x_core / Lam_B_deep - L_e_core) / (zeta_acc * GM_R_Msun)
    Mdot_bif_gain = (L_x_core / Lam_B_gain - L_e_core) / (zeta_acc * GM_R_Msun)
    ratio_bif_val = Mdot_bif_deep / Mdot_valley
    ratio_exact_formula = ((1.0 - s_B) / s_B) * (L_x_core / (Lam_B_deep * L_e_core) - 1.0)
    assert abs(ratio_bif_val - ratio_exact_formula) < 1e-12
    # Verify global non-asymptotic strict bound Mdot_+/Mdot_- > exp(4*sqrt(-2*ln(1-d))) > exp(4*sqrt(2d)) across (s, delta)
    for s_t in [0.10, 0.25, s_B, 0.50, 0.75, 0.90]:
        for d_t in [0.01, 0.05, 0.10, 0.25, 0.50]:
            f_dim = lambda x: (1.0 - s_t + s_t * np.exp(x)) * np.exp(-s_t * x) - 1.0 / (1.0 - d_t)
            x_l = brentq(f_dim, -200.0, 0.0, xtol=1e-13)
            x_h = brentq(f_dim, 0.0, 200.0, xtol=1e-13)
            assert np.exp(x_h - x_l) > np.exp(4.0 * np.sqrt(-2.0 * np.log(1.0 - d_t))) > np.exp(4.0 * np.sqrt(2.0 * d_t))
    print("\n  Explodability Valley & Global Non-Asymptotic Inter-Code Flip-Window Bound:")
    print(f"    s = S_Mdot^BB (Model B) = {s_B:.4f}, valley curvature s(1-s) = {curv_B:.5f} <= 1/4")
    print(f"    Mdot_valley = {Mdot_valley:.4f} M_sun/s, Mdot_bif (Deep/Gain) = {Mdot_bif_deep:.4f}/{Mdot_bif_gain:.4f} M_sun/s, Mdot_bif/Mdot_valley = {ratio_bif_val:.4f}")
    for delta in [0.05, 0.10]:
        b_tight = np.exp(4.0 * np.sqrt(-2.0 * np.log(1.0 - delta)))
        b_simple = np.exp(4.0 * np.sqrt(2.0 * delta))
        c_acc = zeta_acc * GM_R_Msun
        K_val = (L_e_core**(1.0 - s_B) * c_acc**s_B) / ((1.0 - delta) * (s_B**s_B) * ((1.0 - s_B)**(1.0 - s_B)))
        f_S = lambda md: (L_e_core + c_acc * md) / (K_val * md**s_B) - 1.0
        md_lo = brentq(f_S, 1e-4, Mdot_valley, xtol=1e-12)
        md_hi = brentq(f_S, Mdot_valley, 100.0, xtol=1e-12)
        nl_ratio = md_hi / md_lo
        assert nl_ratio > b_tight > b_simple
        print(f"    delta={delta*100:4.1f}%: strict global bounds > {b_tight:.3f}x (> {b_simple:.3f}x) | nonlinear root ratio = {nl_ratio:.3f}x [{md_lo:.3f}, {md_hi:.3f}] M_sun/s")

    # Universal eps^(-1/2) fold shock-sensitivity & Murphy-Dolence saddle-node bottleneck verification
    print("\n  Fold eps^(-1/2) Shock-Sensitivity & Saddle-Node Bottleneck Verification (Model B):")
    A_fold_B = results['B']['A_fold']
    for eps in [1e-4, 1e-3, 1e-2]:
        L_sub = L_B * (1.0 - eps)
        Rs_lo = Rs_B * np.exp(-3.5 * A_fold_B * np.sqrt(eps) - 0.1)
        Rs_eq = brentq(lambda Rs: results['B']['bvp'].integrate(Rs, L_sub, rtol=1e-11, atol=1e-13).y[2, -1] - 2.0/3.0,
                       Rs_lo, Rs_B, xtol=1e-8*Rs_B, rtol=1e-10)
        dz_ex = np.log(Rs_B / Rs_eq)
        dz_as = 2.0 * A_fold_B * np.sqrt(eps)
        adj_s = results['B']['bvp'].solve_adjoint(Rs_eq, L_sub, n_grid=300)
        slope_ex = -adj_s['dB_dlnL'] / adj_s['dB_dzs']
        slope_as = A_fold_B / np.sqrt(eps)
        if eps == 1e-4:
            assert abs(dz_ex / dz_as - 1.0) < 0.02 and abs(slope_ex / slope_as - 1.0) < 0.035
        print(f"    eps={eps:.4f}: Rs_eq={Rs_eq/1e5:7.3f} km, dz_ex/dz_as={dz_ex/dz_as:.5f}, slope_ex={slope_ex:7.3f} vs A_fold/sqrt(eps)={slope_as:7.3f}")

    v_acc_B = np.sqrt(2.0 * G_NEWTON * 1.4 * M_SUN / Rs_B)
    tau_adv_B = Rs_B / v_acc_B
    c2_norm = 1.0 / (4.0 * A_fold_B**2)
    dz_grid = np.linspace(-0.35, 0.35, 4000)
    for eps_sup in [0.01, 0.03, 0.05, 0.10, 0.20]:
        Psi_g = eps_sup + c2_norm * dz_grid**2
        t_quad = tau_adv_B * trapezoid(1.0 / (-1.0 + np.sqrt(1.0 + Psi_g)), dz_grid)
        t_as = (4.0 * tau_adv_B / np.sqrt(c2_norm * eps_sup)) * np.arctan(0.35 * np.sqrt(c2_norm / eps_sup))
        if eps_sup <= 0.05:
            assert abs(t_quad / t_as - 1.0) < 0.015
        print(f"    Bottleneck eps_sup={eps_sup:4.2f}: t_quad={t_quad*1e3:6.2f} ms vs t_asym={t_as*1e3:6.2f} ms (ratio={t_quad/t_as:.4f})")

    print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s.")

if __name__ == '__main__':
    main()
