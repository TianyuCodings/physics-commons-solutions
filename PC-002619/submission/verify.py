#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-2619 (Revised):
"Semi-microscopic kinetic theory of inverse-excess-energy conduction-electron
 relaxation times in Ta2NiSe5"

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no network, no external files).
Expected runtime: ~110-125 seconds.

Reproduces and verifies every quantitative claim in SOLUTION.md, including all
three reviewer revisions:
  1. Experimental digitization summary & 1.43x Fresnel incident/transmitted fluence
     reconciliation (Mor 2022 Fig. 3c,d & inset; Larkin 2017; Golez 2022), plus
     Larkin (2018) Table II IR phonon sum rules and zero-free-parameter polar
     Frohlich cooling power.
  2. Part A: Quantitative refutation of pure single-particle G0W0/RPA lifetime
     (isotropic 2D Dirac RPA + realistic anisotropic quasi-1D/2D Ta2NiSe5),
     NOW INCLUDING the exact nontrivial same-band 1D cosine e-e channel
     k2 = pi/a - k1 (exact trigonometric factorization, FGR Jacobian match to
     Lindhard root 2, uniform-grid benchmark reproducing ~75 fs at 1.25 eV,
     F=1.122, Te=3500 K, converged singularity-free Gauss-Legendre w>0 and all-w
     rates, IR-finite energy-redistribution time, and exact detailed-balance /
     energy-conservation check).
  3. Part B: DOS sum rules, high-T metallic flat-DOS e-ph normalization, zero-param
     polar Frohlich bound, and zero-param 3D BZ-integrated dynamical RPA screening
     S_def(Te) & S_pol(Te) at hw_rms = 22.5 meV.
  4. Part C: Transparent ablation and sensitivity analysis of the calibrated
     coupled hot-carrier ODE and non-thermal BKE:
       - Strict fixed-parameter ablation at common lam*<w^2> = 950 and 540 meV^2;
       - Deterministic 1-parameter optimal-refit ablation (minimizing 8-fluence
         MAPE over lam*<w^2>) across all 8 subsets of {HP, RPA, Rec};
       - 2-parameter (N_sc, lam*<w^2>) trade-off scan proving that HP + RPA are
         both required while beta_CB recombination is not required by Fig. 3 alone;
       - Strict 1-at-a-time fixed-parameter sensitivity envelope around Fiducial M4
         (including N_sc = 2, 4, 6 and fA = 0.60 at fixed lam, N_sc) plus an
         explicitly labeled refitted fA = 0.60 row;
       - Full Non-Thermal BKE at both common lam*<w^2> = 950 and calibrated
         1050 meV^2, plus closed total energy conservation check.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "2")

import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import curve_fit, minimize_scalar
from scipy.ndimage import gaussian_filter1d
from scipy.special import erfc, erfcx

t_start = time.time()

# =============================================================================
# Physical & Crystal Constants (eV, Angstrom, fs)
# =============================================================================
HBAR = 0.6582119569       # eV * fs
KB = 8.617333262e-5       # eV / K
E2 = 14.3996454784        # e^2 / (4 pi eps_0) in eV * A

# Sunshine & Ibers (1985); Larkin et al. (2018, Table I); Monney et al. (2020)
A_X = 3.496               # A, along Ta-Ni chains (a-axis)
B_Y = 12.829              # A, out-of-plane stacking (b-axis, 2 layers/cell)
C_Z = 15.641              # A, in-plane perp chains (c-axis, 2 chains/cell)
D_CHAIN = C_Z / 2.0       # 7.8205 A
D_LAYER = B_Y / 2.0       # 6.4145 A
V_FU = A_X * B_Y * C_Z / 4.0      # 175.38 A^3 per formula unit (Z = 4)
A_PERP = V_FU / A_X               # 50.165 A^2 cross-sectional area per f.u.
N_FU_3D = 1.0 / V_FU              # 5.702e-3 A^-3 = 5.702e21 cm^-3
N_FU_2D = 2.0 / (A_X * C_Z)       # 3.658e-2 A^-2 = 3.658e14 cm^-2 per layer

# Larkin et al. (2017, 2018) electronic background permittivity below the gap (~100 K)
EPS_INF_A = 55.0
EPS_INF_C = 14.0
EPS_INF_B = 7.0

# =============================================================================
# Digitized Experimental Data from Mor et al. (arXiv:2208.14574, Fig. 3c,d & inset)
# =============================================================================
F_INSET = np.array([0.0410, 0.0861, 0.1721, 0.3443, 0.5142, 0.6270, 0.7618, 1.1217])
A_INSET = np.array([30.72,  43.13,  59.44,  87.77, 113.09, 133.20, 139.23, 179.92])

F_LEGEND = np.array([0.12, 0.24, 0.36, 0.44])
A_DASHED = np.array([66.0, 88.5, 112.5, 127.5])  # Fig. 3(c) dashed curve at F_leg=0.24: 89.5 fs*eV

# Fig. 3(c) all 20 digitized data points at F_leg = 0.24 mJ/cm^2 (F_inc = 0.344 mJ/cm^2)
E_3C = np.array([
    0.1480, 0.2098, 0.2691, 0.3237, 0.3812, 0.4332, 0.4948, 0.5530, 0.5665, 0.6109,
    0.6632, 0.6981, 0.7276, 0.7853, 0.8439, 0.9016, 0.9749, 1.0176, 1.1105, 1.2466
])
T_3C = np.array([
    624.5, 466.7, 357.2, 280.4, 247.2, 205.5, 160.7, 133.8, 217.2, 129.8,
    102.8, 118.3,  96.8,  82.7,  84.6,  67.7,  66.6,  41.4,  63.4,  57.7
])
S_3C = np.array([
     50.0,  50.0,  50.0,  48.0,  48.0,  46.0,  45.0,  45.0,  55.0,  45.0,
     45.0,  45.0,  45.0,  45.0,  45.0,  45.0,  45.0,  45.0,  45.0,  45.0
])

def fmt_list(arr, dec=1):
    return "[" + ", ".join("inf" if np.isinf(float(x)) else f"{float(x):.{dec}f}" for x in arr) + "]"

# =============================================================================
# CHECK 1: FLUENCE RECONCILIATION & LARKIN (2018) Ta2NiSe5 PHONON SUM RULES
# =============================================================================
print("=" * 78)
print("CHECK 1: FLUENCE RECONCILIATION & LARKIN (2018) Ta2NiSe5 PHONON SUM RULES")
print("=" * 78)

ratios_F = F_INSET[2:6] / F_LEGEND
n_155 = 3.09 + 2.56j  # Larkin (2017) / Golez (2022) at 1.55 eV, E || a
def fresnel_Rp(n_c, deg):
    th = np.radians(deg)
    cos_t = np.sqrt(1.0 - (np.sin(th) / n_c)**2)
    rp = (n_c * np.cos(th) - cos_t) / (n_c * np.cos(th) + cos_t)
    return float(abs(rp)**2)
Rp45, Rp50 = fresnel_Rp(n_155, 45.0), fresnel_Rp(n_155, 50.0)
delta_opt_nm = (1239.84198 / 1.55) / (4.0 * np.pi * n_155.imag)  # 24.86 nm
dn_dF_lin = ((1.0 - 0.32) * 6.241509e15 / (delta_opt_nm * 1e-7 * (N_FU_3D * 1e24))) / 1.55
print(f"  Fig. 3(d) inset/legend fluence ratios: {fmt_list(ratios_F, 4)} (mean = {ratios_F.mean():.4f})")
print(f"  Larkin n(1.55 eV) = 3.09 + 2.56i => delta_opt = {delta_opt_nm:.2f} nm, "
      f"Rp(45-50 deg) = {Rp45:.3f}-{Rp50:.3f}, 1/(1-Rp) = {1/(1-Rp45):.3f}-{1/(1-Rp50):.3f}")
print(f"  Linear photodoping calibration (Rp=0.32, delta=24.86 nm): {dn_dF_lin:.3f} e/f.u. per mJ/cm^2 (Golez Table I: 0.20)")
assert np.allclose(ratios_F, 1.430, atol=0.01), "Fluence ratio mismatch"
assert 24.5 < delta_opt_nm < 25.2 and abs(dn_dF_lin - 0.20) < 0.015

p_3c, _ = curve_fit(lambda E, A, p: A / E**p, E_3C, T_3C, sigma=S_3C, p0=[85.0, 1.0])
p_sh, _ = curve_fit(lambda E, A, E0: A / (E - E0), E_3C, T_3C, sigma=S_3C, p0=[85.0, 0.0])
p_in, _ = curve_fit(lambda F, a0, c, al: a0 + c * F**al, F_INSET, A_INSET, p0=[10.0, 160.0, 0.65])
r2_in = 1.0 - np.sum((A_INSET - (p_in[0] + p_in[1]*F_INSET**p_in[2]))**2) / np.sum((A_INSET - A_INSET.mean())**2)
rmse_emp_1 = float(np.sqrt(np.mean((89.5 / E_3C - T_3C)**2)))
rmse_emp_p = float(np.sqrt(np.mean((p_3c[0] / E_3C**p_3c[1] - T_3C)**2)))
print(f"  Mor Fig. 3(c) fits: p=1 (a=89.5) RMSE={rmse_emp_1:.1f} fs; A/(E-EF)^p => p={p_3c[1]:.3f} (RMSE={rmse_emp_p:.1f} fs); E0={p_sh[1]:+.4f} eV")
print(f"  Mor Fig. 3(d) inset fit: a(F) = {p_in[0]:.2f} + {p_in[1]:.2f} * F^{p_in[2]:.3f} fs*eV (R^2 = {r2_in:.4f})")

LARKIN2018_A = [
    (0.00471, 0.55, 0.00037), (0.01400, 10.92, 0.00062), (0.01674, 6.21, 0.00040),
    (0.01861, 0.95, 0.00020), (0.02126,  0.93, 0.00020), (0.02610, 0.28, 0.00029),
]
LARKIN2018_C = [
    (0.00471, 0.55, 0.00037), (0.01088, 6.90, 0.00031), (0.01267, 8.32, 0.00113),
    (0.01824, 1.56, 0.00022), (0.02105, 1.14, 0.00027), (0.02249, 4.39, 0.00025),
    (0.02589, 0.71, 0.00026), (0.02622, 0.95, 0.00033), (0.03005, 0.54, 0.00029),
    (0.03463, 0.96, 0.00045),
]
BU_CALC_MEV = np.array([4.37, 11.65, 12.89, 17.40, 19.27, 20.51, 22.25, 26.13, 28.01, 29.27, 35.64])
hw_rms_mev = float(np.sqrt(np.mean(BU_CALC_MEV**2)))
print(f"  Larkin (2018, Table II) Ta2NiSe5 11 Bu modes: 4.37-35.64 meV, RMS = {hw_rms_mev:.2f} meV (used: 22.5 meV)")

def delta_eps_ph(w, modes):
    w = np.asarray(w, dtype=np.complex128)
    out = np.zeros_like(w)
    for w0, de, g in modes:
        out += de * w0**2 / (w0**2 - w**2 - 1j * g * w)
    return out

w_sr = np.linspace(0.003, 0.045, 4201)
ea_ph = EPS_INF_A + delta_eps_ph(w_sr, LARKIN2018_A)
ec_ph = EPS_INF_C + delta_eps_ph(w_sr, LARKIN2018_C)
sr_a = float((2.0 / np.pi) * np.trapezoid((-1.0 / ea_ph).imag / w_sr, w_sr))
sr_c = float((2.0 / np.pi) * np.trapezoid((-1.0 / ec_ph).imag / w_sr, w_sr))
ex_a = 1.0 / EPS_INF_A - 1.0 / (EPS_INF_A + sum(m[1] for m in LARKIN2018_A))
ex_c = 1.0 / EPS_INF_C - 1.0 / (EPS_INF_C + sum(m[1] for m in LARKIN2018_C))
print(f"  Larkin (2018) Frohlich sum rule a-axis: {sr_a:.5f} vs exact {ex_a:.5f} (err {abs(sr_a-ex_a)/ex_a*100:.2f}%)")
print(f"  Larkin (2018) Frohlich sum rule c-axis: {sr_c:.5f} vs exact {ex_c:.5f} (err {abs(sr_c-ex_c)/ex_c*100:.2f}%)")
assert abs(sr_a - ex_a) / ex_a < 0.01 and abs(sr_c - ex_c) / ex_c < 0.01

# =============================================================================
# CHECK 2 (PART A): SINGLE-PARTICLE G0W0/RPA REFUTATION & k2 = pi/a - k1 CHANNEL
# =============================================================================
print("\n" + "=" * 78)
print("CHECK 2 (PART A): SINGLE-PARTICLE G0W0/RPA & k2 = pi/a - k1 SAME-BAND CHANNEL")
print("=" * 78)

# 2a. Isotropic 2D Dirac RPA (Hwang, Hu, Das Sarma 2007)
def pi_2d_dirac_T0(q, w, Ef, vF, g=4):
    q, w = np.broadcast_arrays(np.asarray(q, float), np.asarray(w, float))
    vq = vF * q
    D0 = g * Ef / (2.0 * np.pi * vF**2)
    pref = g * q**2 / (16.0 * np.pi)
    xp = (2.0 * Ef + w) / vq
    xm = (2.0 * Ef - w) / vq
    G1 = lambda x: np.maximum(x, 1.0) * np.sqrt(np.maximum(0.0, np.maximum(x, 1.0)**2 - 1.0)) - np.arccosh(np.maximum(x, 1.0))
    G2 = lambda x: np.clip(x, -1.0, 1.0) * np.sqrt(np.maximum(0.0, 1.0 - np.clip(x, -1.0, 1.0)**2)) - np.arccos(np.clip(x, -1.0, 1.0))
    re_p = np.zeros_like(vq); im_p = np.zeros_like(vq)
    sl = w < vq
    if np.any(sl):
        s = np.sqrt(np.maximum(1e-30, vq[sl]**2 - w[sl]**2))
        pf = pref[sl] / s
        re_p[sl] = -D0 + pf * (np.where(xm[sl] < 1.0, G2(xm[sl]), 0.0) + np.where(xp[sl] < 1.0, G2(xp[sl]), 0.0))
        im_p[sl] = -pf * (np.where(xp[sl] > 1.0, G1(xp[sl]), 0.0) - np.where(xm[sl] > 1.0, G1(xm[sl]), 0.0))
    tl = ~sl
    if np.any(tl):
        s = np.sqrt(np.maximum(1e-30, w[tl]**2 - vq[tl]**2))
        pf = pref[tl] / s
        re_p[tl] = -D0 + pf * (G1(xp[tl]) - np.where(xm[tl] > 1.0, G1(xm[tl]), 0.0) - np.where(xm[tl] < -1.0, G1(-xm[tl]), 0.0))
        im_p[tl] = np.where(xm[tl] > 1.0, 0.0, np.where(xm[tl] >= -1.0, pf * G2(xm[tl]), -pf * np.pi))
    return re_p + 1j * im_p

def tau_2d_dirac_rpa(E_list, n_2d, vF=2.6, eps_bg=15.0, g=4):
    kF = np.sqrt(4.0 * np.pi * n_2d / g)
    Ef = vF * kF
    taus = []
    for E in E_list:
        if E <= Ef + 1e-4:
            taus.append(np.inf); continue
        k = E / vF
        kp = np.linspace(kF + 1e-5, k - 1e-5, 120)
        th = np.linspace(1e-4, np.pi - 1e-4, 180)
        KP, TH = np.meshgrid(kp, th, indexing='ij')
        Q = np.sqrt(k**2 + KP**2 - 2.0 * k * KP * np.cos(TH))
        W = vF * (k - KP)
        Vq = 2.0 * np.pi * E2 / (eps_bg * Q)
        eps_rpa = 1.0 - Vq * pi_2d_dirac_T0(Q, W, Ef, vF, g=g) + 1e-3j
        loss = (-1.0 / eps_rpa).imag
        im_sig = (2.0 / (2.0 * np.pi)**2) * np.sum(KP * 0.5 * (1.0 + np.cos(TH)) * Vq * loss) * (kp[1]-kp[0]) * (th[1]-th[0])
        taus.append(HBAR / (2.0 * im_sig))
    return np.array(taus), Ef

def n_ex_fu_cal(F_inc, fA=0.60, Fc=0.30):
    return 0.20 * (fA * Fc * (1.0 - np.exp(-F_inc / Fc)) + (1.0 - fA) * F_inc)

E_chk = np.array([0.44, 0.84, 1.25])
t_d_lo, Ef_lo = tau_2d_dirac_rpa(E_chk, n_ex_fu_cal(0.041) * N_FU_2D)
t_d_hi, Ef_hi = tau_2d_dirac_rpa(E_chk, n_ex_fu_cal(1.122) * N_FU_2D)
print(f"  [Model A1: Isotropic 2D Dirac RPA] E = [0.44, 0.84, 1.25] eV:")
print(f"    F=0.041 (Ef={Ef_lo:.3f} eV): tau = {fmt_list(t_d_lo, 1)} fs (EXP: [69.8, 36.6, 24.6])")
print(f"    F=1.122 (Ef={Ef_hi:.3f} eV): tau = {fmt_list(t_d_hi, 1)} fs (EXP: [408.9, 214.2, 143.9])")
print(f"    -> WRONG FLUENCE SIGN at 1.25 eV: {t_d_lo[-1]:.1f} -> {t_d_hi[-1]:.1f} fs (factor {t_d_hi[-1]/t_d_lo[-1]:.2f}x vs EXP 5.86x!)")
assert t_d_hi[-1] < t_d_lo[-1] / 2.5

# 2b. Exact trigonometric factorization & FGR Jacobian verification for 1D cosine e-e kinematics
rng = np.random.default_rng(42)
k1_t = rng.uniform(-np.pi/A_X, np.pi/A_X, 1000)
k2_t = rng.uniform(-np.pi/A_X, np.pi/A_X, 1000)
q_t  = rng.uniform(-np.pi/A_X, np.pi/A_X, 1000)
eps_1d = lambda k: 2.0 * 0.72 * (1.0 - np.cos(k * A_X))
res_trig = np.max(np.abs(
    (eps_1d(k1_t) + eps_1d(k2_t) - eps_1d(k1_t - q_t) - eps_1d(k2_t + q_t))
    - 8.0 * 0.72 * np.sin(0.5*q_t*A_X) * np.cos(0.5*(k1_t+k2_t)*A_X) * np.sin(0.5*(k1_t-k2_t-q_t)*A_X)
))
k2_r2 = np.pi / A_X - k1_t
dD_dk2 = (eps_1d(k2_r2 + 1e-7) - eps_1d(k2_r2 + 1e-7 + q_t) - (eps_1d(k2_r2 - 1e-7) - eps_1d(k2_r2 - 1e-7 + q_t))) / 2e-7
ds_t = 4.0 * 0.72 * np.sin(0.5 * np.abs(q_t) * A_X)
s_t = np.where(ds_t > 1e-12, (eps_1d(k1_t) - eps_1d(k1_t - q_t)) / ds_t, 0.0)
jac_r2 = ds_t * A_X * np.sqrt(np.maximum(0.0, 1.0 - s_t**2))
res_jac = np.max(np.abs(np.abs(dD_dk2) - jac_r2))
# Verify detailed-balance cancellation on f_FD for k2 = pi/a - k1:
k1p_t = k1_t - q_t; k2p_t = k2_r2 + q_t
E1_t, E2_t, E1p_t, E2p_t = eps_1d(k1_t), eps_1d(k2_r2), eps_1d(k1p_t), eps_1d(k2p_t)
kT_db = KB * 3500.0; mu_db = -0.505
f_fd = lambda E: 1.0 / (np.exp(np.clip((E - mu_db)/kT_db, -60, 60)) + 1.0)
res_db = np.max(np.abs(f_fd(E1_t)*f_fd(E2_t)*(1-f_fd(E1p_t))*(1-f_fd(E2p_t)) - f_fd(E1p_t)*f_fd(E2p_t)*(1-f_fd(E1_t))*(1-f_fd(E2_t))))
res_econs = np.max(np.abs((E1_t + E2_t) - (E1p_t + E2p_t)))
print(f"  [1D Cosine e-e Kinematics Check (k2 = pi/a - k1)]:")
print(f"    Trig factorization max residual = {res_trig:.2e} eV | FGR vs Lindhard-root2 Jacobian diff = {res_jac:.2e}")
print(f"    Pair energy conservation max |E1+E2-E1'-E2'| = {res_econs:.2e} eV | Thermal detailed-balance residual = {res_db:.2e}")
assert res_trig < 1e-13 and res_jac < 1e-7 and res_econs < 1e-13 and res_db < 1e-15

# 2c. Realistic Anisotropic Quasi-1D/2D Ta2NiSe5 G0W0/RPA (Larkin 2017 Table III + exact 1D Lindhard roots)
def eps_larkin_a(w):
    w = np.asarray(w, dtype=np.complex128)
    ir = (3.828 - 1j*(-6.789)*w) / (0.450**2 - 1j*0.285*w - w**2) \
       + (0.154 - 1j*( 2.475)*w) / (0.238**2 - 1j*0.129*w - w**2) \
       + (0.356 - 1j*( 4.314)*w) / (0.332**2 - 1j*0.111*w - w**2)
    bg = np.full_like(w, 1.5 + 0j)
    for S, w0, g in [(7.2, 1.06, 0.55), (6.8, 1.45, 0.42), (165.0, 3.40, 1.80)]:
        bg += S / (w0**2 - 1j*g*w - w**2)
    return (ir.real + bg.real) + 1j * np.where(w.real < 0.16, 0.0, np.maximum(0.0, ir.imag) + np.maximum(0.0, bg.imag))

def eps_larkin_c(w):
    w = np.asarray(w, dtype=np.complex128)
    val = 1.8 + 28.0 / (1.95**2 - 1j*0.55*w - w**2) + 85.0 / (4.3**2 - 1j*2.0*w - w**2)
    return val.real + 1j * np.where(w.real < 0.20, 0.0, np.maximum(0.0, val.imag))

def eps_larkin_b(w):
    w = np.asarray(w, dtype=np.complex128)
    val = 1.8 + 130.0 / (5.1**2 - 1j*2.2*w - w**2)
    return val.real + 1j * np.where(w.real < 0.30, 0.0, np.maximum(0.0, val.imag))

def solve_mu_1d(n_fu, Te_eV, t_hop, g_deg):
    ks = np.linspace(-np.pi/A_X, np.pi/A_X, 1000, endpoint=False)
    E = 2.0 * t_hop * (1.0 - np.cos(ks * A_X))
    lo, hi = -2.5, 4.0 * t_hop
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if g_deg * np.mean(1.0 / (np.exp(np.clip((E - mid)/Te_eV, -60, 60)) + 1.0)) < n_fu: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)

def pi_1d_split(qx_arr, w_arr, mu, Te_eV, t_hop, g_deg):
    """Exact 1D cosine Lindhard polarizability separated into Re(Pi), Im(Pi_root1: swap), Im(Pi_root2: k2=pi/a-k1)."""
    qx_arr = np.asarray(qx_arr, float); w_arr = np.asarray(w_arr, float)
    im1 = np.zeros_like(qx_arr); im2 = np.zeros_like(qx_arr); re_o = np.zeros_like(qx_arr)
    nk = 400
    ks = np.linspace(-np.pi/A_X, np.pi/A_X, nk, endpoint=False)
    dk = 2.0 * np.pi / (A_X * nk)
    Ek = 2.0 * t_hop * (1.0 - np.cos(ks * A_X))
    fk = 1.0 / (np.exp(np.clip((Ek - mu)/Te_eV, -60, 60)) + 1.0)
    pref = g_deg / A_PERP
    for i in range(len(qx_arr)):
        q = abs(qx_arr[i]); w = w_arr[i]
        ds = 4.0 * t_hop * np.sin(0.5 * q * A_X)
        if ds > 1e-12:
            s = w / ds
            if abs(s) < 1.0 - 1e-10:
                th1 = np.arcsin(s); jac = ds * A_X * np.sqrt(1.0 - s*s)
                for idx_r, th in enumerate((th1, np.pi - th1)):
                    E1 = 2.0 * t_hop * (1.0 - np.cos(th - 0.5 * q * A_X))
                    f1 = 1.0 / (np.exp(np.clip((E1 - mu)/Te_eV, -60, 60)) + 1.0)
                    f2 = 1.0 / (np.exp(np.clip((E1 + w - mu)/Te_eV, -60, 60)) + 1.0)
                    val = pref * (-0.5 * (f1 - f2) / jac)
                    if idx_r == 0: im1[i] = val
                    else:          im2[i] = val
        Ek_p = 2.0 * t_hop * (1.0 - np.cos((ks + q) * A_X))
        fk_p = 1.0 / (np.exp(np.clip((Ek_p - mu)/Te_eV, -60, 60)) + 1.0)
        dEk = w + Ek - Ek_p
        re_o[i] = pref * np.sum((fk - fk_p) * dEk / (dEk**2 + 0.015**2)) * dk / (2.0 * np.pi)
    return re_o, im1, im2

def gw_ta2nise5(E_list, F_inc, Te_K=1000.0):
    """Uniform-grid G0W0/RPA rates (w > 10 meV): background interband, intraband e-h, and same-band k2=pi/a-k1."""
    nf = n_ex_fu_cal(F_inc); Te_eV = KB * Te_K
    mu_e = solve_mu_1d(nf, Te_eV, 0.72, 4.0)
    mu_h = solve_mu_1d(nf, Te_eV, 0.30, 2.0)
    nz, ny = 18, 18
    qz = np.linspace(0.5*np.pi/(D_CHAIN*nz), np.pi/D_CHAIN, nz)
    qy = np.linspace(0.5*np.pi/(D_LAYER*ny), np.pi/D_LAYER, ny)
    QZ, QY = np.meshgrid(qz, qy, indexing='ij')
    wt_p = 4.0 * (np.pi/(D_CHAIN*nz)) * (np.pi/(D_LAYER*ny)) / (2.0 * np.pi)**2
    g_bg, g_eh, g_ee2 = [], [], []
    for E in E_list:
        kx = np.arccos(np.clip(1.0 - (E - 0.22)/1.44, -1.0, 1.0)) / A_X
        kxp = np.linspace(-kx + 0.004, kx - 0.006, 100)
        dkxp = kxp[1] - kxp[0]
        Ep = 0.22 + 1.44 * (1.0 - np.cos(kxp * A_X))
        qx = kx - kxp; w = E - Ep
        ea, ec, eb = eps_larkin_a(w), eps_larkin_c(w), eps_larkin_b(w)
        re_e, im1_e, im2_e = pi_1d_split(qx, w, mu_e, Te_eV, 0.72, 4.0)
        re_h, im1_h, im2_h = pi_1d_split(qx, w, mu_h, Te_eV, 0.30, 2.0)
        Pi_e = re_e + 1j*(im1_e + im2_e); Pi_h = re_h + 1j*(im1_h + im2_h)
        fe_p = 1.0 / (np.exp(np.clip((Ep - 0.22 - mu_e)/Te_eV, -60, 60)) + 1.0)
        nB100 = 1.0 / (np.exp(np.clip(w/(KB*100.0), 1e-4, 60)) - 1.0)
        nBTe  = 1.0 / (np.exp(np.clip(w/Te_eV, 1e-4, 60)) - 1.0)
        sb, sh, see = 0.0, 0.0, 0.0
        for i in range(len(kxp)):
            if w[i] < 0.01: continue
            D_bg = qx[i]**2 * ea[i] + QZ**2 * ec[i] + QY**2 * eb[i]
            D_tot = D_bg - 4.0 * np.pi * E2 * (Pi_e[i] + Pi_h[i])
            inv2 = 1.0 / (D_tot.real**2 + D_tot.imag**2 + 1e-24)
            sb  += (dkxp/(2*np.pi)) * np.sum(4*np.pi*E2*np.maximum(0.0, D_bg.imag)*inv2) * wt_p * (1 + nB100[i] - fe_p[i])
            sh  += (dkxp/(2*np.pi)) * np.sum(4*np.pi*E2*np.maximum(0.0, -4*np.pi*E2*Pi_h[i].imag)*inv2) * wt_p * (1 + nBTe[i] - fe_p[i])
            see += (dkxp/(2*np.pi)) * np.sum(4*np.pi*E2*np.maximum(0.0, -4*np.pi*E2*im2_e[i])*inv2) * wt_p * (1 + nBTe[i] - fe_p[i])
        g_bg.append(2.0*sb/HBAR); g_eh.append(2.0*sh/HBAR); g_ee2.append(2.0*see/HBAR)
    return np.array(g_bg), np.array(g_eh), np.array(g_ee2)

def ee2_converged_gl(E, F_inc, Te_K, w_min=0.01, nz=24):
    """Singularity-free Gauss-Legendre integration for k2=pi/a-k1 channel (w>w_min, all |w|>w_min, and IR-finite tau_E)."""
    nf = n_ex_fu_cal(F_inc); Te_eV = KB * Te_K
    mu_e = solve_mu_1d(nf, Te_eV, 0.72, 4.0)
    mu_h = solve_mu_1d(nf, Te_eV, 0.30, 2.0)
    qz = np.linspace(0.5*np.pi/(D_CHAIN*nz), np.pi/D_CHAIN, nz)
    qy = np.linspace(0.5*np.pi/(D_LAYER*nz), np.pi/D_LAYER, nz)
    QZ, QY = np.meshgrid(qz, qy, indexing='ij')
    wt_p = 4.0*(np.pi/(D_CHAIN*nz))*(np.pi/(D_LAYER*nz))/(2*np.pi)**2
    kx = np.arccos(np.clip(1.0 - (E - 0.22)/1.44, -1.0, 1.0)) / A_X
    k_sing = np.pi / A_X - kx  # where s = -1 (swap/pi-a-k1 branch crossing, regulated by RPA |D_tot|^2)
    # Exact momentum cutoffs where |E - E(k')| = w_min (eliminates step discontinuity inside GL intervals)
    E_lo = E - w_min
    k_cut_lo = np.arccos(np.clip(1.0 - (E_lo - 0.22)/1.44, -1.0, 1.0)) / A_X if E_lo > 0.22 else 0.0
    E_hi = E + w_min
    k_cut_hi = np.arccos(np.clip(1.0 - (E_hi - 0.22)/1.44, -1.0, 1.0)) / A_X if E_hi < 3.10 else np.pi/A_X

    def gl_seg(a, b, n=40, sing_at=None):
        if b <= a + 1e-12:
            return np.array([]), np.array([])
        x, wt = np.polynomial.legendre.leggauss(n)
        if sing_at is None:
            return 0.5*(b-a)*x + 0.5*(b+a), 0.5*(b-a)*wt
        umax = np.sqrt(max(0.0, b - a))
        u = 0.5*umax*(x + 1.0); wu = 0.5*umax*wt
        if sing_at == 'right': return b - u**2, 2.0*u*wu
        return a + u**2, 2.0*u*wu

    def eval_pts(pts):
        if len(pts) == 0:
            return np.array([]), np.array([])
        Ep = 0.22 + 1.44 * (1.0 - np.cos(pts * A_X))
        qx = kx - pts; w = E - Ep; wa = np.abs(w)
        ea, ec, eb = eps_larkin_a(wa), eps_larkin_c(wa), eps_larkin_b(wa)
        ea = np.where(w >= 0, ea, np.conj(ea)); ec = np.where(w >= 0, ec, np.conj(ec)); eb = np.where(w >= 0, eb, np.conj(eb))
        re_e, im1_e, im2_e = pi_1d_split(qx, w, mu_e, Te_eV, 0.72, 4.0)
        re_h, im1_h, im2_h = pi_1d_split(qx, w, mu_h, Te_eV, 0.30, 2.0)
        Pi_e = re_e + 1j*(im1_e + im2_e); Pi_h = re_h + 1j*(im1_h + im2_h)
        fe_p = 1.0 / (np.exp(np.clip((Ep - 0.22 - mu_e)/Te_eV, -60, 60)) + 1.0)
        nBTe = np.where(wa > 1e-6, 1.0 / np.expm1(np.clip(w/Te_eV, -60, 60)), 0.0)
        qp = np.zeros_like(pts); eloss = np.zeros_like(pts)
        for i in range(len(pts)):
            if wa[i] < w_min - 1e-9: continue
            D_bg = qx[i]**2 * ea[i] + QZ**2 * ec[i] + QY**2 * eb[i]
            D_tot = D_bg - 4.0 * np.pi * E2 * (Pi_e[i] + Pi_h[i])
            inv2 = 1.0 / (D_tot.real**2 + D_tot.imag**2 + 1e-24)
            # For k' > k_sing (q_x < 0 and (k_x+k')a/2 > pi/2), the nontrivial k2 = pi/a - k1 branch swaps from root 2 to root 1
            im_use = im1_e[i] if pts[i] > k_sing else im2_e[i]
            v = -4.0 * np.pi * E2 * im_use
            base = (2.0 / HBAR) * (1.0 / (2.0 * np.pi)) * np.sum(4.0 * np.pi * E2 * v * inv2) * wt_p
            qp[i] = base * (1.0 + nBTe[i] - fe_p[i])
            if w[i] > 0:
                eloss[i] = w[i] * base * (1.0 + nBTe[i]) * (1.0 - fe_p[i])
        return qp, eloss

    # w > w_min region: [-k_cut_lo, +k_cut_lo] (smooth everywhere; log-clustered near +k_cut_lo)
    p1, w1 = gl_seg(-k_cut_lo, 0.0, 28); p2, w2 = gl_seg(0.0, k_cut_lo, 40, 'right')
    qp_p, el_p = eval_pts(np.concatenate([p1, p2]))
    wt_pos = np.concatenate([w1, w2])
    G_pos = float(np.sum(qp_p * wt_pos))
    P_pos = float(np.sum(el_p * wt_pos))

    # w < -w_min region: [-pi/a, -k_cut_hi] U [k_cut_hi, k_sing] U [k_sing, pi/a]
    km = 0.5 * (k_cut_hi + k_sing)
    segs = [gl_seg(-np.pi/A_X, -k_cut_hi, 32), gl_seg(k_cut_hi, km, 32, 'left'),
            gl_seg(km, k_sing, 36, 'right'), gl_seg(k_sing, np.pi/A_X, 36, 'left')]
    qp_n, _ = eval_pts(np.concatenate([s[0] for s in segs]))
    G_neg = float(np.sum(qp_n * np.concatenate([s[1] for s in segs])))
    t_pos = 1.0/G_pos if G_pos > 1e-8 else np.inf
    t_all = 1.0/(G_pos + G_neg) if (G_pos + G_neg) > 1e-8 else np.inf
    t_E   = (E - 0.22)/P_pos if P_pos > 1e-8 else np.inf
    return t_pos, t_all, t_E

E_gw = np.array([0.32, 0.44, 0.70, 1.00, 1.25])
inv_tau = lambda g: [1.0/x if x > 1e-6 else np.inf for x in g]
gb_lo, gh_lo, gee_lo_1k = gw_ta2nise5(E_gw, 0.041, Te_K=1000.0)
gb_hi, gh_hi, gee_hi_1k = gw_ta2nise5(E_gw, 1.122, Te_K=1000.0)
_,     _,     gee_lo_35 = gw_ta2nise5(E_gw, 0.041, Te_K=3500.0)
_,     _,     gee_hi_35 = gw_ta2nise5(E_gw, 1.122, Te_K=3500.0)
print(f"  [Model A2: Anisotropic Quasi-1D/2D Ta2NiSe5 G0W0/RPA] E = {fmt_list(E_gw, 2)} eV:")
print(f"    Te=1000K F=0.041: tau_bg = {fmt_list(inv_tau(gb_lo), 1)} fs | tau_eh = {fmt_list(inv_tau(gh_lo), 1)} fs | tau_ee2(unif) = {fmt_list(inv_tau(gee_lo_1k), 1)} fs")
print(f"    Te=1000K F=1.122: tau_bg = {fmt_list(inv_tau(gb_hi), 1)} fs | tau_eh = {fmt_list(inv_tau(gh_hi), 1)} fs | tau_ee2(unif) = {fmt_list(inv_tau(gee_hi_1k), 1)} fs")
print(f"    Te=3500K F=0.041: tau_ee2(unif, w>10meV) = {fmt_list(inv_tau(gee_lo_35), 1)} fs")
print(f"    Te=3500K F=1.122: tau_ee2(unif, w>10meV) = {fmt_list(inv_tau(gee_hi_35), 1)} fs  [benchmark: 75.0 fs at 1.25 eV]")

# Converged Gauss-Legendre k2=pi/a-k1 rates at Te=3500 K, F=1.122 (and 50 meV resolution cutoff)
gl_pos_35, gl_all_35, gl_E_35 = [], [], []
for Ev in E_gw:
    tp, ta, tE = ee2_converged_gl(Ev, 1.122, 3500.0, w_min=0.01, nz=24)
    gl_pos_35.append(tp); gl_all_35.append(ta); gl_E_35.append(tE)
tp50, ta50, tE50 = ee2_converged_gl(1.25, 1.122, 3500.0, w_min=0.05, nz=24)
tp_mid, ta_mid, _ = ee2_converged_gl(1.25, 1.122, 2350.0, w_min=0.01, nz=24)
print(f"    Te=3500K F=1.122 (converged GL, |w|>10meV): tau_ee2(w>0) = {fmt_list(gl_pos_35, 1)} fs | tau_ee2(all w) = {fmt_list(gl_all_35, 1)} fs")
print(f"    Te=3500K F=1.122 (IR-finite energy-loss time): tau_E_ee2(w>0) = {fmt_list(gl_E_35, 1)} fs")
print(f"    At 1.25 eV, F=1.122: w_min=50meV => tau(w>0)={tp50:.1f} fs, tau(all w)={ta50:.1f} fs | Te=2350K => tau(w>0)={tp_mid:.1f} fs")
assert gb_lo[0] == 0.0 and gb_hi[0] == 0.0
assert 1.0/gb_lo[3] < 10.0 and abs(1.0/gb_hi[3] - 1.0/gb_lo[3])/(1.0/gb_lo[3]) < 0.25
assert 1.0/gh_hi[2] < 0.2 * (1.0/gh_lo[2])
assert 1.0/gee_hi_1k[-1] > 1.0e5 and 65.0 < 1.0/gee_hi_35[-1] < 85.0
assert gl_pos_35[0] / gl_pos_35[-1] > 500.0  # exponential E-scaling (~700x vs exp 3.9x)

# =============================================================================
# CHECK 3 (PART B): DOS, FGR METALLIC LIMIT, POLAR FROHLICH, & 3D BZ RPA SCREENING
# =============================================================================
print("\n" + "=" * 78)
print("CHECK 3 (PART B): DOS, FGR NORMALIZATION, POLAR FROHLICH & 3D RPA SCREENING")
print("=" * 78)

E_full = np.linspace(-1.6, 3.8, 1441)
dE = E_full[1] - E_full[0]
KX, KZ = np.meshgrid(np.linspace(0, np.pi, 600), np.linspace(0, np.pi, 80), indexing='ij')
bins = np.append(E_full - 0.5*dE, E_full[-1] + 0.5*dE)
rho_cb = np.zeros_like(E_full); rho_vb = np.zeros_like(E_full)
disp_cb = 2.0 * 0.72 * (1.0 - np.cos(KX)) + 2.0 * 0.025 * (1.0 - np.cos(KZ))
for E0 in [0.225, 0.285, 0.459, 0.645]:
    rho_cb += np.histogram((E0 + disp_cb).ravel(), bins=bins)[0] / (KX.size * dE)
disp_vb = 2.0 * 0.30 * (1.0 - np.cos(KX)) + 2.0 * 0.030 * (1.0 - np.cos(KZ))
for E0 in [-0.085, -0.205]:
    rho_vb += np.histogram((E0 - disp_vb).ravel(), bins=bins)[0] / (KX.size * dE)
rho_cb = gaussian_filter1d(rho_cb, 0.025 / dE)
rho_vb = gaussian_filter1d(rho_vb, 0.025 / dE)
print(f"  DOS sum rules: int(rho_CB) = {np.sum(rho_cb)*dE:.4f} (exact 4.0), int(rho_VB) = {np.sum(rho_vb)*dE:.4f} (exact 2.0)")
assert abs(np.sum(rho_cb)*dE - 4.0) < 0.01 and abs(np.sum(rho_vb)*dE - 2.0) < 0.01

T_tab = np.geomspace(100.0, 7000.0, 500)
u_tab = np.zeros_like(T_tab); mu_tab = np.zeros_like(T_tab); n_tab = np.zeros_like(T_tab)
sh_op = int(round(0.0225 / dE))
A_em_tab = np.zeros_like(T_tab); B_net_tab = np.zeros_like(T_tab)
SIG_T = 110.0 / (2.0 * np.sqrt(2.0 * np.log(2.0)))
SIG_E_PTS = (0.050 / (2.0 * np.sqrt(2.0 * np.log(2.0)))) / dE
E_MEAS = np.array([0.15, 0.21, 0.26, 0.32, 0.38, 0.44, 0.50, 0.55, 0.61, 0.70, 0.84, 0.97, 1.11, 1.25])
I_meas_tab = np.zeros((len(T_tab), len(E_MEAS)))

rc_prod = rho_cb[sh_op:] * rho_cb[:-sh_op]
rv_prod = rho_vb[:-sh_op] * rho_vb[sh_op:]
for i, Tk in enumerate(T_tab):
    kT = KB * Tk; lo, hi = -0.3, 0.5
    for _ in range(38):
        mid = 0.5 * (lo + hi)
        ne = np.sum(rho_cb / (np.exp(np.clip((E_full - mid)/kT, -60, 60)) + 1.0)) * dE
        nh = np.sum(rho_vb / (np.exp(np.clip((mid - E_full)/kT, -60, 60)) + 1.0)) * dE
        if ne > nh: hi = mid
        else: lo = mid
    mu = 0.5 * (lo + hi)
    fe = 1.0 / (np.exp(np.clip((E_full - mu)/kT, -60, 60)) + 1.0)
    fh = 1.0 / (np.exp(np.clip((mu - E_full)/kT, -60, 60)) + 1.0)
    mu_tab[i] = mu
    n_tab[i] = np.sum(rho_cb * fe) * dE
    u_tab[i] = (np.sum(E_full * rho_cb * fe) - np.sum(E_full * rho_vb * fh)) * dE
    A_em_tab[i]  = (np.sum(rc_prod * fe[sh_op:] * (1.0 - fe[:-sh_op])) + np.sum(rv_prod * fh[:-sh_op] * (1.0 - fh[sh_op:]))) * dE
    B_net_tab[i] = (np.sum(rc_prod * (fe[sh_op:] - fe[:-sh_op])) + np.sum(rv_prod * (fh[:-sh_op] - fh[sh_op:]))) * dE
    I_meas_tab[i] = np.interp(E_MEAS, E_full, gaussian_filter1d(rho_cb * fe, SIG_E_PTS))
u_tab -= u_tab[0]

# Exact high-T metallic flat-DOS normalization check
rho_flat = np.full_like(E_full, 1.30)
hw_t = 0.0225; sh_t = 6
fe_t = 1.0 / (np.exp(np.clip((E_full - 1.0)/(KB*2000.0), -60, 60)) + 1.0)
N_t  = 1.0 / (np.exp(hw_t/(KB*1000.0)) - 1.0)
I_fl = np.sum(rho_flat[sh_t:]*rho_flat[:-sh_t]*(fe_t[sh_t:]*(1-fe_t[:-sh_t])*(N_t+1) - fe_t[:-sh_t]*(1-fe_t[sh_t:])*N_t)) * dE
P_num = (np.pi / HBAR) * (0.50 * hw_t**2 / (2.0 * 0.65)) * I_fl
P_met = (2.0 * np.pi / HBAR) * 0.65 * 0.50 * hw_t**2 * KB * (2000.0 - 1000.0)
print(f"  High-T metallic flat-DOS FGR normalization: P_num/P_exact = {P_num/P_met:.5f} (exact = 1.000)")
assert abs(P_num / P_met - 1.0) < 0.015

# Zero-free-parameter Larkin (2018) Table II polar Frohlich power loss
def polar_frohlich_power(Te_K, Tp_K=100.0, screened=True):
    mu_g = float(np.interp(Te_K, T_tab, mu_tab))
    kT = KB * Te_K
    ws = np.linspace(0.004, 0.038, 341); dw = ws[1] - ws[0]
    dea = delta_eps_ph(ws, LARKIN2018_A); dec = delta_eps_ph(ws, LARKIN2018_C)
    dnb = 1.0/(np.exp(ws/kT) - 1.0) - 1.0/(np.exp(ws/(KB*Tp_K)) - 1.0)
    qx_g = np.geomspace(0.003, np.pi/A_X, 26); dqx = np.gradient(qx_g)
    branches = [(0.225,0.72,1.0,False),(0.285,0.72,1.0,False),(0.459,0.72,1.0,False),(0.645,0.72,1.0,False),
                (-0.085,0.30,1.0,True),(-0.205,0.30,1.0,True)]
    nk = 120; ks = np.linspace(-np.pi/A_X, np.pi/A_X, nk, endpoint=False); dk = 2*np.pi/(A_X*nk)
    Pi_im = np.zeros((len(qx_g), len(ws))); Pi_re = np.zeros((len(qx_g), len(ws)))
    for E0, t_hop, g_deg, is_hole in branches:
        pref = g_deg / A_PERP; mu_loc = (E0 - mu_g) if is_hole else (mu_g - E0)
        Ek = 2*t_hop*(1 - np.cos(ks*A_X)); fk = 1.0/(np.exp(np.clip((Ek - mu_loc)/kT, -60, 60)) + 1.0)
        if np.max(fk) < 1e-6: continue
        for iq, q in enumerate(qx_g):
            ds = 4*t_hop*np.sin(0.5*q*A_X)
            if ds > 1e-12:
                s = ws / ds; m = np.abs(s) < 1.0 - 1e-9
                if np.any(m):
                    sm = s[m]; wm = ws[m]; jac = ds*A_X*np.sqrt(1 - sm*sm)
                    for th in (np.arcsin(sm), np.pi - np.arcsin(sm)):
                        E1 = 2*t_hop*(1 - np.cos(th - 0.5*q*A_X))
                        f1 = 1.0/(np.exp(np.clip((E1 - mu_loc)/kT, -60, 60)) + 1.0)
                        f2 = 1.0/(np.exp(np.clip((E1 + wm - mu_loc)/kT, -60, 60)) + 1.0)
                        Pi_im[iq, m] += pref * (-0.5 * (f1 - f2) / jac)
            if screened:
                Ek_p = 2*t_hop*(1 - np.cos((ks + q)*A_X)); fk_p = 1.0/(np.exp(np.clip((Ek_p - mu_loc)/kT, -60, 60)) + 1.0)
                dEk = 0.020 + Ek - Ek_p
                Pi_re[iq, :] += pref * np.sum((fk - fk_p)*dEk/(dEk**2 + 0.010**2)) * dk / (2*np.pi)
    nz, ny = 14, 14
    QZ, QY = np.meshgrid(np.linspace(0.5*np.pi/(D_CHAIN*nz), np.pi/D_CHAIN, nz),
                         np.linspace(0.5*np.pi/(D_LAYER*ny), np.pi/D_LAYER, ny), indexing='ij')
    wt_p = 4.0 * (np.pi/(D_CHAIN*nz)) * (np.pi/(D_LAYER*ny)) / (2*np.pi)**2
    P_vol = 0.0
    for iq, q in enumerate(qx_g):
        wt_x = 2.0 * dqx[iq] / (2*np.pi)
        for iw, w in enumerate(ws):
            D_lat = q**2*(EPS_INF_A + dea[iw]) + QZ**2*(EPS_INF_C + dec[iw]) + QY**2*EPS_INF_B
            D_tot = (D_lat - 4*np.pi*E2*(Pi_re[iq, iw] + 1j*Pi_im[iq, iw])) if screened else D_lat
            num = 4*np.pi*E2 * np.maximum(0.0, D_lat.imag) * np.maximum(0.0, -Pi_im[iq, iw])
            P_vol += wt_x * wt_p * (dw/np.pi) * w * dnb[iw] * np.sum(num / (D_tot.real**2 + D_tot.imag**2 + 1e-24))
    return float((2.0 / HBAR) * P_vol * V_FU)

for Tk in [1100.0, 3500.0]:
    p_un = polar_frohlich_power(Tk, screened=False)
    p_sc = polar_frohlich_power(Tk, screened=True)
    c_el = float(np.interp(Tk, T_tab, np.gradient(u_tab, T_tab)))
    a_pol = (KB * Tk**2) / (p_sc / c_el)
    print(f"  Zero-param Larkin (2018) polar Frohlich at Te={Tk:4.0f} K: P_unscr={p_un:.2e}, P_scr={p_sc:.2e} eV/fs/fu "
          f"(RPA suppress {p_un/p_sc:.2f}x; a_pol={a_pol:.0f} fs*eV)")
    assert p_un / p_sc > 2.5 and a_pol > 250.0

# Zero-free-parameter 3D BZ-integrated dynamical RPA screening at hw_rms = 22.5 meV
def compute_exact_rpa_screening(Te_K, mu_global, w_ph=0.0225):
    kT = KB * Te_K
    branches = [(0.225,0.72,1.0,False),(0.285,0.72,1.0,False),(0.459,0.72,1.0,False),(0.645,0.72,1.0,False),
                (-0.085,0.30,1.0,True),(-0.205,0.30,1.0,True)]
    nk = 140; ks = np.linspace(-np.pi/A_X, np.pi/A_X, nk, endpoint=False); dk = 2.0*np.pi/(A_X*nk)
    kx_s = np.linspace(0.02, 0.50, 22)
    E_kx = 0.225 + 1.44*(1.0 - np.cos(kx_s*A_X)); v_kx = 1.44*A_X*np.sin(kx_s*A_X)
    f_kx = 1.0 / (np.exp(np.clip((E_kx - mu_global)/kT, -60, 60)) + 1.0)
    qx_all = np.concatenate([np.maximum(0.005, w_ph / np.maximum(v_kx, 0.3)), 2.0*kx_s])
    wt_qx  = np.concatenate([f_kx / np.maximum(v_kx, 0.3), f_kx / np.maximum(v_kx, 0.3)]); wt_qx /= np.sum(wt_qx)
    Pi_q = np.zeros(len(qx_all), dtype=np.complex128)
    for E0, t_hop, g_deg, is_hole in branches:
        pref = g_deg / A_PERP; mu_loc = (E0 - mu_global) if is_hole else (mu_global - E0)
        Ek = 2.0*t_hop*(1.0 - np.cos(ks*A_X)); fk = 1.0/(np.exp(np.clip((Ek - mu_loc)/kT, -60, 60)) + 1.0)
        if np.max(fk) < 1e-6: continue
        for iq, q in enumerate(qx_all):
            ds = 4.0*t_hop*np.sin(0.5*q*A_X)
            if ds > 1e-12:
                s = w_ph / ds
                if abs(s) < 1.0 - 1e-9:
                    th1 = np.arcsin(s); jac = ds * A_X * np.sqrt(1.0 - s*s)
                    for th in (th1, np.pi - th1):
                        E1 = 2.0*t_hop*(1.0 - np.cos(th - 0.5*q*A_X))
                        f1 = 1.0/(np.exp(np.clip((E1 - mu_loc)/kT, -60, 60)) + 1.0)
                        f2 = 1.0/(np.exp(np.clip((E1 + w_ph - mu_loc)/kT, -60, 60)) + 1.0)
                        Pi_q[iq] += 1j * pref * (-0.5 * (f1 - f2) / jac)
            Ek_p = 2.0*t_hop*(1.0 - np.cos((ks + q)*A_X)); fk_p = 1.0/(np.exp(np.clip((Ek_p - mu_loc)/kT, -60, 60)) + 1.0)
            dEk = w_ph + Ek - Ek_p
            Pi_q[iq] += pref * np.sum((fk - fk_p)*dEk/(dEk**2 + 0.008**2)) * dk / (2.0*np.pi)
    nz, ny = 18, 18
    QZ, QY = np.meshgrid(np.linspace(0.5*np.pi/(D_CHAIN*nz), np.pi/D_CHAIN, nz),
                         np.linspace(0.5*np.pi/(D_LAYER*ny), np.pi/D_LAYER, ny), indexing='ij')
    Q_perp = QZ**2 * EPS_INF_C + QY**2 * EPS_INF_B
    S_def = S_pn = S_pd = 0.0
    for iq, q in enumerate(qx_all):
        D_eq = q**2 * EPS_INF_A + Q_perp; D_tot = D_eq - 4.0*np.pi*E2*Pi_q[iq]
        r2 = (D_eq**2) / (D_tot.real**2 + D_tot.imag**2 + 1e-24)
        S_def += wt_qx[iq] * np.mean(r2); S_pn += wt_qx[iq] * np.mean(r2 / D_eq); S_pd += wt_qx[iq] * np.mean(1.0 / D_eq)
    return float(S_def), float(S_pn / S_pd)

T_scr_nodes = np.geomspace(100.0, 5000.0, 22)
S_def_nodes = np.zeros_like(T_scr_nodes); S_pol_nodes = np.zeros_like(T_scr_nodes)
for i, Tk in enumerate(T_scr_nodes):
    S_def_nodes[i], S_pol_nodes[i] = compute_exact_rpa_screening(Tk, float(np.interp(Tk, T_tab, mu_tab)), w_ph=0.0225)
for Tk in [150, 1100, 2300, 3500]:
    sd = np.interp(Tk, T_scr_nodes, S_def_nodes); sp = np.interp(Tk, T_scr_nodes, S_pol_nodes)
    print(f"  3D BZ RPA screening (hw=22.5 meV) at Te={Tk:4d} K: S_def={sd:.3f} (1/S={1/sd:.2f}x), S_pol={sp:.3f} (1/S={1/sp:.2f}x)")
assert S_def_nodes[-1] < 0.45 and S_pol_nodes[-1] < 0.22

# =============================================================================
# CHECK 4 (PART C): TRANSPARENT ABLATION, SENSITIVITY, & FULL NON-THERMAL BKE
# =============================================================================
print("\n" + "=" * 78)
print("CHECK 4 (PART C): FIXED-PARAM & REFIT ABLATIONS, SENSITIVITY, & FULL BKE")
print("=" * 78)

def conv_exp(t, A, tau, t0):
    dt_ = t - t0; a_ = SIG_T / (np.sqrt(2.0) * tau); b_ = dt_ / (np.sqrt(2.0) * SIG_T); z = a_ - b_
    out = np.empty_like(z); pos = z >= 0.0
    out[pos] = 0.5 * np.exp(-b_[pos]**2) * erfcx(z[pos])
    out[~pos] = 0.5 * np.exp(np.clip(a_**2 - 2.0*a_*b_[~pos], -700, 50)) * erfc(z[~pos])
    return A * out

def fit_trarpes(t_all, I_Et):
    dt = t_all[1] - t_all[0]
    I_conv = gaussian_filter1d(I_Et, SIG_T / dt, axis=1)
    fit_mask = (t_all >= -200.0) & (t_all <= 2000.0)
    t_fit = t_all[fit_mask]
    taus = []
    for ie, Ev in enumerate(E_MEAS):
        y = I_conv[ie, fit_mask]; yn = y / max(np.max(y), 1e-20)
        popt, _ = curve_fit(conv_exp, t_fit, yn, p0=[1.2, max(20.0, 80.0/Ev), 0.0],
                            bounds=([0.1, 3.0, -50.0], [20.0, 5000.0, 150.0]), maxfev=3000)
        taus.append(popt[1])
    taus = np.array(taus)
    a_s = float(curve_fit(lambda E, a: a/E, E_MEAS, taus, p0=[80.0])[0][0])
    p_e = float(curve_fit(lambda E, A, p: A/E**p, E_MEAS, taus, p0=[a_s, 1.0])[0][1])
    tpks = [float(t_all[np.argmax(I_conv[ie])]) for ie in range(len(E_MEAS))]
    return a_s, p_e, taus, tpks

def absorbed_u(F_inc, fA=0.45, Fc=0.30, delta_nm=24.86, Rp=0.32):
    u_lin = (1.0 - Rp) * 6.241509e15 / (delta_nm * 1e-7 * (N_FU_3D * 1e24))
    return u_lin * (fA * Fc * (1.0 - np.exp(-F_inc / Fc)) + (1.0 - fA) * F_inc)

def run_ode(lam_w2_mev2=950.0, f_pol=0.25, N_sc=3.0, tau_ph=2500.0, fA=0.45, screen=True, beta_rec=True):
    hw_eff = 0.0225; T_ini = 100.0
    C_bath = max(1.0, (24.0 - N_sc)) * 0.75 * KB
    N_ini = 1.0 / (np.exp(hw_eff / (KB * T_ini)) - 1.0)
    t_pre = np.arange(-300.0, 0.0, 5.0); t_pos = np.arange(0.0, 2505.0, 5.0)
    t_all = np.concatenate([t_pre, t_pos])
    pref = (np.pi / HBAR) * (lam_w2_mev2 * 1e-6 / (2.0 * 0.65))
    a_list, p_list, TL_list, Te0_list, tau_024 = [], [], [], [], None
    for idx_f, F_inc in enumerate(F_INSET):
        u0 = absorbed_u(F_inc, fA=fA)
        Te0_list.append(float(np.interp(u0, u_tab, T_tab)))
        beta_cb = (1.0 / (500.0 + 1400.0 * F_inc)) if beta_rec else 0.0
        def rhs(t, y):
            u_el, N_s, T_L = max(0.0, y[0]), y[1], y[2]
            Te_K = float(np.interp(u_el, u_tab, T_tab))
            S_eff = ((1.0 - f_pol)*float(np.interp(Te_K, T_scr_nodes, S_def_nodes))
                     + f_pol*float(np.interp(Te_K, T_scr_nodes, S_pol_nodes))) if screen else 1.0
            A_em = float(np.interp(u_el, u_tab, A_em_tab))
            B_nt = float(np.interp(u_el, u_tab, B_net_tab))
            P = pref * S_eff * (A_em + N_s * B_nt)
            P_rec = 0.30 * float(np.interp(u_el, u_tab, n_tab)) * beta_cb
            N_eq = 1.0 / (np.exp(hw_eff / (KB * max(T_L, 50.0))) - 1.0)
            dN = P / (N_sc * hw_eff) - (N_s - N_eq) / tau_ph
            dTL = (N_sc * hw_eff * (N_s - N_eq) / tau_ph) / C_bath
            return [-(P + P_rec), dN, dTL]
        sol = solve_ivp(rhs, (0.0, 2500.0), [u0, N_ini, T_ini], t_eval=t_pos, rtol=1e-6, atol=1e-8)
        u_sol = np.maximum(0.0, sol.y[0])
        I_Et = np.zeros((len(E_MEAS), len(t_all)))
        for ie in range(len(E_MEAS)):
            I_Et[ie, len(t_pre):] = np.interp(u_sol, u_tab, I_meas_tab[:, ie])
        a_s, p_e, taus, _ = fit_trarpes(t_all, I_Et)
        a_list.append(a_s); p_list.append(p_e); TL_list.append(float(sol.y[2, -1]))
        if idx_f == 3: tau_024 = taus
    a_arr = np.array(a_list)
    mape = float(np.mean(np.abs(a_arr - A_INSET) / A_INSET) * 100.0)
    rrmse = float(np.sqrt(np.mean(((a_arr - A_INSET) / A_INSET)**2)) * 100.0)
    r2 = float(1.0 - np.sum((a_arr - A_INSET)**2) / np.sum((A_INSET - A_INSET.mean())**2))
    t_pred = np.interp(E_3C, E_MEAS, tau_024)
    rmse_3c = float(np.sqrt(np.mean((t_pred - T_3C)**2)))
    chi2_3c = float(np.mean(((t_pred - T_3C) / S_3C)**2))
    return dict(a=a_arr, ratio=a_arr[-1]/a_arr[0], p24=p_list[3], rmse=rmse_3c,
                chi2=chi2_3c, mape=mape, rrmse=rrmse, r2=r2, TLs=TL_list, Te0s=Te0_list, t24=tau_024)

def print_row(lbl, r, pstr=""):
    print(f"    {lbl:42s} | {pstr:13s} | ratio={r['ratio']:4.2f}x | p_E={r['p24']:.2f} | "
          f"RMSE={r['rmse']:5.1f}fs (chi2={r['chi2']:.2f}) | MAPE={r['mape']:5.1f}% | R^2={r['r2']:+.4f}")

# [1a] Strict fixed-parameter ablations at common lam*<w^2> = 950 and 540 meV^2
base_models = [
    ("M1: Pure Te(F) (Nsc=24, no scr, no rec)",  dict(f_pol=0.00, N_sc=24.0, screen=False, beta_rec=False)),
    ("M2: + Hot-phonon (Nsc=3, no scr, no rec)", dict(f_pol=0.00, N_sc= 3.0, screen=False, beta_rec=False)),
    ("M3: + 3D BZ RPA scr (Nsc=3, +scr, no rec)",dict(f_pol=0.25, N_sc= 3.0, screen=True,  beta_rec=False)),
    ("M4: + Mor Fig.7a rec (Nsc=3, +scr, +rec)", dict(f_pol=0.25, N_sc= 3.0, screen=True,  beta_rec=True)),
]

print("  [1a] Strict Fixed-Parameter Ablation at Common lam*<w^2> = 950 meV^2:")
res_950 = {}
for lbl, kw in base_models:
    r = run_ode(lam_w2_mev2=950.0, **kw)
    res_950[lbl[:2]] = r
    print_row(lbl, r, "lam=950.0")
assert abs(res_950["M1"]["mape"] - 52.3) < 1.0 and abs(res_950["M4"]["mape"] - 6.7) < 0.3

print("\n  [1b] Strict Fixed-Parameter Ablation at Common lam*<w^2> = 540 meV^2:")
res_540 = {}
for lbl, kw in base_models:
    r = run_ode(lam_w2_mev2=540.0, **kw)
    res_540[lbl[:2]] = r
    print_row(lbl, r, "lam=540.0")
assert abs(res_540["M1"]["mape"] - 37.0) < 1.0 and abs(res_540["M3"]["mape"] - 107.1) < 2.0

# [1c] Deterministic 1-parameter optimal refit (min 8-fluence MAPE over lam*<w^2> in [150, 2500]) for all 8 subsets
print("\n  [1c] Deterministic 1-Param Optimal-Refit Ablation (min 8-fluence MAPE over lam*<w^2> in [150, 2500] meV^2):")
all_subsets = [
    ("S000 [M1]: Pure Te(F) (Nsc=24)",            dict(f_pol=0.00, N_sc=24.0, screen=False, beta_rec=False)),
    ("S100 [M2]: HP only (Nsc=3)",                dict(f_pol=0.00, N_sc= 3.0, screen=False, beta_rec=False)),
    ("S010: RPA only (Nsc=24, +scr)",             dict(f_pol=0.25, N_sc=24.0, screen=True,  beta_rec=False)),
    ("S001: Rec only (Nsc=24, +rec)",             dict(f_pol=0.00, N_sc=24.0, screen=False, beta_rec=True)),
    ("S110 [M3]: HP + RPA (Nsc=3, +scr, no rec)", dict(f_pol=0.25, N_sc= 3.0, screen=True,  beta_rec=False)),
    ("S101: HP + Rec (Nsc=3, no scr, +rec)",      dict(f_pol=0.00, N_sc= 3.0, screen=False, beta_rec=True)),
    ("S011: RPA + Rec (Nsc=24, +scr, +rec)",      dict(f_pol=0.25, N_sc=24.0, screen=True,  beta_rec=True)),
    ("S111 [M4]: HP + RPA + Rec (Nsc=3)",         dict(f_pol=0.25, N_sc= 3.0, screen=True,  beta_rec=True)),
]
res_opt1 = {}
for lbl, kw in all_subsets:
    opt = minimize_scalar(lambda x: run_ode(lam_w2_mev2=x, **kw)['mape'],
                          bounds=(150.0, 2500.0), method='bounded', options={'xatol': 2.5})
    r = run_ode(lam_w2_mev2=opt.x, **kw)
    res_opt1[lbl[:4]] = (opt.x, r)
    print_row(lbl, r, f"lam*={opt.x:6.1f}")
# Verify M3 and M4 achieve indistinguishable optimal MAPE (~6.6%), while RPA-only/Rec-only fail
assert abs(res_opt1["S110"][1]["mape"] - res_opt1["S111"][1]["mape"]) < 0.5
assert res_opt1["S011"][1]["mape"] > 15.0 and res_opt1["S100"][1]["p24"] > 1.30

# [1d] 2-parameter (N_sc, lam*<w^2>) trade-off scan proving HP + RPA are both required
print("\n  [1d] 2-Param (N_sc, optimal lam*) Trade-Off Scan (HP-only vs HP+Rec vs M3 vs M4):")
for tag, key3, kw in [
    ("HP-only (no scr, no rec)",   "S100", dict(f_pol=0.00, screen=False, beta_rec=False)),
    ("HP+Rec  (no scr, +rec)  ",   "S101", dict(f_pol=0.00, screen=False, beta_rec=True)),
    ("M3: HP+RPA (+scr, no rec)",  "S110", dict(f_pol=0.25, screen=True,  beta_rec=False)),
    ("M4: HP+RPA+Rec (+scr,+rec)", "S111", dict(f_pol=0.25, screen=True,  beta_rec=True)),
]:
    best_p = (999.0, 0.0, 0.0, None)
    for nsc in [2.0, 2.5, 3.0, 6.0]:
        if nsc == 3.0:
            lam_opt, r = res_opt1[key3]
        else:
            opt = minimize_scalar(lambda x: run_ode(lam_w2_mev2=x, N_sc=nsc, **kw)['mape'],
                                  bounds=(150.0, 2500.0), method='bounded', options={'xatol': 3.5})
            lam_opt = float(opt.x)
            r = run_ode(lam_w2_mev2=lam_opt, N_sc=nsc, **kw)
        if r['mape'] < best_p[0]: best_p = (r['mape'], nsc, lam_opt, r)
        print_row(f"{tag} [Nsc={nsc:.1f}]", r, f"lam*={lam_opt:6.1f}")
    if "no scr" in tag:
        # Without RPA screening, best MAPE over (lam, Nsc) remains > 10% AND distorts p_E > 1.35!
        assert best_p[0] > 10.0 and best_p[3]['p24'] > 1.35

# [2] Fiducial M4 detailed table (lam=950 meV^2, Nsc=3.0; exact MAPE-optimal lam*=983 gives 6.6%)
rM4 = res_950["M4"]
print(f"\n  [2] Fiducial M4 (calibrated lam_bare*<w^2>=950 meV^2, N_sc=3.0; opt lam*={res_opt1['S111'][0]:.1f}) vs Experiment:")
print("    F_inc [mJ/cm^2]: " + " ".join(f"{x:6.3f}" for x in F_INSET))
print("    Te(0+) [K]     : " + " ".join(f"{x:6.0f}" for x in rM4["Te0s"]))
print("    a_M4  [fs*eV]  : " + " ".join(f"{x:6.1f}" for x in rM4["a"]))
print("    a_EXP [fs*eV]  : " + " ".join(f"{x:6.1f}" for x in A_INSET))
print("    Delta T_L [K]  : " + " ".join(f"{x-100:6.1f}" for x in rM4["TLs"]))
assert rM4["mape"] < 8.0 and rM4["r2"] > 0.96 and rM4["chi2"] < 0.70 and 1.0 <= rM4["p24"] <= 1.2
assert 40.0 <= (rM4["TLs"][5] - 100.0) <= 85.0

# [3] Strict 1-at-a-Time Fixed-Parameter Sensitivity Envelope around Fiducial M4 (+ explicit refit fA=0.60)
print("\n  [3] Strict 1-at-a-Time Sensitivity Envelope around Fiducial M4 (all other params strictly fixed):")
sens_rows = [
    ("lam*w^2 = 850 meV^2 (fixed others)",  dict(lam_w2_mev2=850.0, N_sc=3.0, tau_ph=2500.0, fA=0.45)),
    ("lam*w^2 = 1050 meV^2 (fixed others)", dict(lam_w2_mev2=1050.0,N_sc=3.0, tau_ph=2500.0, fA=0.45)),
    ("N_sc = 2.0 (fixed others)",           dict(lam_w2_mev2=950.0, N_sc=2.0, tau_ph=2500.0, fA=0.45)),
    ("N_sc = 4.0 (fixed others)",           dict(lam_w2_mev2=950.0, N_sc=4.0, tau_ph=2500.0, fA=0.45)),
    ("N_sc = 6.0 (fixed others)",           dict(lam_w2_mev2=950.0, N_sc=6.0, tau_ph=2500.0, fA=0.45)),
    ("tau_ph = 1.6 ps (fixed others)",      dict(lam_w2_mev2=950.0, N_sc=3.0, tau_ph=1600.0, fA=0.45)),
    ("tau_ph = 4.0 ps (fixed others)",      dict(lam_w2_mev2=950.0, N_sc=3.0, tau_ph=4000.0, fA=0.45)),
    ("fA = 0.30 (fixed others)",            dict(lam_w2_mev2=950.0, N_sc=3.0, tau_ph=2500.0, fA=0.30)),
    ("fA = 0.60 (fixed lam=950, Nsc=3.0)",  dict(lam_w2_mev2=950.0, N_sc=3.0, tau_ph=2500.0, fA=0.60)),
]
sens_res = {}
for slbl, kw in sens_rows:
    r = run_ode(**kw)
    sens_res[slbl[:10]] = r
    print(f"    {slbl:38s}: a(0.041)={r['a'][0]:5.1f}, a(0.344)={r['a'][3]:5.1f}, a(1.122)={r['a'][-1]:5.1f} | "
          f"ratio={r['ratio']:.2f}x | p_E={r['p24']:.2f} | MAPE={r['mape']:4.1f}% | R^2={r['r2']:+.4f}")
opt_fA60 = minimize_scalar(lambda x: run_ode(lam_w2_mev2=x, N_sc=3.0, tau_ph=2500.0, fA=0.60)['mape'],
                           bounds=(300.0, 1800.0), method='bounded', options={'xatol': 3.0})
r_fA60_ref = run_ode(lam_w2_mev2=opt_fA60.x, N_sc=3.0, tau_ph=2500.0, fA=0.60)
print(f"    fA = 0.60 (1-param refit lam*={opt_fA60.x:5.1f}, N=3): a(0.041)={r_fA60_ref['a'][0]:5.1f}, "
      f"a(0.344)={r_fA60_ref['a'][3]:5.1f}, a(1.122)={r_fA60_ref['a'][-1]:5.1f} | "
      f"ratio={r_fA60_ref['ratio']:.2f}x | p_E={r_fA60_ref['p24']:.2f} | MAPE={r_fA60_ref['mape']:4.1f}% | R^2={r_fA60_ref['r2']:+.4f}")
assert abs(sens_res["N_sc = 2.0"]["mape"] - 25.2) < 1.0 and abs(sens_res["N_sc = 6.0"]["mape"] - 18.1) < 1.0

# [4] Full Non-Thermal Energy-Resolved BKE (no Fermi-Dirac ansatz)
print("\n  [4] Full Non-Thermal Energy-Resolved BKE (hw=22.5 meV, 40 fs pump):")
dE_b = 0.01125; E_b = np.arange(-1.20375, 2.408, dE_b)
rho_cb_b = np.interp(E_b, E_full, rho_cb); rho_vb_b = np.interp(E_b, E_full, rho_vb)
idx_cb = E_b >= 0.12; idx_vb = E_b <= 0.00
m_cb = np.where(rho_cb_b > 1e-4)[0]; m_vb = np.where(rho_vb_b > 1e-4)[0]
n_cb_g, n_vb_g = len(m_cb), len(m_vb)

T_tb = np.geomspace(100.0, 7000.0, 300)
u_tb = np.zeros_like(T_tb); mu_tb = np.zeros_like(T_tb)
for i, Tk in enumerate(T_tb):
    kT = KB * Tk; lo, hi = -0.3, 0.5
    for _ in range(32):
        mid = 0.5*(lo+hi)
        if np.sum(rho_cb_b/(np.exp(np.clip((E_b-mid)/kT,-60,60))+1))*dE_b > np.sum(rho_vb_b/(np.exp(np.clip((mid-E_b)/kT,-60,60))+1))*dE_b: hi = mid
        else: lo = mid
    mu = 0.5*(lo+hi); mu_tb[i] = mu
    u_tb[i] = (np.sum(E_b*rho_cb_b/(np.exp(np.clip((E_b-mu)/kT,-60,60))+1)*idx_cb)
             - np.sum(E_b*rho_vb_b/(np.exp(np.clip((mu-E_b)/kT,-60,60))+1)*idx_vb)) * dE_b
u_tb -= u_tb[0]

def run_full_bke(F_inc, tau_ee=15.0, lam_w2_mev2=1050.0, f_pol=0.25, N_sc=3.0, tau_ph=2500.0, fA=0.45, beta_on=True):
    hw_op = 0.0225; sh = 2; T_ini = 100.0
    rate_bare = (np.pi / HBAR) * ((lam_w2_mev2 * 1e-6 / hw_op) / (2.0 * 0.65))
    C_bath = (24.0 - N_sc) * 0.75 * KB
    N_ini = 1.0 / (np.exp(hw_op / (KB * T_ini)) - 1.0)
    u0 = absorbed_u(F_inc, fA=fA)
    beta_cb = (1.0 / (500.0 + 1400.0 * F_inc)) if beta_on else 0.0

    fe_eq = 1.0 / (np.exp(np.clip((E_b - 0.077)/(KB*T_ini), -60, 60)) + 1.0) * idx_cb
    fh_eq = 1.0 / (np.exp(np.clip((0.077 - E_b)/(KB*T_ini), -60, 60)) + 1.0) * idx_vb
    u_eq0 = (np.sum(E_b * rho_cb_b * fe_eq) - np.sum(E_b * rho_vb_b * fh_eq)) * dE_b

    wA = fA * 0.30 * (1.0 - np.exp(-F_inc / 0.30)); wB = (1.0 - fA) * F_inc; fracA = wA / (wA + wB)
    ge_p = rho_cb_b * (fracA * np.exp(-0.5*((E_b - 1.40)/0.12)**2) + (1.0 - fracA) * np.exp(-0.5*((E_b - 0.90)/0.25)**2))
    gh_p = rho_vb_b * (fracA * np.exp(-0.5*((E_b + 0.15)/0.07)**2) + (1.0 - fracA) * np.exp(-0.5*((E_b + 0.65)/0.22)**2))
    ge_p /= (np.sum(ge_p) * dE_b); gh_p /= (np.sum(gh_p) * dE_b)
    n_pump = u0 / ((np.sum(E_b * ge_p) - np.sum(E_b * gh_p)) * dE_b)
    sig_pump = 40.0 / (2.0 * np.sqrt(2.0 * np.log(2.0)))

    w_cbm = np.exp(-np.maximum(0.0, E_b - 0.225) / 0.15) * idx_cb
    w_vbm = np.exp(-np.maximum(0.0, -0.085 - E_b) / 0.15) * idx_vb
    mlo = rho_cb_b[:-sh] > 1e-6; mhi = rho_cb_b[sh:] > 1e-6
    mvhi = rho_vb_b[sh:] > 1e-6; mvlo = rho_vb_b[:-sh] > 1e-6

    def rhs(t, y):
        fe = np.zeros_like(E_b); fh = np.zeros_like(E_b)
        fe[m_cb] = np.clip(y[:n_cb_g], 0.0, 1.0); fh[m_vb] = np.clip(y[n_cb_g:n_cb_g+n_vb_g], 0.0, 1.0)
        N_s, T_L = y[-2], y[-1]
        g_t = n_pump * np.exp(-0.5 * (t / sig_pump)**2) / (np.sqrt(2.0 * np.pi) * sig_pump)
        dfe_p = np.zeros_like(E_b); dfh_p = np.zeros_like(E_b)
        dfe_p[m_cb] = g_t * ge_p[m_cb] / rho_cb_b[m_cb] * (1.0 - fe[m_cb])
        dfh_p[m_vb] = g_t * gh_p[m_vb] / rho_vb_b[m_vb] * (1.0 - fh[m_vb])

        u_cur = max(0.0, (np.sum(E_b * rho_cb_b * fe) - np.sum(E_b * rho_vb_b * fh)) * dE_b - u_eq0)
        Te_e = float(np.interp(u_cur, u_tb, T_tb)); mu_e = float(np.interp(u_cur, u_tb, mu_tb))
        kT = KB * Te_e
        dfe_ee = (1.0/(np.exp(np.clip((E_b - mu_e)/kT, -60, 60)) + 1.0)*idx_cb - fe) / tau_ee
        dfh_ee = (1.0/(np.exp(np.clip((mu_e - E_b)/kT, -60, 60)) + 1.0)*idx_vb - fh) / tau_ee

        S_eff = (1.0 - f_pol)*float(np.interp(Te_e, T_scr_nodes, S_def_nodes)) + f_pol*float(np.interp(Te_e, T_scr_nodes, S_pol_nodes))
        rc = rate_bare * S_eff
        J_cb = rc * rho_cb_b[sh:] * rho_cb_b[:-sh] * (fe[sh:]*(1-fe[:-sh])*(N_s+1) - fe[:-sh]*(1-fe[sh:])*N_s)
        dfe_ph = np.zeros_like(E_b)
        dfe_ph[:-sh][mlo] += J_cb[mlo] / rho_cb_b[:-sh][mlo]
        dfe_ph[sh:][mhi]  -= J_cb[mhi] / rho_cb_b[sh:][mhi]

        J_vb = rc * rho_vb_b[:-sh] * rho_vb_b[sh:] * (fh[:-sh]*(1-fh[sh:])*(N_s+1) - fh[sh:]*(1-fh[:-sh])*N_s)
        dfh_ph = np.zeros_like(E_b)
        dfh_ph[sh:][mvhi]  += J_vb[mvhi] / rho_vb_b[sh:][mvhi]
        dfh_ph[:-sh][mvlo] -= J_vb[mvlo] / rho_vb_b[:-sh][mvlo]

        dfe_rec = -beta_cb * w_cbm * (fe - fe_eq)
        dn_rec = np.sum(rho_cb_b * (-dfe_rec)) * dE_b
        dfh_rec = -(dn_rec / max(1e-12, np.sum(rho_vb_b * w_vbm * (fh - fh_eq)) * dE_b)) * w_vbm * (fh - fh_eq)

        P_tot = hw_op * (np.sum(J_cb) + np.sum(J_vb)) * dE_b
        N_eq = 1.0 / (np.exp(hw_op / (KB * max(T_L, 50.0))) - 1.0)
        dy = np.empty_like(y)
        dy[:n_cb_g] = (dfe_p + dfe_ee + dfe_ph + dfe_rec)[m_cb]
        dy[n_cb_g:n_cb_g+n_vb_g] = (dfh_p + dfh_ee + dfh_ph + dfh_rec)[m_vb]
        dy[-2] = P_tot / (N_sc * hw_op) - (N_s - N_eq) / tau_ph
        dy[-1] = (N_sc * hw_op * (N_s - N_eq) / tau_ph) / C_bath
        return dy

    y0 = np.concatenate([fe_eq[m_cb], fh_eq[m_vb], [N_ini, T_ini]])
    t_eval = np.arange(-200.0, 2205.0, 5.0)
    sol = solve_ivp(rhs, (-200.0, 2200.0), y0, method='RK45', t_eval=t_eval, rtol=1e-6, atol=1e-8)

    def tot_E(it):
        fe = np.zeros_like(E_b); fh = np.zeros_like(E_b)
        fe[m_cb] = sol.y[:n_cb_g, it]; fh[m_vb] = sol.y[n_cb_g:n_cb_g+n_vb_g, it]
        u_el = (np.sum(E_b*rho_cb_b*fe) - np.sum(E_b*rho_vb_b*fh))*dE_b - u_eq0
        return u_el + N_sc*hw_op*(sol.y[-2, it] - N_ini) + C_bath*(sol.y[-1, it] - T_ini)
    e_err = abs(tot_E(-1) - tot_E(80)) / max(tot_E(80), 1e-9)

    sig_Eb = (0.050 / (2.0 * np.sqrt(2.0 * np.log(2.0)))) / dE_b
    I_Et = np.zeros((len(E_MEAS), len(t_eval)))
    for it in range(len(t_eval)):
        fe = np.zeros_like(E_b); fe[m_cb] = sol.y[:n_cb_g, it]
        I_Et[:, it] = np.interp(E_MEAS, E_b, gaussian_filter1d(rho_cb_b * fe, sig_Eb))
    a_s, p_e, taus, tpks = fit_trarpes(t_eval, I_Et)
    return a_s, p_e, taus, tpks, e_err

_, _, _, _, cerr_0 = run_full_bke(0.3443, beta_on=False)
print(f"    BKE total energy conservation check (closed e + hot-ph + bath, t=200..2200 fs): dE/E = {cerr_0:.2e}")
assert cerr_0 < 2e-3

# Report BKE at common ODE lam=950 meV^2 as well as BKE-calibrated lam=1050 meV^2
bke950_a, bke950_p, tau_bke950 = [], [], None
for i, F in enumerate(F_INSET):
    a_s, p_e, taus, _, _ = run_full_bke(F, tau_ee=15.0, lam_w2_mev2=950.0, beta_on=True)
    bke950_a.append(a_s); bke950_p.append(p_e)
    if i == 3: tau_bke950 = taus
bke950_a = np.array(bke950_a)
mape_bke950 = float(np.mean(np.abs(bke950_a - A_INSET) / A_INSET) * 100.0)
r2_bke950 = float(1.0 - np.sum((bke950_a - A_INSET)**2) / np.sum((A_INSET - A_INSET.mean())**2))
rmse_bke950 = float(np.sqrt(np.mean((np.interp(E_3C, E_MEAS, tau_bke950) - T_3C)**2)))
print(f"    BKE at common ODE lam*<w^2>=950 meV^2 (tau_ee=15 fs): MAPE={mape_bke950:.1f}%, R^2={r2_bke950:.4f}, "
      f"ratio={bke950_a[-1]/bke950_a[0]:.2f}x, p_E={bke950_p[3]:.2f}, Fig3c RMSE={rmse_bke950:.1f} fs")

bke_a, bke_p, bke_shift = [], [], []
tau_bke_024 = None
print("    BKE at BKE-calibrated lam*<w^2>=1050 meV^2 (tau_ee=15 fs, N_sc=3.0):")
for i, (F, ae) in enumerate(zip(F_INSET, A_INSET)):
    a_s, p_e, taus, tpks, _ = run_full_bke(F, tau_ee=15.0, lam_w2_mev2=1050.0, beta_on=True)
    bke_a.append(a_s); bke_p.append(p_e); bke_shift.append(tpks[1] - tpks[-1])
    if i == 3: tau_bke_024 = taus
    print(f"      F_inc={F:5.3f}: a_BKE={a_s:6.1f} vs a_EXP={ae:6.1f} fs*eV | p_E={p_e:.2f} | t_pk(1.25->0.21)={tpks[-1]:+3.0f}->{tpks[1]:+3.0f} fs")

bke_a = np.array(bke_a)
mape_bke = float(np.mean(np.abs(bke_a - A_INSET) / A_INSET) * 100.0)
r2_bke = float(1.0 - np.sum((bke_a - A_INSET)**2) / np.sum((A_INSET - A_INSET.mean())**2))
t_pred_bke = np.interp(E_3C, E_MEAS, tau_bke_024)
rmse_bke_3c = float(np.sqrt(np.mean((t_pred_bke - T_3C)**2)))
chi2_bke_3c = float(np.mean(((t_pred_bke - T_3C) / S_3C)**2))
print(f"    BKE (1050 meV^2) Global Summary: MAPE = {mape_bke:.1f}%, R^2 = {r2_bke:.4f}, ratio = {bke_a[-1]/bke_a[0]:.2f}x (EXP 5.86x)")
print(f"    BKE (1050 meV^2) Fig. 3(c) 20 pts: RMSE = {rmse_bke_3c:.1f} fs, chi2_red = {chi2_bke_3c:.2f}")
print(f"    BKE (1050 meV^2) Fig. 3(d) 4 curves [0.12, 0.24, 0.36, 0.44]: SIM = {fmt_list(bke_a[2:6], 1)} vs DASHED = {fmt_list(A_DASHED, 1)}")

assert mape_bke < 10.0 and r2_bke > 0.97
assert rmse_bke_3c < 26.0 and chi2_bke_3c < 0.40
assert min(bke_shift) >= 65.0

print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - t_start:.1f} s!")
print("=" * 78)
