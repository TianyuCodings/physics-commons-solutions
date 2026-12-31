#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-002002 (PC-2002):
"Distinguishing a QCD critical endpoint with heavy-ion collision observables"
(Revision addressing all reviewer points on issue #14868.)

Verifies all theorems, exact algebraic identities, Pruneau-Gavin-Voloshin nu_dyn
equivalence and Li-Shi-Du cross-rapidity comparison, volume-fluctuation immunity
including the strongly intensive fourth-order combination S_4 = D_4 - 3*D_2*M_3,
rapidity-symmetric source-shape (Bzdak-Teaney butterfly) and tilt fluctuations,
restricted SAM-3.0 two-body null relations and their exact breaking under volume
fluctuations / local baryon conservation / non-Gaussian shape modes / parity-symmetric
FB D_3 = 0, canonical finite-B0 dimer+volume Fourier benchmarks, fixed-shape
non-critical transport bounds, non-equilibrium Fickian and Maxwell-Cattaneo ODE
dynamics, 3D Ising + 2-field MaxEnt freeze-out diagnostics, exact Poisson-null
variance formulas, statistical feasibility for STAR BES-II / iTPC / CBM, and direct
analysis of published STAR BES-I (HEPData 101356) and BES-II (HEPData 159490) data.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network or
external file access.
"""

import math
import time
import warnings
import numpy as np
from scipy.special import erf, ive

# Treat all RuntimeWarnings as errors so no silent numerical issues slip through
warnings.simplefilter("error", RuntimeWarning)

HBARC = 0.1973269804  # GeV * fm


def safe_sinc(x):
    """Exact sin(x)/x without 0/0 warnings."""
    return np.sinc(x / np.pi)


def safe_fb_kernel(x):
    """Exact 2*(1 - cos(x))/x without 0/0 warnings."""
    ax = np.abs(x)
    denom = np.where(ax < 1e-12, 1.0, x)
    return np.where(ax < 1e-12, 0.0, 2.0 * (1.0 - np.cos(x)) / denom)


def cauchy_derivs_1d(fn, r=0.3, M=64, max_k=4):
    """Extract d^k fn(z)/dz^k |_{z=0} via M-point Cauchy contour integral."""
    th = np.linspace(0.0, 2.0 * np.pi, M, endpoint=False)
    zs = r * np.exp(1j * th)
    vals = np.array([fn(z) for z in zs], dtype=complex)
    return [float(np.real(math.factorial(k) * np.mean(vals / (zs ** k))))
            for k in range(max_k + 1)]


def cauchy_T_grid(H_fn, NA, NB, r=0.3, M=16):
    """Extract T_{p,q}(A, B) = d^p/ds^p d^q/du^q H((s+u/2)/NA, (-s+u/2)/NB)|_0."""
    th = np.linspace(0.0, 2.0 * np.pi, M, endpoint=False)
    zs = r * np.exp(1j * th)
    grid = np.zeros((M, M), dtype=complex)
    for i, s in enumerate(zs):
        for j, u in enumerate(zs):
            grid[i, j] = H_fn((s + 0.5 * u) / NA, (-s + 0.5 * u) / NB)

    def get_T(p, q):
        fac = math.factorial(p) * math.factorial(q)
        return float(np.real(fac * np.mean(grid / ((zs[:, None] ** p) * (zs[None, :] ** q)))))

    return get_T


def cauchy_c_grid(H_fn, NA, NB, r=0.25, M=16):
    """Extract reduced factorial cumulants c_{j,l} = d^j/duA^j d^l/duB^l H(uA/NA, uB/NB)|_0."""
    th = np.linspace(0.0, 2.0 * np.pi, M, endpoint=False)
    zs = r * np.exp(1j * th)
    grid = np.zeros((M, M), dtype=complex)
    for i, uA in enumerate(zs):
        for j, uB in enumerate(zs):
            grid[i, j] = H_fn(uA / NA, uB / NB)

    def get_c(j, l):
        fac = math.factorial(j) * math.factorial(l)
        return float(np.real(fac * np.mean(grid / ((zs[:, None] ** j) * (zs[None, :] ** l)))))

    return get_c


# =============================================================================
# MODULE 1: EXACT FINITE-B0 CANONICAL IDEAL-HRG NULL, BIN-DEPENDENT THINNING,
#           PGV nu_dyn EQUIVALENCE & LI-SHI-DU CROSS-RAPIDITY COMPARISON
# =============================================================================
def module1_canonical_null_and_thinning():
    print("=" * 76)
    print("MODULE 1: FINITE-B0 NULL, THINNING, PGV nu_dyn & LI-SHI-DU COMPARISON")
    print("=" * 76)

    # Inhomogeneous 5-cell hypersurface, exact finite integer B0 = 52
    n_p = np.array([14.0, 21.0, 18.0, 11.0, 8.0])
    n_m = np.array([2.0, 6.0, 7.0, 3.0, 2.0])
    B0 = int(round(np.sum(n_p - n_m)))
    assert B0 == 52
    N_p_tot = float(np.sum(n_p))
    N_m_tot = float(np.sum(n_m))
    z_tot = math.sqrt(N_p_tot * N_m_tot)

    # Arbitrary inhomogeneous disjoint acceptance + UNEQUAL bin thinning (eps_A*q_A != eps_B*q_B)
    pA_raw = np.array([0.05, 0.28, 0.42, 0.14, 0.04])
    pB_raw = np.array([0.33, 0.17, 0.08, 0.29, 0.22])
    eps_A, q_A = 0.72, 0.38
    eps_B, q_B = 0.89, 0.44
    pA = eps_A * q_A * pA_raw
    pB = eps_B * q_B * pB_raw
    alpha_A = float(np.sum(n_p * pA)) / N_p_tot
    alpha_B = float(np.sum(n_p * pB)) / N_p_tot

    def H_ce_ideal(uA, uB):
        p = 1.0 + alpha_A * uA + alpha_B * uB
        sq = np.sqrt(p)
        return (0.5 * B0 * np.log(p)
                + np.log(ive(B0, 2.0 * z_tot * sq)) + 2.0 * z_tot * sq
                - (np.log(ive(B0, 2.0 * z_tot)) + 2.0 * z_tot))

    NA_ce = cauchy_derivs_1d(lambda u: H_ce_ideal(u, 0.0), r=0.05, M=32, max_k=1)[1]
    NB_ce = cauchy_derivs_1d(lambda u: H_ce_ideal(0.0, u), r=0.05, M=32, max_k=1)[1]
    get_T = cauchy_T_grid(H_ce_ideal, NA_ce, NB_ce, r=0.25, M=16)
    get_c = cauchy_c_grid(H_ce_ideal, NA_ce, NB_ce, r=0.20, M=16)

    T20, T30, T21, T40, T22 = get_T(2, 0), get_T(3, 0), get_T(2, 1), get_T(4, 0), get_T(2, 2)
    c2W, c3W, c4W = get_T(0, 2), get_T(0, 3), get_T(0, 4)
    R_AA, R_BB, R_AB = get_c(2, 0), get_c(0, 2), get_c(1, 1)
    nu_dyn_ideal = R_AA + R_BB - 2.0 * R_AB

    print(f"1A. Exact finite-B0={B0} inhomogeneous ideal HRG (eps_A*q_A={eps_A*q_A:.4f}, eps_B*q_B={eps_B*q_B:.4f}):")
    print(f"  <N_A>_ce = {NA_ce:.6f}, <N_B>_ce = {NB_ce:.6f}")
    print(f"  Contrast T_pq : D2={T20:+.3e}, D3={T30:+.3e}, M3={T21:+.3e}, D4={T40:+.3e}, M4={T22:+.3e}")
    print(f"  Single-window : c2={c2W:+.5e}, c3={c3W:+.5e}, c4={c4W:+.5e}")
    for val in (T20, T30, T21, T40, T22):
        assert abs(val) < 1e-11, f"Exact canonical ideal-HRG null violated: {val}"
    assert abs(c2W) > 5e-3 and abs(c3W) > 1e-4

    # 1B. Pruneau-Gavin-Voloshin (nucl-ex/0204011 Eq. 14) nu_dyn identity & Li-Shi-Du (2609.01859) comparison
    assert abs(nu_dyn_ideal - T20) < 1e-12
    v2_ref = 0.06750  # from Module 2 volume distribution
    R_AB_vol = R_AB + v2_ref  # common volume fluctuation shifts R_AB = k_{1,1}/(muA*muB) by +v2
    print("1B. Credit & comparison with PGV nu_dyn (nucl-ex/0204011 Eq. 14) and Li-Shi-Du (2609.01859):")
    print(f"  Ideal CE: R_AA={R_AA:+.5e}, R_BB={R_BB:+.5e}, R_AB={R_AB:+.5e} (non-zero; needs 4pi subtraction in S_11)")
    print(f"  nu_dyn = R_AA + R_BB - 2*R_AB = {nu_dyn_ideal:+.3e} == D2 ({T20:+.3e}), diff={abs(nu_dyn_ideal - T20):.2e}")
    print(f"  With v2={v2_ref:.5f} volume fluctuation: R_AB shifts to {R_AB_vol:+.5e} (>0), while D2=nu_dyn stays {T20:+.3e}")

    # 1C. Theorem 1: Bin-dependent thinning invariance WITH genuine 2-, 3-, 4-body correlations
    c_m = np.array([1.2, 2.5, 1.8, 0.9, 0.7])
    c_2 = np.array([0.4, 0.9, 0.7, 0.3, 0.2])
    c_3 = np.array([0.1, 0.3, 0.2, 0.08, 0.05])
    c_4 = np.array([0.05, 0.12, 0.09, 0.03, 0.02])

    def eval_thinned(fA, fB):
        pA_t = fA * pA_raw
        pB_t = fB * pB_raw
        mean_cell = c_m + 2.0 * c_2 + 3.0 * c_3 + 4.0 * c_4
        NA = float(np.sum(mean_cell * pA_t))
        NB = float(np.sum(mean_cell * pB_t))

        def H_corr(uA, uB):
            z = 1.0 + pA_t * uA + pB_t * uB
            return np.sum(c_m * (z - 1.0) + c_2 * (z**2 - 1.0) + c_3 * (z**3 - 1.0) + c_4 * (z**4 - 1.0))

        g = cauchy_T_grid(H_corr, NA, NB, r=0.2, M=16)
        gc = cauchy_c_grid(H_corr, NA, NB, r=0.2, M=16)
        nu_d = gc(2, 0) + gc(0, 2) - 2.0 * gc(1, 1)
        return np.array([g(2, 0), g(3, 0), g(2, 1), g(4, 0), g(2, 2)]), nu_d

    v_ref, nu_ref = eval_thinned(1.0, 1.0)
    v_thn, nu_thn = eval_thinned(eps_A * q_A, eps_B * q_B)
    max_diff = float(np.max(np.abs(v_ref - v_thn)))
    assert abs(nu_ref - v_ref[0]) < 1e-13 and abs(nu_thn - v_thn[0]) < 1e-13
    print("1C. Bin-dependent thinning invariance (correlated 1..4-body clusters):")
    print(f"  Ref (1.0, 1.0)       : D2=nu_dyn={v_ref[0]:+.5e}, D3={v_ref[1]:+.5e}, M3={v_ref[2]:+.5e}, D4={v_ref[3]:+.5e}, M4={v_ref[4]:+.5e}")
    print(f"  Max |diff| at (0.2736, 0.3916): {max_diff:.3e} (|nu_dyn - D2| = {abs(nu_thn - v_thn[0]):.2e})")
    assert max_diff < 1e-12
    print("  [PASS] Module 1 verified.\n")


# =============================================================================
# MODULE 2: VOLUME-FLUCTUATION IMMUNITY (THM 3 + STRONGLY INTENSIVE S_4) AND
#           RAPIDITY-DEPENDENT SOURCE-SHAPE / BUTTERFLY FLUCTUATIONS (1210.1965)
# =============================================================================
def module2_volume_and_shape_fluctuations():
    print("=" * 76)
    print("MODULE 2: VOLUME-FLUCTUATION IMMUNITY (THM 3, S_4) & SHAPE / BUTTERFLY MODES")
    print("=" * 76)

    # 2A. Correlated extensive source with skewed non-Gaussian Gamma-mixture volume V
    pA = np.array([0.05, 0.28, 0.40, 0.12, 0.03])
    pB = np.array([0.30, 0.15, 0.06, 0.25, 0.20])
    c_m = np.array([2.0, 3.5, 3.0, 1.8, 1.2])
    c_2 = np.array([0.6, 1.1, 0.9, 0.4, 0.3])
    c_3 = np.array([0.15, 0.35, 0.25, 0.10, 0.07])
    c_4 = np.array([0.05, 0.12, 0.08, 0.03, 0.02])
    mean_cell = c_m + 2.0 * c_2 + 3.0 * c_3 + 4.0 * c_4
    nA_0 = float(np.sum(mean_cell * pA))
    nB_0 = float(np.sum(mean_cell * pB))

    def psi_fixedV(uA, uB):
        z = 1.0 + pA * uA + pB * uB
        return np.sum(c_m * (z - 1.0) + c_2 * (z**2 - 1.0) + c_3 * (z**3 - 1.0) + c_4 * (z**4 - 1.0))

    w1, k1, th1 = 0.65, 18.0, 0.050
    w2, k2 = 1.0 - w1, 25.0
    th2 = (1.0 - w1 * k1 * th1) / (w2 * k2)
    assert abs(w1 * k1 * th1 + w2 * k2 * th2 - 1.0) < 1e-14

    def log_MGF_V(t):
        return np.log(w1 * ((1.0 - th1 * t) ** (-k1)) + w2 * ((1.0 - th2 * t) ** (-k2)))

    v_cums = cauchy_derivs_1d(log_MGF_V, r=0.15, M=64, max_k=4)
    v2, v3, v4 = v_cums[2], v_cums[3], v_cums[4]

    def H_vol(uA, uB):
        return log_MGF_V(psi_fixedV(uA, uB))

    g_fix = cauchy_T_grid(psi_fixedV, nA_0, nB_0, r=0.25, M=16)
    g_vol = cauchy_T_grid(H_vol, nA_0, nB_0, r=0.25, M=16)

    D2_f, D3_f, M3_f, D4_f, M4_f = g_fix(2, 0), g_fix(3, 0), g_fix(2, 1), g_fix(4, 0), g_fix(2, 2)
    D2_v, D3_v, M3_v, D4_v, M4_v = g_vol(2, 0), g_vol(3, 0), g_vol(2, 1), g_vol(4, 0), g_vol(2, 2)
    c2_f, c3_f, c4_f = g_fix(0, 2), g_fix(0, 3), g_fix(0, 4)
    c2_v, c3_v, c4_v = g_vol(0, 2), g_vol(0, 3), g_vol(0, 4)
    h11_f = g_fix(1, 1)

    err_D2 = abs(D2_v - D2_f)
    err_D3 = abs(D3_v - D3_f)
    err_M3 = abs(M3_v - (M3_f + v2 * D2_f))
    err_D4 = abs(D4_v - (D4_f + 3.0 * v2 * D2_f**2))
    M4_pred = M4_f + v2 * (D2_f * c2_f + 2.0 * h11_f**2 + 2.0 * M3_f) + v3 * D2_f
    err_M4 = abs(M4_v - M4_pred)

    # Strictly strongly intensive fourth-order combination S4 = D4 - 3*D2*M3
    S4_f = D4_f - 3.0 * D2_f * M3_f
    S4_v = D4_v - 3.0 * D2_v * M3_v
    err_S4 = abs(S4_v - S4_f)

    print(f"2A. Skewed non-Gaussian volume distribution (<V>=1): v2={v2:.5f}, v3={v3:+.5f}, v4={v4:+.5f}")
    print(f"  |D2_vol - D2_fix|                         = {err_D2:.3e}  (STRICTLY STRONGLY INTENSIVE)")
    print(f"  |D3_vol - D3_fix|                         = {err_D3:.3e}  (STRICTLY STRONGLY INTENSIVE)")
    print(f"  |S4_vol - S4_fix| (S4 = D4 - 3*D2*M3)     = {err_S4:.3e}  (STRICTLY STRONGLY INTENSIVE!)")
    print(f"  |M3_vol - (M3_fix + v2*D2)|               = {err_M3:.3e}  (ZERO v3 contamination)")
    print(f"  |D4_vol - (D4_fix + 3*v2*D2^2)|           = {err_D4:.3e}  (ZERO v3, v4 contamination)")
    print(f"  |M4_vol - exact_v2v3_formula|             = {err_M4:.3e}  (ZERO v4 contamination)")
    print(f"  Single-window contamination: c2 {c2_f:+.4f}->{c2_v:+.4f}, c3 {c3_f:+.4f}->{c3_v:+.4f}, c4 {c4_f:+.4f}->{c4_v:+.4f}")

    assert err_D2 < 1e-12 and err_D3 < 1e-12 and err_S4 < 1e-12
    assert err_M3 < 1e-12 and err_D4 < 1e-12 and err_M4 < 1e-12

    # 2B. Event-by-event longitudinal source-shape fluctuations (Bzdak & Teaney 1210.1965):
    #     Conditionally independent Poisson bins -> D_k = kappa_k(lambda_A/<lambda_A> - lambda_B/<lambda_B>),
    #     in particular D_2 = Var(lambda_A/<lambda_A> - lambda_B/<lambda_B>) >= 0!
    print("\n2B. Longitudinal source-shape fluctuations (Bzdak & Teaney, arXiv:1210.1965):")

    # (i) Two-state rapidity-symmetric butterfly counterexample (+/-5% inner-outer yield shift)
    muA_b, muB_b, delta_b = 20.0, 20.0, 0.05
    def H_2state(uA, uB):
        t1 = (1.0 + delta_b) * muA_b * uA + (1.0 - delta_b) * muB_b * uB
        t2 = (1.0 - delta_b) * muA_b * uA + (1.0 + delta_b) * muB_b * uB
        return np.log(0.5 * np.exp(t1) + 0.5 * np.exp(t2))

    g_2s = cauchy_T_grid(H_2state, muA_b, muB_b, r=0.5, M=16)
    D2_2s, D3_2s, M3_2s, D4_2s, M4_2s = g_2s(2, 0), g_2s(3, 0), g_2s(2, 1), g_2s(4, 0), g_2s(2, 2)
    S4_2s = D4_2s - 3.0 * D2_2s * M3_2s
    assert abs(D2_2s - 0.01) < 1e-13
    assert abs(D3_2s) < 1e-13 and abs(M3_2s) < 1e-13
    assert abs(D4_2s - (-2.0 * (2.0 * delta_b) ** 4)) < 1e-13

    # Nested-window surrogate dc2 = c2(A) - c2(A U B) on the same 5% butterfly mode (fA=0.4, fB=0.6)
    muA_n, muB_n = 16.0, 24.0
    def H_2s_n(uA, uB):
        t1 = (1.0 + delta_b) * muA_n * uA + (1.0 - delta_b) * muB_n * uB
        t2 = (1.0 - delta_b) * muA_n * uA + (1.0 + delta_b) * muB_n * uB
        return np.log(0.5 * np.exp(t1) + 0.5 * np.exp(t2))
    c2_A_b = cauchy_derivs_1d(lambda u: H_2s_n(u / muA_n, 0.0), r=0.5, M=32, max_k=2)[2]
    c2_W_b = cauchy_derivs_1d(lambda u: H_2s_n(u / (muA_n + muB_n), u / (muA_n + muB_n)), r=0.5, M=32, max_k=2)[2]
    dc2_b = c2_A_b - c2_W_b
    assert abs(dc2_b - delta_b**2 * (1.0 - (0.4 - 0.6)**2)) < 1e-13

    print(f"  Two-state +/-5% butterfly (conditionally Poisson IO bins):")
    print(f"    D2 = {D2_2s:+.6f} (exact 4*delta^2 = +0.010000), D3 = {D3_2s:+.2e}, M3 = {M3_2s:+.2e}")
    print(f"    D4 = {D4_2s:+.6e} (exact -2*(2*delta)^4 = -2.000e-04), S4 = {S4_2s:+.6e} (breaks Thm 4 4th-order null!)")
    print(f"    Nested-window surrogate (fA=0.4, fB=0.6): dc2 = {dc2_b:+.6f} (>0)")

    # (ii) Continuous Bzdak-Teaney Chebyshev modes rho(y) = rho_bar*[1 + a0*T0 + a1*T1(y/Y) + a2*T2(y/Y)]
    Y_bt, y1_bt, y2_bt = 2.0, 0.3, 0.6
    sig_a0, sig_a1, sig_a2 = 0.10, 0.08, 0.05
    # Verify exact bin-averaged Chebyshev integrals for flat rho_bar
    Tbar_IO_A = np.array([1.0, 0.0, (2.0 / 3.0) * (y1_bt / Y_bt) ** 2 - 1.0])
    Tbar_IO_B = np.array([1.0, 0.0, (2.0 / 3.0) * ((y1_bt**2 + y1_bt * y2_bt + y2_bt**2) / Y_bt**2) - 1.0])
    Tbar_FB_A = np.array([1.0, 0.5 * y2_bt / Y_bt, (2.0 / 3.0) * (y2_bt / Y_bt) ** 2 - 1.0])
    Tbar_FB_B = np.array([1.0, -0.5 * y2_bt / Y_bt, (2.0 / 3.0) * (y2_bt / Y_bt) ** 2 - 1.0])
    cov_a = np.diag([sig_a0**2, sig_a1**2, sig_a2**2])
    D2_bt_IO = float((Tbar_IO_A - Tbar_IO_B) @ cov_a @ (Tbar_IO_A - Tbar_IO_B))
    D2_bt_FB = float((Tbar_FB_A - Tbar_FB_B) @ cov_a @ (Tbar_FB_A - Tbar_FB_B))
    D2_bt_IO_ex = (4.0 / 9.0) * (y2_bt**2 * (y1_bt + y2_bt) ** 2 / Y_bt**4) * sig_a2**2
    D2_bt_FB_ex = (y2_bt / Y_bt) ** 2 * sig_a1**2
    assert abs(D2_bt_IO - D2_bt_IO_ex) < 1e-15 and abs(D2_bt_FB - D2_bt_FB_ex) < 1e-15
    # Verify exact mode cancellations
    assert abs((Tbar_IO_A - Tbar_IO_B)[0]) < 1e-15 and abs((Tbar_IO_A - Tbar_IO_B)[1]) < 1e-15
    assert abs((Tbar_FB_A - Tbar_FB_B)[0]) < 1e-15 and abs((Tbar_FB_A - Tbar_FB_B)[2]) < 1e-15

    # Projectile-target participant tilt estimate (sigma_dA=0.025, alpha=0.5, y2=0.6)
    alpha_tilt, sig_dA = 0.5, 0.025
    D2_tilt_fb = (y2_bt * alpha_tilt * sig_dA) ** 2
    assert abs(D2_tilt_fb - 5.625e-5) < 1e-12

    print(f"  Bzdak-Teaney Chebyshev parity complementarity (Y={Y_bt}, y1={y1_bt}, y2={y2_bt}, sig_a=({sig_a0},{sig_a1},{sig_a2})):")
    print(f"    IO(0.3, 0.6): a0 & a1 cancel identically; butterfly a2 gives D2 = {D2_bt_IO:+.5e} (>0)")
    print(f"    FB(0, 0.6)  : a0 & a2 (butterfly) cancel identically; tilt a1 gives D2 = {D2_bt_FB:+.5e} (>0)")
    print(f"    Participant tilt benchmark (sig_dA={sig_dA}, alpha={alpha_tilt}, y2={y2_bt}): IO=0, FB={D2_tilt_fb:+.3e}")

    # (iii) Exact law-of-total-covariance decomposition WITH intrinsic correlations + volume + butterfly shape
    #       States s in {0, 1} with probs (0.6, 0.4), volumes V=(0.8, 1.3) (<V>=1), opposite shape shifts
    st_w = np.array([0.6, 0.4])
    st_V = np.array([0.8, 1.3])
    st_fA = np.array([1.0 + 0.04, 1.0 - 0.06])
    st_fB = np.array([1.0 - 0.04, 1.0 + 0.06])
    m1_s, m2_s = 12.0, 2.5
    pA_s = st_fA * 0.35
    pB_s = st_fB * 0.35
    lamA_s = st_V * (m1_s + 2.0 * m2_s) * pA_s
    lamB_s = st_V * (m1_s + 2.0 * m2_s) * pB_s
    muA_s = float(np.sum(st_w * lamA_s))
    muB_s = float(np.sum(st_w * lamB_s))
    C20_s = st_V * 2.0 * m2_s * (pA_s**2)
    C02_s = st_V * 2.0 * m2_s * (pB_s**2)
    C11_s = st_V * 2.0 * m2_s * pA_s * pB_s

    def H_corr_shape(uA, uB):
        zs = 1.0 + pA_s * uA + pB_s * uB
        hs = st_V * (m1_s * (zs - 1.0) + m2_s * (zs**2 - 1.0))
        return np.log(np.sum(st_w * np.exp(hs)))

    D2_cs = cauchy_T_grid(H_corr_shape, muA_s, muB_s, r=0.25, M=16)(2, 0)
    term_intr = float(np.sum(st_w * (C20_s / muA_s**2 + C02_s / muB_s**2 - 2.0 * C11_s / (muA_s * muB_s))))
    x_sh = lamA_s / muA_s - lamB_s / muB_s
    term_shape = float(np.sum(st_w * (x_sh - np.sum(st_w * x_sh)) ** 2))
    D2_naive_cond = float(np.sum(st_w * (C20_s / lamA_s**2 + C02_s / lamB_s**2 - 2.0 * C11_s / (lamA_s * lamB_s)))) + term_shape
    assert abs(D2_cs - (term_intr + term_shape)) < 1e-13
    assert abs(D2_cs - D2_naive_cond) > 1e-5  # conditional-mean <D2|S> fails by Jensen's inequality!
    print(f"  Law-of-total-covariance check (correlated clusters + volume + butterfly):")
    print(f"    Exact D2 = {D2_cs:+.6e}, <D2_cond(mu)> + Var(shape) = {term_intr + term_shape:+.6e} (diff={abs(D2_cs - (term_intr + term_shape)):.2e})")
    print(f"    Naive <D2|S> + Var(shape) = {D2_naive_cond:+.6e} (Jensen mismatch = {D2_naive_cond - D2_cs:+.3e})")
    print("  [PASS] Module 2 verified.\n")


# =============================================================================
# MODULE 3: RESTRICTED THEOREM 4 (SAM-3.0 TWO-BODY NULL), VOLUME-FLUCTUATION
#           SHIFTS & STRONGLY INTENSIVE S_4 NULL, PARITY-SYMMETRIC FB D3=0,
#           EXACT FINITE-B0 DIMER+VOLUME FOURIER, AND INHOMOGENEOUS gamma1(eta)
# =============================================================================
def module3_sam3_and_exact_dimer():
    print("=" * 76)
    print("MODULE 3: RESTRICTED THM 4, VOLUME-IMMUNE S_4, FB PARITY & EXACT FINITE-B0")
    print("=" * 76)

    def pmul3(P, Q):
        R = np.zeros((5, 5, 5))
        for a1 in range(5):
            for b1 in range(5 - a1):
                for c1 in range(5 - a1 - b1):
                    v = P[a1, b1, c1]
                    if v == 0.0:
                        continue
                    for a2 in range(5 - a1 - b1 - c1):
                        for b2 in range(5 - a1 - b1 - c1 - a2):
                            for c2 in range(5 - a1 - b1 - c1 - a2 - b2):
                                R[a1 + a2, b1 + b2, c1 + c2] += v * Q[a2, b2, c2]
        return R

    def sam3_eval(n_p, n_m, d2, d3, d4, pA, pB):
        w_p = n_p / (n_p + n_m)
        w_m = n_m / (n_p + n_m)
        NA, NB = float(np.sum(n_p * pA)), float(np.sum(n_p * pB))
        dX = pA / NA - pB / NB
        dY = 0.5 * (pA / NA + pB / NB)
        H = np.zeros((5, 5, 5))
        for i in range(len(n_p)):
            dzp = np.zeros((5, 5, 5))
            dzm = np.zeros((5, 5, 5))
            for m in range(5):
                if m >= 1:
                    dzp[0, 0, m] = 1.0 / math.factorial(m)
                    dzm[0, 0, m] = ((-1.0) ** m) / math.factorial(m)
                if m + 1 <= 4:
                    dzp[1, 0, m] = dX[i] / math.factorial(m)
                    dzp[0, 1, m] = dY[i] / math.factorial(m)
            H += n_p[i] * dzp + n_m[i] * dzm
            combo = w_p[i] * dzp - w_m[i] * dzm
            c2 = pmul3(combo, combo)
            H += 0.5 * d2[i] * c2
            if np.any(d3 != 0.0) or np.any(d4 != 0.0):
                c3 = pmul3(c2, combo)
                c4 = pmul3(c3, combo)
                H += (1.0 / 6.0) * d3[i] * c3 + (1.0 / 24.0) * d4[i] * c4

        k = np.zeros((5, 5, 5))
        for a in range(5):
            for b in range(5 - a):
                for c in range(5 - a - b):
                    k[a, b, c] = H[a, b, c] * math.factorial(a) * math.factorial(b) * math.factorial(c)

        kB2, kB3, kB4 = k[0, 0, 2], k[0, 0, 3], k[0, 0, 4]
        kB2_bar = float(np.sum(n_p + n_m))
        AX, AY = k[1, 0, 1] / kB2, k[0, 1, 1] / kB2
        D2_ce = k[2, 0, 0] - k[1, 0, 1]**2 / kB2
        D3_ce = k[3, 0, 0] - 3 * k[2, 0, 1] * AX + 3 * k[1, 0, 2] * AX**2 - kB3 * AX**3
        M3_ce = (k[2, 1, 0] - k[2, 0, 1] * AY - 2 * k[1, 1, 1] * AX
                 + 2 * k[1, 0, 2] * AX * AY + k[0, 1, 2] * AX**2 - kB3 * AX**2 * AY)
        U_XX = k[2, 0, 1] - 2 * k[1, 0, 2] * AX + kB3 * AX**2
        D4_ce = (k[4, 0, 0] - 4 * k[3, 0, 1] * AX + 6 * k[2, 0, 2] * AX**2
                 - 4 * k[1, 0, 3] * AX**3 + kB4 * AX**4 - 3.0 * (U_XX**2) / kB2)
        T11_ce = k[1, 1, 0] - k[1, 0, 1] * k[0, 1, 1] / kB2
        T02_ce = k[0, 2, 0] - k[0, 1, 1]**2 / kB2
        c3_Y = k[0, 3, 0] - 3 * k[0, 2, 1] * AY + 3 * k[0, 1, 2] * AY**2 - kB3 * AY**3
        return dict(D2=D2_ce, D2_gce=k[2, 0, 0], D3=D3_ce, M3=M3_ce, M3_gce=k[2, 1, 0],
                    D4=D4_ce, D4_gce=k[4, 0, 0], hXXB=k[2, 0, 1],
                    T11=T11_ce, T02=T02_ce, c3_Y=c3_Y, kB2=kB2, kB2_bar=kB2_bar,
                    hXB=k[1, 0, 1], hYB=k[0, 1, 1])

    # 3A. Exact fixed-volume SAM-3.0 two-body null (uniform gamma1=1.35, dhat3=dhat4=0, inhomog w_+)
    n_p = np.array([15.0, 22.0, 18.0, 9.0, 6.0])
    n_m = np.array([2.0, 5.0, 6.0, 3.0, 1.5])
    g1 = 1.35
    d2 = (g1 - 1.0) * (n_p + n_m)
    z5 = np.zeros_like(n_p)
    pA = np.array([0.05, 0.25, 0.40, 0.10, 0.02])
    pB = np.array([0.30, 0.15, 0.05, 0.25, 0.20])
    r0 = sam3_eval(n_p, n_m, d2, z5, z5, pA, pB)

    print("3A. Restricted Theorem 4 (fixed volume, global B cons, uniform gamma1=1.35, dhat3=dhat4=0):")
    print(f"  h_XB = {r0['hXB']:+.3e}, D2_ce = {r0['D2']:+.6e} (D2_gce = {r0['D2_gce']:+.6e})")
    print(f"  D3_ce = {r0['D3']:+.3e} (vs single-window fake c3(Y) = {r0['c3_Y']:+.5e})")
    print(f"  M3_ce + (2/kB2_bar)*D2_ce = {r0['M3'] + (2.0 / r0['kB2_bar']) * r0['D2']:+.3e}")
    print(f"  D4_ce + 12*D2_ce^2/kB2    = {r0['D4'] + 12.0 * (r0['D2']**2) / r0['kB2']:+.3e}")
    assert abs(r0["hXB"]) < 1e-15 and abs(r0["D2"] - r0["D2_gce"]) < 1e-15
    assert abs(r0["D3"]) < 1e-15
    assert abs(r0["M3"] + (2.0 / r0["kB2_bar"]) * r0["D2"]) < 1e-15
    assert abs(r0["D4"] + 12.0 * (r0["D2"]**2) / r0["kB2"]) < 1e-15
    assert abs(r0["c3_Y"]) > 1e-4

    # 3A-vol. Combined Theorems 3 + 4 under skewed non-Gaussian extensive volume fluctuations
    w1, k1, th1 = 0.65, 18.0, 0.050
    w2, k2 = 1.0 - w1, 25.0
    th2 = (1.0 - w1 * k1 * th1) / (w2 * k2)
    def log_MGF_V(t):
        return np.log(w1 * ((1.0 - th1 * t) ** (-k1)) + w2 * ((1.0 - th2 * t) ** (-k2)))
    v2 = cauchy_derivs_1d(log_MGF_V, r=0.15, M=64, max_k=4)[2]

    def apply_vol_to_sam3(res):
        def H_v(uA, uB):
            s = 0.5 * (uA - uB)
            u = uA + uB
            g_lo = (u + 0.5 * res["D2"] * s**2 + res["T11"] * s * u + 0.5 * res["T02"] * u**2
                    + (1.0 / 6.0) * res["D3"] * s**3 + 0.5 * res["M3"] * s**2 * u
                    + (1.0 / 24.0) * res["D4"] * s**4)
            return log_MGF_V(g_lo)
        gv = cauchy_T_grid(H_v, 1.0, 1.0, r=0.25, M=16)
        return gv(2, 0), gv(3, 0), gv(2, 1), gv(4, 0)

    D2v, D3v, M3v, D4v = apply_vol_to_sam3(r0)
    S4v = D4v - 3.0 * D2v * M3v
    resid_M3_v = M3v + (2.0 / r0["kB2_bar"]) * D2v
    resid_D4_v = D4v + 12.0 * (D2v**2) / r0["kB2"]
    resid_S4_v = S4v + (12.0 / r0["kB2"] - 6.0 / r0["kB2_bar"]) * (D2v**2)

    # Volume-free extraction of fixed-mean-volume gamma1 & kB2 directly from strongly intensive D2_vol
    NA_0, NB_0 = float(np.sum(n_p * pA)), float(np.sum(n_p * pB))
    dX_0 = pA / NA_0 - pB / NB_0
    I_X_0 = float(np.sum((n_p**2 / (n_p + n_m)) * (dX_0**2)))
    g1_ext = 1.0 + D2v / I_X_0
    kB2_ext = g1_ext * r0["kB2_bar"]
    assert abs(g1_ext - g1) < 1e-11 and abs(kB2_ext - r0["kB2"]) < 1e-10
    resid_S4_ext = S4v + (12.0 / kB2_ext - 6.0 / r0["kB2_bar"]) * (D2v**2)
    assert abs(resid_S4_ext) < 1e-12

    print(f"\n3A-vol. Theorems 3 + 4 combined (extensive non-Gaussian volume fluctuations, v2={v2:.5f}):")
    print(f"  M3_vol + 2*D2/kB2_bar = {resid_M3_v:+.6e} vs v2*D2     = {v2*D2v:+.6e} (diff={abs(resid_M3_v - v2*D2v):.2e})")
    print(f"  D4_vol + 12*D2^2/kB2  = {resid_D4_v:+.6e} vs 3*v2*D2^2 = {3*v2*D2v**2:+.6e} (diff={abs(resid_D4_v - 3*v2*D2v**2):.2e})")
    print(f"  Volume-free gamma1 from D2_vol: {g1_ext:.12f} (exact {g1:.12f}) -> kB2(V=1)={kB2_ext:.6f} (exact {r0['kB2']:.6f})")
    print(f"  Volume-immune S4 = D4 - 3*D2*M3: S4_vol + (12/kB2 - 6/kB2_bar)*D2^2 = {resid_S4_v:+.3e} (EXACT NULL!)")
    assert abs(resid_M3_v - v2 * D2v) < 1e-12
    assert abs(resid_D4_v - 3.0 * v2 * D2v**2) < 1e-12
    assert abs(resid_S4_v) < 1e-12

    # 3A-sym. Parity-symmetric FB D3 == 0 regardless of physics vs nontrivial S4 & asymmetric IO D3
    n_p_sym = np.array([15.0, 22.0, 18.0, 22.0, 15.0])
    n_m_sym = np.array([2.0, 5.0, 6.0, 5.0, 2.0])
    pA_fb = np.array([0.02, 0.10, 0.20, 0.35, 0.30])
    pB_fb = pA_fb[::-1]
    d2_s = 0.35 * (n_p_sym + n_m_sym)
    d3_s = 0.40 * (n_p_sym + n_m_sym)
    d4_s = -1.20 * (n_p_sym + n_m_sym)
    r_fb_null = sam3_eval(n_p_sym, n_m_sym, d2_s, z5, z5, pA_fb, pB_fb)
    r_fb_crit = sam3_eval(n_p_sym, n_m_sym, d2_s, d3_s, d4_s, pA_fb, pB_fb)
    D2_fc, D3_fc, M3_fc, D4_fc = apply_vol_to_sam3(r_fb_crit)
    S4_fc_res = (D4_fc - 3.0 * D2_fc * M3_fc) + (12.0 / r_fb_crit["kB2"] - 6.0 / r_fb_crit["kB2_bar"]) * (D2_fc**2)
    r_io_crit = sam3_eval(n_p, n_m, d2, 0.40 * (n_p + n_m), -1.20 * (n_p + n_m), pA, pB)
    D2_ic, D3_ic, M3_ic, D4_ic = apply_vol_to_sam3(r_io_crit)
    S4_ic_res = (D4_ic - 3.0 * D2_ic * M3_ic) + (12.0 / r_io_crit["kB2"] - 6.0 / r_io_crit["kB2_bar"]) * (D2_ic**2)

    def S4_departure_analytic(res):
        dh = res["hXXB"] - 2.0 * res["D2_gce"]
        return (res["D4_gce"] - 3.0 * res["D2_gce"] * res["M3_gce"]
                + 3.0 * res["D2_gce"] * dh / res["kB2_bar"]
                - 3.0 * dh * (4.0 * res["D2_gce"] + dh) / res["kB2"])

    S4_fc_ana = S4_departure_analytic(r_fb_crit)
    S4_ic_ana = S4_departure_analytic(r_io_crit)
    assert abs(S4_fc_res - S4_fc_ana) < 1e-12
    assert abs(S4_ic_res - S4_ic_ana) < 1e-12
    print("\n3A-sym. Parity-symmetric FB vs asymmetric bins WITH genuine 3- & 4-body correlations + vol fluct:")
    print(f"  Symmetric FB (d3,d4!=0, +vol): D3 = {D3_fc:+.2e} (IDENTICALLY 0 BY PARITY!), S4 null resid = {S4_fc_res:+.5e} (analytic diff={abs(S4_fc_res - S4_fc_ana):.2e})")
    print(f"  Asymmetric   (d3,d4!=0, +vol): D3 = {D3_ic:+.5e} (NONZERO), S4 null resid = {S4_ic_res:+.5e} (analytic diff={abs(S4_ic_res - S4_ic_ana):.2e})")
    assert abs(D3_fc) < 1e-14  # Parity-symmetric FB forces D3 == 0 EVEN with strong 3-body correlations!
    assert abs(S4_fc_res) > 1e-6  # S4 detects them in FB even under non-Gaussian volume fluctuations!
    assert abs(D3_ic) > 1e-6 and abs(S4_ic_res) > 1e-6

    # 3B. Exact finite-B0 = 240 canonical monomer+dimer+antibaryon Fourier benchmark (fixed V & fluctuating V)
    n_p_d = np.array([60.0, 90.0, 75.0, 45.0, 30.0])
    n_m_d = np.array([5.0, 18.0, 22.0, 10.0, 5.0])
    B0_d = int(round(np.sum(n_p_d - n_m_d)))
    m2_u = 0.125 * n_p_d  # uniform cov(B+, B)/n+ = 1.25 -> h_XB == 0 identically
    m1_u = n_p_d - 2.0 * m2_u
    pA_d = np.array([0.04, 0.22, 0.35, 0.12, 0.03])
    pB_d = np.array([0.28, 0.14, 0.06, 0.24, 0.18])
    NA_gce, NB_gce = float(np.sum(n_p_d * pA_d)), float(np.sum(n_p_d * pB_d))

    Nphi = 2048
    phi = np.linspace(0.0, 2.0 * np.pi, Nphi, endpoint=False)
    e_m = np.exp(-1j * phi)
    e_p = np.exp(+1j * phi)
    C0_d = float(np.sum(m1_u + m2_u + n_m_d))
    Am_d = float(np.sum(n_m_d))

    def exact_Z_dimer_V(uA, uB, V):
        B0_V = int(round(V * B0_d))
        f1 = 1.0 + pA_d * uA + pB_d * uB
        H_p = V * (np.sum(m1_u * f1) * e_m + np.sum(m2_u * (f1**2)) * (e_m**2) + Am_d * e_p - C0_d)
        H_0 = V * (np.sum(m1_u) * e_m + np.sum(m2_u) * (e_m**2) + Am_d * e_p - C0_d)
        sh = np.max(np.real(H_0))
        return np.mean(np.exp(1j * phi * B0_V + H_p - sh)) / np.mean(np.exp(1j * phi * B0_V + H_0 - sh))

    def exact_logZ_dimer(uA, uB):
        return np.log(exact_Z_dimer_V(uA, uB, 1.0))

    NA_ce = cauchy_derivs_1d(lambda u: exact_logZ_dimer(u, 0.0), r=0.02, M=32, max_k=1)[1]
    NB_ce = cauchy_derivs_1d(lambda u: exact_logZ_dimer(0.0, u), r=0.02, M=32, max_k=1)[1]
    D_ex = cauchy_derivs_1d(lambda s: exact_logZ_dimer(s / NA_ce, -s / NB_ce), r=2.0, M=64, max_k=4)
    D_ex_gce_norm = cauchy_derivs_1d(lambda s: exact_logZ_dimer(s / NA_gce, -s / NB_gce), r=2.0, M=64, max_k=4)
    cA_ex = cauchy_derivs_1d(lambda s: exact_logZ_dimer(s / NA_ce, 0.0), r=2.0, M=64, max_k=4)

    delta_d = pA_d / NA_gce - pB_d / NB_gce
    D2_gce = float(np.sum(2.0 * m2_u * (delta_d**2)))
    kB2_d = float(np.sum(m1_u + 4.0 * m2_u + n_m_d))
    kB3_d = float(np.sum(m1_u + 8.0 * m2_u - n_m_d))
    h21_d = float(np.sum(4.0 * m2_u * (delta_d**2)))
    h22_d = float(np.sum(8.0 * m2_u * (delta_d**2)))
    h12_d = float(np.sum((m1_u + 8.0 * m2_u) * delta_d))
    h_YB_d = float(np.sum((m1_u + 4.0 * m2_u) * 0.5 * (pA_d / NA_gce + pB_d / NB_gce)))
    D2_nlo = -0.5 * (-h12_d**2 / kB2_d**2 - kB3_d * h21_d / kB2_d**2 + h22_d / kB2_d)
    D4_lo = -3.0 * (h21_d**2) / kB2_d
    D4_resid = D_ex[4] + 12.0 * (D_ex[2]**2) / kB2_d

    print(f"\n3B. Exact finite-B0={B0_d} dimer+monomer canonical Fourier benchmark (NO saddle approx):")
    print(f"  D2 (GCE-norm): GCE={D2_gce:+.6e}, SAM3(LO+NLO)={D2_gce+D2_nlo:+.6e}, EXACT_CE={D_ex_gce_norm[2]:+.6e} (rel err={abs(D_ex_gce_norm[2]-(D2_gce+D2_nlo))/D2_gce:.2e})")
    print(f"  D2 (CE-norm) : EXACT_CE={D_ex[2]:+.6e} (retention={D_ex[2]/D2_gce*100:.2f}% of GCE)")
    print(f"  D3 (CE-norm) : SAM3_LO=0, EXACT_CE={D_ex[3]:+.3e} vs single-window c3(A)={cA_ex[3]:+.3e} (ratio={abs(D_ex[3]/cA_ex[3]):.2e})")
    print(f"  D4 (CE-norm) : SAM3_LO={D4_lo:+.5e}, EXACT_CE={D_ex[4]:+.5e}, residual |D4+12*D2^2/kB2|={abs(D4_resid):.3e} (ratio to |c4(A)|={abs(D4_resid/cA_ex[4]):.2e})")
    assert abs((D_ex_gce_norm[2] - (D2_gce + D2_nlo)) / D2_gce) < 2e-5
    assert abs(D_ex[3] / cA_ex[3]) < 1e-6
    assert abs(D4_resid / cA_ex[4]) < 2e-3

    # Exact finite-B0 canonical dimer+monomer WITH discrete skewed volume fluctuations: V in {0.8, 1.3}, probs {0.6, 0.4}
    def H_dimer_vol(uA, uB):
        return np.log(0.6 * exact_Z_dimer_V(uA, uB, 0.8) + 0.4 * exact_Z_dimer_V(uA, uB, 1.3))
    NA_dv = cauchy_derivs_1d(lambda u: H_dimer_vol(u, 0.0), r=0.02, M=32, max_k=1)[1]
    NB_dv = cauchy_derivs_1d(lambda u: H_dimer_vol(0.0, u), r=0.02, M=32, max_k=1)[1]
    g_dv = cauchy_T_grid(H_dimer_vol, NA_dv, NB_dv, r=0.3, M=16)
    D2_dv, M3_dv, D4_dv = g_dv(2, 0), g_dv(2, 1), g_dv(4, 0)
    cA_dv = cauchy_derivs_1d(lambda s: H_dimer_vol(s / NA_dv, 0.0), r=0.3, M=32, max_k=4)
    v2_dv = 0.6 * (0.8 - 1.0)**2 + 0.4 * (1.3 - 1.0)**2  # 0.06
    S4_dv = D4_dv - 3.0 * D2_dv * M3_dv
    S4_dv_lo = -(12.0 / kB2_d - 6.0 * h_YB_d / kB2_d) * (D2_dv**2)
    S4_dv_resid = S4_dv - S4_dv_lo
    print(f"  + Discrete skewed vol (V in {{0.8,1.3}}, v2={v2_dv:.3f}, B0 in {{192,312}}):")
    print(f"    D4+12*D2^2/kB2 = {D4_dv + 12.0*D2_dv**2/kB2_d:+.5e} vs 3*v2*D2^2 = {3.0*v2_dv*D2_dv**2:+.5e}")
    print(f"    S4 = {S4_dv:+.5e} vs SAM3_LO = {S4_dv_lo:+.5e}; |resid| = {abs(S4_dv_resid):.3e} ({abs(S4_dv_resid)/(3*v2_dv*D2_dv**2):.2e} of 3*v2*D2^2, {abs(S4_dv_resid)/abs(cA_dv[4]):.2e} of |c4(A)|)")
    assert abs(S4_dv_resid) < 1e-9 and abs(S4_dv_resid) / (3.0 * v2_dv * D2_dv**2) < 5e-3

    # 3C. Realistic 3+1D BES-II 19.6 GeV profile: inhomogeneous gamma1(eta) = 0.80 + 0.04*eta^2 + (B, E, Pz)
    eta_c = np.linspace(-3.0, 3.0, 241)
    deta_c = eta_c[1] - eta_c[0]
    prof_stop = 0.5 * (np.exp(-0.5 * ((eta_c - 0.9) / 0.9)**2) + np.exp(-0.5 * ((eta_c + 0.9) / 0.9)**2))
    prof_stop *= 340.0 / (np.sum(prof_stop) * deta_c)
    prof_pair = np.exp(-0.5 * (eta_c / 1.5)**2)
    prof_pair *= 24.4 / (np.sum(prof_pair) * deta_c)
    npc = (prof_stop + prof_pair) * deta_c
    nmc = prof_pair * deta_c
    wpc = npc / (npc + nmc)
    wmc = nmc / (npc + nmc)
    qp = 0.4
    sig_th = math.sqrt(0.145 / 0.938)
    g1_inh = 0.80 + 0.04 * (eta_c**2)

    print("\n3C. Realistic 3+1D BES-II 19.6 GeV inhomogeneous gamma1(eta)=0.80+0.04*eta^2 + (B,E,Pz):")
    for label, bA, bB in [
        ("IO (0.3, 0.6)", [(-0.3, 0.3)], [(-0.6, -0.3), (0.3, 0.6)]),
        ("IO (0.5, 1.0)", [(-0.5, 0.5)], [(-1.0, -0.5), (0.5, 1.0)]),
        ("FB (0, 0.6)",   [(0.0, 0.6)],  [(-0.6, 0.0)]),
        ("FB (0, 1.0)",   [(0.0, 1.0)],  [(-1.0, 0.0)]),
    ]:
        def p_bin(bins):
            p = np.zeros_like(eta_c)
            for lo, hi in bins:
                p += 0.5 * (erf((hi - eta_c) / (math.sqrt(2.0) * sig_th))
                            - erf((lo - eta_c) / (math.sqrt(2.0) * sig_th)))
            return qp * p

        pA_i, pB_i = p_bin(bA), p_bin(bB)
        NA_i, NB_i = float(np.sum(npc * pA_i)), float(np.sum(npc * pB_i))
        dXi = pA_i / NA_i - pB_i / NB_i
        dYi = 0.5 * (pA_i / NA_i + pB_i / NB_i)
        d2i = (g1_inh - 1.0) * (npc + nmc)
        kB2i = float(np.sum(g1_inh * (npc + nmc)))
        kB2_bar_i = float(np.sum(npc + nmc))
        kB3i = float(np.sum((npc - nmc) + 3.0 * (wpc - wmc) * d2i))
        kB4i = float(np.sum((npc + nmc) + (4.0 + 3.0 * (wpc - wmc)**2) * d2i))
        hXBi = float(np.sum(g1_inh * npc * dXi))
        hYBi = float(np.sum(g1_inh * npc * dYi))
        hXXi = float(np.sum(d2i * (wpc**2) * (dXi**2)))
        hXXBi = 2.0 * hXXi
        hXXBBi = 4.0 * hXXi
        hXBBi = float(np.sum(npc * dXi + d2i * wpc * (1.0 + 2.0 * wpc) * dXi))
        hXBBBi = float(np.sum(npc * dXi + d2i * wpc * (1.0 + 6.0 * wpc) * dXi))
        hXYi = float(np.sum(d2i * (wpc**2) * dXi * dYi))
        hYBBi = float(np.sum(npc * dYi + d2i * wpc * (1.0 + 2.0 * wpc) * dYi))
        AXi, AYi = hXBi / kB2i, hYBi / kB2i
        D2i = hXXi - hXBi**2 / kB2i
        D3i = -3 * hXXBi * AXi + 3 * hXBBi * AXi**2 - kB3i * AXi**3
        M3i = -hXXBi * AYi - 2 * (2 * hXYi) * AXi + 2 * hXBBi * AXi * AYi + hYBBi * AXi**2 - kB3i * AXi**2 * AYi
        U_XX_i = hXXBi - 2 * hXBBi * AXi + kB3i * AXi**2
        D4i = 6 * hXXBBi * AXi**2 - 4 * hXBBBi * AXi**3 + kB4i * AXi**4 - 3.0 * (U_XX_i**2) / kB2i
        hYYi = float(np.sum(d2i * (wpc**2) * (dYi**2)))
        c3Yi = -3 * (2 * hYYi) * AYi + 3 * hYBBi * AYi**2 - kB3i * AYi**3

        mT_p = 1.25
        def avg_Epz(bins):
            ys = np.concatenate([np.linspace(lo, hi, 200) for lo, hi in bins])
            return float(np.mean(mT_p * np.cosh(ys))), float(np.mean(mT_p * np.sinh(ys)))
        EA, pzA = avg_Epz(bA)
        EB, pzB = avg_Epz(bB)
        dD2_E = -((EA - EB)**2) / 4000.0
        dD2_Pz = -((pzA - pzB)**2) / 6000.0

        rD4_i = D4i + 12.0 * (D2i**2) / kB2i
        rM3_ex = M3i + 2.0 * (hYBi / kB2i) * D2i
        rM3_unif = M3i + 2.0 * D2i / kB2_bar_i
        print(f"  {label:14s}: hXB={hXBi:+.2e} | D2={D2i:+.3e} (dE={dD2_E:+.2e}, dPz={dD2_Pz:+.2e}) "
              f"| D3={D3i:+.2e}, D4+12D2^2/kB2={rD4_i:+.2e}, M3+2(hYB/kB2)D2={rM3_ex:+.2e} (unif={rM3_unif:+.2e}) | c3={c3Yi:+.2e}")
        if label.startswith("FB"):
            assert abs(hXBi) < 1e-14 and abs(D3i) < 1e-18 and abs(dD2_E) < 1e-14
            assert abs(rD4_i) < 1e-18 and abs(rM3_ex) < 1e-18
        else:
            assert abs(dD2_Pz) < 1e-14 and abs(D3i) < 5e-7
        assert dD2_E <= 1e-15 and dD2_Pz <= 1e-15
    print("  [PASS] Module 3 verified.\n")


# =============================================================================
# MODULE 4: FIXED-SHAPE MICROSCOPIC NON-CRITICAL BOUNDS (QUARK STOPPING +
#           DIFFUSION, LOCAL V_c CONSERVATION & BREAKING OF THEOREM 4 NULLS)
# =============================================================================
def module4_noncritical_separation():
    print("=" * 76)
    print("MODULE 4: FIXED-SHAPE NON-CRITICAL BOUNDS (STOPPING & LOCAL V_c BREAKING)")
    print("=" * 76)

    # 4A. Exact 3-window Savchuk-Stashko (2612.10170) Nc-quark stopping + Ornstein-Uhlenbeck diffusion
    B_s = 338.0
    q_p = 0.4
    sigma_y = 1.2
    y1, y2 = 0.25, 0.50
    ygrid = np.linspace(-6.0 * sigma_y, 6.0 * sigma_y, 601)
    dy = ygrid[1] - ygrid[0]
    p_y = np.exp(-0.5 * (ygrid / sigma_y)**2) / (math.sqrt(2.0 * np.pi) * sigma_y)
    masks = [(np.abs(ygrid) < y1),
             (np.abs(ygrid) >= y1) & (np.abs(ygrid) < y2),
             (np.abs(ygrid) >= y2)]
    a_stat = np.array([np.sum(p_y[m]) * dy for m in masks])
    a_stat /= np.sum(a_stat)

    print("4A. Savchuk-Stashko (2612.10170) 3-window Nc-quark stopping + hadronic diffusion (at fixed shape):")
    for Nc in [1, 3]:
        print(f"  [N_c = {Nc}]")
        for rho in [0.0, 0.50, 0.85, 0.95]:
            sd = math.sqrt(max(1.0 - rho**2, 1e-12)) * sigma_y
            def p_int(y0, lo, hi):
                return 0.5 * (erf((hi - rho * y0) / (math.sqrt(2.0) * sd))
                              - erf((lo - rho * y0) / (math.sqrt(2.0) * sd)))
            pA_y = p_int(ygrid, -y1, y1)
            pB_y = p_int(ygrid, -y2, -y1) + p_int(ygrid, y1, y2)
            T = np.zeros((3, 3))
            for i, m in enumerate(masks):
                w = p_y[m] * dy / a_stat[i]
                T[i, 0] = np.sum(w * pA_y[m])
                T[i, 1] = np.sum(w * pB_y[m])
                T[i, 2] = 1.0 - T[i, 0] - T[i, 1]
            NA = float(B_s * q_p * np.sum(a_stat * T[:, 0]))
            NB = float(B_s * q_p * np.sum(a_stat * T[:, 1]))
            a11 = (a_stat[0] * (T[0, 0] + T[0, 1]) + a_stat[1] * (T[1, 0] + T[1, 1])) / (a_stat[0] + a_stat[1])

            def H_Q(uA, uB):
                psi = np.log(1.0 + q_p * T[:, 0] * uA + q_p * T[:, 1] * uB)
                return Nc * B_s * np.log(np.sum(a_stat * np.exp(psi / Nc)))

            D_q = cauchy_derivs_1d(lambda s: H_Q(s / NA, -s / NB), r=1.0, M=64, max_k=4)
            cW_q = cauchy_derivs_1d(lambda s: H_Q(s / (NA + NB), s / (NA + NB)), r=1.0, M=64, max_k=4)
            D2_exact = -(1.0 - 1.0 / Nc) * B_s * (q_p**2) * float(np.sum(a_stat * (T[:, 0] / NA - T[:, 1] / NB)**2))
            print(f"    rho={rho:.2f} (a11={a11:.3f}): D2={D_q[2]:+.4e} (exact={D2_exact:+.4e}), "
                  f"D3={D_q[3]:+.3e}, D4={D_q[4]:+.3e} | single-W c2={cW_q[2]:+.3e}, c3={cW_q[3]:+.3e}")
            assert abs(D_q[2] - D2_exact) < 1e-13, f"Quark-stopping D2 mismatch: {D_q[2]} vs {D2_exact}"
            if Nc == 1:
                assert max(abs(D_q[2]), abs(D_q[3]), abs(D_q[4])) < 1e-12
            else:
                assert D_q[2] <= 1e-15

    # 4B. Translation-invariant phase-averaged local V_c conservation (Vovchenko 2409.01397)
    #     AND explicit check of how local conservation breaks Theorem 4's global-conservation null relations!
    print("\n4B. Local V_c conservation in ideal HRG (L_tot=6.0, B_tot=340, N_pairs=24.4) & Thm 4 residuals:")
    sigma_th = math.sqrt(0.145 / 0.938)
    L_tot = 6.0
    eta_sub = np.linspace(-3.0, 3.0, 1200, endpoint=False)
    B_tot, N_pairs = 340.0, 24.4
    kB2_glob = B_tot + 2.0 * N_pairs  # 388.8 (ideal HRG: kB2 = kB2_bar)

    for L_c in [6.0, 3.0, 2.0, 1.5, 1.0]:
        K_c = int(round(L_tot / L_c))
        B_c = int(round(B_tot / K_c))
        z_c = math.sqrt(((B_tot + N_pairs) / K_c) * (N_pairs / K_c))
        Nshift = 12
        for cname, bA, bB in [
            ("IO (0.3, 0.6)", [(-0.3, 0.3)], [(-0.6, -0.3), (0.3, 0.6)]),
            ("FB (0, 0.6)",   [(0.0, 0.6)],  [(-0.6, 0.0)]),
            ("IO (0.5, 1.0)", [(-0.5, 0.5)], [(-1.0, -0.5), (0.5, 1.0)]),
            ("FB (0, 1.0)",   [(0.0, 1.0)],  [(-1.0, 0.0)]),
        ]:
            def p_of_eta(bins):
                p = np.zeros_like(eta_sub)
                for lo, hi in bins:
                    p += 0.5 * (erf((hi - eta_sub) / (math.sqrt(2.0) * sigma_th))
                                - erf((lo - eta_sub) / (math.sqrt(2.0) * sigma_th)))
                return q_p * p

            pA_e, pB_e = p_of_eta(bA), p_of_eta(bB)
            aA_l, aB_l = [], []
            edges = np.linspace(-3.0, 3.0, K_c + 1)
            for s_idx in range(Nshift):
                shift = s_idx * (L_c / Nshift)
                e_sh = ((eta_sub - shift + 3.0) % L_tot) - 3.0
                for c in range(K_c):
                    m = (e_sh >= edges[c]) & (e_sh < edges[c + 1])
                    aA_l.append(np.mean(pA_e[m]))
                    aB_l.append(np.mean(pB_e[m]))
            aA_arr = np.array(aA_l)
            aB_arr = np.array(aB_l)

            def H_loc(uA, uB):
                p = 1.0 + aA_arr * uA + aB_arr * uB
                sq = np.sqrt(p)
                term = (0.5 * B_c * np.log(p)
                        + np.log(ive(B_c, 2.0 * z_c * sq)) + 2.0 * z_c * sq
                        - (np.log(ive(B_c, 2.0 * z_c)) + 2.0 * z_c))
                return np.sum(term) / Nshift

            NA_l = cauchy_derivs_1d(lambda u: H_loc(u, 0.0), r=0.05, M=16, max_k=1)[1]
            NB_l = cauchy_derivs_1d(lambda u: H_loc(0.0, u), r=0.05, M=16, max_k=1)[1]
            g_l = cauchy_T_grid(H_loc, NA_l, NB_l, r=0.6, M=16)
            D2, M3, D3, M4, D4 = g_l(2, 0), g_l(2, 1), g_l(3, 0), g_l(2, 2), g_l(4, 0)
            rM3 = M3 + 2.0 * D2 / kB2_glob
            rD4 = D4 + 12.0 * (D2**2) / kB2_glob
            rS4 = (D4 - 3.0 * D2 * M3) + 6.0 * (D2**2) / kB2_glob
            if L_c == 6.0:
                assert max(abs(D2), abs(M3), abs(D3), abs(M4), abs(D4), abs(rS4)) < 1e-11
            else:
                assert D2 < 0.0, f"Local conservation violated D2 < 0 at L_c={L_c}, {cname}: {D2}"
                assert abs(M3 / D2) < 0.015 and abs(M4 / D2) < 5e-4
                if L_c == 1.0 and cname == "IO (0.3, 0.6)":
                    assert D3 > 1e-6 and abs(rM3) > 1e-6 and abs(rS4) > 1e-9
            if cname in ("IO (0.3, 0.6)", "FB (0, 0.6)"):
                r3 = M3 / D2 if abs(D2) > 1e-12 else 0.0
                r4 = M4 / D2 if abs(D2) > 1e-12 else 0.0
                print(f"  L_c={L_c:3.1f} {cname:14s}: D2={D2:+.3e}, D3={D3:+.2e}, M3/D2={r3:+.4f}, M4/D2={r4:+.2e} "
                      f"| Thm4 res: M3+2D2/kB={rM3:+.2e}, D4+12D2^2/kB={rD4:+.2e}, S4+6D2^2/kB={rS4:+.2e}")
    print("  [PASS] Module 4 verified.\n")


# =============================================================================
# MODULE 5: NON-EQUILIBRIUM FINITE-LIFETIME BAND-PASS UNMASKING (2606.02446)
# =============================================================================
def module5_nonequilibrium_dynamics():
    print("=" * 76)
    print("MODULE 5: NON-EQUILIBRIUM BAND-PASS UNMASKING (2606.02446 FICKIAN & MC)")
    print("=" * 76)

    M0_a, H0_a = 0.605, 0.394
    Tc_a, muc_a = 0.120, 0.400
    dT_a, dmu_a = Tc_a / 8.0, 0.100
    dr_a, dh_a = (5.0 / 3.0) ** 0.75, 1.0
    TA_a = 0.300
    T0_a, t0_a, Tf_a, tf_a = 0.220, 3.0, 0.110, 6.0
    sigma_y = 0.35
    sz = tf_a * sigma_y

    def solve_Rth_aaw(r, h):
        if abs(h) < 1e-14:
            return (r, 0.0) if r > 0 else (-2.0 * r, math.sqrt(1.5))
        sgn = 1.0 if h > 0 else -1.0
        ha = abs(h)
        if abs(r) < 1e-14:
            return ha ** 0.4, sgn
        target = ha / (abs(r) ** 2.5)
        if r > 0:
            lo, hi = 0.0, 1.0 - 1e-12
            for _ in range(70):
                m = 0.5 * (lo + hi)
                if (3.0 * m - 2.0 * m**3) / ((1.0 - m**2) ** 2.5) < target:
                    lo = m
                else:
                    hi = m
            th = 0.5 * (lo + hi)
            return r / (1.0 - th**2), sgn * th
        else:
            lo, hi = 1.0 + 1e-12, math.sqrt(1.5) - 1e-12
            for _ in range(70):
                m = 0.5 * (lo + hi)
                if (3.0 * m - 2.0 * m**3) / ((m**2 - 1.0) ** 2.5) > target:
                    lo = m
                else:
                    hi = m
            th = 0.5 * (lo + hi)
            return (-r) / (th**2 - 1.0), sgn * th

    def eos_aaw_234(T, mu):
        w_tr = 0.5 * (1.0 + math.tanh((T - Tc_a) / 0.010))
        c2H, c2Q = 0.10**2 / 3.0, 0.25**2 * (2.0 / 3.0)
        c4H, c4Q = 1.0 / 3.0, (2.0 / (3.0 * math.pi**2)) * (2.0 / 3.0)
        c3H, c3Q = 0.10 * c4H, 0.25 * c4Q
        chi2_r = c2H + (c2Q - c2H) * w_tr
        chi3_r = c3H + (c3Q - c3H) * w_tr
        chi4_r = c4H + (c4Q - c4H) * w_tr
        h = dh_a * (T - Tc_a) / dT_a
        r = -dr_a * (mu - muc_a) / dmu_a
        R, th = solve_Rth_aaw(r, h)
        k2 = (M0_a / H0_a) / (R**(4.0 / 3.0) * (3.0 + 2.0 * th**2))
        k3 = -(M0_a / H0_a**2) * (4.0 * th * (9.0 + th**2)) / (R**3 * (3.0 - th**2) * (3.0 + 2.0 * th**2)**3)
        k4 = -(12.0 * M0_a / H0_a**3) * (81.0 - 783.0 * th**2 + 105.0 * th**4 - 5.0 * th**6 + 2.0 * th**8) / (
            R**(14.0 / 3.0) * (3.0 - th**2)**3 * (3.0 + 2.0 * th**2)**5)
        return chi2_r + TA_a**2 * k2, chi3_r + TA_a * k3, chi4_r + k4

    c2_t, c3_t, c4_t = eos_aaw_234(0.125, 0.366)
    W2_e, W3_e, W4_e = 0.125 * c2_t, (0.125**2) * c3_t, (0.125**3) * c4_t
    gam_t = 1.0
    gp_t = -gam_t * W3_e / (W2_e**2)
    gpp_t = gam_t * (3.0 * W3_e**2 - W2_e * W4_e) / (W2_e**4)
    W4_fp_c1 = (-gp_t * 3.0 * W2_e * W3_e - 1.0 * gpp_t * W2_e**3) / gam_t
    W4_fp_c3 = (-gp_t * 3.0 * W2_e * W3_e - 3.0 * gpp_t * W2_e**3) / gam_t
    assert abs(W4_fp_c1 - W4_e) / abs(W4_e) < 1e-13
    assert abs(W4_fp_c3 - W4_e) / abs(W4_e) > 1.0
    print(f"Fickian W4 equilibrium fixed-point check (T=0.125, mu=0.366 GeV):")
    print(f"  Exact T^3*chi4 = {W4_e:+.6e}; c_pp=1 fixed point = {W4_fp_c1:+.6e} (exact!); c_pp=3 (App.E.2 typo) = {W4_fp_c3:+.6e}")

    def sm(q):
        return np.exp(-0.5 * (sz**2) * (q**2))

    def K_W(q, z2):
        return safe_sinc(q * z2) * sm(q)

    def K_FB_D(q, z2):
        return 1j * safe_fb_kernel(q * z2) * sm(q)

    def K_IO_D(q, z1, z2):
        s1 = safe_sinc(q * z1)
        s2 = safe_sinc(q * z2)
        return (s1 - (z2 * s2 - z1 * s1) / (z2 - z1)) * sm(q)

    nt = 250
    ts = np.linspace(t0_a, tf_a, nt + 1)
    dt = ts[1] - ts[0]
    Ts = T0_a * (t0_a / ts)
    q_1d = np.linspace(-2.0, 2.0, 401)
    z2_s = 0.6 * tf_a
    z1_s = 0.3 * tf_a

    def evolve_fickian_W2(mu):
        c2s = np.array([eos_aaw_234(T, mu)[0] for T in Ts])
        W2eq = Ts * c2s
        lam0 = 0.5 * T0_a * math.sqrt(c2s[0])
        gam = (lam0 / W2eq) * HBARC
        W2 = np.full_like(q_1d, W2eq[0])
        for n in range(nt):
            r2 = 2.0 * gam[n + 1] * (q_1d**2)
            W2 = (W2 + dt * r2 * W2eq[n + 1]) / (1.0 + dt * r2)
        KW = np.abs(K_W(q_1d, z2_s)) ** 2
        KFB = np.abs(K_FB_D(q_1d, z2_s)) ** 2
        KIO = np.abs(K_IO_D(q_1d, z1_s, z2_s)) ** 2
        w0 = W2eq[0]
        return (float(np.sum(KW * W2) / (np.sum(KW) * w0)),
                float(np.sum(KFB * W2) / (np.sum(KFB) * w0)),
                float(np.sum(KIO * W2) / (np.sum(KIO) * w0)))

    w2_far = evolve_fickian_W2(0.100)
    w2_near = evolve_fickian_W2(0.366)
    ex_sw = (w2_near[0] - w2_far[0]) / w2_far[0]
    ex_fb = (w2_near[1] - w2_far[1]) / w2_far[1]
    ex_io = (w2_near[2] - w2_far[2]) / w2_far[2]
    print(f"\n5A. Fickian W2 critical-excess enhancement (near mu=0.366 vs far mu=0.100, |y|<0.6, sigma_y=0.35):")
    print(f"  Single |y|<0.6 : far={w2_far[0]:.4f}, near={w2_near[0]:.4f}, near/far={w2_near[0]/w2_far[0]:.3f} (excess={ex_sw:+.3f})")
    print(f"  FB D2 (0, 0.6) : far={w2_far[1]:.4f}, near={w2_near[1]:.4f}, near/far={w2_near[1]/w2_far[1]:.3f} (excess={ex_fb:+.3f}, {ex_fb/ex_sw:.2f}x)")
    print(f"  IO D2 (0.3,0.6): far={w2_far[2]:.4f}, near={w2_near[2]:.4f}, near/far={w2_near[2]/w2_far[2]:.3f} (excess={ex_io:+.3f}, {ex_io/ex_sw:.2f}x)")
    assert ex_fb / ex_sw > 4.0 and ex_io / ex_sw > 7.5

    def evolve_fickian_W3(mu, nq1=41, nt_w=240):
        q1d = np.linspace(-2.0, 2.0, nq1)
        dq = q1d[1] - q1d[0]
        Q1, Q2 = np.meshgrid(q1d, q1d, indexing="ij")
        Q3 = -(Q1 + Q2)
        mask3 = np.abs(Q3) <= 2.0 + 1e-12
        ts_w = np.linspace(t0_a, tf_a, nt_w + 1)
        dt_w = ts_w[1] - ts_w[0]
        Ts_w = T0_a * (t0_a / ts_w)
        c2s = np.zeros(nt_w + 1)
        c3s = np.zeros(nt_w + 1)
        for i, T in enumerate(Ts_w):
            c2s[i], c3s[i], _ = eos_aaw_234(T, mu)
        W2eq, W3eq = Ts_w * c2s, (Ts_w**2) * c3s
        lam0 = 0.5 * T0_a * math.sqrt(c2s[0])
        gam = (lam0 / W2eq) * HBARC
        gam_p = -gam * (W3eq / (W2eq**2))

        qabs = np.linspace(0.0, 2.0, (nq1 - 1) // 2 + 1)
        W2 = np.full(len(qabs), W2eq[0])
        W2_h = np.zeros((nt_w + 1, len(qabs)))
        W2_h[0] = W2
        for n in range(nt_w):
            r2 = 2.0 * gam[n + 1] * (qabs**2)
            W2 = (W2 + dt_w * r2 * W2eq[n + 1]) / (1.0 + dt_w * r2)
            W2_h[n + 1] = W2

        idx_m = np.where(mask3)
        q1v, q2v, q3v = Q1[idx_m], Q2[idx_m], Q3[idx_m]
        i1 = np.rint(np.abs(q1v) / dq).astype(int)
        i2 = np.rint(np.abs(q2v) / dq).astype(int)
        i3 = np.rint(np.abs(q3v) / dq).astype(int)
        a, b, c = q1v**2, q2v**2, q3v**2
        W3v = np.full(len(q1v), W3eq[0])
        for n in range(nt_w):
            w1, w2, w3 = W2_h[n + 1, i1], W2_h[n + 1, i2], W2_h[n + 1, i3]
            src = -gam_p[n + 1] * (a * w2 * w3 + b * w1 * w3 + c * w1 * w2)
            W3v = (W3v + dt_w * src) / (1.0 + dt_w * gam[n + 1] * (a + b + c))

        KW3 = np.real(K_W(q1v, z2_s) * K_W(q2v, z2_s) * K_W(q3v, z2_s))
        KM3 = np.real(K_FB_D(q1v, z2_s) * K_FB_D(q2v, z2_s) * K_W(q3v, z2_s))
        KD3 = np.real(K_IO_D(q1v, 0.5 * tf_a, tf_a) * K_IO_D(q2v, 0.5 * tf_a, tf_a) * K_IO_D(q3v, 0.5 * tf_a, tf_a))
        w3_0 = W3eq[0]
        return (W3eq[-1] / w3_0,
                float(np.sum(KW3 * W3v) / (np.sum(KW3) * w3_0)),
                float(np.sum(KM3 * W3v) / (np.sum(KM3) * w3_0)),
                float(np.sum(KD3 * W3v) / (np.sum(KD3) * w3_0)))

    def evolve_MC_W3(mu, tau_mc, nq1=41, nt_w=240):
        q1d = np.linspace(-2.0, 2.0, nq1)
        dq = q1d[1] - q1d[0]
        Q1, Q2 = np.meshgrid(q1d, q1d, indexing="ij")
        Q3 = -(Q1 + Q2)
        mask3 = np.abs(Q3) <= 2.0 + 1e-12
        ts_w = np.linspace(t0_a, tf_a, nt_w + 1)
        dt_w = ts_w[1] - ts_w[0]
        Ts_w = T0_a * (t0_a / ts_w)
        c2s = np.zeros(nt_w + 1)
        c3s = np.zeros(nt_w + 1)
        for i, T in enumerate(Ts_w):
            c2s[i], c3s[i], _ = eos_aaw_234(T, mu)
        W2eq, W3eq = Ts_w * c2s, (Ts_w**2) * c3s
        lam0 = 0.5 * T0_a * math.sqrt(c2s[0])
        lam_fm = lam0 * HBARC
        gam = (lam0 / W2eq) * HBARC
        gam_p = -gam * (W3eq / (W2eq**2))

        qabs = np.linspace(0.0, 2.0, (nq1 - 1) // 2 + 1)
        qabs2 = qabs**2
        W2_h = np.zeros((nt_w + 1, len(qabs)))
        Xr_h = np.zeros((nt_w + 1, len(qabs)))
        W2 = np.full(len(qabs), W2eq[0])
        Xr = np.zeros(len(qabs))
        Y2 = (lam_fm / tau_mc) * qabs2
        W2_h[0] = W2
        for n in range(nt_w):
            g_n = gam[n + 1]
            a21 = dt_w * g_n * qabs2 / tau_mc
            a22 = 1.0 + dt_w / tau_mc
            a32 = 2.0 * dt_w * g_n * qabs2 / tau_mc
            a33 = 1.0 + 2.0 * dt_w / tau_mc
            r1 = W2
            r2 = Xr
            r3 = Y2 + dt_w * (2.0 * lam_fm * qabs2 / (tau_mc**2))
            Xr = (r2 - a21 * r1 + dt_w * r3 / a33) / (a22 + 2.0 * dt_w * a21 + dt_w * a32 / a33)
            W2 = r1 + 2.0 * dt_w * Xr
            Y2 = (r3 - a32 * Xr) / a33
            W2_h[n + 1] = W2
            Xr_h[n + 1] = Xr

        idx_m = np.where(mask3)
        q1v, q2v, q3v = Q1[idx_m], Q2[idx_m], Q3[idx_m]
        i1 = np.rint(np.abs(q1v) / dq).astype(int)
        i2 = np.rint(np.abs(q2v) / dq).astype(int)
        i3 = np.rint(np.abs(q3v) / dq).astype(int)
        a, b, c = q1v**2, q2v**2, q3v**2
        Ntri = len(q1v)
        U = np.zeros((Ntri, 8))
        U[:, 0] = W3eq[0]
        I8 = np.eye(8)[None, :, :]
        for n in range(nt_w):
            g_n, gp_n = gam[n + 1], gam_p[n + 1]
            A = np.zeros((Ntri, 8, 8))
            A[:, 0, 1] = 1.0; A[:, 0, 2] = 1.0; A[:, 0, 3] = 1.0
            A[:, 1, 0] = -g_n * a / tau_mc; A[:, 1, 1] = -1.0 / tau_mc; A[:, 1, 4] = 1.0; A[:, 1, 5] = 1.0
            A[:, 2, 0] = -g_n * b / tau_mc; A[:, 2, 2] = -1.0 / tau_mc; A[:, 2, 4] = 1.0; A[:, 2, 6] = 1.0
            A[:, 3, 0] = -g_n * c / tau_mc; A[:, 3, 3] = -1.0 / tau_mc; A[:, 3, 5] = 1.0; A[:, 3, 6] = 1.0
            A[:, 4, 1] = -g_n * b / tau_mc; A[:, 4, 2] = -g_n * a / tau_mc; A[:, 4, 4] = -2.0 / tau_mc; A[:, 4, 7] = 1.0
            A[:, 5, 1] = -g_n * c / tau_mc; A[:, 5, 3] = -g_n * a / tau_mc; A[:, 5, 5] = -2.0 / tau_mc; A[:, 5, 7] = 1.0
            A[:, 6, 2] = -g_n * c / tau_mc; A[:, 6, 3] = -g_n * b / tau_mc; A[:, 6, 6] = -2.0 / tau_mc; A[:, 6, 7] = 1.0
            A[:, 7, 4] = -g_n * c / tau_mc; A[:, 7, 5] = -g_n * b / tau_mc; A[:, 7, 6] = -g_n * a / tau_mc; A[:, 7, 7] = -3.0 / tau_mc
            w1, w2, w3 = W2_h[n + 1, i1], W2_h[n + 1, i2], W2_h[n + 1, i3]
            x1, x2, x3 = Xr_h[n + 1, i1], Xr_h[n + 1, i2], Xr_h[n + 1, i3]
            rhs = U.copy()
            rhs[:, 1] += (dt_w / tau_mc) * (-gp_n * a * w2 * w3)
            rhs[:, 2] += (dt_w / tau_mc) * (-gp_n * b * w1 * w3)
            rhs[:, 3] += (dt_w / tau_mc) * (-gp_n * c * w1 * w2)
            rhs[:, 4] += (dt_w / tau_mc) * (-gp_n * (a * x2 * w3 + b * x1 * w3))
            rhs[:, 5] += (dt_w / tau_mc) * (-gp_n * (a * x3 * w2 + c * x1 * w2))
            rhs[:, 6] += (dt_w / tau_mc) * (-gp_n * (b * x3 * w1 + c * x2 * w1))
            rhs[:, 7] += (dt_w / tau_mc) * (-gp_n * (a * x2 * x3 + b * x1 * x3 + c * x1 * x2))
            U = np.linalg.solve(I8 - dt_w * A, rhs[:, :, None])[:, :, 0]

        KW3 = np.real(K_W(q1v, z2_s) * K_W(q2v, z2_s) * K_W(q3v, z2_s))
        KM3 = np.real(K_FB_D(q1v, z2_s) * K_FB_D(q2v, z2_s) * K_W(q3v, z2_s))
        KD3 = np.real(K_IO_D(q1v, 0.5 * tf_a, tf_a) * K_IO_D(q2v, 0.5 * tf_a, tf_a) * K_IO_D(q3v, 0.5 * tf_a, tf_a))
        w3_0 = W3eq[0]
        return (W3eq[-1] / w3_0,
                float(np.sum(KW3 * U[:, 0]) / (np.sum(KW3) * w3_0)),
                float(np.sum(KM3 * U[:, 0]) / (np.sum(KM3) * w3_0)),
                float(np.sum(KD3 * U[:, 0]) / (np.sum(KD3) * w3_0)))

    f_chk = evolve_fickian_W3(0.385)
    mc_chk = evolve_MC_W3(0.385, 0.0005)
    assert max(abs(f_chk[i] - mc_chk[i]) for i in range(1, 4)) < 0.015

    print("\n5B. W3 (skewness) band-pass unmasking: Fickian (tau=0) vs Maxwell-Cattaneo (tau=0.2, 1.2 fm):")
    print(f"  tau->0 convergence at mu=0.385 GeV: Fickian={tuple(round(x,4) for x in f_chk[1:])}, MC(0.0005 fm)={tuple(round(x,4) for x in mc_chk[1:])}")
    for lbl, fn in [("Fickian (tau=0)", evolve_fickian_W3),
                    ("MC (tau=0.2 fm)", lambda m: evolve_MC_W3(m, 0.2)),
                    ("MC (tau=1.2 fm)", lambda m: evolve_MC_W3(m, 1.2))]:
        print(f"  [{lbl}]")
        print(f"    {'mu[GeV]':>7s} | {'W3eq/W3(0)':>10s} | {'Single |y|<.6':>13s} | {'FB M3 |y|<.6':>13s} | {'IO D3 (.5,1)':>13s}")
        for mu in [0.100, 0.320, 0.366, 0.375, 0.385]:
            eq_r, sw, fb, io = fn(mu)
            print(f"    {mu:7.3f} | {eq_r:+10.3f} | {sw:+13.3f} | {fb:+13.3f} | {io:+13.3f}")
            if lbl == "Fickian (tau=0)" and mu in (0.375, 0.385):
                assert sw > 0.0 and fb < 0.0 and io < 0.0, "Fickian sign-reversal unmasking failed!"
            if lbl == "MC (tau=1.2 fm)" and mu == 0.385:
                assert fb > 1.4 * sw and io > 1.5 * sw

    print("\n5C. Fickian W4 (kurtosis) negative-memory dip amplification (sigma_y=0.35, |y|<0.6):")
    nq1_4 = 17
    q1d = np.linspace(-2.0, 2.0, nq1_4)
    dq4 = q1d[1] - q1d[0]
    Q1, Q2, Q3 = np.meshgrid(q1d, q1d, q1d, indexing="ij")
    Q4 = -(Q1 + Q2 + Q3)
    idx4 = np.where(np.abs(Q4) <= 2.0 + 1e-9)
    q1v, q2v, q3v, q4v = Q1[idx4], Q2[idx4], Q3[idx4], Q4[idx4]
    q1s, q2s, q3s, q4s = q1v**2, q2v**2, q3v**2, q4v**2
    qsum2 = q1s + q2s + q3s + q4s
    P1, P2 = np.meshgrid(q1d, q1d, indexing="ij")
    P3 = -(P1 + P2)
    P1s, P2s, P3s = P1**2, P2**2, P3**2
    Psum2 = P1s + P2s + P3s
    qabs4 = np.linspace(0.0, 4.0, 2 * (nq1_4 - 1) + 1)
    idx1d = lambda arr: np.rint(np.abs(arr) / dq4).astype(int)
    idx_q = lambda arr: np.rint((arr + 2.0) / dq4).astype(int)
    j1, j2, j3, j4 = idx_q(q1v), idx_q(q2v), idx_q(q3v), idx_q(q4v)
    a1, a2, a3, a4 = idx1d(q1v), idx1d(q2v), idx1d(q3v), idx1d(q4v)
    pa1, pa2, pa3 = idx1d(P1), idx1d(P2), idx1d(P3)
    KW4 = np.real(K_W(q1v, z2_s) * K_W(q2v, z2_s) * K_W(q3v, z2_s) * K_W(q4v, z2_s))
    KM4 = np.real(K_FB_D(q1v, z2_s) * K_FB_D(q2v, z2_s) * K_W(q3v, z2_s) * K_W(q4v, z2_s))
    KD4 = np.real(K_FB_D(q1v, z2_s) * K_FB_D(q2v, z2_s) * K_FB_D(q3v, z2_s) * K_FB_D(q4v, z2_s))
    nt4 = 160
    ts4 = np.linspace(t0_a, tf_a, nt4 + 1)
    dt4 = ts4[1] - ts4[0]
    Ts4 = T0_a * (t0_a / ts4)

    print(f"    {'mu[GeV]':>7s} | {'W4eq/W4(0)':>11s} | {'Single |y|<.6':>13s} | {'FB M4 |y|<.6':>13s} | {'FB D4 |y|<.6':>13s}")
    for mu in [0.100, 0.250, 0.320, 0.350, 0.366, 0.375, 0.385]:
        c2s = np.zeros(nt4 + 1); c3s = np.zeros(nt4 + 1); c4s = np.zeros(nt4 + 1)
        for i, T in enumerate(Ts4):
            c2s[i], c3s[i], c4s[i] = eos_aaw_234(T, mu)
        W2eq, W3eq, W4eq = Ts4 * c2s, (Ts4**2) * c3s, (Ts4**3) * c4s
        lam0 = 0.5 * T0_a * math.sqrt(c2s[0])
        gam = (lam0 / W2eq) * HBARC
        gam_p = -gam * (W3eq / (W2eq**2))
        gam_pp = gam * (3.0 * W3eq**2 - W2eq * W4eq) / (W2eq**4)
        W2 = np.full(len(qabs4), W2eq[0])
        W3 = np.full_like(P1, W3eq[0])
        W4 = np.full_like(q1v, W4eq[0])
        for n in range(nt4):
            g_n, gp_n, gpp_n = gam[n + 1], gam_p[n + 1], gam_pp[n + 1]
            r2 = 2.0 * g_n * (qabs4**2)
            W2 = (W2 + dt4 * r2 * W2eq[n + 1]) / (1.0 + dt4 * r2)
            src3 = -gp_n * (P1s * W2[pa2] * W2[pa3] + P2s * W2[pa1] * W2[pa3] + P3s * W2[pa1] * W2[pa2])
            W3 = (W3 + dt4 * src3) / (1.0 + dt4 * g_n * Psum2)
            w1, w2, w3, w4 = W2[a1], W2[a2], W2[a3], W2[a4]
            s1 = -gp_n * q1s * (w2 * W3[j3, j4] + w3 * W3[j2, j4] + w4 * W3[j2, j3]) - gpp_n * q1s * w2 * w3 * w4
            s2 = -gp_n * q2s * (w1 * W3[j3, j4] + w3 * W3[j1, j4] + w4 * W3[j1, j3]) - gpp_n * q2s * w1 * w3 * w4
            s3 = -gp_n * q3s * (w1 * W3[j2, j4] + w2 * W3[j1, j4] + w4 * W3[j1, j2]) - gpp_n * q3s * w1 * w2 * w4
            s4 = -gp_n * q4s * (w1 * W3[j2, j3] + w2 * W3[j1, j3] + w3 * W3[j1, j2]) - gpp_n * q4s * w1 * w2 * w3
            W4 = (W4 + dt4 * (s1 + s2 + s3 + s4)) / (1.0 + dt4 * g_n * qsum2)
        w4_0 = W4eq[0]
        eW = float(np.sum(KW4 * W4) / (np.sum(KW4) * w4_0))
        eM = float(np.sum(KM4 * W4) / (np.sum(KM4) * w4_0))
        eD = float(np.sum(KD4 * W4) / (np.sum(KD4) * w4_0))
        print(f"    {mu:7.3f} | {W4eq[-1]/w4_0:+11.2f} | {eW:+13.2f} | {eM:+13.2f} | {eD:+13.2f}")
        if mu == 0.366:
            assert eW < 0.0 and eM / eW > 6.0 and eD / eW > 9.0
    print("  [PASS] Module 5 verified.\n")


# =============================================================================
# MODULE 6: 3D ISING SCHOFIELD EOS + FULL 2-FIELD (eps, n) MAXENT FREEZE-OUT
# =============================================================================
def module6_ising_and_maxent():
    print("=" * 76)
    print("MODULE 6: 3D ISING UNIVERSAL RATIO & 2-FIELD (eps, n) MAXENT FREEZE-OUT")
    print("=" * 76)

    BETA_I, DELTA_I = 0.326, 4.8
    GAMMA_I = BETA_I * (DELTA_I - 1.0)
    A_I, B_I, H0_I, M0_I = -0.76201, 0.00804, 0.364, 0.605
    TH_COEX = math.sqrt((-A_I - math.sqrt(A_I**2 - 4.0 * B_I)) / (2.0 * B_I))
    BD = BETA_I * DELTA_I

    def htilde(th):
        return th * (1.0 + A_I * th**2 + B_I * th**4)

    def solve_schofield(r, h):
        if abs(h) < 1e-14:
            return (r, 0.0) if r > 0 else (-r / (TH_COEX**2 - 1.0), TH_COEX)
        sgn = 1.0 if h > 0 else -1.0
        ha = abs(h)
        if abs(r) < 1e-14:
            return (ha / (H0_I * htilde(1.0))) ** (1.0 / BD), sgn
        target = ha / (H0_I * (abs(r) ** BD))
        if r > 0:
            lo, hi = 0.0, 1.0 - 1e-12
            for _ in range(90):
                m = 0.5 * (lo + hi)
                if htilde(m) / ((1.0 - m**2) ** BD) < target:
                    lo = m
                else:
                    hi = m
            th = 0.5 * (lo + hi)
            return r / (1.0 - th**2), sgn * th
        else:
            lo, hi = 1.0 + 1e-12, TH_COEX - 1e-12
            for _ in range(90):
                m = 0.5 * (lo + hi)
                if htilde(m) / ((m**2 - 1.0) ** BD) > target:
                    lo = m
                else:
                    hi = m
            th = 0.5 * (lo + hi)
            return (-r) / (th**2 - 1.0), sgn * th

    def chi2_rh(rv, hv):
        Rv, tv = solve_schofield(rv, hv)
        ht = htilde(tv)
        htp = 1.0 + 3.0 * A_I * tv**2 + 5.0 * B_I * tv**4
        return (M0_I / H0_I) * (Rv ** (-GAMMA_I)) * (1.0 - (1.0 - 2.0 * BETA_I) * tv**2) / (
            (1.0 - tv**2) * htp + 2.0 * BD * tv * ht)

    def chi234_at_rh(r0, h0):
        R0, _ = solve_schofield(r0, h0)
        dh = 1e-4 * max(H0_I * (R0 ** BD), 1e-5)
        c2 = chi2_rh(r0, h0)
        c3 = (-chi2_rh(r0, h0 + 2 * dh) + 8.0 * chi2_rh(r0, h0 + dh)
              - 8.0 * chi2_rh(r0, h0 - dh) + chi2_rh(r0, h0 - 2 * dh)) / (12.0 * dh)
        c4 = (-chi2_rh(r0, h0 + 2 * dh) + 16.0 * chi2_rh(r0, h0 + dh) - 30.0 * c2
              + 16.0 * chi2_rh(r0, h0 - dh) - chi2_rh(r0, h0 - 2 * dh)) / (12.0 * dh**2)
        return c2, c3, c4

    c2_iso, c3_iso, c4_iso = chi234_at_rh(0.0, H0_I * htilde(1.0))
    psi_iso_num = (c3_iso**2) / (c2_iso * c4_iso)
    psi_iso_exact = (DELTA_I - 1.0) / (2.0 * DELTA_I - 1.0)
    assert abs(psi_iso_num - psi_iso_exact) < 1e-5

    ths = np.linspace(0.05, TH_COEX - 0.01, 400)
    c4s = [chi234_at_rh(1.0 - t**2, H0_I * htilde(t))[2] for t in ths]
    th_zero = None
    for i in range(len(ths) - 1):
        if c4s[i] * c4s[i + 1] < 0.0:
            th_zero = ths[i] - c4s[i] * (ths[i + 1] - ths[i]) / (c4s[i + 1] - c4s[i])
            break
    assert th_zero is not None and 0.37 < th_zero < 0.39
    print(f"6A. Universal 3D Ising ratio Psi_3D(theta) = chi3^2/(chi2*chi4):")
    print(f"  Critical isotherm (theta=1, r=0): Psi_3D = {psi_iso_num:.5f} vs exact (delta-1)/(2*delta-1) = {psi_iso_exact:.5f} (mean-field = 0.40000)")
    print(f"  Kurtosis-dip zero (chi4 = 0): theta_0 = {th_zero:.4f} (Psi_3D < 0 for 0 < theta < {th_zero:.4f})")

    HADRONS = [
        ("pi", 0.1380, 3, 0, 0.0), ("K", 0.4956, 4, 0, 0.0), ("eta", 0.5479, 1, 0, 0.0),
        ("rho", 0.7753, 9, 0, 0.0), ("omega", 0.7827, 3, 0, 0.0), ("K*", 0.8938, 12, 0, 0.0),
        ("eta'", 0.9578, 1, 0, 0.0), ("f0_980", 0.9900, 1, 0, 0.0), ("a0_980", 0.9800, 3, 0, 0.0),
        ("phi", 1.0195, 3, 0, 0.0), ("h1", 1.1660, 3, 0, 0.0), ("b1", 1.2295, 9, 0, 0.0),
        ("a1", 1.2300, 9, 0, 0.0), ("f2", 1.2755, 5, 0, 0.0), ("K1", 1.2720, 12, 0, 0.0),
        ("a2", 1.3182, 15, 0, 0.0), ("K2*", 1.4273, 20, 0, 0.0),
        ("p", 0.9383, 2, 1, 1.0), ("n", 0.9396, 2, 1, 0.0), ("Lambda", 1.1157, 2, 1, 0.0),
        ("Sigma", 1.1932, 6, 1, 0.0), ("Delta", 1.2320, 16, 1, 0.5), ("Xi", 1.3183, 4, 1, 0.0),
        ("Sigma*", 1.3846, 12, 1, 0.0), ("Lambda*", 1.4051, 2, 1, 0.0), ("N1440", 1.4400, 4, 1, 0.5),
        ("Lambda1520", 1.5195, 4, 1, 0.22), ("N1520", 1.5150, 8, 1, 0.5), ("N1535", 1.5300, 4, 1, 0.5),
        ("Xi*", 1.5334, 8, 1, 0.0), ("Delta1600", 1.5700, 16, 1, 0.5), ("Delta1620", 1.6100, 8, 1, 0.5),
        ("N1650", 1.6550, 4, 1, 0.5), ("Omega", 1.6725, 4, 1, 0.0), ("N1675", 1.6750, 12, 1, 0.5),
        ("N1680", 1.6850, 12, 1, 0.5), ("Delta1700", 1.7100, 16, 1, 0.5),
        ("Delta1905", 1.8800, 24, 1, 0.5), ("Delta1950", 1.9300, 32, 1, 0.5),
    ]

    u_grid = np.linspace(0.0, 35.0, 1401)
    du_g = u_grid[1] - u_grid[0]
    u2_g = u_grid**2

    def hrg_tensors(T, mu):
        Hb = {2: np.zeros((2, 2)), 3: np.zeros((2, 2, 2)), 4: np.zeros((2, 2, 2, 2))}
        n_p_tot = E_p_tot = E_pi = 0.0
        for name, m, g, B, br in HADRONS:
            x = m / T
            sq = np.sqrt(u2_g + x**2)
            E = T * sq
            w = u2_g * np.exp(-(sq - x)) * du_g
            I0 = float(np.sum(w))
            n0 = (g / (2.0 * math.pi**2)) * (T**3) * math.exp(-x) * I0
            Em = [1.0] + [float(np.sum(w * (E**r))) / I0 for r in range(1, 5)]
            if name == "pi":
                E_pi = Em[1]
            for q in ([0] if B == 0 else [1, -1]):
                nsp = n0 * math.exp(q * mu / T)
                if B == 1 and q == 1 and br > 0:
                    n_p_tot += br * nsp
                    E_p_tot += br * nsp * Em[1]
                for a in range(2):
                    for b in range(2):
                        je = (1 - a) + (1 - b); jn = a + b
                        Hb[2][a, b] += nsp * Em[je] * (q**jn)
                        for c in range(2):
                            je3 = je + (1 - c); jn3 = jn + c
                            Hb[3][a, b, c] += nsp * Em[je3] * (q**jn3)
                            for d in range(2):
                                Hb[4][a, b, c, d] += nsp * Em[je3 + (1 - d)] * (q**(jn3 + d))
        return Hb, n_p_tot, E_p_tot / n_p_tot, E_pi

    def eval_maxent_pt(T, mu, muc, Tc, a1_deg, a2_deg, w_m, rho_m):
        a1, a2 = math.radians(a1_deg), math.radians(a2_deg)
        s12 = math.sin(a1 - a2)
        rT = math.cos(a2) / (Tc * w_m * rho_m * s12)
        rmu = math.sin(a2) / (Tc * w_m * rho_m * s12)
        hT = -math.cos(a1) / (Tc * w_m * s12)
        hmu = -math.sin(a1) / (Tc * w_m * s12)
        r0 = rT * (T - Tc) + rmu * (mu - muc)
        h0 = hT * (T - Tc) + hmu * (mu - muc)
        _, th0 = solve_schofield(r0, h0)
        dh_de = T**2 * hT + T * mu * hmu
        dh_dn = T * hmu
        chi2_h, chi3_h, chi4_h = chi234_at_rh(r0, h0)
        v = np.array([dh_de, dh_dn])
        dH2 = (Tc**3) * chi2_h * np.einsum("i,j->ij", v, v)
        dH3 = (Tc**3) * chi3_h * np.einsum("i,j,k->ijk", v, v, v)
        dH4 = (Tc**3) * chi4_h * np.einsum("i,j,k,l->ijkl", v, v, v, v)

        Hb, np_t, Ep_t, Epi = hrg_tensors(T, mu)
        Hb2i = np.linalg.inv(Hb[2])
        Hb3u = np.einsum("de,ebc->dbc", Hb2i, Hb[3])
        Hb4u = np.einsum("fe,ebcd->fbcd", Hb2i, Hb[4])
        Hh2 = dH2
        Hh3 = dH3 - (np.einsum("ad,dbc->abc", Hh2, Hb3u)
                     + np.einsum("bd,dac->abc", Hh2, Hb3u)
                     + np.einsum("cd,dab->abc", Hh2, Hb3u))
        sub4_6 = (np.einsum("abf,fcd->abcd", Hh3, Hb3u) + np.einsum("acf,fbd->abcd", Hh3, Hb3u)
                  + np.einsum("adf,fbc->abcd", Hh3, Hb3u) + np.einsum("bcf,fad->abcd", Hh3, Hb3u)
                  + np.einsum("bdf,fac->abcd", Hh3, Hb3u) + np.einsum("cdf,fab->abcd", Hh3, Hb3u))
        sub4_4 = (np.einsum("af,fbcd->abcd", Hh2, Hb4u) + np.einsum("bf,facd->abcd", Hh2, Hb4u)
                  + np.einsum("cf,fabd->abcd", Hh2, Hb4u) + np.einsum("df,fabc->abcd", Hh2, Hb4u))
        sub4_3 = (np.einsum("ef,eab,fcd->abcd", Hh2, Hb3u, Hb3u)
                  + np.einsum("ef,eac,fbd->abcd", Hh2, Hb3u, Hb3u)
                  + np.einsum("ef,ead,fbc->abcd", Hh2, Hb3u, Hb3u))
        Hh4 = dH4 - sub4_6 - sub4_4 - sub4_3

        Pp = Hb2i[:, 0] * Ep_t + Hb2i[:, 1]
        om2p = float(np.einsum("ab,a,b->", Hh2, Pp, Pp) * np_t)
        om3p = float(np.einsum("abc,a,b,c->", Hh3, Pp, Pp, Pp) * (np_t**2))
        om4p = float(np.einsum("abcd,a,b,c,d->", Hh4, Pp, Pp, Pp, Pp) * (np_t**3))
        WE = float((Hb2i[0, 0] * dh_de + Hb2i[1, 0] * dh_dn) * Ep_t)
        WB = float(Hb2i[0, 1] * dh_de + Hb2i[1, 1] * dh_dn)
        Wpi = (Epi / Ep_t) * WE
        Wp = WE + WB
        R_en = float((dh_de / dh_dn) * (Pp[0] / Pp[1]))
        H_ratio = Hb[2][0, 1] / Hb[2][1, 1]
        map_slope = mu + T / math.tan(a1)
        return dict(th=th0, om2p=om2p, om3p=om3p, om4p=om4p,
                    psi_ising=(chi3_h**2) / (chi2_h * chi4_h),
                    psi_me=(om3p**2) / (om2p * om4p),
                    WE_WB=WE / WB, Wpi_Wp=Wpi / Wp, R_en=R_en,
                    H_ratio=H_ratio, map_slope=map_slope)

    def T_fo(mu):
        return 0.1572 - 0.075 * (mu**2) - 0.21 * (mu**4)

    rk = eval_maxent_pt(0.084, 0.560, 0.600, 0.090, 16.6, 0.0, 5.0, 1.0)
    print(f"\n6B. Karthein et al. (2508.19237) benchmark (mu_c=600, T_c=90, a1=16.6d at T=84, mu=560 MeV):")
    print(f"  R_en(feed-down)={rk['R_en']:+.4f}, W_E/W_B={rk['WE_WB']:+.4f}, (W_E/W_B)^2={rk['WE_WB']**2:.4f}, W_pi/W_p={rk['Wpi_Wp']:+.4f}")
    print(f"  Psi_Ising={rk['psi_ising']:+.4f} vs Full 2-field MaxEnt IRC Psi_MaxEnt={rk['psi_me']:+.4f}")
    print(f"  Threshold check: mu + T/tan(a1) = {rk['map_slope']:.3f} GeV < H_en/H_nn = {rk['H_ratio']:.3f} GeV => W_pi/W_p < 0!")
    assert rk["WE_WB"] < 0.0 and rk["Wpi_Wp"] < 0.0 and rk["map_slope"] < rk["H_ratio"]
    assert abs(rk["psi_me"] - rk["psi_ising"]) < 0.06

    print("\n6C. Basar-Pradeep-Stephanov (2603.23635) Scenario CX (mu_c=536, T_c=113, a1=13d, w=5, rho=1.5) along T_fo(mu):")
    print(f"  {'mu[MeV]':>7s} {'Tf[MeV]':>7s} {'th':>6s} | {'om2p':>8s} {'om3p':>9s} {'om4p':>10s} | {'Psi_3D':>8s} {'Psi_ME':>8s} | {'(WE/WB)^2':>9s} {'Wpi/Wp':>8s}")
    for mu in [0.40, 0.44, 0.48, 0.50, 0.52, 0.55]:
        Tf = T_fo(mu)
        pt = eval_maxent_pt(Tf, mu, 0.536, 0.113, 13.0, 0.0, 5.0, 1.5)
        print(f"  {mu*1e3:7.0f} {Tf*1e3:7.1f} {pt['th']:+6.3f} | {pt['om2p']:+8.4f} {pt['om3p']:+9.4f} {pt['om4p']:+10.3f} "
              f"| {pt['psi_ising']:+8.4f} {pt['psi_me']:+8.4f} | {pt['WE_WB']**2:9.4f} {pt['Wpi_Wp']:+8.4f}")
        assert pt["WE_WB"]**2 > 0.05 and pt["Wpi_Wp"] < 0.0
    print("  [PASS] Module 6 verified.\n")


# =============================================================================
# MODULE 7: EXACT POISSON-NULL VARIANCE THEOREM & STAR BES-II / iTPC / CBM SNR
# =============================================================================
def module7_statistics_and_snr():
    print("=" * 76)
    print("MODULE 7: EXACT POISSON-NULL VARIANCES (INC. S_4) & STAR BES-II / CBM SNR")
    print("=" * 76)

    rng = np.random.default_rng(2026)
    mu_mc = 20.0
    Nev_mc = 20000
    ntrials = 300

    def sample_all_T(NA, NB):
        mA, mB = float(np.mean(NA)), float(np.mean(NB))
        fA = [np.ones_like(NA, dtype=float)]
        fB = [np.ones_like(NB, dtype=float)]
        for k in range(1, 5):
            fA.append(fA[-1] * (NA - (k - 1)))
            fB.append(fB[-1] * (NB - (k - 1)))
        A = np.zeros((5, 5))
        for i in range(5):
            for j in range(5 - i):
                A[i, j] = float(np.mean(fA[i] * fB[j])) / ((mA**i) * (mB**j) * math.factorial(i) * math.factorial(j))
        X = A.copy()
        X[0, 0] = 0.0

        def pmul(P, Q):
            R = np.zeros((5, 5))
            for i1 in range(5):
                for j1 in range(5 - i1):
                    v = P[i1, j1]
                    if v == 0.0:
                        continue
                    for i2 in range(5 - i1 - j1):
                        for j2 in range(5 - i1 - j1 - i2):
                            R[i1 + i2, j1 + j2] += v * Q[i2, j2]
            return R

        X2 = pmul(X, X); X3 = pmul(X2, X); X4 = pmul(X3, X)
        L = X - 0.5 * X2 + (1.0 / 3.0) * X3 - 0.25 * X4
        c = np.zeros((5, 5))
        for i in range(5):
            for j in range(5 - i):
                c[i, j] = L[i, j] * math.factorial(i) * math.factorial(j)
        D2 = c[2, 0] - 2 * c[1, 1] + c[0, 2]
        D3 = c[3, 0] - 3 * c[2, 1] + 3 * c[1, 2] - c[0, 3]
        M3 = 0.5 * (c[3, 0] - c[2, 1] - c[1, 2] + c[0, 3])
        D4 = c[4, 0] - 4 * c[3, 1] + 6 * c[2, 2] - 4 * c[1, 3] + c[0, 4]
        M4 = 0.25 * (c[4, 0] - 2 * c[2, 2] + c[0, 4])
        S4 = D4 - 3.0 * D2 * M3
        return (D2, D3, M3, D4, M4, S4)

    samps = np.array([sample_all_T(rng.poisson(mu_mc, Nev_mc), rng.poisson(mu_mc, Nev_mc))
                      for _ in range(ntrials)])
    specs = [("D2 (T20)", 8.0, 2), ("D3 (T30)", 48.0, 3), ("M3 (T21)", 4.0, 3),
             ("D4 (T40)", 384.0, 4), ("M4 (T22)", 4.0, 4), ("S4", 384.0, 4)]
    print("7A. Poisson-null std verification (300 trials x 20k events, muA=muB=20):")
    for idx, (nm, cv, k) in enumerate(specs):
        s_mc = float(np.std(samps[:, idx], ddof=1))
        s_ex = math.sqrt(cv / (Nev_mc * (mu_mc**k)))
        ratio = s_mc / s_ex
        print(f"  {nm:10s}: MC = {s_mc:.5e}, Exact = {s_ex:.5e}, ratio = {ratio:.4f}")
        assert 0.85 < ratio < 1.15, f"MC variance check failed for {nm}: ratio={ratio}"

    sigma_th = math.sqrt(0.145 / 0.938)
    eta = np.linspace(-8.0, 8.0, 3201)
    cfgs = [
        ("IO (0.3, 0.6)",  [(-0.3, 0.3)],   [(-0.6, -0.3), (0.3, 0.6)]),
        ("FB (0, 0.6)",    [(0.0, 0.6)],    [(-0.6, 0.0)]),
        ("FB (0, 0.7)",    [(0.0, 0.7)],    [(-0.7, 0.0)]),
        ("IO (0.5, 1.0)",  [(-0.5, 0.5)],   [(-1.0, -0.5), (0.5, 1.0)]),
        ("FB (0, 1.0)",    [(0.0, 1.0)],    [(-1.0, 0.0)]),
    ]
    datasets = [
        ("7.7 GeV 0-5% (2.25M)", 41.4, 2.25e6),
        ("7.7 GeV 0-10%(4.50M)", 37.3, 4.50e6),
        ("11.5GeV 0-5% (5.80M)", 33.3, 5.80e6),
        ("19.6GeV 0-5% (13.5M)", 25.4, 13.5e6),
        ("CBM 0-5%     (100M) ", 45.0, 100.0e6),
    ]
    print(f"\n7B. Thermal-smearing geometric integrals J_pq (sigma_th={sigma_th:.4f}) & 3-sigma om_min:")
    J_store = {}
    for cname, bA, bB in cfgs:
        def prob(bins):
            p = np.zeros_like(eta)
            for lo, hi in bins:
                p += 0.5 * (erf((hi - eta) / (math.sqrt(2.0) * sigma_th))
                            - erf((lo - eta) / (math.sqrt(2.0) * sigma_th)))
            return p
        dA = sum(hi - lo for lo, hi in bA)
        dB = sum(hi - lo for lo, hi in bB)
        fD = prob(bA) / dA - prob(bB) / dB
        fY = 0.5 * (prob(bA) / dA + prob(bB) / dB)
        J = {
            "D2": float(np.trapezoid(fD**2, eta)),
            "D3": float(np.trapezoid(fD**3, eta)),
            "M3": float(np.trapezoid((fD**2) * fY, eta)),
            "D4": float(np.trapezoid(fD**4, eta)),
            "M4": float(np.trapezoid((fD**2) * (fY**2), eta)),
        }
        J_store[cname] = (dA, J)
        print(f"  [{cname}] dA={dA:.2f}: J_D2={J['D2']:.4f}, J_D3={J['D3']:+.5f}, J_M3={J['M3']:.4f}, J_D4={J['D4']:.4f}, J_M4={J['M4']:.4f}")
        for dlbl, np0, nev in datasets:
            muA = np0 * dA
            parts = []
            for key, cv, k in [("D2", 8.0, 2), ("D3", 48.0, 3), ("M3", 4.0, 3), ("D4", 384.0, 4), ("M4", 4.0, 4)]:
                sig = math.sqrt(cv / (nev * (muA**k)))
                om_min = 3.0 * sig * (np0**(k - 1)) / abs(J[key]) if abs(J[key]) > 1e-10 else float("inf")
                parts.append(f"{key}:{om_min:6.3f}" if om_min < 100 else (f"{key}:{om_min:6.1f}" if om_min < 1e4 else f"{key}:   inf"))
            print(f"    {dlbl}: " + " | ".join(parts))

    gain_3 = (J_store["FB (0, 0.6)"][1]["M3"] / abs(J_store["IO (0.3, 0.6)"][1]["D3"])) * math.sqrt(48.0 / 4.0)
    gain_4 = (J_store["FB (0, 0.6)"][1]["M4"] / J_store["IO (0.3, 0.6)"][1]["D4"]) * math.sqrt(384.0 / 4.0)
    print(f"\n  SNR gain at |y|<0.6: FB M3 / IO D3 = {gain_3:.1f}x; FB M4 / IO D4 = {gain_4:.1f}x")
    assert gain_3 > 40.0 and gain_4 > 140.0
    print("  [PASS] Module 7 verified.\n")


# =============================================================================
# MODULE 8: DIRECT TEST ON PUBLISHED STAR BES-I (101356) & BES-II (159490) DATA
#           AND ANALYTICAL PROOF OF SINGLE-WINDOW EXPONENT gamma_n DEGENERACY
# =============================================================================
def module8_star_data_and_gamma_degeneracy():
    print("=" * 76)
    print("MODULE 8: PUBLISHED STAR BES-I (101356) & BES-II (159490) DATA ANALYSIS")
    print("=" * 76)

    STAR_BESI_PROTON = [
        (  7.7, 16.0410, -0.042921, 0.005576, 0.005547, 39.7150, -0.072312, 0.005350, 0.008356),
        ( 11.5, 12.4610, -0.049951, 0.003380, 0.005833, 31.2170, -0.083533, 0.003199, 0.015540),
        ( 14.5, 10.7820, -0.048333, 0.002381, 0.003206, 27.2040, -0.076870, 0.002294, 0.006884),
        ( 19.6,  9.5955, -0.044462, 0.002282, 0.004633, 24.3420, -0.090695, 0.002156, 0.007233),
        ( 27.0,  8.4008, -0.042120, 0.001598, 0.002719, 21.3910, -0.089856, 0.001519, 0.005653),
        ( 39.0,  7.6208, -0.032416, 0.000995, 0.003866, 19.1400, -0.071517, 0.000942, 0.006852),
        ( 54.4,  7.2645, -0.036568, 0.000374, 0.002226, 18.6860, -0.071525, 0.000364, 0.005012),
        ( 62.4,  7.2576, -0.030137, 0.001548, 0.003400, 18.1120, -0.065758, 0.001460, 0.006997),
        (200.0,  7.4753, -0.015831, 0.000837, 0.006230, 18.8300, -0.048124, 0.000799, 0.009317),
    ]

    print("8A. Nested-window contrast dc2^p = c2(|y|<0.2) - c2(|y|<0.5) on STAR BES-I (101356):")
    print(f"  {'E[GeV]':>6s} | {'c2(.2)*1e3':>10s} | {'c2(.5)*1e3':>10s} | {'dc2*1e3':>9s} +/- {'err*1e3':>7s} | {'z-score':>7s}")
    w_sum = 0.0
    w_val = 0.0
    neg_count_7_62 = 0
    for E, k1_2, r2, st2, sy2, k1_5, r5, st5, sy5 in STAR_BESI_PROTON:
        c2_2, c2_5 = r2 / k1_2, r5 / k1_5
        e2 = math.hypot(st2, sy2) / k1_2
        e5 = math.hypot(st5, sy5) / k1_5
        dc = c2_2 - c2_5
        edc = math.hypot(e2, e5)
        print(f"  {E:6.1f} | {c2_2*1e3:+10.4f} | {c2_5*1e3:+10.4f} | {dc*1e3:+9.4f} +/- {edc*1e3:7.4f} | {dc/edc:+7.2f}")
        if E <= 62.4:
            if dc < 0.0:
                neg_count_7_62 += 1
            wt = 1.0 / (edc**2)
            w_sum += wt
            w_val += wt * dc

    w_mean = w_val / w_sum
    w_err = 1.0 / math.sqrt(w_sum)
    z_comb = w_mean / w_err
    print(f"  7.7-62.4 GeV (8/8 energies negative): weighted mean dc2^p = ({w_mean*1e3:+.4f} +/- {w_err*1e3:.4f}) x 10^-3 ({z_comb:+.2f} sigma)")
    assert neg_count_7_62 == 8
    assert z_comb < -5.0

    STAR_BESI_PBAR = [
        ( 11.5, 0.3798, -0.009922, 0.003524, 0.002172,  0.9627, -0.016074, 0.003433, 0.001991),
        ( 14.5, 0.6239, -0.007661, 0.002620, 0.001025,  1.5465, -0.009181, 0.002547, 0.001900),
        ( 19.6, 1.0525, -0.016725, 0.002420, 0.002117,  2.5721, -0.027896, 0.002345, 0.002400),
        ( 27.0, 1.5937, -0.015378, 0.001689, 0.001178,  3.9211, -0.033856, 0.001625, 0.002118),
        ( 39.0, 2.2841, -0.017041, 0.001037, 0.001623,  5.6731, -0.037175, 0.000998, 0.002920),
        ( 54.4, 3.0038, -0.021550, 0.000398, 0.001362,  7.5786, -0.044209, 0.000385, 0.003323),
        ( 62.4, 3.1981, -0.020675, 0.001566, 0.001833,  8.0098, -0.046448, 0.001514, 0.004570),
        (200.0, 5.6325, -0.015250, 0.000869, 0.004554, 14.2640, -0.043013, 0.000837, 0.007066),
    ]
    w_s_pb = w_v_pb = 0.0
    neg_pb = 0
    for E, k1_2, r2, st2, sy2, k1_5, r5, st5, sy5 in STAR_BESI_PBAR:
        dc = r2 / k1_2 - r5 / k1_5
        edc = math.hypot(math.hypot(st2, sy2) / k1_2, math.hypot(st5, sy5) / k1_5)
        if E <= 62.4:
            if dc < 0.0:
                neg_pb += 1
            wt = 1.0 / (edc**2)
            w_s_pb += wt
            w_v_pb += wt * dc
    wm_pb = w_v_pb / w_s_pb
    we_pb = 1.0 / math.sqrt(w_s_pb)
    print(f"  Antiprotons 11.5-62.4 GeV ({neg_pb}/7 energies negative): weighted mean dc2^pbar = ({wm_pb*1e3:+.4f} +/- {we_pb*1e3:.4f}) x 10^-3 ({wm_pb/we_pb:+.2f} sigma)")
    assert neg_pb == 7 and wm_pb < 0.0

    c1_r3, c2_r3 = 41.245, 37.38
    c1_3x, c2_3x = 41.211, 36.57
    dc2_refmult = (c2_3x / c1_3x - 1.0) / c1_3x - (c2_r3 / c1_r3 - 1.0) / c1_r3
    print(f"  BES-II 7.7 GeV RefMult3->RefMult3X shift in net-proton (C2/C1-1)/C1: {dc2_refmult*1e3:+.4f} x 10^-3")

    B_tot, N_pairs = 340.0, 24.4
    N_plus = B_tot + N_pairs
    w_p = N_plus / (N_plus + N_pairs)
    w_m = N_pairs / (N_plus + N_pairs)

    def eval_single_window_kappa(alpha, g1):
        kB2_bar = N_plus + N_pairs
        d2 = (g1 - 1.0) * kB2_bar
        kB2 = g1 * kB2_bar
        kB3 = B_tot + 3.0 * (w_p - w_m) * d2
        NA = alpha * N_plus
        h20 = alpha * d2 * (w_p**2)
        h11 = alpha * g1 * N_plus
        h21 = 2.0 * alpha * d2 * (w_p**2)
        h12 = alpha * (N_plus + d2 * w_p * (1.0 + 2.0 * w_p))
        A = h11 / kB2
        k2_ce = h20 - (h11**2) / kB2
        k3_ce = 0.0 - 3.0 * h21 * A + 3.0 * h12 * (A**2) - kB3 * (A**3)
        return k2_ce / NA, k3_ce / NA

    a1, a2 = 0.05, 0.12
    print("\n8B. Single-window exponent gamma_n = d ln|kappa_n/kappa_1| / d ln(alpha) degeneracy:")
    for lbl, g1_v in [("Ideal global conservation (g1=1.00, dhat3=0)", 1.00),
                      ("Pure 2-body repulsion + cons (g1=0.70, dhat3=0)", 0.70),
                      ("Pure 2-body repulsion + cons (g1=0.80, dhat3=0)", 0.80)]:
        r2_1, r3_1 = eval_single_window_kappa(a1, g1_v)
        r2_2, r3_2 = eval_single_window_kappa(a2, g1_v)
        gam2 = math.log(abs(r2_2 / r2_1)) / math.log(a2 / a1)
        gam3 = math.log(abs(r3_2 / r3_1)) / math.log(a2 / a1)
        print(f"  {lbl:48s}: gamma_2 = {gam2:.4f}, gamma_3 = {gam3:.4f}")
        if g1_v == 1.00:
            assert abs(gam2 - 1.0) < 1e-12 and abs(gam3 - 2.0) < 1e-12
        elif g1_v == 0.70:
            assert 0.8 < gam3 < 1.7
    print("  [PASS] Module 8 verified.\n")


if __name__ == "__main__":
    t_start = time.time()
    module1_canonical_null_and_thinning()
    module2_volume_and_shape_fluctuations()
    module3_sam3_and_exact_dimer()
    module4_noncritical_separation()
    module5_nonequilibrium_dynamics()
    module6_ising_and_maxent()
    module7_statistics_and_snr()
    module8_star_data_and_gamma_degeneracy()
    elapsed = time.time() - t_start
    print("=" * 76)
    print(f"ALL VERIFICATION CHECKS PASSED. (Total runtime: {elapsed:.2f} s)")
    print("=" * 76)
