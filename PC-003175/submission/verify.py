#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons Problem PC-003175 (PC-3175):
"Distinguishing competing analytical formulations and empirical constants of
the stochastic ion heating rate."

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no
external files). Runtime target: < 10 seconds.

Data provenance separation:
  - SECTION A embeds exact published table entries and text parameters verbatim
    from primary sources (Xia et al. 2013, Bourouaine & Chandran 2013, Cerri
    et al. 2021, Johnston et al. 2025, Ervin et al. 2026b).
  - SECTION B embeds figure-digitized arrays from Ervin et al. (2026a,
    arXiv:2607.11880) Fig. 2(b) and Fig. 3, with explicit digitization
    uncertainties (sigma_x = 0.005 v_th, sigma_D = 0.08 km^2/s^3,
    sigma_dQ_dig = 0.005) propagated in quadrature with the empirical error band.
"""

import math
import time
import numpy as np
from scipy import integrate, optimize, special

T0 = time.perf_counter()

# =============================================================================
# SECTION A: EXACT PUBLISHED TABLE ENTRIES & PARAMETERS (PRIMARY SOURCES)
# =============================================================================

# A1. Johnston, Squire & Meyrand (2025, PRL 135, 095201, arXiv:2409.07015) Table I
# Columns: (name, beta_i, A/Z, c1_std, c2_std, c1_hat, c2_hat)
J25_TABLE1 = [
    ("F_bal",         0.05, 1.0,  3.46, 0.21, 3.91, 0.20),
    ("R_imbal",       0.05, 1.0,  1.66, 0.19, 2.08, 0.18),
    ("R_imbal_He",    0.05, 2.0,  2.50, 0.30, 2.62, 0.29),
    ("R_imbal_O",     0.05, 3.2,  2.42, 0.18, 2.55, 0.17),
    ("F_imbal_t3",    0.05, 1.0, 19.30, 0.08, 4.85, 0.13),
    ("F_imbal_t6",    0.05, 1.0, 30.49, 0.07, 3.06, 0.14),
    ("F_imbal_t6_lb", 0.01, 1.0, 40.33, 0.08, 4.03, 0.16),
    ("F_imbal_t6_hb", 0.10, 1.0, 19.26, 0.06, 1.94, 0.12),
    ("F_imbal_t6_He", 0.05, 2.0,  5.08, 0.16, 3.81, 0.18),
    ("F_imbal_t6_O",  0.05, 3.2,  2.45, 0.14, 2.83, 0.13),
    ("F_imbal_t10",   0.05, 1.0, 69.90, 0.06, 3.56, 0.15),
]

# A2. Xia et al. (2013, ApJ 776, 90, arXiv:1309.0742) Table 1
# Columns: (run, N_perp, Re, kdL_2pi, krhoL_2pi, beta_i, c2, c1)
XIA13_TABLE1 = [
    ("A",   128,  2400,  29,  10, 0.006, 0.44, 0.83),
    ("B1",  256,  6000,  42,  10, 0.006, 0.41, 1.00),
    ("B2",  256,  6000,  42,  10, 0.033, 0.41, 1.50),
    ("B3",  256,  6000,  42,  10, 0.180, 0.42, 1.60),
    ("B4",  256,  6000,  42,  10, 1.000, 0.41, 3.60),
    ("C1",  512, 15000,  77,  10, 0.006, 0.29, 0.80),
    ("C2",  512, 15000,  77,  20, 0.006, 0.40, 1.10),
    ("C3",  512, 15000,  77,  20, 0.100, 0.37, 0.86),
    ("C4",  512, 15000,  77,  20, 1.000, 0.38, 3.70),
    ("D1", 1024, 38000, 150,  10, 0.006, 0.20, 0.71),
    ("D2", 1024, 38000, 150,  20, 0.006, 0.22, 0.67),
    ("D3", 1024, 38000, 150,  40, 0.006, 0.25, 0.62),
    ("D4", 1024, 38000, 150,  80, 0.006, 0.21, 0.74),
    ("D5", 1024, 38000, 150, 160, 0.006, 0.15, 0.94),
]

# A3. Bourouaine & Chandran (2013, ApJ 774, 96, arXiv:1307.3789) Table 1 (Helios 2)
# Columns: (label, r_AU, T_perp_K, B_T, Q_emp_W_per_kg, dv_p_m_per_s, eps_p, c2_pub)
BC13_TABLE1 = [
    ("DOY 105", 0.29, 7.24e5, 41.7e-9, 4.27e4, 5.15e3, 0.0471, 0.210),
    ("DOY 95",  0.40, 4.36e5, 24.5e-9, 1.72e4, 4.13e3, 0.0486, 0.215),
    ("DOY 76",  0.64, 2.70e5, 12.4e-9, 0.65e4, 3.21e3, 0.0480, 0.202),
]

# A4. Cerri, Arzamasskiy & Kunz (2021, ApJ 916, 120, arXiv:2102.09654) Sec. 4 & Fig. 5b values
# Columns: (label, beta_i0, dB_B0, dui_vA0, xi_rms, xi_eff, K_minus_3, c_star, c_star_lo, c_star_hi, kappa0)
CAK21_DATA = [
    ("beta_i0=1/9", 1.0 / 9.0, 0.042, 0.024, 0.146, 0.173, 0.56, 0.05, 0.045, 0.055, 1.25),
    ("beta_i0=0.3", 0.3,       0.043, 0.021, 0.085, 0.100, 0.28, 0.09, 0.080, 0.110, 1.10),
]

# A5. Ervin et al. (2026b, arXiv:2610.24296) Sec. 3 radial LET fit (r0 = 25 R_sun)
E26B_LET_A = 7.27e-13        # W/m^3
E26B_LET_SIGMA_A = 4.03e-13  # W/m^3
E26B_LET_ALPHA = -4.84
E26B_LET_SIGMA_ALPHA = 1.12

# =============================================================================
# SECTION B: FIGURE-EXTRACTED ARRAYS FROM ERVIN ET AL. (2026a, arXiv:2607.11880)
# =============================================================================
# Extracted via pixel-calibrated marker-centroid detection on the arXiv source
# PNGs `diffusion_coefficient.png` (Fig. 2b, 52 points) and
# `2026Feb2_ICW_SH_emp_J25_norm.png` (Fig. 3, 18 active bins x in [0.25, 1.95]).
# Digitization uncertainties: sigma_x = 0.005 v_th, sigma_D = 0.08 km^2/s^3,
# sigma_dQ_dig = 0.005 (propagated in quadrature with the empirical error band FIG3_SG).

FIG2B_X = np.array([
    0.2708, 0.3626, 0.4545, 0.5464, 0.6382, 0.7301, 0.8220, 0.9138,
    1.0057, 1.0976, 1.1894, 1.2813, 1.3640, 1.4558, 1.5477, 1.6395,
    1.7314, 1.8233, 1.9151, 2.0070, 2.0989, 2.1907, 2.2826, 2.3745,
    2.4663, 2.5582, 2.6409, 2.7327, 2.8246, 2.9164, 3.0083, 3.1002,
    3.1920, 3.2839, 3.3758, 3.4676, 3.5595, 3.6514, 3.7432, 3.8345,
    3.9178, 4.0096, 4.1015, 4.1934, 4.2852, 4.3771, 4.4689, 4.5608,
    4.6527, 4.7445, 4.8364, 4.9283,
])
FIG2B_D = np.array([
    11.506, 15.374, 19.939, 24.504, 28.837, 32.705, 35.800, 37.966,
    39.282, 39.514, 38.895, 37.502, 35.723, 33.479, 31.003, 28.450,
    26.051, 23.808, 21.719, 19.939, 18.469, 17.076, 15.916, 14.833,
    13.827, 12.821, 11.738, 10.732,  9.649,  8.566,  7.560,  6.554,
     5.548,  4.697,  3.846,  3.227,  2.995,  2.531,  2.066,  1.758,
     1.525,  1.370,  1.138,  0.983,  0.906,  0.751,  0.674,  0.596,
     0.519,  0.458,  0.414,  0.414,
])
FIG3_X = np.array([
    0.2504, 0.3492, 0.4513, 0.5598, 0.6307, 0.7399, 0.8440, 0.9472,
    1.0476, 1.1481, 1.2485, 1.3489, 1.4494, 1.5498, 1.6650, 1.7452,
    1.8511, 1.9516,
])
FIG3_DQ = np.array([
    0.0271, 0.0946, 0.1921, 0.3297, 0.5072, 0.6793, 0.8333, 0.9455,
    1.0002, 0.9938, 0.9294, 0.8231, 0.6815, 0.5269, 0.3835, 0.2576,
    0.1631, 0.0923,
])
FIG3_SG = np.array([
    0.0425, 0.0844, 0.1737, 0.2937, 0.3061, 0.4431, 0.5306, 0.6051,
    0.6502, 0.6792, 0.6953, 0.6888, 0.6599, 0.6083, 0.4974, 0.4334,
    0.3025, 0.2059,
])
SIGMA_DQ_DIG = 0.005
SIGMA_D_DIG = 0.08


# =============================================================================
# SHARED HIGH-ACCURACY NUMERICAL KERNELS
# =============================================================================

_A_GRID = np.concatenate(([0.0], np.geomspace(1e-4, 1e3, 350)))
_I3_GRID = np.array([
    integrate.quad(lambda z: 2.0 * z**4 * np.exp(-z**2 - a / z), 1e-12, 16.0, limit=150, epsabs=0.0, epsrel=1e-11)[0]
    for a in _A_GRID
])
_I2_GRID = np.array([
    integrate.quad(lambda z: 2.0 * z**3 * np.exp(-z**2 - a / z), 1e-12, 16.0, limit=150, epsabs=0.0, epsrel=1e-11)[0]
    for a in _A_GRID
])
_LOG_A = np.log(_A_GRID[1:])
_LOG_I3 = np.log(np.maximum(_I3_GRID[1:], 1e-300))
_LOG_I2 = np.log(np.maximum(_I2_GRID[1:], 1e-300))
_GH_X, _GH_W = np.polynomial.hermite.hermgauss(64)
_GH_XI = np.sqrt(2.0) * _GH_X
_GH_PROB = _GH_W / np.sqrt(np.pi)

BETA_C25 = float(2.0 * special.lambertw(0.5).real)


def K_n(n, z):
    """Exact n-th cyclotron harmonic Bessel kernel K_n(z) = [2 n J_n(z) / z]^2."""
    z = np.asarray(z, dtype=float)
    out = np.zeros_like(z)
    m = z == 0.0
    if n == 1:
        out[m] = 1.0
    nz = ~m
    out[nz] = (2.0 * n * special.jv(n, z[nz]) / z[nz]) ** 2
    return out


def dKn_dz(n, z):
    """Exact cancellation-free derivative dK_n(z)/dz = (8 n^2 J_n(z)/z^2) * [(n-1)J_n(z)/z - J_{n+1}(z)]."""
    Jn = special.jv(n, z)
    return (8.0 * (n**2) * Jn / (z**2)) * ((n - 1.0) * Jn / z - special.jv(n + 1, z))


def intermittency_I_and_Xeff(pdf_type, param, gammas):
    """
    Compute I(gamma; P) = <X^3 exp(-gamma/X)> and X_eff(gamma; P) = I / (-dI/dgamma)
    for unit-second-moment (<X^2> = 1) amplitude PDF families.
    """
    gammas = np.atleast_1d(np.asarray(gammas, dtype=float))
    if pdf_type == "rms":
        return np.exp(-gammas), np.ones_like(gammas)

    if pdf_type == "rayleigh2d":
        aa = gammas
        v3 = np.where(aa < 1e-4, _I3_GRID[0], np.exp(np.interp(np.log(np.maximum(aa, 1e-4)), _LOG_A, _LOG_I3)))
        v2 = np.where(aa < 1e-4, _I2_GRID[0], np.exp(np.interp(np.log(np.maximum(aa, 1e-4)), _LOG_A, _LOG_I2)))
        return v3, v3 / v2

    if pdf_type == "castaing2d":
        lam = float(param)
        if lam == 0.0:
            return intermittency_I_and_Xeff("rayleigh2d", None, gammas)
        S = np.exp(lam * _GH_XI - lam**2)
        I_out = np.empty_like(gammas)
        X_out = np.empty_like(gammas)
        for idx, g in enumerate(gammas):
            aa = g / S
            v3 = np.where(aa < 1e-4, _I3_GRID[0], np.exp(np.interp(np.log(np.maximum(aa, 1e-4)), _LOG_A, _LOG_I3)))
            v2 = np.where(aa < 1e-4, _I2_GRID[0], np.exp(np.interp(np.log(np.maximum(aa, 1e-4)), _LOG_A, _LOG_I2)))
            i3 = np.sum(_GH_PROB * (S**3) * v3)
            i2 = np.sum(_GH_PROB * (S**2) * v2)
            I_out[idx] = i3
            X_out[idx] = i3 / i2
        return I_out, X_out

    if pdf_type == "lognormal":
        s = float(param)
        if s == 0.0:
            return np.exp(-gammas), np.ones_like(gammas)
        S = np.exp(s * _GH_XI - s**2)
        I_out = np.empty_like(gammas)
        X_out = np.empty_like(gammas)
        for idx, g in enumerate(gammas):
            e = np.exp(-g / S)
            i3 = np.sum(_GH_PROB * (S**3) * e)
            i2 = np.sum(_GH_PROB * (S**2) * e)
            I_out[idx] = i3
            X_out[idx] = i3 / i2
        return I_out, X_out

    if pdf_type == "stretched1d":
        d = float(param)
        a = (special.gamma(3.0 / d) / special.gamma(1.0 / d)) ** (d / 2.0)
        C = d * (a ** (1.0 / d)) / special.gamma(1.0 / d)
        I_out = np.empty_like(gammas)
        X_out = np.empty_like(gammas)
        for idx, g in enumerate(gammas):
            i3 = integrate.quad(lambda x: C * (x**3) * np.exp(-a * (x**d) - g / x), 1e-12, np.inf, limit=250, epsabs=0.0, epsrel=1e-13)[0]
            i2 = integrate.quad(lambda x: C * (x**2) * np.exp(-a * (x**d) - g / x), 1e-12, np.inf, limit=250, epsabs=0.0, epsrel=1e-13)[0]
            I_out[idx] = i3
            X_out[idx] = i3 / i2
        return I_out, X_out

    if pdf_type == "logpoisson":
        beta_lp, mu = float(param[0]), float(param[1])
        qmax = int(mu + 12.0 * math.sqrt(max(mu, 1.0)) + 45)
        qs = np.arange(qmax)
        pq = np.exp(-mu + qs * math.log(max(mu, 1e-300)) - special.gammaln(qs + 1.0)) if mu > 0 else np.eye(1, qmax)[0]
        Sq = (beta_lp**qs) * math.exp(0.5 * mu * (1.0 - beta_lp**2))
        I_out = np.empty_like(gammas)
        X_out = np.empty_like(gammas)
        for idx, g in enumerate(gammas):
            e = np.exp(-g / Sq)
            i3 = np.sum(pq * (Sq**3) * e)
            i2 = np.sum(pq * (Sq**2) * e)
            I_out[idx] = i3
            X_out[idx] = i3 / i2
        return I_out, X_out

    raise ValueError(f"Unknown pdf_type: {pdf_type}")


def fisher_cramer_rao(eps_rms_arr, sigma_lnD_arr, c2_0, pdf_type, param):
    """Exact 2x2 Fisher information and Cramér–Rao lower bounds for (ln c_1, c_2)."""
    eps_rms_arr = np.asarray(eps_rms_arr, dtype=float)
    sigma_lnD_arr = np.asarray(sigma_lnD_arr, dtype=float)
    gam = c2_0 / eps_rms_arr
    _, X_v = intermittency_I_and_Xeff(pdf_type, param, gam)
    s = 1.0 / (eps_rms_arr * X_v)
    w = 1.0 / (sigma_lnD_arr**2)
    W = float(np.sum(w))
    s_bar = float(np.sum(w * s) / W)
    var_s = float(np.sum(w * (s - s_bar) ** 2) / W)
    if var_s <= 1e-24:
        return math.inf, math.inf, 1.0, s_bar, 0.0, float(np.mean(X_v))
    F = np.array([[W, -W * s_bar], [-W * s_bar, W * (s_bar**2 + var_s)]])
    cov = np.linalg.inv(F)
    sig_lnc1 = math.sqrt(cov[0, 0])
    sig_c2 = math.sqrt(cov[1, 1])
    rho = cov[0, 1] / (sig_lnc1 * sig_c2)
    assert abs(sig_c2 - 1.0 / math.sqrt(W * var_s)) / sig_c2 < 1e-11
    assert abs(sig_lnc1 - math.sqrt(1.0 / W + s_bar**2 / (W * var_s))) / sig_lnc1 < 1e-11
    assert abs(rho - s_bar / math.sqrt(s_bar**2 + var_s)) < 1e-11
    return sig_lnc1, sig_c2, rho, s_bar, math.sqrt(var_s), float(np.mean(X_v))


def bowen_hb_eps(x, eps_th=0.035, a_in=1.7, a_sub=3.0, d_tr=3.1, k_tr=1.35, w_tr=0.45, k_s=1.8):
    """Smooth HB local spectral index profile reproducing Bowen et al. (2025, 2509.20654 Fig. 3a,b)."""
    k_arr = 1.0 / np.atleast_1d(np.asarray(x, dtype=float))
    def alpha_of_lnk(u):
        k = math.exp(u)
        return a_in + (a_sub - a_in) / (1.0 + (k_s / k) ** 4) + d_tr * math.exp(-0.5 * ((u - math.log(k_tr)) / w_tr) ** 2)
    ln_EB = np.array([-integrate.quad(alpha_of_lnk, 0.0, math.log(kv), limit=80)[0] for kv in k_arr])
    du_over_du1 = np.sqrt(k_arr * np.exp(ln_EB)) * np.sqrt(1.0 + k_arr**2) / math.sqrt(2.0)
    return eps_th * du_over_du1 / x


def neg_df_supergauss(x, p):
    """
    Negative VDF slope -df_perp/dx (up to positive constant) for the temperature-matched
    super-Gaussian VDF of Ervin et al. (2026b, 2610.24296 Appendix B Eqs. (B1)-(B6)):
      f_perp(x) = [p / (2 pi a_p^2 Gamma(2/p))] exp(-(x/a_p)^p),  a_p = sqrt(Gamma(2/p)/Gamma(4/p)),
    so that <x^2> = 1 for every p > 0.
    """
    a_p = math.sqrt(special.gamma(2.0 / p) / special.gamma(4.0 / p))
    return (x ** (p - 1.0)) * np.exp(-((x / a_p) ** p))


def neg_df_kappa3d(x, kappa):
    """
    Negative VDF slope -df_perp/dx (up to positive constant) for a 3D-projected
    temperature-matched (<x^2> = 1) kappa VDF:
      f_perp(x) ~ [1 + x^2 / (kappa - 3/2)]^(-kappa - 1/2)  (kappa > 3/2).
    """
    b = kappa - 1.5
    return x * ((1.0 + (x**2) / b) ** (-(kappa + 1.5)))


def neg_df_corebeam(x, f_b=0.15, r_sb=2.0):
    """
    Negative VDF slope -df_perp/dx for a temperature-matched (<x^2> = 1) two-component
    perpendicular core + suprathermal halo/beam bi-Maxwellian VDF.
    """
    s_c2 = 1.0 / ((1.0 - f_b) + f_b * (r_sb**2))
    s_b2 = (r_sb**2) * s_c2
    return (1.0 - f_b) * (2.0 * x / (s_c2**2)) * np.exp(-(x**2) / s_c2) + f_b * (2.0 * x / (s_b2**2)) * np.exp(-(x**2) / s_b2)


def j25_exact_flr_weak(x_arr, kh=0.562):
    """
    Exact closed-form FLR n=+-1 J25-QL End Matter Eq. (5) diffusion profile
    for the low-amplitude weak-turbulence branch of End Matter Eq. (3) (W(k) ~ k on [0, k_h]):
      D(x)/D(0) = [4 / (k_h x)^2] * [1 - J_0(k_h x)^2 - J_1(k_h x)^2].
    Globally strictly decreasing for all x > 0 and all k_h > 0, with zero IR cutoff.
    """
    u = kh * np.asarray(x_arr, dtype=float)
    out = np.ones_like(u)
    nz = u > 0.0
    out[nz] = (4.0 / (u[nz] ** 2)) * (1.0 - (special.jv(0, u[nz]) ** 2) - (special.jv(1, u[nz]) ** 2))
    return out


# =============================================================================
# PART 1: VELOCITY-SPACE MEASURE & SUPER-GAUSSIAN NORMALIZATION CHECK
# =============================================================================
print("=" * 78)
print("PART 1: EXACT VELOCITY-SPACE MEASURE & INTEGRATION-BY-PARTS NORMALIZATION")
print("=" * 78)
# Check both unrescaled a=1 and temperature-matched a_p = sqrt(Gamma(2/p)/Gamma(4/p))
# (Ervin et al. 2026b, arXiv:2610.24296 Appendix B Eqs. (B1)-(B6)).
for p in [2.0, 3.0, 4.0, 6.0]:
    a_p = math.sqrt(special.gamma(2.0 / p) / special.gamma(4.0 / p))
    C_p = p / (2.0 * math.pi * (a_p**2) * special.gamma(2.0 / p))
    norm_f = 2.0 * math.pi * integrate.quad(lambda x: x * C_p * math.exp(-((x / a_p) ** p)), 0.0, np.inf)[0]
    v2_mom = 2.0 * math.pi * integrate.quad(lambda x: (x**3) * C_p * math.exp(-((x / a_p) ** p)), 0.0, np.inf)[0]
    q_const = 2.0 * math.pi * integrate.quad(
        lambda x: (x**2) * C_p * (p / (a_p**p)) * (x ** (p - 1.0)) * math.exp(-((x / a_p) ** p)), 0.0, np.inf
    )[0]
    x_pk_unres = ((p + 1.0) / p) ** (1.0 / p)
    x_pk_Tfix = a_p * x_pk_unres
    assert abs(norm_f - 1.0) < 1e-12
    assert abs(v2_mom - 1.0) < 1e-12
    assert abs(q_const - 2.0) < 1e-12
    print(f"  Super-Gaussian p={p:.0f}: a_p={a_p:.4f}, norm={norm_f:.12f}, <x^2>={v2_mom:.12f}, "
          f"q_perp(D=1)={q_const:.12f}, x_pk(D=const,T-fixed)={x_pk_Tfix:.4f} (a=1: {x_pk_unres:.4f})")


# =============================================================================
# PART 2: REPAIRED THEOREM 1, THEOREM 2, AND THEOREM 3
# =============================================================================
print("\n" + "=" * 78)
print("PART 2: THEOREMS 1 (REPAIRED), 2, AND 3")
print("=" * 78)

# Theorem 1(a): Exact peak of E26-J25 (arXiv:2607.11880 End Matter Eq. (8)) for Maxwellian VDF
for gam in [0.0, 1.0, 1.78, 3.0, 6.0]:
    x_an = (-gam + math.sqrt(gam**2 + 16.0)) / 4.0
    x_root = optimize.brentq(lambda x: 2.0 / x - 2.0 * x - gam, 1e-4, 4.0, xtol=1e-15)
    assert abs(x_an - x_root) < 1e-14
    if gam in (1.78, 3.0, 6.0):
        print(f"  Thm 1(a) E26-J25 (2607.11880 Eq. 8) Maxwellian peak at gamma={gam:4.2f}: x_pk={x_an:.4f}")

# Theorem 1(b): Repaired Bessel-Kernel Support Bounds & Counterexample (n = +-1 truncation)
j11 = float(special.jn_zeros(1, 1)[0])
j21 = float(special.jn_zeros(2, 1)[0])
kmax_mono_110 = j11 / 1.10
kmax_mono_disc = j11 / float(FIG2B_X[np.argmax(FIG2B_D)])  # 1.0976
k_pole_030 = j11 / 0.30

# Verify exact derivative identity K_1'(z) = -8 J_1(z) J_2(z) / z^2 < 0 on (0, j_1,1)
z_mono = np.linspace(1e-3, j11 - 1e-4, 2000)
dK1_exact = -8.0 * special.jv(1, z_mono) * special.jv(2, z_mono) / (z_mono**2)
dK1_from_fn = dKn_dz(1, z_mono)
assert np.max(np.abs(dK1_exact - dK1_from_fn)) < 1e-13
assert np.max(dK1_exact) < 0.0

# Exact pairwise reversal and 3.101 counterexample thresholds on (x1, x2) = (0.30, 1.10)
ks_scan = np.linspace(0.01, k_pole_030 - 1e-4, 150000)
r_scan = K_n(1, 1.10 * ks_scan) / K_n(1, 0.30 * ks_scan)
idx_gt1 = int(np.where(r_scan > 1.0)[0][0])
idx_gt31 = int(np.where(r_scan > 3.101)[0][0])
k_pair_110 = optimize.brentq(lambda k: float(K_n(1, 1.10 * k) - K_n(1, 0.30 * k)), ks_scan[idx_gt1 - 1], ks_scan[idx_gt1])
k_emp_3101 = optimize.brentq(lambda k: float(K_n(1, 1.10 * k) / K_n(1, 0.30 * k) - 3.101), ks_scan[idx_gt31 - 1], ks_scan[idx_gt31])
r_at_1260 = float(K_n(1, 1.10 * 12.60) / K_n(1, 0.30 * 12.60))
r_at_1265 = float(K_n(1, 1.10 * 12.65) / K_n(1, 0.30 * 12.65))
assert k_pair_110 > 12.54 and k_emp_3101 > 12.62 and r_at_1265 > 3.101

print(f"\n  Thm 1(b) Repaired n=+-1 Bessel-Kernel Support Bounds (j_1,1 = {j11:.6f}, j_2,1 = {j21:.6f}):")
print(f"    Exact strict-monotonicity support threshold on [0, 1.10]: k_max*rho <= j_1,1/1.10 = {kmax_mono_110:.6f} (discrete x_pk=1.0976: {kmax_mono_disc:.6f})")
print(f"    Exact pairwise support threshold (K1(1.10k) <= K1(0.30k)): k_pair*rho = {k_pair_110:.6f}")
print(f"    Exact empirical-ratio counterexample threshold (ratio = 3.101): k_3.101*rho = {k_emp_3101:.6f} (pole at j_1,1/0.30 = {k_pole_030:.6f})")
print(f"    Explicit single-mode counterexample: k*rho=12.60 -> {r_at_1260:.4f}; k*rho=12.65 -> {r_at_1265:.4f} (> 3.101!)")

# High-k spectral weight-fraction bound: W = (1 - f_hi) W_lo([0, 3.4834]) + f_hi W_hi([3.4834, inf))
ks_fhi = np.linspace(kmax_mono_110, 60.0, 60000)
max_gain_3101 = float(np.max(K_n(1, 1.10 * ks_fhi) - 3.101 * K_n(1, 0.30 * ks_fhi)))
f_hi_min_3101 = 2.101 / (2.101 + max_gain_3101)
max_gain_1000 = float(np.max(K_n(1, 1.10 * ks_fhi) - K_n(1, 0.30 * ks_fhi)))
def_lo_0562 = float(K_n(1, 0.30 * 0.562) - K_n(1, 1.10 * 0.562))
f_hi_min_1000 = def_lo_0562 / (def_lo_0562 + max_gain_1000)
assert f_hi_min_3101 > 0.9997 and f_hi_min_1000 > 0.994
print(f"    Universal high-k weight-fraction bound: ratio > 3.101 requires f_hi > {f_hi_min_3101*100:.4f}% (1-f_hi < {(1-f_hi_min_3101)*100:.4f}%) for ANY W_lo on [0, 3.4834]; ratio > 1.0 (W_lo at 0.562) requires f_hi > {f_hi_min_1000*100:.3f}%")

# Theorem 1(c): Full Cyclotron-Harmonic Sum S(z; q) = sum_{n>=1} q^{n-1} K_n(z) & Power-Law Parallel Weights
# Note M26 Eqs. (3.16), (3.32), (4.4): D ~ exp(-2/eta_k) = exp(-c_2 Omega_i / (k_perp alpha_k delta b_k)),
# so q = exp(-2 / eta_k) = exp(-c_2 Omega_i / (k_perp alpha_k delta b_k)).
zs_harm = np.linspace(0.02, 20.0, 2500)
Kn_z = np.array([K_n(n, zs_harm) for n in range(1, 81)])
dKn_z = np.array([dKn_dz(n, zs_harm) for n in range(1, 81)])
graf_err = float(np.max(np.abs(np.sum(Kn_z, axis=0) - 1.0)))
assert graf_err < 1e-13

# Finite-interval strict monotonicity thresholds q_mono(z_max) on (0, 20] and (0, 43]
q_mono_20 = optimize.brentq(lambda q: float(np.max((q ** np.arange(80)) @ dKn_z)), 0.05, 0.35)
zs_43 = np.linspace(3.5, 43.0, 2200)
dKn_43 = np.array([dKn_dz(n, zs_43) for n in range(1, 111)])
q_mono_43 = optimize.brentq(lambda q: float(np.max((q ** np.arange(110)) @ dKn_43)), 0.25, 0.50)

# Exact asymptotic falsification of global monotonicity on (0, inf):
# For every q in [0, 1), S'(z; q) ~ -(8/(pi z^3)) [(1-q)/(1+q)^3] cos(2z) changes sign infinitely often!
# Verify exact first positive-slope reversal z_rev > 20 immediately past z=20 at q = q_mono_20, and > 43 at q = 0.40:
def _eval_dS(zv, q, nmax=90):
    ns_a = np.arange(1, nmax + 1)
    return float(np.sum((q ** (ns_a - 1)) * np.array([dKn_dz(int(n), zv) for n in ns_a])))

z_rev_20 = optimize.brentq(lambda zv: _eval_dS(zv, q_mono_20, 80), 20.0, 20.4)
zg_40 = np.linspace(45.0, 49.0, 200)
dSg_40 = np.array([_eval_dS(zv, 0.40, 120) for zv in zg_40])
i40 = int(np.where(dSg_40 > 0.0)[0][0])
z_rev_40 = optimize.brentq(lambda zv: _eval_dS(zv, 0.40, 120), zg_40[i40 - 1], zg_40[i40])
assert _eval_dS(20.40, q_mono_20, 80) > 0.0 and float(np.max(dSg_40)) > 0.0

# TRUE GLOBAL pairwise thresholds over ALL k in (0, inf):
# Scan densely across the first 25 zeros j_{1,m}/0.30 (k up to ~260) AND check exact asymptotic large-k phase bound.
j1_25 = special.jn_zeros(1, 25)
ks_glob = np.unique(np.concatenate(
    [np.linspace(1.0, 120.0, 4000)] +
    [np.linspace(jz / 0.30 - 0.30, jz / 0.30 + 0.30, 120) for jz in j1_25]
))
Kn11_g = np.array([K_n(n, 1.10 * ks_glob) for n in range(1, 31)])
Kn03_g = np.array([K_n(n, 0.30 * ks_glob) for n in range(1, 31)])
q_pair_glob = optimize.brentq(lambda q: float(np.max(((q ** np.arange(30)) @ Kn11_g) / ((q ** np.arange(30)) @ Kn03_g))) - 1.0, 1e-4, 0.02)
q_3101_glob = optimize.brentq(lambda q: float(np.max(((q ** np.arange(30)) @ Kn11_g) / ((q ** np.arange(30)) @ Kn03_g))) - 3.101, 1e-4, 0.02)
k_peak_glob = float(ks_glob[int(np.argmax(((q_pair_glob ** np.arange(30)) @ Kn11_g) / ((q_pair_glob ** np.arange(30)) @ Kn03_g)))])

# Asymptotic large-k phase bound for S(1.10k; q)/S(0.30k; q) as k -> inf
th_as = np.linspace(0.0, 6.0 * np.pi, 12000)
def _asym_pair_sup(q):
    Aq = (1.0 + q) / ((1.0 - q) ** 3)
    Bq = (1.0 - q) / ((1.0 + q) ** 3)
    return ((0.30 / 1.10) ** 3) * float(np.max((Aq - Bq * np.sin((11.0 / 3.0) * th_as)) / (Aq - Bq * np.sin(th_as))))

q_pair_asym = optimize.brentq(lambda q: _asym_pair_sup(q) - 1.0, 1e-4, 0.02)
assert q_pair_asym < q_pair_glob  # Confirms finite-k peak at 3rd zero k=33.85 governs global supremum!
assert _asym_pair_sup(q_pair_glob) < 1.0

# Check strict monotonicity on (0, j_1,1] for all q in [0, 0.95]
m_j11 = zs_harm <= j11
for qt in [0.0, 0.05, 0.2, 0.5, 0.95]:
    assert float(np.max(((qt ** np.arange(80)) @ dKn_z)[m_j11])) < 0.0

print(f"\n  Thm 1(c) Full Harmonic Sum S(z; q) = sum_{{n>=1}} q^(n-1) [2 n J_n(z)/z]^2 (q = exp(-2/eta_k)):")
print(f"    Graf sum-rule check max|sum K_n(z) - 1| on [0.02, 20] = {graf_err:.3e}")
print(f"    Strict decrease on (0, j_1,1] verified for ALL q in [0, 0.95]")
print(f"    NO global strict monotonicity on (0, inf) for any q < 1 (asymptotic S'(z;q) ~ -8/(pi z^3)[(1-q)/(1+q)^3] cos(2z)):")
print(f"      Finite-interval monotonicity: q_mono(z<=20)={q_mono_20:.6f} (eta_k={-2.0/math.log(q_mono_20):.4f}; first S'>0 at z_rev={z_rev_20:.4f});")
print(f"      q_mono(z<=43)={q_mono_43:.6f} (eta_k={-2.0/math.log(q_mono_43):.4f}; at q=0.40 first S'>0 at z_rev={z_rev_40:.4f})")
print(f"    TRUE GLOBAL pairwise thresholds (ALL k in (0, inf), governed by 3rd zero k={k_peak_glob:.3f}; asym tail q={q_pair_asym:.6f}):")
print(f"      S(1.10k;q) <= S(0.30k;q) for all k>0 iff q >= q_pair^glob = {q_pair_glob:.6f} (eta_k >= {-2.0/math.log(q_pair_glob):.4f}, eta_k/2 >= {-1.0/math.log(q_pair_glob):.4f})")
print(f"      Ratio <= 3.101 for all k>0 iff q >= q_3.101^glob = {q_3101_glob:.6f} (eta_k >= {-2.0/math.log(q_3101_glob):.4f})")

# Power-law parallel weights w_n = n^(-alpha_par) over k in [5, 200] vs pure n=2 cyclotron resonance
ks_pl = ks_glob[(ks_glob >= 5.0) & (ks_glob <= 200.0)]
Kn11_pl = np.array([K_n(n, 1.10 * ks_pl) for n in range(1, 61)])
Kn03_pl = np.array([K_n(n, 0.30 * ks_pl) for n in range(1, 61)])
for ap in [0.5, 1.0, 2.0, 3.0, 5.0, 7.0]:
    w_pl = (np.arange(1, 61, dtype=float)) ** (-ap)
    rmax_pl = float(np.max((w_pl @ Kn11_pl) / (w_pl @ Kn03_pl)))
    assert rmax_pl < 1.0 and float(np.max(((np.arange(1, 81, dtype=float) ** (-ap)) @ dKn_z)[m_j11])) < 0.0
    if ap in (0.5, 1.0, 2.0, 3.0, 7.0):
        print(f"    Power-law parallel weights w_n=n^(-{ap:.1f}): max S(1.1k)/S(0.3k) on [5,200] = {rmax_pl:.5f} < 1")
print(f"    Contrast — pure n=2 resonance (non-monotone w_2 > w_1): lim_{{k->0}} K_2(1.1k)/K_2(0.3k) = (1.1/0.3)^2 = {(1.1/0.3)**2:.4f}")

# Theorem 1(d): Spectrum-Integrated M26 (Eq. 4.6) & Exact J25-QL (End Matter Eqs. 3, 5, 6) Checks
print("\n  Thm 1(d) Spectrum-Integrated Bessel Models on Physical Imbalanced HB & Balanced KAW Spectra:")
# Verify exact J25 End Matter Eq. (3) reproduces Eq. (6) (strong branch) & line 69 (weak branch)
for rho_lam, du_vth, vpar_vA in [(0.562, 0.05, 0.1), (0.8, 2.0, 0.2)]:
    kap1 = 1.0 / (1.0 + vpar_vA)
    k_cb = (kap1 ** 1.5) * (rho_lam ** -0.5) * (du_vth ** -1.5)
    val_num = integrate.quad(
        lambda kp: (rho_lam**2) * (du_vth**6) * (kap1**-5) * kp if kp <= k_cb else (rho_lam**(1.0 / 3.0)) * du_vth * (kp ** (-7.0 / 3.0)),
        0.0, rho_lam, points=[k_cb] if k_cb < rho_lam else None, epsrel=1e-12
    )[0]
    val_ex = 0.25 * rho_lam * (du_vth**3) * (5.0 * (1.0 + vpar_vA)**2 - 3.0 * (rho_lam**-2) * (du_vth**-2)) if k_cb < rho_lam else 0.5 * (rho_lam**4) * (du_vth**6) * ((1.0 + vpar_vA)**5)
    assert abs(val_num - val_ex) / val_ex < 1e-12

# Verify exact closed-form FLR J25-QL Eq. (5) for low-amplitude weak branch W(k) ~ k on [0, 0.562]
kh_j25 = 0.562
for x_chk in [0.30, 1.10, 4.93]:
    q_chk = (2.0 / (kh_j25**2)) * integrate.quad(lambda k: k * float(K_n(1, k * x_chk)), 0.0, kh_j25, epsrel=1e-13)[0]
    assert abs(q_chk - float(j25_exact_flr_weak(x_chk, kh_j25))) < 1e-13
r_j25_exact = float(j25_exact_flr_weak(1.10, kh_j25) / j25_exact_flr_weak(0.30, kh_j25))
# Also check piecewise strong-turbulence Eq. (3) at k_CB = 0.10 inside [0, 0.562]
r_j25_pw10 = integrate.quad(lambda k: (k / 0.10 if k <= 0.10 else (k / 0.10) ** (-7.0 / 3.0)) * float(K_n(1, 1.10 * k)), 0.0, kh_j25, points=[0.10])[0] / \
             integrate.quad(lambda k: (k / 0.10 if k <= 0.10 else (k / 0.10) ** (-7.0 / 3.0)) * float(K_n(1, 0.30 * k)), 0.0, kh_j25, points=[0.10])[0]
r_single_k = float(K_n(1, 1.10 * 0.562) / K_n(1, 0.30 * 0.562))
print(f"    J25-QL Eq.(3)->Eq.(6) exact integral verified (<1e-12); FLR Eq.(5) exact closed-form [4/(k_h x)^2][1-J0^2-J1^2] verified (<1e-13):")
print(f"    J25-QL Eq.(6) (z<<1): 1.0000 | J25-QL Eq.(5) exact W~k (k<=0.562): {r_j25_exact:.5f} (piecewise k_CB=0.10: {r_j25_pw10:.5f}) | Single-k (0.562, ours): {r_single_k:.5f}")

for kmax in [3.4834, 10.0, 43.0]:
    kg = np.geomspace(0.05, kmax, 400)
    eps_kr = bowen_hb_eps(1.0 / kg, eps_th=0.035)
    db_k = (eps_kr / kg) / np.sqrt(1.0 + kg**2)
    g0_k = special.ive(0, 0.5 * (kg**2))
    ak = kg * np.sqrt(0.5 * (1.0 + 1.0 / (1.0 - g0_k)))
    ek = kg * ak * db_k
    Im_k, _ = intermittency_I_and_Xeff("castaing2d", 0.47, 0.34 / ek)
    Wk_int = ((kg**4) / (ak * ((1.0 - g0_k) ** 2))) * kg * (db_k**3) * Im_k
    Wk_rms = ((kg**4) / (ak * ((1.0 - g0_k) ** 2))) * kg * (db_k**3) * np.exp(-0.34 / ek)
    m_sub = kg <= j11 / 1.10
    r_int = float(np.trapezoid(Wk_int * K_n(1, 1.10 * kg) / kg, kg) / np.trapezoid(Wk_int * K_n(1, 0.30 * kg) / kg, kg))
    r_rms = float(np.trapezoid(Wk_rms * K_n(1, 1.10 * kg) / kg, kg) / np.trapezoid(Wk_rms * K_n(1, 0.30 * kg) / kg, kg))
    f_bare = float(np.trapezoid(Wk_int[m_sub] / kg[m_sub], kg[m_sub]) / np.trapezoid(Wk_int / kg, kg))
    f_eff03 = float(np.trapezoid(Wk_int[m_sub] * K_n(1, 0.30 * kg[m_sub]) / kg[m_sub], kg[m_sub]) / np.trapezoid(Wk_int * K_n(1, 0.30 * kg) / kg, kg))
    f_eff11 = float(np.trapezoid(Wk_int[m_sub] * K_n(1, 1.10 * kg[m_sub]) / kg[m_sub], kg[m_sub]) / np.trapezoid(Wk_int * K_n(1, 1.10 * kg) / kg, kg))
    assert r_int < 1.0 and r_rms < 1.0
    print(f"    M26 Eq.(4.6) HB spec-int (k_max={kmax:5.2f}): bare(k<=3.48)={f_bare:.4f}, K1-eff(x=0.3/1.1)={f_eff03:.4f}/{f_eff11:.4f}, D_int(1.1)/D_int(0.3)={r_int:.5f}, D_rms={r_rms:.5f}")

# Balanced KAW M26 integral up to electron scale k_max = 43 (both n=+-1 and full harmonic sum)
kg_b = np.geomspace(0.05, 43.0, 400)
g0_b = special.ive(0, 0.5 * (kg_b**2))
ak_b = kg_b * np.sqrt(0.5 * (1.0 + 1.0 / (1.0 - g0_b)))
for db_s in [0.05, 0.15, 0.25]:
    db_b = db_s * np.where(kg_b <= 1.0, kg_b ** (-1.0 / 3.0), kg_b ** (-0.75))
    ek_b = kg_b * ak_b * db_b
    qk_b = np.exp(-0.34 / ek_b)
    Wk_b = ((kg_b**4) / (ak_b * ((1.0 - g0_b) ** 2))) * kg_b * (db_b**3) * qk_b
    r_b_n1 = float(np.trapezoid(Wk_b * K_n(1, 1.10 * kg_b) / kg_b, kg_b) / np.trapezoid(Wk_b * K_n(1, 0.30 * kg_b) / kg_b, kg_b))
    S11_b = sum((qk_b ** (n - 1)) * K_n(n, 1.10 * kg_b) for n in range(1, 41))
    S03_b = sum((qk_b ** (n - 1)) * K_n(n, 0.30 * kg_b) for n in range(1, 41))
    r_b_full = float(np.trapezoid(Wk_b * S11_b / kg_b, kg_b) / np.trapezoid(Wk_b * S03_b / kg_b, kg_b))
    assert r_b_n1 < 1.0 and r_b_full < 1.0
    print(f"    M26 Balanced KAW (k_max=43, db*={db_s:.2f}): D_n1(1.1)/D_n1(0.3)={r_b_n1:.5f}, D_full(1.1)/D_full(0.3)={r_b_full:.5f}")

# Single-mode Bessel peak locations (explicitly labeled as our own single-k simplification)
for kh in [0.562, 1.0, 2.0, 4.0]:
    xpk_M = optimize.minimize_scalar(lambda x, k=kh: -(x**3) * float(K_n(1, k * x)) * math.exp(-(x**2)), bounds=(1e-3, 3.0), method="bounded", options={"xatol": 1e-12}).x
    a4 = math.sqrt(special.gamma(0.5) / special.gamma(1.0))
    xpk_p4 = optimize.minimize_scalar(lambda x, k=kh: -(x**5) * float(K_n(1, k * x)) * math.exp(-((x / a4) ** 4)), bounds=(1e-3, 3.0), method="bounded", options={"xatol": 1e-12}).x
    xpk_DE = 1.8411837813406593 / kh
    print(f"    Single-k Bessel simplification (k_h*rho={kh:5.3f}): x_pk(dQ,p=2)={xpk_M:.4f}, x_pk(dQ,p=4,T-fix)={xpk_p4:.4f}, x_pk(D_E)={xpk_DE:.4f}")

# Theorem 2: Exact critical spectral indices for scale-dependent KC16/B25 with KAW conversion
alpha_for_102 = (2.0 * 1.02 + 11.0) / 3.0
print(f"\n  Thm 2 KAW critical indices: rising D_perp requires alpha_B > 11/3 = {11/3:.4f}; low-x exp-suppression requires alpha_B > 5.0")
print(f"  Thm 2 PSP E8 slope v_perp^1.02 matches KAW transition slope alpha_B = {alpha_for_102:.3f}")

# Theorem 3: Generalized Algebraic-vs-Exponential Velocity-Integrated Crossover
# Generalizes Cerri et al. (2021, arXiv:2102.09654) Appendix B (Eqs. B10, B18) to arbitrary p, h.
print("\n  Thm 3 Generalized algebraic crossover (h < 1, generalizing Cerri 2021 Appendix B Eqs. B10/B18) at gamma=40:")
for label, p_val, h_val in [
    ("GS95 AW (p=2, h=1/3, Cerri App B)",    2.0,  1.0 / 3.0),
    ("Boldyrev AW (p=2, h=1/4, KC16)",       2.0,  1.0 / 4.0),
    ("Balanced KAW a=2 (p=2, h=-1/6)",       2.0, -1.0 / 6.0),
    ("Balanced KAW a=1 (p=2, h=-1/3)",       2.0, -1.0 / 3.0),
    ("Flat-top p=4 GS95 AW (p=4, h=1/3)",    4.0,  1.0 / 3.0),
    ("Flat-top p=4 KAW a=2 (p=4, h=-1/6)",   4.0, -1.0 / 6.0),
]:
    gam_t = 40.0
    m_exp = (p_val + 1.0 + 3.0 * h_val) / (1.0 - h_val)
    beta_tot = 3.0 + m_exp
    assert abs(beta_tot - (p_val + 4.0) / (1.0 - h_val)) < 1e-12
    C_alg = (p_val**2 / ((1.0 - h_val) * special.gamma(2.0 / p_val))) * special.gamma(m_exp)
    q_asym = C_alg * (gam_t ** (-m_exp))
    q_num = (p_val**2 / special.gamma(2.0 / p_val)) * integrate.quad(
        lambda x: (x ** (p_val + 3.0 * h_val)) * np.exp(-(x**p_val) - gam_t * (x ** (1.0 - h_val))),
        0.0, 5.0, limit=200
    )[0]
    rel_err = abs(q_num - q_asym) / q_num
    assert rel_err < 0.015
    print(f"    {label:38s}: Q ~ eps_th^{beta_tot:5.2f} (exact {p_val+4:.0f}/(1-h)), rel_err(gam=40)={rel_err:.4%}")

p_st, h_st = 2.0, 1.25
eta_exp = p_st / (p_st + h_st - 1.0)
A_sad = ((p_st + h_st - 1.0) / p_st) * ((p_st / (h_st - 1.0)) ** ((h_st - 1.0) / (p_st + h_st - 1.0)))
gam_st = 200.0
x_sad0 = ((h_st - 1.0) * gam_st / p_st) ** (1.0 / (p_st + h_st - 1.0))
phi0 = x_sad0**p_st + gam_st * (x_sad0 ** (1.0 - h_st))
assert abs(phi0 - A_sad * (gam_st ** eta_exp)) / phi0 < 1e-12
x_eff = optimize.brentq(lambda x: p_st * (x ** (p_st - 1.0)) - gam_st * (h_st - 1.0) * (x ** (-h_st)) - (p_st + 3.0 * h_st) / x, 0.1, 30.0)
phi_eff = x_eff**p_st + gam_st * (x_eff ** (1.0 - h_st)) - (p_st + 3.0 * h_st) * math.log(x_eff)
phi2_eff = p_st * (p_st - 1.0) * (x_eff ** (p_st - 2.0)) + gam_st * (h_st - 1.0) * h_st * (x_eff ** (-h_st - 1.0)) + (p_st + 3.0 * h_st) / (x_eff**2)
q_st_scaled = (p_st**2 / special.gamma(2.0 / p_st)) * integrate.quad(
    lambda x: math.exp(-(x**p_st + gam_st * (x ** (1.0 - h_st)) - (p_st + 3.0 * h_st) * math.log(x) - phi_eff)),
    0.2, 20.0, limit=250
)[0]
q_lap_scaled = (p_st**2 / special.gamma(2.0 / p_st)) * math.sqrt(2.0 * math.pi / phi2_eff)
rel_lap = abs(q_lap_scaled - q_st_scaled) / q_st_scaled
assert rel_lap < 0.005
print(f"  Thm 3 Exponential restoration (alpha_B=5.5, h=1.25, p=2): ln Q ~ -{A_sad:.4f} * gamma^({eta_exp:.4f}), full Laplace rel_err(gam=200)={rel_lap:.3%}")


# =============================================================================
# PART 3: VELOCITY-RESOLVED COMPARISON (IMBALANCED EMPIRICAL & BALANCED PREDICTIONS)
# =============================================================================
print("\n" + "=" * 78)
print("PART 3: IMBALANCED PSP E8 EMPIRICAL COMPARISON & BALANCED MODEL PREDICTIONS")
print("=" * 78)

# 3A. Empirical PSP E8 diagnostics from digitized 2607.11880 Fig. 2(b) and Fig. 3
m_lo_emp = FIG2B_X < 1.0
slope_emp = float(np.polyfit(np.log(FIG2B_X[m_lo_emp]), np.log(FIG2B_D[m_lo_emp]), 1)[0])
xpk_D_emp = float(FIG2B_X[np.argmax(FIG2B_D)])
Dmax_emp = float(np.max(FIG2B_D))
ratio_D_emp = float(np.interp(1.10, FIG2B_X, FIG2B_D) / np.interp(0.30, FIG2B_X, FIG2B_D))
ratio_D_disc = float(FIG2B_D[np.argmax(FIG2B_D)] / FIG2B_D[0])
xpk_Q_emp = float(FIG3_X[np.argmax(FIG3_DQ)])
m_hi = FIG2B_X >= 1.2
res_tail = optimize.minimize(
    lambda par: np.sum((np.log(FIG2B_D[m_hi]) - (par[0] - par[1] * (FIG2B_X[m_hi] ** par[2]))) ** 2),
    [4.0, 0.3, 1.7],
)
b_tail, q_tail = float(res_tail.x[1]), float(res_tail.x[2])
assert abs(slope_emp - 1.0135) < 0.005
assert abs(Dmax_emp - 39.514) < 0.01
print(f"  PSP E8 digitized checks: slope(v<v_th)={slope_emp:.3f} (paper 1.02), peak D={Dmax_emp:.2f} km^2/s^3 at x={xpk_D_emp:.4f}")
print(f"  PSP E8 D(1.10)/D(0.30)={ratio_D_emp:.3f} (+-0.025 dig), discrete D(1.098)/D(0.271)={ratio_D_disc:.3f}, peak dQ at x={xpk_Q_emp:.3f}, tail exp(-{b_tail:.2f} x^{q_tail:.2f})")

sig_q_tot = np.sqrt(FIG3_SG**2 + SIGMA_DQ_DIG**2)
d_at_xq = np.interp(FIG3_X, FIG2B_X, FIG2B_D)
D_emp_18 = d_at_xq / np.max(d_at_xq)
D_emp_52 = FIG2B_D / np.max(FIG2B_D)
neg_df_emp = FIG3_DQ / ((FIG3_X**2) * d_at_xq)  # NON-INDEPENDENT weighting factor (for transparency comparison only)

def build_e8_models(x_arr, k_tr=1.35, eps_th=0.035):
    eps_x = bowen_hb_eps(x_arr, eps_th=eps_th, k_tr=k_tr)
    I_kc_int, _ = intermittency_I_and_Xeff("castaing2d", 0.47, 0.34 / eps_x)
    I_kc_rms = np.exp(-0.34 / eps_x)
    I_j25e, _ = intermittency_I_and_Xeff("castaing2d", 0.47, 0.34 * x_arr / 0.045)
    g0_x = special.ive(0, 0.5 / (x_arr**2))
    alpha_x = (1.0 / x_arr) * np.sqrt(0.5 * (1.0 + 1.0 / (1.0 - g0_x)))
    sig_krehm_x = (0.5 / (x_arr**2) / (1.0 - g0_x)) / alpha_x
    eps_cak = eps_x / np.sqrt(1.0 + 1.0 / (x_arr**2)) * sig_krehm_x
    I_cak, _ = intermittency_I_and_Xeff("castaing2d", 0.47, 0.34 / eps_cak)

    # Integrate M26 Eq. (4.6) consistently up to electron scale k_max*rho_th = 43.0
    k_grid = np.geomspace(0.05, 43.0, 400)
    eps_kr = bowen_hb_eps(1.0 / k_grid, eps_th=eps_th, k_tr=k_tr)
    db_k = (eps_kr / k_grid) / np.sqrt(1.0 + k_grid**2)
    g0_k = special.ive(0, 0.5 * (k_grid**2))
    ak = k_grid * np.sqrt(0.5 * (1.0 + 1.0 / (1.0 - g0_k)))
    ek = k_grid * ak * db_k
    Im, _ = intermittency_I_and_Xeff("castaing2d", 0.47, 0.34 / ek)
    Wk = ((k_grid**4) / (ak * ((1.0 - g0_k) ** 2))) * k_grid * (db_k**3) * Im
    D_m26 = np.array([np.trapezoid(Wk * K_n(1, k_grid * xv) / k_grid, k_grid) for xv in x_arr])

    # Exact J25-QL End Matter Eq. (5) for low-amplitude Eq. (3) weak branch (W(k) ~ k on [0, 0.562])
    D_j25_spec = j25_exact_flr_weak(x_arr, kh=0.562)

    return [
        ("C10 / J25-QL Eq.(6) (const D)",     np.ones_like(x_arr)),
        ("E26-J25 (2607.11880 Eq. 8)",        (1.0 / x_arr) * I_j25e),
        ("Single-k Bessel (kh=0.562, ours)",  K_n(1, 0.562 * x_arr)),
        ("J25-QL Eq.(5) spec-int (k<=0.562)", D_j25_spec),
        ("M26 Eq.(4.6) KREHM spec-int (HB)",  D_m26),
        ("KC16/B25 scale-dep HB (RMS)",       (x_arr**2) * (eps_x**3) * I_kc_rms),
        ("KC16/B25 scale-dep HB (int)",       (x_arr**2) * (eps_x**3) * I_kc_int),
        ("CAK21/KREHM scale-dep HB (int)",    (x_arr**2) * (eps_cak**3) * I_cak),
    ]

mods_18 = build_e8_models(FIG3_X, k_tr=1.35)
mods_52 = build_e8_models(FIG2B_X, k_tr=1.35)
# Sensitivity row: KC16/B25 (int) with shifted unmeasured HB break k_tr = 1.65
kc_shift_18 = dict(build_e8_models(FIG3_X, k_tr=1.65))["KC16/B25 scale-dep HB (int)"]
kc_shift_52 = dict(build_e8_models(FIG2B_X, k_tr=1.65))["KC16/B25 scale-dep HB (int)"]
mods_18_all = mods_18 + [("KC16/B25 HB int (sens. k_tr=1.65)", kc_shift_18)]
mods_52_all = mods_52 + [("KC16/B25 HB int (sens. k_tr=1.65)", kc_shift_52)]

print("\n  Table 3A — Direct D_perp,perp(v_perp) Metrics: 18-bin Core [0.25, 1.95] & Full 52-pt [0.27, 4.93]:")
print(f"  {'Model':34s} | {'sl<1':6s} | {'D1.1/.3':7s} | {'xpkD':5s} | {'RMSE18p':7s} | {'RMSE18f':7s} | {'RMSE52p':7s} | {'RMSE52f':7s} | {'logR52':6s}")
print("  " + "-" * 112)
m_lo18 = FIG3_X < 1.0
rmse_summary = {}
for (name, Dm18), (_, Dm52) in zip(mods_18_all, mods_52_all):
    D18p = Dm18 / np.max(Dm18)
    D52p = Dm52 / np.max(Dm52)
    A18 = float(np.dot(D18p, D_emp_18) / np.dot(D18p, D18p))
    A52 = float(np.dot(D52p, D_emp_52) / np.dot(D52p, D52p))
    r18p = float(np.sqrt(np.mean((D18p - D_emp_18) ** 2)))
    r18f = float(np.sqrt(np.mean((A18 * D18p - D_emp_18) ** 2)))
    r52p = float(np.sqrt(np.mean((D52p - D_emp_52) ** 2)))
    r52f = float(np.sqrt(np.mean((A52 * D52p - D_emp_52) ** 2)))
    ld_m = np.log(np.maximum(D52p, 1e-30))
    ld_e = np.log(D_emp_52)
    logR52 = float(np.sqrt(np.mean((ld_m + np.mean(ld_e - ld_m) - ld_e) ** 2)))
    sl = float(np.polyfit(np.log(FIG3_X[m_lo18]), np.log(np.maximum(D18p[m_lo18], 1e-30)), 1)[0])
    rat = float(np.interp(1.10, FIG2B_X, D52p) / np.interp(0.30, FIG2B_X, D52p))
    xpk = float(FIG2B_X[np.argmax(D52p)])
    rmse_summary[name] = (sl, rat, xpk, r18p, r18f, r52p, r52f, logR52)
    print(f"  {name:34s} | {sl:+6.2f} | {rat:7.3f} | {xpk:5.2f} | {r18p:7.4f} | {r18f:7.4f} | {r52p:7.4f} | {r52f:7.4f} | {logR52:6.3f}")
print(f"  {'EMPIRICAL PSP E8 (2607.11880)':34s} | {slope_emp:+6.2f} | {ratio_D_emp:7.3f} | {xpk_D_emp:5.2f} | {'0.0000':>7s} | {'0.0000':>7s} | {'0.0000':>7s} | {'0.0000':>7s} | {'0.000':>6s}")

# Assert honest ranking facts transparently
assert rmse_summary["M26 Eq.(4.6) KREHM spec-int (HB)"][3] < rmse_summary["KC16/B25 scale-dep HB (int)"][3]
assert rmse_summary["C10 / J25-QL Eq.(6) (const D)"][3] < rmse_summary["KC16/B25 scale-dep HB (int)"][3]
assert rmse_summary["KC16/B25 HB int (sens. k_tr=1.65)"][6] < rmse_summary["M26 Eq.(4.6) KREHM spec-int (HB)"][6]

# High-v_perp tail overprediction check (for both benchmark k_tr=1.35 and shifted k_tr=1.65)
for tag, D_mod in [("k_tr=1.35 (Bowen benchmark)", dict(mods_52_all)["KC16/B25 scale-dep HB (int)"]),
                   ("k_tr=1.65 (shifted sens.)",   kc_shift_52)]:
    Dn = D_mod / np.max(D_mod)
    r30 = float(np.interp(3.0, FIG2B_X, Dn) / np.interp(3.0, FIG2B_X, D_emp_52))
    r40 = float(np.interp(4.0, FIG2B_X, Dn) / np.interp(4.0, FIG2B_X, D_emp_52))
    r49 = float(np.interp(4.9, FIG2B_X, Dn) / np.interp(4.9, FIG2B_X, D_emp_52))
    print(f"  High-v_perp tail ratio KC16_int/D_emp [{tag}]: x=3.0 -> {r30:.2f}x, x=4.0 -> {r40:.2f}x, x=4.9 -> {r49:.2f}x")
    if "1.35" in tag:
        assert r40 > 3.0 and r49 > 6.0
    else:
        assert r49 > 2.0

# 3B. Independent-VDF dQ_perp(v_perp) Tests vs. Non-Independent Empirical-VDF Weighting
# Verify temperature-matching (<x^2> = 1) for Kappa (kappa=5) and Core+Beam (15%, T_b=4 T_c) independent VDFs
for lbl_v, fn_v in [("Kappa(k=5)", lambda x: neg_df_kappa3d(x, 5.0)), ("Core+Beam", lambda x: neg_df_corebeam(x, 0.15, 2.0))]:
    m0_v = 0.5 * integrate.quad(lambda x: (x**2) * fn_v(x), 0.0, np.inf)[0]
    m2_v = 0.25 * integrate.quad(lambda x: (x**4) * fn_v(x), 0.0, np.inf)[0]
    assert abs(m2_v / m0_v - 1.0) < 1e-10

print("\n  Table 3B — dQ_perp(v_perp) on PSP E8 Fig. 3 (18 bins): Independent Analytic VDFs vs. Non-Independent Rescaling*:")
print(f"  {'Model':34s} | {'p2 pk/cp/cf':15s} | {'p4 pk/cf':11s} | {'kap5 pk/cf':11s} | {'CB pk/cf':11s} | {'emp* pk/cp':11s}")
print("  " + "-" * 108)
ndf_p2 = neg_df_supergauss(FIG3_X, 2.0)
ndf_p4 = neg_df_supergauss(FIG3_X, 4.0)
ndf_k5 = neg_df_kappa3d(FIG3_X, 5.0)
ndf_cb = neg_df_corebeam(FIG3_X, 0.15, 2.0)
for name, Dm18 in mods_18_all:
    def _score_vdf(ndf):
        q = (FIG3_X**2) * Dm18 * ndf
        qn = q / np.max(q)
        A = float(np.sum(qn * FIG3_DQ / (sig_q_tot**2)) / np.sum((qn**2) / (sig_q_tot**2)))
        cp = float(np.sum(((qn - FIG3_DQ) / sig_q_tot) ** 2) / (len(FIG3_X) - 1))
        cf = float(np.sum(((A * qn - FIG3_DQ) / sig_q_tot) ** 2) / (len(FIG3_X) - 1))
        return float(FIG3_X[np.argmax(qn)]), cp, cf
    x2, c2p, c2f = _score_vdf(ndf_p2)
    x4, _, c4f = _score_vdf(ndf_p4)
    xk, _, ckf = _score_vdf(ndf_k5)
    xcb, _, ccbf = _score_vdf(ndf_cb)
    xe, cep, _ = _score_vdf(neg_df_emp)  # NON-INDEPENDENT weighting (for transparency only)
    print(f"  {name:34s} | {x2:4.2f}/{c2p:5.2f}/{c2f:4.2f} | {x4:4.2f}/{c4f:6.4f} | {xk:4.2f}/{ckf:6.4f} | {xcb:4.2f}/{ccbf:6.4f} | {xe:4.2f}/{cep:6.4f}")
    if name.startswith("C10"):
        assert c2p < 0.5 and c2f < 0.5 and ckf < 0.5 and ccbf < 0.5 and cep < 0.6  # Constant-D null passes dQ_perp on ALL VDFs!
    if name.startswith("E26-J25"):
        assert c2p > 10.0 and ckf > 1.0 and ccbf > 1.0  # E26-J25 fails on Maxw, Kappa, Core+Beam (only accidental cancel on p=4)

# 3C. Balanced Low-Beta KAW: MODEL PREDICTIONS UNDER ASSUMED SPECTRA + Cerri (2021) Simulation Benchmarks
print("\n  3C. BALANCED LOW-BETA KAW — MODEL PREDICTIONS UNDER ASSUMED SPECTRA (no balanced velocity-resolved")
print("      spacecraft measurements compared; bulk amplitude benchmarks from Cerri et al. 2021 hybrid-PIC):")
w_grid = np.linspace(0.05, 3.0, 600)
gauss_c3 = (8.0 / math.pi) ** (1.0 / 6.0)
for label, beta, dB, dui, xir, xie, km3, cs, cslo, cshi, kap0 in CAK21_DATA:
    eps_flow = dui / math.sqrt(beta)
    eps_bc13 = 1.19 * dB / math.sqrt(beta)
    lam_1d = math.sqrt(0.25 * math.log(1.0 + km3 / 3.0))
    pred_c3 = gauss_c3 * math.exp(0.5 * (lam_1d**2))
    obs_c3 = xie / xir
    ng_frac = (obs_c3 / gauss_c3 - 1.0) * 100.0
    xi_w = np.where(w_grid <= 1.0, xir * (w_grid ** (-7.0 / 6.0)), xir * (w_grid ** (-3.0 / 4.0)))
    DE_cak = (w_grid**4) * (xi_w**3) * np.exp(-cs / xi_w)
    Dv_cak = DE_cak / (w_grid**2)
    rat_Dv = float(np.interp(1.0, w_grid, Dv_cak) / np.interp(0.3, w_grid, Dv_cak))
    dQ_cak = w_grid * DE_cak * np.exp(-(w_grid**2))
    assert rat_Dv < 0.2
    print(f"    {label}: xi_rms/eps_flow={xir/eps_flow:.2f}x (Hall+thermo boost), eps_BC13={eps_bc13:.4f},")
    print(f"      xi_eff/xi_rms={obs_c3:.4f} vs Gauss={gauss_c3:.4f} (92%+ Gaussian; pure NG=+{ng_frac:.2f}%, Castaing lam_1D={lam_1d:.4f}, pred={pred_c3:.4f})")
    print(f"      CAK21 prediction (assumed KAW spectrum): D_v(1.0)/D_v(0.3)={rat_Dv:.3f} (DECREASING), dQ_Maxw peak={w_grid[np.argmax(dQ_cak)]:.3f}")


# =============================================================================
# PART 4: EXACT AMPLITUDE-DEFINITION TRANSFER LAWS & JOHNSTON 2025 INVARIANT
# =============================================================================
print("\n" + "=" * 78)
print("PART 4: EXACT AMPLITUDE TRANSFER LAWS & JOHNSTON (2025) TABLE I INVARIANT")
print("=" * 78)

def exact_5pt_variance_ratio(alpha):
    """Exact closed-form integral (256/35) int_0^inf u^(-alpha) sin^8(pi u/2) du for 1 < alpha < 9."""
    if abs(alpha - round(alpha)) < 1e-10 and int(round(alpha)) in (3, 5, 7):
        a = float(round(alpha))
        dS = -28.0 * math.log(2.0) * (2.0 ** (a - 1.0)) + 8.0 * math.log(3.0) * (3.0 ** (a - 1.0)) - math.log(4.0) * (4.0 ** (a - 1.0))
        dcos = -0.5 * math.pi * math.sin(0.5 * math.pi * a)
        return (2.0 / 35.0) * (-math.pi / (2.0 * special.gamma(a) * dcos)) * (math.pi ** (a - 1.0)) * dS
    S_a = 56.0 - 28.0 * (2.0 ** (alpha - 1.0)) + 8.0 * (3.0 ** (alpha - 1.0)) - (4.0 ** (alpha - 1.0))
    return (2.0 / 35.0) * (-math.pi / (2.0 * special.gamma(alpha) * math.cos(0.5 * math.pi * alpha))) * (math.pi ** (alpha - 1.0)) * S_a

print(f"  {'alpha':6s} | {'Band1D':7s} | {'Band2D':7s} | {'5pt_rms':7s} | {'5pt/B1D':7s} | {'5pt/B2D':7s} | {'kap_tot':7s} | {'c1_shft':7s}")
print("  " + "-" * 72)
for alpha in [1.5, 5.0 / 3.0, 2.0, 7.0 / 3.0, 8.0 / 3.0, 3.0, 4.0, 4.5, 5.0]:
    b1d = math.sqrt(2.0 * math.sinh((alpha - 1.0) / 2.0) / (alpha - 1.0))
    two_C0 = special.gamma(alpha / 2.0) / (math.sqrt(math.pi) * special.gamma((alpha + 1.0) / 2.0))
    b2d = b1d / math.sqrt(two_C0)
    v5 = exact_5pt_variance_ratio(alpha)
    q5_a, _ = integrate.quad(lambda u: (256.0 / 35.0) * (u ** (-alpha)) * (math.sin(0.5 * math.pi * u) ** 8), 0.0, 4.0, limit=250)
    q5_b, _ = integrate.quad(lambda u: (256.0 / 35.0) * (u ** (-alpha)) * (math.sin(0.5 * math.pi * u) ** 8), 4.0, 50.0, limit=400)
    q5_tot = q5_a + q5_b + 2.0 * (50.0 ** (1.0 - alpha)) / (alpha - 1.0)
    assert abs(v5 - q5_tot) / v5 < 1e-5
    r5 = math.sqrt(v5)
    kap_tot = (r5 / b2d) * (math.sqrt(2.0) / 1.19)
    print(f"  {alpha:6.3f} | {b1d:7.4f} | {b2d:7.4f} | {r5:7.4f} | {r5/b1d:7.4f} | {r5/b2d:7.4f} | {kap_tot:7.3f} | {kap_tot**(-3):7.4f}")

rng = np.random.default_rng(3175)
N_fft = 1 << 18
freqs = np.fft.rfftfreq(N_fft, d=1.0)
amp_f = np.zeros_like(freqs)
amp_f[1:] = freqs[1:] ** (-2.0)
phases = rng.uniform(0.0, 2.0 * np.pi, size=len(freqs))
B_ts = np.fft.irfft(amp_f * np.exp(1j * phases), n=N_fft)
tau = 16
f0 = 1.0 / (2.0 * tau)
d5 = (B_ts[:-4 * tau] - 4.0 * B_ts[tau:-3 * tau] + 6.0 * B_ts[2 * tau:-2 * tau] - 4.0 * B_ts[3 * tau:-tau] + B_ts[4 * tau:]) / math.sqrt(35.0)
rms5_sim = float(np.sqrt(np.mean(d5**2)))
psd_sim = (2.0 / (N_fft**2)) * (np.abs(np.fft.rfft(B_ts)) ** 2)
m_band = (freqs >= f0 * math.exp(-0.5)) & (freqs <= f0 * math.exp(0.5))
b1d_sim = float(np.sqrt(np.sum(psd_sim[m_band])))
r_sim = rms5_sim / b1d_sim
r_exact_4 = math.sqrt(exact_5pt_variance_ratio(4.0)) / math.sqrt(2.0 * math.sinh(1.5) / 3.0)
assert abs(r_sim - r_exact_4) / r_exact_4 < 0.01
print(f"  Direct FFT Monte Carlo check (alpha=4.0, N=2^18): sim 5pt/Band1D={r_sim:.4f} vs exact={r_exact_4:.4f} (rel diff={abs(r_sim-r_exact_4)/r_exact_4:.2%})")

g0_1 = float(special.ive(0, 0.5))
sig_m26_t1 = (0.5 / (1.0 - g0_1)) / math.sqrt(0.5 * (1.0 + 1.0 / (1.0 - g0_1)))
sig_m26_t2 = (0.5 / (1.0 - g0_1)) / math.sqrt(0.5 * (0.5 + 1.0 / (1.0 - g0_1)))
print(f"  KAW conversion at k_perp*rho_p=1: Hollweg(B25)={math.sqrt(2):.4f}, C10/BC13=1.1900, M26-KREHM(Ti=Te)={sig_m26_t1:.4f}, M26-KREHM(Te=0.5Ti)={sig_m26_t2:.4f}")
print(f"  B25 End Matter (inline eq. after Eqs. 7-9) 2-axis isotropy factor: sqrt(3/2) = {math.sqrt(1.5):.4f}")

c1s = np.array([r[3] for r in J25_TABLE1])
c2s = np.array([r[4] for r in J25_TABLE1])
c1hs = np.array([r[5] for r in J25_TABLE1])
c2hs = np.array([r[6] for r in J25_TABLE1])
inv_std = (c1s ** (1.0 / 3.0)) * c2s
inv_hat = (c1hs ** (1.0 / 3.0)) * c2hs
rel_inv = np.abs(inv_hat - inv_std) / inv_std
assert float(np.median(rel_inv)) < 0.03 and float(np.max(rel_inv)) < 0.08
print(f"\n  Johnston et al. (2025) Table I (all 11 runs) exact transfer invariant I = c1^(1/3)*c2:")
print(f"    Median |I_hat - I_std|/I_std = {np.median(rel_inv):.2%}, Max = {np.max(rel_inv):.2%}")
print(f"    Spread reduction (max/min): c1 {c1s.max()/c1s.min():.2f}x -> {c1hs.max()/c1hs.min():.2f}x; c2 {c2s.max()/c2s.min():.2f}x -> {c2hs.max()/c2hs.min():.2f}x")
print(f"    Log-std reduction: std(ln c1) {np.std(np.log(c1s)):.3f} -> {np.std(np.log(c1hs)):.3f}; std(ln c2) {np.std(np.log(c2s)):.3f} -> {np.std(np.log(c2hs)):.3f}")
print(f"    Mean +- sd across all 11 runs: c1_hat = {c1hs.mean():.2f} +- {c1hs.std():.2f}, c2_hat = {c2hs.mean():.3f} +- {c2hs.std():.3f}")


# =============================================================================
# PART 5: EXACT INTERMITTENCY CONVOLUTION, DOUBLE-COUNTING & RENORMALIZATION
# =============================================================================
print("\n" + "=" * 78)
print("PART 5: EXACT INTERMITTENCY CONVOLUTION, DOUBLE-COUNTING & RENORMALIZATION")
print("=" * 78)

for gam in [1.0, 5.0, 11.333, 20.0]:
    i_num, _ = intermittency_I_and_Xeff("stretched1d", 1.0, gam)
    i_ex = math.sqrt(2.0) * (gam**2) * float(special.kv(4, (2.0 ** 1.25) * math.sqrt(gam)))
    assert abs(i_num[0] - i_ex) / i_ex < 1e-13
print("  Exact Bessel-K4 identity for delta=1 exponential verified over gamma in [1, 20]: max rel err < 1e-13")

for s_ln in [0.35, 0.50]:
    gam_ln = 11.333
    i_num, _ = intermittency_I_and_Xeff("lognormal", s_ln, gam_ln)
    w0 = float(special.lambertw((s_ln**2) * gam_ln * math.exp(-2.0 * (s_ln**2))).real)
    u_star = 2.0 * (s_ln**2) + w0
    S_star = math.exp(u_star)
    g_star = 3.0 * u_star - gam_ln / S_star - ((u_star + s_ln**2) ** 2) / (2.0 * (s_ln**2))
    i_lap = math.exp(g_star) / math.sqrt(1.0 + w0)
    rel_ln = abs(i_lap - i_num[0]) / i_num[0]
    assert rel_ln < 0.005
    print(f"  Lambert-W saddle point for Lognormal (s={s_ln:.2f}, gam=11.33): I_num={i_num[0]:.5e}, I_Lap={i_lap:.5e} (rel err={rel_ln:.2%})")

gam_bench = 0.34 / 0.03
print(f"\n  Enhancement R(gamma=11.33) = I(gamma)/exp(-gamma) vs cubic-moment proxy R_c3:")
for label, ptype, par, x3_mom in [
    ("2D Rayleigh (Gaussian, lam=0)",  "rayleigh2d", None, 3.0 * math.sqrt(math.pi) / 4.0),
    ("Castaing-2D (lam=0.50)",         "castaing2d", 0.50, (3.0 * math.sqrt(math.pi) / 4.0) * math.exp(1.5 * 0.25)),
    ("Stretched-1D (delta=1.0, Exp)",  "stretched1d", 1.0, 6.0 / (2.0 ** 1.5)),
    ("Lognormal S (s=0.45)",           "lognormal",  0.45, math.exp(1.5 * (0.45**2))),
    ("Log-Poisson C25 (L/rho=10^4)",   "logpoisson", (BETA_C25, math.log(1e4)), math.exp(math.log(1e4) * ((BETA_C25**3 - 1.0) + 1.5 * (1.0 - BETA_C25**2)))),
]:
    I_v, X_v = intermittency_I_and_Xeff(ptype, par, gam_bench)
    R_exact = float(I_v[0] / math.exp(-gam_bench))
    X_c3 = x3_mom ** (1.0 / 3.0)
    R_c3 = x3_mom * math.exp(-gam_bench * (1.0 / X_c3 - 1.0))
    print(f"    {label:32s}: R_exact={R_exact:10.1f}, R_c3={R_c3:6.2f} (underest={R_exact/R_c3:6.1f}x), X_eff={X_v[0]:.2f}")
    if "Castaing-2D" in label or "C25" in label:
        assert R_exact / R_c3 > 200.0

eps_fit = np.linspace(0.05, 0.22, 20)
def fit_rms_map(ptype, par, c1_m=0.75, c2_m=0.34):
    Iv, _ = intermittency_I_and_Xeff(ptype, par, c2_m / eps_fit)
    y = np.log(c1_m * Iv)
    sl, ic = np.polyfit(1.0 / eps_fit, y, 1)
    max_err = float(np.max(np.abs(y - (ic + sl / eps_fit))))
    return math.exp(ic), -sl, max_err

c1_ray, c2_ray, _ = fit_rms_map("rayleigh2d", None)
assert c2_ray < 0.205
print(f"\n  Pointwise Gaussian double-counting check: pure 2D Rayleigh (lam=0) maps (0.75, 0.34) -> ({c1_ray:.3f}, {c2_ray:.3f})")
print("  Non-double-counted scale-mixture renormalization of C10 (0.75, 0.34) over eps in [0.05, 0.22]:")
for label, ptype, par in [
    ("Lognormal S (s=0.35, K_1D=4.90)", "lognormal",  0.35),
    ("Lognormal S (s=0.45, K_1D=6.74)", "lognormal",  0.45),
    ("Lognormal S (s=0.50, K_1D=8.15)", "lognormal",  0.50),
    ("Log-Poisson MS17 (L/rho=80)",     "logpoisson", (1.0 / math.sqrt(2.0), math.log(80.0))),
    ("Log-Poisson MS17 (L/rho=160)",    "logpoisson", (1.0 / math.sqrt(2.0), math.log(160.0))),
    ("Log-Poisson C25  (L/rho=10^4)",   "logpoisson", (BETA_C25, math.log(1e4))),
]:
    c1r, c2r, merr = fit_rms_map(ptype, par)
    print(f"    {label:34s} -> c1_rms={c1r:.3f}, c2_rms={c2r:.3f} (max|d ln Q|={merr:.4f})")

b_runs = [r for r in XIA13_TABLE1 if r[0].startswith("B")]
c2_b = np.array([r[6] for r in b_runs])
c1_b = np.array([r[7] for r in b_runs])
assert np.std(c2_b) / np.mean(c2_b) < 0.02
print(f"  Xia 2013 Table 1 beta_i scan (B1-B4, beta 0.006->1.0): c2 CV={np.std(c2_b)/np.mean(c2_b):.2%}, c1 rises {c1_b[-1]/c1_b[0]:.2f}x")

kB, mp, eq = 1.380649e-23, 1.67262192369e-27, 1.602176634e-19
print("  Bourouaine & Chandran (2013) Table 1 (Helios 2) reproduction & inversion:")
for name, r_au, Tperp, B, Qemp, dvp, epsp, c2pub in BC13_TABLE1:
    vperp = math.sqrt(2.0 * kB * Tperp / mp)
    rhop = vperp / (eq * B / mp)
    Q0 = (dvp**3) / rhop
    c2_rms = -epsp * math.log(Qemp / (0.75 * Q0))
    c2_mic_035 = optimize.brentq(lambda c2: 0.75 * Q0 * intermittency_I_and_Xeff("lognormal", 0.35, c2 / epsp)[0][0] - Qemp, 0.05, 1.5)
    c2_mic_045 = optimize.brentq(lambda c2: 0.75 * Q0 * intermittency_I_and_Xeff("lognormal", 0.45, c2 / epsp)[0][0] - Qemp, 0.05, 1.5)
    assert abs(c2_rms - c2pub) < 0.005
    print(f"    {name} ({r_au:.2f} AU): eps={epsp:.4f}, c2_rms={c2_rms:.3f} (pub {c2pub:.3f}) -> c2_mic[S-LN 0.35]={c2_mic_035:.3f}, [S-LN 0.45]={c2_mic_045:.3f}")


# =============================================================================
# PART 6: EXACT CRAMER-RAO BOUNDS & NON-CIRCULAR PROFILE BOUNDS ON (c1, c2)
# =============================================================================
print("\n" + "=" * 78)
print("PART 6: EXACT CRAMER-RAO LOWER BOUNDS & NON-CIRCULAR PROFILE BOUNDS")
print("=" * 78)

sl1_const, sc2_const, _, _, sds_const, _ = fisher_cramer_rao(np.full(18, 0.035), np.full(18, 0.10), 0.34, "rms", None)
assert math.isinf(sc2_const) and sds_const == 0.0
print("  Single-interval unidentifiability check (C10 / J25-QL / M26): sd(s)=0 -> sig(c2)=inf")

def piecewise_hb_eps(x, eps_th=0.035, kh=0.8, ks=1.8, a_in=5.0 / 3.0, a_tr=4.5, a_sub=3.0):
    k = 1.0 / x
    EB = np.where(k <= kh, (k / kh) ** (-a_in),
         np.where(k <= ks, (k / kh) ** (-a_tr), ((ks / kh) ** (-a_tr)) * ((k / ks) ** (-a_sub))))
    EB1 = (1.0 / kh) ** (-a_tr)
    du = np.sqrt(k * EB) * np.sqrt(1.0 + k**2)
    du1 = math.sqrt(EB1) * math.sqrt(2.0)
    return eps_th * (du / du1) / x

def balanced_kaw_eps(x, eps_th=0.146, a_in=1.5, a_kaw=8.0 / 3.0):
    k = 1.0 / x
    EB = np.where(k <= 1.0, k ** (-a_in), k ** (-a_kaw))
    du = np.sqrt(k * EB) * np.sqrt(1.0 + k**2) / math.sqrt(2.0)
    return eps_th * du / x

eps_e8 = bowen_hb_eps(FIG3_X, eps_th=0.035)
eps_e8_52 = bowen_hb_eps(FIG2B_X, eps_th=0.035)
x_imb19 = np.linspace(0.35, 2.15, 19)
eps_pw = piecewise_hb_eps(x_imb19, eps_th=0.035)
x_bal19 = np.linspace(0.30, 2.10, 19)
eps_bal = balanced_kaw_eps(x_bal19, eps_th=0.146)
eps_bal03 = balanced_kaw_eps(x_bal19, eps_th=0.085)

print("\n  A. Imbalanced HB Single-Interval CRB (Bowen Fig. 3b spectrum, 18 bins, eps in [0.0276, 0.0413]):")
print(f"  {'Intermittency Treatment':30s} | {'<Xeff>':6s} | {'s_bar':6s} | {'sd(s)':6s} | {'sig(c2)@65%':11s} | {'sig(lnc1)@65%':13s} | {'sig(c2)@10%':11s} | {'sig(lnc1)@10%':13s} | {'rho':7s}")
print("  " + "-" * 122)
sig_rel_bins = sig_q_tot / FIG3_DQ  # Actual bin-by-bin Fig. 3 relative errors (0.604 to 2.231, median 0.892)
for label, ptype, par in [
    ("RMS (no intermittency)",      "rms",        None),
    ("2D Rayleigh (Gaussian)",      "rayleigh2d", None),
    ("Castaing-2D (lam=0.30)",      "castaing2d", 0.30),
    ("Castaing-2D (lam=0.47, E8)",  "castaing2d", 0.47),
    ("Castaing-2D (lam=0.70)",      "castaing2d", 0.70),
    ("Stretched-1D (delta=1.0)",    "stretched1d", 1.0),
    ("Lognormal S (s=0.45)",        "lognormal",  0.45),
    ("Log-Poisson C25 (L/rho=10^4)","logpoisson", (BETA_C25, math.log(1e4))),
]:
    sl1_65, sc2_65, rho, sb, sds, xm = fisher_cramer_rao(eps_e8, np.full_like(eps_e8, 0.65), 0.34, ptype, par)
    sl1_10, sc2_10, _, _, _, _ = fisher_cramer_rao(eps_e8, np.full_like(eps_e8, 0.10), 0.34, ptype, par)
    print(f"  {label:30s} | {xm:6.3f} | {sb:6.2f} | {sds:6.3f} | {sc2_65:11.4f} | {sl1_65:13.3f} | {sc2_10:11.4f} | {sl1_10:13.3f} | {rho:7.4f}")

# Sensitivity check with actual bin-by-bin Fig. 3 relative uncertainties (1.66x looser than uniform 65%!)
sl1_b_rms, sc2_b_rms, rho_b_rms, _, _, _ = fisher_cramer_rao(eps_e8, sig_rel_bins, 0.34, "rms", None)
sl1_b_ray, sc2_b_ray, rho_b_ray, _, _, _ = fisher_cramer_rao(eps_e8, sig_rel_bins, 0.34, "rayleigh2d", None)
sl1_b_c2d, sc2_b_c2d, rho_b_c2d, _, _, _ = fisher_cramer_rao(eps_e8, sig_rel_bins, 0.34, "castaing2d", 0.47)
assert sc2_b_c2d > 0.65
print(f"  Bin-by-bin Fig. 3 rel. errors (sigma_j/dQ_j in [{sig_rel_bins.min():.3f}, {sig_rel_bins.max():.3f}], med {np.median(sig_rel_bins):.3f}):")
print(f"    RMS: sig(c2)={sc2_b_rms:.4f}, sig(lnc1)={sl1_b_rms:.3f} | Rayleigh: {sc2_b_ray:.4f}, {sl1_b_ray:.3f} | Castaing(0.47): {sc2_b_c2d:.4f}, {sl1_b_c2d:.3f} (rho={rho_b_c2d:.4f})")

print("\n  B. Sensitivity check on Piecewise HB spectrum (19 bins, eps in [0.0225, 0.0482]):")
for label, ptype, par in [
    ("RMS (no intermittency)", "rms", None),
    ("Castaing-2D (lam=0.50)", "castaing2d", 0.50),
    ("Log-Poisson C25 (10^4)", "logpoisson", (BETA_C25, math.log(1e4))),
]:
    sl1_65, sc2_65, rho, sb, sds, xm = fisher_cramer_rao(eps_pw, np.full_like(eps_pw, 0.65), 0.34, ptype, par)
    sl1_10, sc2_10, _, _, _, _ = fisher_cramer_rao(eps_pw, np.full_like(eps_pw, 0.10), 0.34, ptype, par)
    print(f"    {label:24s}: <Xeff>={xm:5.2f}, sig(c2)@65%={sc2_65:.4f}, sig(lnc1)@65%={sl1_65:.3f}, sig(c2)@10%={sc2_10:.4f}, sig(lnc1)@10%={sl1_10:.3f}, rho={rho:.4f}")

print("\n  C. Balanced KAW Single-Interval CRB Predictions (assumed Cerri 2021 spectrum, 19 bins, eps in [0.0655, 0.4391]):")
print(f"  {'Model / Intermittency':30s} | {'c2_0':5s} | {'s_bar':6s} | {'sd(s)':6s} | {'sig(c2)@20%':11s} | {'sig(lnc1)@20%':13s} | {'sig(c2)@10%':11s} | {'sig(lnc1)@10%':13s} | {'rho':7s}")
print("  " + "-" * 122)
for label, ptype, par, c2v, earr in [
    ("CAK21 RMS (beta=1/9)",       "rms",        None, 0.05, eps_bal),
    ("CAK21 RMS (beta=0.3)",       "rms",        None, 0.09, eps_bal03),
    ("KC16 RMS (c2=0.20)",         "rms",        None, 0.20, eps_bal),
    ("KC16 Castaing-2D (lam=0.3)", "castaing2d", 0.30, 0.34, eps_bal),
    ("KC16 Castaing-2D (lam=0.5)", "castaing2d", 0.50, 0.34, eps_bal),
]:
    sl1_20, sc2_20, rho, sb, sds, xm = fisher_cramer_rao(earr, np.full_like(earr, 0.20), c2v, ptype, par)
    sl1_10, sc2_10, _, _, _, _ = fisher_cramer_rao(earr, np.full_like(earr, 0.10), c2v, ptype, par)
    print(f"  {label:30s} | {c2v:5.2f} | {sb:6.2f} | {sds:6.3f} | {sc2_20:11.4f} | {sl1_20:13.3f} | {sc2_10:11.4f} | {sl1_10:13.3f} | {rho:7.4f}")

# 6C. Non-Circular Profile Bounds on c_2:
#     (i) Independent Maxwellian p=2 VDF on PSP E8 Fig. 3 (18 bins, 16 dof)
#     (ii) Direct Fig. 2(b) D_perp,perp^emp (52 pts) Profile-RMSE vs c_2 (no VDF assumption)
c2_grid = np.linspace(0.01, 2.00, 200)
print("\n  D1. Non-Circular Profile-chi^2 Bounds on c_2 from PSP E8 Fig. 3 (Independent Maxwellian p=2 VDF, 16 dof):")
for label, ptype, par in [
    ("RMS (no intermittency)", "rms",        None),
    ("2D Rayleigh (lam=0)",    "rayleigh2d", None),
    ("Castaing-2D (lam=0.47)", "castaing2d", 0.47),
]:
    chi2s = np.empty_like(c2_grid)
    for idx, c2v in enumerate(c2_grid):
        Iv, _ = intermittency_I_and_Xeff(ptype, par, c2v / eps_e8)
        Dm = (FIG3_X**2) * (eps_e8**3) * Iv
        dQm = (FIG3_X**2) * Dm * ndf_p2
        dQm /= np.max(dQm)
        A_opt = float(np.sum(dQm * FIG3_DQ / (sig_q_tot**2)) / np.sum((dQm**2) / (sig_q_tot**2)))
        chi2s[idx] = float(np.sum(((A_opt * dQm - FIG3_DQ) / sig_q_tot) ** 2))
    imin = int(np.argmin(chi2s))
    in68 = c2_grid[chi2s <= chi2s[imin] + 1.0]
    in95 = c2_grid[chi2s <= chi2s[imin] + 3.84]
    hi68_str = f">{c2_grid[-1]:.2f}" if in68.max() >= c2_grid[-1] - 1e-6 else f"{in68.max():.3f}"
    hi95_str = f">{c2_grid[-1]:.2f}" if in95.max() >= c2_grid[-1] - 1e-6 else f"{in95.max():.3f}"
    print(f"    {label:24s}: best c2={c2_grid[imin]:.3f} (chi2_min={chi2s[imin]:.2f}/16 dof), 68% CI=[{in68.min():.3f}, {hi68_str}], 95% CI=[{in95.min():.3f}, {hi95_str}]")

print("\n  D2. Direct Fig. 2(b) D_perp,perp^emp (52 pts) Profile-RMSE vs c_2 (zero VDF assumption):")
for label, ptype, par in [
    ("RMS (no intermittency)", "rms",        None),
    ("2D Rayleigh (lam=0)",    "rayleigh2d", None),
    ("Castaing-2D (lam=0.47)", "castaing2d", 0.47),
]:
    rmses = np.empty_like(c2_grid)
    for idx, c2v in enumerate(c2_grid):
        Iv, _ = intermittency_I_and_Xeff(ptype, par, c2v / eps_e8_52)
        Dm = (FIG2B_X**2) * (eps_e8_52**3) * Iv
        Dm /= np.max(Dm)
        A_opt = float(np.dot(Dm, D_emp_52) / np.dot(Dm, Dm))
        rmses[idx] = float(np.sqrt(np.mean((A_opt * Dm - D_emp_52) ** 2)))
    imin = int(np.argmin(rmses))
    r034 = float(np.interp(0.34, c2_grid, rmses))
    print(f"    {label:24s}: best c2={c2_grid[imin]:.3f}, min RMSE52f={rmses[imin]:.4f}, RMSE52f(0.34)={r034:.4f}, RMSE52f(2.00)={rmses[-1]:.4f}")

print("\n  E. Multi-Amplitude & Multi-Radius Published Dataset CRB:")
eps_hel = np.array([r[6] for r in BC13_TABLE1])
eps_xia = np.linspace(0.05, 0.22, 6)
eps_j25 = np.geomspace(0.02, 0.30, 10)
for label, earr, sig_r, c2v, ptype, par in [
    ("Helios 2 (3 radii, RMS, 15%)",        eps_hel, 0.15, 0.21, "rms",       None),
    ("Helios 2 (3 radii, S-LN 0.35, 15%)",  eps_hel, 0.15, 0.34, "lognormal", 0.35),
    ("Xia 2013 (6 cohorts, RMS, 5%)",       eps_xia, 0.05, 0.21, "rms",       None),
    ("Xia 2013 (6 cohorts, S-LN 0.45, 5%)", eps_xia, 0.05, 0.34, "lognormal", 0.45),
    ("Johnston 2025 (10 coh, RMS, 5%)",     eps_j25, 0.05, 0.13, "rms",       None),
    ("Johnston 2025 (10 coh, S-LN 0.5, 5%)",eps_j25, 0.05, 0.34, "lognormal", 0.50),
]:
    sl1, sc2, rho, _, _, _ = fisher_cramer_rao(earr, np.full_like(earr, sig_r), c2v, ptype, par)
    print(f"    {label:38s}: sig(c2)={sc2:.4f}, sig(lnc1)={sl1:.3f}, rho={rho:.6f}")

sig_lnA_let = E26B_LET_SIGMA_A / E26B_LET_A
print(f"\n  F. Ervin et al. (2026b) Radial LET Fit Uncertainty (sig_lnA = {sig_lnA_let:.3f} = {sig_lnA_let*100:.1f}%) & R(r) Intermittency Jump:")
for label, eps_v, R_tgt in [
    ("r > 30 R_sun (R ~ 2, eps=0.06)",     0.060, 2.0),
    ("r = 15 R_sun (R ~ 10^3, eps=0.035)", 0.035, 1e3),
    ("r = 15 R_sun (R ~ 10^3, eps=0.045)", 0.045, 1e3),
    ("Extreme near-Sun (R ~ 10^5, .025)",  0.025, 1e5),
]:
    gam = 0.34 / eps_v
    I_ray, X_ray = intermittency_I_and_Xeff("rayleigh2d", None, gam)
    R_ray = float(I_ray[0] / math.exp(-gam))
    if R_tgt > R_ray:
        lam_sol = optimize.brentq(
            lambda l: math.log(intermittency_I_and_Xeff("castaing2d", l, gam)[0][0] / math.exp(-gam)) - math.log(R_tgt),
            0.01, 1.2,
        )
        _, X_sol = intermittency_I_and_Xeff("castaing2d", lam_sol, gam)
        K1d = 3.0 * math.exp(4.0 * (lam_sol**2))
        dc2_ridge = sig_lnA_let * eps_v * float(X_sol[0])
        print(f"    {label:36s}: R_Ray={R_ray:6.1f}, lam_C2D={lam_sol:.3f} (K_1D={K1d:5.2f}), X_eff={X_sol[0]:.2f}, LET dc2_ridge={dc2_ridge:.3f}")
    else:
        dc2_ridge = sig_lnA_let * eps_v * float(X_ray[0])
        print(f"    {label:36s}: R_Ray={R_ray:6.1f} (>= target -> near-Gaussian), X_eff={X_ray[0]:.2f}, LET dc2_ridge={dc2_ridge:.3f}")

elapsed = time.perf_counter() - T0
print("\n" + "=" * 78)
print(f"ALL CHECKS AND ASSERTIONS PASSED CLEANLY IN {elapsed:.2f} SECONDS.")
print("=" * 78)
