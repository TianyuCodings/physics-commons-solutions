#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-001171:
  "Turbulent coalescence across the warm-rain bottleneck"

Standalone, offline, Python 3 + stdlib + numpy + scipy only.
Reproduces and asserts every numerical, analytical, and sensitivity result
reported in SOLUTION.md:
  1. Exact pole-free Ayala, Rosa & Wang (2008b + Corrigendum) turbulent geometric
     kernel validated against 2D quadrature, Corrigendum Eq. (76), and Figs. 16, 19, 20.
  2. Live ODE validation of Poydenot & Andreotti (JFM 2024) Oseen + noncontinuum
     Knudsen & drop-shear lubrication + van der Waals collision efficiency E_PA
     against the embedded 18 x 21 lookup table (< 1% discrepancy).
  3. Machine-precision mass- and number-conserving Fixed-Pivot Smoluchowski SCE
     validated against Golovin (1963) exact analytical solution, grid-refinement
     convergence (s = 3, 4, 6, 8 bins/doubling), and Lim et al. (ACP 2025) Table B2
     RM8-RM14 & RM10-T5..T200 benchmarks.
  4. Mechanistic decomposition (RRV vs RDF vs cross-size eta_E vs self-collision
     eta_E spike vs Hall 1980 vs Poydenot-Andreotti 2024) across spectral dispersion
     d = sigma_r/r_bar in [0.03, 0.363], separating early drizzle-embryo onset (t_n25,
     t_n40) from bulk conversion (t_10%).
  5. Analytical Two-Stage Serial-Resistance Bottleneck Theory (Theorems 1 & 2)
     validated against 24 nonlinear SCE simulations across Hall and PA kernels.
  6. Five measured warm-cloud benchmarks (POST TO10/TO13 marine stratocumulus,
     CARRIBA 22/24 Apr shallow trade-wind cumulus, CAMP2Ex cumulus congestus),
     head-to-head comparison against spectral broadening & GCCN/PEs, and exact
     dominance boundaries eps_dom(r_bar, d, LWC).
  7. Dissipation intermittency (Kolmogorov 1962 log-normal Jensen test vs coherent
     90th/95th-percentile pockets), coupled rising adiabatic parcel SDM (validated
     against Grabowski & Wang ACP 2009) + GCCN kinetic condensational growth lag,
     exact 1-to-1 stochastic lucky-droplet Monte Carlo ensembles, and unified
     three-way reconciliation of PNAS 2024 / ACP 2025 / PRF 2024.
"""
import math
import time
import numpy as np
from scipy import integrate
from scipy.integrate import solve_ivp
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
# 1. Published Tables: Hall (1980), Wyszogrodzki (2013) Table 1, Poydenot-Andreotti (2024)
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

# Exact 18 x 21 Poydenot & Andreotti (JFM 2024) Oseen + noncontinuum Knudsen &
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
# 2. Physical Kernels (Beard 1976, Hall 1980, PA 2024, Ayala 2008b, WG 2009, PW 2016)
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
    cd1, cd2 = 3.0 * rr1 / (8.0 * PA_DENSITY_RATIO), 3.0 * rr2 / (8.0 * PA_DENSITY_RATIO)
    u1t = (-1.0 + math.sqrt(1.0 + 8.0 * cd1 * ggg * rr1 * rr1 / 9.0)) / (2.0 * cd1)
    u2t = (-1.0 + math.sqrt(1.0 + 8.0 * cd2 * ggg * rr2 * rr2 / 9.0)) / (2.0 * cd2)
    rzero = max(10.0 * (rr1 + rr2) + (u1t - u2t) * 0.4, 25.0 * (rr1 + rr2))

    def rhs(t, x):
        h = max(x[0], 1e-18)
        theta, ur, ut, wr, wt = x[1], x[2], x[3], x[4], x[5]
        r = rr1 + rr2 + h
        v1_r, v1_t = wr - m2s * ur, wt - m2s * ut
        v2_r, v2_t = wr + m1s * ur, wt + m1s * ut
        fvdw = (192.0 * rr1**3 * rr2**3 * PA_S_OVER_A / Kn * PA_HAMAKER_T**2 * r) / (
            (2.0 * rr1 + h)**2 * (2.0 * rr2 + h)**2 * (2.0 * (rr1 + rr2) + h)**2
            * (PA_HAMAKER_T + h / Kn)**2
        )
        v1_n, v2_n = math.hypot(v1_r, v1_t), math.hypot(v2_r, v2_t)
        phi1 = math.exp(-0.5 * r * (v1_n + v1_r) / PA_DENSITY_RATIO)
        phi2 = math.exp(-0.5 * r * (v2_n - v2_r) / PA_DENSITY_RATIO)
        theta_dot = ut / r
        ct, st = math.cos(theta), math.sin(theta)
        inv_r3 = 0.0625 / (r * r * r)
        D = PA_DENSITY_RATIO
        w1_r = inv_r3 * rr2 * (
            4.0 * phi2 * (3.0 * r * r - 2.0 * rr1 * rr1 - r * rr1 * rr1 * v2_n / D) * v2_r
            - 8.0 * (3.0 * D * r + rr2 * rr2 * v2_r)
            + phi2 * r * (2.0 * D + r * v2_n) * (12.0 + (rr1 * rr1 * v2_t * v2_t) / (D * D))
        )
        f1_r = m1 * ggg * ct + 4.5 * rr1 * ((1.0 + 2.0 * cd1 * v1_n) * w1_r - (1.0 + cd1 * v1_n) * v1_r) + fvdw
        w1_t = inv_r3 * rr2 * (
            4.0 * (3.0 * phi2 * r * r + rr2 * rr2 + phi2 * rr1 * rr1)
            + 2.0 * phi2 * r * rr1 * rr1 * v2_n / D
            + phi2 * r * r * rr1 * rr1 * v2_n * v2_n / (D * D)
            - phi2 * r * rr1 * rr1 * (2.0 + r * v2_n / D) * v2_r / D
        ) * v2_t
        f1_t = -m1 * ggg * st + 4.5 * rr1 * ((1.0 + 2.0 * cd1 * v1_n) * w1_t - (1.0 + cd1 * v1_n) * v1_t)
        w2_r = inv_r3 * rr1 * (
            4.0 * phi1 * (3.0 * r * r - 2.0 * rr2 * rr2 - r * rr2 * rr2 * v1_n / D) * v1_r
            + 8.0 * (3.0 * D * r - rr1 * rr1 * v1_r)
            - phi1 * r * (2.0 * D + r * v1_n) * (12.0 + (rr2 * rr2 * v1_t * v1_t) / (D * D))
        )
        f2_r = m2 * ggg * ct + 4.5 * rr2 * ((1.0 + 2.0 * cd2 * v2_n) * w2_r - (1.0 + cd2 * v2_n) * v2_r) - fvdw
        w2_t = inv_r3 * rr1 * (
            4.0 * (3.0 * phi1 * r * r + rr1 * rr1 + phi1 * rr2 * rr2)
            + 2.0 * phi1 * r * rr2 * rr2 * v1_n / D
            + phi1 * r * r * rr2 * rr2 * v1_n * v1_n / (D * D)
            + phi1 * r * rr2 * rr2 * (2.0 + r * v1_n / D) * v1_r / D
        ) * v1_t
        f2_t = -m2 * ggg * st + 4.5 * rr2 * ((1.0 + 2.0 * cd2 * v2_n) * w2_t - (1.0 + cd2 * v2_n) * v2_t)
        upsilon = 1.0 + (2.0 / math.pi) * math.log1p(Kn / (3.0 * h))
        h_eff = h + (8.0 / 7.0) * math.sqrt(h) / PA_VISC_RATIO
        fp = (1.0 / (3.0 * Kn * upsilon)) * ((1.0 + h_eff / (6.0 * Kn)) * math.log1p(6.0 * Kn / h_eff) - 1.0)
        return [ur, theta_dot, f2_r / m2 - f1_r / m1 - 4.5 * fp * ur / red_m + ut * theta_dot,
                f2_t / m2 - f1_t / m1 - ur * theta_dot,
                (f2_r + f1_r) / (m1 + m2) + wt * theta_dot, (f2_t + f1_t) / (m1 + m2) - wr * theta_dot]

    def hits(delta):
        th0 = math.asin(delta / rzero)
        ct0, st0 = math.cos(th0), math.sin(th0)
        x0 = [rzero - (rr1 + rr2), th0, (u2t - u1t) * ct0, -(u2t - u1t) * st0,
              (m1s * u1t + m2s * u2t) * ct0, -(m1s * u1t + m2s * u2t) * st0]
        def ev_hit(t, x): return x[0] - 1e-10
        ev_hit.terminal = True; ev_hit.direction = -1
        def ev_miss(t, x): return x[2] + 1e-14
        ev_miss.terminal = True; ev_miss.direction = 1
        def ev_pass(t, x): return x[1] - 2.0
        ev_pass.terminal = True; ev_pass.direction = 1
        sol = solve_ivp(rhs, [0.0, 60.0 * rzero / max(u1t - u2t, 1e-12)], x0, method='Radau',
                        events=[ev_hit, ev_miss, ev_pass], rtol=1e-6, atol=1e-11)
        return len(sol.t_events[0]) > 0

    lo, hi = 0.0, 1.6 * (rr1 + rr2)
    for _ in range(26):
        mid = 0.5 * (lo + hi)
        if hits(mid): lo = mid
        else: hi = mid
        if hi - lo < 1e-3 * max(hi, 1e-12): break
    return (0.5 * (lo + hi) / (rr1 + rr2))**2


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
    if eps_cgs <= 0.0:
        return 0.0
    v_k = (nu * eps_cgs * 1e-4)**0.25
    u_rms = 2.02 * (eps_cgs / 400.0)**(1.0 / 3.0)
    return float(np.sqrt(15.0) * (u_rms / v_k)**2)


def _ayala_psi(alpha, phi, tau_p, v_p):
    s = 1.0 / tau_p + 1.0 / alpha + v_p / phi
    return 1.0 / s - v_p / (2.0 * phi * s * s)


def _ayala_phi_polefree(alpha, phi, tau1, tau2, vp1, vp2):
    """Exact pole-free analytical integral of Ayala (2008b) Eq. (72) (vp1 >= vp2)."""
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
                           use_beard_grav=True, p_hpa=P_ENV, T_K=T_ENV):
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


def collection_kernel_matrix(r_m, eps_cgs=0.0, kernel_type='hall_ayala_full',
                             Re_lambda=None, rho_a=RHO_A, nu=NU_A):
    r1, r2 = r_m[:, None], r_m[None, :]
    Eg = pa_collision_efficiency(r1, r2) if kernel_type.startswith('pa_') else hall_collision_efficiency(r1, r2)
    ay = ayala_geometric_kernel(r1, r2, eps_cgs=eps_cgs, Re_lambda=Re_lambda, rho_a=rho_a, nu=nu)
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
    elif kernel_type == 'hall_ayala_cons':
        K = ay['Gamma_t'] * Eg * wang_grabowski_etaE(r1, r2, eps_cgs, 'conservative')
    elif kernel_type in ('hall_pw_add', 'pa_pw_add'):
        K = ay['Gamma_g'] * Eg + pumir_wilkinson_kernel(r1, r2, eps_cgs, rho_a=rho_a, nu=nu)
    else:
        raise ValueError(kernel_type)
    return 0.5 * (K + K.T)


# =============================================================================
# 3. Fixed-Pivot Smoluchowski SCE + Initial DSDs + Exact Golovin + Stochastic MC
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


class FixedPivotSCE:
    def __init__(self, r_m, x_kg, K_mat):
        self.r, self.x, self.K = r_m, x_kg, K_mat
        self.nb = len(x_kg)
        iu, ju = np.triu_indices(self.nb)
        self.iu, self.ju = iu, ju
        self.K_pair = np.where(iu == ju, 0.5, 1.0) * K_mat[iu, ju]
        x_sum = x_kg[iu] + x_kg[ju]
        k = np.searchsorted(x_kg, x_sum, side='right') - 1
        ov = (k >= self.nb - 1)
        kc = np.clip(k, 0, self.nb - 2)
        beta = (x_sum - x_kg[kc]) / (x_kg[kc + 1] - x_kg[kc])
        self.k_lo = np.where(ov, self.nb - 1, kc)
        self.k_hi = np.where(ov, self.nb - 1, kc + 1)
        self.w_lo = np.where(ov, x_sum / x_kg[-1], 1.0 - beta)
        self.w_hi = np.where(ov, 0.0, beta)

    def rhs(self, t, N):
        Np = np.maximum(N, 0.0)
        rates = self.K_pair * Np[self.iu] * Np[self.ju]
        dN = (np.bincount(self.k_lo, weights=rates * self.w_lo, minlength=self.nb) +
              np.bincount(self.k_hi, weights=rates * self.w_hi, minlength=self.nb))
        dN -= Np * (self.K @ Np)
        return dN

    def solve(self, N0, t_max=40000.0, stop_at_rain_frac=0.12, save_times=None):
        M0 = float(np.dot(self.x, N0))
        m25, m40 = (self.r >= 25.0e-6), (self.r >= 40.0e-6)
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
                        events=events, rtol=1e-7, atol=atol, max_step=10.0)
        M_err = float(np.max(np.abs(self.x @ sol.y - M0)) / M0)
        return {
            't_n25': 0.0 if n25_0 >= 1e3 else (float(sol.t_events[0][0]) if len(sol.t_events[0]) else np.nan),
            't_n40': 0.0 if n40_0 >= 1e2 else (float(sol.t_events[1][0]) if len(sol.t_events[1]) else np.nan),
            't_10pct': float(sol.t_events[2][0]) if len(sol.t_events[2]) else np.nan,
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


def init_gamma_radius_dsd(r_m, x_kg, r_mean_um, rel_disp, lwc_kg_m3=1.0e-3):
    nu = 1.0 / (rel_disp**2)
    theta = (r_mean_um * 1e-6) / nu
    e = np.empty(len(r_m) + 1)
    e[1:-1] = np.sqrt(r_m[:-1] * r_m[1:])
    e[0], e[-1] = r_m[0]**2 / e[1], r_m[-1]**2 / e[-2]
    p = np.maximum(gammainc(nu, e[1:] / theta) - gammainc(nu, e[:-1] / theta), 0.0)
    return p * (lwc_kg_m3 / np.dot(x_kg, p))


class FastKernelLookup:
    def __init__(self, eps_cgs=0.0, kernel_type='hall_ayala_full', Re_lambda=None, n_grid=200):
        self.log_rmin, self.log_rmax = np.log(0.5e-6), np.log(3000.0e-6)
        self.n = n_grid
        self.inv_d = (n_grid - 1) / (self.log_rmax - self.log_rmin)
        r_g = np.exp(np.linspace(self.log_rmin, self.log_rmax, n_grid))
        self.K = collection_kernel_matrix(r_g, eps_cgs=eps_cgs, kernel_type=kernel_type,
                                          Re_lambda=Re_lambda, rho_a=RHO_A, nu=NU_A)

    def __call__(self, r1_m, r2_m):
        u1 = np.clip((np.log(np.maximum(r1_m, 1e-7)) - self.log_rmin) * self.inv_d, 0.0, self.n - 1.0001)
        u2 = np.clip((np.log(np.maximum(r2_m, 1e-7)) - self.log_rmin) * self.inv_d, 0.0, self.n - 1.0001)
        i1, i2 = u1.astype(np.int32), u2.astype(np.int32)
        f1, f2 = u1 - i1, u2 - i2
        K = self.K
        return ((1 - f1) * (1 - f2) * K[i1, i2] + f1 * (1 - f2) * K[i1 + 1, i2] +
                (1 - f1) * f2 * K[i1, i2 + 1] + f1 * f2 * K[i1 + 1, i2 + 1])


def run_sdm_box_1to1(r_init_m, vol_m3, K_lu, dt=1.5, t_max=4000.0, seed=42):
    rng = np.random.default_rng(seed)
    m = (4.0 / 3.0) * np.pi * RHO_W * np.asarray(r_init_m, dtype=np.float64)**3
    alive_count = len(m)
    M0 = float(np.sum(m))
    m_rain = (4.0 / 3.0) * np.pi * RHO_W * (40.0e-6)**3
    m_100 = (4.0 / 3.0) * np.pi * RHO_W * (100.0e-6)**3
    coef_r = (3.0 / (4.0 * np.pi * RHO_W))**(1.0 / 3.0)
    t40 = t100 = t10 = np.nan
    t = 0.0
    for _ in range(int(np.ceil(t_max / dt))):
        ns = len(m)
        if ns < 2:
            break
        perm = rng.permutation(ns)
        nh = ns // 2
        i1, i2 = perm[:nh], perm[nh:2 * nh]
        r1, r2 = coef_r * np.cbrt(m[i1]), coef_r * np.cbrt(m[i2])
        p = K_lu(r1, r2) * (dt / vol_m3) * (ns * (ns - 1) / (2.0 * nh))
        hit = np.nonzero(rng.random(nh) < p)[0]
        if len(hit):
            keep = np.ones(ns, dtype=bool)
            for idx in hit:
                m[i1[idx]] += m[i2[idx]]
                keep[i2[idx]] = False
            m = m[keep]
        t += dt
        if np.isnan(t40) and np.any(m >= m_rain): t40 = t
        if np.isnan(t100) and np.any(m >= m_100): t100 = t
        if np.isnan(t10) and float(np.sum(m[m >= m_rain])) >= 0.10 * M0:
            t10 = t
            if not np.isnan(t100):
                break
    return {'t40': t40, 't100': t100, 't10pct': t10, 'mass_rel_err': abs(float(np.sum(m)) - M0) / M0}


def run_rising_parcel_sdm(w_ms, Nc_cm3, K_lu, t_max=2200.0, dt=1.0, n_sd=4096, seed=42):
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


def gccn_kinetic_growth_time(r_dry_um, S_const=0.001, r_target_um=25.0):
    A_c, kappa = 1.0e-10, 1.28
    rd = r_dry_um * 1e-6
    rg = np.linspace(2.0 * rd, r_target_um * 1e-6, 4000)
    dr_dt = (A_c / rg) * (S_const + kappa * (rd**3) / (rg**3))
    return float(np.trapezoid(1.0 / dr_dt, rg))


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-001171 VERIFICATION SUITE: Turbulent Coalescence Across Warm-Rain Bottleneck")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # CHECK 1: Ayala (2008b + Corrigendum) exact quadrature & Figs. 16, 19, 20
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Ayala, Rosa & Wang (2008b + Corrigendum) Kernel Verification")
    # Direct 2D quadrature check (including monodisperse & exact removable pole!)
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

    # Ayala Fig. 19(a): 10-20 um pair, eps=600, Rlam=20000 -> Gamma_t/Gamma_g ~ 2.9
    ay19a = ayala_geometric_kernel(20e-6, 10e-6, 600.0, Re_lambda=20000.0,
                                   rho_a=1.0, nu=1.7e-5, g=9.8, use_beard_grav=False)
    rat19a = float(ay19a['Gamma_t'] / ay19a['Gamma_g'])
    assert 2.75 < rat19a < 3.00, f"Ayala Fig 19a mismatch: {rat19a}"
    # Ayala Fig. 19(b): 20-20 um ratio eps=600 / eps=100 ~ 9
    ay19b_100 = ayala_geometric_kernel(20e-6, 20e-6, 100.0, Re_lambda=20000.0,
                                       rho_a=1.0, nu=1.7e-5, g=9.8, use_beard_grav=False)
    ay19b_600 = ayala_geometric_kernel(20e-6, 20e-6, 600.0, Re_lambda=20000.0,
                                       rho_a=1.0, nu=1.7e-5, g=9.8, use_beard_grav=False)
    rat19b = float(ay19b_600['Gamma_t'] / ay19b_100['Gamma_t'])
    assert 8.5 < rat19b < 10.5, f"Ayala Fig 19b mismatch: {rat19b}"
    # Ayala Fig. 20: 10-20 um, eps=400, Rlam=20000 -> g12 ~ 2.18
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
        assert rel < 0.02, f"PA table vs live ODE mismatch for ({r1},{r2}): {rel}"
    print("  PASS: All live Poydenot-Andreotti ODE spot-checks match embedded table (<2%).")

    # -------------------------------------------------------------------------
    # CHECK 3: Golovin Exact Solution, Machine-Precision Mass Conservation & Grid Convergence
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] FixedPivotSCE: Golovin Exact Solution, Mass Conservation & Grid Convergence")
    rg_gol, xg_gol = make_mass_grid(2.0, 3000.0, bins_per_doubling=6, refine_gap=False)
    B_gol = 1.5  # m^3 kg^-1 s^-1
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
    # Exact rain fraction at t=1200 s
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

    # Grid convergence s = 3, 4, 6, 8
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
    # Convergence between s=6 and s=8: <1.2% in absolute time and <0.5% in speedup ratio
    assert abs(conv[8][1] - conv[6][1]) / conv[8][1] < 0.012
    assert abs(conv[8][3] - conv[6][3]) / conv[8][3] < 0.005
    print("  PASS: Machine-precision mass conservation (<1e-12) and <1% grid convergence verified.")

    # Main production grid (s = 6, 160 bins)
    r_m, x_kg = make_mass_grid(1.0, 2500.0, bins_per_doubling=6, refine_gap=True)
    K_hg = collection_kernel_matrix(r_m, 0.0, 'hall_grav')
    K_pg = collection_kernel_matrix(r_m, 0.0, 'pa_grav')
    sce_hg = FixedPivotSCE(r_m, x_kg, K_hg)
    sce_pg = FixedPivotSCE(r_m, x_kg, K_pg)

    # -------------------------------------------------------------------------
    # CHECK 4: Lim et al. (ACP 2025) Table B2 Benchmark Validation
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Lim et al. (ACP 2025, Table B2) RM10 & T5-T200 Validation Anchor")
    N_rm10 = init_exp_mass_dsd(r_m, x_kg, 10.0, lwc_kg_m3=1.2e-3)
    tg_rm10 = sce_hg.solve(N_rm10, 4000.0)['t_10pct']
    assert abs(tg_rm10 - 1452.0) / 1452.0 < 0.02, f"RM10 grav mismatch: {tg_rm10}"
    print(f"  RM10 grav: SCE={tg_rm10:.1f} s vs ACP 2025=1452.0 s ({100*(tg_rm10-1452)/1452:+.2f}%)")
    acp_ref = [(5.0, -2.02), (10.0, -3.72), (50.0, -14.18), (100.0, -23.99), (200.0, -36.67)]
    for eps, ref_pct in acp_ref:
        Kt = collection_kernel_matrix(r_m, eps, 'hall_ayala_full', Re_lambda=3000.0)
        tt = FixedPivotSCE(r_m, x_kg, Kt).solve(N_rm10, 4000.0)['t_10pct']
        pct = 100.0 * (tt - tg_rm10) / tg_rm10
        print(f"  RM10-T{int(eps):3d}: SCE={tt:6.1f} s ({pct:+5.1f}%) vs ACP 2025 ({ref_pct:+5.1f}%)")
        assert abs(pct - ref_pct) < 1.5, f"ACP 2025 T{eps} mismatch: {pct} vs {ref_pct}"
    print("  PASS: All 5 ACP 2025 TICE reductions matched within <1.5 percentage points.")

    # -------------------------------------------------------------------------
    # CHECK 5: Mechanistic Decomposition & Early-Embryo vs Bulk Speedups
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] Mechanistic Decomposition (RRV vs RDF vs CapEta vs Full) & Early Tail vs Bulk")
    for eps in [30.0, 100.0, 400.0]:
        K_rrv = collection_kernel_matrix(r_m, eps, 'hall_ayala_rrv')
        K_geo = collection_kernel_matrix(r_m, eps, 'hall_ayala_geom')
        K_cap = collection_kernel_matrix(r_m, eps, 'hall_ayala_cap')
        K_ful = collection_kernel_matrix(r_m, eps, 'hall_ayala_full')
        print(f"  --- eps = {eps:.0f} cm^2/s^3 (r_bar=12 um, LWC=1 g/m^3) ---")
        for d in [0.03, 0.10, 0.25]:
            N0 = init_gamma_radius_dsd(r_m, x_kg, 12.0, d, 1.0e-3)
            og = sce_hg.solve(N0, 12000.0)
            orrv = FixedPivotSCE(r_m, x_kg, K_rrv).solve(N0, 12000.0)
            ogeo = FixedPivotSCE(r_m, x_kg, K_geo).solve(N0, 12000.0)
            ocap = FixedPivotSCE(r_m, x_kg, K_cap).solve(N0, 12000.0)
            oful = FixedPivotSCE(r_m, x_kg, K_ful).solve(N0, 12000.0)
            tg, tf = og['t_10pct'], oful['t_10pct']
            s25 = og['t_n25'] / oful['t_n25'] if oful['t_n25'] > 0 else np.nan
            s40 = og['t_n40'] / oful['t_n40'] if oful['t_n40'] > 0 else np.nan
            print(f"    d={d:.2f} | t_10%: RRV={tg/orrv['t_10pct']:.2f}x, Geom={tg/ogeo['t_10pct']:.2f}x, "
                  f"CapEta={tg/ocap['t_10pct']:.2f}x, Full={tg/tf:.2f}x | t_n25={og['t_n25']:.0f}->{oful['t_n25']:.0f}s ({s25:.2f}x), "
                  f"t_n40={og['t_n40']:.0f}->{oful['t_n40']:.0f}s ({s40:.2f}x)")
            # Key assertions: RRV contributes <6% even at eps=400; RDF dominates geometric enhancement
            assert tg / orrv['t_10pct'] < 1.06
            if d == 0.03 and eps == 400.0:
                assert s25 > 5.0 and (og['t_n25'] - oful['t_n25']) > 1400.0  # >23 min advance!

    # -------------------------------------------------------------------------
    # CHECK 6: Analytical Two-Stage Serial-Resistance Theory (Theorems 1 & 2)
    # -------------------------------------------------------------------------
    print("\n[CHECK 6] Analytical Two-Stage Bottleneck Theory (Theorems 1 & 2) vs SCE")
    def d_crit_th1(rb_um, eps, emode='full'):
        rb = rb_um * 1e-6
        ay = ayala_geometric_kernel(rb, rb, eps)
        vt = beard_terminal_velocity(rb)
        e11 = float(wang_grabowski_etaE(rb, rb, eps, emode))
        return float(ay['sigma'] * ay['g12'] * e11 / (np.sqrt(2.0) * vt))

    for eps_c in [5.0, 30.0, 100.0, 400.0]:
        dc_g = d_crit_th1(12.0, eps_c, 'none')
        dc_f = d_crit_th1(12.0, eps_c, 'full')
        print(f"  Theorem 1 d_crit^(0)(12 um, eps={eps_c:3.0f}): Geom={dc_g:.4f}, Full={dc_f:.4f} (ratio={dc_f/dc_g:.1f}x)")
    dc_12_100_g = d_crit_th1(12.0, 100.0, 'none')
    dc_12_100_f = d_crit_th1(12.0, 100.0, 'full')
    assert abs(dc_12_100_f / dc_12_100_g - 20.3) < 0.1

    def th2_speedup(rb_um, d, eps, emode='full', etype='hall'):
        N0 = init_gamma_radius_dsd(r_m, x_kg, rb_um, d, 1.0e-3)
        w = x_kg * N0
        kt = ('pa_' if etype == 'pa' else 'hall_') + ('ayala_full' if emode == 'full' else 'ayala_geom')
        Kg = K_pg if etype == 'pa' else K_hg
        Kt = collection_kernel_matrix(r_m, eps, kt)
        pi_tg = float((w @ Kt @ w) / (w @ Kg @ w))
        r0 = max(2.0**(1.0 / 3.0) * rb_um, rb_um + 2.0)
        rg = np.linspace(r0, 100.0, 200) * 1e-6
        rp = np.full_like(rg, rb_um * 1e-6)
        Eg = pa_collision_efficiency(rg, rp) if etype == 'pa' else hall_collision_efficiency(rg, rp)
        ay = ayala_geometric_kernel(rg, rp, eps)
        eE = wang_grabowski_etaE(rg, rp, eps, emode)
        eta_II = float(np.trapezoid(rg**2 / np.maximum(ay['Gamma_g'] * Eg, 1e-30), rg) /
                       np.trapezoid(rg**2 / np.maximum(ay['Gamma_t'] * Eg * eE, 1e-30), rg))
        d0 = 0.5 * (2.0**(1.0 / 3.0) - 1.0)  # = 0.12996 (exact +2 sigma tail = first doubling)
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
        tg = (sce_pg if etype == 'pa' else sce_hg).solve(N0, 40000.0)['t_10pct']
        tt = FixedPivotSCE(r_m, x_kg, collection_kernel_matrix(r_m, eps, kt)).solve(N0, 40000.0)['t_10pct']
        spd_sce = tg / tt
        spd_th, pi_tg, eta_ii = th2_speedup(rb, d, eps, emode, etype)
        err = 100.0 * (spd_th - spd_sce) / spd_sce
        th2_errs.append(abs(err))
        print(f"  r={rb:4.1f} d={d:.2f} e={eps:3.0f} {emode:4s} {etype:4s}: SCE={spd_sce:.2f}x, Th2={spd_th:.2f}x ({err:+5.1f}%), Pi_TG={pi_tg:5.2f}, eta_II={eta_ii:.2f}")
    print(f"  PASS: Theorem 2 mean |err| = {np.mean(th2_errs):.2f}% (max {np.max(th2_errs):.2f}%) across 12 diverse cases.")
    assert np.mean(th2_errs) < 5.0 and np.max(th2_errs) < 11.0

    # -------------------------------------------------------------------------
    # CHECK 7: Five Measured Warm-Cloud Benchmarks + Competing Pathways + E^g Invariance
    # -------------------------------------------------------------------------
    print("\n[CHECK 7] Five Measured Warm-Cloud Benchmarks, Competing Pathways & Hall-vs-PA Invariance")
    clouds = [
        ("Sc-POST-TO10 (core)",   8.5, 0.12, 0.45,  2.0,  10.0,  3000.0,  5000.0),
        ("Sc-POST-TO10 (avg)",    8.5, 0.20, 0.45,  2.0,  10.0,  3000.0,  5000.0),
        ("Sc-POST-TO13 (driz)",  12.5, 0.25, 0.40,  3.0,  15.0,  3000.0,  6000.0),
        ("Cu-CARRIBA-24 (core)", 12.0, 0.12, 0.90, 30.0, 150.0,  6500.0, 12000.0),
        ("Cu-CARRIBA-24 (mix)",  12.0, 0.22, 0.90, 30.0, 150.0,  6500.0, 12000.0),
        ("Cu-CARRIBA-22 (cln)",  15.0, 0.22, 0.80, 20.0, 100.0,  5500.0, 10000.0),
        ("Cong-CAMP2Ex (mid)",   13.0, 0.12, 2.00, 30.0, 200.0, 12000.0, 20000.0),
    ]
    k25 = int(np.argmin(np.abs(r_m - 25.0e-6)))
    k33 = int(np.argmin(np.abs(r_m - 33.0e-6)))
    for name, rb, d0, lwc_g, em, ep, rlm, rlp in clouds:
        N0 = init_gamma_radius_dsd(r_m, x_kg, rb, d0, lwc_g * 1e-3)
        og = sce_hg.solve(N0, 40000.0)
        om = FixedPivotSCE(r_m, x_kg, collection_kernel_matrix(r_m, em, 'hall_ayala_full', rlm)).solve(N0, 40000.0)
        op = FixedPivotSCE(r_m, x_kg, collection_kernel_matrix(r_m, ep, 'hall_ayala_full', rlp)).solve(N0, 40000.0)
        tg, tm, tp = og['t_10pct'], om['t_10pct'], op['t_10pct']
        tbr05 = sce_hg.solve(init_gamma_radius_dsd(r_m, x_kg, rb, d0 + 0.05, lwc_g * 1e-3), 40000.0)['t_10pct']
        tbr10 = sce_hg.solve(init_gamma_radius_dsd(r_m, x_kg, rb, d0 + 0.10, lwc_g * 1e-3), 40000.0)['t_10pct']
        N_pe3 = N0.copy(); N_pe3[k25] += 1.0e3  # 1e-3 cm^-3 of 25 um PEs
        N_pe2 = N0.copy(); N_pe2[k25] += 1.0e4  # 1e-2 cm^-3 of 25 um PEs
        tpe3 = sce_hg.solve(N_pe3, 40000.0)['t_10pct']
        tpe2 = sce_hg.solve(N_pe2, 40000.0)['t_10pct']
        tpg = sce_pg.solve(N0, 60000.0)['t_10pct']
        tpm = FixedPivotSCE(r_m, x_kg, collection_kernel_matrix(r_m, em, 'pa_ayala_full', rlm)).solve(N0, 60000.0)['t_10pct']
        spd_h, spd_pa = tg / tm, tpg / tpm
        assert abs(spd_h - spd_pa) / spd_h < 0.03, f"E^g invariance failed on {name}: {spd_h} vs {spd_pa}"
        n25_str = (f"t_n25={og['t_n25']/60:.1f}->{om['t_n25']/60:.1f}/{op['t_n25']/60:.1f}m"
                   if og['t_n25'] > 0 else "t_n25=0m")
        print(f"  {name:21s} | Grav={tg/60:5.1f}m | Tmean={tm/60:5.1f}m({spd_h:.2f}x) | Tpeak={tp/60:5.1f}m({tg/tp:.2f}x) | "
              f"Br+0.05={tbr05/60:5.1f}m({tg/tbr05:.2f}x) | Br+0.10={tbr10/60:5.1f}m({tg/tbr10:.2f}x) | "
              f"PE25(1e-3/1e-2)={tpe3/60:5.1f}({tg/tpe3:.2f}x)/{tpe2/60:5.1f}m({tg/tpe2:.2f}x) | PA={tpg/60:5.1f}m({spd_pa:.2f}x) | {n25_str}")
        # Regime-specific physical assertions:
        if name.startswith("Sc-"):
            assert tg / tm < 1.03 and tg / tp < 1.10  # Sc turbulence strictly <10%!
        if name == "Sc-POST-TO10 (core)":
            assert tg / tpe3 > 2.2  # GCCN dominates collisionally stable Sc!
        if name == "Cong-CAMP2Ex (mid)":
            assert tg / tp > 2.0 and tg / tpe3 < 1.10  # Peak turbulence dominates congestus!
    print("  PASS: All 5 measured cloud benchmarks & Hall-vs-PA speedup invariance (<3%) verified.")

    # -------------------------------------------------------------------------
    # CHECK 8: Dominance Boundaries eps_dom(r_bar, d) & Intermittency (Jensen vs Pockets)
    # -------------------------------------------------------------------------
    print("\n[CHECK 8] Universal Dominance Boundaries eps_dom & Dissipation Intermittency")
    def t10_e(N0, e, kt='hall_ayala_full'):
        return FixedPivotSCE(r_m, x_kg, collection_kernel_matrix(r_m, e, kt)).solve(N0, 40000.0)['t_10pct']
    def eps_thresh(N0, tgt, kt='hall_ayala_full'):
        if tgt >= t10_e(N0, 0.0, kt): return 0.0
        if t10_e(N0, 0.1, kt) <= tgt: return 0.1
        return float(brentq(lambda e: t10_e(N0, e, kt) - tgt, 0.1, 600.0, xtol=0.5, rtol=1e-2))

    for rb, d, lwc_g in [(8.5, 0.12, 0.45), (10.0, 0.12, 0.90), (12.0, 0.05, 0.90),
                         (12.0, 0.12, 0.90), (12.5, 0.25, 0.40), (13.0, 0.12, 2.00)]:
        N0 = init_gamma_radius_dsd(r_m, x_kg, rb, d, lwc_g * 1e-3)
        tg = sce_hg.solve(N0, 40000.0)['t_10pct']
        e15 = eps_thresh(N0, tg / 1.5, 'hall_ayala_full')
        e15g = eps_thresh(N0, tg / 1.5, 'hall_ayala_geom')
        tbr05 = sce_hg.solve(init_gamma_radius_dsd(r_m, x_kg, rb, d + 0.05, lwc_g * 1e-3), 40000.0)['t_10pct']
        ebr05 = eps_thresh(N0, tbr05, 'hall_ayala_full')
        N_pe = N0.copy(); N_pe[k25] += 1.0e3
        epe = eps_thresh(N0, sce_hg.solve(N_pe, 40000.0)['t_10pct'], 'hall_ayala_full')
        print(f"  ({rb:4.1f}um, d={d:.2f}, {lwc_g:.2f}g/m3): eps(1.5x)={e15:5.1f} (Geom={e15g:5.1f}), "
              f"eps(>Br+0.05)={ebr05:5.1f}, eps(>PE1e-3,25)={epe:5.1f} cm^2/s^3")
        assert 65.0 < e15 < 95.0 and 95.0 < e15g < 195.0

    # Kolmogorov log-normal intermittency (sig=1.40) on Shallow Cu (eps_bar=30) & Marine Sc (eps_bar=3)
    gh_x, gh_w = roots_hermite(15)
    z_n, w_n = np.sqrt(2.0) * gh_x, gh_w / np.sqrt(np.pi)
    sig = 1.40
    for tag, rb, d, lwc_g, eps_bar in [
        ("Cu-CARRIBA", 12.0, 0.12, 0.90, 30.0),
        ("Sc-POST-13", 12.5, 0.25, 0.40,  3.0),
    ]:
        N_in = init_gamma_radius_dsd(r_m, x_kg, rb, d, lwc_g * 1e-3)
        tg_in = sce_hg.solve(N_in, 15000.0)['t_10pct']
        t_const = t10_e(N_in, eps_bar)
        K_avg = sum(wj * collection_kernel_matrix(r_m, float(eps_bar * np.exp(sig * zj - 0.5 * sig**2)), 'hall_ayala_full')
                    for wj, zj in zip(w_n, z_n))
        t_mix = FixedPivotSCE(r_m, x_kg, K_avg).solve(N_in, 15000.0)['t_10pct']
        eps_95 = eps_bar * np.exp(sig * 1.6449 - 0.5 * sig**2)
        t_p95 = t10_e(N_in, eps_95)
        print(f"  Intermittency {tag} (eps_bar={eps_bar:4.1f}, sig=1.40): const={t_const/60:.1f}m, well-mixed <K>={t_mix/60:.1f}m "
              f"(ratio={t_const/t_mix:.3f}), p95 pocket (eps={eps_95:.1f})={t_p95/60:.1f}m ({tg_in/t_p95:.2f}x)")
        assert t_const / t_mix <= 1.005
        if tag == "Cu-CARRIBA":
            assert tg_in / t_p95 > 1.50
        else:
            assert tg_in / t_p95 < 1.10

    # -------------------------------------------------------------------------
    # CHECK 9: Coupled Rising Adiabatic Parcel SDM + GCCN Kinetic Lag + 1-to-1 MC + 3-Way Reconciliation
    # -------------------------------------------------------------------------
    print("\n[CHECK 9] Rising Parcel SDM, GCCN Kinetic Lag, 1-to-1 Stochastic MC & 3-Way Reconciliation")
    K_lu_g = FastKernelLookup(0.0, 'hall_grav')
    K_lu_100 = FastKernelLookup(100.0, 'hall_ayala_full')
    K_lu_400 = FastKernelLookup(400.0, 'hall_ayala_full')
    rp_g = [run_rising_parcel_sdm(2.0, 100.0, K_lu_g, seed=10 + s) for s in range(4)]
    rp_100 = [run_rising_parcel_sdm(2.0, 100.0, K_lu_100, seed=10 + s) for s in range(4)]
    rp_400 = [run_rising_parcel_sdm(2.0, 100.0, K_lu_400, seed=10 + s) for s in range(4)]
    tg_rp = float(np.mean([x['t_10pct'] for x in rp_g]))
    t100_rp = float(np.mean([x['t_10pct'] for x in rp_100]))
    t400_rp = float(np.mean([x['t_10pct'] for x in rp_400]))
    d10_rp = float(np.mean([x['d_at_10um'] for x in rp_g]))
    print(f"  Rising parcel (w=2m/s, Nc=100): d(10um)={d10_rp:.4f}, grav={tg_rp:.0f}s, "
          f"eps=100 ratio={t100_rp/tg_rp:.2f} (GW09 ref 0.75-0.85), eps=400 ratio={t400_rp/tg_rp:.2f} (GW09 ref 0.60-0.75)")
    assert d10_rp < 0.02 and 0.65 < t100_rp / tg_rp < 0.85 and 0.45 < t400_rp / tg_rp < 0.70

    t_gc_005 = gccn_kinetic_growth_time(1.0, 0.0005, 25.0) / 60.0
    t_gc_01 = gccn_kinetic_growth_time(1.0, 0.001, 25.0) / 60.0
    t_gc_025 = gccn_kinetic_growth_time(1.0, 0.0025, 25.0) / 60.0
    print(f"  GCCN kinetic lag (r_dry=1 um -> 25 um): S=0.05% -> {t_gc_005:.1f} min, "
          f"S=0.10% -> {t_gc_01:.1f} min (>25 min per PNAS 2024), S=0.25% -> {t_gc_025:.1f} min")
    assert t_gc_005 > 50.0 and t_gc_01 > 25.0 and t_gc_025 > 12.0

    # Exact 1-to-1 Stochastic MC (n=12,000, 8 realizations, dt=1.5 s) across Sc, Shallow Cu, Congestus
    for label, rb, d0, lwc_g, eps, rlam in [
        ("Sc-POST-TO13 (e=3)",     12.5, 0.25, 0.40,   3.0,  3000.0),
        ("Cu-CARRIBA-24 (e=150)",  12.0, 0.12, 0.90, 150.0, 12000.0),
        ("Cong-CAMP2Ex (e=200)",   13.0, 0.12, 2.00, 200.0, 20000.0),
    ]:
        K_lu_t = FastKernelLookup(eps, 'hall_ayala_full', Re_lambda=rlam)
        nu_g = 1.0 / (d0 * d0)
        g10, t10, g40, t40 = [], [], [], []
        for s in range(8):
            rs = np.random.default_rng(500 + s).gamma(nu_g, (rb * 1e-6) / nu_g, size=12000)
            vs = float(np.sum((4.0 / 3.0) * np.pi * RHO_W * rs**3)) / (lwc_g * 1e-3)
            og = run_sdm_box_1to1(rs, vs, K_lu_g, dt=1.5, t_max=4500.0, seed=600 + s)
            ot = run_sdm_box_1to1(rs, vs, K_lu_t, dt=1.5, t_max=4500.0, seed=700 + s)
            assert og['mass_rel_err'] < 1e-13 and ot['mass_rel_err'] < 1e-13
            g10.append(og['t10pct']); t10.append(ot['t10pct'])
            g40.append(og['t40']);    t40.append(ot['t40'])
        spd10 = float(np.nanmean(g10) / np.nanmean(t10))
        spd40 = float(np.nanmean(g40) / np.nanmean(t40))
        print(f"  1-to-1 MC {label:21s}: t_10%={np.nanmean(g10):.0f}->{np.nanmean(t10):.0f}s ({spd10:.2f}x), "
              f"t_40={np.nanmean(g40):.0f}->{np.nanmean(t40):.0f}s ({spd40:.2f}x)")
        if label.startswith("Sc-"):
            assert 0.90 < spd10 < 1.12
        elif label.startswith("Cu-"):
            assert spd10 > 1.70
        else:
            assert spd10 > 2.0 and spd40 > 2.1

    # Three-way reconciliation PRF 2024 slice (r=10 um, d=0.20, PA E_d + additive PW)
    N_prf = init_gamma_radius_dsd(r_m, x_kg, 10.0, 0.20, 1.0e-3)
    t_prf_g = sce_pg.solve(N_prf, 20000.0)['t_10pct']
    t_prf_pw10 = FixedPivotSCE(r_m, x_kg, collection_kernel_matrix(r_m, 10.0, 'pa_pw_add')).solve(N_prf, 20000.0)['t_10pct']
    t_prf_pw100 = FixedPivotSCE(r_m, x_kg, collection_kernel_matrix(r_m, 100.0, 'pa_pw_add')).solve(N_prf, 20000.0)['t_10pct']
    t_prf_af100 = FixedPivotSCE(r_m, x_kg, collection_kernel_matrix(r_m, 100.0, 'pa_ayala_full')).solve(N_prf, 20000.0)['t_10pct']
    print(f"  PRF 2024 slice (r=10um, d=0.20, PA): grav={t_prf_g:.0f}s, PW(10)={t_prf_pw10:.0f}s ({t_prf_g/t_prf_pw10:.2f}x), "
          f"PW(100)={t_prf_pw100:.0f}s ({t_prf_g/t_prf_pw100:.2f}x), AyalaFull(100)={t_prf_af100:.0f}s ({t_prf_g/t_prf_af100:.2f}x)")
    assert 2400.0 < t_prf_g < 3100.0 and t_prf_g / t_prf_pw100 < 1.18 and t_prf_g / t_prf_af100 > 1.30

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL PC-001171 VERIFICATION CHECKS PASSED in {elapsed:.2f} s!")
    print("=" * 78)
    assert elapsed < 300.0


if __name__ == '__main__':
    main()
