#!/usr/bin/env python3
"""
Verification script for PC-000997 (Revision 1):
Explosion mechanisms behind the diversity of thermonuclear supernovae.

Self-contained (Python 3 stdlib, numpy, scipy only; no network calls).
Verifies:
  1. Official AME2020 nuclear energy releases (including 40Ca, 54Fe, 56Fe, 58Ni, 62Ni)
     and Theorem 3 zero-EC charge-conservation 58Ni ceiling vs. SNR 3C 397 & SN 2021aefx.
  2. Cancellation-free TOV + Salpeter-Coulomb CO white dwarf structure & M_EC,crit / M_Ch,GR.
  3. Exact 3D potential-theoretic Riesz-2 variational theorems:
       - Theorem 1A (universal 3D lower bound I >= 1/(3 pi), closed-form Phi_*(u), 3D clumpy check)
       - Theorem 1B (exact sharp finite-f_Ni lower bound I_inner >= (9/(40 pi)) H(f_Ni^{1/3})
         for f_Ni in (0, 1/4] proved analytically and numerically up to f_* = 0.3083, uniquely
         minimized by the uniform sphere; also verifies that 2-sphere mixtures beat the uniform
         sphere for large f_Ni >= 0.70, and reproduces the exact reviewer finite-f_Ni check)
       - Theorem 1C (central electron-capture hole bound I_shell >= (1-f_EC)(4-f_EC)/(12 pi))
       - Explicit unboundedness above of I at fixed (M_ej, E_kin) (no upper bound on t_0 from Thm 1)
       - Theorem 2 full nucleosynthetic hierarchy of lower bounds (DDC25 E_kin=1.18, Si/S/Ca IME mix,
         pure 40Ca, all 58Ni, and unconditional AME2020 zero-neutrino-loss 56Fe ceiling).
  4. Model-dependent 1D spherical Lagrangian hydrodynamic suites across all burning regimes
     (bare sub-M_Ch, He-shell double detonations, C/O & rho_NSE sensitivity, 3-stage M_Ch DDT,
     pure deflagrations with bound remnants), mesh convergence, and quantitative comparison
     against published explosion models (Kushnir et al. 2020, Blondin et al. 2013/2017/2018,
     Shen et al. 2018, Jeffery 1999 / W7, Seitenzahl et al. 2013, Fink et al. 2014).
  5. Exact logarithmic-derivative identity (Identity 4) evaluated on both our 1D hydro grids
     and published explosion grids, profile-dependent 03fg-like benchmarks (including exact
     quadrature zero-IME exponential 50.12 d at M_Ch,GR), Sharon & Kushnir (2020, 2025)
     transition-region gap diagnostics, and hybrid low-58Ni/high-t0 mass-excess estimate.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq
from scipy.special import dawsn, expi, exp1

# =============================================================================
# Physical Constants (CODATA 2018 / IAU, CGS)
# =============================================================================
c = 2.99792458e10          # cm s^-1
G = 6.67430e-8             # cm^3 g^-1 s^-2
hbar = 1.054571817e-27     # erg s
m_e = 9.1093837015e-28     # g
m_u = 1.66053906660e-24    # g
k_B = 1.380649e-16         # erg K^-1
a_rad = 7.56573325e-15     # erg cm^-3 K^-4
e_charge = 4.80320471257e-10  # esu
keV_to_erg = 1.602176634e-9
MeV_to_erg = 1.602176634e-6
M_sun = 1.98847e33         # g
day = 86400.0              # s
kappa_fid = 0.025          # cm^2 g^-1 (Swartz et al. 1995; Jeffery 1999; Wygoda et al. 2019)
kappa_hi = 0.027           # cm^2 g^-1 upper canonical value

A_ch = m_e**4 * c**5 / (24.0 * np.pi**2 * hbar**3)
B_ch = (m_e * c / hbar)**3 / (3.0 * np.pi**2)
C_M = 0.895929             # bcc Madelung constant (Salpeter 1961)

# =============================================================================
# Official AME2020 Atomic Mass Excesses in keV (Wang et al. 2021, mass_1.mas20)
# =============================================================================
Delta_keV = {
    '4He':   2424.91587,
    '12C':   0.0,
    '16O':  -4737.00217,
    '24Mg': -13933.578,
    '28Si': -21492.79711,
    '32S':  -26015.53714,
    '40Ca': -34846.402,
    '54Fe': -56254.615,
    '56Fe': -60607.163,
    '56Ni': -53907.649,
    '58Ni': -60228.871,
    '62Ni': -66746.440,
}
A_iso = {
    '4He': 4, '12C': 12, '16O': 16, '24Mg': 24, '28Si': 28, '32S': 32,
    '40Ca': 40, '54Fe': 54, '56Fe': 56, '56Ni': 56, '58Ni': 58, '62Ni': 62,
}

def dpn(iso):
    """Mass excess per nucleon in erg g^-1."""
    return (Delta_keV[iso] / A_iso[iso]) * keV_to_erg / m_u

def q_values_CO(X_C=0.5):
    """Exact AME2020 specific nuclear energy releases (erg g^-1) for C/O fuel."""
    q0 = X_C * dpn('12C') + (1.0 - X_C) * dpn('16O')
    q_Ni = q0 - dpn('56Ni')
    q_Si = q0 - dpn('28Si')
    q_S  = q0 - dpn('32S')
    q_Ca = q0 - dpn('40Ca')
    q_54Fe = q0 - dpn('54Fe')
    q_56Fe = q0 - dpn('56Fe')
    q_58Ni = q0 - dpn('58Ni')
    q_62Ni = q0 - dpn('62Ni')
    q_IME = 0.50 * q_Si + 0.35 * q_S + 0.15 * q_Ca
    q_Cburn = X_C * (dpn('12C') - dpn('24Mg'))  # carbon burns to 24Mg, oxygen unburned
    q_He_Ca = dpn('4He') - dpn('40Ca')
    q_He_Ni = dpn('4He') - dpn('56Ni')
    return {
        'Ni': q_Ni, 'Si': q_Si, 'S': q_S, 'Ca': q_Ca, 'IME': q_IME,
        '54Fe': q_54Fe, '56Fe': q_56Fe, '58Ni': q_58Ni, '62Ni': q_62Ni,
        'Cburn': q_Cburn, 'He_Ca': q_He_Ca, 'He_Ni': q_He_Ni,
    }

# =============================================================================
# Block 2 Helper: Relativistic Fermi + Salpeter Coulomb EOS & TOV Solver
# =============================================================================
def eos_CO_scalar(x, X_C=0.5, coulomb=True):
    Z23 = X_C * 6.0**(2.0/3.0) + (1.0 - X_C) * 8.0**(2.0/3.0)
    n_e = B_ch * x**3
    rho = 2.0 * m_u * n_e
    s = np.sqrt(1.0 + x**2)
    if x < 1e-2:
        f = (8.0/5.0)*x**5 - (4.0/7.0)*x**7 + (1.0/3.0)*x**9
        g = (12.0/5.0)*x**5 - (3.0/7.0)*x**7 + (1.0/6.0)*x**9
    else:
        f = x * (2.0 * x**2 - 3.0) * s + 3.0 * np.arcsinh(x)
        g = 8.0 * x**3 * (s - 1.0) - f
    P_e = A_ch * f
    u_e = A_ch * g
    dPe_dx = A_ch * 8.0 * x**4 / s
    if coulomb and x > 0.0:
        r_e = (3.0 / (4.0 * np.pi * n_e))**(1.0/3.0)
        u_C = -C_M * Z23 * (e_charge**2 / r_e) * n_e
        P_C = u_C / 3.0
        dPC_dx = 4.0 * P_C / x
    else:
        u_C = 0.0; P_C = 0.0; dPC_dx = 0.0
    return rho, P_e + P_C, u_e + u_C, dPe_dx + dPC_dx

def solve_wd_tov(rho_c, X_C=0.5, coulomb=True, gr=True):
    """Cancellation-free TOV/Newtonian hydrostatic CO WD solver."""
    x_c = (rho_c / (2.0 * m_u * B_ch))**(1.0/3.0)

    def rhs(r, y):
        m, x, E_bind, M_b = y
        if x <= 1e-6:
            return [0.0, 0.0, 0.0, 0.0]
        rho, P, u_int, dP_dx = eos_CO_scalar(x, X_C=X_C, coulomb=coulomb)
        if gr:
            eps = rho * c**2 + u_int
            dm_dr = 4.0 * np.pi * r**2 * (eps / c**2)
            eta = 2.0 * G * m / (r * c**2)
            dP_dr = -(G * (eps / c**2) * (1.0 + P / eps)
                      * (m + 4.0 * np.pi * r**3 * P / c**2)) / (r**2 * (1.0 - eta))
            sq = np.sqrt(1.0 - eta)
            dEb_dr = 4.0 * np.pi * r**2 * (u_int - rho * c**2 * eta / (sq * (1.0 + sq)))
            dMb_dr = 4.0 * np.pi * r**2 * rho / sq
        else:
            dm_dr = 4.0 * np.pi * r**2 * rho
            dP_dr = -G * m * rho / r**2
            dEb_dr = 4.0 * np.pi * r**2 * (u_int - G * m * rho / r)
            dMb_dr = dm_dr
        return [dm_dr, dP_dr / dP_dx, dEb_dr, dMb_dr]

    def surface(r, y):
        return y[1] - 1e-5
    surface.terminal = True
    surface.direction = -1

    r0 = 1e2
    rho0, _, u0, dP0 = eos_CO_scalar(x_c, X_C=X_C, coulomb=coulomb)
    m0 = (4.0/3.0) * np.pi * r0**3 * rho0
    x0 = x_c - (2.0*np.pi/3.0) * G * rho0**2 * r0**2 / dP0
    Eb0 = (4.0/3.0) * np.pi * r0**3 * u0 - (16.0/15.0) * np.pi**2 * G * rho0**2 * r0**5
    sol = solve_ivp(rhs, [r0, 5e9], [m0, x0, Eb0, m0], events=surface,
                    rtol=1e-11, atol=1e-13, max_step=5e6)
    r = sol.t
    x = sol.y[1]
    Eb = sol.y[2][-1]
    Mb = sol.y[3][-1]
    rho_arr = np.array([eos_CO_scalar(xi, X_C=X_C, coulomb=coulomb)[0] for xi in x])
    E_F_MeV = (np.sqrt(1.0 + x_c**2) - 1.0) * m_e * c**2 / MeV_to_erg
    return {
        'M_b': Mb / M_sun, 'R8': r[-1] / 1e8, 'E_bind': Eb / 1e51,
        'E_F_MeV': E_F_MeV, 'r': r, 'm': sol.y[3] / M_sun, 'rho': rho_arr,
    }

# =============================================================================
# Block 3 Helpers: Exact Riesz-2 Potentials, Finite-f_Ni H(a), Choquet Checks
# =============================================================================
def Phi_star_exact(u):
    """Exact closed-form Riesz-2 potential of the unique equilibrium measure rho_*(u)."""
    extra = np.where(u > np.sqrt(2.0), (np.maximum(u**2 - 2.0, 0.0))**1.5 / (6.0 * np.pi * np.maximum(u, 1e-30)), 0.0)
    return 1.0 / (2.0 * np.pi) - u**2 / (6.0 * np.pi) + extra

def Phi_star_quad(u):
    R = np.sqrt(2.0)
    C = 1.0 / np.pi**2
    if u == 0.0:
        return quad(lambda s: C * np.sqrt(max(0.0, R**2 - s**2)), 0.0, R, limit=200)[0]
    def ig(s):
        if abs(s - u) < 1e-14:
            return 0.0
        return s * C * np.sqrt(max(0.0, R**2 - s**2)) * np.log(abs((u + s) / (u - s))) / (2.0 * u)
    if u < R:
        return quad(ig, 0.0, u, limit=200, epsabs=1e-13, epsrel=1e-12)[0] + \
               quad(ig, u, R, limit=200, epsabs=1e-13, epsrel=1e-12)[0]
    return quad(ig, 0.0, R, limit=200, epsabs=1e-13, epsrel=1e-12)[0]

def H_unif(a):
    """
    Exact closed-form finite-core integral H(a) = (3/a^3) int_0^a x^2 h(x) dx
    for a in [0, 1], where h(x) = 1 + ((1-x^2)/(2x)) ln((1+x)/(1-x)).
    Gives I_inner[rho_unif; f] = (9/(40 pi)) H(f^{1/3}).
    """
    a = np.asarray(a, float)
    scalar = (a.ndim == 0)
    a1 = np.atleast_1d(a)
    out = np.empty_like(a1)
    small = a1 < 1e-4
    as_ = a1[small]
    out[small] = 2.0 - (2.0/5.0)*as_**2 - (2.0/35.0)*as_**4 - (2.0/105.0)*as_**6
    near1 = (~small) & (np.abs(a1 - 1.0) < 1e-12)
    out[near1] = 1.5
    mid = (~small) & (~near1)
    am = a1[mid]
    J = -0.25 * (1.0 - am**2)**2 * np.log((1.0 + am) / (1.0 - am)) + 0.5 * am - am**3 / 6.0
    out[mid] = 1.0 + 1.5 * J / am**3
    return float(out[0]) if scalar else out

def dH_da(a):
    """Exact analytical derivative H'(a) for a in (0, 1)."""
    if a < 1e-4:
        return -(4.0/5.0)*a - (8.0/35.0)*a**3
    L = np.log((1.0 + a) / (1.0 - a))
    J = -0.25 * (1.0 - a**2)**2 * L + 0.5 * a - a**3 / 6.0
    Jp = a * (1.0 - a**2) * L
    return 1.5 * Jp / a**3 - 4.5 * J / a**4

def I_unif_inner_exact(f):
    """Exact finite-f_Ni Theorem 1B lower bound (uniform sphere) = (9/(40 pi)) H(f^{1/3})."""
    if f <= 0.0:
        return 9.0 / (20.0 * np.pi)
    if f >= 1.0:
        return 27.0 / (80.0 * np.pi)
    return (9.0 / (40.0 * np.pi)) * H_unif(f**(1.0/3.0))

def Phi_sphere(u, R):
    x = u / R
    out = np.empty_like(x)
    small = x < 1e-4
    xs = x[small]
    out[small] = 2.0 - (2.0/3.0)*xs**2 - (2.0/15.0)*xs**4 - (2.0/35.0)*xs**6
    near1 = (~small) & (np.abs(x - 1.0) < 1e-8)
    out[near1] = 1.0
    large = x > 1e3
    xl = x[large]
    out[large] = (2.0/3.0)/xl**2 + (2.0/15.0)/xl**4
    mid = (~small) & (~near1) & (~large)
    xm = x[mid]
    out[mid] = 1.0 + ((1.0 - xm**2) / (2.0 * xm)) * np.log(np.abs((1.0 + xm) / (1.0 - xm)))
    return (3.0 / (8.0 * np.pi * R**2)) * out

def eval_I_inner_choquet_exact(w, R, f):
    """Exact piecewise Gauss-Legendre evaluation of I_inner[rho; f] for a Choquet mixture."""
    w = np.maximum(np.asarray(w, float), 0.0); w /= np.sum(w)
    R = np.asarray(R, float)
    R = R / np.sqrt((3.0 / 5.0) * np.sum(w * R**2))
    u_f = brentq(lambda u: float(np.sum(w * np.minimum(u / R, 1.0)**3)) - f, 0.0, float(np.max(R)), xtol=1e-13)
    pts = sorted([float(rk) for rk in R if 0.0 < rk < u_f])
    edges = [0.0] + pts + [u_f]
    xg, wg = np.polynomial.legendre.leggauss(24)
    total = 0.0
    for a, b in zip(edges[:-1], edges[1:]):
        if b - a < 1e-14:
            continue
        u = 0.5 * (b - a) * xg + 0.5 * (b + a)
        wu = 0.5 * (b - a) * wg
        dm_du = np.sum(w[None, :] * np.where(u[:, None] <= R[None, :], 3.0 * u[:, None]**2 / R[None, :]**3, 0.0), axis=1)
        Phi = np.sum(w[None, :] * Phi_sphere(u[:, None], R[None, :]), axis=1)
        total += float(np.sum(wu * dm_du * Phi))
    return total / f

def eval_I_shell_choquet(w, R, f_ec, f_ni):
    w = np.maximum(w, 0.0); w /= np.sum(w)
    R = R / np.sqrt((3.0 / 5.0) * np.sum(w * R**2))
    u = np.unique(np.concatenate([np.linspace(0.0, np.max(R), 400), R]))
    ratio = np.minimum(u[:, None] / R[None, :], 1.0)
    m = np.sum(w[None, :] * ratio**3, axis=1)
    Phi = np.sum(w[None, :] * Phi_sphere(u[:, None], R[None, :]), axis=1)
    m_hi = min(1.0, f_ec + f_ni)
    mg = np.linspace(f_ec, m_hi, 250)
    return float(np.trapezoid(np.interp(mg, m, Phi), mg) / (m_hi - f_ec))

def I_exp_inner_exact(f):
    """Exact I_inner[rho_exp; f] for rho_exp(u) = (a^3/(8 pi)) exp(-a u), a=sqrt(12),
    using closed-form Phi_exp(x) = (3/(4 pi x))[(1+x)e^{-x}Ei(x) + (1-x)e^{x}E_1(x)]."""
    if f >= 1.0:
        return 1.0 / (2.0 * np.pi)
    x_f = brentq(lambda x: 1.0 - np.exp(-x) * (1.0 + x + 0.5 * x**2) - f, 0.0, 50.0, xtol=1e-13)
    def Phi_exp(x):
        if x < 1e-8:
            return 1.5 / np.pi
        return (3.0 / (4.0 * np.pi * x)) * ((1.0 + x) * np.exp(-x) * expi(x) + (1.0 - x) * np.exp(x) * exp1(x))
    val, _ = quad(lambda x: 0.5 * x**2 * np.exp(-x) * Phi_exp(x), 0.0, x_f, epsabs=1e-14, epsrel=1e-13)
    return val / f

def compute_t0_and_I(v_edges, dm, X_Ni, E_kin, kappa=kappa_fid):
    N = len(dm)
    v_cell = 0.5 * (v_edges[:-1] + v_edges[1:])
    order = np.argsort(v_cell)
    vc = np.maximum(v_cell[order], 1e5)
    dm_s = dm[order]
    xni_s = X_Ni[order]
    dv_s = np.maximum(np.abs(v_edges[1:] - v_edges[:-1])[order], 1e5)
    M_tot = np.sum(dm_s)
    M_Ni = np.sum(dm_s * xni_s)
    u = vc[:, None]; s = vc[None, :]
    with np.errstate(divide='ignore', invalid='ignore'):
        K_mat = np.log(np.abs((u + s) / (u - s))) / (2.0 * u * s)
    for j in range(N):
        if j == 0 and order[0] == 0 and v_edges[0] < 1e-8 * v_edges[1]:
            K_mat[0, 0] = 9.0 / (4.0 * max(v_edges[1], 1e5)**2)
        else:
            K_mat[j, j] = (np.log(2.0 * vc[j] / dv_s[j]) + 1.5) / (2.0 * vc[j]**2)
    Phi_v = (1.0 / (4.0 * np.pi)) * (K_mat @ dm_s)
    t0_str = np.sqrt(kappa * np.sum(dm_s * xni_s * Phi_v) / max(M_Ni, 1e20)) / day
    t0_mix = np.sqrt(kappa * np.sum(dm_s * Phi_v) / M_tot) / day
    I_str = (t0_str * day)**2 * (2.0 * E_kin) / (kappa * M_tot**2)
    I_mix = (t0_mix * day)**2 * (2.0 * E_kin) / (kappa * M_tot**2)
    return t0_str, t0_mix, I_str, I_mix

def t0_days_analytic(M_Msun, E_foe, I_val, kappa=kappa_fid):
    return np.sqrt(kappa * (M_Msun * M_sun)**2 / (2.0 * E_foe * 1e51) * I_val) / day

def I_from_t0_days(M_Msun, E_foe, t0_d, kappa=kappa_fid):
    return (t0_d * day)**2 * (2.0 * E_foe * 1e51) / (kappa * (M_Msun * M_sun)**2)

# =============================================================================
# Block 4 Helpers: 1D Spherical Lagrangian Hydrodynamic Solver
# =============================================================================
def cold_eos_vec(rho, Z23):
    n_e = rho / (2.0 * m_u)
    x = np.cbrt(np.maximum(n_e, 1e-30) / B_ch)
    s = np.sqrt(1.0 + x**2)
    small = x < 1e-2
    f = np.empty_like(x); g = np.empty_like(x)
    if np.any(small):
        xs = x[small]
        f[small] = (8.0/5.0)*xs**5 - (4.0/7.0)*xs**7 + (1.0/3.0)*xs**9
        g[small] = (12.0/5.0)*xs**5 - (3.0/7.0)*xs**7 + (1.0/6.0)*xs**9
    big = ~small
    if np.any(big):
        xb = x[big]; sb = s[big]
        fb = xb * (2.0 * xb**2 - 3.0) * sb + 3.0 * np.arcsinh(xb)
        f[big] = fb
        g[big] = 8.0 * xb**3 * (sb - 1.0) - fb
    P_e = A_ch * f; u_e = A_ch * g
    r_e = np.cbrt(3.0 / (4.0 * np.pi * np.maximum(n_e, 1e-30)))
    u_C = -C_M * Z23 * (e_charge**2 / r_e) * n_e
    P_C = u_C / 3.0
    P_cold = np.maximum(P_e + P_C, 0.0)
    e_cold = (u_e + u_C) / np.maximum(rho, 1e-30)
    dP_dx = A_ch * 8.0 * x**4 / s + (4.0/3.0) * u_C / np.maximum(x, 1e-30)
    c2_cold = np.maximum(dP_dx * x / (3.0 * np.maximum(rho, 1e-30)), 0.0)
    return P_cold, e_cold, c2_cold

def full_eos_vec(rho, e_int, A_bar, Z23):
    P_cold, e_cold, c2_cold = cold_eos_vec(rho, Z23)
    u_th = np.maximum((e_int - e_cold) * rho, 0.0)
    n_ion = rho / (A_bar * m_u)
    c1 = 1.5 * n_ion * k_B
    T = np.minimum(u_th / np.maximum(c1, 1e-30), (u_th / a_rad)**0.25)
    for _ in range(7):
        T3 = T**3
        F = c1 * T + a_rad * T3 * T - u_th
        dF = c1 + 4.0 * a_rad * T3
        T = np.maximum(T - F / np.maximum(dF, 1e-30), 0.0)
    P_th = n_ion * k_B * T + (1.0 / 3.0) * a_rad * T**4
    P = P_cold + P_th
    gamma_th = np.where(u_th > 1e-20, 1.0 + P_th / np.maximum(u_th, 1e-30), 4.0/3.0)
    c_s = np.sqrt(c2_cold + gamma_th * P_th / np.maximum(rho, 1e-30))
    return P, T, c_s

def build_wd_mesh(rho_c, N=150, X_C=0.5):
    Z23 = X_C * 6.0**(2.0/3.0) + (1.0 - X_C) * 8.0**(2.0/3.0)
    def rhs(r, y):
        m, rho = y
        if rho <= 1e2:
            return [0.0, 0.0]
        _, _, c2 = cold_eos_vec(np.array([rho]), Z23)
        return [4.0*np.pi*r**2*rho, -G*m*rho / (r**2 * max(float(c2[0]), 1e10))]
    def surf(r, y):
        return y[1] - 1e3
    surf.terminal = True; surf.direction = -1
    r0 = 1e3; m0 = (4.0/3.0)*np.pi*r0**3*rho_c
    _, _, c20 = cold_eos_vec(np.array([rho_c]), Z23)
    rho0 = rho_c - (2.0*np.pi/3.0)*G*rho_c**2*r0**2 / float(c20[0])
    sol = solve_ivp(rhs, [r0, 5e9], [m0, rho0], events=surf, rtol=1e-10, atol=1e-12, max_step=5e6)
    r_c = np.concatenate([[0.0], sol.t]); m_c = np.concatenate([[0.0], sol.y[0]])
    M_tot = m_c[-1]
    s = np.linspace(0.0, 1.0, N + 1)
    m_edges = M_tot * (1.0 - (1.0 - s)**1.3)
    m_edges[0] = 0.0; m_edges[-1] = M_tot
    dm = np.diff(m_edges)
    r_edges = np.interp(m_edges, m_c, r_c); r_edges[0] = 0.0
    vol = (4.0/3.0)*np.pi*(r_edges[1:]**3 - r_edges[:-1]**3)
    rho = dm / vol
    _, e_cold, _ = cold_eos_vec(rho, Z23)
    return r_edges, m_edges, dm, rho, e_cold, M_tot, Z23

def run_subch(rho_c, M_He_Msun=0.0, He_burn_mode='Ca_half', X_C=0.5,
              rho_nse_mid=1.15e7, rho_ime_mid=2.5e6, N=150, t_end=25.0):
    r, m_edges, dm, rho, e_int, M_tot, Z23 = build_wd_mesh(rho_c, N=N, X_C=X_C)
    qv = q_values_CO(X_C)
    v = np.zeros(N + 1)
    A_bar0 = 1.0 / (X_C / 12.0 + (1.0 - X_C) / 16.0)
    A_bar = np.full(N, A_bar0)
    is_He = (M_tot - 0.5 * (m_edges[:-1] + m_edges[1:])) < M_He_Msun * M_sun
    A_bar[is_He] = 4.0

    dm_node = np.zeros(N + 1)
    dm_node[1:N] = 0.5 * (dm[:-1] + dm[1:]); dm_node[N] = 0.5 * dm[-1]
    E_bind = np.sum(dm * e_int) - np.sum(G * m_edges[1:] * dm_node[1:] / r[1:])

    burned = np.zeros(N, dtype=bool)
    X_Ni = np.zeros(N); X_IME = np.zeros(N)
    rho_init = rho.copy()
    E_nuc = 0.0

    def burn_co(rho_p):
        lr = np.log10(np.maximum(rho_p, 1.0))
        f_burn = 1.0 / (1.0 + np.exp(-(lr - np.log10(rho_ime_mid)) / 0.10))
        f_nse  = 1.0 / (1.0 + np.exp(-(lr - np.log10(rho_nse_mid)) / 0.12))
        x_ni = f_burn * f_nse
        x_ime = f_burn * (1.0 - f_nse)
        q_tot = x_ni * qv['Ni'] + x_ime * qv['IME']
        a_new = 1.0 / (x_ni / 56.0 + x_ime / 31.0 + (1.0 - f_burn) / A_bar0)
        return x_ni, x_ime, q_tot, a_new

    if M_He_Msun > 0.0 and np.any(is_He):
        he_idx = np.where(is_He)[0]
        if He_burn_mode == 'Ca_half':
            f_he = 0.50; q_he = f_he * qv['He_Ca']
            A_bar[he_idx] = 1.0 / (f_he / 40.0 + (1.0 - f_he) / 4.0)
        elif He_burn_mode == 'Ni_20':
            q_he = 0.20 * qv['He_Ni'] + 0.60 * qv['He_Ca']
            X_Ni[he_idx] = 0.20
            A_bar[he_idx] = 1.0 / (0.20 / 56.0 + 0.60 / 40.0 + 0.20 / 4.0)
        e_int[he_idx] += q_he
        E_nuc += np.sum(dm[he_idx] * q_he)
        burned[he_idx] = True
        core_ignited = False
    else:
        for j in range(3):
            xni, xime, qt, anew = burn_co(rho[j])
            X_Ni[j] = xni; X_IME[j] = xime; A_bar[j] = anew
            e_int[j] += qt; E_nuc += dm[j] * qt; burned[j] = True
        core_ignited = True

    t = 0.0; step = 0
    C_q = 2.0; C_l = 0.2; CFL = 0.35
    while t < t_end and step < 120000:
        P, T, c_s = full_eos_vec(rho, e_int, A_bar, Z23)
        if not core_ignited:
            if rho[0] > 1.25 * rho_init[0] or T[0] > 1.5e9 or t > 0.6:
                for j in range(3):
                    xni, xime, qt, anew = burn_co(rho[j])
                    X_Ni[j] = xni; X_IME[j] = xime; A_bar[j] = anew
                    e_int[j] += qt; E_nuc += dm[j] * qt; burned[j] = True
                core_ignited = True
                P, T, c_s = full_eos_vec(rho, e_int, A_bar, Z23)
        else:
            burned_co = burned & (~is_He)
            adj = np.zeros(N, dtype=bool)
            adj[1:] = burned_co[:-1]
            ignite = (~burned) & (~is_He) & adj & ((T > 1.8e9) | (rho > 1.25 * rho_init))
            if np.any(ignite):
                idx = np.where(ignite)[0]
                xni, xime, qt, anew = burn_co(np.maximum(rho_init[idx], rho[idx] * 0.7))
                X_Ni[idx] = xni; X_IME[idx] = xime; A_bar[idx] = anew
                e_int[idx] += qt; E_nuc += np.sum(dm[idx] * qt); burned[idx] = True
                P, T, c_s = full_eos_vec(rho, e_int, A_bar, Z23)

        dv = v[1:] - v[:-1]
        Q = np.where(dv < 0.0, C_q * rho * dv**2 - C_l * rho * c_s * dv, 0.0)
        P_tot = P + Q
        dr = r[1:] - r[:-1]
        dt = min(CFL * np.min(dr / np.maximum(c_s + np.abs(dv), 1e5)), t_end - t)
        if dt <= 0:
            break
        a_face = np.zeros(N + 1)
        a_face[1:N] = -4.0*np.pi*r[1:N]**2 * (P_tot[1:] - P_tot[:-1]) / dm_node[1:N] - G*m_edges[1:N]/r[1:N]**2
        a_face[N] = 4.0*np.pi*r[N]**2 * P_tot[N-1] / dm_node[N] - G*m_edges[N]/r[N]**2
        v_new = v + a_face * dt
        v_half = 0.5 * (v + v_new)
        r_new = r + v_half * dt
        vol_new = (4.0/3.0) * np.pi * (r_new[1:]**3 - r_new[:-1]**3)
        rho_new = dm / vol_new
        dV_force = 4.0 * np.pi * (r[1:]**2 * v_half[1:] - r[:-1]**2 * v_half[:-1]) * dt
        e_int = np.maximum(e_int - P_tot * dV_force / dm, cold_eos_vec(rho_new, Z23)[1])
        r = r_new; v = v_new; rho = rho_new; t += dt; step += 1

    E_kin = np.sum(0.5 * dm_node[1:] * v[1:]**2)
    E_int = np.sum(dm * e_int)
    E_grav = -np.sum(G * m_edges[1:] * dm_node[1:] / r[1:])
    E_err = (E_kin + E_int + E_grav - (E_bind + E_nuc)) / max(E_nuc, 1e48)
    v_cell = 0.5 * (v[:-1] + v[1:])
    r_cell = 0.5 * (r[:-1] + r[1:])
    v_rms = np.sqrt(2.0 * E_kin / M_tot)
    homol_err = np.sqrt(np.sum(dm * (v_cell - r_cell / t)**2) / M_tot) / v_rms
    t0_str, t0_mix, I_str, I_mix = compute_t0_and_I(v, dm, X_Ni, E_kin)
    return {
        'M_WD': M_tot / M_sun, 'M_Ni': np.sum(dm * X_Ni) / M_sun,
        'M_IME': np.sum(dm * X_IME) / M_sun, 'E_bind': E_bind / 1e51,
        'E_nuc': E_nuc / 1e51, 'E_kin': E_kin / 1e51, 'v_rms': v_rms / 1e8,
        't0_str': t0_str, 't0_mix': t0_mix, 'I_str': I_str, 'I_mix': I_mix,
        'E_err': E_err, 'homol_err': homol_err,
    }

def run_ddt_or_def(rho_c=2.5e9, rho_tr=2.0e7, alpha_def=0.045, N=180, t_end=35.0):
    r, m_edges, dm, rho, e_int, M_tot, Z23 = build_wd_mesh(rho_c, N=N, X_C=0.5)
    qv = q_values_CO(0.5)
    v = np.zeros(N + 1)
    A_bar = np.full(N, 13.7142857)
    dm_node = np.zeros(N + 1)
    dm_node[1:N] = 0.5 * (dm[:-1] + dm[1:]); dm_node[N] = 0.5 * dm[-1]
    E_bind = np.sum(dm * e_int) - np.sum(G * m_edges[1:] * dm_node[1:] / r[1:])

    burned = np.zeros(N, dtype=bool)
    X_Ni = np.zeros(N); X_EC = np.zeros(N); X_IME = np.zeros(N)
    E_nuc = 0.0

    def burn_3stage(rho_now, is_def=False):
        lr = np.log10(max(rho_now, 1.0))
        f_cb = 1.0 / (1.0 + np.exp(-(lr - 5.70) / 0.12))
        f_im = 1.0 / (1.0 + np.exp(-(lr - 6.40) / 0.12))
        f_ns = 1.0 / (1.0 + np.exp(-(lr - 7.06) / 0.12))
        f_ec = (1.0 / (1.0 + np.exp(-(lr - 8.55) / 0.18))) if is_def else 0.0
        x_nse = f_cb * f_im * f_ns
        x_ec = x_nse * f_ec
        x_ni = x_nse * (1.0 - f_ec)
        x_ime = f_cb * f_im * (1.0 - f_ns)
        x_cb = f_cb * (1.0 - f_im)
        x_co = 1.0 - f_cb
        q_tot = x_ni * qv['Ni'] + x_ec * (0.92 * qv['Ni']) + x_ime * qv['IME'] + x_cb * qv['Cburn']
        ab = 1.0 / (x_nse / 56.0 + x_ime / 31.0 + x_cb / 19.2 + x_co / 13.7142857)
        return x_ni, x_ec, x_ime, q_tot, ab

    xni, xec, xime, qt, ab = burn_3stage(rho[0], is_def=True)
    X_Ni[0] = xni; X_EC[0] = xec; X_IME[0] = xime; A_bar[0] = ab
    e_int[0] += qt; E_nuc += dm[0] * qt; burned[0] = True
    j_flame = 1; r_flame = r[1]
    ddt_triggered = False; pure_def = (rho_tr <= 0.0); rho_at_ddt = None

    t = 0.0; step = 0
    C_q = 2.0; C_l = 0.2; CFL = 0.35
    while t < t_end and step < 180000:
        P, T, c_s = full_eos_vec(rho, e_int, A_bar, Z23)
        dv = v[1:] - v[:-1]
        Q = np.where(dv < 0.0, C_q * rho * dv**2 - C_l * rho * c_s * dv, 0.0)
        P_tot = P + Q
        dr = r[1:] - r[:-1]
        dt = min(CFL * np.min(dr / np.maximum(c_s + np.abs(dv), 1e5)), t_end - t)
        if dt <= 0:
            break

        if not ddt_triggered:
            if j_flame < N:
                if (not pure_def) and rho[j_flame] <= rho_tr:
                    ddt_triggered = True
                    rho_at_ddt = rho.copy()
                else:
                    r_flame += (v[j_flame] + alpha_def * c_s[j_flame]) * dt
                    while j_flame < N and r_flame >= r[j_flame + 1]:
                        if (not pure_def) and rho[j_flame] <= rho_tr:
                            ddt_triggered = True
                            rho_at_ddt = rho.copy()
                            break
                        if pure_def and rho[j_flame] < 1.5e7:
                            j_flame = N
                            break
                        xni, xec, xime, qt, ab = burn_3stage(rho[j_flame], is_def=True)
                        X_Ni[j_flame] = xni; X_EC[j_flame] = xec; X_IME[j_flame] = xime
                        A_bar[j_flame] = ab; e_int[j_flame] += qt; E_nuc += dm[j_flame] * qt
                        burned[j_flame] = True; j_flame += 1
        elif not pure_def:
            if j_flame < N and not burned[j_flame]:
                xni, xec, xime, qt, ab = burn_3stage(rho[j_flame], is_def=False)
                X_Ni[j_flame] = xni; X_EC[j_flame] = xec; X_IME[j_flame] = xime
                A_bar[j_flame] = ab; e_int[j_flame] += qt; E_nuc += dm[j_flame] * qt
                burned[j_flame] = True; j_flame += 1
            else:
                adj = np.zeros(N, dtype=bool); adj[1:] = burned[:-1]
                ignite = (~burned) & adj & ((T > 1.8e9) | (rho > 1.22 * rho_at_ddt))
                if np.any(ignite):
                    for idx in np.where(ignite)[0]:
                        xni, xec, xime, qt, ab = burn_3stage(rho_at_ddt[idx], is_def=False)
                        X_Ni[idx] = xni; X_EC[idx] = xec; X_IME[idx] = xime
                        A_bar[idx] = ab; e_int[idx] += qt; E_nuc += dm[idx] * qt
                        burned[idx] = True
            P, T, c_s = full_eos_vec(rho, e_int, A_bar, Z23)
            Q = np.where(dv < 0.0, C_q * rho * dv**2 - C_l * rho * c_s * dv, 0.0)
            P_tot = P + Q

        a_face = np.zeros(N + 1)
        a_face[1:N] = -4.0*np.pi*r[1:N]**2 * (P_tot[1:] - P_tot[:-1]) / dm_node[1:N] - G*m_edges[1:N]/r[1:N]**2
        a_face[N] = 4.0*np.pi*r[N]**2 * P_tot[N-1] / dm_node[N] - G*m_edges[N]/r[N]**2
        v_new = v + a_face * dt
        v_half = 0.5 * (v + v_new)
        r_new = r + v_half * dt
        vol_new = (4.0/3.0) * np.pi * (r_new[1:]**3 - r_new[:-1]**3)
        rho_new = dm / vol_new
        dV_force = 4.0 * np.pi * (r[1:]**2 * v_half[1:] - r[:-1]**2 * v_half[:-1]) * dt
        e_int = np.maximum(e_int - P_tot * dV_force / dm, cold_eos_vec(rho_new, Z23)[1])
        r = r_new; v = v_new; rho = rho_new; t += dt; step += 1

    v_cell = 0.5 * (v[:-1] + v[1:])
    r_cell = 0.5 * (r[:-1] + r[1:])
    m_cell = 0.5 * (m_edges[:-1] + m_edges[1:])
    e_spec_tot = 0.5 * v_cell**2 + e_int - G * m_cell / r_cell
    unbound = (e_spec_tot > 0.0) & (v_cell > 0.0)
    M_ej = np.sum(dm[unbound])
    M_rem = M_tot - M_ej
    E_kin_all = np.sum(0.5 * dm_node[1:] * v[1:]**2)
    E_int_all = np.sum(dm * e_int)
    E_grav_all = -np.sum(G * m_edges[1:] * dm_node[1:] / r[1:])
    E_err = (E_kin_all + E_int_all + E_grav_all - (E_bind + E_nuc)) / max(E_nuc, 1e48)
    E_kin = np.sum(0.5 * dm[unbound] * v_cell[unbound]**2)
    M_Ni = np.sum(dm[unbound] * X_Ni[unbound])
    M_EC = np.sum(dm * X_EC)
    M_IME = np.sum(dm[unbound] * X_IME[unbound])
    if M_ej > 0.05 * M_sun and M_Ni > 0.005 * M_sun and E_kin > 1e48:
        idx_u = np.where(unbound)[0]
        v_u_edges = np.concatenate([[v[idx_u[0]]], v[idx_u + 1]])
        t0_str, t0_mix, I_str, I_mix = compute_t0_and_I(v_u_edges, dm[unbound], X_Ni[unbound], E_kin)
    else:
        t0_str = t0_mix = I_str = I_mix = np.nan
    v_rms = np.sqrt(2.0 * E_kin / max(M_ej, 1e30)) / 1e8
    return {
        'M_WD': M_tot / M_sun, 'M_ej': M_ej / M_sun, 'M_rem': M_rem / M_sun,
        'M_Ni': M_Ni / M_sun, 'M_EC': M_EC / M_sun, 'M_IME': M_IME / M_sun,
        'E_nuc': E_nuc / 1e51, 'E_bind': E_bind / 1e51, 'E_kin': E_kin / 1e51,
        'v_rms': v_rms, 't0_str': t0_str, 't0_mix': t0_mix,
        'I_str': I_str, 'I_mix': I_mix, 'E_err': E_err,
    }


def main():
    t0_wall = time.time()
    print("=" * 84)
    print("PC-000997 VERIFICATION SUITE (REV 1): THERMONUCLEAR SUPERNOVA EXPLOSION REGIMES")
    print("=" * 84)

    # -------------------------------------------------------------------------
    # BLOCK 1: Official AME2020 Nuclear Energetics & Theorem 3 Zero-EC Ceiling
    # -------------------------------------------------------------------------
    print("\n[BLOCK 1] AME2020 Nuclear Energetics & Zero-EC Charge-Conservation Bound (Theorem 3)")
    for X_C in [0.30, 0.50, 0.70]:
        qv = q_values_CO(X_C)
        print(f"  X_C={X_C:.2f}: q_Ni56={qv['Ni']*M_sun/1e51:.4f}, q_Si={qv['Si']*M_sun/1e51:.4f}, "
              f"q_IME={qv['IME']*M_sun/1e51:.4f}, q_Ca40={qv['Ca']*M_sun/1e51:.4f}, "
              f"q_58Ni={qv['58Ni']*M_sun/1e51:.4f}, q_56Fe={qv['56Fe']*M_sun/1e51:.4f} foe/Msun")
    qv50 = q_values_CO(0.50)
    qv30 = q_values_CO(0.30)
    qv70 = q_values_CO(0.70)
    print(f"  4He     : q(He->Ca40)={qv50['He_Ca']*M_sun/1e51:.4f}, "
          f"q(He->Ni56)={qv50['He_Ni']*M_sun/1e51:.4f} foe/Msun")
    print(f"  Stable IGE (X_C=0.50, zero nu-loss): q_54Fe={qv50['54Fe']*M_sun/1e51:.4f}, "
          f"q_58Ni={qv50['58Ni']*M_sun/1e51:.4f}, q_56Fe={qv50['56Fe']*M_sun/1e51:.4f}, "
          f"q_62Ni={qv50['62Ni']*M_sun/1e51:.4f} foe/Msun")
    assert abs(qv50['Ni'] * M_sun / 1e51 - 1.5629) < 2e-4
    assert abs(qv50['Ca'] * M_sun / 1e51 - 1.3874) < 2e-4
    assert abs(qv50['56Fe'] * M_sun / 1e51 - 1.7924) < 2e-4
    assert qv50['56Fe'] > qv50['62Ni'] > qv50['54Fe'] > qv50['58Ni'] > qv50['Ni'] > qv50['Ca'] > qv50['IME']

    X22_solar = 0.015
    ni58_ceil_solar = (29.0 / 11.0) * X22_solar
    print(f"  Zero-EC ceiling (Theorem 3): M_58Ni/M_NSE <= (29/11)*X_22Ne = {ni58_ceil_solar:.4f} "
          f"at X_22Ne={X22_solar:.3f} (Z=Z_sun)")
    # SNR 3C 397 (Yamaguchi+2015, arXiv:1502.04255): Ni/Fe = 0.11-0.24 by mass
    r_3c397_lo = 0.11 / (1.0 + 0.11)
    r_3c397_hi = 0.24 / (1.0 + 0.24)
    print(f"  SNR 3C 397 (Yamaguchi+2015, Ni/Fe in [0.11, 0.24]): M_58Ni/M_NSE in [{r_3c397_lo:.4f}, {r_3c397_hi:.4f}] "
          f"-> {r_3c397_lo/ni58_ceil_solar:.2f}-{r_3c397_hi/ni58_ceil_solar:.2f}x solar-Z zero-EC ceiling")
    # SN 2021aefx (DerKacy+2023, arXiv:2301.03647): model-inferred ~0.06 Msun stable Ni, normal M_56Ni ~ 0.60-0.65 Msun
    r_21aefx_hi = 0.060 / 0.660
    r_21aefx_lo = 0.060 / 0.760
    print(f"  SN 2021aefx (DerKacy+2023, M_58Ni~0.06, M_NSE in [0.66, 0.76] Msun): M_58Ni/M_NSE in [{r_21aefx_lo:.4f}, {r_21aefx_hi:.4f}] "
          f"-> requires Z >= {r_21aefx_lo/ni58_ceil_solar:.2f}-{r_21aefx_hi/ni58_ceil_solar:.2f} Z_sun without EC")
    assert ni58_ceil_solar < 0.040
    assert r_3c397_lo > 2.5 * ni58_ceil_solar
    assert r_21aefx_lo > 1.99 * ni58_ceil_solar

    # -------------------------------------------------------------------------
    # BLOCK 2: Cancellation-Free TOV + Salpeter-Coulomb CO WD Structure
    # -------------------------------------------------------------------------
    print("\n[BLOCK 2] TOV + Salpeter-Coulomb CO White Dwarf Structure (X_C=0.50)")
    print(f"  {'rho_c (g/cm3)':>13s} {'M_b (Msun)':>10s} {'R (1e8 cm)':>10s} {'E_bind (foe)':>12s} {'E_F,c (MeV)':>11s}")
    wd_table = {}
    for rc in [1.0e7, 1.5e7, 2.0e7, 3.0e7, 5.0e7, 1.0e8, 2.0e8, 5.0e8, 1.0e9, 2.0e9, 3.0e9, 5.0e9, 1.0e10, 2.0e10]:
        w = solve_wd_tov(rc, X_C=0.50, coulomb=True, gr=True)
        wd_table[rc] = w
        print(f"  {rc:13.2e} {w['M_b']:10.4f} {w['R8']:10.4f} {w['E_bind']:12.4f} {w['E_F_MeV']:11.4f}")
    M_EC_crit = wd_table[2.0e8]['M_b']
    M_Ch_GR = wd_table[2.0e10]['M_b']
    M_Ch_3e9 = wd_table[3.0e9]['M_b']
    Eb_3e9 = abs(wd_table[3.0e9]['E_bind'])
    Eb_2e10 = abs(wd_table[2.0e10]['E_bind'])
    assert abs(M_EC_crit - 1.2169) < 5e-4
    assert abs(M_Ch_GR - 1.3819) < 5e-4
    print(f"  Verified: M_EC,crit (rho_c=2e8) = {M_EC_crit:.4f} Msun (E_F={wd_table[2.0e8]['E_F_MeV']:.4f} MeV); "
          f"M_Ch,GR (rho_c=2e10) = {M_Ch_GR:.4f} Msun")

    # -------------------------------------------------------------------------
    # BLOCK 3: Exact 3D Potential-Theoretic Riesz-2 Variational Theorems
    # -------------------------------------------------------------------------
    print("\n[BLOCK 3] Exact 3D Potential-Theoretic Riesz-2 Variational Theorems (Theorems 1A, 1B, 1C, 2)")
    # 3a. Theorem 1A: Phi_*(u) exact vs quadrature & 3D clumpy test
    u_test = np.array([0.0, 0.3, 0.7, 1.1, 1.4, 1.42, 1.6, 2.0, 3.5, 8.0])
    max_phi_err = np.max(np.abs(Phi_star_exact(u_test) - np.array([Phi_star_quad(float(u)) for u in u_test])))
    print(f"  Thm 1A: Phi_*(u) closed-form vs quadrature max abs error (u in [0, 8]): {max_phi_err:.2e}")
    assert max_phi_err < 1e-10

    I_riesz_ex = 1.0 / (3.0 * np.pi)
    I_unif_ex  = 27.0 / (80.0 * np.pi)
    I_gauss_ex = 3.0 / (8.0 * np.pi)
    I_exp_ex   = 1.0 / (2.0 * np.pi)
    Phi0_min   = 9.0 / (20.0 * np.pi)
    print(f"  Exact benchmarks: I_min(Riesz*)={I_riesz_ex:.6f} (1/3pi), I_unif={I_unif_ex:.6f} (27/80pi), "
          f"I_Gauss={I_gauss_ex:.6f} (3/8pi), I_exp={I_exp_ex:.6f} (1/2pi), Phi(0)_min={Phi0_min:.6f} (9/20pi)")

    # Discrete shell integrator check on Riesz-*
    N_chk = 180
    ve_r = np.linspace(0.0, np.sqrt(2.0), N_chk + 1)
    dm_r = np.array([quad(lambda u: (4.0/np.pi)*u**2*np.sqrt(max(0.0, 2.0-u**2)), ve_r[i], ve_r[i+1])[0] for i in range(N_chk)])
    vc_r = 0.5 * (ve_r[:-1] + ve_r[1:])
    E_r = 0.5 * np.sum(dm_r * vc_r**2)
    _, _, _, I_r_disc = compute_t0_and_I(ve_r * 1e9, dm_r * M_sun, np.ones(N_chk), E_r * M_sun * 1e18)
    rel_err_r = abs(I_r_disc - I_riesz_ex) / I_riesz_ex
    print(f"  Discrete spherical-shell Riesz-2 kernel check (Riesz*, N=180): {I_r_disc:.6f} (rel err {rel_err_r:.2e})")
    assert rel_err_r < 2e-3

    # Theorem 1A over 500 random 3D asymmetric clumpy Gaussian mixtures
    rng = np.random.default_rng(2026)
    min_I_3d = 1e9
    for _ in range(500):
        K = int(rng.integers(2, 12))
        w = rng.dirichlet(np.ones(K))
        c_pts = rng.normal(0.0, 1.0, size=(K, 3))
        c_pts -= np.sum(w[:, None] * c_pts, axis=0)
        sig = rng.uniform(0.05, 1.5, size=K)
        scale = np.sqrt(np.sum(w * (np.sum(c_pts**2, axis=1) + 3.0 * sig**2)))
        c_pts /= scale; sig /= scale
        d = np.linalg.norm(c_pts[:, None, :] - c_pts[None, :, :], axis=2)
        S = np.sqrt(sig[:, None]**2 + sig[None, :]**2)
        x = d / (np.sqrt(2.0) * S)
        ratio = np.where(x > 1e-7, dawsn(x) / np.maximum(x, 1e-12), 1.0 - (2.0/3.0)*x**2)
        I_3d = float(w @ (ratio / (4.0 * np.pi * S**2)) @ w)
        if I_3d < min_I_3d:
            min_I_3d = I_3d
    print(f"  Thm 1A (500 random 3D asymmetric clumpy ejecta): min I_mix = {min_I_3d:.6f} >= {I_riesz_ex:.6f}")
    assert min_I_3d >= I_riesz_ex - 1e-12

    # 3b. Theorem 1B (Upgraded Exact Sharp Finite-f_Ni Central-Core Bound)
    # Verify H(a) closed-form vs quadrature
    def h_scalar(x):
        return 2.0 if x < 1e-8 else 1.0 + ((1.0 - x**2) / (2.0 * x)) * np.log((1.0 + x) / (1.0 - x))
    max_H_err = 0.0
    for f_q in [0.01, 0.058789, 0.25, 0.50]:
        a_q = f_q**(1.0/3.0)
        Hq, _ = quad(lambda x: (3.0 / f_q) * x**2 * h_scalar(x), 0.0, a_q, epsabs=1e-14, epsrel=1e-13)
        max_H_err = max(max_H_err, abs(Hq - H_unif(a_q)))
    # Verify exact analytical proof thresholds f_tang and f_* (where dPsi/dwA|_0 = 0)
    def gap_at_1(t0):
        y0 = t0**(1.0/3.0)
        H0 = H_unif(y0); g0 = np.sqrt(H0)
        dg0 = dH_da(y0) / (6.0 * y0**2 * g0)
        return np.sqrt(1.5) - (g0 + dg0 * (1.0 - t0))
    f_tang = brentq(gap_at_1, 0.25, 0.40, xtol=1e-12)
    def dpsi_dwA_0(f):
        y0 = f**(1.0/3.0)
        return 1.5 / y0**2 - 2.0 * H_unif(y0) - (1.0 - f) * dH_da(y0) / (3.0 * y0**2)
    f_star = brentq(dpsi_dwA_0, 0.20, 0.40, xtol=1e-12)
    # Check analytic 1/4 bound directly
    rhs_quarter = 1.5 * 0.25**(-2.0/3.0) + (4.0/15.0) * 0.75 * 0.25**(-1.0/3.0) - 4.0
    print(f"  Thm 1B (exact finite-f_Ni): H(a) closed vs quad max err={max_H_err:.2e}; "
          f"analytic domain f<=1/4 (dPsi/dwA>={rhs_quarter:+.4f}, L_1/4(1) gap={gap_at_1(0.25):+.6f}); "
          f"exact proof thresholds f_*={f_star:.4f}, f_tang={f_tang:.4f}")
    assert max_H_err < 1e-13 and rhs_quarter > 0.09 and gap_at_1(0.25) > 0.005

    # Verify finite-f_Ni Theorem 1B over 250 random Choquet monotone radial profiles (including spikes & halos)
    R_ch_b = np.geomspace(0.05, 8.0, 16)
    for f_chk in [0.01, 0.08 / M_Ch_3e9, 0.15, 0.25, 0.308]:
        bnd_1b = I_unif_inner_exact(f_chk)
        min_1b = 1e9
        for _ in range(50):
            w = rng.dirichlet(np.full(len(R_ch_b), 0.35))
            v = eval_I_inner_choquet_exact(w, R_ch_b, f_chk)
            if v < min_1b:
                min_1b = v
        assert min_1b >= bnd_1b - 1e-10
    # Verify that for large f_Ni (e.g. f=0.80), a 2-sphere monotone profile beats the uniform sphere!
    I_u_080 = I_unif_inner_exact(0.80)
    I_2s_080 = eval_I_inner_choquet_exact([0.01, 0.99], [0.50, 1.0], 0.80)
    print(f"  Thm 1B verified across 250 random monotone profiles for f_Ni <= 0.308; "
          f"at f_Ni=0.80, 2-sphere ({I_2s_080:.6f}) < uniform ({I_u_080:.6f}), showing uniform optimality ends at large f_Ni.")
    assert I_2s_080 < I_u_080

    # 3c. Theorem 1C central-hole bound across 160 random Choquet monotone profiles
    R_ch = np.geomspace(0.05, 6.0, 20)
    for f_ec in [0.0, 0.10, 0.15, 0.25]:
        thm1c_bound = (1.0 - f_ec) * (4.0 - f_ec) / (12.0 * np.pi)
        min_sh = 1e9
        for _ in range(40):
            w = rng.dirichlet(np.full(len(R_ch), 0.4))
            val = eval_I_shell_choquet(w, R_ch, f_ec, 0.06)
            if val < min_sh:
                min_sh = val
        assert min_sh >= thm1c_bound - 1e-6
    print("  Thm 1C central-hole bound (1-f_ec)(4-f_ec)/(12 pi) verified across 160 random monotone profiles.")

    # 3d. Explicit non-existence of upper bounds on t_0 from Theorem 1 (monotone 2-sphere core+halo at M_Ch,GR)
    f_03fg = 1.00 / M_Ch_GR
    I_core_halo = eval_I_inner_choquet_exact([0.75, 0.25], [0.15, 1.0], f_03fg)
    E_min_03fg_50 = qv50['Ni'] * M_sun / 1e51 * 1.00 - Eb_2e10
    t0_core_halo = t0_days_analytic(M_Ch_GR, E_min_03fg_50, I_core_halo, kappa_fid)
    print(f"  No upper bound from Thm 1: monotone core+halo (w=[0.75,0.25], R_ratio=0.15) at M_Ch,GR, M_Ni=1.00: "
          f"I_inner={I_core_halo:.4f}, t0={t0_core_halo:.2f} d (diverges as R_ratio -> 0)")
    assert t0_core_halo > 80.0

    # 3e. Theorem 2: Full AME2020 Nucleosynthetic Hierarchy of Lower Bounds at M_Ch=1.3608 Msun, M_Ni=0.08 Msun
    qNi_foe = qv50['Ni'] * M_sun / 1e51
    qIME_foe = qv50['IME'] * M_sun / 1e51
    qCa_foe = qv50['Ca'] * M_sun / 1e51
    q58Ni_foe = qv50['58Ni'] * M_sun / 1e51
    q56Fe_foe = qv50['56Fe'] * M_sun / 1e51
    q56Fe_70 = qv70['56Fe'] * M_sun / 1e51
    qNi_70 = qv70['Ni'] * M_sun / 1e51

    f_Ni_08 = 0.08 / M_Ch_3e9
    f_ec_15 = 0.15 / M_Ch_3e9
    I_1b_08 = I_unif_inner_exact(f_Ni_08)
    I_1b_08_1term = Phi0_min * (1.0 - 0.2 * f_Ni_08**(2.0/3.0))
    I_1c_15 = (1.0 - f_ec_15) * (4.0 - f_ec_15) / (12.0 * np.pi)

    E_ime_noEC = qNi_foe * 0.08 + qIME_foe * (M_Ch_3e9 - 0.08) - Eb_3e9
    E_ime_EC15_qNi = qNi_foe * 0.23 + qIME_foe * (M_Ch_3e9 - 0.23) - Eb_3e9
    E_ime_EC15_58Ni = qNi_foe * 0.08 + q58Ni_foe * 0.15 + qIME_foe * (M_Ch_3e9 - 0.23) - Eb_3e9
    E_Ca_noEC = qNi_foe * 0.08 + qCa_foe * (M_Ch_3e9 - 0.08) - Eb_3e9
    E_Ca_EC15_58Ni = qNi_foe * 0.08 + q58Ni_foe * 0.15 + qCa_foe * (M_Ch_3e9 - 0.23) - Eb_3e9
    E_58Ni_all = qNi_foe * 0.08 + q58Ni_foe * (M_Ch_3e9 - 0.08) - Eb_3e9
    E_56Fe_all = qNi_foe * 0.08 + q56Fe_foe * (M_Ch_3e9 - 0.08) - Eb_3e9
    E_56Fe_all_70 = qNi_70 * 0.08 + q56Fe_70 * (M_Ch_3e9 - 0.08) - Eb_3e9

    print(f"\n  Theorem 2 M_Ch floors at M_b={M_Ch_3e9:.4f} Msun (|E_bind|={Eb_3e9:.4f} foe), M_Ni=0.08 Msun (f_Ni={f_Ni_08:.5f}, kappa=0.025):")
    print(f"    Exact I_1B(f_Ni={f_Ni_08:.5f}) = {I_1b_08:.6f} (vs f->0 limit Phi(0)={Phi0_min:.6f}; 1-term O(f^2/3)={I_1b_08_1term:.6f})")
    print(f"    {'Nucleosynthetic E_kin assumption':46s} {'E_noEC':>6s} {'1A(mix)':>7s} {'1B(fin)':>7s} {'1B(f->0)':>8s} {'E_EC15':>6s} {'1C(EC15)':>8s}")
    rows_t2 = [
        ("DDC25-like fixed E_kin=1.180 foe",             1.180,          1.180),
        ("Si/S/Ca IME (50/35/15), zero CO, EC at q_Ni",  E_ime_noEC,     E_ime_EC15_qNi),
        ("Si/S/Ca IME (50/35/15), zero CO, EC at q_58Ni",E_ime_noEC,     E_ime_EC15_58Ni),
        ("Pure 40Ca mantle (max N=Z IME), zero CO",      E_Ca_noEC,      E_Ca_EC15_58Ni),
        ("All 58Ni (stable IGE, zero nu-loss, 50/50)",   E_58Ni_all,     E_58Ni_all),
        ("Absolute 56Fe ceiling (zero nu-loss, 50/50)",  E_56Fe_all,     E_56Fe_all),
        ("Absolute 56Fe ceiling (zero nu-loss, 70/30)",  E_56Fe_all_70,  E_56Fe_all_70),
    ]
    for label, E0, E15 in rows_t2:
        t1a = t0_days_analytic(M_Ch_3e9, E0, I_riesz_ex)
        t1bf = t0_days_analytic(M_Ch_3e9, E0, I_1b_08)
        t1b0 = t0_days_analytic(M_Ch_3e9, E0, Phi0_min)
        t1c = t0_days_analytic(M_Ch_3e9, E15, I_1c_15)
        print(f"    {label:46s} {E0:6.3f} {t1a:7.2f} {t1bf:7.2f} {t1b0:8.2f} {E15:6.3f} {t1c:8.2f}")
    # Verify exact finite-f_Ni uniform-sphere values & 1-term expansion matching reviewer's check
    t1b_ime_fin = t0_days_analytic(M_Ch_3e9, E_ime_noEC, I_1b_08)
    t1b_ddc_fin = t0_days_analytic(M_Ch_3e9, 1.180, I_1b_08)
    t1b_ime_1t  = t0_days_analytic(M_Ch_3e9, E_ime_noEC, I_1b_08_1term)
    t1b_ddc_1t  = t0_days_analytic(M_Ch_3e9, 1.180, I_1b_08_1term)
    print(f"    (Check 1-term O(f^2/3) approximation: {t1b_ime_1t:.2f} d at E=1.228 foe, {t1b_ddc_1t:.2f} d at E=1.180 foe)")
    assert abs(t1b_ime_fin - 37.22) < 0.02 and abs(t1b_ddc_fin - 37.98) < 0.02
    assert abs(E_Ca_noEC - 1.405) < 0.002 and abs(E_56Fe_all - 1.924) < 0.002

    # -------------------------------------------------------------------------
    # BLOCK 4: 1D Spherical Lagrangian Hydrodynamics & Published Model Comparison
    # -------------------------------------------------------------------------
    print("\n[BLOCK 4A] Model-Dependent 1D Hydro: Sub-M_Ch Bare CO WD Detonations (X_C=0.50, N=150)")
    print(f"  {'rho_c':>9s} {'M_WD':>6s} {'M_Ni':>6s} {'M_IME':>6s} {'E_kin':>6s} {'v_rms':>6s} "
          f"{'I_str':>6s} {'I_mix':>6s} {'t0_str':>7s} {'t0_mix':>7s} {'E_err':>8s} {'homol':>6s}")
    subch_bare = []
    for rc in [1.3e7, 1.5e7, 1.8e7, 2.5e7, 3.5e7, 5.0e7, 8.0e7, 1.2e8, 2.0e8]:
        res = run_subch(rc, M_He_Msun=0.0, X_C=0.50, N=150, t_end=25.0)
        subch_bare.append(res)
        print(f"  {rc:9.2e} {res['M_WD']:6.3f} {res['M_Ni']:6.3f} {res['M_IME']:6.3f} {res['E_kin']:6.3f} "
              f"{res['v_rms']:6.2f} {res['I_str']:6.4f} {res['I_mix']:6.4f} {res['t0_str']:7.2f} "
              f"{res['t0_mix']:7.2f} {res['E_err']:+8.1e} {res['homol_err']:6.3f}")
        assert abs(res['E_err']) < 5e-3 and res['homol_err'] < 0.03
        assert res['I_mix'] >= I_riesz_ex and res['I_str'] >= res['I_mix']
        if res['M_Ni'] >= 0.40:
            assert res['t0_str'] < 33.5
        assert res['v_rms'] >= 8.3

    print("\n[BLOCK 4B] Model-Dependent 1D Hydro: Sub-M_Ch Double Detonations WITH Surface He Shells (N=140)")
    print(f"  {'M_tot':>6s} {'M_He':>5s} {'mode':>8s} {'M_Ni':>6s} {'E_kin':>6s} {'I_str':>6s} {'t0_str':>7s} {'t0_mix':>7s}")
    for rc in [1.5e7, 3.5e7, 7.0e7]:
        bare_ref = run_subch(rc, M_He_Msun=0.0, X_C=0.50, N=140, t_end=25.0)
        print(f"  {bare_ref['M_WD']:6.3f} {0.00:5.2f} {'bare':>8s} {bare_ref['M_Ni']:6.3f} {bare_ref['E_kin']:6.3f} "
              f"{bare_ref['I_str']:6.4f} {bare_ref['t0_str']:7.2f} {bare_ref['t0_mix']:7.2f}")
        for mhe, mode in [(0.02, 'Ca_half'), (0.05, 'Ca_half'), (0.05, 'Ni_20'), (0.08, 'Ca_half')]:
            r_he = run_subch(rc, M_He_Msun=mhe, He_burn_mode=mode, X_C=0.50, N=140, t_end=25.0)
            print(f"  {r_he['M_WD']:6.3f} {mhe:5.2f} {mode:>8s} {r_he['M_Ni']:6.3f} {r_he['E_kin']:6.3f} "
                  f"{r_he['I_str']:6.4f} {r_he['t0_str']:7.2f} {r_he['t0_mix']:7.2f}")
            assert r_he['t0_str'] < bare_ref['t0_str']

    print("\n[BLOCK 4C] Model-Dependent 1D Hydro: Sub-M_Ch Sensitivity to C/O Ratio & rho_NSE")
    print(f"  {'case':>16s} {'M_WD':>6s} {'M_Ni':>6s} {'E_kin':>6s} {'I_str':>6s} {'t0_str':>7s}")
    for label, xc, rnse in [('X_C=0.30', 0.30, 1.15e7), ('X_C=0.70', 0.70, 1.15e7),
                            ('rho_NSE x0.6', 0.50, 0.70e7), ('rho_NSE x1.6', 0.50, 1.80e7)]:
        t0_seq = []
        for rc in [1.8e7, 4.5e7, 1.0e8]:
            rs = run_subch(rc, X_C=xc, rho_nse_mid=rnse, N=140, t_end=25.0)
            t0_seq.append(rs['t0_str'])
            print(f"  {label:>16s} {rs['M_WD']:6.3f} {rs['M_Ni']:6.3f} {rs['E_kin']:6.3f} {rs['I_str']:6.4f} {rs['t0_str']:7.2f}")
            if rs['M_Ni'] >= 0.50:
                assert rs['t0_str'] < 34.5
        assert t0_seq[-1] < t0_seq[0]

    print("\n[BLOCK 4D] Model-Dependent 1D Hydro: M_Ch 3-Stage DDT (rho_c=2.5e9, M_WD=1.367 Msun, N=180)")
    print(f"  {'rho_tr':>9s} {'M_ej':>6s} {'M_Ni':>6s} {'M_EC':>6s} {'M_IME':>6s} {'E_kin':>6s} "
          f"{'v_rms':>6s} {'I_str':>6s} {'t0_str':>7s} {'t0_mix':>7s} {'E_err':>8s}")
    ddt_seq = {}
    for rtr in [6.0e6, 8.0e6, 1.0e7, 1.3e7, 2.0e7, 2.5e7, 3.2e7, 4.5e7]:
        rd = run_ddt_or_def(rho_c=2.5e9, rho_tr=rtr, alpha_def=0.045, N=180, t_end=35.0)
        ddt_seq[rtr] = rd
        print(f"  {rtr:9.2e} {rd['M_ej']:6.3f} {rd['M_Ni']:6.3f} {rd['M_EC']:6.3f} {rd['M_IME']:6.3f} "
              f"{rd['E_kin']:6.3f} {rd['v_rms']:6.2f} {rd['I_str']:6.4f} {rd['t0_str']:7.2f} "
              f"{rd['t0_mix']:7.2f} {rd['E_err']:+8.1e}")
        assert abs(rd['E_err']) < 6e-3 and rd['M_EC'] > 0.12
        f_ec_d = rd['M_EC'] / rd['M_ej']
        assert rd['I_str'] >= (1.0 - f_ec_d) * (4.0 - f_ec_d) / (12.0 * np.pi)
    assert ddt_seq[6.0e6]['t0_str'] > 55.0 and 37.0 < ddt_seq[2.5e7]['t0_str'] < 42.0

    print("\n[BLOCK 4E] Model-Dependent 1D Hydro: M_Ch Pure Deflagrations (No DDT, N=150)")
    print(f"  {'alpha_def':>9s} {'M_ej':>6s} {'M_rem':>6s} {'M_Ni':>6s} {'E_nuc':>6s} {'E_kin':>6s} {'v_rms':>6s} {'t0_str':>7s}")
    for ad in [0.025, 0.050, 0.070, 0.100, 0.150]:
        rp = run_ddt_or_def(rho_c=2.5e9, rho_tr=-1.0, alpha_def=ad, N=150, t_end=35.0)
        print(f"  {ad:9.3f} {rp['M_ej']:6.3f} {rp['M_rem']:6.3f} {rp['M_Ni']:6.3f} {rp['E_nuc']:6.3f} "
              f"{rp['E_kin']:6.3f} {rp['v_rms']:6.2f} {rp['t0_str']:7.2f}")
        assert rp['v_rms'] < 6.5
        if ad <= 0.050:
            assert rp['M_rem'] > 0.90

    print("\n[BLOCK 4F] Hydrodynamic Mesh-Resolution Convergence Check")
    t0_conv_sub = []
    for N_m in [100, 150, 220]:
        rc_m = run_subch(3.5e7, M_He_Msun=0.0, X_C=0.50, N=N_m, t_end=25.0)
        t0_conv_sub.append(rc_m['t0_str'])
        print(f"  Sub-Ch (rho_c=3.5e7) N={N_m:3d}: M_Ni={rc_m['M_Ni']:.4f}, E_kin={rc_m['E_kin']:.4f}, t0_str={rc_m['t0_str']:.2f} d")
    assert abs(t0_conv_sub[2] - t0_conv_sub[1]) / t0_conv_sub[2] < 2e-3

    # -------------------------------------------------------------------------
    # BLOCK 4G: Quantitative Benchmark Against Published Explosion Models
    # -------------------------------------------------------------------------
    print("\n[BLOCK 4G] Quantitative Comparison of 1D Hydro Code vs. Published Explosion Models")
    # Match exact sub-M_Ch masses 0.85, 0.90, 1.00, 1.10 Msun to Kushnir+2020 (V1D), Blondin+2017 (SCH), Shen+2018
    def find_rhoc(M_target):
        return 10.0**brentq(lambda lrc: build_wd_mesh(10.0**lrc, N=150, X_C=0.50)[5] / M_sun - M_target, 6.9, 8.3, xtol=1e-5)

    k20_z1 = {0.85: (0.121, 34.4), 0.90: (0.259, 33.0), 1.00: (0.539, 31.3), 1.10: (0.792, 30.5)}
    k20_z0 = {0.85: (0.138, 33.24), 0.90: (0.276, 32.46), 1.00: (0.564, 31.11), 1.10: (0.825, 30.47)}
    b17_sch = {0.90: (0.12, 0.814), 1.00: (0.38, 1.03), 1.10: (0.70, 1.30)}
    s18_50 = {0.90: 0.30, 1.00: 0.58}
    print("  Sub-M_Ch bare CO (50/50) vs. Kushnir+2020 (V1D), Blondin+2017 (SCH), Shen+2018 (FLASH):")
    print(f"    {'M_WD':>5s} {'Ours_Ni':>7s} {'Ours_E':>6s} {'Ours_t0':>7s} | {'K20Z1_Ni':>8s} {'K20Z1_t0':>8s} {'dt0':>6s} | {'B17_Ni':>6s} {'B17_E':>5s} | {'S18_Ni':>6s}")
    our_bench = {}
    for M_t in [0.85, 0.90, 1.00, 1.10]:
        rc_t = find_rhoc(M_t)
        res_t = run_subch(rc_t, M_He_Msun=0.0, X_C=0.50, N=150, t_end=25.0)
        our_bench[M_t] = res_t
        k1_ni, k1_t0 = k20_z1[M_t]
        b_ni = f"{b17_sch[M_t][0]:6.2f}" if M_t in b17_sch else "     -"
        b_e  = f"{b17_sch[M_t][1]:5.2f}" if M_t in b17_sch else "    -"
        s_ni = f"{s18_50[M_t]:6.2f}" if M_t in s18_50 else "     -"
        print(f"    {M_t:5.2f} {res_t['M_Ni']:7.3f} {res_t['E_kin']:6.3f} {res_t['t0_str']:7.2f} | "
              f"{k1_ni:8.3f} {k1_t0:8.2f} {res_t['t0_str']-k1_t0:+6.2f} | {b_ni} {b_e} | {s_ni}")
        assert abs(res_t['t0_str'] - k1_t0) < 2.0  # within 2 d (conservative positive offset +0.8 to +1.6 d)

    # Published M_Ch benchmarks: W7 (Jeffery 1999) and Blondin/Dessart DDC (Blondin+2013/2017; Sharon+2025 Table 2)
    E_W7 = 6.0 * 1.38 * M_sun * (2724e5)**2 / 1e51  # Jeffery 1999 equivalent-exponential v_e=2724 km/s
    I_W7 = I_from_t0_days(1.38, E_W7, 40.74)
    print(f"  M_Ch W7 benchmark (Nomoto+1984; Jeffery 1999): M=1.38, E={E_W7:.3f} foe, t0=40.74 d -> I_eff={I_W7:.4f} "
          f"(vs our DDT rho_tr=2.0e7: M=1.367, E={ddt_seq[2.0e7]['E_kin']:.3f} foe, t0={ddt_seq[2.0e7]['t0_str']:.2f} d, I={ddt_seq[2.0e7]['I_str']:.4f})")
    ddc_pub = [
        ('DDC25', 1.41, 1.18, 0.117, 54.60, 8.0e6),
        ('DDC20', 1.41, 1.38, 0.300, 44.33, 1.3e7),
        ('DDC15', 1.41, 1.47, 0.510, 39.04, 2.0e7),
        ('DDC10', 1.41, 1.48, 0.620, 38.22, 2.5e7),
        ('DDC0',  1.41, 1.56, 0.860, 36.87, 4.5e7),
    ]
    print("  M_Ch DDT vs. Blondin+2013/2017 & Sharon+2025 (DDC series, M_tot=1.41 Msun):")
    for nm, Mp, Ep, Mnip, t0p, rtr_m in ddc_pub:
        Ip = I_from_t0_days(Mp, Ep, t0p)
        rm = ddt_seq[rtr_m]
        print(f"    {nm:5s} (pub): M_Ni={Mnip:.3f}, E={Ep:.2f}, t0={t0p:.2f} d, I_eff={Ip:.4f} | "
              f"Ours(rtr={rtr_m:.1e}): M_Ni={rm['M_Ni']:.3f}, E={rm['E_kin']:.3f}, t0={rm['t0_str']:.2f} d, I={rm['I_str']:.4f}")

    # 3D Pure Deflagrations (Fink+2014, arXiv:1308.3257 Table 1) derived v_rms
    print("  3D Pure Deflagrations (Fink+2014, arXiv:1308.3257 Table 1) vs. 1D Complete Detonation Floor:")
    for nm, Mej, Mb, Mni, E50 in [('N1def', 0.0843, 1.32, 0.0345, 0.149),
                                  ('N5def', 0.372,  1.03, 0.158,  1.35),
                                  ('N100def', 1.31, 0.090, 0.355, 6.11),
                                  ('N150def', 1.40, 0.048, 0.378, 6.98)]:
        vrms_f = np.sqrt(2.0 * E50 * 1e50 / (Mej * M_sun)) / 1e8
        print(f"    {nm:7s}: M_ej={Mej:.3f}, M_rem={Mb:.3f}, M_Ni={Mni:.4f}, E_kin={E50/10:.4f} foe, v_rms={vrms_f:.2f}e8 cm/s")
        assert vrms_f < 7.2  # all 3D pure deflagrations remain below 1D complete-detonation 8.40e8 cm/s!
    # Also check Blondin+2017 SCH1p5 v_rms
    vrms_sch1p5 = np.sqrt(2.0 * 0.759e51 / (0.88 * M_sun)) / 1e8
    print(f"    Blondin+2017 SCH1p5 (M=0.88, E=0.759 foe): v_rms={vrms_sch1p5:.2f}e8 cm/s (vs our 0.835 Msun: {subch_bare[0]['v_rms']:.2f}e8 cm/s)")

    # -------------------------------------------------------------------------
    # BLOCK 5: Identity 4 Slope Decomposition, 03fg-like Profile Benchmarks,
    #          and Sharon & Kushnir (2020, 2025) Diagnostics
    # -------------------------------------------------------------------------
    print("\n[BLOCK 5] Identity 4 Decomposition (1D Hydro & Published Grids), 03fg-like Benchmarks, & SK2020 Diagnostics")
    def decompose(name, M1, Mni1, E1, I1, t1, M2, Mni2, E2, I2, t2):
        dlnMni = np.log(Mni2 / Mni1)
        term_M = 0.5 * np.log(M2 / M1) / dlnMni
        term_q = -0.5 * np.log((E2 / M2) / (E1 / M1)) / dlnMni
        term_I = 0.5 * np.log(I2 / I1) / dlnMni
        total = np.log(t2 / t1) / dlnMni
        assert abs((term_M + term_q + term_I) - total) < 1e-12
        print(f"  {name:38s}: +0.5dlnM={term_M:+.4f}, -0.5dlnq={term_q:+.4f}, +0.5dlnI={term_I:+.4f} => slope={total:+.4f}")
        return total

    s_lo = subch_bare[1]   # rho_c=1.5e7, M=0.860, M_Ni=0.113
    s_hi = subch_bare[6]   # rho_c=8.0e7, M=1.120, M_Ni=0.746
    sl_sub = decompose("1D Sub-Ch bare (0.86->1.12 Msun)",
                       s_lo['M_WD'], s_lo['M_Ni'], s_lo['E_kin'], s_lo['I_str'], s_lo['t0_str'],
                       s_hi['M_WD'], s_hi['M_Ni'], s_hi['E_kin'], s_hi['I_str'], s_hi['t0_str'])
    assert sl_sub < 0.0

    sh_lo = run_subch(1.5e7, M_He_Msun=0.05, He_burn_mode='Ca_half', X_C=0.50, N=150, t_end=25.0)
    sh_hi = run_subch(8.0e7, M_He_Msun=0.05, He_burn_mode='Ca_half', X_C=0.50, N=150, t_end=25.0)
    sl_sub_he = decompose("1D Sub-Ch He=0.05 (0.86->1.12 Msun)",
                          sh_lo['M_WD'], sh_lo['M_Ni'], sh_lo['E_kin'], sh_lo['I_str'], sh_lo['t0_str'],
                          sh_hi['M_WD'], sh_hi['M_Ni'], sh_hi['E_kin'], sh_hi['I_str'], sh_hi['t0_str'])
    assert sl_sub_he < 0.0

    d_lo = ddt_seq[6.0e6]
    d_hi = ddt_seq[2.5e7]
    sl_ddt = decompose("1D M_Ch DDT (M_Ni 0.15->0.66 Msun)",
                       d_lo['M_ej'], d_lo['M_Ni'], d_lo['E_kin'], d_lo['I_str'], d_lo['t0_str'],
                       d_hi['M_ej'], d_hi['M_Ni'], d_hi['E_kin'], d_hi['I_str'], d_hi['t0_str'])
    assert sl_ddt < -0.20

    sl_cross = decompose("1D CROSS-REGIME (91bg Sub-Ch->DDT)",
                         sh_lo['M_WD'], sh_lo['M_Ni'], sh_lo['E_kin'], sh_lo['I_str'], sh_lo['t0_str'],
                         d_hi['M_ej'], d_hi['M_Ni'], d_hi['E_kin'], d_hi['I_str'], d_hi['t0_str'])
    assert sl_cross > 0.08

    # Published-grid slopes (Kushnir+2020 V1D & Blondin/Dessart DDC from Sharon+2025 Table 2)
    sl_k20_z1 = np.log(30.5 / 34.4) / np.log(0.792 / 0.121)
    sl_k20_z0 = np.log(30.47 / 33.24) / np.log(0.825 / 0.138)
    sl_ours_85_110 = np.log(our_bench[1.10]['t0_str'] / our_bench[0.85]['t0_str']) / np.log(our_bench[1.10]['M_Ni'] / our_bench[0.85]['M_Ni'])
    I_ddc25 = I_from_t0_days(1.41, 1.18, 54.60)
    I_ddc10 = I_from_t0_days(1.41, 1.48, 38.22)
    sl_ddc_pub = decompose("Published DDC25->DDC10 (Blondin/SK25)",
                           1.41, 0.117, 1.18, I_ddc25, 54.60,
                           1.41, 0.620, 1.48, I_ddc10, 38.22)
    sl_pub_cross = np.log(38.22 / 34.4) / np.log(0.620 / 0.121)
    print(f"  Published Sub-Ch (0.85->1.10 Msun) slopes: K20(Z=Zsun)={sl_k20_z1:+.4f}, K20(Z=0)={sl_k20_z0:+.4f}, Ours={sl_ours_85_110:+.4f}")
    print(f"  Published cross-regime (K20 0.85 Msun -> DDC10): dln t0/dln M_Ni = {sl_pub_cross:+.4f}")
    assert sl_k20_z1 < 0.0 and sl_ddc_pub < -0.15 and sl_pub_cross > 0.05

    # 03fg-like model-/profile-dependent benchmarks at M_Ch,GR=1.3819 Msun (NO upper bound from Theorem 1!)
    rd_prompt = run_ddt_or_def(rho_c=2.5e9, rho_tr=1.0e8, alpha_def=0.045, N=180, t_end=35.0)
    I_exp_724 = I_exp_inner_exact(f_03fg)
    E_min_03fg_30 = qv30['Ni'] * M_sun / 1e51 * 1.00 - Eb_2e10
    t0_03fg_1a_floor = t0_days_analytic(M_Ch_GR, E_min_03fg_50, I_riesz_ex)
    t0_03fg_hydro_cap = t0_days_analytic(M_Ch_GR, 1.45, 0.150)
    t0_03fg_zeroIME_hydroI = t0_days_analytic(M_Ch_GR, E_min_03fg_50, 0.150)
    t0_03fg_exp_50 = t0_days_analytic(M_Ch_GR, E_min_03fg_50, I_exp_724)
    t0_03fg_exp_30 = t0_days_analytic(M_Ch_GR, E_min_03fg_30, I_exp_724)
    print(f"\n  03fg-like M_Ch,GR={M_Ch_GR:.4f} Msun benchmarks at M_Ni=1.00 Msun (f_Ni={f_03fg:.4f}, |E_bind|={Eb_2e10:.4f} foe):")
    print(f"    Thm 1A lower bound (only a lower bound, E_min={E_min_03fg_50:.3f} foe): t0 >= {t0_03fg_1a_floor:.2f} d")
    print(f"    Prompt 1D M_Ch DDT hydro (rho_tr=1e8): M_Ni={rd_prompt['M_Ni']:.3f}, E_kin={rd_prompt['E_kin']:.3f}, I={rd_prompt['I_str']:.4f}, t0={rd_prompt['t0_str']:.2f} d")
    print(f"    Model/profile benchmarks (NOT theorem upper bounds; observed 03fg-like t0 = 48-58 d in Sharon+2024):")
    print(f"      Hydro (E=1.45, I=0.150): {t0_03fg_hydro_cap:.2f} d | Zero-IME hydro-I (E={E_min_03fg_50:.3f}, I=0.150): {t0_03fg_zeroIME_hydroI:.2f} d")
    print(f"      Zero-IME exponential (exact I_exp={I_exp_724:.6f}): {t0_03fg_exp_50:.2f} d (50/50 C/O), {t0_03fg_exp_30:.2f} d (30/70 C/O) -- BOTH INSIDE 45-60 d!")
    assert 49.5 < t0_03fg_exp_50 < 50.5 and 52.5 < t0_03fg_exp_30 < 53.5

    # Sharon & Kushnir (2020, 2025) transition-region gap around M_Ni ~ 0.40-0.55 Msun
    # Observed (Sharon+2025 Table 1): M_Ni in [0.41, 0.55] -> t0 = 33.13-37.07 d (median ~33.6 d)
    # Converged sCh (K20 1.0 Msun): t0=31.3 d; 1D DDC15-17 (Sharon+2025): t0=39.04-41.64 d
    gap_pub = 39.04 - 31.3
    gap_ours = ddt_seq[2.0e7]['t0_str'] - our_bench[1.00]['t0_str']
    print(f"\n  Sharon & Kushnir (2020, 2025) transition-region gap at M_Ni ~ 0.4-0.55 Msun:")
    print(f"    Observed normal cluster (Sharon+2025 Table 1): t0 = 33.1-37.1 d")
    print(f"    Published models: K20 sCh (31.3 d) vs. DDC15-17 (39.0-41.6 d) -> gap = {gap_pub:.1f} d")
    print(f"    Our 1D models:    sCh 1.0 Msun ({our_bench[1.00]['t0_str']:.2f} d) vs. DDT rtr=2e7 ({ddt_seq[2.0e7]['t0_str']:.2f} d) -> gap = {gap_ours:.2f} d")

    # Hybrid tension ("forbidden") quadrant mass-excess estimate (Thm 3 + 1D sub-M_Ch hydro ceiling)
    s_norm = run_subch(5.5e7, M_He_Msun=0.0, X_C=0.50, N=150, t_end=25.0)
    M_ej_req_40d = s_norm['M_WD'] * (40.0 / s_norm['t0_str'])
    dM_extra = M_ej_req_40d - s_norm['M_WD']
    print(f"\n  Hybrid tension quadrant (Thm 3 + 1D sub-M_Ch hydro; M_Ni={s_norm['M_Ni']:.3f} Msun, low 58Ni + t0=40 d):")
    print(f"    Bare 50/50 sub-M_Ch gives M_WD={s_norm['M_WD']:.3f} Msun, t0={s_norm['t0_str']:.2f} d "
          f"-> at fixed (E_kin, I) requires M_ej >= {M_ej_req_40d:.3f} Msun (Delta M_unburned >= {dM_extra:.3f} Msun)")
    assert dM_extra > 0.24

    elapsed = time.time() - t0_wall
    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.1f} s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
