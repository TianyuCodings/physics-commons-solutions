#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-001171 (Revision 2):
  "Turbulent coalescence across the warm-rain bottleneck"

Standalone, offline, Python 3 + stdlib + numpy + scipy only.
Reproduces and asserts every numerical, analytical, and sensitivity result
reported in SOLUTION.md and CHANGES.md:
  1. Pole-free Ayala, Rosa & Wang (2008b + Corrigendum) turbulent geometric
     kernel validated against 2D quadrature and Figs. 19-20.
  2. Live ODE validation of Poydenot & Andreotti (JFM 2024) Oseen + noncontinuum
     Knudsen & drop-shear lubrication + van der Waals collision efficiency E_PA
     against the embedded 18 x 21 lookup table (< 2% discrepancy).
  3. Machine-precision mass-conserving Fixed-Pivot Smoluchowski SCE validated
     against Golovin (1963) exact solution and grid convergence (s = 3, 4, 6, 8).
  4. Quantitative 0D box-model anchors: Lim et al. (ACP 2025, Table B2) RM10 &
     T5-T200 benchmarks + Poydenot & Andreotti (arXiv:2410.11072) box slice.
  5. Round-2 Request 2 Audit: Exact mechanistic attribution across (d, eps)
     comparing RRV, pure RDF, Geom, CapEta, Full, and standalone eta_E (K^g*eta_E)
     using additive excess shares of (S-1), multiplicative synergy, log-speedup
     shares, and Shapley shares (showing Geom share spans 39.4%-89.2% of (S-1)),
     plus early-embryo onset (t_n25, t_n40) vs bulk conversion (t_10%).
  6. Analytical initial-rate scaling (Theorem 1, exact) and semi-analytical
     two-stage serial-resistance closure (Proposition 2, 12-case SCE validation).
  7. Round-1 Request 1 Audit: Transparent 0D box & rising-parcel SDM comparison
     against Chandrakar et al. (PNAS 2024) at their actual reported updraft-mean
     dissipation rates (6.1 & 23 cm^2/s^3 simulated; 5 & 30 cm^2/s^3 observed)
     vs assumed high-eps probes (100, 200, 400 cm^2/s^3), demonstrating why 0D
     models do not reproduce the 25-30 min 3D LES advance.
  8. Round-1 Request 2 & Round-2 Request 3 Audit: Source-audited cloud inputs
     with exact (N_d, d_MVD, LWC) consistency (POST TO10/TO13 with Jen-La Plante
     et al. ACP 2016 measured eps; CARRIBA 24/22 Apr matching Siebert et al. ACP
     2013 Table 2 N_d = 80 and 42 cm^-3; CAMP2Ex assumed surrogates), CARRIBA
     Fig. 11 tail-truncation diagnostic (both baseline and truncated broadening),
     observational Gamma dispersion conversions (Geoffroy 2010; Brenguier 2011),
     Delta d = +0.01/+0.05/+0.10 comparators, exact ODE-verified break-even
     broadening Delta d_eq (fixed-(r_bar, LWC) and fixed-(d_MVD, N_d), Full and
     Geom) across all benchmarks and probes, and Hall-vs-PA invariance (< 3%).
  9. Conditional dominance thresholds eps_dom (Full/CapEta/Geom), Kolmogorov
     log-normal intermittency duality, GCCN kinetic lag (Kelvin + Kohler +
     ventilation), and 1-to-1 stochastic Monte Carlo ensembles at both measured
     mean eps and assumed persistent high-eps pockets.
"""
import math
import time
import numpy as np
from scipy import integrate
from scipy.integrate import solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
from scipy.special import erf, gammainc, i1e, roots_hermite

# =============================================================================
# Physical constants (SI)
# =============================================================================
RHO_W = 1000.0
G_ACC = 9.81
RHO_A = 1.2       # standard lower-troposphere warm-cloud air density [kg m^-3]
NU_A = 1.5e-5     # air kinematic viscosity [m^2 s^-1]
P_ENV = 1000.0    # pressure [hPa]
T_ENV = 288.15    # temperature [K] (15 C)

# Poydenot & Andreotti (JFM 2024) dimensionless constants
PA_L_MFP = 68.0e-9
PA_GRAV_CONST = 9.00183e-6
PA_DENSITY_RATIO = 830.0
PA_VISC_RATIO = 48.0
PA_HAMAKER_T = 1.21e-3
PA_S_OVER_A = 1.49e4

# =============================================================================
# 1. Published Tables: Hall (1980), Wyszogrodzki (2013) Table 1, PA (2024)
# =============================================================================
HALL_R0_UM = np.array([
    6.0, 8.0, 10.0, 15.0, 20.0, 25.0,
    30.0, 40.0, 50.0, 60.0, 70.0, 100.0,
    150.0, 200.0, 300.0
], dtype=np.float64)
HALL_RAT = np.linspace(0.0, 1.0, 21)
HALL_ECOLL = np.array([
    [0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001],
    [0.003, 0.003, 0.003, 0.004, 0.005, 0.005, 0.005, 0.010, 0.100, 0.050, 0.200, 0.500, 0.770, 0.870, 0.970],
    [0.007, 0.007, 0.007, 0.008, 0.009, 0.010, 0.010, 0.070, 0.400, 0.430, 0.580, 0.790, 0.930, 0.960, 1.000],
    [0.009, 0.009, 0.009, 0.012, 0.015, 0.010, 0.020, 0.280, 0.600, 0.640, 0.750, 0.910, 0.970, 0.980, 1.000],
    [0.014, 0.014, 0.014, 0.015, 0.016, 0.030, 0.060, 0.500, 0.700, 0.770, 0.840, 0.950, 0.970, 1.000, 1.000],
    [0.017, 0.017, 0.017, 0.020, 0.022, 0.060, 0.100, 0.620, 0.780, 0.840, 0.880, 0.950, 1.000, 1.000, 1.000],
    [0.030, 0.030, 0.024, 0.022, 0.032, 0.062, 0.200, 0.680, 0.830, 0.870, 0.900, 0.950, 1.000, 1.000, 1.000],
    [0.025, 0.025, 0.025, 0.036, 0.043, 0.130, 0.270, 0.740, 0.860, 0.890, 0.920, 1.000, 1.000, 1.000, 1.000],
    [0.027, 0.027, 0.027, 0.040, 0.052, 0.200, 0.400, 0.780, 0.880, 0.900, 0.940, 1.000, 1.000, 1.000, 1.000],
    [0.030, 0.030, 0.030, 0.047, 0.064, 0.250, 0.500, 0.800, 0.900, 0.910, 0.950, 1.000, 1.000, 1.000, 1.000],
    [0.040, 0.040, 0.033, 0.037, 0.068, 0.240, 0.550, 0.800, 0.900, 0.910, 0.950, 1.000, 1.000, 1.000, 1.000],
    [0.035, 0.035, 0.035, 0.055, 0.079, 0.290, 0.580, 0.800, 0.900, 0.910, 0.950, 1.000, 1.000, 1.000, 1.000],
    [0.037, 0.037, 0.037, 0.062, 0.082, 0.290, 0.590, 0.780, 0.900, 0.910, 0.950, 1.000, 1.000, 1.000, 1.000],
    [0.037, 0.037, 0.037, 0.060, 0.080, 0.290, 0.580, 0.770, 0.890, 0.910, 0.950, 1.000, 1.000, 1.000, 1.000],
    [0.037, 0.037, 0.037, 0.041, 0.075, 0.250, 0.540, 0.760, 0.880, 0.920, 0.950, 1.000, 1.000, 1.000, 1.000],
    [0.037, 0.037, 0.037, 0.052, 0.067, 0.250, 0.510, 0.770, 0.880, 0.930, 0.970, 1.000, 1.000, 1.000, 1.000],
    [0.037, 0.037, 0.037, 0.047, 0.057, 0.250, 0.490, 0.770, 0.890, 0.950, 1.000, 1.000, 1.000, 1.000, 1.000],
    [0.036, 0.036, 0.036, 0.042, 0.048, 0.230, 0.470, 0.780, 0.920, 1.000, 1.020, 1.000, 1.000, 1.000, 1.000],
    [0.040, 0.040, 0.035, 0.033, 0.040, 0.112, 0.450, 0.790, 1.010, 1.030, 1.040, 1.000, 1.000, 1.000, 1.000],
    [0.033, 0.033, 0.033, 0.033, 0.033, 0.119, 0.470, 0.950, 1.300, 1.700, 2.300, 1.000, 1.000, 1.000, 1.000],
    [0.027, 0.027, 0.027, 0.027, 0.027, 0.125, 0.520, 1.400, 2.300, 3.000, 4.000, 1.000, 1.000, 1.000, 1.000],
], dtype=np.float64).T

WG_A1_UM = np.array([10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 100.0], dtype=np.float64)
WG_RAT = np.linspace(0.0, 1.0, 11)
ETAE_100 = np.array([
    [1.74,  1.74,  1.773, 1.49,  1.207, 1.207, 1.0],
    [1.46,  1.46,  1.421, 1.245, 1.069, 1.069, 1.0],
    [1.32,  1.32,  1.245, 1.123, 1.000, 1.000, 1.0],
    [1.250, 1.250, 1.148, 1.087, 1.025, 1.025, 1.0],
    [1.186, 1.186, 1.066, 1.060, 1.056, 1.056, 1.0],
    [1.045, 1.045, 1.000, 1.014, 1.028, 1.028, 1.0],
    [1.070, 1.070, 1.030, 1.038, 1.046, 1.046, 1.0],
    [1.000, 1.000, 1.054, 1.042, 1.029, 1.029, 1.0],
    [1.223, 1.223, 1.117, 1.069, 1.021, 1.021, 1.0],
    [1.570, 1.570, 1.244, 1.166, 1.088, 1.088, 1.0],
    [20.3,  20.3,  14.6,  8.61,  2.60,  2.60,  1.0],
], dtype=np.float64).T
ETAE_400 = np.array([
    [4.976, 4.976, 3.593, 2.519, 1.445, 1.445, 1.0],
    [2.984, 2.984, 2.181, 1.691, 1.201, 1.201, 1.0],
    [1.988, 1.988, 1.475, 1.313, 1.150, 1.150, 1.0],
    [1.490, 1.490, 1.187, 1.156, 1.126, 1.126, 1.0],
    [1.249, 1.249, 1.088, 1.090, 1.092, 1.092, 1.0],
    [1.139, 1.139, 1.130, 1.091, 1.051, 1.051, 1.0],
    [1.220, 1.220, 1.190, 1.138, 1.086, 1.086, 1.0],
    [1.325, 1.325, 1.267, 1.165, 1.063, 1.063, 1.0],
    [1.716, 1.716, 1.345, 1.223, 1.100, 1.100, 1.0],
    [3.788, 3.788, 1.501, 1.311, 1.120, 1.120, 1.0],
    [36.52, 36.52, 19.16, 22.80, 26.0,  26.0,  1.0],
], dtype=np.float64).T

# 18 x 21 Poydenot & Andreotti (JFM 2024) Oseen + noncontinuum Knudsen &
# internal-drop-shear lubrication + van der Waals ODE table (verified live below).
PA_R0_UM = np.array([
    2.0, 3.0, 4.0, 6.0, 8.0, 10.0, 15.0, 20.0, 25.0,
    30.0, 40.0, 50.0, 60.0, 70.0, 100.0, 150.0, 200.0, 300.0
], dtype=np.float64)
PA_RAT = np.linspace(0.0, 1.0, 21)
PA_ECOLL = np.array([
    [5.14634e-02, 8.00382e-02, 1.03038e-01, 1.14633e-01, 1.21886e-01, 1.26984e-01, 1.30911e-01, 1.34468e-01, 1.37493e-01, 1.40552e-01, 1.43644e-01, 1.47069e-01, 1.50687e-01, 1.55193e-01, 1.60782e-01, 1.68068e-01, 1.78143e-01, 1.93634e-01, 2.19910e-01, 2.79535e-01, 2.79535e-01],
    [2.81971e-02, 4.17771e-02, 5.10213e-02, 5.52525e-02, 5.79474e-02, 6.00346e-02, 6.20613e-02, 6.41217e-02, 6.61153e-02, 6.81394e-02, 7.02975e-02, 7.24893e-02, 7.49284e-02, 7.76254e-02, 8.09247e-02, 8.49745e-02, 9.05281e-02, 9.88194e-02, 1.12788e-01, 1.44534e-01, 1.44534e-01],
    [1.82540e-02, 2.57283e-02, 2.98945e-02, 3.14681e-02, 3.25513e-02, 3.36529e-02, 3.49186e-02, 3.62821e-02, 3.77475e-02, 3.93387e-02, 4.09035e-02, 4.25794e-02, 4.43711e-02, 4.62838e-02, 4.85806e-02, 5.12863e-02, 5.49774e-02, 6.02261e-02, 6.92656e-02, 8.97073e-02, 8.97073e-02],
    [9.99024e-03, 1.26672e-02, 1.32677e-02, 1.32003e-02, 1.33353e-02, 1.37215e-02, 1.43228e-02, 1.51045e-02, 1.59810e-02, 1.69584e-02, 1.79911e-02, 1.90542e-02, 2.02034e-02, 2.14434e-02, 2.28382e-02, 2.44904e-02, 2.66448e-02, 2.97596e-02, 3.50282e-02, 4.73827e-02, 4.73827e-02],
    [7.06568e-03, 7.87570e-03, 7.35591e-03, 6.91058e-03, 6.78130e-03, 6.91870e-03, 7.23912e-03, 7.68619e-03, 8.23503e-03, 8.86705e-03, 9.54628e-03, 1.03050e-02, 1.11134e-02, 1.20378e-02, 1.31107e-02, 1.44164e-02, 1.61543e-02, 1.87321e-02, 2.32235e-02, 3.43009e-02, 3.43009e-02],
    [6.29187e-03, 6.03125e-03, 4.97479e-03, 4.36774e-03, 4.13220e-03, 4.13848e-03, 4.30344e-03, 4.57671e-03, 4.93355e-03, 5.36799e-03, 5.86556e-03, 6.42424e-03, 7.06568e-03, 7.80652e-03, 8.72053e-03, 9.89287e-03, 1.15710e-02, 1.41596e-02, 1.89734e-02, 3.16069e-02, 3.16069e-02],
    [9.81531e-03, 6.84578e-03, 4.25234e-03, 3.15034e-03, 2.71183e-03, 2.60608e-03, 2.72710e-03, 3.02017e-03, 3.46477e-03, 4.03237e-03, 4.69640e-03, 5.43978e-03, 6.24548e-03, 7.10679e-03, 8.09385e-03, 9.34224e-03, 1.11546e-02, 1.43228e-02, 2.09599e-02, 4.05881e-02, 4.05881e-02],
    [2.03146e-02, 1.31107e-02, 7.48208e-03, 5.34655e-03, 4.69640e-03, 4.90615e-03, 5.83568e-03, 7.51591e-03, 1.00293e-02, 1.34030e-02, 1.73678e-02, 2.13862e-02, 2.48586e-02, 2.73185e-02, 2.86912e-02, 2.95242e-02, 3.07447e-02, 3.39401e-02, 4.25794e-02, 7.07124e-02, 7.07124e-02],
    [3.81851e-02, 2.54783e-02, 1.57106e-02, 1.26672e-02, 1.33353e-02, 1.77041e-02, 2.77398e-02, 4.70432e-02, 8.00382e-02, 1.21749e-01, 1.57975e-01, 1.83793e-01, 1.98825e-01, 2.03028e-01, 1.97434e-01, 1.82790e-01, 1.61096e-01, 1.38509e-01, 1.30346e-01, 1.68068e-01, 1.68068e-01],
    [6.38253e-02, 4.50318e-02, 3.20249e-02, 3.21649e-02, 4.52808e-02, 8.37266e-02, 1.65515e-01, 2.47467e-01, 3.12682e-01, 3.62583e-01, 3.98230e-01, 4.22754e-01, 4.37097e-01, 4.41758e-01, 4.38647e-01, 4.28360e-01, 4.11653e-01, 3.94296e-01, 3.90869e-01, 4.70242e-01, 4.70242e-01],
    [1.36914e-01, 1.07730e-01, 1.07474e-01, 1.84799e-01, 3.32199e-01, 4.50105e-01, 5.36728e-01, 5.99112e-01, 6.44382e-01, 6.76121e-01, 6.98139e-01, 7.13893e-01, 7.24494e-01, 7.29823e-01, 7.32495e-01, 7.36513e-01, 7.45929e-01, 7.74538e-01, 8.66499e-01, 1.22465e+00, 1.22465e+00],
    [2.31790e-01, 2.01622e-01, 2.89536e-01, 4.68102e-01, 5.95490e-01, 6.79981e-01, 7.36513e-01, 7.74538e-01, 8.02284e-01, 8.20581e-01, 8.34796e-01, 8.43384e-01, 8.50574e-01, 8.57794e-01, 8.65045e-01, 8.78174e-01, 9.04728e-01, 9.66688e-01, 1.13140e+00, 1.72779e+00, 1.72779e+00],
    [3.36717e-01, 3.23254e-01, 5.04599e-01, 6.54456e-01, 7.44580e-01, 8.00885e-01, 8.36225e-01, 8.60691e-01, 8.76710e-01, 8.88454e-01, 8.97312e-01, 9.04728e-01, 9.12174e-01, 9.19651e-01, 9.30170e-01, 9.48341e-01, 9.86763e-01, 1.07074e+00, 1.28415e+00, 2.04066e+00, 2.04066e+00],
    [4.43317e-01, 4.68637e-01, 6.54456e-01, 7.66309e-01, 8.29096e-01, 8.66499e-01, 8.88454e-01, 9.04728e-01, 9.15161e-01, 9.24152e-01, 9.31677e-01, 9.37720e-01, 9.45300e-01, 9.54437e-01, 9.69763e-01, 9.92981e-01, 1.03706e+00, 1.13639e+00, 1.38338e+00, 2.24649e+00, 2.24649e+00],
    [7.21836e-01, 7.73163e-01, 8.60691e-01, 9.04728e-01, 9.27158e-01, 9.40748e-01, 9.49863e-01, 9.57493e-01, 9.63618e-01, 9.68225e-01, 9.74385e-01, 9.82112e-01, 9.92981e-01, 1.00861e+00, 1.03229e+00, 1.07074e+00, 1.13639e+00, 1.25773e+00, 1.53624e+00, 2.53257e+00, 2.53257e+00],
    [9.75928e-01, 9.33186e-01, 9.46820e-01, 9.59022e-01, 9.68225e-01, 9.72843e-01, 9.79017e-01, 9.83661e-01, 9.88316e-01, 9.94539e-01, 1.00235e+00, 1.01333e+00, 1.02912e+00, 1.05143e+00, 1.08534e+00, 1.13806e+00, 1.22465e+00, 1.37421e+00, 1.66470e+00, 2.51272e+00, 2.51272e+00],
    [1.05624e+00, 9.72843e-01, 9.71303e-01, 9.75928e-01, 9.80564e-01, 9.85211e-01, 9.89870e-01, 9.94539e-01, 9.99219e-01, 1.00704e+00, 1.01647e+00, 1.02912e+00, 1.04822e+00, 1.07398e+00, 1.11154e+00, 1.17164e+00, 1.26475e+00, 1.42597e+00, 1.72368e+00, 2.31254e+00, 2.31254e+00],
    [1.08209e+00, 9.92981e-01, 9.85211e-01, 9.88316e-01, 9.92981e-01, 9.96098e-01, 9.99219e-01, 1.00548e+00, 1.01175e+00, 1.01963e+00, 1.03070e+00, 1.04503e+00, 1.06428e+00, 1.09186e+00, 1.13140e+00, 1.19202e+00, 1.28415e+00, 1.43906e+00, 1.71344e+00, 2.18832e+00, 2.18832e+00],
], dtype=np.float64)


# =============================================================================
# 2. Physical Kernels (Beard 1976, Hall 1980, PA 2024, Ayala 2008b, WG 2009, PW)
# =============================================================================

def beard_terminal_velocity(r_m, rho_a=RHO_A, rho_w=RHO_W, p_hpa=P_ENV, T_K=T_ENV, g=G_ACC):
    r = np.asarray(r_m, dtype=np.float64)
    scalar = (r.ndim == 0)
    r = np.atleast_1d(r)
    d = np.maximum(2.0 * r, 1.0e-7)
    eta0, l0, p0, T0 = 1.818e-5, 6.62e-8, 1013.25, 293.15
    eta = eta0 * (T_K / T0)**1.5 * (T0 + 110.4) / (T_K + 110.4)
    l_mfp = l0 * (eta / eta0) * (p0 / p_hpa) * np.sqrt(T_K / T0)
    C_sc = 1.0 + 2.51 * l_mfp / d
    sigma_w = 0.0761 - 1.55e-4 * (T_K - 273.15)
    v = np.zeros_like(d)

    m1 = (d <= 19.0e-6)
    if np.any(m1):
        v[m1] = ((rho_w - rho_a) * g / (18.0 * eta)) * C_sc[m1] * d[m1]**2
    m2 = (d > 19.0e-6) & (d <= 1070.0e-6)
    if np.any(m2):
        b = np.array([-0.318657e1, 0.992696, -0.153193e-2, -0.987059e-3,
                      -0.578878e-3, 0.855176e-4, -0.327815e-5])
        X = np.log((4.0 * rho_a * (rho_w - rho_a) * g / (3.0 * eta**2)) * d[m2]**3)
        Re = C_sc[m2] * np.exp(np.polyval(b[::-1], X))
        v[m2] = eta * Re / (rho_a * d[m2])
    m3 = (d > 1070.0e-6)
    if np.any(m3):
        c = np.array([-0.500015e1, 0.523778e1, -0.204914e1, 0.475294,
                      -0.542819e-1, 0.238449e-2])
        Bo = (4.0 * (rho_w - rho_a) * g / (3.0 * sigma_w)) * d[m3]**2
        NP = sigma_w**3 * rho_a**2 / (eta**4 * (rho_w - rho_a) * g)
        X = np.log(Bo * NP**(1.0 / 6.0))
        Re = NP**(1.0 / 6.0) * np.exp(np.polyval(c[::-1], X))
        v[m3] = eta * Re / (rho_a * d[m3])
    return float(v[0]) if scalar else v


def ayala_nld_tau_vp(r_m, rho_a=RHO_A, rho_w=RHO_W, nu=NU_A, g=G_ACC):
    a = np.asarray(r_m, dtype=np.float64)
    scalar = (a.ndim == 0)
    a = np.atleast_1d(a)
    tau_st = (2.0 / 9.0) * (rho_w / rho_a) * a**2 / nu
    Re_st = 2.0 * a * (tau_st * g) / nu
    Re = np.where(Re_st > 1.0, (Re_st / 0.15)**(1.0 / 1.687), Re_st)
    for _ in range(15):
        f = 1.0 + 0.15 * np.power(np.maximum(Re, 1e-30), 0.687)
        df = 1.0 + 0.15 * 1.687 * np.power(np.maximum(Re, 1e-30), 0.687)
        dRe = (Re * f - Re_st) / df
        Re = np.maximum(Re - dRe, 1e-30)
        if np.max(np.abs(dRe) / (Re + 1e-30)) < 1e-13:
            break
    tau_p = tau_st / (1.0 + 0.15 * np.power(Re, 0.687))
    v_p = tau_p * g
    return (float(tau_p[0]), float(v_p[0])) if scalar else (tau_p, v_p)


def _interp_2d_eff(r1_m, r2_m, r0_um, rat_grid, table, cap_top=False):
    r1 = np.asarray(r1_m, dtype=np.float64) * 1e6
    r2 = np.asarray(r2_m, dtype=np.float64) * 1e6
    r1, r2 = np.broadcast_arrays(r1, r2)
    rmax = np.maximum(r1, r2)
    rmin = np.minimum(r1, r2)
    rq = np.clip(rmin / np.maximum(rmax, 1e-30), 0.0, 1.0)
    rmax_c = np.clip(rmax, r0_um[0], r0_um[-1])
    ir = np.clip(np.searchsorted(r0_um, rmax_c, side='right') - 1, 0, len(r0_um) - 2)
    pp = (rmax_c - r0_um[ir]) / (r0_um[ir + 1] - r0_um[ir])
    dq = rat_grid[1] - rat_grid[0]
    iq = np.clip(np.floor(rq / dq).astype(int), 0, len(rat_grid) - 2)
    qq = (rq - rat_grid[iq]) / dq
    E = ((1.0 - pp) * (1.0 - qq) * table[ir, iq] +
         pp * (1.0 - qq) * table[ir + 1, iq] +
         (1.0 - pp) * qq * table[ir, iq + 1] +
         pp * qq * table[ir + 1, iq + 1])
    if cap_top:
        E = np.where(rmax >= r0_um[-1], np.minimum(E, 1.0), E)
    return np.maximum(E, 0.0)


def hall_collision_efficiency(r1_m, r2_m):
    return _interp_2d_eff(r1_m, r2_m, HALL_R0_UM, HALL_RAT, HALL_ECOLL, cap_top=True)


def pa_collision_efficiency(r1_m, r2_m):
    return _interp_2d_eff(r1_m, r2_m, PA_R0_UM, PA_RAT, PA_ECOLL, cap_top=False)


def live_pa_ode_eff(r1_um, r2_um):
    """Live Poydenot & Andreotti (JFM 2024) Oseen + lubrication + vdW ODE solver."""
    R1 = max(r1_um, r2_um) * 1e-6
    R2 = min(r1_um, r2_um) * 1e-6
    Gamma = R1 / R2
    a = R1 * R2 / (R1 + R2)
    Kn = PA_L_MFP / a
    rr1, rr2 = 1.0 + Gamma, 1.0 + 1.0 / Gamma
    m1, m2 = rr1**3, rr2**3
    red_m = m1 * m2 / (m1 + m2)
    m2s, m1s = m2 / (m1 + m2), m1 / (m1 + m2)
    ggg = PA_GRAV_CONST / (Kn**3)
    D = PA_DENSITY_RATIO
    inv_D = 1.0 / D
    inv_D2 = inv_D * inv_D
    half_inv_D = 0.5 * inv_D
    cd1, cd2 = 3.0 * rr1 / (8.0 * D), 3.0 * rr2 / (8.0 * D)
    u1t = (-1.0 + math.sqrt(1.0 + 8.0 * cd1 * ggg * rr1 * rr1 / 9.0)) / (2.0 * cd1)
    u2t = (-1.0 + math.sqrt(1.0 + 8.0 * cd2 * ggg * rr2 * rr2 / 9.0)) / (2.0 * cd2)
    rr_sum = rr1 + rr2
    rzero = max(10.0 * rr_sum + (u1t - u2t) * 0.4, 25.0 * rr_sum)

    # Hoist loop-invariant constants out of rhs (preserves identical Radau ODE math)
    two_rr1, two_rr2, two_rr_sum = 2.0 * rr1, 2.0 * rr2, 2.0 * rr_sum
    rr1_sq, rr2_sq = rr1 * rr1, rr2 * rr2
    fvdw_num = 192.0 * m1 * m2 * PA_S_OVER_A / Kn * PA_HAMAKER_T * PA_HAMAKER_T
    inv_Kn = 1.0 / Kn
    H_T = PA_HAMAKER_T
    m1_ggg, m2_ggg = m1 * ggg, m2 * ggg
    c45_rr1, c45_rr2 = 4.5 * rr1, 4.5 * rr2
    two_cd1, two_cd2 = 2.0 * cd1, 2.0 * cd2
    inv_m1, inv_m2, inv_mtot = 1.0 / m1, 1.0 / m2, 1.0 / (m1 + m2)
    c45_inv_redm = 4.5 / red_m
    two_over_pi = 2.0 / math.pi
    kn_over_3 = Kn / 3.0
    six_kn = 6.0 * Kn
    inv_six_kn = 1.0 / six_kn
    inv_three_kn = 1.0 / (3.0 * Kn)
    c_heff = (8.0 / 7.0) / PA_VISC_RATIO
    c_3D, c_2D = 3.0 * D, 2.0 * D
    hypot, exp, cos, sin, log1p, sqrt = math.hypot, math.exp, math.cos, math.sin, math.log1p, math.sqrt

    def rhs(t, x):
        h = x[0] if x[0] > 1e-18 else 1e-18
        theta, ur, ut, wr, wt = x[1], x[2], x[3], x[4], x[5]
        r = rr_sum + h
        v1_r, v1_t = wr - m2s * ur, wt - m2s * ut
        v2_r, v2_t = wr + m1s * ur, wt + m1s * ut
        a1_h = two_rr1 + h
        a2_h = two_rr2 + h
        a3_h = two_rr_sum + h
        a4_h = H_T + h * inv_Kn
        fvdw = (fvdw_num * r) / ((a1_h * a2_h * a3_h * a4_h) ** 2)
        v1_n, v2_n = hypot(v1_r, v1_t), hypot(v2_r, v2_t)
        phi1 = exp(-half_inv_D * r * (v1_n + v1_r))
        phi2 = exp(-half_inv_D * r * (v2_n - v2_r))
        theta_dot = ut / r
        ct, st = cos(theta), sin(theta)
        r2 = r * r
        inv_r3 = 0.0625 / (r2 * r)
        rv2n_D = r * v2_n * inv_D
        w1_r = inv_r3 * rr2 * (
            4.0 * phi2 * (3.0 * r2 - 2.0 * rr1_sq - rr1_sq * rv2n_D) * v2_r
            - 8.0 * (c_3D * r + rr2_sq * v2_r)
            + phi2 * r * (c_2D + r * v2_n) * (12.0 + rr1_sq * v2_t * v2_t * inv_D2)
        )
        c1a = 1.0 + two_cd1 * v1_n
        c1b = 1.0 + cd1 * v1_n
        f1_r = m1_ggg * ct + c45_rr1 * (c1a * w1_r - c1b * v1_r) + fvdw
        w1_t = inv_r3 * rr2 * (
            4.0 * (3.0 * phi2 * r2 + rr2_sq + phi2 * rr1_sq)
            + 2.0 * phi2 * rr1_sq * rv2n_D
            + phi2 * rr1_sq * rv2n_D * rv2n_D
            - phi2 * r * rr1_sq * (2.0 + rv2n_D) * v2_r * inv_D
        ) * v2_t
        f1_t = -m1_ggg * st + c45_rr1 * (c1a * w1_t - c1b * v1_t)
        rv1n_D = r * v1_n * inv_D
        w2_r = inv_r3 * rr1 * (
            4.0 * phi1 * (3.0 * r2 - 2.0 * rr2_sq - rr2_sq * rv1n_D) * v1_r
            + 8.0 * (c_3D * r - rr1_sq * v1_r)
            - phi1 * r * (c_2D + r * v1_n) * (12.0 + rr2_sq * v1_t * v1_t * inv_D2)
        )
        c2a = 1.0 + two_cd2 * v2_n
        c2b = 1.0 + cd2 * v2_n
        f2_r = m2_ggg * ct + c45_rr2 * (c2a * w2_r - c2b * v2_r) - fvdw
        w2_t = inv_r3 * rr1 * (
            4.0 * (3.0 * phi1 * r2 + rr1_sq + phi1 * rr2_sq)
            + 2.0 * phi1 * rr2_sq * rv1n_D
            + phi1 * rr2_sq * rv1n_D * rv1n_D
            + phi1 * r * rr2_sq * (2.0 + rv1n_D) * v1_r * inv_D
        ) * v1_t
        f2_t = -m2_ggg * st + c45_rr2 * (c2a * w2_t - c2b * v2_t)
        upsilon = 1.0 + two_over_pi * log1p(kn_over_3 / h)
        h_eff = h + c_heff * sqrt(h)
        fp = (inv_three_kn / upsilon) * ((1.0 + h_eff * inv_six_kn) * log1p(six_kn / h_eff) - 1.0)
        return [ur, theta_dot,
                f2_r * inv_m2 - f1_r * inv_m1 - c45_inv_redm * fp * ur + ut * theta_dot,
                f2_t * inv_m2 - f1_t * inv_m1 - ur * theta_dot,
                (f2_r + f1_r) * inv_mtot + wt * theta_dot,
                (f2_t + f1_t) * inv_mtot - wr * theta_dot]

    def ev_hit(t, x): return x[0] - 1e-10
    ev_hit.terminal = True; ev_hit.direction = -1
    def ev_miss(t, x): return x[2] + 1e-14
    ev_miss.terminal = True; ev_miss.direction = 1
    def ev_pass(t, x): return x[1] - 2.0
    ev_pass.terminal = True; ev_pass.direction = 1
    events = [ev_hit, ev_miss, ev_pass]
    t_span = [0.0, 60.0 * rzero / max(u1t - u2t, 1e-12)]

    def hits(delta):
        th0 = math.asin(delta / rzero)
        ct0, st0 = cos(th0), sin(th0)
        x0 = [rzero - rr_sum, th0, (u2t - u1t) * ct0, -(u2t - u1t) * st0,
              (m1s * u1t + m2s * u2t) * ct0, -(m1s * u1t + m2s * u2t) * st0]
        sol = solve_ivp(rhs, t_span, x0, method='Radau',
                        events=events, rtol=1e-6, atol=1e-11)
        return len(sol.t_events[0]) > 0

    lo, hi = 0.0, 1.6 * rr_sum
    for _ in range(26):
        mid = 0.5 * (lo + hi)
        if hits(mid): lo = mid
        else: hi = mid
        if hi - lo < 1e-3 * max(hi, 1e-12): break
    return (0.5 * (lo + hi) / rr_sum)**2


def wang_grabowski_etaE(r1_m, r2_m, eps_cgs, mode='full'):
    r1 = np.asarray(r1_m, dtype=np.float64) * 1e6
    r2 = np.asarray(r2_m, dtype=np.float64) * 1e6
    r1, r2 = np.broadcast_arrays(r1, r2)
    if eps_cgs <= 0.0 or mode == 'none':
        return np.ones_like(r1, dtype=np.float64)
    rmax = np.maximum(r1, r2)
    t100, t400 = ETAE_100.copy(), ETAE_400.copy()
    if mode in ('cap_self', 'conservative'):
        t100[:, -1] = t100[:, -2]
        t400[:, -1] = t400[:, -2]
    if mode in ('no_small_extrap', 'conservative'):
        t100[0, :] = 1.0
        t400[0, :] = 1.0
    e100 = np.where(rmax >= 100.0, 1.0, _interp_2d_eff(r1_m, r2_m, WG_A1_UM, WG_RAT, t100))
    e400 = np.where(rmax >= 100.0, 1.0, _interp_2d_eff(r1_m, r2_m, WG_A1_UM, WG_RAT, t400))
    if eps_cgs <= 100.0:
        eta = 1.0 + (eps_cgs / 100.0) * (e100 - 1.0)
    elif eps_cgs <= 400.0:
        eta = e100 + ((eps_cgs - 100.0) / 300.0) * (e400 - e100)
    else:
        ec = min(eps_cgs, 600.0)
        eta = e400 + ((ec - 400.0) / 300.0) * (e400 - e100)
    return np.maximum(eta, 1.0)


def ayala_re_lambda_from_eps(eps_cgs, nu=NU_A):
    """Wyszogrodzki et al. (ACP 2013) Eqs. (11)-(12): u' = 2.02*(eps/400)^(1/3)."""
    if eps_cgs <= 0.0:
        return 0.0
    v_k = (nu * eps_cgs * 1e-4)**0.25
    u_rms = 2.02 * (eps_cgs / 400.0)**(1.0 / 3.0)
    return float(np.sqrt(15.0) * (u_rms / v_k)**2)


def _ayala_psi(alpha, phi, tau_p, v_p):
    s = 1.0 / tau_p + 1.0 / alpha + v_p / phi
    return 1.0 / s - v_p / (2.0 * phi * s * s)


def _ayala_phi_polefree(alpha, phi, tau1, tau2, vp1, vp2):
    """Pole-free analytical integral of Ayala (2008b) Eq. (72) for vp1 >= vp2."""
    dv = vp1 - vp2
    pA_s = vp1 / phi + 1.0 / alpha + 1.0 / tau1
    pA_t = dv / phi + 1.0 / tau1 + 1.0 / tau2
    I_A = (1.0 / (pA_s * pA_t)
           - (vp1 / (2.0 * phi)) / (pA_s * pA_s * pA_t)
           - (dv / (2.0 * phi)) / (pA_s * pA_t * pA_t))
    pC_u = vp2 / phi + 1.0 / alpha + 1.0 / tau2
    qC_t = vp2 / tau1 + vp1 / tau2 + dv / alpha
    I_C = (vp2 / (pC_u * qC_t)) * (1.0 - (vp2 / (2.0 * phi)) / pC_u)
    I_B = (dv / (pA_t * qC_t)) * (1.0 - (dv / (2.0 * phi)) / pA_t)
    return I_A + I_B + I_C


def ayala_geometric_kernel(r1_m, r2_m, eps_cgs, Re_lambda=None,
                           rho_a=RHO_A, rho_w=RHO_W, nu=NU_A, g=G_ACC,
                           use_beard_grav=True, p_hpa=P_ENV, T_K=T_ENV, _precomp=None):
    if _precomp is not None:
        R, tau1, vp1, tau2, vp2, dv_grav, wr_g, Gamma_g = _precomp
    else:
        r1, r2 = np.broadcast_arrays(np.asarray(r1_m, dtype=np.float64),
                                     np.asarray(r2_m, dtype=np.float64))
        a1, a2 = np.maximum(r1, r2), np.minimum(r1, r2)
        R = a1 + a2
        tau1, vp1 = ayala_nld_tau_vp(a1, rho_a=rho_a, rho_w=rho_w, nu=nu, g=g)
        tau2, vp2 = ayala_nld_tau_vp(a2, rho_a=rho_a, rho_w=rho_w, nu=nu, g=g)
        if use_beard_grav:
            dv_grav = np.abs(beard_terminal_velocity(a1, rho_a=rho_a, rho_w=rho_w, p_hpa=p_hpa, T_K=T_K, g=g)
                             - beard_terminal_velocity(a2, rho_a=rho_a, rho_w=rho_w, p_hpa=p_hpa, T_K=T_K, g=g))
        else:
            dv_grav = np.abs(vp1 - vp2)
        wr_g = 0.5 * dv_grav
        Gamma_g = np.pi * R**2 * dv_grav
    if eps_cgs <= 0.0:
        return {'Gamma_t': Gamma_g.copy(), 'Gamma_g': Gamma_g, 'wr_t': wr_g.copy(),
                'wr_g': wr_g, 'sigma': np.zeros_like(R), 'g12': np.ones_like(R)}

    eps_si = eps_cgs * 1e-4
    if Re_lambda is None:
        Re_lambda = ayala_re_lambda_from_eps(eps_cgs, nu=nu)
    tau_k = np.sqrt(nu / eps_si)
    eta_k = (nu**3 / eps_si)**0.25
    v_k = (nu * eps_si)**0.25
    u_rms = (Re_lambda**0.5 / 15.0**0.25) * v_k
    T_L = u_rms**2 / eps_si
    L_e = 0.5 * u_rms**3 / eps_si
    a_o = (11.0 + 7.0 * Re_lambda) / (205.0 + Re_lambda)
    tau_T = np.sqrt(2.0 * Re_lambda / (np.sqrt(15.0) * a_o)) * tau_k
    lam_T = u_rms * np.sqrt(15.0 * nu / eps_si)
    z, beta = tau_T / T_L, np.sqrt(2.0) * lam_T / L_e
    sz, sb = np.sqrt(complex(1.0 - 2.0 * z * z)), np.sqrt(complex(1.0 - 2.0 * beta * beta))
    b1, b2 = (1.0 + sz) / (2.0 * sz), (1.0 - sz) / (2.0 * sz)
    c1, c2 = 0.5 * (1.0 + sz) * T_L, 0.5 * (1.0 - sz) * T_L
    d1, d2 = (1.0 + sb) / (2.0 * sb), (1.0 - sb) / (2.0 * sb)
    e1, e2 = 0.5 * (1.0 + sb) * L_e, 0.5 * (1.0 - sb) * L_e

    f2_R = (d1 * np.exp(-R / e1) - d2 * np.exp(-R / e2)).real
    var1 = (u_rms**2 / tau1) * (b1 * d1 * _ayala_psi(c1, e1, tau1, vp1) - b1 * d2 * _ayala_psi(c1, e2, tau1, vp1)
                                - b2 * d1 * _ayala_psi(c2, e1, tau1, vp1) + b2 * d2 * _ayala_psi(c2, e2, tau1, vp1)).real
    var2 = (u_rms**2 / tau2) * (b1 * d1 * _ayala_psi(c1, e1, tau2, vp2) - b1 * d2 * _ayala_psi(c1, e2, tau2, vp2)
                                - b2 * d1 * _ayala_psi(c2, e1, tau2, vp2) + b2 * d2 * _ayala_psi(c2, e2, tau2, vp2)).real
    cov12 = (u_rms**2 * f2_R / (tau1 * tau2)) * (
        b1 * d1 * _ayala_phi_polefree(c1, e1, tau1, tau2, vp1, vp2)
        - b1 * d2 * _ayala_phi_polefree(c1, e2, tau1, tau2, vp1, vp2)
        - b2 * d1 * _ayala_phi_polefree(c2, e1, tau1, tau2, vp1, vp2)
        + b2 * d2 * _ayala_phi_polefree(c2, e2, tau1, tau2, vp1, vp2)
    ).real
    sigma = np.sqrt(np.maximum(var1 + var2 - 2.0 * cov12, 0.0))

    with np.errstate(divide='ignore', invalid='ignore'):
        b_val = dv_grav / (sigma * np.sqrt(2.0))
    wr_t = np.empty_like(R)
    small_b = (b_val < 1e-4)
    large_b = (b_val > 20.0) | (sigma <= 1e-30)
    mid_b = ~(small_b | large_b)
    if np.any(small_b):
        wr_t[small_b] = np.sqrt(2.0 / np.pi) * sigma[small_b] * (1.0 + b_val[small_b]**2 / 3.0)
    if np.any(large_b):
        wr_t[large_b] = 0.5 * dv_grav[large_b]
    if np.any(mid_b):
        bm = b_val[mid_b]
        wr_t[mid_b] = np.sqrt(2.0 / np.pi) * sigma[mid_b] * (0.5 * np.sqrt(np.pi) * (bm + 0.5 / bm) * erf(bm) + 0.5 * np.exp(-bm**2))

    St1, St2 = tau1 / tau_k, tau2 / tau_k
    St_max = np.maximum(St1, St2)
    y_St = np.maximum(-0.1988 * St_max**4 + 1.5275 * St_max**3 - 4.2942 * St_max**2 + 5.3406 * St_max, 0.0)
    f3 = 0.1886 * np.exp(20.306 / Re_lambda)
    g_nondim = g / (v_k / tau_k)
    C1 = y_St / (g_nondim**f3)
    a_og = a_o + (np.pi / 8.0) * g_nondim**2
    rc2 = (eta_k**2) * np.abs(St1 - St2) * 20.115 * np.sqrt(a_og / Re_lambda)
    g12 = np.maximum((eta_k**2 + rc2) / (R**2 + rc2), 1.0)**(0.5 * C1)
    return {'Gamma_t': 2.0 * np.pi * R**2 * wr_t * g12, 'Gamma_g': Gamma_g,
            'wr_t': wr_t, 'wr_g': wr_g, 'sigma': sigma, 'g12': g12}


def pumir_wilkinson_kernel(r1_m, r2_m, eps_cgs, rho_a=RHO_A, rho_w=RHO_W, nu=NU_A):
    r1, r2 = np.broadcast_arrays(np.asarray(r1_m, dtype=np.float64), np.asarray(r2_m, dtype=np.float64))
    if eps_cgs <= 0.0:
        return np.zeros_like(r1)
    eps_si = eps_cgs * 1e-4
    tau_k, u_k, l_k = np.sqrt(nu / eps_si), (nu * eps_si)**0.25, (nu**3 / eps_si)**0.25
    R = r1 + r2
    K_shear = np.sqrt(8.0 * np.pi / 15.0) * R**3 * (u_k / l_k)
    St_k = 2.0 * rho_w * (r1**2 + r2**2) / (9.0 * rho_a * nu * tau_k)
    K_sling = 2.0 * np.pi * R**2 * u_k * np.sqrt(St_k) * np.exp(-1.0 / np.maximum(St_k, 1e-30))
    return K_shear + K_sling


_KERNEL_GRID_CACHE = {}


def collection_kernel_matrix(r_m, eps_cgs=0.0, kernel_type='hall_ayala_full',
                             Re_lambda=None, rho_a=RHO_A, nu=NU_A):
    r_arr = np.asarray(r_m, dtype=np.float64)
    gkey = (r_arr.tobytes(), float(rho_a), float(nu))
    gdat = _KERNEL_GRID_CACHE.get(gkey)
    if gdat is None:
        r1, r2 = r_arr[:, None], r_arr[None, :]
        a1, a2 = np.maximum(r1, r2), np.minimum(r1, r2)
        R = a1 + a2
        tau_1d, vp_1d = ayala_nld_tau_vp(r_arr, rho_a=rho_a, rho_w=RHO_W, nu=nu, g=G_ACC)
        vt_1d = beard_terminal_velocity(r_arr, rho_a=rho_a, rho_w=RHO_W, p_hpa=P_ENV, T_K=T_ENV, g=G_ACC)
        hi = r1 >= r2
        tau1 = np.where(hi, tau_1d[:, None], tau_1d[None, :])
        tau2 = np.where(hi, tau_1d[None, :], tau_1d[:, None])
        vp1 = np.where(hi, vp_1d[:, None], vp_1d[None, :])
        vp2 = np.where(hi, vp_1d[None, :], vp_1d[:, None])
        dv_grav = np.abs(vt_1d[:, None] - vt_1d[None, :])
        wr_g = 0.5 * dv_grav
        Gamma_g = np.pi * R**2 * dv_grav
        Eg_hall = hall_collision_efficiency(r1, r2)
        Eg_pa = pa_collision_efficiency(r1, r2)
        gdat = (r1, r2, (R, tau1, vp1, tau2, vp2, dv_grav, wr_g, Gamma_g), Eg_hall, Eg_pa)
        _KERNEL_GRID_CACHE[gkey] = gdat
    r1, r2, precomp, Eg_hall, Eg_pa = gdat
    Eg = Eg_pa if kernel_type.startswith('pa_') else Eg_hall
    ay = ayala_geometric_kernel(r1, r2, eps_cgs=eps_cgs, Re_lambda=Re_lambda,
                                rho_a=rho_a, nu=nu, _precomp=precomp)
    if kernel_type in ('hall_grav', 'pa_grav') or eps_cgs <= 0.0:
        K = ay['Gamma_g'] * Eg
    elif kernel_type in ('hall_ayala_full', 'pa_ayala_full'):
        K = ay['Gamma_t'] * Eg * wang_grabowski_etaE(r1, r2, eps_cgs, 'full')
    elif kernel_type in ('hall_ayala_geom', 'pa_ayala_geom'):
        K = ay['Gamma_t'] * Eg
    elif kernel_type == 'hall_ayala_rrv':
        K = 2.0 * np.pi * (r1 + r2)**2 * ay['wr_t'] * Eg
    elif kernel_type == 'hall_ayala_cap':
        K = ay['Gamma_t'] * Eg * wang_grabowski_etaE(r1, r2, eps_cgs, 'cap_self')
    elif kernel_type == 'hall_eta_only':
        K = ay['Gamma_g'] * Eg * wang_grabowski_etaE(r1, r2, eps_cgs, 'full')
    elif kernel_type in ('hall_pw_add', 'pa_pw_add'):
        K = ay['Gamma_g'] * Eg + pumir_wilkinson_kernel(r1, r2, eps_cgs, rho_a=rho_a, nu=nu)
    else:
        raise ValueError(kernel_type)
    return 0.5 * (K + K.T)


# =============================================================================
# 3. Fixed-Pivot Smoluchowski SCE + Initial DSDs + Stochastic MC + Parcel SDM
# =============================================================================

def make_mass_grid(r_min_um=1.0, r_max_um=2500.0, bins_per_doubling=6, refine_gap=True):
    m_min = (4.0 / 3.0) * np.pi * RHO_W * (r_min_um * 1e-6)**3
    m_mid = (4.0 / 3.0) * np.pi * RHO_W * (80.0e-6)**3
    m_max = (4.0 / 3.0) * np.pi * RHO_W * (r_max_um * 1e-6)**3
    if not refine_gap:
        n_bins = int(np.ceil(np.log2(m_max / m_min) * bins_per_doubling)) + 1
        x = m_min * (2.0 ** (np.arange(n_bins) / float(bins_per_doubling)))
    else:
        n1 = int(np.ceil(np.log2(m_mid / m_min) * bins_per_doubling))
        x1 = m_min * (2.0 ** (np.arange(n1) / float(bins_per_doubling)))
        s2 = max(bins_per_doubling // 2, 2)
        m2 = x1[-1] * (2.0 ** (1.0 / s2))
        n2 = int(np.ceil(np.log2(m_max / m2) * s2)) + 1
        x = np.concatenate([x1, m2 * (2.0 ** (np.arange(n2) / float(s2)))])
    return (3.0 * x / (4.0 * np.pi * RHO_W))**(1.0 / 3.0), x


_PIVOT_CACHE = {}


class FixedPivotSCE:
    def __init__(self, r_m, x_kg, K_mat):
        self.r, self.x, self.K = r_m, x_kg, K_mat
        self.nb = len(x_kg)
        pkey = (self.nb, float(x_kg[0]), float(x_kg[-1]), float(x_kg[self.nb // 2]))
        geom = _PIVOT_CACHE.get(pkey)
        if geom is None:
            iu, ju = np.triu_indices(self.nb)
            x_sum = x_kg[iu] + x_kg[ju]
            k = np.searchsorted(x_kg, x_sum, side='right') - 1
            ov = (k >= self.nb - 1)
            kc = np.clip(k, 0, self.nb - 2)
            beta = (x_sum - x_kg[kc]) / (x_kg[kc + 1] - x_kg[kc])
            k_lo = np.where(ov, self.nb - 1, kc)
            k_hi = np.where(ov, self.nb - 1, kc + 1)
            w_lo = np.where(ov, x_sum / x_kg[-1], 1.0 - beta)
            w_hi = np.where(ov, 0.0, beta)
            sym_w = np.where(iu == ju, 0.5, 1.0)
            geom = (iu, ju, sym_w, k_lo, k_hi, w_lo, w_hi)
            _PIVOT_CACHE[pkey] = geom
        self.iu, self.ju, sym_w, self.k_lo, self.k_hi, self.w_lo, self.w_hi = geom
        self.K_pair = sym_w * K_mat[self.iu, self.ju]
        self.K_lo = self.K_pair * self.w_lo
        self.K_hi = self.K_pair * self.w_hi

    def rhs(self, t, N):
        Np = np.maximum(N, 0.0)
        prod = Np[self.iu] * Np[self.ju]
        dN = (np.bincount(self.k_lo, weights=self.K_lo * prod, minlength=self.nb) +
              np.bincount(self.k_hi, weights=self.K_hi * prod, minlength=self.nb))
        dN -= Np * (self.K @ Np)
        return dN

    def solve(self, N0, t_max=45000.0, stop_at_rain_frac=0.12, save_times=None):
        M0 = float(np.dot(self.x, N0))
        m25, m40 = (self.r >= 25.0e-6), (self.r >= 40.0e-6)
        rf0 = float(np.dot(self.x[m40], N0[m40])) / M0
        if rf0 >= 0.10 and save_times is None and (stop_at_rain_frac is not None and stop_at_rain_frac <= 0.15):
            return {'t_n25': 0.0, 't_n40': 0.0, 't_10pct': 0.0, 'mass_rel_err': 0.0, 'sol': None}
        atol = np.minimum(1e-13 * M0 / self.x, 1e-11 * np.max(N0))
        n25_0, n40_0 = float(np.sum(N0[m25])), float(np.sum(N0[m40]))

        def ev_n25(t, N): return float(np.sum(np.maximum(N[m25], 0.0))) - 1.0e3
        ev_n25.terminal = False; ev_n25.direction = 1
        def ev_n40(t, N): return float(np.sum(np.maximum(N[m40], 0.0))) - 1.0e2
        ev_n40.terminal = False; ev_n40.direction = 1
        def ev_10p(t, N): return float(np.dot(self.x[m40], np.maximum(N[m40], 0.0))) / M0 - 0.10
        ev_10p.terminal = (stop_at_rain_frac is not None and stop_at_rain_frac <= 0.105)
        ev_10p.direction = 1
        events = [ev_n25, ev_n40, ev_10p]
        if stop_at_rain_frac is not None and stop_at_rain_frac > 0.105:
            def ev_stop(t, N): return float(np.dot(self.x[m40], np.maximum(N[m40], 0.0))) / M0 - stop_at_rain_frac
            ev_stop.terminal = True; ev_stop.direction = 1
            events.append(ev_stop)

        sol = solve_ivp(self.rhs, [0.0, t_max], N0, method='RK45', t_eval=save_times,
                        events=events, rtol=1e-7, atol=atol, max_step=100.0)
        M_err = float(np.max(np.abs(self.x @ sol.y - M0)) / M0)
        return {
            't_n25': 0.0 if n25_0 >= 1e3 else (float(sol.t_events[0][0]) if len(sol.t_events[0]) else np.nan),
            't_n40': 0.0 if n40_0 >= 1e2 else (float(sol.t_events[1][0]) if len(sol.t_events[1]) else np.nan),
            't_10pct': 0.0 if rf0 >= 0.10 else (float(sol.t_events[2][0]) if len(sol.t_events[2]) else np.nan),
            'mass_rel_err': M_err, 'sol': sol,
        }


def init_exp_mass_dsd(r_m, x_kg, r_bar_um, lwc_kg_m3=1.0e-3, r_cutoff_um=None):
    m_bar = (4.0 / 3.0) * np.pi * RHO_W * (r_bar_um * 1e-6)**3
    e = np.empty(len(x_kg) + 1)
    e[1:-1] = np.sqrt(x_kg[:-1] * x_kg[1:])
    e[0], e[-1] = x_kg[0]**2 / e[1], x_kg[-1]**2 / e[-2]
    p = np.exp(-e[:-1] / m_bar) - np.exp(-e[1:] / m_bar)
    if r_cutoff_um is not None:
        p = np.where(r_m <= r_cutoff_um * 1e-6, p, 0.0)
    return p * (lwc_kg_m3 / np.dot(x_kg, p))


def init_gamma_radius_dsd(r_m, x_kg, r_mean_um, rel_disp, lwc_kg_m3=1.0e-3, r_max_um=None):
    """Assumed parametric Gamma radius surrogate (NOT a measured spectrum)."""
    nu = 1.0 / (rel_disp**2)
    theta = (r_mean_um * 1e-6) / nu
    e = np.empty(len(r_m) + 1)
    e[1:-1] = np.sqrt(r_m[:-1] * r_m[1:])
    e[0], e[-1] = r_m[0]**2 / e[1], r_m[-1]**2 / e[-2]
    p = np.maximum(gammainc(nu, e[1:] / theta) - gammainc(nu, e[:-1] / theta), 0.0)
    if r_max_um is not None:
        p = np.where(r_m <= r_max_um * 1e-6, p, 0.0)
    return p * (lwc_kg_m3 / np.dot(x_kg, p))


def gamma_from_rmvr_nd(r_m, x_kg, r_mvr_um, rel_disp, Nd_cm3, r_max_um=None):
    """Construct self-consistent Gamma surrogate matching exact (r_MVR, N_d, LWC)."""
    rb = r_mvr_um / ((1.0 + rel_disp**2) * (1.0 + 2.0 * rel_disp**2))**(1.0 / 3.0)
    lwc_kg = Nd_cm3 * 1e6 * (4.0 / 3.0) * np.pi * RHO_W * (r_mvr_um * 1e-6)**3
    if r_max_um is not None:
        # Solve parent scale rb so truncated DSD simultaneously preserves exact (r_MVR, N_d, LWC)
        def _rmvr_err(rb_try):
            Nt = init_gamma_radius_dsd(r_m, x_kg, rb_try, rel_disp, lwc_kg, r_max_um=r_max_um)
            return dsd_moments(r_m, x_kg, Nt)['r_mvr'] - r_mvr_um
        rb = float(brentq(_rmvr_err, 0.35 * rb, min(r_max_um - 0.5, 2.5 * rb), xtol=1e-6, rtol=1e-6))
    N0 = init_gamma_radius_dsd(r_m, x_kg, rb, rel_disp, lwc_kg, r_max_um=r_max_um)
    return N0, rb, float(np.dot(x_kg, N0)) * 1e3


def dsd_moments(r_m, x_kg, N0):
    M0 = float(np.sum(N0))
    M1 = float(np.dot(x_kg, N0))
    rb = float(np.dot(r_m, N0) / M0) * 1e6
    sd = float(np.sqrt(np.dot((r_m * 1e6 - rb)**2, N0) / M0))
    rmvr = (M1 / (M0 * (4.0 / 3.0) * np.pi * RHO_W))**(1.0 / 3.0) * 1e6
    reff = float(np.dot(r_m**3, N0) / np.dot(r_m**2, N0)) * 1e6
    return {'Nd_cm3': M0 * 1e-6, 'LWC_g': M1 * 1e3, 'r_bar': rb, 'd': sd / rb, 'r_mvr': rmvr, 'r_eff': reff}


class FastKernelLookup:
    def __init__(self, eps_cgs=0.0, kernel_type='hall_ayala_full', Re_lambda=None, n_grid=200):
        self.log_rmin, self.log_rmax = np.log(0.5e-6), np.log(3000.0e-6)
        self.n = n_grid
        self.inv_d = (n_grid - 1) / (self.log_rmax - self.log_rmin)
        r_g = np.exp(np.linspace(self.log_rmin, self.log_rmax, n_grid))
        self.K = collection_kernel_matrix(r_g, eps_cgs=eps_cgs, kernel_type=kernel_type,
                                          Re_lambda=Re_lambda, rho_a=RHO_A, nu=NU_A)

    def lookup_u(self, u1, u2):
        i1, i2 = u1.astype(np.int32), u2.astype(np.int32)
        f1, f2 = u1 - i1, u2 - i2
        K = self.K
        return ((1.0 - f1) * (1.0 - f2) * K[i1, i2] + f1 * (1.0 - f2) * K[i1 + 1, i2] +
                (1.0 - f1) * f2 * K[i1, i2 + 1] + f1 * f2 * K[i1 + 1, i2 + 1])

    def __call__(self, r1_m, r2_m):
        u1 = np.clip((np.log(np.maximum(r1_m, 1e-7)) - self.log_rmin) * self.inv_d, 0.0, self.n - 1.0001)
        u2 = np.clip((np.log(np.maximum(r2_m, 1e-7)) - self.log_rmin) * self.inv_d, 0.0, self.n - 1.0001)
        return self.lookup_u(u1, u2)


def run_sdm_box_1to1(r_init_m, vol_m3, K_lu, dt=1.5, t_max=4500.0, seed=42):
    rng = np.random.default_rng(seed)
    r_arr = np.asarray(r_init_m, dtype=np.float64)
    m = (4.0 / 3.0) * np.pi * RHO_W * r_arr**3
    M0 = float(np.sum(m))
    m_rain = (4.0 / 3.0) * np.pi * RHO_W * (40.0e-6)**3
    m_100 = (4.0 / 3.0) * np.pi * RHO_W * (100.0e-6)**3
    coef_r = (3.0 / (4.0 * np.pi * RHO_W))**(1.0 / 3.0)
    u_max = K_lu.n - 1.0001
    u = np.clip((np.log(np.maximum(coef_r * np.cbrt(m), 1e-7)) - K_lu.log_rmin) * K_lu.inv_d, 0.0, u_max)
    t40 = t100 = t10 = np.nan
    t = 0.0
    dt_over_vol = dt / vol_m3
    m10_thresh = 0.10 * M0
    for _ in range(int(np.ceil(t_max / dt))):
        ns = len(m)
        if ns < 2:
            break
        perm = rng.permutation(ns)
        nh = ns // 2
        i1, i2 = perm[:nh], perm[nh:2 * nh]
        p = K_lu.lookup_u(u[i1], u[i2]) * dt_over_vol * (ns * (ns - 1) / (2.0 * nh))
        hit = np.nonzero(rng.random(nh) < p)[0]
        t += dt
        if len(hit):
            h1, h2 = i1[hit], i2[hit]
            m[h1] += m[h2]
            u[h1] = np.clip((np.log(np.maximum(coef_r * np.cbrt(m[h1]), 1e-7)) - K_lu.log_rmin) * K_lu.inv_d, 0.0, u_max)
            keep = np.ones(ns, dtype=bool)
            keep[h2] = False
            m = m[keep]
            u = u[keep]
            if np.isnan(t40) and np.any(m >= m_rain): t40 = t
            if np.isnan(t100) and np.any(m >= m_100): t100 = t
            if np.isnan(t10) and float(np.sum(m[m >= m_rain])) >= m10_thresh:
                t10 = t
                if not np.isnan(t100):
                    break
        elif t == dt:
            if np.isnan(t40) and np.any(m >= m_rain): t40 = t
            if np.isnan(t100) and np.any(m >= m_100): t100 = t
            if np.isnan(t10) and float(np.sum(m[m >= m_rain])) >= m10_thresh:
                t10 = t
                if not np.isnan(t100):
                    break
    return {'t40': t40, 't100': t100, 't10pct': t10, 'mass_rel_err': abs(float(np.sum(m)) - M0) / M0}


def run_rising_parcel_sdm(w_ms, Nc_cm3, K_lu, t_max=2500.0, dt=1.0, n_sd=4096, seed=42):
    rng = np.random.default_rng(seed)
    a1, a2, A_c = 5.2e-4, 290.0, 1.0e-10
    vol_m3 = 1.0
    xi = np.full(n_sd, int(round(Nc_cm3 * 1e6 / n_sd)), dtype=np.int64)
    r0 = np.clip(rng.gamma(25.0, 2.0e-6 / 25.0, size=n_sd), 0.5e-6, 10.0e-6)
    m = (4.0 / 3.0) * np.pi * RHO_W * r0**3
    coef_r = (3.0 / (4.0 * np.pi * RHO_W))**(1.0 / 3.0)
    m25 = (4.0 / 3.0) * np.pi * RHO_W * (25.0e-6)**3
    m40 = (4.0 / 3.0) * np.pi * RHO_W * (40.0e-6)**3
    t = 0.0
    t_n25 = t_10 = d10 = np.nan
    for _ in range(int(np.ceil(t_max / dt))):
        alive = xi > 0
        if not np.all(alive):
            m, xi = m[alive], xi[alive]
        ns = len(m)
        r = coef_r * np.cbrt(m)
        sum_rn = float(np.dot(r, xi)) / vol_m3
        S_eq = min(a1 * w_ms / max(4.0 * np.pi * (RHO_W / RHO_A) * A_c * a2 * sum_rn, 1e-12), 0.02)
        r = np.sqrt(r * r + 2.0 * A_c * S_eq * dt)
        m = (4.0 / 3.0) * np.pi * RHO_W * r**3
        if np.isnan(d10):
            rm = float(np.dot(r, xi) / np.sum(xi))
            if rm >= 10.0e-6:
                d10 = float(np.sqrt(np.dot((r - rm)**2, xi) / np.sum(xi)) / rm)
        perm = rng.permutation(ns)
        nh = ns // 2
        i1, i2 = perm[:nh], perm[nh:2 * nh]
        xi_max = np.maximum(xi[i1], xi[i2])
        p = xi_max * K_lu(r[i1], r[i2]) * (dt / vol_m3) * (ns * (ns - 1) / (2.0 * nh))
        gc = np.floor(p).astype(np.int64) + (rng.random(nh) < (p - np.floor(p))).astype(np.int64)
        for idx in np.nonzero(gc > 0)[0]:
            a, b, g_c = i1[idx], i2[idx], int(gc[idx])
            if xi[a] < xi[b]: a, b = b, a
            if xi[a] == xi[b]:
                half = xi[a] // 2
                m_new = m[a] + m[b]
                m[a] = m[b] = m_new
                xi[a], xi[b] = half, xi[a] - half
            else:
                gt = min(g_c, int(xi[a] // xi[b]))
                xi[a] -= gt * xi[b]
                m[b] += gt * m[a]
        t += dt
        if np.isnan(t_n25) and float(np.sum(xi[m >= m25])) >= 1.0e3: t_n25 = t
        if float(np.dot(m[m >= m40], xi[m >= m40])) >= 0.10 * float(np.dot(m, xi)):
            t_10 = t
            break
    return {'t_n25': t_n25, 't_10pct': t_10, 'd_at_10um': d10}


def gccn_kinetic_growth_time(r_dry_um, S_const=0.001, r_target_um=25.0, T_K=T_ENV):
    """Full Kohler + Kelvin + Beard-Pruppacher ventilation growth time from 95% RH eq."""
    R_v, L_v, k_a, D_v = 461.5, 2.466e6, 0.0253, 2.40e-5
    e_s = 610.94 * math.exp(17.625 * (T_K - 273.15) / (T_K - 273.15 + 243.04))
    G_cond = 1.0 / (RHO_W * R_v * T_K / (e_s * D_v) + (RHO_W * L_v / (k_a * T_K)) * (L_v / (R_v * T_K) - 1.0))
    sigma_w = 0.0761 - 1.55e-4 * (T_K - 273.15)
    a_kel = 2.0 * sigma_w / (R_v * RHO_W * T_K)
    kappa = 1.28  # NaCl hygroscopicity
    rd = r_dry_um * 1e-6
    # Equilibrium wet radius at RH = 95% (S_eq = -0.05)
    r_eq95 = brentq(lambda r: -0.05 - a_kel / r + kappa * rd**3 / (r**3 - rd**3 * (1.0 - kappa)),
                    1.05 * rd, 20.0 * rd)
    rg = np.linspace(r_eq95, r_target_um * 1e-6, 4000)
    vt = beard_terminal_velocity(rg, T_K=T_K)
    Re_p = 2.0 * rg * vt / NU_A
    Sc = NU_A / D_v
    X = (Sc**(1.0 / 3.0)) * np.sqrt(Re_p)
    f_v = np.where(X < 1.4, 1.0 + 0.108 * X**2, 0.78 + 0.308 * X)
    S_eff = S_const - a_kel / rg + kappa * (rd**3) / (rg**3 - (rd**3) * (1.0 - kappa))
    dr_dt = (G_cond * f_v / rg) * S_eff
    return float(np.trapezoid(1.0 / dr_dt, rg)), G_cond, r_eq95 * 1e6


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-001171 VERIFICATION SUITE (Revision 2)")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # CHECK 1: Ayala (2008b + Corrigendum) exact quadrature & Figs. 19, 20
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Ayala, Rosa & Wang (2008b + Corrigendum) Kernel Verification")
    for alpha, phi, t1, t2, v1, v2 in [
        (0.15, 0.05, 0.0048, 0.0012, 0.047, 0.012),
        (0.05, 0.01, 0.0048, 0.0048, 0.047, 0.047),
        (0.05, 0.012 / (1.0 / 0.0012 + 1.0 / 0.05), 0.0048, 0.0012, 0.047, 0.012),
    ]:
        an = _ayala_phi_polefree(alpha, phi, t1, t2, v1, v2)
        num, _ = integrate.dblquad(
            lambda y, x: (1.0 - abs(v1 * x - v2 * y) / (2.0 * phi))
                         * np.exp(-abs(v1 * x - v2 * y) / phi - abs(x - y) / alpha - x / t1 - y / t2),
            0.0, 22.0 * t1, lambda _: 0.0, lambda _: 22.0 * t2, epsabs=1e-13, epsrel=1e-8
        )
        assert abs(an - num) / abs(num) < 1e-5, f"Ayala Phi quadrature error: {an} vs {num}"

    ay19a = ayala_geometric_kernel(20e-6, 10e-6, 600.0, Re_lambda=20000.0,
                                   rho_a=1.0, nu=1.7e-5, g=9.8, use_beard_grav=False)
    rat19a = float(ay19a['Gamma_t'] / ay19a['Gamma_g'])
    assert 2.75 < rat19a < 3.00
    ay19b_100 = ayala_geometric_kernel(20e-6, 20e-6, 100.0, Re_lambda=20000.0,
                                       rho_a=1.0, nu=1.7e-5, g=9.8, use_beard_grav=False)
    ay19b_600 = ayala_geometric_kernel(20e-6, 20e-6, 600.0, Re_lambda=20000.0,
                                       rho_a=1.0, nu=1.7e-5, g=9.8, use_beard_grav=False)
    rat19b = float(ay19b_600['Gamma_t'] / ay19b_100['Gamma_t'])
    assert 8.5 < rat19b < 10.5
    ay20 = ayala_geometric_kernel(20e-6, 10e-6, 400.0, Re_lambda=20000.0,
                                  rho_a=1.0, nu=1.7e-5, g=9.8, use_beard_grav=False)
    assert 2.10 < float(ay20['g12']) < 2.25
    print(f"  PASS: Pole-free Phi matches 2D quadrature (<1e-5); Fig.19a={rat19a:.3f} (ref ~2.9), "
          f"Fig.19b ratio={rat19b:.2f} (ref ~9), Fig.20 g12={float(ay20['g12']):.3f} (ref ~2.18)")

    # -------------------------------------------------------------------------
    # CHECK 2: Live Poydenot & Andreotti (JFM 2024) ODE vs Embedded 18x21 Table
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] Live Poydenot & Andreotti (JFM 2024) ODE vs Embedded 18x21 Table")
    for r1, r2 in [(10.0, 5.0), (15.0, 10.0), (20.0, 10.0), (30.0, 15.0), (40.0, 20.0)]:
        e_live = live_pa_ode_eff(r1, r2)
        e_tab = float(pa_collision_efficiency(r1 * 1e-6, r2 * 1e-6))
        e_hall = float(hall_collision_efficiency(r1 * 1e-6, r2 * 1e-6))
        rel = abs(e_live - e_tab) / e_live
        print(f"  ({r1:4.1f}, {r2:4.1f}) um: E_PA(live)={e_live:.4e}, E_PA(tab)={e_tab:.4e} (diff={rel*100:.2f}%), E_Hall={e_hall:.4e}")
        assert rel < 0.02
    print("  PASS: All live Poydenot-Andreotti ODE spot-checks match embedded table (<2%).")

    # -------------------------------------------------------------------------
    # CHECK 3: Golovin Exact Solution, Machine-Precision Mass Conservation & Grid Convergence
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] FixedPivotSCE: Golovin Exact Solution, Mass Conservation & Grid Convergence")
    rg_gol, xg_gol = make_mass_grid(2.0, 3000.0, bins_per_doubling=6, refine_gap=False)
    B_gol = 1.5
    K_gol = B_gol * (xg_gol[:, None] + xg_gol[None, :])
    lwc_g = 1.0e-3
    m_bar_g = (4.0 / 3.0) * np.pi * RHO_W * (10.0e-6)**3
    N0_gol = init_exp_mass_dsd(rg_gol, xg_gol, 10.0, lwc_kg_m3=lwc_g)
    res_gol = FixedPivotSCE(rg_gol, xg_gol, K_gol).solve(N0_gol, t_max=1800.0, stop_at_rain_frac=None, save_times=[600.0, 1200.0, 1800.0])
    assert res_gol['mass_rel_err'] < 1e-12
    M0_init = float(np.sum(N0_gol))
    M1_init = float(np.dot(xg_gol, N0_gol))
    M0_1200_num = float(np.sum(res_gol['sol'].y[:, 1]))
    M0_1200_ex = M0_init * np.exp(-B_gol * M1_init * 1200.0)
    assert abs(M0_1200_num - M0_1200_ex) / M0_1200_ex < 1e-10
    xf = np.geomspace(xg_gol[0], xg_gol[-1], 20000)
    tau_g = 1.0 - np.exp(-B_gol * M1_init * 1200.0)
    u = xf / m_bar_g
    nf = (lwc_g / m_bar_g**2) * ((1.0 - tau_g) / (u * np.sqrt(tau_g))) * i1e(2.0 * u * np.sqrt(tau_g)) * np.exp(-u * (1.0 - np.sqrt(tau_g))**2)
    m40_g = (4.0 / 3.0) * np.pi * RHO_W * (40.0e-6)**3
    rf_ex = float(np.trapezoid(xf[xf >= m40_g] * nf[xf >= m40_g], xf[xf >= m40_g]) / lwc_g)
    rf_num = float(np.dot(xg_gol[rg_gol >= 40e-6], res_gol['sol'].y[rg_gol >= 40e-6, 1]) / M1_init)
    assert abs(rf_num - rf_ex) < 0.015
    print(f"  Golovin (t=1200s): mass_err={res_gol['mass_rel_err']:.2e}, M0_err={abs(M0_1200_num-M0_1200_ex)/M0_1200_ex:.2e}, "
          f"rain_frac={rf_num:.4f} vs exact {rf_ex:.4f}")

    conv = {}
    for s in [3, 4, 6, 8]:
        rg, xg = make_mass_grid(1.0, 2500.0, bins_per_doubling=s, refine_gap=True)
        Kg = collection_kernel_matrix(rg, 0.0, 'hall_grav')
        Kt = collection_kernel_matrix(rg, 100.0, 'hall_ayala_full')
        N_n = init_gamma_radius_dsd(rg, xg, 12.0, 0.10, 1.0e-3)
        og = FixedPivotSCE(rg, xg, Kg).solve(N_n, 8000.0)
        ot = FixedPivotSCE(rg, xg, Kt).solve(N_n, 8000.0)
        assert og['mass_rel_err'] < 1e-12 and ot['mass_rel_err'] < 1e-12
        conv[s] = (len(rg), og['t_10pct'], ot['t_10pct'], og['t_10pct'] / ot['t_10pct'])
        print(f"  Grid s={s} (N_b={len(rg):3d}): grav={og['t_10pct']:6.1f}s, turb={ot['t_10pct']:6.1f}s, speedup={og['t_10pct']/ot['t_10pct']:.3f}x")
    assert abs(conv[8][1] - conv[6][1]) / conv[8][1] < 0.012
    assert abs(conv[8][3] - conv[6][3]) / conv[8][3] < 0.005
    print("  PASS: Machine-precision mass conservation (<1e-12) and <1% grid convergence verified.")

    # Main production grid (s = 6, 160 bins)
    r_m, x_kg = make_mass_grid(1.0, 2500.0, bins_per_doubling=6, refine_gap=True)
    K_hg = collection_kernel_matrix(r_m, 0.0, 'hall_grav')
    K_pg = collection_kernel_matrix(r_m, 0.0, 'pa_grav')
    sce_hg = FixedPivotSCE(r_m, x_kg, K_hg)
    sce_pg = FixedPivotSCE(r_m, x_kg, K_pg)
    k25 = int(np.argmin(np.abs(r_m - 25.0e-6)))

    _sce_cache = {
        (0.0, 'hall_grav', None): sce_hg,
        (0.0, 'pa_grav', None): sce_pg,
    }

    def get_sce(eps, ktype='hall_ayala_full', rlam=None):
        if eps == 0.0:
            key = (0.0, 'pa_grav' if ktype.startswith('pa_') else 'hall_grav', None)
        else:
            key = (float(eps), ktype, None if rlam is None else float(rlam))
        sce = _sce_cache.get(key)
        if sce is None:
            Kt = collection_kernel_matrix(r_m, key[0], key[1], Re_lambda=key[2])
            sce = FixedPivotSCE(r_m, x_kg, Kt)
            _sce_cache[key] = sce
        return sce

    _sol_cache = {}

    def solve_sce(N0, eps, ktype='hall_ayala_full', rlam=None, t_max=50000.0):
        k_eff = ('pa_grav' if ktype.startswith('pa_') else 'hall_grav') if eps == 0.0 else ktype
        skey = (N0.tobytes(), float(eps), k_eff, None if (eps == 0.0 or rlam is None) else float(rlam))
        res = _sol_cache.get(skey)
        if res is not None and not np.isnan(res['t_10pct']):
            return res
        res = get_sce(eps, ktype, rlam).solve(N0, t_max)
        if not np.isnan(res['t_10pct']):
            _sol_cache[skey] = {k: v for k, v in res.items() if k != 'sol'}
        return res

    # -------------------------------------------------------------------------
    # CHECK 4: 0D Box-Model Anchors: Lim et al. (ACP 2025) & PA (arXiv:2410.11072)
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] 0D Box Anchors: Lim et al. (ACP 2025) & Poydenot-Andreotti (2024)")
    N_rm10 = init_exp_mass_dsd(r_m, x_kg, 10.0, lwc_kg_m3=1.2e-3)
    tg_rm10 = sce_hg.solve(N_rm10, 4000.0)['t_10pct']
    assert abs(tg_rm10 - 1452.0) / 1452.0 < 0.02
    print(f"  RM10 grav: SCE={tg_rm10:.1f} s vs ACP 2025=1452.0 s ({100*(tg_rm10-1452)/1452:+.2f}%)")
    acp_ref = [(5.0, -2.02), (10.0, -3.72), (50.0, -14.18), (100.0, -23.99), (200.0, -36.67)]
    for eps, ref_pct in acp_ref:
        tt = solve_sce(N_rm10, eps, 'hall_ayala_full', rlam=3000.0, t_max=4000.0)['t_10pct']
        pct = 100.0 * (tt - tg_rm10) / tg_rm10
        print(f"  RM10-T{int(eps):3d}: SCE={tt:6.1f} s ({pct:+5.1f}%) vs ACP 2025 ({ref_pct:+5.1f}%)")
        assert abs(pct - ref_pct) < 1.5

    N_prf = init_gamma_radius_dsd(r_m, x_kg, 10.0, 0.20, 1.0e-3)
    t_prf_g = sce_pg.solve(N_prf, 20000.0)['t_10pct']
    t_prf_pw10 = solve_sce(N_prf, 10.0, 'pa_pw_add', t_max=20000.0)['t_10pct']
    t_prf_pw100 = solve_sce(N_prf, 100.0, 'pa_pw_add', t_max=20000.0)['t_10pct']
    t_prf_af100 = solve_sce(N_prf, 100.0, 'pa_ayala_full', t_max=20000.0)['t_10pct']
    print(f"  PA (arXiv:2410.11072) slice (r=10um, d=0.20, E_PA): grav={t_prf_g:.0f}s (ref ~2800s), "
          f"PW(10)={t_prf_pw10:.0f}s ({t_prf_g/t_prf_pw10:.2f}x), PW(100)={t_prf_pw100:.0f}s ({t_prf_g/t_prf_pw100:.2f}x), "
          f"AyalaFull(100)={t_prf_af100:.0f}s ({t_prf_g/t_prf_af100:.2f}x)")
    assert 2400.0 < t_prf_g < 3100.0 and t_prf_g / t_prf_pw100 < 1.18 and t_prf_g / t_prf_af100 > 1.30
    print("  PASS: ACP 2025 TICE reductions (<1.5 pp) and PA (2024) box slice reproduced.")

    # -------------------------------------------------------------------------
    # CHECK 5: Round-2 Request 2 Audit - Mechanistic Attribution Across (d, eps)
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] Round-2 Request 2 Audit: Exact Mechanistic Attribution Across (d, eps)")
    geom_excess_grid = {}
    rrv_excess_list, rdf_excess_list, geom_excess_list, etainc_excess_list = [], [], [], []
    for eps in [30.0, 100.0, 400.0]:
        print(f"  --- eps = {eps:.0f} cm^2/s^3 (r_bar=12 um, LWC=1 g/m^3) ---")
        for d in [0.03, 0.10, 0.25]:
            N0 = init_gamma_radius_dsd(r_m, x_kg, 12.0, d, 1.0e-3)
            og = solve_sce(N0, 0.0, 'hall_grav', t_max=12000.0)
            orrv = solve_sce(N0, eps, 'hall_ayala_rrv', t_max=12000.0)
            ogeo = solve_sce(N0, eps, 'hall_ayala_geom', t_max=12000.0)
            ocap = solve_sce(N0, eps, 'hall_ayala_cap', t_max=12000.0)
            oful = solve_sce(N0, eps, 'hall_ayala_full', t_max=12000.0)
            oeta0 = solve_sce(N0, eps, 'hall_eta_only', t_max=12000.0)
            tg, tf = og['t_10pct'], oful['t_10pct']
            s_rrv = tg / orrv['t_10pct']
            s_geo = tg / ogeo['t_10pct']
            s_cap = tg / ocap['t_10pct']
            s_ful = tg / tf
            s_eta0 = tg / oeta0['t_10pct']
            ex_tot = s_ful - 1.0
            p_rrv = 100.0 * (s_rrv - 1.0) / ex_tot
            p_rdf = 100.0 * (s_geo - s_rrv) / ex_tot
            p_geo = 100.0 * (s_geo - 1.0) / ex_tot
            p_cap = 100.0 * (s_cap - s_geo) / ex_tot
            p_spk = 100.0 * (s_ful - s_cap) / ex_tot
            p_eta_inc = 100.0 * (s_ful - s_geo) / ex_tot
            p_eta0 = 100.0 * (s_eta0 - 1.0) / ex_tot
            p_syn = 100.0 * ((s_ful - 1.0) - (s_geo - 1.0) - (s_eta0 - 1.0)) / ex_tot
            p_ln_geo = 100.0 * math.log(s_geo) / math.log(s_ful)
            p_ln_eta = 100.0 - p_ln_geo
            p_sh_geo = 50.0 * ((s_geo - 1.0) + (s_ful - s_eta0)) / ex_tot
            p_sh_eta = 100.0 - p_sh_geo
            geom_excess_grid[(eps, d)] = p_geo
            rrv_excess_list.append(p_rrv); rdf_excess_list.append(p_rdf)
            geom_excess_list.append(p_geo); etainc_excess_list.append(p_eta_inc)
            s25 = og['t_n25'] / oful['t_n25'] if oful['t_n25'] > 0 else np.nan
            s40 = og['t_n40'] / oful['t_n40'] if oful['t_n40'] > 0 else np.nan
            print(f"    d={d:.2f} | S: RRV={s_rrv:.3f}x, Geom={s_geo:.3f}x, CapEta={s_cap:.3f}x, Full={s_ful:.3f}x, Eta0={s_eta0:.3f}x")
            print(f"           | Excess%(S-1): RRV={p_rrv:4.1f}%, RDF={p_rdf:4.1f}%, Geom={p_geo:4.1f}%, "
                  f"EtaInc={p_eta_inc:4.1f}% (Cap={p_cap:4.1f}%+Spk={p_spk:4.1f}% | Eta0={p_eta0:4.1f}%+Syn={p_syn:4.1f}%)")
            print(f"           | Log%={p_ln_geo:4.1f}/{p_ln_eta:4.1f} | Shapley%={p_sh_geo:4.1f}/{p_sh_eta:4.1f} | "
                  f"t_n25={og['t_n25']:.0f}->{oful['t_n25']:.0f}s ({s25:.2f}x), t_n40={og['t_n40']:.0f}->{oful['t_n40']:.0f}s ({s40:.2f}x)")
            assert s_rrv < 1.06
            assert abs((p_rrv + p_rdf + p_cap + p_spk) - 100.0) < 1e-9
            assert abs((p_geo + p_eta0 + p_syn) - 100.0) < 1e-9
    # Verify exact Request 2 range & strict monotonicity in d (increasing) and eps (decreasing)
    for eps in [30.0, 100.0, 400.0]:
        assert geom_excess_grid[(eps, 0.03)] < geom_excess_grid[(eps, 0.10)] < geom_excess_grid[(eps, 0.25)]
    for d in [0.03, 0.10, 0.25]:
        assert geom_excess_grid[(400.0, d)] < geom_excess_grid[(100.0, d)] < geom_excess_grid[(30.0, d)]
    assert 39.0 < min(geom_excess_list) < 40.0 and 88.5 < max(geom_excess_list) < 90.0
    assert 1.0 < min(rrv_excess_list) and max(rrv_excess_list) < 2.5
    print(f"  PASS: Geom share of (S-1) spans {min(geom_excess_list):.1f}%-{max(geom_excess_list):.1f}% "
          f"(pure RDF {min(rdf_excess_list):.1f}%-{max(rdf_excess_list):.1f}%, RRV {min(rrv_excess_list):.1f}%-{max(rrv_excess_list):.1f}%, "
          f"incremental eta_E {min(etainc_excess_list):.1f}%-{max(etainc_excess_list):.1f}%), monotonic in d & eps.")

    # -------------------------------------------------------------------------
    # CHECK 6: Analytical Initial-Rate Law (Theorem 1) & Two-Stage Closure (Prop 2)
    # -------------------------------------------------------------------------
    print("\n[CHECK 6] Theorem 1 (Exact Initial Broadening) & Two-Stage Serial-Resistance Closure")
    def d_crit_th1(rb_um, eps, emode='full'):
        rb = rb_um * 1e-6
        ay = ayala_geometric_kernel(rb, rb, eps)
        vt = beard_terminal_velocity(rb)
        e11 = float(wang_grabowski_etaE(rb, rb, eps, emode))
        return float(ay['sigma'] * ay['g12'] * e11 / (np.sqrt(2.0) * vt))

    for eps_c in [5.0, 23.0, 30.0, 100.0, 400.0]:
        dc_g = d_crit_th1(12.0, eps_c, 'none')
        dc_f = d_crit_th1(12.0, eps_c, 'full')
        print(f"  Theorem 1 d_crit^(0)(12 um, eps={eps_c:5.1f}): Geom={dc_g:.4f}, Full={dc_f:.4f} (ratio={dc_f/dc_g:.1f}x)")
    assert abs(d_crit_th1(12.0, 100.0, 'full') / d_crit_th1(12.0, 100.0, 'none') - 20.3) < 0.1
    # Direct numerical d -> 0 asymptotic check of Theorem 1 in Stokes regime (r_bar = 8 um, eps = 100)
    rb_as, d_as = 8.0e-6, 0.002
    rg_as = np.linspace(rb_as * (1.0 - 6.0 * d_as), rb_as * (1.0 + 6.0 * d_as), 120)
    nu_as = 1.0 / (d_as * d_as)
    x_as = rg_as / (rb_as / nu_as)
    pdf_as = np.exp((nu_as - 1.0) * np.log(x_as) - x_as - math.lgamma(nu_as)) / (rb_as / nu_as)
    w_as = (rg_as**3) * pdf_as * (rg_as[1] - rg_as[0])
    pi_as = float((w_as @ collection_kernel_matrix(rg_as, 100.0, 'hall_ayala_geom') @ w_as) /
                  (w_as @ collection_kernel_matrix(rg_as, 0.0, 'hall_grav') @ w_as))
    dc_as = d_crit_th1(8.0, 100.0, 'none')
    rel_as = abs(d_as * pi_as - dc_as) / dc_as
    print(f"  Theorem 1 d->0 check (r=8 um, eps=100, d=0.002, Geom): d*Pi_TG={d_as*pi_as:.5f} vs d_crit^(0)={dc_as:.5f} (rel={rel_as*100:.2f}%)")
    assert rel_as < 0.025

    def th2_speedup(rb_um, d, eps, emode='full', etype='hall'):
        N0 = init_gamma_radius_dsd(r_m, x_kg, rb_um, d, 1.0e-3)
        w = x_kg * N0
        kt = ('pa_' if etype == 'pa' else 'hall_') + ('ayala_full' if emode == 'full' else 'ayala_geom')
        Kg = K_pg if etype == 'pa' else K_hg
        Kt = get_sce(eps, kt).K
        pi_tg = float((w @ Kt @ w) / (w @ Kg @ w))
        r0 = max(2.0**(1.0 / 3.0) * rb_um, rb_um + 2.0)
        rg = np.linspace(r0, 100.0, 200) * 1e-6
        rp = np.full_like(rg, rb_um * 1e-6)
        Eg = pa_collision_efficiency(rg, rp) if etype == 'pa' else hall_collision_efficiency(rg, rp)
        ay = ayala_geometric_kernel(rg, rp, eps)
        eE = wang_grabowski_etaE(rg, rp, eps, emode)
        eta_II = float(np.trapezoid(rg**2 / np.maximum(ay['Gamma_g'] * Eg, 1e-30), rg) /
                       np.trapezoid(rg**2 / np.maximum(ay['Gamma_t'] * Eg * eE, 1e-30), rg))
        d0 = 0.5 * (2.0**(1.0 / 3.0) - 1.0)
        fI = 0.22 * np.exp(-(d / d0)**2)
        return 1.0 / (fI / pi_tg + (1.0 - fI) / eta_II), pi_tg, eta_II

    th2_cases = [
        (8.5, 0.12, 10.0, 'full', 'hall'), (10.0, 0.05, 30.0, 'full', 'hall'),
        (10.0, 0.12, 100.0, 'full', 'hall'), (10.0, 0.12, 100.0, 'full', 'pa'),
        (12.0, 0.03, 100.0, 'full', 'hall'), (12.0, 0.10, 100.0, 'none', 'hall'),
        (12.0, 0.10, 100.0, 'full', 'pa'), (12.0, 0.05, 400.0, 'full', 'hall'),
        (12.0, 0.15, 400.0, 'full', 'hall'), (12.0, 0.25, 400.0, 'full', 'hall'),
        (12.5, 0.25, 15.0, 'full', 'hall'), (15.0, 0.10, 400.0, 'full', 'hall'),
    ]
    th2_errs = []
    for rb, d, eps, emode, etype in th2_cases:
        N0 = init_gamma_radius_dsd(r_m, x_kg, rb, d, 1.0e-3)
        kt = ('pa_' if etype == 'pa' else 'hall_') + ('ayala_full' if emode == 'full' else 'ayala_geom')
        tg = solve_sce(N0, 0.0, 'pa_grav' if etype == 'pa' else 'hall_grav', t_max=40000.0)['t_10pct']
        tt = solve_sce(N0, eps, kt, t_max=40000.0)['t_10pct']
        spd_sce = tg / tt
        spd_th, pi_tg, eta_ii = th2_speedup(rb, d, eps, emode, etype)
        err = 100.0 * (spd_th - spd_sce) / spd_sce
        th2_errs.append(abs(err))
        print(f"  r={rb:4.1f} d={d:.2f} e={eps:3.0f} {emode:4s} {etype:4s}: SCE={spd_sce:.2f}x, Cl={spd_th:.2f}x ({err:+5.1f}%), Pi_TG={pi_tg:5.2f}, eta_II={eta_ii:.2f}")
    print(f"  PASS: Two-stage closure mean |err| = {np.mean(th2_errs):.2f}% (max {np.max(th2_errs):.2f}%) across 12 cases.")
    assert np.mean(th2_errs) < 5.0 and np.max(th2_errs) < 11.0

    # -------------------------------------------------------------------------
    # CHECK 7: REQUEST 1 AUDIT - Chandrakar et al. (PNAS 2024) Actual eps vs High-eps
    # -------------------------------------------------------------------------
    print("\n[CHECK 7] Request 1 Audit: 0D Box & Rising-Parcel Comparison vs Chandrakar et al. (PNAS 2024)")
    print("  Reported PNAS 2024 eps: obs ~5 (base) / 30 (upper); LES updraft mean 6.1 (1.05 km) / 23 cm^2/s^3 (4 km)")
    for tag, rb, d0, lwc_g in [
        ("CAMP2Ex mid surrogate (r=13, d=0.12, LWC=2.0, ASSUMED)", 13.0, 0.12, 2.0),
        ("Narrow core probe     (r=12, d=0.03, LWC=1.0, ASSUMED)", 12.0, 0.03, 1.0),
        ("Cloud-base narrow     (r=10, d=0.05, LWC=1.0, ASSUMED)", 10.0, 0.05, 1.0),
    ]:
        N0 = init_gamma_radius_dsd(r_m, x_kg, rb, d0, lwc_g * 1e-3)
        mm = dsd_moments(r_m, x_kg, N0)
        og = solve_sce(N0, 0.0)
        ob = solve_sce(init_gamma_radius_dsd(r_m, x_kg, rb, d0 + 0.05, lwc_g * 1e-3), 0.0)
        print(f"  --- {tag} [Nd={mm['Nd_cm3']:.1f} cm^-3] ---")
        print(f"    Grav: t_10%={og['t_10pct']/60:.2f}m, t_n25={og['t_n25']/60:.2f}m | Br+0.05: t_10%={ob['t_10pct']/60:.2f}m ({og['t_10pct']/ob['t_10pct']:.2f}x)")
        for eps in [5.0, 6.1, 23.0, 30.0, 100.0, 200.0, 400.0]:
            ot = solve_sce(N0, eps, 'hall_ayala_full')
            ogeo = solve_sce(N0, eps, 'hall_ayala_geom')
            dt10 = (og['t_10pct'] - ot['t_10pct']) / 60.0
            dtn25 = (og['t_n25'] - ot['t_n25']) / 60.0
            sp10 = og['t_10pct'] / ot['t_10pct']
            sp10_g = og['t_10pct'] / ogeo['t_10pct']
            sp25 = og['t_n25'] / ot['t_n25'] if ot['t_n25'] > 0 else np.nan
            print(f"    eps={eps:5.1f}: t_10%={ot['t_10pct']/60:5.2f}m (Full {sp10:.2f}x / Geom {sp10_g:.2f}x, -{dt10:5.2f}m) | "
                  f"t_n25={ot['t_n25']/60:5.2f}m ({sp25:.2f}x, -{dtn25:5.2f}m)")
            # Key Request 1 assertions:
            if rb == 13.0 and eps == 23.0:
                assert sp10 < og['t_10pct'] / ob['t_10pct']  # 1.15x < 1.42x broadening!
                assert dtn25 < 1.0  # t_n25 shifts < 1 min at eps=23!
            if rb == 13.0 and eps == 30.0:
                assert 1.17 < sp10 < 1.22 and sp10 < og['t_10pct'] / ob['t_10pct']
            if rb == 12.0 and d0 == 0.03 and eps == 6.1:
                assert 3.0 < dtn25 < 4.2  # ~3.5 min, NOT 25-30 min!
            if rb == 12.0 and d0 == 0.03 and eps == 23.0:
                assert 8.0 < dtn25 < 9.5  # ~8.6 min, NOT 25-30 min!
            if rb == 12.0 and d0 == 0.03 and eps == 400.0:
                assert 24.0 < dtn25 < 26.0  # 25.0 min ONLY at assumed eps=400!

    # Rising adiabatic parcel SDM at Chandrakar's actual eps = 6.1, 23, 30 vs GW09 (100, 400)
    K_lu_g = FastKernelLookup(0.0, 'hall_grav')
    for w_ms, Nc in [(2.0, 100.0), (4.0, 300.0)]:
        rp_g = [run_rising_parcel_sdm(w_ms, Nc, K_lu_g, seed=10 + s) for s in range(4)]
        tg_rp = float(np.mean([x['t_10pct'] for x in rp_g]))
        tn25_rp = float(np.mean([x['t_n25'] for x in rp_g]))
        d10_rp = float(np.mean([x['d_at_10um'] for x in rp_g]))
        print(f"  Rising parcel SDM (w={w_ms:.0f} m/s, Nc={Nc:.0f} cm^-3, d(10um)={d10_rp:.4f}): "
              f"Grav t_10%={tg_rp/60:.2f}m ({tg_rp:.0f}s), t_n25={tn25_rp/60:.2f}m ({tn25_rp:.0f}s)")
        for eps in [6.1, 23.0, 30.0, 100.0, 400.0]:
            K_lu_t = FastKernelLookup(eps, 'hall_ayala_full')
            rp_t = [run_rising_parcel_sdm(w_ms, Nc, K_lu_t, seed=10 + s) for s in range(4)]
            tt_rp = float(np.mean([x['t_10pct'] for x in rp_t]))
            t25_t = float(np.mean([x['t_n25'] for x in rp_t]))
            print(f"    eps={eps:5.1f}: t_10%={tt_rp/60:5.2f}m (ratio={tt_rp/tg_rp:.2f}, -{(tg_rp-tt_rp)/60:4.2f}m) | "
                  f"t_n25={t25_t/60:5.2f}m (ratio={t25_t/tn25_rp:.2f}, -{(tn25_rp-t25_t)/60:4.2f}m)")
            if w_ms == 2.0 and eps == 100.0:
                assert 0.65 < tt_rp / tg_rp < 0.85
            if w_ms == 2.0 and eps == 400.0:
                assert 0.45 < tt_rp / tg_rp < 0.70
            if eps in (6.1, 23.0):
                assert (tg_rp - tt_rp) / 60.0 < 3.0 and (tn25_rp - t25_t) / 60.0 < 3.0
    print("  PASS: Confirmed 0D box & rising-parcel models at PNAS 2024 updraft-mean eps do NOT yield 25-30 min advance.")

    # -------------------------------------------------------------------------
    # CHECK 8: Round-1 Req 2 & Round-2 Req 3 Audit - Benchmarks & Break-Even dd_eq
    # -------------------------------------------------------------------------
    print("\n[CHECK 8] Source-Audited Benchmarks, Broadening Provenance & Break-Even Delta d_eq")

    # 8.0 Verify observational Gamma dispersion conversions (Geoffroy 2010; Brenguier 2011)
    def _d_from_k(k_val):
        return float(brentq(lambda d_v: (1.0 + d_v**2) / (1.0 + 2.0 * d_v**2)**2 - k_val, 0.0, 2.0))

    d_g10 = {qc: (14.5 * qc + 6.7)**(-0.5) for qc in (1.0, 0.4, 0.1)}
    dd_scms = _d_from_k(0.83) - _d_from_k(0.90)
    dd_rico = _d_from_k(0.748) - _d_from_k(0.858)
    dd_dyc = _d_from_k(0.773) - _d_from_k(0.883)
    print(f"  Obs dispersion basis: Geoffroy(2010) Eq.11 d(qc=1.0->0.4->0.1) = "
          f"{d_g10[1.0]:.3f}->{d_g10[0.4]:.3f}->{d_g10[0.1]:.3f} (dd=+{d_g10[0.4]-d_g10[1.0]:.3f}/+{d_g10[0.1]-d_g10[1.0]:.3f}); "
          f"Brenguier(2011) Gamma-k dd: SCMS=+{dd_scms:.3f}, SCMS-RICO=+{dd_rico:.3f}, DYCOMS-II=+{dd_dyc:.3f}")
    assert 0.060 < d_g10[0.4] - d_g10[1.0] < 0.072 and 0.062 < dd_scms < 0.072 and 0.092 < dd_rico < 0.105

    # 8a. POST TO10 (Malinowski 2013 Fig. 10 + Jen-La Plante 2016 Tables 3-4)
    #     Nd_meas = 100-120 mg^-1 (115-138 cm^-3 at rho_a=1.15); d50->17 um (r~8.5), percentiles->d~0.14
    N_to10 = init_gamma_radius_dsd(r_m, x_kg, 8.5, 0.14, 0.36e-3)
    m_to10 = dsd_moments(r_m, x_kg, N_to10)
    assert 115.0 <= m_to10['Nd_cm3'] <= 138.0  # Self-consistent with measured 100-120 mg^-1!
    N_to10_pvm = init_gamma_radius_dsd(r_m, x_kg, 8.5, 0.14, 0.45e-3)  # PVM peak envelope check

    # 8b. POST TO13 (Malinowski 2013 Fig. 11 + Jen-La Plante 2016 Tables 3-4)
    #     Nd_meas = 20-50 mg^-1 (23-58 cm^-3); d50=24-26 um (r~12.5), percentiles(-40..-20m)->d~0.22
    N_to13 = init_gamma_radius_dsd(r_m, x_kg, 12.5, 0.22, 0.40e-3)
    m_to13 = dsd_moments(r_m, x_kg, N_to13)
    assert 35.0 <= m_to13['Nd_cm3'] <= 52.0  # Self-consistent with upper-CTL 35-45 mg^-1!

    # 8c. CARRIBA 24 Apr (Siebert 2013 Table 2: Nd=80 cm^-3, d_MVD=27 um -> r_MVR=13.5 um -> LWC=0.824 g/m^3)
    N_c24, rb_c24, lwc_c24 = gamma_from_rmvr_nd(r_m, x_kg, 13.5, 0.16, 80.0)
    m_c24 = dsd_moments(r_m, x_kg, N_c24)
    assert abs(m_c24['Nd_cm3'] - 80.0) < 0.5 and abs(m_c24['r_mvr'] - 13.5) < 0.05
    # CARRIBA 24 Apr sensitivity variants: (i) Fig.11 tail-truncated (r<=23 um), (ii) narrow d=0.12, (iii) r_eff=12 um
    N_c24_tr, _, _ = gamma_from_rmvr_nd(r_m, x_kg, 13.5, 0.16, 80.0, r_max_um=23.0)
    N_c24_nar, rb_c24_nar, _ = gamma_from_rmvr_nd(r_m, x_kg, 13.5, 0.12, 80.0)
    N_c24_reff, rb_c24_reff, lwc_c24_reff = gamma_from_rmvr_nd(r_m, x_kg, 11.4, 0.16, 80.0)

    # 8d. CARRIBA 22 Apr (Siebert 2013 Table 2: Nd=42 cm^-3, d_MVD=38 um -> post-initiation; plus pre-drizzle surrogate)
    N_c22_t2, rb_c22_t2, lwc_c22_t2 = gamma_from_rmvr_nd(r_m, x_kg, 19.0, 0.22, 42.0)
    N_c22_pre = init_gamma_radius_dsd(r_m, x_kg, 15.0, 0.22, 0.80e-3)

    # 8e. CAMP2Ex mid-updraft assumed surrogate
    N_camp = init_gamma_radius_dsd(r_m, x_kg, 13.0, 0.12, 2.00e-3)

    benchmarks = [
        # (name, N0, rb_br, d_br, lwc_br_g, eps_list, eps_pa_test, fix_rmvr_nd)
        ("Sc-POST-TO10 (Gamma surr)",  N_to10,    8.5,      0.14, 0.36,   [1.0, 3.6, 5.8, 17.0, 30.0],   3.6, None),
        ("Sc-POST-TO13 (Gamma surr)",  N_to13,   12.5,      0.22, 0.40,   [1.0, 5.6, 8.5, 13.0, 30.0],   8.5, None),
        ("Cu-CARRIBA-24 (Table2 Gam)", N_c24,    rb_c24,    0.16, lwc_c24,[30.0, 100.0, 150.0],         30.0, (13.5, 80.0)),
        ("Cu-CARRIBA-24 (Trunc<=23)",  N_c24_tr, rb_c24,    0.16, lwc_c24,[30.0, 100.0, 150.0],         30.0, None),
        ("Cu-CARRIBA-24 (Narrow .12)", N_c24_nar,rb_c24_nar,0.12, lwc_c24,[30.0, 100.0, 150.0],         30.0, (13.5, 80.0)),
        ("Cu-CARRIBA-24 (reff~12)",    N_c24_reff,rb_c24_reff,0.16,lwc_c24_reff,[30.0, 100.0, 150.0],   30.0, (11.4, 80.0)),
        ("Cu-CARRIBA-22 (Table2 post)",N_c22_t2, rb_c22_t2, 0.22, lwc_c22_t2,[20.0, 100.0],             20.0, (19.0, 42.0)),
        ("Cu-CARRIBA-22 (Pre-driz)",   N_c22_pre,15.0,      0.22, 0.80,   [20.0, 100.0],                20.0, None),
        ("Cong-CAMP2Ex (Assumed mid)", N_camp,   13.0,      0.12, 2.00,   [6.1, 23.0, 30.0, 100.0, 200.0], 23.0, None),
    ]

    for name, N0, rb, d0, lwc_g, eps_list, e_pa, rmvr_nd in benchmarks:
        mm = dsd_moments(r_m, x_kg, N0)
        og = solve_sce(N0, 0.0, 'hall_grav')
        tg = og['t_10pct']
        # Assumed Gamma broadening comparators (+0.01, +0.05, +0.10 at fixed r_bar, LWC; also fixed d_MVD, N_d)
        tbr01 = solve_sce(init_gamma_radius_dsd(r_m, x_kg, rb, d0 + 0.01, lwc_g * 1e-3), 0.0, 'hall_grav')['t_10pct']
        N_br01_mvd, _, _ = gamma_from_rmvr_nd(r_m, x_kg, mm['r_mvr'], d0 + 0.01, mm['Nd_cm3'])
        tbr01_mvd = solve_sce(N_br01_mvd, 0.0, 'hall_grav')['t_10pct']
        N_br05 = init_gamma_radius_dsd(r_m, x_kg, rb, d0 + 0.05, lwc_g * 1e-3)
        tbr05 = solve_sce(N_br05, 0.0, 'hall_grav')['t_10pct']
        N_br10 = init_gamma_radius_dsd(r_m, x_kg, rb, d0 + 0.10, lwc_g * 1e-3)
        tbr10 = solve_sce(N_br10, 0.0, 'hall_grav')['t_10pct']
        br_extra = ""
        if rmvr_nd is not None:
            N_br05_mvd, _, _ = gamma_from_rmvr_nd(r_m, x_kg, rmvr_nd[0], d0 + 0.05, rmvr_nd[1])
            tbr05_mvd = solve_sce(N_br05_mvd, 0.0, 'hall_grav')['t_10pct']
            br_extra = f" [fixed-MVD: {tbr05_mvd/60:.1f}m ({tg/tbr05_mvd:.2f}x)]"
        if "POST-TO10" in name:
            assert 1.05 < tg / tbr01 < 1.07  # Reviewer check: ~1.06x for Delta d = +0.01
        if "POST-TO13" in name:
            assert 1.065 < tg / tbr01 < 1.085  # Reviewer check: ~1.08x for Delta d = +0.01
        N_pe3 = N0.copy(); N_pe3[k25] += 1.0e3
        N_pe2 = N0.copy(); N_pe2[k25] += 1.0e4
        tpe3 = solve_sce(N_pe3, 0.0, 'hall_grav')['t_10pct']
        tpe2 = solve_sce(N_pe2, 0.0, 'hall_grav')['t_10pct']
        # PA vs Hall speedup invariance at e_pa
        tpg = solve_sce(N0, 0.0, 'pa_grav', t_max=60000.0)['t_10pct']
        tpt = solve_sce(N0, e_pa, 'pa_ayala_full', t_max=60000.0)['t_10pct']
        th_epa = solve_sce(N0, e_pa, 'hall_ayala_full')['t_10pct']
        spd_h, spd_pa = tg / th_epa, tpg / tpt
        assert abs(spd_h - spd_pa) / spd_h < 0.03, f"PA invariance failed on {name}: {spd_h} vs {spd_pa}"
        print(f"\n  {name} | Nd={mm['Nd_cm3']:.1f} cm^-3, LWC={mm['LWC_g']:.3f} g/m^3, r_bar={mm['r_bar']:.2f}, d={mm['d']:.3f}, r_MVR={mm['r_mvr']:.2f} um")
        print(f"    Grav={tg/60:.1f}m (t_n25={og['t_n25']/60:.1f}m) | Br+0.01={tbr01/60:.1f}m ({tg/tbr01:.3f}x; fix-MVD {tg/tbr01_mvd:.3f}x) | "
              f"Br+0.05={tbr05/60:.1f}m ({tg/tbr05:.2f}x){br_extra} | Br+0.10={tbr10/60:.1f}m ({tg/tbr10:.2f}x)")
        print(f"    PE25(1e-3/1e-2)={tpe3/60:.1f}m ({tg/tpe3:.2f}x) / {tpe2/60:.1f}m ({tg/tpe2:.2f}x) | PA(e={e_pa}): {tpg/60:.1f}->{tpt/60:.1f}m ({spd_pa:.2f}x vs Hall {spd_h:.2f}x)")
        parts = []
        n25_parts = []
        for eps in eps_list:
            of = solve_sce(N0, eps, 'hall_ayala_full')
            ogeo = solve_sce(N0, eps, 'hall_ayala_geom')
            parts.append(f"e={eps:g}: {of['t_10pct']/60:.1f}m ({tg/of['t_10pct']:.2f}x / Geom {tg/ogeo['t_10pct']:.2f}x)")
            if og['t_n25'] > 0:
                n25_parts.append(f"e={eps:g}: {of['t_n25']/60:.1f}m ({og['t_n25']/of['t_n25']:.2f}x)")
        print("    Sweep: " + " | ".join(parts))
        if n25_parts:
            print("    t_n25: " + " | ".join(n25_parts))

    # 8.1 Right-tail truncation broadening diagnostic on CARRIBA-24 (enforcing r <= 23 um & exact LWC on broadened DSDs)
    tg_tr = solve_sce(N_c24_tr, 0.0, 'hall_grav')['t_10pct']
    tr_parts, s_rbar_tr, s_mvd_tr = [], [], []
    for dd_t in [0.01, 0.05, 0.10, 0.20, 0.30]:
        Nf_t = init_gamma_radius_dsd(r_m, x_kg, rb_c24, 0.16 + dd_t, lwc_c24 * 1e-3, r_max_um=23.0)
        Nm_t, _, _ = gamma_from_rmvr_nd(r_m, x_kg, 13.5, 0.16 + dd_t, 80.0, r_max_um=23.0)
        mf_t, mm_t = dsd_moments(r_m, x_kg, Nf_t), dsd_moments(r_m, x_kg, Nm_t)
        # Verify exact LWC preservation on both truncated protocols and exact (r_MVR, N_d) on true fixed-MVD
        assert abs(mf_t['LWC_g'] - lwc_c24) / lwc_c24 < 1e-4
        assert abs(mm_t['LWC_g'] - lwc_c24) / lwc_c24 < 1e-4
        assert abs(mm_t['Nd_cm3'] - 80.0) < 0.05 and abs(mm_t['r_mvr'] - 13.5) < 0.01
        tf_t = solve_sce(Nf_t, 0.0, 'hall_grav')['t_10pct']
        tm_t = solve_sce(Nm_t, 0.0, 'hall_grav')['t_10pct']
        sr_t, sm_t = tg_tr / tf_t, tg_tr / tm_t
        s_rbar_tr.append(sr_t); s_mvd_tr.append(sm_t)
        tr_parts.append(f"+{dd_t:.2f}: {sr_t:.3f}x (MVD {sm_t:.3f}x)")
        if dd_t == 0.05:
            assert 1.24 < sr_t < 1.30 and 1.20 < sm_t < 1.25
        if dd_t == 0.10:
            assert 1.40 < sr_t < 1.48 and 1.35 < sm_t < 1.41
        if dd_t == 0.30:
            assert sr_t < 1.68 and sm_t < 1.65  # Hard-capped right tail saturates strictly below eps=150 (1.82x)!
    assert all(s_rbar_tr[i] < s_rbar_tr[i + 1] for i in range(len(s_rbar_tr) - 1))
    assert all(s_mvd_tr[i] < s_mvd_tr[i + 1] for i in range(len(s_mvd_tr) - 1))
    print("\n  CARRIBA-24 right-tail truncation broadening (enforcing r<=23 um, exact LWC): " + " | ".join(tr_parts))

    # 8.2 Exact ODE-verified break-even Gamma broadening Delta d_eq (Round-2 Request 3)
    print("\n  [8.2] Exact ODE-Verified Break-Even Broadening Delta d_eq (Fixed (r_bar, LWC) & Fixed (d_MVD, N_d)):")

    def solve_breakeven_suite(N_base, rb, d0, lwc_g, eps_list, t_max=50000.0):
        mm = dsd_moments(r_m, x_kg, N_base)
        tg = solve_sce(N_base, 0.0, 'hall_grav', t_max=t_max)['t_10pct']
        # Collect turbulent targets (Full and Geom)
        t_targets = {}
        for eps in eps_list:
            t_f = solve_sce(N_base, eps, 'hall_ayala_full', t_max=t_max)['t_10pct']
            t_g = solve_sce(N_base, eps, 'hall_ayala_geom', t_max=t_max)['t_10pct']
            t_targets[eps] = (t_f, t_g)
        t_min_need = min(min(v) for v in t_targets.values())
        dd_cand = [0.0, 0.005, 0.01, 0.02, 0.04, 0.07, 0.10, 0.14, 0.19, 0.25, 0.32]

        def eval_mode(mode):
            def t_of_dd(dd):
                if dd <= 0.0:
                    return tg
                if mode == 'fix_rbar':
                    Nd = init_gamma_radius_dsd(r_m, x_kg, rb, d0 + dd, lwc_g * 1e-3)
                else:
                    Nd = gamma_from_rmvr_nd(r_m, x_kg, mm['r_mvr'], d0 + dd, mm['Nd_cm3'])[0]
                return solve_sce(Nd, 0.0, 'hall_grav', t_max=t_max)['t_10pct']

            dd_pts, t_pts = [0.0], [tg]
            for dd in dd_cand[1:]:
                tv = t_of_dd(dd)
                if np.isnan(tv) or tv >= t_pts[-1]:
                    break
                dd_pts.append(dd)
                t_pts.append(tv)
                if tv < 0.92 * t_min_need or tv <= 0.0:
                    break
            pchip_inv = PchipInterpolator(np.array(t_pts[::-1]), np.array(dd_pts[::-1]))
            out = {}
            for eps in eps_list:
                res_pair = []
                for tgt in t_targets[eps]:
                    dd_est = float(pchip_inv(tgt))
                    t_chk = t_of_dd(dd_est)
                    if abs(t_chk - tgt) / tgt > 5e-4:
                        # Tight-bracket Brent polish using nearest bracketing points
                        lo, hi = dd_est, dd_est
                        if t_chk > tgt:
                            hi = min(dd_est + 0.004, dd_pts[-1])
                            while t_of_dd(hi) > tgt and hi < dd_pts[-1]:
                                hi = min(hi + 0.008, dd_pts[-1])
                        else:
                            lo = max(dd_est - 0.004, 0.0)
                            while t_of_dd(lo) < tgt and lo > 0.0:
                                lo = max(lo - 0.008, 0.0)
                        dd_est = float(brentq(lambda x: t_of_dd(x) - tgt, lo, hi, xtol=1e-5, rtol=1e-4))
                        t_chk = t_of_dd(dd_est)
                    assert abs(t_chk - tgt) / tgt < 2e-3, f"dd_eq verify failed: {t_chk} vs {tgt}"
                    res_pair.append(dd_est)
                out[eps] = tuple(res_pair)
            return out

        return tg, t_targets, eval_mode('fix_rbar'), eval_mode('fix_mvd')

    N_nar_core = init_gamma_radius_dsd(r_m, x_kg, 12.0, 0.03, 1.0e-3)
    N_cbase = init_gamma_radius_dsd(r_m, x_kg, 10.0, 0.05, 1.0e-3)
    eps95_c24 = 30.0 * math.exp(1.40 * 1.6449 - 0.5 * 1.40**2)  # 112.6 cm^2/s^3
    dd_eq_cases = [
        ("POST TO10 (8.5, d=0.14)",        N_to10,    8.5,      0.14, 0.36,       [3.6, 5.8, 17.0, 30.0]),
        ("POST TO13 (12.5, d=0.22)",       N_to13,   12.5,      0.22, 0.40,       [5.6, 8.5, 13.0, 30.0]),
        ("CARRIBA-24 (Table2, d=0.16)",    N_c24,    rb_c24,    0.16, lwc_c24,    [30.0, 100.0, eps95_c24, 150.0]),
        ("CARRIBA-24 (Narrow, d=0.12)",    N_c24_nar,rb_c24_nar,0.12, lwc_c24,    [30.0, 100.0, 150.0]),
        ("CARRIBA-24 (reff~12, d=0.16)",   N_c24_reff,rb_c24_reff,0.16,lwc_c24_reff,[30.0, 100.0, 150.0]),
        ("CARRIBA-22 (Table2 post, 0.22)", N_c22_t2, rb_c22_t2, 0.22, lwc_c22_t2, [20.0, 100.0]),
        ("CARRIBA-22 (Pre-driz, d=0.22)",  N_c22_pre,15.0,      0.22, 0.80,       [20.0, 100.0]),
        ("CAMP2Ex mid (13, d=0.12, ASSM)", N_camp,   13.0,      0.12, 2.00,       [6.1, 23.0, 30.0, 100.0, 200.0, 400.0]),
        ("Narrow core (12, d=0.03, ASSM)", N_nar_core,12.0,     0.03, 1.00,       [6.1, 23.0, 30.0, 100.0, 200.0, 400.0]),
        ("Cloud-base (10, d=0.05, ASSM)",  N_cbase,  10.0,      0.05, 1.00,       [6.1, 23.0, 30.0, 100.0, 200.0, 400.0]),
    ]
    for lbl, N_b, rb, d0, lwc_g, elist in dd_eq_cases:
        tg_b, tt_map, d_rb, d_mv = solve_breakeven_suite(N_b, rb, d0, lwc_g, elist)
        print(f"    -- {lbl} (Grav={tg_b/60:.2f}m) --")
        for eps in elist:
            tf_e, tg_e = tt_map[eps]
            rf_f, rf_g = d_rb[eps]
            mv_f, mv_g = d_mv[eps]
            print(f"      eps={eps:5.1f} | S={tg_b/tf_e:.3f}x (Geom {tg_b/tg_e:.3f}x) | "
                  f"dd_eq[r_bar]={rf_f:.4f} (Geom {rf_g:.4f}) | dd_eq[MVD,Nd]={mv_f:.4f} (Geom {mv_g:.4f})")
            if "POST TO10" in lbl and abs(eps - 3.6) < 0.1:
                assert 0.004 < rf_f < 0.006 and 0.0045 < mv_f < 0.0065
            if "POST TO13" in lbl and abs(eps - 8.5) < 0.1:
                assert 0.008 < rf_f < 0.010 and 0.0095 < mv_f < 0.0115
            if "CARRIBA-24 (Table2" in lbl and abs(eps - 30.0) < 0.1:
                assert 0.022 < rf_f < 0.026 and 0.026 < mv_f < 0.030

    # Check LWC speedup invariance & Re_lambda sensitivity on POST TO10/TO13 (Jen-La Plante Table 2 TKE)
    tg_pvm = solve_sce(N_to10_pvm, 0.0)['t_10pct']
    t36_pvm = solve_sce(N_to10_pvm, 3.6)['t_10pct']
    t36_std = solve_sce(N_to10, 3.6)['t_10pct']
    t36_rl3840 = solve_sce(N_to10, 3.6, 'hall_ayala_full', rlam=3840.0)['t_10pct']
    tg_to10 = solve_sce(N_to10, 0.0)['t_10pct']
    print(f"\n  POST TO10 LWC/Re_lambda checks: LWC=0.45 -> Grav={tg_pvm/60:.1f}m, e=3.6 speedup={tg_pvm/t36_pvm:.4f}x vs LWC=0.36 ({tg_to10/t36_std:.4f}x); "
          f"Table-2 TKE Re_lam=3840 -> {tg_to10/t36_rl3840:.4f}x")
    assert abs(tg_pvm / t36_pvm - tg_to10 / t36_std) < 1e-4
    assert abs(tg_to10 / t36_rl3840 - tg_to10 / t36_std) < 0.015
    print("  PASS: All benchmarks, broadening comparators, exact break-even dd_eq & PA invariance (<3%) verified.")

    # -------------------------------------------------------------------------
    # CHECK 9: Dominance Boundaries, Intermittency, GCCN Lag & 1-to-1 MC
    # -------------------------------------------------------------------------
    print("\n[CHECK 9] Conditional Dominance Thresholds, Intermittency, GCCN Lag & 1-to-1 MC")
    def t10_e(N0, e, kt='hall_ayala_full'):
        return solve_sce(N0, e, kt)['t_10pct']
    def eps_thresh(N0, tgt, kt='hall_ayala_full'):
        if tgt >= t10_e(N0, 0.0, kt): return 0.0
        if t10_e(N0, 0.1, kt) <= tgt: return 0.1
        return float(brentq(lambda e: t10_e(N0, e, kt) - tgt, 0.1, 600.0, xtol=0.5, rtol=1e-2))

    dom_states = [
        ("POST TO10 (8.5, d=0.14, 0.36)",      8.5,      0.14, 0.36),
        ("POST TO13 (12.5, d=0.22, 0.40)",    12.5,      0.22, 0.40),
        ("CARRIBA-24 (13.17, d=0.16, 0.824)", rb_c24,    0.16, lwc_c24),
        ("CARRIBA-24 nar (13.31, d=0.12)",    rb_c24_nar,0.12, lwc_c24),
        ("Narrow core (12.0, d=0.05, 1.00)",  12.0,      0.05, 1.00),
        ("CAMP2Ex mid (13.0, d=0.12, 2.00)",  13.0,      0.12, 2.00),
    ]
    for lbl, rb, d, lwc_g in dom_states:
        N0 = init_gamma_radius_dsd(r_m, x_kg, rb, d, lwc_g * 1e-3)
        tg = sce_hg.solve(N0, 45000.0)['t_10pct']
        e15_f = eps_thresh(N0, tg / 1.5, 'hall_ayala_full')
        e15_c = eps_thresh(N0, tg / 1.5, 'hall_ayala_cap')
        e15_g = eps_thresh(N0, tg / 1.5, 'hall_ayala_geom')
        tbr05 = sce_hg.solve(init_gamma_radius_dsd(r_m, x_kg, rb, d + 0.05, lwc_g * 1e-3), 45000.0)['t_10pct']
        ebr_f = eps_thresh(N0, tbr05, 'hall_ayala_full')
        ebr_g = eps_thresh(N0, tbr05, 'hall_ayala_geom')
        N_pe = N0.copy(); N_pe[k25] += 1.0e3
        epe_f = eps_thresh(N0, sce_hg.solve(N_pe, 45000.0)['t_10pct'], 'hall_ayala_full')
        print(f"  {lbl:34s}: e1.5(Full/Cap/Geom)={e15_f:5.1f}/{e15_c:5.1f}/{e15_g:5.1f} | "
              f"e>Br+0.05(Full/Geom)={ebr_f:5.1f}/{ebr_g:5.1f} | e>PE={epe_f:5.1f} cm^2/s^3")
        assert 65.0 < e15_f < 100.0 and 100.0 < e15_g < 190.0

    # Kolmogorov log-normal intermittency (sig=1.40) on revised CARRIBA-24 & POST-TO13
    gh_x, gh_w = roots_hermite(15)
    z_n, w_n = np.sqrt(2.0) * gh_x, gh_w / np.sqrt(np.pi)
    sig = 1.40
    for tag, N_in, eps_bar in [
        ("Cu-CARRIBA-24 (eps_bar=30.0)", N_c24,  30.0),
        ("Sc-POST-TO13  (eps_bar= 5.6)", N_to13,  5.6),
        ("Sc-POST-TO13  (eps_bar= 8.5)", N_to13,  8.5),
    ]:
        tg_in = sce_hg.solve(N_in, 15000.0)['t_10pct']
        t_const = t10_e(N_in, eps_bar)
        K_avg = sum(wj * collection_kernel_matrix(r_m, float(eps_bar * np.exp(sig * zj - 0.5 * sig**2)), 'hall_ayala_full')
                    for wj, zj in zip(w_n, z_n))
        t_mix = FixedPivotSCE(r_m, x_kg, K_avg).solve(N_in, 15000.0)['t_10pct']
        eps_95 = eps_bar * np.exp(sig * 1.6449 - 0.5 * sig**2)
        t_p95 = t10_e(N_in, eps_95)
        print(f"  Intermittency {tag} (sig=1.40): const={t_const/60:.1f}m ({tg_in/t_const:.2f}x), "
              f"well-mixed <K>={t_mix/60:.1f}m (ratio={t_const/t_mix:.3f}), p95(eps={eps_95:.1f})={t_p95/60:.1f}m ({tg_in/t_p95:.2f}x)")
        assert t_const / t_mix <= 1.005

    # GCCN kinetic lag (full Kelvin + Kohler + Beard-Pruppacher ventilation)
    t005, G_c, req95 = gccn_kinetic_growth_time(1.0, 0.0005, 25.0)
    t010, _, _ = gccn_kinetic_growth_time(1.0, 0.0010, 25.0)
    t025, _, _ = gccn_kinetic_growth_time(1.0, 0.0025, 25.0)
    print(f"  GCCN lag (r_dry=1 um NaCl, r_eq95={req95:.2f} um -> 25 um, G_cond={G_c:.2e}): "
          f"S=0.05% -> {t005/60:.1f}m, S=0.10% -> {t010/60:.1f}m (>25m per PNAS 2024), S=0.25% -> {t025/60:.1f}m")
    assert t005 / 60.0 > 45.0 and t010 / 60.0 > 25.0 and t025 / 60.0 > 12.0

    # 1-to-1 Stochastic MC (n=12,000, 8 realizations, dt=1.5s) at BOTH mean eps and assumed high-eps pockets
    mc_cases = [
        ("Sc-POST-TO13 (e=8.5 CTMSL)",   12.5,   0.22, 0.40,    8.5),
        ("Cu-CARRIBA-24 (e=30 mean)",    rb_c24, 0.16, lwc_c24, 30.0),
        ("Cu-CARRIBA-24 (e=150 pocket)", rb_c24, 0.16, lwc_c24, 150.0),
        ("Cong-CAMP2Ex (e=23 mean)",     13.0,   0.12, 2.00,    23.0),
        ("Cong-CAMP2Ex (e=200 core)",    13.0,   0.12, 2.00,    200.0),
    ]
    grav_mc_cache = {}
    for label, rb, d0, lwc_g, eps in mc_cases:
        K_lu_t = FastKernelLookup(eps, 'hall_ayala_full')
        nu_g = 1.0 / (d0 * d0)
        g_key = (rb, d0, lwc_g)
        if g_key not in grav_mc_cache:
            g10_c, g40_c, rs_list = [], [], []
            for s in range(8):
                rs = np.random.default_rng(500 + s).gamma(nu_g, (rb * 1e-6) / nu_g, size=12000)
                vs = float(np.sum((4.0 / 3.0) * np.pi * RHO_W * rs**3)) / (lwc_g * 1e-3)
                og = run_sdm_box_1to1(rs, vs, K_lu_g, dt=1.5, t_max=4500.0, seed=600 + s)
                assert og['mass_rel_err'] < 1e-13
                g10_c.append(og['t10pct']); g40_c.append(og['t40'])
                rs_list.append((rs, vs))
            grav_mc_cache[g_key] = (g10_c, g40_c, rs_list)
        g10, g40, rs_list = grav_mc_cache[g_key]
        t10, t40 = [], []
        for s, (rs, vs) in enumerate(rs_list):
            ot = run_sdm_box_1to1(rs, vs, K_lu_t, dt=1.5, t_max=4500.0, seed=700 + s)
            assert ot['mass_rel_err'] < 1e-13
            t10.append(ot['t10pct']); t40.append(ot['t40'])
        spd10 = float(np.nanmean(g10) / np.nanmean(t10))
        spd40 = float(np.nanmean(g40) / np.nanmean(t40))
        print(f"  1-to-1 MC {label:28s}: t_10%={np.nanmean(g10):.0f}->{np.nanmean(t10):.0f}s ({spd10:.2f}x), "
              f"t_40={np.nanmean(g40):.0f}->{np.nanmean(t40):.0f}s ({spd40:.2f}x)")
        if "e=8.5" in label:
            assert 0.95 < spd10 < 1.18
        elif "e=30 mean" in label or "e=23 mean" in label:
            assert 1.05 < spd10 < 1.35
        elif "e=150 pocket" in label:
            assert spd10 > 1.70
        elif "e=200 core" in label:
            assert spd10 > 2.00

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL PC-001171 VERIFICATION CHECKS PASSED in {elapsed:.2f} s!")
    print("=" * 78)


if __name__ == '__main__':
    main()
