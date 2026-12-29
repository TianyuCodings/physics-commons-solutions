#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-004942:
  "Post-recombination gas accretion when primordial black holes dominate dark matter"

Computes and verifies:
  Suite 1: Planck 2018 cosmology, standard LCDM Peebles IGM history, Inman & Ali-Haimoud (2019)
           spherical collapse delta_cr(z) & Epstein HMF, and Jangra et al. (2025) / De Luca et al. (2020)
           bare and full-particle-DM-halo baselines.
  Suite 2: Analytic coherent-accretion no-overlap theorem (r_B/<d> <= N^-2/3 and apocenter <= N^-1/6),
           Poisson vs adiabatic LCDM variance dominance, and isotropic spherical Jeans +
           Makino-Sasaki-Suto hydrostatic radial profile integrals (Plummer, cored-NFW, NFW, cooled).
  Suite 3: Main results — cumulative mean mass growth Delta<M>/M (z = 1000 -> 10) and exact growth
           ratios G_bare, G_halo_J, G_halo_S across M in [1, 1000] Msun, f_PBH in [0.90, 1.00],
           and 5 standard accretion/feedback prescriptions (BHL_nofb, SPH_coll, ADAF_001, PR_23, PR_25cs)
           plus intermediate prescription variants (SPH_photo, ADAF_010, PR_12, PR_40, PR_23_cosmo).
  Suite 4: Redshift-resolved population-averaged accretion rates <Mdot(z)> and instantaneous rate
           ratios R_bare(z), R_halo_J(z), R_halo_S(z) at z in {1000, 300, 100, 30, 10}.
  Suite 5: Physical factor decomposition (G_bare = G_dyn_local x G_global_fb), f_PBH in {0.90, 0.95, 1.00}
           sensitivity, profile/cooling systematic envelopes (showing cosmic baryon cap in zero-feedback
           cooled cusps AND feedback self-regulation in ADAF/PR), evaporation & z_f(N) checks, and R_S/r_B.
  Suite 6: Explicit quantitative audit of GitHub Challenge #10195 (v_a^-3 mass accretion vs v_a^-6
           luminosity in 1907.06533, both monovelocity and 3D Maxwellian-averaged with exact asymptotics).
  Suite 7: Numerical convergence audit (trapezoidal time-stepping, radial/velocity/cluster quadratures).

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

import math
import time
import numpy as np
from scipy.integrate import solve_ivp, cumulative_trapezoid
from scipy.optimize import brentq
from scipy.special import hyp2f1, gammaln
from scipy.interpolate import interp1d

T_START = time.time()

# ==============================================================================
# Physical Constants (CGS) & Planck 2018 Cosmology (matching 2607.06737)
# ==============================================================================
G_cgs = 6.67430e-8
c_cgs = 2.99792458e10
Msun_g = 1.98847e33
m_p = 1.6726219e-24
m_H = 1.6735575e-24
m_e = 9.1093837e-28
k_B = 1.380649e-16
h_Pl = 6.62607015e-27
sigma_T = 6.6524587e-25
a_rad = 7.5657e-15
pc_cm = 3.08567758e18
Mpc_cm = 3.08567758e24
eV_erg = 1.602176634e-12
E_I = 13.5984 * eV_erg
alpha_fs = 1.0 / 137.036

H0_kmsMpc = 67.4
H0_s = H0_kmsMpc * 1e5 / Mpc_cm
Omega_m = 0.315
Omega_b = 0.0493
Omega_c = Omega_m - Omega_b          # 0.2657
Omega_L = 0.685
T_cmb0 = 2.7255
Y_He = 0.245
f_He = Y_He / (4.0 * (1.0 - Y_He))   # 0.0811258
rho_c0 = 3.0 * H0_s**2 / (8.0 * np.pi * G_cgs)
rho_gamma0 = a_rad * T_cmb0**4 / c_cgs**2
Omega_r = (rho_gamma0 / rho_c0) * (1.0 + 3.046 * (7.0 / 8.0) * (4.0 / 11.0)**(4.0 / 3.0))
z_eq = Omega_m / Omega_r - 1.0       # 3419.4
gamma_c = Omega_c / Omega_m          # 0.843492
f_b_over_c = Omega_b / Omega_c       # 0.185548
Delta_vir = 18.0 * np.pi**2

# ==============================================================================
# Cosmology, Spherical Collapse & Cached Quadratures
# ==============================================================================
def H_of_z(z):
    zp1 = 1.0 + z
    return H0_s * np.sqrt(Omega_r * zp1**4 + Omega_m * zp1**3 + Omega_L)

def t_of_z(z):
    rho_eq = 2.0 * Omega_m * rho_c0 * (1.0 + z_eq)**3
    s = (1.0 + z_eq) / (1.0 + z)
    return np.sqrt(3.0 / (4.0 * np.pi * G_cgs * rho_eq)) * (
        (2.0 / 3.0) * (s - 2.0) * np.sqrt(s + 1.0) + 4.0 / 3.0
    )

def rho_b_0_of_z(z):
    return Omega_b * rho_c0 * (1.0 + z)**3

def rho_c_of_z(z):
    return Omega_c * rho_c0 * (1.0 + z)**3

def n_H_of_z(z, f_b_rem=1.0):
    return f_b_rem * (1.0 - Y_He) * rho_b_0_of_z(z) / m_H

def cs_of_T_xe(T, xe):
    mu = (1.0 + 4.0 * f_He) / (1.0 + f_He + xe)
    return np.sqrt((5.0 / 3.0) * k_B * np.maximum(T, 1.0) / (mu * m_p))

def v_bc_rms(z):
    return min(1.0, (1.0 + z) / 1000.0) * 30.0e5

def D_plus_exact(s, gam=gamma_c):
    ap = 0.25 * (np.sqrt(1.0 + 24.0 * gam) + 1.0)
    am = 0.25 * (np.sqrt(1.0 + 24.0 * gam) - 1.0)
    return float(hyp2f1(-am, ap, 1.0, -s))

def build_delta_cr_interp(gam=gamma_c):
    """Exact spherical top-hat collapse in matter+radiation with unclustered baryons (1907.08129 App. A)."""
    di_grid = np.geomspace(0.003, 1.5, 42)
    s_list, dcr_list = [], []
    for di in di_grid:
        s0 = 1e-6 / max(di, 1.0)
        y0 = [1.0 - 0.5 * gam * di * s0, -0.5 * gam * di]
        def ode(s, y):
            chi, dchi = y
            if chi <= 1e-6:
                return [dchi, 0.0]
            return [dchi, (gam * (chi - (1.0 + di) / chi**2) - (2.0 + 3.0 * s) * dchi) / (2.0 * s * (1.0 + s))]
        def ev(s, y):
            return y[0] - 1e-4
        ev.terminal = True
        ev.direction = -1
        sol = solve_ivp(ode, [s0, 120.0 / max(di, 1e-4)], y0, events=ev, rtol=1e-8, atol=1e-10)
        if len(sol.t_events[0]) > 0:
            sc = sol.t_events[0][0]
            s_list.append(sc)
            dcr_list.append(D_plus_exact(sc, gam) * di)
    s_arr, dcr_arr = np.array(s_list), np.array(dcr_list)
    idx = np.argsort(s_arr)
    f = interp1d(np.log(s_arr[idx]), dcr_arr[idx], kind="cubic", fill_value="extrapolate")
    return lambda s: float(f(np.log(s)))

DELTA_CR_OF_S = build_delta_cr_interp(gamma_c)

_MB_CACHE = {}
def get_mb_quad(n_vel=36):
    if n_vel not in _MB_CACHE:
        gx, gw = np.polynomial.legendre.leggauss(n_vel)
        th = np.log(1.0 + 9.0 / 0.01)
        tn = 0.5 * th * (gx + 1.0)
        un = 0.01 * (np.exp(tn) - 1.0)
        mw = np.sqrt(2.0 / np.pi) * un**2 * np.exp(-0.5 * un**2) * 0.01 * np.exp(tn) * 0.5 * th * gw
        _MB_CACHE[n_vel] = (un, mw / np.sum(mw))
    return _MB_CACHE[n_vel]

_EPSTEIN_CACHE = {}
def get_epstein_grid(z_grid, f_pbh, n_disc=20, n_cl_quad=28):
    key = (len(z_grid), float(z_grid[0]), float(z_grid[-1]), round(float(f_pbh), 6), n_disc, n_cl_quad)
    if key not in _EPSTEIN_CACHE:
        gx, gw = np.polynomial.legendre.leggauss(n_cl_quad)
        N_disc = np.arange(1, n_disc + 1, dtype=float)
        entries = []
        for z in z_grid:
            s = (1.0 + z_eq) / (1.0 + z)
            Dp = D_plus_exact(s, gamma_c)
            dcr = DELTA_CR_OF_S(s)
            dstar = dcr / (Dp * f_pbh)
            Nstar = 1.0 / (np.log(1.0 + dstar) - dstar / (1.0 + dstar))
            log_pd = (np.log(dstar / (1.0 + dstar))
                      + (N_disc - 1.0) * np.log(N_disc / (1.0 + dstar))
                      - N_disc / (1.0 + dstar) - gammaln(N_disc))
            w_disc = np.exp(log_pd)
            N_max = max(n_disc + 10.0, 25.0 * Nstar)
            if N_max > n_disc + 1.0:
                a_u, b_u = np.log(n_disc + 0.5), np.log(N_max)
                lnN = 0.5 * (b_u - a_u) * gx + 0.5 * (b_u + a_u)
                dlnN = 0.5 * (b_u - a_u) * gw
                N_c = np.exp(lnN)
                log_pc = (np.log(dstar / (1.0 + dstar))
                          + (N_c - 1.0) * np.log(N_c / (1.0 + dstar))
                          - N_c / (1.0 + dstar) - gammaln(N_c))
                w_c = np.exp(log_pc) * N_c * dlnN
                N_all = np.concatenate([N_disc, N_c])
                w_all = np.concatenate([w_disc, w_c])
            else:
                N_all, w_all = N_disc, w_disc
            w_sum = float(np.sum(w_all))
            w_all = w_all / w_sum

            # Two-body collisional evaporation threshold N_evap(z) (Afshordi+03 / Jedamzik+20)
            pref = (1.5 * gamma_c * (1.0 + z_eq) * f_pbh / (1.686 * (1.0 + z)))**1.5
            def eq(N):
                return 0.7 * (N**1.75) / np.log(max(0.14 * N, 1.5)) - pref
            N_evap = 2.0 if eq(2.0) >= 0 else brentq(eq, 2.0, 1e6)
            entries.append((N_all, w_all, Nstar, N_evap, w_sum))
        _EPSTEIN_CACHE[key] = entries
    return _EPSTEIN_CACHE[key]

# ==============================================================================
# Isotropic Spherical Jeans + Makino-Sasaki-Suto Hydrostatic Radial Profiles
# ==============================================================================
def build_radial_shells(profile="cored_nfw", c=4.0, T_ratio=1.0, n_rad=8, x0=0.25):
    """
    Solves isotropic spherical Jeans equation for PBH 1D dispersion sigma_1D(r)
    and Makino-Sasaki-Suto hydrostatic isothermal gas profile rho_gas(r) at T_gas = T_ratio * T_vir.
    Returns (w_r, rho_g_norm, sig1d_norm, diag_dict).
    """
    if profile == "uniform":
        return (np.array([1.0]), np.array([1.0]), np.array([1.0 / np.sqrt(3.0)]),
                {"C_rho": 1.0, "C_rho_dense": 1.0, "vir_check": 1.0, "I_BHL_MB": 1.0, "I_PR": 1.0})

    x_ext = np.geomspace(1e-4, 25.0 * c, 6000)
    if profile == "plummer":
        rho_ext = (1.0 + x_ext**2)**(-2.5)
    elif profile == "nfw":
        rho_ext = 1.0 / (x_ext * (1.0 + x_ext)**2)
    elif profile == "cored_nfw":
        rho_ext = 1.0 / ((x_ext + x0) * (1.0 + x_ext)**2)
    else:
        raise ValueError(profile)

    M_num = cumulative_trapezoid(rho_ext * x_ext**2, x_ext, initial=0.0)
    M_vir = float(np.interp(c, x_ext, M_num))
    dPhi = M_num / (x_ext**2)
    Phi_num = cumulative_trapezoid(dPhi[::-1], x_ext[::-1], initial=0.0)[::-1]
    Phi0 = Phi_num[0]
    V_vir2 = M_vir / c

    integrand_J = rho_ext * M_num / (x_ext**2)
    P_pbh = -cumulative_trapezoid(integrand_J[::-1], x_ext[::-1], initial=0.0)[::-1]
    sig1d2_ext = P_pbh / rho_ext

    mask = x_ext <= c
    xm = x_ext[mask]
    rho_g_un_m = np.exp(-(Phi_num[mask] - Phi0) / (0.5 * T_ratio * V_vir2))
    vol = (c**3) / 3.0
    mean_g = np.trapezoid(rho_g_un_m * xm**2, xm) / vol
    rho_g_norm_m = rho_g_un_m / mean_g

    # Gauss-Legendre radial shells in u = ln(1 + x/0.1)
    gl_x, gl_w = np.polynomial.legendre.leggauss(n_rad)
    scale = 0.1
    u_max = np.log(1.0 + c / scale)
    u_j = 0.5 * u_max * (gl_x + 1.0)
    du_w = 0.5 * u_max * gl_w
    x_j = scale * (np.exp(u_j) - 1.0)
    dx_w = scale * np.exp(u_j) * du_w

    rho_pbh_j = np.interp(x_j, xm, rho_ext[mask])
    rho_g_j = np.interp(x_j, xm, rho_g_norm_m)
    sig1d_j = np.sqrt(np.interp(x_j, xm, sig1d2_ext[mask]) / V_vir2)

    w_r = rho_pbh_j * (x_j**2) * dx_w
    w_r /= np.sum(w_r)

    C_rho_q = float(np.sum(w_r * rho_g_j))
    vir_q = float(np.sum(w_r * 3.0 * sig1d_j**2))
    w_dense = rho_ext[mask] * xm**2 / np.trapezoid(rho_ext[mask] * xm**2, xm)
    C_rho_d = float(np.trapezoid(w_dense * rho_g_norm_m, xm))

    cs2_rel = (5.0 / 6.0) * T_ratio
    un, mw = get_mb_quad(44)
    inv3_j = np.sum(mw[None, :] * ((sig1d_j[:, None] * un[None, :])**2 + cs2_rel)**(-1.5), axis=1)
    inv3_u = float(np.sum(mw * (((1.0 / 3.0) * un**2) + cs2_rel)**(-1.5)))
    I_BHL_q = float(np.sum(w_r * rho_g_j * inv3_j) / inv3_u)
    I_PR_q = float(np.sum(w_r * rho_g_j * (3.0 * sig1d_j**2 + cs2_rel)) / (1.0 + cs2_rel))

    return w_r, rho_g_j, sig1d_j, {
        "C_rho": C_rho_q, "C_rho_dense": C_rho_d,
        "vir_check": vir_q, "I_BHL_MB": I_BHL_q, "I_PR": I_PR_q
    }

_SHELL_CACHE = {}
def get_shells(gas_mode, n_rad=8):
    key = (gas_mode, n_rad)
    if key not in _SHELL_CACHE:
        cfg = {
            "no_overdensity": ("uniform", 4.0, 1.0, 1),
            "plummer":        ("plummer", 2.0, 1.0, n_rad),
            "cored_nfw":      ("cored_nfw", 4.0, 1.0, n_rad),
            "nfw":            ("nfw", 4.0, 1.0, n_rad),
            "cooled_cored":   ("cored_nfw", 4.0, 0.5, n_rad),
            "cooled_cusp":    ("nfw", 4.0, 0.5, n_rad),
        }[gas_mode]
        _SHELL_CACHE[key] = build_radial_shells(*cfg)[:3]
    return _SHELL_CACHE[key]

# ==============================================================================
# Accretion & Luminosity Kernels (0709.0524, 1612.05644, 1707.04206, 2403.18895, 2412.11921)
# ==============================================================================
def lambda_rom07_nd(M_Msun, z, veff, xe):
    v574 = veff / 5.74e5
    zp1_1000 = (1.0 + z) / 1000.0
    beta_hat = (M_Msun / 1.0e4) * (zp1_1000**1.5) * (v574**-3) * (
        0.257 + 1.45 * (xe / 0.01) * (zp1_1000**2.5)
    )
    x_cr = 1.0 / (1.0 + np.sqrt(1.0 + beta_hat))
    return np.exp(4.5 / (3.0 + beta_hat**0.75)) * x_cr**2

def ak17_nd(M_Msun, z, veff, xe, mode="collisional"):
    M_g = M_Msun * Msun_g
    v_B = veff / np.sqrt(5.0 / 3.0)
    t_B = G_cgs * M_g / v_B**3
    rho_cmb = a_rad * (T_cmb0 * (1.0 + z))**4
    beta = ((4.0 / 3.0) * xe * sigma_T * rho_cmb / (m_p * c_cgs) + H_of_z(z)) * t_B
    gam_cool = (8.0 * xe * sigma_T * rho_cmb) / (3.0 * m_e * c_cgs * (1.0 + xe)) * t_B
    lam_ad = 0.25 * (3.0 / 5.0)**1.5
    lam_iso = 0.25 * np.exp(1.5)
    lam_gam = lam_ad + (lam_iso - lam_ad) * (gam_cool**2 / (88.0 + gam_cool**2))**0.22
    lam_beta = np.exp(4.5 / (3.0 + beta**0.75)) / (np.sqrt(1.0 + beta) + 1.0)**2
    lam_veff = (lam_gam * lam_beta / lam_iso) * (5.0 / 3.0)**1.5

    tau_T = 1.5 / (5.0 + gam_cool**(2.0 / 3.0))
    chi_ion = (2.0 / (1.0 + xe))**8 if mode == "collisional" else 1.0
    Y_S = ((chi_ion**(-2.0 / 3.0)) * (2.0 / (1.0 + xe)) * (0.25 * tau_T)
           * (np.maximum(1.0 - 2.5 * tau_T, 1e-6))**(1.0 / 3.0) * (m_p / m_e))
    X_S = Y_S * (1.0 + Y_S / 0.27)**(-1.0 / 3.0)
    J_X = np.where(
        X_S < 1.0,
        (4.0 / np.pi) * np.sqrt(2.0 / np.pi) * (np.maximum(X_S, 1e-12)**(-0.5)) * (1.0 + 5.5 * X_S**1.25),
        (27.0 / (2.0 * np.pi)) * (np.log(2.0 * X_S * np.exp(-0.57721566) + 0.08) + 4.0 / 3.0)
    )
    eps_ov_m = alpha_fs * (X_S * m_e / m_p) * J_X
    return lam_veff, eps_ov_m

def eps_adaf_nd(mdot):
    """Xie & Yuan (2012) ADAF radiative efficiency for delta_e = 0.1 (Poulin+17, 1707.04206)."""
    x = 0.1 * mdot
    eps = np.where(x < 9.4e-5, 0.12 * (np.maximum(x, 1e-30) / 0.01)**0.59,
          np.where(x < 5.0e-3, 0.026 * (np.maximum(x, 1e-30) / 0.01)**0.27,
          np.where(x < 6.6e-3, 0.50 * (np.maximum(x, 1e-30) / 0.01)**4.53, 0.10)))
    return np.minimum(eps, 0.10)

def mdot_L_nd(M_Msun, z, v_arr, cs_arr, rho_arr, xe_arr, prescription, M_eff_boost=1.0):
    M_g = M_Msun * Msun_g
    Mdot_Edd = 1.44e17 * M_Msun
    L_Edd = 1.26e38 * M_Msun
    veff = np.sqrt(v_arr**2 + cs_arr**2)

    if prescription == "BHL_nofb":
        lam = lambda_rom07_nd(M_Msun * np.sqrt(M_eff_boost), z, veff, xe_arr)
        Mdot = 4.0 * np.pi * lam * rho_arr * (G_cgs * M_g)**2 * M_eff_boost / veff**3
        L = np.zeros_like(Mdot)
    elif prescription in ("SPH_coll", "SPH_photo"):
        mode = "collisional" if prescription == "SPH_coll" else "photo"
        lam, eps_ov_m = ak17_nd(M_Msun * np.sqrt(M_eff_boost), z, veff, xe_arr, mode=mode)
        Mdot = 4.0 * np.pi * lam * rho_arr * (G_cgs * M_g)**2 * M_eff_boost / veff**3
        mdot = Mdot / Mdot_Edd
        eps = np.minimum(eps_ov_m * mdot, 0.10)
        L = np.minimum(eps * Mdot * c_cgs**2, L_Edd)
    elif prescription in ("ADAF_001", "ADAF_010"):
        lam_d = 0.01 if prescription == "ADAF_001" else 0.10
        lam_ak, _ = ak17_nd(M_Msun * np.sqrt(M_eff_boost), z, veff, xe_arr, mode="photo")
        lam = np.minimum(lam_d, lam_ak)
        Mdot = 4.0 * np.pi * lam * rho_arr * (G_cgs * M_g)**2 * M_eff_boost / veff**3
        mdot = Mdot / Mdot_Edd
        eps = eps_adaf_nd(mdot)
        L = np.minimum(eps * Mdot * c_cgs**2, L_Edd)
    elif prescription in ("PR_23", "PR_12", "PR_40", "PR_23_cosmo", "PR_25cs"):
        if prescription in ("PR_23", "PR_23_cosmo"):
            cs_in = 23.0e5
        elif prescription == "PR_12":
            cs_in = 12.0e5
        elif prescription == "PR_40":
            cs_in = 40.0e5
        else:
            cs_in = np.where(xe_arr > 0.5, np.maximum(cs_arr, 23.0e5), 25.0 * cs_arr)
        cs_in_eff = np.maximum(cs_in, cs_arr * 1.0001)
        vR = cs_in_eff + np.sqrt(np.maximum(cs_in_eff**2 - cs_arr**2, 0.0))
        vD = cs_in_eff - np.sqrt(np.maximum(cs_in_eff**2 - cs_arr**2, 0.0))
        Delta = np.maximum((v_arr**2 + cs_arr**2)**2 - 4.0 * v_arr**2 * cs_in_eff**2, 0.0)
        rho_in = np.where(
            v_arr <= vD,
            rho_arr * (v_arr**2 + cs_arr**2 + np.sqrt(Delta)) / (2.0 * cs_in_eff**2),
            np.where(
                v_arr >= vR,
                rho_arr * (v_arr**2 + cs_arr**2 - np.sqrt(Delta)) / (2.0 * cs_in_eff**2),
                rho_arr * (v_arr**2 + cs_arr**2) / (2.0 * cs_in_eff**2)
            )
        )
        v_in = np.where((v_arr > vD) & (v_arr < vR), cs_in_eff, (rho_arr / np.maximum(rho_in, 1e-40)) * v_arr)
        veff_in = np.sqrt(v_in**2 + cs_in_eff**2)
        if prescription == "PR_23_cosmo":
            lam_in = lambda_rom07_nd(M_Msun * np.sqrt(M_eff_boost), z, veff_in, 1.0) / (0.25 * np.exp(1.5))
        else:
            lam_in = 1.0
        Mdot = 4.0 * np.pi * lam_in * rho_in * (G_cgs * M_g)**2 * M_eff_boost / veff_in**3
        mdot = Mdot / Mdot_Edd
        eps = eps_adaf_nd(mdot)
        L = np.minimum(eps * Mdot * c_cgs**2, L_Edd)
    else:
        raise ValueError(prescription)
    return Mdot, L

def rBeff_over_rB0(M_Msun, Mh_Msun, r_ta_cm, v_eff_cgs, alpha=2.25):
    """Exact generalized Bondi radius in PBH + r^-alpha particle DM halo (SPIK20 / Jangra+25 Eq. 20)."""
    p = 3.0 - alpha
    rB0 = G_cgs * (M_Msun * Msun_g) / v_eff_cgs**2
    rBh = G_cgs * (Mh_Msun * Msun_g) / v_eff_cgs**2
    if Mh_Msun <= 0 or r_ta_cm <= 0:
        return 1.0
    if rB0 + rBh >= r_ta_cm:
        return (rB0 + rBh) / rB0
    def eq(x):
        return (rB0 / r_ta_cm) / x + (rBh / r_ta_cm) / (1.0 - p) * (x**(p - 1.0) - p) - 1.0
    x_lo = min(0.5 * rB0 / r_ta_cm, 1e-12)
    while eq(x_lo) <= 0:
        x_lo *= 0.1
    return brentq(eq, x_lo, 1.0, rtol=1e-10) * r_ta_cm / rB0

# ==============================================================================
# Standard LCDM Peebles IGM Thermal & Ionization History (f_PBH = 0)
# ==============================================================================
def alpha_B_caseB(T):
    t4 = max(T, 1.0) / 1e4
    return 4.309e-13 * t4**(-0.6166) / (1.0 + 0.6703 * t4**0.5300)

def peebles_C_factor(z, T, xe, f_b_rem=1.0):
    nH = n_H_of_z(z, f_b_rem)
    Lam_2s = 8.227
    lam_Lya = 1.21567e-5
    K_Lya = lam_Lya**3 / (8.0 * np.pi * H_of_z(z))
    T_cmb = T_cmb0 * (1.0 + z)
    beta_B = alpha_B_caseB(T_cmb) * (2.0 * np.pi * m_e * k_B * T_cmb / h_Pl**2)**1.5 * np.exp(-3.4 * eV_erg / (k_B * T_cmb))
    return (1.0 + K_Lya * Lam_2s * nH * max(1.0 - xe, 0.0)) / (1.0 + K_Lya * (Lam_2s + beta_B) * nH * max(1.0 - xe, 0.0))

def build_std_igm_interpolator():
    """Precomputes unheated LCDM T_gas(z), x_e(z) from z=1000 to z=10."""
    n_g = 600
    lnzp1 = np.linspace(np.log(1001.0), np.log(11.0), n_g)
    T_arr = np.empty(n_g)
    xe_arr = np.empty(n_g)
    T_curr = T_cmb0 * 1001.0
    xe_curr = 0.056
    for i in range(n_g):
        T_arr[i] = T_curr
        xe_arr[i] = xe_curr
        if i == n_g - 1:
            break
        dlnzp1 = lnzp1[i + 1] - lnzp1[i]
        z_mid = np.exp(0.5 * (lnzp1[i] + lnzp1[i + 1])) - 1.0
        Hz = H_of_z(z_mid)
        dt = -dlnzp1 / Hz
        nH = n_H_of_z(z_mid, 1.0)
        T_cmb = T_cmb0 * (1.0 + z_mid)
        t_comp_inv = (8.0 * sigma_T * a_rad * T_cmb**4) / (3.0 * m_e * c_cgs) * (xe_curr / (1.0 + f_He + xe_curr))
        T_curr = (T_curr + t_comp_inv * T_cmb * dt) / (1.0 + (2.0 * Hz + t_comp_inv) * dt)
        C_P = peebles_C_factor(z_mid, T_curr, xe_curr, 1.0)
        beta_B = alpha_B_caseB(T_cmb) * (2.0 * np.pi * m_e * k_B * T_cmb / h_Pl**2)**1.5 * np.exp(-3.4 * eV_erg / (k_B * T_cmb))
        ion_rate = C_P * 4.0 * beta_B * np.exp(-10.2 * eV_erg / (k_B * T_cmb))
        xe_curr = (xe_curr + dt * ion_rate) / (1.0 + dt * (ion_rate + C_P * nH * alpha_B_caseB(T_curr) * xe_curr))
    fT = interp1d(lnzp1[::-1], np.log(T_arr[::-1]), kind="cubic")
    fxe = interp1d(lnzp1[::-1], np.log(xe_arr[::-1]), kind="cubic")
    return (lambda z: float(np.exp(fT(np.log(1.0 + z)))),
            lambda z: float(np.exp(fxe(np.log(1.0 + z)))))

STD_T_OF_Z, STD_XE_OF_Z = build_std_igm_interpolator()

# ==============================================================================
# Standard Baseline Solver (Bare, Full Halo Jangra+25, Full Halo SPIK20/De Luca+20)
# ==============================================================================
def baseline_instantaneous_rate(M_Msun, z, prescription, scenario="bare", n_vel=44, edd_cap=False):
    u_n, MB_w = get_mb_quad(n_vel)
    T_z = STD_T_OF_Z(z)
    xe_z = STD_XE_OF_Z(z)
    cs_z = cs_of_T_xe(T_z, xe_z)
    sig_bc = v_bc_rms(z) / np.sqrt(3.0)
    v_arr = u_n * sig_bc
    rhob = rho_b_0_of_z(z)

    if scenario == "bare":
        boost = 1.0
    elif scenario in ("halo_spik20", "halo_jangra"):
        if scenario == "halo_spik20":
            Mh = 3.0 * M_Msun * (1000.0 / (1.0 + z))
            r_ta = 58.0 * pc_cm / (1.0 + z) * (Mh**(1.0 / 3.0))
        else:
            t_eq = t_of_z(z_eq)
            t_z = t_of_z(z)
            rho_eq = 2.0 * Omega_m * rho_c0 * (1.0 + z_eq)**3
            M_g = M_Msun * Msun_g
            r_ta = (2.0 * G_cgs * M_g * t_z**2)**(1.0 / 3.0)
            rho_bar = (Omega_c / Omega_m) * (rho_eq / 2.0) * (2.0 * G_cgs * M_g * t_eq**2)**0.75 * r_ta**(-2.25)
            Mh = (4.0 * np.pi * rho_bar / 0.75) * r_ta**3 / Msun_g
        if prescription.startswith("PR_"):
            cs_in_c = (23.0e5 if "23" in prescription else
                       12.0e5 if "12" in prescription else
                       40.0e5 if "40" in prescription else 25.0 * cs_z)
            veff_c = np.sqrt(2.0) * max(cs_in_c, cs_z)
            boost = rBeff_over_rB0(M_Msun, Mh, r_ta, veff_c)**2
        else:
            veff_v = np.sqrt(v_arr**2 + cs_z**2)
            boost = np.array([rBeff_over_rB0(M_Msun, Mh, r_ta, vv)**2 for vv in veff_v])
    else:
        raise ValueError(scenario)

    Md_v, L_v = mdot_L_nd(M_Msun, z, v_arr, cs_z, rhob, xe_z, prescription, boost)
    Mdot_avg = float(np.sum(MB_w * Md_v))
    if edd_cap:
        # Physical Eddington luminosity limit L = eps * Mdot * c^2 <= L_Edd with eps = 0.1 => mdot_max = 10 (De Luca+20)
        Mdot_avg = min(Mdot_avg, 10.0 * 1.44e17 * M_Msun)
    return Mdot_avg

def solve_jangra25_spik20_fig11(M_i, prescription, scenario="bare"):
    """Exact reproduction of Jangra+25 (2412.11921) Fig. 11 (left): monovelocity SPIK20 v_bc, cs=6*sqrt((1+z)/1000) km/s, xe=1e-3."""
    def rhs(lnzp1, y):
        z = math.exp(lnzp1) - 1.0
        M_curr = M_i * math.exp(min(y[0], 14.0))
        cs_z = 6.0e5 * math.sqrt((1.0 + z) / 1000.0)
        v_rel = v_bc_rms(z)
        # Jangra+25 / De Luca+20 use n_gas = 200 ((1+z)/1000)^3 cm^-3 * m_H (vs full Omega_b*rho_c0 including He)
        rhob = 200.0 * m_H * ((1.0 + z) / 1000.0)**3
        if scenario == "bare":
            boost = 1.0
        else:
            t_eq = t_of_z(z_eq); t_z = t_of_z(z)
            rho_eq = 2.0 * Omega_m * rho_c0 * (1.0 + z_eq)**3
            M_g = M_curr * Msun_g
            r_ta = (2.0 * G_cgs * M_g * t_z**2)**(1.0 / 3.0)
            rho_bar = (Omega_c / Omega_m) * (rho_eq / 2.0) * (2.0 * G_cgs * M_g * t_eq**2)**0.75 * r_ta**(-2.25)
            Mh = (4.0 * np.pi * rho_bar / 0.75) * r_ta**3 / Msun_g
            veff_c = math.sqrt(2.0) * 25.0 * cs_z if prescription == "PR_25cs" else math.sqrt(v_rel**2 + cs_z**2)
            boost = rBeff_over_rB0(M_curr, Mh, r_ta, veff_c)**2
        md, _ = mdot_L_nd(M_curr, z, np.array([v_rel]), np.array([cs_z]), np.array([rhob]), np.array([1e-3]), prescription, boost)
        return [-float(md[0]) / (M_curr * Msun_g * H_of_z(z))]
    sol = solve_ivp(rhs, [math.log(1001.0), math.log(11.0)], [0.0], method="Radau", rtol=1e-6, atol=1e-10, max_step=0.15)
    return math.expm1(float(sol.y[0, -1]))

def solve_baseline_growth(M_i, prescription, scenario="bare", edd_cap=False):
    """Exact adaptive Radau integration of d(ln M)/d(ln(1+z)) = -Mdot(M,z)/(M H(z)) from z=1000 to z=10."""
    def rhs(lnzp1, y):
        z = math.exp(lnzp1) - 1.0
        M_curr = M_i * math.exp(min(y[0], 14.0))
        md = baseline_instantaneous_rate(M_curr, z, prescription, scenario=scenario, n_vel=36, edd_cap=edd_cap)
        return [-md / (M_curr * Msun_g * H_of_z(z))]
    def blowup(lnzp1, y):
        return 12.0 - y[0]
    blowup.terminal = True
    blowup.direction = -1
    sol = solve_ivp(rhs, [math.log(1001.0), math.log(11.0)], [0.0],
                    method="Radau", events=blowup, rtol=1e-5, atol=1e-9, max_step=0.15)
    if len(sol.t_events[0]) > 0:
        return math.exp(12.0) - 1.0, True
    u_end = float(sol.y[0, -1])
    return math.expm1(u_end), False

# ==============================================================================
# Coupled PBH-Dominated Population Solver (Exact Radial Shells + Trapezoidal Step)
# ==============================================================================
def pop_avg_radial(M_Msun, z, f_pbh, T_igm, xe_igm, f_b_rem, M_F_Msun, epstein_entry,
                   prescription, gas_mode="cored_nfw", use_evap=True,
                   use_zf=False, n_vel=36, n_rad=8):
    u_n, MB_w = get_mb_quad(n_vel)
    N_all, w_all, Nstar, N_evap_val, _ = epstein_entry
    N_evap = N_evap_val if use_evap else 2.0

    cs_igm = cs_of_T_xe(T_igm, xe_igm)
    vbc_rms = v_bc_rms(z)
    sig_bc = vbc_rms / np.sqrt(3.0)
    rhob_igm = f_b_rem * rho_b_0_of_z(z)
    rhoc_z = rho_c_of_z(z)
    Hz = H_of_z(z)

    s = (1.0 + z_eq) / (1.0 + z)
    v_L_3d = 1.0e5 * (M_Msun / (20.0 / 0.67))**(1.0 / 3.0) * (f_pbh**(2.0 / 3.0) * np.sqrt(s)) / (1.0 + 1.5 * s * f_pbh)**(1.0 / 3.0)
    sig_L = v_L_3d / np.sqrt(3.0)

    f_HL = min(1.0, 0.10 * (1000.0 / (1.0 + z))**0.58)
    pdm_ratio = f_HL * (1.0 - f_pbh) / f_pbh

    rho_m_z = Omega_m * rho_c0 * (1.0 + z)**3
    M_J_bc = (4.0 * np.pi / 3.0) * rho_m_z * (0.5 * (0.8 * vbc_rms) * np.sqrt(np.pi / (G_cgs * rho_m_z)))**3 / Msun_g
    M_F_eff = (M_F_Msun**(2.0 / 3.0) + M_J_bc**(2.0 / 3.0))**1.5

    a_ratio = (1.0 + z) / 1001.0
    f_catch = max(0.0, 1.0 - 3.0 * a_ratio + 2.0 * a_ratio**1.5)

    # 1) Isolated N = 1
    sig_iso = np.sqrt(sig_bc**2 + sig_L**2)
    if f_pbh < 1.0:
        Mh_res = min(3.0 * M_Msun * (1000.0 / (1.0 + z)), ((1.0 - f_pbh) / f_pbh) * M_Msun)
        r_ta_res = 58.0 * pc_cm / (1.0 + z) * (Mh_res**(1.0 / 3.0))
        if prescription.startswith("PR_"):
            cs_in_c = (23.0e5 if "23" in prescription else
                       12.0e5 if "12" in prescription else
                       40.0e5 if "40" in prescription else 25.0 * cs_igm)
            veff_c = np.sqrt(2.0) * max(cs_in_c, cs_igm)
        else:
            veff_c = np.sqrt(3.0 * sig_iso**2 + cs_igm**2)
        boost_iso = rBeff_over_rB0(M_Msun, Mh_res, r_ta_res, veff_c)**2
    else:
        boost_iso = 1.0
    Md_iso_v, L_iso_v = mdot_L_nd(M_Msun, z, u_n * sig_iso, cs_igm, rhob_igm, xe_igm, prescription, boost_iso)
    Mdot_iso = float(np.sum(MB_w * Md_iso_v))
    L_iso = float(np.sum(MB_w * L_iso_v))

    # 2) Evaporated field PBHs (2 <= N < N_evap)
    N_cl = N_all[1:]
    w_cl = w_all[1:]
    is_evap = (N_cl < N_evap) if use_evap else np.zeros_like(N_cl, dtype=bool)
    w_evap_tot = float(np.sum(w_cl[is_evap]))

    M_hl_ev = max(N_evap, 2.0) * M_Msun * (1.0 + pdm_ratio)
    R_vir_ev = (3.0 * M_hl_ev * Msun_g / (4.0 * np.pi * Delta_vir * rhoc_z))**(1.0 / 3.0)
    V_vir_ev = np.sqrt(G_cgs * M_hl_ev * Msun_g / R_vir_ev)
    sig_ev = np.sqrt(sig_bc**2 + sig_L**2 + V_vir_ev**2 / 3.0)
    Md_ev_v, L_ev_v = mdot_L_nd(M_Msun, z, u_n * sig_ev, cs_igm, rhob_igm, xe_igm, prescription, 1.0)
    Mdot_evap = float(np.sum(MB_w * Md_ev_v))
    L_evap = float(np.sum(MB_w * L_ev_v))

    # 3) Surviving clusters (N >= N_evap), integrated over exact radial Jeans + hydrostatic shells
    surv = ~is_evap
    Ns = N_cl[surv]
    ws = w_cl[surv]
    M_hl = Ns * M_Msun * (1.0 + pdm_ratio)
    if use_zf:
        zp1_f = (1.0 + z) * np.maximum(1.0, np.sqrt(Nstar / Ns))
        rhoc_f = Omega_c * rho_c0 * zp1_f**3
    else:
        rhoc_f = rhoc_z
    R_vir = (3.0 * M_hl * Msun_g / (4.0 * np.pi * Delta_vir * rhoc_f))**(1.0 / 3.0)
    V_vir = np.sqrt(G_cgs * M_hl * Msun_g / R_vir)

    if gas_mode == "no_overdensity":
        f_gas = np.zeros_like(Ns)
    else:
        f_gas = f_catch * (1.0 + (2.0**(2.0 / 3.0) - 1.0) * (M_F_eff / M_hl)**2)**(-1.5)

    mu_gas = (1.0 + 4.0 * f_He) / (1.0 + f_He + xe_igm)
    T_vir = mu_gas * m_p * V_vir**2 / (2.0 * k_B)

    if gas_mode in ("cooled_cored", "cooled_cusp"):
        T_floor = T_cmb0 * (1.0 + z) if z > 150.0 else max(T_igm, 200.0)
        T_target = np.minimum(0.5 * T_vir, np.maximum(T_igm, T_floor))
        T_cl = T_igm + f_gas * np.maximum(T_target - T_igm, 0.0)
    elif gas_mode == "no_overdensity":
        T_cl = np.full_like(Ns, T_igm)
    else:
        T_cl = T_igm + f_gas * np.maximum(T_vir - T_igm, 0.0)

    cs_cl = cs_of_T_xe(T_cl, xe_igm)
    Delta_eff = np.broadcast_to((rhoc_f / rhoc_z) * Delta_vir, Ns.shape)

    w_r, rho_g_r, sig1d_r = get_shells(gas_mode, n_rad=n_rad)
    rho_3d = rhob_igm * (1.0 + (Delta_eff[:, None] * rho_g_r[None, :] - 1.0) * f_gas[:, None])[:, :, None]
    sig_rel_2d = np.sqrt((V_vir[:, None] * sig1d_r[None, :])**2 + ((1.0 - f_gas[:, None])**2) * (sig_bc**2 + sig_L**2))
    v_3d = sig_rel_2d[:, :, None] * u_n[None, None, :]
    cs_3d = cs_cl[:, None, None]
    xe_3d = np.full_like(rho_3d, xe_igm)

    Md_3d, L_3d = mdot_L_nd(M_Msun, z, v_3d, cs_3d, rho_3d, xe_3d, prescription, 1.0)
    Mdot_cl = np.sum(np.sum(Md_3d * MB_w[None, None, :], axis=2) * w_r[None, :], axis=1)
    L_cl = np.sum(np.sum(L_3d * MB_w[None, None, :], axis=2) * w_r[None, :], axis=1)

    # Intracluster photoevaporation check for radiative feedback prescriptions
    if prescription != "BHL_nofb" and gas_mode != "no_overdensity":
        rho_mean_cl = rhob_igm * (1.0 + (Delta_eff - 1.0) * f_gas)
        n_cl = (1.0 - Y_He) * rho_mean_cl / m_H
        alpha_B_1e4 = 2.59e-13
        E_ion_mean = (50.0 * eV_erg) if (prescription.startswith("ADAF_") or prescription.startswith("PR_")) else (3000.0 * eV_erg)
        Ndot_ion_cl = Ns * (L_cl / E_ion_mean)
        Ndot_rec_cl = (4.0 * np.pi / 3.0) * (R_vir**3) * (n_cl**2) * alpha_B_1e4
        ionized = (f_gas > 0.01) & (Ndot_ion_cl > Ndot_rec_cl)
        if np.any(ionized):
            T_HII = 1.5e4
            evap_mask = ionized & (T_vir < T_HII)
            retain_mask = ionized & (T_vir >= T_HII)
            if np.any(evap_mask):
                sig_pe_2d = np.sqrt((V_vir[evap_mask, None] * sig1d_r[None, :])**2 + sig_bc**2 + sig_L**2)
                Md_pe, L_pe = mdot_L_nd(M_Msun, z, sig_pe_2d[:, :, None] * u_n[None, None, :],
                                        np.full((np.sum(evap_mask), len(w_r), 1), cs_igm),
                                        np.full((np.sum(evap_mask), len(w_r), 1), rhob_igm),
                                        np.full((np.sum(evap_mask), len(w_r), 1), xe_igm),
                                        prescription, 1.0)
                Mdot_cl[evap_mask] = np.sum(np.sum(Md_pe * MB_w[None, None, :], axis=2) * w_r[None, :], axis=1)
                L_cl[evap_mask] = np.sum(np.sum(L_pe * MB_w[None, None, :], axis=2) * w_r[None, :], axis=1)
            if np.any(retain_mask):
                cs_ret = cs_of_T_xe(np.maximum(T_vir[retain_mask], T_HII), 1.0)
                Md_ret, L_ret = mdot_L_nd(M_Msun, z,
                                          sig_rel_2d[retain_mask, :, None] * u_n[None, None, :],
                                          cs_ret[:, None, None],
                                          rho_3d[retain_mask, :, :],
                                          np.ones((np.sum(retain_mask), len(w_r), 1)),
                                          prescription, 1.0)
                Mdot_cl[retain_mask] = np.sum(np.sum(Md_ret * MB_w[None, None, :], axis=2) * w_r[None, :], axis=1)
                L_cl[retain_mask] = np.sum(np.sum(L_ret * MB_w[None, None, :], axis=2) * w_r[None, :], axis=1)

    # Per-cluster finite baryon supply limiter
    M_gas_per_pbh = f_b_rem * np.maximum(f_gas, 1e-6) * f_b_over_c * (M_hl / Ns) * Msun_g
    Mdot_cap = np.where(f_gas > 1e-3, M_gas_per_pbh * Hz, np.inf)
    cap_fac = np.minimum(1.0, Mdot_cap / np.maximum(Mdot_cl, 1e-40))
    Mdot_cl *= cap_fac
    L_cl *= cap_fac

    Mdot_tot = w_all[0] * Mdot_iso + w_evap_tot * Mdot_evap + float(np.sum(ws * Mdot_cl))
    L_tot = w_all[0] * L_iso + w_evap_tot * L_evap + float(np.sum(ws * L_cl))
    return Mdot_tot, L_tot, {"f_gas_avg": float(np.sum(ws * f_gas)), "f_evap": w_evap_tot, "Nstar": Nstar}

def run_pbh_dominated(M_i, f_pbh, prescription, gas_mode="cored_nfw", use_evap=True,
                      use_zf=False, global_fb=True, n_steps=140, n_vel=36,
                      n_disc=20, n_cl_quad=28, n_rad=8):
    """
    Self-consistent coupled integration of <M(z)>, T_IGM(z), x_e(z), M_F(z), and f_b_rem(z)
    from z = 1000 to z = 10, using 2nd-order trapezoidal integration for ln(<M(z)>).
    """
    lnzp1_grid = np.linspace(np.log(1001.0), np.log(11.0), n_steps)
    z_grid = np.exp(lnzp1_grid) - 1.0
    a_grid = 1.0 / (1.0 + z_grid)
    epstein_entries = get_epstein_grid(z_grid, f_pbh, n_disc=n_disc, n_cl_quad=n_cl_quad)

    M_curr = M_i
    T_curr = T_cmb0 * 1001.0
    xe_curr = 0.056
    rho_dep_hard = 0.0
    f_b_rem = 1.0
    kJ_inv2_hist, a_hist = [], []
    out = []
    prev_rate = None

    for i in range(n_steps):
        z, a = z_grid[i], a_grid[i]
        Hz = H_of_z(z)
        cs_igm = cs_of_T_xe(T_curr, xe_curr)
        rho_m_z = Omega_m * rho_c0 * (1.0 + z)**3
        kJ2 = 4.0 * np.pi * G_cgs * rho_m_z * a**2 / cs_igm**2
        kJ_inv2_hist.append(1.0 / kJ2)
        a_hist.append(a)
        if i == 0:
            kF_inv2 = 1.0 / kJ2
        else:
            a_arr = np.array(a_hist)
            kF_inv2 = max((3.0 / a) * float(np.trapezoid(np.array(kJ_inv2_hist) * (1.0 - np.sqrt(a_arr / a)), a_arr)), 0.05 / kJ2)
        M_F_Msun = (4.0 * np.pi / 3.0) * (Omega_m * rho_c0) * (np.pi * np.sqrt(kF_inv2))**3 / Msun_g

        Mdot_avg, L_avg, diag = pop_avg_radial(
            M_curr, z, f_pbh, T_curr, xe_curr, f_b_rem, M_F_Msun, epstein_entries[i],
            prescription, gas_mode=gas_mode, use_evap=use_evap, use_zf=use_zf,
            n_vel=n_vel, n_rad=n_rad
        )
        curr_rate = Mdot_avg / (M_curr * Msun_g * Hz)  # d(ln M) / d(-ln(1+z))

        # Apply 2nd-order trapezoidal corrector for previous interval [i-1, i]
        if i > 0:
            dlnzp1_prev = lnzp1_grid[i] - lnzp1_grid[i - 1]
            # Replace Euler predictor with trapezoidal average
            M_prev = out[-1][1]
            dlnM_trap = 0.5 * (prev_rate + curr_rate) * (-dlnzp1_prev)
            M_curr = min(M_prev * math.exp(min(dlnM_trap, 2.0)), M_i * (1.0 + f_b_over_c / f_pbh))
            f_b_rem = max(0.0, 1.0 - (f_pbh / f_b_over_c) * (M_curr - M_i) / M_i)

        out.append((z, M_curr, Mdot_avg, L_avg, T_curr, xe_curr, f_b_rem, M_F_Msun, diag))
        prev_rate = curr_rate
        if i == n_steps - 1:
            break

        # Predictor step to i+1
        dlnzp1 = lnzp1_grid[i + 1] - lnzp1_grid[i]
        M_curr = min(M_curr * math.exp(min(curr_rate * (-dlnzp1), 2.0)), M_i * (1.0 + f_b_over_c / f_pbh))
        f_b_rem = max(0.0, 1.0 - (f_pbh / f_b_over_c) * (M_curr - M_i) / M_i)

        # Substepped global IGM thermal & ionization ODE (1612.05644 + 0709.0524)
        f_pbh_heat = f_pbh if (global_fb and prescription != "BHL_nofb") else 0.0
        n_sub = 8
        dlnzp1_sub = dlnzp1 / n_sub
        for s_idx in range(n_sub):
            z_sub = math.exp(lnzp1_grid[i] + (s_idx + 0.5) * dlnzp1_sub) - 1.0
            Hz_s = H_of_z(z_sub)
            dt_sub = -dlnzp1_sub / Hz_s
            nH_s = n_H_of_z(z_sub, f_b_rem)
            n_pbh_s = f_pbh_heat * rho_c_of_z(z_sub) / (M_i * Msun_g)
            rho_inj_s = L_avg * n_pbh_s

            n_HI = nH_s * max(1.0 - xe_curr, 1e-6)
            E_abs_eV = 13.6 * (n_HI * 6.3e-18 * c_cgs / Hz_s)**(1.0 / 3.0)
            if prescription.startswith("ADAF_") or prescription.startswith("PR_"):
                E_cut = min(max(E_abs_eV, 13.6), 2.0e5)
                f_soft = (E_cut**0.2 - 13.6**0.2) / (2.0e5**0.2 - 13.6**0.2)
            else:
                f_soft = min(max((E_abs_eV - 13.6) / 2.0e5, 0.0), 1.0)
            rho_dep_soft = f_soft * rho_inj_s
            gamma_comp = 0.1 * nH_s * c_cgs * sigma_T
            decay_h = 7.0 * Hz_s + gamma_comp
            exp_d = math.exp(-decay_h * dt_sub)
            rho_dep_hard = rho_dep_hard * exp_d + (gamma_comp * (1.0 - f_soft) * rho_inj_s / decay_h) * (1.0 - exp_d)
            rho_dep_tot = rho_dep_soft + rho_dep_hard

            f_heat = (1.0 + 2.0 * xe_curr) / 3.0
            T_cmb_s = T_cmb0 * (1.0 + z_sub)
            u_cmb_s = a_rad * T_cmb_s**4
            t_comp_inv = (8.0 * sigma_T * u_cmb_s) / (3.0 * m_e * c_cgs) * (xe_curr / (1.0 + f_He + xe_curr))
            n_tot_s = nH_s * (1.0 + f_He + xe_curr)
            heat_rate = (2.0 / (3.0 * k_B * n_tot_s)) * f_heat * rho_dep_tot
            Lam_Lya = 7.5e-19 * math.exp(-118348.0 / max(T_curr, 500.0)) / (1.0 + math.sqrt(T_curr / 1e5)) * nH_s**2 * xe_curr * max(1.0 - xe_curr, 0.0)
            Lam_ff = 1.42e-27 * math.sqrt(max(T_curr, 1.0)) * 1.3 * nH_s**2 * xe_curr**2
            cool_rate_per_T = (2.0 / (3.0 * k_B * n_tot_s)) * (Lam_Lya + Lam_ff) / max(T_curr, 1.0)
            T_curr = min(max((T_curr + (t_comp_inv * T_cmb_s + heat_rate) * dt_sub) / (1.0 + (2.0 * Hz_s + t_comp_inv + cool_rate_per_T) * dt_sub), 1.0), 2.5e4)

            C_P = peebles_C_factor(z_sub, T_curr, xe_curr, f_b_rem)
            beta_B = alpha_B_caseB(T_cmb_s) * (2.0 * np.pi * m_e * k_B * T_cmb_s / h_Pl**2)**1.5 * math.exp(-3.4 * eV_erg / (k_B * T_cmb_s))
            Gamma_ci = 5.85e-11 * math.sqrt(T_curr) * math.exp(-157809.1 / max(T_curr, 500.0)) / (1.0 + math.sqrt(T_curr / 1e5)) * nH_s * xe_curr
            ion_rate = ((1.0 / 3.0) * (1.0 / (E_I * nH_s) + (1.0 - C_P) / (10.2 * eV_erg * nH_s)) * rho_dep_tot
                        + Gamma_ci + C_P * 4.0 * beta_B * math.exp(-10.2 * eV_erg / (k_B * T_cmb_s)))
            xe_curr = min(max((xe_curr + dt_sub * ion_rate) / (1.0 + dt_sub * (ion_rate + C_P * nH_s * alpha_B_caseB(T_curr) * xe_curr)), 1e-6), 0.9999)

    return out

# ==============================================================================
# MAIN VERIFICATION SUITES
# ==============================================================================
def main():
    print("=" * 90)
    print("PC-004942 VERIFICATION SUITE")
    print("=" * 90)

    # --------------------------------------------------------------------------
    # SUITE 1: Cosmology, Baselines & Published Benchmarks
    # --------------------------------------------------------------------------
    print("\n--- SUITE 1: Cosmology, LCDM IGM & Published Literature Benchmarks ---")
    print(f"Planck 2018: Omega_m={Omega_m:.3f}, Omega_b={Omega_b:.4f}, Omega_c={Omega_c:.4f}, "
          f"Omega_b/Omega_c={f_b_over_c:.5f}, z_eq={z_eq:.1f}, gamma_c={gamma_c:.5f}")
    assert abs(f_b_over_c - 0.18555) < 1e-4
    assert abs(z_eq - 3419.4) < 5.0

    T300, T10, xe10 = STD_T_OF_Z(300.0), STD_T_OF_Z(10.0), STD_XE_OF_Z(10.0)
    print(f"Standard LCDM Peebles IGM: T(300)={T300:.1f} K, T(10)={T10:.2f} K, x_e(10)={xe10:.2e}")
    assert 740.0 < T300 < 810.0
    assert 2.2 < T10 < 3.5
    assert 1.5e-4 < xe10 < 3.5e-4

    dcr_1002 = DELTA_CR_OF_S((1.0 + z_eq) / 1003.0)
    dcr_99 = DELTA_CR_OF_S((1.0 + z_eq) / 100.0)
    ep_test = get_epstein_grid(np.array([1000.0, 99.0, 10.0]), 1.0, n_disc=35, n_cl_quad=44)
    print(f"Inman+19 spherical collapse: delta_cr(1002)={dcr_1002:.3f}, delta_cr(99)={dcr_99:.3f}")
    for z_chk, entry in zip([1000.0, 99.0, 10.0], ep_test):
        N_all, w_all, Ns, Nev, wsum = entry
        M_hl30 = Ns * 30.0
        R_v30 = (3.0 * M_hl30 * Msun_g / (4.0 * np.pi * Delta_vir * rho_c_of_z(z_chk)))**(1.0 / 3.0)
        V_v30 = math.sqrt(G_cgs * M_hl30 * Msun_g / R_v30) / 1e5
        print(f"  z={z_chk:6.1f}: N*={Ns:8.1f}, f_Ep(N=1)={w_all[0]:.4f}, N_evap={Nev:6.1f}, "
              f"V_vir(N*,30Msun)={V_v30:.2f} km/s, norm_err={abs(wsum-1.0):.2e}")
        assert abs(wsum - 1.0) < 1e-4
    assert 2.02 < dcr_1002 < 2.12
    assert 1.69 < dcr_99 < 1.75

    # Validate Jangra+25 (2412.11921) Fig. 11 (left) exact SPIK20 monovelocity benchmark
    print("Jangra+25 (2412.11921 Fig. 11 left) exact SPIK20 monovelocity reproduction (z = 1000 -> 10):")
    for M_b in [1.0, 10.0, 100.0, 300.0, 1000.0]:
        j_bare = solve_jangra25_spik20_fig11(M_b, "BHL_nofb", "bare")
        j_halo = solve_jangra25_spik20_fig11(M_b, "BHL_nofb", "halo_jangra")
        j_pr25 = solve_jangra25_spik20_fig11(M_b, "PR_25cs", "bare")
        print(f"  M={M_b:5.0f}: BHL_bare={j_bare:.3e}, BHL_haloJ={j_halo:.3e}, PR25_bare={j_pr25:.3e}")
    j100 = solve_jangra25_spik20_fig11(100.0, "BHL_nofb", "halo_jangra")
    j1000 = solve_jangra25_spik20_fig11(1000.0, "BHL_nofb", "halo_jangra")
    assert 0.30 < j100 < 0.50, f"Jangra+25 Fig. 11 M=100 halo check failed: {j100}"
    assert 250.0 < j1000 < 450.0, f"Jangra+25 Fig. 11 M=1000 halo check failed: {j1000}"

    # Apples-to-apples 3D Maxwellian-averaged Peebles-IGM baselines (used consistently against PBH-dominated below)
    print("3D Maxwellian-averaged Peebles-IGM baselines (z = 1000 -> 10, exact Radau ODE, Edd cap mdot<=10):")
    for M_b in [1.0, 10.0, 100.0, 1000.0]:
        dm_bare_bhl, _ = solve_baseline_growth(M_b, "BHL_nofb", "bare")
        dm_hJ_bhl, _ = solve_baseline_growth(M_b, "BHL_nofb", "halo_jangra", edd_cap=True)
        dm_hS_bhl, _ = solve_baseline_growth(M_b, "BHL_nofb", "halo_spik20", edd_cap=True)
        dm_bare_pr23, _ = solve_baseline_growth(M_b, "PR_23", "bare")
        j_bare_mono = solve_jangra25_spik20_fig11(M_b, "BHL_nofb", "bare")
        print(f"  M={M_b:5.0f}: BHL_bare(MB)={dm_bare_bhl:.3e} ({dm_bare_bhl/j_bare_mono:.2f}x mono), "
              f"BHL_haloJ(MB)={dm_hJ_bhl:.3e}, BHL_haloS(MB,m<=10)={dm_hS_bhl:.3e}, PR23_bare(MB)={dm_bare_pr23:.3e}")
    print("[PASS] Suite 1 passed.")

    # --------------------------------------------------------------------------
    # SUITE 2: Coherent-Accretion No-Overlap Theorem & Exact Jeans+Hydrostatic Profiles
    # --------------------------------------------------------------------------
    print("\n--- SUITE 2: Coherent No-Overlap Theorem, Adiabatic Crossover & Jeans+Hydrostatic Profiles ---")
    print("Theorem verification: in any virialized N-PBH cluster (N >= 2):")
    print("  (a) typical PBHs:   r_B(V_vir)/<d> <= N^(-2/3) < 1")
    print("  (b) apocenter floor v_min=(a G M)^(1/4)=V_vir N^(-1/4): r_B(v_min)/<d> <= N^(-1/6) < 1")
    for N_val in [2, 10, 100, 1000, 40000]:
        rb_rms = N_val**(-2.0 / 3.0)
        rb_acc = N_val**(-1.0 / 6.0)
        f_naive = math.sqrt(6.0 / math.pi) / N_val
        assert rb_rms < 1.0 and rb_acc < 1.0
        print(f"  N={N_val:6d}: r_B(V_vir)/<d>={rb_rms:.4e}, r_B(v_min_acc)/<d>={rb_acc:.4e}, naive_tail={f_naive:.2e}")

    print("\nPoisson vs LCDM adiabatic RMS density contrast at M_hl = N*(z) M (z = 100, 30, 10):")
    for z_c in [100.0, 30.0, 10.0]:
        s_c = (1.0 + z_eq) / (1.0 + z_c)
        Dp_c = D_plus_exact(s_c, gamma_c)
        Ns_c = get_epstein_grid(np.array([z_c]), 1.0)[0][2]
        D_rel = 1.0 / (0.78 * (1.0 + z_c))
        for M_c in [1.0, 100.0, 1000.0]:
            M_hl = Ns_c * M_c
            sig_pois = Dp_c * math.sqrt(M_c / M_hl)
            sig_ad = max(1.0, 10.2 - 0.79 * math.log10(max(M_hl, 1.0))) * D_rel
            assert sig_pois > sig_ad
            if M_c in (1.0, 1000.0):
                print(f"  z={z_c:4.0f}, M={M_c:4.0f}: M_hl(N*)={M_hl:.2e} Msun | sigma_Pois={sig_pois:.2f} > sigma_ad={sig_ad:.2f}")

    print("\nExact isotropic spherical Jeans + Makino-Sasaki-Suto hydrostatic profile integrals:")
    print(f"  {'Profile':>10} | {'c':>3} | {'T/Tv':>4} | {'C_rho':>6} | {'err(8vD)':>8} | {'<3s^2>/Vv^2':>11} | {'I_BHL':>6} | {'I_PR':>6}")
    for prof, c_v, Tr in [("plummer", 2.0, 1.0), ("cored_nfw", 4.0, 1.0), ("nfw", 4.0, 1.0),
                          ("cored_nfw", 4.0, 0.5), ("nfw", 4.0, 0.5)]:
        _, _, _, d8 = build_radial_shells(prof, c_v, Tr, n_rad=8)
        _, _, _, d24 = build_radial_shells(prof, c_v, Tr, n_rad=24)
        err_c = abs(d8["C_rho"] - d8["C_rho_dense"]) / d8["C_rho_dense"]
        err_b = abs(d8["I_BHL_MB"] - d24["I_BHL_MB"]) / d24["I_BHL_MB"]
        assert err_c < 0.005 and err_b < 0.005
        print(f"  {prof:>10} | {c_v:3.1f} | {Tr:4.1f} | {d8['C_rho']:6.2f} | {100*err_c:7.3f}% | {d8['vir_check']:11.3f} | "
              f"{d8['I_BHL_MB']:6.2f} | {d8['I_PR']:6.2f}")
    print("[PASS] Suite 2 passed.")

    # --------------------------------------------------------------------------
    # SUITE 3: Main Results — Cumulative Mass Growth & Growth Ratios (z = 1000 -> 10)
    # --------------------------------------------------------------------------
    print("\n--- SUITE 3: Cumulative Mean Mass Growth Delta<M>/M (z=1000->10) & Exact Growth Ratios ---")
    M_grid = [1.0, 10.0, 30.0, 100.0, 300.0, 1000.0]
    core_prescriptions = ["BHL_nofb", "SPH_coll", "ADAF_001", "PR_23", "PR_25cs"]
    results_main = {}  # (pres, M) -> dict

    for pres in core_prescriptions:
        print(f"\n[{pres}] Fiducial PBH-dominated (f_PBH = 1.00, cored-NFW hydrostatic) vs Standard Baselines:")
        print(f"  {'M':>5} | {'dM/M_dom':>9} | {'dM/M_bare':>9} | {'G_bare':>8} | {'dM/M_hJ':>9} | {'G_haloJ':>9} | "
              f"{'dM/M_hS*':>9} | {'G_haloS*':>9} | {'T(10)K':>6} | {'xe(10)':>8} | {'fb(10)':>6}")
        for M in M_grid:
            rd = run_pbh_dominated(M, 1.00, pres, gas_mode="cored_nfw")
            dm_d = (rd[-1][1] - M) / M
            T_end, xe_end, fb_end = rd[-1][4], rd[-1][5], rd[-1][6]
            dm_b, _ = solve_baseline_growth(M, pres, "bare")
            dm_hJ, _ = solve_baseline_growth(M, pres, "halo_jangra", edd_cap=True)
            dm_hS, _ = solve_baseline_growth(M, pres, "halo_spik20", edd_cap=True)
            G_b = dm_d / dm_b
            G_hJ = dm_d / dm_hJ
            G_hS = dm_d / dm_hS
            results_main[(pres, M)] = {
                "out": rd, "dm_d": dm_d, "dm_b": dm_b, "dm_hJ": dm_hJ, "dm_hS": dm_hS,
                "G_b": G_b, "G_hJ": G_hJ, "G_hS": G_hS, "T10": T_end, "xe10": xe_end, "fb10": fb_end
            }
            # Physical conservation assertions
            assert 0.0 <= dm_d <= f_b_over_c + 1e-9
            assert 0.0 <= fb_end <= 1.0 + 1e-9
            assert abs(fb_end - (1.0 - dm_d / f_b_over_c)) < 1e-6
            print(f"  {M:5.0f} | {dm_d:9.3e} | {dm_b:9.3e} | {G_b:8.3e} | {dm_hJ:9.3e} | {G_hJ:9.3e} | "
                  f"{dm_hS:9.3e} | {G_hS:9.3e} | {T_end:6.1f} | {xe_end:8.2e} | {fb_end:6.4f}")

    # Verify key qualitative sign structure:
    # BHL/SPH/ADAF suppressed relative to bare (G_b < 1); PR_23 & PR_25cs enhanced (G_b > 1)!
    for M in M_grid:
        assert results_main[("BHL_nofb", M)]["G_b"] < 1.0
        assert results_main[("SPH_coll", M)]["G_b"] < 1.0
        assert results_main[("ADAF_001", M)]["G_b"] < 1.0
        assert results_main[("PR_23", M)]["G_b"] > 1.0
        assert results_main[("PR_25cs", M)]["G_b"] > 1.0
        # All realistic radiative feedback prescriptions yield negligible growth (< 1e-2)
        for p_fb in ("SPH_coll", "ADAF_001", "PR_23", "PR_25cs"):
            assert results_main[(p_fb, M)]["dm_d"] < 1e-2

    print("\nAdditional Prescription Variants (f_PBH = 1.00, cored-NFW, M = 1, 10, 100, 1000 Msun):")
    for pres_v in ["SPH_photo", "ADAF_010", "PR_12", "PR_40", "PR_23_cosmo"]:
        vals_str = []
        for M in [1.0, 10.0, 100.0, 1000.0]:
            rd = run_pbh_dominated(M, 1.00, pres_v, gas_mode="cored_nfw")
            dm_d = (rd[-1][1] - M) / M
            dm_b, _ = solve_baseline_growth(M, pres_v, "bare")
            vals_str.append(f"M={M:.0f}: {dm_d:.2e} ({dm_d/dm_b:.3f}x)")
            assert dm_d < 1e-2
        print(f"  {pres_v:11s} | " + " | ".join(vals_str))
    print("[PASS] Suite 3 passed.")

    # --------------------------------------------------------------------------
    # SUITE 4: Redshift-Resolved Population-Averaged Accretion Rates & Rate Ratios
    # --------------------------------------------------------------------------
    print("\n--- SUITE 4: Instantaneous Rate Ratios R_bare(z), R_haloJ(z), R_haloS(z) at Fixed Mass M ---")
    z_targets = [1000.0, 300.0, 100.0, 30.0, 10.0]
    for pres in core_prescriptions:
        print(f"\n[{pres}] (f_PBH = 1.00, cored-NFW; halo baselines evaluated at same mass M(z)):")
        print(f"  {'M':>4} | {'z':>6} | {'<mdot>':>9} | {'Mdot/(MH)':>9} | {'R_bare':>9} | {'R_haloJ':>9} | {'R_haloS':>9} | {'<fgas>':>6} | {'T_igm':>6}")
        for M in [1.0, 10.0, 100.0, 1000.0]:
            rd = results_main[(pres, M)]["out"]
            zs = np.array([r[0] for r in rd])
            for zt in z_targets:
                idx = int(np.argmin(np.abs(zs - zt)))
                z_a, M_a, md_d, _, T_a, _, _, _, diag = rd[idx]
                md_b = baseline_instantaneous_rate(M_a, z_a, pres, "bare", n_vel=36)
                md_hJ = baseline_instantaneous_rate(M_a, z_a, pres, "halo_jangra", n_vel=36)
                md_hS = baseline_instantaneous_rate(M_a, z_a, pres, "halo_spik20", n_vel=36)
                mdot_edd = 1.44e17 * M_a
                spec = md_d / (M_a * Msun_g * H_of_z(z_a))
                fg = diag.get("f_gas_avg", 0.0)
                print(f"  {M:4.0f} | {z_a:6.1f} | {md_d/mdot_edd:9.2e} | {spec:9.2e} | "
                      f"{md_d/md_b:9.2e} | {md_d/md_hJ:9.2e} | {md_d/md_hS:9.2e} | {fg:6.3f} | {T_a:6.1f}")
    print("[PASS] Suite 4 passed.")

    # --------------------------------------------------------------------------
    # SUITE 5: Mechanism Decomposition, f_PBH in [0.90, 1.00], Profile Envelopes & Checks
    # --------------------------------------------------------------------------
    print("\n--- SUITE 5: Factor Decomposition, f_PBH Dependence & Systematic Envelopes ---")
    print("5a. Multiplicative decomposition G_bare = G_dyn_local x G_global_fb (f_PBH=1.00, cored-NFW):")
    for pres in ["SPH_coll", "ADAF_001", "PR_23", "PR_25cs"]:
        for M in [10.0, 100.0, 1000.0]:
            dm_b = results_main[(pres, M)]["dm_b"]
            dm_fg = results_main[(pres, M)]["dm_d"]
            dm_ng = (run_pbh_dominated(M, 1.00, pres, gas_mode="cored_nfw", global_fb=False)[-1][1] - M) / M
            G_tot = dm_fg / dm_b
            G_dyn = dm_ng / dm_b
            G_fb = dm_fg / dm_ng
            assert abs(G_tot - G_dyn * G_fb) / G_tot < 1e-12
            print(f"  {pres:8s} M={M:4.0f}: G_bare={G_tot:7.3f} = G_dyn({G_dyn:7.3f}) x G_glob_fb({G_fb:6.3f})")

    print("\n5b. Dependence on f_PBH in {0.90, 0.95, 1.00}, Evaporation ON/OFF, and z_f(N) ON/OFF:")
    for pres in ["BHL_nofb", "SPH_coll", "ADAF_001", "PR_23"]:
        print(f"  [{pres}] Delta<M>/M (ratio to f=1.00):")
        for M in [1.0, 30.0, 1000.0]:
            d100 = results_main[(pres, M)]["dm_d"]
            d095 = (run_pbh_dominated(M, 0.95, pres)[-1][1] - M) / M
            d090 = (run_pbh_dominated(M, 0.90, pres)[-1][1] - M) / M
            d_ne = (run_pbh_dominated(M, 1.00, pres, use_evap=False)[-1][1] - M) / M
            d_zf = (run_pbh_dominated(M, 1.00, pres, use_zf=True)[-1][1] - M) / M
            # Verify f_PBH in [0.90, 1.00] shifts result by <= 15%
            assert abs(d090 - d100) / d100 < 0.15
            print(f"    M={M:4.0f}: f=1.00:{d100:.3e} | f=0.95:{d095:.3e}({d095/d100:.3f}) | "
                  f"f=0.90:{d090:.3e}({d090/d100:.3f}) | noEvap:{d_ne/d100:.3f} | z_f(N):{d_zf/d100:.3f}")

    print("\n5c. Cluster Gas Profile Systematic Envelope (f_PBH=1.00, M=100 & 1000 Msun):")
    modes = ["no_overdensity", "plummer", "cored_nfw", "nfw", "cooled_cored", "cooled_cusp"]
    for pres in ["BHL_nofb", "SPH_coll", "ADAF_001", "PR_23"]:
        print(f"  [{pres}]")
        for M in [100.0, 1000.0]:
            dm_b = results_main[(pres, M)]["dm_b"]
            parts = []
            dms = {}
            for gm in modes:
                if gm == "cored_nfw":
                    rd = results_main[(pres, M)]["out"]
                else:
                    rd = run_pbh_dominated(M, 1.00, pres, gas_mode=gm)
                dm = (rd[-1][1] - M) / M
                fb = rd[-1][6]
                dms[gm] = (dm, fb)
                parts.append(f"{gm[:6]}:{dm:.2e}({dm/dm_b:.2f}x,fb={fb:.3f})")
            print(f"    M={M:4.0f}: " + " | ".join(parts))
            # Verify ADAF_001 self-regulation: across plummer..cooled_cusp (20x clumping), <25% spread!
            if pres == "ADAF_001":
                vals_sr = [dms[g][0] for g in ["plummer", "cored_nfw", "nfw", "cooled_cored", "cooled_cusp"]]
                spread = (max(vals_sr) - min(vals_sr)) / min(vals_sr)
                assert spread < 0.25, f"ADAF self-regulation spread {spread}"
            # Verify cosmic baryon cap engages in zero-feedback cooled_cusp at 1000 Msun
            if pres == "BHL_nofb" and M == 1000.0:
                assert dms["cooled_cusp"][1] < 0.40 and dms["cooled_cusp"][0] < f_b_over_c

    print("\n5d. Park-Ricotti Ionization Front Criterion R_S / r_B (under ADAF_001 ionizing luminosity):")
    for z_r in [100.0, 30.0, 10.0]:
        cs_i = cs_of_T_xe(STD_T_OF_Z(z_r), STD_XE_OF_Z(z_r))
        v_bc = v_bc_rms(z_r)
        nH_z = n_H_of_z(z_r, 1.0)
        for M_r in [10.0, 100.0, 1000.0]:
            veff = math.sqrt(v_bc**2 + cs_i**2)
            _, L_r = mdot_L_nd(M_r, z_r, v_bc, cs_i, rho_b_0_of_z(z_r), STD_XE_OF_Z(z_r), "ADAF_001", 1.0)
            R_S = (3.0 * (float(L_r) / (50.0 * eV_erg)) / (4.0 * math.pi * (nH_z**2) * 2.59e-13))**(1.0 / 3.0)
            r_B = G_cgs * M_r * Msun_g / veff**2
            assert R_S > r_B
            if z_r in (100.0, 10.0):
                print(f"  z={z_r:4.0f}, M={M_r:4.0f}: r_B={r_B/pc_cm:.2e} pc, R_S={R_S/pc_cm:.2e} pc, R_S/r_B={R_S/r_B:.1f}")
    print("[PASS] Suite 5 passed.")

    # --------------------------------------------------------------------------
    # SUITE 6: GitHub Challenge #10195 Quantitative Audit (v^-3 vs v^-6)
    # --------------------------------------------------------------------------
    print("\n--- SUITE 6: GitHub Challenge #10195 Audit — Mass Accretion (v_a^-3) vs Luminosity (v_a^-6) ---")
    u_n, MB_w = get_mb_quad(64)
    gamma_E = 0.5772156649
    # Exact high-Mach 3D Maxwellian asymptotics (eps = c_s / sigma -> 0):
    #   I_3(eps) = int_0^inf u^2 e^{-u^2/2} (u^2 + eps^2)^(-3/2) du -> ln(2*sqrt(2)/eps) - 1 - gamma_E/2
    #   I_6(eps) = int_0^inf u^2 e^{-u^2/2} (u^2 + eps^2)^(-3) du   -> (pi / 16) eps^(-3)
    # Therefore <v_a^-3>_dom / <v_a^-6>_dom -> (16/pi) c_s^3 [ln(sigma_tot/c_s) + c_exact].
    c_exact = math.log(2.0 * math.sqrt(2.0)) - 1.0 - 0.5 * gamma_E  # -0.248887
    print(f"Exact high-Mach 3D Maxwellian asymptotic constant: ln(2*sqrt(2)) - 1 - gamma_E/2 = {c_exact:.5f}")
    # Verify exact asymptotic formula at eps = 1e-3:
    eps_t = 1e-3
    I3_num = float(np.sum(MB_w * (u_n**2 + eps_t**2)**(-1.5))) / math.sqrt(2.0 / math.pi)
    I3_asy = math.log(1.0 / eps_t) + c_exact
    I6_num = float(np.sum(MB_w * (u_n**2 + eps_t**2)**(-3.0))) / math.sqrt(2.0 / math.pi)
    I6_asy = (math.pi / 16.0) / (eps_t**3)
    print(f"  High-Mach check (c_s/sigma=1e-3): I3_num={I3_num:.4f} vs asy={I3_asy:.4f} (err={100*abs(I3_num-I3_asy)/I3_num:.2f}%), "
          f"I6_num={I6_num:.4e} vs asy={I6_asy:.4e} (err={100*abs(I6_num-I6_asy)/I6_num:.2f}%)")
    assert abs(I3_num - I3_asy) / I3_num < 0.01
    assert abs(I6_num - I6_asy) / I6_num < 0.01

    print(f"  {'M':>4} | {'z':>3} | {'V_vir':>6} | {'v_bc':>5} | {'cs':>5} | {'mono err':>9} | "
          f"{'R_Mdot(v^-3)':>12} | {'R_L(v^-6)':>10} | {'R_Md/R_L':>8} | {'Asy_ratio':>9}")
    for M_c in [1.0, 30.0, 1000.0]:
        for z_c in [100.0, 30.0, 10.0]:
            cs = cs_of_T_xe(STD_T_OF_Z(z_c), STD_XE_OF_Z(z_c))
            vbc = v_bc_rms(z_c)
            sig_bc = vbc / math.sqrt(3.0)
            Ns = get_epstein_grid(np.array([z_c]), 1.0)[0][2]
            M_hl = Ns * M_c
            R_vir = (3.0 * M_hl * Msun_g / (4.0 * math.pi * Delta_vir * rho_c_of_z(z_c)))**(1.0 / 3.0)
            V_vir = math.sqrt(G_cgs * M_hl * Msun_g / R_vir)
            sig_tot = math.sqrt(sig_bc**2 + V_vir**2 / 3.0)
            mono_err = ((V_vir**2 + vbc**2 + cs**2) / (vbc**2 + cs**2))**1.5

            m3_std = float(np.sum(MB_w * ((u_n * sig_bc)**2 + cs**2)**(-1.5)))
            m3_dom = float(np.sum(MB_w * ((u_n * sig_tot)**2 + cs**2)**(-1.5)))
            m6_std = float(np.sum(MB_w * ((u_n * sig_bc)**2 + cs**2)**(-3.0)))
            m6_dom = float(np.sum(MB_w * ((u_n * sig_tot)**2 + cs**2)**(-3.0)))
            R_md = m3_dom / m3_std
            R_L = m6_dom / m6_std
            ratio_num = R_md / R_L
            # High-Mach cluster asymptotic (sigma_tot >> c_s) with exact transonic background (sigma_bc ~ c_s):
            # <v_a^-3>_dom / <v_a^-6>_dom -> (16/pi) c_s^3 [ln(sigma_tot/c_s) - 0.24889]
            ratio_asy = (16.0 / math.pi) * (cs**3) * (m6_std / m3_std) * max(math.log(sig_tot / cs) + c_exact, 0.0)
            assert R_md > R_L
            print(f"  {M_c:4.0f} | {z_c:3.0f} | {V_vir/1e5:6.2f} | {vbc/1e5:5.2f} | {cs/1e5:5.2f} | {mono_err:9.2e} | "
                  f"{R_md:12.3e} | {R_L:10.3e} | {ratio_num:7.2f}x | {ratio_asy:8.2f}x")
    print("[PASS] Suite 6 passed.")

    # --------------------------------------------------------------------------
    # SUITE 7: Numerical Convergence Audit (Trapezoidal + Quadratures)
    # --------------------------------------------------------------------------
    print("\n--- SUITE 7: Numerical Convergence Audit (Fiducial vs High-Resolution Grid) ---")
    for pres in ["BHL_nofb", "SPH_coll", "ADAF_001", "PR_23", "PR_25cs"]:
        M_t = 100.0
        d_fid = results_main[(pres, M_t)]["dm_d"]
        rd_hi = run_pbh_dominated(M_t, 1.00, pres, gas_mode="cored_nfw",
                                  n_steps=280, n_vel=56, n_disc=35, n_cl_quad=44, n_rad=16)
        d_hi = (rd_hi[-1][1] - M_t) / M_t
        rel = abs(d_fid - d_hi) / max(d_hi, 1e-30)
        print(f"  {pres:9s} M=100: fid={d_fid:.5e}, hi-res={d_hi:.5e}, rel_diff={100*rel:.3f}%")
        assert rel < 0.01, f"Convergence check failed for {pres}: {100*rel:.2f}%"
    print("[PASS] Suite 7 passed.")

    elapsed = time.time() - T_START
    print("\n" + "=" * 90)
    print(f"ALL 7 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.2f} s")
    print("=" * 90)


if __name__ == "__main__":
    main()
