#!/usr/bin/env python3
"""
Verification script for PC-001778 (PC-1778, Revision Round 2):
"Origin of the PAMELA and AMS-02 cosmic-ray positron excess"

Uses only Python stdlib, numpy, and scipy; requires no network access.
Reproduces every quantitative result in SOLUTION.md, README.md, and CHANGES.md and
asserts all analytical identities, numerical convergence tests, strong LP duality gaps,
channel- and mass-dependent decaying-DM limits digitized from Blanco & Hooper (1811.05988,
Figs. 11 & 12) and Cohen et al. (1612.05638), directly computed irregularity suppression
ratios, and multi-messenger physical bounds.
"""

import time
import numpy as np
from scipy import linalg, optimize, special, stats

# ==============================================================================
# 1. Exact Physical Constants (CODATA / PDG) & Published Model Parameters
# ==============================================================================
C_CGS = 2.99792458e10           # cm s^-1
SIGMA_T = 6.6524587321e-25      # cm^2
M_E_GEV = 0.51099895000e-3      # GeV
M_E_EV = 0.51099895000e6        # eV
K_B_EV_K = 8.617333262e-5       # eV K^-1
EV_TO_ERG = 1.602176634e-12     # erg eV^-1
GEV_TO_ERG = 1.602176634e-3     # erg GeV^-1
PC_CM = 3.0856775814913673e18   # cm
KPC_CM = 1e3 * PC_CM            # cm
YR_S = 3.15576e7                # s (Julian year)
KYR_S = 1e3 * YR_S              # s
MYR_S = 1e6 * YR_S              # s
KPC2_MYR_TO_CM2_S = KPC_CM**2 / MYR_S
PC2_S_TO_CM2_S = PC_CM**2
B0_TH = (4.0 / 3.0) * SIGMA_T * C_CGS * 1e-9 / (M_E_GEV**2)  # GeV^-1 s^-1 / (eV cm^-3)

# Primary 4-component local diluted-blackbody ISRF benchmark (u_rad = 1.36 eV cm^-3;
# intermediate between Delahaye et al. 2010 / Fang et al. 2021 and John & Linden 2023)
ISRF_BENCH4 = [
    ("CMB",     2.725,  0.26),   # (name, T [K], u [eV cm^-3])
    ("IR",      30.0,   0.50),
    ("Optical", 5000.0, 0.50),
    ("UV",      20000., 0.10),
]

# Published 6-component local ISRF of Delahaye et al. (2010) / Fang et al. (2021, arXiv:2007.15601)
# (u_rad = 1.285 eV cm^-3) for explicit sensitivity comparison
ISRF_FANG21_6 = [
    ("CMB", 2.725,   0.26),
    ("FIR", 33.1,    0.25),
    ("MIR", 313.3,   0.055),
    ("NIR", 3249.3,  0.37),
    ("Opt", 6150.4,  0.23),
    ("UV",  23209.0, 0.12),
]

# AMS-02 positron flux fit (Aguilar et al. 2019, Phys. Rev. Lett. 122, 041102; Lv et al. 2024 Table I)
AMS_C_D = 6.51e-2   # (m^2 sr s GeV)^-1 (+/- 0.14e-2)
AMS_G_D = -4.07     # (+/- 0.06)
AMS_E_1 = 7.0       # GeV
AMS_C_S = 6.80e-5   # (m^2 sr s GeV)^-1 (+/- 0.15e-5)
AMS_G_S = -2.58     # (+/- 0.05)
AMS_E_2 = 60.0      # GeV
AMS_E_S = 810.0     # +310 / -180 GeV
AMS_PHI = 1.10      # +/- 0.03 GeV
AMS_DIPOLE_LIM = 0.019  # 95% CL upper limit for E > 16 GeV

# H.E.S.S. 2024 CRe (e+ + e-) broken power law (Aharonian et al. 2024, PRL 133, 221001, arXiv:2411.08189, Eq. 1)
HESS_F0 = 126.1       # GeV^2 m^-2 sr^-1 s^-1
HESS_G1 = 3.25        # low-energy index
HESS_G2 = 4.49        # high-energy index
HESS_EB_GEV = 1170.0  # break energy 1.17 TeV
HESS_ALPHA = 0.21     # break sharpness

# Planck 2018 CMB 95% CL s-wave annihilation ceiling (Aghanim et al. 2020, arXiv:1807.06209, Sec. 7.9)
P_ANN_PLANCK = 3.2e-28  # cm^3 s^-1 GeV^-1
F_EFF_FLOOR = 0.40      # Conservative high-E asymptote floor for e+- (Slatyer 2016, arXiv:1506.03811, Fig. 3)

# Vector-extracted 95% CL Fermi-LAT IGRB lifetime limits tau_min(m_X) [s] from
# Blanco & Hooper (2019, JCAP 03, 019, arXiv:1811.05988, Figs. 11 & 12: limit-leptons.pdf,
# limit-quarks.pdf, limit-ee-compare.pdf, limit-mumu-compare.pdf).
# Solid curves = primary (uncorrelated systematics); dashed = fully correlated systematics.
BH_M_LEP = np.array([
    10.0, 22.0, 46.0, 100.0, 215.0, 464.0, 1000.0,
    2154.0, 4642.0, 10000.0, 21544.0, 46416.0, 100000.0
])
BH_TAU_EE_UNCORR = 10.0**np.array([
    27.25, 27.46, 27.76, 27.91, 28.13, 28.42, 28.56,
    28.68, 28.74, 28.79, 28.79, 28.73, 28.55
])
BH_TAU_EE_CORR = 10.0**np.array([
    27.00, 27.05, 27.31, 27.45, 27.37, 27.79, 27.83,
    28.05, 28.09, 28.26, 28.29, 28.28, 28.06
])
BH_TAU_MUMU_UNCORR = 10.0**np.array([
    27.00, 27.11, 27.41, 27.62, 27.79, 28.00, 28.12,
    28.32, 28.41, 28.52, 28.61, 28.62, 28.53
])
BH_TAU_MUMU_CORR = 10.0**np.array([
    27.00, 27.00, 27.00, 27.15, 27.13, 27.37, 27.40,
    27.63, 27.69, 27.82, 27.99, 28.13, 28.07
])
BH_TAU_TAUTAU_UNCORR = 10.0**np.array([
    27.69, 27.81, 27.91, 28.04, 28.17, 28.36, 28.47,
    28.56, 28.66, 28.54, 28.40, 28.36, 28.33
])
BH_M_BB = np.array([
    10.0, 25.0, 50.0, 100.0, 250.0, 500.0, 1000.0,
    2500.0, 5000.0, 10000.0, 25000.0, 50000.0, 100000.0
])
BH_TAU_BB_UNCORR = 10.0**np.array([
    27.72, 27.88, 27.96, 28.05, 28.16, 28.25, 28.35,
    28.49, 28.58, 28.66, 28.74, 28.73, 28.66
])

# Vector-extracted Fermi-LAT Inner-Galaxy lifetime limits from Cohen et al. (2017, PRL 119, 021102,
# arXiv:1612.05638, plots/Lim_lep.pdf; freely marginalizes over IGRB, CMB-only ICS)
COHEN_M_EE = np.array([
    20.0, 30.0, 40.0, 50.0, 75.0, 100.0, 130.0, 200.0, 300.0, 500.0,
    750.0, 1000.0, 1500.0, 2000.0, 3000.0, 5000.0, 10000.0, 30000.0, 100000.0
])
COHEN_TAU_EE = np.array([
    1.56e27, 9.75e26, 7.01e26, 5.20e26, 4.45e26, 4.04e26, 3.39e26, 5.07e26, 7.07e26, 5.92e27,
    1.83e28, 2.91e28, 3.24e28, 3.21e28, 2.48e28, 1.81e28, 1.48e28, 4.19e28, 2.55e28
])
COHEN_M_MUMU = np.array([
    20.0, 30.0, 40.0, 50.0, 75.0, 100.0, 130.0, 200.0, 300.0, 500.0,
    750.0, 1000.0, 1500.0, 2000.0, 3000.0, 5000.0, 10000.0, 30000.0, 100000.0
])
COHEN_TAU_MUMU = np.array([
    6.90e26, 4.86e26, 3.59e26, 2.68e26, 2.34e26, 1.91e26, 1.87e26, 2.94e26, 4.50e26, 1.45e27,
    4.07e27, 5.48e27, 9.35e27, 1.13e28, 1.32e28, 1.23e28, 8.20e27, 1.17e28, 1.38e28
])

# Representative AMS-02 high-energy positron bin centers above 20 GeV (38 bins)
E_AMS_BINS = np.array([
    21.1, 22.8, 24.7, 26.7, 28.8, 31.1, 33.5, 36.1, 38.9, 41.9,
    45.1, 48.5, 52.2, 56.1, 60.3, 64.8, 69.7, 74.9, 80.5, 86.5,
    93.0, 100.0, 108.0, 117.0, 127.0, 138.0, 151.0, 166.0, 183.0, 203.0,
    227.0, 256.0, 292.0, 338.0, 400.0, 485.0, 605.0, 775.0
])
_mid_edges = np.sqrt(E_AMS_BINS[:-1] * E_AMS_BINS[1:])
EDGES_AMS = np.concatenate([[E_AMS_BINS[0]**2 / _mid_edges[0]], _mid_edges,
                            [E_AMS_BINS[-1]**2 / _mid_edges[-1]]])
DE_AMS = np.diff(EDGES_AMS)


# ==============================================================================
# 2. Exact Blumenthal & Gould (1970) Klein-Nishina + Synchrotron Cooling & Kernel
# ==============================================================================
def u_B_eV_cm3(B_uG):
    return ((B_uG * 1e-6)**2 / (8.0 * np.pi)) / EV_TO_ERG


_GL_Q, _GL_WQ = np.polynomial.legendre.leggauss(64)
_Q = 0.5 * (_GL_Q + 1.0)
_WQ = 0.5 * _GL_WQ
_GL_T, _GL_WT = np.polynomial.legendre.leggauss(80)
_T = 0.5 * (_GL_T + 1.0)
_WT = 0.5 * _GL_WT
_X_BB = _T / (1.0 - _T)
_PW = np.where(_X_BB < 500.0, (_X_BB**3 / np.expm1(np.minimum(_X_BB, 500.0))) / (1.0 - _T)**2 * _WT, 0.0)
_PNORM = np.pi**4 / 15.0


def f_KN_mono(Gamma):
    G = np.atleast_1d(np.asarray(Gamma, dtype=float))
    Gq = _Q[:, None] * G[None, :]
    Gkn = (2.0 * _Q[:, None] * np.log(_Q[:, None])
           + (1.0 + 2.0 * _Q[:, None]) * (1.0 - _Q[:, None])
           + 0.5 * (Gq**2 / (1.0 + Gq)) * (1.0 - _Q[:, None]))
    return np.sum(_WQ[:, None] * 9.0 * _Q[:, None] * Gkn / (1.0 + Gq)**3, axis=0)


def f_KN_bb(Gamma_T):
    GT = np.atleast_1d(np.asarray(Gamma_T, dtype=float))
    Gmat = (_X_BB[:, None] * GT[None, :]).ravel()
    fv = f_KN_mono(Gmat).reshape(len(_X_BB), len(GT))
    return np.sum(_PW[:, None] * fv, axis=0) / _PNORM


def f2_KN_mono(Gamma):
    G = np.atleast_1d(np.asarray(Gamma, dtype=float))
    Gq = _Q[:, None] * G[None, :]
    Gkn = (2.0 * _Q[:, None] * np.log(_Q[:, None])
           + (1.0 + 2.0 * _Q[:, None]) * (1.0 - _Q[:, None])
           + 0.5 * (Gq**2 / (1.0 + Gq)) * (1.0 - _Q[:, None]))
    return np.sum(_WQ[:, None] * 9.0 * (Gq * _Q[:, None]) * Gkn / (1.0 + Gq)**4, axis=0)


def f2_KN_bb(Gamma_T):
    GT = np.atleast_1d(np.asarray(Gamma_T, dtype=float))
    Gmat = (_X_BB[:, None] * GT[None, :]).ravel()
    fv = f2_KN_mono(Gmat).reshape(len(_X_BB), len(GT))
    return np.sum(_PW[:, None] * fv, axis=0) / _PNORM


def b_syn(E_GeV, B_uG=4.0):
    return B0_TH * u_B_eV_cm3(B_uG) * np.asarray(E_GeV, dtype=float)**2


def b_IC_comp(E_GeV, comp):
    _, T_K, u_val = comp
    E = np.atleast_1d(np.asarray(E_GeV, dtype=float))
    GT = 4.0 * (K_B_EV_K * T_K) * (E * 1e9) / (M_E_EV**2)
    res = B0_TH * u_val * E**2 * f_KN_bb(GT)
    return res if np.ndim(E_GeV) > 0 else float(res[0])


def b_tot_exact(E_GeV, B_uG=4.0, isrf=ISRF_BENCH4):
    tot = b_syn(E_GeV, B_uG)
    for comp in isrf:
        tot = tot + b_IC_comp(E_GeV, comp)
    return tot


def D_E_KN_exact(E_GeV, isrf=ISRF_BENCH4):
    """Exact Kramers-Moyal 2nd-moment energy-straggling coefficient (1/2) int (E-E')^2 K_IC dE'."""
    E = np.atleast_1d(np.asarray(E_GeV, dtype=float))
    tot = np.zeros_like(E)
    for _, T_K, u_val in isrf:
        GT = 4.0 * (K_B_EV_K * T_K) * (E * 1e9) / (M_E_EV**2)
        tot += 0.5 * B0_TH * u_val * E**3 * f2_KN_bb(GT)
    return tot if np.ndim(E_GeV) > 0 else float(tot[0])


_GL_S, _GL_WS = np.polynomial.legendre.leggauss(48)
_S_NODES = 0.5 * (_GL_S + 1.0)
_S_WEIGHTS = 0.5 * _GL_WS


def K_IC_diff(E_GeV, Ep_GeV, isrf=ISRF_BENCH4):
    """Blumenthal & Gould (1970) differential ICS rate K_IC(E -> E') [s^-1 GeV^-1]."""
    Ep = np.atleast_1d(np.asarray(Ep_GeV, dtype=float))
    y = (E_GeV - Ep) / E_GeV
    y_ratio = y / (1.0 - y)
    gamma = E_GeV / M_E_GEV
    pref_base = (3.0 * SIGMA_T * C_CGS) / (4.0 * gamma**2) * 1e9
    rate = np.zeros_like(Ep)
    u_var = _S_NODES[:, None]
    du_w = _S_WEIGHTS[:, None] / (1.0 - u_var)**2
    shift = u_var / (1.0 - u_var)
    for _, T_K, u_eV in isrf:
        kT_eV = K_B_EV_K * T_K
        Gamma_T = 4.0 * kT_eV * (E_GeV * 1e9) / (M_E_EV**2)
        x_min = y_ratio / Gamma_T
        active = x_min < 500.0
        if not np.any(active):
            continue
        xm = x_min[active][None, :]
        x = xm + shift
        q = xm / x
        Gq = y_ratio[active][None, :]
        Gkn = 2.0 * q * np.log(q) + (1.0 + 2.0 * q) * (1.0 - q) + 0.5 * (Gq**2 / (1.0 + Gq)) * (1.0 - q)
        bose = np.where(x < 500.0, x / np.expm1(np.minimum(x, 500.0)), 0.0)
        rate[active] += pref_base * (15.0 * u_eV) / (np.pi**4 * kT_eV**2) * np.sum(du_w * bose * Gkn, axis=0)
    return rate


def phi_ams_lis(E_GeV, E_s=AMS_E_S):
    E = np.asarray(E_GeV, dtype=float)
    phi_d = AMS_C_D * (E / AMS_E_1)**AMS_G_D * 1e-4
    phi_s = AMS_C_S * (E / AMS_E_2)**AMS_G_S * np.exp(-E / E_s) * 1e-4
    return phi_d, phi_s, phi_d + phi_s


def phi_hess_2024(E_GeV):
    """H.E.S.S. 2024 (arXiv:2411.08189, Eq. 1) CRe (e+ + e-) differential flux [(cm^2 sr s GeV)^-1]."""
    E = np.asarray(E_GeV, dtype=float)
    E3_F = HESS_F0 * (E / 1000.0)**(3.0 - HESS_G1) * (1.0 + (E / HESS_EB_GEV)**(1.0 / HESS_ALPHA))**(-(HESS_G2 - HESS_G1) * HESS_ALPHA)
    return (E3_F / E**3) * 1e-4


# ==============================================================================
# 3. 3D Cylindrical-Slab Milky Way Halo Function I_p(lambda_D; L) & Multi-Metric LPs
# ==============================================================================
def rho_ratio_profile(r_kpc, profile="NFW"):
    r = np.maximum(np.asarray(r_kpc, dtype=float), 1e-3)
    R_sun = 8.33  # kpc (Cirelli et al. 2011, JCAP 03, 051, arXiv:1012.4515)
    if profile == "NFW":
        r_s = 24.42
        f = lambda x: 1.0 / ((x / r_s) * (1.0 + x / r_s)**2)
    elif profile == "Einasto":
        r_s = 28.44
        a = 0.17
        f = lambda x: np.exp(-(2.0 / a) * ((x / r_s)**a - 1.0))
    elif profile == "Isothermal":
        r_s = 4.38
        f = lambda x: 1.0 / (1.0 + (x / r_s)**2)
    elif profile == "Uniform":
        return np.ones_like(r)
    else:
        raise ValueError(profile)
    return f(r) / f(R_sun)


def G_z_slab(z_kpc, lam_kpc, L_kpc):
    z = np.asarray(z_kpc, dtype=float)
    if lam_kpc < 0.7 * L_kpc:
        n_max = int(np.ceil((4.5 * lam_kpc + L_kpc) / (2.0 * L_kpc))) + 2
        res = np.zeros_like(z)
        for n in range(-n_max, n_max + 1):
            res += (1.0 if n % 2 == 0 else -1.0) * np.exp(-((z - 2.0 * n * L_kpc) / lam_kpc)**2)
        return res / (np.sqrt(np.pi) * lam_kpc)
    m_max = int(np.ceil(12.0 * L_kpc / (np.pi * lam_kpc))) + 15
    m = np.arange(m_max)
    k = (2 * m + 1) * np.pi / (2.0 * L_kpc)
    return np.sum(np.cos(k[:, None] * z[None, :]) * np.exp(-(0.5 * k[:, None] * lam_kpc)**2), axis=0) / L_kpc


_HALO_CACHE = {}


def get_halo_table(L_kpc, profile, power):
    key = (round(L_kpc, 4), profile, power)
    if key in _HALO_CACHE:
        return _HALO_CACHE[key]
    lam_tab = np.concatenate([[0.0], np.geomspace(1e-3, 12.0, 100)])
    I_tab = np.zeros_like(lam_tab)
    R_sun = 8.33
    xz, wz = np.polynomial.legendre.leggauss(44)
    xr, wr = np.polynomial.legendre.leggauss(60)
    for idx, lam_kpc in enumerate(lam_tab):
        if lam_kpc < 1e-3:
            I_tab[idx] = 1.0
        elif profile == "Uniform":
            m = np.arange(200)
            k = (2 * m + 1) * np.pi / (2.0 * L_kpc)
            I_tab[idx] = float((4.0 / np.pi) * np.sum(((-1.0)**m / (2 * m + 1)) * np.exp(-(0.5 * k * lam_kpc)**2)))
        else:
            z_max = min(L_kpc, 6.0 * lam_kpc)
            zn = 0.5 * z_max * (xz + 1.0)
            zw = z_max * wz
            gz = G_z_slab(zn, lam_kpc, L_kpc)
            R_lo = max(0.0, R_sun - 6.0 * lam_kpc)
            R_hi = R_sun + 6.0 * lam_kpc
            Rn = 0.5 * (R_hi - R_lo) * xr + 0.5 * (R_hi + R_lo)
            Rw = 0.5 * (R_hi - R_lo) * wr
            gR = (2.0 * Rn / lam_kpc**2) * np.exp(-((R_sun - Rn) / lam_kpc)**2) * special.i0e(2.0 * R_sun * Rn / lam_kpc**2)
            rg = np.sqrt(Rn[:, None]**2 + zn[None, :]**2)
            I_tab[idx] = float(np.sum((Rw * gR)[:, None] * (zw * gz)[None, :] * (rho_ratio_profile(rg, profile)**power)))
    _HALO_CACHE[key] = (lam_tab, I_tab)
    return lam_tab, I_tab


def compute_lambda_D_kpc(E_GeV, E_prime_GeV, K10=0.31, delta=0.48, B_uG=4.0, isrf=ISRF_BENCH4):
    if E_prime_GeV <= E_GeV:
        return 0.0
    u0, u1 = np.log(E_GeV), np.log(E_prime_GeV)
    x, w = np.polynomial.legendre.leggauss(48)
    u = 0.5 * (u1 - u0) * x + 0.5 * (u1 + u0)
    wu = 0.5 * (u1 - u0) * w
    Et = np.exp(u)
    D_kpc2_s = (K10 / MYR_S) * (Et / 10.0)**delta
    return float(np.sqrt(4.0 * np.sum(wu * Et * D_kpc2_s / b_tot_exact(Et, B_uG, isrf=isrf))))


_F_CACHE = {}


def get_F_lambda_sq_interp(E_grid, Ep_grid, K10=0.31, delta=0.48, B_uG=4.0, isrf=ISRF_BENCH4):
    isrf_key = tuple((c[1], c[2]) for c in isrf)
    key = (round(K10, 5), round(delta, 5), round(B_uG, 4), isrf_key)
    if key not in _F_CACHE:
        E_fine = np.geomspace(0.99, 1.002e5, 4000)
        u_f = np.log(E_fine)
        D_f = (K10 / MYR_S) * (E_fine / 10.0)**delta
        b_f = b_tot_exact(E_fine, B_uG=B_uG, isrf=isrf)
        integ = 4.0 * E_fine * D_f / b_f
        F_f = np.zeros_like(E_fine)
        F_f[:-1] = np.cumsum((0.5 * (integ[:-1] + integ[1:]) * np.diff(u_f))[::-1])[::-1]
        _F_CACHE[key] = (E_fine, F_f)
    E_fine, F_f = _F_CACHE[key]
    return np.interp(E_grid, E_fine, F_f), np.interp(Ep_grid, E_fine, F_f)


def trapz_weights(E):
    w = np.zeros_like(E)
    dE = np.diff(E)
    w[0] = 0.5 * dE[0]
    w[-1] = 0.5 * dE[-1]
    w[1:-1] = 0.5 * (dE[:-1] + dE[1:])
    return w


def _solve_primal_dual_metrics(K_eff, E_grid, phi_s, bt, check_duals=True):
    """Generic primal-dual LP solver for all 5 metrics given response matrix K_eff[NE, NV]."""
    NE, NV = K_eff.shape
    A = K_eff / phi_s[:, None]
    m20 = E_grid >= 20.0 - 1e-12
    m200 = E_grid >= 200.0 - 1e-12
    E20 = E_grid[m20]
    w20 = trapz_weights(E20)
    K20 = K_eff[m20, :]
    ps20 = phi_s[m20]
    bt20 = bt[m20]

    def _solve_uniform(mask):
        idx = np.where(mask)[0]
        Nm = len(idx)
        c_obj = np.zeros(NV + 1)
        c_obj[-1] = -1.0
        A_ub = np.vstack([
            np.hstack([-A[idx, :], np.ones((Nm, 1))]),
            np.hstack([np.ones((1, NV)), np.zeros((1, 1))]),
            np.hstack([A, np.zeros((NE, 1))]),
        ])
        b_ub = np.concatenate([np.zeros(Nm), np.ones(1), np.ones(NE)])
        rp = optimize.linprog(c_obj, A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")
        assert rp.success, f"Uniform primal LP failed: {rp.message}"
        val = float(-rp.fun)
        gap = 0.0
        if check_duals:
            c_d = np.concatenate([np.zeros(Nm), np.ones(1 + NE)])
            A_ub_d = np.hstack([A[idx, :].T, -np.ones((NV, 1)), -A.T])
            A_eq_d = np.zeros((1, Nm + 1 + NE))
            A_eq_d[0, :Nm] = 1.0
            rd = optimize.linprog(c_d, A_ub=A_ub_d, b_ub=np.zeros(NV),
                                  A_eq=A_eq_d, b_eq=np.array([1.0]), bounds=(0, None), method="highs")
            assert rd.success, f"Uniform dual LP failed: {rd.message}"
            gap = float(abs(val - rd.fun))
        return val, gap, rp.x[:NV]

    u20, gap_u20, _ = _solve_uniform(m20)
    u200, gap_u200, _ = _solve_uniform(m200)

    A_ub_int = np.vstack([np.ones((1, NV)), A])
    b_ub_int = np.concatenate([np.ones(1), np.ones(NE)])

    def _solve_integrated(weight_vec):
        denom = float(np.sum(w20 * weight_vec * ps20))
        grad = (w20 * weight_vec) @ K20 / denom
        rp = optimize.linprog(-grad, A_ub=A_ub_int, b_ub=b_ub_int, bounds=(0, None), method="highs")
        assert rp.success, f"Integrated primal LP failed: {rp.message}"
        val = float(-rp.fun)
        gap = 0.0
        if check_duals:
            rd = optimize.linprog(np.ones(1 + NE), A_ub=-A_ub_int.T, b_ub=-grad, bounds=(0, None), method="highs")
            assert rd.success, f"Integrated dual LP failed: {rd.message}"
            gap = float(abs(val - rd.fun))
        y = rp.x
        nz = np.where(y > 1e-4)[0]
        max_r = float(np.max(A @ y))
        return val, gap, nz, max_r

    fN, gap_fN, nz_N, maxr_N = _solve_integrated(np.ones_like(E20))
    fE, gap_fE, nz_E, maxr_E = _solve_integrated(E20)
    fP, gap_fP, nz_P, maxr_P = _solve_integrated(bt20)

    return {
        "u20": u20, "u200": u200, "fN": fN, "fE": fE, "fP": fP,
        "max_gap": max(gap_u20, gap_u200, gap_fN, gap_fE, gap_fP),
        "nz_N": nz_N, "nz_E": nz_E, "nz_P": nz_P,
        "maxr_N": maxr_N, "maxr_E": maxr_E, "maxr_P": maxr_P,
        "A": A, "m20": m20, "m200": m200, "E20": E20, "w20": w20, "ps20": ps20, "bt20": bt20,
    }


def solve_dm_lp_suite(B_uG=4.0, K10=0.31, delta=0.48, L_kpc=4.64,
                      profile="NFW", power=2, P_budget=None, f_eff_floor=F_EFF_FLOOR,
                      E_s=AMS_E_S, isrf=ISRF_BENCH4, N_20_1000=300, check_duals=True):
    """
    Primal-dual LP suite for arbitrary non-negative DM injection Q(E') >= 0 subject to:
      (1) Energy-injection budget: int E' f_eff_floor Q(E') dE' <= P_budget
      (2) Non-overshoot everywhere on [1, 1000] GeV: Phi_DM(E) <= Phi_source(E)
    """
    E_lo = np.geomspace(1.0, 20.0, 60, endpoint=False)
    n_mid = int(round(N_20_1000 * 0.58))
    E_mid = np.geomspace(20.0, 200.0, n_mid, endpoint=False)
    E_hi = np.geomspace(200.0, 1000.0, N_20_1000 - n_mid)
    E_grid = np.concatenate([E_lo, E_mid, E_hi])
    Ep_grid = np.concatenate([E_mid, E_hi, np.geomspace(1000.0, 1e5, 80)[1:]])

    NE, NP = len(E_grid), len(Ep_grid)
    bt = b_tot_exact(E_grid, B_uG=B_uG, isrf=isrf)
    _, phi_s, phi_tot = phi_ams_lis(E_grid, E_s=E_s)
    lam_tab, I_tab = get_halo_table(L_kpc, profile, power)
    F_E, F_Ep = get_F_lambda_sq_interp(E_grid, Ep_grid, K10=K10, delta=delta, B_uG=B_uG, isrf=isrf)

    M = np.zeros((NE, NP))
    for i in range(NE):
        m = Ep_grid >= E_grid[i] - 1e-12
        lam = np.sqrt(np.maximum(F_E[i] - F_Ep[m], 0.0))
        M[i, m] = (C_CGS / (4.0 * np.pi * bt[i])) * np.interp(lam, lam_tab, I_tab)

    K_eff = (M * P_budget) / (Ep_grid * f_eff_floor)[None, :]
    res = _solve_primal_dual_metrics(K_eff, E_grid, phi_s, bt, check_duals=check_duals)

    def _supp(nz):
        return (float(Ep_grid[nz[0]]), float(Ep_grid[nz[-1]])) if len(nz) else (0.0, 0.0)

    f_pt_src = np.max(res["A"][res["m20"], :], axis=1)
    f_pt_tot = (f_pt_src * res["ps20"]) / phi_tot[res["m20"]]
    return {
        "u20": res["u20"], "u200": res["u200"], "fN": res["fN"], "fE": res["fE"], "fP": res["fP"],
        "max_gap": res["max_gap"],
        "supp_N": _supp(res["nz_N"]), "supp_E": _supp(res["nz_E"]), "supp_P": _supp(res["nz_P"]),
        "maxr_N": res["maxr_N"], "maxr_E": res["maxr_E"], "maxr_P": res["maxr_P"],
        "E20": res["E20"], "f_pt_src": f_pt_src, "f_pt_tot": f_pt_tot,
    }


def interp_log_tau(m_arr, m_tab, tau_tab):
    lm = np.clip(np.log10(np.asarray(m_arr, dtype=float)), np.log10(m_tab[0]), np.log10(m_tab[-1]))
    return 10.0**np.interp(lm, np.log10(m_tab), np.log10(tau_tab))


def inf_above_tau(m_min_arr, m_tab, tau_tab):
    """Exact inf_{m in [m_min, max(m_tab)]} tau(m) for kinematic constraint m_X >= 2 E'."""
    vals = interp_log_tau(m_min_arr, m_tab, tau_tab)
    out = np.empty_like(vals)
    for i, mm in enumerate(m_min_arr):
        m_gt = m_tab >= mm
        out[i] = min(vals[i], float(np.min(tau_tab[m_gt]))) if np.any(m_gt) else vals[i]
    return out


def find_tau_crossing(m_tab, tau_tab, target=1e28):
    """Log-log crossing mass where tau_min(m_X) crosses target [s]."""
    for k in range(len(m_tab) - 1):
        if (tau_tab[k] - target) * (tau_tab[k + 1] - target) <= 0.0 and tau_tab[k] != tau_tab[k + 1]:
            frac = (np.log10(target) - np.log10(tau_tab[k])) / (np.log10(tau_tab[k + 1]) - np.log10(tau_tab[k]))
            return float(10.0**(np.log10(m_tab[k]) + frac * (np.log10(m_tab[k + 1]) - np.log10(m_tab[k]))))
    return np.nan


def solve_decay_channel_mass_dep(rho, kw, mode, isrf=ISRF_BENCH4, N_20_1000=300, check_duals=True):
    """
    Channel- and mass-dependent decaying DM ceilings using Blanco & Hooper (1811.05988, Figs. 11-12)
    or Cohen et al. (1612.05638, Lim_lep.pdf) lifetime limits tau_min^(c)(m_X), enforcing
    non-overshoot Phi_DM(E) <= Phi_source(E) on [1, 1000] GeV.

    Returns both:
      - Exact single-species maxima across m_X in [40 GeV, 100 TeV] (single-mass scan)
      - Multi-mass convex-combination primal-dual LP ceilings (sum_k y_k <= 1, A y <= 1)
    """
    E_lo = np.geomspace(1.0, 20.0, 60, endpoint=False)
    n_mid = int(round(N_20_1000 * 0.58))
    E_mid = np.geomspace(20.0, 200.0, n_mid, endpoint=False)
    E_hi = np.geomspace(200.0, 1000.0, N_20_1000 - n_mid)
    E_grid = np.concatenate([E_lo, E_mid, E_hi])
    NE = len(E_grid)

    bt = b_tot_exact(E_grid, B_uG=kw["B_uG"], isrf=isrf)
    _, phi_s, _ = phi_ams_lis(E_grid, E_s=kw["E_s"])
    lam_tab, I_tab = get_halo_table(kw["L_kpc"], kw["profile"], 1)

    if mode in ("mumu_uncorr", "mumu_corr", "cohen_mumu"):
        # Exact boosted unpolarized Michel positron spectrum: dN/dz = 5/3 - 3 z^2 + 4/3 z^3, z = 2 E'/m_X
        m_grid = np.geomspace(40.0, 1e5, 220)
        if mode == "mumu_uncorr":
            tau_k = interp_log_tau(m_grid, BH_M_LEP, BH_TAU_MUMU_UNCORR)
        elif mode == "mumu_corr":
            tau_k = interp_log_tau(m_grid, BH_M_LEP, BH_TAU_MUMU_CORR)
        else:
            tau_k = interp_log_tau(m_grid, COHEN_M_MUMU, COHEN_TAU_MUMU)
        K_eff = np.zeros((NE, len(m_grid)))
        gx, gw = np.polynomial.legendre.leggauss(48)
        s_n, s_w = 0.5 * (gx + 1.0), 0.5 * gw
        FE_all, _ = get_F_lambda_sq_interp(E_grid, np.array([100.0]), K10=kw["K10"], delta=kw["delta"], B_uG=kw["B_uG"], isrf=isrf)
        for k, mk in enumerate(m_grid):
            Emax = 0.5 * mk
            active = E_grid < Emax
            if not np.any(active):
                continue
            Ea = E_grid[active]
            Ep_mat = Ea[:, None] + (Emax - Ea)[:, None] * s_n[None, :]
            dEp_w = (Emax - Ea)[:, None] * s_w[None, :]
            z_mat = Ep_mat / Emax
            dNdEp = (1.0 / Emax) * (5.0 / 3.0 - 3.0 * z_mat**2 + (4.0 / 3.0) * z_mat**3)
            _, FEp_m = get_F_lambda_sq_interp(np.array([10.0]), Ep_mat.ravel(), K10=kw["K10"], delta=kw["delta"], B_uG=kw["B_uG"], isrf=isrf)
            lam_m = np.sqrt(np.maximum(FE_all[active][:, None] - FEp_m.reshape(Ep_mat.shape), 0.0))
            I_m = np.interp(lam_m, lam_tab, I_tab)
            K_eff[active, k] = (C_CGS / (4.0 * np.pi * bt[active])) * (rho / (tau_k[k] * mk)) * np.sum(dEp_w * I_m * dNdEp, axis=1)
        M_var = m_grid
    else:
        # Monochromatic E' = m_X / 2 (exact for X -> e+e-) or kinematic upper bound m_X >= 2 E' (eps_e+ = 1)
        Ep_grid = np.concatenate([E_mid, E_hi, np.geomspace(1000.0, 5e4, 80)[1:]])
        NP = len(Ep_grid)
        F_E, F_Ep = get_F_lambda_sq_interp(E_grid, Ep_grid, K10=kw["K10"], delta=kw["delta"], B_uG=kw["B_uG"], isrf=isrf)
        M = np.zeros((NE, NP))
        for i in range(NE):
            m = Ep_grid >= E_grid[i] - 1e-12
            lam = np.sqrt(np.maximum(F_E[i] - F_Ep[m], 0.0))
            M[i, m] = (C_CGS / (4.0 * np.pi * bt[i])) * np.interp(lam, lam_tab, I_tab)
        m_min = 2.0 * Ep_grid
        if mode == "ee_uncorr":
            tau_j = interp_log_tau(m_min, BH_M_LEP, BH_TAU_EE_UNCORR)
        elif mode == "ee_corr":
            tau_j = interp_log_tau(m_min, BH_M_LEP, BH_TAU_EE_CORR)
        elif mode == "cohen_ee":
            tau_j = interp_log_tau(m_min, COHEN_M_EE, COHEN_TAU_EE)
        elif mode == "tautau_kin":
            tau_j = inf_above_tau(m_min, BH_M_LEP, BH_TAU_TAUTAU_UNCORR)
        elif mode == "bb_kin":
            tau_j = inf_above_tau(m_min, BH_M_BB, BH_TAU_BB_UNCORR)
        elif mode == "env_uncorr":
            # Weakest SM two-body channel in Blanco & Hooper Fig. 11 over [10 GeV, 100 TeV] is mu+mu-
            tau_j = inf_above_tau(m_min, BH_M_LEP, BH_TAU_MUMU_UNCORR)
        elif mode == "env_corr":
            tau_j = inf_above_tau(m_min, BH_M_LEP, BH_TAU_MUMU_CORR)
        else:
            raise ValueError(mode)
        K_eff = M * (0.5 * rho / (tau_j * Ep_grid))[None, :]
        M_var = m_min

    lp = _solve_primal_dual_metrics(K_eff, E_grid, phi_s, bt, check_duals=check_duals)

    # Exact single-mass maxima (each column scaled by min(1, 1/max(A[:,k])) to enforce non-overshoot)
    A = lp["A"]
    m20, m200 = lp["m20"], lp["m200"]
    E20, w20, ps20, bt20 = lp["E20"], lp["w20"], lp["ps20"], lp["bt20"]
    K20 = K_eff[m20, :]
    sc = np.minimum(1.0, 1.0 / np.maximum(np.max(A, axis=0), 1e-30))
    u20_col = np.min(A[m20, :], axis=0) * sc
    u200_col = np.min(A[m200, :], axis=0) * sc
    iu20, iu200 = int(np.argmax(u20_col)), int(np.argmax(u200_col))

    def _s1(wt):
        vals = ((w20 * wt) @ K20 / float(np.sum(w20 * wt * ps20))) * sc
        ix = int(np.argmax(vals))
        return float(vals[ix]), float(M_var[ix])

    fN_1m, mN_1m = _s1(np.ones_like(E20))
    fE_1m, mE_1m = _s1(E20)
    fP_1m, mP_1m = _s1(bt20)

    return {
        "u20_lp": lp["u20"], "u200_lp": lp["u200"], "fN_lp": lp["fN"], "fE_lp": lp["fE"], "fP_lp": lp["fP"],
        "max_gap": lp["max_gap"],
        "u20_1m": float(u20_col[iu20]), "m_u20_1m": float(M_var[iu20]),
        "u200_1m": float(u200_col[iu200]), "m_u200_1m": float(M_var[iu200]),
        "fN_1m": fN_1m, "mN_1m": mN_1m, "fE_1m": fE_1m, "mE_1m": mE_1m, "fP_1m": fP_1m, "mP_1m": mP_1m,
    }


# ==============================================================================
# 4. Two-Zone Spherical Diffusion Green's Function (Talbot Laplace + CN PDE Check)
# ==============================================================================
def two_zone_G_and_dGdr(r_pc, tau_s, r_h_pc, D1_cm2_s, D2_cm2_s, M_talbot=32):
    if tau_s <= 0.0:
        return 0.0, 0.0
    D1 = D1_cm2_s / PC2_S_TO_CM2_S
    D2 = D2_cm2_s / PC2_S_TO_CM2_S
    r_T = 2.0 * M_talbot / (5.0 * tau_s)
    k = np.arange(1, M_talbot)
    th = k * np.pi / M_talbot
    cot = 1.0 / np.tan(th)
    s_k = r_T * th * (cot + 1j)
    sig = th + (th * cot - 1.0) * cot

    def F(s):
        k1 = np.sqrt(s / D1)
        k2 = np.sqrt(s / D2)
        z1 = k1 * r_h_pc
        em2 = np.exp(-2.0 * z1)
        sh = 0.5 * (1.0 - em2)
        ch = 0.5 * (1.0 + em2)
        den = D1 * (z1 * ch - sh) + D2 * (k2 * r_h_pc + 1.0) * sh
        C_e = (1.0 / (4.0 * np.pi)) * z1 * np.exp(-z1 - k2 * (r_pc - r_h_pc)) / den
        return C_e / r_pc, -C_e * (k2 * r_pc + 1.0) / r_pc**2

    G0, dG0 = F(complex(r_T))
    Gk, dGk = F(s_k)
    fk = np.exp(tau_s * s_k) * (1.0 + 1j * sig)
    G = (r_T / M_talbot) * (0.5 * np.real(G0) * np.exp(r_T * tau_s) + np.sum(np.real(fk * Gk)))
    dG = (r_T / M_talbot) * (0.5 * np.real(dG0) * np.exp(r_T * tau_s) + np.sum(np.real(fk * dGk)))
    return float(max(G, 0.0)), float(dG)


def crank_nicolson_twozone(r_eval_pc, tau_s, r_h_pc, D1_cm2_s, D2_cm2_s, Nr=1200, R_max=3000.0, Nt=600):
    D1 = D1_cm2_s / PC2_S_TO_CM2_S
    D2 = D2_cm2_s / PC2_S_TO_CM2_S
    dr = R_max / Nr
    r = (np.arange(Nr) + 0.5) * dr
    rf = np.arange(Nr + 1) * dr
    Dc = np.where(r < r_h_pc, D1, D2)
    Df = np.zeros(Nr + 1)
    Df[1:Nr] = 2.0 * Dc[:-1] * Dc[1:] / (Dc[:-1] + Dc[1:])
    Df[Nr] = D2
    vol = (4.0 / 3.0) * np.pi * (rf[1:]**3 - rf[:-1]**3)
    area = 4.0 * np.pi * rf**2
    chi = area[1:] * Df[1:] / (vol * dr)
    clo = area[:-1] * Df[:-1] / (vol * dr)
    t_init = (5.0**2) / (2.0 * D1)
    u = (4.0 * np.pi * D1 * t_init)**(-1.5) * np.exp(-r**2 / (4.0 * D1 * t_init))
    u /= np.sum(u * vol)
    dt = (tau_s - t_init) / Nt
    ab = np.zeros((3, Nr))
    ab[0, 1:] = -0.5 * dt * chi[:-1]
    ab[1, :] = 1.0 + 0.5 * dt * (clo + chi)
    ab[2, :-1] = -0.5 * dt * clo[1:]
    for _ in range(Nt):
        rhs = u + 0.5 * dt * (-(clo + chi) * u)
        rhs[:-1] += 0.5 * dt * chi[:-1] * u[1:]
        rhs[1:] += 0.5 * dt * clo[1:] * u[:-1]
        u = linalg.solve_banded((1, 1), ab, rhs)
    return float(np.interp(r_eval_pc, r, u))


# ==============================================================================
# 5. Deterministic Zero-Diffusion Comoving-Coordinate Discrete-KN Boltzmann Solver
# ==============================================================================
def build_comoving_solver(B_uG=4.0, E_min=150.0, E_max=3e4, dxi_kyr=5.0, isrf=ISRF_BENCH4):
    E_fine = np.geomspace(1.0, 1e6, 8000)
    u_f = np.log(E_fine)
    b_sc_f = b_syn(E_fine, B_uG) + b_IC_comp(E_fine, isrf[0])
    xi_f = np.zeros_like(E_fine)
    xi_f[:-1] = np.cumsum((0.5 * (E_fine[:-1] / b_sc_f[:-1] + E_fine[1:] / b_sc_f[1:]) * np.diff(u_f))[::-1])[::-1]
    xi_lo = float(np.interp(E_max, E_fine, xi_f))
    xi_hi = float(np.interp(E_min, E_fine, xi_f))
    dxi = dxi_kyr * KYR_S
    N_xi = int(np.ceil((xi_hi - xi_lo) / dxi))
    xi_edges = xi_lo + np.arange(N_xi + 1) * dxi
    xi_mid = 0.5 * (xi_edges[:-1] + xi_edges[1:])
    E_edges = np.interp(xi_edges, xi_f[::-1], E_fine[::-1])
    E_mid = np.interp(xi_mid, xi_f[::-1], E_fine[::-1])
    dE_cell = E_edges[:-1] - E_edges[1:]
    gx2, gw2 = np.polynomial.legendre.leggauss(2)
    W = np.zeros((N_xi, N_xi))
    b_irou_ref = sum(b_IC_comp(E_mid, comp) for comp in isrf[1:])
    for j in range(N_xi - 1):
        Ej = E_mid[j]
        lo_i = E_edges[j + 2:][:, None]
        hi_i = E_edges[j + 1:-1][:, None]
        Ep_n = 0.5 * (hi_i - lo_i) * gx2[None, :] + 0.5 * (hi_i + lo_i)
        Ep_w = 0.5 * (hi_i - lo_i) * gw2[None, :]
        K_v = K_IC_diff(Ej, Ep_n.ravel(), isrf[1:]).reshape(N_xi - 1 - j, 2)
        W_col = np.sum(Ep_w * K_v, axis=1)
        b_rem = b_irou_ref[j] - np.sum((Ej - E_mid[j + 1:]) * W_col)
        if b_rem > 0.0:
            W_col[0] += b_rem / (Ej - E_mid[j + 1])
        W[j + 1:, j] = W_col
        W[j, j] = -np.sum(W_col)
    b_got = np.array([np.sum((E_mid[j] - E_mid[j + 1:]) * W[j + 1:, j]) for j in range(N_xi - 1)])
    rel_err = float(np.max(np.abs(b_got / b_irou_ref[:-1] - 1.0)))
    return {"N": N_xi, "dxi": dxi, "E_mid": E_mid, "dE": dE_cell, "W": W, "rel_err": rel_err}


def evolve_comoving(solver, age_kyr, mode="burst", tau0_kyr=10.0, gamma_inj=1.7, E_cut_inj=1e4):
    dxi = solver["dxi"]
    E_mid = solver["E_mid"]
    dE = solver["dE"]
    W = solver["W"]

    def exp_half(v):
        h = 0.5 * dxi
        t1 = h * (W @ v)
        t2 = (0.5 * h) * (W @ t1)
        t3 = (h / 3.0) * (W @ t2)
        t4 = (0.25 * h) * (W @ t3)
        t5 = (0.2 * h) * (W @ t4)
        return v + t1 + t2 + t3 + t4 + t5

    q0 = (E_mid**(-gamma_inj)) * np.exp(-E_mid / E_cut_inj) * dE
    q0 /= np.sum(q0)
    n_steps = int(round(age_kyr * KYR_S / dxi))
    if mode == "burst":
        n = q0.copy()
        for _ in range(n_steps):
            n = exp_half(n)
            ns = np.zeros_like(n)
            ns[1:] = n[:-1]
            n = exp_half(ns)
    else:
        n = np.zeros_like(q0)
        for k in range(n_steps):
            t_k = (k + 0.5) * (dxi / KYR_S)
            n = n + (1.0 + t_k / tau0_kyr)**(-2) * q0
            n = exp_half(n)
            ns = np.zeros_like(n)
            ns[1:] = n[:-1]
            n = exp_half(ns)
    return np.maximum(n / dE, 0.0), n_steps * dxi / KYR_S


def compute_triplet_I2(E_bins, phi_bins, sigma_bins):
    M = len(E_bins)
    z2_all = []
    for i in range(1, M - 1):
        beta = np.log(E_bins[i - 1] / E_bins[i]) / np.log(E_bins[i - 1] / E_bins[i + 1])
        pt = (phi_bins[i - 1]**(1.0 - beta)) * (phi_bins[i + 1]**beta)
        var = (sigma_bins[i]**2
               + ((1.0 - beta) * pt / phi_bins[i - 1] * sigma_bins[i - 1])**2
               + (beta * pt / phi_bins[i + 1] * sigma_bins[i + 1])**2)
        z2_all.append((phi_bins[i] - pt)**2 / var)
    z2_all = np.array(z2_all)
    I2_ph = [float(np.sum(z2_all[p::3])) for p in range(3)]
    return float(np.mean(I2_ph)), float(np.max(I2_ph)), float(np.max(z2_all))


def analytic_continuous_binned(age_kyr, B_uG=4.0, mode="burst", tau0_kyr=10.0, gamma_inj=1.7, E_cut_inj=1e4):
    age_s = age_kyr * KYR_S
    E_f = np.geomspace(1.0, 1e6, 6000)
    u_f = np.log(E_f)
    b_f = b_tot_exact(E_f, B_uG)
    T_c = np.zeros_like(E_f)
    T_c[:-1] = np.cumsum((0.5 * (E_f[:-1] / b_f[:-1] + E_f[1:] / b_f[1:]) * np.diff(u_f))[::-1])[::-1]
    Emax = float(np.interp(age_s, T_c[::-1], E_f[::-1]))
    en = np.geomspace(150.0, 3e4, 1500)
    nq = np.trapezoid(en * en**(-gamma_inj) * np.exp(-en / E_cut_inj), np.log(en))
    out = np.zeros(len(E_AMS_BINS))
    for b in range(len(E_AMS_BINS)):
        if EDGES_AMS[b] < 152.0:
            continue
        eg = np.geomspace(EDGES_AMS[b], EDGES_AMS[b + 1], 32)
        nv = np.zeros_like(eg)
        if mode == "burst":
            for ii, E in enumerate(eg):
                if E >= Emax:
                    continue
                T0 = float(np.interp(E, E_f, T_c)) - age_s
                if T0 <= 0:
                    continue
                E0 = float(np.interp(T0, T_c[::-1], E_f[::-1]))
                if E0 > 3e4:
                    continue
                nv[ii] = (float(np.interp(E0, E_f, b_f)) / float(np.interp(E, E_f, b_f))) * (E0**(-gamma_inj) * np.exp(-E0 / E_cut_inj) / nq)
        else:
            for ii, E in enumerate(eg):
                TE = float(np.interp(E, E_f, T_c))
                T_lo = max(TE - age_s, float(np.interp(3e4, E_f, T_c)))
                if T_lo >= TE:
                    continue
                E_hi = float(np.interp(T_lo, T_c[::-1], E_f[::-1]))
                if E_hi <= E:
                    continue
                ep = np.geomspace(E, E_hi, 80)
                dt_prop = TE - np.interp(ep, E_f, T_c)
                t_inj_kyr = np.maximum((age_s - dt_prop) / KYR_S, 0.0)
                Lt = (1.0 + t_inj_kyr / tau0_kyr)**(-2)
                nv[ii] = (1.0 / float(np.interp(E, E_f, b_f))) * np.trapezoid(ep * Lt * (ep**(-gamma_inj) * np.exp(-ep / E_cut_inj) / nq), np.log(ep))
        out[b] = np.trapezoid(nv, eg) / DE_AMS[b]
    return out, Emax


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    t_start = time.time()
    print("=" * 94)
    print("PC-001778 VERIFICATION SUITE (REV. 2): COSMIC-RAY POSITRON EXCESS CONSTRAINTS")
    print("=" * 94)

    # --- SECTION A: Cooling, Kernel & Propagation Identities ---
    planck_err = abs(np.sum(_PW) / _PNORM - 1.0)
    th_err = abs(f_KN_mono(np.array([1e-12]))[0] - 1.0)
    assert planck_err < 1e-13 and th_err < 1e-9
    k_errs = []
    for E_chk in [10.0, 100.0, 300.0, 1000.0, 10000.0]:
        u1 = np.linspace(np.log(1e-10), np.log(0.5), 400)
        y1 = np.exp(u1)
        Ep1 = E_chk * (1 - y1)
        u2 = np.linspace(np.log(1e-8), np.log(0.5), 400)
        om2 = np.exp(u2)
        Ep2 = E_chk * om2
        b_k = (np.trapezoid((E_chk - Ep1) * K_IC_diff(E_chk, Ep1) * (E_chk * y1), u1)
               + np.trapezoid((E_chk - Ep2) * K_IC_diff(E_chk, Ep2) * (E_chk * om2), u2))
        b_ref = b_tot_exact(E_chk, 4.0) - b_syn(E_chk, 4.0)
        k_errs.append(abs(b_k / b_ref - 1.0))
    assert max(k_errs) < 5e-5, f"K_IC consistency failed: {max(k_errs)}"

    z_chk = np.linspace(0.0, 4.64, 15)
    slab_diff = float(np.max(np.abs(G_z_slab(z_chk, 0.7 * 4.64 - 1e-6, 4.64) - G_z_slab(z_chk, 0.7 * 4.64 + 1e-6, 4.64))))
    assert slab_diff < 1e-6

    E_lam_chk = np.array([1.0, 20.0, 100.0, 300.0, 810.0])
    Ep_lam_chk = np.array([20.0, 200.0, 500.0, 1000.0, 1e4])
    F_e_v, F_ep_v = get_F_lambda_sq_interp(E_lam_chk, Ep_lam_chk, K10=0.31, delta=0.48, B_uG=4.0)
    lam_errs = [abs(np.sqrt(max(F_e_v[i] - F_ep_v[i], 0.0)) / compute_lambda_D_kpc(E_lam_chk[i], Ep_lam_chk[i], K10=0.31, delta=0.48, B_uG=4.0) - 1.0)
                for i in range(len(E_lam_chk))]
    assert max(lam_errs) < 1e-5, f"Vectorized lambda_D check failed: {max(lam_errs)}"

    # Verify exact boosted Michel spectrum normalization & energy fraction (mu+ -> e+ nu_e nu_mubar)
    z_m = np.linspace(0.0, 1.0, 10001)
    michel_pdf = 5.0 / 3.0 - 3.0 * z_m**2 + (4.0 / 3.0) * z_m**3
    michel_norm = float(np.trapezoid(michel_pdf, z_m))
    michel_ez = float(np.trapezoid(z_m * michel_pdf, z_m))
    assert abs(michel_norm - 1.0) < 1e-8 and abs(michel_ez - 0.35) < 1e-8

    print(f"\n[A] Blumenthal-Gould KN Kernel, Propagation & Michel Spectrum Verified:")
    print(f"    Planck err={planck_err:.2e}, Thomson err={th_err:.2e}, max K_IC mean-loss err={max(k_errs):.2e}")
    print(f"    3D Slab Image-vs-Fourier diff={slab_diff:.2e}, vectorized lambda_D max rel err={max(lam_errs):.2e}")
    print(f"    Boosted Michel spectrum: int(dN/dz)={michel_norm:.8f}, <E_e+/E_mu>={michel_ez:.6f} (65% lost to neutrinos)")

    # --- SECTION B: Part I — Theorem 1 & Multi-Metric 3D Halo LP (s-Wave, Decaying, p-Wave) ---
    print("\n[B] PART I: MODEL-INDEPENDENT & CHANNEL-DEPENDENT DARK MATTER CEILINGS")

    # B1. Theorem 1: Discrete-KN Radiative-Power Inequality across all 3 astrophysical corners
    print("  [B1] Theorem 1 (Discrete-KN Radiative-Power Inequality, E_min=20 GeV, f_eff>=0.40):")
    u_int = np.linspace(np.log(20.0), np.log(5000.0), 400)
    E_int = np.exp(u_int)
    t1_res = {}
    for lbl, rho, B_uG, Es in [("strict", 0.3, 5.0, 1120.0), ("fiducial", 0.4, 4.0, 810.0), ("favorable", 0.5, 3.0, 630.0)]:
        _, ps_int, _ = phi_ams_lis(E_int, E_s=Es)
        P_rad = float((4 * np.pi / C_CGS) * np.trapezoid(E_int * b_tot_exact(E_int, B_uG) * ps_int, u_int))
        _, ps20, _ = phi_ams_lis(20.0, E_s=Es)
        P_bsyn = float((4 * np.pi / C_CGS) * 20.0 * b_syn(20.0, B_uG) * ps20)
        P_btot = float((4 * np.pi / C_CGS) * 20.0 * b_tot_exact(20.0, B_uG) * ps20)
        P_cmb = 0.5 * (rho**2) * P_ANN_PLANCK / F_EFF_FLOOR
        f_disc = P_cmb / (P_rad + P_bsyn)
        f_cont = P_cmb / (P_rad + P_btot)
        t1_res[lbl] = (P_rad, P_rad + P_bsyn, P_rad + P_btot, P_cmb, f_disc, f_cont)
        print(f"    {lbl:9s} (rho={rho}, B={B_uG:.0f}uG, Es={Es:.0f}): "
              f"P_rad+bsyn={P_rad+P_bsyn:.4e}, P_rad+btot={P_rad+P_btot:.4e}, P_CMB={P_cmb:.4e} "
              f"-> disc={f_disc:.4f}, cont={f_cont:.4f}")
    assert 0.165 < t1_res["fiducial"][4] < 0.175 and 0.350 < t1_res["favorable"][4] < 0.365

    # B2. 3D Finite-Halo Primal-Dual LP Suite for s-Wave Annihilating DM
    P_str = 0.5 * (0.3**2) * P_ANN_PLANCK
    P_fid = 0.5 * (0.4**2) * P_ANN_PLANCK
    P_fav = 0.5 * (0.5**2) * P_ANN_PLANCK
    s_cases = [
        ("strict (NFW)",        dict(B_uG=5.0, K10=0.36, delta=0.53, L_kpc=3.7,  profile="NFW",        power=2, P_budget=P_str, E_s=1120.0)),
        ("fiducial (NFW)",      dict(B_uG=4.0, K10=0.31, delta=0.48, L_kpc=4.64, profile="NFW",        power=2, P_budget=P_fid, E_s=810.0)),
        ("fiducial (Einasto)",  dict(B_uG=4.0, K10=0.31, delta=0.48, L_kpc=4.64, profile="Einasto",    power=2, P_budget=P_fid, E_s=810.0)),
        ("fiducial (Isoth)",    dict(B_uG=4.0, K10=0.31, delta=0.48, L_kpc=4.64, profile="Isothermal", power=2, P_budget=P_fid, E_s=810.0)),
        ("fiducial (Uniform)",  dict(B_uG=4.0, K10=0.31, delta=0.48, L_kpc=4.64, profile="Uniform",    power=2, P_budget=P_fid, E_s=810.0)),
        ("favorable (Einasto)", dict(B_uG=3.0, K10=0.26, delta=0.43, L_kpc=6.0,  profile="Einasto",    power=2, P_budget=P_fav, E_s=630.0)),
    ]
    print("\n  [B2] 3D Halo Primal-Dual LP Suite for s-Wave Annihilating DM (Phi_DM <= Phi_source on [1, 1000] GeV):")
    print(f"    {'Case':20s} | {'unif[20-1000]':>13s} | {'unif[200-1000]':>14s} | {'f_N[20-1000]':>12s} | {'f_E[20-1000]':>12s} | {'f_P[20-1000]':>12s} | {'max gap':>8s}")
    s_res = {}
    for lbl, kw in s_cases:
        out = solve_dm_lp_suite(**kw, N_20_1000=300, check_duals=True)
        assert out["max_gap"] < 1e-10, f"LP duality gap too large: {out['max_gap']}"
        s_res[lbl] = out
        print(f"    {lbl:20s} | {out['u20']:13.4f} | {out['u200']:14.4f} | {out['fN']:12.4f} | {out['fE']:12.4f} | {out['fP']:12.4f} | {out['max_gap']:8.1e}")

    # Grid convergence (N=200 vs N=400)
    r_fid_200 = solve_dm_lp_suite(**s_cases[1][1], N_20_1000=200, check_duals=False)
    r_fid_400 = solve_dm_lp_suite(**s_cases[1][1], N_20_1000=400, check_duals=False)
    r_fav_200 = solve_dm_lp_suite(**s_cases[5][1], N_20_1000=200, check_duals=False)
    r_fav_400 = solve_dm_lp_suite(**s_cases[5][1], N_20_1000=400, check_duals=False)
    max_grid_diff = max(
        max(abs(r_fid_400[k] - r_fid_200[k]) / r_fid_400[k] for k in ["u20", "u200", "fN", "fE", "fP"]),
        max(abs(r_fav_400[k] - r_fav_200[k]) / r_fav_400[k] for k in ["u20", "u200", "fN", "fE", "fP"]),
    )
    assert max_grid_diff < 0.005, f"LP grid convergence > 0.5%: {max_grid_diff}"
    print(f"    Grid convergence check (N=200 vs N=400): max relative change across all 5 metrics = {max_grid_diff:.3%}")

    rfid = s_res["fiducial (NFW)"]
    rfav = s_res["favorable (Einasto)"]
    assert 0.190 < rfid["u20"] < 0.196 and 0.408 < rfav["u20"] < 0.418
    assert 0.540 < rfid["fN"] < 0.555 and 0.915 < rfav["fN"] < 0.925
    assert 0.368 < rfid["fE"] < 0.378 and 0.715 < rfav["fE"] < 0.725
    assert rfav["u200"] >= 0.590
    print(f"    Optimal injection supports (Fiducial NFW): f_N E'={rfid['supp_N'][0]:.1f} GeV (max Phi/Phi_s={rfid['maxr_N']:.3f}), "
          f"f_E E'={rfid['supp_E'][0]:.1f} GeV (max={rfid['maxr_E']:.3f}), f_P E'={rfid['supp_P'][0]:.1f} GeV")
    print(f"    Optimal injection supports (Favorable Ein): f_N E'=[{rfav['supp_N'][0]:.1f},{rfav['supp_N'][1]:.1f}] GeV (saturated), "
          f"f_E E'=[{rfav['supp_E'][0]:.1f},{rfav['supp_E'][1]:.1f}] GeV, f_P E'=[{rfav['supp_P'][0]:.1f},{rfav['supp_P'][1]:.1f}] GeV")
    print("    Guaranteed Minimum Astrophysical Primary Shares (1 - DM ceiling, s-wave):")
    print(f"      At most-constrained energy in [20,1000] GeV (1 - alpha_unif): fiducial >= {1-rfid['u20']:.4f}, favorable >= {1-rfav['u20']:.4f}")
    print(f"      At most-constrained energy in [200,1000] GeV (1 - u200)     : fiducial >= {1-rfid['u200']:.4f}, favorable >= {1-rfav['u200']:.4f}")
    print(f"      Integrated [20,1000] GeV number flux (1 - f_N)              : fiducial >= {1-rfid['fN']:.4f}, favorable >= {1-rfav['fN']:.4f}")
    print(f"      Integrated [20,1000] GeV energy flux (1 - f_E)              : fiducial >= {1-rfid['fE']:.4f}, favorable >= {1-rfav['fE']:.4f}")
    print(f"      Integrated [20,1000] GeV 3D radiative power (1 - f_P)       : fiducial >= {1-rfid['fP']:.4f}, favorable >= {1-rfav['fP']:.4f}")

    r_fid_6 = solve_dm_lp_suite(**s_cases[1][1], isrf=ISRF_FANG21_6, N_20_1000=300, check_duals=False)
    r_fav_6 = solve_dm_lp_suite(**s_cases[5][1], isrf=ISRF_FANG21_6, N_20_1000=300, check_duals=False)
    print("    Sensitivity to 6-comp Delahaye+10 / Fang+21 ISRF (u_rad=1.285 eV/cm^3):")
    print(f"      Fiducial NFW : unif[20-1000]={r_fid_6['u20']:.4f}, unif[200-1000]={r_fid_6['u200']:.4f}, "
          f"f_N={r_fid_6['fN']:.4f}, f_E={r_fid_6['fE']:.4f}, f_P={r_fid_6['fP']:.4f}")
    print(f"      Favorable Ein: unif[20-1000]={r_fav_6['u20']:.4f}, unif[200-1000]={r_fav_6['u200']:.4f}, "
          f"f_N={r_fav_6['fN']:.4f}, f_E={r_fav_6['fE']:.4f}, f_P={r_fav_6['fP']:.4f}")

    # B3. Discrete-KN vs Continuous Invariance Across ALL 5 Metrics (Homogeneous N=200)
    N_bol = 200
    Eg_b = np.geomspace(5.0, 5e4, N_bol)
    r_b = Eg_b[1] / Eg_b[0]
    Elo_b = Eg_b / np.sqrt(r_b)
    Ehi_b = Eg_b * np.sqrt(r_b)
    dE_b = Ehi_b - Elo_b
    gx4, gw4 = np.polynomial.legendre.leggauss(4)
    M_disc = np.zeros((N_bol, N_bol))
    M_cont = np.zeros((N_bol, N_bol))
    bt_b = b_tot_exact(Eg_b, 4.0)
    bs_b = b_syn(Eg_b, 4.0)
    bic_b = bt_b - bs_b
    M_disc[0, 0] = -bt_b[0] / dE_b[0]
    M_cont[0, 0] = -bt_b[0] / dE_b[0]
    for j in range(1, N_bol):
        Ej = Eg_b[j]
        M_cont[j - 1, j] = bt_b[j] / (Ej - Eg_b[j - 1])
        M_cont[j, j] = -M_cont[j - 1, j]
        lo_i = Elo_b[:j][:, None]
        hi_i = Ehi_b[:j][:, None]
        Ep_n = 0.5 * (hi_i - lo_i) * gx4[None, :] + 0.5 * (hi_i + lo_i)
        Ep_w = 0.5 * (hi_i - lo_i) * gw4[None, :]
        W_ij = np.sum(Ep_w * K_IC_diff(Ej, Ep_n.ravel()).reshape(j, 4), axis=1)
        b_sub = bs_b[j] + max(bic_b[j] - np.sum((Ej - Eg_b[:j]) * W_ij), 0.0)
        M_disc[:j, j] = W_ij
        M_disc[j - 1, j] += b_sub / (Ej - Eg_b[j - 1])
        M_disc[j, j] = -np.sum(M_disc[:j, j])
    loss_err_b = float(np.max(np.abs(np.array([np.sum((Eg_b[j] - Eg_b[:j]) * M_disc[:j, j]) for j in range(1, N_bol)]) / bt_b[1:] - 1.0)))
    col_err_b = float(np.max(np.abs(np.sum(M_disc[:, 1:], axis=0))))
    assert loss_err_b < 1e-13 and col_err_b < 1e-20
    G_disc = linalg.solve_triangular(-M_disc, np.eye(N_bol), lower=False)
    G_cont = linalg.solve_triangular(-M_cont, np.eye(N_bol), lower=False)
    m_cap = (Eg_b >= 5.0) & (Eg_b <= 1000.0)
    m_20 = (Eg_b >= 20.0) & (Eg_b <= 1000.0)
    _, ps_cap, _ = phi_ams_lis(Eg_b[m_cap])
    _, ps_20, _ = phi_ams_lis(Eg_b[m_20])
    w20_b = trapz_weights(Eg_b[m_20])
    bol_res, pts100, pts300 = [], [], []
    for Gm in [G_cont, G_disc]:
        K_cap = (C_CGS / (4 * np.pi)) * (Gm[m_cap, :] / dE_b[m_cap, None]) * P_fid / (Eg_b * F_EFF_FLOOR)[None, :]
        A_cap = K_cap / ps_cap[:, None]
        K_20 = (C_CGS / (4 * np.pi)) * (Gm[m_20, :] / dE_b[m_20, None]) * P_fid / (Eg_b * F_EFF_FLOOR)[None, :]
        A_20 = K_20 / ps_20[:, None]
        m200_20 = Eg_b[m_20] >= 200.0

        def _su(Am):
            nm, np_ = Am.shape
            co = np.zeros(np_ + 1)
            co[-1] = -1.0
            Au = np.vstack([np.hstack([-Am, np.ones((nm, 1))]),
                            np.hstack([np.ones((1, np_)), np.zeros((1, 1))]),
                            np.hstack([A_cap, np.zeros((A_cap.shape[0], 1))])])
            bu = np.concatenate([np.zeros(nm), np.ones(1), np.ones(A_cap.shape[0])])
            return float(-optimize.linprog(co, A_ub=Au, b_ub=bu, bounds=(0, None), method="highs").fun)

        Au_i = np.vstack([np.ones((1, N_bol)), A_cap])
        bu_i = np.concatenate([np.ones(1), np.ones(A_cap.shape[0])])

        def _si(wt):
            g = (w20_b * wt) @ K_20 / float(np.sum(w20_b * wt * ps_20))
            return float(-optimize.linprog(-g, A_ub=Au_i, b_ub=bu_i, bounds=(0, None), method="highs").fun)

        bol_res.append((_su(A_20), _su(A_20[m200_20]), _si(np.ones_like(ps_20)), _si(Eg_b[m_20]), _si(bt_b[m_20])))
        pts100.append(float(np.max(A_20[np.argmin(np.abs(Eg_b[m_20] - 100.0)), :])))
        pts300.append(float(np.max(A_20[np.argmin(np.abs(Eg_b[m_20] - 300.0)), :])))
    max_bol_rel = max(abs(bol_res[1][k] / bol_res[0][k] - 1.0) for k in range(5))
    assert max_bol_rel < 0.01 and pts100[1] > pts100[0] and pts300[1] > pts300[0]
    print(f"\n  [B3] Discrete-KN vs Continuous Invariance Across All 5 Metrics (Homogeneous N={N_bol}, loss_err={loss_err_b:.2e}):")
    print(f"    Continuous : u20={bol_res[0][0]:.4f}, u200={bol_res[0][1]:.4f}, fN={bol_res[0][2]:.4f}, fE={bol_res[0][3]:.4f}, fP={bol_res[0][4]:.4f}")
    print(f"    Discrete-KN: u20={bol_res[1][0]:.4f}, u200={bol_res[1][1]:.4f}, fN={bol_res[1][2]:.4f}, fE={bol_res[1][3]:.4f}, fP={bol_res[1][4]:.4f} (max diff={max_bol_rel:.2%})")
    print(f"    Single-energy peak enhancement: @100 GeV {pts100[0]:.3f}->{pts100[1]:.3f} (+{(pts100[1]/pts100[0]-1):.1%}), "
          f"@300 GeV {pts300[0]:.3f}->{pts300[1]:.3f} (+{(pts300[1]/pts300[0]-1):.1%})")

    # B4. Decaying Dark Matter:
    #     (B4a) Fixed-lifetime reference benchmarks (NOT a universal floor!)
    #     (B4b) Channel- and mass-dependent Blanco & Hooper (1811.05988, Figs. 11 & 12) + Cohen et al. (1612.05638) limits
    print("\n  [B4a] Decaying DM Fixed-Lifetime Reference Benchmarks (arbitrary Q(E')>=0, eps_e+=1, NOT a universal floor):")
    print(f"    {'Case':24s} | {'unif[20-1000]':>13s} | {'unif[200-1000]':>14s} | {'f_N[20-1000]':>12s} | {'f_E[20-1000]':>12s} | {'f_P[20-1000]':>12s} | {'max gap':>8s}")
    dec_cfg = [
        ("strict NFW",    0.3, dict(B_uG=5.0, K10=0.36, delta=0.53, L_kpc=3.7,  profile="NFW",     power=1, f_eff_floor=1.0, E_s=1120.0)),
        ("fiducial NFW",  0.4, dict(B_uG=4.0, K10=0.31, delta=0.48, L_kpc=4.64, profile="NFW",     power=1, f_eff_floor=1.0, E_s=810.0)),
        ("favorable Ein", 0.5, dict(B_uG=3.0, K10=0.26, delta=0.43, L_kpc=6.0,  profile="Einasto", power=1, f_eff_floor=1.0, E_s=630.0)),
    ]
    dec_res = {}
    for tau in [2e27, 1e28, 5e28]:
        for name_d, rho_d, kw_d in dec_cfg:
            out_d = solve_dm_lp_suite(**kw_d, P_budget=0.5 * rho_d / tau, N_20_1000=300, check_duals=True)
            assert out_d["max_gap"] < 1e-10
            dec_res[(name_d, tau)] = out_d
            lbl_d = f"{name_d} tau={tau:.0e}"
            print(f"    {lbl_d:24s} | {out_d['u20']:13.4f} | {out_d['u200']:14.4f} | {out_d['fN']:12.4f} | {out_d['fE']:12.4f} | {out_d['fP']:12.4f} | {out_d['max_gap']:8.1e}")

    print("    Decaying DM Critical Lifetimes (constant-tau reference):")
    for name_d, rho_d, kw_d in dec_cfg:
        r_ref = dec_res[(name_d, 1e28)]
        tau_100_u20 = 1e28 * r_ref["u20"]
        tau_100_u200 = 1e28 * r_ref["u200"]

        def _find_tau(metric, target):
            return 10.0**optimize.brentq(
                lambda lt: solve_dm_lp_suite(**kw_d, P_budget=0.5 * rho_d / (10.0**lt),
                                             N_20_1000=180, check_duals=False)[metric] - target,
                25.5, 29.0, xtol=1e-4
            )

        tau_50_fN = _find_tau("fN", 0.50)
        tau_50_fE = _find_tau("fE", 0.50)
        print(f"      {name_d:13s}: tau(100% unif[20-1000])<={tau_100_u20:.2e} s, tau(100% unif[200-1000])<={tau_100_u200:.2e} s | "
              f"tau(50% f_N)<={tau_50_fN:.2e} s, tau(50% f_E)<={tau_50_fE:.2e} s")

    # B4b. Channel- & Mass-Dependent Decaying DM Bounds from Blanco & Hooper (1811.05988, Figs. 11 & 12) + Cohen et al. (1612.05638)
    m_x_ee = find_tau_crossing(BH_M_LEP, BH_TAU_EE_UNCORR, 1e28)
    m_x_mu = find_tau_crossing(BH_M_LEP, BH_TAU_MUMU_UNCORR, 1e28)
    m_x_tau = find_tau_crossing(BH_M_LEP, BH_TAU_TAUTAU_UNCORR, 1e28)
    m_x_bb = find_tau_crossing(BH_M_BB, BH_TAU_BB_UNCORR, 1e28)
    assert 130.0 < m_x_ee < 150.0 and 450.0 < m_x_mu < 500.0
    assert interp_log_tau(100.0, BH_M_LEP, BH_TAU_MUMU_UNCORR) < 5e27
    print("\n  [B4b] Channel- & Mass-Dependent Decaying DM Limits (Blanco & Hooper 1811.05988 Figs. 11-12; Cohen+17 1612.05638):")
    print(f"    BH19 primary (uncorr sys) 1e28 s crossing masses: mu+mu-={m_x_mu:.1f} GeV (tau@100GeV={interp_log_tau(100.0, BH_M_LEP, BH_TAU_MUMU_UNCORR):.2e} s), "
          f"e+e-={m_x_ee:.1f} GeV (tau@100GeV={interp_log_tau(100.0, BH_M_LEP, BH_TAU_EE_UNCORR):.2e} s), tau+tau-={m_x_tau:.1f} GeV, bb={m_x_bb:.1f} GeV")
    print(f"    BH19 corr sys (Fig. 11 dashed): mu+mu- @100GeV/1TeV={interp_log_tau(100.0, BH_M_LEP, BH_TAU_MUMU_CORR):.2e}/{interp_log_tau(1000.0, BH_M_LEP, BH_TAU_MUMU_CORR):.2e} s; "
          f"e+e- @100GeV/1TeV={interp_log_tau(100.0, BH_M_LEP, BH_TAU_EE_CORR):.2e}/{interp_log_tau(1000.0, BH_M_LEP, BH_TAU_EE_CORR):.2e} s")
    print(f"    {'Channel / Limit':22s} | {'Cfg':7s} | {'1m u20':>6s} {'1m u200':>7s} {'1m fN':>6s} (m_X)   {'1m fE':>6s} || {'LP u20':>6s} {'LP u200':>7s} {'LP fN':>6s} {'LP fE':>6s} {'LP fP':>6s} | {'gap':>7s}")

    dec_ch_cfg = [
        ("fid NFW", 0.4, dict(B_uG=4.0, K10=0.31, delta=0.48, L_kpc=4.64, profile="NFW",     E_s=810.0)),
        ("fav Ein", 0.5, dict(B_uG=3.0, K10=0.26, delta=0.43, L_kpc=6.0,  profile="Einasto", E_s=630.0)),
    ]
    dec_ch_res = {}
    modes_bh = [
        ("BH19 e+e- (uncorr)",    "ee_uncorr"),
        ("BH19 mu+mu- (uncorr)",  "mumu_uncorr"),
        ("BH19 tau+tau- (kin)",   "tautau_kin"),
        ("BH19 bb (kin)",         "bb_kin"),
        ("BH19 SM-env (uncorr)",  "env_uncorr"),
        ("BH19 e+e- (corr sys)",  "ee_corr"),
        ("BH19 mu+mu- (corr)",    "mumu_corr"),
        ("BH19 SM-env (corr)",    "env_corr"),
        ("Cohen17 e+e- (IG)",     "cohen_ee"),
        ("Cohen17 mu+mu- (IG)",   "cohen_mumu"),
    ]
    for lbl_m, mode_m in modes_bh:
        for cname, rho_c, kw_c in dec_ch_cfg:
            chk_d = mode_m in ("ee_uncorr", "mumu_uncorr", "env_uncorr", "ee_corr")
            r = solve_decay_channel_mass_dep(rho_c, kw_c, mode=mode_m, N_20_1000=300, check_duals=chk_d)
            if chk_d:
                assert r["max_gap"] < 1e-7, f"Decay channel LP gap too large: {r['max_gap']}"
            dec_ch_res[(mode_m, cname)] = r
            gap_s = f"{r['max_gap']:.1e}" if chk_d else "  --   "
            print(f"    {lbl_m:22s} | {cname:7s} | {r['u20_1m']:6.4f} {r['u200_1m']:7.4f} {r['fN_1m']:6.4f} ({r['mN_1m']:4.0f}G) {r['fE_1m']:6.4f} || "
                  f"{r['u20_lp']:6.4f} {r['u200_lp']:7.4f} {r['fN_lp']:6.4f} {r['fE_lp']:6.4f} {r['fP_lp']:6.4f} | {gap_s}")

    # Assert key physical findings of Request #2
    assert dec_ch_res[("ee_uncorr", "fid NFW")]["fN_1m"] > dec_res[("fiducial NFW", 1e28)]["fN"]  # exceeds erroneous flat 1e28 cap!
    assert dec_ch_res[("env_uncorr", "fav Ein")]["fN_lp"] > 0.50   # channel-agnostic SM envelope exceeds 50% in fav corner!
    assert dec_ch_res[("ee_corr", "fid NFW")]["fN_1m"] > 0.50      # correlated-sys e+e- exceeds 50% even in fiducial NFW!
    assert dec_ch_res[("cohen_mumu", "fid NFW")]["fN_1m"] > 0.80   # Cohen+17 low-mass mu+mu- reaches >80% f_N!
    assert dec_ch_res[("ee_uncorr", "fav Ein")]["u200_lp"] < 0.05 and dec_ch_res[("mumu_uncorr", "fav Ein")]["u200_lp"] < 0.05
    assert dec_ch_res[("ee_corr", "fav Ein")]["u200_lp"] < 0.20 and dec_ch_res[("mumu_corr", "fav Ein")]["u200_lp"] < 0.15

    # 6-component Fang et al. (2021) ISRF sensitivity on primary BH19 e+e- & mu+mu-
    r_ee6_fid = solve_decay_channel_mass_dep(0.4, dec_ch_cfg[0][2], mode="ee_uncorr", isrf=ISRF_FANG21_6, N_20_1000=300, check_duals=False)
    r_ee6_fav = solve_decay_channel_mass_dep(0.5, dec_ch_cfg[1][2], mode="ee_uncorr", isrf=ISRF_FANG21_6, N_20_1000=300, check_duals=False)
    r_mu6_fid = solve_decay_channel_mass_dep(0.4, dec_ch_cfg[0][2], mode="mumu_uncorr", isrf=ISRF_FANG21_6, N_20_1000=300, check_duals=False)
    r_mu6_fav = solve_decay_channel_mass_dep(0.5, dec_ch_cfg[1][2], mode="mumu_uncorr", isrf=ISRF_FANG21_6, N_20_1000=300, check_duals=False)
    print("    6-comp Fang+21 ISRF check (BH19 primary uncorr): "
          f"e+e- 1m f_N={r_ee6_fid['fN_1m']:.4f}/{r_ee6_fav['fN_1m']:.4f} (fid/fav), "
          f"mu+mu- 1m f_N={r_mu6_fid['fN_1m']:.4f}/{r_mu6_fav['fN_1m']:.4f}")

    # Velocity-independent / p-wave halo bound for 100% uniform coverage of [20, 1000] GeV
    sv_m_nfw = (P_ANN_PLANCK / F_EFF_FLOOR) / s_res["fiducial (NFW)"]["u20"]
    sv_m_ein = (P_ANN_PLANCK / F_EFF_FLOOR) / s_res["fiducial (Einasto)"]["u20"]
    print("    Velocity-Independent / p-Wave Halo Bound (100% simultaneous coverage [20-1000 GeV]):")
    print(f"      eps_e+ * (<sv>_halo / m_chi) >= {sv_m_nfw:.3e} (NFW), >= {sv_m_ein:.3e} cm^3 s^-1 GeV^-1 (Einasto)")
    print(f"      At m=700 GeV (Einasto, eps_e+<=1): <sv>_halo >= {sv_m_ein*700:.2e} cm^3/s "
          f"({sv_m_ein*700/1.2e-26:.0f}x H.E.S.S. 2022 tau+tau- GC limit 1.2e-26)")
    print(f"      At m=1500 GeV (Einasto, eps_e+<=1): <sv>_halo >= {sv_m_ein*1500:.2e} cm^3/s "
          f"({sv_m_ein*1500/3.7e-26:.0f}x H.E.S.S. 2022 W+W- GC limit 3.7e-26)")

    # --- SECTION C: Part II — Exact Kramers-Moyal Straggling & Lv et al. (2024) Irregularity Suppression ---
    print("\n[C] PART II: KRAMERS-MOYAL KN STRAGGLING & Lv et al. (2024, 2402.15149) IRREGULARITY SUPPRESSION")
    print("  [C1] Exact Analytical Single-Cooling-Time KN Straggling Width (B=4 uG, 4-comp ISRF):")
    ir_shares = {}
    for E_t in [30.0, 100.0, 300.0, 500.0, 810.0, 1000.0]:
        bt = b_tot_exact(E_t, 4.0)
        de = D_E_KN_exact(E_t)
        de_ir = D_E_KN_exact(E_t, isrf=[ISRF_BENCH4[1]])
        de_ou = D_E_KN_exact(E_t, isrf=ISRF_BENCH4[2:])
        rms = float(np.sqrt(2.0 * de / (E_t * bt)))
        ir_shares[E_t] = float(de_ir / de)
        print(f"    E={E_t:6.1f} GeV: sqrt(2 D_E/(E b_tot)) = {rms:.3f} | "
              f"D_E shares: Opt+UV={de_ou/de:.1%}, IR(30K)={de_ir/de:.1%}, CMB={1.0-(de_ou+de_ir)/de:.1%}")
    assert ir_shares[500.0] > 0.50 and ir_shares[1000.0] > 0.75

    de6_810 = D_E_KN_exact(810.0, isrf=ISRF_FANG21_6)
    de6_1000 = D_E_KN_exact(1000.0, isrf=ISRF_FANG21_6)
    ir6_810 = D_E_KN_exact(810.0, isrf=ISRF_FANG21_6[1:3]) / de6_810
    ir6_1000 = D_E_KN_exact(1000.0, isrf=ISRF_FANG21_6[1:3]) / de6_1000
    print(f"    (6-comp Fang+21 ISRF check: FIR+MIR D_E share = {ir6_810:.1%} @810 GeV, {ir6_1000:.1%} @1000 GeV)")

    # C2. Deterministic Zero-Diffusion Comoving Discrete-KN Solver
    _, _, phi_tot_ams = phi_ams_lis(E_AMS_BINS)
    N_est = phi_tot_ams * DE_AMS
    N_est = N_est / N_est[np.argmin(np.abs(E_AMS_BINS - 30.0))] * 4500.0
    rel_err_20yr = np.sqrt(1.0 / (N_est * (20.0 / 6.5)) + 0.01**2)
    mask_hi = E_AMS_BINS >= 160.0
    Eb = E_AMS_BINS[mask_hi]
    pb = phi_tot_ams[mask_hi]
    eb = rel_err_20yr[mask_hi]

    sol_5 = build_comoving_solver(B_uG=4.0, E_min=150.0, E_max=3e4, dxi_kyr=5.0)
    assert sol_5["rel_err"] < 1e-13
    print(f"\n  [C2] Deterministic Zero-Diffusion Comoving Discrete-KN Solver (B=4 uG, dxi=5 kyr, N={sol_5['N']}, err={sol_5['rel_err']:.2e}):")
    pure_kn_ratios = []
    pure_cont_I2 = {}
    for age_kyr, pname in [(535.0, "B1055-52 (535 kyr)"), (700.0, "700 kyr pulsar"), (1000.0, "1000 kyr pulsar")]:
        for mode in ["burst", "spindown"]:
            N_det, actual_age = evolve_comoving(sol_5, age_kyr, mode=mode)
            Em = sol_5["E_mid"][::-1]
            Nm = N_det[::-1]
            b_det = np.array([np.trapezoid(np.interp(np.geomspace(EDGES_AMS[b], EDGES_AMS[b + 1], 30), Em, Nm),
                                           np.geomspace(EDGES_AMS[b], EDGES_AMS[b + 1], 30)) / DE_AMS[b]
                              for b in np.where(mask_hi)[0]])
            b_an_all, Emax_c = analytic_continuous_binned(actual_age, B_uG=4.0, mode=mode)
            b_an = b_an_all[mask_hi]
            phi_c = 0.50 * pb + (0.50 / np.max(b_an / pb)) * b_an
            phi_k = 0.50 * pb + (0.50 / np.max(b_det / pb)) * b_det
            I2_c, _, z2_c = compute_triplet_I2(Eb, phi_c, phi_c * eb)
            I2_k, _, z2_k = compute_triplet_I2(Eb, phi_k, phi_k * eb)
            r_I2 = I2_k / I2_c
            pure_kn_ratios.append(r_I2)
            pure_cont_I2[(age_kyr, mode)] = I2_c
            print(f"    {pname:18s} [{mode:8s}] Emax={Emax_c:5.1f} GeV: "
                  f"dI2_20yr(C/KN)={I2_c:5.2f}/{I2_k:5.2f} (KN/C={r_I2:.4f}) | "
                  f"max_z2(C/KN)={z2_c:5.2f}/{z2_k:5.2f} (KN/C={z2_k/z2_c:.3f})")
    assert all(0.25 < r < 0.60 for r in pure_kn_ratios)

    sol_2p5 = build_comoving_solver(B_uG=4.0, E_min=150.0, E_max=3e4, dxi_kyr=2.5)
    N_b5, _ = evolve_comoving(sol_5, 535.0, mode="burst")
    N_b25, _ = evolve_comoving(sol_2p5, 535.0, mode="burst")
    b5 = np.array([np.trapezoid(np.interp(np.geomspace(EDGES_AMS[b], EDGES_AMS[b + 1], 30), sol_5["E_mid"][::-1], N_b5[::-1]),
                                np.geomspace(EDGES_AMS[b], EDGES_AMS[b + 1], 30)) / DE_AMS[b] for b in np.where(mask_hi)[0]])
    b25 = np.array([np.trapezoid(np.interp(np.geomspace(EDGES_AMS[b], EDGES_AMS[b + 1], 30), sol_2p5["E_mid"][::-1], N_b25[::-1]),
                                 np.geomspace(EDGES_AMS[b], EDGES_AMS[b + 1], 30)) / DE_AMS[b] for b in np.where(mask_hi)[0]])
    I2_5, _, _ = compute_triplet_I2(Eb, 0.5 * pb + (0.5 / np.max(b5 / pb)) * b5, (0.5 * pb + (0.5 / np.max(b5 / pb)) * b5) * eb)
    I2_25, _, _ = compute_triplet_I2(Eb, 0.5 * pb + (0.5 / np.max(b25 / pb)) * b25, (0.5 * pb + (0.5 / np.max(b25 / pb)) * b25) * eb)
    conv_err = abs(I2_5 / I2_25 - 1.0)
    assert conv_err < 0.01
    print(f"    Comoving Grid Convergence (B1055-52 burst, dxi=5.0 vs 2.5 kyr): dI2={I2_5:.3f} vs {I2_25:.3f} (rel diff={conv_err:.2%})")

    bfield_kn_ratios = []
    for B_var in [3.0, 5.0]:
        sol_B = build_comoving_solver(B_uG=B_var, E_min=150.0, E_max=3e4, dxi_kyr=5.0)
        b_ratios = []
        for age_kyr in [535.0, 700.0, 1000.0]:
            for mode in ["burst", "spindown"]:
                N_det, actual_age = evolve_comoving(sol_B, age_kyr, mode=mode)
                Em = sol_B["E_mid"][::-1]
                Nm = N_det[::-1]
                b_det = np.array([np.trapezoid(np.interp(np.geomspace(EDGES_AMS[b], EDGES_AMS[b + 1], 30), Em, Nm),
                                               np.geomspace(EDGES_AMS[b], EDGES_AMS[b + 1], 30)) / DE_AMS[b]
                                  for b in np.where(mask_hi)[0]])
                b_an_all, _ = analytic_continuous_binned(actual_age, B_uG=B_var, mode=mode)
                b_an = b_an_all[mask_hi]
                phi_c = 0.50 * pb + (0.50 / np.max(b_an / pb)) * b_an
                phi_k = 0.50 * pb + (0.50 / np.max(b_det / pb)) * b_det
                I2_c, _, _ = compute_triplet_I2(Eb, phi_c, phi_c * eb)
                I2_k, _, _ = compute_triplet_I2(Eb, phi_k, phi_k * eb)
                b_ratios.append(I2_k / I2_c)
        bfield_kn_ratios.extend(b_ratios)
        print(f"    B={B_var:.0f} uG sensitivity (6 cases): KN/C in [{min(b_ratios):.4f}, {max(b_ratios):.4f}], median={np.median(b_ratios):.4f}")

    # C3. Feynman-Kac Subordination: Coupled Two-Zone Diffusion + Discrete-KN vs EXACT Deterministic Continuous 2-Zone
    E_tab = np.geomspace(5.0, 5e4, 80)
    y_lo = np.geomspace(1e-6, 0.5, 120)
    y_hi = 1.0 - np.geomspace(1e-6, 0.5, 120)[::-1]
    y_grid = np.concatenate([[0.0], y_lo[:-1], y_hi, [1.0]])
    y_sub = 0.5 * (y_grid[1:] - y_grid[:-1])[:, None] * gx4[None, :] + 0.5 * (y_grid[1:] + y_grid[:-1])[:, None]
    w_sub = 0.5 * (y_grid[1:] - y_grid[:-1])[:, None] * gw4[None, :]
    Lambda_irou = np.zeros(len(E_tab))
    CDF_irou = np.zeros((len(E_tab), len(y_grid)))
    for i_e, E_v in enumerate(E_tab):
        dR = E_v * K_IC_diff(E_v, (E_v * (1.0 - y_sub)).ravel(), ISRF_BENCH4[1:]).reshape(y_sub.shape)
        pr = np.sum(w_sub * dR, axis=1)
        Lambda_irou[i_e] = np.sum(pr)
        CDF_irou[i_e, 1:] = np.cumsum(pr) / max(Lambda_irou[i_e], 1e-30)

    delta_sub = 0.48
    D2_100TeV_sub = 0.31 * KPC2_MYR_TO_CM2_S * (1e5 / 10.0)**delta_sub
    D1_100TeV_sub = 4.5e27
    E_fine_s = np.geomspace(1.0, 1e6, 4000)
    u_fs = np.log(E_fine_s)
    h_fs = (E_fine_s / 1e5)**delta_sub
    b_sc_s = b_syn(E_fine_s, 4.0) + b_IC_comp(E_fine_s, ISRF_BENCH4[0])
    b_tot_s = b_tot_exact(E_fine_s, 4.0)

    def _cum(ba):
        it = E_fine_s / ba
        itau = E_fine_s * h_fs / ba
        Tc = np.zeros_like(E_fine_s)
        tauc = np.zeros_like(E_fine_s)
        Tc[:-1] = np.cumsum((0.5 * (it[:-1] + it[1:]) * np.diff(u_fs))[::-1])[::-1]
        tauc[:-1] = np.cumsum((0.5 * (itau[:-1] + itau[1:]) * np.diff(u_fs))[::-1])[::-1]
        return Tc, tauc

    T_sc_s, tau_sc_s = _cum(b_sc_s)
    T_tot_s, tau_tot_s = _cum(b_tot_s)
    tau_tab_s = np.geomspace(1e8, 1e14, 200)
    log_tau_tab_s = np.log(tau_tab_s)
    log_E_tab_s = np.log(E_tab)

    def det_cont_2z_binned(age_s_k, G_tab_s, mode):
        age_s = age_s_k * KYR_S
        out = np.zeros(len(E_AMS_BINS))
        for b in np.where(mask_hi)[0]:
            eg = np.geomspace(EDGES_AMS[b], EDGES_AMS[b + 1], 32)
            nv = np.zeros_like(eg)
            for ii, E in enumerate(eg):
                TE = float(np.interp(E, E_fine_s, T_tot_s))
                tauE = float(np.interp(E, E_fine_s, tau_tot_s))
                bE = float(np.interp(E, E_fine_s, b_tot_s))
                if mode == "burst":
                    T0 = TE - age_s
                    if T0 <= float(np.interp(3e4, E_fine_s, T_tot_s)):
                        continue
                    E0 = float(np.interp(T0, T_tot_s[::-1], E_fine_s[::-1]))
                    if E0 < 150.0 or E0 > 3e4:
                        continue
                    teff = max(tauE - float(np.interp(E0, E_fine_s, tau_tot_s)), 1e8)
                    G = float(np.interp(np.log(teff), log_tau_tab_s, G_tab_s))
                    nv[ii] = (float(np.interp(E0, E_fine_s, b_tot_s)) / bE) * (E0**(-1.7) * np.exp(-E0 / 1e4)) * G
                else:
                    T_lo = max(TE - age_s, float(np.interp(3e4, E_fine_s, T_tot_s)))
                    if T_lo >= TE:
                        continue
                    E_hi = float(np.interp(T_lo, T_tot_s[::-1], E_fine_s[::-1]))
                    if E_hi <= max(E, 150.0):
                        continue
                    ep = np.geomspace(max(E, 150.0), min(E_hi, 3e4), 100)
                    dt_prop = TE - np.interp(ep, E_fine_s, T_tot_s)
                    t_inj_kyr = np.maximum((age_s - dt_prop) / KYR_S, 0.0)
                    Lt = (1.0 + t_inj_kyr / 10.0)**(-2)
                    teff = np.maximum(tauE - np.interp(ep, E_fine_s, tau_tot_s), 1e8)
                    G = np.interp(np.log(teff), log_tau_tab_s, G_tab_s)
                    nv[ii] = (1.0 / bE) * np.trapezoid(ep * Lt * (ep**(-1.7) * np.exp(-ep / 1e4)) * G, np.log(ep))
            out[b] = np.trapezoid(nv, eg) / DE_AMS[b]
        return out[mask_hi]

    print("\n  [C3] Feynman-Kac Subordinated Coupled Two-Zone Diffusion + Discrete-KN (r_h=40 pc, N=400k, exact det. cont. baseline):")
    fk_kn_ratios = []
    cumul_2z_ratios = []
    for lbl_fk, d_pc_s, age_s_k in [("B1055-52-like (d=250pc, 535kyr)", 250.0, 535.0),
                                    ("700kyr PSR    (d=300pc, 700kyr)", 300.0, 700.0)]:
        G_tab_s = np.array([two_zone_G_and_dGdr(d_pc_s, tv, 40.0, D1_100TeV_sub, D2_100TeV_sub, M_talbot=28)[0]
                            for tv in tau_tab_s])
        for mode_fk in ["burst", "spindown"]:
            Nc_ex = det_cont_2z_binned(age_s_k, G_tab_s, mode_fk)
            ph_c = 0.50 * pb + (0.50 / np.max(Nc_ex / pb)) * Nc_ex
            I2c_fk, _, z2c_fk = compute_triplet_I2(Eb, ph_c, ph_c * eb)

            rng = np.random.default_rng(123)
            N_p = 400000
            g1 = 1.0 - 1.7
            uE = (np.arange(N_p) + rng.random(N_p)) / N_p
            rng.shuffle(uE)
            E0 = (150.0**g1 + uE * (3e4**g1 - 150.0**g1))**(1.0 / g1)
            w0 = np.exp(-E0 / 1e4)
            if mode_fk == "burst":
                dt_all = np.full(N_p, age_s_k * KYR_S)
            else:
                p_exp = 1.3
                a_exp = p_exp - 1.0
                cmax = 1.0 - (1.0 + age_s_k / 10.0)**(-a_exp)
                ut = (np.arange(N_p) + rng.random(N_p)) / N_p
                t_inj = 10.0 * ((1.0 - ut * cmax)**(-1.0 / a_exp) - 1.0)
                w0 = w0 * (1.0 + t_inj / 10.0)**(-(2.0 - p_exp))
                dt_all = (age_s_k - t_inj) * KYR_S
            Ek = E0.copy()
            tr = dt_all.copy()
            ta = np.zeros(N_p)
            Lm = float(np.max(Lambda_irou)) * 1.05
            alive = tr > 0.0
            while np.any(alive):
                ix = np.where(alive)[0]
                dt = rng.exponential(1.0 / Lm, size=len(ix))
                hit = dt < tr[ix]
                step = np.where(hit, dt, tr[ix])
                Ta = np.interp(Ek[ix], E_fine_s, T_sc_s)
                taua = np.interp(Ek[ix], E_fine_s, tau_sc_s)
                Es = np.interp(Ta + step, T_sc_s[::-1], E_fine_s[::-1])
                ta[ix] += np.maximum(np.interp(Es, E_fine_s, tau_sc_s) - taua, 0.0)
                ts = tr[ix] - step
                chk = hit & (Es > 100.0)
                if np.any(chk):
                    ci = np.where(chk)[0]
                    acc = rng.random(len(ci)) < (np.interp(np.log(Es[ci]), log_E_tab_s, Lambda_irou) / Lm)
                    if np.any(acc):
                        al = ci[acc]
                        Ea = Es[al]
                        pos = np.clip(np.searchsorted(log_E_tab_s, np.log(Ea)) - 1, 0, len(E_tab) - 2)
                        uy = rng.random(len(Ea))
                        yd = np.empty(len(Ea))
                        for p in np.unique(pos):
                            m = (pos == p)
                            yd[m] = np.interp(uy[m], CDF_irou[p], y_grid)
                        Es[al] = Ea * (1.0 - yd)
                Ek[ix] = Es
                tr[ix] = np.where(hit & (Es > 100.0), ts, 0.0)
                alive = tr > 0.0
            wk = w0 * np.interp(np.log(np.maximum(ta, 1e8)), log_tau_tab_s, G_tab_s)
            Nk = (np.histogram(Ek, bins=EDGES_AMS, weights=wk)[0] / DE_AMS)[mask_hi]
            ph_k = 0.50 * pb + (0.50 / np.max(Nk / pb)) * Nk
            I2k_fk, _, z2k_fk = compute_triplet_I2(Eb, ph_k, ph_k * eb)
            r_fk = I2k_fk / I2c_fk
            r_cum = I2k_fk / pure_cont_I2[(age_s_k, mode_fk)]
            fk_kn_ratios.append(r_fk)
            cumul_2z_ratios.append(r_cum)
            assert I2k_fk < I2c_fk and I2k_fk < 1.0
            print(f"    {lbl_fk} [{mode_fk:8s}]: dI2_20yr(C_2z/KN_2z)={I2c_fk:.3f}/{I2k_fk:.3f} "
                  f"(KN/C_2z={r_fk:.4f}, vs 1z-C={r_cum:.4f}) | max_z2={z2c_fk:.2f}/{z2k_fk:.2f}")

    # C4. Non-Central Chi-Square 20-year AMS-02 3-sigma Detection Rate (ZERO hand-set ratios)
    all_b4_kn_ratios = pure_kn_ratios + fk_kn_ratios
    all_b345_kn_ratios = all_b4_kn_ratios + bfield_kn_ratios
    R_pure_min, R_pure_med, R_pure_max = min(pure_kn_ratios), float(np.median(pure_kn_ratios)), max(pure_kn_ratios)
    R_fk_min, R_fk_max = min(fk_kn_ratios), max(fk_kn_ratios)
    R_b4_min, R_b4_med, R_b4_max = min(all_b4_kn_ratios), float(np.median(all_b4_kn_ratios)), max(all_b4_kn_ratios)
    R_allB_min, R_allB_max = min(all_b345_kn_ratios), max(all_b345_kn_ratios)
    R_cum_min, R_cum_max = min(cumul_2z_ratios), max(cumul_2z_ratios)

    p_3sig = stats.norm.sf(3.0)
    print(f"\n  [C4] Non-Central Chi-Square 20-yr AMS-02 3-sigma Detection Rate (baseline 71%, ZERO hand-set ratios):")
    print(f"    Computed ratio ranges:")
    print(f"      Pure-cooling KN/C (B=4 uG, 6 cases)      : [{R_pure_min:.4f}, {R_pure_max:.4f}] (median={R_pure_med:.4f})")
    print(f"      Two-zone KN/C     (B=4 uG, 4 cases)      : [{R_fk_min:.4f}, {R_fk_max:.4f}]")
    print(f"      All B=4 uG KN/C   (10 cases combined)    : [{R_b4_min:.4f}, {R_b4_max:.4f}] (median={R_b4_med:.4f})")
    print(f"      Full B in [3,5] uG + 2z KN/C (22 cases)  : [{R_allB_min:.4f}, {R_allB_max:.4f}]")
    print(f"      Cumulative 2z+KN vs 1z-C (4 matched)     : [{R_cum_min:.4f}, {R_cum_max:.4f}]")

    det_summary = {}
    for k_dof in [12, 18, 25, 38]:
        th = stats.chi2.isf(p_3sig, df=k_dof)
        lam71 = optimize.brentq(lambda lam: stats.ncx2.sf(th, df=k_dof, nc=lam) - 0.71, 0.1, 200.0)
        p_b4_lo = float(stats.ncx2.sf(th, df=k_dof, nc=R_b4_min * lam71))
        p_pure_hi = float(stats.ncx2.sf(th, df=k_dof, nc=R_pure_max * lam71))
        p_b4_med = float(stats.ncx2.sf(th, df=k_dof, nc=R_b4_med * lam71))
        p_b4_hi = float(stats.ncx2.sf(th, df=k_dof, nc=R_b4_max * lam71))
        p_allB_hi = float(stats.ncx2.sf(th, df=k_dof, nc=R_allB_max * lam71))
        p_cum_lo = float(stats.ncx2.sf(th, df=k_dof, nc=R_cum_min * lam71))
        p_cum_hi = float(stats.ncx2.sf(th, df=k_dof, nc=R_cum_max * lam71))
        det_summary[k_dof] = (lam71, p_b4_lo, p_pure_hi, p_b4_med, p_b4_hi, p_allB_hi, p_cum_lo, p_cum_hi)
        print(f"    dof={k_dof:2d} (lam_cont={lam71:5.2f}): "
              f"pure-KN [{p_b4_lo:4.1%}, {p_pure_hi:4.1%}] | "
              f"all B=4 KN/C [{p_b4_lo:4.1%}, {p_b4_hi:4.1%}] (med {p_b4_med:4.1%}) | "
              f"B=5 max {p_allB_hi:4.1%} | 2z+KN cum [{p_cum_lo:4.1%}, {p_cum_hi:4.1%}]")
    assert 0.040 < det_summary[38][1] < 0.055 and 0.330 < det_summary[12][4] < 0.370

    # --- SECTION D: Part III — Two-Zone Diffusion Verification & Joint Multi-Messenger Fit ---
    print("\n[D] PART III: TWO-ZONE PULSAR HALOS, H.E.S.S. 2024 Eq.(1) CEILING, & JOINT AMS-02 MIXTURE FIT")
    D2_chk = 1.0e29
    D1_chk = 1.0e27
    tau_chk = 200.0 * KYR_S
    G1z_t, dG1z_t = two_zone_G_and_dGdr(250.0, tau_chk, 50.0, D2_chk, D2_chk)
    D2_pc = D2_chk / PC2_S_TO_CM2_S
    G1z_ex = (4 * np.pi * D2_pc * tau_chk)**(-1.5) * np.exp(-250.0**2 / (4 * D2_pc * tau_chk))
    dG1z_ex = G1z_ex * (-250.0 / (2 * D2_pc * tau_chk))
    err_1z = max(abs(G1z_t / G1z_ex - 1.0), abs(dG1z_t / dG1z_ex - 1.0))
    G2z_t, _ = two_zone_G_and_dGdr(250.0, tau_chk, 50.0, D1_chk, D2_chk)
    G2z_cn = crank_nicolson_twozone(250.0, tau_chk, 50.0, D1_chk, D2_chk)
    err_2z = abs(G2z_t / G2z_cn - 1.0)
    assert err_1z < 1e-9 and err_2z < 1e-3
    print(f"  Two-Zone Talbot Inversion Verified: 1-zone rel_err={err_1z:.2e}, "
          f"2-zone (D1=D2/100) vs Crank-Nicolson PDE rel_diff={err_2z:.2e}")

    delta_fid = 0.48
    D2_10 = 0.31 * KPC2_MYR_TO_CM2_S
    D2_100TeV = D2_10 * (1e5 / 10.0)**delta_fid
    E_f = np.geomspace(1.0, 1e6, 5000)
    u_f = np.log(E_f)
    b_f = b_tot_exact(E_f, 4.0)
    h_f = (E_f / 1e5)**delta_fid
    T_cum = np.zeros_like(E_f)
    tau_cum = np.zeros_like(E_f)
    T_cum[:-1] = np.cumsum((0.5 * (E_f[:-1] / b_f[:-1] + E_f[1:] / b_f[1:]) * np.diff(u_f))[::-1])[::-1]
    tau_cum[:-1] = np.cumsum((0.5 * (E_f[:-1] * h_f[:-1] / b_f[:-1] + E_f[1:] * h_f[1:] / b_f[1:]) * np.diff(u_f))[::-1])[::-1]

    def psr_template(E_arr, d_pc, tc_kyr, edot, d1, rh_pc, gamma_inj=1.7, tau0_kyr=10.0, E_cut=1e5):
        t_age_s = max(tc_kyr - tau0_kyr, 1.0) * KYR_S
        tau0_s = tau0_kyr * KYR_S
        L0 = (edot / GEV_TO_ERG) * (tc_kyr / tau0_kyr)**2
        eg = np.geomspace(0.1, 1e6, 2000)
        nQ = np.trapezoid(eg**2 * eg**(-gamma_inj) * np.exp(-eg / E_cut), np.log(eg))
        dt_e = np.concatenate([[0.0], np.geomspace(1e-4 * t_age_s, t_age_s, 50)])
        dt_m = 0.5 * (dt_e[:-1] + dt_e[1:])
        dt_w = np.diff(dt_e)
        Lt = L0 / (1.0 + (t_age_s - dt_m) / tau0_s)**2
        ph = np.zeros(len(E_arr))
        dph = np.zeros(len(E_arr))
        ba = b_tot_exact(E_arr, 4.0)
        for i, E in enumerate(E_arr):
            TE = float(np.interp(E, E_f, T_cum))
            tauE = float(np.interp(E, E_f, tau_cum))
            sv = 0.0
            dsv = 0.0
            for k in range(len(dt_m)):
                T0 = TE - dt_m[k]
                if T0 <= 0:
                    continue
                E0 = float(np.interp(T0, T_cum[::-1], E_f[::-1]))
                if E0 > 9e5:
                    continue
                teff = tauE - float(np.interp(E0, E_f, tau_cum))
                if teff <= 0:
                    continue
                if rh_pc <= 0.0:
                    D2p = D2_100TeV / PC2_S_TO_CM2_S
                    G = (4 * np.pi * D2p * teff)**(-1.5) * np.exp(-d_pc**2 / (4 * D2p * teff))
                    dG = G * (-d_pc / (2 * D2p * teff))
                else:
                    G, dG = two_zone_G_and_dGdr(d_pc, teff, rh_pc, d1, D2_100TeV, M_talbot=28)
                if G <= 0:
                    continue
                wt = dt_w[k] * (float(np.interp(E0, E_f, b_f)) / ba[i]) * 0.5 * Lt[k] * (E0**(-gamma_inj) * np.exp(-E0 / E_cut) / nQ)
                sv += wt * (G / PC_CM**3)
                dsv += wt * (dG / PC_CM**3)
            ph[i] = (C_CGS / (4 * np.pi)) * sv
            dph[i] = (C_CGS / (4 * np.pi)) * dsv
        return ph, dph

    E_diag = np.array([300.0, 810.0, 2000.0, 5000.0, 10000.0])
    _, ps_diag, _ = phi_ams_lis(E_diag)
    phi_hess_diag = phi_hess_2024(E_diag[2:])
    gem_1z, _ = psr_template(E_diag, 250.0, 342.0, 3.25e34, 4.5e27, 0.0)
    gem_50, _ = psr_template(E_diag, 250.0, 342.0, 3.25e34, 4.5e27, 50.0)
    gem_70, _ = psr_template(E_diag, 250.0, 342.0, 3.25e34, 4.5e27, 70.0)
    enh_810 = gem_50[1] / gem_1z[1]
    sup_hess_50 = np.max(2 * 0.10 * gem_1z[2:] / phi_hess_diag) / np.max(2 * 0.10 * gem_50[2:] / phi_hess_diag)
    sup_hess_70 = np.max(2 * 0.10 * gem_1z[2:] / phi_hess_diag) / np.max(2 * 0.10 * gem_70[2:] / phi_hess_diag)
    assert enh_810 > 4.0 and sup_hess_50 > 4.5 and sup_hess_70 > 25.0
    print(f"  Geminga Double-Edged Two-Zone Filtering (eta=0.10, D1(100TeV)=4.5e27 cm^2/s, H.E.S.S. 2024 Eq.1):")
    print(f"    r_h=50 pc vs 1-zone: 810 GeV AMS-02 flux ENHANCED {enh_810:.2f}x ({0.10*gem_1z[1]/ps_diag[1]:.3f}->{0.10*gem_50[1]/ps_diag[1]:.3f}), "
          f"2-10 TeV H.E.S.S. ratio SUPPRESSED {sup_hess_50:.2f}x ({np.max(2*0.10*gem_1z[2:]/phi_hess_diag):.3f}->{np.max(2*0.10*gem_50[2:]/phi_hess_diag):.3f})")
    print(f"    r_h=70 pc vs 1-zone: 810 GeV AMS-02 flux ENHANCED {gem_70[1]/gem_1z[1]:.2f}x, "
          f"2-10 TeV H.E.S.S. ratio SUPPRESSED {sup_hess_70:.1f}x")

    def galactic_pwn_disk(E_arr, gamma_bg, E_cut_bg, L_kpc=4.64, h_disk=0.1):
        out = np.zeros(len(E_arr))
        for i, E in enumerate(E_arr):
            eg = np.geomspace(E, 5e4, 200)
            q = eg**(-gamma_bg) * np.exp(-eg / E_cut_bg)
            lam_kpc = np.sqrt(np.maximum(4.0 * D2_100TeV * (float(np.interp(E, E_f, tau_cum)) - np.interp(eg, E_f, tau_cum)), 1e34)) / KPC_CM
            s2 = lam_kpc**2 + 2.0 * h_disk**2
            gz = sum((1.0 if n % 2 == 0 else -1.0) * np.exp(-(2.0 * n * L_kpc)**2 / s2) / np.sqrt(np.pi * s2) for n in range(-4, 5))
            out[i] = (1.0 / b_tot_exact(E, 4.0)) * np.trapezoid(eg * q * gz, np.log(eg))
        return out / (out[np.argmin(np.abs(E_arr - 100.0))] * 1e5)

    E_fit = np.geomspace(10.0, 1000.0, 45)
    E_ext = np.concatenate([E_fit, np.array([2000.0, 5000.0, 10000.0])])
    phi_d_fit, phi_s_fit, phi_tot_fit = phi_ams_lis(E_fit)
    p_gem, dp_gem = psr_template(E_ext, 250.0, 342.0, 3.25e34, 4.5e27, 50.0, gamma_inj=1.7)
    p_mon, dp_mon = psr_template(E_ext, 288.0, 111.0, 3.80e34, 3.2e27, 45.0, gamma_inj=1.7)
    p_b10, dp_b10 = psr_template(E_ext, 250.0, 535.0, 3.00e34, 4.5e27, 45.0, gamma_inj=1.7)

    def fit_obj(params):
        p_bg = galactic_pwn_disk(E_ext, params[0], np.exp(params[1]))
        X = np.column_stack([p_gem[:45], p_mon[:45], p_b10[:45], p_bg[:45]])
        return optimize.lsq_linear(X / phi_s_fit[:, None], np.ones(45),
                                   bounds=([0.05, 0.05, 0.05, 0.0], [0.25, 0.25, 0.25, np.inf])).cost

    opt = optimize.minimize(fit_obj, [1.80, np.log(1020.0)], bounds=[(1.3, 2.3), (np.log(400.0), np.log(1e4))])
    g_bg_opt, Ec_bg_opt = float(opt.x[0]), float(np.exp(opt.x[1]))
    p_bg = galactic_pwn_disk(E_ext, g_bg_opt, Ec_bg_opt)
    X = np.column_stack([p_gem[:45], p_mon[:45], p_b10[:45], p_bg[:45]])
    res_ls = optimize.lsq_linear(X / phi_s_fit[:, None], np.ones(45),
                                 bounds=([0.05, 0.05, 0.05, 0.0], [0.25, 0.25, 0.25, np.inf]))
    egem, emon, eb10, cbg = res_ls.x
    phi_prim = egem * p_gem + emon * p_mon + eb10 * p_b10 + cbg * p_bg
    phi_tot_m = phi_d_fit + phi_prim[:45]
    rms_res = float(np.sqrt(np.mean((phi_tot_m / phi_tot_fit - 1.0)**2)))
    max_res = float(np.max(np.abs(phi_tot_m / phi_tot_fit - 1.0)))
    phi_h = phi_hess_2024(E_ext[45:])
    hess_max = float(np.max((2.0 * phi_prim[45:]) / phi_h))
    gem_1TeV_share = float((egem * p_gem[44]) / phi_tot_m[44])

    dips = []
    for E_d in [20.0, 100.0, 300.0, 810.0]:
        idx = int(np.argmin(np.abs(E_fit - E_d)))
        D2_E = D2_10 * (E_fit[idx] / 10.0)**delta_fid
        gsum = (egem * abs(dp_gem[idx]) + emon * abs(dp_mon[idx]) + eb10 * abs(dp_b10[idx])) / PC_CM
        dips.append((float(E_fit[idx]), float((3.0 * D2_E / C_CGS) * gsum / phi_tot_m[idx])))

    assert rms_res < 0.01 and max_res < 0.02
    assert hess_max < 1.0 and gem_1TeV_share < 0.20
    assert all(d < AMS_DIPOLE_LIM for _, d in dips)
    print("  Joint Secondary + Two-Zone Local Pulsars + Galactic PWN Fit [10-1000 GeV]:")
    print(f"    eta_Gem={egem:.3f}, eta_Mon={emon:.3f}, eta_B1055={eb10:.3f} | "
          f"GalPWN gamma_bg={g_bg_opt:.3f}, E_cut={Ec_bg_opt:.0f} GeV")
    print(f"    AMS-02 flux residual: RMS={rms_res:.2%}, max={max_res:.2%} | "
          f"Geminga share @1 TeV={gem_1TeV_share:.1%} (<=20% Di Mauro+19)")
    print(f"    H.E.S.S. 2024 (2-10 TeV, Eq.1) max (e++e-)/HESS = {hess_max:.3f} (<1.0 PASS)")
    print("    Dipole anisotropy upper bound (<0.019 PASS): " +
          ", ".join([f"@{e:.0f}GeV={d:.4f}" for e, d in dips]))

    P_pair_ams = 2.0 * t1_res["fiducial"][2]
    V_halo = np.pi * (12.0 * KPC_CM)**2 * (2.0 * 4.64 * KPC_CM)
    P_psr_gal = ((1.0 / (50.0 * YR_S)) * 0.10 * (1e49 / GEV_TO_ERG)) / V_halo
    print(f"  Global Galactic PWN Energy Budget: P_PSR/P_AMS = {P_psr_gal/P_pair_ams:.2f} "
          f"(only eta_eff={0.10*P_pair_ams/P_psr_gal:.2%} needed above 20 GeV)")

    print("\n" + "=" * 94)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY! Total runtime: {time.time()-t_start:.1f}s")
    print("=" * 94)


if __name__ == "__main__":
    main()
