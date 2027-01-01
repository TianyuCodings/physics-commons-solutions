#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-004942 (Revision 1):
  "Post-recombination gas accretion when primordial black holes dominate dark matter"

Computes and verifies 8 comprehensive suites:
  Suite 1: Planck 2018 cosmology, standard LCDM Peebles IGM history, Inman & Ali-Haimoud (2019)
           spherical collapse delta_cr(z) & Epstein HMF, and EXACT published literature benchmarks
           with matched inputs:
             (1A) Jangra et al. (2025, 2412.11921) Figs. 5 & 11 (left & right) — chosen primary
                  full-particle-DM-halo reference prescription (uncapped, exact Footnote 2 lambda(M+M_h)),
                  plus step-by-step bridge mono_spik20 -> mono_peebles -> MB_peebles;
             (1B) Agius et al. (2024, 2403.18895) Fig. 3 (Serpico+20 instantaneous BHL/PR halo boost);
             (1C) Inman & Ali-Haimoud (2019, 1907.08129) Table I N-body virial halo masses.
  Suite 2: Analytic coherent-accretion no-overlap theorem (r_B/<d> <= N^-2/3 and apocenter <= N^-1/6),
           Poisson vs adiabatic LCDM variance dominance, cluster cooling & Jeans/entropy-floor regimes
           (T_vir, M_J,th, M_J,bc, t_cool/t_H for Compton/H2/Ly-alpha, Henon post-collapse threshold
           N_cc ~ 5.5 N_evap, adiabatic compression floor Delta_ad), and isotropic spherical Jeans +
           Makino-Sasaki-Suto hydrostatic radial profile integrals.
  Suite 3: Main results (Table 1) — cumulative mean mass growth Delta<M>/M (z = 1000 -> 10),
           ratios to bare isolated PBHs (fiducial AND full cluster-density range [G_min, G_max]),
           and ratios to the single chosen, benchmark-validated, uncapped full-halo reference
           (Jangra+25 2412.11921) across M in [1, 1000] Msun, f_PBH in [0.90, 1.00], and 5 core
           prescriptions + 5 intermediate variants.
  Suite 4: Redshift-resolved population-averaged accretion rates <Mdot(z)> and instantaneous rate
           ratios R_bare(z) (fiducial AND cluster-density range across no_overdensity, cored_nfw,
           zf_henon, zf_frozen, cooled_cusp_phys, cooled_cusp_H2) and R_halo,ref(z) at
           z in {1000, 300, 100, 30, 10} (Table 2).
  Suite 5: Request #1 full cluster-density & cooling matrix across all M in [1, 1000] Msun and all
           5 core prescriptions, multiplicative factor decomposition (G_bare = G_dyn x G_fb),
           f_PBH in {0.90, 0.95, 1.00} & evaporation sensitivity, and R_S / r_B check (Table 3).
  Suite 6: Request #2 dedicated halo-prescription gap diagnosis & sensitivity audit (Table 4) —
           proving the exact (z, M)-invariant normalization ratio C_h,S / C_h,J = 2.593 (C^8 = 2,045x),
           decomposing the earlier ~5,800x (BHL 10 Msun) and >12,000x (SPH 300 Msun) gaps into linear
           rate ratio x hyperbolic runaway x artificial Eddington-cap saturation, and comparing all
           4 literature halo prescriptions (Jangra+25, N-body-calibrated SPIK20 0.6x, SPIK20, ROM08 Euler).
  Suite 7: Explicit quantitative audit of GitHub Challenge #10195 (v_a^-3 mass accretion vs v_a^-6
           luminosity in 1907.06533, both monovelocity and 3D Maxwellian-averaged with exact asymptotics).
  Suite 8: Numerical convergence audit (trapezoidal time-stepping, radial/velocity/cluster quadratures).

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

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
    zp1_2 = zp1 * zp1
    return H0_s * math.sqrt(Omega_r * zp1_2 * zp1_2 + Omega_m * zp1_2 * zp1 + Omega_L)

def t_of_z(z):
    rho_eq = 2.0 * Omega_m * rho_c0 * (1.0 + z_eq)**3
    s = (1.0 + z_eq) / (1.0 + z)
    return np.sqrt(3.0 / (4.0 * np.pi * G_cgs * rho_eq)) * (
        (2.0 / 3.0) * (s - 2.0) * np.sqrt(s + 1.0) + 4.0 / 3.0
    )

T_EQ_PLANCK = float(t_of_z(z_eq))
RHO_EQ_PLANCK = 2.0 * Omega_m * rho_c0 * (1.0 + z_eq)**3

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
def get_shells(profile_key, n_rad=8):
    key = (profile_key, n_rad)
    if key not in _SHELL_CACHE:
        cfg = {
            "no_overdensity": ("uniform", 4.0, 1.0, 1),
            "plummer":        ("plummer", 2.0, 1.0, n_rad),
            "cored_nfw":      ("cored_nfw", 4.0, 1.0, n_rad),
            "nfw":            ("nfw", 4.0, 1.0, n_rad),
            "cooled_cored":   ("cored_nfw", 4.0, 0.5, n_rad),
            "cooled_cusp":    ("nfw", 4.0, 0.5, n_rad),
        }[profile_key]
        _SHELL_CACHE[key] = build_radial_shells(*cfg)[:3]
    return _SHELL_CACHE[key]

# ==============================================================================
# Accretion & Luminosity Kernels (0706.0864, 0709.0524, 1612.05644, 1707.04206,
#                                 2002.10771, 2403.18895, 2412.11921)
# ==============================================================================
def lambda_rom07_nd(M_Msun, z, veff, xe):
    inv_v574 = 5.74e5 / veff
    zp1_1000 = (1.0 + z) / 1000.0
    beta_hat = (M_Msun * 1.0e-4) * (zp1_1000 * math.sqrt(zp1_1000)) * (inv_v574 * inv_v574 * inv_v574) * (
        0.257 + 1.45 * (xe * 100.0) * (zp1_1000 * zp1_1000 * math.sqrt(zp1_1000))
    )
    sb = np.sqrt(beta_hat)
    b075 = sb * np.sqrt(sb)
    x_cr = 1.0 / (1.0 + np.sqrt(1.0 + beta_hat))
    return np.exp(4.5 / (3.0 + b075)) * (x_cr * x_cr)

_LAM_AD = 0.25 * (3.0 / 5.0)**1.5
_LAM_ISO = 0.25 * math.exp(1.5)

def ak17_nd(M_Msun, z, v_arr, cs_arr, xe, mode="collisional", need_eps=True):
    """
    Exact Ali-Haimoud & Kamionkowski (2017, 1612.05644) spherical Compton drag/cooling kernel:
    - Uses AK17 isothermal sound speed v_B0 = sqrt(P/rho) = sqrt(3/5) c_{s,ad} and velocity substitution
      v_eff_AK = sqrt(v^2 + v_B0^2) (Sec. II.E), keeping lambda_AK <= lambda_iso = 1.1204 strictly (Fig. 4).
    - Uses AK17 Eq. (eq:chi) chi = (2/(1+xe))^12 => chi^(-2/3) = ((1+xe)/2)^8 in Y_S (matching AK17
      text Y_S ~ 0.7 and Fig. 9 epsilon/mdot ~ 8.1e-6 collisional, 1.53e-3 photoionization).
    """
    M_g = M_Msun * Msun_g
    v_B = np.sqrt(v_arr**2 + 0.6 * cs_arr**2)
    t_B = (G_cgs * M_g) / (v_B * v_B * v_B)
    T_cmb = T_cmb0 * (1.0 + z)
    rho_cmb = a_rad * (T_cmb * T_cmb * T_cmb * T_cmb)
    beta = ((4.0 / 3.0) * xe * sigma_T * rho_cmb / (m_p * c_cgs) + H_of_z(z)) * t_B
    gam_cool = ((8.0 * sigma_T * rho_cmb) / (3.0 * m_e * c_cgs)) * (xe / (1.0 + xe)) * t_B
    g2 = gam_cool * gam_cool
    lam_gam = _LAM_AD + (_LAM_ISO - _LAM_AD) * (g2 / (88.0 + g2))**0.22
    sb = np.sqrt(beta)
    b075 = sb * np.sqrt(sb)
    denom_b = np.sqrt(1.0 + beta) + 1.0
    lam_beta = np.exp(4.5 / (3.0 + b075)) / (denom_b * denom_b)
    lam_ak = lam_gam * lam_beta / _LAM_ISO

    if not need_eps:
        return lam_ak, v_B, None

    tau_T = 1.5 / (5.0 + np.cbrt(g2))
    chi_ion_m23 = ((0.5 * (1.0 + xe))**8) if mode == "collisional" else 1.0
    Y_S = (chi_ion_m23 * (2.0 / (1.0 + xe)) * (0.25 * tau_T)
           * np.cbrt(np.maximum(1.0 - 2.5 * tau_T, 1e-6)) * (m_p / m_e))
    X_S = Y_S / np.cbrt(1.0 + Y_S * (1.0 / 0.27))
    X_safe = np.maximum(X_S, 1e-12)
    sX = np.sqrt(X_safe)
    J_X = np.where(
        X_S < 1.0,
        (4.0 / math.pi) * math.sqrt(2.0 / math.pi) / sX * (1.0 + 5.5 * X_safe * np.sqrt(sX)),
        (27.0 / (2.0 * math.pi)) * (np.log(2.0 * X_safe * math.exp(-0.57721566) + 0.08) + 4.0 / 3.0)
    )
    eps_ov_m = alpha_fs * (X_S * (m_e / m_p)) * J_X
    return lam_ak, v_B, eps_ov_m

def eps_adaf_nd(mdot):
    """Xie & Yuan (2012) ADAF radiative efficiency for delta_e = 0.1 (Poulin+17, 1707.04206)."""
    x = 0.1 * mdot
    if np.ndim(x) == 0:
        xv = max(float(x), 1e-30)
        if xv < 9.4e-5:
            return min(0.12 * (xv / 0.01)**0.59, 0.10)
        elif xv < 5.0e-3:
            return min(0.026 * (xv / 0.01)**0.27, 0.10)
        elif xv < 6.6e-3:
            return min(0.50 * (xv / 0.01)**4.53, 0.10)
        return 0.10
    if float(np.max(x)) < 9.4e-5:
        return np.minimum(0.12 * (np.maximum(x, 1e-30) * 100.0)**0.59, 0.10)
    x_safe = np.maximum(x, 1e-30) * 100.0
    eps = np.empty_like(x_safe)
    m1 = x < 9.4e-5
    m2 = (~m1) & (x < 5.0e-3)
    m3 = (~m1) & (~m2) & (x < 6.6e-3)
    m4 = ~(m1 | m2 | m3)
    if np.any(m1):
        eps[m1] = 0.12 * x_safe[m1]**0.59
    if np.any(m2):
        eps[m2] = 0.026 * x_safe[m2]**0.27
    if np.any(m3):
        eps[m3] = 0.50 * x_safe[m3]**4.53
    if np.any(m4):
        eps[m4] = 0.10
    return np.minimum(eps, 0.10)

def mdot_L_nd(M_Msun, z, v_arr, cs_arr, rho_arr, xe_arr, prescription, M_eff_boost=1.0, M_lam_override=None):
    M_g = M_Msun * Msun_g
    Mdot_Edd = 1.44e17 * M_Msun
    L_Edd = 1.26e38 * M_Msun
    veff = np.sqrt(v_arr**2 + cs_arr**2)
    M_lam = (M_Msun * np.sqrt(M_eff_boost)) if M_lam_override is None else M_lam_override

    if prescription == "BHL_nofb":
        lam = lambda_rom07_nd(M_lam, z, veff, xe_arr)
        Mdot = 4.0 * math.pi * lam * rho_arr * (G_cgs * M_g)**2 * M_eff_boost / (veff * veff * veff)
        L = np.zeros_like(Mdot)
    elif prescription in ("SPH_coll", "SPH_photo"):
        mode = "collisional" if prescription == "SPH_coll" else "photo"
        lam, v_B, eps_ov_m = ak17_nd(M_lam, z, v_arr, cs_arr, xe_arr, mode=mode, need_eps=True)
        Mdot = 4.0 * math.pi * lam * rho_arr * (G_cgs * M_g)**2 * M_eff_boost / (v_B * v_B * v_B)
        mdot = Mdot / Mdot_Edd
        eps = np.minimum(eps_ov_m * mdot, 0.10)
        L = np.minimum(eps * Mdot * c_cgs**2, L_Edd)
    elif prescription in ("ADAF_001", "ADAF_010"):
        lam_d = 0.01 if prescription == "ADAF_001" else 0.10
        lam_ak, v_B, _ = ak17_nd(M_lam, z, v_arr, cs_arr, xe_arr, mode="photo", need_eps=False)
        Mdot_disk = 4.0 * math.pi * lam_d * rho_arr * (G_cgs * M_g)**2 * M_eff_boost / (veff * veff * veff)
        Mdot_ak = 4.0 * math.pi * lam_ak * rho_arr * (G_cgs * M_g)**2 * M_eff_boost / (v_B * v_B * v_B)
        Mdot = np.minimum(Mdot_disk, Mdot_ak)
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
            lam_in = lambda_rom07_nd(M_lam, z, veff_in, 1.0) / (0.25 * np.exp(1.5))
        else:
            lam_in = 1.0
        Mdot = 4.0 * math.pi * lam_in * rho_in * (G_cgs * M_g)**2 * M_eff_boost / (veff_in * veff_in * veff_in)
        mdot = Mdot / Mdot_Edd
        eps = eps_adaf_nd(mdot)
        L = np.minimum(eps * Mdot * c_cgs**2, L_Edd)
    else:
        raise ValueError(prescription)
    return Mdot, L

def rBeff_over_rB0_vec(M_Msun, Mh_Msun, r_ta_cm, v_eff_arr, alpha=2.25):
    """
    Vectorized exact solver for generalized Bondi radius in PBH + r^-alpha DM halo
    (SPIK20 2002.10771 Eq. 21; Jangra+25 2412.11921 Eqs. 3.19-3.22):
      a0 / x + (ah / (1-p)) * (x^(p-1) - p) = 1,  x = r_{B,eff} / r_ta in (0, 1].
    Solves in log(x) via safeguarded Newton-Raphson to <1e-12 accuracy.
    """
    v_arr = np.atleast_1d(np.asarray(v_eff_arr, dtype=float))
    if Mh_Msun <= 0.0 or r_ta_cm <= 0.0:
        out = np.ones_like(v_arr)
        return float(out[0]) if np.ndim(v_eff_arr) == 0 else out
    p = 3.0 - alpha  # 0.75
    a0 = (G_cgs * M_Msun * Msun_g) / (v_arr**2 * r_ta_cm)
    ah = (G_cgs * Mh_Msun * Msun_g) / (v_arr**2 * r_ta_cm)
    sat = (a0 + ah) >= 1.0
    ratio = np.empty_like(v_arr)
    ratio[sat] = (a0[sat] + ah[sat]) / a0[sat]

    if np.any(~sat):
        a0m = a0[~sat]
        ahm = ah[~sat]
        # f(u) = a0 * e^-u + c1 * e^((p-1)*u) - c2 = 0 on [log(a0), 0]
        # Strictly decreasing (f' < 0) and strictly convex (f'' > 0), with f(u_0) > 0 > f(0),
        # so Newton's method converges monotonically from below without overshooting!
        x_halo = ((1.0 - p) / np.maximum(ahm, 1e-40) + p)**(1.0 / (p - 1.0))
        u_lo = np.log(np.maximum(a0m, 1e-300))
        u_hi = np.zeros_like(u_lo)
        u = np.clip(np.log(np.maximum(a0m, x_halo)), u_lo, u_hi)
        c1 = ahm / (1.0 - p)
        c2 = 1.0 + p * c1
        done = np.zeros(len(a0m), dtype=bool)
        for _ in range(24):
            e1 = np.exp(-u)
            e2 = np.exp((p - 1.0) * u)
            f = a0m * e1 + c1 * e2 - c2
            done |= (np.abs(f) <= 1e-13 * c2)
            if np.all(done):
                break
            df = -a0m * e1 + (p - 1.0) * c1 * e2
            u_lo = np.where((~done) & (f > 0.0), np.maximum(u_lo, u), u_lo)
            u_hi = np.where((~done) & (f < 0.0), np.minimum(u_hi, u), u_hi)
            step = f / df
            u_new = u - step
            done |= (np.abs(step) <= 1e-14)
            bad = (~done) & ((u_new < u_lo) | (u_new > u_hi) | ~np.isfinite(u_new))
            u = np.where(done, u, np.where(bad, 0.5 * (u_lo + u_hi), u_new))
        ratio[~sat] = np.exp(u) / a0m
    return float(ratio[0]) if np.ndim(v_eff_arr) == 0 else ratio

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
    K_Lya = (lam_Lya * lam_Lya * lam_Lya) / (8.0 * math.pi * H_of_z(z))
    T_cmb = T_cmb0 * (1.0 + z)
    x_th = 2.0 * math.pi * m_e * k_B * T_cmb / (h_Pl * h_Pl)
    beta_B = alpha_B_caseB(T_cmb) * (x_th * math.sqrt(x_th)) * math.exp(-3.4 * eV_erg / (k_B * T_cmb))
    fac = K_Lya * nH * max(1.0 - xe, 0.0)
    return (1.0 + fac * Lam_2s) / (1.0 + fac * (Lam_2s + beta_B))

def build_std_igm_interpolator():
    """Precomputes unheated LCDM T_gas(z), x_e(z) from z=1000 to z=7."""
    n_g = 640
    lnzp1 = np.linspace(np.log(1001.0), np.log(8.0), n_g)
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
# Standard Baselines: Bare + 4 Published Particle-Halo Prescriptions
# Primary reference: halo_ref = Jangra+25 (2412.11921, exact Footnote 2 lambda(M+Mh), uncapped)
# ==============================================================================
def jangra25_halo_params(M_Msun, z, Om=Omega_m, rhoc0=rho_c0, zeq=z_eq, gam=gamma_c):
    """Exact Jangra et al. (2025, 2412.11921) Eqs. (3.12)-(3.15)."""
    rho_eq = 2.0 * Om * rhoc0 * (1.0 + zeq)**3
    pref_t = math.sqrt(3.0 / (4.0 * math.pi * G_cgs * rho_eq))
    s_eq = 1.0
    t_eq = pref_t * ((2.0 / 3.0) * (s_eq - 2.0) * math.sqrt(s_eq + 1.0) + 4.0 / 3.0)
    s_z = (1.0 + zeq) / (1.0 + z)
    t_z = pref_t * ((2.0 / 3.0) * (s_z - 2.0) * math.sqrt(s_z + 1.0) + 4.0 / 3.0)
    M_g = M_Msun * Msun_g
    r_ta = (2.0 * G_cgs * M_g * t_z**2)**(1.0 / 3.0)
    rho_bar = gam * (rho_eq / 2.0) * (2.0 * G_cgs * M_g * t_eq**2)**0.75 * r_ta**(-2.25)
    Mh = (4.0 * math.pi * rho_bar / 0.75) * r_ta**3 / Msun_g
    return Mh, r_ta

def baseline_instantaneous_rate(M_Msun, z, prescription, scenario="bare", n_vel=36,
                                vel_mode="MB_peebles", edd_cap=False):
    """
    Computes population-averaged accretion rate for isolated bare PBHs or full-particle-DM-halo PBHs.
    Scenarios:
      - 'bare': isolated naked PBH
      - 'halo_ref': Jangra et al. (2025, 2412.11921) Eqs. 3.10-3.19 + Footnote 2 lambda(M+Mh) [PRIMARY REF]
      - 'halo_spik20': Serpico+20 (2002.10771) / Agius+24 (2403.18895), M_h = 3 M (1000/(1+z)), r_ta = 58 pc M_h^(1/3)/(1+z)
      - 'halo_spik20_06': N-body-calibrated Serpico+20 Sec. III.B (0.6 * M_h = 1.8 M (1000/(1+z)))
      - 'halo_rom08': Ricotti (2007, 0706.0864) / ROM08 (0709.0524) / De Luca+20 (2003.12589) exact Euler lambda^(h)
    """
    if vel_mode == "MB_peebles":
        u_n, w_v = get_mb_quad(n_vel)
        T_z = STD_T_OF_Z(z); xe_z = STD_XE_OF_Z(z)
        cs_z = cs_of_T_xe(T_z, xe_z)
        v_arr = u_n * (v_bc_rms(z) / math.sqrt(3.0))
        rhob = rho_b_0_of_z(z)
    elif vel_mode == "mono_peebles":
        T_z = STD_T_OF_Z(z); xe_z = STD_XE_OF_Z(z)
        cs_z = cs_of_T_xe(T_z, xe_z)
        v_arr = np.array([v_bc_rms(z)]); w_v = np.array([1.0])
        rhob = rho_b_0_of_z(z)
    elif vel_mode == "mono_spik20":
        cs_z = 6.0e5 * math.sqrt((1.0 + z) / 1000.0)
        v_arr = np.array([v_bc_rms(z)]); w_v = np.array([1.0])
        rhob = 200.0 * m_H * ((1.0 + z) / 1000.0)**3
        xe_z = 1e-3
    else:
        raise ValueError(vel_mode)

    veff_v = np.sqrt(v_arr**2 + cs_z**2)

    if scenario == "bare":
        Md_v, _ = mdot_L_nd(M_Msun, z, v_arr, cs_z, rhob, xe_z, prescription, 1.0)
    elif scenario == "halo_ref":
        Mh, r_ta = jangra25_halo_params(M_Msun, z)
        if prescription.startswith("PR_"):
            cs_in_c = (23.0e5 if "23" in prescription else
                       12.0e5 if "12" in prescription else
                       40.0e5 if "40" in prescription else 25.0 * cs_z)
            veff_c = math.sqrt(2.0) * max(cs_in_c, cs_z)
            boost = rBeff_over_rB0_vec(M_Msun, Mh, r_ta, veff_c)**2
        else:
            boost = rBeff_over_rB0_vec(M_Msun, Mh, r_ta, veff_v)**2
        # Exact Footnote 2 of Jangra+25 (2412.11921): evaluate lambda at point mass (M + Mh)
        Md_v, _ = mdot_L_nd(M_Msun, z, v_arr, cs_z, rhob, xe_z, prescription, boost,
                            M_lam_override=(M_Msun + Mh))
    elif scenario in ("halo_spik20", "halo_spik20_06"):
        phi_i = 3.0 if scenario == "halo_spik20" else 1.8
        Mh = phi_i * M_Msun * (1000.0 / (1.0 + z))
        r_ta = 58.0 * pc_cm / (1.0 + z) * (Mh**(1.0 / 3.0))
        if prescription.startswith("PR_"):
            cs_in_c = (23.0e5 if "23" in prescription else
                       12.0e5 if "12" in prescription else
                       40.0e5 if "40" in prescription else 25.0 * cs_z)
            veff_c = math.sqrt(2.0) * max(cs_in_c, cs_z)
            boost = rBeff_over_rB0_vec(M_Msun, Mh, r_ta, veff_c)**2
        else:
            boost = rBeff_over_rB0_vec(M_Msun, Mh, r_ta, veff_v)**2
        Md_v, _ = mdot_L_nd(M_Msun, z, v_arr, cs_z, rhob, xe_z, prescription, boost)
    elif scenario == "halo_rom08":
        p = 0.75; ep = p / (1.0 - p)
        Mh = 3.0 * M_Msun * (1000.0 / (1.0 + z))
        r_h = 0.019 * pc_cm * (Mh**(1.0 / 3.0)) * (1000.0 / (1.0 + z))
        Md_bare, _ = mdot_L_nd(M_Msun, z, v_arr, cs_z, rhob, xe_z, prescription, 1.0)
        if prescription.startswith("PR_"):
            cs_in_c = (23.0e5 if "23" in prescription else 25.0 * cs_z)
            boost = rBeff_over_rB0_vec(M_Msun, Mh, 3.0 * r_h, math.sqrt(2.0) * max(cs_in_c, cs_z))**2
            Md_v, _ = mdot_L_nd(M_Msun, z, v_arr, cs_z, rhob, xe_z, prescription, boost)
        else:
            r_B_h = G_cgs * (Mh * Msun_g) / veff_v**2
            chi = r_B_h / r_h
            v574 = veff_v / 5.74e5
            zp1_1000 = (1.0 + z) / 1000.0
            beta_Mh = (Mh / 1e4) * (zp1_1000**1.5) * (v574**-3) * (0.257 + 1.45 * (xe_z / 0.01) * (zp1_1000**2.5))
            beta_h = np.where(chi >= 2.0, beta_Mh, (chi**ep) * beta_Mh)
            lam_bh = np.exp(4.5 / (3.0 + beta_h**0.75)) / (1.0 + np.sqrt(1.0 + beta_h))**2
            Ups = ((1.0 + 10.0 * beta_h)**0.1) * np.exp(np.minimum(2.0 - chi, 2.0)) * (chi / 2.0)**2
            lam_h = np.where(chi >= 2.0, lam_bh, (Ups**ep) * lam_bh)
            if prescription == "BHL_nofb":
                lam_use = lam_h
            elif prescription in ("SPH_coll", "SPH_photo"):
                mode = "collisional" if prescription == "SPH_coll" else "photo"
                lam_ak, v_B_v, _ = ak17_nd(Mh, z, v_arr, cs_z, xe_z, mode=mode, need_eps=False)
                lam_iso = lambda_rom07_nd(Mh, z, veff_v, xe_z)
                rate_ratio = (lam_ak / (v_B_v**3)) / np.maximum(lam_iso / (veff_v**3), 1e-40)
                lam_use = lam_h * np.minimum(1.0, rate_ratio)
            elif prescription in ("ADAF_001", "ADAF_010"):
                lam_d = 0.01 if prescription == "ADAF_001" else 0.10
                lam_use = np.minimum(lam_d * np.where(chi >= 2.0, 1.0, Ups**ep), lam_h)
            else:
                raise ValueError(prescription)
            Md_halo = 4.0 * np.pi * lam_use * rhob * (G_cgs * Mh * Msun_g)**2 / veff_v**3
            Md_v = np.maximum(Md_bare, Md_halo)
    else:
        raise ValueError(scenario)

    Mdot_avg = float(np.sum(w_v * Md_v))
    if edd_cap:
        Mdot_avg = min(Mdot_avg, 10.0 * 1.44e17 * M_Msun)
    return Mdot_avg

_BASE_CACHE = {}
def solve_baseline_growth(M_i, prescription, scenario="bare", vel_mode="MB_peebles", edd_cap=False):
    """Exact adaptive Radau integration of d(ln M)/d(ln(1+z)) = -Mdot(M,z)/(M H(z)) from z=1000 to z=10."""
    key = (float(M_i), prescription, scenario, vel_mode, bool(edd_cap))
    if key in _BASE_CACHE:
        return _BASE_CACHE[key]
    def rhs(lnzp1, y):
        z = math.exp(lnzp1) - 1.0
        M_curr = M_i * math.exp(min(y[0], 14.0))
        md = baseline_instantaneous_rate(M_curr, z, prescription, scenario=scenario,
                                         n_vel=36, vel_mode=vel_mode, edd_cap=edd_cap)
        return [-md / (M_curr * Msun_g * H_of_z(z))]
    def blowup(lnzp1, y):
        return 12.0 - y[0]
    blowup.terminal = True
    blowup.direction = -1
    sol = solve_ivp(rhs, [math.log(1001.0), math.log(11.0)], [0.0],
                    method="Radau", events=blowup, rtol=1e-5, atol=1e-9, max_step=0.15)
    if len(sol.t_events[0]) > 0:
        res = (math.exp(12.0) - 1.0, True)
    else:
        res = (math.expm1(float(sol.y[0, -1])), False)
    _BASE_CACHE[key] = res
    return res

def solve_jangra25_exact_paper(M_i, prescription, with_halo=True, z_cut=10.0, z_start=1000.0):
    """
    EXACT reproduction of Jangra et al. (2025, 2412.11921) Figs. 5 & 11 with their exact cosmology
    (Omega_m=0.32, Omega_r=9.4e-5, Omega_L=0.68, h=0.67, Omega_c/Omega_m=0.85, z_eq=3400,
    n_gas=200((1+z)/1000)^3 cm^-3, cs=6*sqrt((1+z)/1000) km/s, v_rel=min(1,(1+z)/1000)*30 km/s,
    xe=1e-3, Footnote 2 lambda(M+Mh), uncapped).
    """
    Om_J, Or_J, OL_J, h_J, gam_J, zeq_J = 0.32, 9.4e-5, 0.68, 0.67, 0.85, 3400.0
    H0_J = 100.0 * h_J * 1e5 / Mpc_cm
    rhoc0_J = 3.0 * H0_J**2 / (8.0 * math.pi * G_cgs)
    def H_J(z):
        zp1 = 1.0 + z
        return H0_J * math.sqrt(Or_J * zp1**4 + Om_J * zp1**3 + OL_J)
    def rhs(lnzp1, y):
        z = math.exp(lnzp1) - 1.0
        Mc = M_i * math.exp(min(y[0], 14.0))
        cs_z = 6.0e5 * math.sqrt((1.0 + z) / 1000.0)
        vrel = v_bc_rms(z)
        rhob = 200.0 * m_H * ((1.0 + z) / 1000.0)**3
        if not with_halo:
            boost, M_lam = 1.0, Mc
        else:
            Mh, r_ta = jangra25_halo_params(Mc, z, Om=Om_J, rhoc0=rhoc0_J, zeq=zeq_J, gam=gam_J)
            veff_c = (math.sqrt(2.0) * 25.0 * cs_z) if prescription == "PR_25cs" else math.sqrt(vrel**2 + cs_z**2)
            boost = rBeff_over_rB0_vec(Mc, Mh, r_ta, veff_c)**2
            M_lam = Mc + Mh
        md, _ = mdot_L_nd(Mc, z, np.array([vrel]), np.array([cs_z]), np.array([rhob]),
                          np.array([1e-3]), prescription, boost, M_lam_override=M_lam)
        return [-float(md[0]) / (Mc * Msun_g * H_J(z))]
    sol = solve_ivp(rhs, [math.log(1.0 + z_start), math.log(1.0 + z_cut)], [0.0],
                    method="Radau", rtol=1e-6, atol=1e-10, max_step=0.12)
    return math.expm1(float(sol.y[0, -1]))

# ==============================================================================
# Radiative Cooling Criterion for Intracluster Gas (Compton + H2 + Atomic Ly-alpha)
# ==============================================================================
def t_cool_over_tH(T_vir_arr, nH_cl_arr, z, xe_igm):
    """
    Cooling-to-Hubble timescale ratio t_cool / t_H for primordial intracluster gas:
    Compton + exact Galli & Palla (1998, A&A 335, 403, Eq. A7) low-density H2 cooling
    (f_H2 = 1e-4) + atomic H Lyman-alpha cooling, using total particle number n_tot = n_H(1+f_He+xe).
    """
    t_H = 1.0 / H_of_z(z)
    T_cmb = T_cmb0 * (1.0 + z)
    u_cmb = a_rad * T_cmb**4
    denom_n = 1.0 + f_He + xe_igm
    rate_comp = np.where(
        T_vir_arr > 1.2 * T_cmb,
        (8.0 * sigma_T * u_cmb) / (3.0 * m_e * c_cgs) * (xe_igm / denom_n),
        0.0
    )
    # Exact Galli & Palla (1998) Eq. (A7) low-density H2 cooling function (10 K < T <= 1e4 K)
    lT = np.log10(np.clip(T_vir_arr, 20.0, 1.0e4))
    Lam_H2 = np.where(
        T_vir_arr > 100.0,
        10.0**(-103.0 + 97.59 * lT - 48.05 * lT**2 + 10.80 * lT**3 - 0.9032 * lT**4),
        0.0
    )
    rate_H2 = (2.0 / 3.0) * nH_cl_arr * 1.0e-4 * Lam_H2 / (denom_n * k_B * np.maximum(T_vir_arr, 1.0))
    # Atomic H Lyman-alpha cooling (exact xe * (1 - xe) factor)
    Lam_Lya = 7.5e-19 * np.exp(-118348.0 / np.maximum(T_vir_arr, 500.0)) / (1.0 + np.sqrt(np.maximum(T_vir_arr, 1.0) / 1e5))
    rate_Lya = (2.0 / 3.0) * nH_cl_arr * xe_igm * max(1.0 - xe_igm, 0.0) * Lam_Lya / (denom_n * k_B * np.maximum(T_vir_arr, 1.0))
    rate_tot = rate_comp + rate_H2 + rate_Lya
    return np.where(rate_tot > 0.0, 1.0 / (rate_tot * t_H), np.inf)

# ==============================================================================
# Coupled PBH-Dominated Population Solver (Exact Radial Shells + Trapezoidal Step)
# ==============================================================================
def pop_avg_radial(M_Msun, z, f_pbh, T_igm, xe_igm, f_b_rem, M_F_Msun, epstein_entry,
                   prescription, gas_mode="cored_nfw", use_evap=True,
                   zf_mode="current", n_vel=36, n_rad=8):
    """
    Population-averaged <Mdot(z)> and <L(z)> over isolated (N=1), evaporated (2<=N<N_evap),
    and surviving (N>=N_evap) Epstein clusters.
    zf_mode:
      - 'current': current-epoch virial density Delta_vir * rho_c(z) [fiducial SO definition]
      - 'henon': collapse-epoch rho_c(z_f(N)) with Henon post-collapse expansion R_h ~ (t/t_cc)^(2/3) for N < N_cc
      - 'frozen': unexpanded collapse-epoch rho_c(z_f(N)) for all N >= N_evap (Jedamzik 2020 / Afshordi+03 limit)
    gas_mode:
      - 'no_overdensity', 'plummer', 'cored_nfw', 'nfw': isothermal hydrostatic profiles (T_cl = T_vir)
      - 'cooled_cored_phys', 'cooled_cusp_phys': physically gated (t_cool < t_H) cooling to max(0.5 T_vir, T_floor)
      - 'cooled_cusp_H2': physically gated (t_cool < t_H) extreme cooling to H2 floor T_floor = 200 K (with T=0.5 T_vir cusp)
    """
    u_n, MB_w = get_mb_quad(n_vel)
    N_all, w_all, Nstar, N_evap_val, _ = epstein_entry
    N_evap = N_evap_val if use_evap else 2.0

    cs_igm = cs_of_T_xe(T_igm, xe_igm)
    vbc_rms = v_bc_rms(z)
    sig_bc = vbc_rms / math.sqrt(3.0)
    rhob_igm = f_b_rem * rho_b_0_of_z(z)
    rhoc_z = rho_c_of_z(z)
    Hz = H_of_z(z)

    s = (1.0 + z_eq) / (1.0 + z)
    v_L_3d = 1.0e5 * (M_Msun / (20.0 / 0.67))**(1.0 / 3.0) * (f_pbh**(2.0 / 3.0) * math.sqrt(s)) / (1.0 + 1.5 * s * f_pbh)**(1.0 / 3.0)
    sig_L = v_L_3d / math.sqrt(3.0)

    f_HL = min(1.0, 0.10 * (1000.0 / (1.0 + z))**0.58)
    pdm_ratio = f_HL * (1.0 - f_pbh) / f_pbh

    rho_m_z = Omega_m * rho_c0 * (1.0 + z)**3
    M_J_bc = (4.0 * math.pi / 3.0) * rho_m_z * (0.5 * (0.8 * vbc_rms) * math.sqrt(math.pi / (G_cgs * rho_m_z)))**3 / Msun_g
    M_F_eff = (M_F_Msun**(2.0 / 3.0) + M_J_bc**(2.0 / 3.0))**1.5

    a_ratio = (1.0 + z) / 1001.0
    f_catch = max(0.0, 1.0 - 3.0 * a_ratio + 2.0 * a_ratio**1.5)

    # 1) Isolated N = 1
    sig_iso = math.sqrt(sig_bc**2 + sig_L**2)
    if f_pbh < 1.0:
        Mh_res = min(3.0 * M_Msun * (1000.0 / (1.0 + z)), ((1.0 - f_pbh) / f_pbh) * M_Msun)
        r_ta_res = 58.0 * pc_cm / (1.0 + z) * (Mh_res**(1.0 / 3.0))
        if prescription.startswith("PR_"):
            cs_in_c = (23.0e5 if "23" in prescription else
                       12.0e5 if "12" in prescription else
                       40.0e5 if "40" in prescription else 25.0 * cs_igm)
            veff_c = math.sqrt(2.0) * max(cs_in_c, cs_igm)
        else:
            veff_c = math.sqrt(3.0 * sig_iso**2 + cs_igm**2)
        boost_iso = rBeff_over_rB0_vec(M_Msun, Mh_res, r_ta_res, veff_c)**2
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
    R_vir_ev = (3.0 * M_hl_ev * Msun_g / (4.0 * math.pi * Delta_vir * rhoc_z))**(1.0 / 3.0)
    V_vir_ev = math.sqrt(G_cgs * M_hl_ev * Msun_g / R_vir_ev)
    sig_ev = math.sqrt(sig_bc**2 + sig_L**2 + V_vir_ev**2 / 3.0)
    Md_ev_v, L_ev_v = mdot_L_nd(M_Msun, z, u_n * sig_ev, cs_igm, rhob_igm, xe_igm, prescription, 1.0)
    Mdot_evap = float(np.sum(MB_w * Md_ev_v))
    L_evap = float(np.sum(MB_w * L_ev_v))

    # 3) Surviving clusters (N >= N_evap)
    surv = ~is_evap
    Ns = N_cl[surv]
    ws = w_cl[surv]
    M_hl = Ns * M_Msun * (1.0 + pdm_ratio)

    if zf_mode == "frozen":
        zp1_f = (1.0 + z) * np.maximum(1.0, np.sqrt(Nstar / Ns))
        rhoc_f = Omega_c * rho_c0 * zp1_f**3
    elif zf_mode == "henon":
        zp1_f = (1.0 + z) * np.maximum(1.0, np.sqrt(Nstar / Ns))
        t_over_tf = (zp1_f / (1.0 + z))**1.5
        tcc_over_tf = 0.035 * Ns / np.log(np.maximum(0.14 * Ns, 1.5))  # t_cc = 15 t_rel = 0.05 t_evap
        exp_fac = np.maximum(1.0, t_over_tf / tcc_over_tf)
        rhoc_f = np.maximum(rhoc_z, Omega_c * rho_c0 * (zp1_f**3) / (exp_fac**2))
    elif zf_mode == "current":
        rhoc_f = np.full_like(Ns, rhoc_z)
    else:
        raise ValueError(zf_mode)

    R_vir = (3.0 * M_hl * Msun_g / (4.0 * math.pi * Delta_vir * rhoc_f))**(1.0 / 3.0)
    V_vir = np.sqrt(G_cgs * M_hl * Msun_g / R_vir)

    if gas_mode == "no_overdensity":
        f_gas = np.zeros_like(Ns)
    else:
        f_gas = f_catch * (1.0 + (2.0**(2.0 / 3.0) - 1.0) * (M_F_eff / M_hl)**2)**(-1.5)

    mu_gas = (1.0 + 4.0 * f_He) / (1.0 + f_He + xe_igm)
    T_vir = mu_gas * m_p * V_vir**2 / (2.0 * k_B)
    Delta_eff = (rhoc_f / rhoc_z) * Delta_vir

    if gas_mode in ("cooled_cored_phys", "cooled_cusp_phys", "cooled_cusp_H2"):
        nH_cl = (1.0 - Y_He) * rhob_igm * (1.0 + (Delta_eff - 1.0) * f_gas) / m_H
        tc_rat = t_cool_over_tH(T_vir, nH_cl, z, xe_igm)
        T_floor = T_cmb0 * (1.0 + z) if z > 150.0 else max(T_igm, 200.0)
        can_cool = (tc_rat < 1.0) & (T_vir > 1.2 * T_floor) & (f_gas > 0.05)
        if gas_mode == "cooled_cusp_H2":
            T_cool_target = np.full_like(T_vir, T_floor)
        else:
            T_cool_target = np.maximum(0.5 * T_vir, T_floor)
        T_cl = np.where(can_cool, T_igm + f_gas * np.maximum(T_cool_target - T_igm, 0.0),
                        T_igm + f_gas * np.maximum(T_vir - T_igm, 0.0))
        u_key = "cored_nfw" if gas_mode == "cooled_cored_phys" else "nfw"
        c_key = "cooled_cored" if gas_mode == "cooled_cored_phys" else "cooled_cusp"
        w_u, rg_u, s1_u = get_shells(u_key, n_rad=n_rad)
        w_c, rg_c, s1_c = get_shells(c_key, n_rad=n_rad)
        w_2d = np.where(can_cool[:, None], w_c[None, :], w_u[None, :])
        rg_2d = np.where(can_cool[:, None], rg_c[None, :], rg_u[None, :])
        s1_2d = np.where(can_cool[:, None], s1_c[None, :], s1_u[None, :])
    else:
        T_cl = np.full_like(Ns, T_igm) if gas_mode == "no_overdensity" else (T_igm + f_gas * np.maximum(T_vir - T_igm, 0.0))
        w_r, rg_r, s1_r = get_shells(gas_mode, n_rad=n_rad)
        n_sh = len(w_r)
        w_2d = np.broadcast_to(w_r[None, :], (len(Ns), n_sh))
        rg_2d = np.broadcast_to(rg_r[None, :], (len(Ns), n_sh))
        s1_2d = np.broadcast_to(s1_r[None, :], (len(Ns), n_sh))

    cs_cl = cs_of_T_xe(T_cl, xe_igm)
    rho_3d = rhob_igm * (1.0 + (Delta_eff[:, None] * rg_2d - 1.0) * f_gas[:, None])[:, :, None]
    sig_rel_2d = np.sqrt((V_vir[:, None] * s1_2d)**2 + ((1.0 - f_gas[:, None])**2) * (sig_bc**2 + sig_L**2))
    v_3d = sig_rel_2d[:, :, None] * u_n[None, None, :]
    cs_3d = cs_cl[:, None, None]
    Md_3d, L_3d = mdot_L_nd(M_Msun, z, v_3d, cs_3d, rho_3d, xe_igm, prescription, 1.0)
    Mdot_cl = np.sum((Md_3d @ MB_w) * w_2d, axis=1)
    L_cl = np.zeros(len(Ns)) if prescription == "BHL_nofb" else np.sum((L_3d @ MB_w) * w_2d, axis=1)

    # Intracluster photoevaporation check for radiative feedback prescriptions
    if prescription != "BHL_nofb" and gas_mode != "no_overdensity":
        rho_mean_cl = rhob_igm * (1.0 + (Delta_eff - 1.0) * f_gas)
        n_cl = (1.0 - Y_He) * rho_mean_cl / m_H
        alpha_B_1e4 = 2.59e-13
        E_ion_mean = (50.0 * eV_erg) if (prescription.startswith("ADAF_") or prescription.startswith("PR_")) else (3000.0 * eV_erg)
        Ndot_ion_cl = Ns * (L_cl / E_ion_mean)
        Ndot_rec_cl = (4.0 * math.pi / 3.0) * (R_vir**3) * (n_cl**2) * alpha_B_1e4
        ionized = (f_gas > 0.01) & (Ndot_ion_cl > Ndot_rec_cl)
        if np.any(ionized):
            T_HII = 1.5e4
            evap_mask = ionized & (T_vir < T_HII)
            retain_mask = ionized & (T_vir >= T_HII)
            n_sh = w_2d.shape[1]
            if np.any(evap_mask):
                sig_pe_2d = np.sqrt((V_vir[evap_mask, None] * s1_2d[evap_mask])**2 + sig_bc**2 + sig_L**2)
                Md_pe, L_pe = mdot_L_nd(M_Msun, z, sig_pe_2d[:, :, None] * u_n[None, None, :],
                                        np.full((int(np.sum(evap_mask)), n_sh, 1), cs_igm),
                                        np.full((int(np.sum(evap_mask)), n_sh, 1), rhob_igm),
                                        np.full((int(np.sum(evap_mask)), n_sh, 1), xe_igm),
                                        prescription, 1.0)
                Mdot_cl[evap_mask] = np.sum((Md_pe @ MB_w) * w_2d[evap_mask], axis=1)
                L_cl[evap_mask] = np.sum((L_pe @ MB_w) * w_2d[evap_mask], axis=1)
            if np.any(retain_mask):
                cs_ret = cs_of_T_xe(np.maximum(T_vir[retain_mask], T_HII), 1.0)
                Md_ret, L_ret = mdot_L_nd(M_Msun, z,
                                          sig_rel_2d[retain_mask, :, None] * u_n[None, None, :],
                                          cs_ret[:, None, None],
                                          rho_3d[retain_mask, :, :],
                                          1.0,
                                          prescription, 1.0)
                Mdot_cl[retain_mask] = np.sum((Md_ret @ MB_w) * w_2d[retain_mask], axis=1)
                L_cl[retain_mask] = np.sum((L_ret @ MB_w) * w_2d[retain_mask], axis=1)

    # Per-cluster finite baryon supply limiter
    M_gas_per_pbh = f_b_rem * np.maximum(f_gas, 1e-6) * f_b_over_c * (M_hl / Ns) * Msun_g
    Mdot_cap = np.where(f_gas > 1e-3, M_gas_per_pbh * Hz, np.inf)
    cap_fac = np.minimum(1.0, Mdot_cap / np.maximum(Mdot_cl, 1e-40))
    Mdot_cl *= cap_fac
    L_cl *= cap_fac

    Mdot_tot = w_all[0] * Mdot_iso + w_evap_tot * Mdot_evap + float(np.sum(ws * Mdot_cl))
    L_tot = w_all[0] * L_iso + w_evap_tot * L_evap + float(np.sum(ws * L_cl))
    return Mdot_tot, L_tot, {"f_gas_avg": float(np.sum(ws * f_gas)), "f_evap": w_evap_tot, "Nstar": Nstar}

_RUN_CACHE = {}
def run_pbh_dominated(M_i, f_pbh, prescription, gas_mode="cored_nfw", use_evap=True,
                      zf_mode="current", global_fb=True, n_steps=140, n_vel=36,
                      n_disc=20, n_cl_quad=28, n_rad=8):
    key = (float(M_i), round(float(f_pbh), 5), prescription, gas_mode, bool(use_evap),
           zf_mode, bool(global_fb), n_steps, n_vel, n_disc, n_cl_quad, n_rad)
    if key in _RUN_CACHE:
        return _RUN_CACHE[key]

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
        kJ2 = 4.0 * math.pi * G_cgs * rho_m_z * a**2 / cs_igm**2
        kJ_inv2_hist.append(1.0 / kJ2)
        a_hist.append(a)
        if i == 0:
            kF_inv2 = 1.0 / kJ2
        else:
            a_arr = np.array(a_hist)
            kF_inv2 = max((3.0 / a) * float(np.trapezoid(np.array(kJ_inv2_hist) * (1.0 - np.sqrt(a_arr / a)), a_arr)), 0.05 / kJ2)
        M_F_Msun = (4.0 * math.pi / 3.0) * (Omega_m * rho_c0) * (math.pi * math.sqrt(kF_inv2))**3 / Msun_g

        Mdot_avg, L_avg, diag = pop_avg_radial(
            M_curr, z, f_pbh, T_curr, xe_curr, f_b_rem, M_F_Msun, epstein_entries[i],
            prescription, gas_mode=gas_mode, use_evap=use_evap, zf_mode=zf_mode,
            n_vel=n_vel, n_rad=n_rad
        )
        curr_rate = Mdot_avg / (M_curr * Msun_g * Hz)

        if i > 0:
            dlnzp1_prev = lnzp1_grid[i] - lnzp1_grid[i - 1]
            M_prev = out[-1][1]
            dlnM_trap = 0.5 * (prev_rate + curr_rate) * (-dlnzp1_prev)
            M_curr = min(M_prev * math.exp(min(dlnM_trap, 2.0)), M_i * (1.0 + f_b_over_c / f_pbh))
            f_b_rem = max(0.0, 1.0 - (f_pbh / f_b_over_c) * (M_curr - M_i) / M_i)

        out.append((z, M_curr, Mdot_avg, L_avg, T_curr, xe_curr, f_b_rem, M_F_Msun, diag))
        prev_rate = curr_rate
        if i == n_steps - 1:
            break

        dlnzp1 = lnzp1_grid[i + 1] - lnzp1_grid[i]
        M_curr = min(M_curr * math.exp(min(curr_rate * (-dlnzp1), 2.0)), M_i * (1.0 + f_b_over_c / f_pbh))
        f_b_rem = max(0.0, 1.0 - (f_pbh / f_b_over_c) * (M_curr - M_i) / M_i)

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
            beta_B = alpha_B_caseB(T_cmb_s) * (2.0 * math.pi * m_e * k_B * T_cmb_s / h_Pl**2)**1.5 * math.exp(-3.4 * eV_erg / (k_B * T_cmb_s))
            Gamma_ci = 5.85e-11 * math.sqrt(T_curr) * math.exp(-157809.1 / max(T_curr, 500.0)) / (1.0 + math.sqrt(T_curr / 1e5)) * nH_s * xe_curr
            ion_rate = ((1.0 / 3.0) * (1.0 / (E_I * nH_s) + (1.0 - C_P) / (10.2 * eV_erg * nH_s)) * rho_dep_tot
                        + Gamma_ci + C_P * 4.0 * beta_B * math.exp(-10.2 * eV_erg / (k_B * T_cmb_s)))
            xe_curr = min(max((xe_curr + dt_sub * ion_rate) / (1.0 + dt_sub * (ion_rate + C_P * nH_s * alpha_B_caseB(T_curr) * xe_curr)), 1e-6), 0.9999)

    _RUN_CACHE[key] = out
    return out

# ==============================================================================
# MAIN VERIFICATION SUITES (1..8)
# ==============================================================================
def main():
    print("=" * 94)
    print("PC-004942 VERIFICATION SUITE (REVISION 1)")
    print("=" * 94)

    # --------------------------------------------------------------------------
    # SUITE 1: Cosmology, Inman+19 Collapse & Published Literature Benchmarks
    # --------------------------------------------------------------------------
    print("\n--- SUITE 1: Cosmology, LCDM IGM & Published Literature Benchmarks ---")
    print(f"Planck 2018: Omega_m={Omega_m:.3f}, Omega_b={Omega_b:.4f}, Omega_c={Omega_c:.4f}, "
          f"Omega_b/Omega_c={f_b_over_c:.5f}, z_eq={z_eq:.1f}, gamma_c={gamma_c:.5f}")
    assert abs(f_b_over_c - 0.18555) < 1e-4
    assert abs(z_eq - 3419.4) < 5.0

    T300, T10, xe10 = STD_T_OF_Z(300.0), STD_T_OF_Z(10.0), STD_XE_OF_Z(10.0)
    print(f"Standard LCDM Peebles IGM: T(300)={T300:.1f} K, T(10)={T10:.2f} K, x_e(10)={xe10:.2e}")
    assert 740.0 < T300 < 810.0 and 2.2 < T10 < 3.5 and 1.5e-4 < xe10 < 3.5e-4

    dcr_1002 = DELTA_CR_OF_S((1.0 + z_eq) / 1003.0)
    dcr_99 = DELTA_CR_OF_S((1.0 + z_eq) / 100.0)
    ep_test = get_epstein_grid(np.array([1000.0, 99.0, 10.0]), 1.0, n_disc=35, n_cl_quad=44)
    print(f"Inman+19 spherical collapse: delta_cr(1002)={dcr_1002:.3f}, delta_cr(99)={dcr_99:.3f}")
    for z_chk, entry in zip([1000.0, 99.0, 10.0], ep_test):
        N_all, w_all, Ns, Nev, wsum = entry
        M_hl30 = Ns * 30.0
        R_v30 = (3.0 * M_hl30 * Msun_g / (4.0 * math.pi * Delta_vir * rho_c_of_z(z_chk)))**(1.0 / 3.0)
        V_v30 = math.sqrt(G_cgs * M_hl30 * Msun_g / R_v30) / 1e5
        print(f"  z={z_chk:6.1f}: N*={Ns:8.1f}, f_Ep(N=1)={w_all[0]:.4f}, N_evap={Nev:6.1f}, "
              f"V_vir(N*,30Msun)={V_v30:.2f} km/s, norm_err={abs(wsum-1.0):.2e}")
        assert abs(wsum - 1.0) < 1e-4
    assert 2.02 < dcr_1002 < 2.12 and 1.69 < dcr_99 < 1.75

    # Benchmark 1A: Exact Jangra+25 (2412.11921) Fig. 11 (left & right) with matched inputs (uncapped!)
    print("\nBenchmark 1A — Jangra et al. (2025, 2412.11921) Fig. 11 exact matched-input reproduction (uncapped):")
    for z_cut in [15.0, 10.0, 7.0]:
        vals = [f"{M:.0f}:{solve_jangra25_exact_paper(M, 'BHL_nofb', True, z_cut):.3e}"
                for M in [1.0, 10.0, 100.0, 300.0, 500.0, 1000.0]]
        print(f"  BHL + DM halo (z_cut={z_cut:4.1f}): " + ", ".join(vals))
    j10_1 = solve_jangra25_exact_paper(1.0, "BHL_nofb", True, 10.0)
    j10_10 = solve_jangra25_exact_paper(10.0, "BHL_nofb", True, 10.0)
    j10_100 = solve_jangra25_exact_paper(100.0, "BHL_nofb", True, 10.0)
    j10_500 = solve_jangra25_exact_paper(500.0, "BHL_nofb", True, 10.0)
    j10_bare1 = solve_jangra25_exact_paper(1.0, "BHL_nofb", False, 10.0)
    j10_pr1 = solve_jangra25_exact_paper(1.0, "PR_25cs", True, 10.0, z_start=1000.0)
    j10_pr1_eq = solve_jangra25_exact_paper(1.0, "PR_25cs", True, 10.0, z_start=3400.0)
    print(f"  z_cut=10 bare BHL (1 Msun)={j10_bare1:.3e} | PR_25cs + halo (1 Msun): z=1000->10={j10_pr1:.3e}, z=3400->10={j10_pr1_eq:.3e} [Fig. 11 right ~3.5e-12]")
    assert 0.9e-5 < j10_1 < 1.5e-5 and 1.1e-3 < j10_10 < 1.8e-3
    assert 0.32 < j10_100 < 0.48 and 35.0 < j10_500 < 52.0
    assert 3.0e-12 < j10_pr1_eq < 4.0e-12

    # Benchmark 1D: Ali-Haimoud & Kamionkowski (2017, 1612.05644) Figs. 4 & 9 exact kernel check
    lam_ak_1000, _, eom_c_1000 = ak17_nd(100.0, 1000.0, np.array([v_bc_rms(1000.0)]), np.array([cs_of_T_xe(STD_T_OF_Z(1000.0), STD_XE_OF_Z(1000.0))]), STD_XE_OF_Z(1000.0), "collisional", True)
    lam_ak_100, _, eom_c_100 = ak17_nd(100.0, 100.0, np.array([v_bc_rms(100.0)]), np.array([cs_of_T_xe(STD_T_OF_Z(100.0), STD_XE_OF_Z(100.0))]), STD_XE_OF_Z(100.0), "collisional", True)
    _, _, eom_p_100 = ak17_nd(100.0, 100.0, np.array([v_bc_rms(100.0)]), np.array([cs_of_T_xe(STD_T_OF_Z(100.0), STD_XE_OF_Z(100.0))]), STD_XE_OF_Z(100.0), "photo", True)
    print(f"  AK17 (1612.05644) Figs. 4 & 9 check (M=100): lam(1000)={float(lam_ak_1000[0]):.4f} <= lam_iso={_LAM_ISO:.4f}, "
          f"lam(100)={float(lam_ak_100[0]):.4f}, eps/mdot(100) coll={float(eom_c_100[0]):.2e} [Fig.9 ~8.1e-6], photo={float(eom_p_100[0]):.2e} [Fig.9 ~1.5e-3]")
    assert float(lam_ak_1000[0]) <= _LAM_ISO and 0.12 < float(lam_ak_100[0]) < 0.16
    assert 7.5e-6 < float(eom_c_100[0]) < 9.0e-6 and 1.4e-3 < float(eom_p_100[0]) < 1.7e-3

    # Step-by-step bridge from Jangra+25 Fig. 11 (mono_spik20) -> mono_peebles -> MB_peebles (our apples-to-apples halo_ref)
    print("  Bridge from 2412.11921 Fig. 11 (mono_spik20) -> mono_peebles -> MB_peebles (all UNCAPPED, Planck 2018):")
    for M_b in [1.0, 10.0, 100.0, 300.0, 1000.0]:
        d_ms, b1 = solve_baseline_growth(M_b, "BHL_nofb", "halo_ref", "mono_spik20", edd_cap=False)
        d_mp, b2 = solve_baseline_growth(M_b, "BHL_nofb", "halo_ref", "mono_peebles", edd_cap=False)
        d_mb, b3 = solve_baseline_growth(M_b, "BHL_nofb", "halo_ref", "MB_peebles", edd_cap=False)
        d_br, _ = solve_baseline_growth(M_b, "BHL_nofb", "bare", "MB_peebles", edd_cap=False)
        d_brm, _ = solve_baseline_growth(M_b, "BHL_nofb", "bare", "mono_spik20", edd_cap=False)
        assert not (b1 or b2 or b3)
        print(f"    M={M_b:4.0f}: halo mono_spik20={d_ms:.3e} -> mono_peebles={d_mp:.3e} -> MB_peebles={d_mb:.3e} "
              f"| bare MB/mono={d_br/d_brm:.2f}x")

    # Benchmark 1B: Agius+24 (2403.18895) Fig. 3 (SPIK20 instantaneous BHL/PR halo boost)
    print("\nBenchmark 1B — Agius et al. (2024, 2403.18895) Fig. 3 (SPIK20 instantaneous halo boost Mdot_h/Mdot_bare):")
    for z_a in [999.0, 99.0, 10.0]:
        T_z = STD_T_OF_Z(z_a); xe_z = STD_XE_OF_Z(z_a)
        cs_z = cs_of_T_xe(T_z, xe_z)
        veff_bhl = math.sqrt(v_bc_rms(z_a)**2 + cs_z**2)
        veff_pr = math.sqrt(2.0) * max(23.0e5, cs_z)
        b_bhl, b_pr = [], []
        for M_a in [10.0, 100.0, 1000.0, 1e4]:
            Mh = 3000.0 / (1.0 + z_a) * M_a
            rh = 58.0 * pc_cm / (1.0 + z_a) * (Mh**(1.0 / 3.0))
            b_bhl.append(rBeff_over_rB0_vec(M_a, Mh, rh, veff_bhl)**2)
            b_pr.append(rBeff_over_rB0_vec(M_a, Mh, rh, veff_pr)**2)
        print(f"  1+z={1+z_a:4.0f}: BHL=[{', '.join(f'{x:.2e}' for x in b_bhl)}] | PR23=[{', '.join(f'{x:.2f}' for x in b_pr)}]")
        if z_a == 99.0:
            assert 3.0 < b_bhl[0] < 5.0 and 45.0 < b_bhl[1] < 75.0 and 700.0 < b_bhl[2] < 1050.0
            assert 1.0 < b_pr[2] < 1.8

    # Benchmark 1C: Inman & Ali-Haimoud (2019, 1907.08129) Table I N-body isolated virial halo mass
    print("\nBenchmark 1C — Isolated halo mass M_h/M vs Inman & Ali-Haimoud (2019) Table I N-body virial mass:")
    for z_i, c0_nbody in [(999.0, 0.79), (299.0, 4.3), (99.0, 13.0), (10.0, None)]:
        Mh_J, _ = jangra25_halo_params(10.0, z_i)
        Mh_S = 3.0 * 10.0 * (1000.0 / (1.0 + z_i))
        Mh_vir_Bert = 0.444 * Mh_S  # Bertschinger (1985) r_vir = 0.339 r_ta => M_vir = 0.339^(3/4) M_ta
        nb_str = f"{c0_nbody:5.2f}" if c0_nbody is not None else "  N/A"
        print(f"  z={z_i:5.1f}: Inman+19 N-body={nb_str} | Jangra+25 M_h/M={Mh_J/10.0:6.2f} | "
              f"Bertschinger M_vir/M={Mh_vir_Bert/10.0:6.2f} | SPIK20 M_ta/M={Mh_S/10.0:6.2f}")
    print("[PASS] Suite 1 passed.")

    # --------------------------------------------------------------------------
    # SUITE 2: Coherent No-Overlap Theorem, Cluster Cooling/Entropy Physics & Radial Profiles
    # --------------------------------------------------------------------------
    print("\n--- SUITE 2: Coherent No-Overlap Theorem, Cluster Cooling/Entropy Physics & Radial Profiles ---")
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

    print("\nRequest #1 Physics — Cluster T_vir(N*, z), H2/atomic cooling t_cool/t_H, Henon N_cc & Adiabatic Floor:")
    for z_c in [30.0, 10.0]:
        ep = get_epstein_grid(np.array([z_c]), 1.0)[0]
        Ns_c, Nev_c = ep[2], ep[3]
        Ncc_c = 5.5 * Nev_c
        T_igm = STD_T_OF_Z(z_c); xe_i = STD_XE_OF_Z(z_c)
        mu_g = (1.0 + 4.0 * f_He) / (1.0 + f_He + xe_i)
        nH_cl = Delta_vir * n_H_of_z(z_c, 1.0)
        print(f"  z={z_c:4.0f}: N*={Ns_c:7.1f}, N_evap={Nev_c:5.1f}, N_cc~{Ncc_c:6.1f}, T_IGM={T_igm:4.1f} K")
        for M_c in [1.0, 10.0, 30.0, 100.0, 300.0, 1000.0]:
            M_hl = Ns_c * M_c
            R_v = (3.0 * M_hl * Msun_g / (4.0 * math.pi * Delta_vir * rho_c_of_z(z_c)))**(1.0 / 3.0)
            V_v = math.sqrt(G_cgs * M_hl * Msun_g / R_v)
            T_v = mu_g * m_p * V_v**2 / (2.0 * k_B)
            tc = float(t_cool_over_tH(np.array([T_v]), np.array([nH_cl]), z_c, xe_i)[0])
            Delta_ad = (1.0 + 0.8 * T_v / T_igm)**1.5
            print(f"    M={M_c:4.0f}: M_hl={M_hl:.2e}, V_vir={V_v/1e5:5.2f} km/s, T_vir={T_v:7.1f} K, "
                  f"t_cool/t_H={tc:8.2e}, Delta_ad(N*)={Delta_ad:8.1e}")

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
    # SUITE 3: Main Results (Table 1) — Single Chosen Halo Reference (Jangra+25 uncapped)
    # --------------------------------------------------------------------------
    print("\n--- SUITE 3: Main Cumulative Growth Delta<M>/M (z=1000->10) & Exact Ratios (Table 1) ---")
    M_grid = [1.0, 10.0, 30.0, 100.0, 300.0, 1000.0]
    core_prescriptions = ["BHL_nofb", "SPH_coll", "ADAF_001", "PR_23", "PR_25cs"]
    # Density envelope models spanning current-epoch diffuse -> collapse-epoch -> physically gated cooled cores
    env_models = [
        ("no_overdensity", "current"),
        ("plummer", "current"),
        ("cored_nfw", "current"),
        ("nfw", "current"),
        ("cored_nfw", "henon"),
        ("cored_nfw", "frozen"),
        ("cooled_cored_phys", "current"),
        ("cooled_cusp_phys", "current"),
        ("cooled_cusp_H2", "current"),
    ]
    results_main = {}
    density_matrix = {}  # (pres, M, label) -> (dm, G_bare, fb, out)

    for pres in core_prescriptions:
        print(f"\n[{pres}] Fiducial (f_PBH=1.00, cored-NFW current-epoch) + Cluster-Density Envelope vs Bare & Halo_ref (Jangra+25 uncapped):")
        print(f"  {'M':>4} | {'dM/M_fid':>9} | {'dM/M_bare':>9} | {'G_bare_fid':>10} | {'G_bare [min..max]':>21} | "
              f"{'dM/M_hRef':>9} | {'G_haloRef':>9} | {'T10[K]':>6} | {'xe10':>8} | {'fb10':>6}")
        for M in M_grid:
            rd = run_pbh_dominated(M, 1.00, pres, gas_mode="cored_nfw", zf_mode="current")
            dm_d = (rd[-1][1] - M) / M
            T_end, xe_end, fb_end = rd[-1][4], rd[-1][5], rd[-1][6]
            dm_b, _ = solve_baseline_growth(M, pres, "bare", "MB_peebles", edd_cap=False)
            dm_hRef, blow_ref = solve_baseline_growth(M, pres, "halo_ref", "MB_peebles", edd_cap=False)
            assert not blow_ref, f"halo_ref unexpectedly blew up for {pres} M={M}"
            G_b = dm_d / dm_b
            G_hRef = dm_d / dm_hRef

            # Compute full density envelope across all 9 physical cluster-density/cooling models
            G_env = []
            for gm, zfm in env_models:
                lbl = f"{gm}+{zfm}" if zfm != "current" else gm
                r_e = run_pbh_dominated(M, 1.00, pres, gas_mode=gm, zf_mode=zfm)
                dm_e = (r_e[-1][1] - M) / M
                fb_e = r_e[-1][6]
                assert 0.0 <= dm_e <= f_b_over_c + 1e-9
                assert abs(fb_e - (1.0 - dm_e / f_b_over_c)) < 1e-6
                density_matrix[(pres, M, lbl)] = (dm_e, dm_e / dm_b, fb_e, r_e)
                G_env.append(dm_e / dm_b)

            results_main[(pres, M)] = {
                "out": rd, "dm_d": dm_d, "dm_b": dm_b, "dm_hRef": dm_hRef,
                "G_b": G_b, "G_hRef": G_hRef, "G_min": min(G_env), "G_max": max(G_env),
                "T10": T_end, "xe10": xe_end, "fb10": fb_end
            }
            assert 0.0 <= dm_d <= f_b_over_c + 1e-9
            assert abs(fb_end - (1.0 - dm_d / f_b_over_c)) < 1e-6
            print(f"  {M:4.0f} | {dm_d:9.3e} | {dm_b:9.3e} | {G_b:10.3e} | [{min(G_env):8.3f} .. {max(G_env):8.3f}] | "
                  f"{dm_hRef:9.3e} | {G_hRef:9.3e} | {T_end:6.1f} | {xe_end:8.2e} | {fb_end:6.4f}")

    # Assert exact sign/boundedness structure across the ENTIRE density envelope:
    for M in M_grid:
        # ADAF_001 is strictly suppressed (G_bare < 1) across ALL cluster density & cooling profiles!
        assert results_main[("ADAF_001", M)]["G_max"] < 1.0
        # PR_23 & PR_25cs are strictly enhanced (G_bare > 1) across ALL cluster density & cooling profiles!
        assert results_main[("PR_23", M)]["G_min"] > 1.0
        assert results_main[("PR_25cs", M)]["G_min"] > 1.0
        # All radiative feedback models give negligible growth (< 1e-2) across ALL profiles!
        for p_fb in ("SPH_coll", "ADAF_001", "PR_23", "PR_25cs"):
            for gm, zfm in env_models:
                lbl = f"{gm}+{zfm}" if zfm != "current" else gm
                assert density_matrix[(p_fb, M, lbl)][0] < 1e-2
    # Verify BHL_nofb & SPH_coll genuinely reverse to G_bare > 1 under collapse-epoch/cooled density!
    assert density_matrix[("BHL_nofb", 30.0, "cored_nfw+frozen")][1] > 1.5
    assert density_matrix[("BHL_nofb", 100.0, "cored_nfw+frozen")][1] > 1.7
    assert density_matrix[("BHL_nofb", 100.0, "cooled_cusp_phys")][1] > 3.0
    assert density_matrix[("BHL_nofb", 100.0, "cooled_cusp_H2")][1] > 7.0
    assert density_matrix[("SPH_coll", 30.0, "cored_nfw+frozen")][1] > 1.5
    assert density_matrix[("SPH_coll", 100.0, "cored_nfw+frozen")][1] > 1.7

    print("\nAdditional Prescription Variants (f_PBH = 1.00, cored-NFW current-epoch, M = 1, 10, 100, 1000 Msun):")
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
    # SUITE 4: Redshift-Resolved Rates & Instantaneous Rate Ratios (Table 2)
    # --------------------------------------------------------------------------
    print("\n--- SUITE 4: Instantaneous Rate Ratios R_bare(z) [fid & density range] and R_halo,ref(z) (Table 2) ---")
    z_targets = [1000.0, 100.0, 30.0, 10.0]
    rate_env_labels = ["no_overdensity", "cored_nfw", "cored_nfw+henon", "cored_nfw+frozen",
                       "cooled_cusp_phys", "cooled_cusp_H2"]
    for pres in core_prescriptions:
        print(f"\n[{pres}] (f_PBH = 1.00; halo_ref evaluated at same instantaneous mass M(z)):")
        print(f"  {'M':>4} | {'z':>6} | {'<mdot>':>9} | {'Mdot/(MH)':>9} | {'R_bare_fid':>10} | {'R_bare [min..max]':>23} | {'R_haloRef':>9} | {'<fgas>':>6} | {'T_igm':>6}")
        for M in [10.0, 30.0, 100.0, 1000.0]:
            rd = results_main[(pres, M)]["out"]
            zs = np.array([r[0] for r in rd])
            for zt in z_targets:
                idx = int(np.argmin(np.abs(zs - zt)))
                z_a, M_a, md_d, _, T_a, _, _, _, diag = rd[idx]
                md_b = baseline_instantaneous_rate(M_a, z_a, pres, "bare", n_vel=36)
                md_hRef = baseline_instantaneous_rate(M_a, z_a, pres, "halo_ref", n_vel=36)
                R_env = []
                for lbl in rate_env_labels:
                    re_out = density_matrix[(pres, M, lbl)][3]
                    za_e, Ma_e, md_e = re_out[idx][0], re_out[idx][1], re_out[idx][2]
                    md_be = baseline_instantaneous_rate(Ma_e, za_e, pres, "bare", n_vel=36)
                    R_env.append(md_e / md_be)
                mdot_edd = 1.44e17 * M_a
                spec = md_d / (M_a * Msun_g * H_of_z(z_a))
                fg = diag.get("f_gas_avg", 0.0)
                print(f"  {M:4.0f} | {z_a:6.1f} | {md_d/mdot_edd:9.2e} | {spec:9.2e} | {md_d/md_b:10.2e} | "
                      f"[{min(R_env):9.2e}..{max(R_env):9.2e}] | {md_d/md_hRef:9.2e} | {fg:6.3f} | {T_a:6.1f}")
    print("[PASS] Suite 4 passed.")

    # --------------------------------------------------------------------------
    # SUITE 5: Request #1 Full Density Matrix, Decomposition & f_PBH Sensitivity (Table 3)
    # --------------------------------------------------------------------------
    print("\n--- SUITE 5: Request #1 Cluster-Density Matrix, Factor Decomposition & f_PBH Sensitivity (Table 3) ---")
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

    print("\n5b. Full Cluster-Density & Cooling Matrix of G_bare (z=1000->10, f_PBH=1.00):")
    for pres in core_prescriptions:
        print(f"\n  [{pres}] G_bare (and f_b,rem at 1000 Msun):")
        print(f"    {'Density / Cooling Model':22s} | " + " | ".join(f"{M:6.0f}Ms" for M in M_grid) + " | fb(1000)")
        for gm, zfm in env_models:
            lbl = f"{gm}+{zfm}" if zfm != "current" else gm
            vals = [f"{density_matrix[(pres, M, lbl)][1]:8.3f}" for M in M_grid]
            fb1000 = density_matrix[(pres, 1000.0, lbl)][2]
            dm1000 = density_matrix[(pres, 1000.0, lbl)][0]
            print(f"    {lbl:22s} | " + " | ".join(vals) + f" | {fb1000:7.4f} (dM/M={dm1000:.2e})")

    # Verify cosmic baryon cap engages in zero-feedback extreme cooled cusp at 1000 Msun
    assert density_matrix[("BHL_nofb", 1000.0, "cooled_cusp_H2")][2] < 0.40
    # Verify ADAF_001 self-regulation across plummer..cooled_cusp_H2
    for M_sr in [100.0, 1000.0]:
        vals_sr = [density_matrix[("ADAF_001", M_sr, lbl)][0]
                   for lbl in ["plummer", "cored_nfw", "nfw", "cored_nfw+henon", "cored_nfw+frozen",
                               "cooled_cored_phys", "cooled_cusp_phys", "cooled_cusp_H2"]]
        assert (max(vals_sr) - min(vals_sr)) / min(vals_sr) < 0.65

    print("\n5c. Dependence on f_PBH in {0.90, 0.95, 1.00} & Two-Body Evaporation ON/OFF:")
    for pres in ["BHL_nofb", "SPH_coll", "ADAF_001", "PR_23"]:
        print(f"  [{pres}] Delta<M>/M (ratio to f=1.00):")
        for M in [1.0, 30.0, 1000.0]:
            d100 = results_main[(pres, M)]["dm_d"]
            d095 = (run_pbh_dominated(M, 0.95, pres)[-1][1] - M) / M
            d090 = (run_pbh_dominated(M, 0.90, pres)[-1][1] - M) / M
            d_ne = (run_pbh_dominated(M, 1.00, pres, use_evap=False)[-1][1] - M) / M
            assert abs(d090 - d100) / d100 < 0.15
            print(f"    M={M:4.0f}: f=1.00:{d100:.3e} | f=0.95:{d095:.3e}({d095/d100:.3f}) | "
                  f"f=0.90:{d090:.3e}({d090/d100:.3f}) | noEvap:{d_ne/d100:.3f}")

    print("\n5d. Park-Ricotti Ionization Front Criterion R_S / r_B (under ADAF_001 ionizing luminosity):")
    for z_r in [100.0, 10.0]:
        cs_i = cs_of_T_xe(STD_T_OF_Z(z_r), STD_XE_OF_Z(z_r))
        v_bc = v_bc_rms(z_r); nH_z = n_H_of_z(z_r, 1.0)
        for M_r in [10.0, 100.0, 1000.0]:
            veff = math.sqrt(v_bc**2 + cs_i**2)
            _, L_r = mdot_L_nd(M_r, z_r, v_bc, cs_i, rho_b_0_of_z(z_r), STD_XE_OF_Z(z_r), "ADAF_001", 1.0)
            R_S = (3.0 * (float(L_r) / (50.0 * eV_erg)) / (4.0 * math.pi * (nH_z**2) * 2.59e-13))**(1.0 / 3.0)
            r_B = G_cgs * M_r * Msun_g / veff**2
            assert R_S > r_B
            print(f"  z={z_r:4.0f}, M={M_r:4.0f}: r_B={r_B/pc_cm:.2e} pc, R_S={R_S/pc_cm:.2e} pc, R_S/r_B={R_S/r_B:.1f}")
    print("[PASS] Suite 5 passed.")

    # --------------------------------------------------------------------------
    # SUITE 6: Request #2 Dedicated Halo-Prescription Gap Diagnosis & Audit (Table 4)
    # --------------------------------------------------------------------------
    print("\n--- SUITE 6: Request #2 Halo-Prescription Gap Diagnosis & Sensitivity Audit (Table 4) ---")
    # 6a. Exact (z, M)-invariant halo potential normalization C_h = M_h / r_ta^(3/4)
    C_ratios = []
    for z_h in [1000.0, 300.0, 100.0, 30.0, 10.0]:
        M_t = 10.0
        Mh_J, rta_J = jangra25_halo_params(M_t, z_h)
        Mh_S = 3.0 * M_t * (1000.0 / (1.0 + z_h))
        rta_S = 58.0 * pc_cm / (1.0 + z_h) * (Mh_S**(1.0 / 3.0))
        c_rat = (Mh_S / rta_S**0.75) / (Mh_J / rta_J**0.75)
        C_ratios.append(c_rat)
        print(f"  z={z_h:6.1f}: Mh_S/Mh_J={Mh_S/Mh_J:5.2f}, rta_S/rta_J={rta_S/rta_J:5.2f}, "
              f"C_h,S/C_h,J={c_rat:6.3f}, (C_S/C_J)^8={c_rat**8:8.1f}x")
    assert max(C_ratios) - min(C_ratios) < 1e-6  # Exact redshift invariance!
    assert abs(C_ratios[0] - 2.59) < 0.05

    # 6b. Exact 3-step decomposition of the 5,800x (BHL 10 Msun) and 12,000x (SPH 300 Msun) gaps
    print("\n6b. Exact 3-step decomposition (Fixed-M linear integral I_lin -> Nonlinear uncapped -> Eddington-capped mdot<=10):")
    lnz_g = np.linspace(math.log(1001.0), math.log(11.0), 120)
    for pres_g, M_g0 in [("BHL_nofb", 10.0), ("SPH_coll", 300.0), ("BHL_nofb", 100.0), ("ADAF_001", 100.0)]:
        print(f"  [{pres_g}, M_i={M_g0:.0f} Msun]:")
        for scen in ["halo_ref", "halo_spik20_06", "halo_spik20", "halo_rom08"]:
            rates_lin = np.array([
                baseline_instantaneous_rate(M_g0, math.exp(lz) - 1.0, pres_g, scen, n_vel=36, edd_cap=False)
                / (M_g0 * Msun_g * H_of_z(math.exp(lz) - 1.0)) for lz in lnz_g
            ])
            I_lin = float(-np.trapezoid(rates_lin, lnz_g))
            dm_u, bl_u = solve_baseline_growth(M_g0, pres_g, scen, "MB_peebles", edd_cap=False)
            dm_c, bl_c = solve_baseline_growth(M_g0, pres_g, scen, "MB_peebles", edd_cap=True)
            print(f"    {scen:15s}: I_lin={I_lin:9.3e} | NL_uncap={dm_u:9.3e} (blow={str(bl_u):5s}) | "
                  f"NL_cap10={dm_c:9.3e} | G_halo(cap10)={results_main[(pres_g, M_g0)]['dm_d']/dm_c:9.3e}")

    # Verify exact gap reproduction & non-singular cap-independence of halo_ref
    dm_ref_b10, bl_r10 = solve_baseline_growth(10.0, "BHL_nofb", "halo_ref", "MB_peebles", edd_cap=False)
    dm_ref_b10_c, _ = solve_baseline_growth(10.0, "BHL_nofb", "halo_ref", "MB_peebles", edd_cap=True)
    dm_s_b10_c, _ = solve_baseline_growth(10.0, "BHL_nofb", "halo_spik20", "MB_peebles", edd_cap=True)
    dm_s_b10_u, bl_s10 = solve_baseline_growth(10.0, "BHL_nofb", "halo_spik20", "MB_peebles", edd_cap=False)
    dm_ref_s300, _ = solve_baseline_growth(300.0, "SPH_coll", "halo_ref", "MB_peebles", edd_cap=False)
    dm_s_s300_c, _ = solve_baseline_growth(300.0, "SPH_coll", "halo_spik20", "MB_peebles", edd_cap=True)
    dm_r_s300_c, _ = solve_baseline_growth(300.0, "SPH_coll", "halo_rom08", "MB_peebles", edd_cap=True)
    assert abs(dm_ref_b10 - dm_ref_b10_c) / dm_ref_b10 < 1e-6 and not bl_r10
    assert bl_s10  # spik20 blows up uncapped at 10 Msun!
    assert 5000.0 < dm_s_b10_c / dm_ref_b10 < 6500.0
    assert 12000.0 < dm_s_s300_c / dm_ref_s300 < 25000.0
    assert abs(dm_r_s300_c - dm_s_s300_c) / dm_s_s300_c < 0.05  # rom08_euler matches spik20 to <5% when capped!

    # 6c. Verify halo_ref vs halo_spik20 (cap10) across full mass grid for BHL, SPH, ADAF, PR_23
    print("\n6c. Full-grid Halo Sensitivity Summary: halo_ref (uncapped) vs halo_spik20 (cap10) [proving halo_ref is conservative]:")
    for pres_s in ["BHL_nofb", "SPH_coll", "ADAF_001", "PR_23"]:
        parts = []
        for M_s in M_grid:
            d_ref = results_main[(pres_s, M_s)]["dm_hRef"]
            d_s, _ = solve_baseline_growth(M_s, pres_s, "halo_spik20", "MB_peebles", edd_cap=True)
            assert d_s >= d_ref * 0.99
            parts.append(f"{M_s:.0f}:ref={d_ref:.2e}/S10={d_s:.2e}")
        print(f"  {pres_s:8s}: " + " | ".join(parts))
    print("[PASS] Suite 6 passed.")

    # --------------------------------------------------------------------------
    # SUITE 7: GitHub Challenge #10195 Quantitative Audit (v^-3 vs v^-6)
    # --------------------------------------------------------------------------
    print("\n--- SUITE 7: GitHub Challenge #10195 Audit — Mass Accretion (v_a^-3) vs Luminosity (v_a^-6) ---")
    u_n, MB_w = get_mb_quad(64)
    gamma_E = 0.5772156649
    c_exact = math.log(2.0 * math.sqrt(2.0)) - 1.0 - 0.5 * gamma_E  # -0.248887
    eps_t = 1e-3
    I3_num = float(np.sum(MB_w * (u_n**2 + eps_t**2)**(-1.5))) / math.sqrt(2.0 / math.pi)
    I3_asy = math.log(1.0 / eps_t) + c_exact
    I6_num = float(np.sum(MB_w * (u_n**2 + eps_t**2)**(-3.0))) / math.sqrt(2.0 / math.pi)
    I6_asy = (math.pi / 16.0) / (eps_t**3)
    print(f"  Exact asymptotic constant c = {c_exact:.5f} | I3 err={100*abs(I3_num-I3_asy)/I3_num:.2f}%, I6 err={100*abs(I6_num-I6_asy)/I6_num:.2f}%")
    assert abs(I3_num - I3_asy) / I3_num < 0.01 and abs(I6_num - I6_asy) / I6_num < 0.01
    for M_c in [1.0, 30.0, 1000.0]:
        for z_c in [100.0, 30.0, 10.0]:
            cs = cs_of_T_xe(STD_T_OF_Z(z_c), STD_XE_OF_Z(z_c))
            vbc = v_bc_rms(z_c); sig_bc = vbc / math.sqrt(3.0)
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
            R_md = m3_dom / m3_std; R_L = m6_dom / m6_std
            ratio_asy = (16.0 / math.pi) * (cs**3) * (m6_std / m3_std) * max(math.log(sig_tot / cs) + c_exact, 0.0)
            assert R_md > R_L
            if z_c == 10.0 or M_c == 1.0 and z_c == 100.0:
                print(f"  M={M_c:4.0f}, z={z_c:3.0f}: mono_err={mono_err:.2e}, R_Md={R_md:.3e}, R_L={R_L:.3e}, "
                      f"R_Md/R_L={R_md/R_L:.2f}x (asy={ratio_asy:.2f}x)")
    print("[PASS] Suite 7 passed.")

    # --------------------------------------------------------------------------
    # SUITE 8: Numerical Convergence Audit (Fiducial vs High-Resolution Grid)
    # --------------------------------------------------------------------------
    print("\n--- SUITE 8: Numerical Convergence Audit (Fiducial vs High-Resolution Grid) ---")
    for pres in core_prescriptions:
        M_t = 100.0
        d_fid = results_main[(pres, M_t)]["dm_d"]
        rd_hi = run_pbh_dominated(M_t, 1.00, pres, gas_mode="cored_nfw",
                                  n_steps=280, n_vel=56, n_disc=35, n_cl_quad=44, n_rad=16)
        d_hi = (rd_hi[-1][1] - M_t) / M_t
        rel = abs(d_fid - d_hi) / max(d_hi, 1e-30)
        print(f"  {pres:9s} M=100: fid={d_fid:.5e}, hi-res={d_hi:.5e}, rel_diff={100*rel:.3f}%")
        assert rel < 0.01, f"Convergence check failed for {pres}: {100*rel:.2f}%"
    print("[PASS] Suite 8 passed.")

    elapsed = time.time() - T_START
    print("\n" + "=" * 94)
    print(f"ALL 8 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.2f} s")
    print("=" * 94)


if __name__ == "__main__":
    main()
