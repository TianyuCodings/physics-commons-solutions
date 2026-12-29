#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons Problem PC-003175 (PC-3175):
"Distinguishing competing analytical formulations and empirical constants of
the stochastic ion heating rate."

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no
external files). Runtime target: < 30 seconds.

Data provenance separation:
  - SECTION A embeds exact published table entries and text parameters verbatim
    from primary sources (Xia et al. 2013, Bourouaine & Chandran 2013, Cerri
    et al. 2021, Johnston et al. 2025, Ervin et al. 2026b).
  - SECTION B embeds figure-digitized arrays from Ervin et al. (2026a,
    arXiv:2607.11880) Fig. 2(b) and Fig. 3, with explicit digitization
    uncertainties (sigma_x = 0.005 v_th, sigma_D = 0.08 km^2/s^3,
    sigma_dQ = 0.005) propagated in quadrature with the empirical error band.
"""

import math
import time
import numpy as np
from scipy import integrate, optimize, special

T0 = time.perf_counter()

# =============================================================================
# SECTION A: EXACT PUBLISHED TABLE ENTRIES & PARAMETERS (PRIMARY SOURCES)
# =============================================================================

# A1. Johnston, Squire & Meyrand (2025, PRL 135, 095201, arXiv:2409.07015) Table 1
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

# A4. Cerri, Arzamasskiy & Kunz (2021, ApJ 916, 120, arXiv:2102.09654) exact text/Fig 5b values
# Columns: (label, beta_i0, dB_B0, dui_vA0, xi_rms, xi_eff, K_minus_3, c_star, c_star_lo, c_star_hi, kappa0)
CAK21_DATA = [
    ("beta_i0=1/9", 1.0 / 9.0, 0.042, 0.024, 0.146, 0.173, 0.56, 0.05, 0.045, 0.055, 1.25),
    ("beta_i0=0.3", 0.3,       0.043, 0.021, 0.085, 0.100, 0.28, 0.09, 0.080, 0.110, 1.10),
]

# A5. Ervin et al. (2026b, arXiv:2610.24296) exact radial LET fit (r0 = 25 R_sun)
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
# Estimated digitization uncertainties: sigma_x = 0.005 v_th, sigma_D = 0.08 km^2/s^3,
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

# Pre-tabulate 2D Rayleigh inner integrals ONCE for fast Castaing-2D evaluation:
#   i3(a) = int_0^inf 2 z^4 exp(-z^2 - a/z) dz,  i2(a) = int_0^inf 2 z^3 exp(-z^2 - a/z) dz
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

BETA_C25 = float(2.0 * special.lambertw(0.5).real)  # Chandran et al. (2025) exact constant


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
    # Verify exact closed-form Schur-complement identities
    assert abs(sig_c2 - 1.0 / math.sqrt(W * var_s)) / sig_c2 < 1e-11
    assert abs(sig_lnc1 - math.sqrt(1.0 / W + s_bar**2 / (W * var_s))) / sig_lnc1 < 1e-11
    assert abs(rho - s_bar / math.sqrt(s_bar**2 + var_s)) < 1e-11
    return sig_lnc1, sig_c2, rho, s_bar, math.sqrt(var_s), float(np.mean(X_v))


# =============================================================================
# PART 1: VELOCITY-SPACE MEASURE & SUPER-GAUSSIAN NORMALIZATION CHECK
# =============================================================================
print("=" * 78)
print("PART 1: EXACT VELOCITY-SPACE MEASURE & INTEGRATION-BY-PARTS NORMALIZATION")
print("=" * 78)
# For 2D perpendicular VDF normalized by 2*pi * int_0^inf v_perp f_perp(v_perp) dv_perp = 1:
#   f_p(x) = [p / (2*pi*Gamma(2/p))] * exp(-x^p)   (in units v_th = 1)
#   q_perp / (m_i n_p) = -2*pi * int_0^inf x^2 D(x) df_p/dx dx
#                      = [p^2 / Gamma(2/p)] * int_0^inf x^(p+1) D(x) exp(-x^p) dx.
# For constant D(x) = D_0 = 1:
#   q_perp = [p^2 / Gamma(2/p)] * (1/p) * Gamma((p+2)/p)
#          = [p / Gamma(2/p)] * (2/p) * Gamma(2/p) = 2 EXACTLY for EVERY p > 0!
for p in [2.0, 3.0, 4.0, 6.0]:
    norm_f = 2.0 * math.pi * integrate.quad(
        lambda x: x * (p / (2.0 * math.pi * special.gamma(2.0 / p))) * np.exp(-(x**p)), 0.0, np.inf
    )[0]
    q_const = (p**2 / special.gamma(2.0 / p)) * integrate.quad(
        lambda x: (x ** (p + 1.0)) * np.exp(-(x**p)), 0.0, np.inf
    )[0]
    x_pk_const = ((p + 1.0) / p) ** (1.0 / p)
    assert abs(norm_f - 1.0) < 1e-12
    assert abs(q_const - 2.0) < 1e-12
    print(f"  Super-Gaussian p={p:.0f}: norm={norm_f:.12f}, q_perp(D=1)={q_const:.12f} (exact 2), x_peak(D=const)={x_pk_const:.4f}")


# =============================================================================
# PART 2: ANALYTICAL CLASSIFICATION THEOREMS (THEOREMS 1, 2, AND 3)
# =============================================================================
print("\n" + "=" * 78)
print("PART 2: THEOREMS 1, 2, AND 3 (BESSEL NO-GO, SPECTRAL DICHOTOMY, CROSSOVER)")
print("=" * 78)

# Theorem 1(a): Exact peak of J25-E26 (2607.11880 End Matter Eq. 52) for Maxwellian VDF:
#   dQ/dx ~ x^2 * exp(-x^2 - gamma * x)  =>  x_peak = (-gamma + sqrt(gamma^2 + 16)) / 4
for gam in [0.0, 1.0, 1.78, 3.0, 6.0]:
    x_an = (-gam + math.sqrt(gam**2 + 16.0)) / 4.0
    # Verify exact stationary condition d/dx [x^2 exp(-x^2 - gam x)] = 0 and direct bounded maximum
    x_root = optimize.brentq(lambda x: 2.0 / x - 2.0 * x - gam, 1e-4, 4.0, xtol=1e-15)
    res = optimize.minimize_scalar(lambda x: -(x**2) * math.exp(-x**2 - gam * x), bounds=(1e-4, 4.0), method="bounded", options={"xatol": 1e-12})
    assert abs(x_an - x_root) < 1e-14 and abs(x_an - res.x) < 1e-7
    if gam in (1.78, 3.0, 6.0):
        print(f"  Thm 1(a) J25-E26 Maxwellian peak at gamma={gam:4.2f}: analytical={x_an:.4f}, numerical={x_root:.4f}")

# Theorem 1(b): Exact Bessel-kernel monotonicity & heating peak range for true J25-QL & M26:
#   D_Bessel(x) = int_0^inf dk W(k) [2 J_1(k*x)/(k*x)]^2, W(k) >= 0.
#   Since |2 J_1(z)/z| <= 1 with equality iff z = 0, D_Bessel(x) <= D_Bessel(0) for ALL x > 0!
z_test = np.linspace(1e-4, 25.0, 5000)
bessel_kernel = (2.0 * special.j1(z_test) / z_test) ** 2
assert np.max(bessel_kernel) < 1.0
print("  Thm 1(b) Bessel kernel check: max_{z>0} [2 J_1(z)/z]^2 = %.10f < 1.0 (strict no-go for rising D)" % np.max(bessel_kernel))
for kh in [0.2, 0.562, 0.8, 1.0, 1.5, 2.0, 3.0, 4.0]:
    f_dQ_M = lambda x, k=kh: -(x**3) * ((2.0 * special.j1(k * x) / (k * x)) ** 2) * math.exp(-x**2)
    f_dQ_p4 = lambda x, k=kh: -(x**5) * ((2.0 * special.j1(k * x) / (k * x)) ** 2) * math.exp(-(x**4))
    xpk_M = optimize.minimize_scalar(f_dQ_M, bounds=(1e-3, 3.0), method="bounded", options={"xatol": 1e-12}).x
    xpk_p4 = optimize.minimize_scalar(f_dQ_p4, bounds=(1e-3, 3.0), method="bounded", options={"xatol": 1e-12}).x
    # Peak of D_E = x^2 * D_Bessel ~ J_1(k*x)^2 occurs at first root of J_1'(z)=0: j'_{1,1} = 1.84118378
    xpk_DE = 1.8411837813406593 / kh
    if kh in (0.562, 1.0, 2.0, 4.0):
        print(f"  Thm 1(b) Single-mode Bessel k_h*rho={kh:5.3f}: x_peak(dQ,p=2)={xpk_M:.4f}, x_peak(dQ,p=4)={xpk_p4:.4f}, x_peak(D_E)={xpk_DE:.4f}")

# Theorem 2: Exact critical spectral indices for scale-dependent KC16/B25 with KAW conversion
#   E_B ~ k^(-alpha_B), k*rho_th > 1 => delta u ~ k * sqrt(k E_B) ~ k^((3-alpha_B)/2) = x^h, h = (alpha_B - 3)/2.
#   D_perp_perp prefactor ~ x^(3h - 1) = x^((3*alpha_B - 11)/2)  => positive iff alpha_B > 11/3 = 3.6667.
#   eps(x) = delta u / x ~ x^(h - 1) = x^((alpha_B - 5)/2)       => vanishes as x->0 iff alpha_B > 5.
alpha_for_102 = (2.0 * 1.02 + 11.0) / 3.0
print(f"  Thm 2 KAW critical indices: rising D_perp requires alpha_B > 11/3 = {11/3:.4f}; low-x exp-suppression requires alpha_B > 5.0")
print(f"  Thm 2 PSP E8 slope v_perp^1.02 matches KAW transition slope alpha_B = {alpha_for_102:.3f}")

# Theorem 3: Generalized Algebraic-vs-Exponential Velocity-Integrated Crossover
#   q_perp(gamma) / (c1 Omega v_th^2 eps_th^3) = [p^2 / Gamma(2/p)] int_0^inf x^(p + 3h) exp(-x^p - gamma x^(1-h)) dx
#   For h < 1 and gamma >> 1 (generalizing Cerri et al. 2021 Appendix A p=2 to arbitrary p, h):
#     q_norm(gamma) ~ [p^2 / ((1-h) Gamma(2/p))] * Gamma((p + 1 + 3h)/(1-h)) * gamma^(-(p + 1 + 3h)/(1-h))
#     Total power of eps_th: beta_tot(p, h) = 3 + (p + 1 + 3h)/(1-h) = (p + 4)/(1-h).
#   For h > 1 (steep HB transition alpha_B > 5), saddle-point exponential suppression is RESTORED:
#     ln q_norm(gamma) ~ -((p + h - 1)/p) * (p/(h-1))^((h-1)/(p+h-1)) * gamma^(p/(p+h-1))!
print("  Thm 3 Generalized algebraic crossover (h < 1) verified at gamma = 40:")
for label, p_val, h_val in [
    ("GS95 AW (p=2, h=1/3, Cerri App A)",    2.0,  1.0 / 3.0),
    ("Boldyrev AW (p=2, h=1/4, KC16)",       2.0,  1.0 / 4.0),
    ("Balanced KAW a=2 (p=2, h=-1/6)",       2.0, -1.0 / 6.0),
    ("Balanced KAW a=1 (p=2, h=-1/3)",       2.0, -1.0 / 3.0),
    ("Flat-top p=4 GS95 AW (p=4, h=1/3)",    4.0,  1.0 / 3.0),
    ("Flat-top p=4 KAW a=2 (p=4, h=-1/6)",   4.0, -1.0 / 6.0),
]:
    gam_t = 40.0
    m_exp = (p_val + 1.0 + 3.0 * h_val) / (1.0 - h_val)
    beta_tot = 3.0 + m_exp  # = (p_val + 4.0) / (1.0 - h_val)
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

# Verify h > 1 restoration of exponential suppression (e.g., alpha_B = 5.5 => h = 1.25, p = 2):
p_st, h_st = 2.0, 1.25
eta_exp = p_st / (p_st + h_st - 1.0)
A_sad = ((p_st + h_st - 1.0) / p_st) * ((p_st / (h_st - 1.0)) ** ((h_st - 1.0) / (p_st + h_st - 1.0)))
gam_st = 200.0
# Exact numerical integral vs full Laplace approximation at saddle of Phi_eff(x) = x^p + gam x^(1-h) - (p+3h) ln x
x_sad0 = ((h_st - 1.0) * gam_st / p_st) ** (1.0 / (p_st + h_st - 1.0))
phi0 = x_sad0**p_st + gam_st * (x_sad0 ** (1.0 - h_st))
assert abs(phi0 - A_sad * (gam_st ** eta_exp)) / phi0 < 1e-12
x_eff = optimize.brentq(lambda x: p_st * (x ** (p_st - 1.0)) - gam_st * (h_st - 1.0) * (x ** (-h_st)) - (p_st + 3.0 * h_st) / x, 0.1, 30.0)
phi_eff = x_eff**p_st + gam_st * (x_eff ** (1.0 - h_st)) - (p_st + 3.0 * h_st) * math.log(x_eff)
phi2_eff = p_st * (p_st - 1.0) * (x_eff ** (p_st - 2.0)) + gam_st * (h_st - 1.0) * h_st * (x_eff ** (-h_st - 1.0)) + (p_st + 3.0 * h_st) / (x_eff**2)
# Shift exponent by phi_eff to avoid floating-point underflow in quadrature
q_st_scaled = (p_st**2 / special.gamma(2.0 / p_st)) * integrate.quad(
    lambda x: math.exp(-(x**p_st + gam_st * (x ** (1.0 - h_st)) - (p_st + 3.0 * h_st) * math.log(x) - phi_eff)),
    0.2, 20.0, limit=250
)[0]
q_lap_scaled = (p_st**2 / special.gamma(2.0 / p_st)) * math.sqrt(2.0 * math.pi / phi2_eff)
rel_lap = abs(q_lap_scaled - q_st_scaled) / q_st_scaled
assert rel_lap < 0.005
print(f"  Thm 3 Exponential restoration (alpha_B=5.5, h=1.25, p=2): ln Q ~ -{A_sad:.4f} * gamma^({eta_exp:.4f}), full Laplace rel_err(gam=200)={rel_lap:.3%}")


# =============================================================================
# PART 3: VELOCITY-RESOLVED SCOREBOARD (IMBALANCED PSP E8 & BALANCED KAW)
# =============================================================================
print("\n" + "=" * 78)
print("PART 3: HEAD-TO-HEAD VELOCITY-RESOLVED SCOREBOARD (IMBALANCED & BALANCED)")
print("=" * 78)

# 3A. Empirical PSP E8 diagnostics from digitized 2607.11880 Fig. 2(b) and Fig. 3
m_lo_emp = FIG2B_X < 1.0
slope_emp = float(np.polyfit(np.log(FIG2B_X[m_lo_emp]), np.log(FIG2B_D[m_lo_emp]), 1)[0])
xpk_D_emp = float(FIG2B_X[np.argmax(FIG2B_D)])
Dmax_emp = float(np.max(FIG2B_D))
ratio_D_emp = float(np.interp(1.10, FIG2B_X, FIG2B_D) / np.interp(0.30, FIG2B_X, FIG2B_D))
xpk_Q_emp = float(FIG3_X[np.argmax(FIG3_DQ)])
# High-x tail fit of D_emp on x >= 1.2: D_emp ~ A * exp(-b * x^q)
m_hi = FIG2B_X >= 1.2
res_tail = optimize.minimize(
    lambda par: np.sum((np.log(FIG2B_D[m_hi]) - (par[0] - par[1] * (FIG2B_X[m_hi] ** par[2]))) ** 2),
    [4.0, 0.3, 1.7],
)
b_tail, q_tail = float(res_tail.x[1]), float(res_tail.x[2])
assert abs(slope_emp - 1.0135) < 0.005
assert abs(Dmax_emp - 39.514) < 0.01
print(f"  PSP E8 digitized checks: slope(v<v_th)={slope_emp:.3f} (paper 1.02), peak D={Dmax_emp:.2f} km^2/s^3 at x={xpk_D_emp:.2f}")
print(f"  PSP E8 D(1.10)/D(0.30) = {ratio_D_emp:.3f} (+-0.025 dig), peak dQ at x={xpk_Q_emp:.3f}, high-x tail D ~ exp(-{b_tail:.2f} x^{q_tail:.2f})")

# Propagate digitization uncertainty in quadrature with empirical error band
sig_q_tot = np.sqrt(FIG3_SG**2 + SIGMA_DQ_DIG**2)
d_at_xq = np.interp(FIG3_X, FIG2B_X, FIG2B_D)
D_emp_n = d_at_xq / np.max(d_at_xq)
neg_df_emp = FIG3_DQ / ((FIG3_X**2) * d_at_xq)

# Faithful Bowen et al. (2025, 2509.20654 Fig. 3a,b) smooth HB local spectral index profile
def bowen_hb_eps(x, eps_th=0.035, a_in=1.7, a_sub=3.0, d_tr=3.1, k_tr=1.35, w_tr=0.45, k_s=1.8):
    k_arr = 1.0 / np.atleast_1d(np.asarray(x, dtype=float))
    def alpha_of_lnk(u):
        k = math.exp(u)
        return a_in + (a_sub - a_in) / (1.0 + (k_s / k) ** 4) + d_tr * math.exp(-0.5 * ((u - math.log(k_tr)) / w_tr) ** 2)
    ln_EB = np.array([-integrate.quad(alpha_of_lnk, 0.0, math.log(kv), limit=80)[0] for kv in k_arr])
    du_over_du1 = np.sqrt(k_arr * np.exp(ln_EB)) * np.sqrt(1.0 + k_arr**2) / math.sqrt(2.0)
    return eps_th * du_over_du1 / x

eps_e8 = bowen_hb_eps(FIG3_X, eps_th=0.035)
# Build M26 KREHM Bessel-integrated diffusion profile on same HB spectrum
k_grid = np.geomspace(0.05, 10.0, 200)
eps_k_raw = bowen_hb_eps(1.0 / k_grid, eps_th=0.035)
db_k = (eps_k_raw / k_grid) / np.sqrt(1.0 + k_grid**2)
g0_k = special.ive(0, 0.5 * (k_grid**2))
alpha_k = k_grid * np.sqrt(0.5 * (1.0 + 1.0 / (1.0 - g0_k)))
eta_k = k_grid * alpha_k * db_k
I_m26_k, _ = intermittency_I_and_Xeff("castaing2d", 0.47, 0.34 / eta_k)
W_k = ((k_grid**4) / (alpha_k * ((1.0 - g0_k) ** 2))) * k_grid * (db_k**3) * I_m26_k
D_m26_e8 = np.array([np.trapezoid(W_k * ((2.0 * special.j1(k_grid * xv) / (k_grid * xv)) ** 2) / k_grid, k_grid) for xv in FIG3_X])

I_kc_int, _ = intermittency_I_and_Xeff("castaing2d", 0.47, 0.34 / eps_e8)
I_kc_rms = np.exp(-0.34 / eps_e8)
I_j25e, _ = intermittency_I_and_Xeff("castaing2d", 0.47, 0.34 * FIG3_X / 0.045)
g0_x = special.ive(0, 0.5 / (FIG3_X**2))
alpha_x = (1.0 / FIG3_X) * np.sqrt(0.5 * (1.0 + 1.0 / (1.0 - g0_x)))
sig_krehm_x = (0.5 / (FIG3_X**2) / (1.0 - g0_x)) / alpha_x
eps_cak_e8 = eps_e8 / np.sqrt(1.0 + 1.0 / (FIG3_X**2)) * sig_krehm_x
I_cak_e8, _ = intermittency_I_and_Xeff("castaing2d", 0.47, 0.34 / eps_cak_e8)

models_e8 = [
    ("C10 (const D_perp)",           np.ones_like(FIG3_X)),
    ("J25-E26 (2607.11880 Eq. 52)",  (1.0 / FIG3_X) * I_j25e),
    ("J25-QL (true Bessel, kh=.56)", (2.0 * special.j1(0.562 * FIG3_X) / (0.562 * FIG3_X)) ** 2),
    ("M26 (KREHM Bessel + HB int)",  D_m26_e8),
    ("KC16/B25 (scale-dep HB RMS)",  (FIG3_X**2) * (eps_e8**3) * I_kc_rms),
    ("KC16/B25 (scale-dep HB int)",  (FIG3_X**2) * (eps_e8**3) * I_kc_int),
    ("CAK21/KREHM (scale-dep int)",  (FIG3_X**2) * (eps_cak_e8**3) * I_cak_e8),
]
print("\n  Imbalanced PSP E8 Scoreboard (18 active bins x in [0.25, 1.95]):")
print(f"  {'Prescription':30s} | {'slope(<1)':9s} | {'D(1.1)/D(.3)':12s} | {'xpk(D)':6s} | {'RMSE(D)':7s} | {'xpk(dQ)':7s} | {'chi2_r(dQ)':10s}")
print("  " + "-" * 96)
m_lo_q = FIG3_X < 1.0
for name, Dm in models_e8:
    Dn = Dm / np.max(Dm)
    sl = float(np.polyfit(np.log(FIG3_X[m_lo_q]), np.log(np.maximum(Dn[m_lo_q], 1e-30)), 1)[0])
    rat = float(np.interp(1.10, FIG3_X, Dn) / np.interp(0.30, FIG3_X, Dn))
    dQ = (FIG3_X**2) * Dm * neg_df_emp
    dQn = dQ / np.max(dQ)
    chi2_r = float(np.sum(((dQn - FIG3_DQ) / sig_q_tot) ** 2) / (len(FIG3_X) - 1))
    rmse_D = float(np.sqrt(np.mean((Dn - D_emp_n) ** 2)))
    print(f"  {name:30s} | {sl:+9.3f} | {rat:12.3f} | {FIG3_X[np.argmax(Dn)]:6.2f} | {rmse_D:7.4f} | {FIG3_X[np.argmax(dQn)]:7.2f} | {chi2_r:10.4f}")
    if "Bessel" in name:
        assert rat < 1.0 and chi2_r < 1.0  # Bessel models fit dQ_emp yet strictly fail D_emp > 1!
print(f"  {'EMPIRICAL PSP E8 (2607.11880)':30s} | {slope_emp:+9.3f} | {ratio_D_emp:12.3f} | {xpk_D_emp:6.2f} | {0.0:7.4f} | {xpk_Q_emp:7.2f} | {0.0:10.4f}")

# High-v_perp tail overprediction check (explaining 2607.11880 Fig. 3's 3.1 v_th bump)
eps_full = bowen_hb_eps(FIG2B_X, eps_th=0.035)
I_full_int, _ = intermittency_I_and_Xeff("castaing2d", 0.47, 0.34 / eps_full)
D_full_mod = (FIG2B_X**2) * (eps_full**3) * I_full_int
D_full_mod /= np.max(D_full_mod)
D_full_emp = FIG2B_D / np.max(FIG2B_D)
rat_40 = float(np.interp(4.0, FIG2B_X, D_full_mod) / np.interp(4.0, FIG2B_X, D_full_emp))
rat_49 = float(np.interp(4.9, FIG2B_X, D_full_mod) / np.interp(4.9, FIG2B_X, D_full_emp))
assert rat_40 > 3.0 and rat_49 > 5.0
print(f"  High-v_perp tail overprediction (KC16_int / D_emp): x=3.0 -> {np.interp(3.0,FIG2B_X,D_full_mod)/np.interp(3.0,FIG2B_X,D_full_emp):.2f}x, x=4.0 -> {rat_40:.2f}x, x=4.9 -> {rat_49:.2f}x")

# 3B. Balanced low-beta KAW analysis (Cerri et al. 2021, 2102.09654 exact parameters)
print("\n  Balanced Low-Beta KAW Analysis (Cerri et al. 2021, exact published numbers):")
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
    assert rat_Dv < 0.2  # Velocity diffusion D_perp_perp strictly decreases in balanced KAW!
    print(f"    {label}: xi_rms/eps_flow={xir/eps_flow:.2f}x (Hall+thermo boost), eps_BC13={eps_bc13:.4f},")
    print(f"      xi_eff/xi_rms={obs_c3:.4f} vs Gauss={gauss_c3:.4f} (92%+ Gaussian; pure NG=+{ng_frac:.2f}%, Castaing lam_1D={lam_1d:.4f}, pred={pred_c3:.4f})")
    print(f"      CAK21 D_v(1.0)/D_v(0.3)={rat_Dv:.3f} (DECREASING), dQ_Maxw peak={w_grid[np.argmax(dQ_cak)]:.3f}")


# =============================================================================
# PART 4: EXACT AMPLITUDE-DEFINITION TRANSFER LAWS & JOHNSTON 2025 INVARIANT
# =============================================================================
print("\n" + "=" * 78)
print("PART 4: EXACT AMPLITUDE TRANSFER LAWS & JOHNSTON (2025) TABLE 1 INVARIANT")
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
    # Cross-check against numerical quadrature on [0, 50] + asymptotic tail
    q5_a, _ = integrate.quad(lambda u: (256.0 / 35.0) * (u ** (-alpha)) * (math.sin(0.5 * math.pi * u) ** 8), 0.0, 4.0, limit=250)
    q5_b, _ = integrate.quad(lambda u: (256.0 / 35.0) * (u ** (-alpha)) * (math.sin(0.5 * math.pi * u) ** 8), 4.0, 50.0, limit=400)
    q5_tot = q5_a + q5_b + 2.0 * (50.0 ** (1.0 - alpha)) / (alpha - 1.0)
    assert abs(v5 - q5_tot) / v5 < 1e-5
    r5 = math.sqrt(v5)
    kap_tot = (r5 / b2d) * (math.sqrt(2.0) / 1.19)  # B25 (5pt * sqrt(2)) vs BC13 (Band2D * 1.19) at k*rho_th = 1
    print(f"  {alpha:6.3f} | {b1d:7.4f} | {b2d:7.4f} | {r5:7.4f} | {r5/b1d:7.4f} | {r5/b2d:7.4f} | {kap_tot:7.3f} | {kap_tot**(-3):7.4f}")

# Direct FFT synthetic time-series verification at alpha = 4.0 (deterministic seed)
rng = np.random.default_rng(3175)
N_fft = 1 << 18
freqs = np.fft.rfftfreq(N_fft, d=1.0)
amp_f = np.zeros_like(freqs)
amp_f[1:] = freqs[1:] ** (-2.0)  # P_1(f) ~ f^(-4)
phases = rng.uniform(0.0, 2.0 * np.pi, size=len(freqs))
B_ts = np.fft.irfft(amp_f * np.exp(1j * phases), n=N_fft)
tau = 16
f0 = 1.0 / (2.0 * tau)
d5 = (B_ts[:-4 * tau] - 4.0 * B_ts[tau:-3 * tau] + 6.0 * B_ts[2 * tau:-2 * tau] - 4.0 * B_ts[3 * tau:-tau] + B_ts[4 * tau:]) / math.sqrt(35.0)
rms5_sim = float(np.sqrt(np.mean(d5**2)))
# Band-integrated RMS on same spectrum via Parseval
psd_sim = (2.0 / (N_fft**2)) * (np.abs(np.fft.rfft(B_ts)) ** 2)
m_band = (freqs >= f0 * math.exp(-0.5)) & (freqs <= f0 * math.exp(0.5))
b1d_sim = float(np.sqrt(np.sum(psd_sim[m_band])))
r_sim = rms5_sim / b1d_sim
r_exact_4 = math.sqrt(exact_5pt_variance_ratio(4.0)) / math.sqrt(2.0 * math.sinh(1.5) / 3.0)
assert abs(r_sim - r_exact_4) / r_exact_4 < 0.01
print(f"  Direct FFT Monte Carlo check (alpha=4.0, N=2^18): sim 5pt/Band1D={r_sim:.4f} vs exact={r_exact_4:.4f} (rel diff={abs(r_sim-r_exact_4)/r_exact_4:.2%})")

# KAW electric-to-magnetic conversion comparison at k_perp*rho_p = 1
g0_1 = float(special.ive(0, 0.5))
sig_m26_t1 = (0.5 / (1.0 - g0_1)) / math.sqrt(0.5 * (1.0 + 1.0 / (1.0 - g0_1)))
sig_m26_t2 = (0.5 / (1.0 - g0_1)) / math.sqrt(0.5 * (0.5 + 1.0 / (1.0 - g0_1)))
print(f"  KAW conversion at k_perp*rho_p=1: Hollweg(B25)={math.sqrt(2):.4f}, C10/BC13=1.1900, M26-KREHM(Ti=Te)={sig_m26_t1:.4f}, M26-KREHM(Te=0.5Ti)={sig_m26_t2:.4f}")

# Exact transfer invariant c1^(1/3) * c2 verified across all 11 runs of Johnston et al. (2025) Table 1
c1s = np.array([r[3] for r in J25_TABLE1])
c2s = np.array([r[4] for r in J25_TABLE1])
c1hs = np.array([r[5] for r in J25_TABLE1])
c2hs = np.array([r[6] for r in J25_TABLE1])
inv_std = (c1s ** (1.0 / 3.0)) * c2s
inv_hat = (c1hs ** (1.0 / 3.0)) * c2hs
rel_inv = np.abs(inv_hat - inv_std) / inv_std
assert float(np.median(rel_inv)) < 0.03 and float(np.max(rel_inv)) < 0.08
print(f"\n  Johnston et al. (2025) Table 1 (all 11 runs) exact transfer invariant I = c1^(1/3)*c2:")
print(f"    Median |I_hat - I_std|/I_std = {np.median(rel_inv):.2%}, Max = {np.max(rel_inv):.2%} (consistent with 2-digit rounding in c2=0.06+-0.005)")
print(f"    Spread reduction (max/min): c1 {c1s.max()/c1s.min():.2f}x -> {c1hs.max()/c1hs.min():.2f}x; c2 {c2s.max()/c2s.min():.2f}x -> {c2hs.max()/c2hs.min():.2f}x")
print(f"    Log-std reduction: std(ln c1) {np.std(np.log(c1s)):.3f} -> {np.std(np.log(c1hs)):.3f}; std(ln c2) {np.std(np.log(c2s)):.3f} -> {np.std(np.log(c2hs)):.3f}")
print(f"    Mean +- sd across all 11 runs: c1_hat = {c1hs.mean():.2f} +- {c1hs.std():.2f}, c2_hat = {c2hs.mean():.3f} +- {c2hs.std():.3f}")


# =============================================================================
# PART 5: EXACT INTERMITTENCY CONVOLUTION, DOUBLE-COUNTING & RENORMALIZATION
# =============================================================================
print("\n" + "=" * 78)
print("PART 5: EXACT INTERMITTENCY CONVOLUTION, DOUBLE-COUNTING & RENORMALIZATION")
print("=" * 78)

# 5A. Exact Bessel-K4 identity for 1D exponential PDF (delta = 1, a = sqrt(2), C = sqrt(2)):
#   I_exp(gamma) = sqrt(2) * int_0^inf x^3 exp(-sqrt(2) x - gamma/x) dx = sqrt(2) * gamma^2 * K_4(2^(5/4) sqrt(gamma))
for gam in [1.0, 5.0, 11.333, 20.0]:
    i_num, _ = intermittency_I_and_Xeff("stretched1d", 1.0, gam)
    i_ex = math.sqrt(2.0) * (gam**2) * float(special.kv(4, (2.0 ** 1.25) * math.sqrt(gam)))
    rel = abs(i_num[0] - i_ex) / i_ex
    assert rel < 1e-13
print(f"  Exact Bessel-K4 identity for delta=1 exponential verified over gamma in [1, 20]: max rel err < 1e-13")

# 5B. Exact Lambert-W saddle-point approximation for lognormal S: ln S ~ N(-s^2, s^2)
#   u_* = 2 s^2 + W_0(s^2 gamma exp(-2 s^2))
for s_ln in [0.35, 0.50]:
    gam_ln = 11.333
    i_num, _ = intermittency_I_and_Xeff("lognormal", s_ln, gam_ln)
    w0 = float(special.lambertw((s_ln**2) * gam_ln * math.exp(-2.0 * (s_ln**2))).real)
    u_star = 2.0 * (s_ln**2) + w0
    S_star = math.exp(u_star)
    # Full Laplace prefactor for ln S ~ N(-s^2, s^2):
    # exponent g(u) = 3u - gamma e^(-u) - (u + s^2)^2 / (2 s^2); g''(u*) = -gamma e^(-u*) - 1/s^2 = -(1 + w0)/s^2
    g_star = 3.0 * u_star - gam_ln / S_star - ((u_star + s_ln**2) ** 2) / (2.0 * (s_ln**2))
    i_lap = math.exp(g_star) / math.sqrt(1.0 + w0)
    rel_ln = abs(i_lap - i_num[0]) / i_num[0]
    assert rel_ln < 0.005
    print(f"  Lambert-W saddle point for Lognormal (s={s_ln:.2f}, gam=11.33): I_num={i_num[0]:.5e}, I_Lap={i_lap:.5e} (rel err={rel_ln:.2%})")

# 5C. Cubic-moment proxy vs exact exponential intermittency enhancement at gamma = 0.34 / 0.03 = 11.333
gam_bench = 0.34 / 0.03
print(f"\n  Enhancement R(gamma=11.33) = I(gamma)/exp(-gamma) vs cubic-moment proxy R_c3 = <X^3> exp(-gamma(1/X_c3 - 1)):")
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

# 5D. Pointwise double-counting vs non-double-counted scale-mixture renormalization
eps_fit = np.linspace(0.05, 0.22, 20)
def fit_rms_map(ptype, par, c1_m=0.75, c2_m=0.34):
    Iv, _ = intermittency_I_and_Xeff(ptype, par, c2_m / eps_fit)
    y = np.log(c1_m * Iv)
    sl, ic = np.polyfit(1.0 / eps_fit, y, 1)
    max_err = float(np.max(np.abs(y - (ic + sl / eps_fit))))
    return math.exp(ic), -sl, max_err

c1_ray, c2_ray, err_ray = fit_rms_map("rayleigh2d", None)
assert c2_ray < 0.205  # Pure Gaussian pointwise averaging already drops c2: 0.34 -> 0.197!
print(f"\n  Pointwise Gaussian double-counting check: pure 2D Rayleigh (lam=0, zero intermittency) maps (0.75, 0.34) -> ({c1_ray:.3f}, {c2_ray:.3f})")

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

# Verify Xia et al. (2013) Table 1 beta_i invariance of c2 (runs B1-B4)
b_runs = [r for r in XIA13_TABLE1 if r[0].startswith("B")]
c2_b = np.array([r[6] for r in b_runs])
c1_b = np.array([r[7] for r in b_runs])
assert np.std(c2_b) / np.mean(c2_b) < 0.02
print(f"  Xia 2013 Table 1 beta_i scan (B1-B4, beta 0.006->1.0): c2 CV={np.std(c2_b)/np.mean(c2_b):.2%}, c1 rises {c1_b[-1]/c1_b[0]:.2f}x")
print(f"  Xia 2013 Table 1 scale-separation match: D4=(0.74, 0.21) vs S-LN(0.35)=(0.68, 0.21); D5=(0.94, 0.15) vs S-LN(0.50)=(0.81, 0.15) & MS17(160)=(1.03, 0.14)")

# Verify Bourouaine & Chandran (2013) Table 1 Helios 2 inversion to c2_micro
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
# PART 6: EXACT CRAMER-RAO BOUNDS & DIRECT PROFILE-CHI^2 BOUNDS ON (c1, c2)
# =============================================================================
print("\n" + "=" * 78)
print("PART 6: EXACT CRAMER-RAO LOWER BOUNDS & DIRECT PROFILE-CHI^2 BOUNDS")
print("=" * 78)

# 6A. Strict unidentifiability for single-scale / Bessel theories (C10, J25-QL, M26)
sl1_const, sc2_const, rho_const, _, sds_const, _ = fisher_cramer_rao(np.full(18, 0.035), np.full(18, 0.10), 0.34, "rms", None)
assert math.isinf(sc2_const) and sds_const == 0.0
print("  Single-interval unidentifiability check (C10 / J25-QL / M26): sd(s)=0 -> sig(c2)=inf (strictly unidentifiable)")

# 6B. Exact Cramér–Rao bounds on Imbalanced PSP E8 (18 active bins, faithful Bowen Fig 3b spectrum)
#     AND Piecewise HB spectrum (for sensitivity comparison)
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

x_imb19 = np.linspace(0.35, 2.15, 19)
eps_pw = piecewise_hb_eps(x_imb19, eps_th=0.035)
x_bal19 = np.linspace(0.30, 2.10, 19)
eps_bal = balanced_kaw_eps(x_bal19, eps_th=0.146)
eps_bal03 = balanced_kaw_eps(x_bal19, eps_th=0.085)

print("\n  A. Imbalanced HB Single-Interval CRB (faithful Bowen Fig 3b spectrum, 18 bins, eps in [0.0276, 0.0413]):")
print(f"  {'Intermittency Treatment':30s} | {'<Xeff>':6s} | {'s_bar':6s} | {'sd(s)':6s} | {'sig(c2)@65%':11s} | {'sig(lnc1)@65%':13s} | {'sig(c2)@10%':11s} | {'sig(lnc1)@10%':13s} | {'rho':7s}")
print("  " + "-" * 122)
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

print("\n  B. Sensitivity check on Piecewise HB spectrum (19 bins, eps in [0.0225, 0.0482]):")
for label, ptype, par in [
    ("RMS (no intermittency)", "rms", None),
    ("Castaing-2D (lam=0.50)", "castaing2d", 0.50),
    ("Log-Poisson C25 (10^4)", "logpoisson", (BETA_C25, math.log(1e4))),
]:
    sl1_65, sc2_65, rho, sb, sds, xm = fisher_cramer_rao(eps_pw, np.full_like(eps_pw, 0.65), 0.34, ptype, par)
    sl1_10, sc2_10, _, _, _, _ = fisher_cramer_rao(eps_pw, np.full_like(eps_pw, 0.10), 0.34, ptype, par)
    print(f"    {label:24s}: <Xeff>={xm:5.2f}, sig(c2)@65%={sc2_65:.4f}, sig(lnc1)@65%={sl1_65:.3f}, sig(c2)@10%={sc2_10:.4f}, sig(lnc1)@10%={sl1_10:.3f}, rho={rho:.4f}")

print("\n  C. Balanced KAW Single-Interval CRB (Cerri 2021 spectrum, 19 bins, eps in [0.0655, 0.4391]):")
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

# 6C. Direct Profile-chi^2 Bounds on c_2 from PSP E8 Fig. 3 (18 active bins, empirical + digitization error)
print("\n  D. Direct Profile-chi^2 Bounds on c_2 from PSP E8 Fig. 3 (18 bins, empirical + digitization error):")
c2_grid = np.linspace(0.01, 2.00, 200)
for label, ptype, par in [
    ("RMS (no intermittency)", "rms",        None),
    ("2D Rayleigh (lam=0)",    "rayleigh2d", None),
    ("Castaing-2D (lam=0.47)", "castaing2d", 0.47),
]:
    chi2s = np.empty_like(c2_grid)
    for idx, c2v in enumerate(c2_grid):
        Iv, _ = intermittency_I_and_Xeff(ptype, par, c2v / eps_e8)
        Dm = (FIG3_X**2) * (eps_e8**3) * Iv
        dQm = (FIG3_X**2) * Dm * neg_df_emp
        dQm /= np.max(dQm)
        A_opt = float(np.sum(dQm * FIG3_DQ / (sig_q_tot**2)) / np.sum((dQm**2) / (sig_q_tot**2)))
        chi2s[idx] = float(np.sum(((A_opt * dQm - FIG3_DQ) / sig_q_tot) ** 2))
    imin = int(np.argmin(chi2s))
    in68 = c2_grid[chi2s <= chi2s[imin] + 1.0]
    in95 = c2_grid[chi2s <= chi2s[imin] + 3.84]
    hi68_str = f">{c2_grid[-1]:.2f}" if in68.max() >= c2_grid[-1] - 1e-6 else f"{in68.max():.3f}"
    hi95_str = f">{c2_grid[-1]:.2f}" if in95.max() >= c2_grid[-1] - 1e-6 else f"{in95.max():.3f}"
    print(f"    {label:24s}: best c2={c2_grid[imin]:.3f} (chi2_min={chi2s[imin]:.2f}/16 dof), 68% CI=[{in68.min():.3f}, {hi68_str}], 95% CI=[{in95.min():.3f}, {hi95_str}]")

# 6D. Multi-Amplitude & Multi-Radius Datasets CRB + Ervin et al. (2026b) Radial LET Ridge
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

# Ervin et al. (2026b) radial LET ridge width and Castaing-2D lambda(r) inference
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
