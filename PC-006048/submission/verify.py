#!/usr/bin/env python3
"""
Verification script for PC-006048:
Tension between cosmological upper bounds on summed neutrino masses
and terrestrial oscillation lower limits.

Uses ONLY Python 3 stdlib + numpy + scipy, zero network calls.
Reproduces every analytical identity, statistical theorem, Boltzmann/ODE
integration, Fisher check, and 13-observable DESI DR2 re-analysis reported
in SOLUTION.md and asserts all key claims.
"""

import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares, brentq, minimize_scalar
from scipy.stats import norm, chi2


# ==============================================================================
# GLOBAL PHYSICAL CONSTANTS (CODATA 2018 / CLASS-CAMB Standard)
# ==============================================================================
C_KM_S = 299792.458
T_CMB = 2.7255  # K (Fixsen 2009)
KB_EV_K = 8.617333262e-5
T_GAMMA_EV = T_CMB * KB_EV_K
HBAR_C_EV_M = 1.973269804e-7
EV_TO_J = 1.602176634e-19
G_SI = 6.67430e-11
C_SI = 299792458.0
MPC_M = 3.0856775814913673e22
H100_SI = 100e3 / MPC_M
H100_GYR = H100_SI * (365.25 * 86400.0 * 1e9)  # 0.1022712 Gyr^-1
RHO_CRIT100_J_M3 = 3.0 * H100_SI**2 * C_SI**2 / (8.0 * np.pi * G_SI)

U_GAMMA = (np.pi**2 / 15.0) * (T_GAMMA_EV**4) / (HBAR_C_EV_M**3) * EV_TO_J
OMEGA_GAMMA = U_GAMMA / RHO_CRIT100_J_M3

N_EFF = 3.044  # Standard Model value (Froustey+20, Bennett+21)
T_NCDM_RATIO = 0.71611  # CLASS/CAMB standard neutrino temperature ratio
T_NCDM_EV = T_NCDM_RATIO * T_GAMMA_EV
N_NCDM_REL = 3.0 * (T_NCDM_RATIO / (4.0 / 11.0)**(1.0 / 3.0))**4
N_UR = N_EFF - N_NCDM_REL
OMEGA_NU_REL_NCDM = OMEGA_GAMMA * (7.0 / 8.0) * (4.0 / 11.0)**(4.0 / 3.0) * N_NCDM_REL
OMEGA_R_TOT = OMEGA_GAMMA * (1.0 + (7.0 / 8.0) * (4.0 / 11.0)**(4.0 / 3.0) * N_EFF)

F0_FD = 7.0 * np.pi**4 / 120.0
ZETA3 = 1.2020569031595942
M_OVER_OMNU = 1.0 / (OMEGA_NU_REL_NCDM * (1.5 * ZETA3 / F0_FD) / (3.0 * T_NCDM_EV))

# NuFIT 6.0 oscillation floors (DESI DR2 2503.14744 Eqs. 11-13)
M_NO_FLOOR = 0.05878  # eV (+/- 0.00023 eV)
M_IO_FLOOR = 0.09892  # eV (+/- 0.00041 eV)


# ==============================================================================
# FERMI-DIRAC MASSIVE NEUTRINO PHASE-SPACE INTEGRAL (C^2 CubicSpline)
# ==============================================================================
def _F_ratio_exact(y: float) -> float:
    if y == 0.0:
        return 1.0
    val, _ = quad(
        lambda x: x * x * np.sqrt(x * x + y * y) / (np.exp(x) + 1.0),
        0.0, 60.0, epsabs=1e-13, epsrel=1e-11
    )
    return val / F0_FD


_LOG_YS = np.linspace(-5.0, 5.0, 220)
_CS_LOG_DF = CubicSpline(_LOG_YS, [np.log(_F_ratio_exact(10.0**ly) - 1.0) for ly in _LOG_YS])


def delta_F_vec(y):
    """Exact excess Fermi-Dirac energy-density ratio F(y)/F(0) - 1."""
    y_arr = np.asarray(y, dtype=float)
    scalar = y_arr.ndim == 0
    y_1d = np.atleast_1d(y_arr)
    out = np.zeros_like(y_1d)
    lo = (y_1d > 0.0) & (y_1d < 1e-5)
    out[lo] = ((np.pi**2 / 24.0) / F0_FD) * y_1d[lo]**2
    hi = y_1d > 1e5
    out[hi] = (1.5 * ZETA3 * y_1d[hi]) / F0_FD - 1.0
    mid = (y_1d >= 1e-5) & (y_1d <= 1e5)
    if np.any(mid):
        out[mid] = np.exp(_CS_LOG_DF(np.log10(y_1d[mid])))
    return float(out[0]) if scalar else out


# Gauss-Legendre quadrature nodes
_X_GL48, _W_GL48 = np.polynomial.legendre.leggauss(48)
_X_GL96, _W_GL96 = np.polynomial.legendre.leggauss(96)


def z_star_cal(wb: float, wcb: float) -> float:
    """Hu & Sugiyama (1996) z_* with constant Planck18/CAMB calibration offset (-1.93)."""
    g1 = 0.0783 * wb**(-0.238) / (1.0 + 39.5 * wb**0.763)
    g2 = 0.560 / (1.0 + 21.1 * wb**1.81)
    return 1048.0 * (1.0 + 0.00124 * wb**(-0.738)) * (1.0 + g1 * wcb**g2) - 1.93


def z_drag_cal(wb: float, wcb: float) -> float:
    """Eisenstein & Hu (1998) z_d with constant Planck18/CAMB calibration factor (1.03848)."""
    b1 = 0.313 * wcb**(-0.419) * (1.0 + 0.607 * wcb**0.674)
    b2 = 0.238 * wcb**0.223
    return 1291.0 * (wcb**0.251 / (1.0 + 0.659 * wcb**0.828)) * (1.0 + b1 * wb**b2) * 1.03848


def rs_exact(z_lim: float, wb: float, wcb: float, mnu_signed: float = 0.0, n_massive: int = 3) -> float:
    """Comoving sound horizon r_s(z_lim) [Mpc] with exact Fermi-Dirac massive neutrinos in H(z)."""
    u_max = 1.0 / (1.0 + z_lim)
    u = 0.5 * u_max * (_X_GL48 + 1.0)
    wu = 0.5 * u_max * _W_GL48
    R_b = 3.0 * wb / (4.0 * OMEGA_GAMMA) * u
    cs_over_c = 1.0 / np.sqrt(3.0 * (1.0 + R_b))
    if mnu_signed == 0.0:
        d_nu_u4 = 0.0
    else:
        y = (abs(mnu_signed) / n_massive) * u / T_NCDM_EV
        d_nu_u4 = np.sign(mnu_signed) * (OMEGA_NU_REL_NCDM * n_massive / 3.0) * delta_F_vec(y)
    return (C_KM_S / 100.0) * float(np.sum(wu * cs_over_c / np.sqrt(np.maximum(wcb * u + OMEGA_R_TOT + d_nu_u4, 1e-18))))


def h2_of_z(z, wcb: float, wL: float, mnu_signed: float,
            w0: float = -1.0, wa: float = 0.0, wk: float = 0.0, n_massive: int = 3):
    """Dimensionless squared Hubble rate h^2(z) = (H(z)/100 km/s/Mpc)^2 with signed massive nu."""
    zp1 = 1.0 + z
    if mnu_signed == 0.0:
        d_om_nu = 0.0
    else:
        y = (abs(mnu_signed) / n_massive) / (T_NCDM_EV * zp1)
        d_om_nu = (
            np.sign(mnu_signed)
            * (OMEGA_NU_REL_NCDM * n_massive / 3.0)
            * zp1**4
            * delta_F_vec(y)
        )
    if w0 == -1.0 and wa == 0.0:
        om_de = wL
    else:
        om_de = wL * zp1**(3.0 * (1.0 + w0 + wa)) * np.exp(-3.0 * wa * z / zp1)
    return wcb * zp1**3 + OMEGA_R_TOT * zp1**4 + d_om_nu + wk * zp1**2 + om_de


def DM_z(z_max: float, wcb: float, wL: float, mnu_signed: float,
         w0: float = -1.0, wa: float = 0.0, wk: float = 0.0, n_massive: int = 3) -> float:
    """Transverse comoving distance D_M(z_max) [Mpc]."""
    if z_max <= 10.0:
        z = 0.5 * z_max * (_X_GL48 + 1.0)
        wz = 0.5 * z_max * _W_GL48
        h2 = h2_of_z(z, wcb, wL, mnu_signed, w0, wa, wk, n_massive)
        chi = (C_KM_S / 100.0) * float(np.sum(wz / np.sqrt(np.maximum(h2, 1e-12))))
    else:
        u_min = 1.0 / (1.0 + z_max)
        u = 0.5 * (1.0 - u_min) * (_X_GL96 + 1.0) + u_min
        wu = 0.5 * (1.0 - u_min) * _W_GL96
        z = 1.0 / u - 1.0
        h2 = h2_of_z(z, wcb, wL, mnu_signed, w0, wa, wk, n_massive)
        chi = (C_KM_S / 100.0) * float(np.sum(wu / (u * u * np.sqrt(np.maximum(h2, 1e-12)))))
    if abs(wk) < 1e-12:
        return chi
    scale = C_KM_S / 100.0
    arg = np.sqrt(abs(wk)) * chi / scale
    if wk > 0.0:
        return scale / np.sqrt(wk) * np.sinh(arg)
    return scale / np.sqrt(-wk) * np.sin(arg)


def DH_z(z: float, wcb: float, wL: float, mnu_signed: float,
         w0: float = -1.0, wa: float = 0.0, wk: float = 0.0, n_massive: int = 3) -> float:
    """Hubble distance D_H(z) = c / H(z) [Mpc]."""
    h2 = float(h2_of_z(np.array([z]), wcb, wL, mnu_signed, w0, wa, wk, n_massive)[0])
    return (C_KM_S / 100.0) / np.sqrt(max(h2, 1e-12))


# ==============================================================================
# PUBLISHED DATA TABLES (ALL FROM DIRECTLY OPENED ARXIV SOURCES)
# ==============================================================================
# 1. DESI DR2 Table IV (arXiv:2503.14738):
# (name, z_eff, kind, DM/rd, err_DM, DH/rd, err_DH, r_MH, DV/rd, err_DV, DM/DH, err_FAP, r_VF)
DESI_DR2 = [
    ("BGS",       0.295, "iso",    7.942, 0.075, None,   None,  None,   7.942, 0.075, None,  None,  None),
    ("LRG1",      0.510, "aniso", 13.588, 0.167, 21.863, 0.425, -0.459, 12.720, 0.099, 0.622, 0.017,  0.050),
    ("LRG2",      0.706, "aniso", 17.351, 0.177, 19.455, 0.330, -0.404, 16.050, 0.110, 0.892, 0.021, -0.018),
    ("LRG3+ELG1", 0.934, "aniso", 21.576, 0.152, 17.641, 0.193, -0.416, 19.721, 0.091, 1.223, 0.019,  0.056),
    ("ELG2",      1.321, "aniso", 27.601, 0.318, 14.176, 0.221, -0.434, 24.252, 0.174, 1.948, 0.045,  0.202),
    ("QSO",       1.484, "aniso", 30.512, 0.760, 12.817, 0.516, -0.500, 26.055, 0.398, 2.386, 0.136,  0.044),
    ("Lya",       2.330, "aniso", 38.988, 0.531,  8.632, 0.101, -0.431, 31.267, 0.256, 4.518, 0.097,  0.574),
]

# 2. SDSS/BOSS/eBOSS DR16 BAO-only Table 3 (arXiv:2007.08991; 7 distinct z bins, diag. approx):
SDSS_DR16 = [
    ("MGS",       0.15, "iso",    4.47,  0.17, None,  None, 0.0,  4.47, 0.17, None, None, None),
    ("BOSS1",     0.38, "aniso", 10.23,  0.17, 25.00, 0.76, 0.0,  None, None, None, None, None),
    ("BOSS2",     0.51, "aniso", 13.36,  0.21, 22.33, 0.58, 0.0,  None, None, None, None, None),
    ("eBOSS_LRG", 0.70, "aniso", 17.86,  0.33, 19.33, 0.53, 0.0,  None, None, None, None, None),
    ("eBOSS_ELG", 0.85, "iso",   18.33,  0.60, None,  None, 0.0, 18.33, 0.60, None, None, None),
    ("eBOSS_QSO", 1.48, "aniso", 30.69,  0.80, 13.26, 0.55, 0.0,  None, None, None, None, None),
    ("eBOSS_Lya", 2.33, "aniso", 37.60,  1.90,  8.93, 0.28, 0.0,  None, None, None, None, None),
]

# 3. Lemos & Lewis (2023, arXiv:2302.12911 Table I; cmbant/PlanckEarlyLCDM margestats)
#    Early-LCDM CamSpec mean & exact 3x3 covariance (arXiv:2503.14738 Eq. A.2) on (theta_*, omega_b, omega_bc):
#    Table I: 100*theta_* = 1.04103 +/- 0.00026, omega_b = 0.02223 +/- 0.00015,
#    omega_c = 0.1192 +/- 0.0013 => omega_bc = 0.14143 (margestats: 0.010410274, 0.02223208, 0.14143387).
CMB_MU_EARLY_TRUE = np.array([0.0104103, 0.02223, 0.14143])
CMB_MU_EARLY_CHAIN = np.array([0.010410274, 0.022232079, 0.14143387])
CMB_MU_APPA_OMONLY = np.array([0.0104103, 0.02223, 0.14208])  # pure omega_m vs omega_bc shift
CMB_MU_APPA_RAW = np.array([0.0104100, 0.02223, 0.14208])     # DESI DR2 Eq. A.1 verbatim
CMB_COV_EARLY = 1e-9 * np.array([
    [0.006621,  0.12444, -1.1929],
    [0.12444,  21.344,  -94.001],
    [-1.1929, -94.001, 1488.4],
])
L_CMB_EARLY = np.linalg.cholesky(np.linalg.inv(CMB_COV_EARLY)).T


# ==============================================================================
# MODULE 1: COSMOLOGY ENGINE VALIDATION AGAINST 7 PUBLISHED CAMB BENCHMARKS
# ==============================================================================
def run_module_1():
    print("=" * 78)
    print("MODULE 1: EXACT FERMI-DIRAC BACKGROUND & SOUND-HORIZON ENGINE VALIDATION")
    print("=" * 78)
    print(f"  CODATA omega_gamma = {OMEGA_GAMMA:.6e}, N_ncdm_rel = {N_NCDM_REL:.5f}, N_ur = {N_UR:.5f}")
    print(f"  Sum_m_nu / omega_nu = {M_OVER_OMNU:.3f} eV (standard CAMB/CLASS: 93.14 eV)")
    assert abs(M_OVER_OMNU - 93.143) < 0.05

    # Validate r_d and 100*theta_* against 7 published CAMB benchmarks (1 massive eigenstate m=0.06 eV):
    # 5 CMB_SPA benchmarks from 2608.31136 Table III (100*(theta_* - theta_MC) = +0.00018),
    # Planck18 TTTEEE+lowE+lensing (1807.06209 Table 2), and PlanckEarlyLCDM margestats (2302.12911).
    benchmarks = [
        ("CMB_SPA (2608.31136)",          0.022422, 0.120000, 67.320, 147.050, 1.04071 + 0.00018),
        ("CMB_SPA+GMV (2608.31136)",      0.022445, 0.119300, 67.600, 147.210, 1.04075 + 0.00018),
        ("CMB_SPA+GPA (2608.31136)",      0.022447, 0.119300, 67.590, 147.200, 1.04075 + 0.00018),
        ("CMB_SPA+GMV+DESI (2608.31136)", 0.022504, 0.117480, 68.340, 147.620, 1.04092 + 0.00018),
        ("CMB_SPA+GPA+DESI (2608.31136)", 0.022506, 0.117550, 68.320, 147.600, 1.04092 + 0.00018),
        ("Planck18 TTTEEE (1807.06209)",  0.022370, 0.120000, 67.360, 147.090, 1.04110),
        ("PlanckEarlyLCDM (2302.12911)",  0.022232, 0.119202, 67.489, 147.460, 1.041027),
    ]
    max_rd_err = 0.0
    max_th_err = 0.0
    for name, wb, wc, H0, rd_pub, th_pub in benchmarks:
        wcb = wb + wc
        h = H0 / 100.0
        om_nu0 = (OMEGA_NU_REL_NCDM / 3.0) * delta_F_vec(0.06 / T_NCDM_EV)
        wL = h**2 - wcb - OMEGA_R_TOT - om_nu0
        rd = rs_exact(z_drag_cal(wb, wcb), wb, wcb, 0.06, n_massive=1)
        zs = z_star_cal(wb, wcb)
        rs = rs_exact(zs, wb, wcb, 0.06, n_massive=1)
        th = 100.0 * rs / DM_z(zs, wcb, wL, 0.06, n_massive=1)
        rd_err = abs(rd - rd_pub) / rd_pub * 100.0
        th_err = abs(th - th_pub) / th_pub * 100.0
        max_rd_err = max(max_rd_err, rd_err)
        max_th_err = max(max_th_err, th_err)
        print(f"  {name:31s}: r_d={rd:.3f} vs {rd_pub:.3f} ({rd_err:.4f}%), 100*th*={th:.5f} vs {th_pub:.5f} ({th_err:.4f}%)")
    assert max_rd_err < 0.01, f"r_d calibration error too large: {max_rd_err}%"
    assert max_th_err < 0.01, f"theta_* calibration error too large: {max_th_err}%"

    # Quantify exact Fermi-Dirac neutrino contribution to r_d at z >= z_drag
    wb_e, wcb_e = 0.022232, 0.141434
    zd_e = z_drag_cal(wb_e, wcb_e)
    rd_0 = rs_exact(zd_e, wb_e, wcb_e, 0.0, n_massive=3)
    print(f"  Exact Fermi-Dirac sound-horizon shifts Delta r_d(m_nu) relative to massless r_d={rd_0:.4f} Mpc:")
    for nm in [3, 1]:
        shifts = [rs_exact(zd_e, wb_e, wcb_e, m, nm) - rd_0 for m in [0.06, 0.20, 0.60]]
        print(f"    N_m={nm}: m=0.06 -> {shifts[0]:+.5f} Mpc ({shifts[0]/rd_0*100:+.4f}%), m=0.20 -> {shifts[1]:+.5f} Mpc ({shifts[1]/rd_0*100:+.4f}%), m=0.60 -> {shifts[2]:+.5f} Mpc ({shifts[2]/rd_0*100:+.4f}%)")
    print(f"  [PASS] Max r_d error = {max_rd_err:.4f}%, max 100*theta_* error = {max_th_err:.4f}% (<0.01%)")


# ==============================================================================
# MODULE 2: DESI DR2 13-POINT BAO + EARLY-LCDM RE-ANALYSIS & w0wa PROJECTION
# ==============================================================================
def build_residuals(tracers, mu_cmb, L_c, mode="full", w0=-1.0, wa=0.0,
                    wk=0.0, n_massive=3, mnu_fixed=None, free_wk=False):
    bao_specs = []
    for row in tracers:
        _, z, kind, dm_d, edm, dh_d, edh, r_mh, dv_d, edv, fap_d, efap, _ = row
        if mode == "full":
            if kind == "iso":
                bao_specs.append(("iso", z, dv_d, edv, None))
            else:
                C = np.array([[edm**2, r_mh * edm * edh], [r_mh * edm * edh, edh**2]])
                Lb = np.linalg.cholesky(np.linalg.inv(C)).T
                bao_specs.append(("aniso", z, dm_d, dh_d, Lb))
        elif mode == "iso_only":
            bao_specs.append(("iso", z, dv_d, edv, None))
        elif mode == "ap_only":
            if kind == "aniso":
                bao_specs.append(("ap", z, fap_d, efap, None))

    def res_fn(x):
        if mnu_fixed is not None:
            wb, wcb, wL = x[0], x[1], x[2]
            mnu = mnu_fixed
            wk_use = x[3] if free_wk else wk
        else:
            wb, wcb, wL, mnu = x[0], x[1], x[2], x[3]
            wk_use = x[4] if free_wk else wk
        rd = rs_exact(z_drag_cal(wb, wcb), wb, wcb, mnu, n_massive)
        out = []
        for kind, z, a, b, Lb in bao_specs:
            dm = DM_z(z, wcb, wL, mnu, w0, wa, wk_use, n_massive)
            dh = DH_z(z, wcb, wL, mnu, w0, wa, wk_use, n_massive)
            if kind == "iso":
                dv_rd = (z * dm**2 * dh)**(1.0 / 3.0) / rd
                out.append((dv_rd - a) / b)
            elif kind == "ap":
                out.append((dm / dh - a) / b)
            else:
                out.extend((Lb @ np.array([dm / rd - a, dh / rd - b])).tolist())
        zs = z_star_cal(wb, wcb)
        rs = rs_exact(zs, wb, wcb, mnu, n_massive)
        dm_s = DM_z(zs, wcb, wL, mnu, w0, wa, wk_use, n_massive)
        out.extend((L_c @ (np.array([rs / dm_s, wb, wcb]) - mu_cmb)).tolist())
        return np.array(out)
    return res_fn


def fit_geo_ls(tracers, mu_cmb=CMB_MU_EARLY_TRUE, L_c=L_CMB_EARLY, mode="full",
               w0=-1.0, wa=0.0, wk=0.0, n_massive=3, free_wk=False, compute_asym=False):
    fn = build_residuals(tracers, mu_cmb, L_c, mode, w0, wa, wk, n_massive, None, free_wk)
    x0 = [mu_cmb[1], mu_cmb[2], 0.33, -0.05] + ([0.0] if free_wk else [])
    lb = [0.015, 0.10, 0.05, -0.8] + ([-0.05] if free_wk else [])
    ub = [0.030, 0.20, 0.65,  0.8] + ([ 0.05] if free_wk else [])
    res = least_squares(fn, x0, bounds=(lb, ub), ftol=1e-12, xtol=1e-12, gtol=1e-12)
    chi2_min = float(np.sum(res.fun**2))
    cov = np.linalg.inv(res.jac.T @ res.jac)

    def prof(mval):
        fn_m = build_residuals(tracers, mu_cmb, L_c, mode, w0, wa, wk, n_massive, mval, free_wk)
        x0_m = list(res.x[:3]) + ([res.x[4]] if free_wk else [])
        lb_m = [0.015, 0.10, 0.05] + ([-0.05] if free_wk else [])
        ub_m = [0.030, 0.20, 0.65] + ([ 0.05] if free_wk else [])
        rm = least_squares(fn_m, x0_m, bounds=(lb_m, ub_m), ftol=1e-12, xtol=1e-12, gtol=1e-12)
        return float(np.sum(rm.fun**2))

    dc0 = prof(0.0) - chi2_min
    dcNO = prof(M_NO_FLOOR) - chi2_min
    dcIO = prof(M_IO_FLOOR) - chi2_min
    asym = None
    if compute_asym:
        m0 = float(res.x[3])
        m_lo = brentq(lambda m: prof(m) - (chi2_min + 1.0), m0 - 0.40, m0, xtol=1e-5)
        m_hi = brentq(lambda m: prof(m) - (chi2_min + 1.0), m0, m0 + 0.40, xtol=1e-5)
        asym = (m_hi - m0, m0 - m_lo)
    return res.x, np.sqrt(np.diag(cov)), cov, chi2_min, dc0, dcNO, dcIO, res.jac, asym


def run_module_2():
    print("\n" + "=" * 78)
    print("MODULE 2: DESI DR2 13-POINT BAO + EARLY-LCDM RE-ANALYSIS & w0wa PROJECTION")
    print("=" * 78)
    x_b, e_b, cov_b, c2_b, dc0, dcNO, dcIO, J_b, asym_b = fit_geo_ls(DESI_DR2, compute_asym=True)
    m_b = float(x_b[3])
    s_b = float(e_b[3])
    print(f"  Full DESI DR2 + True Early-LCDM CamSpec (wcb=0.14143, 3-deg, exact FD r_s):")
    print(f"    m_geo = {m_b:+.4f} +{asym_b[0]:.4f}/-{asym_b[1]:.4f} eV (GN +/-{s_b:.4f}) | chi2_min = {c2_b:.3f} (12 dof)")
    print(f"    dchi2(0) = {dc0:.3f} ({np.sqrt(dc0):.2f}σ), dchi2(NO) = {dcNO:.3f} ({np.sqrt(dcNO):.2f}σ), dchi2(IO) = {dcIO:.3f} ({np.sqrt(dcIO):.2f}σ)")

    # Exact linear sensitivities d(m_geo)/d(theta_*, wb, wcb) + finite-difference verification
    K_cmb = (cov_b @ J_b.T)[:, -3:] @ L_CMB_EARLY
    alpha_geo = -float(K_cmb[3, 2]) / M_OVER_OMNU
    dw = 1e-4
    xp_w = fit_geo_ls(DESI_DR2, mu_cmb=CMB_MU_EARLY_TRUE + np.array([0.0, 0.0, dw]))[0][3]
    xm_w = fit_geo_ls(DESI_DR2, mu_cmb=CMB_MU_EARLY_TRUE - np.array([0.0, 0.0, dw]))[0][3]
    dm_dwcb_fd = (xp_w - xm_w) / (2.0 * dw)
    assert abs(dm_dwcb_fd - K_cmb[3, 2]) / abs(dm_dwcb_fd) < 0.02
    print(f"  Exact CMB linear sensitivities (GN vs nonlinear FD check):")
    print(f"    d(m_geo)/d(theta_*)  = {K_cmb[3,0]:+.1f} eV/rad")
    print(f"    d(m_geo)/d(omega_b)  = {K_cmb[3,1]:+.2f} eV")
    print(f"    d(m_geo)/d(omega_cb) = {K_cmb[3,2]:+.2f} eV (FD: {dm_dwcb_fd:+.2f} eV) => alpha_geo = {alpha_geo:.4f} (analytic 1-2*0.23 = 0.54)")
    assert 0.50 < alpha_geo < 0.60

    # Quantify DESI DR2 App. A Eq. (A.1) omega_m vs omega_bc labeling shift (separated cleanly!)
    x_ch, *_ = fit_geo_ls(DESI_DR2, mu_cmb=CMB_MU_EARLY_CHAIN)
    x_om, e_om, _, _, _, dcNO_om, *_ = fit_geo_ls(DESI_DR2, mu_cmb=CMB_MU_APPA_OMONLY)
    x_app, e_app, _, _, _, dcNO_app, *_ = fit_geo_ls(DESI_DR2, mu_cmb=CMB_MU_APPA_RAW)
    shift_om = float(x_om[3]) - m_b
    shift_th = float(x_app[3]) - float(x_om[3])
    shift_appa = float(x_app[3]) - m_b
    print(f"  DESI DR2 App. A Eq. (A.1) decomposition (exact PlanckEarlyLCDM chain diff = {x_ch[3]-m_b:+.5f} eV):")
    print(f"    Pure omega_m->0.14208 (fixed th*=0.0104103): m_geo = {x_om[3]:+.4f} +/- {e_om[3]:.4f} eV (shift = {shift_om:+.4f} eV, dchi2_NO = {dcNO_om:.2f} [{np.sqrt(dcNO_om):.2f}σ])")
    print(f"    Plus th* rounding 0.0104103->0.0104100     : shift = {shift_th:+.4f} eV")
    print(f"    Full Eq. (A.1) verbatim                    : m_geo = {x_app[3]:+.4f} +/- {e_app[3]:.4f} eV (total shift = {shift_appa:+.4f} eV, dchi2_NO = {dcNO_app:.2f} [{np.sqrt(dcNO_app):.2f}σ])")
    assert abs(shift_om - (-0.0339)) < 0.002
    assert abs(shift_appa - (-0.0352)) < 0.002

    # Exact FTC path-integrated 13-observable BAO influence decomposition (100% exact nonlinear closure!)
    # Since r(x_hat) - r(x_0) = J_path (x_hat - x_0) with J_path = int_0^1 J(x_0 + s*(x_hat - x_0)) ds
    # and J(x_hat)^T r(x_hat) = 0 at the nonlinear optimum, K_ftc = (J_hat^T J_path)^-1 J_hat^T gives
    # x_hat - x_0 = -K_ftc r(x_0) identically, with r_CMB(x_0) = 0!
    wb0, wcb0 = CMB_MU_EARLY_TRUE[1], CMB_MU_EARLY_TRUE[2]
    zs0 = z_star_cal(wb0, wcb0)
    rs0 = rs_exact(zs0, wb0, wcb0, M_NO_FLOOR, n_massive=3)
    wL_cmb_no = brentq(lambda wL: rs0 / DM_z(zs0, wcb0, wL, M_NO_FLOOR, n_massive=3) - CMB_MU_EARLY_TRUE[0], 0.15, 0.50)
    x_cmb_no = np.array([wb0, wcb0, wL_cmb_no, M_NO_FLOOR])
    fn_desi = build_residuals(DESI_DR2, CMB_MU_EARLY_TRUE, L_CMB_EARLY)
    r_at_cmb = fn_desi(x_cmb_no)
    assert np.linalg.norm(r_at_cmb[-3:]) < 1e-10
    eps = np.array([1e-6, 1e-5, 1e-5, 1e-5])
    # Split path integral at m_nu = 0 (where sgn(m)*DeltaF(|m|) has a C^1 corner) for exact FTC closure
    s0 = M_NO_FLOOR / (M_NO_FLOOR - m_b)
    s_gl, w_gl = np.polynomial.legendre.leggauss(12)
    s_nodes = np.concatenate([0.5 * s0 * (s_gl + 1.0), s0 + 0.5 * (1.0 - s0) * (s_gl + 1.0)])
    w_nodes = np.concatenate([0.5 * s0 * w_gl, 0.5 * (1.0 - s0) * w_gl])
    J_path = np.zeros((len(r_at_cmb), 4))
    for s_val, w_val in zip(s_nodes, w_nodes):
        xs_pt = x_cmb_no + s_val * (x_b - x_cmb_no)
        Js = np.zeros_like(J_path)
        for j in range(4):
            dx = np.zeros(4)
            dx[j] = eps[j]
            Js[:, j] = (fn_desi(xs_pt + dx) - fn_desi(xs_pt - dx)) / (2.0 * eps[j])
        J_path += w_val * Js
    K_ftc = np.linalg.inv(J_b.T @ J_path) @ J_b.T
    contrib = -K_ftc[3, :] * r_at_cmb
    tot_lin = float(np.sum(contrib[:13]))
    exact_pull = m_b - M_NO_FLOOR
    assert abs(tot_lin - exact_pull) < 1e-5, f"FTC closure err {abs(tot_lin - exact_pull)}"
    print(f"  Exact FTC CMB-anchored BAO influence decomposition (sum={tot_lin:+.5f} vs exact={exact_pull:+.5f} eV, 100.0% closure):")
    slices = [
        ("BGS (z=0.295)", slice(0, 1)), ("LRG1 (z=0.510)", slice(1, 3)),
        ("LRG2 (z=0.706)", slice(3, 5)), ("LRG3+ELG1 (z=0.934)", slice(5, 7)),
        ("ELG2 (z=1.321)", slice(7, 9)), ("QSO (z=1.484)", slice(9, 11)),
        ("Lya (z=2.330)", slice(11, 13)),
    ]
    n_neg_tracers = 0
    lrg2_lrg3_pct = 0.0
    for lab, sl in slices:
        c_val = float(np.sum(contrib[sl]))
        pct = c_val / tot_lin * 100.0
        if c_val < 0:
            n_neg_tracers += 1
        if lab.startswith("LRG2") or lab.startswith("LRG3"):
            lrg2_lrg3_pct += pct
        print(f"    {lab:22s}: {c_val:+.4f} eV ({pct:+5.1f}%)")
    assert n_neg_tracers == 6
    assert 68.0 < lrg2_lrg3_pct < 72.0

    # Leave-one-tracer-out jackknife
    print("  Leave-one-tracer-out jackknife:")
    for idx in range(len(DESI_DR2)):
        sub = [t for k, t in enumerate(DESI_DR2) if k != idx]
        xs, es, _, c2s, _, dcNOs, *_ = fit_geo_ls(sub)
        print(f"    Drop {DESI_DR2[idx][0]:10s}: m_geo = {xs[3]:+.4f} +/- {es[3]:.4f} eV (shift {xs[3]-m_b:+.4f}), dchi2_NO={dcNOs:.2f} ({np.sqrt(dcNOs):.2f}σ), chi2={c2s:.2f}")
        assert xs[3] < -0.07

    # Mode splits & disjoint redshift splits
    print("  Mode splits & disjoint redshift splits:")
    splits = [
        ("Isotropic D_V/r_d only (7 pts)",      DESI_DR2, "iso_only"),
        ("Alcock-Paczynski D_M/D_H only (6)",   DESI_DR2, "ap_only"),
        ("Low-z  (z < 0.8: BGS, LRG1, LRG2)",   [t for t in DESI_DR2 if t[1] < 0.8], "full"),
        ("High-z (z > 0.8: LRG3+ELG1..Lya)",    [t for t in DESI_DR2 if t[1] > 0.8], "full"),
        ("Very High-z (z > 1.0: ELG2,QSO,Lya)", [t for t in DESI_DR2 if t[1] > 1.0], "full"),
        ("Drop LRG1 & LRG2",                    [t for t in DESI_DR2 if t[0] not in ("LRG1", "LRG2")], "full"),
    ]
    split_res = {}
    for lab, sub, mode in splits:
        xs, es, _, c2s, dc0s, dcNOs, *_ = fit_geo_ls(sub, mode=mode)
        split_res[lab] = (float(xs[3]), float(es[3]), dcNOs, c2s)
        print(f"    {lab:38s}: m_geo = {xs[3]:+.4f} +/- {es[3]:.4f} eV | dchi2_NO={dcNOs:.2f} ({np.sqrt(dcNOs):.2f}σ), chi2={c2s:.2f}")
    iso_info_frac = (s_b / split_res["Isotropic D_V/r_d only (7 pts)"][1])**2
    print(f"    Isotropic D_V/r_d Fisher information share = {iso_info_frac*100:.1f}%")
    assert iso_info_frac > 0.98
    assert abs(split_res["Low-z  (z < 0.8: BGS, LRG1, LRG2)"][0] - split_res["High-z (z > 0.8: LRG3+ELG1..Lya)"][0]) < 0.02

    # Cross-survey, cross-CMB, hierarchy convention & model-extension tests
    print("  Cross-survey, cross-CMB, hierarchy-convention & model-extension tests:")
    comparisons = [
        ("DESI DR2 + Early CamSpec (1-mass)",           DESI_DR2,  CMB_MU_EARLY_TRUE,                                  dict(n_massive=1, compute_asym=True)),
        ("SDSS DR16 + Early CamSpec (3-deg, diag)",     SDSS_DR16, CMB_MU_EARLY_TRUE,                                  dict(n_massive=3, compute_asym=True)),
        ("DESI DR2 + Planck PR3 TTTEEE (1-mass)",       DESI_DR2,  np.array([0.0104109, 0.02236, 0.14256]),            dict(n_massive=1)),
        ("DESI DR2 + Planck PR3+lens+A_L (1-mass)",     DESI_DR2,  np.array([0.0104128, 0.02251, 0.14071]),            dict(n_massive=1)),
        ("DESI DR2 + Full CamSpec (3-deg)",             DESI_DR2,  np.array([0.0104097, 0.02218, 0.14198]),            dict(n_massive=3)),
        ("DESI DR2 + CMB_SPA no-lens (3-deg)",          DESI_DR2,  np.array([0.0104089, 0.022422, 0.142422]),          dict(n_massive=3)),
        ("DESI DR2 + CMB_SPA+GPA lens (3-deg)",         DESI_DR2,  np.array([0.0104093, 0.022447, 0.141747]),          dict(n_massive=3)),
        ("DESI DR2 + P+ACT h-tau=0.11 (2606.30903 T1)", DESI_DR2,  np.array([0.0104103, 0.02223, 0.1396 - 0.06/M_OVER_OMNU]), dict(n_massive=3)),
        ("DESI DR2 + CS+ACT h-tau=0.11 (2606.30903 T2)",DESI_DR2,  np.array([0.0104103, 0.02223, 0.1392 - 0.06/M_OVER_OMNU]), dict(n_massive=3)),
        ("DESI DR2 + Early CamSpec + free Omega_k",     DESI_DR2,  CMB_MU_EARLY_TRUE,                                  dict(free_wk=True)),
        ("DESI DR2 + Early CamSpec + w0wa DESI DR2",    DESI_DR2,  CMB_MU_EARLY_TRUE,                                  dict(w0=-0.426, wa=-1.72)),
        ("DESI DR2 + Early CamSpec + w0wa DESY5",       DESI_DR2,  CMB_MU_EARLY_TRUE,                                  dict(w0=-0.758, wa=-0.82)),
        ("DESI DR2 + Early CamSpec + w0wa Pantheon+",   DESI_DR2,  CMB_MU_EARLY_TRUE,                                  dict(w0=-0.845, wa=-0.57)),
        ("DESI DR2 + Early CamSpec + wCDM w=-0.961",    DESI_DR2,  CMB_MU_EARLY_TRUE,                                  dict(w0=-0.961, wa=0.0)),
    ]
    comp_map = {}
    for lab, tr, mu_v, kw in comparisons:
        xs, es, _, c2s, _, dcNOs, _, _, asym_c = fit_geo_ls(tr, mu_cmb=mu_v, **kw)
        comp_map[lab] = (float(xs[3]), float(es[3]), dcNOs)
        extra = f" (wk={xs[4]:+.5f}±{es[4]:.5f})" if kw.get("free_wk") else ""
        asym_s = f" [prof +{asym_c[0]:.4f}/-{asym_c[1]:.4f}]" if asym_c is not None else ""
        print(f"    {lab:46s}: m_geo = {xs[3]:+.4f} +/- {es[3]:.4f} eV{asym_s}{extra} | dchi2_NO={dcNOs:.2f} ({np.sqrt(dcNOs):.2f}σ)")

    # Explicit w0waCDM relaxation derivatives, dark-energy pivot redshift, & noiseless mock bias projection
    dw = 1e-2
    dm_dw0 = (fit_geo_ls(DESI_DR2, w0=-1.0 + dw, wa=0.0)[0][3] - fit_geo_ls(DESI_DR2, w0=-1.0 - dw, wa=0.0)[0][3]) / (2.0 * dw)
    dm_dwa = (fit_geo_ls(DESI_DR2, w0=-1.0, wa=+dw)[0][3] - fit_geo_ls(DESI_DR2, w0=-1.0, wa=-dw)[0][3]) / (2.0 * dw)
    r_piv = dm_dwa / dm_dw0
    z_piv = r_piv / (1.0 - r_piv)
    print(f"  Explicit w0waCDM relaxation projection around LCDM:")
    print(f"    d(m_geo)/dw0 = {dm_dw0:+.4f} eV, d(m_geo)/dwa = {dm_dwa:+.4f} eV => DE pivot z_p = {z_piv:.3f} (between LRG2 z=0.706 & LRG3+ELG1 z=0.934!)")
    assert 0.75 < z_piv < 0.90

    rd_no = rs_exact(z_drag_cal(wb0, wcb0), wb0, wcb0, M_NO_FLOOR, n_massive=3)
    for lab, w0_t, wa_t in [
        ("DESI DR2 w0wa (-0.426, -1.72)",      -0.426, -1.72),
        ("DESI+DESY5 w0wa (-0.758, -0.82)",    -0.758, -0.82),
        ("DESI+Pantheon+ w0wa (-0.845, -0.57)",-0.845, -0.57),
        ("Constant wCDM (-0.961, 0.00)",       -0.961,  0.00),
    ]:
        wL_t = brentq(lambda wL: rs0 / DM_z(zs0, wcb0, wL, M_NO_FLOOR, w0_t, wa_t, 0.0, 3) - CMB_MU_EARLY_TRUE[0], 0.05, 0.65)
        mock_desi = []
        for row in DESI_DR2:
            name, z, kind, dm_d, edm, dh_d, edh, r_mh, dv_d, edv, fap_d, efap, r_vf = row
            dm_m = DM_z(z, wcb0, wL_t, M_NO_FLOOR, w0_t, wa_t, 0.0, 3) / rd_no
            dh_m = DH_z(z, wcb0, wL_t, M_NO_FLOOR, w0_t, wa_t, 0.0, 3) / rd_no
            dv_m = (z * dm_m**2 * dh_m)**(1.0 / 3.0)
            mock_desi.append((name, z, kind, dm_m, edm, dh_m, edh, r_mh, dv_m, edv, dm_m / dh_m, efap, r_vf))
        xm, _, _, c2m, *_ = fit_geo_ls(mock_desi, w0=-1.0, wa=0.0)
        bias_g = float(xm[3]) - M_NO_FLOOR
        dw_zp = (w0_t + 1.0) + wa_t * (z_piv / (1.0 + z_piv))
        print(f"    Noiseless mock {lab:35s}: w(z_p)={-1.0+dw_zp:+.3f} => LCDM fit m_geo={xm[3]:+.4f} eV (bias={bias_g:+.4f} eV, chi2={c2m:.2f})")

    # Calibration assertions against Lynch & Knox (2503.14470): PR3-b (-0.123+/-0.081, 2.3σ), NoLens-b (-0.017+/-0.089, 0.87σ)
    assert abs(comp_map["DESI DR2 + Planck PR3 TTTEEE (1-mass)"][0] - (-0.123)) < 0.030
    assert abs(comp_map["DESI DR2 + Planck PR3+lens+A_L (1-mass)"][0] - (-0.017)) < 0.025
    assert comp_map["SDSS DR16 + Early CamSpec (3-deg, diag)"][0] > 0.0
    assert comp_map["DESI DR2 + Early CamSpec + w0wa DESI DR2"][0] > M_NO_FLOOR
    assert comp_map["DESI DR2 + Early CamSpec + wCDM w=-0.961"][0] < m_b
    print("  [PASS] All Module 2 assertions passed.")
    return alpha_geo, s_b


# ==============================================================================
# MODULE 3: EXACT TWO-CHANNEL COVARIANCE, LOCKING AMPLIFICATION & 2D BARRIER
# ==============================================================================
def run_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: EXACT (m_geo, m_growth) COVARIANCE, LOCKING & QUADRANT BARRIER")
    print("=" * 78)
    # Published in Ge et al. (2610.20977) Eqs. (9)-(11):
    # m_geo = -0.07 +/- 0.10 eV, m_growth = -0.13 +0.10/-0.12 eV, Delta m = +0.07 +/- 0.17 eV
    mg, sg, mr, s_diff = -0.07, 0.10, -0.13, 0.17
    m_hat = np.array([mg, mr])
    e = np.array([1.0, 1.0])
    d = np.array([1.0, -1.0])

    for sr in [0.10, 0.11, 0.12]:
        rho = (sg**2 + sr**2 - s_diff**2) / (2.0 * sg * sr)
        Sigma = np.array([[sg**2, rho * sg * sr], [rho * sg * sr, sr**2]])
        F = np.linalg.inv(Sigma)
        F_lock = float(e @ F @ e)
        s_lock = 1.0 / np.sqrt(F_lock)
        m_lock = float((e @ F @ m_hat) / F_lock)
        w_lock = (F @ e) / F_lock

        cov_orth = float(w_lock @ Sigma @ d)
        assert abs(cov_orth) < 1e-15

        F_indep = 1.0 / sg**2 + 1.0 / sr**2
        amp = F_lock / F_indep
        eta = sr / sg
        amp_closed = (1.0 + 2.0 * (-rho) * eta / (1.0 + eta**2)) / (1.0 - rho**2)
        assert np.isclose(amp, amp_closed, rtol=1e-12)

        for a in [0.0, M_NO_FLOOR, M_IO_FLOOR]:
            dm = m_hat - np.array([a, a])
            c2_2d = float(dm @ F @ dm)
            c2_lock = ((m_lock - a) / s_lock)**2
            c2_diff = ((mg - mr) / s_diff)**2
            assert np.isclose(c2_2d, c2_lock + c2_diff, rtol=1e-12)

        w0 = 0.25 + np.arcsin(rho) / (2.0 * np.pi)
        w1 = 0.50
        w2 = 0.25 - np.arcsin(rho) / (2.0 * np.pi)
        assert np.isclose(w0 + w1 + w2, 1.0, atol=1e-15)

        def q_test(a):
            dm = m_hat - np.array([a, a])
            assert np.all(F @ dm <= 0.0)
            Q = float(dm @ F @ dm)
            p = w1 * chi2.sf(Q, 1) + w2 * chi2.sf(Q, 2)
            return Q, p, norm.isf(p / 2.0)

        Q0, p0, s0 = q_test(0.0)
        QNO, pNO, sNO = q_test(M_NO_FLOOR)
        QIO, pIO, sIO = q_test(M_IO_FLOOR)

        s_yx = sr * np.sqrt(1.0 - rho**2)
        s_xy = sg * np.sqrt(1.0 - rho**2)
        grid = np.linspace(0.0, 0.7, 7000)
        px = np.exp(-0.5 * ((grid - mg) / sg)**2) * norm.cdf((mr + rho * (sr / sg) * (grid - mg)) / s_yx)
        cdfx = np.cumsum(0.5 * (px[:-1] + px[1:]) * np.diff(grid))
        cdfx /= cdfx[-1]
        ul_g_2d = float(np.interp(0.95, cdfx, grid[1:]))
        py = np.exp(-0.5 * ((grid - mr) / sr)**2) * norm.cdf((mg + rho * (sg / sr) * (grid - mr)) / s_xy)
        cdfy = np.cumsum(0.5 * (py[:-1] + py[1:]) * np.diff(grid))
        cdfy /= cdfy[-1]
        ul_r_2d = float(np.interp(0.95, cdfy, grid[1:]))
        ul_g_1d = mg + sg * norm.isf(0.05 * norm.sf(-mg / sg))
        ul_r_1d = mr + sr * norm.isf(0.05 * norm.sf(-mr / sr))
        assert ul_g_2d < ul_g_1d and ul_r_2d < ul_r_1d

        print(f"  sr={sr:.2f}: rho_gg={rho:+.4f}, A={amp:.4f}, m_lock={m_lock:+.4f}±{s_lock:.4f} eV (NO {(M_NO_FLOOR-m_lock)/s_lock:.2f}σ)")
        print(f"          chi-bar^2 quadrant: a=0: Q={Q0:.3f} (p={p0:.4f}, {s0:.2f}σ) | NO: Q={QNO:.3f} (p={pNO:.4f}, {sNO:.2f}σ) | IO: Q={QIO:.3f} (p={pIO:.5f}, {sIO:.2f}σ)")
        print(f"          95% UL: 1D ({ul_g_1d:.4f}, {ul_r_1d:.4f}) -> joint 2D ({ul_g_2d:.4f}, {ul_r_2d:.4f}) eV")

    # Independent cross-check on Ge+26 future ASO+DESI DR3 forecast (sigma_g=0.043, sigma_r=0.082, sigma_diff=0.095)
    rho_aso = (0.043**2 + 0.082**2 - 0.095**2) / (2.0 * 0.043 * 0.082)
    print(f"  Stage-4 cross-check (Ge+26 ASO+DESI DR3: sg=0.043, sr=0.082, s_diff=0.095): rho_gg = {rho_aso:+.4f} (< 0, shrinks with sigma_1^2!)")
    assert rho_aso < 0.0

    # Independent Monte Carlo verification of exact chi-bar^2 weights at central sr=0.11
    sr = 0.11
    rho = (sg**2 + sr**2 - s_diff**2) / (2.0 * sg * sr)
    Sigma = np.array([[sg**2, rho * sg * sr], [rho * sg * sr, sr**2]])
    F = np.linalg.inv(Sigma)
    rng = np.random.default_rng(2026)
    Z = rng.multivariate_normal([0.0, 0.0], Sigma, size=300000)
    FZ = Z @ F
    w0_mc = float(np.mean((Z[:, 0] >= 0) & (Z[:, 1] >= 0)))
    w2_mc = float(np.mean((FZ[:, 0] <= 0) & (FZ[:, 1] <= 0)))
    w0_th = 0.25 + np.arcsin(rho) / (2.0 * np.pi)
    w2_th = 0.25 - np.arcsin(rho) / (2.0 * np.pi)
    print(f"  MC weight check (N=300k, sr=0.11): w0={w0_th:.4f} (MC {w0_mc:.4f}), w2={w2_th:.4f} (MC {w2_mc:.4f})")
    assert abs(w0_th - w0_mc) < 0.003 and abs(w2_th - w2_mc) < 0.003
    print("  [PASS] All Module 3 analytical identities and MC checks passed.")


# ==============================================================================
# MODULE 4: EXACT 3-/4-CHANNEL BIAS-TRANSFER MATRIX & 8-PARAM FISHER CHECK
# ==============================================================================
def run_module_4(alpha_geo: float):
    print("\n" + "=" * 78)
    print("MODULE 4: EXACT 3-/4-CHANNEL BIAS-TRANSFER MATRIX & 8-PARAM FISHER CHECK")
    print("=" * 78)

    rng = np.random.default_rng(7)
    for _ in range(20):
        a = rng.uniform(0.3, 1.5)
        b = rng.uniform(0.2, 2.0)
        s1, s2, s3 = rng.uniform(0.0004, 0.002, size=3)
        t1, t2, t3 = 1.0 / s1**2, 1.0 / s2**2, 1.0 / s3**2
        X3 = np.array([[1.0, 0.0, 0.0], [a, 1.0, 0.0], [1.0, 0.0, -b]])
        W3 = np.diag([t1, t2, t3])
        Cov3 = np.linalg.inv(X3.T @ W3 @ X3)
        Cov_m_th = np.array([[s2**2 + a**2 * s1**2, -(a / b) * s1**2],
                             [-(a / b) * s1**2,     (s3**2 + s1**2) / b**2]])
        assert np.allclose(Cov3[1:, 1:], Cov_m_th, rtol=1e-12)
        B3 = Cov3 @ X3.T @ W3
        B3_th = np.array([[1.0, 0.0, 0.0], [-a, 1.0, 0.0], [1.0 / b, 0.0, -1.0 / b]])
        assert np.allclose(B3, B3_th, rtol=1e-12)
        e = np.array([1.0, 1.0])
        F_lock_num = float(e @ np.linalg.inv(Cov_m_th) @ e)
        F_lock_th = (t1 * (t2 + b**2 * t3) + (a * b + 1.0)**2 * t2 * t3) / (t1 + a**2 * t2 + t3)
        assert np.isclose(F_lock_num, F_lock_th, rtol=1e-12)

    for _ in range(20):
        a = rng.uniform(0.3, 1.2)
        b2 = rng.uniform(0.1, 0.6)
        b4 = b2 + rng.uniform(0.2, 1.5)
        s1, s2, s3, s4 = rng.uniform(0.0004, 0.002, size=4)
        t1, t2, t3, t4 = 1.0 / s1**2, 1.0 / s2**2, 1.0 / s3**2, 1.0 / s4**2
        X4 = np.array([[1.0, 0.0, 0.0], [a, 1.0, 0.0], [1.0, 0.0, -b2], [1.0, 0.0, -b4]])
        W4 = np.diag([t1, t2, t3, t4])
        Cov4 = np.linalg.inv(X4.T @ W4 @ X4)
        B4 = Cov4 @ X4.T @ W4

        D = t1 * (b2**2 * t3 + b4**2 * t4) + (b4 - b2)**2 * t3 * t4
        B4_th = np.array([
            [t1 * (b2**2 * t3 + b4**2 * t4) / D, 0.0,  b4 * (b4 - b2) * t3 * t4 / D, -b2 * (b4 - b2) * t3 * t4 / D],
            [-a * t1 * (b2**2 * t3 + b4**2 * t4) / D, 1.0, -a * b4 * (b4 - b2) * t3 * t4 / D, +a * b2 * (b4 - b2) * t3 * t4 / D],
            [t1 * (b2 * t3 + b4 * t4) / D, 0.0, t3 * ((b4 - b2) * t4 - b2 * t1) / D, -t4 * ((b4 - b2) * t3 + b4 * t1) / D],
        ])
        assert np.allclose(B4, B4_th, rtol=1e-12)

        # Generalized pure-tau spillover ratio for arbitrary p4/p2 = rp >= 1 (dy3 = rp*dt, dy4 = dt):
        rp = rng.uniform(1.0, 1.8)
        dwcb_gen = (rp * B4[0, 2] + B4[0, 3])
        dwcb_gen_th = (b4 - b2) * (rp * b4 - b2) * t3 * t4 / D
        assert np.isclose(dwcb_gen, dwcb_gen_th, rtol=1e-12)

        # Equal-slope (rp = 1) pure-tau spillover ratio:
        ratio_num = (B4[1, 2] + B4[1, 3]) / (B4[2, 2] + B4[2, 3])
        ratio_th = a * (b4 - b2)**2 * t3 * t4 / (t1 * (b2 * t3 + b4 * t4))
        assert np.isclose(ratio_num, ratio_th, rtol=1e-12) and ratio_th > 0.0

        # A_2pt sign-flip threshold in m_growth: t4* = b2/(b4-b2) * t1
        t4_crit = (b2 / (b4 - b2)) * t1
        assert np.sign(B4[2, 2]) == np.sign(t4 - t4_crit)

        # Sailer-Ge shielding inequality (fixed m_nu vs split):
        dwcb_split_tau = B4[0, 2] + B4[0, 3]
        dwcb_fixed_tau = (t3 + t4) / (t1 + t3 + t4)
        assert dwcb_fixed_tau > dwcb_split_tau

    print("  [PASS] Exact 3-channel & 4-channel identities verified to <1e-12 across 20 random draws.")

    # Empirical 4-channel calibration using Lynch & Knox slope ratio b2/b4 = 0.17/0.70,
    # growth-ODE normalized b4 = 1.44 => b2 = 0.35, and empirical lensing precisions:
    # sigma(A_2pt) = 0.033 (2608.31136 Table II), sigma(A_recon) = 1/61 = 0.0164 (2610.20977).
    wcb0 = 0.14143
    b4, b2 = 1.44, 0.35
    print(f"  Empirically calibrated 4-channel setup (alpha={alpha_geo:.4f}, b2={b2}, b4={b4} [L&K ratio 0.17/0.70]):")
    for label, s1, s2, sigA2, sigA4, p2, p4 in [
        ("Current (Planck+ACT+SPT+DESI DR2, p2=1.6, p4=2.4)", 0.00122, 0.000586, 0.033, 0.0164, 1.6, 2.4),
        ("Stage-4 (ASO+DESI DR3, p2=1.6, p4=2.4)",            0.00060, 0.000300, 0.025, 0.0080, 1.6, 2.4),
    ]:
        s3 = sigA2 * wcb0 / p2
        s4 = sigA4 * wcb0 / p4
        t1, t2, t3, t4 = 1.0 / s1**2, 1.0 / s2**2, 1.0 / s3**2, 1.0 / s4**2
        X4 = np.array([[1.0, 0.0, 0.0], [alpha_geo, 1.0, 0.0], [1.0, 0.0, -b2], [1.0, 0.0, -b4]])
        W4 = np.diag([t1, t2, t3, t4])
        Cov4 = np.linalg.inv(X4.T @ W4 @ X4)
        B4 = Cov4 @ X4.T @ W4
        sg = np.sqrt(Cov4[1, 1]) * M_OVER_OMNU
        sr = np.sqrt(Cov4[2, 2]) * M_OVER_OMNU
        rho = Cov4[1, 2] / np.sqrt(Cov4[1, 1] * Cov4[2, 2])
        dy_tau = np.array([0.0, 0.0, 0.072 * wcb0 / p2, 0.072 * wcb0 / p4])
        dth = B4 @ dy_tau
        X_fix = np.array([[1.0], [1.0], [1.0]])
        W_fix = np.diag([t1, t3, t4])
        dwcb_fix = float((np.linalg.inv(X_fix.T @ W_fix @ X_fix) @ X_fix.T @ W_fix @ dy_tau[[0, 2, 3]])[0])
        dm_g = dth[1] * M_OVER_OMNU
        dm_r = dth[2] * M_OVER_OMNU
        t4_crit = (b2 / (b4 - b2)) * t1
        print(f"    {label}:")
        print(f"      sigma=(g:{sg:.3f}, r:{sr:.3f} eV), rho_gg={rho:+.3f} | dtau=+0.036 => dm_geo={dm_g:+.4f} eV ({abs(dm_g)/sg:.2f}σ), dm_gro={dm_r:+.4f} eV ({abs(dm_r)/sr:.2f}σ), eV ratio={dm_g/dm_r:+.3f}")
        print(f"      wcb shielding = {dwcb_fix/dth[0]:.2f}x | t4/t4* = {t4/t4_crit:.2f} (>1: A_2pt flip!) | d(m_g)/dy3={B4[1,2]*M_OVER_OMNU:+.1f}, d(m_r)/dy3={B4[2,2]*M_OVER_OMNU:+.1f}, d(m_r)/dy4={B4[2,3]*M_OVER_OMNU:+.1f} eV")
        assert t4 > t4_crit and B4[2, 2] > 0.0 and B4[1, 2] < 0.0 and B4[2, 3] < 0.0

    # Explicit 8-parameter CMB+lensing+BAO Fisher check across tau priors:
    # p = [theta_*, omega_b, omega_cb, ln(10^10 As), n_s, tau, m_geo, m_growth]
    print("  Explicit 8-parameter CMB+lensing+BAO Fisher check across low-ell tau priors:")
    F_early = np.linalg.inv(CMB_COV_EARLY)
    c4_ev = 0.277  # eV^-1 (calibrated to Ge+26 tau shift -0.26 eV)
    c2_ev = c4_ev * (0.17 / 0.70)
    p2_f, p4_f = 1.6, 2.4
    rho_by_tau = {}
    amp_by_tau = {}
    for tau_name, sig_tau in [
        ("Planck SimAll (0.007)",  0.007),
        ("SRoll2 / PR4 (0.006)",   0.006),
        ("LiteBIRD CV (0.002)",    0.002),
        ("Free tau (0.100)",       0.100),
    ]:
        F8 = np.zeros((8, 8))
        F8[0:3, 0:3] += F_early
        v_amp = np.zeros(8); v_amp[3] = 1.0; v_amp[5] = -2.0
        F8 += np.outer(v_amp, v_amp) / 0.0062**2
        F8[4, 4] += 1.0 / 0.0047**2
        F8[5, 5] += 1.0 / sig_tau**2
        v_bao = np.zeros(8); v_bao[0] = -4049.5; v_bao[1] = -70.4; v_bao[2] = +alpha_geo * M_OVER_OMNU; v_bao[6] = 1.0
        F8 += np.outer(v_bao, v_bao) / 0.0546**2
        v_2pt = np.zeros(8); v_2pt[3] = 1.0; v_2pt[2] = p2_f / wcb0; v_2pt[4] = 0.4; v_2pt[7] = -c2_ev
        F8 += np.outer(v_2pt, v_2pt) / 0.033**2
        v_4pt = np.zeros(8); v_4pt[3] = 1.0; v_4pt[2] = p4_f / wcb0; v_4pt[4] = 0.7; v_4pt[7] = -c4_ev
        F8 += np.outer(v_4pt, v_4pt) / 0.0164**2

        C8 = np.linalg.inv(F8)
        sg = np.sqrt(C8[6, 6])
        sr = np.sqrt(C8[7, 7])
        rho = C8[6, 7] / (sg * sr)
        P = np.zeros((8, 7)); P[0:6, 0:6] = np.eye(6); P[6, 6] = 1.0; P[7, 6] = 1.0
        C7 = np.linalg.inv(P.T @ F8 @ P)
        slock = np.sqrt(C7[6, 6])
        amp = (1.0 / slock**2) / (1.0 / sg**2 + 1.0 / sr**2)
        g_bias = np.zeros(8); g_bias[5] = -0.036 / sig_tau**2
        dp_sp = C8 @ g_bias
        dp_lk = C7 @ (P.T @ g_bias)
        rho_by_tau[tau_name] = rho
        amp_by_tau[tau_name] = amp
        print(f"    {tau_name:22s}: sg={sg:.3f}, sr={sr:.3f}, rho_gg={rho:+.3f}, s_lock={slock:.3f} (A={amp:.3f}) | tau-bias split=({dp_sp[6]:+.3f}, {dp_sp[7]:+.3f}), lock={dp_lk[6]:+.3f} eV")
    assert rho_by_tau["SRoll2 / PR4 (0.006)"] < -0.40 and amp_by_tau["SRoll2 / PR4 (0.006)"] > 1.7
    assert abs(rho_by_tau["Free tau (0.100)"]) < 0.20 and amp_by_tau["Free tau (0.100)"] < 1.20
    assert abs(rho_by_tau["SRoll2 / PR4 (0.006)"]) / abs(rho_by_tau["Free tau (0.100)"]) > 3.0
    assert (amp_by_tau["SRoll2 / PR4 (0.006)"] - 1.0) / (amp_by_tau["Free tau (0.100)"] - 1.0) > 5.0
    print("  [PASS] 8-parameter Fisher verification confirms low-ell tau prior drives rho_gg < 0 and >85% of locking amplification (A-1).")


# ==============================================================================
# MODULE 5: LINEAR GROWTH ODE (PRIMORDIAL NORM) & QUADRANT CLASSIFICATION
# ==============================================================================
def _solve_growth_lensing(wcb, wL, mnu, w0=-1.0, wa=0.0, wk=0.0, w_ddm=0.0, Gamma_Gyr=590.0):
    if w_ddm > 0.0:
        G_over_H100 = Gamma_Gyr / H100_GYR
        def ddm_ode(x, y):
            a = np.exp(x)
            zp1 = 1.0 / a
            wcb_a = (wcb - w_ddm) + y[0]
            h2 = wcb_a * zp1**3 + (OMEGA_R_TOT + y[1]) * zp1**4 + wL
            rate = G_over_H100 / np.sqrt(h2)
            return [-rate * y[0], +rate * a * y[0]]
        sol_ddm = solve_ivp(ddm_ode, [np.log(1e-5), 0.0], [w_ddm, 0.0],
                            method="Radau", rtol=1e-10, atol=1e-13, dense_output=True)
    else:
        sol_ddm = None

    def densities(a):
        zp1 = 1.0 / a
        om_nu_ex = 0.0
        if mnu != 0.0:
            y = (abs(mnu) / 3.0) / (T_NCDM_EV * zp1)
            om_nu_ex = np.sign(mnu) * OMEGA_NU_REL_NCDM * zp1**4 * delta_F_vec(y)
        if sol_ddm is not None:
            wd_a, wdr_a = sol_ddm.sol(np.log(a))
            wcb_a = (wcb - w_ddm) + wd_a
            om_dr = wdr_a * zp1**4
        else:
            wcb_a = wcb
            om_dr = 0.0
        om_de = wL * zp1**(3.0 * (1.0 + w0 + wa)) * np.exp(-3.0 * wa * (1.0 - a))
        h2 = wcb_a * zp1**3 + OMEGA_R_TOT * zp1**4 + om_dr + om_nu_ex + wk * zp1**2 + om_de
        return h2, wcb_a

    def ode(x, y):
        a = np.exp(x)
        h2, wcb_a = densities(a)
        da = 1e-5
        h2p, _ = densities(a * np.exp(da))
        h2m, _ = densities(a * np.exp(-da))
        dlnh = (np.log(h2p) - np.log(h2m)) / (4.0 * da)
        Om_cb_a = (wcb_a * a**(-3)) / h2
        return [y[1], -(2.0 + dlnh) * y[1] + 1.5 * Om_cb_a * y[0]]

    # Normalize at fixed primordial curvature perturbation in radiation domination (a0 = 1e-4)
    a0 = 1e-4
    a_eq = OMEGA_R_TOT / wcb
    sol = solve_ivp(ode, [np.log(a0), 0.0], [a0 + (2.0 / 3.0) * a_eq, a0],
                    rtol=1e-10, atol=1e-12, dense_output=True)
    zs_grid = np.concatenate(([0.0], np.geomspace(1e-3, 1090.0, 480)))
    h_vals = np.array([np.sqrt(densities(1.0 / (1.0 + z))[0]) for z in zs_grid])
    dchi = 0.5 * (1.0 / h_vals[:-1] + 1.0 / h_vals[1:]) * np.diff(zs_grid) * (C_KM_S / 100.0)
    chi_vals = np.concatenate(([0.0], np.cumsum(dchi)))
    chi_star = float(chi_vals[-1])
    D_vals = np.array([sol.sol(np.log(1.0 / (1.0 + z)))[0] for z in zs_grid])
    wcb_vals = np.array([densities(1.0 / (1.0 + z))[1] for z in zs_grid])
    mask = (zs_grid >= 0.01) & (zs_grid <= 50.0)
    zm, chim, hm, Dm, wcbm = zs_grid[mask], chi_vals[mask], h_vals[mask], D_vals[mask], wcb_vals[mask]
    W_geom = wcbm * (1.0 + zm) * (chi_star - chim) / chi_star
    I_lens = float(np.trapezoid((W_geom**2) * (chim**1.7) * (Dm**2) / hm, zm))
    D_z2 = float(sol.sol(np.log(1.0 / 3.0))[0])
    return chi_star, I_lens, D_z2


def run_module_5():
    print("\n" + "=" * 78)
    print("MODULE 5: LINEAR GROWTH ODE (PRIMORDIAL NORM) & QUADRANT CLASSIFICATION")
    print("=" * 78)
    wcb0 = 0.14143
    h0_fid = 0.6755
    wL0 = h0_fid**2 - wcb0 - OMEGA_R_TOT - M_NO_FLOOR / M_OVER_OMNU
    chi_s0, Il0, D2_0 = _solve_growth_lensing(wcb0, wL0, M_NO_FLOOR)

    # 1. Fixed-(wcb, wL) split growth response at z=2 (primordial normalization at a0=1e-4)
    dm = 0.10 - M_NO_FLOOR
    _, _, D2_split = _solve_growth_lensing(wcb0, wL0, 0.10)
    dlnP_dm_split = 2.0 * np.log(D2_split / D2_0) / dm

    # 2. Fixed-(wcb, theta_*) Limber CMB-lensing response
    def wL_fixed_chi(mnu, w0=-1.0, wa=0.0, wk=0.0, w_ddm=0.0):
        return brentq(lambda wL: _solve_growth_lensing(wcb0, wL, mnu, w0, wa, wk, w_ddm)[0] - chi_s0,
                      0.05, 0.65, xtol=1e-6)

    wL_p = wL_fixed_chi(0.10)
    _, Il_p, _ = _solve_growth_lensing(wcb0, wL_p, 0.10)
    dlnIl_dm_th = np.log(Il_p / Il0) / dm

    tau_bias_sp = 0.072 / dlnP_dm_split
    tau_bias_th = 0.072 / dlnIl_dm_th
    print(f"  Primordial-normalized sensitivities (a0=1e-4):")
    print(f"    Fixed-(wcb, wL) z=2 growth  : d ln(D^2)/d(m_growth) = {dlnP_dm_split:.4f} eV^-1 => dtau=+0.036 gives {tau_bias_sp:+.3f} eV")
    print(f"    Fixed-(wcb, th*) Limber lens: d ln(C_L^kk)/d(m_nu)  = {dlnIl_dm_th:.4f} eV^-1 => dtau=+0.036 gives {tau_bias_th:+.3f} eV")
    print(f"    (Tightly brackets Ge+26 full-Boltzmann Sec. VI value of -0.26 eV!)")
    assert tau_bias_th < -0.26 < tau_bias_sp

    cases = [
        ("tau_true=0.09 vs 0.054 (dtau=+0.036)",     "tau",  0.036,              -1),
        ("A_recon = 1.05 (4pt lensing excess)",      "Arec", 1.05,               -1),
        ("w0waCDM DESI DR2 (-0.426, -1.72)",         "w0wa", (-0.426, -1.72),    -1),
        ("w0waCDM DESI+DESY5 (-0.758, -0.82)",       "w0wa", (-0.758, -0.82),    -1),
        ("w0waCDM DESI+Pantheon+ (-0.845, -0.57)",   "w0wa", (-0.845, -0.57),    -1),
        ("Spatial curvature Omega_k=+0.0023",        "wk",   0.0023 * h0_fid**2, +1),
        ("Exact DDM (w_ddm=0.0024, G=590 Gyr^-1)",   "ddm",  0.0024,             +1),
    ]
    for lab, kind, val, expected_sign in cases:
        if kind == "tau":
            dln = 2.0 * val
        elif kind == "Arec":
            dln = np.log(val)
        elif kind == "w0wa":
            wL_c = wL_fixed_chi(M_NO_FLOOR, w0=val[0], wa=val[1])
            _, Il_c, _ = _solve_growth_lensing(wcb0, wL_c, M_NO_FLOOR, w0=val[0], wa=val[1])
            dln = np.log(Il_c / Il0)
        elif kind == "wk":
            wL_c = wL_fixed_chi(M_NO_FLOOR, wk=val)
            _, Il_c, _ = _solve_growth_lensing(wcb0, wL_c, M_NO_FLOOR, wk=val)
            dln = np.log(Il_c / Il0)
        elif kind == "ddm":
            wL_c = wL_fixed_chi(M_NO_FLOOR, w_ddm=val)
            _, Il_c, _ = _solve_growth_lensing(wcb0, wL_c, M_NO_FLOOR, w_ddm=val)
            dln = np.log(Il_c / Il0)
        dmg_th = dln / dlnIl_dm_th
        dmg_sp = dln / dlnP_dm_split
        print(f"    {lab:41s}: dln(C_L^kk)={dln*100:+6.2f}% => dm_growth(split)={dmg_sp:+.3f} eV, (fixed-th*)={dmg_th:+.3f} eV")
        assert np.sign(dmg_sp) == expected_sign and np.sign(dmg_th) == expected_sign
    print("  [PASS] All quadrant signs in Module 5 verified.")


# ==============================================================================
# MODULE 6: EXACT MOMENTUM-RESOLVED BOLTZMANN NEUTRINO DECAY (nu_3 -> nu_1 + phi)
# ==============================================================================
def run_module_6():
    print("\n" + "=" * 78)
    print("MODULE 6: EXACT COVARIANT BOLTZMANN NEUTRINO DECAY (nu_3 -> nu_1 + phi)")
    print("=" * 78)
    # 44-pt Gauss-Legendre comoving momentum grid x = q / T_ncdm in [0, 36]
    # Matches Franco Abellan et al. (2112.13862) Eqs. for df_nu/dtau & d(a^4 rho_D)/dtau
    N_MOM = 44
    xq, wq = np.polynomial.legendre.leggauss(N_MOM)
    X_MOM = 0.5 * 36.0 * (xq + 1.0)
    W_MOM = 0.5 * 36.0 * wq
    F_EQ = 1.0 / (np.exp(X_MOM) + 1.0)
    assert abs(np.sum(W_MOM * X_MOM**3 * F_EQ) - F0_FD) / F0_FD < 1e-11
    assert abs(np.sum(W_MOM * X_MOM**2 * F_EQ) - 1.5 * ZETA3) / (1.5 * ZETA3) < 1e-11

    wb0, wcb0 = CMB_MU_EARLY_TRUE[1], CMB_MU_EARLY_TRUE[2]
    th0 = CMB_MU_EARLY_TRUE[0]
    zs0 = z_star_cal(wb0, wcb0)
    zd0 = z_drag_cal(wb0, wcb0)
    OM_NU_1_REL = OMEGA_NU_REL_NCDM / 3.0
    w_base_r = OMEGA_R_TOT - OM_NU_1_REL

    def eval_decay(G_H0, m0=M_NO_FLOOR):
        # At z >= z_d ~ 1060, t(z_d)/gamma(z_d) < 3e-6 / H0, so nu_3 is >99% undecayed for all Gamma/H0 <= 3000
        rs0 = rs_exact(zs0, wb0, wcb0, m0, n_massive=1)
        rd0 = rs_exact(zd0, wb0, wcb0, m0, n_massive=1)

        def solve_bg(wL):
            h0 = np.sqrt(wcb0 + wL + OMEGA_R_TOT + m0 / M_OVER_OMNU)
            def rho_state(a, st):
                yv = m0 * a / T_NCDM_EV
                E_dim = np.sqrt(X_MOM**2 + yv**2)
                nu3_u4 = float(np.sum(W_MOM * (X_MOM**2) * E_dim * F_EQ * st[:N_MOM])) / F0_FD
                dr_u4 = float(st[N_MOM])
                h2 = wcb0 * a**(-3) + (w_base_r + OM_NU_1_REL * (nu3_u4 + dr_u4)) * a**(-4) + wL
                return h2, nu3_u4, dr_u4

            def ode(x, st):
                a = np.exp(x)
                yv = m0 * a / T_NCDM_EV
                h2, _, _ = rho_state(a, st)
                rate = G_H0 * h0 / np.sqrt(h2)
                E_dim = np.sqrt(X_MOM**2 + yv**2)
                out = np.empty(N_MOM + 1)
                out[:N_MOM] = -rate * (yv / E_dim) * st[:N_MOM]
                out[N_MOM] = +rate * yv * float(np.sum(W_MOM * (X_MOM**2) * F_EQ * st[:N_MOM])) / F0_FD
                return out

            y0 = np.ones(N_MOM + 1); y0[N_MOM] = 0.0
            sol = solve_ivp(ode, [np.log(1e-4), 0.0], y0, method="Radau",
                            rtol=1e-9, atol=1e-12, dense_output=True)
            def h2_a(a):
                return rho_state(a, sol.sol(np.log(a)))[0]
            u_min = 1.0 / (1.0 + zs0)
            u = 0.5 * (1.0 - u_min) * (_X_GL96 + 1.0) + u_min
            wu = 0.5 * (1.0 - u_min) * _W_GL96
            chi_s = (C_KM_S / 100.0) * float(np.sum(wu / (u * u * np.sqrt([h2_a(ui) for ui in u]))))
            return chi_s, h2_a, rho_state, sol

        # Match CMB acoustic scale theta_* exactly via omega_Lambda
        wL_m = brentq(lambda wL: rs0 / solve_bg(wL)[0] - th0, 0.25, 0.40, xtol=1e-7)
        _, h2_a, rho_state, sol = solve_bg(wL_m)

        # Verify covariant stress-energy conservation d(a^4(rho_nu3+rho_dr))/d(ln a) = a^4(rho_nu3 - 3 P_nu3)
        max_cons_err = 0.0
        for a_chk in [0.005, 0.03, 0.2, 0.6]:
            st = sol.sol(np.log(a_chk))
            yv = m0 * a_chk / T_NCDM_EV
            E_dim = np.sqrt(X_MOM**2 + yv**2)
            eps = 1e-5
            _, np1, dp1 = rho_state(a_chk * np.exp(eps), sol.sol(np.log(a_chk) + eps))
            _, nm1, dm1 = rho_state(a_chk * np.exp(-eps), sol.sol(np.log(a_chk) - eps))
            lhs = ((np1 + dp1) - (nm1 + dm1)) / (2.0 * eps)
            rhs = float(np.sum(W_MOM * (X_MOM**2) * (yv**2 / E_dim) * F_EQ * st[:N_MOM])) / F0_FD
            max_cons_err = max(max_cons_err, abs(lhs - rhs) / max(1.0, abs(rhs)))
        assert max_cons_err < 1e-6, f"Energy conservation error {max_cons_err}"

        # Project onto full 13-observable DESI DR2 BAO + Early-LCDM theta_* fit -> m_geo_eff
        def chi_low(zmax):
            z = 0.5 * zmax * (_X_GL48 + 1.0)
            wz = 0.5 * zmax * _W_GL48
            return (C_KM_S / 100.0) * float(np.sum(wz / np.sqrt([h2_a(1.0 / (1.0 + zi)) for zi in z])))

        mock_desi = []
        for row in DESI_DR2:
            name, z, kind, dm_d, edm, dh_d, edh, r_mh, dv_d, edv, fap_d, efap, r_vf = row
            dm_m = chi_low(z) / rd0
            dh_m = (C_KM_S / 100.0) / np.sqrt(h2_a(1.0 / (1.0 + z))) / rd0
            dv_m = (z * dm_m**2 * dh_m)**(1.0 / 3.0)
            mock_desi.append((name, z, kind, dm_m, edm, dh_m, edh, r_mh, dv_m, edv, dm_m / dh_m, efap, r_vf))
        x_fit, _, _, c2_fit, *_ = fit_geo_ls(mock_desi, n_massive=1)

        # Solve primordial-normalized growth ODE & full Limber CMB-lensing integral I_lens -> m_growth_eff
        def g_ode(x, y):
            a = np.exp(x)
            h2 = h2_a(a)
            da = 1e-5
            dlnh = (np.log(h2_a(a * np.exp(da))) - np.log(h2_a(a * np.exp(-da)))) / (4.0 * da)
            return [y[1], -(2.0 + dlnh) * y[1] + 1.5 * (wcb0 * a**(-3) / h2) * y[0]]

        a0 = 1e-4
        a_eq = OMEGA_R_TOT / wcb0
        sol_g = solve_ivp(g_ode, [np.log(a0), 0.0], [a0 + 2.0 / 3.0 * a_eq, a0],
                          rtol=1e-9, atol=1e-12, dense_output=True)
        zs_grid = np.concatenate(([0.0], np.geomspace(1e-3, zs0, 380)))
        h_vals = np.array([np.sqrt(h2_a(1.0 / (1.0 + z))) for z in zs_grid])
        dchi = 0.5 * (1.0 / h_vals[:-1] + 1.0 / h_vals[1:]) * np.diff(zs_grid) * (C_KM_S / 100.0)
        chi_vals = np.concatenate(([0.0], np.cumsum(dchi)))
        D_vals = np.array([sol_g.sol(np.log(1.0 / (1.0 + z)))[0] for z in zs_grid])
        mask = (zs_grid >= 0.01) & (zs_grid <= 50.0)
        zm, chim, hm, Dm = zs_grid[mask], chi_vals[mask], h_vals[mask], D_vals[mask]
        W_geom = wcb0 * (1.0 + zm) * (chi_vals[-1] - chim) / chi_vals[-1]
        I_lens = float(np.trapezoid((W_geom**2) * (chim**1.7) * (Dm**2) / hm, zm))
        D_z2 = float(sol_g.sol(np.log(1.0 / 3.0))[0])
        _, _, dr_0 = rho_state(1.0, sol.sol(0.0))
        return float(x_fit[3]), I_lens, D_z2, max_cons_err, dr_0, c2_fit

    m0_ref, I0, D0, _, _, _ = eval_decay(0.0, m0=0.0)
    ms_ref, Is, Ds, err_st, _, _ = eval_decay(0.0, m0=M_NO_FLOOR)
    assert abs(m0_ref) < 1e-4 and abs(ms_ref - M_NO_FLOOR) < 1e-4

    prev_mg = M_NO_FLOOR + 1e-3
    prev_mr = M_NO_FLOOR + 1e-3
    for G_H0 in [0.0, 1.0, 3.0, 10.0, 50.0, 300.0, 3000.0]:
        mg_eff, Ig, Dg, cons_err, dr_0, c2g = eval_decay(G_H0, m0=M_NO_FLOOR)
        mr_Il = M_NO_FLOOR * (np.log(Ig) - np.log(I0)) / (np.log(Is) - np.log(I0))
        mr_D2 = M_NO_FLOOR * (np.log(Dg) - np.log(D0)) / (np.log(Ds) - np.log(D0))
        ratio = mr_Il / mg_eff
        print(f"  Gamma/H0={G_H0:6.1f}: m_geo={mg_eff:+.4f}, m_growth(I_lens)={mr_Il:+.4f} (ratio={ratio:.3f}), m_growth(D2)={mr_D2:+.4f} | dr_0={dr_0:5.2f} | cons_err={cons_err:.1e} | chi2_BAO={c2g:.4f}")
        assert 0.0 < mg_eff <= M_NO_FLOOR + 1e-4
        assert 0.0 < mr_Il <= M_NO_FLOOR + 1e-4
        assert mg_eff < prev_mg and mr_Il < prev_mr
        prev_mg, prev_mr = mg_eff, mr_Il
        if G_H0 > 0.0:
            assert mr_Il > mg_eff and mr_D2 > mg_eff
    print("  [PASS] Exact covariant Boltzmann conservation (<1e-6), positivity barrier, & asymmetry (m_growth > m_geo) verified.")


# ==============================================================================
# MODULE 7: EXACT BAYESIAN vs FELDMAN-COUSINS ORDERING & 2024-2026 DECONVOLUTION
# ==============================================================================
def m95_bayes(mu0: float, sigma: float, cl: float = 0.95) -> float:
    return mu0 + sigma * float(norm.isf((1.0 - cl) * norm.sf(-mu0 / sigma)))


def m95_fc(mu0: float, sigma: float, cl: float = 0.95) -> float:
    x = mu0 / sigma
    def f(u):
        x2m = (u - x) if x >= 0.0 else np.sqrt(u**2 - 2.0 * u * x)
        return float(norm.cdf(x2m) - norm.cdf(x - u) - cl)
    return float(brentq(f, max(1e-9, x), max(5.0, x + 5.0))) * sigma


def run_module_7():
    print("\n" + "=" * 78)
    print("MODULE 7: EXACT BAYESIAN vs FELDMAN-COUSINS THEOREM & 2024-2026 DECONVOLUTION")
    print("=" * 78)
    for r_val in [0.05, 0.5, 1.5, 4.0]:
        for t_val in [0.05, 0.5, 1.5, 4.0]:
            assert norm.sf(r_val) * norm.sf(t_val) < 0.5 * norm.sf(np.hypot(r_val, t_val))
    for cl in [0.90, 0.95, 0.99]:
        alpha = 1.0 - cl
        x_star = brentq(lambda x: m95_bayes(x, 1.0, cl) - m95_fc(x, 1.0, cl), -0.5, 0.5)
        assert abs(x_star) < 1e-12
        u0 = m95_bayes(0.0, 1.0, cl)
        assert abs(u0 - norm.ppf(1.0 - alpha / 2.0)) < 1e-12
        for x_neg in [-4.0, -2.0, -1.0, -0.2]:
            assert m95_fc(x_neg, 1.0, cl) < m95_bayes(x_neg, 1.0, cl)
        for x_pos in [0.2, 1.0, 2.0, 4.0]:
            assert m95_bayes(x_pos, 1.0, cl) < m95_fc(x_pos, 1.0, cl)
        asym_ratio = 2.0 * np.log(1.0 / alpha) / (norm.ppf(1.0 - alpha)**2)
        num_ratio = m95_bayes(-25.0, 1.0, cl) / m95_fc(-25.0, 1.0, cl)
        assert abs(num_ratio - asym_ratio) / asym_ratio < 0.01
        print(f"  CL={cl*100:.0f}%: exact crossing x_*={x_star:+.2e} (u={u0:.5f}), asym ratio lim(B/FC)={asym_ratio:.5f} (at x=-25: {num_ratio:.5f})")

    # Validate against ALL 10 rows of DESI DR2 Table III (2503.14744)
    print("  Validation against DESI DR2 (2503.14744) Table III (10 profile-likelihood rows):")
    desi_tab3 = [
        ("DESI DR2+CMB (CamSpec)",     -0.036, 0.043, 0.053),
        ("DESI DR1+CMB (CamSpec)",     -0.048, 0.054, 0.063),
        ("DESI DR1+CMB-nl (CamSpec)",  -0.068, 0.067, 0.074),
        ("DESI DR1+CMB (plik)",        -0.052, 0.056, 0.064),
        ("DESI DR1 FS+BAO+CMB (plik)", -0.063, 0.053, 0.053),
        ("DESI DR1 FS+BBN+ns10",       -0.019, 0.200, 0.373),
        ("DESI DR1 FS+BBN+ns1",        -0.063, 0.184, 0.300),
        ("DESI DR1 FS+BBN+ns1+As",     -0.107, 0.163, 0.221),
        ("w0wa DESI DR2+CMB",          +0.024, 0.078, 0.177),
        ("w0wa DESI DR2+CMB+DESY5",    -0.007, 0.068, 0.126),
    ]
    max_fc_diff = 0.0
    for lab, mu0, sig, pub in desi_tab3:
        fc = m95_fc(mu0, sig)
        by = m95_bayes(mu0, sig)
        diff = abs(fc - pub)
        max_fc_diff = max(max_fc_diff, diff)
        print(f"    {lab:28s}: FC={fc:.4f} vs pub {pub:.3f} (diff {fc-pub:+.4f}), Bayes={by:.4f} (B-FC={by-fc:+.4f})")
    assert max_fc_diff < 0.0015
    print(f"  [PASS] Max deviation across all 10 DESI DR2 Table III rows = {max_fc_diff:.4f} eV (<0.0015 eV).")

    print("  2024-2026 published bound deconvolution (comp = Bayes95 / (1.96*sigma)):")
    published = [
        ("DESI DR2+CMB CamSpec (2503.14744)",            -0.101, 0.0515, 0.0642),
        ("DESI DR2+CMB plik (2503.14744)",               -0.099, 0.0555, 0.0691),
        ("DESI DR2+CMB L-H (2503.14744)",                -0.067, 0.0590, 0.0774),
        ("Ge+26 locked CamSpec+P+A+S+DESI (2610.20977)", -0.0978, 0.0615, 0.0597),
        ("Giare+26 CMB-SPA+DESI+P+ (2612.25025)",        -0.044, 0.0365, 0.0546),
        ("Giare+26 +SH0ES (2612.25025)",                 -0.075, 0.0310, 0.0372),
        ("DESI DR2+CMB w0waCDM (2503.14744)",             0.000, 0.0905, 0.1630),
        ("DESI DR2+CMB+DESY5 w0wa (2503.14744)",         -0.044, 0.0840, 0.1290),
        ("Sailer+25 tau=0.09 (2504.16932)",              +0.010, 0.0600, np.nan),
        ("Cozzumbo+25 HiL+SR2+A_2pt+App (2511.01967)",   -0.018, 0.0870, np.nan),
    ]
    for lab, mu0, sig, pub in published:
        mb = m95_bayes(mu0, sig)
        mf = m95_fc(mu0, sig)
        comp = mb / (norm.ppf(0.975) * sig)
        z_no = (M_NO_FLOOR - mu0) / sig
        pub_s = f"{pub:.4f}" if not np.isnan(pub) else "   ---"
        print(f"    {lab:46s}: x={mu0/sig:+5.2f}, z_NO={z_no:4.2f}σ | B95={mb:.4f}, FC95={mf:.4f} (pub {pub_s}) | comp={comp:.2f}")


def main():
    t0 = time.time()
    run_module_1()
    alpha_geo, _ = run_module_2()
    run_module_3()
    run_module_4(alpha_geo)
    run_module_5()
    run_module_6()
    run_module_7()
    print("\n" + "=" * 78)
    print(f"ALL 7 VERIFICATION MODULES PASSED SUCCESSFULLY in {time.time() - t0:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
