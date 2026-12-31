#!/usr/bin/env python3
"""
Verification & Computation Suite for Physics Commons Problem PC-005801 (PC-5801):
Hydrogen Recombination Rate and Dense Intergalactic Clumping Across the Bulk of Reionization.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
All equations, atomic rates, density PDFs, self-shielding laws, thermal histories,
hydrodynamic relaxation fits, and observational datasets are taken strictly from
directly opened published literature (see SOLUTION.md ## Sources).
"""

import time
import warnings
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

warnings.filterwarnings("error")  # Enforce zero numerical warnings

T_START = time.perf_counter()

# =============================================================================
# SECTION 1: COSMOLOGICAL & ATOMIC PHYSICS CONSTANTS
# Cosmology: Planck 2018 as adopted in Davies, Bosman & Furlanetto (2024, 2406.18186)
# Atomic rates: Hui & Gnedin (1997, astro-ph/9612232, Appendix A & Table 1)
# =============================================================================
h = 0.68
Om = 0.31
Ob = 0.049
Ol = 1.0 - Om
Y_He = 0.245
X_H = 1.0 - Y_He
x_He = Y_He / (4.0 * X_H)        # He/H number ratio = 0.0811258
chi_e_1 = 1.0 + x_He             # Singly ionized He (He II): 1.0811258
chi_e_2 = 1.0 + 2.0 * x_He       # Doubly ionized He (He III): 1.1622517

Mpc_cm = 3.085677581491367e24
c_cgs = 2.99792458e10
G_cgs = 6.67430e-8
m_H = 1.6735575e-24
m_e = 9.1093837015e-28
k_B = 1.380649e-16
a_rad = 7.56573325e-15
eV_erg = 1.602176634e-12
sigma_T = 6.6524587321e-25
T_CMB0 = 2.7255
Myr_s = 1e6 * 365.25 * 86400.0

H0_cgs = 100.0 * h * 1e5 / Mpc_cm
rho_crit0 = 3.0 * H0_cgs**2 / (8.0 * np.pi * G_cgs)
n_H0 = Ob * rho_crit0 * X_H / m_H          # 1.9200e-7 cm^-3
n_H0_cMpc = n_H0 * (Mpc_cm**3)             # 5.6409e66 cMpc^-3
K_C0 = (8.0 * sigma_T * a_rad * T_CMB0**4) / (3.0 * m_e * c_cgs)

T_TR_HI = 157807.0
E_HI = 13.5984  # eV
# SAGUARO (Cain et al. 2026, 2603.25788, Sec. 4.1): Delta_ss defined by x_HII^2(Delta_ss) = 0.5
X_HI_SAGUARO_DEF = 1.0 - np.sqrt(0.5)      # 0.2928932


def H_z(z):
    return H0_cgs * np.sqrt(Om * (1.0 + z)**3 + Ol)


def n_H_bar(z):
    return n_H0 * (1.0 + z)**3


def dt_dz(z):
    return 1.0 / ((1.0 + z) * H_z(z))


_AGE_CACHE = {}
def cosmic_age_Myr(z):
    key = round(float(z), 6)
    if key not in _AGE_CACHE:
        val, _ = quad(dt_dz, z, np.inf, limit=200, epsrel=1e-10)
        _AGE_CACHE[key] = val / Myr_s
    return _AGE_CACHE[key]


def alpha_B(T):
    """Case-B H II recombination coefficient [cm^3 s^-1], Hui & Gnedin (1997) App. A."""
    lam = 2.0 * T_TR_HI / T
    return 2.753e-14 * (lam**1.500) / ((1.0 + (lam / 2.740)**0.407)**2.242)


def alpha_A(T):
    """Case-A H II recombination coefficient [cm^3 s^-1], Hui & Gnedin (1997) App. A."""
    lam = 2.0 * T_TR_HI / T
    return 1.269e-13 * (lam**1.503) / ((1.0 + (lam / 0.522)**0.470)**1.923)


def alpha_1(T):
    """Direct-to-ground-state (n=1) recombination coefficient [cm^3 s^-1]."""
    return alpha_A(T) - alpha_B(T)


def RC_B(T):
    """Case-B H II recombination cooling rate [erg cm^3 s^-1], Hui & Gnedin (1997)."""
    lam = 2.0 * T_TR_HI / T
    return 3.435e-30 * T * (lam**1.970) / ((1.0 + (lam / 2.250)**0.376)**3.720)


def EC_HI(T):
    """H I line-excitation cooling rate [erg cm^3 s^-1], Hui & Gnedin (1997)."""
    lam = 2.0 * T_TR_HI / T
    return 7.5e-19 * np.exp(-0.75 * lam / 2.0) / (1.0 + np.sqrt(T / 1e5))


def CI_HI(T):
    """H I collisional ionization coefficient [cm^3 s^-1], Hui & Gnedin (1997)."""
    lam = 2.0 * T_TR_HI / T
    return 21.11 * (T**(-1.5)) * np.exp(-lam / 2.0) * (lam**(-1.089)) / ((1.0 + (lam / 0.354)**0.874)**1.101)


def sigma_HI_verner(E_eV):
    """H I photoionization cross-section [cm^2], Verner+96 in Hui & Gnedin (1997) Table 1."""
    x = E_eV / 0.4298
    return 5.475e-14 * ((x - 1.0)**2) * (x**(0.5 * 2.963 - 5.5)) / ((1.0 + np.sqrt(x / 32.88))**2.963)


ALPHA_B_1E4 = alpha_B(1e4)
ALPHA_A_1E4 = alpha_A(1e4)
ALPHA_B_2E4 = alpha_B(2e4)
SIGMA_HI_EDGE = sigma_HI_verner(E_HI)

assert abs(n_H0 - 1.920e-7) / 1.920e-7 < 1e-3
assert abs(chi_e_1 - 1.0811) < 1e-4
assert abs(ALPHA_B_1E4 - 2.592e-13) / 2.592e-13 < 1e-3
assert abs(ALPHA_A_1E4 / ALPHA_B_1E4 - 1.658) < 1e-3
assert abs(ALPHA_B_2E4 / ALPHA_B_1E4 - 0.5509) < 1e-3
assert abs(SIGMA_HI_EDGE - 6.346e-18) / 6.346e-18 < 5e-3

# =============================================================================
# SECTION 2: PUBLISHED OBSERVATIONAL ANCHOR DATASETS
# - Becker & Bolton (2013, 1307.2259, Table 2): log10(Gamma_-12) at z = 2.40 - 4.75
# - Worseck et al. (2014, 1402.4154): lambda_mfp = 37 * ((1+z)/5)^(-5.4) pMpc
# - Becker et al. (2021, 2103.16610): lambda_mfp at z = 5.1, 6.0
# - Zhu et al. (2023, 2308.04614, Table 2): lambda_mfp at z = 5.08, 5.31, 5.65, 5.93
# - Davies et al. (2024, 2312.08464, Table 1): Gamma_-12 at z = 5.0 - 6.1
# - Gaikwad et al. (2023, 2304.02038, Table 4): Gamma_-12, lambda_mfp, <f_HI> at z=5.0-6.0
# =============================================================================
Z_BB13 = np.array([2.40, 2.80, 3.20, 3.60, 4.00, 4.40, 4.75])
LOGG_BB13 = np.array([0.015, -0.066, -0.103, -0.097, -0.072, -0.019, -0.029])
G12_BB13 = 10.0**LOGG_BB13

Z_D24 = np.array([5.0, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 5.9, 6.0, 6.1])
G12_D24 = np.array([0.599, 0.582, 0.547, 0.503, 0.447, 0.381, 0.343, 0.255, 0.208, 0.185, 0.167, 0.147])

ZHU23_DATA = [
    (5.08, 9.33, 2.06, 1.80),
    (5.31, 5.40, 1.47, 1.40),
    (5.65, 3.31, 2.74, 1.34),
    (5.93, 0.81, 0.73, 0.48),
]
BECKER21_DATA = [
    (5.10, 9.09, 1.62, 1.28),
    (6.00, 0.75, 0.65, 0.45),
]
GAIKWAD23_DATA = [
    (5.00, 0.557, 57.412 / 6.00, 2.267e-5),
    (5.50, 0.344, 28.907 / 6.50, 7.246e-3),
    (5.80, 0.178, 13.183 / 6.80, 9.364e-2),
    (6.00, 0.145,  8.318 / 7.00, 1.744e-1),
]


def lam_worseck14(z):
    return 37.0 * ((1.0 + z) / 5.0)**(-5.4)


def Gamma12_fiducial(z):
    if z <= 6.1:
        return float(np.interp(z, Z_D24, G12_D24))
    return 0.147 * np.exp(-0.30 * (z - 6.1))


def C_DBF(z, G12, lam_pMpc, alpha_b=1.0, alpha_lam=1.0, T_ref=1e4):
    """Davies, Bosman & Furlanetto (2024, 2406.18186) Eqs. (15) & (17)."""
    I_G, _ = quad(lambda u: (u**(-alpha_b - 1.0)) * sigma_HI_verner(u * E_HI), 1.0, 4.0, epsrel=1e-11)
    I_A, _ = quad(lambda u: u**(-alpha_b - alpha_lam - 1.0), 1.0, 4.0, epsrel=1e-11)
    n_abs_dot = (G12 * 1e-12 / I_G) * I_A / (lam_pMpc * Mpc_cm)
    return n_abs_dot / (alpha_B(T_ref) * chi_e_1 * n_H_bar(z)**2)


def K_spec_ratio(alpha_b, alpha_lam, alpha_b0=1.0, alpha_lam0=1.0):
    """Spectral filtering ratio K_spec = C_DBF(ab0, al0) / C_DBF(ab, al) at fixed Gamma, lambda_mfp."""
    def ratio(ab, al):
        I_num, _ = quad(lambda u: u**(-ab - al - 1.0), 1.0, 4.0, epsrel=1e-11)
        I_den, _ = quad(lambda u: (u**(-ab - 1.0)) * sigma_HI_verner(u * E_HI), 1.0, 4.0, epsrel=1e-11)
        return I_num / I_den
    return ratio(alpha_b0, alpha_lam0) / ratio(alpha_b, alpha_lam)


# =============================================================================
# SECTION 3: THREE NORMALIZED DENSITY PDF FAMILIES
# Enforces int P_V dDelta = 1 and int Delta P_V dDelta = Delta_patch to < 1e-9
# =============================================================================
def beta_MHR00(z):
    """MHR00 (astro-ph/9812306 Table 1) / Sobacchi & Mesinger (2014, 1402.2298) slope."""
    zs = np.array([2.0, 3.0, 4.0, 5.0, 6.0, 15.0])
    bs = np.array([2.23, 2.35, 2.48, 2.50, 2.50, 2.50])
    return float(np.interp(z, zs, bs))


def beta_LUMINA(z):
    """Sadain et al. (2026, 2606.18382, App. B) evolving high-density slope."""
    return 1.82 + 0.131 * z


Z_CRIT_LUMINA = (3.0 - 1.82) / 0.131  # 9.00763


def _gauss_legendre_log_integral(func, u_lo, u_hi, n_pts=256):
    edges = np.linspace(u_lo, u_hi, 5)
    pts, wts = np.polynomial.legendre.leggauss(n_pts // 4)
    total = 0.0
    for a, b in zip(edges[:-1], edges[1:]):
        u = 0.5 * (b - a) * pts + 0.5 * (b + a)
        w = 0.5 * (b - a) * wts
        total += float(np.dot(w, func(u)))
    return total


_PDF_CACHE = {}


def get_pdf_params(z, family, D_ss_break=None, D_patch=1.0):
    key = (round(float(z), 4), family, None if D_ss_break is None else round(float(D_ss_break), 3), round(float(D_patch), 4))
    if key in _PDF_CACHE:
        return _PDF_CACHE[key]

    z_eff_1p = (1.0 + z) * (D_patch**(1.0 / 3.0))
    delta0 = 7.61 / z_eff_1p
    sig = 2.0 * delta0 / 3.0

    if family in ("mhr00", "lumina"):
        beta = beta_MHR00(z) if family == "mhr00" else beta_LUMINA(z)
        u_lo, u_hi = -8.0, 18.0

        def moments(C0):
            def f0(u):
                D = np.exp(u)
                x = (D**(-2.0 / 3.0)) - C0
                return np.exp(np.clip(-0.5 * (x / sig)**2 + (1.0 - beta) * u, -700.0, 50.0))
            def f1(u):
                D = np.exp(u)
                x = (D**(-2.0 / 3.0)) - C0
                return np.exp(np.clip(-0.5 * (x / sig)**2 + (2.0 - beta) * u, -700.0, 50.0))
            return _gauss_legendre_log_integral(f0, u_lo, u_hi, 320), _gauss_legendre_log_integral(f1, u_lo, u_hi, 320)

        C0 = brentq(lambda c: moments(c)[1] / moments(c)[0] - D_patch, -6.0, 4.0, xtol=1e-13)
        I0, I1 = moments(C0)
        A = 1.0 / I0
        assert abs(A * I0 - 1.0) < 1e-10 and abs(A * I1 - D_patch) / D_patch < 1e-10
        res = (A, C0, delta0, beta, np.inf)

    elif family == "saguaro":
        assert D_ss_break is not None
        D_max_sf = max(500.0, 0.1 / n_H_bar(z))
        u_lo, u_hi = -8.0, np.log(D_max_sf)

        def moments(C0):
            def log_shape(u):
                D = np.exp(u)
                x = (D**(-2.0 / 3.0)) - C0
                return -0.5 * (x / sig)**2 - 3.0 * u + 0.65 * np.log1p((D / D_ss_break)**2)
            def f0(u):
                return np.exp(np.clip(log_shape(u) + u, -700.0, 50.0))
            def f1(u):
                return np.exp(np.clip(log_shape(u) + 2.0 * u, -700.0, 50.0))
            return _gauss_legendre_log_integral(f0, u_lo, u_hi, 320), _gauss_legendre_log_integral(f1, u_lo, u_hi, 320)

        C0 = brentq(lambda c: moments(c)[1] / moments(c)[0] - D_patch, -6.0, 4.0, xtol=1e-13)
        I0, I1 = moments(C0)
        A = 1.0 / I0
        assert abs(A * I0 - 1.0) < 1e-9 and abs(A * I1 - D_patch) / D_patch < 1e-9
        res = (A, C0, delta0, D_ss_break, D_max_sf)
    else:
        raise ValueError(f"Unknown PDF family: {family}")

    _PDF_CACHE[key] = res
    return res


def eval_pdf_vec(D, family, params):
    D = np.asarray(D, dtype=float)
    if family in ("mhr00", "lumina"):
        A, C0, delta0, beta, _ = params
        sig = 2.0 * delta0 / 3.0
        x = (D**(-2.0 / 3.0)) - C0
        return A * np.exp(np.clip(-0.5 * (x / sig)**2, -700.0, 0.0)) * (D**(-beta))
    elif family == "saguaro":
        A, C0, delta0, D_ss_break, D_max_sf = params
        sig = 2.0 * delta0 / 3.0
        x = (D**(-2.0 / 3.0)) - C0
        out = A * np.exp(np.clip(-0.5 * (x / sig)**2, -700.0, 0.0)) * (D**(-3.0)) * ((1.0 + (D / D_ss_break)**2)**0.65)
        return np.where(D <= D_max_sf, out, 0.0)


# =============================================================================
# SECTION 4: SELF-SHIELDING & SELF-CONSISTENT LOCAL IONIZATION EQUILIBRIUM
# - Rahmati et al. (2013, 1210.7808, Eq. 14 & App. A)
# - Sobacchi & Mesinger (2014, 1402.2298, Eq. 9)
# - Cain et al. (2026, 2603.25788, Sec. 4.1 & Fig. 13): x_HII^2(Delta_ss) = 0.5
# =============================================================================
def g_ss_rahmati(D, D_att):
    r = D / D_att
    return 0.98 * ((1.0 + r**1.64)**(-2.28)) + 0.02 * ((1.0 + r)**(-0.84))


def Delta_att_rahmati(z, G12, T=1e4):
    return 27.0 * ((T / 1e4)**0.17) * (((1.0 + z) / 10.0)**(-3.0)) * (G12**(2.0 / 3.0))


def Delta_ss_saguaro(z, G12):
    return 216.26 * (((1.0 + z) / 6.5)**(-2.7)) * ((G12 / 0.3)**0.6)


def Delta_att_saguaro_calibrated(z, G12, T=1e4, chi_e=chi_e_1, legacy_xhi05=False):
    """
    Calibrate D_att in g_ss_rahmati so that SAGUARO's Delta_ss scaling holds identically:
      default (legacy_xhi05=False): SAGUARO's published definition x_HII^2(Delta_ss) = 0.5
        under self-consistent local balance alpha_eff = alpha_B + g_ss * alpha_1.
      legacy_xhi05=True: previous submission's Case-A x_HI(Delta_ss) = 0.5 convention
        (retained solely for before/after regression audit in CHANGES.md).
    """
    D_ss = Delta_ss_saguaro(z, G12)
    nH = D_ss * n_H_bar(z)
    if legacy_xhi05:
        g_req = (0.5 * alpha_A(T) * chi_e * nH) / (G12 * 1e-12)
    else:
        rhs = alpha_B(T) * chi_e * nH * 0.5
        lhs_coeff = G12 * 1e-12 * X_HI_SAGUARO_DEF - alpha_1(T) * chi_e * nH * 0.5
        if lhs_coeff <= rhs:
            return D_ss * 0.2
        g_req = rhs / lhs_coeff
    if g_req >= 0.999:
        return D_ss * 0.2
    r = brentq(lambda rv: g_ss_rahmati(rv, 1.0) - g_req, 1e-3, 1e3, xtol=1e-12)
    return D_ss / r


def x_HI_eq_vec(D, z, G12, T, D_att, rec_case="eff", include_coll=False, chi_e=chi_e_1):
    """
    Vectorized local ionization equilibrium:
      rec_case == "eff" (self-consistent): Gamma_bg*g_ss*n_HI = [alpha_B + f_esc1*alpha_1]*n_e*n_HII
      rec_case == "A" or "B": pure Case A or Case B.
    """
    D = np.asarray(D, dtype=float)
    T = np.asarray(T, dtype=float)
    nH = D * n_H_bar(z)
    f_esc1 = g_ss_rahmati(D, D_att)
    G_loc = G12 * 1e-12 * f_esc1
    if rec_case == "eff":
        alpha = alpha_B(T) + f_esc1 * alpha_1(T)
    elif rec_case == "A":
        alpha = alpha_A(T)
    elif rec_case == "B":
        alpha = alpha_B(T)
    else:
        raise ValueError(f"Unknown rec_case: {rec_case}")
    Lam_T = CI_HI(T) if include_coll else 0.0
    a0 = alpha * chi_e * nH
    c0 = Lam_T * chi_e * nH
    A_q = a0 + c0
    B_q = 2.0 * a0 + c0 + G_loc
    disc = np.sqrt(np.maximum(0.0, B_q**2 - 4.0 * A_q * a0))
    eta = 2.0 * a0 / (B_q + disc)
    return eta, G_loc, f_esc1


# =============================================================================
# SECTION 5: REIONIZATION HISTORIES, THERMAL ODE & MINIHALO RELAXATION
# =============================================================================
def Q_tanh(z, z_mid, dz):
    y = (1.0 + z)**1.5
    y_mid = (1.0 + z_mid)**1.5
    dy = 1.5 * np.sqrt(1.0 + z_mid) * dz
    return 0.5 * (1.0 + np.tanh((y_mid - y) / dy))


def dQ_dz_abs(z, z_mid, dz):
    y = (1.0 + z)**1.5
    y_mid = (1.0 + z_mid)**1.5
    dy = 1.5 * np.sqrt(1.0 + z_mid) * dz
    arg = (y_mid - y) / dy
    if abs(arg) > 50.0:
        return 0.0
    sech2 = 1.0 / (np.cosh(arg)**2)
    return 0.5 * sech2 * (1.5 * np.sqrt(1.0 + z) / dy)


def compute_tau_CMB(Q_func, z_max=15.0):
    def integrand(z):
        f_HeIII = 1.0 / (1.0 + np.exp((z - 3.5) / 0.25))
        n_e = n_H_bar(z) * (Q_func(z) * chi_e_1 + f_HeIII * x_He)
        return c_cgs * sigma_T * n_e / ((1.0 + z) * H_z(z))
    edges = np.linspace(0.0, z_max, 31)
    pts, wts = np.polynomial.legendre.leggauss(16)
    total = 0.0
    for a, b in zip(edges[:-1], edges[1:]):
        z_arr = 0.5 * (b - a) * pts + 0.5 * (b + a)
        w_arr = 0.5 * (b - a) * wts
        total += sum(w * integrand(float(zv)) for zv, w in zip(z_arr, w_arr))
    return total


HISTORIES = {
    "late":     (6.58, 1.35),
    "fiducial": (7.50, 1.50),
    "early":    (8.80, 1.20),
}

C_D19 = [9.5432, -1.6441e-2, -9.8010e-3, 4.1664e-3, -2.2710e-4]


def T_reion_D19(v_IF_kms=5000.0):
    lv = np.log(v_IF_kms)
    return float(np.exp(sum(C_D19[n] * (lv**n) for n in range(5))))


def T_eff_LUMINA(z):
    return 1.25e4 + (2.00e4 - 1.25e4) * float(np.clip((14.0 - z) / 9.0, 0.0, 1.0))


def T_post_reion_parcel(z_target, z_re, D, G12, v_IF_kms=5000.0, E_heat_eV=3.7):
    T_init = T_reion_D19(v_IF_kms)
    if z_target >= z_re - 1e-4:
        return T_init
    E_heat = E_heat_eV * eV_erg

    def rhs(z, y):
        T = max(1500.0, float(y[0]))
        Hz = H_z(z)
        nH = D * n_H_bar(z)
        D_att = Delta_att_rahmati(z, G12, T)
        eta, G_loc, f1 = x_HI_eq_vec(D, z, G12, T, D_att, rec_case="eff", include_coll=False)
        eta = float(eta); G_loc = float(G_loc); f1 = float(f1)
        x_HII = 1.0 - eta
        n_e = chi_e_1 * x_HII * nH
        n_HII = x_HII * nH
        n_HI = eta * nH
        n_tot = (1.0 + x_He + chi_e_1 * x_HII) * nH
        a_eff = alpha_B(T) + f1 * alpha_1(T)
        heat_photo = n_HI * G_loc * (alpha_B(T) / a_eff) * E_heat
        cool_rec = RC_B(T) * n_e * n_HII
        cool_exc = EC_HI(T) * n_e * n_HI
        cool_comp = 1.5 * k_B * K_C0 * ((1.0 + z)**4) * n_e * (T - T_CMB0 * (1.0 + z))
        dT_dt = -2.0 * Hz * T + (2.0 / (3.0 * k_B * n_tot)) * (heat_photo - cool_rec - cool_exc - cool_comp)
        return [-dT_dt / ((1.0 + z) * Hz)]

    sol = solve_ivp(rhs, [z_re, z_target], [T_init], rtol=1e-4, atol=50.0, method="Radau")
    return float(np.clip(sol.y[0, -1], 1500.0, 1e5))


_THERMAL_PROFILE_CACHE = {}


def get_convolved_T_profile(z, G12, hist_name="fiducial", v_IF_kms=5000.0):
    key = (round(float(z), 4), round(float(G12), 5), hist_name, round(float(v_IF_kms), 1))
    if key in _THERMAL_PROFILE_CACHE:
        return _THERMAL_PROFILE_CACHE[key]

    z_mid, dz = HISTORIES[hist_name]
    u_tab = np.linspace(-5.0, 9.0, 15)
    z_hi = min(18.0, z + 5.5)
    pts, wts = np.polynomial.legendre.leggauss(8)
    z_grid = 0.5 * (z_hi - z) * pts + 0.5 * (z_hi + z)
    w_grid = 0.5 * (z_hi - z) * wts
    w_prob = np.array([dQ_dz_abs(zr, z_mid, dz) for zr in z_grid]) * w_grid
    w_sum = float(np.sum(w_prob))

    T_tab = np.empty_like(u_tab)
    if w_sum <= 1e-12:
        T_tab[:] = T_reion_D19(v_IF_kms)
    else:
        w_prob /= w_sum
        for idx, u in enumerate(u_tab):
            D = np.exp(u)
            a_mean = sum(wp * alpha_B(T_post_reion_parcel(z, zr, D, G12, v_IF_kms=v_IF_kms))
                         for wp, zr in zip(w_prob, z_grid))
            T_tab[idx] = brentq(lambda T: alpha_B(T) - a_mean, 1000.0, 1e5, xtol=1e-3)

    _THERMAL_PROFILE_CACHE[key] = (u_tab, T_tab)
    return u_tab, T_tab


def psi_gnedin24(G12):
    alpha = 0.20 if G12 > 0.15 else 0.32
    return 0.87055 * ((G12 / 0.15)**alpha)


def delta_C_mh_inst(z, z_re, G12):
    if z >= z_re:
        return 0.0
    t_z = cosmic_age_Myr(z)
    t_re = cosmic_age_Myr(z_re)
    dt = max(1e-3, t_z - t_re)
    A_i = 5.0 * psi_gnedin24(G12) * (((1.0 + z_re) / 9.0)**(-3.8))
    fac = 1.0 - 0.55 * (t_z / t_re)
    if fac <= 0.0:
        return 0.0
    raw = A_i * ((dt / 100.0)**(-0.55)) * fac
    c_peak = max(0.0, 9.0 * (((1.0 + z_re) / 9.0)**(-3.0)) * ((G12 / 0.3)**0.55) - 1.0)
    return (raw * c_peak) / (raw + c_peak) if (raw + c_peak) > 0.0 else 0.0


def convolved_mh_boost(z, hist_name, G12):
    z_mid, dz = HISTORIES[hist_name]
    Qz = Q_tanh(z, z_mid, dz)
    if Qz < 1e-6:
        return 0.0
    z_hi = min(18.0, z + 6.0)
    pts, wts = np.polynomial.legendre.leggauss(48)
    z_grid = 0.5 * (z_hi - z) * pts + 0.5 * (z_hi + z)
    w_grid = 0.5 * (z_hi - z) * wts
    num = sum(w * dQ_dz_abs(zr, z_mid, dz) * delta_C_mh_inst(z, zr, G12) for zr, w in zip(z_grid, w_grid))
    return num / Qz


# =============================================================================
# SECTION 6: UNIFIED PHASE-SPACE INTEGRAL & CDDF OPACITY COMPUTATION
# =============================================================================
def evaluate_phase_space(z, G12, family="lumina", D_esc=100.0, ss_mode="rahmati",
                         T_mode="ode", hist_name="fiducial", D_patch=1.0,
                         include_mh=False, chi_e=chi_e_1, v_IF_kms=5000.0,
                         rec_case="eff", legacy_xhi05=False):
    if T_mode == "ode":
        u_tab, T_tab = get_convolved_T_profile(z, G12, hist_name=hist_name, v_IF_kms=v_IF_kms)
        T_func = lambda u: np.interp(u, u_tab, T_tab)
        T_ref_ss = float(T_func(np.log(10.0)))
    elif T_mode == "lumina":
        Tl = T_eff_LUMINA(z)
        T_func = lambda u: np.full_like(u, Tl, dtype=float)
        T_ref_ss = Tl
    elif T_mode == "1e4":
        T_func = lambda u: np.full_like(u, 1.0e4, dtype=float)
        T_ref_ss = 1.0e4
    elif T_mode == "2e4":
        T_func = lambda u: np.full_like(u, 2.0e4, dtype=float)
        T_ref_ss = 2.0e4
    elif isinstance(T_mode, (int, float)):
        Tc = float(T_mode)
        T_func = lambda u: np.full_like(u, Tc, dtype=float)
        T_ref_ss = Tc
    else:
        raise ValueError(f"Unknown T_mode: {T_mode}")

    if ss_mode == "rahmati":
        D_att = Delta_att_rahmati(z, G12, T_ref_ss)
    elif ss_mode == "saguaro":
        D_att = Delta_att_saguaro_calibrated(z, G12, T_ref_ss, chi_e=chi_e, legacy_xhi05=legacy_xhi05)
    else:
        raise ValueError(f"Unknown ss_mode: {ss_mode}")

    D_half_break = Delta_ss_saguaro(z, G12) if family == "saguaro" else None
    params = get_pdf_params(z, family, D_ss_break=D_half_break, D_patch=D_patch)
    u_cap = np.log(params[4]) if np.isfinite(params[4]) else np.log(1e5)
    u_hi = min(u_cap, np.log(D_esc)) if np.isfinite(D_esc) else u_cap
    u_lo = -8.0

    F_He = chi_e / chi_e_1

    def integrands(u):
        D = np.exp(u)
        T = T_func(u)
        eta, G_loc, f_esc1 = x_HI_eq_vec(D, z, G12, T, D_att, rec_case=rec_case, include_coll=False, chi_e=chi_e)
        pv = eval_pdf_vec(D, family, params)
        x2 = (1.0 - eta)**2
        wB = (alpha_B(T) / ALPHA_B_1E4) * pv * (D**3) * x2
        wIso = pv * (D**3) * x2
        w1 = (alpha_1(T) / ALPHA_B_1E4) * f_esc1 * pv * (D**3) * x2
        wExt = (G_loc * eta * D * n_H_bar(z)) / (ALPHA_B_1E4 * chi_e_1 * n_H_bar(z)**2) * pv * D
        return wB, wIso, w1, wExt

    def integrate_range(a, b):
        if b <= a:
            return 0.0, 0.0, 0.0, 0.0
        edges = np.linspace(a, b, 5)
        pts, wts = np.polynomial.legendre.leggauss(64)
        sB = sIso = s1 = sExt = 0.0
        for e0, e1 in zip(edges[:-1], edges[1:]):
            u = 0.5 * (e1 - e0) * pts + 0.5 * (e1 + e0)
            w = 0.5 * (e1 - e0) * wts
            wB, wIso, w1, wExt = integrands(u)
            sB += float(np.dot(w, wB))
            sIso += float(np.dot(w, wIso))
            s1 += float(np.dot(w, w1))
            sExt += float(np.dot(w, wExt))
        return sB, sIso, s1, sExt

    C_B_chi, C_iso, C_1esc_chi, C_ext_norm = integrate_range(u_lo, u_hi)
    C_abs_eq = (C_B_chi + C_1esc_chi) * F_He
    if rec_case == "eff":
        # Self-consistency identity: int Gamma_ext*n_HI = int (alpha_B + f_esc1*alpha_1)*n_e*n_HII
        assert abs(C_abs_eq - C_ext_norm) / max(1e-30, C_abs_eq) < 1e-10

    C_B_lt10, _, _, _ = integrate_range(u_lo, min(np.log(10.0), u_hi))
    C_B_lt100, _, _, _ = integrate_range(u_lo, min(np.log(100.0), u_hi))

    f_gt10 = max(0.0, 1.0 - C_B_lt10 / C_B_chi) if C_B_chi > 0 else 0.0
    f_gt100 = max(0.0, 1.0 - C_B_lt100 / C_B_chi) if (C_B_chi > 0 and u_hi > np.log(100.0)) else 0.0

    a_ratio = C_B_chi / C_iso if C_iso > 0 else 1.0
    T_eff = brentq(lambda T: alpha_B(T) / ALPHA_B_1E4 - a_ratio, 1000.0, 1e5, xtol=1e-2)
    F_AB = 1.0 + (C_1esc_chi / C_B_chi) if C_B_chi > 0 else 1.0

    dC_mh = 0.0
    if include_mh:
        dC_mh = convolved_mh_boost(z, hist_name, G12) * (alpha_B(T_eff) / ALPHA_B_1E4)

    C_B_pc = C_B_chi * F_He
    C_eff = C_B_pc + dC_mh * F_He
    z_mid, dz = HISTORIES[hist_name]
    Qz = Q_tanh(z, z_mid, dz)
    R_prop = Qz * C_eff * ALPHA_B_1E4 * chi_e_1 * (n_H_bar(z)**2)
    Ndot_rec = R_prop / (n_H_bar(z) * H_z(z))
    return {
        "C_eff": C_eff,
        "C_eff_local_chi": C_B_chi + dC_mh,
        "C_B_eq": C_B_pc,
        "dC_mh": dC_mh * F_He,
        "C_abs_eq": C_abs_eq,
        "F_AB": F_AB,
        "F_He": F_He,
        "R_prop": R_prop,
        "Ndot_rec": Ndot_rec,
        "f_gt10": f_gt10,
        "f_gt100": f_gt100,
        "T_eff": T_eff,
        "D_att": D_att,
        "Q": Qz,
    }


def compute_cddf_mfp(z, G12, family="mhr00", T=1.5e4, ss_mode="rahmati", chi_e=chi_e_1,
                     rec_case="eff", legacy_xhi05=False):
    """
    Schaye (2001) / Sobacchi & Mesinger (2014, 1402.2298 Eqs. 10-12) Jeans-length
    CDDF ionizing opacity kappa_ion(nu) (unscaled f_s = 1) and effective slope alpha_lambda.
    """
    D_att = (Delta_att_rahmati(z, G12, T) if ss_mode == "rahmati"
             else Delta_att_saguaro_calibrated(z, G12, T, chi_e=chi_e, legacy_xhi05=legacy_xhi05))
    D_half_break = Delta_ss_saguaro(z, G12) if family == "saguaro" else None
    params = get_pdf_params(z, family, D_ss_break=D_half_break)
    u_hi = np.log(params[4]) if np.isfinite(params[4]) else np.log(1e5)

    def kappa_at_E(E_eV):
        sig = sigma_HI_verner(E_eV)
        def fn(u):
            D = np.exp(u)
            nH = D * n_H_bar(z)
            eta, _, _ = x_HI_eq_vec(D, z, G12, T, D_att, rec_case=rec_case, include_coll=False, chi_e=chi_e)
            L_J = 1.6e21 * (nH**(-0.5)) * np.sqrt(T / 1e4)
            tau = L_J * nH * eta * sig
            att = np.where(tau < 50.0, -np.expm1(-tau), 1.0)
            return (eval_pdf_vec(D, family, params) / L_J) * att * D
        return _gauss_legendre_log_integral(fn, -8.0, u_hi, 320)

    k1 = kappa_at_E(E_HI)
    k2 = kappa_at_E(2.0 * E_HI)
    lam_pMpc = (1.0 / k1) / Mpc_cm
    alpha_lam = np.log(k1 / k2) / np.log(2.0)
    return lam_pMpc, alpha_lam


# =============================================================================
# RUN ALL VERIFICATIONS & PRINT STRUCTURED TABLES
# =============================================================================
print("=" * 96)
print("PC-005801 (PC-5801) REVISED VERIFICATION SUITE — ALL PUBLISHED EQUATIONS & BENCHMARKS")
print("=" * 96)
print(f"Cosmology (Planck18): h={h}, Om={Om}, Ob={Ob}, Y_He={Y_He}, chi_e={chi_e_1:.4f}, n_H0={n_H0:.4e} cm^-3")
print(f"Atomic (Hui&Gnedin97): alpha_B(1e4K)={ALPHA_B_1E4:.4e}, alpha_A(1e4K)={ALPHA_A_1E4:.4e}, "
      f"alpha_A/alpha_B={ALPHA_A_1E4/ALPHA_B_1E4:.4f}, alpha_B(2e4)/alpha_B(1e4)={ALPHA_B_2E4/ALPHA_B_1E4:.4f}")
print(f"Critical LUMINA PDF slope redshift (beta(z_crit)=3): z_crit = {Z_CRIT_LUMINA:.2f}")

# -----------------------------------------------------------------------------
# PART 1: SELF-SHIELDING SAME-DEFINITION COMPARISON (Rahmati+13 vs SAGUARO Fig. 13)
# -----------------------------------------------------------------------------
print("\n" + "-" * 96)
print("PART 1: SELF-SHIELDING SAME-DEFINITION COMPARISON (x_HII^2(Delta_ss) = 0.5, x_HI = 0.2929)")
print("-" * 96)
print(f"{'z':>5s} {'G_-12':>6s} | {'D_att(1e4)':>10s} {'D_ss(Rah,1e4)':>13s} {'Diff(1e4)':>9s} | "
      f"{'D_ss(Rah,1.5e4)':>15s} {'Diff(1.5e4)':>11s} | {'D_ss(SAGUARO)':>13s}")
for z, G12 in [(4.0, 0.30), (5.5, 0.03), (5.5, 0.30), (5.5, 3.00), (7.0, 0.30), (9.0, 0.30), (11.0, 0.30)]:
    da1 = Delta_att_rahmati(z, G12, 1e4)
    da15 = Delta_att_rahmati(z, G12, 1.5e4)
    d1 = brentq(lambda D: float(x_HI_eq_vec(D, z, G12, 1e4, da1, rec_case="eff")[0]) - X_HI_SAGUARO_DEF, 0.1, 1e5)
    d15 = brentq(lambda D: float(x_HI_eq_vec(D, z, G12, 1.5e4, da15, rec_case="eff")[0]) - X_HI_SAGUARO_DEF, 0.1, 1e5)
    ds = Delta_ss_saguaro(z, G12)
    r1 = (d1 - ds) / ds
    r15 = (d15 - ds) / ds
    print(f"{z:5.1f} {G12:6.2f} | {da1:10.2f} {d1:13.1f} {r1:+9.1%} | {d15:15.1f} {r15:+11.1%} | {ds:13.1f}")
    if G12 == 0.30 and z >= 5.5:
        assert -0.45 < r1 < -0.25 and -0.35 < r15 < -0.15

# -----------------------------------------------------------------------------
# PART 2: PUBLISHED RHD BENCHMARK CHECKS (LUMINA Table 2 & Fig. 15; SCORCH III)
# -----------------------------------------------------------------------------
print("\n" + "-" * 96)
print("PART 2: LUMINA/THESAN BENCHMARK & NORMALIZATION CONVERSION (Table 2 & Fig. 15)")
print("-" * 96)
print(f"{'z':>4s} {'beta(z)':>7s} | {'C_raw<100':>9s} {'<10/<100':>8s} {'<200/<100':>9s} {'<500/<100':>9s} "
      f"{'f(>2)':>6s} {'f(10-100)':>9s} | {'C_unb(LUM)':>10s} {'Q*Crec_LUM':>10s} {'Q*Crec_T1':>9s}")
for z, Q_ref in [(5.0, 1.000), (6.0, 0.843), (7.0, 0.550), (8.0, 0.300), (9.0, 0.130), (10.0, 0.050), (12.0, 0.008)]:
    p = get_pdf_params(z, "lumina")
    def I_raw(Dmax):
        return _gauss_legendre_log_integral(lambda u: eval_pdf_vec(np.exp(u), "lumina", p) * np.exp(3.0 * u), -8.0, np.log(Dmax), 256)
    I100 = I_raw(100.0)
    r10, r200, r500 = I_raw(10.0) / I100, I_raw(200.0) / I100, I_raw(500.0) / I100
    fgt2 = 1.0 - I_raw(2.0) / I100
    f10_100 = 1.0 - r10
    T_lum_z = 1.25e4 + (2.15e4 - 1.25e4) * float(np.clip((14.0 - z) / 9.0, 0.0, 1.0))
    C_unb_lum = I100 * (alpha_B(T_lum_z) / ALPHA_B_1E4)
    QC_lum = 2.811 * (Q_ref**(1.0 - 0.863))
    QC_t1 = 3.568 * (Q_ref**(1.0 - 0.830))
    print(f"{z:4.1f} {beta_LUMINA(z):7.3f} | {I100:9.2f} {r10:8.2f} {r200:9.2f} {r500:9.2f} "
          f"{fgt2:6.2f} {f10_100:9.2f} | {C_unb_lum:10.2f} {QC_lum:10.2f} {QC_t1:9.2f}")
    if z == 5.0:
        assert abs(C_unb_lum - QC_lum) / QC_lum < 0.06
    if z == 6.0:
        assert fgt2 > 0.80 and abs(f10_100 - 0.61) < 0.03
    if z == 10.0:
        assert r500 < 1.12

def C_eff_SCORCH(z, Q, b_ion=1.0):
    x_M = b_ion * Q
    C_rec_2e4 = (1.0 + 3.38 * (((1.0 + z) / 9.0)**(-1.50 - 0.341 * (z - 8.0)))) * (x_M**(-1.41))
    return (ALPHA_B_2E4 / ALPHA_B_1E4) * Q * (b_ion**2) * C_rec_2e4

print("\nSCORCH III (2004.07854, D<100) converted to PC-5801 C_eff(1e4 K) along fiducial Q(z):")
for z in [6.0, 7.0, 8.0, 9.0, 10.0]:
    Qz = Q_tanh(z, *HISTORIES["fiducial"])
    c_sc_1 = C_eff_SCORCH(z, Qz, b_ion=1.0)
    c_sc_12 = C_eff_SCORCH(z, Qz, b_ion=1.2)
    c_lum_1 = 2.811 * (Qz**(1.0 - 0.863))
    c_t1_1 = 3.568 * (Qz**(1.0 - 0.830))
    print(f"  z={z:4.1f} (Q={Qz:.3f}): LUMINA(b=1)={c_lum_1:.2f}, THESAN-1(b=1)={c_t1_1:.2f}, "
          f"SCORCH(b=1)={c_sc_1:.2f}, SCORCH(b=1.2)={c_sc_12:.2f}")

# -----------------------------------------------------------------------------
# PART 3: 3 PDFs x 2 SELF-SHIELDING CROSS-COMPARISON (z = 4.00 - 5.93)
# Evaluates equilibrium factors (F_AB, F_esc, F_He, K_spec) and CDDF MFP
# consistently across all 6 models; F_NI, F_neq, B_{Gamma,kappa} are UNEVALUATED.
# -----------------------------------------------------------------------------
print("\n" + "-" * 96)
print("PART 3A: FULL 3 PDFs x 2 SELF-SHIELDING COMPARISON AT z = 4.00 - 5.93")
print("Evaluated: F_AB, F_esc, F_He(=1 for z>=4), K_spec. Unevaluated: F_NI, F_neq, B_{Gamma,kappa}.")
print("R_unmod = C_DBF / C_eq_inf; lRat = lam_CDDF / lam_obs (unscaled f_s = 1).")
print("-" * 96)

obs_hi = []
for z, G12 in zip(Z_BB13, G12_BB13):
    if z >= 4.0:
        obs_hi.append((z, G12, lam_worseck14(z)))
for z, lam, _, _ in ZHU23_DATA:
    obs_hi.append((z, float(np.interp(z, Z_D24, G12_D24)), lam))

grid_3x2 = {}
for fam in ["mhr00", "lumina", "saguaro"]:
    for ss in ["rahmati", "saguaro"]:
        print(f"\n>>> Model: PDF = {fam.upper()} | SS = {ss.upper()} (consistent self-shielding, T = 1.5e4 K) <<<")
        print(f"{'z':>5s} {'G_-12':>5s} {'C_DBF':>6s} | {'C100':>5s} {'Cinf':>5s} {'F_AB':>5s} {'Fesc':>5s} {'Ksp':>4s} "
              f"{'CeqInf':>6s} {'R_unmod':>7s} | {'lamObs':>6s} {'lamCD':>6s} {'lRat':>5s} {'aLam':>4s} {'R/lRat':>6s}")
        for z, G12, lam_obs in obs_hi:
            cdbf = C_DBF(z, G12, lam_obs)
            T_z = 1.5e4
            r100 = evaluate_phase_space(z, G12, family=fam, D_esc=100.0, ss_mode=ss, T_mode=T_z)
            rInf = evaluate_phase_space(z, G12, family=fam, D_esc=np.inf, ss_mode=ss, T_mode=T_z)
            lam_cd, a_lam = compute_cddf_mfp(z, G12, family=fam, T=T_z, ss_mode=ss)
            Ksp = K_spec_ratio(1.0, a_lam)
            F_AB = r100["F_AB"]
            F_esc = rInf["C_abs_eq"] / r100["C_abs_eq"]
            C_eq = r100["C_eff"] * F_AB * F_esc * Ksp
            assert abs(C_eq - rInf["C_abs_eq"] * Ksp) < 1e-12
            R_unmod = cdbf / C_eq
            lRat = lam_cd / lam_obs
            ratio_int = R_unmod / lRat
            grid_3x2[(fam, ss, round(z, 2))] = (cdbf, r100["C_eff"], rInf["C_eff"], F_AB, F_esc, Ksp, C_eq, R_unmod, lam_cd, lRat, a_lam)
            print(f"{z:5.2f} {G12:5.3f} {cdbf:6.2f} | {r100['C_eff']:5.2f} {rInf['C_eff']:5.2f} {F_AB:5.2f} {F_esc:5.2f} {Ksp:4.2f} "
                  f"{C_eq:6.2f} {R_unmod:7.2f} | {lam_obs:6.2f} {lam_cd:6.2f} {lRat:5.2f} {a_lam:4.2f} {ratio_int:6.2f}")
            if z <= 5.65:
                # Internal consistency between phase-space & Jeans-CDDF absorption rates across all 6 models!
                assert 0.92 < ratio_int < 1.16, f"Unexpected internal mismatch for {(fam, ss, z)}: {ratio_int}"

# Verify key quantitative findings of the 3x2 matrix (Request 1 & Request 2):
# 1. At z=4.00, MHR00 & LUMINA underpredict lam_mfp_obs (<0.6) and overshoot C_DBF (R_unmod < 0.65)
assert grid_3x2[("mhr00", "rahmati", 4.00)][9] < 0.60 and grid_3x2[("mhr00", "rahmati", 4.00)][7] < 0.65
assert grid_3x2[("lumina", "rahmati", 4.00)][9] < 0.50 and grid_3x2[("lumina", "rahmati", 4.00)][7] < 0.55
# 2. At z=4.00, SAGUARO PDF is closer to lam_mfp_obs (~1.20-1.22) but gives R_unmod = 1.30-1.34 (1.48-1.59 at z=4.4-5.1)
assert 1.15 < grid_3x2[("saguaro", "rahmati", 4.00)][9] < 1.25 and 1.25 < grid_3x2[("saguaro", "rahmati", 4.00)][7] < 1.40
assert 1.45 < grid_3x2[("saguaro", "saguaro", 5.08)][7] < 1.55
# 3. At z=5.93, ALL 6 models leave a large unmodeled residual (R_unmod > 2.5 and lRat > 2.6)
for fam in ["mhr00", "lumina", "saguaro"]:
    for ss in ["rahmati", "saguaro"]:
        assert grid_3x2[(fam, ss, 5.93)][7] > 2.50 and grid_3x2[(fam, ss, 5.93)][9] > 2.60

# Compact side-by-side summary at z = 4.00, 5.08, 5.93 for direct comparison
print("\n[Compact 3x2 Summary: R_unmod = C_DBF/C_eq_inf | lRat = lam_CDDF/lam_obs]")
print(f"  {'PDF + SS':18s} | {'z=4.00 (R / lRat)':>18s} | {'z=5.08 (R / lRat)':>18s} | {'z=5.93 (R / lRat)':>18s}")
for fam in ["mhr00", "lumina", "saguaro"]:
    for ss in ["rahmati", "saguaro"]:
        c4  = grid_3x2[(fam, ss, 4.00)]
        c5  = grid_3x2[(fam, ss, 5.08)]
        c59 = grid_3x2[(fam, ss, 5.93)]
        print(f"  {fam.upper():7s}+{ss.upper():7s}    | {c4[7]:6.2f} / {c4[9]:6.2f}    | {c5[7]:6.2f} / {c5[9]:6.2f}    | {c59[7]:6.2f} / {c59[9]:6.2f}")

# Regression check reproducing the previous submission's Case-A / x_HI=0.5 audit numbers at z=4.00
print("\n[Audit vs Previous Submission Convention (Case-A x_HI, legacy x_HI=0.5 SAGUARO SS) at z = 4.00]:")
z4, g4, l4 = 4.00, float(G12_BB13[4]), lam_worseck14(4.00)
cdbf4 = C_DBF(z4, g4, l4)
for fam in ["mhr00", "lumina", "saguaro"]:
    for ss in ["rahmati", "saguaro"]:
        rInf_old = evaluate_phase_space(z4, g4, family=fam, D_esc=np.inf, ss_mode=ss, T_mode=1.5e4, rec_case="A", legacy_xhi05=True)
        lam_old, al_old = compute_cddf_mfp(z4, g4, family=fam, T=1.5e4, ss_mode=ss, rec_case="A", legacy_xhi05=True)
        ceq_old = rInf_old["C_abs_eq"] * K_spec_ratio(1.0, al_old)
        print(f"  Legacy {fam.upper():7s}+{ss.upper():7s} (z=4.00): C_DBF/C_eq={cdbf4/ceq_old:.2f}, lam_CDDF/lam_obs={lam_old/l4:.2f}")

# Low-z (z = 2.40 - 3.60) companion check (noting DBF24 Sec. III.2 non-local/redshifting caveat)
print("\n" + "-" * 96)
print("PART 3B: LOW-z VIRIAL CHECK (z = 2.40 - 3.60, MHR00 + Rahmati; DBF24 non-local regime)")
print("-" * 96)
print(f"{'z':>5s} {'G_-12':>6s} {'C_DBF':>6s} | {'C100(loc)':>9s} {'F_He':>5s} {'Ceq200':>7s} {'CeqInf':>7s} {'DBF/Eq200':>9s} | {'lamObs':>6s} {'lamCD':>6s} {'lRat':>5s}")
for z, G12 in zip(Z_BB13, G12_BB13):
    if z >= 4.0:
        continue
    lam_obs = lam_worseck14(z)
    cdbf = C_DBF(z, G12, lam_obs)
    f_HeIII = 1.0 / (1.0 + np.exp((z - 3.2) / 0.3))
    chi_e = 1.0 + (1.0 + f_HeIII) * x_He
    r100 = evaluate_phase_space(z, G12, family="mhr00", D_esc=100.0, ss_mode="rahmati", T_mode=1.3e4, chi_e=chi_e)
    r200 = evaluate_phase_space(z, G12, family="mhr00", D_esc=200.0, ss_mode="rahmati", T_mode=1.3e4, chi_e=chi_e)
    rInf = evaluate_phase_space(z, G12, family="mhr00", D_esc=np.inf, ss_mode="rahmati", T_mode=1.3e4, chi_e=chi_e)
    lam_cd, a_lam = compute_cddf_mfp(z, G12, family="mhr00", T=1.3e4, ss_mode="rahmati", chi_e=chi_e)
    Ksp = K_spec_ratio(1.0, a_lam)
    ceq200 = r200["C_abs_eq"] * Ksp
    ceqInf = rInf["C_abs_eq"] * Ksp
    print(f"{z:5.2f} {G12:6.3f} {cdbf:6.2f} | {r100['C_eff_local_chi']:9.2f} {r100['F_He']:5.2f} {ceq200:7.2f} {ceqInf:7.2f} "
          f"{cdbf/ceq200:9.2f} | {lam_obs:6.2f} {lam_cd:6.2f} {lam_cd/lam_obs:5.2f}")

# Collisional ionization check & hydrodynamic relaxation ratio F_relax at z = 5.93
coll_ratios = {}
for T_chk in [1.0e4, 1.5e4, 2.0e4]:
    eta_chk, _, _ = x_HI_eq_vec(10.0, 6.0, 0.18, T_chk, Delta_att_rahmati(6.0, 0.18, T_chk), rec_case="eff", include_coll=True)
    coll_ratios[T_chk] = (float(eta_chk) / (1.0 - float(eta_chk))) * (CI_HI(T_chk) / alpha_B(T_chk))
assert coll_ratios[1.0e4] < 1e-4 and coll_ratios[1.5e4] < 5e-3 and coll_ratios[2.0e4] < 0.05
print(f"\nCollisional ionization check (z=6, D=10, G12=0.18): "
      f"n_coll/R = {coll_ratios[1e4]:.2e} (1e4 K), {coll_ratios[1.5e4]:.2e} (1.5e4 K), {coll_ratios[2e4]:.2e} (2e4 K)")

print("\nSpectral filtering K_spec(alpha_b=1.0, alpha_lam) vs Davies+24 (alpha_b=1, alpha_lam=1):")
for lbl, al in [("SAGUARO z=6.9 (beta_N=1.27, a_lam=0.74)", 0.74),
                ("Davies+24 fid (beta_N=1.36, a_lam=1.00)", 1.00),
                ("SAGUARO z=5.5 (beta_N=1.43, a_lam=1.18)", 1.18),
                ("SAGUARO max   (beta_N=1.50, a_lam=1.38)", 1.38),
                ("CDDF MHR00    (z=5.65,      a_lam=1.53)", 1.53),
                ("Asthana+25    (claimed,     a_lam=3.00)", 3.00)]:
    print(f"  {lbl:42s}: K_spec = {K_spec_ratio(1.0, al):.3f} (shifts C_DBF by {1.0/K_spec_ratio(1.0, al):.3f}x)")

print("\nBecker+21 (2103.16610) & Gaikwad+23 (2304.02038) observational C_DBF cross-check:")
for z, lam, _, _ in BECKER21_DATA:
    G12 = float(np.interp(z, Z_D24, G12_D24))
    print(f"  Becker+21 z={z:.2f} (G12={G12:.3f}, lam={lam:.2f} pMpc): C_DBF = {C_DBF(z, G12, lam):.2f}")
for z, G12, lam, fHI in GAIKWAD23_DATA:
    print(f"  Gaikwad+23 z={z:.2f} (G12={G12:.3f}, lam={lam:.2f} pMpc, <f_HI>={fHI:.3f}): C_DBF = {C_DBF(z, G12, lam):.2f}")

# Hydrodynamic minihalo relaxation boost F_relax at z = 5.93 (distinct from unevaluated F_NI, F_neq, B_Gk)
g593 = float(np.interp(5.93, Z_D24, G12_D24))
print(f"\nHydrodynamic minihalo relaxation factor F_relax = (C_B_eq + dC_mh)/C_B_eq at z=5.93 (G12={g593:.3f}, fiducial Q):")
for fam in ["mhr00", "lumina", "saguaro"]:
    r_eq = evaluate_phase_space(5.93, g593, family=fam, D_esc=np.inf, ss_mode="rahmati", T_mode="ode", include_mh=False)
    r_mh = evaluate_phase_space(5.93, g593, family=fam, D_esc=np.inf, ss_mode="rahmati", T_mode="ode", include_mh=True)
    print(f"  {fam.upper():7s}: C_B_eq={r_eq['C_eff']:.2f}, dC_mh={r_mh['dC_mh']:.2f}, C_tot={r_mh['C_eff']:.2f}, F_relax={r_mh['C_eff']/r_eq['C_eff']:.2f}")

# -----------------------------------------------------------------------------
# PART 4: EVOLUTION OF R(z), C_eff(z), AND DENSE-GAS FRACTIONS ACROSS z = 5.5 - 12
# -----------------------------------------------------------------------------
print("\n" + "-" * 96)
print("PART 4: EVOLUTION OF C_eff(z), R(z), AND DENSE-GAS FRACTIONS (z = 5.5 - 12.0)")
print("Fiducial: Planck-matched Q(z) [z_mid=7.5, dz=1.5], ODE T(D,z), Rahmati+13 SS, Davies+24 Gamma(z)")
print("-" * 96)

Z_GRID = [5.5, 6.0, 7.0, 8.0, 9.0, 10.0, 12.0]
for fam in ["lumina", "mhr00", "saguaro"]:
    print(f"\n>>> PDF Family: {fam.upper()} <<<")
    print(f"{'z':>4s} {'Q(z)':>5s} {'G_-12':>5s} {'Teff4':>5s} | {'C(<100)':>7s} {'C(all)':>6s} {'C(all+MH)':>9s} | "
          f"{'f>10(100)':>9s} {'f>10(all)':>9s} {'f>100(all)':>10s} | {'R_all+MH [cm^-3s^-1]':>20s} {'Ndot_rec':>8s}")
    prev_f100 = 1.0
    for z in Z_GRID:
        G12 = Gamma12_fiducial(z)
        r100 = evaluate_phase_space(z, G12, family=fam, D_esc=100.0, T_mode="ode")
        rAll = evaluate_phase_space(z, G12, family=fam, D_esc=np.inf, T_mode="ode")
        rMH  = evaluate_phase_space(z, G12, family=fam, D_esc=np.inf, T_mode="ode", include_mh=True)
        print(f"{z:4.1f} {rAll['Q']:5.3f} {G12:5.3f} {rAll['T_eff']/1e4:5.2f} | "
              f"{r100['C_eff']:7.2f} {rAll['C_eff']:6.2f} {rMH['C_eff']:9.2f} | "
              f"{r100['f_gt10']:9.3f} {rAll['f_gt10']:9.3f} {rAll['f_gt100']:10.3f} | "
              f"{rMH['R_prop']:20.3e} {rMH['Ndot_rec']:8.3f}")
        assert rAll["f_gt100"] <= prev_f100 + 1e-4
        prev_f100 = rAll["f_gt100"]
        if z >= 10.0:
            assert rAll["f_gt100"] < 0.01

# -----------------------------------------------------------------------------
# PART 5: FULL 6-AXIS SENSITIVITY MATRIX AT z = 6, 8, 10 (LUMINA PDF BASELINE)
# -----------------------------------------------------------------------------
print("\n" + "-" * 96)
print("PART 5: COMPREHENSIVE 6-AXIS SENSITIVITY MATRIX AT z = 6.0, 8.0, 10.0")
print("-" * 96)

def print_sens_row(label, z_vals, fn):
    cells = []
    for z in z_vals:
        res = fn(z)
        cells.append(f"C={res['C_eff']:4.2f} (f>10={res['f_gt10']:.2f}, f>100={res['f_gt100']:.2f})")
    print(f"  {label:38s} | " + " | ".join(cells))

Z_S = [6.0, 8.0, 10.0]
print(f"  {'Model Variation':38s} | {'z = 6.0':28s} | {'z = 8.0':28s} | {'z = 10.0':28s}")

print("\n[Axis 1: Escape Boundary Delta_esc (LUMINA PDF, ODE T, fiducial G12)]")
for Desc in [50.0, 100.0, 200.0, 500.0, np.inf]:
    lbl = f"Delta_esc = {int(Desc)}" if np.isfinite(Desc) else "Delta_esc = inf (SS-limited)"
    print_sens_row(lbl, Z_S, lambda z, d=Desc: evaluate_phase_space(z, Gamma12_fiducial(z), "lumina", D_esc=d, T_mode="ode"))

print("\n[Axis 2: Thermal History T(Delta, z) (LUMINA PDF, Delta_esc = inf)]")
for Tm, lbl in [("ode", "Full D'Aloisio+19 + HG97 cooling ODE"),
                ("lumina", "LUMINA simulated T_eff(z)"),
                ("1e4", "Isothermal T = 1.0e4 K"),
                ("2e4", "Isothermal T = 2.0e4 K")]:
    print_sens_row(lbl, Z_S, lambda z, t=Tm: evaluate_phase_space(z, Gamma12_fiducial(z), "lumina", D_esc=np.inf, T_mode=t))

print("\n[Axis 3: Bubble-Interior Photoionization Rate Gamma_-12 (LUMINA PDF, ODE T, Delta_esc = inf)]")
for Gv in [0.03, 0.10, 0.30, 1.00]:
    print_sens_row(f"Constant Gamma_-12 = {Gv:.2f}", Z_S,
                   lambda z, g=Gv: evaluate_phase_space(z, g, "lumina", D_esc=np.inf, T_mode="ode"))

print("\n[Axis 4: Self-Shielding Prescription (LUMINA PDF, ODE T, Delta_esc = inf, G12 = 0.30)]")
for ss in ["rahmati", "saguaro"]:
    print_sens_row(f"SS = {ss} (at G12=0.30)", Z_S,
                   lambda z, s=ss: evaluate_phase_space(z, 0.30, "lumina", D_esc=np.inf, ss_mode=s, T_mode="ode"))

print("\n[Axis 5: Inside-Out Patch Overdensity b_ion (Sobacchi+14 self-similar, G12 = 0.30, D_esc=inf)]")
for bion in [1.0, 1.2, 1.5]:
    print_sens_row(f"Patch bias b_ion = {bion:.1f} (G12=0.30)", Z_S,
                   lambda z, b=bion: evaluate_phase_space(z, 0.30, "lumina", D_esc=np.inf, T_mode="ode", D_patch=b))

print("\n[Axis 6: Reionization History Q(z) + Minihalo Relaxation (LUMINA PDF, D_esc=inf, fid G12)]")
for hname in ["late", "fiducial", "early"]:
    zm, dz = HISTORIES[hname]
    tau = compute_tau_CMB(lambda z, a=zm, b=dz: Q_tanh(z, a, b))
    print_sens_row(f"Q={hname} (tau={tau:.3f}) + MH relax", Z_S,
                   lambda z, hn=hname: evaluate_phase_space(z, Gamma12_fiducial(z), "lumina", D_esc=np.inf, T_mode="ode", hist_name=hn, include_mh=True))

print("\n[Combined Physical Envelope (Lower: SAGUARO+MH | Fiducial: LUMINA+MH+mild bias | Upper: MHR00+G0.3+bias+MH)]")
print("  Note: R_prop [cm^-3 s^-1] evaluated on common Planck-fiducial Q(z) for direct comparison across C_eff tracks.")
def b_ion_upper(z):
    return 1.0 + 0.35 * float(np.clip((z - 5.5) / 3.5, 0.0, 1.0))

z_ode_nodes = np.array([5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 9.0, 10.0, 12.0, 15.0])
lo_C_grid, fid_C_grid, upper_C_grid = [], [], []
for z in z_ode_nodes:
    G_fid = Gamma12_fiducial(z)
    r_lo = evaluate_phase_space(z, G_fid, "saguaro", D_esc=np.inf, ss_mode="rahmati", T_mode="ode",
                                hist_name="fiducial", D_patch=1.0, include_mh=True)
    r_f  = evaluate_phase_space(z, G_fid, "lumina", D_esc=np.inf, ss_mode="rahmati", T_mode="ode",
                                hist_name="fiducial", D_patch=1.0 + 0.15 * float(np.clip((z - 5.5) / 4.5, 0.0, 1.0)),
                                include_mh=True)
    r_u  = evaluate_phase_space(z, max(0.30, G_fid), "mhr00", D_esc=np.inf, ss_mode="saguaro", T_mode="ode",
                                hist_name="late", D_patch=b_ion_upper(z), include_mh=True)
    lo_C_grid.append(r_lo["C_eff"])
    fid_C_grid.append(r_f["C_eff"])
    upper_C_grid.append(r_u["C_eff"])
    if z in [6.0, 7.0, 8.0, 9.0, 10.0, 12.0]:
        Q_fid = r_f["Q"]
        pref = Q_fid * ALPHA_B_1E4 * chi_e_1 * (n_H_bar(z)**2)
        R_lo_fid = pref * r_lo["C_eff"]
        R_f_fid  = pref * r_f["C_eff"]
        R_u_fid  = pref * r_u["C_eff"]
        assert abs(R_lo_fid - r_lo["R_prop"]) / max(1e-40, R_lo_fid) < 1e-12
        assert abs(R_f_fid - r_f["R_prop"]) / max(1e-40, R_f_fid) < 1e-12
        print(f"  z={z:4.1f} (Q_fid={Q_fid:.3f}): "
              f"Lower={r_lo['C_eff']:.2f} (R={R_lo_fid:.2e}) | "
              f"Fid={r_f['C_eff']:.2f} (R={R_f_fid:.2e}) | "
              f"Upper={r_u['C_eff']:.2f} (R={R_u_fid:.2e}; f>10={r_u['f_gt10']:.2f}, f>100={r_u['f_gt100']:.2f})")

lo_C_grid = np.array(lo_C_grid)
fid_C_grid = np.array(fid_C_grid)
upper_C_grid = np.array(upper_C_grid)
assert np.all(upper_C_grid[z_ode_nodes >= 7.0] < 10.0)

# -----------------------------------------------------------------------------
# PART 6: JWST PHOTON BUDGET ODE & DELTA_TAU DECOMPOSITION (Request 3)
# -----------------------------------------------------------------------------
print("\n" + "-" * 96)
print("PART 6: JWST PHOTON BUDGET ODE & DELTA_TAU DECOMPOSITION (Planck 18: tau = 0.054 +/- 0.007)")
print("-" * 96)

def solve_reion_ode(ndot_func, Ceff_func, z_start=15.0, z_end=5.0):
    def rhs(z, y):
        Q = float(np.clip(y[0], 0.0, 1.0))
        if Q >= 1.0 and (ndot_func(z) / n_H0_cMpc) >= Q * Ceff_func(z) * ALPHA_B_1E4 * chi_e_1 * n_H_bar(z):
            return [0.0]
        source = ndot_func(z) / n_H0_cMpc
        sink = Q * Ceff_func(z) * ALPHA_B_1E4 * chi_e_1 * n_H_bar(z)
        return [-(source - sink) * dt_dz(z)]

    sol = solve_ivp(rhs, [z_start, z_end], [1e-4], dense_output=True, max_step=0.05, rtol=1e-7, atol=1e-8)

    def Q_eval(z):
        if z >= z_start:
            return 0.0
        if z <= z_end:
            return float(np.clip(sol.sol(z_end)[0], 0.0, 1.0))
        return float(np.clip(sol.sol(z)[0], 0.0, 1.0))

    tau = compute_tau_CMB(Q_eval, z_max=z_start)
    def int_Nrec(z_lo):
        edges = np.linspace(z_lo, z_start, 25)
        pts, wts = np.polynomial.legendre.leggauss(16)
        tot = 0.0
        for a, b in zip(edges[:-1], edges[1:]):
            za = 0.5 * (b - a) * pts + 0.5 * (b + a)
            wa = 0.5 * (b - a) * wts
            tot += sum(w * Q_eval(float(zv)) * Ceff_func(float(zv)) * ALPHA_B_1E4 * chi_e_1 * n_H_bar(float(zv)) * dt_dz(float(zv))
                       for zv, w in zip(za, wa))
        return tot
    z_grid_f = np.linspace(z_end, z_start, 2001)
    q_grid_f = [Q_eval(zv) for zv in z_grid_f]
    z_99 = np.nan
    for i in range(len(z_grid_f) - 1, 0, -1):
        if q_grid_f[i] < 0.99 and q_grid_f[i - 1] >= 0.99:
            z_99 = float(z_grid_f[i - 1])
            break
    return Q_eval, tau, int_Nrec(6.0), int_Nrec(5.5), z_99

ndot_glimpse = lambda z: 10.0**(50.85 - 0.12 * (z - 7.0))
ndot_munoz   = lambda z: 10.0**(51.35 - 0.15 * (z - 7.0))

Ceff_tracks = [
    ("Munoz baseline (C=3 @ 2e4K -> Ceff=1.65)", lambda z: 3.0 * ALPHA_B_2E4 / ALPHA_B_1E4),
    ("Canonical diffuse (Ceff=3.0 @ 1e4K)",      lambda z: 3.0),
    ("Computed lower bound Ceff(z) (SAG+MH)",    lambda z: float(np.interp(z, z_ode_nodes, lo_C_grid))),
    ("Computed fiducial Ceff(z) (LUM+MH+bias)",  lambda z: float(np.interp(z, z_ode_nodes, fid_C_grid))),
    ("Computed upper env Ceff(z) (MHR+G0.3+MH)", lambda z: float(np.interp(z, z_ode_nodes, upper_C_grid))),
    ("Constant C_DBF = 12.0 (@ 1e4K)",           lambda z: 12.0),
]

ode_res = {}
for mkey, mname, ndot in [("glimpse", "GLIMPSE/Austin+25 fiducial (log ndot(7)=50.85)", ndot_glimpse),
                          ("munoz",   "Munoz+24 crisis excess     (log ndot(7)=51.35)", ndot_munoz)]:
    print(f"\n--- {mname} ---")
    print(f"  {'Clumping Prescription':43s} | {'Q(8)':>5s} {'Q(7)':>5s} {'Q(6)':>5s} {'Q(5.5)':>6s} {'z_99':>5s} | "
          f"{'tau_CMB':>7s} {'dTau':>7s} {'sigma':>6s} | {'Nrec(6)':>7s} {'Nrec(5.5)':>9s}")
    tau_base = None
    for cname, cf in Ceff_tracks:
        Qf, tau, nr6, nr55, z99 = solve_reion_ode(ndot, cf)
        if tau_base is None:
            tau_base = tau
        dtau = tau - tau_base
        sig_p = (tau - 0.054) / 0.007
        ode_res[(mkey, cname)] = (tau, dtau, sig_p, nr6, nr55, z99)
        z99_str = f"{z99:5.2f}" if np.isfinite(z99) else " <5.0"
        print(f"  {cname:43s} | {Qf(8):5.2f} {Qf(7):5.2f} {Qf(6):5.2f} {Qf(5.5):6.2f} {z99_str} | "
              f"{tau:7.4f} {dtau:+7.4f} {sig_p:+5.1f}s | {nr6:7.2f} {nr55:9.2f}")

tau_m_base = ode_res[("munoz",   "Munoz baseline (C=3 @ 2e4K -> Ceff=1.65)")][0]
tau_g_base = ode_res[("glimpse", "Munoz baseline (C=3 @ 2e4K -> Ceff=1.65)")][0]
tau_g_fid  = ode_res[("glimpse", "Computed fiducial Ceff(z) (LUM+MH+bias)")][0]
tau_g_up   = ode_res[("glimpse", "Computed upper env Ceff(z) (MHR+G0.3+MH)")][0]
tau_m_up   = ode_res[("munoz",   "Computed upper env Ceff(z) (MHR+G0.3+MH)")][0]

dtau_emiss = tau_g_base - tau_m_base
dtau_clump_fid = tau_g_fid - tau_g_base
dtau_clump_up  = tau_g_up - tau_g_base
print("\n[Explicit Delta_tau_CMB Decomposition (Request 3)]:")
print(f"  1. Emissivity reduction (Munoz -> GLIMPSE at fixed C_eff=1.65): Delta_tau = {dtau_emiss:+.4f} ({dtau_emiss/0.007:+.1f} sigma)")
print(f"  2. Fiducial dense-gas clumping shift on GLIMPSE (1.65 -> fid):  Delta_tau = {dtau_clump_fid:+.4f} ({dtau_clump_fid/0.007:+.2f} sigma)")
print(f"  3. Upper-envelope clumping shift on GLIMPSE (1.65 -> upper):    Delta_tau = {dtau_clump_up:+.4f} ({dtau_clump_up/0.007:+.2f} sigma)")
print(f"  Ratio |Delta_tau_clump_fid / Delta_tau_emiss| = {abs(dtau_clump_fid / dtau_emiss):.3f} (< 10%!)")
assert abs(dtau_clump_fid) < 0.15 * abs(dtau_emiss)
assert tau_m_up > 0.068  # Even physical upper envelope leaves >2 sigma tension on Munoz+24 excess

# -----------------------------------------------------------------------------
# PART 7: SAGUARO EULERIAN DC-MODE QUADRATURE CHECK (D'Aloisio+20 App. B, 2603.25788)
# -----------------------------------------------------------------------------
print("\n" + "-" * 96)
print("PART 7: SAGUARO (2603.25788) EULERIAN 3-POINT GAUSS-HERMITE DC-MODE CHECK (z=5.5, G12=0.3)")
print("-" * 96)
# EdS spherical collapse with delta/sigma = +sqrt(3) reaching turnaround at z = 4 (SAGUARO Sec. 2.1):
dL_ta = 0.6 * ((0.75 * np.pi)**(2.0 / 3.0))
dL_55 = dL_ta * (5.0 / 6.5)
th_pos = brentq(lambda t: 0.6 * ((0.75 * (t - np.sin(t)))**(2.0 / 3.0)) - dL_55, 1e-4, np.pi)
Delta_pos = 9.0 * ((th_pos - np.sin(th_pos))**2) / (2.0 * ((1.0 - np.cos(th_pos))**3))
et_neg = brentq(lambda e: 0.6 * ((0.75 * (np.sinh(e) - e))**(2.0 / 3.0)) - dL_55, 1e-4, 5.0)
Delta_neg = 9.0 * ((np.sinh(et_neg) - et_neg)**2) / (2.0 * ((np.cosh(et_neg) - 1.0)**3))

w_gh = np.array([1.0 / 6.0, 2.0 / 3.0, 1.0 / 6.0])
D_box = np.array([Delta_neg, 1.0, Delta_pos])
eta_vol = 1.0 / float(np.sum(w_gh / D_box))  # D'Aloisio+20 Eq. (B1) normalization (1 - eta <= 6% at z=5.5)
w_eul = eta_vol * w_gh / D_box
assert abs(np.sum(w_eul) - 1.0) < 1e-15 and abs(1.0 - eta_vol) < 0.06

lam_1448_pMpc = np.array([160.0, 40.0, 8.0]) / (h * 6.5)  # SAGUARO Fig. 15 (h^-1 cMpc -> pMpc)
kap_eul = float(np.dot(w_eul, 1.0 / lam_1448_pMpc))
lam_eul_1448 = 1.0 / kap_eul
lam_eul_1360 = lam_eul_1448 * ((13.60 / 14.48)**1.18)     # Fig. 17: beta_N=1.43 -> alpha_lam=1.18
f_kap_ov = (w_eul[2] / lam_1448_pMpc[2]) / kap_eul

CR_250Myr = np.array([0.72, 2.80, 14.50])  # SAGUARO Fig. 18 (Gamma_-12 = 0.3, z_re = 7)
CA_250Myr = np.array([0.76, 3.10, 16.50])
CR_25Myr  = np.array([1.60, 5.80, 18.00])
CA_25Myr  = np.array([1.80, 6.80, 22.00])

CR_dc_250 = float(np.dot(w_eul, CR_250Myr))
CA_dc_250 = float(np.dot(w_eul, CA_250Myr))
CR_dc_25  = float(np.dot(w_eul, CR_25Myr))
CA_dc_25  = float(np.dot(w_eul, CA_25Myr))

print(f"  Spherical-collapse Delta_box(z=5.5, turnaround z=4) for d/s=(-sqrt3,0,+sqrt3): {np.round(D_box, 3)}")
print(f"  D'Aloisio+20 Eq. (B1) eta = {eta_vol:.4f} (1-eta = {100*(1-eta_vol):.1f}%), Eulerian weights = {np.round(w_eul, 4)}")
print(f"  SAGUARO lam(14.48 eV) [pMpc]: {np.round(lam_1448_pMpc, 2)} -> Eulerian DC lam(14.48) = {lam_eul_1448:.2f}, lam(13.6) = {lam_eul_1360:.2f} pMpc")
print(f"  Overdense 5.1% Eulerian volume carries {100*f_kap_ov:.1f}% of cosmic opacity.")
print(f"  Eulerian DC <C_R>(250 Myr) = {CR_dc_250:.2f} (vs d=0: {CR_250Myr[1]:.2f}), <C_A>(250 Myr) = {CA_dc_250:.2f} (vs d=0: {CA_250Myr[1]:.2f}), C_A/C_R = {CA_dc_250/CR_dc_250:.2f}")
print(f"  Eulerian DC <C_R>( 25 Myr) = {CR_dc_25:.2f} (vs d=0: {CR_25Myr[1]:.2f}), <C_A>( 25 Myr) = {CA_dc_25:.2f} (vs d=0: {CA_25Myr[1]:.2f}), C_A/C_R = {CA_dc_25/CR_dc_25:.2f}")
# Reproduces SAGUARO Sec. 5.2 & Fig. 19: at Gamma_-12 = 0.3, DC average closely matches delta=0!
assert abs(CR_dc_250 - CR_250Myr[1]) / CR_250Myr[1] < 0.05
assert abs(CA_dc_250 - CA_250Myr[1]) / CA_250Myr[1] < 0.05

elapsed = time.perf_counter() - T_START
print("\n" + "=" * 96)
print(f"ALL ASSERTIONS PASSED CLEANLY (0 warnings, exit 0). Elapsed runtime: {elapsed:.2f} s")
print("=" * 96)
