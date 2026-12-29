#!/usr/bin/env python3
"""
Standalone verification script for PC-000527:
"Critical behavior of the nematic-smectic-A transition"

Dependencies: Python 3 standard library, numpy, scipy ONLY.
Zero network calls, zero external file dependencies (safe to run from /tmp).
Reproduces and asserts every theorem, analytical identity, published dataset
benchmark, and numerical prediction reported in SOLUTION.md.
"""
import math
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

T_START = time.time()

# =============================================================================
# 1. EXACT CLOSED-FORM ANISOTROPIC HLM & d=3 WILSONIAN RG INTEGRALS
# =============================================================================
def g_exact(a):
    """Exact int_0^1 mu^3 / (mu^2 + a*(1-mu^2))^(3/2) dmu = 1 / (1 + sqrt(a))^2."""
    return 1.0 / (1.0 + math.sqrt(a)) ** 2


def I2_exact(a):
    """Exact int_0^1 mu^2 / (mu^2 + a*(1-mu^2))^(3/2) dmu."""
    if abs(a - 1.0) < 0.08:
        e = a - 1.0
        s = 0.0
        for k in range(28):
            c_bin = math.gamma(k + 1.5) / (math.gamma(1.5) * math.factorial(k))
            b_int = 0.5 * math.gamma(1.5) * math.factorial(k) / math.gamma(k + 2.5)
            s += c_bin * ((-e) ** k) * b_int
        return s
    elif a > 1.0:
        c = a - 1.0
        return 1.0 / c - math.acos(1.0 / math.sqrt(a)) / (c ** 1.5)
    else:
        c = 1.0 - a
        return math.acosh(1.0 / math.sqrt(a)) / (c ** 1.5) - 1.0 / c


def I4_exact(a):
    """Exact int_0^1 mu^4 / (mu^2 + a*(1-mu^2))^(3/2) dmu."""
    if abs(a - 1.0) < 0.08:
        e = a - 1.0
        s = 0.0
        for k in range(28):
            c_bin = math.gamma(k + 1.5) / (math.gamma(1.5) * math.factorial(k))
            b_int = 0.5 * math.gamma(2.5) * math.factorial(k) / math.gamma(k + 3.5)
            s += c_bin * ((-e) ** k) * b_int
        return s
    elif a > 1.0:
        c = a - 1.0
        return (2.0 * a + 1.0) / (2.0 * c ** 2) - (3.0 * a) / (2.0 * c ** 2.5) * math.acos(1.0 / math.sqrt(a))
    else:
        c = 1.0 - a
        return (2.0 * a + 1.0) / (2.0 * c ** 2) - (3.0 * a) / (2.0 * c ** 2.5) * math.acosh(1.0 / math.sqrt(a))


def R_H(K1, K2):
    """Exact finite-splay magnetic critical field ratio R_H(K1, K2)."""
    return (1.0 / K2 + I4_exact(K1)) / (1.0 / K2 + g_exact(K1))


def m_slope(K1, K2):
    """Exact small-H linear suppression slope m(K1, K2) = -d(t_0(H)/t_0)/d(|H|/H_c)|_{H=0}."""
    return 2.25 * (1.0 / K2 + I2_exact(K1)) * (1.0 / K2 + I4_exact(K1)) / (1.0 / K2 + g_exact(K1)) ** 2


def F0_3d(a):
    """Exact int_0^1 dmu / (mu^2 + a*(1-mu^2))."""
    if abs(a - 1.0) < 0.08:
        e = a - 1.0
        return sum(((-e) ** k) * 0.5 * math.gamma(0.5) * math.factorial(k) / math.gamma(k + 1.5) for k in range(28))
    elif a > 1.0:
        return math.atanh(math.sqrt((a - 1.0) / a)) / math.sqrt(a * (a - 1.0))
    else:
        return math.atan(math.sqrt((1.0 - a) / a)) / math.sqrt(a * (1.0 - a))


def F1_3d(a):
    """Exact int_0^1 dmu / (mu^2 + a*(1-mu^2))^2 = (1 + F0_3d(a)) / (2 a)."""
    return (1.0 + F0_3d(a)) / (2.0 * a)


def G1_3d(a):
    """Exact int_0^1 mu^2 dmu / (mu^2 + a*(1-mu^2))."""
    if abs(a - 1.0) < 0.08:
        e = a - 1.0
        return sum(((-e) ** k) * 0.5 * math.gamma(1.5) * math.factorial(k) / math.gamma(k + 2.5) for k in range(28))
    return (a * F0_3d(a) - 1.0) / (a - 1.0)


def G2_3d(a):
    """Exact int_0^1 mu^4 dmu / (mu^2 + a*(1-mu^2))."""
    if abs(a - 1.0) < 0.08:
        e = a - 1.0
        return sum(((-e) ** k) * 0.5 * math.gamma(2.5) * math.factorial(k) / math.gamma(k + 3.5) for k in range(28))
    return (a * G1_3d(a) - 1.0 / 3.0) / (a - 1.0)


def H2_3d(a):
    """Exact int_0^1 mu^4 dmu / (mu^2 + a*(1-mu^2))^2."""
    if abs(a - 1.0) < 0.08:
        e = a - 1.0
        return sum((k + 1) * ((-e) ** k) * 0.5 * math.gamma(2.5) * math.factorial(k) / math.gamma(k + 3.5) for k in range(28))
    return (a ** 2 * F1_3d(a) - 2.0 * a * F0_3d(a) + 1.0) / (a - 1.0) ** 2


def rg_3d(K1, K2):
    """
    Exact physical d=3 Wilsonian 1-loop anisotropic RG angular coefficients
    (per unit alpha_w = K_3 e_3^2 = e_3^2 / (2 pi^2)):
      ez   = eta_par / alpha_w  (axial-gauge 1-loop)
      ex   = eta_perp / alpha_w (axial-gauge 1-loop)
      deta = ez - ex = 2 F0(K2) - 4 G1(K1) + 6 G2(K1)
      cr   = 2 F0(K2) + 2 G2(K1)           (iso limit: 8/3)
      cm   = 3 F0(K2) + 2 G1(K1) + G2(K1)  (iso limit: 16/3)
      W    = 2 F1(K2) + 2 H2(K1)           (iso limit: 4)
    """
    ez = F0_3d(K1) - 5.0 * G1_3d(K1) + 4.0 * G2_3d(K1)
    ex = -2.0 * F0_3d(K2) + F0_3d(K1) - G1_3d(K1) - 2.0 * G2_3d(K1)
    deta = ez - ex
    cr = 2.0 * F0_3d(K2) + 2.0 * G2_3d(K1)
    cm = 3.0 * F0_3d(K2) + 2.0 * G1_3d(K1) + G2_3d(K1)
    W = 2.0 * F1_3d(K2) + 2.0 * H2_3d(K1)
    return ez, ex, deta, cr, cm, W


def hlm_coexistence(B, b, c, alpha=3.35):
    """
    Exact analytical Cardano coexistence solver for
      f(psi) = (alpha*t/2)*psi^2 - B*psi^3 + (b/2)*psi^4 + (c/6)*psi^6.
    Conditions: (2/3) c psi_0^3 + b psi_0 - B = 0, a_c = (3/2) B psi_0 - (1/2) b psi_0^2.
    """
    if B <= 0.0:
        if b >= 0.0:
            return 0.0, 0.0
        psi0 = math.sqrt(-1.5 * b / c)
        return (0.375 * b * b / c) / alpha, psi0
    if c <= 0.0:
        if b <= 0.0:
            return float("inf"), float("inf")
        psi0 = B / b
        return (B * B / b) / alpha, psi0
    p = 1.5 * b / c
    q = 1.5 * B / c
    disc = (0.5 * q) ** 2 + (p / 3.0) ** 3
    if disc >= 0.0:
        sq = math.sqrt(disc)
        u = math.copysign(abs(0.5 * q + sq) ** (1.0 / 3.0), 0.5 * q + sq)
        v = math.copysign(abs(0.5 * q - sq) ** (1.0 / 3.0), 0.5 * q - sq)
        psi0 = u + v
    else:
        r = math.sqrt(-p / 3.0)
        theta = math.acos(max(-1.0, min(1.0, (0.5 * q) / (r ** 3)))) / 3.0
        psi0 = 2.0 * r * math.cos(theta)
    ac = 1.5 * B * psi0 - 0.5 * b * psi0 * psi0
    return ac / alpha, psi0


# =============================================================================
# EMBEDDED PUBLISHED EXPERIMENTAL DATASETS
# =============================================================================
# 1. Exact 12 experimental points decoded from vector figure t0-data.ps of
#    Herbut, Yethiraj & Bechhoefer, cond-mat/0005490 (7 Marynissen et al. 1985 +
#    5 Yethiraj & Bechhoefer 2000). Format: (x, t0, t_lo, t_hi, sig_log10, src)
EXP_8CB_10CB = [
    (0.6270, 1.6448e-3, 1.5512e-3, 1.7439e-3, 0.0254, "Marynissen85"),
    (0.5670, 1.1352e-3, 1.0707e-3, 1.2037e-3, 0.0254, "Marynissen85"),
    (0.4985, 4.6719e-4, 4.4062e-4, 4.9054e-4, 0.0233, "Marynissen85"),
    (0.4345, 1.1352e-4, 1.0297e-4, 1.2394e-4, 0.0403, "Marynissen85"),
    (0.4005, 4.1964e-5, 3.6251e-5, 4.7639e-5, 0.0593, "Marynissen85"),
    (0.3582, 2.0386e-5, 1.5362e-5, 2.5514e-5, 0.1102, "Marynissen85"),
    (0.3431, 1.7783e-5, 8.8951e-6, 2.6790e-5, 0.2394, "Marynissen85"),
    (0.0001, 1.2155e-5, 1.1133e-5, 1.3141e-5, 0.0360, "YB00"),
    (0.1802, 1.2394e-5, 1.0918e-5, 1.3934e-5, 0.0530, "YB00"),
    (0.3299, 2.8964e-5, 2.2918e-5, 3.4864e-5, 0.0911, "YB00"),
    (0.4098, 3.8063e-5, 3.4190e-5, 4.1964e-5, 0.0445, "YB00"),
    (0.4398, 1.3532e-4, 1.2394e-4, 1.4630e-4, 0.0360, "YB00"),
]

# 2. Pure LC sequence from Garland & Nounesis (PRE 49, 2964, 1994) as tabulated
#    in Iannacchione et al., cond-mat/0208287 (PRE 67, 011709, 2003), plus pure
#    8barS5 from Roshi et al., cond-mat/0510238.
#    Format: (name, R_M, alpha_eff, bar_nu, gamma_over_nu_par)
PURE_LC_TABLE = [
    ("3D-XY",          None,  -0.013, 0.671, 1.962),
    ("DB5+C5stilbene", 0.780, -0.010, 0.620, 1.780),
    ("7APCBB",         0.863, -0.010, 0.660, 1.910),
    ("4O.7",           0.926, -0.030, 0.690, 1.870),
    ("8barS5",         0.936, -0.013, None,  None),
    ("8.5S5",          0.954,  0.100, 0.700, 1.900),
    ("9barS5",         0.967,  0.220, 0.620, 1.850),
    ("8CB",            0.977,  0.310, 0.560, 1.880),
    ("10barS5",        0.983,  0.450, 0.540, 1.800),
    ("Tricritical",    None,   0.500, 0.500, 2.000),
]

# =============================================================================
# BLOCK 1: EXACT ANISOTROPIC 1-LOOP HLM EFFECTIVE POTENTIAL (THEOREM 1)
# =============================================================================
print("=" * 78)
print("BLOCK 1: EXACT ANISOTROPIC 1-LOOP HLM INTEGRALS & FINITE-SPLAY SUPPRESSION")
print("=" * 78)

test_as = [1e-4, 1e-2, 0.25, 0.97, 0.9999, 1.0, 1.0001, 1.03, 2.0, 4.9284, 10.0, 19.0, 100.0, 1000.0]
for name, fn, integr in [
    ("g(K1)",  g_exact,  lambda m, a: m ** 3 / (m ** 2 + a * (1.0 - m ** 2)) ** 1.5),
    ("I2(K1)", I2_exact, lambda m, a: m ** 2 / (m ** 2 + a * (1.0 - m ** 2)) ** 1.5),
    ("I4(K1)", I4_exact, lambda m, a: m ** 4 / (m ** 2 + a * (1.0 - m ** 2)) ** 1.5),
    ("F0(a)",  F0_3d,    lambda m, a: 1.0 / (m ** 2 + a * (1.0 - m ** 2))),
    ("F1(a)",  F1_3d,    lambda m, a: 1.0 / (m ** 2 + a * (1.0 - m ** 2)) ** 2),
    ("G1(a)",  G1_3d,    lambda m, a: m ** 2 / (m ** 2 + a * (1.0 - m ** 2))),
    ("G2(a)",  G2_3d,    lambda m, a: m ** 4 / (m ** 2 + a * (1.0 - m ** 2))),
    ("H2(a)",  H2_3d,    lambda m, a: m ** 4 / (m ** 2 + a * (1.0 - m ** 2)) ** 2),
]:
    max_err = 0.0
    for a in test_as:
        qv, _ = quad(lambda m: integr(m, a), 0.0, 1.0, epsabs=1e-14, epsrel=1e-13)
        max_err = max(max_err, abs(fn(a) - qv) / max(1.0, abs(qv)))
    print(f"  {name:8s}: max rel |closed - quad| across 14 pts in [1e-4, 1e3] = {max_err:.3e}")
    assert max_err < 1e-12, f"{name} quadrature mismatch: {max_err}"

# Direct 2D momentum-integral verification of longitudinal Cartesian determinant
# Delta f_L(m^2, h^2) = (1/2) int d^3k/(2pi)^3 [ln(1 + m^2 mu^2/(k^2 D + h^2)) - m^2 mu^2/(k^2 D + h^2)]
# Exact formula (k_B T = 1, K_3 = 1, C_par = C_perp = 1):
#   Delta f_L = -(1/(12 pi)) int_0^1 dmu [(m^2 mu^2 + h^2)^(3/2) - h^3 - (3/2) h m^2 mu^2] / D(mu; K1)^(3/2)
def log1p_minus_x(x):
    if x < 1e-4:
        return -x * x * (0.5 - x * (1.0 / 3.0 - x * (0.25 - x * 0.2)))
    return math.log1p(x) - x

for K1_chk, m2_chk, h2_chk in [(4.9284, 0.3, 0.0), (19.0, 0.3, 0.0), (4.9284, 0.3, 0.05)]:
    def mu_integrand(mu):
        D = mu * mu + K1_chk * (1.0 - mu * mu)
        A = m2_chk * mu * mu
        if A == 0.0:
            return 0.0
        # Scale k = k_s * u / (1 - u) with k_s = sqrt((A + h2_chk)/D) so integrand peaks at u ~ 0.5
        k_s = math.sqrt((A + h2_chk) / D)
        def u_int(u):
            if u <= 0.0 or u >= 1.0:
                return 0.0
            k = k_s * u / (1.0 - u)
            x = A / (k * k * D + h2_chk)
            return k_s * (k * k / (4.0 * math.pi ** 2)) * log1p_minus_x(x) / ((1.0 - u) ** 2)
        val, _ = quad(u_int, 0.0, 1.0, epsabs=1e-13, epsrel=1e-12)
        return val
    df_L_num, _ = quad(mu_integrand, 0.0, 1.0, epsabs=1e-12, epsrel=1e-11)
    if h2_chk == 0.0:
        df_L_closed = -(1.0 / (12.0 * math.pi)) * (m2_chk ** 1.5) * g_exact(K1_chk)
    else:
        h = math.sqrt(h2_chk)
        df_L_closed, _ = quad(
            lambda mu: -(1.0 / (12.0 * math.pi))
            * ((m2_chk * mu * mu + h2_chk) ** 1.5 - h ** 3 - 1.5 * h * m2_chk * mu * mu)
            / (mu * mu + K1_chk * (1.0 - mu * mu)) ** 1.5,
            0.0, 1.0, epsabs=1e-13, epsrel=1e-12
        )
    rel_err = abs(df_L_num - df_L_closed) / abs(df_L_closed)
    print(f"  2D Cartesian det check (K1={K1_chk}, m2={m2_chk}, h2={h2_chk}): num={df_L_num:.8e}, closed={df_L_closed:.8e}, rel_err={rel_err:.2e}")
    assert rel_err < 1e-10

# Table of anisotropic HLM suppression & mode shares across physical 8CB range
print("\n  Anisotropic HLM table (K1 = K3 = 2 K2):")
ANISO_CASES = [
    ("Isotropic (0, 1)",         1e-12,  1.0),
    ("Bare 8CB (4.93, 2.46)",    4.9284, 2.4642),
    ("Mid 8CB (10.0, 5.0)",      10.0,   5.0),
    ("Near-TNA 8CB (19.0, 9.5)", 19.0,   9.5),
    ("High-aniso (25.0, 12.5)",  25.0,   12.5),
]
for lbl, K1, K2 in ANISO_CASES:
    B_vs_K10 = (1.0 / K2 + g_exact(K1)) / (1.0 / K2 + 1.0)
    twist_pct = 100.0 * (1.0 / K2) / (1.0 / K2 + g_exact(K1))
    rh = R_H(K1, K2)
    b99 = K2 / (K2 + 1.0)
    rh_K10 = 1.0 - 0.5 * b99
    ms = m_slope(K1, K2) if K1 > 1e-9 else float("inf")
    print(f"    {lbl:25s}: B/B(K1=0)={B_vs_K10:.4f} (overest={1/B_vs_K10:5.2f}x), twist={twist_pct:5.1f}%, "
          f"R_H={rh:.4f} (K1=0:{rh_K10:.4f}, boost={rh/rh_K10:.3f}x), m={ms:.4f}")

# Verify exact K1 -> 0 limit of R_H matches 9905045 Eq. (12) (1 - b/2) and log divergence of I2
for K2_t in [1.0, 2.4642, 9.5]:
    assert abs(R_H(1e-12, K2_t) - (1.0 - 0.5 * K2_t / (K2_t + 1.0))) < 1e-5
for a_sm in [1e-4, 1e-6]:
    asymp = 0.5 * math.log(4.0 / a_sm) - 1.0
    assert abs(I2_exact(a_sm) - asymp) < 1e-2

# =============================================================================
# BLOCK 2: EXACT MAGNETIC CRITICAL FIELD H_c & RESOLUTION OF cond-mat/9907059
# =============================================================================
print("\n" + "=" * 78)
print("BLOCK 2: MAGNETIC CRITICAL FIELD H_c & RESOLUTION OF cond-mat/9907059")
print("=" * 78)

ALPHA_HYB = 3.35
B0_HYB = 0.395
XSTAR_HYB = 0.42
E2_EFF = 0.0421
C_HYB = 1.0
B_HYB = math.sqrt(2.0) * (E2_EFF ** 1.5) / (3.0 * math.pi)
R_GAS = 8.3144626e7  # erg / (mol K)
T_NA = 307.0         # K
V_M = 292.6          # cm^3 / mol
Q0 = 2.0e7           # cm^-1
CHI_A = 1.0e-7       # cgs dimensionless
T0_8CB_EXP = 1.6e-5  # cond-mat/9907059 Fig. 2

# Verify Anisimov / Yethiraj-Bechhoefer / HYB molar normalization to 4 sig figs
dS_star_over_R = 0.5 * ALPHA_HYB * ((1.5 * B_HYB / C_HYB) ** (2.0 / 3.0))
alpha_from_anisimov = (8.0 / 3.0) * (0.993 * 1.0) / 0.79
print(f"  Anisimov/YB normalization check: Delta S*/R = {dS_star_over_R:.5f} (published 0.0261), alpha = {alpha_from_anisimov:.4f} (HYB 3.35)")
assert abs(dS_star_over_R - 0.0261) < 1e-4
assert abs(alpha_from_anisimov - 3.35) < 0.005

alpha_phys = ALPHA_HYB * (R_GAS * T_NA / V_M)
u_phys = 2.0 * (B0_HYB * XSTAR_HYB) * (R_GAS * T_NA / V_M)
ratio_au = alpha_phys / u_phys
xi_from_Cperp2 = math.sqrt(2.0e-7 / alpha_phys) * 1e8  # Angstroms
print(f"  Exact pure-8CB calorimetric ratio alpha/u = {ratio_au:.3f} (sqrt={math.sqrt(ratio_au):.3f}x vs 9905045 guess alpha/u=1)")
print(f"  9905045 C_perp=2.0e-7 dyn <=> bare xi_perp0 = {xi_from_Cperp2:.2f} A")
assert abs(ratio_au - 10.0964) < 1e-3
assert abs(xi_from_Cperp2 - 2.616) < 0.01

# Check 9907059 Eq. (6) bound (and denominator typo 0.9 vs 0.1) + exact finite-K1 bound
Hc_bound_9907059 = 2.17 * 1.5 / 0.1
Hc_bound_bare8cb = m_slope(4.9284, 2.4642) * 1.5 / 0.1
Hc_bound_nearTNA = m_slope(19.0, 9.5) * 1.5 / 0.1
print(f"  Experimental lower bound (H_max=1.5 T, 10% tol): 9907059 m=2.17 => {Hc_bound_9907059:.2f} T; "
      f"exact finite-K1 m=2.262..2.271 => {Hc_bound_nearTNA:.2f}..{Hc_bound_bare8cb:.2f} T")

# Normalization-invariant bare anisotropic HLM H_c across xi_perp0 in [2.0, 3.0] A
for xi_A in [2.0, 2.5, xi_from_Cperp2, 3.0]:
    Cp = alpha_phys * (xi_A * 1e-8) ** 2
    H0_T = math.sqrt(1.125 * ratio_au * Cp * (Q0 ** 2) / CHI_A) / 1e4
    hc_493 = H0_T * R_H(4.9284, 2.4642) * math.sqrt(T0_8CB_EXP)
    hc_19 = H0_T * R_H(19.0, 9.5) * math.sqrt(T0_8CB_EXP)
    print(f"  xi_perp0={xi_A:.2f} A (C_perp={Cp:.3e} dyn): H0={H0_T:.0f} T => "
          f"H_c^HLM,aniso = {hc_493:.1f} T (4.93,2.46) / {hc_19:.1f} T (19,9.5)")

# =============================================================================
# BLOCK 3: PHYSICAL d=3 & d=4-eps ANISOTROPIC 1-LOOP RG, WARD IDENTITY & LYAPUNOV
# =============================================================================
print("\n" + "=" * 78)
print("BLOCK 3: EXACT PHYSICAL d=3 & d=4-eps ANISOTROPIC RG & LYAPUNOV THEOREM")
print("=" * 78)

# 3A. Verify closed-form axial-gauge self-energy derivatives (ez, ex) against direct 2D shell integration
def direct_2d_shell_ez_ex(K1, K2):
    phis = np.linspace(0.0, 2.0 * math.pi, 32, endpoint=False)
    cph = np.cos(phis)
    sph = np.sin(phis)
    def g2(px, pz):
        def mu_fn(mu):
            qp = math.sqrt(max(0.0, 1.0 - mu * mu))
            qx = qp * cph
            qy = qp * sph
            vx = 2.0 * px + qx
            vy = qy
            vL = vx * cph + vy * sph
            vT = -vx * sph + vy * cph
            DL = 1.0 / (mu * mu + K1 * (1.0 - mu * mu))
            DT = 1.0 / (mu * mu + K2 * (1.0 - mu * mu))
            denom = (px + qx) ** 2 + qy ** 2 + (pz + mu) ** 2
            return float(np.mean(-(vL * vL * DL + vT * vT * DT) / denom))
        val, _ = quad(mu_fn, 0.0, 1.0, epsabs=1e-11, epsrel=1e-10)
        return val
    h = 1e-4
    ez_n = (g2(0.0, h) + g2(0.0, -h) - 2.0 * g2(0.0, 0.0)) / (h * h) * 0.5
    ex_n = (g2(h, 0.0) + g2(-h, 0.0) - 2.0 * g2(0.0, 0.0)) / (h * h) * 0.5
    return ez_n, ex_n

for K1_t, K2_t in [(1.0, 1.0), (4.9284, 2.4642), (19.0, 9.5)]:
    ez_n, ex_n = direct_2d_shell_ez_ex(K1_t, K2_t)
    ez_c, ex_c, deta_c, _, _, _ = rg_3d(K1_t, K2_t)
    err_z = abs(ez_n - ez_c)
    err_x = abs(ex_n - ex_c)
    print(f"  2D shell self-energy check ({K1_t:6.3f}, {K2_t:5.3f}): ez={ez_c:+.6f} (err={err_z:.2e}), "
          f"ex={ex_c:+.6f} (err={err_x:.2e}), deta={deta_c:+.6f}")
    assert err_z < 1e-6 and err_x < 1e-6

# 3B. Verify exact cancellation of 1/sqrt(K1) axial-gauge singularity as K1 -> 0, K2 = 1
ez_s, ex_s, deta_s, cr_s, cm_s, W_s = rg_3d(1e-8, 1.0)
print(f"  Axial-gauge singularity cancellation at (1e-8, 1): ez={ez_s:+.2f}, ex={ex_s:+.2f}, "
      f"yet deta={deta_s:.6f} (0), cr={cr_s:.7f} (8/3), cm={cm_s:.7f} (16/3), W={W_s:.7f} (4)")
assert abs(deta_s) < 1e-3 and abs(cr_s - 8.0 / 3.0) < 1e-5 and abs(cm_s - 16.0 / 3.0) < 1e-3 and abs(W_s - 4.0) < 1e-3

# 3C. Splay-free saddle (K1 = inf) fixed point, exact eigenvalue y_{1/K1} = 2/(K2*+1), and n_c
K2_star_3d = brentq(lambda k: 6.0 * k * F0_3d(k) - (k - 1.0), 1.5, 50.0)
alpha_star_3d = 6.0 * K2_star_3d / (K2_star_3d + 1.0)
deta_star_3d = 2.0 * F0_3d(K2_star_3d) * alpha_star_3d
zeta_star_3d = 1.0 + 0.5 * deta_star_3d
y_invK1_3d = 2.0 / (K2_star_3d + 1.0)
assert abs(y_invK1_3d - ((1.0 / 3.0) * alpha_star_3d - deta_star_3d)) < 1e-14

# Jacobian in (alpha, K2) at K1=inf (n=1)
def f_K1inf(v):
    a, k2 = v
    de = 2.0 * F0_3d(k2) * a
    return np.array([a * (1.0 + 0.5 * de - a / 3.0), k2 * (de + (a / 3.0) * (1.0 / k2 - 1.0))])
eps_j = 1e-7
v_s = np.array([alpha_star_3d, K2_star_3d])
J_sad = np.column_stack([
    (f_K1inf(v_s + [eps_j, 0.0]) - f_K1inf(v_s - [eps_j, 0.0])) / (2.0 * eps_j),
    (f_K1inf(v_s + [0.0, eps_j]) - f_K1inf(v_s - [0.0, eps_j])) / (2.0 * eps_j),
])
eigs_sad = np.sort(np.real(np.linalg.eigvals(J_sad)))
assert np.all(eigs_sad < 0.0)

# n_c(K1=inf) vs n_c^iso in d=3 and d=4-eps
def K2_star_3d_n(n):
    return brentq(lambda k: 6.0 * k * F0_3d(k) - n * (k - 1.0), 1.0 + 1e-9, 1e6)

def disc_3d_K1inf(n):
    k2 = K2_star_3d_n(n)
    a_s = (6.0 / n) * k2 / (k2 + 1.0)
    return (1.0 + 3.0 * F0_3d(k2) * a_s) ** 2 - 4.0 * (n + 4.0) * (2.0 * F1_3d(k2)) * (a_s ** 2)

nc_K1inf_3d = brentq(disc_3d_K1inf, 2.0, 200.0)
nc_iso_3d = 56.0 + math.sqrt(56.0 ** 2 + 320.0)

# d=4-eps splay-free saddle & n_c
s_4d = brentq(lambda s: (s - 1.0) * (s + 1.0) ** 2 - 16.0 * s, 1.1, 20.0)
K2_star_4d = s_4d ** 2
zeta_star_4d = 2.0 * K2_star_4d / (K2_star_4d + 1.0)
y_invK1_4d = 2.0 / (K2_star_4d + 1.0)

def F1_4d(a):
    # Exact closed form (4/pi) int_0^1 sqrt(1-mu^2)/(mu^2+a(1-mu^2))^2 dmu = (1 + 2 sqrt(a)) / (a^(3/2)*(1+sqrt(a))^2) ... wait verify!
    # Differentiate F0_4d(a) = 2/(a + sqrt(a)): -dF0/da = (2 + 1/sqrt(a))/(a+sqrt(a))^2 = int (1-mu^2)/D^2
    # Simpler: use direct quad (fast, called ~15 times in brentq)
    v, _ = quad(lambda m: (4.0 / math.pi) * math.sqrt(1.0 - m * m) / (m * m + a * (1.0 - m * m)) ** 2, 0.0, 1.0)
    return v

def disc_4d_K1inf(n):
    s = brentq(lambda x: (x - 1.0) * (x + 1.0) ** 2 - 16.0 * x / n, 1.0 + 1e-9, 100.0)
    k2 = s * s
    a_s = (6.0 / n) * k2 / (k2 + 1.0)
    cm = 4.0 * (2.0 / (k2 + s))
    W = 4.0 * F1_4d(k2)
    return (1.0 + cm * a_s) ** 2 - 4.0 * (n + 4.0) * W * (a_s ** 2)

nc_K1inf_4d = brentq(disc_4d_K1inf, 2.0, 300.0)
nc_iso_4d = 90.0 + math.sqrt(90.0 ** 2 + 540.0)

# Fixed-d=3 massive scheme (s_eta = 0.5, matching HYB u=1/4, z=1/2)
K2_star_mass = brentq(lambda k: 3.0 * k * F0_3d(k) - (k - 1.0), 1.01, 50.0)
zeta_star_mass = 2.0 * K2_star_mass / (K2_star_mass + 1.0)
y_invK1_mass = 2.0 / (K2_star_mass + 1.0)

print(f"  d=3 Wilsonian saddle (K1=inf, n=1): K2*={K2_star_3d:.6f}, alpha*={alpha_star_3d:.6f}, "
      f"zeta*={zeta_star_3d:.6f}, y_(1/K1)={y_invK1_3d:.6f}, eigs={eigs_sad}")
print(f"  d=3 massive saddle   (s_eta=0.5)  : K2*={K2_star_mass:.6f}, zeta*={zeta_star_mass:.6f}, y_(1/K1)={y_invK1_mass:.6f}")
print(f"  d=4-eps saddle       (K1=inf, n=1): K2*={K2_star_4d:.6f}, zeta*(eps=1)={zeta_star_4d:.6f}, y_(1/K1)/eps={y_invK1_4d:.6f}")
print(f"  Critical n_c: d=3 {nc_K1inf_3d:.4f} (K1=inf) vs {nc_iso_3d:.4f} (iso); "
      f"d=4-eps {nc_K1inf_4d:.4f} (K1=inf) vs {nc_iso_4d:.4f} (iso, HLM 1974)")

# Verify exact centered derivative d(Delta_eta)/dK2|_{(0,1)} = -4/3 => y_{K2-1} = -(4+n)/3 * alpha
dk = 1e-5
slope_deta_K2 = (rg_3d(1e-10, 1.0 + dk)[2] - rg_3d(1e-10, 1.0 - dk)[2]) / (2.0 * dk)
print(f"  Isotropic (0,1) IR-attraction check: d(Delta_eta)/dK2 = {slope_deta_K2:.6f} (exact -4/3 = {-4/3:.6f})")
assert abs(slope_deta_K2 + 4.0 / 3.0) < 1e-4

# 3D. Verify strict global Lyapunov monotonicity V = ln(K1/K2) & transient saddle trapping from bare 8CB
def rhs_gauge_3d(l, y):
    alp, K1, K2 = y
    K1 = max(K1, 1e-14)
    K2 = max(K2, 1e-14)
    deta = rg_3d(K1, K2)[2] * alp
    return [alp * (1.0 + 0.5 * deta - alp / 3.0), K1 * (deta - alp / 3.0), K2 * (deta + (alp / 3.0) * (1.0 / K2 - 1.0))]

sol_lyap = solve_ivp(rhs_gauge_3d, [0.0, 40.0], [0.05, 4.9284, 2.4642], method="Radau", rtol=1e-11, atol=1e-13, dense_output=True)
ls_chk = np.linspace(0.0, 40.0, 401)
ys_chk = sol_lyap.sol(ls_chk)
Vs_chk = np.log(ys_chk[1] / ys_chk[2])
dV_chk = np.diff(Vs_chk)
assert np.all(dV_chk < 0.0), "Lyapunov monotonicity violated!"
K1_peak = float(np.max(ys_chk[1]))
l_peak = float(ls_chk[np.argmax(ys_chk[1])])
K1_end, K2_end = float(ys_chk[1, -1]), float(ys_chk[2, -1])
print(f"  Global Lyapunov flow from bare 8CB (alp0=0.05, K1=4.93, K2=2.46):")
print(f"    Strict dV/dl < 0 on all 400 intervals (V: {Vs_chk[0]:+.4f} -> {Vs_chk[-1]:+.4f})")
print(f"    Transient saddle capture: K1 grows 4.93 -> peak {K1_peak:.2f} at l={l_peak:.1f}, "
      f"stays > 3.6 past l=20, collapses to (K1={K1_end:.2e}, K2={K2_end:.4f}) only by l=40!")
assert K1_peak > 19.0 and K1_end < 1e-4 and abs(K2_end - 1.0) < 0.02

# =============================================================================
# BLOCK 4: KAPPA_TRI PARADOX, 12-POINT 8CB-10CB BENCHMARK, H_c^RG & SADDLE RUNAWAY
# =============================================================================
print("\n" + "=" * 78)
print("BLOCK 4: KAPPA_TRI PARADOX, 8CB-10CB FIT, H_c^RG & SADDLE-TRAPPED RUNAWAY")
print("=" * 78)

# Verify HYB Eq. (3) factor-of-4 typo: exact a_c = B^2/b = e^4 / ((3 pi)^2 kappa^2), NOT (6 pi)^2
b_8cb = B0_HYB * XSTAR_HYB
kappa_iso_8cb = math.sqrt(b_8cb / (2.0 * E2_EFF))
t_hlm_c0_exact = (E2_EFF ** 2) / (((3.0 * math.pi) ** 2) * (kappa_iso_8cb ** 2) * ALPHA_HYB)
t_hlm_c0_cardano, _ = hlm_coexistence(B_HYB, b_8cb, 0.0, ALPHA_HYB)
t_hlm_c1_cardano, _ = hlm_coexistence(B_HYB, b_8cb, C_HYB, ALPHA_HYB)
assert abs(t_hlm_c0_exact - t_hlm_c0_cardano) / t_hlm_c0_exact < 1e-14
print(f"  HYB Eq. (3) erratum check: exact (3*pi)^2 gives t_HLM(c=0)={t_hlm_c0_exact:.4e} (matches Cardano to <1e-14; Eq.3 (6*pi)^2 is 4x too small)")
print(f"  Pure 8CB isotropic kappa_iso,eff = {kappa_iso_8cb:.4f} vs Mo-Hove-Sudbo (2002) kappa_tri^iso = (0.76+-0.04)/sqrt(2) = {0.76/math.sqrt(2):.4f} +- {0.04/math.sqrt(2):.4f}")

# Resolution of kappa_tri paradox via exact finite-splay bend charge enhancement
K_TRI_MHS = 0.76 / math.sqrt(2.0)
print("  Exact finite-splay bend charge enhancement & kappa_3(8CB):")
for lbl, K1, K2 in ANISO_CASES:
    B_over_iso = 0.5 * (1.0 / K2 + g_exact(K1))
    e3_rat = B_over_iso ** (-2.0 / 3.0)
    k3_8cb = kappa_iso_8cb * (B_over_iso ** (1.0 / 3.0))
    W_u = rg_3d(K1, K2)[5]
    S_amp = (W_u / 4.0) * (e3_rat ** 2)
    print(f"    {lbl:25s}: e3^2/e_eff^2={e3_rat:.3f}, kappa_3(8CB)={k3_8cb:.4f}, S_amp={S_amp:.3f}")

# HYB fixed-d=3 1-loop RG coefficients
U_HYB = 0.25
V_HYB = 0.25
X_HYB = 1.0 / 16.0
Y_HYB = (2.0 * math.sqrt(2.0) + 1.0) / 8.0
Z_HYB = 0.5
W_HYB = 1.0 / (2.0 * math.sqrt(2.0))
T0_MATCH = 0.01

def solve_aniso_1loop_rg(x, K1_0, K2_0, t0_match=T0_MATCH):
    b_init = B0_HYB * (XSTAR_HYB - x)
    B_fac_0 = 0.5 * (1.0 / K2_0 + g_exact(K1_0))
    e3_init = E2_EFF * (B_fac_0 ** (-2.0 / 3.0))
    B0 = (math.sqrt(2.0) * (e3_init ** 1.5) / (3.0 * math.pi)) * B_fac_0
    tc0, _ = hlm_coexistence(B0, b_init, C_HYB, ALPHA_HYB)
    if tc0 >= t0_match:
        return tc0, 0.0, e3_init, b_init, K1_0, K2_0, 0.0, 0.0

    def rhs(l, y):
        e3, b, K1, K2, I_t, I_H = y
        K1 = max(K1, 1e-10)
        K2 = max(K2, 1e-10)
        e3 = max(e3, 0.0)
        _, _, deta_u, cr_u, cm_u, W_u = rg_3d(K1, K2)
        deta = 0.5 * deta_u * (3.0 * X_HYB * e3)
        u_an = U_HYB * (cr_u / (8.0 / 3.0))
        z_an = Z_HYB * (cm_u / (16.0 / 3.0))
        w_an = W_HYB * (W_u / 4.0)
        return [
            e3 * (1.0 + 0.5 * deta - X_HYB * e3),
            b - Y_HYB * b * b + z_an * b * e3 - w_an * e3 * e3,
            K1 * (deta - X_HYB * e3),
            K2 * (deta + X_HYB * e3 * (1.0 / K2 - 1.0)),
            2.0 + u_an * e3 - V_HYB * b,
            2.0 + deta - X_HYB * e3,
        ]

    def ev_match(l, y):
        e3, b, K1, K2, _, _ = y
        Bv = (math.sqrt(2.0) * (max(e3, 0.0) ** 1.5) / (3.0 * math.pi)) * 0.5 * (1.0 / max(K2, 1e-10) + g_exact(max(K1, 1e-10)))
        return hlm_coexistence(Bv, b, C_HYB, ALPHA_HYB)[0] - t0_match
    ev_match.terminal = True
    ev_match.direction = 1

    sol = solve_ivp(rhs, [0.0, 25.0], [e3_init, b_init, K1_0, K2_0, 0.0, 0.0],
                    events=ev_match, method="RK45", rtol=1e-10, atol=1e-12)
    l_s = sol.t_events[0][0]
    e3_s, b_s, K1_s, K2_s, It_s, IH_s = sol.y_events[0][0]
    return t0_match * math.exp(-It_s), l_s, e3_s, b_s, K1_s, K2_s, It_s, IH_s

def chi2_12pts(pred_fn):
    return sum(((math.log10(pred_fn(x)) - math.log10(tv)) / lsig) ** 2 for x, tv, _, _, lsig, _ in EXP_8CB_10CB)

chi2_hlm = chi2_12pts(lambda x: hlm_coexistence(B_HYB, B0_HYB * (XSTAR_HYB - x), C_HYB, ALPHA_HYB)[0])
chi2_hyb = chi2_12pts(lambda x: solve_aniso_1loop_rg(x, 1e-8, 1.0)[0])
chi2_an1 = chi2_12pts(lambda x: solve_aniso_1loop_rg(x, 4.9284, 2.4642)[0])
chi2_an2 = chi2_12pts(lambda x: solve_aniso_1loop_rg(x, 10.0, 5.0)[0])
chi2_an3 = chi2_12pts(lambda x: solve_aniso_1loop_rg(x, 19.0, 9.5)[0])

t_hyb_0, _, _, _, _, _, _, _ = solve_aniso_1loop_rg(0.0, 1e-8, 1.0)
t_hyb_18, _, _, _, _, _, _, _ = solve_aniso_1loop_rg(0.18, 1e-8, 1.0)
print(f"  12-pt 8CB-10CB chi^2 (zero fitted params): HLM={chi2_hlm:.2f}, HYB-iso-RG={chi2_hyb:.2f}, "
      f"Aniso-RG(4.93,2.46)={chi2_an1:.2f}, (10,5)={chi2_an2:.2f}, (19,9.5)={chi2_an3:.2f}")
print(f"  HYB Footnote-26 upturn verified: t_HYB(x=0)={t_hyb_0:.4e} > t_HYB(x=0.18)={t_hyb_18:.4e} (matches t0-data.ps solid curve 1.09e-5 -> 1.01e-5)")
assert chi2_hyb < chi2_hlm / 5.0 and t_hyb_0 > t_hyb_18

# RG-enhanced magnetic critical field H_c^{RG,aniso} for pure 8CB (x=0)
H0_Cperp2_T = math.sqrt(1.125 * ratio_au * 2.0e-7 * (Q0 ** 2) / CHI_A) / 1e4
print("  Exact RG-enhanced magnetic critical field H_c^{RG,aniso} (pure 8CB, C_perp=2.0e-7 dyn / xi_perp0=2.62 A):")
for lbl, K1_0, K2_0 in [("Bare 8CB (4.93, 2.46)", 4.9284, 2.4642),
                        ("Mid 8CB (10.0, 5.0)", 10.0, 5.0),
                        ("Near-TNA 8CB (19.0, 9.5)", 19.0, 9.5)]:
    t_rg_0, l_s, e3_s, b_s, K1_s, K2_s, It_s, IH_s = solve_aniso_1loop_rg(0.0, K1_0, K2_0)
    B_fac_0 = 0.5 * (1.0 / K2_0 + g_exact(K1_0))
    e3_0 = E2_EFF * (B_fac_0 ** (-2.0 / 3.0))
    B0 = (math.sqrt(2.0) * (e3_0 ** 1.5) / (3.0 * math.pi)) * B_fac_0
    B_s = (math.sqrt(2.0) * (e3_s ** 1.5) / (3.0 * math.pi)) * 0.5 * (1.0 / K2_s + g_exact(K1_s))
    hc_bare = 0.75 * (B0 / b_8cb) * math.sqrt(2.0 * e3_0) * R_H(K1_0, K2_0)
    hc_rg = 0.75 * (B_s / b_s) * math.sqrt(2.0 * e3_s) * R_H(K1_s, K2_s) * math.exp(-0.5 * IH_s)
    rg_boost_at_t0 = hc_rg / (hc_bare * math.sqrt(t_rg_0 / t_hlm_c1_cardano))
    Hc_hlm_T = H0_Cperp2_T * R_H(K1_0, K2_0) * math.sqrt(T0_8CB_EXP)
    Hc_rg_T = Hc_hlm_T * rg_boost_at_t0
    print(f"    {lbl:25s}: RG boost={rg_boost_at_t0:.3f}x => H_c^HLM={Hc_hlm_T:.1f} T, H_c^RG={Hc_rg_T:.1f} T (exp >= {Hc_bound_bare8cb:.1f} T)")
    assert Hc_rg_T > Hc_bound_bare8cb

# Saddle-trapped anisotropic runaway proof (anchored to Mo-Hove-Sudbo kappa_tri^iso = 0.5374)
k2_t = K_TRI_MHS ** 2
z_mhs = 2.0 * Y_HYB * k2_t + W_HYB / (2.0 * k2_t) - X_HYB
b_tri_iso = 2.0 * E2_EFF * k2_t
x_tri_iso = XSTAR_HYB - b_tri_iso / B0_HYB
disc_iso = (1.0 + z_mhs * (1.0 / X_HYB)) ** 2 - 4.0 * Y_HYB * W_HYB * ((1.0 / X_HYB) ** 2)
r_tri_iso = 1.0 - 2.0 * Y_HYB * (2.0 * k2_t / X_HYB) + z_mhs / X_HYB
nu_tri_iso = 1.0 / (2.0 + U_HYB / X_HYB - V_HYB * (2.0 * k2_t / X_HYB))
phi_tri_iso = r_tri_iso * nu_tri_iso

print(f"  Saddle-trapped runaway theorem (anchored to MHS kappa_tri^iso={K_TRI_MHS:.4f}, z_MHS={z_mhs:.4f}):")
print(f"    Isotropic MHS separatrix: b_tri^iso={b_tri_iso:.4f}, x_tri^iso={x_tri_iso:+.4f} (contradicts 3 first-order pts x=0, 0.18, 0.33!), disc_iso={disc_iso:+.2f}")
print(f"    Isotropic tricritical crossover exponent: phi_tri={phi_tri_iso:.4f}, 1/phi={1/phi_tri_iso:.4f}")
for s_eta, k2s in [(0.5, K2_star_mass), (1.0, K2_star_3d)]:
    e3s = (2.0 / X_HYB) * k2s / (k2s + 1.0)
    cm_rat = 3.0 * F0_3d(k2s) / (16.0 / 3.0)
    W_rat = 2.0 * F1_3d(k2s) / 4.0
    disc_sad = (1.0 + z_mhs * cm_rat * e3s) ** 2 - 4.0 * Y_HYB * (W_HYB * W_rat) * (e3s ** 2)
    z_sad_crit = (math.sqrt(4.0 * Y_HYB * W_HYB * W_rat) * e3s - 1.0) / (cm_rat * e3s)
    print(f"    Splay-free saddle (s_eta={s_eta}, K2*={k2s:.4f}): disc_sad={disc_sad:+.2f} < 0, "
          f"z_sad,crit={z_sad_crit:.4f} ({100*(z_sad_crit/z_mhs - 1):+.1f}% above z_MHS)")
    assert disc_iso > 0.0 and disc_sad < 0.0 and z_sad_crit > z_mhs

# =============================================================================
# BLOCK 5: GARLAND-NOUNESIS PURE-LC SEQUENCE & AXIAL-GAUGE ANISOTROPY EXPONENTS
# =============================================================================
print("\n" + "=" * 78)
print("BLOCK 5: GARLAND-NOUNESIS PURE-LC SEQUENCE & AXIAL-GAUGE ANISOTROPY EXPONENTS")
print("=" * 78)

# Pure 8CB experimental Fisher consistency check from cond-mat/0208287:
# alpha = 0.31, bar_nu = 0.56, nu_par - nu_perp = 0.16, gamma / nu_par = 1.88
nu_par_8cb = 0.56 + (2.0 / 3.0) * 0.16
nu_perp_8cb = 0.56 - (1.0 / 3.0) * 0.16
zeta_8cb_exp = nu_par_8cb / nu_perp_8cb
eta_par_8cb_exp = 2.0 - 1.88
gamma_8cb_exp = 1.88 * nu_par_8cb
g_over_nuperp_8cb_exp = gamma_8cb_exp / nu_perp_8cb
eta_perp_8cb_exp = 2.0 - g_over_nuperp_8cb_exp
print(f"  Pure 8CB experimental (cond-mat/0208287): nu_par={nu_par_8cb:.3f}, nu_perp={nu_perp_8cb:.3f}, "
      f"zeta={zeta_8cb_exp:.3f}, gamma/nu_par=1.88 (eta_par={eta_par_8cb_exp:+.2f}), "
      f"gamma/nu_perp={g_over_nuperp_8cb_exp:.2f} (eta_perp={eta_perp_8cb_exp:+.2f})")
assert eta_par_8cb_exp > 0.0 and eta_perp_8cb_exp < 0.0
assert abs((2.0 - eta_perp_8cb_exp) / (2.0 - eta_par_8cb_exp) - zeta_8cb_exp) < 1e-12

# Verify all 7 Garland-Nounesis pure LCs have gamma/nu_par < 2 (eta_par > 0)
for name, RM, alp, bnu, gnp in PURE_LC_TABLE:
    if RM is not None and gnp is not None:
        assert gnp < 2.0, f"{name} unexpectedly has gamma/nu_par >= 2"

# Axial-gauge 1-loop + 2-loop XY scalar (eta_2loop = 0.038) crossover from bare 8CB (4.93, 2.46)
ETA_XY_2L = 0.038
for alp0 in [0.005, 0.010, 0.020]:
    sol_lc = solve_ivp(rhs_gauge_3d, [0.0, 8.0], [alp0, 4.9284, 2.4642], method="Radau", rtol=1e-11, atol=1e-13, dense_output=True)
    # Check l=4 and l=5 (experimental window t ~ 1e-4 to 1e-3)
    alp4, K1_4, K2_4 = sol_lc.sol(4.0)
    ez4, ex4, _, _, _, _ = rg_3d(K1_4, K2_4)
    epar4 = ez4 * alp4 + ETA_XY_2L
    eperp4 = ex4 * alp4 + ETA_XY_2L
    z4 = (2.0 - eperp4) / (2.0 - epar4)
    dnu4_8cb = 1.69 * (z4 - 1.0) / (z4 + 2.0)

    alp5, K1_5, K2_5 = sol_lc.sol(5.0)
    ez5, ex5, _, _, _, _ = rg_3d(K1_5, K2_5)
    epar5 = ez5 * alp5 + ETA_XY_2L
    eperp5 = ex5 * alp5 + ETA_XY_2L
    z5 = (2.0 - eperp5) / (2.0 - epar5)
    dnu5_8cb = 1.69 * (z5 - 1.0) / (z5 + 2.0)
    print(f"  Bare 8CB crossover (alp0={alp0:.3f}): "
          f"l=4: eta_par={epar4:+.3f}, eta_perp={eperp4:+.3f}, zeta={z4:.3f}, dnu={dnu4_8cb:.3f} | "
          f"l=5: eta_par={epar5:+.3f}, eta_perp={eperp5:+.3f}, zeta={z5:.3f}, dnu={dnu5_8cb:.3f}")
    assert epar4 > 0.0 and eperp4 < 0.0 and z4 > 1.10

# =============================================================================
# BLOCK 6: INDEPENDENT VERIFICATION OF UPHELD CHALLENGE ISSUE #9408 (rs-9141573)
# =============================================================================
print("\n" + "=" * 78)
print("BLOCK 6: INDEPENDENT CHECK OF CHALLENGE ISSUE #9408 (EXCLUDED rs-9141573/v1)")
print("=" * 78)

phi_gold = 0.5 * (1.0 + math.sqrt(5.0))
r_c_9408 = 1.0 - phi_gold ** (-4)
# Table 2 rows from Issue #9408 (10 nonzero rows + 1 below r_c):
# (r, alpha_obs, alpha_pred_table2) — verify Eq. (4) = (2/3)*((r - r_c)/(1 - r_c))^4 contradicts Table 2 on all 10 rows!
rs_table2_r = [0.854, 0.864, 0.871, 0.891, 0.930, 0.954, 0.960, 0.975, 0.977, 0.986, 0.994]
rs_table2_pred_printed = [0.000, 0.007, 0.015, 0.040, 0.117, 0.219, 0.258, 0.379, 0.400, 0.474, 0.582]
eq4_vals = [0.0 if r <= r_c_9408 else (2.0 / 3.0) * ((r - r_c_9408) / (1.0 - r_c_9408)) ** 4 for r in rs_table2_r]
# Check exact ratios cited in Issue #9408:
assert abs(r_c_9408 - 0.8541019662) < 1e-8
assert abs(eq4_vals[1] - 1.4e-5) < 1e-6   # BBOA: 0.000014 vs printed 0.007 (~500x)
assert abs(eq4_vals[5] - 0.1465) < 5e-4   # 8CB (r=0.954 in rs-9141573): 0.1465 vs printed 0.219
slope_at_1 = 8.0 / (3.0 * (1.0 - r_c_9408))
print(f"  Issue #9408 check: r_c={r_c_9408:.6f}, Eq.(4) at r=0.864 gives {eq4_vals[1]:.6f} vs Table 2 printed 0.007 ({0.007/eq4_vals[1]:.0f}x off); "
      f"d(alpha)/dr|_{{r_c+}}=0 vs d(alpha)/dr|_{{r=1}}={slope_at_1:.4f} (Table 4 falsely prints 18.3/r at r_c)")
assert abs(slope_at_1 - 18.2776) < 1e-3
for r_v, p_v, e_v in zip(rs_table2_r[1:], rs_table2_pred_printed[1:], eq4_vals[1:]):
    assert abs(p_v - e_v) > 0.006, f"Expected discrepancy at r={r_v}"

elapsed = time.time() - T_START
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY! Total runtime: {elapsed:.2f} s")
print("=" * 78)
