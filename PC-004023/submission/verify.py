#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-004023 (PC-4023):
Physical nature of the compact persistent radio counterpart and extreme Faraday
medium of FRB 20121102A (Revision 2 — incorporating FAST ATel #17642 and ATel #17921).

Uses only Python 3 stdlib, numpy, and scipy; no network access.
Reproduces every numerical result in SOLUTION.md and asserts all key claims.
"""

import math
import numpy as np
from scipy import integrate, interpolate, optimize, special

# =============================================================================
# 1. PHYSICAL CONSTANTS (CGS) & VERIFIED OBSERVABLES FOR FRB 20121102A
# =============================================================================
C_LIGHT = 2.99792458e10         # cm s^-1
E_ESU = 4.8032047e-10           # statC
M_E = 9.1093837e-28             # g
M_P = 1.6726219e-24             # g
K_B = 1.380649e-16              # erg K^-1
G_NEWTON = 6.67430e-8           # cm^3 g^-1 s^-2
SIGMA_T = 6.6524587e-25         # cm^2
M_SUN = 1.98847e33              # g
L_SUN = 3.828e33                # erg s^-1
PC_CM = 3.08567758e18           # cm
MPC_CM = 1.0e6 * PC_CM          # cm
AU_CM = 1.495978707e13          # cm
YR_S = 3.15576e7                # s
UJY_CGS = 1.0e-29               # erg s^-1 cm^-2 Hz^-1

# Host galaxy & distance (Tendulkar+17 arXiv:1701.01100; Bassa+17 arXiv:1705.07698)
Z_HOST = 0.19273
Z1 = 1.0 + Z_HOST
Z2 = Z1 ** 2
D_L = 972.0 * MPC_CM
D_A = D_L / Z2
M_STAR_LO = 4.0e7               # M_sun (Tendulkar+17)
M_STAR_HI = 7.0e7               # M_sun (Tendulkar+17; Bassa+17: 1.3e8 M_sun)
L_HALPHA_HOST = 2.9e40          # erg s^-1 (extinction-corrected, Tendulkar+17 Sec. 4.2)
DM_HOST_OBS_MAX = 225.0         # pc cm^-3 (empirical host+local upper bound, Tendulkar+17)
DM_HOST_SRC_MAX = DM_HOST_OBS_MAX * Z1  # 268.36 pc cm^-3 (rest frame)
DM_HOST_SRC_CONS = 324.0        # pc cm^-3 (conservative sensitivity ceiling)

# PRS continuum & 7-year L-band stability (2016-2023; Bhardwaj+25 arXiv:2506.23861;
# Marcote+17 arXiv:1701.01099; Resmi+21 arXiv:2010.14334; Chen+23 arXiv:2201.00999;
# Snelders+25 arXiv:2510.11352)
S_14_MEAN = 213.0               # uJy (inverse-variance weighted mean at 1.4 GHz, +/- 4 uJy)
DS_DT_OBS = 5.28                # uJy yr^-1 (linear regression slope, 2016-2023)
DS_DT_STAT = 2.80               # uJy yr^-1 (statistical uncertainty)
DS_DT_TOT = 3.30                # uJy yr^-1 (including RISS uncertainty ~1.7 uJy yr^-1)
ALPHA_RAD = -0.15               # S_nu ~ nu^alpha (745 MHz - 1.4 GHz, Bhardwaj+25)
ALPHA_RAD_ERR = 0.08
P_OBS = 1.0 - 2.0 * ALPHA_RAD   # 1.30
L_R_5GHZ = 7.0e38               # erg s^-1 (5 GHz nu L_nu, Marcote+17; Bhardwaj+25 Sec. III.1.4)
L_X_UL_05_10 = 3.0e41           # erg s^-1 (Chandra 5-sigma 0.5-10 keV, Scholz+17 arXiv:1705.07824)
L_X_UL_C17 = 5.0e41             # erg s^-1 (earlier XMM/Chandra limit used by Marcote+17)
F_BAND_G2 = np.log(10.0 / 2.0) / np.log(10.0 / 0.5)  # 0.53724 (Gamma=2, 2-10 / 0.5-10 keV)
L_X_UL_2_10 = L_X_UL_05_10 * F_BAND_G2               # 1.61e41 erg s^-1
L_BOL_PROSP_UL = 1.5e41         # erg s^-1 (Bhardwaj+25 Sec. III.1.4 Prospector text upper limit)
L_BOL_PROSP_MED = (10.0 ** 7.01) * L_SUN             # 3.92e40 erg s^-1 (Table 3 50th pct)
L_BOL_PROSP_84 = (10.0 ** 7.27) * L_SUN              # 7.13e40 erg s^-1 (Table 3 84th pct)
R_VLBI_MAX = 0.35               # pc (projected size < 0.7 pc diameter, Marcote+17)
R_SCINT_MIN = 1.0e17 / PC_CM    # pc (~0.0324 pc, Chen+23)
OFFSET_EVN_MAX = 12.0           # pc (Snelders+25)

# Multi-epoch RM evolution (2016-2026):
# Plavin+22 (arXiv:2202.10519), Michilli+18 (arXiv:1801.03965),
# Hilmarsson+21 (arXiv:2009.12135), Feng+23 (ATel #15980) / Wang+25 (arXiv:2507.15790),
# Zhang+26a (FAST ATel #17642, 1 Feb 2026; burst MJD 61069.632513757),
# Zhang+26b (FAST ATel #17921, 23 Jul 2026; burst MJD 61239.014431797).
MJD_2016_DEC = 57747.0
MJD_2023_MAR = 60006.51262001
MJD_2026_JAN = 61069.632513757
MJD_2026_JUL = 61239.014431797

RM_OBS_2016_SEP = 126750.0      # rad m^-2 (2016 Sep 20, 1.7 GHz, Plavin+22; +/- 800)
RM_SRC_2016 = 1.46e5            # rad m^-2 (Dec 2016, MJD ~57747, Michilli+18)
RM_OBS_2016 = RM_SRC_2016 / Z2
RM_OBS_2017 = 93573.0           # rad m^-2 (Aug 2017, MJD 57991, Michilli+18/Hilmarsson+21)
RM_OBS_2018 = 70841.0           # rad m^-2 (Apr 2018, MJD 58215, Hilmarsson+21 burst 7)
RM_OBS_2019_JUL = 69400.0       # rad m^-2 (Jul 2019, MJD 58684, Hilmarsson+21 bursts 16-18)
RM_OBS_2019_AUG = 66949.0       # rad m^-2 (Aug 2019, MJD 58712, Hilmarsson+21 burst 19)
RM_SRC_2019 = 9.70e4            # rad m^-2 (late-2019 fiducial, ~68,185 obs)
RM_OBS_2019 = RM_SRC_2019 / Z2
RM_OBS_2023 = 30755.0           # rad m^-2 (Mar 3, 2023, MJD 60006.51, +/- 16, Wang+25/ATel #15980)
RM_SRC_2023 = RM_OBS_2023 * Z2
RM_OBS_2026_JAN = 23023.0       # rad m^-2 (Jan 29, 2026, MJD 61069.63, +/- 15, FAST ATel #17642)
RM_OBS_2026_JAN_ERR = 15.0
RM_SRC_2026_JAN = RM_OBS_2026_JAN * Z2
RM_OBS_2026_JUL = 35645.0       # rad m^-2 (Jul 18, 2026, MJD 61239.01, +/- 10, FAST ATel #17921)
RM_OBS_2026_JUL_ERR = 10.0
RM_SRC_2026_JUL = RM_OBS_2026_JUL * Z2

DT_RM_1 = 2.64                  # yr (Dec 2016 -> Aug 2019, observer frame)
DT_RM_2 = 6.18                  # yr (Dec 2016 -> Mar 3, 2023, contemporaneous with 2016-2023 PRS monitoring)
DT_RM_2_SRC = DT_RM_2 / Z1
DT_RM_PLAVIN = 6.45             # yr (Sep 20, 2016 -> Mar 3, 2023, observer frame)
DT_23_26A_YR = (MJD_2026_JAN - MJD_2023_MAR) / 365.25   # 2.9107 yr obs
DT_26A_26B_D = MJD_2026_JUL - MJD_2026_JAN              # 169.38 d obs
DT_26A_26B_YR = DT_26A_26B_D / 365.25                   # 0.4637 yr obs
DT_26A_26B_SRC_D = DT_26A_26B_D / Z1                    # 142.01 d src
DT_26A_26B_SRC_YR = DT_26A_26B_YR / Z1                  # 0.3888 yr src
DT_16_26A_YR = (MJD_2026_JAN - MJD_2016_DEC) / 365.25   # 9.0969 yr obs
DT_16_26B_YR = (MJD_2026_JUL - MJD_2016_DEC) / 365.25   # 9.5606 yr obs

F_RM = RM_SRC_2023 / RM_SRC_2016                        # 0.2997 (Dec 2016 -> Mar 2023)
F_RM_16_26A = RM_SRC_2026_JAN / RM_SRC_2016             # 0.2243 (Dec 2016 -> Jan 2026)
F_RM_16_26B = RM_SRC_2026_JUL / RM_SRC_2016             # 0.3473 (Dec 2016 -> Jul 2026)
F_RM_26_JUMP = RM_OBS_2026_JUL / RM_OBS_2026_JAN        # 1.5482 (Jan 2026 -> Jul 2026)

# Multi-epoch DM evolution (2019-2026):
# Wang+25 (arXiv:2507.15790), ATel #17156, Snelders+25 (arXiv:2510.11352),
# ATel #17633, ATel #17642, ATel #17921, Waxman+26 (arXiv:2608.26567).
DM_OBS_2019 = 566.0             # pc cm^-3 (2019 peak; Li+21 / Wang+25 / Snelders+25)
DM_OBS_2023 = 552.5             # pc cm^-3 (Mar 2023 Episode II mean +/- 0.11, peak 552.6, Wang+25)
DM_OBS_2025_APR = 543.5         # pc cm^-3 (Apr 14, 2025, ATel #17156)
DM_OBS_2025_AUG = 541.3         # pc cm^-3 (Aug 13, 2025, Snelders+25; ~25 drop from 2019)
DM_OBS_2026_JAN = 539.1         # pc cm^-3 (Jan 29, 2026, +/- 0.1, ATel #17642)
DM_OBS_2026_JUL = 536.9         # pc cm^-3 (Jul 18, 2026, +/- 0.1, ATel #17921)
DDM_OBS_19_23_REV1 = 14.0       # pc cm^-3 (rounded Rev-1 value used for withdrawn Aug 2025 prediction)
DDM_OBS_5YR = 25.0              # pc cm^-3 (2019 -> Aug 2025, Snelders+25)
DDM_SRC_5YR = DDM_OBS_5YR * Z1  # 29.82 pc cm^-3
DDM_OBS_19_26 = DM_OBS_2019 - DM_OBS_2026_JUL           # 29.1 pc cm^-3 (2019 -> Jul 2026)
DDM_SRC_19_26 = DDM_OBS_19_26 * Z1                      # 34.71 pc cm^-3 (rest frame)
DDM_OBS_26_JUMP = DM_OBS_2026_JUL - DM_OBS_2026_JAN     # -2.2 pc cm^-3 (Jan -> Jul 2026)
DDM_SRC_26_JUMP = DDM_OBS_26_JUMP * Z1                  # -2.624 pc cm^-3 (rest frame)

# Rest-frame specific luminosity at 1.4 GHz (obs -> 1.670 GHz rest)
L_NU_14 = 4.0 * np.pi * D_L ** 2 * (S_14_MEAN * UJY_CGS) / Z1 ** (1.0 + ALPHA_RAD)


def integrated_radio_lum():
    """Rest-frame integrated radio luminosities (0.4-10 GHz and 0.4-22 GHz observer frame)."""
    nu1, nu2 = 0.4e9, 10.0e9
    int1_flux = S_14_MEAN * UJY_CGS * (1.4e9 ** (-ALPHA_RAD)) * (
        nu2 ** (1.0 + ALPHA_RAD) - nu1 ** (1.0 + ALPHA_RAD)
    ) / (1.0 + ALPHA_RAD)
    pts_nu = np.array([10.0e9, 15.0e9, 22.0e9])
    pts_S = np.array([166.0, 103.0, 66.0]) * UJY_CGS
    int2_flux = 0.0
    for i in range(2):
        a_seg = np.log(pts_S[i + 1] / pts_S[i]) / np.log(pts_nu[i + 1] / pts_nu[i])
        int2_flux += pts_S[i] * (pts_nu[i] ** (-a_seg)) * (
            pts_nu[i + 1] ** (1.0 + a_seg) - pts_nu[i] ** (1.0 + a_seg)
        ) / (1.0 + a_seg)
    return 4.0 * np.pi * D_L ** 2 * int1_flux, 4.0 * np.pi * D_L ** 2 * (int1_flux + int2_flux)


L_RAD_04_10, L_RAD_04_22 = integrated_radio_lum()
K_RM_CGS = E_ESU ** 3 / (2.0 * np.pi * M_E ** 2 * C_LIGHT ** 4)
K_RM_PRAC = K_RM_CGS * 1.0e4 * 1.0e-6 * PC_CM  # rad m^-2 / (pc cm^-3 uG)


def flux_slope_and_z(f_F, dt=DT_RM_2):
    """Linear secant slope (uJy/yr) for fractional retention f_F normalized to mean S_14_MEAN."""
    S_init = 2.0 * S_14_MEAN / (1.0 + f_F)
    slope = S_init * (f_F - 1.0) / dt
    z_score = (DS_DT_OBS - slope) / DS_DT_TOT
    return slope, z_score


def ssa_freq_obs(R_cm, B_G, p=P_OBS, nu_ref_obs=0.745e9):
    """
    Solve spherical synchrotron self-absorption optical depth tau_eff = (4/3) R alpha_nu = 1
    using Rybicki & Lightman (1979) Eqs. 6.36 & 6.53 with isotropic pitch-angle averaging.
    Returns observer-frame nu_a in Hz.
    """
    S_ref = S_14_MEAN * (nu_ref_obs / 1.4e9) ** ALPHA_RAD
    nu_ref_src = nu_ref_obs * Z1
    L_nu_ref = 4.0 * np.pi * D_L ** 2 * (S_ref * UJY_CGS) / Z1 ** (1.0 + ALPHA_RAD)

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
    return (10.0 ** log_nu_a_src) / Z1


def equipartition_B(R_cm, L_rad=L_RAD_04_22, k_ion=0.0, nu_eff_obs=5.0e9):
    """Minimum-energy (equipartition) magnetic field (G) and U_B (erg) for sphere of radius R_cm."""
    V = (4.0 / 3.0) * np.pi * R_cm ** 3
    nu_eff_src = nu_eff_obs * Z1
    C_syn = (6.0 * np.pi * M_E * C_LIGHT / SIGMA_T) * np.sqrt(
        3.0 * E_ESU / (4.0 * np.pi * M_E * C_LIGHT * nu_eff_src)
    )
    B_eq = (6.0 * np.pi * (1.0 + k_ion) * L_rad * C_syn / V) ** (2.0 / 7.0)
    U_B = (B_eq ** 2 / (8.0 * np.pi)) * V
    return B_eq, U_B


def synch_cool_yr(B_G, nu_obs=10.0e9):
    """Rest-frame synchrotron cooling timescale (yr) at observer-frame frequency nu_obs."""
    nu_src = nu_obs * Z1
    gamma_c = np.sqrt(4.0 * np.pi * M_E * C_LIGHT * nu_src / (3.0 * E_ESU * B_G))
    t_s = 6.0 * np.pi * M_E * C_LIGHT / (SIGMA_T * B_G ** 2 * gamma_c)
    return t_s / YR_S


def xie_yuan_eta(mdot, delta_e=0.5):
    """Table 1 piecewise radiative efficiency epsilon = L_bol/(Mdot c^2) (Xie & Yuan 2012, arXiv:1207.3113)."""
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


def build_synch_F_interpolator():
    """Precompute standard synchrotron function F(x) = x int_x^inf K_{5/3}(t) dt."""
    x_grid = np.geomspace(1.0e-5, 40.0, 260)
    F_vals = np.array([x * integrate.quad(lambda t: special.kv(5.0 / 3.0, t), x, np.inf, limit=80)[0] for x in x_grid])

    def synch_F(x):
        return np.where(x < 1.0e-5, 2.149528 * (x ** (1.0 / 3.0)), np.interp(x, x_grid, F_vals, right=0.0))

    return synch_F


def main():
    print("============================================================================")
    print("PC-004023 VERIFICATION SUITE (REVISION 2 — WITH FAST ATel #17642 & #17921)")
    print("============================================================================")
    print(f"L_nu(1.4 GHz, rest) = {L_NU_14:.3e} erg s^-1 Hz^-1")
    print(f"L_rad(0.4-10 GHz)   = {L_RAD_04_10:.3e} erg s^-1")
    print(f"L_rad(0.4-22 GHz)   = {L_RAD_04_22:.3e} erg s^-1")
    print(f"RM_obs(Dec 2016)    = {RM_OBS_2016:.0f} rad m^-2  (RM_src = {RM_SRC_2016:.3e})")
    print(f"RM_obs(Mar 2023)    = {RM_OBS_2023:.0f} rad m^-2  (RM_src = {RM_SRC_2023:.3e}; f_RM = {F_RM:.4f}, drop {(1-F_RM)*100:.2f}%)")
    print(f"RM_obs(Jan 2026)    = {RM_OBS_2026_JAN:.0f} +/- {RM_OBS_2026_JAN_ERR:.0f} rad m^-2  (RM_src = {RM_SRC_2026_JAN:.3e}; ATel #17642, MJD {MJD_2026_JAN:.4f})")
    print(f"RM_obs(Jul 2026)    = {RM_OBS_2026_JUL:.0f} +/- {RM_OBS_2026_JUL_ERR:.0f} rad m^-2  (RM_src = {RM_SRC_2026_JUL:.3e}; ATel #17921, MJD {MJD_2026_JUL:.4f})")
    dRM_26_obs = RM_OBS_2026_JUL - RM_OBS_2026_JAN
    dRM_26_err = math.hypot(RM_OBS_2026_JUL_ERR, RM_OBS_2026_JAN_ERR)
    dRM_26_src = RM_SRC_2026_JUL - RM_SRC_2026_JAN
    print(f"Jan->Jul 2026 jump  = +{dRM_26_obs:.0f} +/- {dRM_26_err:.1f} rad m^-2 (+{(F_RM_26_JUMP-1)*100:.2f}%, {F_RM_26_JUMP:.4f}x; dRM_src = +{dRM_26_src:.0f})")
    print(f"                      dt_obs = {DT_26A_26B_D:.2f} d ({DT_26A_26B_YR:.4f} yr), dt_src = {DT_26A_26B_SRC_D:.2f} d ({DT_26A_26B_SRC_YR:.4f} yr)")
    print(f"                      Jul 2026 vs Mar 2023: +{RM_OBS_2026_JUL - RM_OBS_2023:.0f} rad m^-2 (+{(RM_OBS_2026_JUL/RM_OBS_2023 - 1)*100:.2f}%)")
    print(f"DM_obs(2019->Jul26) = {DM_OBS_2019:.1f} -> {DM_OBS_2026_JUL:.1f} pc cm^-3 (drop {DDM_OBS_19_26:.1f} obs, {DDM_SRC_19_26:.2f} src); Jan->Jul 2026: {DDM_OBS_26_JUMP:+.1f} obs ({DDM_SRC_26_JUMP:+.3f} src)")
    print(f"DM_host,src max     = {DM_HOST_SRC_MAX:.1f} pc cm^-3 (Tendulkar+17: 225*(1+z)); K_RM = {K_RM_PRAC:.6f}")
    assert abs(F_RM - 0.2997) < 0.001
    assert abs(F_RM_26_JUMP - 1.5482) < 0.001
    assert abs(dRM_26_obs - 12622.0) < 1e-9
    assert abs(K_RM_PRAC - 0.8119) < 0.001

    # Verify Xie & Yuan (2012) Table 1 piecewise continuity & pitch-angle Gamma identity:
    assert abs(xie_yuan_eta(2.9e-5, 0.5) - 0.055 * (2.9e-3) ** 0.076) / 0.035 < 0.01
    assert abs(xie_yuan_eta(3.3e-3, 0.5) - 0.17 * (0.33) ** 1.12) / 0.05 < 0.04
    assert abs(xie_yuan_eta(9.4e-5, 0.1) - 0.026 * (9.4e-3) ** 0.27) / 0.0075 < 0.04
    assert abs(xie_yuan_eta(5.0e-3, 0.1) - 0.50 * (0.50) ** 4.53) / 0.0216 < 0.01
    th = np.linspace(0.0, np.pi, 10000)
    for p_chk in [1.30, 2.50]:
        num_j = 0.5 * np.trapezoid(np.sin(th) ** ((p_chk + 3.0) / 2.0), th)
        ana_j = 0.5 * np.sqrt(np.pi) * special.gamma((p_chk + 5.0) / 4.0) / special.gamma((p_chk + 7.0) / 4.0)
        assert math.isclose(num_j, ana_j, rel_tol=1e-5)

    # =========================================================================
    # SECTION 1: THREE-TIER SINGLE-ZONE SYNCHROTRON NEBULA ANALYSIS (2016-2023 + 2026 ATels)
    # =========================================================================
    print("\n--- SECTION 1: THREE-TIER SINGLE-ZONE SYNCHROTRON NEBULA ANALYSIS ---")

    slope_2sig = DS_DT_OBS - 2.0 * DS_DT_TOT  # -1.32 uJy/yr
    slope_3sig = DS_DT_OBS - 3.0 * DS_DT_TOT  # -4.62 uJy/yr
    S0_3sig = S_14_MEAN - slope_3sig * 3.5
    f_F_3sig_lb = (S0_3sig + slope_3sig * DT_RM_2) / S0_3sig
    S0_bf = S_14_MEAN - DS_DT_OBS * 3.5
    f_F_bf_obs = (S0_bf + DS_DT_OBS * DT_RM_2) / S0_bf
    p_b25_lo = (1.1 ** 2 + 7.0 * 1.1 - 2.0) / 4.0
    p_b25_hi = (1.6 ** 2 + 7.0 * 1.6 - 2.0) / 4.0
    drop_b25_lo = 1.0 - (1.0 + 7.0 / 17.0) ** (-1.5)
    drop_b25_hi = 1.0 - (1.0 + 7.0 / 15.0) ** (-2.9)
    print(f"[Ref] Bhardwaj+25 Sec III.1.1 baseline (2016-2023): slope >= {slope_2sig:.2f} (2sig) / {slope_3sig:.2f} (3sig) uJy/yr -> f_F(6.18 yr) >= {f_F_3sig_lb:.4f} (3sig)")
    print(f"      MM18 decay indices for alpha=1.1..1.6: beta_F={p_b25_lo:.2f}..{p_b25_hi:.2f} (7-yr drops ~{drop_b25_lo*100:.0f}-{drop_b25_hi*100:.0f}%)")
    assert abs(slope_3sig - (-4.62)) < 0.01 and f_F_3sig_lb > 0.87

    # --- TIER 1: UNCONDITIONAL RELIC ADIABATIC EXCLUSION (ARBITRARY R(t)) ---
    r_relic_bf = (1.0 - 2.0 * ALPHA_RAD) / 2.0
    f_F_relic_bf = F_RM ** r_relic_bf
    sl_relic_bf, z_relic_bf = flux_slope_and_z(f_F_relic_bf)
    f_RM_plavin = RM_OBS_2023 / RM_OBS_2016_SEP
    f_F_relic_pl = f_RM_plavin ** r_relic_bf
    _, z_relic_pl = flux_slope_and_z(f_F_relic_pl, dt=DT_RM_PLAVIN)
    xR_t1_26_contr = F_RM_26_JUMP ** (-0.25)
    print(f"[Tier 1 - Unconditional on R(t)] Relic adiabatic (Shklovskii 1960, Edot=0, fixed eta_B, N_cold):")
    print(f"      2016-2023 flux-vs-RM: dlnF/dlnRM = p/2 = {r_relic_bf:.4f} -> f_F = {f_F_relic_bf:.4f} (drop {(1-f_F_relic_bf)*100:.1f}%), slope = {sl_relic_bf:.2f} uJy/yr, Z = {z_relic_bf:.2f}sigma")
    print(f"      Sensitivity (Plavin+22 Sep 2016 RM_obs=126750): f_RM = {f_RM_plavin:.4f}, f_F = {f_F_relic_pl:.4f}, Z = {z_relic_pl:.2f}sigma")
    print(f"      2026 independent test (ATel #17642->#17921): +54.8% RM rise violates expanding R^-4; would require contraction x_R = {xR_t1_26_contr:.4f} (-{(1-xR_t1_26_contr)*100:.1f}% in {DT_26A_26B_SRC_YR:.3f} yr src)")
    assert z_relic_bf > 9.3 and z_relic_pl > 10.0 and xR_t1_26_contr < 0.90

    # --- TIER 2: STRICTLY CONDITIONAL ON SINGLE POWER LAWS R~t^delta, Edot~t^-alpha ---
    for a_test in [1.0, 1.3, 1.8, 2.0]:
        a_rad_eq = -(a_test - 1.0) / 2.0
        assert math.isclose(0.5 * (7.0 - 2.0 * a_rad_eq), (6.0 + a_test) / 2.0, rel_tol=1e-12)
        assert math.isclose(0.5 * (3.0 - 9.0 * a_rad_eq + 2.0 * a_rad_eq ** 2), (a_test ** 2 + 7.0 * a_test - 2.0) / 4.0, rel_tol=1e-12)

    def driven_beta_ratio(alpha_rad_val):
        """Piecewise beta_F/beta_RM for generalized MM18 driven adiabatic nebula (any delta > 0):
        alpha_rad < -0.5 -> mu=delta (relic limit p/2); -0.5 <= alpha_rad <= 0 -> alpha>=1 (const N_cold);
        0 < alpha_rad <= 1/3 -> 0 <= alpha < 1 (growing N_cold ~ t^(1-alpha), denom 7 - 6*alpha_rad)."""
        a = np.asarray(alpha_rad_val, dtype=float)
        r_mid = (3.0 - 9.0 * a + 2.0 * a ** 2) / (7.0 - 2.0 * a)
        r_pos = (3.0 - 9.0 * a + 2.0 * a ** 2) / (7.0 - 6.0 * a)
        r_neg = (1.0 - 2.0 * a) / 2.0
        out = np.where(a < -0.5, r_neg, np.where(a <= 0.0, r_mid, r_pos))
        return float(out) if np.ndim(alpha_rad_val) == 0 else out

    def dec_fixedp_min_ratio(alpha_rad_val):
        """Exact min_{alpha>=1, delta>0} beta_F/beta_RM for decaying fixed-p injection:
        alpha_rad <= 0 (p >= 1) -> kappa=0 at alpha=1, ratio 3*(1-alpha_rad)/7;
        alpha_rad > 0 (p < 1)   -> kappa=delta*(p-1)<0, ratio (3-7*alpha_rad)/7."""
        a = np.asarray(alpha_rad_val, dtype=float)
        out = np.where(a <= 0.0, 3.0 * (1.0 - a) / 7.0, (3.0 - 7.0 * a) / 7.0)
        return float(out) if np.ndim(alpha_rad_val) == 0 else out

    r_driven_bf = driven_beta_ratio(ALPHA_RAD)
    f_F_driven_bf = F_RM ** r_driven_bf
    sl_driven_bf, z_driven_bf = flux_slope_and_z(f_F_driven_bf)

    a_rad_p3 = ALPHA_RAD + 3.0 * ALPHA_RAD_ERR  # +0.09 (alpha < 1, growing N_cold)
    r_driven_p3 = driven_beta_ratio(a_rad_p3)
    f_F_driven_p3 = F_RM ** r_driven_p3
    _, z_driven_p3 = flux_slope_and_z(f_F_driven_p3)

    tau7 = np.linspace(0.0, 7.0, 2000)
    bF_13 = (1.3 ** 2 + 7.0 * 1.3 - 2.0) / 4.0
    bRM_13 = (6.0 + 1.3) / 2.0
    t0_13 = DT_RM_2 / (F_RM ** (-1.0 / bRM_13) - 1.0)
    F_curve = (1.0 + tau7 / t0_13) ** (-bF_13)
    F_curve *= S_14_MEAN / np.mean(F_curve)
    ols_slope_13 = np.cov(tau7, F_curve, bias=True)[0, 1] / np.var(tau7)
    z_ols_13 = (DS_DT_OBS - ols_slope_13) / DS_DT_TOT

    # Power-law extrapolation of MM18 (alpha=1.3, t0=15.8 yr) into 2026:
    rm_mm18_26a = RM_OBS_2016 * (1.0 + DT_16_26A_YR / t0_13) ** (-bRM_13)
    rm_mm18_26b = RM_OBS_2016 * (1.0 + DT_16_26B_YR / t0_13) ** (-bRM_13)

    def chi2_mm18(alpha_inj):
        bRM = (6.0 + alpha_inj) / 2.0 if alpha_inj >= 1.0 else (4.0 + 3.0 * alpha_inj) / 2.0
        bF = (alpha_inj ** 2 + 7.0 * alpha_inj - 2.0) / 4.0
        _, zf = flux_slope_and_z(F_RM ** (bF / bRM))
        a_pred = min((1.0 - alpha_inj) / 2.0, 1.0 / 3.0)
        zs = (a_pred - ALPHA_RAD) / ALPHA_RAD_ERR
        return max(0.0, zf) ** 2 + zs ** 2

    res_mm = optimize.minimize_scalar(chi2_mm18, bounds=(0.0, 3.0), method="bounded")
    z_mm_min = np.sqrt(res_mm.fun)

    r_dec_min = dec_fixedp_min_ratio(ALPHA_RAD)
    for p_chk, a_chk in [(P_OBS, ALPHA_RAD), (1.0 - 2.0 * a_rad_p3, a_rad_p3)]:
        r_grid_min = 1.0e9
        for a_g in np.linspace(1.0, 4.0, 121):
            for d_g in np.linspace(0.05, 2.0, 80):
                mu = min(a_g - 1.0, d_g)
                kappa = min(a_g - 1.0, d_g * (p_chk - 1.0))
                bRM_g = 0.5 * (7.0 * d_g + mu)
                bF_g = kappa + 0.25 * (p_chk + 1.0) * (mu + 3.0 * d_g)
                r_grid_min = min(r_grid_min, bF_g / bRM_g)
        assert math.isclose(r_grid_min, dec_fixedp_min_ratio(a_chk), rel_tol=1e-9)

    f_F_dec_max = F_RM ** r_dec_min
    _, z_dec_min = flux_slope_and_z(f_F_dec_max)
    r_dec_p3 = dec_fixedp_min_ratio(a_rad_p3)
    _, z_dec_p3 = flux_slope_and_z(F_RM ** r_dec_p3)

    bRM_c0, bF_c0 = 2.0, (3.0 * (P_OBS + 1.0) - (P_OBS + 5.0)) / 4.0
    f_F_c0 = F_RM ** (bF_c0 / bRM_c0)
    _, z_c0 = flux_slope_and_z(f_F_c0)
    t0_c0 = DT_RM_2 / (F_RM ** (-1.0 / bRM_c0) - 1.0)

    print(f"[Tier 2 - Strictly conditional on single power laws R~t^delta, Edot~t^-alpha (2016-2023 window)]:")
    print(f"  [2a] Generalized MM18 driven adiabatic: beta_F/beta_RM = {r_driven_bf:.4f}, f_F = {f_F_driven_bf:.4f} (drop {(1-f_F_driven_bf)*100:.1f}%), slope = {sl_driven_bf:.2f} uJy/yr, Z = {z_driven_bf:.2f}sigma")
    print(f"       7-yr OLS at alpha=1.3 (t0={t0_13:.1f} yr): slope = {ols_slope_13:.2f} uJy/yr, Z = {z_ols_13:.2f}sigma")
    print(f"       At +3sig alpha_rad=+0.09: beta_F/beta_RM = {r_driven_p3:.4f}, f_F = {f_F_driven_p3:.4f}, Z = {z_driven_p3:.2f}sigma")
    print(f"       MM18 (delta=1) global min joint tension over all alpha>=0: {z_mm_min:.2f}sigma at alpha*={res_mm.x:.3f}")
    print(f"  [2b] Decaying fixed-p injection (alpha>=1, any delta>0): min beta_F/beta_RM = {r_dec_min:.4f}, max f_F = {f_F_dec_max:.4f} (drop >={(1-f_F_dec_max)*100:.1f}%), Z >= {z_dec_min:.2f}sigma (+3sig alpha_rad: Z >= {z_dec_p3:.2f}sigma)")
    print(f"       Constant-power corner (alpha=0, delta=1): b_RM={bRM_c0:.2f}, b_F={bF_c0:.2f}, f_F={f_F_c0:.3f} (Z={z_c0:.2f}sigma), t0(2016)={t0_c0:.2f} yr")
    assert z_driven_bf > 8.8 and z_driven_p3 > 5.6 and z_mm_min > 6.1 and z_dec_min > 7.6

    # 200,000-draw Monte Carlo joint uncertainty propagation:
    rng = np.random.default_rng(42)
    n_mc = 200000
    a_mc = rng.normal(ALPHA_RAD, ALPHA_RAD_ERR, n_mc)
    sl_mc = rng.normal(DS_DT_OBS, DS_DT_TOT, n_mc)
    for label, rb_mc in [
        ("Tier 1 Relic adiabatic (any R(t))", (1.0 - 2.0 * a_mc) / 2.0),
        ("Tier 2 Driven adiabatic MWN (PL)", driven_beta_ratio(a_mc)),
        ("Tier 2 Decaying fixed-p (PL, alpha>=1)", dec_fixedp_min_ratio(a_mc)),
    ]:
        f_mc = F_RM ** rb_mc
        sl_p_mc = (2.0 * S_14_MEAN / (1.0 + f_mc)) * (f_mc - 1.0) / DT_RM_2
        diff = sl_mc - sl_p_mc
        z_mc = np.mean(diff) / np.std(diff)
        p_mc = np.mean(diff <= 0.0)
        print(f"       200k MC [{label}]: Z_MC = {z_mc:.2f}sigma, P(consistent) = {p_mc:.2e}")
        assert z_mc > 6.1 and p_mc == 0.0

    # Spectral regime exclusions & Non-power-law / Non-monotonic RM evolution (2016-2026):
    z_fast = abs(-0.50 - ALPHA_RAD) / ALPHA_RAD_ERR
    z_subm = abs(1.0 / 3.0 - ALPHA_RAD) / ALPHA_RAD_ERR
    z_ssa = abs(2.00 - ALPHA_RAD) / ALPHA_RAD_ERR
    ln_r1 = np.log(RM_SRC_2016 / RM_SRC_2019)
    ln_r2 = np.log(RM_SRC_2016 / RM_SRC_2023)
    obs_ln_ratio = ln_r2 / ln_r1
    concavity_bound = DT_RM_2 / DT_RM_1
    rate_16_19 = -ln_r1 / DT_RM_1
    rate_19_23 = -(ln_r2 - ln_r1) / (DT_RM_2 - DT_RM_1)
    rate_23_26a = np.log(RM_OBS_2026_JAN / RM_OBS_2023) / DT_23_26A_YR
    rate_26a_26b = np.log(RM_OBS_2026_JUL / RM_OBS_2026_JAN) / DT_26A_26B_YR
    tau_rise_obs = 1.0 / rate_26a_26b
    tau_rise_src = tau_rise_obs / Z1
    print(f"  [2c] Spectral regime exclusions: fast-cooling {z_fast:.2f}sigma, nu<nu_m {z_subm:.2f}sigma, SSA {z_ssa:.1f}sigma")
    print(f"  [2d] Why Tier 2 is strictly conditional & falsified as a global RM law:")
    print(f"       2016-2023 RM concavity violation: ln(RM16/RM23)/ln(RM16/RM19) = {obs_ln_ratio:.3f} > dt2/dt1 = {concavity_bound:.3f}")
    print(f"       2016-2026 non-monotonic d(ln RM)/dt_obs: {rate_16_19:+.3f} (16-19) -> {rate_19_23:+.3f} (19-23) -> {rate_23_26a:+.3f} (23-Jan26) -> {rate_26a_26b:+.3f} yr^-1 (Jan-Jul26; e-fold {tau_rise_obs:.3f} yr obs / {tau_rise_src:.3f} yr src)")
    print(f"       MM18 PL extrapolation (alpha=1.3, t0={t0_13:.1f} yr): Jan 2026 pred={rm_mm18_26a:.0f} (obs {RM_OBS_2026_JAN:.0f}, {RM_OBS_2026_JAN/rm_mm18_26a:.2f}x); Jul 2026 pred={rm_mm18_26b:.0f} (obs {RM_OBS_2026_JUL:.0f}, {RM_OBS_2026_JUL/rm_mm18_26b:.2f}x, wrong sign)")
    assert obs_ln_ratio > concavity_bound and rate_26a_26b > 0.9 and z_fast > 4.3 and z_subm > 6.0 and z_ssa > 26.0

    # --- TIER 3: GENERAL NON-POWER-LAW HISTORIES (2016-2023 + JAN-JUL 2026 CAUSALITY & FLARE TEST) ---
    print(f"[Tier 3 - General non-power-law single-zone histories (arbitrary R(t), Edot(t), eta_B(t))]:")
    # 3a. Direct numerical ODE verification of exact conservation identity:
    ts_test = np.linspace(0.0, DT_RM_2, 5000)
    Rs_t = 1.0 + 0.02 * ts_test + 0.012 * ts_test ** 2 + 0.05 * np.sin(1.7 * ts_test) ** 2
    EBdot_t = 0.3 * np.exp(-((ts_test - 4.5) / 0.6) ** 2) + 0.05 * (ts_test > 2.0)
    Kdot_t = 0.5 * np.exp(-((ts_test - 4.5) / 0.6) ** 2) + 0.08 * (ts_test > 3.5)
    Ndot_t = 0.1 * np.exp(-((ts_test - 4.5) / 0.6) ** 2)
    eta_t = 1.0 - 0.04 * ts_test
    I_EB_t = 1.0 + integrate.cumulative_trapezoid(Rs_t * EBdot_t, ts_test, initial=0.0)
    I_K_t = 1.0 + integrate.cumulative_trapezoid((Rs_t ** (P_OBS - 1.0)) * Kdot_t, ts_test, initial=0.0)
    N_t = 1.0 + integrate.cumulative_trapezoid(Ndot_t, ts_test, initial=0.0)
    EB_t = I_EB_t / Rs_t
    K_t = I_K_t / (Rs_t ** (P_OBS - 1.0))
    B_t = np.sqrt(EB_t / Rs_t ** 3)
    RM_t = eta_t * N_t * B_t / (Rs_t ** 2)
    F_t = K_t * (B_t ** ((P_OBS + 1.0) / 2.0))
    f_F_ode = F_t[-1] / F_t[0]
    f_F_identity = (I_K_t[-1] * (I_EB_t[-1] ** 0.25) / ((eta_t[-1] / eta_t[0]) * N_t[-1]) ** (P_OBS / 2.0)) * ((RM_t[-1] / RM_t[0]) ** (P_OBS / 2.0))
    rel_err_id = abs(f_F_ode - f_F_identity) / f_F_ode
    print(f"  [3a] Algebraic adiabatic-invariant identity verified vs non-PL ODE integration: rel_err = {rel_err_id:.2e}")
    assert rel_err_id < 1e-12

    # 3b. Required injection boost & expansion over 2016-2023 (fixed eta_B):
    M_req_3s = f_F_3sig_lb / f_F_relic_bf
    M_req_const = 1.0 / f_F_relic_bf
    M_req_bf = f_F_bf_obs / f_F_relic_bf
    xR_pair = (1.0 / F_RM) ** 0.25
    phi_eq_3s = M_req_3s ** 0.8
    phi_eq_const = M_req_const ** 0.8
    xR_eq_3s = (phi_eq_3s ** 0.5 / F_RM) ** 0.25
    xR_eq_const = (phi_eq_const ** 0.5 / F_RM) ** 0.25
    print(f"  [3b] 2016-2023 required multiplier phi_K*phi_B^(1/4)/(x_eta*x_N)^0.65: >= {M_req_3s:.3f} (3sig), {M_req_const:.3f} (flat), {M_req_bf:.3f} (best-fit)")
    print(f"       Pure pair flare (phi_B=1, x_N=1): phi_K >= {M_req_3s:.3f} (3sig) / {M_req_const:.3f} (flat), x_R = {xR_pair:.3f}")
    print(f"       Fixed-sigma flare (phi_K=phi_B, x_N>=1): phi >= {phi_eq_3s:.3f} (3sig) / {phi_eq_const:.3f} (flat), x_R >= {xR_eq_3s:.3f} / {xR_eq_const:.3f}")
    assert M_req_3s > 1.91 and xR_pair > 1.35 and xR_eq_const > 1.46

    # 3c. Extremal step-R upper bound for non-increasing injection (2016-2023):
    print("  [3c] Non-increasing injection ceiling (u(t) <= u(t_1), extremal step-R UB over 2016-2023):")
    z_noninc_10 = None
    for delta_pre in [0.5, 1.0, 1.5]:
        res_line = []
        for t1_yr in [7.48, 10.0, 15.0, 20.0]:
            x_N = 1.0 + DT_RM_2 / t1_yr
            c_B = (1.0 + delta_pre) / t1_yr
            c_K = (1.0 + delta_pre * (P_OBS - 1.0)) / t1_yr
            xR_st = optimize.brentq(lambda x: x_N * (1.0 + c_B * x * DT_RM_2) ** 0.5 * x ** (-4.0) - F_RM, 1.01, 10.0)
            pB_st = 1.0 + c_B * xR_st * DT_RM_2
            pK_st = 1.0 + c_K * (xR_st ** (P_OBS - 1.0)) * DT_RM_2
            fF_st = (pK_st * pB_st ** 0.25 / (x_N ** (P_OBS / 2.0))) * f_F_relic_bf
            _, z_st = flux_slope_and_z(fF_st)
            res_line.append(f"t1={t1_yr:.1f}yr: f_F<={fF_st:.3f} (Z>={z_st:.2f}sig, xR={xR_st:.2f})")
            if delta_pre == 1.0 and t1_yr == 10.0:
                z_noninc_10 = z_st
            if delta_pre == 1.5 and t1_yr == 15.0:
                assert z_st > 3.9
        print(f"       delta_pre={delta_pre:.1f}: " + " | ".join(res_line))
    # Also verify pure-pair-wind sensitivity (x_N = 1, delta_pre = 1.0):
    c_B_p20 = 2.0 / 20.0
    c_K_p20 = (1.0 + (P_OBS - 1.0)) / 20.0
    xR_p20 = optimize.brentq(lambda x: (1.0 + c_B_p20 * x * DT_RM_2) ** 0.5 * x ** (-4.0) - F_RM, 1.01, 10.0)
    fF_p20 = (1.0 + c_K_p20 * (xR_p20 ** (P_OBS - 1.0)) * DT_RM_2) * ((1.0 + c_B_p20 * xR_p20 * DT_RM_2) ** 0.25) * f_F_relic_bf
    _, z_p20 = flux_slope_and_z(fF_p20)
    print(f"       Pure-pair wind (x_N=1, delta_pre=1.0, t1=20.0yr): f_F<={fF_p20:.3f} (Z>={z_p20:.2f}sig, xR={xR_p20:.2f})")
    assert z_noninc_10 > 3.0 and z_p20 > 4.1

    # 3d. Direct ODE inversion along observed 2016-2023 RM curve (constant F_nu):
    t_rm_pts = np.array([0.0, 0.67, 1.28, 2.55, 2.64, DT_RM_2])
    r_rm_pts = np.array([1.0, RM_OBS_2017 / RM_OBS_2016, RM_OBS_2018 / RM_OBS_2016,
                         RM_OBS_2019_JUL / RM_OBS_2016, RM_OBS_2019_AUG / RM_OBS_2016, F_RM])
    r_spline = interpolate.PchipInterpolator(t_rm_pts, r_rm_pts)
    tg = np.linspace(0.0, DT_RM_2, 6181)
    phi_B_inv, phi_K_inv = 1.0, 1.0
    u_arr, xR_arr, pB_arr, pK_arr = [], [], [], []
    for i, t in enumerate(tg):
        r_val = float(r_spline(t))
        drdt = float(r_spline(t, 1))
        xR_val = (phi_B_inv ** 0.125) * (r_val ** (-0.25))
        denom = (xR_val ** (P_OBS - 1.0)) / phi_K_inv + 0.25 * xR_val / phi_B_inv
        u_val = max(0.0, -(P_OBS / 2.0) * (drdt / r_val) / denom)
        u_arr.append(u_val)
        xR_arr.append(xR_val)
        pB_arr.append(phi_B_inv)
        pK_arr.append(phi_K_inv)
        if i + 1 < len(tg):
            dt_step = tg[i + 1] - t
            phi_B_inv += xR_val * u_val * dt_step
            phi_K_inv += (xR_val ** (P_OBS - 1.0)) * u_val * dt_step
    u_arr, xR_arr, pB_arr, pK_arr = map(np.array, (u_arr, xR_arr, pB_arr, pK_arr))
    F_inv_chk = pK_arr * (pB_arr ** 0.25) * (r_spline(tg) ** (P_OBS / 2.0))
    E_inj_tot = np.trapezoid(u_arr, tg)
    u_17_18 = np.mean(u_arr[(tg >= 0.7) & (tg <= 1.25)])
    u_plat = np.mean(u_arr[(tg >= 1.4) & (tg <= 2.4)])
    u_19_23 = np.mean(u_arr[(tg >= 2.7) & (tg <= DT_RM_2)])
    surge_ratio = u_19_23 / u_plat
    print(f"  [3d] Direct numerical ODE inversion for flat F_nu(t) over 2016-2023 (max |F/F0-1|={np.max(np.abs(F_inv_chk-1)):.2e}):")
    print(f"       Final phi_B={pB_arr[-1]:.3f}, phi_K={pK_arr[-1]:.3f}, x_R={xR_arr[-1]:.3f}, int u dt (Delta E_B/E_B1)={E_inj_tot:.3f}")
    print(f"       Synchronized injection rate u(t): 2017-18={u_17_18:.3f}, 2018-19 plateau={u_plat:.4f}, 2019-23={u_19_23:.3f} yr^-1 (surge={surge_ratio:.1f}x)")
    assert np.max(np.abs(F_inv_chk - 1.0)) < 1e-3 and surge_ratio > 20.0

    # 3e. NEW 2026 Tier-3 test: Causality, global flare brightening, and opposite-sign dDM during Jan->Jul 2026:
    R_caus_c = C_LIGHT * (DT_26A_26B_SRC_YR * YR_S) / PC_CM
    R_caus_cs = R_caus_c / np.sqrt(3.0)
    R_caus_1000_au = (1.0e8 * DT_26A_26B_SRC_YR * YR_S) / AU_CM
    phiB_pureB_26 = F_RM_26_JUMP ** 2
    fF_pureB_26 = phiB_pureB_26 ** ((P_OBS + 1.0) / 4.0)
    phi_fixsig_26 = F_RM_26_JUMP ** (2.0 / 3.0)
    fF_fixsig_26 = phi_fixsig_26 ** ((P_OBS + 5.0) / 4.0)
    print(f"  [3e] 2026 Jan->Jul RM Reversal Test (ATel #17642 -> #17921, f_RM={F_RM_26_JUMP:.4f}, dt_src={DT_26A_26B_SRC_D:.1f} d):")
    print(f"       Causality scale: c*dt_src = {R_caus_c:.4f} pc, (c/sqrt(3))*dt_src = {R_caus_cs:.4f} pc; at 1000 km/s: {R_caus_1000_au:.1f} AU")
    print(f"       Global single-zone flare (x_R>=1, x_eta=1): pure-B needs phi_B>={phiB_pureB_26:.3f} (+{(phiB_pureB_26-1)*100:.1f}% E_B) -> F_nu brightening >= {fF_pureB_26:.3f} (+{(fF_pureB_26-1)*100:.1f}%, S_1.4>={S_14_MEAN*fF_pureB_26:.0f} uJy)")
    print(f"       Fixed-sigma e-ion flare (phi_K=phi_B=x_N): phi>={phi_fixsig_26:.3f} (+{(phi_fixsig_26-1)*100:.1f}% E_B & N_cold, violating dDM=-2.2) -> F_nu >= {fF_fixsig_26:.3f} (+{(fF_fixsig_26-1)*100:.1f}%, S_1.4>={S_14_MEAN*fF_fixsig_26:.0f} uJy)")
    assert R_caus_c < 0.120 and R_caus_cs < 0.069 and fF_pureB_26 > 1.65 and fF_fixsig_26 > 1.58
    # Verify expansion (x_R > 1) strictly increases F_nu brightening in both flare branches:
    assert (2.0 * (P_OBS + 1.0) - 2.0 * P_OBS) > 0.0 and ((10.0 - 4.0 * P_OBS) / 3.0) > 0.0
    assert math.isclose(fF_pureB_26, F_RM_26_JUMP ** ((P_OBS + 1.0) / 2.0), rel_tol=1e-12)
    assert math.isclose(fF_fixsig_26, F_RM_26_JUMP ** ((P_OBS + 5.0) / 6.0), rel_tol=1e-12)

    # =========================================================================
    # SECTION 2: CO-SPATIALITY, SSA/COOLING AUDIT & TWO-ZONE MODEL CONFRONTED WITH 2026 ATels
    # =========================================================================
    print("\n--- SECTION 2: CO-SPATIALITY, SSA/COOLING AUDIT & TWO-ZONE MODEL ---")

    g_j_p = 0.5 * np.sqrt(np.pi) * special.gamma((P_OBS + 5.0) / 4.0) / special.gamma((P_OBS + 7.0) / 4.0)
    C_p = ((P_OBS - 1.0) / (P_OBS + 1.0)) * special.gamma(P_OBS / 4.0 + 19.0 / 12.0) * special.gamma(P_OBS / 4.0 - 1.0 / 12.0) * g_j_p * (0.5 ** (-(P_OBS - 1.0) / 2.0))
    K_YLZ_pc2 = ((8.0 * np.pi ** 2 / np.sqrt(3.0)) * M_E * C_LIGHT ** 2 * C_p / 1.0e4) * PC_CM ** 2
    jump_3sig = f_F_3sig_lb / F_RM
    jump_const = 1.0 / F_RM
    jump_bf = f_F_bf_obs / F_RM
    print(f"[2a] Co-spatial L_nu/|RM_src| (p={P_OBS:.2f}, C(p)={C_p:.4f}): prefactor = {K_YLZ_pc2:.3e} erg s^-1 Hz^-1 (rad m^-2)^-1 pc^-2")
    print(f"     Required 2016->2023 jump in (zeta_e/eta_B)*R^2*(nu/nu_m)^(-0.15): >= {jump_3sig:.2f}x (3sig), {jump_const:.2f}x (flat), {jump_bf:.2f}x (best-fit)")
    assert jump_3sig > 2.9

    def solve_R_min(nu_lim_Hz, B_mult=1.0):
        def f_root(log_R_pc):
            R_cm = (10.0 ** log_R_pc) * PC_CM
            B_eq, _ = equipartition_B(R_cm, L_rad=L_RAD_04_22, k_ion=0.0)
            return ssa_freq_obs(R_cm, B_mult * B_eq, p=P_OBS) - nu_lim_Hz
        return 10.0 ** optimize.brentq(f_root, -3.0, 1.0)

    print(f"[2b] Spherical SSA radius bounds & B/B_eq sensitivity (R_min ~ (B/B_eq)^(7/34), t_syn ~ (B/B_eq)^(-3/2)):")
    R_min_745_eq = solve_R_min(0.745e9, 1.0)
    R_min_400_eq = solve_R_min(0.400e9, 1.0)
    R_min_400_01 = solve_R_min(0.400e9, 0.1)
    for eta_eq in [0.1, 0.3, 1.0, 3.0]:
        R745 = solve_R_min(0.745e9, eta_eq)
        R400 = solve_R_min(0.400e9, eta_eq)
        assert math.isclose(R745, R_min_745_eq * (eta_eq ** (7.0 / 34.0)), rel_tol=1e-3)
        B_eq_20, UB_eq_20 = equipartition_B(0.20 * PC_CM, L_rad=L_RAD_04_22, k_ion=0.0)
        B_20 = eta_eq * B_eq_20
        Etot_20 = UB_eq_20 * (eta_eq ** 2 + (4.0 / 3.0) * eta_eq ** (-1.5))
        u_rad_20 = L_RAD_04_22 / (4.0 * np.pi * (0.20 * PC_CM) ** 2 * C_LIGHT)
        L_ssc_20 = (u_rad_20 / (B_20 ** 2 / (8.0 * np.pi))) * L_RAD_04_22
        t6, t10, t22 = synch_cool_yr(B_20, 6e9), synch_cool_yr(B_20, 10e9), synch_cool_yr(B_20, 22e9)
        print(f"     B/B_eq={eta_eq:3.1f}: R_min(745/400MHz)={R745:.4f}/{R400:.4f} pc | R=0.20pc: B={B_20*1e3:5.2f} mG, "
              f"E_tot={Etot_20:.2e} erg, t_syn(6/10/22GHz)={t6:6.1f}/{t10:6.1f}/{t22:6.1f} yr, L_SSC={L_ssc_20:.2e} erg/s")
    assert 0.095 < R_min_745_eq < 0.097 and 0.188 < R_min_400_eq < 0.190
    # Causality comparison across B/B_eq in [0.1, 3.0] using exact relativistic fast-magnetosonic speed
    # v_fms/c = sqrt((1/3 + sigma)/(1 + sigma)), where sigma = (9/8)*(B/B_eq)^(7/2) (upper bound, zero cold-ion inertia):
    t_lc_400_eq_d = (R_min_400_eq * PC_CM / C_LIGHT) / 86400.0
    eta_c_crit = (R_caus_c / R_min_400_eq) ** (34.0 / 7.0)
    max_vfms_over_R400 = 0.0
    for eta_c in np.geomspace(0.1, 3.0, 200):
        R400_c = R_min_400_eq * (eta_c ** (7.0 / 34.0))
        sigma_rel = 1.125 * (eta_c ** 3.5)
        vfms_c = np.sqrt((1.0 / 3.0 + sigma_rel) / (1.0 + sigma_rel))
        max_vfms_over_R400 = max(max_vfms_over_R400, (vfms_c * R_caus_c) / R400_c)
    R_min_745_01 = solve_R_min(0.745e9, 0.1)
    v_in_t1_745 = (1.0 - xR_t1_26_contr) * R_min_745_eq * PC_CM / (DT_26A_26B_SRC_YR * YR_S) / C_LIGHT
    v_in_t1_400 = (1.0 - xR_t1_26_contr) * R_min_400_eq * PC_CM / (DT_26A_26B_SRC_YR * YR_S) / C_LIGHT
    print(f"     Causality check vs Jan->Jul 2026 jump: R_min(400MHz, B_eq)/c = {t_lc_400_eq_d:.1f} d > dt_src = {DT_26A_26B_SRC_D:.1f} d; c*dt_src < R_min(400MHz) for all B/B_eq >= {eta_c_crit:.3f}")
    print(f"     Relativistic fast-magnetosonic check (B/B_eq in [0.1,3.0]): max (v_fms*dt_src)/R_min(400MHz) = {max_vfms_over_R400:.3f} < 1; diameter 2*R_min(400/745MHz, 0.1 B_eq) = {2*R_min_400_01:.4f}/{2*R_min_745_01:.4f} pc > c*dt_src = {R_caus_c:.4f} pc")
    print(f"     Tier-1 inward speed needed for 2026 jump (R=0.0959/0.1890 pc): {v_in_t1_745:.3f}c / {v_in_t1_400:.3f}c")
    assert R_caus_c < R_min_400_eq and max_vfms_over_R400 < 0.60 and 2.0 * R_min_400_01 > R_caus_c and 2.0 * R_min_745_01 > R_caus_c

    v_pair_745 = (xR_pair - 1.0) * R_min_745_eq * PC_CM / (DT_RM_2_SRC * YR_S) / 1.0e5
    v_pair_400 = (xR_pair - 1.0) * R_min_400_eq * PC_CM / (DT_RM_2_SRC * YR_S) / 1.0e5
    v_eq_745 = (xR_eq_const - 1.0) * R_min_745_eq * PC_CM / (DT_RM_2_SRC * YR_S) / 1.0e5
    v_eq_400 = (xR_eq_const - 1.0) * R_min_400_eq * PC_CM / (DT_RM_2_SRC * YR_S) / 1.0e5
    print(f"     Tier-3 2016-2023 implied expansion speeds (R1=0.0959/0.1890 pc): pure-pair {v_pair_745:.0f}/{v_pair_400:.0f} km/s; fixed-sigma {v_eq_745:.0f}/{v_eq_400:.0f} km/s")

    # [2c] Zone-1 3D Feasibility Scan:
    print("[2c] Quantitative Two-Zone Model — Zone-1 (PRS) 3D Parameter-Space Scan:")
    R_grid = np.geomspace(R_SCINT_MIN, R_VLBI_MAX, 40)
    eta_grid = np.geomspace(0.1, 3.0, 35)
    t_grid = np.geomspace(10.0, 1000.0, 41)
    for b_label, beta_F in [("Relic adiabatic (beta_F=2.60)", 2.60),
                            ("Slowly decaying driven (beta_F=1.00)", 1.00),
                            ("Near-steady wind (beta_F=0.50)", 0.50)]:
        n_3s = n_2s = n_slow22 = 0
        vR, vB, vt, vE, vv = [], [], [], [], []
        for R_pc in R_grid:
            B_eq, UB_eq = equipartition_B(R_pc * PC_CM, L_rad=L_RAD_04_22, k_ion=0.0)
            for eta in eta_grid:
                B1 = eta * B_eq
                if ssa_freq_obs(R_pc * PC_CM, B1, p=P_OBS) > 0.400e9:
                    continue
                Etot = UB_eq * (eta ** 2 + (4.0 / 3.0) * eta ** (-1.5))
                if Etot > 1.0e51:
                    continue
                u_rad = L_RAD_04_22 / (4.0 * np.pi * (R_pc * PC_CM) ** 2 * C_LIGHT)
                if (u_rad / (B1 ** 2 / (8.0 * np.pi))) * L_RAD_04_22 > L_X_UL_05_10:
                    continue
                t_syn_22 = synch_cool_yr(B1, 22.0e9)
                for t1 in t_grid:
                    v_kms = (R_pc * PC_CM / (t1 * YR_S)) / 1.0e5
                    if v_kms > 3.0e4:
                        continue
                    fF = (1.0 + DT_RM_2 / t1) ** (-beta_F)
                    _, z_fl = flux_slope_and_z(fF)
                    if z_fl <= 3.0:
                        n_3s += 1
                        vR.append(R_pc); vB.append(B1 * 1e3); vt.append(t1); vE.append(Etot); vv.append(v_kms)
                        if z_fl <= 2.0:
                            n_2s += 1
                        if t1 <= t_syn_22:
                            n_slow22 += 1
        print(f"     {b_label}: pass(3sig)={n_3s} (2sig={n_2s}, slow-cool<=22GHz={n_slow22}) | "
              f"R=[{min(vR):.3f},{max(vR):.3f}] pc, B=[{min(vB):.2f},{max(vB):.2f}] mG, "
              f"t1=[{min(vt):.0f},{max(vt):.0f}] yr, E_tot=[{min(vE):.2e},{max(vE):.2e}] erg, v=[{min(vv):.0f},{max(vv):.0f}] km/s")
        assert n_3s > 5000 and n_slow22 > 3000

    # [2d] Broadband 0.4-22 GHz SED test:
    synch_F = build_synch_F_interpolator()
    freqs_sed = np.array([0.40, 0.745, 1.40, 3.00, 6.00, 10.0, 15.0, 22.0])
    S_sed_obs = np.array([203.5, 246.0, 213.0, 206.0, 203.0, 166.0, 89.4, 61.3])
    err_stat = np.array([33.6, 16.0, 4.0, 17.0, 7.0, 9.0, 3.4, 5.0])
    err_riss = np.array([0.15, 0.10, 0.10, 0.15, 0.15, 0.15, 0.10, 0.10]) * S_sed_obs
    err_tot = np.hypot(err_stat, err_riss)

    res_unb = optimize.minimize(lambda th: np.sum(((th[0] * (freqs_sed / 1.4) ** th[1] - S_sed_obs) / err_tot) ** 2), [200.0, -0.3])

    R_b1, B_b1 = 0.25, 8.6e-3
    nu_a_b1_ghz = ssa_freq_obs(R_b1 * PC_CM, B_b1, p=P_OBS) / 1.0e9

    def trunc_pl_sed(nu_obs, S0, p, nu_max_obs, nu_a_ghz):
        u = np.geomspace(1.0e-3, 1.0, 250)
        X = (nu_obs[:, None] / nu_max_obs) / (u[None, :] ** 2)
        j = np.trapezoid((u[None, :] ** (-p)) * synch_F(X), u, axis=1)
        X14 = (1.4 / nu_max_obs) / (u ** 2)
        j14 = np.trapezoid((u ** (-p)) * synch_F(X14), u)
        S_thin = S0 * (j / j14)
        tau_d = 1.5 * (nu_obs / nu_a_ghz) ** (-(p + 4.0) / 2.0)
        esc = np.where(tau_d > 1e-3, 1.0 - (2.0 / tau_d ** 2) * (1.0 - (1.0 + tau_d) * np.exp(-tau_d)),
                       (2.0 / 3.0) * tau_d - 0.25 * tau_d ** 2)
        return S_thin * (esc / ((2.0 / 3.0) * tau_d))

    res_tr_fix = optimize.minimize(
        lambda th: np.sum(((trunc_pl_sed(freqs_sed, th[0], P_OBS, th[1], nu_a_b1_ghz) - S_sed_obs) / err_tot) ** 2),
        [220.0, 50.0], bounds=[(100.0, 400.0), (5.0, 200.0)]
    )
    res_tr_free = optimize.minimize(
        lambda th: np.sum(((trunc_pl_sed(freqs_sed, th[0], th[1], th[2], nu_a_b1_ghz) - S_sed_obs) / err_tot) ** 2),
        [220.0, 1.15, 45.0], bounds=[(100.0, 400.0), (1.01, 2.0), (5.0, 200.0)]
    )
    B_eq_25, _ = equipartition_B(R_b1 * PC_CM, L_rad=L_RAD_04_22, k_ion=0.0)
    nu_a_25eq_ghz = ssa_freq_obs(R_b1 * PC_CM, B_eq_25, p=P_OBS) / 1.0e9

    def cool_break_sed(nu_obs, S0, nu_c_ghz):
        S_thin = S0 * ((nu_obs / 1.4) ** ALPHA_RAD) * ((1.0 + (nu_obs / nu_c_ghz) ** 2) ** (-0.25))
        tau_d = 1.5 * (nu_obs / nu_a_25eq_ghz) ** (-(P_OBS + 4.0) / 2.0)
        esc = np.where(tau_d > 1e-3, 1.0 - (2.0 / tau_d ** 2) * (1.0 - (1.0 + tau_d) * np.exp(-tau_d)),
                       (2.0 / 3.0) * tau_d - 0.25 * tau_d ** 2)
        return S_thin * (esc / ((2.0 / 3.0) * tau_d))

    res_cb = optimize.minimize(
        lambda th: np.sum(((cool_break_sed(freqs_sed, th[0], th[1]) - S_sed_obs) / err_tot) ** 2),
        [220.0, 6.0], bounds=[(100.0, 400.0), (1.0, 30.0)]
    )
    gamma_max_b1 = np.sqrt(4.0 * np.pi * M_E * C_LIGHT * (res_tr_fix.x[1] * 1e9 * Z1) / (3.0 * E_ESU * B_b1))
    print(f"[2d] Broadband 0.4-22 GHz SED model comparison (8 bands, incl. empirical RISS floor):")
    print(f"     Unbroken single PL:                alpha={res_unb.x[1]:.3f}, chi2={res_unb.fun:.2f}/6 dof")
    print(f"     Slow-cool gamma_max cutoff (p=1.30, R=0.25pc, B=8.6mG, nu_a={nu_a_b1_ghz:.2f}GHz): nu_max={res_tr_fix.x[1]:.1f} GHz (gamma_max={gamma_max_b1:.0f}), chi2={res_tr_fix.fun:.2f}/6 dof, t_syn(22GHz)={synch_cool_yr(B_b1,22e9):.0f} yr")
    print(f"     Slow-cool gamma_max cutoff (p free): p={res_tr_free.x[1]:.3f}, nu_max={res_tr_free.x[2]:.1f} GHz, chi2={res_tr_free.fun:.2f}/5 dof")
    print(f"     Cont-inj cooling break (Delta a=-0.5, R=0.25pc, B_eq={B_eq_25*1e3:.1f}mG): nu_c={res_cb.x[1]:.1f} GHz, chi2={res_cb.fun:.2f}/6 dof")
    assert res_tr_fix.fun < 12.0 and res_cb.fun < 12.0 and res_unb.fun > 20.0

    # [2e] CONFRONTATION & WITHDRAWAL OF REV-1 FLUX-CONSERVING SCREEN PREDICTION + REVISED ZONE-2 CONSTRAINTS:
    print(f"[2e] Confrontation with FAST ATel #17642 & #17921 — Falsification & Withdrawal of Rev-1 RM~DM^2 Screen:")
    DM_scr_19_obs_old = DDM_OBS_19_23_REV1 / (1.0 - np.sqrt(RM_SRC_2023 / RM_SRC_2019))
    RM_obs_25aug_old = RM_OBS_2019 * ((DM_scr_19_obs_old - DDM_OBS_5YR) / DM_scr_19_obs_old) ** 2
    RM_obs_26jan_old = RM_OBS_2019 * ((DM_scr_19_obs_old - (DM_OBS_2019 - DM_OBS_2026_JAN)) / DM_scr_19_obs_old) ** 2
    RM_obs_26jul_old = RM_OBS_2019 * ((DM_scr_19_obs_old - (DM_OBS_2019 - DM_OBS_2026_JUL)) / DM_scr_19_obs_old) ** 2
    # Sensitivity over 2019-2023 dDM in [10, 18]:
    DM_scr_19_hi = 18.0 / (1.0 - np.sqrt(RM_SRC_2023 / RM_SRC_2019))
    RM_26jan_old_hi = RM_OBS_2019 * ((DM_scr_19_hi - (DM_OBS_2019 - DM_OBS_2026_JAN)) / DM_scr_19_hi) ** 2
    RM_26jul_old_hi = RM_OBS_2019 * ((DM_scr_19_hi - (DM_OBS_2019 - DM_OBS_2026_JUL)) / DM_scr_19_hi) ** 2
    print(f"     [WITHDRAWN Rev-1 prediction] RM~DM^2 (dDM_19-23=14 -> DM_scr19={DM_scr_19_obs_old:.1f}): Aug 2025={RM_obs_25aug_old:.0f}, Jan 2026={RM_obs_26jan_old:.0f}, Jul 2026={RM_obs_26jul_old:.0f} rad m^-2")
    print(f"       vs ATel #17642 ({RM_OBS_2026_JAN:.0f}): {RM_OBS_2026_JAN/RM_obs_25aug_old:.2f}x above Aug25 pred, {RM_OBS_2026_JAN/RM_obs_26jan_old:.2f}x above Jan26 extrap (even at dDM=18 upper bound {RM_26jan_old_hi:.0f}: {RM_OBS_2026_JAN/RM_26jan_old_hi:.2f}x)")
    print(f"       vs ATel #17921 ({RM_OBS_2026_JUL:.0f}): {RM_OBS_2026_JUL/RM_obs_25aug_old:.2f}x above Aug25 pred, {RM_OBS_2026_JUL/RM_obs_26jul_old:.2f}x above Jul26 extrap ({RM_OBS_2026_JUL/RM_26jul_old_hi:.2f}x above dDM=18 bound {RM_26jul_old_hi:.0f}), OPPOSITE sign!")
    assert RM_OBS_2026_JAN / RM_obs_25aug_old > 1.95 and RM_OBS_2026_JUL / RM_obs_26jul_old > 5.1

    # Multi-epoch differential dRM_src / (K_RM dDM_src) proving RM-DM decoupling:
    B_diff_19_23 = ((RM_SRC_2023 - RM_SRC_2019) / (K_RM_PRAC * (DM_OBS_2023 - DM_OBS_2019) * Z1)) * 1.0e-3
    B_diff_23_26a = ((RM_SRC_2026_JAN - RM_SRC_2023) / (K_RM_PRAC * (DM_OBS_2026_JAN - DM_OBS_2023) * Z1)) * 1.0e-3
    B_diff_26a_26b = ((RM_SRC_2026_JUL - RM_SRC_2026_JAN) / (K_RM_PRAC * DDM_SRC_26_JUMP)) * 1.0e-3
    B_diff_19_26b = ((RM_SRC_2026_JUL - RM_SRC_2019) / (K_RM_PRAC * (-DDM_SRC_19_26))) * 1.0e-3
    print(f"     Multi-epoch dRM_src/(K_RM dDM_src): 2019->2023 = {B_diff_19_23:+.2f} mG | 2023->Jan26 = {B_diff_23_26a:+.2f} mG | Jan->Jul26 = {B_diff_26a_26b:+.2f} mG (SIGN FLIP!) | Net 2019->Jul26 = {B_diff_19_26b:+.2f} mG")
    assert B_diff_19_23 > 3.5 and 0.5 < B_diff_23_26a < 1.2 and B_diff_26a_26b < -8.0

    # Model-independent Zone-2 constraints (no RM ~ DM^2 assumption):
    B_abs_min_2016 = (RM_SRC_2016 / (K_RM_PRAC * DM_HOST_SRC_MAX)) * 1.0e-3
    B_abs_min_2026 = (RM_SRC_2026_JUL / (K_RM_PRAC * DM_HOST_SRC_MAX)) * 1.0e-3
    B_min_if_35 = (RM_SRC_2026_JUL / (K_RM_PRAC * DDM_SRC_19_26)) * 1.0e-3
    dB_shift_50 = (dRM_26_src / (K_RM_PRAC * 50.0)) * 1.0e-3
    dB_shift_10 = (dRM_26_src / (K_RM_PRAC * 10.0)) * 1.0e-3
    B_clump_2 = (dRM_26_src / (K_RM_PRAC * 2.0)) * 1.0e-3
    B_clump_1 = (dRM_26_src / (K_RM_PRAC * 1.0)) * 1.0e-3
    nu_600_src = 0.600 * Z1
    nu_745_src = 0.745 * Z1
    L_ff_600_35 = 0.08235 * (1.0e4 ** (-1.35)) * (nu_600_src ** (-2.1)) * (DDM_SRC_19_26 ** 2)
    L_ff_600_100 = 0.08235 * (1.0e4 ** (-1.35)) * (nu_600_src ** (-2.1)) * (100.0 ** 2)
    L_ff_745_35 = 0.08235 * (1.0e4 ** (-1.35)) * (nu_745_src ** (-2.1)) * (DDM_SRC_19_26 ** 2)
    L_ff_600_clump2 = 0.08235 * (1.0e4 ** (-1.35)) * (nu_600_src ** (-2.1)) * (2.0 ** 2)

    # Revised model-independent Zone-2 benchmark (DM_2,src = 34.71 pc cm^-3 empirical 2019-2026 floor, L_2 = 0.005 pc, B_2 = 3.0 mG):
    L2_bench = 0.005
    B2_bench_mG = 3.00
    n_e2_bench = DDM_SRC_19_26 / L2_bench
    tau_ff_600_bench = 0.08235 * (1.0e4 ** (-1.35)) * (nu_600_src ** (-2.1)) * (DDM_SRC_19_26 ** 2) / L2_bench
    P_B_bench = (B2_bench_mG * 1.0e-3) ** 2 / (8.0 * np.pi)
    beta_L2_bench = (2.0 * n_e2_bench * K_B * 1.0e4) / P_B_bench
    beta_Lff_bench = (2.0 * (DDM_SRC_19_26 / L_ff_600_35) * K_B * 1.0e4) / P_B_bench
    nu_p2 = 8.98e3 * np.sqrt(n_e2_bench)
    nu_B2 = 2.8e6 * (B2_bench_mG * 1.0e-3)
    dphi_cm_14 = np.pi * (nu_p2 ** 2 * nu_B2 ** 2 / (C_LIGHT * (1.4e9 * Z1) ** 3)) * (L2_bench * PC_CM)
    dphi_cm_45 = np.pi * (nu_p2 ** 2 * nu_B2 ** 2 / (C_LIGHT * (4.5e9 * Z1) ** 3)) * (L2_bench * PC_CM)
    zeta_e2_max_10pct = (0.10 * L_NU_14) / (K_YLZ_pc2 * RM_SRC_2016 * (L2_bench ** 2))
    print(f"     Model-independent Zone-2 bounds (empirical 2019-2026 DM_var,src >= {DDM_SRC_19_26:.2f} pc cm^-3):")
    print(f"       Abs <B_par> floor (DM_host<=268.4): Dec 2016 >= {B_abs_min_2016:.3f} mG, Jul 2026 >= {B_abs_min_2026:.3f} mG (if in DM<=34.7: >= {B_min_if_35:.2f} mG)")
    print(f"       2026 jump physics: field shift in DM=10..50 needs delta<B_par>={dB_shift_50:.2f}-{dB_shift_10:.2f} mG; clump with dDM=1..2 needs B_par={B_clump_2:.1f}-{B_clump_1:.1f} mG (L_ff>={L_ff_600_clump2*PC_CM/AU_CM:.2f} AU)")
    print(f"       Free-free 600 MHz (T_e=1e4 K): L_min(DM=34.7)={L_ff_600_35:.3e} pc (745 MHz: {L_ff_745_35:.3e} pc), L_min(DM=100)={L_ff_600_100:.3e} pc")
    print(f"       Parametric benchmark (DM={DDM_SRC_19_26:.1f}, L2={L2_bench} pc, B2={B2_bench_mG:.1f} mG): n_e={n_e2_bench:.2e} cm^-3, tau_ff(600MHz)={tau_ff_600_bench:.3f}, beta(L2/L_ff)={beta_L2_bench:.3f}/{beta_Lff_bench:.3f}, CM(1.4/4.5GHz)={dphi_cm_14:.4f}/{dphi_cm_45:.2e} rad, zeta_e,2_max(10% PRS)={zeta_e2_max_10pct:.2f}")
    assert tau_ff_600_bench < 0.2 and dphi_cm_14 < 0.02

    # =========================================================================
    # SECTION 3: REFINED FUNDAMENTAL PLANE AUDIT & 5D RIAF ACCRETION-FLOW SCAN
    # =========================================================================
    print("\n--- SECTION 3: REFINED FUNDAMENTAL PLANE AUDIT & 5D RIAF SCAN ---")
    log_LR = np.log10(L_R_5GHZ)
    sig_g19 = np.exp(-0.04)

    logM_p12_c17 = (1.45 * log_LR - np.log10(L_X_UL_C17) - 6.07) / 0.88
    logM_m03_c17 = (log_LR - 0.60 * np.log10(L_X_UL_C17) - 7.33) / 0.78
    print(f"[Ref] Marcote+17 baseline (L_X < 5e41): M_BH >= {10**logM_m03_c17:.2e} (M03) to {10**logM_p12_c17:.2e} M_sun (P12; Marcote+17 quotes >= ~2e9 M_sun)")

    M_BH_rv_lo = 10.0 ** (7.45 + 1.05 * np.log10(M_STAR_LO / 1.0e11))
    M_BH_rv_hi = 10.0 ** (7.45 + 1.05 * np.log10(M_STAR_HI / 1.0e11))
    print(f"[3a] Updated Chandra X-ray limit: L_X(0.5-10 keV) <= {L_X_UL_05_10:.1e} -> R_X >= {log_LR - np.log10(L_X_UL_05_10):.3f}; "
          f"L_X(2-10 keV, Gamma=2) <= {L_X_UL_2_10:.2e} -> R_X >= {log_LR - np.log10(L_X_UL_2_10):.3f}")
    print(f"     Reines & Volonteri (2015, rms=0.55 dex): M_BH = {M_BH_rv_lo:.2e} - {M_BH_rv_hi:.2e} M_sun (+2sig <= {M_BH_rv_hi*10**1.1:.2e} M_sun)")
    print(f"     Host L_Halpha (Tendulkar+17, ext-corr) = {L_HALPHA_HOST:.2e} erg s^-1; Prospector L_bol,AGN = {L_BOL_PROSP_MED:.2e} (50th), {L_BOL_PROSP_84:.2e} (84th), <= {L_BOL_PROSP_UL:.2e} erg s^-1")

    for tag, LX_ul in [("0.5-10 keV (3.0e41, conservative)", L_X_UL_05_10), ("2-10 keV Gamma=2 (1.61e41)", L_X_UL_2_10)]:
        logLX = np.log10(LX_ul)
        logM_m03 = (log_LR - 0.60 * logLX - 7.33) / 0.78
        M_m03_3s = 10.0 ** ((log_LR - 3.0 * 0.88 - 0.60 * logLX - 7.33) / 0.78)
        zm = [(log_LR - (0.60 * logLX + 0.78 * lm + 7.33)) / 0.88 for lm in [4.0, 4.5, 5.0]]
        logM_g19 = 8.55 + 1.09 * (log_LR - 38.0) - 0.59 * (logLX - 40.0)
        M_g19_3s = 10.0 ** (logM_g19 - 3.0 * sig_g19)
        zg = [(logM_g19 - lm) / sig_g19 for lm in [4.0, 4.5, 5.0]]
        logM_p12 = (1.45 * log_LR - logLX - 6.07) / 0.88
        dex_p12 = (1.45 * log_LR - 0.88 * 4.5 - 6.07) - logLX
        print(f"     Standard RIAF FPs [{tag}]:")
        print(f"       Merloni+03:  M_mean>={10**logM_m03:.2e}, 3sig>={M_m03_3s:.2e} M_sun; z(4/4.5/5)={zm[0]:.2f}/{zm[1]:.2f}/{zm[2]:.2f}sigma")
        print(f"       Gultekin+19: M_mean>={10**logM_g19:.2e}, 3sig>={M_g19_3s:.2e} M_sun; z(4/4.5/5)={zg[0]:.2f}/{zg[1]:.2f}/{zg[2]:.2f}sigma")
        print(f"       Plotkin+12:  M_mean>={10**logM_p12:.2e} M_sun; pred L_X(10^4.5) = +{dex_p12:.2f} dex above Chandra")
        if LX_ul == L_X_UL_05_10:
            assert zm[1] > 3.5 and zm[2] > 3.0 and zg[1] > 4.2 and zg[2] > 3.7

    L_X_b22_45 = 10.0 ** ((log_LR + 0.20 * 4.5 + 5.64) / 1.12)
    lam_b22_45 = 10.0 * L_X_b22_45 / (1.26e38 * 10.0 ** 4.5)
    print(f"     Bariuan+22 (RLQ): at 10^4.5 M_sun -> L_X={L_X_b22_45:.2e} erg/s, lam_Edd(k=10..20)={lam_b22_45:.3f}..{2*lam_b22_45:.3f}")

    print("[3b] Wang et al. (2024, arXiv:2402.17991, 0<z<4) Radio-Loud Plane Audit (v1 vs Published A&A 689 A327 vs Low-Edd):")
    for w_label, xiX, xiM, b, sigR in [
        ("Wang+24 v1 (Bhardwaj+25 quoted)", 0.82, 0.07, 5.24, 0.34),
        ("Wang+24 A&A 689 A327 (All RL, N=67)", 0.74, 0.09, 8.35, 0.37),
        ("Wang+24 A&A 689 A327 (RL lam<=10^-2.5, N=40)", 0.44, 0.34, 18.60, 0.36),
    ]:
        print(f"     --- {w_label}: {xiX} logL_X + {xiM} logM + {b} (sig_R={sigR}) ---")
        for logM in [4.0, 4.5, 5.0]:
            L_Edd = 1.26e38 * (10.0 ** logM)
            LX_req = 10.0 ** ((log_LR - xiM * logM - b) / xiX)
            lam10, lam20 = 10.0 * LX_req / L_Edd, 20.0 * LX_req / L_Edd
            z_riaf10 = (log_LR - (xiX * np.log10(0.01 * L_Edd / 10.0) + xiM * logM + b)) / sigR
            z_riaf20 = (log_LR - (xiX * np.log10(0.01 * L_Edd / 20.0) + xiM * logM + b)) / sigR
            z_pr_ul20 = (log_LR - (xiX * np.log10(L_BOL_PROSP_UL / 20.0) + xiM * logM + b)) / sigR
            z_pr_med20 = (log_LR - (xiX * np.log10(L_BOL_PROSP_MED / 20.0) + xiM * logM + b)) / sigR
            z_lowedd = (log_LR - (xiX * np.log10((10.0 ** (-2.5)) * L_Edd / 20.0) + xiM * logM + b)) / sigR
            print(f"       logM={logM:.1f}: L_X_req={LX_req:.2e}, lam(k=10..20)={lam10:.3f}..{lam20:.3f}, "
                  f"L_bol(k20)/L_Ha={20*LX_req/L_HALPHA_HOST:.1f}x, z_RIAF(k10/20)={z_riaf10:.2f}/{z_riaf20:.2f}, "
                  f"z_Prosp(UL/med,k20)={z_pr_ul20:.2f}/{z_pr_med20:.2f}, z(lam<=1e-2.5)={z_lowedd:.2f}")
            if "lam<=10^-2.5" in w_label and logM == 4.5:
                assert z_lowedd > 4.5 and z_riaf10 > 3.5 and z_pr_ul20 > 3.2
        c10 = np.log10(0.01 * 1.26e38 / 10.0)
        c20 = np.log10(0.01 * 1.26e38 / 20.0)
        M_r10 = 10.0 ** ((log_LR - xiX * c10 - b) / (xiX + xiM))
        M_r20 = 10.0 ** ((log_LR - xiX * c20 - b) / (xiX + xiM))
        M_r10_2s = 10.0 ** ((log_LR - 2.0 * sigR - xiX * c10 - b) / (xiX + xiM))
        print(f"       RIAF ceiling (lam<=0.01): M_mean>={M_r10:.2e} (k=10) / {M_r20:.2e} (k=20); 2sig(k=10)>={M_r10_2s:.2e} M_sun")

    nu_14_src = 1.4e9 * Z1
    R_bk_12 = np.sqrt(C_LIGHT ** 2 * L_NU_14 / (8.0 * np.pi ** 2 * K_B * nu_14_src ** 2 * 1.0e12)) / PC_CM
    R_bk_11 = np.sqrt(C_LIGHT ** 2 * L_NU_14 / (8.0 * np.pi ** 2 * K_B * nu_14_src ** 2 * 1.0e11)) / PC_CM
    print(f"     Blandford-Konigl core radius (T_b=10^11..10^12 K): {R_bk_12:.4f} - {R_bk_11:.4f} pc")

    # [3c] 5D RIAF Accretion-Flow Faraday/DM Screen Scan (updated empirical DM_src in [34.7, 268.4] + 0.46 yr 2026 check):
    print(f"\n[3c] 5D RIAF Accretion-Flow Screen Scan (M_BH <= 10^5 M_sun, DM_src in [{DDM_SRC_19_26:.1f}, {DM_HOST_SRC_MAX:.1f}], L_rad={L_RAD_04_10:.3e}):")
    mu_e = 1.18
    r_in_rs = 3.0
    summary_riaf = {}
    for s_val in [0.5, 0.4, 0.3, 0.0]:
        for t_max in [DT_26A_26B_YR, 6.18, 12.36]:
            n_dm = n_pow = 0
            max_pr = 0.0
            min_zw_pub = min_zw_v1 = min_zw_low = min_zm = min_zg = 1.0e9
            for logM in np.linspace(3.5, 5.0, 31):
                M = (10.0 ** logM) * M_SUN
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
                            if not (DDM_SRC_19_26 <= DM_src <= DM_HOST_SRC_MAX):
                                continue
                            n_dm += 1
                            P_acc = Mdot_in * C_LIGHT ** 2
                            max_pr = max(max_pr, P_acc / L_RAD_04_10)
                            if P_acc >= L_RAD_04_10:
                                n_pow += 1
                            L_X_10 = eta_05 * P_acc / 10.0
                            zw_pub = (log_LR - (0.74 * np.log10(L_X_10) + 0.09 * logM + 8.35)) / 0.37
                            zw_v1 = (log_LR - (0.82 * np.log10(L_X_10) + 0.07 * logM + 5.24)) / 0.34
                            zw_low = (log_LR - (0.44 * np.log10(L_X_10) + 0.34 * logM + 18.60)) / 0.36
                            zm = (log_LR - (0.60 * np.log10(L_X_10) + 0.78 * logM + 7.33)) / 0.88
                            zg = (8.55 + 1.09 * (log_LR - 38.0) - 0.59 * (np.log10(L_X_10) - 40.0) - logM) / sig_g19
                            min_zw_pub = min(min_zw_pub, zw_pub)
                            min_zw_v1 = min(min_zw_v1, zw_v1)
                            min_zw_low = min(min_zw_low, zw_low)
                            min_zm = min(min_zm, zm)
                            min_zg = min(min_zg, zg)
            summary_riaf[(s_val, round(t_max, 2))] = (n_dm, n_pow, max_pr, min_zw_pub, min_zw_v1, min_zw_low, min_zm, min_zg)
            print(f"     s={s_val:.1f}, t_cross<={t_max:5.2f} yr: valid_DM={n_dm:4d}, P_acc>=L_rad: {n_pow:4d} (max={max_pr:6.2f}), "
                  f"min_z(W24pub/v1/low/M03/G19)={min_zw_pub:4.2f}/{min_zw_v1:4.2f}/{min_zw_low:4.2f}/{min_zm:4.2f}/{min_zg:4.2f}")

    assert summary_riaf[(0.5, 0.46)][1] == 0 and summary_riaf[(0.5, 6.18)][1] == 0 and summary_riaf[(0.5, 12.36)][1] == 0
    assert summary_riaf[(0.5, 6.18)][3] > 8.0 and summary_riaf[(0.3, 6.18)][3] > 5.0
    assert summary_riaf[(0.3, 12.36)][3] > 5.0 and summary_riaf[(0.3, 6.18)][5] > 4.9
    assert summary_riaf[(0.0, 6.18)][6] > 4.2 and summary_riaf[(0.0, 6.18)][7] > 4.8
    assert summary_riaf[(0.0, 0.46)][3] > 2.8

    # Sensitivity check relaxing DM_host,src ceiling to 324 pc cm^-3:
    min_z_cons = 1.0e9
    for s_val in [0.5, 0.4, 0.3]:
        for t_max in [6.18, 12.36]:
            for logM in np.linspace(3.5, 5.0, 31):
                M = (10.0 ** logM) * M_SUN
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
                            eta_05 = xie_yuan_eta(Mdot_in / Mdot_Edd, delta_e=0.5)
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
                            if not (DDM_SRC_19_26 <= dm_cm / PC_CM <= DM_HOST_SRC_CONS):
                                continue
                            L_X_10 = eta_05 * (Mdot_in * C_LIGHT ** 2) / 10.0
                            min_z_cons = min(
                                min_z_cons,
                                (log_LR - (0.74 * np.log10(L_X_10) + 0.09 * logM + 8.35)) / 0.37,
                                (log_LR - (0.82 * np.log10(L_X_10) + 0.07 * logM + 5.24)) / 0.34,
                                (log_LR - (0.44 * np.log10(L_X_10) + 0.34 * logM + 18.60)) / 0.36,
                                (log_LR - (0.60 * np.log10(L_X_10) + 0.78 * logM + 7.33)) / 0.88,
                                (8.55 + 1.09 * (log_LR - 38.0) - 0.59 * (np.log10(L_X_10) - 40.0) - logM) / sig_g19,
                            )
    print(f"     Sensitivity check (DM_host,src <= {DM_HOST_SRC_CONS:.1f}, s>=0.3): global min_z across all 5 FPs = {min_z_cons:.2f}sigma")
    assert min_z_cons > 4.6

    print("\nALL ASSERTIONS PASSED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
