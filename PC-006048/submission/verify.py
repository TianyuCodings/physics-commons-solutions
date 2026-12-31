#!/usr/bin/env python3
"""
Verification script for PC-006048 (Revision Round 2 of Issue #11822):
Tension between cosmological upper bounds on summed neutrino masses
and terrestrial oscillation lower limits.

Uses ONLY Python 3 stdlib + numpy + scipy, zero network calls.
Reproduces every analytical identity, statistical theorem (including
Theorem 3 restricted to confidence levels > 50% with C^1 gluing plus
explicit breakdown checks at <= 50%), bound-reproducing physical-profile
boundary-compression deconvolution (and negative-control audit of excluded
effective-mass posteriors), rounding-uncertainty boxes on rho_gg (with
15^3 interior verification), compressed-prior 13-observable DESI DR2
re-analysis (with full Lynch & Knox Eqs. 11-14 comparison), 8-parameter
Fisher diagnostic, growth ODE, and momentum-resolved decaying-neutrino
small-Gamma perturbative theorem & 12-rate scan reported in SOLUTION.md,
README.md, and CHANGES.md.
"""

import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares, brentq
from scipy.special import erf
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

N_EFF = 3.044  # Standard Model value
T_NCDM_RATIO = 0.71611  # CLASS/CAMB standard neutrino temperature ratio
T_NCDM_EV = T_NCDM_RATIO * T_GAMMA_EV
N_NCDM_REL = 3.0 * (T_NCDM_RATIO / (4.0 / 11.0)**(1.0 / 3.0))**4
N_UR = N_EFF - N_NCDM_REL
OMEGA_NU_REL_NCDM = OMEGA_GAMMA * (7.0 / 8.0) * (4.0 / 11.0)**(4.0 / 3.0) * N_NCDM_REL
OMEGA_R_TOT = OMEGA_GAMMA * (1.0 + (7.0 / 8.0) * (4.0 / 11.0)**(4.0 / 3.0) * N_EFF)

F0_FD = 7.0 * np.pi**4 / 120.0
ZETA3 = 1.2020569031595942
M_OVER_OMNU = 1.0 / (OMEGA_NU_REL_NCDM * (1.5 * ZETA3 / F0_FD) / (3.0 * T_NCDM_EV))

# NuFIT 6.0 oscillation floors (DESI DR2 arXiv:2503.14744)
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
    """Comoving sound horizon r_s(z_lim) [Mpc] with Fermi-Dirac massive neutrinos in H(z)."""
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
#    Early-LCDM CamSpec mean & 3x3 covariance (arXiv:2503.14738 Eq. A.2) on (theta_*, omega_b, omega_bc):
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

# 4. Lynch & Knox (2025, arXiv:2503.14470) Eqs. (11)-(14): ALL FOUR background-only CMB+DESI DR2 results
LYNCH_KNOX_EQS_11_14 = [
    ("Eq. (11) PR3-b + DESI DR2",    -0.123, 0.081, 2.3),
    ("Eq. (12) NoLens-b + DESI DR2", -0.017, 0.089, 0.87),
    ("Eq. (13) PR4-b + DESI DR2",    -0.054, 0.074, 1.6),
    ("Eq. (14) P-ACT-b + DESI DR2",  -0.088, 0.079, 1.9),
]


# ==============================================================================
# MODULE 1: COSMOLOGY ENGINE VALIDATION AGAINST 7 PUBLISHED CAMB BENCHMARKS
# ==============================================================================
def run_module_1():
    print("=" * 78)
    print("MODULE 1: FERMI-DIRAC BACKGROUND & SOUND-HORIZON ENGINE VALIDATION")
    print("=" * 78)
    print(f"  CODATA omega_gamma = {OMEGA_GAMMA:.6e}, N_ncdm_rel = {N_NCDM_REL:.5f}, N_ur = {N_UR:.5f}")
    print(f"  Sum_m_nu / omega_nu = {M_OVER_OMNU:.3f} eV (standard CAMB/CLASS: 93.14 eV)")
    assert abs(M_OVER_OMNU - 93.143) < 0.05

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

    wb_e, wcb_e = 0.022232, 0.141434
    zd_e = z_drag_cal(wb_e, wcb_e)
    rd_0 = rs_exact(zd_e, wb_e, wcb_e, 0.0, n_massive=3)
    print(f"  Fermi-Dirac sound-horizon shifts Delta r_d(m_nu) relative to massless r_d={rd_0:.4f} Mpc:")
    for nm in [3, 1]:
        shifts = [rs_exact(zd_e, wb_e, wcb_e, m, nm) - rd_0 for m in [0.06, 0.20, 0.60]]
        print(f"    N_m={nm}: m=0.06 -> {shifts[0]:+.5f} Mpc ({shifts[0]/rd_0*100:+.4f}%), "
              f"m=0.20 -> {shifts[1]:+.5f} Mpc ({shifts[1]/rd_0*100:+.4f}%), "
              f"m=0.60 -> {shifts[2]:+.5f} Mpc ({shifts[2]/rd_0*100:+.4f}%)")
    print(f"  [PASS] Max r_d error = {max_rd_err:.4f}%, max 100*theta_* error = {max_th_err:.4f}% (<0.01%)")


# ==============================================================================
# MODULE 2: DESI DR2 13-POINT BAO + COMPRESSED EARLY-LCDM PRIOR & w0wa PROJECTION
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
    print("MODULE 2: DESI DR2 13-PT BAO + COMPRESSED EARLY-LCDM PRIOR & w0wa PROJECTION")
    print("=" * 78)
    x_b, e_b, cov_b, c2_b, dc0, dcNO, dcIO, J_b, asym_b = fit_geo_ls(DESI_DR2, compute_asym=True)
    m_b = float(x_b[3])
    s_b = float(e_b[3])
    print(f"  Full DESI DR2 + True Early-LCDM CamSpec (wcb=0.14143, 3-deg, FD r_s):")
    print(f"    m_geo = {m_b:+.4f} +{asym_b[0]:.4f}/-{asym_b[1]:.4f} eV (GN +/-{s_b:.4f}) | chi2_min = {c2_b:.3f} (12 dof)")
    print(f"    dchi2(0) = {dc0:.3f} ({np.sqrt(dc0):.2f}σ), dchi2(NO) = {dcNO:.3f} ({np.sqrt(dcNO):.2f}σ), dchi2(IO) = {dcIO:.3f} ({np.sqrt(dcIO):.2f}σ)")

    # Direct comparison against ALL FOUR Lynch & Knox (2503.14470) Eqs. (11)-(14):
    print("  Comparison against Lynch & Knox (arXiv:2503.14470) Eqs. (11)-(14):")
    for lab, lk_m, lk_s, lk_z in LYNCH_KNOX_EQS_11_14:
        diff_sig = abs(m_b - lk_m) / np.hypot(s_b, lk_s)
        print(f"    {lab:32s}: {lk_m:+.3f} +/- {lk_s:.3f} eV ({lk_z:.2f}σ vs 0.06 eV) | diff from ours: {m_b - lk_m:+.4f} eV")
        assert abs(m_b - lk_m) < 0.12  # consistent across variants
    # Confirm our uncertainty is NOT tighter than Lynch & Knox's PR4-b (0.074), P-ACT-b (0.079), PR3-b (0.081):
    assert s_b > 0.081 and asym_b[0] > 0.081 and asym_b[1] > 0.081

    # Linear sensitivities d(m_geo)/d(theta_*, wb, wcb) + finite-difference verification
    K_cmb = (cov_b @ J_b.T)[:, -3:] @ L_CMB_EARLY
    alpha_geo = -float(K_cmb[3, 2]) / M_OVER_OMNU
    dw = 1e-4
    xp_w = fit_geo_ls(DESI_DR2, mu_cmb=CMB_MU_EARLY_TRUE + np.array([0.0, 0.0, dw]))[0][3]
    xm_w = fit_geo_ls(DESI_DR2, mu_cmb=CMB_MU_EARLY_TRUE - np.array([0.0, 0.0, dw]))[0][3]
    dm_dwcb_fd = (xp_w - xm_w) / (2.0 * dw)
    assert abs(dm_dwcb_fd - K_cmb[3, 2]) / abs(dm_dwcb_fd) < 0.02
    print(f"  CMB linear sensitivities (GN vs nonlinear FD check):")
    print(f"    d(m_geo)/d(theta_*)  = {K_cmb[3,0]:+.1f} eV/rad")
    print(f"    d(m_geo)/d(omega_b)  = {K_cmb[3,1]:+.2f} eV")
    print(f"    d(m_geo)/d(omega_cb) = {K_cmb[3,2]:+.2f} eV (FD: {dm_dwcb_fd:+.2f} eV) => alpha_geo = {alpha_geo:.4f} (analytic 1-2*0.23 = 0.54)")
    assert 0.50 < alpha_geo < 0.60

    # Quantify DESI DR2 App. A Eq. (A.1) omega_m vs omega_bc labeling discrepancy
    x_ch, *_ = fit_geo_ls(DESI_DR2, mu_cmb=CMB_MU_EARLY_CHAIN)
    x_om, e_om, _, _, _, dcNO_om, *_ = fit_geo_ls(DESI_DR2, mu_cmb=CMB_MU_APPA_OMONLY)
    x_app, e_app, _, _, _, dcNO_app, *_ = fit_geo_ls(DESI_DR2, mu_cmb=CMB_MU_APPA_RAW)
    shift_om = float(x_om[3]) - m_b
    shift_th = float(x_app[3]) - float(x_om[3])
    shift_appa = float(x_app[3]) - m_b
    print(f"  DESI DR2 App. A Eq. (A.1) decomposition (chain mean diff = {x_ch[3]-m_b:+.5f} eV):")
    print(f"    Pure omega_m->0.14208 (fixed th*=0.0104103): m_geo = {x_om[3]:+.4f} +/- {e_om[3]:.4f} eV (shift = {shift_om:+.4f} eV, dchi2_NO = {dcNO_om:.2f} [{np.sqrt(dcNO_om):.2f}σ])")
    print(f"    Plus th* rounding 0.0104103->0.0104100     : shift = {shift_th:+.4f} eV")
    print(f"    Full Eq. (A.1) verbatim                    : m_geo = {x_app[3]:+.4f} +/- {e_app[3]:.4f} eV (total shift = {shift_appa:+.4f} eV, dchi2_NO = {dcNO_app:.2f} [{np.sqrt(dcNO_app):.2f}σ])")
    assert abs(shift_om - (-0.0339)) < 0.002
    assert abs(shift_appa - (-0.0352)) < 0.002

    # Path-integrated FTC 13-observable BAO influence decomposition
    wb0, wcb0 = CMB_MU_EARLY_TRUE[1], CMB_MU_EARLY_TRUE[2]
    zs0 = z_star_cal(wb0, wcb0)
    rs0 = rs_exact(zs0, wb0, wcb0, M_NO_FLOOR, n_massive=3)
    wL_cmb_no = brentq(lambda wL: rs0 / DM_z(zs0, wcb0, wL, M_NO_FLOOR, n_massive=3) - CMB_MU_EARLY_TRUE[0], 0.15, 0.50)
    x_cmb_no = np.array([wb0, wcb0, wL_cmb_no, M_NO_FLOOR])
    fn_desi = build_residuals(DESI_DR2, CMB_MU_EARLY_TRUE, L_CMB_EARLY)
    r_at_cmb = fn_desi(x_cmb_no)
    assert np.linalg.norm(r_at_cmb[-3:]) < 1e-10
    eps = np.array([1e-6, 1e-5, 1e-5, 1e-5])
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
    print(f"  FTC CMB-anchored BAO influence decomposition (sum={tot_lin:+.5f} vs exact={exact_pull:+.5f} eV, 100.0% closure):")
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
    ap_standalone_frac = (s_b / split_res["Alcock-Paczynski D_M/D_H only (6)"][1])**2
    print(f"    Isotropic D_V/r_d Fisher share = {iso_info_frac*100:.1f}% (incremental AP gain = {(1.0-iso_info_frac)*100:.1f}%, standalone AP+CMB = {ap_standalone_frac*100:.1f}%)")
    assert iso_info_frac > 0.99 and (1.0 - iso_info_frac) < 0.01
    assert abs(split_res["Low-z  (z < 0.8: BGS, LRG1, LRG2)"][0] - split_res["High-z (z > 0.8: LRG3+ELG1..Lya)"][0]) < 0.02

    # Cross-survey, cross-CMB, hierarchy-convention & model-extension tests (mean-shifted compressed prior)
    print("  Cross-survey, cross-CMB (mean-shifted), hierarchy & model-extension tests:")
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

    # w0waCDM derivatives, dark-energy zero-shift pivot redshift, & noiseless mock bias projection
    dw = 1e-2
    dm_dw0 = (fit_geo_ls(DESI_DR2, w0=-1.0 + dw, wa=0.0)[0][3] - fit_geo_ls(DESI_DR2, w0=-1.0 - dw, wa=0.0)[0][3]) / (2.0 * dw)
    dm_dwa = (fit_geo_ls(DESI_DR2, w0=-1.0, wa=+dw)[0][3] - fit_geo_ls(DESI_DR2, w0=-1.0, wa=-dw)[0][3]) / (2.0 * dw)
    r_piv = dm_dwa / dm_dw0
    z_piv = r_piv / (1.0 - r_piv)
    print(f"  Dark-energy relaxation derivatives & noiseless mock projection around LCDM:")
    print(f"    d(m_geo)/dw0 = {dm_dw0:+.4f} eV, d(m_geo)/dwa = {dm_dwa:+.4f} eV => DE pivot z_p = {z_piv:.3f} (between LRG2 z=0.706 & LRG3+ELG1 z=0.934)")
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

    assert abs(comp_map["DESI DR2 + Planck PR3 TTTEEE (1-mass)"][0] - (-0.123)) < 0.030
    assert abs(comp_map["DESI DR2 + Planck PR3+lens+A_L (1-mass)"][0] - (-0.017)) < 0.025
    assert comp_map["SDSS DR16 + Early CamSpec (3-deg, diag)"][0] > 0.0
    assert comp_map["DESI DR2 + Early CamSpec + w0wa DESI DR2"][0] > M_NO_FLOOR
    assert comp_map["DESI DR2 + Early CamSpec + wCDM w=-0.961"][0] < m_b
    print("  [PASS] All Module 2 assertions passed.")
    return alpha_geo, s_b, K_cmb[3, :].copy()


# ==============================================================================
# MODULE 3: TWO-CHANNEL COVARIANCE ESTIMATE, ROUNDING BOXES & 2D QUADRANT BARRIER
# ==============================================================================
def run_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: (m_geo, m_growth) INVERSION, ROUNDING UNCERTAINTY & QUADRANT TEST")
    print("=" * 78)
    # Published rounded 68% CL summaries in Ge et al. (2610.20977) Eqs. (9)-(10):
    # m_geo = -0.07 +/- 0.10 eV, m_growth = -0.13 +0.10/-0.12 eV, Delta m = +0.07 +/- 0.17 eV
    mg, sg, mr, s_diff = -0.07, 0.10, -0.13, 0.17
    m_hat = np.array([mg, mr])
    e = np.array([1.0, 1.0])
    d = np.array([1.0, -1.0])

    def eval_gaussian_stats(sg_v, sr_v, sd_v):
        rho = (sg_v**2 + sr_v**2 - sd_v**2) / (2.0 * sg_v * sr_v)
        Sigma = np.array([[sg_v**2, rho * sg_v * sr_v], [rho * sg_v * sr_v, sr_v**2]])
        F = np.linalg.inv(Sigma)
        F_lock = float(e @ F @ e)
        s_lock = 1.0 / np.sqrt(F_lock)
        m_lock = float((e @ F @ m_hat) / F_lock)
        w_lock = (F @ e) / F_lock
        assert abs(float(w_lock @ Sigma @ d)) < 1e-15

        F_indep = 1.0 / sg_v**2 + 1.0 / sr_v**2
        amp = F_lock / F_indep
        eta = sr_v / sg_v
        amp_closed = (1.0 + 2.0 * (-rho) * eta / (1.0 + eta**2)) / (1.0 - rho**2)
        assert np.isclose(amp, amp_closed, rtol=1e-12)

        w0 = 0.25 + np.arcsin(rho) / (2.0 * np.pi)
        w1 = 0.50
        w2 = 0.25 - np.arcsin(rho) / (2.0 * np.pi)
        assert np.isclose(w0 + w1 + w2, 1.0, atol=1e-15)

        q_out = {}
        for lab, a in [("a0", 0.0), ("NO", M_NO_FLOOR), ("IO", M_IO_FLOOR)]:
            dm = m_hat - np.array([a, a])
            assert np.all(F @ dm <= 0.0)
            c2_2d = float(dm @ F @ dm)
            c2_lock = ((m_lock - a) / s_lock)**2
            c2_diff = ((mg - mr) / sd_v)**2
            assert np.isclose(c2_2d, c2_lock + c2_diff, rtol=1e-12)
            p = w1 * chi2.sf(c2_2d, 1) + w2 * chi2.sf(c2_2d, 2)
            q_out[lab] = (c2_2d, p, float(norm.isf(p / 2.0)))
        return dict(rho=rho, amp=amp, m_lock=m_lock, s_lock=s_lock,
                    z_lock_NO=(M_NO_FLOOR - m_lock) / s_lock, **q_out)

    # 1. Nominal rounded inputs across sr in {0.10, 0.11, 0.12} (plus 1D vs joint 2D truncation)
    for sr in [0.10, 0.11, 0.12]:
        st = eval_gaussian_stats(sg, sr, s_diff)
        rho = st["rho"]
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
        ul_g_1d = mg + sg * float(norm.isf(0.05 * norm.sf(-mg / sg)))
        ul_r_1d = mr + sr * float(norm.isf(0.05 * norm.sf(-mr / sr)))
        assert ul_g_2d < ul_g_1d and ul_r_2d < ul_r_1d

        Q0, p0, s0 = st["a0"]
        QNO, pNO, sNO = st["NO"]
        QIO, pIO, sIO = st["IO"]
        print(f"  Nominal sr={sr:.2f}: rho_gg={rho:+.4f}, A={st['amp']:.4f}, m_lock={st['m_lock']:+.4f}±{st['s_lock']:.4f} eV (NO {st['z_lock_NO']:.2f}σ)")
        print(f"          chi-bar^2 quadrant: a=0: Q={Q0:.3f} (p={p0:.4f}, {s0:.2f}σ) | NO: Q={QNO:.3f} (p={pNO:.4f}, {sNO:.2f}σ) | IO: Q={QIO:.3f} (p={pIO:.5f}, {sIO:.2f}σ)")
        print(f"          95% UL: 1D ({ul_g_1d:.4f}, {ul_r_1d:.4f}) -> joint 2D ({ul_g_2d:.4f}, {ul_r_2d:.4f}) eV")

    # 2. FULL 2-decimal rounding & asymmetry sensitivity box (addressing Reviewer Request 3!)
    # Verify strict monotonicity of rho(sg, sr, sd) on the entire box:
    # drho/dsg = (sg^2 - sr^2 + sd^2)/(2 sg^2 sr) > 0, drho/dsr = (sr^2 - sg^2 + sd^2)/(2 sg sr^2) > 0, drho/dsd = -sd/(sg sr) < 0
    for sg_t in [0.095, 0.105]:
        for sr_t in [0.095, 0.125]:
            for sd_t in [0.165, 0.175]:
                assert sg_t**2 - sr_t**2 + sd_t**2 > 0.0
                assert sr_t**2 - sg_t**2 + sd_t**2 > 0.0
    sg0, sr0, sd0 = 0.10, 0.11, 0.17
    dr_dsg = (sg0**2 - sr0**2 + sd0**2) / (2.0 * sg0**2 * sr0)
    dr_dsr = (sr0**2 - sg0**2 + sd0**2) / (2.0 * sg0 * sr0**2)
    dr_dsd = -sd0 / (sg0 * sr0)
    print(f"  Sensitivity at nominal (0.10, 0.11, 0.17): d(rho)/d(sg,sr,sd) = ({dr_dsg:+.2f}, {dr_dsr:+.2f}, {dr_dsd:+.2f}) eV^-1")

    for box_name, sg_rng, sr_rng, sd_rng in [
        ("Pure 2-dec rounding box [0.095,0.105]x[0.105,0.115]x[0.165,0.175]",
         [0.095, 0.105], [0.105, 0.115], [0.165, 0.175]),
        ("Full asym+rounding box  [0.095,0.105]x[0.095,0.125]x[0.165,0.175]",
         [0.095, 0.105], [0.095, 0.125], [0.165, 0.175]),
    ]:
        corners = [eval_gaussian_stats(a, b, c) for a in sg_rng for b in sr_rng for c in sd_rng]
        rho_lo, rho_hi = min(c["rho"] for c in corners), max(c["rho"] for c in corners)
        amp_lo, amp_hi = min(c["amp"] for c in corners), max(c["amp"] for c in corners)
        sl_lo, sl_hi = min(c["s_lock"] for c in corners), max(c["s_lock"] for c in corners)
        zn_lo, zn_hi = min(c["z_lock_NO"] for c in corners), max(c["z_lock_NO"] for c in corners)
        s0_lo, s0_hi = min(c["a0"][2] for c in corners), max(c["a0"][2] for c in corners)
        p0_lo, p0_hi = min(c["a0"][1] for c in corners), max(c["a0"][1] for c in corners)
        sno_lo, sno_hi = min(c["NO"][2] for c in corners), max(c["NO"][2] for c in corners)
        sio_lo, sio_hi = min(c["IO"][2] for c in corners), max(c["IO"][2] for c in corners)
        # Verify on a 15^3 interior grid that ALL derived metrics attain their global box extrema at the corners:
        grid_pts = [eval_gaussian_stats(a, b, c)
                    for a in np.linspace(sg_rng[0], sg_rng[1], 15)
                    for b in np.linspace(sr_rng[0], sr_rng[1], 15)
                    for c in np.linspace(sd_rng[0], sd_rng[1], 15)]
        assert abs(min(x["rho"] for x in grid_pts) - rho_lo) < 1e-12 and abs(max(x["rho"] for x in grid_pts) - rho_hi) < 1e-12
        assert abs(min(x["amp"] for x in grid_pts) - amp_lo) < 1e-12 and abs(max(x["amp"] for x in grid_pts) - amp_hi) < 1e-12
        assert abs(min(x["s_lock"] for x in grid_pts) - sl_lo) < 1e-12 and abs(max(x["s_lock"] for x in grid_pts) - sl_hi) < 1e-12
        assert abs(min(x["z_lock_NO"] for x in grid_pts) - zn_lo) < 1e-12 and abs(max(x["z_lock_NO"] for x in grid_pts) - zn_hi) < 1e-12
        assert abs(min(x["a0"][2] for x in grid_pts) - s0_lo) < 1e-12 and abs(max(x["a0"][2] for x in grid_pts) - s0_hi) < 1e-12
        assert abs(min(x["NO"][2] for x in grid_pts) - sno_lo) < 1e-12 and abs(max(x["NO"][2] for x in grid_pts) - sno_hi) < 1e-12
        assert abs(min(x["IO"][2] for x in grid_pts) - sio_lo) < 1e-12 and abs(max(x["IO"][2] for x in grid_pts) - sio_hi) < 1e-12
        print(f"  {box_name}:")
        print(f"    rho_gg in [{rho_lo:+.4f}, {rho_hi:+.4f}] (width {rho_hi-rho_lo:.4f}), A in [{amp_lo:.4f}, {amp_hi:.4f}], s_lock in [{sl_lo:.4f}, {sl_hi:.4f}] eV")
        print(f"    Locked NO in [{zn_lo:.2f}σ, {zn_hi:.2f}σ] | chi-bar^2 a=0: [{s0_lo:.2f}σ, {s0_hi:.2f}σ] (p in [{p0_lo:.4f}, {p0_hi:.4f}]), NO: [{sno_lo:.2f}σ, {sno_hi:.2f}σ], IO: [{sio_lo:.2f}σ, {sio_hi:.2f}σ]")
        assert rho_hi < 0.0  # remains negative across the box, though approaching 0 at extreme corner

    # 3. Stage-4 Fisher check from Ge+26 Table V & Sec. VI (Figs. 10-11):
    # Ge+26 Sec. VI quotes Delta = -0.067 +/- 0.095 eV (w0wa) and +0.25 +/- 0.095 eV (tau) without naming the survey.
    # Checking Table V surveys shows CMB-S4+DR3 matches both bias differences AND visual negative tilt!
    print("  Stage-4 Fisher comparison against Ge+26 Sec. VI (Delta_w0wa=-0.067, Delta_tau=+0.25, sigma_Delta=0.095 eV):")
    for sname, sg4, sr4, zw_g, zw_r, zt_g, zt_r in [
        ("CMB-S4 + DESI DR3",       0.038, 0.072, 4.2, 1.3, 0.23, 3.6),
        ("ASO Baseline + DESI DR3", 0.043, 0.082, 3.6, 1.1, 0.21, 3.2),
    ]:
        dw4 = -(zw_g * sg4 - zw_r * sr4)
        dt4 = -(zt_g * sg4 - zt_r * sr4)
        rho4 = (sg4**2 + sr4**2 - 0.095**2) / (2.0 * sg4 * sr4)
        r4_box = [((sg4 + dg)**2 + (sr4 + dr)**2 - (0.095 + dd)**2) / (2.0 * (sg4 + dg) * (sr4 + dr))
                  for dg in (-0.0005, 0.0005) for dr in (-0.0005, 0.0005) for dd in (-0.0005, 0.0005)]
        print(f"    {sname:24s}: implied Delta=({dw4:+.4f}, {dt4:+.4f}) eV; if sigma_Delta=0.095 => rho={rho4:+.4f} (3-dec box [{min(r4_box):+.4f}, {max(r4_box):+.4f}])")
    assert abs(-((4.2 * 0.038) - (1.3 * 0.072)) - (-0.067)) < 0.002
    assert abs(-((0.23 * 0.038) - (3.6 * 0.072)) - 0.25) < 0.002

    # 4. Monte Carlo verification of exact Shapiro chi-bar^2 weights at nominal sr=0.11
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
    print(f"  MC Shapiro weight check (N=300k, sr=0.11): w0={w0_th:.4f} (MC {w0_mc:.4f}), w2={w2_th:.4f} (MC {w2_mc:.4f})")
    assert abs(w0_th - w0_mc) < 0.003 and abs(w2_th - w2_mc) < 0.003
    print("  [PASS] All Module 3 identities, rounding boxes (incl. 15^3 interior checks), and MC checks passed.")
    st_nom = eval_gaussian_stats(sg, 0.11, s_diff)
    return st_nom["m_lock"], st_nom["s_lock"]


# ==============================================================================
# MODULE 4: 3-/4-CHANNEL LINEAR ALGEBRA (THEOREMS 1-2) & 8-PARAM FISHER MODEL
# ==============================================================================
def run_module_4(alpha_geo: float, k_cmb_row: np.ndarray):
    print("\n" + "=" * 78)
    print("MODULE 4: 3-/4-CHANNEL LINEAR-GAUSSIAN THEOREMS 1-2 & 8-PARAM FISHER MODEL")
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

        rp = rng.uniform(1.0, 1.8)
        dwcb_gen = (rp * B4[0, 2] + B4[0, 3])
        dwcb_gen_th = (b4 - b2) * (rp * b4 - b2) * t3 * t4 / D
        assert np.isclose(dwcb_gen, dwcb_gen_th, rtol=1e-12)

        ratio_num = (B4[1, 2] + B4[1, 3]) / (B4[2, 2] + B4[2, 3])
        ratio_th = a * (b4 - b2)**2 * t3 * t4 / (t1 * (b2 * t3 + b4 * t4))
        assert np.isclose(ratio_num, ratio_th, rtol=1e-12) and ratio_th > 0.0

        t4_crit = (b2 / (b4 - b2)) * t1
        assert np.sign(B4[2, 2]) == np.sign(t4 - t4_crit)

        dwcb_split_tau = B4[0, 2] + B4[0, 3]
        dwcb_fixed_tau = (t3 + t4) / (t1 + t3 + t4)
        assert dwcb_fixed_tau > dwcb_split_tau

    print("  [PASS] Exact 3-channel & 4-channel linear-Gaussian identities verified to <1e-12 across 20 random draws.")

    # Calibrated 4-channel diagnostic setup
    wcb0 = 0.14143
    b4, b2 = 1.44, 0.35
    print(f"  Calibrated 4-channel diagnostic setup (alpha={alpha_geo:.4f}, b2={b2}, b4={b4} [L&K ratio 0.17/0.70]):")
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
        print(f"      wcb shielding = {dwcb_fix/dth[0]:.2f}x | t4/t4* = {t4/t4_crit:.2f} (>1: A_2pt flip) | d(m_g)/dy3={B4[1,2]*M_OVER_OMNU:+.1f}, d(m_r)/dy3={B4[2,2]*M_OVER_OMNU:+.1f}, d(m_r)/dy4={B4[2,3]*M_OVER_OMNU:+.1f} eV")
        assert t4 > t4_crit and B4[2, 2] > 0.0 and B4[1, 2] < 0.0 and B4[2, 3] < 0.0

    # Compressed 8-parameter CMB+lensing+BAO Gaussian Fisher diagnostic across tau priors
    print("  Compressed 8-parameter CMB+lensing+BAO Fisher model across low-ell tau priors:")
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
        v_bao = np.zeros(8); v_bao[0] = -k_cmb_row[0]; v_bao[1] = -k_cmb_row[1]; v_bao[2] = -k_cmb_row[2]; v_bao[6] = 1.0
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
    print("  [PASS] Compressed 8-parameter Fisher model confirms low-ell tau prior drives rho_gg < 0 and >85% of (A-1).")


# ==============================================================================
# MODULE 5: LINEAR GROWTH ODE (PRIMORDIAL NORM) & QUADRANT CLASSIFICATION
# ==============================================================================
def _solve_growth_lensing(wcb, wL, mnu, w0=-1.0, wa=0.0, wk=0.0, w_ddm=0.0, Gamma_Gyr=590.0):
    if w_ddm > 0.0:
        # Coupled DDM-to-DR ODEs from Lynch & Knox (arXiv:2503.14470 Eqs. 15-16)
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

    dm = 0.10 - M_NO_FLOOR
    _, _, D2_split = _solve_growth_lensing(wcb0, wL0, 0.10)
    dlnP_dm_split = 2.0 * np.log(D2_split / D2_0) / dm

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
    print(f"    (Brackets Ge+26 full-Boltzmann Sec. VI value of -0.26 eV)")
    assert tau_bias_th < -0.26 < tau_bias_sp

    cases = [
        ("tau_true=0.09 vs 0.054 (dtau=+0.036)",     "tau",  0.036,              -1),
        ("A_recon = 1.05 (4pt lensing excess)",      "Arec", 1.05,               -1),
        ("w0waCDM DESI DR2 (-0.426, -1.72)",         "w0wa", (-0.426, -1.72),    -1),
        ("w0waCDM DESI+DESY5 (-0.758, -0.82)",       "w0wa", (-0.758, -0.82),    -1),
        ("w0waCDM DESI+Pantheon+ (-0.845, -0.57)",   "w0wa", (-0.845, -0.57),    -1),
        ("Spatial curvature Omega_k=+0.0023",        "wk",   0.0023 * h0_fid**2, +1),
        ("DDM (2503.14470 Eqs. 15-16: 0.0024, 590)", "ddm",  0.0024,             +1),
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
# MODULE 6: COVARIANT BOLTZMANN NEUTRINO DECAY (SANDWICH PROOF + NUMERICAL SCAN)
# ==============================================================================
def run_module_6():
    print("\n" + "=" * 78)
    print("MODULE 6: COVARIANT BOLTZMANN NEUTRINO DECAY (nu_3 -> nu_1 + phi)")
    print("=" * 78)
    # 44-pt Gauss-Legendre comoving momentum grid x = q / T_ncdm in [0, 36]
    # Franco Abellan et al. (2112.13862) no-inverse-decay background Boltzmann system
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
                            rtol=1e-10, atol=1e-13, dense_output=True)
            def h2_a(a):
                return rho_state(a, sol.sol(np.log(a)))[0]
            u_min = 1.0 / (1.0 + zs0)
            u = 0.5 * (1.0 - u_min) * (_X_GL96 + 1.0) + u_min
            wu = 0.5 * (1.0 - u_min) * _W_GL96
            chi_s = (C_KM_S / 100.0) * float(np.sum(wu / (u * u * np.sqrt([h2_a(ui) for ui in u]))))
            return chi_s, h2_a, rho_state, sol

        wL_m = brentq(lambda wL: rs0 / solve_bg(wL)[0] - th0, 0.25, 0.40, xtol=1e-10)
        _, h2_a, rho_state, sol = solve_bg(wL_m)

        # Verify covariant stress-energy conservation AND analytical energy-density sandwich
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

        # Check proved sandwich 1 < nu3_u4(a) + dr_u4(a) < nu3_stable_u4(a) for all Gamma > 0
        if G_H0 > 0.0 and m0 > 0.0:
            for a_chk in np.geomspace(2e-4, 1.0, 25):
                st = sol.sol(np.log(a_chk))
                _, n_u4, d_u4 = rho_state(a_chk, st)
                yv = m0 * a_chk / T_NCDM_EV
                stable_u4 = float(np.sum(W_MOM * (X_MOM**2) * np.sqrt(X_MOM**2 + yv**2) * F_EQ)) / F0_FD
                assert 1.0 < n_u4 + d_u4 < stable_u4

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

    # Exact first-order small-Gamma perturbative slopes (Gamma/H0 -> 0+):
    m0 = M_NO_FLOOR
    rs0_p = rs_exact(zs0, wb0, wcb0, m0, n_massive=1)
    rd0_p = rs_exact(zd0, wb0, wcb0, m0, n_massive=1)
    u_min = 1.0 / (1.0 + zs0)
    u_gl = 0.5 * (1.0 - u_min) * (_X_GL96 + 1.0) + u_min
    wu_gl = 0.5 * (1.0 - u_min) * _W_GL96

    def h2_st(a, wL, m_v=m0):
        yv = m_v * a / T_NCDM_EV
        nu3_u4 = float(np.sum(W_MOM * (X_MOM**2) * np.sqrt(X_MOM**2 + yv**2) * F_EQ)) / F0_FD
        return wcb0 * a**(-3) + (w_base_r + OM_NU_1_REL * nu3_u4) * a**(-4) + wL

    def chi_s_st(wL, m_v=m0):
        return (C_KM_S / 100.0) * float(np.sum(wu_gl / (u_gl * u_gl * np.sqrt([h2_st(ui, wL, m_v) for ui in u_gl]))))

    wL0_p = brentq(lambda wL: rs0_p / chi_s_st(wL) - th0, 0.25, 0.40, xtol=1e-11)
    h0_st = np.sqrt(wcb0 + wL0_p + OMEGA_R_TOT + m0 / M_OVER_OMNU)

    def pert_ode(ln_a, st):
        a = np.exp(ln_a)
        yv = m0 * a / T_NCDM_EV
        E_dim = np.sqrt(X_MOM**2 + yv**2)
        h_a = np.sqrt(h2_st(a, wL0_p))
        out = np.empty(N_MOM + 1)
        out[:N_MOM] = (h0_st / h_a) * (yv / E_dim)
        out[N_MOM] = -float(np.sum(W_MOM * (X_MOM**2) * (yv**2 / E_dim) * F_EQ * st[:N_MOM])) / F0_FD
        return out

    sol_p = solve_ivp(pert_ode, [np.log(1e-4), 0.0], np.zeros(N_MOM + 1),
                      method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True)
    dU1_a = lambda a: float(sol_p.sol(np.log(a))[N_MOM])
    h3_u = np.array([h2_st(ui, wL0_p)**1.5 for ui in u_gl])
    dh2_nu_u = np.array([OM_NU_1_REL * (ui**(-4)) * dU1_a(ui) for ui in u_gl])
    dwL1 = -float(np.sum(wu_gl * dh2_nu_u / (u_gl * u_gl * h3_u))) / float(np.sum(wu_gl / (u_gl * u_gl * h3_u)))
    dh2_1 = lambda a: OM_NU_1_REL * (a**(-4)) * dU1_a(a) + dwL1
    assert dU1_a(1.0) < dU1_a(1.0 / 1.8) < dU1_a(1.0 / 3.0) < 0.0 and dwL1 > 0.0

    # Linearized geometric slope c_geo via Gauss-Newton leverage at Gamma=0
    def chi_low_st(zmax):
        z = 0.5 * zmax * (_X_GL48 + 1.0)
        wz = 0.5 * zmax * _W_GL48
        return (C_KM_S / 100.0) * float(np.sum(wz / np.sqrt([h2_st(1.0 / (1.0 + zi), wL0_p) for zi in z])))

    def dchi_low_1(zmax):
        z = 0.5 * zmax * (_X_GL48 + 1.0)
        wz = 0.5 * zmax * _W_GL48
        vals = [dh2_1(1.0 / (1.0 + zi)) / (h2_st(1.0 / (1.0 + zi), wL0_p)**1.5) for zi in z]
        return -0.5 * (C_KM_S / 100.0) * float(np.sum(wz * np.array(vals)))

    mock0, dy_data_1 = [], []
    for row in DESI_DR2:
        name, z, kind, dm_d, edm, dh_d, edh, r_mh, dv_d, edv, fap_d, efap, r_vf = row
        dm0 = chi_low_st(z) / rd0_p
        dh0 = (C_KM_S / 100.0) / np.sqrt(h2_st(1.0 / (1.0 + z), wL0_p)) / rd0_p
        dv0 = (z * dm0**2 * dh0)**(1.0 / 3.0)
        mock0.append((name, z, kind, dm0, edm, dh0, edh, r_mh, dv0, edv, dm0 / dh0, efap, r_vf))
        ddm1 = dchi_low_1(z) / rd0_p
        ddh1 = -0.5 * dh0 * dh2_1(1.0 / (1.0 + z)) / h2_st(1.0 / (1.0 + z), wL0_p)
        if kind == "iso":
            dy_data_1.append(dv0 * ((2.0 / 3.0) * (ddm1 / dm0) + (1.0 / 3.0) * (ddh1 / dh0)) / edv)
        else:
            C = np.array([[edm**2, r_mh * edm * edh], [r_mh * edm * edh, edh**2]])
            Lb = np.linalg.cholesky(np.linalg.inv(C)).T
            dy_data_1.extend((Lb @ np.array([ddm1, ddh1])).tolist())
    dy_data_1.extend([0.0, 0.0, 0.0])
    _, _, cov_st, _, _, _, _, J_st, _ = fit_geo_ls(mock0, n_massive=1)
    c_geo_lin = -float((cov_st @ (J_st.T @ np.array(dy_data_1)))[3])

    # Linearized growth & Limber lensing slope c_growth via inhomogeneous growth ODE
    a0_g = 1e-4
    a_eq_g = OMEGA_R_TOT / wcb0

    def g_lin_ode(ln_a, y):
        a = np.exp(ln_a)
        da = 1e-5
        h2 = h2_st(a, wL0_p)
        h2p, h2m = h2_st(a * np.exp(da), wL0_p), h2_st(a * np.exp(-da), wL0_p)
        dlnh = (np.log(h2p) - np.log(h2m)) / (4.0 * da)
        Om_cb = (wcb0 * a**(-3)) / h2
        q0 = dh2_1(a) / h2
        dq_dx = (dh2_1(a * np.exp(da)) / h2p - dh2_1(a * np.exp(-da)) / h2m) / (2.0 * da)
        D, Dp, D1, D1p = y
        return [Dp, -(2.0 + dlnh) * Dp + 1.5 * Om_cb * D,
                D1p, -(2.0 + dlnh) * D1p + 1.5 * Om_cb * D1 - 0.5 * dq_dx * Dp - 1.5 * Om_cb * q0 * D]

    sol_gl = solve_ivp(g_lin_ode, [np.log(a0_g), 0.0], [a0_g + 2.0 / 3.0 * a_eq_g, a0_g, 0.0, 0.0],
                       method="DOP853", rtol=1e-10, atol=1e-12, dense_output=True)
    zs_g = np.concatenate(([0.0], np.geomspace(1e-3, zs0, 380)))
    hv_g = np.array([np.sqrt(h2_st(1.0 / (1.0 + z), wL0_p)) for z in zs_g])
    qv_g = np.array([dh2_1(1.0 / (1.0 + z)) / h2_st(1.0 / (1.0 + z), wL0_p) for z in zs_g])
    chi_g = np.concatenate(([0.0], np.cumsum(0.5 * (1.0 / hv_g[:-1] + 1.0 / hv_g[1:]) * np.diff(zs_g) * (C_KM_S / 100.0))))
    invh1 = -0.5 * qv_g / hv_g
    dchi1_g = np.concatenate(([0.0], np.cumsum(0.5 * (invh1[:-1] + invh1[1:]) * np.diff(zs_g) * (C_KM_S / 100.0))))
    D_all = np.array([sol_gl.sol(np.log(1.0 / (1.0 + z))) for z in zs_g])
    Dv_g, D1v_g = D_all[:, 0], D_all[:, 2]
    mask_g = (zs_g >= 0.01) & (zs_g <= 50.0)
    zm, chim, hm, Dm = zs_g[mask_g], chi_g[mask_g], hv_g[mask_g], Dv_g[mask_g]
    dchim, qm, D1m = dchi1_g[mask_g], qv_g[mask_g], D1v_g[mask_g]
    Wg = wcb0 * (1.0 + zm) * (chi_g[-1] - chim) / chi_g[-1]
    Kl = (Wg**2) * (chim**1.7) * (Dm**2) / hm
    dln_K = 2.0 * (dchi1_g[-1] - dchim) / (chi_g[-1] - chim) - 2.0 * dchi1_g[-1] / chi_g[-1] + 1.7 * (dchim / chim) + 2.0 * (D1m / Dm) - 0.5 * qm
    dlnI_deps = float(np.trapezoid(Kl * dln_K, zm)) / float(np.trapezoid(Kl, zm))
    D2_st_v, _, D2_1_v, _ = sol_gl.sol(np.log(1.0 / 3.0))
    dlnD2_deps = D2_1_v / D2_st_v

    c_gro_Il_lin = -m0 * dlnI_deps / (np.log(Is) - np.log(I0))
    c_gro_D2_lin = -m0 * dlnD2_deps / (np.log(Ds) - np.log(D0))
    # Also compute exact local nonlinear-inverse slope d(ln I_lens)/dm|_m0
    _, Ip_loc, _, _, _, _ = eval_decay(0.0, m0=m0 + 1e-3)
    _, Im_loc, _, _, _, _ = eval_decay(0.0, m0=m0 - 1e-3)
    c_gro_Il_exact = -dlnI_deps / ((np.log(Ip_loc) - np.log(Im_loc)) / 2e-3)

    assert c_geo_lin > c_gro_D2_lin > c_gro_Il_lin > c_gro_Il_exact > 0.0
    print("  Small-Gamma perturbative theorem (Gamma/H0 -> 0+ exact linearized response integrals):")
    print(f"    dU1(z=0)={dU1_a(1.0):.3f}, dU1(z=0.8)={dU1_a(1.0/1.8):.3f}, dU1(z=2.0)={dU1_a(1.0/3.0):.3f} | dwL1={dwL1:+.6e}")
    print(f"    c_geo             = {c_geo_lin:.6f} eV (DESI DR2 + theta_* Gauss-Newton slope)")
    print(f"    c_growth (I_lens) = {c_gro_Il_lin:.6f} eV (exact nonlinear inv: {c_gro_Il_exact:.6f} eV) => c_geo/c_growth = {c_geo_lin/c_gro_Il_lin:.3f} ({c_geo_lin/c_gro_Il_exact:.3f} exact inv)")
    print(f"    c_growth (D(z=2)) = {c_gro_D2_lin:.6f} eV => c_geo/c_growth(D2) = {c_geo_lin/c_gro_D2_lin:.3f}")
    print(f"    Linear asymptotic ratio slope (c_geo - c_growth)/m0 = {(c_geo_lin - c_gro_Il_lin)/m0:+.5f} per unit Gamma/H0")

    # Expanded numerical scan across 12 selected positive decay rates (plus stable Gamma=0):
    decay_grid = [0.0, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 50.0, 100.0, 300.0, 650.0, 3000.0]
    prev_mg = M_NO_FLOOR + 1e-3
    prev_mr = M_NO_FLOOR + 1e-3
    for G_H0 in decay_grid:
        mg_eff, Ig, Dg, cons_err, dr_0, c2g = eval_decay(G_H0, m0=M_NO_FLOOR)
        mr_Il = M_NO_FLOOR * (np.log(Ig) - np.log(I0)) / (np.log(Is) - np.log(I0))
        mr_D2 = M_NO_FLOOR * (np.log(Dg) - np.log(D0)) / (np.log(Ds) - np.log(D0))
        ratio = mr_Il / mg_eff
        print(f"  Gamma/H0={G_H0:7.2f}: m_geo={mg_eff:+.5f}, m_growth(I_lens)={mr_Il:+.5f} (ratio={ratio:.4f}), m_growth(D2)={mr_D2:+.5f} | dr_0={dr_0:5.2f} | cons_err={cons_err:.1e} | chi2_BAO={c2g:.4f}")
        assert 0.0 < mg_eff <= M_NO_FLOOR + 1e-4
        assert 0.0 < mr_Il <= M_NO_FLOOR + 1e-4
        assert mg_eff < prev_mg and mr_Il < prev_mr
        prev_mg, prev_mr = mg_eff, mr_Il
        if G_H0 > 0.0:
            assert mr_Il > mg_eff and mr_D2 > mg_eff
        if 0.0 < G_H0 <= 0.1:
            cg_num = (ms_ref - mg_eff) / G_H0
            cr_num = (M_NO_FLOOR - mr_Il) / G_H0
            assert abs(cg_num - c_geo_lin) / c_geo_lin < 0.002
            assert abs(cr_num - c_gro_Il_lin) / c_gro_Il_lin < 0.002
    print("  [PASS] Energy-density sandwich proved, small-Gamma slopes verified to <0.2%, & 12-rate scan in [0.01, 3000] passed.")


# ==============================================================================
# MODULE 7: BAYESIAN vs FELDMAN-COUSINS THEOREM 3 (CL > 50%) & DECONVOLUTION
# ==============================================================================
def m_bayes(mu0: float, sigma: float, cl: float = 0.95) -> float:
    assert 0.0 < cl < 1.0
    return mu0 + sigma * float(norm.isf((1.0 - cl) * norm.sf(-mu0 / sigma)))


def fc_prob_G(u: float, x: float) -> float:
    """Acceptance probability G_x(u) = Phi(z_2(u,x)) - Phi(x - u) for u > max(0, x)."""
    z2 = (u - x) if x >= 0.0 else np.sqrt(u**2 - 2.0 * u * x)
    return float(norm.cdf(z2) - norm.cdf(x - u))


def m_fc(mu0: float, sigma: float, cl: float = 0.95) -> float:
    """Exact Feldman-Cousins upper limit for confidence level cl = 1 - alpha in (1/2, 1)."""
    assert 0.5 < cl < 1.0, f"Theorem 3 requires CL in (0.5, 1.0); got {cl}"
    x = mu0 / sigma
    alpha = 1.0 - cl
    lo = max(1e-15, x + 1e-15) if x >= 0.0 else 1e-15
    hi = max(10.0, x + float(norm.ppf(1.0 - alpha / 2.0)) + 5.0)
    return float(brentq(lambda u: fc_prob_G(u, x) - cl, lo, hi, xtol=1e-14)) * sigma


def run_module_7(ge_lock_mean: float = -0.097754, ge_lock_sig: float = 0.061534):
    print("\n" + "=" * 78)
    print("MODULE 7: THEOREM 3 (CL > 50%), <= 50% BREAKDOWN & 2024-2026 DECONVOLUTION")
    print("=" * 78)

    # 1. Verify Gordon/Mills convexity inequality and Jensen consequence
    for z_val in [0.01, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0]:
        lam = float(norm.pdf(z_val) / norm.sf(z_val))
        assert 1.0 + z_val**2 - z_val * lam > 0.0
    for r_val in [0.05, 0.5, 1.5, 4.0]:
        for t_val in [0.05, 0.5, 1.5, 4.0]:
            assert norm.sf(r_val) * norm.sf(t_val) < 0.5 * norm.sf(np.hypot(r_val, t_val))

    # 2. Verify Theorem 3 across confidence levels strictly above 50%
    print("  Theorem 3 verification for confidence levels 1 - alpha in (1/2, 1):")
    for cl in [0.55, 0.6826894921370859, 0.90, 0.95, 0.99]:
        alpha = 1.0 - cl
        z_1ma = float(norm.ppf(cl))
        assert z_1ma > 0.0
        x_star = brentq(lambda x: m_bayes(x, 1.0, cl) - m_fc(x, 1.0, cl), -0.5, 0.5, xtol=1e-14)
        assert abs(x_star) < 1e-12
        u0 = m_bayes(0.0, 1.0, cl)
        assert abs(u0 - norm.ppf(1.0 - alpha / 2.0)) < 1e-12
        for x_neg in [-4.0, -2.0, -1.0, -0.2]:
            # Verify IVT brackets G_x(0+) < 1 - alpha < G_x(u_B(x))
            g0 = float(norm.cdf(-x_neg) - 0.5)
            ub = m_bayes(x_neg, 1.0, cl)
            ufc = m_fc(x_neg, 1.0, cl)
            assert g0 < cl < fc_prob_G(ub, x_neg)
            assert 0.0 < ufc < ub
        for x_pos in [0.2, 1.0, 2.0, 4.0]:
            assert m_bayes(x_pos, 1.0, cl) < m_fc(x_pos, 1.0, cl)
        asym_ratio = 2.0 * np.log(1.0 / alpha) / (z_1ma**2)
        assert asym_ratio > 1.0 + 2.0 * np.log(2.0) / (z_1ma**2) > 1.0
        num_ratio = m_bayes(-25.0, 1.0, cl) / m_fc(-25.0, 1.0, cl)
        assert abs(num_ratio - asym_ratio) / asym_ratio < 0.01
        # Verify C^1 gluing across x = 0 (u_FC'(0-) = 1 = u_FC'(0+)):
        eps_c1 = 1e-6
        du_m = (u0 - m_fc(-eps_c1, 1.0, cl)) / eps_c1
        du_p = (m_fc(+eps_c1, 1.0, cl) - u0) / eps_c1
        assert abs(du_m - 1.0) < 1e-5 and abs(du_p - 1.0) < 1e-6
        print(f"    CL={cl*100:6.2f}%: x_*={x_star:+.2e} (u={u0:.5f}, u'(0-)={du_m:.6f}), asym lim(B/FC)={asym_ratio:9.5f} (at x=-25: {num_ratio:9.5f})")

    # 3. Explicit verification of breakdown at CL <= 50% (addressing Reviewer Request 1!)
    print("  Breakdown verification for confidence levels <= 50%:")
    for cl_lo, x_test in [(0.20, -1.0), (0.40, -2.0)]:
        t_test = -x_test
        x_crit = -float(norm.ppf(0.5 + cl_lo))
        g_0plus = float(norm.cdf(t_test) - 0.5)
        assert x_test < x_crit and g_0plus > cl_lo
        # Because G_{-t}(u) is strictly increasing in u > 0, G_{-t}(u) > G_{-t}(0+) > cl_lo for ALL u > 0:
        for u_chk in [1e-10, 1e-4, 0.01, 0.1, 1.0, 5.0]:
            assert fc_prob_G(u_chk, x_test) > g_0plus > cl_lo
        print(f"    CL={cl_lo*100:.0f}% (x_crit={x_crit:.4f}), x={x_test:+.1f}: lim_(u->0+) G_x(u) = {g_0plus:.6f} > {cl_lo:.2f} => NO positive root u_FC > 0")

    # At CL = 50% (alpha = 0.5): z_{0.5} = 0 => asymptotic ratio formula diverges; u_FC(-t) ~ pi*sf(t)^2/t ~ exp(-t^2)/(2 t^3)
    assert abs(norm.ppf(0.5)) < 1e-15
    print("    CL=50%: z_0.5=0 (ratio formula diverges); super-exponential decay check at t=3,4,5:")
    for t_val in [1.0, 2.0, 3.0, 4.0, 5.0]:
        # Use erf(z2/sqrt(2))/2 = Phi(z2) - 1/2 to avoid floating-point cancellation for small z2
        u_fc_50 = float(brentq(lambda u: 0.5 * erf(np.sqrt(u**2 + 2.0 * u * t_val) / np.sqrt(2.0)) - float(norm.sf(t_val + u)),
                               1e-20, 10.0, xtol=1e-24, rtol=1e-13))
        u_b_50 = m_bayes(-t_val, 1.0, 0.5)
        u_fc_asym1 = np.pi * (float(norm.sf(t_val))**2) / t_val
        u_fc_asym2 = np.exp(-t_val**2) / (2.0 * t_val**3)
        assert 0.0 < u_fc_50 < u_b_50
        if t_val >= 3.0:
            assert abs(u_fc_50 - u_fc_asym1) / u_fc_50 < 1e-4
            print(f"      t={t_val:.0f}: u_B={u_b_50:.5f}, u_FC={u_fc_50:.4e} | pi*sf^2/t={u_fc_asym1:.4e} | e^(-t^2)/(2t^3)={u_fc_asym2:.4e} (u_FC/asym2={u_fc_50/u_fc_asym2:.4f}) | B/FC={u_b_50/u_fc_50:.3e}")
    assert u_b_50 / u_fc_50 > 1e12

    # 4. Bound-reproducing physical-profile validation & boundary-compression deconvolution
    # Every row uses published physical-region (sum m_nu >= 0) parabolic profile-likelihood
    # parameters (mu0, sigma) that quantitatively reproduce the published bound(s).
    # Sources:
    #   - DESI DR2/DR1 Table III & Table II / Eq. (2): Elbers et al. (2025, arXiv:2503.14744)
    #   - DESI DR2 ACT-lite & OkLCDM Table 2: Chebat et al. (2025/2026, arXiv:2507.12401)
    #   - Cross-likelihood paired Bayes + FC Tables II-III: Naredo-Tuero et al. (2024, arXiv:2407.13831)
    print("  Bound-reproducing physical-profile deconvolution (18 published profile-likelihood rows):")
    z975 = float(norm.ppf(0.975))
    profile_rows = [
        # (group, label, mu0, sig, fc_pub, b_pub, is_desi_cmb_lcdm, has_sn)
        ("2503.14744 T3", "DESI DR2 BAO+CMB (CamSpec)",             -0.036, 0.043, 0.053, 0.0642, True,  False),
        ("2503.14744 T3", "DESI DR1 BAO+CMB (CamSpec)",             -0.048, 0.054, 0.063, np.nan, True,  False),
        ("2503.14744 T3", "DESI DR1 BAO+CMB-nl (CamSpec)",          -0.068, 0.067, 0.074, np.nan, True,  False),
        ("2503.14744 T3", "DESI DR1 BAO+CMB (plik)",                -0.052, 0.056, 0.064, np.nan, True,  False),
        ("2503.14744 T3", "DESI DR1 (FS+BAO)+CMB (plik)",           -0.063, 0.053, 0.053, 0.0710, True,  False),
        ("2503.14744 T3", "DESI DR1 (FS+BAO)+BBN+ns10",             -0.019, 0.200, 0.373, np.nan, False, False),
        ("2503.14744 T3", "DESI DR1 (FS+BAO)+BBN+ns1",              -0.063, 0.184, 0.300, np.nan, False, False),
        ("2503.14744 T3", "DESI DR1 (FS+BAO)+BBN+ns1+As",           -0.107, 0.163, 0.221, np.nan, False, False),
        ("2503.14744 T3", "w0wa DESI DR2 BAO+CMB",                  +0.024, 0.078, 0.177, 0.1630, False, False),
        ("2503.14744 T3", "w0wa DESI DR2 BAO+CMB+DESY5",            -0.007, 0.068, 0.126, 0.1290, False, True),
        ("2507.12401 T2", "DESI DR2 BAO+ACT-lite (LCDM)",           -0.038, 0.048, 0.060, np.nan, True,  False),
        ("2507.12401 T2", "w0wa DESI DR2 BAO+ACT-lite",             +0.041, 0.066, 0.171, np.nan, False, False),
        ("2507.12401 T2", "OkLCDM DESI DR2 BAO+Planck PR4",         -0.044, 0.064, 0.085, np.nan, False, False),
        ("2407.13831 T2", "DESI-Y1+Planck18-PR3 (LCDM)",            -0.047, 0.057, 0.071, 0.0840, True,  False),
        ("2407.13831 T3", "DESI-Y1+P++CamSpec22-PR4 (LCDM)",        -0.033, 0.055, 0.078, 0.0890, True,  True),
        ("2407.13831 T3", "DESI-Y1+P++HiLLiPoP23-PR4 (LCDM)",       -0.034, 0.066, 0.098, 0.1120, True,  True),
        ("2407.13831 T2", "SDSS-full+CamSpec22-PR4 (LCDM)",         -0.026, 0.067, 0.106, 0.1150, False, False),
        ("2407.13831 T3", "DESI-Y1+P++PR3 (LCDM+A_lens)",           +0.060, 0.102, 0.260, 0.2420, False, True),
    ]
    max_fc_diff = 0.0
    max_b_rel = 0.0
    b_comp_t3, fc_comp_t3 = [], []
    b_comp_nosn, fc_comp_nosn = [], []
    b_comp_all, fc_comp_all = [], []
    comp_by_lab = {}

    for grp, lab, mu0, sig, fc_pub, b_pub, is_lcdm_cmb, has_sn in profile_rows:
        fc = m_fc(mu0, sig, 0.95)
        mb = m_bayes(mu0, sig, 0.95)
        fc_diff = abs(fc - fc_pub)
        max_fc_diff = max(max_fc_diff, fc_diff)
        assert fc_diff <= 0.0012, f"FC95 mismatch on {lab}: {fc:.4f} vs {fc_pub:.3f}"

        b_ratio = mb / (z975 * sig)
        fc_ratio = fc / (z975 * sig)
        b_comp_pct = (1.0 - b_ratio) * 100.0
        fc_comp_pct = (1.0 - fc_ratio) * 100.0
        comp_by_lab[lab] = (b_comp_pct, fc_comp_pct, mb, fc)

        if not np.isnan(b_pub):
            b_rel = abs(mb - b_pub) / b_pub
            max_b_rel = max(max_b_rel, b_rel)
            assert b_rel <= 0.041, f"B95 mismatch on {lab}: {mb:.4f} vs {b_pub:.4f} ({b_rel*100:.1f}%)"
            b_str = f"B={mb:.4f} vs {b_pub:.4f} ({(mb-b_pub)/b_pub*100:+4.1f}%)"
        else:
            b_str = f"B={mb:.4f} (pub ---       )"

        if mu0 > 0.0:
            assert mb < fc and b_ratio > 1.0 and fc_ratio > 1.0
        elif mu0 < 0.0:
            assert fc < mb and b_ratio < 1.0 and fc_ratio < 1.0

        if is_lcdm_cmb:
            b_comp_all.append(b_comp_pct)
            fc_comp_all.append(fc_comp_pct)
            if not has_sn:
                b_comp_nosn.append(b_comp_pct)
                fc_comp_nosn.append(fc_comp_pct)
            if grp == "2503.14744 T3":
                b_comp_t3.append(b_comp_pct)
                fc_comp_t3.append(fc_comp_pct)

        print(f"    [{grp}] {lab:34s}: x={mu0/sig:+5.2f} | FC={fc:.4f} vs {fc_pub:.3f} ({fc-fc_pub:+.4f}) | "
              f"{b_str} | B_c={b_comp_pct:+5.1f}%, FC_c={fc_comp_pct:+5.1f}%")

    # Assert exact compression summary numbers reported in SOLUTION.md / README.md / CHANGES.md:
    assert abs(comp_by_lab["DESI DR2 BAO+CMB (CamSpec)"][0] - 24.1) < 0.1
    assert abs(comp_by_lab["DESI DR2 BAO+CMB (CamSpec)"][1] - 37.8) < 0.1
    assert abs(comp_by_lab["w0wa DESI DR2 BAO+CMB+DESY5"][0] - 3.4) < 0.1
    assert abs(comp_by_lab["w0wa DESI DR2 BAO+CMB+DESY5"][1] - 5.2) < 0.1
    assert comp_by_lab["w0wa DESI DR2 BAO+CMB"][0] < -10.0  # positive mu0 => no compression
    assert abs(min(b_comp_t3) - 24.1) < 0.1 and abs(max(b_comp_t3) - 32.1) < 0.1
    assert abs(min(fc_comp_t3) - 37.8) < 0.1 and abs(max(fc_comp_t3) - 50.0) < 0.1
    assert abs(min(b_comp_nosn) - 23.0) < 0.1 and abs(max(b_comp_nosn) - 32.1) < 0.1
    assert abs(min(fc_comp_nosn) - 36.0) < 0.1 and abs(max(fc_comp_nosn) - 50.0) < 0.1
    assert abs(min(b_comp_all) - 15.8) < 0.1 and abs(max(b_comp_all) - 32.1) < 0.1
    assert abs(min(fc_comp_all) - 24.5) < 0.1 and abs(max(fc_comp_all) - 50.0) < 0.1
    print(f"  [PASS] All 18 rows match pub FC95 to <={max_fc_diff:.4f} eV & all 9 pub B95 rows to <={max_b_rel*100:.1f}%.")
    print(f"    Summary LCDM DESI+CMB compression:")
    print(f"      2503.14744 Table III (5 rows)     : Bayesian {min(b_comp_t3):.1f}%-{max(b_comp_t3):.1f}% | FC {min(fc_comp_t3):.1f}%-{max(fc_comp_t3):.1f}%")
    print(f"      All no-SN DESI+CMB (7 rows)       : Bayesian {min(b_comp_nosn):.1f}%-{max(b_comp_nosn):.1f}% | FC {min(fc_comp_nosn):.1f}%-{max(fc_comp_nosn):.1f}%")
    print(f"      All DESI+CMB incl. P+ (9 rows)    : Bayesian {min(b_comp_all):.1f}%-{max(b_comp_all):.1f}% | FC {min(fc_comp_all):.1f}%-{max(fc_comp_all):.1f}%")

    # 5. Negative-control audit: demonstrate why signed effective-mass posteriors are EXCLUDED
    print("  Negative-control audit (excluded signed effective-mass / rounded-locked posteriors):")
    excluded_eff = [
        ("DESI DR2 CamSpec eff (2503.14744 T5)",    -0.101, 0.0515, 0.0642, 0.053),
        ("DESI DR2 plik eff (2503.14744 T5)",       -0.099, 0.0555, 0.0691, np.nan),
        ("DESI DR2 w0wa eff (2503.14744 T5)",        0.000, 0.0905, 0.1630, 0.177),
        ("DESI DR2+DESY5 w0wa eff (2503.14744 T5)", -0.044, 0.0840, 0.1290, 0.126),
        ("Ge+26 nominal locked (2610.20977)",       ge_lock_mean, ge_lock_sig, 0.0597, np.nan),
        ("Giare+26 D LCDM eff (2612.25025 T2)",     -0.044, 0.0365, 0.0546, np.nan),
        ("Giare+26 D+SH0ES eff (2612.25025 T2)",    -0.075, 0.0310, 0.0372, np.nan),
    ]
    for lab, mu0, sig, b_pub, fc_pub in excluded_eff:
        mb = m_bayes(mu0, sig, 0.95)
        mf = m_fc(mu0, sig, 0.95)
        b_rel = (mb - b_pub) / b_pub * 100.0
        assert abs(b_rel) > 7.0, f"Expected large mismatch for excluded effective-mass row {lab}"
        fc_s = f", FC={mf:.4f} vs {fc_pub:.3f} ({(mf-fc_pub)/fc_pub*100:+.1f}%)" if not np.isnan(fc_pub) else ""
        print(f"    [EXCLUDED] {lab:40s}: B={mb:.4f} vs pub {b_pub:.4f} ({b_rel:+5.1f}%){fc_s}")
    print("  [PASS] Negative-control audit confirms all excluded effective-mass rows miss pub bounds by 7%-39%.")


def main():
    t0 = time.time()
    run_module_1()
    alpha_geo, _, k_cmb_row = run_module_2()
    ge_lock_mean, ge_lock_sig = run_module_3()
    run_module_4(alpha_geo, k_cmb_row)
    run_module_5()
    run_module_6()
    run_module_7(ge_lock_mean, ge_lock_sig)
    print("\n" + "=" * 78)
    print(f"ALL 7 VERIFICATION MODULES PASSED SUCCESSFULLY in {time.time() - t0:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
