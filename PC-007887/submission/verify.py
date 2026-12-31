#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-007887 (PC-7887):
Coronal magnetic-energy release rate in impulsive solar flares (Revision 1).

Dependencies: Python 3 standard library + numpy + scipy ONLY. No network access.
All observational datasets below are embedded verbatim from the opened primary
published sources (cited inline), including:
  - Full 4-s vector time series extracted directly from Fleishman et al. (2020,
    Science 367, 278) Fig. 3A (Loc 1, Loc 2) and Fig. 3B (White-box ROI1 w_B);
  - Full 4-s time series extracted directly from Fleishman, Kaltman & Yu (2026,
    ApJ 999, 179; arXiv:2602.05024) Fig. 6 (ROI3 median and Pixel [20,15]);
  - Full N=172 catalog (Aschwanden et al. 2014, Paper I Table 3), N=14 matched
    density catalog (Aschwanden et al. 2015, Paper II Tables 1-2), and N=11
    X-class COR/PHOT comparison (Paper I Table 4).

Addresses all three reviewer requests on Issue #15153:
  1. Removes duplicate/unmeasured SOL2022-10-02 ROI2 ALT from the pooled sample.
  2. Reconciles depletion-correction inconsistencies via algebraic self-consistency
     audits, full-curve decay-law fits, and a decay-law-independent trajectory-
     integrated estimator <k>_Q0, and replaces the circular alpha=0.998 scaling
     test with genuinely non-circular within-flare (overlapping + non-overlapping)
     and across-flare tests.
  3. Withdraws the circular 172-flare cadence-saturation confirmation, verifies
     the algebraic tautology and shuffle correlation (r ~ 0.78) plus violation
     of the closed-reservoir ceiling (median E_diss/E_f = 1.70 > 1), and runs a
     non-circular multiple regression in original observables (E_f, L, T).
"""
import time
import numpy as np
from scipy import integrate, optimize, stats

t_start = time.perf_counter()

# =============================================================================
# PHYSICAL CONSTANTS (Gaussian CGS)
# =============================================================================
M_P = 1.67262192369e-24  # proton mass [g]
K_B = 1.380649e-16       # Boltzmann constant [erg/K]
MU_COR = 1.2             # coronal mean mass per electron (Kaltman et al. 2026 Sec. 4)


def v_alfven(B_G, n_cm3, mu=MU_COR):
    """Reconnecting Alfven speed v_Ar = B_r / sqrt(4*pi*rho_up) [cm/s]."""
    return B_G / np.sqrt(4.0 * np.pi * mu * M_P * n_cm3)


def Q0_scale(B_r_G, n_cm3, L_cm, mu=MU_COR):
    """Scaling reference Q_0 = (B_r^2 / 4*pi) * (v_Ar / L) [erg cm^-3 s^-1]."""
    return (B_r_G**2 / (4.0 * np.pi)) * (v_alfven(B_r_G, n_cm3, mu=mu) / L_cm)


def phi_dep(f_r):
    """Hyperbolic (constant-k ODE) depletion factor Phi_dep(f_r) = 0.5*sqrt(1-f_r)*(1+sqrt(1-f_r))."""
    s = np.sqrt(np.clip(1.0 - f_r, 1e-12, 1.0))
    return 0.5 * s * (1.0 + s)


def psi_exp(u):
    """Exponential decay trajectory factor Psi_exp(u) = (1 - u^3) / (3 * ln(1/u)), u = B_rf/B_r0."""
    u = np.clip(u, 1e-12, 1.0 - 1e-12)
    return (1.0 - u**3) / (3.0 * np.log(1.0 / u))


def psi_lin(u):
    """Linear decay trajectory factor Psi_lin(u) = (1 + u)*(1 + u^2)/4, u = B_rf/B_r0."""
    return 0.25 * (1.0 + u) * (1.0 + u**2)


def summarize(arr):
    p5, p16, p50, p84, p95 = np.percentile(arr, [5, 16, 50, 84, 95])
    return dict(p50=p50, p16=p16, p84=p84, p5=p5, p95=p95)


# =============================================================================
# MODULE 1: ALGEBRAIC IDENTITIES, CEILING & TRAJECTORY DEPLETION BOUNDS
# =============================================================================
print("=" * 78)
print("MODULE 1: POYNTING IDENTITY, FORCE-BALANCE CEILING & TRAJECTORY INTEGRALS")
print("=" * 78)

# 1A. Guide-field cancellation & compression penalty in Poynting's theorem
for bg_test, chi_test in [(0.3, 1.0), (1.0, 1.0), (2.5, 1.0), (0.3, 1.2), (1.0, 1.1)]:
    Br_t, v_in_t, A_t = 400.0, 1.2e7, 4e18
    Bg_t = bg_test * Br_t
    S_in_tot = 2.0 * A_t * v_in_t * (Br_t**2 + Bg_t**2) / (4.0 * np.pi)
    S_out_g = chi_test * 2.0 * A_t * v_in_t * (Bg_t**2) / (4.0 * np.pi)
    S_net_ana = 2.0 * A_t * v_in_t * (Br_t**2 / (4.0 * np.pi)) * (1.0 - (chi_test - 1.0) * bg_test**2)
    assert np.isclose(S_in_tot - S_out_g, S_net_ana, rtol=1e-14)
print("  [PASS] Poynting guide-field cancellation & compression penalty verified to 1e-14")

# 1B. Liu et al. (2017; 2025 SSR 221, 16; arXiv:2406.00875 Eqs. 12, 14-15) mesoscale force-balance ceiling
def R_liu(S):
    return S * ((1.0 - S**2) / (1.0 + S**2))**2 * np.sqrt(1.0 - S**2)

opt = optimize.minimize_scalar(lambda S: -R_liu(S), bounds=(0.0, 1.0), method="bounded",
                               options={"xatol": 1e-14})
S_star_exact = np.sqrt((-9.0 + np.sqrt(89.0)) / 4.0)
R_max_exact = R_liu(S_star_exact)
assert np.isclose(opt.x, S_star_exact, rtol=1e-10)
assert np.isclose(-opt.fun, R_max_exact, rtol=1e-12)

R_hall = R_liu(0.495)
k_max_eta100 = 2.0 * 1.00 * R_max_exact
k_max_eta085 = 2.0 * 0.85 * R_max_exact
k_max_eta080 = 2.0 * 0.80 * R_max_exact
k_max_eta090 = 2.0 * 0.90 * R_max_exact
k_hall_eta085 = 2.0 * 0.85 * R_hall
k_mhd_low = 2.0 * 0.85 * 0.01
k_mhd_high = 2.0 * 0.85 * 0.03

print(f"  Closed-form stationary point: S_lope* = sqrt((sqrt(89)-9)/4) = {S_star_exact:.6f}")
print(f"  Closed-form maximum reconnection rate: R_max = {R_max_exact:.6f}")
print(f"  Isotropic ceiling (G=1): k_inst <= 2*R_max = {k_max_eta100:.4f} (eta=1.00)")
print(f"  Physical ceiling (G=1, eta=0.85): k_inst <= {k_max_eta085:.4f} (range [{k_max_eta080:.4f}, {k_max_eta090:.4f}])")
print(f"  Collisionless Hall (S=0.495, eta=0.85, G=1): R_Hall = {R_hall:.4f} => k_Hall = {k_hall_eta085:.4f}")
print(f"  3D MHD plasmoid/turbulent (R=0.01..0.03, eta=0.85, G=1): k_MHD = [{k_mhd_low:.4f}, {k_mhd_high:.4f}]")

# 1C. Decay-law-independent trajectory integral Psi_emp[Br] and three analytical special cases:
#     <k>_Q0 = [(B0^2 - Bf^2)/(8*pi)] / integral(Q0(Br(t)) dt) = k_init / Psi_emp
#     Check hyperbolic (const-k ODE), exponential, and linear special cases!
B0_ode, n0_ode, L_ode, k_ode = 655.0, 1.0e10, 11.86e8, 0.025
vA0_ode = v_alfven(B0_ode, n0_ode)
tau0_ode = L_ode / (k_ode * vA0_ode)
sol_ode = integrate.solve_ivp(lambda t, y: -(y**2) / (B0_ode * tau0_ode),
                              [0.0, 5.0 * tau0_ode], [B0_ode],
                              rtol=1e-13, atol=1e-13, dense_output=True)
ts_ode = np.linspace(0.02 * tau0_ode, 5.0 * tau0_ode, 500)
B_num = sol_ode.sol(ts_ode)[0]
B_ana = B0_ode / (1.0 + ts_ode / tau0_ode)
ode_err = np.max(np.abs(B_num - B_ana) / B_ana)
f_r_grid = 1.0 - (B_ana / B0_ode)**2
Q_avg_num = (B0_ode**2 - B_ana**2) / (8.0 * np.pi * ts_ode)
phi_num = (Q_avg_num / Q0_scale(B0_ode, n0_ode, L_ode)) / k_ode
phi_err = np.max(np.abs(phi_num - phi_dep(f_r_grid)))
assert ode_err < 1e-11 and phi_err < 1e-13

# Verify numerical quadrature matches exact Psi_exp and Psi_lin!
for u_test in [0.5, 0.274, 0.201]:
    s_grid = np.linspace(0.0, 1.0, 10001)
    Br_exp_g = np.exp(-s_grid * np.log(1.0 / u_test))
    Br_lin_g = 1.0 - (1.0 - u_test) * s_grid
    assert np.isclose(np.trapezoid(Br_exp_g**3, s_grid), psi_exp(u_test), rtol=1e-7)
    assert np.isclose(np.trapezoid(Br_lin_g**3, s_grid), psi_lin(u_test), rtol=1e-7)

# Verify decay-law-independent closed-reservoir energy-conservation ceiling:
# k_init(dt) = f_r * L / (2 * vA0 * dt) <= k_sat(dt) = L / (2 * vA0 * dt) for all 0 <= f_r <= 1
for fr_val in [0.50, 0.80, 0.925, 0.960]:
    dt_test = 68.0
    k_init_c = ((fr_val * B0_ode**2) / (8.0 * np.pi * dt_test)) / Q0_scale(B0_ode, n0_ode, L_ode)
    k_sat_c = L_ode / (2.0 * vA0_ode * dt_test)
    assert np.isclose(k_init_c / k_sat_c, fr_val, rtol=1e-14)

print(f"  [PASS] Hyperbolic ODE verified (max rel err={ode_err:.2e}, Phi_dep err={phi_err:.2e})")
print("  [PASS] Analytical trajectory factors Psi_hyp, Psi_exp, Psi_lin & closed-reservoir ceiling verified:")
print(f"    {'f_r':>6s} | {'u=Brf/Br0':>9s} | {'1/Psi_hyp':>10s} | {'1/Psi_exp':>10s} | {'1/Psi_lin':>10s}")
for fr_val in [0.50, 0.75, 0.80, 0.925, 0.960, 0.990]:
    u_v = np.sqrt(1.0 - fr_val)
    print(f"    {fr_val:6.3f} | {u_v:9.4f} | {1/phi_dep(fr_val):9.2f}x | {1/psi_exp(u_v):9.2f}x | {1/psi_lin(u_v):9.2f}x")

# 1D. Verify exact four-factor observational mapping identity
B_r_id, bg_id = 350.0, 1.8
B_tot_id = B_r_id * np.sqrt(1.0 + bg_id**2)
n_up_id, n_obs_id = 1.0e10, 6.0e10
V_rel_id, L_rel_id = 1.5e27, 1.14e9
V_obs_id, L_obs_id = 9.0e27, 2.08e9
psi_id, k_true_id = 0.35, 0.025
Q_obs_id = (k_true_id * Q0_scale(B_r_id, n_up_id, L_rel_id) * psi_id * V_rel_id) / V_obs_id
k_app_direct = Q_obs_id / Q0_scale(B_tot_id, n_obs_id, L_obs_id)
k_app_formula = (k_true_id
                 * (1.0 + bg_id**2)**(-1.5)
                 * np.sqrt(n_obs_id / n_up_id)
                 * ((V_rel_id / V_obs_id) * (L_obs_id / L_rel_id))
                 * psi_id)
assert np.isclose(k_app_direct, k_app_formula, rtol=1e-14)
print("  [PASS] Four-factor observational mapping verified to 1e-14")


# =============================================================================
# MODULE 2: PUBLISHED 4-S EOVSA TIME SERIES, SELF-CONSISTENCY AUDIT & FITS
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 2: SELF-CONSISTENCY AUDIT & FULL-CURVE FITS ON EOVSA TIME SERIES")
print("=" * 78)

# 2A. Exact algebraic verification of Reviewer Request 2 inconsistencies:
# (i) SOL2022-10-02 ROI3: B0=670 G, Bs=220 G, dt=68 s
B0_r3_chk, Bf_r3_chk, Bs_r3_chk, dt_r3_chk = 670.0, 280.0, 220.0, 68.0
Br0_r3_chk = np.sqrt(B0_r3_chk**2 - Bs_r3_chk**2)
Brf_r3_chk = np.sqrt(Bf_r3_chk**2 - Bs_r3_chk**2)
tau0_10Gs = Br0_r3_chk**2 / (B0_r3_chk * 10.0)
B68_from_10Gs = np.sqrt(Bs_r3_chk**2 + (Br0_r3_chk / (1.0 + dt_r3_chk / tau0_10Gs))**2)
tau0_to_280 = dt_r3_chk / (Br0_r3_chk / Brf_r3_chk - 1.0)
dBdt0_to_280 = Br0_r3_chk**2 / (B0_r3_chk * tau0_to_280)
assert np.isclose(B68_from_10Gs, 368.85, atol=0.1)
assert np.isclose(dBdt0_to_280, 23.33, atol=0.1)

# (ii) SOL2017-09-10 ROI1: B0=710 G -> Bf=275 G with Bs=240 G
B0_17_chk, Bf_17_chk, Bs_17_chk = 710.0, 275.0, 240.0
fr_17_actual = (B0_17_chk**2 - Bf_17_chk**2) / (B0_17_chk**2 - Bs_17_chk**2)
ftot_17_actual = (B0_17_chk**2 - Bf_17_chk**2) / (B0_17_chk**2)
tau0_17_hyp = 90.0 / (np.sqrt(B0_17_chk**2 - Bs_17_chk**2) / np.sqrt(Bf_17_chk**2 - Bs_17_chk**2) - 1.0)
dBdt0_17_hyp = (B0_17_chk**2 - Bs_17_chk**2) / (B0_17_chk * tau0_17_hyp)
assert np.isclose(fr_17_actual, 0.9596, atol=1e-3)

print("  [AUDIT] Reviewer Request 2 algebraic diagnosis confirmed:")
print(f"    SOL2022-10-02 ROI3 (B0=670, Bs=220, dt=68s):")
print(f"      Hyperbolic ODE with |dB/dt|_0 = 10 G/s => tau0={tau0_10Gs:.2f}s, B(68s) = {B68_from_10Gs:.1f} G (NOT 280 G!)")
print(f"      Hyperbolic ODE reaching B(68s) = 280 G => tau0={tau0_to_280:.2f}s, |dB/dt|_0 = {dBdt0_to_280:.1f} G/s (NOT 10 G/s!)")
print(f"    SOL2017-09-10 ROI1 (B0=710 -> Bf=275, Bs=240):")
print(f"      Total energy loss = {ftot_17_actual:.3f} (85%), reconnectable f_r = {fr_17_actual:.4f} (~0.96, NOT 0.80!)")
print(f"      1/Phi_dep(0.80) = {1/phi_dep(0.80):.2f}x vs 1/Phi_dep(0.9596) = {1/phi_dep(fr_17_actual):.2f}x (implies |dB/dt|_0 = {dBdt0_17_hyp:.1f} G/s!)")

# 2B. Embedded exact 4-s trajectories extracted directly from published figures:
# (1) Fleishman et al. (2020, Science 367, 278) Fig. 3B: White-box ROI1 B_rms = sqrt(8*pi*w_B) [t in s after 15:57:00 UT]
SCI20_ROI1_BRMS = np.array([
    (4.5, 683.4), (8.5, 614.1), (12.5, 648.5), (16.5, 633.5), (20.5, 590.0), (24.5, 567.3),
    (28.5, 584.0), (32.5, 533.0), (36.5, 493.4), (40.5, 483.0), (44.5, 454.8), (48.5, 405.8),
    (52.5, 388.5), (56.5, 369.1), (60.5, 450.6), (64.5, 402.6), (68.5, 355.7), (72.5, 312.4),
    (76.5, 301.6), (80.5, 288.0), (84.5, 319.4), (88.5, 320.5), (92.5, 297.4), (96.5, 284.2),
    (100.5, 288.0), (104.5, 291.2), (108.5, 302.7), (112.5, 314.1), (116.5, 275.8), (120.5, 280.0),
    (124.5, 302.7), (128.5, 301.4), (132.5, 296.0), (136.5, 287.0), (140.5, 285.0), (144.5, 289.6),
    (148.5, 294.0), (152.5, 303.5), (156.5, 293.4), (160.5, 269.3), (164.5, 267.0), (168.5, 268.9),
    (172.5, 253.6), (176.5, 265.3), (180.5, 256.3), (184.5, 263.8), (188.5, 269.1), (192.5, 253.6),
    (196.5, 262.1), (200.5, 262.5), (204.5, 261.4), (208.5, 274.5), (212.5, 260.0), (216.5, 275.7),
    (220.5, 231.5), (224.5, 286.5), (228.5, 302.9), (232.5, 577.0),
])

# (2) Fleishman et al. (2020, Science 367, 278) Fig. 3A: Loc 1 (white square, black circles)
SCI20_LOC1_B = np.array([
    (4.5, 645.3), (8.5, 782.5), (12.5, 572.3), (16.5, 460.5), (20.5, 405.2), (24.5, 382.1),
    (28.5, 477.6), (32.5, 345.3), (36.5, 341.6), (40.5, 414.9), (44.5, 410.3), (48.5, 265.9),
    (52.5, 278.9), (56.5, 289.6), (60.5, 251.6), (64.5, 262.6), (68.5, 219.2), (72.5, 226.5),
    (76.5, 207.5), (80.5, 214.4), (84.5, 208.8), (88.5, 227.2), (92.5, 223.9), (96.5, 202.8),
    (100.5, 204.2), (104.5, 207.5), (108.5, 223.0), (112.5, 196.3), (116.5, 192.8), (120.5, 190.0),
    (124.5, 207.6), (128.5, 207.3), (132.5, 188.2), (136.5, 199.7), (140.5, 187.5), (144.5, 200.4),
    (148.5, 195.3), (152.5, 210.1), (156.5, 223.6), (160.5, 197.3), (164.5, 242.0), (168.5, 206.2),
    (172.5, 222.6), (176.5, 223.3), (180.5, 242.5), (184.5, 258.0), (188.5, 252.4), (192.5, 205.5),
    (196.5, 261.4), (200.5, 223.4), (204.5, 255.0), (208.5, 220.6), (212.5, 231.3), (216.5, 236.1),
    (220.5, 77.6), (224.5, 245.3), (228.5, 277.1), (232.5, 291.5),
])

# (3) Fleishman et al. (2020, Science 367, 278) Fig. 3A: Loc 2 (red square, excluding 2 failed-fit frames <80 G)
SCI20_LOC2_B = np.array([
    (4.5, 1044.5), (8.5, 1090.5), (12.5, 1051.1), (16.5, 1178.3), (20.5, 1136.8), (24.5, 1137.3),
    (28.5, 1217.7), (32.5, 1042.9), (36.5, 984.6), (40.5, 919.3), (44.5, 919.8), (48.5, 229.0),
    (52.5, 954.7), (56.5, 956.7), (60.5, 739.0), (64.5, 930.9), (68.5, 936.3), (72.5, 709.1),
    (76.5, 718.8), (80.5, 765.9), (84.5, 848.1), (88.5, 1221.4), (92.5, 720.5), (96.5, 703.6),
    (100.5, 718.0), (104.5, 652.8), (108.5, 601.1), (112.5, 548.4), (116.5, 576.0), (120.5, 536.5),
    (124.5, 537.9), (128.5, 501.5), (132.5, 430.5), (136.5, 402.3), (140.5, 415.7), (144.5, 395.0),
    (148.5, 373.3), (152.5, 331.4), (156.5, 303.3), (160.5, 314.3), (164.5, 291.2), (168.5, 262.5),
    (172.5, 261.9), (180.5, 244.7), (184.5, 216.7), (188.5, 229.2), (192.5, 228.8), (196.5, 213.5),
    (200.5, 191.6), (204.5, 187.7), (212.5, 197.1), (216.5, 195.0), (220.5, 159.8), (224.5, 196.4),
])

# (4) Fleishman, Kaltman & Yu (2026, ApJ 999, 179; arXiv:2602.05024) Fig. 6 right: ROI3 median [t in s after 20:20:16 UT]
FKY26_ROI3_MED_B = np.array([
    (4.0, 487.5), (8.0, 509.5), (12.0, 571.0), (16.0, 672.1), (20.0, 667.7), (24.0, 650.1),
    (28.0, 650.1), (32.0, 637.0), (36.0, 637.0), (40.0, 593.0), (44.0, 575.4), (48.0, 500.7),
    (52.0, 527.1), (56.0, 491.9), (60.0, 505.1), (64.0, 417.2), (68.0, 333.8), (72.0, 338.1),
    (76.0, 342.5), (80.0, 276.6), (84.0, 285.4), (88.0, 267.8), (92.0, 263.4), (96.0, 254.7),
    (100.0, 241.5), (104.0, 237.1), (108.0, 298.6), (112.0, 245.9), (116.0, 241.5), (120.0, 223.9),
    (124.0, 245.9), (128.0, 219.5), (132.0, 219.5), (136.0, 219.5), (140.0, 250.3), (144.0, 272.2),
    (148.0, 219.5), (152.0, 232.7), (156.0, 250.3), (160.0, 237.1), (164.0, 289.8), (168.0, 206.3),
    (172.0, 215.1), (176.0, 197.5), (180.0, 197.5), (184.0, 210.7), (188.0, 215.1), (192.0, 197.5),
    (196.0, 197.5), (200.0, 206.3), (204.0, 250.3), (208.0, 250.3), (212.0, 223.9), (216.0, 201.9),
    (220.0, 206.3), (224.0, 237.1), (228.0, 237.1), (232.0, 250.3), (236.0, 281.0),
])

# (5) Fleishman, Kaltman & Yu (2026) Fig. 6 middle: Pixel [20,15] inside ROI3 [t in s after 20:20:16 UT]
FKY26_PIX2015_B = np.array([
    (0.0, 981.9), (4.0, 984.1), (8.0, 883.0), (12.0, 856.7), (16.0, 845.7), (20.0, 786.4),
    (24.0, 782.0), (28.0, 749.0), (32.0, 676.5), (36.0, 643.5), (40.0, 584.2), (44.0, 527.1),
    (48.0, 535.9), (52.0, 502.9), (56.0, 338.1), (60.0, 325.0), (64.0, 289.8), (68.0, 281.0),
    (72.0, 272.2), (76.0, 263.4), (80.0, 254.7), (84.0, 254.7), (88.0, 245.9), (92.0, 228.3),
    (96.0, 232.7), (100.0, 228.3), (104.0, 250.3), (108.0, 223.9), (112.0, 223.9), (116.0, 204.1),
    (120.0, 201.9), (124.0, 197.5), (128.0, 195.3), (132.0, 195.3), (136.0, 195.3), (140.0, 195.3),
    (144.0, 195.3), (148.0, 193.1), (152.0, 182.2), (156.0, 193.1), (160.0, 188.7), (164.0, 188.7),
    (168.0, 184.4), (172.0, 193.1), (176.0, 188.7), (180.0, 190.9), (184.0, 190.9), (188.0, 188.7),
    (192.0, 193.1), (196.0, 190.9), (200.0, 188.7), (204.0, 188.7), (208.0, 188.7), (212.0, 186.6),
])


def fit_decay_models(name, data, t_start_fit, t_end_fit, t_end_decay, t_plat_start, n_up, L_cm):
    """Fit hyperbolic (const-k ODE), exponential, piecewise linear, and logistic/sigmoid
    models to the full decay+plateau record, and compare against decay-law-independent <k>_Q0."""
    m_fit = (data[:, 0] >= t_start_fit) & (data[:, 0] <= t_end_fit)
    tf = data[m_fit, 0] - data[m_fit, 0][0]
    Bf = data[m_fit, 1]
    plat_vals = data[(data[:, 0] >= t_plat_start) & (data[:, 0] <= t_end_fit), 1]
    B_plat = float(np.median(plat_vals))

    def mod_hyp(t, Bs, Br0, tau):
        return np.sqrt(Bs**2 + (Br0 / (1.0 + t / tau))**2)

    def mod_exp(t, Bs, Br0, tau):
        return np.sqrt(Bs**2 + Br0**2 * np.exp(-2.0 * t / tau))

    def mod_lin(t, Bs, B0_p, rate):
        return np.maximum(Bs, B0_p - rate * t)

    def mod_sig(t, Bs, dB, t_mid, w):
        return Bs + dB / (1.0 + np.exp((t - t_mid) / w))

    p_hyp, _ = optimize.curve_fit(mod_hyp, tf, Bf, p0=[B_plat, max(Bf[0] - B_plat, 200.0), 40.0],
                                  bounds=([50.0, 100.0, 5.0], [450.0, 1500.0, 500.0]))
    p_exp, _ = optimize.curve_fit(mod_exp, tf, Bf, p0=[B_plat, max(Bf[0] - B_plat, 200.0), 40.0],
                                  bounds=([50.0, 100.0, 5.0], [450.0, 1500.0, 500.0]))
    p_lin, _ = optimize.curve_fit(mod_lin, tf, Bf, p0=[B_plat, Bf[0], 6.0],
                                  bounds=([50.0, 300.0, 0.5], [450.0, 1500.0, 50.0]))
    p_sig, _ = optimize.curve_fit(mod_sig, tf, Bf, p0=[B_plat, max(Bf[0] - B_plat, 200.0), 30.0, 15.0],
                                  bounds=([50.0, 100.0, -50.0, 2.0], [450.0, 1500.0, 200.0, 200.0]), maxfev=15000)

    rmse_h = float(np.sqrt(np.mean((Bf - mod_hyp(tf, *p_hyp))**2)))
    rmse_e = float(np.sqrt(np.mean((Bf - mod_exp(tf, *p_exp))**2)))
    rmse_l = float(np.sqrt(np.mean((Bf - mod_lin(tf, *p_lin))**2)))
    rmse_s = float(np.sqrt(np.mean((Bf - mod_sig(tf, *p_sig))**2)))
    k_ode_fit = L_cm / (p_hyp[2] * v_alfven(p_hyp[1], n_up))

    # Decay-law-independent trajectory-integrated <k>_Q0 over [t_start_fit, t_end_decay]
    m_dec = (data[:, 0] >= t_start_fit) & (data[:, 0] <= t_end_decay)
    td = data[m_dec, 0] - data[m_dec, 0][0]
    Bd = data[m_dec, 1]
    dt_d = td[-1]
    Q_avg = (Bd[0]**2 - Bd[-1]**2) / (8.0 * np.pi * dt_d)
    Br_d = np.sqrt(np.maximum(Bd**2 - B_plat**2, 0.0))
    Q0_init = Q0_scale(Br_d[0], n_up, L_cm)
    Q0_traj = np.trapezoid(Q0_scale(Br_d, n_up, L_cm), td) / dt_d
    psi_val = Q0_traj / Q0_init
    k_init = Q_avg / Q0_init
    k_traj = Q_avg / Q0_traj

    # Sensitivity of <k>_Q0 across Bs in [B_plat - 25, min(B_plat + 20, Bd[-1] - 5)]
    ks_sens = []
    for bs_t in [B_plat - 25.0, B_plat, min(B_plat + 15.0, Bd[-1] - 5.0)]:
        br_t = np.sqrt(np.maximum(Bd**2 - bs_t**2, 0.0))
        q0_t = np.trapezoid(Q0_scale(br_t, n_up, L_cm), td) / dt_d
        ks_sens.append(Q_avg / q0_t)

    mse_ratio_hl = (rmse_h / rmse_l)**2
    print(f"\n  {name} (decay dt={dt_d:.0f}s: {Bd[0]:.1f}->{Bd[-1]:.1f} G, Q_avg={Q_avg:.1f} erg/cm3/s, plat={B_plat:.1f} G):")
    print(f"    Full-curve RMSE [G] (N={len(tf)}): Hyperbolic={rmse_h:.1f}, Exp={rmse_e:.1f}, Linear={rmse_l:.1f} (3-param MSE ratio H/L={mse_ratio_hl:.2f}x), Sigmoid={rmse_s:.1f}")
    print(f"    Hyperbolic ODE fit: Bs={p_hyp[0]:.1f} G, tau0={p_hyp[2]:.1f} s => k_ODE={k_ode_fit:.4f}")
    print(f"    Decay-law-independent: k_init={k_init:.4f}, Psi_emp={psi_val:.3f} (1/Psi={1/psi_val:.2f}x) => <k>_Q0={k_traj:.4f} (Bs-range: {min(ks_sens):.4f}..{max(ks_sens):.4f})")
    return dict(Q_avg=Q_avg, Q0_init=Q0_init, Q0_traj=Q0_traj, k_init=k_init, k_traj=k_traj,
                k_ode=k_ode_fit, psi=psi_val, B_plat=B_plat,
                rmse_h=rmse_h, rmse_e=rmse_e, rmse_l=rmse_l, rmse_s=rmse_s)


# Fit clean records (for Science 2020 exclude the documented 16:00:40 glitch at t=220.5s and right-edge jump at 232.5s)
fit_roi1 = fit_decay_models("SOL2017-09-10 White-box ROI1 (Fig 3B)", SCI20_ROI1_BRMS, 4.5, 216.5, 80.5, 84.5, 1.0e10, 11.86e8)
fit_loc1 = fit_decay_models("SOL2017-09-10 Loc 1 (Fig 3A black)",   SCI20_LOC1_B,    4.5, 216.5, 68.5, 80.5, 1.0e10, 11.86e8)
# Loc 2: decay 44.5..180.5s (excluding single glitch frame at 48.5s B=229 G for smooth fit)
loc2_no_glitch = SCI20_LOC2_B[(SCI20_LOC2_B[:, 0] != 48.5) & (SCI20_LOC2_B[:, 0] != 88.5)]
fit_loc2 = fit_decay_models("SOL2017-09-10 Loc 2 (Fig 3A red)",     loc2_no_glitch, 44.5, 224.5, 180.5, 184.5, 1.0e10, 20.00e8)
fit_r3f  = fit_decay_models("SOL2022-10-02 ROI3 full (Fig 6R)",     FKY26_ROI3_MED_B, 16.0, 236.0, 84.0, 108.0, 1.5e10, 9.70e8)
fit_r3r  = fit_decay_models("SOL2022-10-02 ROI3 rapid (Fig 6R)",    FKY26_ROI3_MED_B, 36.0, 236.0, 80.0, 108.0, 1.5e10, 9.70e8)
fit_p22  = fit_decay_models("SOL2022-10-02 Pix [20,15] (Fig 6M)",   FKY26_PIX2015_B,   8.0, 212.0, 60.0, 116.0, 1.5e10, 9.70e8)

# Assert that constant-k hyperbolic ODE is NOT the best fit on ROI1, ROI3, Pix[20,15], or Loc 2!
assert fit_r3f["rmse_s"] < fit_r3f["rmse_l"] < fit_r3f["rmse_e"] < fit_r3f["rmse_h"]
assert fit_p22["rmse_s"] < fit_p22["rmse_l"] < fit_p22["rmse_e"] < fit_p22["rmse_h"]
assert fit_roi1["rmse_s"] < fit_roi1["rmse_h"]
assert np.isclose(fit_roi1["Q_avg"], 201.1, atol=1.0)


# =============================================================================
# MODULE 3: MONTE CARLO BOUNDS (N_MC = 100,000; ROI2 ALT DUPLICATE REMOVED!)
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 3: MONTE CARLO BOUNDS ON INDEPENDENT SITES (NO ROI2 ALT DUPLICATE)")
print("=" * 78)

N_MC = 100_000

def lognorm_mc(rng, med, fac, n=N_MC):
    return med * np.exp(rng.normal(0.0, np.log(fac), size=n))

def truncnorm_mc(rng, mean, sd, lo, hi, n=N_MC):
    return np.clip(rng.normal(mean, sd, size=n), lo, hi)

# 3A. Cross-check reviewer's Request 1 diagnostic on previous submission (dropping ROI2 ALT only):
rng_chk = np.random.default_rng(202607887)
mu_o = truncnorm_mc(rng_chk, 1.2, 0.08, 1.0, 1.4)
eta_o = truncnorm_mc(rng_chk, 0.85, 0.04, 0.75, 0.95)
B0_o17 = truncnorm_mc(rng_chk, 710.0, 40.0, 580.0, 840.0)
Bs_o17 = truncnorm_mc(rng_chk, 240.0, 35.0, 130.0, 340.0)
k_o17 = (lognorm_mc(rng_chk, 200.0, 1.25) / Q0_scale(np.sqrt(np.maximum(B0_o17**2 - Bs_o17**2, 200.0**2)),
         lognorm_mc(rng_chk, 1.0e10, 1.5), truncnorm_mc(rng_chk, 11.86e8, 1.5e8, 8.0e8, 16.0e8), mu_o)) / phi_dep(truncnorm_mc(rng_chk, 0.80, 0.05, 0.65, 0.92))
Br_och = truncnorm_mc(rng_chk, 400.0, 40.0, 280.0, 520.0) * np.sqrt(1.0 - truncnorm_mc(rng_chk, 0.30, 0.08, 0.05, 0.55)**2)
k_och = 2.0 * eta_o * (truncnorm_mc(rng_chk, 120e5, 25e5, 60e5, 200e5) / v_alfven(Br_och, lognorm_mc(rng_chk, 1.0e10, 1.5), mu_o))
B0_o22 = truncnorm_mc(rng_chk, 670.0, 45.0, 540.0, 800.0)
Bf_o22 = truncnorm_mc(rng_chk, 280.0, 30.0, 210.0, 360.0)
Bs_o22 = np.minimum(truncnorm_mc(rng_chk, 220.0, 25.0, 150.0, 285.0), Bf_o22 - 15.0)
Q_o22 = (B0_o22**2 - Bf_o22**2) / (8.0 * np.pi * truncnorm_mc(rng_chk, 68.0, 8.0, 45.0, 95.0))
Br0_o22 = np.sqrt(B0_o22**2 - Bs_o22**2)
fr_o22 = np.clip(1.0 - np.maximum(Bf_o22**2 - Bs_o22**2, 20.0**2) / Br0_o22**2, 0.50, 0.96)
n_o22 = lognorm_mc(rng_chk, 1.5e10, 1.5)
k_o22_r3 = (Q_o22 / Q0_scale(Br0_o22, n_o22, truncnorm_mc(rng_chk, 9.7e8, 1.3e8, 6.5e8, 13.5e8), mu_o)) / phi_dep(fr_o22)
k_o22_r2 = (Q_o22 / Q0_scale(Br0_o22, n_o22, truncnorm_mc(rng_chk, 12.2e8, 1.6e8, 8.5e8, 16.5e8), mu_o)) / phi_dep(fr_o22)
old_p4_med = np.median(np.concatenate([k_o17, k_och, k_o22_r3, k_o22_r2]))
old_p3_med = np.median(np.concatenate([k_o17, k_och, k_o22_r3]))
print(f"  [AUDIT] Previous pooled median: 4-site (with dup ROI2 ALT) = {old_p4_med:.4f} -> 3-site (without ROI2 ALT) = {old_p3_med:.4f}")
assert 0.028 < old_p4_med < 0.031 and 0.024 < old_p3_med < 0.026

# 3B. Revised self-consistent Monte Carlo using extracted published trajectories & decay-law-independent <k>_Q0
rng = np.random.default_rng(202607887)
mu_mc = truncnorm_mc(rng, 1.2, 0.08, 1.0, 1.4)
eta_mc = truncnorm_mc(rng, 0.85, 0.04, 0.75, 0.95)


def mc_trajectory(data, t1, t2, sB_rel, Bs_mean, Bs_sd, Bs_lo, Bs_hi,
                  n_med, n_fac, L_mean, L_sd, L_lo, L_hi, dt_rel=0.12):
    """Error-propagated raw k_init and decay-law-independent trajectory-integrated <k>_Q0.
    Systematic multiplicative B-scale factor sB co-scales both B(t) and the empirical EOVSA
    plateau level Bs (while Bs_sd independently captures plateau-level uncertainty)."""
    m = (data[:, 0] >= t1) & (data[:, 0] <= t2)
    t_arr = data[m, 0] - data[m, 0][0]
    B_arr = data[m, 1]
    dt_0 = t_arr[-1]

    sB = truncnorm_mc(rng, 1.0, sB_rel, 0.75, 1.25)
    sdt = truncnorm_mc(rng, 1.0, dt_rel, 0.65, 1.40)
    Bs = truncnorm_mc(rng, Bs_mean, Bs_sd, Bs_lo, Bs_hi)
    n_up = lognorm_mc(rng, n_med, n_fac)
    L_cm = truncnorm_mc(rng, L_mean, L_sd, L_lo, L_hi)

    B_sc = sB[:, None] * B_arr[None, :]
    Bs_eff = sB * np.minimum(Bs, 0.85 * B_arr[0])
    Br_sc = np.sqrt(np.maximum(B_sc**2 - Bs_eff[:, None]**2, 0.0))

    dt_steps = np.diff(t_arr)
    w_trap = np.zeros(len(t_arr))
    w_trap[:-1] += 0.5 * dt_steps
    w_trap[1:] += 0.5 * dt_steps
    w_trap /= dt_0

    Br3_avg = (Br_sc**3) @ w_trap
    Br0 = Br_sc[:, 0]
    Q_avg = np.maximum(B_sc[:, 0]**2 - B_sc[:, -1]**2, 0.0) / (8.0 * np.pi * dt_0 * sdt)
    pref = (4.0 * np.pi)**(-1.5) / (np.sqrt(mu_mc * M_P * n_up) * L_cm)

    k_init = Q_avg / (pref * Br0**3)
    k_traj = Q_avg / (pref * Br3_avg)
    psi_arr = Br3_avg / (Br0**3)
    return k_init, k_traj, psi_arr, Q_avg


# --- SOL2017-09-10 X8.2 (Fleishman+2020 Science Fig. 3 + 2022 Nature + Chen+2020 NatAst) ---
# White-box ROI1 (Fig. 3B, t=4.5..80.5s, B_rms: 683.4 -> 288.0 G, clean plateau [84.5..216.5s] median 282.1 G, 16-84% 262-302 G;
# adopt Bs = 265 +/- 25 G [200, 310] bracketing Anfinogentov 200 G & empirical plateau 282 G)
k17_r1_init, k17_r1_traj, psi17_r1, Q17_r1 = mc_trajectory(
    SCI20_ROI1_BRMS, 4.5, 80.5, 0.07, 265.0, 25.0, 200.0, 310.0,
    1.0e10, 1.5, 11.86e8, 1.5e8, 8.0e8, 16.0e8, dt_rel=0.12)
k17_nom_init, k17_nom_traj, _, _ = mc_trajectory(
    SCI20_ROI1_BRMS, 4.5, 80.5, 0.07, 265.0, 25.0, 200.0, 310.0,
    1.0e10, 1.5, 20.0e8, 3.0e8, 12.0e8, 28.0e8, dt_rel=0.12)
k17_l1_init, k17_l1_traj, _, _ = mc_trajectory(
    SCI20_LOC1_B, 4.5, 68.5, 0.07, 214.0, 25.0, 150.0, 270.0,
    1.0e10, 1.5, 11.86e8, 1.5e8, 8.0e8, 16.0e8, dt_rel=0.12)
k17_l2_init, k17_l2_traj, _, _ = mc_trajectory(
    loc2_no_glitch, 44.5, 180.5, 0.07, 200.0, 30.0, 120.0, 270.0,
    1.0e10, 1.5, 20.0e8, 3.0e8, 12.0e8, 28.0e8, dt_rel=0.12)

# Chen et al. (2020) RCS X-point direct inflow (independent method, G=1)
B_chen = truncnorm_mc(rng, 400.0, 40.0, 280.0, 520.0)
bz_chen = truncnorm_mc(rng, 0.30, 0.08, 0.05, 0.55)
Br_chen = B_chen * np.sqrt(1.0 - bz_chen**2)
vin_chen = truncnorm_mc(rng, 120e5, 25e5, 60e5, 200e5)
n_chen = lognorm_mc(rng, 1.0e10, 1.5)
R_chen = vin_chen / v_alfven(Br_chen, n_chen, mu_mc)
k_chen_G1 = 2.0 * eta_mc * R_chen
P_chen = eta_mc * 8.0e18 * (Br_chen**2 / (4.0 * np.pi)) * vin_chen

# --- SOL2022-10-02 X1.1 (Fleishman, Kaltman & Yu 2026 ApJ 999, 179; ROI3 ONLY — ROI2 ALT excluded!) ---
# ROI3 full peak-to-knee decay [16, 84] s (20:20:32 -> 20:21:40 UT, 68 s, 672.1 -> 285.4 G; empirical plateau 224 +/- 27 G)
k22_r3f_init, k22_r3f_traj, psi22_r3f, Q22_r3f = mc_trajectory(
    FKY26_ROI3_MED_B, 16.0, 84.0, 0.07, 224.0, 25.0, 160.0, 285.0,
    1.5e10, 1.5, 9.7e8, 1.3e8, 6.5e8, 13.5e8, dt_rel=0.12)
# ROI3 rapid impulsive phase [36, 80] s (20:20:52 -> 20:21:36 UT, 44 s, 637.0 -> 276.6 G)
k22_r3r_init, k22_r3r_traj, psi22_r3r, Q22_r3r = mc_trajectory(
    FKY26_ROI3_MED_B, 36.0, 80.0, 0.07, 224.0, 25.0, 160.0, 285.0,
    1.5e10, 1.5, 9.7e8, 1.3e8, 6.5e8, 13.5e8, dt_rel=0.12)
# Pixel [20,15] inside ROI3 [8, 60] s (20:20:24 -> 20:21:16 UT, 52 s, 883.0 -> 325.0 G; empirical plateau 191 +/- 5 G)
k22_pix_init, k22_pix_traj, psi22_pix, Q22_pix = mc_trajectory(
    FKY26_PIX2015_B, 8.0, 60.0, 0.06, 191.0, 20.0, 140.0, 250.0,
    1.5e10, 1.5, 9.7e8, 1.3e8, 6.5e8, 13.5e8, dt_rel=0.12)

# --- SOL2021-05-07 M3.9 (Kaltman et al. 2026 A&A 707, A158) ---
# (a) 30-s localized pixel linear drop 700 -> 470 G (~ -7 G/s); unknown plateau Bs ~ U[150, 420] G
t_m39 = np.linspace(0.0, 30.0, 16)
B_m39 = np.linspace(700.0, 470.0, 16)
sB_21 = truncnorm_mc(rng, 1.0, 0.06, 0.80, 1.20)
sdt_21 = truncnorm_mc(rng, 1.0, 0.15, 0.60, 1.50)
Bs_21 = rng.uniform(150.0, 420.0, size=N_MC)
L_21 = truncnorm_mc(rng, 15.5e8, 2.0e8, 11.0e8, 20.0e8)
n_21_loc = lognorm_mc(rng, 5.0e10, 1.3)
n_21_up = lognorm_mc(rng, 1.0e10, 1.5)
B_21_sc = sB_21[:, None] * B_m39[None, :]
Br_21_sc = np.sqrt(np.maximum(B_21_sc**2 - np.minimum(Bs_21, 0.90 * B_21_sc[:, -1])[:, None]**2, 0.0))
w_m39 = np.ones(len(t_m39)); w_m39[0] = 0.5; w_m39[-1] = 0.5; w_m39 /= np.sum(w_m39)
Br3_21_avg = (Br_21_sc**3) @ w_m39
Q_21_pix = (B_21_sc[:, 0]**2 - B_21_sc[:, -1]**2) / (8.0 * np.pi * 30.0 * sdt_21)
pref_21_up = (4.0 * np.pi)**(-1.5) / (np.sqrt(mu_mc * M_P * n_21_up) * L_21)
pref_21_loc = (4.0 * np.pi)**(-1.5) / (np.sqrt(mu_mc * M_P * n_21_loc) * L_21)
k21_pix_loc_init = Q_21_pix / (pref_21_loc * Br_21_sc[:, 0]**3)
k21_pix_up_init = Q_21_pix / (pref_21_up * Br_21_sc[:, 0]**3)
k21_pix_up_traj = Q_21_pix / (pref_21_up * Br3_21_avg)

# (b) Full 3D SXR ROI (no net B decay)
V_21_full = truncnorm_mc(rng, 5.0e27, 1.0e27, 2.0e27, 7.0e27)
L_21_full = V_21_full**(1.0 / 3.0)
W_21_tot = rng.uniform(0.75e30, 1.75e30, size=N_MC)
dt_21_full = rng.uniform(150.0, 300.0, size=N_MC)
Q_21_full = W_21_tot / (V_21_full * dt_21_full)
B_21_med = truncnorm_mc(rng, 750.0, 60.0, 580.0, 920.0)
k21_full_up = Q_21_full / Q0_scale(B_21_med, n_21_up, L_21_full, mu_mc)
k21_full_loc = Q_21_full / Q0_scale(B_21_med, n_21_loc, L_21_full, mu_mc)

# --- SOL2017-09-07 C4.5 Confined Cold Flare (Fleishman+2025 ApJ 988, 260) ---
B_c45 = truncnorm_mc(rng, 550.0, 40.0, 430.0, 670.0)
V_c45 = truncnorm_mc(rng, 6.0e26, 1.2e26, 3.0e26, 9.0e26)
L_c45 = V_c45**(1.0 / 3.0)
n_c45_up = lognorm_mc(rng, 1.5e10, 1.5)
W_c45_ener = rng.uniform(2.4e28, 5.3e28, size=N_MC)
Q_c45_8s = W_c45_ener / (V_c45 * rng.uniform(8.0, 20.0, size=N_MC))
Q_c45_60s = W_c45_ener / (V_c45 * 60.0)
Q_c45_UL_8s = 2.5e29 / (V_c45 * 8.0)
Q_c45_UL_60s = 2.5e29 / (V_c45 * 60.0)
k_c45_spike = Q_c45_8s / Q0_scale(B_c45, n_c45_up, L_c45, mu_mc)
k_c45_burst = Q_c45_60s / Q0_scale(B_c45, n_c45_up, L_c45, mu_mc)
k_c45_UL_spike = Q_c45_UL_8s / Q0_scale(B_c45, n_c45_up, L_c45, mu_mc)
k_c45_UL_burst = Q_c45_UL_60s / Q0_scale(B_c45, n_c45_up, L_c45, mu_mc)

mc_rows = [
    ("SOL2017-09-10 X8.2 ROI1 (raw k_init)",          k17_r1_init),
    ("SOL2017-09-10 X8.2 ROI1 (<k>_Q0 traj)",        k17_r1_traj),
    ("SOL2017-09-10 X8.2 Nom20 (<k>_Q0 traj)",       k17_nom_traj),
    ("SOL2017-09-10 X8.2 Loc 1 (<k>_Q0 traj)",       k17_l1_traj),
    ("SOL2017-09-10 X8.2 Loc 2 (<k>_Q0 traj)",       k17_l2_traj),
    ("SOL2017-09-10 X8.2 RCS X-pt (Chen+20, G=1)",   k_chen_G1),
    ("SOL2022-10-02 X1.1 ROI3 full 68s (raw init)",  k22_r3f_init),
    ("SOL2022-10-02 X1.1 ROI3 full 68s (<k>_Q0)",    k22_r3f_traj),
    ("SOL2022-10-02 X1.1 ROI3 rapid 44s (raw init)", k22_r3r_init),
    ("SOL2022-10-02 X1.1 ROI3 rapid 44s (<k>_Q0)",   k22_r3r_traj),
    ("SOL2022-10-02 X1.1 Pix [20,15] (<k>_Q0)",      k22_pix_traj),
    ("SOL2021-05-07 M3.9 Pix 30s (n_loc, raw init)", k21_pix_loc_init),
    ("SOL2021-05-07 M3.9 Pix 30s (n_up, raw init)",  k21_pix_up_init),
    ("SOL2021-05-07 M3.9 Pix 30s (n_up, <k>_Q0)",    k21_pix_up_traj),
    ("SOL2021-05-07 M3.9 Full SXR (B_tot, n_up)",    k21_full_up),
    ("SOL2021-05-07 M3.9 Full SXR (B_tot, n_loc)",   k21_full_loc),
    ("SOL2017-09-07 C4.5 Confined (B_tot, 8-20s)",   k_c45_spike),
    ("SOL2017-09-07 C4.5 Confined (B_tot, 60s)",     k_c45_burst),
    ("SOL2017-09-07 C4.5 Confined (1s UL, 8s)",      k_c45_UL_spike),
    ("SOL2017-09-07 C4.5 Confined (1s UL, 60s)",     k_c45_UL_burst),
]

print(f"\n  {'Diagnostic':46s} | {'Median':>9s} | {'68% CI':>19s} | {'90% CI':>19s}")
print("  " + "-" * 102)
mc_stats = {}
for name, arr in mc_rows:
    st = summarize(arr)
    mc_stats[name] = st
    fmt = ".5f" if st["p50"] < 0.002 else ".4f"
    print(f"  {name:46s} | {st['p50']:9{fmt}} | [{st['p16']:8{fmt}}, {st['p84']:8{fmt}}] | [{st['p5']:8{fmt}}, {st['p95']:8{fmt}}]")

# Pooled equal-weight posterior mixtures across independent sites (ROI2 ALT REMOVED!)
pool3_full = np.concatenate([k17_r1_traj, k_chen_G1, k22_r3f_traj])
pool3_rapid = np.concatenate([k17_r1_traj, k_chen_G1, k22_r3r_traj])
pool3_nom20_full = np.concatenate([k17_nom_traj, k_chen_G1, k22_r3f_traj])
pool3_nom20_rapid = np.concatenate([k17_nom_traj, k_chen_G1, k22_r3r_traj])
pool4_full = np.concatenate([k17_r1_traj, k_chen_G1, k22_r3f_traj, k21_pix_up_traj])
pool4_rapid = np.concatenate([k17_r1_traj, k_chen_G1, k22_r3r_traj, k21_pix_up_traj])
pool3_raw_decay = np.concatenate([k17_r1_init, k22_r3f_init, k21_pix_up_init])
# Event-level equal-weight mixtures (50% SOL2017-09-10 [25% ROI1 + 25% RCS], 50% SOL2022-10-02 [ROI3])
k17_event_mix = np.concatenate([k17_r1_traj[:N_MC // 2], k_chen_G1[:N_MC // 2]])
pool2ev_full = np.concatenate([k17_event_mix, k22_r3f_traj])
pool2ev_rapid = np.concatenate([k17_event_mix, k22_r3r_traj])
pool3ev_full = np.concatenate([k17_event_mix, k22_r3f_traj, k21_pix_up_traj])
pool3ev_rapid = np.concatenate([k17_event_mix, k22_r3r_traj, k21_pix_up_traj])
# Common-mean geometric-mean posterior across the 3 X-class sites
gmean3_full = (k17_r1_traj * k_chen_G1 * k22_r3f_traj)**(1.0 / 3.0)
gmean3_rapid = (k17_r1_traj * k_chen_G1 * k22_r3r_traj)**(1.0 / 3.0)

print("\n  POOLED INDEPENDENT ACTIVE-CORE POSTERIORS (EQUAL-WEIGHT MIXTURES; ROI2 ALT EXCLUDED):")
for lbl, arr in [
    ("Primary 3 X-class sites (ROI1, RCS, ROI3 full 68s)",     pool3_full),
    ("Sensitivity 3 X-class   (ROI1, RCS, ROI3 rapid 44s)",    pool3_rapid),
    ("Sensitivity 3 X-class   (Nom20, RCS, ROI3 full 68s)",    pool3_nom20_full),
    ("Sensitivity 3 X-class   (Nom20, RCS, ROI3 rapid 44s)",   pool3_nom20_rapid),
    ("2 X-flares equal-event  (50% 2017, 50% 2022 full 68s)",  pool2ev_full),
    ("2 X-flares equal-event  (50% 2017, 50% 2022 rapid 44s)", pool2ev_rapid),
    ("4 active sites 3-flare  (+M3.9 Pix, ROI3 full 68s)",     pool4_full),
    ("4 active sites 3-flare  (+M3.9 Pix, ROI3 rapid 44s)",    pool4_rapid),
    ("3 active flares eq-ev   (1/3 each, ROI3 full 68s)",      pool3ev_full),
    ("3 active flares eq-ev   (1/3 each, ROI3 rapid 44s)",     pool3ev_rapid),
    ("Geom-mean 3 X-sites     (common-mean, ROI3 full 68s)",   gmean3_full),
    ("Geom-mean 3 X-sites     (common-mean, ROI3 rapid 44s)",  gmean3_rapid),
    ("Raw uncorrected 3 flares (ROI1, ROI3 full, M3.9 k_init)", pool3_raw_decay),
]:
    st = summarize(arr)
    p10 = np.mean(arr >= 0.10) * 100.0
    p_band = np.mean((arr >= 0.01) & (arr <= 0.06)) * 100.0
    print(f"    {lbl:56s}: med={st['p50']:.4f}, 68%=[{st['p16']:.4f},{st['p84']:.4f}], 90%=[{st['p5']:.4f},{st['p95']:.4f}], P(>=0.10)={p10:.2f}%, P([0.01,0.06])={p_band:.1f}%")

st_p3f = summarize(pool3_full)
st_p3r = summarize(pool3_rapid)
assert 0.012 < st_p3f["p50"] < 0.025 and st_p3f["p95"] < 0.05
assert 0.018 < st_p3r["p50"] < 0.032 and st_p3r["p95"] < 0.06
assert np.mean(pool3_full >= 0.10) < 0.005 and np.mean(pool3_rapid >= 0.10) < 0.005
assert mc_stats["SOL2021-05-07 M3.9 Full SXR (B_tot, n_up)"]["p95"] < 1e-4
assert mc_stats["SOL2017-09-07 C4.5 Confined (1s UL, 8s)"]["p95"] < 0.005

print(f"\n  Pure-proton (mu_i=1.0 vs 1.2) uniform scaling factor: sqrt(1.0/1.2) = {np.sqrt(1.0/MU_COR):.4f} (-{(1-np.sqrt(1/MU_COR))*100:.1f}%)")
print(f"  Chen+2020 RCS X-point: R_rec = {np.median(R_chen):.4f} [{np.percentile(R_chen,16):.4f}, {np.percentile(R_chen,84):.4f}], P_conv = {np.median(P_chen):.2e} erg/s")
print("\n  Complementary direct EUV/SXR inflow benchmarks (G=1, eta_conv=0.85):")
for label, ma_lo, ma_hi in [
    ("Takasao+2012 (SOL2010-08-18 C4.5 eruptive)", 0.055, 0.20),
    ("Tsuneta 1996 (Yohkoh/SXT candle-light)",     0.070, 0.070),
    ("Yokoyama+2001 (SOHO/EIT inflow)",            0.001, 0.030),
    ("Isobe+2002 (SOHO/EIT inflow)",               0.001, 0.010),
]:
    print(f"    {label:44s}: M_A = {ma_lo:.3f}..{ma_hi:.3f} => k_inst = {1.7*ma_lo:.4f}..{1.7*ma_hi:.4f}")


# =============================================================================
# MODULE 4: NON-CIRCULAR SCALING TESTS (WITHIN-FLARE & ACROSS-FLARE) & REGIMES
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 4: NON-CIRCULAR SCALING TESTS & QUANTITATIVE REGIME BOUNDARIES")
print("=" * 78)

# 4A. Within-flare temporal scaling test: does instantaneous Q(t) = -d(B^2/8pi)/dt scale as Br(t)^3?
# Report BOTH overlapping 4-s descriptive centered differences (autocorrelated!) AND strictly non-overlapping disjoint blocks!
print("  4A. Within-flare temporal scaling test Q(t) ~ Br(t)^gamma (constant-k PC-7887 predicts gamma = 3.0):")
within_results = {}
for label, arr, t1, t2, Bs_w, n_w, L_w, step in [
    ("SOL2017-09-10 ROI1",     SCI20_ROI1_BRMS,  4.5,  84.5, 275.0, 1.0e10, 11.86e8, 2),
    ("SOL2017-09-10 Loc 1",    SCI20_LOC1_B,     4.5,  72.5, 214.0, 1.0e10, 11.86e8, 2),
    ("SOL2017-09-10 Loc 2",    loc2_no_glitch,  44.5, 184.5, 200.0, 1.0e10, 20.00e8, 3),
    ("SOL2022-10-02 ROI3",     FKY26_ROI3_MED_B, 16.0, 92.0, 224.0, 1.5e10,  9.70e8, 2),
    ("SOL2022-10-02 Pix20,15", FKY26_PIX2015_B,   8.0, 84.0, 191.0, 1.5e10,  9.70e8, 2),
]:
    m = (arr[:, 0] >= t1) & (arr[:, 0] <= t2) & (arr[:, 1] > Bs_w + 30.0)
    tw, Bw = arr[m, 0], arr[m, 1]
    Qs, Brs, ks = [], [], []
    for i in range(step, len(tw) - step):
        dq = (Bw[i - step]**2 - Bw[i + step]**2) / (8.0 * np.pi * (tw[i + step] - tw[i - step]))
        br_i = np.sqrt(max(Bw[i]**2 - Bs_w**2, 1.0))
        if dq > 0:
            Qs.append(dq); Brs.append(br_i); ks.append(dq / Q0_scale(br_i, n_w, L_w))
    Qs, Brs, ks = np.array(Qs), np.array(Brs), np.array(ks)
    reg_w = stats.linregress(np.log10(Brs), np.log10(Qs))
    # Strictly non-overlapping disjoint blocks of width 2*step frames
    width = 2 * step
    q_no, br_no = [], []
    idx = 0
    while idx + width < len(tw):
        dq_n = (Bw[idx]**2 - Bw[idx + width]**2) / (8.0 * np.pi * (tw[idx + width] - tw[idx]))
        br_m = np.sqrt(max(Bw[idx + step]**2 - Bs_w**2, 1.0))
        if dq_n > 0:
            q_no.append(dq_n); br_no.append(br_m)
        idx += width
    rn = stats.linregress(np.log10(br_no), np.log10(q_no))
    t_no = (3.0 - rn.slope) / rn.stderr
    p_no = 2.0 * stats.t.sf(abs(t_no), df=len(q_no) - 2)
    within_results[label] = (reg_w.slope, reg_w.stderr, np.median(ks), ks.min(), ks.max(), rn.slope, rn.stderr, p_no)
    print(f"    {label:24s} | overlap(N={len(Qs):2d},{width*4:2d}s,autocorr): gamma={reg_w.slope:+.2f}+/-{reg_w.stderr:.2f}, k med={np.median(ks):.4f} [{ks.min():.4f}..{ks.max():.4f}]")
    print(f"    {'':24s} | disjoint(N={len(q_no)},{width*4:2d}s,indep)  : gamma={rn.slope:+.2f}+/-{rn.stderr:.2f} (t_vs_3={t_no:+.2f}, p={p_no:.4f})")

# 4B. Across-flare non-circular scaling test: STRICTLY EXCLUDES Chen+2020 RCS & Phi_dep!
print("\n  4B. Across-flare non-circular OLS Q_avg ~ Q0^alpha (NO Phi_dep, NO Chen+2020 RCS):")
B_21_lin = np.linspace(700.0, 470.0, 100); t_21_lin = np.linspace(0.0, 30.0, 100)
Br_21_lin = np.sqrt(B_21_lin**2 - 300.0**2)
fit_m39 = dict(
    Q_avg=(700.0**2 - 470.0**2) / (8.0 * np.pi * 30.0),
    Q0_init=Q0_scale(Br_21_lin[0], 1.0e10, 15.5e8),
    Q0_traj=np.trapezoid(Q0_scale(Br_21_lin, 1.0e10, 15.5e8), t_21_lin) / 30.0,
)
print(f"    SOL2021-05-07 M3.9 30-s pixel linear decay: Q_avg = {fit_m39['Q_avg']:.1f} erg/cm^3/s")

for gname, sites in [
    ("3 independent decaying flares (ROI1, ROI3 full, M3.9)", [fit_roi1, fit_r3f, fit_m39]),
    ("3 independent decaying flares (ROI1, ROI3 rapid, M3.9)", [fit_roi1, fit_r3r, fit_m39]),
    ("4 distinct EOVSA decay zones  (ROI1, ROI3 full, Pix2015, M3.9)", [fit_roi1, fit_r3f, fit_p22, fit_m39]),
    ("6 EOVSA decay measurements    (ROI1, Loc1, Loc2, ROI3, Pix, M3.9)", [fit_roi1, fit_loc1, fit_loc2, fit_r3f, fit_p22, fit_m39]),
]:
    Qa = np.array([s["Q_avg"] for s in sites])
    Q0i = np.array([s["Q0_init"] for s in sites])
    Q0t = np.array([s["Q0_traj"] for s in sites])
    ri = stats.linregress(np.log10(Q0i), np.log10(Qa))
    rt = stats.linregress(np.log10(Q0t), np.log10(Qa))
    span_t = np.log10(Q0t.max() / Q0t.min())
    scat_t = np.std(np.log10(Qa / Q0t))
    print(f"    {gname} [Q0_traj span = {span_t:.2f} dex]:")
    print(f"      RAW  Q_avg vs Q0(Br0):     alpha = {ri.slope:+.3f} +/- {ri.stderr:.3f}, r={ri.rvalue:+.3f}, p={ri.pvalue:.4f}, geom k_init={10**np.mean(np.log10(Qa/Q0i)):.4f}")
    print(f"      TRAJ Q_avg vs <Q0(Br(t))>: alpha = {rt.slope:+.3f} +/- {rt.stderr:.3f}, r={rt.rvalue:+.3f}, p={rt.pvalue:.4f}, geom <k>_Q0={10**np.mean(np.log10(Qa/Q0t)):.4f} (scatter={scat_t:.3f} dex)")

# 4C. Guide-field cubic dilution, breakdown limits, plasma beta, and theoretical cadence ceiling
bg_3x = np.sqrt(3.0**(2.0 / 3.0) - 1.0)
bg_10x = np.sqrt(10.0**(2.0 / 3.0) - 1.0)
print(f"\n  4C. Guide-field cubic dilution (1 + b_g^2)^(-3/2) = cos^3(theta_shear):")
print(f"    3x suppression:  b_g = {bg_3x:.3f} (theta_shear = {np.rad2deg(np.arctan(bg_3x)):.1f} deg)")
print(f"    10x suppression: b_g = {bg_10x:.3f} (theta_shear = {np.rad2deg(np.arctan(bg_10x)):.1f} deg)")
for label, bg_v in [
    ("Chen+2020 X8.2 RCS (b_g=0.31)",             0.31),
    ("Qiu+2023 peak HXR (theta=20 deg, b_g=0.36)", np.tan(np.deg2rad(20.0))),
    ("Qiu+2023 onset    (theta=40 deg, b_g=0.84)", np.tan(np.deg2rad(40.0))),
    ("Qiu+2023 early    (theta=70 deg, b_g=2.75)", np.tan(np.deg2rad(70.0))),
]:
    dil = (1.0 + bg_v**2)**(-1.5)
    f_nt = 1.0 / np.cosh(2.4 * bg_v)**2
    print(f"    {label:44s}: cos^3={dil:.4f} ({1/dil:5.1f}x drop), sech^2(2.4 b_g)={f_nt:.4f}")

# Breakdown limits relative to revised active-core reference k_core = 0.020
k_core_ref = 0.020
print(f"\n  Breakdown limits relative to active-core reference <k>_Q0 = {k_core_ref:.3f}:")
for label, k_obs_tot in [
    ("SOL2021-05-07 M3.9 Full SXR ROI (median)", mc_stats["SOL2021-05-07 M3.9 Full SXR (B_tot, n_up)"]["p50"]),
    ("SOL2017-09-07 C4.5 Confined 8-20s (median)", mc_stats["SOL2017-09-07 C4.5 Confined (B_tot, 8-20s)"]["p50"]),
    ("SOL2017-09-07 C4.5 Confined 60s (median)", mc_stats["SOL2017-09-07 C4.5 Confined (B_tot, 60s)"]["p50"]),
    ("SOL2017-09-07 C4.5 1s UL 8s (median)", mc_stats["SOL2017-09-07 C4.5 Confined (1s UL, 8s)"]["p50"]),
]:
    ratio = k_obs_tot / k_core_ref
    bg_only = np.sqrt(max(ratio**(-2.0 / 3.0) - 1.0, 0.0))
    fV_only = ratio**1.5
    print(f"    {label:44s}: k_tot={k_obs_tot:.2e} => pure b_g >= {bg_only:.1f} OR pure f_V <= {fV_only:.2e}")

print(f"\n  Upstream plasma beta_up, depletion time tau_0 (k=0.020), and theoretical 720-s closed-reservoir ceiling k_sat(720s):")
for label, Br_v, n_v, T_MK, L_Mm in [
    ("Active X-class cusp (SOL2017-09-10)", 630.0, 1.0e10,  2.0, 11.9),
    ("Active X-class LT   (SOL2022-10-02)", 633.0, 1.5e10,  2.0,  9.7),
    ("RCS X-point inflow  (Chen+2020)",     382.0, 1.0e10,  2.0, 20.0),
    ("Post-flare loop edge (SOL2021-05-07)",306.0, 5.0e10, 16.0, 17.1),
    ("SOL2022-10-02 post-decay plateau",    224.0, 3.0e10, 20.0,  9.7),
]:
    p_th = 2.0 * n_v * K_B * (T_MK * 1e6)
    beta_v = 8.0 * np.pi * p_th / (Br_v**2)
    vA_v = v_alfven(Br_v, n_v, MU_COR)
    tau0_v = (L_Mm * 1e8) / (0.020 * vA_v)
    ksat720_v = (L_Mm * 1e8) / (2.0 * vA_v * 720.0)
    print(f"    {label:38s}: beta={beta_v:.4f}, v_Ar={vA_v/1e5:6.0f} km/s, tau0={tau0_v:5.1f} s, k_sat(720s)={ksat720_v:.5f}")


# =============================================================================
# MODULE 5: 172-FLARE CATALOG AUDIT (REQUEST 3) & PAPER X 5-STEP DECOMPOSITION
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 5: 172-FLARE CATALOG AUDIT (REQUEST 3) & PAPER X DECOMPOSITION")
print("=" * 78)

# Verbatim Table 3 from Aschwanden, Xu & Jing (2014, ApJ 797, 50; arXiv:1410.8013):
# Tuple: (id, GOES_class, Ep[1e30], Ef[1e30], sEf, Ed[1e30], sEd, Pd[1e30/0.2hr], sPd, L[Mm], sL, T[hr])
PAPER1_T3 = [
    (3, 'M1.0', 311.0, 6.0, 3.0, 15.0, 1.0, 9.0, 1.0, 31.0, 1.0, 0.87),
    (4, 'M2.9', 202.0, 9.0, 4.0, 27.0, 6.0, 15.0, 4.0, 20.0, 1.0, 0.13),
    (10, 'M6.6', 842.0, 23.0, 8.0, 85.0, 20.0, 47.0, 15.0, 25.0, 4.0, 0.32),
    (11, 'M2.2', 1154.0, 96.0, 12.0, 79.0, 11.0, 47.0, 11.0, 30.0, 2.0, 0.2),
    (12, 'X2.2', 1065.0, 52.0, 20.0, 120.0, 10.0, 53.0, 11.0, 49.0, 3.0, 0.37),
    (13, 'M1.0', 823.0, 128.0, 17.0, 111.0, 7.0, 45.0, 8.0, 38.0, 4.0, 0.23),
    (14, 'M1.1', 930.0, 172.0, 26.0, 213.0, 44.0, 82.0, 19.0, 65.0, 6.0, 0.33),
    (15, 'M1.6', 855.0, 140.0, 53.0, 185.0, 11.0, 93.0, 12.0, 50.0, 4.0, 0.17),
    (16, 'M6.6', 875.0, 8.0, 3.0, 13.0, 2.0, 11.0, 3.0, 33.0, 6.0, 0.33),
    (17, 'M1.0', 936.0, 12.0, 5.0, 20.0, 3.0, 14.0, 4.0, 40.0, 2.0, 0.23),
    (19, 'M1.0', 1016.0, 16.0, 6.0, 26.0, 3.0, 24.0, 7.0, 40.0, 2.0, 0.25),
    (20, 'M1.3', 956.0, 11.0, 4.0, 15.0, 1.0, 14.0, 4.0, 37.0, 5.0, 0.3),
    (22, 'M1.1', 428.0, 15.0, 12.0, 29.0, 7.0, 29.0, 10.0, 21.0, 2.0, 0.42),
    (27, 'M1.9', 1135.0, 11.0, 7.0, 50.0, 8.0, 27.0, 9.0, 36.0, 6.0, 1.18),
    (37, 'X1.5', 1790.0, 149.0, 38.0, 268.0, 26.0, 142.0, 3.0, 41.0, 2.0, 0.27),
    (38, 'M1.1', 1618.0, 151.0, 55.0, 280.0, 12.0, 138.0, 34.0, 38.0, 4.0, 0.25),
    (39, 'M1.3', 1172.0, 34.0, 16.0, 112.0, 20.0, 52.0, 12.0, 41.0, 2.0, 0.25),
    (44, 'M1.0', 1200.0, 130.0, 21.0, 131.0, 7.0, 52.0, 8.0, 34.0, 3.0, 0.37),
    (45, 'M1.3', 1427.0, 31.0, 10.0, 31.0, 7.0, 17.0, 6.0, 22.0, 1.0, 0.43),
    (46, 'M1.8', 713.0, 21.0, 7.0, 45.0, 9.0, 20.0, 7.0, 19.0, 2.0, 0.65),
    (47, 'M1.2', 1005.0, 74.0, 41.0, 229.0, 16.0, 152.0, 43.0, 53.0, 6.0, 0.4),
    (52, 'M1.1', 313.0, 7.0, 5.0, 32.0, 4.0, 17.0, 2.0, 22.0, 2.0, 0.57),
    (53, 'M9.3', 575.0, 33.0, 12.0, 93.0, 22.0, 55.0, 20.0, 32.0, 2.0, 0.13),
    (54, 'M1.4', 1018.0, 64.0, 36.0, 114.0, 21.0, 96.0, 13.0, 29.0, 5.0, 1.48),
    (55, 'M1.1', 793.0, 25.0, 18.0, 21.0, 1.0, 12.0, 3.0, 32.0, 1.0, 0.72),
    (56, 'M1.7', 1855.0, 290.0, 41.0, 230.0, 26.0, 106.0, 29.0, 79.0, 9.0, 0.1),
    (57, 'M6.0', 741.0, 68.0, 28.0, 84.0, 4.0, 44.0, 13.0, 33.0, 5.0, 0.88),
    (58, 'M9.3', 600.0, 54.0, 28.0, 114.0, 12.0, 56.0, 8.0, 31.0, 3.0, 0.38),
    (65, 'M5.3', 1213.0, 33.0, 19.0, 112.0, 14.0, 64.0, 20.0, 38.0, 3.0, 0.5),
    (66, 'X2.1', 922.0, 49.0, 34.0, 187.0, 9.0, 97.0, 21.0, 30.0, 5.0, 0.2),
    (67, 'X1.8', 582.0, 89.0, 16.0, 93.0, 7.0, 50.0, 16.0, 19.0, 4.0, 0.2),
    (68, 'M6.7', 508.0, 89.0, 28.0, 134.0, 4.0, 75.0, 7.0, 31.0, 1.0, 0.33),
    (89, 'M3.1', 1477.0, 136.0, 98.0, 560.0, 70.0, 288.0, 49.0, 63.0, 4.0, 0.1),
    (91, 'M3.7', 1620.0, 245.0, 68.0, 458.0, 85.0, 265.0, 67.0, 47.0, 4.0, 0.2),
    (92, 'M2.2', 1788.0, 265.0, 95.0, 202.0, 33.0, 131.0, 21.0, 44.0, 6.0, 0.3),
    (93, 'M4.0', 2207.0, 350.0, 85.0, 710.0, 169.0, 355.0, 102.0, 74.0, 12.0, 0.12),
    (94, 'M2.6', 2164.0, 302.0, 98.0, 237.0, 49.0, 157.0, 50.0, 47.0, 10.0, 0.42),
    (96, 'M1.0', 686.0, 9.0, 7.0, 25.0, 5.0, 17.0, 3.0, 30.0, 1.0, 0.33),
    (97, 'M1.2', 660.0, 62.0, 34.0, 72.0, 6.0, 51.0, 19.0, 31.0, 0.0, 1.35),
    (98, 'M3.9', 771.0, 78.0, 17.0, 62.0, 6.0, 30.0, 8.0, 31.0, 3.0, 0.37),
    (111, 'M1.1', 2742.0, 207.0, 62.0, 294.0, 47.0, 133.0, 31.0, 37.0, 4.0, 0.53),
    (112, 'M1.8', 3356.0, 83.0, 33.0, 163.0, 19.0, 80.0, 13.0, 31.0, 3.0, 0.38),
    (113, 'M1.2', 3572.0, 125.0, 50.0, 239.0, 36.0, 177.0, 51.0, 38.0, 3.0, 0.63),
    (114, 'M1.4', 3656.0, 102.0, 71.0, 146.0, 41.0, 126.0, 26.0, 53.0, 8.0, 0.45),
    (115, 'M1.1', 989.0, 24.0, 11.0, 14.0, 1.0, 10.0, 1.0, 36.0, 5.0, 1.13),
    (117, 'M1.9', 333.0, 7.0, 6.0, 33.0, 4.0, 23.0, 6.0, 26.0, 1.0, 0.33),
    (119, 'M4.0', 235.0, 5.0, 2.0, 11.0, 2.0, 4.0, 1.0, 13.0, 0.0, 0.15),
    (120, 'M1.5', 210.0, 3.0, 0.0, 9.0, 0.0, 3.0, 0.0, 20.0, 1.0, 0.38),
    (121, 'M2.3', 320.0, 7.0, 8.0, 25.0, 4.0, 22.0, 8.0, 23.0, 1.0, 0.4),
    (126, 'M1.5', 926.0, 59.0, 20.0, 163.0, 29.0, 102.0, 29.0, 33.0, 2.0, 0.3),
    (130, 'M3.2', 1204.0, 251.0, 66.0, 426.0, 30.0, 179.0, 14.0, 50.0, 2.0, 4.1),
    (131, 'M8.7', 828.0, 50.0, 31.0, 48.0, 9.0, 28.0, 4.0, 24.0, 3.0, 0.93),
    (138, 'M1.8', 1358.0, 242.0, 281.0, 938.0, 150.0, 777.0, 111.0, 28.0, 0.0, 0.08),
    (139, 'M1.3', 1473.0, 237.0, 197.0, 1299.0, 70.0, 785.0, 103.0, 160.0, 16.0, 0.27),
    (140, 'M1.3', 1775.0, 159.0, 152.0, 848.0, 11.0, 555.0, 67.0, 236.0, 6.0, 0.15),
    (141, 'M1.2', 1545.0, 59.0, 32.0, 193.0, 33.0, 119.0, 37.0, 33.0, 3.0, 0.23),
    (142, 'M1.0', 1609.0, 92.0, 45.0, 273.0, 32.0, 210.0, 32.0, 55.0, 11.0, 0.12),
    (143, 'M1.0', 1634.0, 95.0, 75.0, 469.0, 74.0, 256.0, 84.0, 77.0, 6.0, 0.13),
    (144, 'M2.1', 1781.0, 304.0, 265.0, 1546.0, 110.0, 1021.0, 69.0, 84.0, 13.0, 0.52),
    (145, 'M1.3', 1795.0, 253.0, 54.0, 333.0, 24.0, 140.0, 28.0, 71.0, 4.0, 0.17),
    (146, 'M1.0', 1720.0, 212.0, 75.0, 239.0, 70.0, 148.0, 40.0, 49.0, 9.0, 0.37),
    (147, 'X5.4', 1740.0, 198.0, 66.0, 275.0, 46.0, 164.0, 42.0, 55.0, 4.0, 0.63),
    (148, 'X1.3', 1780.0, 168.0, 55.0, 200.0, 9.0, 146.0, 3.0, 39.0, 1.0, 0.3),
    (149, 'M6.3', 1815.0, 211.0, 65.0, 144.0, 29.0, 73.0, 18.0, 31.0, 3.0, 0.93),
    (150, 'M8.4', 1459.0, 110.0, 23.0, 57.0, 13.0, 63.0, 15.0, 25.0, 2.0, 1.25),
    (152, 'M2.8', 355.0, 5.0, 2.0, 13.0, 2.0, 8.0, 2.0, 22.0, 2.0, 0.47),
    (154, 'M1.3', 319.0, 11.0, 4.0, 28.0, 1.0, 14.0, 2.0, 20.0, 1.0, 0.17),
    (157, 'M1.0', 324.0, 2.0, 0.0, 4.0, 1.0, 2.0, 0.0, 24.0, 2.0, 0.23),
    (164, 'M4.7', 2522.0, 77.0, 66.0, 295.0, 54.0, 169.0, 24.0, 50.0, 4.0, 0.25),
    (165, 'M1.8', 2640.0, 97.0, 46.0, 239.0, 38.0, 129.0, 43.0, 46.0, 5.0, 0.2),
    (166, 'M4.1', 3039.0, 114.0, 98.0, 349.0, 22.0, 216.0, 61.0, 56.0, 3.0, 0.13),
    (167, 'M5.7', 3189.0, 42.0, 30.0, 145.0, 27.0, 121.0, 43.0, 39.0, 7.0, 0.2),
    (168, 'M1.7', 3180.0, 34.0, 10.0, 128.0, 16.0, 45.0, 10.0, 27.0, 1.0, 0.17),
    (170, 'M3.3', 731.0, 23.0, 11.0, 45.0, 4.0, 23.0, 6.0, 38.0, 6.0, 0.15),
    (171, 'M2.1', 562.0, 46.0, 8.0, 53.0, 6.0, 26.0, 4.0, 36.0, 5.0, 0.32),
    (175, 'M1.2', 1755.0, 407.0, 110.0, 303.0, 41.0, 141.0, 42.0, 62.0, 2.0, 3.03),
    (176, 'M1.9', 2534.0, 634.0, 109.0, 310.0, 77.0, 221.0, 55.0, 76.0, 4.0, 3.07),
    (178, 'M2.2', 337.0, 12.0, 22.0, 97.0, 4.0, 79.0, 4.0, 35.0, 1.0, 0.15),
    (179, 'M1.0', 370.0, 9.0, 6.0, 40.0, 5.0, 23.0, 5.0, 25.0, 4.0, 0.1),
    (180, 'M1.6', 422.0, 11.0, 5.0, 40.0, 3.0, 23.0, 3.0, 25.0, 1.0, 0.13),
    (181, 'M2.8', 642.0, 25.0, 13.0, 66.0, 9.0, 45.0, 10.0, 31.0, 4.0, 0.17),
    (182, 'M1.1', 668.0, 48.0, 30.0, 65.0, 9.0, 42.0, 4.0, 33.0, 3.0, 0.23),
    (183, 'M5.6', 1641.0, 155.0, 56.0, 63.0, 10.0, 118.0, 25.0, 35.0, 8.0, 0.23),
    (184, 'M3.8', 1713.0, 148.0, 56.0, 123.0, 20.0, 70.0, 21.0, 29.0, 1.0, 0.23),
    (185, 'M2.0', 884.0, 75.0, 21.0, 106.0, 8.0, 51.0, 16.0, 28.0, 3.0, 0.23),
    (186, 'M2.3', 1872.0, 221.0, 65.0, 119.0, 30.0, 93.0, 38.0, 32.0, 3.0, 0.28),
    (187, 'M5.3', 1993.0, 186.0, 41.0, 166.0, 46.0, 117.0, 38.0, 28.0, 6.0, 0.17),
    (188, 'M2.3', 2011.0, 164.0, 52.0, 147.0, 33.0, 82.0, 28.0, 45.0, 5.0, 0.42),
    (189, 'M1.3', 2052.0, 143.0, 67.0, 53.0, 6.0, 46.0, 16.0, 24.0, 3.0, 0.12),
    (190, 'M1.8', 498.0, 7.0, 3.0, 28.0, 5.0, 11.0, 2.0, 27.0, 4.0, 0.25),
    (191, 'M4.6', 2095.0, 160.0, 38.0, 121.0, 16.0, 66.0, 18.0, 29.0, 2.0, 0.2),
    (192, 'M1.2', 1935.0, 164.0, 63.0, 68.0, 14.0, 37.0, 14.0, 22.0, 3.0, 0.25),
    (193, 'M2.4', 1887.0, 120.0, 58.0, 62.0, 16.0, 47.0, 23.0, 26.0, 4.0, 0.17),
    (194, 'M2.2', 1892.0, 186.0, 75.0, 133.0, 14.0, 113.0, 10.0, 44.0, 6.0, 0.2),
    (195, 'M4.7', 2007.0, 194.0, 76.0, 166.0, 49.0, 75.0, 34.0, 25.0, 5.0, 0.23),
    (196, 'M1.1', 2029.0, 166.0, 67.0, 127.0, 15.0, 60.0, 13.0, 25.0, 1.0, 0.27),
    (197, 'M1.3', 2029.0, 141.0, 50.0, 96.0, 17.0, 80.0, 19.0, 27.0, 2.0, 0.13),
    (198, 'M1.8', 1917.0, 63.0, 44.0, 56.0, 11.0, 33.0, 13.0, 42.0, 5.0, 0.1),
    (199, 'M6.1', 1946.0, 86.0, 43.0, 129.0, 24.0, 95.0, 23.0, 33.0, 2.0, 0.17),
    (200, 'M1.2', 1866.0, 167.0, 81.0, 118.0, 3.0, 83.0, 19.0, 37.0, 3.0, 0.45),
    (201, 'M1.6', 1755.0, 99.0, 43.0, 118.0, 19.0, 89.0, 28.0, 33.0, 5.0, 0.32),
    (202, 'M1.6', 1707.0, 67.0, 34.0, 172.0, 21.0, 114.0, 24.0, 39.0, 9.0, 0.23),
    (203, 'M2.9', 1502.0, 34.0, 23.0, 72.0, 8.0, 36.0, 8.0, 48.0, 2.0, 0.08),
    (206, 'M1.8', 1555.0, 44.0, 29.0, 40.0, 7.0, 35.0, 8.0, 39.0, 1.0, 0.13),
    (217, 'M1.1', 3278.0, 635.0, 167.0, 847.0, 120.0, 383.0, 89.0, 93.0, 2.0, 0.13),
    (218, 'M1.7', 3166.0, 661.0, 214.0, 484.0, 86.0, 283.0, 85.0, 96.0, 10.0, 0.55),
    (219, 'M2.0', 3523.0, 778.0, 115.0, 839.0, 163.0, 461.0, 109.0, 96.0, 4.0, 0.7),
    (220, 'X1.4', 3915.0, 951.0, 324.0, 1399.0, 89.0, 721.0, 222.0, 103.0, 3.0, 1.88),
    (221, 'M1.0', 3485.0, 863.0, 275.0, 835.0, 141.0, 324.0, 80.0, 91.0, 4.0, 0.23),
    (227, 'M1.1', 1358.0, 87.0, 33.0, 102.0, 5.0, 52.0, 7.0, 40.0, 2.0, 0.23),
    (228, 'M1.6', 396.0, 3.0, 1.0, 12.0, 2.0, 6.0, 1.0, 27.0, 3.0, 0.13),
    (229, 'M1.0', 142.0, 7.0, 2.0, 16.0, 0.0, 10.0, 1.0, 22.0, 0.0, 1.03),
    (239, 'M1.4', 1004.0, 66.0, 19.0, 154.0, 38.0, 56.0, 12.0, 28.0, 2.0, 0.75),
    (253, 'M2.5', 275.0, 65.0, 23.0, 109.0, 11.0, 47.0, 4.0, 27.0, 1.0, 0.2),
    (254, 'M2.8', 275.0, 25.0, 10.0, 35.0, 3.0, 17.0, 2.0, 21.0, 2.0, 0.12),
    (255, 'M1.1', 308.0, 30.0, 6.0, 42.0, 5.0, 17.0, 3.0, 23.0, 1.0, 0.13),
    (256, 'M1.7', 534.0, 6.0, 3.0, 21.0, 3.0, 11.0, 2.0, 26.0, 2.0, 0.17),
    (257, 'M1.6', 680.0, 12.0, 5.0, 31.0, 4.0, 17.0, 4.0, 24.0, 0.0, 0.18),
    (258, 'M1.4', 806.0, 34.0, 14.0, 58.0, 4.0, 37.0, 10.0, 28.0, 1.0, 0.38),
    (259, 'M3.5', 1075.0, 48.0, 12.0, 77.0, 7.0, 50.0, 17.0, 35.0, 2.0, 0.47),
    (261, 'M1.0', 788.0, 18.0, 11.0, 42.0, 9.0, 15.0, 3.0, 27.0, 3.0, 0.42),
    (264, 'M1.2', 1804.0, 62.0, 23.0, 206.0, 30.0, 119.0, 27.0, 37.0, 1.0, 0.57),
    (265, 'M1.0', 1970.0, 47.0, 24.0, 73.0, 7.0, 32.0, 5.0, 32.0, 4.0, 0.55),
    (266, 'M1.0', 811.0, 25.0, 14.0, 19.0, 2.0, 15.0, 6.0, 37.0, 6.0, 0.12),
    (267, 'M1.7', 834.0, 43.0, 18.0, 49.0, 11.0, 37.0, 10.0, 29.0, 1.0, 0.08),
    (268, 'M1.9', 219.0, 3.0, 2.0, 18.0, 2.0, 7.0, 1.0, 19.0, 1.0, 0.12),
    (273, 'M6.5', 805.0, 18.0, 15.0, 50.0, 4.0, 29.0, 6.0, 34.0, 4.0, 0.57),
    (275, 'M1.0', 1197.0, 104.0, 45.0, 267.0, 14.0, 157.0, 7.0, 36.0, 2.0, 0.15),
    (276, 'M1.1', 1115.0, 27.0, 21.0, 62.0, 15.0, 38.0, 21.0, 36.0, 1.0, 0.35),
    (277, 'M1.3', 548.0, 21.0, 7.0, 14.0, 4.0, 15.0, 5.0, 30.0, 3.0, 0.72),
    (289, 'M1.3', 391.0, 13.0, 6.0, 22.0, 2.0, 10.0, 2.0, 27.0, 3.0, 0.45),
    (290, 'M3.2', 389.0, 12.0, 8.0, 16.0, 2.0, 17.0, 7.0, 24.0, 3.0, 0.6),
    (293, 'M1.0', 85.0, 1.0, 0.0, 1.0, 0.0, 1.0, 0.0, 15.0, 1.0, 0.23),
    (299, 'M1.5', 388.0, 15.0, 6.0, 16.0, 0.0, 13.0, 1.0, 22.0, 3.0, 0.43),
    (300, 'M3.3', 595.0, 97.0, 52.0, 71.0, 5.0, 35.0, 5.0, 33.0, 1.0, 0.32),
    (301, 'M1.4', 600.0, 124.0, 47.0, 216.0, 35.0, 124.0, 19.0, 53.0, 3.0, 1.08),
    (304, 'M1.7', 501.0, 31.0, 11.0, 81.0, 10.0, 39.0, 10.0, 23.0, 4.0, 0.88),
    (305, 'M1.8', 353.0, 10.0, 3.0, 24.0, 1.0, 15.0, 4.0, 18.0, 3.0, 0.37),
    (306, 'M1.3', 294.0, 16.0, 4.0, 39.0, 10.0, 14.0, 6.0, 22.0, 2.0, 0.17),
    (308, 'M1.0', 1226.0, 43.0, 24.0, 148.0, 10.0, 78.0, 7.0, 34.0, 5.0, 0.23),
    (309, 'M1.0', 1959.0, 43.0, 17.0, 115.0, 21.0, 61.0, 16.0, 28.0, 4.0, 0.65),
    (310, 'M4.2', 2090.0, 7.0, 4.0, 26.0, 2.0, 14.0, 3.0, 37.0, 3.0, 0.12),
    (311, 'M2.7', 3015.0, 231.0, 57.0, 166.0, 21.0, 79.0, 15.0, 43.0, 1.0, 0.3),
    (312, 'M1.4', 2392.0, 216.0, 105.0, 350.0, 19.0, 294.0, 27.0, 71.0, 3.0, 0.23),
    (313, 'M3.1', 2923.0, 254.0, 87.0, 149.0, 7.0, 130.0, 37.0, 45.0, 3.0, 0.3),
    (314, 'M9.3', 1468.0, 81.0, 40.0, 239.0, 24.0, 125.0, 26.0, 86.0, 3.0, 0.23),
    (315, 'M2.5', 2812.0, 230.0, 55.0, 217.0, 12.0, 156.0, 34.0, 46.0, 3.0, 0.3),
    (316, 'M3.5', 2848.0, 311.0, 77.0, 150.0, 40.0, 115.0, 47.0, 49.0, 9.0, 0.12),
    (334, 'M2.7', 682.0, 16.0, 11.0, 52.0, 11.0, 42.0, 5.0, 31.0, 3.0, 0.3),
    (335, 'M4.4', 697.0, 37.0, 19.0, 100.0, 3.0, 53.0, 10.0, 34.0, 2.0, 0.23),
    (339, 'M6.3', 1523.0, 34.0, 12.0, 82.0, 7.0, 47.0, 10.0, 29.0, 0.0, 0.2),
    (340, 'M1.6', 1060.0, 40.0, 21.0, 87.0, 3.0, 40.0, 5.0, 29.0, 1.0, 0.2),
    (341, 'M5.0', 968.0, 14.0, 7.0, 87.0, 8.0, 42.0, 13.0, 32.0, 2.0, 0.17),
    (344, 'X3.3', 2066.0, 72.0, 30.0, 273.0, 66.0, 141.0, 41.0, 50.0, 5.0, 0.13),
    (345, 'M3.8', 2256.0, 71.0, 22.0, 180.0, 5.0, 67.0, 10.0, 40.0, 3.0, 0.23),
    (347, 'M2.3', 2812.0, 119.0, 58.0, 370.0, 63.0, 167.0, 19.0, 47.0, 4.0, 0.15),
    (348, 'M2.4', 2915.0, 98.0, 58.0, 283.0, 23.0, 117.0, 36.0, 48.0, 3.0, 0.27),
    (349, 'X1.1', 3290.0, 187.0, 58.0, 252.0, 29.0, 186.0, 31.0, 41.0, 2.0, 0.15),
    (350, 'M2.3', 236.0, 8.0, 2.0, 24.0, 2.0, 8.0, 1.0, 23.0, 3.0, 0.15),
    (351, 'X1.1', 2010.0, 109.0, 49.0, 254.0, 51.0, 154.0, 31.0, 46.0, 4.0, 0.17),
    (355, 'M1.2', 767.0, 65.0, 61.0, 41.0, 12.0, 26.0, 14.0, 26.0, 2.0, 0.17),
    (356, 'M1.6', 806.0, 54.0, 30.0, 49.0, 8.0, 55.0, 18.0, 29.0, 1.0, 0.13),
    (357, 'M1.0', 680.0, 135.0, 28.0, 122.0, 16.0, 70.0, 20.0, 44.0, 1.0, 0.12),
    (367, 'M1.6', 553.0, 49.0, 19.0, 65.0, 6.0, 35.0, 9.0, 23.0, 4.0, 0.4),
    (372, 'M3.1', 936.0, 18.0, 8.0, 39.0, 5.0, 22.0, 6.0, 24.0, 2.0, 0.18),
    (373, 'M6.4', 848.0, 29.0, 25.0, 164.0, 18.0, 105.0, 14.0, 36.0, 0.0, 0.58),
    (374, 'M9.9', 624.0, 41.0, 16.0, 119.0, 25.0, 59.0, 16.0, 31.0, 2.0, 0.38),
    (380, 'M4.0', 3436.0, 737.0, 170.0, 1125.0, 224.0, 465.0, 126.0, 101.0, 7.0, 1.6),
    (382, 'M1.0', 835.0, 61.0, 16.0, 74.0, 7.0, 23.0, 4.0, 21.0, 1.0, 0.12),
    (383, 'M7.2', 3872.0, 443.0, 137.0, 529.0, 61.0, 263.0, 70.0, 73.0, 3.0, 0.5),
    (384, 'X1.2', 3949.0, 478.0, 148.0, 292.0, 74.0, 184.0, 59.0, 60.0, 3.0, 0.9),
    (399, 'M1.1', 717.0, 27.0, 11.0, 91.0, 9.0, 32.0, 6.0, 31.0, 4.0, 0.35),
]

PAPER2_MATCHED = {
    3: (25.1, 4.0, 6.2, 10.4, 49.1, 8.2),
    4: (15.1, 14.1, 29.9, 10.9, 49.4, 19.2),
    10: (15.9, 14.1, 23.9, 10.9, 49.5, 20.8),
    12: (28.4, 15.9, 27.9, 10.8, 49.9, 82.2),
    37: (34.8, 5.6, 22.5, 10.6, 49.7, 84.7),
    66: (24.5, 15.9, 25.4, 10.8, 49.7, 52.2),
    67: (37.4, 28.2, 28.9, 10.6, 50.0, 140.6),
    147: (44.9, 14.1, 21.8, 10.6, 50.3, 208.4),
    148: (36.0, 4.0, 22.7, 10.5, 49.7, 89.8),
    220: (36.3, 6.3, 24.2, 10.6, 49.8, 105.3),
    344: (12.0, 25.1, 32.8, 11.1, 49.4, 14.7),
    349: (20.8, 25.1, 30.2, 10.9, 49.8, 43.0),
    351: (22.0, 17.8, 33.3, 10.9, 49.8, 54.5),
    384: (3.0, 1.8, 25.1, 11.4, 48.2, 0.4),
}

PAPER1_T4 = [
    (12, 'X2.2', 0.94, 5.16, 0.88),
    (37, 'X1.5', 0.91, 1.21, 0.28),
    (66, 'X2.1', 0.64, 3.22, 0.37),
    (67, 'X1.8', 1.04, 0.85, 1.10),
    (147, 'X5.4', 1.22, 5.61, 1.27),
    (148, 'X5.4', 1.19, 6.64, None),
    (220, 'X1.4', 1.01, 1.12, 0.09),
    (344, 'X3.3', 1.61, 6.64, 0.32),
    (349, 'X1.1', 0.62, 1.37, 0.29),
    (351, 'X1.1', 0.85, 2.25, 0.22),
    (384, 'X1.2', 1.57, 1.83, 0.56),
]

assert len(PAPER1_T3) == 172 and len(PAPER2_MATCHED) == 14
Ef = np.array([r[3] for r in PAPER1_T3]) * 1e30
Ed = np.array([r[5] for r in PAPER1_T3]) * 1e30
Pd = np.array([r[7] for r in PAPER1_T3]) * 1e30  # energy per 0.2 hr = 720 s
L_cm = np.array([r[9] for r in PAPER1_T3]) * 1e8
T_s = np.array([r[11] for r in PAPER1_T3]) * 3600.0
is_X = np.array([r[1].startswith("X") for r in PAPER1_T3])
assert is_X.sum() == 11 and (~is_X).sum() == 161

Bf_L3 = np.sqrt(8.0 * np.pi * Ef / L_cm**3)
vAr_172 = v_alfven(Bf_L3, 1.0e10, MU_COR)
Q0_172 = Q0_scale(Bf_L3, 1.0e10, L_cm, MU_COR)
Q_peak = (Pd / 720.0) / L_cm**3
Q_mean = (Ed / T_s) / L_cm**3
k_peak_172 = Q_peak / Q0_172
k_mean_172 = Q_mean / Q0_172
k_sat_720 = L_cm / (2.0 * vAr_172 * 720.0)
k_sat_T = L_cm / (2.0 * vAr_172 * T_s)

# 5A. Algebraic tautology, ceiling violation & permutation audit (Reviewer Request 3)
assert np.allclose(k_peak_172 / k_sat_720, Pd / Ef, rtol=1e-14)
assert np.allclose(k_mean_172 / k_sat_T, Ed / Ef, rtol=1e-14)

r_obs_pk = stats.pearsonr(np.log10(k_sat_720), np.log10(k_peak_172)).statistic
r_obs_mn = stats.pearsonr(np.log10(k_sat_T), np.log10(k_mean_172)).statistic
rng_sh = np.random.default_rng(202607887)
N_SHUF = 10_000
ratio_pk = Pd / Ef
ratio_mn = Ed / Ef
r_shuf_pk = np.array([stats.pearsonr(np.log10(k_sat_720), np.log10(rng_sh.permutation(ratio_pk) * k_sat_720)).statistic
                      for _ in range(N_SHUF)])
r_shuf_mn = np.array([stats.pearsonr(np.log10(k_sat_T), np.log10(rng_sh.permutation(ratio_mn) * k_sat_T)).statistic
                      for _ in range(N_SHUF)])
assert 0.75 < np.median(r_shuf_pk) < 0.82
assert np.median(ratio_mn) > 1.5

print("  5A. Audit of previous 172-flare cadence-saturation claim (WITHDRAWN):")
print("    [VERIFIED] Algebraic identities: k_peak/k_sat(720s) == P_diss/E_f and k_mean/k_sat(T) == E_diss/E_f (to 1e-14)")
print(f"    Ceiling violation (closed reservoir requires ratio <= 1):")
print(f"      P_diss/E_f: median = {np.median(ratio_pk):.3f} (IQR [{np.percentile(ratio_pk,25):.3f}, {np.percentile(ratio_pk,75):.3f}]), frac > 1 = {np.mean(ratio_pk>1)*100:.1f}%")
print(f"      E_diss/E_f: median = {np.median(ratio_mn):.3f} (IQR [{np.percentile(ratio_mn,25):.3f}, {np.percentile(ratio_mn,75):.3f}]), frac > 1 = {np.mean(ratio_mn>1)*100:.1f}%")
print(f"    Permutation audit (N={N_SHUF} shuffles of energy ratio across flares):")
print(f"      k_peak vs k_sat(720s): observed r = {r_obs_pk:.3f}, shuffled median r = {np.median(r_shuf_pk):.3f} (90% [{np.percentile(r_shuf_pk,5):.3f}, {np.percentile(r_shuf_pk,95):.3f}])")
print(f"      k_mean vs k_sat(T):    observed r = {r_obs_mn:.3f}, shuffled median r = {np.median(r_shuf_mn):.3f} (90% [{np.percentile(r_shuf_mn,5):.3f}, {np.percentile(r_shuf_mn,95):.3f}])")

# 5B. Genuinely non-circular multiple regression in original observables (E_f, L, T)
print("\n  5B. Non-circular multiple regression in original Paper I observables (E_f, L, T):")
print("    Theoretical benchmarks: unsaturated PC-7887 => E_f^(+1.5) L^(-2.5) T^(+1.0); closed-reservoir depletion => E_f^(+1.0) L^(0.0) T^(0.0)")
for lbl, y_arr, X_arr, names in [
    ("log10(P_diss) vs (E_f, L)",    np.log10(Pd), np.column_stack([np.ones(len(Ef)), np.log10(Ef), np.log10(L_cm)]), ["c", "E_f", "L"]),
    ("log10(E_diss) vs (E_f, L, T)", np.log10(Ed), np.column_stack([np.ones(len(Ef)), np.log10(Ef), np.log10(L_cm), np.log10(T_s)]), ["c", "E_f", "L", "T"]),
]:
    b = np.linalg.lstsq(X_arr, y_arr, rcond=None)[0]
    res = y_arr - X_arr @ b
    s2 = np.sum(res**2) / (len(y_arr) - X_arr.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X_arr.T @ X_arr)))
    R2 = 1.0 - np.sum(res**2) / np.sum((y_arr - y_arr.mean())**2)
    parts = ", ".join(f"{nm}: {bi:+.3f} +/- {si:.3f}" for nm, bi, si in zip(names[1:], b[1:], se[1:]))
    print(f"    {lbl:30s}: {parts}  (R^2={R2:.3f})")

# 5C. Descriptive catalog statistics, 14 matched flares, COR vs PHOT NLFFF, & Paper X 5-step factorization
print("\n  5C. Descriptive Paper I/II catalog bounds & NLFFF extrapolation sensitivity:")
print(f"    N=172 medians: E_f={np.median(Ef)/1e30:.1f}e30, E_d={np.median(Ed)/1e30:.1f}e30, L={np.median(L_cm)/1e8:.1f} Mm, T={np.median(T_s):.0f} s, B_f(L^3)={np.median(Bf_L3):.1f} G")
print(f"    Q_peak medians: M-class={np.median(Q_peak[~is_X]):.2f}, X-class={np.median(Q_peak[is_X]):.2f} erg/cm^3/s")
print(f"    k_peak (720s, n=1e10): median={np.median(k_peak_172):.4f}, IQR=[{np.percentile(k_peak_172,25):.4f}, {np.percentile(k_peak_172,75):.4f}] (M={np.median(k_peak_172[~is_X]):.4f}, X={np.median(k_peak_172[is_X]):.4f})")
print(f"    k_mean (T, n=1e10):    median={np.median(k_mean_172):.4f}, IQR=[{np.percentile(k_mean_172,25):.4f}, {np.percentile(k_mean_172,75):.4f}]")

k14_dem, k14_up = [], []
for r in PAPER1_T3:
    if r[0] in PAPER2_MATCHED:
        _, _, _, lne_i, _, _ = PAPER2_MATCHED[r[0]]
        Lm_cm = r[9] * 1e8
        Bf_i = np.sqrt(8.0 * np.pi * r[3] * 1e30 / Lm_cm**3)
        Qp_i = (r[7] * 1e30 / 720.0) / Lm_cm**3
        k14_dem.append(Qp_i / Q0_scale(Bf_i, 10.0**lne_i, Lm_cm, MU_COR))
        k14_up.append(Qp_i / Q0_scale(Bf_i, 1.0e10, Lm_cm, MU_COR))
k14_dem, k14_up = np.array(k14_dem), np.array(k14_up)
print(f"    14 density-matched flares: k_peak(n_DEM)={np.median(k14_dem):.4f} [{np.percentile(k14_dem,25):.4f}..{np.percentile(k14_dem,75):.4f}], k_peak(n=1e10)={np.median(k14_up):.4f} [{np.percentile(k14_up,25):.4f}..{np.percentile(k14_up,75):.4f}]")

k_shift_phot_cor = np.array([ed_r / (ef_r**1.5) for (_, _, _, ef_r, ed_r) in PAPER1_T4 if ed_r is not None])
print(f"    COR vs PHOT NLFFF (10 X-class, Table 4): k_PHOT/k_COR median={np.median(k_shift_phot_cor):.4f} (range {k_shift_phot_cor.min():.4f}..{k_shift_phot_cor.max():.4f})")

# Exact 5-step algebraic decomposition of Aschwanden Paper X (2020) Table 1 medians
Ef_X, Ed_X, Bnp_X, Bf_X, L_X, ne_X, tau_X = 64e30, 110e30, 240.0, 70.0, 34e8, 9e10, 900.0
vA_X_p = v_alfven(Bnp_X, ne_X, mu=1.0)
MA_X_MR2 = (4.0 * np.pi * Ed_X) / (Bf_X**2 * L_X**2 * vA_X_p * tau_X)
f1_field = Bnp_X / Bf_X
f2_dens = np.sqrt(1.0e10 / ne_X)
f3_mu = np.sqrt(MU_COR / 1.0)
Bf_X_L3 = np.sqrt(8.0 * np.pi * Ef_X / L_X**3)
gamma_V = (Bf_X_L3 / Bf_X)**2
f4_vol = gamma_V**(-1.5)
k_X_1 = MA_X_MR2 * f1_field
k_X_2 = k_X_1 * f2_dens
k_X_3 = k_X_2 * f3_mu
k_X_4 = k_X_3 * f4_vol
assert np.isclose(k_X_4, (Ed_X / (L_X**3 * tau_X)) / Q0_scale(Bf_X_L3, 1.0e10, L_X, MU_COR), rtol=1e-13)
assert k_X_1 > k_max_eta100

print(f"\n  5D. Five-step algebraic factorization of Aschwanden Paper X (2020) Table 1 medians:")
print(f"    MR2 at Table 1 medians: v_A(Bnp=240,n=9e10,mu=1)={vA_X_p/1e5:.0f} km/s, M_A={MA_X_MR2:.4f}")
print(f"    (1) v_A(B_np=240) -> v_Ar(B_f=70):  x {f1_field:.3f} => k = {k_X_1:.4f} [exceeds Liu+ ceiling {k_max_eta100:.4f}]")
print(f"    (2) n_DEM=9e10 -> n_up=1e10:        x {f2_dens:.3f} => k = {k_X_2:.4f}")
print(f"    (3) mu_i = 1.0 -> 1.2:              x {f3_mu:.3f} => k = {k_X_3:.4f}")
print(f"    (4) Box B_f=70G -> L^3 B_f={Bf_X_L3:.1f}G (V_box/L^3={gamma_V:.2f}): x {f4_vol:.4f} => k_mean = {k_X_4:.4f}")
print(f"    (5) GOES tau_f=900s -> impulsive tau_imp=90..300s (x3..10): => k_inst = {k_X_4*3:.4f}..{k_X_4*10:.4f}")

elapsed = time.perf_counter() - t_start
print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s")
print("=" * 78)
