#!/usr/bin/env python3
"""
PC-000996 Revised Verification & Production Script
==================================================
Microcanonical master-equation transfer of VUV synchrotron ion-trap data to
collision-free interstellar PAH cations, incorporating:
  - Suite 1: DoS (Beyer-Swinehart vs saddle-point), Chen et al. (2019) T(E),
    corrected Bernard et al. (2023) Table 1 (7.0-9.4 eV) & Table 3 (A_RF=5e6 s^-1),
    Stockett et al. (2023) 1-CNN+, and the COMPLETE 10-entry Marciniak et al. (2021)
    PIRENEA Table 1 benchmark (with the 8 calibration-assumption species in set M
    strictly separated and C15H9+ failure diagnosed quantitatively).
  - Suite 2: Joint 12-molecule SOLEIL LTQ calibration comparing the two data-degenerate
    high-energy photoionization models:
      * Model A: intrinsic Wenzel et al. (2020) linear beta(N_C) for N_C >= 32 (beta -> 1)
      * Model B: size-independent Y_20^true = 0.890 with cooling quenching
    plus out-of-sample checks (HBC+, Wenzel yield plateau) and discriminating high-energy
    trap observables (24-30 eV non-monotonic dip in BR_ion^trap for C48H20+/C54H18+).
  - Suite 3: Gap A laboratory-to-ISM transfer (N_C = 10-150) side-by-side under Model A & B.
  - Suite 4: Gap B 33-species interstellar PAH catalog with explicit per-species parameter
    provenance metadata, 3-tier stratification (Tier 1 / Tier 2 / Tier 3), side-by-side
    Model A vs Model B FUV & EUV yields, and honest tier-weighted Monte Carlo uncertainties
    (including RF transition-energy perturbation and true West et al. 2018 error bars).
  - Suite 5: Closed-form astrochemical transfer prescription verified on the updated catalog.

Dependencies: Python 3 stdlib, numpy, scipy ONLY. Zero network calls or external files.
"""

from __future__ import annotations

import math
import os
import time

for _env_var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "BLIS_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ.setdefault(_env_var, "1")

import numpy as np
from scipy import optimize

# Physical constants
H_EV_S = 4.135667696e-15      # Planck constant [eV s]
KB_EV_K = 8.617333262e-5      # Boltzmann constant [eV / K]
CM_TO_EV = 1.239841984e-4     # 1 cm^-1 in eV
R_GAS = 8.314462618           # J / (mol K)
A_RF_PREFACTOR = 4.3392e7     # 8*pi^2*r_e/c * (e/h)^2 [s^-1 eV^-2]

# =============================================================================
# Embedded Primary Experimental & TD-DFT Data (Self-Contained)
# =============================================================================

# Exact Wenzel et al. (2020, A&A 641, A98; Zenodo 10.5281/zenodo.3899775)
# BranchingRatio/*.txt: (hnu [eV], BR, dBR) — 180 exact rows
WENZEL_BR = {
    'C30H14+': [(10.3, 0.46503, 0.02792), (10.4, 0.51738, 0.02933), (10.5, 0.56452, 0.02654), (10.6, 0.66206, 0.02135), (10.7, 0.71139, 0.02082), (10.8, 0.73253, 0.01806), (10.9, 0.74208, 0.01643), (11.0, 0.74268, 0.01646), (11.1, 0.76202, 0.01626), (11.2, 0.78403, 0.01547), (11.3, 0.78308, 0.01505), (11.4, 0.79727, 0.0248), (11.5, 0.79525, 0.01568), (11.6, 0.79069, 0.01491), (11.7, 0.81828, 0.02152), (11.8, 0.82014, 0.01452), (11.9, 0.83176, 0.01413), (12.0, 0.84092, 0.01533), (12.1, 0.84604, 0.01477), (12.2, 0.84409, 0.01475), (12.3, 0.83771, 0.01479), (12.4, 0.84362, 0.01208), (12.5, 0.85236, 0.04178), (12.6, 0.83077, 0.01463), (12.7, 0.82713, 0.02465), (12.8, 0.82698, 0.01502), (12.9, 0.8292, 0.024), (13.0, 0.82219, 0.01549), (13.1, 0.82133, 0.02507), (13.3, 0.80352, 0.02425), (13.5, 0.80177, 0.02293), (13.7, 0.8119, 0.02024), (13.9, 0.81636, 0.01717), (14.1, 0.81281, 0.01555), (14.3, 0.79348, 0.01511), (14.5, 0.77997, 0.01627), (14.7, 0.75442, 0.01247), (14.9, 0.72984, 0.01104), (15.1, 0.71797, 0.01122), (15.3, 0.69983, 0.00996), (15.5, 0.68215, 0.00915)],
    'C32H14+': [(10.2, 0.68193, 0.05211), (10.3, 0.69091, 0.04558), (10.4, 0.71183, 0.04351), (10.5, 0.73416, 0.03965), (10.6, 0.78881, 0.03609), (10.7, 0.80869, 0.03288), (10.8, 0.83581, 0.03127), (10.9, 0.82909, 0.0305), (11.0, 0.8309, 0.03241), (11.1, 0.84019, 0.02553), (11.2, 0.84886, 0.02589), (11.3, 0.85535, 0.02659), (11.4, 0.85916, 0.03347), (11.5, 0.86563, 0.02571), (11.6, 0.86873, 0.02873), (11.7, 0.86077, 0.02839), (11.8, 0.87022, 0.02817), (11.9, 0.88248, 0.02991), (12.0, 0.87855, 0.02841), (12.1, 0.87719, 0.02729), (12.2, 0.87591, 0.028), (12.3, 0.88017, 0.0251), (12.4, 0.86907, 0.02582), (12.5, 0.86952, 0.02175), (12.6, 0.86835, 0.02617), (12.7, 0.86695, 0.02252), (12.8, 0.86125, 0.02991), (12.9, 0.85535, 0.02097), (13.0, 0.85575, 0.02517), (13.1, 0.85366, 0.02068), (13.3, 0.85618, 0.01938), (13.5, 0.87218, 0.01972), (13.7, 0.87719, 0.01914), (13.9, 0.8829, 0.01737), (14.1, 0.87559, 0.01723), (14.3, 0.87384, 0.01564), (14.5, 0.86371, 0.01717), (14.7, 0.8524, 0.01556), (14.9, 0.83582, 0.01486), (15.1, 0.82639, 0.01516), (15.3, 0.80443, 0.0141), (15.5, 0.80318, 0.02664), (16.0, 0.78075, 0.02526), (16.5, 0.77495, 0.02419), (17.0, 0.81317, 0.02314), (17.5, 0.83176, 0.02287), (18.0, 0.83693, 0.02117), (18.5, 0.84851, 0.02229), (19.0, 0.85712, 0.0261), (19.5, 0.8681, 0.02516), (20.0, 0.87259, 0.02337)],
    'C36H18+': [(10.2, 0.8824, 0.05943), (10.3, 0.90526, 0.05243), (10.4, 0.92978, 0.05203), (10.5, 0.93639, 0.04747), (10.6, 0.94028, 0.04615), (10.7, 0.94739, 0.0459), (10.8, 0.94345, 0.04783), (10.9, 0.9437, 0.04658), (11.0, 0.94572, 0.04451), (11.1, 0.94858, 0.05174), (11.2, 0.94723, 0.04615), (11.3, 0.9489, 0.04587), (11.4, 0.95321, 0.04599), (11.5, 0.9568, 0.04736), (11.6, 0.95955, 0.04546), (11.7, 0.96184, 0.04135), (11.8, 0.96036, 0.03097), (11.9, 0.95685, 0.03312), (12.0, 0.95433, 0.03), (12.1, 0.95084, 0.03564), (12.2, 0.94875, 0.03486), (12.3, 0.94558, 0.03402), (12.4, 0.94321, 0.03587), (12.5, 0.9398, 0.02893), (12.6, 0.94029, 0.03845), (12.7, 0.93951, 0.02838), (12.8, 0.9379, 0.03354), (12.9, 0.93342, 0.02697), (13.0, 0.93309, 0.0385), (13.1, 0.93366, 0.0305), (13.3, 0.93767, 0.02865), (13.5, 0.9426, 0.04104), (13.7, 0.9445, 0.03609), (13.9, 0.94808, 0.0422), (14.1, 0.94651, 0.04168), (14.3, 0.94647, 0.04152), (14.5, 0.93904, 0.04124), (14.7, 0.93304, 0.04043), (14.9, 0.92858, 0.04322), (15.1, 0.92163, 0.0394), (15.3, 0.91363, 0.03428), (15.5, 0.89838, 0.03668), (16.0, 0.86709, 0.03332), (16.5, 0.86186, 0.03129), (17.0, 0.86296, 0.03526), (17.5, 0.85795, 0.0337), (18.0, 0.84968, 0.03143), (18.5, 0.86337, 0.03107), (19.0, 0.87462, 0.02835), (19.5, 0.88524, 0.02922), (20.0, 0.88441, 0.03302)],
    'C48H20+': [(9.2, 0.98508, 0.04326), (9.3, 0.98519, 0.04057), (9.4, 0.96893, 0.03881), (9.5, 0.97925, 0.03373), (9.6, 0.98118, 0.03621), (9.7, 0.98219, 0.03473), (10.0, 0.9906, 0.02502), (10.3, 0.98579, 0.02272), (10.6, 0.9893, 0.02066), (10.9, 0.98635, 0.0161), (11.2, 0.99127, 0.01405), (11.4, 0.99484, 0.01823), (11.5, 0.99215, 0.01221), (11.7, 0.99182, 0.016), (12.0, 0.99625, 0.01509), (12.3, 0.99094, 0.01463), (12.6, 0.99078, 0.01365), (12.9, 0.99239, 0.01265), (13.2, 0.99269, 0.02409), (13.4, 0.99255, 0.01589), (13.5, 0.99176, 0.01164), (13.7, 0.99272, 0.0167), (14.0, 0.99367, 0.01291), (14.3, 0.99251, 0.01335), (14.6, 0.99367, 0.01115), (14.9, 0.99325, 0.01151), (15.2, 0.99317, 0.00989), (15.5, 0.99251, 0.01251), (16.0, 0.9927, 0.01312), (16.5, 0.99227, 0.01335), (17.0, 0.99119, 0.01313), (17.5, 0.99099, 0.01303), (18.0, 0.98934, 0.01293), (18.5, 0.98724, 0.01226), (19.0, 0.98663, 0.01199), (19.5, 0.98381, 0.01313), (20.0, 0.98313, 0.01384)],
}

# Wenzel et al. (2020) Zenodo PhotoionizationYields plateau [11.3-12.9 eV] means & errors
WENZEL_YIELD_PLATEAU = {
    'C30H14+': (0.3070, 0.0728),
    'C32H14+': (0.3890, 0.0930),
    'C36H18+': (0.2836, 0.0689),
    'C48H20+': (0.3317, 0.0783),  # before de-biasing C48 by Y_20 / 0.9831
}

# Wenzel et al. (2020) Zenodo mean TD-DFT photoabsorption cross section <Sigma_C> [10^-18 cm^2/C]
TDDFT_E = np.array([6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0, 11.5, 12.0, 12.5,
                    13.0, 13.5, 14.0, 14.5, 15.0, 15.5, 16.0, 16.5, 17.0, 17.5, 18.0, 18.5, 19.0, 19.5, 20.0])
TDDFT_SIG = np.array([8.923, 4.753, 2.192, 1.92, 1.781, 1.778, 2.53, 3.216, 2.775, 3.571, 5.539,
                      10.034, 9.377, 10.227, 12.407, 14.63, 15.747, 16.521, 21.691, 25.567, 25.889,
                      24.352, 24.482, 25.133, 24.435, 21.878, 18.248, 16.753, 16.558])

# Zhen et al. (2016, ApJ 822, 113; arXiv:1602.05015) Fig. 4 digitized LTQ branching ratios (+/-0.015)
ZHEN2016_BR = {
    "DBalP": (
        np.array([10.7, 11.0, 11.3, 11.6, 11.9, 12.2, 12.5, 12.8, 13.1, 13.4, 13.7, 14.0, 14.3, 14.6, 14.9, 15.2, 15.6, 16.0, 16.5, 17.0, 17.5, 18.0, 18.5, 19.0, 19.5, 20.0]),
        np.array([0.06, 0.11, 0.18, 0.23, 0.265, 0.30, 0.325, 0.34, 0.345, 0.35, 0.365, 0.415, 0.495, 0.555, 0.595, 0.635, 0.655, 0.685, 0.735, 0.79, 0.835, 0.86, 0.87, 0.885, 0.895, 0.90]),
    ),
    "DBaeP": (
        np.array([10.7, 11.0, 11.3, 11.6, 11.9, 12.2, 12.5, 12.8, 13.1, 13.4, 13.7, 14.0, 14.3, 14.6, 14.9, 15.2, 15.6, 16.0, 16.5, 17.0, 17.5, 18.0, 18.5, 19.0, 19.5, 20.0]),
        np.array([0.215, 0.275, 0.295, 0.36, 0.35, 0.34, 0.34, 0.345, 0.345, 0.35, 0.34, 0.405, 0.495, 0.555, 0.595, 0.635, 0.655, 0.685, 0.735, 0.79, 0.835, 0.86, 0.87, 0.885, 0.895, 0.90]),
    ),
    "Coronene": (
        np.array([11.0, 11.2, 11.4, 11.6, 11.8, 12.0, 12.2, 12.4, 12.6, 12.8, 13.0, 13.2, 13.5, 13.8, 14.0, 14.4, 15.0, 15.5, 16.0, 16.5, 17.0, 17.5, 18.0, 18.5, 19.0, 19.5, 20.0]),
        np.array([0.245, 0.33, 0.385, 0.42, 0.42, 0.385, 0.39, 0.375, 0.34, 0.39, 0.40, 0.365, 0.355, 0.36, 0.38, 0.46, 0.50, 0.58, 0.635, 0.665, 0.73, 0.78, 0.795, 0.795, 0.825, 0.835, 0.845]),
    ),
    "BghiP": (
        np.array([11.0, 11.2, 11.5, 11.8, 12.0, 12.4, 12.8, 13.2, 13.6, 14.0, 14.5, 15.0, 15.5, 16.0, 16.5, 17.0, 17.5, 18.0, 18.5, 19.0, 19.5, 20.0]),
        np.array([0.24, 0.32, 0.34, 0.40, 0.33, 0.315, 0.305, 0.31, 0.315, 0.34, 0.48, 0.545, 0.57, 0.62, 0.675, 0.72, 0.795, 0.825, 0.845, 0.855, 0.865, 0.87]),
    ),
    "Perylene": (
        np.array([11.0, 11.4, 11.8, 12.2, 12.6, 13.0, 13.5, 14.0, 14.5, 15.0, 15.5, 16.0, 16.5, 17.0, 17.5, 18.0, 18.5, 19.0, 19.5, 20.0]),
        np.array([0.09, 0.135, 0.115, 0.13, 0.185, 0.21, 0.22, 0.22, 0.30, 0.425, 0.55, 0.62, 0.695, 0.745, 0.795, 0.835, 0.865, 0.885, 0.885, 0.88]),
    ),
    "Tetracene": (
        np.array([11.1, 11.4, 11.7, 12.0, 12.3, 12.6, 13.0, 13.4, 13.8, 14.4, 15.0, 15.5, 16.0, 16.5, 17.0, 17.5, 18.0, 18.5, 19.0, 19.5, 20.0]),
        np.array([0.135, 0.145, 0.15, 0.21, 0.275, 0.29, 0.295, 0.31, 0.325, 0.355, 0.495, 0.64, 0.70, 0.74, 0.805, 0.86, 0.89, 0.895, 0.90, 0.915, 0.92]),
    ),
    "Pyrene": (
        np.array([11.8, 12.0, 12.2, 12.4, 12.6, 12.8, 13.0, 13.5, 14.0, 15.0, 15.5, 16.0, 16.5, 17.0, 17.5, 18.0, 18.5, 19.0, 19.5, 20.0]),
        np.array([0.095, 0.09, 0.125, 0.115, 0.145, 0.155, 0.18, 0.225, 0.255, 0.365, 0.485, 0.55, 0.615, 0.675, 0.725, 0.785, 0.82, 0.85, 0.865, 0.87]),
    ),
    "Anthracene": (
        np.array([11.8, 12.0, 12.2, 12.4, 12.8, 13.0, 13.4, 13.8, 14.5, 15.0, 15.5, 16.0, 16.5, 17.0, 17.5, 18.0, 18.5, 19.0, 19.5, 20.0]),
        np.array([0.06, 0.09, 0.125, 0.10, 0.12, 0.18, 0.24, 0.23, 0.30, 0.34, 0.57, 0.625, 0.68, 0.74, 0.80, 0.845, 0.87, 0.885, 0.885, 0.88]),
    ),
}


# =============================================================================
# Core Microcanonical Kinetic Engine
# =============================================================================

def draine_li_modes(nc: int, nh: int, n_aliph_ch: int = 0, nn: int = 0) -> np.ndarray:
    """Draine & Li (2001, ApJ 551, 807) 3*(nc+nh+nn)-6 PAH vibrational mode energies [eV]."""
    nc_tot = nc + nn
    n_modes = 3 * (nc_tot + nh) - 6
    nh_arom = max(0, nh - n_aliph_ch)
    ch_arom = [3030.0] * nh_arom + [1161.0] * nh_arom + [886.0] * nh_arom
    ch_aliph = [2920.0] * n_aliph_ch + [1440.0] * n_aliph_ch + [980.0] * n_aliph_ch
    n_cc = n_modes - 3 * nh
    n_op = max(1, round(n_cc / 3))
    n_ip = n_cc - n_op
    j_op = np.arange(1, n_op + 1, dtype=float)
    w_op = np.maximum(600.0 * np.sqrt((j_op - 0.5) / n_op), 60.0 / math.sqrt(max(1.0, nc_tot / 16.0)))
    j_ip = np.arange(1, n_ip + 1, dtype=float)
    w_ip = np.maximum(1737.6 * np.sqrt((j_ip - 0.5) / n_ip), 120.0 / math.sqrt(max(1.0, nc_tot / 16.0)))
    modes_cm = np.concatenate([w_op, w_ip, np.array(ch_arom + ch_aliph, dtype=float)])
    assert len(modes_cm) == n_modes
    return np.sort(modes_cm) * CM_TO_EV


def ir_einstein_a(modes_ev: np.ndarray, charge_scale: float = 1.0) -> np.ndarray:
    """Mode-class IR Einstein A_j [s^-1] benchmarked against Bernard et al. (2023) Table 1."""
    modes_cm = modes_ev / CM_TO_EV
    a_ir = np.zeros_like(modes_ev)
    for i, w in enumerate(modes_cm):
        if w > 2500.0:
            a_ir[i] = 15.0
        elif w > 1250.0:
            a_ir[i] = 8.2
        elif w > 1000.0:
            a_ir[i] = 5.8
        elif w > 700.0:
            a_ir[i] = 4.6
        else:
            a_ir[i] = 0.22 * (w / 500.0) ** 2
    return a_ir * charge_scale


def solve_beta_grid(modes_ev: np.ndarray, e_grid: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Safeguarded saddle-point solver in u = log(beta) for microcanonical beta(E) and log(rho(E))."""
    s = len(modes_ev)
    w_sum = float(np.sum(modes_ev))
    betas = np.empty_like(e_grid, dtype=float)
    log_rho = np.full_like(e_grid, -np.inf, dtype=float)
    for idx, E in enumerate(e_grid):
        if E <= 1e-4:
            betas[idx] = np.inf
            continue

        def f(u):
            b = math.exp(u)
            x = b * modes_ev
            val = np.where(x > 500.0, 0.0, modes_ev / np.expm1(np.minimum(x, 500.0)))
            return float(np.sum(val)) - E

        u_hi = math.log(s / E)
        while f(u_hi) >= 0.0:
            u_hi += 0.5
        u_lo = math.log(s / (E + 0.5 * w_sum)) - 0.5
        while f(u_lo) <= 0.0:
            u_lo -= 1.0
        b = math.exp(optimize.brentq(f, u_lo, u_hi, xtol=1e-12, rtol=1e-12))
        betas[idx] = b
        x = b * modes_ev
        log1m = np.where(x < 1.0, np.log(-np.expm1(-x)), np.log1p(-np.exp(-np.minimum(x, 700.0))))
        phi = b * E - float(np.sum(log1m))
        emx = np.exp(-np.minimum(x, 700.0))
        omemx = np.where(x < 1.0, -np.expm1(-x), 1.0 - emx)
        phi2 = float(np.sum((modes_ev ** 2) * emx / (omemx ** 2)))
        log_rho[idx] = phi - 0.5 * math.log(2.0 * math.pi * phi2)
    return betas, log_rho


def beyer_swinehart_dos(modes_ev: np.ndarray, e_max: float, grain_ev: float = 0.001) -> tuple[np.ndarray, np.ndarray]:
    """Exact Beyer-Swinehart direct harmonic state count for validation."""
    n_bins = int(round(e_max / grain_ev)) + 1
    t = np.zeros(n_bins, dtype=np.float64)
    t[0] = 1.0
    for w in modes_ev:
        iw = max(1, int(round(w / grain_ev)))
        for j in range(iw, n_bins):
            t[j] += t[j - iw]
    return np.arange(n_bins) * grain_ev, t / grain_ev


def microcanonical_ir_cooling(
    modes_ev: np.ndarray, a_ir: np.ndarray, e_grid: np.ndarray, log_rho: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Exact microcanonical harmonic IR cascade rate k_IR(E) [s^-1] and <hnu_IR>(E) [eV]."""
    n_e = len(e_grid)
    dE = float(e_grid[1] - e_grid[0])
    k_ir = np.zeros(n_e)
    p_ir = np.zeros(n_e)
    valid_lr = np.where(np.isfinite(log_rho), log_rho, -1e30)
    mask = a_ir > 0.0
    ws = modes_ev[mask]
    ais = a_ir[mask]
    for idx in range(1, n_e):
        E = e_grid[idx]
        lr_E = log_rho[idx]
        if not np.isfinite(lr_E):
            continue
        occ = np.zeros_like(ws)
        for v in range(1, 15):
            e_rem = E - v * ws
            pos = e_rem > 1e-4
            if not np.any(pos):
                break
            fpos = e_rem[pos] / dE
            i0 = np.floor(fpos).astype(int)
            frac = fpos - i0
            i1 = np.minimum(i0 + 1, n_e - 1)
            lr0 = valid_lr[i0]
            lr1 = valid_lr[i1]
            lr_rem = np.where(lr0 > -1e20, lr0 + frac * (lr1 - lr0), -1e30)
            diff = lr_rem - lr_E
            contrib = np.where(diff > -50.0, np.exp(np.clip(diff, -50.0, 0.0)), 0.0)
            occ[pos] += contrib
            if float(np.max(contrib)) < 1e-4:
                break
        rates = ais * occ
        k_ir[idx] = float(np.sum(rates))
        p_ir[idx] = float(np.sum(rates * ws))
    dE_ir = np.where(k_ir > 0.0, p_ir / np.maximum(k_ir, 1e-30), 0.16)
    return k_ir, dE_ir


def he_collision_rate(nc: int, p_mbar: float = 1.0e-3, t_k: float = 293.0) -> float:
    """Physical PAH+ -- He collision rate [s^-1]: max(Langevin, orientational hard-sphere)."""
    p_pa = p_mbar * 100.0
    n_he_cm3 = (p_pa / (1.380649e-23 * t_k)) * 1e-6
    z_lang = 5.30e-10 * n_he_cm3
    r_tot_cm = (0.90 * math.sqrt(nc) + 2.49) * 1e-8
    sigma_hs = 0.75 * math.pi * (r_tot_cm ** 2)
    v_he_cm_s = math.sqrt(8.0 * 1.380649e-23 * t_k / (math.pi * 4.0026 * 1.66054e-27)) * 100.0
    return max(z_lang, n_he_cm3 * v_he_cm_s * sigma_hs)


def solve_master(
    e_grid: np.ndarray,
    betas: np.ndarray,
    log_rho: np.ndarray,
    channels: list[dict],
    k_ir: np.ndarray,
    dE_ir: np.ndarray,
    rf_states: list[tuple[float, float]],
    z_coll: float = 0.0,
    alpha_he: float = 0.0,
    t_bath: float = 293.0,
    t_obs: float = np.inf,
) -> dict:
    """Exact deterministic backward-recurrence microcanonical master equation solver."""
    n_e = len(e_grid)
    dE = float(e_grid[1] - e_grid[0])

    def interp_lr(e_val: float) -> float:
        if e_val <= 1e-4:
            return -np.inf
        pos = e_val / dE
        i0 = int(math.floor(pos))
        if i0 >= n_e - 1:
            return float(log_rho[-1])
        lr0, lr1 = log_rho[i0], log_rho[i0 + 1]
        if not np.isfinite(lr0):
            return float(lr1) if (pos - i0) > 0.5 else -np.inf
        return float(lr0 + (pos - i0) * (lr1 - lr0))

    k_ch = {ch["name"]: np.zeros(n_e) for ch in channels}
    k_diss_tot = np.zeros(n_e)
    for ch in channels:
        E0, A = ch["E0"], ch["A"]
        arr = k_ch[ch["name"]]
        for i, E in enumerate(e_grid):
            if E > E0 + 1e-4 and np.isfinite(log_rho[i]):
                lr_n = interp_lr(E - E0)
                if np.isfinite(lr_n) and (lr_n - log_rho[i]) > -700.0:
                    arr[i] = A * math.exp(min(lr_n - log_rho[i], 700.0))
        k_diss_tot += arr

    rf_rates = []
    k_rf_tot = np.zeros(n_e)
    for E_el, f_osc in rf_states:
        A_rf = A_RF_PREFACTOR * (E_el ** 2) * f_osc
        arr = np.zeros(n_e)
        if f_osc > 0.0 and E_el > 0.0:
            for i, E in enumerate(e_grid):
                if E > E_el + 1e-4 and np.isfinite(log_rho[i]):
                    lr_n = interp_lr(E - E_el)
                    if np.isfinite(lr_n) and (lr_n - log_rho[i]) > -700.0:
                        arr[i] = A_rf * math.exp(min(lr_n - log_rho[i], 700.0))
        rf_rates.append((E_el, arr))
        k_rf_tot += arr

    dE_coll = np.zeros(n_e)
    k_coll_arr = np.zeros(n_e)
    if z_coll > 0.0 and alpha_he > 0.0:
        for i, b in enumerate(betas):
            if np.isfinite(b) and b > 0.0:
                T_vib = 1.0 / (b * KB_EV_K)
                if T_vib > t_bath:
                    step = alpha_he * 1.5 * KB_EV_K * (T_vib - t_bath)
                    if step >= dE:
                        dE_coll[i] = step
                        k_coll_arr[i] = z_coll
                    elif step > 1e-9:
                        dE_coll[i] = dE
                        k_coll_arr[i] = z_coll * (step / dE)

    k_ir_eff = np.copy(k_ir)
    dE_ir_eff = np.copy(dE_ir)
    for i in range(n_e):
        if 0.0 < dE_ir_eff[i] < dE:
            k_ir_eff[i] = k_ir[i] * (dE_ir_eff[i] / dE)
            dE_ir_eff[i] = dE

    P_ch = {ch["name"]: np.zeros(n_e) for ch in channels}
    P_tot = np.zeros(n_e)

    def interp_p(arr: np.ndarray, e_t: float) -> float:
        if e_t <= 0.0:
            return 0.0
        pos = e_t / dE
        i0 = int(math.floor(pos))
        if i0 >= n_e - 1:
            return float(arr[-1])
        return float(arr[i0] + (pos - i0) * (arr[i0 + 1] - arr[i0]))

    min_E0 = min(ch["E0"] for ch in channels)
    for i in range(1, n_e):
        E = e_grid[i]
        if E <= min_E0:
            continue
        k_d = k_diss_tot[i]
        k_tot = k_d + k_ir_eff[i] + k_coll_arr[i] + k_rf_tot[i]
        if k_tot <= 0.0:
            continue
        win = 1.0 if not np.isfinite(t_obs) else -math.expm1(-min(k_tot * t_obs, 700.0))
        p_ir_prev = interp_p(P_tot, E - dE_ir_eff[i]) if k_ir_eff[i] > 0.0 else 0.0
        p_col_prev = interp_p(P_tot, E - dE_coll[i]) if k_coll_arr[i] > 0.0 else 0.0
        p_rf_sum = sum(r_arr[i] * interp_p(P_tot, E - E_el) for E_el, r_arr in rf_rates if r_arr[i] > 0.0)
        P_tot[i] = win * (k_d + k_ir_eff[i] * p_ir_prev + k_coll_arr[i] * p_col_prev + p_rf_sum) / k_tot
        for ch in channels:
            cn = ch["name"]
            arr = P_ch[cn]
            pc_ir = interp_p(arr, E - dE_ir_eff[i]) if k_ir_eff[i] > 0.0 else 0.0
            pc_col = interp_p(arr, E - dE_coll[i]) if k_coll_arr[i] > 0.0 else 0.0
            pc_rf = sum(r_arr[i] * interp_p(arr, E - E_el) for E_el, r_arr in rf_rates if r_arr[i] > 0.0)
            arr[i] = win * (k_ch[cn][i] + k_ir_eff[i] * pc_ir + k_coll_arr[i] * pc_col + pc_rf) / k_tot

    return {"P_diss_tot": P_tot, "P_diss_ch": P_ch, "k_diss_tot": k_diss_tot, "k_rf_tot": k_rf_tot, "k_ir": k_ir}


def thermal_convolve(e_grid: np.ndarray, P_curve: np.ndarray, modes_ev: np.ndarray, T_bath: float) -> tuple[np.ndarray, float]:
    """Convolve P(E) with canonical harmonic thermal energy distribution at T_bath [K]."""
    if T_bath <= 30.0:
        return P_curve.copy(), 0.0
    beta = 1.0 / (KB_EV_K * T_bath)
    x = beta * modes_ev
    emx = np.exp(-np.minimum(x, 700.0))
    omemx = np.where(x < 1.0, -np.expm1(-x), 1.0 - emx)
    e_mean = float(np.sum(modes_ev * emx / omemx))
    e_std = math.sqrt(max(float(np.sum((modes_ev ** 2) * emx / (omemx ** 2))), 1e-12))
    nodes, weights = np.polynomial.hermite.hermgauss(9)
    weights = weights / math.sqrt(math.pi)
    e_th_pts = np.maximum(0.0, e_mean + math.sqrt(2.0) * e_std * nodes)
    out = np.zeros_like(P_curve)
    for w, eth in zip(weights, e_th_pts):
        out += w * np.interp(e_grid + eth, e_grid, P_curve)
    return out, e_mean


def y_ion_model(E: np.ndarray, ie2: float, nc: int, p: tuple, mode: str = "B_univ") -> np.ndarray:
    """
    Two-regime electronic photoionization yield Y_ion^true(E; IE2, N_C) under two data-degenerate models:
      - mode="A_wenzel": Wenzel et al. (2020) linear beta(N_C) = min(1, 0.59 + 8.1e-3*N_C) for N_C >= 32
                         (with EUV asymptote max(0.96, beta), so beta -> 1.000 for N_C >= 50)
      - mode="B_univ":   Size-independent plateau Y_20^true = y_20 (~0.890) at 20 eV (ramping to 0.96 at EUV)
      - mode="B_flat":   Same as B_univ up to 20 eV, flat at y_20 above 20 eV (sensitivity bound)
    """
    alpha_1, w1, E_on0, c_ie, w_sig, y_20 = p
    if mode == "A_wenzel":
        y_hi = min(1.0, 0.59 + 8.1e-3 * nc) if nc >= 32 else y_20
    else:
        y_hi = y_20
    x = E - ie2
    out = np.zeros_like(E, dtype=float)
    pos = x > 0.0
    xp = x[pos]
    Ep = E[pos]
    f_pi = alpha_1 * (1.0 - np.exp(-(xp / w1) ** 1.3))
    E_on = E_on0 + c_ie * (ie2 - 10.5)
    ds = np.maximum(0.0, Ep - E_on)
    f_sig = 1.0 - np.exp(-((ds / w_sig) ** 1.5))
    f_sig_20 = 1.0 - math.exp(-((max(0.01, 20.0 - E_on) / w_sig) ** 1.5))
    scale = (y_hi - alpha_1) / max(1e-6, f_sig_20)
    val = f_pi + scale * np.minimum(f_sig, f_sig_20)
    hi = Ep > 20.0
    if np.any(hi):
        if mode == "B_flat":
            val[hi] = y_hi
        else:
            y_asym = max(0.96, y_hi) if mode == "A_wenzel" else 0.96
            val[hi] = val[hi] + (y_asym - val[hi]) * (1.0 - np.exp(-(Ep[hi] - 20.0) / 12.0))
    out[pos] = np.clip(val, 0.0, 1.0 if mode == "A_wenzel" else 0.995)
    return out


def wenzel_empirical_yield(E: np.ndarray, nc: int, ie2: float) -> np.ndarray:
    """Wenzel et al. (2020, Eqs. 4-5) empirical compact-PAH photoionization yield recipe."""
    beta = 1.0 if nc >= 50 else min(1.0, max(0.59, 0.59 + 8.1e-3 * nc))
    out = np.zeros_like(E, dtype=float)
    for i, hnu in enumerate(E):
        if hnu < ie2:
            out[i] = 0.0
        elif hnu < 11.3:
            out[i] = 0.3 * (hnu - ie2) / max(0.1, 11.3 - ie2)
        elif hnu < 12.9:
            out[i] = 0.3
        elif hnu < 15.0:
            out[i] = 0.3 + (beta - 0.3) * (hnu - 12.9) / 2.1
        else:
            out[i] = beta
    return np.clip(out, 0.0, 1.0)


def sigma_abs_c(E: np.ndarray) -> np.ndarray:
    """TD-DFT mean photoabsorption cross section per C [10^-18 cm^2/C] + E^-2.5 EUV tail."""
    out = np.interp(E, TDDFT_E, TDDFT_SIG)
    hi = E > 20.0
    out[hi] = TDDFT_SIG[-1] * ((E[hi] / 20.0) ** (-2.5))
    return out


def draine_fuv_flux(E: np.ndarray) -> np.ndarray:
    """Draine (1978, ApJS 36, 595) standard diffuse-ISM FUV photon flux."""
    return np.where((E >= 6.0) & (E <= 13.6),
                    np.maximum(0.0, 1.658e6 * E - 2.152e5 * (E ** 2) + 6.919e3 * (E ** 3)),
                    0.0)


def ostar_euv_flux(E: np.ndarray, t_eff: float = 35000.0) -> np.ndarray:
    """Representative O-star H II / ionization-front EUV photon flux."""
    kT = KB_EV_K * t_eff
    return np.where((E >= 13.6) & (E <= 40.0), (E ** 2) / np.expm1(E / kT), 0.0)


def dication_frag_prob(
    E_arr: np.ndarray, ie2: float, e_grid: np.ndarray, P_diss_2plus: np.ndarray
) -> np.ndarray:
    """Post-ionization dication fragmentation probability under assumed Beta(2,2) energy sharing."""
    x_gl, w_gl = np.polynomial.legendre.leggauss(15)
    u = 0.5 * (x_gl + 1.0)
    wu = 0.5 * w_gl * (6.0 * u * (1.0 - u))
    out = np.zeros_like(E_arr, dtype=float)
    for i, E in enumerate(E_arr):
        avail = E - ie2
        if avail <= 0.5:
            continue
        e_int = avail * u
        p_vals = np.interp(e_int, e_grid, P_diss_2plus)
        out[i] = float(np.sum(wu * p_vals))
    return out


def wd01_ie2(nc: int) -> float:
    """Weingartner & Draine (2001) / Wenzel et al. (2020, Eqs. 1-2) sphere-capacitor IE2 [eV]."""
    a_nm = (nc / 468.0) ** (1.0 / 3.0)
    return 3.9 + (1.4399645 / a_nm) * (1.5 + 3.0 * (0.03 / a_nm))


def find_e50(e_grid: np.ndarray, P: np.ndarray) -> float:
    """Linear-interpolated 50% dissociation threshold energy E_50 [eV]."""
    if P[-1] < 0.5:
        return float("nan")
    idx = int(np.argmax(P >= 0.5))
    if idx == 0:
        return float(e_grid[0])
    p0, p1 = P[idx - 1], P[idx]
    frac = (0.5 - p0) / max(1e-12, p1 - p0)
    return float(e_grid[idx - 1] + frac * (e_grid[idx] - e_grid[idx - 1]))


# =============================================================================
# Full 5-Suite Verification & Production Pipeline
# =============================================================================

def main():
    t_start = time.time()
    e_grid = np.linspace(0.0, 42.0, 841)  # dE = 0.05 eV across 0-42 eV

    # Exact Borja et al. (2026, arXiv:2601.02173v3) Table I RF inputs (FC + HT at 2000 K; ONLY 3 cations!)
    RF_NP_BORJA = [(0.73, 0.0009503), (1.93, 0.08405)]
    RF_AN_BORJA = [(1.10, 0.007641), (1.76, 0.1656)]
    RF_PY_BORJA = [(0.85, 0.001817), (1.59, 0.04441), (1.88, 0.07711)]
    # Exact Bernard et al. (2023, hal-04088226) Table 3 RF input (A_RF = 5.0e6 s^-1 at 1.40 eV => f = 0.0588)
    RF_TET_BERNARD = [(1.40, 0.0588)]
    # Stockett et al. (2023, arXiv:2209.05229) exact 1-CNN+ RF input
    RF_CNN_STOCKETT = [(1.10, 0.011)]

    print("=" * 92)
    print("SUITE 1: MICROCANONICAL DoS, THERMAL, IR, RF & COMPLETE PIRENEA (MARCINIAK 2021) BENCHMARKS")
    print("=" * 92)

    # 1a. Exact Beyer-Swinehart (8 cm^-1) vs saddle-point on C18H12+
    m_tet = draine_li_modes(18, 12)
    b_tet, lr_tet = solve_beta_grid(m_tet, e_grid)
    _, rho_bs = beyer_swinehart_dos(m_tet, 11.0, grain_ev=0.001)
    bs_ratios = []
    for E_t in [3.0, 5.0, 7.0, 9.0, 10.6]:
        i_sp = int(round(E_t / 0.05))
        i_bs = int(round(E_t / 0.001))
        bs_ratios.append(rho_bs[i_bs] / math.exp(lr_tet[i_sp]))
    i10_sp, i56_sp = int(round(10.0 / 0.05)), int(round(5.6 / 0.05))
    i10_bs, i56_bs = int(round(10.0 / 0.001)), int(round(5.6 / 0.001))
    rrkm_ratio_err = abs((rho_bs[i56_bs] / rho_bs[i10_bs]) / math.exp(lr_tet[i56_sp] - lr_tet[i10_sp]) - 1.0)
    print(f"1a. Beyer-Swinehart (8 cm^-1) vs Saddle-Point (C18H12+): BS/SP = {[round(float(x), 4) for x in bs_ratios]}, RRKM ratio err = {100*rrkm_ratio_err:.2f}%")
    assert all(0.94 <= r <= 1.06 for r in bs_ratios)
    assert rrkm_ratio_err < 0.015

    # 1b. Chen, Luo & Li (2019, arXiv:1912.08426) Fig. 3 Coronene T(E)
    m_cor = draine_li_modes(24, 12)
    b_cor, lr_cor = solve_beta_grid(m_cor, e_grid)
    chen_errs = []
    for E_t, T_ref in [(13.2, 2200.0), (20.0, 3000.0), (28.5, 4000.0)]:
        T_m = 1.0 / (b_cor[int(round(E_t / 0.05))] * KB_EV_K)
        chen_errs.append(abs(T_m / T_ref - 1.0))
        print(f"1b. Coronene T({E_t:4.1f} eV): model={T_m:6.1f} K vs Chen2019={T_ref:6.1f} K ({100*(T_m/T_ref-1):+.2f}%)")
    assert max(chen_errs) < 0.01

    # 1c. CORRECTED Bernard et al. (2023, hal-04088226) Table 1 (TRUE energies 7.0-9.4 eV) & Table 3 (f=0.0588)
    kir_tet, dEir_tet = microcanonical_ir_cooling(m_tet, ir_einstein_a(m_tet), e_grid, lr_tet)
    res_tet = solve_master(e_grid, b_tet, lr_tet, [{"name": "H", "E0": 4.35, "A": 3.05e15}], kir_tet, dEir_tet, RF_TET_BERNARD)
    e50_tet = find_e50(e_grid, res_tet["P_diss_tot"])
    print("1c. Bernard et al. (2023) Tetracene+ C18H12+ [TRUE Table 1 energies 7.0-9.4 eV & Table 3 A_RF=5.0e6 s^-1]:")
    for E_t, kir_ref, krf_ref in [
        (7.0, 220, 139), (7.6, 239, None), (8.0, 252, 391),
        (8.6, 271, None), (9.0, 283, 874), (9.4, 296, 1150),
    ]:
        i = int(round(E_t / 0.05))
        rel_ir = abs(kir_tet[i] / kir_ref - 1.0)
        rf_str = ""
        if krf_ref is not None:
            krf_m = res_tet["k_rf_tot"][i]
            rel_rf = abs(krf_m / krf_ref - 1.0)
            rf_str = f" | k_RF={krf_m:6.1f} vs DESIREE {krf_ref:4d} ({100*(krf_m/krf_ref-1):+.1f}%)"
            assert rel_rf < 0.06
        print(f"    E={E_t:4.1f} eV: k_IR={kir_tet[i]:5.1f} vs Table 1={kir_ref} ({100*(kir_tet[i]/kir_ref-1):+.1f}%), <hnu_IR>={dEir_tet[i]:.3f} eV{rf_str}")
        assert rel_ir < 0.12
    print(f"    E_50(IR+RF) = {e50_tet:.2f} eV (Bernard Table 2 Gamma_diss=0.51 at 10.7 eV)")
    assert 9.8 <= e50_tet <= 11.2

    # 1d. Stockett et al. (2023, arXiv:2209.05229) 1-CNN+ (C11H7N+)
    m_cnn = draine_li_modes(11, 7, nn=1)
    b_cnn, lr_cnn = solve_beta_grid(m_cnn, e_grid)
    kir_cnn, dEir_cnn = microcanonical_ir_cooling(m_cnn, ir_einstein_a(m_cnn), e_grid, lr_cnn)
    res_cnn_ir = solve_master(e_grid, b_cnn, lr_cnn, [{"name": "HCN", "E0": 3.16, "A": 2.0e13}], kir_cnn, dEir_cnn, [])
    res_cnn_rf = solve_master(e_grid, b_cnn, lr_cnn, [{"name": "HCN", "E0": 3.16, "A": 2.0e13}], kir_cnn, dEir_cnn, RF_CNN_STOCKETT)
    e50_cnn_ir = find_e50(e_grid, res_cnn_ir["P_diss_tot"])
    e50_cnn_rf = find_e50(e_grid, res_cnn_rf["P_diss_tot"])
    print(f"1d. Stockett (2023) 1-CNN+: E_50(IR-only)={e50_cnn_ir:.2f} eV -> E_50(IR+RF)={e50_cnn_rf:.2f} eV (RF boost +{e50_cnn_rf-e50_cnn_ir:.2f} eV; DESIREE ~5.2-5.5 eV)")
    assert 5.0 <= e50_cnn_rf <= 5.8

    # 1e. COMPLETE Marciniak et al. (2021, A&A 652, A42; hal-03188560) PIRENEA Table 1 Benchmark
    # ALL 10 measured entries in Table 1 (uncertainty +/-0.15); calibration set M reported separately!
    print("1e. COMPLETE Marciniak et al. (2021) PIRENEA Table 1 Benchmark (ALL 10 measured entries, +/-0.15):")
    i105 = int(round(10.5 / 0.05))
    rf_cor_est = [(0.95, 0.010), (1.35, 0.020)]
    rf_pent_est = [(0.95, 0.015), (1.40, 0.030)]
    ch_c15_west = [{"name": "H", "E0": 4.40, "A": 4.85e15}, {"name": "C2H2", "E0": 4.08, "A": 1.70e13}]
    ch_arom = [{"name": "H", "E0": 4.41, "A": 3.05e15}]
    ch_pent_cor = [{"name": "H", "E0": 4.40, "A": 2.00e15}]
    ch_ch2 = [{"name": "H_ch2", "E0": 3.80, "A": 1.00e15}]

    def eval_pir(nc, nh, nal, chs, rfs, ir_mult=1.0):
        m = draine_li_modes(nc, nh, nal)
        b, lr = solve_beta_grid(m, e_grid)
        kir, dEir = microcanonical_ir_cooling(m, ir_einstein_a(m) * ir_mult, e_grid, lr)
        yc_ir = 1.0 - solve_master(e_grid, b, lr, chs, kir, dEir, [])["P_diss_tot"][i105]
        yc_rf = 1.0 - solve_master(e_grid, b, lr, chs, kir, dEir, rfs)["P_diss_tot"][i105]
        return float(yc_ir), float(yc_rf)

    pir_table1 = [
        ("[1-MePyr-H]+ (C17H11+)",    17, 11, 2, ch_ch2,      RF_PY_BORJA, 0.16, "Pyrene-derived"),
        ("(1) C15H9+ (from MePyr+)",  15,  9, 0, ch_c15_west, rf_pent_est, 0.29, "Pyrene-derived"),
        ("[4-EtPyr-CH3]+ (C17H11+)",  17, 11, 2, ch_ch2,      RF_PY_BORJA, 0.33, "Pyrene-derived"),
        ("(2) C15H9+ (from EtPyr+)",  15,  9, 0, ch_c15_west, rf_pent_est, 0.56, "Pyrene-derived"),
        ("Cor+ (C24H12+)",            24, 12, 0, ch_arom,     rf_cor_est,  0.92, "Coronene-scale"),
        ("[Cor-2H]+ (C24H10+)",       24, 10, 0, ch_arom,     rf_cor_est,  0.97, "Coronene-scale"),
        ("[MeCor-H]+ (C25H13+)",      25, 13, 2, ch_ch2,      rf_cor_est,  0.65, "Coronene-scale"),
        ("C23H11+ (from MeCor+)",     23, 11, 0, ch_pent_cor, rf_pent_est, 0.92, "Coronene-scale"),
        ("[EtCor-CH3]+ (C25H13+)",    25, 13, 2, ch_ch2,      rf_cor_est,  0.65, "Coronene-scale"),
        ("C23H11+ (from EtCor+)",     23, 11, 0, ch_pent_cor, rf_pent_est, 0.96, "Coronene-scale"),
    ]
    chi2_pir_ir = chi2_pir_rf = 0.0
    chi2_cor_ir = chi2_cor_rf = 0.0
    chi2_pyr_ir = chi2_pyr_rf = 0.0
    n1_ir = n1_rf = n2_rf = n1_cor_rf = n1_pyr_rf = 0
    max_abs_z_rf = 0.0
    for idx, (lbl, nc, nh, nal, chs, rfs, y_obs, grp) in enumerate(pir_table1, 1):
        yc_ir, yc_rf = eval_pir(nc, nh, nal, chs, rfs)
        z_ir = (yc_ir - y_obs) / 0.15
        z_rf = (yc_rf - y_obs) / 0.15
        chi2_pir_ir += z_ir ** 2
        chi2_pir_rf += z_rf ** 2
        max_abs_z_rf = max(max_abs_z_rf, abs(z_rf))
        if abs(z_ir) <= 1.0:
            n1_ir += 1
        if abs(z_rf) <= 1.0:
            n1_rf += 1
        if abs(z_rf) <= 2.0:
            n2_rf += 1
        if grp == "Coronene-scale":
            chi2_cor_ir += z_ir ** 2
            chi2_cor_rf += z_rf ** 2
            if abs(z_rf) <= 1.0:
                n1_cor_rf += 1
        else:
            chi2_pyr_ir += z_ir ** 2
            chi2_pyr_rf += z_rf ** 2
            if abs(z_rf) <= 1.0:
                n1_pyr_rf += 1
        print(f"    {idx:2d}. {lbl:26s} [{grp:14s}]: IR={yc_ir:.3f} (z={z_ir:+.2f}) | IR+RF={yc_rf:.3f} (z={z_rf:+.2f}) vs obs={y_obs:.2f}+/-0.15")

    print(f"    TOTAL (all 10 measured Table 1 entries): chi2_IR={chi2_pir_ir:.2f} (1s: {n1_ir}/10) | chi2_IR+RF={chi2_pir_rf:.2f} (1s: {n1_rf}/10, 2s: {n2_rf}/10, max|z|={max_abs_z_rf:.2f})")
    print(f"    Coronene-scale subset (6 entries, Nc>=23): chi2_IR={chi2_cor_ir:.2f} | chi2_IR+RF={chi2_cor_rf:.2f} (1s: {n1_cor_rf}/6; uses [Estimated] RF)")
    print(f"    Pyrene-derived subset (4 entries, Nc=15-17): chi2_IR={chi2_pyr_ir:.2f} | chi2_IR+RF={chi2_pyr_rf:.2f} (1s: {n1_pyr_rf}/4; MODEL FAILS)")
    assert n1_cor_rf == 6 and n1_pyr_rf == 0 and n1_rf == 6 and max_abs_z_rf > 3.5

    # Diagnostic check on C15H9+ & C17H11+ confirming reviewer's <=0.03 bound under all standard inputs
    print("    C15H9+ & C17H11+ diagnostic sensitivity (standard barriers/RF vs elevated barrier/dynamic RF):")
    c15_std_max = 0.0
    for dlbl, nc, nh, nal, chs, rfs, irm in [
        ("C15H9+ West R7+R6 + Pyr Borja RF",       15,  9, 0, ch_c15_west, RF_PY_BORJA, 1.0),
        ("C15H9+ West R7+R6 + Cor est RF",         15,  9, 0, ch_c15_west, rf_cor_est,  1.0),
        ("C15H9+ West R7+R6 + PentCor est RF",     15,  9, 0, ch_c15_west, rf_pent_est, 1.0),
        ("C15H9+ Arom 4.41/3.05e15 + PentCor RF",  15,  9, 0, ch_arom,     rf_pent_est, 1.0),
        ("C15H9+ PentCor 4.40/2.0e15 + PentCor RF",15,  9, 0, ch_pent_cor, rf_pent_est, 1.0),
        ("C15H9+ West R7+R6 + dynamic RF(0.6,0.1)",15,  9, 0, ch_c15_west, [(0.60, 0.10)], 1.0),
        ("C15H9+ West R7 +1sig(5.14) + PentCor RF",15,  9, 0, [{"name":"H","E0":5.14,"A":4.85e15}], rf_pent_est, 1.0),
        ("C17H11+ Arom 4.41/3.05e15 + Pyr Borja RF",17, 11, 2, ch_arom,    RF_PY_BORJA, 1.0),
        ("C17H11+ Arom 4.41/3.05e15 + Cor est RF", 17, 11, 2, ch_arom,     rf_cor_est,  1.0),
    ]:
        yir, yrf = eval_pir(nc, nh, nal, chs, rfs, irm)
        if dlbl.startswith("C15H9+") and ("dynamic" not in dlbl) and ("+1sig" not in dlbl):
            c15_std_max = max(c15_std_max, yrf)
        print(f"      {dlbl:44s}: IR={yir:.4f}, IR+RF={yrf:.4f}")
    assert c15_std_max <= 0.03, f"Expected standard C15H9+ Y_cool <= 0.03, got {c15_std_max}"
    print(f"      -> Confirmed: all standard aromatic/West barriers + Pyr/Cor/Pent RF give C15H9+ Y_cool <= {c15_std_max:.4f} (<=0.03) vs obs 0.29 & 0.56.")

    # Separate internal consistency check on Marciniak Sect. 4.1 calibration-assumption set M (EXCLUDED from validation!)
    print("    Calibration-assumption set M (Marciniak Sect. 4.1 assumed Y_cool=0 to derive gamma; EXCLUDED from validation):")
    pir_cal_M = [
        ("Pyr+ (C16H10+)",      16, 10, 0, [{"name":"H","E0":4.40,"A":3.05e15}], RF_PY_BORJA),
        ("[Pyr-H]+ (C16H9+)",   16,  9, 0, [{"name":"H","E0":3.16,"A":3.05e15}], RF_PY_BORJA),
        ("[Pyr-2H]+ (C16H8+)",  16,  8, 0, [{"name":"H","E0":4.40,"A":3.05e15}], RF_PY_BORJA),
        ("MePyr+ (C17H12+)",    17, 12, 3, [{"name":"H","E0":2.80,"A":1.00e14}], RF_PY_BORJA),
        ("EtPyr+ (C18H14+)",    18, 14, 5, [{"name":"CH3","E0":2.48,"A":1.00e14}], RF_PY_BORJA),
        ("[Cor-H]+ (C24H11+)",  24, 11, 0, [{"name":"H","E0":3.16,"A":3.05e15}], rf_cor_est),
        ("MeCor+ (C25H14+)",    25, 14, 3, [{"name":"H","E0":2.80,"A":1.00e14}], rf_cor_est),
        ("EtCor+ (C26H16+)",    26, 16, 5, [{"name":"CH3","E0":2.48,"A":1.00e14}], rf_cor_est),
    ]
    for lbl, nc, nh, nal, chs, rfs in pir_cal_M:
        yir, yrf = eval_pir(nc, nh, nal, chs, rfs)
        assert yrf < 0.05
        print(f"      [Cal-assump] {lbl:20s}: IR={yir:.4f}, IR+RF={yrf:.4f} (assumed 0 in Marciniak Sect. 4.1)")

    # =========================================================================
    print("\n" + "=" * 92)
    print("SUITE 2: JOINT 12-MOLECULE SOLEIL LTQ CALIBRATION — MODEL A vs MODEL B DEGENERACY")
    print("=" * 92)

    # Exact primary-literature inputs where available (see Provenance Table in SOLUTION.md)
    cal_specs = [
        ("Anthracene", "zhen", 14, 10, 11.70, 4.30, 3.05e15, RF_AN_BORJA),
        ("Pyrene",     "zhen", 16, 10, 11.70, 4.40, 3.05e15, RF_PY_BORJA),
        ("Tetracene",  "zhen", 18, 12, 10.90, 4.35, 3.05e15, RF_TET_BERNARD),
        ("Perylene",   "zhen", 20, 12, 10.75, 4.75, 5.47e15, [(1.40, 0.050)]),
        ("BghiP",      "zhen", 22, 12, 10.85, 4.41, 3.05e15, [(1.00, 0.012), (1.45, 0.025)]),
        ("Coronene",   "zhen", 24, 12, 10.95, 4.41, 3.05e15, [(0.95, 0.010), (1.35, 0.020)]),
        ("DBaeP",      "zhen", 24, 14, 10.65, 4.44, 1.82e16, [(1.00, 0.015), (1.50, 0.030)]),
        ("DBalP",      "zhen", 24, 14, 10.65, 2.85, 3.95e13, [(1.00, 0.015), (1.50, 0.030)]),
        ("C30H14+",    "wenz", 30, 14, 10.20, 4.41, 3.05e15, [(0.90, 0.015), (1.35, 0.030)]),
        ("C32H14+",    "wenz", 32, 14, 10.00, 4.41, 3.05e15, [(0.90, 0.015), (1.35, 0.030)]),
        ("C36H18+",    "wenz", 36, 18, 10.00, 4.41, 3.05e15, [(0.85, 0.015), (1.30, 0.030)]),
        ("C48H20+",    "wenz", 48, 20,  9.10, 4.41, 3.05e15, [(0.80, 0.020), (1.20, 0.040)]),
    ]
    pre = {}
    for key, src, nc, nh, ae2, E0, A, rfs in cal_specs:
        m = draine_li_modes(nc, nh)
        b, lr = solve_beta_grid(m, e_grid)
        kir, dEir = microcanonical_ir_cooling(m, ir_einstein_a(m), e_grid, lr)
        z_he = he_collision_rate(nc)
        if src == "wenz":
            arr = np.array(WENZEL_BR[key], dtype=float)
            E_obs, BR_obs, dBR_obs = arr[:, 0], arr[:, 1], arr[:, 2]
        else:
            E_obs, BR_obs = ZHEN2016_BR[key]
            dBR_obs = np.full_like(BR_obs, 0.025)
        pre[key] = {
            "src": src, "nc": nc, "nh": nh, "ae2": ae2, "E0": E0, "A": A, "rfs": rfs,
            "z_he": z_he, "modes": m, "betas": b, "lr": lr, "kir": kir, "dEir": dEir,
            "E_obs": E_obs, "BR_obs": BR_obs, "dBR_obs": dBR_obs,
        }

    ahe_grid = np.array([0.0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.45, 0.65, 1.00])
    pd_cache = {key: np.zeros((len(ahe_grid), len(mo["E_obs"]))) for key, mo in pre.items()}
    for ia, ahe in enumerate(ahe_grid):
        for key, mo in pre.items():
            res = solve_master(e_grid, mo["betas"], mo["lr"], [{"name": "H", "E0": mo["E0"], "A": mo["A"]}],
                               mo["kir"], mo["dEir"], mo["rfs"], z_coll=mo["z_he"], alpha_he=ahe, t_bath=293.0, t_obs=0.8)
            P_th, _ = thermal_convolve(e_grid, res["P_diss_tot"], mo["modes"], 293.0)
            pd_cache[key][ia] = np.interp(mo["E_obs"], e_grid, P_th)

    def get_pd(key, ahe):
        idx = max(0, min(len(ahe_grid) - 2, int(np.searchsorted(ahe_grid, ahe)) - 1))
        f = (ahe - ahe_grid[idx]) / (ahe_grid[idx + 1] - ahe_grid[idx])
        return (1.0 - f) * pd_cache[key][idx] + f * pd_cache[key][idx + 1]

    def fit_soleil(mode):
        def resid(params):
            ahe, p_ns30, k_ns = params[6], params[7], params[8]
            r = []
            for key, mo in pre.items():
                E = mo["E_obs"]
                ymode = "A_wenzel" if mode == "A_wenzel" else "B_univ"
                Yi = y_ion_model(E, mo["ae2"], mo["nc"], tuple(params[:6]), ymode)
                if mode == "no_trap_cool":
                    Yf = 1.0 - Yi
                else:
                    Pd = get_pd(key, ahe)
                    p_ns = p_ns30 * math.exp(-k_ns * (mo["nc"] - 30.0))
                    Y_ns = p_ns * (1.0 - Yi)
                    Yf = Y_ns + (1.0 - Yi - Y_ns) * Pd
                BR = np.where(Yi + Yf > 1e-12, Yi / (Yi + Yf), 0.0)
                m_fit = E >= mo["ae2"] + 0.15
                w = 1.0 / np.maximum(mo["dBR_obs"][m_fit], 0.020)
                r.append((BR[m_fit] - mo["BR_obs"][m_fit]) * w)
            return np.concatenate(r)

        res = optimize.least_squares(
            resid,
            x0=[0.31, 0.90, 13.3, 0.60, 2.80, 0.885, 0.30, 0.065, 0.20],
            bounds=([0.20, 0.25, 12.2, 0.0, 1.0, 0.84, 0.01, 0.005, 0.05],
                    [0.42, 2.50, 14.5, 1.5, 6.0, 0.94, 0.99, 0.30, 0.45]),
        )
        return res.x, float(np.sum(res.fun ** 2)), len(res.fun)

    pA, chi2_A, n_fit = fit_soleil("A_wenzel")
    pB, chi2_B, _ = fit_soleil("B_univ")
    _, chi2_nocool, _ = fit_soleil("no_trap_cool")
    p_yion_A, ahe_A, pns30_A, kns_A = tuple(pA[:6]), float(pA[6]), float(pA[7]), float(pA[8])
    p_yion_B, ahe_B, pns30_B, kns_B = tuple(pB[:6]), float(pB[6]), float(pB[7]), float(pB[8])

    print(f"Model A (Intrinsic Wenzel beta(N_C) for N_C>=32; dof={n_fit-9}): chi^2 = {chi2_A:.1f}")
    print(f"  Y_ion^true: alpha_1={pA[0]:.3f}, w1={pA[1]:.3f} eV, E_on0={pA[2]:.3f} eV, c_ie={pA[3]:.3f}, w_sig={pA[4]:.3f} eV, Y_20(<32)={pA[5]:.4f}")
    print(f"  Trap He & NS H-loss: alpha_He={ahe_A:.3f}, p_ns(30)={pns30_A:.4f}, k_ns={kns_A:.4f} /C")
    print(f"Model B (Size-independent Y_20^true + cooling quenching; dof={n_fit-9}): chi^2 = {chi2_B:.1f}")
    print(f"  Y_ion^true: alpha_1={pB[0]:.3f}, w1={pB[1]:.3f} eV, E_on0={pB[2]:.3f} eV, c_ie={pB[3]:.3f}, w_sig={pB[4]:.3f} eV, Y_20={pB[5]:.4f}")
    print(f"  Trap He & NS H-loss: alpha_He={ahe_B:.3f}, p_ns(30)={pns30_B:.4f}, k_ns={kns_B:.4f} /C")
    print(f"Null (No trap cooling): chi^2 = {chi2_nocool:.1f} ({chi2_nocool/chi2_A:.1f}x worse than Model A, {chi2_nocool/chi2_B:.1f}x worse than Model B)")
    print(f"Model comparison: Delta_chi^2 (B - A) = {chi2_B - chi2_A:+.1f} -> SOLEIL LTQ data DO NOT favor Model B over Model A!")
    assert chi2_A < chi2_B and chi2_nocool > 25.0 * chi2_B

    tot_sq_A = tot_sq_B = w_sq_A = w_sq_B = z_sq_A = z_sq_B = 0.0
    tot_n = w_n = z_n = 0
    for key, mo in pre.items():
        E = mo["E_obs"]
        m_fit = E >= mo["ae2"] + 0.15
        rmses, bends = [], []
        for mode_k, p_k in [("A_wenzel", pA), ("B_univ", pB)]:
            Yi = y_ion_model(E, mo["ae2"], mo["nc"], tuple(p_k[:6]), mode_k)
            Pd = get_pd(key, p_k[6])
            p_ns = p_k[7] * math.exp(-p_k[8] * (mo["nc"] - 30.0))
            Yf = p_ns * (1.0 - Yi) + (1.0 - Yi) * (1.0 - p_ns) * Pd
            BR = np.where(Yi + Yf > 1e-12, Yi / (Yi + Yf), 0.0)
            err = BR[m_fit] - mo["BR_obs"][m_fit]
            rmses.append(math.sqrt(float(np.mean(err ** 2))))
            bends.append(float(BR[-1]))
            if mode_k == "A_wenzel":
                tot_sq_A += float(np.sum(err ** 2))
                if mo["src"] == "wenz":
                    w_sq_A += float(np.sum(err ** 2))
                else:
                    z_sq_A += float(np.sum(err ** 2))
            else:
                tot_sq_B += float(np.sum(err ** 2))
                if mo["src"] == "wenz":
                    w_sq_B += float(np.sum(err ** 2))
                else:
                    z_sq_B += float(np.sum(err ** 2))
        tot_n += int(np.sum(m_fit))
        if mo["src"] == "wenz":
            w_n += int(np.sum(m_fit))
        else:
            z_n += int(np.sum(m_fit))
        print(f"    {key:11s} (Nc={mo['nc']:2d}): RMSE_A={rmses[0]:.4f}, RMSE_B={rmses[1]:.4f} | BR_end: A={bends[0]:.3f}, B={bends[1]:.3f}, obs={mo['BR_obs'][-1]:.3f}")
    print(f"  Summary RMSE (n={tot_n}): Model A={math.sqrt(tot_sq_A/tot_n):.4f} (Wenz={math.sqrt(w_sq_A/w_n):.4f}, Zhen={math.sqrt(z_sq_A/z_n):.4f}) | Model B={math.sqrt(tot_sq_B/tot_n):.4f} (Wenz={math.sqrt(w_sq_B/w_n):.4f}, Zhen={math.sqrt(z_sq_B/z_n):.4f})")

    # Out-of-sample check 1: Wenzel PhotoionizationYield plateau [11.3-12.9 eV] under BOTH models
    E_pl = np.linspace(11.3, 12.9, 17)
    print("  Out-of-sample Wenzel PhotoionizationYield plateau [11.3-12.9 eV] (Model A vs Model B):")
    for key in ["C30H14+", "C32H14+", "C36H18+", "C48H20+"]:
        y_obs, dy_obs = WENZEL_YIELD_PLATEAU[key]
        y_pred_A = float(np.mean(y_ion_model(E_pl, pre[key]["ae2"], pre[key]["nc"], p_yion_A, "A_wenzel")))
        y_pred_B = float(np.mean(y_ion_model(E_pl, pre[key]["ae2"], pre[key]["nc"], p_yion_B, "B_univ")))
        sc_B = (pB[5] / 0.9831) if key == "C48H20+" else 1.0
        print(f"    {key:8s}: obs(Wenzel raw)={y_obs:.3f}+/-{dy_obs:.3f} (B-debiased={y_obs*sc_B:.3f}) | pred_A={y_pred_A:.3f}, pred_B={y_pred_B:.3f}")

    # Out-of-sample check 2 & Discriminating Observables: Trap BR_ion^trap(20-35 eV) for HBC+, C48H20+, Circumcor+
    print("  Discriminating High-Energy Trap Observable BR_ion^trap(E) at 20-35 eV (above E50_trap):")
    disc_res = {}
    for name, nc, nh, ie2, rfs, tobs in [
        ("HBC+ (C42H18+)",  42, 18, 9.72, [(0.82, 0.018), (1.25, 0.035)], 0.5),
        ("C48H20+ (Dicor)", 48, 20, 9.10, [(0.80, 0.020), (1.20, 0.040)], 0.8),
        ("Circumcor (C54)", 54, 18, 9.01, [(0.78, 0.020), (1.15, 0.040)], 0.8),
    ]:
        m = draine_li_modes(nc, nh)
        b, lr = solve_beta_grid(m, e_grid)
        kir, dEir = microcanonical_ir_cooling(m, ir_einstein_a(m), e_grid, lr)
        z_he = he_collision_rate(nc)
        E_test = np.array([20.0, 22.0, 24.0, 26.0, 28.0, 30.0, 35.0])
        res_A = solve_master(e_grid, b, lr, [{"name": "H", "E0": 4.41, "A": 3.05e15}], kir, dEir, rfs, z_coll=z_he, alpha_he=ahe_A, t_bath=293.0, t_obs=tobs)
        P_A, _ = thermal_convolve(e_grid, res_A["P_diss_tot"], m, 293.0)
        res_B = solve_master(e_grid, b, lr, [{"name": "H", "E0": 4.41, "A": 3.05e15}], kir, dEir, rfs, z_coll=z_he, alpha_he=ahe_B, t_bath=293.0, t_obs=tobs)
        P_B, _ = thermal_convolve(e_grid, res_B["P_diss_tot"], m, 293.0)

        def calc_br(p_k, mode_k, P_th):
            Yi = y_ion_model(E_test, ie2, nc, tuple(p_k[:6]), mode_k)
            Pd = np.interp(E_test, e_grid, P_th)
            p_ns = p_k[7] * math.exp(-p_k[8] * (nc - 30.0))
            Yf = p_ns * (1.0 - Yi) + (1.0 - Yi) * (1.0 - p_ns) * Pd
            return Yi / (Yi + Yf)

        brA = calc_br(pA, "A_wenzel", P_A)
        brB = calc_br(pB, "B_univ", P_B)
        brBf = calc_br(pB, "B_flat", P_B)
        disc_res[name] = (brA, brB, brBf)
        print(f"    {name:16s} E=[20,22,24,26,28,30,35] eV:")
        print(f"      Model A (Wenzel beta):         {[round(float(x), 3) for x in brA]}")
        print(f"      Model B (Univ Y20, ramp->.96): {[round(float(x), 3) for x in brB]}")
        print(f"      Model B (Univ Y20, flat>.20):  {[round(float(x), 3) for x in brBf]}")
    # Assert clear >= 0.06 separation at 26 eV for C48H20+ and >= 0.075 for C54H18+
    assert (disc_res["C48H20+ (Dicor)"][0][3] - disc_res["C48H20+ (Dicor)"][1][3]) > 0.06
    assert (disc_res["Circumcor (C54)"][0][3] - disc_res["Circumcor (C54)"][1][3]) > 0.07

    # =========================================================================
    print("\n" + "=" * 92)
    print("SUITE 3: GAP A — LAB LTQ TRAP -> COLLISION-FREE ISM TRANSFER (N_C=10-150, MODEL A vs B)")
    print("=" * 92)
    compact_series = [
        ("Naphthalene",   10, 8,  13.39, RF_NP_BORJA),
        ("Anthracene",    14, 10, 11.70, RF_AN_BORJA),
        ("Pyrene",        16, 10, 11.70, RF_PY_BORJA),
        ("Tetracene",     18, 12, 10.90, RF_TET_BERNARD),
        ("Perylene",      20, 12, 10.75, [(1.40, 0.050)]),
        ("Coronene",      24, 12, 10.95, [(0.95, 0.010), (1.35, 0.020)]),
        ("C30H14+",       30, 14, 10.20, [(0.90, 0.015), (1.35, 0.030)]),
        ("Ovalene",       32, 14, 10.00, [(0.90, 0.015), (1.35, 0.030)]),
        ("DBPP",          36, 18, 10.00, [(0.85, 0.015), (1.30, 0.030)]),
        ("HBC",           42, 18,  9.72, [(0.82, 0.018), (1.25, 0.035)]),
        ("Dicoronylene",  48, 20,  9.10, [(0.80, 0.020), (1.20, 0.040)]),
        ("Circumcor",     54, 18,  9.01, [(0.78, 0.020), (1.15, 0.040)]),
        ("Circumoval",    66, 20,  8.52, [(0.75, 0.022), (1.10, 0.045)]),
        ("Compact-96",    96, 24, wd01_ie2(96),  [(0.70, 0.025), (1.05, 0.050)]),
        ("Compact-120",  120, 28, wd01_ie2(120), [(0.65, 0.025), (1.00, 0.050)]),
        ("Compact-150",  150, 32, wd01_ie2(150), [(0.60, 0.025), (0.95, 0.050)]),
    ]
    print(f"{'Species':13s} {'Nc':>3s} {'IE2':>5s} {'E50_trp':>7s} {'E50_ISM':>7s} {'E50_IR':>7s} {'dE_th':>6s} {'dE_He':>6s} {'dE_RF':>6s} | {'Yion20A':>7s} {'Yrad20A':>7s} | {'Yion20B':>7s} {'Yrad20B':>7s} {'Y2f30_B':>7s}")
    gap_a_rows = {}
    for name, nc, nh, ie2, rfs in compact_series:
        m = draine_li_modes(nc, nh)
        b, lr = solve_beta_grid(m, e_grid)
        kir, dEir = microcanonical_ir_cooling(m, ir_einstein_a(m), e_grid, lr)
        ch = [{"name": "H", "E0": 4.41, "A": 3.05e15}]
        z_he = he_collision_rate(nc)

        r_trap_0 = solve_master(e_grid, b, lr, ch, kir, dEir, rfs, z_coll=z_he, alpha_he=ahe_B, t_bath=293.0, t_obs=0.8)
        P_trap, _ = thermal_convolve(e_grid, r_trap_0["P_diss_tot"], m, 293.0)
        e50_trap = find_e50(e_grid, P_trap)
        e50_cold_trap = find_e50(e_grid, r_trap_0["P_diss_tot"])

        r_ism_rf = solve_master(e_grid, b, lr, ch, kir, dEir, rfs)
        P_ism_rf = r_ism_rf["P_diss_tot"]
        e50_ism_rf = find_e50(e_grid, P_ism_rf)

        r_ism_ir = solve_master(e_grid, b, lr, ch, kir, dEir, [])
        e50_ism_ir = find_e50(e_grid, r_ism_ir["P_diss_tot"])

        r_trap_dark = solve_master(e_grid, b, lr, ch, kir, dEir, [], z_coll=z_he, alpha_he=ahe_B, t_bath=293.0, t_obs=0.8)
        P_trap_dark, _ = thermal_convolve(e_grid, r_trap_dark["P_diss_tot"], m, 293.0)
        e50_trap_dark = find_e50(e_grid, P_trap_dark)

        dE_coul = 0.50 * math.sqrt(24.0 / nc)
        ch_2p = [{"name": "H_2+", "E0": max(2.2, 4.41 - dE_coul), "A": 3.05e15}]
        r_2p = solve_master(e_grid, b, lr, ch_2p, kir * 2.5, dEir, [(2.2, 0.02)])

        E_eval = np.array([12.0, 20.0, 30.0])
        Pd_ism = np.interp(E_eval, e_grid, P_ism_rf)
        Yi_A = y_ion_model(E_eval, ie2, nc, p_yion_A, "A_wenzel")
        Yi_B = y_ion_model(E_eval, ie2, nc, p_yion_B, "B_univ")
        p_ns_A = min(0.15, pns30_A * math.exp(-kns_A * (nc - 30.0))) if nc >= 24 else 0.0
        p_ns_B = min(0.15, pns30_B * math.exp(-kns_B * (nc - 30.0))) if nc >= 24 else 0.0
        Yrad_A = (1.0 - Yi_A) * (1.0 - p_ns_A) * (1.0 - Pd_ism)
        Yrad_B = (1.0 - Yi_B) * (1.0 - p_ns_B) * (1.0 - Pd_ism)
        Y2f_B = Yi_B * dication_frag_prob(E_eval, ie2, e_grid, r_2p["P_diss_tot"])

        dE_th = e50_cold_trap - e50_trap
        dE_he = e50_ism_rf - e50_cold_trap
        dE_rf = e50_ism_rf - e50_ism_ir
        gap_a_rows[name] = (e50_trap, e50_ism_rf, e50_ism_ir, e50_trap_dark, Yrad_A[1], Yrad_B[1])
        fmt = lambda v: f"{v:7.2f}" if np.isfinite(v) else "  >42.0"
        fm6 = lambda v: f"{v:+6.2f}" if np.isfinite(v) else "   nan"
        print(f"{name:13s} {nc:3d} {ie2:5.2f} {fmt(e50_trap)} {fmt(e50_ism_rf)} {fmt(e50_ism_ir)} {fm6(dE_th)} {fm6(dE_he)} {fm6(dE_rf)} | {Yi_A[1]:7.3f} {Yrad_A[1]:7.3f} | {Yi_B[1]:7.3f} {Yrad_B[1]:7.3f} {Y2f_B[2]:7.3f}")

    print(f"  RF-dark contrast (Coronene C24):     E50_trap(dark)={gap_a_rows['Coronene'][3]:.2f} -> E50_ISM(IR)={gap_a_rows['Coronene'][2]:.2f} (shift {gap_a_rows['Coronene'][2]-gap_a_rows['Coronene'][3]:+.2f} eV)")
    print(f"  RF-dark contrast (Dicoronylene C48): E50_trap(dark)={gap_a_rows['Dicoronylene'][3]:.2f} -> E50_ISM(IR)={gap_a_rows['Dicoronylene'][2]:.2f} (shift {gap_a_rows['Dicoronylene'][2]-gap_a_rows['Dicoronylene'][3]:+.2f} eV)")
    assert gap_a_rows["Dicoronylene"][4] < 0.03 and gap_a_rows["Dicoronylene"][5] > 0.09

    # =========================================================================
    print("\n" + "=" * 92)
    print("SUITE 4: GAP B — 33-SPECIES CATALOG (PROVENANCE TIERS 1/2/3, MODEL A vs B, HONEST MC CIs)")
    print("=" * 92)

    # Strict 3-tier provenance classification:
    #   T1 (Full primary-lit anchor): primary-lit RF + primary-lit/class barrier + lit IE2 (or >13.3 eV)
    #   T2 (Partial primary-lit anchor): >=2 species-specific lit inputs (IE2 + lit barrier or SOLEIL BR), [Estimated] RF
    #   T3 (Analog-estimated / exploratory): <=1 species-specific lit input; barriers and/or RF are [Estimated]
    catalog = [
        # --- Class 1: Compact pericondensed (N_C = 10 to 150) ---
        dict(tier="T1", cls="Compact", name="Naphthalene+", nc=10, nh=8, nal=0, nn=0, ie2=13.39,
             chs=[{"name":"H","E0":4.41,"A":3.05e15}, {"name":"C2H2","E0":4.16,"A":1.0e15}], rfs=RF_NP_BORJA,
             dE_ex=0.0, sE0=0.40, slnA=1.2, sIE2=0.25, sEel=0.05, slogf=0.25, has_ns=False,
             ie2_src="Lit+shift: Malloci2007 T.A1 (13.19+0.20)", ch_src="Lit-class: West2018 sp2/C2H2; Joblin2019 A", rf_src="Lit: Borja2026 T.I"),
        dict(tier="T1", cls="Compact", name="Pyrene+", nc=16, nh=10, nal=0, nn=0, ie2=11.70,
             chs=[{"name":"H","E0":4.40,"A":3.05e15}], rfs=RF_PY_BORJA,
             dE_ex=0.0, sE0=0.45, slnA=1.2, sIE2=0.10, sEel=0.05, slogf=0.25, has_ns=False,
             ie2_src="Lit: Zhen2016 T.1 (11.7+/-0.1)", ch_src="Lit-class: West2018 sp2 avg (R17 4.16+/-0.69, Ling 4.60); Joblin2019 A", rf_src="Lit: Borja2026 T.I (D1-D3)"),
        dict(tier="T2", cls="Compact", name="Coronene+", nc=24, nh=12, nal=0, nn=0, ie2=10.95,
             chs=[{"name":"H","E0":4.41,"A":3.05e15}], rfs=[(0.95, 0.010), (1.35, 0.020)],
             dE_ex=0.0, sE0=0.83, slnA=1.5, sIE2=0.05, sEel=0.20, slogf=0.50, has_ns=True,
             ie2_src="Lit: Zhen2016 T.1 (10.95+/-0.05)", ch_src="Lit: West2018 R20 (4.41+/-0.83); Joblin2019 ILT A", rf_src="Estimated (PIRENEA-consistent)"),
        dict(tier="T2", cls="Compact", name="Ovalene+", nc=32, nh=14, nal=0, nn=0, ie2=10.00,
             chs=[{"name":"H","E0":4.41,"A":3.05e15}], rfs=[(0.90, 0.015), (1.35, 0.030)],
             dE_ex=0.0, sE0=0.50, slnA=1.5, sIE2=0.10, sEel=0.20, slogf=0.50, has_ns=True,
             ie2_src="Lit: Wenzel2020 T.1 (10.0+/-0.1)", ch_src="Estimated: West2018 sp2 + Joblin2019 A (SOLEIL BR cal)", rf_src="Estimated"),
        dict(tier="T2", cls="Compact", name="Dicoronylene+", nc=48, nh=20, nal=0, nn=0, ie2=9.10,
             chs=[{"name":"H","E0":4.41,"A":3.05e15}], rfs=[(0.80, 0.020), (1.20, 0.040)],
             dE_ex=0.0, sE0=0.50, slnA=1.5, sIE2=0.20, sEel=0.20, slogf=0.50, has_ns=True,
             ie2_src="Lit: Wenzel2020 T.1 (9.1+/-0.2)", ch_src="Lit-model: Joblin2019 S4.2 (SOLEIL BR cal)", rf_src="Estimated"),
        dict(tier="T3", cls="Compact", name="Circumcoronene+", nc=54, nh=18, nal=0, nn=0, ie2=9.01,
             chs=[{"name":"H","E0":4.41,"A":3.05e15}], rfs=[(0.78, 0.020), (1.15, 0.040)],
             dE_ex=0.0, sE0=0.50, slnA=1.8, sIE2=0.25, sEel=0.25, slogf=0.60, has_ns=True,
             ie2_src="Lit+shift: Malloci2007 T.A1 (8.81+0.20)", ch_src="Estimated: Cor+ analog", rf_src="Estimated"),
        dict(tier="T3", cls="Compact", name="Circumovalene+", nc=66, nh=20, nal=0, nn=0, ie2=8.52,
             chs=[{"name":"H","E0":4.41,"A":3.05e15}], rfs=[(0.75, 0.022), (1.10, 0.045)],
             dE_ex=0.0, sE0=0.50, slnA=1.8, sIE2=0.25, sEel=0.25, slogf=0.60, has_ns=True,
             ie2_src="Lit+shift: Malloci2007 T.A1 (8.32+0.20)", ch_src="Estimated: Cor+ analog", rf_src="Estimated"),
        dict(tier="T3", cls="Compact", name="Compact-C96H24+", nc=96, nh=24, nal=0, nn=0, ie2=wd01_ie2(96),
             chs=[{"name":"H","E0":4.41,"A":3.05e15}], rfs=[(0.70, 0.025), (1.05, 0.050)],
             dE_ex=0.0, sE0=0.50, slnA=1.8, sIE2=0.35, sEel=0.25, slogf=0.60, has_ns=True,
             ie2_src="Estimated: Wenzel2020/WD01 Eqs.1-2", ch_src="Estimated: Cor+ analog", rf_src="Estimated"),
        dict(tier="T3", cls="Compact", name="Compact-C150H32+", nc=150, nh=32, nal=0, nn=0, ie2=wd01_ie2(150),
             chs=[{"name":"H","E0":4.41,"A":3.05e15}], rfs=[(0.60, 0.025), (0.95, 0.050)],
             dE_ex=0.0, sE0=0.50, slnA=1.8, sIE2=0.35, sEel=0.25, slogf=0.60, has_ns=True,
             ie2_src="Estimated: Wenzel2020/WD01 Eqs.1-2", ch_src="Estimated: Cor+ analog", rf_src="Estimated"),

        # --- Class 2: Non-compact catacondensed (oligoacenes & oligorylenes) ---
        dict(tier="T3", cls="Catacond", name="Pentacene+", nc=22, nh=14, nal=0, nn=0, ie2=10.11,
             chs=[{"name":"H","E0":4.30,"A":3.05e15}, {"name":"C2H2","E0":4.20,"A":1.0e15}], rfs=[(1.10, 0.070)],
             dE_ex=0.0, sE0=0.55, slnA=1.8, sIE2=0.25, sEel=0.25, slogf=0.60, has_ns=False,
             ie2_src="Lit+shift: Malloci2007 T.A1 (9.91+0.20)", ch_src="Estimated: acene sp2/C2H2 analog", rf_src="Estimated: acene trend"),
        dict(tier="T3", cls="Catacond", name="Hexacene+", nc=26, nh=16, nal=0, nn=0, ie2=9.54,
             chs=[{"name":"H","E0":4.30,"A":3.05e15}, {"name":"C2H2","E0":4.20,"A":1.0e15}], rfs=[(0.95, 0.080)],
             dE_ex=0.0, sE0=0.55, slnA=1.8, sIE2=0.25, sEel=0.25, slogf=0.60, has_ns=False,
             ie2_src="Lit+shift: Malloci2007 T.A1 (9.34+0.20)", ch_src="Estimated: acene sp2/C2H2 analog", rf_src="Estimated: acene trend"),
        dict(tier="T3", cls="Catacond", name="Terrylene+", nc=30, nh=16, nal=0, nn=0, ie2=9.53,
             chs=[{"name":"H","E0":4.40,"A":3.05e15}], rfs=[(1.15, 0.070)],
             dE_ex=0.0, sE0=0.55, slnA=1.8, sIE2=0.25, sEel=0.25, slogf=0.60, has_ns=True,
             ie2_src="Lit+shift: Malloci2007 T.A1 (9.33+0.20)", ch_src="Estimated: West2018 sp2 avg + Joblin2019 A", rf_src="Estimated: rylene trend"),
        dict(tier="T3", cls="Catacond", name="Quaterrylene+", nc=40, nh=20, nal=0, nn=0, ie2=8.70,
             chs=[{"name":"H","E0":4.40,"A":3.05e15}], rfs=[(0.95, 0.090)],
             dE_ex=0.0, sE0=0.55, slnA=1.8, sIE2=0.25, sEel=0.25, slogf=0.60, has_ns=True,
             ie2_src="Lit+shift: Malloci2007 T.A1 (8.50+0.20)", ch_src="Estimated: West2018 sp2 avg + Joblin2019 A", rf_src="Estimated: rylene trend"),
        dict(tier="T3", cls="Catacond", name="Pentarylene+", nc=50, nh=24, nal=0, nn=0, ie2=8.12,
             chs=[{"name":"H","E0":4.40,"A":3.05e15}], rfs=[(0.80, 0.100)],
             dE_ex=0.0, sE0=0.55, slnA=1.8, sIE2=0.25, sEel=0.25, slogf=0.60, has_ns=True,
             ie2_src="Lit+shift: Malloci2007 T.A1 (7.92+0.20)", ch_src="Estimated: West2018 sp2 avg + Joblin2019 A", rf_src="Estimated: rylene trend"),

        # --- Class 3: Fjord-strained non-compact PAHs ---
        dict(tier="T2", cls="Fjord", name="DB[a,l]P+", nc=24, nh=14, nal=0, nn=0, ie2=10.65,
             chs=[{"name":"H_fjord","E0":2.85,"A":3.95e13}], rfs=[(1.00, 0.015), (1.50, 0.030)],
             dE_ex=0.0, sE0=0.56, slnA=1.5, sIE2=0.05, sEel=0.20, slogf=0.50, has_ns=False,
             ie2_src="Lit: Zhen2016 T.1 (10.65+/-0.05)", ch_src="Lit: West2018 R24 (2.85+/-0.56, dS=-3)", rf_src="Estimated"),
        dict(tier="T3", cls="Fjord", name="Fjord-C36H18+", nc=36, nh=18, nal=0, nn=0, ie2=9.85,
             chs=[{"name":"H_fjord","E0":2.85,"A":3.95e13}], rfs=[(0.85, 0.015), (1.30, 0.030)],
             dE_ex=0.0, sE0=0.60, slnA=1.8, sIE2=0.30, sEel=0.25, slogf=0.60, has_ns=False,
             ie2_src="Estimated: C36H18+ analog", ch_src="Estimated: DB[a,l]P+ fjord analog", rf_src="Estimated"),
        dict(tier="T3", cls="Fjord", name="Fjord-C54H22+", nc=54, nh=22, nal=0, nn=0, ie2=9.00,
             chs=[{"name":"H_fjord","E0":2.85,"A":3.95e13}], rfs=[(0.78, 0.020), (1.15, 0.040)],
             dE_ex=0.0, sE0=0.60, slnA=1.8, sIE2=0.30, sEel=0.25, slogf=0.60, has_ns=False,
             ie2_src="Estimated: Circumcor+ analog", ch_src="Estimated: DB[a,l]P+ fjord analog", rf_src="Estimated"),

        # --- Class 4: Pentagon-defect & curved PAHs ---
        dict(tier="T2", cls="Pent/Curv", name="Fluorene+(sp3)", nc=13, nh=10, nal=2, nn=0, ie2=12.59,
             chs=[{"name":"H_sp3","E0":2.20,"A":4.53e12}], rfs=[(1.20, 0.020)],
             dE_ex=0.0, sE0=0.50, slnA=1.5, sIE2=0.25, sEel=0.20, slogf=0.50, has_ns=False,
             ie2_src="Lit+shift: Malloci2007 T.A1 (12.39+0.20)", ch_src="Lit: West2018 R1 (2.20+/-0.50, dS=-21)", rf_src="Estimated (negligible +0.02 eV effect)"),
        dict(tier="T2", cls="Pent/Curv", name="Corannulene+", nc=20, nh=10, nal=0, nn=0, ie2=11.86,
             chs=[{"name":"H","E0":4.24,"A":1.48e14}], rfs=[(0.90, 0.010), (1.50, 0.025)],
             dE_ex=0.0, sE0=1.03, slnA=1.8, sIE2=0.25, sEel=0.20, slogf=0.50, has_ns=False,
             ie2_src="Lit+shift: Malloci2007 T.A1 (11.66+0.20)", ch_src="Lit: West2018 R19 (4.24+/-1.03, dS=+8)", rf_src="Estimated"),
        dict(tier="T3", cls="Pent/Curv", name="Sumanene+(sp3)", nc=21, nh=12, nal=6, nn=0, ie2=11.40,
             chs=[{"name":"H_roam","E0":2.96,"A":1.0e13}], rfs=[(1.00, 0.015)],
             dE_ex=0.0, sE0=0.60, slnA=1.8, sIE2=0.35, sEel=0.25, slogf=0.60, has_ns=False,
             ie2_src="Estimated: Corannulene analog", ch_src="Lit-DFT E0: Sundararajan2024 p.11 (0.89+2.07=2.96; direct 3.95); Est A", rf_src="Estimated"),
        dict(tier="T3", cls="Pent/Curv", name="PentCor-C23H11+", nc=23, nh=11, nal=0, nn=0, ie2=10.90,
             chs=[{"name":"H","E0":4.40,"A":2.0e15}], rfs=[(0.95, 0.015), (1.40, 0.030)],
             dE_ex=0.0, sE0=0.55, slnA=1.8, sIE2=0.30, sEel=0.25, slogf=0.60, has_ns=False,
             ie2_src="Estimated: Cor+ analog", ch_src="Estimated: West2018 sp2 avg (PIRENEA-consistent)", rf_src="Estimated (PIRENEA-consistent)"),
        dict(tier="T3", cls="Pent/Curv", name="PentDic-C47H19+", nc=47, nh=19, nal=0, nn=0, ie2=9.15,
             chs=[{"name":"H","E0":4.40,"A":2.0e15}], rfs=[(0.80, 0.020), (1.20, 0.040)],
             dE_ex=0.0, sE0=0.55, slnA=1.8, sIE2=0.30, sEel=0.25, slogf=0.60, has_ns=True,
             ie2_src="Estimated: Dicor+ analog", ch_src="Estimated: PentCor analog", rf_src="Estimated"),

        # --- Class 5: Alkylated & superhydrogenated PAHs ---
        dict(tier="T3", cls="Alkyl/H+", name="MeCor+ (C25H14+)", nc=25, nh=14, nal=3, nn=0, ie2=10.60,
             chs=[{"name":"H_me","E0":2.80,"A":1.0e14}], rfs=[(0.95, 0.010), (1.35, 0.020)],
             dE_ex=0.0, sE0=0.50, slnA=1.8, sIE2=0.30, sEel=0.25, slogf=0.60, has_ns=False,
             ie2_src="Estimated: Cor+ - 0.35 eV", ch_src="Estimated: West2018a MePyr+ 2.8 eV analog (via Marciniak2021 p.11); Est A", rf_src="Estimated: Cor+ analog"),
        dict(tier="T3", cls="Alkyl/H+", name="EtCor+ (C26H16+)", nc=26, nh=16, nal=5, nn=0, ie2=10.50,
             chs=[{"name":"CH3","E0":2.48,"A":1.0e14}], rfs=[(0.95, 0.010), (1.35, 0.020)],
             dE_ex=0.0, sE0=0.50, slnA=1.8, sIE2=0.30, sEel=0.25, slogf=0.60, has_ns=False,
             ie2_src="Estimated: Cor+ - 0.45 eV", ch_src="Estimated: West2018 dihydro-PAH CH3 avg 2.48 eV analog; Est A", rf_src="Estimated: Cor+ analog"),
        dict(tier="T3", cls="Alkyl/H+", name="MeCircCor+ (C55)", nc=55, nh=20, nal=3, nn=0, ie2=8.85,
             chs=[{"name":"H_me","E0":2.80,"A":1.0e14}], rfs=[(0.78, 0.020), (1.15, 0.040)],
             dE_ex=0.0, sE0=0.50, slnA=1.8, sIE2=0.30, sEel=0.25, slogf=0.60, has_ns=False,
             ie2_src="Estimated: Circumcor+ - 0.16 eV", ch_src="Estimated: MePyr+ 2.8 eV analog; Est A", rf_src="Estimated"),
        dict(tier="T3", cls="Alkyl/H+", name="AlkylGrand(C108)", nc=108, nh=118, nal=100, nn=0, ie2=8.50,
             chs=[{"name":"C-C/CH3","E0":2.48,"A":1.0e14}], rfs=[(0.70, 0.020), (1.05, 0.040)],
             dE_ex=0.0, sE0=0.50, slnA=1.8, sIE2=0.35, sEel=0.25, slogf=0.60, has_ns=False,
             ie2_src="Lit-abstract: Hrodmarsson2026 (8.50+/-0.35)", ch_src="Estimated: West2018 CH3 avg 2.48 eV analog; Est A", rf_src="Estimated"),
        dict(tier="T3", cls="Alkyl/H+", name="H2-Cor+ (C24H14)", nc=24, nh=14, nal=4, nn=0, ie2=10.60,
             chs=[{"name":"H_aliph","E0":2.34,"A":1.0e14}], rfs=[(0.95, 0.010), (1.35, 0.020)],
             dE_ex=0.0, sE0=0.50, slnA=1.8, sIE2=0.30, sEel=0.25, slogf=0.60, has_ns=False,
             ie2_src="Estimated: Cor+ - 0.35 eV", ch_src="Estimated: West2018 sp3-H avg 2.34 eV (Diedhiou 1.2-2.4); Est A", rf_src="Estimated: Cor+ analog"),

        # --- Class 6: N-substituted PANHs & cyano-PAHs ---
        dict(tier="T3", cls="PANH/CN", name="Isoquinoline+", nc=9, nh=7, nal=0, nn=1, ie2=13.70,
             chs=[{"name":"HCN","E0":3.10,"A":2.0e13}], rfs=[(0.85, 0.005), (1.70, 0.050)],
             dE_ex=0.8, sE0=0.50, slnA=1.8, sIE2=0.35, sEel=0.25, slogf=0.60, has_ns=False,
             ie2_src="Estimated: Np+ + 0.31 eV (Srivastav2025 IQ2+ VIP~13.6)", ch_src="Estimated: 1-CNN+ HCN-loss analog", rf_src="Estimated: Np+ analog"),
        dict(tier="T1", cls="PANH/CN", name="1-CNN+ (C11H7N+)", nc=11, nh=7, nal=0, nn=1, ie2=13.30,
             chs=[{"name":"HCN","E0":3.16,"A":2.0e13}], rfs=RF_CNN_STOCKETT,
             dE_ex=0.7, sE0=0.08, slnA=1.0, sIE2=0.30, sEel=0.05, slogf=0.25, has_ns=False,
             ie2_src="Estimated: Np+ analog (barely reached in FUV)", ch_src="Lit: Stockett2023 (3.16+/-0.04, A=2.0e13)", rf_src="Lit: Stockett2023 (1.10, f=0.011)"),
        dict(tier="T3", cls="PANH/CN", name="CN-Pyrene+(C17)", nc=17, nh=9, nal=0, nn=1, ie2=11.75,
             chs=[{"name":"HCN","E0":3.20,"A":2.0e13}, {"name":"H","E0":4.41,"A":3.05e15}], rfs=[(0.88, 0.012), (1.55, 0.040)],
             dE_ex=0.6, sE0=0.50, slnA=1.8, sIE2=0.30, sEel=0.25, slogf=0.60, has_ns=False,
             ie2_src="Estimated: Pyr+ + 0.05 eV", ch_src="Estimated: 1-CNN+ HCN analog + sp2 H", rf_src="Estimated: Pyr+ analog"),
        dict(tier="T3", cls="PANH/CN", name="N-Coronene+(C23N)", nc=23, nh=12, nal=0, nn=1, ie2=10.85,
             chs=[{"name":"HCN","E0":3.30,"A":2.0e13}, {"name":"H","E0":4.41,"A":3.05e15}], rfs=[(0.95, 0.015), (1.35, 0.030)],
             dE_ex=0.6, sE0=0.50, slnA=1.8, sIE2=0.30, sEel=0.25, slogf=0.60, has_ns=False,
             ie2_src="Estimated: Cor+ - 0.10 eV", ch_src="Estimated: HCN analog + sp2 H", rf_src="Estimated: Cor+ analog"),
        dict(tier="T3", cls="PANH/CN", name="CN-Coronene+(C25)", nc=25, nh=11, nal=0, nn=1, ie2=11.00,
             chs=[{"name":"HCN","E0":3.20,"A":2.0e13}, {"name":"H","E0":4.41,"A":3.05e15}], rfs=[(0.95, 0.015), (1.35, 0.030)],
             dE_ex=0.5, sE0=0.50, slnA=1.8, sIE2=0.30, sEel=0.25, slogf=0.60, has_ns=False,
             ie2_src="Estimated: Cor+ + 0.05 eV", ch_src="Estimated: 1-CNN+ HCN analog + sp2 H", rf_src="Estimated: Cor+ analog"),
        dict(tier="T3", cls="PANH/CN", name="N-CircCor+(C53N)", nc=53, nh=18, nal=0, nn=1, ie2=8.95,
             chs=[{"name":"HCN","E0":3.30,"A":2.0e13}, {"name":"H","E0":4.41,"A":3.05e15}], rfs=[(0.78, 0.020), (1.15, 0.040)],
             dE_ex=0.4, sE0=0.50, slnA=1.8, sIE2=0.30, sEel=0.25, slogf=0.60, has_ns=True,
             ie2_src="Estimated: Circumcor+ - 0.06 eV", ch_src="Estimated: HCN analog + sp2 H", rf_src="Estimated"),
    ]
    n_t1 = sum(1 for sp in catalog if sp["tier"] == "T1")
    n_t2 = sum(1 for sp in catalog if sp["tier"] == "T2")
    n_t3 = sum(1 for sp in catalog if sp["tier"] == "T3")
    print(f"Catalog Provenance Tier Breakdown (total = {len(catalog)} species): Tier 1 (Lit kinetics+RF) = {n_t1} | Tier 2 (Partial lit, Est RF) = {n_t2} | Tier 3 (Analog-estimated / exploratory) = {n_t3}")
    assert len(catalog) == 33 and n_t1 == 3 and n_t2 == 6 and n_t3 == 24

    E_fuv = np.linspace(6.0, 13.6, 153)
    w_fuv = draine_fuv_flux(E_fuv) * sigma_abs_c(E_fuv)
    w_fuv_norm = w_fuv / np.trapezoid(w_fuv, E_fuv)

    E_euv = np.linspace(13.6, 40.0, 265)
    w_euv = ostar_euv_flux(E_euv, 35000.0) * sigma_abs_c(E_euv)
    w_euv_norm = w_euv / np.trapezoid(w_euv, E_euv)

    print(f"{'Tr':2s} {'Class':9s} {'Species':17s} {'Nc':>3s} {'IE2':>5s} {'E50RF':>6s} {'E50IR':>6s} | {'Yr20A':>5s} {'Yr20B':>5s} | {'YiF_A':>5s} {'YiF_B':>5s} {'YfF_B':>5s} {'YrF_A':>5s} {'YrF_B':>5s} {'WenzF':>5s} | {'YiE_A':>5s} {'YiE_B':>5s} {'YrE_A':>5s} {'YrE_B':>5s} {'Y2fEB':>5s} {'DomFrag':>8s}")
    cat_results = {}
    for sp in catalog:
        nc, nh, nal, nn, ie2 = sp["nc"], sp["nh"], sp["nal"], sp["nn"], sp["ie2"]
        chs, rfs = sp["chs"], sp["rfs"]
        m = draine_li_modes(nc, nh, nal, nn)
        b, lr = solve_beta_grid(m, e_grid)
        kir, dEir = microcanonical_ir_cooling(m, ir_einstein_a(m), e_grid, lr)
        r_rf = solve_master(e_grid, b, lr, chs, kir, dEir, rfs)
        r_ir = solve_master(e_grid, b, lr, chs, kir, dEir, [])
        e50_rf = find_e50(e_grid, r_rf["P_diss_tot"])
        e50_ir = find_e50(e_grid, r_ir["P_diss_tot"])

        # Dication master equation (assumed Coulomb shift, 2.5x IR [Malloci 2007], assumed singlet RF)
        dE_coul = 0.50 * math.sqrt(24.0 / max(9.0, nc)) + sp["dE_ex"]
        chs_2p = [{"name": c["name"], "E0": max(1.5, c["E0"] - dE_coul), "A": c["A"]} for c in chs]
        r_2p = solve_master(e_grid, b, lr, chs_2p, kir * 2.5, dEir, [(2.2, 0.02)])

        p_ns_A = min(0.15, pns30_A * math.exp(-kns_A * (nc - 30.0))) if (sp["has_ns"] and nc >= 24) else 0.0
        p_ns_B = min(0.15, pns30_B * math.exp(-kns_B * (nc - 30.0))) if (sp["has_ns"] and nc >= 24) else 0.0

        # Exact 20 eV radiative yields under Model A & Model B
        pd20 = float(np.interp(20.0, e_grid, r_rf["P_diss_tot"]))
        yi20_A = float(y_ion_model(np.array([20.0]), ie2, nc, p_yion_A, "A_wenzel")[0])
        yi20_B = float(y_ion_model(np.array([20.0]), ie2, nc, p_yion_B, "B_univ")[0])
        yr20_A = (1.0 - yi20_A) * (1.0 - p_ns_A) * (1.0 - pd20)
        yr20_B = (1.0 - yi20_B) * (1.0 - p_ns_B) * (1.0 - pd20)

        def eval_band(E_arr, w_norm, p_y, mode_k, p_ns):
            Yi = y_ion_model(E_arr, ie2, nc, p_y, mode_k)
            Y_ns = np.where(E_arr >= 8.5, p_ns * (1.0 - Yi), 0.0)
            Pd = np.interp(E_arr, e_grid, r_rf["P_diss_tot"])
            Yf_p = Y_ns + (1.0 - Yi - Y_ns) * Pd
            Yrad = (1.0 - Yi - Y_ns) * (1.0 - Pd)
            Y2f = Yi * dication_frag_prob(E_arr, ie2, e_grid, r_2p["P_diss_tot"])
            Ywenz = wenzel_empirical_yield(E_arr, nc, ie2)
            ch_avg = {c["name"]: float(np.trapezoid(w_norm * (1.0 - Yi - Y_ns) * np.interp(E_arr, e_grid, r_rf["P_diss_ch"][c["name"]]), E_arr)) for c in chs}
            dom_ch = max(ch_avg, key=ch_avg.get)
            return (
                float(np.trapezoid(w_norm * Yi, E_arr)),
                float(np.trapezoid(w_norm * Yf_p, E_arr)),
                float(np.trapezoid(w_norm * Yrad, E_arr)),
                float(np.trapezoid(w_norm * Y2f, E_arr)),
                float(np.trapezoid(w_norm * Ywenz, E_arr)),
                dom_ch,
            )

        yi_fA, yf_fA, yr_fA, _, _, _ = eval_band(E_fuv, w_fuv_norm, p_yion_A, "A_wenzel", p_ns_A)
        yi_fB, yf_fB, yr_fB, _, yw_f, dom_f = eval_band(E_fuv, w_fuv_norm, p_yion_B, "B_univ", p_ns_B)
        yi_eA, yf_eA, yr_eA, y2_eA, _, _ = eval_band(E_euv, w_euv_norm, p_yion_A, "A_wenzel", p_ns_A)
        yi_eB, yf_eB, yr_eB, y2_eB, _, _ = eval_band(E_euv, w_euv_norm, p_yion_B, "B_univ", p_ns_B)
        assert abs((yi_fA + yf_fA + yr_fA) - 1.0) < 1e-6 and abs((yi_fB + yf_fB + yr_fB) - 1.0) < 1e-6
        assert abs((yi_eA + yf_eA + yr_eA) - 1.0) < 1e-6 and abs((yi_eB + yf_eB + yr_eB) - 1.0) < 1e-6

        cat_results[sp["name"]] = dict(
            sp=sp, e50_rf=e50_rf, e50_ir=e50_ir, yr20_A=yr20_A, yr20_B=yr20_B,
            yi_fA=yi_fA, yi_fB=yi_fB, yf_fB=yf_fB, yr_fA=yr_fA, yr_fB=yr_fB, yw_f=yw_f,
            yi_eA=yi_eA, yi_eB=yi_eB, yf_eB=yf_eB, yr_eA=yr_eA, yr_eB=yr_eB, y2_eB=y2_eB, dom=dom_f,
            modes=m, betas=b, lr=lr, kir=kir, dEir=dEir, p_ns_B=p_ns_B,
        )
        fe = lambda v: f"{v:6.2f}" if np.isfinite(v) else " >42.0"
        print(f"{sp['tier']:2s} {sp['cls']:9s} {sp['name']:17s} {nc:3d} {ie2:5.2f} {fe(e50_rf)} {fe(e50_ir)} | {yr20_A:5.3f} {yr20_B:5.3f} | {yi_fA:5.3f} {yi_fB:5.3f} {yf_fB:5.3f} {yr_fA:5.3f} {yr_fB:5.3f} {yw_f:5.3f} | {yi_eA:5.3f} {yi_eB:5.3f} {yr_eA:5.3f} {yr_eB:5.3f} {y2_eB:5.3f} {dom_f:>8s}")

    # Direct-H pathway sensitivity note for Sumanene+ (Sundararajan 2024 p. 11: direct pentagon BDE = 3.95 eV vs H-roaming 2.96 eV)
    cr_su = cat_results["Sumanene+(sp3)"]
    e50_su_dir = find_e50(e_grid, solve_master(e_grid, cr_su["betas"], cr_su["lr"], [{"name": "H_dir", "E0": 3.95, "A": 1.0e13}], cr_su["kir"], cr_su["dEir"], cr_su["sp"]["rfs"])["P_diss_tot"])
    print(f"  Sumanene+ pathway sensitivity (Sundararajan 2024 p.11): H-roaming (2.96 eV) E50={cr_su['e50_rf']:.2f} eV vs direct pentagon H-loss (3.95 eV) E50={e50_su_dir:.2f} eV")

    # Honest tier-stratified Monte Carlo uncertainty propagation (N_MC = 150, seed=42, INCLUDING E_el perturbation!)
    print("\n--- Honest Tier-Stratified Monte Carlo Uncertainty Propagation (N_MC = 150; 16th-84th pct, incl. RF E_el) ---")
    rng = np.random.default_rng(42)
    mc_targets = [
        "Pyrene+", "1-CNN+ (C11H7N+)",
        "Coronene+", "Dicoronylene+", "DB[a,l]P+", "Fluorene+(sp3)", "Corannulene+",
        "Circumcoronene+", "Pentarylene+", "Fjord-C54H22+", "Sumanene+(sp3)",
        "MeCor+ (C25H14+)", "AlkylGrand(C108)", "N-Coronene+(C23N)", "N-CircCor+(C53N)",
    ]
    n_mc = 150
    for name in mc_targets:
        cr = cat_results[name]
        sp = cr["sp"]
        e50_s, yif_s, yff_s, yrf_s = [], [], [], []
        for _ in range(n_mc):
            dE0 = rng.normal(0.0, sp["sE0"])
            dlnA = rng.normal(0.0, sp["slnA"])
            dIE2 = rng.normal(0.0, sp["sIE2"])
            dEel = rng.normal(0.0, sp["sEel"])
            f_rf_mult = 10.0 ** rng.normal(0.0, sp["slogf"])
            f_ir_mult = math.exp(rng.normal(0.0, 0.30))
            chs_mc = [{"name": c["name"], "E0": max(1.0, c["E0"] + dE0), "A": c["A"] * math.exp(dlnA)} for c in sp["chs"]]
            rfs_mc = [(max(0.35, e_el + dEel), f_o * f_rf_mult) for e_el, f_o in sp["rfs"]]
            r_mc = solve_master(e_grid, cr["betas"], cr["lr"], chs_mc, cr["kir"] * f_ir_mult, cr["dEir"], rfs_mc)
            e50_m = find_e50(e_grid, r_mc["P_diss_tot"])
            if np.isfinite(e50_m):
                e50_s.append(e50_m)
            Yi_f = y_ion_model(E_fuv, sp["ie2"] + dIE2, sp["nc"], p_yion_B, "B_univ")
            Y_ns = np.where(E_fuv >= 8.5, cr["p_ns_B"] * (1.0 - Yi_f), 0.0)
            Pd_f = np.interp(E_fuv, e_grid, r_mc["P_diss_tot"])
            yif_s.append(float(np.trapezoid(w_fuv_norm * Yi_f, E_fuv)))
            yff_s.append(float(np.trapezoid(w_fuv_norm * (Y_ns + (1.0 - Yi_f - Y_ns) * Pd_f), E_fuv)))
            yrf_s.append(float(np.trapezoid(w_fuv_norm * ((1.0 - Yi_f - Y_ns) * (1.0 - Pd_f)), E_fuv)))
        q = lambda a: (float(np.percentile(a, 16)), float(np.percentile(a, 50)), float(np.percentile(a, 84)))
        e50_q = q(e50_s) if len(e50_s) > 10 else (float("nan"), float("nan"), float("nan"))
        yi_q, yf_q, yr_q = q(yif_s), q(yff_s), q(yrf_s)
        print(f"  [{sp['tier']}] {name:17s}: E50={e50_q[1]:5.2f} [{e50_q[0]:5.2f},{e50_q[2]:5.2f}] | <Yi>FUV={yi_q[1]:.3f} [{yi_q[0]:.3f},{yi_q[2]:.3f}] | <Yf+>FUV={yf_q[1]:.3f} [{yf_q[0]:.3f},{yf_q[2]:.3f}] | <Yr>FUV={yr_q[1]:.3f} [{yr_q[0]:.3f},{yr_q[2]:.3f}]")

    # =========================================================================
    print("\n" + "=" * 92)
    print("SUITE 5: CLOSED-FORM ASTROCHEMICAL TRANSFER PRESCRIPTION VERIFICATION (UPDATED CATALOG)")
    print("=" * 92)
    fit_rows = []
    for sp in catalog:
        cr = cat_results[sp["name"]]
        if np.isfinite(cr["e50_rf"]) and cr["e50_rf"] < 38.0:
            s_eff = (3 * (sp["nc"] + sp["nn"]) - 6) + 2.0 * sp["nh"]
            c_min = min(sp["chs"], key=lambda c: c["E0"])
            k_cool_an = 3.5 * s_eff + sum(A_RF_PREFACTOR * (e_el ** 2) * fo * math.exp(-e_el / 0.175) for e_el, fo in sp["rfs"])
            fit_rows.append((sp["name"], s_eff, c_min["E0"], c_min["A"], k_cool_an, cr["e50_rf"], cr))

    def e50_formula(s_eff, E0, A, k_cool, p):
        c1, c2, g1 = p
        ln_r = max(12.0, math.log(A / max(10.0, k_cool)))
        return c1 * s_eff * ((E0 / ln_r) ** g1) + c2 * E0

    def res_e50(p):
        return np.array([e50_formula(s, E0, A, kc, p) - e50 for _, s, E0, A, kc, e50, _ in fit_rows])

    opt_e50 = optimize.least_squares(res_e50, x0=[4.8, 0.8, 2.1], bounds=([0.05, 0.0, 0.5], [15.0, 2.5, 3.0]))
    p_cf = opt_e50.x
    errs_e50 = res_e50(p_cf)
    rmse_e50 = math.sqrt(float(np.mean(errs_e50 ** 2)))
    print(f"Closed-form E_50^ISM = {p_cf[0]:.4f} * s_eff * (E0 / ln(A/k_cool))^{p_cf[2]:.4f} + {p_cf[1]:.4f} * E0")
    print(f"  [s_eff = 3(N_C+N_N)-6 + 2*N_H] Across {len(fit_rows)} species (all 6 classes, N_C=9-108): RMSE = {rmse_e50:.3f} eV, max |err| = {np.max(np.abs(errs_e50)):.3f} eV")

    E_chk = np.linspace(6.0, 35.0, 117)
    p_rmses = []
    for name, s, E0, A, kc, e50_true, cr in fit_rows:
        sp = cr["sp"]
        e50_p = e50_formula(s, E0, A, kc, p_cf)
        w_e = 0.052 * e50_p
        P_cf = 1.0 / (1.0 + np.exp(-np.clip((E_chk - e50_p) / w_e, -50.0, 50.0)))
        r_true = solve_master(e_grid, cr["betas"], cr["lr"], sp["chs"], cr["kir"], cr["dEir"], sp["rfs"])
        P_true = np.interp(E_chk, e_grid, r_true["P_diss_tot"])
        p_rmses.append(math.sqrt(float(np.mean((P_cf - P_true) ** 2))))
    mean_p_rmse = float(np.mean(p_rmses))
    print(f"  Closed-form P_diss^ISM(E) vs full master equation (6-35 eV): mean RMSE = {mean_p_rmse:.4f}")
    assert rmse_e50 < 0.85 and mean_p_rmse < 0.06

    elapsed = time.time() - t_start
    print("\n" + "=" * 92)
    print(f"ALL 5 VERIFICATION SUITES PASSED! Total runtime: {elapsed:.1f} s")
    print("=" * 92)


if __name__ == "__main__":
    main()
