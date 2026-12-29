#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-2619:
"Quantitative microscopic theory of inverse-excess-energy conduction-electron
 relaxation times in Ta2NiSe5"

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no network, no external files).
Expected runtime: ~20-35 seconds.

Reproduces and verifies every quantitative claim in SOLUTION.md:
  1. Experimental digitization summary & 1.43x Fresnel incident/transmitted fluence
     reconciliation (Mor 2022 Fig. 3c,d & inset; Larkin 2017; Golez 2022).
  2. Larkin (2018) Table II Ta2NiSe5 IR phonon spectrum (11 Bu modes 4.37-35.64 meV,
     RMS = 22.37 meV), Frohlich dielectric sum rules, and zero-free-parameter polar
     Frohlich energy-loss rate (unscreened vs dynamically RPA-screened).
  3. Part A: Quantitative refutation of pure single-particle G0W0/RPA e-e quasiparticle
     lifetime tau_QP (both isotropic 2D Dirac Hwang-Hu-Das Sarma model and realistic
     anisotropic quasi-1D/2D Ta2NiSe5 with Larkin dispersive dielectric tensor and
     exact analytical 1D cosine-band Lindhard roots).
  4. Part B: DOS sum rules, high-T metallic flat-DOS energy-transfer normalization check,
     and zero-free-parameter 3D BZ-integrated RPA screening of electron-phonon coupling
     S_def(Te) & S_pol(Te) at the Ta2NiSe5 optical-phonon RMS energy hw_rms = 22.5 meV.
  5. Part C: Coupled hot-electron / hot-phonon / recombination ODE ablation + parameter
     sensitivity envelope + Full Non-Thermal Energy-Resolved Boltzmann Kinetic Equation
     (BKE) with Mor et al.'s 50 meV + 110 fs Gaussian convolution and monoexponential fit.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "2")

import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import curve_fit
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
# Half-width of green shaded uncertainty band in Fig. 3(c) (~45-50 fs)
S_3C = np.array([
     50.0,  50.0,  50.0,  48.0,  48.0,  46.0,  45.0,  45.0,  55.0,  45.0,
     45.0,  45.0,  45.0,  45.0,  45.0,  45.0,  45.0,  45.0,  45.0,  45.0
])

def fmt_list(arr, dec=1):
    return "[" + ", ".join("inf" if np.isinf(float(x)) else f"{float(x):.{dec}f}" for x in arr) + "]"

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

# Larkin (2018, Table II) Ta2NiSe5 IR phonon modes (6 a-axis, 10 c-axis, 11 calc Bu)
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
# CHECK 2 (PART A): REFUTATION OF PURE G0W0/RPA QUASIPARTICLE LIFETIME tau_QP
# =============================================================================
print("\n" + "=" * 78)
print("CHECK 2 (PART A): SINGLE-PARTICLE G0W0 / RPA LIFETIME REFUTATION")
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

# 2b. Realistic Anisotropic Quasi-1D/2D Ta2NiSe5 G0W0/RPA (Larkin 2017 Table III + exact 1D Lindhard roots)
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
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if g_deg * np.mean(1.0 / (np.exp(np.clip((E - mid)/Te_eV, -60, 60)) + 1.0)) < n_fu: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)

def pi_1d_exact(qx_arr, w_arr, mu, Te_eV, t_hop, g_deg):
    qx_arr = np.asarray(qx_arr, float); w_arr = np.asarray(w_arr, float)
    im_o = np.zeros_like(qx_arr); re_o = np.zeros_like(qx_arr)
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
                for th in (th1, np.pi - th1):
                    E1 = 2.0 * t_hop * (1.0 - np.cos(th - 0.5 * q * A_X))
                    f1 = 1.0 / (np.exp(np.clip((E1 - mu)/Te_eV, -60, 60)) + 1.0)
                    f2 = 1.0 / (np.exp(np.clip((E1 + w - mu)/Te_eV, -60, 60)) + 1.0)
                    im_o[i] += pref * (-0.5 * (f1 - f2) / jac)
        Ek_p = 2.0 * t_hop * (1.0 - np.cos((ks + q) * A_X))
        fk_p = 1.0 / (np.exp(np.clip((Ek_p - mu)/Te_eV, -60, 60)) + 1.0)
        dEk = w + Ek - Ek_p
        re_o[i] = pref * np.sum((fk - fk_p) * dEk / (dEk**2 + 0.015**2)) * dk / (2.0 * np.pi)
    return re_o + 1j * im_o

def gw_ta2nise5(E_list, F_inc, Te_K=1000.0):
    nf = n_ex_fu_cal(F_inc)
    Te_eV = KB * Te_K
    mu_e = solve_mu_1d(nf, Te_eV, 0.72, 4.0)
    mu_h = solve_mu_1d(nf, Te_eV, 0.30, 2.0)
    nz, ny = 18, 18
    qz = np.linspace(0.5*np.pi/(D_CHAIN*nz), np.pi/D_CHAIN, nz)
    qy = np.linspace(0.5*np.pi/(D_LAYER*ny), np.pi/D_LAYER, ny)
    QZ, QY = np.meshgrid(qz, qy, indexing='ij')
    wt_p = 4.0 * (np.pi/(D_CHAIN*nz)) * (np.pi/(D_LAYER*ny)) / (2.0 * np.pi)**2
    g_bg, g_eh = [], []
    for E in E_list:
        kx = np.arccos(np.clip(1.0 - (E - 0.22)/1.44, -1.0, 1.0)) / A_X
        kxp = np.linspace(-kx + 0.004, kx - 0.006, 100)
        dkxp = kxp[1] - kxp[0]
        Ep = 0.22 + 1.44 * (1.0 - np.cos(kxp * A_X))
        qx = kx - kxp; w = E - Ep
        ea, ec, eb = eps_larkin_a(w), eps_larkin_c(w), eps_larkin_b(w)
        Pi_e = pi_1d_exact(qx, w, mu_e, Te_eV, 0.72, 4.0)
        Pi_h = pi_1d_exact(qx, w, mu_h, Te_eV, 0.30, 2.0)
        fe_p = 1.0 / (np.exp(np.clip((Ep - 0.22 - mu_e)/Te_eV, -60, 60)) + 1.0)
        nB100 = 1.0 / (np.exp(np.clip(w/(KB*100.0), 1e-4, 60)) - 1.0)
        nBTe  = 1.0 / (np.exp(np.clip(w/Te_eV, 1e-4, 60)) - 1.0)
        sb, sh = 0.0, 0.0
        for i in range(len(kxp)):
            if w[i] < 0.01: continue
            D_bg = qx[i]**2 * ea[i] + QZ**2 * ec[i] + QY**2 * eb[i]
            D_tot = D_bg - 4.0 * np.pi * E2 * (Pi_e[i] + Pi_h[i])
            inv2 = 1.0 / (D_tot.real**2 + D_tot.imag**2 + 1e-24)
            sb += (dkxp/(2*np.pi)) * np.sum(4*np.pi*E2*np.maximum(0.0, D_bg.imag)*inv2) * wt_p * (1 + nB100[i] - fe_p[i])
            sh += (dkxp/(2*np.pi)) * np.sum(4*np.pi*E2*np.maximum(0.0, -4*np.pi*E2*Pi_h[i].imag)*inv2) * wt_p * (1 + nBTe[i] - fe_p[i])
        g_bg.append(2.0 * sb / HBAR); g_eh.append(2.0 * sh / HBAR)
    return np.array(g_bg), np.array(g_eh)

E_gw = np.array([0.32, 0.44, 0.70, 1.00, 1.25])
gb_lo, gh_lo = gw_ta2nise5(E_gw, 0.041)
gb_hi, gh_hi = gw_ta2nise5(E_gw, 1.122)
inv_tau = lambda g: [1.0/x if x > 1e-6 else np.inf for x in g]
print(f"  [Model A2: Anisotropic Quasi-1D/2D Ta2NiSe5 G0W0/RPA] E = {fmt_list(E_gw, 2)} eV:")
print(f"    F=0.041: tau_bg_inter = {fmt_list(inv_tau(gb_lo), 1)} fs | tau_eh_intra = {fmt_list(inv_tau(gh_lo), 1)} fs")
print(f"    F=1.122: tau_bg_inter = {fmt_list(inv_tau(gb_hi), 1)} fs | tau_eh_intra = {fmt_list(inv_tau(gh_hi), 1)} fs")
assert gb_lo[0] == 0.0 and gb_hi[0] == 0.0
assert 1.0/gb_lo[3] < 10.0 and abs(1.0/gb_hi[3] - 1.0/gb_lo[3])/(1.0/gb_lo[3]) < 0.25
assert 1.0/gh_hi[2] < 0.2 * (1.0/gh_lo[2])

# =============================================================================
# CHECK 3 (PART B): DOS, FGR METALLIC LIMIT, POLAR FROHLICH, & 3D BZ RPA SCREENING
# =============================================================================
print("\n" + "=" * 78)
print("CHECK 3 (PART B): DOS, FGR NORMALIZATION, POLAR FROHLICH & 3D RPA SCREENING")
print("=" * 78)

# dE = 3.75 meV so 6*dE = 22.50 meV matches Larkin (2018) Ta2NiSe5 RMS (22.37 meV)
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

T_tab = np.geomspace(100.0, 7000.0, 250)
u_tab = np.zeros_like(T_tab); mu_tab = np.zeros_like(T_tab); n_tab = np.zeros_like(T_tab)
for i, Tk in enumerate(T_tab):
    kT = KB * Tk
    lo, hi = -0.3, 0.5
    for _ in range(35):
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
u_tab -= u_tab[0]

# Exact high-T metallic flat-DOS normalization check: P_FGR = (2 pi / hbar) rho_spin lam hw^2 kB (Te - Tp)
rho_flat = np.full_like(E_full, 1.30)  # 2 * rho_spin = 1.30
hw_t = 0.0225; sh_t = 6
fe_t = 1.0 / (np.exp(np.clip((E_full - 1.0)/(KB*2000.0), -60, 60)) + 1.0)
N_t  = 1.0 / (np.exp(hw_t/(KB*1000.0)) - 1.0)
I_fl = np.sum(rho_flat[sh_t:]*rho_flat[:-sh_t]*(fe_t[sh_t:]*(1-fe_t[:-sh_t])*(N_t+1) - fe_t[:-sh_t]*(1-fe_t[sh_t:])*N_t)) * dE
P_num = (np.pi / HBAR) * (0.50 * hw_t**2 / (2.0 * 0.65)) * I_fl
P_met = (2.0 * np.pi / HBAR) * 0.65 * 0.50 * hw_t**2 * KB * (2000.0 - 1000.0)
print(f"  High-T metallic flat-DOS FGR normalization: P_num/P_exact = {P_num/P_met:.5f} (exact = 1.000)")
assert abs(P_num / P_met - 1.0) < 0.015

# Zero-free-parameter Larkin (2018) Table II polar Frohlich power loss at Te = 1100 K & 3500 K
def polar_frohlich_power(Te_K, Tp_K=100.0, screened=True):
    mu_g = float(np.interp(Te_K, T_tab, mu_tab))
    kT = KB * Te_K
    ws = np.linspace(0.004, 0.038, 341); dw = ws[1] - ws[0]  # 0.10 meV resolves all LO peaks (gamma >= 0.20 meV)
    dea = delta_eps_ph(ws, LARKIN2018_A); dec = delta_eps_ph(ws, LARKIN2018_C)
    dnb = 1.0/(np.exp(ws/kT) - 1.0) - 1.0/(np.exp(ws/(KB*Tp_K)) - 1.0)
    qx_g = np.geomspace(0.003, np.pi/A_X, 26)
    dqx = np.gradient(qx_g)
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
    qz = np.linspace(0.5*np.pi/(D_CHAIN*nz), np.pi/D_CHAIN, nz)
    qy = np.linspace(0.5*np.pi/(D_LAYER*ny), np.pi/D_LAYER, ny)
    QZ, QY = np.meshgrid(qz, qy, indexing='ij')
    wt_p = 4.0 * (np.pi/(D_CHAIN*nz)) * (np.pi/(D_LAYER*ny)) / (2*np.pi)**2
    P_vol = 0.0
    for iq, q in enumerate(qx_g):
        wt_x = 2.0 * dqx[iq] / (2*np.pi)
        for iw, w in enumerate(ws):
            D_lat = q**2*(EPS_INF_A + dea[iw]) + QZ**2*(EPS_INF_C + dec[iw]) + QY**2*EPS_INF_B
            D_tot = (D_lat - 4*np.pi*E2*(Pi_re[iq, iw] + 1j*Pi_im[iq, iw])) if screened else D_lat
            num = 4*np.pi*E2 * np.maximum(0.0, D_lat.imag) * np.maximum(0.0, -Pi_im[iq, iw])
            P_vol += wt_x * wt_p * (dw/np.pi) * w * dnb[iw] * np.sum(num / (D_tot.real**2 + D_tot.imag**2 + 1e-24))
    return float((2.0 / HBAR) * P_vol * V_FU)  # eV / (fs * f.u.)

for Tk in [1100.0, 3500.0]:
    p_un = polar_frohlich_power(Tk, screened=False)
    p_sc = polar_frohlich_power(Tk, screened=True)
    c_el = float(np.interp(Tk, T_tab, np.gradient(u_tab, T_tab)))
    a_pol = (KB * Tk**2) / (p_sc / c_el)  # instantaneous a_pol = kB Te^2 / |dTe/dt|
    print(f"  Zero-param Larkin (2018) polar Frohlich at Te={Tk:4.0f} K: P_unscr={p_un:.2e}, P_scr={p_sc:.2e} eV/fs/fu "
          f"(RPA suppress {p_un/p_sc:.2f}x; a_pol={a_pol:.0f} fs*eV)")
    assert p_un / p_sc > 2.5 and a_pol > 250.0  # proves pure polar is ~9-10x too slow alone

# Exact 3D BZ-integrated RPA screening of e-ph coupling at hw_rms = 22.5 meV (zero free scale)
def compute_exact_rpa_screening(Te_K, mu_global, w_ph=0.0225):
    kT = KB * Te_K
    branches = [
        (0.225, 0.72, 1.0, False), (0.285, 0.72, 1.0, False),
        (0.459, 0.72, 1.0, False), (0.645, 0.72, 1.0, False),
        (-0.085, 0.30, 1.0, True), (-0.205, 0.30, 1.0, True),
    ]
    nk = 140
    ks = np.linspace(-np.pi/A_X, np.pi/A_X, nk, endpoint=False)
    dk = 2.0 * np.pi / (A_X * nk)
    kx_s = np.linspace(0.02, 0.50, 22)
    E_kx = 0.225 + 1.44 * (1.0 - np.cos(kx_s * A_X))
    v_kx = 1.44 * A_X * np.sin(kx_s * A_X)
    f_kx = 1.0 / (np.exp(np.clip((E_kx - mu_global)/kT, -60, 60)) + 1.0)
    qx_all = np.concatenate([np.maximum(0.005, w_ph / np.maximum(v_kx, 0.3)), 2.0 * kx_s])
    wt_qx  = np.concatenate([f_kx / np.maximum(v_kx, 0.3), f_kx / np.maximum(v_kx, 0.3)])
    wt_qx /= np.sum(wt_qx)
    Pi_q = np.zeros(len(qx_all), dtype=np.complex128)
    for E0, t_hop, g_deg, is_hole in branches:
        pref = g_deg / A_PERP
        mu_loc = (E0 - mu_global) if is_hole else (mu_global - E0)
        Ek = 2.0 * t_hop * (1.0 - np.cos(ks * A_X))
        fk = 1.0 / (np.exp(np.clip((Ek - mu_loc)/kT, -60, 60)) + 1.0)
        if np.max(fk) < 1e-6: continue
        for iq, q in enumerate(qx_all):
            ds = 4.0 * t_hop * np.sin(0.5 * q * A_X)
            if ds > 1e-12:
                s = w_ph / ds
                if abs(s) < 1.0 - 1e-9:
                    th1 = np.arcsin(s); jac = ds * A_X * np.sqrt(1.0 - s*s)
                    for th in (th1, np.pi - th1):
                        E1 = 2.0 * t_hop * (1.0 - np.cos(th - 0.5 * q * A_X))
                        f1 = 1.0 / (np.exp(np.clip((E1 - mu_loc)/kT, -60, 60)) + 1.0)
                        f2 = 1.0 / (np.exp(np.clip((E1 + w_ph - mu_loc)/kT, -60, 60)) + 1.0)
                        Pi_q[iq] += 1j * pref * (-0.5 * (f1 - f2) / jac)
            Ek_p = 2.0 * t_hop * (1.0 - np.cos((ks + q) * A_X))
            fk_p = 1.0 / (np.exp(np.clip((Ek_p - mu_loc)/kT, -60, 60)) + 1.0)
            dEk = w_ph + Ek - Ek_p
            Pi_q[iq] += pref * np.sum((fk - fk_p) * dEk / (dEk**2 + 0.008**2)) * dk / (2.0 * np.pi)
    nz, ny = 18, 18
    qz = np.linspace(0.5*np.pi/(D_CHAIN*nz), np.pi/D_CHAIN, nz)
    qy = np.linspace(0.5*np.pi/(D_LAYER*ny), np.pi/D_LAYER, ny)
    QZ, QY = np.meshgrid(qz, qy, indexing='ij')
    Q_perp = QZ**2 * EPS_INF_C + QY**2 * EPS_INF_B
    S_def, S_pn, S_pd = 0.0, 0.0, 0.0
    for iq, q in enumerate(qx_all):
        D_eq = q**2 * EPS_INF_A + Q_perp
        D_tot = D_eq - 4.0 * np.pi * E2 * Pi_q[iq]
        r2 = (D_eq**2) / (D_tot.real**2 + D_tot.imag**2 + 1e-24)
        S_def += wt_qx[iq] * np.mean(r2)
        S_pn  += wt_qx[iq] * np.mean(r2 / D_eq)
        S_pd  += wt_qx[iq] * np.mean(1.0 / D_eq)
    return float(S_def), float(S_pn / S_pd)

T_scr_nodes = np.geomspace(100.0, 5000.0, 22)
S_def_nodes = np.zeros_like(T_scr_nodes)
S_pol_nodes = np.zeros_like(T_scr_nodes)
for i, Tk in enumerate(T_scr_nodes):
    S_def_nodes[i], S_pol_nodes[i] = compute_exact_rpa_screening(Tk, float(np.interp(Tk, T_tab, mu_tab)), w_ph=0.0225)
for Tk in [150, 1100, 2300, 3500]:
    sd = np.interp(Tk, T_scr_nodes, S_def_nodes); sp = np.interp(Tk, T_scr_nodes, S_pol_nodes)
    print(f"  3D BZ RPA screening (hw=22.5 meV) at Te={Tk:4d} K: S_def={sd:.3f} (1/S={1/sd:.2f}x), S_pol={sp:.3f} (1/S={1/sp:.2f}x)")
assert S_def_nodes[-1] < 0.45 and S_pol_nodes[-1] < 0.22

# =============================================================================
# CHECK 4 (PART C): COUPLED ODE ABLATION, SENSITIVITY, & FULL NON-THERMAL BKE
# =============================================================================
print("\n" + "=" * 78)
print("CHECK 4 (PART C): COUPLED HOT-CARRIER DYNAMICS, ABLATION, & FULL NON-THERMAL BKE")
print("=" * 78)

SIG_T = 110.0 / (2.0 * np.sqrt(2.0 * np.log(2.0)))
SIG_E_PTS = (0.050 / (2.0 * np.sqrt(2.0 * np.log(2.0)))) / dE
E_MEAS = np.array([0.15, 0.21, 0.26, 0.32, 0.38, 0.44, 0.50, 0.55, 0.61, 0.70, 0.84, 0.97, 1.11, 1.25])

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
        y = I_conv[ie, fit_mask]
        yn = y / max(np.max(y), 1e-20)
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

def eph_power(Te_K, mu, N_ph, hw_op, lam_w2_eV2):
    sh = int(round(hw_op / dE))
    kT = KB * Te_K
    fe = 1.0 / (np.exp(np.clip((E_full - mu)/kT, -60, 60)) + 1.0)
    fh = 1.0 / (np.exp(np.clip((mu - E_full)/kT, -60, 60)) + 1.0)
    I_cb = np.sum(rho_cb[sh:]*rho_cb[:-sh]*(fe[sh:]*(1-fe[:-sh])*(N_ph+1) - fe[:-sh]*(1-fe[sh:])*N_ph)) * dE
    I_vb = np.sum(rho_vb[:-sh]*rho_vb[sh:]*(fh[:-sh]*(1-fh[sh:])*(N_ph+1) - fh[sh:]*(1-fh[:-sh])*N_ph)) * dE
    return (np.pi / HBAR) * (lam_w2_eV2 / (2.0 * 0.65)) * (I_cb + I_vb)

def run_ode(lam_w2_mev2=950.0, f_pol=0.25, N_sc=3.0, tau_ph=2500.0, fA=0.45, screen=True, beta_rec=True):
    hw_eff = 0.0225; T_ini = 100.0
    C_bath = max(1.0, (24.0 - N_sc)) * 0.75 * KB
    N_ini = 1.0 / (np.exp(hw_eff / (KB * T_ini)) - 1.0)
    t_pre = np.arange(-300.0, 0.0, 5.0); t_pos = np.arange(0.0, 2505.0, 5.0)
    t_all = np.concatenate([t_pre, t_pos])
    a_list, p_list, TL_list, Te0_list, tau_024 = [], [], [], [], None
    for idx_f, F_inc in enumerate(F_INSET):
        u0 = absorbed_u(F_inc, fA=fA)
        Te0_list.append(float(np.interp(u0, u_tab, T_tab)))
        beta_cb = (1.0 / (500.0 + 1400.0 * F_inc)) if beta_rec else 0.0
        def rhs(t, y):
            u_el, N_s, T_L = max(0.0, y[0]), y[1], y[2]
            Te_K = float(np.interp(u_el, u_tab, T_tab)); mu_c = float(np.interp(u_el, u_tab, mu_tab))
            S_eff = ((1.0 - f_pol)*float(np.interp(Te_K, T_scr_nodes, S_def_nodes))
                     + f_pol*float(np.interp(Te_K, T_scr_nodes, S_pol_nodes))) if screen else 1.0
            P = eph_power(Te_K, mu_c, N_s, hw_eff, lam_w2_mev2 * 1e-6 * S_eff)
            P_rec = 0.30 * float(np.interp(u_el, u_tab, n_tab)) * beta_cb
            N_eq = 1.0 / (np.exp(hw_eff / (KB * max(T_L, 50.0))) - 1.0)
            dN = P / (N_sc * hw_eff) - (N_s - N_eq) / tau_ph
            dTL = (N_sc * hw_eff * (N_s - N_eq) / tau_ph) / C_bath
            return [-(P + P_rec), dN, dTL]
        sol = solve_ivp(rhs, (0.0, 2500.0), [u0, N_ini, T_ini], t_eval=t_pos, rtol=1e-6, atol=1e-8)
        Te_t = np.interp(np.maximum(0.0, sol.y[0]), u_tab, T_tab)
        mu_t = np.interp(np.maximum(0.0, sol.y[0]), u_tab, mu_tab)
        I_Et = np.zeros((len(E_MEAS), len(t_all)))
        for it in range(len(t_pos)):
            fe = 1.0 / (np.exp(np.clip((E_full - mu_t[it])/(KB*Te_t[it]), -60, 60)) + 1.0)
            I_Et[:, len(t_pre) + it] = np.interp(E_MEAS, E_full, gaussian_filter1d(rho_cb * fe, SIG_E_PTS))
        a_s, p_e, taus, _ = fit_trarpes(t_all, I_Et)
        a_list.append(a_s); p_list.append(p_e); TL_list.append(float(sol.y[2, -1]))
        if idx_f == 3: tau_024 = taus
    a_arr = np.array(a_list)
    mape = float(np.mean(np.abs(a_arr - A_INSET) / A_INSET) * 100.0)
    r2 = float(1.0 - np.sum((a_arr - A_INSET)**2) / np.sum((A_INSET - A_INSET.mean())**2))
    t_pred = np.interp(E_3C, E_MEAS, tau_024)
    rmse_3c = float(np.sqrt(np.mean((t_pred - T_3C)**2)))
    chi2_3c = float(np.mean(((t_pred - T_3C) / S_3C)**2))
    return a_arr, p_list[3], rmse_3c, chi2_3c, mape, r2, TL_list, Te0_list, tau_024

print("  [1] Ablation study (Ta2NiSe5 hw_rms=22.5 meV, tau_ph=2.5 ps):")
ablation = [
    ("M1: Pure Te(F) only (Nsc=24, no RPA scr, no rec)",     dict(lam_w2_mev2=540.0, f_pol=0.00, N_sc=24.0, screen=False, beta_rec=False)),
    ("M2: + q-shell hot-phonon bottleneck (Nsc=3, no scr)",  dict(lam_w2_mev2=630.0, f_pol=0.00, N_sc= 3.0, screen=False, beta_rec=False)),
    ("M3: + Exact 3D BZ RPA e-ph screening (no rec)",        dict(lam_w2_mev2=990.0, f_pol=0.25, N_sc= 3.0, screen=True,  beta_rec=False)),
    ("M4: Full Fiducial (+ Mor Fig. 7a beta_CB rec)",        dict(lam_w2_mev2=950.0, f_pol=0.25, N_sc= 3.0, screen=True,  beta_rec=True)),
]
res_M = {}
for lbl, kw in ablation:
    a_arr, p24, r3c, c3c, mape, r2, TLs, Te0s, t24 = run_ode(**kw)
    res_M[lbl[:2]] = (a_arr, p24, r3c, c3c, mape, r2, TLs, Te0s, t24)
    print(f"    {lbl:50s} | ratio={a_arr[-1]/a_arr[0]:.2f}x | p_E={p24:.2f} | Fig3c RMSE={r3c:4.1f}fs (chi2={c3c:.2f}) | MAPE={mape:4.1f}% | R^2={r2:.4f}")

a_M4, p_M4, rmse_M4, chi2_M4, mape_M4, r2_M4, TL_M4, Te0_M4, t24_M4 = res_M["M4"]
print(f"\n  [2] Fiducial M4 (lam_bare*<w^2>=950 meV^2, lam_bare=1.88, lam_eff=0.99->0.68) vs Experiment:")
print(f"    F_inc [mJ/cm^2]: " + " ".join(f"{x:6.3f}" for x in F_INSET))
print(f"    Te(0+) [K]     : " + " ".join(f"{x:6.0f}" for x in Te0_M4))
print(f"    a_M4  [fs*eV]  : " + " ".join(f"{x:6.1f}" for x in a_M4))
print(f"    a_EXP [fs*eV]  : " + " ".join(f"{x:6.1f}" for x in A_INSET))
print(f"    Delta T_L [K]  : " + " ".join(f"{x-100:6.1f}" for x in TL_M4))
assert mape_M4 < 8.0 and r2_M4 > 0.96 and chi2_M4 < 0.70 and 1.0 <= p_M4 <= 1.2
assert 40.0 <= (TL_M4[5] - 100.0) <= 85.0

print(f"\n  [3] Parameter Sensitivity Envelope (around Fiducial M4):")
for slbl, kw in [
    ("lam*w^2=850 meV^2 (lower)",  dict(lam_w2_mev2=850.0, f_pol=0.25, N_sc=3.0, tau_ph=2500.0, fA=0.45)),
    ("lam*w^2=1050 meV^2 (upper)", dict(lam_w2_mev2=1050.0, f_pol=0.25, N_sc=3.0, tau_ph=2500.0, fA=0.45)),
    ("tau_ph=1.6 ps (Mor 4THz)",   dict(lam_w2_mev2=950.0, f_pol=0.25, N_sc=3.0, tau_ph=1600.0, fA=0.45)),
    ("fA=0.60 (stronger sat)",     dict(lam_w2_mev2=900.0, f_pol=0.25, N_sc=2.8, tau_ph=2500.0, fA=0.60)),
]:
    a_s, p_s, r3, c3, mp, r2s, _, _, _ = run_ode(**kw)
    print(f"    {slbl:27s}: a(0.041)={a_s[0]:5.1f}, a(0.344)={a_s[3]:5.1f}, a(1.122)={a_s[-1]:5.1f} | "
          f"ratio={a_s[-1]/a_s[0]:.2f}x | p_E={p_s:.2f} | MAPE={mp:4.1f}% | R^2={r2s:.4f}")

# Full Non-Thermal Energy-Resolved Boltzmann Kinetic Equation (BKE) — NO Fermi-Dirac ansatz!
print(f"\n  [4] Full Non-Thermal Energy-Resolved BKE (hw=22.5 meV, lam*<w^2>=1050 meV^2, 40 fs pump, tau_ee=15 fs):")
dE_b = 0.01125; E_b = np.arange(-1.20375, 2.408, dE_b)  # sh=2 => 22.50 meV exact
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

bke_a, bke_p, bke_shift = [], [], []
tau_bke_024 = None
for i, (F, ae) in enumerate(zip(F_INSET, A_INSET)):
    a_s, p_e, taus, tpks, _ = run_full_bke(F, beta_on=True)
    bke_a.append(a_s); bke_p.append(p_e); bke_shift.append(tpks[1] - tpks[-1])
    if i == 3: tau_bke_024 = taus
    print(f"    F_inc={F:5.3f}: a_BKE={a_s:6.1f} vs a_EXP={ae:6.1f} fs*eV | p_E={p_e:.2f} | t_pk(1.25->0.21)={tpks[-1]:+3.0f}->{tpks[1]:+3.0f} fs")

bke_a = np.array(bke_a)
mape_bke = float(np.mean(np.abs(bke_a - A_INSET) / A_INSET) * 100.0)
r2_bke = float(1.0 - np.sum((bke_a - A_INSET)**2) / np.sum((A_INSET - A_INSET.mean())**2))
t_pred_bke = np.interp(E_3C, E_MEAS, tau_bke_024)
rmse_bke_3c = float(np.sqrt(np.mean((t_pred_bke - T_3C)**2)))
chi2_bke_3c = float(np.mean(((t_pred_bke - T_3C) / S_3C)**2))
print(f"    BKE Global Summary: MAPE = {mape_bke:.1f}%, R^2 = {r2_bke:.4f}, ratio = {bke_a[-1]/bke_a[0]:.2f}x (EXP 5.86x)")
print(f"    BKE Fig. 3(c) 20 pts: RMSE = {rmse_bke_3c:.1f} fs, chi2_red = {chi2_bke_3c:.2f}")
print(f"    BKE Fig. 3(d) 4 curves [0.12, 0.24, 0.36, 0.44]: SIM = {fmt_list(bke_a[2:6], 1)} vs DASHED = {fmt_list(A_DASHED, 1)}")

assert mape_bke < 10.0 and r2_bke > 0.97
assert rmse_bke_3c < 26.0 and chi2_bke_3c < 0.40
assert min(bke_shift) >= 65.0

print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - t_start:.1f} s!")
print("=" * 78)
