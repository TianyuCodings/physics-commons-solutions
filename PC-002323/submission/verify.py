#!/usr/bin/env python3
"""
Verification script for PC-002323 (PC-2323):
Quantitative Unitarity, Quantum-Zeno, Spatial-Residence, and Symmetry Bounds
on Uniform-Width Elastic Scattering Models for the 0.39(6) ms Ultracold
40K87Rb + 87Rb Collision-Complex Lifetime Discrepancy.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network or external files.
"""

import time
import numpy as np
from scipy.integrate import quad, simpson
from scipy.optimize import brentq, curve_fit
from scipy.special import erfcx, factorial, gamma

t_start = time.perf_counter()

# ==============================================================================
# 0. Fundamental Constants (CODATA 2018) and Exact 40K87Rb + 87Rb Parameters
# ==============================================================================
hbar = 1.054571817e-34       # J s
h = 2.0 * np.pi * hbar       # J s
kB = 1.380649e-23            # J / K
u = 1.66053906660e-27        # kg
m_e = 9.1093837015e-31       # kg
a0 = 5.29177210903e-11       # m
Eh = 4.3597447222071e-18     # J
eV = 1.602176634e-19         # J
c_light = 299792458.0        # m / s
cm_inv = h * c_light * 100.0 # J per cm^-1
mu_N = 5.0507837461e-27      # J / T
mu_B = 9.2740100783e-24      # J / T
debye = 3.335640952e-30      # C m
g_grav = 9.80665             # m / s^2
t_au = hbar / Eh             # atomic unit of time (s)

# Atomic masses (IUPAC / AME)
mK = 39.96399848 * u
mRb = 86.90918053 * u
M_tot = mK + 2.0 * mRb
mu = (mK + mRb) * mRb / M_tot
mu_au = mu / m_e

# Dispersion coefficient C6 = 9010 Eh a0^6 (Croft, Kendrick & Hutson 2026, arXiv:2604.27623)
C6_au = 9010.0
C6_SI = C6_au * Eh * a0**6
beta_au = (2.0 * mu_au * C6_au) ** 0.25
abar_au = (2.0 * np.pi / gamma(0.25) ** 2) * beta_au
abar = abar_au * a0
E_beta_au = 1.0 / (2.0 * mu_au * beta_au**2)
E_bar_au = 1.0 / (2.0 * mu_au * abar_au**2)

# Nichols et al. (2022) PRX 12, 011049 (arXiv:2105.14960) experimental parameters
T = 480e-9                   # K (480 nK)
kBT = kB * T
k_th = np.sqrt(2.0 * mu * kBT) / hbar
k_th_abar = k_th * abar
k_mean_abar = (2.0 / np.sqrt(np.pi)) * k_th_abar  # <k * abar>_MB
lam_th = h / np.sqrt(2.0 * np.pi * mu * kBT)
k2_univ = 4.0 * np.pi * hbar * abar / mu          # m^3 / s (distinguishable Delta = 1)
k2_univ_cgs = k2_univ * 1e6                       # cm^3 / s

k_ma = 6.8e-11               # +/- 0.7e-11 cm^3/s (measured CW loss at 11.3 kW/cm^2, 542 G)
k_ma_err = 0.7e-11
tau_c = 0.39e-3              # +/- 0.06 ms (extracted zero-light lifetime at 30 G, 17 V/cm)
tau_c_err = 0.06e-3
beta1 = 500.0                # s^-1 / (W/cm^2) = 0.50(3) us^-1 / (kW/cm^2)
beta1_err = 30.0
beta2 = 2.1                  # s^-1 / (W/cm^2)^2 = 2.1(8) us^-1 / (kW/cm^2)^2
I_dark = 5.01                # W/cm^2 (H ODT leakage during dark phase)
I_CW = 11.3e3                # W/cm^2 (CW crossed ODT intensity)
f_UV = 1500.0                # Hz (1.5 kHz modulation & UV repetition rate)
T_dark = 500e-6              # s (75% dark phase of 666.7 us period)
t_UV = 495e-6                # s (UV probe delay inside dark phase)

# Published spin-free short-range baselines and 288-state conserved-J benchmark
rho_Kendrick = 141.9         # K^-1 (Kendrick et al. 2026 PCCP Table 2, full-dim 2x2 diabatic, both sym.)
tau_Kendrick = 2.0 * np.pi * hbar * (rho_Kendrick / kB)  # 6.810 ns
d_Croft_Hz = 206e6           # Hz (Croft, Kendrick & Hutson 2026, even-exchange)
tau_Croft = 1.0 / d_Croft_Hz # 4.854 ns
rho_Croft = tau_Croft / (2.0 * np.pi * hbar) * kB        # 101.16 K^-1
tau_288_ref = 2.0e-6         # ~2.0 us benchmark (288 * 6.810 ns = 1.961 us; conserved-J exch-resolved 1.98 us)

print("=" * 78)
print("0. EXACT 40K87Rb + 87Rb VAN DER WAALS & THERMAL SCALES (T = 480 nK)")
print("=" * 78)
print(f"mu = {mu/u:.6f} u ({mu_au:.2f} m_e), M_tot = {M_tot/u:.4f} u")
print(f"beta = {beta_au:.3f} a0, abar = {abar_au:.3f} a0 ({abar*1e10:.3f} A)")
print(f"E_beta/kB = {E_beta_au*Eh/kB*1e6:.3f} uK, E_bar/kB = {E_bar_au*Eh/kB*1e6:.3f} uK ({E_bar_au*Eh/h/1e6:.4f} MHz)")
print(f"k2_univ = {k2_univ_cgs:.4e} cm^3/s | k_ma / k2_univ = {k_ma/k2_univ_cgs:.4f} +/- {k_ma_err/k2_univ_cgs:.4f}")
print(f"k_th*abar = {k_th_abar:.6f}, <k*abar>_MB = {k_mean_abar:.6f}")
print(f"lambda_th = {lam_th*1e9:.3f} nm, lambda_th^3 = {lam_th**3*1e6:.4e} cm^3")
K_eq_Nichols = k_ma * tau_c
K_eq_ratio = K_eq_Nichols / (lam_th**3 * 1e6)
x_r_match = -np.log(K_eq_ratio)
print(f"K_eq^Nichols(f_long=1) = k_ma*tau_c = {K_eq_Nichols:.4e} cm^3 = {K_eq_ratio:.4f} * lambda_th^3")
print(f"Single-resonance E_r (f_long=1): E_r = {x_r_match:.4f} kBT = {x_r_match*480:.1f} nK = {x_r_match*kBT/h/1e3:.3f} kHz")
print(f"Baselines: tau_Kendrick = {tau_Kendrick*1e9:.3f} ns (rho={rho_Kendrick:.1f} K^-1), "
      f"tau_Croft = {tau_Croft*1e9:.3f} ns (rho={rho_Croft:.1f} K^-1), 288*tau_Kendrick = {288*tau_Kendrick*1e6:.3f} us")
assert abs(abar_au - 96.976) < 0.01
assert abs(K_eq_ratio - 0.6139) < 0.001

# ==============================================================================
# 1. SPATIAL & SPECTROSCOPIC SEPARATION: SHORT-RANGE RESIDENCE VS LONG-RANGE DELAY
# ==============================================================================
print("\n" + "=" * 78)
print("1. SHORT-RANGE RESIDENCE VS LONG-RANGE SCATTERING DELAY")
print("=" * 78)

# 1A. Vertical UV Photoionization Energetics (Hu et al. 2019 Table S1; Nichols et al. 2022 SM)
E_uv_355 = h * c_light / 354.85e-9 / eV
E_uv_395 = h * c_light / 394.81e-9 / eV
IP_KRb_calc = h * c_light / 310.72e-9 / eV
IP_KRb_exp_lo = h * c_light / 320.3e-9 / eV
IP_Rb = h * c_light / 296.8e-9 / eV
IP_KRb2_gs = h * c_light / 377.6e-9 / eV
De_KRb2_Hu = 1608.0 * cm_inv / eV
IP_KRb2_thresh = IP_KRb2_gs - De_KRb2_Hu
alpha_Rb = 319.8  # a0^3 static dipole polarizability of 87Rb

print(f"1A. Vertical UV Photoionization Cutoff (alpha_Rb = {alpha_Rb} a0^3):")
print(f"  h*nu(354.85 nm) = {E_uv_355:.4f} eV, h*nu(394.81 nm) = {E_uv_395:.4f} eV")
print(f"  IP(KRb) calc = {IP_KRb_calc:.4f} eV (310.72 nm), exp lower bound = {IP_KRb_exp_lo:.4f} eV (320.3 nm)")
print(f"  IP(KRb2 gs) = {IP_KRb2_gs:.4f} eV, IP(KRb2* thresh) = {IP_KRb2_thresh:.4f} eV ({h*c_light/(IP_KRb2_thresh*eV)*1e9:.2f} nm)")
for name, E_uv in [("394.81 nm", E_uv_395), ("354.85 nm", E_uv_355)]:
    for lbl, IP_asym in [("calc 310.72 nm", IP_KRb_calc), ("exp low 320.3 nm", IP_KRb_exp_lo)]:
        deficit_eV = IP_asym - E_uv
        deficit_au = deficit_eV * eV / Eh
        R_ind = (alpha_Rb / (2.0 * deficit_au)) ** 0.25
        V_ind_25 = (alpha_Rb / (2.0 * 25.0**4) - C6_au / 25.0**6) * Eh / eV
        V_ind_50 = (alpha_Rb / (2.0 * 50.0**4) - C6_au / 50.0**6) * Eh / eV
        print(f"  {name} vs {lbl:16s}: deficit = {deficit_eV:.4f} eV | R_ind_max = {R_ind:5.2f} a0 | "
              f"rem@25a0 = {deficit_eV - V_ind_25:.4f} eV, @50a0 = {deficit_eV - V_ind_50:.4f} eV")
        assert deficit_eV - V_ind_25 > 0.36

# 1B. 1064 nm beta1 constraint against Croft, Kendrick & Hutson (2026) Table I long-range states
P_short_LR = np.array([0.0028, 0.0053, 0.0109])  # Croft et al. (2026) Table I top-bin slowly-varying states
P_short_SR = np.array([0.119, 0.152, 0.164, 0.175, 0.183, 0.229])  # fast-varying chaotic states
beta1_SR_ref = 0.42  # Liu et al. (2020) K2Rb2* measured (theory 0.40, Christianen 2019)
print(f"\n1B. 1064 nm Photoexcitation Rate Test against Croft, Kendrick & Hutson (2026) Table I:")
print(f"  Long-range top-bin states P_short(R<20 a0) = {P_short_LR.tolist()} (vs chaotic short-range {P_short_SR.min():.3f}-{P_short_SR.max():.3f})")
print(f"  Suppression factor P_short(LR) / P_short(SR_mean={P_short_SR.mean():.3f}) = {(P_short_LR/P_short_SR.mean()).round(4).tolist()}")
print(f"  If beta1 scales with P_short, long-range states yield beta1_LR <= {beta1_SR_ref * P_short_LR.max()/P_short_SR.mean():.3f} us^-1/(kW/cm^2) vs Nichols 0.50(3)")
print(f"  Even relative to P_short=1: beta1_LR/beta1_SR <= {P_short_LR.max():.4f} (suppressed >= {1/P_short_LR.max():.0f}x)")

# 1C. Exact 1D Radial Schrodinger Equation on V(R) = C12/R^12 - C6/R^6 (log-grid Numerov)
De_au = 0.2358 * eV / Eh  # Kendrick et al. (2026) well depth
C12_base = C6_au**2 / (4.0 * De_au)
Re_base = (2.0 * C12_base / C6_au) ** (1.0 / 6.0)

def solve_radial(E_au, scale_C12=1.0, R_min=7.0, R_max=8000.0, N_grid=16000):
    x = np.linspace(np.log(R_min), np.log(R_max), N_grid)
    dx = x[1] - x[0]
    R = np.exp(x)
    C12 = C12_base * scale_C12
    V = C12 / R**12 - C6_au / R**6
    g = R**2 * (2.0 * mu_au * (E_au - V)) - 0.25

    c = dx**2 / 12.0
    f = 1.0 + c * g
    a_coef = 12.0 - 10.0 * f
    f_l = f.tolist()
    a_l = a_coef.tolist()
    y_l = [0.0] * N_grid
    y_l[1] = 1e-10
    for i in range(1, N_grid - 1):
        y_l[i + 1] = (a_l[i] * y_l[i] - f_l[i - 1] * y_l[i - 1]) / f_l[i + 1]
    u_raw = np.sqrt(R) * np.array(y_l)

    k = np.sqrt(2.0 * mu_au * E_au)
    idx = N_grid - 11
    R0 = R[idx]
    u0 = u_raw[idx]
    du_dx = (-u_raw[idx+2] + 8.0*u_raw[idx+1] - 8.0*u_raw[idx-1] + u_raw[idx-2]) / (12.0 * dx)
    du_dR = du_dx / R0
    A = np.hypot(u0, du_dR / k)
    phi = np.arctan2(k * u0, du_dR)
    delta = (phi - k * R0) % np.pi
    if delta > np.pi / 2.0:
        delta -= np.pi
    u_norm = (2.0 / A) * u_raw
    v_au = k / mu_au
    integrand = u_norm**2 * R

    tau_R0 = simpson(integrand[: idx + 1], dx=dx) / v_au * t_au
    Q_id = tau_R0 - (2.0 * R0 / v_au) * t_au + (np.sin(2.0 * (k * R0 + delta)) / (k * v_au)) * t_au

    taus = {}
    for Rc in (20.0, 50.0, 200.0):
        j = int(np.searchsorted(R, Rc))
        taus[Rc] = simpson(integrand[: j + 1], dx=dx) / v_au * t_au
    a_s = -np.tan(delta) / k
    return delta, a_s, Q_id, taus

E_480nK_au = kBT / Eh
dE_frac = 1e-4
d0, a0_s, Q_id0, _ = solve_radial(E_480nK_au, scale_C12=1.0, N_grid=20000)
dp, _, _, _ = solve_radial(E_480nK_au * (1.0 + dE_frac), scale_C12=1.0, N_grid=20000)
dm, _, _, _ = solve_radial(E_480nK_au * (1.0 - dE_frac), scale_C12=1.0, N_grid=20000)
dd = dp - dm
if dd > np.pi/2: dd -= np.pi
if dd < -np.pi/2: dd += np.pi
Q_fd0 = 2.0 * dd / (2.0 * dE_frac * E_480nK_au) * t_au
smith_rel_err = abs(Q_fd0 - Q_id0) / abs(Q_fd0)
print(f"\n1C. Exact Radial -C6/R^6 + C12/R^12 Schrodinger Solution at E = kB * 480 nK (Re = {Re_base:.3f} a0):")
print(f"  Smith identity check (scale=1.0, a_s={a0_s:.2f} a0): Q_fd = {Q_fd0*1e9:.4f} ns, Q_id = {Q_id0*1e9:.4f} ns, rel_err = {smith_rel_err:.2e}")
assert smith_rel_err < 1e-3

lo, hi = 0.9565, 0.9580
_, alo, _, _ = solve_radial(E_480nK_au, scale_C12=lo, N_grid=12000)
for _ in range(28):
    mid = 0.5 * (lo + hi)
    _, am, _, _ = solve_radial(E_480nK_au, scale_C12=mid, N_grid=12000)
    if am * alo > 0:
        lo = mid
    else:
        hi = mid
sc_pole = 0.5 * (lo + hi)

offsets = [-0.015, -0.005, -0.001, -2e-4, -1e-5, 0.0, 1e-5, 2e-4, 0.001, 0.005]
print(f"  Located zero-energy s-wave pole at scale_C12 = {sc_pole:.8f}")
print(f"  {'a_s(a0)':>11s} {'a_s/abar':>9s} {'Q_Smith(us)':>12s} {'tau_D(<20a0)(ns)':>17s} {'tau_D(<50a0)(ns)':>17s} {'tau_D(<200a0)(ns)':>18s} {'tau20/|Q|':>11s}")
max_tau20 = 0.0
max_Q_pos = 0.0
for off in offsets:
    sc = sc_pole + off
    _, a_s, Q_id, taus = solve_radial(E_480nK_au, scale_C12=sc, N_grid=18000)
    max_tau20 = max(max_tau20, taus[20.0])
    max_Q_pos = max(max_Q_pos, Q_id)
    print(f"  {a_s:11.1f} {a_s/abar_au:9.2f} {Q_id*1e6:12.4f} {taus[20.0]*1e9:17.4f} {taus[50.0]*1e9:17.4f} {taus[200.0]*1e9:18.4f} {taus[20.0]/max(abs(Q_id),1e-18):11.3e}")

print(f"  Ceiling across ALL scattering lengths: max tau_D(R<20 a0) = {max_tau20*1e9:.4f} ns ({tau_c/max_tau20:.2e}x below 0.39 ms)")
print(f"  Peak positive Smith delay Q_Smith = +{max_Q_pos*1e6:.2f} us occurs while tau_D(R<20 a0) <= 0.087 ns (ratio <= 1e-4)")
assert max_tau20 < 1e-10

# ==============================================================================
# 2. CALIBRATED 355 nm ION-COUNT BUDGET FOR f_long (NEEDED BY THEOREM A)
# ==============================================================================
print("\n" + "=" * 78)
print("2. CALIBRATED 355 nm ION-COUNT BUDGET FOR LONG-LIVED FRACTION f_long")
print("=" * 78)

eff_K2Rb2 = 0.65 / (2500.0 * (360e-9 / 143e-6))
eta_K2Rb2, eta_KRb2 = 0.282, 0.295  # Hu et al. (2019) SM Table S1
P_ion_cal = eff_K2Rb2 / eta_K2Rb2
eff_KRb2_cal = P_ion_cal * eta_KRb2
# Sensitivity check for Liu 2020 Fig. 2(b) zero-intensity point ~0.70 ions/cycle
eff_KRb2_cal_070 = (0.70 / (2500.0 * (360e-9 / 143e-6)) / eta_K2Rb2) * eta_KRb2

R_dark = 1.0 / tau_c + beta1 * I_dark
p_loss_dark = (beta1 * I_dark / R_dark) + ((1.0 / tau_c) / R_dark) * (1.0 - np.exp(-R_dark * T_dark)) / (R_dark * T_dark)
samp_fac = f_UV * (1.0 - np.exp(-R_dark * t_UV)) / R_dark
V_peak = (2.0 * np.pi) ** 1.5 * (3e-4) * (3e-4) * (14e-4)
Nm_avg = 5e11 * (2.0 * np.sqrt(2.0) * V_peak)
G2_bare = 1.0 / 0.150  # bare KRb two-body half-life 150 ms

def N_ions_Nichols(n_a, f_long, eff_d, Nm0, include_ramp=False, fast_mode="elastic_fast"):
    if fast_mode == "elastic_fast":
        # Conservative: remaining (1 - f_long) is lost only during 25% high phase, survives dark phase
        k_tilde = (0.25 + 0.75 * p_loss_dark * f_long) * k_ma
    elif fast_mode == "inelastic_fast":
        # Tighter: remaining (1 - f_long) is also lost during dark phase
        k_tilde = (1.0 - 0.75 * (1.0 - p_loss_dark) * f_long) * k_ma
    else:
        raise ValueError(fast_mode)
    a = k_tilde * n_a
    Nm_s = Nm0 * np.exp(-k_ma * n_a * 0.030) if include_ramp else Nm0
    b = G2_bare * (Nm_s / Nm0)
    int_y = np.log((a + b - b * np.exp(-a * 1.0)) / a) / b
    return eff_d * Nm_s * samp_fac * (f_long * k_ma * n_a) * int_y

f_abs = brentq(lambda f: N_ions_Nichols(4.1e11, f, eta_KRb2, 5000.0, False, "elastic_fast") - 48.0, 1e-6, 1.0)
f_cal_5k = brentq(lambda f: N_ions_Nichols(4.1e11, f, eff_KRb2_cal, 5000.0, False, "elastic_fast") - 48.0, 1e-6, 1.0)
f_cal_2800 = brentq(lambda f: N_ions_Nichols(4.1e11, f, eff_KRb2_cal, Nm_avg, False, "elastic_fast") - 48.0, 1e-6, 1.0)
f_cal_ramp = brentq(lambda f: N_ions_Nichols(4.1e11, f, eff_KRb2_cal, 5000.0, True, "elastic_fast") - 48.0, 1e-6, 1.0)
f_cal_5k_070 = brentq(lambda f: N_ions_Nichols(4.1e11, f, eff_KRb2_cal_070, 5000.0, False, "elastic_fast") - 48.0, 1e-6, 1.0)
na_half_cal = brentq(lambda na: N_ions_Nichols(na, f_cal_5k, eff_KRb2_cal, 5000.0, False, "elastic_fast") - 24.0, 1e8, 4.1e11)

# Inelastic-fast comparison (strictly tighter lower bounds)
f_abs_inel = brentq(lambda f: N_ions_Nichols(4.1e11, f, eta_KRb2, 5000.0, False, "inelastic_fast") - 48.0, 1e-6, 1.0)
f_cal_5k_inel = brentq(lambda f: N_ions_Nichols(4.1e11, f, eff_KRb2_cal, 5000.0, False, "inelastic_fast") - 48.0, 1e-6, 1.0)
f_cal_ramp_inel = brentq(lambda f: N_ions_Nichols(4.1e11, f, eff_KRb2_cal, 5000.0, True, "inelastic_fast") - 48.0, 1e-6, 1.0)

print(f"Liu (2020) calibration: P_ion = {P_ion_cal:.3f}, (P_ion*eta_det)[KRb2+] = {eff_KRb2_cal:.4f} (ceiling P_ion=1: {eta_KRb2:.3f})")
print(f"Modulated trap: R_dark = {R_dark:.1f} s^-1, p_loss_dark = {p_loss_dark:.4f}, sampling_fac = {samp_fac:.4f}, Nm_avg = {Nm_avg:.0f}")
print(f"Required f_long for 48.0 ions/cycle at n_a = 4.1e11 cm^-3 (conservative elastic_fast mode):")
print(f"  Absolute ceiling (P_ion=1, Nm0=5000, no ramp): f_long >= {f_abs:.4f}")
print(f"  Liu-2020 calibrated (Nm0=5000 / 2806 / +30ms): f_long = {f_cal_5k:.4f} / {f_cal_2800:.4f} / {f_cal_ramp:.4f} (n_a,1/2 = {na_half_cal/1e11:.2f}e11 cm^-3)")
print(f"  Sensitivity if Liu (2020) N(0)=0.70 (Nm0=5000): f_long = {f_cal_5k_070:.4f}")
print(f"Sensitivity check (inelastic_fast mode, strictly tighter):")
print(f"  Absolute ceiling: f_long >= {f_abs_inel:.4f} | Calibrated (Nm0=5000 / +30ms): {f_cal_5k_inel:.4f} / {f_cal_ramp_inel:.4f}")
assert abs(f_abs - 0.04553) < 1e-4
assert f_abs_inel > f_abs

# ==============================================================================
# 3. THEOREM A (WITH EXPLICIT f_long, HYPOTHESES H1-H4, DETERMINISTIC A.1 VS
#    POSITION-AVERAGED A.2, EXACT 7 ns SHIFT-AVERAGING & FINE-TUNING MEASURE)
# ==============================================================================
print("\n" + "=" * 78)
print("3. THEOREM A: EXACT MULTICHANNEL S-MATRIX UNITARITY & LOSSY-QDT BOUNDS")
print("=" * 78)

rng = np.random.default_rng(20261227)
max_woodbury_err = 0.0
max_bound_violation = -1.0
for trial in range(250):
    Nc = int(rng.integers(1, 30))
    M = rng.normal(size=(Nc, Nc))
    H0 = 0.5 * (M + M.T)
    w = rng.normal(size=(Nc,))
    tan_lam = rng.uniform(-50.0, 50.0)
    C_inv2 = 10.0 ** rng.uniform(-4, 1)
    E_val = rng.uniform(-5.0, 5.0)
    H0_tilde = H0 - 0.5 * tan_lam * np.outer(w, w)
    evals, evecs = np.linalg.eigh(H0_tilde)

    if trial < 100:
        # Uniform scalar Gamma_l = gamma_l * I
        gamma_vec = np.full(Nc, 10.0 ** rng.uniform(-3, 2))
        G_mat = np.diag(gamma_vec)
        diagonal_in_tilde = True
    elif trial < 150:
        # Diagonal in H0_tilde eigenbasis (commuting state-dependent Gamma_{l,nu} > 0)
        gamma_vec = 10.0 ** rng.uniform(-3, 2, size=Nc)
        G_mat = evecs @ np.diag(gamma_vec) @ evecs.T
        diagonal_in_tilde = True
    else:
        # General positive-semidefinite matrix Gamma_l >= 0
        L = rng.normal(size=(Nc, Nc))
        G_mat = 0.1 * (L @ L.T)
        diagonal_in_tilde = False

    A = E_val * np.eye(Nc) - H0 + 0.5j * G_mat
    K_sr = -0.5 * (w @ np.linalg.solve(A, w))
    K_tilde_dir = K_sr / (1.0 - tan_lam * K_sr)

    A_tilde = E_val * np.eye(Nc) - H0_tilde + 0.5j * G_mat
    K_tilde_wood = -0.5 * (w @ np.linalg.solve(A_tilde, w))

    err = abs(K_tilde_dir - K_tilde_wood) / max(1.0, abs(K_tilde_dir))
    max_woodbury_err = max(max_woodbury_err, err)

    S_phys = (1.0 + 1j * C_inv2 * K_tilde_dir) / (1.0 - 1j * C_inv2 * K_tilde_dir)
    loss_prob = 1.0 - abs(S_phys) ** 2
    rhs = 4.0 * C_inv2 * np.imag(K_tilde_dir)
    max_bound_violation = max(max_bound_violation, loss_prob - rhs)

    if diagonal_in_tilde:
        w_tilde = evecs.T @ w
        rhs_spec = np.sum((C_inv2 * w_tilde**2) * gamma_vec / ((E_val - evals)**2 + 0.25 * gamma_vec**2))
        max_woodbury_err = max(max_woodbury_err, abs(rhs - rhs_spec) / max(1e-15, abs(rhs_spec)))

assert max_woodbury_err < 1e-11
assert max_bound_violation < 1e-13
print(f"Woodbury & spectral identity max rel error (250 random realizations): {max_woodbury_err:.3e}")
print(f"Unitarity inequality max violation (1 - |S|^2 - 4 C^-2 Im K_tilde):   {max_bound_violation:.3e}")

ratio_cw = k_ma / k2_univ_cgs
ratio_cw_lo_lin = (k_ma - k_ma_err) / k2_univ_cgs
tau_c_lo_lin = tau_c - tau_c_err
rel_err_quad = np.hypot(k_ma_err / k_ma, tau_c_err / tau_c)

gamma_l_lin_CW = beta1 * I_CW
gamma_l_full_CW = beta1 * I_CW + beta2 * I_CW**2
k2_single_lin = 1.0 / (k_mean_abar * gamma_l_lin_CW * tau_c)
k2_single_full = 1.0 / (k_mean_abar * gamma_l_full_CW * tau_c)

# Verify exact Saha / Beth-Uhlenbeck equivalence: pi * <k*abar> * (k_ma/k2_univ) * tau_c == (2*pi*hbar/kBT) * (k_ma*tau_c/lam_th^3)
tau_saha_f1 = (2.0 * np.pi * hbar / kBT) * (k_ma * 1e-6 * tau_c / lam_th**3)
tau_eindep_f1 = np.pi * k_mean_abar * ratio_cw * tau_c
assert abs(tau_saha_f1 - tau_eindep_f1) / tau_saha_f1 < 1e-12

print(f"\nExact Saha / E-independent identity check (f_long=1): {tau_eindep_f1*1e6:.4f} us == {tau_saha_f1*1e6:.4f} us")
print(f"Deterministic Theorem A.1 single-resonance CW ceiling (any fixed E_r, any a_bg):")
print(f"  Linear beta1 only (Gamma_l/h = {gamma_l_lin_CW/(2*np.pi*1e6):.3f} MHz = {hbar*gamma_l_lin_CW/kBT:.1f} kBT): k2_1(CW)/k2_univ <= {k2_single_lin:.5f}")
print(f"  Full beta1+beta2  (Gamma_l/h = {gamma_l_full_CW/(2*np.pi*1e6):.2f} MHz = {hbar*gamma_l_full_CW/kBT:.0f} kBT): k2_1(CW)/k2_univ <= {k2_single_full:.3e}")

print(f"\nTheorem A Bounds Parameterized Explicitly by Long-Lived Fraction f_long:")
print(f"  {'Scenario':24s} {'f_long':>6s} {'tauA2(us)':>9s} {'1s_q':>7s} {'1s_l':>7s} {'ovlp':>7s} {'Saha/Ei':>8s} {'/Kendr':>7s} {'/2us':>6s} {'d_max(kHz)':>10s} {'M_lin':>7s} {'M_full':>7s}")
f_scenarios = [
    ("Abs ceiling (P=1,N=5k)", f_abs),
    ("Calibrated lo (N=5k)", f_cal_5k),
    ("Calibrated mid (N=2806)", f_cal_2800),
    ("Calibrated hi (+30ms)", f_cal_ramp),
    ("Saturating limit (f=1)", 1.0),
]
for lbl, fl in f_scenarios:
    tA2 = 4.0 * k_mean_abar * (fl * ratio_cw) * tau_c
    tA2_q = tA2 * (1.0 - rel_err_quad)
    tA2_l = 4.0 * k_mean_abar * (fl * ratio_cw_lo_lin) * tau_c_lo_lin
    Xo = brentq(lambda X: X / (1.0 + k_mean_abar * X)**2 - fl * ratio_cw, 0.0, 2.0)
    tA2_ov = 4.0 * k_mean_abar * Xo * tau_c
    tSaha = np.pi * k_mean_abar * (fl * ratio_cw) * tau_c
    d_max_kHz = 1.0 / tA2 / 1e3
    M_lin = k_mean_abar * (fl * ratio_cw) * gamma_l_lin_CW * tau_c
    M_full = k_mean_abar * (fl * ratio_cw) * gamma_l_full_CW * tau_c
    print(f"  {lbl:24s} {fl:6.4f} {tA2*1e6:9.2f} {tA2_q*1e6:7.2f} {tA2_l*1e6:7.2f} {tA2_ov*1e6:7.2f} "
          f"{tSaha*1e6:8.2f} {tA2/tau_Kendrick:7.0f} {tA2/tau_288_ref:6.2f} {d_max_kHz:10.2f} {M_lin:7.2f} {M_full:7.1f}")
    if fl == 1.0:
        assert abs(tA2*1e6 - 78.16) < 0.02 and abs(tA2_ov*1e6 - 87.13) < 0.02
    if abs(fl - f_abs) < 1e-6:
        assert abs(tA2*1e6 - 3.56) < 0.02 and abs(M_lin - 5.03) < 0.05

# Direct Multichannel S-Matrix Verification: Fixed Fine-Tuned vs Uniform Shift-Averaged (resolving 7 ns row!)
# Using the exact infinite-picket-fence Mittag-Leffler identity:
#   sum_{n=-inf}^{inf} 1 / (z - n*d) = (pi / d) * cot(pi * z / d)
# which eliminates all finite-sum truncation error across both sparse (7 ns) and dense (390 us) regimes!
def cot_complex(w):
    # Numerically stable cot(a + i b) for arbitrary b > 0
    a, b = np.real(w), np.imag(w)
    # For large b (> 20), cot(a + i b) -> -i to machine precision
    out = np.empty_like(w, dtype=np.complex128)
    big = b > 20.0
    out[big] = -1.0j
    sm = ~big
    ws = w[sm]
    out[sm] = np.cos(ws) / np.sin(ws)
    return out

g_l_cw_dl = (hbar * gamma_l_lin_CW) / kBT
g0 = (hbar / tau_c) / kBT
xs_grid = np.linspace(1e-4, 15.0, 600)
P_mb = (2.0 / np.sqrt(np.pi)) * np.sqrt(xs_grid) * np.exp(-xs_grid)

print("\nDirect Multichannel S-Matrix Verification at I_CW (linear beta1): Fixed Fine-Tuned vs Shift-Averaged:")
print(f"  {'tau_RRKM(us)':>12s} {'Gamma_l/d':>9s} {'coth_fac':>9s} {'fixed(a=ab)':>11s} {'fixed(10ab)':>11s} {'shift-avg':>10s} {'ThmA2(avg)':>10s} {'ThmA1(M=1)':>10s}")
for tau_test_us in [0.00681, 2.0, 3.56, 11.0, 28.7, 78.2, 390.0]:
    d_dl = (2.0 * np.pi * hbar / (tau_test_us * 1e-6)) / kBT
    gl_over_d = g_l_cw_dl / d_dl
    coth_fac = 1.0 / np.tanh(0.5 * np.pi * gl_over_d)
    vals_a = []
    for a_over in [1.0, 10.0]:
        tan_l = 1.0 - a_over
        w2 = g0 / (k_mean_abar * (1.0 + tan_l**2))
        z_ft = (np.pi / d_dl) * ((xs_grid - 1.0) + 0.5j * g_l_cw_dl)
        K_t = -0.5 * w2 * (np.pi / d_dl) * cot_complex(z_ft)
        Cinv2 = k_th_abar * np.sqrt(xs_grid) * (1.0 + tan_l**2)
        S_x = (1.0 + 1j * Cinv2 * K_t) / (1.0 - 1j * Cinv2 * K_t)
        k2_ft = np.trapezoid(P_mb * (1.0 - np.abs(S_x)**2) / (4.0 * k_th_abar * np.sqrt(xs_grid)), xs_grid)
        vals_a.append(k2_ft)
    assert abs(vals_a[0] - vals_a[1]) < 1e-10  # exact a_bg invariance

    # Uniform shift average over one exact period [-d/2, d/2]
    w2_ab = g0 / k_mean_abar
    Cinv2_ab = k_th_abar * np.sqrt(xs_grid)
    if d_dl > 5.0 * g_l_cw_dl:
        th_max = np.arctan(d_dl / g_l_cw_dl)
        ths = np.linspace(-th_max, th_max, 801)
        shifts = 0.5 * g_l_cw_dl * np.tan(ths)
        jac = 0.5 * g_l_cw_dl / np.cos(ths)**2
        k2_sh = []
        for sh in shifts:
            z_s = (np.pi / d_dl) * ((xs_grid - sh) + 0.5j * g_l_cw_dl)
            K_s = -0.5 * w2_ab * (np.pi / d_dl) * cot_complex(z_s)
            S_s = (1.0 + 1j * Cinv2_ab * K_s) / (1.0 - 1j * Cinv2_ab * K_s)
            k2_sh.append(np.trapezoid(P_mb * (1.0 - np.abs(S_s)**2) / (4.0 * k_th_abar * np.sqrt(xs_grid)), xs_grid))
        k2_avg = np.trapezoid(np.array(k2_sh) * jac, ths) / d_dl
    else:
        shifts = np.linspace(0.0, d_dl, 41)[:-1]
        k2_sh = []
        for sh in shifts:
            z_s = (np.pi / d_dl) * ((xs_grid - sh) + 0.5j * g_l_cw_dl)
            K_s = -0.5 * w2_ab * (np.pi / d_dl) * cot_complex(z_s)
            S_s = (1.0 + 1j * Cinv2_ab * K_s) / (1.0 - 1j * Cinv2_ab * K_s)
            k2_sh.append(np.trapezoid(P_mb * (1.0 - np.abs(S_s)**2) / (4.0 * k_th_abar * np.sqrt(xs_grid)), xs_grid))
        k2_avg = float(np.mean(k2_sh))

    bound_avg = (tau_test_us * 1e-6) / (4.0 * k_mean_abar * tau_c)
    assert k2_avg <= bound_avg + 1e-6  # Theorem A.2 holds for EVERY row including 7 ns!
    if d_dl > 5.0 * g_l_cw_dl:
        assert vals_a[0] <= k2_single_lin + 1e-6  # Theorem A.1 (M=1) holds for fine-tuned 7 ns row!
        assert abs((vals_a[0] / k2_avg) - coth_fac) / coth_fac < 0.02
    print(f"  {tau_test_us:12.5f} {gl_over_d:9.4f} {coth_fac:9.3f} {vals_a[0]:11.5f} {vals_a[1]:11.5f} {k2_avg:10.6f} {bound_avg:10.6f} {k2_single_lin:10.5f}")

# Corollary A.3: Fine-tuning measure & multi-resonance clustering probabilities at Kendrick density
d_K_Hz = 1.0 / tau_Kendrick
Gamma_l_lin_Hz = gamma_l_lin_CW / (2.0 * np.pi)
lam_K_lin = Gamma_l_lin_Hz / d_K_Hz
print(f"\nCorollary A.3 — Fine-Tuning Measure & Clustering Probability (Kendrick d/h = {d_K_Hz/1e6:.2f} MHz, Gamma_l/d = {lam_K_lin:.5f}):")
R_half_1 = 0.5 * k2_single_lin
print(f"  1-res half-max (R = {R_half_1:.5f}): exact shift measure = Gamma_l/d = {lam_K_lin:.5f} (Markov upper bound = {(tau_Kendrick/(4*k_mean_abar*tau_c))/R_half_1:.5f})")
for lbl, fl in [("f_abs=0.0455", f_abs), ("f_cal_lo=0.1406", f_cal_5k), ("f_cal_hi=0.3671", f_cal_ramp), ("f=1.000", 1.0)]:
    R_targ = fl * ratio_cw
    M_need = int(np.ceil(k_mean_abar * R_targ * gamma_l_lin_CW * tau_c))
    p_markov = (tau_Kendrick / (4.0 * k_mean_abar * tau_c)) / R_targ
    p_pois = (lam_K_lin ** M_need) / float(factorial(M_need)) if M_need <= 150 else 0.0
    print(f"  {lbl:16s}: R_targ={R_targ:.4f} | M_min_int={M_need:3d} (1-res impossible!) | Markov <= {p_markov:.3e} | Poisson(>=M in Gamma_l) = {p_pois:.2e}")

# Corollary A.4: Direct multichannel verification of dark-phase (I_dark) Saha bound (independent of f_long^CW!)
g_l_dark_dl = (hbar * beta1 * I_dark) / kBT
xs_dk = np.linspace(1e-4, 14.0, 4000)
exp_dk = np.exp(-xs_dk)
print(f"\nCorollary A.4 — Direct Dark-Phase (I_dark = {I_dark} W/cm^2) Shift-Averaged Multichannel Saha Check:")
for tau_us in [2.0, 11.0, 78.2]:
    d_dl = (2.0 * np.pi * hbar / (tau_us * 1e-6)) / kBT
    # Integrate shift densely over one period [-d/2, d/2] using Lorentzian-adapted tangent grid for narrow dark widths
    th_m = np.arctan(d_dl / (g0 + g_l_dark_dl))
    ths_dk = np.linspace(-th_m, th_m, 201)
    shifts_dk = 0.5 * (g0 + g_l_dark_dl) * np.tan(ths_dk)
    jac_dk = 0.5 * (g0 + g_l_dark_dl) / np.cos(ths_dk)**2
    res_a = []
    for a_over in [1.0, 10.0]:
        tan_l = 1.0 - a_over
        w2 = g0 / (k_mean_abar * (1.0 + tan_l**2))
        Cinv2 = k_th_abar * np.sqrt(xs_dk) * (1.0 + tan_l**2)
        kl = []
        for sh in shifts_dk:
            z_s = (np.pi / d_dl) * ((xs_dk - sh) + 0.5j * g_l_dark_dl)
            K_t = -0.5 * w2 * (np.pi / d_dl) * cot_complex(z_s)
            S_x = (1.0 + 1j * Cinv2 * K_t) / (1.0 - 1j * Cinv2 * K_t)
            kl.append(np.trapezoid(exp_dk * (1.0 - np.abs(S_x)**2), xs_dk) / (2.0 * np.pi * g_l_dark_dl))
        res_a.append(float(np.trapezoid(np.array(kl) * jac_dk, ths_dk) / d_dl))
    assert abs(res_a[0] - res_a[1]) < 1e-10
    saha_dark = (1.0 / d_dl) * (g0 / (g0 + g_l_dark_dl))
    assert res_a[0] < saha_dark
    print(f"  tau_RRKM = {tau_us:5.1f} us: <K_eq(I_dark)>/lam^3 = {res_a[0]:.5f} (a=10ab: {res_a[1]:.5f}) < Saha(I_dark) = {saha_dark:.5f} < Saha(0) = {1/d_dl:.5f}")

# ==============================================================================
# 4. THEOREM B: THERMAL QUANTUM ZENO EFFECT & NON-MARKOVIAN STEP-DOWN DYNAMICS
# ==============================================================================
print("\n" + "=" * 78)
print("4. THEOREM B: ISOLATED RESONANCE THERMAL QUANTUM ZENO & STEP-DOWN DYNAMICS")
print("=" * 78)

def Keq_single_res(I_Wcm2, x_r, beta1_val=beta1, beta2_val=0.0):
    gl = (hbar * (beta1_val * I_Wcm2 + beta2_val * I_Wcm2**2)) / kBT
    def integ(x):
        ge = g0 * np.sqrt(x / x_r)
        return np.exp(-x) * ge / ((x - x_r)**2 + 0.25 * (ge + gl)**2)
    gw = max(g0 + gl, 0.05)
    lo = max(0.0, x_r - 20.0 * gw)
    hi = min(40.0, x_r + 20.0 * gw)
    v1 = quad(integ, 0.0, lo, epsabs=1e-13, epsrel=1e-10)[0] if lo > 0 else 0.0
    v2 = quad(integ, lo, x_r, epsabs=1e-13, epsrel=1e-10)[0] if x_r > lo else 0.0
    v3 = quad(integ, x_r, hi, epsabs=1e-13, epsrel=1e-10)[0] if hi > x_r else 0.0
    v4 = quad(integ, hi, 40.0, epsabs=1e-13, epsrel=1e-10)[0] if hi < 40.0 else 0.0
    return (v1 + v2 + v3 + v4) / (2.0 * np.pi)

I_grid_3b = np.linspace(5.01, 198.0, 25)
print("4A. Sweep over resonance position E_r / kBT (including f_long-matched positions):")
print(f"{'f_long':>7s} {'E_r/kBT':>7s} {'E_r(nK)':>8s} {'K_eq(0)/lam3':>12s} {'B1_fit':>8s} {'B2_Zeno':>10s} {'beta2_eff':>10s} {'k2(CW,b2=0)/ku':>15s} {'vs f*kma':>9s} {'k2(CW,b2=2.1)/ku':>17s}")
xr_rows = [
    (None, 0.10),
    (None, 0.25),
    (1.0, -np.log(1.0 * K_eq_ratio)),
    (None, 0.75),
    (None, 1.00),
    (f_cal_ramp, -np.log(f_cal_ramp * K_eq_ratio)),
    (f_cal_2800, -np.log(f_cal_2800 * K_eq_ratio)),
    (f_cal_5k, -np.log(f_cal_5k * K_eq_ratio)),
    (f_abs, -np.log(f_abs * K_eq_ratio)),
]
for fl_tag, x_r in xr_rows:
    K0 = Keq_single_res(0.0, x_r, beta1, 0.0)
    vals = np.array([Keq_single_res(Iv, x_r, beta1, 0.0) for Iv in I_grid_3b])
    popt, _ = curve_fit(lambda I, A, B1, B2: A / (1.0 + B1 * I + B2 * I**2), I_grid_3b, vals, p0=[K0, 0.2, 0.0005], maxfev=20000)
    r_cw_lin = (beta1 * I_CW) * Keq_single_res(I_CW, x_r, beta1, 0.0) * (lam_th**3) / k2_univ
    r_cw_full = (beta1 * I_CW + beta2 * I_CW**2) * Keq_single_res(I_CW, x_r, beta1, beta2) * (lam_th**3) / k2_univ
    fl_s = f"{fl_tag:7.4f}" if fl_tag is not None else "   --- "
    vs_s = f"{(fl_tag*ratio_cw)/r_cw_lin:8.1f}x" if fl_tag is not None else "     --- "
    print(f"{fl_s} {x_r:7.3f} {x_r*480:8.1f} {K0:12.4f} {popt[1]:8.4f} {popt[2]:10.6f} {popt[2]/tau_c:10.3f} {r_cw_lin:15.5f} {vs_s} {r_cw_full:17.3e}")
    assert r_cw_lin < 0.03 and r_cw_full < 1e-3
    if fl_tag is not None:
        assert (fl_tag * ratio_cw) / r_cw_lin > 8.0

# Exact time-domain step-down check on dense uniform grid
x_dense = np.linspace(1e-5, 22.0, 44000)
t_fig4 = np.linspace(5e-6, 495e-6, 40)
I_fig4 = np.array([5.4, 15.2, 31.7, 50.8])
print("\n4B. Exact Time-Domain Step-Down Growth (Nichols Fig. 4 protocol, dense 44k-point grid):")
for lbl, flat, xr in [("Flat-continuum Markovian check", True, 0.0), ("Thermal 480 nK (E_r = 0.488 kBT)", False, 0.488)]:
    xg = np.linspace(-15.0, 15.0, 44000) if flat else x_dense
    w = np.ones_like(xg) if flat else np.exp(-xg)
    ge = np.full_like(xg, g0) if flat else g0 * np.sqrt(xg / xr)
    ratios, R_fits = [], []
    for Iv in I_fig4:
        gl = (hbar * beta1 * Iv) / kBT
        gt = ge + gl
        denom = (xg - xr)**2 + 0.25 * gt**2
        nc = np.array([
            np.trapezoid(w * ge * (1.0 + np.exp(-gt*(kBT*tv/hbar)) - 2.0*np.exp(-0.5*gt*(kBT*tv/hbar))*np.cos((xg-xr)*(kBT*tv/hbar))) / denom, xg) / (2.0*np.pi)
            for tv in t_fig4
        ])
        p_t, _ = curve_fit(lambda t, A, R: A * (1.0 - np.exp(-R * t)), t_fig4, nc, p0=[nc[-1], 1/tau_c + beta1*Iv])
        ratios.append(p_t[1] / (1/tau_c + beta1*Iv))
        R_fits.append(p_t[1])
    sl, ic = np.polyfit(I_fig4, R_fits, 1)
    print(f"  {lbl:34s}: R_fit/R_ex = {[round(float(r), 4) for r in ratios]} | tau_app = {1e3/ic:.3f} ms, beta1_app = {sl:.1f}")
    if flat:
        assert all(0.97 < r < 1.01 for r in ratios)

# ==============================================================================
# 5. BEYOND-RRKM BOUNDS & NON-UNIQUE DOORWAY COUNTEREXAMPLE OUTSIDE HYPOTHESIS H2
# ==============================================================================
print("\n" + "=" * 78)
print("5. SOKOLOV-ZELEVINSKY, DOORWAY COUNTEREXAMPLE, PORTER-THOMAS & QUANTUM REFL.")
print("=" * 78)

# 5A. Exact Sokolov-Zelevinsky Rank-1 Resonance Trapping Bound (N_o = 1)
print("5A. Exact Sokolov-Zelevinsky Rank-1 Resonance Trapping Bound (N_o = 1):")
x_pf_grid = np.array([1.1, 2.0, 5.0, 10.0, 50.0, 200.0, 1000.0, 1e5])
pf_prod = x_pf_grid / ((1.0 + x_pf_grid)**2 * np.arctanh(1.0 / x_pf_grid))
assert np.all(pf_prod < 1.0 + 1e-12)
rng_sz = np.random.default_rng(42)
Nc_sz = 80
M_sz = rng_sz.normal(size=(Nc_sz, Nc_sz))
ev_sz = np.linalg.eigvalsh(0.5 * (M_sz + M_sz.T))
d_sz = np.mean(np.diff(ev_sz[Nc_sz//4 : 3*Nc_sz//4]))
H0_sz = np.diag((ev_sz - np.mean(ev_sz)) / d_sz)
u_sz = rng_sz.normal(size=(Nc_sz,))
u_sz /= np.linalg.norm(u_sz)
for x_val in [10.0, 100.0, 1000.0]:
    v_sz = np.sqrt(Nc_sz * 2.0 * x_val / np.pi) * u_sz
    poles = np.linalg.eigvals(H0_sz - 0.5j * np.outer(v_sz, v_sz))
    widths = -2.0 * np.imag(poles)
    trapped = poles[np.argsort(widths)[:-1]]
    bulk = trapped[np.argsort(np.real(trapped))[Nc_sz//4 : 3*Nc_sz//4]]
    tau_r = (1.0 / (2.0 * np.pi)) / np.mean(-2.0 * np.imag(bulk))
    T_ex = 4.0 * x_val / (1.0 + x_val)**2
    prod = T_ex * tau_r
    assert prod < 1.0
    print(f"  GOE x = {x_val:6.1f}: tau_trap/tau_RRKM = {tau_r:7.2f}, T = {T_ex:.5f}, T*tau_trap/tau_RRKM = {prod:.4f} (< 1.000 exact PF ceiling)")
f_sz_K = tau_Kendrick / tau_c
f_sz_spin = tau_288_ref / tau_c
print(f"  Upper bound f_trap <= tau_RRKM / tau_c: {f_sz_K:.2e} (Kendrick: {f_abs/f_sz_K:.0f}x below f_abs), "
      f"{f_sz_spin:.4f} (288-spin: {f_abs/f_sz_spin:.1f}x below f_abs, {f_cal_5k/f_sz_spin:.1f}-{f_cal_ramp/f_sz_spin:.1f}x below calibrated)")

# 5B. Constructive 2x2 Doorway + Dark-Trapped Counterexample (OUTSIDE Theorem A Hypothesis H2!)
print("\n5B. Constructive 2x2 Doorway + Trapped-State Counterexample (violates Theorem A H2):")
B_KRb = 1.113950e9
d0_SI = 0.574 * debye
dE_Stark_17 = -(d0_SI * 1700.0)**2 / (6.0 * h**2 * B_KRb)
dE_Stark_343 = -(d0_SI * 34300.0)**2 / (6.0 * h**2 * B_KRb)
dE_Stark_diff = abs(dE_Stark_343 - dE_Stark_17)
dE_Stark_kBT = dE_Stark_diff * h / kBT
print(f"  KRb(N=0) Stark shifts: E=17 V/cm -> {dE_Stark_17/1e3:.3f} kHz ({dE_Stark_17*h/kBT:.2f} kBT); E=343 V/cm -> {dE_Stark_343/1e3:.3f} kHz ({dE_Stark_343*h/kBT:.2f} kBT)")
print(f"  Differential shift (17 -> 343 V/cm): {dE_Stark_diff/1e6:.4f} MHz = {dE_Stark_kBT:.1f} kBT")

for lbl_dw, fl_dark in [("f_dark=1.000", 1.0), ("f_dark=0.367", f_cal_ramp), ("f_dark=0.141", f_cal_5k)]:
    x_T0 = -np.log(fl_dark * K_eq_ratio)
    def _doorway_cw_ratio(g_D_val):
        def integ_u(u):
            x = u * u
            ge = g_D_val * np.sqrt(x / x_T0)
            d1 = x + 0.5j * (ge + g_l_cw_dl)
            S = 1.0 - 1j * ge / d1
            return 2.0 * u * np.exp(-x) * (1.0 - abs(S)**2)
        return quad(integ_u, 0.0, 6.0, epsabs=1e-12, epsrel=1e-9)[0] / (2.0 * np.sqrt(np.pi) * k_th_abar)
    g_D = brentq(lambda gd: _doorway_cw_ratio(gd) - ratio_cw, 2.0 * g_l_cw_dl, 200.0 * g_l_cw_dl)
    V_DT = np.sqrt(0.25 * g0 * (4.0 * x_T0**2 + g_D**2) / g_D)

    # Exact complex poles of H_eff(E=x_T0, I=0) demonstrating huge width-scale separation (outside H2!)
    ev_dw = np.linalg.eigvals(np.array([[-0.5j * g_D, V_DT], [V_DT, x_T0]], dtype=complex))
    w_poles = sorted([-2.0 * np.imag(z) for z in ev_dw])
    tau_T_pole = hbar / (w_poles[0] * kBT)
    tau_D_pole = hbar / (w_poles[1] * kBT)
    assert tau_T_pole / tau_D_pole > 5e4  # explicitly violates uniform-width Hypothesis H2!

    def doorway_obs(I_Wcm2, x_T_val):
        gl = (hbar * beta1 * I_Wcm2) / kBT
        def eval_x(x):
            ge = g_D * np.sqrt(x / x_T0)
            d1 = x + 0.5j * (ge + gl)
            d2 = x - x_T_val + 0.5j * gl
            det = d1 * d2 - V_DT**2
            G_DD = d2 / det
            G_TD = V_DT / det
            S = 1.0 - 1j * ge * G_DD
            return 1.0 - abs(S)**2, ge * abs(G_TD)**2, ge * gl * abs(G_TD)**2, ge * gl * (abs(G_DD)**2 + abs(G_TD)**2)
        lS, _, _, lSum = eval_x(1.0)
        assert abs(lS - lSum) < 1e-13
        gw = max(g0 + gl, 0.05)
        u_cuts = [0.0, 6.0]
        if 0.0 < x_T_val < 36.0:
            for xpt in [max(0.0, x_T_val - 20.0 * gw), x_T_val, min(36.0, x_T_val + 20.0 * gw)]:
                if 0.0 < xpt < 36.0:
                    u_cuts.append(np.sqrt(xpt))
        u_cuts = sorted(set(u_cuts))
        KT = sum(quad(lambda u: 2.0 * u * np.exp(-u*u) * eval_x(u*u)[1], a, b, epsabs=1e-12, epsrel=1e-9)[0] for a, b in zip(u_cuts[:-1], u_cuts[1:])) / (2.0 * np.pi)
        k2r = sum(quad(lambda u: 2.0 * u * np.exp(-u*u) * eval_x(u*u)[0], a, b, epsabs=1e-12, epsrel=1e-9)[0] for a, b in zip(u_cuts[:-1], u_cuts[1:])) / (2.0 * np.sqrt(np.pi) * k_th_abar)
        k2T = sum(quad(lambda u: 2.0 * u * np.exp(-u*u) * eval_x(u*u)[2], a, b, epsabs=1e-12, epsrel=1e-9)[0] for a, b in zip(u_cuts[:-1], u_cuts[1:])) / (2.0 * np.sqrt(np.pi) * k_th_abar)
        return KT, k2r, k2T

    KT_0, _, _ = doorway_obs(0.0, x_T0)
    _, k2_dw_cw, k2_T_cw = doorway_obs(I_CW, x_T0)
    KT_dark, _, _ = doorway_obs(I_dark, x_T0)
    KT_det_p, _, _ = doorway_obs(I_dark, x_T0 + dE_Stark_kBT)
    KT_det_m, _, _ = doorway_obs(I_dark, x_T0 - dE_Stark_kBT)
    I_dw = np.linspace(5.01, 198.0, 20)
    KT_dw_vals = np.array([doorway_obs(Iv, x_T0)[0] for Iv in I_dw])
    p_dw, _ = curve_fit(lambda I, A, B1, B2: A / (1.0 + B1 * I + B2 * I**2), I_dw, KT_dw_vals, p0=[KT_0, 0.2, 0.0005])
    tau_dark_saha = fl_dark * tau_saha_f1
    dT_max_kHz = 1.0 / tau_dark_saha / 1e3
    print(f"  {lbl_dw} (x_T={x_T0:.3f}): dark poles tau_D={tau_D_pole*1e9:.2f} ns vs tau_T={tau_T_pole*1e3:.3f} ms (ratio {tau_T_pole/tau_D_pole:.0f}x)")
    print(f"    K_eq^T(0)/lam^3={KT_0:.4f}, k2_CW/ku={k2_dw_cw:.4f} (|T> share f_long^CW={k2_T_cw/k2_dw_cw:.4f}), "
          f"B1={p_dw[1]:.4f}, B2={p_dw[2]:.6f} (b2_eff={p_dw[2]/tau_c:.2f})")
    print(f"    Stark detuning (+/- {dE_Stark_kBT:.1f} kBT): {KT_det_p/KT_dark:.2e} (+), {KT_det_m/KT_dark:.2e} (-) | "
          f"Saha dark-manifold tau_RRKM >= {tau_dark_saha*1e6:.2f} us (d_T/h <= {dT_max_kHz:.1f} kHz)")
    assert KT_det_p / KT_dark < 2e-5 and KT_det_m / KT_dark < 2e-5

# 5C. Porter-Thomas N_o = 1 Algebraic Decay Test (Croft, Bohn & Quemener 2023)
print("\n5C. Porter-Thomas N_o = 1 Algebraic Decay under Nichols Protocol (shape failures f_long-independent):")
def nc_PT(t_s, I_Wcm2, tau0_s):
    gl = beta1 * I_Wcm2
    a0_p = np.sqrt(0.5 * gl * tau0_s)
    a1_p = np.sqrt(gl * (t_s + 0.5 * tau0_s))
    return np.sqrt(np.pi * tau0_s / (2.0 * gl)) * (erfcx(a0_p) - np.exp(a0_p**2 - a1_p**2) * erfcx(a1_p))

for lbl, t0 in [("Kendrick (6.81 ns)", tau_Kendrick), ("Full 288-spin (2.0 us)", tau_288_ref)]:
    teff = nc_PT(t_UV, I_dark, t0)
    y3b = np.array([nc_PT(t_UV, Iv, t0) for Iv in I_grid_3b])
    m = I_grid_3b >= 20.0
    exp_slope = np.polyfit(np.log(I_grid_3b[m]), np.log(y3b[m]), 1)[0]
    p3b, _ = curve_fit(lambda I, A, B1, B2: A / (1.0 + B1 * I + B2 * I**2), I_grid_3b, y3b, p0=[y3b[0]*2, 0.2, 0.0], maxfev=20000)
    R_pt = [curve_fit(lambda t, A, R: A * (1.0 - np.exp(-R * t)), t_fig4, np.array([nc_PT(tv, Iv, t0) for tv in t_fig4]), p0=[nc_PT(t_UV, Iv, t0), 2*beta1*Iv])[0][1] for Iv in I_fig4]
    sl_pt, ic_pt = np.polyfit(I_fig4, R_pt, 1)
    print(f"  {lbl:24s}: tau_eff(I_dark) = {teff*1e6:5.2f} us ({1e6/R_dark/(teff*1e6):5.1f}x short) | "
          f"d(ln n)/d(ln I) = {exp_slope:.3f}, B2_fit = {p3b[2]:.2e} (<0!) | Fig.4b slope = {sl_pt/beta1:.2f}x beta1")
    assert p3b[2] < 0 and abs(exp_slope + 0.55) < 0.1

# 5D. Exact s-Wave Quantum Reflection Ceiling (Extending Jozwiak & Karman 2026)
enh_max = 1.0 / k_mean_abar
print(f"\n5D. Exact s-Wave vdW Quantum-Reflection Ceiling (C^-2(E, a_bg) >= k*abar, f_long-independent):")
print(f"  Max enhancement = 1/<k*abar>_MB = {enh_max:.2f}x -> tau_QR <= {tau_Kendrick*enh_max*1e9:.1f} ns (Kendrick), "
      f"{tau_Croft*enh_max*1e9:.1f} ns (Croft), {tau_288_ref*1e6*enh_max:.1f} us (288-spin)")

# ==============================================================================
# 6. SYMMETRY-BREAKING, SPIN COUNTING, LIU (2025) JOINT BOUND & ARTIFACT AUDIT
# ==============================================================================
print("\n" + "=" * 78)
print("6. FIELD MIXING, OPEN CHANNELS, LIU (2025) JOINT BOUND & TABLE S1 AUDIT")
print("=" * 78)

# 6A. Exact Man-Groenenboom-Karman (2022) E_{Omega=1}
def E_omega1_Vcm(rho0_K, Sd_D2ps):
    return np.sqrt(hbar) / (2.0 * np.sqrt((Sd_D2ps * debye**2 * 1e-12) * (rho0_K / kB))) / 100.0

print("6A. Man-Groenenboom-Karman (2022) Eq. (S18) Electric-Field Mixing Threshold E_{Omega=1}:")
for lbl, rho_K in [("Kendrick (6.81 ns)", rho_Kendrick), ("Croft (4.85 ns)", rho_Croft), ("Full 288-spin (2.0 us)", tau_288_ref/(2*np.pi*hbar)*kB)]:
    E_lo = E_omega1_Vcm(rho_K, 0.50)
    E_hi = E_omega1_Vcm(rho_K, 0.053)
    print(f"  {lbl:24s}: E_(Omega=1) = {E_lo:7.1f} - {E_hi:7.1f} V/cm (S_d = 0.50 - 0.053 D^2 ps) | Omega(17 V/cm) = {17/E_hi:.4f} - {17/E_lo:.4f}")

# 6B. Exact Spin-State Counts & Open Exit Channel Suppression (d-wave barrier)
tot_spin, mf_all, mf_sym, mf_asym = 0, 0, 0, 0
for mK_i in range(-4, 5):
    for mS_i in (-0.5, 0.5):
        for I12 in (0, 1, 2, 3):
            for m12 in range(-I12, I12 + 1):
                tot_spin += 1
                if abs((mK_i + mS_i + m12) + 2.5) < 1e-9:
                    mf_all += 1
                    if I12 in (1, 3): mf_sym += 1
                    else: mf_asym += 1
assert tot_spin == 288 and mf_all == 28 and mf_sym == 17 and mf_asym == 11

def V_bar_K(L):
    return 0.0 if L == 0 else (2.0 / (3.0 * np.sqrt(3.0))) * (hbar**2 * L * (L + 1) / (2.0 * mu)) ** 1.5 / np.sqrt(C6_SI) / kB

g_Rb_nuc = 2.751818 / 1.5
rho_K_even, rho_K_odd = 70.0 / 0.995, 71.0 / 0.995
tau_MF_Jr0 = 2.0 * np.pi * hbar * ((mf_sym * rho_K_odd + mf_asym * rho_K_even) / kB)
print(f"\n6B. Spin Counting & Exothermic d-Wave Channel Suppression:")
print(f"  Spin states: total = {tot_spin}, M_F=-5/2 subspace = {mf_all} (Rb-sym I12=1,3: {mf_sym}; Rb-asym I12=0,2: {mf_asym})")
print(f"  Conserved J_r=0, M_F=-5/2 RRKM lifetime = {tau_MF_Jr0*1e9:.1f} ns; 288-state benchmark = {288*tau_Kendrick*1e6:.2f} us (~2.0 us)")
print(f"  Centrifugal barriers: V(L=1) = {V_bar_K(1)*1e6:.2f} uK, V(L=2) = {V_bar_K(2)*1e6:.2f} uK")
for B_G in [30.0, 300.0, 542.0]:
    dE_Hz = g_Rb_nuc * mu_N * (B_G * 1e-4) / h
    E_J = dE_Hz * h
    R_b = (6.0 * mu * C6_SI / (hbar**2 * 6.0)) ** 0.25
    ft = lambda R: hbar**2 * 6.0 / (2.0 * mu * R**2) - C6_SI / R**6 - E_J
    R1 = brentq(ft, 0.1 * R_b, R_b)
    R2 = brentq(ft, R_b, 1000.0 * R_b)
    S_wkb = quad(lambda R: np.sqrt(max(0.0, 2.0 * mu * ft(R))) / hbar, R1, R2)[0]
    P_wkb = np.exp(-2.0 * S_wkb)
    print(f"  B = {B_G:5.1f} G: dE(-4,1/2->-4,3/2) = {dE_Hz/1e3:6.2f} kHz ({E_J/kB*1e6:5.2f} uK) -> WKB L=2 tunnel P = {P_wkb:.3e}")

# 6C. Joint Centrifugal-Barrier Bound on J_r Scrambling from Liu et al. (2025) |2,2>
nu_hf_Rb = 6.8346826109e9
g_S, g_I_muB = 2.00231930436, -0.0009951414
B_30_T = 30.0e-4
x_BR = (g_S - g_I_muB) * mu_B * B_30_T / (h * nu_hf_Rb)
E_22 = 0.375 * nu_hf_Rb + (0.5 * g_S + 1.5 * g_I_muB) * mu_B * B_30_T / h
E_11 = -0.125 * nu_hf_Rb + g_I_muB * mu_B * B_30_T / h - 0.5 * nu_hf_Rb * np.sqrt(1.0 + x_BR + x_BR**2)
dE_22_11 = E_22 - E_11
D_KRb = 1.05e3
L_max_N = {}
print(f"\n6C. Joint Centrifugal-Barrier Constraint from Liu et al. (2025) |2,2> -> |1,1> (B = 30 G):")
print(f"  Exact Breit-Rabi release: {dE_22_11/1e9:.6f} GHz ({dE_22_11*h/kB*1e3:.2f} mK)")
for N in [0, 1, 2]:
    ker_K = (dE_22_11 - (B_KRb * N * (N + 1) - D_KRb * (N * (N + 1))**2)) * h / kB
    Lm = 0
    while V_bar_K(Lm + 1) <= ker_K:
        Lm += 1
    L_max_N[N] = Lm
    print(f"  N = {N}: KER = {ker_K*1e3:7.3f} mK -> L_max = {Lm:2d} (V(L_max)={V_bar_K(Lm)*1e3:.2f} mK, V(L_max+1)={V_bar_K(Lm+1)*1e3:.2f} mK)")
assert L_max_N == {0: 27, 1: 23, 2: 8}

print(f"  {'J_r,max':>7s} {'rho_rel':>8s} {'N_open':>7s} {'P(N=2)':>7s} {'P(N=1)':>7s} {'P(N=0)':>7s} {'tau_22(ns)':>11s} {'tau_11(us)':>11s}")
for Jmax in [0, 6, 8, 10, 15, 20, 30, 50]:
    rho_s = sum((Jr + 1) if (Jr % 2 == 0) else Jr for Jr in range(Jmax + 1))
    op = {0: 0, 1: 0, 2: 0}
    for Jr in range(Jmax + 1):
        for N in (0, 1, 2):
            for L in range(abs(Jr - N), Jr + N + 1):
                if (N + L) % 2 == 0 and L <= L_max_N[N]:
                    op[N] += 1
    tot_op = sum(op.values())
    print(f"  {Jmax:7d} {rho_s:8d} {tot_op:7d} {op[2]/tot_op:7.3f} {op[1]/tot_op:7.3f} {op[0]/tot_op:7.3f} {tau_Kendrick*1e9*rho_s/tot_op:11.2f} {tau_Kendrick*1e6*rho_s:11.3f}")

# 6D. Nichols SM Table S1 Audit & Non-Two-Body Bounds
I_t1 = 31.7
R_ph = beta1 * I_t1 / 1e6
R_ph_e = beta1_err * I_t1 / 1e6
print("\n6D. Nichols SM Table S1 Audit (I_tot = 31.7 W/cm^2) & Kinematics / 3BR Bounds:")
for lbl, R_m, R_e in [("17 V/cm, 30 G", 0.018, 0.002), ("343 V/cm, 30 G", 0.018, 0.002), ("343 V/cm, 300 G", 0.017, 0.002)]:
    ti = R_m - R_ph
    te = np.hypot(R_e, R_ph_e)
    t_lo_2s = 1.0 / (ti + 2.0 * te)
    print(f"  {lbl:16s}: beta1*I = {R_ph:.4f} ({100*R_ph/R_m:.1f}% of R={R_m:.3f}), tau_c^-1 = {ti:.4f}+/-{te:.4f} us^-1 -> 2-sigma tau_c >= {t_lo_2s:.0f} us")
v_th_c = np.sqrt(kBT / M_tot)
K3_vdw = (hbar / mu) * (abar**4) * 1e12  # cm^6/s
print(f"  Kinematics over 0.39 ms: drift = {v_th_c*tau_c*1e6:.2f} um, grav sag = {0.5*g_grav*tau_c**2*1e6:.2f} um (UV waist 175x280 um)")
print(f"  3BR scale: (hbar/mu)*abar^4 = {K3_vdw:.2e} cm^6/s -> ratio (K3_vdw*n_a)/k_ma at 4.1e11 cm^-3 = {K3_vdw*4.1e11/k_ma:.2e}")

elapsed = time.perf_counter() - t_start
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED. Total runtime: {elapsed:.2f} s")
print("=" * 78)
