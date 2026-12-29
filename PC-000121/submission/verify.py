#!/usr/bin/env python3
r"""
Self-Contained Verification Script for Physics Commons Problem PC-000121 (PC-121):
"Primordial lithium-7 discrepancy" (Revision addressing Issue #11496 review points 1-3)

Requirements: Python 3 with stdlib, numpy, and scipy ONLY; no network access.
Reproduces every numerical result, table, bound, and theorem in SOLUTION.md and
CHANGES.md, and asserts all key claims before exiting with status 0.

Components implemented directly from primary opened sources:
  1. Stiff 9-species BBN ODE network (Serpico et al. 2004 [astro-ph/0408076] +
     LUNA d(p,gamma)3He + Pitrou et al. 2018 [1801.08023] thermodynamics/weak rates,
     PDG 2026 tau_n = 878.4 s, eta_10 = 6.12) + Majoron non-thermal neutrino injection
     (Chang et al. 2024 [2401.00687], Ganguly et al. 2026 [2604.01324]).
  2. Vectorized 3-species coupled QED electromagnetic cascade Volterra solver
     (Hufnagel et al. 2018 [1808.09324] App. B; ACROPOLIS Depta et al. 2021 [2011.06518]
     including exp(-E*T/m_e^2) in PP scattering and Maximon (2/k)^4,(2/k)^6 BH terms;
     Cyburt et al. 2003 [astro-ph/0211258]; Ganguly et al. 2026 [2604.01324] App. A)
     + Chluba (2013) [1304.6120] CMB spectral distortion (mu, y) visibility integrals.
  3. Small-angle SN 1987A ALP gamma-ray burst fluence integral (Muller et al. 2023 [2304.01060]).
  4. Independent 2D (Y_p^LBT26, N_eff^CMB-PAS[/withEE/DESI]) likelihoods (Aver et al. 2026
     [2601.22238], Goldstein & Hill 2026 [2603.13226]) and depletion-free SMC ISM
     6Li/7Li < 0.10 (3sigma) test (Molaro et al. 2024 [2407.10818]).
  5. Variational Timing-Hierarchy Theorems (refining Coc, Pospelov, Uzan, & Vangioni 2014
     [1405.1718] and Kusakabe, Cheoun, & Kim 2014 [1404.3090]: rigorous linear Green's-function
     bound, nonlinear finite-amplitude 1-burst/2-burst/continuous-exponential numerical evidence,
     two-component 7Be+7Li Stage-1-independent lower bounds with 1-channel and 3-channel 7Be
     cross-checks, and Dead-Zone single-exponential frustration penalty).
"""

import time
import numpy as np
from scipy import integrate, special, interpolate, optimize, stats

# =============================================================================
# 0. Fundamental Constants & 2026 Observational Benchmarks (Primary Sources)
# =============================================================================
HBAR_MEV_S = 6.582119569e-22
HBARC_MEV_CM = 1.973269804e-11
C_CM_S = 2.99792458e10
KB_MEV_K = 8.617333262e-11
ALPHA_EM = 1.0 / 137.035999084
M_E = 0.510998950
Q_NP = 1.29333236
M_U = 931.49410242
M_PL_RED = 2.43536e21
G_F_MEV2 = 1.1663787e-11
SIN2_THW = 0.23121
ZETA3 = float(special.zeta(3))
N_AVO = 6.02214076e23
T9_PER_MEV = 1.0 / (KB_MEV_K * 1e9)
MEV_PER_T9 = KB_MEV_K * 1e9
MB_TO_MEV2 = 1e-27 / (HBARC_MEV_CM**2)

T0_K = 2.7255
T0_MEV = T0_K * KB_MEV_K
ETA_10_PDG26 = 6.12
ETA_B_STD = ETA_10_PDG26 * 1e-10
TAU_N_PDG26 = 878.4
YP_STD = 0.245
NEFF_STD = 3.044
G_STAR_RHO_LATE = 2.0 + 2.0 * (7.0 / 8.0) * NEFF_STD * (4.0 / 11.0)**(4.0 / 3.0)
G_STAR_S_LATE = 2.0 + 2.0 * (7.0 / 8.0) * 3.0 * (4.0 / 11.0)  # 43/11
H0_S = 67.4 * 1e5 / 3.08567758149e24
OMEGA_M = 0.315
OMEGA_GAMMA = (np.pi**2 / 15.0) * T0_MEV**4 / (3.0 * M_PL_RED**2 * (H0_S * HBAR_MEV_S)**2)
OMEGA_R = OMEGA_GAMMA * (G_STAR_RHO_LATE / 2.0)

OBS = {
    "DH_PDG26": (2.508e-5, 0.029e-5),
    "Yp_PDG26": (0.245, 0.003),
    "Li7_PDG26": (1.45e-10, 0.25e-10),
    "Li7_Sbordone_2s_hi": 2.350e-10,
    "Yp_LBT26": (0.2458, 0.0013),
    "Neff_CMBPAS_noEE": (2.89, 0.12),
    "Neff_CMBPAS_withEE": (2.85, 0.12),
    "Neff_CMBPAS_DESI_noEE": (3.01, 0.11),
    "dNeff_95_CMBPAS_LBT_D": 0.0913,
    "dNeff_95_CMBPAS_DESI_LBT_D": 0.107,
    "mu_Fixsen96": 9.0e-5,
    "y_Fixsen96": 1.5e-5,
    "mu_BF22": 4.7e-5,
    "mu_PIXIE_1s": 5.0e-8,
    "Li6_over_Li7_SMC_3s_exact": 10.0**(9.30 - 10.26),
    "Li6_over_Li7_SMC_3s_quoted": 0.10,
}

# Offline peer-reviewed ACROPOLIS v1.3.1 (Depta, Hufnagel, & Schmidt-Hoberg 2021, arXiv:2011.06518)
# non-universal cascade reference c1 values (NE_pd = 150 recommended <0.1%-precision grid [default 120],
# eta = 6.137e-10, standard SM background, without 3He->D regeneration so directly comparable to Ganguly Eq. 17)
ACROPOLIS_REF_20MEV = {
    1.00e5: 4.580e6,
    3.98e5: 1.250e8,
    1.58e6: 6.660e8,
    6.31e6: 9.840e8,
    2.51e7: 1.038e9,
    1.00e8: 1.035e9,
}
# Pointwise ACROPOLIS NE_pd = 600 (continuum-refined) K_D(E0=19.5 MeV, T) reference values
ACROPOLIS_REF_39MEV_NE600 = [
    (3.628e-3, 6.8332e7),
    (1.742e-3, 3.1301e8),
    (0.913e-3, 1.3074e8),
    (0.456e-3, 1.9594e9),
    (0.115e-3, 9.3245e8),
]
# Multi-mass ACROPOLIS NE_pd = 150 reference c1 at SN 1987A 3sigma lifetime
ACROPOLIS_REF_MULTIMASS_SN = {
    5.2:  (2.60e7, 1.9307e8),
    6.0:  (1.95e7, 3.9990e8),
    10.0: (7.02e6, 8.4382e8),
    20.0: (1.735e6, 7.003e8),
    39.0: (4.34e5, 1.740e8),
}

# =============================================================================
# 1. Late-Time Cosmology, Vectorized QED EM Cascade & CMB (mu, y) Engine
# =============================================================================
def _build_t_z_interpolator():
    a_eq = OMEGA_R / OMEGA_M

    def t_of_z(z):
        a = 1.0 / (1.0 + np.asarray(z, dtype=float))
        x = a / a_eq
        s1px = np.sqrt(1.0 + x)
        bracket = np.where(x < 0.5, x**2 * (3.0 - x) / (2.0 + (2.0 - x) * s1px), (x - 2.0) * s1px + 2.0)
        return (2.0 / (3.0 * H0_S * np.sqrt(OMEGA_M))) * (a_eq**1.5) * bracket

    logz_grid = np.linspace(1.0, 10.5, 4000)
    t_grid = t_of_z(10.0**logz_grid)
    inv_interp = interpolate.CubicSpline(np.log10(t_grid[::-1]), logz_grid[::-1])
    return t_of_z, (lambda t: 10.0**inv_interp(np.log10(np.asarray(t, dtype=float))))


t_of_z_s, z_of_t_s = _build_t_z_interpolator()


def T_of_z_MeV(z):
    return T0_MEV * (1.0 + np.asarray(z, dtype=float))


def T_of_t_MeV(t_s):
    return T_of_z_MeV(z_of_t_s(t_s))


def s_over_rho_gamma(T_MeV):
    return (2.0 * G_STAR_S_LATE / 3.0) / np.asarray(T_MeV, dtype=float)


def n_b_MeV3(T, eta_b=ETA_B_STD):
    return eta_b * (2.0 * ZETA3 / np.pi**2) * T**3


def n_e_MeV3(T, eta_b=ETA_B_STD, Yp=YP_STD):
    return (1.0 - 0.5 * Yp) * n_b_MeV3(T, eta_b)


_GL24_X, _GL24_W = np.polynomial.legendre.leggauss(24)
_GL32_X, _GL32_W = np.polynomial.legendre.leggauss(32)
_GL64_X, _GL64_W = np.polynomial.legendre.leggauss(64)
_S_DP = np.linspace(-10.0, np.log(55.0), 48)
_DS_DP = _S_DP[1] - _S_DP[0]
_T_DP = np.exp(_S_DP)


def _fbar_over_eps2(eps, T):
    u = eps / T
    with np.errstate(over="ignore", under="ignore"):
        return np.where(u > 500.0, 0.0, (1.0 / np.pi**2) / np.expm1(np.minimum(u, 500.0)))


def _build_DP_inner_table():
    u_grid = np.linspace(0.0, 20.0, 1500)
    y_grid = 1.0 + np.expm1(u_grid)
    vals = np.zeros_like(y_grid)
    x8, w8 = np.polynomial.legendre.leggauss(8)
    for idx in range(1, len(y_grid)):
        y0, y1 = y_grid[idx - 1], y_grid[idx]
        t = 0.5 * (y1 - y0) * x8 + 0.5 * (y1 + y0)
        dt = 0.5 * (y1 - y0) * w8
        b = np.sqrt(1.0 - 1.0 / t)
        b2 = 1.0 - 1.0 / t
        vals[idx] = vals[idx - 1] + np.sum(dt * ((3.0 - b2 * b2) * np.log((1.0 + b)**2 * t) - 2.0 * b * (2.0 - b2)))
    return u_grid, vals


_DP_U_GRID, _DP_VALS = _build_DP_inner_table()


def Gamma_DP(E, T):
    E_arr = np.atleast_1d(np.asarray(E, dtype=float))
    eps_min = M_E**2 / E_arr
    active = (eps_min / T) < 80.0
    res = np.zeros_like(E_arr)
    if not np.any(active):
        return res[0] if np.ndim(E) == 0 else res
    Ea = E_arr[active][:, None]
    eps = eps_min[active][:, None] + T * _T_DP[None, :]
    deps = T * _T_DP[None, :] * _DS_DP
    y = Ea * eps / M_E**2
    I_dp = np.where(y <= 1.0, 0.0, np.interp(np.log(np.maximum(y, 1.0)), _DP_U_GRID, _DP_VALS))
    integ = _fbar_over_eps2(eps, T) * (8.0 * np.pi * ALPHA_EM**2 * M_E**2) * I_dp
    res[active] = (1.0 / (8.0 * E_arr[active]**2)) * np.sum(integ * deps, axis=1)
    return res[0] if np.ndim(E) == 0 else res


def K_DP_e(E_out, E_in, T):
    E_out = np.asarray(E_out, dtype=float)
    res = np.zeros_like(E_out)
    eps_th = M_E**2 / E_in
    if eps_th / T > 80.0:
        return res
    valid = (E_out > M_E) & (E_out < E_in)
    if not np.any(valid):
        return res
    Eo = E_out[valid]
    eps_lo = np.maximum(eps_th, 0.98 * M_E**2 * E_in / (4.0 * Eo * (E_in - Eo)))
    keep = (eps_lo / T) < 80.0
    if not np.any(keep):
        return res
    idx_all = np.where(valid)[0][keep]
    Eo_k = Eo[keep][:, None]
    eps_k = eps_lo[keep][:, None] + T * _T_DP[None, :]
    deps_k = T * _T_DP[None, :] * _DS_DP
    disc = 1.0 - M_E**2 / (E_in * eps_k)
    rt = np.sqrt(np.maximum(disc, 0.0))
    Elim_m = 0.5 * (E_in + eps_k - (E_in - eps_k) * rt)
    Elim_p = 0.5 * (E_in + eps_k + (E_in - eps_k) * rt)
    kin = (disc > 0.0) & (Eo_k > Elim_m) & (Eo_k < Elim_p)
    S_tot = E_in + eps_k
    prod = Eo_k * np.maximum(S_tot - Eo_k, 1e-30)
    ln_arg = np.maximum(4.0 * eps_k * prod / (M_E**2 * S_tot), 1.0)
    G_val = np.where(
        kin,
        np.maximum(
            4.0 * S_tot**2 / prod * np.log(ln_arg)
            + (M_E**2 / (eps_k * S_tot) - 1.0) * (S_tot**4 / prod**2)
            + 2.0 * (2.0 * eps_k * S_tot - M_E**2) * S_tot**2 / (M_E**2 * prod)
            - 8.0 * eps_k * S_tot / M_E**2,
            0.0,
        ),
        0.0,
    )
    res[idx_all] = ((np.pi * ALPHA_EM**2 * M_E**2 / 4.0) / E_in**3) * np.sum(_fbar_over_eps2(eps_k, T) * G_val * deps_k, axis=1)
    return res


def Gamma_PP(E, T):
    """Photon-photon scattering total rate (Hufnagel et al. 2018 + ACROPOLIS exp(-E*T/m_e^2))."""
    Ea = np.asarray(E, dtype=float)
    pref = (1946.0 / (50625.0 * np.pi)) * (8.0 * np.pi**4 / 63.0) * (ALPHA_EM**4 * M_E)
    return pref * (Ea / M_E)**3 * (T / M_E)**6 * np.exp(-Ea * T / M_E**2)


def K_PP(E_out, E_in, T):
    """Photon-photon scattering kernel (Hufnagel et al. 2018 + ACROPOLIS exp(-E_in*T/m_e^2))."""
    x = np.asarray(E_out, dtype=float) / E_in
    pref = (1112.0 / (10125.0 * np.pi)) * (ALPHA_EM**4 / M_E**8) * (8.0 * np.pi**4 * T**6 / 63.0)
    expf = np.exp(-E_in * T / M_E**2)
    return np.where((E_out > 0.0) & (E_out < E_in), pref * E_in**2 * (1.0 - x + x**2)**2 * expf, 0.0)


def dsigma_BH_dE(E_out, E_in):
    E_out = np.asarray(E_out, dtype=float)
    res = np.zeros_like(E_out)
    mask = (E_out > M_E * (1.0 + 1e-12)) & (E_out < E_in - M_E * (1.0 + 1e-12))
    if not np.any(mask):
        return res
    Em = E_out[mask]
    Ep = E_in - Em
    pm = np.sqrt(Em**2 - M_E**2)
    pp = np.sqrt(Ep**2 - M_E**2)
    L = 2.0 * np.log((Ep * Em + pp * pm + M_E**2) / (M_E * E_in))
    lm = 2.0 * np.log((Em + pm) / M_E)
    lp = 2.0 * np.log((Ep + pp) / M_E)
    t1 = -4.0 / 3.0 - 2.0 * Ep * Em * (pp**2 + pm**2) / (pp**2 * pm**2)
    t2 = M_E**2 * (lm * Ep / pm**3 + lp * Em / pp**3 - lp * lm / (pp * pm))
    t3 = L * (-8.0 * Ep * Em / (3.0 * pp * pm) + E_in**2 / (pp**3 * pm**3) * (Ep**2 * Em**2 + pp**2 * pm**2 - M_E**2 * Ep * Em))
    t4 = -L * (M_E**2 * E_in / (2.0 * pp * pm)) * (lp * (Ep * Em - pp**2) / pp**3 + lm * (Em * Ep - pm**2) / pm**3)
    res[mask] = (ALPHA_EM**3 / M_E**2) * (pp * pm / E_in**3) * np.maximum(t1 + t2 + t3 + t4, 0.0)
    return res


def Gamma_BH(E, T, eta_b=ETA_B_STD):
    """Bethe-Heitler pair creation total rate matching ACROPOLIS / Maximon (1968) to O((2/k)^6)."""
    E_arr = np.atleast_1d(np.asarray(E, dtype=float))
    sig = np.zeros_like(E_arr)
    hi = E_arr >= 4.0 * M_E
    if np.any(hi):
        k = E_arr[hi] / M_E
        l2k = np.log(2.0 * k)
        sig[hi] = (ALPHA_EM**3 / M_E**2) * (
            (28.0 / 9.0) * l2k - 218.0 / 27.0
            + (2.0 / k)**2 * ((2.0 / 3.0) * l2k**3 - l2k**2 + (6.0 - np.pi**2 / 3.0) * l2k + 2.0 * ZETA3 + np.pi**2 / 6.0 - 3.5)
            - (2.0 / k)**4 * ((3.0 / 16.0) * l2k + 1.0 / 8.0)
            - (2.0 / k)**6 * ((29.0 / 2304.0) * l2k - 77.0 / 13824.0)
        )
    mid = (E_arr > 2.0 * M_E) & (~hi)
    if np.any(mid):
        k = E_arr[mid] / M_E
        r = (2.0 * k - 4.0) / (k + 2.0 + 2.0 * np.sqrt(2.0 * k))
        sig[mid] = (ALPHA_EM**3 / M_E**2) * (2.0 * np.pi / 3.0) * ((k - 2.0) / k)**3 * (
            1.0 + 0.5 * r + (23.0 / 40.0) * r**2 + (11.0 / 60.0) * r**3 + (29.0 / 960.0) * r**4
        )
    val = n_b_MeV3(T, eta_b) * sig
    return val[0] if np.ndim(E) == 0 else val


def K_BH_e(E_out, E_in, T, eta_b=ETA_B_STD):
    return n_b_MeV3(T, eta_b) * dsigma_BH_dE(E_out, E_in)


def Gamma_CS(E, T, eta_b=ETA_B_STD, Yp=YP_STD):
    x = 2.0 * np.asarray(E, dtype=float) / M_E
    fac = ((1.0 - 4.0 / x - 8.0 / x**2) * np.log(1.0 + x) + 0.5 + 8.0 / x - 0.5 / (1.0 + x)**2) / x
    return (2.0 * np.pi * ALPHA_EM**2 / M_E**2) * n_e_MeV3(T, eta_b, Yp) * fac


def K_CS_gamma(E_out, E_in, T, eta_b=ETA_B_STD, Yp=YP_STD):
    E_out = np.asarray(E_out, dtype=float)
    mask = (E_out >= E_in / (1.0 + 2.0 * E_in / M_E)) & (E_out <= E_in)
    res = np.zeros_like(E_out)
    Eo = E_out[mask]
    res[mask] = (np.pi * ALPHA_EM**2 / M_E) * n_e_MeV3(T, eta_b, Yp) / E_in**2 * (
        E_in / Eo + Eo / E_in + (M_E / Eo - M_E / E_in)**2 - 2.0 * M_E * (1.0 / Eo - 1.0 / E_in)
    )
    return res


def K_CS_e(E_out, E_in, T, eta_b=ETA_B_STD, Yp=YP_STD):
    return K_CS_gamma(E_in + M_E - np.asarray(E_out, dtype=float), E_in, T, eta_b, Yp)


def _F_IC_vec(Eg, Ee, eps):
    G = 4.0 * eps * Ee / M_E**2
    mask = (Eg >= eps) & (Eg <= G * Ee / (1.0 + G)) & (Eg < Ee)
    q = np.where(mask, np.clip(Eg / np.maximum(G * (Ee - Eg), 1e-300), 1e-300, 1.0), 1.0)
    val = 2.0 * q * np.log(q) + (1.0 + 2.0 * q) * (1.0 - q) + (G**2 * q**2 / (2.0 + 2.0 * G * q)) * (1.0 - q)
    return np.where(mask, np.maximum(val, 0.0), 0.0)


def Gamma_IC(E_e, T):
    E_arr = np.atleast_1d(np.asarray(E_e, dtype=float))
    res = np.zeros_like(E_arr)
    active = E_arr > M_E
    if not np.any(active):
        return res[0] if np.ndim(E_e) == 0 else res
    lnu = 0.5 * (np.log(40.0) + 9.0) * _GL32_X + 0.5 * (np.log(40.0) - 9.0)
    dlnu = 0.5 * (np.log(40.0) + 9.0) * _GL32_W
    u = np.exp(lnu)
    eps = T * u
    wt_eps = (T**2 / np.pi**2) * (u**2 / np.expm1(u)) * dlnu
    q = 0.5 * (_GL24_X + 1.0)
    dq = 0.5 * _GL24_W
    Ea = E_arr[active]
    G = (4.0 * Ea[:, None] * eps[None, :] / M_E**2)[:, :, None]
    qq = q[None, None, :]
    Ee3 = Ea[:, None, None]
    Eg = G * Ee3 * qq / (1.0 + G * qq)
    valid = (Eg >= eps[None, :, None]) & (Eg <= Ee3 - M_E)
    F_val = np.where(valid, 2.0 * qq * np.log(qq) + (1.0 + 2.0 * qq) * (1.0 - qq) + (G**2 * qq**2 / (2.0 + 2.0 * G * qq)) * (1.0 - qq), 0.0)
    inner = np.sum(F_val * (G * Ee3 / (1.0 + G * qq)**2) * dq[None, None, :], axis=2)
    res[active] = (2.0 * np.pi * ALPHA_EM**2 / Ea**2) * np.sum(wt_eps[None, :] * inner, axis=1)
    return res[0] if np.ndim(E_e) == 0 else res


def K_IC_gamma(E_gam, E_e, T):
    E_gam = np.asarray(E_gam, dtype=float)
    res = np.zeros_like(E_gam)
    mask = (E_gam > 0.0) & (E_gam < E_e - M_E)
    if not np.any(mask):
        return res
    Eg = E_gam[mask]
    eps_min = Eg * M_E**2 / (4.0 * E_e * (E_e - Eg))
    eps_max = np.minimum(Eg, eps_min + 45.0 * T)
    keep = (eps_min < eps_max) & ((eps_min / T) < 60.0)
    if not np.any(keep):
        return res
    idx = np.where(mask)[0][keep]
    ln_lo = np.log(eps_min[keep])[:, None]
    ln_hi = np.log(eps_max[keep])[:, None]
    eps = np.exp(0.5 * (ln_hi - ln_lo) * _GL24_X[None, :] + 0.5 * (ln_hi + ln_lo))
    dlne = 0.5 * (ln_hi - ln_lo) * _GL24_W[None, :]
    u = eps / T
    with np.errstate(over="ignore", under="ignore"):
        wt = np.where(u > 500.0, 0.0, (eps**2 / np.pi**2) / np.expm1(np.minimum(u, 500.0))) * dlne
    res[idx] = (2.0 * np.pi * ALPHA_EM**2 / E_e**2) * np.sum(wt * _F_IC_vec(Eg[keep][:, None], E_e, eps), axis=1)
    return res


def K_IC_e(E_out, E_in, T):
    E_out = np.asarray(E_out, dtype=float)
    res = np.zeros_like(E_out)
    mask = (E_out > M_E) & (E_out < E_in)
    if not np.any(mask):
        return res
    Eo = E_out[mask]
    dE = E_in - Eo
    eps_lo = np.maximum(1e-6 * T, 0.5 * dE * M_E**2 / (4.0 * E_in * Eo))
    keep = (eps_lo / T) < 60.0
    if not np.any(keep):
        return res
    idx = np.where(mask)[0][keep]
    ln_lo = np.log(eps_lo[keep])[:, None]
    ln_hi = np.log(eps_lo[keep] + 45.0 * T)[:, None]
    eps = np.exp(0.5 * (ln_hi - ln_lo) * _GL24_X[None, :] + 0.5 * (ln_hi + ln_lo))
    dlne = 0.5 * (ln_hi - ln_lo) * _GL24_W[None, :]
    u = eps / T
    with np.errstate(over="ignore", under="ignore"):
        wt = np.where(u > 500.0, 0.0, (eps**2 / np.pi**2) / np.expm1(np.minimum(u, 500.0))) * dlne
    res[idx] = (2.0 * np.pi * ALPHA_EM**2 / E_in**2) * np.sum(wt * _F_IC_vec(dE[keep][:, None] + eps, E_in, eps), axis=1)
    return res


def sigma_D_gnp(E_MeV):
    E = np.asarray(E_MeV, dtype=float)
    Q = 2.224573
    m = E > Q
    res = np.zeros_like(E)
    Em = E[m]
    rt = np.sqrt(Q * (Em - Q)) / Em
    res[m] = 18.75 * (rt**3 + 0.007947 * rt**2 * (np.sqrt(Q) - np.sqrt(0.037))**2 / (Em - (Q - 0.037))) * MB_TO_MEV2
    return res


def sigma_Be7_g3He4He(E_MeV):
    E = np.asarray(E_MeV, dtype=float)
    Q = 1.587
    m = E > Q
    res = np.zeros_like(E)
    Em = E[m]
    Ecm = Em - Q
    G1 = 0.493 * np.exp(-0.568 * Ecm) * (1.0 + 0.185 * Ecm**2 + 0.04 * Ecm**3 + 0.015 * Ecm**4)
    res[m] = (0.5 / 1.43) * 1602.16 * (Em**(-2)) * np.exp(-5.191 / np.sqrt(Ecm)) * G1 * MB_TO_MEV2
    return res


def sigma_Be7_3ch(E_MeV):
    """Total 7Be photodisintegration adding Cyburt et al. (2003) / ACROPOLIS (g,p)6Li & (g,ppn)4He."""
    E = np.asarray(E_MeV, dtype=float)
    res = np.array(sigma_Be7_g3He4He(E), dtype=float, copy=True)
    m1 = E > 5.605794
    if np.any(m1):
        Em = E[m1]; Q = 5.605794
        res[m1] += (32.6 * Q**10 * (Em - Q)**2 / Em**12 + 2.27e6 * Q**8.8335 * (Em - Q)**13 / Em**21.8335) * MB_TO_MEV2
    m2 = E > 9.304680
    if np.any(m2):
        Em = E[m2]; Q = 9.304680
        res[m2] += (133.0 * Q**4 * (Em - Q)**3 / Em**7) * MB_TO_MEV2
    return res


def sigma_Li7_total(E_MeV):
    E = np.asarray(E_MeV, dtype=float)
    res = np.zeros_like(E)
    m1 = E > 2.46703
    if np.any(m1):
        Em = E[m1]
        res[m1] += np.maximum(0.01813 * np.exp(-0.5607 * Em) * (1.0 - 18.52 * Em**2 + 6.748 * Em**3 + 0.1811 * Em**4), 0.0)
    m2 = E > 7.25
    if np.any(m2):
        Em = E[m2]; Ecm = Em - 7.25
        res[m2] += 0.176 * 7.25**1.51 * Ecm**0.49 / Em**2 + 1205.0 * 7.25**5.5 * Ecm**5 / Em**10.5 + 0.06 / (1.0 + ((Ecm - 7.46) / 0.188)**2)
    m3 = E > 10.95
    if np.any(m3):
        Em = E[m3]; Ecm = Em - 10.95
        res[m3] += 122.0 * 10.95**4 * Ecm**3 / Em**7
    return res * MB_TO_MEV2


def solve_cascade_unit_injection(E0_MeV, T_MeV, N_grid=96, E_min=1.50):
    E_hi = E0_MeV * (1.0 - 1e-6)
    x_gl, w_gl = np.polynomial.legendre.leggauss(N_grid)
    ln_lo, ln_hi = np.log(E_min), np.log(E_hi)
    E = np.exp(0.5 * (ln_hi - ln_lo) * x_gl + 0.5 * (ln_hi + ln_lo))
    dE = 0.5 * (ln_hi - ln_lo) * w_gl * E

    Gg = Gamma_DP(E, T_MeV) + Gamma_PP(E, T_MeV) + Gamma_BH(E, T_MeV) + Gamma_CS(E, T_MeV)
    Gg0 = float(Gamma_DP(E0_MeV, T_MeV) + Gamma_PP(E0_MeV, T_MeV) + Gamma_BH(E0_MeV, T_MeV) + Gamma_CS(E0_MeV, T_MeV))
    Ge = Gamma_IC(E, T_MeV)

    rhs_g = (K_PP(E, E0_MeV, T_MeV) + K_CS_gamma(E, E0_MeV, T_MeV)) / Gg0
    k_dp0 = K_DP_e(E, E0_MeV, T_MeV)
    k_bh0 = K_BH_e(E, E0_MeV, T_MeV)
    rhs_em = (k_dp0 + k_bh0 + K_CS_e(E, E0_MeV, T_MeV)) / Gg0
    rhs_ep = (k_dp0 + k_bh0) / Gg0

    Fg = np.zeros(N_grid)
    Fem = np.zeros(N_grid)
    Fep = np.zeros(N_grid)
    x8, w8 = np.polynomial.legendre.leggauss(8)

    for j in range(N_grid - 1, -1, -1):
        Ej = E[j]
        E_lo = E[:j]
        if j > 0:
            k_ic_e = K_IC_e(E_lo, Ej, T_MeV)
            rate_out = float(np.sum(dE[:j] * k_ic_e))
            dE_typ = 12.0 * T_MeV * Ej**2 / M_E**2
            if Ej - 8.0 * dE_typ < E_min:
                Es_lo = max(M_E * 1.001, Ej - 12.0 * dE_typ)
                if Es_lo < E_min:
                    Es = 0.5 * (E_min - Es_lo) * x8 + 0.5 * (E_min + Es_lo)
                    rate_out += float(np.sum(0.5 * (E_min - Es_lo) * w8 * K_IC_e(Es, Ej, T_MeV)))
            if Ge[j] > 0.0:
                if rate_out >= 0.15 * Ge[j]:
                    Ge_eff = min(Ge[j], rate_out)
                else:
                    dEdt_T = (32.0 * np.pi / 9.0) * (ALPHA_EM**2 / M_E**2) * (np.pi**2 / 15.0) * T_MeV**4 * (Ej / M_E)**2
                    Ge_eff = min(Ge[j], max(rate_out, dEdt_T / dE[j]))
            else:
                Ge_eff = 0.0
        else:
            k_ic_e = None
            Ge_eff = Ge[0]

        Fg[j] = rhs_g[j] / Gg[j]
        Fem[j] = rhs_em[j] / Ge_eff if Ge_eff > 0.0 else 0.0
        Fep[j] = rhs_ep[j] / Ge_eff if Ge_eff > 0.0 else 0.0
        if j == 0:
            break
        wt_g, wt_em, wt_ep = dE[j] * Fg[j], dE[j] * Fem[j], dE[j] * Fep[j]
        if wt_g > 0.0:
            rhs_g[:j] += wt_g * (K_PP(E_lo, Ej, T_MeV) + K_CS_gamma(E_lo, Ej, T_MeV))
            k_dp = K_DP_e(E_lo, Ej, T_MeV)
            k_bh = K_BH_e(E_lo, Ej, T_MeV)
            rhs_em[:j] += wt_g * (k_dp + k_bh + K_CS_e(E_lo, Ej, T_MeV))
            rhs_ep[:j] += wt_g * (k_dp + k_bh)
        if wt_em + wt_ep > 0.0:
            rhs_g[:j] += (wt_em + wt_ep) * K_IC_gamma(E_lo, Ej, T_MeV)
            if wt_em > 0.0:
                rhs_em[:j] += wt_em * k_ic_e
            if wt_ep > 0.0:
                rhs_ep[:j] += wt_ep * k_ic_e
    return E, dE, Fg, Gg0


def photodis_efficiency(E0_MeV, T_MeV, N_grid=96):
    E, dE, Fg, Gg0 = solve_cascade_unit_injection(E0_MeV, T_MeV, N_grid=N_grid)
    s_T = (2.0 * np.pi**2 / 45.0) * G_STAR_S_LATE * T_MeV**3
    return {
        "K_D": 2.0 * s_T * (float(sigma_D_gnp(E0_MeV)) / Gg0 + float(np.sum(dE * Fg * sigma_D_gnp(E)))),
        "K_7Be": 2.0 * s_T * (float(sigma_Be7_g3He4He(E0_MeV)) / Gg0 + float(np.sum(dE * Fg * sigma_Be7_g3He4He(E)))),
        "K_7Be_3ch": 2.0 * s_T * (float(sigma_Be7_3ch(E0_MeV)) / Gg0 + float(np.sum(dE * Fg * sigma_Be7_3ch(E)))),
        "K_7Li": 2.0 * s_T * (float(sigma_Li7_total(E0_MeV)) / Gg0 + float(np.sum(dE * Fg * sigma_Li7_total(E)))),
    }


def compute_cascade_coeffs(m_phi_MeV, tau_list_s, n_t=36, N_grid=96):
    t_grid = np.geomspace(1e4, 2e9, n_t)
    E0 = 0.5 * m_phi_MeV
    keys = ["K_D", "K_7Be", "K_7Be_3ch", "K_7Li"]
    kdict = {k: np.zeros(n_t) for k in keys}
    for i, ts in enumerate(t_grid):
        r = photodis_efficiency(E0, float(T_of_t_MeV(ts)), N_grid=N_grid)
        for k in keys:
            kdict[k][i] = r[k]
    lnt = np.log(t_grid)
    spls = {k: interpolate.PchipInterpolator(lnt, v, extrapolate=True) for k, v in kdict.items()}
    lnu = 0.5 * (np.log(25.0) - np.log(1e-4)) * _GL64_X + 0.5 * (np.log(25.0) + np.log(1e-4))
    dlnu = 0.5 * (np.log(25.0) - np.log(1e-4)) * _GL64_W
    u = np.exp(lnu)
    wt = u * np.exp(-u) * dlnu
    out = {}
    for tau in tau_list_s:
        lnt_e = np.clip(np.log(tau * u), lnt[0], lnt[-1])
        out[tau] = {k: float(np.sum(wt * np.maximum(spls[k](lnt_e), 0.0))) for k in spls}
    return t_grid, kdict, out


def cmb_mu_y_per_mY(tau_s, z_mu=1.98e6, z_rec=1100.0):
    """Chluba (2013) [1304.6120] visibility integral for mu and y per unit (m_phi Y_phi^(0)) [MeV]."""
    t_rec = float(t_of_z_s(z_rec))
    u_max = min(35.0, t_rec / tau_s)
    x128, w128 = np.polynomial.legendre.leggauss(128)
    lnu = 0.5 * (np.log(u_max) - np.log(1e-6)) * x128 + 0.5 * (np.log(u_max) + np.log(1e-6))
    dlnu = 0.5 * (np.log(u_max) - np.log(1e-6)) * w128
    u = np.exp(lnu)
    z = z_of_t_s(tau_s * u)
    T = T_of_z_MeV(z)
    wt = u * np.exp(-u) * dlnu
    x_dc = z / z_mu
    Jdc = np.where(x_dc > 10.0, 0.0, np.exp(-(x_dc**2.5)))
    Jmu = 1.0 - np.exp(-((1.0 + z) / 5.8e4)**1.88)
    Jy = 1.0 / (1.0 + ((1.0 + z) / 6.0e4)**2.58)
    s_rhog = s_over_rho_gamma(T)
    return float(1.401 * np.sum(wt * Jdc * Jmu * s_rhog)), float(0.25 * np.sum(wt * Jy * s_rhog))


# =============================================================================
# 2. Stiff 9-Species BBN Network & Majoron Non-Thermal Neutrino Injection
# =============================================================================
SP_A = np.array([1, 1, 2, 3, 3, 4, 6, 7, 7], dtype=float)
SP_G = np.array([2, 2, 3, 2, 2, 1, 3, 4, 4], dtype=float)
SP_M_OVER_MU = np.array([1.008664916, 1.007276467, 2.013553213, 3.015500716, 3.014932247, 4.001506179, 6.013477147, 7.014357697, 7.014734400])


def epm_thermo(T_MeV):
    z = M_E / T_MeV
    if z > 45.0:
        return 0.0, 0.0, 0.0
    if z < 1e-4:
        rho = 3.5 * (np.pi**2 / 30.0) * T_MeV**4
        return rho, rho / 3.0, 4.0 * rho / T_MeV
    n = np.arange(1, min(40, max(6, int(55.0 / z) + 2)) + 1, dtype=float)
    sgn = (-1.0)**(n + 1)
    nz = n * z
    k1 = special.kn(1, nz)
    k2 = special.kn(2, nz)
    k3 = k1 + 4.0 * k2 / nz
    pref = (2.0 / np.pi**2) * M_E**4
    P_e = pref * np.sum(sgn * k2 / nz**2)
    rho_e = pref * np.sum(sgn * (3.0 * k2 / nz**2 + k1 / nz))
    drho_dT = (z / T_MeV) * pref * np.sum(sgn * n * (3.0 * k3 / nz**2 + k2 / nz))
    return float(rho_e), float(P_e), float(drho_dT)


def build_bbn_bg(N_eff=NEFF_STD, extra_rho_fn=None, T_init=10.0, T_final=4.5e-3):
    rho_g0 = (np.pi**2 / 15.0) * T_init**4
    rho_e0, _, _ = epm_thermo(T_init)
    rho_nu0 = 1.75 * N_eff * (np.pi**2 / 30.0) * T_init**4
    t0_s = HBAR_MEV_S / (2.0 * np.sqrt((rho_g0 + rho_e0 + rho_nu0) / (3.0 * M_PL_RED**2)))

    def rhs(t_s, y):
        lna, T = y
        a = np.exp(lna)
        T_nu = T_init / a
        rho_g = (np.pi**2 / 15.0) * T**4
        rho_e, P_e, drho_e_dT = epm_thermo(T)
        rho_nu = 1.75 * N_eff * (np.pi**2 / 30.0) * T_nu**4
        rho_ext = extra_rho_fn(t_s, T, a) if extra_rho_fn is not None else 0.0
        H_s = np.sqrt((rho_g + rho_e + rho_nu + rho_ext) / (3.0 * M_PL_RED**2)) / HBAR_MEV_S
        dT_dt = -3.0 * H_s * ((4.0 / 3.0) * rho_g + rho_e + P_e) / (4.0 * rho_g / T + drho_e_dT)
        return [H_s, dT_dt]

    def stop_ev(t_s, y):
        return y[1] - T_final
    stop_ev.terminal = True
    stop_ev.direction = -1

    sol = integrate.solve_ivp(rhs, [t0_s, 1e6], [0.0, T_init], method="Radau", rtol=1e-9, atol=1e-12, events=stop_ev, max_step=1e4)
    t_arr, lna_arr, T_arr = sol.t, sol.y[0], sol.y[1]
    a_arr = np.exp(lna_arr)
    lnt = np.log(t_arr)
    T_spl = interpolate.CubicSpline(lnt, np.log(T_arr))
    Tnu_spl = interpolate.CubicSpline(lnt, np.log(T_init / a_arr))
    lna_spl = interpolate.CubicSpline(lnt, lna_arr)
    Tf, af = float(T_arr[-1]), float(a_arr[-1])
    Hf = float(np.sqrt(((np.pi**2 / 15.0) * Tf**4 + 1.75 * N_eff * (np.pi**2 / 30.0) * (T_init / af)**4) / (3.0 * M_PL_RED**2)) / HBAR_MEV_S)
    return {
        "t0": t0_s, "tf": float(t_arr[-1]), "t_arr": t_arr, "T_arr": T_arr, "Hf": Hf,
        "T": lambda t: np.exp(T_spl(np.log(t))),
        "Tnu": lambda t: np.exp(Tnu_spl(np.log(t))),
        "a": lambda t: np.exp(lna_spl(np.log(t))),
    }


_Q0_DIM = Q_NP / M_E
_x_dec = 0.5 * (_Q0_DIM - 1.0) * _GL64_X + 0.5 * (_Q0_DIM + 1.0)
_w_dec = 0.5 * (_Q0_DIM - 1.0) * _GL64_W
_eta_F_dec = 2.0 * np.pi * ALPHA_EM / np.sqrt(1.0 - 1.0 / _x_dec**2)
_F_dec = _eta_F_dec / (-np.expm1(-_eta_F_dec))
_LAMBDA_0_FERMI = float(np.sum(_w_dec * _F_dec * _x_dec * (_Q0_DIM - _x_dec)**2 * np.sqrt(_x_dec**2 - 1.0)))


def weak_np_rates(T_MeV, Tnu_MeV, tau_n=TAU_N_PDG26):
    if T_MeV < 0.02:
        return 1.0 / tau_n, 0.0
    z, z_nu = M_E / T_MeV, M_E / Tnu_MeV
    y_gl = 0.5 * (_GL64_X + 1.0)
    span = max(50.0 / z, 50.0 / z_nu)
    xB = _Q0_DIM + span * y_gl**2
    wB = 2.0 * span * y_gl * (0.5 * _GL64_W)
    xAll = np.concatenate([_x_dec, xB])
    wAll = np.concatenate([_w_dec, wB])
    pAll = np.sqrt(xAll**2 - 1.0)
    etaAll = 2.0 * np.pi * ALPHA_EM / np.maximum(pAll / xAll, 1e-12)
    FAll = etaAll / (-np.expm1(-np.minimum(etaAll, 500.0)))
    ff = lambda a: np.where(a > 500.0, 0.0, np.where(a < -500.0, 1.0, 1.0 / (np.exp(np.clip(a, -500.0, 500.0)) + 1.0)))
    I_nep = np.sum(wAll * pAll * xAll * (xAll + _Q0_DIM)**2 * ff(xAll * z) * (1.0 - ff((xAll + _Q0_DIM) * z_nu)))
    I_pnub = np.sum(wAll * pAll * xAll * (xAll + _Q0_DIM)**2 * ff((xAll + _Q0_DIM) * z_nu) * (1.0 - ff(xAll * z)))
    pB, FB = pAll[len(_x_dec):], FAll[len(_x_dec):]
    I_nnu = np.sum(wB * FB * pB * xB * (xB - _Q0_DIM)**2 * ff((xB - _Q0_DIM) * z_nu) * (1.0 - ff(xB * z)))
    I_pem = np.sum(wB * FB * pB * xB * (xB - _Q0_DIM)**2 * ff(xB * z) * (1.0 - ff((xB - _Q0_DIM) * z_nu)))
    pA, FA = pAll[:len(_x_dec)], FAll[:len(_x_dec)]
    I_ndec = np.sum(_w_dec * FA * pA * _x_dec * (_Q0_DIM - _x_dec)**2 * (1.0 - ff(_x_dec * z)) * (1.0 - ff((_Q0_DIM - _x_dec) * z_nu)))
    I_p3 = np.sum(_w_dec * FA * pA * _x_dec * (_Q0_DIM - _x_dec)**2 * ff(_x_dec * z) * ff((_Q0_DIM - _x_dec) * z_nu))
    rc = 1.0 / (1.0 + 0.022 * T_MeV)
    K = 1.0 / (tau_n * _LAMBDA_0_FERMI)
    return float(K * (I_ndec + rc * (I_nep + I_nnu))), float(K * (I_p3 + rc * (I_pnub + I_pem)))


def nuclear_rates_forward(T9, luna_dpg_scale=1.075):
    t_c = min(max(float(T9), 1e-4), 10.0)
    t_p = min(t_c, 5.0)
    tp12, tc12, tc13 = np.sqrt(t_p), np.sqrt(t_c), t_c**(1.0 / 3.0)

    r_png = 44060.0 * max(1.0 + 0.106597 * tp12 - 2.75037 * t_p + 4.62949 * t_p * tp12 - 3.52204 * t_p**2 + 1.34596 * t_p**2 * tp12 - 0.209351 * t_p**3, 0.1)
    r_dpg = luna_dpg_scale * tc13**(-2) * np.exp(-1.29043 / tc13) * max(-15.7097 + 126.821 * tc13 - 206.509 * tc13**2 - 721.914 * t_c + 2120.73 * tc13**4 - 369.613 * tc13**5 + 173.239 * t_c**2 + 127.838 * tc13**7 + 100.688 * tc13**8 - 77.3717 * t_c**3, 0.0)
    r_ddn = tc13**(-2) * np.exp(-1.0 / tc13) * max(-1.84664e6 + 1.22986e7 * tc13 - 1.3761e7 * tc13**2 - 6.11628e7 * t_c + 1.3329e8 * tc13**4 - 1.24333e7 * tc13**5 - 2.72404e7 * t_c**2 + 8.52947e6 * tc13**7 + 2.2519e6 * tc13**8 - 2.31204e6 * t_c**3 - 294342.0 * tc13**10 + 911550.0 * tc13**11 - 252211.0 * t_c**4, 0.0)
    r_ddp = tc13**(-2) * np.exp(-1.06765 / tc13) * max(-5.85032e6 + 5.23171e7 * tc13 - 1.70199e8 * tc13**2 + 2.32242e8 * t_c - 1.18812e8 * tc13**4 + 5.28874e7 * tc13**5 - 9.85542e6 * t_c**2, 0.0)
    r_tdn = max(tc13**(-2) * np.exp(-1.34274 / tc13 - 0.233098 * t_c**2) * (-8.11449e7 + 2.23153e9 * t_c - 2.94397e9 * t_c**2 + 1.87645e9 * t_c**3 - 6.05116e8 * t_c**4 + 9.51966e7 * t_c**5 - 5.29011e6 * t_c**6) + 6.22657e8 * t_c**(-0.567854) * np.exp(-0.497116 / t_c), 0.0)
    r_he3dp = max(tc13**(-2) * np.exp(-1.45406 / tc13 - 0.00623408 * t_c**2) * (-3.13359e7 + 1.14185e8 * tc13 + 1.75002e8 * tc13**2 - 6.20511e8 * t_c - 1.75134e9 * tc13**4 + 5.27922e9 * tc13**5 - 1.87822e9 * t_c**2 - 3.32382e9 * tc13**7 + 2.03463e9 * tc13**8 + 6.56428e8 * t_c**3 - 4.95421e8 * tc13**10 - 1.77029e8 * tc13**11 + 1.53089e8 * t_c**4 - 2.51653e7 * tc13**13) + 3.10384e8 * np.exp(-1.6191 / t_c) * t_c**(-0.121595), 0.0)
    r_he3np = 1e8 * max(7.06494 - 4.92737 * tc12 + 6.73321 * t_c - 13.6597 * t_c * tc12 + 17.1812 * t_c**2 - 6.62993 * t_c**2 * tc12 - 4.53677 * t_c**3 + 4.83495 * t_c**3 * tc12 - 1.22167 * t_c**4, 0.1)
    r_be7np = max(6.8423e9 - 1.4988e10 * tc12 + 1.76749e10 * t_c - 1.05769e10 * t_c * tc12 + 2.6622e9 * t_c**2 + 2.74476e8 * t_c**2 * tc12 - 3.35616e8 * t_c**3 + 7.64252e7 * t_c**3 * tc12 - 5.93091e6 * t_c**4 - 2.28294e7 * np.exp(-0.0503518 / t_c) * t_c**(-1.5), 1e7)

    def _ahe3_raw(tx):
        p = 0.0000461656 - 0.000460361 * tx - 0.0216009 * tx**2 + 0.0696278 * tx**3 + 7.34661 * tx**4 - 95.1232 * tx**5 + 391.131 * tx**6 - 187.237 * tx**7 + 86.1115 * tx**8 - 21.6302 * tx**9 + 3.60069 * tx**10 - 0.343228 * tx**11 + 0.0181067 * tx**12 - 0.000356815 * tx**13
        return max((1.0 / np.sqrt(tx)) * np.exp(-0.481029 * tx) / ((1.0 + 1.17918 * tx)**3) * p, 0.0)
    r_ahe3g = _ahe3_raw(t_c) if t_c >= 0.22 else _ahe3_raw(0.22) * (t_c / 0.22)**(-2.0 / 3.0) * np.exp(-12.826 * (t_c**(-1.0 / 3.0) - 0.22**(-1.0 / 3.0)))

    r_li7pa = tc13**(-2) * np.exp(-7.7339 / tc13) * max(-8.96541e7 + 3.86917e8 * tc13 + 4.97213e8 * tc13**2 - 2.58516e8 * t_c + 2.64448e7 * tc13**4 - 1.29464e6 * tc13**5 - 2.68313e7 * t_c**2 - 1.09411e8 * tc13**7 + 9.98996e7 * tc13**8, 0.0)
    r_adg = 14.82 * tc13**(-2) * np.exp(-7.435 / tc13) * (1.0 + 6.572 * t_c + 0.076 * t_c**2 + 0.0248 * t_c**3) + 82.8 * t_c**(-1.5) * np.exp(-7.904 / t_c)
    r_li6pa = tc13**(-2) * np.exp(-4.62619 / tc13) * max(-7.49662e7 + 2.05335e7 * tc13 + 3.95475e9 * tc13**2 - 1.94116e10 * t_c + 3.79074e10 * tc13**4 - 3.43138e10 * tc13**5 + 1.62629e10 * t_c**2 - 3.99652e9 * tc13**7 + 4.03339e8 * tc13**8, 0.0)

    def _atg_raw(tx):
        p = 0.0946142 - 4.92731 * tx + 99.359 * tx**2 - 989.812 * tx**3 + 4368.45 * tx**4 + 931.936 * tx**5 - 391.079 * tx**6 + 159.231 * tx**7 - 34.4076 * tx**8 + 3.3919 * tx**9 + 0.0175562 * tx**10 - 0.0362534 * tx**11 + 0.00311188 * tx**12 - 0.0000871447 * tx**13
        return max((1.0 / np.sqrt(tx)) * np.exp(-8.4e-7 * tx) / ((1.0 + 1.78617 * tx)**3) * p, 0.0)
    r_atg = _atg_raw(t_c) if t_c >= 0.15 else _atg_raw(0.15) * (t_c / 0.15)**(-2.0 / 3.0) * np.exp(-8.072 * (t_c**(-1.0 / 3.0) - 0.15**(-1.0 / 3.0)))

    r_tpg = 2.2e4 * tc13**(-2) * np.exp(-3.869 / tc13) * (1.0 + 0.108 * tc13 + 1.68 * tc13**2 + 1.26 * t_c + 0.551 * tc13**4 + 1.06 * tc13**5)
    r_be7na = 2.05e4 * (1.0 + 3760.0 * t_c)
    r_li7dna = max(1.71e6 * t_c**(-1.5) * np.exp(-3.246 / t_c) + 1.49e10 * t_c**(-1.5) * np.exp(-4.0894 / t_c) * (-2.1241 + 0.0257 / t_c + 2.6314 / tc13**2 - 4.1929 / tc13 + 4.1136 * tc13) + 1.66e11 * tc13**(-2) * np.exp(-10.254 / tc13), 0.0)
    r_be7dpa = 1.07e12 * tc13**(-2) * np.exp(-12.428 / tc13)
    r_he3ng = 66.2 * (1.0 + 9.05 * t_c)
    return {"png": r_png, "dpg": r_dpg, "ddn": r_ddn, "ddp": r_ddp, "tdn": r_tdn, "he3dp": r_he3dp, "he3np": r_he3np, "be7np": r_be7np, "ahe3g": r_ahe3g, "li7pa": r_li7pa, "adg": r_adg, "li6pa": r_li6pa, "atg": r_atg, "tpg": r_tpg, "be7na": r_be7na, "li7dna": r_li7dna, "be7dpa": r_be7dpa, "he3ng": r_he3ng}


REACTIONS = [
    ("png", (1, 0), (2,), True), ("dpg", (2, 1), (4,), True), ("ddn", (2, 2), (0, 4), False),
    ("ddp", (2, 2), (1, 3), False), ("tdn", (3, 2), (0, 5), False), ("he3dp", (4, 2), (1, 5), False),
    ("he3np", (4, 0), (1, 3), False), ("be7np", (8, 0), (1, 7), False), ("ahe3g", (5, 4), (8,), True),
    ("li7pa", (7, 1), (5, 5), False), ("adg", (5, 2), (6,), True), ("li6pa", (6, 1), (4, 5), False),
    ("atg", (5, 3), (7,), True), ("tpg", (3, 1), (5,), True), ("be7na", (8, 0), (5, 5), False),
    ("li7dna", (7, 2), (0, 5, 5), False), ("be7dpa", (8, 2), (1, 5, 5), False), ("he3ng", (4, 0), (5,), True),
]


def _build_db_info():
    RAD_COEF = ((M_U * MEV_PER_T9) / (2.0 * np.pi * HBARC_MEV_CM**2))**1.5 / N_AVO
    info = {}
    for key, (i1, i2), outs, is_rad in REACTIONS:
        Q_T9 = ((SP_M_OVER_MU[i1] + SP_M_OVER_MU[i2] - sum(SP_M_OVER_MU[k] for k in outs)) * M_U) / MEV_PER_T9
        sym_in = 2.0 if i1 == i2 else 1.0
        if is_rad:
            c = outs[0]
            mu_ab = (SP_M_OVER_MU[i1] * SP_M_OVER_MU[i2]) / SP_M_OVER_MU[c]
            info[key] = (Q_T9, RAD_COEF * mu_ab**1.5 * (SP_G[i1] * SP_G[i2] / SP_G[c]), True)
        elif len(outs) == 2:
            o1, o2 = outs
            sym_out = 2.0 if o1 == o2 else 1.0
            mu_in = (SP_M_OVER_MU[i1] * SP_M_OVER_MU[i2]) / (SP_M_OVER_MU[i1] + SP_M_OVER_MU[i2])
            mu_out = (SP_M_OVER_MU[o1] * SP_M_OVER_MU[o2]) / (SP_M_OVER_MU[o1] + SP_M_OVER_MU[o2])
            info[key] = (Q_T9, (sym_out / sym_in) * (mu_in / mu_out)**1.5 * (SP_G[i1] * SP_G[i2] / (SP_G[o1] * SP_G[o2])), False)
        else:
            info[key] = (Q_T9, 0.0, False)
    return info


DB_INFO = _build_db_info()


def _build_weak_splines(bg, tau_n):
    lnt = np.linspace(np.log(bg["t0"]), np.log(bg["tf"]), 200)
    gn, gp = np.zeros_like(lnt), np.zeros_like(lnt)
    for i, lt in enumerate(lnt):
        ti = np.exp(lt)
        gn[i], gp[i] = weak_np_rates(float(bg["T"](ti)), float(bg["Tnu"](ti)), tau_n=tau_n)
    sgn = interpolate.PchipInterpolator(lnt, np.log(gn))
    sgp = interpolate.PchipInterpolator(lnt, np.log(np.maximum(gp, 1e-300)))
    return (lambda t: float(np.exp(sgn(np.log(t)))), lambda t: float(np.exp(sgp(np.log(t)))) if t < 500.0 else 0.0)


def _bbn_rhs_jac(t_s, Y, bg, nb_f_NA, a_f, wfns, luna_dpg_scale, inc_nuc, extra_fn):
    T, Tnu, a = float(bg["T"](t_s)), float(bg["Tnu"](t_s)), float(bg["a"](t_s))
    T9 = T * T9_PER_MEV
    rho_b = nb_f_NA * (a_f / a)**3
    dY = np.zeros(9)
    J = np.zeros((9, 9))
    Gn, Gp = wfns[0](t_s), wfns[1](t_s)
    wf = Gn * Y[0] - Gp * Y[1]
    dY[0] -= wf; dY[1] += wf
    J[0, 0] -= Gn; J[0, 1] += Gp; J[1, 0] += Gn; J[1, 1] -= Gp
    if inc_nuc:
        rf = nuclear_rates_forward(T9, luna_dpg_scale=luna_dpg_scale)
        for key, (i1, i2), outs, is_rad in REACTIONS:
            r_f = rf[key]
            Q_T9, rev_p, _ = DB_INFO[key]
            kf = (rho_b / (2.0 if i1 == i2 else 1.0)) * r_f
            ff = kf * Y[i1] * Y[i2]
            arg = Q_T9 / T9
            if rev_p > 0.0 and arg < 300.0:
                eQ = np.exp(-arg)
                if is_rad:
                    kr = rev_p * T9**1.5 * eQ * r_f
                    fr = kr * Y[outs[0]]
                else:
                    o1, o2 = outs
                    kr = (rho_b / (2.0 if o1 == o2 else 1.0)) * rev_p * eQ * r_f
                    fr = kr * Y[o1] * Y[o2]
            else:
                kr, fr = 0.0, 0.0
            net = ff - fr
            dY[i1] -= net; dY[i2] -= net
            for o in outs:
                dY[o] += net
            df1, df2 = kf * Y[i2], kf * Y[i1]
            J[i1, i1] -= df1; J[i1, i2] -= df2; J[i2, i1] -= df1; J[i2, i2] -= df2
            for o in outs:
                J[o, i1] += df1; J[o, i2] += df2
            if kr > 0.0:
                if is_rad:
                    c = outs[0]
                    J[i1, c] += kr; J[i2, c] += kr; J[c, c] -= kr
                else:
                    o1, o2 = outs
                    dr1, dr2 = kr * Y[o2], kr * Y[o1]
                    J[i1, o1] += dr1; J[i1, o2] += dr2; J[i2, o1] += dr1; J[i2, o2] += dr2
                    for o in outs:
                        J[o, o1] -= dr1; J[o, o2] -= dr2
    if extra_fn is not None:
        dY += extra_fn(t_s, T, Tnu, Y)
    return dY, J


def run_bbn(eta_10=ETA_10_PDG26, tau_n=TAU_N_PDG26, N_eff=NEFF_STD, luna_dpg_scale=1.075, extra_rho_fn=None, extra_fn=None, bg=None, dense_output=False):
    if bg is None:
        bg = build_bbn_bg(N_eff=N_eff, extra_rho_fn=extra_rho_fn)
    T_f, a_f = float(bg["T"](bg["tf"])), float(bg["a"](bg["tf"]))
    nb_f_NA = (eta_10 * 1e-10) * (2.0 * ZETA3 / np.pi**2) * (T_f / HBARC_MEV_CM)**3 / N_AVO
    t_nuc = float(np.interp(-4.0 * MEV_PER_T9, -bg["T_arr"], bg["t_arr"]))
    wfns = _build_weak_splines(bg, tau_n)
    Y0 = np.zeros(9)
    Y0[0] = 1.0 / (1.0 + np.exp(Q_NP / 10.0)); Y0[1] = 1.0 - Y0[0]
    s1 = integrate.solve_ivp(
        lambda u, y: np.exp(u) * _bbn_rhs_jac(np.exp(u), y, bg, nb_f_NA, a_f, wfns, luna_dpg_scale, False, extra_fn)[0],
        [np.log(bg["t0"]), np.log(t_nuc)], Y0,
        jac=lambda u, y: np.exp(u) * _bbn_rhs_jac(np.exp(u), y, bg, nb_f_NA, a_f, wfns, luna_dpg_scale, False, extra_fn)[1],
        method="Radau", rtol=1e-8, atol=1e-18, dense_output=dense_output,
    )
    s2 = integrate.solve_ivp(
        lambda u, y: np.exp(u) * _bbn_rhs_jac(np.exp(u), y, bg, nb_f_NA, a_f, wfns, luna_dpg_scale, True, extra_fn)[0],
        [np.log(t_nuc), np.log(bg["tf"])], np.maximum(s1.y[:, -1], 0.0),
        jac=lambda u, y: np.exp(u) * _bbn_rhs_jac(np.exp(u), y, bg, nb_f_NA, a_f, wfns, luna_dpg_scale, True, extra_fn)[1],
        method="Radau", rtol=1e-8, atol=1e-18, dense_output=dense_output,
    )
    assert s2.status == 0
    Yf = np.maximum(s2.y[:, -1], 0.0)
    return {
        "Yp": float(4.0 * Yf[5]), "D_H": float(Yf[2] / Yf[1]), "He3_H": float((Yf[3] + Yf[4]) / Yf[1]),
        "Be7_H": float(Yf[8] / Yf[1]), "Li7_dir_H": float(Yf[7] / Yf[1]), "Li7_tot_H": float((Yf[7] + Yf[8]) / Yf[1]),
        "baryon_err": abs(float(np.sum(SP_A * Yf)) - 1.0),
        "bg": bg, "sol1": s1, "sol2": s2, "t_nuc": t_nuc, "wfns": wfns, "nb_f_NA": nb_f_NA, "a_f": a_f,
    }


def evolve_burst(base, t0_s, delta_Xn, t2_s=None, delta_Xn2=0.0):
    bg, nb_f_NA, a_f, wfns = base["bg"], base["nb_f_NA"], base["a_f"], base["wfns"]
    Y_s = np.maximum(base["sol2"].sol(np.log(t0_s)), 0.0)
    Y_s[0] += delta_Xn; Y_s[1] -= delta_Xn
    if t2_s is not None:
        sm = integrate.solve_ivp(
            lambda u, y: np.exp(u) * _bbn_rhs_jac(np.exp(u), y, bg, nb_f_NA, a_f, wfns, 1.075, True, None)[0],
            [np.log(t0_s), np.log(t2_s)], Y_s,
            jac=lambda u, y: np.exp(u) * _bbn_rhs_jac(np.exp(u), y, bg, nb_f_NA, a_f, wfns, 1.075, True, None)[1],
            method="Radau", rtol=1e-8, atol=1e-18,
        )
        Y_s = np.maximum(sm.y[:, -1], 0.0)
        Y_s[0] += delta_Xn2; Y_s[1] -= delta_Xn2
        t_start = t2_s
    else:
        t_start = t0_s
    se = integrate.solve_ivp(
        lambda u, y: np.exp(u) * _bbn_rhs_jac(np.exp(u), y, bg, nb_f_NA, a_f, wfns, 1.075, True, None)[0],
        [np.log(t_start), np.log(bg["tf"])], Y_s,
        jac=lambda u, y: np.exp(u) * _bbn_rhs_jac(np.exp(u), y, bg, nb_f_NA, a_f, wfns, 1.075, True, None)[1],
        method="Radau", rtol=1e-8, atol=1e-18,
    )
    Yf = np.maximum(se.y[:, -1], 0.0)
    return {"Yp": float(4.0 * Yf[5]), "D_H": float(Yf[2] / Yf[1]), "Be7_H": float(Yf[8] / Yf[1]), "Li7_dir_H": float(Yf[7] / Yf[1]), "Li7_tot_H": float((Yf[7] + Yf[8]) / Yf[1])}


def run_majoron_bbn(m_J_MeV, tau_J_s, Y_J0, bg0):
    s_init = ((4.0 / 3.0) * (np.pi**2 / 15.0) * 10.0**4 + sum(epm_thermo(10.0)[:2])) / 10.0 + (2.0 * np.pi**2 / 45.0) * (7.0 / 8.0) * 6.0 * 10.0**3
    t_max_dec = max(bg0["tf"], 25.0 * tau_J_s)
    T_tf, a_tf, Tnu_tf, H_tf = float(bg0["T"](bg0["tf"])), float(bg0["a"](bg0["tf"])), float(bg0["Tnu"](bg0["tf"])), bg0["Hf"]

    def bg_ext(t_s):
        if t_s <= bg0["tf"]:
            return float(bg0["T"](t_s)), float(bg0["Tnu"](t_s)), float(bg0["a"](t_s))
        sc = np.sqrt(1.0 + 2.0 * H_tf * (t_s - bg0["tf"]))
        return T_tf / sc, Tnu_tf / sc, a_tf * sc

    E0 = 0.5 * m_J_MeV
    t_nodes = np.geomspace(bg0["t0"], t_max_dec, 140)
    T_n, Tnu_n, a_n = np.array([bg_ext(t)[0] for t in t_nodes]), np.array([bg_ext(t)[1] for t in t_nodes]), np.array([bg_ext(t)[2] for t in t_nodes])
    dt_s = np.diff(t_nodes)
    T_m, Tnu_m, a_m = np.sqrt(T_n[:-1] * T_n[1:]), np.sqrt(Tnu_n[:-1] * Tnu_n[1:]), np.sqrt(a_n[:-1] * a_n[1:])
    CV, CA = 0.5 + 2.0 * SIN2_THW, 0.5
    ce_v, cm_v = CA**2 + CV**2, (CA - CV)**2 + (CA + CV - 2.0)**2
    pm = (7.0 * np.pi / 90.0) * G_F_MEV2**2 / HBAR_MEV_S
    be_nu = pm * (Tnu_m**4 * (10.0 / 3.0) + T_m**4 * (2.0 / 3.0) * ce_v * (T_m > M_E))
    be_el = pm * (T_m**4 * (2.0 / 3.0) * ce_v * (T_m > M_E))
    ae_c = pm * (Tnu_m**4 * (1.0 / 3.0) * ce_v)
    bm_nu = pm * (Tnu_m**4 * (10.0 / 3.0) + T_m**4 * (1.0 / 3.0) * cm_v * (T_m > M_E))
    bm_el = pm * (T_m**4 * (1.0 / 3.0) * cm_v * (T_m > M_E))
    am_c = pm * (Tnu_m**4 * (1.0 / 6.0) * cm_v)
    w_em = np.exp(-t_nodes[:-1] / tau_J_s) - np.exp(-t_nodes[1:] / tau_J_s)

    dGp2n, dGn2p, rho_nt = np.zeros(len(t_nodes)), np.zeros(len(t_nodes)), np.zeros(len(t_nodes))
    a4_nu, a4_em = np.zeros(len(t_nodes)), np.zeros(len(t_nodes))

    for j in range(len(dt_s)):
        if w_em[j] < 1e-18:
            continue
        cN = (1.0 / 3.0) * Y_J0 * s_init * w_em[j]
        ae = a_m[j]
        Se, Sm = 1.0, 1.0
        for k in range(j, len(dt_s)):
            Ek = E0 * (ae / a_m[k])
            ann = 1.0 if Ek * Tnu_m[k] > M_E**2 else 0.0
            Ge_n, Ge_e = Ek * be_nu[k], Ek * (be_el[k] + ae_c[k] * ann)
            Gm_n, Gm_e = Ek * bm_nu[k], Ek * (bm_el[k] + am_c[k] * ann)
            dSe = Se * (-np.expm1(-(Ge_n + Ge_e) * dt_s[k]))
            dSm = Sm * (-np.expm1(-(Gm_n + Gm_e) * dt_s[k]))
            if Ge_n + Ge_e > 0:
                a4_nu[k + 1:] += 2.0 * cN * Ek * a_m[k] * dSe * (Ge_n / (Ge_n + Ge_e))
                a4_em[k + 1:] += 2.0 * cN * Ek * a_m[k] * dSe * (Ge_e / (Ge_n + Ge_e))
            if Gm_n + Gm_e > 0:
                a4_nu[k + 1:] += 4.0 * cN * Ek * a_m[k] * dSm * (Gm_n / (Gm_n + Gm_e))
                a4_em[k + 1:] += 4.0 * cN * Ek * a_m[k] * dSm * (Gm_e / (Gm_n + Gm_e))
            Se -= dSe; Sm -= dSm
            En = E0 * (ae / a_n[k + 1])
            rho_nt[k + 1] += cN * En * (2.0 * Se + 4.0 * Sm) / (a_n[k + 1]**3)
            if t_nodes[k + 1] <= bg0["tf"] * 1.1 and Se > 1e-12:
                ncm3 = (cN * Se / a_n[k + 1]**3) / HBARC_MEV_CM**3
                Ee_p = En - Q_NP
                if Ee_p > M_E:
                    lnE = np.log(En)
                    gam = -0.07056 + 0.02018 * lnE - 0.001953 * lnE**3
                    dGp2n[k + 1] += ncm3 * (1e-43 * Ee_p * np.sqrt(Ee_p**2 - M_E**2) * En**gam) * C_CM_S
                Ee_n = En + Q_NP
                dGn2p[k + 1] += ncm3 * (9.52e-44 * Ee_n * np.sqrt(Ee_n**2 - M_E**2)) * C_CM_S

    rho_nu_ext = rho_nt + a4_nu / a_n**4
    rho_em_ext = a4_em / a_n**4
    rho_g_end = (np.pi**2 / 15.0) * T_n[-1]**4
    dNeff = (8.0 / 7.0) * (11.0 / 4.0)**(4.0 / 3.0) * (rho_nu_ext[-1] / rho_g_end) - NEFF_STD * (rho_em_ext[-1] / rho_g_end)

    lnt_n = np.log(t_nodes)
    s_p2n = interpolate.PchipInterpolator(lnt_n, dGp2n, extrapolate=True)
    s_n2p = interpolate.PchipInterpolator(lnt_n, dGn2p, extrapolate=True)
    s_rext = interpolate.PchipInterpolator(lnt_n, rho_nu_ext + rho_em_ext, extrapolate=True)

    bg_J = build_bbn_bg(
        extra_rho_fn=lambda t, T, a: m_J_MeV * Y_J0 * s_init * a**(-3) * np.exp(-t / tau_J_s) + float(max(s_rext(np.clip(np.log(t), lnt_n[0], lnt_n[-1])), 0.0))
    )

    def ext_fn(t, T, Tnu, Y):
        lt = np.clip(np.log(t), lnt_n[0], lnt_n[-1])
        fl = float(max(s_p2n(lt), 0.0)) * Y[1] - float(max(s_n2p(lt), 0.0)) * Y[0]
        o = np.zeros(9); o[0] += fl; o[1] -= fl
        return o

    r = run_bbn(bg=bg_J, extra_fn=ext_fn)
    r["dNeff"] = float(dNeff)
    return r


# =============================================================================
# 3. Ganguly Table 1 Solver & Small-Angle SN 1987A ALP Bound (Muller et al. 2304.01060)
# =============================================================================
GANGULY_TAB1 = {
    1.00e5: {1e2: (2.54e-5, 1.67, 6.64e6, 4.63e-10, 2.04e5, 1.15e4, 1.25e6), 1e3: (2.57e-5, 4.60, 6.64e6, 4.59e-10, 4.11e5, 1.44e4, 1.21e6), 1e4: (2.53e-5, 2.67, 6.64e6, 4.63e-10, 1.24e5, 1.22e4, 1.16e6)},
    3.98e5: {1e2: (2.54e-5, 1.67, 2.77e8, 4.63e-10, 2.04e5, 1.15e4, 6.59e7), 1e3: (2.57e-5, 4.60, 2.77e8, 4.59e-10, 4.10e5, 1.45e4, 6.53e7), 1e4: (2.53e-5, 2.67, 2.77e8, 4.62e-10, 1.22e5, 1.21e4, 6.45e7)},
    1.58e6: {1e2: (2.54e-5, 1.67, 9.66e8, 4.63e-10, 2.04e5, 1.14e4, 2.50e8), 1e3: (2.57e-5, 4.60, 9.66e8, 4.60e-10, 4.12e5, 1.43e4, 2.50e8), 1e4: (2.53e-5, 2.67, 9.66e8, 4.64e-10, 1.25e5, 1.22e4, 2.49e8)},
    6.31e6: {1e2: (2.54e-5, 1.67, 1.13e9, 4.63e-10, 2.05e5, 1.12e4, 3.21e8), 1e3: (2.57e-5, 4.60, 1.13e9, 4.61e-10, 4.17e5, 1.39e4, 3.24e8), 1e4: (2.53e-5, 2.67, 1.13e9, 4.66e-10, 1.29e5, 1.24e4, 3.27e8)},
    2.51e7: {1e2: (2.54e-5, 1.67, 9.25e8, 4.63e-10, 2.06e5, 1.10e4, 2.84e8), 1e3: (2.57e-5, 4.60, 9.25e8, 4.62e-10, 4.21e5, 1.35e4, 2.89e8), 1e4: (2.53e-5, 2.67, 9.25e8, 4.68e-10, 1.34e5, 1.26e4, 2.95e8)},
    1.00e8: {1e2: (2.54e-5, 1.67, 8.47e8, 4.63e-10, 2.06e5, 1.09e4, 2.66e8), 1e3: (2.57e-5, 4.60, 8.47e8, 4.62e-10, 4.23e5, 1.33e4, 2.72e8), 1e4: (2.53e-5, 2.67, 8.47e8, 4.68e-10, 1.36e5, 1.26e4, 2.79e8)},
}


def solve_ganguly_yields(a1, b1, c1, a2, b2, c2, d2, DH_target=2.508e-5, Li_target=1.45e-10):
    def Yp_of_YJ(YJ):
        r = (a1 + b1 * YJ) / DH_target
        return np.log(r) / c1 if r > 1.0 else 0.0

    def Li_of_YJ(YJ):
        return a2 * (np.exp(-b2 * YJ) + c2 * YJ) * np.exp(-d2 * Yp_of_YJ(YJ))

    res_m = optimize.minimize_scalar(Li_of_YJ, bounds=(1e-8, min(2e-4, 15.0 / b2)), method="bounded")
    if res_m.fun > Li_target:
        return None
    YJ = optimize.brentq(lambda y: Li_of_YJ(y) - Li_target, 1e-9, res_m.x)
    return float(YJ), float(Yp_of_YJ(YJ))


def sn1987a_tau_min(m_a_MeV, F_lim_cm2=1.78, M_prog=18.0):
    C0_MeV = (1.73 * M_prog - 9.74) * 1e78
    w0_MeV = 1.77 * M_prog + 59.3
    alpha_sn = -0.0254 * M_prog + 2.94
    d_SN_cm = 51.4 * 3.08567758e21
    R_star_s = 3.0e12 / C_CM_S
    t_max_s = 223.0
    x12, w12 = np.polynomial.legendre.leggauss(12)
    wa_min = max(m_a_MeV * 1.0001, 25.0)
    wa = 0.5 * (800.0 - wa_min) * _GL64_X + 0.5 * (800.0 + wa_min)
    dwa = 0.5 * (800.0 - wa_min) * _GL64_W
    pa = np.sqrt(wa**2 - m_a_MeV**2)
    spec = C0_MeV * (wa / w0_MeV)**alpha_sn * np.exp(-(1.0 + alpha_sn) * wa / w0_MeV)
    wg_min = np.maximum.reduce([np.full_like(wa, 25.0), 0.5 * (wa - pa), (m_a_MeV**2 * R_star_s) / (2.0 * pa * t_max_s)])
    wg_max = np.minimum(100.0, 0.5 * (wa + pa))
    dwg = np.maximum(wg_max - wg_min, 0.0)
    wg = wg_min[:, None] + 0.5 * dwg[:, None] * (x12[None, :] + 1.0)

    def F_tau(lg):
        g_MeVinv = (10.0**lg) * 1e-3
        tau_s = HBAR_MEV_S / ((g_MeVinv**2 * m_a_MeV**3) / (64.0 * np.pi))
        ae = R_star_s * m_a_MeV / (tau_s * pa)
        be = (2.0 * t_max_s / (tau_s * m_a_MeV)) * wg
        inner = 0.5 * dwg * np.sum(w12[None, :] * np.exp(-ae[:, None]) * (-np.expm1(ae[:, None] - be)), axis=1)
        return (g_MeVinv**2 / (2.0 * np.pi * d_SN_cm**2)) * np.sum(dwa * (spec / pa) * inner), tau_s

    sol = optimize.brentq(lambda lg: np.log10(max(F_tau(lg)[0], 1e-30)) - np.log10(F_lim_cm2), -13.0, -9.5)
    return float(F_tau(sol)[1]), float(10.0**sol)


# =============================================================================
# 4. Main Verification Driver (Reproduces Every Number in SOLUTION.md + Asserts)
# =============================================================================
def main():
    t_all = time.time()
    print("=" * 92)
    print("PC-000121 VERIFICATION SUITE — 2026 BSM LITHIUM AUDITS & VARIATIONAL THEOREMS (REV. 2)")
    print("=" * 92)

    # -------------------------------------------------------------------------
    # PART 1: Stiff 9-Species SBBN Validation
    # -------------------------------------------------------------------------
    print("\n[1] SBBN Network Validation (PDG 2026: eta_10=6.12, tau_n=878.4s, N_eff=3.044)")
    bg_std = build_bbn_bg(N_eff=NEFF_STD, T_final=4.5e-3)
    base = run_bbn(bg=bg_std, dense_output=True)
    s_eta = run_bbn(eta_10=ETA_10_PDG26 * 1.01, bg=bg_std)
    s_neff = run_bbn(N_eff=NEFF_STD + 0.1)
    dlnD_dlneta = np.log(s_eta["D_H"] / base["D_H"]) / np.log(1.01)
    dlnLi_dlneta = np.log(s_eta["Li7_tot_H"] / base["Li7_tot_H"]) / np.log(1.01)
    dYp_dNeff = (s_neff["Yp"] - base["Yp"]) / 0.1
    print(f"  SBBN: Y_p={base['Yp']:.5f}, 1e5 D/H={base['D_H']*1e5:.4f}, 1e5 3He/H={base['He3_H']*1e5:.4f}, "
          f"1e10 (7Li+7Be)/H={base['Li7_tot_H']*1e10:.4f} (7Be frac={base['Be7_H']/base['Li7_tot_H']:.3f}, baryon_err={base['baryon_err']:.2e})")
    print(f"  Sensitivities: dln(D/H)/dln(eta)={dlnD_dlneta:.3f}, dln(7Li)/dln(eta)={dlnLi_dlneta:.3f}, dYp/dNeff={dYp_dNeff:.4f}")
    assert base["baryon_err"] < 1e-13
    assert abs(base["Yp"] - 0.2470) < 0.0005
    assert abs(base["D_H"] * 1e5 - 2.518) < 0.015
    assert abs(base["Li7_tot_H"] * 1e10 - 4.746) < 0.05
    assert -1.70 < dlnD_dlneta < -1.58 and 2.00 < dlnLi_dlneta < 2.20 and 0.0125 < dYp_dNeff < 0.0145

    # -------------------------------------------------------------------------
    # PART 2: EM Cascade Conservation, Grid Convergence & Validation vs ACROPOLIS & Ganguly Table 1
    # -------------------------------------------------------------------------
    print("\n[2] QED EM Cascade Conservation, Convergence & Validation vs ACROPOLIS & Ganguly Table 1")
    T_t, Ein = 5e-3, 10.0
    Eq = np.linspace(1e-4, Ein * (1.0 - 1e-6), 4000)
    r_pp = np.sum(K_PP(Eq, Ein, T_t)) * (Eq[1] - Eq[0]) / Gamma_PP(Ein, T_t)
    r_cs = np.sum(K_CS_gamma(Eq, Ein, T_t)) * (Eq[1] - Eq[0]) / Gamma_CS(Ein, T_t)
    Eq_bh = np.linspace(M_E + 1e-4, Ein - M_E - 1e-4, 4000)
    r_bh = np.sum(K_BH_e(Eq_bh, Ein, T_t)) * (Eq_bh[1] - Eq_bh[0]) / Gamma_BH(Ein, T_t)
    Eq_ic = np.geomspace(1e-5, Ein - M_E - 1e-4, 150)
    r_ic = float(np.trapezoid(K_IC_gamma(Eq_ic, Ein, 3e-3), Eq_ic) / Gamma_IC(Ein, 3e-3))
    print(f"  Conservation ratios: PP={r_pp:.5f} (2.0), CS={r_cs:.5f} (1.0), BH={r_bh:.5f} (1.0), IC={r_ic:.5f} (1.0)")
    assert abs(r_pp - 2.0) < 0.005 and abs(r_cs - 1.0) < 0.005 and abs(r_bh - 1.0) < 0.005 and abs(r_ic - 1.0) < 0.01

    # Internal grid-refinement convergence at short-lifetime opacity-cliff points (N=64 vs 96 vs 128)
    print("  Grid convergence (N_grid = 64 vs 96 vs 128) & pointwise match to ACROPOLIS (NE_pd=600) at 39 MeV:")
    for E0_c, T_c, ac600 in [(10.0, float(T_of_t_MeV(3.98e5)), 3.6833e6)] + [(19.5, T_c, ac600) for T_c, ac600 in ACROPOLIS_REF_39MEV_NE600]:
        k64 = photodis_efficiency(E0_c, T_c, N_grid=64)["K_D"]
        k96 = photodis_efficiency(E0_c, T_c, N_grid=96)["K_D"]
        k128 = photodis_efficiency(E0_c, T_c, N_grid=128)["K_D"]
        print(f"    E0={E0_c:4.1f} MeV, T={T_c*1e3:5.3f} keV: K_D(64/96/128)={k64:.3e}/{k96:.3e}/{k128:.3e} "
              f"(96/128={k96/k128:.4f}) | AC600={ac600:.3e} (V96/AC600={k96/ac600:.4f})")
        assert abs(k96 / k128 - 1.0) < 0.015
        assert 0.94 < k96 / ac600 < 1.09

    # Full 6-lifetime benchmark at m_phi = 20 MeV vs BOTH ACROPOLIS (NE_pd=150) and Ganguly Table 1
    tp_tab = np.array(sorted(GANGULY_TAB1.keys()))
    _, _, c20 = compute_cascade_coeffs(20.0, tp_tab, n_t=36, N_grid=96)
    print("\n  m_phi = 20 MeV Benchmark across ALL 6 Ganguly Table 1 lifetimes (N_grid=96, n_t=36):")
    print(f"  {'tau_phi [s]':>11s} | {'c1_ours':>10s} {'c1_ACROP':>10s} {'V/AC':>6s} | {'c1_G26':>10s} {'V/G26':>6s} {'AC/G26':>6s} | {'d2_ours':>10s} {'d2_G26':>10s} {'d2/G26':>6s}")
    for tp in tp_tab:
        c1g, d2g = GANGULY_TAB1[tp][1e3][2], GANGULY_TAB1[tp][1e3][6]
        c1ac = ACROPOLIS_REF_20MEV[tp]
        c1v, d2v = c20[tp]["K_D"], c20[tp]["K_7Be"]
        print(f"  {tp:11.2e} | {c1v:10.3e} {c1ac:10.3e} {c1v/c1ac:6.3f} | {c1g:10.3e} {c1v/c1g:6.3f} {c1ac/c1g:6.3f} | {d2v:10.3e} {d2g:10.3e} {d2v/d2g:6.3f}")
        if tp >= 3.98e5:
            assert 0.96 < c1v / c1ac < 1.02
        else:
            assert 1.04 < c1v / c1ac < 1.10  # AC150 is ~8% below its continuum limit at 1e5 s

    # -------------------------------------------------------------------------
    # PART 3: Audit A1 — Ganguly et al. (2604.01324) Direct Table 1 + Module 1 Majoron Audit
    # -------------------------------------------------------------------------
    print("\n[3] Audit A1: Ganguly et al. (2604.01324) COBE/FIRAS & 2026 CMB-PAS / DESI / LBT Audit (m_phi=20 MeV)")
    m_phi = 20.0
    DH_obs = OBS["DH_PDG26"][0]
    for tp in [1.58e6, 6.31e6, 2.51e7, 1.00e8]:
        mu_mY, y_mY = cmb_mu_y_per_mY(tp)
        s_c = solve_ganguly_yields(*GANGULY_TAB1[tp][1e3], DH_target=DH_obs, Li_target=1.45e-10)
        s_2 = solve_ganguly_yields(*GANGULY_TAB1[tp][1e3], DH_target=DH_obs, Li_target=1.95e-10)
        print(f"  Table1 tau_phi={tp:.2e}s (tau_J=1e3s): Y_J={s_c[0]:.2e}, Y_phi={s_c[1]:.3e} | mu(cen)={mu_mY*m_phi*s_c[1]:.3e}, mu(2sLi)={mu_mY*m_phi*s_2[1]:.3e}, y(cen)={y_mY*m_phi*s_c[1]:.2e}")

    c1_spl = interpolate.PchipInterpolator(np.log10(tp_tab), np.log10([GANGULY_TAB1[t][1e3][2] for t in tp_tab]))
    d2_spl = interpolate.PchipInterpolator(np.log10(tp_tab), np.log10([GANGULY_TAB1[t][1e3][6] for t in tp_tab]))
    a1, b1, _, a2, b2, c2, _ = GANGULY_TAB1[6.31e6][1e3]

    def mu_tab1(tp, li_t, dh_t=DH_obs):
        sol = solve_ganguly_yields(a1, b1, 10.0**float(c1_spl(np.log10(tp))), a2, b2, c2, 10.0**float(d2_spl(np.log10(tp))), DH_target=dh_t, Li_target=li_t)
        return cmb_mu_y_per_mY(tp)[0] * m_phi * sol[1]

    t_f96_c = 10.0**optimize.brentq(lambda lt: mu_tab1(10.0**lt, 1.45e-10) - OBS["mu_Fixsen96"], 6.0, 8.2)
    t_bf22_c = 10.0**optimize.brentq(lambda lt: mu_tab1(10.0**lt, 1.45e-10) - OBS["mu_BF22"], 6.0, 8.2)
    t_f96_2 = 10.0**optimize.brentq(lambda lt: mu_tab1(10.0**lt, 1.95e-10) - OBS["mu_Fixsen96"], 6.0, 8.2)
    t_bf22_2 = 10.0**optimize.brentq(lambda lt: mu_tab1(10.0**lt, 1.95e-10) - OBS["mu_BF22"], 6.0, 8.2)
    ts20_3s, _ = sn1987a_tau_min(20.0, 1.78)
    mu_sn3_c = mu_tab1(ts20_3s, 1.45e-10)
    mu_sn3_2 = mu_tab1(ts20_3s, 1.95e-10)
    mu_sn169_c = mu_tab1(ts20_3s / 1.69, 1.45e-10)
    mu_sn169_2 = mu_tab1(ts20_3s / 1.69, 1.95e-10)
    mu_sn2x_c = mu_tab1(0.5 * ts20_3s, 1.45e-10)
    mu_sn2x_2 = mu_tab1(0.5 * ts20_3s, 1.95e-10)
    mu_18_c = mu_tab1(1.80e6, 1.45e-10)
    mu_18_2 = mu_tab1(1.80e6, 1.95e-10)
    print(f"  Table1 COBE/FIRAS cutoffs (tau_J=1e3s, tau_SN3s={ts20_3s:.3e}s):")
    print(f"    Central Li=1.45e-10: tau_max(F96)={t_f96_c:.2e}s, tau_max(BF22)={t_bf22_c:.2e}s | mu@SN(1x)={mu_sn3_c:.2e}, mu@1.80e6s={mu_18_c:.2e}, mu@SN/1.69={mu_sn169_c:.2e}, mu@SN/2={mu_sn2x_c:.2e}")
    print(f"    PDG 2s  Li=1.95e-10: tau_max(F96)={t_f96_2:.2e}s, tau_max(BF22)={t_bf22_2:.2e}s | mu@SN(1x)={mu_sn3_2:.2e}, mu@1.80e6s={mu_18_2:.2e}, mu@SN/1.69={mu_sn169_2:.2e}, mu@SN/2={mu_sn2x_2:.2e}")
    assert 2.0e7 < t_f96_c < 2.4e7 and 1.0e7 < t_bf22_c < 1.3e7
    assert mu_sn3_c > 3.0e-6 and mu_sn3_2 > 2.3e-6
    assert mu_sn2x_c > 6.0e-7 and mu_sn2x_2 > 5.0e-7

    # Typo robustness audit: raw uncorrected c2=1.35e5 at tau_phi=2.51e7s & row-omitted Table 1 interpolation
    a1_25, b1_25, c1_25, a2_25, b2_25, _, d2_25 = GANGULY_TAB1[2.51e7][1e3]
    assert solve_ganguly_yields(a1_25, b1_25, c1_25, a2_25, b2_25, 1.35e5, d2_25, DH_target=DH_obs, Li_target=1.95e-10) is None
    res_raw_c2 = optimize.minimize_scalar(
        lambda lyj: a2_25 * (np.exp(-b2_25 * 10.0**lyj) + 1.35e5 * 10.0**lyj) * np.exp(-d2_25 * max(np.log((a1_25 + b1_25 * 10.0**lyj) / DH_obs) / c1_25, 0.0)),
        bounds=(-8.0, -4.0), method="bounded",
    )
    tp_no25 = np.array([t for t in tp_tab if abs(t - 2.51e7) > 1e5])
    c1_spl_no25 = interpolate.PchipInterpolator(np.log10(tp_no25), np.log10([GANGULY_TAB1[t][1e3][2] for t in tp_no25]))
    d2_spl_no25 = interpolate.PchipInterpolator(np.log10(tp_no25), np.log10([GANGULY_TAB1[t][1e3][6] for t in tp_no25]))

    def mu_tab1_no25(tp, li_t):
        sol = solve_ganguly_yields(a1, b1, 10.0**float(c1_spl_no25(np.log10(tp))), a2, b2, c2, 10.0**float(d2_spl_no25(np.log10(tp))), DH_target=DH_obs, Li_target=li_t)
        return cmb_mu_y_per_mY(tp)[0] * m_phi * sol[1]

    t_f96_no25_c = 10.0**optimize.brentq(lambda lt: mu_tab1_no25(10.0**lt, 1.45e-10) - OBS["mu_Fixsen96"], 6.0, 8.2)
    t_bf22_no25_c = 10.0**optimize.brentq(lambda lt: mu_tab1_no25(10.0**lt, 1.45e-10) - OBS["mu_BF22"], 6.0, 8.2)
    t_f96_no25_2 = 10.0**optimize.brentq(lambda lt: mu_tab1_no25(10.0**lt, 1.95e-10) - OBS["mu_Fixsen96"], 6.0, 8.2)
    t_bf22_no25_2 = 10.0**optimize.brentq(lambda lt: mu_tab1_no25(10.0**lt, 1.95e-10) - OBS["mu_BF22"], 6.0, 8.2)
    print("  Table1 c2=1.35e5 typo audit:")
    print(f"    Raw c2=1.35e5 at 2.51e7s: global min 1e10 Li/H = {res_raw_c2.fun*1e10:.2f} (>1.95 -> unphysical, no solution)")
    print(f"    Row-omitted Table1 (drop 2.51e7s): cen tau_max={t_f96_no25_c:.2e}s (F96) / {t_bf22_no25_c:.2e}s (BF22); 2sLi={t_f96_no25_2:.2e}s / {t_bf22_no25_2:.2e}s")
    assert res_raw_c2.fun > 2.5e-10
    assert 2.2e7 < t_f96_no25_c < 2.8e7 and 1.1e7 < t_bf22_no25_c < 1.4e7

    # Direct verification of Module 1 Majoron solution points across 15 lifetimes for ALL 3 N_eff datasets
    print("\n  Direct Module 1 Majoron (m_J=100 MeV) verification across tau_J (d2/c1=0.2867):")
    r_d2c1 = 3.24e8 / 1.13e9
    Yp_obs, Yp_sig = OBS["Yp_LBT26"]
    N_pas, s_pas = OBS["Neff_CMBPAS_noEE"]
    N_pEE, s_pEE = OBS["Neff_CMBPAS_withEE"]
    N_des, s_des = OBS["Neff_CMBPAS_DESI_noEE"]
    maj_pts = [
        (40.0, 2.03e-5), (50.0, 1.58e-5), (60.0, 1.29e-5), (75.0, 1.02e-5),
        (90.0, 8.42e-6), (100.0, 7.57e-6), (200.0, 4.13e-6), (350.0, 3.04e-6),
        (500.0, 2.77e-6), (1000.0, 2.90e-6), (1400.0, 3.26e-6), (1500.0, 3.36e-6),
        (2500.0, 4.44e-6), (2600.0, 4.55e-6), (4000.0, 6.13e-6),
    ]
    maj_rows = []
    for tau_J, YJ in maj_pts:
        rj = run_majoron_bbn(100.0, tau_J, YJ, bg_std)
        Li_f = rj["Li7_tot_H"] * (max(rj["D_H"] / DH_obs, 1.0)**(-r_d2c1))
        N_v = NEFF_STD + rj["dNeff"]
        c2_p = ((rj["Yp"] - Yp_obs) / Yp_sig)**2 + ((N_v - N_pas) / s_pas)**2
        c2_e = ((rj["Yp"] - Yp_obs) / Yp_sig)**2 + ((N_v - N_pEE) / s_pEE)**2
        c2_d = ((rj["Yp"] - Yp_obs) / Yp_sig)**2 + ((N_v - N_des) / s_des)**2
        maj_rows.append((tau_J, rj["Yp"], rj["dNeff"], c2_p, c2_e, c2_d))
        print(f"    tau_J={tau_J:5.0f}s Y_J={YJ:.2e}: 1e5 D1={rj['D_H']*1e5:.3f}, 1e10 Li_f={Li_f*1e10:.3f}, "
              f"Yp={rj['Yp']:.5f}, dNeff={rj['dNeff']:.4f} | "
              f"PAS={c2_p:5.2f}(p={stats.chi2.sf(c2_p,2):.4f}) wEE={c2_e:5.2f}(p={stats.chi2.sf(c2_e,2):.4f}) "
              f"DESI={c2_d:5.2f}(p={stats.chi2.sf(c2_d,2):.4f})")
        assert abs(Li_f * 1e10 - 1.45) < 0.03

    c95 = float(stats.chi2.ppf(0.95, 2))
    ta_m = np.array([r[0] for r in maj_rows])
    dNeff_min = min(r[2] for r in maj_rows)
    windows = {}
    for lbl, col in [("CMB-PAS (noEE)", 3), ("CMB-PAS (withEE)", 4), ("CMB-PAS + DESI", 5)]:
        c2a = np.array([r[col] for r in maj_rows])
        im = int(np.argmin(c2a))
        t_lo = float(10.0**np.interp(c95, c2a[:im + 1][::-1], np.log10(ta_m[:im + 1][::-1])))
        t_hi = float(10.0**np.interp(c95, c2a[im:], np.log10(ta_m[im:])))
        windows[lbl] = (t_lo, t_hi, float(c2a[im]))
        print(f"    95% CL Majoron window [{lbl:16s}]: tau_J in [{t_lo:5.1f}, {t_hi:5.0f}] s (min chi2={c2a[im]:.2f}, p={stats.chi2.sf(c2a[im],2):.4f} at {ta_m[im]:.0f}s)")
    assert dNeff_min > 0.048
    assert 85.0 < windows["CMB-PAS (noEE)"][0] < 92.0 and 1380.0 < windows["CMB-PAS (noEE)"][1] < 1430.0
    assert 48.0 < windows["CMB-PAS + DESI"][0] < 55.0 and 2520.0 < windows["CMB-PAS + DESI"][1] < 2630.0

    # -------------------------------------------------------------------------
    # PART 4: Audit A2 — General (m_phi, tau_phi) SN 1987A vs COBE/FIRAS Pincer
    # -------------------------------------------------------------------------
    print("\n[4] Audit A2: General (m_phi, tau_phi) SN 1987A vs COBE/FIRAS Pincer Closure (+ ACROPOLIS Check)")
    t_sn_442, _ = sn1987a_tau_min(4.42, 1.78)
    K_Be_442 = photodis_efficiency(2.21, 1e-4, N_grid=96)["K_7Be"]
    Yphi_442 = np.log(base["Li7_tot_H"] / 1.95e-10) / K_Be_442
    mu_442 = cmb_mu_y_per_mY(t_sn_442)[0] * 4.42 * Yphi_442
    mu_442_169 = cmb_mu_y_per_mY(t_sn_442 / 1.69)[0] * 4.42 * Yphi_442
    mu_442_2x = cmb_mu_y_per_mY(0.5 * t_sn_442)[0] * 4.42 * Yphi_442
    print(f"  Sub-D-threshold photophilic ALP (m_phi=4.42 MeV): tau_SN(3s)={t_sn_442:.2e}s, "
          f"mu >= {mu_442:.2e} ({mu_442/OBS['mu_Fixsen96']:.1f}x F96) | "
          f"1.69x weaker SN: {mu_442_169:.2e} | 2x weaker SN: {mu_442_2x:.2e} ({mu_442_2x/OBS['mu_Fixsen96']:.1f}x F96 -> EXCLUDED)")
    assert mu_442 > 45.0 * OBS["mu_Fixsen96"] and mu_442_2x > 30.0 * OBS["mu_Fixsen96"]

    masses = [4.8, 5.2, 5.6, 6.0, 6.6, 10.0, 15.0, 20.0, 28.0, 35.0, 39.0]
    pincer_rows = []
    cascade_cache = {}
    print(f"  {'m_phi':>5s} | {'tau_SN(3s)':>10s} {'tau_SN(2s)':>10s} | {'tmax(F96)':>10s} {'tmax(BF22)':>10s} | "
          f"{'mu_1x(c/2s)':>19s} | {'mu_1.69xW(c)':>12s} {'mu_2xW(c/2s)':>19s} | {'V/AC@SN':>7s}")
    for mp in masses:
        ts3, _ = sn1987a_tau_min(mp, 1.78)
        ts2, _ = sn1987a_tau_min(mp, 1.19)
        ts_169, ts_2x = ts3 / 1.69, 0.5 * ts3
        t_scan = np.sort(np.unique(np.concatenate([np.geomspace(max(1.5e5, 0.45 * ts3), 2e8, 28), [ts_2x, ts_169, ts3, ts2]])))
        _, _, c_mp = compute_cascade_coeffs(mp, t_scan, n_t=36, N_grid=96)
        if mp in (5.2, 20.0, 39.0):
            cascade_cache[mp] = (ts3, t_scan, c_mp)
        mu_c, mu_2 = [], []
        for t in t_scan:
            sc = solve_ganguly_yields(a1, b1, c_mp[t]["K_D"], a2, b2, c2, c_mp[t]["K_7Be"], DH_target=DH_obs, Li_target=1.45e-10)
            s2 = solve_ganguly_yields(a1, b1, c_mp[t]["K_D"], a2, b2, c2, c_mp[t]["K_7Be"], DH_target=DH_obs, Li_target=1.95e-10)
            mm = cmb_mu_y_per_mY(t)[0] * mp
            mu_c.append(mm * sc[1] if sc else np.nan)
            mu_2.append(mm * s2[1] if s2 else np.nan)
        mu_c, mu_2 = np.array(mu_c), np.array(mu_2)
        m_sn = t_scan >= ts3 * (1.0 - 1e-9)
        m_169 = t_scan >= ts_169 * (1.0 - 1e-9)
        m_2x = t_scan >= ts_2x * (1.0 - 1e-9)
        mmc, mm2 = float(np.nanmin(mu_c[m_sn])), float(np.nanmin(mu_2[m_sn]))
        mmc_169, mm2_169 = float(np.nanmin(mu_c[m_169])), float(np.nanmin(mu_2[m_169]))
        mmc_2x, mm2_2x = float(np.nanmin(mu_c[m_2x])), float(np.nanmin(mu_2[m_2x]))

        def _ftm(arr, lim):
            ix = np.where(m_sn & (arr > lim))[0]
            if len(ix) == 0:
                return np.inf
            k = ix[0]
            if t_scan[k] <= ts3 * (1.0 + 1e-6):
                return 0.0
            return float(10.0**np.interp(np.log10(lim), [np.log10(arr[k - 1]), np.log10(arr[k])], [np.log10(t_scan[k - 1]), np.log10(t_scan[k])]))

        tf96, tbf22 = _ftm(mu_c, OBS["mu_Fixsen96"]), _ftm(mu_c, OBS["mu_BF22"])
        if mp == 20.0:
            tf96_2s_20, tbf22_2s_20 = _ftm(mu_2, OBS["mu_Fixsen96"]), _ftm(mu_2, OBS["mu_BF22"])
        ac_str = f"{c_mp[ts3]['K_D'] / ACROPOLIS_REF_MULTIMASS_SN[mp][1]:7.4f}" if mp in ACROPOLIS_REF_MULTIMASS_SN else "    ---"
        pincer_rows.append((mp, ts3, ts2, tf96, tbf22, mmc, mm2, mmc_169, mm2_169, mmc_2x, mm2_2x))
        print(f"  {mp:5.1f} | {ts3:10.2e} {ts2:10.2e} | {tf96:10.2e} {tbf22:10.2e} | "
              f"{mmc:9.2e}/{mm2:9.2e} | {mmc_169:12.2e} {mmc_2x:9.2e}/{mm2_2x:9.2e} | {ac_str}")

    print(f"  Direct QED cascade at m_phi=20.0 MeV (PDG 2s Li=1.95e-10): tau_max(F96)={tf96_2s_20:.2e}s, tau_max(BF22)={tbf22_2s_20:.2e}s")
    m_a = np.array([r[0] for r in pincer_rows])
    for lbl, i_c, i_2 in [("Baseline 1x SN1987A", 5, 6), ("1.69x weaker (+30% g_agamma)", 7, 8), ("2.0x weaker (+41% g_agamma)", 9, 10)]:
        mc_a = np.array([r[i_c] for r in pincer_rows])
        m2_a = np.array([r[i_2] for r in pincer_rows])
        m_f96_c = float(np.interp(np.log10(OBS["mu_Fixsen96"]), np.log10(mc_a[::-1]), m_a[::-1]))
        m_bf22_c = float(np.interp(np.log10(OBS["mu_BF22"]), np.log10(mc_a[::-1]), m_a[::-1]))
        m_f96_2 = float(np.interp(np.log10(OBS["mu_Fixsen96"]), np.log10(m2_a[::-1]), m_a[::-1]))
        m_bf22_2 = float(np.interp(np.log10(OBS["mu_BF22"]), np.log10(m2_a[::-1]), m_a[::-1]))
        m_pix_c = float(np.interp(np.log10(OBS["mu_PIXIE_1s"]), np.log10(mc_a[::-1]), m_a[::-1])) if mc_a[-1] < OBS["mu_PIXIE_1s"] else 39.0
        print(f"  Critical Pincer Closure [{lbl:28s}]: F96={m_f96_c:.2f}/{m_f96_2:.2f} MeV, BF22={m_bf22_c:.2f}/{m_bf22_2:.2f} MeV | "
              f"mu(39 MeV)={mc_a[-1]:.2e}/{m2_a[-1]:.2e}, PIXIE(5e-8) reach up to m_phi={m_pix_c:.1f} MeV")
        if lbl.startswith("Baseline"):
            assert 5.3 < m_f96_c < 5.8 and 6.2 < m_bf22_c < 6.8
            assert mc_a[-1] > 2.5e-7 and m2_a[-1] > 2.0e-7
        elif lbl.startswith("2.0x"):
            assert 4.9 < m_f96_c < 5.4 and 5.3 < m_bf22_c < 5.9
            assert pincer_rows[7][9] > 1.0e-6

    # -------------------------------------------------------------------------
    # PART 5: Audit B — Ovchynnikov (Nov 2026, 2611.26691) Audit
    # -------------------------------------------------------------------------
    print("\n[5] Audit B: Ovchynnikov (2611.26691) Independent 2D Likelihood & SMC ISM 6Li/7Li Audit")
    ov_models = [
        ("SBBN (PRIMAT)",    0.2471, 2.443, 5.53, 3.044, 0.00, 0.00),
        ("Z' (L_e - L_tau)", 0.2481, 2.508, 2.32, 3.150, 6.10, 15.0),
        ("Z' (B - 3L_e)",    0.2484, 2.508, 2.29, 2.950, 5.20, 13.0),
        ("HNL dipole d_e",   0.2479, 2.508, 2.18, 3.140, 7.10, 17.0),
        ("Q-balls Pop 1",    0.2476, 2.508, 1.94, 3.090, 0.57, 1.19),
        ("Q-balls Pop 2",    0.2476, 2.508, 2.18, 3.040, 0.76, 1.54),
        ("Q-balls Pop 3",    0.2482, 2.508, 2.00, 2.970, 0.17, 0.39),
        ("Q-balls Pop 4",    0.2479, 2.508, 1.52, 3.150, 0.53, 1.18),
    ]
    DH_sig = OBS["DH_PDG26"][1]
    Li_obs, Li_sig = OBS["Li7_PDG26"]
    ov_chi2 = {}
    for name, Yp, DH5, Li7, Neff, r6_lo, r6_hi in ov_models:
        c2_pas = ((Yp - Yp_obs) / Yp_sig)**2 + ((Neff - N_pas) / s_pas)**2
        c2_wEE = ((Yp - Yp_obs) / Yp_sig)**2 + ((Neff - N_pEE) / s_pEE)**2
        c2_des = ((Yp - Yp_obs) / Yp_sig)**2 + ((Neff - N_des) / s_des)**2
        c2_4d = c2_pas + ((DH5 * 1e-5 - DH_obs) / DH_sig)**2 + ((Li7 * 1e-10 - Li_obs) / Li_sig)**2
        ov_chi2[name] = (c2_pas, stats.chi2.sf(c2_pas, 2), c2_wEE, stats.chi2.sf(c2_wEE, 2), c2_des, stats.chi2.sf(c2_des, 2), c2_4d)
        print(f"  {name:17s}: chi2_PAS={c2_pas:5.2f} (p={stats.chi2.sf(c2_pas,2):.4f}), chi2_wEE={c2_wEE:5.2f} (p={stats.chi2.sf(c2_wEE,2):.4f}), "
              f"chi2_DESI={c2_des:5.2f} (p={stats.chi2.sf(c2_des,2):.4f}), chi2_4D={c2_4d:6.2f}, 6Li/7Li={r6_lo:.2f}-{r6_hi:.2f}%")
    assert ov_chi2["Z' (L_e - L_tau)"][1] < 0.025 and ov_chi2["HNL dipole d_e"][1] < 0.035 and ov_chi2["Q-balls Pop 4"][1] < 0.030
    assert ov_chi2["Q-balls Pop 2"][1] > 0.15 and ov_chi2["Q-balls Pop 3"][1] > 0.14

    # -------------------------------------------------------------------------
    # PART 6: Variational Timing-Hierarchy Theorems (1, 2, 3)
    # -------------------------------------------------------------------------
    print("\n[6] Variational Timing-Hierarchy Theorems (Refining Coc+ 2014 & Kusakabe+ 2014)")
    D0, Li0 = base["D_H"], base["Li7_tot_H"]
    t_lin = np.geomspace(50.0, 60000.0, 36)
    eps = 1e-7
    K7_l = np.array([-np.log(evolve_burst(base, t, eps)["Li7_tot_H"] / Li0) / eps for t in t_lin])
    KD_l = np.array([np.log(evolve_burst(base, t, eps)["D_H"] / D0) / eps for t in t_lin])
    assert np.all(KD_l > 0.0)
    res_lam = optimize.minimize_scalar(
        lambda t: -(-np.log(evolve_burst(base, t, eps)["Li7_tot_H"] / Li0) / np.log(evolve_burst(base, t, eps)["D_H"] / D0)),
        bounds=(450.0, 850.0), method="bounded", options={"xatol": 0.2},
    )
    Lam_max, t_star = float(-res_lam.fun), float(res_lam.x)
    assert np.all(K7_l <= Lam_max * KD_l + 1e-9)
    res_k7 = optimize.minimize_scalar(
        lambda t: np.log(evolve_burst(base, t, eps)["Li7_tot_H"] / Li0) / eps,
        bounds=(800.0, 2000.0), method="bounded", options={"xatol": 0.5},
    )
    t_K7_pk, K7_pk = float(res_k7.x), float(-res_k7.fun)
    t_burn10 = float(optimize.brentq(
        lambda t: -np.log(evolve_burst(base, t, eps)["Li7_tot_H"] / Li0) / eps - 0.1 * K7_pk,
        t_K7_pk, 12000.0, xtol=0.5,
    ))
    T_tr_u = M_E**2 / (22.0 * 2.224573)
    t_tr_u = float(t_of_z_s(T_tr_u / T0_MEV - 1.0))

    Dlin_sbo = D0 * (Li0 / 2.35e-10)**(1.0 / Lam_max)
    Dlin_2s = D0 * (Li0 / 1.95e-10)**(1.0 / Lam_max)
    Dlin_cen = D0 * (Li0 / 1.45e-10)**(1.0 / Lam_max)
    print(f"  Theorem 1 (Linearized Functional Proof, all S_n>=0): Lambda_max={Lam_max:.4f} at t_*={t_star:.1f}s (T={float(bg_std['T'](t_star))*1e3:.2f} keV)")
    print(f"    Linear min 1e5 D/H: Sbo 2s={Dlin_sbo*1e5:.3f} (+{(Dlin_sbo/D0-1)*100:.1f}%), "
          f"PDG 2s={Dlin_2s*1e5:.3f} (+{(Dlin_2s/D0-1)*100:.1f}%), PDG cen={Dlin_cen*1e5:.3f} (+{(Dlin_cen/D0-1)*100:.1f}%)")
    assert 3.55 < Lam_max < 3.80 and 540.0 < t_star < 700.0

    # Prior 2014 benchmarks for direct quantitative comparison
    D_kck_235 = 2.56 + 0.227 * (5.24 - 2.35)
    D_coc_190 = 10.0**(-0.293 * np.log10(1.90e-10) - 7.3) * 1e5
    print(f"    Prior 2014 literature: Kusakabe+ (1404.3090 Eq.20) @2.35 -> {D_kck_235:.3f} (+{(D_kck_235/2.56-1)*100:.1f}%); "
          f"Coc+ (1405.1718 Fig.9) @1.90 -> {D_coc_190:.3f} (inv. log-slope 1/0.293 = {1.0/0.293:.2f})")

    # Nonlinear finite-amplitude 1-burst frontier + 2-burst & continuous-exponential numerical evidence
    t_cands = [650.0, 750.0, 800.0, 900.0, 1000.0, 1300.0]
    dXn_g = np.concatenate([[0.0], np.geomspace(1e-6, 1.0e-4, 15)])
    spl1 = {}
    for tc in t_cands:
        Ds, Bes, Lis = [D0], [base["Be7_H"]], [base["Li7_dir_H"]]
        for dx in dXn_g[1:]:
            rb = evolve_burst(base, tc, dx)
            Ds.append(rb["D_H"]); Bes.append(rb["Be7_H"]); Lis.append(rb["Li7_dir_H"])
        spl1[tc] = (interpolate.PchipInterpolator(dXn_g, Ds), interpolate.PchipInterpolator(dXn_g, Bes), interpolate.PchipInterpolator(dXn_g, Lis))

    def min_D1_pure(tgt):
        best_D = np.inf
        for tc in t_cands:
            sD, sBe, sLi = spl1[tc]
            dx_s = optimize.brentq(lambda x: float(sBe(x) + sLi(x)) - tgt, 0.0, 1.0e-4)
            best_D = min(best_D, float(sD(dx_s)))
        return best_D

    D1_sbo, D1_2s, D1_cen = min_D1_pure(2.35e-10), min_D1_pure(1.95e-10), min_D1_pure(1.45e-10)
    Lam_NL_sbo = np.log(Li0 / 2.35e-10) / np.log(D1_sbo / D0)
    Lam_NL_2s = np.log(Li0 / 1.95e-10) / np.log(D1_2s / D0)
    Lam_NL_cen = np.log(Li0 / 1.45e-10) / np.log(D1_cen / D0)
    print(f"  Theorem 1 (Nonlinear 1-burst ODE min 1e5 D/H): Sbo 2s={D1_sbo*1e5:.3f} (+{(D1_sbo/D0-1)*100:.1f}%, Lam_NL={Lam_NL_sbo:.3f}), "
          f"PDG 2s={D1_2s*1e5:.3f} (+{(D1_2s/D0-1)*100:.1f}%, Lam_NL={Lam_NL_2s:.3f}), PDG cen={D1_cen*1e5:.3f} (+{(D1_cen/D0-1)*100:.1f}%, Lam_NL={Lam_NL_cen:.3f})")
    assert D1_sbo * 1e5 > 3.05 and D1_2s * 1e5 > 3.22 and D1_cen * 1e5 > 3.55

    # Numerical evidence against extended profiles (2-burst + continuous exponential decays @ 1.95e-10)
    dx_2b = optimize.brentq(lambda d: evolve_burst(base, 650.0, 0.5 * d, 1300.0, 0.5 * d)["Li7_tot_H"] - 1.95e-10, 1e-7, 1e-4, rtol=1e-4)
    D_2b = evolve_burst(base, 650.0, 0.5 * dx_2b, 1300.0, 0.5 * dx_2b)["D_H"]

    def _run_exp_n(tau_s, A_n):
        def ext(t, T, Tnu, Y):
            rate = (A_n / tau_s) * np.exp(-t / tau_s)
            o = np.zeros(9); o[0] += rate; o[1] -= rate
            return o
        return run_bbn(bg=bg_std, extra_fn=ext)

    r_exp600 = _run_exp_n(600.0, 3.117e-5)
    r_exp1000 = _run_exp_n(1000.0, 2.399e-5)
    assert abs(r_exp600["Li7_tot_H"] - 1.95e-10) < 0.02e-10 and abs(r_exp1000["Li7_tot_H"] - 1.95e-10) < 0.02e-10
    print(f"  Nonlinear multi-profile evidence @ 1.95e-10 (single-burst min = {D1_2s*1e5:.3f}):")
    print(f"    2-burst (650s/1300s): 1e5 D1={D_2b*1e5:.3f} (ratio={D_2b/D1_2s:.4f} > 1)")
    print(f"    Continuous exp (tau=600s):  1e5 D1={r_exp600['D_H']*1e5:.3f} (ratio={r_exp600['D_H']/D1_2s:.4f} > 1)")
    print(f"    Continuous exp (tau=1000s): 1e5 D1={r_exp1000['D_H']*1e5:.3f} (ratio={r_exp1000['D_H']/D1_2s:.4f} > 1)")
    assert D_2b > D1_2s and r_exp600["D_H"] > D1_2s and r_exp1000["D_H"] > D1_2s

    # Theorem 2: Two-component Stage-1-independent lower bound (1-ch & 3-ch 7Be check)
    print("\n  Theorem 2 (Two-Component Stage-1-Independent Lower Bound; 1-ch vs 3-ch 7Be cross-check):")
    for mp in [5.2, 5.5, 20.0, 39.0]:
        if mp in cascade_cache:
            ts3, t_sc, cmp = cascade_cache[mp]
        else:
            ts3, _ = sn1987a_tau_min(mp, 1.78)
            t_sc = np.sort(np.unique(np.concatenate([np.geomspace(max(2e5, 0.8 * ts3), 1.5e8, 24), [ts3]])))
            _, _, cmp = compute_cascade_coeffs(mp, t_sc, n_t=36, N_grid=96)

        def _min_tD_2c(rB, rL, tgt):
            bt = np.inf
            for tc in t_cands:
                sD, sBe, sLi = spl1[tc]

                def lf(dx):
                    tD = max(np.log(float(sD(dx)) / DH_obs), 0.0)
                    return float(sBe(dx)) * np.exp(-rB * tD) + float(sLi(dx)) * np.exp(-rL * tD)

                if lf(1.0e-4) > tgt:
                    continue
                dxs = optimize.brentq(lambda x: lf(x) - tgt, 0.0, 1.0e-4)
                bt = min(bt, max(np.log(float(sD(dxs)) / DH_obs), 0.0))
            return bt

        c_sn = cmp[ts3]
        tDc = _min_tD_2c(c_sn["K_7Be"] / c_sn["K_D"], c_sn["K_7Li"] / c_sn["K_D"], 1.45e-10)
        tD2 = _min_tD_2c(c_sn["K_7Be"] / c_sn["K_D"], c_sn["K_7Li"] / c_sn["K_D"], 1.95e-10)
        m_sn = t_sc >= ts3 * (1.0 - 1e-9)
        mu_c_1ch = np.array([cmb_mu_y_per_mY(t)[0] * mp * _min_tD_2c(cmp[t]["K_7Be"] / cmp[t]["K_D"], cmp[t]["K_7Li"] / cmp[t]["K_D"], 1.45e-10) / cmp[t]["K_D"] for t in t_sc[m_sn]])
        mu_2_1ch = np.array([cmb_mu_y_per_mY(t)[0] * mp * _min_tD_2c(cmp[t]["K_7Be"] / cmp[t]["K_D"], cmp[t]["K_7Li"] / cmp[t]["K_D"], 1.95e-10) / cmp[t]["K_D"] for t in t_sc[m_sn]])
        mu_c_3ch = np.array([cmb_mu_y_per_mY(t)[0] * mp * _min_tD_2c(cmp[t]["K_7Be_3ch"] / cmp[t]["K_D"], cmp[t]["K_7Li"] / cmp[t]["K_D"], 1.45e-10) / cmp[t]["K_D"] for t in t_sc[m_sn]])
        mfl_c, mfl_2, mfl_3c = float(np.nanmin(mu_c_1ch)), float(np.nanmin(mu_2_1ch)), float(np.nanmin(mu_c_3ch))
        print(f"    m_phi={mp:4.1f} MeV: tauD_min={tDc:.3f} (cen)/{tD2:.3f} (2s) => mu_floor={mfl_c:.2e} (cen) / {mfl_2:.2e} (2s) | 3-ch 7Be={mfl_3c:.2e} (3ch/1ch={mfl_3c/mfl_c:.3f})")
        if mp == 5.2:
            assert mfl_c > OBS["mu_Fixsen96"]
        if mp == 5.5:
            assert mfl_c > OBS["mu_BF22"]
        if mp == 20.0:
            assert mfl_c > 3.2e-6 and mfl_2 > 2.4e-6
        if mp == 39.0:
            assert mfl_c > 2.0e-7 and mfl_2 > 1.5e-7 and abs(mfl_3c / mfl_c - 1.0) < 0.01

    # Theorem 3: Dead-Zone & Single-Exponential Penalty (full decay domain [50, 60000] s)
    K7_s = interpolate.PchipInterpolator(np.log(t_lin), K7_l)
    KD_s = interpolate.PchipInterpolator(np.log(t_lin), KD_l)
    tq = np.geomspace(50.0, 60000.0, 2000)
    k7q, kdq = np.maximum(K7_s(np.log(tq)), 0.0), np.maximum(KD_s(np.log(tq)), 0.0)
    w1k, w85k = np.exp(-tq / 1000.0) / 1000.0, np.exp(-tq / 8500.0) / 8500.0
    ak7_1k, akd_1k = float(np.trapezoid(w1k * k7q, tq)), float(np.trapezoid(w1k * kdq, tq))
    ak7_85k, akd_85k = float(np.trapezoid(w85k * k7q, tq)), float(np.trapezoid(w85k * kdq, tq))
    print(f"\n  Theorem 3 (Dead Zone): t_K7,pk={t_K7_pk:.0f}s, t_burn,10%={t_burn10:.0f}s (T={float(bg_std['T'](t_burn10))*1e3:.2f} keV), "
          f"t_tr,univ={t_tr_u:.0f}s (ratio={t_tr_u/t_burn10:.1f}x)")
    print(f"    tau_X=1000s: <K7>/<KD>={ak7_1k/akd_1k:.3f}, exp(-t_tr/tau)={np.exp(-t_tr_u/1000.0):.2e}")
    print(f"    tau_X=8500s: <K7>/<KD>={ak7_85k/akd_85k:.3f}, exp(-t_tr/tau)={np.exp(-t_tr_u/8500.0):.2e}, <K7> penalty={ak7_1k/ak7_85k:.2f}x, leverage penalty={(ak7_1k/akd_1k)/(ak7_85k/akd_85k):.2f}x")
    assert t_tr_u / t_burn10 > 9.0 and ak7_1k / ak7_85k > 2.0 and (ak7_1k / akd_1k) / (ak7_85k / akd_85k) > 3.0

    print("\n" + "=" * 92)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Total runtime: {time.time() - t_all:.2f}s")
    print("=" * 92)


if __name__ == "__main__":
    main()
