#!/usr/bin/env python3
"""
Self-contained verification script for PC-007189 (PC-7189):
"Does proton superconductivity change type with density inside neutron stars?"

Dependencies: Python 3 stdlib + numpy + scipy ONLY. No network access.
Reproduces all claimed analytical identities, errata checks, 1D planar-wall BVP
solutions, 2D quasiperiodic hexagonal-lattice minimizations, multi-EOS x multi-gap
phase transition tables, sensitivity analyses, and finite-temperature Type-I
extinction thresholds T_I.
"""

import os
# Prevent BLAS thread oversubscription on small-array / ODE / L-BFGS-B workloads
for _env in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
             "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env, "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.integrate import solve_bvp
from scipy.interpolate import interp1d
from scipy.optimize import brentq, minimize
from scipy.special import zeta

T_START = time.time()

# ==============================================================================
# 0. PHYSICAL CONSTANTS & PUBLISHED NUCLEAR INPUTS
# ==============================================================================
HBAR_C = 197.3269804          # MeV fm
ALPHA_EM = 1.0 / 137.035999084
M_U = 931.49410242            # MeV (atomic mass unit, Wood & Graber 2020/2022 convention)
M_E = 0.51099895              # MeV
M_MU = 105.6583755            # MeV
K_B = 8.617333262e-11         # MeV / K
GAMMA_E = 0.5772156649015329  # Euler-Mascheroni constant
C_D1 = np.sqrt(8.0 * np.exp(2.0 * GAMMA_E) / (7.0 * zeta(3)))          # 1.736661: Delta(T)/[Delta(0)sqrt(1-tau)] as tau->1
C_XI_GL = np.sqrt(7.0 * zeta(3) / 48.0) / (np.exp(GAMMA_E) / np.pi)    # 0.738515: xi_GL(0)/xi_0
C_GORKOV = (1.0 / np.sqrt(2.0)) / C_XI_GL                               # 0.957471: Gor'kov kappa_GL(T->Tc)/kappa_eff(0)
C_PIPPARD = C_D1 / np.sqrt(2.0)                                         # 1.228005: Pippard kappa_P(T->Tc)/kappa_0

# Skyrme EOS parameterizations:
#   6 models from Wood, Graber & Newton (2020) arXiv:2011.02873 Table I
#   + BSk24 from Goriely et al. (2013) / Allard & Chamel (2022) arXiv:2203.08778 Table 1
SKYRME_MODELS = {
    'LNS':      dict(t0=-2484.97, t1=266.74,  t2=-337.14, t3=14588.20, t4_d=0.0,    t4=0.0,    t5=0.0,
                     x0=0.0623,   x1=0.6585,  x2=-0.9538, x3=-0.0341,  x4_d=0.0,    x4=0.0,    x5=0.0,
                     alpha=1/6,   alpha2=0.0, beta=0.0,   gamma=0.0,   n0=0.1746),
    'NRAPR':    dict(t0=-2719.70, t1=417.64,  t2=-66.69,  t3=15042.00, t4_d=0.0,    t4=0.0,    t5=0.0,
                     x0=0.1615,   x1=-0.0480, x2=0.0272,  x3=0.1361,   x4_d=0.0,    x4=0.0,    x5=0.0,
                     alpha=0.1442,alpha2=0.0, beta=0.0,   gamma=0.0,   n0=0.1606),
    'Skchi450': dict(t0=-1803.29, t1=301.82,  t2=-273.28, t3=12783.86, t4_d=564.10, t4=0.0,    t5=0.0,
                     x0=0.4430,   x1=-0.3622, x2=-0.4105, x3=0.6545,   x4_d=-11.3160,x4=0.0,   x5=0.0,
                     alpha=1/3,   alpha2=1.0, beta=0.0,   gamma=0.0,   n0=0.1561),
    'SLy4':     dict(t0=-2488.91, t1=486.82,  t2=-546.39, t3=13777.00, t4_d=0.0,    t4=0.0,    t5=0.0,
                     x0=0.8340,   x1=-0.3440, x2=-1.0000, x3=1.3540,   x4_d=0.0,    x4=0.0,    x5=0.0,
                     alpha=1/6,   alpha2=0.0, beta=0.0,   gamma=0.0,   n0=0.1595),
    'SQMC700':  dict(t0=-2429.10, t1=370.97,  t2=-96.69,  t3=13773.43, t4_d=0.0,    t4=0.0,    t5=0.0,
                     x0=0.1000,   x1=0.0000,  x2=0.0000,  x3=0.0000,   x4_d=0.0,    x4=0.0,    x5=0.0,
                     alpha=1/6,   alpha2=0.0, beta=0.0,   gamma=0.0,   n0=0.171),
    'Ska35s20': dict(t0=-1768.80, t1=263.90,  t2=-158.30, t3=12904.80, t4_d=0.0,    t4=0.0,    t5=0.0,
                     x0=0.1300,   x1=-0.8000, x2=0.0000,  x3=0.0100,   x4_d=0.0,    x4=0.0,    x5=0.0,
                     alpha=0.35,  alpha2=0.0, beta=0.0,   gamma=0.0,   n0=0.158),
    'BSk24':    dict(t0=-3970.29, t1=395.766, t2=1e-5,    t3=22648.6,  t4_d=0.0,    t4=-100.0, t5=-150.0,
                     x0=0.894371, x1=0.0563535, x2=-0.138961e9, x3=1.05119, x4_d=0.0, x4=2.0,  x5=-11.0,
                     alpha=1/12,  alpha2=0.0, beta=1/2,   gamma=1/12,  n0=0.1578),
}

WG2020_TABLE_II = {
    'LNS':      (44.552, 310.013,  45.546),
    'NRAPR':    (85.007, 322.613, 218.840),
    'Skchi450': ( 7.493, 239.668, 205.570),
    'SLy4':     (32.473, 370.614, 327.143),
    'SQMC700':  (68.570, 302.400, 185.485),
    'Ska35s20': ( 0.010, 158.330, 237.510),
}

def ho_gap(k, D0, k1, k2, k3, k4):
    if k <= k1 or k >= k3:
        return 0.0
    return D0 * ((k - k1)**2 / ((k - k1)**2 + k2)) * ((k - k3)**2 / ((k - k3)**2 + k4))

HO_PROTON_GAPS = {
    'CCDK': lambda k: ho_gap(k, 102.0, 0.0,  9.0,  1.30, 1.50),
    'BCLL': lambda k: ho_gap(k, 1.69,  0.05, 0.07, 1.05, 0.16),
    'BS':   lambda k: ho_gap(k, 17.0,  0.0,  2.9,  0.80, 0.08),
}

def gap_TToa_n(kfn):
    return ho_gap(kfn, 2.1, 1.1, 0.6, 3.2, 2.4)

LIM_HOLT_GAPS = {
    'ek1_n3lo414': (0.380, 0.000, 0.748, 2.998, 2.432),
    'ek1_n3lo450': (0.336, 0.000, 0.663, 3.116, 2.319),
    'ek1_n3lo500': (0.317, 0.004, 0.672, 3.041, 2.325),
    'ek1_n2lo450': (0.287, 0.000, 0.682, 3.058, 2.713),
    'ek1_n2lo500': (0.251, 0.000, 0.658, 3.054, 2.723),
    'ek2_n3lo414': (0.827, 0.002, 0.828, 2.769, 2.434),
    'ek2_n3lo450': (0.571, 0.000, 0.689, 2.965, 2.275),
    'ek2_n3lo500': (0.501, 0.000, 0.860, 3.507, 4.003),
    'ek2_n2lo450': (0.649, 0.000, 0.726, 3.019, 2.672),
    'ek2_n2lo500': (0.562, 0.000, 0.722, 3.159, 2.914),
}

def gap_LimHolt_p(kfp, name):
    Dm, k1, k2, al, bt = LIM_HOLT_GAPS[name]
    if kfp <= k1 or kfp >= k2:
        return 0.0
    norm = (1.0 / (al**al * bt**bt)) * ((al + bt) / (k2 - k1))**(al + bt)
    return Dm * norm * (kfp - k1)**al * (k2 - kfp)**bt

# ==============================================================================
# 1. SKYRME EOS, BETA-EQUILIBRIUM SPLINE CACHE & ANALYTICAL BOUNDARIES
# ==============================================================================
def skyrme_C_coeffs(model, nb):
    p = SKYRME_MODELS[model]
    t1, t2, x1, x2 = p['t1'], p['t2'], p['x1'], p['x2']
    t4, t5, x4, x5 = p['t4'], p['t5'], p['x4'], p['x5']
    t1_e = t1 + (t4 * nb**p['beta'] if t4 != 0 else 0.0)
    t2_e = t2 + (t5 * nb**p['gamma'] if t5 != 0 else 0.0)
    t1x1_e = t1 * x1 + (t4 * x4 * nb**p['beta'] if t4 != 0 else 0.0)
    t2x2_e = t2 * x2 + (t5 * x5 * nb**p['gamma'] if t5 != 0 else 0.0)
    C0t = (3.0/16.0) * t1_e + 0.25 * (1.25 * t2_e + t2x2_e)
    C1t = -0.125 * (0.5 * t1_e + t1x1_e) + 0.125 * (0.5 * t2_e + t2x2_e)
    C0dr = -(9.0/64.0) * t1_e + (1.0/16.0) * (1.25 * t2_e + t2x2_e)
    C1dr = (3.0/32.0) * (0.5 * t1_e + t1x1_e) + (1.0/32.0) * (0.5 * t2_e + t2x2_e)
    return C0t, C1t, C0dr, C1dr

def skyrme_eff_masses(model, nb, xp, m_nucleon=M_U):
    nn, np_ = (1.0 - xp) * nb, xp * nb
    C0t, C1t, _, _ = skyrme_C_coeffs(model, nb)
    B_n = HBAR_C**2 / (2.0 * m_nucleon) + (C0t + C1t) * nn + (C0t - C1t) * np_
    B_p = HBAR_C**2 / (2.0 * m_nucleon) + (C0t + C1t) * np_ + (C0t - C1t) * nn
    return HBAR_C**2 / (2.0 * B_n), HBAR_C**2 / (2.0 * B_p)

def skyrme_chempots(model, nb, xp, m_nucleon=M_U):
    p = SKYRME_MODELS[model]
    nn, np_ = (1.0 - xp) * nb, xp * nb
    kfn = (3.0 * np.pi**2 * nn)**(1.0 / 3.0)
    kfp = (3.0 * np.pi**2 * np_)**(1.0 / 3.0)
    taun, taup = 0.6 * kfn**2 * nn, 0.6 * kfp**2 * np_
    tau = taun + taup
    C0t, C1t, _, _ = skyrme_C_coeffs(model, nb)
    B_n = HBAR_C**2 / (2.0 * m_nucleon) + (C0t + C1t) * nn + (C0t - C1t) * np_
    B_p = HBAR_C**2 / (2.0 * m_nucleon) + (C0t + C1t) * np_ + (C0t - C1t) * nn
    mn_eff = HBAR_C**2 / (2.0 * B_n)
    mp_eff = HBAR_C**2 / (2.0 * B_p)

    t0, x0, t1, x1, t2, x2 = p['t0'], p['x0'], p['t1'], p['x1'], p['t2'], p['x2']
    t3, x3, al = p['t3'], p['x3'], p['alpha']
    t4d, x4d, al2 = p['t4_d'], p['x4_d'], p['alpha2']
    t4, x4, bt, t5, x5, gm = p['t4'], p['x4'], p['beta'], p['t5'], p['x5'], p['gamma']

    def U_q(nq, tauq):
        U = t0 * ((1.0 + 0.5*x0)*nb - (0.5 + x0)*nq)
        U += 0.25 * (t1*(1.0 + 0.5*x1)*tau - t1*(0.5 + x1)*tauq)
        U += 0.25 * ((t2 + 0.5*t2*x2)*tau + (0.5*t2 + t2*x2)*tauq)
        U += (t3 / 12.0) * nb**(al - 1.0) * (
            (1.0 + 0.5*x3)*(2.0 + al)*nb**2 - (0.5 + x3)*(2.0*nb*nq + al*(nn**2 + np_**2))
        )
        if t4d != 0.0:
            U += (t4d / 12.0) * nb**(al2 - 1.0) * (
                (1.0 + 0.5*x4d)*(2.0 + al2)*nb**2 - (0.5 + x4d)*(2.0*nb*nq + al2*(nn**2 + np_**2))
            )
        if t4 != 0.0:
            U += 0.25 * t4 * nb**(bt - 1.0) * (
                (1.0 + 0.5*x4)*(1.0 + bt)*nb*tau - (0.5 + x4)*(nb*tauq + bt*(nn*taun + np_*taup))
            )
        if t5 != 0.0:
            U += 0.25 * t5 * nb**(gm - 1.0) * (
                (1.0 + 0.5*x5)*(1.0 + gm)*nb*tau + (0.5 + x5)*(nb*tauq + gm*(nn*taun + np_*taup))
            )
        return U

    mun = B_n * kfn**2 + U_q(nn, taun) + m_nucleon
    mup = B_p * kfp**2 + U_q(np_, taup) + m_nucleon
    return mun, mup, mn_eff, mp_eff

def beta_eq_xp_exact(model, nb):
    def res(xp):
        mun, mup, _, _ = skyrme_chempots(model, nb, xp)
        mu_e = mun - mup
        if mu_e <= M_E:
            return -xp * nb
        ne = (np.sqrt(mu_e**2 - M_E**2) / HBAR_C)**3 / (3.0 * np.pi**2)
        nmu = (np.sqrt(mu_e**2 - M_MU**2) / HBAR_C)**3 / (3.0 * np.pi**2) if mu_e > M_MU else 0.0
        return ne + nmu - xp * nb
    return brentq(res, 1e-5, 0.45, xtol=1e-12)

# Precomputed per-EOS cubic spline cache (113 pts -> ~1e-10 error across muon onset)
XP_SPLINES = {}
_NB_SPL = np.linspace(0.06, 0.62, 113)
def _compute_xp_grid(model):
    return model, [beta_eq_xp_exact(model, x) for x in _NB_SPL]

def get_xp_spline(model):
    if model not in XP_SPLINES:
        XP_SPLINES[model] = interp1d(_NB_SPL, [beta_eq_xp_exact(model, x) for x in _NB_SPL], kind='cubic')
    return XP_SPLINES[model]

_HEX_CACHE = {}
def _hex_q_w(Nmax):
    if Nmax not in _HEX_CACHE:
        c = 2.0 * np.pi / np.sqrt(3.0)
        ms = np.arange(-Nmax, Nmax + 1)
        M, N = np.meshgrid(ms, ms, indexing='ij')
        q = (c * (M*M + M*N + N*N)).ravel()
        w = np.exp(-q)
        _HEX_CACHE[Nmax] = (q, w, float(np.sum(w)))
    return _HEX_CACHE[Nmax]

def analytical_boundaries(R, eps, alpha, h1, h2, h3, Nmax=8, include_2pi=True):
    Delta_a = 1.0 - alpha**2 / (eps * R**2)
    assert Delta_a > 0 and 1.0 + alpha / R**2 > 0
    Hc2 = Delta_a / (1.0 + (h1 / eps) * (1.0 + alpha / R**2))
    k_HcHc2 = np.sqrt(Delta_a / 2.0) / Hc2

    a11, a12 = 1.0 + h1/eps + h3, h2/eps
    a21, a22 = h2, 1.0 + h1 + h3/eps
    detB = R**2 - alpha**2 / eps
    m11 = (R**2 * a11 - (alpha/eps) * a21) / detB
    m12 = (R**2 * a12 - (alpha/eps) * a22) / detB
    m21 = (-alpha * a11 + a21) / detB
    m22 = (-alpha * a12 + a22) / detB
    tr, det = m11 + m22, m11 * m22 - m12 * m21
    disc = tr*tr - 4.0*det
    if disc >= 0.0 and tr > 0.0 and det > 0.0:
        sdisc = np.sqrt(disc)
        xi_m, xi_p = np.sqrt(0.5*(tr - sdisc)), np.sqrt(0.5*(tr + sdisc))
        k_lower = (xi_p / np.sqrt(2.0)) * np.sqrt(1.0 + h1 / eps)
    else:
        xi_m, xi_p, k_lower = np.nan, np.nan, np.nan

    q, w, beta = _hex_q_w(Nmax)
    num = ((h2 - h1) * q + h1 + alpha / Hc2)**2
    den = (1.0 / (R**2 + alpha) + h3 / (eps * R**2)) * q + 1.0 / Hc2
    rhs = float(np.sum(w * (num / den)))
    lhs_needed = (2.0 * rhs) / (beta * eps * R**2) if include_2pi else rhs / (np.pi * beta * eps * R**2)
    term = (2.0 / Hc2 + h3) - lhs_needed
    k_upper = np.sqrt(Delta_a**2 / (Hc2**3 * term)) if term > 0 else np.inf
    return dict(Hc2=Hc2, k_HcHc2=k_HcHc2, k_upper=k_upper, k_lower=k_lower, xi_m=xi_m, xi_p=xi_p, beta=beta)

# ==============================================================================
# 2. EXACT 1D PLANAR WALL BVP SOLVERS (WARM-STARTED WOOD-GRABER & KOBYAKOV 2020)
# ==============================================================================
def solve_wall_wg(kappa, R, eps, alpha, h1, h2, h3, L=42.0, npts=201, tol=1e-8, prev_sol=None):
    Delta_a = 1.0 - alpha**2 / (eps * R**2)
    Hc = np.sqrt(Delta_a / 2.0) / kappa
    gN = np.sqrt(1.0 + alpha / R**2)

    def ode(x, y):
        f, fp, g, gp, A, Ap = y
        M11 = 2.0 * (1.0 + (h1/eps)*g**2 + h3*f**2)
        M22 = 2.0 * (1.0/eps + (h1/eps)*f**2 + (h3/eps**2)*g**2)
        M12 = (2.0 * h2 / eps) * f * g
        RHS_f = (2.0*f*(f**2 - 1.0) + (2.0*alpha/eps)*f*(g**2 - 1.0) + 2.0*f*(1.0 + (h1/eps)*g**2)*A**2
                 - 2.0*h3*f*fp**2 - (4.0*h1/eps)*g*fp*gp + ((2.0*h1 - 2.0*h2)/eps)*f*gp**2)
        RHS_g = ((2.0*R**2/eps)*g*(g**2 - 1.0) + (2.0*alpha/eps)*g*(f**2 - 1.0) + (2.0*h1/eps)*f**2*g*A**2
                 - (2.0*h3/eps**2)*g*gp**2 - (4.0*h1/eps)*f*fp*gp + ((2.0*h1 - 2.0*h2)/eps)*g*fp**2)
        det = M11 * M22 - M12**2
        return np.vstack([fp, (M22*RHS_f - M12*RHS_g)/det, gp, (-M12*RHS_f + M11*RHS_g)/det, Ap,
                          (1.0/kappa**2)*f**2*(1.0 + (h1/eps)*g**2)*A])

    def ode_f(s, Y, p): return np.vstack([ode(s, Y[:6]), -ode(-s, Y[6:])])
    def bc_f(Ya, Yb, p):
        return np.concatenate([Ya[:6]-Ya[6:], [Ya[0]-0.5, Yb[0]-1.0, Yb[2]-1.0, Yb[4], Yb[6], Yb[8]-gN, Yb[11]-p[0]]])

    if prev_sol is not None:
        s, Y0 = prev_sol.x, prev_sol.y
    else:
        s = np.linspace(0, L, npts)
        w = 2.0
        fR = 0.5*(1+np.tanh(s/w)); fpR = 0.5/w/np.cosh(s/w)**2
        fL = 0.5*(1+np.tanh(-s/w)); fpL = 0.5/w/np.cosh(-s/w)**2
        gR = 1+(gN-1)*(1-fR); gpR = -(gN-1)*fpR
        gL = 1+(gN-1)*(1-fL); gpL = -(gN-1)*fpL
        lam = kappa / np.sqrt(1 + h1/eps)
        Y0 = np.vstack([fR, fpR, gR, gpR, -Hc*lam*np.exp(-s/lam), Hc*np.exp(-s/lam),
                        fL, fpL, gL, gpL, Hc*(-s-lam), np.full_like(s, Hc)])
    sol = solve_bvp(ode_f, bc_f, s, Y0, p=[Hc], tol=tol, max_nodes=6000)
    if not sol.success and prev_sol is not None:
        return solve_wall_wg(kappa, R, eps, alpha, h1, h2, h3, L=L, npts=npts, tol=tol, prev_sol=None)
    assert sol.success, sol.message

    def integ(y):
        f, fp, g, gp, A, Ap = y
        return (0.5*(f**2-1)**2 + (R**2/(2*eps))*(g**2-1)**2 + (alpha/eps)*(f**2-1)*(g**2-1)
                + (1+(h1/eps)*g**2+h3*f**2)*fp**2 + (1/eps+(h1/eps)*f**2+(h3/eps**2)*g**2)*gp**2
                + (2*h2/eps)*f*g*fp*gp + f**2*(1+(h1/eps)*g**2)*A**2 + kappa**2*Ap**2 - 2*kappa**2*Hc*Ap)
    sig = np.trapezoid(integ(sol.y[:6]) + integ(sol.y[6:]), sol.x)
    return sig, sol.p[0] - Hc, sol

def find_k_sig0_wg(R, eps, alpha, h1, h2, h3, k_guess):
    cache = {'sol': None}
    def eval_sig(k):
        sg, _, sl = solve_wall_wg(k, R, eps, alpha, h1, h2, h3, npts=151, tol=1e-7, prev_sol=cache['sol'])
        cache['sol'] = sl
        return sg
    f0 = eval_sig(k_guess)
    if abs(f0) < 1e-7:
        return k_guess
    if f0 > 0:
        k_lo, k_hi = k_guess, k_guess * 1.15
        while eval_sig(k_hi) > 0:
            k_lo, k_hi = k_hi, k_hi * 1.35
    else:
        k_hi, k_lo = k_guess, k_guess * 0.85
        while eval_sig(k_lo) < 0:
            k_hi, k_lo = k_lo, k_lo * 0.75
    return brentq(eval_sig, k_lo, k_hi, xtol=1e-6)

def solve_wall_kobyakov2020(kappa, eta, theta, gamma, L=42.0, npts=301, tol=1e-10, prev_sol=None):
    theta1 = (1.0 + eta * theta) / (eta + theta)
    psi_n_norm = np.sqrt(1.0 + eta * theta)
    c1 = (1.0 - theta**2) / (1.0 + theta / eta)
    c2 = 1.0 / (1.0 + theta / eta)
    c3 = (eta**2 / 2.0) * (1.0 - theta**2) / (eta + theta)
    def ode(x, y):
        p, dp, n, dn, A, dA = y
        d2p = (0.5 * kappa**2 * c1 * A**2 * (1.0 - gamma * n**2)
               - kappa**2 * c2 * (1.0 - p**2 + (1.0 - n**2) * theta / eta)) * p
        d2n = -kappa**2 * (theta1 - (n**2 + p**2 * eta * theta) / (eta + theta)
                           + c3 * gamma * p**2 * A**2) * n
        d2A = p**2 * (1.0 - gamma * n**2) * A
        return np.vstack([dp, d2p, dn, d2n, dA, d2A])
    def ode_f(s, Y, par): return np.vstack([ode(s, Y[:6]), -ode(-s, Y[6:])])
    def bc_f(Ya, Yb, par):
        return np.concatenate([Ya[:6]-Ya[6:], [Ya[0]-0.5, Yb[0]-1.0, Yb[2]-1.0, Yb[4], Yb[6], Yb[8]-psi_n_norm, Yb[11]-par[0]]])
    if prev_sol is not None:
        s, Y0 = prev_sol.x, prev_sol.y
    else:
        s = np.linspace(0, L, npts)
        w = 2.0 / max(kappa, 0.3)
        pR = 0.5*(1+np.tanh(s/w)); dpR = 0.5/w/np.cosh(s/w)**2
        pL = 0.5*(1+np.tanh(-s/w)); dpL = 0.5/w/np.cosh(-s/w)**2
        nR = 1+(psi_n_norm-1)*(1-pR); dnR = -(psi_n_norm-1)*dpR
        nL = 1+(psi_n_norm-1)*(1-pL); dnL = -(psi_n_norm-1)*dpL
        lam = 1.0 / np.sqrt(1.0 - gamma)
        Y0 = np.vstack([pR, dpR, nR, dnR, -lam*np.exp(-s/lam), np.exp(-s/lam),
                        pL, dpL, nL, dnL, -s-lam, np.ones_like(s)])
    sol = solve_bvp(ode_f, bc_f, s, Y0, p=[1.0], tol=tol, max_nodes=8000)
    assert sol.success, sol.message
    def integ(y):
        p, dp, n, dn, A, dA = y
        t1 = p**4 + (1.0/eta**2)*((1+eta*theta)**2 + n**4 + 2*eta*theta*p**2*n**2 - 2*(1+eta*theta)*n**2)
        t2 = (2.0/kappa**2)*(1+theta/eta)*(dp**2 + dn**2/eta - kappa**2*p**2)
        t3 = (1-theta**2)*((1-gamma*n**2)*p**2*A**2 + (1-dA)**2)
        return (t1 + t2 + t3) / (1 - theta**2)
    return np.trapezoid(integ(sol.y[:6]) + integ(sol.y[6:]), sol.x), sol.p[0] - 1.0, sol

# ==============================================================================
# 3. FAST SCALE-FREE GAUGE-INVARIANT 2D QPBC SOLVER (DERRICK-VIRIAL ELIMINATION)
# ==============================================================================
class TwoComponentGL2D:
    """
    Exact discrete gauge-invariant (Peierls-substitution, Landau-gauge QPBC) solver
    in scale-free unit-cell coordinates (u, v) in [0, 1]^2 using precomputed flat
    neighbor indices and C^1 clipped Derrick-virial elimination of cell area a:
      F(psi_p, psi_n, A_link; a) = a * E_pot + E_kin + (kappa^2 / a) * E_B2,
      a_eff = clip(kappa * sqrt(E_B2 / E_pot), a_lo, a_hi).
    """
    def __init__(self, Nx, Ny, N=2, aspect=np.sqrt(3.0)):
        self.Nx, self.Ny, self.N = Nx, Ny, N
        self.n = Nx * Ny
        self.aspect = aspect
        self.wx = Nx / (N * Ny * aspect)
        self.wy = (Ny * aspect) / (N * Nx)
        self.w_pot = 1.0 / (Nx * Ny)
        self.wB = (Nx * Ny) / (N * N)
        self.Phi0 = 2.0 * np.pi * N / (Nx * Ny)

        ii, jj = np.meshgrid(np.arange(Nx), np.arange(Ny), indexing='ij')
        self.ixp = (((ii + 1) % Nx) * Ny + jj).ravel()
        self.ixm = (((ii - 1) % Nx) * Ny + jj).ravel()
        self.iyp = (ii * Ny + ((jj + 1) % Ny)).ravel()
        self.iym = (ii * Ny + ((jj - 1) % Ny)).ravel()

        tw = np.exp(1j * 2.0 * np.pi * N * (np.arange(Ny) / Ny))
        tw_xp = np.ones((Nx, Ny), dtype=complex); tw_xp[-1, :] = tw
        tw_xm = np.ones((Nx, Ny), dtype=complex); tw_xm[0, :] = np.conj(tw)
        self.tw_xp, self.tw_xm = tw_xp.ravel(), tw_xm.ravel()
        self.Ay0_hy = (2.0 * np.pi * N * (ii / Nx) / Ny).ravel()
        self.u = (ii / Nx).ravel()
        self.v = (jj / Ny).ravel()

    def init_hex(self):
        N, u, v = self.N, self.u, self.v
        c = np.pi * N * self.aspect
        phi0 = np.zeros(self.n, dtype=complex)
        phi1 = np.zeros(self.n, dtype=complex)
        for m in range(-4, 5):
            phi0 += np.exp(1j * 2*np.pi*(2*m) * v) * np.exp(-c * (u - m)**2)
            phi1 += np.exp(1j * 2*np.pi*(2*m+1) * v) * np.exp(-c * (u - (m + 0.5))**2)
        psip = 0.9 * (phi0 + 1j * phi1) / np.max(np.abs(phi0 + 1j * phi1))
        z = np.zeros(6 * self.n)
        z[0:self.n] = psip.real
        z[self.n:2*self.n] = psip.imag
        z[2*self.n:3*self.n] = 1.0
        return z

    def components_and_grads(self, z, R, eps, alpha, h1, h2, h3):
        n = self.n
        psip = z[0:n] + 1j * z[n:2*n]
        psin = z[2*n:3*n] + 1j * z[3*n:4*n]
        lx, ly = z[4*n:5*n], z[5*n:6*n]
        ixp, ixm, iyp, iym = self.ixp, self.ixm, self.iyp, self.iym
        wx, wy = self.wx, self.wy

        up = psip.real**2 + psip.imag**2
        un = psin.real**2 + psin.imag**2
        dm_p, dm_n = up - 1.0, un - 1.0

        E_pot = self.w_pot * np.sum(0.5*dm_p**2 + (R**2/(2.0*eps))*dm_n**2 + (alpha/eps)*dm_p*dm_n)
        gp_p = (2.0 * self.w_pot) * (dm_p + (alpha/eps)*dm_n) * psip
        gp_n = (2.0 * self.w_pot) * ((R**2/eps)*dm_n + (alpha/eps)*dm_p) * psin

        Ux = np.exp(-1j * lx)
        Uy = np.exp(-1j * (self.Ay0_hy + ly))

        psip_xp, psip_yp = psip[ixp] * self.tw_xp, psip[iyp]
        Dx_p, Dy_p = Ux * psip_xp - psip, Uy * psip_yp - psip
        E_kin = wx * np.sum(Dx_p.real**2 + Dx_p.imag**2) + wy * np.sum(Dy_p.real**2 + Dy_p.imag**2)
        cUxDxp, cUyDyp = np.conj(Ux) * Dx_p, np.conj(Uy) * Dy_p
        gk_p = 2.0 * (wx * (cUxDxp[ixm] * self.tw_xm - Dx_p) + wy * (cUyDyp[iym] - Dy_p))
        gk_lx = (2.0 * wx) * np.imag(np.conj(Dx_p) * Ux * psip_xp)
        gk_ly = (2.0 * wy) * np.imag(np.conj(Dy_p) * Uy * psip_yp)

        dx_n, dy_n = psin[ixp] - psin, psin[iyp] - psin
        E_kin += (1.0/eps) * (wx * np.sum(dx_n.real**2 + dx_n.imag**2) + wy * np.sum(dy_n.real**2 + dy_n.imag**2))
        gk_n = (2.0/eps) * (wx * (dx_n[ixm] - dx_n) + wy * (dy_n[iym] - dy_n))

        if h1 != 0.0:
            phi = np.conj(psin) * psip
            phi_xp, phi_yp = phi[ixp] * self.tw_xp, phi[iyp]
            Dx_phi, Dy_phi = Ux * phi_xp - phi, Uy * phi_yp - phi
            E_kin += (h1/eps) * (wx * np.sum(Dx_phi.real**2 + Dx_phi.imag**2) + wy * np.sum(Dy_phi.real**2 + Dy_phi.imag**2))
            cUxD, cUyD = np.conj(Ux) * Dx_phi, np.conj(Uy) * Dy_phi
            g_phi = (2.0*h1/eps) * (wx * (cUxD[ixm] * self.tw_xm - Dx_phi) + wy * (cUyD[iym] - Dy_phi))
            gk_p += g_phi * psin
            gk_n += np.conj(g_phi) * psip
            gk_lx += (2.0*h1/eps * wx) * np.imag(np.conj(Dx_phi) * Ux * phi_xp)
            gk_ly += (2.0*h1/eps * wy) * np.imag(np.conj(Dy_phi) * Uy * phi_yp)

        c12, c11, c22 = (h2 - h1)/(2.0*eps), h3/4.0, h3/(4.0*eps**2)
        if c12 != 0.0 or c11 != 0.0:
            dup_x, dup_y = up[ixp] - up, up[iyp] - up
            dun_x, dun_y = un[ixp] - un, un[iyp] - un
            E_kin += (wx * np.sum(c12*dup_x*dun_x + c11*dup_x**2 + c22*dun_x**2)
                      + wy * np.sum(c12*dup_y*dun_y + c11*dup_y**2 + c22*dun_y**2))
            qxp, qyp = wx*(c12*dun_x + 2*c11*dup_x), wy*(c12*dun_y + 2*c11*dup_y)
            qxn, qyn = wx*(c12*dup_x + 2*c22*dun_x), wy*(c12*dup_y + 2*c22*dun_y)
            gk_p += 2.0 * ((qxp[ixm] - qxp) + (qyp[iym] - qyp)) * psip
            gk_n += 2.0 * ((qxn[ixm] - qxn) + (qyn[iym] - qyn)) * psin

        Phi = self.Phi0 + (ly[ixp] - ly) - (lx[iyp] - lx)
        E_B2 = self.wB * np.sum(Phi**2)
        gB_ly = (2.0 * self.wB) * (Phi[ixm] - Phi)
        gB_lx = (2.0 * self.wB) * (Phi - Phi[iym])
        return E_pot, E_kin, E_B2, gp_p, gp_n, gk_p, gk_n, gk_lx, gk_ly, gB_lx, gB_ly

    def energy_and_grad_fixed_a(self, z, a, kappa, R, eps, alpha, h1, h2, h3):
        n = self.n
        E_pot, E_kin, E_B2, gp_p, gp_n, gk_p, gk_n, gk_lx, gk_ly, gB_lx, gB_ly = self.components_and_grads(z, R, eps, alpha, h1, h2, h3)
        c_mag = (kappa**2) / a
        val = a * E_pot + E_kin + c_mag * E_B2
        g = np.empty(6 * n)
        gp, gn = gk_p + a * gp_p, gk_n + a * gp_n
        g[0:n] = gp.real; g[n:2*n] = gp.imag
        g[2*n:3*n] = gn.real; g[3*n:4*n] = gn.imag
        g[4*n:5*n] = gk_lx + c_mag * gB_lx
        g[5*n:6*n] = gk_ly + c_mag * gB_ly
        return val, g

    def solve_fixed_a(self, a, kappa, R, eps, alpha, h1, h2, h3, z0=None, gtol=1e-6, maxiter=300):
        if z0 is None:
            z0 = self.init_hex()
        return minimize(self.energy_and_grad_fixed_a, z0, args=(a, kappa, R, eps, alpha, h1, h2, h3),
                        method='L-BFGS-B', jac=True,
                        options={'gtol': gtol, 'ftol': 1e-13, 'maxiter': maxiter, 'maxcor': 20})

    def solve_min_a(self, kappa, R, eps, alpha, h1, h2, h3, a_lo, a_hi, z0=None, gtol=2e-6, maxiter=280):
        n = self.n
        if z0 is None:
            z0 = self.init_hex()
        def fg(z):
            E_pot, E_kin, E_B2, gp_p, gp_n, gk_p, gk_n, gk_lx, gk_ly, gB_lx, gB_ly = self.components_and_grads(z, R, eps, alpha, h1, h2, h3)
            a_eff = a_hi if E_pot <= 1e-12 else min(max(kappa * np.sqrt(E_B2 / E_pot), a_lo), a_hi)
            c_mag = (kappa**2) / a_eff
            val = a_eff * E_pot + E_kin + c_mag * E_B2
            g = np.empty(6 * n)
            gp, gn = gk_p + a_eff * gp_p, gk_n + a_eff * gp_n
            g[0:n] = gp.real; g[n:2*n] = gp.imag
            g[2*n:3*n] = gn.real; g[3*n:4*n] = gn.imag
            g[4*n:5*n] = gk_lx + c_mag * gB_lx
            g[5*n:6*n] = gk_ly + c_mag * gB_ly
            return val, g
        res = minimize(fg, z0, method='L-BFGS-B', jac=True,
                       options={'gtol': gtol, 'ftol': 1e-12, 'maxiter': maxiter, 'maxcor': 18})
        E_pot, _, E_B2, *_ = self.components_and_grads(res.x, R, eps, alpha, h1, h2, h3)
        a_eff = a_hi if E_pot <= 1e-12 else min(max(kappa * np.sqrt(E_B2 / E_pot), a_lo), a_hi)
        return res, a_eff

def find_k_2d(R, eps, alpha, h1, h2, h3, an, Nx=24, Ny=14):
    """
    Exact 2D triple point kappa_I/1.5^(2D) via C^1 clipped Derrick-virial
    elimination of cell area a + safeguarded secant over kappa, always
    warm-starting from the stable hexagonal Type-1.5 lattice z_hi (never from
    the collapsed Type-I side!).
    """
    solver = TwoComponentGL2D(Nx=Nx, Ny=Ny, N=2)
    Delta_a = 1.0 - alpha**2 / (eps * R**2)
    S0 = np.pi * np.sqrt(2.0 * Delta_a)
    k_HcHc2 = an['k_HcHc2']
    a_c2 = 2.0 * np.pi / an['Hc2']
    a_lo, a_hi = 1.10 * a_c2, 5.1 * a_c2

    # 1. Start at k = k_HcHc2 from clean hexagonal LLL state (fixed a=1.7*a_c2 for 20 iters to lock 1-quantum vortices)
    z_hex = solver.solve_fixed_a(1.7 * a_c2, k_HcHc2, R, eps, alpha, h1, h2, h3, maxiter=25).x
    res0, a0 = solver.solve_min_a(k_HcHc2, R, eps, alpha, h1, h2, h3, a_lo, a_hi, z0=z_hex)
    d_hi = res0.fun - 2.0 * k_HcHc2 * S0
    psip0 = res0.x[0:solver.n] + 1j * res0.x[solver.n:2*solver.n]
    # 2. If not below normal state, probe larger-a separated-vortex basin
    if d_hi >= -5e-4 or np.max(np.abs(psip0)) < 0.08:
        z_sep = solver.solve_fixed_a(3.5 * a_c2, k_HcHc2, R, eps, alpha, h1, h2, h3, maxiter=30).x
        res0b, a0b = solver.solve_min_a(k_HcHc2, R, eps, alpha, h1, h2, h3, a_lo, a_hi, z0=z_sep)
        if res0b.fun < res0.fun:
            res0, a0 = res0b, a0b
            d_hi = res0.fun - 2.0 * k_HcHc2 * S0
            psip0 = res0.x[0:solver.n] + 1j * res0.x[solver.n:2*solver.n]

    if d_hi >= -5e-4 or np.max(np.abs(psip0)) < 0.08:
        return k_HcHc2, a_c2, "supercrit"

    # Subcritical! Bracket downward ALWAYS warm-starting from the stable Type-1.5 lattice z_hi!
    k_hi, z_hi, a_hi_v = k_HcHc2, res0.x, a0
    k_lo = k_hi * 0.94
    res_lo, a_lo_v = solver.solve_min_a(k_lo, R, eps, alpha, h1, h2, h3, a_lo, a_hi, z0=z_hi)
    d_lo = res_lo.fun - 2.0 * k_lo * S0
    while d_lo <= 0:
        k_hi, d_hi, z_hi, a_hi_v = k_lo, d_lo, res_lo.x, a_lo_v
        k_lo *= 0.92
        res_lo, a_lo_v = solver.solve_min_a(k_lo, R, eps, alpha, h1, h2, h3, a_lo, a_hi, z0=z_hi)
        d_lo = res_lo.fun - 2.0 * k_lo * S0

    a_cur = a_hi_v
    for _ in range(8):
        if k_hi - k_lo < 2e-4:
            break
        frac = min(max(d_lo / (d_lo - d_hi), 0.15), 0.85)
        k_mid = k_lo + frac * (k_hi - k_lo)
        res_m, a_m = solver.solve_min_a(k_mid, R, eps, alpha, h1, h2, h3, a_lo, a_hi, z0=z_hi)
        d_mid = res_m.fun - 2.0 * k_mid * S0
        if abs(d_mid) < 1e-4:
            return k_mid, a_m, "subcrit"
        if d_mid > 0:
            k_lo, d_lo = k_mid, d_mid
        else:
            k_hi, d_hi, z_hi, a_cur = k_mid, d_mid, res_m.x, a_m
    return 0.5*(k_lo + k_hi), a_cur, "subcrit"

# ==============================================================================
# 4. STELLAR LOCAL PARAMETERS, TRANSITIONS & WEAK-COUPLING BCS FINITE-T
# ==============================================================================
def local_params(model, nb, gap_p_fn, gap_n_fn=gap_TToa_n, alpha_tilde=0.0,
                 h23_scale=1.0, gap_n_scale=1.0, mapping='WG', need_all=True):
    xp = float(get_xp_spline(model)(nb))
    np_, nn = xp * nb, (1.0 - xp) * nb
    eps = np_ / nn
    mn_eff, mp_eff = skyrme_eff_masses(model, nb, xp)
    kfp = (3.0 * np.pi**2 * np_)**(1.0 / 3.0)
    kfn = (3.0 * np.pi**2 * nn)**(1.0 / 3.0)
    Dp0 = gap_p_fn(kfp)
    if Dp0 <= 1e-9:
        return None
    Dn0 = gap_n_scale * gap_n_fn(kfn)
    Tcp = (np.exp(GAMMA_E) / np.pi) * Dp0 / K_B
    Tcn = 0.118 * Dn0 / K_B if Dn0 > 1e-9 else 0.0

    xip0 = HBAR_C**2 * kfp / (np.pi * mp_eff * Dp0)
    xin0 = HBAR_C**2 * kfn / (np.pi * mn_eff * Dn0) if Dn0 > 1e-9 else np.inf
    lam0 = np.sqrt(M_U / (4.0 * np.pi * ALPHA_EM * HBAR_C * np_))

    C0t, C1t, C0dr, C1dr = skyrme_C_coeffs(model, nb)
    h1_dim = C0t - C1t
    h2_dim = (-4.0 * C0dr + 4.0 * C1dr) * h23_scale
    h3_dim = (C0t + C1t - 4.0 * C0dr - 4.0 * C1dr) * h23_scale
    gpp_xip2 = HBAR_C**2 / (2.0 * M_U * np_)
    h1, h2, h3 = h1_dim / gpp_xip2, h2_dim / gpp_xip2, h3_dim / gpp_xip2
    h1_over_eps = h1 / eps

    if mapping == 'WG':
        xip_b, xin_b = xip0, xin0
    elif mapping == 'BCS':
        xip_b = np.sqrt((np.pi**2 / 12.0) * (mp_eff / M_U)) * xip0
        xin_b = np.sqrt((np.pi**2 / 12.0) * (mn_eff / M_U)) * xin0 if np.isfinite(xin0) else np.inf
    else:
        raise ValueError(mapping)

    kappa = lam0 / xip_b
    R = xip_b / xin_b if np.isfinite(xin_b) else 1e6
    alpha = alpha_tilde * R * np.sqrt(eps)
    if 1.0 + alpha / R**2 <= 1e-6:
        alpha = -0.99 * R**2
    Delta_a = 1.0 - alpha**2 / (eps * R**2)
    Hc2 = Delta_a / (1.0 + h1_over_eps * (1.0 + alpha / R**2))
    k_HcHc2 = np.sqrt(Delta_a / 2.0) / Hc2
    if need_all:
        if R < 1e4:
            an = analytical_boundaries(R, eps, alpha, h1, h2, h3, Nmax=6)
            k_upper, k_lower = an['k_upper'], an['k_lower']
        else:
            lhs_needed = 2.0 * (alpha_tilde**2) / Hc2
            term = (2.0 / Hc2 + h3) - lhs_needed
            k_upper = np.sqrt(Delta_a**2 / (Hc2**3 * term)) if term > 0 else np.inf
            k_lower = (np.sqrt((1.0 + h1_over_eps + h3) / Delta_a) / np.sqrt(2.0)) * np.sqrt(1.0 + h1_over_eps)
    else:
        k_upper, k_lower = np.nan, np.nan

    return dict(
        nb=nb, xp=xp, np=np_, nn=nn, eps=eps, kfp=kfp, kfn=kfn,
        mp_eff=mp_eff, mn_eff=mn_eff, Dp0=Dp0, Dn0=Dn0, Tcp=Tcp, Tcn=Tcn,
        xip0=xip0, xin0=xin0, lam0=lam0, kappa=kappa, R=R, alpha=alpha,
        h1=h1, h2=h2, h3=h3, h1_over_eps=h1_over_eps,
        k_HcHc2=k_HcHc2, k_upper=k_upper, k_lower=k_lower, k_single=1.0/np.sqrt(2.0),
        kappa_gorkov_Tc=C_GORKOV * np.sqrt(mp_eff / M_U) * (lam0 / xip0),
        kappa_pippard_ent_Tc=C_PIPPARD * np.sqrt(mp_eff / M_U) * (lam0 / xip0),
        kappa_pippard_Tc=C_PIPPARD * (lam0 / xip0),
    )

def find_transitions(model, gap_p_fn, alpha_tilde=0.0, h23_scale=1.0, gap_n_scale=1.0,
                     mapping='WG', nb_min=0.08, nb_max=0.60, ngrid=120, need_all=True):
    nbs = np.linspace(nb_min, nb_max, ngrid)
    pts = [local_params(model, nb, gap_p_fn, alpha_tilde=alpha_tilde, h23_scale=h23_scale,
                        gap_n_scale=gap_n_scale, mapping=mapping, need_all=need_all) for nb in nbs]
    valid = [p for p in pts if p is not None]
    if not valid:
        return dict(n_cl=nb_min, n_I_HcHc2=None, n_upper=None, n_II_15=None, n_I_single=None)
    n_cl = valid[-1]['nb']
    if n_cl < nb_max - 1e-6:
        idx_last = max(i for i, p in enumerate(pts) if p is not None)
        if idx_last + 1 < len(nbs):
            lo, hi = nbs[idx_last], nbs[idx_last + 1]
            for _ in range(32):
                mid = 0.5 * (lo + hi)
                if local_params(model, mid, gap_p_fn, alpha_tilde=alpha_tilde, h23_scale=h23_scale,
                                gap_n_scale=gap_n_scale, mapping=mapping, need_all=False) is not None:
                    lo = mid
                else:
                    hi = mid
            n_cl = lo
        for x in n_cl - np.geomspace(min(0.012, max(2e-4, n_cl - valid[-1]['nb'] + 0.004)), 1e-6, 15):
            if valid[-1]['nb'] < x < n_cl:
                q = local_params(model, x, gap_p_fn, alpha_tilde=alpha_tilde, h23_scale=h23_scale,
                                 gap_n_scale=gap_n_scale, mapping=mapping, need_all=need_all)
                if q is not None:
                    valid.append(q)
        valid.sort(key=lambda p: p['nb'])

    def find_cross(key):
        prev, last_c = None, None
        for p in valid:
            val = p['kappa'] - p[key]
            if np.isnan(val):
                continue
            if prev is not None and prev[1] > 0 and val <= 0:
                lo, hi = prev[0], p['nb']
                try:
                    last_c = brentq(lambda x: (lambda q: q['kappa'] - q[key])(
                        local_params(model, x, gap_p_fn, alpha_tilde=alpha_tilde, h23_scale=h23_scale,
                                     gap_n_scale=gap_n_scale, mapping=mapping, need_all=(key in ('k_upper', 'k_lower')))),
                        lo, hi, xtol=1e-6)
                except Exception:
                    last_c = 0.5 * (lo + hi)
            prev = (p['nb'], val)
        if last_c is not None:
            return last_c
        vals = [p['kappa'] - p[key] for p in valid if not np.isnan(p['kappa'] - p[key])]
        return -1.0 if (vals and all(v <= 0 for v in vals)) else None

    return dict(n_cl=n_cl, n_I_HcHc2=find_cross('k_HcHc2'),
                n_upper=find_cross('k_upper') if need_all else None,
                n_II_15=find_cross('k_lower') if need_all else None,
                n_I_single=find_cross('k_single'))

def find_extinction_T_all(model, gap_p_fn, nb_min=0.08, nb_max=0.60):
    """Computes (T_I_gorkov, n_th_gorkov, T_I_pip_ent, T_I_pip_bare, Tcp_max, Tcn_at_gorkov) in ONE fast pass."""
    nbs = np.linspace(nb_min, nb_max, 250)
    pts = [local_params(model, nb, gap_p_fn, need_all=False) for nb in nbs]
    valid = [p for p in pts if p is not None]
    p_peak = max(valid, key=lambda p: p['Tcp'])
    n_peak, Tcp_max = p_peak['nb'], p_peak['Tcp']
    n_cl = valid[-1]['nb']
    if n_cl < nb_max - 1e-6:
        idx_last = max(i for i, p in enumerate(pts) if p is not None)
        if idx_last + 1 < len(nbs):
            lo, hi = nbs[idx_last], nbs[idx_last + 1]
            for _ in range(32):
                mid = 0.5 * (lo + hi)
                if local_params(model, mid, gap_p_fn, need_all=False) is not None: lo = mid
                else: hi = mid
            n_cl = lo

    def solve_mode(key):
        def diff(nb): return local_params(model, nb, gap_p_fn, need_all=False)[key] - 1.0 / np.sqrt(2.0)
        if diff(n_cl - 1e-5) >= 0: return 0.0, n_cl
        if diff(n_peak) <= 0: return Tcp_max, n_peak
        n_TI = brentq(diff, n_peak, n_cl - 1e-5, xtol=1e-6)
        return local_params(model, n_TI, gap_p_fn, need_all=False)['Tcp'], n_TI

    Tg, ng = solve_mode('kappa_gorkov_Tc')
    Tpe, _ = solve_mode('kappa_pippard_ent_Tc')
    Tp0, _ = solve_mode('kappa_pippard_Tc')
    Tcn = local_params(model, ng, gap_p_fn, need_all=False)['Tcn'] if Tg > 0 else 0.0
    return Tg, ng, Tpe, Tp0, Tcp_max, Tcn

def fmt(v):
    if v is None: return "   none"
    if v < 0:     return " <0.08*"
    return f"{v:7.4f}"

# ==============================================================================
# 5. PARALLEL WORKER TASKS (ALL INDEPENDENT 1D BVP & 2D QPBC SOLVES)
# ==============================================================================
def _worker_bog(args):
    label, R, eps, al, h1, h2, h3, expected_sign = args
    an = analytical_boundaries(R, eps, al, h1, h2, h3)
    kap = an['k_HcHc2']
    Delta_a = 1.0 - al**2 / (eps * R**2)
    Hc = np.sqrt(Delta_a / 2.0) / kap
    gN = np.sqrt(1.0 + al / R**2)
    cN = 1.0 + (h1 / eps) * gN**2
    sig, dH, sol = solve_wall_wg(kap, R, eps, al, h1, h2, h3, npts=201, tol=1e-9)
    def dec(y):
        f, fp, g, gp, A, Ap = y
        F_dir = (0.5*(f**2-1)**2 + (R**2/(2*eps))*(g**2-1)**2 + (al/eps)*(f**2-1)*(g**2-1)
                 + (1+(h1/eps)*g**2+h3*f**2)*fp**2 + (1/eps+(h1/eps)*f**2+(h3/eps**2)*g**2)*gp**2
                 + (2*h2/eps)*f*g*fp*gp + f**2*(1+(h1/eps)*g**2)*A**2 + kap**2*Ap**2 - 2*kap**2*Hc*Ap)
        T_bog = cN*(fp + f*A)**2 + (kap*Ap - np.sqrt(Delta_a/2)*(1 - f**2))**2
        g_ad2 = 1.0 + (al/R**2)*(1 - f**2)
        T_n = (R**2/(2*eps))*(g**2 - g_ad2)**2 + (1/eps + (h1/eps)*f**2 + (h3/eps**2)*g**2)*gp**2
        T_h3 = h3 * f**2 * fp**2
        T_ent = (h1/eps)*(g**2 - gN**2)*(fp**2 + f**2*A**2) + (2*h2/eps)*f*g*fp*gp
        T_totd = -cN*(2*f*fp*A + f**2*Ap)
        return F_dir, T_bog, T_n, T_h3, T_ent, T_totd
    R_d, R_b, R_n, R_3, R_e, R_t = dec(sol.y[:6])
    L_d, L_b, L_n, L_3, L_e, L_t = dec(sol.y[6:])
    pt_err = max(np.max(np.abs(R_d - (R_b+R_n+R_3+R_e+R_t))), np.max(np.abs(L_d - (L_b+L_n+L_3+L_e+L_t))))
    return (label, sig, dH, expected_sign, pt_err,
            np.trapezoid(R_b+L_b, sol.x), np.trapezoid(R_n+L_n, sol.x),
            np.trapezoid(R_3+L_3, sol.x), np.trapezoid(R_e+L_e, sol.x))

def _worker_kob(args):
    eta_t, th_t, gm_t, exp_sgn = args
    k61 = np.sqrt(0.5 * (1.0 + th_t / eta_t) * (1.0 - gm_t * (1.0 + eta_t * th_t)) / (1.0 - th_t**2))
    a61, dH61, sol0 = solve_wall_kobyakov2020(k61, eta_t, th_t, gm_t, npts=301, tol=1e-10)
    k_cache = {'sol': sol0}
    def _kob(k):
        v, _, sl = solve_wall_kobyakov2020(k, eta_t, th_t, gm_t, npts=201, tol=1e-8, prev_sol=k_cache['sol'])
        k_cache['sol'] = sl
        return v
    kex = brentq(_kob, k61 - 0.05, k61 + 0.05, xtol=1e-8)
    return eta_t, th_t, gm_t, exp_sgn, k61, a61, dH61, kex

def _worker_r_inf(args):
    al_t, R_v = args
    al_v = al_t * R_v * np.sqrt(0.097)
    an_v = analytical_boundaries(R_v, 0.097, al_v, 0.102, 0.387, 0.263)
    ks_v = find_k_sig0_wg(R_v, 0.097, al_v, 0.102, 0.387, 0.263, an_v['k_HcHc2'])
    return al_t, R_v, an_v['k_HcHc2'], ks_v, an_v['k_upper'], an_v['k_lower']

def _worker_p1_row(args):
    label, R, eps, al, h1, h2, h3 = args
    an = analytical_boundaries(R, eps, al, h1, h2, h3)
    ks = find_k_sig0_wg(R, eps, al, h1, h2, h3, an['k_HcHc2'])
    k2d, a_s, reg = find_k_2d(R, eps, al, h1, h2, h3, an, Nx=24, Ny=14)
    return label, k2d, an['k_HcHc2'], ks, an['k_upper'], an['k_lower'], a_s, reg

def _worker_grid_conv(grid):
    Nx, Ny = grid
    an_nr = analytical_boundaries(0.371, 0.097, 0.0, 0.102, 0.387, 0.263)
    k2d, a_s, _ = find_k_2d(0.371, 0.097, 0.0, 0.102, 0.387, 0.263, an_nr, Nx=Nx, Ny=Ny)
    return Nx, Ny, k2d, a_s

def _worker_stellar_2d(args):
    label, model, gap_kind, gap_key, at, mp = args
    gfn = HO_PROTON_GAPS[gap_key] if gap_kind == 'ho' else (lambda k: gap_LimHolt_p(k, gap_key))
    r = find_transitions(model, gfn, alpha_tilde=at, mapping=mp, need_all=False)
    n_hc = r['n_I_HcHc2']
    q = local_params(model, n_hc, gfn, alpha_tilde=at, mapping=mp, need_all=False)
    an = analytical_boundaries(q['R'], q['eps'], q['alpha'], q['h1'], q['h2'], q['h3'])
    k_sig0 = find_k_sig0_wg(q['R'], q['eps'], q['alpha'], q['h1'], q['h2'], q['h3'], an['k_HcHc2'])
    k_2d, _, _ = find_k_2d(q['R'], q['eps'], q['alpha'], q['h1'], q['h2'], q['h3'], an, Nx=24, Ny=14)
    def cross_ratio(kr):
        if abs(kr - 1.0) < 1e-4:
            return n_hc
        return brentq(lambda x: local_params(model, x, gfn, alpha_tilde=at, mapping=mp, need_all=False)['kappa'] /
                      local_params(model, x, gfn, alpha_tilde=at, mapping=mp, need_all=False)['k_HcHc2'] - kr,
                      max(0.08, n_hc - 0.06), min(r['n_cl'] - 1e-4, n_hc + 0.06), xtol=1e-5)
    n_sig0, n_2d = cross_ratio(k_sig0 / an['k_HcHc2']), cross_ratio(k_2d / an['k_HcHc2'])
    return label, n_hc, n_sig0, n_2d, an['k_HcHc2'], k_sig0, k_2d

# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    n_workers = min(8, os.cpu_count() or 1)
    if os.environ.get("VERIFY_SERIAL") == "1":
        n_workers = 1

    # Pre-warm EOS splines once in parent process (in parallel if multi-worker, then inherited by forked workers!)
    if n_workers > 1:
        with ProcessPoolExecutor(max_workers=min(n_workers, len(SKYRME_MODELS))) as spool:
            for m, xps in spool.map(_compute_xp_grid, list(SKYRME_MODELS)):
                XP_SPLINES[m] = interp1d(_NB_SPL, xps, kind='cubic')
    else:
        for m in SKYRME_MODELS:
            get_xp_spline(m)

    # Define all heavy independent 1D BVP + 2D QPBC tasks and dispatch in ONE pool!
    bog_cases = [
        ("WG2022 NRAPR (alpha=0)",       0.371, 0.097,  0.00, 0.102, 0.387, 0.263, +1),
        ("WG2022 NRAPR (alpha=-0.05)",   0.371, 0.097, -0.05, 0.102, 0.387, 0.263, +1),
        ("WG2022 NRAPR (alpha=+0.05)",   0.371, 0.097, +0.05, 0.102, 0.387, 0.263, -1),
        ("Pure h1=0.102 (Thm 1)",        0.371, 0.097,  0.00, 0.102, 0.000, 0.000, -1),
        ("Pure h2=+0.20 (Thm 1)",        0.371, 0.097,  0.00, 0.000,+0.200, 0.000, -1),
        ("Pure h2=-0.20 (Thm 1)",        0.371, 0.097,  0.00, 0.000,-0.200, 0.000, -1),
        ("Pure density al=-0.08 (Thm2)", 0.371, 0.097, -0.08, 0.000, 0.000, 0.000, +1),
        ("Pure density al=+0.08 (Thm2)", 0.371, 0.097, +0.08, 0.000, 0.000, 0.000, +1),
        ("Pure h3=0.263 (Thm 3)",        0.371, 0.097,  0.00, 0.000, 0.000, 0.263, +1),
    ]
    kob_cases = [(0.05, 0.0, 0.0, 0), (0.05, -0.03, 0.0, +1), (0.05, 0.0, -1.0, -1),
                 (0.20, -0.15, 0.0, +1), (0.20, 0.0, -1.0, -1)]
    rinf_cases = [(al_t, R_v) for al_t in [0.0, -0.3] for R_v in [0.371, 1.0, 3.0, 10.0, 30.0]]
    p1_cases = [
        ("WG2022 NRAPR (alpha=0)",        0.371, 0.097,  0.00, 0.102, 0.387, 0.263),
        ("WG2022 NRAPR (alpha=-0.05)",    0.371, 0.097, -0.05, 0.102, 0.387, 0.263),
        ("WG2022 NRAPR (alpha=+0.05)",    0.371, 0.097, +0.05, 0.102, 0.387, 0.263),
        ("Pure entrainment (h1=0.102)",   0.371, 0.097,  0.00, 0.102, 0.000, 0.000),
        ("Pure self-grad (h3=0.263)",     0.371, 0.097,  0.00, 0.000, 0.000, 0.263),
        ("Pure density (alpha=-0.08)",    0.371, 0.097, -0.08, 0.000, 0.000, 0.000),
        ("Pure density (alpha=+0.08)",    0.371, 0.097, +0.08, 0.000, 0.000, 0.000),
    ]
    conv_grids = [(24, 14), (28, 16), (36, 20)]
    stellar_args = [
        ("NRAPR + CCDK (WG, al=0)",        "NRAPR", "ho",  "CCDK",        0.0,  "WG"),
        ("BSk24 + CCDK (WG, al=0)",        "BSk24", "ho",  "CCDK",        0.0,  "WG"),
        ("BSk24 + CCDK (BCS, al=0)",       "BSk24", "ho",  "CCDK",        0.0,  "BCS"),
        ("BSk24 + CCDK (WG, al_t=-0.3)",   "BSk24", "ho",  "CCDK",       -0.3,  "WG"),
        ("BSk24 + CCDK (WG, al_t=+0.3)",   "BSk24", "ho",  "CCDK",       +0.3,  "WG"),
        ("BSk24 + chEFT N3LO450e2 (BCS)",  "BSk24", "lh",  "ek2_n3lo450", 0.0,  "BCS"),
    ]

    if n_workers > 1:
        with ProcessPoolExecutor(max_workers=n_workers) as pool:
            f_conv = [pool.submit(_worker_grid_conv, g) for g in conv_grids]
            f_p1   = [pool.submit(_worker_p1_row, c) for c in p1_cases]
            f_st   = [pool.submit(_worker_stellar_2d, s) for s in stellar_args]
            f_kob  = [pool.submit(_worker_kob, k) for k in kob_cases]
            f_bog  = [pool.submit(_worker_bog, b) for b in bog_cases]
            f_rinf = [pool.submit(_worker_r_inf, r) for r in rinf_cases]
            conv_res = [f.result() for f in f_conv]
            p1_res   = [f.result() for f in f_p1]
            stellar_res = [f.result() for f in f_st]
            kob_res  = [f.result() for f in f_kob]
            bog_res  = [f.result() for f in f_bog]
            rinf_res = [f.result() for f in f_rinf]
    else:
        bog_res     = [_worker_bog(b) for b in bog_cases]
        kob_res     = [_worker_kob(k) for k in kob_cases]
        rinf_res    = [_worker_r_inf(r) for r in rinf_cases]
        p1_res      = [_worker_p1_row(c) for c in p1_cases]
        conv_res    = [_worker_grid_conv(g) for g in conv_grids]
        stellar_res = [_worker_stellar_2d(s) for s in stellar_args]

    print("=" * 100)
    print(f"SECTION 1: LITERATURE BENCHMARKS, ERRATA, AND EFFECTIVE-MASS AUDIT  (workers={n_workers})")
    print("=" * 100)

    max_xp_err = max(abs(float(get_xp_spline(m)(0.283)) - beta_eq_xp_exact(m, 0.283)) for m in SKYRME_MODELS)
    print(f"[1.1] Beta-equilibrium spline check at nb=0.283: max |dx_p| = {max_xp_err:.2e}")
    assert max_xp_err < 1e-8

    print("[1.2] Skyrme couplings h1, h2, h3 [MeV fm^5] vs WGN2020 Table II:")
    for m, (ref1, ref2, ref3) in WG2020_TABLE_II.items():
        C0t, C1t, C0dr, C1dr = skyrme_C_coeffs(m, 0.283)
        h1d, h2d, h3d = C0t - C1t, -4*C0dr + 4*C1dr, C0t + C1t - 4*C0dr - 4*C1dr
        assert abs(h1d - ref1) < 0.01 and abs(h2d - ref2) < 0.01 and abs(h3d - ref3) < 0.01
        print(f"      {m:10s}: ({h1d:7.3f}, {h2d:7.3f}, {h3d:7.3f})  [ref: ({ref1:7.3f}, {ref2:7.3f}, {ref3:7.3f})]")
    C0t, C1t, C0dr, C1dr = skyrme_C_coeffs('BSk24', 0.283)
    print(f"      {'BSk24':10s}: ({C0t-C1t:7.3f}, {-4*C0dr+4*C1dr:7.3f}, {C0t+C1t-4*C0dr-4*C1dr:7.3f})  [at nb=0.283 fm^-3]")

    q_wg = local_params('NRAPR', 0.283, HO_PROTON_GAPS['CCDK'], mapping='WG')
    print(f"\n[1.3] WG2022 p. 18 NRAPR benchmark (nb=0.283 fm^-3):")
    print(f"      np={q_wg['np']:.4f} (0.0251), nn={q_wg['nn']:.4f} (0.258), eps={q_wg['eps']:.4f} (0.097), "
          f"xip={q_wg['xip0']:.2f} (31.4), xin={q_wg['xin0']:.2f} (84.5), R={q_wg['R']:.4f} (0.371), kappa={q_wg['kappa']:.4f} (1.444)")
    print(f"      h1={q_wg['h1']:.4f} (0.102), h2={q_wg['h2']:.4f} (0.387), h3={q_wg['h3']:.4f} (0.263)")
    assert abs(q_wg['eps'] - 0.097) < 0.001 and abs(q_wg['R'] - 0.3715) < 0.001 and abs(q_wg['kappa'] - 1.443) < 0.002

    an_corr = analytical_boundaries(0.371, 0.097, 0.0, 0.102, 0.387, 0.263, include_2pi=True)
    an_printed = analytical_boundaries(0.371, 0.097, 0.0, 0.102, 0.387, 0.263, include_2pi=False)
    print(f"[1.4] WG2022 Eq. (50) / WGN2020 Eq. (1573) missing 2*pi erratum check:")
    print(f"      Without 2*pi (printed): k_upper = {an_printed['k_upper']:.5f};  With 2*pi (corrected from Eq. A47): k_upper = {an_corr['k_upper']:.5f} (WG2022 reports 1.58)")
    assert abs(an_corr['k_upper'] - 1.58333) < 1e-4 and abs(an_printed['k_upper'] - 1.4305) < 1e-3

    print("[1.5] Effective-mass audit: (m_p^oplus/m_u)*(1 + h1/eps) at nb = 0.283 fm^-3:")
    for m in SKYRME_MODELS:
        q = local_params(m, 0.283, HO_PROTON_GAPS['CCDK'], mapping='WG', need_all=False)
        prod = (q['mp_eff'] / M_U) * (1.0 + q['h1_over_eps'])
        print(f"      {m:10s}: m_p^oplus/m_u={q['mp_eff']/M_U:.4f}, 1+h1/eps={1+q['h1_over_eps']:.4f}, product={prod:.4f}")
        assert 0.94 < prod < 1.02

    print(f"[1.6] Exact clean-BCS Gor'kov ratio: C_XI_GL = {C_XI_GL:.6f}, C_GORKOV = {C_GORKOV:.6f}, C_PIPPARD = {C_PIPPARD:.6f} (+{100*(C_PIPPARD/C_GORKOV-1):.1f}%)")
    assert abs(C_GORKOV - 0.957471) < 1e-5

    print("\n" + "=" * 100)
    print("SECTION 2: EXACT BOGOMOL'NYI-DEFECT IDENTITY, THEOREMS 1-3 & KOBYAKOV (2020) REFUTATION")
    print("=" * 100)
    print(f"{'Case':29s} | {'sig(k_HcHc2)':>12s} | {'I_bog':>9s} {'I_n':>9s} {'I_h3':>9s} {'I_ent':>10s} | {'pt_err':>8s}")
    for label, sig, dH, expected_sign, pt_err, Ib, In, Ih3, Ient in bog_res:
        print(f"{label:29s} | {sig:+12.8f} | {Ib:+9.6f} {In:+9.6f} {Ih3:+9.6f} {Ient:+10.6f} | {pt_err:8.1e}")
        assert pt_err < 1e-13 and np.sign(sig) == expected_sign and abs(dH) < 1e-7

    print("\n[2.2] Direct Refutation of Kobyakov (2020) PRC 102, 045803 Eq. (61) in Kobyakov's own ODEs:")
    for eta_t, th_t, gm_t, exp_sgn, k61, a61, dH61, kex in kob_res:
        print(f"      eta={eta_t:.2f}, theta={th_t:+.3f}, gamma={gm_t:+.1f}: k61={k61:.6f}, alpha_ns(k61)={a61:+.7f}, k_sig=0={kex:.6f}, shift={kex-k61:+.6f} (dH={dH61:+.1e})")
        assert abs(dH61) < 1e-11
        if exp_sgn == 0:
            assert abs(a61) < 1e-6
        else:
            assert np.sign(a61) == exp_sgn and np.sign(kex - k61) == exp_sgn

    print("\n[2.3] Exact R -> inf (Gap-Closure) Convergence (NRAPR, eps=0.097, h1=0.102, h2=0.387, h3=0.263):")
    for al_t in [0.0, -0.3]:
        k_inf = (1.0 + 0.102 / 0.097) / np.sqrt(2.0 * (1.0 - al_t**2))
        print(f"      alpha_tilde={al_t:+.1f} (k_HcHc2_inf={k_inf:.5f}):")
        rows = [r for r in rinf_res if r[0] == al_t]
        for _, R_v, khc, ks_v, kup, klo in rows:
            print(f"        R={R_v:5.2f}: k_HcHc2={khc:.5f}, k_sig=0={ks_v:.5f}, k_upper={kup:.5f}, k_lower={klo:.5f}")
        assert abs(rows[-1][2] - k_inf) < 0.005 and rows[-1][4] < rows[-1][2]

    print("\n" + "=" * 100)
    print("SECTION 3: 2D QPBC SOLVER, 5-BOUNDARY HIERARCHY (THEOREM 4) & GRID CONVERGENCE")
    print("=" * 100)

    rng = np.random.default_rng(42)
    s_chk = TwoComponentGL2D(Nx=12, Ny=8, N=2)
    z_chk = rng.normal(scale=0.3, size=6*12*8)
    prm_chk = (20.0, 1.444, 0.371, 0.097, -0.04, 0.102, 0.387, 0.263)
    _, g0 = s_chk.energy_and_grad_fixed_a(z_chk, *prm_chk)
    max_gerr = 0.0
    for idx in rng.choice(len(z_chk), size=30, replace=False):
        zp, zm = z_chk.copy(), z_chk.copy()
        zp[idx] += 1e-6; zm[idx] -= 1e-6
        fd = (s_chk.energy_and_grad_fixed_a(zp, *prm_chk)[0] - s_chk.energy_and_grad_fixed_a(zm, *prm_chk)[0]) / 2e-6
        max_gerr = max(max_gerr, abs(fd - g0[idx]) / max(1.0, abs(g0[idx])))
    print(f"[3.1] 2D QPBC analytical gradient finite-difference check: max rel err = {max_gerr:.2e}")
    assert max_gerr < 1e-6

    s_1444 = TwoComponentGL2D(Nx=32, Ny=18, N=2)
    res_1444 = s_1444.solve_fixed_a(26.0, 1.444, 0.371, 0.097, 0.0, 0.102, 0.387, 0.263, gtol=1e-7)
    target_1444 = 2.0 * np.sqrt(2.0) * np.pi * 1.444
    sig_1444, _, _ = solve_wall_wg(1.444, 0.371, 0.097, 0.0, 0.102, 0.387, 0.263, npts=201, tol=1e-9)
    print(f"[3.2] WG2022 fiducial point kappa=1.444 (NRAPR, alpha=0): sigma_ns={sig_1444:+.6f} (>0), "
          f"F_hex(26)={res_1444.fun:.5f} < 4*pi*kappa^2*H_c={target_1444:.5f} (strictly Type-1.5!)")
    assert sig_1444 > 0 and res_1444.fun < target_1444 - 0.05

    print("\n[3.3] Five-Boundary Hierarchy Table (Nx=24, Ny=14):")
    print(f"{'Case':29s} | {'k_I/1.5(2D)':>11s} {'k_Hc=Hc2':>9s} {'k_sig=0':>9s} {'k_upper':>9s} {'k_lower':>9s} | {'a*':>6s} {'regime':>9s}")
    for label, k2d, khc, ks, kup, klo, a_s, reg in p1_res:
        print(f"{label:29s} | {k2d:11.5f} {khc:9.5f} {ks:9.5f} {kup:9.5f} {klo:9.5f} | {a_s:6.2f} {reg:>9s}")
        assert k2d <= min(khc, ks) + 2e-3

    print("\n[3.4] 2D Grid Convergence on WG2022 NRAPR (alpha=0):")
    for Nx, Ny, k2d, a_s in conv_res:
        print(f"      Grid {Nx}x{Ny}: kappa_I/1.5(2D) = {k2d:.5f}, a* = {a_s:.2f}")
    assert abs(conv_res[-1][2] - conv_res[-2][2]) < 0.005

    print("\n" + "=" * 100)
    print("SECTION 4: MULTI-EOS x MULTI-GAP T=0 ATLAS, SENSITIVITY AUDITS & 2D STELLAR VERIFICATION")
    print("=" * 100)
    gap_list = [
        ("CCDK (Ho15, 2B)",     HO_PROTON_GAPS['CCDK']),
        ("BCLL (Ho15, 2B)",     HO_PROTON_GAPS['BCLL']),
        ("BS (Ho15, 2B+3B)",    HO_PROTON_GAPS['BS']),
        ("chEFT N3LO414 e2",    lambda k: gap_LimHolt_p(k, 'ek2_n3lo414')),
        ("chEFT N3LO450 e2",    lambda k: gap_LimHolt_p(k, 'ek2_n3lo450')),
        ("chEFT N3LO450 e1",    lambda k: gap_LimHolt_p(k, 'ek1_n3lo450')),
        ("chEFT N2LO500 e1",    lambda k: gap_LimHolt_p(k, 'ek1_n2lo500')),
    ]
    for gname, gfn in gap_list:
        print(f"\n--- Gap: {gname} ---")
        print(f"{'EOS':10s} | {'n_II/1.5(WG)':>12s} {'n_I(WG)':>9s} {'n_I(BCS)':>9s} {'n_I(1c)':>9s} {'n_cl':>8s} | {'dN_I(BCS)':>9s}")
        for m in SKYRME_MODELS:
            rw = find_transitions(m, gfn, mapping='WG', need_all=True)
            rb = find_transitions(m, gfn, mapping='BCS', need_all=False)
            nIb = rb['n_I_HcHc2']
            wb = f"{rb['n_cl'] - nIb:7.4f}" if (nIb is not None and nIb > 0) else "   none"
            print(f"{m:10s} | {fmt(rw['n_II_15']):>12s} {fmt(rw['n_I_HcHc2']):>9s} {fmt(nIb):>9s} {fmt(rw['n_I_single']):>9s} {fmt(rw['n_cl']):>8s} | {wb:>9s}")
            if rb['n_cl'] < 0.59:
                assert nIb is not None and nIb < rb['n_cl'], f"Universality failed for {m} + {gname}!"

    print("\n[4.2] Full 10-model Lim & Holt (2021) Chiral EFT Envelope (BCS-matched GL, alpha=0, T=0):")
    print(f"{'EOS':10s} | {'n_I min':>8s} {'n_I med':>8s} {'n_I max':>8s} | {'n_cl min':>8s} {'n_cl max':>8s}")
    for m in SKYRME_MODELS:
        nIs, ncls = [], []
        for gk in LIM_HOLT_GAPS:
            rb = find_transitions(m, lambda k, g=gk: gap_LimHolt_p(k, g), mapping='BCS', need_all=False)
            assert rb['n_I_HcHc2'] is not None and rb['n_I_HcHc2'] < rb['n_cl']
            nIs.append(rb['n_I_HcHc2']); ncls.append(rb['n_cl'])
        print(f"{m:10s} | {min(nIs):8.4f} {np.median(nIs):8.4f} {max(nIs):8.4f} | {min(ncls):8.4f} {max(ncls):8.4f}")

    print("\n[4.3] Entrainment-Density Symmetry Breaking (alpha_tilde in [-0.4, +0.4]):")
    for m, gn, gf in [("NRAPR", "CCDK", HO_PROTON_GAPS['CCDK']),
                      ("BSk24", "CCDK", HO_PROTON_GAPS['CCDK']),
                      ("BSk24", "chEFT N3LO450 e2", lambda k: gap_LimHolt_p(k, 'ek2_n3lo450'))]:
        print(f"  {m} + {gn}:")
        vals_nI = []
        for at in [-0.4, -0.2, 0.0, +0.2, +0.4]:
            rw = find_transitions(m, gf, alpha_tilde=at, mapping='WG', need_all=True)
            rb = find_transitions(m, gf, alpha_tilde=at, mapping='BCS', need_all=False)
            vals_nI.append(rw['n_I_HcHc2'])
            print(f"    alpha_tilde={at:+.2f}: n_II/1.5={fmt(rw['n_II_15'])}, n_upper={fmt(rw['n_upper'])}, n_I(WG)={fmt(rw['n_I_HcHc2'])}, n_I(BCS)={fmt(rb['n_I_HcHc2'])}")
        if gn == "CCDK":
            assert vals_nI[0] > vals_nI[-1] + 0.02

    print("\n[4.4] Sensitivity to h2, h3 and Delta_n (BSk24 + CCDK, WG):")
    base_nI = find_transitions('BSk24', HO_PROTON_GAPS['CCDK'], mapping='WG', need_all=False)['n_I_HcHc2']
    for lbl, hs, ns in [("h2=h3=0 (Kobyakov)", 0.0, 1.0), ("h2,h3 x 1 (WG pair)", 1.0, 1.0),
                        ("h2,h3 x 4 (nucleon)", 4.0, 1.0), ("Delta_n x 0.5", 1.0, 0.5), ("Delta_n x 2.0", 1.0, 2.0)]:
        r = find_transitions('BSk24', HO_PROTON_GAPS['CCDK'], h23_scale=hs, gap_n_scale=ns, mapping='WG', need_all=True)
        print(f"      {lbl:22s}: n_II/1.5={fmt(r['n_II_15'])}, n_upper={fmt(r['n_upper'])}, n_I(HcHc2)={fmt(r['n_I_HcHc2'])}")
        assert abs(r['n_I_HcHc2'] - base_nI) < 1e-6

    print("\n[4.5] Direct 2D QPBC Verification of Real Stellar Transition Densities (Nx=24, Ny=14):")
    print(f"{'Stellar Model':30s} | {'n_I(HcHc2)':>10s} {'n_I(sig=0)':>10s} {'n_I(2D)':>10s} | {'k_HcHc2':>8s} {'k_sig0':>8s} {'k_2D':>8s} {'dn(2D-Hc)':>10s}")
    for label, n_hc, n_sig0, n_2d, khc, k_sig0, k_2d in stellar_res:
        print(f"{label:30s} | {n_hc:10.4f} {n_sig0:10.4f} {n_2d:10.4f} | {khc:8.4f} {k_sig0:8.4f} {k_2d:8.4f} {n_2d - n_hc:+10.4f}")
        assert n_2d >= n_hc - 5e-4

    print("\n" + "=" * 100)
    print("SECTION 5: FINITE-TEMPERATURE EXTINCTION THRESHOLD T_I & SHELL PINCH-OFF")
    print("=" * 100)
    for gname, gfn in [("CCDK (Ho15)", HO_PROTON_GAPS['CCDK']),
                       ("BS (Ho15, 2B+3B)", HO_PROTON_GAPS['BS']),
                       ("chEFT N3LO414 e2", lambda k: gap_LimHolt_p(k, 'ek2_n3lo414')),
                       ("chEFT N3LO450 e2", lambda k: gap_LimHolt_p(k, 'ek2_n3lo450')),
                       ("chEFT N2LO500 e1", lambda k: gap_LimHolt_p(k, 'ek1_n2lo500'))]:
        print(f"\n--- Extinction T_I [10^9 K]: {gname} ---")
        print(f"{'EOS':10s} | {'T_cp,max':>8s} | {'T_I(Gorkov)':>11s} {'n_th(T_I)':>9s} | {'T_I(Pip+e)':>10s} {'T_I(Pip0)':>10s} | {'T_cn(TToa)':>10s}")
        for m in ['NRAPR', 'BSk24', 'SLy4', 'LNS', 'Skchi450', 'Ska35s20']:
            Tg, ng, Tpe, Tp0, Tmax, Tcn = find_extinction_T_all(m, gfn)
            print(f"{m:10s} | {Tmax/1e9:8.3f} | {Tg/1e9:11.3f} {ng:9.4f} | {Tpe/1e9:10.3f} {Tp0/1e9:10.3f} | {Tcn/1e9:10.3f}")
            if m == 'BSk24':
                assert Tg > Tcn, f"Expected neutrons normal at T_I on BSk24 for {gname}!"

    y_g, x_g = np.linspace(0, 12.0, 1000), np.linspace(0, 40.0, 1000)
    def bcs_u(tau):
        if tau < 1e-3: return (np.pi / np.exp(GAMMA_E)) / tau
        return brentq(lambda u: np.log((np.pi / np.exp(GAMMA_E)) / (tau * u))
                      - 2.0 * np.trapezoid(1.0 / (np.exp(np.minimum(u * np.cosh(y_g), 500.0)) + 1.0), y_g),
                      1e-7, (np.pi / np.exp(GAMMA_E)) / tau * 1.05, xtol=1e-11)
    def bcs_Y(u):
        return 0.5 * np.trapezoid(1.0 / np.cosh(np.minimum(0.5 * np.sqrt(x_g**2 + u**2), 300.0))**2, x_g)
    taus = np.linspace(0.0, 1.0, 81)
    ds, ys = [], []
    for t in taus:
        if t == 0.0: ds.append(1.0); ys.append(0.5)
        elif t == 1.0: ds.append(C_D1); ys.append(1.0)
        else:
            u = bcs_u(t)
            ds.append((u * t / (np.pi / np.exp(GAMMA_E))) / np.sqrt(1.0 - t))
            ys.append((1.0 - bcs_Y(u)) / (2.0 * (1.0 - t)))
    d_spl, y_spl = interp1d(taus, ds, kind='cubic'), interp1d(taus, ys, kind='cubic')

    gfn450 = lambda k: gap_LimHolt_p(k, 'ek2_n3lo450')
    TI_450, nTI_450, _, _, _, _ = find_extinction_T_all('BSk24', gfn450)
    n_cl_450 = find_transitions('BSk24', gfn450, mapping='BCS', need_all=False)['n_cl']
    c0_bcs, c1_gk = np.sqrt(np.pi**2 / 12.0), C_XI_GL * C_D1
    print(f"\n[5.2] Weak-Coupling BCS + Allard-Chamel TDHFB Finite-T Shell Pinch-Off (BSk24 + chEFT N3LO450 e2, analytical T_I={TI_450/1e9:.4f}e9 K):")
    for T9 in [0.0, 0.1, 0.3, 0.5, 0.7, 0.75, 0.765, 0.770, 1.0]:
        T_K = T9 * 1e9
        n_th = brentq(lambda x: local_params('BSk24', x, gfn450, need_all=False)['Tcp'] - T_K, 0.10, n_cl_450 - 1e-5, xtol=1e-7) if T_K > 0 else n_cl_450
        nbs_t = np.concatenate([np.linspace(0.08, n_th - 1e-3, 90), n_th - np.geomspace(1e-3, 1e-6, 12)])
        ks_eff = []
        for nb in nbs_t:
            q0 = local_params('BSk24', nb, gfn450, need_all=False)
            tau = T_K / q0['Tcp']
            Dp_rat = float(d_spl(tau)) * np.sqrt(1.0 - tau)
            omYp = float(y_spl(tau)) * 2.0 * (1.0 - tau)
            Yp = 1.0 - omYp
            Yn = 1.0 if (T_K >= q0['Tcn'] or q0['Tcn'] <= 0) else (1.0 - float(y_spl(T_K / q0['Tcn'])) * 2.0 * (1.0 - T_K / q0['Tcn']))
            C0t, C1t, _, _ = skyrme_C_coeffs('BSk24', nb)
            c0, c1 = 2.0*C0t/HBAR_C**2, 2.0*C1t/HBAR_C**2
            an_v, ap_v = q0['mn_eff']*q0['nn']*Yn, q0['mp_eff']*q0['np']*Yp
            Theta = 1.0 / (1.0 - (c0 + c1)*(an_v + ap_v) + 4.0*c0*c1*an_v*ap_v)
            Ipp_h = (2.0*M_U*q0['np']/HBAR_C**2) * omYp * Theta * (C1t*(4.0*c0*an_v - 1.0) - C0t)
            rho_pp_rat = omYp * (M_U / q0['mp_eff'] + Ipp_h)
            lam_s = q0['lam0'] / np.sqrt(rho_pp_rat)
            xi_p = (c0_bcs + (c1_gk - c0_bcs) * tau) * q0['xip0'] / Dp_rat
            ks_eff.append((nb, lam_s / xi_p))
        nI = None
        for (n1, k1), (n2, k2) in zip(ks_eff[:-1], ks_eff[1:]):
            if k1 > 1/np.sqrt(2) and k2 <= 1/np.sqrt(2):
                nI = n1 + (n2 - n1) * (k1 - 1/np.sqrt(2)) / (k1 - k2)
        w = (n_th - nI) if nI is not None else 0.0
        print(f"      T={T9:5.3f}e9 K: n_I={fmt(nI)}, n_th={n_th:7.4f}, width={w:7.4f}, kappa_eff(n_th^-)={ks_eff[-1][1]:.5f}")
        if T9 == 0.765: assert nI is not None and w > 0
        if T9 == 0.770: assert nI is None

    print("\n" + "=" * 100)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY! Total elapsed time: {time.time() - T_START:.1f} s")
    print("=" * 100)

if __name__ == '__main__':
    main()
