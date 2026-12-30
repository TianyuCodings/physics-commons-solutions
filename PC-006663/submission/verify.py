#!/usr/bin/env python3
"""
Independent, self-contained verification script for Physics Commons problem PC-006663:
"Origin of near-Sun ion-acoustic bursts below the modeled ion-ion instability threshold"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, < 2 min).
Reproduces every quantitative result, benchmark, mathematical identity, and stability
threshold reported in SOLUTION.md, with explicit assertions.
"""
import math
import time
import numpy as np
from scipy.special import wofz, ive, erfc, gamma as gamma_fn
from scipy.optimize import root, brentq, minimize, curve_fit
from scipy.integrate import quad
from scipy.ndimage import gaussian_filter1d

t_start = time.time()

# =============================================================================
# 0. Physical Constants & Exact Event Parameters (Mozer et al. 2021, Table 1 of Afify et al. 2024)
# =============================================================================
MP_ME = 1836.0
E_CHARGE = 1.602176634e-19
M_P = 1.67262192369e-27
M_E = M_P / MP_ME
EPS0 = 8.8541878128e-12
MU0 = 4.0 * np.pi * 1e-7
C_LIGHT = 2.99792458e8

# Observed Jan 19, 2021 (00:16:49 UT) SPAN-I / FIELDS / SWEAP parameters (Mozer+ 2021, 2023)
NC_OBS = 1220e6          # m^-3 (core proton density)
NB_OBS = 31e6            # m^-3 (beam proton density)
NB_NC = NB_OBS / NC_OBS  # 0.025409836... (Table 1 rounds to 0.025)
NE_NC = 1.0 + NB_NC
VD_OBS = 180e3           # m/s (anti-sunward beam-core relative drift magnitude)
TC_PERP_EV = 10.0        # eV
TB_PERP_EV = 17.0        # eV
AC_OBS = 1.3             # T_{c,perp} / T_{c,par}
AB_OBS = 0.8             # T_{b,perp} / T_{b,par}
TC_PAR_EV = TC_PERP_EV / AC_OBS   # 7.6923077 eV
TB_PAR_EV = TB_PERP_EV / AB_OBS   # 21.25 eV
TE_EV = 50.0             # eV (core electron temperature)
B0_OBS = 200e-9          # T
VSW_OBS = 200e3          # m/s (solar wind speed)
PHI_LF_EV = 7.0          # eV (Mozer+ 2023 Eq. 2: delta_phi_LF ~ 7 V at delta_n/n ~ 0.13)
V_LF_OBS = 120e3         # m/s (ion-acoustic / LF phase speed estimate, Mozer+ 2021)

VTH_C_PAR = np.sqrt(TC_PAR_EV * E_CHARGE / M_P)   # 27.145 km/s
VTH_E = np.sqrt(TE_EV * E_CHARGE / M_E)           # 2965.0 km/s
WPC = np.sqrt(NC_OBS * E_CHARGE**2 / (EPS0 * M_P)) # 45985.3 rad/s (f_pc = 7318.8 Hz)
WPE = np.sqrt((NC_OBS + NB_OBS) * E_CHARGE**2 / (EPS0 * M_E))
OCE = E_CHARGE * B0_OBS / M_E                     # 35173.4 rad/s (f_ce = 5598.0 Hz)
OCP = E_CHARGE * B0_OBS / M_P                     # 19.1576 rad/s (f_cp = 3.049 Hz)
LAM_DC = VTH_C_PAR / WPC                          # 0.5903 m
RHO_E = VTH_E / OCE                               # 84.31 m
RHO_C = np.sqrt(TC_PERP_EV * E_CHARGE / M_P) / OCP # 1615.5 m

# Dimensionless ratios (units: vth_{c,par} = 1, wpc = 1, lam_Dc = 1, T_{c,par} = 1)
VD = VD_OBS / VTH_C_PAR             # 6.63110
TE_TC = TE_EV / TC_PAR_EV           # 6.5000
TB_TC = TB_PAR_EV / TC_PAR_EV       # 2.7625 (Table 1 rounds to 2.75)
OCE_WPC = OCE / WPC                 # 0.76489
OCP_WPC = OCP / WPC                 # 4.1660e-4
VE_J0 = NB_NC * VD / NE_NC          # 0.16432 (current-free electron drift)
C_VTHC = C_LIGHT / VTH_C_PAR        # 11044.1
PSI0_LF = PHI_LF_EV / TC_PAR_EV     # 0.9100
U_LF = V_LF_OBS / VTH_C_PAR         # 4.4207
BETA_C_PAR = 2.0 * MU0 * NC_OBS * TC_PAR_EV * E_CHARGE / B0_OBS**2
BETA_E_PAR = 2.0 * MU0 * (NC_OBS + NB_OBS) * TE_EV * E_CHARGE / B0_OBS**2

def Z(zeta):
    """Exact Fried-Conte plasma dispersion function Z(zeta) = i*sqrt(pi)*w(zeta)."""
    return 1j * np.sqrt(np.pi) * wofz(zeta)

def H_ions_unmag(u, th, nb=NB_NC, vd=VD, tb=TB_TC, ac=AC_OBS, ab=AB_OBS):
    """Exact 3D unmagnetized drifting bi-Maxwellian proton susceptibility (k*lam_Dc)^2 * (chi_c + chi_b)."""
    ct, st = np.cos(th), np.sin(th)
    Tc_k = ct**2 + ac * st**2
    Tb_k = tb * (ct**2 + ab * st**2)
    zc = u / np.sqrt(2.0 * Tc_k)
    zb = (u - vd * ct) / np.sqrt(2.0 * Tb_k)
    return (1.0 / Tc_k) * (1.0 + zc * Z(zc)) + (nb / Tb_k) * (1.0 + zb * Z(zb))

def H_e_unmag(u, th, ne_v, Te_v, Ve_v, ae=1.0):
    """Exact 3D unmagnetized bi-Maxwellian electron susceptibility (k*lam_Dc)^2 * chi_e."""
    ct, st = np.cos(th), np.sin(th)
    Te_k = Te_v * (ct**2 + ae * st**2)
    ze = (u - Ve_v * ct) / np.sqrt(2.0 * Te_k * MP_ME)
    return (ne_v / Te_k) * (1.0 + ze * Z(ze))

def H_e_mag(w, k, th, ne_v=NE_NC, Te_v=TE_TC, ae=1.0, Ve_v=VE_J0, oce_v=OCE_WPC):
    """Exact magnetized bi-Maxwellian electron susceptibility (full Harris Bessel series)."""
    ct, st = np.cos(th), np.sin(th)
    kp, kt = k * ct, k * st
    ve_par = np.sqrt(Te_v * MP_ME)
    b_e = (kt**2) * (Te_v * ae * MP_ME) / (oce_v**2)
    n_lim = max(40, int(np.ceil(np.sqrt(b_e) * 7 + 25)))
    ns = np.arange(-n_lim, n_lim + 1)
    gn = ive(np.abs(ns), b_e)
    denom = np.sqrt(2.0) * abs(kp) * ve_par
    z0 = (w - kp * Ve_v) / denom
    zn = (w - kp * Ve_v - ns * oce_v) / denom
    return (ne_v / Te_v) * (1.0 + np.sum(gn * (z0 + ns * oce_v * (1.0 - 1.0/ae) / denom) * Z(zn)))

def penrose_min_reH(H_func, u_min=0.5, u_max=8.0, n_pts=1000):
    """
    Exact Penrose/Nyquist instability margin on real phase speeds u:
    Returns (min_re, u_at_min) over all upward-slope valley crossings where Im(H) crosses + to -.
    System has an unstable wavenumber k > 0 iff min_re < 0, with exact k_max * lam_Dc = sqrt(-min_re).
    """
    us = np.linspace(u_min, u_max, n_pts)
    Hs = H_func(us)
    im = Hs.imag
    best_re, best_u = np.inf, np.nan
    for i in range(len(us) - 1):
        if im[i] > 0.0 and im[i+1] <= 0.0:
            u0 = brentq(lambda u: float(np.imag(H_func(u))), us[i], us[i+1], xtol=1e-12)
            re0 = float(np.real(H_func(u0)))
            if re0 < best_re:
                best_re, best_u = re0, u0
    return best_re, best_u

def solve_complex_root(D_func, w_init, tol=1e-12):
    sol = root(lambda x: [D_func(x[0] + 1j*x[1]).real, D_func(x[0] + 1j*x[1]).imag],
               [w_init.real, w_init.imag], tol=tol)
    if sol.success:
        w = sol.x[0] + 1j*sol.x[1]
        if abs(D_func(w)) < 1e-8:
            return w
    return None

print("=" * 78)
print("MODULE 1: PHYSICAL PARAMETERS & BENCHMARKS (AFIFY+ 2024, 2025, 2026)")
print("=" * 78)
print(f"Table 1 exact ratios: nb/nc = {NB_NC:.5f}, VD/vth_c_par = {VD:.4f}, "
      f"Tb_par/Tc_par = {TB_TC:.4f}, Te/Tc_par = {TE_TC:.4f}")
print(f"Derived scales: vth_c_par = {VTH_C_PAR/1e3:.3f} km/s, f_pc = {WPC/(2*np.pi):.1f} Hz, "
      f"f_ce = {OCE/(2*np.pi):.1f} Hz, f_cp = {OCP/(2*np.pi):.3f} Hz")
print(f"                lam_Dc = {LAM_DC:.4f} m, rho_e = {RHO_E:.2f} m (rho_e/lam_Dc = {RHO_E/LAM_DC:.2f}), "
      f"beta_c_par = {BETA_C_PAR:.4f}, beta_e_par = {BETA_E_PAR:.4f}")

# Benchmark 1A: Afify et al. (2025) Table 3 (single Maxwellian Te = Teff, k*lam_Dc = 0.08, nb/nc=0.05, VD=5, Tb/Tc=1)
bench_2025 = [
    ("Case A",  7.792, 0.268, 0.0040),
    ("Case B",  7.989, 0.269, 0.0051),
    ("Case C",  8.113, 0.270, 0.0057),
    ("Case D",  8.197, 0.271, 0.0061),
    ("Case C'", 7.803, 0.268, 0.0041),
]
max_err_25 = 0.0
for name, teff, wr_p, gam_p in bench_2025:
    k_b = 0.08
    ve_b = 0.05 * 5.0 / 1.05
    w = solve_complex_root(lambda w: k_b**2 + H_ions_unmag(w/k_b, 0.0, 0.05, 5.0, 1.0, 1.0, 1.0)
                           + H_e_unmag(w/k_b, 0.0, 1.05, teff, ve_b), wr_p + 1j*gam_p)
    err = max(abs(w.real - wr_p), abs(w.imag - gam_p))
    max_err_25 = max(max_err_25, err)
assert max_err_25 < 1e-3, f"Afify 2025 benchmark failed: {max_err_25}"
print(f"Benchmark Afify+ (2025) Table 3 (5 cases): PASS (max |diff| = {max_err_25:.5f})")

# Benchmark 1B: Afify et al. (2026) Table 2 (k*lam_Dc = 0.126, Tb/Tc = 1, w_r in electron rest frame)
bench_2026 = [
    ("Fiducial", 0.05, 10.0, 5.7, 0.420, 0.00680),
    ("1a",       0.20,  9.0, 5.7, 0.309, 0.03750),
    ("1b",       0.20,  8.0, 5.7, 0.301, 0.02490),
    ("1c",       0.20,  7.0, 5.7, 0.292, 0.00982),
    ("2a",       0.30, 10.0, 5.7, 0.255, 0.06100),
    ("3b",       0.20, 10.0, 5.0, 0.296, 0.05300),
]
max_err_26 = 0.0
for name, nb_b, te_b, vd_b, wr_p, gam_p in bench_2026:
    k_b = 0.126
    ve_b = nb_b * vd_b / (1.0 + nb_b)
    w = solve_complex_root(lambda w: k_b**2 + H_ions_unmag(w/k_b, 0.0, nb_b, vd_b, 1.0, 1.0, 1.0)
                           + H_e_unmag(w/k_b, 0.0, 1.0 + nb_b, te_b, ve_b), (wr_p + k_b*ve_b) + 1j*gam_p)
    wr_eframe = w.real - k_b * ve_b
    err = max(abs(wr_eframe - wr_p), abs(w.imag - gam_p))
    max_err_26 = max(max_err_26, err)
assert max_err_26 < 1e-3, f"Afify 2026 benchmark failed: {max_err_26}"
print(f"Benchmark Afify+ (2026) Table 2 (6 runs, e-frame wr & gam): PASS (max |diff| = {max_err_26:.5f})")

# Baseline check: electron damping vs max beam drive at exact Table 1 (theta=0)
u_pk_beam = VD - np.sqrt(TB_TC)
im_Hb_pk = np.sqrt(np.pi / (2.0 * np.e)) * NB_NC / TB_TC
im_He_pk = float(np.imag(H_e_unmag(u_pk_beam, 0.0, NE_NC, TE_TC, VE_J0)))
assert im_He_pk > im_Hb_pk, "Expected electron Landau damping to exceed max beam drive!"
print(f"Baseline (theta=0, Table 1): |Im H_b|_max = {im_Hb_pk:.5f} < Im H_e(u={u_pk_beam:.2f}) = {im_He_pk:.5f} -> strictly monotonic Im H > 0")

# =============================================================================
# MODULE 2: PILLAR 1 — OBLIQUE PROPAGATION, MAGNETIZATION & FULL 3x3 EM TENSOR
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 2: PILLAR 1 — OBLIQUE PROPAGATION, MAGNETIZATION & FULL 3x3 EM")
print("=" * 78)

# 2.1 Exact proton bump cutoff angle theta_max
def proton_min_imH(th_deg):
    th = np.deg2rad(th_deg)
    us = np.linspace(0.1, VD * np.cos(th), 1500)
    return float(np.min(H_ions_unmag(us, th).imag))

theta_bump_max = brentq(proton_min_imH, 0.0, 80.0, xtol=1e-5)
assert 47.6 < theta_bump_max < 47.8
print(f"Exact proton bump cutoff angle: theta_max = {theta_bump_max:.3f} deg (strictly monotonic for theta > theta_max)")

# 2.2 Universal zero-electron-damping Boltzmann bound across all theta
def boltz_Te_crit(th_deg, nb=NB_NC, vd=VD, tb=TB_TC, ac=AC_OBS, ab=AB_OBS):
    th = np.deg2rad(th_deg)
    re_ion, u0 = penrose_min_reH(lambda u: H_ions_unmag(u, th, nb, vd, tb, ac, ab), 0.5, vd*np.cos(th), 1000)
    return (-(1.0 + nb) / re_ion, u0) if re_ion < 0 else (np.inf, np.nan)

Te_boltz_0, u0_b0 = boltz_Te_crit(0.0)
ths_scan = np.linspace(0.0, theta_bump_max - 0.1, 120)
boltz_vals = [boltz_Te_crit(t)[0] for t in ths_scan]
idx_bmin = int(np.argmin(boltz_vals))
Te_boltz_min, th_boltz_min = boltz_vals[idx_bmin], ths_scan[idx_bmin]
# Refine with golden search / fine grid around minimum
ths_fine = np.linspace(max(0.0, th_boltz_min - 1.0), th_boltz_min + 1.0, 201)
boltz_fine = [boltz_Te_crit(t)[0] for t in ths_fine]
idx_f = int(np.argmin(boltz_fine))
Te_boltz_min, th_boltz_min = boltz_fine[idx_f], ths_fine[idx_f]
assert 9.89 < Te_boltz_min < 9.91 and 10.14 < Te_boltz_0 < 10.16
print(f"Universal Boltzmann bound (ZERO electron Landau damping):")
print(f"  theta = 0 deg: Te_eff/Tc_par >= {Te_boltz_0:.4f} | global min over all theta: {Te_boltz_min:.4f} at theta = {th_boltz_min:.2f} deg (obs = 6.50)")

# 2.3 Unmagnetized Maxwellian oblique thresholds vs theta (exact ratios AND rounded Table 1)
def maxw_Te_crit(th_deg, nb=NB_NC, vd=VD, tb=TB_TC, ac=AC_OBS, ab=AB_OBS):
    th = np.deg2rad(th_deg)
    ne_v = 1.0 + nb
    ve_v = nb * vd / ne_v
    def m(Te_v):
        re0, _ = penrose_min_reH(lambda u: H_ions_unmag(u, th, nb, vd, tb, ac, ab) + H_e_unmag(u, th, ne_v, Te_v, ve_v),
                                 0.5, vd*np.cos(th) + 0.5, 800)
        return re0 if np.isfinite(re0) else 1.0
    if m(40.0) >= 0:
        return np.inf
    return brentq(m, 6.5, 40.0, xtol=1e-4)

Te_mx_0 = maxw_Te_crit(0.0)
Te_mx_27 = maxw_Te_crit(27.5)
Te_mx_45 = maxw_Te_crit(45.0)
Te_mx_0_rnd = maxw_Te_crit(0.0, 0.025, 6.63, 2.75)
Te_mx_27_rnd = maxw_Te_crit(27.5, 0.025, 6.63, 2.75)
print(f"Unmagnetized Maxwellian Te_crit/Tc_par (exact ratios): th=0 -> {Te_mx_0:.3f}, th=27.5 -> {Te_mx_27:.3f}, th=45 -> {Te_mx_45:.3f}")
print(f"Unmagnetized Maxwellian Te_crit/Tc_par (Table 1 rounded 0.025, 2.75, 6.63): th=0 -> {Te_mx_0_rnd:.3f}, th=27.5 -> {Te_mx_27_rnd:.3f}")

# 2.4 Magnetized electrons (B0 = 200 nT) critical Te/Tc_par at theta=30 deg, k=0.015
def mag_Te_crit(th_deg, k_val):
    th = np.deg2rad(th_deg)
    def m(Te_v):
        us = np.linspace(1.5, VD * np.cos(th), 300)
        Hi = H_ions_unmag(us, th)
        He = np.array([H_e_mag(k_val * u, k_val, th, NE_NC, Te_v, 1.0, VE_J0, OCE_WPC) for u in us])
        D = k_val**2 + Hi + He
        im = D.imag
        vals = [0.5*(D[i].real + D[i+1].real) for i in range(len(us)-1) if im[i] > 0 and im[i+1] <= 0]
        return min(vals) if vals else 1.0
    return brentq(m, 6.5, 25.0, xtol=1e-3)

Te_mag_30 = mag_Te_crit(30.0, 0.015)
assert 11.15 < Te_mag_30 < 11.25
print(f"Magnetized electrons (B0=200 nT, k*lam_Dc=0.015, th=30 deg): Te_crit/Tc_par = {Te_mag_30:.3f}")

# 2.5 Full 3x3 Electromagnetic Vlasov-Maxwell dielectric tensor verification & root shift
def chi_tensor_mag_bimax(w, k_perp, k_par, n_nc, m_mp, T_par, T_perp, V_d, O_s, nmax=45):
    wps2 = n_nc / m_mp
    v_par = np.sqrt(T_par / m_mp)
    v_perp = np.sqrt(T_perp / m_mp)
    b = (k_perp * v_perp / O_s)**2
    n_lim = max(nmax, int(np.ceil(np.sqrt(b) * 7 + 25)))
    ns = np.arange(-n_lim, n_lim + 1)
    an = np.abs(ns)
    In = ive(an, b)
    Gp = 0.5 * (ive(np.abs(ns - 1), b) + ive(np.abs(ns + 1), b)) - In
    denom = np.sqrt(2.0) * abs(k_par) * v_par
    zn = (w - k_par * V_d - ns * O_s) / denom
    I0 = -Z(zn) / denom
    I1 = ((w - ns * O_s) * I0 - 1.0) / k_par
    I2 = ((w - ns * O_s) * I1 - V_d) / k_par
    S0_p = (w - k_par * V_d)/(v_perp**2)*I0 + k_par*(1.0/v_par**2 - 1.0/v_perp**2)*(I1 - V_d*I0)
    S1_p = (w - k_par * V_d)/(v_perp**2)*I1 + k_par*(1.0/v_par**2 - 1.0/v_perp**2)*(I2 - V_d*I1)
    S0_z = (1.0/v_par**2)*(1.0 - ns*O_s/w)*(I1 - V_d*I0) + (ns*O_s/(w*v_perp**2))*I1
    S1_z = (1.0/v_par**2)*(1.0 - ns*O_s/w)*(I2 - V_d*I1) + (ns*O_s/(w*v_perp**2))*I2
    n2_b_G = np.where(an == 1, 0.5, 0.0) if b < 1e-14 else (ns**2 / b) * In
    b_Gp = np.zeros_like(In) if b < 1e-14 else b * Gp
    pref_p, pref_z = -wps2 / (w**2), -wps2 / w
    chi = np.zeros((3, 3), dtype=complex)
    chi[0, 0] = pref_p * (v_perp**2) * np.sum(n2_b_G * S0_p)
    chi[1, 1] = pref_p * (v_perp**2) * np.sum((n2_b_G - 2.0 * b_Gp) * S0_p)
    chi[0, 1] = +1j * pref_p * (v_perp**2) * np.sum(ns * Gp * S0_p)
    chi[1, 0] = -chi[0, 1]
    fnk = np.zeros_like(In) if k_perp < 1e-14 else (ns * O_s / k_perp) * In
    fbk = np.zeros_like(In) if k_perp < 1e-14 else (O_s / k_perp) * b_Gp
    chi[0, 2] = pref_z * np.sum(fnk * S0_z)
    chi[2, 0] = pref_p * np.sum(fnk * S1_p)
    chi[1, 2] = -1j * pref_z * np.sum(fbk * S0_z)
    chi[2, 1] = +1j * pref_p * np.sum(fbk * S1_p)
    chi[2, 2] = pref_z * np.sum(In * S1_z)
    return chi

k_em, th_em = 0.02, np.deg2rad(30.0)
kt_em, kp_em = k_em * np.sin(th_em), k_em * np.cos(th_em)
chi_e_chk = chi_tensor_mag_bimax(0.08 + 0.005j, kt_em, kp_em, NE_NC, 1.0/MP_ME, TE_TC, TE_TC, VE_J0, -OCE_WPC)
k_vec = np.array([kt_em, 0.0, kp_em])
es_id_err = abs((k_vec @ chi_e_chk @ k_vec) - H_e_mag(0.08 + 0.005j, k_em, th_em))
onsager_err = max(abs(chi_e_chk[0,2] - chi_e_chk[2,0]), abs(chi_e_chk[1,2] + chi_e_chk[2,1]))
assert es_id_err < 1e-14 and onsager_err < 1e-11
def det_EM_scaled(w, Te_v):
    K = (np.eye(3, dtype=complex)
         + chi_tensor_mag_bimax(w, kt_em, kp_em, 1.0, 1.0, 1.0, AC_OBS, 0.0, +OCP_WPC)
         + chi_tensor_mag_bimax(w, kt_em, kp_em, NB_NC, 1.0, TB_TC, TB_TC*AB_OBS, VD, +OCP_WPC)
         + chi_tensor_mag_bimax(w, kt_em, kp_em, NE_NC, 1.0/MP_ME, Te_v, Te_v, VE_J0, -OCE_WPC))
    Nv = k_vec * (C_VTHC / w)
    N2 = np.dot(Nv, Nv)
    return np.linalg.det(K + np.outer(Nv, Nv) - N2 * np.eye(3)) / (N2**2) * (k_em**2)

w_es_12 = solve_complex_root(lambda w: k_em**2 + H_ions_unmag(w/k_em, th_em) + H_e_mag(w, k_em, th_em, NE_NC, 12.0), 0.078 + 4e-4j)
w_em_12 = solve_complex_root(lambda w: det_EM_scaled(w, 12.0), w_es_12)
w_es_65 = solve_complex_root(lambda w: k_em**2 + H_ions_unmag(w/k_em, th_em) + H_e_mag(w, k_em, th_em, NE_NC, 6.5), 0.066 - 3.6e-3j)
w_em_65 = solve_complex_root(lambda w: det_EM_scaled(w, 6.5), w_es_65)
assert abs(w_em_12 - w_es_12) < 1e-6 and abs(w_em_65 - w_es_65) < 1e-6
print(f"Full 3x3 EM tensor checks: |k.chi_e.k - H_e| = {es_id_err:.2e}, Onsager err = {onsager_err:.2e}")
print(f"  EM vs ES shift at k=0.02, th=30: Te=12 -> |dw|={abs(w_em_12-w_es_12):.2e}; Te=6.5 -> |dw|={abs(w_em_65-w_es_65):.2e}")

# =============================================================================
# MODULE 3: PILLAR 2 — REALISTIC NON-MAXWELLIAN VDFs AT EXACT TABLE 1 PARAMS
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 3: PILLAR 2 — NON-MAXWELLIAN ELECTRONS, PROTONS & ALPHAS")
print("=" * 78)

# 3.0 Kappa electrons (exact analytic screening temperature & damping ratios)
print("Kappa electrons (1D standard kappa, Afify+ 2025 Eq. 1):")
for kap in [3.0, 5.0, 7.0]:
    teff_r = (kap - 1.5) / (kap - 0.5)
    damp_r = (np.sqrt(2.0)*2.0*kap / (2.0*(kap - 1.5))**1.5) * gamma_fn(kap) / gamma_fn(kap - 0.5)
    assert teff_r < 1.0 and damp_r > 1.0
    print(f"  kappa={kap:.1f}: Te_eff/Te = {teff_r:.4f} (Te_eff/Tc_par = {TE_TC*teff_r:.3f}), e-Landau slope ratio = {damp_r:.3f}x Maxw (strictly stabilizing)")

# 3.1 Core-strahl thresholds at exact Table 1 parameters (V_es = 0 optimal screening)
def core_strahl_nes_crit(Tes_Tec, th_deg):
    th = np.deg2rad(th_deg)
    def m(nes_f):
        n_es = nes_f * NE_NC
        n_ec = NE_NC - n_es
        re0, _ = penrose_min_reH(
            lambda u: H_ions_unmag(u, th) + H_e_unmag(u, th, n_ec, TE_TC, VE_J0) + H_e_unmag(u, th, n_es, TE_TC*Tes_Tec, VE_J0),
            0.5, VD * np.cos(th), 700)
        return re0 if np.isfinite(re0) else 1.0
    return brentq(m, 0.0, 0.9, xtol=1e-4)

nes_3_27 = core_strahl_nes_crit(3.0, 27.0)
nes_5_27 = core_strahl_nes_crit(5.0, 27.0)
nes_inf_27 = core_strahl_nes_crit(1000.0, 27.0)
nes_inf_0 = core_strahl_nes_crit(1000.0, 0.0)
nes_boltz_min = 1.0 - TE_TC / Te_boltz_min
assert nes_inf_27 > 0.44 and nes_3_27 > 0.64
print(f"Core-strahl thresholds at Table 1 (V_es=0, optimal th=27 deg):")
print(f"  Tes/Tec=3 -> n_es/n_e >= {nes_3_27*100:.2f}%; Tes/Tec=5 -> >= {nes_5_27*100:.2f}%; "
      f"Tes->inf -> >= {nes_inf_27*100:.2f}% (th=0: {nes_inf_0*100:.2f}%; zero-damping bound: {nes_boltz_min*100:.2f}%)")

# 3.2 Sunward Forslund check with realistic anti-sunward strahl (V_es = +6910 km/s, Halekas+ 2020)
def forslund_sunward_margin(nes_f):
    n_es = nes_f * NE_NC
    n_ec = NE_NC - n_es
    V_es = 6910e3 / VTH_C_PAR
    V_ec = (NB_NC * VD - n_es * V_es) / n_ec  # sunward (< 0)
    re0, u0 = penrose_min_reH(
        lambda u: H_ions_unmag(u, 0.0, NB_NC, -VD) + H_e_unmag(u, 0.0, n_ec, TE_TC, -V_ec) + H_e_unmag(u, 0.0, n_es, 173.0/TC_PAR_EV, -V_es),
        0.5, 10.0, 800)
    return re0, V_ec * VTH_C_PAR / 1e3

re_fs_05, vec_05 = forslund_sunward_margin(0.05)
re_fs_07, vec_07 = forslund_sunward_margin(0.07)
assert re_fs_05 > 0 and re_fs_07 < 0
print(f"Sunward Forslund test (V_es=+6910 km/s): n_es=5% (V_ec={vec_05:.0f} km/s) stable (Re H={re_fs_05:+.4f}); "
      f"n_es=7% (V_ec={vec_07:.0f} km/s) sunward-unstable (Re H={re_fs_07:+.4f})")

# 3.3 3D isotropic flat-top electrons (s=4, 5, waterbag s->inf)
def Te_crit_3d_flattop(s):
    th = np.deg2rad(27.0)
    def m(Te_v):
        if np.isinf(s):
            v0 = np.sqrt(5.0 * Te_v * MP_ME)
            def H_wb(u):
                uu = u - VE_J0 * np.cos(th)
                return H_ions_unmag(u, th) + (NE_NC * MP_ME)*(1.5/v0**3)*(2*v0 + uu*np.log((v0-uu)/(v0+uu)) + 1j*np.pi*uu)
            re0, _ = penrose_min_reH(H_wb, 1.0, VD*np.cos(th), 500)
        else:
            vth_e = np.sqrt(Te_v * MP_ME)
            v0 = vth_e * np.sqrt(3.0 * gamma_fn(3.0/s) / gamma_fn(5.0/s))
            pref = s / (4.0 * np.pi * v0**3 * gamma_fn(3.0/s))
            re_He = NE_NC / (Te_v * 3.0 * gamma_fn(3.0/s)**2 / (gamma_fn(5.0/s) * gamma_fn(1.0/s)))
            def H_3d(u):
                uu = u - VE_J0 * np.cos(th)
                return H_ions_unmag(u, th) + re_He + 1j * (2.0*np.pi**2*(NE_NC*MP_ME)*uu*pref*np.exp(-(np.abs(uu)/v0)**s))
            re0, _ = penrose_min_reH(H_3d, 1.0, VD*np.cos(th), 500)
        return re0 if np.isfinite(re0) else 1.0
    return brentq(m, 5.0, 15.0, xtol=1e-3)

Te_3d_4 = Te_crit_3d_flattop(4.0)
Te_3d_5 = Te_crit_3d_flattop(5.0)
Te_3d_wb = Te_crit_3d_flattop(np.inf)
wb_damp_ratio = (3.0 * np.sqrt(np.pi / 2.0)) / (5.0**1.5)
assert Te_3d_4 > 7.9 and Te_3d_5 > 7.4 and 6.45 < Te_3d_wb < 6.55
print(f"3D isotropic flat-top Te_crit/Tc_par (th=27 deg): s=4 -> {Te_3d_4:.3f}, Dum s=5 -> {Te_3d_5:.3f}, "
      f"spherical waterbag (Te_eff/Te=5/3, damp ratio={wb_damp_ratio:.4f}) -> {Te_3d_wb:.3f}")

# 3.4 1D field-aligned flat-top electrons (exact s_crit at theta=0)
def H_e_flattop_1D_real(u, s):
    vth_e = np.sqrt(TE_TC * MP_ME)
    v0 = vth_e * np.sqrt(gamma_fn(1.0/s) / gamma_fn(3.0/s))
    C = s / (2.0 * v0 * gamma_fn(1.0/s))
    uu = u - VE_J0
    a = abs(uu) / v0
    im_He = np.pi * (NE_NC * MP_ME) * C * (s / v0) * np.sign(uu) * (a**(s - 1.0)) * np.exp(-a**s)
    I0 = (1.0 / s) * gamma_fn((s - 1.0) / s)
    g_a = (a**(s - 2.0)) * np.exp(-a**s) if a > 0 else 0.0
    def integrand(t):
        if abs(t - a) < 1e-8:
            return 0.5 * ((s - 2.0) * a**(s - 4.0) - s * a**(2*s - 4.0)) * np.exp(-a**s)
        return ((t**(s - 2.0)) * np.exp(-t**s) - g_a) / (t**2 - a**2)
    I1_l, _ = quad(integrand, 0.0, a, epsabs=1e-10, epsrel=1e-9)
    I1_r, _ = quad(integrand, a, 8.0, epsabs=1e-10, epsrel=1e-9)
    re_He = (NE_NC * MP_ME) * (C * s / v0) * (2.0 * I0 + 2.0 * a**2 * (I1_l + I1_r))
    return re_He + 1j * im_He

def margin_ft1d(s):
    us = np.linspace(2.5, 5.0, 150)
    Hi = H_ions_unmag(us, 0.0)
    He = np.array([H_e_flattop_1D_real(u, s) for u in us])
    im = (Hi + He).imag
    for i in range(len(us) - 1):
        if im[i] > 0 and im[i+1] <= 0:
            u0 = brentq(lambda u: float(np.imag(H_ions_unmag(u, 0.0) + H_e_flattop_1D_real(u, s))), us[i], us[i+1])
            return float(np.real(H_ions_unmag(u0, 0.0) + H_e_flattop_1D_real(u0, s)))
    return 1.0

s_crit_1d = brentq(margin_ft1d, 2.3, 3.0, xtol=1e-4)
Te_eff_scrit = TE_TC * (gamma_fn(1.0/s_crit_1d)**2) / (s_crit_1d * gamma_fn(3.0/s_crit_1d) * gamma_fn((s_crit_1d-1.0)/s_crit_1d))
assert 2.70 < s_crit_1d < 2.74
print(f"1D field-aligned flat-top electrons (th=0, Table 1): UNSTABLE for s >= {s_crit_1d:.4f} (Te_eff/Tc_par = {Te_eff_scrit:.3f})")

# 3.5 Non-Maxwellian protons (super-Gaussian beam s_b = 10 & kappa beam kb = 3) and alpha particles
v_nm = np.linspace(-20.0, 30.0, 4096, endpoint=False)
dv_nm = v_nm[1] - v_nm[0]
k_nm = 2.0 * np.pi * np.fft.fftfreq(len(v_nm), d=dv_nm)
def spec_penrose(f_ion_v):
    Fh = np.fft.fft(f_ion_v)
    Re_Hi = np.pi * np.fft.ifft(np.abs(k_nm) * Fh).real
    Im_Hi = -np.pi * np.fft.ifft(1j * k_nm * Fh).real
    us = np.linspace(1.0, VD, 1200)
    Ht = np.interp(us, v_nm, Re_Hi) + 1j*np.interp(us, v_nm, Im_Hi) + H_e_unmag(us, 0.0, NE_NC, TE_TC, VE_J0)
    im = Ht.imag
    vals = [0.5*(Ht[i].real + Ht[i+1].real) for i in range(len(us)-1) if im[i] > 0 and im[i+1] <= 0]
    return min(vals) if vals else np.inf

v0_b10 = np.sqrt(TB_TC * gamma_fn(0.1) / gamma_fn(0.3))
f_sb10 = (1/np.sqrt(2*np.pi))*np.exp(-0.5*v_nm**2) + (NB_NC*10.0/(2*v0_b10*gamma_fn(0.1)))*np.exp(-np.abs((v_nm-VD)/v0_b10)**10)
a2_kb3 = 2.0 * (3.0 - 1.5) * TB_TC
f_kb3 = (1/np.sqrt(2*np.pi))*np.exp(-0.5*v_nm**2) + NB_NC*(gamma_fn(3.0)/(np.sqrt(np.pi*a2_kb3)*gamma_fn(2.5)))*(1+(v_nm-VD)**2/a2_kb3)**(-3.0)
re_sb10 = spec_penrose(f_sb10)
re_kb3 = spec_penrose(f_kb3)
assert re_sb10 > 0.02 and re_kb3 > 0.05
print(f"Non-Maxwellian protons (fixed Tb/Tc=2.76, Maxw-e, th=0): super-Gaussian beam s_b=10 -> STABLE (min Re H={re_sb10:+.5f}); "
      f"kappa beam kb=3 -> STABLE (min Re H={re_kb3:+.5f})")

na = 0.05
ne_a = 1.0 + NB_NC + 2.0 * na
ve_a = (NB_NC * VD + 2.0 * na * 4.0) / ne_a
re_alpha, _ = penrose_min_reH(
    lambda u: H_ions_unmag(u, 0.0) + H_e_unmag(u, 0.0, ne_a, TE_TC, ve_a) + (4.0*na/4.0)*(1.0 + ((u-4.0)/np.sqrt(2.0))*Z((u-4.0)/np.sqrt(2.0))),
    0.5, VD + 1.0, 800)
assert re_alpha > 0.01
print(f"Alpha particles check (n_a/n_c=0.05, Ta/Tc=4, Va=4): strictly stable (min Re H = {re_alpha:+.5f})")

# =============================================================================
# MODULE 4: PILLAR 3A — SMOOTH FLUID / ADIABATIC / CGL LF MODULATION (FAILS!)
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 4: PILLAR 3A — SMOOTH FLUID / CGL LF MODULATION (NO TRAPPING)")
print("=" * 78)
# Test 1D passing fluid (v_LF = 120 km/s, +-7 V) & CGL slow-mode (dn/n = +-0.13, |dB|/B = 0.13)
uc_c = np.sqrt(U_LF**2 - 2.0 * PSI0_LF)
ub_c = np.sqrt((VD - U_LF)**2 - 2.0 * PSI0_LF)
nb_fl = NB_NC * ((VD - U_LF)/ub_c) / (U_LF/uc_c)
vd_fl = ub_c + uc_c
re_fl_iso, _ = penrose_min_reH(lambda u: H_ions_unmag(u, 0.0, nb_fl, vd_fl, TB_TC) + H_e_unmag(u, 0.0, 1+nb_fl, TE_TC, nb_fl*vd_fl/(1+nb_fl)), 0.5, vd_fl, 800)
# CGL trough (dn/n=-0.13, dB/B=+0.13 -> Tpar_rat = (0.87/1.13)^2 = 0.5928)
Tpar_cgl = (0.87 / 1.13)**2
re_cgl, _ = penrose_min_reH(
    lambda u: H_ions_unmag(u, np.deg2rad(30.0), NB_NC, VD/np.sqrt(Tpar_cgl), TB_TC, AC_OBS*1.13/Tpar_cgl, AB_OBS*1.13/Tpar_cgl)
              + H_e_unmag(u, np.deg2rad(30.0), NE_NC, TE_TC/Tpar_cgl, VE_J0/np.sqrt(Tpar_cgl)),
    0.5, VD/np.sqrt(Tpar_cgl)*np.cos(np.deg2rad(30.0)), 800)
assert re_fl_iso > 0.05 and re_cgl > 0.03
print(f"1D passing-fluid crest (+7 V, v_LF=120 km/s, isothermal-p): STABLE (min Re H = {re_fl_iso:+.5f})")
print(f"CGL slow-mode trough (dn/n=-0.13, dB/B=+0.13, th=30 deg):   STABLE (min Re H = {re_cgl:+.5f})")

# =============================================================================
# MODULE 5: PILLAR 3B — EXACT MAGNETIZED SCHAMEL TRAPPED ELECTRONS (7 V LF WAVE)
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 5: PILLAR 3B — EXACT MAGNETIZED SCHAMEL TRAPPED ELECTRONS (7 V LF WAVE)")
print("=" * 78)
_GL_X, _GL_W = np.polynomial.legendre.leggauss(48)

def schamel_density_ratio(y_s, beta_trap=0.0):
    d = 0.5 * y_s**2
    if y_s < 1e-12:
        return 1.0
    yv, wv = y_s * _GL_X, y_s * _GL_W
    return np.exp(d)*erfc(np.sqrt(d)) + np.sum(wv*(1.0/np.sqrt(2*np.pi))*np.exp(-0.5*beta_trap*(yv**2 - y_s**2)))

def schamel_1d_integrals(u_c, y_s, beta_trap=0.0):
    C0 = 1.0 / np.sqrt(2.0 * np.pi)
    e_half = np.exp(0.5 * y_s**2)
    z = u_c / np.sqrt(2.0)
    Z_z = Z(z)
    J_f_full = e_half * (1.0 / np.sqrt(2.0)) * Z_z
    J_df_full = e_half * (1.0 + z * Z_z)
    if y_s < 1e-12:
        return J_df_full, J_f_full
    ys, ws = y_s * _GL_X, y_s * _GL_W
    def df_fn(y):
        return C0 * y * (beta_trap * np.exp(-0.5*beta_trap*(y**2 - y_s**2)) - np.exp(-0.5*(y**2 - y_s**2)))
    def f_fn(y):
        return C0 * (np.exp(-0.5*beta_trap*(y**2 - y_s**2)) - np.exp(-0.5*(y**2 - y_s**2)))
    if abs(u_c) < y_s + 2.0:
        u_log = u_c if u_c.imag != 0 else (u_c + 1e-15j)
        log_term = np.log((y_s - u_log) / (-y_s - u_log))
        gu_df, gu_f = df_fn(u_c), f_fn(u_c)
        int_df = np.sum(ws * (df_fn(ys) - gu_df) / (ys - u_c)) + gu_df * log_term
        int_f  = np.sum(ws * (f_fn(ys) - gu_f) / (ys - u_c)) + gu_f * log_term
    else:
        int_df = np.sum(ws * df_fn(ys) / (ys - u_c))
        int_f  = np.sum(ws * f_fn(ys) / (ys - u_c))
    return J_df_full + int_df, J_f_full + int_f

def H_e_mag_schamel(w, k, th, u_lf_par, psi, psi0_v, beta_trap=0.0):
    ct, st = np.cos(th), np.sin(th)
    kp, kt = k * ct, k * st
    v_te = np.sqrt(TE_TC * MP_ME)
    dphi_e = max((psi + psi0_v) / TE_TC, 0.0)
    y_s = np.sqrt(2.0 * dphi_e)
    n0 = NE_NC / schamel_density_ratio(np.sqrt(2.0 * psi0_v / TE_TC), beta_trap)
    b_e = (kt * v_te / OCE_WPC)**2
    n_lim = max(35, int(np.ceil(np.sqrt(b_e) * 7 + 20)))
    ns = np.arange(-n_lim, n_lim + 1)
    gn = ive(np.abs(ns), b_e)
    tot = 0.0 + 0.0j
    for n, g in zip(ns, gn):
        if g < 1e-16:
            continue
        un = (w - kp * u_lf_par - n * OCE_WPC) / (kp * v_te)
        J_df, J_f = schamel_1d_integrals(un, y_s, beta_trap)
        tot += g * (J_df + (n * OCE_WPC / (kp * v_te)) * J_f)
    return (n0 / TE_TC) * tot

# Machine-precision check at beta_trap = 1 (Maxwellian limit!)
sch_maxw_err = abs(H_e_mag_schamel(0.08 + 0.002j, 0.02, np.deg2rad(30.0), VE_J0, 0.0, PSI0_LF, 1.0)
                   - H_e_mag(0.08 + 0.002j, 0.02, np.deg2rad(30.0)))
assert sch_maxw_err < 1e-15
print(f"Verify H_e_mag_schamel (beta_trap=1) vs magnetized Maxwellian: err = {sch_maxw_err:.2e}")

# Exact closed-form crest screening ratio for delta_phi_LF = 7 V (peak-to-peak 14 V, dphi_e = 0.28)
dphi_e_crest = 2.0 * PHI_LF_EV / TE_EV
Te_eff_crest_ratio = 1.0 + (2.0/np.sqrt(np.pi))*np.sqrt(dphi_e_crest) / (np.exp(dphi_e_crest)*erfc(np.sqrt(dphi_e_crest)))
assert abs(Te_eff_crest_ratio - 1.995) < 0.005
print(f"Closed-form Schamel crest boost (14 eV / 50 eV = 0.28): Te_eff/Te = {Te_eff_crest_ratio:.4f} "
      f"(Te_eff/Tc_par = {TE_TC*Te_eff_crest_ratio:.2f})")

# Exact critical LF amplitude delta_phi_LF_crit and duty cycle at 7 V (theta=0, Table 1 protons)
re_ion_0, u0_p0 = penrose_min_reH(lambda u: H_ions_unmag(u, 0.0), 2.5, 5.5, 1000)
phi_crit_7V = brentq(lambda pv: re_ion_0 + H_e_mag_schamel(0.01*u0_p0, 0.01, 0.0, U_LF, pv/TC_PAR_EV, pv/TC_PAR_EV, 0.0).real,
                     0.5, 10.0, xtol=1e-4)
phi_on_7V = brentq(lambda pl: re_ion_0 + H_e_mag_schamel(0.01*u0_p0, 0.01, 0.0, U_LF, pl/TC_PAR_EV, PSI0_LF, 0.0).real,
                   -6.9, 7.0, xtol=1e-4)
duty_7V = np.arccos(phi_on_7V / PHI_LF_EV) / np.pi
# Critical beta_trap at crest (+7 V)
bt_crit = brentq(lambda bt: re_ion_0 + H_e_mag_schamel(0.01*u0_p0, 0.01, 0.0, U_LF, +PSI0_LF, PSI0_LF, bt).real,
                 0.0, 0.5, xtol=1e-4)
assert 3.6 < phi_crit_7V < 3.8 and 0.54 < duty_7V < 0.58 and 0.17 < bt_crit < 0.20
print(f"Critical LF potential (beta_trap=0, Table 1 protons): delta_phi_crit = {phi_crit_7V:.3f} V (< 7.0 V measured)")
print(f"At 7.0 V: unstable for phi > {phi_on_7V:+.2f} V -> duty cycle = {duty_7V*100:.1f}% ({duty_7V*667:.0f} ms of 667 ms)")
print(f"Critical Schamel trapping parameter at crest (+7 V): beta_trap <= {bt_crit:.4f}")

# Key magnetized Schamel complex roots (both peak at th=0 and observed band th=0,10,15,20 deg!)
print("Magnetized Schamel complex roots at crest (phi=+7 V, beta_trap=0, UNMODULATED Table 1 protons):")
sch_cases = [
    (0,  0.070),  # peak at theta=0
    (0,  0.010),  # observed band at theta=0
    (0,  0.015),  # observed band at theta=0
    (10, 0.015),  # observed band at theta=10
    (15, 0.015),  # peak oblique at theta=15
    (20, 0.010),  # peak oblique at theta=20
]
for th_d, k_v in sch_cases:
    th = np.deg2rad(th_d)
    w = solve_complex_root(lambda w: k_v**2 + H_ions_unmag(w/k_v, th) + H_e_mag_schamel(w, k_v, th, U_LF, +PSI0_LF, PSI0_LF, 0.0),
                           k_v * (3.72 + 0.02j))
    assert w is not None and w.imag > 0
    lam_m = 2.0 * np.pi * LAM_DC / k_v
    f0 = w.real * WPC / (2.0 * np.pi)
    fsc = f0 + (VSW_OBS * np.cos(th)) / lam_m
    tau_ms = 1e3 / (w.imag * WPC)
    vph = (w.real / k_v) * VTH_C_PAR / 1e3
    print(f"  th={th_d:2d} deg, k*lam={k_v:.3f} (lam={lam_m:5.1f}m): f0={f0:6.1f}Hz, fsc={fsc:6.1f}Hz, "
          f"gam/wpc={w.imag:.6f} (tau={tau_ms:5.1f}ms), vph={vph:5.1f} km/s")

# =============================================================================
# MODULE 6: PILLAR 3C — EXACT VLASOV PROTON EVOLUTION + SPAN-I 1s CADENCE SMEARING
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 6: PILLAR 3C — EXACT VLASOV PROTON LF MODULATION & SPAN-I 1s SMEARING")
print("=" * 78)
v_min, v_max, N_v = -20.0, 30.0, 4096
L_v = v_max - v_min
v_grid = v_min + np.arange(N_v) * (L_v / N_v)
dv = L_v / N_v
m_all = np.arange(0, N_v // 2)
kappa_all = 2.0 * np.pi * m_all / L_v

def gregory_weights(n_end, order=8):
    V = np.array([[j**r / float(math.factorial(r)) for j in range(order)] for r in range(order)])
    rhs = np.zeros(order)
    rhs[0] = 0.5; rhs[1] = 1/12; rhs[3] = -1/720; rhs[5] = 1/30240; rhs[7] = -1/1209600
    corr = np.linalg.solve(V, rhs)
    w = np.ones(n_end); w[0] = 0.0; w[:order] += corr
    return w

W_G = gregory_weights(N_v // 2, 8)
f_mx_g = ((1.0/np.sqrt(2*np.pi))*np.exp(-0.5*v_grid**2) +
          (NB_NC/np.sqrt(2*np.pi*TB_TC))*np.exp(-0.5*(v_grid-VD)**2/TB_TC))
cf_mx = (2.0*np.pi/N_v) * W_G * kappa_all * np.fft.fft(f_mx_g)[:N_v // 2]
fl_err = abs(np.sum(cf_mx * np.exp(1j * kappa_all * (3.7 - v_min))) - H_ions_unmag(3.7, 0.0))
assert fl_err < 2e-5
print(f"Verify 8th-order Gregory Fourier-Laplace H_ion(3.7): err = {fl_err:.2e}")

def evolve_protons_vlasov(xi_grid, tb_in=TB_TC, tau_ramp=25.0, tau_hold=15.0, nsteps=250):
    T_tot = tau_ramp + tau_hold
    dt = -T_tot / nsteps
    def p0_t(t):
        if t <= 0.0: return 0.0
        elif t < tau_ramp: return PSI0_LF * 0.5 * (1.0 - np.cos(np.pi * t / tau_ramp))
        else: return PSI0_LF
    XI, V = np.meshgrid(xi_grid, v_grid, indexing='ij')
    xi, w = XI.copy(), V - U_LF
    t = T_tot
    for _ in range(nsteps):
        p1 = p0_t(t); k1x, k1w = w, p1*np.sin(xi)
        p2 = p0_t(t+0.5*dt); k2x, k2w = w+0.5*dt*k1w, p2*np.sin(xi+0.5*dt*k1x)
        k3x, k3w = w+0.5*dt*k2w, p2*np.sin(xi+0.5*dt*k2x)
        p4 = p0_t(t+dt); k4x, k4w = w+dt*k3w, p4*np.sin(xi+dt*k3x)
        xi += (dt/6.0)*(k1x+2*k2x+2*k3x+k4x); w += (dt/6.0)*(k1w+2*k2w+2*k3w+k4w); t += dt
    vi = U_LF + w
    return ((1.0/np.sqrt(2*np.pi))*np.exp(-0.5*vi**2) +
            (NB_NC/np.sqrt(2*np.pi*tb_in))*np.exp(-0.5*(vi - VD)**2 / tb_in))

# Check coarse-grained stability (sigma_v = 0.30 vth_c) at CREST (+7V) vs TROUGH (-7V)
xi_ct = np.array([0.0, np.pi])
f_ct = evolve_protons_vlasov(xi_ct, tb_in=TB_TC)
for idx, label, psi_v in [(0, "CREST  (+7V)", +PSI0_LF), (1, "TROUGH (-7V)", -PSI0_LF)]:
    fsm = gaussian_filter1d(f_ct[idx], sigma=0.30/dv)
    np_loc = float(np.sum(fsm) * dv)
    cf = (2.0*np.pi/N_v) * W_G * kappa_all * np.fft.fft(fsm)[:N_v // 2]
    nz = np.abs(cf) > 1e-14 * np.max(np.abs(cf))
    us = np.linspace(1.5, 6.0, 500)
    Hi = np.exp(1j * np.outer(us - v_min, kappa_all[nz])) @ cf[nz]
    He_mx = H_e_unmag(us, 0.0, np_loc, TE_TC, VE_J0)
    He_sc = np.array([H_e_mag_schamel(0.01*u, 0.01, 0.0, U_LF, psi_v, PSI0_LF, 0.0) for u in us])
    re_mx = min([0.5*((Hi+He_mx)[i].real+(Hi+He_mx)[i+1].real) for i in range(len(us)-1) if (Hi+He_mx)[i].imag > 0 and (Hi+He_mx)[i+1].imag <= 0] or [1.0])
    re_sc = min([0.5*((Hi+He_sc)[i].real+(Hi+He_sc)[i+1].real) for i in range(len(us)-1) if (Hi+He_sc)[i].imag > 0 and (Hi+He_sc)[i+1].imag <= 0] or [1.0])
    if idx == 0:
        assert re_mx > 0 and re_sc < 0
    else:
        assert re_mx > 0 and re_sc > 0
    print(f"Coarse-grained LF Vlasov (sigma_v=0.30) {label}: Maxw-e -> {'STABLE' if re_mx>0 else 'UNSTABLE'} (Re H={re_mx:+.4f}) | "
          f"Schamel-e -> {'UNSTABLE' if re_sc<0 else 'STABLE'} (Re H={re_sc:+.4f})")

# SPAN-I 1-second cadence smearing forward model (average over full LF cycle)
xi_16 = np.linspace(0.0, 2.0*np.pi, 16, endpoint=False)
def two_maxw(v, nc_f, vc_f, Tc_f, nb_f, vb_f, Tb_f):
    return ((nc_f/np.sqrt(2*np.pi*Tc_f))*np.exp(-0.5*(v-vc_f)**2/Tc_f) +
            (nb_f/np.sqrt(2*np.pi*Tb_f))*np.exp(-0.5*(v-vb_f)**2/Tb_f))

print("SPAN-I 1-second cadence averaging over 7 V, 1.5 Hz LF wave (v_LF = 120 km/s):")
for tb_true in [1.50, 1.75, 2.00]:
    f_cyc = evolve_protons_vlasov(xi_16, tb_in=tb_true)
    f_avg = np.mean(f_cyc, axis=0)
    popt, _ = curve_fit(two_maxw, v_grid, f_avg, p0=[1.0, 0.0, 1.0, NB_NC, VD, tb_true + 0.5], maxfev=20000)
    nc_f, vc_f, Tc_f, nb_f, vb_f, Tb_f = popt
    tb_fit_ratio = Tb_f / Tc_f
    if abs(tb_true - 1.75) < 0.01:
        assert 2.60 < tb_fit_ratio < 2.95, f"Expected ~2.76, got {tb_fit_ratio}"
    print(f"  True Tb/Tc={tb_true:.2f} -> 1s-averaged fit: Tb/Tc={tb_fit_ratio:.3f} ({tb_fit_ratio/tb_true:.2f}x inflation), "
          f"nb/nc={nb_f/nc_f:.4f}, VD/vtc={(vb_f-vc_f)/np.sqrt(Tc_f):.2f}")

# =============================================================================
# MODULE 7: PILLAR 4 — MEASUREMENT UNCERTAINTY ANALYSIS
# =============================================================================
print("\n" + "=" * 78)
print("MODULE 7: PILLAR 4 — MEASUREMENT UNCERTAINTY MARGINS (MAXWELLIAN MODEL)")
print("=" * 78)

def min_reH_multi_theta(nb, vd, tb, Te_v, ac=AC_OBS, ab=AB_OBS, thetas=(0, 15, 25, 30, 35)):
    best = 1.0
    ne_v = 1.0 + nb
    ve_v = nb * vd / ne_v
    for th_d in thetas:
        th = np.deg2rad(th_d)
        re0, _ = penrose_min_reH(lambda u: H_ions_unmag(u, th, nb, vd, tb, ac, ab) + H_e_unmag(u, th, ne_v, Te_v, ve_v),
                                 0.5, max(vd*np.cos(th), 1.0) + 0.5, 500)
        if re0 < best:
            best = re0
    return best

# Single-parameter thresholds
nb_c_0 = brentq(lambda x: min_reH_multi_theta(x, VD, TB_TC, TE_TC, thetas=(0,)), NB_NC, 0.8, xtol=1e-4)
nb_c_ob = brentq(lambda x: min_reH_multi_theta(x, VD, TB_TC, TE_TC, thetas=(0, 15, 25, 30, 35)), NB_NC, 0.5, xtol=1e-4)
tb_low_ob = min_reH_multi_theta(NB_NC, VD, 0.1, TE_TC, thetas=(0, 15, 25, 30, 35))
assert tb_low_ob > 0.02

# Joint L_inf uncertainty (all 4 params within +-d)
def margin_box(d, tb_base=TB_TC, ab_base=AB_OBS, vd_cap=1.0, thetas=(0, 15, 25, 30, 35)):
    nb_t = NB_NC * (1.0 + d)
    Te_t = TE_TC * (1.0 + d)
    Tb_t = tb_base * (1.0 - d)
    dv_d = min(d, vd_cap)
    return min(min_reH_multi_theta(nb_t, VD * f, Tb_t, Te_t, AC_OBS, ab_base, thetas)
               for f in np.linspace(1.0 - dv_d, 1.0 + dv_d, 7))

d_linf_all = brentq(lambda d: margin_box(d, thetas=(0, 15, 25, 30, 35)), 0.0, 0.5, xtol=1e-4)
d_linf_vd10_ob = brentq(lambda d: margin_box(d, vd_cap=0.10, thetas=(0, 15, 25, 30, 35)), 0.0, 0.5, xtol=1e-4)
d_linf_vd10_par = brentq(lambda d: margin_box(d, vd_cap=0.10, thetas=(0,)), 0.0, 0.5, xtol=1e-4)
d_linf_debiased = brentq(lambda d: margin_box(d, tb_base=1.75, ab_base=1.26, thetas=(0, 15, 25, 30, 35)), 0.0, 0.5, xtol=1e-4)
Te_c_debiased = maxw_Te_crit(27.5, NB_NC, VD, 1.75, AC_OBS, 1.26)
Te_c_fov = maxw_Te_crit(27.5, 31.0/1969.0, VD, TB_TC, AC_OBS, AB_OBS)

# Minimum L_2 joint relative shift in 4D (nb/nc, Te/Tc, Tb/Tc, VD)
def obj_l2(x):
    nb_t, te_t, tb_t, vd_t = NB_NC*(1+x[0]), TE_TC*(1+x[1]), TB_TC*(1+x[2]), VD*(1+x[3])
    if nb_t <= 0.002 or te_t <= 1.0 or tb_t <= 0.1 or vd_t <= 1.0:
        return 1e6
    m = min_reH_multi_theta(nb_t, vd_t, tb_t, te_t, thetas=(0, 15, 25, 30))
    return float(np.sum(x**2) + 1e4*max(m, 0.0)**2 + 1e2*max(m, 0.0))

res_l2 = minimize(obj_l2, [0.2, 0.45, -0.25, -0.15], method='Nelder-Mead', options={'maxiter': 1500, 'xatol': 1e-4})
x_l2 = res_l2.x
l2_norm = float(np.linalg.norm(x_l2))

assert 0.34 < d_linf_all < 0.36 and 0.36 < d_linf_vd10_ob < 0.38 and 0.24 < d_linf_debiased < 0.26 and 0.55 < l2_norm < 0.62
print(f"Single-parameter thresholds:")
print(f"  Te/Tc_par alone: {Te_mx_0:.3f} (th=0, +{(Te_mx_0/6.5-1)*100:.1f}%) / {Te_mx_27:.3f} (oblique, +{(Te_mx_27/6.5-1)*100:.1f}%)")
print(f"  nb/nc alone    : {nb_c_0:.4f} (th=0, {nb_c_0/NB_NC:.1f}x) / {nb_c_ob:.4f} (oblique, {nb_c_ob/NB_NC:.1f}x)")
print(f"  Tb/Tc alone    : STABLE even at Tb/Tc = 0.1 (min Re H = {tb_low_ob:+.4f})")
print(f"Joint margins (all 4 params):")
print(f"  L_inf (unconstrained VD) : delta = {d_linf_all*100:.2f}%")
print(f"  L_inf (VD capped +-10%)  : delta = {d_linf_vd10_ob*100:.2f}% (oblique) / {d_linf_vd10_par*100:.2f}% (parallel)")
print(f"  L_2 (4D Euclidean norm)  : ||dp/p||_2 = {l2_norm*100:.2f}% (d_nb={x_l2[0]*100:+.1f}%, d_Te={x_l2[1]*100:+.1f}%, d_Tb={x_l2[2]*100:+.1f}%, d_VD={x_l2[3]*100:+.1f}%)")
print(f"  Cadence-debiased (1.75)  : L_inf delta = {d_linf_debiased*100:.2f}% (oblique Te_crit = {Te_c_debiased:.3f})")
print(f"TPS FOV core-obscuration check (true nb/nc = 31/1969 = 0.0157): Te_crit(27.5 deg) = {Te_c_fov:.3f} (MORE stable)")

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.1f} s!")
print("=" * 78)
