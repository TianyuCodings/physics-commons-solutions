#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-009304 (PC-9304) — Revision:
Escaping ionizing efficiency of UV-faint galaxies during reionization.

Reproduces all numerical bounds with full bright-anchor, UVLF, and emissivity
error propagation, Giovinazzo et al. (2026b) Table 1-2 inversion and uncertainty
replication, exact discrete and continuous counterexamples disproving any
distribution-free covariance bound from 16th-84th percentile half-widths,
catalog selection/skewness audits, dust-slope transformations, and unified
model comparisons using ONLY published equations, UVLFs, and observational
tables from opened primary sources.
"""

import os

# Single-threaded BLAS before importing numpy/scipy
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.stats import norm


# =============================================================================
# 1. Cosmology and Fundamental Constants (Planck 2018; Aghanim+20, Atek+26)
# =============================================================================
MPC_CM = 3.08567758149e24
PC_CM = 3.08567758149e18
C_LIGHT = 2.99792458e10      # cm s^-1
SIGMA_T = 6.6524587321e-25   # cm^2
G_CGS = 6.67430e-8           # cm^3 g^-1 s^-2
M_H = 1.6735575e-24          # g
ALPHA_B_1E4 = 2.577e-13      # cm^3 s^-1 at T = 10^4 K (Madau+24 / Wu+25)


def make_cosmo(name="Planck18"):
    if name == "Planck18":
        H0, Om, Ob, Yp = 67.66, 0.3111, 0.04897, 0.2454
    elif name == "G26":
        H0, Om, Ob, Yp = 70.0, 0.30, 0.045, 0.245
    else:
        raise ValueError(name)
    H0_s = H0 * 1.0e5 / MPC_CM
    rho_c = 3.0 * H0_s**2 / (8.0 * np.pi * G_CGS)
    Xp = 1.0 - Yp
    nH0_cm3 = Xp * Ob * rho_c / M_H
    nH0_Mpc3 = nH0_cm3 * (MPC_CM**3)
    chi = Yp / (4.0 * Xp)
    return {
        "name": name, "H0": H0, "H0_s": H0_s, "Om": Om, "Ol": 1.0 - Om,
        "Ob": Ob, "Yp": Yp, "Xp": Xp, "nH0_cm3": nH0_cm3,
        "nH0_Mpc3": nH0_Mpc3, "chi": chi,
    }


COSMO_P18 = make_cosmo("Planck18")
COSMO_G26 = make_cosmo("G26")


def H_of_z(z, c=COSMO_P18):
    return c["H0_s"] * np.sqrt(c["Om"] * (1.0 + z) ** 3 + c["Ol"])


def L_uv_cgs(M):
    """Rest-frame 1500 A monochromatic luminosity [erg s^-1 Hz^-1] from AB M_UV."""
    return (10.0 ** (-0.4 * (M + 48.60))) * 4.0 * np.pi * (10.0 * PC_CM) ** 2


# =============================================================================
# 2. Published UV Luminosity Functions & Uncertainties (opened primary sources)
# =============================================================================
# Giovinazzo+26b (arXiv:2607.22834) Table 1: DPL parameters (z = 5..15)
# Built from Bowler+20 (z=5-6), Atek+26 GLIMPSE (z=7), Chemerynska+26 GLIMPSE (z=9-15)
DPL_G26 = {
    5:  (-21.52, -3.52, -1.90, -5.37),
    6:  (-21.03, -3.52, -1.99, -4.92),
    7:  (-20.39, -3.48, -2.01, -3.89),
    8:  (-20.42, -3.70, -2.02, -3.96),
    9:  (-20.45, -3.93, -2.04, -4.03),
    10: (-20.49, -4.15, -2.06, -4.10),
    11: (-20.52, -4.38, -2.07, -4.17),
    12: (-20.55, -4.61, -2.09, -4.24),
    13: (-20.58, -4.83, -2.10, -4.31),
    14: (-20.61, -5.06, -2.12, -4.38),
    15: (-20.65, -5.29, -2.14, -4.45),
}

# Giovinazzo+26b (arXiv:2607.22834) Table 1: 1-sigma faint-end slope uncertainties
G26_SIG_ALPHA = {
    5: 0.08, 6: 0.08, 7: 0.08, 8: 0.08, 9: 0.075,
    10: 0.145, 11: 0.145, 12: 0.215, 13: 0.215, 14: 0.215, 15: 0.215,
}

# Giovinazzo+26b (arXiv:2607.22834) Table 2:
#   z: (log10_ndot, err_lo, err_hi, xHI, xHI_lo_GLIMPSE, xHI_hi_GLIMPSE)
G26_TAB2 = {
    5:  (51.12, 0.09, 0.09, 0.00, 0.00, 0.00),
    6:  (51.05, 0.09, 0.09, 0.00, 0.00, 0.14),
    7:  (50.83, 0.09, 0.09, 0.51, 0.12, 0.10),
    8:  (50.64, 0.09, 0.09, 0.76, 0.08, 0.06),
    9:  (50.47, 0.10, 0.09, 0.88, 0.06, 0.04),
    10: (50.27, 0.17, 0.17, 0.94, 0.04, 0.03),
    11: (50.10, 0.18, 0.20, 0.97, 0.03, 0.02),
    12: (49.88, 0.27, 0.32, 0.98, 0.02, 0.01),
    13: (49.70, 0.27, 0.33, 0.99, 0.01, 0.01),
    14: (49.41, 0.28, 0.34, 0.99, 0.01, 0.01),
    15: (49.30, 0.29, 0.35, 1.00, 0.00, 0.00),
}
G26_ZS_REF = np.array(sorted(G26_TAB2.keys()), dtype=float)
G26_SIG_SYM = np.array([0.5 * (G26_TAB2[int(z)][1] + G26_TAB2[int(z)][2]) for z in G26_ZS_REF])
G26_SIG_LO = np.array([G26_TAB2[int(z)][1] for z in G26_ZS_REF])
G26_SIG_HI = np.array([G26_TAB2[int(z)][2] for z in G26_ZS_REF])

# Independent hybrid UVLF set:
#   z = 4.9, 5.9, 7.9: Bouwens+21 (arXiv:2102.07775) Table 5 Schechter
#   z = 7.0:           Atek+26 (arXiv:2604.23823) Table 2 GLIMPSE Schechter (to M=-12)
#   z = 9, 10, 11, 13: Chemerynska+26 (arXiv:2509.24881) Table 2 GLIMPSE DPL
SCH_B21_A26 = {
    4.9: (-21.10, np.log10(0.79e-3), -1.74),
    5.9: (-20.93, np.log10(0.51e-3), -1.93),
    7.0: (-21.29, -3.68,             -1.98),
    7.9: (-20.93, np.log10(0.09e-3), -2.23),
}
DPL_C26 = {
    9.0:  (-20.30, -4.01, -2.01, -4.30),
    10.0: (-20.20, -4.19, -2.07, -4.31),
    11.0: (-20.80, -4.53, -2.10, -4.35),
    13.0: (-20.60, -4.70, -2.10, -4.00),
}


def phi_dpl(M, Ms, lps, alpha, beta):
    return (10.0 ** lps) / (
        10.0 ** (0.4 * (M - Ms) * (alpha + 1.0))
        + 10.0 ** (0.4 * (M - Ms) * (beta + 1.0))
    )


def phi_schechter(M, Ms, lps, alpha):
    x = 10.0 ** (0.4 * (Ms - M))
    return 0.4 * np.log(10.0) * (10.0 ** lps) * (x ** (alpha + 1.0)) * np.exp(-x)


# =============================================================================
# 3. Published UV-Slope and Dust-Attenuation Laws (Jecmen+26, Reddy+18, Meurer+99)
# =============================================================================
def beta_jecmen26(M):
    """Smooth double power law beta(M_UV) from Jecmen+26 (arXiv:2601.19995, Sec. 4.2)."""
    b0, Ms, n, a1, a2 = -2.45, -18.5, 11.5, 0.11, -0.01
    t1 = 10.0 ** (-0.4 * (M - Ms) * a1 * n)
    t2 = 10.0 ** (-0.4 * (M - Ms) * a2 * n)
    return b0 / ((t1 + t2) ** (1.0 / n))


def fesc_jecmen26_sdpl(M):
    """SDPL f_esc(M_UV) from Jecmen+26 (arXiv:2601.19995, Sec. 5.3)."""
    b0, Ms, n, a1, a2 = 0.39, -16.2, 0.91, 0.48, -0.51
    t1 = 10.0 ** (-0.4 * (M - Ms) * a1 * n)
    t2 = 10.0 ** (-0.4 * (M - Ms) * a2 * n)
    return np.minimum(1.0, b0 / ((t1 + t2) ** (1.0 / n)))


def A_uv_from_beta(beta, dust_law="none"):
    """
    UV dust attenuation A_1600 [mag] from UV continuum slope beta:
      - 'none':       A_UV = 0 (direct G26 / dust-free convention)
      - 'SMC':        Reddy+18 (arXiv:1705.09302, Table 3, BPASS 0.14 Z_sun): max(0, 1.07*beta + 2.79)
      - 'Meurer99':   Meurer+99 (astro-ph/9903054, Eq. 11):                   max(0, 1.99*beta + 4.43)
      - 'Calzetti18': Reddy+18 (arXiv:1705.09302, Table 3, BPASS 0.14 Z_sun): max(0, 2.13*beta + 5.57)
    """
    if dust_law == "none":
        return np.zeros_like(beta, dtype=float)
    if dust_law == "SMC":
        return np.maximum(0.0, 1.07 * beta + 2.79)
    if dust_law == "Meurer99":
        return np.maximum(0.0, 1.99 * beta + 4.43)
    if dust_law == "Calzetti18":
        return np.maximum(0.0, 2.13 * beta + 5.57)
    raise ValueError(dust_law)


_GL_X, _GL_W = np.polynomial.legendre.leggauss(64)


def gl_quad(func, a, b):
    """64-point Gauss-Legendre quadrature on [a, b], vectorized and warning-free."""
    mid = 0.5 * (a + b)
    half = 0.5 * (b - a)
    x = mid + half * _GL_X
    return float(half * np.sum(_GL_W * func(x)))


def compute_rho_uv_components(uvlf_set="G26", M_lim=-12.0, gamma=0.0,
                              dust_law="none", norm_shift_dex=0.0):
    """Compute bright (M <= -18) and faint (-18 < M <= M_lim) UV luminosity densities."""
    scale = 10.0 ** norm_shift_dex

    def integrand(M, phi_fn, is_faint):
        phi = phi_fn(M)
        L = L_uv_cgs(M)
        if dust_law != "none":
            A = A_uv_from_beta(beta_jecmen26(M), dust_law)
            L = L * (10.0 ** (0.4 * A))
        if is_faint and gamma != 0.0:
            L = L * (10.0 ** (gamma * (M + 18.0)))
        return phi * L * scale

    if uvlf_set == "G26":
        zs = np.array(sorted(DPL_G26.keys()), dtype=float)
        rb, rf = [], []
        for z in zs:
            p = DPL_G26[int(z)]
            pf = lambda M, p=p: phi_dpl(M, *p)
            rb.append(gl_quad(lambda M: integrand(M, pf, False), -24.0, -18.0))
            rf.append(gl_quad(lambda M: integrand(M, pf, True), -18.0, M_lim))
        return zs, np.array(rb), np.array(rf)

    if uvlf_set == "B21_A26_C26":
        zs = np.array([4.9, 5.9, 7.0, 7.9, 9.0, 10.0, 11.0, 13.0])
        rb, rf = [], []
        for z in zs:
            if z in SCH_B21_A26:
                p = SCH_B21_A26[z]
                pf = lambda M, p=p: phi_schechter(M, *p)
            else:
                p = DPL_C26[z]
                pf = lambda M, p=p: phi_dpl(M, *p)
            rb.append(gl_quad(lambda M: integrand(M, pf, False), -24.0, -18.0))
            rf.append(gl_quad(lambda M: integrand(M, pf, True), -18.0, M_lim))
        return zs, np.array(rb), np.array(rf)

    raise ValueError(uvlf_set)


def compute_g26_rhos_with_alpha_shift(z_int, d_alpha, M_lim=-12.0, gamma=0.0,
                                      dust_law="none", pivot_M=-19.5):
    """
    Perturb G26 DPL faint-end slope alpha -> alpha + d_alpha while holding
    phi(pivot_M) fixed, reflecting the strong phi*-alpha correlation fixed by
    bright-end counts.
    """
    Ms, lps, alp, bet = DPL_G26[z_int]
    p0 = phi_dpl(pivot_M, Ms, lps, alp, bet)
    p1 = phi_dpl(pivot_M, Ms, lps, alp + d_alpha, bet)
    lps_adj = lps + np.log10(p0 / p1)

    def ig(M, is_faint):
        L = L_uv_cgs(M)
        if dust_law != "none":
            L = L * (10.0 ** (0.4 * A_uv_from_beta(beta_jecmen26(M), dust_law)))
        if is_faint and gamma != 0.0:
            L = L * (10.0 ** (gamma * (M + 18.0)))
        return phi_dpl(M, Ms, lps_adj, alp + d_alpha, bet) * L

    rb = gl_quad(lambda M: ig(M, False), -24.0, -18.0)
    rf = gl_quad(lambda M: ig(M, True), -18.0, M_lim)
    return rb, rf


# =============================================================================
# 4. Reionization ODE Solvers (Reference solve_ivp + Validated Vectorized RK4)
# =============================================================================
CLUMPING_MODELS = ("C1", "LUMINA", "Madau24", "C3", "THESAN1", "C6.2", "C12")


def C_eff_model(z, Q, mode):
    if mode == "C1":
        return 1.0
    if mode == "LUMINA":
        return 2.811 * (max(Q, 1.0e-5) ** (1.0 - 0.863))
    if mode == "Madau24":
        return max(1.0, 9.25 - 7.21 * np.log10(1.0 + z))
    if mode == "C3":
        return 3.0
    if mode == "THESAN1":
        return 3.568 * (max(Q, 1.0e-5) ** (1.0 - 0.830))
    if mode == "C6.2":
        return 6.2
    if mode == "C12":
        return 12.0
    raise ValueError(mode)


def solve_reionization_from_ndot(z_nodes, ndot_nodes, C_mode="C3",
                                 cosmo=COSMO_P18, z_init=15.0, z_end=4.9):
    """Reference high-accuracy scipy solve_ivp integrator."""
    log_ndot_nodes = np.log10(np.maximum(ndot_nodes, 1.0e30))

    def ndot_of_z(z):
        if z <= z_nodes[-1] and z >= z_nodes[0]:
            val = np.interp(z, z_nodes, log_ndot_nodes)
        elif z > z_nodes[-1]:
            slope = (log_ndot_nodes[-1] - log_ndot_nodes[-2]) / (z_nodes[-1] - z_nodes[-2])
            val = log_ndot_nodes[-1] + slope * (z - z_nodes[-1])
        else:
            slope = (log_ndot_nodes[1] - log_ndot_nodes[0]) / (z_nodes[1] - z_nodes[0])
            val = log_ndot_nodes[0] + slope * (z - z_nodes[0])
        return 10.0 ** val

    def dQdz(z, y):
        Q = min(max(y[0], 0.0), 1.0)
        src = ndot_of_z(z) / cosmo["nH0_Mpc3"]
        trec_inv = (
            C_eff_model(z, Q, C_mode)
            * ALPHA_B_1E4
            * (1.0 + cosmo["chi"])
            * cosmo["nH0_cm3"]
            * ((1.0 + z) ** 3)
        )
        dQdt = src - Q * trec_inv
        return [-dQdt / (H_of_z(z, cosmo) * (1.0 + z))]

    z_eval = np.linspace(z_init, z_end, 1011)
    sol = solve_ivp(dQdz, [z_init, z_end], [0.0], t_eval=z_eval, rtol=1e-7, atol=1e-9)
    Q_arr = np.clip(sol.y[0], 0.0, 1.0)
    z_asc = z_eval[::-1]
    Q_asc = Q_arr[::-1]

    pref = C_LIGHT * SIGMA_T * cosmo["nH0_cm3"]
    tau_low = gl_quad(
        lambda z: pref * (1.0 + 2.0 * cosmo["chi"]) * ((1.0 + z) ** 2 / H_of_z(z, cosmo)),
        0.0, 3.5,
    )
    tau_mid = gl_quad(
        lambda z: pref * (1.0 + 1.0 * cosmo["chi"]) * ((1.0 + z) ** 2 / H_of_z(z, cosmo)),
        3.5, z_end,
    )
    integrand_hi = (
        pref * (1.0 + 1.0 * cosmo["chi"])
        * ((1.0 + z_asc) ** 2 / H_of_z(z_asc, cosmo))
        * Q_asc
    )
    tau = tau_low + tau_mid + float(np.trapezoid(integrand_hi, z_asc))

    def xHI_at(z0):
        return float(1.0 - np.interp(z0, z_asc, Q_asc))

    z50 = float(np.interp(0.50, Q_arr, z_eval)) if Q_arr[-1] >= 0.50 else np.nan
    z99 = float(np.interp(0.99, Q_arr, z_eval)) if Q_arr[-1] >= 0.99 else np.nan
    return {
        "tau": tau, "z50": z50, "z99": z99,
        "x53": xHI_at(5.3), "x55": xHI_at(5.5), "x58": xHI_at(5.8),
        "x59": xHI_at(5.9), "x60": xHI_at(6.0), "x70": xHI_at(7.0),
        "x80": xHI_at(8.0), "x84": xHI_at(8.41), "x90": xHI_at(9.0),
        "x10": xHI_at(10.0), "x11": xHI_at(11.0),
        "lnd50": float(np.log10(ndot_of_z(5.0))),
        "lnd55": float(np.log10(ndot_of_z(5.5))),
        "lnd58": float(np.log10(ndot_of_z(5.8))),
        "lnd60": float(np.log10(ndot_of_z(6.0))),
        "lnd70": float(np.log10(ndot_of_z(7.0))),
    }


# Vectorized RK4 solver for fast profile-likelihood and Monte Carlo propagation
Z_INIT_V, Z_END_V, N_STEPS_V = 15.0, 4.9, 505  # dz = 0.02
Z_DESC_V = np.linspace(Z_INIT_V, Z_END_V, N_STEPS_V + 1)
DZ_V = (Z_INIT_V - Z_END_V) / N_STEPS_V
Z_HALF_V = Z_DESC_V[:-1] - 0.5 * DZ_V
Z_ASC_V = Z_DESC_V[::-1]


def _make_cosmo_cache(cosmo):
    Hz_d = H_of_z(Z_DESC_V, cosmo)
    Hz_h = H_of_z(Z_HALF_V, cosmo)
    Hz_a = H_of_z(Z_ASC_V, cosmo)
    pref = C_LIGHT * SIGMA_T * cosmo["nH0_cm3"]
    tau_low = gl_quad(
        lambda z: pref * (1.0 + 2.0 * cosmo["chi"]) * ((1.0 + z) ** 2 / H_of_z(z, cosmo)),
        0.0, 3.5,
    )
    tau_mid = gl_quad(
        lambda z: pref * (1.0 + 1.0 * cosmo["chi"]) * ((1.0 + z) ** 2 / H_of_z(z, cosmo)),
        3.5, Z_END_V,
    )
    tau_w = pref * (1.0 + 1.0 * cosmo["chi"]) * ((1.0 + Z_ASC_V) ** 2 / Hz_a)
    trap_w = np.full_like(Z_ASC_V, DZ_V)
    trap_w[0] *= 0.5
    trap_w[-1] *= 0.5
    return {
        "cosmo": cosmo,
        "dt_d": 1.0 / (Hz_d * (1.0 + Z_DESC_V)),
        "dt_h": 1.0 / (Hz_h * (1.0 + Z_HALF_V)),
        "tb_d": ALPHA_B_1E4 * (1.0 + cosmo["chi"]) * cosmo["nH0_cm3"] * ((1.0 + Z_DESC_V) ** 3),
        "tb_h": ALPHA_B_1E4 * (1.0 + cosmo["chi"]) * cosmo["nH0_cm3"] * ((1.0 + Z_HALF_V) ** 3),
        "tau_base": tau_low + tau_mid,
        "tau_tw": tau_w * trap_w,
    }


CA_P18 = _make_cosmo_cache(COSMO_P18)


def _interp_log_ndot_batch(z_nodes, lnd_batch, z_eval):
    M = lnd_batch.shape[0]
    out = np.empty((M, len(z_eval)), dtype=float)
    for j, z in enumerate(z_eval):
        if z <= z_nodes[0]:
            t = (z - z_nodes[0]) / (z_nodes[1] - z_nodes[0])
            out[:, j] = lnd_batch[:, 0] + t * (lnd_batch[:, 1] - lnd_batch[:, 0])
        elif z >= z_nodes[-1]:
            t = (z - z_nodes[-1]) / (z_nodes[-1] - z_nodes[-2])
            out[:, j] = lnd_batch[:, -1] + t * (lnd_batch[:, -1] - lnd_batch[:, -2])
        else:
            k = int(np.searchsorted(z_nodes, z) - 1)
            t = (z - z_nodes[k]) / (z_nodes[k + 1] - z_nodes[k])
            out[:, j] = lnd_batch[:, k] + t * (lnd_batch[:, k + 1] - lnd_batch[:, k])
    return out


def solve_batch(z_nodes, lnd_batch, C_mode="C3", ca=CA_P18):
    """Vectorized RK4 solver over M simultaneous reionization histories."""
    M = lnd_batch.shape[0]
    lnd_d = _interp_log_ndot_batch(z_nodes, lnd_batch, Z_DESC_V)
    lnd_h = _interp_log_ndot_batch(z_nodes, lnd_batch, Z_HALF_V)
    inv_nH0 = 1.0 / ca["cosmo"]["nH0_Mpc3"]
    src_d = (10.0 ** lnd_d) * inv_nH0
    src_h = (10.0 ** lnd_h) * inv_nH0
    dt_d, dt_h = ca["dt_d"], ca["dt_h"]
    tb_d, tb_h = ca["tb_d"], ca["tb_h"]

    if C_mode in ("C1", "C3", "C6.2", "C12"):
        cval = {"C1": 1.0, "C3": 3.0, "C6.2": 6.2, "C12": 12.0}[C_mode]
        rd, rh, q_dep = cval * tb_d, cval * tb_h, False
    elif C_mode == "Madau24":
        rd = np.maximum(1.0, 9.25 - 7.21 * np.log10(1.0 + Z_DESC_V)) * tb_d
        rh = np.maximum(1.0, 9.25 - 7.21 * np.log10(1.0 + Z_HALF_V)) * tb_h
        q_dep = False
    elif C_mode == "LUMINA":
        A_c, p_c, q_dep = 2.811, 1.0 - 0.863, True
    elif C_mode == "THESAN1":
        A_c, p_c, q_dep = 3.568, 1.0 - 0.830, True
    else:
        raise ValueError(C_mode)

    Q = np.zeros((M, N_STEPS_V + 1), dtype=float)
    q = np.zeros(M, dtype=float)
    for i in range(N_STEPS_V):
        if not q_dep:
            k1 = (src_d[:, i] - q * rd[i]) * dt_d[i]
            q2 = np.clip(q + 0.5 * DZ_V * k1, 0.0, 1.0)
            k2 = (src_h[:, i] - q2 * rh[i]) * dt_h[i]
            q3 = np.clip(q + 0.5 * DZ_V * k2, 0.0, 1.0)
            k3 = (src_h[:, i] - q3 * rh[i]) * dt_h[i]
            q4 = np.clip(q + DZ_V * k3, 0.0, 1.0)
            k4 = (src_d[:, i + 1] - q4 * rd[i + 1]) * dt_d[i + 1]
        else:
            k1 = (src_d[:, i] - q * (A_c * np.maximum(q, 1e-5) ** p_c) * tb_d[i]) * dt_d[i]
            q2 = np.clip(q + 0.5 * DZ_V * k1, 0.0, 1.0)
            k2 = (src_h[:, i] - q2 * (A_c * np.maximum(q2, 1e-5) ** p_c) * tb_h[i]) * dt_h[i]
            q3 = np.clip(q + 0.5 * DZ_V * k2, 0.0, 1.0)
            k3 = (src_h[:, i] - q3 * (A_c * np.maximum(q3, 1e-5) ** p_c) * tb_h[i]) * dt_h[i]
            q4 = np.clip(q + DZ_V * k3, 0.0, 1.0)
            k4 = (src_d[:, i + 1] - q4 * (A_c * np.maximum(q4, 1e-5) ** p_c) * tb_d[i + 1]) * dt_d[i + 1]
        q = np.clip(q + (DZ_V / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4), 0.0, 1.0)
        Q[:, i + 1] = q

    Q_asc = Q[:, ::-1]
    tau = ca["tau_base"] + Q_asc @ ca["tau_tw"]

    def xat(z0):
        pos = (z0 - Z_END_V) / DZ_V
        idx = int(np.floor(pos))
        frac = pos - idx
        if idx >= N_STEPS_V:
            return 1.0 - Q_asc[:, -1]
        return 1.0 - ((1.0 - frac) * Q_asc[:, idx] + frac * Q_asc[:, idx + 1])

    lnd_obs = _interp_log_ndot_batch(z_nodes, lnd_batch, np.array([5.0, 5.5, 5.8, 6.0, 7.0]))
    return {
        "tau": tau,
        "x53": xat(5.3), "x55": xat(5.5), "x58": xat(5.8),
        "x59": xat(5.9), "x60": xat(6.0), "x70": xat(7.0),
        "x80": xat(8.0), "x84": xat(8.41), "x90": xat(9.0),
        "x10": xat(10.0), "x11": xat(11.0),
        "lnd50": lnd_obs[:, 0], "lnd55": lnd_obs[:, 1],
        "lnd58": lnd_obs[:, 2], "lnd60": lnd_obs[:, 3], "lnd70": lnd_obs[:, 4],
    }


def joint_chi2_batch(res):
    """
    Joint 11-observable asymmetric-Gaussian chi^2 against published measurements:
      - Planck 2018 tau_CMB = 0.0544 +/- 0.0073 (arXiv:1807.06209)
      - Kageura+25 (arXiv:2501.05834, Table 4) x_HI at z = 5.90, 6.96, 8.41, 11.00
      - Gaikwad+23 (arXiv:2304.02038, Table 3) x_HI at z = 5.5, 5.8, 6.0 & ndot at z = 5.0, 5.5, 6.0
    """
    def asym(val, obs, sh, sl):
        d = val - obs
        s = np.where(d >= 0.0, sh, sl)
        return (d / s) ** 2

    c2 = ((res["tau"] - 0.0544) / 0.0073) ** 2
    c2 += asym(res["x59"], 0.17, 0.23, 0.16)
    c2 += asym(res["x70"], 0.63, 0.18, 0.28)
    c2 += asym(res["x84"], 0.79, 0.13, 0.21)
    c2 += asym(res["x11"], 0.88, 0.11, 0.13)
    c2 += asym(res["x55"], 0.0072, 0.0273, 0.0035)
    c2 += asym(res["x58"], 0.0936, 0.0618, 0.0639)
    c2 += asym(res["x60"], 0.1744, 0.0925, 0.1089)
    c2 += asym(10.0 ** (res["lnd50"] - 51.0), 0.563, 0.352, 0.207)
    c2 += asym(10.0 ** (res["lnd55"] - 51.0), 0.587, 0.417, 0.149)
    c2 += asym(10.0 ** (res["lnd60"] - 51.0), 0.701, 0.357, 0.191)
    return c2


def run_piecewise_model(log10_Xi_bright, gamma, M_lim=-12.0, C_mode="C3",
                        uvlf_set="G26", dust_law="none", eta_z=0.0,
                        z_piv=7.0, norm_shift_dex=0.0, cosmo=COSMO_P18):
    zs, rb, rf = compute_rho_uv_components(
        uvlf_set=uvlf_set, M_lim=M_lim, gamma=gamma,
        dust_law=dust_law, norm_shift_dex=norm_shift_dex,
    )
    ndot = (rb + rf) * (10.0 ** (log10_Xi_bright + eta_z * (zs - z_piv)))
    return solve_reionization_from_ndot(zs, ndot, C_mode=C_mode, cosmo=cosmo)


def solve_bracket(fn, lo, hi):
    flo, fhi = fn(lo), fn(hi)
    if np.isnan(flo) or np.isnan(fhi) or flo * fhi > 0.0:
        return np.nan
    return float(brentq(fn, lo, hi, xtol=1e-4))


def sample_split_normal(med, sig_hi, sig_lo, size, rng):
    """Two-piece normal matching median and asymmetric +/-1sigma intervals."""
    u = rng.standard_normal(size)
    return np.where(u >= 0.0, med + sig_hi * u, med + sig_lo * u)


# =============================================================================
# 5. Main Verification Routines
# =============================================================================
def main():
    t0 = time.perf_counter()
    print("=" * 88)
    print("PC-009304 VERIFICATION SUITE (REVISION) — ESCAPING IONIZING EFFICIENCY OF UV-FAINT GALAXIES")
    print("=" * 88)

    # -------------------------------------------------------------------------
    # SECTION 1: Inversion & Uncertainty Replication of Giovinazzo+26b & Atek+26
    # -------------------------------------------------------------------------
    print("\n[SECTION 1] GIOVINAZZO+26b (2607.22834) TABLE 1-2 INVERSION, ERROR BANDS & ATEK+26 UVLF")
    zs_g26, rb13, rf13 = compute_rho_uv_components("G26", M_lim=-13.0, gamma=0.0, dust_law="none")
    _, rb12, rf12 = compute_rho_uv_components("G26", M_lim=-12.0, gamma=0.0, dust_law="none")
    ratios_5_13 = []
    print(f"  {'z':>2} | {'log rho(<-13)':>13} | {'log ndot(T2)':>17} | {'log(ndot/rho)':>13} | {'f_ft(-13)':>9} | {'f_ft(-12)':>9}")
    for i, z in enumerate(zs_g26):
        zi = int(z)
        lrho13 = np.log10(rb13[i] + rf13[i])
        lnd_pub, elo, ehi = G26_TAB2[zi][0], G26_TAB2[zi][1], G26_TAB2[zi][2]
        diff = lnd_pub - lrho13
        ff13 = rf13[i] / (rb13[i] + rf13[i])
        ff12 = rf12[i] / (rb12[i] + rf12[i])
        if 5 <= zi <= 13:
            ratios_5_13.append(diff)
        print(f"  {zi:2d} | {lrho13:13.3f} | {lnd_pub:5.2f} (+{ehi:.2f}/-{elo:.2f}) | {diff:13.3f} | {ff13:9.3f} | {ff12:9.3f}")
    g26_mean = float(np.mean(ratios_5_13))
    g26_std = float(np.std(ratios_5_13, ddof=1))
    g26_factorized = np.log10(0.10) + 25.45
    g26_cov_boost = g26_mean - g26_factorized
    Xi_tot = 10.0 ** g26_mean
    lXi_strong = np.log10(0.87 * Xi_tot / 0.20)
    lXi_weak = np.log10(0.13 * Xi_tot / 0.80)
    print(f"  Recovered G26 arithmetic mean log10<xi_ion f_esc> (z=5..13): {g26_mean:.3f} +/- {g26_std:.3f}")
    print(f"  G26 factorized mean (0.10 * 10^25.45):                      {g26_factorized:.3f}")
    print(f"  Joint vs factorized offset (positive cov + Jensen boost):   +{g26_cov_boost:.3f} dex ({10**g26_cov_boost:.2f}x)")
    print(f"  Two-cloud decomposition (20% -> 87%): log10<Xi>_strong = {lXi_strong:.2f}, log10<Xi>_weak = {lXi_weak:.2f}")
    assert abs(g26_mean - 24.630) < 0.015
    assert abs(g26_cov_boost - 0.180) < 0.015

    # Replication of G26 Table 2 central values AND +/-1sigma uncertainty band
    nd_t2_med = np.array([10.0 ** G26_TAB2[int(z)][0] for z in zs_g26])
    nd_t2_lo = np.array([10.0 ** (G26_TAB2[int(z)][0] - G26_TAB2[int(z)][1]) for z in zs_g26])
    nd_t2_hi = np.array([10.0 ** (G26_TAB2[int(z)][0] + G26_TAB2[int(z)][2]) for z in zs_g26])
    for cname, cosmo in [("Planck18", COSMO_P18), ("G26", COSMO_G26)]:
        rm = solve_reionization_from_ndot(zs_g26, nd_t2_med, C_mode="C3", cosmo=cosmo)
        rl = solve_reionization_from_ndot(zs_g26, nd_t2_lo, C_mode="C3", cosmo=cosmo)
        rh = solve_reionization_from_ndot(zs_g26, nd_t2_hi, C_mode="C3", cosmo=cosmo)
        print(f"  G26 Table 2 replication ({cname}, C=3, M_lim=-13, Table 2 ndot +/-1sigma):")
        for zi, k in [(6, "x60"), (7, "x70"), (8, "x80"), (9, "x90"), (10, "x10")]:
            pub = G26_TAB2[zi]
            print(f"    z={zi:2d}: x_HI = {rm[k]:.2f} (+{rl[k]-rm[k]:.2f}/-{rm[k]-rh[k]:.2f}) | pub: {pub[3]:.2f} (+{pub[5]:.2f}/-{pub[4]:.2f})")
        print(f"    tau_CMB = {rm['tau']:.4f} [{rl['tau']:.4f}, {rh['tau']:.4f}], z99 = {rm['z99']:.2f} [{rl['z99']:.2f}, {rh['z99']:.2f}]")
        assert abs(rm["x70"] - 0.51) < 0.02
        assert abs(rm["x80"] - 0.76) < 0.02
        assert abs(rm["x90"] - 0.88) < 0.02
        assert rl["x60"] > 0.10, "Table 2 -1sig ndot must reproduce x_HI(6) > 0.05 (pub +0.14)"

    # Atek+26 (2604.23823) Table 2 z~7 Schechter UVLF check
    a26_fn = lambda M: phi_schechter(M, -21.29, -3.68, -1.98) * L_uv_cgs(M)
    rho_a26_12 = gl_quad(a26_fn, -25.0, -12.0)
    rho_a26_13 = gl_quad(a26_fn, -25.0, -13.0)
    rho_a26_17 = gl_quad(a26_fn, -25.0, -17.0)
    rho_a26_18 = gl_quad(a26_fn, -25.0, -18.0)
    print(f"  Atek+26 z~7 Schechter: log10 rho_UV(<-12)={np.log10(rho_a26_12):.3f} (pub: 26.34 +/- 0.09), "
          f"(<-13)={np.log10(rho_a26_13):.3f}, (<-17)={np.log10(rho_a26_17):.3f} (pub: 25.95), (<-18)={np.log10(rho_a26_18):.3f}")
    print(f"  Atek+26 z~7 faint fraction (-18..-12): {(rho_a26_12 - rho_a26_18)/rho_a26_12:.3f}; (-18..-13): {(rho_a26_13 - rho_a26_18)/rho_a26_13:.3f}")
    assert abs(np.log10(rho_a26_12) - 26.34) < 0.01

    # Validate vectorized RK4 against reference solve_ivp across all 7 clumping models
    lnd_val = np.log10((rb12 + rf12) * 10.0 ** 24.63)[None, :]
    for cm in CLUMPING_MODELS:
        r_ref = solve_reionization_from_ndot(zs_g26, 10.0 ** lnd_val[0], C_mode=cm)
        r_vec = solve_batch(zs_g26, lnd_val, C_mode=cm)
        assert abs(r_ref["tau"] - r_vec["tau"][0]) < 3e-4, f"{cm} tau mismatch"
        assert abs(r_ref["x60"] - r_vec["x60"][0]) < 6e-4, f"{cm} x60 mismatch"
        assert abs(r_ref["x70"] - r_vec["x70"][0]) < 6e-4, f"{cm} x70 mismatch"
    print("  Vectorized RK4 solver validated against scipy solve_ivp (<6e-4 across all 7 clumping models).")

    # -------------------------------------------------------------------------
    # SECTION 2: PILLAR 1A — Clumping-Independent Ly-alpha Forest Bounds (Full Propagation)
    # -------------------------------------------------------------------------
    print("\n[SECTION 2] PILLAR 1A: CLUMPING-INDEPENDENT Ly-ALPHA FOREST BOUNDS (z = 5.0-6.0, M_lim = -12)")
    G23_NDOT = [
        (5.0, 0.563, 0.352, 0.207),
        (5.5, 0.587, 0.417, 0.149),
        (5.8, 0.609, 0.420, 0.141),
        (6.0, 0.701, 0.357, 0.191),
    ]
    B21_NDOT = [
        (5.1, 0.00, 0.16, 0.17),
        (6.0, 0.54, 0.43, 0.31),
    ]

    # 2A. Analytic log-space comparison & deterministic Monte Carlo (N = 200,000)
    rng = np.random.default_rng(202609304)
    N_MC = 200000

    # Tier comparison for G26 DPL (M_lim=-12, dust=none):
    #   Tier 0: Fixed anchor+UVLF (0.00 dex) — observational emissivity error only
    #   Tier 1: G26 Table 2 combined 1-sigma (0.09 dex) — published UVLF + bright-anchor posterior
    #   Tier 1b: Explicit decomposed UVLF (sigma_alpha=0.08, sigma_br=0.04) + anchor stat (0.03) -> total ~0.107 dex
    #   Tier 2: G26 Table 2 (0.09) + H-alpha/SED anchor systematic (0.05) -> 0.103 dex
    #   Tier 3: G26 Table 2 (0.09) + broad bright-anchor systematic (0.10) -> 0.135 dex
    print("\n  [2A] Full Error Propagation on R_fb (G26 DPL, M_lim = -12, dust = none, N_MC = 200,000):")
    print(f"  {'Error budget':<28} | {'Probe & z':<10} | {'R_fb(med)':>9} | {'84% (+1s)':>9} | {'95% UL':>8} | {'97.7%(+2s)':>10} | {'P(R>=1)':>8} | {'Z(flat)':>7}")
    p1a_summary = {}
    for tier_lbl, sig_tot in [
        ("Fixed anchor+UVLF (0.00)", 0.00),
        ("G26 Tab2 total (0.09)", 0.09),
        ("G26 T2 + Ha/SED (0.103)", float(np.hypot(0.09, 0.05))),
        ("G26 T2 + broad sys (0.135)", float(np.hypot(0.09, 0.10))),
    ]:
        for z_obs, med51, sp51, sm51 in G23_NDOT:
            rb_z = 10.0 ** np.interp(z_obs, zs_g26, np.log10(rb12))
            rf_z = 10.0 ** np.interp(z_obs, zs_g26, np.log10(rf12))
            nd_obs = np.maximum(sample_split_normal(med51, sp51, sm51, N_MC, rng), 1e-3) * 1e51
            scale = 10.0 ** rng.normal(0.0, sig_tot, N_MC)
            xb = 10.0 ** 24.63
            R_fb = (nd_obs - rb_z * xb * scale) / (rf_z * xb * scale)
            q50, q84, q95, q977 = np.percentile(R_fb, [50.0, 84.134, 95.0, 97.725])
            p_ge1 = float(np.mean(R_fb >= 1.0))
            Z_fl = float(norm.isf(p_ge1))
            p1a_summary[(tier_lbl, f"G23_{z_obs:.1f}")] = (q50, q84, q95, q977, p_ge1, Z_fl)
            print(f"  {tier_lbl:<28} | G23 z={z_obs:<4.1f} | {q50:+9.2f} | {q84:+9.2f} | {q95:+8.2f} | {q977:+10.2f} | {p_ge1:8.4f} | {Z_fl:+6.2f}s")
        for z_obs, lmed, lsp, lsm in B21_NDOT:
            rb_z = 10.0 ** np.interp(z_obs, zs_g26, np.log10(rb12))
            rf_z = 10.0 ** np.interp(z_obs, zs_g26, np.log10(rf12))
            nd_obs = 10.0 ** (51.0 + sample_split_normal(lmed, lsp, lsm, N_MC, rng))
            scale = 10.0 ** rng.normal(0.0, sig_tot, N_MC)
            xb = 10.0 ** 24.63
            R_fb = (nd_obs - rb_z * xb * scale) / (rf_z * xb * scale)
            q50, q84, q95, q977 = np.percentile(R_fb, [50.0, 84.134, 95.0, 97.725])
            p_ge1 = float(np.mean(R_fb >= 1.0))
            Z_fl = float(norm.isf(p_ge1))
            p1a_summary[(tier_lbl, f"B21_{z_obs:.1f}")] = (q50, q84, q95, q977, p_ge1, Z_fl)
            print(f"  {tier_lbl:<28} | B21 z={z_obs:<4.1f} | {q50:+9.2f} | {q84:+9.2f} | {q95:+8.2f} | {q977:+10.2f} | {p_ge1:8.4f} | {Z_fl:+6.2f}s")

    # Assert flat persistence is NOT rejected at >=2 sigma at z=6.0 in ANY error budget (even fixed!)
    assert p1a_summary[("G26 Tab2 total (0.09)", "G23_6.0")][5] < 1.5
    assert p1a_summary[("G26 Tab2 total (0.09)", "G23_6.0")][3] > 1.35  # +2sig UL allows flat (1.0)
    assert p1a_summary[("G26 Tab2 total (0.09)", "G23_6.0")][2] > 1.15  # 95% UL allows flat (1.0)
    # Assert strong faint-end brightening (R_fb >= 2.0) IS ruled out at >2 sigma at z=6.0
    assert p1a_summary[("G26 Tab2 total (0.09)", "G23_6.0")][3] < 1.60

    # Analytic log-space cross-check at z=6.0 (M_lim=-12 and M_lim=-13)
    lnd_flat12_6 = np.log10((rb12[1] + rf12[1]) * 10.0 ** 24.63)
    lnd_flat13_6 = G26_TAB2[6][0]
    lnd_g23_6 = np.log10(0.701e51)
    sig_g23_6_hi = np.log10(1.058e51) - lnd_g23_6
    Z_ana_12 = (lnd_flat12_6 - lnd_g23_6) / np.hypot(0.09, sig_g23_6_hi)
    Z_ana_13 = (lnd_flat13_6 - lnd_g23_6) / np.hypot(0.09, sig_g23_6_hi)
    print(f"\n  Analytic log-space quadrature cross-check at z=6.0 (G23 vs G26 flat +/-0.09 dex):")
    print(f"    M_lim=-13: log ndot_flat={lnd_flat13_6:.3f} vs G23={lnd_g23_6:.3f} (+{sig_g23_6_hi:.3f}) -> Z = {Z_ana_13:.2f} sigma")
    print(f"    M_lim=-12: log ndot_flat={lnd_flat12_6:.3f} vs G23={lnd_g23_6:.3f} (+{sig_g23_6_hi:.3f}) -> Z = {Z_ana_12:.2f} sigma")
    assert Z_ana_13 < 1.1 and Z_ana_12 < 1.4

    # 2B. Explicit decomposed UVLF (sigma_alpha=0.08, sigma_br=0.04) + anchor (0.03) + dust laws at z=6.0 & 5.0
    print("\n  [2B] Decomposed UVLF (sigma_alpha=0.08, sigma_br=0.04) + Anchor (0.03) Across Dust Laws & Anchors:")
    print(f"  {'Dust law':<10} | {'Probe & z':<10} | {'Anchor':<11} | {'sig_tot':>7} | {'R_fb(med)':>9} | {'84% (+1s)':>9} | {'95% UL':>8} | {'97.7%(+2s)':>10} | {'P(R>=1)':>8} | {'Z(flat)':>7}")
    da_grid = np.linspace(-0.35, 0.35, 29)
    r84_by_dust = {}
    for dl in ("none", "Meurer99", "SMC", "Calzetti18"):
        lrb6_g, lrf6_g, lrb5_g, lrf5_g = [], [], [], []
        for da in da_grid:
            rb5, rf5 = compute_g26_rhos_with_alpha_shift(5, da, -12.0, 0.0, dl)
            rb6, rf6 = compute_g26_rhos_with_alpha_shift(6, da, -12.0, 0.0, dl)
            lrb5_g.append(np.log10(rb5)); lrf5_g.append(np.log10(rf5))
            lrb6_g.append(np.log10(rb6)); lrf6_g.append(np.log10(rf6))
        lrb5_g, lrf5_g = np.array(lrb5_g), np.array(lrf5_g)
        lrb6_g, lrf6_g = np.array(lrb6_g), np.array(lrf6_g)

        for z_obs, med51, sp51, sm51, lrb_g, lrf_g in [
            (6.0, 0.701, 0.357, 0.191, lrb6_g, lrf6_g),
            (5.0, 0.563, 0.352, 0.207, lrb5_g, lrf5_g),
        ]:
            if dl == "Calzetti18" and z_obs == 5.0:
                continue
            anchors = [("G26 24.63", 24.63)]
            if dl == "none" and z_obs == 6.0:
                anchors += [("G26-zevol", 24.63 - 0.09), ("Fact 24.45", 24.45)]
            elif dl == "none" and z_obs == 5.0:
                anchors += [("G26-zevol", 24.63 - 0.18)]
            for aname, lxb in anchors:
                da_s = rng.normal(0.0, 0.08, N_MC)
                d_br = rng.normal(0.0, 0.04, N_MC)
                d_anc = rng.normal(0.0, 0.03, N_MC)
                rb_s = 10.0 ** (np.interp(da_s, da_grid, lrb_g) + d_br)
                rf_s = 10.0 ** (np.interp(da_s, da_grid, lrf_g) + d_br)
                xb_s = 10.0 ** (lxb + d_anc)
                nd_obs = np.maximum(sample_split_normal(med51, sp51, sm51, N_MC, rng), 1e-3) * 1e51
                R_fb = (nd_obs - rb_s * xb_s) / (rf_s * xb_s)
                q50, q84, q95, q977 = np.percentile(R_fb, [50.0, 84.134, 95.0, 97.725])
                p_ge1 = float(np.mean(R_fb >= 1.0))
                Z_fl = float(norm.isf(p_ge1)) if 0.0 < p_ge1 < 1.0 else (5.0 if p_ge1 == 0.0 else -5.0)
                sig_eff = float(np.std(np.log10((rb_s + rf_s) * xb_s)))
                if z_obs == 6.0 and aname == "G26 24.63":
                    r84_by_dust[dl] = q84
                print(f"  {dl:<10} | G23 z={z_obs:<4.1f} | {aname:<11} | {sig_eff:7.3f} | {q50:+9.2f} | {q84:+9.2f} | {q95:+8.2f} | {q977:+10.2f} | {p_ge1:8.4f} | {Z_fl:+6.2f}s")

    # Assert dust-tightening monotonicity even with full error propagation
    assert r84_by_dust["none"] > r84_by_dust["Meurer99"] > r84_by_dust["SMC"] > r84_by_dust["Calzetti18"]

    # UVLF cross-consistency at z=6.0 (B21+A26+C26 vs G26, fixed anchor+UVLF baseline)
    zs_h, rb_h, rf_h = compute_rho_uv_components("B21_A26_C26", M_lim=-12.0, gamma=0.0, dust_law="none")
    rb6_h = 10.0 ** np.interp(6.0, zs_h, np.log10(rb_h))
    rf6_h = 10.0 ** np.interp(6.0, zs_h, np.log10(rf_h))
    r1s_g26_fix = (1.058e51 - rb12[1] * 10**24.63) / (rf12[1] * 10**24.63)
    r1s_hyb_fix = (1.058e51 - rb6_h * 10**24.63) / (rf6_h * 10**24.63)
    print(f"  UVLF cross-check at z=6.0 (fixed anchor, G23 +1sig): B21+A26+C26 R_fb={r1s_hyb_fix:.3f} vs G26 {r1s_g26_fix:.3f}")
    assert abs(r1s_hyb_fix - r1s_g26_fix) < 0.02

    # -------------------------------------------------------------------------
    # SECTION 3: PILLAR 1B — Reionization-History Bounds with Full Error Propagation
    # -------------------------------------------------------------------------
    print("\n[SECTION 3] PILLAR 1B: FULL ERROR-PROPAGATED REIONIZATION-HISTORY BOUNDS ON gamma")

    def run_profile_table(uvlf_set, M_lim=-12.0, extra_anc=0.0, dust_law="none"):
        gg = np.linspace(-0.55, 0.35, 91)  # dg = 0.01
        uu_with0 = np.linspace(-3.5, 3.5, 71)  # du = 0.10 (includes exact u=0 at idx 35)
        zs = None
        lrtot = []
        for g in gg:
            zs, rb, rf = compute_rho_uv_components(uvlf_set=uvlf_set, M_lim=M_lim, gamma=g, dust_law=dust_law)
            lrtot.append(np.log10(rb + rf))
        lrtot = np.array(lrtot)
        sig_z = np.hypot(np.interp(zs, G26_ZS_REF, G26_SIG_SYM), extra_anc)
        Ng, Nu, Nz = len(gg), len(uu_with0), len(zs)
        lnd_flat = (lrtot[:, None, :] + 24.63 + uu_with0[None, :, None] * sig_z[None, None, :]).reshape(Ng * Nu, Nz)
        iu0 = int(np.argmin(np.abs(uu_with0)))
        assert abs(uu_with0[iu0]) < 1e-12
        ig_zero = int(np.argmin(np.abs(gg)))
        assert abs(gg[ig_zero]) < 1e-12
        print(f"\n  === Profile & Marginalized Likelihood: UVLF={uvlf_set}, M_lim={M_lim:.1f}, extra_anc={extra_anc:.2f} (sig(6)={np.interp(6.0, zs, sig_z):.3f} dex) ===")
        print(f"  {'Clump':<7} | {'g_best(u=0)':>11} | {'dc2(0|u=0)':>10} | {'g_best(prof)':>12} | {'dc2(0|prof)':>11} | {'Z(g=0)':>6} | {'95% CI (prof)':>17} | {'95% UL (marg)':>13} | {'P(g>=0)':>7}")
        out = {}
        # Trapezoidal integration weights over uu_with0 for Bayesian marginalization
        du_w = np.zeros_like(uu_with0)
        du_w[0] = 0.5 * (uu_with0[1] - uu_with0[0])
        du_w[-1] = 0.5 * (uu_with0[-1] - uu_with0[-2])
        du_w[1:-1] = 0.5 * (uu_with0[2:] - uu_with0[:-2])
        for cm in CLUMPING_MODELS:
            res = solve_batch(zs, lnd_flat, C_mode=cm)
            c2_tot = joint_chi2_batch(res).reshape(Ng, Nu) + (uu_with0[None, :] ** 2)
            c2_u0 = c2_tot[:, iu0]
            ig0 = int(np.argmin(c2_u0))
            dc2_u0 = float(c2_u0[ig_zero] - c2_u0[ig0])
            c2_prof = np.min(c2_tot, axis=1)
            igp = int(np.argmin(c2_prof))
            dc2_prof = float(c2_prof[ig_zero] - c2_prof[igp])
            z_prof = float(np.sqrt(max(0.0, dc2_prof)))
            in95 = gg[c2_prof - c2_prof[igp] <= 3.841]
            ci_lo, ci_hi = float(in95[0]), float(in95[-1])
            post = np.sum(np.exp(-0.5 * (c2_tot - np.min(c2_tot))) * du_w[None, :], axis=1)
            post /= np.sum(post)
            ul95 = float(np.interp(0.95, np.cumsum(post), gg))
            p_ge0 = float(np.sum(post[gg >= 0.0]))
            out[cm] = (float(gg[igp]), dc2_prof, z_prof, ci_lo, ci_hi, ul95, p_ge0)
            print(f"  {cm:<7} | {gg[ig0]:+11.3f} | {dc2_u0:10.2f} | {gg[igp]:+12.3f} | {dc2_prof:11.2f} | {z_prof:6.2f} | [{ci_lo:+.3f}, {ci_hi:+.3f}] | {ul95:+13.3f} | {p_ge0:7.4f}")
        return out

    prof_g26_12 = run_profile_table("G26", M_lim=-12.0, extra_anc=0.00)
    prof_g26_13 = run_profile_table("G26", M_lim=-13.0, extra_anc=0.00)
    prof_g26_12_05 = run_profile_table("G26", M_lim=-12.0, extra_anc=0.05)
    prof_g26_12_10 = run_profile_table("G26", M_lim=-12.0, extra_anc=0.10)
    prof_hyb_12 = run_profile_table("B21_A26_C26", M_lim=-12.0, extra_anc=0.00)

    # Assert key honest conclusions:
    # (1) At M_lim=-13 (G26 baseline), ALL RHD models allow flat persistence within <1.6 sigma
    for cm in ("LUMINA", "Madau24", "C3", "THESAN1"):
        assert prof_g26_13[cm][2] < 1.60 and prof_g26_13[cm][4] >= 0.02
    # (2) At M_lim=-12 with 0.05 dex H-alpha/SED anchor systematic, ALL RHD models allow flat within <1.85 sigma
    for cm in ("LUMINA", "Madau24", "C3", "THESAN1"):
        assert prof_g26_12_05[cm][2] < 1.85 and prof_g26_12_05[cm][4] >= 0.0
    # (3) Even at C=12 with broad 0.10 dex extra systematic, steep rising slopes (gamma > +0.16) are excluded
    assert prof_g26_12_10["C12"][4] <= 0.16

    # 3B. Direct Monte Carlo for flat persistence (gamma=0): x_HI(6) quantiles & P(x_HI(6) >= 0.05)
    print("\n  [3B] Direct Monte Carlo for Flat Persistence (gamma=0, N=5000 draws of G26 Table 2 sigma(z)):")
    u_mc = rng.standard_normal(5000)
    for uvlf_set, M_lim in [("G26", -13.0), ("G26", -12.0), ("B21_A26_C26", -12.0)]:
        zs_u, rb_u, rf_u = compute_rho_uv_components(uvlf_set, M_lim, 0.0)
        sz_u = np.interp(zs_u, G26_ZS_REF, G26_SIG_SYM)
        lnd_mc = np.log10(rb_u + rf_u)[None, :] + 24.63 + u_mc[:, None] * sz_u[None, :]
        print(f"    --- Flat (gamma=0): UVLF={uvlf_set}, M_lim={M_lim:.1f} ---")
        print(f"    {'Clump':<7} | {'x6 med':>6} | {'x6 84%':>6} | {'x6 95%':>6} | {'x6 97.7%':>8} | {'P(x6>=.05)':>10} | {'tau med':>7} | {'tau 97.7%':>9}")
        for cm in CLUMPING_MODELS:
            r = solve_batch(zs_u, lnd_mc, C_mode=cm)
            q50, q84, q95, q977 = np.percentile(r["x60"], [50.0, 84.134, 95.0, 97.725])
            p05 = float(np.mean(r["x60"] >= 0.05))
            t50, t977 = np.percentile(r["tau"], [50.0, 97.725])
            print(f"    {cm:<7} | {q50:6.3f} | {q84:6.3f} | {q95:6.3f} | {q977:8.3f} | {p05:10.4f} | {t50:7.4f} | {t977:9.4f}")
            if uvlf_set == "G26" and M_lim == -13.0 and cm == "C3":
                assert q84 > 0.10 and p05 > 0.20  # Consistent with G26 Table 2 x_HI(6) = 0.00 (+0.14)
            if uvlf_set == "G26" and M_lim == -12.0 and cm in ("LUMINA", "Madau24", "C3", "THESAN1"):
                assert p05 > 0.05 and q95 > 0.07  # Flat persistence remains allowed within 2 sigma!

    # 3C. Propagated Individual Boundary Bounds (u=0 vs u=-1,-2,+2 sigma of G26 Table 2)
    # Vectorized over a dense gamma grid (dg=0.005) + exact linear root interpolation (<0.001 precision!)
    print("\n  [3C] Propagated Individual Observational Boundary Bounds on gamma (M_lim=-12, dust=none, G26 Tab 2 sigma(z)):")

    def find_root_monotone(g_arr, y_arr, target):
        d = y_arr - target
        idx = np.where(d[:-1] * d[1:] <= 0.0)[0]
        if len(idx) == 0:
            return np.nan
        k = int(idx[0])
        if d[k] == d[k + 1]:
            return float(g_arr[k])
        return float(g_arr[k] + (g_arr[k + 1] - g_arr[k]) * (-d[k]) / (d[k + 1] - d[k]))

    g_bnd_grid = np.linspace(-1.5, 0.6, 211)  # dg = 0.01 (interpolated to <0.0005!)
    u_bnd_list = np.array([0.0, -1.0, -2.0, +2.0])
    for uvlf_set in ("G26", "B21_A26_C26"):
        zs_u = None
        lr_g = []
        for g in g_bnd_grid:
            zs_u, rb_g, rf_g = compute_rho_uv_components(uvlf_set, -12.0, g)
            lr_g.append(np.log10(rb_g + rf_g))
        lr_g = np.array(lr_g)
        sz_u = np.interp(zs_u, G26_ZS_REF, G26_SIG_SYM)
        lnd_bnd = (lr_g[:, None, :] + 24.63 + u_bnd_list[None, :, None] * sz_u[None, None, :]).reshape(-1, len(zs_u))
        print(f"    --- UVLF = {uvlf_set}, M_lim = -12 ---")
        print(f"    {'Clump':<7} | {'x6(u=0)':>8} | {'x6(u=-1)':>8} | {'x6(u=-2)':>8} | {'x7(u=0)':>8} | {'x7(u=-2)':>8} | {'tau(u=0)':>8} | {'tau(u=-2)':>9} | {'x53(u=0)':>8} | {'x53(u=+2)':>9}")
        for cm in CLUMPING_MODELS:
            rbnd = solve_batch(zs_u, lnd_bnd, C_mode=cm)
            x6m = rbnd["x60"].reshape(len(g_bnd_grid), 4)
            x7m = rbnd["x70"].reshape(len(g_bnd_grid), 4)
            tm = rbnd["tau"].reshape(len(g_bnd_grid), 4)
            x53m = rbnd["x53"].reshape(len(g_bnd_grid), 4)
            gx0 = find_root_monotone(g_bnd_grid, x6m[:, 0], 0.05)
            gx1 = find_root_monotone(g_bnd_grid, x6m[:, 1], 0.05)
            gx2 = find_root_monotone(g_bnd_grid, x6m[:, 2], 0.05)
            gx70 = find_root_monotone(g_bnd_grid, x7m[:, 0], 0.25)
            gx72 = find_root_monotone(g_bnd_grid, x7m[:, 2], 0.25)
            gt0 = find_root_monotone(g_bnd_grid, tm[:, 0], 0.0690)
            gt2 = find_root_monotone(g_bnd_grid, tm[:, 2], 0.0690)
            gm0 = find_root_monotone(g_bnd_grid, x53m[:, 0], 0.05)
            gm2 = find_root_monotone(g_bnd_grid, x53m[:, 3], 0.05)
            fmt = lambda v, w=8: f"{v:+{w}.3f}" if not np.isnan(v) else f"{'<-1.5':>{w}}"
            print(f"    {cm:<7} | {fmt(gx0)} | {fmt(gx1)} | {fmt(gx2)} | {fmt(gx70)} | {fmt(gx72)} | {fmt(gt0)} | {fmt(gt2,9)} | {fmt(gm0)} | {fmt(gm2,9)}")
            if uvlf_set == "G26" and cm in ("LUMINA", "Madau24", "C3", "THESAN1"):
                assert gx0 < -0.05 and gx2 > 0.02  # Negative at u=0, positive (allows flat) at u=-2
            if cm == "C12":
                assert gx2 < 0.14 and gt2 < 0.30 and gm2 > -0.22

    # 3D. 2D Independent (faint-end slope alpha, bright-norm+anchor) Cross-Check (G26, M_lim=-12)
    print("\n  [3D] 2D Independent (faint-end slope sigma_alpha + bright-norm/anchor 0.05 dex) Cross-Check (G26, M_lim=-12):")
    gg2 = np.linspace(-0.46, 0.24, 36)  # step 0.02, includes exact 0.00!
    ua_g = np.linspace(-2.5, 2.5, 11)
    un_g = np.linspace(-2.5, 2.5, 11)
    lrtot_2d = np.zeros((len(gg2), len(ua_g), len(zs_g26)))
    for ig, g in enumerate(gg2):
        for ia, ua in enumerate(ua_g):
            for iz, z in enumerate(zs_g26):
                zi = int(z)
                rb, rf = compute_g26_rhos_with_alpha_shift(zi, ua * G26_SIG_ALPHA[zi], -12.0, g, "none")
                lrtot_2d[ig, ia, iz] = np.log10(rb + rf)
    lnd_3d = (lrtot_2d[:, :, None, :] + 24.63 + un_g[None, None, :, None] * 0.05).reshape(-1, len(zs_g26))
    ig0_2 = int(np.argmin(np.abs(gg2)))
    assert abs(gg2[ig0_2]) < 1e-12
    for cm in ("LUMINA", "C3", "THESAN1", "C6.2"):
        r = solve_batch(zs_g26, lnd_3d, C_mode=cm)
        c2_3d = joint_chi2_batch(r).reshape(len(gg2), len(ua_g), len(un_g)) + ua_g[None, :, None]**2 + un_g[None, None, :]**2
        c2_p = np.min(c2_3d, axis=(1, 2))
        igp = int(np.argmin(c2_p))
        dc2 = float(c2_p[ig0_2] - c2_p[igp])
        in95 = gg2[c2_p - c2_p[igp] <= 3.841]
        print(f"    {cm:<7}: g_best={gg2[igp]:+.2f}, dc2(g=0)={dc2:5.2f} ({np.sqrt(max(0,dc2)):.2f}s), 95% CI=[{in95[0]:+.2f}, {in95[-1]:+.2f}]")
        assert np.sqrt(max(0.0, dc2)) < 2.20

    # 3E. Sensitivity Sweeps (vectorized over gamma grid for speed!)
    print("\n  [3E] Sensitivity Sweeps (G26 DPL unless noted, central u=0 reference + sigma context):")
    g_sw = np.linspace(-1.2, 0.8, 201)
    print("    (a) Faint-end limit M_lim sweep (u=0):")
    for M_lim in (-15.0, -13.0, -12.0, -10.0):
        lr_sw = np.array([np.log10(sum(compute_rho_uv_components("G26", M_lim, g)[1:])) for g in g_sw]) + 24.63
        vals = []
        for cm in ("LUMINA", "C3", "C6.2", "C12"):
            rsw = solve_batch(zs_g26, lr_sw, C_mode=cm)
            gx6 = find_root_monotone(g_sw, rsw["x60"], 0.05)
            gtau = find_root_monotone(g_sw, rsw["tau"], 0.0690)
            vals.append(f"{cm}: x6<={gx6:+.3f}/tau<={gtau:+.3f}")
        print(f"      M_lim={M_lim:5.1f}: " + " | ".join(vals))

    print("    (b) Dust-consistency sweep in ODE (M_lim=-12, u=0 vs u=-2sigma):")
    for dl in ("none", "Meurer99", "SMC", "Calzetti18"):
        lr_sw = np.array([np.log10(sum(compute_rho_uv_components("G26", -12.0, g, dust_law=dl)[1:])) for g in g_sw])
        lnd_2 = np.vstack([lr_sw + 24.63, lr_sw + 24.63 - 2.0 * G26_SIG_SYM[None, :]])
        vals = []
        for cm in ("LUMINA", "C3", "C6.2"):
            rsw = solve_batch(zs_g26, lnd_2, C_mode=cm)
            gx0 = find_root_monotone(g_sw, rsw["x60"][:len(g_sw)], 0.05)
            gx2 = find_root_monotone(g_sw, rsw["x60"][len(g_sw):], 0.05)
            s0 = f"{gx0:+.3f}" if not np.isnan(gx0) else "br<0.05"
            s2 = f"{gx2:+.3f}" if not np.isnan(gx2) else "br<0.05"
            vals.append(f"{cm}: u=0:{s0} / u=-2s:{s2}")
        print(f"      dust={dl:<10s}: " + " | ".join(vals))

    print("    (c) Critical anchor log10 Xi_bright^crit for flat (gamma=0, x_HI(6)=0.05, M_lim=-12, dust=none):")
    lx_sw = np.linspace(23.8, 25.2, 281)
    for uvlf_set in ("G26", "B21_A26_C26"):
        zs_u, rb_u, rf_u = compute_rho_uv_components(uvlf_set, -12.0, 0.0)
        lnd_lx = np.log10(rb_u + rf_u)[None, :] + lx_sw[:, None]
        outs = []
        for cm in ("LUMINA", "Madau24", "C3", "THESAN1", "C6.2", "C12"):
            rlx = solve_batch(zs_u, lnd_lx, C_mode=cm)
            lxb_c = find_root_monotone(lx_sw, rlx["x60"], 0.05)
            d_sig = (24.63 - lxb_c) / 0.09
            outs.append(f"{cm}:{lxb_c:.3f} ({d_sig:+.2f}s)")
        print(f"      {uvlf_set:<11s}: " + ", ".join(outs))

    print("    (d) Redshift-evolution sweep eta_z (z_piv=7.0, M_lim=-12, G26 DPL, u=0):")
    lr_g0 = np.array([np.log10(sum(compute_rho_uv_components("G26", -12.0, g)[1:])) for g in g_sw]) + 24.63
    for eta_z in (0.00, 0.05, 0.09, 0.15):
        lnd_e = lr_g0 + eta_z * (zs_g26[None, :] - 7.0)
        vals = []
        for cm in ("LUMINA", "C3", "C6.2"):
            re_s = solve_batch(zs_g26, lnd_e, C_mode=cm)
            gx6 = find_root_monotone(g_sw, re_s["x60"], 0.05)
            gtau = find_root_monotone(g_sw, re_s["tau"], 0.0690)
            vals.append(f"{cm}: x6<={gx6:+.3f}/tau<={gtau:+.3f}")
        print(f"      eta_z={eta_z:+.2f}: " + " | ".join(vals))

    print("    (e) UVLF normalization (-0.13 Atek+26 rollover, +/-0.09 dex) & Heinrich+Hu (2021) tau<=0.0748:")
    for dnorm in (-0.13, -0.09, 0.0, +0.09):
        lnd_n = lr_g0 + dnorm
        rl_n = solve_batch(zs_g26, lnd_n, C_mode="LUMINA")
        r3_n = solve_batch(zs_g26, lnd_n, C_mode="C3")
        gx6_l = find_root_monotone(g_sw, rl_n["x60"], 0.05)
        gx6_3 = find_root_monotone(g_sw, r3_n["x60"], 0.05)
        gtau_hh = find_root_monotone(g_sw, r3_n["tau"], 0.0748)
        print(f"      dlog(rho_UV)={dnorm:+.2f}: LUMINA g_max(x6)={gx6_l:+.3f}, C3 g_max(x6)={gx6_3:+.3f}, C3 g_max(tau_HH21<=0.0748)={gtau_hh:+.3f}")

    # -------------------------------------------------------------------------
    # SECTION 4: PILLAR 2 — Quantile Half-Width Counterexample, Catalog & Dust Audits
    # -------------------------------------------------------------------------
    print("\n[SECTION 4] PILLAR 2: QUANTILE HALF-WIDTH COUNTEREXAMPLE, CATALOG AUDITS & DUST TRANSFORMATION")

    # 4A. Exact counterexample disproving any distribution-free covariance bound from 16th-84th half-widths
    # Summerfield+26 (arXiv:2606.14671, Fig. 1 & Sec. 3.1) report bin-averaged 16th-84th percentile half-widths
    # (0.829 dex for f_esc, 0.628 dex for Ndot_esc), NOT standard deviations sqrt(Var).
    X_v, X_p = np.array([-0.5, 0.5]), np.array([0.5, 0.5])
    Y_v, Y_p = np.array([-1.0, 0.0, 1.0]), np.array([0.2, 0.6, 0.2])

    def disc_q(vals, probs, q):
        idx = np.argsort(vals)
        v, p = vals[idx], probs[idx]
        return float(v[np.searchsorted(np.cumsum(p), q, side="left")])

    S_map = {}
    for xv, xp in zip(X_v, X_p):
        for yv, yp in zip(Y_v, Y_p):
            sv = round(xv + yv, 10)
            S_map[sv] = S_map.get(sv, 0.0) + xp * yp
    S_v = np.array(sorted(S_map.keys()))
    S_p = np.array([S_map[k] for k in S_v])

    var_X = float(np.sum(X_p * X_v**2) - np.sum(X_p * X_v)**2)
    var_Y = float(np.sum(Y_p * Y_v**2) - np.sum(Y_p * Y_v)**2)
    var_S = float(np.sum(S_p * S_v**2) - np.sum(S_p * S_v)**2)
    cov_XY = 0.5 * (var_S - var_X - var_Y)
    h68_Y = 0.5 * (disc_q(Y_v, Y_p, 0.84) - disc_q(Y_v, Y_p, 0.16))
    h68_S = 0.5 * (disc_q(S_v, S_p, 0.84) - disc_q(S_v, S_p, 0.16))

    # Smooth continuous Gaussian-mixture perturbation (unique quantiles under all definitions, Cov=0 exactly)
    eps = 0.02
    gmm_q = lambda q, mv, pv, sd: float(brentq(lambda x: float(np.sum(pv * norm.cdf((x - mv) / sd))) - q, -5.0, 5.0))
    h68_Yc = 0.5 * (gmm_q(0.84, Y_v, Y_p, eps) - gmm_q(0.16, Y_v, Y_p, eps))
    h68_Sc = 0.5 * (gmm_q(0.84, S_v, S_p, np.sqrt(2.0) * eps) - gmm_q(0.16, S_v, S_p, np.sqrt(2.0) * eps))

    # Scaled continuous example with STRICTLY POSITIVE covariance Cov(X,Y) = c^2 > 0
    a_sc = 0.829 / h68_Yc
    c_pos = 0.10
    sd_Yp = np.hypot(a_sc * eps, c_pos)
    sd_Sp = np.hypot(np.sqrt(2.0) * a_sc * eps, 2.0 * c_pos)
    h68_Yp = 0.5 * (gmm_q(0.84, a_sc * Y_v, Y_p, sd_Yp) - gmm_q(0.16, a_sc * Y_v, Y_p, sd_Yp))
    h68_Sp = 0.5 * (gmm_q(0.84, a_sc * S_v, S_p, sd_Sp) - gmm_q(0.16, a_sc * S_v, S_p, sd_Sp))

    print("  4A. Withdrawal of Section 4A covariance bound — exact counterexamples for 16th-84th half-widths:")
    print(f"      Discrete (independent X=+/-0.5, Y=-1,0,+1 [0.2,0.6,0.2]): Cov(X,Y)={cov_XY:.4f}, Var(Y)={var_Y:.2f}, Var(X+Y)={var_S:.2f}")
    print(f"        -> h_68(Y) = {h68_Y:.4f}, h_68(X+Y) = {h68_S:.4f} < h_68(Y) despite zero covariance!")
    print(f"      Smooth continuous GMM (eps={eps}, Cov=0 exactly): h_68(Y) = {h68_Yc:.4f}, h_68(X+Y) = {h68_Sc:.4f} < h_68(Y)!")
    print(f"      Smooth continuous POSITIVE covariance (Cov=+{c_pos**2:.4f} > 0): h_68(Y) = {h68_Yp:.4f}, h_68(X+Y) = {h68_Sp:.4f} < h_68(Y)!")
    assert abs(cov_XY) < 1e-12 and h68_S == 0.5 and h68_Y == 1.0 and h68_S < h68_Y
    assert h68_Sc < h68_Yc and h68_Sp < h68_Yp

    # 4B. Saxena+24 (2306.04536) Tables 2 & 4 direct audit (N=17 JADES LAEs)
    sax_data = [
        (-18.75, 25.59, 0.08), (-17.00, 25.66, 0.03), (-18.49, 25.78, 0.02),
        (-18.79, 25.69, 0.04), (-20.15, 25.32, 0.07), (-18.67, 25.42, 0.06),
        (-19.72, 25.65, 0.01), (-18.84, 25.19, 0.06), (-18.61, 25.51, 0.06),
        (-17.95, 25.65, 0.03), (-20.59, 25.45, 0.10), (-18.86, 25.49, 0.16),
        (-18.77, 25.51, 0.80), (-18.83, 25.61, 0.04), (-19.96, 25.83, 0.02),
        (-18.97, 25.31, 0.38), (-19.76, 25.40, 0.14),
    ]
    M_sax = np.array([r[0] for r in sax_data])
    lxi0_sax = np.array([r[1] for r in sax_data])
    f_sax = np.array([r[2] for r in sax_data])
    xi_corr_sax = (10.0 ** lxi0_sax) / (1.0 - f_sax)
    prod_sax = xi_corr_sax * f_sax
    lprod_sax = np.log10(prod_sax)
    r_raw = float(np.corrcoef(lxi0_sax, np.log10(f_sax))[0, 1])
    mask_no13607 = f_sax < 0.5
    r_raw_no13607 = float(np.corrcoef(lxi0_sax[mask_no13607], np.log10(f_sax[mask_no13607]))[0, 1])
    frac_13607 = float(prod_sax[~mask_no13607].sum() / prod_sax.sum())
    lmean_sax = float(np.log10(np.mean(prod_sax)))
    lmean_sax_no = float(np.log10(np.mean(prod_sax[mask_no13607])))
    lgeom_sax = float(np.mean(lprod_sax))
    lmed_sax = float(np.median(lprod_sax))
    lfact_sax = float(np.log10(np.mean(xi_corr_sax) * np.mean(f_sax)))
    slope_sax, _ = np.polyfit(M_sax, lprod_sax, 1)
    print(f"\n  4B. Saxena+24 (2306.04536, N=17, Tables 2 & 4) direct audit:")
    print(f"      r(log xi_0, log f_esc) = {r_raw:+.3f} ({r_raw_no13607:+.3f} ex. ID 13607)")
    print(f"      log10<xi_corr*f_esc> = {lmean_sax:.3f} (ID 13607 share: {100*frac_13607:.1f}%; ex. ID 13607: {lmean_sax_no:.3f})")
    print(f"      Factorized log10(<xi_corr><f_esc>) = {lfact_sax:.3f}, geom mean = {lgeom_sax:.3f}, median = {lmed_sax:.3f}")
    print(f"      Arithmetic vs median offset = +{lmean_sax - lmed_sax:.3f} dex; OLS slope = {slope_sax:+.4f} dex/mag")
    assert abs(r_raw - (-0.582)) < 0.005
    assert abs(frac_13607 - 0.7424) < 0.005

    # 4C. Jecmen+26 (2601.19995, Table 4) mean/median skewness
    j26_bins = [
        ("[-21,-19)", -19.6, 0.08, 0.05),
        ("[-19,-17)", -17.9, 0.14, 0.09),
        ("[-17,-15)", -16.5, 0.18, 0.10),
        ("[-15,-13)", -14.4, 0.11, 0.09),
    ]
    print("\n  4C. Jecmen+26 (2601.19995, Table 4) mean/median f_esc ratios:")
    for lbl, Mc, mn, md in j26_bins:
        print(f"      {lbl} (M={Mc:.1f}): mean={mn:.2f}, median={md:.2f}, mean/median={mn/md:.2f}x")

    # 4D. Dust-attenuation slope transformation on Summerfield+26
    boost_tz = 0.5 * np.log(10.0) * (0.725 ** 2)
    print(f"\n  4D. Dust-attenuation slope transformation on Summerfield+26 (z=7, lognormal boost +{boost_tz:.4f} dex = {10**boost_tz:.2f}x):")
    print(f"      {'Model':<11} | {'Dust law':<10} | {'slope[-21,-18]':>14} | {'slope[-18,-12]':>14} | {'logXi(-20)':>10} | {'logXi(-18)':>10} | {'logXi(-12)':>10}")
    for mname, b_sl, z_sl in [("THESAN-ZOOM", -0.670, 0.28), ("JWST-RF", -0.6197, 0.30)]:
        for dl in ("none", "SMC", "Meurer99", "Calzetti18"):
            def lXi_int(M):
                lN = b_sl * (M + 20.0) + z_sl * np.log10(8.0 / 7.0) + 52.84 + boost_tz
                lL = np.log10(L_uv_cgs(M))
                A = A_uv_from_beta(beta_jecmen26(M), dl)
                return lN - lL - 0.4 * A
            sl_br = (lXi_int(-18.0) - lXi_int(-21.0)) / 3.0
            sl_ft = (lXi_int(-12.0) - lXi_int(-18.0)) / 6.0
            print(f"      {mname:<11} | {dl:<10} | {sl_br:+14.3f} | {sl_ft:+14.3f} | {lXi_int(-20.0):10.2f} | {lXi_int(-18.0):10.2f} | {lXi_int(-12.0):10.2f}")
            if mname == "JWST-RF" and dl == "Calzetti18":
                assert abs(sl_br - (-0.090)) < 0.005
                assert sl_ft < -0.22

    # 4E. Korber+26 (2601.19989, Table D.1) direct N=51 H-beta xi_ion,0 selection-bias audit
    k26_data = [
        (7.9235, -20.11, 6.29),  (6.4890, -17.93, 5.17),  (6.1738, -17.19, 2.14),
        (6.1757, -18.53, 1.18),  (7.5492, -19.15, 9.93),  (6.4367, -18.62, 4.30),
        (6.2252, -18.96, 4.07),  (6.4388, -17.53, 1.76),  (6.4380, -19.39, 4.78),
        (6.1124, -19.23, 6.71),  (6.4175, -16.59, 1.05),  (6.2238, -16.45, 1.37),
        (6.2199, -17.49, 3.97),  (6.2199, -18.27, 3.98),  (6.2208, -18.77, 2.62),
        (6.5588, -19.09, 6.67),  (6.2222, -16.97, 1.14),  (6.5491, -17.22, 2.43),
        (6.5110, -16.39, 0.40),  (6.5175, -17.90, 2.49),  (6.0600, -18.91, 13.86),
        (6.5060, -16.74, 1.29),  (6.5049, -18.33, 2.63),  (6.5211, -16.69, 2.61),
        (6.1081, -17.87, 7.16),  (7.5686, -18.76, 5.08),  (6.1571, -16.35, 0.83),
        (6.1074, -19.17, 7.81),  (6.1075, -19.18, 2.63),  (6.0027, -17.97, 0.94),
        (6.1063, -20.16, 14.16), (6.0296, -15.32, 0.28),  (6.2025, -15.88, 0.67),
        (6.1044, -19.81, 20.76), (6.1096, -15.36, 0.35),  (6.2117, -17.78, 1.24),
        (7.7668, -18.02, 1.71),  (6.2075, -17.91, 0.36),  (6.5932, -18.68, 1.74),
        (6.2242, -17.50, 1.09),  (6.2064, -17.09, 1.25),  (6.4940, -16.58, 1.45),
        (6.4150, -16.05, 2.03),  (6.2220, -17.95, 4.19),  (6.5361, -15.93, 0.12),
        (6.5221, -15.88, 0.95),  (6.8526, -18.52, 6.87),  (6.4427, -16.84, 3.36),
        (6.0014, -14.63, 0.32),  (6.0647, -15.39, 10.23), (8.6354, -17.85, 0.09),
    ]
    c_Hb = 1.37e-12 / 2.86
    M_k26, lxi_k26 = [], []
    for zk, Mk, fhb19 in k26_data:
        dc_cm = gl_quad(lambda zz: C_LIGHT / H_of_z(zz, COSMO_P18), 0.0, zk)
        dL_cm = (1.0 + zk) * dc_cm
        L_Hb = 4.0 * np.pi * (dL_cm ** 2) * (fhb19 * 1.0e-19)
        M_k26.append(Mk)
        lxi_k26.append(np.log10((L_Hb / c_Hb) / L_uv_cgs(Mk)))
    M_k26 = np.array(M_k26)
    lxi_k26 = np.array(lxi_k26)
    sl_k26, _ = np.polyfit(M_k26, lxi_k26, 1)
    mask_k26_clean = lxi_k26 < 26.8
    sl_k26_clean, _ = np.polyfit(M_k26[mask_k26_clean], lxi_k26[mask_k26_clean], 1)
    med_br_k26 = float(np.median(lxi_k26[M_k26 <= -18.0]))
    med_ft_k26 = float(np.median(lxi_k26[M_k26 > -18.0]))
    print(f"\n  4E. Korber+26 (2601.19989, Table D.1, N={len(k26_data)}) H-beta Case-B xi_ion,0 selection-bias audit:")
    print(f"      OLS d(log10 xi_ion,0)/dM_UV = {sl_k26:+.3f} dex/mag (all N=51), {sl_k26_clean:+.3f} dex/mag (ex. ID 54637)")
    print(f"      Median log10 xi_ion,0: bright (M<=-18, N={int(np.sum(M_k26<=-18))}) = {med_br_k26:.2f}; faint (M>-18, N={int(np.sum(M_k26>-18))}) = {med_ft_k26:.2f}")
    assert sl_k26 > 0.10 and sl_k26_clean > 0.05

    # -------------------------------------------------------------------------
    # SECTION 5: PILLAR 3 — Unified Confrontation of 9 Published Models (Fixed & Profiled)
    # -------------------------------------------------------------------------
    print("\n[SECTION 5] PILLAR 3: UNIFIED CONFRONTATION OF 9 PUBLISHED MODELS (G26 DPL, M_lim = -12)")
    # Note: The previously included 'Jecmen+26 SDPL + Cov (-0.337 dex)' variant is withdrawn
    # along with the Section 4A quantile-covariance bound.
    models = [
        ("G26 flat (24.63)",         lambda M, z: 10.0 ** 24.63),
        ("G26 flat + zevol (+0.09)", lambda M, z: 10.0 ** (24.63 + 0.09 * (z - 7.0))),
        ("Jecmen+26 SDPL * S24b",    lambda M, z: fesc_jecmen26_sdpl(M) * (10.0 ** (-0.03 * M + 24.88))),
        ("Jecmen+26 const 14%",      lambda M, z: 0.14 * (10.0 ** (-0.03 * M + 24.88))),
        ("Chisholm+22(J26 beta)",    lambda M, z: 4.0e21 * (10.0 ** (-1.2 * beta_jecmen26(M)))),
        ("THESAN-ZOOM (Eq 7+8)",     lambda M, z: (10.0 ** (-0.670*(M+20.0) + 0.28*np.log10((1.0+z)/7.0) + 52.84 + boost_tz)) / L_uv_cgs(M)),
        ("JWST-RF (Eq 6+8)",         lambda M, z: (10.0 ** (-0.6197*(M+20.0) + 0.30*np.log10((1.0+z)/7.0) + 52.84 + boost_tz)) / L_uv_cgs(M)),
        ("Wu+25 Model 1 (24.39)",    lambda M, z: 10.0 ** 24.39),
        ("Wu+25 Model 2 (powerlaw)", lambda M, z: np.minimum(1.0, 1.91e-4 * (10.0 ** (0.62 * (M + 21.0)))) * (10.0 ** 25.39)),
    ]

    # Effective z=7 bright vs faint diagnostics
    p7 = DPL_G26[7]
    pf7 = lambda M: phi_dpl(M, *p7)
    rho_b7 = gl_quad(lambda M: pf7(M) * L_uv_cgs(M), -24.0, -18.0)
    rho_f7 = gl_quad(lambda M: pf7(M) * L_uv_cgs(M), -18.0, -12.0)
    print("\n  Effective z=7 efficiency diagnostics (G26 DPL, bright M<=-18 vs faint -18<M<=-12):")
    print(f"  {'Model':<26} | {'log<Xi>_br':>10} | {'log<Xi>_ft':>10} | {'R_fb(z=7)':>9} | {'f_faint(ndot)':>13}")
    for name, fn in models:
        nb = gl_quad(lambda M: pf7(M) * L_uv_cgs(M) * fn(M, 7.0), -24.0, -18.0)
        nf = gl_quad(lambda M: pf7(M) * L_uv_cgs(M) * fn(M, 7.0), -18.0, -12.0)
        xb, xf = nb / rho_b7, nf / rho_f7
        print(f"  {name:<26} | {np.log10(xb):10.2f} | {np.log10(xf):10.2f} | {xf/xb:9.2f} | {nf/(nb+nf):13.3f}")

    # Reionization observables (fixed u=0) AND profiled over G26 Table 2 UVLF+anchor error (u in [-6, +6])
    uu_p3 = np.linspace(-6.0, 6.0, 121)
    iu0_p3 = int(np.argmin(np.abs(uu_p3)))
    for cm in ("LUMINA", "C3", "C6.2", "C12"):
        print(f"\n  --- Clumping = {cm} (fixed u=0 AND profiled over G26 Tab 2 sigma(z)) ---")
        print(f"  {'Model':<26} | {'tau0':>6} | {'z99_0':>5} | {'x6_0':>5} | {'x53_0':>5} | {'chi2_0':>7} | {'chi2_prof':>9} | {'u_best':>6} | {'x6_pr':>5}")
        for name, fn in models:
            nd0 = np.array([
                gl_quad(lambda M, z=z: phi_dpl(M, *DPL_G26[int(z)]) * L_uv_cgs(M) * fn(M, z), -24.0, -12.0)
                for z in zs_g26
            ])
            r_ref = solve_reionization_from_ndot(zs_g26, nd0, C_mode=cm, cosmo=COSMO_P18)
            lnd_b = np.log10(nd0)[None, :] + uu_p3[:, None] * G26_SIG_SYM[None, :]
            rb = solve_batch(zs_g26, lnd_b, C_mode=cm)
            c2_obs = joint_chi2_batch(rb)
            c2_tot = c2_obs + uu_p3 ** 2
            ib = int(np.argmin(c2_tot))
            z99s = f"{r_ref['z99']:5.2f}" if not np.isnan(r_ref["z99"]) else " <4.9"
            print(f"  {name:<26} | {r_ref['tau']:6.4f} | {z99s} | {r_ref['x60']:5.2f} | {r_ref['x53']:5.2f} | {c2_obs[iu0_p3]:7.2f} | {c2_tot[ib]:9.2f} | {uu_p3[ib]:+6.2f} | {rb['x60'][ib]:5.2f}")
            if name == "Wu+25 Model 2 (powerlaw)" and cm in ("LUMINA", "C3"):
                assert r_ref["tau"] > 0.0690 and c2_obs[iu0_p3] > 100.0 and c2_tot[ib] > 30.0
            if name == "G26 flat (24.63)" and cm in ("LUMINA", "C3"):
                assert c2_tot[ib] < 14.0  # Viable once Table 2 uncertainty is propagated!
            if name == "THESAN-ZOOM (Eq 7+8)" and cm == "C12":
                assert r_ref["x53"] > 0.30 and c2_tot[ib] > 55.0

    dt = time.perf_counter() - t0
    print("\n" + "=" * 88)
    print(f"ALL ASSERTIONS PASSED CLEANLY. Total runtime: {dt:.2f} s")
    print("=" * 88)


if __name__ == "__main__":
    main()
