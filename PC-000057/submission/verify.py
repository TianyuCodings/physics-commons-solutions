#!/usr/bin/env python3
"""
Independent verification script for Physics Commons problem PC-000057 (PC-57):
Seeds and growth of the earliest supermassive black holes (Revision 2).

Uses ONLY Python standard library, numpy, and scipy; NO network access.
Recomputes every quantitative result, including:
  - Complete z > 7.5 observational catalog (all 43 z > 7.5 rows of Table A.1 of
    arXiv:2610.07947 + 5 Dún Aonghasa calibrations of arXiv:2611.31385 + UHZ1
    z_spec variant = 49 z > 7.5 rows covering 19 distinct physical objects, plus
    the z = 7.50 boundary object EUCL J052209.82-512709.2);
  - Exact Bardeen-Thorne coherent thin-disc seed floors and matched-t_Edd
    comparisons against Wolf et al. (2026, arXiv:2611.31385);
  - Controlled thin-disc validity domain (l_E <= 0.30, H_max/R <= 0.20) and
    Theorem 1 (conditional radiative breakdown of diffusive BP alignment);
  - R_sg/R_bw whole-disc restriction diagnostic, linear small-tilt warp
    validity diagnostic, and exploratory LOP02 Kerr warp BVP profiles;
  - Exploratory 2D chaotic accretion Monte Carlo distributions (N = 100 trials,
    with unrestricted W1 withdrawn and full survival fractions);
  - Theorem 2: spin-coupled slim-disc (Madau+14) and thin-MAD (Lowell+25) bounds.
"""

from collections import OrderedDict
import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.linalg import solve_banded

# =============================================================================
# 0. EXACT PHYSICAL & COSMOLOGICAL CONSTANTS (CODATA 2018 / Planck 2018+BAO)
# =============================================================================
G = 6.67430e-8             # cm^3 g^-1 s^-2
c = 2.99792458e10          # cm s^-1
m_p = 1.67262192369e-24    # g
sigma_T = 6.6524587321e-25 # cm^2
k_B = 1.380649e-16         # erg K^-1
a_rad = 7.56573325e-15     # erg cm^-3 K^-4
M_sun = 1.98847e33         # g
yr = 365.25 * 86400.0      # s
Myr = 1.0e6 * yr           # s
Mpc_cm = 3.0856775814913673e24

# Primordial gas composition (BBN Y_p = 0.247 => X = 0.753)
X_prim = 0.753
Y_prim = 1.0 - X_prim
mu_prim = 1.0 / (2.0 * X_prim + 0.75 * Y_prim)
kappa_es = (sigma_T / m_p) * (1.0 + X_prim) / 2.0        # 0.34861 cm^2 g^-1
t_Edd = kappa_es * c / (4.0 * np.pi * G) / Myr           # 394.855 Myr

# Alternative opacity / Eddington-time conventions used in published papers
t_Edd_W26 = 450.0                                        # Wolf+26 (2611.31385 Eqs. 7-8), Volonteri+10, Regan+24
kappa_pureH = sigma_T / m_p                              # 0.39773 cm^2 g^-1 (exact pure H)
t_Edd_pureH = kappa_pureH * c / (4.0 * np.pi * G) / Myr  # 450.490 Myr
kappa_ZT26 = 0.34                                        # cm^2 g^-1 (Zubovas & Tartenas 2026)
t_Edd_ZT26 = kappa_ZT26 * c / (4.0 * np.pi * G) / Myr    # 385.106 Myr

# Planck 2018+BAO flat LCDM (fiducial), Planck 2018 TT+lensing, and Wolf+26 (Or=0)
H0_P18BAO = 67.66; Om_P18BAO = 0.3111; Or_P18BAO = 9.2e-5
H0_P18TT  = 67.40; Om_P18TT  = 0.3150; Or_P18TT  = 9.2e-5


def cosmic_age_myr(z, H0=H0_P18BAO, Om=Om_P18BAO, Or=Or_P18BAO):
    """Exact flat LCDM cosmic age t(z) in Myr."""
    Ol = 1.0 - Om - Or
    H0_s = H0 * 1.0e5 / Mpc_cm
    val, err = quad(
        lambda zp: 1.0 / ((1.0 + zp) * math.sqrt(Or * (1.0 + zp)**4 + Om * (1.0 + zp)**3 + Ol)),
        z, np.inf, epsabs=1e-13, epsrel=1e-12
    )
    assert err < 1e-9 * val
    return (val / H0_s) / Myr


# =============================================================================
# 1. EXACT KERR METRIC FUNCTIONS & BARDEEN-THORNE COHERENT SPIN-UP QUADRATURE
# =============================================================================
def r_isco(a):
    """Exact Bardeen-Press-Teukolsky (1972) ISCO radius in units of r_g = GM/c^2.
    Signed spin a in [-1, 1]: a > 0 prograde, a < 0 retrograde."""
    a_c = 0.999999 if a > 0.999999 else (-0.999999 if a < -0.999999 else float(a))
    Z1 = 1.0 + (1.0 - a_c * a_c)**(1.0 / 3.0) * ((1.0 + a_c)**(1.0 / 3.0) + (1.0 - a_c)**(1.0 / 3.0))
    Z2 = math.sqrt(3.0 * a_c * a_c + Z1 * Z1)
    sgn = -1.0 if a_c >= 0.0 else 1.0
    return 3.0 + Z2 + sgn * math.sqrt(max(0.0, (3.0 - Z1) * (3.0 + Z1 + 2.0 * Z2)))


def kerr_isco_EL(a):
    """Return (r_isco, E_isco, eps_NT, |L_isco|) in a single evaluation."""
    r = r_isco(a)
    E = math.sqrt(1.0 - 2.0 / (3.0 * r))
    aa = abs(a)
    sgn = 1.0 if a >= 0.0 else -1.0
    sr = math.sqrt(r)
    L_abs = abs((r * r - 2.0 * sgn * aa * sr + aa * aa) /
                ((r**0.75) * math.sqrt(r * sr - 3.0 * sr + 2.0 * sgn * aa)))
    return r, E, 1.0 - E, L_abs


def E_isco(a):
    return math.sqrt(1.0 - 2.0 / (3.0 * r_isco(a)))


def eps_NT(a):
    return 1.0 - E_isco(a)


def L_isco_abs(a):
    return kerr_isco_EL(a)[3]


def coherent_spinup_exact(a0, a_max=0.998, t_E=t_Edd):
    """Exact Bardeen (1970) coherent thin-disc spin-up from signed spin a0 to a_max at l_E = 1.
    Returns (M_ratio, dt_spinup_Myr, tau_asym_Myr)."""
    def dlnM_da(a):
        _, E, _, L = kerr_isco_EL(a)
        return 1.0 / (L / E - 2.0 * a)

    def dt_da(a):
        _, E, e, L = kerr_isco_EL(a)
        return t_E * (e / E) / (L / E - 2.0 * a)

    lnM_rat, _ = quad(dlnM_da, a0, a_max, epsabs=1e-12, epsrel=1e-11, limit=200)
    dt_spin, _ = quad(dt_da, a0, a_max, epsabs=1e-12, epsrel=1e-11, limit=200)
    M_rat = math.exp(lnM_rat)
    # Exact Bardeen (1970) analytical identity: M_f / M_0 = sqrt(r_isco(a0) / r_isco(a_max))
    M_rat_exact = math.sqrt(r_isco(a0) / r_isco(a_max))
    assert abs(M_rat - M_rat_exact) / M_rat_exact < 1e-10, (M_rat, M_rat_exact)
    e_max = eps_NT(a_max)
    tau_asym = t_E * e_max / (1.0 - e_max)
    return M_rat, dt_spin, tau_asym


def coherent_min_seed(M_obs, dt_avail, a0=0.0, a_max=0.998, eps_cap=None, t_E=t_Edd):
    """Minimum seed mass M_seed^min for coherent Eddington-limited thin-disc accretion."""
    M_rat, dt_spin, tau_asym = coherent_spinup_exact(a0, a_max=a_max, t_E=t_E)
    if eps_cap is not None:
        tau_asym = t_E * eps_cap / (1.0 - eps_cap)
    if dt_avail <= dt_spin:
        def resid(af):
            _, dt_f, _ = coherent_spinup_exact(a0, a_max=af, t_E=t_E)
            return dt_f - dt_avail
        af = brentq(resid, a0 + 1e-7, a_max, xtol=1e-10)
        return M_obs / math.sqrt(r_isco(a0) / r_isco(af))
    return M_obs / (M_rat * math.exp((dt_avail - dt_spin) / tau_asym))


# =============================================================================
# 2. VECTORIZED TWO-PRESSURE SHAKURA-SUNYAEV DISC SOLVER
# =============================================================================
def solve_ss_disc_vec(M_bh_msun, r_over_rs, l_E, eps, alpha, stress_mode, r_in_rs, gas_only=False):
    """
    Solve local vertical hydrostatic + radiative-diffusion equilibrium for a steady,
    radiatively cooled, wind-free Keplerian thin disc with total pressure P = P_gas + P_rad
    and opacity kappa = kappa_es + kappa_K (Kramers: 6.4e22 rho T^-3.5 cm^2 g^-1).
    stress_mode='alpha': t_{r phi} = -alpha P_tot
    stress_mode='beta':  t_{r phi} = -alpha P_gas (Sakimoto & Coroniti 1981)
    """
    r_arr = np.atleast_1d(np.asarray(r_over_rs, dtype=np.float64))
    M = M_bh_msun * M_sun
    R_s = 2.0 * G * M / c**2
    R = r_arr * R_s
    Omega = np.sqrt(G * M / R**3)
    L_Edd = 4.0 * np.pi * G * M * c / kappa_es
    Mdot = l_E * L_Edd / (eps * c**2)
    f_r = np.maximum(1.0 - np.sqrt(r_in_rs / r_arr), 1e-6)
    F = (3.0 / (8.0 * np.pi)) * Omega**2 * Mdot * f_r
    nu_Sig = (Mdot / (3.0 * np.pi)) * f_r
    H_rad = F * kappa_es / (c * Omega**2)
    C_visc = (Omega / (2.0 * alpha)) * nu_Sig

    if gas_only:
        pref = (2.0 * c * a_rad / 3.0) * (mu_prim * m_p / k_B)**4
        H = (F * kappa_es * 2.0 * C_visc / (pref * Omega**10))**0.1
        P = C_visc / H
        Sigma = 2.0 * P / (Omega**2 * H)
        Q = H * Omega**2 / (np.pi * G * Sigma)
        return dict(H=H, H_rad=H_rad, Sigma=Sigma, Q=Q, H_over_R=H / R,
                    R=R, R_s=R_s, Omega=Omega, Mdot=Mdot, beta=np.ones_like(H))

    A_rad = a_rad / 3.0
    inv_mu = k_B / (mu_prim * m_p)

    def eval_F_rad(ln_H):
        H = np.exp(ln_H)
        if stress_mode == "alpha":
            P = C_visc / H
            Sigma = 2.0 * P / (Omega**2 * H)
            rho = Sigma / (2.0 * H)
            B = rho * inv_mu
            T = np.minimum((P / A_rad)**0.25, P / B)
            for _ in range(8):
                T = T - (A_rad * T**4 + B * T - P) / (4.0 * A_rad * T**3 + B)
            P_rad = A_rad * T**4
            beta = (B * T) / P
        else:
            P_gas = C_visc / H
            T_vir = (Omega**2 * H**2) / inv_mu
            ln_Kb = np.log(P_gas) - np.log(A_rad) - 4.0 * np.log(T_vir)
            y = np.where(ln_Kb > 0.0, ln_Kb, ln_Kb / 5.0)
            for _ in range(9):
                yc = np.clip(y, -35.0, 35.0)
                l1pe = np.where(y > 35.0, y, np.where(y < -35.0, np.exp(y), np.log1p(np.exp(yc))))
                sig = 1.0 / (1.0 + np.exp(-yc))
                y = y - (5.0 * y - 4.0 * l1pe - ln_Kb) / (5.0 - 4.0 * sig)
            beta = 1.0 / (1.0 + np.exp(-np.clip(y, -40.0, 40.0)))
            P = P_gas / beta
            Sigma = 2.0 * P / (Omega**2 * H)
            rho = Sigma / (2.0 * H)
            T = beta * T_vir
            P_rad = A_rad * T**4
        kappa = kappa_es + 6.4e22 * rho * T**(-3.5)
        F_rad = (2.0 * c * P_rad) / (kappa * Sigma)
        return np.log(F_rad) - np.log(F), H, Sigma, beta

    lo = np.log(H_rad * 0.05)
    hi = np.log(np.maximum(H_rad * 1e5, R * 1e3))
    for _ in range(46):
        mid = 0.5 * (lo + hi)
        res, _, _, _ = eval_F_rad(mid)
        lo = np.where(res < 0.0, mid, lo)
        hi = np.where(res >= 0.0, mid, hi)
        if np.max(hi - lo) < 1e-12:
            break
    ln_H = 0.5 * (lo + hi)
    res, H, Sigma, beta = eval_F_rad(ln_H)
    assert np.max(np.abs(res)) < 1e-8, f"Two-pressure disc residual {np.max(np.abs(res))}"
    Q = H * Omega**2 / (np.pi * G * Sigma)
    return dict(H=H, H_rad=H_rad, Sigma=Sigma, Q=Q, H_over_R=H / R,
                R=R, R_s=R_s, Omega=Omega, Mdot=Mdot, beta=beta)


def find_r_sg(M_msun, l_E, eps, alpha1, stress_mode, r_in_rs, gas_only=False):
    lrs_scan = np.linspace(math.log10((9.0 / 4.0) * r_in_rs), 11.5, 65)
    st_sc = solve_ss_disc_vec(M_msun, 10.0**lrs_scan, l_E, eps, alpha1, stress_mode, r_in_rs, gas_only)
    lQ = np.log(st_sc["Q"])
    idx_cross = np.where(lQ[:-1] * lQ[1:] <= 0.0)[0]
    if len(idx_cross) == 0:
        return 1e11
    k0 = idx_cross[0]
    return 10.0**brentq(
        lambda lr: float(np.log(solve_ss_disc_vec(M_msun, 10.0**lr, l_E, eps, alpha1, stress_mode, r_in_rs, gas_only)["Q"][0])),
        lrs_scan[k0], lrs_scan[k0 + 1], xtol=1e-7
    )


# =============================================================================
# 3. LINEARIZED KERR WARP BVP SOLVER (LUBOW, OGILVIE & PRINGLE 2002 EQ. 17)
# =============================================================================
def solve_lop02_tridiag(x, C_tilde, D_tilde, adv_tilde=None):
    """Conservative 2nd-order finite-volume tridiagonal solver for
    d/dx (C_tilde dW/dx) + adv_tilde dW/dx + D_tilde W = 0
    with zero-torque inner BC W'(x[0]) = 0 and outer BC W(x[-1]) = 1."""
    N = len(x)
    dx = x[1] - x[0]
    inv_dx2 = 1.0 / (dx * dx)
    C_half = 0.5 * (C_tilde[:-1] + C_tilde[1:])
    ab = np.zeros((3, N), dtype=np.complex128)
    rhs = np.zeros(N, dtype=np.complex128)

    ab[2, :-2] = C_half[:-1] * inv_dx2
    ab[1, 1:-1] = -(C_half[:-1] + C_half[1:]) * inv_dx2 + D_tilde[1:-1]
    ab[0, 2:] = C_half[1:] * inv_dx2
    if adv_tilde is not None:
        ab[2, :-2] -= adv_tilde[1:-1] / (2.0 * dx)
        ab[0, 2:]  += adv_tilde[1:-1] / (2.0 * dx)
    ab[1, 0] = -2.0 * C_half[0] * inv_dx2 + D_tilde[0]
    ab[0, 1] = 2.0 * C_half[0] * inv_dx2
    ab[1, N - 1] = 1.0
    rhs[N - 1] = 1.0

    W = solve_banded((1, 1), ab, rhs)
    Gamma_gm = -1j * np.pi * np.trapezoid(D_tilde * W, x)
    return W, Gamma_gm


def solve_disc_warp_bvp(M_msun, a_s, l_E=1.0, alpha1=0.03, alpha_damp=0.03,
                        stress_mode="alpha", gas_only=False, include_adv=False, N=250):
    M = M_msun * M_sun
    R_s = 2.0 * G * M / c**2
    aa = abs(a_s)
    eps = eps_NT(a_s)
    r_in_rs = 0.5 * r_isco(a_s)
    r_sg = find_r_sg(M_msun, l_E, eps, alpha1, stress_mode, r_in_rs, gas_only)

    r_start = max(r_in_rs * 1.02, 1.0)
    x_rs = np.linspace(math.log(r_start), math.log(r_sg), N)
    r_rs = np.exp(x_rs)
    R = r_rs * R_s
    r_rg = 2.0 * r_rs

    st = solve_ss_disc_vec(M_msun, r_rs, l_E, eps, alpha1, stress_mode, r_in_rs, gas_only)
    Sig = st["Sigma"]; H = st["H"]; hrs = st["H_over_R"]; Om_K = st["Omega"]; Mdot = st["Mdot"]

    # Exact Kerr orbital, epicyclic, and vertical frequencies (Kato 1990; LOP02 Eqs. 13-15)
    Om = (c**3 / (G * M)) / (r_rg**1.5 + a_s)
    dkap = 6.0 / r_rg - 8.0 * a_s / r_rg**1.5 + 3.0 * a_s**2 / r_rg**2
    dz   = 4.0 * a_s / r_rg**1.5 - 3.0 * a_s**2 / r_rg**2
    P_int = Sig * H**2 * Om_K**2  # vertically integrated pressure int p dz = Sigma H^2 Omega^2

    C_tilde = (P_int * R**3 / (dkap + 2j * alpha_damp)) / R
    D_tilde = R * Sig * R**3 * Om**2 * dz
    adv = (-1j * (Mdot / np.pi) * (R**2) * Om_K) if include_adv else None

    W, Gamma_gm = solve_lop02_tridiag(x_rs, C_tilde, D_tilde, adv_tilde=adv)
    Gamma_align = float(np.real(Gamma_gm))
    dG_dx = np.pi * D_tilde * np.imag(W)
    w_abs = np.abs(dG_dx)
    r_tq = float(np.exp(np.trapezoid(x_rs * w_abs, x_rs) / max(np.trapezoid(w_abs, x_rs), 1e-30)))

    idx_post = np.where((r_rs >= (9.0 / 4.0) * r_in_rs) & (hrs < alpha1))[0]
    whole_bw = (len(idx_post) == 0)
    r_bw = float(r_rs[idx_post[0]]) if not whole_bw else float(r_sg)

    M_sg_g = float(np.trapezoid(2.0 * np.pi * R * Sig, R))
    J_d_sg = float(np.trapezoid(2.0 * np.pi * R * Sig * np.sqrt(G * M * R), R))
    mask_bw = r_rs <= r_bw
    M_bw_g = float(np.trapezoid(2.0 * np.pi * R[mask_bw] * Sig[mask_bw], R[mask_bw])) if np.sum(mask_bw) > 1 else 0.0

    # Local-warp KPH08 angular-momentum flux strictly bounded above by true total disc J_d(R_sg)
    J_bw_flux = min(M_sg_g * math.sqrt(G * M * min(r_bw, r_sg) * R_s), J_d_sg)
    J_tq_flux = min(M_sg_g * math.sqrt(G * M * min(r_tq, r_sg) * R_s), J_d_sg)

    J_h = aa * G * M**2 / c
    tau_sg_s = M_sg_g / Mdot
    J_red = (J_h * J_d_sg) / (J_h + J_d_sg)
    t_bh_s = J_h / Gamma_align if abs(Gamma_align) > 0 else np.inf
    t_mut_s = J_red / Gamma_align if abs(Gamma_align) > 0 else np.inf

    # Nonlinearity diagnostics at unit outer tilt |W_inf| = 1
    psi_arr = np.abs(np.gradient(W, x_rs))
    psi_max = float(np.max(psi_arr))
    nl_ratio_max = float(np.max(psi_arr / np.sqrt(np.maximum(np.abs(dkap), 1e-12))))
    H_over_R_max = float(np.max(hrs))

    return dict(
        r_sg=r_sg, r_bw=r_bw, r_tq=r_tq, whole_bw=whole_bw,
        M_sg=M_sg_g / M, M_bw_frac=M_bw_g / max(M_sg_g, 1e-30),
        H_over_R_max=H_over_R_max,
        W_in=float(abs(W[0])), W_max=float(np.max(np.abs(W))),
        psi_max=psi_max, nl_ratio_max=nl_ratio_max,
        t_bh_tsg=t_bh_s / tau_sg_s, t_mut_tsg=t_mut_s / tau_sg_s,
        xi=max(0.0, tau_sg_s / t_mut_s) if t_mut_s > 0 else 0.0,
        Gamma_align=Gamma_align,
        Jd_sg_2Jh=J_d_sg / (2.0 * J_h),
        Jd_bw_2Jh=J_bw_flux / (2.0 * J_h),
        Jd_tq_2Jh=J_tq_flux / (2.0 * J_h),
        Jd_sg_a1=J_d_sg / (2.0 * G * M**2 / c),
        Jd_bw_a1=J_bw_flux / (2.0 * G * M**2 / c),
        Jd_tq_a1=J_tq_flux / (2.0 * G * M**2 / c),
    )


# =============================================================================
# 4. EXACT KERR INCLINED INNERMOST STABLE SPHERICAL ORBIT (ISSO) SOLVER
# =============================================================================
def kerr_R_coeffs(r, a, x):
    A = r**4 + a**2 * r**2 + 2.0 * a**2 * r
    dA = 4.0 * r**3 + 2.0 * a**2 * r + 2.0 * a**2
    ddA = 12.0 * r**2 + 2.0 * a**2
    B = -2.0 * a * x * r
    dB = -2.0 * a * x
    ddB = 0.0
    C = -(r**2 - 2.0 * r + a**2 * (1.0 - x**2))
    dC = -(2.0 * r - 2.0)
    ddC = -2.0
    D = -(r**4 - 2.0 * r**3 + a**2 * r**2)
    dD = -(4.0 * r**3 - 6.0 * r**2 + 2.0 * a**2 * r)
    ddD = -(12.0 * r**2 - 12.0 * r + 2.0 * a**2)
    return (A, B, C, D), (dA, dB, dC, dD), (ddA, ddB, ddC, ddD)


def solve_spherical_EL(r, a, x):
    (A, B, C, D), (dA, dB, dC, dD), _ = kerr_R_coeffs(r, a, x)
    p2 = dD * C - D * dC
    p1 = 2.0 * (dD * B - D * dB)
    p0 = dD * A - D * dA
    disc = p1**2 - 4.0 * p2 * p0
    if disc < 0.0:
        return None
    sols = []
    sd = math.sqrt(disc)
    for sgn in (+1.0, -1.0):
        u = (-p1 + sgn * sd) / (2.0 * p2)
        if u <= 0.0:
            continue
        denom = A + 2.0 * B * u + C * u**2
        if denom > 0.0 and (-D / denom) > 0.0:
            E = math.sqrt(-D / denom)
            sols.append((E, u * E))
    if not sols:
        return None
    sols.sort(key=lambda t: t[0])
    return sols[0]


def solve_isso(a, x, r_hint=None):
    """Exact Kerr ISSO (R = R' = R'' = 0) for spin a >= 0 and inclination x = L_z / sqrt(L_z^2 + Q)."""
    if a < 1e-7:
        return 6.0, math.sqrt(8.0 / 9.0), math.sqrt(12.0)

    def Rdd(r):
        sol = solve_spherical_EL(r, a, x)
        if sol is None:
            return -1e10
        E, L = sol
        _, _, (ddA, ddB, ddC, ddD) = kerr_R_coeffs(r, a, x)
        return ddA * E**2 + 2.0 * ddB * E * L + ddC * L**2 + ddD

    if r_hint is not None:
        r_lo = max(1.03, r_hint - 0.6)
        r_hi = min(9.5, r_hint + 0.6)
        v_lo = Rdd(r_lo); v_hi = Rdd(r_hi)
        if v_lo > -1e9 and v_hi > -1e9 and v_lo * v_hi <= 0.0:
            r0 = brentq(Rdd, r_lo, r_hi, xtol=1e-11)
            E, L = solve_spherical_EL(r0, a, x)
            return r0, E, L

    rs = np.linspace(9.5, 1.03, 140)
    pr = rs[0]; pv = Rdd(pr)
    for r in rs[1:]:
        v = Rdd(r)
        if v > -1e9 and pv * v <= 0.0:
            r0 = brentq(Rdd, r, pr, xtol=1e-11)
            E, L = solve_spherical_EL(r0, a, x)
            return r0, E, L
        if v > -1e9:
            pr, pv = r, v
    return r_isco(a * x), E_isco(a * x), L_isco_abs(a * x)


class FastBilinear2D:
    def __init__(self, xg, yg, Z):
        self.xg = np.asarray(xg, dtype=np.float64)
        self.yg = np.asarray(yg, dtype=np.float64)
        self.Z = np.asarray(Z, dtype=np.float64)
        self.nx = len(self.xg)
        self.ny = len(self.yg)
        self.x0 = float(self.xg[0])
        self.dx = float((self.xg[-1] - self.xg[0]) / (self.nx - 1))
        self.uniform_x = bool(np.allclose(np.diff(self.xg), self.dx))
        self.y0 = float(self.yg[0])
        self.dy = float((self.yg[-1] - self.yg[0]) / (self.ny - 1))
        self.uniform_y = bool(np.allclose(np.diff(self.yg), self.dy))

    def __call__(self, x, y):
        if self.uniform_x:
            fx = (x - self.x0) / self.dx
            ix = int(fx)
            if ix < 0: ix = 0; tx = 0.0
            elif ix >= self.nx - 1: ix = self.nx - 2; tx = 1.0
            else: tx = fx - ix
        else:
            if x <= self.xg[0]: ix = 0; tx = 0.0
            elif x >= self.xg[-1]: ix = self.nx - 2; tx = 1.0
            else:
                ix = int(np.searchsorted(self.xg, x) - 1)
                tx = (x - self.xg[ix]) / (self.xg[ix + 1] - self.xg[ix])

        if self.uniform_y:
            fy = (y - self.y0) / self.dy
            iy = int(fy)
            if iy < 0: iy = 0; ty = 0.0
            elif iy >= self.ny - 1: iy = self.ny - 2; ty = 1.0
            else: ty = fy - iy
        else:
            if y <= self.yg[0]: iy = 0; ty = 0.0
            elif y >= self.yg[-1]: iy = self.ny - 2; ty = 1.0
            else:
                iy = int(np.searchsorted(self.yg, y) - 1)
                ty = (y - self.yg[iy]) / (self.yg[iy + 1] - self.yg[iy])

        Z = self.Z
        z00 = Z[ix, iy]; z10 = Z[ix + 1, iy]
        z01 = Z[ix, iy + 1]; z11 = Z[ix + 1, iy + 1]
        return (1.0 - tx) * ((1.0 - ty) * z00 + ty * z01) + tx * ((1.0 - ty) * z10 + ty * z11)


def compute_Rdiff_max(M_msun, a_s, l_E, alpha1, alpha2, stress_mode):
    """Global maximum of diffusive warp parameter R_diff = omega_LT / (nu_2/R^2)
    outside the bending-wave zone (r >= r_bw) and inside r_sg."""
    aa = abs(a_s); eps = eps_NT(a_s); r_in = 0.5 * r_isco(a_s)
    r_sg = find_r_sg(M_msun, l_E, eps, alpha1, stress_mode, r_in)
    r_grid = np.geomspace((9.0 / 4.0) * r_in, max(r_sg, 10.0), 220)
    st = solve_ss_disc_vec(M_msun, r_grid, l_E, eps, alpha1, stress_mode, r_in)
    hrs = st["H_over_R"]
    idx_diff = np.where(hrs < alpha1)[0]
    if len(idx_diff) == 0:
        return 0.0, r_sg, r_sg
    r_bw = float(r_grid[idx_diff[0]])
    Rdiff = aa / (math.sqrt(2.0) * alpha2 * hrs[idx_diff]**2 * r_grid[idx_diff]**1.5)
    return float(np.max(Rdiff)), r_bw, float(r_sg)


def bardeen_step_eq(M, a_mag, dM0, prograde, a_max=0.998, sub_mult=12.0):
    """2nd-order midpoint (RK2) integration of exact Bardeen (1970) equatorial spin-mass ODE."""
    s = a_mag if prograde else -a_mag
    n = max(1, int(math.ceil(sub_mult * dM0 / M)))
    dm0 = dM0 / n
    dt_acc = 0.0
    for _ in range(n):
        _, E1, e1, L1 = kerr_isco_EL(s)
        dM1 = E1 * dm0
        ds1 = (L1 / E1 - 2.0 * s) * (dM1 / M)
        s_mid = min(a_max, s + 0.5 * ds1)
        M_mid = M + 0.5 * dM1
        _, E2, e2, L2 = kerr_isco_EL(s_mid)
        dM = E2 * dm0
        dt_acc += (e2 / E2) * (dM / M_mid) * t_Edd
        s += (L2 / E2 - 2.0 * s_mid) * (dM / M_mid)
        if s > a_max: s = a_max
        M += dM
    return M, abs(s), dt_acc, (s >= 0.0)


def madau14_L_over_LE(a, mdot_16):
    """Madau, Haardt & Dotti (2014) Eqs. (3)-(6) slim-disc fit (mdot_16 = Mdot / (16 L_E / c^2))."""
    a_c = float(np.clip(a, 0.0, 0.998))
    A = (0.9663 - 0.9292 * a_c)**(-0.5639)
    B = (4.627  - 4.445  * a_c)**(-0.5524)
    C = (827.3  - 718.1  * a_c)**(-0.7060)
    return A * (0.985 / (1.0 / mdot_16 + B) + 0.015 / (1.0 / mdot_16 + C))


def slim_disc_e_folding(a, mdot_16):
    l_E = madau14_L_over_LE(a, mdot_16)
    eps = l_E / (16.0 * mdot_16)
    tau = t_Edd / (16.0 * mdot_16 * (1.0 - eps))
    return tau, l_E, eps


def lowell25_thin_mad(a):
    """Exact Lowell et al. (2025, arXiv:2502.17559) Eqs. (4)-(5), (21)-(22) & (30)-(32) for h/r = 0.1 thin MAD."""
    aa = float(np.clip(a, -0.998, 0.998))
    r_h = 1.0 + math.sqrt(1.0 - aa * aa)
    Om_H = aa / (2.0 * r_h) if abs(aa) > 1e-12 else 0.0
    if aa >= 0.0:
        eta_thick = (106.3 * aa**4 + 39.5 * aa**2) / 100.0
        k_thin = 0.24 * (aa**0.4) + 0.2 if aa > 0.0 else 0.2
    else:
        eta_thick = (-19.8 * aa**4 + 48.9 * aa**2) / 100.0
        k_thin = 0.16 * (abs(aa)**0.15) + 0.2
    eta_EM = 0.5 * eta_thick
    _, e_NT, eps_nt, L_abs = kerr_isco_EL(aa)
    l_NT = L_abs * (1.0 if aa >= 0.0 else -1.0)
    em_term = (eta_EM / (k_thin * Om_H) - 2.0 * aa * eta_EM) if abs(aa) > 1e-10 else 0.0
    s_tot = 0.4 * l_NT - 0.85 * e_NT * 2.0 * aa - em_term
    e_in = 0.85 * e_NT - eta_EM
    return s_tot, e_in, eta_EM, eps_nt


def main():
    t0_wall = time.time()

    # =========================================================================
    # SECTION 1: COSMOLOGY, COMPLETE z > 7.5 CATALOG & BARDEEN-THORNE BOUNDS
    # =========================================================================
    print("=" * 114)
    print("SECTION 1: COSMOLOGY, COMPLETE 2026 z > 7.5 CATALOG (ZT26 TABLE A.1 + WOLF+26) & COHERENT BARDEEN-THORNE BOUNDS")
    print("=" * 114)

    t_z30 = cosmic_age_myr(30.0)
    t_z215 = cosmic_age_myr(21.5)
    t_z20 = cosmic_age_myr(20.0)
    t_z14 = cosmic_age_myr(14.0)
    t_DA = cosmic_age_myr(8.129)
    t_DA_P18TT = cosmic_age_myr(8.129, H0=H0_P18TT, Om=Om_P18TT, Or=Or_P18TT)
    t_DA_noRad = cosmic_age_myr(8.129, Or=0.0)
    t_z20_noRad = cosmic_age_myr(20.0, Or=0.0)
    t_J0313 = cosmic_age_myr(7.6423)

    dt_DA30  = t_DA - t_z30
    dt_DA215 = t_DA - t_z215
    dt_DA20  = t_DA - t_z20
    dt_DA20_noRad = t_DA_noRad - t_z20_noRad
    dt_DA14  = t_DA - t_z14

    print(f"Primordial X={X_prim}: kappa_es={kappa_es:.5f} cm^2/g, t_Edd={t_Edd:.3f} Myr "
          f"(Wolf+26 conv: {t_Edd_W26:.1f} Myr; pure H: {t_Edd_pureH:.3f} Myr; ZT26 kappa=0.34: {t_Edd_ZT26:.3f} Myr)")
    print(f"Planck 2018+BAO ages (Or=9.2e-5): z=30: {t_z30:.2f} | z=21.5: {t_z215:.2f} | z=20: {t_z20:.2f} | z=14: {t_z14:.2f} Myr")
    print(f"Dun Aonghasa (z=8.129): {t_DA:.2f} Myr (P18TT: {t_DA_P18TT:.2f} Myr, Wolf+26 Or=0: {t_DA_noRad:.2f} Myr; t(20,Or=0)={t_z20_noRad:.2f} Myr)")
    print(f"  Budgets to Dun Aonghasa: z=30: {dt_DA30:.2f} | z=21.5: {dt_DA215:.2f} | z=20: {dt_DA20:.2f} (Or=0: {dt_DA20_noRad:.2f}) | z=14: {dt_DA14:.2f} Myr")
    print(f"J0313-1806 (z=7.6423): {t_J0313:.2f} Myr (Dun Aonghasa is {t_J0313-t_DA:.2f} Myr earlier than J0313-1806, "
          f"{cosmic_age_myr(7.5)-t_DA:.2f} Myr earlier than z=7.5)")

    Mrat_0, dt_0, tau_998 = coherent_spinup_exact(0.0, 0.998)
    Mrat_m, dt_m, _ = coherent_spinup_exact(-0.998, 0.998)
    tau_cap = t_Edd * 0.300 / 0.700
    tau_Schw = t_Edd * eps_NT(0.0) / (1.0 - eps_NT(0.0))
    tau_e010 = t_Edd * 0.10 / 0.90
    print(f"\nBardeen-Thorne spin-up (a_max=0.998, eps_NT={eps_NT(0.998):.5f}, tau_asym={tau_998:.2f} Myr; "
          f"Thorne cap eps=0.300 => tau={tau_cap:.2f} Myr):")
    print(f"  a0=0.000 -> 0.998: M_rat={Mrat_0:.6f}, dt_spinup={dt_0:.2f} Myr")
    print(f"  a0=-0.998 -> 0.998: M_rat={Mrat_m:.6f}, dt_spinup={dt_m:.2f} Myr")
    print(f"  Schwarzschild a=0 (eps={eps_NT(0.0):.5f}): tau={tau_Schw:.2f} Myr; fixed eps=0.10 (primordial): tau={tau_e010:.2f} Myr")

    # Deterministic 2nd-order RK2 convergence check of bardeen_step_eq against exact quadrature
    M_t1, a_t1, dt_t1, _ = bardeen_step_eq(1.0, 0.0, 1.0, True, sub_mult=60.0)
    err_M1 = abs(M_t1 - math.sqrt(r_isco(0.0) / r_isco(a_t1))) / math.sqrt(r_isco(0.0) / r_isco(a_t1))
    _, dt_ex1, _ = coherent_spinup_exact(0.0, a_t1)
    err_t1 = abs(dt_t1 - dt_ex1) / dt_ex1
    M_t2, a_t2, dt_t2, _ = bardeen_step_eq(1.0, 0.0, 1.0, True, sub_mult=120.0)
    err_M2 = abs(M_t2 - math.sqrt(r_isco(0.0) / r_isco(a_t2))) / math.sqrt(r_isco(0.0) / r_isco(a_t2))
    _, dt_ex2, _ = coherent_spinup_exact(0.0, a_t2)
    err_t2 = abs(dt_t2 - dt_ex2) / dt_ex2
    print(f"  Deterministic RK2 check (n=60->120 at a={a_t2:.4f}): dM/M={err_M1:.2e}->{err_M2:.2e} ({err_M1/err_M2:.2f}x), "
          f"dt/t={err_t1:.2e}->{err_t2:.2e} ({err_t1/err_t2:.2f}x)")
    assert err_M2 < 1e-4 and err_t2 < 2.5e-4 and (err_M1 / err_M2) > 3.5

    # -------------------------------------------------------------------------
    # COMPLETE 2026 z > 7.5 CATALOG:
    # EVERY z > 7.5 row from Table A.1 of arXiv:2610.07947 (43 rows, 18 objects)
    # + 5 single-epoch calibrations of Dun Aonghasa (arXiv:2611.31385, 1 object)
    # + spectroscopic-redshift variant of UHZ1 (z_spec = 10.073)
    # = 49 z > 7.5 rows covering 19 distinct physical objects!
    # Note: UNCOVER DR1 13556 (Ananna+24, RA=3.640410, Dec=-30.386436) is the
    # identical sky object as UNCOVER_20466 (Kokorev+23, RA=3.640408, Dec=-30.386438).
    # Tuple: (obj_id, calib_label, z_exact, z_zt26, logM, sig_minus, sig_plus, method, kind, in_zt26, source)
    # kind in {'point', 'lower', 'upper', 'm_edd_min'}
    # -------------------------------------------------------------------------
    CATALOG_ZGT75 = [
        # --- Post-ZT26 discovery: Wolf+26 (arXiv:2611.31385) ---
        ("J1504+6252",        "VP06 Hb",            8.129,  None,  8.56, 0.43, 0.43, "virial", "point",     False, "Wolf+26 2611.31385"),
        ("J1504+6252",        "W26 Hb",             8.129,  None,  8.33, 0.38, 0.38, "virial", "point",     False, "Wolf+26 2611.31385"),
        ("J1504+6252",        "DB20 Hb",            8.129,  None,  8.89, 0.40, 0.40, "virial", "point",     False, "Wolf+26 2611.31385"),
        ("J1504+6252",        "W26 MgII",           8.129,  None,  8.50, 0.39, 0.39, "virial", "point",     False, "Wolf+26 2611.31385"),
        ("J1504+6252",        "VO09 MgII",          8.129,  None,  8.76, 0.55, 0.55, "virial", "point",     False, "Wolf+26 2611.31385"),
        # --- ZT26 Table A.1: Virial broad-line z > 7.5 objects (32 rows, 12 objects) ---
        ("ULAS J1342+0928",   "VO09 MgII (B18)",    7.5413, 7.54,  8.89, 0.12, 0.15, "virial", "point",     True,  "ZT26 / Banados+18"),
        ("ULAS J1342+0928",   "VO09 MgII (Y21)",    7.5413, 7.54,  8.91, 0.11, 0.09, "virial", "point",     True,  "ZT26 / Yang+21"),
        ("ULAS J1342+0928",   "GH05 Ha (B25)",      7.5413, 7.54,  8.60, 0.03, 0.03, "virial", "point",     True,  "ZT26 / Bosman+25"),
        ("PSO J1007+2115",    "VO09 MgII (Y20)",    7.515,  7.52,  9.18, 0.06, 0.05, "virial", "point",     True,  "ZT26 / Yang+20"),
        ("PSO J1007+2115",    "VO09 MgII (Y21)",    7.515,  7.52,  9.16, 0.07, 0.06, "virial", "point",     True,  "ZT26 / Yang+21"),
        ("PSO J1007+2115",    "VP06 Hb (L24a)",     7.515,  7.52,  8.85, 0.04, 0.02, "virial", "point",     True,  "ZT26 / Liu+24"),
        ("PSO J1007+2115",    "VP06 Hb (L24b)",     7.515,  7.52,  9.40, 0.04, 0.03, "virial", "point",     True,  "ZT26 / Liu+24"),
        ("PSO J1007+2115",    "GH05 Ha (B25)",      7.515,  7.52,  8.93, 0.05, 0.04, "virial", "point",     True,  "ZT26 / Bosman+25"),
        ("PSO J1007+2115",    "KI10 Paa (B25)",     7.515,  7.52,  8.74, 0.06, 0.05, "virial", "point",     True,  "ZT26 / Bosman+25"),
        ("PSO J1007+2115",    "KI15 Pab (B25)",     7.515,  7.52,  8.60, 0.03, 0.03, "virial", "point",     True,  "ZT26 / Bosman+25"),
        ("J0313-1806",        "VO09 MgII (W21)",    7.6423, 7.64,  9.20, 0.12, 0.10, "virial", "point",     True,  "ZT26 / Wang+21"),
        ("J0313-1806",        "VO09 MgII (Y21)",    7.6423, 7.64,  9.21, 0.12, 0.10, "virial", "point",     True,  "ZT26 / Yang+21"),
        ("J0313-1806",        "GH05 Ha (B25)",      7.6423, 7.64,  8.88, 0.04, 0.04, "virial", "point",     True,  "ZT26 / Bosman+25"),
        ("J0313-1806",        "KI10 Paa (B25)",     7.6423, 7.64,  8.83, 0.10, 0.08, "virial", "point",     True,  "ZT26 / Bosman+25"),
        ("J0313-1806",        "KI15 Pab (B25)",     7.6423, 7.64,  9.02, 0.05, 0.05, "virial", "point",     True,  "ZT26 / Bosman+25"),
        ("J0313-1806",        "SG24 Hb (W26)",      7.6423, 7.64,  9.21, 0.45, 0.45, "virial", "point",     True,  "ZT26 / Wolf+26 2512.15881"),
        ("J0313-1806",        "SG24 MgII (W26)",    7.6423, 7.64,  9.50, 0.47, 0.47, "virial", "point",     True,  "ZT26 / Wolf+26 2512.15881"),
        ("CEERS_1019",        "GH05 Hb (L23)",      8.68,   8.68,  6.95, 0.37, 0.37, "virial", "point",     True,  "ZT26 / Larson+23"),
        ("UNCOVER_20466",     "GH05 Hb (K23)",      8.502,  8.50,  8.17, 0.42, 0.42, "virial", "point",     True,  "ZT26 / Kokorev+23 2308.11610"),
        ("UNCOVER_20466",     "GH05 L5100 (K23)",   8.502,  8.50,  8.01, 0.40, 0.40, "virial", "point",     True,  "ZT26 / Kokorev+23 2308.11610"),
        ("UNCOVER_20466",     "GH05 Hb (J26)",      8.502,  8.50,  7.45, 0.40, 0.40, "virial", "point",     True,  "ZT26 / Jones+26"),
        ("UNCOVER_20466",     "VP06 Hb (J26)",      8.502,  8.50,  7.57, 0.40, 0.40, "virial", "point",     True,  "ZT26 / Jones+26"),
        ("UNCOVER_20466",     "VP06 L5100 (J26)",   8.502,  8.50,  7.58, 0.40, 0.40, "virial", "point",     True,  "ZT26 / Jones+26"),
        ("GN-z11",            "VO09 MgII (M24)",    10.60,  10.60, 6.20, 0.30, 0.30, "virial", "point",     True,  "ZT26 / Maiolino+24 2305.12492"),
        ("RUBIES-EGS-966323", "AD11 Hb (low)",      8.35,   8.35,  6.03, 0.28, 0.30, "virial", "point",     True,  "ZT26 / Wang+24"),
        ("RUBIES-EGS-966323", "AD11 Hb (mid)",      8.35,   8.35,  8.39, 0.12, 0.15, "virial", "point",     True,  "ZT26 / Wang+24"),
        ("RUBIES-EGS-966323", "AD11 Hb (high)",     8.35,   8.35,  8.45, 0.14, 0.12, "virial", "point",     True,  "ZT26 / Wang+24"),
        ("CANUCS-LRD-z8.6",   "GH05 Hb (T25)",      8.63,   8.63,  8.00, 0.22, 0.20, "virial", "point",     True,  "ZT26 / Tripodi+25"),
        ("CAPERS-LRD-z9",     "GH05 Hb (T25)",      9.288,  9.29,  7.58, 0.15, 0.15, "virial", "point",     True,  "ZT26 / Taylor+25 2505.04609"),
        ("JADES GS-20057765", "RV16 Ha (J26)",      8.91,   8.91,  7.33, 0.70, 0.62, "virial", "point",     True,  "ZT26 / Juodzbalis+26"),
        ("JADES GS-20030333", "RV16 Ha (J26)",      7.89,   7.89,  7.42, 0.48, 0.65, "virial", "point",     True,  "ZT26 / Juodzbalis+26"),
        ("C3D-z7AGN-1",       "GH05 Hb (L26)",      7.65,   7.65,  8.60, 0.33, 0.35, "virial", "point",     True,  "ZT26 / Lin+26"),
        # --- ZT26 Table A.1: UV accretion-disc / SED modelling z > 7.5 (7 rows, 6 objects; 4 new) ---
        ("MoM-z14",           "UV disc fit (F26)",  14.44,  14.44, 6.90, None, None, "uv_sed", "m_edd_min", True,  "ZT26 / Fabian+26 2509.05459"),
        ("JADES GS-z14-1",    "UV disc fit (F26)",  13.86,  13.86, 6.40, None, None, "uv_sed", "m_edd_min", True,  "ZT26 / Fabian+26 2509.05459"),
        ("GHZ2 (GLASS-z12)",  "UV disc fit (F26)",  12.34,  12.34, 6.90, None, None, "uv_sed", "m_edd_min", True,  "ZT26 / Fabian+26 2509.05459"),
        ("GHZ2 (GLASS-z12)",  "SED model (CO26)",   12.34,  12.34, 7.20, 0.04, 0.04, "uv_sed", "point",     True,  "ZT26 / ChavezOrtiz+26"),
        ("GN-z11",            "UV disc fit (F26)",  10.60,  10.60, 7.05, None, None, "uv_sed", "m_edd_min", True,  "ZT26 / Fabian+26 2509.05459"),
        ("COSW-106725",       "SED lolim (L24)",    7.70,   7.70,  8.81, None, None, "uv_sed", "lower",     True,  "ZT26 / Lambrides+24"),
        ("ULAS J1342+0928",   "UV disc fit (T26)",  7.5413, 7.54,  9.20, 0.20, 0.20, "uv_sed", "point",     True,  "ZT26 / Trefoloni+26"),
        # --- ZT26 Table A.1: X-ray luminosity z > 7.5 (4 rows in ZT26 + UHZ1 z_spec variant) ---
        ("UHZ1",              "X-ray (z_phot)",     10.30,  10.30, 7.60, 0.30, 0.30, "xray",   "point",     True,  "ZT26 / Bogdan+24 2305.15458"),
        ("UHZ1",              "X-ray (z_spec)",     10.073, None,  7.60, 0.30, 0.30, "xray",   "point",     False, "Goulding+23 / Wolf+26"),
        ("UNCOVER_20466",     "X-ray uplim 13556",  8.502,  8.50,  7.20, None, None, "xray",   "upper",     True,  "ZT26 / Ananna+24 2404.19010"),
        ("GHZ9",              "X-ray (G=2.3)",      10.145, 10.14, 8.20, 0.09, 0.08, "xray",   "point",     True,  "ZT26 / Napolitano+25 2410.18763"),
        ("GHZ9",              "X-ray (G=1.8)",      10.145, 10.14, 7.68, 0.09, 0.07, "xray",   "point",     True,  "ZT26 / Napolitano+25 2410.18763"),
    ]

    # Boundary z = 7.50 entry listed in ZT26 Table A.1 (line 1144, Yang+26 2607.03432)
    CATALOG_Z750_BOUNDARY = [
        ("EUCL J052209.82-512709.2", "VP06 CIV (Y26)", 7.50, 7.50, 7.60, 0.40, 0.40, "virial", "point", True, "ZT26 / Yang+26 2607.03432"),
    ]

    zt26_rows = [r for r in CATALOG_ZGT75 if r[9]]
    assert len(zt26_rows) == 43, f"Expected 43 z>7.5 rows from ZT26 Table A.1, got {len(zt26_rows)}"
    assert len(CATALOG_ZGT75) == 49, f"Expected 49 total z>7.5 rows, got {len(CATALOG_ZGT75)}"

    print(f"\nCOMPLETE z > 7.5 CATALOG ({len(CATALOG_ZGT75)} rows: {len(zt26_rows)} from ZT26 Table A.1 + 5 Dun Aonghasa + 1 UHZ1 z_spec):")
    print(f"{'Object':>20s} {'Calibration':>18s} {'z':>6s} {'t_obs':>6s} {'logM':>6s} {'meth':>6s} | "
          f"{'tau30(100)':>10s} {'tau20(100)':>10s} | {'Mseed^coh(z30)':>14s} {'Mseed^coh(z20)':>14s} {'coh(-1sig,z30)':>14s}")

    obj_map = OrderedDict()
    max_zround_diff = 0.0
    for row in CATALOG_ZGT75:
        obj, cal, z, z_zt, lm, sm, sp, meth, kind, in_zt, src = row
        t_obs = cosmic_age_myr(z)
        M_obs = 10.0**lm
        dt30 = t_obs - t_z30
        dt20 = t_obs - t_z20
        tau30 = dt30 / math.log(M_obs / 100.0)
        tau20 = dt20 / math.log(M_obs / 100.0)
        ms30 = coherent_min_seed(M_obs, dt30, a0=0.0)
        ms20 = coherent_min_seed(M_obs, dt20, a0=0.0)
        if z_zt is not None and abs(z_zt - z) > 1e-6:
            ms30_zt = coherent_min_seed(M_obs, cosmic_age_myr(z_zt) - t_z30, a0=0.0)
            max_zround_diff = max(max_zround_diff, abs(ms30 - ms30_zt) / ms30)
        if sm is not None:
            ms30_lo = coherent_min_seed(10.0**(lm - sm), dt30, a0=0.0)
            lo_str = f"{ms30_lo:14.2e}"
        else:
            ms30_lo = None
            tag_map = {"m_edd_min": "--- (m_Edd)", "lower": "--- (lo lim)", "upper": "--- (up lim)"}
            lo_str = f"{tag_map[kind]:>14s}"
        pfx = ">=" if kind == "lower" else ("< " if kind == "upper" else "  ")
        print(f"{obj:>20s} {cal:>18s} {z:6.3f} {t_obs:6.1f} {pfx}{lm:4.2f} {meth:>6s} | "
              f"{tau30:10.2f} {tau20:10.2f} | {pfx}{ms30:12.2e} {pfx}{ms20:12.2e} {lo_str}")
        obj_map.setdefault(obj, []).append(dict(
            cal=cal, z=z, lm=lm, sm=sm, sp=sp, meth=meth, kind=kind,
            tau30=tau30, tau20=tau20, ms30=ms30, ms20=ms20, ms30_lo=ms30_lo, src=src
        ))

    # Boundary z = 7.50 object
    print("-" * 114)
    for obj, cal, z, z_zt, lm, sm, sp, meth, kind, in_zt, src in CATALOG_Z750_BOUNDARY:
        t_obs = cosmic_age_myr(z); M_obs = 10.0**lm
        dt30 = t_obs - t_z30; dt20 = t_obs - t_z20
        tau30 = dt30 / math.log(M_obs / 100.0)
        tau20 = dt20 / math.log(M_obs / 100.0)
        ms30 = coherent_min_seed(M_obs, dt30, a0=0.0)
        ms20 = coherent_min_seed(M_obs, dt20, a0=0.0)
        ms30_lo = coherent_min_seed(10.0**(lm - sm), dt30, a0=0.0)
        print(f"Boundary z=7.50 (ZT26 Table A.1): {obj} ({cal}), z={z:.2f}, t_obs={t_obs:.1f} Myr, logM={lm:.2f}+-{sm:.2f} | "
              f"tau30={tau30:.2f}, tau20={tau20:.2f} Myr | Mseed^coh(z30)={ms30:.2e}, (z20)={ms20:.2e}, (-1sig,z30)={ms30_lo:.2e} Msun")
        assert abs(tau30 - 46.17) < 0.02 and abs(tau20 - 40.03) < 0.02

    assert len(obj_map) == 19, f"Expected 19 distinct z>7.5 objects, got {len(obj_map)}"
    assert max_zround_diff < 0.005, f"Unexpected z-rounding sensitivity: {max_zround_diff}"
    print(f"\nMax relative difference between primary-source z and ZT26 2-decimal rounded z: {100.0*max_zround_diff:.3f}% (< 0.5%)")

    # Per-distinct-object summary and rigorous classification
    cls_strict_gt1e6 = []       # All non-upper-limit rows > 1e6 AND all -1sig > 1e6 (where sigma exists)
    cls_central_only_gt1e6 = [] # All non-upper-limit central rows > 1e6, but -1sig crosses <= 1e6
    cls_template_dep = []       # Multiple estimates straddle 1e6
    cls_lower_mass = []         # Primary (virial or sole UV) central estimate <= 1e6 at z=30

    print(f"\nPER-DISTINCT-OBJECT SUMMARY ACROSS ALL {len(obj_map)} DISTINCT z > 7.5 OBJECTS:")
    print(f"{'Object':>20s} {'Rows':>4s} {'z':>6s} {'Methods':>13s} | {'Mseed^coh(z30) range':>23s} | {'min -1sig (z30)':>15s} | {'Classification'}")
    for obj, rlist in obj_map.items():
        meths = "/".join(sorted(set(r["meth"] for r in rlist)))
        non_up = [r for r in rlist if r["kind"] != "upper"]
        vir_rows = [r for r in non_up if r["meth"] == "virial"]
        ms30_vals = [r["ms30"] for r in non_up]
        lo_vals = [r["ms30_lo"] for r in non_up if r["ms30_lo"] is not None]
        lo_min = min(lo_vals) if lo_vals else None
        lo_s = f"{lo_min:15.2e}" if lo_min is not None else f"{'---':>15s}"
        rng_s = f"{min(ms30_vals):.2e}..{max(ms30_vals):.2e}" if len(ms30_vals) > 1 else f"{ms30_vals[0]:.2e}"

        # Classify cleanly:
        if all(v > 1e6 for v in ms30_vals) and (lo_min is None or lo_min > 1e6) and not any(r["kind"] == "upper" for r in rlist):
            cls_tag = "ALWAYS > 1e6 (incl. -1sig)"
            cls_strict_gt1e6.append((obj, meths, min(ms30_vals), max(ms30_vals), lo_min))
        elif all(v > 1e6 for v in ms30_vals):
            cls_tag = "CENTRAL > 1e6 (-1sig/X-up < 1e6)"
            cls_central_only_gt1e6.append((obj, meths, min(ms30_vals), max(ms30_vals), lo_min))
        elif len(vir_rows) > 1 and min(r["ms30"] for r in vir_rows) <= 1e6 < max(r["ms30"] for r in vir_rows):
            cls_tag = "SED-TEMPLATE DEPENDENT"
            cls_template_dep.append((obj, meths, min(ms30_vals), max(ms30_vals), lo_min))
        else:
            # GN-z11 (virial <= 1e6, UV > 1e6), CEERS_1019, JADES GS-20030333, JADES GS-z14-1
            cls_tag = "COMPATIBLE <= 1e6 AT z=30"
            cls_lower_mass.append((obj, meths, min(ms30_vals), max(ms30_vals), lo_min))
        print(f"{obj:>20s} {len(rlist):4d} {rlist[0]['z']:6.3f} {meths:>13s} | {rng_s:>23s} | {lo_s} | {cls_tag}")

    # Programmatic assertions addressing Reviewer Request 2 verbatim:
    assert len(cls_strict_gt1e6) == 12
    assert len(cls_central_only_gt1e6) == 2
    assert len(cls_template_dep) == 1
    assert len(cls_lower_mass) == 4
    # Check reviewer-cited objects explicitly:
    ms_gs20057765_z30 = obj_map["JADES GS-20057765"][0]["ms30"]
    ms_gs20057765_z20 = obj_map["JADES GS-20057765"][0]["ms20"]
    ms_gs20030333_z30 = obj_map["JADES GS-20030333"][0]["ms30"]
    ms_gs20030333_z20 = obj_map["JADES GS-20030333"][0]["ms20"]
    ms_c3d_z30        = obj_map["C3D-z7AGN-1"][0]["ms30"]
    ms_c3d_lo         = obj_map["C3D-z7AGN-1"][0]["ms30_lo"]
    assert ms_gs20057765_z30 > 1e6 and ms_gs20057765_z20 > 1e6
    assert ms_gs20030333_z30 < 1e6 and ms_gs20030333_z20 > 1e6
    assert ms_c3d_z30 > 1e6 and ms_c3d_lo > 1e6
    virial_objs = [o for o, rl in obj_map.items() if any(r["meth"] == "virial" for r in rl)]
    assert len(virial_objs) == 13
    print(f"\nComplete catalog consistency verified across all {len(CATALOG_ZGT75)} z > 7.5 rows / {len(obj_map)} distinct objects ({len(virial_objs)} virial):")
    print(f"  - 12 distinct objects (7 virial + 2 X-ray + 3 UV/SED) exceed 1e6 Msun across ALL estimates & at -1sig (where reported):")
    print(f"      7 virial + 2 X-ray (9 objects with Gaussian sigma): central = 2.45e6-8.83e7 Msun, -1sig >= 1.72e6 Msun")
    print(f"      3 UV/SED (COSW-106725 >= 1.87e7, GHZ2 1.26e6-2.52e6, MoM-z14 1.83e6 Msun)")
    unc_up = [r["ms30"] for r in obj_map["UNCOVER_20466"] if r["kind"] == "upper"][0]
    print(f"  - 2 distinct virial objects exceed 1e6 Msun centrally but cross <= 1e6 at -1sig: "
          f"UNCOVER_20466 (1.27e6-6.68e6 central; -1sig down to 5.07e5; X-ray uplim < {unc_up:.2e}) & "
          f"JADES GS-20057765 ({ms_gs20057765_z30:.2e} central z=30, {ms_gs20057765_z20:.2e} z=20; -1sig 2.34e5)")
    print(f"  - 1 distinct virial object is template-dependent: RUBIES-EGS-966323 (4.48e4 to 1.18e7 Msun)")
    print(f"  - 4 distinct lower-mass z > 7.5 objects are compatible with <= 1e6 Msun heavy seeds at z=30: "
          f"GN-z11 virial (1.62e5), CEERS_1019 (4.39e5), JADES GS-20030333 ({ms_gs20030333_z30:.2e} z=30; {ms_gs20030333_z20:.2e} z=20), "
          f"and UV-fit JADES GS-z14-1 (5.30e5 Msun)")

    # -------------------------------------------------------------------------
    # REQUEST 3: EXACT ATTRIBUTION & MATCHED-t_Edd WOLF+26 (2611.31385) COMPARISON
    # -------------------------------------------------------------------------
    M_DA = 10.0**8.56
    print("\nDun Aonghasa (VP06, logM=8.56 => 3.631e8 Msun) Coherent Thin-Disc Sensitivity & Exact Wolf+26 Comparison:")
    m_da_z30_prim = coherent_min_seed(M_DA, dt_DA30, 0.0, t_E=t_Edd)
    m_da_z20_prim = coherent_min_seed(M_DA, dt_DA20, 0.0, t_E=t_Edd)
    m_da_z20_w26conv = coherent_min_seed(M_DA, dt_DA20_noRad, 0.0, t_E=t_Edd_W26)
    m_da_z20_pureH = coherent_min_seed(M_DA, dt_DA20, 0.0, t_E=t_Edd_pureH)

    # Our own recalculations of fixed eps = 0.10 at z_seed = 20:
    m_e010_prim    = M_DA * math.exp(-dt_DA20 / (t_Edd * 0.10 / 0.90))
    m_e010_w26conv = M_DA * math.exp(-dt_DA20_noRad / (t_Edd_W26 * 0.10 / 0.90))
    m_e010_pureH   = M_DA * math.exp(-dt_DA20 / (t_Edd_pureH * 0.10 / 0.90))
    m_e010_w26_lo  = (10.0**8.33) * math.exp(-dt_DA20_noRad / (t_Edd_W26 * 0.10 / 0.90))
    m_e010_w26_hi  = (10.0**8.89) * math.exp(-dt_DA20_noRad / (t_Edd_W26 * 0.10 / 0.90))

    print(f"  z=30, a0=0, eps_NT=0.3210 (primordial t_Edd={t_Edd:.3f} Myr):     M_seed >= {m_da_z30_prim:.3e} Msun")
    print(f"  z=30, a0=0, eps_cap=0.300 (primordial):                           M_seed >= {coherent_min_seed(M_DA, dt_DA30, 0.0, eps_cap=0.300):.3e} Msun")
    print(f"  z=30, a0=-0.998, eps_cap=0.300 (primordial):                      M_seed >= {coherent_min_seed(M_DA, dt_DA30, -0.998, eps_cap=0.300):.3e} Msun")
    print(f"  z=20, a0=0, eps_cap=0.300 (primordial):                           M_seed >= {coherent_min_seed(M_DA, dt_DA20, 0.0, eps_cap=0.300):.3e} Msun")
    print("  --- Comparisons at z_seed = 20 (proper attribution & matched t_Edd) ---")
    print(f"  [1] Wolf+26 (2611.31385 Sec. 5) stated figure (eps=0.10, t_Edd=450 Myr, Or=0): ~1.0e5 Msun")
    print(f"      -> Primordial Bardeen-Thorne floor ({m_da_z20_prim:.3e} Msun, t_Edd={t_Edd:.3f} Myr): "
          f"~{m_da_z20_prim/1e5:.0f}x Wolf+26's stated ~1e5 Msun")
    print(f"      -> Wolf+26-convention Bardeen-Thorne floor ({m_da_z20_w26conv:.3e} Msun, t_Edd=450 Myr, Or=0): "
          f"~{m_da_z20_w26conv/1e5:.0f}x Wolf+26's stated ~1e5 Msun")
    print(f"  [2] Matched-t_Edd spin-up factor (OUR recalculation of fixed eps=0.10 vs Bardeen-Thorne at IDENTICAL t_Edd & cosmology):")
    print(f"      -> Wolf+26 conv (t_Edd=450.0 Myr, Or=0, dt20={dt_DA20_noRad:.2f} Myr): "
          f"{m_da_z20_w26conv:.3e} vs {m_e010_w26conv:.3e} Msun = {m_da_z20_w26conv/m_e010_w26conv:.0f}x "
          f"(fixed-eps span across logM=8.33-8.89: {m_e010_w26_lo:.2e}-{m_e010_w26_hi:.2e} Msun)")
    print(f"      -> Exact pure-H (t_Edd=450.490 Myr, Or=9.2e-5, dt20={dt_DA20:.2f} Myr): "
          f"{m_da_z20_pureH:.3e} vs {m_e010_pureH:.3e} Msun = {m_da_z20_pureH/m_e010_pureH:.0f}x")
    print(f"      -> Primordial BBN (t_Edd=394.855 Myr, Or=9.2e-5, dt20={dt_DA20:.2f} Myr): "
          f"{m_da_z20_prim:.3e} vs {m_e010_prim:.3e} Msun = {m_da_z20_prim/m_e010_prim:.0f}x")

    assert 200.0 < (m_da_z20_prim / 1e5) < 215.0
    assert 270.0 < (m_da_z20_w26conv / 1e5) < 280.0
    assert 565.0 < (m_da_z20_w26conv / m_e010_w26conv) < 580.0
    assert 1450.0 < (m_da_z20_prim / m_e010_prim) < 1475.0

    M_chon_coh = 9.0e5 * Mrat_0 * math.exp((dt_DA14 - dt_0) / tau_998)
    M_mehta_coh = 13923.0 * math.exp(dt_DA215 / tau_998)
    M_mehta_coh_a0 = 13923.0 * Mrat_0 * math.exp((dt_DA215 - dt_0) / tau_998)
    print(f"\nCoherent thin-disc fate of 2026 simulation seeds by z=8.129 (Dun Aonghasa):")
    print(f"  Chon+26 (9e5 Msun at z=14, dt={dt_DA14:.2f} Myr, a0=0):      reaches {M_chon_coh:.3e} Msun ({M_DA/M_chon_coh:.1f}x below DA VP06)")
    print(f"  Mehta+26 (13923 Msun at z=21.5, dt={dt_DA215:.2f} Myr, a=0.998): reaches {M_mehta_coh:.3e} Msun ({M_DA/M_mehta_coh:.0f}x below DA VP06)")
    print(f"  Mehta+26 (13923 Msun at z=21.5, dt={dt_DA215:.2f} Myr, a=0):     reaches {M_mehta_coh_a0:.3e} Msun ({M_DA/M_mehta_coh_a0:.0f}x below DA VP06)")

    print("\nDun Aonghasa Sub-Eddington Shutdown Constraint (if lambda_Edd=0.26 persisted for dt_sub before z=8.129):")
    print(f"{'dt_sub (Myr)':>12s} | {'tau_max(z30,100)':>16s} {'tau_max(z20,100)':>16s} | {'M_seed(ZT26 tau=31.9,z30)':>25s} {'M_seed(ZT26 tau=26.9,z20)':>25s}")
    for dt_sub in [0.0, 25.0, 50.0, 75.0, 100.0]:
        t_eff30 = (dt_DA30 - dt_sub) + 0.26 * dt_sub
        t_eff20 = (dt_DA20 - dt_sub) + 0.26 * dt_sub
        t30 = t_eff30 / math.log(M_DA / 100.0)
        t20 = t_eff20 / math.log(M_DA / 100.0)
        ms_319 = M_DA * math.exp(-t_eff30 / 31.9)
        ms_269 = M_DA * math.exp(-t_eff20 / 26.9)
        print(f"{dt_sub:12.1f} | {t30:16.2f} {t20:16.2f} | {ms_319:25.2e} {ms_269:25.2e}")

    # =========================================================================
    # SECTION 2: RANGE OF VALIDITY & THEOREM 1 (CONDITIONAL THIN-DISC DIFFUSIVE BREAKDOWN)
    # =========================================================================
    print("\n" + "=" * 114)
    print("SECTION 2: THIN-DISC VALIDITY DIAGNOSTIC & THEOREM 1 (CONDITIONAL RADIATIVE BREAKDOWN OF DIFFUSIVE BP)")
    print("=" * 114)

    print("Exact bending-wave onset l_E,bw = 9 * alpha1 * eps * r_in and max radiative thickness H_rad^max/R = l_E / (9*eps*r_in):")
    for a_s in [-0.998, -0.4, 0.0, +0.4, +0.998]:
        e_s = eps_NT(a_s); r_in = 0.5 * r_isco(a_s)
        denom = 9.0 * e_s * r_in
        l_bw_03 = 0.03 * denom
        l_bw_10 = 0.10 * denom
        l_thin_02 = 0.20 * denom   # H_rad^max / R = 0.20 => (H/R)^2 = 0.04
        hr_at_1 = 1.0 / denom
        print(f"  a_s={a_s:+6.3f} (eps={e_s:.5f}, r_in={r_in:.4f} R_s): "
              f"l_E,bw(0.03)={l_bw_03:.4f}, l_E,bw(0.10)={l_bw_10:.4f} | "
              f"l_E(H_rad/R=0.20)={l_thin_02:.3f} | H_rad^max/R(l_E=1)={hr_at_1:.4f}")

    # Check exact conditional hydrostatic floor H >= H_rad everywhere in advection-free, wind-free thin disc
    r_chk = np.geomspace(6.75, 1e6, 200)
    for mode in ("alpha", "beta"):
        s_chk = solve_ss_disc_vec(1e6, r_chk, 0.20, eps_NT(0.0), 0.03, mode, 3.0)
        assert np.all(s_chk["H"] >= s_chk["H_rad"] * (1.0 - 1e-9)), f"Hydrostatic floor violated in {mode}"
    s_tp = solve_ss_disc_vec(1e6, np.array([100.0]), 1e-4, 0.06, 0.03, "alpha", 3.0, gas_only=False)
    print(f"Verified: H(r) >= H_rad(r) everywhere in radiatively cooled alpha- & beta-discs; low-l_E gas limit beta={s_tp['beta'][0]:.5f}")

    print("\nThin-disc validity profile vs l_E (M = 1e6 Msun, a_s = -0.4, alpha1 = 0.03, alpha2 = 1.0):")
    print(f"{'l_E':>6s} | {'H_rad^max/R':>11s} {'H_max/R(a/b)':>15s} {'(H_max/R)^2':>11s} | {'r_bw(b03)':>9s} {'Rdiff^max(a/b)':>16s} | {'Thin-disc regime'}")
    eps_m4 = eps_NT(-0.4); rin_m4 = 0.5 * r_isco(-0.4)
    rg_m4 = np.geomspace(rin_m4 * 1.02, 1e5, 350)
    for lE in [0.03, 0.05, 0.10, 0.15, 0.20, 0.30, 0.50, 1.00]:
        hr_rad = lE / (9.0 * eps_m4 * rin_m4)
        ha = float(np.max(solve_ss_disc_vec(1e6, rg_m4, lE, eps_m4, 0.03, "alpha", rin_m4)["H_over_R"]))
        hb = float(np.max(solve_ss_disc_vec(1e6, rg_m4, lE, eps_m4, 0.03, "beta",  rin_m4)["H_over_R"]))
        rda, _, _ = compute_Rdiff_max(1e6, -0.4, lE, 0.03, 1.0, "alpha")
        rdb, rbw_b, _ = compute_Rdiff_max(1e6, -0.4, lE, 0.03, 1.0, "beta")
        regime = "Controlled thin (H/R<=0.20)" if hb <= 0.205 else "Extrapolated (advection/winds O(1))"
        print(f"{lE:6.2f} | {hr_rad:11.4f} {ha:7.4f}/{hb:7.4f} {hb**2:11.4f} | {rbw_b:9.1f} {rda:7.4f}/{rdb:7.4f} | {regime}")

    print("\nTheorem 1 INSIDE controlled thin-disc domain (l_E = 0.30, H_max/R <= 0.20, alpha1 = 0.03, alpha2 = 1.0):")
    print(f"{'logM':>4s} | {'Rdiff(lE=0.3,a=-0.998)':>22s} {'Rdiff(lE=0.3,a=-0.4)':>20s} {'Rdiff(lE=0.3,a=+0.2)':>20s} | "
          f"{'lE_BP^max(a=-0.998)':>19s} {'lE_BP^max(a=-0.4)':>17s} {'lE_BP^max(a=+0.2)':>17s}")
    for lm in [2, 4, 6, 8, 9]:
        M_m = 10.0**lm
        va = [compute_Rdiff_max(M_m, a_s, 0.30, 0.03, 1.0, "alpha")[0] for a_s in (-0.998, -0.4, 0.2)]
        vb = [compute_Rdiff_max(M_m, a_s, 0.30, 0.03, 1.0, "beta")[0]  for a_s in (-0.998, -0.4, 0.2)]
        le998_a = brentq(lambda le: compute_Rdiff_max(M_m, -0.998, le, 0.03, 1.0, "alpha")[0] - 1.0, 0.01, 0.99, xtol=1e-4)
        le998_b = brentq(lambda le: compute_Rdiff_max(M_m, -0.998, le, 0.03, 1.0, "beta")[0]  - 1.0, 0.01, 0.99, xtol=1e-4)
        le4_a   = brentq(lambda le: compute_Rdiff_max(M_m, -0.4,   le, 0.03, 1.0, "alpha")[0] - 1.0, 0.01, 0.99, xtol=1e-4)
        le4_b   = brentq(lambda le: compute_Rdiff_max(M_m, -0.4,   le, 0.03, 1.0, "beta")[0]  - 1.0, 0.01, 0.99, xtol=1e-4)
        le2_a   = brentq(lambda le: compute_Rdiff_max(M_m, +0.2,   le, 0.03, 1.0, "alpha")[0] - 1.0, 0.01, 0.99, xtol=1e-4)
        le2_b   = brentq(lambda le: compute_Rdiff_max(M_m, +0.2,   le, 0.03, 1.0, "beta")[0]  - 1.0, 0.01, 0.99, xtol=1e-4)
        assert va[0] < 0.55 and vb[0] < 0.50 and le998_a < 0.21 and le998_b < 0.20 and le2_a < 0.14
        print(f"{lm:4d} | {va[0]:10.4f}/{vb[0]:10.4f} {va[1]:9.4f}/{vb[1]:9.4f} {va[2]:9.4f}/{vb[2]:9.4f} | "
              f"{le998_a:9.4f}/{le998_b:9.4f} {le4_a:8.4f}/{le4_b:8.4f} {le2_a:8.4f}/{le2_b:8.4f}")

    # Extrapolated l_E = 1.0 diagnostic (H_max/R ~ 0.56-0.65; thin-disc extrapolation)
    print("\nExtrapolated thin-disc R_diff^max at l_E = 1.0 (H_max/R = 0.56-0.65, advection/winds neglected):")
    print(f"{'logM':>4s} | {'a=-0.998 (a/b)':>16s} {'a=-0.4 (a/b)':>16s} {'a=+0.2 (a/b)':>16s} {'a=+0.998 (a/b)':>16s}")
    for lm in [2, 4, 6, 8, 9]:
        M_m = 10.0**lm
        va = [compute_Rdiff_max(M_m, a_s, 1.0, 0.03, 1.0, "alpha")[0] for a_s in (-0.998, -0.4, 0.2, 0.998)]
        vb = [compute_Rdiff_max(M_m, a_s, 1.0, 0.03, 1.0, "beta")[0]  for a_s in (-0.998, -0.4, 0.2, 0.998)]
        assert va[0] < 0.07 and vb[0] < 0.07
        print(f"{lm:4d} | {va[0]:7.4f}/{vb[0]:7.4f} {va[1]:7.4f}/{vb[1]:7.4f} {va[2]:7.4f}/{vb[2]:7.4f} {va[3]:7.4f}/{vb[3]:7.4f}")

    lE_m2 = brentq(lambda le: compute_Rdiff_max(1e2, 0.2, le, 0.03, 1.0, "alpha")[0] - 1.0, 0.01, 0.99, xtol=1e-4)
    lE_m9 = brentq(lambda le: compute_Rdiff_max(1e9, 0.2, le, 0.03, 1.0, "alpha")[0] - 1.0, 0.01, 0.99, xtol=1e-4)
    tau_BP_m2 = t_Edd * (eps_NT(0.2) / (1.0 - eps_NT(0.2))) / lE_m2
    tau_BP_m9 = t_Edd * (eps_NT(0.2) / (1.0 - eps_NT(0.2))) / lE_m9
    R_pro_m6 = compute_Rdiff_max(1e6, +0.998, 0.30, 0.03, 1.0, "alpha")[0]
    R_ret_m6 = compute_Rdiff_max(1e6, -0.998, 0.30, 0.03, 1.0, "alpha")[0]
    print(f"Scaling checks (within controlled l_E <= 0.30): l_E,BP^max(1e9)/l_E,BP^max(1e2) = {lE_m9/lE_m2:.3f} vs M^(1/34) = {(1e7)**(1/34):.3f}")
    print(f"Prograde/retrograde R_diff^max ratio at l_E=0.30, |a|=0.998, M=1e6: {R_pro_m6/R_ret_m6:.1f}x vs (eps_+/eps_-)^(34/21) = {(eps_NT(0.998)/eps_NT(-0.998))**(34/21):.1f}x")
    print(f"Controlled diffusive-BP growth-time ceiling (a=+0.2, alpha2=1): tau_BP >= {tau_BP_m9:.1f} Myr (1e9 Msun) to {tau_BP_m2:.1f} Myr (1e2 Msun)")

    # =========================================================================
    # SECTION 3: EXPLORATORY LOP02 KERR WARP BVP, R_sg/R_bw RESTRICTION & NONLINEARITY
    # =========================================================================
    print("\n" + "=" * 114)
    print("SECTION 3: LOP02 KERR WARP BVP, UNIT TESTS, R_sg/R_bw WHOLE-DISC RESTRICTION & NONLINEARITY DIAGNOSTICS")
    print("=" * 114)

    # Unit test 1: Exact Scheuer & Feiler (1996) constant-nu2*Sigma diffusive limit
    R_sf = np.geomspace(1e-2, 1e6, 2000); x_sf = np.log(R_sf)
    Om_sf = R_sf**(-1.5); Sig_sf = np.ones_like(R_sf); omega0 = 10.0
    C_sf = -1j * (R_sf**3 * Om_sf); D_sf = 2.0 * Sig_sf * R_sf**3 * Om_sf * (omega0 / R_sf**3)
    _, Gam_sf = solve_lop02_tridiag(x_sf, C_sf / R_sf, R_sf * D_sf)
    Gam_sf_exact = 2.0 * np.pi * (0.5 * (1.0 - 1j) * math.sqrt(omega0))
    err_sf = abs(Gam_sf - Gam_sf_exact) / abs(Gam_sf_exact)
    assert err_sf < 1e-5

    # Unit test 2: Exact Lubow, Ogilvie & Pringle (2002) Eq. (26) inviscid cosine standing wave
    H_in_t = math.sqrt((4.0 - math.sqrt(10.0)) / (8.0 * np.pi**2))
    R_t = np.geomspace(1.0, 30.0, 2000); x_t = np.log(R_t)
    Sig_t = R_t**(-0.5); H_t = H_in_t * R_t**0.75; Om_t = R_t**(-1.5)
    C_t = (Sig_t * H_t**2 * Om_t**2) * R_t**3 / (1.5 / R_t)
    D_t = Sig_t * R_t**3 * Om_t**2 * (((4.0 - math.sqrt(10.0)) / 3.0) * R_t**(-1.5))
    W_t, _ = solve_lop02_tridiag(x_t, C_t / R_t, R_t * D_t)
    W_t_ex = np.cos(2.0 * np.pi * (1.0 - 1.0 / R_t)) / math.cos(2.0 * np.pi * (1.0 - 1.0 / 30.0))
    err_lop = float(np.max(np.abs(W_t - W_t_ex)))
    assert err_lop < 1e-4

    # Unit test 3: Grid convergence & exact radial advection check
    bvp_200 = solve_disc_warp_bvp(1e6, -0.4, 1.0, 0.10, 0.10, "alpha", N=200)
    bvp_400 = solve_disc_warp_bvp(1e6, -0.4, 1.0, 0.10, 0.10, "alpha", N=400)
    bvp_800 = solve_disc_warp_bvp(1e6, -0.4, 1.0, 0.10, 0.10, "alpha", N=800)
    conv_err = abs(bvp_400["t_mut_tsg"] - bvp_800["t_mut_tsg"]) / bvp_800["t_mut_tsg"]
    assert conv_err < 5e-3

    print(f"Unit Test 1 (Scheuer & Feiler 1996 exact diffusive torque): rel_err = {err_sf:.3e}")
    print(f"Unit Test 2 (LOP02 Eq. 26 exact standing wave):             max_err = {err_lop:.3e}")
    print(f"Grid convergence (N=200->400->800, t_mut/t_sg): {bvp_200['t_mut_tsg']:.5f} -> {bvp_400['t_mut_tsg']:.5f} -> {bvp_800['t_mut_tsg']:.5f} (rel={conv_err:.2e})")

    print("Exact radial advection check at M=1e6, a=-0.4 (Gamma_align ratio with/without advection, |W_in| shift):")
    for tag, mode, a1, ad in [
        ("Alpha(0.03,0.03)", "alpha", 0.03, 0.03),
        ("Alpha(0.10,0.10)", "alpha", 0.10, 0.10),
        ("Alpha(0.10,0.50)", "alpha", 0.10, 0.50),
        ("Beta(0.03,0.03)",  "beta",  0.03, 0.03),
    ]:
        r0 = solve_disc_warp_bvp(1e6, -0.4, 1.0, a1, ad, mode, include_adv=False, N=300)
        r1 = solve_disc_warp_bvp(1e6, -0.4, 1.0, a1, ad, mode, include_adv=True,  N=300)
        print(f"  {tag:>18s}: Re[Gamma] ratio = {r1['Gamma_align']/r0['Gamma_align']:.4f}, |W_in|: {r0['W_in']:.3f} -> {r1['W_in']:.3f}")

    # Whole-disc restriction diagnostic: exact R_sg / R_bw and M(<R_bw)/M_sg + whole-disc crossover M_whole
    print("\nWhole-Disc Restriction Diagnostic at l_E = 1.0 (KPH08 requires R_sg <= R_bw for whole-disc J_d):")
    print(f"{'Model':>12s} {'logM':>4s} {'a_s':>5s} | {'r_tq':>6s} {'r_bw':>7s} {'r_sg':>10s} {'r_sg/r_bw':>10s} {'M(<rbw)/Msg':>11s} | {'Jsg/2Jh':>9s} {'Jbw/2Jh':>8s} {'Jtq/2Jh':>8s}")
    for lbl, mode, a1 in [("Beta(0.03)", "beta", 0.03), ("Beta(0.10)", "beta", 0.10)]:
        for lm in [2, 3, 4, 5, 6, 8, 9]:
            for a_s in (-0.4, +0.4):
                r = solve_disc_warp_bvp(10.0**lm, a_s, 1.0, a1, a1, mode, N=250)
                ratio = r["r_sg"] / r["r_bw"]
                if lm <= 5:
                    assert ratio > 500.0, f"Expected r_sg/r_bw >> 1 for M <= 1e5, got {ratio}"
                print(f"{lbl:>12s} {lm:4d} {a_s:+5.1f} | {r['r_tq']:6.1f} {r['r_bw']:7.1f} {r['r_sg']:10.2e} {ratio:10.2e} {r['M_bw_frac']:11.2e} | "
                      f"{r['Jd_sg_2Jh']:9.2e} {r['Jd_bw_2Jh']:8.3f} {r['Jd_tq_2Jh']:8.3f}")
        print("-" * 114)

    print("Exact whole-disc wave-coupling threshold M_whole (min_{r in [r_in, r_sg]} H/R >= alpha1 at l_E = 1.0):")
    for lbl, mode, a1 in [("Beta(0.03)", "beta", 0.03), ("Beta(0.10)", "beta", 0.10), ("Alpha(0.03)", "alpha", 0.03), ("Alpha(0.10)", "alpha", 0.10)]:
        for a_s in (-0.4, +0.4):
            eps_c = eps_NT(a_s); rin_c = 0.5 * r_isco(a_s)
            def min_hr_diff(lm_val):
                M_v = 10.0**lm_val
                rsg_v = find_r_sg(M_v, 1.0, eps_c, a1, mode, rin_c)
                rg_v = np.geomspace(max(rin_c * 1.02, 1.0), rsg_v, 250)
                return float(np.min(solve_ss_disc_vec(M_v, rg_v, 1.0, eps_c, a1, mode, rin_c)["H_over_R"])) - a1
            v6 = min_hr_diff(6.0); v10 = min_hr_diff(10.0)
            if v6 * v10 <= 0.0:
                lm_w = brentq(min_hr_diff, 6.0, 10.0, xtol=1e-4)
                rsg_w = find_r_sg(10.0**lm_w, 1.0, eps_c, a1, mode, rin_c)
                print(f"  {lbl:12s} a_s={a_s:+.1f}: r_sg <= r_bw ONLY for M >= {10.0**lm_w:.2e} Msun (logM >= {lm_w:.3f}, r_sg={rsg_w:.1f} R_s)")
            else:
                print(f"  {lbl:12s} a_s={a_s:+.1f}: diffusive zone persists across all M <= 1e10 Msun (whole-disc never valid)")

    # Linear small-tilt warp breakdown for random O(1) misalignments
    print("\nLinear Small-Tilt Warp Validity Diagnostic at Unit Outer Tilt |W_inf| = 1 (M = 1e6 Msun):")
    print(f"{'Model':>16s} {'l_E':>5s} {'a_s':>5s} | {'H_max/R':>7s} {'max|W|':>6s} {'psi_max':>7s} {'psi_max/a1':>10s} {'max(psi/sqrt|dkap|)':>19s}")
    for lbl, mode, a1, ad in [("Alpha(0.10,0.10)", "alpha", 0.10, 0.10), ("Beta(0.03,0.03)", "beta", 0.03, 0.03), ("Beta(0.10,0.10)", "beta", 0.10, 0.10)]:
        for lE in (0.10, 0.30, 1.00):
            for a_s in (-0.4, +0.4):
                r = solve_disc_warp_bvp(1e6, a_s, lE, a1, ad, mode, N=300)
                assert r["psi_max"] / a1 > 2.0
                print(f"{lbl:>16s} {lE:5.2f} {a_s:+5.1f} | {r['H_over_R_max']:7.4f} {r['W_max']:6.2f} {r['psi_max']:7.2f} "
                      f"{r['psi_max']/a1:10.1f} {r['nl_ratio_max']:19.2f}")

    print("\nLOP02 BVP Bifurcation Table (l_E = 1.0; extrapolated thin-disc + linear-warp closure):")
    print(f"{'Disc Model':>18s} {'logM':>4s} {'a_s':>6s} | {'|W_in|':>8s} {'t_mut/tsg':>10s} {'r_tq':>6s} {'r_bw':>6s} {'r_sg/r_bw':>9s} {'M_sg/M':>7s} {'Jbw/2Jh':>8s} {'Jtq/2Jh':>8s}")
    for lbl, mode, a1, ad, go in [
        ("GasOnly(0.03)",    "alpha", 0.03, 0.03, True),
        ("Alpha(0.03,0.03)", "alpha", 0.03, 0.03, False),
        ("Alpha(0.10,0.10)", "alpha", 0.10, 0.10, False),
        ("Alpha(0.10,0.50)", "alpha", 0.10, 0.50, False),
        ("Beta(0.03,0.03)",  "beta",  0.03, 0.03, False),
        ("Beta(0.10,0.10)",  "beta",  0.10, 0.10, False),
    ]:
        for lm in [2, 4, 6, 8, 9]:
            for a_s in [-0.4, +0.4, +0.998]:
                r = solve_disc_warp_bvp(10.0**lm, a_s, 1.0, a1, ad, mode, gas_only=go, N=250)
                print(f"{lbl:>18s} {lm:4d} {a_s:+6.3f} | {r['W_in']:8.3e} {r['t_mut_tsg']:10.2e} {r['r_tq']:6.1f} {r['r_bw']:6.1f} "
                      f"{r['r_sg']/r['r_bw']:9.2e} {r['M_sg']:7.4f} {r['Jd_bw_2Jh']:8.3f} {r['Jd_tq_2Jh']:8.3f}")
        print("-" * 114)

    print("Eddington-ratio transition scan (M = 1e6 Msun, Alpha(0.10, 0.10)):")
    print(f"{'l_E':>6s} {'Hmax/R':>7s} | {'a=-0.4: |W_in|, t_mut/tsg':>28s} | {'a=+0.4: |W_in|, t_mut/tsg':>28s}")
    for lE in [0.01, 0.03, 0.05, 0.10, 0.20, 0.30, 0.50, 1.00]:
        rm = solve_disc_warp_bvp(1e6, -0.4, lE, 0.10, 0.10, "alpha", N=250)
        rp = solve_disc_warp_bvp(1e6, +0.4, lE, 0.10, 0.10, "alpha", N=250)
        print(f"{lE:6.2f} {rm['H_over_R_max']:7.4f} | {rm['W_in']:10.3e}, {rm['t_mut_tsg']:12.3e}   | {rp['W_in']:10.3e}, {rp['t_mut_tsg']:12.3e}")

    # =========================================================================
    # SECTION 4: EXPLORATORY 2D CHAOTIC ACCRETION MONTE CARLO (FULL SURVIVAL FRACTIONS)
    # =========================================================================
    print("\n" + "=" * 114)
    print("SECTION 4: EXPLORATORY 2D TWO-PRESSURE + LOP02 CHAOTIC MONTE CARLO (LOCAL-WARP FLUXES; FULL SURVIVAL FRACTIONS)")
    print("=" * 114)

    t_isso0 = time.time()
    a_g = np.linspace(0.0, 0.998, 41)
    x_g = np.linspace(-1.0, 1.0, 41)
    E_tab = np.zeros((len(a_g), len(x_g)))
    L_tab = np.zeros((len(a_g), len(x_g)))
    for i, aa in enumerate(a_g):
        rh = None
        for j, xx in enumerate(x_g):
            r0, E_tab[i, j], L_tab[i, j] = solve_isso(aa, xx, r_hint=rh)
            rh = r0
    E_isso_fast = FastBilinear2D(a_g, x_g, E_tab)
    L_isso_fast = FastBilinear2D(a_g, x_g, L_tab)

    r_pol_lim, _, _ = solve_isso(1.0 - 1e-10, 0.0)
    r_wilkins = 1.0 + math.sqrt(3.0) + math.sqrt(3.0 + 2.0 * math.sqrt(3.0))
    assert abs(r_pol_lim - r_wilkins) < 1e-5
    assert abs(E_isso_fast(0.998, +1.0) - E_isco(+0.998)) < 1e-9
    assert abs(E_isso_fast(0.998, -1.0) - E_isco(-0.998)) < 1e-9
    assert abs(L_isso_fast(0.998, +1.0) - L_isco_abs(+0.998)) < 1e-9
    assert abs(L_isso_fast(0.998, -1.0) - L_isco_abs(-0.998)) < 1e-9
    print(f"Kerr ISSO 41x41 table built ({time.time()-t_isso0:.2f}s). Wilkins polar a->1: {r_pol_lim:.6f} vs exact {r_wilkins:.6f}")

    def build_2d_fast_table(stress_mode, alpha1, alpha_damp, l_E=1.0, N=200):
        logMs = np.linspace(1.0, 10.0, 10)
        a_s_grid = np.array([-0.998, -0.7, -0.4, -0.15, -0.02, 0.02, 0.15, 0.4, 0.7, 0.9, 0.998])
        nM, na = len(logMs), len(a_s_grid)
        Msg_t = np.zeros((nM, na)); Jbw_t = np.zeros((nM, na))
        Jtq_t = np.zeros((nM, na)); xi_t  = np.zeros((nM, na)); Win_t = np.zeros((nM, na))
        for i, lm in enumerate(logMs):
            for j, a_s in enumerate(a_s_grid):
                r = solve_disc_warp_bvp(10.0**lm, a_s, l_E, alpha1, alpha_damp, stress_mode, N=N)
                Msg_t[i, j] = r["M_sg"]
                Jbw_t[i, j] = r["Jd_bw_a1"]
                Jtq_t[i, j] = r["Jd_tq_a1"]
                xi_t[i, j]  = max(r["xi"], 1e-12)
                Win_t[i, j] = r["W_in"]
        return dict(
            Msg=FastBilinear2D(logMs, a_s_grid, np.log10(Msg_t)),
            Jbw=FastBilinear2D(logMs, a_s_grid, np.log10(Jbw_t)),
            Jtq=FastBilinear2D(logMs, a_s_grid, np.log10(Jtq_t)),
            xi=FastBilinear2D(logMs, a_s_grid, np.log10(xi_t)),
            Win=FastBilinear2D(logMs, a_s_grid, Win_t),
        )

    t_tab0 = time.time()
    tab_a03_03 = build_2d_fast_table("alpha", 0.03, 0.03)
    tab_a10_10 = build_2d_fast_table("alpha", 0.10, 0.10)
    tab_a10_50 = build_2d_fast_table("alpha", 0.10, 0.50)
    tab_b03_03 = build_2d_fast_table("beta",  0.03, 0.03)
    tab_b10_10 = build_2d_fast_table("beta",  0.10, 0.10)
    print(f"5 self-consistent 2D (M, a_s) two-pressure+LOP02 tables built in {time.time()-t_tab0:.2f}s")

    def dynamic_lop02_step(M, a_vec, dM0, j_d, Jd_over_2Jh, xi_ep, W_in, precess_avg=True, a_max=0.998, sub_mult=16.0):
        ax, ay, az = a_vec
        jdx, jdy, jdz = j_d
        a_mag0 = math.sqrt(ax*ax + ay*ay + az*az)
        if a_mag0 > 1e-9:
            inv_a0 = 1.0 / a_mag0
            jhx, jhy, jhz = ax * inv_a0, ay * inv_a0, az * inv_a0
        else:
            jhx, jhy, jhz = jdx, jdy, jdz
        cos_t0 = jhx*jdx + jhy*jdy + jhz*jdz
        if cos_t0 > 1.0: cos_t0 = 1.0
        elif cos_t0 < -1.0: cos_t0 = -1.0
        theta0 = math.acos(cos_t0)
        theta_eq = math.pi if (cos_t0 < -Jd_over_2Jh) else 0.0
        epx = jdx - cos_t0 * jhx
        epy = jdy - cos_t0 * jhy
        epz = jdz - cos_t0 * jhz
        np_norm = math.sqrt(epx*epx + epy*epy + epz*epz)
        if np_norm > 1e-12:
            inv_np = 1.0 / np_norm
            epx *= inv_np; epy *= inv_np; epz *= inv_np
        else:
            epx = 0.0; epy = 0.0; epz = 0.0

        n = max(1, int(math.ceil(sub_mult * dM0 / M)))
        dm0 = dM0 / n
        dt_acc = 0.0
        win_cl = 1.0 if W_in > 1.0 else W_in
        if precess_avg:
            # Track signed spin along fixed episode spin axis jh so zero-crossings spin up smoothly
            # into the prograde orientation instead of bouncing across a = 0.
            s_cur = a_mag0
            for k in range(n):
                frac = (k + 0.5) / n
                decay = math.exp(-xi_ep * frac) if xi_ep < 50.0 else 0.0
                theta_rel0 = theta_eq + (theta0 - theta_eq) * decay
                theta = theta_rel0 if s_cur >= 0.0 else (math.pi - theta_rel0)
                theta_in = (win_cl * theta) if (theta <= 0.5 * math.pi) else (math.pi - win_cl * (math.pi - theta))
                cos_i = math.cos(theta_in)
                a_mag = abs(s_cur)
                a_cl = a_max if a_mag > a_max else a_mag
                E = E_isso_fast(a_cl, cos_i)
                L = L_isso_fast(a_cl, cos_i)
                e = 1.0 - E
                dM = E * dm0
                dt_acc += (e / E) * (dM / M) * t_Edd
                sgn_s = 1.0 if s_cur >= 0.0 else -1.0
                s_cur = s_cur + (sgn_s * L * cos_i / E - 2.0 * s_cur) * (dM / M)
                if s_cur > a_max: s_cur = a_max
                elif s_cur < -a_max: s_cur = -a_max
                M += dM
            ax, ay, az = s_cur * jhx, s_cur * jhy, s_cur * jhz
        else:
            for k in range(n):
                frac = (k + 0.5) / n
                decay = math.exp(-xi_ep * frac) if xi_ep < 50.0 else 0.0
                theta_rel0 = theta_eq + (theta0 - theta_eq) * decay
                a_mag = math.sqrt(ax*ax + ay*ay + az*az)
                if a_mag > 1e-9:
                    inv_a = 1.0 / a_mag
                    jx, jy, jz = ax * inv_a, ay * inv_a, az * inv_a
                else:
                    jx, jy, jz = jdx, jdy, jdz
                theta = theta_rel0 if (jx*jhx + jy*jhy + jz*jhz) >= 0.0 else (math.pi - theta_rel0)
                theta_in = (win_cl * theta) if (theta <= 0.5 * math.pi) else (math.pi - win_cl * (math.pi - theta))
                cos_i = math.cos(theta_in)
                sin_i = math.sin(theta_in)
                a_cl = a_max if a_mag > a_max else a_mag
                E = E_isso_fast(a_cl, cos_i)
                L = L_isso_fast(a_cl, cos_i)
                e = 1.0 - E
                dM = E * dm0
                dt_acc += (e / E) * (dM / M) * t_Edd
                # Re-orthogonalize e_perp against instantaneous j so |l_in| == 1
                c_jd = jx*jdx + jy*jdy + jz*jdz
                ex = jdx - c_jd * jx; ey = jdy - c_jd * jy; ez = jdz - c_jd * jz
                en = math.sqrt(ex*ex + ey*ey + ez*ez)
                if en > 1e-12:
                    inv_e = 1.0 / en
                    ex *= inv_e; ey *= inv_e; ez *= inv_e
                else:
                    ex, ey, ez = epx, epy, epz
                lix = cos_i * jx + sin_i * ex
                liy = cos_i * jy + sin_i * ey
                liz = cos_i * jz + sin_i * ez
                fac = dM / M
                ax += (L * lix / E - 2.0 * ax) * fac
                ay += (L * liy / E - 2.0 * ay) * fac
                az += (L * liz / E - 2.0 * az) * fac
                M += dM
                am = math.sqrt(ax*ax + ay*ay + az*az)
                if am > a_max:
                    sc = a_max / am
                    ax *= sc; ay *= sc; az *= sc

        a_mag = math.sqrt(ax*ax + ay*ay + az*az)
        if a_mag > 1e-9 and xi_ep > 1e-6:
            inv_a = 1.0 / a_mag
            jx, jy, jz = ax * inv_a, ay * inv_a, az * inv_a
            tw = 2.0 * Jd_over_2Jh
            jtx = jx + tw * jdx; jty = jy + tw * jdy; jtz = jz + tw * jdz
            jt_n = math.sqrt(jtx*jtx + jty*jty + jtz*jtz)
            if jt_n > 1e-12:
                inv_jt = 1.0 / jt_n
                jtx *= inv_jt; jty *= inv_jt; jtz *= inv_jt
                w = 1.0 - (math.exp(-xi_ep) if xi_ep < 50.0 else 0.0)
                omw = 1.0 - w
                jnx = omw * jx + w * jtx; jny = omw * jy + w * jty; jnz = omw * jz + w * jtz
                jn = math.sqrt(jnx*jnx + jny*jny + jnz*jnz)
                if jn > 1e-12:
                    sc = a_mag / jn
                    ax, ay, az = jnx * sc, jny * sc, jnz * sc
        return M, (ax, ay, az), dt_acc

    # Unit check: retrograde spin-flip through a = 0 in dynamic_lop02_step matches exact Bardeen RK2
    M_f1, a_f1, dt_f1 = dynamic_lop02_step(100.0, (0.0, 0.0, 0.05), 15.0, (0.0, 0.0, -1.0), 1e6, 0.0, 1.0, precess_avg=True, sub_mult=400.0)
    M_f2, a_f2, dt_f2, sgn_f2 = bardeen_step_eq(100.0, 0.05, 15.0, prograde=False, sub_mult=400.0)
    assert sgn_f2 and a_f1[2] < 0.0 and abs(abs(a_f1[2]) - a_f2) < 5e-3 and abs(M_f1 - M_f2) / M_f2 < 5e-4, (a_f1, a_f2, M_f1, M_f2)

    def run_mc(mode, tab, M0, M_targets, p_al=0.0, n_trials=100, seed=42, a0=0.2,
               kph_a1=0.03, kph_a2=1.0, sub_mult=12.0):
        rng = np.random.default_rng(seed)
        M_targs = np.asarray(M_targets, dtype=np.float64)
        n_t = len(M_targs)
        M_max = float(np.max(M_targs))
        t_cross = np.full((n_trials, n_t), np.nan)
        a_cross = np.full((n_trials, n_t), np.nan)
        two_pi = 2.0 * math.pi
        msg_f = tab["Msg"] if tab is not None else None
        jbw_f = tab["Jbw"] if tab is not None else None
        jtq_f = tab["Jtq"] if tab is not None else None
        xi_f  = tab["xi"]  if tab is not None else None
        win_f = tab["Win"] if tab is not None else None

        for tr in range(n_trials):
            M = float(M0); t = 0.0
            cz0 = 2.0 * rng.random() - 1.0
            sr0 = math.sqrt(max(0.0, 1.0 - cz0 * cz0))
            ph0 = two_pi * rng.random()
            ax, ay, az = a0 * sr0 * math.cos(ph0), a0 * sr0 * math.sin(ph0), a0 * cz0
            reached = [False] * n_t
            for idx_t in range(n_t):
                if M >= M_targs[idx_t]:
                    t_cross[tr, idx_t] = 0.0; a_cross[tr, idx_t] = a0; reached[idx_t] = True

            while M < M_max and t < 5000.0:
                a_norm = math.sqrt(ax*ax + ay*ay + az*az)
                a_mag = a_norm if a_norm > 1e-4 else 1e-4
                if a_norm > 1e-9:
                    inv_an = 1.0 / a_norm
                    jhx, jhy, jhz = ax * inv_an, ay * inv_an, az * inv_an
                else:
                    jhx, jhy, jhz = 0.0, 0.0, 1.0
                if p_al > 0.0 and rng.random() < p_al:
                    jdx, jdy, jdz = 0.0, 0.0, 1.0
                else:
                    cz = 2.0 * rng.random() - 1.0
                    sr = math.sqrt(max(0.0, 1.0 - cz * cz))
                    ph = two_pi * rng.random()
                    jdx, jdy, jdz = sr * math.cos(ph), sr * math.sin(ph), cz
                cos_th = jhx*jdx + jhy*jdy + jhz*jdz
                if cos_th > 1.0: cos_th = 1.0
                elif cos_th < -1.0: cos_th = -1.0
                a_s = a_mag if cos_th >= 0.0 else -a_mag
                if a_s > 0.998: a_s = 0.998
                elif a_s < -0.998: a_s = -0.998
                lm = math.log10(M)
                if lm < 1.0: lm = 1.0
                elif lm > 10.0: lm = 10.0
                M_prev = M; t_prev = t

                if mode == "KPH08":
                    e_cur = eps_NT(a_s); M8 = M * 1e-8
                    r_sg = 1.13e3 * (kph_a1/0.03)**(14/27) * (e_cur/0.1)**(8/27) * 10.0**(-8/27) * M8**(-26/27)
                    hr_sg = 1.94e-3 * (kph_a1/0.03)**(-1/10) * (e_cur/0.1)**(-1/5) * 10.0**(1/5) * M8**(-1/10) * r_sg**(1/20)
                    M_sg = hr_sg * M
                    if M_sg > 0.25 * M: M_sg = 0.25 * M
                    r_w = 990.0 * (kph_a1/0.03)**(1/8) * (kph_a2/0.03)**(-5/8) * a_mag**(5/8) * (e_cur/0.1)**(1/4) * 10.0**(-1/4) * M8**(1/8)
                    Jd_2Jh = (M_sg / M) * math.sqrt(r_w if r_w < r_sg else r_sg) / (1.4142135623730951 * a_mag)
                    prograde = (cos_th >= -Jd_2Jh)
                    M, a_new, dt, sgn_pos = bardeen_step_eq(M, a_mag, M_sg, prograde, sub_mult=sub_mult)
                    if sgn_pos:
                        tw = 2.0 * Jd_2Jh
                        jtx = jhx + tw * jdx; jty = jhy + tw * jdy; jtz = jhz + tw * jdz
                        jtn = math.sqrt(jtx*jtx + jty*jty + jtz*jtz)
                        sc = a_new / (jtn if jtn > 1e-12 else 1e-12)
                        ax, ay, az = jtx * sc, jty * sc, jtz * sc
                    else:
                        ax, ay, az = a_new * jdx, a_new * jdy, a_new * jdz
                    t += dt
                elif mode in ("W2_bw", "W2_tq"):
                    M_sg = (10.0**msg_f(lm, a_s)) * M
                    if M_sg > 0.25 * M: M_sg = 0.25 * M
                    Jd_2Jh = (10.0**(jbw_f(lm, a_s) if mode == "W2_bw" else jtq_f(lm, a_s))) / a_mag
                    prograde = (cos_th >= -Jd_2Jh)
                    M, a_new, dt, sgn_pos = bardeen_step_eq(M, a_mag, M_sg, prograde, sub_mult=sub_mult)
                    if sgn_pos:
                        tw = 2.0 * Jd_2Jh
                        jtx = jhx + tw * jdx; jty = jhy + tw * jdy; jtz = jhz + tw * jdz
                        jtn = math.sqrt(jtx*jtx + jty*jty + jtz*jtz)
                        sc = a_new / (jtn if jtn > 1e-12 else 1e-12)
                        ax, ay, az = jtx * sc, jty * sc, jtz * sc
                    else:
                        ax, ay, az = a_new * jdx, a_new * jdy, a_new * jdz
                    t += dt
                elif mode in ("LOP02_pavg", "LOP02_3d"):
                    M_sg = (10.0**msg_f(lm, a_s)) * M
                    if M_sg > 0.25 * M: M_sg = 0.25 * M
                    Jd_2Jh = (10.0**jbw_f(lm, a_s)) / a_mag
                    xi_ep = 10.0**xi_f(lm, a_s)
                    W_in = win_f(lm, a_s)
                    M, (ax, ay, az), dt = dynamic_lop02_step(
                        M, (ax, ay, az), M_sg, (jdx, jdy, jdz), Jd_2Jh, xi_ep, W_in,
                        precess_avg=(mode == "LOP02_pavg"), sub_mult=sub_mult
                    )
                    t += dt
                elif mode == "W3_pavg":
                    M_sg = (10.0**msg_f(lm, a_s)) * M
                    if M_sg > 0.25 * M: M_sg = 0.25 * M
                    M, (ax, ay, az), dt = dynamic_lop02_step(
                        M, (ax, ay, az), M_sg, (jdx, jdy, jdz), 1e6, 0.0, 1.0,
                        precess_avg=True, sub_mult=sub_mult
                    )
                    t += dt

                for idx_t in range(n_t):
                    if (not reached[idx_t]) and M >= M_targs[idx_t]:
                        frac = math.log(M_targs[idx_t] / M_prev) / max(math.log(M / M_prev), 1e-12)
                        t_cross[tr, idx_t] = t_prev + frac * (t - t_prev)
                        a_cross[tr, idx_t] = math.sqrt(ax*ax + ay*ay + az*az)
                        reached[idx_t] = True

        return t_cross, a_cross

    t_mc0 = time.time()
    M_CAP = 10.0**7.58
    M_UHZ = 10.0**7.60
    M_GHZ = 10.0**8.20
    M_J03_Mg = 10.0**9.50
    TARGS = [M_CAP, M_UHZ, M_GHZ, M_DA, M_J03_Mg]

    dt30_CAP = cosmic_age_myr(9.288) - t_z30
    dt30_UHZ_p = cosmic_age_myr(10.30) - t_z30
    dt30_UHZ_s = cosmic_age_myr(10.073) - t_z30
    dt30_GHZ = cosmic_age_myr(10.145) - t_z30
    dt30_J03 = t_J0313 - t_z30

    # Local-warp / dynamic models ONLY (unrestricted whole-disc W1 withdrawn)
    MODELS = [
        ("KPH08 (a1=0.03,a2=1.0)",      "KPH08",      None,       0.03, 1.0),
        ("KPH08 (a1=0.03,a2=0.03)",     "KPH08",      None,       0.03, 0.03),
        ("Beta0.03 W2_bw (r_bw)",       "W2_bw",      tab_b03_03, 0.03, 1.0),
        ("Beta0.10 W2_bw (r_bw)",       "W2_bw",      tab_b10_10, 0.10, 1.0),
        ("Beta0.03 W2_tq (r_tq)",       "W2_tq",      tab_b03_03, 0.03, 1.0),
        ("Beta0.10 W2_tq (r_tq)",       "W2_tq",      tab_b10_10, 0.10, 1.0),
        ("Alpha0.03 LOP02-Dyn(ad=0.03)","LOP02_pavg", tab_a03_03, 0.03, 1.0),
        ("Alpha0.10 LOP02-Dyn(ad=0.10)","LOP02_pavg", tab_a10_10, 0.10, 1.0),
        ("Alpha0.10 LOP02-Dyn(ad=0.50)","LOP02_pavg", tab_a10_50, 0.10, 1.0),
        ("Alpha0.10 LOP02-Dyn3D",       "LOP02_3d",   tab_a10_10, 0.10, 1.0),
        ("Alpha0.10 Pure-W3 (ISSO)",    "W3_pavg",    tab_a10_10, 0.10, 1.0),
    ]

    N_TR = 100
    print(f"\nGrowth times & survival fractions from M_0 = 100 Msun (N={N_TR} trials per p_al; local-warp fluxes only):")
    print(f"  Budgets z=30: CAP={dt30_CAP:.1f}, UHZ1(10.30/10.07)={dt30_UHZ_p:.1f}/{dt30_UHZ_s:.1f}, "
          f"GHZ9={dt30_GHZ:.1f}, DA={dt_DA30:.1f} (z=20: {dt_DA20:.1f}), J03={dt30_J03:.1f} Myr")
    print(f"{'Model':>28s} | {'DA p=0.0 [f30/f20]':>27s} | {'DA p=0.2 [f30/f20]':>27s} | {'DA p=0.4 [f30/f20]':>27s} | {'CAP(f30)':>11s} {'UHZ(f30)':>11s} {'J03(f30)':>11s}")

    mc_results = {}
    for name, mode, tab, ka1, ka2 in MODELS:
        tc0, ac0 = run_mc(mode, tab, 100.0, TARGS, p_al=0.0, n_trials=N_TR, seed=101, kph_a1=ka1, kph_a2=ka2)
        tc2, ac2 = run_mc(mode, tab, 100.0, TARGS, p_al=0.2, n_trials=N_TR, seed=102, kph_a1=ka1, kph_a2=ka2)
        tc4, ac4 = run_mc(mode, tab, 100.0, TARGS, p_al=0.4, n_trials=N_TR, seed=103, kph_a1=ka1, kph_a2=ka2)
        mc_results[name] = (tc0, ac0, tc2, ac2, tc4, ac4)

        def fmt_da(tc):
            t_da = tc[:, 3]
            f30 = 100.0 * np.mean(t_da <= dt_DA30)
            f20 = 100.0 * np.mean(t_da <= dt_DA20)
            return f"{np.mean(t_da):6.1f}+-{np.std(t_da):4.1f} [{f30:4.0f}%/{f20:4.0f}%]"

        cap_s = f"{np.mean(tc0[:,0]):5.1f}({100*np.mean(tc0[:,0]<=dt30_CAP):3.0f}%)"
        uhz_s = f"{np.mean(tc0[:,1]):5.1f}({100*np.mean(tc0[:,1]<=dt30_UHZ_p):3.0f}%)"
        j03_s = f"{np.mean(tc0[:,4]):5.1f}({100*np.mean(tc0[:,4]<=dt30_J03):3.0f}%)"
        print(f"{name:>28s} | {fmt_da(tc0):>27s} | {fmt_da(tc2):>27s} | {fmt_da(tc4):>27s} | {cap_s:>11s} {uhz_s:>11s} {j03_s:>11s}")

    print("\nDetailed MC Percentiles [p5, p16, p50, p84], Final Spin a_f, and Exact Survival Fractions (DA = Dun Aonghasa):")
    for name in ("KPH08 (a1=0.03,a2=1.0)", "Beta0.03 W2_tq (r_tq)", "Beta0.10 W2_tq (r_tq)",
                 "Beta0.03 W2_bw (r_bw)", "Beta0.10 W2_bw (r_bw)",
                 "Alpha0.10 LOP02-Dyn(ad=0.10)", "Alpha0.10 LOP02-Dyn(ad=0.50)", "Alpha0.10 LOP02-Dyn3D"):
        tc0, ac0, tc2, ac2, tc4, ac4 = mc_results[name]
        for pal, tc, ac in ((0.0, tc0, ac0), (0.2, tc2, ac2), (0.4, tc4, ac4)):
            t_da = tc[:, 3]
            q05, q16, q50, q84 = np.percentile(t_da, [5, 16, 50, 84])
            f30 = 100.0 * np.mean(t_da <= dt_DA30)
            f20 = 100.0 * np.mean(t_da <= dt_DA20)
            f_uhz_s = 100.0 * np.mean(tc[:, 1] <= dt30_UHZ_s)
            f_ghz   = 100.0 * np.mean(tc[:, 2] <= dt30_GHZ)
            print(f"  {name:28s} p={pal:.1f}: mean={np.mean(t_da):6.1f}+-{np.std(t_da):4.1f}, "
                  f"[p5={q05:5.1f}, p16={q16:5.1f}, p50={q50:5.1f}, p84={q84:5.1f}], "
                  f"a_f={np.mean(ac[:,3]):.2f} | DA(z30/z20)={f30:5.1f}%/{f20:5.1f}% | UHZ(z10.07)={f_uhz_s:4.1f}% GHZ9={f_ghz:4.1f}%")

    # Assert survival-fraction consistency (z=20 and p_al=0.4 are NOT ruled out under W2_tq):
    f20_b03_tq = np.mean(mc_results["Beta0.03 W2_tq (r_tq)"][0][:, 3] <= dt_DA20)
    f30_b03_tq_p4 = np.mean(mc_results["Beta0.03 W2_tq (r_tq)"][4][:, 3] <= dt_DA30)
    f30_b03_bw = np.mean(mc_results["Beta0.03 W2_bw (r_bw)"][0][:, 3] <= dt_DA30)
    f30_b10_bw = np.mean(mc_results["Beta0.10 W2_bw (r_bw)"][0][:, 3] <= dt_DA30)
    assert f20_b03_tq > 0.25 and f30_b03_tq_p4 > 0.35, (f20_b03_tq, f30_b03_tq_p4)
    assert f30_b03_bw == 0.0 and f30_b10_bw == 0.0

    # MC ensemble convergence check (independent seed 999 vs 101 on Beta0.03 W2_tq)
    tc_ind, _ = run_mc("W2_tq", tab_b03_03, 100.0, [M_DA], p_al=0.0, n_trials=N_TR, seed=999)
    m_base = np.mean(mc_results["Beta0.03 W2_tq (r_tq)"][0][:, 3])
    se_comb = math.sqrt(np.var(mc_results["Beta0.03 W2_tq (r_tq)"][0][:, 3])/N_TR + np.var(tc_ind[:, 0])/N_TR)
    z_mc = abs(np.mean(tc_ind[:, 0]) - m_base) / se_comb
    assert z_mc < 3.0, f"MC independent-seed z-score too large: {z_mc}"
    print(f"\nMC independent-seed check (Beta0.03 W2_tq, seed 101 vs 999, N={N_TR}): {m_base:.1f} vs {np.mean(tc_ind[:,0]):.1f} Myr (z={z_mc:.2f})")

    # Seed-mass scan (local-warp closures only; dynamically computed budgets)
    print(f"\nSeed-mass scan -> Dun Aonghasa (3.63e8 Msun; N=50 trials; budgets: "
          f"z=30: {dt_DA30:.1f}, z=21.5: {dt_DA215:.1f}, z=20: {dt_DA20:.1f}, z=14: {dt_DA14:.1f} Myr):")
    SEEDS = [100.0, 1e3, 1e4, 13923.0, 1e5, 9e5, 1e7]
    print(f"{'Model':>26s} | " + " ".join(f"{s:11.0f}" for s in SEEDS))
    for name, mode, tab, pal in [
        ("Beta0.03 W2_bw (p=0)",    "W2_bw",      tab_b03_03, 0.0),
        ("Beta0.10 W2_bw (p=0)",    "W2_bw",      tab_b10_10, 0.0),
        ("Beta0.03 W2_tq (p=0)",    "W2_tq",      tab_b03_03, 0.0),
        ("Beta0.03 W2_tq (p=0.2)",  "W2_tq",      tab_b03_03, 0.2),
        ("Alpha0.10 Dyn (p=0.2)",   "LOP02_pavg", tab_a10_10, 0.2),
        ("Alpha0.10 Dyn50 (p=0.0)", "LOP02_pavg", tab_a10_50, 0.0),
        ("Alpha0.10 Dyn50 (p=0.2)", "LOP02_pavg", tab_a10_50, 0.2),
    ]:
        vals = []
        for k_s, M0_s in enumerate(SEEDS):
            tc, _ = run_mc(mode, tab, M0_s, [M_DA], p_al=pal, n_trials=50, seed=300 + k_s)
            vals.append(f"{np.mean(tc[:,0]):11.1f}")
        print(f"{name:>26s} | " + " ".join(vals))

    print(f"Entire MC section finished in {time.time()-t_mc0:.2f}s!")

    # =========================================================================
    # SECTION 5: SPIN-COUPLED SLIM DISC (MADAU+14) & THIN-MAD SPIN-DOWN (LOWELL+25)
    # =========================================================================
    print("\n" + "=" * 114)
    print("SECTION 5: SPIN-COUPLED SLIM DISC (MADAU+14) & COHERENT THIN-MAD SPIN-DOWN (LOWELL+25)")
    print("=" * 114)

    print("Spin-coupled Madau+14 slim-disc timescales (fixed mdot / mdot_E vs fixed L / L_E = 1):")
    print(f"{'mdot/mdot_E':>12s} | {'a=0: tau(Myr), L/LE, eps':>28s} | {'a=0.7: tau(Myr), L/LE, eps':>28s} | {'a=0.998: tau(Myr), L/LE, eps':>28s} | {'ratio(0.998/0)':>14s}")
    for md in [1.0, 2.0, 3.0, 5.0, 10.0, 30.0]:
        t0, l0, e0 = slim_disc_e_folding(0.0, md)
        t7, l7, e7 = slim_disc_e_folding(0.7, md)
        t9, l9, e9 = slim_disc_e_folding(0.998, md)
        print(f"{md:12.1f} | {t0:8.3f}, {l0:6.3f}, {e0:7.4f}     | {t7:8.3f}, {l7:6.3f}, {e7:7.4f}     | {t9:8.3f}, {l9:6.3f}, {e9:7.4f}     | {t9/t0:14.4f}")

    print("\nFixed-luminosity L/L_E = 1.0 in Madau+14 slim-disc fit (spin contrast):")
    for a_val in [0.0, 0.7, 0.998]:
        md_l1 = brentq(lambda m: madau14_L_over_LE(a_val, m) - 1.0, 0.05, 10.0, xtol=1e-10)
        tau_l1, _, e_l1 = slim_disc_e_folding(a_val, md_l1)
        print(f"  a={a_val:5.3f}: mdot/mdot_E={md_l1:.4f}, eps={e_l1:.4f}, tau_acc={tau_l1:.2f} Myr")

    print("\nMinimum super-Eddington duty cycle f_SE^min (M_0=100 Msun -> observed mass; quiescent off / Edd-a=0.998 off):")
    print(f"{'Object':>24s} {'dt(z30)':>7s} | {'mdot=3 (q / Edd)':>18s} | {'mdot=5 (q / Edd)':>18s} | {'mdot=10 (q / Edd)':>18s} | {'mdot=3,z20 (q/Edd)':>18s}")
    for name, z, lm in [
        ("Dun Aonghasa (VP06)",  8.129,  8.56),
        ("Dun Aonghasa (DB20)",  8.129,  8.89),
        ("J0313-1806 (MgII)",    7.6423, 9.50),
        ("CAPERS-LRD-z9",        9.288,  7.58),
        ("UHZ1 (z_phot=10.30)",  10.30,  7.60),
        ("UHZ1 (z_spec=10.073)", 10.073, 7.60),
        ("GHZ9 (G=2.3)",         10.145, 8.20),
    ]:
        t_obs = cosmic_age_myr(z)
        dt30 = t_obs - t_z30; dt20 = t_obs - t_z20
        N_ef = math.log(10.0**lm / 100.0)
        cols = []
        for md, dt in [(3.0, dt30), (5.0, dt30), (10.0, dt30), (3.0, dt20)]:
            tau_se, _, _ = slim_disc_e_folding(0.998, md)
            f_q = (N_ef * tau_se) / dt
            f_ed = max(0.0, (N_ef / dt - 1.0 / tau_998) / (1.0 / tau_se - 1.0 / tau_998))
            cols.append(f"{f_q:6.3f} / {f_ed:6.3f}")
        print(f"{name:>24s} {dt30:7.1f} | {cols[0]:>18s} | {cols[1]:>18s} | {cols[2]:>18s} | {cols[3]:>18s}")

    a_eq_mad = brentq(lambda a: lowell25_thin_mad(a)[0], 0.05, 0.8, xtol=1e-10)
    _, e_in_eq, eta_EM_eq, eps_NT_eq = lowell25_thin_mad(a_eq_mad)
    a_cur = 0.998; M_cur = 1.0; m_acc = 0.0; dm = 1e-4
    m_to_05 = None
    while a_cur > a_eq_mad + 0.005 and m_acc < 3.0:
        s_c, ei_c, _, _ = lowell25_thin_mad(a_cur)
        a_cur += (s_c / M_cur) * dm
        M_cur += ei_c * dm
        m_acc += dm
        if m_to_05 is None and a_cur <= 0.5:
            m_to_05 = m_acc
    assert abs(a_eq_mad - 0.295) < 0.01 and abs(m_to_05 - 0.23) < 0.03

    tau_MAD_kin = t_Edd * (eps_NT_eq / e_in_eq)
    eps_rad_max = 1.0 - 0.85 * E_isco(a_eq_mad)
    tau_MAD_rad = t_Edd * (eps_rad_max / e_in_eq)
    print(f"\nLowell+25 Thin-MAD (h/r=0.1) Spin-Down Equilibrium:")
    print(f"  a_eq = {a_eq_mad:.4f} (Lowell+25 reported ~0.29), m/M0(a=0.998->0.5) = {m_to_05:.3f} (Lowell+25 Fig. 8: ~0.25)")
    print(f"  At a_eq: eps_NT={eps_NT_eq:.4f}, eta_EM={eta_EM_eq:.4f}, e_in={e_in_eq:.4f}, 1-0.85*e_NT={eps_rad_max:.4f}")
    print(f"  Coherent thin-MAD growth timescale: tau_kin = {tau_MAD_kin:.2f} Myr (non-radiative MHD wind/jet) | "
          f"tau_rad = {tau_MAD_rad:.2f} Myr (if 1-0.85*e_NT radiated)")
    print(f"  Dun Aonghasa (z=30, {dt_DA30:.1f} Myr) M_seed^min under coherent thin-MAD: "
          f"{M_DA*math.exp(-dt_DA30/tau_MAD_kin):.2e} Msun (kin) | {M_DA*math.exp(-dt_DA30/tau_MAD_rad):.2e} Msun (rad)")

    print("\n" + "=" * 114)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Total runtime: {time.time() - t0_wall:.2f} s")
    print("=" * 114)


if __name__ == "__main__":
    main()
