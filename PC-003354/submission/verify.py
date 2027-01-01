#!/usr/bin/env python3
"""
Verification script for PC-003354 (PC-3354):
Impurity spectra in the critical region of Bose-Einstein condensation.

Standalone Python 3 script using ONLY stdlib, numpy, and scipy (zero network,
zero external files). Reproduces every analytical check, conditional scaling
estimate (including finite-momentum Doppler cutoff), EOS fit, sum rule (0th and
1st moments), asymptotic convergence test, scheme-sensitivity scan, and
strong-coupling Track B benchmark + 4-level diagnostic reported in SOLUTION.md
and CHANGES.md.
"""

import os
import time

# Avoid OpenBLAS/OMP thread-contention overhead on small matrix-vector products
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np
from scipy.integrate import quad, cumulative_trapezoid
from scipy.interpolate import PchipInterpolator, RegularGridInterpolator
from scipy.optimize import brentq, least_squares
from scipy.special import spence

# =============================================================================
# FUNDAMENTAL CONSTANTS & UNITS: hbar = k_B = m_B = T_c = 1
# =============================================================================
ZETA_32 = 2.6123753486854883
N_DENS = ZETA_32 / (2.0 * np.pi) ** 1.5        # n = zeta(3/2) / (2 pi)^(3/2) = 0.165869...
N_13 = N_DENS ** (1.0 / 3.0)                   # n^(1/3) = 0.549442...
K_N = (6.0 * np.pi ** 2 * N_DENS) ** (1.0 / 3.0)
E_N_EQ = 0.5 * K_N ** 2                        # E_n = k_n^2 / (4 m_r) for m_I = m_B (m_r = 1/2)

# 3D O(2) conformal bootstrap exponents (Chester et al., JHEP 06, 142 (2020), arXiv:1912.03324)
DELTA_PHI_O2 = 0.519088
DELTA_S_O2 = 1.51136
ETA_O2 = 2.0 * DELTA_PHI_O2 - 1.0              # 0.038176(44)
NU_O2 = 1.0 / (3.0 - DELTA_S_O2)               # 0.67175(10)
ALPHA_O2 = 2.0 - 3.0 * NU_O2                   # -0.01526(30) < 0
BETA_O2 = 0.5 * NU_O2 * (1.0 + ETA_O2)         # 0.34870
Z_MODEL_F = 1.5                                # Assumed Model F / Model E dynamic exponent z = d/2

# PRS (Prokof'ev, Ruebenacker, Svistunov, PRA 69, 053625 (2004), cond-mat/0401002)
# Universal 3D |psi|^4 constants and verbatim Table I Worm-MC data:
# Columns: [X, lambda(X), exact published err (1 ULP if omitted in Table I), f0(X), fs(X)]
C_PRS = 0.0142
THETA_0 = 0.239
A_S_PRS = 0.86
A_0_PRS = 0.89
R_J_O2 = 0.364          # Universal Josephson amplitude ratio xi_+ / xi_J
S_PRS = 1.038           # PRS critical dispersion prefactor
LP0_PRS = 1.80          # PRS Table I critical slope lambda'(0) = 1.8(1)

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
    [-0.3064,   -0.0875, 0.0003, 0.0,     0.0],  # theta-inconsistent row: tab lam=-0.0875(3) vs 0.5*(th+X-th0)=-0.0922
    [-0.2424,   -0.0804, 0.0002, 0.0,     0.0],
    [-0.2104,   -0.0732, 0.0004, 0.0,     0.0],
    [-0.1544,   -0.0593, 0.0006, 0.0,     0.0],
    [-0.1384,   -0.0546, 0.0007, 0.0,     0.0],
    [-0.1304,   -0.0527, 0.0002, 0.0,     0.0],
    [-0.1064,   -0.0462, 0.0003, 0.0,     0.0],
    [-0.09039,  -0.0409, 0.0003, 0.0,     0.0],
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
# SECTION 1: CONDITIONAL LEADING-ORDER 3D O(2) + MODEL F SCALING ESTIMATE AT Tc
# =============================================================================
def solve_model_E_mode_coupling(eta=ETA_O2):
    """Solve 1-loop self-consistent Model E mode-coupling fixed-point equations in d=3:
        A_m * A_phi = J_m(eta),      A_phi * A_m = J_phi(w, eta),   w = A_phi / A_m
    using kink-free 2-patch (R = |k-q|, Q = q) quadrature.
    Note: this is a 1-loop mode-coupling approximation, not an exact N=1 amplitude.
    """
    N = 64
    xg, wg = np.polynomial.legendre.leggauss(N)
    tg, wtg = np.polynomial.legendre.leggauss(N)
    s = 0.5 * (xg + 1.0)
    ds = 0.5 * wg
    t = 0.5 * (tg + 1.0)
    dt = 0.5 * wtg

    R1 = (s ** 2)[:, None]
    dR1 = (2.0 * s * ds)[:, None]
    Q1 = (1.0 - R1) + 2.0 * R1 * t[None, :]
    dQ1 = 2.0 * R1 * dt[None, :]
    W1 = R1 * Q1 * dR1 * dQ1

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
    """Evaluate the assumed causal Ferrell-Bhattacharjee parameterization
    Lambda_hat(u) = (1 - i c_L u)^(-1/3):
        G_hat(u) = 1 / (-i u + Lambda_hat(u)) = int_0^inf dy e^(i u y) G_F(y)
    and check the numerical moments m_0 = 1 and b_F = 1 - c_L/3 of this assumed form.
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
    print("=" * 84)
    print("SECTION 1: CONDITIONAL LEADING-ORDER 3D O(2) + MODEL F SCALING ESTIMATE AT T = T_c")
    print("=" * 84)
    print("Scope note: This section verifies internal consistency of integrals of the ASSUMED")
    print("Model F Ferrell-Bhattacharjee scaling form with 1-loop mode-coupling amplitude A_m")
    print("and bare-vertex 1-loop mobile self-energy (omitting vertex corrections and higher-")
    print("order cumulants). It is a conditional leading-order estimate, NOT an N=1 proof.\n")

    # 1.1 Worldline RG power counting under assumed 3D O(2) + Model F (z = 3/2)
    dim_s_t = DELTA_S_O2 / Z_MODEL_F
    dim_m_t = 1.5 / Z_MODEL_F
    print(f"3D O(2) Bootstrap Exponents (1912.03324, JHEP 06, 142 (2020)): eta={ETA_O2:.6f}, nu={NU_O2:.5f}, alpha={ALPHA_O2:.5f}")
    print(f"Assumed Model F Worldline Scaling (z=3/2): [s]_t = {dim_s_t:.5f} > 1 (irrelevant); [m]_t = {dim_m_t:.5f} (marginal)")
    print(f"Impurity Recoil Scaling at p=0: eps_I(k)/omega_c(k) ~ k^(2-z) = k^{2.0 - Z_MODEL_F:.1f} -> 0 (IR-irrelevant at leading order)")
    assert dim_s_t > 1.005
    assert abs(dim_m_t - 1.0) < 1e-12

    # 1.2 1-loop self-consistent Model E mode-coupling fixed point
    mc0 = solve_model_E_mode_coupling(eta=0.0)
    mc1 = solve_model_E_mode_coupling(eta=ETA_O2)
    print("\n1-Loop Self-Consistent Model E Mode-Coupling Fixed Point (approximation to A_m):")
    print(f"  eta = 0.000000: J_m = {mc0['J_m']:.6f}, w* = {mc0['w_star']:.4f}, A_m = {mc0['A_m']:.6f}, A_phi = {mc0['A_phi']:.6f}")
    print(f"  eta = {ETA_O2:.6f}: J_m = {mc1['J_m']:.6f}, w* = {mc1['w_star']:.4f}, A_m = {mc1['A_m']:.6f}, A_phi = {mc1['A_phi']:.6f}")
    print(f"  Note: 1/A_m^2 changes by {(mc0['A_m']/mc1['A_m'])**2 - 1.0:+.1%} between eta=0 and eta=0.038176.")
    A_m = mc1['A_m']
    assert abs(A_m - 0.4352) < 1e-3
    assert abs(mc1['w_star'] - 0.5685) < 1e-3

    # 1.3 Integral consistency checks on the assumed Ferrell-Bhattacharjee Model F form
    eps_B = 0.01
    a_B = eps_B / N_13
    g_B = 4.0 * np.pi * a_B
    k_c = g_B
    chi_0 = LP0_PRS / g_B
    D_0 = A_m * np.sqrt(k_c / LP0_PRS)
    w_G = D_0 * k_c ** 1.5
    T_v_stat = 2.0 * np.pi * a_B  # gamma = 0, a/a_B = 1

    print("\nAssumed Ferrell-Bhattacharjee G_F(y) & Gaussian Static Cumulant Check (gamma=0, a/a_B=1, lp0=1.80, A_m=0.4352):")
    print("  c_L |    m_0   |  b_F(num) | b_F(ex) |  G_min  | y_min/y_0 | eta_form  | eta_cumul | rel_err")
    for c_L in [0.0, 2.0, 2.8]:
        gf = compute_model_F_scaling_function(c_L)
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

    # 1.4 Bare-vertex 1-loop mobile-impurity integral check at p = 0 (fixed tilde_nu = nu - eps_I(p))
    c_L_ref = 2.0
    b_F_ref = 1.0 - c_L_ref / 3.0
    print(f"\nBare-Vertex 1-Loop Mobile-Impurity Integral Check at p=0 (c_L={c_L_ref}, b_F={b_F_ref:.4f}, a/a_B=1, lp0=1.80):")
    print("  gamma  | eta_form  | eta_1loop_dSig | rel_err | 1-loop Re/Im dtildeSig/d(eps_p) [kmin=1e-4 vs 1e-6]")
    x_k, w_k = np.polynomial.legendre.leggauss(200)

    def eval_dSig_dnu_IR(gamma, dnu_im, k_min_fac=1e-10):
        T_v = 2.0 * np.pi * a_B * (1.0 + gamma)
        a_u, b_u = np.log(k_min_fac * k_c), np.log(k_c)
        u_k = 0.5 * (b_u - a_u) * x_k + 0.5 * (b_u + a_u)
        wu_k = 0.5 * (b_u - a_u) * w_k
        ks = np.exp(u_k)
        wks = wu_k * ks
        Gm0 = D_0 * ks ** 1.5
        Om = 0.5 * gamma * ks ** 2 - 1j * dnu_im
        u = Om / Gm0
        hL_m = (1.0 + 1j * c_L_ref * u) ** (-1.0 / 3.0)
        denom = 1j * u + hL_m
        df_dnu = (chi_0 / (Gm0 ** 2)) * (1.0 - (c_L_ref / 3.0) * (1.0 + 1j * c_L_ref * u) ** (-4.0 / 3.0)) / (denom ** 2)
        ds = (T_v ** 2) * np.sum((ks ** 2 * wks / (2.0 * np.pi ** 2)) * df_dnu)
        return float(np.real(ds))

    def eval_mass_corr_IR(gamma, k_min_fac):
        """Fixed-tilde_nu momentum derivative d(tilde_Sigma(p; tilde_nu))/d(eps_I(p))|_{p=0}
        where tilde_nu = nu - eps_I(p) isolates the Galilean-invariant recoil correction
        (the bare -eps_I(p)*dSig/dnu piece combines identically with 1 - dSig/dnu).
        """
        if gamma == 0.0:
            return 0.0, 0.0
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
        val = dSig_dp2 / (0.5 * gamma)
        return float(np.real(val)), float(np.imag(val))

    for gamma in [0.0, 23.0 / 40.0, 1.0, 87.0 / 40.0]:
        eta_ex = (LP0_PRS ** 2 * b_F_ref) / (12.0 * np.pi ** 2 * A_m ** 2) * (1.0 + gamma) ** 2
        z1, z2 = 1e-10 * w_G, 1e-12 * w_G
        d1 = eval_dSig_dnu_IR(gamma, z1)
        d2 = eval_dSig_dnu_IR(gamma, z2)
        eta_num = (d2 - d1) / np.log(z1 / z2)
        rel_err = abs(eta_num - eta_ex) / eta_ex
        re4, im4 = eval_mass_corr_IR(gamma, 1e-4)
        re6, im6 = eval_mass_corr_IR(gamma, 1e-6)
        dm_rel = abs(re6 - re4) / max(abs(re6), 1e-12)
        print(f"  {gamma:6.3f} | {eta_ex:9.6f} | {eta_num:14.6f} | {rel_err:7.1e} | Re: {re4:+.5f} vs {re6:+.5f} (diff={dm_rel:.1e}); Im: {im6:+.5f}")
        assert rel_err < 3e-3
        if gamma > 0:
            assert dm_rel < 0.05

    # 1.5 Finite-Momentum Doppler Cutoff Check (p > 0 cuts off the 1-loop log divergence at w_Dop = (gamma*p)^3/D_0^2!)
    print("\nFinite-Momentum Doppler Cutoff Check (gamma=1.0, a/a_B=1, c_L=2.0):")
    print("  p/k_c  | w_Dop/w_G | Re dSig/dnu(1e-6) | Re dSig/dnu(1e-9) | Re dSig/dnu(1e-12) | IR slope [1e-9..1e-12]")
    x_m, w_m = np.polynomial.legendre.leggauss(48)
    T_v1 = 2.0 * np.pi * a_B * 2.0

    def eval_dSig_dnu_p(p_val, eps_val):
        a_u, b_u = np.log(1e-12 * k_c), np.log(k_c)
        u_k = 0.5 * (b_u - a_u) * x_k + 0.5 * (b_u + a_u)
        wu_k = 0.5 * (b_u - a_u) * w_k
        ks = np.exp(u_k)
        wks = wu_k * ks
        Gm0 = D_0 * ks ** 1.5
        Om = 0.5 * ks[:, None] ** 2 - p_val * ks[:, None] * x_m[None, :] - 1j * eps_val
        u = Om / Gm0[:, None]
        hL_m = (1.0 + 1j * c_L_ref * u) ** (-1.0 / 3.0)
        df_dnu = (chi_0 / (Gm0[:, None] ** 2)) * (1.0 - (c_L_ref / 3.0) * (1.0 + 1j * c_L_ref * u) ** (-4.0 / 3.0)) / ((1j * u + hL_m) ** 2)
        avg_mu = 0.5 * np.dot(df_dnu, w_m)
        return float(np.real((T_v1 ** 2) * np.sum((ks ** 2 * wks / (2.0 * np.pi ** 2)) * avg_mu)))

    slopes_p = {}
    for pr in [0.0, 1e-3, 1e-2, 1e-1]:
        pv = pr * k_c
        w_dop = (pv ** 3) / (D_0 ** 2) if pv > 0 else 0.0
        v6 = eval_dSig_dnu_p(pv, 1e-6 * w_G)
        v9 = eval_dSig_dnu_p(pv, 1e-9 * w_G)
        v12 = eval_dSig_dnu_p(pv, 1e-12 * w_G)
        sl = (v12 - v9) / np.log(1e3)
        slopes_p[pr] = sl
        print(f"  {pr:6.0e} | {w_dop/w_G:9.2e} | {v6:17.4f} | {v9:17.4f} | {v12:18.4f} | {sl:+22.5f}")
    assert abs(slopes_p[0.0] - (LP0_PRS ** 2 * b_F_ref) / (12.0 * np.pi ** 2 * A_m ** 2) * 4.0) < 1e-3
    assert abs(slopes_p[1e-2]) < 5e-3 and abs(slopes_p[1e-1]) < 1e-3
    print("  -> Confirmed: at any p > 0 (gamma > 0), Doppler shift -v.k dominates D_0 k^(3/2) for k < (v/D_0)^2,")
    print("     cutting off the 1-loop log divergence at w_Dop = (gamma*p)^3/D_0^2; branch-point scaling holds strictly at p = 0.")

    # 1.6 Coefficient uncertainty bracket & comparison with Pastukhov (1711.00712) 1/N RPA
    print("\nConditional Leading-Order Exponent Uncertainty Bracket at T=T_c, p=0, a/a_B=1 vs Pastukhov 1/N RPA:")
    print("  gamma  | Pastukhov eta_z(N=1) | Pastukhov eta_eps(N=1) | Model F ref(c_L=2) | Bracket [c_L=2.8,A=0.526 .. c_L=0,A=0.435]")
    for gamma in [0.0, 0.575, 1.0, 2.175]:
        def F_over_g(g):
            if g >= 1.0:
                return 1.0 / g
            d3 = (1.0 / np.pi) * np.log((1.0 + g) / (1.0 - g))
            return (d3 ** 2 / (1.0 + d3 ** 2)) / g
        if gamma == 0.0:
            ez_p, ee_p = -2.0 / (np.pi ** 4), 0.0
        elif gamma >= 1.0:
            ez_p = (1.0 / (2.0 * np.pi ** 2)) * ((1.0 + gamma) ** 2) / (gamma ** 2)
            ee_p = (4.0 / (3.0 * np.pi ** 2)) * ((1.0 + gamma) ** 2) / (gamma ** 2)
        else:
            dg = 1e-5
            fp = (F_over_g(gamma + dg) - F_over_g(gamma - dg)) / (2.0 * dg)
            fpp = (F_over_g(gamma + dg) - 2.0 * F_over_g(gamma) + F_over_g(gamma - dg)) / (dg ** 2)
            ez_p = -(1.0 / (2.0 * np.pi ** 2)) * ((1.0 + gamma) ** 2) * fp
            ee_p = (2.0 / (3.0 * np.pi ** 2)) * ((1.0 + gamma) ** 2) * gamma * fpp
        eta_ref = (LP0_PRS ** 2 * b_F_ref) / (12.0 * np.pi ** 2 * A_m ** 2) * (1.0 + gamma) ** 2
        eta_lo = (1.70 ** 2 * (1.0 - 2.8 / 3.0)) / (12.0 * np.pi ** 2 * mc0['A_m'] ** 2) * (1.0 + gamma) ** 2
        eta_hi = (1.90 ** 2 * 1.0) / (12.0 * np.pi ** 2 * A_m ** 2) * (1.0 + gamma) ** 2
        print(f"  {gamma:6.3f} | {ez_p:+20.5f} | {ee_p:+22.5f} | {eta_ref:+18.5f} | [{eta_lo:.5f}, {eta_hi:.5f}]")
    assert abs((16.0 / (3.0 * np.pi ** 2)) - 2.0 * (2.0 / np.pi ** 2) - 4.0 / (3.0 * np.pi ** 2)) < 1e-12
    return mc1


# =============================================================================
# SECTION 2: CALIBRATED MONOTONE-SLOPE 3D O(2) EOS (PRS TABLE I)
# =============================================================================
def _int_pow(x, a, p):
    return (a / (p - 1.0)) * (1.0 - (1.0 + x / a) ** (1.0 - p))


class CalibratedO2EOS:
    """Universal 3D O(2) equation of state fitted to the 52 theta-consistent PRS Worm-MC
    Table I points (cond-mat/0401002) using their exact published uncertainties and a
    closed-form piecewise-monotone compressibility slope lp(X) that joins C^1-smoothly
    at X = 0 and matches exact Bogoliubov/Popov (X -> +inf) and Hartree-Fock (X -> -inf)
    asymptotics without spline ringing.
    """
    def __init__(self):
        X_d, lam_d, err_d = PRS_TABLE_I[:, 0], PRS_TABLE_I[:, 1], PRS_TABLE_I[:, 2]
        mask_clean = np.abs(X_d + 0.3064) > 1e-4  # exclude single theta-inconsistent Table I row
        _, self._lam_mf0, self._lp_mf0 = self._mf_normal(0.0)
        self._x0_as = 0.5
        self._lp_as0 = 1.0 + 0.5 / (np.pi * np.sqrt(self._x0_as))

        # Fit X < 0 (26 theta-consistent PRS points with exact published errors)
        mask_n_all = X_d < 0
        mask_n = mask_n_all & mask_clean
        Xn, yn, en = X_d[mask_n], lam_d[mask_n], err_d[mask_n]
        _, lm100, _ = self._mf_normal(-100.0)

        def res_neg(p):
            lp0, c1, c2 = p[0], p[1], p[2]
            if c1 + c2 > lp0 - self._lp_mf0:
                return np.full(len(Xn) + 2, 1e3)
            lam_p, _ = self._eval_neg(-Xn, p)
            l100, _ = self._eval_neg(np.array([100.0]), p)
            return np.concatenate([
                (lam_p - yn) / en,
                np.array([(lp0 - LP0_PRS) / 0.01, (l100[0] - lm100) / 0.05])
            ])

        sol_n = least_squares(
            res_neg,
            [1.80, 1.35, 0.25, 0.012, 3.0, 0.20, 2.0, 2.0, 1.5],
            bounds=([1.75, 0.0, 0.0, 1e-3, 1.2, 0.02, 1.2, 0.3, 1.1],
                    [1.85, 1.65, 1.65, 0.1, 8.0, 2.0, 6.0, 20.0, 4.0])
        )
        self._pn = sol_n.x
        self.lp0_fit = float(self._pn[0])

        # Fit X > 0 (26 PRS points with exact published errors)
        mask_p = X_d > 0
        Xp, yp, ep = X_d[mask_p], lam_d[mask_p], err_d[mask_p]
        _, lm100p, _, _, _ = self._mf_superfluid(100.0)

        def res_pos(p):
            if p[0] > self.lp0_fit - self._lp_as0:
                return np.full(len(Xp) + 1, 1e3)
            lam_p, _ = self._eval_pos(Xp, p)
            l100, _ = self._eval_pos(np.array([100.0]), p)
            return np.concatenate([(lam_p - yp) / ep, np.array([(l100[0] - lm100p) / 0.1])])

        sol_p = least_squares(
            res_pos,
            [0.35, 0.03, 2.0, 0.5, 1.8],
            bounds=([0.0, 1e-3, 1.15, 0.05, 1.15],
                    [self.lp0_fit - self._lp_as0, 1.0, 6.0, 10.0, 5.0])
        )
        self._pp = sol_p.x

        # Fit diagnostics with exact published PRS Table I error bars
        lam_fit = np.empty_like(lam_d)
        lam_fit[mask_n_all], _ = self._eval_neg(-X_d[mask_n_all], self._pn)
        lam_fit[mask_p], _ = self._eval_pos(Xp, self._pp)
        z2 = ((lam_fit - lam_d) / err_d) ** 2
        self.fit_chi2_red_52 = float(np.mean(z2[mask_clean]))
        self.fit_chi2_red_all53 = float(np.mean(z2))
        idx_out = int(np.where(~mask_clean)[0][0])
        self.outlier_fit_lam = float(lam_fit[idx_out])
        self.outlier_pull = float((lam_fit[idx_out] - lam_d[idx_out]) / err_d[idx_out])

        # Precompute monotone inverse X(lam) on a wide arcsinh grid
        s_grid = np.linspace(-np.arcsinh(500.0 / 0.01), np.arcsinh(500.0 / 0.01), 6001)
        X_grid = 0.01 * np.sinh(s_grid)
        lam_grid = np.empty_like(X_grid)
        mn = X_grid < 0
        lam_grid[mn], _ = self._eval_neg(-X_grid[mn], self._pn)
        lam_grid[~mn], _ = self._eval_pos(X_grid[~mn], self._pp)
        self._X_of_lam = PchipInterpolator(lam_grid, X_grid)
        self.lam_min = float(lam_grid[0])
        self.lam_max = float(lam_grid[-1])
        # Exact boundary offsets matching the monotone-slope fit smoothly onto MF asymptotics at |X| = 500
        self._dlam_neg_edge = self.lam_min - float(self._mf_normal(-500.0)[1])
        self._dlam_pos_edge = self.lam_max - float(self._mf_superfluid(500.0)[1])

        # Condensate & superfluid fraction amplitudes for X > 0
        X_tail = np.geomspace(5.0, 500.0, 35)
        _, _, _, f0_tail, fs_tail = self._mf_superfluid(X_tail)
        Xp_all = np.concatenate([PRS_TABLE_I[mask_p, 0], X_tail])
        f0_all = np.concatenate([PRS_TABLE_I[mask_p, 3], f0_tail])
        fs_all = np.concatenate([PRS_TABLE_I[mask_p, 4], fs_tail])
        self._fs_amp = PchipInterpolator(
            np.concatenate([[0.0], Xp_all]),
            np.concatenate([[A_S_PRS], fs_all / Xp_all ** NU_O2])
        )
        self._f0_amp = PchipInterpolator(
            np.concatenate([[0.0], Xp_all]),
            np.concatenate([[A_0_PRS], f0_all / Xp_all ** (NU_O2 * (1.0 + ETA_O2))])
        )

    def _mf_normal(self, X):
        rhs = 2.0 * C_PRS + THETA_0 - X
        b = np.sqrt(2.0) / np.pi
        sq = 0.5 * (-b + np.sqrt(b ** 2 + 4.0 * rhs))
        th = sq ** 2
        lam = 0.5 * (th + X - THETA_0)
        # Exact derivative d(lam)/dX = 0.5 / (1 + pi * sqrt(2 * th)) -> 0 as X -> -inf
        lp = 0.5 / (1.0 + np.pi * np.sqrt(2.0 * np.maximum(th, 1e-12)))
        return th, lam, lp

    def _mf_superfluid(self, X):
        rhs = X - THETA_0 - 2.0 * C_PRS
        b = 2.0 / np.pi
        sq = 0.5 * (b + np.sqrt(b ** 2 + 4.0 * rhs))
        fqc = sq ** 2
        lam = fqc - sq / np.pi + C_PRS
        lp = (1.0 - 0.5 / (np.pi * sq)) / (1.0 - 1.0 / (np.pi * sq))
        f0 = fqc * np.exp(-1.0 / (2.0 * np.pi * sq))
        fs = fqc - sq / (3.0 * np.pi)
        return fqc, lam, lp, f0, fs

    def _eval_neg(self, x, p):
        lp0, c1, c2, a1, p1, a2, p2, a3, p3 = p
        c3 = max((lp0 - self._lp_mf0) - c1 - c2, 0.0)
        _, lm, lpm = self._mf_normal(-x)
        lp = lpm + c1 / (1.0 + x / a1) ** p1 + c2 / (1.0 + x / a2) ** p2 + c3 / (1.0 + x / a3) ** p3
        lam = (lm - self._lam_mf0) - (c1 * _int_pow(x, a1, p1) + c2 * _int_pow(x, a2, p2) + c3 * _int_pow(x, a3, p3))
        return lam, lp

    def _eval_pos(self, x, p):
        c1, a1, p1, a2, p2 = p
        c2 = max((self.lp0_fit - self._lp_as0) - c1, 0.0)
        lp = 1.0 + 0.5 / (np.pi * np.sqrt(x + self._x0_as)) + c1 / (1.0 + x / a1) ** p1 + c2 / (1.0 + x / a2) ** p2
        lam = x + (1.0 / np.pi) * (np.sqrt(x + self._x0_as) - np.sqrt(self._x0_as)) + c1 * _int_pow(x, a1, p1) + c2 * _int_pow(x, a2, p2)
        return lam, lp

    def eval_at_lam(self, lam):
        if abs(lam) < 1e-14:
            return dict(X=0.0, lam=0.0, lp=self.lp0_fit, theta=THETA_0, f0=0.0, fs=0.0, inv_xi=0.0)
        if lam <= self.lam_min:
            # Exact normal-phase MF inversion (PRS Eqs. 3.1-3.2), matched smoothly at |X| = 500:
            # C - lam_eff = sqrt(th_mf)/(sqrt(2)*pi) => th_mf = 2*pi^2*(C - lam_eff)^2
            lam_eff = lam - self._dlam_neg_edge
            th_mf = 2.0 * (np.pi ** 2) * ((C_PRS - lam_eff) ** 2)
            X = 2.0 * lam_eff + THETA_0 - th_mf
            th = max(2.0 * lam - X + THETA_0, 1e-4)
            lp = 0.5 / (1.0 + np.pi * np.sqrt(2.0 * max(th_mf, 1e-12)))
            return dict(X=float(X), lam=float(lam), lp=float(lp), theta=float(th),
                        f0=0.0, fs=0.0, inv_xi=float(np.sqrt(2.0 * th)))
        if lam >= self.lam_max:
            # Exact superfluid-phase MF inversion (PRS Eqs. 3.18, 3.20, 3.23, 3.26), matched smoothly at X = 500:
            # sq^2 - sq/pi + C = lam_eff => sq = (1/pi + sqrt(1/pi^2 + 4*(lam_eff - C))) / 2
            lam_eff = lam - self._dlam_pos_edge
            b = 1.0 / np.pi
            sq = 0.5 * (b + np.sqrt(b ** 2 + 4.0 * max(lam_eff - C_PRS, 1e-8)))
            fqc = sq ** 2
            X = fqc + THETA_0 + 2.0 * C_PRS - (2.0 / np.pi) * sq
            th = max(2.0 * lam - X + THETA_0, 1e-4)
            lp = (1.0 - 0.5 / (np.pi * sq)) / (1.0 - 1.0 / (np.pi * sq))
            f0 = fqc * np.exp(-1.0 / (2.0 * np.pi * sq))
            fs = fqc - sq / (3.0 * np.pi)
            return dict(X=float(X), lam=float(lam), lp=float(lp), theta=float(th),
                        f0=float(f0), fs=float(fs), inv_xi=float(fs))

        X = float(self._X_of_lam(lam))
        if X < 0.0:
            _, lp_arr = self._eval_neg(np.array([-X]), self._pn)
            lp = float(lp_arr[0])
            th = max(2.0 * lam - X + THETA_0, 1e-4)
            absX = -X
            inv_xi_crit = (A_S_PRS / R_J_O2) * (absX ** NU_O2)
            inv_xi_mf = np.sqrt(2.0 * th)
            w = 1.0 / (1.0 + (absX / 0.25) ** 2)
            inv_xi = w * inv_xi_crit + (1.0 - w) * inv_xi_mf
            f0, fs = 0.0, 0.0
        else:
            _, lp_arr = self._eval_pos(np.array([X]), self._pp)
            lp = float(lp_arr[0])
            th = max(2.0 * lam - X + THETA_0, 1e-4)
            fs = float(self._fs_amp(X)) * (X ** NU_O2)
            f0 = float(self._f0_amp(X)) * (X ** (NU_O2 * (1.0 + ETA_O2)))
            inv_xi = fs
        return dict(X=X, lam=lam, lp=lp, theta=th, f0=f0, fs=fs, inv_xi=inv_xi)

    def eval_at_T(self, T_over_Tc, eps_B):
        T = T_over_Tc
        g_B = 4.0 * np.pi * (eps_B / N_13)
        lam = N_DENS * (1.0 - T ** 1.5) / (T ** 2 * g_B)
        d = self.eval_at_lam(lam)
        d['t'] = (T - 1.0) / eps_B
        return d


# =============================================================================
# EXACT IDEAL-BOSE-GAS BUBBLE & GAP SOLVER (NO IR TRUNCATION AS T -> Tc+)
# =============================================================================
_GL36_X, _GL36_W = np.polynomial.legendre.leggauss(28)

def _n_id_exact(Delta, T):
    if Delta <= 0.0:
        return ZETA_32 * (T / (2.0 * np.pi)) ** 1.5
    s = np.sqrt(2.0 * Delta)
    def f_u(u):
        q = s * np.expm1(u)
        dq = s * np.exp(u)
        x = (0.5 * q ** 2 + Delta) / T
        return (q ** 2 * dq / (2.0 * np.pi ** 2)) / np.expm1(x) if x < 100.0 else 0.0
    u_max = np.log1p(16.0 * np.sqrt(T) / s)
    val, _ = quad(f_u, 0.0, u_max, epsabs=1e-13, epsrel=1e-11, limit=100)
    return val

def solve_ideal_bose_gap(T):
    """Solve n_id(Delta, T) = N_DENS accurately for all T > 1 (including T - 1 ~ 1e-6)."""
    if T <= 1.0 + 1e-14:
        return 0.0
    d_cl = 2.0 * (np.pi ** 2) * ((N_DENS * (T ** 1.5 - 1.0)) / T) ** 2
    lo = max(0.01 * d_cl, 1e-18)
    hi = max(10.0 * d_cl, 1e-6)
    while _n_id_exact(lo, T) < N_DENS:
        lo *= 0.1
    while _n_id_exact(hi, T) > N_DENS:
        hi *= 2.0
    return float(brentq(lambda d: _n_id_exact(d, T) - N_DENS, lo, hi, xtol=1e-15, rtol=1e-11))

def exact_Pi0_zero(Delta, T):
    """Exact static homogeneous ideal-Bose compressibility Pi_0(0, 0; Delta, T) = -dn_id/dDelta."""
    s = np.sqrt(2.0 * Delta)
    def f_u(u):
        q = s * np.expm1(u)
        dq = s * np.exp(u)
        x = (0.5 * q ** 2 + Delta) / T
        if x > 100.0:
            return 0.0
        ex = np.expm1(x)
        return (q ** 2 * dq / (2.0 * np.pi ** 2)) * (np.exp(x) / (T * ex ** 2))
    u_max = np.log1p(16.0 * np.sqrt(T) / s)
    val, _ = quad(f_u, 0.0, u_max, epsabs=1e-12, epsrel=1e-10, limit=100)
    return float(val)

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

def coth_safe(x):
    ax = np.abs(x)
    return np.where(ax > 20.0, np.sign(x),
                    np.where(ax < 1e-6, 1.0 / np.where(ax < 1e-12, 1e-12, x) + x / 3.0, 1.0 / np.tanh(x)))

def nB_safe(x):
    return np.where(x > 50.0, 0.0, np.where(x < -50.0, -1.0, 1.0 / np.expm1(np.clip(x, -50.0, 50.0))))


# =============================================================================
# SECTION 3: TRACK A — PHENOMENOLOGICAL IR-UV MATCHED CRITICAL-BATH DYSON MODEL
# =============================================================================
class QuantumCriticalBoseBath:
    def __init__(self, eos, eps_B=0.01, A_m=0.435194, w_star=0.5685, c_L=2.0, k_match_factor=1.0):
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

        Delta_prs = max(d['theta'] * T ** 2 * self.g_B ** 2, 1e-7 * k_c ** 2)
        if T > 1.0 + 1e-12:
            Delta_id = solve_ideal_bose_gap(T)
            Delta_cl_id = 2.0 * np.pi ** 2 * ((N_DENS * (T ** 1.5 - 1.0)) / T) ** 2
            Delta_eff = max(Delta_prs + max(0.0, Delta_id - Delta_cl_id), 1e-7 * k_c ** 2)
            Pi0_0 = exact_Pi0_zero(Delta_id, T)
            G_ginz = self.g_B * Pi0_0
            w_ginz = (G_ginz ** 2) / (1.0 + G_ginz ** 2)
        elif T < 1.0 - 1e-12:
            Delta_eff = Delta_prs
            r_xi = inv_xi / max(k_c, 1e-12)
            w_ginz = 1.0 / (1.0 + r_xi ** 2)
        else:
            Delta_eff = Delta_prs
            w_ginz = 1.0

        n_th_b = _n_id_exact(Delta_eff, T)
        scale_th = n_th / max(n_th_b, 1e-12)
        return dict(
            t=t, T=T, k_c=k_c, X=d['X'], lp=d['lp'], theta=d['theta'],
            n_s=n_s, n_0=n_0, n_th=n_th, Delta_eff=Delta_eff, scale_th=scale_th,
            inv_xi=inv_xi, chi_T=chi_T, c2=np.sqrt(c2_sq), c2_sq=c2_sq, w_ginz=w_ginz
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


def compute_exact_quantum_sigma(bath, nu_grid, t, ratio_a=0.5, gamma=1.0, p=None):
    """Causal quantum Matsubara-to-real-frequency self-energy Sigma^{(2)R}(0, nu)
    for the phenomenological IR-UV matched bath susceptibility with Ginzburg turn-off w_ginz(t).
    """
    if p is None:
        p = bath.params_at_t(t)
    T = p['T']
    k_c = p['k_c']
    k_m = bath.k_match_factor * k_c
    w_g = p['w_ginz']
    a_I = ratio_a * bath.a_B
    T_v = 2.0 * np.pi * a_I * (1.0 + gamma)

    segs = [
        (np.log(1e-4 * k_c), np.log(0.5 * k_c), 16),
        (np.log(0.5 * k_c), np.log(3.0 * k_c), 16),
        (np.log(3.0 * k_c), np.log(12.0 * np.sqrt(T)), 26),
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
        w_IR = w_g / (1.0 + (k / k_m) ** 4)
        w_UV = 1.0 - w_IR
        eps_k = 0.5 * k ** 2
        eps_I = 0.5 * gamma * k ** 2
        Om = eps_I - nu_grid
        pref = (T_v ** 2) * (k ** 2 * wk) / (2.0 * np.pi ** 2)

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
    m1_grid = float(np.trapezoid(nu_grid * A, nu_grid) / (2.0 * np.pi))
    ipk = int(np.argmax(A))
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

    N_pad = 4 * N
    im_G = np.zeros(N_pad)
    im_G[:N] = np.imag(G_R)
    freqs = np.fft.fftfreq(N_pad)
    sgn = np.where(freqs > 0, 1.0, np.where(freqs < 0, -1.0, 0.0))
    re_G_kk = np.real(np.fft.ifft(1j * sgn * np.fft.fft(im_G)))[:N]
    margin = N // 8
    kk_err = float(np.sqrt(np.mean((np.real(G_R[margin:-margin]) - re_G_kk[margin:-margin]) ** 2)) /
                   max(np.sqrt(np.mean(np.abs(G_R[margin:-margin]) ** 2)), 1e-12))

    return dict(
        nu_peak=nu_peak, E_peak=E_mf + nu_peak, hwhm=hwhm,
        Gamma_im=float(-np.imag(Sigma_sc[ipk])), Z_eff=Z_eff,
        Z_peak_hwhm=Z_peak_hwhm, norm=norm_A, m1_grid=m1_grid,
        kk_err=kk_err, iters=it + 1
    )


def run_trackA_point(bath, t, ratio_a=0.5, gamma=1.0, audit_tails=False):
    """Run Track A self-consistent Dyson solver on an adaptive frequency grid
    with span = max(150*g_est, 12*e_est) and dnu <= g_est/10 (grid weight >= 98.9%;
    when audit_tails=True, also integrates outer incoherent tails |nu| in [span, 2000*T]
    to verify full 0th-moment (~0.998-1.000) and finite-cutoff 1st-moment sum rules).
    """
    p = bath.params_at_t(t)
    a_I = ratio_a * bath.a_B
    E_mf = 2.0 * np.pi * a_I * (1.0 + gamma) * N_DENS
    s0, _ = compute_exact_quantum_sigma(bath, np.array([0.0]), t, ratio_a=ratio_a, gamma=gamma, p=p)
    g_est = max(-float(np.imag(s0[0])), 1e-3 * E_mf)
    e_est = abs(float(np.real(s0[0])))
    span = max(150.0 * g_est, 12.0 * e_est)
    n_target = int(np.ceil(2.0 * span / (g_est / 10.0))) + 1
    n_pts = int(min(max(n_target, 1601), 2801))
    if n_pts % 2 == 0:
        n_pts += 1
    nu_grid = np.linspace(-span, span, n_pts)
    S1, _ = compute_exact_quantum_sigma(bath, nu_grid, t, ratio_a=ratio_a, gamma=gamma, p=p)
    res = solve_self_consistent_dyson(nu_grid, S1, E_mf)
    res['w_ginz'] = p['w_ginz']
    res['span'] = span

    if audit_tails:
        T_p = p['T']
        nu_pos_list = list(np.geomspace(span, 2000.0 * T_p, 120))
        nu_neg_list = list(-np.geomspace(span, 2000.0 * T_p, 120))
        if p['n_0'] > 1e-12:
            # Resolve narrow Bogoliubov emission/absorption poles at discrete k-quadrature nodes
            k_c_p = p['k_c']
            segs_p = [
                (np.log(1e-4 * k_c_p), np.log(0.5 * k_c_p), 16),
                (np.log(0.5 * k_c_p), np.log(3.0 * k_c_p), 16),
                (np.log(3.0 * k_c_p), np.log(12.0 * np.sqrt(T_p)), 26),
            ]
            ks_p = np.concatenate([
                np.exp(0.5 * (b - a) * np.polynomial.legendre.leggauss(n)[0] + 0.5 * (b + a))
                for a, b, n in segs_p
            ])
            offs = np.array([-100., -40., -15., -6., -2.5, -1., -0.4, -0.15, 0., 0.15, 0.4, 1., 2.5, 6., 15., 40., 100.])
            for kv in ks_p:
                ek = 0.5 * kv ** 2
                eI = 0.5 * gamma * kv ** 2
                Ek = np.sqrt(ek * (ek + 2.0 * bath.g_B * p['n_0']))
                gB = max(0.5 * bath.gam_B(kv, p), 1e-5)
                for center in (eI + Ek, eI - Ek):
                    for v0 in center + offs * gB:
                        if span < v0 < 2000.0 * T_p:
                            nu_pos_list.append(v0)
                        elif -2000.0 * T_p < v0 < -span:
                            nu_neg_list.append(v0)
        nu_pos = np.unique(nu_pos_list)
        nu_neg = np.unique(nu_neg_list)
        S_pos, _ = compute_exact_quantum_sigma(bath, nu_pos, t, ratio_a=ratio_a, gamma=gamma, p=p)
        S_neg, _ = compute_exact_quantum_sigma(bath, nu_neg, t, ratio_a=ratio_a, gamma=gamma, p=p)
        A_pos = -2.0 * np.imag(1.0 / (nu_pos - S_pos + 1j * 1e-12))
        A_neg = -2.0 * np.imag(1.0 / (nu_neg - S_neg + 1j * 1e-12))
        m0_tail = float((np.trapezoid(A_neg, nu_neg) + np.trapezoid(A_pos, nu_pos)) / (2.0 * np.pi))
        m1_tail = float((np.trapezoid(nu_neg * A_neg, nu_neg) + np.trapezoid(nu_pos * A_pos, nu_pos)) / (2.0 * np.pi))
        s_inf, _ = compute_exact_quantum_sigma(bath, np.array([1e6 * T_p]), t, ratio_a=ratio_a, gamma=gamma, p=p)
        res['m0_tot'] = res['norm'] + m0_tail
        res['m1_tot'] = res['m1_grid'] + m1_tail
        res['Sig_inf'] = float(np.real(s_inf[0]))
    return res, E_mf


def levinsen_above_Tc_gamma(t, eps_B, ratio_a):
    """Exact Levinsen et al. (PRA 96, 063622 (2017), arXiv:1708.09172v2) Eq. (13) and
    Appendix D Eq. (D6) for -Im Sigma_2(0, 0) above T_c at equal mass (m_I = m_B).
    Simplifies algebraically to (2/pi) * a^2 * T^2 * [Li_2(z) + 0.5 * ln^2(1 - z)].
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
    print("\n" + "=" * 84)
    print("SECTION 2: CALIBRATED MONOTONE-SLOPE PRS 3D O(2) EOS, SUM RULES & LEVINSEN BENCHMARKS")
    print("=" * 84)
    eos = CalibratedO2EOS()
    print(f"PRS Table I Monotone-Slope Fit (exact published errors, 52 theta-consistent rows): "
          f"lp(0) = {eos.lp0_fit:.4f} (PRS: 1.8(1)), chi2_red(52) = {eos.fit_chi2_red_52:.3f}, "
          f"chi2_red(all 53) = {eos.fit_chi2_red_all53:.3f}")
    print(f"  Excluded theta-inconsistent Table I row X=-0.3064: tab=-0.0875(3), 0.5*(th+X-th0)=-0.0922, "
          f"fit={eos.outlier_fit_lam:.4f} ({eos.outlier_pull:+.1f} sigma)")
    assert 1.70 <= eos.lp0_fit <= 1.90
    assert eos.fit_chi2_red_52 < 1.2

    # Verify strict monotonicity of lp(X) on X <= 0, C^1 continuity across X = 0, and fallback continuity
    X_chk = np.array([-3.0, -1.0, -0.3, -0.1, -0.05, -0.02, -0.01, -0.003, 0.0])
    _, lp_chk = eos._eval_neg(-X_chk, eos._pn)
    assert np.all(np.diff(lp_chk) > 0), f"Non-monotone lp(X) on X<=0: {lp_chk}"
    # Verify exact normal-phase MF derivative numerically
    dx = 1e-5
    _, lm_p, lp_mf = eos._mf_normal(-2.0)
    _, lm_hi, _ = eos._mf_normal(-2.0 + dx)
    _, lm_lo, _ = eos._mf_normal(-2.0 - dx)
    assert abs((lm_hi - lm_lo) / (2.0 * dx) - lp_mf) < 1e-8
    # Verify continuous fallback across lam_min and lam_max
    d_lo_in = eos.eval_at_lam(eos.lam_min + 1e-4)
    d_lo_out = eos.eval_at_lam(eos.lam_min - 1e-4)
    d_hi_in = eos.eval_at_lam(eos.lam_max - 1e-4)
    d_hi_out = eos.eval_at_lam(eos.lam_max + 1e-4)
    assert abs(d_lo_in['X'] - d_lo_out['X']) / abs(d_lo_in['X']) < 0.01
    assert abs(d_hi_in['X'] - d_hi_out['X']) / abs(d_hi_in['X']) < 0.01
    print(f"  EOS boundary continuity verified: lam_min={eos.lam_min:.3f} (dX/X={abs(d_lo_in['X']-d_lo_out['X'])/abs(d_lo_in['X']):.2e}), "
          f"lam_max={eos.lam_max:.3f} (dX/X={abs(d_hi_in['X']-d_hi_out['X'])/abs(d_hi_in['X']):.2e})")

    bath = QuantumCriticalBoseBath(eos, eps_B=0.01, A_m=mc1['A_m'], w_star=mc1['w_star'], c_L=2.0)
    # Verify smooth Ginzburg turn-off continuity as t -> 0+
    wg_tiny = bath.params_at_t(1e-4)['w_ginz']
    assert abs(wg_tiny - 1.0) < 1e-6, f"w_ginz(1e-4) discontinuity: {wg_tiny}"

    # 2.1 Sector sum-rule checks (explicitly distinguishing IR critical vs UV RPA sectors)
    print("\nBath Sector Sum-Rule Checks (eps_B = 0.01):")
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
        print(f"  t={t:+5.1f} (w_ginz={p['w_ginz']:.4f}): IR chi_crit(0,0)/chi_T_PRS = {chi_comp/p['chi_T']:.6f} (err={err_comp:.1e}); "
              f"UV f-sum LHS/RHS = {f_lhs/f_rhs:.6f} (err={err_f:.1e})")
        assert err_comp < 1e-4
        assert err_f < 2e-3

    # 2.2 Internal quadrature check of im_Pi0 against Levinsen et al. (1708.09172v2) Eq. (13)/(D6)
    T_50 = 1.5
    Delta_50 = solve_ideal_bose_gap(T_50)
    a_I = 0.5 * bath.a_B
    T_v = 4.0 * np.pi * a_I
    E_mf_eq = T_v * N_DENS
    ks = np.geomspace(1e-3, 12.0, 400)
    eps_ks = 0.5 * ks ** 2
    im_pi = np.array([float(im_Pi0(ek, k, Delta_50, T_50)) for k, ek in zip(ks, eps_ks)])
    nb_vals = 1.0 / np.expm1(np.minimum(eps_ks / T_50, 80.0))
    our_im = float(T_v ** 2 * np.trapezoid((ks ** 2 / (2.0 * np.pi ** 2)) * nb_vals * im_pi, ks))
    lev_im = levinsen_above_Tc_gamma(50.0, 0.01, 0.5)
    z_50 = np.exp(-Delta_50 / T_50)
    lev_simp = (2.0 / np.pi) * (a_I ** 2) * (T_50 ** 2) * (spence(1.0 - z_50) + 0.5 * np.log(1.0 - z_50) ** 2)
    assert abs(lev_im - lev_simp) / lev_simp < 1e-13
    err_lev = abs(our_im - lev_im) / lev_im
    print(f"\nStandalone im_Pi0 Quadrature Check at T/T_c = 1.5 (does NOT test Track A solver):")
    print(f"  Levinsen (1708.09172v2) Eq. (13)/(D6) = {lev_im/E_mf_eq:.6f} E_mf, bare im_Pi0 integral = {our_im/E_mf_eq:.6f} E_mf (rel_err={err_lev:.1e})")
    assert err_lev < 5e-4

    # 2.3 DIRECT TRACK A SOLVER ASYMPTOTIC BENCHMARK AT T/T_c = 1.5 AS eps_B -> 0
    print("\nDirect Track A Solver Dilute-Limit Convergence Test at T/T_c = 1.5 (gamma=1.0, a/a_B=0.5):")
    print("  eps_B  |    t   | w_ginz  | Track A HWHM/E_mf | Lev Eq.(13)/(D6) | HWHM/Lev | m0_grid")
    ratios_dil = []
    for eps_b_val in [0.01, 0.003, 0.001]:
        b_e = QuantumCriticalBoseBath(eos, eps_B=eps_b_val, A_m=mc1['A_m'], w_star=mc1['w_star'], c_L=2.0)
        t_v = 0.5 / eps_b_val
        res_e, E_mf_e = run_trackA_point(b_e, t_v, ratio_a=0.5, gamma=1.0)
        lev_e = levinsen_above_Tc_gamma(t_v, eps_b_val, 0.5) / E_mf_e
        rat_e = (res_e['hwhm'] / E_mf_e) / lev_e
        ratios_dil.append(rat_e)
        print(f"  {eps_b_val:6.4f} | {t_v:+6.1f} | {res_e['w_ginz']:7.2e} | {res_e['hwhm']/E_mf_e:17.5f} | {lev_e:16.5f} | {rat_e:8.4f} | {res_e['norm']:7.5f}")
        assert abs(res_e['norm'] - 1.0) < 0.015
    assert ratios_dil[0] < ratios_dil[1] < ratios_dil[2] <= 1.006
    assert abs(ratios_dil[2] - 1.0) < 0.01

    # =========================================================================
    # SECTION 3: TRACK A — PHENOMENOLOGICAL IR-UV MATCHED CRITICAL-BATH DYSON
    # =========================================================================
    print("\n" + "=" * 84)
    print("SECTION 3: TRACK A — PHENOMENOLOGICAL IR-UV MATCHED CRITICAL-BATH DYSON MODEL")
    print("=" * 84)
    t_list_eq = [-50.0, -25.0, -15.0, -5.0, -3.0, -2.0, -1.0, -0.5, -0.1, 0.0,
                 0.1, 0.5, 1.0, 2.0, 3.0, 5.0, 15.0, 50.0, 100.0]
    t_list_uneq = [-50.0, -25.0, -15.0, -5.0, -3.0, -2.0, -1.0, -0.5, -0.1, 0.0,
                   0.1, 0.5, 1.0, 2.0, 3.0, 5.0, 15.0, 50.0]
    w_G = 0.5 * bath.g_B ** 2
    ratio_a = 0.5

    for gamma, label, t_list in [
        (1.0, "Equal mass m_I=m_B (39K)", t_list_eq),
        (23.0 / 40.0, "Heavy m_I/m_B=40/23 (40K-23Na)", t_list_uneq),
        (87.0 / 40.0, "Light m_I/m_B=40/87 (40K-87Rb)", t_list_uneq),
    ]:
        a_I = ratio_a * bath.a_B
        E_mf = 2.0 * np.pi * a_I * (1.0 + gamma) * N_DENS
        print(f"\n--- {label} (gamma={gamma:.3f}, eps_B=0.01, a/a_B=0.5, E_mf={E_mf:.5f} T_c) ---")
        print("    t   | E_shift/E_mf | HWHM/E_mf | HWHM/w_G |  Z_eff | Z_pk*H | m0_grid  | KK_err  | Lev_Gam/E_mf | HWHM/Lev")
        res_map = {}
        for t in t_list:
            res, _ = run_trackA_point(bath, t, ratio_a=ratio_a, gamma=gamma)
            res_map[t] = res
            if gamma == 1.0 and t > 0:
                lev_v = levinsen_above_Tc_gamma(t, 0.01, ratio_a) / E_mf
                lev_str = f"{lev_v:12.5f} | {(res['hwhm']/E_mf)/lev_v:8.4f}"
            else:
                lev_str = "         --- |      ---"
            print(f"{t:+7.1f} | {res['nu_peak']/E_mf:+12.5f} | {res['hwhm']/E_mf:9.5f} | {res['hwhm']/w_G:8.4f} | "
                  f"{res['Z_eff']:6.4f} | {res['Z_peak_hwhm']:6.4f} | {res['norm']:8.5f} | {res['kk_err']:7.1e} | {lev_str}")
            assert abs(res['norm'] - 1.0) < 0.012, f"Sum rule violated at gamma={gamma}, t={t}: {res['norm']}"
            assert res['kk_err'] < 0.03, f"KK error too large at gamma={gamma}, t={t}: {res['kk_err']}"

        e_jump = abs(res_map[0.1]['nu_peak'] - res_map[-0.1]['nu_peak']) / E_mf
        assert e_jump < 0.015
        if gamma == 1.0:
            assert res_map[0.0]['Z_eff'] > 1.02
            r_list = [(res_map[tv]['hwhm'] / E_mf) / (levinsen_above_Tc_gamma(tv, 0.01, ratio_a) / E_mf)
                      for tv in [1.0, 5.0, 15.0, 50.0, 100.0]]
            assert all(r_list[i] < r_list[i + 1] for i in range(len(r_list) - 1)), f"Non-monotonic convergence: {r_list}"
            assert r_list[-1] < 1.0 and r_list[-1] > 0.95

    # 3.2 Full Spectral-Weight (0th Moment) & Finite-Cutoff First-Moment Audit (Grid + Outer Tails)
    print("\n--- Track A Full 0th-Moment (Grid + Outer Tail) & First-Moment Sum-Rule Audit (a/a_B=0.5) ---")
    print("  case           | m0_grid  | m0_tot   | m1_tot/E_mf | Sig_inf(k_max)/E_mf")
    for lbl, g_v, t_v, km_v in [
        ("eq t=-5.0",     1.0,        -5.0, 1.0),
        ("eq t= 0.0 k=1", 1.0,         0.0, 1.0),
        ("eq t= 0.0 k=.5",1.0,         0.0, 0.5),
        ("eq t= 0.0 k=2", 1.0,         0.0, 2.0),
        ("eq t=+50.0",    1.0,        50.0, 1.0),
        ("hvy t=-50.0",   23.0/40.0, -50.0, 1.0),
        ("hvy t= 0.0",    23.0/40.0,   0.0, 1.0),
        ("lgt t= 0.0",    87.0/40.0,   0.0, 1.0),
        ("lgt t=+50.0",   87.0/40.0,  50.0, 1.0),
    ]:
        b_t = QuantumCriticalBoseBath(eos, eps_B=0.01, A_m=mc1['A_m'], w_star=mc1['w_star'], c_L=2.0, k_match_factor=km_v)
        rt, Emf_t = run_trackA_point(b_t, t_v, ratio_a=0.5, gamma=g_v, audit_tails=True)
        print(f"  {lbl:14s} | {rt['norm']:8.5f} | {rt['m0_tot']:8.5f} | {rt['m1_tot']/Emf_t:+11.4f} | {rt['Sig_inf']/Emf_t:+19.4f}")
        assert abs(rt['m0_tot'] - 1.0) < 0.0035, f"Full 0th moment off at {lbl}: {rt['m0_tot']}"

    # 3.3 Coupling-strength scan at t = 0, gamma = 1.0
    print("\n--- Coupling-Strength Scan at t = 0 (gamma=1.0, eps_B=0.01) ---")
    print("  a/a_B | E_shift/E_mf | HWHM/E_mf | HWHM/w_G |  Z_eff | eta_est(c_L=2) | m0_grid")
    b_F_ref = 1.0 - 2.0 / 3.0
    for ra in [0.25, 0.5, 1.0, 2.0]:
        res, E_mf = run_trackA_point(bath, 0.0, ratio_a=ra, gamma=1.0)
        eta_c = (LP0_PRS ** 2 * b_F_ref) / (12.0 * np.pi ** 2 * mc1['A_m'] ** 2) * 4.0 * (ra ** 2)
        print(f"  {ra:5.2f} | {res['nu_peak']/E_mf:+12.5f} | {res['hwhm']/E_mf:9.5f} | {res['hwhm']/w_G:8.4f} | "
              f"{res['Z_eff']:6.4f} | {eta_c:14.5f} | {res['norm']:7.5f}")
        assert abs(res['norm'] - 1.0) < 0.012

    # 3.4 Explicit Scheme-Sensitivity Scan at t = 0 (quantifying O(1) k_m/k_c uncertainty!)
    print("\n--- Matching-Scheme & Parameter Sensitivity at t = 0 (gamma=1.0, eps_B=0.01, a/a_B=0.5) ---")
    e_km, h_km = {}, {}
    for c_L_v, km_v, am_v in [(0.0, 1.0, mc1['A_m']), (2.0, 1.0, mc1['A_m']), (2.8, 1.0, mc1['A_m']),
                              (2.0, 0.5, mc1['A_m']), (2.0, 2.0, mc1['A_m']), (2.0, 1.0, 0.526)]:
        b_s = QuantumCriticalBoseBath(eos, eps_B=0.01, A_m=am_v, w_star=mc1['w_star'], c_L=c_L_v, k_match_factor=km_v)
        res, E_mf = run_trackA_point(b_s, 0.0, ratio_a=0.5, gamma=1.0)
        print(f"  c_L={c_L_v:3.1f}, k_m/k_c={km_v:3.1f}, A_m={am_v:.3f}: E_shift/E_mf={res['nu_peak']/E_mf:+.5f}, "
              f"HWHM/E_mf={res['hwhm']/E_mf:.5f}, Z_eff={res['Z_eff']:.4f}, m0_grid={res['norm']:.5f}")
        if c_L_v == 2.0 and abs(am_v - mc1['A_m']) < 1e-6:
            e_km[km_v] = res['nu_peak'] / E_mf
            h_km[km_v] = res['hwhm'] / E_mf
        assert abs(res['norm'] - 1.0) < 0.012
    print(f"  -> Explicit k_m/k_c in [0.5, 2.0] scheme uncertainty: E_shift varies {abs(e_km[2.0]/e_km[0.5]):.2f}x "
          f"({e_km[0.5]:+.5f} to {e_km[2.0]:+.5f} E_mf); HWHM varies {h_km[2.0]/h_km[0.5]:.2f}x "
          f"({h_km[0.5]:.5f} to {h_km[2.0]:.5f} E_mf).")
    return eos


# =============================================================================
# SECTION 4: TRACK B — STRONG-COUPLING CRITICAL-BATH SELF-CONSISTENT T-MATRIX
# =============================================================================
def _ang_avg(A, B):
    small = np.abs(B) < 1e-3 * np.abs(A)
    B_s = np.where(small, 1.0, B)
    val_log = np.log((A + B_s) / (A - B_s)) / (2.0 * B_s)
    val_ser = 1.0 / A + (B ** 2) / (3.0 * A ** 3)
    return np.where(small, val_ser, val_log)


def _measure_spectrum(om_grid, A_om, E_n, Sigma=None):
    dom = om_grid[1] - om_grid[0]
    Nom = len(om_grid)
    norm = float(np.trapezoid(A_om, om_grid) / (2.0 * np.pi))
    ipk = int(np.argmax(A_om))
    if 0 < ipk < Nom - 1:
        y0, y1, y2 = A_om[ipk - 1], A_om[ipk], A_om[ipk + 1]
        den = y0 - 2.0 * y1 + y2
        delta = 0.5 * (y0 - y2) / den if abs(den) > 1e-18 else 0.0
        E_peak = float(om_grid[ipk] + np.clip(delta, -0.5, 0.5) * dom)
    else:
        E_peak = float(om_grid[ipk])

    half = 0.5 * A_om[ipk]
    li = np.where(A_om[:ipk] <= half)[0]
    ri = np.where(A_om[ipk:] <= half)[0]
    if len(li) > 0 and len(ri) > 0:
        il = li[-1]
        wl = om_grid[il] + (half - A_om[il]) / max(A_om[il + 1] - A_om[il], 1e-18) * dom
        ir_i = ipk + ri[0]
        wr = om_grid[ir_i - 1] + (A_om[ir_i - 1] - half) / max(A_om[ir_i - 1] - A_om[ir_i], 1e-18) * dom
        hwhm = float(0.5 * (wr - wl))
    else:
        hwhm = max(-float(np.imag(Sigma[ipk])), 0.02 * E_n) if Sigma is not None else np.nan

    Z_eff = np.nan
    if Sigma is not None:
        dRe = np.gradient(np.real(Sigma), dom)
        Z_eff = float(1.0 / (1.0 - dRe[ipk]))

    # Detect any distinct secondary peak separated by > 0.3 E_n with height >= 5% of main peak
    sec_E_En, sec_ratio = np.nan, 0.0
    for j in range(1, Nom - 1):
        if A_om[j] > A_om[j - 1] and A_om[j] > A_om[j + 1]:
            if abs(om_grid[j] - E_peak) > 0.3 * E_n and A_om[j] > sec_ratio * A_om[ipk]:
                sec_ratio = float(A_om[j] / A_om[ipk])
                sec_E_En = float(om_grid[j] / E_n)
    if sec_ratio < 0.05:
        sec_E_En, sec_ratio = np.nan, 0.0

    return dict(E_peak=E_peak, E_peak_En=E_peak / E_n, HWHM=hwhm, HWHM_En=hwhm / E_n,
                Z_eff=Z_eff, norm=norm, sec_E_En=sec_E_En, sec_ratio=sec_ratio)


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

    def bath_distribution(self, T_over_Tc, nq1=18, nq2=28):
        T = T_over_Tc
        t = (T - 1.0) / self.eps_B
        k_c = T * self.g_B
        d = self.eos.eval_at_T(T, self.eps_B)
        scale_n = T ** 2 * self.g_B
        n_cnd = min(scale_n * d['f0'], N_DENS) if d['X'] > 0 else 0.0
        is_sf = (d['X'] > 0) and (n_cnd > 1e-12)

        if is_sf:
            inv_xi = k_c * d['inv_xi']
            w_ginz = 1.0 / (1.0 + (inv_xi / max(k_c, 1e-12)) ** 2)
        else:
            Delta_id = solve_ideal_bose_gap(T)
            Delta_cl_id = 2.0 * np.pi ** 2 * ((N_DENS * (T ** 1.5 - 1.0)) / T) ** 2
            Delta_prs = d['theta'] * T ** 2 * self.g_B ** 2
            Delta_q = max(Delta_prs + max(0.0, Delta_id - Delta_cl_id), 1e-10)
            inv_xi_crit = k_c * d['inv_xi']
            inv_xi_q = np.sqrt(2.0 * Delta_q)
            w_c = 1.0 / (1.0 + (abs(d['X']) / 0.25) ** 2)
            inv_xi = w_c * inv_xi_crit + (1.0 - w_c) * inv_xi_q
            if T > 1.0 + 1e-12:
                G_g = self.g_B * exact_Pi0_zero(Delta_id, T)
                w_ginz = (G_g ** 2) / (1.0 + G_g ** 2)
            else:
                w_ginz = 1.0

        q_min = 1e-3 * max(k_c, 0.05)
        q_mid = max(k_c, inv_xi, 0.15)
        q_max = 9.0 * np.sqrt(T)
        x1, w1 = np.polynomial.legendre.leggauss(nq1)
        x2, w2 = np.polynomial.legendre.leggauss(nq2)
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
            E_q_occ = E_q
            u2_q = 0.5 * ((eps_q + self.g_B * n_cnd) / E_bog + 1.0)
            v2_q = u2_q - 1.0
            x_e = np.minimum(E_q_occ / T, 80.0)
            n_b = np.where(x_e > 55.0, 0.0, 1.0 / np.expm1(np.maximum(x_e, 1e-12)))
            n_th_raw = float(np.sum(w_q * (u2_q * n_b + v2_q * (1.0 + n_b))))
            n_th_target = max(0.0, N_DENS - n_cnd)
            if n_th_raw > 1e-12:
                n_b = n_b * (n_th_target / n_th_raw)
        else:
            # Separate chemical-potential gap Delta_gap = 0.5*inv_xi^2 (only in n_B)
            # from physical kinetic dispersion E_q (used in Pi_pair and Om = om + E_q)
            # so Delta_gap cancels analytically between external and internal bosons!
            q2_eff = q ** 2 + inv_xi ** 2
            anom = (np.maximum(q2_eff, 1e-20) / (q2_eff + k_c ** 2)) ** (-0.5 * ETA_O2)
            E_q = eps_q * (1.0 + w_ginz * (S_PRS * anom - 1.0) / (1.0 + (q / k_c) ** 2))
            E_q_occ = E_q + 0.5 * inv_xi ** 2
            u2_q = np.ones_like(q)
            v2_q = np.zeros_like(q)
            x_e = np.minimum(E_q_occ / T, 80.0)
            n_b = np.where(x_e > 55.0, 0.0, 1.0 / np.expm1(np.maximum(x_e, 1e-12)))
            n_th_raw = float(np.sum(w_q * n_b))
            if n_th_raw > 1e-12:
                n_b = n_b * (N_DENS / n_th_raw)

        return dict(T=T, t=t, k_c=k_c, n_cnd=n_cnd, inv_xi=inv_xi,
                    q=q, w_q=w_q, E_q=E_q, n_q=n_b, u2_q=u2_q, v2_q=v2_q, is_sf=is_sf)

    def eval_pair_propagator(self, b, P_grid, Om_grid, shift_E, shift_G):
        PP, OO = np.meshgrid(P_grid, Om_grid, indexing='ij')
        P_flat, O_flat = PP.ravel(), OO.ravel()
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

        term_p = u2 * nq * _ang_avg(A_p, B)
        # Only compute dispersion-renormalization term_c0 if E_q differs from eps_q (or u2 != 1)
        if b['is_sf'] or np.max(np.abs(b['E_q'] - 0.5 * b['q'] ** 2)) > 1e-6:
            term_c0 = u2 * _ang_avg(A_p, B) - _ang_avg(A_vac, B)
        else:
            term_c0 = 0.0
        if b['is_sf'] and np.any(v2 > 1e-12):
            A_m = z_row + Eq - 0.5 * self.gamma * (q ** 2 + P_row ** 2)
            dPi = np.dot(wq, term_p + v2 * nq * _ang_avg(A_m, B) + term_c0)
        else:
            dPi = np.dot(wq, term_p + term_c0)

        return (Pi_vac + dPi).reshape(len(P_grid), len(Om_grid))

    def build_pair_propagator_interp(self, b, P_max, om_grid, shift_E, shift_G):
        """Dense non-uniform Om_grid concentrated on [-6 E_n, +6 E_n] (dOm ~ 0.075 E_n),
        eliminating the coarse-grid interpolation artifact that previously caused sum_rule > 1.
        """
        E_n = self.E_n_red
        P_grid = np.concatenate([[0.0], np.geomspace(1e-2, P_max, 20)])
        Om_min = om_grid[0] - (b['E_q'][-1] if b['is_sf'] else 0.0) - 1.0
        Om_max = om_grid[-1] + b['E_q'][-1] + 1.0
        lo_c = max(Om_min + 0.5, -6.0 * E_n)
        hi_c = min(Om_max - 0.5,  6.0 * E_n)
        Om_grid = np.concatenate([
            np.linspace(Om_min, lo_c, 22, endpoint=False),
            np.linspace(lo_c, hi_c, 160, endpoint=False),
            np.linspace(hi_c, Om_max, 42)
        ])
        Pi_2d = self.eval_pair_propagator(b, P_grid, Om_grid, shift_E, shift_G)
        ir = RegularGridInterpolator((P_grid, Om_grid), np.real(Pi_2d), bounds_error=False, fill_value=None)
        ii = RegularGridInterpolator((P_grid, Om_grid), np.imag(Pi_2d), bounds_error=False, fill_value=None)
        return ir, ii

    def compute_pole_sctm(self, T_over_Tc, inv_kna, om_grid, n_sc_iter=14):
        """Pole-shifted Critical-Bath Self-Consistent T-Matrix (fine non-uniform Om grid)."""
        b = self.bath_distribution(T_over_Tc)
        inv_Tv = self.m_r * (inv_kna * K_N) / (2.0 * np.pi)
        q, wq, Eq, nq, u2, v2 = b['q'], b['w_q'], b['E_q'], b['n_q'], b['u2_q'], b['v2_q']
        P_max = q[-1] + 0.5
        Nq, Nom = len(q), len(om_grid)
        P_mat = np.broadcast_to(q[:, None], (Nq, Nom)).ravel()
        pts_p = np.column_stack([P_mat, (om_grid[None, :] + Eq[:, None]).ravel()])
        pts0 = np.column_stack([np.zeros_like(om_grid), om_grid])
        has_v2 = b['is_sf'] and np.any(v2 > 1e-12)
        pts_m = np.column_stack([P_mat, (om_grid[None, :] - Eq[:, None]).ravel()]) if has_v2 else None

        shift_E = 0.0
        shift_G = 0.15 * self.E_n_red

        for sc in range(n_sc_iter):
            ir, ii = self.build_pair_propagator_interp(b, P_max, om_grid, shift_E, shift_G)
            if b['n_cnd'] > 0.0:
                Sig_0 = b['n_cnd'] / (inv_Tv - (ir(pts0) + 1j * ii(pts0)))
            else:
                Sig_0 = np.zeros(Nom, dtype=complex)
            Pi_p = (ir(pts_p) + 1j * ii(pts_p)).reshape(Nq, Nom)
            Sig_1 = np.dot(wq * u2 * nq, 1.0 / (inv_Tv - Pi_p))
            if has_v2:
                Pi_m = (ir(pts_m) + 1j * ii(pts_m)).reshape(Nq, Nom)
                Sig_1 = Sig_1 + np.dot(wq * v2 * (1.0 + nq), 1.0 / (inv_Tv - Pi_m))
            Sigma = Sig_0 + Sig_1
            A_om = -2.0 * np.imag(1.0 / (om_grid - Sigma + 1j * 1e-6))
            m = _measure_spectrum(om_grid, A_om, self.E_n_red, Sigma=Sigma)
            new_E = m['E_peak']
            new_G = max(m['HWHM'], 0.015 * self.E_n_red)
            if abs(new_E - shift_E) < 2e-3 * self.E_n_red and abs(new_G - shift_G) < 2e-3 * self.E_n_red:
                shift_E, shift_G = new_E, new_G
                break
            shift_E = 0.5 * shift_E + 0.5 * new_E
            shift_G = 0.5 * shift_G + 0.5 * new_G

        m['T_over_Tc'] = T_over_Tc
        m['t'] = b['t']
        m['n_cnd_frac'] = b['n_cnd'] / N_DENS
        m['HWHM_T'] = m['HWHM'] / b['T']
        m['iters'] = sc + 1
        return m

    def prepare_full_spectral_kernel(self, T_over_Tc, om_grid, gmol_En=0.0):
        """Precompute bare pair propagator Pi_0(q_i, Om_u) ONCE at T >= Tc for fast exact
        FFT convolution Pi_full(q_i, Om) = int (dw'/2pi) A_I(0, w') Pi_0(q_i, Om - w').
        Optional gmol_En > 0 adds diagnostic pair/dimer thermal damping (uncontrolled probe).
        """
        b = self.bath_distribution(T_over_Tc)
        E_n = self.E_n_red
        dom = om_grid[1] - om_grid[0]
        q, wq, Eq, nq = b['q'], b['w_q'], b['E_q'], b['n_q']
        # Keep all thermally populated q modes (covers >99.999% of density)
        w_n = wq * nq
        mask_q = (w_n > 1e-10 * np.max(w_n)) & (Eq <= max(14.0, 6.0 * b['T'] / E_n) * E_n)
        q_s, wq_s, Eq_s, nq_s = q[mask_q], wq[mask_q], Eq[mask_q], nq[mask_q]
        Om_lo = om_grid[0] - 4.0 * E_n
        Om_hi = om_grid[-1] + float(np.max(Eq_s)) + 2.0 * E_n
        Om_u = np.arange(Om_lo, Om_hi + 0.5 * dom, dom)
        eta = max(gmol_En * E_n, 0.005 * E_n)
        Pi0_s = self.eval_pair_propagator(b, q_s, Om_u, 0.0, eta)

        N_om, N_u = len(om_grid), len(Om_u)
        M = 1 << int(np.ceil(np.log2(N_u + N_om)))
        Pi0_pad = np.zeros((len(q_s), M), dtype=complex)
        Pi0_pad[:, :N_u] = Pi0_s
        Pi0_pad[:, N_u:N_u + N_om // 2] = Pi0_s[:, -1:]
        Pi0_pad[:, M - N_om // 2:] = Pi0_s[:, :1]
        Pi0_fft = np.fft.fft(Pi0_pad, axis=1)

        pos = (om_grid[None, :] + Eq_s[:, None] - Om_u[0]) / dom
        idx0 = np.clip(np.floor(pos).astype(int), 0, N_u - 2)
        frac = pos - idx0
        rows = np.arange(len(q_s))[:, None]
        return dict(b=b, om_grid=om_grid, dom=dom, q_s=q_s, wq_s=wq_s, Eq_s=Eq_s, nq_s=nq_s,
                    Om_u=Om_u, N_u=N_u, M=M, Pi0_s=Pi0_s, Pi0_fft=Pi0_fft,
                    idx0=idx0, frac=frac, rows=rows)

    def solve_full_spectral_from_kernel(self, ker, inv_kna, max_iter=25):
        om_grid, dom = ker['om_grid'], ker['dom']
        N_om, N_u, M = len(om_grid), ker['N_u'], ker['M']
        i0_om = int(np.argmin(np.abs(om_grid)))
        inv_Tv = self.m_r * (inv_kna * K_N) / (2.0 * np.pi)
        A = 2.0 * (0.3 * self.E_n_red) / (om_grid ** 2 + (0.3 * self.E_n_red) ** 2)
        Sig_prev = None
        for it in range(max_iter):
            norm_A = float(np.trapezoid(A, om_grid) / (2.0 * np.pi))
            A_pad = np.zeros(M)
            A_pad[:N_om] = A / max(norm_A, 1e-6)
            A_fft = np.fft.fft(np.roll(A_pad, -i0_om))
            Pi_conv = np.fft.ifft(ker['Pi0_fft'] * A_fft[None, :], axis=1)[:, :N_u] * (dom / (2.0 * np.pi))
            Pi_p = (1.0 - ker['frac']) * Pi_conv[ker['rows'], ker['idx0']] + ker['frac'] * Pi_conv[ker['rows'], ker['idx0'] + 1]
            Sig = np.dot(ker['wq_s'] * ker['nq_s'], 1.0 / (inv_Tv - Pi_p))
            if Sig_prev is not None:
                Sig = 0.5 * Sig_prev + 0.5 * Sig
            Sig_prev = Sig
            A_new = -2.0 * np.imag(1.0 / (om_grid - Sig + 1j * 1e-5))
            diff = np.max(np.abs(A_new - A)) / max(np.max(A_new), 1e-12)
            A = A_new
            if diff < 1e-4:
                break
        m = _measure_spectrum(om_grid, A, self.E_n_red, Sigma=Sig)
        m['iters'] = it + 1
        return m

    def compute_nsctm_dense(self, T_over_Tc, inv_kna, om_grid, eta_En=0.01):
        """Bare non-self-consistent 1-boson T-matrix on a dense 160-pt q-grid (diagnostic)."""
        b = self.bath_distribution(T_over_Tc, nq1=50, nq2=110)
        E_n = self.E_n_red
        q, wq, Eq, nq = b['q'], b['w_q'], b['E_q'], b['n_q']
        P_grid = np.concatenate([[0.0], np.geomspace(1e-2, q[-1] + 0.5, 24)])
        Om_grid = np.concatenate([
            np.linspace(om_grid[0] - 1.0, 6.0 * E_n, 320, endpoint=False),
            np.linspace(6.0 * E_n, om_grid[-1] + Eq[-1] + 1.0, 60)
        ])
        Pi2 = self.eval_pair_propagator(b, P_grid, Om_grid, 0.0, eta_En * E_n)
        ir = RegularGridInterpolator((P_grid, Om_grid), np.real(Pi2), bounds_error=False, fill_value=None)
        ii = RegularGridInterpolator((P_grid, Om_grid), np.imag(Pi2), bounds_error=False, fill_value=None)
        Nq, Nom = len(q), len(om_grid)
        pts = np.column_stack([np.broadcast_to(q[:, None], (Nq, Nom)).ravel(),
                               (om_grid[None, :] + Eq[:, None]).ravel()])
        Pi_p = (ir(pts) + 1j * ii(pts)).reshape(Nq, Nom)
        inv_Tv = self.m_r * (inv_kna * K_N) / (2.0 * np.pi)
        Sig = np.dot(wq * nq, 1.0 / (inv_Tv - Pi_p))
        A = -2.0 * np.imag(1.0 / (om_grid - Sig + 1j * 1e-5))
        return _measure_spectrum(om_grid, A, E_n, Sigma=Sig)


def verify_section4_trackB(eos):
    print("\n" + "=" * 84)
    print("SECTION 4: TRACK B — STRONG-COUPLING CRITICAL-BATH T-MATRIX & DIAGNOSTIC HIERARCHY")
    print("=" * 84)

    # Benchmark 1: Cambridge Box 39K (2508.06493v2, Figs. 1-2) at T = T_c across FULL resonance
    # Exact experimental coordinates extracted from Fig. 2 vector data (T/T_c ~ 1):
    exp_fig2 = {
        -1.58: ("-0.162", "0.227"),
        -0.98: ("-0.197", "0.300"),
        -0.56: ("-0.205", "0.412"),
        -0.26: ("-0.187", "0.549"),
        -0.10: ("  --- ", "  --- "),
         0.00: ("-0.157", "0.648"),
         0.16: ("-0.118", "0.816 (max plotted)"),
         0.40: ("  gap ", "  gap (text: max~0.4)"),
         0.68: ("+0.337", "0.597 (1st rep. pt)"),
         0.99: ("+0.286", "0.327"),
    }
    x_list = list(exp_fig2.keys())
    cb_cam = FastCriticalBathTMatrix(eos, eps_B=0.0024, gamma=1.0)
    om_cam = np.linspace(-6.0 * cb_cam.E_n_red, 6.0 * cb_cam.E_n_red, 721)

    print("\n--- Benchmark 1A: Full-Spectral 1-Boson CB-SCTM vs Etrych et al. (2508.06493v2, Fig. 2) at T = T_c ---")
    print("  (gamma=1.0, eps_B=0.0024; exact 1-boson spectral convolution, NO pole-shift truncation)")
    print(" 1/(k_n a) | E_peak/E_n | HWHM/E_n |  Z_eff | m0_grid  | lower_peak(E/E_n, A2/A1) | Exp Fig.2 (Ep/En, HWHM/En)")
    ker0 = cb_cam.prepare_full_spectral_kernel(1.0, om_cam, gmol_En=0.0)
    fs_res = {}
    for x in x_list:
        r = cb_cam.solve_full_spectral_from_kernel(ker0, x)
        fs_res[x] = r
        sec_str = f"E={r['sec_E_En']:+.2f} ({r['sec_ratio']:.2f}x)" if np.isfinite(r['sec_E_En']) else "none (unimodal)"
        e_ep, e_hw = exp_fig2[x]
        print(f" {x:+9.2f} | {r['E_peak_En']:+10.4f} | {r['HWHM_En']:8.4f} | {r['Z_eff']:6.3f} | {r['norm']:8.5f} | "
              f"{sec_str:24s} | ({e_ep}, {e_hw})")
        assert 0.98 < r['norm'] < 1.000, f"Causal sum rule violated at {x}: {r['norm']}"

    # Assert and document the irreducible 1-boson disagreement across resonance!
    assert fs_res[-0.56]['HWHM_En'] > fs_res[0.0]['HWHM_En'] > fs_res[0.16]['HWHM_En'] > fs_res[0.40]['HWHM_En']
    print(f"  -> Explicit disagreement documented: even exact Full-Spectral 1-boson CB-SCTM peaks on the")
    print(f"     negative side at 1/(k_n a) ~ -0.56 ({fs_res[-0.56]['HWHM_En']:.3f} E_n), crosses E_p=0 prematurely near -0.15,")
    print(f"     and drops to {fs_res[0.0]['HWHM_En']:.3f} E_n (at 0.00), {fs_res[0.16]['HWHM_En']:.3f} E_n (at +0.16), and {fs_res[0.40]['HWHM_En']:.3f} E_n (at +0.40),")
    print("     whereas Etrych et al. Fig. 2 observe E_p < 0 through +0.16 (HWHM = 0.816 E_n) and width peak near +0.4.")

    # Benchmark 1B: Controlled 4-Level Diagnostic Decomposition at T = T_c (NOT a controlled solution!)
    print("\n--- Benchmark 1B: Diagnostic Decomposition at T = T_c (Pinpointing Missing Ingredients) ---")
    print("  NOTE: Levels (1)-(3) are parameter-free 1-boson T-matrix schemes; Level (4) adds a diagnostic")
    print("  thermal pair damping Gamma_mol (uncontrolled probe of omitted 2-boson dimer-bath scattering).")
    print(" 1/(k_n a) | (1) NSCTM (Ep, H)   | (2) Pole-SCTM (Ep, H, sec)   | (3) Full-Spec (Ep, H) | (4a) +0.30En (Ep,H,sec)  | (4b) +0.60En (Ep,H,sec)")
    ker30 = cb_cam.prepare_full_spectral_kernel(1.0, om_cam, gmol_En=0.30)
    ker60 = cb_cam.prepare_full_spectral_kernel(1.0, om_cam, gmol_En=0.60)
    diag_x = [-1.58, -0.98, -0.56, -0.26, 0.00, 0.16, 0.40, 0.68, 0.99]
    r60_map = {}
    for x in diag_x:
        r_ns = cb_cam.compute_nsctm_dense(1.0, x, om_cam, eta_En=0.01) if x in [-1.58, -0.56, 0.00, 0.40] else None
        r_ps = cb_cam.compute_pole_sctm(1.0, x, om_cam)
        r_fs = fs_res[x]
        r_30 = cb_cam.solve_full_spectral_from_kernel(ker30, x)
        r_60 = cb_cam.solve_full_spectral_from_kernel(ker60, x)
        r60_map[x] = r_60
        assert 0.98 < r_ps['norm'] < 1.000
        assert 0.98 < r_30['norm'] < 1.000
        assert 0.98 < r_60['norm'] < 1.000
        ns_s = f"{r_ns['E_peak_En']:+.2f}, {r_ns['HWHM_En']:.3f}  " if r_ns is not None else "    ---       "
        def s_tag(r):
            return f"2pk({r['sec_ratio']:.2f}x)" if np.isfinite(r['sec_E_En']) else "unimodal"
        ps_s = f"{r_ps['E_peak_En']:+.2f},{r_ps['HWHM_En']:.3f},{s_tag(r_ps):10s}"
        fs_s = f"{r_fs['E_peak_En']:+.2f}, {r_fs['HWHM_En']:.3f}"
        d30_s = f"{r_30['E_peak_En']:+.2f},{r_30['HWHM_En']:.3f},{s_tag(r_30):9s}"
        d60_s = f"{r_60['E_peak_En']:+.2f},{r_60['HWHM_En']:.3f},{s_tag(r_60):9s}"
        print(f" {x:+9.2f} | {ns_s:19s} | {ps_s:28s} | {fs_s:21s} | {d30_s:24s} | {d60_s}")
    assert r60_map[0.16]['HWHM_En'] > r60_map[0.00]['HWHM_En'] and r60_map[0.00]['E_peak_En'] < 0.0
    print("  -> Diagnostic verdict: (1) NSCTM fails even at -1.58 (undamped Bose-enhanced dimer pole);")
    print("     (2) Pole-SCTM hops erratically already at -0.26; (3) Full-Spectral 1-boson SCTM fixes hopping")
    print("     but still peaks at -0.56 and splits at 0.00; (4) adding thermal pair damping Gamma_mol=0.60 E_n")
    print("     delays splitting to +0.68, restores E_p(0)<0, and shifts peak width to +0.16 "
          f"({r60_map[0.16]['HWHM_En']:.3f} E_n), yet")
    print("     still falls well short of experiment (0.816 E_n at +0.16, peak near +0.4) -> multi-boson clusters needed.")

    # High-T unitary benchmark at T/Tc = 4.0 (citing arXiv:2508.06493v2 Eq. (D6)!)
    r4_ps = cb_cam.compute_pole_sctm(4.0, 0.0, om_cam)
    ker4 = cb_cam.prepare_full_spectral_kernel(4.0, om_cam, gmol_En=0.0)
    r4_fs = cb_cam.solve_full_spectral_from_kernel(ker4, 0.0)
    T4 = 4.0
    gam_p0_exact = (8.0 * np.sqrt(2.0) * N_DENS * np.sqrt(np.pi / T4)) / cb_cam.E_n_red
    gam_th_exact = (8.0 * N_DENS * np.sqrt(np.pi / T4)) / cb_cam.E_n_red
    print(f"\n  High-T Unitary Benchmark (T/T_c=4.0, 1/(k_n a)=0):")
    print(f"    Pole-SCTM (p=0):      E_peak/E_n = {r4_ps['E_peak_En']:+.4f}, HWHM/E_n = {r4_ps['HWHM_En']:.4f} "
          f"(HWHM/sqrt(2) = {r4_ps['HWHM_En']/np.sqrt(2.0):.4f}, m0={r4_ps['norm']:.5f})")
    print(f"    Full-Spec SCTM (p=0): E_peak/E_n = {r4_fs['E_peak_En']:+.4f}, HWHM/E_n = {r4_fs['HWHM_En']:.4f} "
          f"(HWHM/sqrt(2) = {r4_fs['HWHM_En']/np.sqrt(2.0):.4f}, m0={r4_fs['norm']:.5f})")
    print(f"    Exact high-T 2-body limit: p=0 virial = {gam_p0_exact:.4f} E_n, thermal-avg (2508.06493v2 Eq.(D6)) = {gam_th_exact:.4f} E_n (Exp Fig.2: 0.44-0.46 E_n)")
    assert 0.55 < r4_ps['HWHM_En'] < 0.75 and 0.55 < r4_fs['HWHM_En'] < 0.75
    assert 0.98 < r4_ps['norm'] < 1.000 and 0.98 < r4_fs['norm'] < 1.000

    # Benchmark 2: MIT 40K-23Na (1904.02685) at 1/(k_n a) = -0.3 (fine Pole-SCTM across BEC -> normal)
    print("\n--- Benchmark 2: MIT 40K-23Na (1904.02685) at 1/(k_n a) = -0.3 (gamma=0.575, eps_B=0.01) ---")
    cb_mit = FastCriticalBathTMatrix(eos, eps_B=0.01, gamma=23.0 / 40.0)
    om_mit = np.linspace(-5.0 * cb_mit.E_n_red, 5.0 * cb_mit.E_n_red, 601)
    print("  T/Tc |    t    | n0/n  | E_peak/E_n | HWHM/E_n | HWHM/T | HWHM/|E_p| | m0_grid  | it")
    mit_res = {}
    for Tr in [0.2, 0.4, 0.6, 0.8, 0.95, 0.97, 0.99, 1.00, 1.01, 1.03, 1.05, 1.2, 1.5]:
        r = cb_mit.compute_pole_sctm(Tr, -0.3, om_mit)
        mit_res[Tr] = r
        ratio_GE = r['HWHM_En'] / max(abs(r['E_peak_En']), 1e-4)
        print(f" {Tr:5.2f} | {r['t']:+7.2f} | {r['n_cnd_frac']:5.3f} | {r['E_peak_En']:+10.4f} | "
              f"{r['HWHM_En']:8.4f} | {r['HWHM_T']:6.3f} | {ratio_GE:10.3f} | {r['norm']:8.5f} | {r['iters']:2d}")
        assert 0.97 < r['norm'] < 1.000
    assert mit_res[0.2]['n_cnd_frac'] > mit_res[0.4]['n_cnd_frac'] > mit_res[0.6]['n_cnd_frac'] > mit_res[0.8]['n_cnd_frac'] > mit_res[0.95]['n_cnd_frac']
    assert mit_res[1.00]['HWHM_En'] / abs(mit_res[1.00]['E_peak_En']) > 3.0

    # Benchmark 3: Aarhus/Isaule (2402.04197) at eps_B = 0.0035, gamma = 1.0, 1/(k_n a) = -0.5
    print("\n--- Benchmark 3: Aarhus/Isaule (2402.04197) Parameters (gamma=1.0, eps_B=0.0035, 1/(k_n a)=-0.5) ---")
    cb_isa = FastCriticalBathTMatrix(eos, eps_B=0.0035, gamma=1.0)
    om_isa = np.linspace(-5.0 * cb_isa.E_n_red, 5.0 * cb_isa.E_n_red, 601)
    print("  T/Tc  |    t    | n0/n  | E_peak/E_n | HWHM/E_n | HWHM/|E_p| | m0_grid")
    for Tr in [0.2, 0.8, 0.9825, 1.00, 1.0175, 1.2]:
        r = cb_isa.compute_pole_sctm(Tr, -0.5, om_isa)
        ratio_GE = r['HWHM_En'] / max(abs(r['E_peak_En']), 1e-4)
        print(f" {Tr:6.4f} | {r['t']:+7.2f} | {r['n_cnd_frac']:5.3f} | {r['E_peak_En']:+10.4f} | "
              f"{r['HWHM_En']:8.4f} | {ratio_GE:10.3f} | {r['norm']:8.5f}")
        assert 0.97 < r['norm'] < 1.000


def main():
    t0 = time.time()
    mc1 = verify_part1_branch_point()
    eos = verify_section2_and_3(mc1)
    verify_section4_trackB(eos)
    print("\n" + "=" * 84)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Total runtime: {time.time() - t0:.2f} s")
    print("=" * 84)


if __name__ == "__main__":
    main()
