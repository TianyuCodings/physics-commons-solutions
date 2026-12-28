#!/usr/bin/env python3
"""
Verification script for PC-002284 (PC-2284):
Conditions for spontaneous delayed detonation in near-Chandrasekhar Type Ia supernovae.

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
Reproduces all thermodynamic benchmarks, hydrostatic WD profiles, pre-expansion budgets,
hydrodynamic and MHD-tDDT regime boundaries, flux-freezing delayed-detonation windows,
and quantitative audits of oxygen-flame DDT (Zhang et al. 2025) and mesoscale fuel
preheat (Brooker et al. 2025; Learn et al. 2026).
"""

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
GLAG_X, GLAG_W = np.polynomial.laguerre.laggauss(48)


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

def fd_electron_eos(rho, T, Ye=0.5):
    """Exact relativistic Fermi-Dirac electron + positron EOS via Gauss quadrature."""
    n_e = rho * Ye / m_u
    xF = (n_e / B_ch)**(1.0 / 3.0)
    E_F_kin = m_e * c**2 * (np.sqrt(1.0 + xF**2) - 1.0)
    beta = k_B * T / (m_e * c**2)
    pref_n = (m_e * c / hbar)**3 / np.pi**2
    pref_P = pref_n * (m_e * c**2) / 3.0
    pref_u = pref_n * (m_e * c**2)

    def eval_integrals(eta):
        if eta > 0.0:
            t1 = 0.5 * eta * (GL_X + 1.0)
            w1 = 0.5 * eta * GL_W
            f1 = 1.0 / (np.exp(np.clip(t1 - eta, -200.0, 200.0)) + 1.0)
            g1 = 1.0 + beta * t1
            p2_1 = beta * t1 * (2.0 + beta * t1)
            p1 = np.sqrt(p2_1)
            n1 = np.sum(w1 * beta * g1 * p1 * f1)
            P1 = np.sum(w1 * beta * p2_1 * p1 * f1)
            u1 = np.sum(w1 * (beta * t1) * beta * g1 * p1 * f1)

            t2 = eta + GLAG_X
            f2_e = 1.0 / (1.0 + np.exp(-GLAG_X))
            g2 = 1.0 + beta * t2
            p2_2 = beta * t2 * (2.0 + beta * t2)
            p2 = np.sqrt(p2_2)
            n2 = np.sum(GLAG_W * beta * g2 * p2 * f2_e)
            P2 = np.sum(GLAG_W * beta * p2_2 * p2 * f2_e)
            u2 = np.sum(GLAG_W * (beta * t2) * beta * g2 * p2 * f2_e)
            ne, Pe, ue = n1 + n2, P1 + P2, u1 + u2
        else:
            t2 = GLAG_X
            f2_e = 1.0 / (np.exp(np.clip(-eta, -200.0, 200.0)) + np.exp(-GLAG_X))
            g2 = 1.0 + beta * t2
            p2_2 = beta * t2 * (2.0 + beta * t2)
            p2 = np.sqrt(p2_2)
            ne = np.sum(GLAG_W * beta * g2 * p2 * f2_e)
            Pe = np.sum(GLAG_W * beta * p2_2 * p2 * f2_e)
            ue = np.sum(GLAG_W * (beta * t2) * beta * g2 * p2 * f2_e)

        eta_p = -eta - 2.0 / beta
        if eta_p > -100.0:
            tp = GLAG_X
            fp_e = 1.0 / (np.exp(np.clip(-eta_p, -200.0, 200.0)) + np.exp(-GLAG_X))
            gp = 1.0 + beta * tp
            p2_p = beta * tp * (2.0 + beta * tp)
            pp = np.sqrt(p2_p)
            npos = np.sum(GLAG_W * beta * gp * pp * fp_e)
            Ppos = np.sum(GLAG_W * beta * p2_p * pp * fp_e)
            upos = np.sum(GLAG_W * (beta * tp + 2.0) * beta * gp * pp * fp_e)
        else:
            npos = Ppos = upos = 0.0
        return pref_n * (ne - npos), pref_P * (Pe + Ppos), pref_u * (ue + upos)

    eta0 = E_F_kin / (k_B * T)
    lo = min(-40.0, eta0 - 15.0)
    hi = max(40.0, eta0 + 15.0)
    while eval_integrals(lo)[0] > n_e:
        lo -= 40.0
    while eval_integrals(hi)[0] < n_e:
        hi = max(hi * 2.0, hi + 40.0)
    eta = optimize.brentq(lambda e: eval_integrals(e)[0] - n_e, lo, hi, rtol=1e-12)
    _, P_e, u_e = eval_integrals(eta)
    return P_e, u_e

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

def solve_carbon_burn(rho_f, T_f, X_C=0.5):
    """Isobaric & constant-volume carbon burning (C12 -> Mg24, O16 inert)."""
    A_f = 1.0 / (X_C / 12.0 + (1.0 - X_C) / 16.0)
    A_p = 1.0 / (X_C / 24.0 + (1.0 - X_C) / 16.0)
    q = X_C * (B_Mg24 - B_C12) * MeV / m_u
    P_f, e_f, cs_f, g1_f = eos_cs(rho_f, T_f, A_bar=A_f)
    h_f = e_f + P_f / rho_f

    # Isobaric burn
    T_hi = optimize.brentq(lambda T: eos_full(1e-3 * rho_f, T, A_bar=A_p)[0] - P_f, 1e8, 5e10) * 0.995
    def find_rho_iso(T):
        lr = optimize.brentq(lambda l: eos_full(10**l, T, A_bar=A_p)[0] - P_f,
                             np.log10(1e-3 * rho_f), np.log10(rho_f))
        return 10**lr
    def res_h(T):
        rp = find_rho_iso(T)
        P, e = eos_full(rp, T, A_bar=A_p)
        return (e + P / rp) - (h_f + q)
    T_p = optimize.brentq(res_h, min(1.0e9, 0.4 * T_hi), T_hi)
    rho_p = find_rho_iso(T_p)
    _, _, cs_p, _ = eos_cs(rho_p, T_p, A_bar=A_p)
    alpha = rho_f / rho_p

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
    return dict(alpha=alpha, A=(alpha-1)/(alpha+1), T_p=T_p, cs_p=cs_p, cs_f=cs_f,
                P_f=P_f, P_cv=P_cv, P_star=P_star, M_cv=M_cv)

def solve_nse_burn(rho_f, T_f, X_C=0.5):
    """Isobaric, constant-volume, and CJ detonation burn to Saha-NSE (Ni56 <-> 14 alpha)."""
    A_f = 1.0 / (X_C / 12.0 + (1.0 - X_C) / 16.0)
    B_f = X_C * B_C12 + (1.0 - X_C) * B_O16
    P_f, e_f, cs_f, g1_f = eos_cs(rho_f, T_f, A_bar=A_f)
    h_f = e_f + P_f / rho_f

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

    # Isobaric burn
    T_hi = optimize.brentq(lambda T: eos_full(1e-3 * rho_f, T, A_bar=4.0)[0] - P_f, 1e8, 5e10) * 0.995
    def find_rho_iso(T):
        def fP(lr):
            _, Ap, _ = q_nse(10**lr, T)
            return eos_full(10**lr, T, A_bar=Ap)[0] - P_f
        return 10**optimize.brentq(fP, np.log10(1e-3 * rho_f), np.log10(rho_f))
    def res_h(T):
        rp = find_rho_iso(T)
        q, Ap, _ = q_nse(rp, T)
        P, e = eos_full(rp, T, A_bar=Ap)
        return (e + P / rp) - (h_f + q)
    T_p = optimize.brentq(res_h, min(2.0e9, 0.5 * T_hi), T_hi)
    rho_p = find_rho_iso(T_p)
    _, Ap_iso, Xa_iso = q_nse(rho_p, T_p)
    _, _, cs_p, _ = eos_cs(rho_p, T_p, A_bar=Ap_iso)
    alpha = rho_f / rho_p

    # CJ detonation: parameterize Hugoniot by compression ratio chi = rho_2 / rho_f > 1.
    # For fixed chi < 7, the Hugoniot residual is strictly monotonic in T_2, guaranteeing
    # a unique root T_2(chi) and a smooth unimodal detonation speed D(chi).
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
    return dict(alpha=alpha, A=(alpha-1)/(alpha+1), T_p=T_p, Xa_iso=Xa_iso,
                cs_p=cs_p, cs_f=cs_f, P_f=P_f, P_cv=P_cv, P_star=P_star,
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
    # rho, rho_ash_ref, l_L (cm), s_L (cm/s), dT_ref (K)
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
# Chamulak, Brown & Timmes (2007, astro-ph/0612507) Table 2 (s_L in km/s, d_L in cm)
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
# (CBT07 notes its 1e8 value is ~25% below TW92 due to opacity interpolation; Aspden+08 covers 1-8e7.)
rho_50_comb = np.array([1.0e7, 2.35e7, 3.0e7, 4.0e7, 8.0e7, 2.5e8, 5.0e8, 1.0e9, 2.0e9, 4.0e9, 6.0e9])
SL_50_comb  = np.array([3.54e3, 2.57e4, 4.26e4, 7.52e4, 2.62e5, 1.233e6, 2.840e6, 4.993e6, 8.332e6, 1.422e7, 1.978e7])
dL_50_comb  = np.array([2.31, 1.49e-1, 7.24e-2, 3.19e-2, 5.00e-3, 1.0643e-3, 3.0685e-4, 1.1517e-4, 4.6371e-5, 1.9696e-5, 1.2094e-5])

lSL_50_fn = interpolate.interp1d(np.log10(rho_50_comb), np.log10(SL_50_comb), kind='linear', fill_value='extrapolate')
ldL_50_fn = interpolate.interp1d(np.log10(rho_50_comb), np.log10(dL_50_comb), kind='linear', fill_value='extrapolate')

# Compute exact C-burn and NSE-burn lookup tables from our benchmarked EOS across [1e7, 6e9]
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
# Verify monotonic M_cj across [1e7, 6e9] and CJ sonic consistency D_CJ / (chi_CJ * cs_2) ~ 1
mcj_list = [d['M_cj'] for d in eos_tab_NSE[0.5]]
assert all(mcj_list[i] > mcj_list[i+1] for i in range(len(mcj_list)-1)), f"M_cj not monotonic: {mcj_list}"
assert 3.3 < mcj_list[0] < 3.5 and 1.40 < mcj_list[-1] < 1.50
# Verify alpha-photodisintegration + degeneracy reduce (M_CV-1)/(M_CJ-1) by ~1.9x from 3e7 to 1e9
gap_3e7 = (eos_tab_NSE[0.5][2]['M_cv'] - 1.0) / (eos_tab_NSE[0.5][2]['M_cj'] - 1.0)
gap_1e9 = (eos_tab_NSE[0.5][8]['M_cv'] - 1.0) / (eos_tab_NSE[0.5][8]['M_cj'] - 1.0)
assert gap_3e7 / gap_1e9 > 1.75, f"Expected ~1.9x drop in Stage-2 gap, got {gap_3e7/gap_1e9}"
# Verify CJ post-shock frozen Mach number D_CJ / (chi_CJ * cs_cj_frozen) is near unity (<= 1 because c_eq <= c_frozen)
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
    # Exact gravitational and internal energies
    dm = np.diff(m)
    rmid = 0.5 * (r[:-1] + r[1:])
    mmid = 0.5 * (m[:-1] + m[1:])
    rhomid = 0.5 * (rho[:-1] + rho[1:])
    E_grav = -np.sum(G * mmid / rmid * dm)
    dV = (4.0 / 3.0) * np.pi * np.diff(r**3)
    E_int = np.sum(u_cold(rhomid, Ye) * dV)
    E_bind = -(E_int + E_grav)  # positive binding energy |E_tot|
    V_wd = (4.0 / 3.0) * np.pi * r[-1]**3
    B_vir_bind = np.sqrt(8.0 * np.pi * E_bind / V_wd)
    B_vir_grav = np.sqrt(8.0 * np.pi * abs(E_grav) / V_wd)
    return dict(r=r, rho=rho, m=m, g=g, P=P, M_tot=m[-1]/M_sun, R_km=r[-1]/1e5,
                E_grav=E_grav, E_int=E_int, E_bind=E_bind,
                B_vir_bind=B_vir_bind, B_vir_grav=B_vir_grav)

wds = {}
for name, rc in [('LOW', 1.0e9), ('STD', 2.2e9), ('HIGH', 6.0e9)]:
    w = solve_wd(rc)
    wds[name] = w
    # Specific nuclear energy release C/O -> NSE (~7.86e17 erg/g; with ~1.5e51 erg / 1.4 Msun)
    q_def = (B_Ni56 - 0.5 * (B_C12 + B_O16)) * MeV / m_u
    M_def_unbind = w['E_bind'] / q_def / M_sun
    print(f"{name:4s} (rho_c={rc:.1e}): M={w['M_tot']:.4f} Msun, R={w['R_km']:.1f} km, "
          f"g_max={w['g'].max():.2e} at r={w['r'][np.argmax(w['g'])]/1e5:.0f} km, "
          f"|E_bind|={w['E_bind']:.2e} erg (M_def_unbind={M_def_unbind:.2f} Msun), "
          f"B_vir(bind)={w['B_vir_bind']:.2e} G")

# Verify canonical near-M_Ch binding energy (~4.5-5.5e50 erg, Blondin 2025 Sec 2.2)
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
    # Compute exact NSE Atwood number at Brooker's (rho_b, xc_b)
    dn_b = solve_nse_burn(rho_b, 1.0e8, X_C=xc_b)
    A_b = dn_b['A']
    c8 = (v8_b * 1e5) / np.sqrt(A_b * g_b * 8.0e5)
    ck = (vrms_b * 1e5) / np.sqrt(A_b * g_b * Lk_b)
    c_rt_8_list.append(c8)
    print(f"  {tag}: rho={rho_b:.1e}, A_NSE={A_b:.3f} -> C_RT(8 km)={c8:.3f}, C_RT(L_k)={ck:.3f}")
# Canonical Sharp-Wheeler C_RT = 0.5 sits squarely inside [0.30, 0.65] (Aspden+08 Eq 2)
assert 0.25 < min(c_rt_8_list) and max(c_rt_8_list) < 0.70

# Pre-expansion nucleosynthesis budget (STD WD, rho_IME = 1.7e7 per Townsley+16/Patel+26, rho_CO = 2e6)
print("\n[Pre-Expansion Budget] Homologous expansion eta = R/R_0 of STD WD (rho_c0=2.2e9):")
w_std = wds['STD']
eta_grid = [1.00, 1.03, 1.20, 1.50, 2.00, 2.20, 2.50, 3.00, 3.30, 3.50, 4.00]
for eta in eta_grid:
    rho_e = w_std['rho'] / eta**3
    rc_e = 2.2e9 / eta**3
    m_ige = np.interp(1.7e7, rho_e[::-1], w_std['m'][::-1]) / M_sun if rc_e > 1.7e7 else 0.0
    m_2e6 = np.interp(2.0e6, rho_e[::-1], w_std['m'][::-1]) / M_sun if rc_e > 2.0e6 else 0.0
    m_ime = m_2e6 - m_ige
    m_co = w_std['M_tot'] - m_2e6
    print(f"  eta={eta:4.2f} (rho_c={rc_e:.2e}): M_IGE(>1.7e7)={m_ige:.3f}, M_IME(2e6-1.7e7)={m_ime:.3f}, M_CO(<2e6)={m_co:.3f} Msun")

# Check Patel+26 STD prompt expansion (eta=1.03 -> rho_c=2.01e9) vs normal SN Ia window (eta=2.2-3.3)
rho_103 = w_std['rho'] / 1.03**3
m_ime_103 = (np.interp(2.0e6, rho_103[::-1], w_std['m'][::-1]) - np.interp(1.7e7, rho_103[::-1], w_std['m'][::-1])) / M_sun
rho_250 = w_std['rho'] / 2.50**3
m_ime_250 = (np.interp(2.0e6, rho_250[::-1], w_std['m'][::-1]) - np.interp(1.7e7, rho_250[::-1], w_std['m'][::-1])) / M_sun
assert 0.035 < m_ime_103 < 0.055  # Patel+26 total Si+S+Ar+Ca ~ 0.025-0.035 Msun
assert 0.30 < m_ime_250 < 0.45    # Normal SN Ia IME mass

# Prompt hydrodynamic tDDT crossover radius r_cross across progenitors & OP2 stencil scales
print("\n[Prompt Hydro tDDT Crossover] u'_RT(r, L) = C_RT sqrt(A_NSE g L) = U_CJ(rho), C_RT=0.5:")
prompt_results = {}
for name in ['LOW', 'STD', 'HIGH']:
    w = wds[name]
    r, rho, g = w['r'], w['rho'], w['g']
    A_arr = interp_eos(0.5, 'NSE', 'A', rho)
    al_arr = interp_eos(0.5, 'C', 'alpha', rho)
    cs_arr = interp_eos(0.5, 'C', 'cs_p', rho)
    sl_arr = 10**lSL_50_fn(np.log10(np.clip(rho, 1e7, 6e9)))
    ucj_arr = (al_arr * sl_arr)**(2.0/3.0) * cs_arr**(1.0/3.0)
    for L_km in [16.0, 32.0]:
        u_rt = 0.5 * np.sqrt(A_arr * g * (L_km * 1e5))
        idx = np.where((u_rt >= ucj_arr) & (rho >= 1e7))[0][0]
        if L_km == 16.0:
            prompt_results[name] = (r[idx]/1e5, rho[idx], ucj_arr[idx]/1e5, g[idx], A_arr[idx])
        print(f"  {name:4s} (L={L_km:2.0f} km): r_cross={r[idx]/1e5:5.1f} km, rho_cross={rho[idx]:.2e} g/cm^3, "
              f"U_CJ=u'_RT={ucj_arr[idx]/1e5:5.1f} km/s, g={g[idx]:.2e}")

# Verify OP2 grid-scale resolution dependence (Jackson+14 Eqs. 2,7-8; Patel+26 Eqs. 3-6):
# On a Kolmogorov cascade with dissipation rate eps = u'(L)^3 / L = const:
#   L_op / L_CJ = [u'(L_op) / U_CJ]^3 = eps * (4 h Delta) / U_CJ^3  propto  h * Delta.
print("\n[OP2 Grid-Scale Scaling] STD WD crossover r_cross vs measurement scale L = 4 h Delta:")
w_s = wds['STD']
A_s = interp_eos(0.5, 'NSE', 'A', w_s['rho'])
al_s = interp_eos(0.5, 'C', 'alpha', w_s['rho'])
cs_s = interp_eos(0.5, 'C', 'cs_p', w_s['rho'])
sl_s = 10**lSL_50_fn(np.log10(np.clip(w_s['rho'], 1e7, 6e9)))
ucj_s = (al_s * sl_s)**(2.0/3.0) * cs_s**(1.0/3.0)
op2_r = {}
for L_km in [8.0, 16.0, 32.0, 64.0, 128.0]:
    u_rt = 0.5 * np.sqrt(A_s * w_s['g'] * (L_km * 1e5))
    idx = np.where((u_rt >= ucj_s) & (w_s['rho'] >= 1e7))[0][0]
    op2_r[L_km] = (w_s['r'][idx]/1e5, w_s['rho'][idx], ucj_s[idx]/1e5)
    print(f"  L={L_km:5.1f} km: r_cross={w_s['r'][idx]/1e5:5.1f} km, rho_cross={w_s['rho'][idx]:.2e}, U_CJ={ucj_s[idx]/1e5:5.1f} km/s")
# Algebraic identity check on Kolmogorov cascade (u'(L) = (eps*L)^(1/3)):
eps_test = (300e5)**3 / (16e5)
U_cj_test = 293.2e5
ratios_kolm = [( (eps_test * (L_km * 1e5))**(1.0/3.0) / U_cj_test )**3 / (L_km / 16.0) for L_km in [8.0, 16.0, 32.0, 64.0]]
assert max(ratios_kolm) - min(ratios_kolm) < 1e-12
assert op2_r[8.0][0] > op2_r[16.0][0] > op2_r[32.0][0] > op2_r[64.0][0] > op2_r[128.0][0]

# Verify near-invariance of r_cross across 6x in rho_c (within ~10% of 500 km for L=16 km)
r_vals_16 = [prompt_results[k][0] for k in ['LOW', 'STD', 'HIGH']]
assert max(r_vals_16) / min(r_vals_16) < 1.15, f"r_cross spread too wide: {r_vals_16}"
assert prompt_results['STD'][0] > 400.0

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
    # Stage-2 metrics at 1e9 and 3e7 (index 8 and 2 in rho_eos_grid)
    Mcv_1e9 = eos_tab_NSE[xc][8]['M_cv']
    Mcj_1e9 = eos_tab_NSE[xc][8]['M_cj']
    McvC_3e7 = eos_tab_C[xc][2]['M_cv']
    print(f"  X_C={xc:.1f}, X_22={x22:.2f}: r_cross={rcr:5.1f} km, rho_cross={rhocr:.2e} | "
          f"M_CV_NSE(1e9)={Mcv_1e9:.3f} (M_CJ={Mcj_1e9:.3f}), M_CV_C(3e7)={McvC_3e7:.3f}")

# Assert Patel+26 X_C resolution: lowering X_C 0.5 -> 0.3 moves Stage-1 trigger INWARD (more prompt!)
assert comp_r_cross[(0.3, 0.00)][0] < comp_r_cross[(0.5, 0.00)][0] < comp_r_cross[(0.7, 0.00)][0]
assert comp_r_cross[(0.5, 0.06)][0] > comp_r_cross[(0.5, 0.00)][0]


# ==============================================================================
# 5. MHD-tDDT Theory & Flux-Freezing Delayed-Detonation Dichotomy
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3: MHD-tDDT THEORY, FLUX-FREEZING WINDOWS & DYNAMO NO-GO")
print("=" * 78)

# Exact Chandrasekhar (1961) / Hristov+18 Eq. (C4) horizontal RT stabilization threshold:
# lambda_RT,B = B_perp^2 / [(rho_f - rho_a) g] = L => B_RT = sqrt((2 A / (1+A)) rho_f g L)
# = sqrt((1 - 1/alpha) rho_f g L).
# Track STD WD shell at prompt onset (evaluated directly via solve_nse_burn/solve_carbon_burn
# for exact thermodynamic consistency at every expansion factor eta).
r0_sh_km, rho0_sh, u0_sh_kms, g0_sh, _ = prompt_results['STD']
idx0_sh = np.argmin(np.abs(w_std['r']/1e5 - r0_sh_km))
HP0_km = (w_std['P'][idx0_sh] / (w_std['rho'][idx0_sh] * w_std['g'][idx0_sh])) / 1e5
dn0_sh = solve_nse_burn(rho0_sh, 1.0e8, X_C=0.5)
dc0_sh = solve_carbon_burn(rho0_sh, 1.0e8, X_C=0.5)
al_nse0, A0_sh = dn0_sh['alpha'], dn0_sh['A']
L0_cm = 16.0e5  # 16 km OP2 scale
sl_0_sh = 10**float(lSL_50_fn(np.log10(rho0_sh)))
f_crit0 = (dc0_sh['alpha'] * sl_0_sh / dc0_sh['cs_p'])**(2.0 / 3.0)

print(f"[Flux-Freezing Trajectory] STD prompt-onset shell: r0={r0_sh_km:.1f} km, rho0={rho0_sh:.2e}, "
      f"g0={g0_sh:.2e}, H_P0={HP0_km:.1f} km, L0=16 km")
print(f"{'eta':>5s} {'rho':>9s} {'al_NSE':>6s} {'A_NSE':>5s} {'BRT_com0':>10s} {'BRT_fix0':>10s} {'BRT_buoy0':>10s} "
      f"{'Bstf_c0':>9s} {'Bstf_b0':>9s} {'f_crit%':>8s} {'r_com':>6s} {'r_fix':>6s} {'r_buoy':>6s} {'Lb/HP':>6s}")

B_RT_0_eta1 = np.sqrt((2.0 * A0_sh / (1.0 + A0_sh)) * rho0_sh * g0_sh * L0_cm)
u_rt0_eta1 = 0.5 * np.sqrt(A0_sh * g0_sh * L0_cm)
B_stiff_0_eta1 = np.sqrt(4.0 * np.pi * rho0_sh) * u_rt0_eta1 * np.sqrt(f_crit0)
window_ratios = {}
for eta in [1.0, 1.25, 1.5, 2.0, 2.2, 2.5, 3.0, 3.3, 3.5, 3.68, 4.0]:
    rho_e = rho0_sh / eta**3
    g_e = g0_sh / eta**2
    dn_e = solve_nse_burn(rho_e, 1.0e8, X_C=0.5)
    dc_e = solve_carbon_burn(rho_e, 1.0e8, X_C=0.5)
    al_n, A_n = dn_e['alpha'], dn_e['A']
    al_c, cs_c = dc_e['alpha'], dc_e['cs_p']
    sl_c = 10**float(lSL_50_fn(np.log10(rho_e)))

    # Mapped initial t=0 field B_0 = B_local * eta^2 needed to stabilize RT at expansion eta:
    L_com = L0_cm * eta
    L_fix = L0_cm
    L_buoy = L0_cm * eta * (A_n / A0_sh)
    HP_e = (HP0_km * 1e5) * eta
    B_com_0 = np.sqrt((2.0 * A_n / (1.0 + A_n)) * rho_e * g_e * L_com) * eta**2
    B_fix_0 = np.sqrt((2.0 * A_n / (1.0 + A_n)) * rho_e * g_e * L_fix) * eta**2
    B_buoy_0 = np.sqrt((2.0 * A_n / (1.0 + A_n)) * rho_e * g_e * L_buoy) * eta**2

    # Alfvénic flame-folding stiffening threshold (tangled/dynamo or n || B):
    # U_CJ,MHD = v_A * (c_s / (alpha_C S_L))^(1/3) = u'_RT(L) => B_stiff = sqrt(4*pi*rho)*u'_RT*sqrt(f_crit)
    f_crit = (al_c * sl_c / cs_c)**(2.0 / 3.0)
    B_stiff_com0 = np.sqrt(4.0 * np.pi * rho_e) * (0.5 * np.sqrt(A_n * g_e * L_com)) * np.sqrt(f_crit) * eta**2
    B_stiff_fix0 = np.sqrt(4.0 * np.pi * rho_e) * (0.5 * np.sqrt(A_n * g_e * L_fix)) * np.sqrt(f_crit) * eta**2
    B_stiff_buoy0 = np.sqrt(4.0 * np.pi * rho_e) * (0.5 * np.sqrt(A_n * g_e * L_buoy)) * np.sqrt(f_crit) * eta**2

    r_com = B_com_0 / B_RT_0_eta1
    r_fix = B_fix_0 / B_RT_0_eta1
    r_buoy = B_buoy_0 / B_RT_0_eta1
    rs_com = B_stiff_com0 / B_stiff_0_eta1
    rs_fix = B_stiff_fix0 / B_stiff_0_eta1
    rs_buoy = B_stiff_buoy0 / B_stiff_0_eta1
    window_ratios[eta] = dict(B_com_0=B_com_0, B_fix_0=B_fix_0, B_buoy_0=B_buoy_0,
                              B_stiff_com0=B_stiff_com0, B_stiff_fix0=B_stiff_fix0, B_stiff_buoy0=B_stiff_buoy0,
                              f_crit=f_crit, al_n=al_n, A_n=A_n,
                              r_com=r_com, r_fix=r_fix, r_buoy=r_buoy,
                              rs_com=rs_com, rs_fix=rs_fix, rs_buoy=rs_buoy, Lb_HP=L_buoy/HP_e)
    print(f"{eta:5.2f} {rho_e:9.2e} {al_n:6.3f} {A_n:5.3f} {B_com_0:10.2e} {B_fix_0:10.2e} {B_buoy_0:10.2e} "
          f"{B_stiff_com0:9.2e} {B_stiff_buoy0:9.2e} {100*f_crit:7.3f}% {r_com:6.3f} {r_fix:6.3f} {r_buoy:6.3f} {L_buoy/HP_e:6.3f}")

# Verify exact algebraic identities of the flux-freezing dichotomy to machine precision!
for eta in [1.5, 2.0, 3.0, 3.68, 4.0]:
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

# Check key physical bounds of the flux-freezing dichotomy:
# 1. Fixed-scale RT suppression cannot unlock at normal-SN-Ia expansion (r_fix < 1 for eta >= 3.0)
assert window_ratios[3.0]['r_fix'] < 1.0 and window_ratios[3.68]['r_fix'] < 1.0
# 2. Comoving RT suppression opens only a narrow factor-of-(1.5-1.8) window across eta=2.2-3.68
assert 1.50 < window_ratios[2.5]['r_com'] < 1.75
assert 1.70 < window_ratios[3.68]['r_com'] < 1.90
# 3. Buoyancy-grown RT suppression opens a wider factor-of-(2.5-3.7) window (remaining < H_P)
assert 3.0 < window_ratios[3.68]['r_buoy'] < 4.2
assert window_ratios[3.68]['Lb_HP'] < 0.5
# 4. Alfvénic flame-stiffening no-go: under BOTH fixed and comoving scaling, B_stiff_0 DECREASES
#    monotonically across eta=1->4 (and even under buoyancy-grown L, falls below 1 for eta >= 3.3!)
assert window_ratios[1.0]['B_stiff_com0'] / window_ratios[3.68]['B_stiff_com0'] > 2.3
assert window_ratios[1.0]['B_stiff_fix0'] / window_ratios[3.68]['B_stiff_fix0'] > 4.5
assert window_ratios[3.68]['rs_buoy'] < 1.0
assert window_ratios[1.0]['f_crit'] / window_ratios[3.68]['f_crit'] > 20.0
# 5. Small-scale dynamo no-go: f_crit(1e9) < 0.04 (Tzeferacos+18 lab) and f_crit(2e7) < 0.002
f_crit_1e9 = (eos_tab_C[0.5][8]['alpha'] * 10**float(lSL_50_fn(9.0)) / eos_tab_C[0.5][8]['cs_p'])**(2.0/3.0)
f_crit_2e7 = (eos_tab_C[0.5][1]['alpha'] * 10**float(lSL_50_fn(np.log10(2e7))) / eos_tab_C[0.5][1]['cs_p'])**(2.0/3.0)
f_crit_3e7 = (eos_tab_C[0.5][2]['alpha'] * 10**float(lSL_50_fn(np.log10(3e7))) / eos_tab_C[0.5][2]['cs_p'])**(2.0/3.0)
print(f"\n[Small-Scale Dynamo Critical Equipartition] f_crit = (alpha_C S_L / c_s)^(2/3):")
print(f"  rho=1e9: f_crit = {100*f_crit_1e9:.2f}% | rho=3e7: {100*f_crit_3e7:.3f}% | rho=2e7: {100*f_crit_2e7:.3f}%")
print(f"  vs. Hristov+18 Sec. 4 dynamo saturation: f = 4.0% (lab) and f = 15-40% (numerical)")
assert f_crit_1e9 < 0.040
assert f_crit_2e7 < 0.002

# Progenitor summary of MHD critical fields & comoving delayed-detonation windows (eta=1 -> 3.0)
print("\n[Progenitor MHD Field Summary at Prompt Onset & Comoving Window (eta=1 -> 3.0)]:")
for name in ['LOW', 'STD', 'HIGH']:
    rc_km, rho_p, u_p, g_p, _ = prompt_results[name]
    dn_p = solve_nse_burn(rho_p, 1.0e8, X_C=0.5)
    dn_p3 = solve_nse_burn(rho_p / 27.0, 1.0e8, X_C=0.5)
    dc_p = solve_carbon_burn(rho_p, 1.0e8, X_C=0.5)
    A_p, al_p = dn_p['A'], dn_p['alpha']
    al_p3 = dn_p3['alpha']
    r_win3 = np.sqrt((1.0 - 1.0/al_p3) / (1.0 - 1.0/al_p))
    sl_c = 10**float(lSL_50_fn(np.log10(rho_p)))
    B_rt_16 = np.sqrt((2.0 * A_p / (1.0 + A_p)) * rho_p * g_p * 16e5)
    B_rt_1  = np.sqrt((2.0 * A_p / (1.0 + A_p)) * rho_p * g_p * 1e5)
    B_stiff = np.sqrt(4.0 * np.pi * rho_p) * (u_p * 1e5) * (dc_p['alpha'] * sl_c / dc_p['cs_p'])**(1.0 / 3.0)
    B_dyn_lo = np.sqrt(4.0 * np.pi * 0.04 * rho_p) * (u_p * 1e5)
    B_dyn_hi = np.sqrt(4.0 * np.pi * 0.40 * rho_p) * (u_p * 1e5)
    B_cond = 1.0e12 * (rho_p / 1.0e9)
    print(f"  {name:4s} (rho={rho_p:.2e}): B_RT(16km)={B_rt_16:.2e} (win@eta=3: {B_rt_16:.2e}-{B_rt_16*r_win3:.2e}, x{r_win3:.2f}), "
          f"B_RT(1km)={B_rt_1:.2e} (win: {B_rt_1:.2e}-{B_rt_1*r_win3:.2e})")
    print(f"       B_stiff={B_stiff:.2e}, B_dyn(4-40%)={B_dyn_lo:.2e}-{B_dyn_hi:.2e}, "
          f"B_cond={B_cond:.2e}, B_vir={wds[name]['B_vir_bind']:.2e} G")
    assert B_stiff < B_dyn_lo < B_rt_16 < wds[name]['B_vir_bind']


# ==============================================================================
# 6. Quantitative Audits of Non-tDDT Routes (Zhang+25 & Brooker+25 / Learn+26)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: QUANTITATIVE AUDITS OF OXYGEN-FLAME DDT & MESOSCALE FUEL PREHEAT")
print("=" * 78)

# 6a. Audit of Zhang et al. (2025, arXiv:2510.26152) Oxygen-Flame DDT
print("[Audit A: Zhang+25 Oxygen-Flame DDT vs. Aspden+08, Aspden+11 & Poludnenko+19]")
# Note: Zhang+25 defines carbon thickness from X_C = 49% to 1%, which for tanh((x-a)/w) is
# 2*arctanh(0.96)*w = 3.892*w, vs gradient width l_L = 1/max|dX/dx| = 2*w => factor 1.946.
tanh_width_factor = np.arctanh(0.96)  # 1.9459
tau_O_z25 = 5.0e-3  # s (Zhang+25 Appendix A minimum oxygen delay time)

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
        # Even allowing Aspden+08's 11x distributed-regime lengthening of tau_C^T (at Ka=228):
        dC_lam_11x = np.sqrt(eps * (11.0 * tau_c)**3) if Ka > 1.0 else dl
        Da_O = l / (u * tau_O_z25)
        dO_ind = u * tau_O_z25
        dO_lam = np.sqrt(eps * tau_O_z25**3) if Da_O > 1.0 else dO_ind
        print(f"    {tag:34s}: Ka={Ka:5.2f}, u/U_CJ={u/ucj:5.1f} | "
              f"dC_naive={dC_naive/100:5.2f}m, lam12={dC_lam/100:.4f}m (11x tau: {dC_lam_11x/100:.3f}m vs >=20m) | "
              f"Da_O={Da_O:5.2f}, dO_ind={dO_ind/1e5:4.2f}km, lam16={dO_lam/1e5:4.2f}km (vs 7.68km)")
        if rho_z == 3.5e7 and u_kms == 100.0:
            assert Ka < 1.0  # Flamelet regime!
        if rho_z == 3.5e7 and u_kms == 1000.0:
            assert dC_naive / 100.0 < 1.0  # < 1 m vs 20 m required
            assert dC_lam_11x / 100.0 < 0.1  # < 0.1 m even with 11x broadened tau_C^T
        if u_kms == 1500.0 and l_km == 100.0:
            assert Da_O > 10.0  # Deep in Aspden+11 lambda-flame narrowing regime
            assert dO_lam / 1e5 < 2.5  # Narrowed well below 7.68 km!
            assert u / ucj > 80.0  # Carbon tDDT vastly preempts O-flame separation in pure hydro!

# 6b. Audit of Brooker et al. (2025) & Learn et al. (2026) Mesoscale Fuel Preheat
print("\n[Audit B: Brooker+25 / Learn+26 Mesoscale Preheat — Zel'dovich Phase Velocity]")
def tau_dt06(rho, T, X_C):
    """Dursi & Timmes (2006) carbon ignition time used in Brooker+25 and Learn+26 Eq. (1)."""
    rho8 = rho / 1.0e8
    T9 = T / 1.0e9
    fcp = (T9 - 0.214)**(-7.566)
    return 1.15e-5 * (X_C * rho8)**(-1.9) * fcp * (1.0 + 1193.0 * fcp)

learn_cases = [
    # name, rho, Xc, T_ref, dT_31p6m, dT_inner, gamma_fit, tau_min_B25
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
    # Zel'dovich phase speed v_ph = |d tau / d d_f|^-1 = d_f / (gamma * tau)
    vph_31 = (10**3.5) / (gam * tau_31) / 1e5
    vph_in = 2000.0 / (gam * tau_in) / 1e5  # innermost resolved ~20 m (2e3 cm)
    vph_t30 = 3000.0 / (gam * tau_min_b) / 1e5
    vph_t100 = 10000.0 / (gam * tau_min_b) / 1e5
    vph_tail[name] = (vph_t30 / cs_kms, vph_t100 / cs_kms)
    print(f"  {name} (rho={rho_l:.1e}, cs={cs_kms:.0f} km/s, gamma={gam:.2f}):")
    print(f"    Mean profile: tau_ref={tau_ref:.3f}s -> tau(20m)={tau_in:.2e}s => v_ph(31.6m)={vph_31:.2f}, v_ph(20m)={vph_in:.2f} km/s (v_ph/cs={vph_in/cs_kms:.4f})")
    print(f"    Brooker+25 tail (tau_min={tau_min_b:.1e}s): v_ph(30-100m)={vph_t30:.0f}-{vph_t100:.0f} km/s (v_ph/cs={vph_t30/cs_kms:.3f}-{vph_t100/cs_kms:.3f})")
    assert vph_in / cs_kms < 0.02  # Binned mean profiles are deeply subsonic in all 3 models!

# Verify MED is the unique sonic/SWACER resonance window in the Brooker+25 extreme tail
assert vph_tail['LOD'][1] < 0.15       # LOD deeply subsonic
assert 0.25 < vph_tail['MED'][0] and 0.8 < vph_tail['MED'][1] < 1.5  # MED hits sonic resonance!
assert vph_tail['HID'][0] > 50.0       # HID supersonic/isochoric (top-hat failure regime)

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL BENCHMARKS AND ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
