#!/usr/bin/env python3
"""Self-contained verification script for PC-007133 (PC-7133, revision of #15095):
Pair feedback in relativistic magnetic reconnection with strong hadronic losses.

Verifies all 5 analytical theorems (including the three revisions addressing
issue #15095), microphysical kernels, published M87* and AGN-corona benchmarks,
exact 2D pitch-angle-preserving synchrotron + KN-IC upstream cooling, the
grid-free pure-QED KN floor and converged explicit-domain optimization,
self-consistent Mode A (H25 decoupled) vs Mode B (MCS26 cooling-gated X-point)
fixed points, cooled free+trapped ion and neutrino spectra, and the repaired
Theorem 5 (exact linearized derivative kernel K_lin ~ (dq_cap/dsigma_e)*A(y),
Annihilation Convexity Lemma, opacity-shift Hopf counterexample, and 1D PDE).

Dependencies: Python 3 stdlib + numpy + scipy only. No network access.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import sys
import time
import numpy as np
from scipy import special, integrate, optimize, linalg

# ==============================================================================
# Physical Constants (CGS / CODATA & PDG)
# ==============================================================================
c = 2.99792458e10
m_e = 9.1093837015e-28
m_p = 1.67262192369e-24
e_cgs = 4.80320471257e-10
hbar = 1.054571817e-27
G_N = 6.67430e-8
M_sun = 1.98847e33
sigma_T = 6.6524587321e-25
alpha_F = e_cgs**2 / (hbar * c)
m_e_c2 = m_e * c**2
m_p_c2 = m_p * c**2
eV_to_erg = 1.602176634e-12
B_Q = m_e**2 * c**3 / (e_cgs * hbar)
mu_pe = m_p / m_e  # 1836.15267

m_pi_c2 = 139.57039e6 * eV_to_erg
tau_pi = 2.6033e-8
m_mu_c2 = 105.6583755e6 * eV_to_erg
tau_mu = 2.1969811e-6

# Exact 1D parallel-streaming Dirac-Moller annihilation rate ratio (verified in Suite 2)
ETA_ANN_1D_INF = 0.807231


# ==============================================================================
# Section 1: Microphysical Kernels (Published Formulations)
# ==============================================================================

def sigma_gg_iso(s0):
    """Angle-averaged Breit-Wheeler cross section / sigma_T for isotropic target
    (Gould & Schreder 1967; Mehlhaff et al. 2024 arXiv:2306.14261 Eq. 28).
    s0 = eps_1 * eps_2 in units of (m_e c^2)^2."""
    s0 = np.asarray(s0, dtype=float)
    out = np.zeros_like(s0)
    mask = s0 > 1.0
    if not np.any(mask):
        return out
    s = s0[mask]
    res = np.zeros_like(s)
    direct = s < 1e5
    if np.any(direct):
        sd = s[direct]
        b = np.sqrt(1.0 - 1.0 / sd)
        W = (1.0 + b)**2 * sd
        lnW = np.log(W)
        li2_negW = special.spence(1.0 + W)  # scipy spence(1+W) == Li_2(-W)
        bracket = ((2.0 * sd - 1.0) * lnW - b**2 * lnW - lnW**2
                   - 4.0 * b * sd + 2.0 * b + 4.0 * lnW * np.log1p(W)
                   + 4.0 * (np.pi**2 / 12.0 + li2_negW))
        res[direct] = np.maximum((3.0 / 8.0) / sd**2 * bracket, 0.0)
    asymp = ~direct
    if np.any(asymp):
        sa = s[asymp]
        res[asymp] = (3.0 / 4.0) / sa * (np.log(4.0 * sa) - 2.0)
    out[mask] = res
    return out


def R_syn(x):
    """Pitch-angle-averaged synchrotron function R(x) (Crusius & Schlickeiser 1986;
    Ghisellini, Guilbert & Svensson 1988 Eq. 2.7), x = eps / (3 b gamma^2)."""
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    m = (x > 1e-30) & (x < 250.0)
    xm = x[m]
    k43 = special.kv(4.0 / 3.0, xm)
    k13 = special.kv(1.0 / 3.0, xm)
    out[m] = np.maximum(2.0 * xm**2 * (k43 * k13 - 0.6 * xm * (k43**2 - k13**2)), 0.0)
    return out


def phi_BH_CZS92(kappa):
    """Chodorowski, Zdziarski & Sikora (1992) Bethe-Heitler phi(kappa)
    (verified in AM^3 arXiv:2312.13371 App. A)."""
    kappa = np.asarray(kappa, dtype=float)
    out = np.zeros_like(kappa)
    m1 = (kappa > 2.0) & (kappa < 25.0)
    if np.any(m1):
        k = kappa[m1]
        km2 = k - 2.0
        out[m1] = (np.pi / 12.0) * km2**4 / (
            1.0 + 0.8048 * km2 + 0.1459 * km2**2 + 1.137e-3 * km2**3 - 3.879e-6 * km2**4
        )
    m2 = kappa >= 25.0
    if np.any(m2):
        k = kappa[m2]
        lnk = np.log(k)
        num = k * (-86.07 + 50.96 * lnk - 14.45 * lnk**2 + (8.0 / 3.0) * lnk**3)
        den = 1.0 - 2.910 / k - 78.35 / k**2 - 1837.0 / k**3
        out[m2] = num / den
    return out


def f_KN_cool(x_kn):
    """Jones (1968) / Blumenthal & Gould (1970) Klein-Nishina IC energy-loss
    suppression factor f_KN(b), b = 4 * gamma * eps_target."""
    b = np.asarray(x_kn, dtype=float)
    out = np.ones_like(b)
    m_s = (b > 1e-4) & (b < 0.05)
    m_m = b >= 0.05
    if np.any(m_s):
        bm = b[m_s]
        out[m_s] = 1.0 - 3.5 * bm + 11.4 * bm**2
    if np.any(m_m):
        bm = b[m_m]
        li2_negb = special.spence(1.0 + bm)
        term = ((0.5 * bm + 6.0 + 6.0 / bm) * np.log1p(bm)
                - (11.0 / 12.0 * bm**3 + 6.0 * bm**2 + 9.0 * bm + 4.0) / (1.0 + bm)**2
                - 2.0 + 2.0 * li2_negb)
        out[m_m] = np.maximum(9.0 / (bm**3) * term, 0.0)
    return out


# Kelner & Aharonian (2008, arXiv:0803.0688) Tables 1-3 SOPHIA-calibrated photomeson kernels
KA_R_PI = 0.146
KA_ETA0 = 2.0 * KA_R_PI + KA_R_PI**2

KA_T1_RHO = np.array([1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0,
                      3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 20.0, 30.0, 40.0, 100.0])
KA_T1_S = np.array([0.0768, 0.106, 0.182, 0.201, 0.219, 0.216, 0.233, 0.233, 0.248, 0.244,
                    0.188, 0.131, 0.120, 0.107, 0.102, 0.0932, 0.0838, 0.0761, 0.107, 0.0928, 0.0772, 0.0479])
KA_T1_D = np.array([0.544, 0.540, 0.750, 0.791, 0.788, 0.831, 0.839, 0.825, 0.805, 0.779,
                    1.23, 1.82, 2.05, 2.19, 2.23, 2.29, 2.37, 2.43, 2.27, 2.33, 2.42, 2.59])
KA_T1_B = np.array([2.86e-19, 2.24e-18, 5.61e-18, 1.02e-17, 1.60e-17, 2.23e-17, 3.10e-17, 4.07e-17, 5.30e-17, 6.74e-17,
                    1.51e-16, 1.24e-16, 1.37e-16, 1.62e-16, 1.71e-16, 1.78e-16, 1.84e-16, 1.93e-16, 4.74e-16, 7.70e-16, 1.06e-15, 2.73e-15])

KA_T2_RHO = np.array([1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0,
                      3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 30.0, 100.0])
KA_T2 = {
    'ep': (
        np.array([0.367, 0.282, 0.260, 0.239, 0.224, 0.207, 0.198, 0.193, 0.187, 0.181,
                  0.122, 0.106, 0.0983, 0.0875, 0.0830, 0.0783, 0.0735, 0.0644, 0.0333, 0.0224]),
        np.array([3.12, 2.96, 2.83, 2.76, 2.69, 2.66, 2.62, 2.56, 2.52, 2.49,
                  2.48, 2.50, 2.46, 2.46, 2.44, 2.44, 2.45, 2.50, 2.77, 2.86]),
        np.array([8.09e-19, 7.70e-18, 2.05e-17, 3.66e-17, 5.48e-17, 7.39e-17, 9.52e-17, 1.20e-16, 1.47e-16, 1.75e-16,
                  3.31e-16, 4.16e-16, 5.57e-16, 6.78e-16, 7.65e-16, 8.52e-16, 9.17e-16, 9.57e-16, 3.07e-15, 1.58e-14])
    ),
    'anumu': (
        np.array([0.365, 0.287, 0.250, 0.238, 0.220, 0.206, 0.197, 0.193, 0.187, 0.178,
                  0.123, 0.106, 0.0944, 0.0829, 0.0801, 0.0752, 0.0680, 0.0615, 0.0361, 0.0228]),
        np.array([3.09, 2.96, 2.89, 2.76, 2.71, 2.67, 2.62, 2.56, 2.52, 2.51,
                  2.48, 2.56, 2.57, 2.58, 2.54, 2.53, 2.56, 2.60, 2.78, 2.88]),
        np.array([8.09e-19, 7.70e-18, 1.99e-17, 3.62e-17, 5.39e-17, 7.39e-17, 9.48e-17, 1.20e-16, 1.47e-16, 1.74e-16,
                  3.38e-16, 5.17e-16, 7.61e-16, 9.57e-16, 1.11e-15, 1.25e-15, 1.36e-15, 1.46e-15, 5.87e-15, 3.10e-14])
    ),
    'numu': (
        np.array([0.0, 0.0778, 0.242, 0.377, 0.440, 0.450, 0.461, 0.451, 0.464, 0.446,
                  0.366, 0.249, 0.204, 0.174, 0.156, 0.140, 0.121, 0.107, 0.0705, 0.0463]),
        np.array([0.0, 0.306, 0.792, 1.09, 1.06, 0.953, 0.956, 0.922, 0.912, 0.940,
                  1.49, 2.03, 2.18, 2.24, 2.28, 2.32, 2.39, 2.46, 2.53, 2.62]),
        np.array([1.08e-18, 9.91e-18, 2.47e-17, 4.43e-17, 6.70e-17, 9.04e-17, 1.18e-16, 1.32e-16, 1.77e-16, 2.11e-16,
                  3.83e-16, 5.09e-16, 7.26e-16, 9.26e-16, 1.07e-15, 1.19e-15, 1.29e-15, 1.40e-15, 5.65e-15, 3.01e-14])
    ),
    'nue': (
        np.array([0.768, 0.569, 0.491, 0.395, 0.31, 0.323, 0.305, 0.285, 0.270, 0.259,
                  0.158, 0.129, 0.113, 0.0996, 0.0921, 0.0861, 0.0800, 0.0723, 0.0411, 0.0283]),
        np.array([2.49, 2.35, 2.41, 2.45, 2.45, 2.43, 2.40, 2.39, 2.37, 2.35,
                  2.42, 2.46, 2.45, 2.46, 2.46, 2.45, 2.47, 2.51, 2.70, 2.77]),
        np.array([9.43e-19, 9.22e-18, 2.35e-17, 4.20e-17, 6.26e-17, 8.57e-17, 1.13e-16, 1.39e-16, 1.70e-16, 2.05e-16,
                  3.81e-16, 4.74e-16, 6.30e-16, 7.65e-16, 8.61e-16, 9.61e-16, 1.03e-15, 1.10e-15, 3.55e-15, 1.86e-14])
    ),
}

KA_T3_RHO = np.array([3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 30.0, 100.0])
KA_T3 = {
    'em': (
        np.array([0.658, 0.348, 0.286, 0.256, 0.258, 0.220, 0.217, 0.192, 0.125, 0.0507]),
        np.array([3.09, 2.81, 2.39, 2.27, 2.13, 2.20, 2.13, 2.19, 2.27, 2.63]),
        np.array([6.43e-19, 9.91e-18, 1.24e-16, 2.67e-16, 3.50e-16, 4.03e-16, 4.48e-16, 4.78e-16, 1.64e-15, 4.52e-15])
    ),
    'anue': (
        np.array([0.985, 0.378, 0.31, 0.327, 0.308, 0.292, 0.260, 0.233, 0.135, 0.0770]),
        np.array([2.63, 2.98, 2.31, 2.11, 2.03, 1.98, 2.02, 2.07, 2.24, 2.40]),
        np.array([6.61e-19, 9.74e-18, 1.34e-16, 2.91e-16, 3.81e-16, 4.48e-16, 4.83e-16, 5.13e-16, 1.75e-15, 5.48e-15])
    ),
}


def _interp_KA(rho, rho_tab, s_tab, d_tab, B_tab, rho_thr):
    rho = np.asarray(rho, dtype=float)
    s = np.zeros_like(rho); d = np.zeros_like(rho); B = np.zeros_like(rho)
    m = rho > rho_thr
    if not np.any(m):
        return s, d, B
    rm = rho[m]
    lo = rm < rho_tab[0]; hi = rm > rho_tab[-1]; mid = (~lo) & (~hi)
    sm = np.zeros_like(rm); dm = np.zeros_like(rm); Bm = np.zeros_like(rm)
    if np.any(mid):
        lr = np.log(rm[mid]); ltab = np.log(rho_tab)
        sm[mid] = np.interp(lr, ltab, s_tab)
        dm[mid] = np.interp(lr, ltab, d_tab)
        Bm[mid] = np.exp(np.interp(lr, ltab, np.log(B_tab)))
    if np.any(lo):
        frac = np.maximum((rm[lo] - rho_thr) / (rho_tab[0] - rho_thr), 0.0)
        sm[lo] = s_tab[0]; dm[lo] = d_tab[0]; Bm[lo] = B_tab[0] * frac
    if np.any(hi):
        sm[hi] = s_tab[-1]; dm[hi] = d_tab[-1]; Bm[hi] = B_tab[-1] * (rm[hi] / rho_tab[-1])
    s[m], d[m], B[m] = sm, dm, Bm
    return s, d, B


def KA_Phi(species, eta, x):
    eta, x = np.broadcast_arrays(np.asarray(eta, dtype=float), np.asarray(x, dtype=float))
    out = np.zeros_like(eta)
    rho = eta / KA_ETA0; r = KA_R_PI
    if species == 'gamma':
        m = (rho > 1.0) & (x > 0)
        if not np.any(m): return out
        em, xm, rm = eta[m], x[m], rho[m]
        rm_eff = np.minimum(rm, 100.0); em_eff = rm_eff * KA_ETA0
        disc = np.sqrt(np.maximum((em_eff - r**2 - 2 * r) * (em_eff - r**2 + 2 * r), 0.0))
        xp = 0.5 / (1.0 + em_eff) * (em_eff + r**2 + disc)
        xm_k = 0.5 / (1.0 + em_eff) * (em_eff + r**2 - disc)
        s, d, B = _interp_KA(rm_eff, KA_T1_RHO, KA_T1_S, KA_T1_D, KA_T1_B, 1.0)
        psi = 2.5 + 0.4 * np.log(np.maximum(rm_eff, 1.0))
    elif species in ('ep', 'anumu', 'numu', 'nue'):
        m = (rho > 1.0) & (x > 0)
        if not np.any(m): return out
        em, xm, rm = eta[m], x[m], rho[m]
        rm_eff = np.minimum(rm, 100.0); em_eff = rm_eff * KA_ETA0
        disc = np.sqrt(np.maximum((em_eff - r**2 - 2 * r) * (em_eff - r**2 + 2 * r), 0.0))
        xp0 = 0.5 / (1.0 + em_eff) * (em_eff + r**2 + disc)
        xm0 = 0.5 / (1.0 + em_eff) * (em_eff + r**2 - disc)
        if species == 'numu':
            xp = np.where(rm_eff < 2.14, 0.427 * xp0, np.where(rm_eff < 10.0, (0.427 + 0.0729 * (rm_eff - 2.14)) * xp0, xp0))
            xm_k = 0.427 * xm0
        else:
            xp = xp0; xm_k = 0.25 * xm0
        s_tab, d_tab, B_tab = KA_T2[species]
        s, d, B = _interp_KA(rm_eff, KA_T2_RHO, s_tab, d_tab, B_tab, 1.0)
        psi = 2.5 + 1.4 * np.log(np.maximum(rm_eff, 1.0))
    elif species in ('em', 'anue'):
        rho_thr = 4.0 * r * (1.0 + r) / KA_ETA0
        m = (rho > rho_thr) & (x > 0)
        if not np.any(m): return out
        em, xm, rm = eta[m], x[m], rho[m]
        rm_eff = np.minimum(rm, 100.0); em_eff = rm_eff * KA_ETA0
        disc = np.sqrt(np.maximum(em_eff * (em_eff - 4.0 * r * (1.0 + r)), 0.0))
        xp = 0.5 / (1.0 + em_eff) * (em_eff - 2.0 * r + disc)
        xm_k = 0.25 / (1.0 + em_eff) * (em_eff - 2.0 * r - disc)
        s_tab, d_tab, B_tab = KA_T3[species]
        s, d, B = _interp_KA(rm_eff, KA_T3_RHO, s_tab, d_tab, B_tab, rho_thr)
        psi = np.where(rm_eff >= 4.0, 6.0 * (1.0 - np.exp(1.5 * (4.0 - rm_eff))), 0.0)
    else:
        raise ValueError(species)

    val = np.zeros_like(em)
    in_lo = xm <= xm_k
    in_mid = (xm > xm_k) & (xm < xp)
    val[in_lo] = B[in_lo] * (np.log(2.0)**psi[in_lo])
    if np.any(in_mid):
        y = (xm[in_mid] - xm_k[in_mid]) / np.maximum(xp[in_mid] - xm_k[in_mid], 1e-30)
        lnx = np.log(xm[in_mid] / xm_k[in_mid])
        val[in_mid] = B[in_mid] * np.exp(-s[in_mid] * (lnx**d[in_mid])) * (np.log(2.0 / (1.0 + y**2))**psi[in_mid])
    out[m] = val
    return out


# ==============================================================================
# Section 2: Analytical Theorems (Theorems 1-5) & Pitch-Angle Cooling
# ==============================================================================

def E3(x):
    return special.expn(3, np.asarray(x, dtype=float))


def f_up_N_box(tau_in, alpha=1.0):
    tau = np.asarray(tau_in, dtype=float)
    out = np.zeros_like(tau)
    m = tau > 1e-10
    tm = tau[m]
    out[m] = (0.5 - E3(tm) - E3(alpha * tm) + E3((1.0 + alpha) * tm)) / tm
    if np.any(~m):
        ts = tau[~m]
        out[~m] = np.where(ts > 0, alpha * ts * (0.5 - np.log(np.maximum(ts, 1e-300))), 0.0)
    return out


def f_up_N_ballistic(tau_in, alpha=1.0, n_mu=32):
    tau = np.atleast_1d(np.asarray(tau_in, dtype=float))
    mu_nodes, mu_w = np.polynomial.legendre.leggauss(n_mu)
    mu = 0.5 * (mu_nodes + 1.0); w = 0.5 * mu_w
    t = tau[:, None] / mu[None, :]
    P_esc = np.where(t > 1e-7, -np.expm1(-np.minimum(t, 500.0)) / np.maximum(t, 1e-30), 1.0 - 0.5 * t)
    z = alpha * t
    I_z = np.where(
        z > 1e-7,
        1.0 - (-np.expm1(-np.minimum(z, 500.0))) / (2.0 * np.maximum(z, 1e-30))
        - 0.5 * np.exp(-np.minimum(z, 500.0)) + 0.5 * z * special.exp1(np.minimum(z, 500.0)),
        0.5 * z * (1.5 - np.euler_gamma - np.log(np.maximum(z, 1e-300)))
    )
    res = (P_esc * I_z) @ w
    return res if np.ndim(tau_in) > 0 else float(res[0])


def E_hot_fast_scatt_bound(gamma0, ell_up, alpha=1.0):
    """Fast-pitch-angle-scattering (or isotropic-IC-dominated) hot-enthalpy bound."""
    X = 0.75 * alpha / (gamma0 * ell_up)
    def neg_f(lt):
        t = np.exp(lt); xt = X * t
        pe = -np.expm1(-min(t, 500.0)) / t if t > 1e-8 else 1.0 - 0.5 * t
        eh = -np.expm1(-min(xt, 500.0)) + (xt * special.exp1(xt) if xt < 500.0 else 0.0)
        return -pe * eh
    res = optimize.minimize_scalar(neg_f, bounds=(-20.0, 20.0), method='bounded')
    return (5.0 / 3.0) * (-res.fun), X


def E_hot_pitch_exact(tau_in, gamma0, ell_B, alpha=1.0, n_mu=24, n_y=140, n_mu0=64):
    """Pure-synchrotron (U_rad=0, no scattering) hot-enthalpy transfer fraction
    with covariant v_par conservation and correlated ballistic capture."""
    mu_n, mu_w = np.polynomial.legendre.leggauss(n_mu)
    mu = 0.5 * (mu_n + 1.0); w_mu = 0.5 * mu_w

    th_n, th_w = np.polynomial.legendre.leggauss(n_mu0)
    theta = 0.25 * np.pi * (th_n + 1.0); w_th = 0.25 * np.pi * th_w
    mu0 = np.sin(theta); w_mu0 = np.cos(theta) * w_th

    beta0 = np.sqrt(1.0 - 1.0 / gamma0**2)
    bpar = beta0 * mu0
    g_par = 1.0 / np.sqrt(1.0 - bpar**2)
    gp0 = gamma0 / g_par

    y_hat = np.geomspace(1e-7, 1e2, n_y)
    dy_hat = y_hat * np.log(y_hat[1] / y_hat[0])
    P_cap_2d = np.maximum(0.0, 1.0 - y_hat[:, None] * bpar[None, :])

    xi_p = 2.0 * ell_B * y_hat[:, None] / g_par[None, :]
    u0 = np.maximum(gp0[None, :] - 1.0, 0.0)
    e2z = np.exp(-np.minimum(2.0 * xi_p, 700.0))
    one_m_e2z = -np.expm1(-np.minimum(2.0 * xi_p, 700.0))
    gp_arr = 1.0 + (u0 * 2.0 * e2z) / (2.0 + u0 * one_m_e2z)
    g_arr = g_par[None, :] * gp_arr

    bpar2 = bpar[None, :]**2
    H_iso = (4.0 * g_arr**2 - 1.0) / (3.0 * g_arr)
    H_par = g_arr * (1.0 + bpar2)

    t = tau_in / mu
    P_esc = np.where(t > 1e-7, -np.expm1(-np.minimum(t, 500.0)) / np.maximum(t, 1e-30), 1.0 - 0.5 * t)
    tau_up = alpha * tau_in
    arg = np.minimum(tau_up * y_hat[:, None] / mu[None, :], 500.0)
    K_y = np.exp(-arg) @ (w_mu * P_esc * tau_up / mu)

    wt = (K_y * dy_hat)[:, None] * P_cap_2d * w_mu0[None, :]
    E_cold = float(np.sum(wt) / gamma0)
    E_hot_iso = float(np.sum(wt * (H_iso - 1.0)) / gamma0)
    E_hot_par = float(np.sum(wt * (H_par - 1.0)) / gamma0)
    return E_hot_iso, E_hot_par, E_cold


def E_hot_pitch_analytic_bound(gamma0, ell_B, alpha=1.0, mode="iso", n_mu0=64):
    """Repaired Theorem 2a analytical upper bound on E_hot under v_par-conserving
    pure synchrotron cooling (U_rad=0, no pitch-angle scattering):
      E_hot <= (c_res(g0)/g0) * sup_tau f_up_N_ball(tau; alpha/beta0)
               + c_tr * sup_{t>0} { ((1-e^-t)/t) * int_0^1 dmu0 [1 - e^(-X_par t) + X_par t E_1(X_par t)] }
    with X_par(mu0) = alpha / (2 g0 ell_B (1 - beta0^2 mu0^2))."""
    beta0 = np.sqrt(1.0 - 1.0 / gamma0**2)
    ab = np.arcsin(beta0) / beta0
    if mode == "iso":
        c_res = (7.0 / 6.0) * ab - 1.0 / (6.0 * gamma0) - 1.0
        c_tr = 5.0 / 3.0
    elif mode == "par":
        c_res = 1.5 * ab - 0.5 / gamma0 - 1.0
        c_tr = 2.0
    else:
        raise ValueError(mode)

    taus = np.geomspace(1e-3, 1e3, 120)
    f_ball_max = float(np.max(f_up_N_ballistic(taus, alpha=alpha / beta0)))
    term_res = (c_res / gamma0) * f_ball_max

    th_n, th_w = np.polynomial.legendre.leggauss(n_mu0)
    theta = 0.25 * np.pi * (th_n + 1.0); w_th = 0.25 * np.pi * th_w
    mu0 = np.sin(theta); w_mu0 = np.cos(theta) * w_th
    X_par = (0.5 * alpha / (gamma0 * ell_B)) / (1.0 - (beta0 * mu0)**2)

    def neg_tr(lt):
        t = np.exp(lt)
        pe = -np.expm1(-min(t, 500.0)) / t if t > 1e-8 else 1.0 - 0.5 * t
        xt = X_par * t
        eh = -np.expm1(-np.minimum(xt, 500.0)) + np.where(xt < 500.0, xt * special.exp1(np.minimum(xt, 500.0)), 0.0)
        return -pe * float(np.sum(w_mu0 * eh))

    res = optimize.minimize_scalar(neg_tr, bounds=(-20.0, 20.0), method='bounded')
    term_tr = c_tr * (-res.fun)
    return term_res + term_tr, term_res, term_tr


def eta_ann_1D_dirac(gamma0=1e4, n_q=80):
    """Exact 1D parallel-streaming Dirac-Moller annihilation rate ratio a_ann^1D / a_ann^cold
    for uniform beta_1, beta_2 in [-beta0, beta0]."""
    beta0 = np.sqrt(1.0 - 1.0 / gamma0**2)
    x, w = np.polynomial.legendre.leggauss(n_q)
    th = 0.5 * np.pi * x
    w_b = 0.5 * np.pi * w * (0.5 * np.cos(th))
    b = beta0 * np.sin(th)
    g = 1.0 / np.sqrt(1.0 - b**2)
    gr = g[:, None] * g[None, :] * (1.0 - b[:, None] * b[None, :])
    d = np.sqrt(np.maximum(gr**2 - 1.0, 0.0))
    val = np.ones_like(gr)
    m = d >= 1e-4
    grm = gr[m]; dm = d[m]
    val[m] = (dm / (grm + 1.0)) * (((grm**2 + 4.0 * grm + 1.0) / dm**2) * np.log(grm + dm) - (grm + 3.0) / dm)
    return float(np.sum(w_b[:, None] * w_b[None, :] * (val / (g[:, None] * g[None, :]))))


def compute_KN_upstream_cooling_iso(gamma0_arr, dy_grid, B, beta_in, n_eps_up, eps_grid, deps_grid):
    """Fast-pitch-angle-scattering (isotropic) synchrotron + KN-IC cooling."""
    U_B = B**2 / (8.0 * np.pi)
    g_tab = np.geomspace(1.0001, 1e13, 320)
    b_kn_mat = 4.0 * np.outer(g_tab, eps_grid)
    u_ic_eff = f_KN_cool(b_kn_mat) @ (n_eps_up * eps_grid * deps_grid)
    gdot_tab = (4.0 / 3.0) * sigma_T * c * (g_tab**2 - 1.0) * ((U_B / m_e_c2) + u_ic_eff)
    inv_gdot = 1.0 / np.maximum(gdot_tab, 1e-100)
    dT_seg = 0.5 * (inv_gdot[:-1] + inv_gdot[1:]) * np.diff(g_tab)
    T_from_top = np.zeros_like(g_tab)
    T_from_top[:-1] = np.cumsum(dT_seg[::-1])[::-1]
    T_inc = T_from_top[::-1]; g_dec = g_tab[::-1]
    T0 = np.interp(np.clip(gamma0_arr, g_tab[0], g_tab[-1]), g_tab, T_from_top)
    dt = dy_grid / (beta_in * c)
    g_arr = np.interp(T0[:, None] + dt[None, :], T_inc, g_dec, left=g_tab[-1], right=1.0)
    H_arr = (4.0 * g_arr**2 - 1.0) / (3.0 * g_arr)
    return g_arr, H_arr


def compute_2D_pitch_cooling(gamma0_arr, dy_grid, B, beta_in, n_eps_up, eps_grid, deps_grid,
                             n_mu0=16, step_tol=0.14):
    """Covariant 2D (gamma', gamma_par) synchrotron + isotropic KN-IC cooling solver.
    Conserves v_par exactly under synchrotron radiation and damps both gamma' and
    gamma_par under isotropic KN-IC radiation. Verified against scipy Radau."""
    U_B = B**2 / (8.0 * np.pi)
    b_B = (4.0 / 3.0) * sigma_T * c * (U_B / m_e_c2)
    g_tab = np.geomspace(1.0001, 1e13, 320)
    b_kn_mat = 4.0 * np.outer(g_tab, eps_grid)
    u_ic_eff = f_KN_cool(b_kn_mat) @ (n_eps_up * eps_grid * deps_grid)
    b_ic_tab = (4.0 / 3.0) * sigma_T * c * u_ic_eff
    lg_tab = np.log(g_tab)
    has_ic = float(np.max(b_ic_tab)) > 0.0

    th_n, th_w = np.polynomial.legendre.leggauss(n_mu0)
    theta = 0.25 * np.pi * (th_n + 1.0); w_th = 0.25 * np.pi * th_w
    mu0 = np.sin(theta); w_mu0 = np.cos(theta) * w_th

    g0 = np.asarray(gamma0_arr, dtype=float)
    beta0 = np.sqrt(1.0 - 1.0 / g0**2)
    bpar0 = beta0[:, None] * mu0[None, :]
    g_par = 1.0 / np.sqrt(np.maximum(1.0 - bpar0**2, 1e-300))
    g_p = g0[:, None] / g_par

    N_g0 = len(g0); N_y = len(dy_grid)
    t_grid = dy_grid / (beta_in * c)
    g_arr = np.empty((N_g0, N_y, n_mu0))
    bpar_arr = np.empty((N_g0, N_y, n_mu0))
    dx_arr = np.empty((N_g0, N_y, n_mu0))

    def tanh_step(x, nu_dt):
        u = np.maximum(x - 1.0, 0.0)
        z = np.maximum(nu_dt, 0.0)
        e2z = np.exp(-np.minimum(2.0 * z, 700.0))
        one_m_e2z = -np.expm1(-np.minimum(2.0 * z, 700.0))
        return 1.0 + (u * 2.0 * e2z) / (2.0 + u * one_m_e2z)

    if not has_ic:
        for j in range(N_y):
            xi_p = 1.5 * b_B * t_grid[j] / g_par
            g_arr[:, j, :] = g_par * tanh_step(g_p, xi_p)
            bpar_arr[:, j, :] = bpar0
            dx_arr[:, j, :] = c * bpar0 * t_grid[j]
    else:
        def interp_bic(g_val):
            return np.interp(np.log(np.clip(g_val, g_tab[0], g_tab[-1])), lg_tab, b_ic_tab)

        gp_c = g_p.copy(); gpar_c = g_par.copy()
        dx_c = np.zeros_like(g_p); t_c = np.zeros_like(g_p)
        for j in range(N_y):
            t_target = t_grid[j]
            while True:
                rem = t_target - t_c
                active = rem > 1e-13 * t_target
                if not np.any(active):
                    break
                gp_a = gp_c[active]; gpar_a = gpar_c[active]; rem_a = rem[active]
                g_a = gp_a * gpar_a
                bic0 = interp_bic(g_a)
                nu_p0 = 1.5 * b_B / gpar_a + bic0 * gpar_a
                nu_par0 = bic0 / gp_a
                r_p = np.where(gp_a > 1.0002, nu_p0 * (gp_a + 1.0), 0.0)
                r_par = np.where(gpar_a > 1.0002, nu_par0 * (gpar_a + 1.0), 0.0)
                r_max = np.maximum(r_p, r_par)
                dt_a = np.where(r_max > 0.0, np.minimum(rem_a, step_tol / np.maximum(r_max, 1e-300)), rem_a)

                gp_mid = tanh_step(gp_a, 0.5 * nu_p0 * dt_a)
                gpar_mid = tanh_step(gpar_a, 0.5 * nu_par0 * dt_a)
                bic_m = interp_bic(gp_mid * gpar_mid)
                nu_pm = 1.5 * b_B / gpar_mid + bic_m * gpar_mid
                nu_parm = bic_m / gp_mid
                gp_new = tanh_step(gp_a, nu_pm * dt_a)
                gpar_new = tanh_step(gpar_a, nu_parm * dt_a)

                bp_mid = np.sqrt(np.maximum(1.0 - 1.0 / gpar_mid**2, 0.0))
                dx_c[active] += c * bp_mid * dt_a
                gp_c[active] = gp_new; gpar_c[active] = gpar_new; t_c[active] += dt_a
            g_arr[:, j, :] = gpar_c * gp_c
            bpar_arr[:, j, :] = np.sqrt(np.maximum(1.0 - 1.0 / gpar_c**2, 0.0))
            dx_arr[:, j, :] = dx_c

    bpar2 = bpar_arr**2
    bperp2 = np.maximum(1.0 - 1.0 / g_arr**2 - bpar2, 0.0)
    P_par = g_arr * bpar2
    P_perp = 0.5 * g_arr * bperp2
    H_iso = g_arr + (P_par + 2.0 * P_perp) / 3.0
    H_par = g_arr + P_par
    dP_aniso = P_par - P_perp
    return g_arr, bpar_arr, dx_arr, H_iso, H_par, dP_aniso, mu0, w_mu0


def beta_in_of_sigma_h(sigma_h, beta0=0.1, b_g=0.0):
    return beta0 * np.sqrt(sigma_h / (1.0 + sigma_h * (1.0 + b_g**2)))


def p_slope_of_sigma_h(sigma_h, p_inf=2.0, c_p=1.2):
    return p_inf + c_p / np.sqrt(np.maximum(sigma_h, 1e-6))


def eta_p_MCS26(r_np_npm, sigma_e_star, A_dim=4.0):
    u = sigma_e_star / mu_pe
    nr_ratio = A_dim * (np.maximum(u, 1e-12)**(-1.0 / 3.0))
    ratio = 1.0 + np.maximum(nr_ratio - 1.0, 0.0) / (1.0 + (u / 3.5)**2)
    Lam = r_np_npm * ratio
    return Lam / (1.0 + Lam)


def eta_p_bridged(r_np_npm, sigma_e_star, gamma_e_rad, eta_p_H25=0.2, A_dim=4.0, alpha_e=0.37):
    f_mcs = eta_p_MCS26(r_np_npm, sigma_e_star, A_dim=A_dim)
    C_X = (alpha_e * sigma_e_star / np.maximum(gamma_e_rad, 1.0))**2
    w_cool = C_X / (1.0 + C_X)
    return (1.0 - w_cool) * f_mcs + w_cool * max(eta_p_H25, f_mcs)


# ==============================================================================
# Section 3: Optimized 2-Zone Leptohadronic & Free+Trapped Cascade Solver
# ==============================================================================

class HadronicReconnectionSolver:
    def __init__(self, N_eps=200, N_ge=140, N_gp=110):
        self.eps = np.geomspace(1e-11, 1e16, N_eps)
        self.dln_eps = np.log(self.eps[1] / self.eps[0])
        self.deps = self.eps * self.dln_eps

        self.ge = np.geomspace(1.02, 1e13, N_ge)
        self.dln_ge = np.log(self.ge[1] / self.ge[0])
        self.dge = self.ge * self.dln_ge

        self.gp = np.geomspace(2.0, 3e10, N_gp)
        self.dln_gp = np.log(self.gp[1] / self.gp[0])
        self.dgp = self.gp * self.dln_gp

        self.sigma_gg_mat = sigma_gg_iso(np.outer(self.eps, self.eps)) * sigma_T
        self.M_lo = np.tril(self.sigma_gg_mat) - 0.5 * np.diag(np.diag(self.sigma_gg_mat))

        self.kap_mat = 2.0 * np.outer(self.gp, self.eps)
        self.BH_rate_mat = (3.0 * alpha_F * sigma_T * c / (4.0 * np.pi)) * (m_e / m_p) * np.where(
            self.kap_mat > 2.0, phi_BH_CZS92(self.kap_mat) / np.maximum(self.kap_mat**2, 1.0), 0.0
        )
        self._bh_ln_kap = np.log(np.maximum(self.kap_mat, 2.0))
        kappa_edges = [2.0, 6.0, 20.0, 100.0, 1000.0, 1e12]
        self._bh_masks = [(self.kap_mat >= kappa_edges[i]) & (self.kap_mat < kappa_edges[i + 1])
                          for i in range(len(kappa_edges) - 1)]
        self._syn_cache = {}
        self._cool2d_cache = {}
        self._precompute_KA()

    def _precompute_KA(self):
        self.ka_rhos = np.geomspace(1.01, 1e4, 140)
        xs = np.geomspace(1e-4, 0.999, 160)
        dxs = np.gradient(xs)
        species_list = ['gamma', 'ep', 'em', 'numu', 'anumu', 'nue', 'anue']
        self.ka_xgrid = np.geomspace(1e-3, 0.95, 36)
        self.ka_dlnx = np.log(self.ka_xgrid[1] / self.ka_xgrid[0])
        self.ka_rate_E = {}
        self.ka_xPhi = {}
        eta_2d = (self.ka_rhos[:, None]) * KA_ETA0
        for sp in species_list:
            phi_fine = KA_Phi(sp, eta_2d, xs[None, :])
            self.ka_rate_E[sp] = np.sum(phi_fine * xs[None, :] * dxs[None, :], axis=1)
            phi_x = KA_Phi(sp, eta_2d, self.ka_xgrid[None, :])
            raw_E = np.sum((self.ka_xgrid[None, :]**2) * phi_x * self.ka_dlnx, axis=1)
            scale = np.where(raw_E > 0, self.ka_rate_E[sp] / np.maximum(raw_E, 1e-100), 0.0)
            self.ka_xPhi[sp] = phi_x * scale[:, None]
        eta_mat = 4.0 * np.outer(self.gp, self.eps) / mu_pe
        self.pg_rho_mat = eta_mat / KA_ETA0
        lrho_tab = np.log(self.ka_rhos)
        rate_tot_tab = sum(self.ka_rate_E[sp] for sp in species_list)
        out = np.zeros_like(self.pg_rho_mat)
        m = self.pg_rho_mat > 1.01
        out[m] = np.interp(np.log(np.minimum(self.pg_rho_mat[m], self.ka_rhos[-1])), lrho_tab, rate_tot_tab)
        self.PG_cool_mat = out

        # Precompute vectorized binning indices for compute_PG_secondaries (~100x faster, identical numerics!)
        lrho_min = np.log(self.ka_rhos[0]); lrho_max = np.log(self.ka_rhos[-1])
        dlrho = (lrho_max - lrho_min) / (len(self.ka_rhos) - 1)
        m_act = self.pg_rho_mat > 1.01
        r_m, r_j = np.where(m_act)
        r_vals = np.minimum(self.pg_rho_mat[m_act], self.ka_rhos[-1])
        idx_r = np.clip(np.round((np.log(r_vals) - lrho_min) / dlrho).astype(int), 0, len(self.ka_rhos) - 1)
        self._pg_flat_idx = r_m * len(self.ka_rhos) + idx_r
        self._pg_j_idx = r_j

        E_sec_2d = np.outer(self.gp * mu_pe, self.ka_xgrid)
        self._pg_E_sec_2d = E_sec_2d
        ln_eps0 = np.log(self.eps[0]); ln_ge0 = np.log(self.ge[0])
        self._pg_idx_eps_2d = np.clip(np.round((np.log(np.maximum(E_sec_2d, self.eps[0])) - ln_eps0) / self.dln_eps).astype(int), 0, len(self.eps) - 1)
        self._pg_idx_ge_2d  = np.clip(np.round((np.log(np.maximum(E_sec_2d, self.ge[0])) - ln_ge0) / self.dln_ge).astype(int), 0, len(self.ge) - 1)
        self._pg_Phi_lep = self.ka_xPhi['ep'] + self.ka_xPhi['em']
        self._pg_Phi_numu_mu = self.ka_xPhi['anumu'] + self.ka_xPhi['nue'] + self.ka_xPhi['anue']

    def build_synchrotron_matrices(self, B):
        key = round(float(B), 10)
        if key in self._syn_cache:
            return self._syn_cache[key]
        b = B / B_Q; U_B = B**2 / (8.0 * np.pi)
        x_e = self.eps[:, None] / (3.0 * b * (self.ge[None, :]**2))
        R_e = R_syn(x_e)
        P_e_dim = (4.0 / 3.0) * sigma_T * c * (U_B / m_e_c2) * (self.ge**2 - 1.0)
        denom_e = np.sum(R_e * self.deps[:, None], axis=0)
        M_syn_e = np.where(denom_e[None, :] > 0, (R_e / self.eps[:, None]) * (P_e_dim / np.maximum(denom_e, 1e-100))[None, :], 0.0)
        x_p = self.eps[:, None] / (3.0 * b * (1.0 / mu_pe) * (self.gp[None, :]**2))
        R_p = R_syn(x_p)
        P_p_dim = (4.0 / 3.0) * sigma_T * (1.0 / mu_pe**2) * c * (U_B / m_e_c2) * (self.gp**2 - 1.0)
        denom_p = np.sum(R_p * self.deps[:, None], axis=0)
        M_syn_p = np.where(denom_p[None, :] > 0, (R_p / self.eps[:, None]) * (P_p_dim / np.maximum(denom_p, 1e-100))[None, :], 0.0)
        M_syn_e[:, 0] = 0.0; M_syn_p[:, 0] = 0.0
        self._syn_cache[key] = (M_syn_e, M_syn_p)
        return M_syn_e, M_syn_p

    def compute_BH_pair_injection(self, n_p, n_eps):
        Q_e = np.zeros_like(self.ge)
        w_p = n_p * self.dgp * self.gp * mu_pe
        w_g = n_eps * self.deps
        E_mj = self.BH_rate_mat * w_p[:, None] * w_g[None, :]
        tot_E_BH = float(np.sum(E_mj))
        if tot_E_BH <= 0:
            return Q_e, 0.0
        sig_ln = 0.47 * np.log(10.0)
        for mask in self._bh_masks:
            E_m = np.sum(E_mj * mask, axis=1)
            active_m = np.where(E_m > 1e-12 * tot_E_BH)[0]
            if len(active_m) == 0:
                continue
            k_eff_m = np.exp(np.sum(self._bh_ln_kap[active_m] * E_mj[active_m] * mask[active_m], axis=1) / E_m[active_m])
            gp_a = self.gp[active_m]; ka = k_eff_m; Ea = E_m[active_m]
            ge_max = gp_a / (1.0 + 2.0 * ka / mu_pe) * (np.sqrt(0.5 * ka) + np.sqrt(np.maximum(0.5 * ka - 1.0, 0.0)))**2
            ge_hi = np.minimum(ge_max, 0.15 * gp_a * mu_pe)
            ge_lo = np.maximum(1.1, gp_a / np.maximum(0.5 * ka, 1.0))
            ge_top = np.maximum(gp_a, np.minimum(ge_hi, 0.5 * ge_max))
            d_below = np.maximum(np.log(gp_a[:, None] / self.ge[None, :]), 0.0)
            d_above = np.maximum(np.log(self.ge[None, :] / ge_top[:, None]), 0.0)
            shape = np.exp(-0.5 * (d_below / (sig_ln * (1.0 + 0.3 * np.log(np.maximum(ka[:, None] / 2.0, 1.0)))))**2
                           - 0.5 * (d_above / (0.35 * sig_ln))**2
                           - self.ge[None, :] / np.maximum(ge_max[:, None], 1.0))
            shape *= (self.ge[None, :] <= 1.5 * ge_max[:, None]) & (self.ge[None, :] >= 0.3 * ge_lo[:, None])
            norm = np.sum(shape, axis=1) * self.dln_ge
            valid = norm > 0
            if np.any(valid):
                Q_e += np.sum((Ea[valid] / norm[valid])[:, None] * shape[valid] / (self.ge[None, :]**2), axis=0)
        return Q_e, tot_E_BH

    def compute_PG_secondaries(self, n_p, n_eps, B=0.0):
        if B > 0:
            U_B = B**2 / (8.0 * np.pi)
            g_pi_syn = np.sqrt(3.0 * m_pi_c2 / (4.0 * sigma_T * (m_e_c2 / m_pi_c2)**2 * c * U_B * tau_pi))
            g_mu_syn = np.sqrt(3.0 * m_mu_c2 / (4.0 * sigma_T * (m_e_c2 / m_mu_c2)**2 * c * U_B * tau_mu))
            E_pi_syn_me = g_pi_syn * (m_pi_c2 / m_e_c2)
            E_mu_syn_me = g_mu_syn * (m_mu_c2 / m_e_c2)
        else:
            E_pi_syn_me = np.inf; E_mu_syn_me = np.inf

        w_g = n_eps * self.deps
        t_pg_inv = self.PG_cool_mat @ w_g
        E_p_me = self.gp * mu_pe
        tot_E_pg = float(np.sum(n_p * self.dgp * E_p_me * t_pg_inv))
        if tot_E_pg <= 0:
            return np.zeros_like(self.eps), np.zeros_like(self.ge), np.zeros_like(self.eps), t_pg_inv, 0.0

        N_gp = len(self.gp); N_rho = len(self.ka_rhos)
        w_rho_all = np.bincount(self._pg_flat_idx, weights=w_g[self._pg_j_idx], minlength=N_gp * N_rho).reshape(N_gp, N_rho)
        np_dm = (n_p * self.dgp)[:, None] * self.ka_xgrid[None, :]
        E_sec = self._pg_E_sec_2d

        dNdlnx_g    = np_dm * (w_rho_all @ self.ka_xPhi['gamma'])
        dNdlnx_lep  = np_dm * (w_rho_all @ self._pg_Phi_lep)
        dNdlnx_numu = np_dm * (w_rho_all @ self.ka_xPhi['numu'])
        dNdlnx_mumu = np_dm * (w_rho_all @ self._pg_Phi_numu_mu)

        f_pi = 1.0 / (1.0 + (4.0 * E_sec / E_pi_syn_me)**2)
        f_mu = 1.0 / (1.0 + (3.0 * E_sec / E_mu_syn_me)**2) * f_pi
        E_fac = E_sec * self.ka_dlnx
        E_lost_pi_mu = ((1.0 - f_pi) * dNdlnx_numu + (1.0 - f_mu) * (dNdlnx_lep + dNdlnx_mumu)) * E_fac

        idx_eps_f = self._pg_idx_eps_2d.ravel()
        idx_ge_f  = self._pg_idx_ge_2d.ravel()
        Q_gam = np.bincount(idx_eps_f, weights=(dNdlnx_g * E_fac).ravel(), minlength=len(self.eps)) / (self.eps * self.deps)
        Q_nu  = np.bincount(idx_eps_f, weights=((f_pi * dNdlnx_numu + f_mu * dNdlnx_mumu) * E_fac).ravel(), minlength=len(self.eps)) / (self.eps * self.deps)
        Q_e   = np.bincount(idx_ge_f,  weights=((f_mu * dNdlnx_lep) * E_fac).ravel(), minlength=len(self.ge)) / (self.ge * self.dge)

        if B > 0 and np.sum(E_lost_pi_mu) > 0:
            g_mu_est = np.minimum(3.0 * E_sec * (m_e_c2 / m_mu_c2), E_mu_syn_me * (m_e_c2 / m_mu_c2))
            eps_mu_syn = 1.5 * (B / B_Q) * (m_e_c2 / m_mu_c2) * g_mu_est**2
            idx_ms = np.clip(np.round((np.log(np.maximum(eps_mu_syn, self.eps[0])) - np.log(self.eps[0])) / self.dln_eps).astype(int), 0, len(self.eps) - 1)
            Q_gam += np.bincount(idx_ms.ravel(), weights=E_lost_pi_mu.ravel(), minlength=len(self.eps)) / (self.eps * self.deps)
        return Q_gam, Q_e, Q_nu, t_pg_inv, tot_E_pg

    def solve_steady_electrons_exact(self, Q_e, B, U_rad_Th, t_esc):
        U_B = B**2 / (8.0 * np.pi)
        b_cool = (4.0 / 3.0) * sigma_T * c * ((U_B + U_rad_Th) / m_e_c2)
        gdot = b_cool * (self.ge**2 - 1.0)
        c_flux = np.empty_like(self.ge)
        c_flux[0] = gdot[0] * self.dge[0] / self.ge[0]
        c_flux[1:] = gdot[1:] * self.dge[1:] / (self.ge[1:] - self.ge[:-1])
        ab = np.zeros((2, len(self.ge)))
        ab[0, 1:] = -c_flux[1:]
        ab[1, :] = c_flux + self.dge / t_esc
        n_e = linalg.solve_banded((0, 1), ab, Q_e * self.dge)
        dot_n_cold = float(c_flux[0] * n_e[0])
        a_ann = (3.0 / 16.0) * sigma_T * c; b_esc = 1.0 / t_esc
        n_cold = (-b_esc + np.sqrt(b_esc**2 + 4.0 * a_ann * dot_n_cold)) / (2.0 * a_ann)
        return n_e, float(n_cold), dot_n_cold

    def solve_steady_protons_exact(self, Q_p, B, t_BH_inv, t_pg_inv, t_esc_p):
        U_B = B**2 / (8.0 * np.pi)
        t_psyn_inv = (4.0 / 3.0) * sigma_T * (1.0 / mu_pe**2) * c * (U_B / m_p_c2) * self.gp
        gdot = self.gp * (t_psyn_inv + t_BH_inv + t_pg_inv)
        c_flux = np.empty_like(self.gp)
        c_flux[0] = gdot[0] * self.dgp[0] / self.gp[0]
        c_flux[1:] = gdot[1:] * self.dgp[1:] / (self.gp[1:] - self.gp[:-1])
        ab = np.zeros((2, len(self.gp)))
        ab[0, 1:] = -c_flux[1:]
        ab[1, :] = c_flux + self.dgp / t_esc_p
        n_p = linalg.solve_banded((0, 1), ab, Q_p * self.dgp)
        return n_p, t_psyn_inv, float(c_flux[0] * n_p[0])

    def solve_free_trapped_protons(self, B, beta_in, L_sheet, L_p_power, V_layer, gp_br, p_high,
                                   t_BH_inv, t_pg_inv, t_adv):
        U_B = B**2 / (8.0 * np.pi)
        t_psyn_inv = (4.0 / 3.0) * sigma_T * (1.0 / mu_pe**2) * c * (U_B / m_p_c2) * self.gp
        gdot_cool = self.gp * (t_psyn_inv + t_BH_inv + t_pg_inv)
        a0 = e_cgs * beta_in * B / (m_p * c)
        gp_Hillas = beta_in * e_cgs * B * L_sheet / m_p_c2
        psi = gdot_cool / a0

        idx_br = int(np.argmin(np.abs(self.gp - gp_br)))
        N = len(self.gp); n_free = np.zeros(N); Q_trap_hi = np.zeros(N)
        flux = 1.0; gp_eq = gp_Hillas
        for m in range(idx_br, N):
            v_net = a0 - gdot_cool[m]
            gam_cap = (p_high - 1.0) * a0 / self.gp[m]
            if v_net <= 0.0 or self.gp[m] >= gp_Hillas:
                if gp_eq == gp_Hillas and v_net <= 0.0:
                    if m > idx_br and psi[m] > psi[m - 1]:
                        frac = (1.0 - psi[m - 1]) / (psi[m] - psi[m - 1])
                        gp_eq = np.exp(np.log(self.gp[m - 1]) + frac * self.dln_gp)
                    else:
                        gp_eq = self.gp[m]
                Q_trap_hi[m] += flux / self.dgp[m]
                n_free[m] = (flux / self.dgp[m]) / gam_cap
                flux = 0.0
                break
            step_up = (self.gp[m + 1] - self.gp[m]) if m < N - 1 else self.dgp[m]
            c_up = v_net * self.dgp[m] / step_up
            n_free[m] = flux / (c_up + gam_cap * self.dgp[m])
            Q_trap_hi[m] = gam_cap * n_free[m]
            flux = c_up * n_free[m]

        Q_low = np.zeros(N)
        if idx_br > 0 and Q_trap_hi[idx_br] > 0:
            Q_low[:idx_br] = Q_trap_hi[idx_br] * (self.gp[:idx_br] / self.gp[idx_br])**(-1.0)
        Q_trap_raw = Q_low + Q_trap_hi
        P_trap_raw = np.sum(Q_trap_raw * self.gp * self.dgp) * m_p_c2
        P_free_rad_raw = np.sum(gdot_cool * n_free * self.dgp) * m_p_c2
        P_tot_raw = P_trap_raw + P_free_rad_raw
        norm = (L_p_power / V_layer) / max(P_tot_raw, 1e-100)
        n_free *= norm; Q_trap = Q_trap_raw * norm
        n_trap, _, dot_n_p_cold = self.solve_steady_protons_exact(Q_trap, B, t_BH_inv, t_pg_inv, t_adv)
        return {
            'n_p_tot': n_free + n_trap, 'n_free': n_free, 'n_trap': n_trap, 'Q_trap': Q_trap,
            't_psyn_inv': t_psyn_inv, 'gp_eq': float(gp_eq), 'gp_Hillas': float(gp_Hillas),
            'f_free_rad': float(P_free_rad_raw / max(P_tot_raw, 1e-100)), 'dot_n_p_cold': dot_n_p_cold,
        }

    def solve_cascade(self, B, R, n_eps_ext, Q_p=None, free_trapped_cfg=None,
                      Q_e_prim=None, max_outer=45, tol=2e-4):
        t_esc_ph = R / c; t_esc_e = R / c; t_esc_p = R / c
        if Q_e_prim is None: Q_e_prim = np.zeros_like(self.ge)
        M_syn_e, M_syn_p = self.build_synchrotron_matrices(B)
        ln_ge0 = np.log(self.ge[0])
        n_eps_int = np.zeros_like(self.eps)
        ft = None

        # Prebuild upper-bidiagonal electron cooling operator A_el (fixed for given B, R!)
        U_B = B**2 / (8.0 * np.pi)
        b_cool = (4.0 / 3.0) * sigma_T * c * (U_B / m_e_c2)
        gdot = b_cool * (self.ge**2 - 1.0)
        c_flux = np.empty_like(self.ge)
        c_flux[0] = gdot[0] * self.dge[0] / self.ge[0]
        c_flux[1:] = gdot[1:] * self.dge[1:] / (self.ge[1:] - self.ge[:-1])
        N_ge = len(self.ge)
        A_el = np.diag(c_flux + self.dge / t_esc_e) - np.diag(c_flux[1:], k=1)
        M_syn_e_dge = M_syn_e * self.dge[None, :]
        a_ann = (3.0 / 16.0) * sigma_T * c; b_esc = 1.0 / t_esc_e

        for outer in range(max_outer):
            n_eps_tot = n_eps_ext + n_eps_int
            w_g = n_eps_tot * self.deps
            t_BH_inv = self.BH_rate_mat @ w_g
            t_pg_inv = self.PG_cool_mat @ w_g
            if free_trapped_cfg is not None:
                ft = self.solve_free_trapped_protons(
                    B, free_trapped_cfg['beta_in'], free_trapped_cfg['L_sheet'],
                    free_trapped_cfg['L_p'], free_trapped_cfg['V_layer'],
                    free_trapped_cfg['gp_br'], free_trapped_cfg['p_high'],
                    t_BH_inv, t_pg_inv, t_esc_p
                )
                n_p = ft['n_p_tot']; t_psyn_inv = ft['t_psyn_inv']; dot_n_p_cold = ft['dot_n_p_cold']
            else:
                n_p, t_psyn_inv, dot_n_p_cold = self.solve_steady_protons_exact(Q_p, B, t_BH_inv, t_pg_inv, t_esc_p)
            Q_gam_psyn = M_syn_p @ (n_p * self.dgp)
            Q_e_BH, _ = self.compute_BH_pair_injection(n_p, n_eps_tot)
            Q_gam_pg, Q_e_pg, Q_nu, t_pg_inv, _ = self.compute_PG_secondaries(n_p, n_eps_tot, B=B)
            kappa_gg = self.sigma_gg_mat @ w_g
            num_p = self.sigma_gg_mat @ (w_g * self.eps)
            eps_partner = np.where(kappa_gg > 0, num_p / np.maximum(kappa_gg, 1e-100), self.eps)
            ge_pair = np.maximum(self.ge[0], 0.5 * (self.eps + eps_partner))
            idx_ge_all = np.clip(np.round((np.log(ge_pair) - ln_ge0) / self.dln_ge).astype(int), 0, N_ge - 1)
            f_abs_all = (c * kappa_gg) / (1.0 / t_esc_ph + c * kappa_gg)
            Q_e_0 = Q_e_prim + Q_e_BH + Q_e_pg; Q_gam_0 = Q_gam_psyn + Q_gam_pg

            # Exact direct linear solve of the inner pair-synchrotron cascade fixed point!
            # Column-scale by diag(A_el) so condition number is O(1) with zero LinAlgWarnings.
            diag_A = c_flux + self.dge / t_esc_e
            W_abs = f_abs_all * self.eps * self.deps
            P_proj = np.zeros((N_ge, len(self.eps)))
            P_proj[idx_ge_all, np.arange(len(self.eps))] = W_abs / self.ge[idx_ge_all]
            rhs_el = Q_e_0 * self.dge + P_proj @ Q_gam_0
            K_el = A_el - P_proj @ M_syn_e_dge
            K_scaled = K_el / diag_A[None, :]
            n_e = np.maximum(linalg.solve(K_scaled, rhs_el) / diag_A, 0.0)
            dot_n_cold = float(c_flux[0] * n_e[0])
            n_cold = float((-b_esc + np.sqrt(b_esc**2 + 4.0 * a_ann * dot_n_cold)) / (2.0 * a_ann))
            Q_gam_tot = Q_gam_0 + M_syn_e_dge @ n_e

            n_eps_new = Q_gam_tot / (1.0 / t_esc_ph + c * kappa_gg)
            damp = 0.45 if outer < 10 else 0.55
            n_eps_next = (1.0 - damp) * n_eps_int + damp * n_eps_new
            e2n_old = self.eps**2 * n_eps_int; e2n_new = self.eps**2 * n_eps_next
            rel_err = float(np.max(np.abs(e2n_new - e2n_old) / (e2n_new + 1e-4 * max(np.max(e2n_new), 1e-100))))
            n_eps_int = n_eps_next
            if outer > 5 and rel_err < tol:
                break
        return {
            'iters': outer + 1, 'rel_err': rel_err,
            'n_p': n_p, 'ft_res': ft, 'dot_n_p_cold': dot_n_p_cold,
            'n_eps_int': n_eps_new, 'n_eps_tot': n_eps_ext + n_eps_new,
            'Q_gam_tot': Q_gam_tot, 'Q_nu': Q_nu, 'n_e_rel': n_e, 'n_cold': n_cold,
            'dot_n_cold': dot_n_cold, 'kappa_gg': kappa_gg,
            't_psyn_inv': t_psyn_inv, 't_BH_inv': t_BH_inv, 't_pg_inv': t_pg_inv,
        }

    def compute_upstream_loading(self, res, B, L_sheet, H_layer, beta_in, n_eps_ext,
                                 t_adv_layer, n_eps_rad_up=None, n_mu=20, n_y=90, n_mu0=14):
        """Two-zone upstream loading using exact 2D pitch-angle-preserving synchrotron
        + isotropic KN-IC cooling, correlated ballistic capture, exact gyrotropic
        anisotropic enthalpy (H_iso, H_par, P_par - P_perp), and conservative 1D
        Dirac-Moller pair annihilation (eta_ann^1D = 0.80723)."""
        U_B = B**2 / (8.0 * np.pi)
        y_cap = beta_in * L_sheet
        mu_nodes, mu_w = np.polynomial.legendre.leggauss(n_mu)
        mu = 0.5 * (mu_nodes + 1.0); w_mu = 0.5 * mu_w

        # Channel I: slab-escaping cascade photons -> upstream gamma-gamma pairs
        kappa_in = res['kappa_gg']; tau_in = kappa_in * H_layer
        x_tau = tau_in[:, None] / mu[None, :]
        P_esc_mat = np.where(x_tau > 1e-6, -np.expm1(-np.minimum(x_tau, 500.0)) / np.maximum(x_tau, 1e-30), 1.0 - 0.5 * x_tau)
        F_esc_plus = 0.5 * H_layer * res['Q_gam_tot'] * (P_esc_mat @ w_mu)
        n_eps_esc0 = np.minimum(2.0 * F_esc_plus / c, res['n_eps_int'])

        dy_grid = np.geomspace(1e-7 * L_sheet, L_sheet, n_y)
        ddy = dy_grid * np.log(dy_grid[1] / dy_grid[0])
        R_slab = 0.5 * L_sheet
        g_geom = 1.0 - dy_grid / np.sqrt(dy_grid**2 + R_slab**2)
        int_g = dy_grid - np.sqrt(dy_grid**2 + R_slab**2) + R_slab
        kappa_ext = self.sigma_gg_mat @ (n_eps_ext * self.deps)
        kappa_esc0 = self.sigma_gg_mat @ (n_eps_esc0 * self.deps)
        tau_up_v = kappa_ext[:, None] * dy_grid[None, :] + kappa_esc0[:, None] * int_g[None, :]
        kappa_up = kappa_ext[:, None] + kappa_esc0[:, None] * g_geom[None, :]
        zeta = dy_grid / y_cap
        P_cap_ball = np.where(zeta <= 1.0, 1.0 - 0.5 * zeta, 0.5 / zeta)

        n_rad_cool = n_eps_ext if n_eps_rad_up is None else n_eps_rad_up
        U_rad_up_val = float(np.sum(n_rad_cool * self.eps * self.deps) * m_e_c2)
        m_hi = self.eps > 2.04
        g0_hi = 0.5 * self.eps[m_hi]
        ckey = (round(float(B), 6), round(float(L_sheet), 4), round(float(beta_in), 6),
                round(U_rad_up_val, 6), n_y, n_mu0)
        if ckey in self._cool2d_cache:
            g_arr, bpar_arr, _, H_iso, H_par, dP_aniso, mu0, w_mu0 = self._cool2d_cache[ckey]
        else:
            res_2d = compute_2D_pitch_cooling(
                g0_hi, dy_grid, B, beta_in, n_rad_cool, self.eps, self.deps, n_mu0=n_mu0, step_tol=0.16
            )
            self._cool2d_cache[ckey] = res_2d
            g_arr, bpar_arr, _, H_iso, H_par, dP_aniso, mu0, w_mu0 = res_2d
        beta0_hi = np.sqrt(1.0 - 1.0 / g0_hi**2)
        P_cap_2d = np.maximum(0.0, 1.0 - (dy_grid[None, :, None] / y_cap) * (beta0_hi[:, None, None] * mu0[None, None, :]))
        P_cap_n = np.sum(P_cap_2d * w_mu0[None, None, :], axis=2)

        exp_term = np.exp(-np.minimum(tau_up_v[m_hi, :, None] / mu[None, None, :], 500.0))
        dP_dep_dy = kappa_up[m_hi, :] * np.einsum('im,iym,m->iy', P_esc_mat[m_hi, :], exp_term, w_mu / mu)
        frac_hi = np.where(kappa_in > 0, (self.M_lo @ (res['n_eps_tot'] * self.deps)) / np.maximum(kappa_in, 1e-100), 1.0)
        F0_hi = 0.5 * H_layer * res['Q_gam_tot'][m_hi] * frac_hi[m_hi]

        q_pm_ball_y = 2.0 * np.sum((F0_hi * self.deps[m_hi])[:, None] * dP_dep_dy * P_cap_n, axis=0)
        v_in = beta_in * c
        # Conservative 1D Dirac-Moller annihilation rate (lower bound for all pitch-angle-cooled pairs)
        a_ann = ETA_ANN_1D_INF * (3.0 / 16.0) * sigma_T * c

        wt_I = (2.0 * (F0_hi * self.deps[m_hi])[:, None, None]) * dP_dep_dy[:, :, None] * P_cap_2d * w_mu0[None, None, :] * ddy[None, :, None]
        n_up_I_noann = float(np.sum(wt_I) / v_in)
        w_I_iso_noann = float(m_e_c2 * np.sum(wt_I * H_iso) / v_in)
        w_I_par_noann = float(m_e_c2 * np.sum(wt_I * H_par) / v_in)
        dP_I_noann    = float(m_e_c2 * np.sum(wt_I * dP_aniso) / v_in)
        mean_g_I      = float(np.sum(wt_I * g_arr) / max(np.sum(wt_I), 1e-100))

        n_curr = 0.0
        for k in range(len(dy_grid) - 1, -1, -1):
            ds = (dy_grid[k + 1] - dy_grid[k]) if k < len(dy_grid) - 1 else ddy[k]
            rhs = v_in * n_curr + q_pm_ball_y[k] * ds
            n_curr = (-v_in + np.sqrt(v_in**2 + 4.0 * a_ann * ds * rhs)) / (2.0 * a_ann * ds)
        n_up_I_ball = float(n_curr)
        f_ann = n_up_I_ball / max(n_up_I_noann, 1e-100) if n_up_I_noann > 0 else 1.0
        w_up_I_iso = w_I_iso_noann * f_ann
        w_up_I_par = w_I_par_noann * f_ann
        dP_up_I    = dP_I_noann * f_ann

        # Channel II: free meandering 3D protons in upstream
        n_p_layer = res['n_p']
        if res.get('ft_res') is not None:
            n_p_free = res['ft_res']['n_free']
        else:
            n_p_free = np.minimum(1.0, (self.gp * m_p_c2 / (e_cgs * beta_in * B * c)) / t_adv_layer) * n_p_layer
        n_eps_up0 = n_eps_ext + 0.5 * n_eps_esc0
        Q_e_BH_II, _ = self.compute_BH_pair_injection(n_p_free, n_eps_up0)
        Q_gam_pg_II, Q_e_pg_II, _, _, _ = self.compute_PG_secondaries(n_p_free, n_eps_up0, B=B)
        r_Lp = self.gp * m_p_c2 / (e_cgs * B)
        w_f = n_p_free * self.dgp * self.gp * (self.BH_rate_mat @ (n_eps_up0 * self.deps))
        dy_II = float(np.clip(np.sum(w_f * r_Lp) / max(np.sum(w_f), 1e-100), 1e-7 * L_sheet, L_sheet)) if np.sum(w_f) > 0 else 0.1 * y_cap
        # Pitch-angle-preserving cooling for direct Channel II pairs at dy_II (only if active!)
        Q_e_dir_II = Q_e_BH_II + Q_e_pg_II
        if np.sum(Q_e_dir_II) > 0:
            act_e = np.where(Q_e_dir_II * self.ge * self.dge > 1e-10 * np.sum(Q_e_dir_II * self.ge * self.dge))[0]
            _, _, _, H_iso_II, H_par_II, dP_II, mu0_II, w_mu0_II = compute_2D_pitch_cooling(
                self.ge[act_e], np.array([dy_II]), B, beta_in, n_rad_cool, self.eps, self.deps, n_mu0=n_mu0, step_tol=0.20
            )
            beta0_e = np.sqrt(1.0 - 1.0 / self.ge[act_e]**2)
            P_cap_II_2d = np.maximum(0.0, 1.0 - (dy_II / y_cap) * (beta0_e[:, None] * mu0_II[None, :]))
            wt_II = (0.5 * H_layer / v_in) * (Q_e_dir_II[act_e] * self.dge[act_e])[:, None] * P_cap_II_2d * w_mu0_II[None, :]
            n_up_II_dir     = float(np.sum(wt_II))
            w_up_II_dir_iso = float(m_e_c2 * np.sum(wt_II * H_iso_II[:, 0, :]))
            w_up_II_dir_par = float(m_e_c2 * np.sum(wt_II * H_par_II[:, 0, :]))
            dP_up_II_dir    = float(m_e_c2 * np.sum(wt_II * dP_II[:, 0, :]))
        else:
            n_up_II_dir = w_up_II_dir_iso = w_up_II_dir_par = dP_up_II_dir = 0.0

        M_syn_e, _ = self.build_synchrotron_matrices(B)
        n_e_II_cool, _, _ = self.solve_steady_electrons_exact(Q_e_dir_II, B, U_rad_up_val, max(dy_II / v_in, 1e-10))
        Q_gam_II_tot = Q_gam_pg_II + M_syn_e @ (n_e_II_cool * self.dge)
        dP_dep_II = kappa_up[m_hi, :] * np.einsum('iym,m->iy', exp_term, w_mu / mu)
        F0_II = 0.5 * H_layer * Q_gam_II_tot[m_hi]
        q_pm_II_cas_y = 2.0 * np.sum((F0_II * self.deps[m_hi])[:, None] * dP_dep_II * P_cap_n, axis=0)
        wt_IIc = (2.0 * (F0_II * self.deps[m_hi])[:, None, None]) * dP_dep_II[:, :, None] * P_cap_2d * w_mu0[None, None, :] * ddy[None, :, None]
        n_up_II_cas_noann = float(np.sum(wt_IIc) / v_in)
        w_IIc_iso_noann = float(m_e_c2 * np.sum(wt_IIc * H_iso) / v_in)
        w_IIc_par_noann = float(m_e_c2 * np.sum(wt_IIc * H_par) / v_in)
        dP_IIc_noann    = float(m_e_c2 * np.sum(wt_IIc * dP_aniso) / v_in)

        # Combined Channel I + II 1D Riccati annihilation ODE
        q_pm_tot_y = q_pm_ball_y + q_pm_II_cas_y
        n_tot_c = 0.0
        for k in range(len(dy_grid) - 1, -1, -1):
            ds = (dy_grid[k + 1] - dy_grid[k]) if k < len(dy_grid) - 1 else ddy[k]
            rhs = v_in * n_tot_c + q_pm_tot_y[k] * ds
            n_tot_c = (-v_in + np.sqrt(v_in**2 + 4.0 * a_ann * ds * rhs)) / (2.0 * a_ann * ds)
        n_up_tot_ann = float(n_tot_c) + n_up_II_dir
        n_up_II_cas = max(n_up_tot_ann - n_up_I_ball - n_up_II_dir, 0.0)
        f_ann_IIc = n_up_II_cas / max(n_up_II_cas_noann, 1e-100) if n_up_II_cas_noann > 0 else 1.0
        w_up_II_cas_iso = w_IIc_iso_noann * f_ann_IIc
        w_up_II_cas_par = w_IIc_par_noann * f_ann_IIc
        dP_up_II_cas    = dP_IIc_noann * f_ann_IIc

        # Channel III: slab-trapped photomeson neutrons -> upstream n-gamma -> p pi^-
        kappa_pg = 0.2
        Gamma_in = res['t_pg_inv'] / kappa_pg
        tau_ng_in = Gamma_in * (H_layer / c)
        x_n = tau_ng_in[:, None] / mu[None, :]
        P_esc_n_mat = np.where(x_n > 1e-6, -np.expm1(-np.minimum(x_n, 500.0)) / np.maximum(x_n, 1e-30), 1.0 - 0.5 * x_n)
        Gamma_ext = (self.PG_cool_mat @ (n_eps_ext * self.deps)) / kappa_pg
        Gamma_esc0 = (self.PG_cool_mat @ (n_eps_esc0 * self.deps)) / kappa_pg
        kappa_ng_up = (Gamma_ext[:, None] + Gamma_esc0[:, None] * g_geom[None, :]) / c
        tau_ng_up_v = (Gamma_ext[:, None] * dy_grid[None, :] + Gamma_esc0[:, None] * int_g[None, :]) / c
        exp_n = np.exp(-np.minimum(tau_ng_up_v[:, :, None] / mu[None, None, :], 500.0))
        dP_dep_n_dy = kappa_ng_up * np.einsum('im,iym,m->iy', P_esc_n_mat, exp_n, w_mu / mu)
        S_cool_p = np.exp(-np.minimum(kappa_pg * tau_ng_up_v / beta_in, 50.0))
        f_mag_p = 1.0 / (1.0 + (0.64 * r_Lp / y_cap)**2)
        f_up_n_E = np.sum(dP_dep_n_dy * S_cool_p * (P_cap_ball * ddy)[None, :], axis=1)
        F_n0_E = 0.5 * H_layer * 0.5 * Gamma_in * n_p_layer * (0.8 * self.gp * m_p_c2)
        w_up_III_p = float((1.0 / v_in) * np.sum(F_n0_E * f_up_n_E * 0.5 * 0.8 * (4.0 / 3.0) * f_mag_p * self.dgp))

        return {
            'n_up_I_ball': n_up_I_ball, 'f_ann': f_ann, 'mean_g_I': mean_g_I,
            'w_up_I_iso': w_up_I_iso, 'w_up_I_par': w_up_I_par, 'dP_up_I': dP_up_I,
            'n_up_II_dir': n_up_II_dir, 'w_up_II_dir_iso': w_up_II_dir_iso, 'w_up_II_dir_par': w_up_II_dir_par, 'dP_up_II_dir': dP_up_II_dir,
            'n_up_II_cas': n_up_II_cas, 'w_up_II_cas_iso': w_up_II_cas_iso, 'w_up_II_cas_par': w_up_II_cas_par, 'dP_up_II_cas': dP_up_II_cas,
            'w_up_III_p': w_up_III_p,
        }


def make_graybody(eps_grid, u_ext, E_peak_eV):
    kT_dim = (E_peak_eV / 2.8214) * eV_to_erg / m_e_c2
    x = eps_grid / kT_dim
    raw = np.where(x < 500.0, eps_grid**2 / np.maximum(np.expm1(np.minimum(x, 500.0)), 1e-30), 0.0)
    deps = eps_grid * np.log(eps_grid[1] / eps_grid[0])
    return raw * (u_ext / (np.sum(raw * eps_grid * deps) * m_e_c2))


def make_powerlaw(eps_grid, u_ext, E_min_eV, E_max_eV, alpha=2.0):
    eps_min = E_min_eV * eV_to_erg / m_e_c2; eps_max = E_max_eV * eV_to_erg / m_e_c2
    raw = np.where((eps_grid >= eps_min) & (eps_grid <= eps_max), eps_grid**(-alpha), 0.0)
    deps = eps_grid * np.log(eps_grid[1] / eps_grid[0])
    return raw * (u_ext / (np.sum(raw * eps_grid * deps) * m_e_c2))


def make_broken_pl_Qp(gp_grid, L_p, V_layer, gp_br, gp_max, s_post=2.0):
    raw = np.where(gp_grid <= gp_br, (gp_grid / gp_br)**(-1.0),
                   np.where(gp_grid <= gp_max, (gp_grid / gp_br)**(-s_post), 0.0))
    dgp = gp_grid * np.log(gp_grid[1] / gp_grid[0])
    return raw * ((L_p / V_layer) / (np.sum(raw * gp_grid * dgp) * m_p_c2))


# ==============================================================================
# Verification Suites 1-6
# ==============================================================================

def suite_1_kernels():
    print("=" * 84)
    print("SUITE 1: MICROPHYSICAL KERNELS & CROSS-SECTION HIERARCHY")
    print("=" * 84)
    int_R, _ = integrate.quad(R_syn, 0, np.inf, limit=200)
    exact_R = 8.0 * np.pi / (27.0 * np.sqrt(3.0))
    assert abs(int_R - exact_R) / exact_R < 1e-6

    p_lo = float(phi_BH_CZS92(24.99)); p_hi = float(phi_BH_CZS92(25.01))
    assert abs(p_hi - p_lo) / p_lo < 0.01
    R_m87 = 10**15.3; E_ext = 0.01 * eV_to_erg; x_ext = E_ext / m_e_c2
    n_ext = (1e42 / (4 * np.pi * R_m87**2 * c)) / E_ext
    k0 = 2.0 * 1e9 * x_ext
    f_BH_m87 = (3.0 * alpha_F * sigma_T * c / (4.0 * np.pi)) * (m_e / m_p) * n_ext * float(phi_BH_CZS92(k0)) / k0**2 * (R_m87 / c)
    assert 0.05 < f_BH_m87 < 0.07

    s_scan = np.geomspace(1.01, 1e3, 1000)
    sig_gg_max = float(np.max(sigma_gg_iso(s_scan))) * sigma_T
    xs = np.geomspace(1e-5, 0.999, 400)
    sig_pg_10 = sum(np.trapezoid(xs * KA_Phi(sp, 10.0 * KA_ETA0, xs), xs) / c
                    for sp in ['gamma', 'ep', 'em', 'numu', 'anumu', 'nue', 'anue'])
    k_scan = np.geomspace(2.1, 1e4, 500)
    sig_BH_max = float(np.max((3.0 * alpha_F * sigma_T / (4.0 * np.pi)) * (m_e / m_p) * phi_BH_CZS92(k_scan) / k_scan**2))
    r_gg_pg = sig_gg_max / sig_pg_10
    r_gg_bh = sig_gg_max / sig_BH_max
    assert r_gg_pg > 2000.0 and r_gg_bh > 1e5
    print(f"  int R_syn(x)dx = {int_R:.6f} (analytic {exact_R:.6f}); BH continuity at k=25: {p_hi/p_lo:.4f}")
    print(f"  M87* f_BH(gp=1e9, mono 0.01 eV) = {f_BH_m87:.4f} (2602.23435 Eq. A6: ~0.06)")
    print(f"  sig_gg^max = {sig_gg_max/sigma_T:.4f} sigma_T = {sig_gg_max:.3e} cm^2")
    print(f"  <sigma*kappa>_pg(rho=10) = {sig_pg_10*1e30:.1f} ub; hat_sigma_BH^max = {sig_BH_max*1e30:.2f} ub")
    print(f"  Cross-section hierarchy: sig_gg^max / sig_pg = {r_gg_pg:.0f}, sig_gg^max / sig_BH = {r_gg_bh:.0f}")
    print("  [PASS] Suite 1")


def suite_2_theorems_1_2_3():
    print("\n" + "=" * 84)
    print("SUITE 2: THEOREMS 1, 2 (REPAIRED PITCH-ANGLE & 1D ANNIHILATION), & 3 (EXPLICIT DOMAINS)")
    print("=" * 84)

    # --- Theorem 1 ---
    for tau, alpha in [(0.5, 1.0), (2.0, 0.5), (10.0, 1.0)]:
        q_val, _ = integrate.quad(lambda mu: ((1.0 - np.exp(-tau / mu)) / (tau / mu)) * (1.0 - np.exp(-alpha * tau / mu)), 0.0, 1.0, limit=100)
        assert abs(q_val - float(f_up_N_box(tau, alpha))) < 1e-10
    taus = np.geomspace(1e-4, 1e4, 500)
    f_box_1 = float(np.max(f_up_N_box(taus, 1.0))); tau_box_1 = float(taus[np.argmax(f_up_N_box(taus, 1.0))])
    f_bal_1 = float(np.max(f_up_N_ballistic(taus, 1.0))); tau_bal_1 = float(taus[np.argmax(f_up_N_ballistic(taus, 1.0))])
    assert 0.33 < f_box_1 < 0.34 and 0.32 < f_bal_1 < 0.335
    print(f"  Theorem 1 (alpha=1): max f_box = {f_box_1:.4f} (tau={tau_box_1:.2f}), max f_ball = {f_bal_1:.4f} (tau={tau_bal_1:.2f})")

    # --- Repaired Theorem 2a: Exact pitch-angle-preserving synchrotron bound ---
    print("  Repaired Theorem 2a (exact v_par-conserving pure synchrotron, U_rad=0, no scattering):")
    tau_scan = np.geomspace(1e-3, 1e3, 35)
    for ell_B, g0 in [(0.01, 10.0), (1.0, 10.0), (3.0, 2500.0), (1000.0, 3.0), (1000.0, 100.0), (1e6, 100.0)]:
        vals = [E_hot_pitch_exact(ti, g0, ell_B, alpha=1.0) for ti in tau_scan]
        max_iso = max(v[0] for v in vals); max_par = max(v[1] for v in vals)
        bnd_iso, res_iso, tr_iso = E_hot_pitch_analytic_bound(g0, ell_B, alpha=1.0, mode="iso")
        bnd_par, _, _ = E_hot_pitch_analytic_bound(g0, ell_B, alpha=1.0, mode="par")
        old_bnd, _ = E_hot_fast_scatt_bound(g0, ell_B, alpha=1.0)
        assert max_iso <= bnd_iso * (1.0 + 1e-6) and max_par <= bnd_par * (1.0 + 1e-6)
        if ell_B == 1000.0 and g0 == 100.0:
            # Confirm reviewer's exact point: pitch-angle residual exceeds old isotropic bound by >10x!
            assert max_iso > 10.0 * old_bnd and max_par > 20.0 * old_bnd
        print(f"    ell_B={ell_B:9.2f}, g0={g0:6.1f} | ISO={max_iso:.3e} <= {bnd_iso:.3e} (res={res_iso:.2e}+tr={tr_iso:.2e}) | "
              f"PAR={max_par:.3e} <= {bnd_par:.3e} | [fast-scatt bnd={old_bnd:.2e}]")

    # --- Repaired Theorem 2c: 1D parallel-streaming Dirac-Moller annihilation rate ---
    eta_inf = eta_ann_1D_dirac(1e4, n_q=80)
    eta_g2  = eta_ann_1D_dirac(2.0, n_q=80)
    assert abs(eta_inf - ETA_ANN_1D_INF) < 1e-5 and eta_g2 > eta_inf > 0.807
    c_sig_e_1D = np.sqrt(eta_inf)
    c_sig_h_iso_1D = c_sig_e_1D / (7.0 * np.pi / 12.0)
    c_sig_h_par_1D = c_sig_e_1D / (3.0 * np.pi / 4.0)
    print(f"  Repaired Theorem 2c (1D-cooled annihilation): eta_ann^1D(g0->inf)={eta_inf:.6f} (g0=2: {eta_g2:.6f})")
    print(f"    => no-scattering 1D Riccati prefactors: sig_e >= {c_sig_e_1D:.4f} * floor_cold, "
          f"sig_h_iso >= {c_sig_h_iso_1D:.4f} * floor_cold, sig_h_par >= {c_sig_h_par_1D:.4f} * floor_cold")

    # --- Independent Radau verification of the 2D (gamma', gamma_par) cooling ODE solver ---
    eps_t = np.geomspace(1e-10, 1e4, 240); deps_t = eps_t * np.log(eps_t[1] / eps_t[0])
    L_sh = 1e15; beta0 = 0.1; dy_r = np.geomspace(1e-6 * L_sh, L_sh, 75)
    for lbl, eB, ee, Ee in [("Pure Syn", 100.0, 0.0, 1e4), ("Mixed Syn+IC", 1.0, 10.0, 1e4), ("KN-IC dom", 1e-6, 100.0, 3e3)]:
        Bt = np.sqrt(8.0 * np.pi * eB * m_e_c2 / (sigma_T * L_sh))
        nt = make_graybody(eps_t, ee * m_e_c2 / (sigma_T * L_sh), Ee) if ee > 0 else np.zeros_like(eps_t)
        g_2d, _, _, _, _, _, mu0_t, _ = compute_2D_pitch_cooling(np.array([10.0, 1e5]), dy_r, Bt, beta0, nt, eps_t, deps_t, n_mu0=12, step_tol=0.14)
        g_tb = np.geomspace(1.0001, 1e13, 320); lg_tb = np.log(g_tb)
        bic_tb = (4.0 / 3.0) * sigma_T * c * (f_KN_cool(4.0 * np.outer(g_tb, eps_t)) @ (nt * eps_t * deps_t))
        bB = (4.0 / 3.0) * sigma_T * c * (Bt**2 / (8.0 * np.pi * m_e_c2))
        t_ev = dy_r / (beta0 * c)
        max_ie = 0.0
        for ig, g0i in enumerate([10.0, 1e5]):
            m0 = mu0_t[6]
            bp0 = np.sqrt(1.0 - 1.0 / g0i**2) * m0; gpar0 = 1.0 / np.sqrt(1.0 - bp0**2); gp0 = g0i / gpar0
            def rhs(t, y):
                gv = 1.0 + max(y[0], 0.0); gpv = 1.0 + max(y[1], 0.0)
                bic = float(np.interp(np.log(np.clip(gv * gpv, g_tb[0], g_tb[-1])), lg_tb, bic_tb))
                return [-(1.5 * bB / gpv + bic * gpv) * (gv**2 - 1.0), -bic * (gpv**2 - 1.0) / gv]
            sol = integrate.solve_ivp(rhs, (0.0, t_ev[-1]), [gp0 - 1.0, gpar0 - 1.0], t_eval=t_ev, method='Radau', rtol=1e-7, atol=1e-10)
            g_ref = (1.0 + np.maximum(sol.y[0], 0.0)) * (1.0 + np.maximum(sol.y[1], 0.0))
            ie = abs(np.trapezoid(g_2d[ig, :, 6], dy_r) - np.trapezoid(g_ref, dy_r)) / np.trapezoid(g_ref, dy_r)
            max_ie = max(max_ie, ie)
        assert max_ie < 5e-3
        print(f"  2D cooling ODE vs Radau [{lbl:12s}]: max integral rel err = {max_ie:.3e}")

    # --- Repaired Theorem 3: QED crossing symmetry + Grid-free ell_B=0 hadronic KN floor ---
    s_grid = np.geomspace(1.05, 1e6, 2000)
    ratios = (2.0 / 3.0) * s_grid * f_KN_cool(2.0 * s_grid) / sigma_gg_iso(s_grid)
    R_min = float(np.min(ratios)); s_min = float(s_grid[np.argmin(ratios)]); R_hi = float(ratios[-1])
    assert 0.605 < R_min < 0.615 and 0.95 < R_hi < 1.0
    print(f"  Theorem 3 (QED crossing symmetry): min R_QED = {R_min:.4f} (at s0={s_min:.2f}), R_QED(1e6) = {R_hi:.4f}")

    # Grid-free ell_B=0 hadronic-coupled pure-QED hot-pair floor (monochromatic target)
    hat_sig_pg = 62.1e-30
    mu_n24, mu_w24 = np.polynomial.legendre.leggauss(24); mu24 = 0.5 * (mu_n24 + 1.0); w24 = 0.5 * mu_w24
    def prod_fpg_Ehot_KN(s0, tau_in, alpha=1.0, beta_in=0.1):
        sig_gg = float(sigma_gg_iso(s0))
        if sig_gg <= 0: return 0.0
        f_pg = min(1.0, (hat_sig_pg / (sig_gg * sigma_T)) * (alpha * tau_in / beta_in))
        x_tab = np.geomspace(1e-6, 1.0, 320)
        rate_x = ((2.0 / 3.0) * s0 / (beta_in * sig_gg)) * (x_tab**2) * f_KN_cool(2.0 * s0 * x_tab)
        inv_r = 1.0 / np.maximum(rate_x, 1e-100)
        du_seg = 0.5 * (inv_r[:-1] + inv_r[1:]) * np.diff(x_tab)
        u_of_x = np.zeros_like(x_tab); u_of_x[:-1] = np.cumsum(du_seg[::-1])[::-1]
        u_inc = u_of_x[::-1]; x_dec = x_tab[::-1]; u_max = float(u_inc[-1])
        u_g = np.geomspace(1e-7 * u_max, u_max, 180); du_g = u_g * np.log(u_g[1] / u_g[0])
        x_u = np.interp(u_g, u_inc, x_dec, left=1.0, right=0.0)
        yh = u_g / (alpha * tau_in); P_c = np.where(yh <= 1.0, 1.0 - 0.5 * yh, 0.5 / yh)
        t = tau_in / mu24; P_e = np.where(t > 1e-7, -np.expm1(-np.minimum(t, 500.0)) / np.maximum(t, 1e-30), 1.0 - 0.5 * t)
        K_u = np.exp(-np.minimum(u_g[:, None] / mu24[None, :], 500.0)) @ (w24 * P_e / mu24)
        return f_pg * float((4.0 / 3.0) * np.sum(K_u * P_c * x_u * du_g))

    print("  Grid-free hadronic-coupled pure-QED hot-pair floor (ell_B=0, f_cas=0.25):")
    for alpha, lbl, exp_lo, exp_hi in [
        (1.0, "H = y_cap (alpha=1)", 30.5, 31.8),
        (100.0, "H = 0.01 y_cap (alpha=100)", 18.0, 19.0),
        (1e5, "H -> 0 (alpha->inf)", 9.5, 10.3),
    ]:
        best = (0.0, 1e4, 0.05)
        for s0 in np.geomspace(1.2, 5e5, 35):
            r = optimize.minimize_scalar(lambda lt: -prod_fpg_Ehot_KN(s0, np.exp(lt), alpha=alpha), bounds=(-10.0, 4.0), method='bounded')
            if -r.fun > best[0]: best = (-r.fun, float(s0), float(np.exp(r.x)))
        r2 = optimize.minimize(lambda z: -prod_fpg_Ehot_KN(1.0 + np.exp(z[0]), np.exp(z[1]), alpha=alpha),
                               [np.log(best[1] - 1.0), np.log(best[2])], method='Nelder-Mead', options={'xatol': 1e-3, 'fatol': 1e-5})
        val_opt = -r2.fun; s0_opt = 1.0 + np.exp(r2.x[0]); tau_opt = np.exp(r2.x[1])
        sh_kn = 1.0 / (0.25 * val_opt)
        assert exp_lo < sh_kn < exp_hi
        print(f"    [{lbl:26s}] sup(f_pg*E_hot^KN)={val_opt:.5f} (s0={s0_opt:8.1f}, tau={tau_opt:.4f}) => sig_h^KN >= {sh_kn:.2f}")

    # --- Explicit-domain converged evaluation, reviewer counterexamples & resolution convergence ---
    _dom_cache = {}
    def eval_domain_pt(E_ext_eV, ell_ext, ell_B, H_rat, N_et=320, N_y=110, N_mu=20, f_cas=0.25):
        gkey = (N_et, N_y, N_mu)
        if gkey not in _dom_cache:
            et = np.geomspace(1e-10, 1e4, N_et); det = et * np.log(et[1] / et[0])
            ehi = np.unique(np.concatenate([2.0 + np.geomspace(1e-3, 1.0, 40), np.geomspace(3.0, 1e12, 200)]))
            sgg = sigma_gg_iso(np.outer(ehi, et)) * sigma_T
            mn, mw = np.polynomial.legendre.leggauss(N_mu); muv = 0.5 * (mn + 1.0); wmv = 0.5 * mw
            dy = np.geomspace(1e-6 * L_sh, L_sh, N_y); ddy = dy * np.log(dy[1] / dy[0])
            _dom_cache[gkey] = (et, det, ehi, sgg, muv, wmv, dy, ddy)
        et, det, ehi, sgg, muv, wmv, dy, ddy = _dom_cache[gkey]
        y_cap = beta0 * L_sh; H_sh = H_rat * y_cap
        P_avg = np.where(dy <= y_cap, 1.0 - 0.5 * dy / y_cap, 0.5 * y_cap / dy)
        g_geom = 1.0 - dy / np.sqrt(dy**2 + (0.5 * L_sh)**2)
        g0h = 0.5 * ehi

        B = np.sqrt(8.0 * np.pi * ell_B * m_e_c2 / (sigma_T * L_sh)) if ell_B > 0 else 0.0
        n_ext = make_graybody(et, ell_ext * m_e_c2 / (sigma_T * L_sh), E_ext_eV)
        f_pg = min(1.0, hat_sig_pg * float(np.sum(n_ext * det)) * L_sh)
        k_ext = sgg @ (n_ext * det)
        tau_in = k_ext * H_sh; tau_up = k_ext[:, None] * dy[None, :]
        xt = tau_in[:, None] / muv[None, :]
        Pe = np.where(xt > 1e-6, -np.expm1(-np.minimum(xt, 500.0)) / np.maximum(xt, 1e-30), 1.0 - 0.5 * xt)
        expt = np.exp(-np.minimum(tau_up[:, :, None] / muv[None, None, :], 500.0))
        dP = k_ext[:, None] * np.einsum('im,iym,m->iy', Pe, expt, wmv / muv)

        _, H_fast = compute_KN_upstream_cooling_iso(g0h, dy, B, beta0, n_ext, et, det)
        E_fast = np.sum(dP * H_fast * (P_avg * ddy)[None, :], axis=1) / g0h
        sh_fast = 1.0 / max(f_cas * f_pg * float(np.max(E_fast)), 1e-30)

        f_est = np.sum(dP * (P_avg * ddy)[None, :], axis=1)
        act = np.where(f_est > 1e-3 * max(float(np.max(f_est)), 1e-30))[0]
        _, _, dx_a, H_iso, H_par, dP_an, mu0_a, w_mu0_a = compute_2D_pitch_cooling(
            g0h[act], dy, B, beta0, n_ext, et, det, n_mu0=12, step_tol=0.18
        )
        b0a = np.sqrt(1.0 - 1.0 / g0h[act]**2)
        P2d_b = np.maximum(0.0, 1.0 - (dy[None, :, None] / y_cap) * (b0a[:, None, None] * mu0_a[None, None, :]))
        wb = dP[act, :, None] * ddy[None, :, None] * P2d_b * w_mu0_a[None, None, :]
        E_pb = np.sum(wb * H_par, axis=(1, 2)) / g0h[act]
        E_db = np.sum(wb * dP_an, axis=(1, 2)) / g0h[act]
        sh_pa_ball = float(np.min(np.maximum(1.0 - f_cas * f_pg * E_db, 0.0) / np.maximum(f_cas * f_pg * E_pb, 1e-30)))

        P2d_g = np.maximum(0.0, 1.0 - dx_a / L_sh) * g_geom[None, :, None]
        wg = dP[act, :, None] * ddy[None, :, None] * P2d_g * w_mu0_a[None, None, :]
        E_pg_ = np.sum(wg * H_par, axis=(1, 2)) / g0h[act]
        E_dg_ = np.sum(wg * dP_an, axis=(1, 2)) / g0h[act]
        sh_pa_geom = float(np.min(np.maximum(1.0 - f_cas * f_pg * E_dg_, 0.0) / np.maximum(f_cas * f_pg * E_pg_, 1e-30)))
        return sh_fast, sh_pa_ball, sh_pa_geom

    print("  Explicit-domain minima, reviewer test points & resolution convergence (f_cas=0.25):")
    # Key domain minima & reviewer points checked at Med (320,110,20) vs Fine (560,200,28)
    pts = [
        ("D1 min (10keV, ell=316, ell_B=1e-6, H=1)",    1e4, 316.2, 1e-6, 1.0),
        ("D1 min (10keV, ell=316, ell_B=1e-6, H=0.01)", 1e4, 316.2, 1e-6, 0.01),
        ("D1 ell_B=0 (10keV, ell=215, ell_B=0, H=1)",   1e4, 214.6, 0.0,  1.0),
        ("D1 U_B>=U_ext (10keV, ell=1e3, ell_B=1e3, H=1)", 1e4, 1e3, 1e3, 1.0),
        ("Rev pt (3keV, ell=100, ell_B=1e-6, H=1)",     3e3, 100.0, 1e-6, 1.0),
        ("Rev pt (100keV, ell=1e3, ell_B=1e-6, H=1)",   1e5, 1e3,   1e-6, 1.0),
        ("Rev pt (100keV, ell=1e3, ell_B=1e-6, H=0.01)",1e5, 1e3,   1e-6, 0.01),
    ]
    for lbl, Ee, le, lB, Hr in pts:
        sf_m, sb_m, sg_m = eval_domain_pt(Ee, le, lB, Hr, N_et=260, N_y=90, N_mu=16)
        sf_f, sb_f, sg_f = eval_domain_pt(Ee, le, lB, Hr, N_et=440, N_y=150, N_mu=24)
        err_c = max(abs(sf_f - sf_m) / sf_f, abs(sb_f - sb_m) / sb_f, abs(sg_f - sg_m) / sg_f)
        assert err_c < 0.015, f"Convergence failure on {lbl}: {err_c}"
        print(f"    {lbl:48s}: fast={sf_f:6.2f}, PA_eff(ball)={sb_f:6.2f}, PA_eff(geom)={sg_f:6.2f} (conv {100*err_c:.2f}%)")
    print("  [PASS] Suite 2")


def suite_3_theorem_4():
    print("\n" + "=" * 84)
    print("SUITE 3: THEOREM 4 (3D FREE+TRAPPED COOLED ION PILEUP EXPONENT)")
    print("=" * 84)
    solver = HadronicReconnectionSolver(N_eps=100, N_ge=80, N_gp=240)
    B = 100.0; beta_in = 0.1; L_sh = 1e16; V_sh = 1e46; L_p = 1e43; gp_br = 1e7
    zeros = np.zeros_like(solver.gp); t_adv = 1e10
    gp_eq_ana = np.sqrt(6.0 * np.pi * e_cgs * beta_in / (sigma_T * B)) * mu_pe
    f_rads = {}
    for p_hi in [2.0, 2.5, 3.0, 3.5]:
        ft = solver.solve_free_trapped_protons(B, beta_in, L_sh, L_p, V_sh, gp_br, p_hi, zeros, zeros, t_adv)
        assert abs(ft['gp_eq'] - gp_eq_ana) / gp_eq_ana < 0.01
        f_rads[p_hi] = ft['f_free_rad']
        i50 = np.argmin(np.abs(solver.gp - 0.5 * gp_eq_ana))
        i71 = np.argmin(np.abs(solver.gp - (1.0 / np.sqrt(2.0)) * gp_eq_ana))
        r50 = ft['n_free'][i50] / ft['n_trap'][i50]
        r71 = ft['n_free'][i71] / ft['n_trap'][i71]
        if p_hi == 2.0:
            r50_ana = (solver.gp[i50] / gp_eq_ana)**2 / (1.0 - (solver.gp[i50] / gp_eq_ana)**2)
            r71_ana = (solver.gp[i71] / gp_eq_ana)**2 / (1.0 - (solver.gp[i71] / gp_eq_ana)**2)
            assert abs(r50 - r50_ana) / r50_ana < 0.08
            assert abs(r71 - r71_ana) / r71_ana < 0.12
        print(f"  p_>={p_hi:.1f} (nu_pile={(p_hi-1)/2-1:+.2f}): gp_eq={ft['gp_eq']:.3e} (ana {gp_eq_ana:.3e}), "
              f"f_free_rad={ft['f_free_rad']:.4f}, n_free/n_trap(0.5)={r50:.3f}, (1/sqrt2)={r71:.3f}")
    assert f_rads[2.0] > 0.10 and f_rads[3.0] < 0.002
    print("  [PASS] Suite 3")


def suite_4_benchmarks(solver):
    print("\n" + "=" * 84)
    print("SUITE 4: ASTROPHYSICAL BENCHMARKS (2D PITCH-ANGLE COOLING & 1D ANNIHILATION)")
    print("=" * 84)
    E_eV = solver.eps * m_e_c2 / eV_to_erg
    beta0 = 0.1

    # --- M87* (arXiv:2602.23435 Table 1) ---
    M_bh = 10**9.8 * M_sun; R_g = G_N * M_bh / c**2; r_sh = 10.0 * R_g
    H_sh = beta0 * r_sh; S_a = 0.5 * r_sh**2; V_sh = S_a * H_sh
    R_eff = (3.0 * V_sh / (4.0 * np.pi))**(1.0 / 3.0)
    B = 100.0; U_B = B**2 / (8.0 * np.pi)
    L_rec = 0.5 * c * beta0 * (2.0 * U_B) * (2.0 * S_a); L_p = 0.5 * L_rec
    sig_p = 10**7.5; gp_br = sig_p / 3.0
    gp_rad = np.sqrt(6.0 * np.pi * e_cgs * beta0 / (sigma_T * B)) * mu_pe
    ge_rad = gp_rad / mu_pe
    u_ext = 1e42 / (4.0 * np.pi * R_eff**2 * c)
    n_ext_m87 = make_graybody(solver.eps, u_ext, 1e-2)
    Q_p_m87 = make_broken_pl_Qp(solver.gp, L_p, V_sh, gp_br, gp_rad, s_post=2.0)
    raw_e = np.where(solver.ge <= ge_rad, solver.ge**(-1.0), 0.0)
    Q_e_prim = raw_e * ((0.5 * L_rec / V_sh) / (np.sum(raw_e * solver.ge * solver.dge) * m_e_c2))
    n_prim = 2.0 * U_B / (10**6.5 * m_e_c2)
    w_prim = n_prim * m_e_c2 + (2.0 * U_B / sig_p)

    m87_Lnu = {}
    for tag, Qep, ft in [
        ("M87* fixed-Qp p-only", None, None),
        ("M87* fixed-Qp p+prim", Q_e_prim, None),
        ("M87* free+trap s=2.0", None, {'beta_in': beta0, 'L_sheet': r_sh, 'L_p': L_p, 'V_layer': V_sh, 'gp_br': gp_br, 'p_high': 2.0}),
        ("M87* free+trap s=2.5", None, {'beta_in': beta0, 'L_sheet': r_sh, 'L_p': L_p, 'V_layer': V_sh, 'gp_br': gp_br, 'p_high': 2.5}),
    ]:
        res = solver.solve_cascade(B, R_eff, n_ext_m87, Q_p=Q_p_m87 if ft is None else None, free_trapped_cfg=ft, Q_e_prim=Qep)
        up = solver.compute_upstream_loading(res, B, r_sh, H_sh, beta0, n_ext_m87, r_sh / c, n_eps_rad_up=n_ext_m87)
        L_in = L_p + (0.0 if Qep is None else 0.5 * L_rec)
        n_pe = res['ft_res']['n_trap'] if ft is not None else res['n_p']
        t_e = R_eff / c
        E_out = V_sh * ((np.sum(n_pe * solver.gp * solver.dgp) / t_e + res['dot_n_p_cold'] * solver.gp[0]) * m_p_c2
                        + (np.sum(res['n_eps_int'] * solver.eps * solver.deps) / t_e + np.sum(res['Q_nu'] * solver.eps * solver.deps)
                           + np.sum(res['n_e_rel'] * solver.ge * solver.dge) / t_e + res['dot_n_cold'] * solver.ge[0]) * m_e_c2)
        E_cons = E_out / L_in
        assert abs(E_cons - 1.0) < 0.01
        L_nu = float(V_sh * np.sum(res['Q_nu'] * solver.eps * solver.deps) * m_e_c2)
        L_nu_100 = float(V_sh * np.sum(res['Q_nu'][E_eV >= 1e17] * solver.eps[E_eV >= 1e17] * solver.deps[E_eV >= 1e17]) * m_e_c2)
        E_pk_PeV = float(E_eV[np.argmax(res['Q_nu'] * solver.eps**2)] / 1e15)
        n_1z = res['n_cold'] + float(np.sum(res['n_e_rel'] * solver.dge))
        n_up = n_prim + up['n_up_I_ball'] + up['n_up_II_dir'] + up['n_up_II_cas']
        w_up_iso = w_prim + up['w_up_I_iso'] + up['w_up_II_dir_iso'] + up['w_up_II_cas_iso'] + up['w_up_III_p']
        w_up_par = w_prim + up['w_up_I_par'] + up['w_up_II_dir_par'] + up['w_up_II_cas_par'] + up['w_up_III_p']
        dP_up = up['dP_up_I'] + up['dP_up_II_dir'] + up['dP_up_II_cas']
        sig_e_1z = 2.0 * U_B / ((n_prim + n_1z) * m_e_c2)
        sig_e_up = 2.0 * U_B / (n_up * m_e_c2)
        sig_h_iso = 2.0 * U_B / w_up_iso
        sig_h_eff = (2.0 * U_B - dP_up) / w_up_par
        assert sig_h_eff > 100.0
        assert up['w_up_III_p'] > up['w_up_I_par']  # slab-trapped neutrons beat cascade pairs even with pitch-angle residual!
        m87_Lnu[tag] = (L_nu, L_nu_100)
        extra = f", gp_eq={res['ft_res']['gp_eq']:.2e}, f_free={res['ft_res']['f_free_rad']:.3f}" if ft else ""
        print(f"  [{tag}] E_cons={E_cons:.5f}, 1z sig_e'={sig_e_1z:.2e} ({n_1z/n_prim:.1f}x prim)")
        print(f"    Upstr (2D PA): <g_arr>={up['mean_g_I']:.2f}, w_I_par/2U_B={up['w_up_I_par']/(2*U_B):.2e}, "
              f"w_III/2U_B={up['w_up_III_p']/(2*U_B):.2e}, sig_e,up={sig_e_up:.2e}, sig_h_eff={sig_h_eff:.1f} (iso {sig_h_iso:.1f})")
        print(f"    L_nu={L_nu:.2e} erg/s (>100PeV: {100*L_nu_100/L_nu:.1f}%, E_pk={E_pk_PeV:.0f} PeV){extra}")
    assert m87_Lnu["M87* free+trap s=2.0"][0] / m87_Lnu["M87* fixed-Qp p-only"][0] > 3.5
    assert m87_Lnu["M87* free+trap s=2.0"][1] / m87_Lnu["M87* fixed-Qp p-only"][1] > 4.5

    # --- NGC 1068 (2310.18254, 2410.12638) & Luminous AGN (2410.12638) ---
    for label, M_7, L_rg, L_X, sig_p_n, s_n, eta_p_n in [
        ("NGC 1068 (Fiorillo+24 s=3, sig_p=1e5)", 0.67, 5.0, 5.0e43, 1e5, 3.0, 0.1),
        ("NGC 1068 (Karavola+25 s=2, sig_p=1e5)", 0.67, 5.0, 3.6e43, 1e5, 2.0, 1.0 / 3.0),
        ("Luminous AGN (lam_X=0.2, s=2, sig_p=1e6)", 1.0, 3.0, 2.6e44, 1e6, 2.0, 1.0 / 3.0),
    ]:
        M_bh = M_7 * 1e7 * M_sun; R_g = G_N * M_bh / c**2
        L_sh = L_rg * R_g; H_sh = beta0 * L_sh; V_sh = L_sh**2 * H_sh
        R_sp = (3.0 * V_sh / (4.0 * np.pi))**(1.0 / 3.0)
        B_n = np.sqrt(2.0 * np.pi * L_X / (0.5 * beta0 * c * L_sh**2))
        U_B_n = B_n**2 / (8.0 * np.pi); ell_B_n = sigma_T * U_B_n * L_sh / m_e_c2
        L_p_n = (eta_p_n / 0.5) * L_X
        u_X = 3.0 * L_X / (4.0 * np.pi * R_sp**2 * c)
        n_eps_X = make_powerlaw(solver.eps, u_X, 100.0, 1e5, alpha=2.0)
        u_X_up = L_X / (4.0 * np.pi * L_sh**2 * c)
        n_eps_X_up = make_powerlaw(solver.eps, u_X_up, 100.0, 1e5, alpha=2.0)
        ft_cfg = {'beta_in': beta0, 'L_sheet': L_sh, 'L_p': L_p_n, 'V_layer': V_sh, 'gp_br': sig_p_n, 'p_high': s_n}
        rn = solver.solve_cascade(B_n, R_sp, n_eps_X, free_trapped_cfg=ft_cfg)
        up_n = solver.compute_upstream_loading(rn, B_n, L_sh, H_sh, beta0, n_eps_X, L_sh / c, n_eps_rad_up=n_eps_X_up)
        t_e = R_sp / c; n_pe = rn['ft_res']['n_trap']
        E_out = V_sh * ((np.sum(n_pe * solver.gp * solver.dgp) / t_e + rn['dot_n_p_cold'] * solver.gp[0]) * m_p_c2
                        + (np.sum(rn['n_eps_int'] * solver.eps * solver.deps) / t_e + np.sum(rn['Q_nu'] * solver.eps * solver.deps)
                           + np.sum(rn['n_e_rel'] * solver.ge * solver.dge) / t_e + rn['dot_n_cold'] * solver.ge[0]) * m_e_c2)
        E_cons = E_out / L_p_n
        assert 0.90 < E_cons < 1.02
        n_1z = rn['n_cold'] + float(np.sum(rn['n_e_rel'] * solver.dge))
        tau_T_1z = sigma_T * n_1z * R_sp
        n_up = up_n['n_up_I_ball'] + up_n['n_up_II_dir'] + up_n['n_up_II_cas']
        w_up_par = up_n['w_up_I_par'] + up_n['w_up_II_dir_par'] + up_n['w_up_II_cas_par'] + up_n['w_up_III_p'] + (2.0 * U_B_n / sig_p_n)
        dP_up = up_n['dP_up_I'] + up_n['dP_up_II_dir'] + up_n['dP_up_II_cas']
        sig_e_up = 2.0 * U_B_n / (max(n_up, 1e-30) * m_e_c2)
        sig_h_eff = (2.0 * U_B_n - dP_up) / w_up_par
        sig_h_pair = (2.0 * U_B_n - up_n['dP_up_I']) / (up_n['w_up_I_par'] + 2.0 * U_B_n / sig_p_n)
        sig_e_floor_cold = np.sqrt(3.0 / (8.0 * eta_p_n) * ell_B_n)
        sig_e_floor_1D = np.sqrt(ETA_ANN_1D_INF) * sig_e_floor_cold
        sig_h_floor_1D_par = sig_e_floor_1D / (3.0 * np.pi / 4.0)
        L_nu = float(V_sh * np.sum(rn['Q_nu'] * solver.eps * solver.deps) * m_e_c2)
        L_nu_PeV = float(V_sh * np.sum(rn['Q_nu'][E_eV >= 1e15] * solver.eps[E_eV >= 1e15] * solver.deps[E_eV >= 1e15]) * m_e_c2)
        E_pk_TeV = float(E_eV[np.argmax(rn['Q_nu'] * solver.eps**2)] / 1e12)
        print(f"  [{label}] B={B_n:.2e} G, ell_B={ell_B_n:.0f}, E_cons={E_cons:.4f}, 1z tau_T={tau_T_1z:.2f}")
        print(f"    Upstr (2D PA+IC): <g_arr>={up_n['mean_g_I']:.3f}, f_ann={up_n['f_ann']:.3f}, sig_e,up={sig_e_up:.1f} "
              f"(>= 1D floor {sig_e_floor_1D:.1f}), sig_h,pair={sig_h_pair:.1f} (>= 1D par floor {sig_h_floor_1D_par:.1f}), sig_h,tot={sig_h_eff:.1f}")
        print(f"    L_nu={L_nu:.2e} erg/s (E_pk={E_pk_TeV:.1f} TeV, >1PeV={100*L_nu_PeV/L_nu:.2f}%, gp_eq={rn['ft_res']['gp_eq']:.2e}, f_free={rn['ft_res']['f_free_rad']:.3f})")
        assert sig_e_up > sig_e_floor_1D and sig_h_eff > 60.0 and sig_h_pair > sig_h_floor_1D_par
        assert L_nu_PeV / L_nu < 0.02

        # Sensitivity check on NGC 1068 Karavola+25 s=2 with U_rad,up = 0 (pure synchrotron, no IC damping of v_par)
        if "Karavola+25" in label:
            up_noic = solver.compute_upstream_loading(rn, B_n, L_sh, H_sh, beta0, n_eps_X, L_sh / c, n_eps_rad_up=np.zeros_like(solver.eps))
            sh_p_noic = (2.0 * U_B_n - up_noic['dP_up_I']) / (up_noic['w_up_I_par'] + 2.0 * U_B_n / sig_p_n)
            sh_t_noic = (2.0 * U_B_n - (up_noic['dP_up_I'] + up_noic['dP_up_II_dir'] + up_noic['dP_up_II_cas'])) / (
                up_noic['w_up_I_par'] + up_noic['w_up_II_dir_par'] + up_noic['w_up_II_cas_par'] + up_noic['w_up_III_p'] + 2.0 * U_B_n / sig_p_n)
            print(f"    [Sensitivity U_rad,up=0 pure syn]: <g_arr>={up_noic['mean_g_I']:.3f}, sig_h,pair={sh_p_noic:.1f}, sig_h,tot={sh_t_noic:.1f}")
            assert sh_p_noic > sig_h_floor_1D_par and sh_t_noic > 50.0
    print("  [PASS] Suite 4")


def suite_5_coupled_feedback_and_baryon_window(solver):
    print("\n" + "=" * 84)
    print("SUITE 5: SELF-CONSISTENT FIXED POINTS (MODE A vs MODE B) & BARYON WINDOW")
    print("=" * 84)
    beta0 = 0.1

    def eval_B_map(sig_e_in, sig_h_in, B, L_sh, S_a, n_ext, n_rad_up, n_p0, n_e0, eta_b, p_inf, inc_e=False, tol=6e-4):
        U_B = B**2 / (8.0 * np.pi); w_prim = n_p0 * m_p_c2 + n_e0 * m_e_c2
        sig_p = 2.0 * U_B / (n_p0 * m_p_c2)
        bi = float(beta_in_of_sigma_h(sig_h_in)); ph = float(p_slope_of_sigma_h(sig_h_in, p_inf=p_inf, c_p=1.2))
        H_sh = bi * L_sh; V_sh = S_a * H_sh; R_eff = (3.0 * V_sh / (4.0 * np.pi))**(1.0 / 3.0)
        L_rec = 0.5 * c * bi * (2.0 * U_B) * (2.0 * S_a)
        ge_rad = np.sqrt(6.0 * np.pi * e_cgs * bi / (sigma_T * B))
        n_e_c = 2.0 * U_B / (sig_e_in * m_e_c2); r_c = n_p0 / max(n_e_c, 1e-30)
        se_star = 2.0 * U_B / ((n_e_c + n_p0) * m_e_c2)
        eta_p = float(eta_p_bridged(r_c, se_star, ge_rad, eta_p_H25=eta_b, A_dim=4.0))
        gp_br = max(2.5, min(sig_p / 3.0, (eta_p / eta_b) * sig_p / 3.0))
        Q_ep = None
        if inc_e:
            ge_br_e = max(2.0, min(ge_rad, sig_e_in))
            raw_e = np.where(solver.ge <= ge_br_e, (solver.ge / ge_br_e)**(-1.0),
                             np.where(solver.ge <= ge_rad, (solver.ge / ge_br_e)**(-2.0), 0.0))
            if np.sum(raw_e) > 0:
                Q_ep = raw_e * (((1.0 - eta_p) * L_rec / V_sh) / (np.sum(raw_e * solver.ge * solver.dge) * m_e_c2))
        ft_cfg = {'beta_in': bi, 'L_sheet': L_sh, 'L_p': eta_p * L_rec, 'V_layer': V_sh, 'gp_br': gp_br, 'p_high': ph}
        res = solver.solve_cascade(B, R_eff, n_ext, free_trapped_cfg=ft_cfg, Q_e_prim=Q_ep, tol=tol)
        up = solver.compute_upstream_loading(res, B, L_sh, H_sh, bi, n_ext, L_sh / c, n_eps_rad_up=n_rad_up, n_y=70, n_mu0=10)
        n_e_out = n_e0 + up['n_up_I_ball'] + up['n_up_II_dir'] + up['n_up_II_cas']
        w_out = w_prim + up['w_up_I_par'] + up['w_up_II_dir_par'] + up['w_up_II_cas_par'] + up['w_up_III_p']
        dP_out = up['dP_up_I'] + up['dP_up_II_dir'] + up['dP_up_II_cas']
        L_nu = float(V_sh * np.sum(res['Q_nu'] * solver.eps * solver.deps) * m_e_c2)
        return 2.0 * U_B / (n_e_out * m_e_c2), (2.0 * U_B - dP_out) / w_out, eta_p, L_nu

    # M87* Mode B fixed points
    M_m = 10**9.8 * M_sun; Rg_m = G_N * M_m / c**2; r_m = 10.0 * Rg_m; S_m = 0.5 * r_m**2
    R_m0 = (3.0 * S_m * 0.1 * r_m / (4.0 * np.pi))**(1.0 / 3.0); B_m = 100.0; U_Bm = B_m**2 / (8.0 * np.pi)
    u_ext_m = 1e42 / (4.0 * np.pi * R_m0**2 * c); n_ext_m = make_graybody(solver.eps, u_ext_m, 1e-2)
    n_p0_m = 2.0 * U_Bm / (10**7.5 * m_p_c2); n_e0_m = 2.0 * U_Bm / (10**6.5 * m_e_c2)
    sig_e0_m = 10**6.5
    for lbl, inc_e in [("M87* p-only Mode B", False), ("M87* p+prim Mode B", True)]:
        lse = optimize.brentq(lambda x: np.log(eval_B_map(np.exp(x), 5e3, B_m, r_m, S_m, n_ext_m, n_ext_m, n_p0_m, n_e0_m, 0.5, 2.0, inc_e)[0]) - x,
                              np.log(10.0), np.log(sig_e0_m), xtol=2e-3)
        se_s = np.exp(lse)
        _, sh_s, ep_s, Lnu_s = eval_B_map(se_s, 5e3, B_m, r_m, S_m, n_ext_m, n_ext_m, n_p0_m, n_e0_m, 0.5, 2.0, inc_e, tol=2e-4)
        print(f"  [{lbl}] sig_e*={se_s:.2e}, sig_h_eff*={sh_s:.0f}, eta_p*={ep_s:.3e}, L_nu*={Lnu_s:.2e} erg/s")
        if inc_e:
            assert se_s < 1e4 and ep_s < 1e-5

    # NGC 1068 baryon-loading window (sig_p scan)
    M_n = 0.67e7 * M_sun; Rg_n = G_N * M_n / c**2; L_n = 5.0 * Rg_n; S_n = L_n**2
    R_n0 = (3.0 * S_n * 0.1 * L_n / (4.0 * np.pi))**(1.0 / 3.0)
    L_X = 3.6e43; B_n = np.sqrt(2.0 * np.pi * L_X / (0.5 * beta0 * c * L_n**2)); U_Bn = B_n**2 / (8.0 * np.pi)
    u_X = 3.0 * L_X / (4.0 * np.pi * R_n0**2 * c); n_ext_n = make_powerlaw(solver.eps, u_X, 100.0, 1e5, alpha=2.0)
    u_X_up = L_X / (4.0 * np.pi * L_n**2 * c); n_rad_up_n = make_powerlaw(solver.eps, u_X_up, 100.0, 1e5, alpha=2.0)

    Lnu_B_scan = {}; Lnu_A_scan = {}
    for sig_p in [10.0, 30.0, 100.0, 1000.0, 1e4, 1e5]:
        n_p0 = 2.0 * U_Bn / (sig_p * m_p_c2); sig_e0 = 2.0 * U_Bn / (n_p0 * m_e_c2)
        gp_br_A = max(2.5, sig_p / 3.0); sh_A = min(sig_p, 150.0)
        for _ in range(3):
            bi = float(beta_in_of_sigma_h(sh_A)); ph = float(p_slope_of_sigma_h(sh_A, p_inf=2.0, c_p=1.2))
            H_c = bi * L_n; V_c = S_n * H_c; R_c = (3.0 * V_c / (4.0 * np.pi))**(1.0 / 3.0)
            L_p_c = (1.0 / 3.0) * 0.5 * c * bi * (2.0 * U_Bn) * (2.0 * S_n)
            rA = solver.solve_cascade(B_n, R_c, n_ext_n, free_trapped_cfg={'beta_in': bi, 'L_sheet': L_n, 'L_p': L_p_c, 'V_layer': V_c, 'gp_br': gp_br_A, 'p_high': ph})
            uA = solver.compute_upstream_loading(rA, B_n, L_n, H_c, bi, n_ext_n, L_n / c, n_eps_rad_up=n_rad_up_n, n_y=70, n_mu0=10)
            dP_A = uA['dP_up_I'] + uA['dP_up_II_dir'] + uA['dP_up_II_cas']
            sh_A = (2.0 * U_Bn - dP_A) / (n_p0 * (m_p_c2 + m_e_c2) + uA['w_up_I_par'] + uA['w_up_II_dir_par'] + uA['w_up_II_cas_par'] + uA['w_up_III_p'])
        se_A = 2.0 * U_Bn / ((n_p0 + uA['n_up_I_ball'] + uA['n_up_II_dir'] + uA['n_up_II_cas']) * m_e_c2)
        Lnu_A = float(V_c * np.sum(rA['Q_nu'] * solver.eps * solver.deps) * m_e_c2)

        lse_b = optimize.brentq(lambda x: np.log(eval_B_map(np.exp(x), min(sig_p, 150.0), B_n, L_n, S_n, n_ext_n, n_rad_up_n, n_p0, n_p0, 1.0/3.0, 2.0)[0]) - x,
                                np.log(10.0), np.log(sig_e0), xtol=2e-3)
        se_B = np.exp(lse_b)
        _, sh_B, ep_B, Lnu_B = eval_B_map(se_B, min(sig_p, 150.0), B_n, L_n, S_n, n_ext_n, n_rad_up_n, n_p0, n_p0, 1.0/3.0, 2.0, tol=2e-4)
        Lnu_A_scan[sig_p] = Lnu_A; Lnu_B_scan[sig_p] = Lnu_B
        print(f"  NGC1068 sig_p={sig_p:6.0f}: [A] sh*={sh_A:5.1f}, se*={se_A:6.1f}, L_nu={Lnu_A:.2e} | "
              f"[B] se*={se_B:7.1f}, eta_p*={ep_B:.3e}, L_nu={Lnu_B:.2e} (B/A={Lnu_B/Lnu_A:.3f})")
    assert Lnu_B_scan[30.0] > Lnu_B_scan[10.0] and Lnu_B_scan[30.0] > Lnu_B_scan[1000.0]
    assert Lnu_B_scan[1e5] / Lnu_A_scan[1e5] < 0.05
    print("  [PASS] Suite 5")


def suite_6_theorem_5_repaired_and_pde(solver):
    print("\n" + "=" * 84)
    print("SUITE 6: REPAIRED THEOREM 5 (EXACT DERIVATIVE KERNEL, ANNIHILATION LEMMA & COUNTEREX)")
    print("=" * 84)
    M_n = 0.67e7 * M_sun; Rg_n = G_N * M_n / c**2; beta0 = 0.1
    L_sh = 5.0 * Rg_n; H_sh = beta0 * L_sh; S_n = L_sh**2; V_n = S_n * H_sh
    R_sp = (3.0 * V_n / (4.0 * np.pi))**(1.0 / 3.0)
    L_X = 3.6e43; B_n = np.sqrt(2.0 * np.pi * L_X / (0.5 * beta0 * c * L_sh**2))
    U_B = B_n**2 / (8.0 * np.pi); u_X = 3.0 * L_X / (4.0 * np.pi * R_sp**2 * c)
    n_ext = make_powerlaw(solver.eps, u_X, 100.0, 1e5, alpha=2.0)
    sig_p = 1e5; n_p0 = 2.0 * U_B / (sig_p * m_p_c2); n_e0 = n_p0; sig_e0 = 2.0 * U_B / (n_e0 * m_e_c2)
    ge_rad = np.sqrt(6.0 * np.pi * e_cgs * beta0 / (sigma_T * B_n))
    L_rec = 0.5 * c * beta0 * (2.0 * U_B) * (2.0 * S_n)

    Ny = 120; y_pde = np.linspace(0.0, L_sh, Ny); dy_pde = y_pde[1] - y_pde[0]
    y_cap = beta0 * L_sh; R_slab = 0.5 * L_sh
    g_geom = 1.0 - y_pde / np.sqrt(y_pde**2 + R_slab**2)
    int_g = y_pde - np.sqrt(y_pde**2 + R_slab**2) + R_slab
    P_cap = np.where(y_pde <= y_cap, 1.0 - 0.5 * y_pde / y_cap, 0.5 * y_cap / np.maximum(y_pde, 1e-30))
    mu_n, mu_w = np.polynomial.legendre.leggauss(14); mu = 0.5 * (mu_n + 1.0); w_mu = 0.5 * mu_w
    kappa_ext = solver.sigma_gg_mat @ (n_ext * solver.deps); m_hi = solver.eps > 2.04
    v_in = beta0 * c; a_ann = ETA_ANN_1D_INF * (3.0 / 16.0) * sigma_T * c

    def eval_q_ss(se, tol=2e-4):
        n_e_c = 2.0 * U_B / (se * m_e_c2)
        eta_p = float(eta_p_bridged(n_p0 / n_e_c, 2.0 * U_B / ((n_e_c + n_p0) * m_e_c2), ge_rad, eta_p_H25=1.0 / 3.0, A_dim=4.0))
        gp_br = max(2.5, min(sig_p / 3.0, (eta_p / (1.0 / 3.0)) * sig_p / 3.0))
        res = solver.solve_cascade(B_n, R_sp, n_ext, free_trapped_cfg={'beta_in': beta0, 'L_sheet': L_sh, 'L_p': eta_p * L_rec, 'V_layer': V_n, 'gp_br': gp_br, 'p_high': 2.0}, tol=tol)
        Lnu = float(V_n * np.sum(res['Q_nu'] * solver.eps * solver.deps) * m_e_c2)
        kappa_in = res['kappa_gg']; tau_in = kappa_in * H_sh
        x_t = tau_in[:, None] / mu[None, :]
        P_esc = np.where(x_t > 1e-6, -np.expm1(-np.minimum(x_t, 500.0)) / np.maximum(x_t, 1e-30), 1.0 - 0.5 * x_t)
        n_esc0 = np.minimum(2.0 * (0.5 * H_sh * res['Q_gam_tot'] * (P_esc @ w_mu)) / c, res['n_eps_int'])
        k_esc0 = solver.sigma_gg_mat @ (n_esc0 * solver.deps)
        tau_up_v = kappa_ext[:, None] * y_pde[None, :] + k_esc0[:, None] * int_g[None, :]
        k_up = kappa_ext[:, None] + k_esc0[:, None] * g_geom[None, :]
        exp_t = np.exp(-np.minimum(tau_up_v[m_hi, :, None] / mu[None, None, :], 500.0))
        dP = k_up[m_hi, :] * np.einsum('im,iym,m->iy', P_esc[m_hi, :], exp_t, w_mu / mu)
        f_hi = np.where(kappa_in > 0, (solver.M_lo @ (res['n_eps_tot'] * solver.deps)) / np.maximum(kappa_in, 1e-100), 1.0)
        F0 = 0.5 * H_sh * res['Q_gam_tot'][m_hi] * f_hi[m_hi]
        q_y = 2.0 * np.sum((F0 * solver.deps[m_hi])[:, None] * dP, axis=0) * P_cap
        n_y = np.zeros(Ny); nc = 0.0
        for k in range(Ny - 1, -1, -1):
            rhs = v_in * nc + q_y[k] * dy_pde
            nc = (-v_in + np.sqrt(v_in**2 + 4.0 * a_ann * dy_pde * rhs)) / (2.0 * a_ann * dy_pde)
            n_y[k] = nc
        se_out = 2.0 * U_B / ((n_e0 + n_y[0]) * m_e_c2)
        return q_y, n_y, se_out, Lnu

    # Build lookup table for PDE + compute exact linearized derivative kernel at fixed point!
    lse_tab = np.linspace(np.log(1e2), np.log(sig_e0), 16)
    q_tab = np.zeros((len(lse_tab), Ny)); Lnu_tab = np.zeros(len(lse_tab)); se_out_tab = np.zeros(len(lse_tab))
    for i, lse in enumerate(lse_tab):
        qy, _, seo, Lnu = eval_q_ss(np.exp(lse), tol=3e-4)
        q_tab[i] = qy; se_out_tab[i] = seo; Lnu_tab[i] = Lnu

    # Tight bracket from lookup table -> exact fixed point in ~4 brentq evaluations
    lse_guess = optimize.brentq(lambda x: np.interp(x, lse_tab, np.log(se_out_tab)) - x, lse_tab[0], lse_tab[-1])
    lse_star = optimize.brentq(lambda x: np.log(eval_q_ss(np.exp(x), tol=1e-4)[2]) - x, lse_guess - 0.5, lse_guess + 0.5, xtol=5e-4)
    se_star = np.exp(lse_star)
    q_star, n_star, _, _ = eval_q_ss(se_star, tol=5e-5)
    dl = 0.04
    qp, _, sep, _ = eval_q_ss(se_star * np.exp(dl), tol=5e-5)
    qm, _, sem, _ = eval_q_ss(se_star * np.exp(-dl), tol=5e-5)
    dq_dlse = (qp - qm) / (2.0 * dl)
    Psi_prime = (np.log(sep) - np.log(sem)) / (2.0 * dl)
    assert Psi_prime < -2.262  # Unstable in discrete map (-1) and single-delay DDE (-2.262)!

    # Annihilation Convexity Lemma: A(y) = exp(-(2 a_ann / v_in) int_0^y n*(y') dy')
    int_n = np.cumsum(0.5 * (np.concatenate([[0.0], n_star[:-1]]) + n_star) * dy_pde); int_n[0] = 0.0
    A_y = np.exp(-(2.0 * a_ann / v_in) * int_n)
    assert np.all(A_y > 0) and np.all(np.diff(A_y) < 0) and np.all(np.diff(A_y, 2) > 0)

    # Exact linearized kernel K_lin(y) = (dq_cap/d(ln sigma_e)) * A(y) / integral
    raw_K = dq_dlse * A_y
    n_eff_star = n_e0 + n_star[0]
    G_lin = float(np.trapezoid(raw_K, y_pde) / (v_in * n_eff_star))
    K_lin = raw_K / np.trapezoid(raw_K, y_pde)
    K_old = q_star / np.trapezoid(q_star, y_pde)
    rel_diff_K = float(np.max(np.abs(K_lin - K_old)) / np.max(K_lin))

    # Empirical check on NGC 1068 true derivative kernel K_lin(y): positivity, monotonicity, convexity, Nyquist
    assert np.all(K_lin > 0) and np.all(np.diff(K_lin) < 0) and np.all(np.diff(K_lin, 2) > 0)
    t_grid = y_pde / v_in; t_cross = L_sh / c
    omegas = np.geomspace(0.05, 50.0, 250) / t_cross
    K_hat = np.array([np.trapezoid(K_lin * np.exp(-1j * w * t_grid), t_grid) for w in omegas])
    min_Re = float(np.min(np.real(K_hat))); max_Im = float(np.max(np.imag(K_hat)))
    assert min_Re > -1e-3 and max_Im < 1e-3
    print(f"  NGC 1068 fixed point: sig_e*={se_star:.2e}, Psi'(sig_e*)={Psi_prime:+.3f}, -G_lin={-G_lin:+.3f}")
    print(f"  Annihilation Lemma verified: A(L)={A_y[-1]:.4f}, A'<0, A''>0 everywhere")
    print(f"  True K_lin ~ (dq/dse)*A vs old q_cap: max rel diff = {100*rel_diff_K:.1f}%; NGC1068 K_lin > 0, K'<0, K''>0")
    print(f"  True K_lin Nyquist check: min Re[K_lin_hat(iw)]={min_Re:+.5f}, max Im[K_lin_hat(iw)]={max_Im:+.5f}")

    # Direct 1D nonlinear PDE integration on NGC 1068 (physical + dead zone)
    def run_pde(q_table, tau_r=0.0):
        dt = dy_pde / v_in; n_steps = int(70.0 * t_cross / dt)
        n_y = np.zeros(Ny); n_in_eff = n_e0
        hist_se = []; hist_Lnu = []; hist_t = []
        for step in range(n_steps):
            n_b = n_e0 + n_y[0]
            n_in_eff = (n_in_eff + (dt / tau_r) * (n_b - n_in_eff)) if tau_r > 0 else n_b
            se_c = 2.0 * U_B / (max(n_in_eff, 1e-30) * m_e_c2)
            lse_c = np.clip(np.log(se_c), lse_tab[0], lse_tab[-1])
            ih = min(max(int(np.searchsorted(lse_tab, lse_c)), 1), len(lse_tab) - 1); il = ih - 1
            wh = (lse_c - lse_tab[il]) / (lse_tab[ih] - lse_tab[il])
            q_now = (1.0 - wh) * q_table[il] + wh * q_table[ih]
            Lnu_now = np.exp((1.0 - wh) * np.log(max(Lnu_tab[il], 1e-30)) + wh * np.log(max(Lnu_tab[ih], 1e-30)))
            n_shift = np.empty_like(n_y); n_shift[:-1] = n_y[1:]; n_shift[-1] = 0.0
            rhs = n_shift + q_now * dt
            n_y = (-1.0 + np.sqrt(1.0 + 4.0 * a_ann * dt * rhs)) / (2.0 * a_ann * dt)
            if step % 2 == 0:
                hist_t.append(step * dt / t_cross); hist_se.append(se_c); hist_Lnu.append(Lnu_now)
        ht = np.array(hist_t); hse = np.array(hist_se); hL = np.array(hist_Lnu)
        late = ht > 40.0
        return float(np.min(hse[late])), float(np.max(hse[late])), float(np.mean(hL[late]))

    se_lo0, se_hi0, _ = run_pde(q_tab, tau_r=0.0)
    se_lo1, se_hi1, _ = run_pde(q_tab, tau_r=R_sp / c)
    assert se_hi0 / se_lo0 < 1.02 and se_hi1 / se_lo1 < 1.02
    print(f"  1D PDE [NGC 1068, tau_layer=0]:      sig_e in [{se_lo0:.2e}, {se_hi0:.2e}] (ratio {se_hi0/se_lo0:.3f}) -> STABLE")
    print(f"  1D PDE [NGC 1068, tau_layer=R_sp/c]: sig_e in [{se_lo1:.2e}, {se_hi1:.2e}] (ratio {se_hi1/se_lo1:.3f}) -> STABLE")

    k_shift = int(round(2.0 * y_cap / dy_pde))
    q_dead = np.zeros_like(q_tab); q_dead[:, k_shift:] = q_tab[:, :Ny - k_shift]
    q_dead *= (np.sum(q_tab, axis=1) / np.maximum(np.sum(q_dead, axis=1), 1e-100))[:, None]
    se_lod, se_hid, Ld = run_pde(q_dead, tau_r=R_sp / c)
    assert se_hid / se_lod > 10.0
    print(f"  1D PDE [dead-zone y_min=2.0 y_cap]:  sig_e in [{se_lod:.2e}, {se_hid:.2e}] (ratio {se_hid/se_lod:.1f}x, <L_nu>={Ld:.2e}) -> HOPF LIMIT CYCLE")

    # Explicit Opacity-Shift Counterexample to Theorem 5 when kappa depends on sigma_e:
    # q_cap(y; se) = Phi(se) * kap(se) * exp(-kap(se)*y) is completely monotone for EVERY se > 0,
    # yet K_lin(t) = (2t - 1) exp(-t) fails positivity/monotonicity/convexity -> Hopf at G_c = 2 (tau_layer=0)!
    def run_opacity_counterex(G, Ny_c=300, y_max=15.0, T_max=80.0):
        yc = np.linspace(0.0, y_max, Ny_c); dyc = yc[1] - yc[0]; dtc = dyc
        ny = np.exp(-yc) * 1.02; hist = []
        for step in range(int(T_max / dtc)):
            se = 1.0 / max(ny[0], 1e-12)
            x = np.tanh(np.log(se))
            Phi = np.exp(G * x); kap = np.exp(-2.0 * G * x)
            qy = Phi * kap * np.exp(-kap * yc)
            n_new = np.empty_like(ny)
            n_new[:-1] = ny[1:] + 0.5 * dtc * (qy[:-1] + qy[1:])
            n_new[-1] = 0.0; ny = n_new
            if step * dtc > 40.0: hist.append(se)
        h = np.array(hist)
        return float(np.min(h)), float(np.max(h)), float(np.max(h) / np.min(h))

    lo_s, hi_s, r_s = run_opacity_counterex(1.5)
    lo_u, hi_u, r_u = run_opacity_counterex(2.8)
    assert r_s < 1.005 and r_u > 1.4
    print(f"  Opacity-shift counterex [q_cap=Phi*kap*exp(-kap*y), tau_layer=0, exact G_c=2.0]:")
    print(f"    G=1.5 (<2): sig_e in [{lo_s:.4f}, {hi_s:.4f}] (ratio {r_s:.3f}) -> STABLE")
    print(f"    G=2.8 (>2): sig_e in [{lo_u:.4f}, {hi_u:.4f}] (ratio {r_u:.3f}) -> HOPF LIMIT CYCLE despite monotone-convex q_cap!")
    print("  [PASS] Suite 6")


def main():
    t0 = time.time()
    print("PC-007133 VERIFICATION SUITE (REVISED FOR ISSUE #15095)")
    for fn, args in [
        (suite_1_kernels, ()),
        (suite_2_theorems_1_2_3, ()),
        (suite_3_theorem_4, ()),
    ]:
        ts = time.time(); fn(*args); print(f"  [elapsed: {time.time()-ts:.1f}s]")
    solver = HadronicReconnectionSolver(N_eps=200, N_ge=140, N_gp=110)
    for fn in [suite_4_benchmarks, suite_5_coupled_feedback_and_baryon_window, suite_6_theorem_5_repaired_and_pde]:
        ts = time.time(); fn(solver); print(f"  [elapsed: {time.time()-ts:.1f}s]")
    dt = time.time() - t0
    print("\n" + "=" * 84)
    print(f"ALL 6 VERIFICATION SUITES PASSED IN {dt:.2f} s")
    print("=" * 84)


if __name__ == "__main__":
    main()
