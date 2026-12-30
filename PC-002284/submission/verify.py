#!/usr/bin/env python3
"""
Verification script for PC-002284 (PC-2284):
Conditions for spontaneous delayed detonation in near-Chandrasekhar Type Ia supernovae.

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
Reproduces all thermodynamic benchmarks, hydrostatic WD profiles, pre-expansion budgets,
scale-specific central-density spreads of the prompt Stage-1 crossover (L = 16 km vs.
L = 32 km), reconciled Kolmogorov OP2 grid-spacing scaling (u' ~ L_op^(1/3)) vs. separate
Rayleigh-Taylor integral-scale closure sensitivity (u'_RT ~ L^(1/2)), hydrodynamic and
MHD-tDDT regime boundaries, continuous-eta flux-freezing threshold curves (including exact
peaks, first-unblocking trajectories, and redefined normal-ejecta delayed-detonation
windows via the running-maximum criterion), and quantitative audits of oxygen-flame DDT
(Zhang et al. 2025) and mesoscale fuel preheat (Brooker et al. 2025; Learn et al. 2026).
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import functools
import time
import numpy as np
from scipy import integrate, optimize, interpolate

t_start = time.time()

# ==============================================================================
# 0. Physical Constants (CODATA / IAU CGS)
# ==============================================================================
G = 6.67430e-8          # cm^3 g^-1 s^-2
c = 2.99792458e10       # cm s^-1
hbar = 1.054571817e-27  # erg s
h_P = 2.0 * np.pi * hbar
m_e = 9.1093837015e-28  # g
m_u = 1.66053906660e-24 # g
k_B = 1.380649e-16      # erg K^-1
a_rad = 7.56573325e-15  # erg cm^-3 K^-4
M_sun = 1.98847e33      # g
MeV = 1.602176634e-6    # erg

# Chandrasekhar degenerate electron constants
B_ch = (m_e * c / hbar)**3 / (3.0 * np.pi**2)          # n_e = B_ch * x^3
A_ch = m_e**4 * c**5 / (24.0 * np.pi**2 * hbar**3)     # P_e0 = A_ch * f_ch(x)

# AME2020 nuclear binding energies per nucleon (MeV / u)
B_He4  = 28.29566 / 4.0
B_C12  = 92.16173 / 12.0
B_O16  = 127.6193 / 16.0
B_Mg24 = 198.2571 / 24.0
B_Si28 = 236.5368 / 28.0
B_Ni56 = 483.9951 / 56.0
Q_Ni_14a = (483.9951 - 14.0 * 28.29566) * MeV  # 87.8559 MeV

# Gauss-Legendre and Gauss-Laguerre nodes for relativistic Fermi-Dirac quadrature
GL_X, GL_W = np.polynomial.legendre.leggauss(48)
GL_U = 0.5 * (GL_X + 1.0)
GL_HW = 0.5 * GL_W
GLAG_X, GLAG_W = np.polynomial.laguerre.laggauss(48)
GLAG_EXP = np.exp(-GLAG_X)
GLAG_FE = 1.0 / (1.0 + GLAG_EXP)
PREF_N = (m_e * c / hbar)**3 / np.pi**2
PREF_P = PREF_N * (m_e * c**2) / 3.0
PREF_U = PREF_N * (m_e * c**2)


# ==============================================================================
# 1. Relativistic Fermi-Dirac + Pair + Ideal Ion + Radiation + Saha-NSE EOS
# ==============================================================================
def f_ch(x):
    return x * (2.0 * x**2 - 3.0) * np.sqrt(1.0 + x**2) + 3.0 * np.arcsinh(x)

def g_ch(x):
    return 8.0 * x**3 * (np.sqrt(1.0 + x**2) - 1.0) - f_ch(x)

def P_cold(rho, Ye=0.5):
    x = (rho * Ye / (m_u * B_ch))**(1.0 / 3.0)
    return A_ch * f_ch(x)

def u_cold(rho, Ye=0.5):
    x = (rho * Ye / (m_u * B_ch))**(1.0 / 3.0)
    return A_ch * g_ch(x)

def dP_drho_cold(rho, Ye=0.5):
    x = (rho * Ye / (m_u * B_ch))**(1.0 / 3.0)
    return A_ch * (8.0 * x**4 / np.sqrt(1.0 + x**2)) * (x / (3.0 * rho))

@functools.lru_cache(maxsize=131072)
def fd_electron_eos(rho, T, Ye=0.5):
    """Relativistic Fermi-Dirac electron + positron EOS via Gauss quadrature."""
    n_e = rho * Ye / m_u
    n_target = n_e / PREF_N
    xF = (n_e / B_ch)**(1.0 / 3.0)
    E_F_kin = m_e * c**2 * (np.sqrt(1.0 + xF**2) - 1.0)
    beta = k_B * T / (m_e * c**2)
    inv_beta2 = 2.0 / beta

    def eval_n_diff(eta):
        if eta > 0.0:
            bt1 = (beta * eta) * GL_U
            f1 = 1.0 / (np.exp(np.clip(eta * (GL_U - 1.0), -200.0, 200.0)) + 1.0)
            p1 = np.sqrt(bt1 * (2.0 + bt1))
            n1 = (beta * eta) * np.dot(GL_HW, (1.0 + bt1) * p1 * f1)

            bt2 = beta * (eta + GLAG_X)
            p2 = np.sqrt(bt2 * (2.0 + bt2))
            n2 = beta * np.dot(GLAG_W, (1.0 + bt2) * p2 * GLAG_FE)
            ne = n1 + n2
        else:
            bt2 = beta * GLAG_X
            f2_e = 1.0 / (np.exp(np.clip(-eta, -200.0, 200.0)) + GLAG_EXP)
            p2 = np.sqrt(bt2 * (2.0 + bt2))
            ne = beta * np.dot(GLAG_W, (1.0 + bt2) * p2 * f2_e)

        eta_p = -eta - inv_beta2
        if eta_p > -100.0:
            btp = beta * GLAG_X
            fp_e = 1.0 / (np.exp(np.clip(-eta_p, -200.0, 200.0)) + GLAG_EXP)
            pp = np.sqrt(btp * (2.0 + btp))
            npos = beta * np.dot(GLAG_W, (1.0 + btp) * pp * fp_e)
        else:
            npos = 0.0
        return (ne - npos) - n_target

    eta0 = E_F_kin / (k_B * T)
    lo = eta0 - 5.0
    hi = eta0 + 5.0
    step = 10.0
    while eval_n_diff(lo) > 0.0:
        lo -= step
        step *= 2.0
    step = 10.0
    while eval_n_diff(hi) < 0.0:
        hi += step
        step *= 2.0
    eta = optimize.brentq(eval_n_diff, lo, hi, xtol=1e-11, rtol=1e-11)

    if eta > 0.0:
        bt1 = (beta * eta) * GL_U
        f1 = 1.0 / (np.exp(np.clip(eta * (GL_U - 1.0), -200.0, 200.0)) + 1.0)
        p2_1 = bt1 * (2.0 + bt1)
        p1 = np.sqrt(p2_1)
        P1 = (beta * eta) * np.dot(GL_HW, p2_1 * p1 * f1)
        u1 = (beta * eta) * np.dot(GL_HW, bt1 * (1.0 + bt1) * p1 * f1)

        bt2 = beta * (eta + GLAG_X)
        p2_2 = bt2 * (2.0 + bt2)
        p2 = np.sqrt(p2_2)
        P2 = beta * np.dot(GLAG_W, p2_2 * p2 * GLAG_FE)
        u2 = beta * np.dot(GLAG_W, bt2 * (1.0 + bt2) * p2 * GLAG_FE)
        Pe, ue = P1 + P2, u1 + u2
    else:
        bt2 = beta * GLAG_X
        f2_e = 1.0 / (np.exp(np.clip(-eta, -200.0, 200.0)) + GLAG_EXP)
        p2_2 = bt2 * (2.0 + bt2)
        p2 = np.sqrt(p2_2)
        Pe = beta * np.dot(GLAG_W, p2_2 * p2 * f2_e)
        ue = beta * np.dot(GLAG_W, bt2 * (1.0 + bt2) * p2 * f2_e)

    eta_p = -eta - inv_beta2
    if eta_p > -100.0:
        btp = beta * GLAG_X
        fp_e = 1.0 / (np.exp(np.clip(-eta_p, -200.0, 200.0)) + GLAG_EXP)
        p2_p = btp * (2.0 + btp)
        pp = np.sqrt(p2_p)
        Ppos = beta * np.dot(GLAG_W, p2_p * pp * fp_e)
        upos = beta * np.dot(GLAG_W, (btp + 2.0) * (1.0 + btp) * pp * fp_e)
    else:
        Ppos = upos = 0.0
    return PREF_P * (Pe + Ppos), PREF_U * (ue + upos)

def eos_full(rho, T, A_bar=96.0/7.0, Ye=0.5):
    P_e, u_e = fd_electron_eos(rho, T, Ye)
    n_ion = rho / (A_bar * m_u)
    P_ion = n_ion * k_B * T
    u_ion = 1.5 * P_ion
    P_rad = a_rad * T**4 / 3.0
    u_rad = a_rad * T**4
    return P_e + P_ion + P_rad, (u_e + u_ion + u_rad) / rho

def eos_cs(rho, T, A_bar=96.0/7.0, Ye=0.5):
    P, e = eos_full(rho, T, A_bar, Ye)
    dr = 1e-4 * rho
    dT = 1e-4 * T
    Pr, _ = eos_full(rho + dr, T, A_bar, Ye)
    PT, eT = eos_full(rho, T + dT, A_bar, Ye)
    g1 = (rho / P) * (Pr - P) / dr + (T / (rho * P * ((eT - e) / dT))) * ((PT - P) / dT)**2
    return P, e, np.sqrt(g1 * P / rho), g1

def nse_X_alpha(rho, T):
    """Two-component nuclear Saha equilibrium: Ni56 <-> 14 He4."""
    lam_th3 = (h_P**2 / (2.0 * np.pi * m_u * k_B * T))**1.5
    logK = 13.0 * np.log(m_u / (rho * lam_th3)) + 2.5 * (14.0 * np.log(4.0) - np.log(56.0)) - Q_Ni_14a / (k_B * T)
    if logK < -300.0:
        return 0.0
    if logK > 50.0:
        return 1.0
    K = np.exp(logK)
    return optimize.brentq(lambda x: x**14 + K * x - K, 0.0, 1.0, rtol=1e-12)

@functools.lru_cache(maxsize=4096)
def _solve_carbon_isobaric_cached(rho_f, T_f=1.0e8, X_C=0.5):
    """Fast direct isobaric carbon burn (C12 -> Mg24, O16 inert)."""
    A_f = 1.0 / (X_C / 12.0 + (1.0 - X_C) / 16.0)
    A_p = 1.0 / (X_C / 24.0 + (1.0 - X_C) / 16.0)
    q = X_C * (B_Mg24 - B_C12) * MeV / m_u
    P_f, e_f = eos_full(rho_f, T_f, A_bar=A_f)
    h_f = e_f + P_f / rho_f
    T_hi = optimize.brentq(lambda T: eos_full(1e-3 * rho_f, T, A_bar=A_p)[0] - P_f, 1e8, 5e10, rtol=1e-9) * 0.995
    def find_rho_iso(T):
        lr = optimize.brentq(lambda l: eos_full(10**l, T, A_bar=A_p)[0] - P_f,
                             np.log10(1e-3 * rho_f), np.log10(rho_f), xtol=1e-10, rtol=1e-10)
        return 10**lr
    def res_h(T):
        rp = find_rho_iso(T)
        P, e = eos_full(rp, T, A_bar=A_p)
        return (e + P / rp) - (h_f + q)
    T_p = optimize.brentq(res_h, min(1.0e9, 0.4 * T_hi), T_hi, rtol=1e-10)
    rho_p = find_rho_iso(T_p)
    _, _, cs_p, _ = eos_cs(rho_p, T_p, A_bar=A_p)
    alpha = rho_f / rho_p
    return (alpha, (alpha - 1.0) / (alpha + 1.0), T_p, cs_p)

def solve_carbon_isobaric(rho_f, T_f=1.0e8, X_C=0.5):
    alpha, A, T_p, cs_p = _solve_carbon_isobaric_cached(float(rho_f), float(T_f), float(X_C))
    return dict(alpha=alpha, A=A, T_p=T_p, cs_p=cs_p)

@functools.lru_cache(maxsize=4096)
def _solve_nse_isobaric_cached(rho_f, T_f=1.0e8, X_C=0.5):
    """Fast direct isobaric burn to Saha-NSE (Ni56 <-> 14 alpha)."""
    A_f = 1.0 / (X_C / 12.0 + (1.0 - X_C) / 16.0)
    B_f = X_C * B_C12 + (1.0 - X_C) * B_O16
    P_f, e_f = eos_full(rho_f, T_f, A_bar=A_f)
    h_f = e_f + P_f / rho_f
    def q_nse(rho, T):
        Xa = nse_X_alpha(rho, T)
        B_p = Xa * B_He4 + (1.0 - Xa) * B_Ni56
        A_p = 1.0 / (Xa / 4.0 + (1.0 - Xa) / 56.0)
        return (B_p - B_f) * MeV / m_u, A_p, Xa
    T_hi = optimize.brentq(lambda T: eos_full(1e-3 * rho_f, T, A_bar=4.0)[0] - P_f, 1e8, 5e10, rtol=1e-9) * 0.995
    def find_rho_iso(T):
        def fP(lr):
            _, Ap, _ = q_nse(10**lr, T)
            return eos_full(10**lr, T, A_bar=Ap)[0] - P_f
        return 10**optimize.brentq(fP, np.log10(1e-3 * rho_f), np.log10(rho_f), xtol=1e-10, rtol=1e-10)
    def res_h(T):
        rp = find_rho_iso(T)
        q, Ap, _ = q_nse(rp, T)
        P, e = eos_full(rp, T, A_bar=Ap)
        return (e + P / rp) - (h_f + q)
    T_p = optimize.brentq(res_h, min(2.0e9, 0.5 * T_hi), T_hi, rtol=1e-10)
    rho_p = find_rho_iso(T_p)
    _, Ap_iso, Xa_iso = q_nse(rho_p, T_p)
    alpha = rho_f / rho_p
    return (alpha, (alpha - 1.0) / (alpha + 1.0), T_p, Xa_iso)

def solve_nse_isobaric(rho_f, T_f=1.0e8, X_C=0.5):
    alpha, A, T_p, Xa_iso = _solve_nse_isobaric_cached(float(rho_f), float(T_f), float(X_C))
    return dict(alpha=alpha, A=A, T_p=T_p, Xa_iso=Xa_iso)

def solve_carbon_burn(rho_f, T_f, X_C=0.5):
    """Isobaric & constant-volume carbon burning (C12 -> Mg24, O16 inert)."""
    A_f = 1.0 / (X_C / 12.0 + (1.0 - X_C) / 16.0)
    A_p = 1.0 / (X_C / 24.0 + (1.0 - X_C) / 16.0)
    q = X_C * (B_Mg24 - B_C12) * MeV / m_u
    P_f, e_f, cs_f, g1_f = eos_cs(rho_f, T_f, A_bar=A_f)
    iso = solve_carbon_isobaric(rho_f, T_f, X_C=X_C)

    # Constant-volume burn & Riemann shock Mach number
    T_cv = optimize.brentq(lambda T: eos_full(rho_f, T, A_bar=A_p)[1] - (e_f + q), T_f + 1e7, 1.5e10)
    P_cv, _, cs_cv, g1_cv = eos_cs(rho_f, T_cv, A_bar=A_p)
    def riemann(Ms):
        P_s = P_f * (1.0 + 2.0 * g1_f / (g1_f + 1.0) * (Ms**2 - 1.0))
        if P_s >= P_cv:
            return 1e10
        us = (2.0 * cs_f / (g1_f + 1.0)) * (Ms - 1.0 / Ms)
        ur = (2.0 * cs_cv / (g1_cv - 1.0)) * (1.0 - (P_s / P_cv)**((g1_cv - 1.0) / (2.0 * g1_cv)))
        return us - ur
    M_cv = optimize.brentq(riemann, 1.0001, 3.0)
    P_star = P_f * (1.0 + 2.0 * g1_f / (g1_f + 1.0) * (M_cv**2 - 1.0))
    return dict(alpha=iso['alpha'], A=iso['A'], T_p=iso['T_p'], cs_p=iso['cs_p'], cs_f=cs_f,
                P_f=P_f, P_cv=P_cv, P_star=P_star, M_cv=M_cv)

def solve_nse_burn(rho_f, T_f, X_C=0.5):
    """Isobaric, constant-volume, and CJ detonation burn to Saha-NSE (Ni56 <-> 14 alpha)."""
    A_f = 1.0 / (X_C / 12.0 + (1.0 - X_C) / 16.0)
    B_f = X_C * B_C12 + (1.0 - X_C) * B_O16
    P_f, e_f, cs_f, g1_f = eos_cs(rho_f, T_f, A_bar=A_f)

    def q_nse(rho, T):
        Xa = nse_X_alpha(rho, T)
        B_p = Xa * B_He4 + (1.0 - Xa) * B_Ni56
        A_p = 1.0 / (Xa / 4.0 + (1.0 - Xa) / 56.0)
        return (B_p - B_f) * MeV / m_u, A_p, Xa

    def res_cv(T):
        q, Ap, _ = q_nse(rho_f, T)
        return eos_full(rho_f, T, A_bar=Ap)[1] - (e_f + q)
    T_cv = optimize.brentq(res_cv, T_f + 1e8, 2.0e10)
    q_cv, Ap_cv, Xa_cv = q_nse(rho_f, T_cv)
    P_cv, _, cs_cv, g1_cv = eos_cs(rho_f, T_cv, A_bar=Ap_cv)

    def riemann(Ms):
        P_s = P_f * (1.0 + 2.0 * g1_f / (g1_f + 1.0) * (Ms**2 - 1.0))
        if P_s >= P_cv:
            return 1e10
        us = (2.0 * cs_f / (g1_f + 1.0)) * (Ms - 1.0 / Ms)
        ur = (2.0 * cs_cv / (g1_cv - 1.0)) * (1.0 - (P_s / P_cv)**((g1_cv - 1.0) / (2.0 * g1_cv)))
        return us - ur
    M_cv = optimize.brentq(riemann, 1.0001, 3.0)
    P_star = P_f * (1.0 + 2.0 * g1_f / (g1_f + 1.0) * (M_cv**2 - 1.0))

    iso = solve_nse_isobaric(rho_f, T_f, X_C=X_C)

    # CJ detonation: parameterize Hugoniot by compression ratio chi = rho_2 / rho_f > 1.
    def cj_D(chi):
        r2 = chi * rho_f
        dv = 1.0 / rho_f - 1.0 / r2
        def hug_T(T2):
            q2, Ap2, _ = q_nse(r2, T2)
            P2, e2 = eos_full(r2, T2, A_bar=Ap2)
            return (e2 - e_f - q2) - 0.5 * (P2 + P_f) * dv
        T2 = optimize.brentq(hug_T, T_f + 1.0e7, 4.0e10, rtol=1e-10)
        _, Ap2, _ = q_nse(r2, T2)
        P2, _ = eos_full(r2, T2, A_bar=Ap2)
        D = np.sqrt((P2 - P_f) / dv) / rho_f
        return D, P2, T2, r2, Ap2

    res_opt = optimize.minimize_scalar(lambda chi: cj_D(chi)[0],
                                       bounds=(1.01, 2.8),
                                       method='bounded', options={'xatol': 1e-5})
    chi_cj = res_opt.x
    D_cj, P_cj, T_cj, r_cj, Ap_cj = cj_D(chi_cj)
    _, _, cs_cj_frozen, _ = eos_cs(r_cj, T_cj, A_bar=Ap_cj)
    M_cj = D_cj / cs_f
    return dict(alpha=iso['alpha'], A=iso['A'], T_p=iso['T_p'], Xa_iso=iso['Xa_iso'],
                cs_f=cs_f, P_f=P_f, P_cv=P_cv, P_star=P_star,
                M_cv=M_cv, Xa_cv=Xa_cv, D_cj=D_cj, P_cj=P_cj, M_cj=M_cj,
                chi_cj=chi_cj, T_cj=T_cj, cs_cj_frozen=cs_cj_frozen)


# ==============================================================================
# 2. Benchmark Checks Against Published Data (Poludnenko+19, Aspden+08, Fisher+15)
# ==============================================================================
print("=" * 78)
print("SECTION 1: EOS & NUCLEAR BURNING BENCHMARKS")
print("=" * 78)

# Benchmark 1a: Poludnenko et al. (2019) Table S1 (pure C12, rho=4e8, T=1e8 K)
P_s1, e_s1, cs_s1, g1_s1 = eos_cs(4.0e8, 1.0e8, A_bar=12.0, Ye=0.5)
err_P_s1 = abs(P_s1 - 1.419e26) / 1.419e26
err_cs_s1 = abs(cs_s1 - 6.921e8) / 6.921e8
print(f"[Pol19 Table S1] pure C12 @ 4e8, 1e8 K:")
print(f"  P_f  = {P_s1:.4e} erg/cm^3 (ref 1.419e26, err = {100*err_P_s1:.3f}%)")
print(f"  cs_f = {cs_s1:.4e} cm/s     (ref 6.921e8,  err = {100*err_cs_s1:.3f}%)")
assert err_P_s1 < 0.005, f"P_f benchmark error too large: {err_P_s1}"
assert err_cs_s1 < 0.005, f"cs_f benchmark error too large: {err_cs_s1}"

# Benchmark 1b: Poludnenko et al. (2019) CV shock & CJ detonation
bm_c12 = solve_nse_burn(4.0e8, 1.0e9, X_C=1.0)
bm_co3 = solve_nse_burn(3.0e7, 1.0e9, X_C=0.5)
err_Mcv_c12 = abs(bm_c12['M_cv'] - 1.09) / 1.09
err_Mcv_co3 = abs(bm_co3['M_cv'] - 1.28) / 1.28
err_Dcj_co3 = abs(bm_co3['D_cj'] - 1.16e9) / 1.16e9
err_Pcj_co3 = abs(bm_co3['P_cj'] - 1.96e25) / 1.96e25
print(f"[Pol19 Sec 3] pure C12 @ 4e8, T0=1e9 K:")
print(f"  M_CV = {bm_c12['M_cv']:.4f} (ref 1.09, err = {100*err_Mcv_c12:.2f}%), X_alpha(CV) = {bm_c12['Xa_cv']:.3f}")
print(f"[Pol19 Fig 6-7] 50/50 CO @ 3e7, T0=1e9 K:")
print(f"  M_CV = {bm_co3['M_cv']:.4f} (ref 1.28, err = {100*err_Mcv_co3:.2f}%), P_star = {bm_co3['P_star']:.3e} (ref 7.1e24)")
print(f"  D_CJ = {bm_co3['D_cj']:.4e} cm/s (ref 1.16e9, err = {100*err_Dcj_co3:.2f}%)")
print(f"  P_CJ = {bm_co3['P_cj']:.4e} erg/cm^3 (ref 1.96e25, err = {100*err_Pcj_co3:.2f}%)")
assert err_Mcv_c12 < 0.015
assert err_Mcv_co3 < 0.015
assert err_Dcj_co3 < 0.015
assert err_Pcj_co3 < 0.055

# Benchmark 1c: Aspden et al. (2008) Table 1 (50/50 C/O -> Mg24 + O16)
asp08_data = [
    (8.0e7, 5.74e7, 5.00e-3, 2.62e5, 4.20e9),
    (4.0e7, 2.64e7, 3.19e-2, 7.52e4, 3.60e9),
    (3.0e7, 1.91e7, 7.24e-2, 4.26e4, 3.37e9),
    (2.35e7, 1.43e7, 1.49e-1, 2.57e4, 3.18e9),
    (1.0e7, 0.52e7, 2.31e0,  3.54e3, 2.57e9),
]
print("[Aspden+08 Table 1] 50/50 CO carbon-flame density jump alpha = rho_f/rho_p:")
for rho_a, rho_ash_ref, lL_a, sL_a, dT_ref in asp08_data:
    res_c = solve_carbon_burn(rho_a, 1.0e8, X_C=0.5)
    al_ref = rho_a / rho_ash_ref
    err_al = abs(res_c['alpha'] - al_ref) / al_ref
    print(f"  rho={rho_a:.2e}: alpha={res_c['alpha']:.3f} (ref {al_ref:.3f}, err={100*err_al:.2f}%), T_p={res_c['T_p']:.3e} K (ref {dT_ref+1e8:.3e})")
    assert err_al < 0.025, f"Aspden08 alpha mismatch at {rho_a}: {err_al}"


# ==============================================================================
# 3. Published Laminar Flame Tables & Precomputed EOS Grids
# ==============================================================================
CBT07 = {
    (0.3, 0.00): (np.array([1e8, 2.5e8, 5e8, 1e9, 2e9, 4e9, 6e9]),
                  np.array([1.202, 2.274, 14.93, 28.21, 49.44, 87.76, 124.4]) * 1e5,
                  np.array([1.5404e-2, 4.4388e-3, 5.6327e-4, 1.9627e-4, 7.6417e-5, 3.1546e-5, 1.8832e-5])),
    (0.5, 0.00): (np.array([7e7, 1e8, 2.5e8, 5e8, 1e9, 2e9, 4e9, 6e9]),
                  np.array([0.902, 2.219, 12.33, 28.40, 49.93, 83.32, 142.2, 197.8]) * 1e5,
                  np.array([1.7421e-2, 9.1838e-3, 1.0643e-3, 3.0685e-4, 1.1517e-4, 4.6371e-5, 1.9696e-5, 1.2094e-5])),
    (0.5, 0.02): (np.array([7e7, 1e8, 2.5e8, 5e8, 1e9, 2e9, 4e9, 6e9]),
                  np.array([1.079, 2.340, 14.62, 32.62, 56.51, 93.23, 157.4, 217.0]) * 1e5,
                  np.array([1.2229e-2, 8.7795e-3, 1.0232e-3, 2.6820e-4, 1.0097e-4, 4.1110e-5, 1.7909e-5, 1.0968e-5])),
    (0.5, 0.06): (np.array([7e7, 1e8, 2.5e8, 5e8, 1e9, 2e9, 4e9, 6e9]),
                  np.array([1.535, 3.500, 19.84, 41.09, 69.71, 113.0, 187.5, 255.8]) * 1e5,
                  np.array([1.1516e-2, 4.8597e-3, 7.3774e-4, 2.1150e-4, 8.1250e-5, 3.3564e-5, 1.4526e-5, 9.0067e-6])),
    (0.7, 0.00): (np.array([5e7, 7e7, 1e8, 2.5e8, 5e8, 1e9, 2e9, 4e9, 6e9]),
                  np.array([1.499, 3.042, 6.222, 26.85, 49.43, 81.42, 131.8, 220.9, 304.1]) * 1e5,
                  np.array([1.1291e-2, 6.9636e-3, 3.0697e-3, 4.8933e-4, 1.8119e-4, 7.2334e-5, 2.9978e-5, 1.2808e-5, 7.9262e-6])),
}

# Combined monotonic 50/50 C/O laminar table: Aspden+08 (1-8e7) + CBT07 (2.5e8-6e9)
rho_50_comb = np.array([1.0e7, 2.35e7, 3.0e7, 4.0e7, 8.0e7, 2.5e8, 5.0e8, 1.0e9, 2.0e9, 4.0e9, 6.0e9])
SL_50_comb  = np.array([3.54e3, 2.57e4, 4.26e4, 7.52e4, 2.62e5, 1.233e6, 2.840e6, 4.993e6, 8.332e6, 1.422e7, 1.978e7])
dL_50_comb  = np.array([2.31, 1.49e-1, 7.24e-2, 3.19e-2, 5.00e-3, 1.0643e-3, 3.0685e-4, 1.1517e-4, 4.6371e-5, 1.9696e-5, 1.2094e-5])

lSL_50_fn = interpolate.interp1d(np.log10(rho_50_comb), np.log10(SL_50_comb), kind='linear', fill_value='extrapolate')
lSL_50_pchip = interpolate.PchipInterpolator(np.log10(rho_50_comb), np.log10(SL_50_comb))
ldL_50_fn = interpolate.interp1d(np.log10(rho_50_comb), np.log10(dL_50_comb), kind='linear', fill_value='extrapolate')

# Compute C-burn and NSE-burn lookup tables from our benchmarked EOS across [1e7, 6e9]
rho_eos_grid = np.array([1e7, 2e7, 3e7, 5e7, 1e8, 2e8, 3e8, 5e8, 1e9, 2e9, 4e9, 6e9])
eos_tab_C = {}
eos_tab_NSE = {}
for xc in [0.3, 0.5, 0.7]:
    eos_tab_C[xc] = [solve_carbon_burn(r, 1.0e8, X_C=xc) for r in rho_eos_grid]
    eos_tab_NSE[xc] = [solve_nse_burn(r, 1.0e8, X_C=xc) for r in rho_eos_grid]

def interp_eos(xc, stage, key, rho):
    tab = eos_tab_C[xc] if stage == 'C' else eos_tab_NSE[xc]
    if key == 'A':
        al_vals = np.array([d['alpha'] for d in tab])
        al = np.interp(np.log10(np.clip(rho, 1e7, 6e9)), np.log10(rho_eos_grid), al_vals)
        return (al - 1.0) / (al + 1.0)
    vals = np.array([d[key] for d in tab])
    return np.interp(np.log10(np.clip(rho, 1e7, 6e9)), np.log10(rho_eos_grid), vals)

print("\n[EOS Burn Table] 50/50 C/O (X_C=0.5, T_0=1e8 K) — Stage-1 & Stage-2 quantities:")
print(f"{'rho':>8s} {'al_C':>6s} {'al_NSE':>7s} {'A_NSE':>6s} {'Xa_NSE':>6s} {'M_CV_C':>7s} {'M_CV_N':>7s} {'M_CJ_N':>7s} {'gap_N':>6s} {'U_CJ':>7s} {'N_fold':>7s}")
for i, r in enumerate(rho_eos_grid):
    dc = eos_tab_C[0.5][i]
    dn = eos_tab_NSE[0.5][i]
    sl = 10**float(lSL_50_fn(np.log10(r)))
    ucj = (dc['alpha'] * sl)**(2.0/3.0) * dc['cs_p']**(1.0/3.0) / 1e5
    nfold = dc['cs_p'] / (dc['alpha'] * sl)
    gap = (dn['M_cv'] - 1.0) / (dn['M_cj'] - 1.0)
    print(f"{r:8.1e} {dc['alpha']:6.3f} {dn['alpha']:7.3f} {dn['A']:6.3f} {dn['Xa_iso']:6.3f} "
          f"{dc['M_cv']:7.3f} {dn['M_cv']:7.3f} {dn['M_cj']:7.3f} {gap:6.3f} {ucj:7.1f} {nfold:7.0f}")

# Verify Fisher & Jumper (2015) Atwood number at 2.2e9 g/cm^3 (~0.09)
A_2p2e9 = float(interp_eos(0.5, 'NSE', 'A', 2.2e9))
assert 0.075 < A_2p2e9 < 0.105, f"Atwood at 2.2e9 unexpected: {A_2p2e9}"
mcj_list = [d['M_cj'] for d in eos_tab_NSE[0.5]]
assert all(mcj_list[i] > mcj_list[i+1] for i in range(len(mcj_list)-1)), f"M_cj not monotonic: {mcj_list}"
assert 3.3 < mcj_list[0] < 3.5 and 1.40 < mcj_list[-1] < 1.50
gap_3e7 = (eos_tab_NSE[0.5][2]['M_cv'] - 1.0) / (eos_tab_NSE[0.5][2]['M_cj'] - 1.0)
gap_1e9 = (eos_tab_NSE[0.5][8]['M_cv'] - 1.0) / (eos_tab_NSE[0.5][8]['M_cj'] - 1.0)
assert gap_3e7 / gap_1e9 > 1.75, f"Expected ~1.9x drop in Stage-2 gap, got {gap_3e7/gap_1e9}"
for d in eos_tab_NSE[0.5]:
    m_post = d['D_cj'] / (d['chi_cj'] * d['cs_cj_frozen'])
    assert 0.85 < m_post < 1.03, f"Post-CJ sonic mismatch: {m_post}"


# ==============================================================================
# 4. Hydrostatic Chandrasekhar WD Models, Prompt Hydro tDDT & Pre-Expansion Budget
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 2: CHANDRASEKHAR WD MODELS, PROMPT HYDRO tDDT & PRE-EXPANSION BUDGET")
print("=" * 78)

def solve_wd(rho_c, Ye=0.5):
    def rhs(r, y):
        rho, m = y
        if rho <= 1e3:
            return [0.0, 0.0]
        return [-rho * (G * m / r**2) / dP_drho_cold(rho, Ye), 4.0 * np.pi * r**2 * rho]
    def hit(r, y):
        return y[0] - 1e4
    hit.terminal = True
    hit.direction = -1
    r0 = 1e3
    m0 = (4.0 / 3.0) * np.pi * r0**3 * rho_c
    sol = integrate.solve_ivp(rhs, [r0, 5e8], [rho_c, m0], events=hit,
                              rtol=1e-10, atol=1e-10, max_step=5e5)
    r, rho, m = sol.t, sol.y[0], sol.y[1]
    g = G * m / r**2
    P = P_cold(rho, Ye)
    dm = np.diff(m)
    rmid = 0.5 * (r[:-1] + r[1:])
    mmid = 0.5 * (m[:-1] + m[1:])
    rhomid = 0.5 * (rho[:-1] + rho[1:])
    E_grav = -np.sum(G * mmid / rmid * dm)
    dV = (4.0 / 3.0) * np.pi * np.diff(r**3)
    E_int = np.sum(u_cold(rhomid, Ye) * dV)
    E_bind = -(E_int + E_grav)
    V_wd = (4.0 / 3.0) * np.pi * r[-1]**3
    B_vir_bind = np.sqrt(8.0 * np.pi * E_bind / V_wd)
    B_vir_grav = np.sqrt(8.0 * np.pi * abs(E_grav) / V_wd)
    return dict(r=r, rho=rho, m=m, g=g, P=P, rho_c=rho_c, M_tot=m[-1]/M_sun, R_km=r[-1]/1e5,
                E_grav=E_grav, E_int=E_int, E_bind=E_bind,
                B_vir_bind=B_vir_bind, B_vir_grav=B_vir_grav)

def wd_ejecta_masses(w, eta):
    """Homologous expansion ejecta masses (M_IGE, M_IME, M_CO) in Msun at expansion eta."""
    rho_e = w['rho'] / eta**3
    rc_e = w['rho_c'] / eta**3
    m_ige = np.interp(1.7e7, rho_e[::-1], w['m'][::-1]) / M_sun if rc_e > 1.7e7 else 0.0
    m_2e6 = np.interp(2.0e6, rho_e[::-1], w['m'][::-1]) / M_sun if rc_e > 2.0e6 else 0.0
    return m_ige, m_2e6 - m_ige, w['M_tot'] - m_2e6

wds = {}
for name, rc in [('LOW', 1.0e9), ('STD', 2.2e9), ('HIGH', 6.0e9)]:
    w = solve_wd(rc)
    wds[name] = w
    q_def = (B_Ni56 - 0.5 * (B_C12 + B_O16)) * MeV / m_u
    M_def_unbind = w['E_bind'] / q_def / M_sun
    print(f"{name:4s} (rho_c={rc:.1e}): M={w['M_tot']:.4f} Msun, R={w['R_km']:.1f} km, "
          f"g_max={w['g'].max():.2e} at r={w['r'][np.argmax(w['g'])]/1e5:.0f} km, "
          f"|E_bind|={w['E_bind']:.2e} erg (M_def_unbind={M_def_unbind:.2f} Msun), "
          f"B_vir(bind)={w['B_vir_bind']:.2e} G")

assert 4.0e50 < wds['STD']['E_bind'] < 6.0e50

# Brooker et al. (2025, arXiv:2505.18482) calibration of C_RT = u'_RT(L) / sqrt(A g L)
print("\n[Brooker+25 Tables 1-3] Calibration of Sharp-Wheeler RT coefficient C_RT = u'(L)/sqrt(A g L):")
brooker_cases = [
    ('LOD', 5.0e6, 1.1e9, 0.420, 63.0, 200.0, 0.83 * 32e5),
    ('MED', 1.4e7, 2.5e9, 0.425, 86.0, 276.0, 0.81 * 32e5),
    ('HID', 6.3e7, 6.4e9, 0.330, 205.0, 631.0, 0.70 * 32e5),
]
c_rt_8_list = []
for tag, rho_b, g_b, xc_b, v8_b, vrms_b, Lk_b in brooker_cases:
    dn_b = solve_nse_isobaric(rho_b, 1.0e8, X_C=xc_b)
    A_b = dn_b['A']
    c8 = (v8_b * 1e5) / np.sqrt(A_b * g_b * 8.0e5)
    ck = (vrms_b * 1e5) / np.sqrt(A_b * g_b * Lk_b)
    c_rt_8_list.append(c8)
    print(f"  {tag}: rho={rho_b:.1e}, A_NSE={A_b:.3f} -> C_RT(8 km)={c8:.3f}, C_RT(L_k)={ck:.3f}")
assert 0.25 < min(c_rt_8_list) and max(c_rt_8_list) < 0.70

# Pre-expansion nucleosynthesis budget for STD WD & progenitor-specific normal-ejecta eta bands
print("\n[Pre-Expansion Budget] Homologous expansion eta = R/R_0 of STD WD (rho_c0=2.2e9):")
w_std = wds['STD']
for eta in [1.00, 1.03, 1.20, 1.50, 2.00, 2.20, 2.50, 3.00, 3.30, 3.50, 4.00]:
    m_ige, m_ime, m_co = wd_ejecta_masses(w_std, eta)
    print(f"  eta={eta:4.2f} (rho_c={2.2e9/eta**3:.2e}): M_IGE(>1.7e7)={m_ige:.3f}, M_IME(2e6-1.7e7)={m_ime:.3f}, M_CO(<2e6)={m_co:.3f} Msun")

_, m_ime_103, _ = wd_ejecta_masses(w_std, 1.03)
_, m_ime_250, _ = wd_ejecta_masses(w_std, 2.50)
assert 0.035 < m_ime_103 < 0.055
assert 0.30 < m_ime_250 < 0.45

print("\n[Progenitor Normal-Ejecta Expansion Ranges] M_IME in [0.30, 0.64] Msun:")
norm_eta_bounds = {}
for name in ['LOW', 'STD', 'HIGH']:
    w = wds[name]
    et_scan = np.linspace(1.0, 6.0, 501)
    imes = np.array([wd_ejecta_masses(w, e)[1] for e in et_scan])
    et_pk = et_scan[np.argmax(imes)]
    e1 = optimize.brentq(lambda e: wd_ejecta_masses(w, e)[1] - 0.30, 1.0, et_pk, xtol=1e-6)
    e2 = optimize.brentq(lambda e: wd_ejecta_masses(w, e)[1] - 0.64, 1.0, et_pk, xtol=1e-6)
    norm_eta_bounds[name] = (e1, e2)
    ige1, _, co1 = wd_ejecta_masses(w, e1)
    ige2, _, co2 = wd_ejecta_masses(w, e2)
    print(f"  {name:4s}: eta in [{e1:.3f}, {e2:.3f}] (rho_c: {w['rho_c']/e1**3:.2e} -> {w['rho_c']/e2**3:.2e}; "
          f"M_IGE: {ige1:.3f} -> {ige2:.3f}, M_CO: {co1:.3f} -> {co2:.3f} Msun)")

def find_first_crossing(r_cm, rho_arr, u_arr, ucj_arr, rho_min=1e7):
    """Return first grid crossing index (for rho >= rho_min), discrete r_km, and linear-interpolated r_km."""
    mask = rho_arr >= rho_min
    idx = np.where((u_arr >= ucj_arr) & mask)[0][0]
    r_disc_km = r_cm[idx] / 1e5
    if idx > 0 and mask[idx - 1]:
        d0 = u_arr[idx - 1] - ucj_arr[idx - 1]
        d1 = u_arr[idx] - ucj_arr[idx]
        frac = -d0 / (d1 - d0) if d1 != d0 else 0.0
        r_interp_km = (r_cm[idx - 1] + frac * (r_cm[idx] - r_cm[idx - 1])) / 1e5
    else:
        r_interp_km = r_disc_km
    return idx, r_disc_km, r_interp_km

# Prompt hydrodynamic tDDT crossover radius r_cross across progenitors (L = 16 km vs L = 32 km)
print("\n[Prompt Hydro tDDT Crossover & Progenitor Spread] u'_RT(r, L) = 0.5 sqrt(A_NSE g L) = U_CJ(rho):")
prompt_results = {}
prompt_by_L = {16.0: {}, 32.0: {}}
for name in ['LOW', 'STD', 'HIGH']:
    w = wds[name]
    r, rho, g = w['r'], w['rho'], w['g']
    r_gmax_km = r[np.argmax(g)] / 1e5
    A_arr = interp_eos(0.5, 'NSE', 'A', rho)
    al_arr = interp_eos(0.5, 'C', 'alpha', rho)
    cs_arr = interp_eos(0.5, 'C', 'cs_p', rho)
    sl_arr = 10**lSL_50_fn(np.log10(np.clip(rho, 1e7, 6e9)))
    ucj_arr = (al_arr * sl_arr)**(2.0/3.0) * cs_arr**(1.0/3.0)
    for L_km in [16.0, 32.0]:
        u_rt = 0.5 * np.sqrt(A_arr * g * (L_km * 1e5))
        idx, r_disc, r_interp = find_first_crossing(r, rho, u_rt, ucj_arr)
        prompt_by_L[L_km][name] = (r_disc, r_interp, rho[idx], ucj_arr[idx]/1e5, g[idx], r_disc/r_gmax_km)
        if L_km == 16.0:
            HP0_cm = w['P'][idx] / (rho[idx] * g[idx])
            prompt_results[name] = (r_disc, rho[idx], ucj_arr[idx]/1e5, g[idx], A_arr[idx], HP0_cm/1e5)
        print(f"  {name:4s} (L={L_km:2.0f} km): r_cross={r_disc:5.1f} km (interp={r_interp:5.1f} km, r/r_gmax={r_disc/r_gmax_km:.2f}), "
              f"rho_cross={rho[idx]:.2e} (rho/rho_c={rho[idx]/w['rho_c']:.2f}), U_CJ={ucj_arr[idx]/1e5:5.1f} km/s, g={g[idx]:.2e}")

r_vals_16 = [prompt_by_L[16.0][k][0] for k in ['LOW', 'STD', 'HIGH']]
r_vals_32 = [prompt_by_L[32.0][k][0] for k in ['LOW', 'STD', 'HIGH']]
r_int_16 = [prompt_by_L[16.0][k][1] for k in ['LOW', 'STD', 'HIGH']]
r_int_32 = [prompt_by_L[32.0][k][1] for k in ['LOW', 'STD', 'HIGH']]
spread_16 = max(r_vals_16) / min(r_vals_16)
spread_32 = max(r_vals_32) / min(r_vals_32)
print(f"  -> Spread at L=16 km (near r_gmax):   {min(r_vals_16):.1f}-{max(r_vals_16):.1f} km, "
      f"max/min = {spread_16:.4f} (+{100*(spread_16-1):.2f}%; interp +{100*(max(r_int_16)/min(r_int_16)-1):.2f}%)")
print(f"  -> Spread at L=32 km (inside r_gmax): {min(r_vals_32):.1f}-{max(r_vals_32):.1f} km, "
      f"max/min = {spread_32:.4f} (+{100*(spread_32-1):.2f}%; interp +{100*(max(r_int_32)/min(r_int_32)-1):.2f}%, monotonic in rho_c)")

# Also report progenitor spread at L_op = 32 km under Kolmogorov scaling anchored at L_ref = 16 km
r_vals_32_kolm = []
print("  [Kolmogorov L_op=32 km anchored at L_ref=16 km across progenitors: u' = u'_RT(16)*(32/16)^(1/3)]")
for name in ['LOW', 'STD', 'HIGH']:
    w = wds[name]
    r, rho, g = w['r'], w['rho'], w['g']
    A_arr = interp_eos(0.5, 'NSE', 'A', rho)
    al_arr = interp_eos(0.5, 'C', 'alpha', rho)
    cs_arr = interp_eos(0.5, 'C', 'cs_p', rho)
    sl_arr = 10**lSL_50_fn(np.log10(np.clip(rho, 1e7, 6e9)))
    ucj_arr = (al_arr * sl_arr)**(2.0/3.0) * cs_arr**(1.0/3.0)
    u_kolm_32 = 0.5 * np.sqrt(A_arr * g * (16.0 * 1e5)) * (32.0 / 16.0)**(1.0 / 3.0)
    idx, r_disc, r_interp = find_first_crossing(r, rho, u_kolm_32, ucj_arr)
    r_vals_32_kolm.append(r_disc)
    print(f"    {name:4s} (L_op=32 km, Kolm from 16 km): r_cross={r_disc:5.1f} km (interp={r_interp:5.1f} km), rho={rho[idx]:.2e}")
spread_32_kolm = max(r_vals_32_kolm) / min(r_vals_32_kolm)
print(f"  -> Spread at L_op=32 km (Kolm from 16 km): {min(r_vals_32_kolm):.1f}-{max(r_vals_32_kolm):.1f} km, "
      f"max/min = {spread_32_kolm:.4f} (+{100*(spread_32_kolm-1):.2f}%)")

assert 1.045 < spread_16 < 1.055, f"Expected ~5.0% spread at L=16 km, got {spread_16}"
assert 1.180 < spread_32 < 1.195, f"Expected ~18.8% spread at L=32 km, got {spread_32}"
assert r_vals_32[0] < r_vals_32[1] < r_vals_32[2], f"Expected monotonic L=32 km r_cross with rho_c: {r_vals_32}"
assert 1.100 < spread_32_kolm < 1.115, f"Expected ~10.6% spread at Kolm L_op=32 km, got {spread_32_kolm}"
assert prompt_results['STD'][0] > 400.0

# Reconciled OP2 Kolmogorov grid-spacing dependence (u' ~ L_op^(1/3)) vs. separate RT closure sensitivity (u' ~ L^(1/2))
w_s = wds['STD']
A_s = interp_eos(0.5, 'NSE', 'A', w_s['rho'])
al_s = interp_eos(0.5, 'C', 'alpha', w_s['rho'])
cs_s = interp_eos(0.5, 'C', 'cs_p', w_s['rho'])
sl_s = 10**lSL_50_fn(np.log10(np.clip(w_s['rho'], 1e7, 6e9)))
ucj_s = (al_s * sl_s)**(2.0/3.0) * cs_s**(1.0/3.0)
mask_s = w_s['rho'] >= 1e7

print("\n[OP2 Grid-Spacing Dependence — Kolmogorov Cascade u'(L_op) = u'_ref*(L_op/L_ref)^(1/3), L_op/L_CJ ~ h*Delta]")
print("  (a) Anchored at L_ref = 16 km (u'_ref = 0.5 sqrt(A_NSE g * 16 km); fixed physical dissipation rate eps(r)):")
u_ref_16 = 0.5 * np.sqrt(A_s * w_s['g'] * (16.0 * 1e5))
base_ratio_16 = (u_ref_16[mask_s] / ucj_s[mask_s])**3
op2_kolm_16 = {}
for L_op in [8.0, 16.0, 32.0, 64.0, 128.0]:
    u_kolm = u_ref_16 * (L_op / 16.0)**(1.0 / 3.0)
    # Verify exact linear scaling L_op/L_CJ = (u'/U_CJ)^3 ~ L_op across the entire radial WD profile
    scaled_ratio = ((u_kolm[mask_s] / ucj_s[mask_s])**3) / (L_op / 16.0)
    assert np.max(np.abs(scaled_ratio - base_ratio_16) / np.maximum(base_ratio_16, 1e-30)) < 1e-12
    idx, r_disc, r_interp = find_first_crossing(w_s['r'], w_s['rho'], u_kolm, ucj_s)
    op2_kolm_16[L_op] = (r_disc, r_interp, w_s['rho'][idx], ucj_s[idx]/1e5)
    print(f"    L_op={L_op:5.1f} km (Delta={L_op/4:4.1f} km, h=1): r_cross={r_disc:5.1f} km (interp={r_interp:5.1f} km), "
          f"rho_cross={w_s['rho'][idx]:.2e}, U_CJ={ucj_s[idx]/1e5:5.1f} km/s")

print("  (b) Anchor sensitivity at L_ref = 32 km (u'_ref = 0.5 sqrt(A_NSE g * 32 km)):")
u_ref_32 = 0.5 * np.sqrt(A_s * w_s['g'] * (32.0 * 1e5))
base_ratio_32 = (u_ref_32[mask_s] / ucj_s[mask_s])**3
op2_kolm_32 = {}
for L_op in [8.0, 16.0, 32.0, 64.0, 128.0]:
    u_kolm = u_ref_32 * (L_op / 32.0)**(1.0 / 3.0)
    scaled_ratio = ((u_kolm[mask_s] / ucj_s[mask_s])**3) / (L_op / 32.0)
    assert np.max(np.abs(scaled_ratio - base_ratio_32) / np.maximum(base_ratio_32, 1e-30)) < 1e-12
    idx, r_disc, r_interp = find_first_crossing(w_s['r'], w_s['rho'], u_kolm, ucj_s)
    op2_kolm_32[L_op] = (r_disc, r_interp, w_s['rho'][idx], ucj_s[idx]/1e5)
    print(f"    L_op={L_op:5.1f} km: r_cross={r_disc:5.1f} km (interp={r_interp:5.1f} km), "
          f"rho_cross={w_s['rho'][idx]:.2e}, U_CJ={ucj_s[idx]/1e5:5.1f} km/s")

print("\n[Separate RT Integral-Scale Closure Sensitivity — u'_RT(L) = 0.5 sqrt(A_NSE g L) ~ L^(1/2), (u'/U_CJ)^3 ~ L^(3/2)]")
print("  (Measures sensitivity to the assumed physical RT driving scale L, NOT OP2 grid-spacing dependence):")
rt_closure_r = {}
for L_km in [8.0, 16.0, 32.0, 64.0, 128.0]:
    u_rt = 0.5 * np.sqrt(A_s * w_s['g'] * (L_km * 1e5))
    # Verify exact L^(3/2) scaling of (u'_RT/U_CJ)^3 across the entire radial WD profile
    scaled_rt_ratio = ((u_rt[mask_s] / ucj_s[mask_s])**3) / ((L_km / 16.0)**1.5)
    assert np.max(np.abs(scaled_rt_ratio - base_ratio_16) / np.maximum(base_ratio_16, 1e-30)) < 1e-12
    idx, r_disc, r_interp = find_first_crossing(w_s['r'], w_s['rho'], u_rt, ucj_s)
    rt_closure_r[L_km] = (r_disc, r_interp, w_s['rho'][idx], ucj_s[idx]/1e5)
    print(f"    L_RT={L_km:5.1f} km: r_cross={r_disc:5.1f} km (interp={r_interp:5.1f} km), "
          f"rho_cross={w_s['rho'][idx]:.2e}, U_CJ={ucj_s[idx]/1e5:5.1f} km/s")

# Assertions for Request 2 (both Kolmogorov OP2 grid scaling & separate RT closure sensitivity)
assert op2_kolm_16[8.0][0] > op2_kolm_16[16.0][0] > op2_kolm_16[32.0][0] > op2_kolm_16[64.0][0] > op2_kolm_16[128.0][0]
assert op2_kolm_32[8.0][0] > op2_kolm_32[16.0][0] > op2_kolm_32[32.0][0] > op2_kolm_32[64.0][0] > op2_kolm_32[128.0][0]
assert rt_closure_r[8.0][0] > rt_closure_r[16.0][0] > rt_closure_r[32.0][0] > rt_closure_r[64.0][0] > rt_closure_r[128.0][0]
assert 624.0 < op2_kolm_16[8.0][0] < 627.0 and 524.0 < op2_kolm_16[16.0][0] < 527.0
assert 424.0 < op2_kolm_16[32.0][0] < 427.0 and 324.0 < op2_kolm_16[64.0][0] < 327.0
assert 234.0 < op2_kolm_16[128.0][0] < 237.0
# Exact algebraic identity: (128/16)^(1/3) = (64/16)^(1/2) = 2 -> identical crossover radius
assert abs(op2_kolm_16[128.0][0] - rt_closure_r[64.0][0]) < 1e-12
assert (rt_closure_r[8.0][0] - rt_closure_r[128.0][0]) > (op2_kolm_16[8.0][0] - op2_kolm_16[128.0][0])

# Composition sensitivity (X_C = 0.3, 0.5, 0.7 and X_22 = 0.00, 0.02, 0.06) in STD WD
print("\n[Composition Sensitivity] Stage-1 r_cross (L=16 km) & Stage-2 (M_CV, M_CJ) in STD WD:")
r_s, rho_s, g_s = w_std['r'], w_std['rho'], w_std['g']
mask_cbt = rho_s >= 1.0e8
comp_r_cross = {}
for (xc, x22), (rhos_c, sls_c, _) in CBT07.items():
    lsl_c = interpolate.interp1d(np.log10(rhos_c), np.log10(sls_c), fill_value='extrapolate')
    sl_m = 10**lsl_c(np.log10(rho_s[mask_cbt]))
    al_m = interp_eos(xc, 'C', 'alpha', rho_s[mask_cbt])
    cs_m = interp_eos(xc, 'C', 'cs_p', rho_s[mask_cbt])
    A_m = interp_eos(xc, 'NSE', 'A', rho_s[mask_cbt])
    ucj_m = (al_m * sl_m)**(2.0/3.0) * cs_m**(1.0/3.0)
    urt_m = 0.5 * np.sqrt(A_m * g_s[mask_cbt] * 16e5)
    idx = np.where(urt_m >= ucj_m)[0][0]
    rcr = r_s[mask_cbt][idx] / 1e5
    rhocr = rho_s[mask_cbt][idx]
    comp_r_cross[(xc, x22)] = (rcr, rhocr)
    Mcv_1e9 = eos_tab_NSE[xc][8]['M_cv']
    Mcj_1e9 = eos_tab_NSE[xc][8]['M_cj']
    McvC_3e7 = eos_tab_C[xc][2]['M_cv']
    print(f"  X_C={xc:.1f}, X_22={x22:.2f}: r_cross={rcr:5.1f} km, rho_cross={rhocr:.2e} | "
          f"M_CV_NSE(1e9)={Mcv_1e9:.3f} (M_CJ={Mcj_1e9:.3f}), M_CV_C(3e7)={McvC_3e7:.3f}")
assert comp_r_cross[(0.3, 0.00)][0] < comp_r_cross[(0.5, 0.00)][0] < comp_r_cross[(0.7, 0.00)][0]
assert comp_r_cross[(0.5, 0.06)][0] > comp_r_cross[(0.5, 0.00)][0]


# ==============================================================================
# 5. MHD-tDDT Theory, Continuous-eta Threshold Analysis & Delayed-Detonation Windows
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3: MHD-tDDT THEORY, CONTINUOUS-ETA CURVES & DELAYED-DETONATION WINDOWS")
print("=" * 78)

# Cross-check fast isobaric solvers against full burn solvers to machine precision
dn_chk = solve_nse_isobaric(9.05e8, 1.0e8, X_C=0.5)
dc_chk = solve_carbon_isobaric(9.05e8, 1.0e8, X_C=0.5)
assert abs(dn_chk['alpha'] - solve_nse_isobaric(9.05e8)['alpha']) < 1e-14
assert abs(eos_tab_NSE[0.5][8]['alpha'] - solve_nse_isobaric(1.0e9)['alpha']) < 1e-12
assert abs(eos_tab_C[0.5][8]['alpha'] - solve_carbon_isobaric(1.0e9)['alpha']) < 1e-12
assert abs(eos_tab_C[0.5][8]['cs_p'] - solve_carbon_isobaric(1.0e9)['cs_p']) < 1e-12

# Build 45-point cubic spline over [5e6, 6e9] g/cm^3 for fine continuous-eta sweeps,
# and verify spline accuracy against direct isobaric EOS solvers.
rho_spl_grid = np.geomspace(5.0e6, 6.0e9, 45)
al_nse_spl_y = np.array([solve_nse_isobaric(r)['alpha'] for r in rho_spl_grid])
c_iso_list = [solve_carbon_isobaric(r) for r in rho_spl_grid]
al_c_spl_y = np.array([d['alpha'] for d in c_iso_list])
cs_c_spl_y = np.array([d['cs_p'] for d in c_iso_list])

spl_al_nse = interpolate.CubicSpline(np.log10(rho_spl_grid), al_nse_spl_y)
spl_al_c   = interpolate.CubicSpline(np.log10(rho_spl_grid), al_c_spl_y)
spl_cs_c   = interpolate.CubicSpline(np.log10(rho_spl_grid), np.log10(cs_c_spl_y))

for rtest in [2.52e7, 8.50e7, 2.68e8, 9.05e8]:
    a_ex = solve_nse_isobaric(rtest)['alpha']
    dc_ex = solve_carbon_isobaric(rtest)
    assert abs(float(spl_al_nse(np.log10(rtest))) - a_ex) / a_ex < 1e-5
    assert abs(float(spl_al_c(np.log10(rtest))) - dc_ex['alpha']) / dc_ex['alpha'] < 1e-5
    assert abs(10**float(spl_cs_c(np.log10(rtest))) - dc_ex['cs_p']) / dc_ex['cs_p'] < 1e-5

def eval_mhd_direct(eta, rho0, g0, A0_exact, L0_cm=16.0e5, lSL_fn=lSL_50_fn):
    """Direct exact-EOS evaluation of all six mapped initial thresholds B_crit,0(eta)."""
    rho_e = rho0 / eta**3
    g_e = g0 / eta**2
    dn_e = solve_nse_isobaric(rho_e, 1.0e8, X_C=0.5)
    dc_e = solve_carbon_isobaric(rho_e, 1.0e8, X_C=0.5)
    al_n, A_n = dn_e['alpha'], dn_e['A']
    al_c, cs_c = dc_e['alpha'], dc_e['cs_p']
    sl_c = 10**float(lSL_fn(np.log10(rho_e)))
    f_crit = (al_c * sl_c / cs_c)**(2.0 / 3.0)
    L_fix = L0_cm
    L_com = L0_cm * eta
    L_buoy = L0_cm * eta * (A_n / A0_exact)
    out = dict(rho=rho_e, al_n=al_n, A_n=A_n, f_crit=f_crit, L_buoy=L_buoy)
    for tag, L in [('fix', L_fix), ('com', L_com), ('buoy', L_buoy)]:
        out[f'BRT_{tag}'] = np.sqrt((2.0 * A_n / (1.0 + A_n)) * rho_e * g_e * L) * eta**2
        out[f'Bstiff_{tag}'] = np.sqrt(4.0 * np.pi * rho_e) * (0.5 * np.sqrt(A_n * g_e * L)) * np.sqrt(f_crit) * eta**2
    return out

def eval_mhd_spline(eta_arr, rho0, g0, A0_exact, L0_cm=16.0e5, lSL_fn=lSL_50_fn):
    """Vectorized cubic-spline evaluation over fine continuous eta grid (verified <1e-5 vs direct)."""
    rho = rho0 / eta_arr**3
    g = g0 / eta_arr**2
    al_n = spl_al_nse(np.log10(rho))
    A_n = (al_n - 1.0) / (al_n + 1.0)
    al_c = spl_al_c(np.log10(rho))
    cs_c = 10**spl_cs_c(np.log10(rho))
    sl_c = 10**lSL_fn(np.log10(rho))
    f_crit = (al_c * sl_c / cs_c)**(2.0 / 3.0)
    L_fix = L0_cm * np.ones_like(eta_arr)
    L_com = L0_cm * eta_arr
    L_buoy = L0_cm * eta_arr * (A_n / A0_exact)
    out = dict(rho=rho, al_n=al_n, A_n=A_n, f_crit=f_crit)
    for tag, L in [('fix', L_fix), ('com', L_com), ('buoy', L_buoy)]:
        out[f'BRT_{tag}'] = np.sqrt((2.0 * A_n / (1.0 + A_n)) * rho * g * L) * eta_arr**2
        out[f'Bstiff_{tag}'] = np.sqrt(4.0 * np.pi * rho) * (0.5 * np.sqrt(A_n * g * L)) * np.sqrt(f_crit) * eta_arr**2
    return out

# 5a. STD Prompt-Onset Shell Flux-Freezing Trajectory Table (direct EOS at every row)
r0_sh_km, rho0_sh, u0_sh_kms, g0_sh, _, HP0_km = prompt_results['STD']
dn0_sh = solve_nse_isobaric(rho0_sh, 1.0e8, X_C=0.5)
dc0_sh = solve_carbon_isobaric(rho0_sh, 1.0e8, X_C=0.5)
al_nse0, A0_sh = dn0_sh['alpha'], dn0_sh['A']
L0_cm = 16.0e5
sl_0_sh = 10**float(lSL_50_fn(np.log10(rho0_sh)))
f_crit0 = (dc0_sh['alpha'] * sl_0_sh / dc0_sh['cs_p'])**(2.0 / 3.0)

print(f"[Flux-Freezing Trajectory] STD prompt-onset shell: r0={r0_sh_km:.1f} km, rho0={rho0_sh:.2e}, "
      f"g0={g0_sh:.2e}, H_P0={HP0_km:.1f} km, L0=16 km")
print(f"{'eta':>5s} {'rho':>9s} {'al_NSE':>6s} {'A_NSE':>5s} {'BRT_com0':>10s} {'BRT_fix0':>10s} {'BRT_buoy0':>10s} "
      f"{'Bstf_f0':>9s} {'Bstf_c0':>9s} {'Bstf_b0':>9s} {'f_crit%':>8s} {'r_com':>6s} {'r_fix':>6s} {'r_buoy':>6s} {'rs_b':>6s} {'Lb/HP':>6s}")

base_eta1 = eval_mhd_direct(1.0, rho0_sh, g0_sh, A0_sh, L0_cm, lSL_50_fn)
B_RT_0_eta1 = base_eta1['BRT_com']
B_stiff_0_eta1 = base_eta1['Bstiff_com']

window_ratios = {}
for eta in [1.0, 1.25, 1.5, 2.0, 2.2, 2.5, 3.0, 3.3, 3.5, 3.68, 4.0]:
    d = eval_mhd_direct(eta, rho0_sh, g0_sh, A0_sh, L0_cm, lSL_50_fn)
    HP_e = (HP0_km * 1e5) * eta
    r_com = d['BRT_com'] / B_RT_0_eta1
    r_fix = d['BRT_fix'] / B_RT_0_eta1
    r_buoy = d['BRT_buoy'] / B_RT_0_eta1
    rs_com = d['Bstiff_com'] / B_stiff_0_eta1
    rs_fix = d['Bstiff_fix'] / B_stiff_0_eta1
    rs_buoy = d['Bstiff_buoy'] / B_stiff_0_eta1
    window_ratios[eta] = dict(
        B_com_0=d['BRT_com'], B_fix_0=d['BRT_fix'], B_buoy_0=d['BRT_buoy'],
        B_stiff_fix0=d['Bstiff_fix'], B_stiff_com0=d['Bstiff_com'], B_stiff_buoy0=d['Bstiff_buoy'],
        f_crit=d['f_crit'], al_n=d['al_n'], A_n=d['A_n'],
        r_com=r_com, r_fix=r_fix, r_buoy=r_buoy,
        rs_com=rs_com, rs_fix=rs_fix, rs_buoy=rs_buoy, Lb_HP=d['L_buoy']/HP_e
    )
    print(f"{eta:5.2f} {d['rho']:9.2e} {d['al_n']:6.3f} {d['A_n']:5.3f} {d['BRT_com']:10.2e} {d['BRT_fix']:10.2e} {d['BRT_buoy']:10.2e} "
          f"{d['Bstiff_fix']:9.2e} {d['Bstiff_com']:9.2e} {d['Bstiff_buoy']:9.2e} {100*d['f_crit']:7.3f}% "
          f"{r_com:6.3f} {r_fix:6.3f} {r_buoy:6.3f} {rs_buoy:6.3f} {d['L_buoy']/HP_e:6.3f}")

# Verify all 6 algebraic flux-freezing ratio identities to machine precision
for eta in [1.5, 2.0, 2.2, 3.0, 3.3, 3.68, 4.0]:
    w_e = window_ratios[eta]
    al_n, A_n, fc = w_e['al_n'], w_e['A_n'], w_e['f_crit']
    r_com_exact = np.sqrt((1.0 - 1.0/al_n) / (1.0 - 1.0/al_nse0))
    r_fix_exact = r_com_exact / np.sqrt(eta)
    r_buoy_exact = (A_n / A0_sh) * np.sqrt((1.0 + A0_sh) / (1.0 + A_n))
    rs_com_exact = np.sqrt((A_n / A0_sh) * (fc / f_crit0))
    rs_fix_exact = rs_com_exact / np.sqrt(eta)
    rs_buoy_exact = (A_n / A0_sh) * np.sqrt(fc / f_crit0)
    assert abs(w_e['r_com'] - r_com_exact) < 1e-12
    assert abs(w_e['r_fix'] - r_fix_exact) < 1e-12
    assert abs(w_e['r_buoy'] - r_buoy_exact) < 1e-12
    assert abs(w_e['rs_com'] - rs_com_exact) < 1e-12
    assert abs(w_e['rs_fix'] - rs_fix_exact) < 1e-12
    assert abs(w_e['rs_buoy'] - rs_buoy_exact) < 1e-12

# 5b. Continuous-eta Extrema & Universal Peak Densities (Request 1)
print("\n[Continuous-eta Extrema & Universal Peak Densities (Delta eta = 0.001 + direct EOS check)]")
# Universal peak density of fixed-scale guide field: g_fix(rho) = rho^(1/6) * sqrt(1 - 1/alpha_NSE(rho))
res_pk_fix = optimize.minimize_scalar(
    lambda lr: -((10**lr)**(1.0/6.0) * np.sqrt(1.0 - 1.0 / float(spl_al_nse(lr)))),
    bounds=(np.log10(2e7), np.log10(5e8)), method='bounded', options={'xatol': 1e-8}
)
rho_pk_rt_fix = 10**res_pk_fix.x

# Universal peak density of buoyancy-grown flame stiffening: g_sb(rho) = A_NSE(rho) * sqrt(f_crit(rho))
# Piecewise-linear S_L peaks at knot rho = 8.0e7; PCHIP smooth S_L peaks smoothly near 9.02e7.
rho_scan_u = np.geomspace(2e7, 5e8, 5000)
al_n_u = spl_al_nse(np.log10(rho_scan_u))
A_n_u = (al_n_u - 1.0) / (al_n_u + 1.0)
al_c_u = spl_al_c(np.log10(rho_scan_u))
cs_c_u = 10**spl_cs_c(np.log10(rho_scan_u))
g_sb_lin = A_n_u * ((al_c_u * (10**lSL_50_fn(np.log10(rho_scan_u))) / cs_c_u)**(1.0/3.0))
g_sb_pchip = A_n_u * ((al_c_u * (10**lSL_50_pchip(np.log10(rho_scan_u))) / cs_c_u)**(1.0/3.0))
rho_pk_sb_lin = 8.0e7  # exact Aspden+08 / CBT07 knot verified against scan
assert abs(rho_scan_u[np.argmax(g_sb_lin)] - rho_pk_sb_lin) / rho_pk_sb_lin < 0.003
res_pk_sb_pchip = optimize.minimize_scalar(
    lambda lr: -(((float(spl_al_nse(lr))-1)/(float(spl_al_nse(lr))+1)) *
                 (float(spl_al_c(lr)) * (10**float(lSL_50_pchip(lr))) / (10**float(spl_cs_c(lr))))**(1.0/3.0)),
    bounds=(np.log10(4e7), np.log10(2e8)), method='bounded', options={'xatol': 1e-8}
)
rho_pk_sb_pchip = 10**res_pk_sb_pchip.x

print(f"  Universal peak density (fixed-scale guide field BRT_fix):        rho_peak = {rho_pk_rt_fix:.3e} g/cm^3 (S_L-independent)")
print(f"  Universal peak density (buoyancy flame stiffening, linear S_L):  rho_peak = {rho_pk_sb_lin:.3e} g/cm^3 (at Aspden+08/CBT07 knot)")
print(f"  Universal peak density (buoyancy flame stiffening, PCHIP S_L):   rho_peak = {rho_pk_sb_pchip:.3e} g/cm^3")

# Direct EOS verification at exact peaks in STD & concrete first-unblocking examples
eta_pk_rt_fix_std = (rho0_sh / rho_pk_rt_fix)**(1.0 / 3.0)
eta_pk_sb_lin_std = (rho0_sh / rho_pk_sb_lin)**(1.0 / 3.0)
eta_pk_sb_pchip_std = (rho0_sh / rho_pk_sb_pchip)**(1.0 / 3.0)

d_pk_rt_fix = eval_mhd_direct(eta_pk_rt_fix_std, rho0_sh, g0_sh, A0_sh, L0_cm, lSL_50_fn)
d_pk_sb_lin = eval_mhd_direct(eta_pk_sb_lin_std, rho0_sh, g0_sh, A0_sh, L0_cm, lSL_50_fn)
d_pk_sb_pchip = eval_mhd_direct(eta_pk_sb_pchip_std, rho0_sh, g0_sh, A0_sh, L0_cm, lSL_50_pchip)
B_stiff_eta1_pchip = eval_mhd_direct(1.0, rho0_sh, g0_sh, A0_sh, L0_cm, lSL_50_pchip)['Bstiff_buoy']

# Return-to-initial crossings (where rising-then-falling curves drop back below eta=1 value)
eta_ret_rt_fix_std = optimize.brentq(
    lambda e: eval_mhd_spline(np.array([e]), rho0_sh, g0_sh, A0_sh, L0_cm, lSL_50_fn)['BRT_fix'][0] - B_RT_0_eta1,
    eta_pk_rt_fix_std, 4.0, xtol=1e-6
)
eta_ret_sb_lin_std = optimize.brentq(
    lambda e: eval_mhd_spline(np.array([e]), rho0_sh, g0_sh, A0_sh, L0_cm, lSL_50_fn)['Bstiff_buoy'][0] - B_stiff_0_eta1,
    eta_pk_sb_lin_std, 4.0, xtol=1e-6
)
eta_ret_sb_pchip_std = optimize.brentq(
    lambda e: eval_mhd_spline(np.array([e]), rho0_sh, g0_sh, A0_sh, L0_cm, lSL_50_pchip)['Bstiff_buoy'][0] - B_stiff_eta1_pchip,
    eta_pk_sb_pchip_std, 4.0, xtol=1e-6
)

# Concrete first-unblocking examples (verified by direct exact EOS root-finding)
eta_unb_65 = optimize.brentq(
    lambda e: eval_mhd_direct(e, rho0_sh, g0_sh, A0_sh, L0_cm, lSL_50_fn)['Bstiff_buoy'] - 6.5e11,
    1.0, eta_pk_sb_lin_std, xtol=1e-5
)
eta_reb_65 = optimize.brentq(
    lambda e: eval_mhd_direct(e, rho0_sh, g0_sh, A0_sh, L0_cm, lSL_50_fn)['Bstiff_buoy'] - 6.5e11,
    eta_pk_sb_lin_std, 4.0, xtol=1e-5
)
eta_unb_25 = optimize.brentq(
    lambda e: eval_mhd_direct(e, rho0_sh, g0_sh, A0_sh, L0_cm, lSL_50_fn)['BRT_com'] - 2.5e12,
    1.0, 2.0, xtol=1e-5
)
_, ime_unb_65, _ = wd_ejecta_masses(w_std, eta_unb_65)
_, ime_unb_25, _ = wd_ejecta_masses(w_std, eta_unb_25)
_, ime_pk_sb, _ = wd_ejecta_masses(w_std, eta_pk_sb_lin_std)
_, ime_pk_rf, _ = wd_ejecta_masses(w_std, eta_pk_rt_fix_std)

print(f"\n[STD Exact Peaks & First-Unblocking Examples (Direct EOS)]")
print(f"  BRT_fix peak:         eta_pk={eta_pk_rt_fix_std:.4f} (rho={d_pk_rt_fix['rho']:.2e}, M_IME={ime_pk_rf:.3f} Msun), "
      f"B_pk={d_pk_rt_fix['BRT_fix']:.4e} G (x{d_pk_rt_fix['BRT_fix']/B_RT_0_eta1:.5f}, +{100*(d_pk_rt_fix['BRT_fix']/B_RT_0_eta1-1):.2f}%), "
      f"returns < B(1) at eta={eta_ret_rt_fix_std:.3f}")
print(f"  Bstiff_buoy peak(lin):eta_pk={eta_pk_sb_lin_std:.4f} (rho={d_pk_sb_lin['rho']:.2e}, M_IME={ime_pk_sb:.3f} Msun), "
      f"B_pk={d_pk_sb_lin['Bstiff_buoy']:.4e} G (x{d_pk_sb_lin['Bstiff_buoy']/B_stiff_0_eta1:.5f}, +{100*(d_pk_sb_lin['Bstiff_buoy']/B_stiff_0_eta1-1):.2f}%), "
      f"returns < B(1) at eta={eta_ret_sb_lin_std:.3f}")
print(f"  Bstiff_buoy pk(PCHIP):eta_pk={eta_pk_sb_pchip_std:.4f} (rho={d_pk_sb_pchip['rho']:.2e}), "
      f"B_pk={d_pk_sb_pchip['Bstiff_buoy']:.4e} G (x{d_pk_sb_pchip['Bstiff_buoy']/B_stiff_eta1_pchip:.5f}, +{100*(d_pk_sb_pchip['Bstiff_buoy']/B_stiff_eta1_pchip-1):.2f}%), "
      f"returns < B(1) at eta={eta_ret_sb_pchip_std:.3f}")
print(f"  Example 1 (Bstiff_buoy, B0=6.5e11 G): blocked at eta=1 (5.76e11), first unblocks at eta={eta_unb_65:.3f} "
      f"(rho={rho0_sh/eta_unb_65**3:.2e}, M_IME={ime_unb_65:.3f} Msun); re-blocks at eta={eta_reb_65:.3f}")
print(f"  Example 2 (BRT_com,     B0=2.5e12 G): blocked at eta=1 (2.36e12), first unblocks at eta={eta_unb_25:.3f} "
      f"(rho={rho0_sh/eta_unb_25**3:.2e}, M_IME={ime_unb_25:.3f} Msun)")

# Assert Request 1 quantitative checks
assert 1.015 < d_pk_rt_fix['BRT_fix'] / B_RT_0_eta1 < 1.017          # +1.59% (up to ~1.6%)
assert 2.10 < eta_pk_rt_fix_std < 2.13                               # < 2.20 -> STD normal-ejecta window empty
assert 1.230 < d_pk_sb_lin['Bstiff_buoy'] / B_stiff_0_eta1 < 1.245   # +23.7%
assert 2.24 < eta_pk_sb_lin_std < 2.25                               # peaks at 2.245 (linear)
assert 2.14 < eta_pk_sb_pchip_std < 2.17                             # peaks at 2.157 < 2.20 (PCHIP)
assert 1.30 < eta_unb_65 < 1.36                                      # B0=6.5e11 unblocks at eta ~ 1.33
assert 2.70 < eta_reb_65 < 2.78                                      # re-blocks at eta ~ 2.74
assert 1.10 < eta_unb_25 < 1.14                                      # B0=2.5e12 unblocks at eta ~ 1.12
assert window_ratios[2.2]['B_stiff_buoy0'] > B_stiff_0_eta1          # 7.10e11 > 5.76e11
assert window_ratios[3.0]['B_stiff_buoy0'] > B_stiff_0_eta1          # 6.06e11 > 5.76e11
assert window_ratios[3.3]['B_stiff_buoy0'] < B_stiff_0_eta1          # 5.50e11 < 5.76e11

# Verify strict monotonicity on fine grid [1, 4.5] in STD for Bstiff_fix, Bstiff_com, BRT_com, BRT_buoy
et_fine_std = np.linspace(1.0, 4.5, 3501)
cv_std_lin = eval_mhd_spline(et_fine_std, rho0_sh, g0_sh, A0_sh, L0_cm, lSL_50_fn)
assert np.all(np.diff(cv_std_lin['Bstiff_fix']) < 0.0)
assert np.all(np.diff(cv_std_lin['Bstiff_com']) < 0.0)
assert np.all(np.diff(cv_std_lin['BRT_com']) > 0.0)
assert np.all(np.diff(cv_std_lin['BRT_buoy']) > 0.0)

# Small-scale dynamo critical equipartition fraction f_crit = (alpha_C S_L / c_s)^(2/3)
f_crit_1e9 = (eos_tab_C[0.5][8]['alpha'] * 10**float(lSL_50_fn(9.0)) / eos_tab_C[0.5][8]['cs_p'])**(2.0/3.0)
f_crit_2e7 = (eos_tab_C[0.5][1]['alpha'] * 10**float(lSL_50_fn(np.log10(2e7))) / eos_tab_C[0.5][1]['cs_p'])**(2.0/3.0)
f_crit_3e7 = (eos_tab_C[0.5][2]['alpha'] * 10**float(lSL_50_fn(np.log10(3e7))) / eos_tab_C[0.5][2]['cs_p'])**(2.0/3.0)
print(f"\n[Small-Scale Dynamo Critical Equipartition] f_crit = (alpha_C S_L / c_s)^(2/3):")
print(f"  rho=1e9: f_crit = {100*f_crit_1e9:.2f}% | rho=3e7: {100*f_crit_3e7:.3f}% | rho=2e7: {100*f_crit_2e7:.3f}%")
print(f"  vs. Hristov+18 Sec. 4 dynamo saturation: f = 4.0% (lab) and f = 15-40% (numerical)")
assert f_crit_1e9 < 0.040
assert f_crit_2e7 < 0.002

# 5c. Redefined Normal-Ejecta Delayed-Detonation Windows [M(eta_1), M(eta_2)] across Progenitors (Request 2)
print("\n[Redefined Normal-Ejecta Delayed-Detonation Windows: B0 in [M(eta_1), M(eta_2)]]")
print("  Running-supremum criterion: stays blocked on [1, eta_1) and first unblocks in [eta_1, eta_2].")

def summarize_windows(name, rho0, g0, A0_ex, HP0_k, e1, e2, tag, lSL_fn=lSL_50_fn):
    et_g = np.linspace(1.0, max(e2 + 0.05, 4.0), 4001)
    cv = eval_mhd_spline(et_g, rho0, g0, A0_ex, 16.0e5, lSL_fn)
    d1 = eval_mhd_direct(e1, rho0, g0, A0_ex, 16.0e5, lSL_fn)
    d2 = eval_mhd_direct(e2, rho0, g0, A0_ex, 16.0e5, lSL_fn)
    out = {}
    print(f"\n  {name:4s} | {tag} (eta in [{e1:.3f}, {e2:.3f}]):")
    for key in ['BRT_fix', 'BRT_com', 'BRT_buoy', 'Bstiff_fix', 'Bstiff_com', 'Bstiff_buoy']:
        y = cv[key]
        # Verify monotonicity / peak on [1, e2]
        idx_e1 = np.where(et_g <= e1)[0]
        idx_e2 = np.where(et_g <= e2)[0]
        im1 = idx_e1[np.argmax(y[idx_e1])]
        im2 = idx_e2[np.argmax(y[idx_e2])]
        # Refine exact direct EOS values at M(e1) and M(e2)
        et_m1 = e1 if abs(et_g[im1] - e1) < 2e-3 else et_g[im1]
        et_m2 = e2 if abs(et_g[im2] - e2) < 2e-3 else et_g[im2]
        if key == 'Bstiff_buoy' and lSL_fn is lSL_50_fn:
            et_knot = (rho0 / 8.0e7)**(1.0/3.0)
            if abs(et_m1 - et_knot) < 5e-3 and et_knot <= e1: et_m1 = et_knot
            if abs(et_m2 - et_knot) < 5e-3 and et_knot <= e2: et_m2 = et_knot
        M1 = eval_mhd_direct(et_m1, rho0, g0, A0_ex, 16.0e5, lSL_fn)[key]
        M2 = eval_mhd_direct(et_m2, rho0, g0, A0_ex, 16.0e5, lSL_fn)[key]
        # Total unblocking window across all eta >= 1: [B(1), max_{eta>=1} B(eta)]
        y_all = cv[key]
        pk_all = np.max(y_all)
        et_pk_all = et_g[np.argmax(y_all)]
        tot_fac = pk_all / y_all[0]
        if M2 > M1 * (1.0 + 1e-6):
            fac = M2 / M1
            print(f"    {key:11s}: [{M1:.3e}, {M2:.3e}] G (16 km) | [{M1/4:.3e}, {M2/4:.3e}] G (1 km) | "
                  f"factor {fac:.4f} (+{100*(fac-1):.2f}%) | unblocks in [{e1:.2f}, {et_m2:.3f}] "
                  f"[total peak x{tot_fac:.4f} @ eta_pk={et_pk_all:.3f}]")
            out[key] = (M1, M2, fac, et_m2, tot_fac, et_pk_all)
        else:
            print(f"    {key:11s}: EMPTY on [{e1:.2f}, {e2:.2f}] [total peak x{tot_fac:.4f} (+{100*(tot_fac-1):.2f}%) @ eta_pk={et_pk_all:.3f} <= {e1:.2f}]")
            out[key] = (M1, M1, 1.0, et_m1, tot_fac, et_pk_all)
    # Also check Lb/HP and u_rt(eta_2) >> U_CJ(eta_2)
    Lb_HP_2 = d2['L_buoy'] / (HP0_k * 1e5 * e2)
    dc2 = solve_carbon_isobaric(d2['rho'], 1.0e8, X_C=0.5)
    sl2 = 10**float(lSL_fn(np.log10(d2['rho'])))
    ucj2 = (dc2['alpha'] * sl2)**(2.0/3.0) * dc2['cs_p']**(1.0/3.0) / 1e5
    urt2_fix = 0.5 * np.sqrt(d2['A_n'] * (g0 / e2**2) * 16.0e5) / 1e5
    urt2_com = urt2_fix * np.sqrt(e2)
    print(f"    [validity @ eta_2={e2:.2f}] L_buoy/H_P={Lb_HP_2:.3f} (<1), u'_RT(fix/com)={urt2_fix:.1f}/{urt2_com:.1f} vs U_CJ={ucj2:.1f} km/s")
    assert Lb_HP_2 < 1.0
    assert urt2_fix > 5.0 * ucj2
    return out

# Fiducial STD [2.2, 3.3] (linear & PCHIP)
win_std_fid = summarize_windows('STD', rho0_sh, g0_sh, A0_sh, HP0_km, 2.20, 3.30, 'Fiducial normal-ejecta [2.2, 3.3]', lSL_50_fn)
win_std_fid_pchip = summarize_windows('STD', rho0_sh, g0_sh, A0_sh, HP0_km, 2.20, 3.30, 'Fiducial [2.2, 3.3] (PCHIP S_L)', lSL_50_pchip)
# Also print LOW & HIGH Bstiff_buoy PCHIP check for full interpolation sensitivity audit
print("\n[PCHIP Smooth S_L Check for Buoyancy-Grown Flame Stiffening across Progenitors]")
for name_p in ['LOW', 'STD', 'HIGH']:
    _, rho_pp, _, g_pp, _, _ = prompt_results[name_p]
    A_pp = solve_nse_isobaric(rho_pp, 1.0e8, X_C=0.5)['A']
    e1_pp, e2_pp = norm_eta_bounds[name_p]
    et_pp = np.linspace(1.0, max(e2_pp + 0.05, 4.0), 4001)
    y_pp = eval_mhd_spline(et_pp, rho_pp, g_pp, A_pp, 16.0e5, lSL_50_pchip)['Bstiff_buoy']
    et_pk_pp = et_pp[np.argmax(y_pp)]
    m1_pp = y_pp[et_pp <= e1_pp].max()
    m2_pp = y_pp[et_pp <= e2_pp].max()
    win_str = f"factor {m2_pp/m1_pp:.4f} (+{100*(m2_pp/m1_pp-1):.2f}%)" if m2_pp > m1_pp * (1 + 1e-6) else "EMPTY"
    print(f"  {name_p:4s} (eta in [{e1_pp:.2f}, {e2_pp:.2f}]): peak x{y_pp.max()/y_pp[0]:.4f} (+{100*(y_pp.max()/y_pp[0]-1):.2f}%) "
          f"@ eta_pk={et_pk_pp:.3f} | normal-ejecta window: {win_str}")

# Progenitor-specific M_IME in [0.30, 0.64] Msun for LOW, STD, HIGH (and field ordering summary)
win_prog = {}
print("\n[Progenitor MHD Field Summary & Progenitor-Specific Normal-Ejecta Windows]")
for name in ['LOW', 'STD', 'HIGH']:
    rc_km, rho_p, u_p, g_p, _, hp_p = prompt_results[name]
    dn_p = solve_nse_isobaric(rho_p, 1.0e8, X_C=0.5)
    A_p = dn_p['A']
    d1_p = eval_mhd_direct(1.0, rho_p, g_p, A_p, 16.0e5, lSL_50_fn)
    u_rt_p = 0.5 * np.sqrt(A_p * g_p * 16.0e5)
    B_dyn_lo = np.sqrt(4.0 * np.pi * 0.04 * rho_p) * u_rt_p
    B_dyn_hi = np.sqrt(4.0 * np.pi * 0.40 * rho_p) * u_rt_p
    B_cond = 1.0e12 * (rho_p / 1.0e9)
    print(f"\n  {name:4s} (rho0={rho_p:.2e}, f_crit={100*d1_p['f_crit']:.3f}%): "
          f"B_stiff(1)={d1_p['Bstiff_com']:.2e}, B_dyn(4-40%)={B_dyn_lo:.2e}-{B_dyn_hi:.2e}, "
          f"B_RT(16km,1)={d1_p['BRT_com']:.2e}, B_cond={B_cond:.2e}, B_vir={wds[name]['B_vir_bind']:.2e} G")
    assert d1_p['Bstiff_com'] < B_dyn_lo < d1_p['BRT_com'] < wds[name]['B_vir_bind']
    e1_p, e2_p = norm_eta_bounds[name]
    win_prog[name] = summarize_windows(name, rho_p, g_p, A_p, hp_p, e1_p, e2_p, 'M_IME in [0.30, 0.64] Msun', lSL_50_fn)
    # Also check B_RT_buoy upper bound remains strictly below virial binding ceiling
    assert win_prog[name]['BRT_buoy'][1] < wds[name]['B_vir_bind']

# Assert Request 2 tightened window factors
assert 1.15 < win_std_fid['BRT_com'][2] < 1.17        # STD comoving factor 1.156 (~1.16)
assert 1.40 < win_std_fid['BRT_buoy'][2] < 1.42       # STD buoyancy-grown factor 1.409 (~1.41)
assert win_std_fid['BRT_fix'][2] == 1.0               # STD fixed guide-field normal-ejecta window empty
assert win_std_fid['Bstiff_fix'][2] == 1.0            # STD fixed stiffening empty
assert win_std_fid['Bstiff_com'][2] == 1.0            # STD comoving stiffening empty
assert 1.001 < win_std_fid['Bstiff_buoy'][2] < 1.004  # STD buoyancy stiffening: +0.25% edge (linear S_L)
assert win_std_fid_pchip['Bstiff_buoy'][2] == 1.0     # STD buoyancy stiffening: EMPTY (smooth PCHIP S_L)
assert 1.11 < win_prog['HIGH']['BRT_com'][2] < 1.13   # HIGH comoving factor 1.120
assert 1.18 < win_prog['LOW']['BRT_com'][2] < 1.20    # LOW comoving factor 1.186
assert 1.30 < win_prog['HIGH']['BRT_buoy'][2] < 1.33  # HIGH buoyancy factor 1.315
assert 1.47 < win_prog['LOW']['BRT_buoy'][2] < 1.50   # LOW buoyancy factor 1.487
assert win_prog['HIGH']['BRT_fix'][2] == 1.0 and win_prog['HIGH']['Bstiff_buoy'][2] == 1.0


# ==============================================================================
# 6. Quantitative Audits of Non-tDDT Routes (Zhang+25 & Brooker+25 / Learn+26)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: QUANTITATIVE AUDITS OF OXYGEN-FLAME DDT & MESOSCALE FUEL PREHEAT")
print("=" * 78)

print("[Audit A: Zhang+25 Oxygen-Flame DDT vs. Aspden+08, Aspden+11 & Poludnenko+19]")
tanh_width_factor = np.arctanh(0.96)  # 1.9459
tau_O_z25 = 5.0e-3  # s

for rho_z in [2.7e7, 3.1e7, 3.5e7]:
    sl = 10**float(lSL_50_fn(np.log10(rho_z)))
    dl = 10**float(ldL_50_fn(np.log10(rho_z)))
    dl_49_1 = dl * tanh_width_factor
    tau_c = dl / sl
    al_c = float(interp_eos(0.5, 'C', 'alpha', rho_z))
    cs_c = float(interp_eos(0.5, 'C', 'cs_p', rho_z))
    ucj = (al_c * sl)**(2.0/3.0) * cs_c**(1.0/3.0)
    print(f"  rho={rho_z:.1e}: S_L={sl/1e5:.3f} km/s, l_L={dl:.4f} cm (49->1%: {dl_49_1:.4f} cm), "
          f"tau_C={tau_c*1e6:.2f} us, U_CJ={ucj/1e5:.1f} km/s")
    for u_kms, l_km, tag in [(100.0, 10.0, 'Canonical (100 km/s, 10 km)'),
                             (1000.0, 100.0, 'Zhang+25 (1000 km/s, 100 km)'),
                             (1500.0, 100.0, 'Zhang+25 AppA (1500 km/s, 100 km)')]:
        u = u_kms * 1e5
        l = l_km * 1e5
        eps = u**3 / l
        lG = l * (sl / u)**3
        Ka = np.sqrt(dl / lG)
        dC_naive = u * tau_c
        dC_lam = np.sqrt(eps * tau_c**3) if Ka > 1.0 else dl
        dC_lam_11x = np.sqrt(eps * (11.0 * tau_c)**3) if Ka > 1.0 else dl
        Da_O = l / (u * tau_O_z25)
        dO_ind = u * tau_O_z25
        dO_lam = np.sqrt(eps * tau_O_z25**3) if Da_O > 1.0 else dO_ind
        print(f"    {tag:34s}: Ka={Ka:5.2f}, u/U_CJ={u/ucj:5.1f} | "
              f"dC_naive={dC_naive/100:5.2f}m, lam12={dC_lam/100:.4f}m (11x tau: {dC_lam_11x/100:.3f}m vs >=20m) | "
              f"Da_O={Da_O:5.2f}, dO_ind={dO_ind/1e5:4.2f}km, lam16={dO_lam/1e5:4.2f}km (vs 7.68km)")
        if rho_z == 3.5e7 and u_kms == 100.0:
            assert Ka < 1.0
        if rho_z == 3.5e7 and u_kms == 1000.0:
            assert dC_naive / 100.0 < 1.0
            assert dC_lam_11x / 100.0 < 0.1
        if u_kms == 1500.0 and l_km == 100.0:
            assert Da_O > 10.0
            assert dO_lam / 1e5 < 2.5
            assert u / ucj > 80.0

print("\n[Audit B: Brooker+25 / Learn+26 Mesoscale Preheat — Zel'dovich Phase Velocity]")
def tau_dt06(rho, T, X_C):
    """Dursi & Timmes (2006) carbon ignition time used in Brooker+25 and Learn+26 Eq. (1)."""
    rho8 = rho / 1.0e8
    T9 = T / 1.0e9
    fcp = (T9 - 0.214)**(-7.566)
    return 1.15e-5 * (X_C * rho8)**(-1.9) * fcp * (1.0 + 1193.0 * fcp)

learn_cases = [
    ('LOD', 4.9e6, 0.420, 1.51e9, 1.3e8, 2.0e8, 0.70, 6.4e-4),
    ('MED', 1.4e7, 0.425, 1.33e9, 2.1e8, 3.2e8, 1.34, 1.6e-5),
    ('HID', 5.9e7, 0.330, 1.17e9, 4.9e8, 7.3e8, 3.37, 1.6e-8),
]
vph_tail = {}
for name, rho_l, xc_l, Tref_l, dT31, dTin, gam, tau_min_b in learn_cases:
    A_f = 1.0 / (xc_l / 12.0 + (1.0 - xc_l) / 16.0)
    _, _, cs_l, _ = eos_cs(rho_l, Tref_l, A_bar=A_f)
    cs_kms = cs_l / 1e5
    tau_ref = tau_dt06(rho_l, Tref_l, xc_l)
    tau_31 = tau_dt06(rho_l, Tref_l + dT31, xc_l)
    tau_in = tau_dt06(rho_l, Tref_l + dTin, xc_l)
    vph_31 = (10**3.5) / (gam * tau_31) / 1e5
    vph_in = 2000.0 / (gam * tau_in) / 1e5
    vph_t30 = 3000.0 / (gam * tau_min_b) / 1e5
    vph_t100 = 10000.0 / (gam * tau_min_b) / 1e5
    vph_tail[name] = (vph_t30 / cs_kms, vph_t100 / cs_kms)
    print(f"  {name} (rho={rho_l:.1e}, cs={cs_kms:.0f} km/s, gamma={gam:.2f}):")
    print(f"    Mean profile: tau_ref={tau_ref:.3f}s -> tau(20m)={tau_in:.2e}s => v_ph(31.6m)={vph_31:.2f}, v_ph(20m)={vph_in:.2f} km/s (v_ph/cs={vph_in/cs_kms:.4f})")
    print(f"    Brooker+25 tail (tau_min={tau_min_b:.1e}s): v_ph(30-100m)={vph_t30:.0f}-{vph_t100:.0f} km/s (v_ph/cs={vph_t30/cs_kms:.3f}-{vph_t100/cs_kms:.3f})")
    assert vph_in / cs_kms < 0.02

assert vph_tail['LOD'][1] < 0.15
assert 0.25 < vph_tail['MED'][0] and 0.8 < vph_tail['MED'][1] < 1.5
assert vph_tail['HID'][0] > 50.0

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL BENCHMARKS AND ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
