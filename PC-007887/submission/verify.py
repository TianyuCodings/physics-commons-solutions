#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-007887 (PC-7887):
Coronal magnetic-energy release rate in impulsive solar flares.

Dependencies: Python 3 standard library + numpy + scipy ONLY. No network access.
All observational datasets below are embedded verbatim from the opened primary
published sources (cited inline). Reproduces every theorem check, ODE verification,
Monte Carlo bound, catalog regression, and regime criterion in SOLUTION.md.
"""
import sys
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
    """Exact finite-depletion bias factor Phi_dep(f_r) = 0.5*sqrt(1-f_r)*(1+sqrt(1-f_r))."""
    s = np.sqrt(np.clip(1.0 - f_r, 1e-12, 1.0))
    return 0.5 * s * (1.0 + s)

def summarize(arr):
    p5, p16, p50, p84, p95 = np.percentile(arr, [5, 16, 50, 84, 95])
    return dict(p50=p50, p16=p16, p84=p84, p5=p5, p95=p95)

# =============================================================================
# MODULE 1: EXACT THEORETICAL IDENTITIES, FORCE-BALANCE CEILING & RESERVOIR ODE
# =============================================================================
print("=" * 78)
print("MODULE 1: POYNTING IDENTITY, LIU+ FORCE-BALANCE CEILING & RESERVOIR ODE")
print("=" * 78)

# 1A. Exact guide-field cancellation and compression penalty in Poynting's theorem:
# S_in = 2 * A_CS * v_in * (B_r^2 + B_g^2) / (4*pi)
# S_out,g = chi * 2 * A_CS * v_in * B_g^2 / (4*pi)  [flux freezing B_g/rho = const]
# => S_in - S_out,g = 2 * A_CS * v_in * (B_r^2 / 4*pi) * [1 - (chi - 1) * b_g^2]
for bg_test, chi_test in [(0.3, 1.0), (1.0, 1.0), (2.5, 1.0), (0.3, 1.2), (1.0, 1.1)]:
    Br_t = 400.0
    Bg_t = bg_test * Br_t
    v_in_t = 1.2e7
    A_t = 4e18
    S_in_tot = 2.0 * A_t * v_in_t * (Br_t**2 + Bg_t**2) / (4.0 * np.pi)
    S_out_g = chi_test * 2.0 * A_t * v_in_t * (Bg_t**2) / (4.0 * np.pi)
    S_net_num = S_in_tot - S_out_g
    S_net_ana = 2.0 * A_t * v_in_t * (Br_t**2 / (4.0 * np.pi)) * (1.0 - (chi_test - 1.0) * bg_test**2)
    assert np.isclose(S_net_num, S_net_ana, rtol=1e-14), "Poynting guide-field identity failed"
print("  [PASS] Poynting guide-field cancellation & compression penalty verified to 1e-14")

# 1B. Liu et al. (2017, 2025 SSR arXiv:2406.00875 Eq. 8) mesoscale force-balance ceiling
def R_liu(S):
    return S * ((1.0 - S**2) / (1.0 + S**2))**2 * np.sqrt(1.0 - S**2)

opt = optimize.minimize_scalar(lambda S: -R_liu(S), bounds=(0.0, 1.0), method='bounded',
                               options={'xatol': 1e-14})
S_star = opt.x
R_max = -opt.fun
# Verify exact analytic stationary condition dR/dS = 0:
# ln R = ln S + 2.5*ln(1-S^2) - 2*ln(1+S^2) => 1/S - 5S/(1-S^2) - 4S/(1+S^2) = 0
# => (1-S^4) - 5S^2(1+S^2) - 4S^2(1-S^2) = 0 => 1 - 9S^2 - 2S^4 = 0
# => S^2 = (-9 + sqrt(89)) / 4!
S_star_exact = np.sqrt((-9.0 + np.sqrt(89.0)) / 4.0)
R_max_exact = R_liu(S_star_exact)
assert np.isclose(S_star, S_star_exact, rtol=1e-10)
assert np.isclose(R_max, R_max_exact, rtol=1e-12)

R_hall = R_liu(0.495) # Liu et al. (2022, 2025) antiparallel Hall slope S_lope = 0.495
k_max_eta100 = 2.0 * 1.00 * R_max_exact
k_max_eta085 = 2.0 * 0.85 * R_max_exact
k_max_eta080 = 2.0 * 0.80 * R_max_exact
k_max_eta090 = 2.0 * 0.90 * R_max_exact
k_hall_eta085 = 2.0 * 0.85 * R_hall
k_mhd_low = 2.0 * 0.85 * 0.01
k_mhd_high = 2.0 * 0.85 * 0.03

print(f"  Exact stationary point: S_lope* = sqrt((sqrt(89)-9)/4) = {S_star_exact:.6f}")
print(f"  Exact maximum reconnection rate: R_max = {R_max_exact:.6f}")
print(f"  Strict isotropic ceiling (G=1): k_inst <= 2*R_max = {k_max_eta100:.4f} (eta=1.00)")
print(f"  Physical ceiling (G=1, eta=0.85): k_inst <= {k_max_eta085:.4f} (range [{k_max_eta080:.4f}, {k_max_eta090:.4f}] for eta in [0.80,0.90])")
print(f"  Collisionless Hall (S=0.495, eta=0.85, G=1): R_Hall = {R_hall:.4f} => k_Hall = {k_hall_eta085:.4f}")
print(f"  3D MHD plasmoid/turbulent (R=0.01..0.03, eta=0.85, G=1): k_MHD = [{k_mhd_low:.4f}, {k_mhd_high:.4f}]")

# 1C. Self-depleting coronal reservoir ODE & exact Phi_dep(f_r) identity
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
phi_ana = phi_dep(f_r_grid)
phi_err = np.max(np.abs(phi_num - phi_ana))
assert ode_err < 1e-11, f"ODE error too large: {ode_err}"
assert phi_err < 1e-13, f"Phi_dep error too large: {phi_err}"
# Check asymptotic cadence-saturation limit dt/tau_0 -> infinity:
# k_init = k_inst * (tau_0 / (2*dt)) * [1 - (1 + dt/tau_0)^-2] -> L / (2 * vA0 * dt)
k_sat_lim = L_ode / (2.0 * vA0_ode * (1000.0 * tau0_ode))
k_init_1000 = ((B0_ode**2 - (B0_ode / 1001.0)**2) / (8.0 * np.pi * 1000.0 * tau0_ode)) / Q0_scale(B0_ode, n0_ode, L_ode)
assert np.isclose(k_init_1000 / k_sat_lim, 1.0 - 1.0 / 1001.0**2, rtol=1e-12)
print(f"  [PASS] Reservoir ODE verified: max rel err = {ode_err:.2e}, Phi_dep err = {phi_err:.2e}")
for fr_val in [0.50, 0.75, 0.80, 0.85, 0.90]:
    pv = phi_dep(fr_val)
    print(f"    f_r = {fr_val:.2f} => Phi_dep = {pv:.4f} (depletion factor 1/Phi_dep = {1.0/pv:.2f}x)")

# 1D. Verify exact four-factor observational mapping identity
B_r_id, bg_id = 350.0, 1.8
B_tot_id = B_r_id * np.sqrt(1.0 + bg_id**2)
n_up_id, n_obs_id = 1.0e10, 6.0e10
V_rel_id, L_rel_id = 1.5e27, 1.14e9
V_obs_id, L_obs_id = 9.0e27, 2.08e9
f_r_id, k_true_id = 0.80, 0.030
# True averaged power in V_obs: P_tot = k_true * Q0(Br, n_up, L_rel) * Phi_dep(f_r) * V_rel
Q_obs_id = (k_true_id * Q0_scale(B_r_id, n_up_id, L_rel_id) * phi_dep(f_r_id) * V_rel_id) / V_obs_id
k_app_direct = Q_obs_id / Q0_scale(B_tot_id, n_obs_id, L_obs_id)
k_app_formula = (k_true_id
                 * (1.0 + bg_id**2)**(-1.5)
                 * np.sqrt(n_obs_id / n_up_id)
                 * ((V_rel_id / V_obs_id) * (L_obs_id / L_rel_id))
                 * phi_dep(f_r_id))
assert np.isclose(k_app_direct, k_app_formula, rtol=1e-14)
print("  [PASS] Exact four-factor observational mapping verified to 1e-14")

# =============================================================================
# MODULE 2: DIRECT EOVSA CORONAL MAGNETOGRAPHY & RCS INFLOW (MONTE CARLO)
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 2: DIRECT EOVSA CORONAL MAGNETOGRAPHY & RCS INFLOW (N_MC = 100,000)")
print("=" * 78)

rng = np.random.default_rng(202607887)
N_MC = 100_000

def lognorm_mc(med, fac, n=N_MC):
    return med * np.exp(rng.normal(0.0, np.log(fac), size=n))

def truncnorm_mc(mean, sd, lo, hi, n=N_MC):
    return np.clip(rng.normal(mean, sd, size=n), lo, hi)

mu_mc = truncnorm_mc(1.2, 0.08, 1.0, 1.4)
eta_mc = truncnorm_mc(0.85, 0.04, 0.75, 0.95)

# --- 2.1 SOL2017-09-10 X8.2 (Fleishman+ 2020 Science + 2022 Nature + Chen+ 2020 NatAst) ---
# White-box cusp (Science 2020 Fig. 3B): w_B drops 2.0e4 -> 3.0e3 erg/cm^3 (B_rms 710 -> 275 G,
# ~80% energy loss in ~90 s, Q_mag ~ 200 erg/cm^3/s); ROI1 exact V = 1.67e27 cm^3 (L = 11.86 Mm, Nature 2022);
# nominal Science box V = 1e28 cm^3 (L = 20 Mm); n_tot ~ 1.0e10 cm^-3 (Nature 2022).
B0_17 = truncnorm_mc(710.0, 40.0, 580.0, 840.0)
Bs_17 = truncnorm_mc(240.0, 35.0, 130.0, 340.0)
Br0_17 = np.sqrt(np.maximum(B0_17**2 - Bs_17**2, 200.0**2))
Q_17_box = lognorm_mc(200.0, 1.25)
fr_17_box = truncnorm_mc(0.80, 0.05, 0.65, 0.92)
n_17_up = lognorm_mc(1.0e10, 1.5)
L_17_roi1 = truncnorm_mc(11.86e8, 1.5e8, 8.0e8, 16.0e8)
L_17_nom = truncnorm_mc(20.0e8, 3.0e8, 12.0e8, 28.0e8)

k_17_roi1_init = Q_17_box / Q0_scale(Br0_17, n_17_up, L_17_roi1, mu_mc)
k_17_roi1_inst = k_17_roi1_init / phi_dep(fr_17_box)
k_17_nom_init  = Q_17_box / Q0_scale(Br0_17, n_17_up, L_17_nom, mu_mc)
k_17_nom_inst  = k_17_nom_init / phi_dep(fr_17_box)

# Loc 1 (Science 2020 Fig. 2): B drops 600 -> 200 G in 60 s (B_steady ~ 180 G)
B0_l1 = truncnorm_mc(600.0, 35.0, 500.0, 720.0)
Bf_l1 = truncnorm_mc(200.0, 25.0, 140.0, 260.0)
Bs_l1 = np.minimum(truncnorm_mc(170.0, 25.0, 100.0, 230.0), Bf_l1 - 15.0)
dt_l1 = truncnorm_mc(60.0, 8.0, 40.0, 85.0)
Q_l1 = (B0_l1**2 - Bf_l1**2) / (8.0 * np.pi * dt_l1)
Br0_l1 = np.sqrt(B0_l1**2 - Bs_l1**2)
Brf_l1 = np.sqrt(np.maximum(Bf_l1**2 - Bs_l1**2, 20.0**2))
fr_l1 = np.clip(1.0 - (Brf_l1 / Br0_l1)**2, 0.50, 0.95)
k_l1_init = Q_l1 / Q0_scale(Br0_l1, n_17_up, L_17_roi1, mu_mc)
k_l1_inst = k_l1_init / phi_dep(fr_l1)

# Loc 2 (Science 2020 Fig. 2): B drops 900 -> 250 G in 120 s (B_steady ~ 210 G)
B0_l2 = truncnorm_mc(900.0, 50.0, 750.0, 1050.0)
Bf_l2 = truncnorm_mc(250.0, 30.0, 180.0, 330.0)
Bs_l2 = np.minimum(truncnorm_mc(210.0, 30.0, 120.0, 290.0), Bf_l2 - 15.0)
dt_l2 = truncnorm_mc(120.0, 15.0, 80.0, 160.0)
Q_l2 = (B0_l2**2 - Bf_l2**2) / (8.0 * np.pi * dt_l2)
Br0_l2 = np.sqrt(B0_l2**2 - Bs_l2**2)
Brf_l2 = np.sqrt(np.maximum(Bf_l2**2 - Bs_l2**2, 20.0**2))
fr_l2 = np.clip(1.0 - (Brf_l2 / Br0_l2)**2, 0.50, 0.95)
k_l2_init = Q_l2 / Q0_scale(Br0_l2, n_17_up, L_17_nom, mu_mc)
k_l2_inst = k_l2_init / phi_dep(fr_l2)

# Chen et al. (2020 NatAst arXiv:2005.12757) RCS X-point direct inflow:
# B = 400 +/- 40 G (300-500 G), B_z/B = 0.30 +/- 0.08 (best MHD match; upper bound 0.60),
# v_x = 120 +/- 25 km/s (AIA 171 A inflow), n_e ~ 1e10 cm^-3, A_2side = 2*l_y*l_z = 8e18 cm^2.
B_chen = truncnorm_mc(400.0, 40.0, 280.0, 520.0)
bz_frac_chen = truncnorm_mc(0.30, 0.08, 0.05, 0.55)
Br_chen = B_chen * np.sqrt(1.0 - bz_frac_chen**2)
v_in_chen = truncnorm_mc(120e5, 25e5, 60e5, 200e5)
n_chen = lognorm_mc(1.0e10, 1.5)
vAr_chen = v_alfven(Br_chen, n_chen, mu_mc)
R_chen = v_in_chen / vAr_chen
k_chen_G1 = 2.0 * eta_mc * R_chen
# Total converted Poynting power across two-sided RCS area 2*l_y*l_z = 8e18 cm^2:
P_chen = eta_mc * 8.0e18 * (Br_chen**2 / (4.0 * np.pi)) * v_in_chen
Q_chen_box = P_chen / (20.0e8)**3

# --- 2.2 SOL2022-10-02 X1.1 (Fleishman, Kaltman & Yu 2026 ApJ arXiv:2602.05024) ---
# ROI3 median (Fig. 4 right): B drops 670 -> 280 G over 68 s (20:20:32 -> 20:21:40 UT),
# steady plateau B_steady = 220 +/- 25 G; text reports initial |dB/dt|_0 = 10 +/- 2 G/s,
# slowing to ~2 G/s after ~60 s. W_B ~ 1.5e31 erg (ROI3, V~9.1e26, L=9.7 Mm; GX Loop 3 V=6.72e26, L=8.8 Mm),
# W_B ~ 3.0e31 erg (ROI2 ALT, V~1.82e27, L=12.2 Mm; GX Loop 1 V=1.31e27, L=10.9 Mm).
# Density: n_nth = (1-2)e10 cm^-3, n_th <= 3e10, GX Loop 1/3 n_tot = 7.3-7.6e9 => n_up ~ 1.5e10 (fac 1.5).
B0_22 = truncnorm_mc(670.0, 45.0, 540.0, 800.0)
Bf_22 = truncnorm_mc(280.0, 30.0, 210.0, 360.0)
Bs_22 = np.minimum(truncnorm_mc(220.0, 25.0, 150.0, 285.0), Bf_22 - 15.0)
dt_22 = truncnorm_mc(68.0, 8.0, 45.0, 95.0)
Q_22_med = (B0_22**2 - Bf_22**2) / (8.0 * np.pi * dt_22)
Br0_22 = np.sqrt(B0_22**2 - Bs_22**2)
Brf_22 = np.sqrt(np.maximum(Bf_22**2 - Bs_22**2, 20.0**2))
fr_22 = np.clip(1.0 - (Brf_22 / Br0_22)**2, 0.50, 0.96)
n_22_up = lognorm_mc(1.5e10, 1.5)
L_22_r3 = truncnorm_mc(9.7e8, 1.3e8, 6.5e8, 13.5e8)
L_22_r2 = truncnorm_mc(12.2e8, 1.6e8, 8.5e8, 16.5e8)

k_22_r3_init = Q_22_med / Q0_scale(Br0_22, n_22_up, L_22_r3, mu_mc)
k_22_r3_inst = k_22_r3_init / phi_dep(fr_22)
k_22_r2_inst = (Q_22_med / Q0_scale(Br0_22, n_22_up, L_22_r2, mu_mc)) / phi_dep(fr_22)

# Direct t=0 tangent in ROI3 (zero depletion bias): |dB/dt|_0 = 10 +/- 2 G/s
dBdt0_22 = truncnorm_mc(10.0, 2.0, 5.0, 16.0)
Q_22_t0 = (B0_22 * dBdt0_22) / (4.0 * np.pi)
k_22_r3_t0 = Q_22_t0 / Q0_scale(Br0_22, n_22_up, L_22_r3, mu_mc)
# Zero-free-parameter hyperbolic ODE prediction of |dB/dt| at t = 60 s:
tau0_22 = L_22_r3 / (k_22_r3_t0 * v_alfven(Br0_22, n_22_up, mu_mc))
Br_60_22 = Br0_22 / (1.0 + 60.0 / tau0_22)
B_60_22 = np.sqrt(Bs_22**2 + Br_60_22**2)
dBdt_60_22 = (Br_60_22**3) / (B_60_22 * Br0_22 * tau0_22)

# Single pixel [20,15] in ROI3 (Fig. 4 middle): 900 -> 310 G over 52 s (20:20:24 -> 20:21:16 UT),
# steady plateau B_steady = 200 +/- 20 G.
B0_22p = truncnorm_mc(900.0, 45.0, 770.0, 1030.0)
Bf_22p = truncnorm_mc(310.0, 25.0, 240.0, 380.0)
Bs_22p = np.minimum(truncnorm_mc(200.0, 20.0, 140.0, 260.0), Bf_22p - 20.0)
dt_22p = truncnorm_mc(52.0, 6.0, 36.0, 70.0)
Q_22p = (B0_22p**2 - Bf_22p**2) / (8.0 * np.pi * dt_22p)
Br0_22p = np.sqrt(B0_22p**2 - Bs_22p**2)
Brf_22p = np.sqrt(np.maximum(Bf_22p**2 - Bs_22p**2, 20.0**2))
fr_22p = np.clip(1.0 - (Brf_22p / Br0_22p)**2, 0.55, 0.96)
k_22p_init = Q_22p / Q0_scale(Br0_22p, n_22_up, L_22_r3, mu_mc)
k_22p_inst = k_22p_init / phi_dep(fr_22p)

# --- 2.3 SOL2021-05-07 M3.9 (Kaltman, Yu, Fleishman & Ryan 2026 A&A arXiv:2602.11853) ---
# (a) 30-s localized impulsive pixel decay: 700 -> 470 G in 30 s (dB/dt ~ -7 G/s);
#     V_SXR = (2-5)e27 cm^3 => L = 12.6-17.1 Mm; n_th = 5e10 cm^-3 (dense loop),
#     secondary/upstream coronal component 10x more tenuous (~5e9-1e10 cm^-3).
B0_21 = truncnorm_mc(700.0, 40.0, 580.0, 820.0)
Bf_21 = truncnorm_mc(470.0, 35.0, 380.0, 560.0)
dt_21 = truncnorm_mc(30.0, 5.0, 18.0, 45.0)
Q_21_pix = (B0_21**2 - Bf_21**2) / (8.0 * np.pi * dt_21)
Bs_21 = rng.uniform(150.0, 420.0, size=N_MC)
Br0_21 = np.sqrt(np.maximum(B0_21**2 - Bs_21**2, B0_21**2 - Bf_21**2))
Brf_21 = np.sqrt(np.maximum(Bf_21**2 - Bs_21**2, 50.0**2))
fr_21 = np.clip(1.0 - (Brf_21 / Br0_21)**2, 0.30, 0.95)
L_21 = truncnorm_mc(15.5e8, 2.0e8, 11.0e8, 20.0e8)
n_21_loc = lognorm_mc(5.0e10, 1.3)
n_21_up  = lognorm_mc(1.0e10, 1.5)
k_21_pix_loc_init = Q_21_pix / Q0_scale(Br0_21, n_21_loc, L_21, mu_mc)
k_21_pix_up_init  = Q_21_pix / Q0_scale(Br0_21, n_21_up,  L_21, mu_mc)
k_21_pix_up_inst  = k_21_pix_up_init / phi_dep(fr_21)

# (b) Full 3D SXR ROI (no net B decay): V = 5e27 cm^3 (2-5e27), B_med = 750 +/- 60 G,
#     W_th + W_nth = (0.75-1.75)e30 erg over 150-300 s -> non-circular k_tot bound!
V_21_full = truncnorm_mc(5.0e27, 1.0e27, 2.0e27, 7.0e27)
L_21_full = V_21_full**(1.0 / 3.0)
W_21_tot = rng.uniform(0.75e30, 1.75e30, size=N_MC)
dt_21_full = rng.uniform(150.0, 300.0, size=N_MC)
Q_21_full = W_21_tot / (V_21_full * dt_21_full)
B_21_med = truncnorm_mc(750.0, 60.0, 580.0, 920.0)
k_21_full_Btot_up  = Q_21_full / Q0_scale(B_21_med, n_21_up,  L_21_full, mu_mc)
k_21_full_Btot_loc = Q_21_full / Q0_scale(B_21_med, n_21_loc, L_21_full, mu_mc)

# --- 2.4 SOL2017-09-07 C4.5 Confined Cold Flare (Fleishman+ 2025 ApJ arXiv:2506.15501) ---
# Exact published inputs: V_ROI = 6e26 cm^3 (L = 8.43 Mm); B = 550 +/- 40 G (no decay within sigma_B~100 G,
# Delta W_B <= 2.5e29 erg); W_th^AIA = 5.3e28 erg, W_nth > 2.4e28 erg; main spike tau = 8-20 s (burst 60 s);
# GX 3D model Loop 1/2 n_th = (1.43-2.78)e10 cm^-3 => adopt n_up = 1.5e10 (fac 1.5).
B_c45 = truncnorm_mc(550.0, 40.0, 430.0, 670.0)
V_c45 = truncnorm_mc(6.0e26, 1.2e26, 3.0e26, 9.0e26)
L_c45 = V_c45**(1.0 / 3.0)
n_c45_up = lognorm_mc(1.5e10, 1.5)
W_c45_ener = rng.uniform(2.4e28, 5.3e28, size=N_MC)
Q_c45_8s  = W_c45_ener / (V_c45 * rng.uniform(8.0, 20.0, size=N_MC))
Q_c45_60s = W_c45_ener / (V_c45 * 60.0)
Q_c45_UL_8s  = 2.5e29 / (V_c45 * 8.0)
Q_c45_UL_60s = 2.5e29 / (V_c45 * 60.0)
k_c45_Btot_spike = Q_c45_8s     / Q0_scale(B_c45, n_c45_up, L_c45, mu_mc)
k_c45_Btot_burst = Q_c45_60s    / Q0_scale(B_c45, n_c45_up, L_c45, mu_mc)
k_c45_UL_spike   = Q_c45_UL_8s  / Q0_scale(B_c45, n_c45_up, L_c45, mu_mc)
k_c45_UL_burst   = Q_c45_UL_60s / Q0_scale(B_c45, n_c45_up, L_c45, mu_mc)

mc_rows = [
    ("SOL2017-09-10 X8.2 Cusp ROI1 (init)",          k_17_roi1_init),
    ("SOL2017-09-10 X8.2 Cusp ROI1 (inst/depl)",     k_17_roi1_inst),
    ("SOL2017-09-10 X8.2 Cusp Nom20 (init)",         k_17_nom_init),
    ("SOL2017-09-10 X8.2 Cusp Nom20 (inst/depl)",    k_17_nom_inst),
    ("SOL2017-09-10 X8.2 Loc1 (inst/depl)",          k_l1_inst),
    ("SOL2017-09-10 X8.2 Loc2 (inst/depl)",          k_l2_inst),
    ("SOL2017-09-10 X8.2 RCS X-pt (Chen+20, G=1)",   k_chen_G1),
    ("SOL2022-10-02 X1.1 ROI3 med (init)",           k_22_r3_init),
    ("SOL2022-10-02 X1.1 ROI3 med (inst/depl)",      k_22_r3_inst),
    ("SOL2022-10-02 X1.1 ROI3 med (t=0 tangent)",    k_22_r3_t0),
    ("SOL2022-10-02 X1.1 Pix [20,15] (inst/depl)",   k_22p_inst),
    ("SOL2022-10-02 X1.1 ROI2 ALT (inst/depl)",      k_22_r2_inst),
    ("SOL2021-05-07 M3.9 Pix 30s (n_loc, init)",     k_21_pix_loc_init),
    ("SOL2021-05-07 M3.9 Pix 30s (n_up, init)",      k_21_pix_up_init),
    ("SOL2021-05-07 M3.9 Pix 30s (n_up, inst)",      k_21_pix_up_inst),
    ("SOL2021-05-07 M3.9 Full SXR (B_tot, n_up)",    k_21_full_Btot_up),
    ("SOL2021-05-07 M3.9 Full SXR (B_tot, n_loc)",   k_21_full_Btot_loc),
    ("SOL2017-09-07 C4.5 Confined (B_tot, 8-20s)",   k_c45_Btot_spike),
    ("SOL2017-09-07 C4.5 Confined (B_tot, 60s)",     k_c45_Btot_burst),
    ("SOL2017-09-07 C4.5 Confined (1s UL, 8s)",      k_c45_UL_spike),
    ("SOL2017-09-07 C4.5 Confined (1s UL, 60s)",     k_c45_UL_burst),
]

print(f"  {'Diagnostic':44s} | {'Median':>9s} | {'68% CI':>19s} | {'90% CI':>19s}")
print("  " + "-" * 100)
mc_stats = {}
for name, arr in mc_rows:
    st = summarize(arr)
    mc_stats[name] = st
    fmt = ".5f" if st['p50'] < 0.002 else ".4f"
    print(f"  {name:44s} | {st['p50']:9{fmt}} | [{st['p16']:8{fmt}}, {st['p84']:8{fmt}}] | [{st['p5']:8{fmt}}, {st['p95']:8{fmt}}]")

# Pooled eruptive X-class active-cusp core (4 primary spatially resolved cusp/RCS sites):
# SOL2017-09-10 ROI1 (inst), SOL2017-09-10 RCS X-pt (G=1), SOL2022-10-02 ROI3 (inst), SOL2022-10-02 ROI2 (inst)
pooled_X_cusp = np.concatenate([k_17_roi1_inst, k_chen_G1, k_22_r3_inst, k_22_r2_inst])
st_pool = summarize(pooled_X_cusp)
# Also pooled including t=0 tangent instead of integral for ROI3 (sensitivity check):
pooled_X_t0 = np.concatenate([k_17_roi1_inst, k_chen_G1, k_22_r3_t0, k_22p_inst])
st_pool_t0 = summarize(pooled_X_t0)
# Also pooled across ALL 5 active impulsive sites (adding M3.9 30-s pixel):
pooled_all5 = np.concatenate([k_17_roi1_inst, k_chen_G1, k_22_r3_inst, k_22_r2_inst, k_21_pix_up_inst])
st_pool5 = summarize(pooled_all5)

print(f"\n  POOLED X-class eruptive cusp (4 primary sites):  median = {st_pool['p50']:.4f}, 68% CI = [{st_pool['p16']:.4f}, {st_pool['p84']:.4f}], 90% CI = [{st_pool['p5']:.4f}, {st_pool['p95']:.4f}]")
print(f"    P(k_inst >= 0.10) = {np.mean(pooled_X_cusp >= 0.10)*100:.2f}%, P(0.01 <= k_inst <= 0.06) = {np.mean((pooled_X_cusp >= 0.01) & (pooled_X_cusp <= 0.06))*100:.1f}%")
print(f"  POOLED X-class sensitivity (using t=0 tangent):  median = {st_pool_t0['p50']:.4f}, 68% CI = [{st_pool_t0['p16']:.4f}, {st_pool_t0['p84']:.4f}], 90% CI = [{st_pool_t0['p5']:.4f}, {st_pool_t0['p95']:.4f}]")
print(f"  POOLED 5 active impulsive sites (X8.2+X1.1+M3.9): median = {st_pool5['p50']:.4f}, 68% CI = [{st_pool5['p16']:.4f}, {st_pool5['p84']:.4f}], 90% CI = [{st_pool5['p5']:.4f}, {st_pool5['p95']:.4f}]")

st_dB60 = summarize(dBdt_60_22)
st_Rchen = summarize(R_chen)
st_Pchen = summarize(P_chen)
print(f"  Hyperbolic ODE zero-parameter check on SOL2022-10-02 |dB/dt|(60s): {st_dB60['p50']:.2f} [{st_dB60['p16']:.2f}, {st_dB60['p84']:.2f}] G/s (observed: ~2 G/s)")
print(f"  Chen+2020 RCS X-point: R_rec = {st_Rchen['p50']:.4f} [{st_Rchen['p16']:.4f}, {st_Rchen['p84']:.4f}], P_in = {st_Pchen['p50']:.2e} erg/s, Q_box = {np.median(Q_chen_box):.1f} erg/cm^3/s")

# Assertions on Module 2 key bounds
assert 0.010 < st_pool['p50'] < 0.050
assert st_pool['p95'] < 0.10
assert mc_stats["SOL2021-05-07 M3.9 Full SXR (B_tot, n_up)"]['p95'] < 1e-4
assert mc_stats["SOL2017-09-07 C4.5 Confined (1s UL, 8s)"]['p95'] < 0.005
assert 1.5 < st_dB60['p50'] < 3.0

# Complementary non-EOVSA direct EUV/SXR inflow benchmarks (k_inst = 2*eta*M_A for G=1, eta=0.85):
print("\n  Complementary direct EUV/SXR inflow benchmarks (G=1, eta_conv=0.85):")
for label, ma_lo, ma_hi in [
    ("Takasao+2012 (SOL2010-08-18 C4.5 eruptive)", 0.055, 0.20),
    ("Tsuneta 1996 (Yohkoh/SXT candle-light)",     0.070, 0.070),
    ("Yokoyama+2001 (SOHO/EIT inflow)",            0.001, 0.030),
    ("Isobe+2002 (SOHO/EIT inflow)",               0.001, 0.010),
]:
    print(f"    {label:44s}: M_A = {ma_lo:.3f}..{ma_hi:.3f} => k_inst = {1.7*ma_lo:.4f}..{1.7*ma_hi:.4f}")

# =============================================================================
# MODULE 3: ASCHWANDEN MULTI-FLARE CATALOG (172 FLARES + 14 MATCHED + PAPER X)
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 3: ASCHWANDEN MULTI-FLARE CATALOG (N=172, N=14 MATCHED, PAPER X)")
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

# Verbatim matched flares from Aschwanden et al. (2015, ApJ 802, 53; arXiv:1502.05941 Tables 1-2):
# Dict id -> (L_th[Mm], T_p[MK], T_w[MK], log10_ne[cm^-3], log10_EM[cm^-3], E_th[1e30])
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

# Verbatim Table 4 from Aschwanden, Xu & Jing (2014; arXiv:1410.8013): 11 X-class COR vs PHOT NLFFF
# Tuple: (id, GOES, Ep_ratio, Ef_ratio, Ed_ratio_or_None)
PAPER1_T4 = [
    (12,  'X2.2', 0.94, 5.16, 0.88),
    (37,  'X1.5', 0.91, 1.21, 0.28),
    (66,  'X2.1', 0.64, 3.22, 0.37),
    (67,  'X1.8', 1.04, 0.85, 1.10),
    (147, 'X5.4', 1.22, 5.61, 1.27),
    (148, 'X5.4', 1.19, 6.64, None),
    (220, 'X1.4', 1.01, 1.12, 0.09),
    (344, 'X3.3', 1.61, 6.64, 0.32),
    (349, 'X1.1', 0.62, 1.37, 0.29),
    (351, 'X1.1', 0.85, 2.25, 0.22),
    (384, 'X1.2', 1.57, 1.83, 0.56),
]

assert len(PAPER1_T3) == 172
assert len(PAPER2_MATCHED) == 14

Ep = np.array([r[2] for r in PAPER1_T3]) * 1e30
Ef = np.array([r[3] for r in PAPER1_T3]) * 1e30
Ed = np.array([r[5] for r in PAPER1_T3]) * 1e30
Pd_s = np.array([r[7] for r in PAPER1_T3]) * 1e30 / 720.0 # 0.2 hr = 720 s
L_cm = np.array([r[9] for r in PAPER1_T3]) * 1e8
T_s  = np.array([r[11] for r in PAPER1_T3]) * 3600.0
is_X = np.array([r[1].startswith('X') for r in PAPER1_T3])
assert is_X.sum() == 11 and (~is_X).sum() == 161

Bf_L3 = np.sqrt(8.0 * np.pi * Ef / L_cm**3)
Bp_L3 = np.sqrt(8.0 * np.pi * Ep / L_cm**3)
Q_mean = Ed / (L_cm**3 * T_s)
Q_peak = Pd_s / (L_cm**3)

n_up_ref = 1.0e10
vAr_172 = v_alfven(Bf_L3, n_up_ref, MU_COR)
Q0_172  = Q0_scale(Bf_L3, n_up_ref, L_cm, MU_COR)
k_mean_172 = Q_mean / Q0_172
k_peak_172 = Q_peak / Q0_172
k_sat_720  = L_cm / (2.0 * vAr_172 * 720.0)
k_sat_T    = L_cm / (2.0 * vAr_172 * T_s)

# Scaling regression Q_peak vs Q0 and Q_mean vs Q0
reg_Qp = stats.linregress(np.log10(Q0_172), np.log10(Q_peak))
reg_Qm = stats.linregress(np.log10(Q0_172), np.log10(Q_mean))
# Cadence saturation test: k_peak vs k_sat(720s) and k_mean vs k_sat(T)
reg_sat720 = stats.linregress(np.log10(k_sat_720), np.log10(k_peak_172))
reg_satT   = stats.linregress(np.log10(k_sat_T),   np.log10(k_mean_172))
sp_sat720  = stats.spearmanr(k_sat_720, k_peak_172)
sp_satT    = stats.spearmanr(k_sat_T,   k_mean_172)

print(f"  Paper I Table 3 (N=172; 161 M-class, 11 X-class):")
print(f"    Medians: Ef={np.median(Ef)/1e30:.1f}e30, Ed={np.median(Ed)/1e30:.1f}e30, L={np.median(L_cm)/1e8:.1f} Mm, T={np.median(T_s):.0f} s")
print(f"    Self-consistent Bf(L^3) median = {np.median(Bf_L3):.1f} G (IQR {np.percentile(Bf_L3,25):.1f}..{np.percentile(Bf_L3,75):.1f} G); Bp(L^3) median = {np.median(Bp_L3):.1f} G")
print(f"    At n_up = 1e10 cm^-3 (mu=1.2):")
print(f"      k_peak (720s): median = {np.median(k_peak_172):.4f}, IQR = [{np.percentile(k_peak_172,25):.4f}, {np.percentile(k_peak_172,75):.4f}], 10-90% = [{np.percentile(k_peak_172,10):.4f}, {np.percentile(k_peak_172,90):.4f}]")
print(f"      k_mean (T):    median = {np.median(k_mean_172):.4f}, IQR = [{np.percentile(k_mean_172,25):.4f}, {np.percentile(k_mean_172,75):.4f}], 10-90% = [{np.percentile(k_mean_172,10):.4f}, {np.percentile(k_mean_172,90):.4f}]")
print(f"    Power-law scaling Q_peak ~ Q0^alpha: alpha = {reg_Qp.slope:.3f} +/- {reg_Qp.stderr:.3f}, r = {reg_Qp.rvalue:.3f} (p = {reg_Qp.pvalue:.2e})")
print(f"    Power-law scaling Q_mean ~ Q0^alpha: alpha = {reg_Qm.slope:.3f} +/- {reg_Qm.stderr:.3f}, r = {reg_Qm.rvalue:.3f} (p = {reg_Qm.pvalue:.2e})")
print(f"    CADENCE SATURATION TEST:")
print(f"      k_peak vs k_sat(720s)=L/(2 v_Ar 720s): slope = {reg_sat720.slope:.3f} +/- {reg_sat720.stderr:.3f}, r = {reg_sat720.rvalue:.3f} (p = {reg_sat720.pvalue:.2e}), rho_S = {sp_sat720.statistic:.3f}")
print(f"      Median ratio k_peak/k_sat(720s) = P_diss/E_free = {np.median(k_peak_172/k_sat_720):.3f} (IQR {np.percentile(k_peak_172/k_sat_720,25):.3f}..{np.percentile(k_peak_172/k_sat_720,75):.3f})")
print(f"      k_mean vs k_sat(T)=L/(2 v_Ar T):       slope = {reg_satT.slope:.3f} +/- {reg_satT.stderr:.3f}, r = {reg_satT.rvalue:.3f} (p = {reg_satT.pvalue:.2e}), rho_S = {sp_satT.statistic:.3f}")
print(f"      Median ratio k_mean/k_sat(T) = E_diss/E_free    = {np.median(k_mean_172/k_sat_T):.3f} (IQR {np.percentile(k_mean_172/k_sat_T,25):.3f}..{np.percentile(k_mean_172/k_sat_T,75):.3f})")

assert reg_sat720.rvalue > 0.85 and reg_satT.rvalue > 0.90
assert 0.30 < reg_Qp.slope < 0.50

# M-class vs X-class stratification
for label, m in [("M-class (N=161)", ~is_X), ("X-class (N=11) ", is_X)]:
    print(f"    {label}: L_med={np.median(L_cm[m])/1e8:.1f} Mm, Bf_med={np.median(Bf_L3[m]):.1f} G, "
          f"Q_peak_med={np.median(Q_peak[m]):.2f} erg/cm3/s, k_peak_med={np.median(k_peak_172[m]):.4f}")

# 14 density-matched flares (Paper I cap Paper II)
k14_dem, k14_up = [], []
for r in PAPER1_T3:
    if r[0] in PAPER2_MATCHED:
        Lth_i, Tp_i, Tw_i, lne_i, lEM_i, Eth_i = PAPER2_MATCHED[r[0]]
        Lm_cm = r[9] * 1e8
        Bf_i = np.sqrt(8.0 * np.pi * r[3] * 1e30 / Lm_cm**3)
        Qp_i = (r[7] * 1e30 / 720.0) / Lm_cm**3
        k14_dem.append(Qp_i / Q0_scale(Bf_i, 10.0**lne_i, Lm_cm, MU_COR))
        k14_up.append(Qp_i / Q0_scale(Bf_i, 1.0e10, Lm_cm, MU_COR))
k14_dem, k14_up = np.array(k14_dem), np.array(k14_up)
print(f"  14 density-matched flares (Paper I cap Paper II):")
print(f"    k_peak(n_DEM):  median = {np.median(k14_dem):.4f} (IQR {np.percentile(k14_dem,25):.4f}..{np.percentile(k14_dem,75):.4f})")
print(f"    k_peak(n=1e10): median = {np.median(k14_up):.4f} (IQR {np.percentile(k14_up,25):.4f}..{np.percentile(k14_up,75):.4f})")

# COR-NLFFF vs PHOT-NLFFF systematic sensitivity (Paper I Table 4, 10 events with Ed_ratio)
k_shift_phot_cor = np.array([ed_r / (ef_r**1.5) for (_, _, _, ef_r, ed_r) in PAPER1_T4 if ed_r is not None])
print(f"  Paper I Table 4 (PHOT-NLFFF / COR-NLFFF on 10 X-class flares):")
print(f"    k_PHOT / k_COR = (Ed_PHOT/Ed_COR)/(Ef_PHOT/Ef_COR)^(3/2): median = {np.median(k_shift_phot_cor):.4f} (range {np.min(k_shift_phot_cor):.4f}..{np.max(k_shift_phot_cor):.4f})")

# Exact 5-step algebraic decomposition of Aschwanden Paper X (2020) Table 1 medians
Ef_X, Ed_X, Bnp_X, Bf_X, L_X, ne_X, tau_X = 64e30, 110e30, 240.0, 70.0, 34e8, 9e10, 900.0
vA_X_p = v_alfven(Bnp_X, ne_X, mu=1.0)
MA_X_MR2 = (4.0 * np.pi * Ed_X) / (Bf_X**2 * L_X**2 * vA_X_p * tau_X)
f1_field = Bnp_X / Bf_X
f2_dens  = np.sqrt(1.0e10 / ne_X)
f3_mu    = np.sqrt(MU_COR / 1.0)
Bf_X_L3  = np.sqrt(8.0 * np.pi * Ef_X / L_X**3)
gamma_V  = (Bf_X_L3 / Bf_X)**2
f4_vol   = gamma_V**(-1.5)
k_X_step1 = MA_X_MR2 * f1_field
k_X_step2 = k_X_step1 * f2_dens
k_X_step3 = k_X_step2 * f3_mu
k_X_step4 = k_X_step3 * f4_vol
assert np.isclose(k_X_step4, (Ed_X / (L_X**3 * tau_X)) / Q0_scale(Bf_X_L3, 1.0e10, L_X, MU_COR), rtol=1e-13)
print(f"\n  EXACT 5-STEP DECOMPOSITION OF ASCHWANDEN PAPER X (2020) M_A = 0.10:")
print(f"    Paper X MR2 at Table 1 medians: v_A(Bnp=240,n=9e10,mu=1)={vA_X_p/1e5:.0f} km/s, M_A = {MA_X_MR2:.4f}")
print(f"    (1) v_A(B_np=240) -> v_Ar(B_f=70):   x {f1_field:.3f}  => k = {k_X_step1:.4f}  [exceeds Liu+ bound {k_max_eta100:.4f}!]")
print(f"    (2) n_DEM=9e10 -> n_up=1e10:         x {f2_dens:.3f}  => k = {k_X_step2:.4f}")
print(f"    (3) mu_i = 1.0 -> 1.2:               x {f3_mu:.3f}  => k = {k_X_step3:.4f}")
print(f"    (4) Box B_f=70G -> L^3 B_f={Bf_X_L3:.1f}G (V_box/L^3={gamma_V:.2f}): x {f4_vol:.4f} => k_mean = {k_X_step4:.4f}")
print(f"    (5) GOES tau_f=900s -> impulsive tau_imp=90..300s (x3..10): => k_inst = {k_X_step4*3:.4f}..{k_X_step4*10:.4f}")
assert k_X_step1 > k_max_eta100

# =============================================================================
# MODULE 4: NON-CIRCULAR SCALING TEST & QUANTITATIVE REGIME BOUNDARIES
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 4: NON-CIRCULAR SCALING TEST & QUANTITATIVE REGIME BOUNDARIES")
print("=" * 78)

# 4A. Non-circular active-reconnection benchmark (5 independent direct EOVSA/RCS sites where B_r is measured directly):
# (name, Q_inst [erg/cm3/s], B_tot [G], B_r [G], n_up [cm^-3], L [cm])
active_sites = [
    ("SOL2017-09-10 X8.2 Cusp ROI1", 200.0 / phi_dep(0.80), 710.0, np.sqrt(710**2-240**2), 1.0e10, 11.86e8),
    ("SOL2017-09-10 X8.2 RCS X-pt",  2.0*0.85*(381.6**2/(4*np.pi))*(120e5/20e8), 400.0, 381.6, 1.0e10, 20.00e8),
    ("SOL2022-10-02 X1.1 ROI3 t=0",  (670.0*10.0)/(4*np.pi), 670.0, np.sqrt(670**2-220**2), 1.5e10,  9.70e8),
    ("SOL2022-10-02 X1.1 Pix 20,15", ((900**2-310**2)/(8*np.pi*52.0))/phi_dep(1-(310**2-200**2)/(900**2-200**2)), 900.0, np.sqrt(900**2-200**2), 1.5e10, 9.70e8),
    ("SOL2021-05-07 M3.9 Pix 30s",   ((700**2-470**2)/(8*np.pi*30.0))/phi_dep(1-(470**2-300**2)/(700**2-300**2)), 700.0, np.sqrt(700**2-300**2), 1.0e10, 15.50e8),
]
Q_act   = np.array([s[1] for s in active_sites])
Q0_actR = np.array([Q0_scale(s[3], s[4], s[5], MU_COR) for s in active_sites])
Q0_actT = np.array([Q0_scale(s[2], s[4], s[5], MU_COR) for s in active_sites])
k_actR  = Q_act / Q0_actR
k_actT  = Q_act / Q0_actT
reg_act = stats.linregress(np.log10(Q0_actR), np.log10(Q_act))
print("  5 independent non-circular active EOVSA/RCS sites:")
for s, q, q0r, kr in zip(active_sites, Q_act, Q0_actR, k_actR):
    bg_s = np.sqrt(max((s[2]/s[3])**2 - 1.0, 0.0))
    print(f"    {s[0]:30s}: Q_inst={q:7.1f}, Q0(Br)={q0r:9.1f}, k_inst={kr:.4f}, b_g={bg_s:.2f}")
print(f"    log10(k_inst) mean={np.mean(np.log10(k_actR)):.3f} (geom mean k={10**np.mean(np.log10(k_actR)):.4f}), scatter={np.std(np.log10(k_actR)):.3f} dex")
print(f"    OLS Q_inst ~ Q0(Br)^alpha (5 non-overlapping active sites): alpha = {reg_act.slope:.3f} +/- {reg_act.stderr:.3f}, r = {reg_act.rvalue:.3f} (p={reg_act.pvalue:.4f})")

# Robustness check across all 7 active sites (adding Loc 1 & Loc 2 of SOL2017-09-10)
sites7 = [
    ("SOL2017-09-10 ROI1",   200.0 / phi_dep(0.80), np.sqrt(710**2 - 240**2), 1.0e10, 11.86e8),
    ("SOL2017-09-10 Loc1",   ((600**2 - 200**2) / (8*np.pi*60.0)) / phi_dep(1 - (200**2 - 170**2)/(600**2 - 170**2)), np.sqrt(600**2 - 170**2), 1.0e10, 11.86e8),
    ("SOL2017-09-10 Loc2",   ((900**2 - 250**2) / (8*np.pi*120.0)) / phi_dep(1 - (250**2 - 210**2)/(900**2 - 210**2)), np.sqrt(900**2 - 210**2), 1.0e10, 20.00e8),
    ("SOL2017-09-10 RCS",    2.0*0.85*(381.6**2 / (4*np.pi))*(120e5 / 20e8), 381.6, 1.0e10, 20.00e8),
    ("SOL2022-10-02 ROI3t0", (670.0 * 10.0) / (4*np.pi), np.sqrt(670**2 - 220**2), 1.5e10, 9.70e8),
    ("SOL2022-10-02 Pix",    ((900**2 - 310**2) / (8*np.pi*52.0)) / phi_dep(1 - (310**2 - 200**2)/(900**2 - 200**2)), np.sqrt(900**2 - 200**2), 1.5e10, 9.70e8),
    ("SOL2021-05-07 Pix",    ((700**2 - 470**2) / (8*np.pi*30.0)) / phi_dep(1 - (470**2 - 300**2)/(700**2 - 300**2)), np.sqrt(700**2 - 300**2), 1.0e10, 15.50e8),
]
Q7 = np.array([s[1] for s in sites7])
Q07 = np.array([Q0_scale(s[2], s[3], s[4], MU_COR) for s in sites7])
reg7 = stats.linregress(np.log10(Q07), np.log10(Q7))
Q7_int = Q7.copy()
Q7_int[4] = ((670**2 - 280**2) / (8*np.pi*68.0)) / phi_dep(1 - (280**2 - 220**2)/(670**2 - 220**2))
reg7_int = stats.linregress(np.log10(Q07), np.log10(Q7_int))
print(f"    OLS all 7 active sites (ROI3 t=0):  alpha = {reg7.slope:.3f} +/- {reg7.stderr:.3f}, r = {reg7.rvalue:.3f} (p={reg7.pvalue:.4f}), geom k = {10**np.mean(np.log10(Q7/Q07)):.4f}, scatter = {np.std(np.log10(Q7/Q07)):.3f} dex")
print(f"    OLS all 7 active sites (ROI3 int):  alpha = {reg7_int.slope:.3f} +/- {reg7_int.stderr:.3f}, r = {reg7_int.rvalue:.3f} (p={reg7_int.pvalue:.4f}), geom k = {10**np.mean(np.log10(Q7_int/Q07)):.4f}, scatter = {np.std(np.log10(Q7_int/Q07)):.3f} dex")
assert 0.80 < reg_act.slope < 1.20 and 0.80 < reg7.slope < 1.30
assert 0.80 < reg7_int.slope < 1.30

# 4B. Guide-field cubic dilution & Qiu et al. (2023) shear transition thresholds
bg_3x  = np.sqrt(3.0**(2.0 / 3.0) - 1.0)
bg_10x = np.sqrt(10.0**(2.0 / 3.0) - 1.0)
th_3x  = np.rad2deg(np.arctan(bg_3x))
th_10x = np.rad2deg(np.arctan(bg_10x))
print(f"\n  Guide-field cubic dilution (1 + b_g^2)^(-3/2) = cos^3(theta_shear):")
print(f"    3x suppression:  b_g = {bg_3x:.3f} (theta_shear = {th_3x:.1f} deg)")
print(f"    10x suppression: b_g = {bg_10x:.3f} (theta_shear = {th_10x:.1f} deg)")
for label, bg_v in [
    ("Chen+2020 X8.2 RCS (b_g=0.31)",             0.31),
    ("Qiu+2023 peak HXR (theta=20 deg, b_g=0.36)", np.tan(np.deg2rad(20.0))),
    ("Qiu+2023 onset    (theta=40 deg, b_g=0.84)", np.tan(np.deg2rad(40.0))),
    ("Qiu+2023 early    (theta=70 deg, b_g=2.75)", np.tan(np.deg2rad(70.0))),
]:
    dil = (1.0 + bg_v**2)**(-1.5)
    f_nt = 1.0 / np.cosh(2.4 * bg_v)**2 # Arnold+2021 / Qiu+2023 sech^2(2.4*b_g)
    print(f"    {label:44s}: cos^3={dil:.4f} ({1/dil:5.1f}x drop), sech^2(2.4 b_g)={f_nt:.4f}")

# 4C. Implied (b_g, f_V) breakdown constraints for non-decaying M3.9 full ROI & C4.5 confined cold flare
# If local active core has k_inst = 0.025, then k_tot / k_inst = (1+bg^2)^(-3/2) * f_V^(2/3)
k_core_ref = 0.025
for label, k_obs_tot in [
    ("SOL2021-05-07 M3.9 Full SXR ROI (median)", mc_stats["SOL2021-05-07 M3.9 Full SXR (B_tot, n_up)"]['p50']),
    ("SOL2017-09-07 C4.5 Confined 8-20s (median)", mc_stats["SOL2017-09-07 C4.5 Confined (B_tot, 8-20s)"]['p50']),
    ("SOL2017-09-07 C4.5 Confined 60s (median)", mc_stats["SOL2017-09-07 C4.5 Confined (B_tot, 60s)"]['p50']),
    ("SOL2017-09-07 C4.5 1s UL 8s (median)", mc_stats["SOL2017-09-07 C4.5 Confined (1s UL, 8s)"]['p50']),
]:
    ratio = k_obs_tot / k_core_ref
    bg_only = np.sqrt(max(ratio**(-2.0 / 3.0) - 1.0, 0.0))
    fV_only = ratio**(1.5) # since V_rel/V_obs * L_obs/L_rel = f_V^(2/3)
    print(f"  Breakdown {label:44s}: k_tot={k_obs_tot:.2e} => pure b_g >= {bg_only:.1f} OR pure f_V <= {fV_only:.2e}")

# 4D. Upstream plasma beta & depletion timescale tau_0 across flare regimes
print("\n  Upstream plasma beta_up = 8*pi*(2*n_up*k_B*T_up)/B_r^2 and depletion time tau_0 (k=0.025):")
for label, Br_v, n_v, T_MK, L_Mm in [
    ("Active X-class cusp (SOL2017-09-10)", 655.0, 1.0e10,  2.0, 11.9),
    ("Active X-class LT   (SOL2022-10-02)", 633.0, 1.5e10,  2.0,  9.7),
    ("RCS X-point inflow  (Chen+2020)",     382.0, 1.0e10,  2.0, 20.0),
    ("Post-flare loop edge (SOL2021-05-07)",306.0, 5.0e10, 16.0, 17.1),
    ("SOL2022-10-02 post-decay plateau",    220.0, 3.0e10, 20.0,  9.7),
]:
    p_th = 2.0 * n_v * K_B * (T_MK * 1e6) # electron + ion pressure
    beta_v = 8.0 * np.pi * p_th / (Br_v**2)
    tau0_v = (L_Mm * 1e8) / (0.025 * v_alfven(Br_v, n_v, MU_COR))
    print(f"    {label:38s}: beta_up = {beta_v:.4f}, v_Ar = {v_alfven(Br_v, n_v)/1e5:7.0f} km/s, tau_0 = {tau0_v:5.1f} s")

elapsed = time.perf_counter() - t_start
print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s")
print("=" * 78)
