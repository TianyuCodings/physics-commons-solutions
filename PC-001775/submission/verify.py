#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-001775 (PC-1775):
"Comoving number density and radio-loud fraction of quasars beyond redshift 7"

Self-contained Python 3 script (stdlib + numpy + scipy only; zero network calls).
Embeds the complete verified Dec 2026 census of 22 optically/NIR-selected z >= 7.00
Type-1 quasars, published radio upper limits, high-z QLFs, JWST faint-AGN limits,
and the Niu et al. (2024/2025, arXiv:2407.18136) halo-QLF benchmark.
"""

import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
import numpy as np
from scipy.integrate import quad, cumulative_trapezoid
from scipy.stats import norm, beta as beta_dist
from scipy.optimize import brentq

# ==============================================================================
# 0. COSMOLOGY & PHYSICAL CONSTANTS (Planck 2018; Planck Collaboration 2020)
# ==============================================================================
H0_P18 = 67.66       # km s^-1 Mpc^-1 (matches Niu+24/25 & Euclid 2026a/b)
OM_P18 = 0.3111
OL_P18 = 0.6889
OB_P18 = 0.04897
H_P18 = H0_P18 / 100.0
SIGMA8_P18 = 0.8102
NS_P18 = 0.9665

C_KMS = 299792.458
C_CMS = 2.99792458e10
PC_CM = 3.085677581491367e18
MPC_CM = PC_CM * 1e6
LSUN_CGS = 3.828e33
K_B_SI = 1.380649e-23
NU_21_GHZ = 1.42040575177
FULL_SKY_DEG2 = 4.0 * np.pi * (180.0 / np.pi)**2   # 41252.96125 deg^2
SKA_AREA_DEG2 = 10313.0                            # Niu+24/25 Table 1/2 (1/4 sky)
SHANG11_F4400_F1450 = (4400.0 / 1450.0) * (1.11 / 1.86)  # 1.810908 (Niu+24 Eqs. 7,9)


def Ez(z, Om=OM_P18, Ol=OL_P18):
    return np.sqrt(Om * (1.0 + z)**3 + Ol)


def dc_Mpc(z, H0=H0_P18, Om=OM_P18, Ol=OL_P18):
    val, _ = quad(lambda zp: 1.0 / Ez(zp, Om, Ol), 0.0, z, epsabs=1e-11, epsrel=1e-11)
    return (C_KMS / H0) * val


def dL_Mpc(z, H0=H0_P18, Om=OM_P18, Ol=OL_P18):
    return dc_Mpc(z, H0, Om, Ol) * (1.0 + z)


def dV_dz_dOmega_Gpc3_sr(z, H0=H0_P18, Om=OM_P18, Ol=OL_P18):
    dc_Gpc = dc_Mpc(z, H0, Om, Ol) * 1e-3
    dH_Gpc = (C_KMS / H0) * 1e-3
    return dH_Gpc * dc_Gpc**2 / Ez(z, Om, Ol)


def V_comoving_Gpc3(z1, z2, area_deg2, H0=H0_P18, Om=OM_P18, Ol=OL_P18):
    sr = area_deg2 * (np.pi / 180.0)**2
    val, _ = quad(lambda zp: dV_dz_dOmega_Gpc3_sr(zp, H0, Om, Ol), z1, z2, epsabs=1e-10, epsrel=1e-10)
    return sr * val


def L_nu_1450_cgs(M1450):
    return 4.0 * np.pi * (10.0 * PC_CM)**2 * 3631e-23 * (10.0**(-0.4 * M1450))


def compute_R_and_L5(S_uJy, nu_obs_GHz, z, M1450, alpha_r=-0.75, alpha_opt=-0.50,
                     H0=H0_P18, Om=OM_P18, Ol=OL_P18, opt_ratio_override=None):
    """
    Rest-frame radio loudness R = f_nu(5 GHz) / f_nu(4400 A) from observed radio flux
    density S_uJy at nu_obs_GHz and rest-frame 1450 A AB absolute magnitude M1450.
    Convention: f_nu propto nu^alpha_r (radio) and f_nu propto nu^alpha_opt (UV-optical).
    Returns (R, L_nu_5GHz_W_Hz).
    """
    dL_cm = dL_Mpc(z, H0, Om, Ol) * MPC_CM
    S_cgs = S_uJy * 1e-6 * 1e-23
    L_nu_5_cgs = (4.0 * np.pi * dL_cm**2 * S_cgs / (1.0 + z)) * (5.0 / (nu_obs_GHz * (1.0 + z)))**alpha_r
    opt_ratio = (4400.0 / 1450.0)**(-alpha_opt) if opt_ratio_override is None else opt_ratio_override
    L_nu_4400_cgs = L_nu_1450_cgs(M1450) * opt_ratio
    return L_nu_5_cgs / L_nu_4400_cgs, L_nu_5_cgs * 1e-7


# ==============================================================================
# 1. VERIFIED DEC 2026 CENSUS OF z >= 7.00 OPTICALLY/NIR-SELECTED QUASARS (N=22)
# ==============================================================================
# Radio limit tiers (strictly audited against primary papers & perger_20261013.csv):
#   Tier A  : Published per-source targeted radio rms (3sigma).
#   Tier B1 : Keller+24 (2402.08732) deep VLA 1.6 GHz survey (undetected; median 3sigma = 108 +/- 15 uJy).
#   Tier B2 : Perger+26 (2026-10-13 live catalog) all-sky cross-match non-detection:
#             VLASS 3 GHz median-stack catalog limit 500 uJy (empirical catalog min=480 uJy, p01=521 uJy),
#             FIRST 1.4 GHz catalog limit 1000 uJy (min=870 uJy, p01=1058 uJy),
#             LoTSS-DR2 144 MHz catalog limit 500 uJy (verified inside footprint for J1330+4234: 7 detections <5 deg).
#   Tier B3 : Euclid Collaboration: Yang+26 (2607.03432) explicit LoTSS-DR3 144 MHz cross-match
#             (>5sigma peak threshold ~500 uJy at median rms ~100 uJy/beam; 0/10 Northern z>=7 detected,
#             conservative as an upper bound because LoTSS was used to prioritize candidates).
#   Tier U  : Radio-unmeasured / excluded from radio f_RL denominator (2 Southern Euclid + 1 z=8.129 Euclid).
# Note: Novak+19 (1906.08569) also reports VLA 41 GHz (nu_rest=350 GHz) 3sigma < 17.1 uJy for J1342+0928;
#       to avoid 350 GHz dust/break extrapolation bias, primary bounds restrict to nu_obs <= 3 GHz and
#       report the 41 GHz flat-spectrum check separately.

QUASAR_CATALOG = [
    # (name, z, M1450, dec_deg, sample, tier, [(survey, nu_GHz, S_lim_uJy, is_tierA), ...], ref)
    # --- Pre-Euclid ground-based Type-1 quasars (N=9) ---
    ("J0313-1806",      7.6423, -26.13, -18.11, "Pre-Euclid", "B2",
     [("VLASS-med", 3.0, 500.0, False)], "Wang+21 (2101.03179); Perger+26"),
    ("ULAS J1342+0928", 7.5413, -26.71,  +9.48, "Pre-Euclid", "A+B1",
     [("Keller24-VLA", 1.6, 108.0, False), ("Novak19-FIRST", 1.4, 432.0, True)],
     "Banados+18 (1712.01860); Novak+19 (1906.08569); Keller+24 (2402.08732)"),
    ("J1007+2115",      7.5149, -26.66, +21.26, "Pre-Euclid", "B2",
     [("VLASS-med", 3.0, 500.0, False), ("FIRST", 1.4, 1000.0, False)],
     "Yang+20 (2006.13452); Perger+26"),
    ("ULAS J1120+0641", 7.0848, -26.58,  +6.69, "Pre-Euclid", "A",
     [("Momjian14-VLA", 1.4, 23.1, True)],
     "Mortlock+11; Momjian+14 (1310.7960); Fan+23 (2212.06907)"),
    ("HSC J1243+0100",  7.0749, -24.13,  +1.01, "Pre-Euclid", "B2",
     [("VLASS-med", 3.0, 500.0, False), ("FIRST", 1.4, 1000.0, False)],
     "Matsuoka+19a (1901.10487); Perger+26"),
    ("DELS J0038-1527", 7.0210, -27.01, -15.46, "Pre-Euclid", "B2",
     [("VLASS-med", 3.0, 500.0, False)],
     "Wang+18 (1810.11925); Matsuoka+23 (2305.11225); Perger+26"),
    ("HSC J1330+4234",  7.0200, -25.58, +42.58, "Pre-Euclid", "B2",
     [("LoTSS-DR2", 0.144, 500.0, False), ("VLASS-med", 3.0, 500.0, False), ("FIRST", 1.4, 1000.0, False)],
     "Matsuoka+25 (2508.21229); Perger+26"),
    ("HSC J2356+0017",  7.0100, -25.31,  +0.30, "Pre-Euclid", "B1",
     [("Keller24-VLA", 1.6, 108.0, False), ("VLASS-med", 3.0, 500.0, False), ("FIRST", 1.4, 1000.0, False)],
     "Matsuoka+19b; Matsuoka+23 (2305.11225); Keller+24 (2402.08732)"),
    ("DES J0252-0503",  7.0006, -26.63,  -5.06, "Pre-Euclid", "B2",
     [("VLASS-med", 3.0, 500.0, False), ("FIRST", 1.4, 1000.0, False)],
     "Yang+19; Wang+20 (2004.10877); Perger+26"),
    # --- Euclid 2026a Northern z >= 7.00 quasars (N=10, LoTSS-DR3 cross-matched; 2607.03432 Table 4) ---
    ("EUCL J1729+6410", 7.77,   -25.05, +64.17, "Euclid-26a", "B3",
     [("LoTSS-DR3", 0.144, 500.0, False)], "Euclid: Yang+26 (2607.03432)"),
    ("EUCL J1253+7054", 7.69,   -24.06, +70.91, "Euclid-26a", "B3",
     [("LoTSS-DR3", 0.144, 500.0, False)], "Euclid: Yang+26 (2607.03432)"),
    ("EUCL J1012+6630", 7.61,   -23.98, +66.52, "Euclid-26a", "B3",
     [("LoTSS-DR3", 0.144, 500.0, False)], "Euclid: Yang+26 (2607.03432)"),
    ("EUCL J1355+7000", 7.45,   -25.01, +70.02, "Euclid-26a", "B3",
     [("LoTSS-DR3", 0.144, 500.0, False)], "Euclid: Yang+26 (2607.03432)"),
    ("EUCL J1445+7143", 7.36,   -24.10, +71.73, "Euclid-26a", "B3",
     [("LoTSS-DR3", 0.144, 500.0, False)], "Euclid: Yang+26 (2607.03432)"),
    ("EUCL J1418+6949", 7.35,   -24.00, +69.83, "Euclid-26a", "B3",
     [("LoTSS-DR3", 0.144, 500.0, False)], "Euclid: Yang+26 (2607.03432)"),
    ("EUCL J1631+6259", 7.33,   -24.69, +62.99, "Euclid-26a", "B3",
     [("LoTSS-DR3", 0.144, 500.0, False)], "Euclid: Yang+26 (2607.03432)"),
    ("EUCL J1340+6747", 7.05,   -23.67, +67.79, "Euclid-26a", "B3",
     [("LoTSS-DR3", 0.144, 500.0, False)], "Euclid: Yang+26 (2607.03432)"),
    ("EUCL J1722+5741", 7.01,   -23.93, +57.69, "Euclid-26a", "B3",
     [("LoTSS-DR3", 0.144, 500.0, False)], "Euclid: Yang+26 (2607.03432)"),
    ("EUCL J1614+4528", 7.00,   -23.80, +45.48, "Euclid-26a", "B3",
     [("LoTSS-DR3", 0.144, 500.0, False)], "Euclid: Yang+26 (2607.03432)"),
    # --- Radio-unmeasured / excluded from radio f_RL denominator (N=3) ---
    ("EUCL J0522-5127", 7.50,   -24.75, -51.45, "Euclid-26a", "U", [], "Euclid: Yang+26 (2607.03432)"),
    ("EUCL J0412-5639", 7.17,   -24.41, -56.66, "Euclid-26a", "U", [], "Euclid: Yang+26 (2607.03432)"),
    ("EUCL J1504+6252", 8.129,  -24.08, +62.87, "Euclid-26b", "U", [], "Euclid: Wolf+26 (2611.31385)"),
]


def best_R_limit(entry, alpha_r=-0.75, alpha_opt=-0.50, opt_ratio_override=None,
                 survey_scale=1.0, tierA_only=False):
    _, z, M1450, _, _, _, lims, _ = entry
    best_r = np.inf
    best_surv = "None"
    for sname, nu_GHz, s_uJy, is_tierA in lims:
        if tierA_only and not is_tierA:
            continue
        s_eff = s_uJy if is_tierA else s_uJy * survey_scale
        r_val, _ = compute_R_and_L5(s_eff, nu_GHz, z, M1450, alpha_r=alpha_r,
                                    alpha_opt=alpha_opt, opt_ratio_override=opt_ratio_override)
        if r_val < best_r:
            best_r = r_val
            best_surv = sname
    if not np.isfinite(best_r):
        return np.nan, "None"
    return best_r, best_surv


# ==============================================================================
# 2. CENSORED-DATA LIKELIHOOD & BAYESIAN / FREQUENTIST BOUNDS ON f_RL
# ==============================================================================
def S_dist_free(R_lim):
    return 1.0 if R_lim <= 10.0 else 0.0


def S_pareto(R_lim, gamma=1.0):
    return 1.0 if R_lim <= 10.0 else (10.0 / R_lim)**gamma


def S_trunc_lognorm(R_lim, mu, sig):
    if R_lim <= 10.0:
        return 1.0
    p_gt10 = norm.sf((1.0 - mu) / sig)
    return float(norm.sf((np.log10(R_lim) - mu) / sig) / p_gt10)


RL_SURVIVAL_MODELS = [
    ("Dist-free (R_lim<=10)",       S_dist_free),
    ("R3 Weak-RLQ Pareto(g=1)",     lambda r: S_pareto(r, 1.0)),
    ("R2 Emp High-z LN(1.75,0.45)", lambda r: S_trunc_lognorm(r, 1.75, 0.45)),
    ("R1 Niu+24 LN(2.67,0.55)",     lambda r: S_trunc_lognorm(r, 2.67, 0.55)),
]


def compute_censored_bounds(R_lims, S_func):
    """
    For zero radio-loud detections with upper limits R_lims, the likelihood is
        L(f_RL) = prod_i [1 - f_RL * w_i],   w_i = S_RL(R_lim,i) in [0, 1].
    Returns:
        N_eff      : effective sample size sum_i w_i
        f68_freq   : one-sided frequentist 68.27% upper bound (L(f) = 0.3173)
        f90_freq   : one-sided frequentist 90% upper bound (L(f) = 0.10)
        f95_freq   : one-sided frequentist 95% upper bound (L(f) = 0.05; exact Clopper-Pearson for binary w_i)
        f95_flat   : Bayesian 95% credible upper bound under Uniform(0,1) prior
        f95_jeff   : Bayesian 95% credible upper bound under Jeffreys prior pi(f) propto sqrt(I(f))
    """
    ws = np.array([S_func(r) for r in R_lims], dtype=float)
    ws_pos = ws[ws > 0.0]
    N_eff = float(np.sum(ws_pos))
    assert 0.0 <= N_eff <= len(R_lims) + 1e-12

    if N_eff == 0.0:
        return 0.0, 1.0, 1.0, 1.0, 1.0, 1.0

    def freq_upper(alpha):
        if np.prod(1.0 - ws_pos) >= alpha:
            return 1.0
        return float(brentq(lambda f: float(np.prod(1.0 - f * ws_pos)) - alpha, 0.0, 1.0 - 1e-15))

    f68 = freq_upper(0.31731050786291415)
    f90 = freq_upper(0.10)
    f95 = freq_upper(0.05)

    # Exact change of variable u = sqrt(f) (f = u^2, df = 2 u du) removes the 1/sqrt(f)
    # integrable singularity in the Jeffreys prior at f -> 0+ analytically!
    u_grid = np.linspace(0.0, 1.0 - 1e-9, 25000)
    f_grid = u_grid**2
    one_minus_fw = 1.0 - np.outer(f_grid, ws_pos)
    logL = np.sum(np.log(one_minus_fw), axis=1)
    L = np.exp(logL)

    # Flat prior: pi(f) df = 2 u du
    pdf_flat_u = L * (2.0 * u_grid)
    cdf_flat = cumulative_trapezoid(pdf_flat_u, u_grid, initial=0.0)
    cdf_flat /= cdf_flat[-1]
    f95_flat = float(np.interp(0.95, cdf_flat, f_grid))

    # Exact Jeffreys prior for inhomogeneous Bernoulli:
    # I(f) = (1/f) * sum_i w_i / (1 - f*w_i)  =>  sqrt(I(f)) df = 2 * sqrt(sum_i w_i/(1 - u^2 w_i)) du
    sum_w_over = np.sum(ws_pos[None, :] / one_minus_fw, axis=1)
    pdf_jeff_u = L * (2.0 * np.sqrt(sum_w_over))
    cdf_jeff = cumulative_trapezoid(pdf_jeff_u, u_grid, initial=0.0)
    cdf_jeff /= cdf_jeff[-1]
    f95_jeff = float(np.interp(0.95, cdf_jeff, f_grid))

    return N_eff, f68, f90, f95, f95_flat, f95_jeff


# ==============================================================================
# 3. OPTICAL / UV QLFs & RADIO SPECTRAL MODELS
# ==============================================================================
# Matsuoka+23 (2305.11225 Table 2) binned z=7 QLF: (M_cen, dM, Phi_Gpc3_mag, err, N_obj, V_a_Gpc3)
MATSUOKA23_BINNED = [
    (-23.25, 0.5, 2.50,  1.80,  2,  1.607),
    (-23.75, 0.5, 3.00,  1.50,  4,  2.656),
    (-24.25, 0.5, 3.50,  1.40,  6,  3.386),
    (-24.75, 0.5, 3.20,  1.30,  6,  3.719),
    (-25.25, 0.5, 1.58,  0.91,  3,  3.786),
    (-25.75, 0.5, 0.75,  0.53,  2,  5.336),
    (-26.25, 0.5, 0.63,  0.26,  6, 19.034),
    (-26.75, 0.5, 0.18,  0.10,  3, 34.171),
    (-27.50, 1.0, 0.082, 0.047, 3, 36.563),
]


def phi_matsuoka23(M, z, k=-0.78, model="standard"):
    """Matsuoka+23 (2305.11225 Table 2) z=7 double power-law QLF in Gpc^-3 mag^-1."""
    if model == "standard":
        phi_s, M_s, a, b = 1.35, -25.60, -1.20, -3.34
    elif model == "free_alpha":
        phi_s, M_s, a, b = 4.75, -24.38, +0.58, -2.78
    elif model == "fixed_Mstar":
        phi_s, M_s, a, b = 2.07, -24.90, -1.23, -2.72
    else:
        raise ValueError(f"Unknown QLF model: {model}")
    return (10.0**(k * (z - 7.0)) * phi_s) / (
        10.0**(0.4 * (a + 1.0) * (M - M_s)) + 10.0**(0.4 * (b + 1.0) * (M - M_s))
    )


def phi_kokorev24_jwst(M, z, k=-0.78):
    """Kokorev+24 (2401.09981 Table 3) z~7 JWST LRD/faint-AGN Schechter UVLF in Gpc^-3 mag^-1."""
    phi_s = 5.0e3 * 10.0**(k * (z - 7.0))   # 5e-6 Mpc^-3 mag^-1 = 5e3 Gpc^-3 mag^-1
    M_s = -20.67
    alpha = -1.46
    x = 10.0**(-0.4 * (M - M_s))
    return 0.4 * np.log(10.0) * phi_s * (x**(alpha + 1.0)) * np.exp(-x)


def g_spec(nu_emit_GHz, z, mode="steep", B_uG=100.0):
    """
    Spectral transfer ratio g_spec(nu_emit, z) = L_nu,rest(nu_emit) / L_nu,rest(5 GHz).
    Models:
      steep  : power law alpha_r = -0.75
      interm : power law alpha_r = -0.50
      flat   : power law alpha_r = -0.29 (Gloudemans+21 / Niu+24 fiducial)
      gps5   : smoothly broken GPS turnover at nu_p = 5 GHz rest (alpha_thick=+0.7, alpha_thin=-0.75)
      ic_cmb : steep power law modulated by IC-CMB synchrotron cooling relative to z_ref=6:
               q_IC(z;B) = [1 + (B_CMB(6)/B)^2] / [1 + (B_CMB(z)/B)^2], B_CMB(z)=3.25*(1+z)^2 uG
    """
    if mode == "steep":
        return (nu_emit_GHz / 5.0)**(-0.75)
    if mode == "interm":
        return (nu_emit_GHz / 5.0)**(-0.50)
    if mode == "flat":
        return (nu_emit_GHz / 5.0)**(-0.29)
    if mode == "gps5":
        nu_p, a_th, a_tn = 5.0, +0.70, -0.75
        f = lambda nu: (nu / nu_p)**a_th / (1.0 + (nu / nu_p)**(a_th - a_tn))
        return f(nu_emit_GHz) / f(5.0)
    if mode == "ic_cmb":
        B_cmb_z = 3.25 * (1.0 + z)**2
        B_cmb_6 = 3.25 * (1.0 + 6.0)**2
        q_ic = (1.0 + (B_cmb_6 / B_uG)**2) / (1.0 + (B_cmb_z / B_uG)**2)
        return q_ic * (nu_emit_GHz / 5.0)**(-0.75)
    raise ValueError(f"Unknown spectral mode: {mode}")


def R_min_for_21cm_flux(S_lim_mJy, z, z_abs, M1450, spec_mode="steep", alpha_opt=-0.50, B_uG=100.0):
    """Minimum rest-frame R needed for a quasar at (z, M1450) to exceed S_lim_mJy at 1420.4 MHz/(1+z_abs)."""
    nu_emit = NU_21_GHZ * (1.0 + z) / (1.0 + z_abs)
    g = g_spec(nu_emit, z, mode=spec_mode, B_uG=B_uG)
    dL_cm = dL_Mpc(z) * MPC_CM
    S_cgs = S_lim_mJy * 1e-3 * 1e-23
    L_nu_5_req = (4.0 * np.pi * dL_cm**2 * S_cgs / (1.0 + z)) / g
    L_nu_4400 = L_nu_1450_cgs(M1450) * (4400.0 / 1450.0)**(-alpha_opt)
    return L_nu_5_req / L_nu_4400


def S_RL_vec_trunc_ln(R_req, mu, sig):
    R_eff = np.maximum(R_req, 10.0)
    p_gt10 = norm.sf((1.0 - mu) / sig)
    return norm.sf((np.log10(R_eff) - mu) / sig) / p_gt10


def count_21cm_background(z_abs, S_lim_mJy, area_deg2=FULL_SKY_DEG2, z_max=15.0,
                          M_min=-30.0, M_max=-20.0, k=-0.78, qlf_model="standard",
                          f_RL=0.061, R_mu=1.75, R_sig=0.45, spec_mode="steep",
                          B_uG=100.0, n_z=48, n_M=64):
    if spec_mode == "mix50_gps":
        c1 = count_21cm_background(z_abs, S_lim_mJy, area_deg2, z_max, M_min, M_max, k,
                                   qlf_model, f_RL, R_mu, R_sig, "steep", B_uG, n_z, n_M)
        c2 = count_21cm_background(z_abs, S_lim_mJy, area_deg2, z_max, M_min, M_max, k,
                                   qlf_model, f_RL, R_mu, R_sig, "gps5", B_uG, n_z, n_M)
        return 0.5 * (c1 + c2)
    sr = area_deg2 * (np.pi / 180.0)**2
    xz, wz = np.polynomial.legendre.leggauss(n_z)
    xm, wm = np.polynomial.legendre.leggauss(n_M)
    z_grid = 0.5 * (z_max - z_abs) * xz + 0.5 * (z_max + z_abs)
    w_z = 0.5 * (z_max - z_abs) * wz
    M_grid = 0.5 * (M_max - M_min) * xm + 0.5 * (M_max + M_min)
    w_M = 0.5 * (M_max - M_min) * wm
    total = 0.0
    for z, w_zi in zip(z_grid, w_z):
        dV = dV_dz_dOmega_Gpc3_sr(z) * sr
        phi_M = phi_matsuoka23(M_grid, z, k=k, model=qlf_model)
        R_req = R_min_for_21cm_flux(S_lim_mJy, z, z_abs, M_grid, spec_mode=spec_mode, B_uG=B_uG)
        prob = f_RL * S_RL_vec_trunc_ln(R_req, R_mu, R_sig)
        total += w_zi * dV * float(np.dot(w_M, phi_M * prob))
    return float(total)


# ==============================================================================
# 4. REPRODUCTION OF NIU ET AL. (2024/2025, 2407.18136) HALO-QLF MODEL
# ==============================================================================
def build_niu24_hmf_tables():
    """Precompute Eisenstein & Hu (1999) + Sheth-Tormen (2407.18136 Eqs. 1-4) sigma(M, z=0)."""
    rho_crit0 = 2.77536627e11 * H_P18**2
    rho_m0 = OM_P18 * rho_crit0

    k_grid = np.logspace(-5, 3, 4000)
    wm = OM_P18 * H_P18**2
    wb = OB_P18 * H_P18**2
    f_b = OB_P18 / OM_P18
    Theta27 = 2.7255 / 2.7
    s_eh = 44.5 * np.log(9.83 / wm) / np.sqrt(1.0 + 10.0 * wb**0.75)
    alpha_G = 1.0 - 0.328 * np.log(431.0 * wm) * f_b + 0.38 * np.log(22.3 * wm) * f_b**2
    Gamma_eff = OM_P18 * H_P18 * (alpha_G + (1.0 - alpha_G) / (1.0 + (0.43 * k_grid * s_eh)**4))
    q_eh = (k_grid / H_P18) * Theta27**2 / Gamma_eff
    L0 = np.log(2.0 * np.e + 1.8 * q_eh)
    C0 = 14.2 + 731.0 / (1.0 + 62.5 * q_eh)
    T_eh = L0 / (L0 + C0 * q_eh**2)

    P_raw = (k_grid**NS_P18) * (T_eh**2)

    def sig_from_P(R_Mpc, P_arr):
        x = k_grid * R_Mpc
        W = np.where(x < 1e-4, 1.0 - x**2 / 10.0, 3.0 * (np.sin(x) - x * np.cos(x)) / x**3)
        return np.sqrt(np.trapezoid((k_grid**3) * P_arr * (W**2) / (2.0 * np.pi**2), np.log(k_grid)))

    P0 = P_raw * (SIGMA8_P18 / sig_from_P(8.0 / H_P18, P_raw))**2

    logM_grid = np.linspace(6.5, 15.0, 450)
    M_grid = 10.0**logM_grid
    R_grid = (3.0 * M_grid / (4.0 * np.pi * rho_m0))**(1.0 / 3.0)
    sig0_grid = np.array([sig_from_P(R, P0) for R in R_grid])
    dlnsiginv_dlnM = np.gradient(-np.log(sig0_grid), np.log(M_grid))

    def D_unnorm(z):
        a = 1.0 / (1.0 + z)
        val, _ = quad(lambda ap: 1.0 / (ap * np.sqrt(OM_P18 / ap**3 + OL_P18))**3, 1e-6, a, epsabs=1e-10, epsrel=1e-10)
        return Ez(z) * val

    D0 = D_unnorm(0.0)
    return rho_m0, M_grid, sig0_grid, dlnsiginv_dlnM, D0, D_unnorm


def t_H_yr(z):
    sec_per_yr = 365.25 * 86400.0
    H0_s = H0_P18 * 1e5 / MPC_CM
    val, _ = quad(lambda zp: 1.0 / ((1.0 + zp) * Ez(zp)), z, np.inf, epsabs=1e-10, epsrel=1e-10)
    return (val / H0_s) / sec_per_yr


def S_min_SKA_21cm_Niu_mJy(z):
    """Niu+24/25 Table 2 & Eq. (14): SKA-LOW 100 h, 5 kHz, tau=0.1, S/N=5 threshold."""
    f_MHz = 1420.40575 / (1.0 + z)
    T_gal = 25.0 * (408.0 / f_MHz)**2.75
    T_sys = 40.0 + 1.1 * T_gal
    dS_SI = 2.0 * K_B_SI * T_sys / (419000.0 * np.sqrt(2.0 * 5000.0 * (100.0 * 3600.0)))
    return 5.0 * (dS_SI / 1e-29) / (1.0 - np.exp(-0.1))


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    t0 = time.time()
    print("=" * 86)
    print("PC-001775 VERIFICATION: z > 7 RADIO-LOUD QUASAR DENSITY, f_RL, AND 21-CM FOREST BOUNDS")
    print("=" * 86)

    # --------------------------------------------------------------------------
    # SECTION 1: COSMOLOGY & REST-FRAME R CROSS-CHECK + COMPLETE z >= 7 CENSUS
    # --------------------------------------------------------------------------
    print("\n[SECTION 1] REST-FRAME R VERIFICATION & COMPLETE z >= 7.00 QUASAR CENSUS")
    r1120_a0, _ = compute_R_and_L5(23.1, 1.4, 7.085, -26.6, alpha_r=0.0, alpha_opt=-0.5)
    r1120_am1_5, _ = compute_R_and_L5(23.1, 1.4, 7.085, -26.6, alpha_r=-1.0, alpha_opt=-0.5)
    r1120_14_am1 = r1120_am1_5 * (1.4 / 5.0)**(-1.0)
    L4400_1120 = L_nu_1450_cgs(-26.6) * (4400.0 / 1450.0)**0.5
    r1558_k24, L5_1558_k24 = compute_R_and_L5(122.0, 1.6, 6.11, -27.5, alpha_r=-0.75, alpha_opt=-0.5,
                                              H0=67.66, Om=0.30, Ol=0.70)
    r1558_p18, L5_1558_p18 = compute_R_and_L5(122.0, 1.6, 6.11, -27.5, alpha_r=-0.75, alpha_opt=-0.5)
    nuL44_1558_Lsun = (C_CMS / 4400e-8) * (L_nu_1450_cgs(-27.5) * (4400.0 / 1450.0)**0.5) / LSUN_CGS

    print(f"  Momjian+14 (1310.7960) J1120+0641 check:")
    print(f"    L_nu(4400A) = {L4400_1120:.3e} erg/s/Hz (published: 3.3e31)")
    print(f"    R*_1.4(alpha_r=0) < {r1120_a0:.2f} (published: <0.53); R*_1.4(alpha_r=-1) < {r1120_14_am1:.2f} (published: <4.30)")
    print(f"  Keller+24 (2402.08732 Table 1) J1558-0724 check:")
    print(f"    log L_nu(5GHz) = {np.log10(L5_1558_p18):.2f} W/Hz (published: 25.12), "
          f"log(L4400/Lsun) = {np.log10(nuL44_1558_Lsun):.2f} (published: 13.12), "
          f"R = {r1558_p18:.2f} [K24 cosmo: {r1558_k24:.2f}] (published: 1.8 +/- 0.8)")

    assert abs(L4400_1120 / 3.3e31 - 1.0) < 0.01
    assert abs(r1120_a0 - 0.53) < 0.02
    assert abs(r1120_14_am1 - 4.30) < 0.05
    assert abs(r1558_p18 - 1.8) < 0.1
    assert abs(np.log10(L5_1558_p18) - 25.12) < 0.03

    # Novak+19 41 GHz flat-spectrum check for J1342+0928
    r1342_41_a0, _ = compute_R_and_L5(17.1, 41.0, 7.5413, -26.71, alpha_r=0.0, alpha_opt=-0.5)
    print(f"  Novak+19 (1906.08569) J1342+0928 VLA 41 GHz (nu_rest=350 GHz) flat-spectrum check: R(alpha_r=0) < {r1342_41_a0:.2f}")

    # Print complete 22-quasar catalog with best R_lim across alpha_r
    rc_cat = [e for e in QUASAR_CATALOG if e[5] != "U"]
    un_cat = [e for e in QUASAR_CATALOG if e[5] == "U"]
    assert len(QUASAR_CATALOG) == 22
    assert len(rc_cat) == 19
    assert len(un_cat) == 3

    print(f"\n  Complete Optically/NIR-Selected z >= 7.00 Census: N_total={len(QUASAR_CATALOG)} "
          f"(N_radio_covered={len(rc_cat)}, N_unmeasured={len(un_cat)}, 0 radio detections)")
    print(f"  {'Quasar':16s} {'z':6s} {'M1450':7s} {'Tier':4s} {'BestSurv(-0.75)':14s} "
          f"{'R(-0.75)':>8s} {'R(-0.50)':>8s} {'R(-0.29)':>8s} {'R(0.00)':>8s} {'BestSurv(0.00)':14s}")
    for e in rc_cat:
        r75, s75 = best_R_limit(e, -0.75)
        r50, _ = best_R_limit(e, -0.50)
        r29, _ = best_R_limit(e, -0.29)
        r00, s00 = best_R_limit(e, 0.00)
        print(f"  {e[0]:16s} {e[1]:6.3f} {e[2]:7.2f} {e[5]:4s} {s75:14s} "
              f"{r75:8.2f} {r50:8.2f} {r29:8.2f} {r00:8.2f} {s00:14s}")
    print("  Radio-unmeasured (excluded from radio f_RL denominator):")
    for e in un_cat:
        print(f"    {e[0]:16s} z={e[1]:6.3f}, M1450={e[2]:6.2f}, Dec={e[3]:+6.2f} deg [{e[4]}]")

    # --------------------------------------------------------------------------
    # SECTION 2: BINNED CENSORED-DATA BOUNDS ON f_RL(z, M1450)
    # --------------------------------------------------------------------------
    print("\n[SECTION 2] CENSORED-DATA BOUNDS ON f_RL(z, M1450) AT z >= 7")
    bin_defs = [
        ("All radio-cov 7.0<=z<8.0",      rc_cat),
        ("Redshift 7.0<=z<7.5",           [e for e in rc_cat if 7.0 <= e[1] < 7.5]),
        ("Redshift 7.5<=z<8.0",           [e for e in rc_cat if 7.5 <= e[1] < 8.0]),
        ("Bright M1450<=-25.5",           [e for e in rc_cat if e[2] <= -25.5]),
        ("Interm -25.5<M1450<=-23.5",     [e for e in rc_cat if -25.5 < e[2] <= -23.5]),
    ]
    assert len(bin_defs[1][1]) == 13 and len(bin_defs[2][1]) == 6
    assert len(bin_defs[3][1]) == 7 and len(bin_defs[4][1]) == 12

    results_fRL = {}
    for ar in [-0.75, -0.50, -0.29, 0.00]:
        print(f"\n  --- Radio spectral index alpha_r = {ar:+.2f} (alpha_opt = -0.50) ---")
        for bname, blist in bin_defs:
            if ar != -0.75 and bname != "All radio-cov 7.0<=z<8.0":
                continue
            rlims = [best_R_limit(e, alpha_r=ar)[0] for e in blist]
            print(f"    Bin: {bname} (N={len(blist)}, 0 det)")
            for mname, Sfn in RL_SURVIVAL_MODELS:
                neff, f68, f90, f95, f95f, f95j = compute_censored_bounds(rlims, Sfn)
                results_fRL[(ar, bname, mname)] = (neff, f68, f90, f95, f95f, f95j)
                print(f"      {mname:28s}: N_eff={neff:5.2f} | Freq 68%<{100*f68:5.1f}%, 90%<{100*f90:5.1f}%, "
                      f"95%<{100*f95:5.1f}% | Flat 95%<{100*f95f:5.1f}% | Jeff 95%<{100*f95j:5.1f}%")

    # Verify Clopper-Pearson equivalence for distribution-free binary weights
    neff_df, _, _, f95_df, _, _ = results_fRL[(-0.75, "All radio-cov 7.0<=z<8.0", "Dist-free (R_lim<=10)")]
    assert abs(neff_df - 3.0) < 1e-12
    assert abs(f95_df - (1.0 - 0.05**(1.0 / 3.0))) < 1e-10
    # Verify Jeffreys Beta(0.5, N+0.5) & Flat Beta(1, N+1) equivalence for binary weights
    _, _, _, _, f95_flat_df, f95_jeff_df = results_fRL[(-0.75, "All radio-cov 7.0<=z<8.0", "Dist-free (R_lim<=10)")]
    assert abs(f95_flat_df - beta_dist.ppf(0.95, 1.0, 4.0)) < 1e-5
    assert abs(f95_jeff_df - beta_dist.ppf(0.95, 0.5, 3.5)) < 1e-5

    # Sensitivity checks: alpha_opt, Shang+11 SED, Tier-A-only, and +/-30% survey-median depth shifts
    print("\n  --- Sensitivity Checks on All z >= 7 (N=19, alpha_r=-0.75) ---")
    sens_cases = [
        ("Baseline (a_opt=-0.50, 1.0x)",       -0.50, None,               1.00, False),
        ("a_opt = -0.44 (Vanden Berk+01)",     -0.44, None,               1.00, False),
        ("a_opt = -0.61 (Lusso+15)",           -0.61, None,               1.00, False),
        ("Shang+11 SED (f4400/f1450=1.811)",   -0.50, SHANG11_F4400_F1450, 1.00, False),
        ("Survey limits -30% (deeper)",        -0.50, None,               0.70, False),
        ("Survey limits +30% (shallower)",     -0.50, None,               1.30, False),
        ("Tier A published per-source only",   -0.50, None,               1.00, True),
    ]
    for slbl, aopt, orat, sc, ta in sens_cases:
        rlims_s = [best_R_limit(e, -0.75, aopt, orat, sc, ta)[0] for e in rc_cat]
        rlims_s = [r for r in rlims_s if np.isfinite(r)]
        n_df, _, _, f95_d, _, _ = compute_censored_bounds(rlims_s, S_dist_free)
        n_r2, _, _, f95_2, _, f95j_2 = compute_censored_bounds(rlims_s, lambda r: S_trunc_lognorm(r, 1.75, 0.45))
        n_r1, _, _, f95_1, _, f95j_1 = compute_censored_bounds(rlims_s, lambda r: S_trunc_lognorm(r, 2.67, 0.55))
        print(f"    {slbl:34s} (N={len(rlims_s):2d}): N_def={n_df:4.1f} (95%<{100*f95_d:5.1f}%) | "
              f"R2 N_eff={n_r2:5.2f} (95%<{100*f95_2:5.1f}%, J<{100*f95j_2:4.1f}%) | "
              f"R1 N_eff={n_r1:5.2f} (95%<{100*f95_1:5.1f}%, J<{100*f95j_1:4.1f}%)")

    # Consistency p-values with z~6 anchors & Jiang+07 decline
    print("\n  --- Consistency with z ~ 5-6.7 Anchors & Jiang+07 Evolution (N=19, alpha_r=-0.75) ---")
    rlims_all75 = [best_R_limit(e, -0.75)[0] for e in rc_cat]
    ws_r2 = np.array([S_trunc_lognorm(r, 1.75, 0.45) for r in rlims_all75])
    ws_r1 = np.array([S_trunc_lognorm(r, 2.67, 0.55) for r in rlims_all75])
    # Jiang+07 at z=7.3, M2500=-25.5 (M1450~-25.2): log[f/(1-f)] = -0.132 - 2.052*log10(8.3) - 0.183*(0.5)
    log_odds_j07 = -0.132 - 2.052 * np.log10(1.0 + 7.3) - 0.183 * (-25.5 + 26.0)
    f_jiang07_z73 = 10.0**log_odds_j07 / (1.0 + 10.0**log_odds_j07)
    for lbl, f_hyp in [
        ("Keller+24 z~6.15 KM (3.8%)",          0.038),
        ("Gloudemans+26 z~4.7-6.7 (6.1%)",      0.061),
        ("Liu+21 z~6 KM (7.3%)",                0.073),
        ("Banados+15 z~6 KM (8.1%)",            0.081),
        ("Niu+24 constant fiducial (10.0%)",    0.100),
        ("Jiang+07 at z=7.3, M2500=-25.5",      f_jiang07_z73),
    ]:
        p0_r2 = float(np.prod(1.0 - f_hyp * ws_r2))
        p0_r1 = float(np.prod(1.0 - f_hyp * ws_r1))
        print(f"    {lbl:34s} (f={100*f_hyp:5.2f}%): P(0 det | R2) = {p0_r2:.3f}, P(0 det | R1) = {p0_r1:.3f}")

    # JWST faint BL-AGN / LRD radio-silence bounds (M1450 in [-22, -17])
    print("\n  --- JWST Faint BL-AGN / LRD Radio-Silence Bounds (-22 <= M1450 <= -17) ---")
    # Individual non-detection bounds (Gloudemans+25, 2501.04912):
    # COSMOS N=593 (VLA 3 GHz 5sig=11.5 uJy, MIGHTEE 1.3 GHz 5sig=17.5 uJy), GOODS-S N=86 (MIGHTEE 5sig=9.5 uJy)
    # 0 radio-loud detections out of 679 (only 1 RQ detection PRIMER-COS 3866 at z=4.66, R~0.5).
    # Kokorev+24 Table 2: 69/260 (26.5%) of LRDs lie at 6.5 < z < 8.5 -> ~180 in COSMOS+GOODS-S, 69 conservative.
    f95_jwst_all = 1.0 - 0.05**(1.0 / 679.0)
    f95_jwst_z7_est = 1.0 - 0.05**(1.0 / 180.0)
    f95_jwst_z7_cons = 1.0 - 0.05**(1.0 / 69.0)
    R_vla_m20_75, _ = compute_R_and_L5(11.5, 3.0, 7.5, -20.0, alpha_r=-0.75, alpha_opt=-0.50)
    R_mig_m20_75, _ = compute_R_and_L5(17.5, 1.3, 7.5, -20.0, alpha_r=-0.75, alpha_opt=-0.50)
    R_vla_m20_29, _ = compute_R_and_L5(11.5, 3.0, 7.5, -20.0, alpha_r=-0.29, alpha_opt=-0.50)
    # Unweighted MEAN stack Markov bounds (strictly valid for unweighted linear mean stacks!):
    # Mazzolari+24 (2412.04224, N=37 GOODS-N BLAGN): mean 3 GHz 3sigma < 0.45 uJy (rms 0.15 uJy)
    # Perger+24 (2411.19518, N=919 LRDs, 2989 VLASS maps): mean 3 GHz 3sigma < 8.8 uJy (rms 2.9 uJy)
    R_maz_mean_m20, _ = compute_R_and_L5(0.45, 3.0, 7.5, -20.0, alpha_r=-0.75, alpha_opt=-0.50)
    R_maz_mean_m20_50, _ = compute_R_and_L5(0.45, 3.0, 7.5, -20.0, alpha_r=-0.50, alpha_opt=-0.50)
    R_maz_mean_m21, _ = compute_R_and_L5(0.45, 3.0, 7.5, -21.0, alpha_r=-0.75, alpha_opt=-0.50)
    # Expected mean <R>_RL for R2 and R1 (truncated log-normal expectation)
    def mean_R_trunc_ln(mu, sig):
        # E[10^X | X >= 1] for X ~ N(mu, sig^2)
        ln10 = np.log(10.0)
        z0 = (1.0 - mu) / sig
        return float(np.exp(ln10 * mu + 0.5 * (ln10 * sig)**2) * norm.sf(z0 - ln10 * sig) / norm.sf(z0))

    mean_R_r2 = mean_R_trunc_ln(1.75, 0.45)
    mean_R_r1 = mean_R_trunc_ln(2.67, 0.55)
    print(f"    Individual 0/679 COSMOS+GOODS-S (Gloudemans+25): f(S_1.3>17.5uJy) < {100*f95_jwst_all:.2f}% (all z), "
          f"< {100*f95_jwst_z7_est:.2f}% (N~180 at z>6.5), < {100*f95_jwst_z7_cons:.2f}% (conservative N=69)")
    print(f"    At z=7.5, M1450=-20: VLA-COSMOS 5sig(11.5uJy) -> R_lim={R_vla_m20_75:.1f} (a=-0.75) / {R_vla_m20_29:.1f} (a=-0.29); "
          f"MIGHTEE 5sig(17.5uJy) -> R_lim={R_mig_m20_75:.1f} (a=-0.75)")
    print(f"    Unweighted MEAN stack (Mazzolari+24, 3 GHz 3sig < 0.45 uJy) at z=7.5:")
    print(f"      M1450=-20: <R> < {R_maz_mean_m20:.1f} (a=-0.75) / < {R_maz_mean_m20_50:.1f} (a=-0.50); M1450=-21: <R> < {R_maz_mean_m21:.1f} (a=-0.75)")
    print(f"      Truncated log-normal means: E[R|R2] = {mean_R_r2:.1f}, E[R|R1] = {mean_R_r1:.1f}")
    print(f"      Markov bound f_RL <= <R>_mean / E[R|RL] at z=7.5, M1450=-20 (a=-0.75): "
          f"< {100*R_maz_mean_m20/mean_R_r2:.1f}% (R2), < {100*R_maz_mean_m20/mean_R_r1:.2f}% (R1)")
    print(f"    Note: Gloudemans+25 COSMOS median stack gives median R < 2 (a=-0.7), confirming the bulk (>50%) is RQ.")

    # VLASS J0410-0139 (z=6.9964) blazar beaming consistency check
    print("\n  --- Boundary Radio-Selected Blazar VLASS J0410-0139 (z=6.9964; 2407.07236, 2609.05628) ---")
    Gamma_min = 9.7
    N_parent_min = 2.0 * Gamma_min**2
    V_dels_nvss = V_comoving_Gpc3(6.5, 7.2, 14000.0)   # ~14,000 deg^2 DELS+NVSS overlap
    rho_blazar = 1.0 / V_dels_nvss
    rho_parent_min = N_parent_min / V_dels_nvss
    rho_opt_m256 = quad(lambda M: phi_matsuoka23(M, 7.0, k=-0.78), -29.0, -25.6)[0]
    print(f"    Gamma > {Gamma_min} (delta > 19.3, theta < 3 deg) -> 2*Gamma^2 > {N_parent_min:.0f} parent jets per blazar")
    print(f"    V(6.5<z<7.2, 14,000 deg^2) = {V_dels_nvss:.1f} Gpc^3 -> rho_blazar ~ {rho_blazar:.4f} Gpc^-3, "
          f"rho_parent > {rho_parent_min:.2f} Gpc^-3 vs Matsuoka+23 rho_opt(M<-25.6, z=7) = {rho_opt_m256:.2f} Gpc^-3")
    print(f"    Because rho_parent ({rho_parent_min:.2f}) > rho_opt ({rho_opt_m256:.2f}), parent sources must be "
          f"predominantly intrinsically radio-weak (R_intr < 10, de-boosted by delta > 19.3) and/or dust-obscured!")

    # --------------------------------------------------------------------------
    # SECTION 3: BINNED COMOVING LUMINOSITY FUNCTION Phi_RL(M1450, z) (7 < z < 12)
    # --------------------------------------------------------------------------
    print("\n[SECTION 3] COMOVING LUMINOSITY FUNCTION Phi_RL(M1450, z) ACROSS 7 < z < 12")
    # Survey volumes & 2026 observational optical QLF anchors
    V_e26_70_75 = V_comoving_Gpc3(7.0, 7.5, 3000.0)
    V_e26_75_80 = V_comoving_Gpc3(7.5, 8.0, 3000.0)
    V_e26_80_85 = V_comoving_Gpc3(8.0, 8.5, 3644.0)
    V_vhs_80_100 = V_comoving_Gpc3(8.0, 10.0, 20000.0)
    V_vhs_100_120 = V_comoving_Gpc3(10.0, 12.0, 20000.0)
    print(f"  2026 Empirical Optical Anchors:")
    print(f"    Euclid 2026a (3,000 deg^2): 7.0-7.5 V={V_e26_70_75:.2f} Gpc^3 (N=8, M=-25.0..-23.7 -> Phi_opt >= {8/(V_e26_70_75*2.0):.3f} Gpc^-3 mag^-1)")
    print(f"    Euclid 2026a (3,000 deg^2): 7.5-8.0 V={V_e26_75_80:.2f} Gpc^3 (N=4, M=-25.1..-24.0 -> Phi_opt >= {4/(V_e26_75_80*2.0):.3f} Gpc^-3 mag^-1)")
    print(f"    Euclid 2026b (3,644 deg^2): 8.0-8.5 V={V_e26_80_85:.2f} Gpc^3 (N=1, J1504+6252 M=-24.08 -> Phi_opt >= {1/(V_e26_80_85*2.0):.4f} Gpc^-3 mag^-1)")
    print(f"    VHS null (20,000 deg^2, M<-26): 8-10 V={V_vhs_80_100:.1f} Gpc^3 (rho_opt < {2.9957/V_vhs_80_100:.4f} Gpc^-3 95% CL); "
          f"10-12 V={V_vhs_100_120:.1f} Gpc^3 (rho_opt < {2.9957/V_vhs_100_120:.4f} Gpc^-3 95% CL)")

    # Print explicit binned Phi_opt and Phi_RL table across (z, M1450) bins!
    # Units: Gpc^-3 mag^-1 (bin-averaged over dz and dM)
    z_bins = [(7.0, 7.5), (7.5, 8.0), (8.0, 9.0), (9.0, 10.0), (10.0, 12.0)]
    M_bins_T1 = [(-27.5, -25.5, "Bright [-27.5,-25.5]"),
                 (-25.5, -23.5, "Interm [-25.5,-23.5]"),
                 (-23.5, -21.5, "Faint  [-23.5,-21.5]")]

    # Representative f_RL upper bounds from Section 2 (alpha_r = -0.75):
    #   z in [7,7.5]: R2 95% < 28.6%, R1 95% < 21.6%, all-z>=7 R2 95% < 20.5%
    #   z in [7.5,8]: R2 95% < 48.2% (N=6!), all-z>=7 R2 95% < 20.5%
    #   Benchmarks: Keller+24 3.8%, Gloudemans+26 6.1%, 95% upper (all z>=7 R2: 20.5%; dist-free: 63.2%)
    f95_all_R2 = results_fRL[(-0.75, "All radio-cov 7.0<=z<8.0", "R2 Emp High-z LN(1.75,0.45)")][3]
    f95_all_R1 = results_fRL[(-0.75, "All radio-cov 7.0<=z<8.0", "R1 Niu+24 LN(2.67,0.55)")][3]
    f95_all_DF = results_fRL[(-0.75, "All radio-cov 7.0<=z<8.0", "Dist-free (R_lim<=10)")][3]

    print(f"\n  Binned Comoving Type-1 Quasar & Radio-Loud Luminosity Function [Gpc^-3 mag^-1]")
    print(f"  (Anchored to Matsuoka+23 standard DPL at z=7, k=-0.78; bracketed by k in [-1.10, -0.70])")
    print(f"  {'z bin':11s} {'M1450 bin':21s} {'Phi_opt(k=-.78)':>15s} {'[k=-1.10, -.70]':>21s} "
          f"{'Phi_RL(3.8%)':>12s} {'Phi_RL(6.1%)':>12s} {'Phi_RL<95%(R2)':>14s} {'Phi_RL<95%(DF)':>14s}")
    for z1, z2 in z_bins:
        for M1, M2, Mlbl in M_bins_T1:
            def avg_phi(kv):
                val, _ = quad(lambda z: quad(lambda M: phi_matsuoka23(M, z, k=kv), M1, M2)[0], z1, z2)
                return val / ((z2 - z1) * (M2 - M1))
            p78 = avg_phi(-0.78)
            p110 = avg_phi(-1.10)
            p70 = avg_phi(-0.70)
            # For z > 8, no direct Type-1 radio sample exists -> use conservative 95% upper bound from z>=7 R2 & k=-0.70 (upper)
            f_up_r2 = f95_all_R2
            f_up_df = f95_all_DF if z2 <= 8.0 else 1.0  # for z > 8, distribution-free f_RL <= 100%
            # Note: upper bound at k=-0.70 (slowest optical decline)
            print(f"  [{z1:4.1f},{z2:4.1f}] {Mlbl:21s} {p78:15.4e} [{p110:8.2e}, {p70:8.2e}] "
                  f"{0.038*p78:12.3e} {0.061*p78:12.3e} {f_up_r2*p70:14.3e} {f_up_df*p70:14.3e}")

    # Also print JWST faint-AGN / LRD bin [-22, -17] for 7 < z < 12
    print(f"\n  JWST Faint BL-AGN / LRD Bin (M1450 in [-22, -17], Kokorev+24 Schechter UVLF [Gpc^-3 mag^-1]):")
    print(f"  {'z bin':11s} {'Phi_JWST(k=-.78)':>16s} {'Phi_JWST(k=0)':>14s} {'Phi_RL<R2_indiv':>16s} {'Phi_RL<R1_Markov':>16s}")
    for z1, z2 in z_bins:
        p_j78 = quad(lambda z: quad(lambda M: phi_kokorev24_jwst(M, z, k=-0.78), -22.0, -17.0)[0], z1, z2)[0] / ((z2 - z1) * 5.0)
        p_j00 = quad(lambda z: quad(lambda M: phi_kokorev24_jwst(M, z, k=0.0), -22.0, -17.0)[0], z1, z2)[0] / ((z2 - z1) * 5.0)
        # Upper bound on strong-RLQ fraction (S_1.3>17.5 uJy -> R > ~340) from 0/180 (<1.65%) & R1 Markov (<0.77% at M=-20)
        f_r1_markov = R_maz_mean_m20 / mean_R_r1
        print(f"  [{z1:4.1f},{z2:4.1f}] {p_j78:16.3e} {p_j00:14.3e} {f95_jwst_z7_est*p_j00:16.3e} {f_r1_markov*p_j00:16.3e}")

    # --------------------------------------------------------------------------
    # SECTION 4: 21-CM FOREST BACKGROUND COUNTS N(>S_lim, z > z_abs)
    # --------------------------------------------------------------------------
    print("\n[SECTION 4] ALL-SKY (41,253 deg^2) 21-CM FOREST COUNTS N(>S_lim, z > z_abs) AT 1420.4 MHz/(1+z_abs)")
    print("  Fiducial Type-1 Benchmark: Matsuoka+23 std QLF (k=-0.78), f_RL=6.1% (Gloudemans+26), Emp High-z LN(1.75,0.45)")
    flux_grid = [0.01, 0.1, 1.0, 3.0, 5.0, 10.0]
    zabs_grid = [7.0, 8.0, 9.0, 10.0, 11.0, 12.0]
    spec_list = [
        ("S1 Steep power-law (alpha_r=-0.75)",     "steep",     100.0),
        ("S2a Interm power-law (alpha_r=-0.50)",   "interm",    100.0),
        ("S2b Flat power-law (alpha_r=-0.29)",     "flat",      100.0),
        ("S3a 50% Steep + 50% GPS (nu_p=5 GHz)",   "mix50_gps", 100.0),
        ("S3b 100% GPS turnover (nu_p=5 GHz)",     "gps5",      100.0),
        ("S4a IC-CMB quenched (B=300 uG core)",    "ic_cmb",    300.0),
        ("S4b IC-CMB quenched (B=100 uG)",         "ic_cmb",    100.0),
        ("S4c IC-CMB quenched (B=30 uG lobe)",     "ic_cmb",     30.0),
    ]
    allsky_table = {}
    for slbl, smode, Bval in spec_list:
        print(f"\n  Model: {slbl}")
        print(f"  {'z_abs':>5s} {'nu_obs':>8s} | {'0.01 mJy':>9s} {'0.1 mJy':>9s} {'1 mJy':>9s} {'3 mJy':>9s} {'5 mJy':>9s} {'10 mJy':>9s}")
        for za in zabs_grid:
            nu_obs = 1420.40575 / (1.0 + za)
            cs = [count_21cm_background(za, s, FULL_SKY_DEG2, spec_mode=smode, B_uG=Bval) for s in flux_grid]
            allsky_table[(smode, Bval, za)] = cs
            print(f"  {za:5.1f} {nu_obs:6.1f}MHz | {cs[0]:9.2f} {cs[1]:9.2f} {cs[2]:9.3f} {cs[3]:9.4f} {cs[4]:9.4f} {cs[5]:9.5f}")
            # Assert monotonic flux ordering
            for j in range(len(cs) - 1):
                assert cs[j] >= cs[j + 1] - 1e-12

    # Quadrature convergence check: double Gauss-Legendre nodes (48x64 -> 96x128)
    c_std = count_21cm_background(7.0, 3.0, FULL_SKY_DEG2, spec_mode="steep", n_z=48, n_M=64)
    c_hi  = count_21cm_background(7.0, 3.0, FULL_SKY_DEG2, spec_mode="steep", n_z=96, n_M=128)
    rel_quad_err = abs(c_std - c_hi) / c_hi
    print(f"\n  Quadrature convergence check (z_abs=7, 3 mJy, steep): GL(48x64)={c_std:.6f}, GL(96x128)={c_hi:.6f}, rel_err={rel_quad_err:.2e}")
    assert rel_quad_err < 1e-6

    # Full observational bracket (lower benchmark to 95% CL upper bound) at S_lim = 1 mJy & 3 mJy (all-sky & SKA-LOW)
    print("\n  --- Full Observational Envelope on N(>S_lim, z > z_abs) [All-sky | SKA-LOW 10,313 deg^2] ---")
    print("  Lower : k=-0.92, f_RL=3.8% (Keller+24), Emp-R, IC-CMB(B=100 uG) or GPS5")
    print("  Fid   : k=-0.78, f_RL=6.1% (Gloudemans+26), Emp-R, 50% steep + 50% GPS")
    print("  Up-R2 : k=-0.70, f_RL=20.5% (95% CL R2), Emp-R, steep (-0.75)")
    print("  Up-R1 : k=-0.70, f_RL=15.2% (95% CL R1), Niu-R(2.67,0.55), steep (-0.75)")
    for S_lim in [0.1, 1.0, 3.0, 10.0]:
        print(f"\n  Flux limit S_lim = {S_lim:g} mJy:")
        print(f"    {'z_abs':>5s} | {'Lower (All|SKA)':>19s} | {'Fiducial (All|SKA)':>19s} | {'95%Up-R2 (All|SKA)':>19s} | {'95%Up-R1 (All|SKA)':>19s}")
        for za in [7.0, 8.0, 9.0, 10.0, 12.0]:
            lo = min(
                count_21cm_background(za, S_lim, FULL_SKY_DEG2, k=-0.92, f_RL=0.038, R_mu=1.75, R_sig=0.45, spec_mode="gps5"),
                count_21cm_background(za, S_lim, FULL_SKY_DEG2, k=-0.92, f_RL=0.038, R_mu=1.75, R_sig=0.45, spec_mode="ic_cmb", B_uG=100.0),
            )
            fi = count_21cm_background(za, S_lim, FULL_SKY_DEG2, k=-0.78, f_RL=0.061, R_mu=1.75, R_sig=0.45, spec_mode="mix50_gps")
            u2 = count_21cm_background(za, S_lim, FULL_SKY_DEG2, k=-0.70, f_RL=f95_all_R2, R_mu=1.75, R_sig=0.45, spec_mode="steep")
            u1 = count_21cm_background(za, S_lim, FULL_SKY_DEG2, k=-0.70, f_RL=f95_all_R1, R_mu=2.67, R_sig=0.55, spec_mode="steep")
            assert lo <= fi <= u2 <= u1 + 1e-12
            f_ska = SKA_AREA_DEG2 / FULL_SKY_DEG2
            print(f"    {za:5.1f} | {lo:8.3f} | {lo*f_ska:8.3f} | {fi:8.3f} | {fi*f_ska:8.3f} | {u2:8.3f} | {u2*f_ska:8.3f} | {u1:8.3f} | {u1*f_ska:8.3f}")

    # --------------------------------------------------------------------------
    # SECTION 5: DIRECT 144 MHz LoTSS-DR3 EMPIRICAL CEILING & 4-FACTOR AUDIT OF 2407.18136
    # --------------------------------------------------------------------------
    print("\n[SECTION 5] DIRECT 144 MHz LoTSS-DR3 EMPIRICAL BOUND & AUDIT OF NIU ET AL. (2407.18136)")
    # 5A. Direct model-independent 144 MHz LoTSS-DR3 ceiling at 7 < z < 8:
    # 0/10 Northern Euclid z>=7 quasars + 0/1 HSC J1330+4234 in LoTSS = 0/11 above S_144 = 0.50 mJy!
    f144_cp_10 = 1.0 - 0.05**(1.0 / 10.0)
    f144_cp_11 = 1.0 - 0.05**(1.0 / 11.0)
    f144_jf_11 = float(beta_dist.ppf(0.95, 0.5, 11.5))
    # Total UV-selected Type-1 quasars M1450 <= -23.5 in 7.0 <= z <= 8.0 (Matsuoka+23 std, k=-0.78):
    sr_all = FULL_SKY_DEG2 * (np.pi / 180.0)**2
    N_opt_all_78 = sr_all * quad(lambda z: dV_dz_dOmega_Gpc3_sr(z) * quad(lambda M: phi_matsuoka23(M, z, k=-0.78), -30.0, -23.5)[0], 7.0, 8.0)[0]
    N_opt_ska_78 = N_opt_all_78 * (SKA_AREA_DEG2 / FULL_SKY_DEG2)
    print(f"  5A. Direct spectral-index-independent 144 MHz LoTSS-DR3 empirical ceiling (7 <= z <= 8):")
    print(f"      LoTSS-DR3 144 MHz directly overlaps nu_obs(21cm) = 178-142 MHz for z_abs = 7-9!")
    print(f"      Observed 0/10 Northern Euclid (0/11 incl. J1330+4234) > 0.50 mJy:")
    print(f"        f(S_144 > 0.50 mJy | M1450<=-23.5, 7<=z<=8) < {100*f144_cp_10:.1f}% (0/10 CP 95%) / "
          f"< {100*f144_cp_11:.1f}% (0/11 CP 95%) / < {100*f144_jf_11:.1f}% (0/11 Jeff 95%)")
    print(f"      Total Matsuoka+23 Type-1 quasars (M1450<=-23.5, 7<=z<=8): {N_opt_all_78:.1f} all-sky ({N_opt_ska_78:.1f} in SKA-LOW)")
    print(f"      -> Direct empirical ceiling N_SKA(S_144 > 0.50 mJy, M<=-23.5, 7<=z<=8) < {N_opt_ska_78*f144_cp_11:.1f} (CP 95%) "
          f"/ < {N_opt_ska_78*f144_jf_11:.1f} (Jeff 95%) — at 6x DEEPER flux than Niu+24's 3 mJy!")

    # 5B. Exact reproduction of Niu+24/25 (2407.18136) HMF QLF & SKA-LOW 21-cm forest counts
    rho_m0, M_hmf, sig0_hmf, dlnsiginv_dlnM, D0_hmf, D_unnorm_fn = build_niu24_hmf_tables()
    nu_1450 = C_CMS / 1450e-8

    def phi_Niu24(z, tq_yr=10.0**5.5, A=10.0**6.8, lam_Edd=1.0):
        Dz = D_unnorm_fn(z) / D0_hmf
        sig_z = sig0_hmf * Dz
        dc = 1.686
        f_st = (0.322 * np.sqrt(3.0 / (2.0 * np.pi)) * (dc / sig_z)
                * (1.0 + (4.0 * sig_z**2 / (3.0 * dc**2))**0.3)
                * np.exp(-3.0 * dc**2 / (8.0 * sig_z**2)))
        dn_dlnM_Gpc3 = f_st * (rho_m0 / M_hmf) * dlnsiginv_dlnM * 1e9
        Dq = tq_yr / t_H_yr(z)
        M_BH = A * (M_hmf / 1.5e12)**(5.0 / 3.0) * (1.0 + z)**2.5
        L_bol = lam_Edd * 1.26e38 * M_BH
        log_L5100 = (np.log10(L_bol) - np.log10(0.75) - 4.89) / 0.91
        Lnu_1450 = (1.86 * 10.0**log_L5100) / nu_1450
        M1450 = -2.5 * np.log10(Lnu_1450 / (4.0 * np.pi * (10.0 * PC_CM)**2 * 3631e-23))
        dM_dlnM = np.abs(np.gradient(M1450, np.log(M_hmf)))
        return M1450, Dq * dn_dlnM_Gpc3 / dM_dlnM

    print("\n  5B. Exact Reproduction & Audit of Niu et al. (2407.18136) Halo-QLF:")
    M_n68, p_n68 = phi_Niu24(6.8, tq_yr=10.0**5.48)
    M_n7, p_n7 = phi_Niu24(7.0, tq_yr=10.0**5.5)
    M_n8, p_n8 = phi_Niu24(8.0, tq_yr=10.0**5.5)
    M_n9, p_n9 = phi_Niu24(9.0, tq_yr=10.0**5.5)
    p_n68_m2325 = float(np.interp(-23.25, M_n68[::-1], p_n68[::-1]))
    p_n7_m22 = float(np.interp(-22.0, M_n7[::-1], p_n7[::-1]))
    p_m23_m22 = phi_matsuoka23(-22.0, 7.0, k=-0.78)
    print(f"      Faint-end overshoot at z=6.8, M1450=-23.25: Phi_Niu = {p_n68_m2325:.2f} vs Matsuoka+23 = 2.50 +/- 1.80 ({p_n68_m2325/2.50:.1f}x)")
    print(f"      Faint-end overshoot at z=7.0, M1450=-22.00: Phi_Niu = {p_n7_m22:.2f} vs Matsuoka+23 std = {p_m23_m22:.2f} ({p_n7_m22/p_m23_m22:.1f}x)")
    for Mt in [-26.0, -24.0, -22.0, -20.0]:
        v7 = float(np.interp(Mt, M_n7[::-1], p_n7[::-1]))
        v9 = float(np.interp(Mt, M_n9[::-1], p_n9[::-1]))
        keff = 0.5 * np.log10(v9 / v7)
        print(f"      Niu+24 effective redshift decline k_eff(z=7->9) at M1450={Mt:5.1f}: {keff:+.3f} (vs Wang+19 k = -0.78)")

    # Check Niu+24 predicted Euclid 8.0-8.5 yield over 3,644 deg^2 (-25.5 <= M <= -23.5) vs observed N=1!
    sr_e8 = 3644.0 * (np.pi / 180.0)**2
    z_e8 = np.linspace(8.0, 8.5, 15)
    dN_e8_niu = []
    for z in z_e8:
        Ma, pa = phi_Niu24(z, tq_yr=10.0**5.5)
        mask = (Ma >= -25.5) & (Ma <= -23.5)
        dN_e8_niu.append(dV_dz_dOmega_Gpc3_sr(z) * sr_e8 * np.trapezoid(pa[mask][::-1], Ma[mask][::-1]))
    N_e8_niu = float(np.trapezoid(dN_e8_niu, z_e8))
    N_e8_m23 = sr_e8 * quad(lambda z: dV_dz_dOmega_Gpc3_sr(z) * quad(lambda M: phi_matsuoka23(M, z, k=-0.78), -25.5, -23.5)[0], 8.0, 8.5)[0]
    print(f"      Euclid 2026b (3,644 deg^2, 8.0<z<8.5, -25.5<=M<=-23.5): Observed N=1 (J1504+6252) | "
          f"Matsuoka+23 (k=-0.78): {N_e8_m23:.2f} | Niu+24 HMF QLF: {N_e8_niu:.1f} ({N_e8_niu/N_e8_m23:.1f}x higher!)")

    # SKA-LOW threshold verification against Niu+24/25
    S_ska_6 = S_min_SKA_21cm_Niu_mJy(6.0)
    S_ska_9 = S_min_SKA_21cm_Niu_mJy(9.0)
    print(f"      SKA-LOW 21-cm forest threshold (2407.18136 Table 2): S_min(z=6) = {S_ska_6:.3f} mJy (pub: ~1.3 mJy), "
          f"S_min(z=9) = {S_ska_9:.3f} mJy (pub: ~3 mJy)")
    assert abs(S_ska_6 - 1.31) < 0.05 and abs(S_ska_9 - 3.12) < 0.15

    # Reproduce Niu+24/25 SKA-LOW counts using their exact S_min(z) AND fixed 3 mJy
    def N_Niu_exact_SKA(z1, z2, alpha_r=-0.29, f_RL=0.10, fixed_S_mJy=None, M_cut_faint=+5.0):
        sr = SKA_AREA_DEG2 * (np.pi / 180.0)**2
        zs = np.linspace(z1, z2, 24)
        dN = np.zeros_like(zs)
        for iz, z in enumerate(zs):
            Ma, pa = phi_Niu24(z, tq_yr=10.0**5.5)
            S_mJy = S_min_SKA_21cm_Niu_mJy(z) if fixed_S_mJy is None else fixed_S_mJy
            # In Niu+24, each source is evaluated at its own 21-cm frequency nu_obs = 1420.4/(1+z) -> nu_emit = 1.4204 GHz
            g = (NU_21_GHZ / 5.0)**alpha_r
            dL_cm = dL_Mpc(z) * MPC_CM
            L5_req = (4.0 * np.pi * dL_cm**2 * (S_mJy * 1e-3 * 1e-23) / (1.0 + z)) / g
            L4400 = L_nu_1450_cgs(Ma) * SHANG11_F4400_F1450
            R_req = L5_req / L4400
            prob = f_RL * norm.sf((np.log10(np.maximum(R_req, 10.0)) - 2.67) / 0.55)
            mask = Ma <= M_cut_faint
            dN[iz] = dV_dz_dOmega_Gpc3_sr(z) * sr * np.trapezoid((pa * prob * mask)[::-1], Ma[::-1])
        return float(np.trapezoid(dN, zs))

    n_niu_78_29_sz = N_Niu_exact_SKA(7.0, 8.0, -0.29, 0.10, fixed_S_mJy=None)
    n_niu_78_75_sz = N_Niu_exact_SKA(7.0, 8.0, -0.75, 0.10, fixed_S_mJy=None)
    n_niu_9p_29_sz = N_Niu_exact_SKA(9.0, 12.0, -0.29, 0.10, fixed_S_mJy=None)
    n_niu_9p_75_sz = N_Niu_exact_SKA(9.0, 12.0, -0.75, 0.10, fixed_S_mJy=None)
    n_niu_78_75_3  = N_Niu_exact_SKA(7.0, 8.0, -0.75, 0.10, fixed_S_mJy=3.0)
    n_niu_9p_75_3  = N_Niu_exact_SKA(9.0, 15.0, -0.75, 0.10, fixed_S_mJy=3.0)
    n_niu_9p_75_3_bright = N_Niu_exact_SKA(9.0, 15.0, -0.75, 0.10, fixed_S_mJy=3.0, M_cut_faint=-23.5)
    frac_faint_9p = 1.0 - n_niu_9p_75_3_bright / n_niu_9p_75_3

    print(f"      Reproduced Niu+24/25 SKA-LOW (10,313 deg^2) with exact S_min(z):")
    print(f"        7<z<8: {n_niu_78_29_sz:.1f} (a=-0.29), {n_niu_78_75_sz:.1f} (a=-0.75) [Niu+24 SKAhistogram: ~310 / ~620]")
    print(f"        z>9  : {n_niu_9p_29_sz:.1f} (a=-0.29), {n_niu_9p_75_sz:.1f} (a=-0.75) [Niu+24 Abstract/Fig: ~19 / ~43; ~12-28 in 9-9.5]")
    print(f"      Fraction of Niu+24 z>9 (>3 mJy, a=-0.75) counts from FAINT M1450 > -23.5: {100*frac_faint_9p:.1f}%!")
    assert frac_faint_9p > 0.70

    # 5C. Step-by-step 4-factor decomposition at SKA-LOW (10,313 deg^2), fixed S > 3 mJy, alpha_r = -0.75
    print("\n  5C. 4-Factor Quantitative Decomposition vs Niu+24/25 (SKA-LOW 10,313 deg^2, S > 3 mJy):")
    s0_78, s0_9p = n_niu_78_75_3, n_niu_9p_75_3
    s1_78 = count_21cm_background(7.0, 3.0, SKA_AREA_DEG2, z_max=8.0, k=-0.78, f_RL=0.100, R_mu=2.67, R_sig=0.55, spec_mode="steep")
    s1_9p = count_21cm_background(9.0, 3.0, SKA_AREA_DEG2, z_max=15.0, k=-0.78, f_RL=0.100, R_mu=2.67, R_sig=0.55, spec_mode="steep")
    s2_78 = count_21cm_background(7.0, 3.0, SKA_AREA_DEG2, z_max=8.0, k=-0.78, f_RL=0.100, R_mu=1.75, R_sig=0.45, spec_mode="steep")
    s2_9p = count_21cm_background(9.0, 3.0, SKA_AREA_DEG2, z_max=15.0, k=-0.78, f_RL=0.100, R_mu=1.75, R_sig=0.45, spec_mode="steep")
    s3_78 = count_21cm_background(7.0, 3.0, SKA_AREA_DEG2, z_max=8.0, k=-0.78, f_RL=0.061, R_mu=1.75, R_sig=0.45, spec_mode="steep")
    s3_9p = count_21cm_background(9.0, 3.0, SKA_AREA_DEG2, z_max=15.0, k=-0.78, f_RL=0.061, R_mu=1.75, R_sig=0.45, spec_mode="steep")
    s4a_78 = count_21cm_background(7.0, 3.0, SKA_AREA_DEG2, z_max=8.0, k=-0.78, f_RL=0.061, R_mu=1.75, R_sig=0.45, spec_mode="mix50_gps")
    s4a_9p = count_21cm_background(9.0, 3.0, SKA_AREA_DEG2, z_max=15.0, k=-0.78, f_RL=0.061, R_mu=1.75, R_sig=0.45, spec_mode="mix50_gps")
    s4b_78 = count_21cm_background(7.0, 3.0, SKA_AREA_DEG2, z_max=8.0, k=-0.78, f_RL=0.061, R_mu=1.75, R_sig=0.45, spec_mode="ic_cmb", B_uG=100.0)
    s4b_9p = count_21cm_background(9.0, 3.0, SKA_AREA_DEG2, z_max=15.0, k=-0.78, f_RL=0.061, R_mu=1.75, R_sig=0.45, spec_mode="ic_cmb", B_uG=100.0)

    steps = [
        ("Step 0: Niu+24 HMF QLF + R1(2.67,0.55) + f=10% + steep",   s0_78,  s0_9p,  1.0,          1.0),
        ("Step 1: Replace HMF QLF -> Matsuoka+23 std (k=-0.78)",     s1_78,  s1_9p,  s0_78/s1_78,  s0_9p/s1_9p),
        ("Step 2: Replace R1(2.67,0.55) -> Emp high-z R2(1.75,0.45)",s2_78,  s2_9p,  s1_78/s2_78,  s1_9p/s2_9p),
        ("Step 3: Replace f_RL=10% -> Gloudemans+26 6.1%",           s3_78,  s3_9p,  s2_78/s3_78,  s2_9p/s3_9p),
        ("Step 4a: Add 50% GPS spectral turnover (nu_p=5 GHz)",      s4a_78, s4a_9p, s3_78/s4a_78, s3_9p/s4a_9p),
        ("Step 4b: Replace steep -> IC-CMB quenched (B=100 uG)",     s4b_78, s4b_9p, s3_78/s4b_78, s3_9p/s4b_9p),
    ]
    print(f"    {'Stage':58s} | {'N(7<z<8)':>8s} {'Ratio':>7s} | {'N(z>9)':>8s} {'Ratio':>7s}")
    for lbl, n78, n9p, r78, r9p in steps:
        print(f"    {lbl:58s} | {n78:8.2f} {r78:6.2f}x | {n9p:8.4f} {r9p:6.2f}x")
    print(f"    Cumulative reduction Step 0 -> Step 4a (50% GPS): {s0_78/s4a_78:.0f}x (7<z<8), {s0_9p/s4a_9p:.0f}x (z>9)")
    print(f"    Cumulative reduction Step 0 -> Step 4b (IC-CMB) : {s0_78/s4b_78:.0f}x (7<z<8), {s0_9p/s4b_9p:.0f}x (z>9)")

    # 5D. JWST faint-AGN / LRD 21-cm forest ceiling (checking whether LRDs can rescue Niu+24!)
    def count_jwst_21cm(z_abs, S_mJy, f_rl, rm, rs, k_jwst=-0.78):
        sr = SKA_AREA_DEG2 * (np.pi / 180.0)**2
        zs = np.linspace(z_abs, 15.0, 50)
        Ms = np.linspace(-23.0, -17.0, 70)
        dN = np.zeros_like(zs)
        for iz, z in enumerate(zs):
            R_req = R_min_for_21cm_flux(S_mJy, z, z_abs, Ms, spec_mode="steep")
            prob = f_rl * S_RL_vec_trunc_ln(R_req, rm, rs)
            dN[iz] = dV_dz_dOmega_Gpc3_sr(z) * sr * np.trapezoid(phi_kokorev24_jwst(Ms, z, k=k_jwst) * prob, Ms)
        return float(np.trapezoid(dN, zs))

    jw_r2_7 = count_jwst_21cm(7.0, 3.0, f95_jwst_z7_est, 1.75, 0.45, k_jwst=-0.78)
    jw_r2_9 = count_jwst_21cm(9.0, 3.0, f95_jwst_z7_est, 1.75, 0.45, k_jwst=-0.78)
    jw_r1_7 = count_jwst_21cm(7.0, 3.0, R_maz_mean_m20 / mean_R_r1, 2.67, 0.55, k_jwst=-0.78)
    jw_r1_9 = count_jwst_21cm(9.0, 3.0, R_maz_mean_m20 / mean_R_r1, 2.67, 0.55, k_jwst=-0.78)
    jw_r1_9_k0 = count_jwst_21cm(9.0, 3.0, R_maz_mean_m20 / mean_R_r1, 2.67, 0.55, k_jwst=0.0)
    print("\n  5D. JWST Faint-AGN / LRD 21-cm Forest Ceiling (SKA-LOW 10,313 deg^2, S > 3 mJy, alpha_r=-0.75):")
    print(f"      Emp-R2 + 0/180 individual bound (f<1.65%, k=-0.78): N(z>7) < {jw_r2_7:.3f}, N(z>9) < {jw_r2_9:.5f}")
    print(f"      Niu-R1 + Mazzolari+24 mean-stack Markov bound (f<{100*R_maz_mean_m20/mean_R_r1:.2f}%, k=-0.78): "
          f"N(z>7) < {jw_r1_7:.2f}, N(z>9) < {jw_r1_9:.3f} (no-evol k=0: N(z>9) < {jw_r1_9_k0:.2f})")

    # Final consistency assertions
    assert s0_78 > 200.0 and s0_9p > 20.0
    assert s1_78 < 20.0 and s1_9p < 0.5
    assert s4a_9p < 0.05 and s4b_9p < 0.01
    assert jw_r2_9 < 0.01 and jw_r1_9 < 0.5

    elapsed = time.time() - t0
    print("\n" + "=" * 86)
    print(f"ALL ASSERTIONS PASSED CLEANLY. Runtime: {elapsed:.2f} s")
    print("=" * 86)


if __name__ == "__main__":
    main()
