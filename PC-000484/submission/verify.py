#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000484 (Round 2 revision for Issue #11570):
  Quantitative Spectral Bounds on Monotone-Rate Independent-Spin Flux Noise,
  Explicit 2-Rate Falling-Rate Counterexample, 2D London Conditional Correlation
  Estimates, and Conserved 2D Spin Diffusion in Superconducting Circuits.

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
Exit status 0 iff all analytical identities, numerical convergence checks,
counterexample verifications, and conditional experimental comparisons pass.
"""

import math
import time
import numpy as np
from scipy import integrate, linalg, optimize, special

t_start = time.perf_counter()

# Fundamental SI constants (CODATA 2018 / exact SI)
MU0 = 4.0e-7 * math.pi                   # H/m
MUB = 9.2740100783e-24                   # J/T
KB = 1.380649e-23                        # J/K
H_PLANCK = 6.62607015e-34                # J*s
PHI0 = 2.067833848e-15                   # Wb (h / 2e)
MUB_OVER_KB = MUB / KB                   # 0.6717138156 K/T
GAMMA_E_OVER_2PI = 2.0 * MUB / H_PLANCK  # 2.80249514e10 Hz/T = 2.8025 MHz/G

print("=" * 78)
print("PC-000484 VERIFICATION SUITE (ROUND 2 REVISION FOR ISSUE #11570)")
print("=" * 78)

# ============================================================================
# PART I, THEOREM 1: CAUCHY-POISSON SEMIGROUP, MONOTONE-RATE BOUNDS,
#                    EXPLICIT 2-RATE FALLING-RATE COUNTEREXAMPLE, & PREMISES P1/P2
# ============================================================================
print("\n[1] THEOREM 1: Quantitative Bounds for Monotone-Rate Non-Increasing-Variance Models")

# Rower et al. (arXiv:2301.07804, Table S2) Lorentzian fits to Fig. 3a PSDs
# (white readout floor C attributed to readout infidelity in Sec. S3.B subtracted):
#   B = 0 G:  S_Phi(f) = A0 / f^alpha + C
#   B > 0 G:  S_Phi(f) = A / (1 + (2 f / Gamma_R)^2) + C
# Lorentzian HWHM corner frequency: f_c = Gamma_R / 2 (angular rate pi * Gamma_R).
ROWER_A0 = 1.650        # uPhi0^2 at f = 1 Hz (err 0.002)
ROWER_ALPHA = 0.987     # err 0.004
ROWER_S2 = {
    20:  (0.438,  97.1),   # (Gamma_R [1/s], A = S(0) [uPhi0^2/Hz])
    50:  (0.890, 239.0),
    80:  (1.301, 309.0),
    100: (0.631, 219.5),
}

f_lo, f_hi = 0.05, 20.0
f_c = {B: G / 2.0 for B, (G, _) in ROWER_S2.items()}
M_rower = {B: (math.pi / 4.0) * A * G for B, (G, A) in ROWER_S2.items()}
P_band_rower = {
    B: A * f_c[B] * (math.atan(f_hi / f_c[B]) - math.atan(f_lo / f_c[B]))
    for B, (G, A) in ROWER_S2.items()
}

print("  Rower et al. (arXiv:2301.07804) Table S2 Lorentzian-fit quantities (readout floor C subtracted):")
for B in [20, 50, 80, 100]:
    G, A = ROWER_S2[B]
    S01 = A / (1.0 + (0.1 / f_c[B])**2)
    print(f"    B={B:3d} G: Gamma_R={G:.3f} s^-1, f_c={f_c[B]:.4f} Hz, S(0)={A:5.1f}, "
          f"S(0.1Hz)={S01:6.2f}, M={M_rower[B]:7.3f}, P_[0.05,20]={P_band_rower[B]:7.3f} uPhi0^2")

# ----------------------------------------------------------------------------
# 1a. CONSEQUENCES OF RATE MONOTONICITY & NON-INCREASING VARIANCE
#     (NO identification of Gamma_B/(2*pi) with f_c)
# ----------------------------------------------------------------------------
print("\n  --- 1A. MONOTONE-RATE & NON-INCREASING-VARIANCE BOUNDS (NO f_B = f_c identification) ---")

def verify_cauchy_poisson_identity():
    # (i) Log-uniform distribution (Nava Aquino & de Sousa arXiv:2302.12316v2, Eqs. 7a, 8, 9)
    V_tot = 1.0
    lam_max = 30.0
    G_uv = 1.0e9
    G_ir = G_uv * math.exp(-lam_max)
    GB_list = [math.pi * 0.438, math.pi * 1.301]

    for c_norm in [1.0, 2.0, 14.85]:
        A0_c = 0.5 * c_norm * (V_tot / lam_max)

        def S_exact_nava(f, GB):
            w = 2.0 * math.pi * f
            Gmin = G_ir + GB
            Gmax = G_uv + GB
            t1 = ((w**2 / (w**2 + GB**2))
                  * (math.atan(Gmax / w) - math.atan(Gmin / w)) / w) if w > 0 else 0.0
            t2 = ((lam_max - 0.5 * math.log((Gmax**2 + w**2) / (Gmin**2 + w**2)))
                  * GB / (w**2 + GB**2))
            # Exact factor 2 * V_tot / lam_max (Eq. 9 of 2302.12316v2 omits the factor 2 from Eq. 7a)
            return c_norm * (2.0 * V_tot / lam_max) * (t1 + t2)

        def S_direct_quad(f, GB):
            w = 2.0 * math.pi * f
            val, _ = integrate.quad(
                lambda lam: c_norm * (V_tot / lam_max)
                * 2.0 * (G_uv * math.exp(-lam) + GB)
                / (w**2 + (G_uv * math.exp(-lam) + GB)**2),
                0.0, lam_max, epsabs=1e-14, epsrel=1e-12, limit=200
            )
            return val

        for f_test in [0.0, 0.05, 0.5, 5.0]:
            s_ex = S_exact_nava(f_test, GB_list[0])
            s_qd = S_direct_quad(f_test, GB_list[0])
            assert abs(s_ex - s_qd) / s_qd < 1e-11

        for GB in GB_list:
            s0_ex = S_exact_nava(0.0, GB)
            s0_cl = (4.0 * A0_c / GB) * math.log((1.0 + GB / G_ir) / (1.0 + GB / G_uv))
            assert abs(s0_ex - s0_cl) / s0_ex < 1e-14

        M1 = 0.25 * GB_list[0] * S_exact_nava(0.0, GB_list[0])
        M2 = 0.25 * GB_list[1] * S_exact_nava(0.0, GB_list[1])
        assert (M2 - M1) <= A0_c * math.log(GB_list[1] / GB_list[0]) + 1e-15

    # (ii) Arbitrary non-1/f measure with huge ultra-slow spike (1e-8 rad/s)
    disc_w = np.array([10.0, 0.7, 2.5, 0.4, 3.0])
    disc_G = np.array([1e-8, 0.05, 1.2, 8.0, 150.0])

    def S_arb(f, GB):
        w = 2.0 * math.pi * f
        return float(np.sum(disc_w * 2.0 * (disc_G + GB) / (w**2 + (disc_G + GB)**2)))

    GB1, GB2 = math.pi * 0.438, math.pi * 1.301
    fB1, fB2 = GB1 / (2.0 * math.pi), GB2 / (2.0 * math.pi)
    f_eval = 0.3

    def poisson_ig(fp):
        ker = (fB1 / math.pi) * (1.0 / ((f_eval - fp)**2 + fB1**2) + 1.0 / ((f_eval + fp)**2 + fB1**2))
        return ker * S_arb(fp, 0.0)

    pts_u = sorted([math.log(g / (2.0 * math.pi)) for g in disc_G]
                   + [math.log(f_eval), math.log(fB1), math.log(fB2)])
    conv_val, _ = integrate.quad(lambda u: math.exp(u) * poisson_ig(math.exp(u)),
                                 -55.0, 30.0, points=pts_u, epsrel=1e-12, limit=400)
    direct_val = S_arb(f_eval, GB1)
    rel_conv = abs(conv_val - direct_val) / direct_val
    assert rel_conv < 1e-11

    M1_arb = 0.25 * GB1 * S_arb(0.0, GB1)
    M2_arb = 0.25 * GB2 * S_arb(0.0, GB2)

    def stieltjes_ig(u):
        f = math.exp(u)
        K = (f**2 * (fB2**2 - fB1**2)) / ((f**2 + fB1**2) * (f**2 + fB2**2))
        return f * K * S_arb(f, 0.0)

    stieltjes_val, _ = integrate.quad(stieltjes_ig, -55.0, 35.0, points=pts_u,
                                      epsabs=1e-15, epsrel=1e-13, limit=400)
    rel_stieltjes = abs(stieltjes_val - (M2_arb - M1_arb)) / (M2_arb - M1_arb)
    assert rel_stieltjes < 1e-11
    print(f"  Cauchy-Poisson convolution identity (arbitrary measure): rel_err = {rel_conv:.2e}")
    print(f"  Exact Stieltjes difference identity (any fB2 > fB1 > 0): rel_err = {rel_stieltjes:.2e}")

verify_cauchy_poisson_identity()

# Zero-frequency monotonicity, cumulative low-pass monotonicity, AND
# S(0)-based band-power ceiling for arbitrary site-dependent non-decreasing rates
# with non-increasing longitudinal variance r_j(B2) <= r_j(B1):
#   P_{[f_lo, f_hi]}(B2) / P_{[f_lo, f_hi]}(B1) <= 1 + f_lo * S(0; B1) / P_{[f_lo, f_hi]}(B1)
rng_t1 = np.random.default_rng(484)
for trial in range(20):
    w_rand = rng_t1.uniform(0.1, 10.0, size=60)
    y1_rand = 10.0**rng_t1.uniform(-5.0, 3.0, size=60)
    y2_rand = y1_rand + 10.0**rng_t1.uniform(-5.0, 3.0, size=60)  # non-decreasing y_j(B2) >= y_j(B1)
    S0_1 = float(np.sum(w_rand * (2.0 / math.pi) / y1_rand))
    S0_2 = float(np.sum(w_rand * (2.0 / math.pi) / y2_rand))
    assert S0_2 < S0_1
    for F_cut in [0.05, 0.2, 1.0, 20.0, 100.0]:
        P1_cum = float(np.sum(w_rand * (2.0 / math.pi) * np.arctan(F_cut / y1_rand)))
        P2_cum = float(np.sum(w_rand * (2.0 / math.pi) * np.arctan(F_cut / y2_rand)))
        assert P2_cum < P1_cum
    P1_b = float(np.sum(w_rand * (2.0 / math.pi) * (np.arctan(f_hi / y1_rand) - np.arctan(f_lo / y1_rand))))
    P2_b = float(np.sum(w_rand * (2.0 / math.pi) * (np.arctan(f_hi / y2_rand) - np.arctan(f_lo / y2_rand))))
    assert P2_b / P1_b <= 1.0 + f_lo * S0_1 / P1_b + 1e-12

s0_ceil_20 = 1.0 + f_lo * ROWER_S2[20][1] / P_band_rower[20]
s0_ceil_50 = 1.0 + f_lo * ROWER_S2[50][1] / P_band_rower[50]
ratio_S0_20_80 = ROWER_S2[80][1] / ROWER_S2[20][1]
ratio_S0_20_100 = ROWER_S2[100][1] / ROWER_S2[20][1]
ratio_P_20_50 = P_band_rower[50] / P_band_rower[20]
ratio_P_20_80 = P_band_rower[80] / P_band_rower[20]
ratio_P_50_80 = P_band_rower[80] / P_band_rower[50]

assert abs(s0_ceil_20 - 1.1710) < 5e-4
assert abs(s0_ceil_50 - 1.0782) < 5e-4
print(f"  Zero-frequency monotonicity (under non-decreasing Gamma_j & non-increasing r_j):")
print(f"    Requires S(0; B2) <= S(0; B1) | Table S2 fits RISE {ratio_S0_20_80:.2f}x (20->80G), {ratio_S0_20_100:.2f}x (20->100G)")
print(f"  S(0)-based band ceiling 1 + f_min*S(0;B1)/P_[0.05,20](B1) (monotone rates, no f_B=f_c):")
print(f"    Matching 20G Table S2 (S(0), P_band): ceiling = {s0_ceil_20:.4f}x for ANY B2>20G "
      f"| Table S2 fits: {ratio_P_20_50:.2f}x (50G), {ratio_P_20_80:.2f}x (80G)")
print(f"    Matching 50G Table S2 (S(0), P_band): ceiling = {s0_ceil_50:.4f}x for ANY B2>50G "
      f"| Table S2 fits: {ratio_P_50_80:.2f}x (80G)")

# Arbitrary-rate (including non-monotone) single-field band-fraction ceiling Eq. (3e)
for f1_b, f2_b in [(0.05, 20.0), (0.05, 50.0), (0.2, 2.0)]:
    x_opt = math.sqrt(f1_b * f2_b)
    frac_asin = (2.0 / math.pi) * math.asin((f2_b - f1_b) / (f2_b + f1_b))
    frac_opt = (2.0 / math.pi) * (math.atan(f2_b / x_opt) - math.atan(f1_b / x_opt))
    assert abs(frac_asin - frac_opt) < 1e-14
print(f"  Single-field band-fraction ceiling (2/pi)*arcsin((f2-f1)/(f2+f1)) (any rates > 0):")
print(f"    [0.05, 20] Hz: {(2/math.pi)*math.asin(19.95/20.05):.4f} | "
      f"[0.05, 50] Hz: {(2/math.pi)*math.asin(49.95/50.05):.4f} | "
      f"[0.2, 2.0] Hz: {(2/math.pi)*math.asin(1.8/2.2):.4f}")

# ----------------------------------------------------------------------------
# 1a-bis. EXPLICIT 2-RATE FALLING-RATE FIXED-VARIANCE COUNTEREXAMPLE (ROUND 2!)
#         Proves mathematically that Theorem 1's rate-monotonicity hypothesis
#         Gamma_j(B2) >= Gamma_j(B1) is STRICTLY NECESSARY!
# ----------------------------------------------------------------------------
print("\n  --- 1A-bis. EXPLICIT 2-RATE FALLING-RATE FIXED-VARIANCE COUNTEREXAMPLE (NECESSITY OF MONOTONICITY) ---")

def g_band(y):
    return math.atan(f_hi / y) - math.atan(f_lo / y)

def S_lor_s2(f, B):
    _, A = ROWER_S2[B]
    return A / (1.0 + (f / f_c[B])**2)

def S_two_rate(f, w1, y1, w2, y2):
    return (2.0 / math.pi) * (w1 * y1 / (f**2 + y1**2) + w2 * y2 / (f**2 + y2**2))

def P_band_two_rate(w1, y1, w2, y2):
    return (2.0 / math.pi) * (w1 * g_band(y1) + w2 * g_band(y2))

def P_cum_two_rate(F, w1, y1, w2, y2):
    return (2.0 / math.pi) * (w1 * math.atan(F / y1) + w2 * math.atan(F / y2))

M20, M80 = M_rower[20], M_rower[80]
f_grid_20 = np.concatenate([[0.0, 0.05, 0.1, f_c[20], f_c[80], 1.0, 5.0, 10.0, 20.0],
                            np.geomspace(0.05, 20.0, 200)])

# Construction (i): Minimal fixed total variance V_tot = M(80 G) = 315.737 uPhi0^2
#   Subpop 1: w1 = M(20G) = 33.403 uPhi0^2 (10.58%), rate RISES 0.2190 -> 0.6505 Hz
#   Subpop 2: w2 = M(80G) - M(20G) = 282.334 uPhi0^2 (89.42%), rate FALLS y_fast -> 0.6505 Hz
w1_min = M20
w2_min = M80 - M20
assert abs((w1_min + w2_min) - M80) < 1e-12

# Construction (ii): Strictly two distinct rates at BOTH 20 G and 80 G, fixed variance V_tot = M20 + M80
#   Subpop 1: w1 = M(20G) = 33.403 uPhi0^2 (9.57%), rate RISES 0.2190 -> y_fast
#   Subpop 2: w2 = M(80G) = 315.737 uPhi0^2 (90.43%), rate FALLS y_fast -> 0.6505 Hz
w1_swap, w2_swap = M20, M80

y_fast_demo = 1.0e7  # 10 MHz fast spin reservoir (inside Rower Fig. 3b high-freq band!)
# Check Construction (i)
s20_i = np.array([S_two_rate(f, w1_min, f_c[20], w2_min, y_fast_demo) for f in f_grid_20])
s80_i = np.array([S_two_rate(f, w1_min, f_c[80], w2_min, f_c[80]) for f in f_grid_20])
t20 = np.array([S_lor_s2(f, 20) for f in f_grid_20])
t80 = np.array([S_lor_s2(f, 80) for f in f_grid_20])
max_abs_20_i = float(np.max(np.abs(s20_i - t20)))
max_rel_20_i = float(np.max(np.abs(s20_i - t20) / t20))
max_rel_80_i = float(np.max(np.abs(s80_i - t80) / t80))
P20_i = P_band_two_rate(w1_min, f_c[20], w2_min, y_fast_demo)
P80_i = P_band_two_rate(w1_min, f_c[80], w2_min, f_c[80])
S0_ratio_i = s80_i[0] / s20_i[0]
S01_ratio_i = S_two_rate(0.1, w1_min, f_c[80], w2_min, f_c[80]) / S_two_rate(0.1, w1_min, f_c[20], w2_min, y_fast_demo)
Pcum20_i = P_cum_two_rate(20.0, w1_min, f_c[20], w2_min, y_fast_demo)
Pcum80_i = P_cum_two_rate(20.0, w1_min, f_c[80], w2_min, f_c[80])
# Simultaneous MHz-band drop at f = 10 MHz:
S10M_20_i = S_two_rate(1.0e7, w1_min, f_c[20], w2_min, y_fast_demo)
S10M_80_i = S_two_rate(1.0e7, w1_min, f_c[80], w2_min, f_c[80])

assert max_rel_80_i < 1e-14
assert max_rel_20_i < 2e-3 and abs(s20_i[0] - ROWER_S2[20][1]) / ROWER_S2[20][1] < 2e-7
assert abs(P80_i / P20_i - ratio_P_20_80) / ratio_P_20_80 < 2e-5
assert abs(S0_ratio_i - ratio_S0_20_80) / ratio_S0_20_80 < 2e-7
assert Pcum80_i / Pcum20_i > 9.0
assert S10M_80_i < 1e-6 * S10M_20_i

# Check Construction (ii) (two distinct rates at BOTH 20 G and 80 G)
s20_ii = np.array([S_two_rate(f, w1_swap, f_c[20], w2_swap, y_fast_demo) for f in f_grid_20])
s80_ii = np.array([S_two_rate(f, w1_swap, y_fast_demo, w2_swap, f_c[80]) for f in f_grid_20])
max_rel_20_ii = float(np.max(np.abs(s20_ii - t20) / t20))
max_rel_80_ii = float(np.max(np.abs(s80_ii - t80) / t80))
P20_ii = P_band_two_rate(w1_swap, f_c[20], w2_swap, y_fast_demo)
P80_ii = P_band_two_rate(w1_swap, y_fast_demo, w2_swap, f_c[80])
assert max_rel_20_ii < 2e-3 and max_rel_80_ii < 1e-5
assert abs(P80_ii / P20_ii - ratio_P_20_80) / ratio_P_20_80 < 2e-5

# Check Construction (iii): Strictly decreasing thermal variance V(B) = V0 * sech^2(mu_B B / k_B T)
#   With V0 = 577.50 uPhi0^2 (all-4-interface S=1/2 ceiling at sigma=5e17 m^-2) and two active rates
#   {f_c(B), y_fast} at ALL FOUR Table S2 fields B in {20, 50, 80, 100} G (one-sided M(B) < V(B)):
V0_therm = 577.50
for B_chk in [20, 50, 80, 100]:
    VB = V0_therm / math.cosh(MUB_OVER_KB * (B_chk * 1e-4) / 0.040)**2
    assert VB > M_rower[B_chk]
    s_chk = np.array([S_two_rate(f, M_rower[B_chk], f_c[B_chk], VB - M_rower[B_chk], y_fast_demo) for f in f_grid_20])
    t_chk = np.array([S_lor_s2(f, B_chk) for f in f_grid_20])
    assert float(np.max(np.abs(s_chk - t_chk) / t_chk)) < 3e-3

print(f"  Construction (i) [minimal fixed V_tot = M(80G) = {M80:.3f} uPhi0^2, y_fast = {y_fast_demo:.0e} Hz]:")
print(f"    Pop 1 ({w1_min:.3f} uPhi0^2, {100*w1_min/M80:.2f}%): rate RISES {f_c[20]:.4f} -> {f_c[80]:.4f} Hz")
print(f"    Pop 2 ({w2_min:.3f} uPhi0^2, {100*w2_min/M80:.2f}%): rate FALLS {y_fast_demo:.0e} -> {f_c[80]:.4f} Hz")
print(f"    Reproduces 80G Table S2 EXACTLY (max rel_err={max_rel_80_i:.1e}) & 20G on [0,20] Hz to "
      f"max abs_err={max_abs_20_i:.2e} uPhi0^2/Hz (max rel_err={max_rel_20_i:.2e}; S(0) err={abs(s20_i[0]-ROWER_S2[20][1])/ROWER_S2[20][1]:.2e})")
print(f"    Yields S(0) ratio={S0_ratio_i:.4f}x (S2: {ratio_S0_20_80:.4f}x), S(0.1Hz) ratio={S01_ratio_i:.4f}x, "
      f"P_[0.05,20] ratio={P80_i/P20_i:.4f}x (S2: {ratio_P_20_80:.4f}x), P_[0,20] rises {Pcum80_i/Pcum20_i:.2f}x")
print(f"    Simultaneously drops 10 MHz PSD from {S10M_20_i:.2e} to {S10M_80_i:.2e} uPhi0^2/Hz")
print(f"  Construction (ii) [2 distinct rates at BOTH 20G & 80G, fixed V_tot = M20+M80 = {M20+M80:.3f} uPhi0^2]:")
print(f"    20G: (M20 @ 0.2190 Hz, M80 @ 1e7 Hz) -> 80G: (M20 @ 1e7 Hz [rises], M80 @ 0.6505 Hz [falls])")
print(f"    Max rel_err on [0,20] Hz: 20G={max_rel_20_ii:.2e}, 80G={max_rel_80_ii:.2e} | P_[0.05,20] ratio={P80_ii/P20_ii:.4f}x")
print(f"  Construction (iii) [thermally decreasing V(B)=577.5*sech^2(mu_B B/kT), 2 rates {{f_c(B), 1e7 Hz}}]:")
print(f"    Matches ALL FOUR Table S2 Lorentzians (20,50,80,100 G) on [0,20] Hz within rel_err < 3e-3.")

# Verify Round 1 counterexample explicitly (unconstrained fB1 = 0.001 Hz, fB2 = 0.6505 Hz, delta at Gamma=0)
fB1_ce, fB2_ce = 0.001, f_c[80]
ce_ratio_unif = g_band(fB2_ce) / g_band(fB1_ce)
ce_S0_ratio = fB1_ce / fB2_ce
ce_shape_20 = (f_c[20]**2 + fB1_ce**2) / (f_lo**2 + fB1_ce**2)
s2_shape_20 = (f_c[20]**2 + f_c[20]**2) / (f_lo**2 + f_c[20]**2)
ce_s0_ceil = 1.0 + f_lo * (1.0 / fB1_ce) / g_band(fB1_ce)
assert abs(ce_ratio_unif - 73.27) < 0.05 and ce_ratio_unif > ratio_P_20_80
assert ce_ratio_unif < ce_s0_ceil
print(f"  Round 1 counterexample (monotone additive mu=delta_0, unconstrained fB1=0.001, fB2=0.6505 Hz):")
print(f"    Band ratio [0.05,20] Hz = {ce_ratio_unif:.2f}x (> Table S2 {ratio_P_20_80:.2f}x), "
      f"obeying S(0)-ceiling {ce_s0_ceil:.1f}x")
print(f"    Trade-off: 20G line shape S(0.05)/S(0.219) = {ce_shape_20:.2f}x (steep 1/f^2 vs Table S2 {s2_shape_20:.2f}x) "
      f"and S(0) DROPS {1.0/ce_S0_ratio:.1f}x (vs Table S2 {ratio_S0_20_80:.2f}x RISE)")

# Global ceiling of Nava Aquino & de Sousa's (2302.12316) log-uniform model
# over ALL 0 <= fB1 <= fB2 < inf (NO identification of fB1 with f_c(20G)):
x_uv_40mK = KB * 0.040 / H_PLANCK  # 8.335e8 Hz (hbar*Gamma_0 = k_B*T at 40 mK, 2302.12316 Fig. 2)

def nava_global_sup(lam_max, x_uv):
    x_ir = x_uv * math.exp(-lam_max)
    def nava_P(fB):
        val, _ = integrate.quad(lambda u: g_band(math.exp(u) + fB),
                                math.log(x_ir), math.log(x_uv), epsrel=1e-10, limit=200)
        return val
    P0 = nava_P(0.0)
    res = optimize.minimize_scalar(lambda lf: -nava_P(math.exp(lf)), bounds=(-8.0, 5.0), method="bounded")
    return -res.fun / P0, math.exp(res.x), x_ir

print("  Global [0.05,20] Hz band-ratio ceiling in Nava (2302.12316) log-uniform model (ALL 0<=fB1<=fB2):")
for lbl_uv, x_uv in [("f_uv = 10 MHz (Rower Fig. 3b min)", 1.0e7),
                     ("f_uv = k_B*40mK/h = 833.5 MHz (2302.12316 Fig. 2)", x_uv_40mK)]:
    r30, fopt30, xir30 = nava_global_sup(30.0, x_uv)
    r20, _, _ = nava_global_sup(20.0, x_uv)
    lm_req = optimize.brentq(lambda lm: nava_global_sup(lm, x_uv)[0] - ratio_P_20_80, 30.0, 120.0)
    xir_req = x_uv * math.exp(-lm_req)
    print(f"    {lbl_uv}:")
    print(f"      lam_max=20: SUP={r20:.4f}x | lam_max=30: SUP={r30:.4f}x (at fB1=0, fB2={fopt30:.3f} Hz, x_ir={xir30:.2e} Hz)")
    print(f"      To reach Table S2 {ratio_P_20_80:.2f}x even at fB1=0 requires lam_max >= {lm_req:.2f} "
          f"(x_ir <= {xir_req:.2e} Hz, 1/x_ir >= {1.0/(xir_req*3.1557e7):.2e} yr)")
    assert r30 < 2.70 and lm_req > 79.0

# ----------------------------------------------------------------------------
# 1b. CONDITIONAL RESULTS UNDER PREMISE (P1) [20G LORENTZIAN DOWN TO f=0] AND
#     PREMISE (P2) [EXPLICIT CORNER-RATE IDENTIFICATION f_B = f_c = Gamma_R/2]
# ----------------------------------------------------------------------------
print("\n  --- 1B. CONDITIONAL BOUNDS (Premise P1: 20G Lorentzian down to f=0; Premise P2: f_B = f_c) ---")

# Premise (P1): Reproducing the Table S2 20 G single-Lorentzian spectrum on [0, inf)
# forces rho_20(dy) = w_20 * delta(y - 0.2190 Hz) by Stieltjes uniqueness (no f_B=f_c needed).
# Then ANY non-decreasing rate evolution y_j(B2) >= 0.2190 Hz obeys:
y_opt_band = math.sqrt(f_lo * f_hi)  # 1.000 Hz
p1_sup_global = g_band(y_opt_band) / g_band(f_c[20])
p1_at_80 = g_band(f_c[80]) / g_band(f_c[20])
p1_at_50 = g_band(f_c[50]) / g_band(f_c[20])
p1_50_80 = g_band(f_c[80]) / g_band(f_c[50])
assert abs(p1_sup_global - 1.1015) < 5e-4
assert abs(p1_at_80 - 1.0945) < 5e-4
print(f"  Premise (P1) [20G Lorentzian down to f=0 => rho_20 = delta(y - 0.2190 Hz), NO f_B=f_c needed]:")
print(f"    Global [0.05,20] Hz ceiling over ALL non-decreasing y_j(B2)>=0.2190 Hz: {p1_sup_global:.4f}x (at y2={y_opt_band:.3f} Hz)")
print(f"    At Table S2 corners: 20->50G={p1_at_50:.4f}x (S2: {ratio_P_20_50:.2f}x) | "
      f"20->80G={p1_at_80:.4f}x (S2: {ratio_P_20_80:.2f}x) | 50->80G={p1_50_80:.4f}x (S2: {ratio_P_50_80:.2f}x)")

# Premise (P2): Explicit corner-rate identification assumption f_B = Gamma_B/(2*pi) = f_c = Gamma_R/2
def stieltjes_powerlaw_closed(A0, alpha, fB1, fB2):
    if abs(alpha - 1.0) < 1e-12:
        return A0 * math.log(fB2 / fB1)
    return A0 * (math.pi / (2.0 * math.sin(math.pi * (alpha - 1.0) / 2.0))) * (fB1**(1.0 - alpha) - fB2**(1.0 - alpha))

fB_20, fB_50, fB_80, fB_100 = f_c[20], f_c[50], f_c[80], f_c[100]
for alpha_chk in [0.88, ROWER_ALPHA, 1.0, 1.2]:
    num_val, _ = integrate.quad(
        lambda f: (f**2 * (fB_80**2 - fB_20**2)) / ((f**2 + fB_20**2) * (f**2 + fB_80**2)) * (ROWER_A0 / f**alpha_chk),
        0.0, np.inf, epsrel=1e-11, limit=300
    )
    cl_val = stieltjes_powerlaw_closed(ROWER_A0, alpha_chk, fB_20, fB_80)
    assert abs(num_val - cl_val) / cl_val < 1e-10

bound_alpha0987_tot = stieltjes_powerlaw_closed(ROWER_A0, ROWER_ALPHA, fB_20, fB_80)
bound_alpha0987_band, _ = integrate.quad(
    lambda f: (f**2 * (fB_80**2 - fB_20**2)) / ((f**2 + fB_20**2) * (f**2 + fB_80**2)) * (ROWER_A0 / f**ROWER_ALPHA),
    0.05, 50.0, epsrel=1e-11, limit=200
)
bound_alpha1_tot = stieltjes_powerlaw_closed(ROWER_A0, 1.0, fB_20, fB_80)
frac_in_band = bound_alpha0987_band / bound_alpha0987_tot
assert abs(frac_in_band - 0.9800) < 5e-4

dM_20_80 = M_rower[80] - M_rower[20]
S01_ratio = (ROWER_S2[80][1] / (1.0 + (0.1 / fB_80)**2)) / (ROWER_S2[20][1] / (1.0 + (0.1 / fB_20)**2))
print(f"  Premise (P2) [explicit assumption f_B = f_c = Gamma_R/2]:")
print(f"    Pointwise monotonicity on [0, 0.2190 Hz]: S(0.1 Hz) in Table S2 rises {S01_ratio:.2f}x (required: strict decrease)")
print(f"    Stieltjes bound (20G->80G, eta=1, alpha=0.987): {bound_alpha0987_tot:.4f} uPhi0^2 "
      f"({100*frac_in_band:.2f}% in [0.05,50] Hz) vs Table S2 dM={dM_20_80:.3f} => "
      f"{dM_20_80/bound_alpha0987_tot:.1f}x (alpha=1: {dM_20_80/bound_alpha1_tot:.1f}x)")

for f1_s, f2_s in [(0.001, fB_80), (0.001, 0.005)]:
    lhs_s = 0.5 * math.pi * (f2_s * ROWER_S2[80][1] - f1_s * ROWER_S2[20][1])
    rhs_s = stieltjes_powerlaw_closed(ROWER_A0, ROWER_ALPHA, f1_s, f2_s)
    print(f"    Stieltjes sensitivity (fB1={f1_s:.3f}, fB2={f2_s:.4f} Hz, eta=1): "
          f"LHS={lhs_s:.3f}, RHS={rhs_s:.4f} => ratio={lhs_s/rhs_s:.2f}x")

# Measure-independent band ceilings over ALL positive mu(dGamma) under Premise (P2)
def orientation_band_ceilings_P2():
    def gl01(n):
        t, w = np.polynomial.legendre.leggauss(n)
        return 0.5 * (t + 1.0), 0.5 * w

    u96, w96 = gl01(96)
    u192, w192 = gl01(192)
    h_sin2_96 = u96 * (2.0 - u96)
    h_sin2_192 = u192 * (2.0 - u192)
    h_cos2_96 = (1.0 - u96)**2

    def g_avg_vec(xs_arr, fB, h_pts, w_pts):
        y = xs_arr[:, None] + fB * h_pts[None, :]
        ys = np.where(y > 0.0, y, 1.0)
        return np.sum(np.where(y > 0.0, np.arctan(f_hi / ys) - np.arctan(f_lo / ys), 0.0) * w_pts[None, :], axis=1)

    r96 = g_avg_vec(np.array([0.0]), fB_80, h_sin2_96, w96)[0] / g_avg_vec(np.array([0.0]), fB_20, h_sin2_96, w96)[0]
    r192 = g_avg_vec(np.array([0.0]), fB_80, h_sin2_192, w192)[0] / g_avg_vec(np.array([0.0]), fB_20, h_sin2_192, w192)[0]
    assert abs(r96 - r192) < 1e-9

    ce_sin2 = g_avg_vec(np.array([0.0]), fB_80, h_sin2_96, w96)[0] / g_avg_vec(np.array([0.0]), 0.001, h_sin2_96, w96)[0]
    assert ce_sin2 > 100.0

    xs_grid = np.concatenate([[0.0], np.geomspace(1e-6, 1e4, 600)])
    fB2_scan = np.geomspace(fB_20, 100.0, 400)

    results_ori = {}
    for mode, h_pts in [("uniform", np.ones_like(u96)), ("sin^2(theta)", h_sin2_96), ("cos^2(theta)", h_cos2_96)]:
        g20 = g_avg_vec(xs_grid, fB_20, h_pts, w96)
        g50 = g_avg_vec(xs_grid, fB_50, h_pts, w96)
        g80 = g_avg_vec(xs_grid, fB_80, h_pts, w96)
        r_20_50 = float(np.max(g50 / g20))
        r_20_80 = float(np.max(g80 / g20))
        r_50_80 = float(np.max(g80 / g50))
        g20_0 = g20[0]
        g_scan_0 = np.array([g_avg_vec(np.array([0.0]), f2, h_pts, w96)[0] for f2 in fB2_scan])
        i_opt = int(np.argmax(g_scan_0))
        f2_opt = float(fB2_scan[i_opt])
        r_global = float(np.max(g_avg_vec(xs_grid, f2_opt, h_pts, w96) / g20))
        assert abs(r_global - g_scan_0[i_opt] / g20_0) < 1e-12
        results_ori[mode] = (r_20_50, r_20_80, r_50_80, r_global, f2_opt)

    for f_obs in [0.05, 0.10, fB_20]:
        y20 = xs_grid[:, None] + fB_20 * h_sin2_96[None, :]
        y80 = xs_grid[:, None] + fB_80 * h_sin2_96[None, :]
        s20 = np.sum((2.0 * y20 / (f_obs**2 + y20**2)) * w96[None, :], axis=1)
        s80 = np.sum((2.0 * y80 / (f_obs**2 + y80**2)) * w96[None, :], axis=1)
        rats = s80 / s20
        assert float(np.max(rats)) < 1.0 + 1e-12
        if abs(f_obs - 0.10) < 1e-9:
            s01_x0_ratio = float(rats[0])

    f_tiny = 1e-4
    k_sin2_tiny = float(np.sum((fB_80**2 * h_sin2_192 / (f_tiny**2 + (fB_80 * h_sin2_192)**2)
                                - fB_20**2 * h_sin2_192 / (f_tiny**2 + (fB_20 * h_sin2_192)**2)) * w192))
    k_sin2_exact_lim = 0.5 * math.log(fB_80 / fB_20)
    assert abs(k_sin2_tiny - k_sin2_exact_lim) < 2e-3

    lam_max_n = 30.0
    G_uv_n = 1.0e9
    G_ir_n = G_uv_n * math.exp(-lam_max_n)
    A0_n = 0.5 / lam_max_n
    GB20_n, GB80_n = math.pi * 0.438, math.pi * 1.301

    def S_nava_sin2(f, GB):
        w = 2.0 * math.pi * f
        gb = GB * h_sin2_96
        Gmin = G_ir_n + gb
        Gmax = G_uv_n + gb
        t1 = (w**2 / (w**2 + gb**2)) * (np.arctan(Gmax / w) - np.arctan(Gmin / w)) / w if w > 0 else np.zeros_like(gb)
        t2 = (lam_max_n - 0.5 * np.log((Gmax**2 + w**2) / (Gmin**2 + w**2))) * gb / (w**2 + gb**2)
        return float(np.sum((2.0 / lam_max_n) * (t1 + t2) * w96)) / A0_n

    s01_nava_sin2_ratio = S_nava_sin2(0.1, GB80_n) / S_nava_sin2(0.1, GB20_n)
    tf, wf = gl01(64)
    lf = math.log(f_lo) + tf * math.log(f_hi / f_lo)
    f_pts = np.exp(lf)
    f_wts = f_pts * math.log(f_hi / f_lo) * wf
    P20_ns = float(sum(S_nava_sin2(float(f), GB20_n) * wt for f, wt in zip(f_pts, f_wts)))
    P80_ns = float(sum(S_nava_sin2(float(f), GB80_n) * wt for f, wt in zip(f_pts, f_wts)))
    p_nava_sin2_ratio = P80_ns / P20_ns
    assert s01_nava_sin2_ratio < 0.65 and p_nava_sin2_ratio < 1.15

    print("    Measure-independent [0.05,20] Hz ceilings under Premise (P2) (fB1=0.2190 Hz, SUP over ALL mu(dGamma)):")
    for mode, (r2050, r2080, r5080, rglob, f2opt) in results_ori.items():
        print(f"      {mode:13s}: 20->50G={r2050:.4f}x | 20->80G={r2080:.4f}x | 50->80G={r5080:.4f}x | "
              f"SUP(all fB2>=fB_20)={rglob:.4f}x (at fB2={f2opt:.3f} Hz)")
    print(f"      sin^2(theta) pointwise S(0.1Hz; 80G)/S(20G) <= 1.0000x (x=0: {s01_x0_ratio:.4f}x; "
          f"Nava lam_max=30: {s01_nava_sin2_ratio:.4f}x vs Table S2 {S01_ratio:.2f}x)")
    print(f"      sin^2(theta) Nava lam_max=30 band ratio [0.05,20]Hz = {p_nava_sin2_ratio:.4f}x (Table S2: {ratio_P_20_80:.2f}x); "
          f"unconstrained counterexample (fB1=0.001): {ce_sin2:.2f}x; Stieltjes IR lim K_sin2(0+) = {k_sin2_exact_lim:.4f}")

orientation_band_ceilings_P2()

# ============================================================================
# PART I, THEOREM 2: EXACT 2D LONDON SOLVER, S=1 ZFS, & CONDITIONAL N_eff
# ============================================================================
print("\n[2] THEOREM 2: Exact 2D London/Biot-Savart Solver, S=1 ZFS, & Conditional N_eff(B) Estimates")

def patch_log_integral_self(dx, dy):
    a, b = 0.5 * dx, 0.5 * dy
    I_quad = (a * b * math.log(a**2 + b**2) - 3.0 * a * b
              + a**2 * math.atan(b / a) + b**2 * math.atan(a / b))
    return 2.0 * I_quad

def solve_london_strip(W, b, lam, nx, ny):
    dx, dy = W / nx, b / ny
    xs = -0.5 * W + (np.arange(nx) + 0.5) * dx
    ys = (np.arange(ny) + 0.5) * dy
    XX, YY = np.meshgrid(xs, ys, indexing="ij")
    rx, ry = XX.ravel(), YY.ravel()
    N = nx * ny
    dA = dx * dy

    DX = rx[:, None] - rx[None, :]
    DY = ry[:, None] - ry[None, :]
    R2 = DX**2 + DY**2
    np.fill_diagonal(R2, 1.0)
    M = -(dA / (4.0 * math.pi)) * np.log(R2)
    diag_val = -(1.0 / (2.0 * math.pi)) * patch_log_integral_self(dx, dy)
    np.fill_diagonal(M, lam**2 + diag_val)

    A_mat = np.zeros((N + 1, N + 1))
    A_mat[:N, :N] = M
    A_mat[:N, N] = 1.0
    A_mat[N, :N] = dA
    rhs = np.zeros(N + 1)
    rhs[N] = 1.0
    J = linalg.solve(A_mat, rhs)[:N]
    return rx, ry, J, dx, dy

def biot_savart_2d(px, py, rx, ry, J, dA):
    DX = px[:, None] - rx[None, :]
    DY = py[:, None] - ry[None, :]
    R2 = DX**2 + DY**2
    Bx = (dA / (2.0 * math.pi)) * ((-DY / R2) @ J)
    By = (dA / (2.0 * math.pi)) * ((DX / R2) @ J)
    return Bx, By

def eval_strip_integrals(W, b, lam, nx, ny, eps=1e-4):
    rx, ry, J, dx, dy = solve_london_strip(W, b, lam, nx, ny)
    dA = dx * dy

    n_top = 400
    x_top = -0.5 * W + (np.arange(n_top) + 0.5) * (W / n_top)
    Bx_t, By_t = biot_savart_2d(x_top, np.full(n_top, b + eps), rx, ry, J, dA)
    I_top = float(np.sum(Bx_t**2 + By_t**2) * (W / n_top))
    I_top_x = float(np.sum(Bx_t**2) * (W / n_top))

    n_side = 200
    y_side = (np.arange(n_side) + 0.5) * (b / n_side)
    Bx_s, By_s = biot_savart_2d(np.full(n_side, 0.5 * W + eps), y_side, rx, ry, J, dA)
    I_sides = float(2.0 * np.sum(Bx_s**2 + By_s**2) * (b / n_side))
    I_sides_x = float(2.0 * np.sum(Bx_s**2) * (b / n_side))

    u_pts = np.geomspace(max(eps, 1e-4), 20.0 * W, 600)
    du = np.diff(u_pts)
    u_mid = 0.5 * (u_pts[:-1] + u_pts[1:])
    Bx_v, By_v = biot_savart_2d(0.5 * W + u_mid, np.zeros_like(u_mid), rx, ry, J, dA)
    I_sivac = float(2.0 * np.sum((Bx_v**2 + By_v**2) * du))
    I_sivac_x = float(2.0 * np.sum((Bx_v**2) * du))

    I_all = 2.0 * I_top + I_sides + I_sivac
    I_all_x = 2.0 * I_top_x + I_sides_x + I_sivac_x
    I_alvac = I_top + I_sides
    I_alvac_x = I_top_x + I_sides_x
    return {
        "I_top": I_top, "I_sides": I_sides, "I_sivac": I_sivac,
        "I_alvac": I_alvac, "I_all": I_all,
        "I_top_x": I_top_x, "I_sides_x": I_sides_x, "I_sivac_x": I_sivac_x,
        "I_alvac_x": I_alvac_x, "I_all_x": I_all_x,
        "eta_top": 0.5 * I_top_x / I_top,
        "eta_sides": 0.5 * I_sides_x / I_sides,
        "eta_sivac": 0.5 * I_sivac_x / I_sivac,
        "eta_alvac": 0.5 * I_alvac_x / I_alvac,
        "eta_all": 0.5 * I_all_x / I_all,
    }

W_um, b_um, lam_um = 1.0, 0.19, 0.04
P_m = (2.0 * 18.32 + 2.0 * 90.51 + 4.0 * 1.0) * 1e-6  # 221.66 um
I_braum_an = (1.0 / (math.pi * W_um)) * (math.log(2.0 * b_um * W_um / lam_um**2) / (2.0 * math.pi)
                                         + (math.e - 1.0) / (2.0 * math.pi))

print("  2D London + Biot-Savart mesh convergence (W=1.0 um, b=190 nm, lam=40 nm, eps=0.1 nm):")
mesh_results = []
for (nx, ny) in [(40, 12), (60, 16), (80, 20), (100, 24)]:
    res = eval_strip_integrals(W_um, b_um, lam_um, nx, ny, eps=1e-4)
    mesh_results.append(res)
    print(f"    mesh {nx:3d}x{ny:2d}: I_top={res['I_top']:.5f}, I_sides={res['I_sides']:.5f}, "
          f"I_sivac={res['I_sivac']:.5f}, I_all={res['I_all']:.5f} [1/um] | "
          f"eta_top={res['eta_top']:.4f}, eta_alvac={res['eta_alvac']:.4f}, eta_all={res['eta_all']:.4f}")

rel_mesh_all = abs(mesh_results[-1]["I_all"] - mesh_results[-2]["I_all"]) / mesh_results[-1]["I_all"]
rel_mesh_top = abs(mesh_results[-1]["I_top"] - mesh_results[-2]["I_top"]) / mesh_results[-1]["I_top"]
assert rel_mesh_all < 2e-4 and rel_mesh_top < 1.5e-3
res_best = mesh_results[-1]

assert abs(res_best["I_top"] - 0.165) / 0.165 < 0.005
assert abs(res_best["I_all"] - 0.665) / 0.665 < 0.005
assert abs(I_braum_an - 0.3642) / 0.3642 < 0.001
print(f"  Mesh convergence (80x20 -> 100x24): dI_all/I_all = {rel_mesh_all:.2e}, dI_top/I_top = {rel_mesh_top:.2e}")
print(f"  Per-interface 45-deg longitudinal fractions: eta_top={res_best['eta_top']:.4f}, "
      f"eta_sides={res_best['eta_sides']:.4f}, eta_sivac={res_best['eta_sivac']:.4f}, eta_all={res_best['eta_all']:.4f}")
assert res_best["eta_sides"] < 0.06 and res_best["eta_sivac"] < 0.06
assert max(res_best["eta_top"], res_best["eta_sides"], res_best["eta_sivac"]) == res_best["eta_top"] < 0.5

print("  Surface-offset sensitivity (eps=0.1 nm is upper-bounding across [0.1, 2.0] nm):")
prev_I = np.inf
for eps_nm in [0.1, 0.5, 1.0, 2.0]:
    r_e = eval_strip_integrals(W_um, b_um, lam_um, 80, 20, eps=eps_nm * 1e-3)
    print(f"    eps={eps_nm:3.1f} nm: I_all={r_e['I_all']:.5f}, I_all_x={r_e['I_all_x']:.5f}, eta_all={r_e['eta_all']:.4f}")
    assert r_e["I_all"] <= prev_I + 1e-9
    prev_I = r_e["I_all"]

print("  Stieltjes bound (Premise P2, 20G->80G, alpha=0.987) with geometric projection (isotropic B=0 moments):")
print(f"    Top-only (eta_top={res_best['eta_top']:.4f}): bound = {res_best['eta_top']*bound_alpha0987_tot:.4f} uPhi0^2 => {dM_20_80/(res_best['eta_top']*bound_alpha0987_tot):.1f}x")
print(f"    All-4    (eta_all={res_best['eta_all']:.4f}): bound = {res_best['eta_all']*bound_alpha0987_tot:.4f} uPhi0^2 => {dM_20_80/(res_best['eta_all']*bound_alpha0987_tot):.1f}x")
lhs_ce = 0.5 * math.pi * (fB_80 * ROWER_S2[80][1] - 0.001 * ROWER_S2[20][1])
rhs_ce = stieltjes_powerlaw_closed(ROWER_A0, ROWER_ALPHA, 0.001, fB_80)
print(f"    Sensitivity at (fB1=0.001, fB2=0.6505 Hz): eta=1 => {lhs_ce/rhs_ce:.1f}x | "
      f"eta_top => {lhs_ce/(res_best['eta_top']*rhs_ce):.1f}x | eta_all => {lhs_ce/(res_best['eta_all']*rhs_ce):.1f}x")

# 2b. Exact S=1 single-ion ZFS diagonalization (orientational average, 32 vs 64 pt GL)
Sx = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=complex) / math.sqrt(2.0)
Sz = np.array([[1, 0, 0], [0, 0, 0], [0, 0, -1]], dtype=complex)

def s1_zfs_orientation_avg(D_K, B_G, T_K=0.040, n_gl=32):
    mu_pts, mu_wts = np.polynomial.legendre.leggauss(n_gl)
    th_pts = np.arccos(mu_pts)
    b_over_kT = 2.0 * MUB_OVER_KB * (B_G * 1e-4) / T_K
    D_over_kT = D_K / T_K
    vt, vd = 0.0, 0.0
    for th, wt in zip(th_pts, mu_wts):
        Sn = math.sin(th) * Sx + math.cos(th) * Sz
        H = D_over_kT * (Sn @ Sn) + b_over_kT * Sz
        evals, evecs = linalg.eigh(H)
        evals -= evals[0]
        w = np.exp(-evals)
        w /= np.sum(w)
        Sz_eig = evecs.conj().T @ Sz @ evecs
        mean_z = float(np.real(np.sum(w * np.diag(Sz_eig))))
        mean_z2 = float(np.real(np.sum(w * np.diag(Sz_eig @ Sz_eig))))
        var_tot = mean_z2 - mean_z**2
        var_diag = float(np.real(np.sum(w * np.abs(np.diag(Sz_eig))**2))) - mean_z**2
        vt += 0.5 * wt * var_tot
        vd += 0.5 * wt * var_diag
    return vt, vd

print("  Exact S=1 (g=2) ZFS longitudinal variance at B=80 G, T=40 mK (32 vs 64 pt Gauss-Legendre):")
for D_K in [-1.5, -0.43, 0.0, +0.43, +1.5]:
    vt32, vd32 = s1_zfs_orientation_avg(D_K, 80.0, 0.040, n_gl=32)
    vt64, vd64 = s1_zfs_orientation_avg(D_K, 80.0, 0.040, n_gl=64)
    assert abs(vt32 - vt64) < 1e-6 and abs(vd32 - vd64) < 1e-6
    print(f"    D={D_K:+5.2f} K: Var_tot(Sz)={vt64:.5f}, Var_diag(Sz)={vd64:.5f} => v_m = Var_diag(m_||)/mu_B^2 = {4.0*vd64:.4f}")
assert s1_zfs_orientation_avg(+0.43, 80.0, 0.040, 64)[1] < 1e-4

# 2c. Vector-extracted Rower Fig. 2(b,c) data & CONDITIONAL N_eff(B) estimates
ROWER_FIG2 = [
    (  0, 3.1352, 0.6990, False),
    ( 10, 2.6615, 0.6641, False),
    ( 20, 3.0765, 0.6476, False),
    ( 30, 4.0811, 0.6266, False),
    # B = 40 G excluded: outlier dominated by applied field noise (Rower Fig. S2)
    ( 50, 5.1584, 0.6321, True),
    ( 60, 5.8320, 0.6162, True),
    ( 70, 7.6057, 0.6019, True),
    ( 80, 8.1485, 0.6047, True),
    ( 90, 5.0392, 0.5971, True),
    (100, 6.0284, 0.5994, False),
]
DWDPHI = 2.0 * math.pi * 26.0e9  # rad/s/Phi0

sqrt_A_echo0 = (0.6990e6) / (math.sqrt(math.log(2.0)) * DWDPHI) * 1e6  # uPhi0
ln_ratio_0 = (3.1352 / 0.6990)**2 * math.log(2.0)
assert abs(sqrt_A_echo0 - 5.14) < 0.02
print(f"  B=0 G self-consistency: Gamma_E=0.6990 us^-1 => sqrt(A_Phi)={sqrt_A_echo0:.2f} uPhi0 "
      f"(Rower text: 4.95 uPhi0); Gamma_R/Gamma_E => ln(1/(2pi f_ir t))={ln_ratio_0:.2f}")

pref_q = P_m * (MU0 * MUB / PHI0)**2 * 1e12  # (uPhi0)^2 * m^2 * um
G_tot_all = pref_q * (res_best["I_all"] * 1e6)       # (uPhi0)^2 per m^-2
G_par_all = pref_q * (0.5 * res_best["I_all_x"] * 1e6)
G_par_alvac = pref_q * (0.5 * res_best["I_alvac_x"] * 1e6)
C_ref_5e17 = G_par_all * 5.0e17  # 577.50 (uPhi0)^2
assert abs(C_ref_5e17 - 577.50) < 0.05

var_trans_u = (G_tot_all - G_par_all) * 5.0e17
print("  Ramsey transverse Larmor leakage upper bound (S=1/2, g=2, sigma=5e17 m^-2, at t_R = 1/Gamma_R):")
for B_chk, G_R_chk in [(20, 3.0765), (30, 4.0811), (80, 8.1485), (100, 6.0284)]:
    wL = 2.0 * math.pi * GAMMA_E_OVER_2PI * (B_chk * 1e-4)
    leak_exp = 2.0 * (DWDPHI**2) * (var_trans_u * 1e-12) / (wL**2)
    t_R = 1.0 / (G_R_chk * 1e6)
    eq_var_tR = 4.0 * var_trans_u / (wL * t_R)**2
    eq_var_02 = 4.0 * var_trans_u / (wL * 0.2e-6)**2
    print(f"    B={B_chk:3d} G: 0.5*<phi_perp^2> <= {leak_exp:.2e} ({100*leak_exp:.4f}% of 1/e decay, "
          f"eq_var={eq_var_tR:.2f} uPhi0^2 at t_R={t_R*1e6:.3f} us; {eq_var_02:.2f} uPhi0^2 at 0.2 us)")
    if B_chk == 20:
        assert leak_exp < 8e-4 and eq_var_tR < 0.60
    if B_chk >= 80:
        assert leak_exp < 5e-5 and eq_var_tR < 0.25

print("  CONDITIONAL N_eff(B) estimates from Rower Fig. 2(b) assuming S=1/2, g=2, T_spin=40 mK, W=1.00 um, f_spin=1:")
print("    (Exact parametric scaling: N_eff_est = (f_spin / v_m) * (5e17 / sigma) * (<dPhi^2>_qs / 577.50 uPhi0^2))")
print("    B(G) | Beat? | Gamma_R(us^-1) | <dPhi^2>_qs | Ceil(5e17,all) | N_eff(5e17) | N_eff(2.2e17) | N_eff(5e17,AlVac)")
neff_table = {}
for B_G, G_R, G_E, beat in ROWER_FIG2:
    var_qs = 2.0 * ((G_R * 1e6) / DWDPHI)**2 * 1e12  # (uPhi0)^2
    sech2 = 1.0 / math.cosh(MUB_OVER_KB * (B_G * 1e-4) / 0.040)**2
    if B_G == 0:
        c_5e17 = G_tot_all * 5.0e17
        c_2p2e17 = G_tot_all * 2.2e17
        c_alvac = pref_q * (res_best["I_alvac"] * 1e6) * 5.0e17
    else:
        c_5e17 = G_par_all * 5.0e17 * sech2
        c_2p2e17 = G_par_all * 2.2e17 * sech2
        c_alvac = G_par_alvac * 5.0e17 * sech2
    n5 = var_qs / c_5e17
    n22 = var_qs / c_2p2e17
    nal = var_qs / c_alvac
    neff_table[B_G] = (var_qs, c_5e17, n5, n22, nal)
    bflag = "yes" if beat else "no "
    print(f"    {B_G:4d} |  {bflag}  |     {G_R:6.4f}     |   {var_qs:7.1f}   |     {c_5e17:6.1f}     |    {n5:5.2f}    |     {n22:5.2f}     |       {nal:5.2f}")

assert neff_table[80][2] > 8.7 and neff_table[80][3] > 19.8
assert neff_table[100][2] > 4.8 and neff_table[100][3] > 10.9
assert neff_table[30][2] > 2.1 and neff_table[30][3] > 4.8

print("  CONDITIONAL SENSITIVITY across spin quantum number S, ZFS D, critical density sigma_crit, and spin fraction f_spin (T=40 mK, all-4, W=1.00 um):")
for B_s in [30, 80, 100]:
    vq = neff_table[B_s][0]
    vm_half = 1.0 / math.cosh(MUB_OVER_KB * (B_s * 1e-4) / 0.040)**2
    vm_s1_iso = 4.0 * s1_zfs_orientation_avg(0.0, float(B_s), 0.040, 64)[1]
    vm_s1_ea = 4.0 * s1_zfs_orientation_avg(-0.43, float(B_s), 0.040, 64)[1]
    print(f"    B={B_s:3d} G (<dPhi^2>_qs = {vq:6.1f} uPhi0^2):")
    for sp_lbl, vm in [("S=1/2, g=2       ", vm_half),
                       ("S=1, g=2, D=0    ", vm_s1_iso),
                       ("S=1, g=2, D=-0.43", vm_s1_ea)]:
        n5_sp = vq / (C_ref_5e17 * vm)
        n22_sp = n5_sp * (5.0 / 2.2)
        sig_crit = n5_sp * 5.0e17
        f_min_5 = 1.0 / n5_sp
        print(f"      {sp_lbl} (v_m={vm:.4f}): N_eff(5e17)={n5_sp:5.2f} | (2.2e17)={n22_sp:5.2f} | "
              f"sigma_crit(f=1)={sig_crit:.2e} m^-2 | f_spin_min(5e17)={f_min_5:.3f}")
        if B_s == 80 and "D=0" in sp_lbl:
            assert abs(n5_sp - 3.35) < 0.01 and abs(n22_sp - 7.61) < 0.01
        if B_s == 100 and "D=0" in sp_lbl:
            assert abs(n5_sp - 1.87) < 0.01 and abs(n22_sp - 4.25) < 0.01
        if B_s == 30 and "D=0" in sp_lbl:
            assert abs(n5_sp - 0.81) < 0.01 and abs(n22_sp - 1.85) < 0.01

# Check 2-rate falling-rate counterexample also fits inside two-sided isotropic S=1 independent-spin variance!
c5_80_s1iso = C_ref_5e17 * (4.0 * s1_zfs_orientation_avg(0.0, 80.0, 0.040, 64)[1])
assert c5_80_s1iso > 2.0 * M_rower[80]  # 1485.8 > 631.5 uPhi0^2!
print(f"  Consistency check (S=1, D=0, sigma=5e17 m^-2 at 80 G): independent variance = {c5_80_s1iso:.1f} > 2*M(80G) = {2*M_rower[80]:.1f} uPhi0^2")

# 2c-bis. Reconciliation of Table S2 (Fig. 3a) vs Fig. 2(b,c) & Ramsey-independent conditional estimates
A_echo_text = 4.95**2  # 24.5025 (uPhi0)^2 (Rower Sec. S1.A)
A_echo_fig2c0 = sqrt_A_echo0**2  # 26.42 (uPhi0)^2 (Fig. 2c at B=0 G)
kappa0_text = A_echo_text / ROWER_A0
kappa0_fig2c = A_echo_fig2c0 / ROWER_A0
M_80_1s = M_rower[80]
M_80_2s = 2.0 * M_80_1s
fc80 = f_c[80]
P_80_band_1s = ROWER_S2[80][1] * fc80 * (math.atan(50.0 / fc80) - math.atan(0.05 / fc80))
P_80_band_2s = 2.0 * P_80_band_1s
A_echo_80 = ((0.6047e6) / (math.sqrt(math.log(2.0)) * DWDPHI) * 1e6)**2
var_echo_10Hz_1MHz = 2.0 * A_echo_80 * math.log(1.0e5)
c5_80 = neff_table[80][1]
c22_80 = c5_80 * (2.2 / 5.0)
calv_80 = neff_table[80][0] / neff_table[80][4]

print("  Reconciliation of Rower Table S2 (Fig. 3a) vs Fig. 2(b,c) & Ramsey-independent conditional estimates:")
print(f"    B=0 G baseline scale offset: A_echo(Sec S1.A)/A0_S2 = {A_echo_text:.2f}/{ROWER_A0:.3f} = {kappa0_text:.2f}x "
      f"(Fig 2c: {A_echo_fig2c0:.2f}/{ROWER_A0:.3f} = {kappa0_fig2c:.2f}x; 2x larger if Table S2 is 1-sided)")
print(f"    B=80 G ratio var_qs(Fig 2b) / M(80G) = {neff_table[80][0]:.1f}/{M_80_1s:.2f} = {neff_table[80][0]/M_80_1s:.2f}x "
      f"(vs 2*M: {neff_table[80][0]/M_80_2s:.2f}x)")
print("    Convention-invariant B=0-normalized ratio [2*M(B)/A0_S2] vs [var_qs(B)/A_echo(0G)]:")
for B_r in [20, 50, 80, 100]:
    r_s2 = 2.0 * M_rower[B_r] / ROWER_A0
    r_f2 = neff_table[B_r][0] / A_echo_fig2c0
    print(f"      B={B_r:3d} G: Table S2 = {r_s2:6.1f} | Fig 2b/2c = {r_f2:5.1f} | S2/Fig2 = {r_s2/r_f2:.2f}x")
print("    Ramsey-independent conditional N_eff(80 G) estimates (ZERO Fig. 2b Ramsey input, T=40 mK, W=1.0 um, f_spin=1):")
for lbl_r, v_r in [
    ("Unrescaled S2 2-sided Lor only (631.5 uPhi0^2)", M_80_2s),
    ("Unrescaled S2 2-sided [0.05,50]Hz (595.4 uPhi0^2)", P_80_band_2s),
    ("Unrescaled S2 1-sided Lor only (315.7 uPhi0^2)", M_80_1s),
    ("Unrescaled S2 1-sided Lor + echo 1/f[10Hz-1MHz] (771.0)", M_80_1s + var_echo_10Hz_1MHz),
    ("Unrescaled S2 2-sided Lor + echo 1/f[10Hz-1MHz] (1086.7)", M_80_2s + var_echo_10Hz_1MHz),
    ("B=0 echo-calibrated S2 Lor (kappa0*2M = 9377 uPhi0^2)", kappa0_text * M_80_2s),
]:
    print(f"      {lbl_r:56s}: S=1/2(5e17)={v_r/c5_80:5.2f} | (2.2e17)={v_r/c22_80:5.2f} | "
          f"(AlVac)={v_r/calv_80:5.2f} | S=1,D=0(5e17)={v_r/c5_80_s1iso:5.2f}")
assert M_80_2s / c5_80 > 1.10 and (M_80_1s + var_echo_10Hz_1MHz) / c5_80 > 1.35 and (M_80_2s + var_echo_10Hz_1MHz) / c5_80 > 1.90
assert (M_80_2s / c5_80_s1iso) < 1.0 and ((M_80_2s + var_echo_10Hz_1MHz) / c5_80_s1iso) < 1.0

# 2c-ter. Spin-temperature T_spin sweep [20, 100] mK (+ T -> inf) & shadow-evaporation wire-width sweep
print("  Wire-width sensitivity W in [1.00, 1.35] um (80x20 mesh, exact centerline P(W) = 2X + 2Y + 4W):")
w_sweep = {}
for W_s in [1.00, 1.10, 1.25, 1.35]:
    r_w = eval_strip_integrals(W_s, b_um, lam_um, 80, 20, eps=1e-4)
    P_w = (2.0 * 18.32 + 2.0 * 90.51 + 4.0 * W_s) * 1e-6
    c5_inf = P_w * (MU0 * MUB / PHI0)**2 * 1e12 * (0.5 * r_w["I_all_x"] * 1e6) * 5.0e17
    w_sweep[W_s] = (r_w, P_w, c5_inf)
    print(f"    W={W_s:.2f} um (P={P_w*1e6:.2f} um): I_all={r_w['I_all']:.5f}, I_all_x={r_w['I_all_x']:.5f}, "
          f"eta_all={r_w['eta_all']:.4f} | Ceil(5e17,T->inf)={c5_inf:.1f} uPhi0^2")
assert w_sweep[1.25][2] < w_sweep[1.00][2] and w_sweep[1.35][2] < w_sweep[1.25][2]

L_horiz = 2.0 * (18.32 + 1.35) * 1e-6
L_vert = 2.0 * (90.51 + 1.00) * 1e-6
c5_comp_inf = (MU0 * MUB / PHI0)**2 * 1e12 * 5.0e17 * 0.5 * (
    L_horiz * w_sweep[1.00][0]["I_all_x"] + L_vert * w_sweep[1.35][0]["I_all_x"]
) * 1e6
print(f"    Composite loop (horiz W=1.00 um, vert W=1.35 um, P={(L_horiz+L_vert)*1e6:.2f} um): "
      f"Ceil(5e17,T->inf)={c5_comp_inf:.1f} uPhi0^2 ({c5_comp_inf/w_sweep[1.00][2]:.4f}x of nominal W=1.00 um)")

c5_100_inf = G_par_all * 5.0e17
c5_125_inf = w_sweep[1.25][2]
print(f"  Spin-temperature T_spin sweep [20, 100] mK (+ T->inf) for conditional N_eff (S=1/2, g=2, f_spin=1, 5e17 [2.2e17]):")
for w_lbl, c_inf in [("W=1.00 um (nominal, conservative)", c5_100_inf), ("W=1.25 um (shadow-evap avg)", c5_125_inf)]:
    print(f"    [{w_lbl}]")
    for T_mK in [20, 40, 85, 100, 1e9]:
        T_str = f"{T_mK:3.0f} mK" if T_mK < 1e6 else "  inf "
        cols = []
        for B_s in [30, 80, 100]:
            sech2_T = 1.0 / math.cosh(MUB_OVER_KB * (B_s * 1e-4) / (T_mK * 1e-3))**2 if T_mK < 1e6 else 1.0
            n5_T = neff_table[B_s][0] / (c_inf * sech2_T)
            n22_T = n5_T * (5.0 / 2.2)
            cols.append(f"B={B_s:3d}G: {n5_T:5.2f} ({n22_T:5.2f})")
            if B_s == 80 and T_mK > 1e6:
                assert n5_T > 8.60
            if B_s == 100 and T_mK > 1e6:
                assert n5_T > 4.70
            if B_s == 30 and T_mK > 1e6:
                assert n5_T > 2.15
        print(f"      T={T_str}: " + " | ".join(cols))

_, vd_85 = s1_zfs_orientation_avg(+0.43, 80.0, 0.085, 64)
_, vd_100 = s1_zfs_orientation_avg(+0.43, 80.0, 0.100, 64)
assert 4.0 * vd_85 < 0.02 and 4.0 * vd_100 < 0.04
print(f"  S=1 easy-plane D=+0.43 K at elevated T_spin (B=80 G): T=85 mK => Var_diag(m_||)={4*vd_85:.4f} mu_B^2; T=100 mK => {4*vd_100:.4f} mu_B^2")

# 2d. Conditional freeze-out comparison with Gunzler et al. (2501.03661, T_S = 85 mK)
def brillouin_var_ratio(N_spin, B_T, T_K):
    S = 0.5 * N_spin
    ms = np.arange(-S, S + 0.5, 1.0)
    beta_h = 2.0 * MUB_OVER_KB * B_T / T_K
    e = -beta_h * ms
    e -= np.max(e)
    w = np.exp(e)
    w /= np.sum(w)
    var_z = float(np.sum(w * ms**2) - (np.sum(w * ms))**2)
    var_0 = S * (S + 1.0) / 3.0
    return var_z / var_0

B_half_gunzler_mT = math.acosh(math.sqrt(2.0)) * 0.085 / MUB_OVER_KB * 1e3
B_quarter_gunzler_mT = math.acosh(2.0) * 0.085 / MUB_OVER_KB * 1e3
print("  Conditional freeze-out comparison with Gunzler et al. (2501.03661, T_S=85 mK, N_eff=1):")
print(f"    Single spin (N=1, 85 mK): variance halved at B={B_half_gunzler_mT:.1f} mT, amplitude sqrt(A) halved at B={B_quarter_gunzler_mT:.1f} mT")
for N_cl in [10, 15, 20]:
    B_half_ising_G = math.acosh(math.sqrt(2.0)) * 0.040 / (N_cl * MUB_OVER_KB) * 1e4
    r_heis_80 = brillouin_var_ratio(N_cl, 0.008, 0.040)
    r_ising_80 = 1.0 / math.cosh(N_cl * MUB_OVER_KB * 0.008 / 0.040)**2
    print(f"    Cluster N={N_cl:2d} (40 mK): Ising B_(1/2)={B_half_ising_G:4.1f} G; at 80 G: Ising sech^2={r_ising_80:.3f}, Heisenberg Var/Var(0)={r_heis_80:.3f}")


# ============================================================================
# PART II, THEOREM 3: EXACT SINGLE-JUNCTION Q-LIMIT & SAFETY DISTANCE (2609.03059)
# ============================================================================
print("\n[3] THEOREM 3: Exact Q-Limit & Flux-Line Prefactors in Kruti & Riwar (2609.03059)")

ratio_single_vs_eq5 = math.sqrt(0.5) / 0.25             # 2 * sqrt(2)
ratio_single_vs_eq9_2s = 4.0 * math.sqrt(2.0) * math.pi # 2*sqrt(2) * (2*pi)
ratio_single_vs_eq9_1s = 2.0 * math.sqrt(2.0) * math.pi # 2*sqrt(2) * pi
ratio_squid_vs_eq9_2s = 4.0 * math.pi                   # 2 (S11+S22) * (2*pi)
safety_dist_boost = ratio_single_vs_eq5**0.25           # (2*sqrt(2))^(1/4)

assert abs(ratio_single_vs_eq5 - 2.0 * math.sqrt(2.0)) < 1e-14
assert abs(ratio_single_vs_eq9_2s - 17.771531752633464) < 1e-12
assert abs(safety_dist_boost - 1.2968395546510096) < 1e-12
print(f"  Single-junction Gamma_1 / K&R Eq.(5)[S22=0] = 2*sqrt(2) = {ratio_single_vs_eq5:.6f}")
print(f"  Single-junction Q_max reduction vs K&R Eq.(9): 4*sqrt(2)*pi = {ratio_single_vs_eq9_2s:.4f}x (2-sided A), "
      f"2*sqrt(2)*pi = {ratio_single_vs_eq9_1s:.4f}x (1-sided A); symmetric SQUID: 4*pi = {ratio_squid_vs_eq9_2s:.4f}x (2-sided A)")
print(f"  Single-junction flux-line Q (Eq. 51) reduced by 2*sqrt(2); safety distance x_0^Q (Eq. 52) boosted by (2*sqrt(2))^(1/4) = {safety_dist_boost:.4f}x")
for Ej_over_Ec_Koch in [50.0, 80.0]:
    Ec_KR_over_Ej = 4.0 / Ej_over_Ec_Koch
    vals = []
    for A_u in [1.0, 2.0, 5.0]:
        A = A_u * 1e-6
        Q_kr = math.sqrt(Ec_KR_over_Ej) / (math.pi**2 * A**2)
        Q_s2 = math.sqrt(2.0 * Ec_KR_over_Ej) / (8.0 * math.pi**3 * A**2)
        vals.append(f"A={A_u:.0f}uPhi0: Q_KR={Q_kr:.2e} -> Q_single(2s)={Q_s2:.2e} (1s:{2*Q_s2:.2e})")
    print(f"  E_J/E_C,Koch={Ej_over_Ec_Koch:.0f}: " + " | ".join(vals))


# ============================================================================
# PART II, THEOREM 4: EXACT 2D FOURIER ANALYSIS & CONSERVED 2D SPIN DIFFUSION
# ============================================================================
print("\n[4] THEOREM 4: Full Eq.(34) 2D Fourier Analysis & Conserved 2D Spin Diffusion")

def kr_eq34(x0, y0, D=1.0, dz=0.01):
    dx = -x0
    tot = 0.0
    for y in (y0, D - y0):
        R = math.sqrt(dx**2 + y**2 + dz**2)
        h = math.log((R + dx) / (R - dx))
        tot += (1.0 / R) * (dx * y / (dx**2 + dz**2) + h / math.pi)
    return tot

def bs_eq44(x0, y0, D=1.0, dz=0.01):
    r0 = math.sqrt(x0**2 + y0**2 + dz**2)
    rD = math.sqrt(x0**2 + (D - y0)**2 + dz**2)
    t_br = (-x0 / (x0**2 + dz**2)) * (y0 / r0 + (D - y0) / rD)
    def wing_int(Y, sign, th_a, th_b):
        c = x0**2 + Y**2 + dz**2
        sc = math.sqrt(c)
        val, _ = integrate.quad(
            lambda th: sign * (1.0 / math.pi) * (math.cos(th) * Y - math.sin(th) * x0)
                       / (sc * (sc - (x0 * math.cos(th) + Y * math.sin(th)))),
            th_a, th_b, epsrel=1e-12, limit=200
        )
        return val
    return t_br + wing_int(y0, -1.0, -math.pi, 0.0) + wing_int(y0 - D, +1.0, 0.0, math.pi)

max_bs_err = 0.0
for (x0, y0) in [(0.1, -0.1), (0.5, -0.5), (2.0, -2.0), (10.0, -10.0), (0.2, 0.5)]:
    v1 = kr_eq34(x0, y0)
    v2 = bs_eq44(x0, y0)
    max_bs_err = max(max_bs_err, abs(v1 - v2) / abs(v1))
assert max_bs_err < 1e-11
print(f"  K&R Eq.(34) vs direct Biot-Savart Eq.(44): max rel_err = {max_bs_err:.2e}")

def F_full_closed(q, p, D):
    k = math.hypot(q, p)
    def ig(u):
        cu = math.cosh(u)
        arg = q * D * cu
        et = math.exp(-arg) if arg < 700.0 else 0.0
        return (1.0 + (cu - 1.0) * et) / (q**2 * cu**2 + p**2)
    val, _ = integrate.quad(ig, 0.0, 50.0, epsrel=1e-13, limit=200)
    return math.pi / k + 2.0 * q * val

max_ft_err = 0.0
for (q, p, D) in [(0.5, 0.3, 1.0), (5.0, 2.0, 1.0), (0.01, 0.02, 1.0), (1.0, 0.0, 1.0)]:
    fc = F_full_closed(q, p, D)
    f2 = math.pi / math.hypot(q, p)
    f3, _ = integrate.quad(lambda s: 2.0 * math.cos(p * s) * special.k0(q * (s + D)),
                           0.0, 50.0 / q, epsrel=1e-12, limit=300)
    if p == 0.0:
        f1, _ = integrate.quad(lambda s: 2.0 * integrate.quad(lambda t: special.k0(t), q * s, q * (s + D))[0],
                               0.0, 30.0 / q, epsrel=1e-12, limit=200)
    else:
        si, _ = integrate.quad(lambda s: math.sin(p * s) * special.k0(q * (s + D)),
                               0.0, 50.0 / q, epsrel=1e-12, limit=300)
        f1 = (2.0 * q / p) * (math.asinh(p / q) / math.hypot(q, p) - si)
    max_ft_err = max(max_ft_err, abs(fc - (f1 + f2 + f3)) / fc)
assert max_ft_err < 1e-12
print(f"  Exact Neumann 2D FT F_full(q, p; D) vs direct transform: max rel_err = {max_ft_err:.2e}")

def near_real_ig(t):
    s = 2.0 * t / (1.0 + t**2)
    c = (1.0 - t**2) / (1.0 + t**2)
    a1 = -c / (1.0 + s)
    a2 = (2.0 / math.pi) * math.log(t)
    return 4.0 * ((a1 + a2)**2) * (2.0 / (1.0 + t**2))

I_near_real, _ = integrate.quad(near_real_ig, 0.0, 1.0, epsrel=1e-13, limit=200)
I_near_fourier, _ = integrate.quad(
    lambda th: (4.0 / math.pi**2) * (math.pi + 2.0 * (math.cos(th) / math.sin(th)) * math.asinh(math.tan(th)))**2
    if th > 1e-10 else (4.0 / math.pi**2) * (math.pi + 2.0)**2,
    0.0, 0.5 * math.pi, epsrel=1e-13, limit=200
)
I_near_exact = 2.0 * math.pi + 8.0
assert abs(I_near_real - I_near_exact) / I_near_exact < 1e-12
assert abs(I_near_fourier - I_near_exact) / I_near_exact < 1e-11
print(f"  Exact near-field Euler/Parseval identity (2*pi + 8 = {I_near_exact:.10f}): "
      f"real rel_err = {abs(I_near_real - I_near_exact)/I_near_exact:.2e}, "
      f"Fourier rel_err = {abs(I_near_fourier - I_near_exact)/I_near_exact:.2e}")

def ring_density(r, D=1.0):
    def ig(phi):
        x, s = r * math.cos(phi), r * math.sin(phi)
        rD = math.hypot(x, s + D)
        a1 = (1.0 / x) * (s / r - (s + D) / rD) if abs(x) > 1e-13 else 0.0
        a2 = -(1.0 / (math.pi * r)) * math.log((1.0 + math.cos(phi)) / (1.0 - math.cos(phi)))
        a3 = -(1.0 / (math.pi * rD)) * math.log((rD + x) / (rD - x))
        return (a1 + a2 + a3)**2
    val, _ = integrate.quad(ig, 1e-12, math.pi - 1e-12, points=[0.5 * math.pi], epsrel=1e-9, limit=200)
    return 2.0 * (r**2) * val

c_near_chk = ring_density(1e-3)
c_far_chk = ring_density(1e3)
assert abs(c_near_chk - (2.0 * math.pi + 8.0)) < 1e-3
assert abs(c_far_chk - 8.0 * math.pi) / (8.0 * math.pi) < 0.01
print(f"  Full Eq.(34) real-space local ring density c(r): c(1e-3 D)={c_near_chk:.4f} -> 2(pi+4)={2*math.pi+8:.4f}; "
      f"c(1e3 D)={c_far_chk:.4f} -> 8*pi={8*math.pi:.4f} (vs K&R Eq.43: 2*pi={2*math.pi:.4f})")

n_arr = np.arange(100000)
k_arr = (2 * n_arr + 1) * math.pi
Si_arr, _ = special.sici(k_arr)
c_n = -2.0 * math.sqrt(2.0) * ((-1.0)**n_arr) * Si_arr / k_arr
parseval_raw = float(np.sum(c_n**2))
parseval_corr = parseval_raw + 0.5 / len(n_arr)
assert abs(parseval_corr - math.pi**2 / 3.0) < 1e-9

C_high_bridge = 2.0 * math.sqrt(2.0) * math.pi**2
C_low_bridge = float(8.0 * np.sum(c_n**2 / k_arr**2))
C_low_exact = (4.0 / 9.0) * (15.0 - math.pi**2)
assert abs(C_low_bridge - C_low_exact) / C_low_exact < 1e-10

oz_large_xi_num, _ = integrate.quad(lambda x: 4.0 * (x * math.log(x) + (1.0 - x) * math.log(1.0 - x))**2, 0.0, 1.0, epsrel=1e-13)
assert abs(oz_large_xi_num - (2.0 / 9.0) * (15.0 - math.pi**2)) < 1e-11
print(f"  Bridge Neumann expansion: Parseval rel_err = {abs(parseval_corr - math.pi**2/3)/(math.pi**2/3):.2e}, "
      f"C_high = 2*sqrt(2)*pi^2 = {C_high_bridge:.6f}, C_low = 4(15-pi^2)/9 = {C_low_exact:.6f} "
      f"(sum err = {abs(C_low_bridge-C_low_exact)/C_low_exact:.2e})")

def compute_W_full(r_b, r_D, n_q=60, n_p=60, n_u=50):
    xu, wu = np.polynomial.legendre.leggauss(n_u)
    xu = 0.5 * (xu + 1.0); wu = 0.5 * wu
    cu = 0.5 * (xu**(-2) + xu**2)
    du_w = wu * (2.0 / xu)

    q1_end = min(6.0, 4.0 * math.pi * r_b)
    q2_end = min(30.0, 32.0 * math.pi * r_b)
    xq1, wq1 = np.polynomial.legendre.leggauss(n_q)
    p1_q = 0.5 * q1_end * (xq1 + 1.0); p1_w = 0.5 * q1_end * wq1
    xq2, wq2 = np.polynomial.legendre.leggauss(n_q)
    p2_q = q1_end + 0.5 * (q2_end - q1_end) * (xq2 + 1.0); p2_w = 0.5 * (q2_end - q1_end) * wq2
    xq3, wq3 = np.polynomial.legendre.leggauss(n_q // 2)
    t3 = 0.5 * (xq3 + 1.0)
    p3_q = q2_end / t3; p3_w = 0.5 * wq3 * (q2_end / t3**2)
    q_pts = np.concatenate([p1_q, p2_q, p3_q])
    q_wts = np.concatenate([p1_w, p2_w, p3_w])

    xp, wp = np.polynomial.legendre.leggauss(n_p)
    phi_p = 0.25 * math.pi * (xp + 1.0)
    p_pts = np.tan(phi_p); p_wts = 0.25 * math.pi * wp / np.cos(phi_p)**2

    Q = q_pts[:, None]; P = p_pts[None, :]
    K2 = Q**2 + P**2; K = np.sqrt(K2)
    D_eff = 1.0 / r_D
    arg = np.minimum(Q[:, :, None] * D_eff * cu[None, None, :], 700.0)
    num = 1.0 + (cu[None, None, :] - 1.0) * np.exp(-arg)
    den = (Q[:, :, None]**2) * (cu[None, None, :]**2) + P[:, :, None]**2
    I_u = np.sum((num / den) * du_w[None, None, :], axis=2)
    F_val = math.pi / K + 2.0 * Q * I_u
    sinc2 = np.sinc(Q / (2.0 * math.pi * r_b))**2
    return float(np.sum((8.0 / math.pi**2) * sinc2 * (F_val**2) * (K2 / (1.0 + K2**2)) * q_wts[:, None] * p_wts[None, :]))

print("  Quadrature convergence check for cutoff-free W_full(r_b, r_D):")
for label, rb, rD in [("high-freq (r_b=1e-3, D/b=100)", 1e-3, 1e-5),
                      ("crossover (r_b=1.0,  D/b=100)", 1.0,  1e-2),
                      ("far-field (r_D=100,  D/b=100)", 1e4,  1e2)]:
    w_coarse = compute_W_full(rb, rD, n_q=40, n_p=40, n_u=35)
    w_fine = compute_W_full(rb, rD, n_q=80, n_p=80, n_u=65)
    rel = abs(w_fine - w_coarse) / w_fine
    print(f"    {label}: coarse={w_coarse:.7f}, fine={w_fine:.7f}, rel_diff={rel:.2e}")
    assert rel < 2e-3

D_over_b = 100.0
W_near_plateau = math.pi * (math.pi + 4.0)
W_far_plateau = 4.0 * math.pi**2
xi_cross_pref = math.sqrt(C_low_bridge / W_near_plateau)

print(f"  Exact conserved 2D spin-diffusion Wing vs Bridge curve (D/b = {D_over_b:.0f}):")
print(f"    Crossover scale xi_D* = sqrt(C_low/(pi(pi+4))) * sqrt(D*b) = {xi_cross_pref:.4f} * sqrt(D*b) = {xi_cross_pref*math.sqrt(D_over_b):.3f} * b")
for r_b in [1e-4, 1e-3, 1e-2, 0.1, 0.3, 1.0, 3.0, 10.0, 100.0, 1e4]:
    r_D = r_b / D_over_b
    W_val = compute_W_full(r_b, r_D, n_q=60, n_p=60, n_u=50)
    kr2 = (k_arr * r_b)**2
    B_val = D_over_b * float(8.0 * np.sum(c_n**2 * kr2 / (1.0 + kr2**2)))
    print(f"    xi_D/b={r_b:8.4g} (xi_D/D={r_D:8.4g}): W_full={W_val:9.5f} | Bridge={B_val:10.5f} | Wing/Bridge={W_val/B_val:10.5f}")
    if r_b == 1e-4:
        assert abs((W_val / B_val) - 1.0 / D_over_b) / (1.0 / D_over_b) < 0.03
    if r_b == 1.0:
        assert W_val / B_val < 0.10
    if r_b == 1e4:
        assert abs(W_val - W_far_plateau) / W_far_plateau < 0.04

def gl_panel(a, b_hi, n):
    x, w = np.polynomial.legendre.leggauss(n)
    return 0.5 * (b_hi - a) * x + 0.5 * (b_hi + a), 0.5 * (b_hi - a) * w

r_b_ghz = 1e-4
kr2_ghz = (k_arr * r_b_ghz)**2
xu_uv, wu_uv = np.polynomial.legendre.leggauss(40)
xu_uv = 0.5 * (xu_uv + 1.0); wu_uv = 0.5 * wu_uv
cu_uv = 0.5 * (xu_uv**(-2) + xu_uv**2); du_uv = wu_uv * (2.0 / xu_uv)
q1_uv, wq1_uv = gl_panel(0.0, 8.0 * math.pi, 60)
q2_uv, wq2_uv = gl_panel(8.0 * math.pi, 60.0 * math.pi, 60)
p1_uv, wp1_uv = gl_panel(0.0, 8.0 * math.pi, 50)
print(f"  Microscopic UV-cutoff check (full Eq.(34) F_full with exp(-2*k*dz), xi_D/b=1e-4, b/D={1/D_over_b:.5f}):")
for dz_over_b in [0.005, 0.001]:
    B_uv = D_over_b * float(8.0 * np.sum(c_n**2 * np.exp(-2.0 * k_arr * dz_over_b) * kr2_ghz / (1.0 + kr2_ghz**2)))
    q3_uv, wq3_uv = gl_panel(60.0 * math.pi, 15.0 / dz_over_b, 60)
    q_uv = np.concatenate([q1_uv, q2_uv, q3_uv]); wq_uv = np.concatenate([wq1_uv, wq2_uv, wq3_uv])
    p2_uv, wp2_uv = gl_panel(8.0 * math.pi, 2.0 / dz_over_b, 50)
    p3_uv, wp3_uv = gl_panel(2.0 / dz_over_b, 15.0 / dz_over_b, 50)
    p_uv = np.concatenate([p1_uv, p2_uv, p3_uv]); wp_uv = np.concatenate([wp1_uv, wp2_uv, wp3_uv])
    Qu = q_uv[:, None]; Pu = p_uv[None, :]; K2u = Qu**2 + Pu**2; Ku = np.sqrt(K2u)
    argu = np.minimum(Qu[:, :, None] * D_over_b * cu_uv[None, None, :], 700.0)
    Iu_uv = np.sum(((1.0 + (cu_uv[None, None, :] - 1.0) * np.exp(-argu))
                    / ((Qu[:, :, None]**2) * (cu_uv[None, None, :]**2) + Pu[:, :, None]**2)) * du_uv[None, None, :], axis=2)
    F_full_uv = math.pi / Ku + 2.0 * Qu * Iu_uv
    w_uv = (8.0 / math.pi**2) * (np.sinc(Qu / (2.0 * math.pi))**2) * np.exp(-2.0 * Ku * dz_over_b) * (K2u * r_b_ghz**2 / (1.0 + K2u**2 * r_b_ghz**4)) * wq_uv[:, None] * wp_uv[None, :]
    W_full_uv = float(np.sum(w_uv * F_full_uv**2))
    W_a2_uv = float(np.sum(w_uv * (math.pi / Ku)**2))
    print(f"    dz/b={dz_over_b:.3f}: W_full_uv/B_uv = {W_full_uv/B_uv:.5f} (alpha_2 only: {W_a2_uv/B_uv:.5f}; b/D = {1/D_over_b:.5f})")
    if dz_over_b == 0.005:
        assert abs((W_full_uv / B_uv) - 1.0 / D_over_b) / (1.0 / D_over_b) < 0.25
    if dz_over_b == 0.001:
        assert abs((W_full_uv / B_uv) - 1.0 / D_over_b) / (1.0 / D_over_b) < 0.12

D_tr, b_tr, w0 = 20e-6, 0.2e-6, 2.0 * math.pi * 5e9
A_wing_far = math.sqrt(5e17 / (8.0 * math.pi)) * MU0 * MUB / PHI0 * 1e6
A_wing_near = A_wing_far * math.sqrt((1.0 + 4.0 / math.pi) / 4.0)
print("  Universal 1/f wing flux-noise plateaus (sigma=5e17 m^-2, indep of D_s, b, A_wing):")
print(f"    b << xi_D << D: W_near = pi(pi+4) = {W_near_plateau:.4f}, A_Phi = {A_wing_near:.4f} uPhi0 | "
      f"D << xi_D << L_wing: W_far = 4*pi^2 = {W_far_plateau:.4f}, A_Phi = {A_wing_far:.4f} uPhi0")
print("  Calibrated transmon crossover frequencies (D=20 um, b=200 nm, f_0=5 GHz):")
for Ds_lab, Ds in [("D_s=1e-11 m^2/s (Lanting low)", 1e-11),
                   ("D_s=1e-10 m^2/s (Lanting mid)", 1e-10),
                   ("D_s=1e-8  m^2/s (Faoro-Ioffe high)", 1e-8)]:
    xi_5 = math.sqrt(Ds / w0)
    f_cross = Ds / (2.0 * math.pi * (xi_cross_pref**2 * D_tr * b_tr))
    print(f"    {Ds_lab:35s}: xi_D(5GHz)={xi_5*1e9:5.3f} nm << b=200 nm; wing-dominance only below f* = {f_cross:.2e} Hz")
    assert xi_5 < 1e-2 * b_tr and f_cross < 1e4

elapsed = time.perf_counter() - t_start
print("\n" + "=" * 78)
print(f"ALL CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
