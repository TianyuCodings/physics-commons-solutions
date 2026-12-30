#!/usr/bin/env python3
"""
Standalone Verification Script for PC-001747:
Kinetic Heating and Acceleration of Minor Ions in Solar Coronal Holes.

Dependencies: Python 3 standard library, numpy, scipy ONLY (zero network, zero external files).
Runtime: < 5 min (uses multiprocessing capped at <= 16 workers, <= 32 cores). Exit code 0
confirms all mathematical identities, Vlasov benchmarks, LOS radiative-transfer benchmarks,
PDE validations & accuracy audits, SEPARATE wave-amplitude optimization for every model
and every dataset (36-obs Table 1 + Mg X, 68-obs r>=2.0 + Mg X, 110-obs replicate-floor,
and 110-obs published raw errors), misfit-aware error models (Birge variance rescaling and
additive fractional systematic error floors), full collisional+resonant non-Maxwellian 2D VDF
LOS synthesis, low-corona Mg X budgets, and volumetric power/wave-transport diagnostics.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from scipy.special import erf, wofz
from scipy.optimize import brentq, curve_fit, root
from scipy.integrate import solve_ivp
from scipy.linalg import lapack
from concurrent.futures import ProcessPoolExecutor

# ======================================================================
# 0. PHYSICAL CONSTANTS (SI) & PUBLISHED OBSERVATIONAL DATASETS
# ======================================================================
C_LIGHT = 2.99792458e8
H_PLANCK = 6.62607015e-34
KB = 1.380649e-23
MP = 1.67262192369e-27
ME = 9.1093837015e-31
QE = 1.602176634e-19
EPS0 = 8.8541878128e-12
MU0 = 4.0e-7 * np.pi
GMSUN = 1.3271244e20
RSUN = 6.957e8
AU_M = 1.495978707e11

SPECIES_DB = {
    "p":    {"A": 1.0,  "Z": 1.0,  "abun": 1.0},
    "He2+": {"A": 4.0,  "Z": 2.0,  "abun": 0.05},
    "O6+":  {"A": 16.0, "Z": 6.0,  "abun": 5.0e-4},  # Z/A = 0.375 (co-resonant with Mg9+)
    "O5+":  {"A": 16.0, "Z": 5.0,  "abun": 5.0e-5},  # Z/A = 0.3125
    "Mg9+": {"A": 24.0, "Z": 9.0,  "abun": 3.5e-5},  # Z/A = 0.375
    "Fe9+": {"A": 56.0, "Z": 9.0,  "abun": 3.0e-5},  # Z/A = 0.1607
}

# 1) Cranmer, Panasyuk & Kohl (2008, ApJ 678, 1480, arXiv:0802.0144) Table 1:
#    14 newly analyzed/reanalyzed simultaneous polar coronal-hole O VI measurements (z > 2 Rs):
#    (z_Rs, V1e_kms, dV1e_kms, R_1032_1037, dR, I1032_1e6, dI1032_1e6)
CRANMER08_OVI = [
    (2.07, 363.0, 21.7,  2.09,  0.40, 32.2,  6.8),
    (2.08, 473.0, 12.4,  1.87,  0.14, 43.2,  8.7),
    (2.07, 409.0, 18.8,  1.78,  0.20, 44.6,  9.1),
    (2.17, 417.0,  7.43, 1.485, 0.06, 25.1,  5.0),
    (2.56, 505.0, 30.5,  1.17,  0.17,  4.83, 1.0),
    (2.56, 527.0, 33.9,  0.958, 0.15,  4.14, 0.90),
    (2.56, 534.0, 56.8,  0.988, 0.26,  3.26, 0.80),
    (2.57, 500.0, 22.0,  1.15,  0.12,  5.66, 1.2),
    (3.00, 475.0, 27.0,  1.16,  0.18,  2.08, 0.44),
    (3.07, 690.0, 87.2,  0.957, 0.45,  2.02, 0.63),
    (3.08, 686.0, 38.7,  1.23,  0.30,  3.37, 0.76),
    (3.08, 594.0, 41.6,  1.01,  0.30,  1.66, 0.40),
    (3.10, 645.0, 65.6,  1.33,  0.44,  1.33, 0.33),
    (3.63, 451.0, 47.9,  1.49,  0.43,  0.559, 0.13),
]

# 2) Additional O VI points in Cranmer, Panasyuk & Kohl (2008) Fig. 1 (53-point compilation:
#    50 V_1/e and 52 R total), recovered directly from the author's vector IDL EPS figure
#    cranmer_rao_f01.eps (arXiv:0802.0144 source; cross-checked on all 14 Table 1 circles to
#    max|dV|=0.10 km/s, max|deV|=0.07 km/s, max|dR|=0.0000, max|deR|=0.0000):
#    - KC99: Kohl et al. (1998, ApJ 501, L127) & Cranmer et al. (1999, ApJ 511, 481) (28 V, 30 R)
#    - A00:  Antonucci, Dodero & Giordano (2000, Sol. Phys. 197, 115) (8 V, 8 R)
_KC99_A00_OVI_V = [
    (1.50,  85.6,  1.39, "KC99"), (1.60, 107.1,  1.97, "KC99"),
    (1.70, 142.2,  1.80, "KC99"), (1.80, 207.4,  3.28, "KC99"),
    (2.00, 388.5, 15.16, "KC99"), (1.50,  79.2,  1.23, "KC99"),
    (1.60, 102.0,  1.88, "KC99"), (1.70, 126.6,  1.64, "KC99"),
    (1.80, 204.3,  3.28, "KC99"), (2.00, 377.9, 14.91, "KC99"),
    (2.30, 436.8, 26.54, "KC99"), (2.70, 454.7, 51.69, "KC99"),
    (1.50,  88.6,  1.47, "KC99"), (1.60, 110.3,  1.88, "KC99"),
    (1.70, 141.9,  1.72, "KC99"), (1.80, 177.7,  2.70, "KC99"),
    (2.00, 300.0,  9.99, "KC99"), (2.30, 359.4, 20.15, "KC99"),
    (2.70, 430.7, 40.63, "KC99"), (1.50,  79.3,  1.39, "KC99"),
    (1.60, 103.4,  2.13, "KC99"), (1.70, 146.4,  1.97, "KC99"),
    (1.80, 202.1,  3.36, "KC99"), (2.00, 314.5, 10.73, "KC99"),
    (2.30, 422.3, 24.99, "KC99"), (3.00, 668.1, 37.52, "KC99"),
    (3.00, 473.1, 37.52, "KC99"), (3.50, 555.4, 40.63, "KC99"),
    (1.52,  80.0,  5.00, "A00"),  (1.62, 139.0,  5.00, "A00"),
    (1.72, 173.1,  5.00, "A00"),  (1.82, 237.0,  5.00, "A00"),
    (1.92, 288.0,  7.05, "A00"),  (2.12, 380.0, 14.99, "A00"),
    (2.42, 401.0, 19.99, "A00"),  (3.12, 408.0, 44.97, "A00"),
]

_KC99_A00_OVI_R = [
    (1.50, 2.812, 0.314, "KC99"), (1.60, 2.942, 0.566, "KC99"),
    (1.70, 2.509, 0.449, "KC99"), (1.80, 2.259, 0.430, "KC99"),
    (2.00, 1.934, 1.094, "KC99"), (2.30, 1.131, 0.469, "KC99"),
    (2.70, 1.084, 0.430, "KC99"), (1.50, 2.952, 0.333, "KC99"),
    (1.60, 2.735, 0.513, "KC99"), (1.70, 2.418, 0.430, "KC99"),
    (1.80, 2.213, 0.427, "KC99"), (2.00, 1.790, 0.953, "KC99"),
    (2.30, 1.170, 0.493, "KC99"), (2.70, 0.853, 0.303, "KC99"),
    (1.50, 2.692, 0.290, "KC99"), (1.60, 2.788, 0.503, "KC99"),
    (1.70, 2.788, 0.533, "KC99"), (1.80, 2.336, 0.455, "KC99"),
    (2.00, 1.964, 1.124, "KC99"), (2.30, 0.901, 0.334, "KC99"),
    (2.70, 0.886, 0.320, "KC99"), (1.50, 2.647, 0.319, "KC99"),
    (1.60, 2.761, 0.547, "KC99"), (1.70, 2.475, 0.474, "KC99"),
    (1.80, 2.220, 0.432, "KC99"), (2.00, 2.141, 1.316, "KC99"),
    (2.30, 1.148, 0.481, "KC99"), (2.70, 0.862, 0.307, "KC99"),
    (3.00, 0.939, 0.336, "KC99"), (3.50, 1.274, 0.554, "KC99"),
    (1.52, 2.940, 0.350, "A00"),  (1.62, 2.630, 0.140, "A00"),
    (1.72, 2.380, 0.110, "A00"),  (1.82, 2.150, 0.090, "A00"),
    (1.92, 1.750, 0.090, "A00"),  (2.12, 1.410, 0.100, "A00"),
    (2.42, 1.080, 0.100, "A00"),  (3.12, 0.990, 0.170, "A00"),
]

CRANMER08_FULL_OVI_V50 = _KC99_A00_OVI_V + [(z, V, dV, "C08") for (z, V, dV, _, _, _, _) in CRANMER08_OVI]
CRANMER08_FULL_OVI_R52 = _KC99_A00_OVI_R + [(z, R, dR, "C08") for (z, _, _, R, dR, _, _) in CRANMER08_OVI]
CRANMER08_T1_V14 = [(z, V, dV, "C08") for (z, V, dV, _, _, _, _) in CRANMER08_OVI]
CRANMER08_T1_R14 = [(z, R, dR, "C08") for (z, _, _, R, dR, _, _) in CRANMER08_OVI]
CRANMER08_GE2_V29 = [p for p in CRANMER08_FULL_OVI_V50 if p[0] >= 1.995]
CRANMER08_GE2_R31 = [p for p in CRANMER08_FULL_OVI_R52 if p[0] >= 1.995]
_Z_ALL_OVI = sorted(set([p[0] for p in CRANMER08_FULL_OVI_V50] + [p[0] for p in CRANMER08_FULL_OVI_R52]))

# 3) SOHO/UVCS polar coronal-hole Mg X 625 A V1e widths (Kohl+99 ApJL 510 L59; Esser+99 ApJL 510 L63;
#    error-bar midpoints & half-widths digitized directly from vector EPS Fig. 11 of
#    Raouafi & Solanki 2006, A&A 445, 735, arXiv:0704.1127, removing the +/-0.04 Rs display offset):
UVCS_MGX = [
    (1.35,  90.0, 12.5, "Kohl+99"),
    (1.50,  90.0, 12.5, "Kohl+99"),
    (1.75, 110.0, 32.5, "Kohl+99"),
    (2.00, 225.0, 45.0, "Kohl+99"),
    (1.35, 100.5,  6.9, "Esser+99"),
    (1.50, 118.4,  8.4, "Esser+99"),
    (1.75, 166.7, 55.0, "Esser+99"),
    (2.00, 191.8, 23.1, "Esser+99"),
]

# ======================================================================
# 1. POLAR CORONAL-HOLE MAGNETIC FIELD & PLASMA BACKGROUNDS (MODEL C & R)
# ======================================================================
def b98_field_cyl(rho_Rs, z_Rs, M=1.789, Q=1.5, K=1.0, a1=1.538):
    """Analytical Banaszkiewicz, Axford & McKenzie (1998) DQCS field [Gauss] at cylindrical (rho, z)."""
    rh = np.abs(rho_Rs)
    zz = np.abs(z_Rs)
    rr = np.hypot(rh, zz)
    c3 = 3.0 * Q / 8.0
    Bz1 = (2.0 * zz**2 - rh**2) / rr**5
    Br1 = 3.0 * rh * zz / rr**5
    Bz3 = c3 * (8.0 * zz**4 - 24.0 * rh**2 * zz**2 + 3.0 * rh**4) / rr**9
    Br3 = c3 * 5.0 * rh * zz * (4.0 * zz**2 - 3.0 * rh**2) / rr**9
    Rcs = np.hypot(rh, zz + a1)
    Bz_cs = (K / a1) * (zz + a1) / Rcs**3
    Br_cs = (K / a1) * rh / Rcs**3
    Br = M * (Br1 + Br3 + Br_cs) * np.sign(rho_Rs + 1e-30)
    Bz = M * (Bz1 + Bz3 + Bz_cs)
    return Br, Bz


def superradial_angle_and_B(x_Rs, z_Rs, geom="C"):
    """Return (r_Rs, theta_rad, delta_rad, b_dot_n, B_G) at LOS position (x, z)."""
    r = np.hypot(x_Rs, z_Rs)
    theta = np.arctan2(np.abs(x_Rs), z_Rs)
    r_1au = AU_M / RSUN
    if geom == "radial":
        delta = np.zeros_like(r)
        B_G = (3.5e-5) * (r_1au**2) / r**2
    elif geom == "C":
        fmax, R1, sig1, Th0 = 6.5, 1.5, 0.6, np.radians(28.0)
        en = np.exp((1.0 - r) / sig1)
        ed = np.exp((R1 - r) / sig1)
        f = 1.0 + (fmax - 1.0) * (1.0 - en) / (1.0 + ed)
        df = (fmax - 1.0) * (en * (1.0 + ed) + (1.0 - en) * ed) / (sig1 * (1.0 + ed)**2)
        cosTh = np.clip(1.0 - f * (1.0 - np.cos(Th0)), -1.0, 1.0)
        Th = np.arccos(cosTh)
        dTh_dr = df * (1.0 - np.cos(Th0)) / np.maximum(np.sin(Th), 1e-12)
        tan_d = r * np.minimum(theta / np.maximum(Th, 1e-12), 1.0) * dTh_dr
        delta = np.arctan(tan_d)
        B_G = (3.5e-5) * (r_1au**2) * fmax / (r**2 * f)
    elif geom == "R":
        Br, Bz = b98_field_cyl(np.abs(x_Rs), z_Rs)
        B_G = np.hypot(Br, Bz)
        cos_d = np.clip((np.abs(x_Rs) * Br + z_Rs * Bz) / (r * B_G), -1.0, 1.0)
        sin_d = (z_Rs * Br - np.abs(x_Rs) * Bz) / (r * B_G)
        delta = np.arctan2(sin_d, cos_d)
    else:
        raise ValueError(geom)
    b_dot_n = np.where(x_Rs == 0.0, 0.0, np.sign(x_Rs) * np.sin(theta + delta))
    return r, theta, delta, b_dot_n, B_G


def ne_Te_model(r_Rs, model="C"):
    """Cranmer+08 Model C (Eqs. 5-6) and Model R (Eq. 8, Te=1 MK)."""
    r = np.asarray(r_Rs, dtype=np.float64)
    if model == "C":
        ne_cm3 = 1e5 * (3890.0 * r**(-10.5) + 8.69 * r**(-2.57))
        Te_K = 1e6 / (0.35 * r**1.1 + 1.9 * r**(-6.6))
    elif model == "R":
        ne_cm3 = 1e5 * (1000.0 * r**(-8.0) + 0.025 * r**(-4.0) + 2.9 * r**(-2.0))
        Te_K = np.full_like(r, 1.0e6)
    else:
        raise ValueError(model)
    return ne_cm3, Te_K


def polar_background(r_Rs, model="C", B_1au_nT=3.5, nv_1au_cm2s=2.0e8, v_rms_25_kms=116.0):
    """Complete 1D polar coronal-hole background profiles on r_Rs [R_sun]."""
    r = np.asarray(r_Rs, dtype=np.float64)
    r_m = r * RSUN
    ne_cm3, Te_K = ne_Te_model(r, model=model)
    ne = ne_cm3 * 1e6
    np_m3 = ne / 1.10  # 5% He2+ => ne = 1.10 np

    if model == "C":
        dne_dr_Rs = 1e11 * (-10.5 * 3890.0 * r**(-11.5) - 2.57 * 8.69 * r**(-3.57))
        dTe_dr_Rs = -Te_K**2 / 1e6 * (0.35 * 1.1 * r**0.1 - 1.9 * 6.6 * r**(-7.6))
    else:
        dne_dr_Rs = 1e11 * (-8.0 * 1000.0 * r**(-9.0) - 4.0 * 0.025 * r**(-5.0) - 2.0 * 2.9 * r**(-3.0))
        dTe_dr_Rs = np.zeros_like(r)
    dln_ne_dr_m = (dne_dr_Rs / ne) / RSUN
    dTe_dr_m = dTe_dr_Rs / RSUN

    r_1au = AU_M / RSUN
    if model == "C":
        fmax, R1, sig1 = 6.5, 1.5, 0.6
        en = np.exp((1.0 - r) / sig1)
        ed = np.exp((R1 - r) / sig1)
        f_r = 1.0 + (fmax - 1.0) * (1.0 - en) / (1.0 + ed)
        df_dr = (fmax - 1.0) * (en * (1.0 + ed) + (1.0 - en) * ed) / (sig1 * (1.0 + ed)**2)
        B_T = (B_1au_nT * 1e-9) * (r_1au**2) * fmax / (r**2 * f_r)
        dlnB_dr_m = -(2.0 / r + df_dr / f_r) / RSUN
        np_up_over_B = (nv_1au_cm2s * 1e4 / 1.10) / (B_1au_nT * 1e-9)
        B_base = (B_1au_nT * 1e-9) * (r_1au**2) * fmax
    else:
        M, Q, K, a1 = 1.789, 1.5, 1.0, 1.538
        B_G = M * (2.0 / r**3 + 3.0 * Q / r**5 + (K / a1) / (r + a1)**2)
        dB_G = M * (-6.0 / r**4 - 15.0 * Q / r**6 - 2.0 * (K / a1) / (r + a1)**3)
        B_T = B_G * 1e-4
        dlnB_dr_m = (dB_G / B_G) / RSUN
        B_1au_b98_T = M * (K / a1) / (r_1au + a1)**2 * 1e-4
        np_up_over_B = (nv_1au_cm2s * 1e4 / 1.10) / B_1au_b98_T
        B_base = M * (2.0 + 3.0 * Q + (K / a1) / (1.0 + a1)**2) * 1e-4

    up = np_up_over_B * B_T / np_m3
    dln_up_dr_m = dlnB_dr_m - dln_ne_dr_m
    dup_dr_m = up * dln_up_dr_m

    Tp_K = 1e6 * (0.7 + 1.9 * (1.0 - np.exp(-((np.maximum(r, 1.02) - 1.0) / 1.0)**1.5)))
    rho_p = np_m3 * MP
    vA = B_T / np.sqrt(MU0 * rho_p)
    Op = QE * B_T / MP
    dp = vA / Op

    # Undamped WKB transverse Alfven wave speed anchored to Cranmer+07/08 116 km/s @ 2.5 Rs
    ne25_cm3, _ = ne_Te_model(2.5, model=model)
    np25 = ne25_cm3 * 1e6 / 1.10
    if model == "C":
        f25 = 1.0 + 5.5 * (1.0 - np.exp(-1.5 / 0.6)) / (1.0 + np.exp(-1.0 / 0.6))
        B25 = (B_1au_nT * 1e-9) * (r_1au**2) * 6.5 / (2.5**2 * f25)
    else:
        M, Q, K, a1 = 1.789, 1.5, 1.0, 1.538
        B25 = M * (2.0 / 2.5**3 + 3.0 * Q / 2.5**5 + (K / a1) / (2.5 + a1)**2) * 1e-4
    up25 = np_up_over_B * B25 / np25
    vA25 = B25 / np.sqrt(MU0 * np25 * MP)
    wkb_25 = (np25**(-0.25)) / (1.0 + up25 / vA25)
    v_rms = (v_rms_25_kms * 1e3) * ((np_m3**(-0.25)) / (1.0 + up / vA)) / wkb_25

    dB2 = MU0 * rho_p * v_rms**2
    vph_A = up + vA
    if len(r) >= 3:
        d_dB2_dr = np.gradient(dB2, r_m, edge_order=2)
        a_pond_p = -(1.0 / (2.0 * MU0 * rho_p)) * d_dB2_dr
        psi_p = 0.5 * (vph_A**2 - up**2) * dB2 / B_T**2
        d_psi_p_dr = np.gradient(psi_p, r_m, edge_order=2)
    else:
        a_pond_p = np.zeros_like(r)
        d_psi_p_dr = np.zeros_like(r)

    g = GMSUN / r_m**2
    Epar = -(KB / QE) * (Te_K * dln_ne_dr_m + dTe_dr_m)
    Lperp_30Mm = 3.0e7 * np.sqrt(B_base / B_T)
    eps_turb_30 = rho_p * v_rms**3 / Lperp_30Mm

    return {
        "r": r, "r_m": r_m, "model": model,
        "ne": ne, "np": np_m3, "Te": Te_K, "Tp": Tp_K,
        "B": B_T, "B_base": B_base, "dlnB_dr": dlnB_dr_m,
        "up": up, "dup_dr": dup_dr_m, "dln_up_dr": dln_up_dr_m,
        "vA": vA, "Op": Op, "dp": dp, "v_rms": v_rms, "dB2": dB2,
        "g": g, "Epar": Epar, "a_pond_p": a_pond_p, "d_psi_p_dr": d_psi_p_dr,
        "Lperp_30Mm": Lperp_30Mm, "eps_turb_30": eps_turb_30,
    }


def cranmer07_damped_background(bg0, Lperp_b_m=2.0e6, sigma_c=0.92, use_Eturb=True,
                                c_diss_mult=1.0, v25_kms=116.0):
    """
    Self-consistently damped WKB Alfven wave-action profile (Cranmer, van Ballegooijen & Edgar 2007,
    ApJS 171, 520, Eqs. 39, 44-46):
        d S_A / dr = -((u_p + v_A)/(B v_A)) * Q_A(r),   S_A = (u_p + v_A)^2 rho_p v_rms^2 / (B v_A),
        Q_A(r) = rho_p * E_turb(r) * (Z_-^2 Z_+ + Z_+^2 Z_-)/(4 L_perp),
        E_turb = 1 / (1 + t_eddy / t_ref),  t_eddy = L_perp*sqrt(3*pi)/[(1+M_A)*v_rms],
        t_ref = 1 / |dv_A/dr - v_A dlnB/dr|.
    Anchored to v_rms(2.5 Rs) = v25_kms; updates v_rms, dB2, a_pond_p, d_psi_p_dr, and Q_A_per_mass.
    """
    bg = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in bg0.items()}
    r = bg["r"]; r_m = bg["r_m"]
    up = bg["up"]; vA = bg["vA"]; B = bg["B"]; rho = bg["np"] * MP
    dlnB = bg["dlnB_dr"]
    dvA_dr = np.gradient(vA, r_m, edge_order=2)
    inv_tref = np.abs(dvA_dr - vA * dlnB)
    Lperp = Lperp_b_m * np.sqrt(bg["B_base"] / B)
    R_A = np.sqrt((1.0 - sigma_c) / (1.0 + sigma_c))
    els_fac = 2.0 * R_A * (1.0 + R_A) / ((1.0 + R_A**2)**1.5)

    def eval_bg(rq):
        return (float(np.interp(rq, r, up)), float(np.interp(rq, r, vA)),
                float(np.interp(rq, r, B)), float(np.interp(rq, r, rho)),
                float(np.interp(rq, r, Lperp)), float(np.interp(rq, r, inv_tref)))

    def rhs_lnS(rq, y):
        if c_diss_mult == 0.0:
            return [0.0]
        u_q, vA_q, B_q, rho_q, Lp_q, itr_q = eval_bg(rq)
        S = np.exp(np.clip(float(y[0]), -100.0, 100.0))
        v = np.sqrt(max(S * B_q * vA_q / ((u_q + vA_q)**2 * rho_q), 1e-10))
        Et = 1.0 / (1.0 + (Lp_q * np.sqrt(3.0 * np.pi) / ((1.0 + u_q / vA_q) * max(v, 1.0))) * itr_q) if use_Eturb else 1.0
        Q_A = c_diss_mult * rho_q * Et * els_fac * (v**3) / Lp_q
        return [-((u_q + vA_q) / (B_q * vA_q)) * Q_A / S * RSUN]

    u25, vA25, B25, rho25, _, _ = eval_bg(2.5)
    S25 = ((u25 + vA25)**2) * rho25 * ((v25_kms * 1e3)**2) / (B25 * vA25)
    sol_out = solve_ivp(rhs_lnS, (2.5, r[-1]), [np.log(S25)], t_eval=r[r >= 2.5], rtol=1e-9, atol=1e-12)
    sol_in = solve_ivp(rhs_lnS, (2.5, r[0]), [np.log(S25)], t_eval=r[r < 2.5][::-1], rtol=1e-9, atol=1e-12)
    assert sol_out.success and sol_in.success, "Cranmer+07 damped wave-action ODE failed"
    S_all = np.exp(np.concatenate([sol_in.y[0][::-1], sol_out.y[0]]))
    v_damp = np.sqrt(np.maximum(S_all * B * vA / ((up + vA)**2 * rho), 1.0))
    t_eddy = Lperp * np.sqrt(3.0 * np.pi) / ((1.0 + up / vA) * v_damp)
    Et = 1.0 / (1.0 + t_eddy * inv_tref) if use_Eturb else np.ones_like(r)
    Q_A = c_diss_mult * rho * Et * els_fac * (v_damp**3) / Lperp

    bg["v_rms"] = v_damp
    bg["dB2"] = MU0 * rho * v_damp**2
    bg["a_pond_p"] = -(1.0 / (2.0 * MU0 * rho)) * np.gradient(bg["dB2"], r_m, edge_order=2)
    vph_A = up + vA
    bg["d_psi_p_dr"] = np.gradient(0.5 * (vph_A**2 - up**2) * bg["dB2"] / B**2, r_m, edge_order=2)
    bg["Q_A_per_mass"] = Q_A / rho
    bg["Q_A"] = Q_A
    bg["S_A_norm"] = S_all / S25
    bg["E_turb"] = Et
    return bg


def compute_a_pond_ion(bg, Z, A, ui_arr):
    """Low-frequency WKB non-resonant Alfven-wave ponderomotive acceleration on minor ion (Z, A)."""
    vph = bg["up"] + bg["vA"]
    psi_i = 0.5 * (vph**2 - ui_arr**2) * bg["dB2"] / bg["B"]**2
    d_psi_i_dr = np.gradient(psi_i, bg["r_m"], edge_order=2)
    return (Z / A) * (bg["a_pond_p"] - bg["d_psi_p_dr"]) + d_psi_i_dr


def coulomb_nu_ip(np_m3, Tp_K, Ti_eff_K, du_ms, Z_i, A_i, lnL=20.0):
    """Barakat-Schunk (1982) / Burgers (1969) nonlinear ion-proton momentum exchange rate [s^-1]."""
    mi = A_i * MP
    mu = mi * MP / (mi + MP)
    alpha = np.sqrt(2.0 * KB * Tp_K / MP + 2.0 * KB * np.maximum(Ti_eff_K, 1e4) / mi)
    x = np.abs(du_ms) / np.maximum(alpha, 1.0)
    psi = np.where(
        x < 1e-3,
        1.0 - 0.6 * x**2 + (3.0 / 14.0) * x**4,
        (0.75 * np.sqrt(np.pi)) * (erf(x) - (2.0 / np.sqrt(np.pi)) * x * np.exp(-x**2)) / np.maximum(x**3, 1e-30),
    )
    pref = (16.0 * np.sqrt(np.pi) / 3.0) * (Z_i**2 * QE**4 * lnL) / ((4.0 * np.pi * EPS0)**2 * mi * mu)
    return pref * np_m3 * psi / alpha**3


# ======================================================================
# 2. COLD-PLASMA DISPERSION, RESONANCE & WARM-PLASMA DAMPING
# ======================================================================
def disp_oblique(k_bar):
    s = np.sqrt(1.0 + k_bar**2)
    return k_bar / s, 1.0 / s, 1.0 / (s**3)


def disp_parallel(k_bar):
    k2 = np.maximum(k_bar**2, 1e-24)
    w = 2.0 / (np.sqrt(1.0 + 4.0 / k2) + 1.0)
    vph = np.sqrt(np.maximum(1.0 - w, 1e-12))
    vg = (1.0 - w)**1.5 / (1.0 - 0.5 * w)
    return w, vph, vg


_RES_CACHE = {}
def solve_resonance_roots_fast(wp_vA, Om_bar, mode="O"):
    key = (round(Om_bar, 6), mode)
    if key not in _RES_CACHE:
        if mode == "O":
            k_tan = (Om_bar**(1.0 / 3.0)) / np.sqrt(1.0 - Om_bar**(2.0 / 3.0))
            wp_max = (1.0 - Om_bar**(2.0 / 3.0))**1.5
            k_tab = np.geomspace(1e-3, k_tan * (1.0 - 1e-7), 600)
            w_tab, _, _ = disp_oblique(k_tab)
        else:
            k_tan = brentq(lambda k: disp_parallel(k)[0] - k * disp_parallel(k)[2] - Om_bar, 1e-4, 50.0)
            _, _, wp_max = disp_parallel(k_tan)
            k_tab = np.geomspace(1e-3, k_tan * (1.0 - 1e-7), 600)
            w_tab, _, _ = disp_parallel(k_tab)
        wp_tab = (w_tab - Om_bar) / k_tab
        _RES_CACHE[key] = (wp_tab, k_tab, wp_max, k_tan)
    wp_tab, k_tab, wp_max, k_tan = _RES_CACHE[key]
    out = np.full_like(wp_vA, np.nan)
    ok = (wp_vA >= wp_tab[0]) & (wp_vA < wp_max - 1e-5)
    out[ok] = np.interp(wp_vA[ok], wp_tab, k_tab)
    return out, wp_max, k_tan


def warm_damping_rate_over_Op(k_bar, mode, species_states, vA_r, up_r):
    """Linear warm-plasma cyclotron damping rate gamma_s(k_bar)/Omega_p."""
    if mode == "O":
        w, _, _ = disp_oblique(k_bar)
        disp_fac = 0.25 * np.sqrt(np.pi) * ((1.0 - w**2)**2)
    else:
        w, _, _ = disp_parallel(k_bar)
        disp_fac = np.sqrt(np.pi) * ((1.0 - w)**2 / (2.0 - w))
    g_dict = {}
    g_tot_pos = np.zeros_like(k_bar)
    for sp in species_states:
        Om = sp["Z"] / sp["A"]
        wpar = np.sqrt(2.0 * KB * max(sp["Tpar"], 1e4) / (sp["A"] * MP)) / vA_r
        du = (sp["u"] - up_r) / vA_r
        R = sp["Tperp"] / max(sp["Tpar"], 1e4)
        zeta = (w - k_bar * du - Om) / np.maximum(k_bar * wpar, 1e-6)
        brack = (Om + R * (w - k_bar * du - Om)) / np.maximum(w, 1e-6)
        g_s = disp_fac * sp["abun"] * (sp["Z"]**2 / sp["A"]) / np.maximum(k_bar * wpar, 1e-6) * brack * np.exp(-np.minimum(zeta**2, 500.0))
        g_dict[sp["name"]] = g_s
        g_tot_pos += np.maximum(g_s, 0.0)
    return g_tot_pos, g_dict


def compute_self_consistent_attenuation(bg, species_profiles, mode="O", sigma_c=0.92, C_nl=1.0, k_grid=None):
    """Steady k_par-cascade flux-conserving warm-plasma multi-ion attenuation A(r, k_bar)."""
    if k_grid is None:
        k_grid = np.linspace(0.05, 1.45, 281)
    Nr, Nk = len(bg["r"]), len(k_grid)
    delta_imb = np.sqrt((1.0 - sigma_c) / (1.0 + sigma_c))
    gnl_over_Op = C_nl * delta_imb * k_grid
    active_species = list(species_profiles.keys())
    A_att = np.ones((Nr, Nk))
    k_half = np.full(Nr, k_grid[-1])
    dk = np.diff(k_grid)
    for j in range(Nr):
        states = [{
            "name": nm, "abun": SPECIES_DB[nm]["abun"], "Z": SPECIES_DB[nm]["Z"], "A": SPECIES_DB[nm]["A"],
            "Tpar": float(species_profiles[nm]["Tpar"][j]),
            "Tperp": float(species_profiles[nm]["Tperp"][j]),
            "u": float(species_profiles[nm]["u_i"][j]),
        } for nm in active_species]
        g_pos, _ = warm_damping_rate_over_Op(k_grid, mode, states, bg["vA"][j], bg["up"][j])
        integrand = (2.0 * g_pos / gnl_over_Op) / k_grid
        cum_tau = np.zeros(Nk)
        cum_tau[1:] = np.cumsum(0.5 * (integrand[:-1] + integrand[1:]) * dk)
        A_att[j] = np.exp(-np.minimum(cum_tau, 80.0))
        idx_h = np.where(A_att[j] <= 0.5)[0]
        if len(idx_h) > 0:
            k_half[j] = k_grid[idx_h[0]]
    return k_grid, A_att, k_half


# ======================================================================
# 3. UNSPLIT STEADY-STATE 1D-r x 2V GYROTROPIC FOKKER-PLANCK PDE
#    (Vectorized zero-copy banded assembly + LAPACK dgbtrf/dgbtrs)
# ======================================================================
def chang_cooper_weights(w):
    w_clip = np.clip(w, -50.0, 50.0)
    small = np.abs(w_clip) < 1e-4
    ws = np.where(small, 1.0, w_clip)
    out = 1.0 / ws - 1.0 / np.expm1(ws)
    return np.where(small, 0.5 - w_clip / 12.0 + (w_clip**3) / 720.0, out)


def build_stretched_r_grid(r_min=1.20, r_max=6.50, Nr=48, power=1.48):
    xi_edges = np.linspace(0.0, 1.0, Nr + 1)
    r_edges = r_min + (r_max - r_min) * (xi_edges**power)
    r_cent = 0.5 * (r_edges[:-1] + r_edges[1:])
    return r_cent, r_edges, np.diff(r_edges)


def _build_banded_velocity_matrices(vp, vt, dvp, dvt, dr_m, a_ext, dlnB, nu_c, up, D_coul,
                                    D_pp, D_pt, D_tt, has_cross, cross_stencil="centered"):
    """
    Vectorized assembly of all cells' velocity-space matrices directly into LAPACK banded format.
    Layout: abT[j] has shape (N, 2*kl+ku+1) in C-order so abT[j].T is zero-copy Fortran-contiguous
    (2*kl+ku+1, N) ready for lapack.dgbtrf(..., overwrite_ab=True).
    """
    M_cells = len(dr_m)
    Nvp, Nvt = len(vp), len(vt)
    N = Nvp * Nvt
    kl = ku = (Nvt + 1) if has_cross else Nvt
    off = kl + ku
    abT = np.zeros((M_cells, Nvp, Nvt, 2 * kl + ku + 1), dtype=np.float64)

    # Radial upwind diagonal: |v_par| / dr_j
    abT[:, :, :, off] += np.abs(vp)[None, :, None] / dr_m[:, None, None]

    # Optional NE-SW contour-aligned diagonal split for cross-diffusion positivity test
    if has_cross and cross_stencil == "nesw":
        D_ne_cap = np.minimum(
            D_pt,
            np.minimum((dvt / dvp) * (D_pp + D_coul[:, None, None]),
                       (dvp / dvt) * (D_tt + D_coul[:, None, None])),
        )
        D_pp_eff = D_pp - (dvp / dvt) * D_ne_cap
        D_tt_eff = D_tt - (dvt / dvp) * D_ne_cap
        D_pt_rem = D_pt - D_ne_cap
    else:
        D_ne_cap = None
        D_pp_eff = D_pp
        D_tt_eff = D_tt
        D_pt_rem = D_pt

    # Parallel Chang-Cooper flux: faces (k, m) <-> (k+1, m)
    vp_face = 0.5 * (vp[:-1] + vp[1:])
    A_p = (a_ext[:, None, None] - 0.5 * (vt[None, None, :]**2) * dlnB[:, None, None]
           - nu_c[:, None, None] * (vp_face[None, :, None] - up[:, None, None]))
    D_p = D_coul[:, None, None] + 0.5 * (D_pp_eff[:, :-1, :] + D_pp_eff[:, 1:, :])
    del_p = chang_cooper_weights(A_p * dvp / np.maximum(D_p, 1e-12 * dvp**2))
    cL_p = (A_p * (1.0 - del_p) + D_p / dvp) / dvp
    cR_p = (A_p * del_p - D_p / dvp) / dvp
    abT[:, :-1, :, off]       += cL_p
    abT[:, 1:,  :, off - Nvt] += cR_p
    abT[:, :-1, :, off + Nvt] -= cL_p
    abT[:, 1:,  :, off]       -= cR_p

    # Perpendicular mu-conserving mirror flux + Maxwellian-preserving Chang-Cooper Coulomb/QL flux
    vt_face = np.arange(1, Nvt) * dvt
    sgn_mir = vp[None, :, None] * dlnB[:, None, None]
    mir_L = np.where(sgn_mir >= 0.0, 0.5 * sgn_mir * (vt[None, None, :-1]**2 / vt_face[None, None, :]), 0.0) / dvt
    mir_R = np.where(sgn_mir <  0.0, 0.5 * sgn_mir * (vt[None, None, 1:]**2  / vt_face[None, None, :]), 0.0) / dvt
    A_coul_t = -nu_c[:, None, None] * vt_face[None, None, :]
    D_t = D_coul[:, None, None] + 0.5 * (D_tt_eff[:, :, :-1] + D_tt_eff[:, :, 1:])
    del_t = chang_cooper_weights(A_coul_t * dvt / np.maximum(D_t, 1e-12 * dvt**2))
    cL_t = mir_L + (vt_face[None, None, :] / vt[None, None, :-1]) * (A_coul_t * (1.0 - del_t) + D_t / dvt) / dvt
    cR_t = mir_R + (vt_face[None, None, :] / vt[None, None, 1:])  * (A_coul_t * del_t - D_t / dvt) / dvt
    abT[:, :, :-1, off]     += cL_t
    abT[:, :, 1:,  off - 1] += cR_t
    abT[:, :, :-1, off + 1] -= cL_t
    abT[:, :, 1:,  off]     -= cR_t

    if D_ne_cap is not None:
        W_ne = 0.25 * (D_ne_cap[:, :-1, :-1] + D_ne_cap[:, 1:, :-1] + D_ne_cap[:, :-1, 1:] + D_ne_cap[:, 1:, 1:]) * vt_face[None, None, :] / (dvp * dvt)
        c_sw = W_ne / vt[None, None, :-1]
        c_ne = W_ne / vt[None, None, 1:]
        abT[:, :-1, :-1, off]           += c_sw
        abT[:, 1:,  1:,  off - Nvt - 1] -= c_ne
        abT[:, :-1, :-1, off + Nvt + 1] -= c_sw
        abT[:, 1:,  1:,  off]           += c_ne

    if has_cross:
        D_pt_pf = 0.5 * (D_pt_rem[:, :-1, :] + D_pt_rem[:, 1:, :])
        coeff_p = -D_pt_pf[:, :, 1:-1] * vt[None, None, 1:-1] / (4.0 * dvt * dvp)
        c_p_up = coeff_p / vt[None, None, 2:]
        c_p_dn = -coeff_p / vt[None, None, :-2]
        abT[:, :-1, 2:,   off - 1]       += c_p_up
        abT[:, 1:,  2:,   off - Nvt - 1] += c_p_up
        abT[:, :-1, :-2,  off + 1]       += c_p_dn
        abT[:, 1:,  :-2,  off - Nvt + 1] += c_p_dn
        abT[:, :-1, 2:,   off + Nvt - 1] -= c_p_up
        abT[:, 1:,  2:,   off - 1]       -= c_p_up
        abT[:, :-1, :-2,  off + Nvt + 1] -= c_p_dn
        abT[:, 1:,  :-2,  off + 1]       -= c_p_dn

        D_pt_tf = 0.5 * (D_pt_rem[:, :, :-1] + D_pt_rem[:, :, 1:])
        coeff_t = -D_pt_tf[:, 1:-1, :] * vt_face[None, None, :] / (4.0 * dvp * dvt)
        c_t_B = coeff_t / vt[None, None, :-1]
        c_t_T = coeff_t / vt[None, None, 1:]
        abT[:, 2:,  :-1, off - Nvt]     += c_t_B
        abT[:, 2:,  1:,  off - Nvt - 1] += c_t_T
        abT[:, :-2, :-1, off + Nvt]     -= c_t_B
        abT[:, :-2, 1:,  off + Nvt - 1] -= c_t_T
        abT[:, 2:,  :-1, off - Nvt + 1] -= c_t_B
        abT[:, 2:,  1:,  off - Nvt]     -= c_t_T
        abT[:, :-2, :-1, off + Nvt + 1] += c_t_B
        abT[:, :-2, 1:,  off + Nvt]     += c_t_T

    return abT.reshape(M_cells, N, 2 * kl + ku + 1), kl, ku


def _banded_matvec(ab_col, kl, ku, x):
    """Exact matrix-vector product y = A x for a single LAPACK banded matrix ab_col (2*kl+ku+1, N)."""
    N = len(x)
    off = kl + ku
    y = np.zeros(N, dtype=np.float64)
    # Row r, col c: ab_col[off + r - c, c] * x[c] -> diagonal offset d = r - c in [-ku, +kl]
    for d in range(-ku, kl + 1):
        diag = ab_col[off + d]
        if d >= 0:
            y[d:] += diag[:N - d] * x[:N - d]
        else:
            y[:N + d] += diag[-d:] * x[-d:]
    return y


def solve_gyrotropic_fp(bg, A_i, Z_i, D_ql_fn, Nr_edges, vpar_range=(-350e3, 1300e3), Nvp=44,
                        vperp_max=1350e3, Nvt=32, include_pond=True, include_coulomb=True,
                        include_cross_ql=True, n_outer=8, n_bgs_per_outer=16,
                        ui_init=None, Ti_init=None, F_init=None,
                        cross_stencil="centered", compute_disc_mom_res=False):
    r = bg["r"]; Nr = len(r)
    dr_m = np.diff(Nr_edges) * RSUN
    dvp = (vpar_range[1] - vpar_range[0]) / Nvp
    vp = vpar_range[0] + (np.arange(Nvp) + 0.5) * dvp
    if np.any(np.abs(vp) < 1e-6 * dvp):
        vp = vp + 1e-4 * dvp
    dvt = vperp_max / Nvt
    vt = (np.arange(Nvt) + 0.5) * dvt
    N = Nvp * Nvt
    mi = A_i * MP

    D_pp_ql, D_pt_ql, D_tt_ql = D_ql_fn(bg, vp, vt)
    has_cross = bool(include_cross_ql and (np.max(np.abs(D_pt_ql)) > 0.0))
    if not has_cross:
        D_pt_ql = np.zeros_like(D_pt_ql)

    vp_pos = np.broadcast_to(np.maximum(vp, 0.0)[:, None], (Nvp, Nvt)).ravel()
    vp_neg = np.broadcast_to(np.maximum(-vp, 0.0)[:, None], (Nvp, Nvt)).ravel()
    pos_mask, neg_mask = vp > 0.0, vp < 0.0
    has_neg = bool(np.any(neg_mask))
    neg_flat = np.broadcast_to(neg_mask[:, None], (Nvp, Nvt)).ravel()
    inv_dr_arr = 1.0 / dr_m

    F_bc_shape = vt[None, :] * np.exp(-0.5 * mi * ((vp[:, None] - bg["up"][0])**2 + vt[None, :]**2) / (KB * bg["Tp"][0]))
    flux_in_shape = np.sum(vp[pos_mask, None] * F_bc_shape[pos_mask, :]) * dvp * dvt
    F_bc_flat = F_bc_shape.ravel()

    if F_init is not None and F_init.shape == (Nr, Nvp, Nvt):
        F = F_init.reshape(Nr, N).copy()
    else:
        F = np.empty((Nr, N), dtype=np.float64)
        for j in range(Nr):
            Fj = vt[None, :] * np.exp(-0.5 * mi * ((vp[:, None] - bg["up"][j])**2 + vt[None, :]**2) / (KB * bg["Tp"][j]))
            Fj /= max(np.sum(Fj) * dvp * dvt * bg["up"][j], 1e-30)
            F[j] = Fj.ravel()

    ui_est = bg["up"].copy() if ui_init is None else ui_init.copy()
    Ti_eff_est = bg["Tp"].copy() if Ti_init is None else Ti_init.copy()
    rhs_buf = np.empty((N, 1), dtype=np.float64, order="F")

    facs = [None] * Nr
    last_nu = np.full(Nr, -1.0)
    last_Dc = np.full(Nr, -1.0)
    last_aext = np.full(Nr, np.nan)
    kl = ku = (Nvt + 1) if has_cross else Nvt
    prev_rel = 1.0
    g_prev = None
    r_prev = None

    def solve_cell(j):
        inv_dr = inv_dr_arr[j]
        if j == 0:
            flux_out_0 = np.sum((-vp[neg_mask, None]) * F[0].reshape(Nvp, Nvt)[neg_mask, :]) * dvp * dvt
            F_prev = ((1.0 + max(flux_out_0, 0.0)) / max(flux_in_shape, 1e-30)) * F_bc_flat
        else:
            F_prev = F[j - 1]
        if j < Nr - 1:
            rhs_buf[:, 0] = (vp_pos * inv_dr) * F_prev + (vp_neg * inv_dr) * F[j + 1]
        else:
            rhs_buf[:, 0] = (vp_pos * inv_dr) * F_prev
        Fj_new, _ = lapack.dgbtrs(facs[j][0], kl, ku, rhs_buf, facs[j][1], overwrite_b=True)
        return Fj_new[:, 0]

    for outer in range(n_outer):
        nu_c = coulomb_nu_ip(bg["np"], bg["Tp"], Ti_eff_est, ui_est - bg["up"], Z_i, A_i) if include_coulomb else np.zeros(Nr)
        T_bath = bg["Tp"] + (MP / (3.0 * KB)) * (ui_est - bg["up"])**2
        D_coul = nu_c * KB * T_bath / mi
        a_pond = compute_a_pond_ion(bg, Z_i, A_i, ui_est) if include_pond else np.zeros(Nr)
        a_ext_arr = -bg["g"] + (Z_i * QE / mi) * bg["Epar"] + a_pond

        is_tight = (not include_coulomb and not include_pond) or (outer >= n_outer - 2) or (prev_rel < 6e-3)
        rtol_f = 1e-6 if is_tight else 2e-3
        if outer == 0:
            dirty = np.arange(Nr)
        else:
            d_nu = np.abs(nu_c - last_nu) > rtol_f * np.maximum(nu_c, 1e-10)
            d_Dc = np.abs(D_coul - last_Dc) > rtol_f * np.maximum(D_coul, 1.0)
            d_ae = np.abs(a_ext_arr - last_aext) > rtol_f * np.maximum(np.abs(a_ext_arr), 1.0)
            dirty = np.where(d_nu | d_Dc | d_ae)[0]

        if len(dirty) > 0:
            abT_d, kl, ku = _build_banded_velocity_matrices(
                vp, vt, dvp, dvt, dr_m[dirty], a_ext_arr[dirty], bg["dlnB_dr"][dirty],
                nu_c[dirty], bg["up"][dirty], D_coul[dirty],
                D_pp_ql[dirty], D_pt_ql[dirty], D_tt_ql[dirty], has_cross, cross_stencil,
            )
            for idx_d, j in enumerate(dirty):
                facs[j] = lapack.dgbtrf(abT_d[idx_d].T, kl, ku, overwrite_ab=True)
            last_nu[dirty] = nu_c[dirty]
            last_Dc[dirty] = D_coul[dirty]
            last_aext[dirty] = a_ext_arr[dirty]

        # Block-triangular subsonic/supersonic decomposition:
        # Coupled BGS sweeps run only on the subsonic core 0..j_sub where backward flux is active;
        # the purely supersonic outer corona j_sub+1..Nr-1 is lower block-triangular (1 forward pass).
        if has_neg:
            if outer == 0:
                for j in range(Nr):
                    F[j] = solve_cell(j)
            bf = np.sum(vp_neg[None, :] * np.maximum(F, 0.0), axis=1)
            pf = np.sum(vp_pos[None, :] * np.maximum(F, 0.0), axis=1)
            sub_idx = np.where(bf > 5e-5 * np.maximum(pf, 1e-30))[0]
            j_sub = min(int(sub_idx[-1]) + 2, Nr - 1) if len(sub_idx) > 0 else 0
        else:
            j_sub = -1

        n_sw = (int(n_bgs_per_outer * 1.4) if outer == n_outer - 1 else n_bgs_per_outer) if is_tight else min(n_bgs_per_outer, 6)
        tol_sw = 2e-6 if is_tight else max(3e-5, min(1e-3, 0.05 * prev_rel))
        if j_sub >= 0:
            for _ in range(n_sw):
                max_diff = 0.0
                for j in range(j_sub + 1):
                    Fj1 = solve_cell(j)
                    f_scale = max(float(np.max(np.abs(Fj1))), 1e-30)
                    diff = float(np.max(np.abs(Fj1 - F[j]))) / f_scale
                    if diff > max_diff:
                        max_diff = diff
                    F[j] = Fj1
                if max_diff < tol_sw:
                    break
                for j in range(j_sub - 1, -1, -1):
                    F[j] = solve_cell(j)
        for j in range(j_sub + 1, Nr):
            F[j] = solve_cell(j)
        if is_tight and has_neg and j_sub < Nr - 1:
            # One full symmetric cleanup sweep to couple the ~1e-6 outer backward tail cleanly
            for j in range(Nr - 2, -1, -1):
                F[j] = solve_cell(j)
            for j in range(Nr):
                F[j] = solve_cell(j)

        F3 = F.reshape(Nr, Nvp, Nvt)
        F3p = np.maximum(F3, 0.0)
        n_B = np.sum(F3p, axis=(1, 2)) * dvp * dvt
        ui_new = np.sum(F3p * vp[None, :, None], axis=(1, 2)) * dvp * dvt / np.maximum(n_B, 1e-30)
        Tpar_new = mi * (np.sum(F3p * (vp[None, :, None] - ui_new[:, None, None])**2, axis=(1, 2)) * dvp * dvt / np.maximum(n_B, 1e-30)) / KB
        Tperp_new = 0.5 * mi * (np.sum(F3p * (vt[None, None, :]**2), axis=(1, 2)) * dvp * dvt / np.maximum(n_B, 1e-30)) / KB
        Ti_eff_new = (2.0 * Tperp_new + Tpar_new) / 3.0
        rel_du = float(np.max(np.abs(ui_new - ui_est) / np.maximum(np.abs(ui_new), 1e4)))
        rel_dT = float(np.max(np.abs(Ti_eff_new - Ti_eff_est) / np.maximum(Ti_eff_new, 1e5)))
        prev_rel = max(rel_du, rel_dT)
        if (not include_coulomb and not include_pond) or (is_tight and outer >= 1 and rel_du < 2e-3 and rel_dT < 2e-3):
            break

        # 1-step Anderson acceleration on [u_i / 1e5, log(T_eff)]
        x_cur = np.concatenate([ui_est / 1e5, np.log(np.maximum(Ti_eff_est, 1e4))])
        g_cur = np.concatenate([ui_new / 1e5, np.log(np.maximum(Ti_eff_new, 1e4))])
        r_cur = g_cur - x_cur
        if r_prev is not None and prev_rel < 0.45:
            dr_v = r_cur - r_prev
            denom = float(np.dot(dr_v, dr_v))
            if denom > 1e-24:
                beta = float(np.clip(np.dot(r_cur, dr_v) / denom, -2.5, 0.8))
                x_next = g_cur - beta * (g_cur - g_prev)
            else:
                x_next = g_cur
        else:
            x_next = g_cur
        g_prev = g_cur; r_prev = r_cur
        ui_est = x_next[:Nr] * 1e5
        Ti_eff_est = np.exp(np.clip(x_next[Nr:], np.log(1e4), np.log(5e9)))

    F3 = F.reshape(Nr, Nvp, Nvt)
    neg_frac = float(-np.sum(np.minimum(F3, 0.0)) / max(np.sum(np.maximum(F3, 0.0)), 1e-30))
    F3p = np.maximum(F3, 0.0)
    n_B = np.sum(F3p, axis=(1, 2)) * dvp * dvt
    face_flux = np.sum(np.maximum(vp, 0.0)[None, :, None] * F3[:-1] - np.maximum(-vp, 0.0)[None, :, None] * F3[1:], axis=(1, 2)) * dvp * dvt
    u_i = np.sum(F3p * vp[None, :, None], axis=(1, 2)) * dvp * dvt / np.maximum(n_B, 1e-30)
    Tpar = mi * (np.sum(F3p * (vp[None, :, None] - u_i[:, None, None])**2, axis=(1, 2)) * dvp * dvt / np.maximum(n_B, 1e-30)) / KB
    Tperp = 0.5 * mi * (np.sum(F3p * (vt[None, None, :]**2), axis=(1, 2)) * dvp * dvt / np.maximum(n_B, 1e-30)) / KB
    n_rel = n_B * bg["B"]

    # Continuous momentum & heating moments
    du_dr = np.gradient(u_i, bg["r_m"], edge_order=2)
    a_Ppar = -(1.0 / (n_rel * mi)) * np.gradient(n_rel * KB * Tpar, bg["r_m"], edge_order=2)
    a_mir = -(KB * (Tperp - Tpar) / mi) * bg["dlnB_dr"]
    a_g = -bg["g"]; a_E = (Z_i * QE / mi) * bg["Epar"]
    a_pond_fin = compute_a_pond_ion(bg, Z_i, A_i, u_i) if include_pond else np.zeros(Nr)
    nu_fin = coulomb_nu_ip(bg["np"], bg["Tp"], (2.0 * Tperp + Tpar) / 3.0, u_i - bg["up"], Z_i, A_i) if include_coulomb else np.zeros(Nr)
    a_coul = nu_fin * (bg["up"] - u_i)
    f_fin = F3p / vt[None, None, :]
    df_dvp = np.gradient(f_fin, dvp, axis=1, edge_order=2)
    df_dvt = np.gradient(f_fin, dvt, axis=2, edge_order=2)
    a_ql = -np.sum(vt[None, None, :] * (D_pp_ql * df_dvp + D_pt_ql * df_dvt), axis=(1, 2)) * dvp * dvt / np.maximum(n_B, 1e-30)
    q_perp_ql = -np.sum((vt[None, None, :]**2) * (D_tt_ql * df_dvt + D_pt_ql * df_dvp), axis=(1, 2)) * dvp * dvt / np.maximum(n_B, 1e-30)
    q_par_ql = -np.sum(vt[None, None, :] * (vp[None, :, None] - u_i[:, None, None]) * (D_pp_ql * df_dvp + D_pt_ql * df_dvt), axis=(1, 2)) * dvp * dvt / np.maximum(n_B, 1e-30)

    disc_mom_res = None
    if compute_disc_mom_res:
        # Exact discrete matrix momentum residual on unclipped F3 using the last solved coefficients
        abT_chk, kl_c, ku_c = _build_banded_velocity_matrices(
            vp, vt, dvp, dvt, dr_m, last_aext, bg["dlnB_dr"], last_nu, bg["up"], last_Dc,
            D_pp_ql, D_pt_ql, D_tt_ql, has_cross, cross_stencil,
        )
        disc_mom_res = np.zeros(Nr)
        for j in range(1, Nr - 1):
            rhs_j = (vp_pos * inv_dr_arr[j]) * F[j - 1] + (vp_neg * inv_dr_arr[j]) * F[j + 1]
            res_j = (_banded_matvec(abT_chk[j].T, kl_c, ku_c, F[j]) - rhs_j).reshape(Nvp, Nvt)
            nB_raw = float(np.sum(F3[j]) * dvp * dvt)
            disc_mom_res[j] = float(np.sum(vp[:, None] * res_j) * dvp * dvt / max(nB_raw, 1e-30))

    return {
        "r": r, "vp": vp, "vt": vt, "F": F3p, "neg_frac": neg_frac,
        "max_face_flux_err": float(np.max(np.abs(face_flux - 1.0))),
        "u_i": u_i, "Tpar": Tpar, "Tperp": Tperp, "RT": Tperp / np.maximum(Tpar, 1.0),
        "w_par": np.sqrt(2.0 * KB * Tpar / mi), "w_perp": np.sqrt(2.0 * KB * Tperp / mi),
        "mom": {"lhs": u_i * du_dr, "rhs": a_Ppar + a_mir + a_g + a_E + a_pond_fin + a_coul + a_ql,
                "a_Ppar": a_Ppar, "a_mir": a_mir, "a_g": a_g, "a_E": a_E, "a_pond": a_pond_fin, "a_coul": a_coul, "a_ql": a_ql},
        "disc_mom_res": disc_mom_res,
        "q_perp_ql": q_perp_ql, "q_par_ql": q_par_ql,
    }


# ======================================================================
# 4. 3D AXISYMMETRIC LOS RADIATIVE-TRANSFER ENGINE (O VI + Mg X + DIRECT VDF)
# ======================================================================
def q12_OVI_1032_cm3s(Te_K):
    t = np.log10(np.clip(Te_K, 1e5, 1e7))
    return 10.0**(-0.22117 * t**2 + 2.4565 * t - 14.695)


def q12_MgX_625_rel(Te_K):
    dE_K = H_PLANCK * C_LIGHT / (KB * 624.94e-10)
    return (Te_K / 1.0e6)**(-0.5) * np.exp(-dE_K / np.maximum(Te_K, 1e5))


_N_MU_D, _N_PHI_D = 8, 12
_GL_X, _GL_W = np.polynomial.legendre.leggauss(_N_MU_D)
_PHI_D = (np.arange(_N_PHI_D) + 0.5) * (2.0 * np.pi / _N_PHI_D)
_DPHI_D = 2.0 * np.pi / _N_PHI_D
_COS_PHI_D = np.cos(_PHI_D)
_X_LOS = 15.0 * (np.linspace(0.0, 1.0, 96)**1.85)

_I_DISK_1032 = 1.94e13
_RAD_1032 = (0.02654 * 0.1325 * 1031.9261e-8 / (4.0 * np.pi * 1e5)) * _I_DISK_1032
_RAD_1037 = (0.02654 * 0.0660 * 1037.6167e-8 / (4.0 * np.pi * 1e5)) * _I_DISK_1032
_PUMP_1037 = [(0.500, 0.0, 35.0), (0.214, 171.9, 25.0), (0.171, 368.7, 25.0)]


def _interp_profile(rq, r_grid, u_kms, wp_kms, wt_kms, bg_model="C", ion_density_mode="continuity"):
    r_max = r_grid[-1]; rc = np.clip(rq, r_grid[0], r_max)
    u = np.interp(rc, r_grid, u_kms); wpar = np.interp(rc, r_grid, wp_kms); wperp = np.interp(rc, r_grid, wt_kms)
    beyond = rq > r_max
    if np.any(beyond):
        fac = r_max / rq[beyond]
        wperp[beyond] = wt_kms[-1] * (fac**0.5); wpar[beyond] = wp_kms[-1] * (fac**0.25)
    ne_cm3, Te_K = ne_Te_model(rq, model=bg_model)
    if ion_density_mode == "continuity":
        _, _, _, _, B_G = superradial_angle_and_B(np.full_like(rq, 1e-6), rq, geom=bg_model)
        ne2, _ = ne_Te_model(2.0, model=bg_model)
        _, _, _, _, B2 = superradial_angle_and_B(np.array([1e-6]), 2.0, geom=bg_model)
        u2 = float(np.interp(2.0, r_grid, u_kms))
        n_i = ((B_G / np.maximum(u, 1.0)) / (float(B2[0]) / max(u2, 1.0))) * ne2
    else:
        n_i = ne_cm3.copy()
    return u, wpar, wperp, n_i, ne_cm3, Te_K


def synthesize_ovi_los(z_Rs, r_grid, u_kms, wpar_kms, wperp_kms, vwave_kms,
                       model="C", geom="C", ion_density_mode="continuity",
                       emissivity_mode="full", w_disk_scale=1.0,
                       custom_u_fn=None, custom_w_const=None):
    v_grid = np.linspace(0.0, 1400.0, 81)
    x = _X_LOS
    r, theta, delta, b_dot_n, _ = superradial_angle_and_B(x, z_Rs, geom=geom)
    b_dot_n = np.where(x == 0.0, 0.0, np.sin(theta + delta))

    if custom_u_fn is not None:
        ne, Te = ne_Te_model(r, model=model)
        n_i = ne.copy()
        u = custom_u_fn(r)
        wperp, wpar = custom_w_const
        wperp = np.full_like(r, wperp); wpar = np.full_like(r, wpar); vw = np.zeros_like(r)
    else:
        u, wpar, wperp, n_i, ne, Te = _interp_profile(r, r_grid, u_kms, wpar_kms, wperp_kms, model, ion_density_mode)
        vw = np.where(r > r_grid[-1], vwave_kms[-1], np.interp(np.clip(r, r_grid[0], r_grid[-1]), r_grid, vwave_kms))

    w_perp2 = wperp**2 + vw**2; w_par2 = wpar**2
    q12 = q12_OVI_1032_cm3s(Te)
    j_c32 = (1.0 / (4.0 * np.pi)) * ne * n_i * q12
    j_c37 = 0.5 * j_c32

    mu_2 = u * b_dot_n
    S_22 = w_perp2 + (w_par2 - w_perp2) * (b_dot_n**2)
    inv_s22 = 1.0 / np.sqrt(np.pi * S_22)
    phi_pos = inv_s22[:, None] * np.exp(-((v_grid[None, :] - mu_2[:, None])**2) / S_22[:, None])
    phi_neg = inv_s22[:, None] * np.exp(-((v_grid[None, :] + mu_2[:, None])**2) / S_22[:, None])
    j_c32_v = j_c32[:, None] * (phi_pos + phi_neg)

    mu_min = np.sqrt(np.maximum(1.0 - 1.0 / (r**2), 0.0))
    half_s = 0.5 * (1.0 - mu_min)
    mu_d = 0.5 * (1.0 + mu_min)[:, None] + half_s[:, None] * _GL_X[None, :]
    w_mu = half_s[:, None] * _GL_W[None, :]
    sa_cp = np.sqrt(np.maximum(1.0 - mu_d**2, 0.0))[:, :, None] * _COS_PHI_D[None, None, :]
    b_dot_np = np.cos(delta)[:, None, None] * mu_d[:, :, None] + np.sin(delta)[:, None, None] * sa_cp
    np_dot_n = np.sin(theta)[:, None, None] * mu_d[:, :, None] + np.cos(theta)[:, None, None] * sa_cp
    dOmega = w_mu[:, :, None] * _DPHI_D
    p_1032 = (7.0 + 3.0 * (np_dot_n**2)) / 8.0

    mu_1 = u[:, None, None] * b_dot_np
    S_11 = w_perp2[:, None, None] + (w_par2 - w_perp2)[:, None, None] * (b_dot_np**2)
    S_12 = w_perp2[:, None, None] * np_dot_n + (w_par2 - w_perp2)[:, None, None] * b_dot_np * b_dot_n[:, None, None]
    S_1g2 = np.maximum(S_11 - (S_12**2) / S_22[:, None, None], 1.0)
    slope = S_12 / S_22[:, None, None]

    wd_ovi = 35.0 * w_disk_scale
    j_r32 = _RAD_1032 * n_i * np.sum(dOmega * p_1032 * np.exp(-(mu_1**2) / (wd_ovi**2 + S_11)) / np.sqrt(np.pi * (wd_ovi**2 + S_11)), axis=(1, 2))
    r37_ang = np.zeros_like(mu_1)
    for rel_I, v_res, wd0 in _PUMP_1037:
        wd = wd0 * w_disk_scale
        r37_ang += rel_I * np.exp(-((mu_1 - v_res)**2) / (wd**2 + S_11)) / np.sqrt(np.pi * (wd**2 + S_11))
    j_r37 = _RAD_1037 * n_i * np.sum(dOmega * r37_ang, axis=(1, 2))

    Nx, Mang = len(x), _N_MU_D * _N_PHI_D
    dOm_p = (dOmega * p_1032).reshape(Nx, Mang)
    mu1_f = mu_1.reshape(Nx, Mang); sl_f = slope.reshape(Nx, Mang)
    sig_c = (wd_ovi**2 + S_1g2).reshape(Nx, Mang); inv_sc = 1.0 / np.sqrt(np.pi * sig_c)
    wt_c = dOm_p * inv_sc
    inv_sig = 1.0 / sig_c
    # Vectorized over v_grid: (Nx, Mang, Nv) -> (Nx, Nv)
    dv_p = v_grid[None, None, :] - mu_2[:, None, None]
    dv_n = -v_grid[None, None, :] - mu_2[:, None, None]
    kp = np.sum(wt_c[:, :, None] * np.exp(-((mu1_f[:, :, None] + sl_f[:, :, None] * dv_p)**2) * inv_sig[:, :, None]), axis=1)
    kn = np.sum(wt_c[:, :, None] * np.exp(-((mu1_f[:, :, None] + sl_f[:, :, None] * dv_n)**2) * inv_sig[:, :, None]), axis=1)
    j_r32_v = _RAD_1032 * n_i[:, None] * (kp * phi_pos + kn * phi_neg)

    Ic32 = 2.0 * np.trapezoid(j_c32, x); Ir32 = 2.0 * np.trapezoid(j_r32, x)
    Ic37 = 2.0 * np.trapezoid(j_c37, x); Ir37 = 2.0 * np.trapezoid(j_r37, x)
    if emissivity_mode == "full":
        Iv = np.trapezoid(j_c32_v + j_r32_v, x, axis=0); I32, I37 = Ic32 + Ir32, Ic37 + Ir37
    elif emissivity_mode == "coll":
        Iv = np.trapezoid(j_c32_v, x, axis=0); I32, I37 = Ic32, Ic37
    else:
        Iv = np.trapezoid(j_r32_v, x, axis=0); I32, I37 = Ir32, Ir37

    yn = Iv / max(Iv[0], 1e-30)
    v2m = np.trapezoid((v_grid**2) * yn, v_grid) / max(np.trapezoid(yn, v_grid), 1e-30)
    popt, _ = curve_fit(lambda v, a, w: a * np.exp(-(v / w)**2), v_grid, yn, p0=[1.0, np.sqrt(max(2.0 * v2m, 100.0))], maxfev=2000)
    V1e = abs(float(popt[1]))
    ng_rms = float(np.sqrt(np.mean((yn - popt[0] * np.exp(-(v_grid / V1e)**2))**2)))
    return V1e, float(I32 / max(I37, 1e-30)), float(Ic32 / max(Ic32 + Ir32, 1e-30)), float(Ic37 / max(Ic37 + Ir37, 1e-30)), ng_rms


def synthesize_mgx_los(z_Rs, r_grid, u_kms, wpar_kms, wperp_kms, vwave_kms, model="C", geom="C", ion_density_mode="continuity"):
    v_grid = np.linspace(0.0, 900.0, 81)
    x = _X_LOS
    r, theta, delta, _, _ = superradial_angle_and_B(x, z_Rs, geom=geom)
    b_dot_n = np.where(x == 0.0, 0.0, np.sin(theta + delta))
    u, wpar, wperp, n_i, ne, Te = _interp_profile(r, r_grid, u_kms, wpar_kms, wperp_kms, model, ion_density_mode)
    vw = np.where(r > r_grid[-1], vwave_kms[-1], np.interp(np.clip(r, r_grid[0], r_grid[-1]), r_grid, vwave_kms))
    w_perp2 = wperp**2 + vw**2; w_par2 = wpar**2
    j_tot = ne * n_i * q12_MgX_625_rel(Te)
    mu_2 = u * b_dot_n; S_22 = w_perp2 + (w_par2 - w_perp2) * (b_dot_n**2)
    phi_sym = (1.0 / np.sqrt(np.pi * S_22))[:, None] * (
        np.exp(-((v_grid[None, :] - mu_2[:, None])**2) / S_22[:, None])
        + np.exp(-((v_grid[None, :] + mu_2[:, None])**2) / S_22[:, None])
    )
    Iv = np.trapezoid(j_tot[:, None] * phi_sym, x, axis=0)
    yn = Iv / max(Iv[0], 1e-30)
    v2m = np.trapezoid((v_grid**2) * yn, v_grid) / max(np.trapezoid(yn, v_grid), 1e-30)
    popt, _ = curve_fit(lambda v, a, w: a * np.exp(-(v / w)**2), v_grid, yn, p0=[1.0, np.sqrt(max(2.0 * v2m, 25.0))], maxfev=2000)
    return abs(float(popt[1]))


def synthesize_direct_vdf_full_ovi(z_Rs, sol, bg, geom="C", model="C", w_disk_scale=1.0,
                                   use_bimax_check=False, Nx=52, Nphi=12, Nmu_d=5, Nphi_d=8, Nv=41):
    """
    Direct non-Maxwellian 2D VDF LOS synthesis for BOTH collisional AND resonantly scattered
    O VI 1032 A and 1037 A (including C II 1037.02/1036.34 A Doppler pumping, dipole phase function,
    and analytical bivariate-Gaussian convolution over transverse Alfven-wave motions).
    Setting use_bimax_check=True replaces F_loc with a bi-Maxwellian of identical (u, w_par, w_perp)
    to verify agreement with the analytical bivariate-Gaussian engine synthesize_ovi_los.
    """
    v_grid = np.linspace(0.0, 1400.0, Nv)
    x = 15.0 * (np.linspace(0.0, 1.0, Nx)**1.85)
    r, theta, delta, _, _ = superradial_angle_and_B(x, z_Rs, geom=geom)
    b_dot_n = np.where(x == 0.0, 0.0, np.sin(theta + delta))
    sin_a = np.sqrt(np.maximum(1.0 - b_dot_n**2, 1e-8))
    r_grid = sol["r"]; vp_kms = sol["vp"] / 1e3; vt_kms = sol["vt"] / 1e3
    phi_v = (np.arange(Nphi) + 0.5) * (2.0 * np.pi / Nphi)
    c_phi = np.cos(phi_v); s_phi = np.sin(phi_v)
    ne_cm3, Te_K = ne_Te_model(r, model=model)
    q12 = q12_OVI_1032_cm3s(Te_K)
    vw_kms = np.where(r > r_grid[-1], bg["v_rms"][-1] / 1e3,
                      np.interp(np.clip(r, r_grid[0], r_grid[-1]), r_grid, bg["v_rms"] / 1e3))
    _, _, _, _, B_G = superradial_angle_and_B(np.full_like(r, 1e-6), r, geom=model)
    ne2, _ = ne_Te_model(2.0, model=model)
    _, _, _, _, B2 = superradial_angle_and_B(np.array([1e-6]), 2.0, geom=model)
    u2 = float(np.interp(2.0, r_grid, sol["u_i"] / 1e3))
    n_scale = float(ne2 * u2 / B2[0])

    gl_x, gl_w = np.polynomial.legendre.leggauss(Nmu_d)
    phi_d = (np.arange(Nphi_d) + 0.5) * (2.0 * np.pi / Nphi_d)
    dphi_d = 2.0 * np.pi / Nphi_d
    cos_phi_d = np.cos(phi_d)
    mu_min = np.sqrt(np.maximum(1.0 - 1.0 / (r**2), 0.0))
    half_s = 0.5 * (1.0 - mu_min)
    mu_d = 0.5 * (1.0 + mu_min)[:, None] + half_s[:, None] * gl_x[None, :]
    w_mu = half_s[:, None] * gl_w[None, :]
    sa_cp = np.sqrt(np.maximum(1.0 - mu_d**2, 0.0))[:, :, None] * cos_phi_d[None, None, :]
    b_dot_np = np.cos(delta)[:, None, None] * mu_d[:, :, None] + np.sin(delta)[:, None, None] * sa_cp
    np_dot_n = np.sin(theta)[:, None, None] * mu_d[:, :, None] + np.cos(theta)[:, None, None] * sa_cp
    dOmega = np.broadcast_to(w_mu[:, :, None] * dphi_d, b_dot_np.shape)
    p_1032 = (7.0 + 3.0 * (np_dot_n**2)) / 8.0

    # Orthonormal basis (b, e1, e2) with n = (b.n) b + sin(alpha) e1
    c_b = b_dot_np
    c_1 = (np_dot_n - b_dot_n[:, None, None] * c_b) / sin_a[:, None, None]
    c_2 = np.sqrt(np.maximum(1.0 - c_b**2 - c_1**2, 0.0))

    wd_ovi = 35.0 * w_disk_scale
    j_c32 = np.zeros(Nx); j_r32 = np.zeros(Nx); j_r37 = np.zeros(Nx)
    j_c32_v = np.zeros((Nx, Nv)); j_r32_v = np.zeros((Nx, Nv))

    for ix in range(Nx):
        if r[ix] <= r_grid[-1]:
            ir = min(max(int(np.searchsorted(r_grid, r[ix])), 1), len(r_grid) - 1)
            w1 = np.clip((r[ix] - r_grid[ir - 1]) / (r_grid[ir] - r_grid[ir - 1]), 0.0, 1.0)
            u_l = float(np.interp(r[ix], r_grid, sol["u_i"] / 1e3))
            if use_bimax_check:
                wp_l = float(np.interp(r[ix], r_grid, sol["w_par"] / 1e3))
                wt_l = float(np.interp(r[ix], r_grid, sol["w_perp"] / 1e3))
                F_loc = vt_kms[None, :] * np.exp(-((vp_kms[:, None] - u_l) / wp_l)**2 - (vt_kms[None, :] / wt_l)**2)
            else:
                F_loc = (1.0 - w1) * sol["F"][ir - 1] + w1 * sol["F"][ir]
            n_i_x = B_G[ix] * n_scale / max(u_l, 1.0)
        else:
            u_l = sol["u_i"][-1] / 1e3; fac = r_grid[-1] / r[ix]
            wp_l = (sol["w_par"][-1] / 1e3) * (fac**0.25); wt_l = (sol["w_perp"][-1] / 1e3) * (fac**0.5)
            n_i_x = B_G[ix] * n_scale / max(u_l, 1.0)
            F_loc = vt_kms[None, :] * np.exp(-((vp_kms[:, None] - u_l) / wp_l)**2 - (vt_kms[None, :] / wt_l)**2)

        mask = F_loc > (2e-4 * np.max(F_loc))
        w_2d = F_loc[mask]; w_2d /= np.sum(w_2d)
        vp_k = np.broadcast_to(vp_kms[:, None], F_loc.shape)[mask]
        vt_k = np.broadcast_to(vt_kms[None, :], F_loc.shape)[mask]
        w_s = np.repeat(w_2d / Nphi, Nphi)
        v2_0 = (vp_k[:, None] * b_dot_n[ix] + vt_k[:, None] * sin_a[ix] * c_phi[None, :]).ravel()
        vp_s = np.repeat(vp_k, Nphi)
        vt_c = (vt_k[:, None] * c_phi[None, :]).ravel()
        vt_s = (vt_k[:, None] * s_phi[None, :]).ravel()

        vw = vw_kms[ix]
        S22_w = max((vw * sin_a[ix])**2, 100.0)
        inv_s22 = 1.0 / np.sqrt(np.pi * S22_w)
        j_c32[ix] = (1.0 / (4.0 * np.pi)) * ne_cm3[ix] * n_i_x * q12[ix]
        phi_p = inv_s22 * np.exp(-((v_grid[None, :] - v2_0[:, None])**2) / S22_w)
        phi_n = inv_s22 * np.exp(-((v_grid[None, :] + v2_0[:, None])**2) / S22_w)
        j_c32_v[ix] = j_c32[ix] * (w_s @ (phi_p + phi_n))

        cb_a = c_b[ix].ravel(); c1_a = c_1[ix].ravel(); c2_a = c_2[ix].ravel()
        dOm_a = dOmega[ix].ravel(); dOm_p = (dOmega[ix] * p_1032[ix]).ravel()
        v1_0 = vp_s[:, None] * cb_a[None, :] + vt_c[:, None] * c1_a[None, :] + vt_s[:, None] * c2_a[None, :]
        S11_w = (vw**2) * np.maximum(1.0 - cb_a**2, 0.0)
        sig32_tot = wd_ovi**2 + S11_w
        K32_tot = np.exp(-(v1_0**2) / sig32_tot[None, :]) @ (dOm_p / np.sqrt(np.pi * sig32_tot))
        j_r32[ix] = _RAD_1032 * n_i_x * float(w_s @ K32_tot)

        K37_tot = np.zeros(len(w_s))
        for rel_I, v_res, wd0 in _PUMP_1037:
            wd = wd0 * w_disk_scale
            sig_k = wd**2 + S11_w
            K37_tot += rel_I * (np.exp(-((v1_0 - v_res)**2) / sig_k[None, :]) @ (dOm_a / np.sqrt(np.pi * sig_k)))
        j_r37[ix] = _RAD_1037 * n_i_x * float(w_s @ K37_tot)

        if j_r32[ix] < 1e-5 * max(j_c32[ix], j_r32[0]):
            continue
        sl_a = c1_a / sin_a[ix]
        sig_c = wd_ovi**2 + (vw**2) * (c2_a**2)
        wt_a = dOm_p / np.sqrt(np.pi * sig_c)
        inv_sc = 1.0 / sig_c
        cut = 3.6 * np.sqrt(S22_w)
        for iv in range(Nv):
            v0 = v_grid[iv]; acc = 0.0
            mp = np.abs(v0 - v2_0) < cut
            if np.any(mp):
                arg = v1_0[mp] + (v0 - v2_0[mp])[:, None] * sl_a[None, :]
                acc += float((w_s[mp] * phi_p[mp, iv]) @ (np.exp(-(arg**2) * inv_sc[None, :]) @ wt_a))
            mn = np.abs(-v0 - v2_0) < cut
            if np.any(mn):
                arg = v1_0[mn] + (-v0 - v2_0[mn])[:, None] * sl_a[None, :]
                acc += float((w_s[mn] * phi_n[mn, iv]) @ (np.exp(-(arg**2) * inv_sc[None, :]) @ wt_a))
            j_r32_v[ix, iv] = _RAD_1032 * n_i_x * acc

    Ic32 = 2.0 * np.trapezoid(j_c32, x); Ir32 = 2.0 * np.trapezoid(j_r32, x)
    Ic37 = 0.5 * Ic32
    I32 = Ic32 + Ir32; I37 = Ic37 + 2.0 * np.trapezoid(j_r37, x)

    def fit_w(Iv):
        yn = Iv / max(Iv[0], 1e-30)
        v2m = np.trapezoid((v_grid**2) * yn, v_grid) / max(np.trapezoid(yn, v_grid), 1e-30)
        popt, _ = curve_fit(lambda v, a, w: a * np.exp(-(v / w)**2), v_grid, yn, p0=[1.0, np.sqrt(max(2.0 * v2m, 100.0))], maxfev=2000)
        return abs(float(popt[1]))

    V_full = fit_w(np.trapezoid(j_c32_v + j_r32_v, x, axis=0))
    V_coll = fit_w(np.trapezoid(j_c32_v, x, axis=0))
    V_res = fit_w(np.trapezoid(j_r32_v, x, axis=0))
    return V_full, V_coll, V_res, float(I32 / max(I37, 1e-30)), float(Ic32 / max(I32, 1e-30)), float(Ic37 / max(I37, 1e-30))




def score_dataset(ovi_c, mgx_c, V_list, R_list, M_list, fV=0.0, fR=0.0, fM=0.0):
    cV = sum(((ovi_c[z][0] - vo)**2) / (dv**2 + (fV * vo)**2) for (z, vo, dv, _) in V_list)
    cR = sum(((ovi_c[z][1] - ro)**2) / (dr**2 + (fR * ro)**2) for (z, ro, dr, _) in R_list)
    cM = sum(((mgx_c[z]    - vo)**2) / (dv**2 + (fM * vo)**2) for (z, vo, dv, _) in M_list)
    return cV, cR, cM, cV + cR, cV + cR + cM


def replicate_scatter_floor(pts, f_sys=0.0, tol=0.015):
    rs = np.array([p[0] for p in pts]); vs = np.array([p[1] for p in pts])
    es = np.sqrt(np.array([p[2] for p in pts])**2 + (f_sys * vs)**2)
    order = np.argsort(rs)
    groups = []
    for idx in order:
        if not groups or rs[idx] - rs[groups[-1][0]] > tol:
            groups.append([idx])
        else:
            groups[-1].append(idx)
    tot, dof = 0.0, 0
    for g in groups:
        if len(g) >= 2:
            v = vs[g]; e = es[g]; w = 1.0 / e**2
            mu = np.sum(w * v) / np.sum(w)
            tot += float(np.sum(((v - mu) / e)**2))
            dof += len(g) - 1
    return tot, dof


def solve_f_rep(pts, tol=0.015):
    c0, dof = replicate_scatter_floor(pts, 0.0, tol)
    if c0 <= dof:
        return 0.0, c0, dof
    return float(brentq(lambda x: replicate_scatter_floor(pts, x, tol)[0] - dof, 0.0, 1.0)), c0, dof


def solve_f_misfit(ovi_c, mgx_c, V_list, R_list, M_list, n_params=1):
    dof = len(V_list) + len(R_list) + len(M_list) - n_params
    c0 = score_dataset(ovi_c, mgx_c, V_list, R_list, M_list)[4]
    if c0 <= dof:
        return 0.0
    return float(brentq(lambda x: score_dataset(ovi_c, mgx_c, V_list, R_list, M_list, x, x, x)[4] - dof, 0.0, 2.0))


def evaluate_all_observables(sol_O5, sol_Mg9, bg, model="C", geom="C", ion_density_mode="continuity",
                             f_rep_full=(0.081, 0.0, 0.067)):
    r_g, vw = bg["r"], bg["v_rms"] / 1e3
    uO, wpO, wtO = sol_O5["u_i"] / 1e3, sol_O5["w_par"] / 1e3, sol_O5["w_perp"] / 1e3
    uM, wpM, wtM = sol_Mg9["u_i"] / 1e3, sol_Mg9["w_par"] / 1e3, sol_Mg9["w_perp"] / 1e3
    ovi_c = {z: synthesize_ovi_los(z, r_g, uO, wpO, wtO, vw, model, geom, ion_density_mode) for z in _Z_ALL_OVI}
    mgx_c = {}
    for (z, _, _, _) in UVCS_MGX:
        if z not in mgx_c:
            mgx_c[z] = synthesize_mgx_los(z, r_g, uM, wpM, wtM, vw, model, geom, ion_density_mode)

    cV14, cR14, cM, cO28, c36 = score_dataset(ovi_c, mgx_c, CRANMER08_T1_V14, CRANMER08_T1_R14, UVCS_MGX)
    cV29, cR31, _,  cO60, c68 = score_dataset(ovi_c, mgx_c, CRANMER08_GE2_V29, CRANMER08_GE2_R31, UVCS_MGX)
    cV50, cR52, _,  cO102, c110 = score_dataset(ovi_c, mgx_c, CRANMER08_FULL_OVI_V50, CRANMER08_FULL_OVI_R52, UVCS_MGX)
    rV, rR, rM, rO, r110 = score_dataset(ovi_c, mgx_c, CRANMER08_FULL_OVI_V50, CRANMER08_FULL_OVI_R52, UVCS_MGX,
                                         f_rep_full[0], f_rep_full[1], f_rep_full[2])
    c1 = 0.0
    ovi_p = []
    for (z, Vo, dV, Ro, dR, _, _) in CRANMER08_OVI:
        Vl, Rl, cf32, cf37, ng = ovi_c[z]
        V1 = float(np.hypot(np.interp(z, r_g, wtO), np.interp(z, r_g, vw)))
        c1 += ((V1 - Vo) / dV)**2
        ovi_p.append((z, Vo, dV, Vl, V1, Ro, dR, Rl, cf32, cf37, ng))
    mgx_p = [(z, Vo, dV, mgx_c[z], src) for (z, Vo, dV, src) in UVCS_MGX]
    return {
        "chi2_ovi_V": cV14, "chi2_ovi_R": cR14, "chi2_ovi_28": cO28, "chi2_ovi_1pt": c1,
        "chi2_mgx_V": cM, "chi2_36": c36,
        "chi2_68_V": cV29, "chi2_68_R": cR31, "chi2_68_ovi": cO60, "chi2_68": c68,
        "chi2_110_V": cV50, "chi2_110_R": cR52, "chi2_110_ovi": cO102, "chi2_110": c110,
        "chi2_110_lowV": cV50 - cV29, "chi2_110_lowR": cR52 - cR31,
        "chi2_110_repV": rV, "chi2_110_repR": rR, "chi2_110_repM": rM, "chi2_110_repO": rO, "chi2_110_rep": r110,
        "ovi_c": ovi_c, "mgx_c": mgx_c, "ovi_preds": ovi_p, "mgx_preds": mgx_p,
    }


# ======================================================================
# 5. PHYSICAL HEATING OPERATORS (PCW, STOCHASTIC, ISOTROPIC)
# ======================================================================
def make_pcw_ql_fn(P_ref, A_i, Z_i, f_P=0.0, eta_O=3.2, eta_P=1.5, k_grid=None,
                   A_att_O=None, A_att_P=None, radial_law="kolm", k_cut_fallback=0.85):
    Om_bar = Z_i / A_i; k_ref = 0.35; sp_fac = ((Z_i / A_i) / (5.0 / 16.0))**2
    def D_fn(bg, vp, vt):
        Nr = len(bg["r"])
        D_pp = np.zeros((Nr, len(vp), len(vt))); D_pt = np.zeros_like(D_pp); D_tt = np.zeros_like(D_pp)
        v25 = float(np.interp(2.5, bg["r"], bg["v_rms"]))
        B25 = float(np.interp(2.5, bg["r"], bg["B"]))
        Op25 = float(np.interp(2.5, bg["r"], bg["Op"]))
        if radial_law == "kolm":
            rprof = ((bg["v_rms"] / v25)**3) * np.sqrt(bg["B"] / B25)
        elif radial_law == "const_frac":
            rprof = (bg["Op"] / Op25) * ((bg["v_rms"] / v25)**2)
        elif radial_law == "c07_damped":
            q25 = float(np.interp(2.5, bg["r"], bg["Q_A_per_mass"]))
            rprof = bg["Q_A_per_mass"] / q25
        else:
            raise ValueError(radial_law)
        for j in range(Nr):
            wp_vA = (vp - bg["up"][j]) / bg["vA"][j]
            sc = P_ref * sp_fac * rprof[j]
            for mode, wt, eta, A_att in [("O", 1.0 - f_P, eta_O, A_att_O), ("P", f_P, eta_P, A_att_P)]:
                if wt <= 0.0: continue
                k_res, _, _ = solve_resonance_roots_fast(wp_vA, Om_bar, mode=mode)
                valid = (np.isfinite(k_res) & (k_res >= k_grid[0]) & (k_res <= k_grid[-1])) if (A_att is not None and k_grid is not None) else (np.isfinite(k_res) & (k_res <= k_cut_fallback))
                if not np.any(valid): continue
                kv = k_res[valid]
                wv, vphv, vgv = disp_oblique(kv) if mode == "O" else disp_parallel(kv)
                att_v = np.interp(kv, k_grid, A_att[j]) if (A_att is not None and k_grid is not None) else 1.0
                D0_v = wt * sc * att_v * ((kv / k_ref)**(-eta)) / np.maximum(np.abs(vgv - wp_vA[valid]), 0.05)
                gp = Om_bar / wv
                gt = (vt[None, :] / bg["vA"][j]) / vphv[:, None]
                D_tt[j, valid, :] += (D0_v * gp**2)[:, None]
                D_pt[j, valid, :] += (D0_v * gp)[:, None] * gt
                D_pp[j, valid, :] += D0_v[:, None] * (gt**2)
        return D_pp, D_pt, D_tt
    return D_fn


def solve_coupled_pcw(bg, r_e, P_ref, f_P=0.0, eta_O=3.2, eta_P=1.5, active_depletion=True,
                      sigma_c=0.92, radial_law="kolm", n_couple=3, Nvp=44, Nvt=32,
                      compute_disc_mom_res_O5=False, fit_only=False, warm_state=None,
                      return_warm=False):
    k_grid = np.linspace(0.05, 1.45, 281)
    def ip(): return {"Tpar": bg["Tp"].copy(), "Tperp": bg["Tp"].copy(), "u_i": bg["up"].copy()}
    if warm_state is not None:
        profs = {k: {mk: mv.copy() for mk, mv in v.items()} for k, v in warm_state["profs"].items()}
        F_prev = dict(warm_state["F"])
    else:
        profs = {"p": {"Tpar": bg["Tp"].copy(), "Tperp": bg["Tp"] * 1.3, "u_i": bg["up"].copy()},
                 "He2+": ip(), "O6+": ip(), "O5+": ip(), "Mg9+": ip(), "Fe9+": ip()}
        F_prev = {}
    A_O = A_P = None; khO = np.full(len(bg["r"]), 0.85); khP = khO.copy()
    sols = {}
    n_it = (2 if (warm_state is not None and active_depletion and fit_only) else n_couple) if active_depletion else 1
    for ci in range(n_it):
        if active_depletion:
            k_grid, A_O, khO = compute_self_consistent_attenuation(bg, profs, "O", sigma_c, 1.0, k_grid)
            if f_P > 0.0:
                _, A_P, khP = compute_self_consistent_attenuation(bg, profs, "P", sigma_c, 1.0, k_grid)
        is_last = (ci == n_it - 1)
        if is_last:
            sp_list = ["O5+", "Mg9+"] if fit_only else (["O5+", "Mg9+", "O6+", "He2+"] if active_depletion else ["O5+", "Mg9+", "He2+"])
        else:
            sp_list = ["O6+", "He2+", "O5+"]
        nvp_i, nvt_i = (Nvp, Nvt) if is_last else (28, 20)
        n_out = 7 if is_last else 3
        n_bgs = 14 if is_last else 8
        for nm in sp_list:
            sp = SPECIES_DB[nm]
            D_fn = make_pcw_ql_fn(P_ref, sp["A"], sp["Z"], f_P, eta_O, eta_P,
                                  k_grid if active_depletion else None,
                                  A_O if active_depletion else None,
                                  A_P if active_depletion else None, radial_law)
            vpr, vpm = ((-400e3, 1400e3), 1400e3) if nm == "He2+" else (((-300e3, 1100e3), 1100e3) if nm == "Mg9+" else ((-350e3, 1300e3), 1350e3))
            has_w = (ci > 0) or (warm_state is not None)
            ui0 = profs[nm]["u_i"] if has_w else None
            Ti0 = (2.0 * profs[nm]["Tperp"] + profs[nm]["Tpar"]) / 3.0 if has_w else None
            F0 = None
            if nm in sols and sols[nm]["F"].shape == (len(bg["r"]), nvp_i, nvt_i):
                F0 = sols[nm]["F"]
            elif (nm, nvp_i, nvt_i) in F_prev:
                F0 = F_prev[(nm, nvp_i, nvt_i)]
            sol = solve_gyrotropic_fp(
                bg, sp["A"], sp["Z"], D_fn, r_e, vpr, nvp_i, vpm, nvt_i,
                True, True, True, n_out, n_bgs, ui0, Ti0, F0,
                compute_disc_mom_res=(compute_disc_mom_res_O5 and is_last and nm == "O5+"),
            )
            sols[nm] = sol
            profs[nm] = {"Tpar": sol["Tpar"], "Tperp": sol["Tperp"], "u_i": sol["u_i"]}
            F_prev[(nm, nvp_i, nvt_i)] = sol["F"]
    if active_depletion and not fit_only:
        k_grid, A_O, khO = compute_self_consistent_attenuation(bg, profs, "O", sigma_c, 1.0, k_grid)
        if f_P > 0.0:
            _, A_P, khP = compute_self_consistent_attenuation(bg, profs, "P", sigma_c, 1.0, k_grid)
    att = {"k_grid": k_grid, "A_O": A_O, "A_P": A_P, "khO": khO, "khP": khP}
    if return_warm:
        return sols, att, {"profs": profs, "F": F_prev}
    return sols, att


def solve_stochastic_fp(bg, A_i, Z_i, r_e, mode_stoch, c1, c2, Lb, slope_a, sigma_c=0.92, amp=1.0,
                        Nvp=44, Nvt=32, warm_sol=None):
    Om_i = (Z_i / A_i) * bg["Op"]
    Lperp = Lb * np.sqrt(bg["B_base"] / bg["B"])
    rho_p = np.sqrt(2.0 * KB * bg["Tp"] / MP) / bg["Op"]
    w_th = np.sqrt(2.0 * KB * bg["Tp"] / (A_i * MP))
    w_est = warm_sol["w_perp"].copy() if warm_sol is not None else np.maximum(w_th, 0.8 * bg["v_rms"])
    sol = warm_sol
    in_fine = (warm_sol is not None)
    max_it = 14 if warm_sol is not None else 11
    tol_fin = 2.0e-3 if warm_sol is not None else 6.0e-3
    for it in range(max_it):
        rho_i = w_est / Om_i
        if mode_stoch == "johnston_hb":
            lam_hb = rho_p * ((1.0 - sigma_c)**(-0.25))
            eps_i = ((rho_i / lam_hb)**(1.0 / 3.0)) * (amp * bg["v_rms"] * ((lam_hb / Lperp)**slope_a) / np.maximum(w_est, 1e3))
        else:
            eps_i = (amp * bg["v_rms"] * ((rho_i / Lperp)**slope_a)) / np.maximum(w_est, 1e3)
        D_r = 0.5 * c1 * Om_i * (w_est**2) * (eps_i**3) * np.exp(-c2 / np.maximum(eps_i, 1e-4))
        def D_fn(b, vp, vt, Dr=D_r):
            sh = (len(b["r"]), len(vp), len(vt))
            return np.zeros(sh), np.zeros(sh), np.broadcast_to(Dr[:, None, None], sh).copy()
        is_tiny = float(np.max(D_r)) < 1e2
        is_fin = in_fine or (it >= 8) or is_tiny
        nvp_i, nvt_i = (Nvp, Nvt) if is_fin else (28, 20)
        ui0 = sol["u_i"] if sol is not None else None
        Ti0 = (2.0 * sol["Tperp"] + sol["Tpar"]) / 3.0 if sol is not None else None
        F0 = sol["F"] if (sol is not None and sol["F"].shape == (len(bg["r"]), nvp_i, nvt_i)) else None
        sol = solve_gyrotropic_fp(bg, A_i, Z_i, D_fn, r_e, (-350e3, 1250e3), nvp_i, 1350e3, nvt_i,
                                  True, True, False, 7 if is_fin else 3, 14 if is_fin else 8, ui0, Ti0, F0)
        rel = float(np.max(np.abs(sol["w_perp"] - w_est) / np.maximum(sol["w_perp"], 1e4)))
        w_est = 0.40 * sol["w_perp"] + 0.60 * w_est
        if is_fin and ((rel < tol_fin and (warm_sol is None or it >= 1)) or is_tiny):
            break
        if (not is_fin) and it >= 3 and rel < 2.0e-2:
            in_fine = True
    return sol


def solve_isotropic_fp(bg, A_i, Z_i, r_e, D_iso_ref, Nvp=44, Nvt=32, warm_sol=None):
    v25 = float(np.interp(2.5, bg["r"], bg["v_rms"])); B25 = float(np.interp(2.5, bg["r"], bg["B"]))
    Dr = D_iso_ref * ((bg["v_rms"] / v25)**3) * np.sqrt(bg["B"] / B25)
    def D_fn(b, vp, vt):
        sh = (len(b["r"]), len(vp), len(vt)); D3 = np.broadcast_to(Dr[:, None, None], sh).copy()
        return D3, np.zeros(sh), D3
    ui0 = warm_sol["u_i"] if warm_sol is not None else None
    Ti0 = (2.0 * warm_sol["Tperp"] + warm_sol["Tpar"]) / 3.0 if warm_sol is not None else None
    F0 = warm_sol["F"] if warm_sol is not None else None
    return solve_gyrotropic_fp(bg, A_i, Z_i, D_fn, r_e, (-350e3, 1250e3), Nvp, 1350e3, Nvt,
                               True, True, False, 8, 16, ui0, Ti0, F0)


# ======================================================================
# 5B. SEPARATE WAVE-AMPLITUDE OPTIMIZER (EVERY MODEL x EVERY DATASET)
# ======================================================================
MODEL_SPECS = [
    # Undamped WKB Model C cyclotron models
    {"key": "M1a",      "label": "M1a Oblique passive (etaO=3.2)",      "kind": "pcw", "bg_key": "C",     "mod": "C", "p_init": 3.1e7, "f_P": 0.0,  "eta_O": 3.2, "eta_P": 1.5, "active": False, "sc": 0.92,  "rlaw": "kolm"},
    {"key": "M1b",      "label": "M1b Oblique ACTIVE (etaO=3.2,sc=.92)","kind": "pcw", "bg_key": "C",     "mod": "C", "p_init": 3.1e7, "f_P": 0.0,  "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "kolm"},
    {"key": "M1c",      "label": "M1c Oblique ACTIVE (etaO=4.0,sc=.92)","kind": "pcw", "bg_key": "C",     "mod": "C", "p_init": 3.0e7, "f_P": 0.0,  "eta_O": 4.0, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "kolm"},
    {"key": "M1b_96",   "label": "M1b ACTIVE high-imb (sc=0.96)",       "kind": "pcw", "bg_key": "C",     "mod": "C", "p_init": 3.1e7, "f_P": 0.0,  "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.96,  "rlaw": "kolm"},
    {"key": "M1b_985",  "label": "M1b ACTIVE high-imb (sc=0.985)",      "kind": "pcw", "bg_key": "C",     "mod": "C", "p_init": 3.1e7, "f_P": 0.0,  "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.985, "rlaw": "kolm"},
    {"key": "M2",       "label": "M2  Hybrid ACTIVE (fP=0.30,sc=.92)",  "kind": "pcw", "bg_key": "C",     "mod": "C", "p_init": 3.2e7, "f_P": 0.30, "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "kolm"},
    {"key": "M3a",      "label": "M3a PurePar passive (etaP=1.5)",      "kind": "pcw", "bg_key": "C",     "mod": "C", "p_init": 3.2e7, "f_P": 1.0,  "eta_O": 3.2, "eta_P": 1.5, "active": False, "sc": 0.92,  "rlaw": "kolm"},
    {"key": "M3b",      "label": "M3b PurePar ACTIVE (etaP=1.5,sc=.92)","kind": "pcw", "bg_key": "C",     "mod": "C", "p_init": 3.3e7, "f_P": 1.0,  "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "kolm"},
    # Constant resonant fraction (LawC: Op * v_rms^2)
    {"key": "LawC_O",   "label": "LawC Oblique (Op*v^2, etaO=3.2)",     "kind": "pcw", "bg_key": "C",     "mod": "C", "p_init": 1.9e7, "f_P": 0.0,  "eta_O": 3.2, "eta_P": 1.5, "active": False, "sc": 0.92,  "rlaw": "const_frac"},
    {"key": "LawC_P",   "label": "LawC PurePar (Op*v^2, etaP=1.5)",     "kind": "pcw", "bg_key": "C",     "mod": "C", "p_init": 2.0e7, "f_P": 1.0,  "eta_O": 3.2, "eta_P": 1.5, "active": False, "sc": 0.92,  "rlaw": "const_frac"},
    # Undamped WKB Model R cyclotron models
    {"key": "M1bR",     "label": "M1b-R Oblique ACTIVE (etaO=3.2)",     "kind": "pcw", "bg_key": "R",     "mod": "R", "p_init": 2.7e7, "f_P": 0.0,  "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "kolm"},
    {"key": "M1cR",     "label": "M1c-R Oblique ACTIVE (etaO=4.0)",     "kind": "pcw", "bg_key": "R",     "mod": "R", "p_init": 2.6e7, "f_P": 0.0,  "eta_O": 4.0, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "kolm"},
    {"key": "M2R",      "label": "M2-R  Hybrid ACTIVE  (fP=0.30)",      "kind": "pcw", "bg_key": "R",     "mod": "R", "p_init": 2.8e7, "f_P": 0.30, "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "kolm"},
    {"key": "M3bR",     "label": "M3b-R PurePar ACTIVE (etaP=1.5)",     "kind": "pcw", "bg_key": "R",     "mod": "R", "p_init": 3.1e7, "f_P": 1.0,  "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "kolm"},
    # Damped Cranmer+2007 wave-action models (Model C & Model R)
    {"key": "C07_C25O", "label": "C07-C Damp(2.5Mm,Et=on) Obl 3.2",     "kind": "pcw", "bg_key": "C_d25", "mod": "C", "p_init": 3.2e7, "f_P": 0.0,  "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "c07_damped"},
    {"key": "C07_C25P", "label": "C07-C Damp(2.5Mm,Et=on) Par 1.5",     "kind": "pcw", "bg_key": "C_d25", "mod": "C", "p_init": 3.4e7, "f_P": 1.0,  "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "c07_damped"},
    {"key": "C07_C20O", "label": "C07-C Damp(2.0Mm,Et=on) Obl 3.2",     "kind": "pcw", "bg_key": "C_d20", "mod": "C", "p_init": 2.7e7, "f_P": 0.0,  "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "c07_damped"},
    {"key": "C07_C20P", "label": "C07-C Damp(2.0Mm,Et=on) Par 1.5",     "kind": "pcw", "bg_key": "C_d20", "mod": "C", "p_init": 2.9e7, "f_P": 1.0,  "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "c07_damped"},
    {"key": "C07_C37O", "label": "C07-C Damp(3.7Mm,Et=off) Obl 3.2",    "kind": "pcw", "bg_key": "C_d37", "mod": "C", "p_init": 2.0e7, "f_P": 0.0,  "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "c07_damped"},
    {"key": "C07_C37P", "label": "C07-C Damp(3.7Mm,Et=off) Par 1.5",    "kind": "pcw", "bg_key": "C_d37", "mod": "C", "p_init": 2.1e7, "f_P": 1.0,  "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "c07_damped"},
    {"key": "C07_R50O", "label": "C07-R Damp(5.0Mm,Et=off) Obl 3.2",    "kind": "pcw", "bg_key": "R_d50", "mod": "R", "p_init": 2.1e7, "f_P": 0.0,  "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "c07_damped"},
    {"key": "C07_R50O4","label": "C07-R Damp(5.0Mm,Et=off) Obl 4.0",    "kind": "pcw", "bg_key": "R_d50", "mod": "R", "p_init": 2.0e7, "f_P": 0.0,  "eta_O": 4.0, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "c07_damped"},
    {"key": "C07_R50P", "label": "C07-R Damp(5.0Mm,Et=off) Par 1.5",    "kind": "pcw", "bg_key": "R_d50", "mod": "R", "p_init": 2.3e7, "f_P": 1.0,  "eta_O": 3.2, "eta_P": 1.5, "active": True,  "sc": 0.92,  "rlaw": "c07_damped"},
    # Stochastic heating (free wave amplitude boost)
    {"key": "M4b",      "label": "M4b Stoch. Chandran10 (a=1/4, 5Mm)",  "kind": "stoch","bg_key": "C",    "mod": "C", "p_init": 2.00,  "mst": "chandran_boldyrev", "c1": 0.75, "c2": 0.15, "Lb": 5.0e6, "sl": 0.25},
    {"key": "M4c",      "label": "M4c Stoch. Johnston+25 HB (5Mm)",     "kind": "stoch","bg_key": "C",    "mod": "C", "p_init": 1.45,  "mst": "johnston_hb",       "c1": 2.83, "c2": 0.13, "Lb": 5.0e6, "sl": 0.25},
    # Isotropic heating (free diffusion amplitude)
    {"key": "M5_C",     "label": "M5-C Isotropic Model C",              "kind": "iso",  "bg_key": "C",    "mod": "C", "p_init": 5.0e7},
    {"key": "M5_R",     "label": "M5-R Isotropic Model R",              "kind": "iso",  "bg_key": "R",    "mod": "R", "p_init": 5.0e7},
]

_OPT_DATASETS = ["chi2_36", "chi2_68", "chi2_110_rep", "chi2_110"]
_PWR_KEYS = {"M1c", "M1b", "M2", "M3b", "C07_C20O", "C07_C20P", "C07_C25O", "C07_C25P"}

_WORKER_STATE = {}


def _detect_workers(cap=16):
    """Detect available CPUs (respecting Linux cgroup v2 quota) and cap <= 16 (<= 32)."""
    n = os.cpu_count() or 1
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            parts = f.read().strip().split()
            if parts[0] != "max":
                n = min(n, max(1, int(round(int(parts[0]) / int(parts[1])))))
    except Exception:
        pass
    return max(1, min(cap, 32, n))


def _init_opt_worker():
    r_c, r_e, _ = build_stretched_r_grid(1.20, 6.50, Nr=48, power=1.48)
    bgC = polar_background(r_c, model="C")
    bgR = polar_background(r_c, model="R")
    f_rep = (
        solve_f_rep(CRANMER08_FULL_OVI_V50, tol=0.015)[0],
        solve_f_rep(CRANMER08_FULL_OVI_R52, tol=0.015)[0],
        solve_f_rep(UVCS_MGX, tol=0.015)[0],
    )
    _WORKER_STATE.update({
        "r_c": r_c, "r_e": r_e, "f_rep": f_rep,
        "bgs": {
            "C": bgC, "R": bgR,
            "C_d25": cranmer07_damped_background(bgC, 2.5e6, 0.92, True),
            "C_d20": cranmer07_damped_background(bgC, 2.0e6, 0.92, True),
            "C_d37": cranmer07_damped_background(bgC, 3.7e6, 0.92, False),
            "R_d50": cranmer07_damped_background(bgR, 5.0e6, 0.92, False),
        },
    })


def _extract_diag(sO, sM, bg, r_c, ev, sols_full=None, att_full=None, spec=None, bgC=None):
    """Extract lightweight scalar diagnostics + ovi_c/mgx_c without returning huge 3D VDF arrays."""
    u25 = float(np.interp(2.5, r_c, sO["u_i"]) / 1e3)
    Tp25 = float(np.interp(2.5, r_c, sO["Tperp"]) / 1e6)
    Tpar25 = float(np.interp(2.5, r_c, sO["Tpar"]) / 1e6)
    TpO20 = float(np.interp(2.0, r_c, sO["Tperp"]) / 1e6)
    TpM20 = float(np.interp(2.0, r_c, sM["Tperp"]) / 1e6)
    diag = {
        "u25": u25, "Tp25": Tp25, "Tpar25": Tpar25, "RT25": Tp25 / max(Tpar25, 1e-6),
        "TA_OM20": (TpO20 / 16.0) / max(TpM20 / 24.0, 1e-6),
        "mg135": float(ev["mgx_preds"][0][3]), "mg150": float(ev["mgx_preds"][1][3]),
        "mg200": float(ev["mgx_preds"][3][3]), "v363": float(ev["ovi_preds"][-1][3]),
        "TpHe25": None, "kh25": None, "pwr": None,
    }
    if sols_full is not None and "He2+" in sols_full:
        diag["TpHe25"] = float(np.interp(2.5, r_c, sols_full["He2+"]["Tperp"]) / 1e6)
        diag["kh25"] = float(np.interp(2.5, r_c, att_full["khO"])) if spec["active"] else 0.85
        if bgC is not None and spec["mod"] == "C" and spec["key"] in _PWR_KEYS:
            j25 = int(np.argmin(np.abs(r_c - 2.50)))
            eps30 = bgC["eps_turb_30"][j25]; rhop = bgC["np"][j25] * MP
            fr = {}
            for nm in ["O5+", "Mg9+", "O6+", "He2+"]:
                if nm not in sols_full: continue
                sp = SPECIES_DB[nm]
                qt = max(float(sols_full[nm]["q_perp_ql"][j25] + sols_full[nm]["q_par_ql"][j25]), 0.0)
                n_rat = sp["abun"] * (bgC["up"][j25] / max(float(sols_full[nm]["u_i"][j25]), 1e3))
                fr[nm] = 100.0 * n_rat * sp["A"] * rhop * qt / eps30
            diag["pwr"] = fr
    return diag


def _fit_model_worker(spec):
    """
    Globally optimize wave amplitude separately for ALL 4 dataset objectives
    (36-obs raw, 68-obs raw, 110-obs replicate-floor, 110-obs raw) on full 44x32 grids,
    asserting strict interior optimality (no boundary artifacts) for every model & dataset.
    """
    key = spec["key"]; p_init = spec["p_init"]
    r_c = _WORKER_STATE["r_c"]; r_e = _WORKER_STATE["r_e"]
    bg = _WORKER_STATE["bgs"][spec["bg_key"]]; bgC = _WORKER_STATE["bgs"]["C"]
    mod = spec["mod"]; f_rep = _WORKER_STATE["f_rep"]

    pts = []  # (log_amp, amp, ev, diag, warm_state)

    def eval_at(amp):
        la = float(np.log(amp))
        for (pla, pamp, pev, pdiag, _) in pts:
            if abs(la - pla) < 6.0e-3:
                return pamp, pev
        warm = None
        if pts:
            nearest = min(pts, key=lambda item: abs(item[0] - la))
            if abs(nearest[0] - la) < 0.35:
                warm = nearest[4]
        if spec["kind"] == "pcw":
            sols, _, w_new = solve_coupled_pcw(
                bg, r_e, amp, spec["f_P"], spec["eta_O"], spec["eta_P"],
                spec["active"], spec["sc"], spec["rlaw"], n_couple=3, Nvp=44, Nvt=32,
                fit_only=True, warm_state=warm, return_warm=True,
            )
            sO, sM = sols["O5+"], sols["Mg9+"]
        elif spec["kind"] == "stoch":
            wO, wM = (warm if warm is not None else (None, None))
            sO = solve_stochastic_fp(bg, 16.0, 5.0, r_e, spec["mst"], spec["c1"], spec["c2"], spec["Lb"], spec["sl"], 0.92, amp, 44, 32, warm_sol=wO)
            sM = solve_stochastic_fp(bg, 24.0, 9.0, r_e, spec["mst"], spec["c1"], spec["c2"], spec["Lb"], spec["sl"], 0.92, amp, 44, 32, warm_sol=wM)
            w_new = (sO, sM)
        else:
            wO, wM = (warm if warm is not None else (None, None))
            sO = solve_isotropic_fp(bg, 16.0, 5.0, r_e, amp, 44, 32, warm_sol=wO)
            sM = solve_isotropic_fp(bg, 24.0, 9.0, r_e, amp * (16.0 / 24.0), 44, 32, warm_sol=wM)
            w_new = (sO, sM)
        ev = evaluate_all_observables(sO, sM, bg, model=mod, geom=mod, f_rep_full=f_rep)
        diag = _extract_diag(sO, sM, bg, r_c, ev)
        pts.append((la, float(amp), ev, diag, w_new))
        pts.sort(key=lambda item: item[0])
        return float(amp), ev

    # Stage 1: Wide shared log-spaced global scan (walks monotonically for warm-start efficiency;
    # automatically expands outward in Stage 2 if any dataset minimum falls on an endpoint)
    facs = np.linspace(0.84, 1.16, 5) if spec["kind"] == "stoch" else np.geomspace(0.46, 1.14, 6)
    for fc in facs:
        eval_at(float(p_init * fc))

    # Stage 2: Separate bracket expansion + parabolic-Brent refinement for EACH of the 4 datasets
    opt_out = {}
    opt_warm = {}
    for m in _OPT_DATASETS:
        for _ in range(4):
            ib = int(np.argmin([p[2][m] for p in pts]))
            if ib == 0:
                eval_at(pts[0][1] * 0.78)
            elif ib == len(pts) - 1:
                eval_at(pts[-1][1] * 1.25)
            else:
                break
        for _ in range(2):
            ib = int(np.argmin([p[2][m] for p in pts]))
            if ib == 0 or ib == len(pts) - 1:
                break
            xa, fa = pts[ib - 1][0], pts[ib - 1][2][m]
            xb, fb = pts[ib][0],     pts[ib][2][m]
            xc, fc = pts[ib + 1][0], pts[ib + 1][2][m]
            if (xc - xa) < 0.018:
                break
            r = (xb - xa) * (fb - fc)
            q = (xb - xc) * (fb - fa)
            denom = 2.0 * (q - r)
            u = xb - ((xb - xc) * q - (xb - xa) * r) / denom if abs(denom) > 1e-14 else np.nan
            if not (xa + 0.004 < u < xc - 0.004) or abs(u - xb) < 0.004:
                u = 0.5 * (xb + xc) if (xc - xb) > (xb - xa) else 0.5 * (xa + xb)
            eval_at(float(np.exp(u)))

        ib = int(np.argmin([p[2][m] for p in pts]))
        assert 0 < ib < len(pts) - 1, f"Boundary artifact for {key} on {m}!"
        p_best = pts[ib]
        opt_out[m] = {
            "amp": p_best[1], "ev": p_best[2], "diag": dict(p_best[3]),
            "bracket_lo": (pts[ib - 1][1], float(pts[ib - 1][2][m])),
            "bracket_hi": (pts[ib + 1][1], float(pts[ib + 1][2][m])),
        }
        opt_warm[m] = p_best[4]

    # Full multi-ion pass (incl. O6+ & He2+) at 36-obs optimum (and 110-rep for power-budget models),
    # warm-started from converged optimum & deduplicated if 36-obs and 110-rep share the same optimum
    if spec["kind"] == "pcw":
        full_dsets = ["chi2_36", "chi2_110_rep"] if key in _PWR_KEYS else ["chi2_36"]
        done_full = {}
        for dm in full_dsets:
            amp_d = opt_out[dm]["amp"]
            reused = None
            for a_prev, (ev_p, dg_p) in done_full.items():
                if abs(amp_d - a_prev) / max(a_prev, 1e-30) < 1e-4:
                    reused = (ev_p, dict(dg_p))
                    break
            if reused is not None:
                opt_out[dm]["ev"], opt_out[dm]["diag"] = reused
                continue
            sols_f, att_f = solve_coupled_pcw(
                bg, r_e, amp_d, spec["f_P"], spec["eta_O"], spec["eta_P"],
                spec["active"], spec["sc"], spec["rlaw"], n_couple=3, Nvp=44, Nvt=32,
                fit_only=False, warm_state=opt_warm[dm],
            )
            ev_f = evaluate_all_observables(sols_f["O5+"], sols_f["Mg9+"], bg, model=mod, geom=mod, f_rep_full=f_rep)
            dg_f = _extract_diag(sols_f["O5+"], sols_f["Mg9+"], bg, r_c, ev_f, sols_f, att_f, spec, bgC)
            opt_out[dm]["ev"] = ev_f
            opt_out[dm]["diag"] = dg_f
            done_full[amp_d] = (ev_f, dg_f)

    return key, opt_out, len(pts)


def _nom_stoch_worker(item):
    key, lbl, mst, c1, c2, Lb, sl = item
    r_c = _WORKER_STATE["r_c"]; r_e = _WORKER_STATE["r_e"]
    bgC = _WORKER_STATE["bgs"]["C"]; f_rep = _WORKER_STATE["f_rep"]
    sO = solve_stochastic_fp(bgC, 16.0, 5.0, r_e, mst, c1, c2, Lb, sl, 0.92, 1.0, 44, 32)
    sM = solve_stochastic_fp(bgC, 24.0, 9.0, r_e, mst, c1, c2, Lb, sl, 0.92, 1.0, 44, 32)
    ev = evaluate_all_observables(sO, sM, bgC, "C", "C", f_rep_full=f_rep)
    u25 = float(np.interp(2.5, r_c, sO["u_i"]) / 1e3)
    Tp25 = float(np.interp(2.5, r_c, sO["Tperp"]) / 1e6)
    Tpar25 = float(np.interp(2.5, r_c, sO["Tpar"]) / 1e6)
    return key, lbl, ev, u25, Tp25, Tpar25


# ======================================================================
# 6. MAIN VERIFICATION PIPELINE
# ======================================================================
def main():
    t0 = time.time()
    n_workers = _detect_workers(cap=16)
    print("=" * 92)
    print(f"PC-001747 COMPLETE VERIFICATION SUITE — SEPARATE AMPLITUDE FITS (36 / 68 / 110-OBS, {n_workers} WORKERS)")
    print("=" * 92)

    # Dataset composition sanity checks
    assert len(CRANMER08_OVI) == 14
    assert len(CRANMER08_FULL_OVI_V50) == 50 and len(CRANMER08_FULL_OVI_R52) == 52
    assert len(CRANMER08_GE2_V29) == 29 and len(CRANMER08_GE2_R31) == 31
    assert len(UVCS_MGX) == 8

    # ------------------------------------------------------------------
    # CHECK 1: Full-Momentum Balance Identity & WKB Ponderomotive Force
    # ------------------------------------------------------------------
    print("\n[1] EXACT FULL-MOMENTUM BALANCE IDENTITY & PONDEROMOTIVE FORCE")
    r_mcheck = np.linspace(1.25, 4.0, 276)
    bg_m = polar_background(r_mcheck, model="C")
    i25 = np.argmin(np.abs(r_mcheck - 2.50))
    ap_p_check = compute_a_pond_ion(bg_m, 1.0, 1.0, bg_m["up"])
    pond_id_err = float(np.max(np.abs(ap_p_check - bg_m["a_pond_p"])[3:-3]))
    assert pond_id_err < 1e-13, f"Proton ponderomotive identity failed: {pond_id_err}"

    bg_wkb_chk = cranmer07_damped_background(bg_m, 2.5e6, 0.92, True, c_diss_mult=0.0)
    wkb_ode_err = float(np.max(np.abs(bg_wkb_chk["v_rms"] - bg_m["v_rms"]) / bg_m["v_rms"]))
    assert wkb_ode_err < 1e-11, f"Wave-action WKB reduction failed: {wkb_ode_err}"

    eps_fd = 1e-5
    Brp, _ = b98_field_cyl(0.8 + eps_fd, 2.2); Brm, _ = b98_field_cyl(0.8 - eps_fd, 2.2)
    _, Bzp = b98_field_cyl(0.8, 2.2 + eps_fd); _, Bzm = b98_field_cyl(0.8, 2.2 - eps_fd)
    divB = ((0.8 + eps_fd) * Brp - (0.8 - eps_fd) * Brm) / (2.0 * eps_fd * 0.8) + (Bzp - Bzm) / (2.0 * eps_fd)
    assert abs(divB) < 1e-8, f"B98 div(B) nonzero: {divB}"

    dlnB_abs = abs(bg_m["dlnB_dr"][i25]) * RSUN
    dln_up = bg_m["dln_up_dr"][i25] * RSUN
    ratio_uB = dln_up / dlnB_abs
    mi_O = 16.0 * MP
    a_req_nop = bg_m["g"][i25] - (5.0 * QE / mi_O) * bg_m["Epar"][i25] + bg_m["up"][i25] * bg_m["dup_dr"][i25]
    a_pond_O25 = float(compute_a_pond_ion(bg_m, 5.0, 16.0, bg_m["up"])[i25])
    a_req_pond = a_req_nop - a_pond_O25
    T_inf_nop = (mi_O / KB) * a_req_nop / abs(bg_m["dlnB_dr"][i25]) / 1e6
    T_RT5_nop = T_inf_nop / (1.0 + 0.2 * ratio_uB)
    T_RT1_nop = T_inf_nop / (1.0 + 1.0 * ratio_uB)
    T_inf_p = (mi_O / KB) * a_req_pond / abs(bg_m["dlnB_dr"][i25]) / 1e6
    T_RT5_p = T_inf_p / (1.0 + 0.2 * ratio_uB)
    T_RT1_p = T_inf_p / (1.0 + 1.0 * ratio_uB)
    print(f"  Model C @ 2.5 Rs: |dlnB/dr|={dlnB_abs:.4f}/Rs, dln(up)/dr={dln_up:.4f}/Rs, ratio={ratio_uB:.4f}")
    print(f"  Forces @ 2.5 Rs: g={bg_m['g'][i25]:.2f}, a_E(O5+)={(5*QE/mi_O)*bg_m['Epar'][i25]:.2f}, a_pond(O5+)={a_pond_O25:.2f} m/s^2 "
          f"(divB_B98={abs(divB):.1e}, pond_id_err={pond_id_err:.1e}, wkb_ode_err={wkb_ode_err:.1e})")
    print(f"  #10562 (dropped dP_par/dr):          T_perp(RT=inf)={T_inf_nop:.2f}, RT=5 -> {T_inf_nop/0.8:.2f} MK, RT=1 -> INF")
    print(f"  Full dP_par/dr (no a_pond):          T_perp(RT=inf)={T_inf_nop:.2f}, RT=5 -> {T_RT5_nop:.2f} MK, RT=1 -> {T_RT1_nop:.2f} MK")
    print(f"  Full dP_par/dr (+ a_pond):           T_perp(RT=inf)={T_inf_p:.2f}, RT=5 -> {T_RT5_p:.2f} MK, RT=1 -> {T_RT1_p:.2f} MK")
    assert 65.5 < T_RT5_nop < 67.0 and 46.5 < T_RT1_nop < 47.5

    # ------------------------------------------------------------------
    # CHECK 2: Warm-Plasma Vlasov Damping Verification vs wofz Root
    # ------------------------------------------------------------------
    print("\n[2] WARM-PLASMA LINEAR CYCLOTRON DAMPING VERIFICATION VS FULL VLASOV DISPERSION")
    def D_vlasov_par(wb, kb, sps):
        ne_np = sum(s["abun"] * s["Z"] for s in sps)
        rhs = -ne_np * wb
        for s in sps:
            Om = s["Z"] / s["A"]; R = s["Tperp"] / s["Tpar"]; wth = s["wth"]; du = s["du"]
            zeta = (wb - kb * du - Om) / (kb * wth)
            Zval = 1j * np.sqrt(np.pi) * wofz(zeta)
            rhs += s["abun"] * (s["Z"]**2 / s["A"]) * ((R - 1.0) + ((R * (wb - kb * du) + (1.0 - R) * Om) / (kb * wth)) * Zval)
        return kb**2 - rhs

    kb_t = 0.45; wc_t = disp_parallel(kb_t)[0]
    sp_vl = [{"abun": 1.0, "Z": 1.0, "A": 1.0, "Tperp": 1.0, "Tpar": 1.0, "wth": 1e-3, "du": 0.0},
             {"abun": 1e-6, "Z": 5.0, "A": 16.0, "Tperp": 5.0, "Tpar": 1.0, "wth": 0.08, "du": 0.15}]
    sol_vl = root(lambda x: [D_vlasov_par(x[0] + 1j * x[1], kb_t, sp_vl).real,
                             D_vlasov_par(x[0] + 1j * x[1], kb_t, sp_vl).imag], [wc_t, -1e-8])
    g_vl_ex = -sol_vl.x[1]
    vA_u = 1e6
    Tpar_u = (0.08 * vA_u)**2 * (16.0 * MP) / (2.0 * KB)
    _, gd_vl = warm_damping_rate_over_Op(np.array([kb_t]), "P",
        [{"name": "O5+", "abun": 1e-6, "Z": 5.0, "A": 16.0, "Tpar": Tpar_u, "Tperp": 5.0 * Tpar_u, "u": 0.15 * vA_u}], vA_u, 0.0)
    g_vl_ana = float(gd_vl["O5+"][0])
    vl_ratio = g_vl_ex / g_vl_ana
    print(f"  Trace O5+ (abun=1e-6, k_bar=0.45, RT=5, du=0.15 vA): Vlasov root={g_vl_ex:.6e}, formula={g_vl_ana:.6e}, ratio={vl_ratio:.5f}")
    assert abs(vl_ratio - 1.0) < 0.002

    # ------------------------------------------------------------------
    # CHECK 3: Cranmer+08 Sec. 4.4 3D LOS Radiative-Transfer Benchmark (z=3.09 Rs)
    # ------------------------------------------------------------------
    print("\n[3] 3D AXISYMMETRIC LOS RADIATIVE-TRANSFER BENCHMARK (Cranmer+08 Sec. 4.4, z=3.09 Rs)")
    for lbl, mod, u_pos, w_pos, RT in [
        ("Model CCC (C08 opt: u=508, w=541, RT=20)", "C", 508.0, 541.0, 20.0),
        ("Model RRR (C08 opt: u=521, w=440, RT=6)",  "R", 521.0, 440.0,  6.0),
        ("Model RRR iso (Raouafi+06: u=600, w=215)", "R", 600.0, 215.0,  1.0),
        ("Model CCC iso (Rev#2 47MK: u=204, w=221)", "C", 204.0, 221.0,  1.0),
    ]:
        ne0, _ = ne_Te_model(3.09, mod)
        _, _, _, _, B0 = superradial_angle_and_B(np.array([1e-6]), 3.09, geom=mod)
        B0 = float(B0[0])
        def u_fn(rr, m=mod, up0=u_pos, n0=ne0, b0=B0):
            ner, _ = ne_Te_model(rr, m)
            _, _, _, _, br = superradial_angle_and_B(np.full_like(rr, 1e-6), rr, geom=m)
            return up0 * (n0 / ner) * (br / b0)
        V1e, Rr, cf32, cf37, ng = synthesize_ovi_los(3.09, None, None, None, None, None, mod, mod,
                                                     custom_u_fn=u_fn, custom_w_const=(w_pos, w_pos / np.sqrt(RT)))
        print(f"  {lbl}: V1e={V1e:.1f} km/s, R={Rr:.3f}, cf1032={100*cf32:.1f}%, cf1037={100*cf37:.1f}%, ng={ng:.4f}")
        if "CCC (C08" in lbl:
            assert abs(V1e - 680.0) < 15.0 and abs(Rr - 1.0) < 0.15

    # ------------------------------------------------------------------
    # CHECK 4: 4-Part PDE Validation Suite (CGL, Coulomb, Accuracy Audit, Grid Convergence)
    # ------------------------------------------------------------------
    print("\n[4] 1D-r x 2V GYROTROPIC FOKKER-PLANCK PDE VALIDATION")
    r_c, r_e, _ = build_stretched_r_grid(1.20, 6.50, Nr=48, power=1.48)
    bgC = polar_background(r_c, model="C")
    bgR = polar_background(r_c, model="R")
    bgC_d25 = cranmer07_damped_background(bgC, 2.5e6, 0.92, True)
    bgC_d20 = cranmer07_damped_background(bgC, 2.0e6, 0.92, True)
    bgC_d37 = cranmer07_damped_background(bgC, 3.7e6, 0.92, False)
    bgR_d50 = cranmer07_damped_background(bgR, 5.0e6, 0.92, False)
    zero_ql = lambda b, vp, vt: (np.zeros((len(b["r"]), len(vp), len(vt))),) * 3

    bg_cgl = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in bgC.items()}
    bg_cgl["g"] *= 0.0; bg_cgl["Epar"] *= 0.0; bg_cgl["up"] = np.full_like(r_c, 500e3); bg_cgl["Tp"] = np.full_like(r_c, 50e6)
    res_cgl = solve_gyrotropic_fp(bg_cgl, 16.0, 5.0, zero_ql, r_e, (50e3, 1050e3), 44, 650e3, 44, False, False, False, 1, 8)
    dvp1 = res_cgl["vp"][1] - res_cgl["vp"][0]; dvt1 = res_cgl["vt"][1] - res_cgl["vt"][0]
    Eflux = np.sum(res_cgl["F"] * res_cgl["vp"][None, :, None] * 0.5 * (res_cgl["vp"][None, :, None]**2 + res_cgl["vt"][None, None, :]**2), axis=(1, 2)) * dvp1 * dvt1
    i15, i30 = np.argmin(np.abs(r_c - 1.5)), np.argmin(np.abs(r_c - 3.0))
    eflux_err = abs(Eflux[i30] / Eflux[i15] - 1.0)
    print(f"  [4a Adiabatic CGL] flux_err={res_cgl['max_face_flux_err']:.2e}, Eflux_err(1.5->3.0 Rs)={100*eflux_err:.3f}%")
    assert res_cgl["max_face_flux_err"] < 1e-12 and eflux_err < 0.01

    bg_eq = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in bgC.items()}
    bg_eq["g"] *= 0.0; bg_eq["Epar"] *= 0.0; bg_eq["dlnB_dr"] *= 0.0
    bg_eq["np"] = np.full_like(r_c, 5e13); bg_eq["up"] = np.full_like(r_c, 200e3); bg_eq["Tp"] = np.full_like(r_c, 2.0e6)
    res_eq = solve_gyrotropic_fp(bg_eq, 16.0, 5.0, zero_ql, r_e, (-200e3, 600e3), 44, 400e3, 32, False, True, False, 3, 10)
    im = len(r_c) // 2
    print(f"  [4b Coulomb Eq.]   u={res_eq['u_i'][im]/1e3:.2f} km/s (200.00), Tpar={res_eq['Tpar'][im]/1e6:.4f}, Tperp={res_eq['Tperp'][im]/1e6:.4f} MK (2.0000)")
    assert abs(res_eq["u_i"][im] / 1e3 - 200.0) < 0.2 and abs(res_eq["Tpar"][im] / 1e6 - 2.0) < 0.01

    # ------------------------------------------------------------------
    # CHECK 5: Same-Height Scatter Floors & Data-Intrinsic Replicate Calibration
    # ------------------------------------------------------------------
    print("\n[5] SAME-HEIGHT OBSERVATIONAL SCATTER FLOORS & DATA-DERIVED REPLICATE CALIBRATION")
    fV_t1, flV_t1, dV_t1 = solve_f_rep(CRANMER08_T1_V14, tol=0.035)
    fR_t1, flR_t1, dR_t1 = solve_f_rep(CRANMER08_T1_R14, tol=0.035)
    fM_8,  flM_8,  dM_8  = solve_f_rep(UVCS_MGX, tol=0.015)
    fV_50, flV_50, dV_50 = solve_f_rep(CRANMER08_FULL_OVI_V50, tol=0.015)
    fR_52, flR_52, dR_52 = solve_f_rep(CRANMER08_FULL_OVI_R52, tol=0.015)
    fV_50w, flV_50w, dV_50w = solve_f_rep(CRANMER08_FULL_OVI_V50, tol=0.025)
    _, flR_52w, dR_52w = solve_f_rep(CRANMER08_FULL_OVI_R52, tol=0.025)
    _, flV_29, dV_29 = solve_f_rep(CRANMER08_GE2_V29, tol=0.015)
    _, flR_31, dR_31 = solve_f_rep(CRANMER08_GE2_R31, tol=0.015)
    print(f"  36-obs (Table 1 + Mg X, dz<=0.035):  OVI_V={flV_t1:.2f} ({dV_t1}dof, f_rep={100*fV_t1:.1f}%), "
          f"OVI_R={flR_t1:.2f} ({dR_t1}dof, f_rep={100*fR_t1:.1f}%), MgX={flM_8:.2f} ({dM_8}dof, f_rep={100*fM_8:.1f}%), Sum={flV_t1+flR_t1+flM_8:.2f}")
    print(f"  68-obs (r>=2.0 + Mg X, dz<=0.015):   OVI_V={flV_29:.2f} ({dV_29}dof), OVI_R={flR_31:.2f} ({dR_31}dof), MgX={flM_8:.2f}, Sum={flV_29+flR_31+flM_8:.2f}")
    print(f"  110-obs (Full C08+MgX, dz<=0.015):   OVI_V={flV_50:.2f} ({dV_50}dof, red={flV_50/dV_50:.2f}, f_rep={100*fV_50:.1f}%), "
          f"OVI_R={flR_52:.2f} ({dR_52}dof, f_rep={100*fR_52:.1f}%), MgX={flM_8:.2f} ({dM_8}dof, f_rep={100*fM_8:.1f}%), Sum={flV_50+flR_52+flM_8:.2f}")
    print(f"  110-obs (wider dz<=0.025 grouping):  OVI_V={flV_50w:.2f} ({dV_50w}dof, f_rep={100*fV_50w:.1f}%), OVI_R={flR_52w:.2f} ({dR_52w}dof), Sum={flV_50w+flR_52w+flM_8:.2f}")
    assert abs((flV_t1 + flR_t1 + flM_8) - 33.65) < 0.05
    f_rep_tuple = (fV_50, fR_52, fM_8)

    # ------------------------------------------------------------------
    # CHECK 6A: Separate Wave-Amplitude Optimization for EVERY Model x EVERY Dataset
    # ------------------------------------------------------------------
    print(f"\n[6A] SEPARATE WAVE-AMPLITUDE FITTING FOR ALL {len(MODEL_SPECS)} PARAMETERIZED MODELS x 4 DATASET OBJECTIVES")
    t_opt0 = time.time()
    fit_results = {}
    tot_evals = 0
    nom_items = [
        ("M4a",     "M4a Kolm a=1/3, Lb=30Mm (#10562)",       "kolmogorov",        0.75, 0.34, 30.0e6, 1.0 / 3.0),
        ("M4b_nom", "M4b-nom Chandran10 Boldyrev a=1/4, 5Mm", "chandran_boldyrev", 0.75, 0.15,  5.0e6, 0.25),
        ("M4c_5",   "M4c-5 Johnston+25 HB (a=1/4, 5Mm)",      "johnston_hb",       2.83, 0.13,  5.0e6, 0.25),
    ]
    with ProcessPoolExecutor(max_workers=n_workers, initializer=_init_opt_worker) as ex:
        fut_nom = [ex.submit(_nom_stoch_worker, it) for it in nom_items]
        for k, opt_out, ne in ex.map(_fit_model_worker, MODEL_SPECS):
            fit_results[k] = opt_out
            tot_evals += ne
        nom_rows = [f.result() for f in fut_nom]
    print(f"  Completed {len(MODEL_SPECS)*4} separate global amplitude fits ({tot_evals} full 44x32 solves) in {time.time()-t_opt0:.1f} s.")

    # Print Wave-Action Background Summary
    for nm_d, bgd in [("C07-C(2.5Mm,Et)", bgC_d25), ("C07-C(2.0Mm,Et)", bgC_d20),
                      ("C07-C(3.7Mm,noE)", bgC_d37), ("C07-R(5.0Mm,noE)", bgR_d50)]:
        v135 = float(np.interp(1.35, r_c, bgd["v_rms"]) / 1e3)
        v363 = float(np.interp(3.63, r_c, bgd["v_rms"]) / 1e3)
        S363 = float(np.interp(3.63, r_c, bgd["S_A_norm"]))
        print(f"  Wave-action [{nm_d:17s}]: v_rms(1.35,2.5,3.63)=({v135:.1f},116.0,{v363:.1f}) km/s, S_A(3.63)/S_A(2.5)={S363:.2f}")

    # Nominal-amplitude (parameter-free, amp=1.0) stochastic heating tests
    print("\n  --- Nominal-Amplitude Stochastic Heating (amp = 1.0, zero free parameters) ---")
    for key, lbl, ev, u25, Tp25, Tpar25 in nom_rows:
        v363 = ev["ovi_preds"][-1][3]
        print(f"  [{lbl:38s}] 36={ev['chi2_36']:6.1f} (OVI28={ev['chi2_ovi_28']:6.1f}, MgX={ev['chi2_mgx_V']:5.1f}) "
              f"| 68={ev['chi2_68']:7.1f} | 110_raw={ev['chi2_110']:7.1f} | 110_rep={ev['chi2_110_rep']:6.1f} | u25={u25:3.0f}, Tp={Tp25:5.1f}MK, RT={Tp25/Tpar25:.1f}, V3.63={v363:.0f}")
        assert u25 < float(np.interp(2.5, r_c, bgC["up"]) / 1e3), f"Expected nominal {key} below u_p"

    # Table 1: 36-obs separate fits
    order = [sp["key"] for sp in MODEL_SPECS]
    print("\n  --- TABLE A: 36-OBS (Table 1 O VI + 8 Mg X) — SEPARATELY FITTED AMPLITUDES ---")
    print(f"  {'Model':10s} | {'Amp_36':9s} | {'Tot36':6s} {'OVI28':6s} {'V14':5s} {'R14':5s} {'MgX8':5s} | {'u25':4s} {'Tp25':5s} {'RT':4s} {'Mg135':5s} {'Mg200':5s} {'V363':4s} | {'THe25':5s} {'k_h':5s}")
    for k in order:
        r = fit_results[k]["chi2_36"]; ev = r["ev"]; dg = r["diag"]
        he_s = f"{dg['TpHe25']:5.1f}" if dg["TpHe25"] is not None else "  -  "
        kh_s = f"{dg['kh25']:5.3f}" if dg["kh25"] is not None else "  -  "
        print(f"  {k:10s} | {r['amp']:9.3e} | {ev['chi2_36']:6.1f} {ev['chi2_ovi_28']:6.1f} {ev['chi2_ovi_V']:5.1f} {ev['chi2_ovi_R']:5.1f} {ev['chi2_mgx_V']:5.1f} | "
              f"{dg['u25']:4.0f} {dg['Tp25']:5.1f} {dg['RT25']:4.1f} {dg['mg135']:5.1f} {dg['mg200']:5.1f} {dg['v363']:4.0f} | {he_s} {kh_s}")

    # Table 2: 68-obs separate fits
    print("\n  --- TABLE B: 68-OBS (Full r>=2.0 O VI + 8 Mg X) — SEPARATELY FITTED AMPLITUDES ---")
    print(f"  {'Model':10s} | {'Amp_68':9s} {'xA36':5s} | {'Tot68':6s} {'OVI60':6s} {'V29':5s} {'R31':5s} {'MgX8':5s} | {'u25':4s} {'Tp25':5s} {'RT':4s} {'Mg135':5s} {'Mg200':5s} {'V363':4s}")
    for k in order:
        r = fit_results[k]["chi2_68"]; ev = r["ev"]; dg = r["diag"]
        x36 = r["amp"] / fit_results[k]["chi2_36"]["amp"]
        print(f"  {k:10s} | {r['amp']:9.3e} {x36:5.3f} | {ev['chi2_68']:6.1f} {ev['chi2_68_ovi']:6.1f} {ev['chi2_68_V']:5.1f} {ev['chi2_68_R']:5.1f} {ev['chi2_mgx_V']:5.1f} | "
              f"{dg['u25']:4.0f} {dg['Tp25']:5.1f} {dg['RT25']:4.1f} {dg['mg135']:5.1f} {dg['mg200']:5.1f} {dg['v363']:4.0f}")

    # Table 3: 110-obs replicate-floor separate fits + regional decomposition
    low_V = [p for p in CRANMER08_FULL_OVI_V50 if p[0] < 1.995]
    hi_V  = [p for p in CRANMER08_FULL_OVI_V50 if p[0] >= 1.995]
    low_R = [p for p in CRANMER08_FULL_OVI_R52 if p[0] < 1.995]
    hi_R  = [p for p in CRANMER08_FULL_OVI_R52 if p[0] >= 1.995]
    print("\n  --- TABLE C: 110-OBS REPLICATE-FLOOR (f_rep) — SEPARATELY FITTED AMPLITUDES ---")
    print(f"  {'Model':10s} | {'Amp_110r':9s} {'xA36':5s} | {'Rep110':6s} {'RepO':6s} {'RepM':5s} | {'LowV':5s} {'HiV':5s} {'LowR':5s} {'HiR':5s} | {'u25':4s} {'Tp25':5s} {'Mg135':5s} {'Mg200':5s} {'V1.50':5s} {'V3.63':4s}")
    for k in order:
        r = fit_results[k]["chi2_110_rep"]; ev = r["ev"]; dg = r["diag"]
        x36 = r["amp"] / fit_results[k]["chi2_36"]["amp"]
        cLV = score_dataset(ev["ovi_c"], ev["mgx_c"], low_V, [], [], *f_rep_tuple)[0]
        cHV = score_dataset(ev["ovi_c"], ev["mgx_c"], hi_V,  [], [], *f_rep_tuple)[0]
        cLR = score_dataset(ev["ovi_c"], ev["mgx_c"], [], low_R, [], *f_rep_tuple)[1]
        cHR = score_dataset(ev["ovi_c"], ev["mgx_c"], [], hi_R,  [], *f_rep_tuple)[1]
        print(f"  {k:10s} | {r['amp']:9.3e} {x36:5.3f} | {ev['chi2_110_rep']:6.1f} {ev['chi2_110_repO']:6.1f} {ev['chi2_110_repM']:5.1f} | "
              f"{cLV:5.1f} {cHV:5.1f} {cLR:5.1f} {cHR:5.1f} | {dg['u25']:4.0f} {dg['Tp25']:5.1f} {dg['mg135']:5.1f} {dg['mg200']:5.1f} {ev['ovi_c'][1.50][0]:5.1f} {dg['v363']:4.0f}")

    # Table 4: 110-obs raw published-error separate fits
    print("\n  --- TABLE D: 110-OBS PUBLISHED RAW ERRORS — SEPARATELY FITTED AMPLITUDES ---")
    print(f"  {'Model':10s} | {'Amp_raw':9s} {'xA36':5s} | {'Raw110':7s} {'RawO':7s} {'LowV':6s} {'MgX8':5s} | {'Rep110':6s} | {'u25':4s} {'Tp25':5s} {'V1.50':5s} {'V1.80':5s} {'V3.63':4s}")
    for k in order:
        r = fit_results[k]["chi2_110"]; ev = r["ev"]; dg = r["diag"]
        x36 = r["amp"] / fit_results[k]["chi2_36"]["amp"]
        print(f"  {k:10s} | {r['amp']:9.3e} {x36:5.3f} | {ev['chi2_110']:7.1f} {ev['chi2_110_ovi']:7.1f} {ev['chi2_110_lowV']:6.1f} {ev['chi2_mgx_V']:5.1f} | "
              f"{ev['chi2_110_rep']:6.1f} | {dg['u25']:4.0f} {dg['Tp25']:5.1f} {ev['ovi_c'][1.50][0]:5.1f} {ev['ovi_c'][1.80][0]:5.1f} {dg['v363']:4.0f}")

    # ------------------------------------------------------------------
    # EXPLICIT ASSERTIONS FOR ALL REVIEWER REQUESTS (ROUND 1 & ROUND 2)
    # ------------------------------------------------------------------
    # 1. On 36-obs (refitted): parallel still lowers 28-pt O VI chi2 in EVERY damped and LawC pair
    for po, pp in [("C07_C20O", "C07_C20P"), ("C07_C25O", "C07_C25P"), ("C07_C37O", "C07_C37P"),
                   ("C07_R50O", "C07_R50P"), ("C07_R50O4", "C07_R50P"), ("LawC_O", "LawC_P")]:
        assert fit_results[pp]["chi2_36"]["ev"]["chi2_ovi_28"] < fit_results[po]["chi2_36"]["ev"]["chi2_ovi_28"], f"36-obs OVI pair {po}/{pp}"

    # 2. Revision Round 2 Request #1 — On 68-obs (refitted):
    #    C07-R50-O (~278.4 at ~0.86x) beats C07-R50-P (~283.3 at ~0.89x), reversing the unrefitted 311.0 < 318.3 ordering!
    c68_r50o  = fit_results["C07_R50O"]["chi2_68"]["ev"]["chi2_68"]
    c68_r50o4 = fit_results["C07_R50O4"]["chi2_68"]["ev"]["chi2_68"]
    c68_r50p  = fit_results["C07_R50P"]["chi2_68"]["ev"]["chi2_68"]
    assert 276.0 < c68_r50o < 281.0 and 281.0 < c68_r50p < 286.0 and c68_r50o < c68_r50p and c68_r50o4 < c68_r50p
    assert fit_results["C07_C25O"]["chi2_68"]["ev"]["chi2_68"] < fit_results["C07_C25P"]["chi2_68"]["ev"]["chi2_68"]
    assert fit_results["C07_C37O"]["chi2_68"]["ev"]["chi2_68"] < fit_results["C07_C37P"]["chi2_68"]["ev"]["chi2_68"]
    #    Meanwhile on 60-pt O VI alone (at the 68-obs optima), parallel STILL lowers O VI chi2 in every damped & LawC pair!
    for po, pp in [("C07_C20O", "C07_C20P"), ("C07_C25O", "C07_C25P"), ("C07_C37O", "C07_C37P"),
                   ("C07_R50O", "C07_R50P"), ("C07_R50O4", "C07_R50P"), ("LawC_O", "LawC_P")]:
        assert fit_results[pp]["chi2_68"]["ev"]["chi2_68_ovi"] < fit_results[po]["chi2_68"]["ev"]["chi2_68_ovi"], f"68-obs OVI pair {po}/{pp}"

    # 3. Revision Round 2 Request #2 — On 110-obs (refitted under f_rep):
    #    C07-R50 models drop from 556.9-587.3 to ~264.7-270.3 (at 0.63-0.66x 36-obs amplitude),
    #    and C07-C37 and LawC fall to ~286-291 (< 320)!
    for k in ["C07_R50O", "C07_R50O4", "C07_R50P"]:
        c_rep = fit_results[k]["chi2_110_rep"]["ev"]["chi2_110_rep"]
        ratio = fit_results[k]["chi2_110_rep"]["amp"] / fit_results[k]["chi2_36"]["amp"]
        assert 260.0 < c_rep < 275.0 and 0.60 < ratio < 0.70, f"{k}: rep={c_rep}, ratio={ratio}"
    for k in ["C07_C37O", "C07_C37P", "LawC_O", "LawC_P"]:
        assert fit_results[k]["chi2_110_rep"]["ev"]["chi2_110_rep"] < 300.0
    assert fit_results["C07_C20P"]["chi2_110_rep"]["ev"]["chi2_110_rep"] < 208.0
    assert fit_results["C07_C20O"]["chi2_110_rep"]["ev"]["chi2_110_rep"] < 211.0

    # 4. NO tested parameterized model achieves an acceptable formal fit OR matches 1.35 Rs Mg X (90-100.5 km/s)
    min_36      = min(fit_results[k]["chi2_36"]["ev"]["chi2_36"]           for k in order)
    min_68      = min(fit_results[k]["chi2_68"]["ev"]["chi2_68"]           for k in order)
    min_110_raw = min(fit_results[k]["chi2_110"]["ev"]["chi2_110"]         for k in order)
    min_110_rep = min(fit_results[k]["chi2_110_rep"]["ev"]["chi2_110_rep"] for k in order)
    assert min_36 / 35.0 > 4.0 and min_68 / 67.0 > 4.0 and min_110_raw / 109.0 > 7.5 and min_110_rep / 109.0 > 1.8
    for k in order:
        for ds in ["chi2_36", "chi2_68", "chi2_110_rep"]:
            assert fit_results[k][ds]["diag"]["mg135"] < 75.0, f"Unexpected Mg X 1.35 match in {k} {ds}"
    # Isotropic heating always fails R
    for k in ["M5_C", "M5_R"]:
        assert fit_results[k]["chi2_36"]["ev"]["chi2_ovi_R"] > 80.0
        assert fit_results[k]["chi2_110_rep"]["ev"]["chi2_110_repR"] > 230.0

    # ------------------------------------------------------------------
    # CHECK 6B: Misfit-Aware Error-Model Comparison (Using Each Model's Own Dataset Fit)
    # ------------------------------------------------------------------
    print("\n[6B] MISFIT-AWARE ERROR MODELS (BIRGE RESCALING & ADDITIVE SYSTEMATIC FLOOR — SEPARATE FITS)")
    em_summary = {}
    for dtag, dkey, VL, RL, ML, crit in [
        ("36-OBS (Table 1 + Mg X)",          "chi2_36",      CRANMER08_T1_V14,       CRANMER08_T1_R14,       UVCS_MGX, "raw"),
        ("68-OBS (Full r>=2.0 + Mg X)",      "chi2_68",      CRANMER08_GE2_V29,      CRANMER08_GE2_R31,      UVCS_MGX, "raw"),
        ("110-OBS (Full C08+MgX, f_rep)",    "chi2_110_rep", CRANMER08_FULL_OVI_V50, CRANMER08_FULL_OVI_R52, UVCS_MGX, "rep"),
        ("110-OBS (Full C08+MgX, raw)",      "chi2_110",     CRANMER08_FULL_OVI_V50, CRANMER08_FULL_OVI_R52, UVCS_MGX, "raw"),
    ]:
        N_d = len(VL) + len(RL) + len(ML); dof_d = N_d - 1
        N_o = len(VL) + len(RL); dof_o = N_o - 1
        if crit == "raw":
            best_k = min(order, key=lambda k: score_dataset(fit_results[k][dkey]["ev"]["ovi_c"], fit_results[k][dkey]["ev"]["mgx_c"], VL, RL, ML)[4])
            best_o = min(order, key=lambda k: score_dataset(fit_results[k][dkey]["ev"]["ovi_c"], fit_results[k][dkey]["ev"]["mgx_c"], VL, RL, ML)[3])
            base_T = score_dataset(fit_results[best_k][dkey]["ev"]["ovi_c"], fit_results[best_k][dkey]["ev"]["mgx_c"], VL, RL, ML)[4]
            base_O = score_dataset(fit_results[best_o][dkey]["ev"]["ovi_c"], fit_results[best_o][dkey]["ev"]["mgx_c"], VL, RL, ML)[3]
        else:
            best_k = min(order, key=lambda k: fit_results[k][dkey]["ev"]["chi2_110_rep"])
            best_o = min(order, key=lambda k: fit_results[k][dkey]["ev"]["chi2_110_repO"])
            base_T = fit_results[best_k][dkey]["ev"]["chi2_110_rep"]
            base_O = fit_results[best_o][dkey]["ev"]["chi2_110_repO"]
        s2_T = base_T / dof_d; s2_O = base_O / dof_o
        f_mis = solve_f_misfit(fit_results[best_k][dkey]["ev"]["ovi_c"], fit_results[best_k][dkey]["ev"]["mgx_c"], VL, RL, ML, 1)
        b_sys_T = score_dataset(fit_results[best_k][dkey]["ev"]["ovi_c"], fit_results[best_k][dkey]["ev"]["mgx_c"], VL, RL, ML, f_mis, f_mis, f_mis)[4]
        print(f"\n  --- {dtag} (N={N_d}, dof={dof_d}) ---")
        print(f"  Anchor ({crit}): {best_k} (best OVI: {best_o}) -> chi2_red={s2_T:.2f} (Birge s={np.sqrt(s2_T):.2f}), f_misfit={100*f_mis:.2f}% (chi2_sys={b_sys_T:.1f}=dof)")
        print(f"  {'Model':10s} | {'Base_T':7s} {'Base_O':7s} {'dBirge_T':8s} {'dBirge_O':8s} | {'Sys_T':6s} {'dSys_T':7s} {'Sys_O':6s} {'Sys_R':5s} {'Sys_M':5s}")
        em_summary[dtag] = {"best_k": best_k, "s2_T": s2_T, "f_mis": f_mis, "rows": {}}
        for k in order:
            ev = fit_results[k][dkey]["ev"]
            if crit == "rep":
                bT, bO = ev["chi2_110_rep"], ev["chi2_110_repO"]
            else:
                _, _, _, bO, bT = score_dataset(ev["ovi_c"], ev["mgx_c"], VL, RL, ML)
            sV, sR, sM, sO, sT = score_dataset(ev["ovi_c"], ev["mgx_c"], VL, RL, ML, f_mis, f_mis, f_mis)
            dBT = (bT - base_T) / s2_T; dBO = (bO - base_O) / s2_O; dST = sT - b_sys_T
            em_summary[dtag]["rows"][k] = (bT, bO, dBT, dBO, sT, dST, sO, sR, sM)
            print(f"  {k:10s} | {bT:7.1f} {bO:7.1f} {dBT:+8.2f} {dBO:+8.2f} | {sT:6.1f} {dST:+7.2f} {sO:6.1f} {sR:5.1f} {sM:5.1f}")

    # Misfit-aware assertions across all 3 datasets:
    r36  = em_summary["36-OBS (Table 1 + Mg X)"]["rows"]
    r68  = em_summary["68-OBS (Full r>=2.0 + Mg X)"]["rows"]
    r110 = em_summary["110-OBS (Full C08+MgX, f_rep)"]["rows"]
    # 1. Oblique vs parallel differences remain small under Birge rescaling on 36, 68, and 110-obs
    for po, pp in [("C07_R50O4", "C07_R50P"), ("C07_C20O", "C07_C20P"), ("C07_C25O", "C07_C25P"), ("LawC_O", "LawC_P")]:
        assert abs(r36[pp][2]  - r36[po][2])  < 3.0
        assert abs(r68[pp][2]  - r68[po][2])  < 2.0
        assert abs(r110[pp][2] - r110[po][2]) < 3.5
    assert abs(r110["C07_C20O"][5] - r110["C07_C20P"][5]) < 2.0
    # 2. Refitted C07-R50 has only a moderate gap (~+28..+32 sys, NOT +199..+212!) and beats undamped Model C
    assert 20.0 < r110["C07_R50O4"][5] < 36.0 and r110["C07_R50O4"][5] < r110["M1b"][5]
    # 3. Isotropic heating (M5-C, M5-R) and amplitude-fitted stochastic heating (M4b, M4c) remain disfavored across ALL 3 datasets
    assert r36["M5_C"][5] > 45.0 and r36["M5_R"][5] > 30.0
    assert r68["M5_C"][5] > 110.0 and r68["M5_R"][5] > 85.0
    assert r110["M5_C"][5] > 115.0 and r110["M5_R"][5] > 100.0
    assert r36["M4b"][5] > 15.0 and r68["M4b"][5] > 45.0 and r110["M4b"][5] > 50.0

    # ------------------------------------------------------------------
    # CHECK 6C: Height-by-Height Low- & Outer-Corona O VI Profiles (at Refitted 110-rep Optima)
    # ------------------------------------------------------------------
    print("\n[6C] O VI LOW- AND OUTER-CORONA HEIGHT PROFILES (AT REFITTED 110-REP OPTIMA)")
    print("  Low-Corona (1.50-2.00 Rs: KC99 mean / A00 vs Refitted 110-rep Models):")
    print("    z/Rs | Obs_V(KC99/A00) | M1b_V | C20O_V | C20P_V | R50O4_V | C37O_V | LawCO_V | M4b_V | Obs_R | C20O_R | R50O4_R | M5C_R")
    for z in [1.50, 1.60, 1.70, 1.80, 1.92, 2.00]:
        vk = [p[1] for p in CRANMER08_FULL_OVI_V50 if abs(p[0]-z)<0.015 and p[3]=="KC99"]
        va = [p[1] for p in CRANMER08_FULL_OVI_V50 if abs(p[0]-z)<=0.025 and p[3]=="A00"]
        ro = [p[1] for p in CRANMER08_FULL_OVI_R52 if abs(p[0]-z)<=0.025]
        s_obs = f"{np.mean(vk):5.1f}" if vk else "  -  "
        s_a00 = f"{va[0]:5.1f}" if va else "  -  "
        gv = lambda k: fit_results[k]["chi2_110_rep"]["ev"]["ovi_c"][z][0]
        gr = lambda k: fit_results[k]["chi2_110_rep"]["ev"]["ovi_c"][z][1]
        print(f"    {z:4.2f} | {s_obs} / {s_a00}   | {gv('M1b'):5.1f} | {gv('C07_C20O'):6.1f} | {gv('C07_C20P'):6.1f} | "
              f"{gv('C07_R50O4'):7.1f} | {gv('C07_C37O'):6.1f} | {gv('LawC_O'):7.1f} | {gv('M4b'):5.1f} | "
              f"{np.mean(ro):5.2f} | {gr('C07_C20O'):6.2f} | {gr('C07_R50O4'):7.2f} | {gr('M5_C'):5.2f}")

    print("\n  Outer-Corona (Table 1, 2.07-3.63 Rs: Obs vs Refitted 110-rep Models):")
    print("    z/Rs | Obs_V1e | C20O_V | C20P_V | R50O4_V | C37O_V | LawCO_V | M4b_V | Obs_R | C20O_R | C20P_R | R50O4_R | M5C_R")
    for idx_o in [0, 3, 4, 7, 8, 10, 13]:
        z = CRANMER08_OVI[idx_o][0]; Vo = CRANMER08_OVI[idx_o][1]; Ro = CRANMER08_OVI[idx_o][3]
        gv = lambda k: fit_results[k]["chi2_110_rep"]["ev"]["ovi_c"][z][0]
        gr = lambda k: fit_results[k]["chi2_110_rep"]["ev"]["ovi_c"][z][1]
        print(f"    {z:4.2f} | {Vo:7.1f} | {gv('C07_C20O'):6.1f} | {gv('C07_C20P'):6.1f} | {gv('C07_R50O4'):7.1f} | "
              f"{gv('C07_C37O'):6.1f} | {gv('LawC_O'):7.1f} | {gv('M4b'):5.1f} | {Ro:5.3f} | "
              f"{gr('C07_C20O'):6.3f} | {gr('C07_C20P'):6.3f} | {gr('C07_R50O4'):7.3f} | {gr('M5_C'):5.3f}")

    # ------------------------------------------------------------------
    # CHECK 7: PDE Accuracy Audit, Sensitivity Matrix, Full Direct Non-Maxwellian 2D VDF,
    #          Low-Corona Mg X Budget, Volumetric Power Budget, Basal Depth & Yerger+26
    # ------------------------------------------------------------------
    print("\n[7] PDE AUDIT, SENSITIVITY MATRIX, DIRECT NON-MAXWELLIAN VDF, Mg X BUDGET & WAVE TRANSPORT")
    P_m1b = fit_results["M1b"]["chi2_36"]["amp"]
    sols_M1b, att_M1b = solve_coupled_pcw(bgC, r_e, P_m1b, 0.0, 3.2, 1.5, True, 0.92, "kolm", 3, 44, 32,
                                          compute_disc_mom_res_O5=True)
    m1 = sols_M1b["O5+"]["mom"]; dmr = sols_M1b["O5+"]["disc_mom_res"]
    rerrs, disc_rerrs = [], []
    for rt in [2.0, 2.5, 3.0, 3.5]:
        j = np.argmin(np.abs(r_c - rt))
        sc = max(abs(m1["lhs"][j]), abs(m1["a_g"][j]), 10.0)
        rerrs.append(abs(m1["lhs"][j] - m1["rhs"][j]) / sc)
        disc_rerrs.append(abs(dmr[j]) / sc)
    print(f"  [M1b O5+ PDE Audit (P={P_m1b:.3e})] Central-grad res @ 2.0..3.5 Rs: {[float(round(100*e,2)) for e in rerrs]}% "
          f"| Discrete unclipped matrix res: {[float(f'{100*e:.2e}') for e in disc_rerrs]}% "
          f"| face_flux_err={sols_M1b['O5+']['max_face_flux_err']:.2e}, neg={sols_M1b['O5+']['neg_frac']:.2e}")
    assert max(rerrs) < 0.08 and max(disc_rerrs) < 1e-4 and sols_M1b["O5+"]["max_face_flux_err"] < 1e-5

    D_O5_m1b = make_pcw_ql_fn(P_m1b, 16.0, 5.0, 0.0, 3.2, 1.5, att_M1b["k_grid"], att_M1b["A_O"])
    s_nocross = solve_gyrotropic_fp(bgC, 16.0, 5.0, D_O5_m1b, r_e, (-350e3, 1300e3), 44, 1350e3, 32, True, True, False, 8, 16)
    s_nesw = solve_gyrotropic_fp(bgC, 16.0, 5.0, D_O5_m1b, r_e, (-350e3, 1300e3), 44, 1350e3, 32, True, True, True, 8, 16, cross_stencil="nesw")
    r_96, re_96, _ = build_stretched_r_grid(1.20, 6.50, Nr=96, power=1.48)
    bg_96 = polar_background(r_96, model="C")
    A_O_96 = np.array([np.interp(r_96, r_c, att_M1b["A_O"][:, ik]) for ik in range(len(att_M1b["k_grid"]))]).T
    s_nr96 = solve_gyrotropic_fp(bg_96, 16.0, 5.0, make_pcw_ql_fn(P_m1b, 16.0, 5.0, 0.0, 3.2, 1.5, att_M1b["k_grid"], A_O_96),
                                 re_96, (-350e3, 1300e3), 44, 1350e3, 32, True, True, True, 8, 16)
    m96 = s_nr96["mom"]
    rerrs96 = [float(round(100.0 * abs(m96["lhs"][np.argmin(np.abs(r_96 - rt))] - m96["rhs"][np.argmin(np.abs(r_96 - rt))])
                     / max(abs(m96["lhs"][np.argmin(np.abs(r_96 - rt))]), abs(m96["a_g"][np.argmin(np.abs(r_96 - rt))]), 10.0), 2))
               for rt in [2.0, 2.5, 3.0, 3.5]]
    print(f"  [PDE Origin Audit] no-cross-QL neg={s_nocross['neg_frac']:.2e} (exact M-matrix!) | "
          f"NE-SW split neg={s_nesw['neg_frac']:.2e} ({sols_M1b['O5+']['neg_frac']/max(s_nesw['neg_frac'],1e-30):.1f}x lower, "
          f"du={100*abs(np.interp(2.5,r_c,s_nesw['u_i'])-np.interp(2.5,r_c,sols_M1b['O5+']['u_i']))/np.interp(2.5,r_c,sols_M1b['O5+']['u_i']):.2f}%, "
          f"dTp={100*abs(np.interp(2.5,r_c,s_nesw['Tperp'])-np.interp(2.5,r_c,sols_M1b['O5+']['Tperp']))/np.interp(2.5,r_c,sols_M1b['O5+']['Tperp']):.2f}%) | "
          f"Nr=96 central-grad res={rerrs96}%")
    assert s_nocross["neg_frac"] < 1e-12 and s_nesw["neg_frac"] < sols_M1b["O5+"]["neg_frac"] / 4.0

    r_f, re_f, _ = build_stretched_r_grid(1.20, 6.50, Nr=60, power=1.48)
    bg_f = polar_background(r_f, model="C")
    A_O_f = np.array([np.interp(r_f, r_c, att_M1b["A_O"][:, ik]) for ik in range(len(att_M1b["k_grid"]))]).T
    D_O5_f = make_pcw_ql_fn(P_m1b, 16.0, 5.0, 0.0, 3.2, 1.5, att_M1b["k_grid"], A_O_f)
    sol_fine = solve_gyrotropic_fp(bg_f, 16.0, 5.0, D_O5_f, re_f, (-350e3, 1300e3), 56, 1350e3, 42, True, True, True, 8, 16)
    du_gc = abs(np.interp(2.5, r_f, sol_fine["u_i"]) - np.interp(2.5, r_c, sols_M1b["O5+"]["u_i"])) / np.interp(2.5, r_f, sol_fine["u_i"])
    dT_gc = abs(np.interp(2.5, r_f, sol_fine["Tperp"]) - np.interp(2.5, r_c, sols_M1b["O5+"]["Tperp"])) / np.interp(2.5, r_f, sol_fine["Tperp"])
    print(f"  [Grid Convergence 60x56x42 vs 48x44x32 @ 2.5 Rs]: du={100*du_gc:.2f}%, dTperp={100*dT_gc:.2f}%")
    assert du_gc < 0.02 and dT_gc < 0.02

    ev_froz = evaluate_all_observables(sols_M1b["O5+"], sols_M1b["Mg9+"], bgC, "C", "C", "frozen", f_rep_tuple)
    ev_rad  = evaluate_all_observables(sols_M1b["O5+"], sols_M1b["Mg9+"], bgC, "C", "radial", "continuity", f_rep_tuple)
    print(f"  Sens [frozen n_i/n_e]: chi2_36={ev_froz['chi2_36']:.1f} (OVI_V={ev_froz['chi2_ovi_V']:.1f}, OVI_R={ev_froz['chi2_ovi_R']:.1f}, 110_rep={ev_froz['chi2_110_rep']:.1f})")
    print(f"  Sens [radial B, d=0]:  chi2_36={ev_rad['chi2_36']:.1f} (OVI_V={ev_rad['chi2_ovi_V']:.1f}, OVI_R={ev_rad['chi2_ovi_R']:.1f}, 110_rep={ev_rad['chi2_110_rep']:.1f})")

    print("\n  Direct Non-Maxwellian 2D VDF Full (Coll+Res+CII) LOS Projection & VDF Moments (M1b O5+):")
    uO, wpO, wtO, vw = sols_M1b["O5+"]["u_i"] / 1e3, sols_M1b["O5+"]["w_par"] / 1e3, sols_M1b["O5+"]["w_perp"] / 1e3, bgC["v_rms"] / 1e3
    vp_o, vt_o = sols_M1b["O5+"]["vp"], sols_M1b["O5+"]["vt"]
    dvp_o, dvt_o = vp_o[1] - vp_o[0], vt_o[1] - vt_o[0]
    for zt in [2.08, 2.56, 3.08]:
        Vb_f, Rb_f = synthesize_ovi_los(zt, r_c, uO, wpO, wtO, vw, "C", "C", "continuity", "full")[:2]
        Rwm = synthesize_ovi_los(zt, r_c, uO, wpO, wtO, vw, "C", "C", "continuity", "full", 0.8)[1]
        Rwp = synthesize_ovi_los(zt, r_c, uO, wpO, wtO, vw, "C", "C", "continuity", "full", 1.2)[1]
        Vbm_f, Vbm_c, Vbm_r, Rbm_f, _, _ = synthesize_direct_vdf_full_ovi(zt, sols_M1b["O5+"], bgC, "C", "C", 1.0, use_bimax_check=True)
        Vd_f, Vd_c, Vd_r, Rd_f, _, _ = synthesize_direct_vdf_full_ovi(zt, sols_M1b["O5+"], bgC, "C", "C", 1.0, use_bimax_check=False)
        assert abs(Vbm_f - Vb_f) / Vb_f < 0.005 and abs(Rbm_f - Rb_f) / Rb_f < 0.005, "Direct biMax check failed"
        j_r = np.argmin(np.abs(r_c - zt))
        fp = np.sum(sols_M1b["O5+"]["F"][j_r], axis=1) * dvt_o; fp /= np.sum(fp) * dvp_o
        mu_p = np.sum(vp_o * fp) * dvp_o; sig_p = np.sqrt(np.sum(((vp_o - mu_p)**2) * fp) * dvp_o)
        skew_p = float(np.sum((((vp_o - mu_p) / sig_p)**3) * fp) * dvp_o)
        f_low_n = float(np.sum(fp[np.abs(vp_o) < 50e3]) * dvp_o)
        f_low_g = float(np.sum(np.exp(-0.5 * ((vp_o[np.abs(vp_o) < 50e3] - mu_p) / sig_p)**2) / (np.sqrt(2 * np.pi) * sig_p)) * dvp_o)
        ft = np.sum(sols_M1b["O5+"]["F"][j_r], axis=0) * dvp_o; ft /= np.sum(ft) * dvt_o
        k_perp = float((np.sum((vt_o**4) * ft) * dvt_o) / ((np.sum((vt_o**2) * ft) * dvt_o)**2))
        print(f"    z={zt:.2f} Rs: biMax_ana=({Vb_f:.1f}, R={Rb_f:.3f}) vs biMax_dir=({Vbm_f:.1f}, R={Rbm_f:.3f}) [chk {100*(Vbm_f-Vb_f)/Vb_f:+.2f}%, {100*(Rbm_f-Rb_f)/Rb_f:+.2f}%] | w_disk+/-20% R=[{Rwm:.3f},{Rwp:.3f}]")
        print(f"       non-Max 2D VDF: V_full={Vd_f:.1f} ({100*(Vd_f-Vbm_f)/Vbm_f:+.2f}%), V_coll={Vd_c:.1f} ({100*(Vd_c-Vbm_c)/Vbm_c:+.2f}%), V_res={Vd_r:.1f} ({100*(Vd_r-Vbm_r)/Vbm_r:+.2f}%), R={Rd_f:.3f} ({100*(Rd_f-Rbm_f)/Rbm_f:+.2f}%)")
        print(f"       VDF shape: skew_par={skew_p:+.2f}, P(|vp|<50)/Gau={f_low_n/max(f_low_g,1e-12):.2f}, <vt^4>/<vt^2>^2={k_perp:.3f} (Maxw=2.0)")

    sO_nop = solve_gyrotropic_fp(bgC, 16.0, 5.0, D_O5_m1b, r_e, (-350e3, 1300e3), 44, 1350e3, 32, False, True, True, 8, 16)
    ev_nop = evaluate_all_observables(sO_nop, sols_M1b["Mg9+"], bgC, "C", "C", f_rep_full=f_rep_tuple)
    print(f"\n  Sens [a_pond OFF]: uO(2.5)={np.interp(2.5,r_c,sO_nop['u_i'])/1e3:.1f} (vs {np.interp(2.5,r_c,sols_M1b['O5+']['u_i'])/1e3:.1f}), "
          f"Tp(2.5)={np.interp(2.5,r_c,sO_nop['Tperp'])/1e6:.1f} MK (vs {np.interp(2.5,r_c,sols_M1b['O5+']['Tperp'])/1e6:.1f}), OVI_V={ev_nop['chi2_ovi_V']:.1f}, OVI_R={ev_nop['chi2_ovi_R']:.1f}")

    # Low-Corona Mg X (1.35-1.50 Rs) Heating vs Nonthermal Wave & Co-Resonant O6+ / Proton Budget
    print("\n  Low-Corona Mg X (1.35-1.50 Rs) Heating vs Nonthermal Wave & Co-Resonant O6+ / Proton Budget:")
    for mod_nm, mod_id, bg_d in [("Model C (WKB)", "C", None), ("Model C (C07 Lb=2.0Mm)", "C", bgC_d20), ("Model R (WKB)", "R", None)]:
        for rt, v_kohl, v_ess in [(1.35, 90.0, 100.5), (1.50, 90.0, 118.4)]:
            bg1 = polar_background(np.array([rt]), model=mod_id)
            np1 = float(bg1["np"][0]); Tp1 = float(bg1["Tp"][0]); up1 = float(bg1["up"][0])
            vw1 = float(np.interp(rt, r_c, bg_d["v_rms"]) / 1e3) if bg_d is not None else float(bg1["v_rms"][0] / 1e3)
            eps30 = float(bg1["eps_turb_30"][0]) * ((vw1 / (float(bg1["v_rms"][0]) / 1e3))**3)
            nu_u_cold = float(coulomb_nu_ip(np1, Tp1, Tp1, 0.0, 9.0, 24.0))
            tau_T_cold = 1.0 / (2.0 * (24.0 / 25.0) * nu_u_cold)
            w_th = np.sqrt(2.0 * KB * Tp1 / (24.0 * MP)) / 1e3
            vnt_k = np.sqrt(max(v_kohl**2 - w_th**2, 0.0)); vnt_e = np.sqrt(max(v_ess**2 - w_th**2, 0.0))
            res_pair = []
            for Vtar in (v_kohl, v_ess):
                w_req = np.sqrt(max(Vtar**2 - vw1**2, 0.0))
                T_req = 0.5 * (24.0 * MP) * ((w_req * 1e3)**2) / KB
                Ti_eff = (2.0 * T_req + Tp1) / 3.0
                nu_T_nl = 2.0 * (24.0 / 25.0) * float(coulomb_nu_ip(np1, Tp1, Ti_eff, 0.0, 9.0, 24.0))
                Q_m = (KB / (24.0 * MP)) * nu_T_nl * max(T_req - Tp1, 0.0)
                P_vol = (5.0e-4 * 16.0 + 3.5e-5 * 24.0) * (np1 * MP) * Q_m
                f30 = 100.0 * P_vol / eps30; f5 = f30 / 6.0
                tau_exp = 1.0 / (up1 * abs(float(bg1["dlnB_dr"][0])))
                dTp = (2.0 / 3.0) * P_vol * tau_exp / (np1 * KB) / 1e6
                res_pair.append((T_req / 1e6, Q_m, f30, f5, dTp, 1.0 / nu_T_nl))
            a, b = res_pair
            print(f"    {mod_nm:22s} r={rt:.2f}: tau_T={tau_T_cold:4.1f}s (NL {a[5]:.1f}-{b[5]:.1f}s), vw={vw1:4.1f}, v_nt_req={vnt_k:.1f}-{vnt_e:.1f} km/s | "
                  f"T_Mg={a[0]:.1f}-{b[0]:.1f}MK, Q/m={a[1]:.2e}-{b[1]:.2e} | O6++Mg9+={a[2]:.0f}-{b[2]:.0f}% eps30 [{a[3]:.1f}-{b[3]:.1f}% eps5], dTp={a[4]:.2f}-{b[4]:.2f}MK")

    # Multi-Ion Volumetric Power Budget at r = 2.50 Rs (% of eps_turb for Lb=30 Mm and 5 Mm)
    print("\n  Volumetric Power Absorption Budget at r = 2.50 Rs (% of eps_turb) — BOTH spectra < 100%:")
    for key, lbl in [("M1c", "M1c Oblique etaO=4.0"), ("M1b", "M1b Oblique etaO=3.2"),
                     ("M2", "M2 Hybrid fP=0.30"), ("M3b", "M3b PurePar etaP=1.5"),
                     ("C07_C25O", "C07-C25 Damp Obl 3.2"), ("C07_C25P", "C07-C25 Damp Par 1.5"),
                     ("C07_C20O", "C07-C20 Damp Obl 3.2"), ("C07_C20P", "C07-C20 Damp Par 1.5")]:
        for ds, dtag in [("chi2_36", "36-opt"), ("chi2_110_rep", "110-opt")]:
            fr = fit_results[key][ds]["diag"]["pwr"]
            stot = sum(fr.values())
            print(f"    {lbl:22s} [{dtag:7s}]: O5+={fr['O5+']:.2f}%, Mg9+={fr['Mg9+']:.2f}%, O6+={fr['O6+']:.2f}%, He2+={fr['He2+']:4.1f}% | Sum(30Mm)={stot:4.1f}% [5Mm:{stot/6:4.1f}%]")
            assert stot < 100.0, f"Expected total multi-ion power < 100% of eps30 for {key} {ds}, got {stot}"

    # Basal-launched wave optical depth (r0=1.20 -> 2.50 Rs)
    j25 = np.argmin(np.abs(r_c - 2.50))
    r_bf = np.linspace(1.20, 2.50, 260); bg_bf = polar_background(r_bf, "C"); dr_bf = (r_bf[1] - r_bf[0]) * RSUN
    sp_bf = {nm: ({"Tpar": np.interp(r_bf, r_c, sols_M1b[nm]["Tpar"]), "Tperp": np.interp(r_bf, r_c, sols_M1b[nm]["Tperp"]),
                   "u": np.interp(r_bf, r_c, sols_M1b[nm]["u_i"])} if nm in sols_M1b else
                  {"Tpar": bg_bf["Tp"], "Tperp": bg_bf["Tp"] * 1.3, "u": bg_bf["up"]})
             for nm in ["p", "He2+", "O6+", "O5+", "Mg9+", "Fe9+"]}
    for mode_b in ["O", "P"]:
        du25 = (sols_M1b["O5+"]["u_i"][j25] - bgC["up"][j25]) / bgC["vA"][j25]
        k25 = float(solve_resonance_roots_fast(np.array([du25]), 5.0 / 16.0, mode_b)[0][0])
        om_s = (k25 / bgC["dp"][j25]) * bgC["up"][j25] + (disp_oblique(k25)[0] if mode_b == "O" else disp_parallel(k25)[0]) * bgC["Op"][j25]
        tau = {nm: 0.0 for nm in sp_bf}
        for i in range(len(r_bf)):
            fe = lambda kb: (kb / bg_bf["dp"][i]) * bg_bf["up"][i] + (disp_oblique(kb)[0] if mode_b == "O" else disp_parallel(kb)[0]) * bg_bf["Op"][i] - om_s
            if not (fe(1e-5) < 0 < fe(5.0)): continue
            kb = brentq(fe, 1e-5, 5.0)
            vg = (disp_oblique(kb)[2] if mode_b == "O" else disp_parallel(kb)[2]) * bg_bf["vA"][i]
            sts = [{"name": nm, "abun": SPECIES_DB[nm]["abun"], "Z": SPECIES_DB[nm]["Z"], "A": SPECIES_DB[nm]["A"],
                    "Tpar": sp_bf[nm]["Tpar"][i], "Tperp": sp_bf[nm]["Tperp"][i], "u": sp_bf[nm]["u"][i]} for nm in sp_bf]
            _, gd = warm_damping_rate_over_Op(np.array([kb]), mode_b, sts, bg_bf["vA"][i], bg_bf["up"][i])
            for nm in tau: tau[nm] += (2.0 * max(float(gd[nm][0]), 0.0) * bg_bf["Op"][i] / (bg_bf["up"][i] + vg)) * dr_bf
        print(f"  Basal {mode_b}-PCW (f_sun={om_s/(2*np.pi):.1f} Hz -> O5+ @2.5Rs): Fe9+={tau['Fe9+']:.1f}, O5+={tau['O5+']:.1f}, O6+={tau['O6+']:.1f}")
        assert tau["Fe9+"] > 400.0 and tau["O5+"] > 100.0

    # Yerger+26 Eq. (14) cyclotron-breaking sweep of proton-focused parallel PCW emitted @ 1.8 Rs (k_bar=0.70)
    r_cb = np.array([1.8, 2.0, 2.5, 3.0]); bg_cb = polar_background(r_cb, "C")
    om_cb = (0.70 / bg_cb["dp"][0]) * bg_cb["up"][0] + disp_parallel(0.70)[0] * bg_cb["Op"][0]
    k_traj = [brentq(lambda kb: (kb / bg_cb["dp"][i]) * bg_cb["up"][i] + disp_parallel(kb)[0] * bg_cb["Op"][i] - om_cb, 1e-4, 25.0) for i in range(len(r_cb))]
    print(f"  Yerger+26 parallel PCW sweep (f_sun={om_cb/(2*np.pi):.1f} Hz): " + ", ".join(f"{r_cb[i]:.1f}Rs->k={k_traj[i]:.2f}" for i in range(len(r_cb))))
    assert k_traj[2] > 5.0

    elapsed = time.time() - t0
    print(f"\nALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.1f} s!")


if __name__ == "__main__":
    main()
