#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-5623:
  "Onset of Thomas-Fermi equation-of-state accuracy in compressed sodium"

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no network, no external files).
Reproduces all quantitative results, tables, onsets, shell-ionization thresholds,
3D interstitial charge/ELF diagnostics, relativistic bounds, and published-data
benchmarks reported in submission/PC-005623/SOLUTION.md.
"""
import os
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['MKL_NUM_THREADS'] = '1'
os.environ['NUMEXPR_NUM_THREADS'] = '1'

import time
from math import gamma, exp
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.integrate import solve_ivp, cumulative_simpson
from scipy.optimize import brentq
from scipy.interpolate import CubicSpline
from scipy.linalg import eigh_tridiagonal
from scipy.special import erfc

# =============================================================================
# 1. THOMAS-FERMI FAMILY SOLVERS (FT-TF, FT-TFD, KIRZHNITS TFQ, REL-TF)
# =============================================================================
# CODATA 2018 atomic/SI constants
BOHR_ANG = 0.529177210903
BOHR3_ANG3 = BOHR_ANG**3
HA_TO_GPA = 29421.0156965
HA_TO_TPA = HA_TO_GPA * 1e-3
HA_TO_EV = 27.211386245988
HA_TO_K = 315775.024804
AMU_G = 1.66053906660e-24
M_NA = 22.98976928
Z_NA = 11.0
C_AU = 137.035999084  # 1 / alpha

_GL_X, _GL_W = np.polynomial.legendre.leggauss(64)

def rho_to_rws(rho_gcc, M=M_NA):
    V_bohr3 = (M * AMU_G / rho_gcc) * 1e24 / BOHR3_ANG3
    return (3.0 * V_bohr3 / (4.0 * np.pi))**(1.0 / 3.0)

def rws_to_rho(R0, M=M_NA):
    V_ang3 = (4.0 * np.pi / 3.0) * (R0**3) * BOHR3_ANG3
    return M * AMU_G / (V_ang3 * 1e-24)

def V_ang3_to_rho(V_ang3, M=M_NA):
    return M * AMU_G / (V_ang3 * 1e-24)

def V_ang3_to_rws(V_ang3):
    return (3.0 * (V_ang3 / BOHR3_ANG3) / (4.0 * np.pi))**(1.0 / 3.0)

def _fermi_dirac_exact(k, eta):
    if eta < -40.0:
        g = gamma(k + 1.0)
        e = exp(eta)
        return g * (e - e**2 / 2.0**(k + 1.0) + e**3 / 3.0**(k + 1.0))
    if eta > 200.0:
        c0 = eta**(k + 1.0) / (k + 1.0)
        c1 = (np.pi**2 / 6.0) * k * eta**(k - 1.0)
        c2 = (7.0 * np.pi**4 / 360.0) * k * (k - 1.0) * (k - 2.0) * eta**(k - 3.0)
        c3 = (31.0 * np.pi**6 / 15120.0) * k * (k - 1.0) * (k - 2.0) * (k - 3.0) * (k - 4.0) * eta**(k - 5.0)
        return c0 + c1 + c2 + c3
    if eta <= 0.0:
        s1 = 1.5 * (_GL_X + 1.0); w1 = 1.5 * _GL_W
        y1 = s1 * s1
        f1 = (y1**k) * (2.0 * s1) / (np.exp(y1 - eta) + 1.0)
        y2 = 9.0 + 18.0 * (_GL_X + 1.0); w2 = 18.0 * _GL_W
        f2 = (y2**k) / (np.exp(y2 - eta) + 1.0)
        return float(np.dot(w1, f1) + np.dot(w2, f2))
    elif eta <= 12.0:
        u = 0.5 * (_GL_X + 1.0); wu = 0.5 * _GL_W
        y1 = eta * u * u; dy1 = 2.0 * eta * u
        f1 = (y1**k) * dy1 / (np.exp(y1 - eta) + 1.0)
        y2 = eta + 4.0 * (_GL_X + 1.0); w2 = 4.0 * _GL_W
        f2 = (y2**k) / (np.exp(y2 - eta) + 1.0)
        y3 = eta + 8.0 + 18.0 * (_GL_X + 1.0); w3 = 18.0 * _GL_W
        f3 = (y3**k) / (np.exp(y3 - eta) + 1.0)
        return float(np.dot(wu, f1) + np.dot(w2, f2) + np.dot(w3, f3))
    else:
        a1 = eta - 12.0
        u = 0.5 * (_GL_X + 1.0); wu = 0.5 * _GL_W
        y1 = a1 * u * u; dy1 = 2.0 * a1 * u
        f1 = (y1**k) * dy1 / (np.exp(y1 - eta) + 1.0)
        y2 = eta + 12.0 * _GL_X; w2 = 12.0 * _GL_W
        f2 = (y2**k) / (np.exp(y2 - eta) + 1.0)
        y3 = eta + 12.0 + 17.0 * (_GL_X + 1.0); w3 = 17.0 * _GL_W
        f3 = (y3**k) / (np.exp(y3 - eta) + 1.0)
        return float(np.dot(wu, f1) + np.dot(w2, f2) + np.dot(w3, f3))

# Precompute ultra-accurate (~1e-14) piecewise cubic splines on uniform subgrids for O(1) pure-Python eval!
# Subgrid A: [-40, 20] step 0.1 (601 pts); Subgrid B: [20, 400] step 0.5 (761 pts)
_G_A = np.linspace(-40.0, 20.0, 601)
_G_B = np.linspace(20.0, 400.0, 761)
_SPL_A12 = CubicSpline(_G_A, np.array([np.log(_fermi_dirac_exact(0.5, e)) for e in _G_A]))
_SPL_B12 = CubicSpline(_G_B, np.array([np.log(_fermi_dirac_exact(0.5, e)) for e in _G_B]))
_SPL_A32 = CubicSpline(_G_A, np.array([np.log(_fermi_dirac_exact(1.5, e)) for e in _G_A]))
_SPL_B32 = CubicSpline(_G_B, np.array([np.log(_fermi_dirac_exact(1.5, e)) for e in _G_B]))
# Extract raw coefficient arrays for fast scalar Horner evaluation (no numpy array alloc!)
_CA12 = _SPL_A12.c.T.tolist(); _CB12 = _SPL_B12.c.T.tolist()
_CA32 = _SPL_A32.c.T.tolist(); _CB32 = _SPL_B32.c.T.tolist()
_G15 = gamma(1.5)
_G25 = gamma(2.5)

def _eval_uniform_spl(c_list, x0, inv_dx, n_seg, x):
    idx = int((x - x0) * inv_dx)
    if idx < 0:
        idx = 0
    elif idx >= n_seg:
        idx = n_seg - 1
    dx = x - (x0 + idx / inv_dx)
    c0, c1, c2, c3 = c_list[idx]
    return ((c0 * dx + c1) * dx + c2) * dx + c3

def fermi_dirac(k, eta):
    """Blazing-fast (< 0.5 us), ~1e-14 accurate I_k(eta) for k=0.5 or 1.5."""
    if k == 0.5:
        if eta < -40.0:
            if eta < -700.0:
                return 0.0
            e = exp(eta)
            return _G15 * e * (1.0 - e / 2.8284271247461903 + e * e / 5.196152422706632)
        if eta < 20.0:
            return exp(_eval_uniform_spl(_CA12, -40.0, 10.0, 600, eta))
        if eta < 400.0:
            return exp(_eval_uniform_spl(_CB12, 20.0, 2.0, 760, eta))
        inv_e2 = 1.0 / (eta * eta)
        return (2.0 / 3.0) * (eta**1.5) * (1.0 + 1.2337005501361697 * inv_e2 + 1.0654120089495734 * inv_e2 * inv_e2)
    elif k == 1.5:
        if eta < -40.0:
            if eta < -700.0:
                return 0.0
            e = exp(eta)
            return _G25 * e * (1.0 - e / 5.656854249492381 + e * e / 15.588457268119896)
        if eta < 20.0:
            return exp(_eval_uniform_spl(_CA32, -40.0, 10.0, 600, eta))
        if eta < 400.0:
            return exp(_eval_uniform_spl(_CB32, 20.0, 2.0, 760, eta))
        inv_e2 = 1.0 / (eta * eta)
        return (2.0 / 5.0) * (eta**2.5) * (1.0 + 6.168502750680849 * inv_e2 - 3.5513733631652445 * inv_e2 * inv_e2)
    return _fermi_dirac_exact(k, eta)

def solve_ft_tf(Z, R0, T_K, tol=1e-10):
    """Exact non-relativistic all-electron FT-TF spherical neutral-cell BVP (FMT 1949)."""
    T = T_K / HA_TO_K
    a = 4.0 * np.sqrt(2.0) * R0**2 / np.pi
    target = Z / R0

    def shoot(mu):
        def blowup(u, y):
            return 20.0 * target - y[0]
        blowup.terminal = True
        blowup.direction = -1
        if T == 0.0:
            def rhs(u, y):
                W, V = y
                arg = W + mu * u * u
                dV = (4.0 * a / 3.0) * (arg**1.5) if arg > 0.0 else 0.0
                return [2.0 * u * V, dV]
        else:
            T32 = T**1.5
            def rhs(u, y):
                W, V = y
                if u < 1e-13:
                    dV = (4.0 * a / 3.0) * (max(W, 0.0)**1.5)
                else:
                    eta = (W + mu * u * u) / (T * u * u)
                    dV = 2.0 * a * (u**3) * T32 * fermi_dirac(0.5, eta)
                return [2.0 * u * V, dV]
        sol = solve_ivp(rhs, (1.0, 0.0), [0.0, 0.0], method='DOP853', rtol=tol, atol=tol, events=blowup)
        return sol.y[0, -1] - target, sol

    V_cell = 4.0 * np.pi * R0**3 / 3.0
    n_bar = Z / V_cell
    ef_bar = 0.5 * (3.0 * np.pi**2 * n_bar)**(2.0 / 3.0)
    if T == 0.0:
        # Exact mathematical upper bound: n(R0) <= n_bar => mu <= ef_bar!
        mu_hi = ef_bar * 1.001
        mu_lo = 1e-8 * ef_bar
        while shoot(mu_lo)[0] > 0:
            mu_lo *= 0.1
        while shoot(mu_hi)[0] < 0:
            mu_hi *= 1.5
    else:
        # Exact upper bound: n_edge <= n_bar => mu <= mu_ideal(n_bar, T)!
        # Compute exact mu_ideal(n_bar, T) by 1D root finding on I_{1/2}(eta) = n_bar * 2 pi^2 / (2 T)^{3/2}
        rhs_id = n_bar * 2.0 * np.pi**2 / ((2.0 * T)**1.5)
        eta_cl = np.log(rhs_id / _G15) if rhs_id > 0 else -50.0
        eta_deg = (1.5 * rhs_id)**(2.0 / 3.0)
        eta_hi = max(eta_cl, eta_deg) + 2.0
        eta_lo = min(eta_cl, eta_deg) - 2.0
        eta_id = brentq(lambda e: fermi_dirac(0.5, e) - rhs_id, eta_lo, eta_hi, xtol=1e-12)
        mu_id = T * eta_id
        # Always mu <= mu_id because n(R0) <= n_bar!
        mu_hi = mu_id + 1e-3 * max(abs(mu_id), T, 1.0)
        step = max(0.5 * T, 0.2 * abs(mu_id), 0.5)
        mu_lo = mu_hi - step
        while shoot(mu_lo)[0] > 0:
            mu_hi = mu_lo
            step *= 2.0
            mu_lo -= step
        while shoot(mu_hi)[0] < 0:
            mu_lo = mu_hi
            mu_hi += max(0.5 * T, 0.5)

    mu = brentq(lambda m: shoot(m)[0], mu_lo, mu_hi, xtol=1e-12, rtol=1e-12)
    res, sol = shoot(mu)
    if T == 0.0:
        P_au = (2.0 * mu)**2.5 / (15.0 * np.pi**2)
        n_edge = (2.0 * mu)**1.5 / (3.0 * np.pi**2)
    else:
        P_au = (2.0 * np.sqrt(2.0) / (3.0 * np.pi**2)) * (T**2.5) * fermi_dirac(1.5, mu / T)
        n_edge = ((2.0 * T)**1.5 / (2.0 * np.pi**2)) * fermi_dirac(0.5, mu / T)
    P_ion_id_au = T / V_cell
    return {
        'mu': mu, 'P_el_au': P_au, 'P_el_GPa': P_au * HA_TO_GPA,
        'P_ion_id_GPa': P_ion_id_au * HA_TO_GPA,
        'P_tot_id_GPa': (P_au + P_ion_id_au) * HA_TO_GPA,
        'n_edge': n_edge, 'n_bar': n_bar, 'R0': R0, 'T_au': T, 'sol': sol,
        'W0_err': abs(res) / target
    }

def solve_rel_tf_T0(Z, R0, tol=1e-10, r_nuc_scale=1.0):
    """Zero-temperature Relativistic Thomas-Fermi (RTF, FMT 1949 / Salpeter-Zapolsky 1967)."""
    r_nuc = r_nuc_scale * 1.2e-15 * (23.0**(1.0 / 3.0)) / (BOHR_ANG * 1e-10)
    u_nuc = np.sqrt(r_nuc / R0)
    t_nuc = np.log(u_nuc)  # change of variable u = exp(t), t in [0, t_nuc] removes 1/u stiffness!
    coef = 8.0 * R0**2 / (3.0 * np.pi)
    inv_c2 = 1.0 / (C_AU * C_AU)

    def shoot(mu):
        def rhs(t, y):
            W, V = y
            u = exp(t)
            u2 = u * u
            arg = max(W + mu * u2, 0.0)
            u_pf = np.sqrt(2.0 * arg + (arg * arg) * inv_c2 / u2)
            # dy/dt = u * dy/du!
            return [2.0 * u2 * V, coef * u * (u_pf**3)]
        sol = solve_ivp(rhs, (0.0, t_nuc), [0.0, 0.0], method='DOP853', rtol=tol, atol=tol)
        Z_eff_at_nuc = (sol.y[0, -1] - (u_nuc**2) * sol.y[1, -1]) * R0
        return Z_eff_at_nuc - Z, sol

    V_cell = 4.0 * np.pi * R0**3 / 3.0
    n_bar = Z / V_cell
    pf_bar = (3.0 * np.pi**2 * n_bar)**(1.0 / 3.0)
    ef_rel = np.sqrt(pf_bar**2 * C_AU**2 + C_AU**4) - C_AU**2
    mu_lo = 1e-6 * ef_rel
    mu_hi = max(2.0 * ef_rel, 1.0)
    while shoot(mu_lo)[0] > 0:
        mu_lo *= 0.1
    while shoot(mu_hi)[0] < 0:
        mu_hi *= 2.0
    mu = brentq(lambda m: shoot(m)[0], mu_lo, mu_hi, xtol=1e-12, rtol=1e-12)
    pf_b = np.sqrt(2.0 * mu + (mu * mu) * inv_c2)
    x_F = pf_b / C_AU
    if x_F < 1e-2:
        x2 = x_F * x_F
        P_au = (C_AU**5 / (15.0 * np.pi**2)) * (x_F**5) * (1.0 - (5.0 / 14.0) * x2 + (5.0 / 24.0) * x2 * x2 - (25.0 / 176.0) * x2**3)
    else:
        P_au = (C_AU**5 / (24.0 * np.pi**2)) * (x_F * (2.0 * x_F**2 - 3.0) * np.sqrt(1.0 + x_F**2) + 3.0 * np.arcsinh(x_F))
    return {'mu': mu, 'pf_b': pf_b, 'x_F': x_F, 'P_el_au': P_au, 'P_el_GPa': P_au * HA_TO_GPA}

def solve_ft_tfd_T0(Z, R0, tol=1e-12):
    """Exact zero-temperature Thomas-Fermi-Dirac (TFD) spherical neutral-cell BVP."""
    target = Z / R0
    inv_pi = 1.0 / np.pi
    c_ex = 1.0 / (2.0 * np.pi**2)
    coef = 8.0 * R0**2 / (3.0 * np.pi)

    def shoot(psi_b):
        def rhs(u, y):
            W, V = y
            arg = 2.0 * (W + psi_b * u * u)
            pf_u = u * inv_pi + np.sqrt(arg) if arg > 0.0 else u * inv_pi
            return [2.0 * u * V, coef * (pf_u**3)]
        sol = solve_ivp(rhs, (1.0, 0.0), [0.0, 0.0], method='DOP853', rtol=tol, atol=tol)
        return sol.y[0, -1] - target, sol

    V_cell = 4.0 * np.pi * R0**3 / 3.0
    n_bar = Z / V_cell
    ef_bar = 0.5 * (3.0 * np.pi**2 * n_bar)**(2.0 / 3.0)
    lo = 0.0
    hi = max(2.0 * ef_bar + c_ex, 1.0)
    if shoot(lo)[0] > 0:
        return {'P_el_au': 0.0, 'P_el_GPa': 0.0, 'psi_b': 0.0}
    while shoot(hi)[0] < 0:
        hi *= 2.0
    psi_b = brentq(lambda s: shoot(s)[0], lo, hi, xtol=1e-13, rtol=1e-13)
    pf_b = inv_pi + np.sqrt(2.0 * psi_b)
    P_au = pf_b**5 / (15.0 * np.pi**2) - pf_b**4 / (12.0 * np.pi**3)
    return {'psi_b': psi_b, 'pf_b': pf_b, 'P_el_au': P_au, 'P_el_GPa': P_au * HA_TO_GPA}

def solve_tfq_T0(Z, R0, tol=1e-11):
    """Zero-temperature Kirzhnits-Kalitkin TFQ (order hbar^2 exchange + gradient correction)."""
    tf = solve_ft_tf(Z, R0, 0.0, tol=tol)
    mu = tf['mu']
    a = 4.0 * np.sqrt(2.0) * R0**2 / np.pi

    def integ_pair(mode):
        def rhs(u, y):
            W, V, Q, R = y
            arg = max(W + mu * u * u, 0.0)
            dW = 2.0 * u * V
            dV = (4.0 * a / 3.0) * (arg**1.5)
            dQ = 2.0 * u * R
            if mode == 'hom':
                dR = 2.0 * a * Q * np.sqrt(arg)
            else:
                dR = 2.0 * a * (Q * np.sqrt(arg) + (22.0 / 3.0) * u * arg)
            return [dW, dV, dQ, dR]
        y0 = [0.0, 0.0, 1.0, 1.0] if mode == 'hom' else [0.0, 0.0, 0.0, 0.0]
        return solve_ivp(rhs, (1.0, 0.0), y0, method='DOP853', rtol=tol, atol=tol)

    s_inh = integ_pair('inh')
    s_hom = integ_pair('hom')
    Q1 = -s_inh.y[2, -1] / s_hom.y[2, -1]
    dP_au = (mu**1.5 / (9.0 * np.pi**3)) * (2.0 * Q1 + 11.0 * np.sqrt(mu))
    return {'mu': mu, 'Q1': Q1, 'dP_au': dP_au, 'P_tf_au': tf['P_el_au'],
            'P_tfq_au': tf['P_el_au'] + dP_au, 'P_tfq_GPa': (tf['P_el_au'] + dP_au) * HA_TO_GPA,
            'ratio': dP_au / tf['P_el_au']}

# =============================================================================
# 2. NON-RELATIVISTIC ALL-ELECTRON AA-KS (LIBERMAN / TARTARUS GREEN FUNCTION)
# =============================================================================
# --- Exchange-Correlation Functionals ---
def xc_pz81(n):
    n = np.maximum(n, 1e-30)
    rs = (3.0 / (4.0 * np.pi * n))**(1.0 / 3.0)
    ex = -0.75 * (3.0 / np.pi)**(1.0 / 3.0) * n**(1.0 / 3.0)
    vx = (4.0 / 3.0) * ex
    ec = np.empty_like(rs)
    vc = np.empty_like(rs)
    hi = rs < 1.0
    lo = ~hi
    if np.any(hi):
        r = rs[hi]
        lnr = np.log(r)
        A, B, C, D = 0.0311, -0.048, 0.0020, -0.0116
        ec[hi] = A * lnr + B + C * r * lnr + D * r
        vc[hi] = A * lnr + (B - A / 3.0) + (2.0 / 3.0) * C * r * lnr + (2.0 * D - C) / 3.0 * r
    if np.any(lo):
        r = rs[lo]
        sq = np.sqrt(r)
        gam, b1, b2 = -0.1423, 1.0529, 0.3334
        den = 1.0 + b1 * sq + b2 * r
        ec[lo] = gam / den
        vc[lo] = ec[lo] * (1.0 + (7.0 / 6.0) * b1 * sq + (4.0 / 3.0) * b2 * r) / den
    return ex + ec, vx + vc

def xc_pw92(n):
    n = np.maximum(n, 1e-30)
    rs = (3.0 / (4.0 * np.pi * n))**(1.0 / 3.0)
    ex = -0.75 * (3.0 / np.pi)**(1.0 / 3.0) * n**(1.0 / 3.0)
    vx = (4.0 / 3.0) * ex
    A, a1 = 0.0310907, 0.21370
    b1, b2, b3, b4 = 7.5957, 3.5876, 1.6382, 0.49294
    rs12 = np.sqrt(rs)
    rs32 = rs * rs12
    rs2 = rs * rs
    Q0 = -2.0 * A * (1.0 + a1 * rs)
    Q1 = 2.0 * A * (b1 * rs12 + b2 * rs + b3 * rs32 + b4 * rs2)
    Q1p = A * (b1 / rs12 + 2.0 * b2 + 3.0 * b3 * rs12 + 4.0 * b4 * rs)
    ln_term = np.log(1.0 + 1.0 / Q1)
    ec = Q0 * ln_term
    dec_drs = -2.0 * A * a1 * ln_term - Q0 * Q1p / (Q1 * Q1 + Q1)
    vc = ec - (rs / 3.0) * dec_drs
    return ex + ec, vx + vc

def xc_dirac(n):
    n = np.maximum(n, 1e-30)
    ex = -0.75 * (3.0 / np.pi)**(1.0 / 3.0) * n**(1.0 / 3.0)
    vx = (4.0 / 3.0) * ex
    return ex, vx

def xc_none(n):
    return np.zeros_like(n), np.zeros_like(n)

XC_FUNCS = {'pz81': xc_pz81, 'pw92': xc_pw92, 'dirac': xc_dirac, 'none': xc_none}

# --- Grid & Poisson ---
def make_radial_grid(R0, N=300, alpha=6.5):
    x = np.linspace(0.0, 1.0, N + 1)
    dx = 1.0 / N
    c = R0 / np.expm1(alpha)
    ea = np.exp(alpha * x)
    r = c * (ea - 1.0)
    rp = alpha * c * ea
    w_x = np.ones(N + 1)
    w_x[1:N:2] = 4.0
    w_x[2:N - 1:2] = 2.0
    w_x *= dx / 3.0
    w_r = w_x * rp
    return {
        'x': x, 'dx': dx, 'r': r, 'rp': rp, 'rp2': rp * rp,
        'sqrt_rp': np.sqrt(rp), 'w_r': w_r, 'alpha': alpha, 'R0': R0, 'N': N
    }

def poisson_potential(grid, n_arr, Z):
    r = grid['r']
    rp = grid['rp']
    dx = grid['dx']
    f2 = 4.0 * np.pi * r * r * n_arr
    f1 = 4.0 * np.pi * r * n_arr
    Q_r = cumulative_simpson(f2 * rp, dx=dx, initial=0.0)
    I1_r = cumulative_simpson(f1 * rp, dx=dx, initial=0.0)
    I1_tot = I1_r[-1]
    V_H = np.zeros_like(r)
    V_H[1:] = Q_r[1:] / r[1:] + (I1_tot - I1_r[1:])
    V_H[0] = V_H[1]
    V_el = np.zeros_like(r)
    V_el[1:] = -Z / r[1:] + V_H[1:]
    V_el -= V_el[-1]
    V_el[0] = V_el[1]
    return V_el, V_H, Q_r[-1]

# --- Complex Spherical Hankel Functions (vectorized over l and z) ---
def sph_hankel_uh(l_max, z_arr):
    """
    Compute u_h(l, z) = z * h_l^(1)(z) and du_h/dz for l = 0..l_max.
    Normalized by exp(-i*z) to prevent overflow/underflow for large Im(z)!
    Note: ANY z-dependent factor cancels in P^R * P^I / W, so multiplying h_l by exp(-i*z)
    keeps uh and duh O(1) even when Im(z) = +100!
    """
    z = np.asarray(z_arr, dtype=np.complex128)
    nz = z.size
    # Scaled h_tilde_l(z) = exp(-i*z) * h_l^(1)(z):
    # h_tilde_0 = -i / z
    # h_tilde_1 = h_tilde_0 * (1/z - i)
    ht = np.zeros((l_max + 2, nz), dtype=np.complex128)
    ht[0] = -1j / z
    ht[1] = ht[0] * (1.0 / z - 1j)
    for l in range(1, l_max + 1):
        ht[l + 1] = ((2 * l + 1) / z) * ht[l] - ht[l - 1]
    uh = z[None, :] * ht[:l_max + 1]
    ls = np.arange(l_max + 1)[:, None]
    # Note: d/dz [z h_l] = e^{iz} * [ (l+1) ht_l - z ht_{l+1} ]!
    # So dividing BOTH uh and duh by e^{iz} preserves exact derivative ratio duh/uh!
    duh = (ls + 1) * ht[:l_max + 1] - z[None, :] * ht[1:l_max + 2]
    return uh, duh

def solve_greens_lz(grid, V_eff, Z, l_max, z_arr):
    """
    Vectorized 4th-order Numerov radial Green's function solver simultaneously
    over ALL l = 0..l_max and ALL complex energies z_arr (Im z > 0).
    Returns:
      TrG_r: shape (N+1, nz) = sum_{l=0}^{l_max} 2*(2l+1) * g_l(r, r; z)
      Stress_z: shape (nz,) = sum_{l=0}^{l_max} 2*(2l+1) * s_l(R0; z)
    """
    r = grid['r']
    rp = grid['rp']
    rp2 = grid['rp2']
    sqrt_rp = grid['sqrt_rp']
    h = grid['dx']
    h2 = h * h
    alpha = grid['alpha']
    R0 = grid['R0']
    N = grid['N']
    schw = 0.25 * alpha * alpha

    z = np.asarray(z_arr, dtype=np.complex128)
    nz = z.size
    nl = l_max + 1
    p = np.sqrt(2.0 * z)  # Im(p) > 0
    uh_R, duh_R = sph_hankel_uh(l_max, p * R0)  # shape (nl, nz)

    ls = np.arange(nl, dtype=np.float64)
    l_lp1 = ls * (ls + 1.0)
    deg = 2.0 * (2.0 * ls + 1.0)  # shape (nl,)

    # Flatten (l, z) -> M = nl * nz columns!
    M = nl * nz
    z_flat = np.tile(z, nl)
    p_flat = np.tile(p, nl)
    l_flat = np.repeat(ls, nz)
    ll_flat = np.repeat(l_lp1, nz)
    deg_flat = np.repeat(deg, nz)

    # Precompute Q(i, col) for i = 1..N -> shape (N, M)
    # Q = rp^2 * (2 V_eff(r) + l(l+1)/r^2 - 2 z) + alpha^2 / 4
    r_pos = r[1:]
    inv_r2 = 1.0 / (r_pos * r_pos)
    rp2_pos = rp2[1:]
    Q = (rp2_pos[:, None] * (2.0 * V_eff[1:, None] - 2.0 * z_flat[None, :]
                             + inv_r2[:, None] * ll_flat[None, :])) + schw

    A = 1.0 - (h2 / 12.0) * Q
    B = 2.0 + (5.0 * h2 / 6.0) * Q
    invA = 1.0 / A

    # --- Outward Numerov for yR = P^R / sqrt(rp) ---
    yR = np.zeros((N + 1, M), dtype=np.complex128)
    V0_loc = V_eff[1] + Z / r[1]
    c1 = -Z / (l_flat + 1.0)
    c2 = (Z * Z / (l_flat + 1.0) + (V0_loc - z_flat)) / (2.0 * l_flat + 3.0)
    # Start normalized at r[1] so NO underflow for ANY l!
    # P(r1) = 1 * (1 + c1 r1 + c2 r1^2), P(r2) = (r2/r1)^(l+1) * (1 + c1 r2 + c2 r2^2)
    rat = r[2] / r[1]
    yR[1] = (1.0 + c1 * r[1] + c2 * (r[1]**2)) / sqrt_rp[1]
    yR[2] = (rat**(l_flat + 1.0)) * (1.0 + c1 * r[2] + c2 * (r[2]**2)) / sqrt_rp[2]

    # Track rescaling safely without rescaling entire history: store scale_R[i] or rescale history only when triggered
    for i in range(2, N):
        yR[i + 1] = (B[i - 1] * yR[i] - A[i - 2] * yR[i - 1]) * invA[i]
        if (i & 15) == 0:
            mx = np.abs(yR[i + 1])
            big = mx > 1e60
            if np.any(big):
                fac = np.where(big, 1.0 / np.maximum(mx, 1.0), 1.0)
                yR[:i + 2] *= fac[None, :]

    # --- Inward Numerov for yI = P^I / sqrt(rp) ---
    yI = np.zeros((N + 1, M), dtype=np.complex128)
    P_R = uh_R.reshape(M)
    dP_dr_R = p_flat * duh_R.reshape(M)
    yN = P_R / sqrt_rp[N]
    dyN = (dP_dr_R * rp[N] - 0.5 * alpha * P_R) / sqrt_rp[N]
    # Normalize at R0
    normI = np.maximum(np.abs(yN), 1e-300)
    yN /= normI
    dyN /= normI
    yI[N] = yN

    # One RK4 step backward from x=1 to x=1-h
    Q_N = Q[N - 1]
    Q_Nm1 = Q[N - 2]
    Q_Nm2 = Q[N - 3]
    Q_mid = 0.375 * Q_N + 0.75 * Q_Nm1 - 0.125 * Q_Nm2
    dh = -h
    k1y = dyN
    k1v = Q_N * yN
    k2y = dyN + 0.5 * dh * k1v
    k2v = Q_mid * (yN + 0.5 * dh * k1y)
    k3y = dyN + 0.5 * dh * k2v
    k3v = Q_mid * (yN + 0.5 * dh * k2y)
    k4y = dyN + dh * k3v
    k4v = Q_Nm1 * (yN + dh * k3y)
    yI[N - 1] = yN + (dh / 6.0) * (k1y + 2.0 * k2y + 2.0 * k3y + k4y)

    for i in range(N - 1, 1, -1):
        yI[i - 1] = (B[i - 1] * yI[i] - A[i] * yI[i + 1]) * invA[i - 2]
        if (i & 15) == 0:
            mx = np.abs(yI[i - 1])
            big = mx > 1e60
            if np.any(big):
                fac = np.where(big, 1.0 / np.maximum(mx, 1.0), 1.0)
                yI[i - 1:] *= fac[None, :]
                dyN *= fac

    # 5-point O(h^4) backward derivative of yR at x = 1
    dyR_N = (25.0 * yR[N] - 48.0 * yR[N - 1] + 36.0 * yR[N - 2] - 16.0 * yR[N - 3] + 3.0 * yR[N - 4]) / (12.0 * h)
    W = yR[N] * dyN - dyR_N * yI[N]

    # Sum deg * g_l(r, r; z) over l:
    # g_l(r, r; z) = 2 * rp(r) * yR(r) * yI(r) / W
    coef = (2.0 * deg_flat / W)  # shape (M,)
    # Reshape (N+1, nl, nz) and sum over l
    prod = (yR * yI) * coef[None, :]
    TrG_r = rp[:, None] * np.sum(prod.reshape(N + 1, nl, nz), axis=1)

    # Boundary stress-tensor term at r = R0
    PR_N = yR[N] * sqrt_rp[N]
    PI_N = yI[N] * sqrt_rp[N]
    dPR_N = (dyR_N * sqrt_rp[N] + 0.5 * alpha * PR_N) / rp[N]
    dPI_N = (dyN * sqrt_rp[N] + 0.5 * alpha * PI_N) / rp[N]
    gN = 2.0 * PR_N * PI_N / W
    s_flat = deg_flat * 0.5 * (
        2.0 * dPR_N * dPI_N / W
        - (2.0 / R0) * (PR_N * dPI_N + dPR_N * PI_N) / W
        + (2.0 * z_flat - (ll_flat - 1.0) / (R0 * R0)) * gN
    )
    Stress_z = np.sum(s_flat.reshape(nl, nz), axis=0)
    return TrG_r, Stress_z

def find_bound_states(grid, V_eff, Z, l_max_b=3, e_bot=None):
    """
    Find all discrete bound eigenstates (epsilon < 0) in V_eff(r) (with V_eff(r>=R0)=0)
    matching the decaying spherical Hankel boundary condition at r = R0:
      d/dr ln P_l(R0) = d/dr ln [r k_l(kappa r)]|_{R0},  kappa = sqrt(-2*eps).
    Uses exact node-counting + Brent root finding!
    Returns list of dicts: (n, l, eps, P_norm_inside, frac_inside).
    """
    r = grid['r']
    rp = grid['rp']
    rp2 = grid['rp2']
    sqrt_rp = grid['sqrt_rp']
    h = grid['dx']
    h2 = h * h
    alpha = grid['alpha']
    R0 = grid['R0']
    N = grid['N']
    schw = 0.25 * alpha * alpha
    if e_bot is None:
        e_bot = -0.60 * Z * Z - 5.0
    V0_loc = V_eff[1] + Z / r[1]
    r_pos = r[1:]
    inv_r2 = 1.0 / (r_pos * r_pos)
    rp2_pos = rp2[1:]

    def shoot_real(l, eps):
        """Integrate outward; return (nodes, log_deriv_mismatch, P_arr)."""
        Q = rp2_pos * (2.0 * (V_eff[1:] - eps) + l * (l + 1.0) * inv_r2) + schw
        A = 1.0 - (h2 / 12.0) * Q
        B = 2.0 + (5.0 * h2 / 6.0) * Q
        y = np.zeros(N + 1)
        c1 = -Z / (l + 1.0)
        c2 = (Z * Z / (l + 1.0) + (V0_loc - eps)) / (2.0 * l + 3.0)
        rat = r[2] / r[1]
        y[1] = (1.0 + c1 * r[1] + c2 * r[1]**2) / sqrt_rp[1]
        y[2] = (rat**(l + 1.0)) * (1.0 + c1 * r[2] + c2 * r[2]**2) / sqrt_rp[2]
        nodes = 0
        for i in range(2, N):
            y[i + 1] = (B[i - 1] * y[i] - A[i - 2] * y[i - 1]) / A[i]
            if y[i + 1] * y[i] < 0.0:
                nodes += 1
            if abs(y[i + 1]) > 1e60:
                fac = 1.0 / abs(y[i + 1])
                y[:i + 2] *= fac
        # Outward log-derivative of P(r) at r = R0
        dy_N = (25.0 * y[N] - 48.0 * y[N - 1] + 36.0 * y[N - 2] - 16.0 * y[N - 3] + 3.0 * y[N - 4]) / (12.0 * h)
        P = y * sqrt_rp
        dP_R = (dy_N * sqrt_rp[N] + 0.5 * alpha * P[N]) / rp[N]
        # Exact decaying outer solution u_out(r) = r k_l(kappa r), kappa = sqrt(-2*eps)
        kap = np.sqrt(-2.0 * eps)
        x = kap * R0
        # k_0(x) = e^{-x}/x, k_1(x) = e^{-x}/x * (1 + 1/x), k_{l+1} = k_{l-1} + (2l+1)/x * k_l
        ks = [1.0 / x, (1.0 + 1.0 / x) / x]
        for m in range(1, l + 1):
            ks.append(ks[m - 1] + ((2 * m + 1) / x) * ks[m])
        # d/dx [x k_l(x)] = (l+1) k_l(x) - x k_{l+1}(x) ? CHECK for l=0:
        # x k_0(x) = e^{-x}, deriv = -e^{-x}; (1)/x - x*(1+1/x)/x = 1/x - 1 - 1/x = -1! EXACT!
        u_out = x * ks[l]
        du_out = kap * ((l + 1) * ks[l] - x * ks[l + 1])
        # Matching condition: P'(R0)/P(R0) = du_out / u_out  <=>  dP_R * u_out - P(R0) * du_out = 0
        # Wait: use phase angle theta = atan2(P(R0), dP_R - (du_out/u_out)*P(R0)) or direct ratio!
        # Wait: at a bound state with n_r nodes inside (0, R0), as eps increases, nodes count jumps
        # or mismatch changes sign monotonically between poles where P(R0)=0!
        # Better: count total nodes + sign of mismatch!
        ratio_out = du_out / u_out  # negative!
        return nodes, dP_R - ratio_out * P[N], P, kap, ks

    bound = []
    for l in range(l_max_b + 1):
        # Scan nodes at e_top = -1e-6 to know how many bound states exist for this l!
        # Even better: check nodes at e_top = -1e-7
        n_top, mis_top, _, _, _ = shoot_real(l, -1e-7)
        # Note: if mis_top has opposite sign to (-1)^n_top? Let's check:
        # At very negative eps, P(r) > 0 everywhere (0 nodes) and P'(R0) > 0 while ratio_out < 0,
        # so dP_R - ratio_out * P(R0) > 0!
        # When 1st bound state (0 nodes) appears below e_top, P'(R0)/P(R0) < ratio_out < 0,
        # so dP_R - ratio_out * P(R0) < 0 (if 0 nodes)!
        # More generally, an eigenstate with k nodes has:
        #   below eps_k: either nodes < k, OR (nodes == k and (-1)^k * mis > 0)
        #   above eps_k: either nodes > k, OR (nodes == k and (-1)^k * mis < 0)
        # Let's define monotonic index S(eps) = nodes + (1 if (-1)^nodes * mis < 0 else 0)!
        def count_states_below(eps):
            nd, mis, _, _, _ = shoot_real(l, eps)
            extra = 1 if (((-1)**nd) * mis < 0.0) else 0
            return nd + extra

        n_bound = count_states_below(-1e-7)
        for nr in range(n_bound):
            # Target: S(eps) transitions from nr to nr + 1!
            lo = e_bot
            hi = -1e-7
            # Bisect until both lo and hi have nodes == nr (no pole in between!) or narrow bracket
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                if count_states_below(mid) <= nr:
                    lo = mid
                else:
                    hi = mid
                if hi - lo < 1e-11 * max(1.0, abs(mid)):
                    break
            eps = 0.5 * (lo + hi)
            _, _, P, kap, ks = shoot_real(l, eps)
            # Normalize over ALL SPACE (0 to inf) as in Liberman/Tartarus Eq. (325)!
            norm_in = float(np.sum(grid['w_r'] * P * P))
            # Outer tail integral int_{R0}^inf [P(R0) * (r k_l(kap r)) / (R0 k_l(kap R0))]^2 dr:
            # Exact analytic integral of r^2 k_l(kap r)^2 from R0 to inf:
            # int_x^inf t^2 k_l(t)^2 dt = (x^3 / 2) * [ k_{l+1}(x)*k_{l-1}(x) - k_l(x)^2 ] (for l>=1)
            # For l=0: int_{R0}^inf e^{-2 kap (r - R0)} dr = 1 / (2 kap)!
            # Use simple Gauss-Laguerre quadrature for exact outer tail for any l!
            t_gl, w_gl = np.polynomial.laguerre.laggauss(24)
            # r = R0 + t / (2 kap), dr = dt / (2 kap), factor e^{-2 kap (r - R0)} = e^{-t} absorbed in Laguerre weight!
            r_out = R0 + t_gl / (2.0 * kap)
            x_out = kap * r_out
            # Compute scaled k_l(x_out) = e^{x_out} * k_l^{true}(x_out)
            k_out = [1.0 / x_out, (1.0 + 1.0 / x_out) / x_out]
            for m in range(1, l + 1):
                k_out.append(k_out[m - 1] + ((2 * m + 1) / x_out) * k_out[m])
            rat_out = (x_out * k_out[l]) / (kap * R0 * ks[l])
            norm_out = (P[N]**2) * float(np.dot(w_gl, rat_out * rat_out)) / (2.0 * kap)
            tot_norm = norm_in + norm_out
            P_norm = P / np.sqrt(tot_norm)
            bound.append({
                'n': nr + l + 1, 'l': l, 'eps': eps,
                'P': P_norm, 'frac_in': norm_in / tot_norm
            })
    return sorted(bound, key=lambda s: s['eps'])

def solve_aaks(Z, R0, T_K, xc='pz81', N=280, alpha=6.0, l_max=None, max_iter=45, tol=1e-7, verbose=False):
    """
    Fast, accurate self-consistent Liberman/Tartarus AA-KS solver.
    Uses hybrid core-orbital + complex-contour Green's function (Starrett et al. CPC 2019):
      - Bound states with eps < e_min are treated as exact bound orbitals
      - Everything above e_min (weakly bound states, resonances, continuum) is integrated
        along a smooth rectangular complex contour with exact free-electron subtraction.
    """
    T = T_K / HA_TO_K
    V_cell = 4.0 * np.pi * R0**3 / 3.0
    grid = make_radial_grid(R0, N=N, alpha=alpha)
    r = grid['r']
    w_r = grid['w_r']
    xc_fn = XC_FUNCS[xc]

    # Initial guess from exact FT-TF
    tf = solve_ft_tf(Z, R0, T_K, tol=1e-10)
    mu = tf['mu']
    u_grid = np.sqrt(r / R0)
    sol_u = tf['sol'].t[::-1]
    sol_W = tf['sol'].y[0, ::-1]
    W_grid = np.interp(u_grid, sol_u, sol_W)
    n_e = np.empty_like(r)
    for i in range(1, N + 1):
        eta = (W_grid[i] + mu * u_grid[i]**2) / (T * u_grid[i]**2)
        n_e[i] = ((2.0 * T)**1.5 / (2.0 * np.pi**2)) * fermi_dirac(0.5, eta)
    n_e[0] = n_e[1]
    n_e *= Z / float(np.sum(w_r * 4.0 * np.pi * r**2 * n_e))

    V_el, V_H, _ = poisson_potential(grid, n_e, Z)
    exc, vxc = xc_fn(n_e)
    V_eff = V_el + vxc - vxc[-1]

    # Adaptive l_max: ensure convergence well past p_max * R0
    p_est = np.sqrt(2.0 * max(mu + 15.0 * T, 2.0))
    if l_max is None:
        l_use = max(14, int(1.6 * p_est * R0) + 12)
    else:
        l_use = l_max

    # Cache for free Green's function on a given contour z_c
    V_zero = np.zeros_like(V_eff)

    def choose_e_min(bound_states):
        """
        Place contour lower edge e_min cleanly inside a wide energy gap below any
        states near threshold (eps > -3 Ha), avoiding poles near e_min!
        Specifically: any bound state with eps < -2.0 Ha and separated from the next
        state (or 0) by > 2.0 Ha is put into core; e_min sits at the midpoint of that gap!
        """
        if not bound_states:
            return -2.0
        # Check largest gap below 0 among bound states
        es = [b['eps'] for b in bound_states] + [0.0]
        e_min = -1.5
        # Walk downward from 0 to find first gap >= 2.0 Ha where lower state is < -1.5 Ha
        # Wait: we want ALL deeply bound states (e.g. 1s at -38 Ha, and 2s/2p if < -3 Ha)
        # treated as exact orbitals, while any state > -2.5 Ha is inside the contour!
        for k in range(len(es) - 2, -1, -1):
            if es[k] < -2.0 and (es[k + 1] - es[k]) >= 1.5:
                e_min = 0.5 * (es[k] + min(es[k + 1], -0.5))
                return e_min
        # Otherwise put all states inside contour!
        return min(es[0] - 5.0, -2.0)

    def build_contour(e_min, mu_val):
        e_max = max(mu_val + 26.0 * T, 2.5)
        # Keep n_mat small (4..10) so Matsubara pole evaluation is < 2 ms!
        # Want y_c in [0.25, 1.5] Ha (or scaled with mu when mu is huge!)
        y_target = max(0.25, min(2.0, 0.15 * max(mu_val, 1.0)))
        n_mat = max(1, min(10, int(round(y_target / (2.0 * np.pi * T)))))
        y_c = 2.0 * np.pi * T * n_mat
        # If T is very small (e.g. 3000 K -> 2*pi*T = 0.0597 Ha, 10*2*pi*T = 0.597 Ha -> PERFECT!)
        xv, wv = np.polynomial.legendre.leggauss(10)
        splits = [e_min]
        for pt in [-5.0, -1.0, 0.0, mu_val - 2.0 * y_c, mu_val, mu_val + 2.0 * y_c]:
            if e_min + 0.3 < pt < e_max - 0.3:
                splits.append(pt)
        splits.append(e_max)
        splits = sorted(set(splits))
        clean = [splits[0]]
        for s in splits[1:]:
            if s - clean[-1] > 0.15:
                clean.append(s)
        if clean[-1] < e_max:
            clean[-1] = e_max

        z_list, dz_list = [], []
        t1 = 0.5 * y_c * (xv + 1.0)
        z_list.append(e_min + 1j * t1)
        dz_list.append(1j * 0.5 * y_c * wv)
        for a, b in zip(clean[:-1], clean[1:]):
            n_gl = 14 if (b - a) < 10.0 else 22
            xh, wh = np.polynomial.legendre.leggauss(n_gl)
            xs = 0.5 * (b - a) * xh + 0.5 * (b + a)
            z_list.append(xs + 1j * y_c)
            dz_list.append((0.5 * (b - a) * wh).astype(np.complex128))
        t3 = 0.5 * y_c * (1.0 - xv)
        z_list.append(e_max + 1j * t3)
        dz_list.append(-1j * 0.5 * y_c * wv)
        return np.concatenate(z_list), np.concatenate(dz_list), n_mat, y_c

    # Anderson mixing history
    hist_in = []
    hist_res = []
    m_and = 5

    # Cache contour free Green's function
    last_contour_key = None
    TrG0_c_cache, Str0_c_cache = None, None
    z_c = dz_c = None
    n_mat = 6

    for it in range(max_iter):
        bound = find_bound_states(grid, V_eff, Z, l_max_b=3)
        e_min = choose_e_min(bound)
        core_states = [b for b in bound if b['eps'] < e_min]

        # Rebuild contour if first iter or mu/e_min shifted noticeably
        ckey = (round(e_min, 2), round(mu, 1))
        if last_contour_key != ckey:
            z_c, dz_c, n_mat, y_c = build_contour(e_min, mu)
            TrG0_c_cache, Str0_c_cache = solve_greens_lz(grid, V_zero, 0.0, l_use, z_c)
            last_contour_key = ckey

        TrG_c, Str_c = solve_greens_lz(grid, V_eff, Z, l_use, z_c)
        dTrG_c = TrG_c - TrG0_c_cache
        dStr_c = Str_c - Str0_c_cache

        # Precompute core density & core band energy per unit occupation
        core_4pir2_list = [(2.0 * (2 * b['l'] + 1)) * (b['P']**2) for b in core_states]
        core_eps = [b['eps'] for b in core_states]
        core_N_in = [2.0 * (2 * b['l'] + 1) * b['frac_in'] for b in core_states]

        def eval_at_mu(mu_try, full=False):
            zm = mu_try + 1j * np.pi * T * (2 * np.arange(1, n_mat + 1) - 1)
            TrG_m, Str_m = solve_greens_lz(grid, V_eff, Z, l_use, zm)
            TrG0_m, Str0_m = solve_greens_lz(grid, V_zero, 0.0, l_use, zm)
            dTrG_m = TrG_m - TrG0_m
            dStr_m = Str_m - Str0_m

            arg_c = (z_c - mu_try) / T
            f_c = np.where(arg_c.real > 60.0, 0.0,
                  np.where(arg_c.real < -60.0, 1.0,
                           1.0 / (np.exp(np.clip(arg_c.real, -60.0, 60.0) + 1j * arg_c.imag) + 1.0)))

            # Core contribution
            N_core = 0.0
            E_core = 0.0
            n_core_4pir2 = np.zeros_like(r) if full else None
            for idx, b in enumerate(core_states):
                xa = (b['eps'] - mu_try) / T
                fb = 1.0 if xa < -60.0 else (0.0 if xa > 60.0 else 1.0 / (np.exp(xa) + 1.0))
                N_core += fb * core_N_in[idx]
                E_core += fb * core_N_in[idx] * b['eps']
                if full:
                    n_core_4pir2 += fb * core_4pir2_list[idx]

            # Free electron part
            n0 = ((2.0 * T)**1.5 / (2.0 * np.pi**2)) * fermi_dirac(0.5, mu_try / T)
            if not full:
                dDos_c = w_r @ dTrG_c
                dDos_m = w_r @ dTrG_m
                dN = (-1.0 / np.pi) * np.imag(np.sum(f_c * dDos_c * dz_c)) + 2.0 * T * np.real(np.sum(dDos_m))
                return N_core + V_cell * n0 + dN

            dn_4pir2 = (-1.0 / np.pi) * np.imag(dTrG_c @ (f_c * dz_c)) + 2.0 * T * np.real(np.sum(dTrG_m, axis=1))
            n_4pir2 = n_core_4pir2 + 4.0 * np.pi * r * r * n0 + dn_4pir2
            N_tot = float(np.sum(w_r * n_4pir2))

            dDos_c = w_r @ dTrG_c
            dDos_m = w_r @ dTrG_m
            dE_band = (-1.0 / np.pi) * np.imag(np.sum(f_c * z_c * dDos_c * dz_c)) + 2.0 * T * np.real(np.sum(zm * dDos_m))
            P0 = (2.0 * np.sqrt(2.0) / (3.0 * np.pi**2)) * (T**2.5) * fermi_dirac(1.5, mu_try / T)
            E_band = E_core + 1.5 * V_cell * P0 + dE_band

            # Stress-tensor kinetic pressure (core bound tails at R0 + contour/free):
            # Core bound contribution at R0 is tiny when deeply bound, include it cleanly!
            dP_str_core = 0.0
            for idx, b in enumerate(core_states):
                xa = (b['eps'] - mu_try) / T
                fb = 1.0 if xa < -60.0 else (0.0 if xa > 60.0 else 1.0 / (np.exp(xa) + 1.0))
                P_b = b['P']
                # Exact outer decaying log-deriv at R0:
                kap = np.sqrt(-2.0 * b['eps'])
                xR = kap * R0
                ks = [1.0 / xR, (1.0 + 1.0 / xR) / xR]
                for m in range(1, b['l'] + 1):
                    ks.append(ks[m - 1] + ((2 * m + 1) / xR) * ks[m])
                dPR = P_b[N] * kap * ((b['l'] + 1) * ks[b['l']] - xR * ks[b['l'] + 1]) / (xR * ks[b['l']])
                ll = b['l'] * (b['l'] + 1.0)
                st = 0.5 * (dPR**2 - (2.0 / R0) * P_b[N] * dPR + (2.0 * b['eps'] - (ll - 1.0) / (R0**2)) * P_b[N]**2)
                dP_str_core += fb * 2.0 * (2 * b['l'] + 1) * st / (4.0 * np.pi * R0**2)

            dP_str = ((-1.0 / np.pi) * np.imag(np.sum(f_c * dStr_c * dz_c)) + 2.0 * T * np.real(np.sum(dStr_m))) / (4.0 * np.pi * R0**2)
            P_str_kin = P0 + dP_str + dP_str_core
            return n_4pir2, N_tot, E_band, P_str_kin, P0

        # Fast secant + fallback Brent for mu
        mu_tol = 1e-9 if it >= 3 else 1e-6
        f0 = eval_at_mu(mu) - Z
        step = max(0.02, 0.05 * abs(mu), 1.5 * T)
        if f0 > 0:
            hi, f_hi = mu, f0
            lo = mu - step
            f_lo = eval_at_mu(lo) - Z
            while f_lo > 0:
                hi, f_hi = lo, f_lo
                step *= 2.0
                lo -= step
                f_lo = eval_at_mu(lo) - Z
        else:
            lo, f_lo = mu, f0
            hi = mu + step
            f_hi = eval_at_mu(hi) - Z
            while f_hi < 0:
                lo, f_lo = hi, f_hi
                step *= 2.0
                hi += step
                f_hi = eval_at_mu(hi) - Z
        mu_new = brentq(lambda m: eval_at_mu(m) - Z, lo, hi, xtol=mu_tol, rtol=mu_tol)
        n_4pir2, N_tot, E_band, P_str_kin, P0 = eval_at_mu(mu_new, full=True)

        n_new = np.zeros_like(r)
        n_new[1:] = np.maximum(n_4pir2[1:] / (4.0 * np.pi * r[1:]**2), 1e-30)
        n_new[0] = n_new[1]

        V_el_new, V_H_new, _ = poisson_potential(grid, n_new, Z)
        exc_new, vxc_new = xc_fn(n_new)
        V_eff_new = V_el_new + vxc_new - vxc_new[-1]

        res_vec = r * (V_eff_new - V_eff)
        err = float(np.sqrt(np.sum(w_r * res_vec**2) / max(np.sum(w_r * (r * V_eff_new)**2), 1e-12)))
        if verbose and (it < 4 or it % 5 == 0 or err < tol):
            print(f"  iter {it:2d}: mu={mu_new:+.6f} Ha, e_min={e_min:+.2f}, core={len(core_states)}, N={N_tot:.7f}, err={err:.2e}")
        mu = mu_new
        if err < tol:
            n_e, V_el, V_H, exc, vxc, V_eff = n_new, V_el_new, V_H_new, exc_new, vxc_new, V_eff_new
            break

        # Anderson acceleration on r * V_eff!
        vin = r * V_eff
        hist_in.append(vin.copy())
        hist_res.append(res_vec.copy())
        if len(hist_in) > m_and:
            hist_in.pop(0)
            hist_res.pop(0)
        beta = 0.35
        if len(hist_in) >= 2:
            k = len(hist_in) - 1
            dR = np.column_stack([hist_res[j + 1] - hist_res[j] for j in range(k)])
            dX = np.column_stack([hist_in[j + 1] - hist_in[j] for j in range(k)])
            # Weighted least squares with sqrt(w_r)
            sw = np.sqrt(w_r)
            dRw = dR * sw[:, None]
            rw = hist_res[-1] * sw
            # Tikhonov-regularized solve for stability
            G_mat = dRw.T @ dRw + 1e-12 * np.eye(k) * np.trace(dRw.T @ dRw + 1e-30)
            rhs_vec = dRw.T @ rw
            try:
                gam = np.linalg.solve(G_mat, rhs_vec)
                v_next = hist_in[-1] - dX @ gam + beta * (hist_res[-1] - dR @ gam)
            except np.linalg.LinAlgError:
                v_next = vin + beta * res_vec
        else:
            v_next = vin + beta * res_vec
        V_eff = np.zeros_like(r)
        V_eff[1:] = v_next[1:] / r[1:]
        V_eff -= V_eff[-1]
        V_eff[0] = V_eff[1]

    # Final energies & pressures
    E_el = float(np.sum(w_r[1:] * 4.0 * np.pi * r[1:]**2 * n_e[1:] * (-Z / r[1:] + 0.5 * V_H[1:])))
    E_veff = float(np.sum(w_r[1:] * 4.0 * np.pi * r[1:]**2 * n_e[1:] * V_eff[1:]))
    T_k = E_band - E_veff
    F_xc = float(np.sum(w_r[1:] * 4.0 * np.pi * r[1:]**2 * n_e[1:] * exc[1:]))
    int_nvxc = float(np.sum(w_r[1:] * 4.0 * np.pi * r[1:]**2 * n_e[1:] * vxc[1:]))
    P_xc_vir = (int_nvxc - F_xc) / V_cell
    P_xc_surf = n_e[-1] * (vxc[-1] - exc[-1])

    P_vir = (2.0 * T_k + E_el) / (3.0 * V_cell) + P_xc_vir
    P_str = P_str_kin + P_xc_surf
    P_ion_id = T / V_cell

    # Final bound-state spectrum
    bound_final = find_bound_states(grid, V_eff, Z, l_max_b=3)
    shells = [(f"{b['n']}{'spdf'[b['l']]}", b['eps'], b['frac_in']) for b in bound_final]

    return {
        'rho': rws_to_rho(R0), 'R0': R0, 'T_K': T_K, 'mu': mu,
        'P_vir_GPa': P_vir * HA_TO_GPA, 'P_str_GPa': P_str * HA_TO_GPA,
        'P_ion_id_GPa': P_ion_id * HA_TO_GPA,
        'P_TF_GPa': tf['P_el_GPa'], 'U_Ha': E_el + T_k + F_xc,
        'T_k': T_k, 'E_el': E_el, 'F_xc': F_xc,
        'n_edge': n_e[-1], 'shells': shells, 'err': err, 'it': it + 1, 'l_use': l_use,
        'n_e': n_e, 'V_eff': V_eff, 'r': r, 'w_r': w_r
    }


# =============================================================================
# 3. WIGNER-SEITZ BAND-EDGE CORE-SHELL SOLVER (AVION)
# =============================================================================
def solve_ws_bands_for_l(grid, V_eff, Z, l, n_max_eigs=None, e_cut=None):
    """
    Solve the symmetric tridiagonal Liouville-transformed radial Schrodinger equation
    for both Neumann (d(P/r)/dr|_{R0}=0) and Dirichlet (P(R0)=0) boundary conditions!
    Returns (eps_lo, vecs_lo, eps_hi, vecs_hi) where vecs are normalized P(r) on grid['r']
    satisfying sum(w_r * P^2) = 1.
    """
    r = grid['r']
    rp = grid['rp']
    h = grid['dx']
    alpha = grid['alpha']
    R0 = grid['R0']
    N = grid['N']
    inv_h2 = 1.0 / (h * h)

    # Interior nodes i = 1..N-1 (for Dirichlet) and i = 1..N (for Neumann with half-weight at N)
    # Wait: check trapezoidal inner product on x in [0, 1] with phi_0 = 0:
    #   int_0^1 phi(x)^2 dx ~ h * (sum_{i=1}^{N-1} phi_i^2 + 0.5 * phi_N^2).
    # In variable phi_i = sqrt(rp_i) * P_i:
    #   H = -0.5 * S * D2 * S + diag(alpha^2/(8 rp^2) + V_eff + l(l+1)/(2 r^2))
    # where S_i = 1 / rp_i.
    # For Dirichlet (P_N = 0): nodes i = 1..N-1 (size M_d = N - 1)
    #   (-D2)_{i,i} = 2/h^2,  (-D2)_{i,i+1} = -1/h^2.
    #   diag_i = S_i^2 / h^2 + alpha^2/(8 rp_i^2) + V_eff[i] + l(l+1)/(2 r_i^2)
    #   off_i  = -0.5 * S_i * S_{i+1} / h^2.
    #Wait: check! For -0.5 * (S D2 S)_{i,i} = -0.5 * S_i * (-2/h^2) * S_i = +S_i^2 / h^2. EXACT!
    # For -0.5 * (S D2 S)_{i,i+1} = -0.5 * S_i * (+1/h^2) * S_{i+1} = -0.5 * S_i * S_{i+1} / h^2. EXACT!

    idx_d = np.arange(1, N)
    S_d = 1.0 / rp[idx_d]
    pot_d = (alpha * alpha) / (8.0 * rp[idx_d]**2) + V_eff[idx_d] + 0.5 * l * (l + 1.0) / (r[idx_d]**2)
    # Small cusp correction at i=1 for l=0: wait, at r1 ~ 1e-5 R0, let's check 1s eigenvalue of H atom!
    diag_d = (S_d * S_d) * inv_h2 + pot_d
    off_d = -0.5 * (S_d[:-1] * S_d[1:]) * inv_h2

    # Neumann BC (size M_n = N, nodes i = 1..N with hat_phi_N = phi_N / sqrt(2)):
    #   gamma_N = rp[N]/R0 - 0.5*alpha
    #   (-D2)_{N,N} = 2*(1 - h*gamma_N)/h^2  => -0.5 * S_N^2 * (-2*(1-h*gamma_N)/h^2) = S_N^2 * (1 - h*gamma_N) / h^2
    #   (-D2)_{N-1,N} = -sqrt(2)/h^2         => -0.5 * S_{N-1}*S_N * sqrt(2)/h^2
    idx_n = np.arange(1, N + 1)
    S_n = 1.0 / rp[idx_n]
    pot_n = (alpha * alpha) / (8.0 * rp[idx_n]**2) + V_eff[idx_n] + 0.5 * l * (l + 1.0) / (r[idx_n]**2)
    gamma_N = rp[N] / R0 - 0.5 * alpha
    diag_n = (S_n * S_n) * inv_h2 + pot_n
    diag_n[-1] = (S_n[-1] * S_n[-1]) * (1.0 - h * gamma_N) * inv_h2 + pot_n[-1]
    off_n = -0.5 * (S_n[:-1] * S_n[1:]) * inv_h2
    off_n[-1] *= np.sqrt(2.0)

    if e_cut is not None:
        w_lo, v_lo = eigh_tridiagonal(diag_n, off_n, select='v', select_range=(-1e9, e_cut))
        w_hi, v_hi = eigh_tridiagonal(diag_d, off_d, select='v', select_range=(-1e9, e_cut))
    elif n_max_eigs is not None:
        kmax = min(n_max_eigs - 1, N - 2)
        w_lo, v_lo = eigh_tridiagonal(diag_n, off_n, select='i', select_range=(0, kmax))
        w_hi, v_hi = eigh_tridiagonal(diag_d, off_d, select='i', select_range=(0, kmax))
    else:
        w_lo, v_lo = eigh_tridiagonal(diag_n, off_n)
        w_hi, v_hi = eigh_tridiagonal(diag_d, off_d)

    # Convert eigenvectors back to P(r) on full grid 0..N normalized so int_0^{R0} P(r)^2 dr = 1
    # Note: v_lo has sum_{i=1}^{N-1} phi_i^2 + hat_phi_N^2 = 1 => int phi^2 dx = h * 1, so P = phi / sqrt(h * rp)
    # Wait: undo hat_phi_N = phi_N / sqrt(2) => phi_N = sqrt(2) * v_lo[-1]!
    P_lo = np.zeros((N + 1, len(w_lo)))
    if len(w_lo) > 0:
        P_lo[1:N, :] = v_lo[:-1, :] / np.sqrt(h * rp[1:N, None])
        P_lo[N, :] = (np.sqrt(2.0) * v_lo[-1, :]) / np.sqrt(h * rp[N])
        # Exact Simpson renormalization
        norms = np.sqrt(grid['w_r'] @ (P_lo * P_lo))
        P_lo /= norms[None, :]

    P_hi = np.zeros((N + 1, len(w_hi)))
    if len(w_hi) > 0:
        P_hi[1:N, :] = v_hi / np.sqrt(h * rp[1:N, None])
        norms = np.sqrt(grid['w_r'] @ (P_hi * P_hi))
        P_hi /= norms[None, :]

    return w_lo, P_lo, w_hi, P_hi

def solve_avion(Z, R0, T_K, xc='pz81', N=220, alpha=6.5, max_iter=50, tol=1e-8, n_band_quad=6, verbose=False):
    """
    Self-consistent AvIon Wigner-Seitz Band-Edge All-Electron Kohn-Sham solver.
    Each band (k, l) spans [eps^-, eps^+] with Hubbard semicircular DOS:
      g(eps) = (2 / (pi delta^2)) * sqrt((eps^+ - eps)(eps - eps^-)), delta = 0.5*(eps^+ - eps^-).
    Notice: with change of variable eps = e_mid + delta * cos(theta), theta in [0, pi],
      g(eps) d eps = (2/pi) sin^2(theta) d theta!
    Even better: Gauss-Chebyshev of the 2nd kind integrates f(eps) g(eps) d eps with weight
    sqrt(1 - t^2) EXACTLY with n_q = 8 points (or 16 near mu)!
    Wait: for spatial density |P_{eps, l}(r)|^2 inside a band [eps^-, eps^+],
    Massacrier et al. (2021) evaluate P_{eps, l}(r) inside the band; to keep it blazing fast
    AND accurate: linear interpolation of |P|^2 between |P^-(r)|^2 and |P^+(r)|^2 across the band
    (with weight (1 - s)|P^-|^2 + s |P^+|^2 where s = (eps - eps^-)/(eps^+ - eps^-) = (1+t)/2)
    satisfies exact normalization int P^2 dr = 1 at every energy, reproduces exact bound states
    (where P^- = P^+), AND reproduces the exact Wigner-Seitz midpoint density for broad bands!
    Let's ALSO verify against exact mid-band wavefunctions!
    """
    T = T_K / HA_TO_K
    V_cell = 4.0 * np.pi * R0**3 / 3.0
    grid = make_radial_grid(R0, N=N, alpha=alpha)
    r = grid['r']
    w_r = grid['w_r']
    xc_fn = XC_FUNCS[xc]

    # Gauss-Chebyshev Type 2 nodes & weights for (2/pi) int_{-1}^1 sqrt(1-t^2) f(t) dt:
    # t_j = cos(j*pi / (nq+1)), w_j = (2/(nq+1)) * sin^2(j*pi / (nq+1)), sum(w_j) = 1!
    nq = 12
    j_idx = np.arange(1, nq + 1)
    th = j_idx * np.pi / (nq + 1.0)
    t_gc = np.cos(th)       # in (-1, 1)
    w_gc = (2.0 / (nq + 1.0)) * (np.sin(th)**2)  # exact sum = 1!
    s_gc = 0.5 * (1.0 + t_gc)  # fraction from eps^- (s=0) to eps^+ (s=1)

    # Initial density from FT-TF
    tf = solve_ft_tf(Z, R0, T_K, tol=1e-10)
    mu = tf['mu']
    u_grid = np.sqrt(r / R0)
    sol_u = tf['sol'].t[::-1]
    sol_W = tf['sol'].y[0, ::-1]
    W_grid = np.interp(u_grid, sol_u, sol_W)
    n_e = np.empty_like(r)
    for i in range(1, N + 1):
        eta = (W_grid[i] + mu * u_grid[i]**2) / (T * u_grid[i]**2)
        n_e[i] = ((2.0 * T)**1.5 / (2.0 * np.pi**2)) * fermi_dirac(0.5, eta)
    n_e[0] = n_e[1]
    n_e *= Z / float(np.sum(w_r * 4.0 * np.pi * r**2 * n_e))

    V_el, V_H, _ = poisson_potential(grid, n_e, Z)
    exc, vxc = xc_fn(n_e)
    V_eff = V_el + vxc - vxc[-1]

    hist_in, hist_res = [], []
    m_and = 6

    for it in range(max_iter):
        e_cut = max(mu + max(22.0 * T, 2.0), 4.0)
        # Collect all bands with eps_lo < e_cut across l = 0, 1, ... until no band falls below e_cut!
        bands = []
        l = 0
        while True:
            w_lo, P_lo, w_hi, P_hi = solve_ws_bands_for_l(grid, V_eff, Z, l, e_cut=e_cut + 20.0)
            if len(w_lo) == 0 or w_lo[0] > e_cut:
                break
            nb = min(len(w_lo), len(w_hi))
            for k in range(nb):
                if w_lo[k] > e_cut:
                    break
                bands.append((k + l + 1, l, w_lo[k], w_hi[k], P_lo[:, k]**2, P_hi[:, k]**2))
            l += 1
            if l > 80:
                break

        # Vectorize band evaluation across all bands!
        nb_tot = len(bands)
        e_lo = np.array([b[2] for b in bands])
        e_hi = np.array([b[3] for b in bands])
        degs = np.array([2.0 * (2 * b[1] + 1) for b in bands])
        # Band energy grid: shape (nb_tot, nq)
        E_grid = e_lo[:, None] + (e_hi - e_lo)[:, None] * s_gc[None, :]

        def total_N(mu_try):
            arg = (E_grid - mu_try) / T
            f = np.where(arg > 60.0, 0.0, np.where(arg < -60.0, 1.0, 1.0 / (np.exp(np.clip(arg, -60.0, 60.0)) + 1.0)))
            occ = f @ w_gc  # shape (nb_tot,)
            return float(np.dot(degs, occ))

        # Bracket & solve mu
        lo_m = float(np.min(e_lo)) - 10.0 * T
        hi_m = e_cut - 2.0 * T
        while total_N(hi_m) < Z:
            # Need higher e_cut!
            hi_m += max(5.0, 20.0 * T)
            if hi_m > e_cut + 15.0:
                break
        if total_N(hi_m) < Z:
            # Increase mu estimate and redo iteration with higher e_cut
            mu = hi_m + 5.0
            continue
        mu_new = brentq(lambda m: total_N(m) - Z, lo_m, hi_m, xtol=1e-11, rtol=1e-11)

        # Compute occupation, band energy, entropy, and radial density!
        arg = (E_grid - mu_new) / T
        f = np.where(arg > 60.0, 0.0, np.where(arg < -60.0, 1.0, 1.0 / (np.exp(np.clip(arg, -60.0, 60.0)) + 1.0)))
        occ = f @ w_gc
        occ_hi = f @ (w_gc * s_gc)
        occ_lo = occ - occ_hi

        # Entropy: -k_B * sum deg * int g(e) [f ln f + (1-f) ln(1-f)] de
        f_clip = np.clip(f, 1e-300, 1.0 - 1e-15)
        ent_integrand = np.where((f > 1e-15) & (f < 1.0 - 1e-15),
                                 -(f_clip * np.log(f_clip) + (1.0 - f_clip) * np.log(1.0 - f_clip)), 0.0)
        S_el = float(np.dot(degs, ent_integrand @ w_gc))
        E_band = float(np.dot(degs, (f * E_grid) @ w_gc))

        # Construct 4*pi*r^2*n(r)
        P2_lo = np.column_stack([b[4] for b in bands])
        P2_hi = np.column_stack([b[5] for b in bands])
        n_4pir2 = P2_lo @ (degs * occ_lo) + P2_hi @ (degs * occ_hi)
        n_new = np.zeros_like(r)
        n_new[1:] = np.maximum(n_4pir2[1:] / (4.0 * np.pi * r[1:]**2), 1e-30)
        n_new[0] = n_new[1]

        V_el_new, V_H_new, _ = poisson_potential(grid, n_new, Z)
        exc_new, vxc_new = xc_fn(n_new)
        V_eff_new = V_el_new + vxc_new - vxc_new[-1]

        res_vec = r * (V_eff_new - V_eff)
        err = float(np.sqrt(np.sum(w_r * res_vec**2) / max(np.sum(w_r * (r * V_eff_new)**2), 1e-12)))
        if verbose and (it < 4 or it % 5 == 0 or err < tol):
            print(f"  AvIon iter {it:2d}: mu={mu_new:+.6f} Ha, l_max={l-1}, nb={nb_tot}, err={err:.2e}")
        mu = mu_new
        if err < tol:
            n_e, V_el, V_H, exc, vxc, V_eff = n_new, V_el_new, V_H_new, exc_new, vxc_new, V_eff_new
            break

        # Anderson mixing
        vin = r * V_eff
        hist_in.append(vin.copy())
        hist_res.append(res_vec.copy())
        if len(hist_in) > m_and:
            hist_in.pop(0)
            hist_res.pop(0)
        beta = 0.4
        if len(hist_in) >= 2:
            k = len(hist_in) - 1
            dR = np.column_stack([hist_res[j + 1] - hist_res[j] for j in range(k)])
            dX = np.column_stack([hist_in[j + 1] - hist_in[j] for j in range(k)])
            sw = np.sqrt(w_r)
            dRw = dR * sw[:, None]
            rw = hist_res[-1] * sw
            G_mat = dRw.T @ dRw + 1e-13 * np.eye(k) * np.trace(dRw.T @ dRw + 1e-30)
            try:
                gam = np.linalg.solve(G_mat, dRw.T @ rw)
                v_next = hist_in[-1] - dX @ gam + beta * (hist_res[-1] - dR @ gam)
            except np.linalg.LinAlgError:
                v_next = vin + beta * res_vec
        else:
            v_next = vin + beta * res_vec
        V_eff = np.zeros_like(r)
        V_eff[1:] = v_next[1:] / r[1:]
        V_eff -= V_eff[-1]
        V_eff[0] = V_eff[1]

    # Exact Helmholtz Free Energy F = T_k + E_el + F_xc - T*S
    E_el = float(np.sum(w_r[1:] * 4.0 * np.pi * r[1:]**2 * n_e[1:] * (-Z / r[1:] + 0.5 * V_H[1:])))
    E_veff = float(np.sum(w_r[1:] * 4.0 * np.pi * r[1:]**2 * n_e[1:] * V_eff[1:]))
    T_k = E_band - E_veff
    F_xc = float(np.sum(w_r[1:] * 4.0 * np.pi * r[1:]**2 * n_e[1:] * exc[1:]))
    F_el = T_k + E_el + F_xc - T * S_el
    # Also compute virial pressure for comparison!
    int_nvxc = float(np.sum(w_r[1:] * 4.0 * np.pi * r[1:]**2 * n_e[1:] * vxc[1:]))
    P_xc_vir = (int_nvxc - F_xc) / V_cell
    P_vir = (2.0 * T_k + E_el) / (3.0 * V_cell) + P_xc_vir

    # Extract key Na core & valence band edges (1s, 2s, 2p, 3s, 3p, 3d)
    key_bands = {}
    for n, ll, elo, ehi, _, _ in bands:
        lbl = f"{n}{'spdfg'[ll]}" if ll < 5 else f"{n}l{ll}"
        if lbl in ('1s', '2s', '2p', '3s', '3p', '3d'):
            key_bands[lbl] = (elo, ehi, ehi - elo)

    return {
        'rho': rws_to_rho(R0), 'R0': R0, 'V_cell': V_cell, 'T_K': T_K, 'mu': mu,
        'F_el': F_el, 'U_el': T_k + E_el + F_xc, 'S_el': S_el,
        'P_vir_GPa': P_vir * HA_TO_GPA, 'P_TF_GPa': tf['P_el_GPa'],
        'P_ion_id_GPa': (T / V_cell) * HA_TO_GPA,
        'key_bands': key_bands, 'err': err, 'it': it + 1, 'l_max': l - 1
    }

def avion_eos_point(Z, R0, T_K, xc='pz81', N=220, alpha=6.5, eps_r=1e-3):
    """Compute AvIon state + exact thermodynamic pressure P_thermo = -(dF/dV)_T."""
    c0 = solve_avion(Z, R0, T_K, xc=xc, N=N, alpha=alpha, tol=1e-9)
    cp = solve_avion(Z, R0 * (1.0 + eps_r), T_K, xc=xc, N=N, alpha=alpha, tol=1e-9)
    cm = solve_avion(Z, R0 * (1.0 - eps_r), T_K, xc=xc, N=N, alpha=alpha, tol=1e-9)
    P_thermo_au = -(cp['F_el'] - cm['F_el']) / (cp['V_cell'] - cm['V_cell'])
    c0['P_thermo_GPa'] = P_thermo_au * HA_TO_GPA
    return c0


# =============================================================================
# 4. 3D PERIODIC ALL-ELECTRON BARE-COULOMB PLANE-WAVE DFT (BCC & FCC)
# =============================================================================
def ewald_cubic_madelung(Z, V_cell, lattice='bcc'):
    """Exact Ewald sum for 1-atom primitive bcc or fcc lattice in neutralizing uniform background."""
    R_WS = (3.0 * V_cell / (4.0 * np.pi))**(1.0 / 3.0)
    eta = 2.0 / R_WS
    n_rng = np.arange(-5, 6)
    nx, ny, nz = np.meshgrid(n_rng, n_rng, n_rng, indexing='ij')
    if lattice == 'bcc':
        a = (2.0 * V_cell)**(1.0 / 3.0)
        Rx = 0.5 * a * (-nx + ny + nz)
        Ry = 0.5 * a * (nx - ny + nz)
        Rz = 0.5 * a * (nx + ny - nz)
        Gx = (2.0 * np.pi / a) * (ny + nz)
        Gy = (2.0 * np.pi / a) * (nx + nz)
        Gz = (2.0 * np.pi / a) * (nx + ny)
    elif lattice == 'fcc':
        a = (4.0 * V_cell)**(1.0 / 3.0)
        Rx = 0.5 * a * (ny + nz)
        Ry = 0.5 * a * (nx + nz)
        Rz = 0.5 * a * (nx + ny)
        Gx = (2.0 * np.pi / a) * (-nx + ny + nz)
        Gy = (2.0 * np.pi / a) * (nx - ny + nz)
        Gz = (2.0 * np.pi / a) * (nx + ny - nz)
    else:
        raise ValueError(lattice)
    R = np.sqrt(Rx**2 + Ry**2 + Rz**2)
    maskR = R > 1e-12
    E_real = 0.5 * Z * Z * float(np.sum(erfc(eta * R[maskR]) / R[maskR]))
    G2 = Gx**2 + Gy**2 + Gz**2
    maskG = G2 > 1e-12
    E_rec = (2.0 * np.pi * Z * Z / V_cell) * float(np.sum(np.exp(-G2[maskG] / (4.0 * eta * eta)) / G2[maskG]))
    E_mad = E_real + E_rec - Z * Z * eta / np.sqrt(np.pi) - np.pi * Z * Z / (2.0 * V_cell * eta * eta)
    return E_mad, -E_mad * R_WS / (Z * Z)

def cubic_ibz_kpoints(nk, a, lattice='bcc'):
    """Monkhorst-Pack nk^3 grid reduced by O_h symmetry for primitive bcc or fcc."""
    if lattice == 'bcc':
        B = (2.0 * np.pi / a) * np.array([[0., 1., 1.], [1., 0., 1.], [1., 1., 0.]])
        # Reciprocal lattice is fcc (even sum of ints)
        g_rng = np.arange(-2, 3)
        gx, gy, gz = np.meshgrid(g_rng, g_rng, g_rng, indexing='ij')
        rec_G = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])
        rec_G = rec_G[(rec_G.sum(axis=1) % 2) == 0]
    else:  # fcc real -> bcc reciprocal (all even or all odd ints)
        B = (2.0 * np.pi / a) * np.array([[-1., 1., 1.], [1., -1., 1.], [1., 1., -1.]])
        g_rng = np.arange(-2, 3)
        gx, gy, gz = np.meshgrid(g_rng, g_rng, g_rng, indexing='ij')
        rec_G = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])
        par = np.abs(rec_G) % 2
        rec_G = rec_G[(par[:, 0] == par[:, 1]) & (par[:, 1] == par[:, 2])]

    u = (np.arange(nk) + 0.5) / nk
    ux, uy, uz = np.meshgrid(u, u, u, indexing='ij')
    frac = np.column_stack([ux.ravel(), uy.ravel(), uz.ravel()])
    scale = 2.0 * np.pi / a
    kc = (frac @ B.T) / scale
    d2 = np.sum((kc[:, None, :] - rec_G[None, :, :])**2, axis=2)
    kc_bz = kc - rec_G[np.argmin(d2, axis=1)]

    keys = {}
    for row in kc_bz:
        key = tuple(np.round(np.sort(np.abs(row)), 8))
        if key not in keys:
            keys[key] = [row * scale, 1]
        else:
            keys[key][1] += 1
    kpts = np.array([v[0] for v in keys.values()])
    weights = np.array([v[1] for v in keys.values()], dtype=np.float64)
    weights /= np.sum(weights)
    return kpts, weights

def solve_cubic_pw_dft(Z, rho_gcc, T_K, lattice='bcc', xc='pz81', n_grid=16, g_cut_fac=3.5, nk=6, max_iter=20, tol=1e-8):
    R_WS = rho_to_rws(rho_gcc)
    V_cell = 4.0 * np.pi * R_WS**3 / 3.0
    a = ((2.0 if lattice == 'bcc' else 4.0) * V_cell)**(1.0 / 3.0)
    T = T_K / HA_TO_K
    xc_fn = {'pz81': xc_pz81, 'pw92': xc_pw92, 'dirac': xc_dirac, 'none': xc_none}[xc]

    if lattice == 'bcc':
        B = (2.0 * np.pi / a) * np.array([[0., 1., 1.], [1., 0., 1.], [1., 1., 0.]])
        G1 = 2.0 * np.pi * np.sqrt(2.0) / a
    else:
        B = (2.0 * np.pi / a) * np.array([[-1., 1., 1.], [1., -1., 1.], [1., 1., -1.]])
        G1 = 2.0 * np.pi * np.sqrt(3.0) / a

    freqs = np.fft.fftfreq(n_grid, d=1.0 / n_grid).astype(np.int64)
    m1, m2, m3 = np.meshgrid(freqs, freqs, freqs, indexing='ij')
    G_all = m1[..., None] * B[:, 0] + m2[..., None] * B[:, 1] + m3[..., None] * B[:, 2]
    G2_all = np.sum(G_all**2, axis=-1)

    pw_mask = G2_all <= (g_cut_fac * G1)**2
    pw_idx = np.argwhere(pw_mask)
    n_pw = len(pw_idx)
    G_pw = G_all[pw_mask]

    di = (pw_idx[:, 0:1] - pw_idx[None, :, 0]) % n_grid
    dj = (pw_idx[:, 1:2] - pw_idx[None, :, 1]) % n_grid
    dk = (pw_idx[:, 2:3] - pw_idx[None, :, 2]) % n_grid

    V_ion_G = np.zeros_like(G2_all)
    nz_mask = G2_all > 1e-12
    V_ion_G[nz_mask] = -4.0 * np.pi * Z / (V_cell * G2_all[nz_mask])

    # Precompute O_h star mapping ONCE!
    G_abs_sorted = np.sort(np.abs(G_all.reshape(-1, 3)), axis=1)
    G_keys = np.round(G_abs_sorted * (a / (2.0 * np.pi)), 5)
    star_groups = {}
    for idx_g, row in enumerate(G_keys):
        star_groups.setdefault((row[0], row[1], row[2]), []).append(idx_g)
    star_idx_arrays = [np.array(v, dtype=np.int64) for v in star_groups.values()]

    def symmetrize_real_field(field_r):
        fG = (np.fft.fftn(field_r) / (n_grid**3)).ravel()
        fG_sym = np.empty_like(fG)
        for idxs in star_idx_arrays:
            fG_sym[idxs] = np.mean(np.real(fG[idxs]))
        return np.real(np.fft.ifftn(fG_sym.reshape(n_grid, n_grid, n_grid) * (n_grid**3)))

    kpts, wk = cubic_ibz_kpoints(nk, a, lattice=lattice)
    n_k = len(kpts)
    n_bands = min(n_pw, max(10, int(Z) + 4))
    kG_list = [kpts[ik][None, :] + G_pw for ik in range(n_k)]
    T_diag_list = [0.5 * np.sum(kG**2, axis=1) for kG in kG_list]

    E_ewald, alpha_M = ewald_cubic_madelung(Z, V_cell, lattice=lattice)
    n_bar = Z / V_cell
    n_r = np.full((n_grid, n_grid, n_grid), n_bar, dtype=np.float64)

    def get_Veff_G(n_real):
        n_G = np.fft.fftn(n_real) / (n_grid**3)
        V_H_G = np.zeros_like(n_G)
        V_H_G[nz_mask] = 4.0 * np.pi * n_G[nz_mask] / G2_all[nz_mask]
        exc_r, vxc_r = xc_fn(n_real)
        V_xc_G = np.fft.fftn(vxc_r) / (n_grid**3)
        V_eff_G = V_ion_G + V_H_G + V_xc_G
        V_eff_G[0, 0, 0] = 0.0
        return V_eff_G, n_G, exc_r, vxc_r

    V_eff_G, n_G, exc_r, vxc_r = get_Veff_G(n_r)
    # Linear mixing with beta = 0.85 (at high density dielectric screening eps(G) ~ 1.02 so simple mixing converges in ~5 iters!)
    mix = 0.85

    for it in range(max_iter):
        V_mat = V_eff_G[di, dj, dk]
        V_mat = 0.5 * (V_mat + V_mat.conj().T)

        all_eigs = np.empty((n_k, n_bands))
        all_vecs = []
        for ik in range(n_k):
            H = V_mat.copy()
            H[np.diag_indices(n_pw)] += T_diag_list[ik]
            w, v = np.linalg.eigh(H)
            all_eigs[ik] = w[:n_bands]
            all_vecs.append(v[:, :n_bands])

        def count_N(mu_val):
            arg = (all_eigs - mu_val) / T
            f = np.where(arg > 60.0, 0.0, np.where(arg < -60.0, 1.0, 1.0 / (np.exp(np.clip(arg, -60.0, 60.0)) + 1.0)))
            return 2.0 * float(np.sum(wk[:, None] * f))

        mu = brentq(lambda m: count_N(m) - Z, float(np.min(all_eigs)) - 10.0 * T, float(np.max(all_eigs)) + 10.0 * T, xtol=1e-11)
        arg = (all_eigs - mu) / T
        occ = np.where(arg > 60.0, 0.0, np.where(arg < -60.0, 1.0, 1.0 / (np.exp(np.clip(arg, -60.0, 60.0)) + 1.0)))

        n_new = np.zeros((n_grid, n_grid, n_grid), dtype=np.float64)
        E_kin = 0.0
        for ik in range(n_k):
            v = all_vecs[ik]
            w_occ = 2.0 * wk[ik] * occ[ik]
            E_kin += float(np.sum(w_occ[None, :] * (np.abs(v)**2) * T_diag_list[ik][:, None]))
            for ib in np.where(w_occ > 1e-14)[0]:
                psi_G = np.zeros((n_grid, n_grid, n_grid), dtype=np.complex128)
                psi_G[pw_idx[:, 0], pw_idx[:, 1], pw_idx[:, 2]] = v[:, ib]
                psi_r = np.fft.ifftn(psi_G) * (n_grid**3) / np.sqrt(V_cell)
                n_new += w_occ[ib] * (np.abs(psi_r)**2)

        n_new = np.maximum(symmetrize_real_field(n_new), 1e-30)
        err = float(np.sqrt(np.mean((n_new - n_r)**2)) / n_bar)
        n_r = (1.0 - mix) * n_r + mix * n_new
        V_eff_G, n_G, exc_r, vxc_r = get_Veff_G(n_r)
        if err < tol:
            break

    E_H = 0.5 * V_cell * float(np.sum(4.0 * np.pi * (np.abs(n_G[nz_mask])**2) / G2_all[nz_mask]))
    E_ei = V_cell * float(np.real(np.sum(V_ion_G[nz_mask] * np.conj(n_G[nz_mask]))))
    E_xc = V_cell * float(np.mean(n_r * exc_r))
    f_c = np.clip(occ, 1e-300, 1.0 - 1e-15)
    S_el = 2.0 * float(np.sum(wk[:, None] * np.where((occ > 1e-15) & (occ < 1.0 - 1e-15),
                              -(f_c * np.log(f_c) + (1.0 - f_c) * np.log(1.0 - f_c)), 0.0)))
    E_coul = E_H + E_ei + E_ewald
    E_tot = E_kin + E_coul + E_xc
    F_tot = E_tot - T * S_el
    P_xc = float(np.mean(n_r * (vxc_r - exc_r)))
    P_vir = (2.0 * E_kin + E_coul) / (3.0 * V_cell) + P_xc

    # 3D kinetic energy density tau(r), Laplacian, and ELF!
    tau_r = np.zeros((n_grid, n_grid, n_grid), dtype=np.float64)
    for ik in range(n_k):
        v = all_vecs[ik]; kG = kG_list[ik]
        w_occ = 2.0 * wk[ik] * occ[ik]
        for ib in np.where(w_occ > 1e-14)[0]:
            c_b = v[:, ib]
            for d in range(3):
                gpsi_G = np.zeros((n_grid, n_grid, n_grid), dtype=np.complex128)
                gpsi_G[pw_idx[:, 0], pw_idx[:, 1], pw_idx[:, 2]] = 1j * kG[:, d] * c_b
                gpsi_r = np.fft.ifftn(gpsi_G) * (n_grid**3) / np.sqrt(V_cell)
                tau_r += 0.5 * w_occ[ib] * (np.abs(gpsi_r)**2)
    tau_r = symmetrize_real_field(tau_r)
    lap_n = np.real(np.fft.ifftn((-G2_all * n_G) * (n_grid**3)))
    gn2 = np.zeros_like(n_r)
    for d in range(3):
        gn_d = np.real(np.fft.ifftn((1j * G_all[..., d] * n_G) * (n_grid**3)))
        gn2 += gn_d**2
    D_r = np.maximum(tau_r - gn2 / (8.0 * n_r), 0.0)
    Dh_r = 0.3 * (3.0 * np.pi**2)**(2.0 / 3.0) * (n_r**(5.0 / 3.0))
    ELF_r = 1.0 / (1.0 + (D_r / np.maximum(Dh_r, 1e-30))**2)

    ih = n_grid // 2
    iq = n_grid // 4
    i3 = (3 * n_grid) // 4
    if lattice == 'bcc':
        # Octahedral (0, 0.5, 0.5), Tetrahedral (0.25, 0.5, 0.75) in primitive bcc coords
        idx_oct = (0, ih, ih)
        idx_tet = (iq, ih, i3)
    else:
        # fcc primitive: a1=(0,a/2,a/2), a2=(a/2,0,a/2), a3=(a/2,a/2,0)
        # Octahedral (a/2, a/2, a/2) => f = (0.5, 0.5, 0.5)
        # Tetrahedral (a/4, a/4, a/4) => f = (0.25, 0.25, 0.25)
        idx_oct = (ih, ih, ih)
        idx_tet = (iq, iq, iq)

    return {
        'lattice': lattice, 'rho': rho_gcc, 'R_WS': R_WS, 'V_cell': V_cell, 'a': a,
        'n_pw': n_pw, 'n_k': n_k, 'E_tot': E_tot, 'F_tot': F_tot, 'alpha_M': alpha_M,
        'P_vir_GPa': P_vir * HA_TO_GPA, 'n_bar': n_bar,
        'n_nuc_ratio': float(n_r[0, 0, 0]) / n_bar,
        'n_oct_ratio': float(n_r[idx_oct]) / n_bar,
        'n_tet_ratio': float(n_r[idx_tet]) / n_bar,
        'lap_oct': float(lap_n[idx_oct]), 'lap_tet': float(lap_n[idx_tet]),
        'elf_oct': float(ELF_r[idx_oct]), 'elf_tet': float(ELF_r[idx_tet]),
        'elf_max_nonnuc': float(np.max(ELF_r[n_r < 1.1 * n_bar])) if np.any(n_r < 1.1 * n_bar) else float(np.max(ELF_r)),
        'err': err, 'it': it + 1
    }

# =============================================================================
# 5. RELATIVISTIC 4-COMPONENT DIRAC AA-KS SOLVER
# =============================================================================
def xc_rel_pz81(n):
    """
    MacDonald & Vosko (1979) / Salpeter (1961) relativistic Dirac exchange + PZ81 correlation.
    e_x^rel(n) = e_x^NR(n) * Phi_x(x),  x = p_F / c = (3 pi^2 n)^{1/3} / c.
    v_x^rel(n) = d(n e_x^rel)/dn = (4/3) e_x^NR * Phi_x(x) + (1/3) e_x^NR * x * Phi_x'(x).
    Check: P_x^rel = n v_x^rel - n e_x^rel = (1/3) n e_x^NR [Phi_x + x Phi_x'] = P_x^NR [Phi_x + x Phi_x']!
    """
    n = np.maximum(n, 1e-30)
    # Get NR PZ81 first to separate ec, vc cleanly
    ex_nr = -0.75 * (3.0 / np.pi)**(1.0 / 3.0) * n**(1.0 / 3.0)
    vx_nr = (4.0 / 3.0) * ex_nr
    exc_pz, vxc_pz = xc_pz81(n)
    ec = exc_pz - ex_nr
    vc = vxc_pz - vx_nr

    x = (3.0 * np.pi**2 * n)**(1.0 / 3.0) / C_AU
    phi = np.empty_like(x)
    xdphi = np.empty_like(x)
    sm = x < 1e-2
    lg = ~sm
    if np.any(sm):
        x2 = x[sm]**2
        phi[sm] = 1.0 - (2.0 / 3.0) * x2 + (2.0 / 5.0) * x2 * x2
        xdphi[sm] = -(4.0 / 3.0) * x2 + (8.0 / 5.0) * x2 * x2
    if np.any(lg):
        xl = x[lg]
        beta = np.sqrt(1.0 + xl * xl)
        eta = np.arcsinh(xl)
        g = beta / xl - eta / (xl * xl)
        xdg = 2.0 * (eta / (xl * xl) - 1.0 / (xl * beta))
        phi[lg] = 1.0 - 1.5 * g * g
        xdphi[lg] = -3.0 * g * xdg
    ex_rel = ex_nr * phi
    vx_rel = ex_nr * ((4.0 / 3.0) * phi + (1.0 / 3.0) * xdphi)
    return ex_rel + ec, vx_rel + vc

def free_rel_gas(mu, T):
    """
    Exact relativistic free Fermi-Dirac gas electron density n_0, pressure P_0,
    and large-component kinetic energy density E_k0 = int f(e) e * g^A(e) de?
    Wait: for exact virial theorem: T_A0 = 3 * P_0 * V_cell!
    Here we compute n_0(mu, T) and P_0(mu, T) to ~1e-13 accuracy via split quadrature.
    Note: eps(p) = sqrt(p^2 c^2 + c^4) - c^2 = p^2 / (1 + sqrt(1 + p^2/c^2)).
    """
    if T == 0.0:
        if mu <= 0.0:
            return 0.0, 0.0
        pF = np.sqrt(2.0 * mu + (mu / C_AU)**2)
        xF = pF / C_AU
        n0 = pF**3 / (3.0 * np.pi**2)
        if xF < 1e-2:
            x2 = xF * xF
            P0 = (C_AU**5 / (15.0 * np.pi**2)) * (xF**5) * (1.0 - (5.0 / 14.0) * x2 + (5.0 / 24.0) * x2**2)
        else:
            P0 = (C_AU**5 / (24.0 * np.pi**2)) * (xF * (2.0 * xF**2 - 3.0) * np.sqrt(1.0 + xF**2) + 3.0 * np.arcsinh(xF))
        return n0, P0

    # Integrate over energy e in [0, e_top] with p(e) = sqrt(2 e (1 + e/(2 c^2))), dp/de = (1 + e/c^2) / p:
    #   n_0 = (1/pi^2) int_0^inf f(e) p(e) (1 + e/c^2) de
    #   P_0 = (1/(3 pi^2)) int_0^inf f(e) p(e)^3 de  (check: p^3 v dp = p^3 (p c^2 / E) (E / (p c^2)) de = p^3 de!! EXACT!!)
    # OH!! CHECK THAT IDENTITY!!
    #   v(p) dp = d eps => P_0 = (1/(3 pi^2)) int_0^inf f(eps) p(eps)^3 d eps!!
    #   Check NR (p = sqrt(2e)): (1/(3 pi^2)) int f(e) (2e)^{3/2} de = (2 sqrt(2)/(3 pi^2)) T^{5/2} I_{3/2}(mu/T)! EXACT!!
    #   Check T=0: int_0^{mu} p(e)^3 de = int_0^{pF} p^3 (p c^2 / E) dp = Chandrasekhar P! EXACT!!
    def integ_panel(a, b, sqrt_map=False):
        if sqrt_map:
            u = 0.5 * (_GL_X + 1.0)
            wu = 0.5 * _GL_W
            e = a + (b - a) * u * u
            de = 2.0 * (b - a) * u * wu
        else:
            e = 0.5 * (b - a) * _GL_X + 0.5 * (b + a)
            de = 0.5 * (b - a) * _GL_W
        arg = (e - mu) / T
        f = np.where(arg > 60.0, 0.0, np.where(arg < -60.0, 1.0, 1.0 / (np.exp(np.clip(arg, -60.0, 60.0)) + 1.0)))
        p = np.sqrt(2.0 * e * (1.0 + e / (2.0 * C_AU**2)))
        dn = np.sum(de * f * p * (1.0 + e / C_AU**2)) / (np.pi**2)
        dP = np.sum(de * f * (p**3)) / (3.0 * np.pi**2)
        return dn, dP

    e_top = max(mu, 0.0) + 42.0 * T
    if mu <= 12.0 * T:
        n1, P1 = integ_panel(0.0, max(mu, 0.0) + 12.0 * T, sqrt_map=True)
        n2, P2 = integ_panel(max(mu, 0.0) + 12.0 * T, e_top, sqrt_map=False)
        return n1 + n2, P1 + P2
    else:
        e1 = mu - 12.0 * T
        e2 = mu + 12.0 * T
        n1, P1 = integ_panel(0.0, e1, sqrt_map=True)
        n2, P2 = integ_panel(e1, e2, sqrt_map=False)
        n3, P3 = integ_panel(e2, e_top, sqrt_map=False)
        return n1 + n2 + n3, P1 + P2 + P3

def solve_dirac_greens_kz(grid, V_eff, Z, l_max, z_arr):
    """
    Vectorized RK4 radial Dirac Green's function solver simultaneously over all
    kappa in {-1, +1, -2, +2, ..., -(l_max+1), +l_max} and all complex energies z_arr.
    Returns:
      TrG_tot: shape (N+1, nz) = sum_kappa 2|kappa| * [P^R P^I + Q^R Q^I] / W_kappa
      TrG_A:   shape (N+1, nz) = sum_kappa 2|kappa| * [P^R P^I] / W_kappa  (for exact relativistic virial!)
    """
    r = grid['r']
    rp = grid['rp']
    h = grid['dx']
    R0 = grid['R0']
    N = grid['N']

    z = np.asarray(z_arr, dtype=np.complex128)
    nz = z.size
    p = np.sqrt(2.0 * z * (1.0 + z / (2.0 * C_AU**2)))  # Im(p) > 0
    # Need spherical Hankel up to l_max + 1 (since kappa = -(l_max+1) has l_bar = l_max + 1!)
    uh_R, _ = sph_hankel_uh(l_max + 1, p * R0)  # shape (l_max+2, nz)

    # List of kappa values: for l=0: kappa=-1; for l=1..l_max: kappa = -l-1 and +l
    kappas = [-1]
    l_list = [0]
    lbar_list = [1]
    for l in range(1, l_max + 1):
        kappas.append(-l - 1)
        l_list.append(l)
        lbar_list.append(l + 1)
        kappas.append(l)
        l_list.append(l)
        lbar_list.append(l - 1)
    kappas = np.array(kappas, dtype=np.float64)
    l_arr = np.array(l_list, dtype=np.int64)
    lbar_arr = np.array(lbar_list, dtype=np.int64)
    nk = len(kappas)
    deg = 2.0 * np.abs(kappas)  # 2|kappa|

    M = nk * nz
    z_flat = np.tile(z, nk)
    kap_flat = np.repeat(kappas, nz)
    deg_flat = np.repeat(deg, nz)
    inv_c = 1.0 / C_AU

    # Midpoint values of r, rp, V_eff for exact RK4 on uniform x steps!
    # r(x_{i+1/2}) = c * (exp(alpha*(x_i + h/2)) - 1)
    alpha = grid['alpha']
    c_grid = R0 / np.expm1(alpha)
    x_mid = grid['x'][:-1] + 0.5 * h
    ea_mid = np.exp(alpha * x_mid)
    r_mid = c_grid * (ea_mid - 1.0)
    rp_mid = alpha * c_grid * ea_mid
    # Interpolate V_eff + Z/r smoothly to midpoints (removing -Z/r singularity first!)
    V_sm = np.zeros_like(V_eff)
    V_sm[1:] = V_eff[1:] + Z / r[1:]
    V_sm[0] = V_sm[1]
    V_sm_mid = 0.5 * (V_sm[:-1] + V_sm[1:])
    # Better 4-point cubic midpoint interpolation for interior points
    V_sm_mid[1:-1] = (-V_sm[:-3] + 9.0 * V_sm[1:-2] + 9.0 * V_sm[2:-1] - V_sm[3:]) / 16.0
    V_mid = V_sm_mid - Z / r_mid

    # Helper RHS for a given (r_val, rp_val, V_val)
    def rhs_vec(P, Q, r_v, rp_v, V_v):
        zmV_c = (z_flat - V_v) * inv_c
        kr = kap_flat / r_v
        dP = rp_v * (-kr * P + (zmV_c + 2.0 * C_AU) * Q)
        dQ = rp_v * (kr * Q - zmV_c * P)
        return dP, dQ

    # --- Outward RK4 for regular solution (PR, QR) ---
    PR = np.zeros((N + 1, M), dtype=np.complex128)
    QR = np.zeros((N + 1, M), dtype=np.complex128)
    Zc = Z * inv_c
    V0 = V_sm[1]
    A0 = (z_flat - V0) * inv_c + 2.0 * C_AU
    B0 = -(z_flat - V0) * inv_c
    if Z > 0.0:
        gam = np.sqrt(kap_flat * kap_flat - Zc * Zc)
        p0 = np.ones(M, dtype=np.complex128)
        q0 = np.where(kap_flat > 0, (gam + kap_flat) / Zc, -Zc / (gam - kap_flat))
    else:
        gam = np.abs(kap_flat)
        p0 = np.where(kap_flat < 0, 1.0, 0.0).astype(np.complex128)
        q0 = np.where(kap_flat > 0, 1.0, 0.0).astype(np.complex128)
    inv_2g1 = 1.0 / (2.0 * gam + 1.0)
    p1 = ((gam + 1.0 - kap_flat) * A0 * q0 + Zc * B0 * p0) * inv_2g1
    q1 = (-Zc * A0 * q0 + (gam + 1.0 + kap_flat) * B0 * p0) * inv_2g1

    # Normalize starting vector at r[1] (constant scaling cancels in Green's function!)
    r1 = r[1]
    PR[1] = p0 + p1 * r1
    QR[1] = q0 + q1 * r1
    nrm1 = np.maximum(np.abs(PR[1]) + np.abs(QR[1]), 1e-300)
    PR[1] /= nrm1
    QR[1] /= nrm1

    for i in range(1, N):
        Pi, Qi = PR[i], QR[i]
        k1P, k1Q = rhs_vec(Pi, Qi, r[i], rp[i], V_eff[i])
        k2P, k2Q = rhs_vec(Pi + 0.5 * h * k1P, Qi + 0.5 * h * k1Q, r_mid[i], rp_mid[i], V_mid[i])
        k3P, k3Q = rhs_vec(Pi + 0.5 * h * k2P, Qi + 0.5 * h * k2Q, r_mid[i], rp_mid[i], V_mid[i])
        k4P, k4Q = rhs_vec(Pi + h * k3P, Qi + h * k3Q, r[i + 1], rp[i + 1], V_eff[i + 1])
        PR[i + 1] = Pi + (h / 6.0) * (k1P + 2.0 * k2P + 2.0 * k3P + k4P)
        QR[i + 1] = Qi + (h / 6.0) * (k1Q + 2.0 * k2Q + 2.0 * k3Q + k4Q)
        if (i & 15) == 0:
            mx = np.maximum(np.abs(PR[i + 1]), np.abs(QR[i + 1]))
            big = mx > 1e60
            if np.any(big):
                fac = np.where(big, 1.0 / np.maximum(mx, 1.0), 1.0)
                PR[:i + 2] *= fac[None, :]
                QR[:i + 2] *= fac[None, :]

    # --- Inward RK4 for irregular outgoing solution (PI, QI) ---
    PI = np.zeros((N + 1, M), dtype=np.complex128)
    QI = np.zeros((N + 1, M), dtype=np.complex128)
    # Boundary condition at r = R0:
    #   PI(R0) = uh_R[l], QI(R0) = sgn(kappa) * sqrt(z / (z + 2c^2)) * uh_R[lbar]
    fac_q = np.sqrt(z / (z + 2.0 * C_AU**2))  # shape (nz,)
    P_bc = uh_R[l_arr, :]  # shape (nk, nz)
    Q_bc = (np.sign(kappas)[:, None] * fac_q[None, :]) * uh_R[lbar_arr, :]
    PI[N] = P_bc.reshape(M)
    QI[N] = Q_bc.reshape(M)
    nrmN = np.maximum(np.abs(PI[N]) + np.abs(QI[N]), 1e-300)
    PI[N] /= nrmN
    QI[N] /= nrmN

    dh = -h
    for i in range(N, 1, -1):
        Pi, Qi = PI[i], QI[i]
        k1P, k1Q = rhs_vec(Pi, Qi, r[i], rp[i], V_eff[i])
        k2P, k2Q = rhs_vec(Pi + 0.5 * dh * k1P, Qi + 0.5 * dh * k1Q, r_mid[i - 1], rp_mid[i - 1], V_mid[i - 1])
        k3P, k3Q = rhs_vec(Pi + 0.5 * dh * k2P, Qi + 0.5 * dh * k2Q, r_mid[i - 1], rp_mid[i - 1], V_mid[i - 1])
        k4P, k4Q = rhs_vec(Pi + dh * k3P, Qi + dh * k3Q, r[i - 1], rp[i - 1], V_eff[i - 1])
        PI[i - 1] = Pi + (dh / 6.0) * (k1P + 2.0 * k2P + 2.0 * k3P + k4P)
        QI[i - 1] = Qi + (dh / 6.0) * (k1Q + 2.0 * k2Q + 2.0 * k3Q + k4Q)
        if (i & 15) == 0:
            mx = np.maximum(np.abs(PI[i - 1]), np.abs(QI[i - 1]))
            big = mx > 1e60
            if np.any(big):
                fac = np.where(big, 1.0 / np.maximum(mx, 1.0), 1.0)
                PI[i - 1:] *= fac[None, :]
                QI[i - 1:] *= fac[None, :]

    # Wronskian at R0: W = c * (PR * QI - QR * PI)
    W = C_AU * (PR[N] * QI[N] - QR[N] * PI[N])
    coef = deg_flat / W
    prod_A = (PR * PI) * coef[None, :]
    prod_tot = (PR * PI + QR * QI) * coef[None, :]
    TrG_A = np.sum(prod_A.reshape(N + 1, nk, nz), axis=1)
    TrG_tot = np.sum(prod_tot.reshape(N + 1, nk, nz), axis=1)
    return TrG_tot, TrG_A

def solve_dirac_aaks(Z, R0, T_K, xc='rel_pz81', N=220, alpha=6.0, l_max=None, max_iter=35, tol=1e-7, verbose=False):
    """
    Self-consistent Relativistic Dirac AA-KS solver at high densities (rho >= 100 g/cc
    where all states or 1s..continuum can be enclosed cleanly on a multi-panel contour,
    or pure contour over [-70 Ha, e_max]!).
    Note: At rho >= 5000 g/cc for Na, 1s is ALREADY pressure-ionized so e_min = -5 Ha covers everything!
    For lower densities (e.g. 100-5000 g/cc), we include a core panel around 1s [-50, -5] with 28 GL nodes!
    """
    T = T_K / HA_TO_K
    V_cell = 4.0 * np.pi * R0**3 / 3.0
    grid = make_radial_grid(R0, N=N, alpha=alpha)
    r = grid['r']
    w_r = grid['w_r']
    xc_fn = {'rel_pz81': xc_rel_pz81, 'pz81': xc_pz81, 'none': xc_none}[xc]

    # Initial guess from NR FT-TF or Rel TF
    tf = solve_ft_tf(Z, R0, T_K, tol=1e-10)
    rtf = solve_rel_tf_T0(Z, R0, tol=1e-10)
    mu = rtf['mu']
    # Smooth initial density from uniform + TF shape
    n_bar = Z / V_cell
    n_e = np.full_like(r, n_bar)
    V_el, V_H, _ = poisson_potential(grid, n_e, Z)
    exc, vxc = xc_fn(n_e)
    V_eff = V_el + vxc - vxc[-1]

    p_est = np.sqrt(2.0 * max(mu, 2.0) * (1.0 + max(mu, 2.0) / (2.0 * C_AU**2)))
    if l_max is None:
        l_use = max(14, int(1.6 * p_est * R0) + 10)
    else:
        l_use = l_max

    V_zero = np.zeros_like(V_eff)

    def build_contour(mu_val):
        # At rho >= 5000 g/cc (mu > 150 Ha), 1s is ionized; otherwise include [-55, 0]
        e_min = -55.0 if mu_val < 180.0 else -10.0
        e_max = max(mu_val + 26.0 * T, 2.5)
        y_target = max(0.3, min(2.0, 0.15 * max(mu_val, 1.0)))
        n_mat = max(1, min(10, int(round(y_target / (2.0 * np.pi * T)))))
        y_c = 2.0 * np.pi * T * n_mat

        xv, wv = np.polynomial.legendre.leggauss(10)
        splits = [e_min]
        for pt in [-25.0, -5.0, 0.0, mu_val * 0.25, mu_val * 0.6, mu_val - 2.0 * y_c, mu_val, mu_val + 2.0 * y_c]:
            if e_min + 0.5 < pt < e_max - 0.5:
                splits.append(pt)
        splits.append(e_max)
        splits = sorted(set(splits))
        clean = [splits[0]]
        for s in splits[1:]:
            if s - clean[-1] > 0.25:
                clean.append(s)
        if clean[-1] < e_max:
            clean[-1] = e_max

        z_list, dz_list = [], []
        t1 = 0.5 * y_c * (xv + 1.0)
        z_list.append(e_min + 1j * t1)
        dz_list.append(1j * 0.5 * y_c * wv)
        for a, b in zip(clean[:-1], clean[1:]):
            n_gl = 18 if (b - a) < 30.0 else 28
            xh, wh = np.polynomial.legendre.leggauss(n_gl)
            xs = 0.5 * (b - a) * xh + 0.5 * (b + a)
            z_list.append(xs + 1j * y_c)
            dz_list.append((0.5 * (b - a) * wh).astype(np.complex128))
        t3 = 0.5 * y_c * (1.0 - xv)
        z_list.append(e_max + 1j * t3)
        dz_list.append(-1j * 0.5 * y_c * wv)
        return np.concatenate(z_list), np.concatenate(dz_list), n_mat, y_c

    hist_in, hist_res = [], []
    last_ckey = None
    TrG0_c = TrGA0_c = None

    for it in range(max_iter):
        ckey = round(mu, 0)
        if last_ckey != ckey:
            z_c, dz_c, n_mat, y_c = build_contour(mu)
            TrG0_c, TrGA0_c = solve_dirac_greens_kz(grid, V_zero, 0.0, l_use, z_c)
            last_ckey = ckey

        TrG_c, TrGA_c = solve_dirac_greens_kz(grid, V_eff, Z, l_use, z_c)
        dTrG_c = TrG_c - TrG0_c
        dTrGA_c = TrGA_c - TrGA0_c

        def eval_at_mu(mu_try, full=False):
            zm = mu_try + 1j * np.pi * T * (2 * np.arange(1, n_mat + 1) - 1)
            TrG_m, TrGA_m = solve_dirac_greens_kz(grid, V_eff, Z, l_use, zm)
            TrG0_m, TrGA0_m = solve_dirac_greens_kz(grid, V_zero, 0.0, l_use, zm)
            dTrG_m = TrG_m - TrG0_m
            dTrGA_m = TrGA_m - TrGA0_m

            arg_c = (z_c - mu_try) / T
            f_c = np.where(arg_c.real > 60.0, 0.0,
                  np.where(arg_c.real < -60.0, 1.0,
                           1.0 / (np.exp(np.clip(arg_c.real, -60.0, 60.0) + 1j * arg_c.imag) + 1.0)))

            n0, P0 = free_rel_gas(mu_try, T)
            if not full:
                dDos_c = w_r @ dTrG_c
                dDos_m = w_r @ dTrG_m
                dN = (-1.0 / np.pi) * np.imag(np.sum(f_c * dDos_c * dz_c)) + 2.0 * T * np.real(np.sum(dDos_m))
                return V_cell * n0 + dN

            dn_4pir2 = (-1.0 / np.pi) * np.imag(dTrG_c @ (f_c * dz_c)) + 2.0 * T * np.real(np.sum(dTrG_m, axis=1))
            n_4pir2 = 4.0 * np.pi * r * r * n0 + dn_4pir2
            N_tot = float(np.sum(w_r * n_4pir2))

            # Large-component density n^A(r) and T_A = 2 * [int f chi^A e de - int V_eff n^A d^3r]
            # Wait: for free relativistic gas:
            #   n_0^A(mu, T) = (1/pi^2) int_0^inf f(e) p(e) (1 + e/c^2) * (e + 2c^2)/(2(e + c^2)) de
            #   2 * int f chi_0^A e de = 3 * V_cell * P_0!! (EXACT identity proved above!)
            # Compute n_0^A accurately for the V_eff * n_0^A integral:
            # Check: n_0^A = (1/(2 pi^2)) int_0^inf f(e) p(e) (1 + e/(2 c^2)) * 2? Wait:
            # (1 + e/c^2) * (e + 2c^2) / (2(e + c^2)) = (e + c^2)/c^2 * (e + 2c^2)/(2(e + c^2)) = 1 + e/(2 c^2)!!
            # OH!! CHECK THAT ALGEBRA!!
            #   (1 + e/c^2) * (e + 2c^2) / (2(e + c^2)) = (1/2c^2) * (e + 2c^2) = 1 + e/(2 c^2)!!
            # Let's compute n_0^A cleanly by quadrature alongside n_0!
            e_top = max(mu_try, 0.0) + 42.0 * T
            def n0A_panel(a, b, sq=False):
                if sq:
                    u = 0.5 * (_GL_X + 1.0); wu = 0.5 * _GL_W
                    e = a + (b - a) * u * u; de = 2.0 * (b - a) * u * wu
                else:
                    e = 0.5 * (b - a) * _GL_X + 0.5 * (b + a); de = 0.5 * (b - a) * _GL_W
                arg = (e - mu_try) / T
                f = np.where(arg > 60.0, 0.0, np.where(arg < -60.0, 1.0, 1.0 / (np.exp(np.clip(arg, -60.0, 60.0)) + 1.0)))
                p = np.sqrt(2.0 * e * (1.0 + e / (2.0 * C_AU**2)))
                return float(np.sum(de * f * p * (1.0 + e / (2.0 * C_AU**2))) / (np.pi**2))
            if mu_try <= 12.0 * T:
                n0A = n0A_panel(0.0, max(mu_try, 0.0) + 12.0 * T, True) + n0A_panel(max(mu_try, 0.0) + 12.0 * T, e_top, False)
            else:
                n0A = n0A_panel(0.0, mu_try - 12.0 * T, True) + n0A_panel(mu_try - 12.0 * T, mu_try + 12.0 * T, False) + n0A_panel(mu_try + 12.0 * T, e_top, False)

            dnA_4pir2 = (-1.0 / np.pi) * np.imag(dTrGA_c @ (f_c * dz_c)) + 2.0 * T * np.real(np.sum(dTrGA_m, axis=1))
            nA_4pir2 = 4.0 * np.pi * r * r * n0A + dnA_4pir2

            # Free relativistic kinetic energy density E0(mu, T)
            e_top_E = max(mu_try, 0.0) + 42.0 * T
            def _pan_E(a_e, b_e, sm=False):
                if sm:
                    u_q = 0.5 * (_GL_X + 1.0); w_q = 0.5 * _GL_W
                    ev = a_e + (b_e - a_e) * u_q * u_q; dev = 2.0 * (b_e - a_e) * u_q * w_q
                else:
                    ev = 0.5 * (b_e - a_e) * _GL_X + 0.5 * (b_e + a_e); dev = 0.5 * (b_e - a_e) * _GL_W
                ag = (ev - mu_try) / T
                fv = np.where(ag > 60.0, 0.0, np.where(ag < -60.0, 1.0, 1.0 / (np.exp(np.clip(ag, -60.0, 60.0)) + 1.0)))
                pv = np.sqrt(2.0 * ev * (1.0 + ev / (2.0 * C_AU**2)))
                return float(np.sum(dev * fv * ev * pv * (1.0 + ev / C_AU**2)) / (np.pi**2))
            e1_E = max(0.0, mu_try - 12.0 * T); e2_E = max(0.0, mu_try) + 12.0 * T
            E0_rel = _pan_E(0.0, e1_E, True) + _pan_E(e1_E, e2_E, False) + _pan_E(e2_E, e_top_E, False)
            dDos_c_f = w_r @ dTrG_c
            dDos_m_f = w_r @ dTrG_m
            dE_tot = (-1.0 / np.pi) * np.imag(np.sum(f_c * z_c * dDos_c_f * dz_c)) + 2.0 * T * np.real(np.sum(zm * dDos_m_f))
            E_band_tot = V_cell * E0_rel + dE_tot
            dDosA_c = w_r @ dTrGA_c
            dDosA_m = w_r @ dTrGA_m
            dE_band_A = (-1.0 / np.pi) * np.imag(np.sum(f_c * z_c * dDosA_c * dz_c)) + 2.0 * T * np.real(np.sum(zm * dDosA_m))
            two_E_band_A = 3.0 * V_cell * P0 + 2.0 * dE_band_A
            return n_4pir2, nA_4pir2, N_tot, two_E_band_A, E_band_tot, P0

        f0 = eval_at_mu(mu) - Z
        step = max(0.05, 0.05 * abs(mu), 1.5 * T)
        if f0 > 0:
            hi, f_hi = mu, f0
            lo = mu - step
            while eval_at_mu(lo) - Z > 0:
                hi = lo; step *= 2.0; lo -= step
        else:
            lo, f_lo = mu, f0
            hi = mu + step
            while eval_at_mu(hi) - Z < 0:
                lo = hi; step *= 2.0; hi += step
        mu_new = brentq(lambda m: eval_at_mu(m) - Z, lo, hi, xtol=1e-8, rtol=1e-8)
        n_4pir2, nA_4pir2, N_tot, two_E_band_A, E_band_tot, P0 = eval_at_mu(mu_new, full=True)

        n_new = np.zeros_like(r)
        n_new[1:] = np.maximum(n_4pir2[1:] / (4.0 * np.pi * r[1:]**2), 1e-30)
        n_new[0] = n_new[1]

        V_el_new, V_H_new, _ = poisson_potential(grid, n_new, Z)
        exc_new, vxc_new = xc_fn(n_new)
        V_eff_new = V_el_new + vxc_new - vxc_new[-1]

        res_vec = r * (V_eff_new - V_eff)
        err = float(np.sqrt(np.sum(w_r * res_vec**2) / max(np.sum(w_r * (r * V_eff_new)**2), 1e-12)))
        if verbose:
            print(f"  Dirac iter {it:2d}: mu={mu_new:+.4f}, N={N_tot:.7f}, err={err:.2e}")
        mu = mu_new
        if err < tol:
            n_e, V_el, V_H, exc, vxc, V_eff = n_new, V_el_new, V_H_new, exc_new, vxc_new, V_eff_new
            break

        vin = r * V_eff
        hist_in.append(vin.copy()); hist_res.append(res_vec.copy())
        if len(hist_in) > 5:
            hist_in.pop(0); hist_res.pop(0)
        beta = 0.4
        if len(hist_in) >= 2:
            k = len(hist_in) - 1
            dR = np.column_stack([hist_res[j + 1] - hist_res[j] for j in range(k)])
            dX = np.column_stack([hist_in[j + 1] - hist_in[j] for j in range(k)])
            sw = np.sqrt(w_r)
            dRw = dR * sw[:, None]; rw = hist_res[-1] * sw
            G_mat = dRw.T @ dRw + 1e-12 * np.eye(k) * np.trace(dRw.T @ dRw + 1e-30)
            try:
                gam = np.linalg.solve(G_mat, dRw.T @ rw)
                v_next = hist_in[-1] - dX @ gam + beta * (hist_res[-1] - dR @ gam)
            except np.linalg.LinAlgError:
                v_next = vin + beta * res_vec
        else:
            v_next = vin + beta * res_vec
        V_eff = np.zeros_like(r)
        V_eff[1:] = v_next[1:] / r[1:]
        V_eff -= V_eff[-1]
        V_eff[0] = V_eff[1]

    E_el = float(np.sum(w_r[1:] * 4.0 * np.pi * r[1:]**2 * n_e[1:] * (-Z / r[1:] + 0.5 * V_H[1:])))
    E_veff = float(np.sum(w_r[1:] * 4.0 * np.pi * r[1:]**2 * n_e[1:] * V_eff[1:]))
    int_veff_nA = float(np.sum(w_r[1:] * nA_4pir2[1:] * V_eff[1:]))
    T_vir = two_E_band_A - 2.0 * int_veff_nA
    F_xc = float(np.sum(w_r[1:] * 4.0 * np.pi * r[1:]**2 * n_e[1:] * exc[1:]))
    int_nvxc = float(np.sum(w_r[1:] * 4.0 * np.pi * r[1:]**2 * n_e[1:] * vxc[1:]))
    U_tot = (E_band_tot - E_veff) + E_el + F_xc
    P_xc_vir = (int_nvxc - F_xc) / V_cell
    P_vir = (T_vir + E_el) / (3.0 * V_cell) + P_xc_vir

    return {
        'rho': rws_to_rho(R0), 'R0': R0, 'V_cell': V_cell, 'mu': mu, 'U_Ha': U_tot,
        'P_dirac_GPa': P_vir * HA_TO_GPA,
        'P_NR_TF_GPa': tf['P_el_GPa'],
        'P_RTF_GPa': rtf['P_el_GPa'],
        'x_F': rtf['x_F'], 'err': err, 'it': it + 1
    }


# =============================================================================
# 6. EMBEDDED PUBLISHED FPEOS TABLE (193 STATES, ZHANG 2017 / MILITZER 2021)
# =============================================================================
FPEOS_NA_193 = [
    (1.933261, 19.746640, 1000.0, 14.188000, 0.054000),
    (1.933261, 19.746640, 2000.0, 16.087000, 0.067000),
    (1.933261, 19.746640, 6736.0, 23.519000, 0.131000),
    (1.933261, 19.746640, 10000.0, 28.028000, 0.227000),
    (1.933261, 19.746640, 20000.0, 41.920000, 0.222000),
    (1.933261, 19.746640, 50523.0, 87.729000, 0.598000),
    (1.933261, 19.746640, 67365.0, 113.657000, 0.630000),
    (1.933261, 19.746640, 101047.0, 185.940000, 1.301000),
    (1.933261, 19.746640, 126309.0, 247.336000, 1.492000),
    (1.933261, 19.746640, 202095.0, 477.145000, 0.945000),
    (1.933261, 19.746640, 252619.0, 659.317000, 0.997000),
    (1.933261, 19.746640, 505239.0, 1844.564000, 2.766000),
    (1.933261, 19.746640, 673653.0, 2816.698000, 3.554000),
    (1.933261, 19.746640, 842066.0, 3885.797000, 4.513000),
    (1.933261, 19.746640, 1010479.0, 5021.092000, 4.777000),
    (1.933261, 19.746640, 2020958.0, 12166.157000, 11.092000),
    (1.933261, 19.746640, 4041916.0, 29482.000000, 173.000000),
    (1.933261, 19.746640, 8083831.0, 64923.000000, 226.000000),
    (1.933261, 19.746640, 16167663.0, 133306.000000, 305.000000),
    (1.933261, 19.746640, 32335325.0, 269840.000000, 409.000000),
    (1.933261, 19.746640, 64670651.0, 541096.000000, 484.000000),
    (1.933261, 19.746640, 129341301.0, 1083109.000000, 478.000000),
    (2.899882, 13.164470, 1000.0, 51.364000, 0.058000),
    (2.899882, 13.164470, 2000.0, 53.417000, 0.037000),
    (2.899882, 13.164470, 6736.0, 63.489000, 0.189000),
    (2.899882, 13.164470, 10000.0, 70.339000, 0.287000),
    (2.899882, 13.164470, 20000.0, 93.127000, 0.381000),
    (2.899882, 13.164470, 50523.0, 158.934000, 1.029000),
    (2.899882, 13.164470, 67365.0, 205.169000, 2.413000),
    (2.899882, 13.164470, 101047.0, 308.258000, 1.696000),
    (2.899882, 13.164470, 126309.0, 400.009000, 1.786000),
    (2.899882, 13.164470, 202095.0, 746.017000, 1.184000),
    (2.899882, 13.164470, 252619.0, 1017.577000, 3.201000),
    (2.899882, 13.164470, 505239.0, 2754.970000, 3.780000),
    (2.899882, 13.164470, 673653.0, 4175.410000, 4.137000),
    (2.899882, 13.164470, 842066.0, 5752.066000, 6.513000),
    (2.899882, 13.164470, 1010479.0, 7395.904000, 7.464000),
    (2.899882, 13.164470, 2020958.0, 18023.606000, 18.793000),
    (2.899882, 13.164470, 4041916.0, 42176.000000, 503.000000),
    (2.899882, 13.164470, 8083831.0, 96967.000000, 422.000000),
    (2.899882, 13.164470, 16167663.0, 199650.000000, 485.000000),
    (2.899882, 13.164470, 32335325.0, 403512.000000, 523.000000),
    (2.899882, 13.164470, 64670651.0, 811667.000000, 716.000000),
    (2.899882, 13.164470, 129341301.0, 1623370.000000, 720.000000),
    (3.866510, 9.873350, 1000.0, 116.922000, 0.055000),
    (3.866510, 9.873350, 2000.0, 118.226000, 0.089000),
    (3.866510, 9.873350, 6736.0, 130.423000, 0.252000),
    (3.866510, 9.873350, 10000.0, 139.809000, 0.186000),
    (3.866510, 9.873350, 20000.0, 169.207000, 0.410000),
    (3.866510, 9.873350, 50523.0, 260.541000, 1.254000),
    (3.866510, 9.873350, 67365.0, 321.519000, 1.103000),
    (3.866510, 9.873350, 101047.0, 460.110000, 3.016000),
    (3.866510, 9.873350, 126309.0, 590.228000, 1.304000),
    (3.866510, 9.873350, 202095.0, 1044.800000, 1.683000),
    (3.866510, 9.873350, 252619.0, 1405.494000, 2.324000),
    (3.866510, 9.873350, 505239.0, 3698.490000, 5.165000),
    (3.866510, 9.873350, 673653.0, 5545.688000, 8.316000),
    (3.866510, 9.873350, 1010479.0, 9774.178000, 11.355000),
    (3.866510, 9.873350, 2020958.0, 23800.949000, 25.137000),
    (3.866510, 9.873350, 4041916.0, 56000.000000, 462.000000),
    (3.866510, 9.873350, 8083831.0, 128739.000000, 370.000000),
    (3.866510, 9.873350, 16167663.0, 266032.000000, 361.000000),
    (3.866510, 9.873350, 32335325.0, 537765.000000, 471.000000),
    (3.866510, 9.873350, 64670651.0, 1081196.000000, 464.000000),
    (3.866510, 9.873350, 129341301.0, 2165931.000000, 434.000000),
    (4.833143, 7.898670, 1000.0, 212.604000, 0.243000),
    (4.833143, 7.898670, 2000.0, 212.933000, 0.179000),
    (4.833143, 7.898670, 6736.0, 228.442000, 0.392000),
    (4.833143, 7.898670, 10000.0, 239.896000, 0.622000),
    (4.833143, 7.898670, 20000.0, 276.517000, 0.682000),
    (4.833143, 7.898670, 50523.0, 382.673000, 2.061000),
    (4.833143, 7.898670, 67365.0, 457.774000, 2.967000),
    (4.833143, 7.898670, 101047.0, 635.353000, 2.571000),
    (4.833143, 7.898670, 126309.0, 799.298000, 2.213000),
    (4.833143, 7.898670, 202095.0, 1371.469000, 4.501000),
    (4.833143, 7.898670, 673653.0, 6967.727000, 5.641000),
    (4.833143, 7.898670, 842066.0, 9482.577000, 7.082000),
    (4.833143, 7.898670, 1010479.0, 12147.289000, 13.815000),
    (4.833143, 7.898670, 2020958.0, 29593.891000, 29.736000),
    (4.833143, 7.898670, 4041916.0, 70264.000000, 911.000000),
    (4.833143, 7.898670, 8083831.0, 159314.000000, 728.000000),
    (4.833143, 7.898670, 16167663.0, 331850.000000, 556.000000),
    (4.833143, 7.898670, 32335325.0, 672886.000000, 929.000000),
    (4.833143, 7.898670, 64670651.0, 1352187.000000, 1254.000000),
    (4.833143, 7.898670, 129341301.0, 2708696.000000, 1062.000000),
    (5.799767, 6.582230, 1000.0, 328.744000, 0.369000),
    (5.799767, 6.582230, 2000.0, 338.472000, 0.347000),
    (5.799767, 6.582230, 6736.0, 359.976000, 0.374000),
    (5.799767, 6.582230, 10000.0, 373.467000, 0.345000),
    (5.799767, 6.582230, 20000.0, 416.094000, 0.810000),
    (5.799767, 6.582230, 50523.0, 555.738000, 1.766000),
    (5.799767, 6.582230, 67365.0, 647.436000, 2.140000),
    (5.799767, 6.582230, 101047.0, 864.505000, 4.332000),
    (5.799767, 6.582230, 126309.0, 1050.795000, 2.804000),
    (5.799767, 6.582230, 202095.0, 1737.763000, 5.704000),
    (5.799767, 6.582230, 252619.0, 2279.227000, 3.294000),
    (5.799767, 6.582230, 505239.0, 5666.848000, 7.043000),
    (5.799767, 6.582230, 673653.0, 8401.651000, 11.289000),
    (5.799767, 6.582230, 842066.0, 11401.922000, 6.549000),
    (5.799767, 6.582230, 1010479.0, 14577.435000, 13.180000),
    (5.799767, 6.582230, 2020958.0, 35301.255000, 31.692000),
    (5.799767, 6.582230, 4041916.0, 82799.000000, 586.000000),
    (5.799767, 6.582230, 8083831.0, 191986.000000, 716.000000),
    (5.799767, 6.582230, 16167663.0, 396586.000000, 974.000000),
    (5.799767, 6.582230, 32335325.0, 806579.000000, 1980.000000),
    (5.799767, 6.582230, 64670651.0, 1619343.000000, 1188.000000),
    (5.799767, 6.582230, 129341301.0, 3250600.000000, 1109.000000),
    (6.766397, 5.641910, 1000.0, 474.467000, 0.502000),
    (6.766397, 5.641910, 2000.0, 487.373000, 0.657000),
    (6.766397, 5.641910, 6736.0, 521.881000, 0.591000),
    (6.766397, 5.641910, 10000.0, 539.045000, 1.064000),
    (6.766397, 5.641910, 20000.0, 593.056000, 1.122000),
    (6.766397, 5.641910, 50523.0, 753.916000, 2.472000),
    (6.766397, 5.641910, 67365.0, 856.381000, 3.505000),
    (6.766397, 5.641910, 101047.0, 1113.750000, 4.441000),
    (6.766397, 5.641910, 126309.0, 1343.067000, 5.618000),
    (6.766397, 5.641910, 202095.0, 2135.183000, 3.606000),
    (6.766397, 5.641910, 252619.0, 2775.815000, 11.088000),
    (6.766397, 5.641910, 505239.0, 6836.229000, 43.776000),
    (6.766397, 5.641910, 1010479.0, 17002.389000, 18.520000),
    (6.766397, 5.641910, 2020958.0, 41092.767000, 43.156000),
    (6.766397, 5.641910, 4041916.0, 95152.000000, 638.000000),
    (6.766397, 5.641910, 8083831.0, 221303.000000, 870.000000),
    (6.766397, 5.641910, 16167663.0, 462981.000000, 1088.000000),
    (6.766397, 5.641910, 32335325.0, 939845.000000, 1261.000000),
    (6.766397, 5.641910, 64670651.0, 1889668.000000, 1722.000000),
    (6.766397, 5.641910, 129341301.0, 3790283.000000, 1688.000000),
    (7.733027, 4.936670, 1000.0, 643.097000, 0.617000),
    (7.733027, 4.936670, 2000.0, 663.293000, 0.992000),
    (7.733027, 4.936670, 6736.0, 720.773000, 0.722000),
    (7.733027, 4.936670, 10000.0, 741.007000, 0.806000),
    (7.733027, 4.936670, 20000.0, 804.388000, 1.289000),
    (7.733027, 4.936670, 50523.0, 994.054000, 2.651000),
    (7.733027, 4.936670, 67365.0, 1111.232000, 5.255000),
    (7.733027, 4.936670, 101047.0, 1399.114000, 4.166000),
    (7.733027, 4.936670, 126309.0, 1659.048000, 4.676000),
    (7.733027, 4.936670, 202095.0, 2591.931000, 4.255000),
    (7.733027, 4.936670, 252619.0, 3303.752000, 8.360000),
    (7.733027, 4.936670, 505239.0, 7780.269000, 11.793000),
    (7.733027, 4.936670, 673653.0, 11385.161000, 11.402000),
    (7.733027, 4.936670, 842066.0, 15330.286000, 7.298000),
    (7.733027, 4.936670, 1010479.0, 19520.251000, 15.423000),
    (7.733027, 4.936670, 2020958.0, 46973.542000, 48.752000),
    (7.733027, 4.936670, 4041916.0, 110719.000000, 910.000000),
    (7.733027, 4.936670, 8083831.0, 252891.000000, 576.000000),
    (7.733027, 4.936670, 16167663.0, 529362.000000, 740.000000),
    (7.733027, 4.936670, 32335325.0, 1071009.000000, 846.000000),
    (7.733027, 4.936670, 64670651.0, 2158572.000000, 1196.000000),
    (7.733027, 4.936670, 129341301.0, 4330749.000000, 1119.000000),
    (9.666274, 3.949340, 1000.0, 1108.954000, 1.743000),
    (9.666274, 3.949340, 2000.0, 1117.905000, 0.982000),
    (9.666274, 3.949340, 6736.0, 1206.365000, 1.293000),
    (9.666274, 3.949340, 10000.0, 1249.465000, 1.119000),
    (9.666274, 3.949340, 20000.0, 1335.653000, 2.305000),
    (9.666274, 3.949340, 50523.0, 1593.076000, 2.418000),
    (9.666274, 3.949340, 67365.0, 1743.429000, 4.580000),
    (9.666274, 3.949340, 101047.0, 2095.294000, 6.345000),
    (9.666274, 3.949340, 126309.0, 2430.611000, 4.391000),
    (9.666274, 3.949340, 202095.0, 3612.055000, 9.159000),
    (9.666274, 3.949340, 252619.0, 4514.587000, 19.281000),
    (9.666274, 3.949340, 505239.0, 10066.349000, 36.880000),
    (9.666274, 3.949340, 673653.0, 14583.452000, 32.203000),
    (9.666274, 3.949340, 842066.0, 19388.507000, 22.217000),
    (9.666274, 3.949340, 1010479.0, 24565.042000, 27.627000),
    (9.666274, 3.949340, 2020958.0, 58584.141000, 41.264000),
    (9.666274, 3.949340, 4041916.0, 136021.000000, 929.000000),
    (9.666274, 3.949340, 8083831.0, 312790.000000, 723.000000),
    (9.666274, 3.949340, 16167663.0, 659064.000000, 804.000000),
    (9.666274, 3.949340, 32335325.0, 1341369.000000, 899.000000),
    (9.666274, 3.949340, 64670651.0, 2695922.000000, 1248.000000),
    (9.666274, 3.949340, 129341301.0, 5409702.000000, 1224.000000),
    (11.599517, 3.291120, 1000.0, 1719.947000, 0.679000),
    (11.599517, 3.291120, 2000.0, 1734.453000, 0.694000),
    (11.599517, 3.291120, 6736.0, 1833.064000, 1.591000),
    (11.599517, 3.291120, 10000.0, 1897.787000, 1.045000),
    (11.599517, 3.291120, 20000.0, 2022.301000, 1.531000),
    (11.599517, 3.291120, 50523.0, 2349.838000, 4.268000),
    (11.599517, 3.291120, 67365.0, 2540.671000, 4.346000),
    (11.599517, 3.291120, 101047.0, 2974.510000, 4.978000),
    (11.599517, 3.291120, 126309.0, 3347.311000, 6.439000),
    (11.599517, 3.291120, 202095.0, 4761.026000, 8.592000),
    (11.599517, 3.291120, 252619.0, 5807.043000, 23.954000),
    (11.599517, 3.291120, 505239.0, 12570.835000, 49.593000),
    (11.599517, 3.291120, 673653.0, 17980.381000, 56.074000),
    (11.599517, 3.291120, 842066.0, 23677.471000, 45.049000),
    (11.599517, 3.291120, 1010479.0, 29716.004000, 28.994000),
    (11.599517, 3.291120, 2020958.0, 70310.041000, 114.600000),
    (11.599517, 3.291120, 4041916.0, 159648.000000, 1546.000000),
    (11.599517, 3.291120, 8083831.0, 372985.000000, 1048.000000),
    (11.599517, 3.291120, 16167663.0, 790330.000000, 1276.000000),
    (11.599517, 3.291120, 32335325.0, 1608152.000000, 1496.000000),
    (11.599517, 3.291120, 64670651.0, 3236364.000000, 1971.000000),
    (11.599517, 3.291120, 129341301.0, 6493497.000000, 2051.000000)
]

# =============================================================================
# VERIFICATION WORKER FUNCTIONS (TOP-LEVEL FOR MULTIPROCESSING)
# =============================================================================

def _worker_aaks(job):
    tag, rho, r_scale, T_K, xc, N = job
    R0 = rho_to_rws(rho) * r_scale
    res = solve_aaks(Z_NA, R0, T_K, xc=xc, N=N, alpha=6.0, tol=1e-8)
    # Post-SCF PBE exchange virial shift (exact Levy-Perdew homogeneous scaling for exchange)
    r, w_r, n = res['r'], res['w_r'], res['n_e']
    V = 4.0 * np.pi / 3.0 * R0**3
    dn_dr = np.gradient(n, r)
    k_F = (3.0 * np.pi**2 * n)**(1.0 / 3.0)
    s = np.abs(dn_dr) / (2.0 * k_F * np.maximum(n, 1e-30))
    s[0] = 0.0
    kappa_pbe, mu_pbe = 0.804, 0.2195149727645171
    Fx = 1.0 + kappa_pbe - kappa_pbe / (1.0 + mu_pbe * s**2 / kappa_pbe)
    ex_lda = -0.75 * (3.0 / np.pi)**(1.0 / 3.0) * (n**(1.0 / 3.0))
    dEx_pbe = float(np.sum(w_r[1:] * 4.0 * np.pi * r[1:]**2 * n[1:] * ex_lda[1:] * (Fx[1:] - 1.0)))
    dPx_pbe_rel = ((dEx_pbe / (3.0 * V)) * HA_TO_GPA) / res['P_vir_GPa']
    return {
        'tag': tag, 'rho': rho, 'r_scale': r_scale, 'R0': R0, 'V_cell': V, 'T_K': T_K, 'xc': xc,
        'P_TF_GPa': res['P_TF_GPa'], 'P_vir_GPa': res['P_vir_GPa'], 'P_str_GPa': res['P_str_GPa'],
        'U_Ha': res['U_Ha'], 'shells': res['shells'], 'err': res['err'], 'dPx_pbe_rel': dPx_pbe_rel
    }

def _worker_avion(rho):
    R0 = rho_to_rws(rho)
    res = solve_avion(Z_NA, R0, 3000.0, xc='pz81', N=220, alpha=6.5, tol=1e-7)
    return {'rho': rho, 'mu': res['mu'], 'key_bands': res['key_bands'], 'err': res['err']}

def _worker_pw3d(job):
    tag, lattice, rho, r_scale, xc, n_grid, g_cut_fac, nk = job
    rho_eff = rho / (r_scale**3)
    res = solve_cubic_pw_dft(Z_NA, rho_eff, 3000.0, lattice=lattice, xc=xc,
                             n_grid=n_grid, g_cut_fac=g_cut_fac, nk=nk, tol=1e-8)
    tf = solve_ft_tf(Z_NA, res['R_WS'], 3000.0, tol=1e-10)
    M_ion_au = M_NA * 1822.8884862
    omega_p = np.sqrt(4.0 * np.pi * Z_NA**2 / (res['V_cell'] * M_ion_au))
    # Harmonic bcc/fcc Coulomb crystal ZPE (u_1 = 0.5113875 for bcc, 0.513194 for fcc; Baiko et al. 2001)
    u1 = 0.5113875 if lattice == 'bcc' else 0.5131940
    P_zpe_GPa = 0.5 * (1.5 * u1 * omega_p / res['V_cell']) * HA_TO_GPA
    res['tag'] = tag
    res['P_TF_GPa'] = tf['P_el_GPa']
    res['P_zpe_GPa'] = P_zpe_GPa
    return res

def _worker_dirac(job):
    tag, rho, r_scale, xc, N = job
    R0 = rho_to_rws(rho) * r_scale
    res = solve_dirac_aaks(Z_NA, R0, 3000.0, xc=xc, N=N, alpha=6.0, tol=1e-8)
    res['tag'] = tag
    res['rho_nom'] = rho
    res['r_scale'] = r_scale
    return res

def _log_interp_onset(rhos, deltas, target=0.01):
    for i in range(len(rhos) - 1):
        if abs(deltas[i]) >= target >= abs(deltas[i + 1]):
            x0, x1 = np.log(rhos[i]), np.log(rhos[i + 1])
            y0, y1 = np.log(abs(deltas[i])), np.log(abs(deltas[i + 1]))
            t = (np.log(target) - y0) / (y1 - y0)
            rho_o = float(np.exp(x0 + t * (x1 - x0)))
            return rho_o
    raise AssertionError("Onset bracket not found")

def main():
    t_start = time.time()
    n_workers = min(8, os.cpu_count() or 1)
    print(f"=== PC-5623 Standalone Verification Suite (workers={n_workers}) ===", flush=True)

    # -------------------------------------------------------------------------
    # BLOCK 1: Analytic Lower Bound, Nuclear EC Limit, and Solver Self-Checks
    # -------------------------------------------------------------------------
    print("\n[BLOCK 1] Analytic Lower Bound, Ultra-Relativistic EC Limit & Self-Checks", flush=True)
    # Verify Fermi-Dirac spline accuracy vs direct Gauss-Legendre quadrature
    max_fd_err = 0.0
    for k in (0.5, 1.5):
        for eta in (-30.0, -5.0, 0.0, 3.5, 19.5, 50.0, 250.0):
            err_fd = abs(fermi_dirac(k, eta) - _fermi_dirac_exact(k, eta)) / abs(_fermi_dirac_exact(k, eta))
            max_fd_err = max(max_fd_err, err_fd)
    assert max_fd_err < 1e-12, f"FD spline error too large: {max_fd_err}"
    print(f"  Fermi-Dirac spline max relative error: {max_fd_err:.2e} (< 1e-12 PASS)")

    # Exact Ewald Madelung constants
    _, a_bcc = ewald_cubic_madelung(Z_NA, 1.0, 'bcc')
    _, a_fcc = ewald_cubic_madelung(Z_NA, 1.0, 'fcc')
    assert abs(a_bcc - 0.89592925568) < 1e-8
    assert abs(a_fcc - 0.89587361519) < 1e-8
    print(f"  Ewald Madelung constants: alpha_bcc={a_bcc:.9f}, alpha_fcc={a_fcc:.9f} (PASS)")

    # Analytic asymptotic lower bound on |P_phys - P_TF^NR| / P_phys
    c_x = (5.0 / (4.0 * np.pi)) * (4.0 / (9.0 * np.pi))**(1.0 / 3.0)
    c_mad = (5.0 / 3.0) * (0.9 - a_bcc) * (Z_NA**(2.0 / 3.0)) / ((9.0 * np.pi / 4.0)**(2.0 / 3.0))
    c1_bcc = c_x - c_mad
    c_rel = (5.0 / 14.0) * ((9.0 * np.pi / 4.0)**(2.0 / 3.0)) / (C_AU**2)
    min_sph = 3.0 * ((c_x / 2.0)**(2.0 / 3.0)) * (c_rel**(1.0 / 3.0))
    min_bcc = 3.0 * ((c1_bcc / 2.0)**(2.0 / 3.0)) * (c_rel**(1.0 / 3.0))
    rs_star_bcc = (2.0 * c_rel / c1_bcc)**(1.0 / 3.0)
    rho_star_bcc = rws_to_rho(rs_star_bcc * Z_NA**(1.0 / 3.0))
    print(f"  Asymptotic coefficients: c_x={c_x:.6f}, c_mad={c_mad:.6f}, c1_bcc={c1_bcc:.6f}, c_rel={c_rel:.5e}")
    print(f"  Analytic lower bound (sphere): {min_sph*100:.3f}%; (bcc): {min_bcc*100:.3f}% at rs*={rs_star_bcc:.5f} a0 (rho*={rho_star_bcc:.0f} g/cc)")
    assert 0.0264 < min_bcc < 0.0266 and 0.0272 < min_sph < 0.0274

    # 23Na + e- -> 23Ne + nu_e electron-capture upper stability threshold (Q_EC = 4.3758 MeV)
    Q_EC_MeV = 4.3758
    gamma_EC = 1.0 + Q_EC_MeV / 0.510998950
    xF_EC = np.sqrt(gamma_EC**2 - 1.0)
    V_EC = Z_NA / ((C_AU * xF_EC)**3 / (3.0 * np.pi**2))
    R0_EC = (3.0 * V_EC / (4.0 * np.pi))**(1.0 / 3.0)
    rho_EC = rws_to_rho(R0_EC)
    rtf_EC = solve_rel_tf_T0(Z_NA, R0_EC, tol=1e-10, r_nuc_scale=1.0)
    rtf_EC_2 = solve_rel_tf_T0(Z_NA, R0_EC, tol=1e-10, r_nuc_scale=2.0)
    dnuc_EC = (rtf_EC_2['P_el_GPa'] - rtf_EC['P_el_GPa']) / rtf_EC['P_el_GPa']
    # Relativistic exchange + Madelung + ZPE at rho_EC
    beta_EC = np.sqrt(1.0 + xF_EC**2); eta_EC = np.arcsinh(xF_EC)
    g_EC = beta_EC / xF_EC - eta_EC / (xF_EC**2)
    psi_P_EC = (1.0 - 1.5 * g_EC**2) - 6.0 * g_EC * (eta_EC / xF_EC**2 - 1.0 / (xF_EC * beta_EC))
    Px_rel_EC = (-(C_AU * xF_EC)**4 / (12.0 * np.pi**3)) * psi_P_EC
    P_rtf_EC_au = rtf_EC['P_el_GPa'] / HA_TO_GPA
    dP_mad_EC = (0.9 - a_bcc) * Z_NA**2 / (3.0 * V_EC * R0_EC)
    M_ion_au = M_NA * 1822.8884862
    P_zpe_EC = 0.5 * (1.5 * 0.5113875 * np.sqrt(4.0 * np.pi * Z_NA**2 / (V_EC * M_ion_au))) / V_EC
    print(f"  23Na->23Ne EC limit: x_F={xF_EC:.4f}, rho_EC={rho_EC:.3e} g/cc, P_RTF={rtf_EC['P_el_GPa']/1e3:.3e} TPa")
    print(f"    At rho_EC: Px_rel/P_RTF={Px_rel_EC/P_rtf_EC_au:+.5f}, dP_mad/P_RTF={dP_mad_EC/P_rtf_EC_au:+.5f}, "
          f"P_zpe/P_RTF={P_zpe_EC/P_rtf_EC_au:+.5f}, d_rnuc(2x)={dnuc_EC:+.2e}")
    assert abs(Px_rel_EC / P_rtf_EC_au) < 0.002 and abs(dnuc_EC) < 5e-4

    # -------------------------------------------------------------------------
    # BLOCK 2: Published Experimental & First-Principles Reference Benchmarks
    # -------------------------------------------------------------------------
    print("\n[BLOCK 2] Published Reference Benchmarks (Polsin 2022, FPEOS 193-pt, Li 2015)", flush=True)
    # 2a. Polsin et al. (Nat. Commun. 2022)
    for label, rho, drho, T_K, P_exp, dP_exp in [
        ("Polsin 2022 R-3m", 5.40, 0.20, 2500.0, 315.0, 11.0),
        ("Polsin 2022 hP4 ", 6.28, 0.23, 3000.0, 409.0, 15.0),
    ]:
        p_tf = solve_ft_tf(Z_NA, rho_to_rws(rho), T_K)['P_el_GPa']
        p_hi = solve_ft_tf(Z_NA, rho_to_rws(rho + drho), T_K)['P_el_GPa']
        p_lo = solve_ft_tf(Z_NA, rho_to_rws(rho - drho), T_K)['P_el_GPa']
        p_tfd = solve_ft_tfd_T0(Z_NA, rho_to_rws(rho))['P_el_GPa']
        rel = (P_exp - p_tf) / P_exp
        sig = (p_tf / P_exp) * np.hypot(0.5 * (p_hi - p_lo) / p_tf, dP_exp / P_exp)
        print(f"  {label}: P_exp={P_exp:.0f}+-{dP_exp:.0f} GPa, P_TF={p_tf:.1f} GPa, "
              f"(P-P_TF)/P={rel:+.4f}+-{sig:.4f}, (P-P_TFD)/P={(P_exp-p_tfd)/P_exp:+.4f}")
        assert abs(rel) > 0.7

    # 2b. FPEOS (Zhang et al. 2017 / Militzer et al. 2021): 3000 K interpolated isotherm
    by_rho = {}
    by_T = {}
    for rho, V, T_K, P, dP in FPEOS_NA_193:
        by_rho.setdefault(round(rho, 4), []).append((rho, V, T_K, P, dP))
        by_T.setdefault(T_K, []).append((rho, V, T_K, P, dP))

    print("  FPEOS Na interpolated to T = 3000 K:")
    tfd_crossing_seen = False
    for rk in sorted(by_rho.keys()):
        pts = sorted(by_rho[rk], key=lambda x: x[2])
        rho, V = pts[0][0], pts[0][1]
        Ts = np.array([p[2] for p in pts if p[2] <= 51000])
        Ps = np.array([p[3] for p in pts if p[2] <= 51000])
        dPs = np.array([p[4] for p in pts if p[2] <= 51000])
        P3k = float(CubicSpline(Ts, Ps)(3000.0))
        P3k_lin = Ps[1] + (Ps[2] - Ps[1]) * (3000.0 - Ts[1]) / (Ts[2] - Ts[1])
        sig = float(np.hypot(max(dPs[1], dPs[2]), abs(P3k - P3k_lin)))
        R0 = V_ang3_to_rws(V)
        tf = solve_ft_tf(Z_NA, R0, 3000.0)
        tfd = solve_ft_tfd_T0(Z_NA, R0)
        rel_el = (P3k - tf['P_el_GPa']) / P3k
        rel_tot = (P3k - tf['P_tot_id_GPa']) / P3k
        rel_tfd = (P3k - tfd['P_el_GPa']) / P3k
        if abs(rho - 5.7998) < 0.01 and abs(rel_tfd) < 0.005:
            tfd_crossing_seen = True
        print(f"    rho={rho:7.4f} g/cc: P_3000={P3k:7.2f}+-{sig:4.2f} GPa | P_TF={tf['P_el_GPa']:7.2f} "
              f"({rel_el:+.4f}, +ion:{rel_tot:+.4f}) | TFD:{rel_tfd:+.4f}")
        assert rel_el < -0.80
    assert tfd_crossing_seen, "Expected accidental TFD crossing near 5.80 g/cc"

    # 2c. FPEOS hot isotherms (T >= 2e5 K) + blackbody radiation pressure
    A_RAD_3_TPA = (4.0 * 5.670374419e-8 / (3.0 * 2.99792458e8)) * 1e-12
    print("  FPEOS hot isotherms (T >= 2e5 K) across all 9 isochores:")
    for T_K in sorted(by_T.keys()):
        if T_K < 1.9e5:
            continue
        pts = by_T[T_K]
        if len(pts) < 4:
            continue
        d_el, d_tot, P_list = [], [], []
        for rho, V, _, P, dP in pts:
            tf = solve_ft_tf(Z_NA, V_ang3_to_rws(V), T_K)
            d_el.append((P - tf['P_el_GPa']) / P)
            d_tot.append((P - tf['P_tot_id_GPa']) / P)
            P_list.append(P * 1e-3)
        P_rad = A_RAD_3_TPA * (T_K**4)
        all_ok = max(abs(x) for x in d_tot) <= 0.01
        print(f"    T={T_K:10.0f} K (P={min(P_list):6.2f}-{max(P_list):7.2f} TPa): "
              f"TF_el=[{min(d_el):+.4f},{max(d_el):+.4f}] | TF+ion=[{min(d_tot):+.4f},{max(d_tot):+.4f}] "
              f"| P_rad/P=[{P_rad/max(P_list)*100:5.2f}%,{P_rad/min(P_list)*100:6.2f}%] | <=1%: {all_ok}")
        if T_K > 3.0e7:
            assert all_ok, f"Expected <=1% at T={T_K}"
            assert min(d_el) > 0.08, "Pure electronic TF must exceed 8% floor due to 1/(Z+1)"

    # 2d. Li et al. (PRL 2015) cold DFT-PBE up to 20 TPa
    print("  Li et al. (2015) cold DFT-PBE electride phases:")
    for label, V_ang3, P_tpa in [
        ("oP8  (1.75 TPa)", 3.2375, 1.75),
        ("oP8  (2.00 TPa)", 3.0528, 2.00),
        ("cI24 (16.0 TPa)", 1.2655, 16.0),
        ("cI24 (20.0 TPa)", 1.1480, 20.0),
        ("bcc  (20.0 TPa)", 1.1750, 20.0),
    ]:
        rho = V_ang3_to_rho(V_ang3); R0 = V_ang3_to_rws(V_ang3)
        P_gpa = P_tpa * 1e3
        p_tf = solve_ft_tf(Z_NA, R0, 0.0)['P_el_GPa']
        p_tfd = solve_ft_tfd_T0(Z_NA, R0)['P_el_GPa']
        p_tfq = solve_tfq_T0(Z_NA, R0)['P_tfq_GPa']
        print(f"    {label} (rho={rho:6.3f} g/cc): TF={(P_gpa-p_tf)/P_gpa:+.4f}, "
              f"TFD={(P_gpa-p_tfd)/P_gpa:+.4f}, TFQ={(P_gpa-p_tfq)/P_gpa:+.4f}")

    # -------------------------------------------------------------------------
    # BLOCK 3: Non-Relativistic All-Electron AA-KS & AvIon Core-Shell Ionization
    # -------------------------------------------------------------------------
    print("\n[BLOCK 3] Non-Relativistic All-Electron AA-KS & AvIon Core-Shell Spectrum", flush=True)
    aaks_jobs = [
        ('hP4_6.28',   6.28,   1.0,   3000.0, 'pz81',  260),
        ('2p_in',     12.50,   1.0,   3000.0, 'pz81',  280),
        ('2p_out',    12.70,   1.0,   3000.0, 'pz81',  280),
        ('Li_20TPa',  33.254,  1.0,   3000.0, 'pz81',  280),
        ('2s_in',     54.0,    1.0,   3000.0, 'pz81',  280),
        ('2s_out',    57.0,    1.0,   3000.0, 'pz81',  280),
        ('1s_in',   7500.0,    1.0,   3000.0, 'pz81',  280),
        ('1s_out',  8000.0,    1.0,   3000.0, 'pz81',  280),
        ('50k_m',  50000.0,    0.999, 3000.0, 'pz81',  280),
        ('50k_p',  50000.0,    1.001, 3000.0, 'pz81',  280),
        ('65k_0',  65000.0,    1.0,   3000.0, 'pz81',  280),
        ('65k_m',  65000.0,    0.999, 3000.0, 'pz81',  280),
        ('65k_p',  65000.0,    1.001, 3000.0, 'pz81',  280),
        ('65k_pw', 65000.0,    1.0,   3000.0, 'pw92',  280),
        ('65k_dx', 65000.0,    1.0,   3000.0, 'dirac', 280),
        ('65k_no', 65000.0,    1.0,   3000.0, 'none',  280),
        ('65k_T3', 65000.0,    1.0,    300.0, 'pz81',  280),
        ('65k_T30',65000.0,    1.0,  30000.0, 'pz81',  280),
        ('80k_m',  80000.0,    0.999, 3000.0, 'pz81',  280),
        ('80k_p',  80000.0,    1.001, 3000.0, 'pz81',  280),
        ('100k_m',100000.0,    0.999, 3000.0, 'pz81',  280),
        ('100k_p',100000.0,    1.001, 3000.0, 'pz81',  280),
    ]
    avion_rhos = [6.28, 11.60, 33.25, 200.0, 1000.0, 2000.0, 5000.0, 10000.0]

    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        aaks_res = {r['tag']: r for r in ex.map(_worker_aaks, aaks_jobs)}
        avion_res = list(ex.map(_worker_avion, avion_rhos))

    for tag in ['hP4_6.28', '2p_in', '2p_out', 'Li_20TPa', '2s_in', '2s_out', '1s_in', '1s_out', '65k_0']:
        r = aaks_res[tag]
        assert r['err'] < 1e-7, f"AA-KS {tag} did not converge: {r['err']}"
        sh = ", ".join(f"{nm}:{e:+.3f}({f:.2f})" for nm, e, f in r['shells'])
        dv = (r['P_vir_GPa'] - r['P_TF_GPa']) / r['P_vir_GPa']
        print(f"  AA-KS {tag:9s} (rho={r['rho']:7.2f}): P_vir={r['P_vir_GPa']/1e3:9.4g} TPa, d_vir={dv:+.5f} | {sh}")

    # Verify shell ionization brackets
    assert any(s[0] == '2p' for s in aaks_res['2p_in']['shells'])
    assert not any(s[0] == '2p' for s in aaks_res['2p_out']['shells'])
    assert any(s[0] == '2s' for s in aaks_res['2s_in']['shells'])
    assert not any(s[0] == '2s' for s in aaks_res['2s_out']['shells'])
    assert any(s[0] == '1s' for s in aaks_res['1s_in']['shells'])
    assert not any(s[0] == '1s' for s in aaks_res['1s_out']['shells'])
    assert len(aaks_res['65k_0']['shells']) == 0
    # Verify Li 2015 20 TPa benchmark (AA-KS P_vir ~ 20.2 TPa vs Li 20.0 TPa, within 2%)
    assert abs(aaks_res['Li_20TPa']['P_vir_GPa'] / 1e3 - 20.0) / 20.0 < 0.02

    # Compute AA-KS thermodynamic -dU/dV across 50k, 65k, 80k, 100k
    du_rhos, du_deltas = [], []
    for rk, km, kp in [(50000.0, '50k_m', '50k_p'), (65000.0, '65k_m', '65k_p'),
                       (80000.0, '80k_m', '80k_p'), (100000.0, '100k_m', '100k_p')]:
        rm, rp = aaks_res[km], aaks_res[kp]
        PdU = -(rp['U_Ha'] - rm['U_Ha']) / (rp['V_cell'] - rm['V_cell']) * HA_TO_GPA
        Ptf = solve_ft_tf(Z_NA, rho_to_rws(rk), 3000.0)['P_el_GPa']
        dd = (PdU - Ptf) / PdU
        du_rhos.append(rk); du_deltas.append(dd)
        print(f"  AA-KS -dU/dV at rho={rk:7.0f}: P={PdU/1e3:.4e} TPa, (P-P_TF)/P={dd:+.5f}")
    rho_nr_aaks = _log_interp_onset(du_rhos, du_deltas, 0.01)
    P_nr_aaks = solve_ft_tf(Z_NA, rho_to_rws(rho_nr_aaks), 3000.0)['P_el_GPa'] / 1e3 / 1.01
    print(f"  => AA-KS (-dU/dV) NR 1% onset: rho={rho_nr_aaks:.0f} g/cc, P={P_nr_aaks:.3e} TPa ({P_nr_aaks*1e-6:.2f} EPa)")

    # Verify XC & temperature invariance at 65,000 g/cc
    d65_pz = (aaks_res['65k_0']['P_vir_GPa'] - aaks_res['65k_0']['P_TF_GPa']) / aaks_res['65k_0']['P_vir_GPa']
    d65_pw = (aaks_res['65k_pw']['P_vir_GPa'] - aaks_res['65k_pw']['P_TF_GPa']) / aaks_res['65k_pw']['P_vir_GPa']
    d65_dx = (aaks_res['65k_dx']['P_vir_GPa'] - aaks_res['65k_dx']['P_TF_GPa']) / aaks_res['65k_dx']['P_vir_GPa']
    d65_T3 = (aaks_res['65k_T3']['P_vir_GPa'] - aaks_res['65k_T3']['P_TF_GPa']) / aaks_res['65k_T3']['P_vir_GPa']
    d65_T30 = (aaks_res['65k_T30']['P_vir_GPa'] - aaks_res['65k_T30']['P_TF_GPa']) / aaks_res['65k_T30']['P_vir_GPa']
    print(f"  Sensitivity at 65k g/cc: PW92-PZ81={d65_pw-d65_pz:+.2e}, Dirac-PZ81={d65_dx-d65_pz:+.2e}, "
          f"PBE-LDA={aaks_res['65k_0']['dPx_pbe_rel']:+.2e}, T(300..30kK)={d65_T30-d65_T3:+.2e}")
    assert abs(d65_pw - d65_pz) < 2e-5 and abs(aaks_res['65k_0']['dPx_pbe_rel']) < 2e-5 and abs(d65_T30 - d65_T3) < 1e-4

    print("  AvIon Wigner-Seitz core band widths (Ha):")
    for r in avion_res:
        kb = r['key_bands']
        s1 = f"1s:w={kb['1s'][2]:.2f}" if '1s' in kb else ""
        s2s = f"2s:w={kb['2s'][2]:.2f}" if '2s' in kb else ""
        s2p = f"2p:w={kb['2p'][2]:.2f}" if '2p' in kb else ""
        print(f"    rho={r['rho']:8.2f} g/cc (mu={r['mu']:+7.2f}): {s1:12s} {s2s:12s} {s2p:12s}")

    # -------------------------------------------------------------------------
    # BLOCK 4: 3D Periodic All-Electron Bare-Coulomb PW-DFT (bcc & fcc)
    # -------------------------------------------------------------------------
    print("\n[BLOCK 4] 3D Periodic Bare-Coulomb PW-DFT (bcc & fcc, 3D Interstitial ELF/Laplacian)", flush=True)
    # Compute scale-invariant free-gas k-mesh correction for nk=6 bcc & fcc
    free_corr = {}
    for lat in ('bcc', 'fcc'):
        V_u = 1.0
        a_u = (2.0 if lat == 'bcc' else 4.0)**(1.0 / 3.0)
        if lat == 'bcc':
            B_u = (2.0 * np.pi / a_u) * np.array([[0., 1., 1.], [1., 0., 1.], [1., 1., 0.]])
            G1_u = 2.0 * np.pi * np.sqrt(2.0) / a_u
        else:
            B_u = (2.0 * np.pi / a_u) * np.array([[-1., 1., 1.], [1., -1., 1.], [1., 1., -1.]])
            G1_u = 2.0 * np.pi * np.sqrt(3.0) / a_u
        fr = np.fft.fftfreq(16, d=1.0 / 16.0).astype(int)
        m1, m2, m3 = np.meshgrid(fr, fr, fr, indexing='ij')
        Ga = m1[..., None] * B_u[:, 0] + m2[..., None] * B_u[:, 1] + m3[..., None] * B_u[:, 2]
        Gp = Ga[np.sum(Ga**2, axis=-1) <= (3.5 * G1_u)**2]
        kpts_u, wk_u = cubic_ibz_kpoints(6, a_u, lat)
        eigs_u = np.sort(0.5 * np.sum((kpts_u[:, None, :] + Gp[None, :, :])**2, axis=2), axis=1)[:, :15]
        E0_u = 0.3 * Z_NA * (3.0 * np.pi**2 * Z_NA)**(2.0 / 3.0)
        T_u = 1e-4 * E0_u / Z_NA
        def _cnt(m):
            x = (eigs_u - m) / T_u
            f = np.where(x > 60, 0.0, np.where(x < -60, 1.0, 1.0 / (np.exp(np.clip(x, -60, 60)) + 1.0)))
            return 2.0 * float(np.sum(wk_u[:, None] * f))
        mu_u = brentq(lambda m: _cnt(m) - Z_NA, 0.0, float(np.max(eigs_u)))
        x = (eigs_u - mu_u) / T_u
        f = np.where(x > 60, 0.0, np.where(x < -60, 1.0, 1.0 / (np.exp(np.clip(x, -60, 60)) + 1.0)))
        Ek_u = 2.0 * float(np.sum(wk_u[:, None] * f * eigs_u))
        free_corr[lat] = (Ek_u - E0_u) / E0_u
    print(f"  Scale-invariant nk=6 free-gas k-mesh error: bcc={free_corr['bcc']:+.6f}, fcc={free_corr['fcc']:+.6f}")

    pw_jobs = [
        ('bcc_10k',  'bcc',  10000.0, 1.0,   'pz81', 16, 3.5, 6),
        ('bcc_40k',  'bcc',  40000.0, 1.0,   'pz81', 16, 3.5, 6),
        ('bcc_65k',  'bcc',  65000.0, 1.0,   'pz81', 16, 3.5, 6),
        ('bcc_70k',  'bcc',  70000.0, 1.0,   'pz81', 16, 3.5, 6),
        ('bcc_80k',  'bcc',  80000.0, 1.0,   'pz81', 16, 3.5, 6),
        ('bcc_100k', 'bcc', 100000.0, 1.0,   'pz81', 16, 3.5, 6),
        ('fcc_65k',  'fcc',  65000.0, 1.0,   'pz81', 16, 3.5, 6),
        ('bcc_65k_0','bcc',  65000.0, 1.0,   'none', 16, 3.5, 6),
        ('bcc_65k_m','bcc',  65000.0, 0.999, 'pz81', 16, 3.5, 6),
        ('bcc_65k_p','bcc',  65000.0, 1.001, 'pz81', 16, 3.5, 6),
    ]
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        pw_res = {r['tag']: r for r in ex.map(_worker_pw3d, pw_jobs)}

    # Check exact virial vs -dF/dV identity on 3D bcc at 65,000 g/cc
    rm3, r03, rp3 = pw_res['bcc_65k_m'], pw_res['bcc_65k'], pw_res['bcc_65k_p']
    P_dFdV_3d = -(rp3['F_tot'] - rm3['F_tot']) / (rp3['V_cell'] - rm3['V_cell']) * HA_TO_GPA
    vir_diff_3d = (r03['P_vir_GPa'] - P_dFdV_3d) / r03['P_vir_GPa']
    print(f"  3D bcc 65k virial identity: P_vir={r03['P_vir_GPa']/1e3:.6e} vs -dF/dV={P_dFdV_3d/1e3:.6e} TPa (diff={vir_diff_3d:+.2e})")
    assert abs(vir_diff_3d) < 5e-5

    def _kcorr_delta(r):
        V = r['V_cell']
        E0 = 0.3 * Z_NA * (3.0 * np.pi**2 * Z_NA / V)**(2.0 / 3.0)
        P_c = r['P_vir_GPa'] - (free_corr[r['lattice']] * E0) * (2.0 / (3.0 * V)) * HA_TO_GPA
        d_st = (P_c - r['P_TF_GPa']) / P_c
        d_zp = (P_c + r['P_zpe_GPa'] - r['P_TF_GPa']) / (P_c + r['P_zpe_GPa'])
        return P_c, d_st, d_zp

    bcc_rhos, bcc_dst, bcc_dzp = [], [], []
    for tag in ['bcc_10k', 'bcc_40k', 'bcc_65k', 'bcc_70k', 'bcc_80k', 'bcc_100k']:
        r = pw_res[tag]
        assert r['err'] < 1e-7
        Pc, d_st, d_zp = _kcorr_delta(r)
        bcc_rhos.append(r['rho']); bcc_dst.append(d_st); bcc_dzp.append(d_zp)
        print(f"  3D {tag:8s}: P={Pc/1e3:9.4e} TPa, d_st={d_st:+.5f}, d_+ZPE={d_zp:+.5f} | "
              f"n_oct/n={r['n_oct_ratio']:.4f}, n_tet/n={r['n_tet_ratio']:.4f}, "
              f"lap_oct={r['lap_oct']:+.2e}, ELF_oct={r['elf_oct']:.4f}, ELF_max={r['elf_max_nonnuc']:.4f}")
        # Assert complete absence of interstitial electride localization at all rho >= 10,000 g/cc
        assert r['n_oct_ratio'] < 1.0 and r['n_tet_ratio'] < 1.0
        assert r['lap_oct'] > 0.0 and r['lap_tet'] > 0.0
        assert r['elf_oct'] < 0.55 and r['elf_max_nonnuc'] < 0.55

    # Compare bcc vs fcc and pure Hartree at 65,000 g/cc
    _, d_bcc65, _ = _kcorr_delta(pw_res['bcc_65k'])
    _, d_fcc65, _ = _kcorr_delta(pw_res['fcc_65k'])
    _, d_non65, _ = _kcorr_delta(pw_res['bcc_65k_0'])
    print(f"  3D 65k comparison (k-corr): bcc={d_bcc65:+.5f}, fcc={d_fcc65:+.5f} (diff={d_fcc65-d_bcc65:+.5f}), pure Hartree={d_non65:+.5f}")
    assert abs(d_fcc65 - d_bcc65) < 3e-4 and abs(d_non65) < 1e-3

    rho_nr_st = _log_interp_onset(bcc_rhos, bcc_dst, 0.01)
    rho_nr_zp = _log_interp_onset(bcc_rhos, bcc_dzp, 0.01)
    P_nr_st = solve_ft_tf(Z_NA, rho_to_rws(rho_nr_st), 3000.0)['P_el_GPa'] / 1e3 / 1.01
    P_nr_zp = solve_ft_tf(Z_NA, rho_to_rws(rho_nr_zp), 3000.0)['P_el_GPa'] / 1e3 / 1.01
    # Compare against TFD & Kirzhnits TFQ onsets
    rt_grid = np.geomspace(50000, 140000, 12)
    d_tfd_g = [(solve_ft_tfd_T0(Z_NA, rho_to_rws(x))['P_el_GPa'] - solve_ft_tf(Z_NA, rho_to_rws(x), 3000.0)['P_el_GPa']) /
               solve_ft_tfd_T0(Z_NA, rho_to_rws(x))['P_el_GPa'] for x in rt_grid]
    d_tfq_g = [(solve_tfq_T0(Z_NA, rho_to_rws(x))['P_tfq_GPa'] - solve_ft_tf(Z_NA, rho_to_rws(x), 3000.0)['P_el_GPa']) /
               solve_tfq_T0(Z_NA, rho_to_rws(x))['P_tfq_GPa'] for x in rt_grid]
    rho_tfd = _log_interp_onset(rt_grid, d_tfd_g, 0.01)
    rho_tfq = _log_interp_onset(rt_grid, d_tfq_g, 0.01)
    P_tfd_o = solve_ft_tf(Z_NA, rho_to_rws(rho_tfd), 3000.0)['P_el_GPa'] / 1e3 / 1.01
    P_tfq_o = solve_ft_tf(Z_NA, rho_to_rws(rho_tfq), 3000.0)['P_el_GPa'] / 1e3 / 1.01
    print(f"  => 3D bcc NR 1% onset (k-corr static): rho={rho_nr_st:.0f} g/cc, P={P_nr_st:.3e} TPa ({P_nr_st*1e-6:.2f} EPa)")
    print(f"  => 3D bcc NR 1% onset (k-corr + ZPE) : rho={rho_nr_zp:.0f} g/cc, P={P_nr_zp:.3e} TPa ({P_nr_zp*1e-6:.2f} EPa)")
    print(f"  => FT-TFD 1% onset: rho={rho_tfd:.0f} g/cc ({P_tfd_o*1e-6:.2f} EPa) | Kirzhnits TFQ: rho={rho_tfq:.0f} g/cc ({P_tfq_o*1e-6:.2f} EPa)")
    assert 6.5e4 < rho_nr_zp < 7.8e4 and 6.8e4 < rho_nr_st < 8.0e4

    # -------------------------------------------------------------------------
    # BLOCK 5: All-Electron Relativistic 4-Component Dirac AA-KS
    # -------------------------------------------------------------------------
    print("\n[BLOCK 5] Relativistic 4-Component Dirac AA-KS (T = 3000 K)", flush=True)
    dirac_jobs = [
        ('d_6k',     6000.0, 1.0,   'rel_pz81', 220),
        ('d_12k_m', 12000.0, 0.999, 'rel_pz81', 220),
        ('d_12k_0', 12000.0, 1.0,   'rel_pz81', 220),
        ('d_12k_p', 12000.0, 1.001, 'rel_pz81', 220),
        ('d_14k_m', 14000.0, 0.999, 'rel_pz81', 220),
        ('d_14k_0', 14000.0, 1.0,   'rel_pz81', 220),
        ('d_14k_p', 14000.0, 1.001, 'rel_pz81', 220),
        ('d_35k',   35000.0, 1.0,   'rel_pz81', 220),
        ('d_42k_m', 42000.0, 0.999, 'rel_pz81', 220),
        ('d_42k_0', 42000.0, 1.0,   'rel_pz81', 220),
        ('d_42k_p', 42000.0, 1.001, 'rel_pz81', 220),
        ('d_45k_m', 45000.0, 0.999, 'rel_pz81', 220),
        ('d_45k_0', 45000.0, 1.0,   'rel_pz81', 220),
        ('d_45k_p', 45000.0, 1.001, 'rel_pz81', 220),
        ('d_100k', 100000.0, 1.0,   'rel_pz81', 220),
        ('d_1M',  1000000.0, 1.0,   'rel_pz81', 220),
    ]
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        dir_res = {r['tag']: r for r in ex.map(_worker_dirac, dirac_jobs)}

    for tag in ['d_6k', 'd_12k_0', 'd_14k_0', 'd_35k', 'd_42k_0', 'd_45k_0', 'd_100k', 'd_1M']:
        r = dir_res[tag]
        assert r['err'] < 1e-6, f"Dirac {tag} err={r['err']}"
        dnr = (r['P_dirac_GPa'] - r['P_NR_TF_GPa']) / r['P_dirac_GPa']
        drel = (r['P_dirac_GPa'] - r['P_RTF_GPa']) / r['P_dirac_GPa']
        print(f"  Dirac {tag:8s} (rho={r['rho_nom']:9.0f}, xF={r['x_F']:.4f}): P_vir={r['P_dirac_GPa']/1e3:.4e} TPa | "
              f"vs NR-TF={dnr:+.5f} | vs Rel-TF={drel:+.5f}")
        assert abs(dnr) > 0.03, "Physical relativistic Na must never get within 3% of NR-TF!"

    # Thermodynamic -dU/dV for Dirac AA-KS at 12k, 14k (global min vs NR-TF) and 42k, 45k (Rel-TF onset)
    dU_dir = {}
    for rho_n, km, k0, kp in [(12000.0, 'd_12k_m', 'd_12k_0', 'd_12k_p'),
                              (14000.0, 'd_14k_m', 'd_14k_0', 'd_14k_p'),
                              (42000.0, 'd_42k_m', 'd_42k_0', 'd_42k_p'),
                              (45000.0, 'd_45k_m', 'd_45k_0', 'd_45k_p')]:
        rm, r0, rp = dir_res[km], dir_res[k0], dir_res[kp]
        PdU = -(rp['U_Ha'] - rm['U_Ha']) / (rp['V_cell'] - rm['V_cell']) * HA_TO_GPA
        dnr = (PdU - r0['P_NR_TF_GPa']) / PdU
        drel = (PdU - r0['P_RTF_GPa']) / PdU
        dU_dir[rho_n] = (PdU, dnr, drel)
        print(f"  Dirac -dU/dV at rho={rho_n:7.0f}: P={PdU/1e3:.4e} TPa | vs NR-TF={dnr:+.5f} | vs Rel-TF={drel:+.5f}")

    # Relativistic 1% onset vs Rel-TF (both thermodynamic -dU/dV and P_vir)
    rho_rel_dU = _log_interp_onset([42000.0, 45000.0], [dU_dir[42000.0][2], dU_dir[45000.0][2]], 0.01)
    P_rel_dU = solve_rel_tf_T0(Z_NA, rho_to_rws(rho_rel_dU))['P_el_GPa'] / 1e3 / 1.01
    rho_rel_vir = _log_interp_onset(
        [35000.0, 42000.0],
        [(dir_res['d_35k']['P_dirac_GPa'] - dir_res['d_35k']['P_RTF_GPa']) / dir_res['d_35k']['P_dirac_GPa'],
         (dir_res['d_42k_0']['P_dirac_GPa'] - dir_res['d_42k_0']['P_RTF_GPa']) / dir_res['d_42k_0']['P_dirac_GPa']],
        0.01
    )
    P_rel_vir = solve_rel_tf_T0(Z_NA, rho_to_rws(rho_rel_vir))['P_el_GPa'] / 1e3 / 1.01
    print(f"  => Dirac (-dU/dV) vs Rel-TF 1% onset: rho={rho_rel_dU:.0f} g/cc, P={P_rel_dU:.3e} TPa ({P_rel_dU*1e-6:.2f} EPa)")
    print(f"  => Dirac (P_vir)  vs Rel-TF 1% onset: rho={rho_rel_vir:.0f} g/cc, P={P_rel_vir:.3e} TPa ({P_rel_vir*1e-6:.2f} EPa)")
    assert 4.1e4 < rho_rel_dU < 4.6e4 and 3.6e4 < rho_rel_vir < 4.0e4
    assert abs((dir_res['d_1M']['P_dirac_GPa'] - dir_res['d_1M']['P_RTF_GPa']) / dir_res['d_1M']['P_dirac_GPa']) < 0.002

    print(f"\nALL VERIFICATION CHECKS PASSED in {time.time() - t_start:.1f}s!", flush=True)

if __name__ == '__main__':
    main()
