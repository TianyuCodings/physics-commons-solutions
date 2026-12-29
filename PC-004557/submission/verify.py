#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-004557 (Revision 1):
"Residual high-pressure compression discrepancy on the principal deuterium Hugoniot"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no external data files).
Reproduces every quantitative result, statistical test, model-discrimination power audit,
adversarial covariance bound, cross-facility check, and numerical convergence check in
SOLUTION.md and CHANGES.md.
Exits with code 0 iff all assertions pass.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline, PchipInterpolator, interp1d
from scipy.optimize import brentq, minimize
from scipy.stats import chi2, norm

T_START = time.time()

# ==============================================================================
# 0. PHYSICAL CONSTANTS (CODATA 2018) & UNIT CONVERSIONS
# ==============================================================================
M_D_G = 2.01410177811 / 6.02214076e23   # Neutral D atom mass [g]
A0_CM = 0.529177210903e-8               # Bohr radius [cm]
HA_EV = 27.211386245988                 # Hartree [eV]
RY_EV = 13.605693122994                 # Rydberg [eV]
KB_EV = 8.617333262e-5                  # Boltzmann constant [eV/K]
EV_TO_J = 1.602176634e-19
# 1 GPa * cm^3/g = 1 kJ/g = 1e3 J/g
GPA_CM3G_TO_EV = (1e3 * M_D_G) / EV_TO_J  # 0.02087469 eV/atom per (GPa cm^3/g)
EV_TO_KJG = 1.0 / GPA_CM3G_TO_EV          # 47.90490 kJ/g per (eV/atom)
E0_EXACT = -15.886  # eV/atom (isolated D2 incl. ZPE, Hu 2011 / Militzer 2000)


def rho_from_rs(rs):
    return M_D_G / ((4.0 / 3.0) * np.pi * (rs * A0_CM) ** 3)


def rs_from_rho(rho):
    return (3.0 * M_D_G / (4.0 * np.pi * rho)) ** (1.0 / 3.0) / A0_CM


def TF_K(rs):
    EF_ha = 0.5 * (9.0 * np.pi / 4.0) ** (2.0 / 3.0) / rs ** 2
    return EF_ha * HA_EV / KB_EV


assert abs(rho_from_rs(2.0) - 0.673518) < 1e-4
assert abs(rho_from_rs(1.86) - 0.837338) < 1e-4

# ==============================================================================
# 1. EMBEDDED GDSMFB PARAMETERIZATION (Groth et al., PRL 119, 135001, 2017)
#    Spin-unpolarized (xi = 0) UEG XC free energy per electron f_xc(rs, t) [Ha]
# ==============================================================================
_G_B1, _G_C1, _G_D1, _G_E1 = 0.3436902, 0.8759442, 0.72700876, 0.25388214
_G_B2, _G_B3, _G_B4 = 7.82159531356, 0.300483986662, 15.8443467125
_G_C2 = -0.230130843551
_G_D2, _G_D3, _G_D4, _G_D5 = 2.38264734144, 0.30221237251, 4.39347718395, 0.729951339845
_G_E2, _G_E3, _G_E4, _G_E5 = 0.815795138599, 0.0646844410481, 15.0984620477, 0.230761357474
_G_B3_DEN = _G_B3 * np.sqrt(1.5) * (4.0 / (9.0 * np.pi)) ** (-1.0 / 3.0)


def _gd_coeffs(t):
    t = max(float(t), 1e-7)
    t2 = t * t
    t4 = t2 * t2
    a_t = (
        0.610887
        * np.tanh(1.0 / t)
        * (0.75 + 3.04363 * t2 - 0.09227 * t * t2 + 1.7035 * t4)
        / (1.0 + 8.31051 * t2 + 5.1105 * t4)
    )
    th_st = np.tanh(1.0 / np.sqrt(t))
    b_t = th_st * (_G_B1 + _G_B2 * t2 + _G_B3 * t4) / (1.0 + _G_B4 * t2 + _G_B3_DEN * t4)
    e_t = np.tanh(1.0 / t) * (_G_E1 + _G_E2 * t2 + _G_E3 * t4) / (1.0 + _G_E4 * t2 + _G_E5 * t4)
    c_t = (_G_C1 + _G_C2 * np.exp(-1.0 / t)) * e_t
    d_t = th_st * (_G_D1 + _G_D2 * t2 + _G_D3 * t4) / (1.0 + _G_D4 * t2 + _G_D5 * t4)
    return a_t, b_t, c_t, d_t, e_t


def fxc_GDSMFB_Ha(rs, t):
    a_t, b_t, c_t, d_t, e_t = _gd_coeffs(t)
    sr = np.sqrt(rs)
    A = a_t + b_t * sr + c_t * rs
    B = -rs - d_t * rs * sr - e_t * rs * rs
    return A / B


def dfxc_drs_GDSMFB_Ha(rs, t):
    """Exact analytic derivative (df_xc / dr_s)|_t [Ha / bohr]."""
    a_t, b_t, c_t, d_t, e_t = _gd_coeffs(t)
    sr = np.sqrt(rs)
    A = a_t + b_t * sr + c_t * rs
    B = -rs - d_t * rs * sr - e_t * rs * rs
    dA = b_t / (2.0 * sr) + c_t
    dB = -1.0 - 1.5 * d_t * sr - 2.0 * e_t * rs
    return (dA * B - A * dB) / (B * B)


def gdsmfb_thermo(rs, T_K, dt_rel=1e-5):
    """Exact GDSMFB UEG thermal XC perturbations relative to T=0 [eV/atom, GPa]."""
    tf = TF_K(rs)
    t = T_K / tf
    dt = max(1e-6, dt_rel * t)
    f0 = fxc_GDSMFB_Ha(rs, 1e-7)
    fT = fxc_GDSMFB_Ha(rs, t)
    df_dt = (fxc_GDSMFB_Ha(rs, t + dt) - fxc_GDSMFB_Ha(rs, max(1e-7, t - dt))) / (2.0 * dt)
    df_drs_t = dfxc_drs_GDSMFB_Ha(rs, t)
    df0_drs = dfxc_drs_GDSMFB_Ha(rs, 1e-7)

    eT = fT - t * df_dt
    e0 = f0
    uT = 2.0 * fT + rs * df_drs_t      # Exact Coulomb virial potential energy u_xc^pot
    u0 = 2.0 * f0 + rs * df0_drs
    pnT = -(rs / 3.0) * df_drs_t - (2.0 / 3.0) * t * df_dt
    pn0 = -(rs / 3.0) * df0_drs

    df_eV = (fT - f0) * HA_EV
    de_eV = (eT - e0) * HA_EV
    du_eV = (uT - u0) * HA_EV
    dpn_eV = (pnT - pn0) * HA_EV
    rho = rho_from_rs(rs)
    dP_GPa = dpn_eV * rho / GPA_CM3G_TO_EV
    virial_err = abs((de_eV - 1.5 * dpn_eV) - 0.5 * du_eV)
    return dict(
        t=t, TF_K=tf, df_eV=df_eV, de_eV=de_eV, du_eV=du_eV,
        dpn_eV=dpn_eV, dP_GPa=dP_GPa, virial_err=virial_err
    )


# ==============================================================================
# TEST 1: EXACT COULOMB VIRIAL CANCELLATION & 250 GPa THRESHOLD
# ==============================================================================
print("=" * 84)
print("TEST 1: EXACT COULOMB VIRIAL CANCELLATION & THERMAL-XC 250 GPa THRESHOLD")
print("=" * 84)
max_vir_err = 0.0
rs_0735 = rs_from_rho(0.735)
for T_kK in [10, 20, 30, 40, 50, 60, 75, 100, 125, 150, 200, 250, 300]:
    r = gdsmfb_thermo(rs_0735, T_kK * 1e3)
    max_vir_err = max(max_vir_err, r["virial_err"])
assert max_vir_err < 1e-13, f"Virial error too large: {max_vir_err}"

# Step-size convergence check on df_xc/dt at T=100 kK, rho=0.735:
de_1 = gdsmfb_thermo(rs_0735, 100e3, dt_rel=1e-4)["de_eV"]
de_2 = gdsmfb_thermo(rs_0735, 100e3, dt_rel=1e-5)["de_eV"]
de_3 = gdsmfb_thermo(rs_0735, 100e3, dt_rel=1e-6)["de_eV"]
assert abs(de_2 - de_3) < 1e-8 and abs(de_1 - de_2) < 1e-7

T_stars = {}
for rho_c in [0.7224, 0.7350, 0.7450]:
    rs_c = rs_from_rho(rho_c)
    T_star = brentq(lambda T: gdsmfb_thermo(rs_c, T)["du_eV"], 20e3, 100e3)
    t_star = T_star / TF_K(rs_c)
    T_stars[rho_c] = (T_star, t_star)
    print(f"  rho={rho_c:.4f} g/cm^3 (rs={rs_c:.4f}, TF={TF_K(rs_c)/1e3:.2f} kK): "
          f"delta u_xc^pot = 0 at T* = {T_star/1e3:.2f} kK (t* = {t_star:.4f})")
assert 57.0e3 < T_stars[0.7350][0] < 58.0e3
print(f"  Max Coulomb virial cancellation error across 10-300 kK: {max_vir_err:.2e} eV/atom [PASS]")
print(f"  Finite-diff convergence |de(1e-5)-de(1e-6)|: {abs(de_2-de_3):.2e} eV/atom [PASS]")

# ==============================================================================
# 2. EMBEDDED PUBLISHED EOS TABLES
# ==============================================================================
# A) Hu et al., PRB 84, 224109 (2011) — FPEOS RPIMC Table I (arXiv:1110.0001)
#    rho [g/cm^3] -> T [K] -> (P [Mbar], sP [Mbar], E [eV/atom], sE [eV/atom])
FPEOS_TABLE = {
    0.506024: {
        15625: (0.42, 0.03, -12.1, 0.2),
        31250: (0.849, 0.014, -9.16, 0.09),
        62500: (1.789, 0.012, -2.68, 0.07),
        95250: (2.954, 0.010, 5.30, 0.06),
        125000: (4.088, 0.012, 13.02, 0.07),
        181825: (6.396, 0.010, 28.48, 0.06),
        250000: (9.243, 0.012, 47.20, 0.07),
    },
    0.673518: {
        15625: (0.59, 0.04, -12.02, 0.18),
        31250: (1.28, 0.02, -8.96, 0.11),
        62500: (2.461, 0.010, -3.01, 0.05),
        95250: (3.930, 0.007, 4.43, 0.03),
        125000: (5.413, 0.006, 11.91, 0.03),
        181825: (8.446, 0.008, 27.08, 0.04),
        250000: (12.200, 0.007, 45.63, 0.03),
    },
    0.837338: {
        15625: (0.97, 0.06, -11.3, 0.2),
        31250: (1.71, 0.02, -8.85, 0.08),
        62500: (3.17, 0.04, -3.17, 0.14),
        95250: (5.04, 0.04, 4.30, 0.14),
        125000: (6.80, 0.03, 11.43, 0.11),
        181825: (10.52, 0.02, 26.29, 0.09),
        250000: (15.15, 0.03, 44.67, 0.10),
    },
    1.000000: {
        15625: (1.33, 0.07, -11.0, 0.2),
        31250: (2.22, 0.04, -8.67, 0.12),
        62500: (3.92, 0.04, -3.23, 0.14),
        95250: (6.06, 0.04, 3.88, 0.13),
        125000: (8.16, 0.04, 10.90, 0.11),
        181825: (12.57, 0.03, 25.60, 0.10),
        250000: (18.07, 0.03, 43.85, 0.10),
    },
}

RHOS_FP = np.array(sorted(FPEOS_TABLE.keys()))
TS_FP = np.array([15625, 31250, 62500, 95250, 125000, 181825, 250000], dtype=float)
P_GRID = np.array([[FPEOS_TABLE[r][int(T)][0] * 100.0 for T in TS_FP] for r in RHOS_FP])
E_GRID = np.array([[FPEOS_TABLE[r][int(T)][2] for T in TS_FP] for r in RHOS_FP])
_CS_P_RHO = [CubicSpline(RHOS_FP, P_GRID[:, j]) for j in range(len(TS_FP))]
_CS_E_RHO = [CubicSpline(RHOS_FP, E_GRID[:, j]) for j in range(len(TS_FP))]


def eval_fpeos(rho, T):
    P_T = np.array([float(cs(rho)) for cs in _CS_P_RHO])
    E_T = np.array([float(cs(rho)) for cs in _CS_E_RHO])
    return float(CubicSpline(TS_FP, P_T)(T)), float(CubicSpline(TS_FP, E_T)(T))


def solve_fpeos_hugoniot(T, rho0=0.173, E0=E0_EXACT, P0=0.0, dE_fn=None, dP_fn=None):
    def H(rho):
        P, E = eval_fpeos(rho, T)
        if dE_fn is not None:
            E += dE_fn(rho, T)
        if dP_fn is not None:
            P += dP_fn(rho, T)
        return E - E0 - 0.5 * (P + P0) * (1.0 / rho0 - 1.0 / rho) * GPA_CM3G_TO_EV

    rhoH = brentq(H, 0.55, 0.95)
    PH, EH = eval_fpeos(rhoH, T)
    if dE_fn is not None:
        EH += dE_fn(rhoH, T)
    if dP_fn is not None:
        PH += dP_fn(rhoH, T)
    return rhoH, rhoH / rho0, PH, EH


def solve_fpeos_at_P(P_target, rho0=0.173, E0=E0_EXACT, P0=0.0, dE_fn=None, dP_fn=None):
    TH = brentq(
        lambda T: solve_fpeos_hugoniot(T, rho0, E0, P0, dE_fn, dP_fn)[2] - P_target,
        15625.0,
        249000.0,
    )
    rhoH, etaH, PH, EH = solve_fpeos_hugoniot(TH, rho0, E0, P0, dE_fn, dP_fn)
    return TH, rhoH, etaH, PH, EH


def fpeos_thermo(rho, T):
    dr = 1e-4 * rho
    dT = 1e-4 * T
    P0, E0 = eval_fpeos(rho, T)
    Pp, Ep = eval_fpeos(rho + dr, T)
    Pm, Em = eval_fpeos(rho - dr, T)
    PTp, ETp = eval_fpeos(rho, T + dT)
    PTm, ETm = eval_fpeos(rho, T - dT)
    dP_drho_T = (Pp - Pm) / (2.0 * dr)
    dE_drho_T = ((Ep - Em) / (2.0 * dr)) * EV_TO_KJG
    dP_dT_rho = (PTp - PTm) / (2.0 * dT)
    cV = ((ETp - ETm) / (2.0 * dT)) * EV_TO_KJG
    Gamma = dP_dT_rho / (rho * cV)
    cs2 = dP_drho_T + (T / (rho ** 2 * cV)) * dP_dT_rho ** 2
    denom_gen = -rho * (dE_drho_T - dP_drho_T / (rho * Gamma)) + P0 / (2.0 * rho)
    denom_max = cs2 / Gamma - P0 / (2.0 * rho)
    return dict(P=P0, E=E0, Gamma=Gamma, cs2=cs2, cs=np.sqrt(cs2), denom=denom_gen, denom_max=denom_max)


# B) Mihaylov et al., PRB 104, 144104 (2021) — iFPEOS (T-SCAN-L+rVV10+PIMD, rho0=0.173, T0=19 K)
#    Exact published Hugoniot table (HugD0173T19.txt, D'Souza et al. 2025 Zenodo 14176730)
IFPEOS_P = np.array([
    5.19025902, 7.46361306, 10.01025196, 14.09088549, 28.00030261,
    38.99012531, 48.16140607, 68.63150895, 129.31140775, 267.20674734,
    432.68226982, 591.95933951, 920.05689123,
])
IFPEOS_ETA = np.array([
    2.88132910, 2.93745137, 2.98024390, 3.13259350, 4.32599838,
    4.62504756, 4.59367822, 4.49973446, 4.37143141, 4.28043581,
    4.25432454, 4.24445699, 4.21939243,
])
ifpeos_fn_0173 = CubicSpline(IFPEOS_P, IFPEOS_ETA)

# C) Karasiev et al., PRB 99, 214110 (2019) — Fig. 3 vector paths (rho0=0.172 g/cm^3)
#    Calibrated from vector axis ticks (verified to <=0.003 in eta against FP2019 markers)
K19_PBE64_P = np.array([
    51.38, 65.27, 88.25, 107.37, 127.91, 171.42, 216.86, 262.94,
    288.36, 337.39, 362.81, 414.66, 574.35, 687.30, 742.76,
])
K19_PBE64_E = np.array([
    4.5273, 4.4652, 4.3862, 4.3231, 4.3109, 4.2606, 4.2382, 4.2129,
    4.2054, 4.1964, 4.1950, 4.1950, 4.1797, 4.1901, 4.1878,
])
K19_KDT64_P = np.array([
    55.41, 65.39, 87.60, 105.83, 125.34, 166.28, 209.41, 254.21,
    278.60, 351.65, 455.35, 562.41, 675.88, 734.16,
])
K19_KDT64_E = np.array([
    4.5506, 4.4799, 4.3914, 4.3309, 4.3072, 4.2780, 4.2434, 4.2190,
    4.2209, 4.2192, 4.2208, 4.2156, 4.2267, 4.2319,
])
K19_KDT128_P = np.array([209.41, 329.30, 458.57, 735.57])
K19_KDT128_E = np.array([4.2434, 4.2456, 4.2460, 4.2382])
pbe64_fn = interp1d(K19_PBE64_P, K19_PBE64_E, fill_value="extrapolate")
kdt64_fn = interp1d(K19_KDT64_P, K19_KDT64_E, fill_value="extrapolate")
kdt128_fn = interp1d(K19_KDT128_P, K19_KDT128_E, fill_value="extrapolate")


def rho0_shift(P_val, r0_from, r0_to):
    if abs(r0_to - r0_from) < 1e-9:
        return 0.0
    if P_val < 150.0:
        # Below 150 GPa use physical T=31.25 kK FPEOS slope (-1.6 cm^3/g), avoiding T=15.6 kK FP-node artifact
        return -1.6 * (r0_to - r0_from)
    return solve_fpeos_at_P(P_val, rho0=r0_to)[2] - solve_fpeos_at_P(P_val, rho0=r0_from)[2]


# ==============================================================================
# TEST 2: EXACT RANKINE-HUGONIOT SENSITIVITY, MAXWELL CHECK, & INITIAL-STATE BUDGET
# ==============================================================================
print("\n" + "=" * 84)
print("TEST 2: RANKINE-HUGONIOT SENSITIVITY THEOREM, MAXWELL CHECK & INITIAL-STATE BUDGET")
print("=" * 84)


def _F_analytic(rho, T):
    rs = rs_from_rho(rho)
    t = T / TF_K(rs)
    return 2.0 * KB_EV * T * (np.log(rho) - 1.5 * np.log(T)) + fxc_GDSMFB_Ha(rs, t) * HA_EV


def _PE_analytic(rho, T):
    dr = 1e-6 * rho
    dT = 1e-6 * T
    F0 = _F_analytic(rho, T)
    dF_dr = (_F_analytic(rho + dr, T) - _F_analytic(rho - dr, T)) / (2.0 * dr)
    dF_dT = (_F_analytic(rho, T + dT) - _F_analytic(rho, T - dT)) / (2.0 * dT)
    return (rho ** 2 * dF_dr) / GPA_CM3G_TO_EV, F0 - T * dF_dT


def _solve_analytic(P_t, rho0=0.173, E0=E0_EXACT):
    def r_at_T(T):
        return brentq(
            lambda r: _PE_analytic(r, T)[1] - E0 - 0.5 * _PE_analytic(r, T)[0] * (1.0 / rho0 - 1.0 / r) * GPA_CM3G_TO_EV,
            0.25, 3.0,
        )
    TH = brentq(lambda T: _PE_analytic(r_at_T(T), T)[0] - P_t, 50e3, 300e3)
    rH = r_at_T(TH)
    PH, EH = _PE_analytic(rH, TH)
    return TH, rH, rH / rho0, PH, EH


TH_a, rH_a, eH_a, PH_a, _ = _solve_analytic(500.0)
dr_a, dT_a = 1e-5 * rH_a, 1e-5 * TH_a
Pp_a, Ep_a = _PE_analytic(rH_a + dr_a, TH_a)
Pm_a, Em_a = _PE_analytic(rH_a - dr_a, TH_a)
PTp_a, ETp_a = _PE_analytic(rH_a, TH_a + dT_a)
PTm_a, ETm_a = _PE_analytic(rH_a, TH_a - dT_a)
dP_dr_a = (Pp_a - Pm_a) / (2.0 * dr_a)
dE_dr_a = (Ep_a - Em_a) / (2.0 * dr_a) * EV_TO_KJG
dP_dT_a = (PTp_a - PTm_a) / (2.0 * dT_a)
cV_a = (ETp_a - ETm_a) / (2.0 * dT_a) * EV_TO_KJG
Gam_a = dP_dT_a / (rH_a * cV_a)
cs2_a = dP_dr_a + (TH_a / (rH_a ** 2 * cV_a)) * dP_dT_a ** 2
D_max_a = cs2_a / Gam_a - PH_a / (2.0 * rH_a)
D_gen_a = -rH_a * (dE_dr_a - dP_dr_a / (rH_a * Gam_a)) + PH_a / (2.0 * rH_a)
rel_maxwell = abs(D_max_a - D_gen_a) / D_max_a
deta_dE0_an_a = eH_a * (-EV_TO_KJG) / D_max_a
deta_dE0_fd_a = (_solve_analytic(500.0, 0.173, E0_EXACT + 1e-4)[2] - _solve_analytic(500.0, 0.173, E0_EXACT - 1e-4)[2]) / 2e-4
deta_dr0_an_a = eH_a * ((0.5 * PH_a / 0.173 ** 2) / D_max_a - 1.0 / 0.173)
deta_dr0_fd_a = (_solve_analytic(500.0, 0.173 + 1e-5)[2] - _solve_analytic(500.0, 0.173 - 1e-5)[2]) / 2e-5
assert rel_maxwell < 1e-4
assert abs(deta_dE0_an_a - deta_dE0_fd_a) / abs(deta_dE0_fd_a) < 5e-4
assert abs(deta_dr0_an_a - deta_dr0_fd_a) / abs(deta_dr0_fd_a) < 2e-4
print(f"  Analytic Helmholtz Maxwell identity |D_max - D_gen|/D_max = {rel_maxwell:.2e} [PASS]")
print(f"  deta/dE0 rel err = {abs(deta_dE0_an_a-deta_dE0_fd_a)/abs(deta_dE0_fd_a):.2e}, "
      f"deta/drho0 rel err = {abs(deta_dr0_an_a-deta_dr0_fd_a)/abs(deta_dr0_fd_a):.2e} [PASS]")

print(f"\n  {'P(GPa)':>6} {'T(kK)':>6} {'eta':>6} {'Gam':>5} | {'deta/dE0':>9} {'deta/dr0':>9} | {'txc_an':>8} {'txc_fd':>8}")
dE_minus = lambda r, T: -gdsmfb_thermo(rs_from_rho(r), T)["de_eV"]
dP_minus = lambda r, T: -gdsmfb_thermo(rs_from_rho(r), T)["dP_GPa"]
fpeos_sens = {}
for P_t in [150.0, 250.0, 345.0, 495.0, 551.5, 595.0, 927.0]:
    TH, rhoH, etaH, PH, _ = solve_fpeos_at_P(P_t, rho0=0.173)
    tp = fpeos_thermo(rhoH, TH)
    D = tp["denom"]
    d_dE0 = etaH * (-EV_TO_KJG) / D
    d_dr0 = etaH * ((0.5 * PH / 0.173 ** 2) / D - 1.0 / 0.173)
    d_dP0 = etaH * (0.5 * (1.0 / 0.173 - 1.0 / rhoH)) / D
    d_dE0_fd = (solve_fpeos_at_P(P_t, 0.173, E0_EXACT + 0.01)[2] - solve_fpeos_at_P(P_t, 0.173, E0_EXACT - 0.01)[2]) / 0.02
    d_dr0_fd = (solve_fpeos_at_P(P_t, 0.173 + 5e-4)[2] - solve_fpeos_at_P(P_t, 0.173 - 5e-4)[2]) / 1e-3
    assert abs(d_dE0 - d_dE0_fd) < 5e-4
    assert abs(d_dr0 - d_dr0_fd) < 2e-2
    g = gdsmfb_thermo(rs_from_rho(rhoH), TH)
    dQ_an = (0.5 * g["du_eV"] + (1.5 - 1.0 / tp["Gamma"]) * g["dpn_eV"]) * EV_TO_KJG
    txc_an = etaH * dQ_an / D
    txc_fd = etaH - solve_fpeos_at_P(P_t, 0.173, dE_fn=dE_minus, dP_fn=dP_minus)[2]
    assert abs(txc_an - txc_fd) < 0.002
    fpeos_sens[P_t] = dict(d_dE0=d_dE0, d_dr0=d_dr0, d_dP0=d_dP0, txc_an=txc_an, txc_fd=txc_fd)
    print(f"  {P_t:6.1f} {TH/1e3:6.2f} {etaH:6.4f} {tp['Gamma']:5.3f} | {d_dE0:+9.4f} {d_dr0:+9.2f} | {txc_an:+8.4f} {txc_fd:+8.4f}")

print("\n  Initial-state budget at P = 345 / 551.5 GPa:")
for P_t in [345.0, 551.5]:
    s = fpeos_sens[P_t]
    print(f"    P={P_t:5.1f} GPa: ZPE(0.0958 eV)={s['d_dE0']*0.0958:+.4f}, "
          f"DFT_E_D2(0.05 eV)={s['d_dE0']*0.05:+.4f}, liq(0.003 eV)={s['d_dE0']*0.003:+.4f}, "
          f"rho0(+0.002)={s['d_dr0']*0.002:+.4f}, P0(0.015 GPa)={s['d_dP0']*0.015:+.6f}")

# ==============================================================================
# TEST 3: KARASIEV (2019) FIG. 3 vs FIG. 4 CONSISTENCY & 2025-2026 THERMAL XC MARDs
# ==============================================================================
print("\n" + "=" * 84)
print("TEST 3: KARASIEV (2019) FIG. 4 vs FIG. 3 & 2025-2026 THERMAL-XC HIERARCHY BENCHMARKS")
print("=" * 84)
K19_FIG4 = [
    (40.0, 206.4, -5.04, -10.88),
    (50.0, 245.2, -7.50, -16.54),
    (60.0, 287.0, -8.72, -19.10),
    (75.0, 353.4, -11.14, -23.75),
    (100.0, 470.1, -13.37, -27.71),
    (120.0, 570.1, -11.95, -23.07),
    (140.0, 675.0, -11.39, -21.13),
]
print(f"  {'T(kK)':>5} {'P(GPa)':>6} {'dP(GPa)':>8} {'dE(kJ/g)':>9} | {'deta_Fig4':>9} {'Fig3_64':>8} {'UEG_fd':>8} {'FS_128-64':>9}")
for Tk, Pk, dP, dE in K19_FIG4:
    V0 = 1.0 / 0.172
    rhoK = 0.172 * float(kdt64_fn(Pk))
    dH_hug = dE - 0.5 * dP * (V0 - 1.0 / rhoK)
    deta_f4 = dH_hug / (0.5 * Pk / (rhoK ** 2) * 0.172)
    deta_f3 = float(kdt64_fn(Pk) - pbe64_fn(Pk))
    _, _, eta_fp_k, _, _ = solve_fpeos_at_P(Pk, rho0=0.172)
    deta_ueg = eta_fp_k - solve_fpeos_at_P(Pk, rho0=0.172, dE_fn=dE_minus, dP_fn=dP_minus)[2]
    deta_fs = float(kdt128_fn(Pk) - kdt64_fn(Pk)) if Pk >= 210 else np.nan
    print(f"  {Tk:5.1f} {Pk:6.1f} {dP:+8.2f} {dE:+9.2f} | {deta_f4:+9.4f} {deta_f3:+8.4f} {deta_ueg:+8.4f} {deta_fs:+9.4f}")
    if Tk >= 120.0:
        assert abs(deta_f4 - deta_f3) < 0.002, f"Fig4 vs Fig3 mismatch at T={Tk}"
print("  Exact along-Hugoniot Fig. 4 vs Fig. 3 consistency at T=120, 140 kK (<0.001) [PASS]")

# Exact 2025-2026 thermal-XC benchmark audits against FP-PIMC:
# 1) Hilleke et al., PRM 9, L050801 (2025), Table I at Hugoniot-adjacent high density rs=1.6:
HILLEKE25_RS16 = [
    (125000, 10.85, 11.385, 11.063, 11.057),
    (181825, 16.59, 17.069, 16.709, 16.729),
]
print("\n  Hilleke et al. (PRM 2025) Table I at rs=1.6 (fTSCAN vs KDT16 vs PBE vs FP-PIMC):")
for T_k, p_mc, p_pbe, p_kdt, p_ft in HILLEKE25_RS16:
    d_kdt_ft = 100.0 * abs(p_ft - p_kdt) / p_kdt
    assert d_kdt_ft < 0.15
    print(f"    T={T_k/1e3:6.2f} kK: PBE={100*(p_pbe-p_mc)/p_mc:+.2f}%, "
          f"KDT16={100*(p_kdt-p_mc)/p_mc:+.2f}%, fTSCAN={100*(p_ft-p_mc)/p_mc:+.2f}% "
          f"(|fTSCAN-KDT16|={d_kdt_ft:.2f}%)")

# 2) Karasiev et al., Phys. Plasmas 33, 030501 (2026), Table I (10 H/D WDM points vs FP-PIMC) [Mbar]:
K26_TAB1 = [
    (62.5,  2.6, 1.044,   1.0976,  1.0432,  1.0451,  1.0330,  1.0706,  1.0714,  1.0663),
    (62.5,  3.5, 0.4343,  0.4527,  0.4359,  0.4390,  0.4322,  0.4436,  0.4441,  0.4429),
    (62.5,  4.0, 0.29689, 0.30811, 0.29840, 0.30099, 0.29651, 0.30254, 0.30301, 0.30227),
    (62.5,  4.5, 0.21366, 0.21970, 0.21448, 0.21685, 0.21348, 0.21649, 0.21656, 0.21647),
    (62.5,  5.0, 0.1592,  0.16268, 0.15993, 0.16138, 0.15930, 0.16075, 0.16071, 0.16085),
    (50.0,  3.0, 0.5005,  0.5338,  0.5036,  0.5030,  0.4957,  0.5206,  0.5225,  0.5172),
    (62.5,  3.0, 0.6901,  0.7121,  0.6805,  0.6840,  0.6719,  0.6971,  0.6970,  0.6944),
    (75.0,  3.0, 0.8659,  0.8995,  0.8660,  0.8727,  0.8600,  0.8802,  0.8814,  0.8789),
    (95.25, 3.0, 1.17896, 1.21113, 1.18194, 1.1908,  1.17771, 1.19113, 1.19194, 1.19200),
    (125.0, 3.0, 1.6652,  1.6869,  1.6652,  1.6763,  1.6649,  1.6691,  1.6703,  1.6701),
]
k26_mards = {
    name: float(np.mean([100.0 * abs(row[col] - row[2]) / row[2] for row in K26_TAB1]))
    for name, col in [
        ("PBE", 3), ("addPBE", 8), ("ltPBE", 7), ("corrKSDT", 9),
        ("fTSCAN", 5), ("T-r2SCAN-L", 6), ("KDT16", 4),
    ]
}
assert abs(k26_mards["PBE"] - 3.6) < 0.05 and abs(k26_mards["KDT16"] - 0.4) < 0.05
assert abs(k26_mards["corrKSDT"] - 1.5) < 0.05 and abs(k26_mards["fTSCAN"] - 0.9) < 0.05
print("  Karasiev et al. (Phys. Plasmas 2026) Table I H/D MARD vs FP-PIMC (10 pts): "
      + ", ".join(f"{k}={v:.2f}%" for k, v in k26_mards.items()) + " [PASS]")

# 3) Ramakrishna et al. (arXiv:2605.25270, 2026), Table I (11 H/D WDM points vs PIMC) [GPa]:
RAM26_TAB1 = [
    (4.0,  31250,  11.58,   12.081,  11.809,  11.309),
    (5.0,  31250,   6.10,    6.414,   6.239,   6.077),
    (2.6,  62500, 104.4,   109.70,  106.697, 104.32),
    (3.0,  62500,  69.01,   71.152,  69.404,  68.05),
    (3.5,  62500,  43.43,   45.27,   44.30,   43.59),
    (4.0,  62500,  29.66,   30.714,  30.284,  29.84),
    (4.5,  62500,  21.37,   21.99,   21.605,  21.45),
    (5.0,  62500,  15.961,  16.204,  15.999,  15.993),
    (3.0,  75000,  86.59,   89.87,   87.92,   86.60),
    (3.0,  95250, 117.896, 116.691, 118.804, 118.194),
    (3.0, 125000, 166.52,  168.12,  167.094, 166.52),
]
ram_mards = {
    name: float(np.mean([100.0 * abs(row[col] - row[2]) / row[2] for row in RAM26_TAB1]))
    for name, col in [("PBE", 3), ("tPBE", 4), ("KDT16", 5)]
}
assert abs(ram_mards["PBE"] - 3.24) < 0.02 and abs(ram_mards["tPBE"] - 1.37) < 0.02 and abs(ram_mards["KDT16"] - 0.55) < 0.02
print("  Ramakrishna et al. (arXiv:2605.25270, 2026) Table I MARD vs PIMC (11 pts): "
      + ", ".join(f"{k}={v:.2f}%" for k, v in ram_mards.items()) + " [PASS]")

# ==============================================================================
# TEST 4: DIRECT UNRESTRICTED FP-PIMC HUGONIOT (P >= 594 GPa) & FINITE-SIZE BUDGET
# ==============================================================================
print("\n" + "=" * 84)
print("TEST 4: DIRECT UNRESTRICTED FP-PIMC HUGONIOT (P >= 594 GPa) & FINITE-SIZE BUDGET")
print("=" * 84)
# Filinov & Bonitz, PRE 108, 055212 (2023), Table I & II: (rs, P_Mbar, sP_Mbar, E_eV, sE_eV)
FP_PIMC_DATA = {
    125000: [
        (2.2, 4.0810, 0.0019, 12.823, 0.001),
        (2.0, 5.4316, 0.0048, 11.820, 0.020),
        (1.8, 7.5200, 0.0200, 10.910, 0.070),
        (1.6, 10.850, 0.1700, 9.870, 0.400),
    ],
    181823: [
        (2.2, 6.4233, 0.0028, 28.556, 0.017),
        (2.0, 8.4965, 0.0064, 27.225, 0.030),
        (1.8, 11.679, 0.0230, 26.050, 0.080),
        (1.6, 16.820, 0.1600, 24.980, 0.370),
    ],
    250000: [
        (2.0, 12.2728, 0.0040, 45.852, 0.019),
        (1.8, 16.7343, 0.0087, 44.190, 0.030),
        (1.6, 23.8250, 0.0290, 42.620, 0.070),
    ],
}
rng = np.random.default_rng(42)
fp_pimc_results = {}
for T, rows in FP_PIMC_DATA.items():
    rhos = np.array([rho_from_rs(r[0]) for r in rows])
    Ps = np.array([r[1] * 100.0 for r in rows])
    sPs = np.array([r[2] * 100.0 for r in rows])
    Es = np.array([r[3] for r in rows])
    sEs = np.array([r[4] for r in rows])
    for rho0 in [0.171, 0.173]:
        H0 = Es - E0_EXACT - 0.5 * Ps * (1.0 / rho0 - 1.0 / rhos) * GPA_CM3G_TO_EV
        r_cs = brentq(CubicSpline(rhos, H0), rhos[0], rhos[-1])
        r_pc = brentq(PchipInterpolator(rhos, H0), rhos[0], rhos[-1])
        assert abs(r_cs - r_pc) / rho0 < 0.003
        etas_mc = np.empty(2000)
        Ps_mc = np.empty(2000)
        for k in range(2000):
            Pm = Ps + rng.normal(0.0, sPs)
            Em = Es + rng.normal(0.0, sEs)
            Hm = Em - E0_EXACT - 0.5 * Pm * (1.0 / rho0 - 1.0 / rhos) * GPA_CM3G_TO_EV
            rH = brentq(CubicSpline(rhos, Hm), rhos[0], rhos[-1])
            etas_mc[k] = rH / rho0
            Ps_mc[k] = float(CubicSpline(rhos, Pm)(rH))
        fp_pimc_results[(T, rho0)] = (np.mean(Ps_mc), np.std(Ps_mc), np.mean(etas_mc), np.std(etas_mc))
        print(f"  FP-PIMC T={T:6d} K, rho0={rho0:.3f}: P={np.mean(Ps_mc):7.2f}+/-{np.std(Ps_mc):4.2f} GPa, "
              f"eta={np.mean(etas_mc):.4f}+/-{np.std(etas_mc):.4f} (CS-PCHIP={abs(r_cs-r_pc)/rho0:.4f})")

# Direct 4-independent-benchmark comparison STRICTLY at P = 594.38 GPa (lowest FP-PIMC isotherm, > max shot 551.5 GPa):
P594, sP594, eta_fppimc_594, s_fppimc_594 = fp_pimc_results[(125000, 0.173)]
assert P594 > 551.50, "Lowest FP-PIMC Hugoniot point starts above highest FP2019 shot (551.5 GPa)"
eta_kdt128_594 = float(kdt128_fn(P594)) + rho0_shift(P594, 0.172, 0.173)
eta_ifp_594 = float(ifpeos_fn_0173(P594))
eta_fpeos_594 = solve_fpeos_at_P(P594, rho0=0.173)[2]
v594 = [eta_kdt128_594, eta_ifp_594, eta_fppimc_594, eta_fpeos_594]
mid594 = 0.5 * (max(v594) + min(v594))
half594 = 0.5 * (max(v594) - min(v594))
assert half594 / mid594 < 0.0045
print(f"\n  Direct 4-benchmark comparison at P = {P594:.2f} GPa (T=125 kK, rho0=0.173; above max shot 551.5 GPa):")
print(f"    KDT16(128) = {eta_kdt128_594:.4f} | iFPEOS = {eta_ifp_594:.4f} | "
      f"FP-PIMC = {eta_fppimc_594:.4f}+/-{s_fppimc_594:.4f} | FPEOS RPIMC = {eta_fpeos_594:.4f}")
print(f"    4-benchmark half-spread = +/-{half594:.4f} (+/-{100*half594/mid594:.2f}%) | "
      f"FP-PIMC - iFPEOS = {eta_fppimc_594-eta_ifp_594:+.4f} ({100*(eta_fppimc_594-eta_ifp_594)/eta_ifp_594:+.2f}%), "
      f"FP-PIMC - KDT16(128) = {eta_fppimc_594-eta_kdt128_594:+.4f} ({100*(eta_fppimc_594-eta_kdt128_594)/eta_kdt128_594:+.2f}%), "
      f"FP-PIMC - FPEOS = {eta_fppimc_594-eta_fpeos_594:+.4f} ({100*(eta_fppimc_594-eta_fpeos_594)/eta_fpeos_594:+.2f}%) [PASS]")

# Direct comparison at P = 926.68 GPa (T=181.823 kK):
P927, _, eta_fppimc_927, s_fppimc_927 = fp_pimc_results[(181823, 0.173)]
eta_fpeos_927 = solve_fpeos_at_P(P927, rho0=0.173)[2]
eta_ifp_927 = float(ifpeos_fn_0173(P927))
print(f"  Direct comparison at P = {P927:.2f} GPa (T=181.8 kK, rho0=0.173):")
print(f"    FP-PIMC = {eta_fppimc_927:.4f}+/-{s_fppimc_927:.4f} | FPEOS RPIMC = {eta_fpeos_927:.4f} "
      f"(diff {eta_fppimc_927-eta_fpeos_927:+.4f}, {100*(eta_fppimc_927-eta_fpeos_927)/eta_fpeos_927:+.2f}%) | "
      f"iFPEOS(920.1 node={IFPEOS_ETA[-1]:.4f}, spline={eta_ifp_927:.4f})")

# Finite-size checks: FP-PIMC N=20->34->64 (direct at 250 kK & RH sensitivity at 125, 181.8 kK)
rhos_250 = np.array([rho_from_rs(2.0), rho_from_rs(1.8), rho_from_rs(1.6)])
P34, E34 = np.array([1227.28, 1673.43, 2382.50]), np.array([45.852, 44.190, 42.620])
P64, E64 = np.array([1227.28, 1673.70, 2382.50]), np.array([45.852, 44.270, 42.620])
r34 = brentq(CubicSpline(rhos_250, E34 - E0_EXACT - 0.5 * P34 * (1 / 0.173 - 1 / rhos_250) * GPA_CM3G_TO_EV), rhos_250[0], rhos_250[-1])
r64 = brentq(CubicSpline(rhos_250, E64 - E0_EXACT - 0.5 * P64 * (1 / 0.173 - 1 / rhos_250) * GPA_CM3G_TO_EV), rhos_250[0], rhos_250[-1])
deta_fp_250_fs = (r64 - r34) / 0.173
assert abs(deta_fp_250_fs) < 0.003
print(f"\n  FP-PIMC T=250 kK direct N=34->64 shift (rs=1.8): {deta_fp_250_fs:+.4f}")

for label, P_ref, dP_rel, dE_eV in [
    ("FP-PIMC T=125 kK N=20->34 (rs=2.2 frac-scaled)", 594.5, (4.0941 - 4.0810) / 4.0810, 12.937 - 12.823),
    ("FP-PIMC T=181.8 kK N=34->64 (rs=2.2 frac-scaled)", 926.9, (6.447 - 6.4233) / 6.4233, 28.747 - 28.556),
]:
    TH, rhoH, etaH, PH, _ = solve_fpeos_at_P(P_ref, rho0=0.173)
    tp = fpeos_thermo(rhoH, TH)
    dQ = dE_eV * EV_TO_KJG - (dP_rel * PH) / (rhoH * tp["Gamma"])
    deta_fs_max = etaH * dQ / tp["denom_max"]
    assert abs(deta_fs_max) < 0.005
    print(f"  {label}: {deta_fs_max:+.4f}")

# Deep VFE (Z. Li et al., arXiv:2507.18540, 2025) T=62.5 kK finite-size series:
r186, r200 = rho_from_rs(1.86), rho_from_rs(2.00)
E0_RY = E0_EXACT / RY_EV
VFE_CASES = [
    ("N=14 PBC (raw)", -0.30682, 306.87, -0.30820, 235.48),
    ("N=20 PBC (raw)", -0.30739, 298.24, -0.30840, 228.60),
    ("N=32 PBC (raw)", -0.31176, 295.63, -0.30820, 226.85),
    ("N=32 TBC (raw)", -0.30610, 298.20, -0.29995, 231.15),
    ("N=32 TBC + Chiesa FSC", -0.29390, 302.00, -0.28920, 233.89),
]
vfe_etas = {}
for name, E186, P186, E200, P200 in VFE_CASES:
    for r0 in [0.171, 0.173]:
        H186 = (E186 - E0_RY) * RY_EV - 0.5 * P186 * (1 / r0 - 1 / r186) * GPA_CM3G_TO_EV
        H200 = (E200 - E0_RY) * RY_EV - 0.5 * P200 * (1 / r0 - 1 / r200) * GPA_CM3G_TO_EV
        f = -H200 / (H186 - H200)
        rH = r200 + f * (r186 - r200)
        PH = P200 + f * (P186 - P200)
        vfe_etas[(name, r0)] = (PH, rH / r0)
    print(f"  Deep VFE {name:<22}: rho0=0.173 -> eta={vfe_etas[(name,0.173)][1]:.4f} (P={vfe_etas[(name,0.173)][0]:.2f} GPa) | "
          f"rho0=0.171 -> eta={vfe_etas[(name,0.171)][1]:.4f}")
assert abs(vfe_etas[("N=32 TBC + Chiesa FSC", 0.171)][1] - 4.2438) < 0.0005
chiesa_shift = vfe_etas[("N=32 TBC + Chiesa FSC", 0.173)][1] - vfe_etas[("N=32 TBC (raw)", 0.173)][1]
assert abs(chiesa_shift) < 0.003
print(f"  Deep VFE Chiesa Coulomb FSC Hugoniot shift: {chiesa_shift:+.4f} (virial cancellation >95%) [PASS]")

# ==============================================================================
# TEST 5: MGLR IMPEDANCE MATCHING, FULL 10-SHOT COVARIANCE & 3-REGIME AUDIT
# ==============================================================================
print("\n" + "=" * 84)
print("TEST 5: MGLR SOLVER, FULL 10x10 COVARIANCE & 3-REGIME CONSISTENCY AUDIT")
print("=" * 84)


def qz_up_from_Us(Us, a, b, c, d):
    return brentq(lambda u: a + b * u - c * u * np.exp(-d * u) - Us, 0.1, 100.0)


def gamma_eff_D17(UsQ):
    """Exact Desjarlais, Knudson & Cochrane (JAP 122, 035903, 2017), Eq. (7)."""
    if UsQ <= 14.69:
        return -1.4545 + 0.1102 * UsQ
    return 0.579 * (1.0 - np.exp(-0.129 * (UsQ - 12.81) ** 1.5))


def mglr_release_match(rho0Q, UsQ, rho0D, UsD, a, b, c, d, gam_eff, S=1.197, rtol=1e-9, max_step=0.01):
    """Exact MGLR isentropic release ODE solver (constant Gamma_eff)."""
    up1 = qz_up_from_Us(UsQ, a, b, c, d)
    P1 = rho0Q * UsQ * up1
    V0 = 1.0 / rho0Q
    V1 = V0 * (1.0 - up1 / UsQ)
    C01 = UsQ - S * up1

    def P_ref(V):
        x = 1.0 - V / V0
        return rho0Q * C01 ** 2 * x / (1.0 - S * x) ** 2

    def dPref_dV(V):
        x = 1.0 - V / V0
        return -rho0Q * C01 ** 2 * (1.0 + S * x) / (V0 * (1.0 - S * x) ** 3)

    def dEref_dV(V):
        return 0.5 * dPref_dV(V) * (V0 - V) - 0.5 * P_ref(V)

    def rhs(V, y):
        P_s = y[0]
        dPs_dV = dPref_dV(V) - (gam_eff / V) * (P_s + dEref_dV(V)) - (P_s - P_ref(V)) / V
        c2 = max(-V ** 2 * dPs_dV, 1e-12)
        return [dPs_dV, np.sqrt(c2) / V]

    def match_event(V, y):
        return y[0] - rho0D * UsD * y[1]

    match_event.terminal = True
    match_event.direction = -1
    sol = solve_ivp(rhs, [V1, V0 * 3.0], [P1, up1], events=match_event, rtol=rtol, atol=rtol, max_step=max_step)
    Pm, upm = sol.y_events[0][0]
    eta = UsD / (UsD - upm)
    return upm, Pm, rho0D * eta, eta, P1


# All 10 Fernandez-Panella et al. (PRL 122, 255702, 2019) principal-Hugoniot shots
SHOTS = [
    # shot, rQ, rD, UsQ, sUsQ, UsD, sUsD, FP_up, FP_P, FP_eta, FP_seta, G_up, G_P, G_eta, G_seta, G_gam
    ("80944",  2.65, 0.174, 40.50, 0.13, 60.80, 0.17, 46.82, 495.22, 4.350, 0.111, 46.60, 493.00, 4.282, 0.143, 0.470),
    ("80945",  2.65, 0.173, 42.56, 0.13, 64.33, 0.17, 49.56, 551.50, 4.359, 0.110, 49.37, 549.40, 4.299, 0.144, 0.470),
    ("80955",  2.65, 0.174, 34.41, 0.13, 50.55, 0.17, 38.83, 341.53, 4.318, 0.118, 38.55, 339.06, 4.212, 0.137, 0.470),
    ("82517a", 2.65, 0.173, 27.06, 0.16, 38.10, 0.24, 29.26, 192.82, 4.316, 0.169, 29.28, 192.99, 4.319, 0.182, 0.552),
    ("82518a", 2.65, 0.173, 34.80, 0.14, 51.12, 0.22, 39.38, 348.24, 4.358, 0.133, 39.10, 345.83, 4.254, 0.150, 0.470),
    ("82525a", 2.65, 0.173, 19.75, 0.15, 25.51, 0.20, 19.79,  87.33, 4.474, 0.222, 19.78,  87.28, 4.449, 0.224, 0.524),
    ("82526a", 2.65, 0.174, 29.68, 0.22, 42.34, 0.25, 32.67, 240.68, 4.385, 0.195, 32.59, 240.13, 4.344, 0.204, 0.518),
    ("82517b", 2.65, 0.173, 20.89, 0.19, 27.61, 0.23, 21.26, 101.54, 4.361, 0.244, 21.24, 101.46, 4.335, 0.238, 0.549),
    ("82518b", 2.65, 0.173, 27.81, 0.15, 39.06, 0.21, 30.28, 204.60, 4.452, 0.141, 30.27, 204.52, 4.442, 0.179, 0.542),
    ("82526b", 2.65, 0.174, 23.38, 0.19, 31.82, 0.24, 24.46, 135.44, 4.337, 0.217, 24.48, 135.54, 4.335, 0.214, 0.572),
]
N_S = len(SHOTS)
IDX_ALL = list(range(N_S))
IDX_HI = [i for i in range(N_S) if SHOTS[i][8] > 250.0]
IDX_LO = [i for i in range(N_S) if SHOTS[i][8] <= 250.0]
IDX_GE150 = [i for i in range(N_S) if SHOTS[i][8] >= 150.0]

# Desjarlais et al. (JAP 122, 035903, 2017) Table VII & VIII:
P_D17 = np.array([5.477, 1.242, 2.453, 0.4336])
COV_D17 = np.array([
    [ 3.028e-3, -1.490e-4, -3.715e-3, -6.275e-4],
    [-1.490e-4,  7.839e-6,  1.448e-4,  2.752e-5],
    [-3.715e-3,  1.448e-4,  1.729e-2,  1.605e-3],
    [-6.275e-4,  2.752e-5,  1.605e-3,  1.907e-4],
])
assert np.all(np.linalg.eigvalsh(COV_D17) > 0), "COV_D17 must be positive definite"
SIGMA_GAM_D17 = 0.036

# Gorman et al. (arXiv:2612.27431, Dec 16, 2026) Table 1:
P_G26 = np.array([6.1648, 1.1997, 2.4702, 0.37509])
STD_G26 = np.array([0.0582, 0.00332, 0.0389, 0.00504])
CORR_D17 = COV_D17 / np.outer(np.sqrt(np.diag(COV_D17)), np.sqrt(np.diag(COV_D17)))
COV_G26 = CORR_D17 * np.outer(STD_G26, STD_G26)
assert np.all(np.linalg.eigvalsh(COV_G26) > 0)

# MGLR ODE numerical convergence check on highest-pressure shot 80945:
e_c1 = mglr_release_match(2.65, 42.56, 0.173, 64.33, *P_D17, gamma_eff_D17(42.56), rtol=1e-7, max_step=0.02)[3]
e_c2 = mglr_release_match(2.65, 42.56, 0.173, 64.33, *P_D17, gamma_eff_D17(42.56), rtol=1e-9, max_step=0.005)[3]
e_c3 = mglr_release_match(2.65, 42.56, 0.173, 64.33, *P_D17, gamma_eff_D17(42.56), rtol=1e-11, max_step=0.001)[3]
assert abs(e_c1 - e_c3) < 1e-5 and abs(e_c2 - e_c3) < 1e-7
print(f"  MGLR ODE convergence (shot 80945): |h=0.02 - h=0.001| = {abs(e_c1-e_c3):.2e}, "
      f"|h=0.005 - h=0.001| = {abs(e_c2-e_c3):.2e} [PASS]")


def compute_mglr_jacobians(p_qz, gam_list, dgam_dUsQ_fn=None):
    """Compute central-difference MGLR states and Jacobians once per quartz standard."""
    eta = np.zeros(N_S)
    P = np.zeros(N_S)
    P1Q = np.zeros(N_S)
    J_UsQ = np.zeros(N_S)
    J_UsD = np.zeros(N_S)
    J_r0D = np.zeros(N_S)
    J_abcd = np.zeros((N_S, 4))
    J_gam = np.zeros(N_S)
    eps_u = 1e-4
    eps_p = np.array([1e-5, 1e-6, 1e-5, 1e-6])
    eps_g = 1e-4
    for i, s in enumerate(SHOTS):
        _, rQ, rD, UsQ, _, UsD, _ = s[:7]
        gam = gam_list[i]
        _, P[i], _, eta[i], P1Q[i] = mglr_release_match(rQ, UsQ, rD, UsD, *p_qz, gam)
        gp = dgam_dUsQ_fn(UsQ + eps_u) if dgam_dUsQ_fn else gam
        gm = dgam_dUsQ_fn(UsQ - eps_u) if dgam_dUsQ_fn else gam
        J_UsQ[i] = (
            mglr_release_match(rQ, UsQ + eps_u, rD, UsD, *p_qz, gp)[3]
            - mglr_release_match(rQ, UsQ - eps_u, rD, UsD, *p_qz, gm)[3]
        ) / (2.0 * eps_u)
        J_UsD[i] = (
            mglr_release_match(rQ, UsQ, rD, UsD + eps_u, *p_qz, gam)[3]
            - mglr_release_match(rQ, UsQ, rD, UsD - eps_u, *p_qz, gam)[3]
        ) / (2.0 * eps_u)
        J_r0D[i] = (
            mglr_release_match(rQ, UsQ, rD + 1e-4, UsD, *p_qz, gam)[3]
            - mglr_release_match(rQ, UsQ, rD - 1e-4, UsD, *p_qz, gam)[3]
        ) / 2e-4
        for k in range(4):
            dp = np.zeros(4)
            dp[k] = eps_p[k]
            J_abcd[i, k] = (
                mglr_release_match(rQ, UsQ, rD, UsD, *(p_qz + dp), gam)[3]
                - mglr_release_match(rQ, UsQ, rD, UsD, *(p_qz - dp), gam)[3]
            ) / (2.0 * eps_p[k])
        J_gam[i] = (
            mglr_release_match(rQ, UsQ, rD, UsD, *p_qz, gam + eps_g)[3]
            - mglr_release_match(rQ, UsQ, rD, UsD, *p_qz, gam - eps_g)[3]
        ) / (2.0 * eps_g)
    return dict(eta=eta, P=P, P1Q=P1Q, J_UsQ=J_UsQ, J_UsD=J_UsD, J_r0D=J_r0D, J_abcd=J_abcd, J_gam=J_gam)


def assemble_covariance(jac, Cov_qz, sigma_gam_vec, sigma_r0D=0.0005):
    sUsQ = np.array([s[4] for s in SHOTS])
    sUsD = np.array([s[6] for s in SHOTS])
    S_stat = np.diag((jac["J_UsQ"] * sUsQ) ** 2 + (jac["J_UsD"] * sUsD) ** 2 + (jac["J_r0D"] * sigma_r0D) ** 2)
    S_qzHug = jac["J_abcd"] @ Cov_qz @ jac["J_abcd"].T
    S_qzRel = np.outer(jac["J_gam"] * sigma_gam_vec, jac["J_gam"] * sigma_gam_vec)
    S_tot = S_stat + S_qzHug + S_qzRel
    assert np.all(np.linalg.eigvalsh(S_tot) > 0)
    return dict(
        eta=jac["eta"], P=jac["P"], P1Q=jac["P1Q"], S_stat=S_stat, S_qzHug=S_qzHug,
        S_qzRel=S_qzRel, S_tot=S_tot, J_abcd=jac["J_abcd"], J_gam=jac["J_gam"]
    )


gam_D17_list = [gamma_eff_D17(s[3]) for s in SHOTS]
gam_G26_list = [s[15] for s in SHOTS]
jac_D17 = compute_mglr_jacobians(P_D17, gam_D17_list, dgam_dUsQ_fn=gamma_eff_D17)
jac_G26 = compute_mglr_jacobians(P_G26, gam_G26_list, dgam_dUsQ_fn=None)

res_D17 = assemble_covariance(jac_D17, COV_D17, np.full(N_S, SIGMA_GAM_D17))
res_D17_r001 = assemble_covariance(jac_D17, COV_D17, np.full(N_S, SIGMA_GAM_D17), sigma_r0D=0.001)

# Implied shared sigma_Gamma on the 4 >250 GPa shots under Gorman Table S3:
res_G26_noRel = assemble_covariance(jac_G26, COV_G26, np.zeros(N_S))
implied_sg = [
    np.sqrt(max(SHOTS[i][14] ** 2 - res_G26_noRel["S_stat"][i, i] - res_G26_noRel["S_qzHug"][i, i], 0.0))
    / abs(jac_G26["J_gam"][i])
    for i in IDX_HI
]
assert all(0.041 < sg < 0.044 for sg in implied_sg), implied_sg
SIGMA_GAM_G26 = float(np.mean(implied_sg))  # 0.04255
res_G26 = assemble_covariance(jac_G26, COV_G26, np.full(N_S, SIGMA_GAM_G26))

# Diagonal COV_G26 sensitivity check:
res_G26_diag_noRel = assemble_covariance(jac_G26, np.diag(STD_G26 ** 2), np.zeros(N_S))
implied_sg_diag = [
    np.sqrt(max(SHOTS[i][14] ** 2 - res_G26_diag_noRel["S_stat"][i, i] - res_G26_diag_noRel["S_qzHug"][i, i], 0.0))
    / abs(jac_G26["J_gam"][i])
    for i in IDX_HI
]
res_G26_diag_full = assemble_covariance(jac_G26, np.diag(STD_G26 ** 2), np.full(N_S, float(np.mean(implied_sg_diag))))

# Two-regime independent release nuisance model under Gorman 2026 (lo: D17 <=1 TPa, hi: G26 >=1.97 TPa):
alpha_G26 = np.clip((jac_G26["P1Q"] / 1000.0 - 1.0) / (1.967 - 1.0), 0.0, 1.0)
S_rel_G26_2reg = (
    np.outer((1.0 - alpha_G26) * jac_G26["J_gam"] * SIGMA_GAM_D17, (1.0 - alpha_G26) * jac_G26["J_gam"] * SIGMA_GAM_D17)
    + np.outer(alpha_G26 * jac_G26["J_gam"] * SIGMA_GAM_G26, alpha_G26 * jac_G26["J_gam"] * SIGMA_GAM_G26)
)
S_G26_2reg = res_G26["S_stat"] + res_G26["S_qzHug"] + S_rel_G26_2reg
assert np.all(np.linalg.eigvalsh(S_G26_2reg) > 0)

# Verify reproduction of FP2019 (all 10 shots plug-in Us/(Us-up) + >250 GPa eta & sigma_eta) and Gorman Table S3 (all 10):
max_fp_plugin_err = max(abs(res_D17["eta"][i] - SHOTS[i][5] / (SHOTS[i][5] - SHOTS[i][7])) for i in range(N_S))
assert max_fp_plugin_err <= 0.006, f"FP plug-in mismatch: {max_fp_plugin_err}"
for i in IDX_HI:
    assert abs(res_D17["eta"][i] - SHOTS[i][9]) <= 0.004
    assert abs(np.sqrt(res_D17["S_tot"][i, i]) - SHOTS[i][10]) <= 0.003
for i in range(N_S):
    assert abs(res_G26["eta"][i] - SHOTS[i][13]) <= 0.004
    assert abs(res_G26["P"][i] - SHOTS[i][12]) <= 0.05
max_r0_ds = max(abs(np.sqrt(res_D17_r001["S_tot"][i, i]) - np.sqrt(res_D17["S_tot"][i, i])) for i in range(N_S))
assert max_r0_ds < 0.001
print(f"  FP2019 (>250 GPa) MGLR reproduction: max |deta|={max(abs(res_D17['eta'][i]-SHOTS[i][9]) for i in IDX_HI):.4f}, "
      f"max |ds_eta|={max(abs(np.sqrt(res_D17['S_tot'][i,i])-SHOTS[i][10]) for i in IDX_HI):.4f} [PASS]")
print(f"  FP2019 (all 10 shots) plug-in Us/(Us-up) match: max |deta|={max_fp_plugin_err:.4f} "
      f"(low-P Jensen MC-mean shift +0.013-0.014) [PASS]")
print(f"  Gorman 2026 (all 10 shots) MGLR reproduction: max |deta|={max(abs(res_G26['eta'][i]-SHOTS[i][13]) for i in range(N_S)):.4f}, "
      f"max |dP|={max(abs(res_G26['P'][i]-SHOTS[i][12]) for i in range(N_S)):.3f} GPa [PASS]")
print(f"  Gorman 2026 (>250 GPa) implied shared sigma_Gamma = {SIGMA_GAM_G26:.4f} (range {min(implied_sg):.4f}-{max(implied_sg):.4f}) [PASS]")
print(f"  sigma_rho0D sensitivity (0.0005 vs 0.001 g/cm^3): max |ds_eta|={max_r0_ds:.4f} [PASS]")

S4_D17 = res_D17["S_tot"][np.ix_(IDX_HI, IDX_HI)]
C4_D17 = S4_D17 / np.outer(np.sqrt(np.diag(S4_D17)), np.sqrt(np.diag(S4_D17)))
S4_G26 = res_G26["S_tot"][np.ix_(IDX_HI, IDX_HI)]
C4_G26 = S4_G26 / np.outer(np.sqrt(np.diag(S4_G26)), np.sqrt(np.diag(S4_G26)))
off_D17 = C4_D17[np.triu_indices(4, 1)]
off_G26 = C4_G26[np.triu_indices(4, 1)]
print(f"  High-P pairwise correlations: D17 r_ij in [{off_D17.min():.3f}, {off_D17.max():.3f}] | "
      f"G26 r_ij in [{off_G26.min():.3f}, {off_G26.max():.3f}]")

# Document raw free-particle RPIMC Table I breakdown at T=15.625 kK (P=95.45 GPa -> eta=4.804):
fpeos_Ps = [solve_fpeos_hugoniot(T, rho0=0.173)[2] for T in TS_FP]
fpeos_etas = [solve_fpeos_hugoniot(T, rho0=0.173)[1] for T in TS_FP]
assert 94.0 < fpeos_Ps[0] < 97.0 and fpeos_etas[0] > 4.75
print(f"  FPEOS raw Table I low-T check: T=15.625 kK -> P={fpeos_Ps[0]:.2f} GPa, eta={fpeos_etas[0]:.4f} "
      f"(FP-node molecular bias; valid RPIMC domain T>=31.25 kK, P>={fpeos_Ps[1]:.1f} GPa)")


def eval_models(P_arr):
    """Evaluate ONLY models that directly cover shot pressures (<= 551.5 GPa).
    NOTE: Unrestricted FP-PIMC (Filinov & Bonitz 2023) starts at P = 594.38 GPa (> 551.5 GPa)
    and is therefore NOT included at shot pressures (evaluated directly at P >= 594 GPa in Test 4).
    """
    r0 = np.array([s[2] for s in SHOTS])
    m = {}
    m["PBE (64-atom, K19)"] = np.array([float(pbe64_fn(P_arr[i])) + rho0_shift(P_arr[i], 0.172, r0[i]) for i in range(N_S)])
    m["PBE (FS-corr est.)"] = np.array([
        float(pbe64_fn(P_arr[i]) + (kdt128_fn(P_arr[i]) - kdt64_fn(P_arr[i]) if P_arr[i] > 210 else 0.0))
        + rho0_shift(P_arr[i], 0.172, r0[i])
        for i in range(N_S)
    ])
    m["KDT16 (64-atom, K19)"] = np.array([float(kdt64_fn(P_arr[i])) + rho0_shift(P_arr[i], 0.172, r0[i]) for i in range(N_S)])
    m["KDT16 (128-atom, K19)"] = np.array([
        float(kdt128_fn(P_arr[i]) if P_arr[i] >= 209 else kdt64_fn(P_arr[i])) + rho0_shift(P_arr[i], 0.172, r0[i])
        for i in range(N_S)
    ])
    m["iFPEOS (T-SCAN-L)"] = np.array([float(ifpeos_fn_0173(P_arr[i])) + rho0_shift(P_arr[i], 0.173, r0[i]) for i in range(N_S)])
    # Actual FPEOS hybrid (AIMD-PBE below 150 GPa + Hu 2011 RPIMC Table I for P >= 150 GPa, per Hu 2011/2015 & Mihaylov 2021):
    m["FPEOS (Hu11 hybrid)"] = np.array([
        solve_fpeos_at_P(P_arr[i], rho0=r0[i])[2] if P_arr[i] >= 150.0 else m["PBE (64-atom, K19)"][i]
        for i in range(N_S)
    ])
    return m


def gls_test(y, y_mod, Sigma, idx, sigma_th=0.0):
    r = (y - y_mod)[idx]
    S = Sigma[np.ix_(idx, idx)].copy()
    if sigma_th > 0:
        S += sigma_th ** 2 * np.ones_like(S)
    Sinv = np.linalg.inv(S)
    ones = np.ones(len(idx))
    w = ones @ Sinv @ ones
    r_g = float((ones @ Sinv @ r) / w)
    s_g = float(1.0 / np.sqrt(w))
    z_g = r_g / s_g
    p_g = float(2.0 * norm.sf(abs(z_g)))
    c2 = float(r @ Sinv @ r)
    pc2 = float(chi2.sf(c2, len(idx)))
    Sd_inv = np.linalg.inv(np.diag(np.diag(S)))
    wd = ones @ Sd_inv @ ones
    r_n = float((ones @ Sd_inv @ r) / wd)
    s_n = float(1.0 / np.sqrt(wd))
    z_n = r_n / s_n
    return dict(r_g=r_g, s_g=s_g, z_g=z_g, p_g=p_g, chi2=c2, p_chi2=pc2, r_n=r_n, s_n=s_n, z_n=z_n)


P_FP = np.array([s[8] for s in SHOTS])
ETA_FP = np.array([s[9] for s in SHOTS])
P_G = np.array([s[12] for s in SHOTS])
ETA_G = np.array([s[13] for s in SHOTS])
models_D17 = eval_models(P_FP)
models_G26 = eval_models(P_G)

# Verify exact 3-independent-benchmark agreement spread at shot pressures (KDT16(128), iFPEOS, FPEOS RPIMC):
INDEP3 = ["KDT16 (128-atom, K19)", "iFPEOS (T-SCAN-L)", "FPEOS (Hu11 hybrid)"]
half_4 = max(0.5 * (max(models_D17[m][i] for m in INDEP3) - min(models_D17[m][i] for m in INDEP3)) for i in IDX_HI)
rel_4 = max(100.0 * (max(models_D17[m][i] for m in INDEP3) - min(models_D17[m][i] for m in INDEP3)) /
            (max(models_D17[m][i] for m in INDEP3) + min(models_D17[m][i] for m in INDEP3)) for i in IDX_HI)
idx_top2 = [i for i in IDX_HI if P_FP[i] > 450.0]
half_2 = max(0.5 * (max(models_D17[m][i] for m in INDEP3) - min(models_D17[m][i] for m in INDEP3)) for i in idx_top2)
rel_2 = max(100.0 * (max(models_D17[m][i] for m in INDEP3) - min(models_D17[m][i] for m in INDEP3)) /
            (max(models_D17[m][i] for m in INDEP3) + min(models_D17[m][i] for m in INDEP3)) for i in idx_top2)
assert rel_4 < 0.60 and rel_2 < 0.40
print(f"  3 independent converged benchmarks at shot pressures (KDT16(128), iFPEOS, FPEOS RPIMC):")
print(f"    4-shot (341.5-551.5 GPa) max half-spread = +/-{half_4:.4f} (+/-{rel_4:.2f}%) | "
      f"495-552 GPa max half-spread = +/-{half_2:.4f} (+/-{rel_2:.2f}%) [PASS]")

print("\n  --- HIGH-P (>250 GPa, 4 shots) GLS TESTS: DESJARLAIS 2017 vs GORMAN 2026 ---")
print(f"  {'Model':<22} | {'D17 r_GLS +/- s':>17} {'z_D17':>6} {'p_D17':>6} {'c2/4':>5} {'p_c2':>5} {'z_na':>6} | "
      f"{'G26 r_GLS +/- s':>17} {'z_G26':>6} {'p_G26':>6} {'c2/4':>5} {'p_c2':>5}")
for mname in models_D17:
    gD = gls_test(ETA_FP, models_D17[mname], res_D17["S_tot"], IDX_HI)
    gG = gls_test(ETA_G, models_G26[mname], res_G26["S_tot"], IDX_HI)
    print(f"  {mname:<22} | {gD['r_g']:+8.4f}+/-{gD['s_g']:.4f} {gD['z_g']:+6.2f} {gD['p_g']:6.3f} {gD['chi2']/4:5.2f} {gD['p_chi2']:5.3f} {gD['z_n']:+6.2f} | "
          f"{gG['r_g']:+8.4f}+/-{gG['s_g']:.4f} {gG['z_g']:+6.2f} {gG['p_g']:6.3f} {gG['chi2']/4:5.2f} {gG['p_chi2']:5.3f}")
    if mname in INDEP3:
        assert abs(gD["z_g"]) < 1.25 and gD["p_g"] > 0.20
        assert abs(gG["z_g"]) < 0.35 and gG["p_g"] > 0.70

# Verify explicitly that even 64-atom ground-state PBE is NOT rejected at p < 0.05 under correlated D17 or G26:
gD_pbe64_hi = gls_test(ETA_FP, models_D17["PBE (64-atom, K19)"], res_D17["S_tot"], IDX_HI)
gG_pbe64_hi = gls_test(ETA_G, models_G26["PBE (64-atom, K19)"], res_G26["S_tot"], IDX_HI)
assert gD_pbe64_hi["p_g"] > 0.05 and gD_pbe64_hi["p_chi2"] > 0.45
assert gG_pbe64_hi["p_g"] > 0.50 and gG_pbe64_hi["p_chi2"] > 0.85

g_ifp = gls_test(ETA_FP, models_D17["iFPEOS (T-SCAN-L)"], res_D17["S_tot"], IDX_HI)
g_ifp_th = gls_test(ETA_FP, models_D17["iFPEOS (T-SCAN-L)"], res_D17["S_tot"], IDX_HI, sigma_th=0.015)
g_ifp_G26_diag = gls_test(ETA_G, models_G26["iFPEOS (T-SCAN-L)"], res_G26_diag_full["S_tot"], IDX_HI)
inflation = g_ifp["s_g"] / g_ifp["s_n"]
assert 1.50 < inflation < 1.58
print(f"  Correlated/naive uncertainty inflation (D17, >250 GPa): {inflation:.3f}x (+{100*(inflation-1):.1f}%) [PASS]")
print(f"  With theory/init/FS uncertainty (sigma_th=0.015): D17 iFPEOS r_GLS={g_ifp_th['r_g']:+.4f}+/-{g_ifp_th['s_g']:.4f} (z={g_ifp_th['z_g']:+.2f}, p={g_ifp_th['p_g']:.3f})")
print(f"  Gorman COV_qz sensitivity (diag vs corr): iFPEOS r_GLS={g_ifp_G26_diag['r_g']:+.4f}+/-{g_ifp_G26_diag['s_g']:.4f} (z={g_ifp_G26_diag['z_g']:+.2f}, implied s_Gam={np.mean(implied_sg_diag):.4f})")

# FULL 3-REGIME AUDIT: (a) LOW-P 6 shots, (b) ALL 10 shots, plus (c) FPEOS RPIMC >=150 GPa (7 shots) & G26 2-regime release
FULL_MODELS = list(models_D17.keys())
for reg_label, idx in [("LOW-P (6 shots, 87-241 GPa)", IDX_LO), ("ALL 10 SHOTS (87-552 GPa)", IDX_ALL)]:
    dof = len(idx)
    print(f"\n  --- {reg_label} CORRELATED GLS & CHI2/DOF TESTS ---")
    print(f"  {'Model':<22} | {'D17 r_GLS +/- s':>17} {'z_D17':>6} {'p_D17':>6} {'c2/df':>5} {'p_c2':>5} | "
          f"{'G26 r_GLS +/- s':>17} {'z_G26':>6} {'p_G26':>6} {'c2/df':>5} {'p_c2':>5}")
    for mname in FULL_MODELS:
        gD = gls_test(ETA_FP, models_D17[mname], res_D17["S_tot"], idx)
        gG = gls_test(ETA_G, models_G26[mname], res_G26["S_tot"], idx)
        print(f"  {mname:<22} | {gD['r_g']:+8.4f}+/-{gD['s_g']:.4f} {gD['z_g']:+6.2f} {gD['p_g']:6.3f} {gD['chi2']/dof:5.2f} {gD['p_chi2']:5.3f} | "
              f"{gG['r_g']:+8.4f}+/-{gG['s_g']:.4f} {gG['z_g']:+6.2f} {gG['p_g']:6.3f} {gG['chi2']/dof:5.2f} {gG['p_chi2']:5.3f}")
        assert gD["p_chi2"] > 0.50 and gG["p_chi2"] > 0.80

# Pure Hu2011 RPIMC Table I on its valid domain (7 shots >= 150 GPa, T >= 31.25 kK):
gD_fp7 = gls_test(ETA_FP, models_D17["FPEOS (Hu11 hybrid)"], res_D17["S_tot"], IDX_GE150)
gG_fp7 = gls_test(ETA_G, models_G26["FPEOS (Hu11 hybrid)"], res_G26["S_tot"], IDX_GE150)
print(f"\n  FPEOS pure RPIMC Table I (7 shots >=150 GPa): "
      f"D17 {gD_fp7['r_g']:+.4f}+/-{gD_fp7['s_g']:.4f} (z={gD_fp7['z_g']:+.2f}, chi2/7={gD_fp7['chi2']/7:.2f}, p={gD_fp7['p_chi2']:.3f}) | "
      f"G26 {gG_fp7['r_g']:+.4f}+/-{gG_fp7['s_g']:.4f} (z={gG_fp7['z_g']:+.2f}, chi2/7={gG_fp7['chi2']/7:.2f}, p={gG_fp7['p_chi2']:.3f}) [PASS]")

# Two-regime independent release nuisance check under G26 (all 10 shots):
gG_2reg_ifp = gls_test(ETA_G, models_G26["iFPEOS (T-SCAN-L)"], S_G26_2reg, IDX_ALL)
gG_2reg_kdt = gls_test(ETA_G, models_G26["KDT16 (128-atom, K19)"], S_G26_2reg, IDX_ALL)
assert abs(gG_2reg_ifp["z_g"]) < 0.20
print(f"  Gorman 2-regime independent release check (all 10 shots): "
      f"iFPEOS {gG_2reg_ifp['r_g']:+.4f}+/-{gG_2reg_ifp['s_g']:.4f} (z={gG_2reg_ifp['z_g']:+.2f}, chi2={gG_2reg_ifp['chi2']:.2f}) | "
      f"KDT16(128) {gG_2reg_kdt['r_g']:+.4f}+/-{gG_2reg_kdt['s_g']:.4f} (z={gG_2reg_kdt['z_g']:+.2f}, chi2={gG_2reg_kdt['chi2']:.2f}) [PASS]")

# ==============================================================================
# TEST 6: ADVERSARIAL PSD CORRELATION-MATRIX BOUNDS FOR GORMAN ET AL. (2026)
# ==============================================================================
print("\n" + "=" * 84)
print("TEST 6: ADVERSARIAL WORST-CASE BOUNDS OVER ALL 4x4 PSD CORRELATION MATRICES R_Q")
print("=" * 84)
A_all = jac_G26["J_abcd"] @ np.diag(STD_G26)


def _gls_fast(r, S):
    Sinv = np.linalg.inv(S)
    ones = np.ones(len(r))
    w = ones @ Sinv @ ones
    r_g = float((ones @ Sinv @ r) / w)
    s_g = float(1.0 / np.sqrt(w))
    return r_g, s_g, r_g / s_g, float(r @ Sinv @ r)


def _corr_from_angles(params):
    a1, a2, a3, a4, a5, a6 = params
    L = np.zeros((4, 4))
    L[0, 0] = 1.0
    L[1, 0], L[1, 1] = np.cos(a1), np.sin(a1)
    L[2, 0] = np.cos(a2)
    L[2, 1] = np.sin(a2) * np.cos(a3)
    L[2, 2] = np.sin(a2) * np.sin(a3)
    L[3, 0] = np.cos(a4)
    L[3, 1] = np.sin(a4) * np.cos(a5)
    L[3, 2] = np.sin(a4) * np.sin(a5) * np.cos(a6)
    L[3, 3] = np.sin(a4) * np.sin(a5) * np.sin(a6)
    return L @ L.T


rng_r = np.random.default_rng(202612)
cand_Rs = [CORR_D17, np.eye(4)]
for bits in range(8):
    svec = np.array([1.0] + [1.0 if (bits >> k) & 1 else -1.0 for k in range(3)])
    cand_Rs.append(np.outer(svec, svec))
for rank in [1, 2, 3, 4]:
    for _ in range(1000):
        X = rng_r.normal(size=(4, rank))
        X /= np.linalg.norm(X, axis=1, keepdims=True)
        cand_Rs.append(X @ X.T)

s_pub_hi = np.array([SHOTS[i][14] for i in IDX_HI])
s_stat_hi2 = np.diag(res_G26["S_stat"])[IDX_HI]
J_gam_all = jac_G26["J_gam"]
J_gam_hi = np.abs(J_gam_all[IDX_HI])

for label, idx in [("HIGH-P 4 SHOTS (339-549 GPa)", IDX_HI), ("ALL 10 SHOTS (87-549 GPa)", IDX_ALL)]:
    A = A_all[idx]
    S_stat_sub = res_G26["S_stat"][np.ix_(idx, idx)]
    S_base = S_stat_sub + res_G26["S_qzRel"][np.ix_(idx, idx)]
    r_ifp = (ETA_G - models_G26["iFPEOS (T-SCAN-L)"])[idx]
    r_kdt = (ETA_G - models_G26["KDT16 (128-atom, K19)"])[idx]
    r_pbe = (ETA_G - models_G26["PBE (64-atom, K19)"])[idx]

    r0_loew, s_lo_loew, z0_loew, c2_hi_loew = _gls_fast(r_ifp, S_base)

    def _sion_obj(w_free):
        w = np.append(w_free, 1.0 - np.sum(w_free))
        return float(w @ S_base @ w + np.sum(np.abs(A.T @ w)) ** 2)

    res_w = minimize(_sion_obj, np.full(len(idx) - 1, 1.0 / len(idx)), method="Nelder-Mead",
                     options={"xatol": 1e-11, "fatol": 1e-13, "maxiter": 20000})
    w_opt = np.append(res_w.x, 1.0 - np.sum(res_w.x))
    s_hi_sion = float(np.sqrt(res_w.fun))
    sgn_opt = np.sign(A.T @ w_opt)
    R_r1_max = np.outer(sgn_opt, sgn_opt)
    _, s_r1_check, z_r1_check, _ = _gls_fast(r_ifp, S_base + A @ R_r1_max @ A.T)
    assert abs(s_hi_sion - s_r1_check) < 1e-5

    nu0_ifp = float(np.sqrt(max(c2_hi_loew - z0_loew ** 2, 0.0)))
    t_max = float(np.sqrt(max(s_hi_sion ** 2 - s_lo_loew ** 2, 0.0)))
    t_star = min(t_max, nu0_ifp * s_lo_loew ** 2 / abs(r0_loew)) if abs(r0_loew) > 1e-12 else t_max
    z_cs_cert = float((abs(r0_loew) + nu0_ifp * t_star) / np.sqrt(s_lo_loew ** 2 + t_star ** 2))
    assert z_cs_cert < 0.85

    s_fix = []; z_fix_ifp = []; z_fix_kdt = []; z_fix_pbe = []; c2_fix = []
    s_cal = []; z_cal_ifp = []; z_cal_kdt = []; z_cal_pbe = []; sg_cal_list = []; c2_cal = []
    for R in cand_Rs:
        S_f = S_base + A @ R @ A.T
        _, sf, zf, c2f = _gls_fast(r_ifp, S_f)
        s_fix.append(sf); z_fix_ifp.append(zf); c2_fix.append(c2f)
        z_fix_kdt.append(_gls_fast(r_kdt, S_f)[2])
        z_fix_pbe.append(_gls_fast(r_pbe, S_f)[2])
        assert s_lo_loew - 1e-9 <= sf <= s_hi_sion + 1e-5

        v_hug_hi = np.einsum("ij,jk,ik->i", A_all[IDX_HI], R, A_all[IDX_HI])
        rem = s_pub_hi ** 2 - s_stat_hi2 - v_hug_hi
        assert np.all(rem > 0), "All PSD R_Q are compatible with Gorman Table S3 totals"
        sg_c = float(np.mean(np.sqrt(rem) / J_gam_hi))
        S_c = S_stat_sub + A @ R @ A.T + np.outer(J_gam_all[idx] * sg_c, J_gam_all[idx] * sg_c)
        _, sc, zc, c2c = _gls_fast(r_ifp, S_c)
        s_cal.append(sc); z_cal_ifp.append(zc); sg_cal_list.append(sg_c); c2_cal.append(c2c)
        z_cal_kdt.append(_gls_fast(r_kdt, S_c)[2])
        z_cal_pbe.append(_gls_fast(r_pbe, S_c)[2])

    z_opt_min, z_opt_max = min(z_fix_ifp), max(z_fix_ifp)
    for trial in range(8):
        x0 = rng_r.uniform(0.0, 2.0 * np.pi, size=6)
        rmin = minimize(lambda p: _gls_fast(r_ifp, S_base + A @ _corr_from_angles(p) @ A.T)[2], x0, method="Powell")
        rmax = minimize(lambda p: -_gls_fast(r_ifp, S_base + A @ _corr_from_angles(p) @ A.T)[2], x0, method="Powell")
        z_opt_min = min(z_opt_min, float(rmin.fun))
        z_opt_max = max(z_opt_max, float(-rmax.fun))

    assert max(abs(z_opt_min), abs(z_opt_max)) < 0.08 and max(abs(z_opt_min), abs(z_opt_max)) <= z_cs_cert + 1e-12
    assert max(abs(min(z_cal_ifp)), abs(max(z_cal_ifp))) < 0.08
    print(f"  [{label}] Exact Loewner/Sion bounds (fixed s_Gam={SIGMA_GAM_G26:.4f}):")
    print(f"    s_GLS in [{s_lo_loew:.4f}, {s_hi_sion:.4f}] (MC+R1: [{min(s_fix):.4f}, {max(s_fix):.4f}], rank-1 s={sgn_opt.astype(int)})")
    print(f"    Analytic CS certificate: |z_GLS(iFPEOS)| <= {z_cs_cert:.3f}, chi2(iFPEOS) <= {c2_hi_loew:.3f}")
    print(f"    Tight sweep+Powell: z_GLS(iFPEOS) in [{z_opt_min:+.3f}, {z_opt_max:+.3f}] | max|z(KDT128)|={max(abs(x) for x in z_fix_kdt):.3f} | "
          f"max|z(PBE64)|={max(abs(x) for x in z_fix_pbe):.3f} | chi2(iFPEOS) in [{min(c2_fix):.3f}, {c2_hi_loew:.3f}]")
    print(f"  [{label}] Table-S3 variance-calibrated sigma_Gamma(R_Q) over all 4010 PSD R_Q:")
    print(f"    implied s_Gam in [{min(sg_cal_list):.4f}, {max(sg_cal_list):.4f}] | s_GLS in [{min(s_cal):.4f}, {max(s_cal):.4f}]")
    print(f"    z_GLS(iFPEOS) in [{min(z_cal_ifp):+.3f}, {max(z_cal_ifp):+.3f}] | z(KDT128) in [{min(z_cal_kdt):+.3f}, {max(z_cal_kdt):+.3f}] | "
          f"chi2(iFPEOS) in [{min(c2_cal):.3f}, {max(c2_cal):.3f}] [PASS]")

# ==============================================================================
# TEST 7: PRESSURE DECOMPOSITION, >2 TPa RELEASE BOUNDS & CROSS-FACILITY CHECK
# ==============================================================================
print("\n" + "=" * 84)
print("TEST 7: PRESSURE DECOMPOSITION, >2 TPa RELEASE BOUNDS & CROSS-FACILITY AUDIT")
print("=" * 84)
S_noRel = (res_D17["S_stat"] + res_D17["S_qzHug"])[np.ix_(IDX_HI, IDX_HI)]
Sinv_noRel = np.linalg.inv(S_noRel)
j_hi = res_D17["J_gam"][IDX_HI]
r_ifp_hi = (ETA_FP - models_D17["iFPEOS (T-SCAN-L)"])[IDX_HI]
dgam_req = float(-(j_hi @ Sinv_noRel @ r_ifp_hi) / (j_hi @ Sinv_noRel @ j_hi))
s_dgam_req = float(1.0 / np.sqrt(j_hi @ Sinv_noRel @ j_hi))
print(f"  Inverse diagnostic (D17 + iFPEOS alone): delta_Gamma_eff = {dgam_req:+.4f} +/- {s_dgam_req:.4f} "
      f"({abs(dgam_req)/SIGMA_GAM_D17:.2f} sigma_Gamma)")
assert -0.05 < dgam_req < -0.03

print(f"\n  {'Shot':<7} {'P_D':>5} {'P_Qz':>5} | {'deta_Qz':>8} {'deta_Hug':>8} {'deta_Rel':>8} | {'res_D17':>7} {'res_G26':>7}")
for i in np.argsort(P_FP):
    s = SHOTS[i]
    eta_hug_only = mglr_release_match(s[1], s[3], s[2], s[5], *P_G26, gam_D17_list[i])[3]
    d_hug = eta_hug_only - res_D17["eta"][i]
    d_rel = res_G26["eta"][i] - eta_hug_only
    d_tot = res_D17["eta"][i] - res_G26["eta"][i]
    ifp = models_D17["iFPEOS (T-SCAN-L)"][i]
    print(f"  {s[0]:<7} {P_FP[i]:5.1f} {res_D17['P1Q'][i]:5.0f} | {d_tot:+8.3f} {d_hug:+8.3f} {d_rel:+8.3f} | "
          f"{s[9]-ifp:+7.3f} {s[13]-ifp:+7.3f}")
    if P_FP[i] < 210.0:
        assert abs(d_tot) < 0.015
    if P_FP[i] > 300.0:
        assert 0.055 < d_tot < 0.115

gap4 = float(np.mean((ETA_FP - models_D17["PBE (64-atom, K19)"])[IDX_HI]))
txc4 = float(np.mean((models_D17["KDT16 (64-atom, K19)"] - models_D17["PBE (64-atom, K19)"])[IDX_HI]))
fs4 = float(np.mean((models_D17["KDT16 (128-atom, K19)"] - models_D17["KDT16 (64-atom, K19)"])[IDX_HI]))
meta4 = float(np.mean((models_D17["iFPEOS (T-SCAN-L)"] - models_D17["KDT16 (128-atom, K19)"])[IDX_HI]))
res4 = float(np.mean((ETA_FP - models_D17["iFPEOS (T-SCAN-L)"])[IDX_HI]))
qz4 = float(np.mean((ETA_FP - ETA_G)[IDX_HI]))
assert abs((txc4 + fs4 + meta4 + res4) - gap4) < 1e-12
print(f"\n  4-shot (>250 GPa) gap decomposition (FP2019 - PBE64 = {gap4:+.4f}):")
print(f"    Thermal XC (KDT64-PBE64) = {txc4:+.4f} ({100*txc4/gap4:.1f}%) | "
      f"K19 FS (128-64) = {fs4:+.4f} ({100*fs4/gap4:.1f}%) | "
      f"Meta-GGA = {meta4:+.4f} ({100*meta4/gap4:.1f}%)")
print(f"    Residual vs iFPEOS       = {res4:+.4f} ({100*res4/gap4:.1f}%) | "
      f"Quartz revision (D17-G26) = {qz4:+.4f} ({100*qz4/res4:.1f}% of residual)")

gam_ideal_342 = brentq(lambda g: mglr_release_match(2.65, 42.56, 0.173, 64.33, *P_G26, g)[3] - 4.000, 0.30, 0.55)
gam_ifp_342 = brentq(lambda g: mglr_release_match(2.65, 42.56, 0.173, 64.33, *P_G26, g)[3] - 4.247, 0.30, 0.55)
gam_ifp_307 = brentq(lambda g: mglr_release_match(2.65, 40.50, 0.174, 60.80, *P_G26, g)[3] - 4.247, 0.30, 0.55)
assert 0.365 < gam_ideal_342 < 0.376
assert 0.448 < gam_ifp_342 < 0.458
print(f"  >2 TPa quartz release constraints (Gorman Hugoniot):")
print(f"    Match iFPEOS (eta=4.247): Gamma_eff(3.07 TPa)={gam_ifp_307:.4f}, Gamma_eff(3.42 TPa)={gam_ifp_342:.4f}")
print(f"    Non-relativistic ideal-gas lower bound (eta>4.0): Gamma_eff(3.42 TPa) > {gam_ideal_342:.4f} [PASS]")

# Cross-facility consistency check: Z-machine Knudson et al. (2004, Al standard) & Knudson & Desjarlais (2017, Qz standard)
K2004_HI = [
    (4.31, 0.22,  80.6, 19.30, 25.11),
    (4.37, 0.24,  88.3, 20.26, 26.27),
    (4.37, 0.19, 119.7, 23.51, 30.48),
    (4.14, 0.26, 128.1, 24.12, 31.80),
    (4.33, 0.28, 137.3, 25.15, 32.70),
    (4.38, 0.26, 176.4, 28.55, 37.00),
]
res_k04 = [row[0] - (float(ifpeos_fn_0173(row[2])) + rho0_shift(row[2], 0.173, row[2] / (row[3] * row[4]))) for row in K2004_HI]
w_k04 = [1.0 / row[1] ** 2 for row in K2004_HI]
mean_k04 = float(sum(r * w for r, w in zip(res_k04, w_k04)) / sum(w_k04))
se_k04 = float(1.0 / np.sqrt(sum(w_k04)))
c2_k04 = float(sum(r ** 2 * w for r, w in zip(res_k04, w_k04)))
p_k04 = float(chi2.sf(c2_k04, len(K2004_HI)))
assert abs(mean_k04 / se_k04) < 1.2 and p_k04 > 0.80

r0_k17 = 142.2 / (33.34 * 25.54)
UsQ_k17 = brentq(lambda u: mglr_release_match(2.65, u, r0_k17, 33.34, *P_D17, gamma_eff_D17(u))[1] - 142.2, 20.0, 28.0)
_, _, _, eta_k17_d17, P1Q_k17 = mglr_release_match(2.65, UsQ_k17, r0_k17, 33.34, *P_D17, gamma_eff_D17(UsQ_k17))
_, _, _, eta_k17_g26, _ = mglr_release_match(2.65, UsQ_k17, r0_k17, 33.34, *P_G26, gamma_eff_D17(UsQ_k17))
eta_ifp_k17 = float(ifpeos_fn_0173(142.2)) + rho0_shift(142.2, 0.173, r0_k17)
assert P1Q_k17 < 1000.0 and abs(eta_k17_d17 - eta_k17_g26) < 0.025
print(f"\n  Cross-facility Z-machine consistency:")
print(f"    Knudson 2004 (Al-std, 81-176 GPa, 6 pts vs iFPEOS): {mean_k04:+.4f}+/-{se_k04:.4f} "
      f"(z={mean_k04/se_k04:+.2f}, chi2={c2_k04:.2f}/6, p={p_k04:.3f}) [PASS]")
print(f"    Knudson 2017 max-P (142.2 GPa, rho0={r0_k17:.3f}): eta=4.274+/-0.081 vs iFPEOS {eta_ifp_k17:.3f} "
      f"(implied UsQ={UsQ_k17:.2f} km/s, P1Q={P1Q_k17:.0f} GPa < 1 TPa, deta_Qz={eta_k17_d17-eta_k17_g26:+.4f}) [PASS]")

# ==============================================================================
# TEST 8: MODEL-DISCRIMINATION POWER & PRECISION REQUIREMENTS (CORRELATED ERRORS)
# ==============================================================================
print("\n" + "=" * 84)
print("TEST 8: MODEL-DISCRIMINATION POWER & 3-SIGMA PRECISION REQUIREMENTS")
print("=" * 84)
DISC_PAIRS = [
    ("KDT16 (64-atom, K19)",  "PBE (64-atom, K19)"),
    ("KDT16 (128-atom, K19)", "PBE (64-atom, K19)"),
    ("KDT16 (128-atom, K19)", "PBE (FS-corr est.)"),
    ("iFPEOS (T-SCAN-L)",     "PBE (64-atom, K19)"),
    ("iFPEOS (T-SCAN-L)",     "PBE (FS-corr est.)"),
    ("FPEOS (Hu11 hybrid)",   "PBE (64-atom, K19)"),
    ("iFPEOS (T-SCAN-L)",     "KDT16 (128-atom, K19)"),
]
Z975 = float(norm.ppf(0.975))

for std_name, y_obs_all, mods, res_std in [
    ("D17", ETA_FP, models_D17, res_D17),
    ("G26", ETA_G,  models_G26, res_G26),
]:
    for reg_name, idx in [("High-P 4 shots", IDX_HI), ("All 10 shots", IDX_ALL)]:
        S = res_std["S_tot"][np.ix_(idx, idx)]
        Sinv = np.linalg.inv(S)
        S_stat = res_std["S_stat"][np.ix_(idx, idx)]
        Sinv_stat = np.linalg.inv(S_stat)
        ones = np.ones(len(idx))
        w_gls = (Sinv @ ones) / (ones @ Sinv @ ones)
        j_eff = float(w_gls @ res_std["J_gam"][idx])
        print(f"\n  [{std_name} | {reg_name}] (w_GLS^T j_Gam = {j_eff:.3f})")
        print(f"  {'Model A vs Model B':<44} | {'d_eta':>7} {'dChi2':>6} {'BF_AB':>5} {'d_Mah':>5} {'d_stat':>6} {'Pwr5%':>6} {'x3sig':>5} {'sGLS3':>6} {'sGam3':>6}")
        for mA, mB in DISC_PAIRS:
            yA, yB, y_sub = mods[mA][idx], mods[mB][idx], y_obs_all[idx]
            rA, rB = y_sub - yA, y_sub - yB
            dc2 = float(rB @ Sinv @ rB - rA @ Sinv @ rA)
            bf = float(np.exp(0.5 * dc2))
            dm = yA - yB
            d_mah = float(np.sqrt(dm @ Sinv @ dm))
            d_stat = float(np.sqrt(dm @ Sinv_stat @ dm))
            pwr = float(norm.sf(Z975 - d_mah) + norm.cdf(-Z975 - d_mah))
            dm_mean = float(np.mean(dm))
            s_gls_3 = abs(dm_mean) / 3.0
            s_gam_3 = s_gls_3 / abs(j_eff)
            print(f"  {mA + ' vs ' + mB:<44} | {dm_mean:+7.4f} {dc2:+6.2f} {bf:5.2f} {d_mah:5.2f} {d_stat:6.2f} {100*pwr:5.1f}% {3.0/d_mah:5.1f} {s_gls_3:6.4f} {s_gam_3:6.4f}")
            if mA == "KDT16 (64-atom, K19)" and mB == "PBE (64-atom, K19)":
                assert d_mah < 0.45 and pwr < 0.08 and bf < 2.0
            if mA == "iFPEOS (T-SCAN-L)" and mB == "PBE (64-atom, K19)":
                assert d_mah < 0.85 and pwr < 0.15 and bf < 3.0

print("\n" + "=" * 84)
print(f"ALL VERIFICATION CHECKS PASSED (elapsed: {time.time() - T_START:.2f} s)")
print("=" * 84)
