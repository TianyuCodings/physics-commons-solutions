#!/usr/bin/env python3
"""
Standalone verification script for PC-000527:
"Critical behavior of the nematic-smectic-A transition"

Dependencies: Python 3 standard library, numpy, scipy ONLY.
Zero network calls, zero external file dependencies (safe to run from /tmp).
Reproduces and asserts every theorem, analytical identity, published dataset
benchmark, sensitivity table, and numerical value reported in SOLUTION.md.
"""
import math
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, minimize_scalar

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
#    5 Yethiraj & Bechhoefer 2000 / Yethiraj, Mukhopadhyay & Bechhoefer, PRE 65,
#    021702, 2002 Table I). Format: (x, t0, t_lo, t_hi, sig_log10, src)
EXP_8CB_10CB = [
    (0.6270, 1.6448e-3, 1.5512e-3, 1.7439e-3, 0.0254, "Marynissen85"),
    (0.5670, 1.1352e-3, 1.0707e-3, 1.2037e-3, 0.0254, "Marynissen85"),
    (0.4985, 4.6719e-4, 4.4062e-4, 4.9054e-4, 0.0233, "Marynissen85"),
    (0.4345, 1.1352e-4, 1.0297e-4, 1.2394e-4, 0.0403, "Marynissen85"),
    (0.4005, 4.1964e-5, 3.6251e-5, 4.7639e-5, 0.0593, "Marynissen85"),
    (0.3582, 2.0386e-5, 1.5362e-5, 2.5514e-5, 0.1102, "Marynissen85"),
    (0.3431, 1.7783e-5, 8.8951e-6, 2.6790e-5, 0.2394, "Marynissen85"),
    (0.0001, 1.2155e-5, 1.1133e-5, 1.3141e-5, 0.0360, "YB00_PRE02"),
    (0.1802, 1.2394e-5, 1.0918e-5, 1.3934e-5, 0.0530, "YB00_PRE02"),
    (0.3299, 2.8964e-5, 2.2918e-5, 3.4864e-5, 0.0911, "YB00_PRE02"),
    (0.4098, 3.8063e-5, 3.4190e-5, 4.1964e-5, 0.0445, "YB00_PRE02"),
    (0.4398, 1.3532e-4, 1.2394e-4, 1.4630e-4, 0.0360, "YB00_PRE02"),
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

# Direct unexpanded transcendental coexistence verification of H_c and small-H slope m(K1, K2)
# Cancellation-free identity: 2*[(a+h^2)^(3/2)-h^3] - 3*a*sqrt(a+h^2) = a^2*(a-3*h^2)/(sqrt(a+h^2)*(2*h^2-a)+2*h^3)
def _term_2f_pfp(a, h):
    h2 = h * h
    if a < h2:
        return (a * a * (a - 3.0 * h2)) / (math.sqrt(a + h2) * (2.0 * h2 - a) + 2.0 * h2 * h)
    return 2.0 * ((a + h2) ** 1.5 - h2 * h) - 3.0 * a * math.sqrt(a + h2)

for lbl_t, K1_t, K2_t in [("Bare 8CB (4.93, 2.46)", 4.9284, 2.4642), ("Near-TNA (19.0, 9.5)", 19.0, 9.5)]:
    B_t = 1.0 / K2_t + g_exact(K1_t)
    hc_t = 1.5 * B_t * R_H(K1_t, K2_t)
    t0_t = 2.0 * B_t * B_t
    def _coex_t(psi, h):
        m2 = psi * psi
        tL, _ = quad(lambda mu: _term_2f_pfp(m2 * mu * mu, h) / (mu * mu + K1_t * (1.0 - mu * mu)) ** 1.5,
                     0.0, 1.0, epsabs=1e-14, epsrel=1e-12)
        return -0.5 * m2 * m2 - (1.0 / K2_t) * _term_2f_pfp(m2, h) - tL
    def _ddf_t(psi, h):
        m2, h2 = psi * psi, h * h
        dL, _ = quad(lambda mu: 3.0 * psi * mu * mu * math.sqrt(m2 * mu * mu + h2) / (mu * mu + K1_t * (1.0 - mu * mu)) ** 1.5,
                     0.0, 1.0, epsabs=1e-14, epsrel=1e-12)
        return -(1.0 / K2_t) * 3.0 * psi * math.sqrt(m2 + h2) - dL
    h_sm = 1e-4 * hc_t
    psi_sm = brentq(lambda p: _coex_t(p, h_sm), 0.1 * B_t, 4.0 * B_t, xtol=1e-13)
    t_NA_sm = -(psi_sm ** 2) - _ddf_t(psi_sm, h_sm) / psi_sm
    t_spin_sm = 3.0 * h_sm * (1.0 / K2_t + I2_exact(K1_t))
    m_num = (1.0 - (t_NA_sm - t_spin_sm) / t0_t) / (h_sm / hc_t)
    dTNA_lin = (t_NA_sm - t0_t) / (t0_t * (h_sm / hc_t))
    psi_below = brentq(lambda p: _coex_t(p, 0.999 * hc_t), 1e-5 * B_t, B_t, xtol=1e-13)
    max_above = max(_coex_t(p, 1.0001 * hc_t) for p in np.logspace(-5, 1, 60) * B_t)
    assert abs(m_num - m_slope(K1_t, K2_t)) / m_slope(K1_t, K2_t) < 1e-3
    assert abs(dTNA_lin) < 1e-3 and psi_below > 0.0 and max_above < 0.0
print("  Unexpanded transcendental coexistence f(psi,H)=f'(psi,H)=0: exact H_c, zero O(|H|) T_NA shift, and slope m verified to <1e-3.")

# =============================================================================
# BLOCK 2: SCALE-INVARIANT MAGNETIC CRITICAL FIELD H_c(xi_perp0, t0) (THEOREM 2)
# =============================================================================
print("\n" + "=" * 78)
print("BLOCK 2: SCALE-INVARIANT MAGNETIC CRITICAL FIELD H_c(xi_perp0, t0)")
print("=" * 78)

ALPHA_HYB = 3.35
B0_HYB = 0.395
U0_HYB = 2.0 * B0_HYB  # 0.790 in f = (1/2)alpha*t*psi^2 - (1/3)w*psi^3 + (1/4)u*psi^4 + (1/6)c*psi^6
XSTAR_HYB = 0.42
E2_EFF = 0.0421
C_HYB = 1.0
B_HYB = math.sqrt(2.0) * (E2_EFF ** 1.5) / (3.0 * math.pi)
W_HYB_CUB = 3.0 * B_HYB

R_GAS = 8.3144626e7  # erg / (mol K)
T_NA = 307.0         # K
V_M = 292.6          # cm^3 / mol (M_w = 291.44 g/mol, rho = 0.996 g/cm^3)
E_VOL = R_GAS * T_NA / V_M  # erg / cm^3

Q0_LITSTER = 1.98e7  # cm^-1 (Litster et al., J. Phys. Colloq. 40, C3-339, 1979)
Q0_9905045 = 2.00e7  # cm^-1 (Mukhopadhyay et al., cond-mat/9905045)
CHI_A = 1.0e-7       # cgs dimensionless

# 2A. Explicit Psi-rescaling invariance audit under Psi -> lam * Psi
psi_star = (W_HYB_CUB / (2.0 * C_HYB)) ** (1.0 / 3.0)
dS_star_over_R = 0.5 * ALPHA_HYB * (psi_star ** 2)
beta_anisimov = (3.0 / 8.0) * (ALPHA_HYB * U0_HYB / C_HYB)
t0_at_LTP = (0.5 * W_HYB_CUB * psi_star) / ALPHA_HYB

# Exact Psi-invariant thermodynamic identity:
#   alpha^2 / u = (3/2) * (Delta S*/R)^2 / (beta * x* * t0(x*)) * (R T_NA / V_m)
alpha_phys = ALPHA_HYB * E_VOL
u_phys_8cb = (U0_HYB * XSTAR_HYB) * E_VOL
alpha2_over_u_direct = (alpha_phys ** 2) / u_phys_8cb
alpha2_over_u_obs = 1.5 * (dS_star_over_R ** 2) / (beta_anisimov * XSTAR_HYB * t0_at_LTP) * E_VOL
assert abs(alpha2_over_u_direct - alpha2_over_u_obs) / alpha2_over_u_direct < 1e-13

# Test arbitrary rescaling Psi -> lam * Psi (lam = 7.3)
lam_test = 7.3
a_sc = alpha_phys * (lam_test ** 2)
u_sc = u_phys_8cb * (lam_test ** 4)
w_sc = (W_HYB_CUB * E_VOL) * (lam_test ** 3)
c_sc = (C_HYB * E_VOL) * (lam_test ** 6)
xi_test_cm = 2.02e-8
Cperp_orig = alpha_phys * (xi_test_cm ** 2)
Cperp_sc = Cperp_orig * (lam_test ** 2)

# Verify alpha/u is NOT invariant (scales as lam^-2), while alpha^2/u, xi_perp0, and (alpha/u)*C_perp ARE invariant
assert abs((a_sc / u_sc) / (alpha_phys / u_phys_8cb) - lam_test ** (-2)) < 1e-14
assert abs((a_sc ** 2 / u_sc) / alpha2_over_u_direct - 1.0) < 1e-14
assert abs(math.sqrt(Cperp_sc / a_sc) / xi_test_cm - 1.0) < 1e-14
assert abs(((a_sc / u_sc) * Cperp_sc) / (alpha2_over_u_direct * xi_test_cm ** 2) - 1.0) < 1e-14

print(f"  Anisimov/YB/HYB thermodynamic observables:")
print(f"    Delta S*/R = {dS_star_over_R:.5f} (published 0.0261), beta = {beta_anisimov:.4f} (published 0.993), t0(x*) = {t0_at_LTP:.4e}")
print(f"  Psi-rescaling audit (lam = {lam_test}):")
print(f"    alpha/u (c=1 norm) = {alpha_phys/u_phys_8cb:.4f} -> rescales by lam^-2 = {lam_test**(-2):.5f} (NOT invariant!)")
print(f"    alpha^2/u = {alpha2_over_u_direct:.4e} erg/cm^3 = {alpha2_over_u_direct/E_VOL:.4f}*(R*T_NA/V_m) (STRICTLY Psi-invariant!)")
print(f"    Exact observable identity (3/2)*(dS*/R)^2/(beta*x**t0(x*))*(RT/Vm) verified to < 1e-13.")

# 2B. Verify measured experimental bare transverse correlation length xi_perp0 of pure 8CB
# (a) Yethiraj, Mukhopadhyay & Bechhoefer (PRE 65, 021702, 2002, Sec. III.B.5) citing Davidov et al. (PRB 19, 1657, 1979):
#     at T_NA - T* = 3.7 mK (t0 = 1.2052e-5): xi_perp(T_NA) = 0.065 um = 650 A, xi_par(T_NA) = 0.89 um = 8900 A
t0_pre02_exact = 3.7e-3 / 307.0
xi_par0_davidov = 8900.0 * (t0_pre02_exact ** 0.67)
xi_perp0_davidov = 650.0 * (t0_pre02_exact ** 0.51)
# (b) Ocko, Birgeneau & Litster (Z. Phys. B 62, 487, 1986) as plotted in Iannacchione et al. (cond-mat/0208287, Fig. 7)
#     with xi_par0 = 4.494 A and published pure-8CB ratio xi_par0 / xi_perp0 = 2.22 (Sec. IV.B):
xi_par0_ocko = 4.494
xi_perp0_ocko = xi_par0_ocko / 2.22
# (c) Fukuto et al. (PRE 77, 031607, 2008, Sec. III.C): xi_par0 = 3.8 A (nu_par = 0.70), ratio 2.22:
xi_perp0_fukuto = 3.80 / 2.22
# (d) Litster et al. (J. Phys. Colloq. 40, C3-339, 1979, pp. C3-343-344): xi_par(1e-4) = 1600 A, xi_par/xi_perp = 9, nu_perp = 0.51:
xi_perp0_litster = (1600.0 / 9.0) * (1e-4 ** 0.51)

print(f"\n  Directly measured / cited pure-8CB bare transverse correlation lengths xi_perp0:")
print(f"    Ocko 1986 / Iannacchione 2003 (cond-mat/0208287 Fig. 7, ratio 2.22): xi_par0={xi_par0_ocko:.2f} A, xi_perp0={xi_perp0_ocko:.2f} A")
print(f"    Davidov 1979 / Yethiraj 2002  (PRE 65, 021702 Sec. III.B.5)        : xi_par0={xi_par0_davidov:.2f} A, xi_perp0={xi_perp0_davidov:.2f} A (ratio {xi_par0_davidov/xi_perp0_davidov:.2f})")
print(f"    Fukuto et al. 2008 (PRE 77, 031607, xi_par0=3.8 A, ratio 2.22)     : xi_perp0={xi_perp0_fukuto:.2f} A")
print(f"    Litster et al. 1979 (J. Phys. Colloq. 40, C3-339, t=1e-4)          : xi_perp0={xi_perp0_litster:.2f} A")
assert abs(xi_perp0_ocko - 2.024) < 0.01 and abs(xi_perp0_davidov - 2.015) < 0.01

# 2C. Experimental lower bound (cond-mat/9907059 Eq. 6 typo 0.9 vs 0.1 fixed in PRE 65, 021702 Eq. 20)
Hc_bound_yb = 2.17 * 1.5 / 0.1
Hc_bound_bare8cb = m_slope(4.9284, 2.4642) * 1.5 / 0.1
Hc_bound_nearTNA = m_slope(19.0, 9.5) * 1.5 / 0.1
print(f"\n  Experimental lower bound (H_max=1.5 T, 10% tolerance on t0):")
print(f"    YB (m=2.17, PRE 65, 021702 Eq. 20): >= {Hc_bound_yb:.2f} T (9907059 Eq. 6 had 0.9 denominator typo)")
print(f"    Exact finite-K1 (m=2.262..2.271)  : >= {Hc_bound_nearTNA:.2f}..{Hc_bound_bare8cb:.2f} T")

# 2D. Scale-invariant bare anisotropic H_c^{HLM,aniso}(xi_perp0, t0) across measured xi_perp0 & t0
#     (Plus explicit diagnostic for the previous mismatched 2.62 A value at t0 = 1.2155e-5 -> 32.5 T < 33.9 T)
def H0_scale_T(xi_A, q0_cgs=Q0_9905045):
    return math.sqrt(1.125 * alpha2_over_u_direct * ((xi_A * 1e-8) ** 2) * (q0_cgs ** 2) / CHI_A) / 1e4

T0_PURE8CB_LO  = 0.81e-5   # PRE 65, 021702 Table I lower systematic edge (1.21 - 0.4)e-5
T0_PURE8CB_PRE = 1.21e-5   # PRE 65, 021702 Table I central value
T0_PURE8CB_PS  = 1.2155e-5 # cond-mat/0005490 t0-data.ps pure-8CB value
T0_PURE8CB_99  = 1.60e-5   # cond-mat/9907059 Fig. 1 / PRE 65, 021702 upper systematic edge

print("\n  Scale-invariant H_c^{HLM,aniso} (T) vs measured xi_perp0 and pure-8CB t0 [q0 = 0.200 A^-1; (q0=0.198 A^-1 is -1.0%)]:")
print(f"    {'xi_perp0 (source)':40s} {'H0(T)':>6s} | {'t0=0.81e-5':>11s} {'t0=1.2155e-5':>13s} {'t0=1.60e-5':>11s}")
for lbl, xi_A in [
    ("1.62 A (Litster 1979)", 1.62),
    ("1.71 A (Fukuto 2008 / ratio 2.22)", 1.71),
    ("2.02 A (Ocko 1986 / Davidov 1979)", 2.02),
    ("2.62 A [prev. mismatched norm, diag.]", math.sqrt(2.0e-7 / alpha_phys) * 1e8),
]:
    h0 = H0_scale_T(xi_A, Q0_9905045)
    vals = []
    for t0v in [T0_PURE8CB_LO, T0_PURE8CB_PS, T0_PURE8CB_99]:
        hb = h0 * R_H(4.9284, 2.4642) * math.sqrt(t0v)
        hn = h0 * R_H(19.0, 9.5) * math.sqrt(t0v)
        vals.append(f"{hb:4.1f}-{hn:4.1f}")
    print(f"    {lbl:40s} {h0:6.0f} | {vals[0]:>11s} {vals[1]:>13s} {vals[2]:>11s}")

# Explicit assertions matching Reviewer Point 1
xi_prev_mismatched = math.sqrt(2.0e-7 / alpha_phys) * 1e8
hc_prev_at_12155_bare = H0_scale_T(xi_prev_mismatched, Q0_9905045) * R_H(4.9284, 2.4642) * math.sqrt(T0_PURE8CB_PS)
hc_meas_202_at_12155_bare = H0_scale_T(2.02, Q0_9905045) * R_H(4.9284, 2.4642) * math.sqrt(T0_PURE8CB_PS)
hc_meas_202_at_12155_q198 = H0_scale_T(2.02, Q0_LITSTER) * R_H(4.9284, 2.4642) * math.sqrt(T0_PURE8CB_PS)
hc_meas_162_at_12155_q198 = H0_scale_T(1.62, Q0_LITSTER) * R_H(4.9284, 2.4642) * math.sqrt(T0_PURE8CB_PS)
assert abs(hc_prev_at_12155_bare - 32.5) < 0.15, f"Expected ~32.5 T, got {hc_prev_at_12155_bare}"
assert hc_prev_at_12155_bare < Hc_bound_nearTNA
assert hc_meas_202_at_12155_bare < Hc_bound_nearTNA
print(f"  Key check: even at mismatched 2.62 A, t0=1.2155e-5 gives H_c^HLM,aniso = {hc_prev_at_12155_bare:.1f} T (< {Hc_bound_nearTNA:.1f} T bound).")
print(f"  Measured range (1.62-2.02 A) at t0=1.2155e-5: {hc_meas_162_at_12155_q198:.1f}-{H0_scale_T(2.02,Q0_LITSTER)*R_H(19,9.5)*math.sqrt(T0_PURE8CB_PS):.1f} T (q0=0.198 A^-1), {H0_scale_T(1.62,Q0_9905045)*R_H(4.9284,2.4642)*math.sqrt(T0_PURE8CB_PS):.1f}-{H0_scale_T(2.02,Q0_9905045)*R_H(19,9.5)*math.sqrt(T0_PURE8CB_PS):.1f} T (q0=0.200 A^-1) — BELOW bound!")
print(f"  At measured xi_perp0 = 2.02 A and t0 = 1.2155e-5: H_c^HLM,aniso = {hc_meas_202_at_12155_q198:.1f}-{H0_scale_T(2.02,Q0_LITSTER)*R_H(19,9.5)*math.sqrt(T0_PURE8CB_PS):.1f} T (q0=0.198 A^-1), {hc_meas_202_at_12155_bare:.1f}-{H0_scale_T(2.02,Q0_9905045)*R_H(19,9.5)*math.sqrt(T0_PURE8CB_PS):.1f} T (q0=0.200 A^-1) — BELOW bound!")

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

# 3A2. Independent 1-loop shell functional-determinant verification of beta_lambda (b^2, e^4, b*e^2)
def _shell_Veff_n1(x, b, e2, K1, K2):
    val, _ = quad(lambda m: 0.5 * (
        math.log(m*m + K2*(1.0 - m*m) + 2.0*e2*x)
        + math.log(1.0 + 3.0*b*x)
        + math.log((m*m + K1*(1.0 - m*m))*(1.0 + b*x) + 2.0*e2*x*(m*m + b*x))
    ), 0.0, 1.0, epsabs=1e-14, epsrel=1e-13)
    return val

def _d2V_dx2(b, e2, K1, K2):
    h = 1e-4
    f0, f1, f2, f3 = [_shell_Veff_n1(k*h, b, e2, K1, K2) for k in range(4)]
    return (2.0*f0 - 5.0*f1 + 4.0*f2 - f3) / (h*h)

K1_fd, K2_fd = 4.9284, 2.4642
db_b2 = _d2V_dx2(1.0, 0.0, K1_fd, K2_fd)
db_e4 = _d2V_dx2(0.0, 1.0, K1_fd, K2_fd)
db_be = _d2V_dx2(1.0, 1.0, K1_fd, K2_fd) - db_b2 - db_e4
ez_fd, ex_fd, _, _, cm_fd, W_fd = rg_3d(K1_fd, K2_fd)
assert abs(db_b2 + 5.0) < 1e-5
assert abs(db_e4 + W_fd) < 1e-5
assert abs((-0.5*ez_fd - 1.5*ex_fd + db_be) - cm_fd) < 1e-5
print(f"  1-loop shell functional-det check at (4.93, 2.46): b^2={db_b2:.6f} (-5), W={-db_e4:.6f} ({W_fd:.6f}), c_m={-0.5*ez_fd-1.5*ex_fd+db_be:.6f} ({cm_fd:.6f})")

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

def K2_star_3d_n(n):
    return brentq(lambda k: 6.0 * k * F0_3d(k) - n * (k - 1.0), 1.0 + 1e-9, 1e6)

def disc_3d_K1inf(n):
    k2 = K2_star_3d_n(n)
    a_s = (6.0 / n) * k2 / (k2 + 1.0)
    return (1.0 + 3.0 * F0_3d(k2) * a_s) ** 2 - 4.0 * (n + 4.0) * (2.0 * F1_3d(k2)) * (a_s ** 2)

nc_K1inf_3d = brentq(disc_3d_K1inf, 2.0, 200.0)
nc_iso_3d = 56.0 + math.sqrt(56.0 ** 2 + 320.0)

s_4d = brentq(lambda s: (s - 1.0) * (s + 1.0) ** 2 - 16.0 * s, 1.1, 20.0)
K2_star_4d = s_4d ** 2
zeta_star_4d = 2.0 * K2_star_4d / (K2_star_4d + 1.0)
y_invK1_4d = 2.0 / (K2_star_4d + 1.0)

def F1_4d(a):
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

K2_star_mass = brentq(lambda k: 3.0 * k * F0_3d(k) - (k - 1.0), 1.01, 50.0)
zeta_star_mass = 2.0 * K2_star_mass / (K2_star_mass + 1.0)
y_invK1_mass = 2.0 / (K2_star_mass + 1.0)

print(f"  d=3 Wilsonian saddle (K1=inf, n=1): K2*={K2_star_3d:.6f}, alpha*={alpha_star_3d:.6f}, "
      f"zeta*={zeta_star_3d:.6f}, y_(1/K1)={y_invK1_3d:.6f}, eigs={eigs_sad}")
print(f"  d=3 massive saddle   (s_eta=0.5)  : K2*={K2_star_mass:.6f}, zeta*={zeta_star_mass:.6f}, y_(1/K1)={y_invK1_mass:.6f}")
print(f"  d=4-eps saddle       (K1=inf, n=1): K2*={K2_star_4d:.6f}, zeta*(eps=1)={zeta_star_4d:.6f}, y_(1/K1)/eps={y_invK1_4d:.6f}")
print(f"  Critical n_c: d=3 {nc_K1inf_3d:.4f} (K1=inf) vs {nc_iso_3d:.4f} (iso); "
      f"d=4-eps {nc_K1inf_4d:.4f} (K1=inf) vs {nc_iso_4d:.4f} (iso, HLM 1974)")

dk = 1e-5
slope_deta_K2 = (rg_3d(1e-10, 1.0 + dk)[2] - rg_3d(1e-10, 1.0 - dk)[2]) / (2.0 * dk)
print(f"  Isotropic (0,1) IR-attraction check: d(Delta_eta)/dK2 = {slope_deta_K2:.6f} (exact -4/3 = {-4/3:.6f})")
assert abs(slope_deta_K2 + 4.0 / 3.0) < 1e-4

# 3D. Strict global Lyapunov monotonicity V = ln(K1/K2) & transient saddle trapping from bare 8CB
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
      f"stays > 3.6 past l=20, collapses to (K1={K1_end:.2e}, K2={K2_end:.4f}) only by l=40.")
assert K1_peak > 19.0 and K1_end < 1e-4 and abs(K2_end - 1.0) < 0.02

# =============================================================================
# BLOCK 4: 12-POINT 8CB-10CB FIT, RG H_c BOOST & ONE-LOOP SADDLE-RUNAWAY HEURISTIC
# =============================================================================
print("\n" + "=" * 78)
print("BLOCK 4: 8CB-10CB FIT (chi^2), RG H_c BOOST & SADDLE-RUNAWAY HEURISTIC")
print("=" * 78)

b_8cb = B0_HYB * XSTAR_HYB
kappa_iso_8cb = math.sqrt(b_8cb / (2.0 * E2_EFF))
t_hlm_c0_exact = (E2_EFF ** 2) / (((3.0 * math.pi) ** 2) * (kappa_iso_8cb ** 2) * ALPHA_HYB)
t_hlm_c0_cardano, _ = hlm_coexistence(B_HYB, b_8cb, 0.0, ALPHA_HYB)
t_hlm_c1_cardano, _ = hlm_coexistence(B_HYB, b_8cb, C_HYB, ALPHA_HYB)
assert abs(t_hlm_c0_exact - t_hlm_c0_cardano) / t_hlm_c0_exact < 1e-14
print(f"  HYB Eq. (3) erratum check: exact (3*pi)^2 gives t_HLM(c=0)={t_hlm_c0_exact:.4e} (matches Cardano to <1e-14; Eq.3 (6*pi)^2 is 4x too small)")
print(f"  Pure 8CB isotropic kappa_iso,eff = {kappa_iso_8cb:.4f} vs Mo-Hove-Sudbo (2002) kappa_tri^iso = (0.76+-0.04)/sqrt(2) = {0.76/math.sqrt(2):.4f} +- {0.04/math.sqrt(2):.4f}")

K_TRI_MHS = 0.76 / math.sqrt(2.0)
print("  Exact finite-splay bend charge enhancement & kappa_3(8CB):")
for lbl, K1, K2 in ANISO_CASES:
    B_over_iso = 0.5 * (1.0 / K2 + g_exact(K1))
    e3_rat = B_over_iso ** (-2.0 / 3.0)
    k3_8cb = kappa_iso_8cb * (B_over_iso ** (1.0 / 3.0))
    W_u = rg_3d(K1, K2)[5]
    S_amp = (W_u / 4.0) * (e3_rat ** 2)
    print(f"    {lbl:25s}: e3^2/e_eff^2={e3_rat:.3f}, kappa_3(8CB)={k3_8cb:.4f}, S_amp={S_amp:.3f}")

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

t_hlm_0, _ = hlm_coexistence(B_HYB, B0_HYB * XSTAR_HYB, C_HYB, ALPHA_HYB)
t_hlm_18, _ = hlm_coexistence(B_HYB, B0_HYB * (XSTAR_HYB - 0.18), C_HYB, ALPHA_HYB)
t_hyb_0, _, _, _, _, _, _, _ = solve_aniso_1loop_rg(0.0, 1e-8, 1.0)
t_hyb_18, _, _, _, _, _, _, _ = solve_aniso_1loop_rg(0.18, 1e-8, 1.0)
t_an1_0, _, _, _, _, _, _, _ = solve_aniso_1loop_rg(0.0, 4.9284, 2.4642)
t_an1_18, _, _, _, _, _, _, _ = solve_aniso_1loop_rg(0.18, 4.9284, 2.4642)
t_an2_0, _, _, _, _, _, _, _ = solve_aniso_1loop_rg(0.0, 10.0, 5.0)
t_an2_18, _, _, _, _, _, _, _ = solve_aniso_1loop_rg(0.18, 10.0, 5.0)
t_an3_0, _, _, _, _, _, _, _ = solve_aniso_1loop_rg(0.0, 19.0, 9.5)
t_an3_18, _, _, _, _, _, _, _ = solve_aniso_1loop_rg(0.18, 19.0, 9.5)

def _chi2_two_smallx(t0, t18):
    return ((math.log10(t0) - math.log10(1.2155e-5)) / 0.0360) ** 2 + ((math.log10(t18) - math.log10(1.2394e-5)) / 0.0530) ** 2

c2_iso_sm = _chi2_two_smallx(t_hyb_0, t_hyb_18)
dchi2_an1_sm = _chi2_two_smallx(t_an1_0, t_an1_18) - c2_iso_sm
dchi2_an3_sm = _chi2_two_smallx(t_an3_0, t_an3_18) - c2_iso_sm

print(f"\n  12-pt 8CB-10CB chi^2 (no re-fitted params, t_match=0.01):")
print(f"    Bare HLM                  : chi^2 = {chi2_hlm:.2f}  (t0(0)={t_hlm_0:.3e}, t0(0.18)={t_hlm_18:.3e})")
print(f"    HYB Isotropic 1-loop RG   : chi^2 = {chi2_hyb:.2f}  (best fit; t0(0)={t_hyb_0:.3e} > t0(0.18)={t_hyb_18:.3e})")
print(f"    Anisotropic RG (4.93,2.46): chi^2 = {chi2_an1:.2f}  (WORSE than isotropic; t0(0)={t_an1_0:.3e}, t0(0.18)={t_an1_18:.3e})")
print(f"    Anisotropic RG (10.0,5.0) : chi^2 = {chi2_an2:.2f}  (WORSE than isotropic; t0(0)={t_an2_0:.3e}, t0(0.18)={t_an2_18:.3e})")
print(f"    Anisotropic RG (19.0,9.5) : chi^2 = {chi2_an3:.2f}  (WORSE than isotropic; t0(0)={t_an3_0:.3e}, t0(0.18)={t_an3_18:.3e})")
print(f"    Two-point (x=0, 0.18) chi^2 penalty vs isotropic RG: +{dchi2_an1_sm:.1f} (bare 8CB) to +{dchi2_an3_sm:.1f} (near-TNA)")
assert chi2_hyb < chi2_an1 < chi2_an2 < chi2_an3 < chi2_hlm
assert t_hyb_0 > t_hyb_18

# Verify that re-optimizing the single matching scale t_match does NOT eliminate the anisotropic chi^2 gap
opt_tm_rows = []
for lbl, K1_o, K2_o in [("HYB Isotropic (1e-8,1)", 1e-8, 1.0),
                        ("Anisotropic (4.93,2.46)", 4.9284, 2.4642),
                        ("Anisotropic (10.0,5.0)", 10.0, 5.0),
                        ("Anisotropic (19.0,9.5)", 19.0, 9.5)]:
    res_o = minimize_scalar(lambda lt: chi2_12pts(lambda x: solve_aniso_1loop_rg(x, K1_o, K2_o, 10.0 ** lt)[0]),
                            bounds=(-3.0, -1.0), method="bounded", options={"xatol": 1e-3})
    opt_tm_rows.append((lbl, 10.0 ** res_o.x, res_o.fun))
print("  12-pt chi^2 with independently optimized matching scale t_match in [1e-3, 1e-1]:")
for lbl, tm_o, c2_o in opt_tm_rows:
    print(f"    {lbl:25s}: opt t_match = {tm_o:.5f}, chi^2_min = {c2_o:.2f}")
assert opt_tm_rows[0][2] < opt_tm_rows[1][2] < opt_tm_rows[2][2] < opt_tm_rows[3][2]
assert abs(opt_tm_rows[0][2] - 65.32) < 0.05 and abs(opt_tm_rows[1][2] - 99.97) < 0.05
assert abs(opt_tm_rows[2][2] - 109.16) < 0.05 and abs(opt_tm_rows[3][2] - 124.50) < 0.05

# Scale-invariant RG boost F_RG = (h_c^RG / sqrt(t0^RG)) / (h_c^HLM / sqrt(t0^HLM)) & resulting H_c^{RG,aniso}
def compute_F_rg(K1_0, K2_0, t_match=T0_MATCH):
    t_rg_0, l_s, e3_s, b_s, K1_s, K2_s, It_s, IH_s = solve_aniso_1loop_rg(0.0, K1_0, K2_0, t0_match=t_match)
    B_fac_0 = 0.5 * (1.0 / K2_0 + g_exact(K1_0))
    e3_0 = E2_EFF * (B_fac_0 ** (-2.0 / 3.0))
    B0 = (math.sqrt(2.0) * (e3_0 ** 1.5) / (3.0 * math.pi)) * B_fac_0
    B_s = (math.sqrt(2.0) * (e3_s ** 1.5) / (3.0 * math.pi)) * 0.5 * (1.0 / K2_s + g_exact(K1_s))
    hc_bare = 0.75 * (B0 / b_8cb) * math.sqrt(2.0 * e3_0) * R_H(K1_0, K2_0)
    hc_at_ls = 0.75 * (B_s / b_s) * math.sqrt(2.0 * e3_s) * R_H(K1_s, K2_s)
    hc_rg = hc_at_ls * math.exp(-0.5 * IH_s)
    return hc_rg / (hc_bare * math.sqrt(t_rg_0 / t_hlm_c1_cardano)), l_s, hc_at_ls

rg_boosts = {}
print("\n  Scale-invariant 1-loop RG critical-field boost F_RG (at fixed t0, t_match=0.01):")
for lbl, K1_0, K2_0 in [("Bare 8CB (4.93, 2.46)", 4.9284, 2.4642),
                        ("Mid 8CB (10.0, 5.0)", 10.0, 5.0),
                        ("Near-TNA 8CB (19.0, 9.5)", 19.0, 9.5)]:
    F_rg, l_s, hc_ls = compute_F_rg(K1_0, K2_0, T0_MATCH)
    rg_boosts[(K1_0, K2_0)] = F_rg
    print(f"    {lbl:25s}: l*={l_s:.3f}, F_RG = {F_rg:.3f}x  (matching-scale h_c(l*)^2 = {hc_ls**2:.4f} << 1)")
    assert hc_ls ** 2 < 0.2

# Verify t_match sensitivity over [0.005, 0.02] and exact tree-level F_RG === 1 invariance
F_005_lo, _, _ = compute_F_rg(4.9284, 2.4642, 0.005)
F_005_hi, _, _ = compute_F_rg(19.0, 9.5, 0.005)
F_020_lo, _, _ = compute_F_rg(4.9284, 2.4642, 0.020)
F_020_hi, _, _ = compute_F_rg(19.0, 9.5, 0.020)
print(f"    t_match sensitivity: t_match=0.005 -> F_RG = {F_005_lo:.2f}x-{F_005_hi:.2f}x; t_match=0.02 -> F_RG = {F_020_lo:.2f}x-{F_020_hi:.2f}x")
assert abs(F_005_lo - 1.29) < 0.005 and abs(F_005_hi - 1.34) < 0.005
assert abs(F_020_lo - 1.51) < 0.005 and abs(F_020_hi - 1.635) < 0.005

print("\n  Scale-invariant H_c^{RG,aniso} (T) across measured xi_perp0 and t0 [q0 = 0.200 A^-1 (q0 = 0.198 A^-1)]:")
print(f"    {'xi_perp0 (source)':34s} | {'t0=0.81e-5':>13s} {'t0=1.2155e-5':>15s} {'t0=1.60e-5':>13s} | vs bound 33.9-34.1 T")
for lbl, xi_A in [
    ("1.62 A (Litster 1979)", 1.62),
    ("1.71 A (Fukuto 2008 / 2.22)", 1.71),
    ("2.02 A (Ocko 1986 / Davidov 1979)", 2.02),
    ("2.62 A [prev. mismatched, diag.]", xi_prev_mismatched),
]:
    h0_200 = H0_scale_T(xi_A, Q0_9905045)
    h0_198 = H0_scale_T(xi_A, Q0_LITSTER)
    cols = []
    for t0v in [T0_PURE8CB_LO, T0_PURE8CB_PS, T0_PURE8CB_99]:
        lo_200 = h0_200 * R_H(4.9284, 2.4642) * math.sqrt(t0v) * rg_boosts[(4.9284, 2.4642)]
        hi_200 = h0_200 * R_H(19.0, 9.5) * math.sqrt(t0v) * rg_boosts[(19.0, 9.5)]
        cols.append(f"{lo_200:4.1f}-{hi_200:4.1f}")
    # Check status at central t0 = 1.2155e-5
    c_lo_200 = h0_200 * R_H(4.9284, 2.4642) * math.sqrt(T0_PURE8CB_PS) * rg_boosts[(4.9284, 2.4642)]
    c_hi_200 = h0_200 * R_H(19.0, 9.5) * math.sqrt(T0_PURE8CB_PS) * rg_boosts[(19.0, 9.5)]
    c_lo_198 = h0_198 * R_H(4.9284, 2.4642) * math.sqrt(T0_PURE8CB_PS) * rg_boosts[(4.9284, 2.4642)]
    c_hi_198 = h0_198 * R_H(19.0, 9.5) * math.sqrt(T0_PURE8CB_PS) * rg_boosts[(19.0, 9.5)]
    if "mismatched" in lbl:
        status = "diagnostic only"
    else:
        status = "marginally above" if c_lo_198 >= Hc_bound_nearTNA else "BELOW bound"
    print(f"    {lbl:34s} | {cols[0]:>13s} {cols[1]:>15s} {cols[2]:>13s} | {status} (q0=0.198: {c_lo_198:.1f}-{c_hi_198:.1f} T)")

# Verify honest qualification: at xi_perp0 = 1.62 A, even H_c^{RG,aniso} is below bound; at 2.02 A, marginally above
hc_rg_162_hi = H0_scale_T(1.62, Q0_9905045) * R_H(19.0, 9.5) * math.sqrt(T0_PURE8CB_PS) * rg_boosts[(19.0, 9.5)]
hc_rg_202_lo_198 = H0_scale_T(2.02, Q0_LITSTER) * R_H(4.9284, 2.4642) * math.sqrt(T0_PURE8CB_PS) * rg_boosts[(4.9284, 2.4642)]
assert hc_rg_162_hi < Hc_bound_nearTNA
assert hc_rg_202_lo_198 > Hc_bound_nearTNA

# One-loop saddle-runaway heuristic / conjecture (NOT a theorem; K1 > 0 tricritical surface undetermined)
k2_t = K_TRI_MHS ** 2
z_mhs = 2.0 * Y_HYB * k2_t + W_HYB / (2.0 * k2_t) - X_HYB
b_tri_iso = 2.0 * E2_EFF * k2_t
x_tri_iso = XSTAR_HYB - b_tri_iso / B0_HYB
disc_iso = (1.0 + z_mhs * (1.0 / X_HYB)) ** 2 - 4.0 * Y_HYB * W_HYB * ((1.0 / X_HYB) ** 2)
r_tri_iso = 1.0 - 2.0 * Y_HYB * (2.0 * k2_t / X_HYB) + z_mhs / X_HYB
nu_tri_iso = 1.0 / (2.0 + U_HYB / X_HYB - V_HYB * (2.0 * k2_t / X_HYB))
phi_tri_iso = r_tri_iso * nu_tri_iso

print(f"\n  One-loop saddle-runaway HEURISTIC / CONJECTURE (calibrated at isotropic MHS kappa_tri^iso={K_TRI_MHS:.4f}, z_MHS={z_mhs:.4f}):")
print(f"    Isotropic MHS separatrix: b_tri^iso={b_tri_iso:.4f}, x_tri^iso={x_tri_iso:+.4f} (contradicts 3 first-order pts x=0, 0.18, 0.33), disc_iso={disc_iso:+.2f}")
print(f"    Isotropic tricritical crossover exponent (modified 1-loop): phi_tri={phi_tri_iso:.4f}, 1/phi={1/phi_tri_iso:.4f}")
for s_eta, k2s in [(0.5, K2_star_mass), (1.0, K2_star_3d)]:
    e3s = (2.0 / X_HYB) * k2s / (k2s + 1.0)
    cm_rat = 3.0 * F0_3d(k2s) / (16.0 / 3.0)
    W_rat = 2.0 * F1_3d(k2s) / 4.0
    disc_sad = (1.0 + z_mhs * cm_rat * e3s) ** 2 - 4.0 * Y_HYB * (W_HYB * W_rat) * (e3s ** 2)
    z_sad_crit = (math.sqrt(4.0 * Y_HYB * W_HYB * W_rat) * e3s - 1.0) / (cm_rat * e3s)
    print(f"    Unstable splay-free saddle (s_eta={s_eta}, K2*={k2s:.4f}): 1-loop disc_sad={disc_sad:+.2f} < 0, "
          f"z_sad,crit={z_sad_crit:.4f} ({100*(z_sad_crit/z_mhs - 1):+.1f}% above z_MHS) [heuristic only; K1>0 tricritical surface undetermined]")
    assert disc_iso > 0.0 and disc_sad < 0.0 and z_sad_crit > z_mhs

# =============================================================================
# BLOCK 5: GARLAND-NOUNESIS PURE-LC SEQUENCE & FULL 8CB CROSSOVER RANGES
# =============================================================================
print("\n" + "=" * 78)
print("BLOCK 5: GARLAND-NOUNESIS PURE-LC SEQUENCE & FULL 8CB RG EXPONENT RANGES")
print("=" * 78)

# Pure 8CB experimental Fisher consistency check from cond-mat/0208287:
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

for name, RM, alp, bnu, gnp in PURE_LC_TABLE:
    if RM is not None and gnp is not None:
        assert gnp < 2.0, f"{name} unexpectedly has gamma/nu_par >= 2"

# Full 8CB crossover grid for alpha_0 in [0.005, 0.020] and l in {3, 4, 5},
# explicitly showing BOTH pure 1-loop axial-gauge values AND values with external inputs
# (added 2-loop 3D-XY scalar eta_XY^(2) = 0.038 and measured 3*bar_nu = 2 - alpha_8CB = 1.69).
ETA_XY_2L = 0.038
SUM_3NUBAR_8CB = 1.69  # external experimental input: 2 - alpha_8CB = 2 - 0.31 = 1.69 (3*0.56 = 1.68)

print("\n  Full 8CB crossover grid from bare (K1=4.93, K2=2.46) [external inputs: eta_XY^(2)=0.038, 3*bar_nu=1.69]:")
print(f"    {'alp0':>6s} {'l':>2s} {'alp(l)':>7s} | {'ep_1L':>7s} {'et_1L':>7s} {'z_1L':>6s} | {'ep+XY':>7s} {'et+XY':>7s} {'z+XY':>6s} {'dnu(1.69)':>9s}")
rows_45 = []
rows_345 = []
for alp0 in [0.005, 0.010, 0.020]:
    sol_lc = solve_ivp(rhs_gauge_3d, [0.0, 6.0], [alp0, 4.9284, 2.4642], method="Radau", rtol=1e-11, atol=1e-13, dense_output=True)
    for l_val in [3.0, 4.0, 5.0]:
        a_l, K1_l, K2_l = sol_lc.sol(l_val)
        ez_l, ex_l, _, _, _, _ = rg_3d(K1_l, K2_l)
        ep_1L = ez_l * a_l
        et_1L = ex_l * a_l
        z_1L = (2.0 - et_1L) / (2.0 - ep_1L)
        ep = ep_1L + ETA_XY_2L
        et = et_1L + ETA_XY_2L
        z = (2.0 - et) / (2.0 - ep)
        dnu = SUM_3NUBAR_8CB * (z - 1.0) / (z + 2.0)
        print(f"    {alp0:6.3f} {int(l_val):2d} {a_l:7.4f} | {ep_1L:+7.4f} {et_1L:+7.4f} {z_1L:6.3f} | {ep:+7.4f} {et:+7.4f} {z:6.3f} {dnu:9.4f}")
        row = (ep, et, z, dnu, ep_1L, et_1L, z_1L)
        rows_345.append(row)
        if l_val >= 4.0:
            rows_45.append(row)
        # Note: pure 1-loop axial-gauge eta_par is slightly negative; positive eta_par requires added scalar eta_XY^(2)
        assert ep_1L < 0.0 and ep > 0.0 and et < 0.0

for lbl, R in [("l = 4-5, alp0 = 0.005-0.020", rows_45), ("l = 3-5, alp0 = 0.005-0.020", rows_345)]:
    ep_lo, ep_hi = min(r[0] for r in R), max(r[0] for r in R)
    et_lo, et_hi = min(r[1] for r in R), max(r[1] for r in R)
    z_lo, z_hi = min(r[2] for r in R), max(r[2] for r in R)
    d_lo, d_hi = min(r[3] for r in R), max(r[3] for r in R)
    print(f"  FULL RANGE ({lbl}):")
    print(f"    eta_par^eff  = {ep_lo:+.4f} to {ep_hi:+.4f}  (pure 1-loop gauge: {min(r[4] for r in R):+.4f} to {max(r[4] for r in R):+.4f})")
    print(f"    eta_perp^eff = {et_hi:+.3f} to {et_lo:+.3f}")
    print(f"    zeta         = {z_lo:.3f} to {z_hi:.3f}")
    print(f"    Delta nu     = {d_lo:.3f} to {d_hi:.3f}")

# Assert exact full ranges at l = 4-5 matching Reviewer Point 2
assert abs(min(r[3] for r in rows_45) - 0.0754) < 1e-3 and abs(max(r[3] for r in rows_45) - 0.3212) < 1e-3
assert abs(min(r[2] for r in rows_45) - 1.140) < 1e-3 and abs(max(r[2] for r in rows_45) - 1.704) < 1e-3
assert abs(max(r[1] for r in rows_45) - (-0.241)) < 1e-3 and abs(min(r[1] for r in rows_45) - (-1.402)) < 1e-3
assert abs(min(r[3] for r in rows_345) - 0.0304) < 1e-3 and abs(min(r[2] for r in rows_345) - 1.055) < 1e-3

# =============================================================================
# BLOCK 6: INDEPENDENT VERIFICATION OF UPHELD CHALLENGE ISSUE #9408 (rs-9141573)
# =============================================================================
print("\n" + "=" * 78)
print("BLOCK 6: INDEPENDENT CHECK OF CHALLENGE ISSUE #9408 (EXCLUDED rs-9141573/v1)")
print("=" * 78)

phi_gold = 0.5 * (1.0 + math.sqrt(5.0))
r_c_9408 = 1.0 - phi_gold ** (-4)
rs_table2_r = [0.854, 0.864, 0.871, 0.891, 0.930, 0.954, 0.960, 0.975, 0.977, 0.986, 0.994]
rs_table2_pred_printed = [0.000, 0.007, 0.015, 0.040, 0.117, 0.219, 0.258, 0.379, 0.400, 0.474, 0.582]
eq4_vals = [0.0 if r <= r_c_9408 else (2.0 / 3.0) * ((r - r_c_9408) / (1.0 - r_c_9408)) ** 4 for r in rs_table2_r]
assert abs(r_c_9408 - 0.8541019662) < 1e-8
assert abs(eq4_vals[1] - 1.4e-5) < 1e-6
assert abs(eq4_vals[5] - 0.1465) < 5e-4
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
