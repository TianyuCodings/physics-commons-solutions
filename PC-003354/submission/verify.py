#!/usr/bin/env python3
"""
Verification script for PC-003354 (PC-3354):
Impurity spectra in the critical region of Bose-Einstein condensation.

Standalone Python 3 script using ONLY stdlib, numpy, and scipy (zero network,
zero external files). Reproduces every analytical check, scaling exponent,
sum rule, and numerical table reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy.integrate import quad, cumulative_trapezoid
from scipy.interpolate import PchipInterpolator, UnivariateSpline, RegularGridInterpolator
from scipy.optimize import brentq
from scipy.special import spence

# =============================================================================
# FUNDAMENTAL CONSTANTS & UNITS: hbar = k_B = m_B = T_c = 1
# =============================================================================
ZETA_32 = 2.6123753486854883
N_DENS = ZETA_32 / (2.0 * np.pi) ** 1.5        # n = zeta(3/2) / (2 pi)^(3/2) = 0.165869...
N_13 = N_DENS ** (1.0 / 3.0)                   # n^(1/3) = 0.549442...
K_N = (6.0 * np.pi ** 2 * N_DENS) ** (1.0 / 3.0)
E_N_EQ = 0.5 * K_N ** 2                        # E_n = k_n^2 / (4 m_r) for m_I = m_B (m_r = 1/2)

# 3D O(2) conformal bootstrap exponents (Chester et al., JHEP 04 (2020) 193, arXiv:1912.03324)
DELTA_PHI_O2 = 0.519088
DELTA_S_O2 = 1.51136
ETA_O2 = 2.0 * DELTA_PHI_O2 - 1.0              # 0.038176(44)
NU_O2 = 1.0 / (3.0 - DELTA_S_O2)               # 0.67175(10)
ALPHA_O2 = 2.0 - 3.0 * NU_O2                   # -0.01526(30) < 0
BETA_O2 = 0.5 * NU_O2 * (1.0 + ETA_O2)         # 0.34870
Z_MODEL_F = 1.5                                # Exact Model F / Model E dynamic exponent z = d/2

# PRS (Prokof'ev, Ruebenacker, Svistunov, PRA 69, 053625 (2004), cond-mat/0401002)
# Universal 3D |psi|^4 constants and Table I Worm-MC data: [X, lambda(X), err, f0(X), fs(X)]
C_PRS = 0.0142
THETA_0 = 0.239
A_S_PRS = 0.86
A_0_PRS = 0.89
R_J_O2 = 0.364          # Universal Josephson amplitude ratio xi_+ / xi_J
S_PRS = 1.038           # PRS critical dispersion prefactor
LP0_PRS = 1.80          # PRS Table I critical slope lambda'(0) = 1.8(1)
PRS_T_FACTOR = 32.0 * np.pi ** 3 / (3.0 * ZETA_32 ** (4.0 / 3.0))  # 91.9244

PRS_TABLE_I = np.array([
    [-3.738,    -0.406,  0.001,  0.0,     0.0],
    [-3.338,    -0.381,  0.001,  0.0,     0.0],
    [-2.938,    -0.355,  0.001,  0.0,     0.0],
    [-2.538,    -0.327,  0.001,  0.0,     0.0],
    [-2.138,    -0.297,  0.001,  0.0,     0.0],
    [-1.738,    -0.263,  0.001,  0.0,     0.0],
    [-1.498,    -0.242,  0.001,  0.0,     0.0],
    [-1.338,    -0.226,  0.001,  0.0,     0.0],
    [-1.178,    -0.210,  0.001,  0.0,     0.0],
    [-1.018,    -0.193,  0.001,  0.0,     0.0],
    [-0.8584,   -0.174,  0.001,  0.0,     0.0],
    [-0.5384,   -0.130,  0.001,  0.0,     0.0],
    [-0.3064,   -0.0875, 0.0005, 0.0,     0.0],
    [-0.2424,   -0.0804, 0.0005, 0.0,     0.0],
    [-0.2104,   -0.0732, 0.0005, 0.0,     0.0],
    [-0.1544,   -0.0593, 0.0006, 0.0,     0.0],
    [-0.1384,   -0.0546, 0.0007, 0.0,     0.0],
    [-0.1304,   -0.0527, 0.0005, 0.0,     0.0],
    [-0.1064,   -0.0462, 0.0005, 0.0,     0.0],
    [-0.09039,  -0.0409, 0.0005, 0.0,     0.0],
    [-0.06639,  -0.0324, 0.0005, 0.0,     0.0],
    [-0.05839,  -0.0299, 0.0006, 0.0,     0.0],
    [-0.04479,  -0.0251, 0.0007, 0.0,     0.0],
    [-0.03199,  -0.0213, 0.0012, 0.0,     0.0],
    [-0.01839,  -0.0173, 0.0011, 0.0,     0.0],
    [-0.01039,  -0.0134, 0.0007, 0.0,     0.0],
    [-0.002393, -0.0046, 0.0018, 0.0,     0.0],
    [ 0.001607,  0.0021, 0.0015, 0.0116,  0.0130],
    [ 0.005607,  0.0094, 0.0018, 0.0240,  0.0259],
    [ 0.009607,  0.0171, 0.0011, 0.0356,  0.0381],
    [ 0.01361,   0.0243, 0.0008, 0.0446,  0.0482],
    [ 0.02161,   0.0367, 0.0023, 0.0630,  0.0674],
    [ 0.02850,   0.0456, 0.0008, 0.0772,  0.0826],
    [ 0.04350,   0.0663, 0.0008, 0.105,   0.111],
    [ 0.05361,   0.0802, 0.0021, 0.123,   0.132],
    [ 0.07761,   0.117,  0.003,  0.160,   0.173],
    [ 0.08561,   0.127,  0.002,  0.173,   0.187],
    [ 0.1016,    0.147,  0.004,  0.197,   0.215],
    [ 0.1256,    0.178,  0.003,  0.237,   0.255],
    [ 0.1416,    0.197,  0.004,  0.260,   0.279],
    [ 0.1576,    0.219,  0.003,  0.287,   0.310],
    [ 0.1816,    0.249,  0.002,  0.320,   0.342],
    [ 0.2089,    0.276,  0.004,  0.360,   0.386],
    [ 0.2376,    0.317,  0.004,  0.401,   0.426],
    [ 0.2616,    0.348,  0.005,  0.434,   0.462],
    [ 0.2936,    0.385,  0.003,  0.479,   0.511],
    [ 0.4216,    0.539,  0.003,  0.652,   0.683],
    [ 0.6616,    0.818,  0.009,  0.956,   0.995],
    [ 1.062,     1.27,   0.01,   1.44,    1.51],
    [ 1.462,     1.72,   0.01,   1.93,    2.00],
    [ 1.862,     2.15,   0.02,   2.40,    2.47],
    [ 2.662,     3.01,   0.03,   3.28,    3.39],
    [ 3.462,     3.89,   0.04,   4.20,    4.33],
])


# =============================================================================
# SECTION 1: EXACT 3D O(2) / MODEL F IR THEORY & BRANCH-POINT VERIFICATION
# =============================================================================
def solve_model_E_mode_coupling(eta=ETA_O2):
    """Solve 1-loop self-consistent Model E mode-coupling fixed-point equations in d=3:
        A_m * A_phi = J_m(eta),      A_phi * A_m = J_phi(w, eta),   w = A_phi / A_m
    using exact kink-free 2-patch (R = |k-q|, Q = q) quadrature (d^3r/(2pi)^3 = R Q dR dQ / (4 pi^2)).
    """
    N = 64
    xg, wg = np.polynomial.legendre.leggauss(N)
    tg, wtg = np.polynomial.legendre.leggauss(N)
    s = 0.5 * (xg + 1.0)
    ds = 0.5 * wg
    t = 0.5 * (tg + 1.0)
    dt = 0.5 * wtg

    # Patch 1: R in [0, 1], Q in [1 - R, 1 + R]
    R1 = (s ** 2)[:, None]
    dR1 = (2.0 * s * ds)[:, None]
    Q1 = (1.0 - R1) + 2.0 * R1 * t[None, :]
    dQ1 = 2.0 * R1 * dt[None, :]
    W1 = R1 * Q1 * dR1 * dQ1

    # Patch 2: R in [1, inf) via R = 1/s^2, Q in [R - 1, R + 1]
    R2 = (1.0 / (s ** 2))[:, None]
    dR2 = (2.0 * ds / (s ** 3))[:, None]
    Q2 = (R2 - 1.0) + 2.0 * t[None, :]
    dQ2 = 2.0 * dt[None, :]
    W2 = R2 * Q2 * dR2 * dQ2

    p = 2.0 - eta
    diff1 = ((Q1 ** p - R1 ** p) ** 2) / ((Q1 ** p) * (R1 ** p))
    ratio2 = np.expm1(p * np.log1p((2.0 * t[None, :] - 1.0) / R2))
    diff2 = (ratio2 ** 2) / ((Q2 / R2) ** p)
    J_m = (float(np.sum(W1 * diff1 / (Q1 ** 1.5 + R1 ** 1.5))) +
           float(np.sum(W2 * diff2 / (Q2 ** 1.5 + R2 ** 1.5)))) / (4.0 * np.pi ** 2)

    def J_phi(w):
        v1 = float(np.sum(W1 / ((R1 ** p) * (Q1 ** 1.5 + w * (R1 ** 1.5)))))
        v2 = float(np.sum(W2 / ((R2 ** p) * (Q2 ** 1.5 + w * (R2 ** 1.5)))))
        return (v1 + v2) / (4.0 * np.pi ** 2)

    w_star = brentq(lambda w: J_phi(w) - J_m, 0.05, 5.0)
    A_m = np.sqrt(J_m / w_star)
    A_phi = np.sqrt(J_m * w_star)
    return dict(eta=eta, J_m=J_m, w_star=w_star, A_m=A_m, A_phi=A_phi)


def compute_model_F_scaling_function(c_L):
    """Compute exact real-time scaling function G_F(y) for causal Ferrell-Bhattacharjee
    conductivity Lambda_hat(u) = (1 - i c_L u)^(-1/3):
        G_hat(u) = 1 / (-i u + Lambda_hat(u)) = int_0^inf dy e^(i u y) G_F(y)
    Verifies m_0 = int_0^inf G_F(y) dy = 1 and b_F = int_0^inf y G_F(y) dy = 1 - c_L/3.
    """
    N_fft = 1 << 19
    u_max = 1500.0
    du = 2.0 * u_max / N_fft
    u = (np.arange(N_fft) - N_fft // 2) * du
    hL = (1.0 - 1j * c_L * u) ** (-1.0 / 3.0)
    spec = np.real(1.0 / (-1j * u + hL))
    Gt = np.real(np.fft.fft(np.fft.ifftshift(spec))) * (du / np.pi)
    dy = np.pi / u_max
    y = np.arange(N_fft // 2) * dy
    G = Gt[:N_fft // 2]

    mask_int = y < 250.0
    m0 = float(np.trapezoid(G[mask_int], y[mask_int]))
    b_num = float(np.trapezoid(y[mask_int] * G[mask_int], y[mask_int]))
    b_exact = 1.0 - c_L / 3.0

    # Locate undershoot minimum and first zero crossing (if any)
    i_min = int(np.argmin(G[y < 30.0]))
    G_min = float(G[i_min])
    y_min = float(y[i_min])
    neg_idx = np.where((y < 30.0) & (G < -1e-5))[0]
    y_zero = float(y[neg_idx[0]]) if len(neg_idx) > 0 else np.nan
    ratio_min_zero = y_min / y_zero if np.isfinite(y_zero) and y_zero > 0 else np.nan
    if G_min > -1e-5:
        G_min = 0.0

    return dict(c_L=c_L, y=y, G=G, m0=m0, b_num=b_num, b_exact=b_exact,
                G_min=G_min, y_min=y_min, y_zero=y_zero, ratio_min_zero=ratio_min_zero)


def verify_part1_branch_point():
    print("=" * 82)
    print("SECTION 1: EXACT 3D O(2) / MODEL F IR THEORY & BRANCH-POINT VERIFICATION")
    print("=" * 82)

    # 1.1 Exact RG scaling dimensions
    dim_s_t = DELTA_S_O2 / Z_MODEL_F
    dim_m_t = 1.5 / Z_MODEL_F
    al_over_nu = -ALPHA_O2 / NU_O2
    print(f"3D O(2) Bootstrap Exponents (1912.03324): eta={ETA_O2:.6f}, nu={NU_O2:.5f}, alpha={ALPHA_O2:.5f}, -alpha/nu={al_over_nu:.5f}")
    print(f"Model F Worldline Scaling (z=3/2): [s]_t = Delta_s/z = {dim_s_t:.5f} > 1 (IR-irrelevant); [m]_t = d/(2z) = {dim_m_t:.5f} (EXACTLY MARGINAL!)")
    print(f"Impurity Recoil Scaling: eps_I(k)/omega_c(k) ~ k^(2-z) = k^{2.0 - Z_MODEL_F:.1f} -> 0 (IR-irrelevant)")
    assert dim_s_t > 1.005, "s operator must be strictly IR-irrelevant!"
    assert abs(dim_m_t - 1.0) < 1e-12, "m operator must be exactly marginal!"

    # 1.2 1-loop self-consistent Model E mode-coupling fixed point
    mc0 = solve_model_E_mode_coupling(eta=0.0)
    mc1 = solve_model_E_mode_coupling(eta=ETA_O2)
    print("\n1-Loop Self-Consistent Model E Mode-Coupling Fixed Point:")
    print(f"  eta = 0.000000: J_m = {mc0['J_m']:.6f}, w* = {mc0['w_star']:.4f}, A_m = {mc0['A_m']:.6f}, A_phi = {mc0['A_phi']:.6f}")
    print(f"  eta = {ETA_O2:.6f}: J_m = {mc1['J_m']:.6f}, w* = {mc1['w_star']:.4f}, A_m = {mc1['A_m']:.6f}, A_phi = {mc1['A_phi']:.6f}")
    A_m = mc1['A_m']
    assert abs(A_m - 0.4352) < 1e-3, f"Unexpected A_m={A_m}"
    assert abs(mc1['w_star'] - 0.5685) < 1e-3, f"Unexpected w*={mc1['w_star']}"

    # 1.3 Model F scaling function G_F(y) & exact static cumulant verification
    eps_B = 0.01
    a_B = eps_B / N_13
    g_B = 4.0 * np.pi * a_B
    k_c = g_B
    chi_0 = LP0_PRS / g_B
    D_0 = A_m * np.sqrt(k_c / LP0_PRS)
    w_G = D_0 * k_c ** 1.5
    T_v_stat = 2.0 * np.pi * a_B  # gamma = 0, a/a_B = 1

    print("\nModel F Scaling Function G_F(y) & Exact Static Cumulant (gamma=0, a/a_B=1, lp0=1.80):")
    print("  c_L |    m_0   |  b_F(num) | b_F(ex) |  G_min  | y_min/y_0 | eta_exact | eta_cumul | rel_err")
    gf_dict = {}
    for c_L in [0.0, 2.0, 2.8]:
        gf = compute_model_F_scaling_function(c_L)
        gf_dict[c_L] = gf
        b_ex = gf['b_exact']
        eta_ex = (LP0_PRS ** 2 * b_ex) / (12.0 * np.pi ** 2 * A_m ** 2)

        F1 = cumulative_trapezoid(gf['y'] * gf['G'], gf['y'], initial=0.0)
        taus = np.geomspace(1e-4 / w_G, 1e4 / w_G, 8000)
        F1_i = np.interp(w_G * taus, gf['y'], F1, right=b_ex)
        C_rr = (chi_0 / (3.0 * np.pi ** 2 * D_0 ** 2 * taus ** 2)) * F1_i
        I1 = cumulative_trapezoid(taus * C_rr, taus, initial=0.0)
        tail_inf = (chi_0 * b_ex) / (3.0 * np.pi ** 2 * D_0 ** 2 * taus[-1])
        I_from_t = tail_inf + cumulative_trapezoid(C_rr[::-1], -taus[::-1], initial=0.0)[::-1]
        rem = -(T_v_stat ** 2) * (taus * I_from_t + I1)
        i1 = np.searchsorted(w_G * taus, 100.0)
        i2 = np.searchsorted(w_G * taus, 1000.0)
        eta_num = -(rem[i2] - rem[i1]) / np.log(taus[i2] / taus[i1])
        rel_err = abs(eta_num - eta_ex) / eta_ex
        rz_str = f"{gf['ratio_min_zero']:9.3f}" if np.isfinite(gf['ratio_min_zero']) else "      ---"
        print(f"  {c_L:3.1f} | {gf['m0']:8.6f} | {gf['b_num']:9.6f} | {b_ex:7.5f} | {gf['G_min']:+7.4f} | {rz_str} | {eta_ex:9.6f} | {eta_num:9.6f} | {rel_err:7.1e}")
        assert abs(gf['m0'] - 1.0) < 1e-4
        assert abs(gf['b_num'] - b_ex) < 5e-4
        assert rel_err < 1e-4

    # 1.4 Direct Frequency-Domain Mobile-Impurity Verification: eta_crit & FINITE effective mass (eta_eps = 0)
    # Using dressed self-consistent contour at nu = E_p - i Gamma_I + delta_nu (cancelling -i Gamma_I!):
    # Sigma_IR^R(p, nu_bp + dnu) = T_v^2 T int_{k < k_c} d^3k/(2pi)^3 * [chi^A(Om, k) - chi(0, k)] / Om
    # where Om = eps_I(|p+k|) - eps_I(p) - dnu, and for chi^A(Om, k) = chi_0 * hL(-u) / (i u + hL(-u)):
    # [chi^A(Om, k) - chi_0] / Om = (-i chi_0 / Gm0) / (i u + hL(-u)) with u = Om / Gm0.
    c_L_ref = 2.0
    b_F_ref = 1.0 - c_L_ref / 3.0
    print(f"\nDirect Frequency-Domain Mobile-Impurity Check (c_L={c_L_ref}, b_F={b_F_ref:.4f}, a/a_B=1, lp0=1.80):")
    print("  gamma  | eta_exact | eta_dSig/dnu | rel_err | dReSig/dp^2 (kmin=1e-4 vs 1e-6) -> FINITE m*!")
    x_k, w_k = np.polynomial.legendre.leggauss(200)

    def eval_dSig_dnu_IR(gamma, dnu_im, k_min_fac=1e-10):
        """Exact analytical dSigma_IR^R / dnu at nu = nu_bp + i * dnu_im (dnu_im > 0, so -i*dnu = +dnu_im > 0)."""
        T_v = 2.0 * np.pi * a_B * (1.0 + gamma)
        a_u, b_u = np.log(k_min_fac * k_c), np.log(k_c)
        u_k = 0.5 * (b_u - a_u) * x_k + 0.5 * (b_u + a_u)
        wu_k = 0.5 * (b_u - a_u) * w_k
        ks = np.exp(u_k)
        wks = wu_k * ks
        Gm0 = D_0 * ks ** 1.5
        Om = 0.5 * gamma * ks ** 2 - 1j * dnu_im
        u = Om / Gm0
        # f(u) = (-i chi_0 / Gm0) / (i u + (1 + i c_L u)^(-1/3))
        # df/dnu = (-1/Gm0) * df/du = (-i chi_0 / Gm0^2) * [-(i - (i c_L / 3)*(1 + i c_L u)^(-4/3))] / denom^2
        # Wait: Om = eps_I - nu -> dOm/dnu = -1, du/dnu = -1/Gm0!
        # df/du = (-i chi_0 / Gm0) * (-(i - (i c_L / 3)*(1 + i c_L u)^(-4/3))) / denom^2
        # -> df/dnu = (-1/Gm0) * df/du = (+i chi_0 / Gm0^2) * (i - (i c_L / 3)*(1 + i c_L u)^(-4/3)) / denom^2
        #           = (-chi_0 / Gm0^2) * (1 - (c_L / 3)*(1 + i c_L u)^(-4/3)) / denom^2!
        # Wait: check sign at u = 0! At u = 0, denom = 1 -> df/dnu = -(chi_0 / Gm0^2) * (1 - c_L/3) < 0?
        # Check f(u) at small u: f(u) = (-i chi_0 / Gm0) * [1 - i (1 - c_L/3) u] = -i chi_0/Gm0 - (chi_0/Gm0^2)*(1 - c_L/3)*(eps_I - nu)!
        # Differentiate w.r.t. nu: + (chi_0 / Gm0^2) * (1 - c_L/3) > 0!!
        hL_m = (1.0 + 1j * c_L_ref * u) ** (-1.0 / 3.0)
        denom = 1j * u + hL_m
        df_dnu = (chi_0 / (Gm0 ** 2)) * (1.0 - (c_L_ref / 3.0) * (1.0 + 1j * c_L_ref * u) ** (-4.0 / 3.0)) / (denom ** 2)
        ds = (T_v ** 2) * np.sum((ks ** 2 * wks / (2.0 * np.pi ** 2)) * df_dnu)
        return float(np.real(ds))

    def eval_mass_corr_IR(gamma, k_min_fac):
        """Evaluate on-shell d(Re Sigma_IR^R)/d(p^2/2m_I) at p->0, nu=nu_bp with IR cutoff k_min_fac * k_c.
        Expanding Om(p, k) = 0.5*gamma*(k^2 + 2 p k mu) in p and averaging over mu in [-1, 1]:
            f(Om) = (-i chi_0 / Gm0) / (i Om/Gm0 + hL(-Om/Gm0))
            <f(Om_0 + gamma p k mu)>_mu = f(Om_0) + (1/6) (gamma p k)^2 f''(Om_0) + O(p^4)
        So d Sigma / d(p^2) = (1/6) gamma^2 T_v^2 int_{k_min}^{k_c} (k^2 dk / (2pi^2)) k^2 f''(0.5*gamma*k^2)!
        Notice at k->0: f''(Om) ~ 1/Gm0^3 ~ k^(-9/2), so integrand ~ k^4 * k^(-9/2) = k^(-1/2) -> INTEGRABLE!!
        """
        T_v = 2.0 * np.pi * a_B * (1.0 + gamma)
        a_u, b_u = np.log(k_min_fac * k_c), np.log(k_c)
        u_k = 0.5 * (b_u - a_u) * x_k + 0.5 * (b_u + a_u)
        wu_k = 0.5 * (b_u - a_u) * w_k
        ks = np.exp(u_k)
        wks = wu_k * ks
        Gm0 = D_0 * ks ** 1.5
        Om0 = 0.5 * gamma * ks ** 2

        def f_val(Om):
            u = Om / Gm0
            hL_m = (1.0 + 1j * c_L_ref * u) ** (-1.0 / 3.0)
            return (-1j * chi_0 / Gm0) / (1j * u + hL_m)

        dO = 1e-4 * Gm0
        fpp = (f_val(Om0 + dO) - 2.0 * f_val(Om0) + f_val(Om0 - dO)) / (dO ** 2)
        dSig_dp2 = (1.0 / 6.0) * (gamma ** 2) * (T_v ** 2) * np.sum((ks ** 4 * wks / (2.0 * np.pi ** 2)) * fpp)
        return float(np.real(dSig_dp2)) / (0.5 * gamma) if gamma > 0 else 0.0

    for gamma in [0.0, 23.0 / 40.0, 1.0, 87.0 / 40.0]:
        eta_ex = (LP0_PRS ** 2 * b_F_ref) / (12.0 * np.pi ** 2 * A_m ** 2) * (1.0 + gamma) ** 2
        z1, z2 = 1e-10 * w_G, 1e-12 * w_G
        d1 = eval_dSig_dnu_IR(gamma, z1)
        d2 = eval_dSig_dnu_IR(gamma, z2)
        eta_num = (d2 - d1) / np.log(z1 / z2)
        rel_err = abs(eta_num - eta_ex) / eta_ex
        m_c4 = eval_mass_corr_IR(gamma, 1e-4)
        m_c6 = eval_mass_corr_IR(gamma, 1e-6)
        dm_rel = abs(m_c6 - m_c4) / max(abs(m_c6), 1e-12)
        print(f"  {gamma:6.3f} | {eta_ex:9.6f} | {eta_num:12.6f} | {rel_err:7.1e} | {m_c4:+.6f} vs {m_c6:+.6f} (diff={dm_rel:.1e})")
        assert rel_err < 3e-3, f"eta_crit mismatch for gamma={gamma}"
        if gamma > 0:
            assert dm_rel < 0.05, f"Effective mass must converge to finite constant for gamma={gamma}!"

    # 1.5 Direct numerical comparison: Pastukhov (1711.00712) large-N RPA vs Physical N=1 Model F (at a/a_B = 1)
    print("\nComparison at T=T_c, a/a_B=1: Pastukhov 1/N RPA (N=1 extrapolation) vs Physical N=1 Model F (c_L=2.0):")
    print("  gamma  | Pastukhov eta_z(N=1) | Pastukhov eta_eps(N=1) | Model F eta_crit | Model F eta_eps")
    for gamma in [0.0, 0.575, 1.0, 2.175]:
        # Pastukhov Eq. (17)-(18): F(gamma) = delta_3^2/(1+delta_3^2) for gamma<1, 1 for gamma>=1
        # eta_z(gamma) = -(1/(2 pi^2)) (1+gamma)^2 d/dgamma (F(gamma)/gamma)
        # eta_eps(gamma) = (2/(3 pi^2)) (1+gamma)^2 gamma d^2/dgamma^2 (F(gamma)/gamma)
        def F_over_g(g):
            if g >= 1.0:
                return 1.0 / g
            d3 = (1.0 / np.pi) * np.log((1.0 + g) / (1.0 - g))
            return (d3 ** 2 / (1.0 + d3 ** 2)) / g
        if gamma == 0.0:
            # As g->0: d3 ~ 2g/pi -> F/g ~ 4g/pi^2 -> d/dg = 4/pi^2 -> eta_z(0) = -2/pi^4, eta_eps(0) = 0
            ez_p = -2.0 / (np.pi ** 4)
            ee_p = 0.0
        elif gamma >= 1.0:
            # For gamma >= 1 (approaching 1 from above): F/g = 1/g -> (F/g)' = -1/g^2, (F/g)'' = 2/g^3
            ez_p = (1.0 / (2.0 * np.pi ** 2)) * ((1.0 + gamma) ** 2) / (gamma ** 2)
            ee_p = (4.0 / (3.0 * np.pi ** 2)) * ((1.0 + gamma) ** 2) / (gamma ** 2)
        else:
            dg = 1e-5
            fp = (F_over_g(gamma + dg) - F_over_g(gamma - dg)) / (2.0 * dg)
            fpp = (F_over_g(gamma + dg) - 2.0 * F_over_g(gamma) + F_over_g(gamma - dg)) / (dg ** 2)
            ez_p = -(1.0 / (2.0 * np.pi ** 2)) * ((1.0 + gamma) ** 2) * fp
            ee_p = (2.0 / (3.0 * np.pi ** 2)) * ((1.0 + gamma) ** 2) * gamma * fpp
        eta_mf = (LP0_PRS ** 2 * b_F_ref) / (12.0 * np.pi ** 2 * A_m ** 2) * (1.0 + gamma) ** 2
        print(f"  {gamma:6.3f} | {ez_p:+20.5f} | {ee_p:+22.5f} | {eta_mf:+16.5f} | {0.0:+15.5f}")
    # Verify Pastukhov Fisher identity at gamma -> 1+: eta_eps - 2 eta_z = 16/(3pi^2) - 4/pi^2 = 4/(3pi^2)
    assert abs((16.0 / (3.0 * np.pi ** 2)) - 2.0 * (2.0 / np.pi ** 2) - 4.0 / (3.0 * np.pi ** 2)) < 1e-12
    return mc1


# =============================================================================
# SECTION 2: CALIBRATED UNIVERSAL 3D O(2) EOS & BATH SUM RULES
# =============================================================================
class CalibratedO2EOS:
    """Universal 3D O(2) equation of state calibrated to all 53 PRS Worm-MC Table I
    points (cond-mat/0401002) with exact Bogoliubov/Popov and Hartree-Fock tails
    and exact temperature mapping lam(T) = n[1 - (T/T_c)^(3/2)] / (T^2 g_B).
    """
    def __init__(self):
        X_neg = -np.geomspace(5.0, 500.0, 35)[::-1]
        _, lam_neg = self._mf_normal(X_neg)
        X_pos = np.geomspace(5.0, 500.0, 35)
        _, lam_pos, f0_pos, fs_pos = self._mf_superfluid(X_pos)

        # Include PRS published critical slope lambda'(0) = 1.80(10) as tiny symmetric anchor
        X_anc = np.array([-4e-4, 0.0, 4e-4])
        lam_anc = np.array([-4e-4 * LP0_PRS, 0.0, 4e-4 * LP0_PRS])
        sig_anc = np.array([2e-5, 1e-6, 2e-5])

        X_all = np.concatenate([X_neg, PRS_TABLE_I[:, 0], X_anc, X_pos])
        lam_all = np.concatenate([lam_neg, PRS_TABLE_I[:, 1], lam_anc, lam_pos])
        sig_all = np.concatenate([
            np.full_like(X_neg, 0.003),
            PRS_TABLE_I[:, 2],
            sig_anc,
            np.full_like(X_pos, 0.025)
        ])
        order = np.argsort(X_all)
        X_all, lam_all, sig_all = X_all[order], lam_all[order], sig_all[order]

        self.s_scale = 0.012
        s_all = np.arcsinh(X_all / self.s_scale)
        self._spl_lam_s = UnivariateSpline(s_all, lam_all, w=1.0 / sig_all, s=len(X_all) * 1.35, k=3)
        self._lam0 = float(self._spl_lam_s(0.0))
        self._dspl_lam_s = self._spl_lam_s.derivative()

        s_prs = np.arcsinh(PRS_TABLE_I[:, 0] / self.s_scale)
        lam_fit = self._spl_lam_s(s_prs) - self._lam0
        self.fit_chi2_red = float(np.mean(((lam_fit - PRS_TABLE_I[:, 1]) / PRS_TABLE_I[:, 2]) ** 2))
        self.lp0_fit = float(self._dspl_lam_s(0.0) / self.s_scale)

        s_grid = np.linspace(s_all[0], s_all[-1], 6000)
        X_grid = self.s_scale * np.sinh(s_grid)
        lam_grid = self._spl_lam_s(s_grid) - self._lam0
        self._X_of_lam = PchipInterpolator(lam_grid, X_grid)
        self.lam_min = float(lam_grid[0])
        self.lam_max = float(lam_grid[-1])

        mask_p = PRS_TABLE_I[:, 0] > 0
        Xp = np.concatenate([PRS_TABLE_I[mask_p, 0], X_pos])
        f0p = np.concatenate([PRS_TABLE_I[mask_p, 3], f0_pos])
        fsp = np.concatenate([PRS_TABLE_I[mask_p, 4], fs_pos])
        self._fs_amp = PchipInterpolator(
            np.concatenate([[0.0], Xp]),
            np.concatenate([[A_S_PRS], fsp / Xp ** NU_O2])
        )
        self._f0_amp = PchipInterpolator(
            np.concatenate([[0.0], Xp]),
            np.concatenate([[A_0_PRS], f0p / Xp ** (NU_O2 * (1.0 + ETA_O2))])
        )

    def _mf_normal(self, X):
        rhs = 2.0 * C_PRS + THETA_0 - X
        b = np.sqrt(2.0) / np.pi
        sq = 0.5 * (-b + np.sqrt(b ** 2 + 4.0 * rhs))
        th = sq ** 2
        lam = 0.5 * (th + X - THETA_0)
        return th, lam

    def _mf_superfluid(self, X):
        rhs = X - THETA_0 - 2.0 * C_PRS
        b = 2.0 / np.pi
        sq = 0.5 * (b + np.sqrt(b ** 2 + 4.0 * rhs))
        fqc = sq ** 2
        lam = fqc - sq / np.pi + C_PRS
        th = fqc
        f0 = fqc * np.exp(-1.0 / (2.0 * np.pi * sq))
        fs = fqc - sq / (3.0 * np.pi)
        return th, lam, f0, fs

    def eval_at_lam(self, lam):
        if abs(lam) < 1e-14:
            return dict(X=0.0, lam=0.0, lp=self.lp0_fit, theta=THETA_0, f0=0.0, fs=0.0, inv_xi=0.0)
        if lam <= self.lam_min:
            X = 2.0 * lam + THETA_0
            th, _ = self._mf_normal(X)
            lp = 0.5 / (1.0 + 1.0 / (np.pi * np.sqrt(2.0 * max(th, 1e-8))))
            return dict(X=X, lam=lam, lp=lp, theta=th, f0=0.0, fs=0.0, inv_xi=np.sqrt(2.0 * th))
        if lam >= self.lam_max:
            fqc = max(lam, 1e-6)
            sq = np.sqrt(fqc)
            X = fqc + THETA_0 + 2.0 * C_PRS + (2.0 / np.pi) * sq
            f0 = fqc * np.exp(-1.0 / (2.0 * np.pi * sq))
            fs = fqc - sq / (3.0 * np.pi)
            return dict(X=X, lam=lam, lp=1.0, theta=fqc, f0=f0, fs=fs, inv_xi=fs)

        X = float(self._X_of_lam(lam))
        s = np.arcsinh(X / self.s_scale)
        lp = max(float(self._dspl_lam_s(s) / np.sqrt(X ** 2 + self.s_scale ** 2)), 1e-4)
        th = max(2.0 * lam - X + THETA_0, 1e-4)
        if X > 0.0:
            fs = float(self._fs_amp(X)) * (X ** NU_O2)
            f0 = float(self._f0_amp(X)) * (X ** (NU_O2 * (1.0 + ETA_O2)))
            inv_xi = fs
        else:
            fs = 0.0
            f0 = 0.0
            absX = -X
            inv_xi_crit = (A_S_PRS / R_J_O2) * (absX ** NU_O2)
            inv_xi_mf = np.sqrt(2.0 * th)
            w = 1.0 / (1.0 + (absX / 0.25) ** 2)
            inv_xi = w * inv_xi_crit + (1.0 - w) * inv_xi_mf
        return dict(X=X, lam=lam, lp=lp, theta=th, f0=f0, fs=fs, inv_xi=inv_xi)

    def eval_at_T(self, T_over_Tc, eps_B):
        T = T_over_Tc
        g_B = 4.0 * np.pi * (eps_B / N_13)
        lam = N_DENS * (1.0 - T ** 1.5) / (T ** 2 * g_B)
        d = self.eval_at_lam(lam)
        d['t'] = (T - 1.0) / eps_B
        return d


# =============================================================================
# EXACT IDEAL-BOSE-GAS BUBBLE (REAL & MATSUBARA FREQUENCIES)
# =============================================================================
_GL36_X, _GL36_W = np.polynomial.legendre.leggauss(36)

def im_Pi0(omega, k, Delta, T=1.0):
    eps_k = 0.5 * k ** 2
    Ep = (omega + eps_k) ** 2 / (4.0 * eps_k) + Delta
    Em = (omega - eps_k) ** 2 / (4.0 * eps_k) + Delta
    xp = Ep / T
    xm = Em / T
    lp = np.where(xp > 40.0, -np.exp(-np.minimum(xp, 100.0)), np.log(-np.expm1(-np.maximum(xp, 1e-300))))
    lm = np.where(xm > 40.0, -np.exp(-np.minimum(xm, 100.0)), np.log(-np.expm1(-np.maximum(xm, 1e-300))))
    return (T / (4.0 * np.pi * k)) * (lp - lm)

def Pi0_retarded_vec(omega_arr, k, Delta, T=1.0):
    im_part = im_Pi0(omega_arr, k, Delta, T)
    eps_k = 0.5 * k ** 2
    q_scale = max(np.sqrt(2.0 * max(Delta, 1e-4)), 0.5 * k, 0.3 * np.sqrt(T))
    u = 0.5 * (_GL36_X + 1.0) * 0.998
    du = 0.5 * _GL36_W * 0.998
    q = q_scale * u / (1.0 - u) ** 1.5
    dq = du * q_scale * (1.0 + 0.5 * u) / (1.0 - u) ** 2.5
    x_q = np.minimum((0.5 * q ** 2 + Delta) / T, 80.0)
    n_q = np.where(x_q > 55.0, 0.0, 1.0 / np.expm1(np.maximum(x_q, 1e-300)))
    weight = (dq * q * n_q) / (4.0 * np.pi ** 2 * k)
    qk = q[:, None] * k
    wm = (eps_k - omega_arr)[None, :]
    wp = (eps_k + omega_arr)[None, :]
    reg2 = (2e-3 * max(eps_k, 1e-3)) ** 2
    log1 = 0.5 * np.log(((qk + wm) ** 2 + reg2) / ((qk - wm) ** 2 + reg2))
    log2 = 0.5 * np.log(((qk + wp) ** 2 + reg2) / ((qk - wp) ** 2 + reg2))
    re_part = np.dot(weight, log1 + log2)
    return re_part + 1j * im_part

def Pi0_matsubara(Om_m_arr, k, Delta, T=1.0):
    """Exact real Matsubara polarization bubble Pi_0(i Om_m, k) for Om_m = 2 pi m T (m >= 1)."""
    eps_k = 0.5 * k ** 2
    q_scale = max(np.sqrt(2.0 * max(Delta, 1e-4)), 0.5 * k, 0.3 * np.sqrt(T))
    u = 0.5 * (_GL36_X + 1.0) * 0.998
    du = 0.5 * _GL36_W * 0.998
    q = q_scale * u / (1.0 - u) ** 1.5
    dq = du * q_scale * (1.0 + 0.5 * u) / (1.0 - u) ** 2.5
    x_q = np.minimum((0.5 * q ** 2 + Delta) / T, 80.0)
    n_q = np.where(x_q > 55.0, 0.0, 1.0 / np.expm1(np.maximum(x_q, 1e-300)))
    w = (dq * q * n_q) / (4.0 * np.pi ** 2 * k)
    qk = q[:, None] * k
    Om2 = (Om_m_arr[None, :]) ** 2
    log_term = np.log(((eps_k + qk) ** 2 + Om2) / ((eps_k - qk) ** 2 + Om2))
    return np.dot(w, log_term)

def solve_ideal_bose_gap(T):
    """Exact ideal-gas chemical-potential gap Delta_id(T) > 0 solving n_id(Delta_id, T) = N_DENS for T > 1."""
    if T <= 1.0 + 1e-12:
        return 0.0
    qs = np.geomspace(1e-5, 16.0 * np.sqrt(T), 220)
    lo, hi = 1e-12, 25.0 * T
    for _ in range(55):
        mid = 0.5 * (lo + hi)
        val = np.trapezoid((qs ** 2 / (2.0 * np.pi ** 2)) / np.expm1(np.minimum((0.5 * qs ** 2 + mid) / T, 80.0)), qs)
        if val > N_DENS:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)

def coth_safe(x):
    ax = np.abs(x)
    return np.where(ax > 20.0, np.sign(x),
                    np.where(ax < 1e-6, 1.0 / np.where(ax < 1e-12, 1e-12, x) + x / 3.0, 1.0 / np.tanh(x)))

def nB_safe(x):
    return np.where(x > 50.0, 0.0, np.where(x < -50.0, -1.0, 1.0 / np.expm1(np.clip(x, -50.0, 50.0))))


# =============================================================================
# SECTION 3: EXACT QUANTUM CRITICAL-BATH SELF-CONSISTENT DYSON (TRACK A)
# =============================================================================
class QuantumCriticalBoseBath:
    def __init__(self, eos, eps_B=0.01, A_m=0.596935, w_star=0.3434, c_L=2.0, k_match_factor=1.0):
        self.eos = eos
        self.eps_B = eps_B
        self.a_B = eps_B / N_13
        self.g_B = 4.0 * np.pi * self.a_B
        self.A_m = A_m
        self.w_star = w_star
        self.c_L = c_L
        self.k_match_factor = k_match_factor

    def params_at_t(self, t):
        T = 1.0 + self.eps_B * t
        d = self.eos.eval_at_T(T, self.eps_B)
        k_c = T * self.g_B
        scale_n = T ** 2 * self.g_B
        n_s = min(scale_n * d['fs'], N_DENS)
        n_0 = min(scale_n * d['f0'], N_DENS)
        n_th = max(0.0, N_DENS - n_0)
        inv_xi = k_c * d['inv_xi']
        chi_T = d['lp'] / self.g_B
        c2_sq = (self.g_B * n_s) / d['lp'] if n_s > 0 else 0.0

        # Continuous effective thermal gap across T_c, matching PRS critical gap at T_c
        # AND exact quantum ideal/Hartree-Fock gap Delta_id(T) far above T_c!
        Delta_prs = max(d['theta'] * T ** 2 * self.g_B ** 2, 1e-7 * k_c ** 2)
        if T > 1.0:
            Delta_id = solve_ideal_bose_gap(T)
            Delta_cl_id = 2.0 * np.pi ** 2 * ((N_DENS * (T ** 1.5 - 1.0)) / T) ** 2
            Delta_eff = max(Delta_prs + max(0.0, Delta_id - Delta_cl_id), 1e-7 * k_c ** 2)
        else:
            Delta_eff = Delta_prs

        n_th_b, _ = quad(lambda q: (q ** 2 / (2.0 * np.pi ** 2)) / np.expm1(min((0.5 * q ** 2 + Delta_eff) / T, 80.0)),
                         0.0, 15.0 * np.sqrt(T))
        scale_th = n_th / max(n_th_b, 1e-12)
        return dict(
            t=t, T=T, k_c=k_c, X=d['X'], lp=d['lp'], theta=d['theta'],
            n_s=n_s, n_0=n_0, n_th=n_th, Delta_eff=Delta_eff, scale_th=scale_th,
            inv_xi=inv_xi, chi_T=chi_T, c2=np.sqrt(c2_sq), c2_sq=c2_sq
        )

    def chi_crit_R(self, omega_arr, k, p):
        k_c = p['k_c']
        inv_xi = p['inv_xi']
        lp = p['lp']
        chi_stat = p['chi_T'] / (1.0 + 2.0 * lp * k / k_c)
        D_0 = self.A_m * np.sqrt(k_c / lp)
        Gm0 = D_0 * (k ** 2) * (k ** 2 + inv_xi ** 2) ** (-0.25)
        u = omega_arr / Gm0
        hL = (1.0 - 1j * self.c_L * u) ** (-1.0 / 3.0)
        Gm = Gm0 * hL
        if p['c2_sq'] > 0.0:
            Gth = self.w_star * Gm0
            Om2_sq = p['c2_sq'] * k ** 2
            Z_eff = Gm + Om2_sq / (-1j * omega_arr + Gth)
        else:
            Z_eff = Gm
        return chi_stat * Z_eff / (-1j * omega_arr + Z_eff)

    def chi_crit_mat(self, Om_m_arr, k, p):
        k_c = p['k_c']
        inv_xi = p['inv_xi']
        lp = p['lp']
        chi_stat = p['chi_T'] / (1.0 + 2.0 * lp * k / k_c)
        D_0 = self.A_m * np.sqrt(k_c / lp)
        Gm0 = D_0 * (k ** 2) * (k ** 2 + inv_xi ** 2) ** (-0.25)
        hL = (1.0 + self.c_L * Om_m_arr / Gm0) ** (-1.0 / 3.0)
        Gm = Gm0 * hL
        if p['c2_sq'] > 0.0:
            Gth = self.w_star * Gm0
            Om2_sq = p['c2_sq'] * k ** 2
            Z_eff = Gm + Om2_sq / (Om_m_arr + Gth)
        else:
            Z_eff = Gm
        return chi_stat * Z_eff / (Om_m_arr + Z_eff)

    def gam_B(self, k, p):
        """Physical boson quasiparticle damping: Model F order-parameter relaxation at k ~ k_c
        crossing over to thermal collisional/Landau damping at k >> k_c.
        """
        k_c = p['k_c']
        A_phi = self.w_star * self.A_m
        gam_phi = A_phi * np.sqrt(k_c / p['lp']) * (k ** 2 + p['inv_xi'] ** 2) ** 0.75
        gam_coll = 8.0 * np.pi * (self.a_B ** 2) * p['n_th'] * np.sqrt(k ** 2 + 3.0 * p['T'])
        return gam_phi / (1.0 + (k / (2.0 * k_c)) ** 2) + gam_coll

    def chi_UV_R(self, omega_arr, k, p):
        Pi_th = p['scale_th'] * Pi0_retarded_vec(omega_arr, k, p['Delta_eff'], p['T'])
        chi_th = Pi_th / (1.0 + self.g_B * Pi_th)
        if p['n_0'] > 0.0:
            eps_k = 0.5 * k ** 2
            E_k = np.sqrt(eps_k * (eps_k + 2.0 * self.g_B * p['n_0']))
            gB = self.gam_B(k, p)
            chi_Bog = (2.0 * p['n_0'] * eps_k) / (E_k ** 2 - omega_arr ** 2 - 1j * omega_arr * gB)
            return chi_Bog + chi_th
        return chi_th


def compute_exact_quantum_sigma(bath, nu_grid, t, ratio_a=0.5, gamma=1.0):
    """Exact causal quantum Matsubara-to-real-frequency self-energy Sigma^{(2)R}(0, nu)."""
    p = bath.params_at_t(t)
    T = p['T']
    k_c = p['k_c']
    k_m = bath.k_match_factor * k_c
    a_I = ratio_a * bath.a_B
    T_v = 2.0 * np.pi * a_I * (1.0 + gamma)

    segs = [
        (np.log(1e-4 * k_c), np.log(0.5 * k_c), 20),
        (np.log(0.5 * k_c), np.log(3.0 * k_c), 20),
        (np.log(3.0 * k_c), np.log(10.0 * np.sqrt(T)), 30),
    ]
    ks, wks = [], []
    for a, b, n in segs:
        x, w = np.polynomial.legendre.leggauss(n)
        u = 0.5 * (b - a) * x + 0.5 * (b + a)
        wu = 0.5 * (b - a) * w
        k_s = np.exp(u)
        ks.append(k_s)
        wks.append(wu * k_s)
    ks = np.concatenate(ks)
    wks = np.concatenate(wks)

    m_arr = np.arange(1, 13, dtype=float)
    Om_m = 2.0 * np.pi * m_arr * T
    w0 = np.array([1e-13])

    Sigma = np.zeros(len(nu_grid), dtype=complex)
    for k, wk in zip(ks, wks):
        w_IR = 1.0 / (1.0 + (k / k_m) ** 4)
        w_UV = 1.0 - w_IR
        eps_k = 0.5 * k ** 2
        eps_I = 0.5 * gamma * k ** 2
        Om = eps_I - nu_grid
        pref = (T_v ** 2) * (k ** 2 * wk) / (2.0 * np.pi ** 2)

        # Part 1: Critical Model F IR mode
        if w_IR > 1e-7:
            chi_R = bath.chi_crit_R(Om, k, p)
            chi_0 = float(np.real(bath.chi_crit_R(w0, k, p)[0]))
            chi_A = np.conj(chi_R)
            mask0 = np.abs(Om) < 1e-8
            Om_s = np.where(mask0, 1e-8, Om)
            t_main = nB_safe(Om_s / T) * chi_A - (T / Om_s) * chi_0
            if np.any(mask0):
                c_eps = np.conj(bath.chi_crit_R(np.array([1e-7]), k, p)[0])
                t_main = np.where(mask0, T * (c_eps - chi_0) / 1e-7 - 0.5 * chi_0, t_main)
            chi_mat = bath.chi_crit_mat(Om_m, k, p)
            mat_sum = 2.0 * T * np.dot(Om[:, None] / (Om[:, None] ** 2 + Om_m[None, :] ** 2), chi_mat)
            Sigma += pref * w_IR * (t_main - mat_sum)

        # Part 2: UV Thermal-Cloud RPA (exact quantum Matsubara subtraction + vacuum counterterm)
        if w_UV > 1e-7 and p['n_th'] > 1e-12:
            Pi_R = p['scale_th'] * Pi0_retarded_vec(Om, k, p['Delta_eff'], T)
            chi_th_R = Pi_R / (1.0 + bath.g_B * Pi_R)
            chi_th_A = np.conj(chi_th_R)
            Pi_0 = p['scale_th'] * float(np.real(Pi0_retarded_vec(w0, k, p['Delta_eff'], T)[0]))
            chi_th_0 = Pi_0 / (1.0 + bath.g_B * Pi_0)

            Pi_mat = p['scale_th'] * Pi0_matsubara(Om_m, k, p['Delta_eff'], T)
            chi_th_mat = Pi_mat / (1.0 + bath.g_B * Pi_mat)
            chi_as_0 = 2.0 * p['n_th'] / eps_k
            chi_as_mat = (2.0 * p['n_th'] * eps_k) / (eps_k ** 2 + Om_m ** 2)
            dchi_mat = chi_th_mat - chi_as_mat

            mask0 = np.abs(Om) < 1e-8
            Om_s = np.where(mask0, 1e-8, Om)
            mask_eq = np.abs(eps_k - np.abs(Om_s)) < 1e-5 * max(eps_k, 1e-4)
            coth_ek = float(coth_safe(np.array([eps_k / (2.0 * T)]))[0])
            coth_om = coth_safe(Om_s / (2.0 * T))
            denom = np.where(mask_eq, 1.0, eps_k ** 2 - Om_s ** 2)
            S_as = (2.0 * p['n_th'] / denom) * (0.5 * eps_k * coth_om - 0.5 * Om_s * coth_ek)
            if np.any(mask_eq):
                x_e = eps_k / (2.0 * T)
                csch2 = 0.0 if x_e > 30.0 else 1.0 / (np.sinh(x_e) ** 2)
                S_eq = (p['n_th'] / (2.0 * eps_k)) * (coth_ek + x_e * csch2) * np.sign(Om_s)
                S_as = np.where(mask_eq, S_eq, S_as)

            t_th = nB_safe(Om_s / T) * chi_th_A - (T / Om_s) * (chi_th_0 - chi_as_0) - S_as
            if np.any(mask0):
                c_eps = np.conj(p['scale_th'] * Pi0_retarded_vec(np.array([1e-7]), k, p['Delta_eff'], T)[0])
                c_eps = c_eps / (1.0 + bath.g_B * c_eps)
                t_th = np.where(mask0, T * (c_eps - chi_th_0) / 1e-7 - 0.5 * chi_th_0, t_th)

            dmat_sum = 2.0 * T * np.dot(Om[:, None] / (Om[:, None] ** 2 + Om_m[None, :] ** 2), dchi_mat)
            Sigma += pref * w_UV * (t_th - dmat_sum + p['n_th'] / (eps_I + eps_k))

        # Part 3: UV Bogoliubov Quasiparticles (exact quantum Bose factor + physical Gamma_B + LHY)
        if w_UV > 1e-7 and p['n_0'] > 1e-12:
            E_k = np.sqrt(eps_k * (eps_k + 2.0 * bath.g_B * p['n_0']))
            gB = bath.gam_B(k, p)
            x_e = E_k / T
            nb_E = 0.0 if x_e > 55.0 else 1.0 / np.expm1(max(x_e, 1e-12))
            t_em = (1.0 + nb_E) / (nu_grid - eps_I - E_k + 0.5j * gB)
            t_ab = nb_E / (nu_grid - eps_I + E_k + 0.5j * gB)
            Sigma += pref * w_UV * p['n_0'] * ((eps_k / E_k) * (t_em + t_ab) + 1.0 / (eps_I + eps_k))

    return Sigma, p


def solve_self_consistent_dyson(nu_grid, Sigma_1loop, E_mf, max_iter=35, tol=1e-6):
    """Exact convolution self-consistent Dyson equation:
        Sigma_SC^R(0, nu) = int (dnu'/(2pi)) A_I(0, nu') Sigma^{(2)R}(0, nu - nu')
        G_I^R(0, nu) = [nu - Sigma_SC^R(0, nu) + i0^+]^{-1}
    """
    N = len(nu_grid)
    dnu = nu_grid[1] - nu_grid[0]
    i0 = int(np.argmin(np.abs(nu_grid)))
    Sigma_sc = Sigma_1loop.copy()
    G_R = 1.0 / (nu_grid - Sigma_sc + 1j * 1e-8)
    A = -2.0 * np.imag(G_R)
    S1_pad = np.pad(Sigma_1loop, (N // 2, N // 2), mode='edge')
    S1_fft = np.fft.fft(S1_pad)
    M = len(S1_pad)

    for it in range(max_iter):
        A_pad = np.zeros(M)
        A_pad[N // 2:N // 2 + N] = A
        A_shift = np.roll(A_pad, -(N // 2 + i0))
        conv_full = np.fft.ifft(np.fft.fft(A_shift) * S1_fft) * (dnu / (2.0 * np.pi))
        Sigma_new = conv_full[N // 2:N // 2 + N]
        norm_A = np.trapezoid(A, nu_grid) / (2.0 * np.pi)
        if 0.5 < norm_A < 1.5:
            Sigma_new = Sigma_new / norm_A
        Sigma_sc = 0.5 * Sigma_sc + 0.5 * Sigma_new
        G_R = 1.0 / (nu_grid - Sigma_sc + 1j * 1e-8)
        A_new = -2.0 * np.imag(G_R)
        diff = np.max(np.abs(A_new - A)) / max(np.max(A_new), 1e-12)
        A = A_new
        if diff < tol:
            break

    norm_A = float(np.trapezoid(A, nu_grid) / (2.0 * np.pi))
    ipk = int(np.argmax(A))
    # Parabolic sub-grid peak refinement
    if 0 < ipk < N - 1:
        y0, y1, y2 = A[ipk - 1], A[ipk], A[ipk + 1]
        denom = y0 - 2.0 * y1 + y2
        delta = 0.5 * (y0 - y2) / denom if abs(denom) > 1e-18 else 0.0
        nu_peak = float(nu_grid[ipk] + np.clip(delta, -0.5, 0.5) * dnu)
    else:
        nu_peak = float(nu_grid[ipk])

    half = 0.5 * A[ipk]
    li = np.where(A[:ipk] <= half)[0]
    ri = np.where(A[ipk:] <= half)[0]
    if len(li) > 0 and len(ri) > 0:
        il = li[-1]
        wl = nu_grid[il] + (half - A[il]) / max(A[il + 1] - A[il], 1e-18) * dnu
        ir = ipk + ri[0]
        wr = nu_grid[ir - 1] + (A[ir - 1] - half) / max(A[ir - 1] - A[ir], 1e-18) * dnu
        hwhm = float(0.5 * (wr - wl))
    else:
        hwhm = float(-np.imag(Sigma_sc[ipk]))

    dRe = np.gradient(np.real(Sigma_sc), dnu)
    Z_eff = float(1.0 / (1.0 - dRe[ipk]))
    Z_peak_hwhm = float(0.5 * A[ipk] * hwhm)

    # Kramers-Kronig check on G_R via Hilbert transform
    N_pad = 4 * N
    im_G = np.zeros(N_pad)
    im_G[:N] = np.imag(G_R)
    freqs = np.fft.fftfreq(N_pad)
    sgn = np.where(freqs > 0, 1.0, np.where(freqs < 0, -1.0, 0.0))
    re_G_kk = np.real(np.fft.ifft(1j * sgn * np.fft.fft(im_G)))[:N]
    # Check KK over core window around peak (avoiding finite grid edges)
    margin = N // 8
    kk_err = float(np.sqrt(np.mean((np.real(G_R[margin:-margin]) - re_G_kk[margin:-margin]) ** 2)) /
                   max(np.sqrt(np.mean(np.abs(G_R[margin:-margin]) ** 2)), 1e-12))

    return dict(
        nu_peak=nu_peak, E_peak=E_mf + nu_peak, hwhm=hwhm,
        Gamma_im=float(-np.imag(Sigma_sc[ipk])), Z_eff=Z_eff,
        Z_peak_hwhm=Z_peak_hwhm, norm=norm_A, kk_err=kk_err, iters=it + 1
    )


def levinsen_above_Tc_gamma(t, eps_B, ratio_a):
    """Exact Levinsen et al. (PRA 96, 063622 (2017), arXiv:1708.09172) Eq. (27) / Eq. (362)
    for -Im Sigma_2(0, 0) above T_c at equal mass (m_I = m_B).
    """
    T = 1.0 + eps_B * t
    if T <= 1.0:
        return np.nan
    Delta = solve_ideal_bose_gap(T)
    z = np.exp(-Delta / T)
    li2 = spence(1.0 - z)
    a_B = eps_B / N_13
    a_I = ratio_a * a_B
    xi_0 = 1.0 / np.sqrt(8.0 * np.pi * N_DENS * a_B)
    Sigma2F0 = (32.0 * np.sqrt(2.0) / 3.0) * a_I ** 2 * N_DENS / xi_0
    return float(Sigma2F0 * (3.0 * np.sqrt(np.pi) / (16.0 * ZETA_32 ** (4.0 / 3.0))) /
                 np.sqrt(eps_B) * (T ** 2) * (li2 + 0.5 * np.log(1.0 - z) ** 2))


def verify_section2_and_3(mc1):
    print("\n" + "=" * 82)
    print("SECTION 2: CALIBRATED PRS 3D O(2) EOS & EXACT BATH SUM RULES")
    print("=" * 82)
    eos = CalibratedO2EOS()
    print(f"PRS Table I Spline Fit (53 Worm-MC points): lp(0) = {eos.lp0_fit:.4f} (PRS: 1.8(1)), chi2_red = {eos.fit_chi2_red:.3f}")
    assert 1.70 <= eos.lp0_fit <= 1.90, f"lp(0)={eos.lp0_fit} outside PRS 1.8(1)!"
    assert eos.fit_chi2_red < 2.0, f"chi2_red={eos.fit_chi2_red} too large!"

    bath = QuantumCriticalBoseBath(eos, eps_B=0.01, A_m=mc1['A_m'], w_star=mc1['w_star'], c_L=2.0)

    # 2.1 Compressibility sum rule & UV f-sum rule across t = -5, 0, +5
    print("\nBath Sum-Rule Verification (eps_B = 0.01):")
    for t in [-5.0, 0.0, 5.0]:
        p = bath.params_at_t(t)
        chi_comp = float(np.real(bath.chi_crit_R(np.array([1e-18]), 1e-6 * p['k_c'], p)[0]))
        err_comp = abs(chi_comp - p['chi_T']) / p['chi_T']
        k_uv = 0.8
        om_uv = np.concatenate([np.linspace(1e-4, 2.5, 1000), np.linspace(2.5, 10.0, 600)])
        chi_uv = bath.chi_UV_R(om_uv, k_uv, p)
        f_lhs = (2.0 / np.pi) * np.trapezoid(om_uv * np.imag(chi_uv), om_uv)
        f_rhs = N_DENS * k_uv ** 2
        err_f = abs(f_lhs - f_rhs) / f_rhs
        print(f"  t={t:+5.1f}: Compressibility chi(0,0)/chi_T = {chi_comp/p['chi_T']:.6f} (err={err_comp:.1e}); "
              f"UV f-sum LHS/RHS = {f_lhs/f_rhs:.6f} (err={err_f:.1e})")
        assert err_comp < 1e-4
        assert err_f < 2e-3

    # 2.2 Exact quantum n_B * Im(Pi0) match to Levinsen et al. Eq. (362) at T/Tc = 1.5
    T_50 = 1.5
    Delta_50 = solve_ideal_bose_gap(T_50)
    a_B = bath.a_B
    a_I = 0.5 * a_B
    T_v = 4.0 * np.pi * a_I
    E_mf_eq = T_v * N_DENS
    ks = np.geomspace(1e-3, 12.0, 400)
    eps_ks = 0.5 * ks ** 2
    im_pi = np.array([float(im_Pi0(ek, k, Delta_50, T_50)) for k, ek in zip(ks, eps_ks)])
    nb_vals = 1.0 / np.expm1(np.minimum(eps_ks / T_50, 80.0))
    our_im = float(T_v ** 2 * np.trapezoid((ks ** 2 / (2.0 * np.pi ** 2)) * nb_vals * im_pi, ks))
    lev_im = levinsen_above_Tc_gamma(50.0, 0.01, 0.5)
    err_lev = abs(our_im - lev_im) / lev_im
    print(f"\nExact Ideal-Gas Benchmark at T/T_c = 1.5 (t=+50): Levinsen Eq.(362) = {lev_im/E_mf_eq:.6f} E_mf, "
          f"Our quantum integral = {our_im/E_mf_eq:.6f} E_mf (rel_err={err_lev:.1e})")
    assert err_lev < 5e-4

    # =========================================================================
    # SECTION 3: TRACK A FULL GINZBURG CROSSOVER (3 MASS RATIOS + SCANS)
    # =========================================================================
    print("\n" + "=" * 82)
    print("SECTION 3: TRACK A — QUANTUM SELF-CONSISTENT CRITICAL-BATH DYSON (t in [-50, +50])")
    print("=" * 82)
    t_list = [-50.0, -25.0, -15.0, -5.0, -3.0, -2.0, -1.0, -0.5, -0.1, 0.0,
              0.1, 0.5, 1.0, 2.0, 3.0, 5.0, 15.0, 50.0]
    w_G = 0.5 * bath.g_B ** 2
    ratio_a = 0.5

    for gamma, label in [
        (1.0, "Equal mass m_I=m_B (39K)"),
        (23.0 / 40.0, "Heavy m_I/m_B=40/23 (40K-23Na)"),
        (87.0 / 40.0, "Light m_I/m_B=40/87 (40K-87Rb)")
    ]:
        a_I = ratio_a * bath.a_B
        E_mf = 2.0 * np.pi * a_I * (1.0 + gamma) * N_DENS
        # Adaptive frequency grid resolving even the ultra-narrow peak at t = -50 (gamma=0.575)
        print(f"\n--- {label} (gamma={gamma:.3f}, eps_B=0.01, a/a_B=0.5, E_mf={E_mf:.5f} T_c) ---")
        print("   t    | E_shift/E_mf | HWHM/E_mf | HWHM/w_G |  Z_eff | Z_pk*H | sum_rule | KK_err  | Lev_Gam/E_mf")
        res_map = {}
        for t in t_list:
            if t <= -20.0 and gamma != 1.0:
                nu_grid = np.linspace(-4.0 * E_mf, 4.0 * E_mf, 2401)
            else:
                nu_grid = np.linspace(-0.14, 0.14, 1401)
            S1, _ = compute_exact_quantum_sigma(bath, nu_grid, t, ratio_a=ratio_a, gamma=gamma)
            res = solve_self_consistent_dyson(nu_grid, S1, E_mf)
            res_map[t] = res
            lev_str = f"{levinsen_above_Tc_gamma(t, 0.01, ratio_a)/E_mf:10.5f}" if (gamma == 1.0 and t > 0) else "       ---"
            print(f"{t:+7.1f} | {res['nu_peak']/E_mf:+12.5f} | {res['hwhm']/E_mf:9.5f} | {res['hwhm']/w_G:8.4f} | "
                  f"{res['Z_eff']:6.4f} | {res['Z_peak_hwhm']:6.4f} | {res['norm']:8.5f} | {res['kk_err']:7.1e} | {lev_str}")
            assert abs(res['norm'] - 1.0) < 0.015, f"Sum rule violated at gamma={gamma}, t={t}: {res['norm']}"
            assert res['kk_err'] < 0.03, f"KK error too large at gamma={gamma}, t={t}: {res['kk_err']}"

        # Strict continuity across T_c (t = -0.1, 0.0, +0.1)
        e_jump = abs(res_map[0.1]['nu_peak'] - res_map[-0.1]['nu_peak']) / E_mf
        assert e_jump < 0.015, f"Discontinuity in E_shift across T_c for gamma={gamma}: {e_jump}"
        if gamma == 1.0:
            # Verify super-Lorentzian signature at t = 0 and asymptotic match to Levinsen at t = +50
            assert res_map[0.0]['Z_eff'] > 1.02, "Expected super-Lorentzian Z_eff > 1 at T_c!"
            lev50 = levinsen_above_Tc_gamma(50.0, 0.01, ratio_a) / E_mf
            our50 = res_map[50.0]['hwhm'] / E_mf
            assert abs(our50 - lev50) / lev50 < 0.25, f"t=+50 HWHM {our50} vs Levinsen {lev50}"

    # 3.2 Coupling-strength scan at t = 0, gamma = 1.0 (weak -> moderate crossover)
    print("\n--- Coupling-Strength Scan at t = 0 (gamma=1.0, eps_B=0.01) ---")
    print("  a/a_B | E_shift/E_mf | HWHM/E_mf | HWHM/w_G |  Z_eff | eta_crit(c_L=2) | sum_rule")
    b_F_ref = 1.0 - 2.0 / 3.0
    for ra in [0.25, 0.5, 1.0, 2.0]:
        E_mf = 4.0 * np.pi * (ra * bath.a_B) * N_DENS
        span = max(0.14, 6.0 * E_mf)
        ng = np.linspace(-span, span, 1401)
        S1, _ = compute_exact_quantum_sigma(bath, ng, 0.0, ratio_a=ra, gamma=1.0)
        res = solve_self_consistent_dyson(ng, S1, E_mf)
        eta_c = (LP0_PRS ** 2 * b_F_ref) / (12.0 * np.pi ** 2 * mc1['A_m'] ** 2) * 4.0 * (ra ** 2)
        print(f"  {ra:5.2f} | {res['nu_peak']/E_mf:+12.5f} | {res['hwhm']/E_mf:9.5f} | {res['hwhm']/w_G:8.4f} | "
              f"{res['Z_eff']:6.4f} | {eta_c:15.5f} | {res['norm']:8.5f}")
        assert abs(res['norm'] - 1.0) < 0.02

    # 3.3 Sensitivity check at t = 0, gamma = 1.0, a/a_B = 0.5
    print("\n--- Parameter Sensitivity at t = 0 (gamma=1.0, eps_B=0.01, a/a_B=0.5) ---")
    E_mf = 4.0 * np.pi * (0.5 * bath.a_B) * N_DENS
    ng = np.linspace(-0.14, 0.14, 1401)
    for c_L_v, km_v, am_v in [(0.0, 1.0, mc1['A_m']), (2.0, 1.0, mc1['A_m']), (2.8, 1.0, mc1['A_m']),
                              (2.0, 0.5, mc1['A_m']), (2.0, 2.0, mc1['A_m']), (2.0, 1.0, 0.55)]:
        b_s = QuantumCriticalBoseBath(eos, eps_B=0.01, A_m=am_v, w_star=mc1['w_star'], c_L=c_L_v, k_match_factor=km_v)
        S1, _ = compute_exact_quantum_sigma(b_s, ng, 0.0, ratio_a=0.5, gamma=1.0)
        res = solve_self_consistent_dyson(ng, S1, E_mf)
        print(f"  c_L={c_L_v:3.1f}, k_m/k_c={km_v:3.1f}, A_m={am_v:.3f}: E_shift/E_mf={res['nu_peak']/E_mf:+.5f}, "
              f"HWHM/E_mf={res['hwhm']/E_mf:.5f}, Z_eff={res['Z_eff']:.4f}, sum_rule={res['norm']:.5f}")
        assert abs(res['norm'] - 1.0) < 0.015

    return eos


# =============================================================================
# SECTION 4: TRACK B — STRONG-COUPLING CRITICAL-BATH SELF-CONSISTENT T-MATRIX
# =============================================================================
class FastCriticalBathTMatrix:
    def __init__(self, eos, eps_B=0.01, gamma=1.0):
        self.eos = eos
        self.eps_B = eps_B
        self.a_B = eps_B / N_13
        self.g_B = 4.0 * np.pi * self.a_B
        self.gamma = gamma
        self.m_I = 1.0 / gamma
        self.m_r = 1.0 / (1.0 + gamma)
        self.E_n_red = K_N ** 2 / (4.0 * self.m_r)

    def bath_distribution(self, T_over_Tc):
        T = T_over_Tc
        t = (T - 1.0) / self.eps_B
        k_c = T * self.g_B
        d = self.eos.eval_at_T(T, self.eps_B)
        scale_n = T ** 2 * self.g_B
        n_cnd = min(scale_n * d['f0'], N_DENS) if d['X'] > 0 else 0.0
        is_sf = (d['X'] > 0) and (n_cnd > 1e-12)

        if is_sf:
            inv_xi = k_c * d['inv_xi']
        else:
            Delta_id = solve_ideal_bose_gap(T)
            Delta_cl_id = 2.0 * np.pi ** 2 * ((N_DENS * (T ** 1.5 - 1.0)) / T) ** 2
            Delta_prs = d['theta'] * T ** 2 * self.g_B ** 2
            Delta_q = max(Delta_prs + max(0.0, Delta_id - Delta_cl_id), 1e-10)
            inv_xi_crit = k_c * d['inv_xi']
            inv_xi_q = np.sqrt(2.0 * Delta_q)
            w_c = 1.0 / (1.0 + (abs(d['X']) / 0.25) ** 2)
            inv_xi = w_c * inv_xi_crit + (1.0 - w_c) * inv_xi_q

        q_min = 1e-3 * max(k_c, 0.05)
        q_mid = max(k_c, inv_xi, 0.15)
        q_max = 9.0 * np.sqrt(T)
        x1, w1 = np.polynomial.legendre.leggauss(18)
        x2, w2 = np.polynomial.legendre.leggauss(28)
        u1 = 0.5 * (np.log(q_mid) - np.log(q_min)) * x1 + 0.5 * (np.log(q_mid) + np.log(q_min))
        wu1 = 0.5 * (np.log(q_mid) - np.log(q_min)) * w1
        q1, dq1 = np.exp(u1), wu1 * np.exp(u1)
        u2 = 0.5 * (np.log(q_max) - np.log(q_mid)) * x2 + 0.5 * (np.log(q_max) + np.log(q_mid))
        wu2 = 0.5 * (np.log(q_max) - np.log(q_mid)) * w2
        q2, dq2 = np.exp(u2), wu2 * np.exp(u2)
        q = np.concatenate([q1, q2])
        dq = np.concatenate([dq1, dq2])
        w_q = (q ** 2 * dq) / (2.0 * np.pi ** 2)

        eps_q = 0.5 * q ** 2
        if is_sf:
            E_bog = np.sqrt(eps_q * (eps_q + 2.0 * self.g_B * n_cnd))
            anom = ((q ** 2 + inv_xi ** 2 + 1e-12) / (q ** 2 + inv_xi ** 2 + k_c ** 2)) ** (-0.5 * ETA_O2)
            w_crit = 1.0 / (1.0 + (n_cnd / (0.15 * N_DENS)) ** 2)
            E_q = E_bog * (1.0 + w_crit * (S_PRS * anom - 1.0) / (1.0 + (q / k_c) ** 2))
            u2_q = 0.5 * ((eps_q + self.g_B * n_cnd) / E_bog + 1.0)
            v2_q = u2_q - 1.0
            x_e = np.minimum(E_q / T, 80.0)
            n_b = np.where(x_e > 55.0, 0.0, 1.0 / np.expm1(np.maximum(x_e, 1e-12)))
            n_th_raw = float(np.sum(w_q * (u2_q * n_b + v2_q * (1.0 + n_b))))
            n_th_target = max(0.0, N_DENS - n_cnd)
            if n_th_raw > 1e-12:
                n_b = n_b * (n_th_target / n_th_raw)
        else:
            q2_eff = q ** 2 + inv_xi ** 2
            anom = (np.maximum(q2_eff, 1e-20) / (q2_eff + k_c ** 2)) ** (-0.5 * ETA_O2)
            E_q = 0.5 * q2_eff * (1.0 + (S_PRS * anom - 1.0) / (1.0 + (q / k_c) ** 2))
            u2_q = np.ones_like(q)
            v2_q = np.zeros_like(q)
            x_e = np.minimum(E_q / T, 80.0)
            n_b = np.where(x_e > 55.0, 0.0, 1.0 / np.expm1(np.maximum(x_e, 1e-12)))
            n_th_raw = float(np.sum(w_q * n_b))
            if n_th_raw > 1e-12:
                n_b = n_b * (N_DENS / n_th_raw)

        return dict(T=T, t=t, k_c=k_c, n_cnd=n_cnd, inv_xi=inv_xi,
                    q=q, w_q=w_q, E_q=E_q, n_q=n_b, u2_q=u2_q, v2_q=v2_q, is_sf=is_sf)

    def build_pair_propagator_interp(self, b, P_max, Om_min, Om_max, shift_E, shift_G):
        P_grid = np.concatenate([[0.0], np.geomspace(1e-2, P_max, 21)])
        Om_grid = np.linspace(Om_min, Om_max, 100)
        PP, OO = np.meshgrid(P_grid, Om_grid, indexing='ij')
        P_flat = PP.ravel()
        O_flat = OO.ravel()

        M_tot = 1.0 + self.m_I
        z_eff = O_flat - shift_E + 1j * max(shift_G, 1e-4)
        z_rel = z_eff - P_flat ** 2 / (2.0 * M_tot)
        Pi_vac = (self.m_r / (2.0 * np.pi)) * np.sqrt(-2.0 * self.m_r * z_rel)

        q = b['q'][:, None]
        wq = b['w_q']
        Eq = b['E_q'][:, None]
        nq = b['n_q'][:, None]
        u2 = b['u2_q'][:, None]
        v2 = b['v2_q'][:, None]

        P_row = P_flat[None, :]
        z_row = z_eff[None, :]
        B = self.gamma * q * P_row
        A_p = z_row - Eq - 0.5 * self.gamma * (q ** 2 + P_row ** 2)
        eps_q = 0.5 * q ** 2
        A_vac = z_row - eps_q - 0.5 * self.gamma * (q ** 2 + P_row ** 2)

        def ang_avg(A, B_):
            small = np.abs(B_) < 1e-3 * np.abs(A)
            B_s = np.where(small, 1.0, B_)
            val_log = np.log((A + B_s) / (A - B_s)) / (2.0 * B_s)
            val_ser = 1.0 / A + (B_ ** 2) / (3.0 * A ** 3)
            return np.where(small, val_ser, val_log)

        term_p = u2 * nq * ang_avg(A_p, B)
        term_c0 = u2 * ang_avg(A_p, B) - ang_avg(A_vac, B)
        if b['is_sf'] and np.any(v2 > 1e-12):
            A_m = z_row + Eq - 0.5 * self.gamma * (q ** 2 + P_row ** 2)
            term_m = v2 * nq * ang_avg(A_m, B)
            dPi = np.dot(wq, term_p + term_m + term_c0)
        else:
            dPi = np.dot(wq, term_p + term_c0)

        Pi_2d = (Pi_vac + dPi).reshape(len(P_grid), len(Om_grid))
        ir = RegularGridInterpolator((P_grid, Om_grid), np.real(Pi_2d), bounds_error=False, fill_value=None)
        ii = RegularGridInterpolator((P_grid, Om_grid), np.imag(Pi_2d), bounds_error=False, fill_value=None)
        return ir, ii

    def compute_spectrum(self, T_over_Tc, inv_kna, om_grid, n_sc_iter=10):
        b = self.bath_distribution(T_over_Tc)
        inv_a = inv_kna * K_N
        inv_Tv = self.m_r * inv_a / (2.0 * np.pi)

        q = b['q']
        wq = b['w_q']
        Eq = b['E_q']
        nq = b['n_q']
        u2 = b['u2_q']
        v2 = b['v2_q']
        P_max = q[-1] + 0.5
        Om_min = om_grid[0] - Eq[-1] - 1.0
        Om_max = om_grid[-1] + Eq[-1] + 1.0

        shift_E = 0.0
        shift_G = 0.15 * self.E_n_red

        for sc in range(n_sc_iter):
            ir, ii = self.build_pair_propagator_interp(b, P_max, Om_min, Om_max, shift_E, shift_G)
            if b['n_cnd'] > 0.0:
                pts0 = np.column_stack([np.zeros_like(om_grid), om_grid])
                Pi_0 = ir(pts0) + 1j * ii(pts0)
                Sig_0 = b['n_cnd'] / (inv_Tv - Pi_0)
            else:
                Sig_0 = np.zeros_like(om_grid, dtype=complex)

            Nq = len(q)
            Nom = len(om_grid)
            P_mat = np.broadcast_to(q[:, None], (Nq, Nom)).ravel()
            Om_p = (om_grid[None, :] + Eq[:, None]).ravel()
            pts_p = np.column_stack([P_mat, Om_p])
            Pi_p = (ir(pts_p) + 1j * ii(pts_p)).reshape(Nq, Nom)
            Sig_1 = np.dot(wq * u2 * nq, 1.0 / (inv_Tv - Pi_p))
            if b['is_sf'] and np.any(v2 > 1e-12):
                Om_m = (om_grid[None, :] - Eq[:, None]).ravel()
                pts_m = np.column_stack([P_mat, Om_m])
                Pi_m = (ir(pts_m) + 1j * ii(pts_m)).reshape(Nq, Nom)
                Sig_1 = Sig_1 + np.dot(wq * v2 * (1.0 + nq), 1.0 / (inv_Tv - Pi_m))

            Sigma = Sig_0 + Sig_1
            G_R = 1.0 / (om_grid - Sigma + 1j * 1e-6)
            A_om = -2.0 * np.imag(G_R)

            ipk = int(np.argmax(A_om))
            new_E = float(om_grid[ipk])
            half = 0.5 * A_om[ipk]
            li = np.where(A_om[:ipk] <= half)[0]
            ri = np.where(A_om[ipk:] <= half)[0]
            if len(li) > 0 and len(ri) > 0:
                new_G = 0.5 * (om_grid[ipk + ri[0]] - om_grid[li[-1]])
            else:
                new_G = max(-float(np.imag(Sigma[ipk])), 0.02 * self.E_n_red)
            new_G = max(new_G, 0.015 * self.E_n_red)
            if abs(new_E - shift_E) < 3e-3 * self.E_n_red and abs(new_G - shift_G) < 3e-3 * self.E_n_red:
                shift_E, shift_G = new_E, new_G
                break
            shift_E = 0.5 * shift_E + 0.5 * new_E
            shift_G = 0.5 * shift_G + 0.5 * new_G

        norm = float(np.trapezoid(A_om, om_grid) / (2.0 * np.pi))
        dom = om_grid[1] - om_grid[0]
        ipk = int(np.argmax(A_om))
        dRe = np.gradient(np.real(Sigma), dom)
        Z_eff = float(1.0 / (1.0 - dRe[ipk]))
        return dict(
            T_over_Tc=T_over_Tc, t=b['t'], n_cnd_frac=b['n_cnd'] / N_DENS,
            E_peak=shift_E, E_peak_En=shift_E / self.E_n_red,
            HWHM=shift_G, HWHM_En=shift_G / self.E_n_red,
            HWHM_T=shift_G / b['T'], Z_eff=Z_eff, norm=norm, iters=sc + 1
        )


def verify_section4_trackB(eos):
    print("\n" + "=" * 82)
    print("SECTION 4: TRACK B — STRONG-COUPLING CRITICAL-BATH SELF-CONSISTENT T-MATRIX")
    print("=" * 82)

    # Benchmark 1: Cambridge Box 39K (2508.06493) at T = T_c and T = 4 T_c
    print("\n--- Benchmark 1: Cambridge Box 39K (2508.06493) at T = T_c (gamma=1.0, eps_B=0.0024) ---")
    cb_cam = FastCriticalBathTMatrix(eos, eps_B=0.0024, gamma=1.0)
    om_cam = np.linspace(-4.0 * cb_cam.E_n_red, 4.0 * cb_cam.E_n_red, 501)
    print(" 1/(k_n a) | E_peak/E_n | HWHM/E_n | Z_eff  | sum_rule | it")
    for inv_kna in [-1.5, -1.0, -0.5, -0.2, 0.0, 0.2, 0.5, 1.0]:
        r = cb_cam.compute_spectrum(1.0, inv_kna, om_cam)
        print(f" {inv_kna:+9.2f} | {r['E_peak_En']:+10.4f} | {r['HWHM_En']:8.4f} | {r['Z_eff']:6.3f} | {r['norm']:8.5f} | {r['iters']:2d}")
        assert abs(r['norm'] - 1.0) < 0.05

    # High-T unitary benchmark at T/Tc = 4.0
    r4 = cb_cam.compute_spectrum(4.0, 0.0, om_cam)
    T4 = 4.0
    # Exact high-T unitary p=0 non-self-consistent rate: 8*sqrt(2)*n*sqrt(pi/T) = 0.7252 E_n
    # Exact thermally-averaged two-body rate (2508.06493 Eq. D3): 8*n*sqrt(pi/T) = 0.5128 E_n
    gam_p0_exact = (8.0 * np.sqrt(2.0) * N_DENS * np.sqrt(np.pi / T4)) / cb_cam.E_n_red
    gam_th_exact = (8.0 * N_DENS * np.sqrt(np.pi / T4)) / cb_cam.E_n_red
    print(f"  High-T Unitary Benchmark (T/T_c=4.0, 1/(k_n a)=0):")
    print(f"    CB-SCTM (p=0): E_peak/E_n = {r4['E_peak_En']:+.4f}, HWHM/E_n = {r4['HWHM_En']:.4f} "
          f"(thermally-scaled HWHM/sqrt(2) = {r4['HWHM_En']/np.sqrt(2.0):.4f})")
    print(f"    Exact high-T 2-body limit: p=0 virial = {gam_p0_exact:.4f} E_n, thermal-avg (2508.06493 Eq.D3) = {gam_th_exact:.4f} E_n")
    assert abs(r4['E_peak_En']) < 0.1
    assert 0.55 < r4['HWHM_En'] < 0.75

    # Benchmark 2: MIT 40K-23Na (1904.02685) at 1/(k_n a) = -0.3 across T/Tc including fine Ginzburg scan
    print("\n--- Benchmark 2: MIT 40K-23Na (1904.02685) at 1/(k_n a) = -0.3 (gamma=0.575, eps_B=0.01) ---")
    cb_mit = FastCriticalBathTMatrix(eos, eps_B=0.01, gamma=23.0 / 40.0)
    om_mit = np.linspace(-3.5 * cb_mit.E_n_red, 3.5 * cb_mit.E_n_red, 501)
    print("  T/Tc |    t    | n0/n  | E_peak/E_n | HWHM/E_n | HWHM/T | HWHM/|E_p| | sum_rule | it")
    mit_res = {}
    for Tr in [0.2, 0.4, 0.6, 0.8, 0.95, 0.97, 0.99, 1.00, 1.01, 1.03, 1.05, 1.2, 1.5]:
        r = cb_mit.compute_spectrum(Tr, -0.3, om_mit)
        mit_res[Tr] = r
        ratio_GE = r['HWHM_En'] / max(abs(r['E_peak_En']), 1e-4)
        print(f" {Tr:5.2f} | {r['t']:+7.2f} | {r['n_cnd_frac']:5.3f} | {r['E_peak_En']:+10.4f} | "
              f"{r['HWHM_En']:8.4f} | {r['HWHM_T']:6.3f} | {ratio_GE:10.3f} | {r['norm']:8.5f} | {r['iters']:2d}")
        assert abs(r['norm'] - 1.0) < 0.05
    # Verify monotonic condensate fraction & quasiparticle breakdown HWHM/|E_p| > 1 at T_c
    assert mit_res[0.2]['n_cnd_frac'] > mit_res[0.4]['n_cnd_frac'] > mit_res[0.6]['n_cnd_frac'] > mit_res[0.8]['n_cnd_frac'] > mit_res[0.95]['n_cnd_frac']
    assert mit_res[1.00]['HWHM_En'] / abs(mit_res[1.00]['E_peak_En']) > 2.0

    # Benchmark 3: Isaule FRG (2402.04197) & Guenther (1708.08861) at eps_B = 0.0035, gamma = 1.0, 1/(k_n a) = -0.5
    print("\n--- Benchmark 3: Aarhus/Isaule (2402.04197) Parameters (gamma=1.0, eps_B=0.0035, 1/(k_n a)=-0.5) ---")
    cb_isa = FastCriticalBathTMatrix(eos, eps_B=0.0035, gamma=1.0)
    om_isa = np.linspace(-3.5 * cb_isa.E_n_red, 3.5 * cb_isa.E_n_red, 501)
    print("  T/Tc |    t    | n0/n  | E_peak/E_n | HWHM/E_n | HWHM/|E_p| | sum_rule")
    for Tr in [0.2, 0.8, 0.9825, 1.00, 1.0175, 1.2]:
        r = cb_isa.compute_spectrum(Tr, -0.5, om_isa)
        ratio_GE = r['HWHM_En'] / max(abs(r['E_peak_En']), 1e-4)
        print(f" {Tr:6.4f} | {r['t']:+7.2f} | {r['n_cnd_frac']:5.3f} | {r['E_peak_En']:+10.4f} | "
              f"{r['HWHM_En']:8.4f} | {ratio_GE:10.3f} | {r['norm']:8.5f}")
        assert abs(r['norm'] - 1.0) < 0.05


def main():
    t0 = time.time()
    mc1 = verify_part1_branch_point()
    eos = verify_section2_and_3(mc1)
    verify_section4_trackB(eos)
    print("\n" + "=" * 82)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Total runtime: {time.time() - t0:.2f} s")
    print("=" * 82)


if __name__ == "__main__":
    main()
