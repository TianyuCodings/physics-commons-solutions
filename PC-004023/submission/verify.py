#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-004023 (PC-4023):
Physical nature of the compact persistent radio counterpart and extreme Faraday
medium of FRB 20121102A.

Uses only Python 3 stdlib, numpy, and scipy; no network access.
Reproduces every numerical result in SOLUTION.md and asserts all key claims.
"""

import math
import numpy as np
from scipy import optimize, special

# =============================================================================
# 1. PHYSICAL CONSTANTS (CGS) & PUBLISHED OBSERVABLES FOR FRB 20121102A
# =============================================================================
C_LIGHT = 2.99792458e10         # cm s^-1
E_ESU = 4.8032047e-10           # statC
M_E = 9.1093837e-28             # g
M_P = 1.6726219e-24             # g
K_B = 1.380649e-16              # erg K^-1
G_NEWTON = 6.67430e-8           # cm^3 g^-1 s^-2
SIGMA_T = 6.6524587e-25         # cm^2
M_SUN = 1.98847e33              # g
PC_CM = 3.08567758e18           # cm
MPC_CM = 1.0e6 * PC_CM          # cm
YR_S = 3.15576e7                # s
UJY_CGS = 1.0e-29               # erg s^-1 cm^-2 Hz^-1

# Host galaxy & distance (Tendulkar+17 arXiv:1701.01100; Bassa+17 arXiv:1705.07698)
Z_HOST = 0.19273
D_L = 972.0 * MPC_CM
D_A = D_L / (1.0 + Z_HOST) ** 2
M_STAR_LO = 4.0e7               # M_sun
M_STAR_HI = 7.0e7               # M_sun
SFR_HOST = 0.4                  # M_sun yr^-1 (H-alpha, Tendulkar+17)
DM_HOST_SRC_MAX = 324.0         # pc cm^-3 (rest-frame upper bound, Tendulkar+17)

# PRS continuum & 7-year L-band stability (Bhardwaj+25 arXiv:2506.23861;
# Marcote+17 arXiv:1701.01099; Chen+23 arXiv:2201.00999; Snelders+25 arXiv:2510.11352)
S_14_MEAN = 213.0               # uJy (inverse-variance weighted mean at 1.4 GHz)
DS_DT_OBS = 5.28                # uJy yr^-1 (linear regression slope, 2016-2023)
DS_DT_STAT = 2.80               # uJy yr^-1 (statistical uncertainty)
DS_DT_TOT = 3.30                # uJy yr^-1 (including RISS uncertainty ~1.7 uJy yr^-1)
ALPHA_RAD = -0.15               # S_nu ~ nu^alpha (745 MHz - 1.4 GHz)
ALPHA_RAD_ERR = 0.08
L_R_5GHZ = 7.0e38               # erg s^-1 (5 GHz nu L_nu, Bhardwaj+25 Sec. III.1.4)
L_X_UL = 3.0e41                 # erg s^-1 (Chandra 5-sigma persistent limit, Scholz+17 arXiv:1705.07824)
R_VLBI_MAX = 0.35               # pc (projected size < 0.7 pc diameter, Marcote+17)
R_SCINT_MIN = 1.0e17 / PC_CM    # pc (~0.0324 pc, Chen+23)
OFFSET_EVN_MAX = 12.0           # pc (Snelders+25)

# Multi-epoch RM evolution (Michilli+18 arXiv:1801.03965; Hilmarsson+21 arXiv:2009.12135;
# Wang+25 arXiv:2507.15790)
RM_SRC_2016 = 1.46e5            # rad m^-2 (Dec 2016, MJD ~57747)
RM_OBS_2016 = RM_SRC_2016 / (1.0 + Z_HOST) ** 2
RM_SRC_2017 = 1.33e5            # rad m^-2 (Aug 2017, MJD ~57991)
RM_SRC_2019 = 9.70e4            # rad m^-2 (Aug 2019)
RM_OBS_2023 = 30755.0           # rad m^-2 (Mar 3, 2023, MJD 60006, +/- 16)
RM_SRC_2023 = RM_OBS_2023 * (1.0 + Z_HOST) ** 2
DT_RM_1 = 2.64                  # yr (Dec 2016 -> Aug 2019, observer frame)
DT_RM_2 = 6.18                  # yr (Dec 2016 -> Mar 3, 2023, observer frame)
F_RM = RM_SRC_2023 / RM_SRC_2016

# Multi-epoch DM evolution (Snelders+25 arXiv:2510.11352; Wang+25 arXiv:2507.15790)
DDM_OBS_5YR = 25.0              # pc cm^-3 drop (late 2019 ~566 -> Aug 2025 ~541)
DDM_SRC_5YR = DDM_OBS_5YR * (1.0 + Z_HOST)
DDM_OBS_19_23 = 14.0            # pc cm^-3 (~566 -> ~552 in 2023; sensitivity range 10-18)

# Exact rest-frame specific luminosity at 1.4 GHz (obs -> 1.670 GHz rest)
L_NU_14 = 4.0 * np.pi * D_L ** 2 * (S_14_MEAN * UJY_CGS) / (1.0 + Z_HOST) ** (1.0 + ALPHA_RAD)

# Rest-frame integrated radio luminosity (0.4-22 GHz observer frame, using Bhardwaj+25 flat
# alpha=-0.15 from 0.4-10 GHz and Chen+23 high-frequency points 166/103/66 uJy at 10/15/22 GHz):
# Conservative lower-band (0.4-10 GHz obs) exact integral:
# int_{nu1}^{nu2} S_nu dnu_obs * 4 pi D_L^2 = L_rad (exact, since dnu_src = (1+z) dnu_obs and L_nu = 4pi D_L^2 S_nu / (1+z)):
def integrated_radio_lum():
    # Segment 1: 0.4 - 10 GHz obs with S(nu) = 213 uJy * (nu / 1.4 GHz)^(-0.15)
    nu1, nu2 = 0.4e9, 10.0e9
    int1_flux = S_14_MEAN * UJY_CGS * (1.4e9 ** (-ALPHA_RAD)) * (
        nu2 ** (1.0 + ALPHA_RAD) - nu1 ** (1.0 + ALPHA_RAD)
    ) / (1.0 + ALPHA_RAD)
    # Segment 2: 10 - 15 - 22 GHz obs piecewise power-law (Chen+23: 166, 103, 66 uJy)
    pts_nu = np.array([10.0e9, 15.0e9, 22.0e9])
    pts_S = np.array([166.0, 103.0, 66.0]) * UJY_CGS
    int2_flux = 0.0
    for i in range(2):
        a_seg = np.log(pts_S[i + 1] / pts_S[i]) / np.log(pts_nu[i + 1] / pts_nu[i])
        int2_flux += pts_S[i] * (pts_nu[i] ** (-a_seg)) * (
            pts_nu[i + 1] ** (1.0 + a_seg) - pts_nu[i] ** (1.0 + a_seg)
        ) / (1.0 + a_seg)
    L_04_10 = 4.0 * np.pi * D_L ** 2 * int1_flux
    L_04_22 = 4.0 * np.pi * D_L ** 2 * (int1_flux + int2_flux)
    return L_04_10, L_04_22


L_RAD_04_10, L_RAD_04_22 = integrated_radio_lum()
K_RM_CGS = E_ESU ** 3 / (2.0 * np.pi * M_E ** 2 * C_LIGHT ** 4)
K_RM_PRAC = K_RM_CGS * 1.0e4 * 1.0e-6 * PC_CM  # rad m^-2 / (pc cm^-3 uG)


def flux_slope_and_z(f_F, dt=DT_RM_2):
    """Linear secant slope (uJy/yr) for fractional retention f_F normalized to mean S_14_MEAN."""
    S_init = 2.0 * S_14_MEAN / (1.0 + f_F)
    slope = S_init * (f_F - 1.0) / dt
    z_score = (DS_DT_OBS - slope) / DS_DT_TOT
    return slope, z_score


def exact_ssa_freq_obs(R_cm, B_G, p=1.30, nu_ref_obs=0.745e9):
    """
    Solve exact spherical synchrotron self-absorption optical depth
    tau_eff = (4/3) R alpha_nu = 1 using Rybicki & Lightman (1979) Eqs. 6.36 & 6.53
    with isotropic pitch-angle averaging. Returns observer-frame nu_a in Hz.
    """
    S_ref = S_14_MEAN * (nu_ref_obs / 1.4e9) ** ALPHA_RAD
    nu_ref_src = nu_ref_obs * (1.0 + Z_HOST)
    L_nu_ref = 4.0 * np.pi * D_L ** 2 * (S_ref * UJY_CGS) / (1.0 + Z_HOST) ** (1.0 + ALPHA_RAD)

    g_j_pitch = 0.5 * np.sqrt(np.pi) * special.gamma((p + 5.0) / 4.0) / special.gamma((p + 7.0) / 4.0)
    g_a_pitch = 0.5 * np.sqrt(np.pi) * special.gamma((p + 6.0) / 4.0) / special.gamma((p + 8.0) / 4.0)
    G_j = special.gamma((3.0 * p + 19.0) / 12.0) * special.gamma((3.0 * p - 1.0) / 12.0) * g_j_pitch
    G_a = special.gamma((3.0 * p + 2.0) / 12.0) * special.gamma((3.0 * p + 22.0) / 12.0) * g_a_pitch

    def eq(log_nu_s):
        nu_s = 10.0 ** log_nu_s
        X = 3.0 * E_ESU * B_G / (2.0 * np.pi * M_E * C_LIGHT * nu_s)
        S_nu = 2.0 * M_E * nu_s ** 2 * X ** (-0.5) * (G_j / ((p + 1.0) * G_a))
        L_thin = L_nu_ref * (nu_s / nu_ref_src) ** (-(p - 1.0) / 2.0)
        L_thick = 4.0 * np.pi ** 2 * R_cm ** 2 * S_nu
        return np.log10(L_thin / L_thick)

    log_nu_a_src = optimize.brentq(eq, 6.0, 13.0)
    return (10.0 ** log_nu_a_src) / (1.0 + Z_HOST)


def equipartition_B(R_cm, L_rad=L_RAD_04_22, k_ion=0.0, nu_eff_obs=5.0e9):
    """Minimum-energy (equipartition) magnetic field (G) for sphere of radius R_cm."""
    V = (4.0 / 3.0) * np.pi * R_cm ** 3
    nu_eff_src = nu_eff_obs * (1.0 + Z_HOST)
    C_syn = (6.0 * np.pi * M_E * C_LIGHT / SIGMA_T) * np.sqrt(
        3.0 * E_ESU / (4.0 * np.pi * M_E * C_LIGHT * nu_eff_src)
    )
    B_eq = (6.0 * np.pi * (1.0 + k_ion) * L_rad * C_syn / V) ** (2.0 / 7.0)
    U_B = (B_eq ** 2 / (8.0 * np.pi)) * V
    return B_eq, U_B


def synch_cool_yr(B_G, nu_obs=10.0e9):
    """Rest-frame synchrotron cooling time (yr) at observer-frame frequency nu_obs."""
    nu_src = nu_obs * (1.0 + Z_HOST)
    gamma_c = np.sqrt(4.0 * np.pi * M_E * C_LIGHT * nu_src / (3.0 * E_ESU * B_G))
    t_s = 6.0 * np.pi * M_E * C_LIGHT / (SIGMA_T * B_G ** 2 * gamma_c)
    return t_s / YR_S


def xie_yuan_eta(mdot, delta_e=0.5):
    """Exact Table 1 piecewise radiative efficiency epsilon = L_bol/(Mdot c^2) (Xie & Yuan 2012, arXiv:1207.3113)."""
    x = mdot / 1.0e-2
    if delta_e == 0.5:
        if mdot <= 2.9e-5:
            return 1.58 * x ** 0.65
        elif mdot <= 3.3e-3:
            return 0.055 * x ** 0.076
        elif mdot <= 5.3e-3:
            return 0.17 * x ** 1.12
        return None
    elif delta_e == 0.1:
        if mdot <= 9.4e-5:
            return 0.12 * x ** 0.59
        elif mdot <= 5.0e-3:
            return 0.026 * x ** 0.27
        elif mdot <= 6.6e-3:
            return 0.50 * x ** 4.53
        return None
    raise ValueError("Unsupported delta_e")


def main():
    print("============================================================================")
    print("PC-004023 VERIFICATION SUITE")
    print("============================================================================")
    print(f"L_nu(1.4 GHz, rest) = {L_NU_14:.3e} erg s^-1 Hz^-1")
    print(f"L_rad(0.4-10 GHz)   = {L_RAD_04_10:.3e} erg s^-1")
    print(f"L_rad(0.4-22 GHz)   = {L_RAD_04_22:.3e} erg s^-1")
    print(f"RM_obs(Dec 2016)    = {RM_OBS_2016:.0f} rad m^-2  (RM_src = {RM_SRC_2016:.3e})")
    print(f"RM_obs(Mar 2023)    = {RM_OBS_2023:.0f} rad m^-2  (RM_src = {RM_SRC_2023:.3e})")
    print(f"f_RM (2016 -> 2023) = {F_RM:.4f} (fractional drop = {(1.0 - F_RM)*100:.2f}%)")
    print(f"K_RM (CGS->prac)    = {K_RM_PRAC:.6f} rad m^-2 / (pc cm^-3 uG)")
    assert abs(F_RM - 0.2997) < 0.001
    assert abs(K_RM_PRAC - 0.8119) < 0.001

    # Verify Xie & Yuan (2012) Table 1 piecewise continuity:
    assert abs(xie_yuan_eta(2.9e-5, 0.5) - 0.055 * (2.9e-3) ** 0.076) / 0.035 < 0.01
    assert abs(xie_yuan_eta(3.3e-3, 0.5) - 0.17 * (0.33) ** 1.12) / 0.05 < 0.04
    assert abs(xie_yuan_eta(9.4e-5, 0.1) - 0.026 * (9.4e-3) ** 0.27) / 0.0075 < 0.04
    assert abs(xie_yuan_eta(5.0e-3, 0.1) - 0.50 * (0.50) ** 4.53) / 0.0216 < 0.01

    # Verify pitch-angle average Gamma identity numerically:
    th = np.linspace(0.0, np.pi, 10000)
    for p_chk in [1.30, 2.50]:
        num_j = 0.5 * np.trapezoid(np.sin(th) ** ((p_chk + 3.0) / 2.0), th)
        ana_j = 0.5 * np.sqrt(np.pi) * special.gamma((p_chk + 5.0) / 4.0) / special.gamma((p_chk + 7.0) / 4.0)
        assert math.isclose(num_j, ana_j, rel_tol=1e-5)

    # -------------------------------------------------------------------------
    # THEOREM 1: SINGLE-ZONE EXPANDING MAGNETIZED SYNCHROTRON NEBULA EXCLUSION
    # -------------------------------------------------------------------------
    print("\n--- THEOREM 1: SINGLE-ZONE EXPANDING SYNCHROTRON NEBULA EXCLUSION ---")

    # Algebraic identity: generalized (alpha, delta) reduces to Margalit & Metzger (2018) at delta=1
    for a_test in [1.0, 1.3, 1.8, 2.0]:
        a_rad_eq = -(a_test - 1.0) / 2.0
        bRM_gen = 0.5 * (7.0 - 2.0 * a_rad_eq) * 1.0
        bF_gen = 0.5 * (3.0 - 9.0 * a_rad_eq + 2.0 * a_rad_eq ** 2) * 1.0
        assert math.isclose(bRM_gen, (6.0 + a_test) / 2.0, rel_tol=1e-12)
        assert math.isclose(bF_gen, (a_test ** 2 + 7.0 * a_test - 2.0) / 4.0, rel_tol=1e-12)

    slope_3sig = DS_DT_OBS - 3.0 * DS_DT_TOT
    S0_3sig = S_14_MEAN - slope_3sig * 3.5
    f_F_3sig_lb = (S0_3sig + slope_3sig * DT_RM_2) / S0_3sig
    print(f"Bhardwaj+25 3-sigma lower bound: slope >= {slope_3sig:.2f} uJy/yr -> f_F(6.18 yr) >= {f_F_3sig_lb:.4f}")
    assert abs(slope_3sig - (-4.62)) < 0.01
    assert f_F_3sig_lb > 0.87

    # [1a] Driven adiabatic MWN (age- and expansion-independent):
    r_driven_bf = (3.0 - 9.0 * ALPHA_RAD + 2.0 * ALPHA_RAD ** 2) / (7.0 - 2.0 * ALPHA_RAD)
    f_F_driven_bf = F_RM ** r_driven_bf
    sl_driven_bf, z_driven_bf = flux_slope_and_z(f_F_driven_bf)

    a_rad_p3 = ALPHA_RAD + 3.0 * ALPHA_RAD_ERR  # +0.09
    r_driven_p3 = (3.0 - 9.0 * a_rad_p3 + 2.0 * a_rad_p3 ** 2) / (7.0 - 2.0 * a_rad_p3)
    f_F_driven_p3 = F_RM ** r_driven_p3
    sl_driven_p3, z_driven_p3 = flux_slope_and_z(f_F_driven_p3)

    tau7 = np.linspace(0.0, 7.0, 2000)
    bF_13 = (1.3 ** 2 + 7.0 * 1.3 - 2.0) / 4.0
    bRM_13 = (6.0 + 1.3) / 2.0
    t0_13 = DT_RM_2 / (F_RM ** (-1.0 / bRM_13) - 1.0)
    F_curve = (1.0 + tau7 / t0_13) ** (-bF_13)
    F_curve *= S_14_MEAN / np.mean(F_curve)
    ols_slope_13 = np.cov(tau7, F_curve, bias=True)[0, 1] / np.var(tau7)
    z_ols_13 = (DS_DT_OBS - ols_slope_13) / DS_DT_TOT

    print(f"[1a] Driven adiabatic MWN (alpha_rad=-0.15): beta_F/beta_RM = {r_driven_bf:.4f}, "
          f"f_F = {f_F_driven_bf:.4f} (drop {(1-f_F_driven_bf)*100:.1f}%), slope = {sl_driven_bf:.2f} uJy/yr, Z = {z_driven_bf:.2f}sigma")
    print(f"     7-yr OLS at alpha=1.3 (t0={t0_13:.1f} yr): slope = {ols_slope_13:.2f} uJy/yr, Z = {z_ols_13:.2f}sigma")
    print(f"     At +3sigma alpha_rad=+0.09: beta_F/beta_RM = {r_driven_p3:.4f}, "
          f"f_F = {f_F_driven_p3:.4f} (drop {(1-f_F_driven_p3)*100:.1f}%), slope = {sl_driven_p3:.2f} uJy/yr, Z = {z_driven_p3:.2f}sigma")
    assert z_driven_bf > 8.8 and z_driven_p3 > 5.6

    # Joint minimum chi^2 over ALL alpha >= 0 in Margalit & Metzger (2018, delta=1):
    def chi2_mm18(alpha_inj):
        bRM = (6.0 + alpha_inj) / 2.0 if alpha_inj >= 1.0 else (4.0 + 3.0 * alpha_inj) / 2.0
        bF = (alpha_inj ** 2 + 7.0 * alpha_inj - 2.0) / 4.0
        _, zf = flux_slope_and_z(F_RM ** (bF / bRM))
        a_pred = min((1.0 - alpha_inj) / 2.0, 1.0 / 3.0)
        zs = (a_pred - ALPHA_RAD) / ALPHA_RAD_ERR
        return max(0.0, zf) ** 2 + zs ** 2

    res_mm = optimize.minimize_scalar(chi2_mm18, bounds=(0.0, 3.0), method="bounded")
    z_mm_min = np.sqrt(res_mm.fun)
    print(f"     MM18 (delta=1) global min joint tension over all alpha>=0: {z_mm_min:.2f}sigma at alpha*={res_mm.x:.3f}")
    assert z_mm_min > 6.1

    # [1b] Relic adiabatic (Shklovskii 1960, arbitrary R(t)):
    r_relic_bf = (1.0 - 2.0 * ALPHA_RAD) / 2.0
    f_F_relic_bf = F_RM ** r_relic_bf
    sl_relic_bf, z_relic_bf = flux_slope_and_z(f_F_relic_bf)
    print(f"[1b] Relic adiabatic (Shklovskii 1960): beta_F/beta_RM = {r_relic_bf:.4f}, "
          f"f_F = {f_F_relic_bf:.4f} (drop {(1-f_F_relic_bf)*100:.1f}%), slope = {sl_relic_bf:.2f} uJy/yr, Z = {z_relic_bf:.2f}sigma")
    assert z_relic_bf > 9.3

    # [1c] Continuous fixed-p decaying injection (alpha >= 1, arbitrary delta > 0) + 2D grid check:
    p_obs = 1.0 - 2.0 * ALPHA_RAD
    r_dec_min = 3.0 * (1.0 - ALPHA_RAD) / 7.0
    r_grid_min = 1.0e9
    for a_g in np.linspace(1.0, 4.0, 121):
        for d_g in np.linspace(0.05, 2.0, 80):
            mu = min(a_g - 1.0, d_g)
            kappa = min(a_g - 1.0, d_g * (p_obs - 1.0))
            bRM_g = 0.5 * (7.0 * d_g + mu)
            bF_g = kappa + 0.25 * (p_obs + 1.0) * (mu + 3.0 * d_g)
            r_grid_min = min(r_grid_min, bF_g / bRM_g)
    assert math.isclose(r_grid_min, r_dec_min, rel_tol=1e-9)

    f_F_dec_max = F_RM ** r_dec_min
    sl_dec_max, z_dec_min = flux_slope_and_z(f_F_dec_max)
    r_dec_p3 = 3.0 * (1.0 - a_rad_p3) / 7.0
    _, z_dec_p3 = flux_slope_and_z(F_RM ** r_dec_p3)

    bRM_c0 = 2.0
    bF_c0 = (3.0 * (p_obs + 1.0) - (p_obs + 5.0)) / 4.0
    f_F_c0 = F_RM ** (bF_c0 / bRM_c0)
    _, z_c0 = flux_slope_and_z(f_F_c0)
    t0_c0 = DT_RM_2 / (F_RM ** (-1.0 / bRM_c0) - 1.0)
    print(f"[1c] Continuous fixed-p decaying injection (alpha>=1, any delta>0): min beta_F/beta_RM = {r_dec_min:.4f}, "
          f"max f_F = {f_F_dec_max:.4f} (drop >={(1-f_F_dec_max)*100:.1f}%), Z >= {z_dec_min:.2f}sigma (+3sig alpha_rad: Z >= {z_dec_p3:.2f}sigma)")
    print(f"     Constant-power corner (alpha=0, delta=1): b_RM={bRM_c0:.2f}, b_F={bF_c0:.2f}, f_F={f_F_c0:.3f} (Z={z_c0:.2f}sigma), t0(2016)={t0_c0:.2f} yr")
    assert z_dec_min > 7.6 and z_dec_p3 > 6.4

    # 200,000-draw Monte Carlo joint uncertainty propagation (sigma_slope & sigma_alpha_rad):
    rng = np.random.default_rng(42)
    n_mc = 200000
    a_mc = rng.normal(ALPHA_RAD, ALPHA_RAD_ERR, n_mc)
    sl_mc = rng.normal(DS_DT_OBS, DS_DT_TOT, n_mc)

    for label, rb_mc in [
        ("Driven adiabatic MWN", (3.0 - 9.0 * a_mc + 2.0 * a_mc ** 2) / (7.0 - 2.0 * a_mc)),
        ("Relic adiabatic (Shklovskii)", (1.0 - 2.0 * a_mc) / 2.0),
        ("Decaying fixed-p (alpha>=1)", 3.0 * (1.0 - a_mc) / 7.0),
    ]:
        f_mc = F_RM ** rb_mc
        sl_p_mc = (2.0 * S_14_MEAN / (1.0 + f_mc)) * (f_mc - 1.0) / DT_RM_2
        diff = sl_mc - sl_p_mc
        z_mc = np.mean(diff) / np.std(diff)
        p_mc = np.mean(diff <= 0.0)
        print(f"     200k MC [{label}]: Z_MC = {z_mc:.2f}sigma, P(consistent) = {p_mc:.2e}")
        assert z_mc > 6.1 and p_mc == 0.0

    # [1d] Spectral regime exclusions:
    z_fast = abs(-0.50 - ALPHA_RAD) / ALPHA_RAD_ERR
    z_subm = abs(1.0 / 3.0 - ALPHA_RAD) / ALPHA_RAD_ERR
    z_ssa = abs(2.00 - ALPHA_RAD) / ALPHA_RAD_ERR
    print(f"[1d] Spectral regime exclusions: fast-cooling {z_fast:.2f}sigma, nu<nu_m {z_subm:.2f}sigma, SSA {z_ssa:.1f}sigma")
    assert z_fast > 4.3 and z_subm > 6.0 and z_ssa > 26.0

    # [1e] Multi-epoch RM power-law concavity theorem:
    ln_r1 = np.log(RM_SRC_2016 / RM_SRC_2019)
    ln_r2 = np.log(RM_SRC_2016 / RM_SRC_2023)
    obs_ln_ratio = ln_r2 / ln_r1
    concavity_bound = DT_RM_2 / DT_RM_1
    rm19_exp = RM_SRC_2016 * (F_RM ** (DT_RM_1 / DT_RM_2))
    rm19_t75 = RM_SRC_2016 * (F_RM ** (np.log(1.0 + DT_RM_1 / 7.48) / np.log(1.0 + DT_RM_2 / 7.48)))
    print(f"[1e] RM Concavity Theorem: ln(RM16/RM23)/ln(RM16/RM19) = {obs_ln_ratio:.3f} > dt2/dt1 = {concavity_bound:.3f}")
    print(f"     Fractional decay rate accelerated from {ln_r1/DT_RM_1:.3f} yr^-1 (2016-19) to {(ln_r2-ln_r1)/(DT_RM_2-DT_RM_1):.3f} yr^-1 (2019-23)")
    print(f"     Power-law Aug 2019 RM_src prediction: <= {rm19_exp:.3e} (exp) to {rm19_t75:.3e} (t0=7.5 yr), vs obs {RM_SRC_2019:.3e} (+{(1-rm19_exp/RM_SRC_2019)*100:.1f}% to +{(1-rm19_t75/RM_SRC_2019)*100:.1f}%)")
    assert obs_ln_ratio > concavity_bound

    # -------------------------------------------------------------------------
    # THEOREM 2: CO-SPATIALITY JUMP, EXACT SSA RADIUS, SCREEN PHYSICS & 2-ZONE
    # -------------------------------------------------------------------------
    print("\n--- THEOREM 2: MODEL-INDEPENDENT CO-SPATIALITY, SSA RADIUS & SCREEN PHYSICS ---")

    # [2a] Exact Rybicki & Lightman co-spatial L_nu / |RM_src| ratio:
    g_j_p = 0.5 * np.sqrt(np.pi) * special.gamma((p_obs + 5.0) / 4.0) / special.gamma((p_obs + 7.0) / 4.0)
    C_p = ((p_obs - 1.0) / (p_obs + 1.0)) * special.gamma(p_obs / 4.0 + 19.0 / 12.0) * special.gamma(p_obs / 4.0 - 1.0 / 12.0) * g_j_p * (0.5 ** (-(p_obs - 1.0) / 2.0))
    K_YLZ_pc2 = ((8.0 * np.pi ** 2 / np.sqrt(3.0)) * M_E * C_LIGHT ** 2 * C_p / 1.0e4) * PC_CM ** 2
    jump_3sig = f_F_3sig_lb / F_RM
    jump_const = 1.0 / F_RM
    S0_bf = S_14_MEAN - DS_DT_OBS * 3.5
    f_F_bf_obs = (S0_bf + DS_DT_OBS * DT_RM_2) / S0_bf
    jump_bf = f_F_bf_obs / F_RM
    print(f"[2a] Rybicki & Lightman co-spatial ratio (p={p_obs:.2f}, C(p)={C_p:.4f}):")
    print(f"     L_nu/|RM_src| = {K_YLZ_pc2:.3e} * (zeta_e/eta_B) * (R/pc)^2 * (nu/nu_m)^(-0.15)")
    print(f"     Required 2016->2023 jump in (zeta_e/eta_B)*R^2*(nu/nu_m)^(-0.15): >= {jump_3sig:.2f}x (3sigma), {jump_const:.2f}x (const flux), {jump_bf:.2f}x (best-fit)")
    assert jump_3sig > 2.9

    # [2b] Exact spherical SSA radius lower bounds & equipartition cooling ages (using L_RAD_04_22):
    def solve_R_min(nu_lim_Hz, B_mult=1.0):
        def f_root(log_R_pc):
            R_cm = (10.0 ** log_R_pc) * PC_CM
            B_eq, _ = equipartition_B(R_cm, L_rad=L_RAD_04_22, k_ion=0.0)
            return exact_ssa_freq_obs(R_cm, B_mult * B_eq, p=p_obs) - nu_lim_Hz
        return 10.0 ** optimize.brentq(f_root, -3.0, 1.0)

    R_min_745_eq = solve_R_min(0.745e9, 1.0)
    R_min_745_01 = solve_R_min(0.745e9, 0.1)
    R_min_400_eq = solve_R_min(0.400e9, 1.0)
    R_min_400_01 = solve_R_min(0.400e9, 0.1)
    print(f"[2b] Spherical SSA radius lower bounds (p={p_obs:.2f}, L_rad(0.4-22 GHz)={L_RAD_04_22:.3e} erg/s):")
    print(f"     nu_a,obs < 745 MHz -> R_PRS >= {R_min_745_eq:.4f} pc (B=B_eq), >= {R_min_745_01:.4f} pc (B=0.1 B_eq)")
    print(f"     nu_a,obs < 400 MHz -> R_PRS >= {R_min_400_eq:.4f} pc (B=B_eq), >= {R_min_400_01:.4f} pc (B=0.1 B_eq)")
    assert 0.09 < R_min_745_eq < 0.11
    assert 0.18 < R_min_400_eq < 0.21

    for R_pc in [R_min_745_eq, R_min_400_eq, R_VLBI_MAX]:
        B0, E0 = equipartition_B(R_pc * PC_CM, L_rad=L_RAD_04_22, k_ion=0.0)
        B10, E10 = equipartition_B(R_pc * PC_CM, L_rad=L_RAD_04_22, k_ion=10.0)
        tc0 = synch_cool_yr(B0, nu_obs=10.0e9)
        tc10 = synch_cool_yr(B10, nu_obs=10.0e9)
        print(f"     R={R_pc:.4f} pc: B_eq(k=0)={B0*1e3:.2f} mG (E_B={E0:.2e} erg, t_cool,10G={tc0:.1f} yr); "
              f"B_eq(k=10)={B10*1e3:.2f} mG (E_B={E10:.2e} erg, t_cool,10G={tc10:.1f} yr)")

    # [2c] Variable Faraday/DM screen differential B-field, free-free & plasma beta, and 2025 RM prediction:
    dRM_src_19_23 = RM_SRC_2019 - RM_SRC_2023
    B_diff_fid = (dRM_src_19_23 / (K_RM_PRAC * DDM_OBS_19_23 * (1.0 + Z_HOST))) * 1.0e-3
    B_diff_lo = (dRM_src_19_23 / (K_RM_PRAC * 18.0 * (1.0 + Z_HOST))) * 1.0e-3
    B_diff_hi = (dRM_src_19_23 / (K_RM_PRAC * 10.0 * (1.0 + Z_HOST))) * 1.0e-3
    B_abs_min_2016 = (RM_SRC_2016 / (K_RM_PRAC * DM_HOST_SRC_MAX)) * 1.0e-3

    nu_745_src_GHz = 0.745 * (1.0 + Z_HOST)
    L_ff_min_30 = 0.08235 * (1.0e4 ** (-1.35)) * (nu_745_src_GHz ** (-2.1)) * (DDM_SRC_5YR ** 2)
    L_ff_min_100 = 0.08235 * (1.0e4 ** (-1.35)) * (nu_745_src_GHz ** (-2.1)) * (100.0 ** 2)
    P_B_scr = (B_diff_fid * 1.0e-3) ** 2 / (8.0 * np.pi)
    beta_scr_30 = (2.0 * (DDM_SRC_5YR / L_ff_min_30) * K_B * 1.0e4) / P_B_scr
    beta_scr_100 = (2.0 * (100.0 / L_ff_min_100) * K_B * 1.0e4) / P_B_scr

    DM_scr_19_obs = DDM_OBS_19_23 / (1.0 - np.sqrt(RM_SRC_2023 / RM_SRC_2019))
    RM_obs_2025_pred = (RM_SRC_2019 / (1.0 + Z_HOST) ** 2) * ((DM_scr_19_obs - DDM_OBS_5YR) / DM_scr_19_obs) ** 2
    RM_src_2025_pred = RM_obs_2025_pred * (1.0 + Z_HOST) ** 2

    print(f"[2c] Screen diagnostics: <B_par>_Delta = {B_diff_fid:.2f} mG (range {B_diff_lo:.2f}-{B_diff_hi:.2f} mG); abs min 2016 = {B_abs_min_2016:.3f} mG")
    print(f"     Free-free (745 MHz, T_e=1e4 K): L_min(DM=29.8) = {L_ff_min_30:.3e} pc (beta_max={beta_scr_30:.3f}); "
          f"L_min(DM=100) = {L_ff_min_100:.3e} pc (beta_max={beta_scr_100:.3f})")
    print(f"     Flux-conserving screen (RM ~ DM^2): DM_screen,obs(2019) = {DM_scr_19_obs:.1f} pc cm^-3 -> "
          f"predicts RM_obs(Aug 2025) = {RM_obs_2025_pred:.0f} rad m^-2 (RM_src = {RM_src_2025_pred:.0f} rad m^-2)")
    assert beta_scr_30 < 0.40 and beta_scr_100 < 0.15

    # -------------------------------------------------------------------------
    # THEOREM 3: IMBH / LLAGN FUNDAMENTAL PLANE & ADAF/RIAF JOINT CONSTRAINTS
    # -------------------------------------------------------------------------
    print("\n--- THEOREM 3: IMBH / LLAGN FUNDAMENTAL PLANE & ADAF/RIAF CONSTRAINTS ---")

    log_LR = np.log10(L_R_5GHZ)
    log_LX_ul = np.log10(L_X_UL)
    R_X_lb = log_LR - log_LX_ul

    M_BH_rv_lo = 10.0 ** (7.45 + 1.05 * np.log10(M_STAR_LO / 1.0e11))
    M_BH_rv_hi = 10.0 ** (7.45 + 1.05 * np.log10(M_STAR_HI / 1.0e11))
    L_Halpha_host = SFR_HOST / 7.9e-42
    print(f"[3a] R_X = log(L_R/L_X) >= {R_X_lb:.3f}; host L_Halpha (Kennicutt 98) = {L_Halpha_host:.2e} erg s^-1")
    print(f"     Reines & Volonteri (2015): M_BH = {M_BH_rv_lo:.2e} - {M_BH_rv_hi:.2e} M_sun (+2sig <= {M_BH_rv_hi*10:.2e} M_sun)")

    # Five Fundamental Plane calibrations:
    logM_m03 = (log_LR - 0.60 * log_LX_ul - 7.33) / 0.78
    z_m03_40 = (log_LR - (0.60 * log_LX_ul + 0.78 * 4.0 + 7.33)) / 0.88
    z_m03_45 = (log_LR - (0.60 * log_LX_ul + 0.78 * 4.5 + 7.33)) / 0.88
    z_m03_50 = (log_LR - (0.60 * log_LX_ul + 0.78 * 5.0 + 7.33)) / 0.88
    M_m03_3sig = 10.0 ** ((log_LR - 3.0 * 0.88 - 0.60 * log_LX_ul - 7.33) / 0.78)

    sig_g19 = np.exp(-0.04)
    logM_g19 = 8.0 + 0.55 + 1.09 * (log_LR - 38.0) - 0.59 * (log_LX_ul - 40.0)
    z_g19_40 = (logM_g19 - 4.0) / sig_g19
    z_g19_45 = (logM_g19 - 4.5) / sig_g19
    z_g19_50 = (logM_g19 - 5.0) / sig_g19
    M_g19_3sig = 10.0 ** (logM_g19 - 3.0 * sig_g19)

    logM_p12 = (1.45 * log_LR - log_LX_ul - 6.07) / 0.88
    logLX_p12_45 = 1.45 * log_LR - 0.88 * 4.5 - 6.07

    L_X_b22_45 = 10.0 ** ((log_LR + 0.20 * 4.5 + 5.64) / 1.12)
    lam_b22_45 = 10.0 * L_X_b22_45 / (1.26e38 * 10.0 ** 4.5)

    print(f"     Merloni+03:  M_min(mean)={10**logM_m03:.2e}, 3sig>={M_m03_3sig:.2e} M_sun; tension at 10^4/10^4.5/10^5 = {z_m03_40:.2f}/{z_m03_45:.2f}/{z_m03_50:.2f}sigma")
    print(f"     Gultekin+19: M_min(mean)={10**logM_g19:.2e}, 3sig>={M_g19_3sig:.2e} M_sun; tension at 10^4/10^4.5/10^5 = {z_g19_40:.2f}/{z_g19_45:.2f}/{z_g19_50:.2f}sigma")
    print(f"     Plotkin+12:  M_min(mean)={10**logM_p12:.2e} M_sun; pred logL_X(10^4.5)={logLX_p12_45:.2f} (+{logLX_p12_45-log_LX_ul:.2f} dex above Chandra)")
    print(f"     Bariuan+22 (RLQ): at 10^4.5 M_sun -> L_X={L_X_b22_45:.2e} erg/s, lam_Edd(k=10)={lam_b22_45:.3f}")
    assert z_m03_45 > 3.5 and z_m03_50 > 3.0
    assert z_g19_45 > 4.2 and z_g19_50 > 3.7

    print("     Wang+24 (Bhardwaj+25) radio-loud plane Eddington audit:")
    for logM in [4.0, 4.5, 5.0]:
        L_X_w24 = 10.0 ** ((log_LR - 0.07 * logM - 5.24) / 0.82)
        L_Edd = 1.26e38 * (10.0 ** logM)
        lam10 = 10.0 * L_X_w24 / L_Edd
        lam20 = 20.0 * L_X_w24 / L_Edd
        z_riaf_w24 = (np.log10(L_X_w24) - np.log10(1.0e-3 * L_Edd)) / (0.37 / 0.82)
        print(f"       logM={logM:.1f}: L_X(W24)={L_X_w24:.2e} erg/s, lam_Edd(k=10..20)={lam10:.3f}..{lam20:.3f}, RIAF ceiling tension={z_riaf_w24:.2f}sigma")
    M_w24_riaf_mean = 10.0 ** ((log_LR - 0.82 * np.log10(1.0e-3 * 1.26e38) - 5.24) / 0.89)
    M_w24_riaf_2sig = 10.0 ** ((log_LR - 2.0 * 0.37 - 0.82 * np.log10(1.0e-3 * 1.26e38) - 5.24) / 0.89)
    print(f"     Wang+24 + RIAF (lam_Edd<=0.01, k=10): M_BH >= {M_w24_riaf_mean:.2e} (mean), >= {M_w24_riaf_2sig:.2e} M_sun (2sigma)")
    assert M_w24_riaf_mean > 2.5e5

    nu_14_src = 1.4e9 * (1.0 + Z_HOST)
    R_bk_12 = np.sqrt(C_LIGHT ** 2 * L_NU_14 / (8.0 * np.pi ** 2 * K_B * nu_14_src ** 2 * 1.0e12)) / PC_CM
    R_bk_11 = np.sqrt(C_LIGHT ** 2 * L_NU_14 / (8.0 * np.pi ** 2 * K_B * nu_14_src ** 2 * 1.0e11)) / PC_CM
    print(f"     Blandford-Konigl core radius (T_b=10^11..10^12 K): {R_bk_12:.4f} - {R_bk_11:.4f} pc")

    # [3b] Exhaustive 5D ADAF/RIAF Power-vs-Variability Pincer Scan (using conservative L_RAD_04_10):
    print(f"\n[3b] Exhaustive 5D RIAF Accretion-Flow Screen Scan (M_BH <= 10^5 M_sun, L_rad={L_RAD_04_10:.3e} erg/s):")
    mu_e = 1.18
    r_in_rs = 3.0
    summary_riaf = {}
    for s_val in [0.5, 0.4, 0.3, 0.0]:
        for t_max in [6.18, 12.36]:
            n_dm = 0
            n_pow = 0
            n_w3 = 0
            max_pr = 0.0
            min_zw = 1.0e9
            min_zm = 1.0e9
            min_zg = 1.0e9
            for logM in np.linspace(3.5, 5.0, 31):
                M_msun = 10.0 ** logM
                M = M_msun * M_SUN
                r_s = 2.0 * G_NEWTON * M / C_LIGHT ** 2
                L_Edd = 4.0 * np.pi * G_NEWTON * M * M_P * C_LIGHT / SIGMA_T
                Mdot_Edd = L_Edd / (0.1 * C_LIGHT ** 2)
                r_FRB = (G_NEWTON * M * (t_max * YR_S) ** 2) ** (1.0 / 3.0)
                r_B = 2.0 * G_NEWTON * M / (1.2e6) ** 2
                r_out = max(min(r_B, 10.0 * PC_CM), 2.0 * r_FRB)
                for alpha_v in [0.1, 0.2, 0.3, 0.5]:
                    for beta_p in [1.0, 3.0, 10.0]:
                        for eta_B in [0.1, 0.3, 1.0]:
                            pref = K_RM_CGS * 1.0e4 * eta_B * (r_FRB / (r_in_rs * r_s)) ** (1.5 * s_val) / (
                                4.0 * np.pi * mu_e * M_P * alpha_v ** 1.5 * beta_p ** 0.5
                                * (2.0 * G_NEWTON * M) ** 0.25 * r_FRB ** 1.75 * (1.75 - 1.5 * s_val)
                            )
                            Mdot_in = (RM_SRC_2016 / pref) ** (2.0 / 3.0)
                            mdot_in = Mdot_in / Mdot_Edd
                            eta_05 = xie_yuan_eta(mdot_in, delta_e=0.5)
                            if eta_05 is None:
                                continue
                            if abs(s_val - 0.5) < 1e-6:
                                dm_cm = (Mdot_in * (r_in_rs * r_s) ** (-0.5) / (
                                    4.0 * np.pi * mu_e * M_P * alpha_v * np.sqrt(2.0 * G_NEWTON * M)
                                )) * np.log(r_out / r_FRB)
                            else:
                                dm_cm = (Mdot_in * (r_in_rs * r_s) ** (-s_val) / (
                                    4.0 * np.pi * mu_e * M_P * alpha_v * np.sqrt(2.0 * G_NEWTON * M)
                                )) * (r_FRB ** (s_val - 0.5) - r_out ** (s_val - 0.5)) / (0.5 - s_val)
                            DM_src = dm_cm / PC_CM
                            if not (DDM_SRC_5YR <= DM_src <= DM_HOST_SRC_MAX):
                                continue
                            n_dm += 1
                            P_acc = Mdot_in * C_LIGHT ** 2
                            max_pr = max(max_pr, P_acc / L_RAD_04_10)
                            if P_acc >= L_RAD_04_10:
                                n_pow += 1
                            L_X_10 = eta_05 * P_acc / 10.0
                            zw = (log_LR - (0.82 * np.log10(L_X_10) + 0.07 * logM + 5.24)) / 0.37
                            zm = (log_LR - (0.60 * np.log10(L_X_10) + 0.78 * logM + 7.33)) / 0.88
                            zg = (8.0 + 0.55 + 1.09 * (log_LR - 38.0) - 0.59 * (np.log10(L_X_10) - 40.0) - logM) / sig_g19
                            min_zw = min(min_zw, zw)
                            min_zm = min(min_zm, zm)
                            min_zg = min(min_zg, zg)
                            if zw <= 3.0:
                                n_w3 += 1
            summary_riaf[(s_val, t_max)] = (n_dm, n_pow, max_pr, n_w3, min_zw, min_zm, min_zg)
            print(f"     s={s_val:.1f}, t_cross<={t_max:5.2f} yr: valid_DM={n_dm:4d}, P_acc>=L_rad: {n_pow:4d} (max={max_pr:6.2f}), "
                  f"W24<=3sig: {n_w3:3d}, min_z(W24/M03/G19)={min_zw:5.2f}/{min_zm:5.2f}/{min_zg:5.2f}")

    assert summary_riaf[(0.5, 6.18)][1] == 0
    assert summary_riaf[(0.5, 6.18)][4] > 8.8
    assert summary_riaf[(0.3, 6.18)][4] > 5.0
    assert summary_riaf[(0.3, 12.36)][4] > 5.0
    assert summary_riaf[(0.0, 6.18)][5] > 4.2
    assert summary_riaf[(0.0, 6.18)][6] > 4.8

    print("\nALL ASSERTIONS PASSED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
