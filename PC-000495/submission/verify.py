#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-000495 (PC-495):
"Residual curvature of the lowest optical transition in CdSe quantum dots".

Dependencies: Python 3 stdlib, numpy, scipy only. No network or external files.
Reproduces all analytical identities, local curvature crossover values,
scanned-domain numerical bounds, consistent differential-Coulomb 2S-1S diagnostics,
multi-mechanism curvature budgets, g-factor consistency checks, and sizing-curve
sensitivity tables reported in SOLUTION.md and CHANGES.md.
"""

import math
import time
import numpy as np
from scipy.optimize import brentq, minimize, minimize_scalar, linprog
from scipy.interpolate import CubicSpline
from scipy.special import spherical_jn

t0 = time.perf_counter()

# =============================================================================
# 0. PUBLISHED CONSTANTS & EMBEDDED EXPERIMENTAL BENCHMARKS (OPENED SOURCES)
# =============================================================================
HBAR2_OVER_2M0 = 3.80998212   # eV * A^2 (CODATA hbar^2 / (2 m_0))
E2_EV_A        = 14.39964548  # eV * A   (CODATA e^2 / (4 pi eps_0))
HC_EV_NM       = 1239.841984  # eV * nm  (CODATA h c)

# Bulk CdSe parameters from opened primary sources:
# - Norris & Bawendi (1996) PRB 53, 16338, p. 16342:
#     Eg(10 K) = 1.839 eV, Delta = 0.42 eV, me = 0.11 m0, Ep = 17.5 eV,
#     gamma1 = 2.04, gamma = 0.58, Ve = 8.9 eV; Landolt-Bornstein static eps = 9.58.
# - Rodina, Efros & Alekseev (2003) PRB 67, 155312 (cond-mat/0210510), Sec. III.B, IV.B & V:
#     Eg = 1.839 eV, Delta = 0.42 eV, mc(0) = 0.116 m0, Ep = 19.0 eV, gc(0) = 0.68,
#     Ta0 = -0.60 +- 0.05 A (alpha = -1.07, g* = 1.96).
EG_10K       = 1.839   # eV
EG_300K      = 1.740   # eV (bulk wurtzite CdSe 300 K gap; shift +0.099 eV to 10 K)
DELTA_SO     = 0.42    # eV
EPS_STATIC   = 9.58
EPS_NB96_FIT = 9.837   # reproduces Norris's plotted Fig. 6 blue curve to 0.7 meV RMS
EPS_OPT      = 6.20    # high-frequency optical dielectric constant (arXiv:1306.2110)
HW_LO        = 0.026   # eV, CdSe LO phonon energy (~210 cm^-1)

# 36 visually verified experimental points of Norris & Bawendi (1996) PRB 53, 16338 Fig. 6,
# extracted from the lossless RGB reproduction of D. J. Norris's dataset in
# Dijksman & Dubertret (2013), arXiv:1311.5521, Fig. 1. Columns: (inv_a2_nm2, a_A, E_eV).
NB96_FIG6_DATA = np.array([
    [0.06116, 40.436, 1.9279],
    [0.06489, 39.257, 1.9404],
    [0.07237, 37.171, 1.9674],
    [0.07691, 36.059, 1.9812],
    [0.08285, 34.743, 2.0012],
    [0.08854, 33.608, 2.0167],
    [0.09722, 32.072, 2.0433],
    [0.10343, 31.094, 2.0582],
    [0.10895, 30.296, 2.0730],
    [0.11665, 29.280, 2.0918],
    [0.12457, 28.333, 2.1088],
    [0.13019, 27.715, 2.1246],
    [0.13827, 26.893, 2.1412],
    [0.15319, 25.550, 2.1711],
    [0.15815, 25.146, 2.1811],
    [0.16808, 24.392, 2.2001],
    [0.18551, 23.218, 2.2325],
    [0.19546, 22.619, 2.2508],
    [0.22034, 21.304, 2.2939],
    [0.22658, 21.008, 2.3039],
    [0.23026, 20.840, 2.3089],
    [0.24021, 20.403, 2.3238],
    [0.24396, 20.246, 2.3321],
    [0.25266, 19.894, 2.3454],
    [0.25885, 19.655, 2.3554],
    [0.26509, 19.423, 2.3645],
    [0.28872, 18.611, 2.3960],
    [0.30116, 18.222, 2.4135],
    [0.32228, 17.615, 2.4400],
    [0.32971, 17.415, 2.4483],
    [0.36644, 16.520, 2.4865],
    [0.37950, 16.233, 2.5006],
    [0.39691, 15.873, 2.5172],
    [0.40563, 15.701, 2.5247],
    [0.43792, 15.111, 2.5496],
    [0.47273, 14.544, 2.5736],
], dtype=float)

x_exp = NB96_FIG6_DATA[:, 0]  # 1/a^2 in nm^-2
a_exp = NB96_FIG6_DATA[:, 1]  # a in Angstrom
E_exp = NB96_FIG6_DATA[:, 2]  # E(1S_{3/2}1S_e) in eV
a_nm  = a_exp / 10.0

# Gupta, Awschalom, Efros & Rodina (2002) PRB 66, 125307 (cond-mat/0204235), Table 1 (p. 21):
# Bare wurtzite CdSe QDs at T = 5 K: (diameter_A, g_e, g_e_err)
GUPTA_TABLE1 = np.array([
    [22.0, 1.630, 0.010],
    [25.0, 1.565, 0.002],
    [40.0, 1.300, 0.010],
    [57.0, 1.138, 0.006],
    [80.0, 1.014, 0.006],
], dtype=float)

# Elward & Chakraborty (2013) JCTC 9, 4351 (arXiv:1306.2110), Table 1:
# eh-XCHF exciton binding energy E_BE (eV) with Wang-Zunger eps_WZ vs bulk eps_6.2
ELWARD_TABLE1 = [
    (2.71, 0.429, 0.394),
    (2.96, 0.391, 0.365),
    (3.23, 0.347, 0.333),
    (3.76, 0.290, 0.289),
]

# =============================================================================
# 1. CORE PHYSICS SOLVERS (EXACT MULTIBAND k.p EQUATIONS FROM OPENED SOURCES)
# =============================================================================

def quad_fit(x, y):
    """Ordinary least-squares fit y = c0 + c1*x + c2*x^2; returns (c0, c1, c2, rms)."""
    c2, c1, c0 = np.polyfit(x, y, 2)
    rms = float(np.sqrt(np.mean((y - (c0 + c1*x + c2*x**2))**2)))
    return float(c0), float(c1), float(c2), rms

def alpha_param(m_c0, E_p, E_g=EG_10K, Delta=DELTA_SO):
    """Remote-band parameter alpha (or 1+2f) from bulk band-edge mass m_c(0)."""
    return 1.0/m_c0 - (E_p/3.0)*(2.0/E_g + 1.0/(E_g + Delta))

def inv_mc_E(E, alp, E_p, E_g=EG_10K, Delta=DELTA_SO):
    """m_0 / m_c(E) in the 8-band Kane model (NB96 Eq. 3; Rodina 2003 Eq. 7)."""
    return alp + (E_p/3.0)*(2.0/(E + E_g) + 1.0/(E + E_g + Delta))

def dinv_mc_E(E, E_p, E_g=EG_10K, Delta=DELTA_SO):
    return -(E_p/3.0)*(2.0/(E + E_g)**2 + 1.0/(E + E_g + Delta)**2)

def d2inv_mc_E(E, E_p, E_g=EG_10K, Delta=DELTA_SO):
    return (2.0*E_p/3.0)*(2.0/(E + E_g)**3 + 1.0/(E + E_g + Delta)**3)

def solve_e_NB96(a_A, l=0, V_e=8.9, m_c0=0.11, E_p=17.5, E_g=EG_10K, Delta=DELTA_SO):
    """Norris & Bawendi (1996) PRB 53, 16338, Eqs. (1)-(3) for l=0 (1Se) or l=1 (1Pe)."""
    alp = alpha_param(m_c0, E_p, E_g, Delta)
    phi_zero = math.pi if l == 0 else 4.493409457909064
    E_pole = brentq(lambda E: inv_mc_E(E, alp, E_p, E_g, Delta), 1e-6, 200.0)*0.9999 if alp < 0 else 50.0
    E_inf = brentq(
        lambda E: math.sqrt(E/(HBAR2_OVER_2M0*inv_mc_E(E, alp, E_p, E_g, Delta)))*a_A - phi_zero,
        1e-12, E_pole, xtol=1e-14
    )
    def res(E):
        im = inv_mc_E(E, alp, E_p, E_g, Delta)
        phi = math.sqrt(E/(HBAR2_OVER_2M0*im))*a_A
        ka = math.sqrt((V_e - E)/HBAR2_OVER_2M0)*a_A
        if l == 0:
            return (1.0 - phi/math.tan(phi)) - (ka + 1.0)/im
        j0, j1 = spherical_jn(0, phi), spherical_jn(1, phi)
        return (2.0 - phi*j0/j1) - ((ka**2 + 2.0*ka + 2.0)/(ka + 1.0))/im
    hi = min(E_inf*(1.0 - 1e-10), V_e*(1.0 - 1e-10))
    return brentq(res, 1e-12, hi, xtol=1e-14, rtol=1e-14)

def solve_e_Rodina(a_A, Ta0=-0.60, l=0, m_c0=0.116, E_p=19.0, E_g=EG_10K, Delta=DELTA_SO):
    """Rodina, Efros & Alekseev (2003) PRB 67, 155312, Eq. (32) (averaged l=0 or l=1)."""
    alp = alpha_param(m_c0, E_p, E_g, Delta)
    phi_zero = math.pi if l == 0 else 4.493409457909064
    E_pole = brentq(lambda E: inv_mc_E(E, alp, E_p, E_g, Delta), 1e-6, 200.0)*0.9999 if alp < 0 else 50.0
    E_inf = brentq(
        lambda E: math.sqrt(E/(HBAR2_OVER_2M0*inv_mc_E(E, alp, E_p, E_g, Delta)))*a_A - phi_zero,
        1e-14, E_pole, xtol=1e-15, rtol=1e-14
    )
    if abs(Ta0) < 1e-14:
        return E_inf
    if Ta0 < 0.0:
        def res(E):
            im = inv_mc_E(E, alp, E_p, E_g, Delta)
            phi = math.sqrt(E/(HBAR2_OVER_2M0*im))*a_A
            lhs = (1.0 - phi/math.tan(phi)) if l == 0 else (2.0 - phi*spherical_jn(0, phi)/spherical_jn(1, phi))
            return lhs - (a_A/(-Ta0))/im
        return brentq(res, 1e-14, E_inf*(1.0 - 1e-10), xtol=1e-15, rtol=1e-14)
    else:
        assert l == 0
        phi_max = math.sqrt(E_pole/(HBAR2_OVER_2M0*inv_mc_E(E_pole, alp, E_p, E_g, Delta)))*a_A
        E_hi = brentq(
            lambda E: math.sqrt(E/(HBAR2_OVER_2M0*inv_mc_E(E, alp, E_p, E_g, Delta)))*a_A - 2.0*math.pi,
            E_inf, E_pole, xtol=1e-14
        ) if phi_max > 2.0*math.pi else E_pole
        def res(E):
            im = inv_mc_E(E, alp, E_p, E_g, Delta)
            phi = math.sqrt(E/(HBAR2_OVER_2M0*im))*a_A
            return (1.0 - phi/math.tan(phi)) + (a_A/Ta0)/im
        return brentq(res, E_inf*(1.0 + 1e-9), E_hi*(1.0 - 1e-9), xtol=1e-14, rtol=1e-14)

# Spherical 6-band Luttinger-Kohn & 8-band Kane hole solver (Ekimov 1993 / NB96):
S15 = math.sqrt(1.0/5.0)
S95 = math.sqrt(9.0/5.0)
S2  = math.sqrt(2.0)

def hole_roots(a_A, parity='even', nroots=2, eight_band=False,
               gamma1=2.04, gamma=0.58, Delta=DELTA_SO, E_p=17.5, E_g=EG_10K):
    """Spherical F=3/2 hole roots of 6-band/8-band secular determinant: even->(1S3/2,2S3/2), odd->(1P3/2)."""
    C = HBAR2_OVER_2M0
    g1L = gamma1 - E_p/(3.0*E_g)
    gL  = gamma  - E_p/(6.0*E_g)

    def det_val(E_h):
        if eight_band:
            g1 = g1L + E_p/(3.0*(E_g + E_h))
            g  = gL  + E_p/(6.0*(E_g + E_h))
        else:
            g1, g = gamma1, gamma
        kh = math.sqrt(E_h / (C*(g1 - 2.0*g)))
        A = g1**2 + 2.0*g1*g - 8.0*g**2
        B = (g1 + 2.0*g)*(Delta - E_h) - g1*E_h
        D_term = -E_h*(Delta - E_h)
        disc = B**2 - 4.0*A*D_term
        if disc < 0.0:
            return np.nan
        K_l = (-B + math.sqrt(disc))/(2.0*A)
        K_s = (-B - math.sqrt(disc))/(2.0*A)
        if K_l <= 0.0:
            return np.nan
        kl = math.sqrt(K_l/C)
        r_l = (E_h - (g1 + 2.0*g)*K_l)/(2.0*S2*g*K_l)
        r_s = (E_h - (g1 + 2.0*g)*K_s)/(2.0*S2*g*K_s)
        if parity == 'even':
            l1, l2, ls = 0, 2, 2
            c1_h, c1_l, c2_h, c2_l, cs_s = 1.0, 1.0, -1.0, 1.0, S2
        else:
            l1, l2, ls = 1, 3, 1
            c1_h, c1_l, c2_h, c2_l, cs_s = -S95, -S15, S15, -S95, S2
        j1_h, j2_h = spherical_jn(l1, kh*a_A), spherical_jn(l2, kh*a_A)
        j1_l, j2_l = spherical_jn(l1, kl*a_A), spherical_jn(l2, kl*a_A)
        js_l = j1_l if ls == l1 else j2_l
        if K_s < 0.0:
            x = math.sqrt(-K_s/C)*a_A
            em2 = math.exp(-2.0*x) if x < 300.0 else 0.0
            sh, ch = 0.5*(1.0 - em2), 0.5*(1.0 + em2)
            i0 = sh/x
            i1 = (ch - sh/x)/x
            i2 = i0 - (3.0/x)*i1
            i3 = i1 - (5.0/x)*i2
            if parity == 'even':
                j1_s, j2_s, js_s = i0, -i2, -i2
            else:
                j1_s, j2_s, js_s = i1, -i3, i1
        else:
            ks = math.sqrt(K_s/C)
            j1_s, j2_s = spherical_jn(l1, ks*a_A), spherical_jn(l2, ks*a_A)
            js_s = j1_s if ls == l1 else j2_s
        M = np.array([
            [c1_h*j1_h, c1_l*j1_l,     c1_l*j1_s],
            [c2_h*j2_h, c2_l*j2_l,     c2_l*j2_s],
            [0.0,       cs_s*r_l*js_l, cs_s*r_s*js_s],
        ])
        return float(np.linalg.det(M))

    E_scale = C*(gamma1 - 2.0*gamma)*(math.pi/a_A)**2
    grid = np.linspace(0.3*E_scale, 7.5*E_scale, 500)
    roots = []
    v_prev = det_val(grid[0])
    for i in range(len(grid) - 1):
        v_curr = det_val(grid[i + 1])
        if not (np.isnan(v_prev) or np.isnan(v_curr)):
            if v_prev*v_curr < 0.0 and abs(v_prev) < 1e2 and abs(v_curr) < 1e2:
                roots.append(brentq(det_val, grid[i], grid[i + 1], xtol=1e-12))
                if len(roots) >= nroots:
                    break
        v_prev = v_curr
    assert len(roots) == nroots, f"Expected {nroots} roots at a={a_A}"
    return roots

def hole_radial_components(a_A, E_h, gamma1=2.04, gamma=0.58, Delta=DELTA_SO, ngrid=400):
    """Normalized 6-band F=3/2 even-parity radial spinor components (R0, R2, Rs) on u = r/a."""
    C = HBAR2_OVER_2M0
    kh = math.sqrt(E_h/(C*(gamma1 - 2.0*gamma)))
    A = gamma1**2 + 2.0*gamma1*gamma - 8.0*gamma**2
    B = (gamma1 + 2.0*gamma)*(Delta - E_h) - gamma1*E_h
    D_term = -E_h*(Delta - E_h)
    K_l = (-B + math.sqrt(B**2 - 4.0*A*D_term))/(2.0*A)
    K_s = (-B - math.sqrt(B**2 - 4.0*A*D_term))/(2.0*A)
    kl = math.sqrt(K_l/C)
    r_l = (E_h - (gamma1 + 2.0*gamma)*K_l)/(2.0*S2*gamma*K_l)
    r_s = (E_h - (gamma1 + 2.0*gamma)*K_s)/(2.0*S2*gamma*K_s)
    def eval_s(r):
        if K_s < 0.0:
            ks = math.sqrt(-K_s/C)
            x, xa = ks*r, ks*a_A
            sh = 0.5*(np.exp(x - xa) - np.exp(-x - xa))
            ch = 0.5*(np.exp(x - xa) + np.exp(-x - xa))
            xs = np.where(x < 1e-5, 1.0, x)
            i0 = np.where(x < 1e-5, np.exp(-xa), sh/xs)
            i1 = np.where(x < 1e-5, np.exp(-xa)*x/3.0, (ch - sh/xs)/xs)
            i2 = np.where(x < 1e-4, np.exp(-xa)*x**2/15.0, i0 - 3.0*i1/xs)
            return i0, -i2
        ks = math.sqrt(K_s/C)
        return spherical_jn(0, ks*r), spherical_jn(2, ks*r)
    j0s_a, j2s_a = [float(v[0]) for v in eval_s(np.array([a_A]))]
    M = np.array([
        [spherical_jn(0, kh*a_A),  spherical_jn(0, kl*a_A), j0s_a],
        [-spherical_jn(2, kh*a_A), spherical_jn(2, kl*a_A), j2s_a],
        [0.0, S2*r_l*spherical_jn(2, kl*a_A), S2*r_s*j2s_a],
    ])
    _, _, Vt = np.linalg.svd(M)
    ch, cl, cs = Vt[-1]
    u = np.linspace(0.0, 1.0, ngrid)
    r = u*a_A
    j0sr, j2sr = eval_s(r)
    R0 = ch*spherical_jn(0, kh*r) + cl*spherical_jn(0, kl*r) + cs*j0sr
    R2 = -ch*spherical_jn(2, kh*r) + cl*spherical_jn(2, kl*r) + cs*j2sr
    Rs = cl*S2*r_l*spherical_jn(2, kl*r) + cs*S2*r_s*j2sr
    norm = math.sqrt(float(np.trapezoid(u**2 * (R0**2 + R2**2 + Rs**2), u)))
    return u, R0/norm, R2/norm, Rs/norm

def radial_monopole_pot(u, P):
    """Dimensionless spherical electrostatic potential V(u) = int_0^1 P(u') / max(u, u') du'."""
    du = u[1] - u[0]
    cum = np.zeros_like(u); cum[1:] = np.cumsum(0.5*(P[:-1] + P[1:])*du)
    Po = np.where(u > 0, P/np.where(u > 0, u, 1.0), 0.0)
    rev = np.zeros_like(u); rev[:-1] = np.cumsum(0.5*(Po[:-1] + Po[1:])[::-1]*du)[::-1]
    pot = np.where(u > 0, cum/np.where(u > 0, u, 1.0), 0.0) + rev
    pot[0] = rev[0]
    return pot

def brus_pol_coeff(u, Pe, Ph, eps_in=EPS_STATIC, eps_out=2.0, lmax=200):
    """Convergent l>=1 Brus self-polarization coefficient for infinite-barrier neutral exciton."""
    C_pol = 0.0
    for l in range(1, lmax + 1):
        alpha_l = (eps_in - eps_out)*(l + 1.0)/(eps_in*l + eps_out*(l + 1.0))
        C_pol += 0.5*alpha_l*float(np.trapezoid((Pe + Ph)*(u**(2*l)), u))
    return C_pol

def rodina_ge(a_A, Ta0=-0.60, m_c0=0.116, E_p=19.0, E_g=EG_10K, Delta=DELTA_SO, g_c0=0.68):
    """Rodina, Efros & Alekseev (2003) PRB 67, 155312, Eqs. (3), (34), (37), (44)-(46) for 1Se g_s."""
    alp = alpha_param(m_c0, E_p, E_g, Delta)
    E0 = solve_e_Rodina(a_A, Ta0, 0, m_c0, E_p, E_g, Delta)
    im = inv_mc_E(E0, alp, E_p, E_g, Delta)
    phi = math.sqrt(E0/(HBAR2_OVER_2M0*im))*a_A
    u = np.linspace(1e-7, 1.0, 1000)
    Ic = float(np.trapezoid(u**2 * spherical_jn(0, phi*u)**2, u))
    Id = float((phi**2)*np.trapezoid(u**2 * spherical_jn(1, phi*u)**2, u))
    fac_v = (HBAR2_OVER_2M0/(E_p*a_A**2))*(alp - im)**2
    C0_sq = 1.0/(Ic + fac_v*Id)
    Pc = C0_sq*Ic
    Delta_g0 = (2.0/3.0)*E_p*Delta/(E_g*(E_g + Delta))
    g_star = g_c0 + Delta_g0
    Delta_gE = (2.0/3.0)*E_p*Delta/((E0 + E_g)*(E0 + E_g + Delta))
    gc_E = g_star - Delta_gE
    g0 = 2.0023
    bar_gs = g0 + Pc*(gc_E - g0)
    g_sur = (1.0/3.0)*Delta_gE*C0_sq*(spherical_jn(0, phi)**2)
    return bar_gs + g_sur, E0, Pc, g_sur

# Build high-accuracy splines in x = 1/a^2 (<1e-7 eV accuracy):
a_grid = np.geomspace(11.0, 62.0, 40)
x_grid = (10.0 / a_grid)**2
idx_sort = np.argsort(x_grid)
x_grid = x_grid[idx_sort]
a_grid = a_grid[idx_sort]
h6_1S_g, h6_2S_g, h6_1P_g = [], [], []
h8_1S_g, h8_2S_g, h8_1P_g = [], [], []
for a in a_grid:
    r6e = hole_roots(a, 'even', 2, False)
    r6o = hole_roots(a, 'odd',  1, False)
    r8e = hole_roots(a, 'even', 2, True)
    r8o = hole_roots(a, 'odd',  1, True)
    h6_1S_g.append(r6e[0]); h6_2S_g.append(r6e[1]); h6_1P_g.append(r6o[0])
    h8_1S_g.append(r8e[0]); h8_2S_g.append(r8e[1]); h8_1P_g.append(r8o[0])

sp_fn = lambda arr: (lambda a, s=CubicSpline(x_grid, arr): s((10.0/np.asarray(a))**2))
sp_h6_1S, sp_h6_2S, sp_h6_1P = sp_fn(h6_1S_g), sp_fn(h6_2S_g), sp_fn(h6_1P_g)
sp_h8_1S, sp_h8_2S, sp_h8_1P = sp_fn(h8_1S_g), sp_fn(h8_2S_g), sp_fn(h8_1P_g)

for a_chk in [14.545, 23.218, 40.436]:
    r_direct = hole_roots(a_chk, 'even', 2, False)
    assert abs(float(sp_h6_1S(a_chk)) - r_direct[0]) < 1e-6
    assert abs(float(sp_h6_2S(a_chk)) - r_direct[1]) < 1e-6

Eh6_1S = sp_h6_1S(a_exp)
Eh6_2S = sp_h6_2S(a_exp)
Eh6_1P = sp_h6_1P(a_exp)
Eh8_1S = sp_h8_1S(a_exp)
Eh8_2S = sp_h8_2S(a_exp)
Eh8_1P = sp_h8_1P(a_exp)

# Precompute 6-band hole radial wavefunctions & electrostatic potentials on all 36 radii:
u_grid = np.linspace(0.0, 1.0, 400)
R1_all, R2_all, Ph1_all, Ph2_all, V1_all, V2_all = [], [], [], [], [], []
for idx, a_A in enumerate(a_exp):
    _, r01, r21, rs1 = hole_radial_components(a_A, float(Eh6_1S[idx]), ngrid=400)
    _, r02, r22, rs2 = hole_radial_components(a_A, float(Eh6_2S[idx]), ngrid=400)
    ov = float(np.trapezoid(u_grid**2 * (r01*r02 + r21*r22 + rs1*rs2), u_grid))
    assert abs(ov) < 1e-4, f"Hole orthogonality failed: {ov}"
    p1 = u_grid**2 * (r01**2 + r21**2 + rs1**2)
    p2 = u_grid**2 * (r02**2 + r22**2 + rs2**2)
    R1_all.append((r01, r21, rs1)); R2_all.append((r02, r22, rs2))
    Ph1_all.append(p1); Ph2_all.append(p2)
    V1_all.append(radial_monopole_pot(u_grid, p1))
    V2_all.append(radial_monopole_pot(u_grid, p2))

Pe_inf = u_grid**2 * spherical_jn(0, math.pi*u_grid)**2
Pe_inf /= np.trapezoid(Pe_inf, u_grid)
Pe_unif = 3.0 * u_grid**2

# =============================================================================
# CHECK 1: EXPERIMENTAL BENCHMARKS & RODINA (2003) / GUPTA (2002) g-FACTOR
# =============================================================================
print("=" * 78)
print("CHECK 1: BENCHMARK REPRODUCTION (NB96 FIG. 6, RODINA FIG. 1a, GUPTA TABLE 1)")
print("=" * 78)
c0_exp, c1_exp, c2_exp, rms_q_exp = quad_fit(x_exp, E_exp)
ratio_exp = abs(c2_exp) / c1_exp
Ea_dd = 1.40*(a_nm + 2.34)/(a_nm + 0.60)
Eb_dd = 1.38*(a_nm + 2.26)/(a_nm + 0.37)
Ed_dd = 1.16*(a_nm + 4.76)/(a_nm + 0.83)
rms_dd = float(np.sqrt(np.mean((E_exp - Ea_dd)**2)))
r2_dd = float(1.0 - np.sum((E_exp - Ea_dd)**2)/np.sum((E_exp - np.mean(E_exp))**2))

print(f"NB96 Fig. 6 (N=36, a={a_exp.min():.2f}-{a_exp.max():.2f} A):")
print(f"  Quadratic fit: E(x) = {c0_exp:.4f} + {c1_exp:.4f}*x {c2_exp:+.4f}*x^2  (RMS = {rms_q_exp*1e3:.2f} meV)")
print(f"  Relative curvature |c2|/c1 = {ratio_exp:.4f} nm^2; c0 - Eg(10K) = {(c0_exp-EG_10K)*1e3:+.1f} meV")
print(f"  Agreement with Dijksman Table 1 (a): RMS = {rms_dd*1e3:.2f} meV, R^2 = {r2_dd:.5f}")
assert abs(c2_exp - (-2.7322)) < 0.001
assert r2_dd > 0.9994

a_r1 = math.sqrt(10000.0/70.0)
E_r1_m = solve_e_Rodina(a_r1, -0.60)
E_r1_0 = solve_e_Rodina(a_r1,  0.00)
E_r1_p = solve_e_Rodina(a_r1, +0.60)
print(f"Rodina (2003) Fig. 1(a) at 10000/a^2 = 70 (a in A; a = {a_r1:.3f} A):")
print(f"  E_1Se(Ta0=-0.6) = {E_r1_m:.4f} eV, E_1Se(Ta0=0) = {E_r1_0:.4f} eV, E_1Se(Ta0=+0.6) = {E_r1_p:.4f} eV")
assert 0.85 < E_r1_m < 0.865 and 1.26 < E_r1_0 < 1.27 and 1.575 < E_r1_p < 1.59

print("Gupta et al. (2002) Table 1 electron g_e vs Rodina (2003) Eqs. (3), (34), (37), (44)-(46):")
for Ta0_g in [0.0, -0.60, -1.20]:
    gs_vals = np.array([rodina_ge(D/2.0, Ta0_g)[0] for D in GUPTA_TABLE1[:, 0]])
    rms_g = float(np.sqrt(np.mean((gs_vals - GUPTA_TABLE1[:, 1])**2)))
    print(f"  Ta0 = {Ta0_g:+.2f} A: g_s = {np.round(gs_vals, 3).tolist()} | RMS = {rms_g:.4f}")
    if abs(Ta0_g + 0.60) < 1e-9:
        assert rms_g < 0.020

# =============================================================================
# CHECK 2: QUANTITATIVE REFUTATION OF RODINA (2003) & BOUNDARY-LENGTH MAPPING
# =============================================================================
print("\n" + "=" * 78)
print("CHECK 2: RODINA (2003) ZERO-FIT vs NB96 BASELINE & BOUNDARY-LENGTH EQUIVALENCE")
print("=" * 78)
Ee_nb96 = np.array([solve_e_NB96(a, 0, 8.9, 0.11, 17.5) for a in a_exp])
Ee_rod  = np.array([solve_e_Rodina(a, -0.60, 0, 0.116, 19.0) for a in a_exp])
Ee_inf  = np.array([solve_e_Rodina(a,  0.00, 0, 0.116, 19.0) for a in a_exp])

Ecoul_958 = -1.8*E2_EV_A/(EPS_STATIC*a_exp)
E_nb96_958 = EG_10K + Ee_nb96 + Eh6_1S + Ecoul_958
E_nb96_984 = EG_10K + Ee_nb96 + Eh6_1S - 1.8*E2_EV_A/(EPS_NB96_FIT*a_exp)
E_rod_958  = EG_10K + Ee_rod  + Eh6_1S + Ecoul_958
E_rod_984  = EG_10K + Ee_rod  + Eh6_1S - 1.8*E2_EV_A/(EPS_NB96_FIT*a_exp)
E_inf_958  = EG_10K + Ee_inf  + Eh6_1S + Ecoul_958

for name, arr in [
    ("Experiment NB96 Fig. 6",          E_exp),
    ("NB96 EMA (Ve=8.9, eps=9.58)",     E_nb96_958),
    ("NB96 EMA (Ve=8.9, eps=9.837)",    E_nb96_984),
    ("Rodina03 (Ta0=-0.60, eps=9.58)",  E_rod_958),
    ("Rodina03 (Ta0=-0.60, eps=9.837)", E_rod_984),
    ("InfBarrier (Ta0=0, eps=9.58)",    E_inf_958),
]:
    c0, c1, c2, _ = quad_fit(x_exp, arr)
    rms = float(np.sqrt(np.mean((arr - E_exp)**2)))*1e3
    max_e = float(np.max(np.abs(arr - E_exp)))*1e3
    print(f"  {name:<32}: c0={c0:.4f}, c1={c1:.4f}, c2={c2:+.4f}, |c2|/c1={abs(c2)/c1:.4f}, RMS={rms:6.2f} meV, max={max_e:6.2f} meV")

_, _, c2_nb96, _ = quad_fit(x_exp, E_nb96_958)
_, _, c2_rod,  _ = quad_fit(x_exp, E_rod_958)
rms_nb96 = float(np.sqrt(np.mean((E_nb96_958 - E_exp)**2)))*1e3
rms_rod  = float(np.sqrt(np.mean((E_rod_958  - E_exp)**2)))*1e3
assert abs(c2_rod) < abs(c2_nb96) < 0.30*abs(c2_exp)
assert rms_rod > rms_nb96 > 28.0

km_arr = np.sqrt((8.9 - Ee_nb96)/HBAR2_OVER_2M0)
Ta0_eff_arr = 1.0/(km_arr + 1.0/a_exp)
rel_var = (Ta0_eff_arr.max() - Ta0_eff_arr.min())/Ta0_eff_arr.mean()
print(f"Exact NB96->GBC mapping |Ta0|_eff = (km(Ee)+1/a)^-1 for Ve=8.9 eV:")
print(f"  Range over a in [14.54, 40.44] A: [{Ta0_eff_arr.min():.4f}, {Ta0_eff_arr.max():.4f}] A (variation = {rel_var*100:.2f}%)")
print(f"  Compare k_m(0)^-1 = {math.sqrt(HBAR2_OVER_2M0/8.9):.4f} A vs Rodina |Ta0| = 0.6000 A")
assert rel_var < 0.003

# Direct point check at D = 40 A (a = 20 A) & D = 38 A (a = 19 A):
E_nb_20 = float(np.interp(20.0, a_exp[::-1], E_exp[::-1]))
E_dd_20 = 1.40*(2.0 + 2.34)/(2.0 + 0.60)
E_rd_20 = EG_10K + solve_e_Rodina(20.0, -0.60) + float(sp_h6_1S(20.0)) - 1.8*E2_EV_A/(EPS_STATIC*20.0)
E_nb_19 = float(np.interp(19.0, a_exp[::-1], E_exp[::-1]))
E_rd_19 = EG_10K + solve_e_Rodina(19.0, -0.60) + float(sp_h6_1S(19.0)) - 1.8*E2_EV_A/(EPS_STATIC*19.0)
print(f"Direct point check: at D=40 A (a=20 A), NB96={E_nb_20:.4f} eV (Dijksman fit={E_dd_20:.4f} eV) > Rodina03={E_rd_20:.4f} eV ({(E_nb_20-E_rd_20)*1e3:+.1f} meV); "
      f"at D=38 A (a=19 A), NB96={E_nb_19:.4f} eV > Rodina03={E_rd_19:.4f} eV")
assert E_nb_20 > E_rd_20

# =============================================================================
# CHECK 3: ASYMPTOTICS, LOCAL CURVATURE CROSSOVER & SCANNED-DOMAIN BOUNDS
# =============================================================================
print("\n" + "=" * 78)
print("CHECK 3: ASYMPTOTIC EXPANSION, LOCAL d2E_e/dx2 CROSSOVER & SCANNED BOUNDS")
print("=" * 78)
m_c0_r, E_p_r = 0.116, 19.0
alp_r = alpha_param(m_c0_r, E_p_r)
inv_mc0_r = inv_mc_E(0.0, alp_r, E_p_r)
eta_r = -dinv_mc_E(0.0, E_p_r)/inv_mc0_r
E0_r = (HBAR2_OVER_2M0*1e-2)*inv_mc0_r*(math.pi**2)
lam0_r = 0.060*inv_mc0_r  # |Ta0| = 0.060 nm -> lam0 = 0.51724 nm

c_1   = E0_r
c_32  = -2.0*E0_r*lam0_r
c_2   = E0_r*(lam0_r**2) - eta_r*(E0_r**2)
c_52_kane = 6.0*eta_r*(E0_r**2)*lam0_r
c_52_rob  = (2.0*math.pi**2/3.0)*E0_r*(lam0_r**3)
c_52  = c_52_kane + c_52_rob
print(f"Exact asymptotic coefficients (Rodina params: E0={E0_r:.4f} eV*nm^2, eta={eta_r:.4f} eV^-1, lam0={lam0_r:.4f} nm):")
print(f"  c_1={c_1:+.4f}, c_3/2={c_32:+.4f}, c_2={c_2:+.4f} (Robin +{E0_r*lam0_r**2:.4f}, Kane {-eta_r*E0_r**2:+.4f})")
print(f"  c_5/2={c_52:+.4f} (Kane-Robin +6*eta*E0^2*lam0={c_52_kane:+.4f}, Robin s^3={c_52_rob:+.4f})")
print(f"  Note small-x second derivative: E_e''(Ta0=0, x->0) = -2*eta*E0^2 = {-2*eta_r*E0_r**2:.4f} eV*nm^4 (finite),")
print(f"  whereas for any Ta0<0, E_e''(x) ~ -(3/2)*E0*lam0*x^(-1/2) -> -infinity as x -> 0!")

xs_asym = np.array([1e-3, 3e-4, 1e-4, 3e-5])
res_over_x3 = []
for xv in xs_asym:
    Ee_v = solve_e_Rodina(10.0/math.sqrt(xv), -0.60)
    Ea_v = c_1*xv + c_32*(xv**1.5) + c_2*(xv**2) + c_52*(xv**2.5)
    res_over_x3.append((Ee_v - Ea_v)/(xv**3))
slope_c72, intercept_c3 = np.polyfit(np.sqrt(xs_asym), res_over_x3, 1)
max_lin_err = float(np.max(np.abs(np.array(res_over_x3) - (intercept_c3 + slope_c72*np.sqrt(xs_asym)))))
print(f"  Asymptotic residual check: (E_exact - E_asymp)/x^3 = {intercept_c3:.3f} {slope_c72:+.2f}*sqrt(x) (lin err = {max_lin_err:.4f})")
assert max_lin_err < 0.05

C_nm = HBAR2_OVER_2M0*1e-2
def exact_implicit_derivs(x, Ls_A, m_c0=m_c0_r, E_p=E_p_r):
    alp = alpha_param(m_c0, E_p)
    a_A = 10.0/math.sqrt(x)
    E = solve_e_Rodina(a_A, -Ls_A, 0, m_c0, E_p)
    im = inv_mc_E(E, alp, E_p)
    dim = dinv_mc_E(E, E_p)
    d2im = d2inv_mc_E(E, E_p)
    F = E/(C_nm*im)
    F1 = (im - E*dim)/(C_nm*im**2)
    F2 = (-E*d2im*im - 2.0*dim*(im - E*dim))/(C_nm*im**3)
    if Ls_A == 0.0:
        Ep = (math.pi**2)/F1
        Epp = -F2*(Ep**2)/F1
        return E, Ep, Epp
    Ls_nm = Ls_A/10.0
    phi = math.sqrt(F/x)
    sp, cp = math.sin(phi), math.cos(phi)
    h1 = (phi - sp*cp)/(sp**2)
    h2 = 2.0*(sp - phi*cp)/(sp**3)
    phi_E  = F1/(2.0*x*phi)
    phi_x  = -phi/(2.0*x)
    phi_EE = F2/(2.0*x*phi) - (F1**2)/(4.0*(x**2)*(phi**3))
    phi_Ex = -F1/(4.0*(x**2)*phi)
    phi_xx = 3.0*phi/(4.0*(x**2))
    R = 1.0/(Ls_nm*math.sqrt(x)*im)
    R_E  = -R*dim/im
    R_x  = -R/(2.0*x)
    R_EE = R*(2.0*(dim/im)**2 - d2im/im)
    R_Ex = R*dim/(2.0*x*im)
    R_xx = 3.0*R/(4.0*(x**2))
    G_E  = h1*phi_E - R_E
    G_x  = h1*phi_x - R_x
    G_EE = h2*(phi_E**2) + h1*phi_EE - R_EE
    G_Ex = h2*phi_E*phi_x + h1*phi_Ex - R_Ex
    G_xx = h2*(phi_x**2) + h1*phi_xx - R_xx
    Ep = -G_x/G_E
    Epp = -(G_xx + 2.0*G_Ex*Ep + G_EE*(Ep**2))/G_E
    return E, Ep, Epp

# Explicit two-regime check of local |d^2 E_e / dx^2| vs x (Request #1):
x_cross = brentq(lambda xv: exact_implicit_derivs(xv, 0.6)[2] - exact_implicit_derivs(xv, 0.0)[2], 0.05, 0.20)
a_cross = 10.0/math.sqrt(x_cross)
n_above_cross = int(np.sum(x_exp > x_cross))
print(f"Local curvature crossover |E_e''(-0.6)| == |E_e''(0)| at x* = {x_cross:.5f} nm^-2 (a* = {a_cross:.2f} A; {n_above_cross}/36 NB96 pts have x > x*):")
for xv, tag in [(0.01, "small x (a=100 A)"), (0.06116, "1st Fig.6 pt (40.4 A)"), (0.25, "mid Fig.6 (20.0 A)"), (0.47273, "last Fig.6 pt (14.5 A)")]:
    _, ep0, epp0 = exact_implicit_derivs(xv, 0.0)
    _, ep6, epp6 = exact_implicit_derivs(xv, 0.6)
    # Verify against finite differences
    dx = 1e-5
    vv = [solve_e_Rodina(10.0/math.sqrt(xv + k*dx), -0.6) for k in [-1, 0, 1]]
    fd2 = (vv[2] - 2.0*vv[1] + vv[0])/(dx**2)
    assert abs(epp6 - fd2) < 1e-4
    print(f"  x={xv:7.5f} [{tag:<22}]: |E''(0)|={abs(epp0):7.3f}, |E''(-0.6)|={abs(epp6):7.3f} eV*nm^4 (diff={abs(epp6)-abs(epp0):+7.3f})")
assert abs(exact_implicit_derivs(0.01, 0.6)[2]) > abs(exact_implicit_derivs(0.01, 0.0)[2])
assert abs(exact_implicit_derivs(0.06116, 0.6)[2]) > abs(exact_implicit_derivs(0.06116, 0.0)[2])
assert abs(exact_implicit_derivs(0.25, 0.6)[2]) < abs(exact_implicit_derivs(0.25, 0.0)[2])
assert abs(exact_implicit_derivs(0.47273, 0.6)[2]) < abs(exact_implicit_derivs(0.47273, 0.0)[2])

# Electron-only vs total quadratic fits across Ta0:
print("Electron-only E_e(x) vs total 1S3/2 1Se (eps=9.58) OLS quadratic fits on the 36-pt grid:")
for Ta0_v in [0.0, -0.3, -0.6, -1.0, -2.0, -5.0]:
    Ee_v = np.array([solve_e_Rodina(a, Ta0_v) for a in a_exp])
    _, c1e, c2e, _ = quad_fit(x_exp, Ee_v)
    _, c1t, c2t, _ = quad_fit(x_exp, EG_10K + Ee_v + Eh6_1S + Ecoul_958)
    print(f"  Ta0={Ta0_v:+.1f} A: E_e only c1={c1e:.4f}, c2={c2e:+.4f}, |c2|/c1={abs(c2e)/c1e:.4f} | total c1={c1t:.4f}, c2={c2t:+.4f}, |c2|/c1={abs(c2t)/c1t:.4f}")

# Monotonicity of total c2(Ta0) at fixed eps=9.58 over 101 points in [-5, 0] A:
Ta0_sweep = np.linspace(0.0, -5.0, 101)
Ve_sweep  = np.unique(np.concatenate([np.geomspace(0.8, 1000.0, 101), [8.9]]))
c2_prev = None
for Ta0_v in Ta0_sweep:
    Et_v = EG_10K + np.array([solve_e_Rodina(a, float(Ta0_v)) for a in a_exp]) + Eh6_1S + Ecoul_958
    _, _, c2_v, _ = quad_fit(x_exp, Et_v)
    if c2_prev is not None:
        assert c2_v >= c2_prev - 1e-10
    c2_prev = c2_v

# Numerical curvature bounds across scanned dielectric constant eps (fixed bulk parameters):
print("Scanned-domain numerical bounds on |c2|/c1 (101-pt sweeps, fixed bulk params, varying eps):")
bounds_by_eps = {}
for eps in [6.20, 9.58, 12.0, 15.0, 20.0, 1e12]:
    Ec_e = 0.0 if eps > 1e9 else -1.8*E2_EV_A/(eps*a_exp)
    mr_rd, mc2_rd, bt_rd, mrms_rd = 0.0, 0.0, 0.0, 1e9
    for Ta0_v in Ta0_sweep:
        Et = EG_10K + np.array([solve_e_Rodina(a, float(Ta0_v)) for a in a_exp]) + Eh6_1S + Ec_e
        _, c1, c2, _ = quad_fit(x_exp, Et)
        if c2 < 0 and abs(c2)/c1 > mr_rd:
            mr_rd = abs(c2)/c1; bt_rd = float(Ta0_v)
        if c2 < 0:
            mc2_rd = max(mc2_rd, abs(c2))
        mrms_rd = min(mrms_rd, float(np.sqrt(np.mean((Et - E_exp)**2)))*1e3)
    mr_nb, mc2_nb, bv_nb, mrms_nb = 0.0, 0.0, 0.0, 1e9
    for Ve_v in Ve_sweep:
        Et = EG_10K + np.array([solve_e_NB96(a, 0, float(Ve_v)) for a in a_exp]) + Eh6_1S + Ec_e
        _, c1, c2, _ = quad_fit(x_exp, Et)
        if c2 < 0 and abs(c2)/c1 > mr_nb:
            mr_nb = abs(c2)/c1; bv_nb = float(Ve_v)
        if c2 < 0:
            mc2_nb = max(mc2_nb, abs(c2))
        mrms_nb = min(mrms_nb, float(np.sqrt(np.mean((Et - E_exp)**2)))*1e3)
    bounds_by_eps[eps] = (mr_rd, mr_nb)
    etag = f"{eps:5.2f}" if eps < 1e9 else "  inf"
    print(f"  eps={etag}: Rodina max|c2|/c1={mr_rd:.4f} (Ta0={bt_rd:+.2f}A, max|c2|={mc2_rd:.4f}, minRMS={mrms_rd:5.2f}meV) | "
          f"NB96 max|c2|/c1={mr_nb:.4f} (Ve={bv_nb:5.2f}eV, max|c2|={mc2_nb:.4f}, minRMS={mrms_nb:5.2f}meV)")

max_ratio_rd_958, max_ratio_nb_958 = bounds_by_eps[9.58]
assert abs(max_ratio_rd_958 - 0.3731) < 0.001
assert abs(max_ratio_nb_958 - 0.3755) < 0.001
assert bounds_by_eps[20.0][0] > 0.405 and bounds_by_eps[20.0][1] > 0.413

# Free BOTH (Ta0, eps) in Rodina model:
res_rd_free = minimize(
    lambda p: 1e9 if (p[0] > 0 or p[0] < -3.0 or p[1] < 4.0 or p[1] > 25.0) else
    float(np.sqrt(np.mean((EG_10K + np.array([solve_e_Rodina(a, p[0]) for a in a_exp]) + Eh6_1S - 1.8*E2_EV_A/(p[1]*a_exp) - E_exp)**2)))*1e3,
    [-0.60, 9.58], method='Nelder-Mead'
)
Ta0_f, eps_f = res_rd_free.x
Et_rf = EG_10K + np.array([solve_e_Rodina(a, Ta0_f) for a in a_exp]) + Eh6_1S - 1.8*E2_EV_A/(eps_f*a_exp)
_, c1_rf, c2_rf, _ = quad_fit(x_exp, Et_rf)
print(f"Free (Ta0, eps) optimum: Ta0={Ta0_f:.3f} A, eps={eps_f:.2f} -> RMS={res_rd_free.fun:.2f} meV, c2={c2_rf:+.4f}, |c2|/c1={abs(c2_rf)/c1_rf:.4f}")
assert res_rd_free.fun > 25.0 and abs(abs(c2_rf)/c1_rf - 0.4039) < 0.002

# Gap-state-bearing Ta0 > 0 check (ruled out by E<0 gap states & g_e):
Et_pos = EG_10K + np.array([solve_e_Rodina(a, +0.60) for a in a_exp]) + Eh6_1S + Ecoul_958
_, c1_pos, c2_pos, _ = quad_fit(x_exp, Et_pos)
rms_pos = float(np.sqrt(np.mean((Et_pos - E_exp)**2)))*1e3
print(f"Unphysical gap-state branch Ta0=+0.60 A (eps=9.58): c1={c1_pos:.4f}, c2={c2_pos:+.4f}, |c2|/c1={abs(c2_pos)/c1_pos:.4f}, RMS={rms_pos:.1f} meV")

# Multi-parameter bulk-uncertainty box scan:
# mc0 in [0.10, 0.13], Ep in [16.5, 21.0], eps in [6.2, 20.0], reporting BOTH:
#   (a) 5 literature Luttinger sets (m_hh in [0.88, 1.67] m0)
#   (b) Full Cartesian corners of gamma1 in [1.70, 2.40] x gamma in [0.45, 0.70] (m_hh up to 3.33 m0 at (1.70, 0.70))
lit_holes = [
    ("NB96(2.04,0.58)",   2.04, 0.58),
    ("Heavy(1.70,0.55)",  1.70, 0.55),
    ("Light(2.40,0.65)",  2.40, 0.65),
    ("HiBeta(2.04,0.70)", 2.04, 0.70),
    ("LoBeta(2.04,0.45)", 2.04, 0.45),
]
cart_extra_holes = [
    ("Corner(1.70,0.45)", 1.70, 0.45),
    ("Corner(1.70,0.70)", 1.70, 0.70),
    ("Corner(2.40,0.45)", 2.40, 0.45),
    ("Corner(2.40,0.70)", 2.40, 0.70),
]
Eh_box = {tag: np.array([hole_roots(a, 'even', 1, False, g1, g)[0] for a in a_exp])
          for tag, g1, g in lit_holes + cart_extra_holes}
lit_hole_tags  = [t for t, _, _ in lit_holes]
cart_hole_tags = [t for t, _, _ in lit_holes + cart_extra_holes]

Ta0_box = [0.0, -0.2, -0.4, -0.6, -0.8, -1.0, -1.2, -1.5, -2.0, -3.0, -5.0]
Ve_box  = [0.8, 1.5, 2.0, 3.0, 4.0, 5.0, 6.5, 8.9, 15.0, 30.0, 1000.0]
Ee_rd_box = {(mc0, Ep, Ta0): np.array([solve_e_Rodina(a, Ta0, 0, mc0, Ep) for a in a_exp])
             for mc0 in [0.10, 0.11, 0.116, 0.13] for Ep in [16.5, 17.5, 19.0, 21.0] for Ta0 in Ta0_box}
Ee_nb_box = {(mc0, Ep, Ve): np.array([solve_e_NB96(a, 0, Ve, mc0, Ep) for a in a_exp])
             for mc0 in [0.10, 0.11, 0.116, 0.13] for Ep in [16.5, 17.5, 19.0, 21.0] for Ve in Ve_box}

def run_box_scan(Ee_dict, hole_tags, eps_list, mode):
    max_r, max_c2 = 0.0, 0.0
    cfg_r = None
    for eps in eps_list:
        Ec = -1.8*E2_EV_A/(eps*a_exp)
        for htag in hole_tags:
            Eh = Eh_box[htag]
            for key, Ee in Ee_dict.items():
                _, c1, c2, _ = quad_fit(x_exp, EG_10K + Ee + Eh + Ec)
                if c2 < 0:
                    r = abs(c2)/c1
                    if r > max_r:
                        max_r = r; cfg_r = (eps, htag, key, c1, c2)
                    if abs(c2) > max_c2:
                        max_c2 = abs(c2)
    # Continuous 1D refinement in BC parameter (Ta0 or log Ve) at the winning (eps, htag, mc0, Ep):
    eps_w, htag_w, (mc0_w, Ep_w, bc_w), _, _ = cfg_r
    Ec_w = -1.8*E2_EV_A/(eps_w*a_exp)
    Eh_w = Eh_box[htag_w]
    if mode == 'rodina':
        def neg_r(t):
            Ee = np.array([solve_e_Rodina(a, float(t), 0, mc0_w, Ep_w) for a in a_exp])
            _, c1, c2, _ = quad_fit(x_exp, EG_10K + Ee + Eh_w + Ec_w)
            return -(abs(c2)/c1) if c2 < 0 else 0.0
        lo, hi = max(-5.0, bc_w - 0.5), min(0.0, bc_w + 0.5)
        opt = minimize_scalar(neg_r, bounds=(lo, hi), method='bounded', options={'xatol': 1e-4})
        if -opt.fun > max_r:
            max_r = float(-opt.fun)
            cfg_r = (eps_w, htag_w, (mc0_w, Ep_w, round(float(opt.x), 3)), None, None)
    else:
        def neg_r(lv):
            Ee = np.array([solve_e_NB96(a, 0, math.exp(float(lv)), mc0_w, Ep_w) for a in a_exp])
            _, c1, c2, _ = quad_fit(x_exp, EG_10K + Ee + Eh_w + Ec_w)
            return -(abs(c2)/c1) if c2 < 0 else 0.0
        lo, hi = max(math.log(0.8), math.log(bc_w) - 0.8), min(math.log(1000.0), math.log(bc_w) + 0.8)
        opt = minimize_scalar(neg_r, bounds=(lo, hi), method='bounded', options={'xatol': 1e-4})
        if -opt.fun > max_r:
            max_r = float(-opt.fun)
            cfg_r = (eps_w, htag_w, (mc0_w, Ep_w, round(math.exp(float(opt.x)), 2)), None, None)
    return max_r, max_c2, cfg_r

mr_rd_l958, mc2_rd_l958, cfg_rd_l958 = run_box_scan(Ee_rd_box, lit_hole_tags,  [9.58], 'rodina')
mr_rd_l20,  mc2_rd_l20,  cfg_rd_l20  = run_box_scan(Ee_rd_box, lit_hole_tags,  [6.2, 9.58, 12.0, 15.0, 20.0], 'rodina')
mr_nb_l958, mc2_nb_l958, cfg_nb_l958 = run_box_scan(Ee_nb_box, lit_hole_tags,  [9.58], 'nb96')
mr_nb_l20,  mc2_nb_l20,  cfg_nb_l20  = run_box_scan(Ee_nb_box, lit_hole_tags,  [6.2, 9.58, 12.0, 15.0, 20.0], 'nb96')

mr_rd_c958, mc2_rd_c958, cfg_rd_c958 = run_box_scan(Ee_rd_box, cart_hole_tags, [9.58], 'rodina')
mr_rd_c20,  mc2_rd_c20,  cfg_rd_c20  = run_box_scan(Ee_rd_box, cart_hole_tags, [6.2, 9.58, 12.0, 15.0, 20.0], 'rodina')
mr_nb_c958, mc2_nb_c958, cfg_nb_c958 = run_box_scan(Ee_nb_box, cart_hole_tags, [9.58], 'nb96')
mr_nb_c20,  mc2_nb_c20,  cfg_nb_c20  = run_box_scan(Ee_nb_box, cart_hole_tags, [6.2, 9.58, 12.0, 15.0, 20.0], 'nb96')

max_ratio_lit_box  = max(mr_rd_l20, mr_nb_l20)
max_ratio_cart_box = max(mr_rd_c20, mr_nb_c20)
print("Multi-parameter bulk-uncertainty box scan (mc0 in [0.10,0.13], Ep in [16.5,21.0]):")
print("  [A] 5 literature Luttinger sets (m_hh in [0.88, 1.67] m0):")
print(f"    Rodina Ta0 in [-5,0], eps=9.58         : max|c2|/c1={mr_rd_l958:.4f}, max|c2|={mc2_rd_l958:.4f} (at eps={cfg_rd_l958[0]}, {cfg_rd_l958[1]}, {cfg_rd_l958[2]})")
print(f"    Rodina Ta0 in [-5,0], eps in [6.2,20]  : max|c2|/c1={mr_rd_l20:.4f}, max|c2|={mc2_rd_l20:.4f} (at eps={cfg_rd_l20[0]}, {cfg_rd_l20[1]}, {cfg_rd_l20[2]})")
print(f"    NB96   Ve in [0.8,1000], eps=9.58      : max|c2|/c1={mr_nb_l958:.4f}, max|c2|={mc2_nb_l958:.4f} (at eps={cfg_nb_l958[0]}, {cfg_nb_l958[1]}, {cfg_nb_l958[2]})")
print(f"    NB96   Ve in [0.8,1000], eps in [6.2,20]: max|c2|/c1={mr_nb_l20:.4f}, max|c2|={mc2_nb_l20:.4f} (at eps={cfg_nb_l20[0]}, {cfg_nb_l20[1]}, {cfg_nb_l20[2]})")
print("  [B] Full Cartesian box gamma1 in [1.70,2.40] x gamma in [0.45,0.70] (m_hh up to 3.33 m0 at (1.70,0.70)):")
print(f"    Rodina Ta0 in [-5,0], eps=9.58         : max|c2|/c1={mr_rd_c958:.4f}, max|c2|={mc2_rd_c958:.4f} (at eps={cfg_rd_c958[0]}, {cfg_rd_c958[1]}, {cfg_rd_c958[2]})")
print(f"    Rodina Ta0 in [-5,0], eps in [6.2,20]  : max|c2|/c1={mr_rd_c20:.4f}, max|c2|={mc2_rd_c20:.4f} (at eps={cfg_rd_c20[0]}, {cfg_rd_c20[1]}, {cfg_rd_c20[2]})")
print(f"    NB96   Ve in [0.8,1000], eps=9.58      : max|c2|/c1={mr_nb_c958:.4f}, max|c2|={mc2_nb_c958:.4f} (at eps={cfg_nb_c958[0]}, {cfg_nb_c958[1]}, {cfg_nb_c958[2]})")
print(f"    NB96   Ve in [0.8,1000], eps in [6.2,20]: max|c2|/c1={mr_nb_c20:.4f}, max|c2|={mc2_nb_c20:.4f} (at eps={cfg_nb_c20[0]}, {cfg_nb_c20[1]}, {cfg_nb_c20[2]})")
assert max_ratio_lit_box  < 0.47
assert max_ratio_cart_box < 0.52

# =============================================================================
# CHECK 4: 2S_{3/2}-1S_{3/2} DIAGNOSTIC WITH DIFFERENTIAL COULOMB & CI MIXING
# =============================================================================
print("\n" + "=" * 78)
print("CHECK 4: 2S_{3/2}1Se - 1S_{3/2}1Se DIAGNOSTIC (INCLUDING DIFFERENTIAL COULOMB)")
print("=" * 78)
dE_ba_exp = Eb_dd - Ea_dd
dE_da_exp = Ed_dd - Ea_dd
dE_ba_6b  = Eh6_2S - Eh6_1S
dE_ba_8b  = Eh8_2S - Eh8_1S
c0_bae, c1_bae, c2_bae, _ = quad_fit(x_exp, dE_ba_exp)
c0_ba6, c1_ba6, c2_ba6, _ = quad_fit(x_exp, dE_ba_6b)

def eval_coul_ba(Pe_list, eps=EPS_STATIC):
    dEc = np.zeros(len(a_exp))
    C1_a, C2_a = np.zeros(len(a_exp)), np.zeros(len(a_exp))
    for i, a_A in enumerate(a_exp):
        Pe = Pe_list[i]
        C1_a[i] = float(np.trapezoid(Pe * V1_all[i], u_grid))
        C2_a[i] = float(np.trapezoid(Pe * V2_all[i], u_grid))
        dEc[i] = (C1_a[i] - C2_a[i])*E2_EV_A/(eps*a_A)
    return dEc, C1_a, C2_a

# Build electron radial densities across all 36 points:
Pe_inf_list  = [Pe_inf for _ in a_exp]
Pe_unif_list = [Pe_unif for _ in a_exp]

def make_Pe_rod(Ta0, include_v=False):
    out = []
    for a_A in a_exp:
        Ee = solve_e_Rodina(a_A, Ta0)
        im = inv_mc_E(Ee, alp_r, 19.0)
        phi = math.sqrt(Ee/(HBAR2_OVER_2M0*im))*a_A
        if include_v:
            fac_v = (HBAR2_OVER_2M0/(19.0*a_A**2))*(alp_r - im)**2
            P = u_grid**2 * (spherical_jn(0, phi*u_grid)**2 + fac_v*(phi**2)*spherical_jn(1, phi*u_grid)**2)
        else:
            P = u_grid**2 * spherical_jn(0, phi*u_grid)**2
        out.append(P / np.trapezoid(P, u_grid))
    return out

alp_nb = alpha_param(0.11, 17.5)
def make_Pe_nb_interior(V_e):
    """Interior electron density normalized to TOTAL (interior + exterior tail) norm; exterior monopole cancels in C1-C2."""
    out = []
    for a_A in a_exp:
        Ee = solve_e_NB96(a_A, 0, V_e, 0.11, 17.5)
        im = inv_mc_E(Ee, alp_nb, 17.5)
        phi = math.sqrt(Ee/(HBAR2_OVER_2M0*im))*a_A
        ka = math.sqrt((V_e - Ee)/HBAR2_OVER_2M0)*a_A
        j0_u = spherical_jn(0, phi*u_grid)
        N_in = float(np.trapezoid(u_grid**2 * j0_u**2, u_grid))
        N_out = (float(spherical_jn(0, phi))**2) / (2.0*ka)
        out.append((u_grid**2 * j0_u**2) / (N_in + N_out))
    return out

Pe_rod06_list  = make_Pe_rod(-0.60, False)
Pe_rod06v_list = make_Pe_rod(-0.60, True)
Pe_rod50_list  = make_Pe_rod(-5.00, False)
Pe_nb89_list   = make_Pe_nb_interior(8.9)
Pe_nb20_list   = make_Pe_nb_interior(2.0)

dEc_inf,  C1_inf_a,  C2_inf_a  = eval_coul_ba(Pe_inf_list,  EPS_STATIC)
dEc_r06,  C1_r06_a,  C2_r06_a  = eval_coul_ba(Pe_rod06_list, EPS_STATIC)
dEc_r06v, _,         _         = eval_coul_ba(Pe_rod06v_list, EPS_STATIC)
dEc_r50,  _,         _         = eval_coul_ba(Pe_rod50_list, EPS_STATIC)
dEc_unif, _,         _         = eval_coul_ba(Pe_unif_list, EPS_STATIC)
dEc_nb89, _,         _         = eval_coul_ba(Pe_nb89_list, EPS_STATIC)
dEc_nb20, _,         _         = eval_coul_ba(Pe_nb20_list, EPS_STATIC)
dEc_inf62, _,        _         = eval_coul_ba(Pe_inf_list,  EPS_OPT)
dEc_r0662, _,        _         = eval_coul_ba(Pe_rod06_list, EPS_OPT)

# Two-state (2x2) Coulomb CI mixing between 1S_{3/2}1Se and 2S_{3/2}1Se (infinite-barrier 1Se):
Ve_inf_pot = radial_monopole_pot(u_grid, Pe_inf)
dE_ba_ci = np.zeros(len(a_exp))
dE_1S_ci_shift = np.zeros(len(a_exp))
C12_arr = np.zeros(len(a_exp))
for i, a_A in enumerate(a_exp):
    r01, r21, rs1 = R1_all[i]
    r02, r22, rs2 = R2_all[i]
    rho12 = u_grid**2 * (r01*r02 + r21*r22 + rs1*rs2)
    c12 = float(np.trapezoid(rho12 * Ve_inf_pot, u_grid))
    C12_arr[i] = abs(c12)
    sc = E2_EV_A / (EPS_STATIC * a_A)
    H2 = np.array([[Eh6_1S[i] - C1_inf_a[i]*sc, -c12*sc],
                   [-c12*sc, Eh6_2S[i] - C2_inf_a[i]*sc]])
    ev = np.linalg.eigvalsh(H2)
    dE_ba_ci[i] = ev[1] - ev[0]
    dE_1S_ci_shift[i] = ev[0] - (Eh6_1S[i] - C1_inf_a[i]*sc)

print(f"2S3/2 1Se - 1S3/2 1Se splitting dE_ba(x) across all 36 points:")
print(f"  {'Model':<38} {'c0':>7} {'c1':>7} {'c2':>8} {'|c2|/c1':>8} {'def_c2':>7} {'RMS(meV)':>9}")
for label, arr in [
    ("Experiment (Dijksman Tab.1 b-a)",       dE_ba_exp),
    ("6-band LK ONLY (no diff Coul)",         dE_ba_6b),
    ("6b LK + dEc(inf 1Se, eps=9.58)",        dE_ba_6b + dEc_inf),
    ("6b LK + 2x2 Coul CI (inf 1Se, 9.58)",   dE_ba_ci),
    ("6b LK + dEc(Rodina -0.60, eps=9.58)",   dE_ba_6b + dEc_r06),
    ("6b LK + dEc(Rodina -0.60 8b-v, 9.58)",  dE_ba_6b + dEc_r06v),
    ("6b LK + dEc(NB96 Ve=8.9 w/tail, 9.58)", dE_ba_6b + dEc_nb89),
    ("6b LK + dEc(NB96 Ve=2.0 w/tail, 9.58)", dE_ba_6b + dEc_nb20),
    ("6b LK + dEc(Rodina -5.00, eps=9.58)",   dE_ba_6b + dEc_r50),
    ("6b LK + dEc(Uniform Pe=3u^2, 9.58)",    dE_ba_6b + dEc_unif),
    ("6b LK + dEc(inf 1Se, eps=6.20 opt)",    dE_ba_6b + dEc_inf62),
    ("6b LK + dEc(Rodina -0.60, eps=6.20)",   dE_ba_6b + dEc_r0662),
    ("8b Kane hole ONLY",                     dE_ba_8b),
    ("8b Kane hole + dEc(inf 1Se, 9.58)",     dE_ba_8b + dEc_inf),
    ("8b Kane hole + dEc(Rodina -0.60,9.58)", dE_ba_8b + dEc_r06),
]:
    c0, c1, c2, _ = quad_fit(x_exp, arr)
    rms = float(np.sqrt(np.mean((arr - dE_ba_exp)**2)))*1e3
    defn = f"{abs(c2_bae)/abs(c2):6.2f}x" if c2 < 0 else "  SIGN!"
    print(f"  {label:<38} {c0:+7.4f} {c1:+7.4f} {c2:+8.4f} {abs(c2)/c1:8.4f} {defn:>7} {rms:9.2f}")

_, c1_inf_ba, c2_inf_ba, _ = quad_fit(x_exp, dE_ba_6b + dEc_inf)
_, c1_r06_ba, c2_r06_ba, _ = quad_fit(x_exp, dE_ba_6b + dEc_r06)
_, _, c2_ci_ba, _          = quad_fit(x_exp, dE_ba_ci)
_, _, c2_8b_inf, _         = quad_fit(x_exp, dE_ba_8b + dEc_inf)
assert abs(abs(c2_bae)/abs(c2_ba6) - 7.88) < 0.05
assert abs(abs(c2_bae)/abs(c2_inf_ba) - 3.76) < 0.05
assert abs(abs(c2_bae)/abs(c2_r06_ba) - 4.40) < 0.05
assert abs(abs(c2_bae)/abs(c2_ci_ba) - 3.68) < 0.05
assert c2_8b_inf > 0.0
print(f"  2x2 CI mixing details: |C12| in [{C12_arr.min():.4f}, {C12_arr.max():.4f}], 1S shift in [{dE_1S_ci_shift.min()*1e3:.2f}, {dE_1S_ci_shift.max()*1e3:.2f}] meV")

# Sweep ALL Ta0 in [-5, 0] A (51 pts) and Ve in [0.8, 1000] eV (25 pts) for 2S-1S curvature:
max_c2_ba_rd958 = max(abs(quad_fit(x_exp, dE_ba_6b + eval_coul_ba(make_Pe_rod(float(t)), EPS_STATIC)[0])[2])
                      for t in np.linspace(0.0, -5.0, 26))
max_c2_ba_nb958 = max(abs(quad_fit(x_exp, dE_ba_6b + eval_coul_ba(make_Pe_nb_interior(float(v)), EPS_STATIC)[0])[2])
                      for v in np.geomspace(0.8, 1000.0, 25))
print(f"  Scanned single-carrier electron BC max |c2(2S-1S)| at eps=9.58: Rodina={max_c2_ba_rd958:.4f} (min def={abs(c2_bae)/max_c2_ba_rd958:.2f}x), "
      f"NB96={max_c2_ba_nb958:.4f} (min def={abs(c2_bae)/max_c2_ba_nb958:.2f}x)")
assert abs(max_c2_ba_rd958 - abs(c2_inf_ba)) < 1e-4

# Exact positivity of V_1S(u) - V_2S(u) >= 0 across ALL 36 radii & electron-density bounds:
min_dV = min(float((V1_all[i] - V2_all[i]).min()) for i in range(len(a_exp)))
dV0_arr = np.array([float(V1_all[i][0] - V2_all[i][0]) for i in range(len(a_exp))])
dEc_delta0 = dV0_arr * E2_EV_A / (EPS_STATIC * a_exp)
_, _, c2_delta0, _ = quad_fit(x_exp, dE_ba_6b + dEc_delta0)
# LP illustrating why an arbitrary non-smooth monotone drop in dC_i can mathematically bend c2:
X_ols = np.column_stack([np.ones_like(x_exp), x_exp, x_exp**2])
w_c2 = np.linalg.pinv(X_ols)[2]
N = len(a_exp)
A_mono = np.zeros((N - 1, N))
for i in range(N - 1):
    A_mono[i, i + 1] = 1.0; A_mono[i, i] = -1.0
dC_inf_arr = C1_inf_a - C2_inf_a
res_lp = linprog(w_c2 * (E2_EV_A / (EPS_STATIC * a_exp)), A_ub=A_mono, b_ub=np.zeros(N - 1),
                 bounds=[(0.0, float(dC_inf_arr[i])) for i in range(N)])
c2_lp_mono = float(w_c2 @ dE_ba_6b + res_lp.fun)
print(f"  Pointwise positivity check: min(V_1S(u) - V_2S(u)) across all 36 radii = {min_dV:+.2e} (>= 0), max at u=0 in [{dV0_arr.min():.4f}, {dV0_arr.max():.4f}]")
print(f"  Small-dot (a=14.54 A) amplitude floor: bare 6b LK = {dE_ba_6b[-1]*1e3:.2f} meV vs exp = {dE_ba_exp[-1]*1e3:.2f} meV -> overshoot >= {(dE_ba_6b[-1]-dE_ba_exp[-1])*1e3:+.2f} meV for ANY spherical Pe>=0!")
print(f"  Point-electron at origin Pe=delta(0) (eps=9.58): c2 = {c2_delta0:+.4f} (def = {abs(c2_bae)/abs(c2_delta0):.2f}x)")
print(f"  Arbitrary monotone-leakage LP (0 <= dC_i <= dC_inf, eps=9.58): min c2 = {c2_lp_mono:+.4f} (demonstrating electron does not cancel identically)")
assert min_dV > -1e-12
assert (dE_ba_6b[-1] - dE_ba_exp[-1])*1e3 > 44.0

# 4-band Luttinger-Kohn root widening proof for why 8-band valence nonparabolicity fails:
print("4-band Luttinger-Kohn roots (j0(phi)j2(sqrt(beta)phi)+j2(phi)j0(sqrt(beta)phi)=0):")
phi_gaps = []
for beta in [0.275, 0.500, 0.700]:
    sb = math.sqrt(beta)
    f4 = lambda ph: spherical_jn(0, ph)*spherical_jn(2, sb*ph) + spherical_jn(2, ph)*spherical_jn(0, sb*ph)
    gg = np.linspace(2.5, 7.0, 500)
    vv = [f4(p) for p in gg]
    rts = []
    for i in range(len(gg)-1):
        if vv[i]*vv[i+1] < 0:
            rts.append(brentq(f4, gg[i], gg[i+1]))
            if len(rts) == 2: break
    gap = rts[1]**2 - rts[0]**2
    phi_gaps.append(gap)
    print(f"  beta={beta:.3f}: phi_1={rts[0]:.4f}, phi_2={rts[1]:.4f}, phi_2^2 - phi_1^2 = {gap:.4f}")
assert phi_gaps[0] < phi_gaps[1] < phi_gaps[2]

# Radius-independent Fig. 7 RMS & effective-radius inversion (with & without consistent 1st-order Coulomb):
sp_eNB_1S = sp_fn([solve_e_NB96(a, 0) for a in a_grid])
sp_eNB_1P = sp_fn([solve_e_NB96(a, 1) for a in a_grid])
sp_eRD_1S = sp_fn([solve_e_Rodina(a, -0.60, 0) for a in a_grid])
sp_eRD_1P = sp_fn([solve_e_Rodina(a, -0.60, 1) for a in a_grid])

# Splines for C1, C2 on a_grid:
C1i_g, C2i_g, C1r_g, C2r_g = [], [], [], []
u3 = np.linspace(0.0, 1.0, 300)
Pe_i3 = u3**2 * spherical_jn(0, math.pi*u3)**2; Pe_i3 /= np.trapezoid(Pe_i3, u3)
for idx_g, a in enumerate(a_grid):
    _, r01, r21, rs1 = hole_radial_components(a, h6_1S_g[idx_g], ngrid=300)
    _, r02, r22, rs2 = hole_radial_components(a, h6_2S_g[idx_g], ngrid=300)
    v1 = radial_monopole_pot(u3, u3**2 * (r01**2 + r21**2 + rs1**2))
    v2 = radial_monopole_pot(u3, u3**2 * (r02**2 + r22**2 + rs2**2))
    Ee_r = float(sp_eRD_1S(a))
    im_r = inv_mc_E(Ee_r, alp_r, 19.0)
    phi_r = math.sqrt(Ee_r/(HBAR2_OVER_2M0*im_r))*a
    Pe_r3 = u3**2 * spherical_jn(0, phi_r*u3)**2; Pe_r3 /= np.trapezoid(Pe_r3, u3)
    C1i_g.append(float(np.trapezoid(Pe_i3*v1, u3))); C2i_g.append(float(np.trapezoid(Pe_i3*v2, u3)))
    C1r_g.append(float(np.trapezoid(Pe_r3*v1, u3))); C2r_g.append(float(np.trapezoid(Pe_r3*v2, u3)))

sp_C1i, sp_C2i, sp_C1r, sp_C2r = sp_fn(C1i_g), sp_fn(C2i_g), sp_fn(C1r_g), sp_fn(C2r_g)

print("Radius-independent Fig. 7 RMS & effective-radius inversion (with vs without diff Coulomb):")
for tag, Ea_f, ba_f in [
    ("NB96 + 6b (const -1.8/a)",
     lambda a: EG_10K + float(sp_eNB_1S(a)) + float(sp_h6_1S(a)) - 1.8*E2_EV_A/(EPS_STATIC*a),
     lambda a: float(sp_h6_2S(a)) - float(sp_h6_1S(a))),
    ("NB96 + 8b (const -1.8/a)",
     lambda a: EG_10K + float(sp_eNB_1S(a)) + float(sp_h8_1S(a)) - 1.8*E2_EV_A/(EPS_STATIC*a),
     lambda a: float(sp_h8_2S(a)) - float(sp_h8_1S(a))),
    ("Rodina03 + 6b (const -1.8/a)",
     lambda a: EG_10K + float(sp_eRD_1S(a)) + float(sp_h6_1S(a)) - 1.8*E2_EV_A/(EPS_STATIC*a),
     lambda a: float(sp_h6_2S(a)) - float(sp_h6_1S(a))),
    ("Rodina03 + 6b + 1st-ord Coul (GBC e)",
     lambda a: EG_10K + float(sp_eRD_1S(a)) + float(sp_h6_1S(a)) - float(sp_C1r(a))*E2_EV_A/(EPS_STATIC*a),
     lambda a: float(sp_h6_2S(a)) - float(sp_h6_1S(a)) + (float(sp_C1r(a))-float(sp_C2r(a)))*E2_EV_A/(EPS_STATIC*a)),
    ("Rodina03 + 6b + 1st-ord Coul (inf e)",
     lambda a: EG_10K + float(sp_eRD_1S(a)) + float(sp_h6_1S(a)) - float(sp_C1i(a))*E2_EV_A/(EPS_STATIC*a),
     lambda a: float(sp_h6_2S(a)) - float(sp_h6_1S(a)) + (float(sp_C1i(a))-float(sp_C2i(a)))*E2_EV_A/(EPS_STATIC*a)),
]:
    a_inv = np.array([brentq(lambda a: Ea_f(a) - E, 11.1, 61.9) for E in Ea_dd])
    ba_p = np.array([ba_f(a) for a in a_inv])
    rms_f7 = float(np.sqrt(np.mean((ba_p - dE_ba_exp)**2)))*1e3
    a_ba0  = brentq(lambda a: ba_f(a) - dE_ba_exp[0],  11.1, 61.9)
    a_ba35 = brentq(lambda a: ba_f(a) - dE_ba_exp[35], 11.1, 61.9)
    print(f"  {tag:<38}: Fig7_RMS={rms_f7:5.2f} meV | 40.44A->a_a={a_inv[0]:5.2f}, a_ba={a_ba0:5.2f} | 14.54A->a_a={a_inv[35]:5.2f}, a_ba={a_ba35:5.2f}")

# Also verify 1P_{3/2}1Pe - 1S_{3/2}1Se effective-radius inversion (NB96 baseline):
da_nb_fn = lambda a: (float(sp_eNB_1P(a)) - float(sp_eNB_1S(a))) + (float(sp_h6_1P(a)) - float(sp_h6_1S(a))) + 0.1*E2_EV_A/(EPS_STATIC*a)
a_da0  = brentq(lambda a: da_nb_fn(a) - dE_da_exp[0],  11.1, 61.9)
a_da35 = brentq(lambda a: da_nb_fn(a) - dE_da_exp[35], 11.1, 61.9)
print(f"  NB96 1P-1S (d-a) effective-radius inversion: 40.44A -> a_da={a_da0:5.2f} A; 14.54A -> a_da={a_da35:5.2f} A")

# =============================================================================
# CHECK 5: MULTI-MECHANISM CURVATURE BUDGET (ALL CONTINUUM MECHANISMS)
# =============================================================================
print("\n" + "=" * 78)
print("CHECK 5: MULTI-MECHANISM CURVATURE BUDGET (CONTINUUM MECHANISMS)")
print("=" * 78)
# 36-point Brus spherical self-polarization (infinite-barrier neutral exciton, lmax=200):
Cpol_arr = np.array([brus_pol_coeff(u_grid, Pe_inf, Ph1_all[i]) for i in range(len(a_exp))])
E_brus = Cpol_arr * E2_EV_A / (EPS_STATIC * a_exp)

for idx in [0, 16, 35]:
    print(f"  a={a_exp[idx]:5.2f}A: C(1S,inf)={C1_inf_a[idx]:.4f}, C(1S,GBC)={C1_r06_a[idx]:.4f}, "
          f"C(2S,inf)={C2_inf_a[idx]:.4f}, C(2S,GBC)={C2_r06_a[idx]:.4f} | "
          f"dEc(inf)={dEc_inf[idx]*1e3:+.2f}, dEc(GBC)={dEc_r06[idx]*1e3:+.2f}meV | C_pol={Cpol_arr[idx]:.4f}, E_pol(inf)={E_brus[idx]*1e3:+.1f}meV")

dE_obs_ba_40 = (dE_ba_exp[0] - dE_ba_6b[0])*1e3
print(f"  Large-dot (40.44 A) 2S-1S offset: observed={dE_obs_ba_40:+.2f} meV vs dEc(inf)={dEc_inf[0]*1e3:+.2f} meV, dEc(GBC)={dEc_r06[0]*1e3:+.2f} meV")
assert abs(dEc_inf[0]*1e3 - dE_obs_ba_40) < 1.5 and abs(dEc_r06[0]*1e3 - dE_obs_ba_40) < 1.5

# Haken polaronic screening (eps0=9.58 -> eps_inf=6.20, hw_LO=26 meV):
r_pe = math.sqrt(HBAR2_OVER_2M0/(0.116*HW_LO))
r_ph = math.sqrt(HBAR2_OVER_2M0/(0.45*HW_LO))
print(f"  Haken polaron radii (hw_LO={HW_LO*1e3:.0f} meV): r_pe = {r_pe:.2f} A, r_ph = {r_ph:.2f} A")
u_h = np.linspace(1e-4, 1.0, 160)
P_j0 = u_h**2 * spherical_jn(0, math.pi*u_h)**2; P_j0 /= np.trapezoid(P_j0, u_h)
U1, U2 = np.meshgrid(u_h, u_h, indexing='ij')
W12 = np.outer(P_j0, P_j0)
du_h = u_h[1] - u_h[0]
I0_h = float(np.sum(W12 / np.maximum(U1, U2))*du_h*du_h)

def haken_coul(a_A):
    def iy(rp):
        mu = a_A/rp
        return float(np.sum(W12*(np.exp(-mu*np.abs(U1-U2)) - np.exp(-mu*(U1+U2)))/(2.0*mu*U1*U2))*du_h*du_h)
    return -(E2_EV_A/a_A)*(I0_h/EPS_STATIC + (1.0/EPS_OPT - 1.0/EPS_STATIC)*0.5*(iy(r_pe) + iy(r_ph)))

E_haken    = np.array([haken_coul(a) for a in a_exp])
Ecoul_1inf = -C1_inf_a * E2_EV_A / (EPS_STATIC * a_exp)
Ecoul_1gbc = -C1_r06_a * E2_EV_A / (EPS_STATIC * a_exp)

E_rod_c1i = EG_10K + Ee_rod + Eh6_1S + Ecoul_1inf
E_rod_c1g = EG_10K + Ee_rod + Eh6_1S + Ecoul_1gbc
E_rod_8b  = EG_10K + Ee_rod + Eh8_1S + Ecoul_958
E_rod_hk  = EG_10K + Ee_rod + Eh6_1S + E_haken
E_rod_br  = EG_10K + Ee_rod + Eh6_1S + Ecoul_958 + E_brus

# Unconstrained 2-carrier boundary softening (Ta0, da_h, eps):
res_2c = minimize(
    lambda p: 1e9 if (p[0] > 0 or p[0] < -3.0 or p[1] < 0 or p[1] > 15.0 or p[2] < 4.0 or p[2] > 25.0) else
    float(np.sqrt(np.mean((EG_10K + np.array([solve_e_Rodina(a, p[0]) for a in a_exp]) + sp_h6_1S(a_exp + p[1]) - 1.8*E2_EV_A/(p[2]*a_exp) - E_exp)**2)))*1e3,
    [-0.5, 2.0, 9.58], method='Nelder-Mead'
)
Ta0_2c, dah_2c, eps_2c = res_2c.x
E_2c = EG_10K + np.array([solve_e_Rodina(a, Ta0_2c) for a in a_exp]) + sp_h6_1S(a_exp + dah_2c) - 1.8*E2_EV_A/(eps_2c*a_exp)

print("\nTerm-by-term curvature decomposition on the 36-point NB96 grid:")
for tname, tarr in [
    ("Kane e (Ta0=0)",                  Ee_inf),
    ("Kane e + Rodina GBC (Ta0=-0.6)",  Ee_rod),
    ("6-band LK hole (1S3/2)",          Eh6_1S),
    ("8-band Kane hole (1S3/2)",        Eh8_1S),
    ("Coulomb -1.8e^2/(9.58 a)",        Ecoul_958),
    ("Coulomb -C1(inf)e^2/(9.58 a)",    Ecoul_1inf),
    ("Coulomb -C1(GBC)e^2/(9.58 a)",    Ecoul_1gbc),
    ("Haken Coulomb (9.58->6.20)",      E_haken),
    ("Brus self-pol (+C_pol(a)/a)",     E_brus),
]:
    tc0, tc1, tc2, _ = quad_fit(x_exp, tarr)
    print(f"  {tname:<32}: c0={tc0:+.4f}, c1={tc1:+.4f}, c2={tc2:+.4f}")

print("\nComplete curvature-budget summary (all evaluated on the 36-point NB96 grid):")
for label, arr in [
    ("0. Experiment (NB96 Fig. 6)",           E_exp),
    ("1. Inf-barrier Kane + 6b + Coul9.58",   E_inf_958),
    ("2. NB96 baseline (Ve=8.9 eV)",          E_nb96_958),
    ("3. Rodina03 GBC (Ta0=-0.60, -1.8/a)",   E_rod_958),
    ("3a. Rodina03 GBC (-C1_inf(a)/a)",       E_rod_c1i),
    ("3b. Rodina03 GBC (-C1_gbc(a)/a)",       E_rod_c1g),
    ("4. Rodina03 + 8b Kane hole",            E_rod_8b),
    ("5. Rodina03 + Haken screening",         E_rod_hk),
    ("6. Rodina03 + Brus self-pol (l<=200)",    E_rod_br),
    ("7. Best 2-carrier (Ta0,da_h,eps)",      E_2c),
]:
    c0, c1, c2, _ = quad_fit(x_exp, arr)
    rms = float(np.sqrt(np.mean((arr - E_exp)**2)))*1e3
    print(f"  {label:<38}: c0={c0:.4f}, c1={c1:.4f}, c2={c2:+.4f}, |c2|/c1={abs(c2)/c1:.4f}, RMS={rms:6.2f} meV")
print(f"  Best 2-carrier parameters: Ta0={Ta0_2c:.3f} A, da_h={dah_2c:.2f} A, eps={eps_2c:.2f}")
assert res_2c.fun > 20.0

print("  Elward & Chakraborty (2013, arXiv:1306.2110 Table 1) Wang-Zunger vs bulk eps_6.2:")
for D_nm, e_wz, e_62 in ELWARD_TABLE1:
    print(f"    D={D_nm:.2f} nm (a={D_nm*5:.2f} A): E_BE(WZ)={e_wz:.3f} eV, E_BE(6.2)={e_62:.3f} eV, diff={(e_wz-e_62)*1e3:+.1f} meV")

for tag, me, mh, eps in [("m_e=0.11, m_h=0.45, eps=9.58", 0.11, 0.45, 9.58),
                         ("m_e=0.11, m_hh=1.14, eps=9.58", 0.11, 1.14, 9.58)]:
    mu = me*mh/(me + mh)
    E_Ry = 13.605693*mu/(eps**2)
    print(f"  Kayanuma correlation ({tag}): E_corr = {-0.248*E_Ry*1e3:.2f} meV (a_B*={0.529177*eps/mu:.1f} A)")

Ea_nb_fn = lambda a: EG_10K + float(sp_eNB_1S(a)) + float(sp_h6_1S(a)) - 1.8*E2_EV_A/(EPS_STATIC*a)
a_eq_40 = a_exp[0]*(1.3**(1.0/3.0))
dE_prolate_bias = (Ea_nb_fn(a_eq_40) - Ea_nb_fn(a_exp[0]))*1e3
print(f"  Prolate (1+mu=1.3) minor-axis->equiv-sphere shift at a=40.44 A (a_eq={a_eq_40:.2f} A): {dE_prolate_bias:+.1f} meV")

# =============================================================================
# CHECK 6: CROSS-SIZING-CURVE SENSITIVITY AUDIT (HYPOTHESIS TEST)
# =============================================================================
print("\n" + "=" * 78)
print("CHECK 6: EMPIRICAL SIZING-CURVE SENSITIVITY (NB96 vs PENG 1998 vs YU 2003 vs JASIENIAK 2009)")
print("=" * 78)
dE_T = EG_10K - EG_300K  # +0.099 eV (300 K -> 10 K)

# 1. Peng (1998) / Dijksman & Dubertret (2013) Fig. 7 (arXiv:1311.5521):
E_peng_10K = 1.52*(a_nm/0.304 + 3.2)/(a_nm/0.304 + 0.5) + dE_T

# 2. Yu et al. (2003) Chem. Mater. 15, 2854 (verified verbatim via NCBI E-utilities PMC8461012):
def D_yu(lam):
    return (1.6122e-9)*lam**4 - (2.6575e-6)*lam**3 + (1.6242e-3)*lam**2 - 0.4277*lam + 41.57

# 3. Jasieniak et al. (2009) JPCC 113, 19468 (verified verbatim via NCBI E-utilities PMC10777003):
def D_jas(lam):
    return 59.60816 - 0.54736*lam + (1.8873e-3)*lam**2 - (2.85743e-6)*lam**3 + (1.62974e-9)*lam**4

E_yu_10K  = np.array([HC_EV_NM/brentq(lambda l: D_yu(l)  - 2.0*a/10.0, 460.0, 675.0) + dE_T for a in a_exp])
E_jas_10K = np.array([HC_EV_NM/brentq(lambda l: D_jas(l) - 2.0*a/10.0, 460.0, 675.0) + dE_T for a in a_exp])

for name, arr in [
    ("Norris & Bawendi (1996, 10K)",         E_exp),
    ("Peng (1998) / Dijksman Fig.7 (+99mV)", E_peng_10K),
    ("Yu et al. (2003, +99mV)",              E_yu_10K),
    ("Jasieniak et al. (2009, +99mV)",       E_jas_10K),
]:
    c0, c1, c2, _ = quad_fit(x_exp, arr)
    rms_rd_ds = float(np.sqrt(np.mean((E_rod_958 - arr)**2)))*1e3
    ratio = abs(c2)/c1
    print(f"  {name:<38}: c0={c0:.4f}, c1={c1:.4f}, c2={c2:+.4f}, |c2|/c1={ratio:.4f} "
          f"({ratio/max_ratio_nb_958:.2f}x fixed-9.58 / {ratio/max_ratio_lit_box:.2f}x lit-box / {ratio/max_ratio_cart_box:.2f}x cart-box), RMS_Rod03={rms_rd_ds:6.2f} meV")
    assert ratio > 1.80*max_ratio_nb_958
    assert ratio > 1.50*max_ratio_lit_box
    assert ratio > 1.34*max_ratio_cart_box

elapsed = time.perf_counter() - t0
print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED in {elapsed:.2f} s.")
print("=" * 78)
