#!/usr/bin/env python3
"""
Verification suite for PC-005929 (PC-5929) — Revision Round 2:
Extreme particle acceleration beyond the synchrotron burnoff limit and its
global observability in relativistic reconnection.

Revision Round 2 updates addressing Reviewers' Requests on Issue #11960:
  1. Replaced the broken small-beta_d perturbative formula alpha_0 = beta_d[1 - 4 gamma_d beta_d^2 k_z delta]
     (which broke down to -0.124 at Cerutti+2014's beta_d=0.60, k_z*delta=0.67 and was
     inconsistently evaluated in the k_z*delta -> 0 limit for b_{g,crit}=0.48) with:
       (a) an exact 9-variable Chebyshev spectral solver of Zenitani & Hoshino's (2007 App. B)
           relativistic two-fluid Harris-sheet RDKI linear eigenvalue problem at b_g = 0
           (reproducing ZH07 Fig. 20 / ZH08 Fig. 1 and yielding positive alpha_0 = 0.2259 at
           Cerutti+2014's beta_d=0.60, k_z*delta=0.67, matching C14 2DYZ PIC 0.2216 to 2%);
       (b) explicit separation of the 1-zone midplane Harris magnetic-tension threshold at
           k_z*delta = 0.67 (b_{g,crit} = 0.333-0.347 for beta_d=0.30, 0.341 from ZH07 Eq. 25;
           b_{g,crit} = 0.410 for beta_d=0.60) from the explicitly labeled PIC-calibrated
           stabilization inputs (ZH08 / C14 tearing-over-kink crossover b_{g,crit} = 0.50;
           C14 2DYZ complete linear RDKI suppression b_{g,crit} = 0.70);
       (c) a dense guide-field scan explicitly including b_g = 0.35, 0.45, 0.50, 0.60, 0.70
           across ALL FOUR cutoffs (and both Phi ON/OFF and flat A_kink=0 baselines),
           confirming that b_{g,opt} tracks b_{g,crit}^+ (0.35, 0.45, 0.50, 0.70) and
           restating the super-burnoff guide-field window as b_g ~ 0.35-0.75;
       (d) an additional Pillar 3 steady-drive benchmark D1b at b_g = 0.35 alongside D1
           at b_g = 0.50 to verify light-curve and kinetic-beaming robustness across the window.
  2. Synchronized all headline bounds and issue metadata with the binding unbeamed causal
     floors (18.50 mG Hillas, 443.6 mG Poynting at 5% efficiency) and causal bulk-boosted
     feasibility island (delta_D = 4-6 at B0' = 3-5 mG).

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no numba, no network).
Runtime: ~100-130 s single-threaded, fully deterministic.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
import numpy as np
from scipy import special, integrate, optimize, linalg
from scipy.interpolate import CubicSpline

T0 = time.time()

# ==============================================================================
# 0. EXACT CGS-GAUSSIAN PHYSICAL CONSTANTS (CODATA 2018/2022) & SYNCHROTRON KERNEL
# ==============================================================================
C_LIGHT = 2.99792458e10         # cm/s
M_E     = 9.1093837015e-28      # g
E_CGS   = 4.80320471257e-10     # statC
HBAR    = 1.054571817e-27       # erg s
MEV_ERG = 1.602176634e-6        # erg / MeV
EV_ERG  = 1.602176634e-12       # erg / eV
MEC2    = M_E * C_LIGHT**2      # erg
ALPHA_F = E_CGS**2 / (HBAR * C_LIGHT)
R_E     = E_CGS**2 / MEC2       # cm
SIGMA_T = (8.0 * np.pi / 3.0) * R_E**2  # cm^2
PC_CM   = 3.08567758149e18      # cm
D_CRAB  = 2000.0 * PC_CM        # 2.0 kpc
AREA_4PID2 = 4.0 * np.pi * D_CRAB**2
L_SD    = 4.6e38                # erg/s (Crab pulsar spin-down; Mayer+2013)
R_TS    = 0.15 * PC_CM          # 0.15 pc termination shock radius (Hadasch & Khangulyan 2026)
B_EQ_TS = np.sqrt(L_SD / (C_LIGHT * R_TS**2))
NORM_F  = 8.0 * np.pi / (9.0 * np.sqrt(3.0))


def F_syn_exact(x):
    """Exact classical synchrotron function F(x) = x int_x^inf K_{5/3}(u) du."""
    if x <= 0.0:
        return 0.0
    t_max = np.log(1.0 + 48.0 / x)
    val, _ = integrate.quad(
        lambda t: special.kv(5.0 / 3.0, x * np.exp(t)) * (x * np.exp(t)),
        0.0, t_max, epsabs=1e-14, epsrel=1e-11
    )
    return x * val


def G_syn_exact(x):
    """Exact pitch-angle-averaged synchrotron function G(x) (Hadasch & Khangulyan 2026)."""
    if x <= 0.0:
        return 0.0
    t_max = np.log(1.0 + 48.0 / x)
    val, _ = integrate.quad(
        lambda t: special.kv(5.0 / 3.0, x * np.exp(t)) * np.sqrt(max(0.0, 1.0 - np.exp(-2.0 * t))) * (x * np.exp(t)),
        0.0, t_max, epsabs=1e-14, epsrel=1e-11
    )
    return x * val


X_F     = optimize.minimize_scalar(lambda x: -F_syn_exact(x), bounds=(0.1, 1.0), method='bounded').x
X_P     = optimize.minimize_scalar(lambda x: -x * F_syn_exact(x), bounds=(0.5, 3.0), method='bounded').x
X_P_ISO = optimize.minimize_scalar(lambda x: -x * G_syn_exact(x), bounds=(0.5, 3.0), method='bounded').x

EPS_RAD0_ERG = (9.0 / 4.0) * (MEC2 / ALPHA_F)
EPS_RAD0_MEV = EPS_RAD0_ERG / MEV_ERG
EPS_PEAK_RAD0_MEV = X_P * EPS_RAD0_MEV


def build_syn_tables():
    logx = np.linspace(-5.5, np.log10(38.0), 320)
    xgrid = 10.0**logx
    Fgrid = np.array([F_syn_exact(x) for x in xgrid])
    cs0 = CubicSpline(xgrid, Fgrid)
    cs1 = CubicSpline(xgrid, xgrid * Fgrid)
    Phigrid = np.zeros_like(xgrid)
    M1grid = np.zeros_like(xgrid)
    cum0, cum1 = 0.0, 0.0
    for i in range(len(xgrid) - 2, -1, -1):
        cum0 += cs0.integrate(xgrid[i], xgrid[i + 1])
        cum1 += cs1.integrate(xgrid[i], xgrid[i + 1])
        Phigrid[i] = cum0 / NORM_F
        M1grid[i]  = cum1 / NORM_F
    Phigrid = np.clip(Phigrid, 0.0, 1.0)
    return logx, Fgrid, Phigrid, M1grid


LOGX_TAB, F_TAB, PHI_TAB, M1_TAB = build_syn_tables()
LOGX_MIN, LOGX_MAX = LOGX_TAB[0], LOGX_TAB[-1]


def syn_Phi_gt(x):
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    m_lo = x <= 10.0**LOGX_MIN
    m_hi = x >= 10.0**LOGX_MAX
    m_mid = (~m_lo) & (~m_hi)
    out[m_lo] = 1.0
    if np.any(m_mid):
        out[m_mid] = np.interp(np.log10(x[m_mid]), LOGX_TAB, PHI_TAB)
    return out


def syn_M1_gt(x):
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    m_lo = x <= 10.0**LOGX_MIN
    m_hi = x >= 10.0**LOGX_MAX
    m_mid = (~m_lo) & (~m_hi)
    out[m_lo] = M1_TAB[0]
    if np.any(m_mid):
        out[m_mid] = np.interp(np.log10(x[m_mid]), LOGX_TAB, M1_TAB)
    return out


def syn_F(x):
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    m_lo = (x > 0.0) & (x < 10.0**LOGX_MIN)
    m_mid = (x >= 10.0**LOGX_MIN) & (x <= 10.0**LOGX_MAX)
    if np.any(m_lo):
        out[m_lo] = (4.0 * np.pi / (np.sqrt(3.0) * special.gamma(1.0 / 3.0))) * (0.5 * x[m_lo])**(1.0 / 3.0)
    if np.any(m_mid):
        out[m_mid] = np.interp(np.log10(x[m_mid]), LOGX_TAB, F_TAB)
    return out


val_phi1_exact, _ = integrate.quad(F_syn_exact, 1.0, 38.0, epsrel=1e-9)
phi1_exact = val_phi1_exact / NORM_F
phi1_tab = float(syn_Phi_gt(1.0))
assert abs(phi1_tab - phi1_exact) / phi1_exact < 5e-4, f"Synchrotron table error: {phi1_tab} vs {phi1_exact}"

# Exact mapping from <E>_{>100} to exponential cutoff E_c for Buehler+2012 spectral shape dN/dE ~ E^(-1.27) exp(-E/E_c)
EC_MAP_GRID = np.geomspace(40.0, 3000.0, 120)
EMEAN_MAP_GRID = np.zeros_like(EC_MAP_GRID)
for idx_ec, ec_val in enumerate(EC_MAP_GRID):
    num_e, _ = integrate.quad(lambda E: (E**(2.0 - 1.27)) * np.exp(-E / ec_val), 100.0, 100.0 + 30.0 * ec_val, epsrel=1e-9)
    den_e, _ = integrate.quad(lambda E: (E**(1.0 - 1.27)) * np.exp(-E / ec_val), 100.0, 100.0 + 30.0 * ec_val, epsrel=1e-9)
    EMEAN_MAP_GRID[idx_ec] = num_e / den_e


def Emean_to_Ec_Buehler(E_mean_gt100):
    return np.interp(E_mean_gt100, EMEAN_MAP_GRID, EC_MAP_GRID)


def lncosh(u):
    au = np.abs(u)
    return au + np.log1p(np.exp(-2.0 * au)) - np.log(2.0)


# ==============================================================================
# 1. PILLAR 1: CAUSAL 7D OBSERVABILITY MANIFOLD, RETARDED-DELAY PROOF & SIGMA_H PINCH
# ==============================================================================
def gamma_rad0(B0):
    return np.sqrt(3.0 * E_CGS / (2.0 * R_E**2 * B0))


def gamma_syn(B0, eta_rec=0.1):
    return np.sqrt(eta_rec) * gamma_rad0(B0)


def B_hillas_G(E_pk_MeV, t_var_s, eta_rec=0.1, C_B=1.0, xi_acc=1.0, delta_D=1.0, x_p=X_P):
    coeff = (2.0 * M_E**3 * C_LIGHT**3 * (E_pk_MeV * MEV_ERG)) / (3.0 * x_p * HBAR * E_CGS**3)
    return (coeff**(1.0 / 3.0)) * eta_rec**(-2.0 / 3.0) * C_B**(-1.0 / 3.0) * xi_acc**(-2.0 / 3.0) * delta_D**(-1.0) * t_var_s**(-2.0 / 3.0)


def B_cool_G(E_pk_MeV, t_cool_s, C_B=1.0, delta_D=1.0, x_p=X_P, iso_pitch=False):
    coeff = (27.0 * x_p * HBAR * E_CGS * M_E * C_LIGHT) / (8.0 * R_E**4 * (E_pk_MeV * MEV_ERG))
    B = (coeff**(1.0 / 3.0)) * t_cool_s**(-2.0 / 3.0) * C_B**(-1.0) * delta_D**(-1.0 / 3.0)
    return B * ((1.5)**(2.0 / 3.0)) if iso_pitch else B


def B_geom_mean_G(t_var_s, t_cool_s, eta_rec=0.1, C_B=1.0, xi_acc=1.0, delta_D=1.0):
    coeff = (9.0 * M_E**4 * C_LIGHT**4) / (4.0 * E_CGS**2 * R_E**4)
    return (coeff**(1.0 / 6.0)) * eta_rec**(-1.0 / 3.0) * C_B**(-2.0 / 3.0) * xi_acc**(-1.0 / 3.0) * delta_D**(-2.0 / 3.0) * (t_var_s * t_cool_s)**(-1.0 / 3.0)


def B_poynt_G(L_iso, t_var_s, eta_rec=0.1, eta_gt160=0.05, f_kb=1.0, A_ratio=1.0, delta_D=1.0, p_D=3):
    pref = np.sqrt(2.0 * np.pi * L_iso / (eta_rec * C_LIGHT**3 * t_var_s**2))
    return pref * eta_gt160**(-0.5) * f_kb**(-0.5) * A_ratio**(-0.5) * delta_D**(-(1.0 + 0.5 * p_D))


def gamma_cool_up(B0, L_sheet, b_g=0.0, zeta_up=1.0):
    return (9.0 * MEC2) / (4.0 * R_E**2 * B0**2 * (1.0 + b_g**2) * zeta_up * L_sheet)


def sigma_h_universal_3D(E_pk_MeV, eta_rec=0.1, C_B=1.0, b_g=0.0, zeta_up=1.0, delta_D=1.0, kappa_3D=1.0, x_p=X_P):
    return (0.5 / kappa_3D) * ((1.0 + b_g**2) * zeta_up) / (eta_rec**1.5 * np.sqrt(C_B)) * (E_pk_MeV / (delta_D * x_p * EPS_RAD0_MEV))**1.5


def sigma_h_pinch_explicit(E_pk_MeV, B0, L_sheet, eta_rec=0.1, b_g=0.0, zeta_up=1.0, delta_D=1.0, kappa_3D=1.0, x_p=X_P):
    eps_syn_MeV = eta_rec * EPS_RAD0_MEV
    gs = gamma_syn(B0, eta_rec)
    sig_c_min = (1.0 / kappa_3D) * (E_pk_MeV / (delta_D * x_p * eps_syn_MeV)) * gs
    g_up_max = gamma_cool_up(B0, L_sheet, b_g=b_g, zeta_up=zeta_up)
    return 0.75 * sig_c_min / g_up_max, sig_c_min, g_up_max


def quies_lum(E_min_MeV):
    F_S, gam_S = 6.1e-7, 3.59
    norm = F_S * (gam_S - 1.0) * (100.0)**(gam_S - 1.0)
    return AREA_4PID2 * norm * (E_min_MeV)**(2.0 - gam_S) / (gam_S - 2.0) * MEV_ERG


def frac_gt160_of_gt100(Gamma_ph, E_c_MeV):
    num, _ = integrate.quad(lambda E: (E**(1.0 - Gamma_ph)) * np.exp(-E / E_c_MeV), 160.0, 160.0 + 30.0 * E_c_MeV, epsrel=1e-11)
    den, _ = integrate.quad(lambda E: (E**(1.0 - Gamma_ph)) * np.exp(-E / E_c_MeV), 100.0, 100.0 + 30.0 * E_c_MeV, epsrel=1e-11)
    return num / den


print("================================================================================")
print("SECTION 0: EXACT SYNCHROTRON CONSTANTS & CRAB NEBULA BASELINE")
print("================================================================================")
print(f"eps_rad0 (E=B_perp) = {EPS_RAD0_MEV:.4f} MeV | x_p*eps_rad0 = {EPS_PEAK_RAD0_MEV:.4f} MeV")
print(f"eps_syn  (eta=0.1)  = {0.1*EPS_RAD0_MEV:.4f} MeV | x_p*eps_syn  = {0.1*EPS_PEAK_RAD0_MEV:.4f} MeV")
print(f"x_F = {X_F:.6f}, x_p (perp B) = {X_P:.6f}, x_p_iso (iso B) = {X_P_ISO:.6f}")
print(f"Phi(>1.0) table = {phi1_tab:.6f} vs exact = {phi1_exact:.6f} (rel err = {abs(phi1_tab-phi1_exact)/phi1_exact:.2e})")
L_Q100, L_Q160 = quies_lum(100.0), quies_lum(160.0)
Ec_Apr11 = 375.0 / (2.0 - 1.27)
f160_Apr11 = frac_gt160_of_gt100(1.27, Ec_Apr11)
f160_Mar13 = frac_gt160_of_gt100(1.70, 484.0)
f160_SF7b  = frac_gt160_of_gt100(0.60, 284.0)
print(f"B_eq(R_ts=0.15 pc) = {B_EQ_TS*1e6:.1f} uG | Quiescent L(>100) = {L_Q100:.3e}, L(>160) = {L_Q160:.3e} erg/s")
print(f"Spectrum >160/>100 fractions: Apr2011(Ec={Ec_Apr11:.1f}MeV)={f160_Apr11:.4f}, Mar2013={f160_Mar13:.4f}, SF7b={f160_SF7b:.4f}")

print("\n================================================================================")
print("SECTION 1 (PILLAR 1): CAUSAL OBSERVABILITY MANIFOLD, LIGHT-TRAVEL DELAYS & SIGMA_H PINCH")
print("================================================================================")
bh0 = B_hillas_G(375.0, 8.0 * 3600.0)
bc0 = B_cool_G(375.0, 14.4 * 3600.0)
bgm0 = B_geom_mean_G(8.0 * 3600.0, 14.4 * 3600.0)
assert abs(np.sqrt(bh0 * bc0) - bgm0) / bgm0 < 1e-14
ratio_pred = ((375.0 / EPS_PEAK_RAD0_MEV) * (14.4 / (0.1 * 8.0)))**(2.0 / 3.0)
assert abs((bh0 / bc0) - ratio_pred) / ratio_pred < 1e-14

for L_t in [1e15, 1e16, 1e17]:
    for dD_t in [1.0, 2.0, 3.0, 5.0]:
        for CB_t in [1.0, 2.5]:
            Bh_t = B_hillas_G(375.0, L_t / (dD_t * C_LIGHT), eta_rec=0.1, C_B=CB_t, xi_acc=1.0, delta_D=dD_t)
            sh_e, _, _ = sigma_h_pinch_explicit(375.0, Bh_t, L_t, eta_rec=0.1, b_g=0.4, zeta_up=1.0, delta_D=dD_t)
            sh_u = sigma_h_universal_3D(375.0, eta_rec=0.1, C_B=CB_t, b_g=0.4, zeta_up=1.0, delta_D=dD_t)
            assert abs(sh_e - sh_u) / sh_u < 1e-13
print("Verified: geometric-mean identity sqrt(B_Hillas*B_cool) == B_gm (<1e-14), ratio identity (<1e-14),")
print("and (B0, L_sheet)-invariant Universal Hot-Magnetization Pinch Theorem (<1e-13).")

flares = [
    ("2011 Apr Peak (BB7, Buehler+12)", 3.5e36, 375.0, 8.0,  14.4),
    ("2011 Apr Sub-flare 1 (t_d=4h)",   2.0e36, 375.0, 4.0,  36.0),
    ("2011 Apr (#10602 benchmark)",     2.0e36, 380.0, 8.0,   8.0),
    ("2013 Mar Peak (BB4, Mayer+13)",   1.4e36, 484.0, 5.0,  12.0),
    ("2010 Sep Flare (Arakawa+20)",     1.0e36, 250.0, 12.0, 24.0),
    ("Small Flare 7b (Arakawa+20)",     3.6e35, 398.0, 14.4, 14.4),
]
print("\nTable 1: Binding Unbeamed Causal Square-Sheet Bounds (C_B=delta_D=f_kb=xi_acc=A=1, eta_rec=0.1)")
print(f"{'Flare':34s} | {'B_Hil':>8s} | {'B_cool':>7s} | {'B_gm*':>6s} | {'B_P(1)':>8s} | {'B_P(5%)':>8s} | {'Def@0.3mG':>10s} | {'Def@3mG':>9s}")
for name, L160, Epk, tv_h, td_h in flares:
    tv, td = tv_h * 3600.0, td_h * 3600.0
    bh = B_hillas_G(Epk, tv) * 1e3
    bc = B_cool_G(Epk, td) * 1e3
    bgm = B_geom_mean_G(tv, td) * 1e3
    bp1 = B_poynt_G(L160, tv, eta_gt160=1.0) * 1e3
    bp5 = B_poynt_G(L160, tv, eta_gt160=0.05) * 1e3
    print(f"{name:34s} | {bh:6.2f}mG | {bc:5.2f}mG | {bgm:4.2f}mG | {bp1:6.2f}mG | {bp5:6.1f}mG | {(bp5/0.3)**2:10.2e} | {(bp5/3.0)**2:9.2e}")

assert abs(B_hillas_G(380.0, 8.0 * 3600.0) * 1e3 - 18.5868) < 0.01
assert abs(B_poynt_G(2.0e36, 8.0 * 3600.0, eta_gt160=1.0) * 1e3 - 74.9862) < 0.01

print("\nTheorem 1.3b Verification: Extended-Sheet Light-Travel-Delay Smearing (t_var=8 hr, delta_D=1, beam phi=0 deg, lam=63.43 deg)")
tv_a, td_a = 8.0 * 3600.0, 14.4 * 3600.0
L_causal_1 = C_LIGHT * tv_a
fwhm_int = 8.0
sig_int = fwhm_int / (2.0 * np.sqrt(2.0 * np.log(2.0)))
lam_beam = np.arctan(1.0 / 0.5)
nx_b, nz_b = np.sin(lam_beam), np.cos(lam_beam)
u_grid = np.linspace(-0.5, 0.5, 101)
UX, UZ = np.meshgrid(u_grid, u_grid, indexing='ij')

ret_dilutions = {}
for L_cm in [L_causal_1, 1.0e16, 3.0e16]:
    T_cross_hr = (L_cm / C_LIGHT) / 3600.0
    dt_geom_hr = T_cross_hr * (abs(nx_b) + abs(nz_b))
    t_max_c = 0.6 * dt_geom_hr + 5.0 * sig_int + 10.0
    t_c = np.linspace(-t_max_c, t_max_c, 4001)
    dt_c = t_c[1] - t_c[0]
    delays = (T_cross_hr * (nx_b * UX + nz_b * UZ)).ravel()
    hist, _ = np.histogram(delays, bins=np.append(t_c - 0.5 * dt_c, t_c[-1] + 0.5 * dt_c))
    K_geom = hist / np.sum(hist)
    G_int = np.exp(-0.5 * (t_c / sig_int)**2)
    lc_c = np.convolve(K_geom, G_int, mode='same')
    pk_dil = float(np.max(lc_c))
    above_c = np.where(lc_c >= 0.5 * pk_dil)[0]
    fwhm_obs = float(t_c[above_c[-1]] - t_c[above_c[0]])
    ret_dilutions[L_cm] = (fwhm_obs, pk_dil)
    print(f"  L={L_cm:.2e} cm ({L_cm/L_causal_1:5.2f} c*t_var) | dt_geom={dt_geom_hr:6.1f} hr | FWHM_obs={fwhm_obs:5.1f} hr | peak_dilution={pk_dil:.4f} (1/{1.0/pk_dil:.2f}x)")

assert ret_dilutions[1.0e16][0] > 80.0 and ret_dilutions[3.0e16][0] > 240.0
stored_ratio = (np.pi * 2.5**2) / (3.0 * 0.1)
fkb_causal_3mG = (B_poynt_G(3.5e36, tv_a, 0.1, 0.05, 1.0, 1.0, 1.0, 3) * 1e3 / 3.0)**2
fkb_stored_3mG = fkb_causal_3mG / stored_ratio
print(f"  Causal stored-energy ceiling (C_B=2.5, eta_rec=0.1): P_stored/P_Poynt,causal = pi*C_B^2/(3*eta_rec) = {stored_ratio:.2f}x")
print(f"  At B0=3 mG, delta_D=1: causal Poynting needs f_kb={fkb_causal_3mG:.1f} (2.19e4); even 100% causal stored-energy dump needs f_kb={fkb_stored_3mG:.1f} >> 50.")

print("\nTable 2 (STRICT CAUSAL AREA A'=(delta_D c t_var)^2): April 2011 Peak (L>160=3.5e36, Epk=375MeV, t_var=8h, t_dec=14.4h, C_B=2.5, b_g=0.4, eta_rec=0.1, eta_>160=0.05)")
print(f"{'B0[mG]':>6s} | {'d_D':>4s} | {'L_c[cm]':>8s} | {'B_Hil':>8s} | {'B_cool':>7s} | {'fkb(p=3)':>9s} | {'fkb(p=4)':>9s} | {'fOm_b(p3/4)':>11s} | {'fOm_s(p3/4)':>11s} | {'sh(z=1)':>7s} | {'Causal Verdict'}")
causal_rows = [
    (0.3, 1.0), (0.3, 6.0), (0.3, 10.0),
    (1.0, 1.0), (1.0, 6.0), (1.0, 10.0),
    (2.0, 1.0), (2.0, 3.0), (2.0, 5.0), (2.0, 8.0),
    (3.0, 1.0), (3.0, 2.0), (3.0, 3.0), (3.0, 4.0), (3.0, 5.0), (3.0, 6.0), (3.0, 8.0),
    (5.0, 1.0), (5.0, 2.0), (5.0, 3.0), (5.0, 4.0), (5.0, 5.0),
    (15.0, 1.0), (63.0, 1.0),
]
for B0_mG, dD in causal_rows:
    B0 = B0_mG * 1e-3
    L_c = dD * L_causal_1
    bh = B_hillas_G(375.0, tv_a, 0.1, 2.5, 1.0, dD) * 1e3
    bc = B_cool_G(375.0, td_a, 2.5, dD) * 1e3
    bp3 = B_poynt_G(3.5e36, tv_a, 0.1, 0.05, 1.0, 1.0, dD, p_D=3) * 1e3
    bp4 = B_poynt_G(3.5e36, tv_a, 0.1, 0.05, 1.0, 1.0, dD, p_D=4) * 1e3
    f3 = (bp3 / B0_mG)**2
    f4 = (bp4 / B0_mG)**2
    f_bulk_bip = 1.0 if dD <= 1.0 else max(1.0, 0.5 * dD**2)
    f_bulk_sng = 1.0 if dD <= 1.0 else max(1.0, 1.0 * dD**2)
    fOm_b3 = max(1.0, f3) * f_bulk_bip
    fOm_s3 = max(1.0, f3) * f_bulk_sng
    fOm_b4 = max(1.0, f4) * f_bulk_bip
    fOm_s4 = max(1.0, f4) * f_bulk_sng
    sh1, _, _ = sigma_h_pinch_explicit(375.0, B0, L_c, 0.1, 0.4, 1.0, dD)
    okH = B0_mG >= bh
    okC = B0_mG >= bc
    if okH and okC and fOm_s3 <= 50.0 and fOm_s4 <= 50.0:
        verd = "Yes (p=3 & p=4)"
    elif okH and okC and fOm_s4 <= 50.0 and fOm_b3 <= 50.0:
        verd = "Yes (p=4; bip p=3)"
    elif okH and okC and fOm_s4 <= 50.0:
        verd = "Yes (p=4 only)"
    elif okH and okC and fOm_b4 <= 50.0:
        verd = "Borderline (bip p=4)"
    else:
        reasons = []
        if not okH: reasons.append("Hillas")
        if not okC: reasons.append("cool")
        if fOm_b4 > 50.0: reasons.append("f_Om>50")
        verd = "No (" + ", ".join(reasons) + ")"
    b_str = f"{fOm_b3:5.0f}/{fOm_b4:<5.0f}" if fOm_b3 < 9999 else f"{fOm_b3:5.1e}"
    s_str = f"{fOm_s3:5.0f}/{fOm_s4:<5.0f}" if fOm_s3 < 9999 else f"{fOm_s3:5.1e}"
    print(f"{B0_mG:6.1f} | {dD:4.1f} | {L_c:8.2e} | {bh:5.2f}({'Y' if okH else 'N'}) | {bc:4.2f}({'Y' if okC else 'N'}) | {f3:9.1f} | {f4:9.1f} | {b_str:>11s} | {s_str:>11s} | {sh1:7.2f} | {verd}")

T_env_s = 9.0 * 24.0 * 3600.0
L_env_c = C_LIGHT * T_env_s
L_sheet_env = 1.0e16
P_poynt_env_3mG = (0.1 * C_LIGHT / (2.0 * np.pi)) * (3.0e-3)**2 * L_sheet_env**2
fkb_env_3mG = 1.0e36 / (0.05 * P_poynt_env_3mG)
bh_env = B_hillas_G(375.0, L_sheet_env / C_LIGHT, 0.1, 2.5, 1.0, 1.0) * 1e3
print(f"\nMulti-day Envelope Check (T_env=9 d => c*T_env={L_env_c:.2e} cm > L_sheet=1e16 cm, L_env,>160=1e36 erg/s, delta_D=1, B0=3 mG):")
print(f"  Causally connected on 9-day envelope: B_Hillas={bh_env:.2f} mG <= 3 mG, f_kb={fkb_env_3mG:.1f} <= 50 (stationary sheet can power 9-day envelope, NOT 8-hr peak!).")

print("\nUniversal 3D Hot-Magnetization Pinch Floor sigma_h,min^univ (April 2011 Epk=375 MeV, eta_rec=0.1, kappa_3D=1):")
for desc, dD, CB, bg, z in [
    ("dD=1, C_B=1.0, b_g=0.0, z=10 (steady)", 1.0, 1.0, 0.0, 10.0),
    ("dD=1, C_B=2.5, b_g=0.4, z=10 (steady)", 1.0, 2.5, 0.4, 10.0),
    ("dD=1, C_B=2.5, b_g=0.4, z=1  (driven)", 1.0, 2.5, 0.4, 1.0),
    ("dD=3, C_B=2.5, b_g=0.4, z=1  (driven)", 3.0, 2.5, 0.4, 1.0),
    ("dD=4, C_B=2.5, b_g=0.4, z=1  (driven)", 4.0, 2.5, 0.4, 1.0),
    ("dD=5, C_B=2.5, b_g=0.4, z=1  (driven)", 5.0, 2.5, 0.4, 1.0),
    ("dD=5, C_B=2.5, b_g=0.4, z=10 (steady)", 5.0, 2.5, 0.4, 10.0),
    ("dD=6, C_B=2.5, b_g=0.4, z=1  (driven)", 6.0, 2.5, 0.4, 1.0),
]:
    print(f"  {desc}: sigma_h >= {sigma_h_universal_3D(375.0, 0.1, CB, bg, z, dD):.2f}")

U_rad_TeV_eff = (0.26 * (1.0 + 0.1)**(-1.5) + 0.50 * (1.0 + 1.7)**(-1.5) + 1.0 * (1.0 + 15.0)**(-1.5)) * EV_ERG
print(f"\nVERITAS TeV IC bound (U_rad,eff={U_rad_TeV_eff/EV_ERG:.3f} eV/cm^3): B_rad >= {np.sqrt(8*np.pi*U_rad_TeV_eff*0.1/8.6e-3)*1e3:.3f} mG (p=1.5), {np.sqrt(8*np.pi*U_rad_TeV_eff*10.0/8.6e-3)*1e3:.3f} mG (p=2.5)")
D_maj = 0.02
L_maj_avg = 1.5e36
print(f"Quiescent floor check: D_maj * L_iso,maj = {D_maj*L_maj_avg:.2e} erg/s = {D_maj*L_maj_avg/L_Q160:.2f} * L_quies(>160 MeV)")


# ==============================================================================
# 2. PILLAR 2: STRICTLY MAXWELL-CONSISTENT 3D POTENTIALS & EXACT 2-FLUID RDKI
# ==============================================================================
def eval_fields_maxwell(r, tau, params, eta_val=None, F_val=None):
    """
    Strictly Maxwell-consistent 3D electromagnetic fields derived from smooth
    electromagnetic potentials (Phi(r,tau), A(r,tau)):
      A_x = 0,  A_y = b_g * x
      A_z = -delta * lncosh(eta/delta) * [1 + (C_B - 1)*S_pl(x)]
            - F_rec(tau) * W_x(x) + psi_init(x)
      Phi = -phi_scale * eta_rec(tau) * b_g * x_sat * tanh(x/x_sat) * tanh(eta/delta)
    Satisfies div(B) = 0 AND curl(E) + dB/dtau = 0 identically everywhere.
    """
    x, y, z = r[:, 0], r[:, 1], r[:, 2]
    delta   = params['delta']
    eta_rec = params['eta_rec'] if eta_val is None else eta_val
    F_rec   = (eta_rec * tau) if F_val is None else F_val
    b_g     = params['b_g']
    A_kink  = params['A_kink']
    k_z     = params['k_z']
    g_y     = params['g_y']
    x_dump  = params['x_dump']
    w_tr    = params['w_tr']
    C_B     = params['C_B']
    B_pl0   = params.get('B_pl0', max(0.0, C_B - 0.5))
    phi_sc  = params.get('phi_scale', 1.0)
    x_sat   = params['x_sat']

    eta = y - A_kink * np.sin(k_z * z)
    u_eta = np.clip(eta / delta, -30.0, 30.0)
    th_eta = np.tanh(u_eta)
    sech2_eta = 1.0 - th_eta**2
    lc_eta = lncosh(u_eta)

    up = np.clip((x + x_dump) / w_tr, -30.0, 30.0)
    um = np.clip((x - x_dump) / w_tr, -30.0, 30.0)
    th_p, th_m = np.tanh(up), np.tanh(um)
    s2_p, s2_m = 1.0 - th_p**2, 1.0 - th_m**2
    W_x = 0.5 * (th_p - th_m)
    S_pl = 1.0 - W_x
    dW_dx = 0.5 * (s2_p - s2_m) / w_tr
    dS_dx = -dW_dx
    P_x = 0.5 * (th_p + th_m)

    Bx = -th_eta * (1.0 + (C_B - 1.0) * S_pl)
    By = delta * lc_eta * (C_B - 1.0) * dS_dx + F_rec * dW_dx - g_y * np.tanh(np.clip(x / x_dump, -30.0, 30.0)) - B_pl0 * P_x
    Bz = np.full_like(x, b_g)

    ux = np.clip(x / x_sat, -30.0, 30.0)
    th_xs = np.tanh(ux)
    s2_xs = 1.0 - th_xs**2
    Ex = phi_sc * eta_rec * b_g * s2_xs * th_eta
    Ey = phi_sc * (eta_rec * b_g * x_sat / delta) * th_xs * sech2_eta
    Ez = -Ey * (A_kink * k_z * np.cos(k_z * z)) + eta_rec * W_x

    return np.stack([Ex, Ey, Ez], axis=-1), np.stack([Bx, By, Bz], axis=-1)


def drive_eta_and_F(tau, mode, eta0):
    """Analytic reconnection rate eta_rec(tau) and exact integral F_rec(tau) = int_0^tau eta_rec(s) ds."""
    if mode == "steady":
        t0, w = 22.0, 1.5
        eta = eta0 * 0.5 * (1.0 - np.tanh((tau - t0) / w))
        F   = eta0 * 0.5 * (tau - w * (lncosh((tau - t0) / w) - lncosh(-t0 / w)))
        return float(eta), float(F)
    elif mode == "two_pulse_assumed":
        a1, m1, s1 = 0.72 * eta0, 9.0, 2.6
        a2, m2, s2 = 1.00 * eta0, 17.5, 3.8
        eta = a1 * np.exp(-0.5 * ((tau - m1) / s1)**2) + a2 * np.exp(-0.5 * ((tau - m2) / s2)**2)
        F   = (a1 * s1 * np.sqrt(0.5 * np.pi) * (special.erf((tau - m1) / (np.sqrt(2.0) * s1)) - special.erf(-m1 / (np.sqrt(2.0) * s1))) +
               a2 * s2 * np.sqrt(0.5 * np.pi) * (special.erf((tau - m2) / (np.sqrt(2.0) * s2)) - special.erf(-m2 / (np.sqrt(2.0) * s2))))
        return float(eta), float(F)
    raise ValueError(f"Unknown drive mode: {mode}")


def rhs_ll_3d(r, u, s_q, tau, params, eta_val=None, F_val=None):
    E, B = eval_fields_maxwell(r, tau, params, eta_val=eta_val, F_val=F_val)
    g = np.sqrt(np.sum(u * u, axis=-1) + 1e-18)
    bet = u / g[:, None]
    E_eff = E + np.cross(bet, B)
    Edotb = np.sum(E * bet, axis=-1)
    bp2 = np.maximum(0.0, np.sum(E_eff * E_eff, axis=-1) - Edotb * Edotb)
    du = s_q[:, None] * E_eff - (g * bp2)[:, None] * u
    return bet, du, np.sqrt(bp2), g


def make_ensemble(N, delta, x_span, g0=0.05, seed=42):
    rng = np.random.default_rng(seed)
    r0 = np.stack([rng.uniform(-x_span, x_span, N),
                   rng.uniform(-0.5 * delta, 0.5 * delta, N),
                   rng.uniform(-0.5, 0.5, N)], axis=-1)
    cth = rng.uniform(-1.0, 1.0, N)
    sth = np.sqrt(1.0 - cth**2)
    ph = rng.uniform(0.0, 2.0 * np.pi, N)
    u0 = g0 * np.stack([sth * np.cos(ph), sth * np.sin(ph), cth], axis=-1)
    return r0, u0, np.ones(N)


def run_ll_scan_case(r0, u0, s_q, params, tau_max=24.0, dt=0.025):
    r, u = r0.copy(), u0.copy()
    n_steps = int(np.ceil(tau_max / dt))
    x_thr_160 = 160.0 / EPS_RAD0_MEV
    E_tot = np.zeros(len(r))
    E_160 = np.zeros(len(r))
    g_max = np.linalg.norm(u, axis=-1)
    ec_max = np.zeros(len(r))
    for st in range(n_steps):
        tau = st * dt
        dr1, du1, bp1, g1 = rhs_ll_3d(r, u, s_q, tau, params)
        dr2, du2, _, _    = rhs_ll_3d(r + 0.5 * dt * dr1, u + 0.5 * dt * du1, s_q, tau + 0.5 * dt, params)
        dr3, du3, _, _    = rhs_ll_3d(r + 0.5 * dt * dr2, u + 0.5 * dt * du2, s_q, tau + 0.5 * dt, params)
        dr4, du4, _, _    = rhs_ll_3d(r + dt * dr3,       u + dt * du3,       s_q, tau + dt,       params)

        dE = (g1 * bp1)**2 * dt
        ec_n = bp1 * g1 * g1
        f160 = np.where(ec_n > 1e-4, syn_Phi_gt(x_thr_160 / np.maximum(ec_n, 1e-12)), 0.0)
        E_tot += dE
        E_160 += dE * f160
        g_max = np.maximum(g_max, g1)
        ec_max = np.maximum(ec_max, ec_n * EPS_RAD0_MEV)

        r += (dt / 6.0) * (dr1 + 2.0 * dr2 + 2.0 * dr3 + dr4)
        u += (dt / 6.0) * (du1 + 2.0 * du2 + 2.0 * du3 + du4)
    return dict(
        E_tot=float(np.sum(E_tot)),
        E_160=float(np.sum(E_160)),
        f_160=float(np.sum(E_160) / max(np.sum(E_tot), 1e-30)),
        g99=float(np.percentile(g_max, 99)),
        ec99=float(np.percentile(ec_max, 99)),
    )


def cheb_diff_full(M):
    """Chebyshev-Gauss-Lobatto nodes x in [-1, 1] (descending) and differentiation matrix D."""
    k = np.arange(M + 1)
    x = np.cos(np.pi * k / M)
    c = np.ones(M + 1)
    c[0] = 2.0; c[-1] = 2.0
    c = c * ((-1.0) ** k)
    X = np.tile(x[:, None], (1, M + 1))
    dX = X - X.T
    D = np.outer(c, 1.0 / c) / (dX + np.eye(M + 1))
    D = D - np.diag(np.sum(D, axis=1))
    return x, D


def solve_rdki_2fluid_b0(kz_d, beta_d, T_over_mc2=1e9, Gamma=4.0/3.0, N=28, L=6.0):
    """
    Exact 9-variable Chebyshev spectral solution of the Zenitani & Hoshino (2007 App. B)
    relativistic two-fluid Harris-sheet RDKI linear eigenvalue problem at b_g = 0 (k_x = 0).
    Uses relative density variables D~_+/- = D_+/- / sech^2(y/delta) to remove all 1/f
    singularities and exact RDKI parity on y in (0, L] (half of 2N-point CGL grid on [-L, L]).
    Returns exact linear growth rate tau_c * gamma_{KI,0} (in units of c/delta).
    """
    M = 2 * N - 1
    x, D_full = cheb_diff_full(M)
    D_full = D_full / L
    z = L * x[:N]
    Dp = D_full[:N, :N] + D_full[:N, N:][:, ::-1]
    Dm = D_full[:N, :N] - D_full[:N, N:][:, ::-1]
    F = np.tanh(z)
    f = 1.0 / np.cosh(z)**2

    gam = 1.0 / np.sqrt(1.0 - beta_d**2)
    gam2 = gam**2
    G_fac = Gamma / (Gamma - 1.0)
    inv_enth = 1.0 / ((0.0 if T_over_mc2 > 1e6 else 1.0 / T_over_mc2) + G_fac)
    A1 = 0.5
    A2 = inv_enth / (beta_d * gam2)
    A3 = 2.0 * A2
    det_inv = 1.0 / (1.0 - Gamma * A2 * beta_d**3 * gam2)

    # Decoupled b_g=0 RDKI fields: (0:bx[E], 1:ey[O], 2:iez[E], 3:D~+[O], 4:iD~-[O],
    #                               5:iVy+[O], 6:Vy-[O], 7:Vz+[E], 8:iVz-[E])
    par = [+1, -1, +1, -1, -1, -1, -1, +1, +1]
    dirichlet = {1, 7, 8}
    D1 = [Dp if p == +1 else Dm for p in par]
    I = np.eye(N); dF = np.diag(F); df = np.diag(f)
    Mat = np.zeros((9 * N, 9 * N))

    def blk(r, c):
        return slice(r * N, (r + 1) * N), slice(c * N, (c + 1) * N)

    Mat[blk(0, 2)] = -kz_d * I; Mat[blk(0, 1)] = D1[1]
    Mat[blk(1, 3)] = -A1 * df;  Mat[blk(1, 6)] = -A1 * df; Mat[blk(1, 0)] = D1[0]
    Mat[blk(2, 8)] = -A1 * df;  Mat[blk(2, 0)] = kz_d * I

    rhs_d1 = {4: -beta_d * kz_d * I, 5: -beta_d * kz_d * I, 7: -beta_d * (D1[7] - 2.0 * dF)}
    rhs_d2 = {3:  beta_d * kz_d * I, 6:  beta_d * kz_d * I, 8: -beta_d * (D1[8] - 2.0 * dF)}
    for c, m in rhs_d1.items():
        Mat[blk(3, c)] = m
    for c, m in rhs_d2.items():
        Mat[blk(4, c)] = m

    c_pv = Gamma * beta_d**2 * gam2
    rhs_v1 = {6: (beta_d * kz_d - kz_d * A2 * c_pv) * I, 3: (kz_d * A2 * Gamma) * I, 8: A3 * dF}
    rhs_v2 = {5: (-beta_d * kz_d + kz_d * A2 * c_pv) * I, 4: (-kz_d * A2 * Gamma) * I,
              1: 2.0 * A3 * (1.0 / beta_d - beta_d) * I, 7: A3 * dF}
    for c in range(9):
        if c in rhs_v1 or c in rhs_d2:
            m = np.zeros((N, N))
            if c in rhs_v1: m += rhs_v1[c]
            if c in rhs_d2: m -= (Gamma * A2 * beta_d) * rhs_d2[c]
            Mat[blk(5, c)] = det_inv * m
        if c in rhs_v2 or c in rhs_d1:
            m = np.zeros((N, N))
            if c in rhs_v2: m += rhs_v2[c]
            if c in rhs_d1: m -= (Gamma * A2 * beta_d) * rhs_d1[c]
            Mat[blk(6, c)] = det_inv * m

    op_P_p = D1[3] - 2.0 * dF
    op_P_m = D1[4] - 2.0 * dF
    Mat[blk(7, 8)] = -beta_d * kz_d * I
    Mat[blk(7, 3)] = -A2 * Gamma * op_P_p - A3 * dF
    Mat[blk(7, 6)] = A2 * c_pv * op_P_p - A3 * dF
    Mat[blk(7, 0)] = -2.0 * A3 * I

    Mat[blk(8, 7)] = beta_d * kz_d * I
    Mat[blk(8, 4)] = -A2 * Gamma * op_P_m - A3 * dF
    Mat[blk(8, 5)] = A2 * c_pv * op_P_m - A3 * dF
    Mat[blk(8, 2)] = (2.0 * A3 / beta_d) * I

    keep = np.array([var * N + j for var in range(9) for j in range(N) if not (j == 0 and var in dirichlet)])
    vals, vecs = linalg.eig(Mat[np.ix_(keep, keep)])

    best_w = 0.0
    for idx in range(len(vals)):
        w = vals[idx]
        if w.real < 1e-4 or abs(w.imag) > 1e-3:
            continue
        v_full = np.zeros(9 * N, dtype=complex)
        v_full[keep] = vecs[:, idx]
        bx = v_full[0:N].real
        n_bx = np.max(np.abs(bx))
        if n_bx < 1e-12:
            continue
        bx_n = bx / n_bx
        tv_bx = float(np.sum(np.abs(np.diff(bx_n))))
        if tv_bx < 2.5 and abs(bx_n[-1]) > 0.7 and w.real > best_w:
            best_w = float(w.real)
    return best_w


print("\n================================================================================")
print("SECTION 2 (PILLAR 2): STRICTLY MAXWELL-CONSISTENT 3D LANDAU-LIFSHITZ DYNAMICS")
print("================================================================================")
pts_chk = np.array([
    [0.0, 0.0, 0.0],
    [0.45, 0.07, 0.8],
    [5.9, 0.12, 0.7],
    [-6.05, -0.22, -1.3],
    [2.1, -0.05, 2.5],
    [8.0, 0.10, -0.4],
])
eps_fd = 1e-6
for chk_lbl, bg_c, phi_c, drv_c in [
    ("Constant drive, b_g=0.65, Phi=ON",  0.65, 1.0, None),
    ("Constant drive, b_g=0.00, Phi=ON",  0.00, 1.0, None),
    ("Constant drive, b_g=0.65, Phi=OFF", 0.65, 0.0, None),
    ("Time-varying 2-Gauss, b_g=0.50",    0.50, 1.0, "two_pulse_assumed"),
]:
    p_chk = dict(delta=0.15, eta_rec=0.15, b_g=bg_c, A_kink=0.08, k_z=4.47, g_y=0.35,
                 x_dump=6.0, w_tr=0.8, C_B=2.3, B_pl0=1.2, phi_scale=phi_c, x_sat=0.65)
    tau_c = 11.4
    def eval_at(pts_q, t_q):
        if drv_c is None:
            return eval_fields_maxwell(pts_q, t_q, p_chk)
        e_q, F_q = drive_eta_and_F(t_q, drv_c, 0.15)
        return eval_fields_maxwell(pts_q, t_q, p_chk, eta_val=e_q, F_val=F_q)

    divB = np.zeros(len(pts_chk))
    curlE = np.zeros((len(pts_chk), 3))
    for ax in range(3):
        dp = np.zeros_like(pts_chk); dp[:, ax] = eps_fd
        Ep, Bp = eval_at(pts_chk + dp, tau_c)
        Em, Bm = eval_at(pts_chk - dp, tau_c)
        dB_dax = (Bp - Bm) / (2.0 * eps_fd)
        dE_dax = (Ep - Em) / (2.0 * eps_fd)
        divB += dB_dax[:, ax]
        if ax == 0:
            curlE[:, 1] -= dE_dax[:, 2]; curlE[:, 2] += dE_dax[:, 1]
        elif ax == 1:
            curlE[:, 0] += dE_dax[:, 2]; curlE[:, 2] -= dE_dax[:, 0]
        elif ax == 2:
            curlE[:, 0] -= dE_dax[:, 1]; curlE[:, 1] += dE_dax[:, 0]
    _, Btp = eval_at(pts_chk, tau_c + eps_fd)
    _, Btm = eval_at(pts_chk, tau_c - eps_fd)
    dB_dt = (Btp - Btm) / (2.0 * eps_fd)
    far_res = np.max(np.abs(curlE + dB_dt))
    div_res = np.max(np.abs(divB))
    assert div_res < 1e-8 and far_res < 1e-8, f"Maxwell violation in {chk_lbl}: div={div_res}, far={far_res}"
    print(f"  Maxwell check [{chk_lbl:32s}]: max|div B|={div_res:.2e}, max|curl E + dB/dtau|={far_res:.2e} (|dB/dtau|={np.max(np.abs(dB_dt)):.2e})")

p_cp = dict(delta=0.15, eta_rec=0.15, b_g=0.5, A_kink=0.0, k_z=0.0, g_y=0.35, x_dump=8.0, w_tr=1.0, C_B=2.3, B_pl0=1.2, phi_scale=1.0, x_sat=0.65)
rp = np.array([[1.7, 0.08, 0.9]]); up = np.array([[0.4, 0.1, 0.8]])
rm = np.array([[1.7, -0.08, -0.9]]); um = np.array([[0.4, -0.1, -0.8]])
_, dup, bpp, _ = rhs_ll_3d(rp, up, np.array([1.0]), 5.0, p_cp)
_, dum, bpm, _ = rhs_ll_3d(rm, um, np.array([-1.0]), 5.0, p_cp)
assert abs(bpp[0] - bpm[0]) < 1e-14 and np.max(np.abs(dup[0] - np.array([dum[0, 0], -dum[0, 1], -dum[0, 2]]))) < 1e-14
print("  Verified: exact e+/e- charge-conjugation symmetry with exhaust potential Phi (<1e-14).")

print("\nTheorem 2.1 Verification: Two-Branch Guide-Field Ejection with Maxwell-Consistent Exhaust E_y = v_x b_g sech^2(y/delta)")
def u_eq_maxwell(bg, vx, lam_rad):
    c, s = np.cos(lam_rad), np.sin(lam_rad)
    if abs(vx * bg) < 1e-12:
        return -bg * np.tan(lam_rad)
    disc = c * c + 4.0 * vx * bg * bg * (vx - s)
    return (-c + np.sqrt(disc)) / (2.0 * vx * bg)


def sin_lam_ej_maxwell(bg, vx):
    if vx <= 0.5 / np.sqrt(1.0 + bg**2):
        return 1.0 / np.sqrt(1.0 + bg**2), "boundary"
    return np.sqrt(1.0 + 4.0 * vx**2 * bg**2 * (1.0 + bg**2)) - 2.0 * vx * bg**2, "saddle-node"


for bg_a in [0.5, 1.0, 1.5]:
    for vx_a in [0.0, 0.3, 0.7]:
        for lam_d in [10.0, 25.0]:
            lr = np.radians(lam_d)
            ue = u_eq_maxwell(bg_a, vx_a, lr)
            Fy_chk = vx_a * bg_a * (1.0 - ue**2) - np.cos(lr) * ue - bg_a * np.sin(lr)
            assert abs(Fy_chk) < 1e-14

delta_21 = 0.15
for v_out_21 in [0.0, 0.30, 0.70]:
    print(f"  [Exhaust speed v_x = {v_out_21:.2f}]")
    for bg in [0.25, 0.50, 0.75, 1.00, 1.50]:
        u0_21 = u_eq_maxwell(bg, v_out_21, 0.0)
        y0_21 = delta_21 * np.arctanh(u0_21)
        r_p = np.array([0.0, y0_21, 0.0])
        u_p = np.array([0.0, 0.0, 1.0])
        dt_21 = 0.005
        lam_peak = 0.0
        lam_at_exit = np.nan
        def rhs_21(rv, uv):
            th_y = np.tanh(np.clip(rv[1] / delta_21, -30.0, 30.0))
            s2_y = 1.0 - th_y**2
            E_v = np.array([0.0, v_out_21 * bg * s2_y, 0.0])
            B_v = np.array([-th_y, -0.02, bg])
            gv = np.sqrt(np.dot(uv, uv) + 1e-18)
            bv = uv / gv
            return bv, E_v + np.cross(bv, B_v)
        for st in range(20000):
            dr1, du1 = rhs_21(r_p, u_p)
            dr2, du2 = rhs_21(r_p + 0.5 * dt_21 * dr1, u_p + 0.5 * dt_21 * du1)
            dr3, du3 = rhs_21(r_p + 0.5 * dt_21 * dr2, u_p + 0.5 * dt_21 * du2)
            dr4, du4 = rhs_21(r_p + dt_21 * dr3,       u_p + dt_21 * du3)
            r_p = r_p + (dt_21 / 6.0) * (dr1 + 2.0 * dr2 + 2.0 * dr3 + dr4)
            u_p = u_p + (dt_21 / 6.0) * (du1 + 2.0 * du2 + 2.0 * du3 + du4)
            bv, Fv = rhs_21(r_p, u_p)
            lam_cur = float(np.degrees(np.abs(np.arctan2(bv[0], bv[2]))))
            lam_peak = max(lam_peak, lam_cur)
            if r_p[1] < -2.5 * delta_21 and Fv[1] < 0.0:
                lam_at_exit = lam_cur
                break
        sp, br = sin_lam_ej_maxwell(bg, v_out_21)
        lam_pred = float(np.degrees(np.arcsin(np.clip(sp, 0.0, 1.0))))
        lam0_deg = float(np.degrees(np.arctan(1.0 / bg)))
        lam_meas = lam_at_exit if br == "boundary" else lam_peak
        diff_deg = lam_meas - lam_pred
        print(f"    b_g={bg:4.2f} | branch={br:11s} | lam0={lam0_deg:5.2f} deg | Pred={lam_pred:5.2f} deg | Sim={lam_meas:5.2f} deg (diff={diff_deg:+5.2f} deg)")
        assert abs(diff_deg) < 2.0, f"Theorem 2.1 mismatch at vx={v_out_21}, bg={bg}: {lam_meas} vs {lam_pred}"

print("\nTheorem 2.2 Verification: 3D Drift-Kink Punch-Through K_kink = r_L(gamma) A_kink k_z^2 in Maxwell-Consistent Fields")
delta_k = 0.15
kz_d_scan = 0.67
kz_k = kz_d_scan / delta_k
N_scan = 220
r0_s, u0_s, sq_s = make_ensemble(N_scan, delta_k, x_span=0.5, g0=0.05, seed=42)
t2_res = {}
for A_over_d in [0.0, 0.05, 0.10, 0.20, 0.40, 0.70, 1.00, 1.50, 2.00]:
    A_k = A_over_d * delta_k
    p_k = dict(delta=delta_k, eta_rec=0.15, b_g=0.0, A_kink=A_k, k_z=kz_k, g_y=0.08,
               x_dump=5.0, w_tr=0.8, C_B=2.0, B_pl0=1.2, phi_scale=1.0, x_sat=0.65)
    res = run_ll_scan_case(r0_s, u0_s, sq_s, p_k, tau_max=22.0, dt=0.02)
    t2_res[A_over_d] = res
    g_kink_pred = np.inf if A_k == 0 else 1.0 / (A_k * kz_k**2)
    K_val = res['g99'] * A_k * kz_k**2
    print(f"  A/d={A_over_d:4.2f} | g_kink_pred={g_kink_pred:6.2f} | g99={res['g99']:5.2f} | K(g99)={K_val:5.2f} | Ec99={res['ec99']:5.1f} MeV | f_>160={res['f_160']:.4e}")

assert 0.85 < t2_res[0.20]['g99'] * (0.20 * delta_k) * kz_k**2 < 1.30
assert 0.90 < t2_res[0.40]['g99'] * (0.40 * delta_k) * kz_k**2 < 1.40
assert abs(t2_res[2.00]['g99'] - np.sqrt(0.15)) < 0.08
assert t2_res[0.0]['f_160'] / t2_res[2.00]['f_160'] > 500.0

# 2.3 Exact 2-Fluid RDKI Eigenvalue Benchmark, 1-Zone Tension vs PIC Thresholds, and Dense Guide-Field Scan
print("\nSection 2.3: Exact Relativistic 2-Fluid RDKI Eigenvalues (ZH07 App. B), 1-Zone Tension vs PIC Cutoffs & Dense b_g Scan")

def tension_bg_crit(alpha0, beta_d, h_half=2.0):
    """1-zone Harris midplane magnetic-tension threshold: alpha0^2 = b_g^2 / (h_half * gamma_d^2 + b_g^2)."""
    gd = 1.0 / np.sqrt(1.0 - beta_d**2)
    return float(np.sqrt(h_half) * gd * alpha0 / np.sqrt(1.0 - alpha0**2))

h_SJ1 = float(special.kn(3, 1.0) / special.kn(2, 1.0))  # 4.37041... (h_half = 2.1852)

# Benchmark exact 9-variable Chebyshev 2-fluid solver at b_g = 0 against ZH07 Fig. 20 / ZH08 Fig. 1 & Cerutti+2014 Sec. 3.2
w_zh_050 = solve_rdki_2fluid_b0(0.50, 0.30, T_over_mc2=1.0)
w_zh_067 = solve_rdki_2fluid_b0(0.67, 0.30, T_over_mc2=1.0)
w_zh_070 = solve_rdki_2fluid_b0(0.70, 0.30, T_over_mc2=1.0)
w_zh_100 = solve_rdki_2fluid_b0(1.00, 0.30, T_over_mc2=1.0)
w_zh_ur  = solve_rdki_2fluid_b0(0.67, 0.30, T_over_mc2=1e9)
w_c14_067 = solve_rdki_2fluid_b0(0.67, 0.60, T_over_mc2=1e9)

assert abs(w_zh_070 - 0.15205) < 0.002, f"ZH08 b_g=0 benchmark failed: {w_zh_070}"
assert abs(w_zh_100 - 0.19462) < 0.005, f"ZH07 k*d=1 benchmark failed: {w_zh_100}"
assert abs(w_c14_067 - 0.15136) < 0.002, f"C14 2-fluid benchmark failed: {w_c14_067}"

a0_zh_T1  = w_zh_067 / 0.67
a0_zh_UR  = w_zh_ur / 0.67
a0_c14_2F = w_c14_067 / 0.67
# Contrast with ZH07 Eq. (25) small-beta_d perturbative formula (valid ONLY for beta_d << 1, k_z*delta << 1/(4 gamma_d beta_d^2)):
gam_d_030 = 1.0 / np.sqrt(1.0 - 0.30**2)
gam_d_060 = 1.0 / np.sqrt(1.0 - 0.60**2)
a0_pert_030_UR = 0.30 * (1.0 - 4.0 * gam_d_030 * 0.30**2 * 0.67)
a0_pert_030_T1 = 0.30 * (1.0 - 5.0 * gam_d_030 * 0.30**2 * 0.67)
a0_pert_060_UR = 0.60 * (1.0 - 4.0 * gam_d_060 * 0.60**2 * 0.67)  # < 0! Breaks down!
assert a0_pert_060_UR < -0.10, "Expected ZH07 Eq.(25) breakdown at beta_d=0.60, k_z*d=0.67"

# Cerutti+2014 measured PIC growth rates at k_z*delta = 0.67 (delta/rho_0 = 2.7):
a0_c14_PIC_2D = (0.055 * 2.7) / 0.67   # 2DYZ0: gamma_KI/w0 = 0.055 -> tau_c*gamma = 0.1485
a0_c14_PIC_3D = (0.060 * 2.7) / 0.67   # 3D0:   gamma_KI/w0 = 0.060 -> tau_c*gamma = 0.1620

bg_crit_030_2F_UR = tension_bg_crit(a0_zh_UR, 0.30, 2.0)
bg_crit_030_2F_SJ = tension_bg_crit(a0_zh_T1, 0.30, 0.5 * h_SJ1)
bg_crit_030_pert  = tension_bg_crit(a0_pert_030_UR, 0.30, 2.0)
bg_crit_030_LW_UR = tension_bg_crit(0.30, 0.30, 2.0)
bg_crit_030_LW_SJ = tension_bg_crit(0.30, 0.30, 0.5 * h_SJ1)
bg_crit_060_2F    = tension_bg_crit(a0_c14_2F, 0.60, 2.0)
bg_crit_060_PIC2D = tension_bg_crit(a0_c14_PIC_2D, 0.60, 2.0)
bg_crit_060_PIC3D = tension_bg_crit(a0_c14_PIC_3D, 0.60, 2.0)

print("  Exact 2-fluid RDKI eigenvalue benchmark (b_g=0, ZH07 App. B Chebyshev solver):")
print(f"    ZH07/08 (beta_d=0.30, T=mc^2): tau_c*w_i = {w_zh_050:.4f} (k*d=0.50), {w_zh_067:.4f} (0.67), {w_zh_070:.4f} (0.70; ZH08 Fig.1: 0.153), {w_zh_100:.4f} (1.00; ZH07: 0.19)")
print(f"    ZH08-UR (beta_d=0.30, T>>mc^2, k*d=0.67): tau_c*w_i = {w_zh_ur:.4f} => alpha0_2F = {a0_zh_UR:.4f} (vs ZH07 Eq.25 small-beta_d: {a0_pert_030_UR:.4f})")
print(f"    C14     (beta_d=0.60, T>>mc^2, k*d=0.67): tau_c*w_i = {w_c14_067:.4f} => alpha0_2F = {a0_c14_2F:.4f} (matches C14 2DYZ PIC {a0_c14_PIC_2D:.4f} to {abs(a0_c14_2F-a0_c14_PIC_2D)/a0_c14_PIC_2D*100:.1f}%; C14 3D0: {a0_c14_PIC_3D:.4f}; vs broken ZH07 Eq.25: {a0_pert_060_UR:+.4f}!)")
print("  1-zone Harris midplane magnetic-tension threshold b_{g,crit} = sqrt(h_half)*gamma_d*alpha0/sqrt(1-alpha0^2) at k_z*d=0.67:")
print(f"    beta_d=0.30 (k*d=0.67): {bg_crit_030_2F_UR:.3f} (2F, T>>mc^2), {bg_crit_030_2F_SJ:.3f} (2F, SJ T=mc^2), {bg_crit_030_pert:.3f} (ZH07 Eq.25, T>>mc^2) [NOTE: long-wavelength k*d->0 limit was {bg_crit_030_LW_UR:.3f}-{bg_crit_030_LW_SJ:.3f}]")
print(f"    beta_d=0.60 (k*d=0.67): {bg_crit_060_2F:.3f} (2F, T>>mc^2), {bg_crit_060_PIC2D:.3f}-{bg_crit_060_PIC3D:.3f} (from C14 2DYZ/3D0 PIC alpha0)")
print("  Published PIC stabilization inputs (explicitly distinguished from 1-zone tension estimates):")
print("    ZH08 PIC/eigenmode (beta_d=0.30, T=mc^2): b_{g,crit} = 0.45-0.50 | C14 3D tearing-over-kink crossover: b_g ~ 0.50-0.55 | C14 2DYZ linear cutoff: b_g ~ 0.65-0.75")


def A_kink_tension_closure(bg, bg_crit, gd2, A_sat0_over_d=1.5):
    """Supercritical Landau saturation closure A_kink(b_g) = A_sat0 * gamma_KI(b_g)/gamma_KI,0
    parameterized explicitly by cutoff b_{g,crit} and b_g=0 fold-over amplitude A_sat0/delta."""
    if bg_crit <= 0.0 or A_sat0_over_d <= 0.0:
        return 0.0
    num = bg**2 * (2.0 * gd2 + bg_crit**2)
    den = bg_crit**2 * (2.0 * gd2 + bg**2)
    return A_sat0_over_d * np.sqrt(max(0.0, 1.0 - num / den))


# Dense b_g grid explicitly including b_g = 0.35, 0.45, 0.50, 0.60, 0.70!
bg_grid = [0.00, 0.10, 0.20, 0.30, 0.35, 0.40, 0.45, 0.50, 0.60, 0.65, 0.70, 0.80, 1.00, 1.30, 1.60]

# Precompute flat (A_kink=0) curves once per (phi_scale, vary_CB) to keep dense multi-cutoff scan fast & exact
flat_cache = {}
for phi_sc in [1.0, 0.0]:
    for vary_CB in [True, False]:
        flat_cache[(phi_sc, vary_CB)] = {}
        for bg in bg_grid:
            CB = (1.2 + 1.2 * np.exp(-((bg - 0.4) / 0.30)**2)) if vary_CB else 2.0
            eta_bg = 0.15 / np.sqrt(1.0 + bg**2)
            p_bg = dict(delta=delta_k, eta_rec=eta_bg, b_g=bg, A_kink=0.0, k_z=kz_k,
                        g_y=0.35, x_dump=8.0, w_tr=1.0, C_B=CB, B_pl0=max(0.5, CB - 0.5),
                        phi_scale=phi_sc, x_sat=0.65)
            flat_cache[(phi_sc, vary_CB)][bg] = run_ll_scan_case(r0_s, u0_s, sq_s, p_bg, tau_max=24.0, dt=0.025)

cutoff_models = [
    ("C1: 1-zone tension (beta_d=0.30, k*d=0.67; exact 2F/ZH07)", bg_crit_030_pert, gam_d_030**2),
    ("C2: 1-zone tension (beta_d=0.60, k*d=0.67; exact 2F C14)",  bg_crit_060_2F,   gam_d_060**2),
    ("C3: PIC input (ZH08 cutoff / C14 3D tearing crossover)",  0.500,            gam_d_060**2),
    ("C4: PIC input (C14 2DYZ complete linear RDKI cutoff)",    0.700,            gam_d_060**2),
]

scan_results = {}
print("\n  === Dense b_g Scan Across All 4 RDKI Cutoffs & Flat Baselines (k_z*delta = 0.67, A_sat0/delta = 1.5) ===")
for phi_sc, phi_tag in [(1.0, "Phi=ON"), (0.0, "Phi=OFF")]:
    flat_cb = flat_cache[(phi_sc, True)]
    flat_c2 = flat_cache[(phi_sc, False)]
    bp_flat = max(bg_grid, key=lambda b: flat_c2[b]['E_160'])
    print(f"\n  [{phi_tag}] Flat baseline (A_kink=0, fixed C_B=2.0): peak b_g={bp_flat:.2f} | E_160={flat_c2[bp_flat]['E_160']:.2f} -> {flat_c2[1.60]['E_160']:.2f} ({flat_c2[bp_flat]['E_160']/flat_c2[1.60]['E_160']:.1f}x high-b_g drop)")
    for c_lbl, bg_c, gd2 in cutoff_models:
        res_map = {}
        for bg in bg_grid:
            Ad = A_kink_tension_closure(bg, bg_c, gd2, 1.5)
            if Ad == 0.0:
                res_map[bg] = flat_cb[bg]
            else:
                CB = 1.2 + 1.2 * np.exp(-((bg - 0.4) / 0.30)**2)
                eta_bg = 0.15 / np.sqrt(1.0 + bg**2)
                p_bg = dict(delta=delta_k, eta_rec=eta_bg, b_g=bg, A_kink=Ad * delta_k, k_z=kz_k,
                            g_y=0.35, x_dump=8.0, w_tr=1.0, C_B=CB, B_pl0=max(0.5, CB - 0.5),
                            phi_scale=phi_sc, x_sat=0.65)
                res_map[bg] = run_ll_scan_case(r0_s, u0_s, sq_s, p_bg, tau_max=24.0, dt=0.025)
        bp = max(bg_grid, key=lambda b: res_map[b]['E_160'])
        win50 = [b for b in bg_grid if res_map[b]['E_160'] >= 0.5 * res_map[bp]['E_160']]
        r_pk = res_map[bp]
        scan_results[(phi_tag, c_lbl[:2])] = (bp, win50, res_map)
        print(f"    {c_lbl:56s} | b_c={bg_c:.3f} | peak b_g={bp:.2f} | E_160={r_pk['E_160']:6.2f} | f_>160={r_pk['f_160']:.3e} | Ec99={r_pk['ec99']:5.1f} MeV | >=50% win=[{min(win50):.2f},{max(win50):.2f}] | vs0={r_pk['E_160']/res_map[0.0]['E_160']:5.0f}x | vs1.6={r_pk['E_160']/res_map[1.60]['E_160']:4.1f}x")

# Verify fixed C_B=2.0 peak invariance for C1 (0.341) and C2 (0.410) at Phi=ON
for tag_fx, bg_c_fx, gd2_fx, exp_pk in [("C1-fixedCB", bg_crit_030_pert, gam_d_030**2, 0.35),
                                        ("C2-fixedCB", bg_crit_060_2F,   gam_d_060**2, 0.45)]:
    rm_fx = {}
    for bg in bg_grid:
        Ad = A_kink_tension_closure(bg, bg_c_fx, gd2_fx, 1.5)
        if Ad == 0.0:
            rm_fx[bg] = flat_cache[(1.0, False)][bg]
        else:
            eta_bg = 0.15 / np.sqrt(1.0 + bg**2)
            p_bg = dict(delta=delta_k, eta_rec=eta_bg, b_g=bg, A_kink=Ad * delta_k, k_z=kz_k,
                        g_y=0.35, x_dump=8.0, w_tr=1.0, C_B=2.0, B_pl0=1.5, phi_scale=1.0, x_sat=0.65)
            rm_fx[bg] = run_ll_scan_case(r0_s, u0_s, sq_s, p_bg, tau_max=24.0, dt=0.025)
    bp_fx = max(bg_grid, key=lambda b: rm_fx[b]['E_160'])
    assert bp_fx == exp_pk, f"Fixed-CB peak check failed for {tag_fx}: got {bp_fx} expected {exp_pk}"
print("  Verified: fixed C_B=2.0 (no compression bump) gives identical peaks (b_g=0.35 for C1, b_g=0.45 for C2).")

# Print full dense profile for Flat (C_B=2.0) and C1..C4 (b_c=0.341, 0.410, 0.500, 0.700) at Phi=ON
print("\n  Detailed Dense Scan Table (Maxwell Phi=ON, k_z*delta=0.67, A_sat0/delta=1.5):")
print(f"  {'b_g':>4s} | {'C_B':>4s} | {'eta':>5s} | {'Flat(C=2)':>9s} | {'C1(0.34)':>9s} | {'C2(0.41)':>9s} | {'C3(0.50)':>9s} | {'C4(0.70)':>9s} | {'Ec99(C1)':>8s}")
m_c1 = scan_results[("Phi=ON", "C1")][2]
m_c2 = scan_results[("Phi=ON", "C2")][2]
m_c3 = scan_results[("Phi=ON", "C3")][2]
m_c4 = scan_results[("Phi=ON", "C4")][2]
m_fl = flat_cache[(1.0, False)]
for bg in bg_grid:
    CB = 1.2 + 1.2 * np.exp(-((bg - 0.4) / 0.30)**2)
    eta_bg = 0.15 / np.sqrt(1.0 + bg**2)
    print(f"  {bg:4.2f} | {CB:4.2f} | {eta_bg:5.3f} | {m_fl[bg]['E_160']:9.2f} | {m_c1[bg]['E_160']:9.2f} | {m_c2[bg]['E_160']:9.2f} | {m_c3[bg]['E_160']:9.2f} | {m_c4[bg]['E_160']:9.2f} | {m_c1[bg]['ec99']:6.1f}MeV")

# Assertions on peak tracking across ALL cutoffs & both Phi=ON and Phi=OFF!
for phi_tag in ["Phi=ON", "Phi=OFF"]:
    assert scan_results[(phi_tag, "C1")][0] == 0.35
    assert scan_results[(phi_tag, "C2")][0] == 0.45
    assert scan_results[(phi_tag, "C3")][0] == 0.50
    assert scan_results[(phi_tag, "C4")][0] == 0.70
assert max(bg_grid, key=lambda b: flat_cache[(1.0, False)][b]['E_160']) <= 0.10
assert max(bg_grid, key=lambda b: flat_cache[(0.0, False)][b]['E_160']) <= 0.10

# Sensitivity sweep over nonlinear RDKI saturation amplitude A_sat0/delta at b_g=0 vs C1(0.35) and C3(0.50)
print(f"\n  RDKI closure sensitivity at b_g=0 (vs C1 peak E_160(0.35)={m_c1[0.35]['E_160']:.2f}, C3 peak E_160(0.50)={m_c3[0.50]['E_160']:.2f}):")
for A0_test in [0.0, 0.5, 1.0, 1.5]:
    p_a0 = dict(delta=delta_k, eta_rec=0.15, b_g=0.0, A_kink=A0_test * delta_k, k_z=kz_k,
                g_y=0.35, x_dump=8.0, w_tr=1.0, C_B=1.4 if A0_test > 0 else 2.0, B_pl0=0.9 if A0_test > 0 else 1.5,
                phi_scale=1.0, x_sat=0.65)
    r_a0 = run_ll_scan_case(r0_s, u0_s, sq_s, p_a0, tau_max=24.0, dt=0.025)
    print(f"    A_sat0/delta={A0_test:3.1f}: b_g=0 E_160={r_a0['E_160']:6.2f}, f_>160={r_a0['f_160']:.3e} | E(0.35)/E(0)={m_c1[0.35]['E_160']/max(r_a0['E_160'],1e-9):7.2f}x | E(0.50)/E(0)={m_c3[0.50]['E_160']/max(r_a0['E_160'],1e-9):7.2f}x")


# ==============================================================================
# 3. PILLAR 3: MAXWELL-CONSISTENT RETARDED LIGHT CURVES & OVERLAP-DILUTION THEOREM
# ==============================================================================
def run_maxwell_lightcurves(params, N_batches=60, N_per_batch=60, tau_max=34.0, dt=0.03,
                            n_sinphi=20, n_lam=20, n_tbins=180, wiggle_amp_deg=0.0, seed=123):
    rng = np.random.default_rng(seed)
    N_obs = n_sinphi * n_lam
    sp_c = np.linspace(-1.0 + 1.0 / n_sinphi, 1.0 - 1.0 / n_sinphi, n_sinphi)
    lam_c = np.linspace(-np.pi + np.pi / n_lam, np.pi - np.pi / n_lam, n_lam)
    SP, LM = np.meshgrid(sp_c, lam_c, indexing='ij')
    CP = np.sqrt(np.maximum(0.0, 1.0 - SP**2))
    obs_dirs = np.stack([CP * np.sin(LM), SP, CP * np.cos(LM)], axis=-1).reshape(N_obs, 3)
    obs_phi_deg = np.degrees(np.arcsin(SP.ravel()))
    obs_lam_deg = np.degrees(LM.ravel())

    N_tot = N_batches * N_per_batch
    inj_times = np.linspace(0.5, 22.0, N_batches)
    r = np.zeros((N_tot, 3))
    u = np.zeros((N_tot, 3))
    s_q = np.ones(N_tot)
    w_p = np.zeros(N_tot)
    t_inj_p = np.zeros(N_tot)

    delta = params['delta']
    x_span = 0.35 * params['x_dump']
    inv_bg_fac = 1.0 / np.sqrt(1.0 + params['b_g']**2)
    eta_eff0 = params['eta0'] * inv_bg_fac
    for b, ti in enumerate(inj_times):
        i0, i1 = b * N_per_batch, (b + 1) * N_per_batch
        eta_i, _ = drive_eta_and_F(ti, params['drive_mode'], eta_eff0)
        sq_b = np.ones(N_per_batch); sq_b[N_per_batch // 2:] = -1.0
        s_q[i0:i1] = sq_b
        w_p[i0:i1] = eta_i
        t_inj_p[i0:i1] = ti
        r[i0:i1, 0] = rng.uniform(-x_span, x_span, N_per_batch)
        r[i0:i1, 1] = rng.uniform(-0.6 * delta, 0.6 * delta, N_per_batch)
        r[i0:i1, 2] = rng.uniform(-2.0, 2.0, N_per_batch)
        g0 = rng.gamma(shape=3.0, scale=0.025, size=N_per_batch)
        cth = rng.uniform(-1.0, 1.0, N_per_batch)
        sth = np.sqrt(1.0 - cth**2)
        ph = rng.uniform(0.0, 2.0 * np.pi, N_per_batch)
        u[i0:i1] = g0[:, None] * np.stack([sth * np.cos(ph), sth * np.sin(ph), cth], axis=-1)

    t_edges = np.linspace(-6.0, tau_max + 6.0, n_tbins + 1)
    dt_bin = t_edges[1] - t_edges[0]
    t_centers = 0.5 * (t_edges[:-1] + t_edges[1:])

    lc_160_ret     = np.zeros(n_tbins * N_obs)
    lc_160_unret   = np.zeros(n_tbins * N_obs)
    lc_100_ret     = np.zeros(n_tbins * N_obs)
    lc_100_Ewt_ret = np.zeros(n_tbins * N_obs)
    L4pi_tot       = np.zeros(n_tbins)
    L4pi_100       = np.zeros(n_tbins)
    L4pi_160       = np.zeros(n_tbins)
    L4pi_100_Ewt   = np.zeros(n_tbins)

    E_ch_MeV = np.array([1.0, 10.0, 50.0, 100.0, 160.0, 300.0, 500.0])
    sky_by_E = np.zeros((len(E_ch_MeV), N_obs))

    x_thr_160 = 160.0 / EPS_RAD0_MEV
    x_thr_100 = 100.0 / EPS_RAD0_MEV
    n_steps = int(np.ceil(tau_max / dt))
    wiggle_amp = np.radians(wiggle_amp_deg)
    scale_iso = N_obs / dt_bin

    for step in range(n_steps):
        tau = step * dt
        idx_act = np.where(tau >= t_inj_p)[0]
        if idx_act.size == 0:
            continue
        ra = r[idx_act]; ua = u[idx_act]; sqa = s_q[idx_act]; wa = w_p[idx_act]
        e0, F0 = drive_eta_and_F(tau,            params['drive_mode'], eta_eff0)
        eh, Fh = drive_eta_and_F(tau + 0.5 * dt, params['drive_mode'], eta_eff0)
        e1, F1 = drive_eta_and_F(tau + dt,       params['drive_mode'], eta_eff0)

        dr1, du1, bp1, g1 = rhs_ll_3d(ra, ua, sqa, tau, params, eta_val=e0, F_val=F0)
        dr2, du2, _, _    = rhs_ll_3d(ra + 0.5 * dt * dr1, ua + 0.5 * dt * du1, sqa, tau + 0.5 * dt, params, eta_val=eh, F_val=Fh)
        dr3, du3, _, _    = rhs_ll_3d(ra + 0.5 * dt * dr2, ua + 0.5 * dt * du2, sqa, tau + 0.5 * dt, params, eta_val=eh, F_val=Fh)
        dr4, du4, _, _    = rhs_ll_3d(ra + dt * dr3,       ua + dt * du3,       sqa, tau + dt,       params, eta_val=e1, F_val=F1)

        r[idx_act] = ra + (dt / 6.0) * (dr1 + 2.0 * dr2 + 2.0 * dr3 + dr4)
        u[idx_act] = ua + (dt / 6.0) * (du1 + 2.0 * du2 + 2.0 * du3 + du4)

        dE_tot = wa * (g1 * bp1)**2 * dt
        ec_n = bp1 * g1 * g1
        ec_MeV = ec_n * EPS_RAD0_MEV
        x100 = x_thr_100 / np.maximum(ec_n, 1e-12)
        x160 = x_thr_160 / np.maximum(ec_n, 1e-12)
        f100 = np.where(ec_n > 1e-4, syn_Phi_gt(x100), 0.0)
        f160 = np.where(ec_n > 1e-4, syn_Phi_gt(x160), 0.0)
        m100 = np.where(ec_n > 1e-4, syn_M1_gt(x100), 0.0)
        dE_100 = dE_tot * f100
        dE_160 = dE_tot * f160
        dE_100_Ewt = dE_tot * ec_MeV * m100

        if wiggle_amp > 0.0:
            ang = wiggle_amp * np.sin(2.0 * np.pi * tau / 24.0)
            ca, sa = np.cos(ang), np.sin(ang)
            bx = ca * dr1[:, 0] + sa * dr1[:, 2]; by = dr1[:, 1]; bz = -sa * dr1[:, 0] + ca * dr1[:, 2]
            rx = ca * ra[:, 0]  + sa * ra[:, 2];  ry = ra[:, 1];  rz = -sa * ra[:, 0]  + ca * ra[:, 2]
        else:
            bx, by, bz = dr1[:, 0], dr1[:, 1], dr1[:, 2]
            rx, ry, rz = ra[:, 0], ra[:, 1], ra[:, 2]

        it_u = int((tau - t_edges[0]) / dt_bin)
        if 0 <= it_u < n_tbins:
            L4pi_tot[it_u]     += np.sum(dE_tot) / dt_bin
            L4pi_100[it_u]     += np.sum(dE_100) / dt_bin
            L4pi_160[it_u]     += np.sum(dE_160) / dt_bin
            L4pi_100_Ewt[it_u] += np.sum(dE_100_Ewt) / dt_bin

        isp = np.clip(((by + 1.0) * 0.5 * n_sinphi).astype(int), 0, n_sinphi - 1)
        ilam = np.clip(((np.arctan2(bx, bz) + np.pi) / (2.0 * np.pi) * n_lam).astype(int), 0, n_lam - 1)
        oid = isp * n_lam + ilam

        od = obs_dirs[oid]
        t_obs = tau - (od[:, 0] * rx + od[:, 1] * ry + od[:, 2] * rz)
        it_r = np.floor((t_obs - t_edges[0]) / dt_bin).astype(int)
        v = (it_r >= 0) & (it_r < n_tbins)

        if 0 <= it_u < n_tbins:
            lc_160_unret += np.bincount(it_u * N_obs + oid, weights=dE_160 * scale_iso, minlength=n_tbins * N_obs)
        if np.any(v):
            fr = it_r[v] * N_obs + oid[v]
            lc_160_ret     += np.bincount(fr, weights=dE_160[v] * scale_iso, minlength=n_tbins * N_obs)
            lc_100_ret     += np.bincount(fr, weights=dE_100[v] * scale_iso, minlength=n_tbins * N_obs)
            lc_100_Ewt_ret += np.bincount(fr, weights=dE_100_Ewt[v] * scale_iso, minlength=n_tbins * N_obs)

        if step % 4 == 0:
            m_ec = ec_MeV > 1e-3
            if np.any(m_ec):
                ec_e = ec_MeV[m_ec]; w_e = dE_tot[m_ec] * 4.0; oid_e = oid[m_ec]
                x_mat = E_ch_MeV[:, None] / ec_e[None, :]
                nuFnu_mat = (w_e[None, :] / NORM_F) * x_mat * syn_F(x_mat)
                for ie in range(len(E_ch_MeV)):
                    sky_by_E[ie] += np.bincount(oid_e, weights=nuFnu_mat[ie], minlength=N_obs)

    return dict(
        t=t_centers, L4pi_tot=L4pi_tot, L4pi_100=L4pi_100, L4pi_160=L4pi_160, L4pi_100_Ewt=L4pi_100_Ewt,
        lc_160_ret=lc_160_ret.reshape(n_tbins, N_obs),
        lc_160_unret=lc_160_unret.reshape(n_tbins, N_obs),
        lc_100_ret=lc_100_ret.reshape(n_tbins, N_obs),
        lc_100_Ewt_ret=lc_100_Ewt_ret.reshape(n_tbins, N_obs),
        E_ch_MeV=E_ch_MeV, sky_by_E=sky_by_E,
        obs_phi_deg=obs_phi_deg, obs_lam_deg=obs_lam_deg,
    )


def beaming_metrics(I_sky):
    tot = np.sum(I_sky)
    if tot <= 0.0:
        return dict(om50=0.5, bf=0.0, R_beam=0.0)
    N = len(I_sky); mean_I = tot / N
    s = np.sort(I_sky)[::-1]
    k50 = int(np.searchsorted(np.cumsum(s) / tot, 0.5)) + 1
    return dict(om50=k50 / N, bf=float(np.sum(I_sky[I_sky > 3.0 * mean_I]) / tot), R_beam=float(s[0] / mean_I))


def fwhm_and_doubling(t, y):
    pk = float(np.max(y))
    if pk <= 0.0:
        return 0.0, np.nan, np.nan
    dt = t[1] - t[0]
    ker = np.array([0.25, 0.5, 0.25])
    ys = np.convolve(y, ker, mode='same')
    pks = float(np.max(ys))
    above = np.where(ys >= 0.5 * pks)[0]
    fwhm = (t[above[-1]] - t[above[0]] + dt) if len(above) > 0 else dt
    td_min = np.inf
    for i in range(len(ys) - 1):
        if ys[i] >= 0.05 * pks and ys[i + 1] > 1.08 * ys[i]:
            td = dt * np.log(2.0) / np.log(ys[i + 1] / ys[i])
            if td < td_min:
                td_min = td
    return pk, float(fwhm), float(td_min)


def fit_flux_Ec_alpha(flux_t, Ewt_t):
    pk = float(np.max(flux_t))
    m = (flux_t > 0.08 * pk) & (Ewt_t > 0.0)
    if np.sum(m) < 5:
        return np.nan
    E_mean = Ewt_t[m] / flux_t[m]
    Ec_est = Emean_to_Ec_Buehler(E_mean)
    m2 = (Ec_est > 55.0) & (Ec_est < 2800.0)
    if np.sum(m2) < 5:
        return np.nan
    alpha, _ = np.polyfit(np.log(Ec_est[m2]), np.log(flux_t[m][m2]), 1)
    return float(alpha)


print("\n================================================================================")
print("SECTION 3 (PILLAR 3): MAXWELL-CONSISTENT RETARDED LIGHT CURVES & OVERLAP-DILUTION")
print("================================================================================")
B0_fid = 3.0e-3
T_rad_hr = (gamma_rad0(B0_fid) * MEC2 / (E_CGS * B0_fid) / C_LIGHT) / 3600.0
print(f"Physical scale calibration (comoving B0' = 3.0 mG): R_rad = {T_rad_hr*3600*C_LIGHT:.3e} cm, T_rad = R_rad/c = {T_rad_hr:.2f} hr")
print(f"  (Note: with bulk Doppler factor delta_D, observer timescales compress by 1/delta_D, e.g. T_rad/delta_D = {T_rad_hr/5.0:.2f} hr at delta_D=5.)")

p3_configs = [
    ("D1:  Steady drive (b_g=0.50, Phi=ON, no sway) [C14 BENCH]",   dict(delta=0.15, b_g=0.50, A_kink=0.0,   k_z=4.47, g_y=0.35, x_dump=8.0, w_tr=1.0, C_B=2.3, B_pl0=1.2, phi_scale=1.0, x_sat=0.65, eta0=0.16, drive_mode="steady"), 0.0),
    ("D1b: Steady drive (b_g=0.35, Phi=ON, no sway) [C1 PEAK]",     dict(delta=0.15, b_g=0.35, A_kink=0.0,   k_z=4.47, g_y=0.35, x_dump=8.0, w_tr=1.0, C_B=2.4, B_pl0=1.2, phi_scale=1.0, x_sat=0.65, eta0=0.16, drive_mode="steady"), 0.0),
    ("D2:  Steady drive (b_g=0.50, Phi=OFF, no sway) [PHI SENS]",   dict(delta=0.15, b_g=0.50, A_kink=0.0,   k_z=4.47, g_y=0.35, x_dump=8.0, w_tr=1.0, C_B=2.3, B_pl0=1.2, phi_scale=0.0, x_sat=0.65, eta0=0.16, drive_mode="steady"), 0.0),
    ("D3:  Steady RDKI (b_g=0.00, A/d=1.5, Phi=ON) [RDKI QUENCH]",  dict(delta=0.15, b_g=0.00, A_kink=0.225, k_z=4.47, g_y=0.35, x_dump=8.0, w_tr=1.0, C_B=1.4, B_pl0=0.8, phi_scale=1.0, x_sat=0.65, eta0=0.16, drive_mode="steady"), 0.0),
    ("A1:  Assumed 2-Gauss drive (b_g=0.50, Phi=ON, no sway)",      dict(delta=0.15, b_g=0.50, A_kink=0.0,   k_z=4.47, g_y=0.35, x_dump=8.0, w_tr=1.0, C_B=2.3, B_pl0=1.2, phi_scale=1.0, x_sat=0.65, eta0=0.16, drive_mode="two_pulse_assumed"), 0.0),
    ("A2:  Assumed 2-Gauss + 18deg sway (b_g=0.50, Phi=ON)",        dict(delta=0.15, b_g=0.50, A_kink=0.0,   k_z=4.47, g_y=0.35, x_dump=8.0, w_tr=1.0, C_B=2.3, B_pl0=1.2, phi_scale=1.0, x_sat=0.65, eta0=0.16, drive_mode="two_pulse_assumed"), 18.0),
]

p3_summary = {}
for label, p, wig in p3_configs:
    res = run_maxwell_lightcurves(p, N_batches=60, N_per_batch=60, tau_max=34.0, dt=0.03,
                                  n_sinphi=20, n_lam=20, n_tbins=180, wiggle_amp_deg=wig, seed=123)
    t_hr = res['t'] * T_rad_hr
    L4_pk, L4_fwhm, L4_td = fwhm_and_doubling(t_hr, res['L4pi_160'])
    f160 = float(np.sum(res['L4pi_160']) / max(np.sum(res['L4pi_tot']), 1e-30))
    E4pi_tot = float(np.sum(res['L4pi_160']))
    Esky_unret = float(np.mean(np.sum(res['lc_160_unret'], axis=0)))
    Esky_ret   = float(np.mean(np.sum(res['lc_160_ret'], axis=0)))
    assert abs(Esky_unret - E4pi_tot) / max(E4pi_tot, 1e-30) < 1e-10
    assert abs(Esky_ret - E4pi_tot) / max(E4pi_tot, 1e-30) < 0.01

    obs_pk_r = np.max(res['lc_160_ret'], axis=0)
    obs_pk_u = np.max(res['lc_160_unret'], axis=0)
    top15 = np.argsort(obs_pk_r)[-15:]
    fwhm_top = [fwhm_and_doubling(t_hr, res['lc_160_ret'][:, io])[1] for io in top15]
    td_top   = [fwhm_and_doubling(t_hr, res['lc_160_ret'][:, io])[2] for io in top15]
    td_top   = [v for v in td_top if np.isfinite(v)]
    fwhm_u_top = [fwhm_and_doubling(t_hr, res['lc_160_unret'][:, io])[1] for io in np.argsort(obs_pk_u)[-15:]]

    ib_r = int(np.argmax(obs_pk_r))
    p99_r = float(np.percentile(obs_pk_r, 99))
    p95_r = float(np.percentile(obs_pk_r, 95))
    p99_u = float(np.percentile(obs_pk_u, 99))
    polar_mask = np.abs(res['obs_phi_deg']) > 60.0
    off_beam_ratio = float(np.mean(obs_pk_r[polar_mask]) / max(L4_pk, 1e-30))

    alphas = [fit_flux_Ec_alpha(res['lc_100_ret'][:, io], res['lc_100_Ewt_ret'][:, io]) for io in top15]
    alphas = [a for a in alphas if np.isfinite(a)]
    a4pi = fit_flux_Ec_alpha(res['L4pi_100'], res['L4pi_100_Ewt'])

    bm_E = {int(E): beaming_metrics(res['sky_by_E'][ie]) for ie, E in enumerate(res['E_ch_MeV'])}
    p3_summary[label] = dict(f160=f160, p99_r=p99_r / max(L4_pk, 1e-30), p99_u=p99_u / max(L4_pk, 1e-30), bm_E=bm_E)

    print(f"\n--- {label} ---")
    print(f"  Global f_>160 = {f160:.4e} | FWHM_4pi = {L4_fwhm:.1f} hr, t_d,4pi = {L4_td:.1f} hr | Polar off-beam/L4pi = {off_beam_ratio:.3f}")
    print(f"  Retarded  top15: R_pk={obs_pk_r[ib_r]/L4_pk:.1f}x, R_p99={p99_r/L4_pk:.1f}x, R_p95={p95_r/L4_pk:.1f}x | med FWHM={np.median(fwhm_top):.1f} hr, med t_d={np.median(td_top) if td_top else np.nan:.1f} hr")
    print(f"  Unretarded top15: R_pk={np.max(obs_pk_u)/L4_pk:.1f}x, R_p99={p99_u/L4_pk:.1f}x | med FWHM={np.median(fwhm_u_top):.1f} hr | Ret/Unret p99 boost = {p99_r/max(p99_u,1e-30):.2f}x")
    print(f"  Sky visibility  : P(>3 L4pi)={np.mean(obs_pk_r>3*L4_pk)*100:.1f}%, P(>10 L4pi)={np.mean(obs_pk_r>10*L4_pk)*100:.1f}%, P(>20 L4pi)={np.mean(obs_pk_r>20*L4_pk)*100:.1f}%")
    print(f"  Flux-Ec slope   : alpha_obs(top15 med) = {np.median(alphas) if alphas else np.nan:.2f} (IQR {np.percentile(alphas,25) if alphas else np.nan:.2f}-{np.percentile(alphas,75) if alphas else np.nan:.2f}) vs alpha_4pi = {a4pi:.2f}")
    print("  Mehlhaff+2020(E): " + " | ".join(f"{E}MeV:Om50={bm_E[E]['om50']*100:.1f}%,bf={bm_E[E]['bf']*100:.0f}%,R={bm_E[E]['R_beam']:.1f}x" for E in [1, 10, 100, 160, 300, 500]))

    if label.startswith("D1:"):
        i95 = int(np.argsort(obs_pk_r)[int(0.95 * len(obs_pk_r))])
        L4_norm = res['L4pi_160'] / L4_pk
        Lr_pk_norm = res['lc_160_ret'][:, ib_r] / L4_pk
        Lu_pk_norm = res['lc_160_unret'][:, ib_r] / L4_pk
        L95_norm = res['lc_160_ret'][:, i95] / L4_pk
        Lpol_norm = np.mean(res['lc_160_ret'][:, polar_mask], axis=1) / L4_pk
        ker3 = np.array([0.25, 0.5, 0.25])
        L4_s   = np.convolve(L4_norm, ker3, mode='same')
        Lr_s   = np.convolve(Lr_pk_norm, ker3, mode='same')
        Lu_s   = np.convolve(Lu_pk_norm, ker3, mode='same')
        L95_s  = np.convolve(L95_norm, ker3, mode='same')
        Lpol_s = np.convolve(Lpol_norm, ker3, mode='same')
        t_pk_r = float(t_hr[int(np.argmax(Lr_s))])
        t_pk_95 = float(t_hr[int(np.argmax(L95_s))])
        t_pk_4 = float(t_hr[int(np.argmax(L4_s))])
        sample_ts = sorted(set([round(x, 1) for x in [40.0, 80.0, t_pk_r - 14.0, t_pk_r, t_pk_r + 14.0, t_pk_95, t_pk_4, 210.0, 260.0]]))
        print(f"  Time-resolved >160 MeV light curves [D1 Steady Drive, purely dynamical] (3-bin ~6h smoothed, norm to L_4pi,pk; peak obs phi={res['obs_phi_deg'][ib_r]:+.1f}d, lam={res['obs_lam_deg'][ib_r]:+.1f}d; 95th-pct phi={res['obs_phi_deg'][i95]:+.1f}d, lam={res['obs_lam_deg'][i95]:+.1f}d):")
        print(f"    {'t [hr]':>7s} | {'L_4pi':>7s} | {'L_pk(ret)':>9s} | {'L_pk(unr)':>9s} | {'L_p95(ret)':>10s} | {'L_polar':>8s}")
        seen_idx = set()
        for th_q in sample_ts:
            idx_t = int(np.argmin(np.abs(t_hr - th_q)))
            if idx_t in seen_idx:
                continue
            seen_idx.add(idx_t)
            print(f"    {t_hr[idx_t]:7.1f} | {L4_s[idx_t]:7.3f} | {Lr_s[idx_t]:9.2f} | {Lu_s[idx_t]:9.2f} | {L95_s[idx_t]:10.2f} | {Lpol_s[idx_t]:8.3f}")

bm_d1 = p3_summary[p3_configs[0][0]]['bm_E']
bm_d1b = p3_summary[p3_configs[1][0]]['bm_E']
assert bm_d1[1]['om50'] > 5.0 * bm_d1[500]['om50']
assert bm_d1b[1]['om50'] > 5.0 * bm_d1b[500]['om50']
assert bm_d1[500]['bf'] > 0.70 and bm_d1b[500]['bf'] > 0.70
assert p3_summary[p3_configs[0][0]]['f160'] / p3_summary[p3_configs[3][0]]['f160'] > 200.0

# Theorem 3.2: Macroscopic Multi-Plasmoid Overlap-Dilution Theorem (Exact Campbell Verification)
print("\nTheorem 3.2 Verification: Macroscopic Multi-Plasmoid Overlap-Dilution Theorem")
rng_mc = np.random.default_rng(777)
f_belt = 4.0
f_kb1 = 60.0
p_hit = f_belt / f_kb1
N_tr = 50000

print(f"Parameters: f_belt={f_belt:.1f}, f_kb,1={f_kb1:.1f}, p_hit=Delta_Omega_1/Omega_belt={p_hit:.4f}")
print(f"{'Regime':34s} | {'N_eff':>6s} | {'N_ov':>5s} | {'RMS_th':>7s} | {'RMS_MC':>7s} | {'R_p99':>6s} | {'P(>10)':>7s}")

for N_seg in [1, 3, 10, 30, 100]:
    hits = rng_mc.binomial(N_seg, p_hit, size=N_tr)
    R_s = hits * (f_kb1 / N_seg)
    N_ov = N_seg * p_hit
    rms_th = np.sqrt((1.0 - p_hit) / N_ov)
    rms_mc = float(np.std(R_s) / np.mean(R_s))
    assert abs(rms_mc - rms_th) / rms_th < 0.03
    print(f"Fragmented uniform (N_seg={N_seg:3d})     | {N_seg:6.1f} | {N_ov:5.2f} | {rms_th:7.3f} | {rms_mc:7.3f} | {np.percentile(R_s,99):5.1f}x | {(1/f_belt)*np.mean(R_s>10)*100:6.2f}%")

mc_uv = {}
for lbl_h, beta_P, ratio_w in [
    ("3D UV Plasmoids (b=2, L/d=1e4)",    2.0, 1e4),
    ("3D UV Plasmoids (b=2, L/d=1e6)",    2.0, 1e6),
    ("2D Burn-Cut (b=1, w_max/w_b=10)",   1.0, 10.0),
]:
    r_inv = 1.0 / ratio_w
    if beta_P == 2.0:
        I1, I2 = 1.0 - r_inv, (1.0 - r_inv**3) / 3.0
    else:
        I1, I2 = np.log(ratio_w), 1.0 - r_inv
    N_eff_th = (I1**2) / I2
    N_ov_th = N_eff_th * p_hit
    rms_uncond_th = 1.0 / np.sqrt(N_ov_th)

    M_pl = 350
    u_k = 1.0 + np.cumsum(rng_mc.exponential(1.0, size=(N_tr, M_pl)), axis=1)
    w_k = 1.0 / u_k
    L_k = np.where(w_k >= r_inv, w_k**beta_P, 0.0)
    hits_k = rng_mc.random(size=(N_tr, M_pl)) < p_hit
    L_obs = np.sum(L_k * hits_k, axis=1)
    L_sum = np.sum(L_k, axis=1)
    rms_uncond_mc = float(np.std(L_obs) / np.mean(L_obs))
    R_cond = (L_obs / np.maximum(L_sum, 1e-30)) * f_kb1
    inv_Neff_emp = float(np.mean(np.sum(L_k**2, axis=1) / np.maximum(L_sum**2, 1e-30)))
    rms_cond_th = np.sqrt(((1.0 - p_hit) / p_hit) * inv_Neff_emp)
    rms_cond_mc = float(np.std(R_cond) / np.mean(R_cond))
    assert abs(rms_uncond_mc - rms_uncond_th) / rms_uncond_th < 0.04, f"{rms_uncond_mc} vs {rms_uncond_th}"
    assert abs(rms_cond_mc - rms_cond_th) / rms_cond_th < 0.04, f"{rms_cond_mc} vs {rms_cond_th}"
    p99_c = float(np.percentile(R_cond, 99))
    P10_c = float((1.0 / f_belt) * np.mean(R_cond > 10.0))
    mc_uv[lbl_h] = (p99_c, P10_c)
    print(f"{lbl_h:34s} | {N_eff_th:6.2f} | {N_ov_th:5.2f} | {rms_uncond_th:7.3f} | {rms_uncond_mc:7.3f} | {p99_c:5.1f}x | {P10_c*100:6.2f}%  [cond RMS: {rms_cond_mc:.3f} vs {rms_cond_th:.3f}]")

assert abs(mc_uv["3D UV Plasmoids (b=2, L/d=1e4)"][0] - mc_uv["3D UV Plasmoids (b=2, L/d=1e6)"][0]) / mc_uv["3D UV Plasmoids (b=2, L/d=1e4)"][0] < 0.03

elapsed = time.time() - T0
print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY! Total verification runtime: {elapsed:.2f} s")
