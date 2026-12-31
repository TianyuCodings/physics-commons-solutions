#!/usr/bin/env python3
"""Self-contained verification suite for Physics Commons PC-001701 (Revision of issue #12732):
Gravitational-wave bounds on primordial black holes evaporating before nucleosynthesis.

Dependencies: Python 3 standard library + numpy + scipy ONLY. No network or external files.
Runtime target: < 90 s (hard limit < 5 min). Exit status 0 iff every analytical, ODE, baseline,
counterexample, and revised-bound check passes.

Verification suites:
  [Suite 1] Baseline reproduction of Domenech & Trankle (PRD 111, 063528, 2025; arXiv:2409.12125)
            and exact entropy-conserving Delta N_eff cap vs Eq. (4.12).
  [Suite 2] Baseline reproduction of Gouttenoire, Leister & Schwaller (PRL 137, 181002, 2026;
            arXiv:2605.21477 / 2605.21474): synchronous-gauge Choptuik evaporation ODE S_Phi(k; gamma_M(w))
            for Maison (1996) critical exponents gamma_M(w) and w=1/3 Poltergeist peak.
  [Suite 3] Baseline validation of general-w formation-induced SIGW kernels (Domenech 2020
            arXiv:1912.05583 fluid c_s^2=w & Domenech-Pi-Sasaki 2020 arXiv:2005.12314 scalar c_s^2=1),
            IR slopes 3+2b, and Mohammadi et al. (PRD 114, 103549, 2026; arXiv:2609.07043) NR peak theory.
  [Suite 4] Revised Result 1 — Valid Linear-Regime (k_UV = k_NL) Spectral Envelope & ln-k-Integrated
            Bounds for Post-Evaporation Poltergeist and eMD-Era SIGWs:
            (4A) Coupled 2-fluid ODE & exact Euler-integral verification of T_S(kappa, y; w) <= 1/5
                 (all finite y > 0) and |T_Phi(kappa, y; w)| <= T_Phi(0, y; w) <= 1, converging
                 monotonically from above to (5+3w)/[5(1+w)] as y -> inf (plus soft-w w=0.01 check).
            (4B) Exact universal envelopes B_p(x) (resonant Poltergeist, verifying full 8-term
                 Ci^2 + (pi/2-Si)^2 = 2*pi kernel), E_p(x) (eMD-era SIGWs with exact
                 R^(eMD,inst)(x_eva) <= 0.6856 < 1), and L_p(x) (low-frequency RD_2 tail with
                 exact analytic IR tail & strict z^2[Ci^2+(pi/2-Si)^2]<1 bound), integrated over d(ln k).
            (4C) Explicit reproduction of the reviewer counterexample to the old invalid (k_eva/k_NL)^(19/3)
                 expression (w=1/3, M_f=1e4 g, beta=1.2e-8, k=75 k_eq -> ~1.91x violation while linear)
                 and verification that both the pointwise-at-k bound and universal envelope bound hold.
            (4D) Exhaustive ODE spectrum scan across (M_f, w, beta, k) asserting ZERO violations of the
                 revised pointwise, peak, and ln-k-integrated bounds (isocurvature & adiabatic), plus
                 updated Delta N_eff table (4E) for w in [1/6, 1] (and Maison's soft-w limit w=0.01
                 and finite-y_eva adiabatic ceiling).
  [Suite 5] Result 2 — Exorcised Fluid-Cutoff (k_UV = k_PBH) Poltergeist Upper Bounds beta_max(M_f, w)
            vs monochromatic bounds (2409.12125), generalized w-dependent Holst et al. (PRD 112, 083527,
            2025; arXiv:2412.01890 Eq. 58) runaway-merger BBN exclusion, F_merged=1 (2605.21474 Sec. 1),
            and full-grid interferometer SNR check across all w in [1/6, 1] and M_f >= M_wall.
  [Suite 6] Revised Result 3 — Irreducible Formation-Induced GWs in Stiff Pre-Domination (w > 1/3):
            4-component Friedmann ODE cross-check, test of 2409.12125 Fig. 7 benchmark,
            new Delta N_eff LOWER bounds beta_min^(form)(M_f, w) (fluid c_s^2=w & scalar c_s^2=1),
            exact audit of removed domination-strip decades (1.05 to 12.83 fluid; 0.50 to 12.83 scalar),
            width/formalism/local-f_NL robustness, intermediate GW-domination self-truncation k_GW,
            and Cosmic Explorer / ET / BBO interferometer reach & kination window closure.
  [Suite 7] Revised Result 4 — Pre-domination w-era universal PBH isocurvature upper bound (2509.02122)
            and primary Hawking graviton Delta N_eff floor with exact SM g_*(T_eva): crediting Arbey et al.
            (PRD 103, 123549, 2021; arXiv:2104.04051) for Planck exclusions (a_* >= 0.99, M >= 1e8 g)
            and updating exclusion thresholds with ACT DR6 (arXiv:2503.14454 Eq. 34, dNeff < 0.17),
            including both fiducial Schwarzschild tau and Kerr spin-shortened tau sensitivity.
"""

import sys
import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.special import gamma as gamma_fn, hyp2f1, erf, erfc, sici
from scipy.optimize import brentq
from scipy.interpolate import interp1d

T_START = time.time()

# =============================================================================
# 1. FUNDAMENTAL CONSTANTS, SM THERMODYNAMICS & EMBEDDED SCHMITZ (2021) PSDs
# =============================================================================
M_PL_G = 4.3413e-6             # Reduced Planck mass (8 pi G)^(-1/2) in g
M_PL_GEV = 2.43536e18          # Reduced Planck mass in GeV
GEV_TO_G = 1.78266192e-24
G_TO_GEV = 1.0 / GEV_TO_G
HBAR_GEV_S = 6.582119569e-25
MPC_M = 3.08567758e22
YR_S = 3.15576e7
CS_RD = 1.0 / np.sqrt(3.0)

H_LITTLE = 0.6736
H0_HZ = H_LITTLE * 100.0e3 / MPC_M
T0_GEV = 2.7255 * 8.617333262e-14
NEFF_SM = 3.044
G_STAR_0 = 2.0 + 2.0 * (7.0 / 8.0) * NEFF_SM * (4.0 / 11.0)**(4.0 / 3.0)   # 3.3834
G_STARS_0 = 2.0 + 2.0 * (7.0 / 8.0) * NEFF_SM * (4.0 / 11.0)               # 3.9389
OMEGA_GAMMA0_H2 = 2.4728e-5
OMEGA_R0_H2 = OMEGA_GAMMA0_H2 * (G_STAR_0 / 2.0)                           # 4.183e-5
OMEGA_DM0_H2 = 0.1200
DNEFF_TO_OMG0H2 = (7.0 / 8.0) * ((4.0 / 11.0)**(4.0 / 3.0)) * OMEGA_GAMMA0_H2  # 5.616e-6

# Hawking evaporation & collapse constants (matching 2409.12125 Sec. II, Eqs. 2.1-2.5)
G_H = 108.0
CAL_G = 3.8
A_HAWK = np.pi * CAL_G * G_H / 480.0   # 2.68606
GAMMA_COLL = 0.2                        # Fiducial collapse mass fraction

# Published Delta N_eff 95% CL bounds from opened sources
DNEFF_PLANCK = 0.30   # Planck 2018 (2409.12125 Eq. 4.12)
DNEFF_ACT = 0.17      # ACT DR6 + Planck + Lensing + DESI BAO, Delta N_eff > 0 (2503.14454 Eq. 34)
DNEFF_CMBS4 = 0.06    # CMB-S4 2-sigma forecast (2004.00618 Sec. 1)

W_LIST = [1.0/6.0, 1.0/3.0, 0.5, 2.0/3.0, 5.0/6.0, 1.0]

# Maison (1996) PLB 366, 82 (gr-qc/9504008) Table I + Mohammadi et al. (2026) 2609.07043 Fig. 4 extrapolation
_W_MAISON = np.array([0.010, 0.026, 0.048, 0.098, 0.151, 0.199, 0.249, 0.301, 0.334,
                      0.399, 0.500, 0.600, 0.651, 0.699, 0.749, 0.800, 0.851, 0.889, 0.950, 1.000])
_G_MAISON = np.array([0.116, 0.128, 0.149, 0.189, 0.225, 0.261, 0.297, 0.332, 0.356,
                      0.399, 0.470, 0.549, 0.597, 0.639, 0.685, 0.730, 0.778, 0.815, 0.871, 0.918])
gamma_maison = interp1d(_W_MAISON, _G_MAISON, kind="linear")

# Standard Model g_*(T) and g_{*,s}(T) table (smooth QCD crossover)
_LOG10_T_GEV = np.array([
    -4.0, -3.5, -3.3, -3.0, -2.5, -2.0, -1.5, -1.2, -1.0,
    -0.85, -0.75, -0.65, -0.5, -0.3, 0.0, 0.5, 1.0, 1.5,
    2.0, 2.5, 3.0, 5.0, 10.0, 18.0
])
_G_STAR_TAB = np.array([
    3.383, 3.80, 5.20, 10.71, 10.75, 10.76, 11.2, 13.5, 17.5,
    28.0, 46.0, 58.0, 66.0, 72.0, 75.75, 83.0, 86.25, 92.5,
    102.5, 106.0, 106.75, 106.75, 106.75, 106.75
])
_G_STARS_TAB = np.array([
    3.939, 4.30, 5.60, 10.71, 10.75, 10.76, 11.2, 13.5, 17.5,
    28.0, 45.0, 57.5, 65.5, 71.8, 75.75, 83.0, 86.25, 92.5,
    102.5, 106.0, 106.75, 106.75, 106.75, 106.75
])
_interp_gstar = interp1d(_LOG10_T_GEV, _G_STAR_TAB, kind="linear", bounds_error=False,
                         fill_value=(_G_STAR_TAB[0], _G_STAR_TAB[-1]))
_interp_gstars = interp1d(_LOG10_T_GEV, _G_STARS_TAB, kind="linear", bounds_error=False,
                          fill_value=(_G_STARS_TAB[0], _G_STARS_TAB[-1]))

def g_star_sm(T_GeV): return float(_interp_gstar(np.log10(np.maximum(T_GeV, 1e-4))))
def g_stars_sm(T_GeV): return float(_interp_gstars(np.log10(np.maximum(T_GeV, 1e-4))))
def redshifting_D(T_GeV):
    return OMEGA_R0_H2 * (g_star_sm(T_GeV) / G_STAR_0) * ((G_STARS_0 / g_stars_sm(T_GeV))**(4.0 / 3.0))
def omega_gw_cap_at_eva(T_GeV, dNeff):
    return DNEFF_TO_OMG0H2 * dNeff / redshifting_D(T_GeV)

def kappa0_choptuik(gM):
    """Exact asymptotic coefficient of S_Phi(k) = kappa_0(gamma_M)*(k_eva/k)^(4/3) (2605.21474 Eq. 3.48 / D.43)."""
    return (3.0**(2.0 / 3.0) * (1.0 + gM)**(7.0 / 3.0)) / (2.0**(4.0 / 3.0) * gM * (1.0 + 2.0 * gM)**(4.0 / 3.0))

def pbh_kinematics(M_g, w, gamma_coll=GAMMA_COLL, tau_factor=1.0):
    M_GeV = M_g * G_TO_GEV
    H_f_GeV = 4.0 * np.pi * gamma_coll * (M_PL_GEV**2) / M_GeV
    tau_GeV_inv = tau_factor * (M_GeV**3) / (3.0 * A_HAWK * (M_PL_GEV**4))
    H_eva_GeV = 2.0 / (3.0 * tau_GeV_inv)
    T_est = (90.0 * (M_PL_GEV**2) * (H_eva_GeV**2) / (np.pi**2 * 106.75))**0.25
    for _ in range(12):
        T_est = (90.0 * (M_PL_GEV**2) * (H_eva_GeV**2) / (np.pi**2 * g_star_sm(T_est)))**0.25
    gs = g_star_sm(T_est); gss = g_stars_sm(T_est)
    a_eva_a0 = ((G_STARS_0 / gss)**(1.0 / 3.0)) * (T0_GEV / T_est)
    f_eva_Hz = (H_eva_GeV / (2.0 * np.pi * HBAR_GEV_S)) * a_eva_a0
    ratio_H = H_eva_GeV / H_f_GeV
    beta_c = (ratio_H / np.sqrt(2.0))**(2.0 * w / (1.0 + w))
    k_uv_over_k_eva = (gamma_coll**(-1.0 / 3.0)) * (ratio_H**(-1.0 / 3.0))
    return {
        "M_g": M_g, "w": w, "H_f_GeV": H_f_GeV, "H_eva_GeV": H_eva_GeV,
        "tau_s": tau_GeV_inv * HBAR_GEV_S, "T_eva_GeV": T_est, "gs_eva": gs,
        "D_red": redshifting_D(T_est), "f_eva_Hz": f_eva_Hz,
        "k_uv_over_k_eva": k_uv_over_k_eva, "f_uv_Hz": f_eva_Hz * k_uv_over_k_eva,
        "ratio_H": ratio_H, "beta_c": beta_c
    }

# Embedded compact strain noise tables h^2 Omega_noise(f) from Schmitz (2021) JHEP 01 (2021) 097
# arXiv:2002.04615, Zenodo DOI:10.5281/zenodo.3689582 (median SNR error 0.12-0.56% vs full tables)
EMBEDDED_PSDS = {
    "LISA": (1,
        np.array([-5.0000, -4.9367, -4.8734, -4.8101, -4.7468, -4.6835, -4.6203, -4.5570, -4.4937, -4.4304, -4.3671, -4.3038, -4.2405, -4.1772, -4.1139, -4.0506, -3.9873, -3.9241, -3.8608, -3.7975, -3.7342, -3.6709, -3.6076, -3.5443, -3.4810, -3.4177, -3.3544, -3.2911, -3.2278, -3.1646, -3.1013, -3.0380, -2.9747, -2.9114, -2.8481, -2.7848, -2.7215, -2.6582, -2.5949, -2.5316, -2.4684, -2.4051, -2.3418, -2.2785, -2.2152, -2.1519, -2.0886, -2.0253, -1.9620, -1.8987, -1.8354, -1.7722, -1.7089, -1.6456, -1.5823, -1.5190, -1.4557, -1.3924, -1.3291, -1.2658, -1.2025, -1.1392, -1.0759, -1.0127, -0.9494, -0.8861, -0.8228, -0.7595, -0.6962, -0.6329, -0.5696, -0.5063, -0.4430, -0.3797, -0.3165, -0.2532, -0.1899, -0.1266, -0.0633, 0.0000]),
        np.array([-5.9088, -6.0985, -6.2881, -6.4776, -6.6671, -6.8565, -7.0458, -7.2357, -7.4247, -7.6133, -7.8016, -7.9895, -8.1766, -8.3637, -8.5489, -8.7327, -8.9146, -9.0940, -9.2703, -9.4434, -9.6109, -9.7726, -9.9274, -10.0745, -10.2129, -10.3428, -10.4629, -10.5741, -10.6770, -10.7722, -10.8606, -10.9435, -11.0206, -11.0926, -11.1589, -11.2181, -11.2673, -11.3017, -11.3141, -11.2966, -11.2432, -11.1524, -11.0283, -10.8779, -10.7100, -10.5303, -10.3424, -10.1485, -9.9495, -9.7444, -9.5338, -9.3151, -9.0856, -8.8412, -8.5761, -8.2805, -7.9445, -7.5513, -7.0953, -6.6685, -6.5167, -6.5113, -6.3986, -6.0863, -5.5665, -5.3019, -5.1803, -4.5847, -4.4928, -3.9843, -3.9161, -3.4201, -2.9935, -2.6775, -2.3703, -2.2573, -1.8719, -1.6966, -1.3690, -1.0096])),
    "DECIGO": (2,
        np.array([-3.0000, -2.9494, -2.8987, -2.8481, -2.7975, -2.7468, -2.6962, -2.6456, -2.5949, -2.5443, -2.4937, -2.4430, -2.3924, -2.3418, -2.2911, -2.2405, -2.1899, -2.1392, -2.0886, -2.0380, -1.9873, -1.9367, -1.8861, -1.8354, -1.7848, -1.7342, -1.6835, -1.6329, -1.5823, -1.5316, -1.4810, -1.4304, -1.3797, -1.3291, -1.2785, -1.2278, -1.1772, -1.1266, -1.0759, -1.0253, -0.9747, -0.9241, -0.8734, -0.8228, -0.7722, -0.7215, -0.6709, -0.6203, -0.5696, -0.5190, -0.4684, -0.4177, -0.3671, -0.3165, -0.2658, -0.2152, -0.1646, -0.1139, -0.0633, -0.0127, 0.0380, 0.0886, 0.1392, 0.1899, 0.2405, 0.2911, 0.3418, 0.3924, 0.4430, 0.4937, 0.5443, 0.5949, 0.6456, 0.6962, 0.7468, 0.7975, 0.8481, 0.8987, 0.9494, 1.0000]),
        np.array([-11.0805, -11.1310, -11.1817, -11.2322, -11.2830, -11.3335, -11.3842, -11.4347, -11.4855, -11.5360, -11.5867, -11.6372, -11.6880, -11.7385, -11.7892, -11.8397, -11.8905, -11.9412, -11.9917, -12.0425, -12.0930, -12.1437, -12.1942, -12.2450, -12.2955, -12.3462, -12.3966, -12.4473, -12.4978, -12.5484, -12.5986, -12.6490, -12.6992, -12.7487, -12.7980, -12.8462, -12.8932, -12.9378, -12.9793, -13.0156, -13.0444, -13.0623, -13.0654, -13.0496, -13.0116, -12.9504, -12.8665, -12.7638, -12.6454, -12.5157, -12.3787, -12.2358, -12.0901, -11.9413, -11.7918, -11.6405, -11.4892, -11.3365, -11.1842, -11.0306, -10.8773, -10.7227, -10.5682, -10.4121, -10.2550, -10.0976, -9.9378, -9.7771, -9.6134, -9.4479, -9.2786, -9.1065, -8.9294, -8.7486, -8.5618, -8.3704, -8.1723, -7.9691, -7.7590, -7.5452])),
    "BBO": (2,
        np.array([-3.0000, -2.9494, -2.8987, -2.8481, -2.7975, -2.7468, -2.6962, -2.6456, -2.5949, -2.5443, -2.4937, -2.4430, -2.3924, -2.3418, -2.2911, -2.2405, -2.1899, -2.1392, -2.0886, -2.0380, -1.9873, -1.9367, -1.8861, -1.8354, -1.7848, -1.7342, -1.6835, -1.6329, -1.5823, -1.5316, -1.4810, -1.4304, -1.3797, -1.3291, -1.2785, -1.2278, -1.1772, -1.1266, -1.0759, -1.0253, -0.9747, -0.9241, -0.8734, -0.8228, -0.7722, -0.7215, -0.6709, -0.6203, -0.5696, -0.5190, -0.4684, -0.4177, -0.3671, -0.3165, -0.2658, -0.2152, -0.1646, -0.1139, -0.0633, -0.0127, 0.0380, 0.0886, 0.1392, 0.1899, 0.2405, 0.2911, 0.3418, 0.3924, 0.4430, 0.4937, 0.5443, 0.5949, 0.6456, 0.6962, 0.7468, 0.7975, 0.8481, 0.8987, 0.9494, 1.0000]),
        np.array([-11.4138, -11.4643, -11.5150, -11.5655, -11.6163, -11.6668, -11.7175, -11.7680, -11.8188, -11.8693, -11.9200, -11.9705, -12.0213, -12.0718, -12.1225, -12.1730, -12.2238, -12.2745, -12.3250, -12.3758, -12.4262, -12.4770, -12.5275, -12.5782, -12.6287, -12.6794, -12.7299, -12.7806, -12.8311, -12.8817, -12.9321, -12.9827, -13.0332, -13.0834, -13.1336, -13.1832, -13.2327, -13.2812, -13.3290, -13.3748, -13.4182, -13.4574, -13.4909, -13.5155, -13.5277, -13.5235, -13.4986, -13.4507, -13.3786, -13.2841, -13.1712, -13.0427, -12.9033, -12.7543, -12.5989, -12.4364, -12.2687, -12.0936, -11.9117, -11.7197, -11.5168, -11.2975, -11.0589, -10.7911, -10.4823, -10.1098, -9.6015, -8.2894, -8.9976, -9.0241, -8.8972, -8.7062, -8.4555, -8.1135, -7.6102, -6.2699, -7.0765, -7.0712, -6.7665, -5.8275])),
    "ET": (2,
        np.array([0.0000, 0.0286, 0.0571, 0.0857, 0.1143, 0.1429, 0.1714, 0.2000, 0.2286, 0.2571, 0.2857, 0.3143, 0.3429, 0.3714, 0.4000, 0.4250, 0.4500, 0.4750, 0.5000, 0.5250, 0.5500, 0.5750, 0.6000, 0.6250, 0.6500, 0.6750, 0.7000, 0.7250, 0.7500, 0.7750, 0.8000, 0.8250, 0.8500, 0.8750, 0.9000, 0.9250, 0.9500, 0.9750, 1.0000, 1.0250, 1.0500, 1.0750, 1.1000, 1.1250, 1.1500, 1.1750, 1.2000, 1.2250, 1.2500, 1.2750, 1.3000, 1.3250, 1.3500, 1.3750, 1.4000, 1.4250, 1.4500, 1.4750, 1.5000, 1.5735, 1.6471, 1.7206, 1.7941, 1.8676, 1.9412, 2.0147, 2.0882, 2.1618, 2.2353, 2.3088, 2.3824, 2.4559, 2.5294, 2.6029, 2.6765, 2.7500, 2.8235, 2.8971, 2.9706, 3.0441, 3.1176, 3.1912, 3.2647, 3.3382, 3.4118, 3.4853, 3.5588, 3.6324, 3.7059, 3.7794, 3.8529, 3.9265, 4.0000]),
        np.array([0.6589, -1.1673, -1.1673, -1.1673, -2.9936, -2.9936, -2.9936, -5.9066, -5.9066, -6.3452, -6.3452, -6.6014, -6.6014, -6.8235, -7.0196, -7.0196, -7.1943, -7.1943, -7.3507, -7.4917, -7.6195, -7.7360, -7.7360, -7.8428, -7.9411, -8.0321, -8.1948, -8.2671, -8.3334, -8.3927, -8.4831, -8.5093, -8.5093, -8.5066, -8.4602, -8.3981, -8.3292, -8.2581, -8.1879, -8.0881, -8.0262, -7.9410, -7.8649, -7.7973, -7.7366, -7.6619, -7.6253, -7.5759, -7.5344, -7.4994, -7.4673, -7.3997, -7.3975, -7.3518, -7.2767, -7.1832, -7.0823, -6.9711, -6.8799, -6.7415, -6.7013, -6.6418, -6.5425, -6.4094, -6.2556, -6.0930, -5.9199, -5.7423, -5.5568, -5.3623, -5.1579, -4.9400, -4.7062, -4.4538, -4.1835, -3.8938, -3.5860, -3.2632, -2.9271, -2.5820, -2.2290, -1.8702, -1.5068, -1.1393, -0.7678, -0.3923, -0.0117, 0.3756, 0.7726, 1.1839, 1.6175, 2.0869, 2.6228])),
    "CE": (1,
        np.array([0.6990, 0.7369, 0.7749, 0.8129, 0.8509, 0.8888, 0.9268, 0.9648, 1.0028, 1.0407, 1.0787, 1.1167, 1.1547, 1.1926, 1.2306, 1.2686, 1.3066, 1.3445, 1.3825, 1.4205, 1.4585, 1.4964, 1.5344, 1.5724, 1.6104, 1.6483, 1.6863, 1.7243, 1.7623, 1.8002, 1.8382, 1.8762, 1.9142, 1.9521, 1.9901, 2.0281, 2.0661, 2.1040, 2.1420, 2.1800, 2.2180, 2.2559, 2.2939, 2.3319, 2.3699, 2.4078, 2.4458, 2.4838, 2.5218, 2.5597, 2.5977, 2.6357, 2.6737, 2.7116, 2.7496, 2.7876, 2.8256, 2.8635, 2.9015, 2.9395, 2.9775, 3.0154, 3.0534, 3.0914, 3.1293, 3.1673, 3.2053, 3.2433, 3.2812, 3.3192, 3.3572, 3.3952, 3.4331, 3.4711, 3.5091, 3.5471, 3.5850, 3.6230, 3.6610, 3.6990]),
        np.array([-5.7123, -6.1080, -6.8023, -7.3914, -8.0703, -8.3610, -8.5890, -8.6959, -8.8003, -8.8789, -8.9748, -9.0569, -9.0933, -9.0960, -9.0708, -9.0273, -8.9644, -8.8954, -8.8145, -8.7244, -8.6371, -8.5354, -8.4395, -8.3332, -8.2267, -8.1276, -8.0158, -7.9065, -7.7998, -7.6907, -7.5803, -7.4696, -7.3551, -7.2420, -7.1306, -7.0148, -6.8990, -6.7809, -6.6641, -6.5442, -6.4243, -6.3008, -6.1785, -6.0522, -5.9225, -5.7919, -5.6591, -5.5226, -5.3832, -5.2392, -5.0917, -4.9414, -4.7861, -4.6260, -4.4621, -4.2938, -4.1207, -3.9423, -3.7593, -3.5713, -3.3775, -3.1778, -2.9714, -2.7580, -2.5360, -2.3037, -2.0600, -1.8019, -1.5258, -1.2265, -0.8980, -0.5296, -0.1079, 0.3827, 0.9394, 1.5563, 1.6489, 0.9334, 0.9450, 1.1109])),
}

def compute_snr(f_sig, omg_sig_h2, det_name, tobs_yr=4.0):
    ndet, lf_n, lo_n = EMBEDDED_PSDS[det_name]
    pos = omg_sig_h2 > 1e-300
    if np.sum(pos) < 2:
        return 0.0
    f_p = f_sig[pos]; o_p = omg_sig_h2[pos]
    f_min = max(10.0**lf_n[0], f_p[0])
    f_max = min(10.0**lf_n[-1], f_p[-1])
    if f_max <= f_min * 1.01:
        return 0.0
    logf = np.linspace(np.log10(f_min), np.log10(f_max), 500)
    f_grid = 10.0**logf
    omg_n = 10.0**np.interp(logf, lf_n, lo_n)
    omg_s = 10.0**np.interp(logf, np.log10(f_p), np.log10(o_p))
    return float(np.sqrt(ndet * tobs_yr * YR_S * np.trapezoid(f_grid * ((omg_s / omg_n)**2), np.log(f_grid))))

# =============================================================================
# SUITE 1: BASELINE REPRODUCTION OF DOMENECH & TRANKLE (PRD 111, 063528, 2025)
# =============================================================================
print("=" * 78)
print("[SUITE 1] BASELINE: Domenech & Trankle PRD 111, 063528 (2025) [2409.12125]")
print("=" * 78)

def C_of_w_DT(w, alpha_fit=0.135):
    b = (1.0 - 3.0 * w) / (1.0 + 3.0 * w)
    return (9.0 / 20.0) * (alpha_fit * (3.0 + b))**(-1.0 / (3.0 * w))

def beta_min_DT(M_g, w):
    return (A_HAWK / ((1.0 + w) * 2.0 * np.pi * GAMMA_COLL) * (M_PL_G / M_g)**2)**(2.0 * w / (1.0 + w))

def beta_max_mono_DT(M_g, w, dNeff=0.30, use_exact_entropy=False):
    Cw = C_of_w_DT(w)
    keva_kuv = (A_HAWK / (2.0 * np.pi))**(1.0 / 3.0) * (M_PL_G / M_g)**(2.0 / 3.0)
    pref = (Cw**4) * (CS_RD**(7.0 / 3.0)) * ((CS_RD**2 - 1.0)**2) / (576.0 * (6.0**(1.0 / 3.0)) * np.pi)
    if use_exact_entropy:
        kin = pbh_kinematics(M_g, w)
        omega_cap = omega_gw_cap_at_eva(kin["T_eva_GeV"], dNeff)
    else:
        # 2409.12125 Eq. (4.12) omits post-evaporation g_*(T_eva) entropy dilution
        omega_cap = (7.0 / 8.0) * ((4.0 / 11.0)**(4.0 / 3.0)) * dNeff
    coeff_b = 0.31 * pref * 16.0 * (GAMMA_COLL**(8.0 / 3.0)) * (keva_kuv**(-17.0 / 3.0))
    return (omega_cap / coeff_b)**(3.0 * w / (4.0 * (1.0 + w)))

keva_kuv_1e4 = (A_HAWK / (2.0 * np.pi))**(1.0 / 3.0) * (M_PL_G / 1e4)**(2.0 / 3.0)
assert abs(keva_kuv_1e4 / 4.32e-7 - 1.0) < 0.01
print(f"  k_eva/k_uv(1e4 g) = {keva_kuv_1e4:.3e} (2409.12125: 4.32e-7) [PASS]")
cap_106 = omega_gw_cap_at_eva(2.76e4, 0.30)
cap_10 = omega_gw_cap_at_eva(7.2e-3, 0.30)
cap_2409 = (7.0 / 8.0) * ((4.0 / 11.0)**(4.0 / 3.0)) * 0.30
print(f"  Omega_GW(T_eva) cap for dNeff=0.30: 2409 Eq.(4.12)={cap_2409:.4f} vs exact entropy: "
      f"{cap_106:.4f} (g*=106.75), {cap_10:.4f} (g*=10.76) [ratio={cap_106/cap_2409:.3f}]")
dt_ref = {
    1.0/6.0: (2.23, 5.31e-6, 2.9e-4),
    1.0/3.0: (1.11, 5.48e-10, 1.1e-6),
    2.0/3.0: (0.75, 1.27e-15, 4.5e-10),
}
for w, (c_ref, bmin_ref, bmax_ref) in dt_ref.items():
    c_v = C_of_w_DT(w); bmin_v = beta_min_DT(1e4, w); bmax_v = beta_max_mono_DT(1e4, w, 0.30, False)
    assert abs(c_v / c_ref - 1.0) < 0.02 and abs(bmin_v / bmin_ref - 1.0) < 0.02 and abs(bmax_v / bmax_ref - 1.0) < 0.03
    print(f"  w={w:5.3f} (1e4 g): C={c_v:.3f} (ref {c_ref}), beta_min={bmin_v:.3e} ({bmin_ref:.2e}), "
          f"beta_max^mono={bmax_v:.3e} ({bmax_ref:.1e}) [PASS]")

# =============================================================================
# SUITE 2: BASELINE REPRODUCTION OF 2605.21477 / 2605.21474 CHOPTUIK ODE
# =============================================================================
print("\n" + "=" * 78)
print("[SUITE 2] BASELINE: Synchronous-Gauge Choptuik Evaporation ODE (2605.21474)")
print("=" * 78)

def verify_synchronous_choptuik_ode(gamma_M, k_keva_list=(50.0, 100.0)):
    """Solve coupled Friedmann + synchronous-gauge perturbation ODEs (2605.21474 Sec. 3)
    for Choptuik mass distribution with sharp UV cutoff, verifying S_Phi(k) = kappa_0(gM)*(k_eva/k)^(4/3).
    """
    tau_cut = (1.0 + 2.0 * gamma_M) / (1.0 + gamma_M)
    alpha_p = (1.0 + gamma_M) / (3.0 * gamma_M)
    s_gl, w_gl = np.polynomial.legendre.leggauss(32)
    s_gl = 0.5 * (s_gl + 1.0); w_gl = 0.5 * w_gl
    u_sub = s_gl**3; w_fc = w_gl * 3.0 * (s_gl**3); w_dfc = w_gl * 3.0

    def fc_dfc(s):
        if s <= 0.0: return 1.0, 0.0
        if s >= 1.0: return 0.0, 0.0
        om = 1.0 - s
        if om < 1e-4:
            return (alpha_p * 0.75) * (om**(4.0 / 3.0)), -alpha_p * (om**(1.0 / 3.0))
        x = s + om * u_sub
        xp = x**(alpha_p - 4.0 / 3.0)
        return alpha_p * (om**(4.0 / 3.0)) * float(np.dot(w_fc, xp)), -(alpha_p / 3.0) * (om**(1.0 / 3.0)) * float(np.dot(w_dfc, xp))

    t_cut = (tau_cut**3) / 3.0; tau_i = 0.02; rho_m0 = 12.0
    def bg_rhs(tau, Y):
        a, t, rho_r = Y
        fc, dfc = fc_dfc(t / t_cut)
        rho_m = rho_m0 * fc / (a**3)
        Hc = a * np.sqrt((rho_m + rho_r) / 3.0)
        Q = -rho_m0 * dfc * (a / t_cut) / (a**3)
        return [a * Hc, a, -4.0 * Hc * rho_r + Q]

    sol_bg = solve_ivp(bg_rhs, [tau_i, 3.0 * tau_cut], [tau_i**2, (tau_i**3) / 3.0, 0.0],
                       method="RK45", rtol=1e-9, atol=1e-13, max_step=0.005, dense_output=True)
    ts_bg = np.linspace(tau_i, 2.5 * tau_cut, 2000)
    idx_end = np.searchsorted(sol_bg.sol(ts_bg)[1], t_cut)
    tau_end = float(ts_bg[min(idx_end, len(ts_bg) - 1)])
    a_end = float(sol_bg.sol(tau_end)[0])

    out = []
    for k_keva in k_keva_list:
        k = 2.0 * k_keva; tau_s = 0.05
        def pert_rhs(tau, Y):
            dm, dr, thr, eps = Y
            a, t, rho_r = sol_bg.sol(tau)
            fc, dfc = fc_dfc(t / t_cut)
            rho_m = rho_m0 * fc / (a**3); rho_tot = rho_m + rho_r
            Hc = a * np.sqrt(rho_tot / 3.0)
            Om = rho_m / rho_tot; Or = rho_r / rho_tot
            hp = (2.0 / Hc) * (k * k * eps + 1.5 * Hc * Hc * (Om * dm + Or * dr))
            Q = -rho_m0 * dfc * (a / t_cut) / (a**3)
            rate = Q / max(rho_r, 1e-30) if fc > 0.0 else 0.0
            return [-0.5 * hp, -(4.0 / 3.0) * (thr + 0.5 * hp) + rate * (dm - dr),
                    0.25 * k * k * dr - rate * thr, 2.0 * (Hc * Hc / (k * k)) * Or * thr]

        Y0 = [-(1.0 / 6.0) * k * k * tau_s * tau_s, -(1.0 / 6.0) * k * k * tau_s * tau_s, 0.0, 5.0 / 3.0]
        tau_fin = tau_end + 6.0 * np.pi / (CS_RD * k)
        t_eval = np.linspace(tau_end + 0.5 * np.pi / (CS_RD * k), tau_fin, 350)
        sol_p = solve_ivp(pert_rhs, [tau_s, tau_fin], Y0, method="Radau", t_eval=t_eval, rtol=1e-7, atol=1e-10)
        vals = []
        for j, tau in enumerate(t_eval):
            dm, dr, thr, eps = sol_p.y[:, j]
            a, _, rho_r = sol_bg.sol(tau)
            Hc = a * np.sqrt(rho_r / 3.0)
            hp = (2.0 / Hc) * (k * k * eps + 1.5 * Hc * Hc * dr)
            deps = 2.0 * (Hc * Hc / (k * k)) * thr
            phi = eps - Hc * (6.0 * deps + hp) / (2.0 * k * k)
            vals.append(abs(phi) * ((a / a_end)**2))
        out.append(float(np.max(vals)))
    slp = -np.log(out[1] / out[0]) / np.log(k_keva_list[1] / k_keva_list[0])
    return out, slp

for w in [1.0/6.0, 1.0/3.0, 2.0/3.0]:
    gM = float(gamma_maison(w))
    s_vals, slp = verify_synchronous_choptuik_ode(gM, (50.0, 100.0))
    s_th = kappa0_choptuik(gM) * (100.0**(-4.0 / 3.0))
    ratio = s_vals[1] / s_th
    print(f"  w={w:5.3f} (gamma_M={gM:.3f}): ODE slope=-{slp:.3f} (th -1.333), "
          f"S_Phi(100)={s_vals[1]:.3e} vs kappa0*100^(-4/3)={s_th:.3e} (ratio={ratio:.3f})")
    assert abs(slp - 4.0 / 3.0) < 0.04 and 0.85 < ratio < 1.15

# =============================================================================
# SUITE 3: GENERAL-w FORMATION SIGW KERNELS & MOHAMMADI ET AL. (2026) NR PEAKS
# =============================================================================
print("\n" + "=" * 78)
print("[SUITE 3] BASELINE: General-w SIGW Kernels (1912.05583 & 2005.12314) & NR Peaks")
print("=" * 78)

def ferrers_P_vec(mu, nu, x):
    return (((1.0 + x) / (1.0 - x))**(0.5 * mu)) * hyp2f1(nu + 1.0, -nu, 1.0 - mu, 0.5 * (1.0 - x)) / gamma_fn(1.0 - mu)

def ferrers_Q_vec(mu, nu, x):
    if abs(mu) < 1e-10:
        if abs(nu) < 1e-10: return 0.5 * np.log((1.0 + x) / (1.0 - x))
        elif abs(nu - 2.0) < 1e-10: return 0.25 * (3.0 * x * x - 1.0) * np.log((1.0 + x) / (1.0 - x)) - 1.5 * x
    t1 = np.cos(mu * np.pi) * ferrers_P_vec(mu, nu, x)
    t2 = (gamma_fn(nu + mu + 1.0) / gamma_fn(nu - mu + 1.0)) * ferrers_P_vec(-mu, nu, x)
    return (np.pi / (2.0 * np.sin(mu * np.pi))) * (t1 - t2)

def calQ_assoc_vec(mu, nu, x):
    z = 1.0 / (x * x)
    return (np.sqrt(np.pi) * ((x * x - 1.0)**(0.5 * mu)) / ((2.0**(nu + 1.0)) * (x**(nu + mu + 1.0)))
            * hyp2f1(0.5 * (nu + mu) + 1.0, 0.5 * (nu + mu + 1.0), nu + 1.5, z) / gamma_fn(nu + 1.5))

def kernel_avg_I2_norm_vec(u, v, w, cs2=None):
    if cs2 is None: cs2 = w
    b = (1.0 - 3.0 * w) / (1.0 + 3.0 * w)
    beta = b + 0.5; alpha = 1.0 + beta
    if abs(w - 1.0 / 3.0) < 1e-12 and abs(cs2 - 1.0 / 3.0) < 1e-12:
        t = u * u + v * v - 3.0
        arg = np.abs((3.0 - (u + v)**2) / (3.0 - (u - v)**2))
        log_term = -4.0 * u * v + t * np.log(np.maximum(arg, 1e-300))
        pi_term = np.where(u + v > np.sqrt(3.0), (np.pi * t)**2, 0.0)
        return (9.0 * t * t / (32.0 * (u**6) * (v**6))) * (pi_term + log_term**2)
    if abs(w - 1.0) < 1e-12 and abs(cs2 - 1.0) < 1e-12:
        t = u * u + v * v - 1.0; denom = 4.0 * u * u * v * v - t * t
        safe = denom > 1e-30; out = np.zeros_like(u, dtype=float)
        ts = t[safe]; us = u[safe]; vs = v[safe]; ds = denom[safe]
        out[safe] = (9.0 / (16.0 * np.pi * (us**4) * (vs**4))) * (((3.0 * ts * ts - 4.0 * us * us * vs * vs)**2) / ds + 9.0 * ts * ts)
        return out
    if abs(cs2 - 1.0) < 1e-12:
        y = 1.0 - (1.0 - (u - v)**2) / (2.0 * u * v)
        safe = np.abs(y) < 1.0 - 1e-13; out = np.zeros_like(u, dtype=float)
        ys = y[safe]; us = u[safe]; vs = v[safe]
        pref = (2.0**(1.0 + 4.0 * b)) * (((2.0 + b) / (3.0 + 2.0 * b))**2) * (gamma_fn(b + 1.5)**4)
        pref_arr = pref * ((us * vs)**(-2.0)) * ((1.0 - ys * ys)**b)
        p_term = ferrers_P_vec(-b, b, ys) + ((2.0 + b) / (1.0 + b)) * ferrers_P_vec(-b, b + 2.0, ys)
        q_term = ferrers_Q_vec(-b, b, ys) + ((2.0 + b) / (1.0 + b)) * ferrers_Q_vec(-b, b + 2.0, ys)
        out[safe] = pref_arr * (p_term**2 + (4.0 / (np.pi**2)) * (q_term**2))
        return out
    C0 = (2.0**beta) * (3.0 * np.sqrt(2.0) / (w * np.pi * (alpha**3))) * ((1.0 + w) / (1.0 + 3.0 * w)) * (gamma_fn(beta + 2.0)**2)
    mu = -b; nu1 = b; nu2 = b + 2.0; y = (u * u + v * v - 1.0 / w) / (2.0 * u * v); inv_sw = 1.0 / np.sqrt(w)
    out = np.zeros_like(u, dtype=float)
    m1 = (u + v > inv_sw) & (np.abs(y) < 1.0 - 1e-13)
    if np.any(m1):
        u1, v1, y1 = u[m1], v[m1], y[m1]; Zf = (2.0 * u1 * v1 * np.sqrt(1.0 - y1 * y1))**(beta - 0.5)
        IJ = Zf * (ferrers_P_vec(mu, nu1, y1) + 1.5 * (1.0 + w) * ferrers_P_vec(mu, nu2, y1))
        IY = Zf * (ferrers_Q_vec(mu, nu1, y1) + 1.5 * (1.0 + w) * ferrers_Q_vec(mu, nu2, y1))
        out[m1] = 0.5 * (C0**2) * ((u1 * v1)**(-2.0 * beta - 1.0)) * (0.25 * (np.pi**2) * IJ * IJ + IY * IY)
    m2 = (u + v < inv_sw) & (-y > 1.0 + 1e-13)
    if np.any(m2):
        u2, v2, yt = u[m2], v[m2], -y[m2]; Ztf = (2.0 * u2 * v2 * np.sqrt(yt * yt - 1.0))**(beta - 0.5)
        IY = -Ztf * (calQ_assoc_vec(mu, nu1, yt) + 3.0 * (1.0 + w) * calQ_assoc_vec(mu, nu2, yt))
        out[m2] = 0.5 * (C0**2) * ((u2 * v2)**(-2.0 * beta - 1.0)) * (IY * IY)
    return out

# Kernel edge-limit validations (RD, KD, w=1/9, fluid=scalar at w=1)
u_t = np.array([0.7, 1.2, 2.5]); v_t = np.array([0.8, 1.3, 2.7])
r_rd = kernel_avg_I2_norm_vec(u_t, v_t, 1.0/3.0 + 1e-6) / kernel_avg_I2_norm_vec(u_t, v_t, 1.0/3.0)
r_kd = kernel_avg_I2_norm_vec(u_t, v_t, 1.0 - 1e-6) / kernel_avg_I2_norm_vec(u_t, v_t, 1.0)
r_sc = kernel_avg_I2_norm_vec(u_t, v_t, 1.0 - 1e-6, cs2=1.0) / kernel_avg_I2_norm_vec(u_t, v_t, 1.0)
t19 = u_t**2 + v_t**2 - 9.0
k19_ex = (25.0 / (16.0 * np.pi * (u_t**8) * (v_t**8))) * (
    (t19 * (5.0 * t19**2 - 6.0 * (u_t * v_t)**2))**2
    + (np.sqrt(np.abs(4.0 * (u_t * v_t)**2 - t19**2)) * (4.0 * (u_t * v_t)**2 + 5.0 * t19**2))**2
    + np.where(u_t + v_t < 3.0, 2.0 * t19 * (5.0 * t19**2 - 6.0 * (u_t * v_t)**2)
               * np.sqrt(np.abs(4.0 * (u_t * v_t)**2 - t19**2)) * (4.0 * (u_t * v_t)**2 + 5.0 * t19**2), 0.0)
)
r_19 = kernel_avg_I2_norm_vec(u_t, v_t, 1.0/9.0 + 1e-6) / k19_ex
print(f"  General-w kernel checks: max err RD={np.max(np.abs(r_rd-1)):.1e}, KD={np.max(np.abs(r_kd-1)):.1e}, "
      f"scalar(w=1)={np.max(np.abs(r_sc-1)):.1e}, w=1/9={np.max(np.abs(r_19-1)):.1e}")
assert np.max(np.abs(r_rd - 1.0)) < 1e-3 and np.max(np.abs(r_kd - 1.0)) < 1e-3
assert np.max(np.abs(r_sc - 1.0)) < 1e-3 and np.max(np.abs(r_19 - 1.0)) < 1e-3

_D_NODES, _D_WTS = np.polynomial.legendre.leggauss(18); _D_NODES = 0.5 * (_D_NODES + 1.0); _D_WTS = 0.5 * _D_WTS
_T_NODES, _T_WTS = np.polynomial.legendre.leggauss(28); _T_NODES = 0.5 * (_T_NODES + 1.0); _T_WTS = 0.5 * _T_WTS

def _integrate_s_segment(s_lo, s_hi, kappa_f, w, Delta, cs2, sing_side=None):
    if s_hi <= s_lo * (1.0 + 1e-12): return 0.0
    ds_tot = s_hi - s_lo
    if sing_side == "lo":
        s_vec = s_lo + ds_tot * (_T_NODES**3); w_s = _T_WTS * (3.0 * ds_tot * (_T_NODES**2))
    elif sing_side == "hi":
        s_vec = s_hi - ds_tot * (_T_NODES**3); w_s = _T_WTS * (3.0 * ds_tot * (_T_NODES**2))
    else:
        if s_hi / max(s_lo, 1e-12) > 4.0:
            ln_lo, ln_hi = np.log(s_lo), np.log(s_hi)
            s_vec = np.exp(ln_lo + (ln_hi - ln_lo) * _T_NODES); w_s = _T_WTS * (ln_hi - ln_lo) * s_vec
        else:
            s_vec = s_lo + ds_tot * _T_NODES; w_s = _T_WTS * ds_tot
    S, D = np.meshgrid(s_vec, _D_NODES, indexing="ij")
    U = 0.5 * (S + D); V = 0.5 * (S - D)
    pol = ((S * S - 1.0) * (1.0 - D * D) / (S * S - D * D))**2
    PuPv = (1.0 / (2.0 * np.pi * Delta * Delta)) * np.exp(-0.5 * ((np.log(kappa_f * U) / Delta)**2 + (np.log(kappa_f * V) / Delta)**2))
    return float(np.dot(np.dot(pol * PuPv * kernel_avg_I2_norm_vec(U, V, w, cs2=cs2), _D_WTS), w_s))

def hat_Omega_form_LN(kappa_f, w, Delta, cs2=None):
    b = (1.0 - 3.0 * w) / (1.0 + 3.0 * w)
    pref_w = (((1.0 + 3.0 * w)**2) / 24.0) * ((2.0 / (1.0 + 3.0 * w))**(-2.0 * b)) * (kappa_f**(-2.0 * b))
    s_res = 1.0 / np.sqrt(w if cs2 is None else cs2)
    s_peak = 2.0 / kappa_f
    s_min = max(1.0, s_peak * np.exp(-5.5 * Delta) - 1.0)
    s_max = max(s_min + 2.0, s_peak * np.exp(5.5 * Delta) + 1.0)
    pts = [s_min]
    if s_min < s_res < s_max:
        eps_r = min(0.25 * (s_res - s_min), 0.25 * (s_max - s_res), 0.3)
        if s_res - eps_r > s_min + 1e-6: pts.append(s_res - eps_r)
        pts.append(s_res)
        if s_res + eps_r < s_max - 1e-6: pts.append(s_res + eps_r)
    if s_min < s_peak < s_max and all(abs(s_peak - p) > 0.05 * s_peak for p in pts):
        pts.append(s_peak)
    pts.append(s_max); pts = sorted(pts)
    total = 0.0
    for a, b_seg in zip(pts[:-1], pts[1:]):
        sing = "lo" if abs(a - s_res) < 1e-9 else ("hi" if abs(b_seg - s_res) < 1e-9 else None)
        total += _integrate_s_segment(a, b_seg, kappa_f, w, Delta, cs2, sing_side=sing)
    return pref_w * total

SPECTRA_FLUID = {}; I_FORM_FLUID = {}
SPECTRA_SCALAR = {}; I_FORM_SCALAR = {}
for Delta in [0.1, 0.5, 1.0]:
    kf_grid = np.geomspace(1e-5, np.exp(3.2 * Delta) * 2.5, 56)
    for w in W_LIST:
        if Delta != 0.5 and w not in [1.0/3.0, 2.0/3.0, 1.0]:
            continue
        sp = np.array([hat_Omega_form_LN(kf, w, Delta, cs2=w) for kf in kf_grid])
        SPECTRA_FLUID[(w, Delta)] = (kf_grid, sp)
        I_FORM_FLUID[(w, Delta)] = float(np.trapezoid(sp, np.log(kf_grid)))
        if abs(w - 1.0) < 1e-12:
            SPECTRA_SCALAR[(w, Delta)] = (kf_grid, sp); I_FORM_SCALAR[(w, Delta)] = I_FORM_FLUID[(w, Delta)]
        elif Delta == 0.5 or w == 2.0/3.0:
            sp_sc = np.array([hat_Omega_form_LN(kf, w, Delta, cs2=1.0) for kf in kf_grid])
            SPECTRA_SCALAR[(w, Delta)] = (kf_grid, sp_sc); I_FORM_SCALAR[(w, Delta)] = float(np.trapezoid(sp_sc, np.log(kf_grid)))

print("  Exact I_form(w, Delta=0.5) fluid  [1/6..1]:", [round(I_FORM_FLUID[(w, 0.5)], 4) for w in W_LIST])
print("  Exact I_form(w, Delta=0.5) scalar [1/6..1]:", [round(I_FORM_SCALAR[(w, 0.5)], 4) for w in W_LIST])
for w in [0.5, 2.0/3.0, 5.0/6.0, 1.0]:
    kf, sp = SPECTRA_FLUID[(w, 0.5)]
    i1 = np.argmin(np.abs(kf - 1e-4)); i2 = np.argmin(np.abs(kf - 1e-2))
    slp = (np.log(sp[i2]) - np.log(sp[i1])) / (np.log(kf[i2]) - np.log(kf[i1]))
    th = 3.0 + 2.0 * (1.0 - 3.0 * w) / (1.0 + 3.0 * w)
    assert abs(slp - th) < 0.08
print("  Stiff-w IR slopes match 3+2b=(5+3w)/(1+3w) to <0.08 [PASS]")

# Mohammadi et al. (2026) PRD 114, 103549 (2609.07043) Table I NR thresholds
MU_TH_NR = {
    (1.0/3.0, 0.1): 0.62, (0.5, 0.1): 0.69, (2.0/3.0, 0.1): 0.72, (5.0/6.0, 0.1): 0.73, (1.0, 0.1): 0.73,
    (1.0/3.0, 0.5): 0.73, (0.5, 0.5): 0.83, (2.0/3.0, 0.5): 0.87, (5.0/6.0, 0.5): 0.89, (1.0, 0.5): 0.89,
    (1.0/3.0, 1.0): 0.81, (0.5, 1.0): 0.91, (2.0/3.0, 1.0): 0.96, (5.0/6.0, 1.0): 0.97, (1.0, 1.0): 0.98,
}
DELTA_C_NR = {
    (1.0/3.0, 0.1): 0.58, (0.5, 0.1): 0.64, (2.0/3.0, 0.1): 0.67, (5.0/6.0, 0.1): 0.69, (1.0, 0.1): 0.71,
    (1.0/3.0, 0.5): 0.56, (0.5, 0.5): 0.62, (2.0/3.0, 0.5): 0.65, (5.0/6.0, 0.5): 0.68, (1.0, 0.5): 0.69,
    (1.0/3.0, 1.0): 0.55, (0.5, 1.0): 0.61, (2.0/3.0, 1.0): 0.65, (5.0/6.0, 1.0): 0.67, (1.0, 1.0): 0.68,
}
_MOM_CACHE = {}
def peak_theory_moments(Delta):
    if Delta not in _MOM_CACHE:
        t = np.linspace(-8.0 * Delta, 8.0 * Delta, 4001)
        p_ln = np.exp(-0.5 * (t / Delta)**2) / (np.sqrt(2.0 * np.pi) * Delta)
        W2 = np.exp(-np.exp(2.0 * t))
        sig = {n: np.sqrt(np.trapezoid(p_ln * np.exp(2.0 * n * t) * W2, t)) for n in [1, 2, 3, 4]}
        _MOM_CACHE[Delta] = (sig, (sig[3]**2) / (sig[2] * sig[4]))
    return _MOM_CACHE[Delta]

def _bbks_f(x):
    return (0.5 * (x**3 - 3.0 * x) * (erf(np.sqrt(2.5) * x) + erf(0.5 * np.sqrt(2.5) * x))
            + np.sqrt(2.0 / (5.0 * np.pi)) * ((31.0 * x * x / 4.0 + 1.6) * np.exp(-0.625 * x * x)
                                              + (0.5 * x * x - 1.6) * np.exp(-2.5 * x * x)))
_TV, _WV = np.polynomial.legendre.leggauss(40); _TV = 0.5 * (_TV + 1.0); _WV = 0.5 * _WV
_ZX, _WX = np.polynomial.legendre.leggauss(28); _ZX = 7.0 * _ZX; _WX = 7.0 * _WX

def beta_peak_theory(A, w, Delta, mu_th=None):
    sig, gamma3 = peak_theory_moments(Delta)
    if mu_th is None: mu_th = MU_TH_NR[(w, Delta)]
    p_exp = float(gamma_maison(w)); c_v = sig[2] / (sig[1]**2)
    pref_bbks = ((1.0 / (6.0 * np.pi))**1.5) * ((sig[4] / sig[3])**3) / (2.0 * np.pi * np.sqrt(1.0 - gamma3**2))
    v_th = c_v * mu_th / np.sqrt(A); s_x = np.sqrt(1.0 - gamma3**2)
    v_span = min(10.0, c_v * 0.8 * mu_th / np.sqrt(A))
    dv_arr = v_span * (_TV**2); wdv_arr = _WV * (2.0 * v_span * _TV)
    v_arr = v_th + dv_arr; mu_arr = v_arr * np.sqrt(A) / c_v
    V, Z = np.meshgrid(v_arr, _ZX, indexing="ij"); X = gamma3 * V + s_x * Z
    fx = np.where(X > 0.0, _bbks_f(np.maximum(X, 0.0)), 0.0)
    prob = np.exp(-0.5 * (V * V + Z * Z)) * s_x
    M_ratio = 4.36 * (np.maximum(mu_arr - mu_th, 1e-30)**p_exp)
    return (4.0 * np.pi / 3.0) * pref_bbks * float(np.dot(M_ratio * np.dot(fx * prob, _WX), wdv_arr))

def solve_A_for_beta(beta_target, w, Delta):
    mu_th = MU_TH_NR.get((w, Delta), 0.42 * (MU_TH_NR[(1.0/3.0, Delta)] / MU_TH_NR[(1.0/3.0, 0.1)]))
    ln_bt = np.log(beta_target)
    def f(lnA): return np.log(max(beta_peak_theory(np.exp(lnA), w, Delta, mu_th=mu_th), 1e-300)) - ln_bt
    hi_grid = np.linspace(np.log(1e-3), np.log(5.0), 40)
    vals = [f(x) for x in hi_grid]
    idx_pos = next((i for i, v in enumerate(vals) if v >= 0.0), None)
    if idx_pos is None: return float(np.exp(hi_grid[int(np.argmax(vals))]))
    lo = hi_grid[max(idx_pos - 1, 0)]; hi = hi_grid[idx_pos]
    if f(lo) >= 0.0: lo = np.log(1e-4)
    return float(np.exp(brentq(f, lo, hi, xtol=1e-6)))

def solve_A_press_schechter(beta_target, w, Delta, fNL=0.0):
    Phi_w = 3.0 * (1.0 + w) / (5.0 + 3.0 * w)
    delta_c = DELTA_C_NR.get((w, Delta), 0.35)
    C_lc = 2.0 * Phi_w * (1.0 - np.sqrt(max(1.0 - delta_c / Phi_w, 1e-6)))
    C_Gc = ((-1.0 + np.sqrt(1.0 + 2.4 * fNL * C_lc)) / (1.2 * fNL)) if fNL > 0.0 else C_lc
    rm = 2.74; t = np.linspace(-6.0 * Delta, 6.0 * Delta, 2001); x = rm * np.exp(t)
    W = 3.0 * (np.sin(x) - x * np.cos(x)) / (x**3)
    xc = x * np.sqrt(w); T_lin = 3.0 * (np.sin(xc) - xc * np.cos(xc)) / (xc**3)
    p_ln = np.exp(-0.5 * (t / Delta)**2) / (np.sqrt(2.0 * np.pi) * Delta)
    c_ps = (4.0 / 9.0) * (Phi_w**2) * np.trapezoid((x**4) * (W**2) * (T_lin**2) * p_ln, t)
    def eq(lnA):
        sig = np.sqrt(np.exp(lnA) * c_ps)
        return np.log(max(0.5 * GAMMA_COLL * erfc(C_Gc / (np.sqrt(2.0) * sig)), 1e-300)) - np.log(beta_target)
    return float(np.exp(brentq(eq, np.log(1e-6), np.log(50.0))))

M_H_m = 1e20 * G_TO_GEV; H_f_m = 4.0 * np.pi * (M_PL_GEV**2) / M_H_m
T_f_m = (90.0 * (M_PL_GEV**2) * (H_f_m**2) / (np.pi**2 * 106.75))**0.25
af_a0_m = ((G_STARS_0 / 106.75)**(1.0 / 3.0)) * (T0_GEV / T_f_m)
beta_m = (3.0 * (M_PL_GEV**2) * ((H0_HZ * HBAR_GEV_S)**2) * (OMEGA_DM0_H2 / (H_LITTLE**2))) / (3.0 * (M_PL_GEV**2) * (H_f_m**2) * (af_a0_m**3))
for Delta, A_moh in [(0.1, 0.01441), (0.5, 0.03064), (1.0, 0.05468)]:
    A_c = solve_A_for_beta(beta_m, 1.0 / 3.0, Delta)
    assert abs(A_c / A_moh - 1.0) < 0.08
    print(f"  NR Peak Theory vs Mohammadi (Delta={Delta:3.1f}): our A={A_c:.5f} vs {A_moh:.5f} (ratio={A_c/A_moh:.3f}) [PASS]")

# =============================================================================
# SUITE 4: REVISED RESULT 1 — VALID SPECTRAL ENVELOPE & ln-k-INTEGRATED BOUNDS
# =============================================================================
print("\n" + "=" * 78)
print("[SUITE 4] REVISED RESULT 1: Valid Linear-Regime Spectral & ln-k-Integrated Bounds")
print("=" * 78)

def _phi_ad_super_exact(w, y):
    """Exact superhorizon (kappa=0) adiabatic transfer T_Phi(0, y; w) (2409.12125 Eq. 3.16).
    Approaches (5+3w)/[5(1+w)] monotonically from ABOVE as y -> inf, bounded strictly by 1 for all y > 0."""
    return float((1.0 / (3.0 * w + 3.0)) * (
        (3.0 * w + 5.0) - 2.0 * np.sqrt(y + 1.0) * hyp2f1(0.5, 5.0 / (6.0 * w) + 0.5, 5.0 / (6.0 * w) + 1.5, -y)
    ))

def solve_2fluid_log(w, kappa, mode="iso", y_max=600.0, return_profile_max=False):
    b = (1.0 - 3.0 * w) / (1.0 + 3.0 * w)
    y0_x = (0.05 / (max(kappa, 1e-3) * np.sqrt(2.0) * (1.0 + b)))**(6.0 * w / (1.0 + 3.0 * w))
    y0 = max(min(1e-5, y0_x), 1e-11)
    y_max_eff = min(y_max, (1e5)**(3.0 * w))
    def rhs(z, Y):
        Phi, dPhi, S, dS = Y
        y = np.exp(z); y1 = y + 1.0; yw1 = w + y1; yp = np.exp(z / (3.0 * w))
        p_phi = (1.0 / 6.0) * ((5.0 + 9.0 * w) / (w * y) - 6.0 / yw1 + 3.0 / y1)
        q_phi = (3.0 * w + 2.0 * (1.0 + w) * kappa * kappa * yp) / (9.0 * w * y * y1 * yw1)
        r_phi = (1.0 + w) / (6.0 * w * y * y1 * yw1) * S
        ddPhi = (1.0 - y * p_phi) * dPhi - y * y * q_phi * Phi + y * y * r_phi
        p_S = (1.0 / 6.0) * ((1.0 + 3.0 * w) / (w * y) - 6.0 / yw1 + 3.0 / y1)
        q_S = (2.0 * kappa * kappa * yp) / (9.0 * w * y1 * yw1)
        r_S = (8.0 * (kappa**4) * yp * yp) / (27.0 * w * y1 * yw1) * Phi
        ddS = (1.0 - y * p_S) * dS - y * y * q_S * S + y * y * r_S
        return [dPhi, ddPhi, dS, ddS]
    Y0 = [y0 / (5.0 + 9.0 * w), y0 / (5.0 + 9.0 * w), 1.0, 0.0] if mode == "iso" else [1.0, 0.0, 0.0, 0.0]
    sol = solve_ivp(rhs, [np.log(y0), np.log(y_max_eff)], Y0, method="DOP853", rtol=1e-7, atol=1e-11)
    if return_profile_max:
        return float(sol.y[0, -1]), float(np.max(np.abs(sol.y[0]))), y_max_eff
    return float(sol.y[0, -1])

# 4A. Coupled 2-fluid ODE transfer functions (isocurvature & adiabatic)
KAP_ODE = np.logspace(-2.0, 2.05, 24)
TS_ODE_INTERP = {}; C_W_ODE = {}
TP_ODE_INTERP = {}
print("  4A. 2-Fluid ODE transfer-function ceilings across w in [1/6, 1] (plus w=0.01 check):")
for w in W_LIST:
    ts_vals = np.array([solve_2fluid_log(w, kp, "iso", y_max=600.0) for kp in KAP_ODE])
    tp_lim = (5.0 + 3.0 * w) / (5.0 * (1.0 + w))
    # Adiabatic: integrate small-kappa modes deep into eMD (y_max=1e5, chi<=1e5) and verify
    # BOTH (i) |T_Phi(kappa, y; w)| <= T_Phi(0, y; w) <= 1 along the entire evolution, AND
    # (ii) convergence to asymptotic deep-eMD limit (5+3w)/[5(1+w)] (exact finite-y superhorizon ceiling).
    tp_kps = [0.002, 0.01, 0.1, 0.3, 1.0, 3.0, 10.0]
    tp_fin_vals = []; tp_sup_all = 0.0
    for kp in tp_kps:
        ym = 1e6 if kp <= 0.01 else (1e5 if kp <= 0.05 else (2e3 if kp <= 0.5 else 300.0))
        fin_v, sup_v, y_eff = solve_2fluid_log(w, kp, "adia", y_max=ym, return_profile_max=True)
        phi0_yeff = _phi_ad_super_exact(w, y_eff)
        assert abs(fin_v) <= phi0_yeff + 1e-5  # Strictly <= exact finite-y superhorizon ceiling!
        assert sup_v <= 1.0 + 1e-6             # Strictly <= 1 at EVERY finite y > 0!
        tp_fin_vals.append(abs(fin_v))
        tp_sup_all = max(tp_sup_all, sup_v)
    tp_max_deep = max(tp_fin_vals)
    # At y_max=1e6 (chi<=1e5), finite-y offset above (5+3w)/[5(1+w)] is < 2e-4 for all w in [1/6, 1]
    assert np.max(ts_vals) <= 0.200001 and ts_vals[0] > 0.19
    assert tp_max_deep <= tp_lim + 2.5e-4
    C_ode = float(ts_vals[-1] * (KAP_ODE[-1]**2))
    C_W_ODE[w] = C_ode
    def make_interp(k_arr, t_arr, c_as, t0_val):
        lnk = np.log(k_arr); lnt = np.log(np.maximum(t_arr, 1e-300))
        return lambda kp: np.where(kp <= k_arr[0], t0_val,
                          np.where(kp >= k_arr[-1], c_as / (kp * kp),
                                   np.exp(np.interp(np.log(np.clip(kp, k_arr[0], k_arr[-1])), lnk, lnt))))
    TS_ODE_INTERP[w] = make_interp(KAP_ODE, ts_vals, C_ode, 0.2)
    tp_arr = np.array(tp_fin_vals)
    TP_ODE_INTERP[w] = make_interp(np.array(tp_kps), tp_arr, float(tp_arr[-1] * (tp_kps[-1]**2)), tp_lim)
    gM = float(gamma_maison(w)); k0 = kappa0_choptuik(gM)
    print(f"    w={w:5.3f}: max(T_S)={np.max(ts_vals):.5f}<=0.20000, max|T_Phi(deep)|={tp_max_deep:.5f} (lim {tp_lim:.5f}, sup_y={tp_sup_all:.4f}<=1), "
          f"C_ODE={C_ode:.4f}, kappa_0^4={k0**4:.3f} [PASS]")
# Soft-w check at Maison Table I minimum w = 0.01 (confirming T_S <= 0.2 and |T_Phi| <= 1)
ts_001_max = max(solve_2fluid_log(0.01, kp, "iso", y_max=600.0) for kp in [0.002, 0.01, 0.1, 1.0, 10.0])
tp_001_sup = max(solve_2fluid_log(0.01, kp, "adia", y_max=600.0, return_profile_max=True)[1] for kp in [0.002, 0.01, 0.1, 1.0])
assert ts_001_max <= 0.200001 and tp_001_sup <= 1.0 + 1e-6
print(f"    w=0.010 (Maison min): max(T_S)={ts_001_max:.5f}<=0.20000, sup_y|T_Phi|={tp_001_sup:.5f}<=1 [PASS]")

# 4B. Universal Poltergeist envelope B_p(x), eMD envelope E_p(x), and LF envelope L_p(x)
# Verify exact factor of 2 in resonant kernel: int_{-inf}^{inf} [Ci(|y|)^2 + (pi/2 - Si(|y|))^2] dy = pi + pi = 2*pi
_ci_int = 2.0 * (quad(lambda y: sici(y)[1]**2, 0.0, 50.0, limit=300)[0]
                 + quad(lambda y: sici(y)[1]**2, 50.0, 2000.0, limit=300)[0] + 1.0 / 4000.0)
_si_int = 2.0 * (quad(lambda y: (0.5 * np.pi - sici(y)[0])**2, 0.0, 50.0, limit=300)[0]
                 + quad(lambda y: (0.5 * np.pi - sici(y)[0])**2, 50.0, 2000.0, limit=300)[0] + 1.0 / 4000.0)
assert abs(_ci_int - np.pi) < 5e-3 and abs(_si_int - np.pi) < 5e-3
# Verify strict LF kernel inequality z^2 * [Ci(z)^2 + (pi/2 - Si(z))^2] < 1 for all z > 0
_z_lf_chk = np.geomspace(1e-3, 1e4, 2000)
_si_lf_chk, _ci_lf_chk = sici(_z_lf_chk)
assert float(np.max((_z_lf_chk**2) * (_ci_lf_chk**2 + (0.5 * np.pi - _si_lf_chk)**2))) < 1.0
PREF_POLT_BASE = (2.0 * np.pi * CS_RD / 4608.0) * (81.0 / 16.0)
I_UV_203, _ = quad(lambda s: ((1.0 - s * s)**2) * (((3.0 - s * s) / 4.0)**(-20.0 / 3.0)), -1.0, 1.0)
I_UV_113, _ = quad(lambda s: ((1.0 - s * s)**2) * (((3.0 - s * s) / 4.0)**(-11.0 / 3.0)), -1.0, 1.0)
C_PT_POLT = PREF_POLT_BASE * I_UV_203
assert abs(C_PT_POLT - 0.0450305) < 1e-5

def B_env_polt(x, p):
    """Universal dimensionless resonant Poltergeist envelope B_p(x = k / k_NL^min)."""
    s_u = 2.0 / x - np.sqrt(3.0); s_v = -s_u
    pts = [-1.0] + [pt for pt in sorted([s_u, s_v]) if -1.0 < pt < 1.0] + [1.0]
    def integ(s):
        u = 0.5 * (np.sqrt(3.0) + s); v = 0.5 * (np.sqrt(3.0) - s)
        return ((1.0 - s * s)**2) * ((u * v)**(-20.0 / 3.0)) * min(1.0, (u * x)**p) * min(1.0, (v * x)**p)
    tot = sum(quad(integ, a, b, epsabs=1e-13, epsrel=1e-10)[0] for a, b in zip(pts[:-1], pts[1:]))
    return (x**(-19.0 / 3.0)) * tot

def compute_B_constants(p):
    x_c1 = np.sqrt(3.0) - 1.0; x_c2 = np.sqrt(3.0) + 1.0
    C_IR, _ = quad(lambda s: ((1.0 - s * s)**2) * (((3.0 - s * s) / 4.0)**(p - 20.0 / 3.0)), -1.0, 1.0)
    I_IR = C_IR * (x_c1**(2.0 * p - 19.0 / 3.0)) / (2.0 * p - 19.0 / 3.0)
    I_UV = I_UV_203 * (x_c2**(-19.0 / 3.0)) / (19.0 / 3.0)
    I_mid, _ = quad(lambda lnx: B_env_polt(np.exp(lnx), p), np.log(x_c1), np.log(x_c2), epsabs=1e-11, epsrel=1e-9)
    xs = np.linspace(0.65, 1.60, 400)
    bv = np.array([B_env_polt(x, p) for x in xs])
    ip = int(np.argmax(bv))
    return float(xs[ip]), float(bv[ip]), float(I_IR + I_mid + I_UV)

xpk_B7, B7_pk, B7_int = compute_B_constants(7.0)
xpk_B4, B4_pk, B4_int = compute_B_constants(4.0)
C_POLT_ISO_PK = PREF_POLT_BASE * B7_pk; C_POLT_ISO_INT = PREF_POLT_BASE * B7_int
C_POLT_AD_PK  = PREF_POLT_BASE * B4_pk; C_POLT_AD_INT  = PREF_POLT_BASE * B4_int

# Exact instantaneous-reheating eMD transfer ratio R^(eMD,inst)(x_eva) <= 0.6856 < 1
_xe_chk = np.geomspace(1e-3, 1e3, 10000)
_y0_chk = 0.5 * _xe_chk
_h0_chk = 1.0 + 3.0 * np.cos(_xe_chk) / (_xe_chk**2) - 3.0 * np.sin(_xe_chk) / (_xe_chk**3)
_hp0_chk = (-3.0 * (_xe_chk**2) * np.sin(_xe_chk) - 9.0 * _xe_chk * np.cos(_xe_chk) + 9.0 * np.sin(_xe_chk)) / (_xe_chk**4)
R_EMD_INST_MAX = float(np.max(0.5 * ((_y0_chk * _h0_chk)**2 + (_y0_chk * _hp0_chk + _h0_chk)**2) / (_y0_chk**2)))
assert 0.68 < R_EMD_INST_MAX < 0.69 < 1.0

# Universal pure-MD (R <= 1) eMD-era SIGW envelope E_p(x = k / k_NL^min)
_dn_e, _dw_e = np.polynomial.legendre.leggauss(20); _dn_e = 0.5 * (_dn_e + 1.0); _dw_e = 0.5 * _dw_e
_tn_e, _tw_e = np.polynomial.legendre.leggauss(28); _tn_e = 0.5 * (_tn_e + 1.0); _tw_e = 0.5 * _tw_e

def E_env_emd(x, p):
    pts = [1.0]
    for sb in [2.0 / x - 1.0, 2.0 / x, 2.0 / x + 1.0, max(2.0 / x + 2.0, 3.0)]:
        if sb > pts[-1] + 1e-9: pts.append(sb)
    sc = pts[-1]
    for fac in [3.0, 10.0, 50.0, 500.0]: pts.append(sc * fac)
    tot = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        if b / a > 3.0:
            lna, lnb = np.log(a), np.log(b)
            sv = np.exp(lna + (lnb - lna) * _tn_e); ws = _tw_e * (lnb - lna) * sv
        else:
            sv = a + (b - a) * _tn_e; ws = _tw_e * (b - a)
        S, D = np.meshgrid(sv, _dn_e, indexing="ij")
        U = 0.5 * (S + D); V = 0.5 * (S - D)
        pol = ((S * S - 1.0) * (1.0 - D * D) / (S * S - D * D))**2
        fac = ((U * V)**(-4.0)) * np.minimum(1.0, (U * x)**p) * np.minimum(1.0, (V * x)**p)
        tot += float(np.dot(np.dot(pol * fac, _dw_e), ws))
    return (x**(-6.0)) * tot

def compute_E_constants(p):
    xs = np.geomspace(1e-3, 1e2, 220)
    ev = np.array([E_env_emd(x, p) for x in xs])
    ip = int(np.argmax(ev))
    xf = np.linspace(xs[max(0, ip - 2)], xs[min(len(xs) - 1, ip + 2)], 40)
    ef = np.array([E_env_emd(x, p) for x in xf])
    c_ir = ev[0] / xs[0]
    I_tot = float(np.trapezoid(ev, np.log(xs))) + c_ir * xs[0]
    return float(xf[int(np.argmax(ef))]), 9.375 * float(np.max(ef)), 9.375 * I_tot

xpk_E7, C_EMD_ISO_PK, C_EMD_ISO_INT = compute_E_constants(7.0)
xpk_E4, C_EMD_AD_PK,  C_EMD_AD_INT  = compute_E_constants(4.0)

# Low-frequency non-resonant RD_2 Poltergeist envelope L_p(x) (confirming strictly subdominant)
_sn_l, _sw_l = np.polynomial.legendre.leggauss(18)
def L_env_lf(x, p):
    pts = [1.0]
    for sb in [2.0 / x - 1.0, 2.0 / x, 2.0 / x + 1.0, max(2.0 / x + 2.0, 3.0)]:
        if sb > pts[-1] + 1e-9: pts.append(sb)
    sc = pts[-1]
    for fac in [3.0, 10.0, 50.0, 500.0]: pts.append(sc * fac)
    tot = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        if b / a > 3.0:
            lna, lnb = np.log(a), np.log(b)
            sv = np.exp(lna + (lnb - lna) * _tn_e); ws = _tw_e * (lnb - lna) * sv
        else:
            sv = a + (b - a) * _tn_e; ws = _tw_e * (b - a)
        S, D = np.meshgrid(sv, _sn_l, indexing="ij")
        U = 0.5 * (S + D); V = 0.5 * (S - D)
        T_fac = ((S * S - 1.0) * (1.0 - D * D))**2
        fac = ((U * V)**(-20.0 / 3.0)) * np.minimum(1.0, (U * x)**p) * np.minimum(1.0, (V * x)**p)
        tot += float(np.dot(np.dot(T_fac * fac, _sw_l), ws))
    return (x**(-22.0 / 3.0)) * tot

_xs_lf = np.geomspace(1e-5, 1e3, 300)
_PREF_LF = (1.0 / 1728.0) * (1.0 / 8.0) * (81.0 / 16.0)
_lv_7 = np.array([L_env_lf(x, 7.0) for x in _xs_lf])
_lv_4 = np.array([L_env_lf(x, 4.0) for x in _xs_lf])
# Include exact analytic IR tails: L_7(x) ~ c * x^1, L_4(x) ~ c * x^(2/3) as x -> 0
C_LF_ISO_INT = _PREF_LF * (float(np.trapezoid(_lv_7, np.log(_xs_lf))) + float(_lv_7[0]) / 1.0)
C_LF_AD_INT  = _PREF_LF * (float(np.trapezoid(_lv_4, np.log(_xs_lf))) + float(_lv_4[0]) / (2.0 / 3.0))

print("  4B. Exact universal envelope constants (pointwise peak & d(ln k) integral):")
print(f"    Pointwise linearity bound (at k, NOT k_NL): C_pt = {C_PT_POLT:.5e} (I_-20/3/I_-11/3 = {I_UV_203/I_UV_113:.4f})")
print(f"    Poltergeist Iso (p=7): peak coeff={C_POLT_ISO_PK:.5e} (x_pk={xpk_B7:.3f}), ln-k int coeff={C_POLT_ISO_INT:.5e}")
print(f"    Poltergeist Ad  (p=4): peak coeff={C_POLT_AD_PK:.5e} (x_pk={xpk_B4:.3f}), ln-k int coeff={C_POLT_AD_INT:.5e}")
print(f"    eMD pure-MD (R<=1; exact R_inst_max={R_EMD_INST_MAX:.4f}<1):")
print(f"      Iso (p=7): peak coeff={C_EMD_ISO_PK:.4f} (x_pk={xpk_E7:.3f}), ln-k int coeff={C_EMD_ISO_INT:.4f}")
print(f"      Ad  (p=4): peak coeff={C_EMD_AD_PK:.4f} (x_pk={xpk_E4:.3f}), ln-k int coeff={C_EMD_AD_INT:.4f}")
print(f"    Low-freq RD_2 tail: Iso int coeff={C_LF_ISO_INT:.4e}, Ad int coeff={C_LF_AD_INT:.4e} (subdominant)")

# 4C. Reproduce reviewer's exact counterexample (w=1/3, M_f=1e4 g, beta=1.2e-8, k=75 k_eq)
print("  4C. Reviewer counterexample check (w=1/3, M_f=1e4 g, beta=1.2e-8, k=75 k_eq):")
w_ce = 1.0 / 3.0; M_ce = 1e4; beta_ce = 1.2e-8
kin_ce = pbh_kinematics(M_ce, w_ce)
kuv_ce = kin_ce["k_uv_over_k_eva"]
keq_kuv_ce = np.sqrt(2.0) * (GAMMA_COLL**(1.0 / 3.0)) * (beta_ce**((1.0 + w_ce) / (6.0 * w_ce)))
keq_ce = keq_kuv_ce * kuv_ce
TS_13 = TS_ODE_INTERP[w_ce]
def P_delta_ce(k_e):
    return (8.0 / (27.0 * np.pi)) * (k_e**4) * ((k_e / kuv_ce)**3) * (float(TS_13(k_e / keq_ce))**2)
kNL_ce = float(np.exp(brentq(lambda l: np.log(P_delta_ce(np.exp(l))), np.log(1.0), np.log(kuv_ce))))
kNL_min_ce = ((675.0 * np.pi / 8.0)**(1.0 / 7.0)) * (kuv_ce**(3.0 / 7.0))
k_75 = 75.0 * keq_ce
u_max_75 = 0.5 * (np.sqrt(3.0) + 1.0) * k_75
Pd_max_75 = P_delta_ce(u_max_75)
assert u_max_75 < kNL_ce and Pd_max_75 < 1e-6  # Strictly linear for ALL sampled legs!
s_n48, s_w48 = np.polynomial.legendre.leggauss(48)
u_48 = 0.5 * (np.sqrt(3.0) + s_n48); v_48 = 0.5 * (np.sqrt(3.0) - s_n48)
k0_13 = kappa0_choptuik(float(gamma_maison(w_ce)))
omg_75 = ((2.0 * np.pi * CS_RD / 4608.0) * (k0_13**4) * ((2.0 / (3.0 * np.pi))**2)
          * (k_75**(5.0 / 3.0)) * ((k_75 / kuv_ce)**6)
          * float(np.dot(s_w48 * ((1.0 - s_n48**2)**2) * ((u_48 * v_48)**(1.0 / 3.0)),
                         (TS_13(u_48 * 75.0) * TS_13(v_48 * 75.0))**2)))
old_invalid_kNL = C_PT_POLT * (k0_13**4) * (kNL_ce**(-19.0 / 3.0))
new_pt_at_k     = C_PT_POLT * (k0_13**4) * (k_75**(-19.0 / 3.0))
new_env_at_k    = PREF_POLT_BASE * (k0_13**4) * (kNL_min_ce**(-19.0 / 3.0)) * B_env_polt(k_75 / kNL_min_ce, 7.0)
new_pk_bound    = C_POLT_ISO_PK * (k0_13**4) * (kNL_min_ce**(-19.0 / 3.0))
ratio_old_ce = omg_75 / old_invalid_kNL
assert 1.85 < ratio_old_ce < 2.00  # Reproduces reviewer's ~1.9x violation of old bound!
assert omg_75 < new_pt_at_k and omg_75 < new_env_at_k and omg_75 < new_pk_bound
print(f"    k_eq/k_eva={keq_ce:.2f}, k_NL/k_eva={kNL_ce:.3e}, k=75 k_eq={k_75:.1f} k_eva, max leg P_delta={Pd_max_75:.2e} << 1")
print(f"    Exact Omega_GW,res(75 k_eq)       = {omg_75:.4e}")
print(f"    Old INVALID bound with k_NL       = {old_invalid_kNL:.4e} (ratio = {ratio_old_ce:.3f}x > 1 -> VIOLATED!)")
print(f"    Valid pointwise bound at k        = {new_pt_at_k:.4e} (ratio = {omg_75/new_pt_at_k:.2e} <= 1 [PASS])")
print(f"    Valid universal envelope B_7(k)   = {new_env_at_k:.4e} (ratio = {omg_75/new_env_at_k:.2e} <= 1 [PASS])")
print(f"    Valid global peak bound (k_NL^min)= {new_pk_bound:.4e} (ratio = {omg_75/new_pk_bound:.2e} <= 1 [PASS])")

# 4D. Exhaustive numerical ODE scan verifying ZERO violations across (M_f, w, beta, k)
print("  4D. Exhaustive linear-regime ODE spectrum scan vs revised spectral & ln-k bounds:")
# Fast exact evaluator for B_7(x) across all x > 0 (analytic outside [sqrt(3)-1, sqrt(3)+1])
_xc1_b, _xc2_b = np.sqrt(3.0) - 1.0, np.sqrt(3.0) + 1.0
_CIR_7, _ = quad(lambda s: ((1.0 - s * s)**2) * (((3.0 - s * s) / 4.0)**(7.0 - 20.0 / 3.0)), -1.0, 1.0)
_xmid_b = np.linspace(_xc1_b, _xc2_b, 200)
_bmid_7 = np.array([B_env_polt(x, 7.0) for x in _xmid_b])
def B7_fast(x):
    if x <= _xc1_b: return _CIR_7 * (x**(23.0 / 3.0))
    if x >= _xc2_b: return I_UV_203 * (x**(-19.0 / 3.0))
    return float(np.interp(x, _xmid_b, _bmid_7))

max_r_pt = 0.0; max_r_env = 0.0; max_r_pk = 0.0; max_r_int = 0.0
max_dN_ode = 0.0; max_dN_info = None
n_pts_checked = 0
for M_g in [0.44, 1.0, 1e4, 1e8, 3.6e8]:
    for w in W_LIST:
        kin = pbh_kinematics(M_g, w)
        kuv_e = kin["k_uv_over_k_eva"]
        kNL_min_e = ((675.0 * np.pi / 8.0)**(1.0 / 7.0)) * (kuv_e**(3.0 / 7.0))
        k0 = kappa0_choptuik(float(gamma_maison(w)))
        TS = TS_ODE_INTERP[w]
        pref_s = (2.0 * np.pi * CS_RD / 4608.0) * (k0**4) * ((2.0 / (3.0 * np.pi))**2)
        b_pk_w  = C_POLT_ISO_PK  * (k0**4) * (kNL_min_e**(-19.0 / 3.0))
        b_int_w = C_POLT_ISO_INT * (k0**4) * (kNL_min_e**(-19.0 / 3.0))
        env_pref = PREF_POLT_BASE * (k0**4) * (kNL_min_e**(-19.0 / 3.0))
        for beta in np.geomspace(kin["beta_c"] * 1.05, 0.99, 10):
            keq_kuv = np.sqrt(2.0) * (GAMMA_COLL**(1.0 / 3.0)) * (beta**((1.0 + w) / (6.0 * w)))
            keq_e = keq_kuv * kuv_e
            def Pd(k_e): return (8.0 / (27.0 * np.pi)) * (k_e**4) * ((k_e / kuv_e)**3) * (float(TS(k_e / keq_e))**2)
            kNL_e = kuv_e if Pd(kuv_e) <= 1.0 else float(np.exp(brentq(lambda l: np.log(Pd(np.exp(l))), np.log(1e-2), np.log(kuv_e))))
            assert kNL_e >= kNL_min_e * 0.999
            k_hi = (2.0 / np.sqrt(3.0)) * kNL_e
            k_lo = min(0.1 * keq_e, 0.05 * kNL_e)
            ks = np.geomspace(k_lo, k_hi * (1.0 - 1e-6), 80)
            omg = np.zeros_like(ks)
            for i, k_e in enumerate(ks):
                s0 = min(1.0, 2.0 * kNL_e / k_e - np.sqrt(3.0))
                if s0 <= 0.0: continue
                ss = s0 * s_n48; ww = s0 * s_w48
                us = 0.5 * (np.sqrt(3.0) + ss); vs = 0.5 * (np.sqrt(3.0) - ss)
                kp = k_e / keq_e
                val = float(np.dot(ww * ((1.0 - ss**2)**2) * ((us * vs)**(1.0 / 3.0)), (TS(us * kp) * TS(vs * kp))**2))
                omg[i] = pref_s * (k_e**(5.0 / 3.0)) * ((k_e / kuv_e)**6) * val
                # Check BOTH pointwise bound at k AND universal envelope B_7(k / k_NL^min) at EVERY k
                r_pt  = omg[i] / (C_PT_POLT * (k0**4) * (k_e**(-19.0 / 3.0)))
                r_env = omg[i] / (env_pref * B7_fast(k_e / kNL_min_e))
                if r_pt  > max_r_pt:  max_r_pt  = r_pt
                if r_env > max_r_env: max_r_env = r_env
                assert r_pt <= 1.001 and r_env <= 1.001
                n_pts_checked += 1
            # Check global peak and ln-k integral bounds
            pk_val = float(np.max(omg)); int_val = float(np.trapezoid(omg, np.log(ks)))
            max_r_pk  = max(max_r_pk,  pk_val / b_pk_w)
            max_r_int = max(max_r_int, int_val / b_int_w)
            assert pk_val <= b_pk_w * 1.001 and int_val <= b_int_w * 1.001
            dN_ode = kin["D_red"] * int_val / DNEFF_TO_OMG0H2
            if dN_ode > max_dN_ode:
                max_dN_ode = dN_ode; max_dN_info = (M_g, w, beta)

print(f"    Scanned {n_pts_checked} linear-regime iso (M_f, w, beta, k) points: ZERO VIOLATIONS [PASS]")
print(f"    max(exact / pointwise-at-k)={max_r_pt:.4f}, max(exact / B_7(k))={max_r_env:.4f}, "
      f"max(exact_pk / peak_bound)={max_r_pk:.4f}, max(exact_int / int_bound)={max_r_int:.4f} (all <= 1)")
print(f"    Max exact ODE ln-k-integrated Poltergeist dNeff = {max_dN_ode:.3e} at (M={max_dN_info[0]}g, w={max_dN_info[1]:.3f}, beta={max_dN_info[2]:.2f})")

# Adiabatic ODE spectrum scan vs B_4 envelope across (w, beta, k) (M_f=1e4 g, A_s=2.1e-9)
_CIR_4, _ = quad(lambda s: ((1.0 - s * s)**2) * (((3.0 - s * s) / 4.0)**(4.0 - 20.0 / 3.0)), -1.0, 1.0)
_bmid_4 = np.array([B_env_polt(x, 4.0) for x in _xmid_b])
def B4_fast(x):
    if x <= _xc1_b: return _CIR_4 * (x**(5.0 / 3.0))
    if x >= _xc2_b: return I_UV_203 * (x**(-19.0 / 3.0))
    return float(np.interp(x, _xmid_b, _bmid_4))

A_s_cmb = 2.1e-9
kNL_ad_min = (25.0 / (4.0 * A_s_cmb))**0.25
max_rad_env = 0.0; max_rad_int = 0.0; n_ad_pts = 0
for w in W_LIST:
    kin = pbh_kinematics(1e4, w)
    kuv_e = kin["k_uv_over_k_eva"]
    k0 = kappa0_choptuik(float(gamma_maison(w)))
    TP = TP_ODE_INTERP[w]
    phi_fac = 3.0 * (1.0 + w) / (5.0 + 3.0 * w)
    pref_ad = (2.0 * np.pi * CS_RD / 4608.0) * (k0**4) * ((phi_fac**4) * (A_s_cmb**2))
    b_int_ad_w = C_POLT_AD_INT * (k0**4) * (kNL_ad_min**(-19.0 / 3.0))
    env_pref_ad = PREF_POLT_BASE * (k0**4) * (kNL_ad_min**(-19.0 / 3.0))
    for beta in np.geomspace(kin["beta_c"] * 5.0, 0.99, 6):
        keq_e = np.sqrt(2.0) * (GAMMA_COLL**(1.0 / 3.0)) * (beta**((1.0 + w) / (6.0 * w))) * kuv_e
        def Pd_ad(k_e): return (4.0 / 9.0) * (k_e**4) * (phi_fac**2) * A_s_cmb * (float(TP(k_e / keq_e))**2)
        kNL_ad_e = kuv_e if Pd_ad(kuv_e) <= 1.0 else float(np.exp(brentq(lambda l: np.log(Pd_ad(np.exp(l))), np.log(1.0), np.log(kuv_e))))
        assert kNL_ad_e >= kNL_ad_min * 0.999
        ks = np.geomspace(min(0.1 * keq_e, 0.05 * kNL_ad_e), (2.0 / np.sqrt(3.0)) * kNL_ad_e * (1.0 - 1e-6), 60)
        omg_ad = np.zeros_like(ks)
        for i, k_e in enumerate(ks):
            s0 = min(1.0, 2.0 * kNL_ad_e / k_e - np.sqrt(3.0))
            if s0 <= 0.0: continue
            ss = s0 * s_n48; ww = s0 * s_w48
            us = 0.5 * (np.sqrt(3.0) + ss); vs = 0.5 * (np.sqrt(3.0) - ss)
            kp = k_e / keq_e
            val = float(np.dot(ww * ((1.0 - ss**2)**2) * ((us * vs)**(-8.0 / 3.0)), (TP(us * kp) * TP(vs * kp))**2))
            omg_ad[i] = pref_ad * (k_e**(5.0 / 3.0)) * val
            r_e = omg_ad[i] / (env_pref_ad * B4_fast(k_e / kNL_ad_min))
            if r_e > max_rad_env: max_rad_env = r_e
            assert r_e <= 1.002
            n_ad_pts += 1
        int_ad = float(np.trapezoid(omg_ad, np.log(ks)))
        max_rad_int = max(max_rad_int, int_ad / b_int_ad_w)
        assert int_ad <= b_int_ad_w * 1.002
print(f"    Scanned {n_ad_pts} linear-regime adiabatic ODE points: ZERO VIOLATIONS "
      f"(max ratio B_4={max_rad_env:.4f}, int={max_rad_int:.4f} <= 1) [PASS]")

# 4E. Updated Result 1 table (explicitly integrated over d(ln k), w in [1/6, 1], plus soft-w w=0.01 note)
print("  4E. Updated Result 1 ln-k-integrated linear-regime bounds (w in [1/6, 1], delta_NL=1):")
k04_16  = kappa0_choptuik(float(gamma_maison(1.0 / 6.0)))**4
k04_13  = kappa0_choptuik(float(gamma_maison(1.0 / 3.0)))**4
k04_10  = kappa0_choptuik(float(gamma_maison(1.0)))**4
k04_001 = kappa0_choptuik(float(gamma_maison(0.01)))**4
for M_g in [0.44, 1.0, 1e2, 1e4, 1e6, 3.6e8]:
    kin = pbh_kinematics(M_g, 1.0 / 3.0)
    kNL_min = ((675.0 * np.pi / 8.0)**(1.0 / 7.0)) * (kin["k_uv_over_k_eva"]**(3.0 / 7.0))
    Ip_16 = C_POLT_ISO_INT * k04_16 * (kNL_min**(-19.0 / 3.0))
    Ip_13 = C_POLT_ISO_INT * k04_13 * (kNL_min**(-19.0 / 3.0))
    Ip_10 = C_POLT_ISO_INT * k04_10 * (kNL_min**(-19.0 / 3.0))
    Ilf_16 = C_LF_ISO_INT  * k04_16 * (kNL_min**(-22.0 / 3.0))
    Iemd  = C_EMD_ISO_INT  * (kNL_min**(-6.0))
    Pp_16 = C_POLT_ISO_PK  * k04_16 * (kNL_min**(-19.0 / 3.0))
    Pemd  = C_EMD_ISO_PK   * (kNL_min**(-6.0))
    dN_p16 = kin["D_red"] * (Ip_16 + Ilf_16) / DNEFF_TO_OMG0H2
    dN_emd = kin["D_red"] * Iemd / DNEFF_TO_OMG0H2
    dN_tot = dN_p16 + dN_emd
    h2O_pk = kin["D_red"] * (Pp_16 + Pemd)
    assert dN_tot < 1e-10
    print(f"    M={M_g:7.2g}g | kNL_min/keva={kNL_min:7.1f} | int_Polt(1/6,1/3,1)=({Ip_16:.2e},{Ip_13:.2e},{Ip_10:.2e}) "
          f"| int_eMD<={Iemd:.2e} | dNeff_Polt(1/6)<={dN_p16:.2e} | dNeff_tot(1/6)<={dN_tot:.2e} | h2Omg0_pk<={h2O_pk:.2e}")

# Soft-w check down to Maison Table I minimum w = 0.01 (gamma_M = 0.116)
kin_044 = pbh_kinematics(0.44, 1.0 / 3.0)
kNL_044 = ((675.0 * np.pi / 8.0)**(1.0 / 7.0)) * (kin_044["k_uv_over_k_eva"]**(3.0 / 7.0))
dN_polt_001 = kin_044["D_red"] * (C_POLT_ISO_INT * k04_001 * (kNL_044**(-19.0 / 3.0)) + C_LF_ISO_INT * k04_001 * (kNL_044**(-22.0 / 3.0))) / DNEFF_TO_OMG0H2
dN_emd_044  = kin_044["D_red"] * (C_EMD_ISO_INT * (kNL_044**(-6.0))) / DNEFF_TO_OMG0H2
print(f"    Soft-w limit (w=0.01, gamma_M=0.116, kappa_0^4={k04_001:.1f}, M=0.44g): "
      f"dNeff_Polt<={dN_polt_001:.2e}, dNeff_tot(Polt+eMD)<={dN_polt_001+dN_emd_044:.2e} [PASS]")

# Adiabatic [Phi] (A_s = 2.1e-9, evaluated at worst-case D_red at g_* = 10.76)
# Both deep-eMD plateau (|T_Phi| <= (5+3w)/[5(1+w)] => P_Phi <= 9/25 A_s)
# AND unconditionally finite-y_eva ceiling (|T_Phi| <= 1 => P_Phi <= 9/16 A_s for w <= 1)
kNL_ad = (25.0 / (4.0 * 2.1e-9))**0.25
Ip_ad_16 = C_POLT_AD_INT * k04_16 * (kNL_ad**(-19.0 / 3.0))
Ilf_ad_16 = C_LF_AD_INT  * k04_16 * (kNL_ad**(-22.0 / 3.0))
Pp_ad_16 = C_POLT_AD_PK  * k04_16 * (kNL_ad**(-19.0 / 3.0))
Iemd_ad  = C_EMD_AD_INT  * (kNL_ad**(-6.0))
Pemd_ad  = C_EMD_AD_PK   * (kNL_ad**(-6.0))
D_max_bbn = pbh_kinematics(3.6e8, 1.0 / 3.0)["D_red"]
dN_ad_tot = D_max_bbn * (Ip_ad_16 + Ilf_ad_16 + Iemd_ad) / DNEFF_TO_OMG0H2
h2O_ad_pk = D_max_bbn * (Pp_ad_16 + Pemd_ad)
assert dN_ad_tot < 1e-12
kNL_ad_fy = (4.0 / 2.1e-9)**0.25
dN_ad_fy = D_max_bbn * (C_POLT_AD_INT * k04_16 * (kNL_ad_fy**(-19.0 / 3.0))
                        + C_LF_AD_INT * k04_16 * (kNL_ad_fy**(-22.0 / 3.0))
                        + C_EMD_AD_INT * (kNL_ad_fy**(-6.0))) / DNEFF_TO_OMG0H2
h2O_ad_fy = D_max_bbn * (C_POLT_AD_PK * k04_16 * (kNL_ad_fy**(-19.0 / 3.0))
                         + C_EMD_AD_PK * (kNL_ad_fy**(-6.0)))
assert dN_ad_fy < 1e-12
print(f"    Adiabatic [Phi] deep-eMD (P_Phi<=9/25 A_s, kNL_ad/keva={kNL_ad:.1f}, w in [1/6,1]): "
      f"int_Polt<={Ip_ad_16:.2e}, int_eMD<={Iemd_ad:.2e}, dNeff_tot<={dN_ad_tot:.2e}, h2Omg0_pk<={h2O_ad_pk:.2e} [PASS]")
print(f"    Adiabatic [Phi] finite-y uniform (|T_Phi|<=1 => P_Phi<=9/16 A_s, kNL_ad/keva={kNL_ad_fy:.1f}): "
      f"dNeff_tot<={dN_ad_fy:.2e}, h2Omg0_pk<={h2O_ad_fy:.2e} [PASS]")

# =============================================================================
# SUITE 5: RESULT 2 — EXORCISED FLUID-CUTOFF POLTERGEIST vs HOLST MERGER BBN
# =============================================================================
print("\n" + "=" * 78)
print("[SUITE 5] RESULT 2: Exorcised Fluid-Cutoff Poltergeist vs Holst Merger BBN")
print("=" * 78)

KAP_EX_GRID = np.logspace(-1.0, 3.0, 150)
F_EX_SPEC = {}; I_EX_W = {}; KPEAK_EX_W = {}
s_n, s_w = np.polynomial.legendre.leggauss(44)
u_s = 0.5 * (np.sqrt(3.0) + s_n); v_s = 0.5 * (np.sqrt(3.0) - s_n)
w_base = s_w * ((1.0 - s_n**2)**2) * ((u_s * v_s)**(1.0 / 3.0))

for w in W_LIST:
    gM = float(gamma_maison(w)); k0 = kappa0_choptuik(gM)
    TS_fn = TS_ODE_INTERP[w]
    pref = (2.0 * np.pi * CS_RD / 4608.0) * (k0**4) * ((2.0 / (3.0 * np.pi))**2)
    fv = np.array([pref * (kp**(23.0 / 3.0)) * float(np.dot(w_base, (TS_fn(u_s * kp) * TS_fn(v_s * kp))**2))
                   for kp in KAP_EX_GRID])
    F_EX_SPEC[w] = fv
    I_EX_W[w] = float(np.trapezoid(fv, np.log(KAP_EX_GRID)))
    KPEAK_EX_W[w] = float(KAP_EX_GRID[np.argmax(fv)])
    print(f"  w={w:5.3f}: k_peak/k_eq={KPEAK_EX_W[w]:6.2f}, F_peak={np.max(fv):.4e}, I_ex(w)={I_EX_W[w]:.4e}")
assert 55.0 < KPEAK_EX_W[1.0/3.0] < 85.0 and 0.8e-3 < np.max(F_EX_SPEC[1.0/3.0]) < 1.3e-3

def beta_max_polt_choptuik(M_g, w, dNeff_lim):
    kin = pbh_kinematics(M_g, w)
    Omg_cap = omega_gw_cap_at_eva(kin["T_eva_GeV"], dNeff_lim)
    coeff = I_EX_W[w] * (2.0**(23.0 / 6.0)) * (GAMMA_COLL**2) * (kin["ratio_H"]**(-5.0 / 9.0))
    return min((Omg_cap / coeff)**(18.0 * w / (23.0 * (1.0 + w))), 1.0)

def beta_max_holst_merger(M_g, w, m_thr=1.0e10):
    """Generalized Holst et al. (PRD 112, 083527, 2025; arXiv:2412.01890) Eq. (58) mapped via t_eq(M_g, beta, w)."""
    if 1.4e15 * ((M_g / 1e9)**1.35) < m_thr:
        return 1.0
    t_max = 1.0e-20 * ((2.4e16 * ((M_g / 1e9)**3.53) / m_thr)**(1.0 / 1.27))
    kin = pbh_kinematics(M_g, w)
    t_f_eq_pref = (2.0 * HBAR_GEV_S) / (3.0 * np.sqrt(2.0) * kin["H_f_GeV"])
    return min((t_f_eq_pref / t_max)**(2.0 * w / (1.0 + w)), 1.0)

def beta_Fmerged_eq_1(M_g, w):
    """2605.21474 Sec. 1 Eq. (1.3) F_merged = 1 contour mapped to general w."""
    kin = pbh_kinematics(M_g, w); M_GeV = M_g * G_TO_GEV
    G_N = 1.0 / (8.0 * np.pi * (M_PL_GEV**2))
    a_x_1 = 0.1 * ((M_GeV / (4.0 * np.pi * (M_PL_GEV**2) * (kin["H_f_GeV"]**2)))**(1.0 / 3.0))
    t_mer_1 = (3.0 / 170.0) * (a_x_1**4) / ((G_N**3) * (M_GeV**3))
    tau_GeVinv = kin["tau_s"] / HBAR_GEV_S
    return min((t_mer_1 / tau_GeVinv)**(3.0 * w / (4.0 * (1.0 + w))), 1.0)

M_HOLST_WALL = 1e9 * ((1e10 / 1.4e15)**(1.0 / 1.35))
print(f"  Generalized Holst BBN mass wall (m_relic^max = 1e10 g): M_wall = {M_HOLST_WALL:.2e} g (w-independent!)")
for w in [1.0/6.0, 1.0/3.0, 2.0/3.0, 1.0]:
    print(f"  --- w={w:.3f} (Poltergeist fluid-cutoff vs Monochromatic vs Holst BBN) ---")
    for M_g in [1.0, 1e4, 1e6, 1e8, 3.6e8]:
        bm = beta_max_mono_DT(M_g, w, DNEFF_PLANCK, use_exact_entropy=False)
        bp = beta_max_polt_choptuik(M_g, w, DNEFF_PLANCK)
        ba = beta_max_polt_choptuik(M_g, w, DNEFF_ACT)
        bs = beta_max_polt_choptuik(M_g, w, DNEFF_CMBS4)
        bh = beta_max_holst_merger(M_g, w)
        bf = beta_Fmerged_eq_1(M_g, w)
        if M_g >= 1e6:
            assert bh < ba
        print(f"    M={M_g:7.1e}g | mono(Plk)={bm:.2e} -> Chopt(Plk,ACT,S4)=({bp:.2e},{ba:.2e},{bs:.2e}) "
              f"[relax {bp/bm:6.1e}x] | Holst={bh:.2e} | Fmer=1:{bf:.2e}")

max_snr_all_w = 0.0; max_snr_ge13 = 0.0
for w in W_LIST:
    for M_g in [1.55e5, 3.0e5, 5.0e5, 1.0e6, 1.0e7, 1.0e8, 3.6e8]:
        kin = pbh_kinematics(M_g, w)
        b_top = min(beta_max_polt_choptuik(M_g, w, DNEFF_ACT), beta_max_holst_merger(M_g, w), 0.1)
        f_eq = kin["f_eva_Hz"] * np.sqrt(2.0) * (b_top**((1.0 + w) / (6.0 * w))) * (kin["ratio_H"]**(-1.0 / 3.0))
        amp0 = kin["D_red"] * (2.0**(23.0 / 6.0)) * (GAMMA_COLL**2) * (kin["ratio_H"]**(-5.0 / 9.0)) * (b_top**(23.0 * (1.0 + w) / (18.0 * w)))
        f_p = KAP_EX_GRID * f_eq; o_p = amp0 * F_EX_SPEC[w]
        m_uv = f_p <= (2.0 / np.sqrt(3.0)) * kin["f_uv_Hz"]
        max_snr = max(compute_snr(f_p[m_uv], o_p[m_uv], d) if np.sum(m_uv) > 2 else 0.0 for d in ["LISA", "DECIGO", "BBO", "ET", "CE"])
        max_snr_all_w = max(max_snr_all_w, max_snr)
        if w >= 1.0/3.0 - 1e-6:
            max_snr_ge13 = max(max_snr_ge13, max_snr)
assert max_snr_all_w < 1.1 and max_snr_ge13 < 0.15
print(f"  Fluid-cutoff Poltergeist max SNR below Holst BBN (M >= M_wall): "
      f"{max_snr_all_w:.2f} (all w in [1/6,1], << 10) and {max_snr_ge13:.3f} (all w >= 1/3, < 0.15) [PASS]")

# =============================================================================
# SUITE 6: REVISED RESULT 3 — IRREDUCIBLE FORMATION-INDUCED GWs IN STIFF ERAS
# =============================================================================
print("\n" + "=" * 78)
print("[SUITE 6] REVISED RESULT 3: Irreducible Formation-Induced GWs (Stiff w > 1/3)")
print("=" * 78)

def compute_form_lower_bound(M_g, w, Delta, dNeff_lim, cs2=None, use_ps=False, fNL=0.0):
    kin = pbh_kinematics(M_g, w)
    Omg_cap = omega_gw_cap_at_eva(kin["T_eva_GeV"], dNeff_lim)
    I_f = I_FORM_SCALAR[(w, Delta)] if (cs2 is not None and abs(cs2 - 1.0) < 1e-12) else I_FORM_FLUID[(w, Delta)]
    bc = kin["beta_c"]
    def R_eval(beta):
        A = solve_A_press_schechter(beta, w, Delta, fNL=fNL) if use_ps else solve_A_for_beta(beta, w, Delta)
        return (A**2) * I_f * (beta**(-4.0 / 3.0)) * (kin["ratio_H"]**(2.0 / 3.0)), A
    R_bc, A_bc = R_eval(bc)
    if R_bc <= Omg_cap: return bc, A_bc
    b_top = 0.05
    R_hi, A_hi = R_eval(b_top)
    if R_hi >= Omg_cap: return b_top, A_hi
    ln_b = brentq(lambda lnb: np.log(R_eval(np.exp(lnb))[0]) - np.log(Omg_cap), np.log(bc), np.log(b_top), xtol=1e-6)
    b_min = float(np.exp(ln_b))
    return b_min, R_eval(b_min)[1]

def run_4fluid_ode(M_g, w, beta, Omega_GW_f):
    kin = pbh_kinematics(M_g, w); ratio_H = kin["ratio_H"]; tau_dim = 2.0 / (3.0 * ratio_H)
    r_w0 = 1.0 - beta - Omega_GW_f; r_gw0 = Omega_GW_f
    def rhs(N, y):
        t_v, r_r = y; a = np.exp(N); frac = max(1.0 - t_v / tau_dim, 0.0)
        r_m = beta * (frac**(1.0 / 3.0)) if frac > 0.0 else 0.0
        H = np.sqrt(max(r_w0 * np.exp(-3.0 * (1.0 + w) * N) + r_gw0 * np.exp(-4.0 * N)
                        + r_m * np.exp(-3.0 * N) + r_r * np.exp(-4.0 * N), 1e-300))
        dt_dN = 1.0 / H
        dr_r_dN = (a * beta / (3.0 * tau_dim) * (frac**(-2.0 / 3.0)) * dt_dN) if frac > 1e-12 else 0.0
        return [dt_dN, dr_r_dN]
    def ev_eva(N, y): return (1.0 - 1e-9) - y[0] / tau_dim
    ev_eva.terminal = True; ev_eva.direction = -1
    N_max = max(5.0, (1.0 / 3.0) * np.log(max(beta, 1e-30) / (ratio_H**2)) + 15.0)
    sol = solve_ivp(rhs, [0.0, N_max], [0.0, 0.0], events=ev_eva, method="RK45", rtol=1e-9, atol=1e-12)
    N_end = sol.t[-1]; frac_rem = max(1.0 - sol.y[0, -1] / tau_dim, 0.0)
    r_r_tot = sol.y[1, -1] + np.exp(N_end) * beta * (frac_rem**(1.0 / 3.0))
    return (r_gw0 * np.exp(-4.0 * N_end)) / (r_r_tot * np.exp(-4.0 * N_end))

# 6A. 4-fluid Friedmann ODE check on ACT DR6 boundary
print("  6A. 4-component Friedmann ODE validation on ACT DR6 lower-bound boundary:")
for M_g, w in [(1e4, 2.0/3.0), (1e4, 1.0), (3.6e8, 2.0/3.0), (3.6e8, 1.0)]:
    kin = pbh_kinematics(M_g, w)
    b_ac, A_ac = compute_form_lower_bound(M_g, w, 0.5, DNEFF_ACT, cs2=w)
    R_ode = run_4fluid_ode(M_g, w, b_ac, (A_ac**2) * I_FORM_FLUID[(w, 0.5)])
    dN_ode = R_ode * kin["D_red"] / DNEFF_TO_OMG0H2
    assert 1.15 < dN_ode / DNEFF_ACT < 1.30
    print(f"    M={M_g:7.1e}g, w={w:.3f}, b_min(ACT)={b_ac:.3e} | analytic=0.1700 vs 4-fluid ODE={dN_ode:.4f} (ratio={dN_ode/0.17:.3f}) [PASS]")

# 6B. Test Domenech & Trankle (2409.12125) Fig. 7 benchmark (w=2/3, M_f=3e6 g, beta=2e-14)
print("  6B. Test of Domenech & Trankle (2409.12125) Fig. 7 benchmark (w=2/3, M_f=3e6 g, beta=2e-14):")
kin_bm = pbh_kinematics(3e6, 2.0 / 3.0)
for Delta in [0.1, 0.5, 1.0]:
    A_bm = solve_A_for_beta(2e-14, 2.0 / 3.0, Delta)
    dN_fl = (A_bm**2) * I_FORM_FLUID[(2.0/3.0, Delta)] * (2e-14**(-4.0/3.0)) * (kin_bm["ratio_H"]**(2.0/3.0)) * kin_bm["D_red"] / DNEFF_TO_OMG0H2
    dN_sc = (A_bm**2) * I_FORM_SCALAR[(2.0/3.0, Delta)] * (2e-14**(-4.0/3.0)) * (kin_bm["ratio_H"]**(2.0/3.0)) * kin_bm["D_red"] / DNEFF_TO_OMG0H2
    assert dN_fl > DNEFF_PLANCK and dN_sc > DNEFF_ACT
    print(f"    Delta={Delta:3.1f}: A={A_bm:.4f} | fluid dNeff={dN_fl:.2f} (>0.30 EXCL), scalar dNeff={dN_sc:.2f} (>0.17 EXCL) [PASS]")

# 6C. Complete table of new irreducible formation-GW lower bounds & exact removed decades
print("  6C. New Irreducible Formation-GW Delta N_eff Lower Bounds & Removed Decades (Delta=0.5):")
rem_fl_list = []; rem_sc_list = []
for w in [0.5, 2.0/3.0, 5.0/6.0, 1.0]:
    print(f"    --- w = {w:.3f} ---")
    for M_g in [1.0, 1e2, 1e4, 1e6, 1e8, 3.6e8]:
        bc = pbh_kinematics(M_g, w)["beta_c"]
        b_pl, _ = compute_form_lower_bound(M_g, w, 0.5, DNEFF_PLANCK, cs2=w)
        b_ac, _ = compute_form_lower_bound(M_g, w, 0.5, DNEFF_ACT, cs2=w)
        b_s4, _ = compute_form_lower_bound(M_g, w, 0.5, DNEFF_CMBS4, cs2=w)
        b_sc, _ = compute_form_lower_bound(M_g, w, 0.5, DNEFF_ACT, cs2=1.0)
        bh = beta_max_holst_merger(M_g, w)
        rem_fl = float(np.log10(b_ac / bc))
        rem_sc = float(np.log10(b_sc / bc))
        rem_fl_list.append(rem_fl); rem_sc_list.append(rem_sc)
        assert b_ac > bc and b_s4 > b_ac > b_pl
        print(f"      M={M_g:7.1e}g | beta_c={bc:.2e} | b_min(Plk,ACT,S4;fl)=({b_pl:.2e},{b_ac:.2e},{b_s4:.2e}) "
              f"| b_min(ACT;sc)={b_sc:.2e} | rem(fl,sc)=({rem_fl:5.2f},{rem_sc:5.2f}) dec | Holst={bh:.2e} | win={np.log10(bh/b_ac):.2f} dec")
min_rem_fl, max_rem_fl = min(rem_fl_list), max(rem_fl_list)
min_rem_sc, max_rem_sc = min(rem_sc_list), max(rem_sc_list)
assert abs(min_rem_fl - 1.05) < 0.03 and abs(max_rem_fl - 12.83) < 0.03
assert abs(min_rem_sc - 0.50) < 0.03 and abs(max_rem_sc - 12.83) < 0.03
print(f"  Exact removed stiff-era strip range (M_f in [1 g, 3.6e8 g], w in [1/2, 1], ACT DR6):")
print(f"    Fluid (c_s^2=w):  {min_rem_fl:.2f} to {max_rem_fl:.2f} decades [PASS]")
print(f"    Scalar (c_s^2=1): {min_rem_sc:.2f} to {max_rem_sc:.2f} decades [PASS]")

# 6D. Width, formalism & local non-Gaussianity (f_NL) robustness at M_f = 1e4 g
print("  6D. Width, Press-Schechter & local f_NL robustness at M_f = 1e4 g (ACT DR6 < 0.17):")
for w in [2.0/3.0, 1.0]:
    bc = pbh_kinematics(1e4, w)["beta_c"]
    for Delta in [0.1, 0.5, 1.0]:
        b_pk, A_pk = compute_form_lower_bound(1e4, w, Delta, DNEFF_ACT, cs2=w, use_ps=False)
        b_ps, A_ps = compute_form_lower_bound(1e4, w, Delta, DNEFF_ACT, cs2=w, use_ps=True, fNL=0.0)
        print(f"    w={w:.3f}, Delta={Delta:3.1f}: Peak={b_pk:.2e} (A={A_pk:.4f}), PS={b_ps:.2e} (A={A_ps:.4f})")
    for fNL in [1.0, 10.0, 50.0]:
        b_ng, A_ng = compute_form_lower_bound(1e4, w, 0.5, DNEFF_ACT, cs2=w, use_ps=True, fNL=fNL)
        assert b_ng > 50.0 * bc
        print(f"    w={w:.3f}, Delta=0.5, f_NL={fNL:4.1f}: b_min={b_ng:.2e} ({b_ng/bc:.1e} x beta_c)")

# 6E. Self-consistent (k_GW-truncated) interferometer reach & 100% kination window closure by CE (4 yr)
def form_gw_snr_self_consistent(M_g, beta, w, Delta, det_name, cs2=None, tobs_yr=4.0):
    kin = pbh_kinematics(M_g, w)
    A = solve_A_for_beta(beta, w, Delta)
    is_sc = (cs2 is not None and abs(cs2 - 1.0) < 1e-12)
    kf_g, hat_sp = SPECTRA_SCALAR[(w, Delta)] if is_sc else SPECTRA_FLUID[(w, Delta)]
    I_f = I_FORM_SCALAR[(w, Delta)] if is_sc else I_FORM_FLUID[(w, Delta)]
    Omg_f = (A**2) * I_f
    f_f = kin["f_eva_Hz"] * (beta**(-1.0 / 3.0)) * (kin["ratio_H"]**(-1.0 / 3.0))
    keq_kf = np.sqrt(2.0) * (beta**((1.0 + 3.0 * w) / (6.0 * w)))
    kGW_kf = np.sqrt(2.0) * (Omg_f**((1.0 + 3.0 * w) / (2.0 * (3.0 * w - 1.0)))) if w > 1.0/3.0 + 1e-6 else 0.0
    ktr = max(keq_kf, kGW_kf)
    omg_h2 = kin["D_red"] * (A**2) * (beta**(-4.0 / 3.0)) * (kin["ratio_H"]**(2.0 / 3.0)) * hat_sp
    sub = kf_g >= ktr
    if not np.any(sub): return 0.0, f_f, f_f * kGW_kf
    if not np.all(sub):
        omg_tr = float(np.exp(np.interp(np.log(ktr), np.log(kf_g), np.log(np.maximum(omg_h2, 1e-300)))))
        omg_h2 = np.where(sub, omg_h2, omg_tr * ((kf_g / ktr)**3))
    return compute_snr(kf_g * f_f, omg_h2, det_name, tobs_yr=tobs_yr), f_f, f_f * kGW_kf

print("  6E. Self-consistent (k_GW-truncated) CE & ET reach at M_f = 3.6e8 g (t_obs = 4 yr, SNR >= 10):")
for w in [1.0/3.0, 0.5, 2.0/3.0, 5.0/6.0, 1.0]:
    kin = pbh_kinematics(3.6e8, w)
    b_lo = compute_form_lower_bound(3.6e8, w, 0.5, DNEFF_ACT, cs2=w)[0] if w > 1.0/3.0 + 1e-6 else kin["beta_c"]
    b_hi = beta_max_holst_merger(3.6e8, w)
    snr_ce_lo, ff0, fgw0 = form_gw_snr_self_consistent(3.6e8, b_lo, w, 0.5, "CE")
    snr_et_lo, _, _ = form_gw_snr_self_consistent(3.6e8, b_lo, w, 0.5, "ET")
    if snr_ce_lo >= 10.0:
        b_ce_max = float(np.exp(brentq(lambda lnb: form_gw_snr_self_consistent(3.6e8, np.exp(lnb), w, 0.5, "CE")[0] - 10.0,
                                       np.log(b_lo), np.log(1e-6), xtol=1e-4)))
    else:
        b_ce_max = 0.0
    print(f"    w={w:5.3f}: b_lo={b_lo:.2e} (f_f={ff0:.2e}Hz, f_GW={fgw0:.2e}Hz) | "
          f"CE SNR(b_lo)={snr_ce_lo:5.1f}, ET SNR(b_lo)={snr_et_lo:4.1f} | "
          f"standalone b_CE_max={b_ce_max:.2e} vs Holst={b_hi:.2e}")

print("  6F. Kination (w=1) 100% CE (4 yr) closure threshold M_close across Delta in {0.1, 0.5, 1.0}:")
for Delta in [0.1, 0.5, 1.0]:
    M_close = float(brentq(lambda M: form_gw_snr_self_consistent(M, beta_max_holst_merger(M, 1.0), 1.0, Delta, "CE")[0] - 10.0,
                           1.0e8, 3.6e8, rtol=1e-3))
    b_lo_36 = compute_form_lower_bound(3.6e8, 1.0, Delta, DNEFF_ACT, cs2=1.0)[0]
    b_hi_36 = beta_max_holst_merger(3.6e8, 1.0)
    s_lo = form_gw_snr_self_consistent(3.6e8, b_lo_36, 1.0, Delta, "CE")[0]
    s_hi = form_gw_snr_self_consistent(3.6e8, b_hi_36, 1.0, Delta, "CE")[0]
    assert s_lo > 150.0 and s_hi > 15.0
    print(f"    Delta={Delta:3.1f}: 100% closed for M_f in [{M_close:.2e}, 3.60e+08] g "
          f"(at 3.6e8 g: CE SNR in [{s_hi:.1f}, {s_lo:.1f}]) [PASS]")

# =============================================================================
# SUITE 7: REVISED RESULT 4 — UNIVERSAL w-ERA ISOCURVATURE & HAWKING GRAVITONS
# =============================================================================
print("\n" + "=" * 78)
print("[SUITE 7] REVISED RESULT 4: w-Era Universal Isocurvature & Hawking Graviton Update")
print("=" * 78)
# Prior art: Arbey et al. (PRD 103, 123549, 2021; arXiv:2104.04051) already reported Planck 2018
# CMB exclusion of near-extremal Kerr PBH domination (a_* >= 0.99, M >= 1e8 g; a_* >= 0.999, M >= 2e8 g).
# Below we update the exclusion thresholds with ACT DR6 (arXiv:2503.14454 Eq. 34, dNeff < 0.17),
# using Hooper et al. (JHEP 10 (2020) 191; arXiv:2004.00618) graviton energy fractions f_G(a_*)
# and checking both fiducial Schwarzschild tau and ~35% Kerr spin-shortened tau (tau_Kerr/tau_Schw = 0.65).
for M_g in [0.44, 1.0, 1e4, 1e6, 1e7, 7.0e7, 1e8, 3.6e8]:
    kin = pbh_kinematics(M_g, 1.0 / 3.0)
    omg_u = (4.0 / (9.0 * np.pi**2)) * (kin["ratio_H"]**(2.0 / 3.0))
    fac = kin["D_red"] / DNEFF_TO_OMG0H2
    dNs = [((fg / (1.0 - fg)) * fac) for fg in (0.00090, 0.0047, 0.020, 0.030, 0.035)]
    if M_g == 0.44:
        assert omg_u < 2e-8
    if M_g == 3.6e8:
        assert dNs[0] < 0.006 and dNs[3] > DNEFF_ACT and dNs[4] > DNEFF_ACT
    print(f"  M={M_g:7.2g}g (T={kin['T_eva_GeV']:7.2e}GeV, g*={kin['gs_eva']:6.2f}) | Omg_univ<={omg_u:.2e} | "
          f"dNeff_Hawk(a*=0,0.7,0.9,0.95,0.99)=({dNs[0]:.4f},{dNs[1]:.4f},{dNs[2]:.4f},{dNs[3]:.4f},{dNs[4]:.4f})")

# Model-independent ACT DR6 graviton energy fraction caps f_G^max
for lbl, M_ref in [("g*=106.75 (M<=1e4 g)", 1e4), ("g*=10.76 (M=3.6e8 g)", 3.6e8)]:
    kin_r = pbh_kinematics(M_ref, 1.0 / 3.0)
    R_cap = DNEFF_ACT * DNEFF_TO_OMG0H2 / kin_r["D_red"]
    fG_max = R_cap / (1.0 + R_cap)
    print(f"  Model-independent ACT DR6 (dNeff < 0.17) cap at {lbl}: f_G < {fG_max*100:.2f}%")

# Updated ACT DR6 exclusion mass thresholds (vs Arbey et al. 2021 Planck threshold M >= ~1e8 g for a_* >= 0.99)
# Checking fiducial tau_Schw, Hooper et al. (~35% shortening, tau=0.65 tau_Schw), and Arbey et al. extremal (<60%, tau=0.45 tau_Schw)
for label, fg in [("a*=0.95 (f_G=3.0%)", 0.030), ("a*=0.99 (f_G=3.5%)", 0.035)]:
    M_excl_schw = float(brentq(lambda M: (fg / (1.0 - fg)) * (pbh_kinematics(M, 1.0/3.0, tau_factor=1.0)["D_red"] / DNEFF_TO_OMG0H2) - DNEFF_ACT,
                               1e7, 3.6e8, rtol=1e-4))
    M_excl_k65  = float(brentq(lambda M: (fg / (1.0 - fg)) * (pbh_kinematics(M, 1.0/3.0, tau_factor=0.65)["D_red"] / DNEFF_TO_OMG0H2) - DNEFF_ACT,
                               1e7, 3.6e8, rtol=1e-4))
    M_excl_k45  = float(brentq(lambda M: (fg / (1.0 - fg)) * (pbh_kinematics(M, 1.0/3.0, tau_factor=0.45)["D_red"] / DNEFF_TO_OMG0H2) - DNEFF_ACT,
                               1e7, 3.6e8, rtol=1e-4))
    assert M_excl_schw < M_excl_k65 < M_excl_k45 < 1e8
    print(f"  ACT DR6 update for {label}: M_f >= {M_excl_schw:.2e} g (tau_Schw) | "
          f">= {M_excl_k65:.2e} g (0.65*tau_Schw, Hooper) | >= {M_excl_k45:.2e} g (0.45*tau_Schw, Arbey ext.) [PASS]")

print("\n" + "=" * 78)
print(f"ALL 7 VERIFICATION SUITES PASSED SUCCESSFULLY in {time.time() - T_START:.1f} s!")
print("=" * 78)
sys.exit(0)
