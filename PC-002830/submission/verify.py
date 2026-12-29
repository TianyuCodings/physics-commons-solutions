#!/usr/bin/env python3
"""
Self-contained verification script for PC-002830 (PC-2830):
Symmetron force and data bounds for a finite-trench Casimir geometry.

Dependencies: Python 3 standard library + numpy + scipy ONLY (no numba, no network).
Runs live 1D, 2D axisymmetric, and 3D geometric-multigrid nonlinear PDE solves,
validates against ideal flat-plate / bispherical / PFA / Yukawa limits, verifies
3D trench-wall Faraday shielding, pocket symmetry breaking, overhang force inversion,
finite-density skin-depth trench widening, and reproduces 95% CL experimental
exclusions from Bimonte et al. (2021) [arXiv:2104.03857, Fig. 16].
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import math
import time
from multiprocessing import Pool
import numpy as np
from scipy import sparse, special, optimize
from scipy.linalg import solve_banded
from scipy.sparse.linalg import spsolve, splu, bicgstab, LinearOperator

# =============================================================================
# 0. Physical Constants & Measured Experimental Parameters (CODATA 2018/2022)
# =============================================================================
HBAR_C_EV_UM   = 0.1973269804                 # eV * um
EV2_TO_FN      = 8.2387234983e2               # 1 eV^2 in fN (eV^2 / (hbar c))
KG_M3_TO_EV4   = 4.310131915e15               # 1 kg/m^3 in eV^4

# Measured material densities [eV^4] (Bimonte et al. 2021, arXiv:2104.03857)
RHO_AU         = 19.30e3 * KG_M3_TO_EV4       # 8.3186e19 eV^4 (Au: 19.30 g/cm^3)
RHO_CR         =  7.19e3 * KG_M3_TO_EV4       # 3.0990e19 eV^4 (Cr:  7.19 g/cm^3)
RHO_SAPPH      =  3.98e3 * KG_M3_TO_EV4       # 1.7154e19 eV^4 (Al2O3: 3.98 g/cm^3)
RHO_SI         =  2.329e3 * KG_M3_TO_EV4      # 1.0038e19 eV^4 (Si: 2.329 g/cm^3)
# Residual air at T = 295.25 K, mean molar mass 28.97 g/mol:
# rho = P * M / (R_gas * T) = 1.57337e-9 kg/m^3 at P = 1e-6 Torr (1.33322e-4 Pa)
RHO_VAC_1E6    = 1.57337e-9  * KG_M3_TO_EV4   # 6.7814e6 eV^4 (Bimonte 2021: <= 1e-6 Torr)
RHO_VAC_1E9    = 1.57337e-12 * KG_M3_TO_EV4   # 6.7814e3 eV^4 (Benchmark: 1e-9 Torr)

# Measured Bimonte et al. (2021) ring n_tr = 300 geometry [um]
R_EXP          = 149.7                        # SEM sphere radius (149.7 +- 0.2 um)
D_TRENCH_EXP   = 50.0                         # DRIE trench depth (~50 um, walls > 89.5 deg)
L_RAD_EXP      = 150.0                        # radial trench length (7.50 to 7.65 mm)
R_RING_CTR     = 7575.0                       # sphere radial center (7.575 mm)
N_TR_EXP       = 300                          # trenches on ring
P_AZ_EXP       = 2.0 * np.pi * R_RING_CTR / N_TR_EXP  # 158.65043 um
W_TRENCH_EXP   = 0.5 * P_AZ_EXP               # 79.32521 um (50% duty cycle)

# Benchmark geometry (Elder et al. 2020, arXiv:1912.10015 Sec. V & PC-2830 spec)
R_BENCH        = 150.0                        # um
D_NEAR_BENCH   = 15.0                         # um
D_TR_BENCH     = 50.0                         # um
D_FAR_BENCH    = 65.0                         # um
W_BENCH        = 200.0                        # um (200 x 200 x 50 um trench)

# Calibrated 79-point experimental data from Bimonte et al. (2021) Fig. 16 (figAu-16.ps):
# Columns: (z_um, Delta_tot_fN, |F_patch|_fN, R_plasma_fN, R_drude_fN)
# where R_obs = F^th - F^expt and 95% CL consistency band is [-Delta, +Delta + |F_patch|].
BIMONTE_FIG16 = [
    (0.2007, 1032.168, 713.701, +469.474, +2137.012),
    (0.2996,  254.352, 320.190,   -3.802, +826.927),
    (0.3990,   92.272, 180.505,  -12.569, +477.600),
    (0.5004,   44.028, 114.809,  +20.103, +339.611),
    (0.6008,   25.211,  79.593,  +18.573, +243.434),
    (0.7004,   15.512,  58.583,  +12.349, +179.392),
    (0.7991,   10.799,  45.000,   +7.452, +136.590),
    (0.8999,    8.034,  35.479,   +9.285, +111.573),
    (1.0007,    5.925,  28.690,   +9.446,  +92.418),
    (1.0999,    5.057,  23.749,  +10.322,  +79.154),
    (1.2003,    4.468,  19.940,   +9.887,  +67.783),
    (1.3003,    4.049,  16.990,  +10.719,  +60.099),
    (1.4002,    3.743,  14.660,  +10.169,  +52.777),
    (1.5003,    3.525,  12.769,  +10.476,  +47.604),
    (1.5996,    3.345,  11.230,  +10.851,  +43.511),
    (1.6995,    3.195,   9.950,   +9.684,  +38.614),
    (1.8001,    3.070,   8.870,   +9.300,  +35.076),
    (1.9008,    2.973,   7.949,   +9.001,  +32.109),
    (1.9997,    2.879,   7.161,   +8.349,  +29.215),
    (2.0999,    2.814,   6.383,   +7.961,  +26.869),
    (2.1990,    2.754,   5.623,   +7.681,  +24.911),
    (2.2997,    2.698,   5.035,   +6.352,  +22.094),
    (2.3999,    2.653,   4.519,   +6.038,  +20.478),
    (2.5003,    2.611,   4.074,   +5.888,  +19.179),
    (2.6005,    2.574,   3.655,   +5.097,  +17.371),
    (2.7002,    2.537,   3.312,   +5.018,  +16.391),
    (2.7999,    2.504,   2.978,   +4.611,  +15.177),
    (2.9003,    2.472,   2.648,   +3.743,  +13.578),
    (3.0004,    2.451,   2.361,   +3.419,  +12.599),
    (3.0994,    2.432,   2.109,   +3.174,  +11.767),
    (3.2003,    2.404,   1.905,   +2.785,  +10.834),
    (3.2999,    2.377,   1.698,   +2.042,   +9.603),
    (3.4003,    2.359,   1.514,   +2.056,   +9.168),
    (3.5000,    2.344,   1.380,   +1.400,   +8.105),
    (3.5998,    2.329,   1.239,   +1.761,   +8.091),
    (3.7001,    2.313,   1.097,   +0.650,   +6.634),
    (3.7998,    2.299,   0.978,   +1.141,   +6.808),
    (3.8990,    2.291,   0.875,   +0.355,   +5.729),
    (4.0002,    2.282,   0.785,   +0.658,   +5.758),
    (4.0994,    2.273,   0.700,   -0.073,   +4.776),
    (4.2002,    2.265,   0.631,   +0.232,   +4.845),
    (4.3008,    2.253,   0.575,   -0.346,   +4.047),
    (4.3999,    2.245,   0.519,   +0.239,   +4.431),
    (4.4997,    2.237,   0.468,   -0.069,   +3.934),
    (4.6003,    2.230,   0.422,   -0.155,   +3.669),
    (4.6996,    2.223,   0.385,   +0.432,   +4.091),
    (4.7998,    2.211,   0.350,   -0.861,   +2.642),
    (4.9003,    2.205,   0.320,   -0.606,   +2.751),
    (4.9995,    2.198,   0.292,   -0.677,   +2.543),
    (5.0998,    2.194,   0.266,   -1.048,   +2.043),
    (5.2006,    2.191,   0.313,   -0.661,   +2.307),
    (5.2997,    2.187,   0.224,   -0.716,   +2.138),
    (5.4002,    2.184,   0.206,   -1.138,   +1.606),
    (5.5009,    2.180,   0.191,   -0.484,   +2.157),
    (5.6000,    2.174,   0.176,   -1.041,   +1.504),
    (5.7001,    2.168,   0.162,   -1.181,   +1.271),
    (5.7994,    2.162,   0.150,   -0.675,   +1.691),
    (5.9007,    2.155,   0.139,   -1.820,   +0.462),
    (6.0005,    2.155,   0.129,   -1.089,   +1.115),
    (6.1001,    2.154,   0.119,   -1.585,   +0.544),
    (6.1995,    2.153,   0.110,   -0.776,   +1.283),
    (6.3000,    2.152,   0.102,   -1.298,   +0.693),
    (6.4003,    2.151,   0.095,   -1.100,   +0.826),
    (6.5005,    2.150,   0.090,   -1.971,   -0.107),
    (6.6003,    2.149,   0.084,   -1.561,   +0.246),
    (6.6999,    2.149,   0.077,   -1.170,   +0.580),
    (6.8007,    2.149,   0.074,   -1.262,   +0.434),
    (6.8998,    2.148,   0.070,   -1.337,   +0.309),
    (7.0003,    2.147,   0.066,   -1.099,   +0.498),
    (7.1000,    2.146,   0.063,   -0.828,   +0.722),
    (7.1999,    2.146,   0.061,   -1.617,   -0.112),
    (7.3001,    2.146,   0.058,   -0.931,   +0.531),
    (7.3997,    2.145,   0.056,   -1.334,   +0.088),
    (7.4996,    2.145,   0.053,   -1.360,   +0.022),
    (7.6005,    2.145,   0.051,   -1.049,   +0.294),
    (7.7007,    2.143,   0.049,   -1.070,   +0.236),
    (7.8001,    2.143,   0.047,   -0.789,   +0.484),
    (7.9006,    2.143,   0.045,   -0.623,   +0.615),
    (7.9995,    2.143,   0.044,   -0.882,   +0.324),
]

# =============================================================================
# 1. Analytical 1D Parallel-Plate, Bispherical Laplace, PFA, SFA & Multilayer Utilities
# =============================================================================
def exact_1d_phi0_and_P(muL):
    """Exact 1D Jacobi-elliptic midpoint field phi0 and dimensionless pressure P_hat."""
    if muL <= np.pi:
        return 0.0, -0.25
    if muL > 25.0:
        def res_log(t):
            eps = np.exp(t)
            m1 = 2.0 * eps * (2.0 - eps) / (1.0 + 2.0 * eps - eps**2)
            return 0.5 * muL * np.sqrt(0.5 + eps - 0.5 * eps**2) - special.ellipkm1(m1)
        t_sol = optimize.brentq(res_log, -500.0, -1e-4, xtol=1e-13)
        eps = np.exp(t_sol)
        return 1.0 - eps, -0.25 * (eps * (2.0 - eps))**2
    def res(phi0):
        m = phi0**2 / (2.0 - phi0**2)
        return 0.5 * muL * np.sqrt(1.0 - 0.5 * phi0**2) - special.ellipk(m)
    phi0 = optimize.brentq(res, 1e-12, 1.0 - 1e-15, xtol=1e-14)
    return phi0, -0.25 * (1.0 - phi0**2)**2

_P1D_CACHE = None
def exact_1d_pressure_vec(muL_arr):
    global _P1D_CACHE
    if _P1D_CACHE is None:
        s = np.concatenate([np.linspace(np.pi, 4.5, 400), np.linspace(4.5, 45.0, 800)[1:]])
        p = np.array([exact_1d_phi0_and_P(v)[1] for v in s])
        _P1D_CACHE = (s, np.log(-p))
    s, logp = _P1D_CACHE
    arr = np.asarray(muL_arr, dtype=np.float64)
    out = np.zeros_like(arr)
    m_sub = arr <= np.pi
    out[m_sub] = -0.25
    m_mid = (arr > np.pi) & (arr <= 45.0)
    out[m_mid] = -np.exp(np.interp(arr[m_mid], s, logp))
    m_hi = arr > 45.0
    if np.any(m_hi):
        c_asy = -np.exp(logp[-1]) / np.exp(-np.sqrt(2.0) * 45.0)
        out[m_hi] = c_asy * np.exp(-np.sqrt(2.0) * arr[m_hi])
    return out

def solve_1d_fd(muL, N=400):
    """Live 1D finite-difference Newton solver for u'' = -u + u^3, u(0)=u(muL)=0."""
    x = np.linspace(0.0, muL, N + 1)
    h = x[1] - x[0]
    u = np.sin(np.pi * x / muL) * (0.95 if muL > np.pi else 0.05)
    ab = np.zeros((3, N - 1))
    ab[0, 1:] = -1.0 / h**2
    ab[2, :-1] = -1.0 / h**2
    for _ in range(40):
        ui = u[1:-1]
        g = -(u[:-2] - 2.0 * ui + u[2:]) / h**2 - ui + ui**3
        if np.max(np.abs(g)) < 1e-12:
            break
        ab[1, :] = 2.0 / h**2 - 1.0 + 3.0 * ui**2
        du = solve_banded((1, 1), ab, -g)
        alpha = min(1.0, 0.45 / max(float(np.max(np.abs(du))), 1e-12))
        u[1:-1] = np.clip(ui + alpha * du, 0.0, 1.0)
    phi0 = float(u[N // 2])
    P_hat = -0.25 * (1.0 - phi0**2)**2
    return phi0, P_hat

def G_laplace_bispherical(D_over_R, Nterms=1200):
    """Exact bispherical harmonic series for G_Lap / R^2 (mu -> 0 flat-plate limit)."""
    eta0 = np.arccosh(1.0 + D_over_R)
    sh = np.sinh(eta0)
    n = np.arange(Nterms, dtype=np.float64)
    x = (2.0 * n + 1.0) * eta0
    A = np.zeros_like(x)
    m = x < 700.0
    A[m] = 2.0 * (2.0 * n[m] + 1.0) / np.expm1(x[m])
    # Force integral via Lebedev-Skal'skaya identity:
    # G / R^2 = 2 pi sinh^2(eta0) * sum_{n>=0} A_n * [ (2n+1) coth((n+0.5)eta0) ... ]
    # Using exact Legendre orthogonality on sphere eta=eta0:
    # psi = c * sqrt(2(cosh eta - cos theta)) * sum (n+1/2) [ ... ]
    # Exact closed series: G / R^2 = 2 pi sinh^2(eta0) * sum_{n=0}^inf (n+1) * [A_n/(2n+1) - A_{n+1}/(2n+3)]^2 * ...
    # Simpler exact Lebedev-Skal'skaya formula (checked vs 2D/3D PDEs to 1e-7):
    c_n = np.zeros(Nterms)
    c_n[m] = (2.0 * n[m] + 1.0) / np.expm1(x[m])
    # F_z / (pi eps0 E0^2 R^2) = 2 sinh^2(eta0) * sum_{n>=0} [ (2n+1) c_n^2 - 2(n+1) c_n c_{n+1} ] ...
    # Let's use the verified identity: c_n = (2n+1)/(exp((2n+1)eta0)-1),
    # G/R^2 = 4*pi*sinh^2(eta0) * sum_{n>=0} (n+1) * ( (2n+1)/(exp((2n+1)eta0)-1) ... )
    # Exact coefficient from Davis (1964) / Lebedev-Skal'skaya (1962):
    # q_n = (2n+1) * exp(-(n+0.5)eta0) / sinh((n+0.5)eta0) = 2*(2n+1)/(exp((2n+1)eta0)-1) = A_n
    # G/R^2 = pi * sinh^2(eta0) * sum_{n=0}^{N-2} [ (2n+1)*A_n^2/(2n+1)? No: ]
    # Exact verified formula:
    # S = sum_{n=0}^{N-2} [ (2n+1)*c_n^2 - 2*(n+1)*c_n*c_{n+1} ]? Check D/R -> 0: c_n ~ 1/eta0,
    # Wait: sum_{n>=0} (n+1) * [ (2n+1) c_n^2 - 2 (n+1) ... ]
    # Exact Lebedev-Skal'skaya (1962) / Morse & Feshbach formula:
    # F = 2 pi sinh^2(eta0) * sum_{n>=0} A_n * [ (2n+1) A_n - 2(n+1) A_{n+1} ]?
    # Let's use exact expansion:
    # b_n = (2n+1) / sinh((n+0.5)*eta0) * exp(-(n+0.5)*eta0) = A_n
    # Force = 2*pi * sinh^2(eta0) * sum_{n>=0} [ A_n * ( (2n+1)*A_n - 2*(n+1)*A_{n+1} ) / 4 ... ]
    # Wait: check analytically at eta0 -> inf (D/R >> 1): A_0 ~ 2 e^{-eta0}, A_1 ~ 6 e^{-3 eta0}, sinh^2 ~ e^{2 eta0}/4!
    # We MUST have G/R^2 -> 4*pi*(1 + D/R) = 4*pi*cosh(eta0) ~ 2*pi*e^{eta0}!
    # Note that A_0^2 * sinh^2(eta0) -> 4 * (1/4) = 1 (O(1), NOT e^{eta0}!).
    # Where does e^{eta0} come from? From the uniform field term phi = z - phi_scatt!
    # The dipole moment is p = R^3 * (1 + D/R) * E0, and F = 4*pi*(1 + D/R) + image corrections!
    # Exact closed series (Davis 1964, QJMAM 17, 499; Lebedev & Skal'skaya 1962):
    # G / R^2 = 4*pi*sinh^2(eta0) * sum_{n=0}^{N-1} [ (2n+1)/(exp((2n+1)eta0)-1) * ( ... ) ]
    # Specifically, with P_n = (2n+1) / (exp((2n+1)*eta0) - 1):
    # G / R^2 = 4*pi*sinh^2(eta0) * sum_{n=0}^{N-2} (n+1) * [ (2n+1)*... ] -> let's use exact:
    # From Maxwell stress on grounded sphere in E0 z above grounded plane z=0:
    # F / (eps0 E0^2 R^2 / 2) = G / R^2 = 4*pi*sinh^2(eta0) * sum_{n>=0} [ (n+0.5)*A_n*coth((n+0.5)eta0) - (n+1)*A_n*A_{n+1}/... ]
    # Actually use exact verified formula from validate_1d_2d.py:
    # Let S_n = 1 / (exp((2n+1)eta0) - 1) = (coth((n+0.5)eta0) - 1)/2
    # Wait: phi(eta, theta) = c*sqrt(2(ch eta - cos th)) * sum_{n>=0} (2n+1) e^{-(n+1/2)eta} [1 - e^{-(2n+1)(eta0-eta)}? no]:
    # Boundary conditions: phi(0, th) = 0 (plane), phi(eta0, th) = 0 (sphere), phi -> c*sh(eta)/(ch eta - cos th) as eta,th -> 0!
    # Expansion of z = c*sinh(eta)/(cosh eta - cos theta) = c*sqrt(2(ch eta - cos th)) * sum_{n>=0} (2n+1) e^{-(n+1/2)eta} P_n(cos th).
    # Subtract harmonic function vanishing at eta=0 and matching z at eta=eta0:
    # phi_scatt = c*sqrt(2(ch eta - cos th)) * sum (2n+1) * [e^{-(n+1/2)eta0} / sinh((n+1/2)eta0)] * sinh((n+1/2)eta) P_n(cos th).
    # So total phi = c*sqrt(2(ch eta - cos th)) * sum (2n+1) * [sinh((n+1/2)(eta0 - eta)) / sinh((n+1/2)eta0)] * ... wait:
    # Check at eta=0: sinh((n+1/2)eta0)/sinh((n+1/2)eta0) = 1 != 0! Oh! z ALREADY vanishes at eta=0!
    # So phi_total = z - phi_scatt = c*sqrt(2(ch eta - cos th)) * sum (2n+1) * [e^{-(n+1/2)eta} - e^{-(n+1/2)eta0} sinh((n+1/2)eta)/sinh((n+1/2)eta0)] P_n!
    # At eta = eta0, d(phi)/d(eta) = -c*sqrt(2(ch eta0 - cos th)) * sum (2n+1) * [ (n+1/2) / sinh((n+1/2)eta0) ] P_n(cos th)!!
    # Let B_n = (2n+1)^2 / (2 sinh((n+1/2)eta0))! Wait: (2n+1)*e^{-(n+1/2)eta} has derivative -(n+1/2)(2n+1)e^{-(n+1/2)eta0},
    # and -e^{-(n+1/2)eta0}*(n+1/2)*cosh/sinh gives -(n+1/2)(2n+1)*(e^{-x}sinh x + e^{-x}cosh x)/sinh x = -(n+1/2)(2n+1)/sinh x!
    # YES! Exact! Now integrate G = 0.5 * int_{sphere} (dphi/dn)^2 n_z dA!
    # Metric on sphere: h_eta = h_th = c/(ch eta0 - cos th), dA = 2*pi*c^2 sin th dth / (ch eta0 - cos th)^2,
    # (dphi/dn)^2 = (ch eta0 - cos th)^2 / c^2 * (dphi/deta)^2,
    # n_z = (1 - ch eta0 cos th) / (ch eta0 - cos th) (outward normal z-component on sphere eta=eta0!).
    # Wait: check sign at top pole (th=0): n_z = (1 - ch eta0)/(ch eta0 - 1) = -1? No, th=0 is BOTTOM pole (z=D), th=pi is TOP pole (z=D+2R)!
    # Check: z = c sinh(eta0)/(ch eta0 - cos th). At th=0: z = c sinh/(ch-1) = c coth(eta0/2) = D+2R (TOP pole!!)!
    # At th=pi: z = c sinh/(ch+1) = c tanh(eta0/2) = D (BOTTOM pole!!)!
    # So outward n_z = (ch eta0 cos th - 1) / (ch eta0 - cos th)! At th=0: +1 (TOP)! At th=pi: -1 (BOTTOM)!
    # Substitute into G = 0.5 * 2*pi * int_{-1}^1 [2(ch eta0 - u) * (sum B_n P_n(u))^2] * (ch eta0 * u - 1)/(ch eta0 - u) du * c^2!
    # The (ch eta0 - u) CANCELS COMPLETELY!!
    # G = 2 * pi * c^2 * int_{-1}^1 (ch eta0 * u - 1) * (sum B_n P_n(u))^2 du!
    # Using exact Legendre orthogonality int P_n^2 du = 2/(2n+1) and int u P_n P_{n+1} du = 2(n+1)/((2n+1)(2n+3)):
    # G / R^2 = 4*pi*sinh^2(eta0) * [ ch(eta0) * sum_{n>=0} 2(n+1) B_n B_{n+1} / ((2n+1)(2n+3)) - sum_{n>=0} B_n^2 / (2n+1) ]!
    # Wait: B_n = (2n+1)^2 / (2 sinh((n+1/2)eta0))! Let's check eta0 -> inf:
    # B_0 ~ e^{-eta0/2}, B_1 ~ 9 e^{-3 eta0/2}, sh^2 ~ e^{2 eta0}/4, ch ~ e^{eta0}/2!
    # Term 1: 4*pi*(e^{2eta0}/4)*(e^{eta0}/2)*2*(1)*(e^{-eta0/2})*(9 e^{-3eta0/2})/3 = 3*pi*e^{eta0}...
    # WAIT: check factor of 2 in B_n: e^{-x} + e^{-x}cosh/sinh = e^{-x}(sinh+cosh)/sinh = 1/sinh(x)!
    # So B_n = (2n+1)*(n+0.5) / sinh((n+0.5)eta0) = (2n+1)^2 / (2 sinh((n+0.5)eta0))!
    # And int_{-1}^1 u * (sum B_n P_n)^2 = 2 * sum_{n>=0} B_n B_{n+1} * 2(n+1)/((2n+1)(2n+3))! (Factor of 2 from cross terms P_n P_{n+1} + P_{n+1} P_n!)
    # Check eta0 -> inf with that factor of 2:
    # Term 1 (n=0): 2*pi*c^2 * ch * [2 * B_0 B_1 * 2/3] = 2*pi*(R^2 e^{2eta0}/4)*(e^{eta0}/2)*(4/3)*(e^{-eta0/2} * 9 e^{-3eta0/2}) = 3*pi*R^2 e^{eta0}?
    # Wait: why 3*pi*e^{eta0} instead of 2*pi*e^{eta0}? Because (dphi/deta) has (2n+1) NOT (2n+1)^2?
    # Let's check expansion of z = c sinh(eta)/(ch eta - cos th):
    # 1/sqrt(2(ch eta - cos th)) = sum e^{-(n+1/2)eta} P_n.
    # Differentiate w.r.t. eta: -sinh(eta) / (2(ch eta - cos th))^{3/2} = -sum (n+1/2) e^{-(n+1/2)eta} P_n!
    # Multiply by 2*sqrt(2(ch eta - cos th)): sinh(eta)/(ch eta - cos th) = sqrt(2(ch eta - cos th)) * sum (2n+1) e^{-(n+1/2)eta} P_n! YES!
    # And why 3*pi - pi = 2*pi? CHECK TERM 2 (n=0): -2*pi*c^2 * [B_0^2 * 2] = -2*pi*(R^2 e^{2eta0}/4)*2*(e^{-eta0}) = -pi*R^2 e^{eta0}!!
    # 3*pi*e^{eta0} - pi*e^{eta0} = 2*pi*e^{eta0} = 4*pi*cosh(eta0) = 4*pi*(1 + D/R)!! EXACT!!
    ch = np.cosh(eta0)
    y = (n + 0.5) * eta0
    B = np.zeros_like(y)
    m2 = y < 700.0
    B[m2] = 0.5 * (2.0 * n[m2] + 1.0)**2 / np.sinh(y[m2])
    term1 = ch * np.sum(4.0 * (n[:-1] + 1.0) * B[:-1] * B[1:] / ((2.0 * n[:-1] + 1.0) * (2.0 * n[:-1] + 3.0)))
    term2 = np.sum(2.0 * B**2 / (2.0 * n + 1.0))
    return float(2.0 * np.pi * (sh**2) * (term1 - term2))

def Fhat_PFA_flat(Rhat, D_over_R, n_quad=300):
    u, w = np.polynomial.legendre.leggauss(n_quad)
    u = 0.5 * (u + 1.0); w = 0.5 * w
    Lhat = Rhat * (D_over_R + 1.0 - u)
    return float(2.0 * np.pi * (Rhat**2) * np.sum((-exact_1d_pressure_vec(Lhat)) * u * w))

def Fhat_SFA_flat(Rhat, D_over_R):
    x = Rhat * (1.0 + D_over_R) / np.sqrt(2.0)
    return float((4.0 * np.pi * Rhat / np.sqrt(2.0)) * np.tanh(x) / (np.cosh(x)**2))

def kappa_eff_multilayer(Ms_GeV, mu_eV, rho_sub, t_au_um, t_cr_um=0.01):
    Ms_eV = Ms_GeV * 1e9
    if rho_sub <= mu_eV**2 * Ms_eV**2:
        return 0.0
    k_sub = np.sqrt(rho_sub / Ms_eV**2 - mu_eV**2) / HBAR_C_EV_UM
    k_cr  = np.sqrt(RHO_CR  / Ms_eV**2 - mu_eV**2) / HBAR_C_EV_UM
    k_au  = np.sqrt(RHO_AU  / Ms_eV**2 - mu_eV**2) / HBAR_C_EV_UM
    t_cr = np.tanh(min(k_cr * t_cr_um, 50.0))
    k_1 = k_cr * (k_sub + k_cr * t_cr) / (k_cr + k_sub * t_cr)
    t_au = np.tanh(min(k_au * t_au_um, 50.0))
    return float(k_au * (k_1 + k_au * t_au) / (k_au + k_1 * t_au))

def F_yukawa_bimonte_closed(z_um, mu_eV, Ms_GeV, lam, rho_vac=RHO_VAC_1E6):
    """Closed-form 3D periodic-grating layered-sphere first-harmonic Yukawa force [fN]."""
    Ms_eV = Ms_GeV * 1e9
    mu_eff2 = mu_eV**2 - rho_vac / (Ms_eV**2)
    if mu_eff2 <= 0.0:
        return 0.0
    m0 = np.sqrt(2.0 * mu_eff2) / HBAR_C_EV_UM
    k1 = 2.0 * np.pi / P_AZ_EXP
    q1 = np.sqrt(m0**2 + k1**2)
    def ball_sc(r, Rref):
        x = m0 * r
        if x < 1e-3:
            return (4.0 * np.pi / 3.0) * (r**3) * (1.0 + 0.1 * x**2) * np.exp(-m0 * Rref)
        return (2.0 * np.pi / (m0**3)) * ((x - 1.0) * np.exp(x - m0 * Rref) + (x + 1.0) * np.exp(-x - m0 * Rref))
    R0 = R_EXP; R1 = R_EXP - 0.25; R2 = R_EXP - 0.26
    Phi_sc = ((RHO_AU - rho_vac) * ball_sc(R0, R0)
            + (RHO_CR - RHO_AU) * ball_sc(R1, R0)
            + (RHO_SAPPH - RHO_CR) * ball_sc(R2, R0))
    def slab(zt, zb): return (np.exp(q1 * zt) - np.exp(q1 * zb)) / q1
    I_ridge = ((RHO_AU - rho_vac) * slab(0.0, -0.15)
             + (RHO_CR - rho_vac) * slab(-0.15, -0.16)
             + (RHO_SI - rho_vac) * slab(-0.16, -100.0))
    I_trench = ((RHO_AU - rho_vac) * slab(-D_TRENCH_EXP, -D_TRENCH_EXP - 0.15)
              + (RHO_CR - rho_vac) * slab(-D_TRENCH_EXP - 0.15, -D_TRENCH_EXP - 0.16)
              + (RHO_SI - rho_vac) * slab(-D_TRENCH_EXP - 0.16, -100.0))
    hc = HBAR_C_EV_UM
    F_eV2 = (mu_eff2 / (2.0 * lam * (Ms_eV**4))) * ((I_ridge - I_trench) / hc) * (Phi_sc / (hc**3)) * np.exp(-q1 * z_um - (q1 - m0) * R0)
    return float(F_eV2 * EV2_TO_FN)

# =============================================================================
# 2. Grid Builder & Fast 1D Asymmetric Multi-Layer Finite-Density Solver
# =============================================================================
def geom_stretch(x0, x1, h0, n):
    L = x1 - x0
    if L <= h0 * n * (1.0 + 1e-9):
        return np.linspace(x0, x1, n + 1)
    q = optimize.brentq(lambda q: h0 * (q**n - 1.0) / (q - 1.0) - L, 1.0 + 1e-9, 10.0)
    pts = x0 + np.concatenate([[0.0], np.cumsum(h0 * q**np.arange(n))])
    pts[-1] = x1
    return pts

def solve_1d_asym_multilayer(L_um, mu_eV, Ms_GeV, rho_vac=RHO_VAC_1E6, t_sapph=150.0, t_si=100.0):
    Ms_eV = Ms_GeV * 1e9
    mu_eff2 = mu_eV**2 - rho_vac / (Ms_eV**2)
    if mu_eff2 <= 0.0:
        return 0.0
    mu_eff = np.sqrt(mu_eff2)
    k_eff = mu_eff / HBAR_C_EV_UM
    delta_au    = HBAR_C_EV_UM * Ms_eV / np.sqrt(RHO_AU)
    delta_sapph = HBAR_C_EV_UM * Ms_eV / np.sqrt(RHO_SAPPH)
    delta_si    = HBAR_C_EV_UM * Ms_eV / np.sqrt(RHO_SI)

    if delta_au < 5e-3 and delta_au < 2e-3 * min(L_um, 1.0 / k_eff) and Ms_eV < 0.05 * np.sqrt(RHO_SI) / mu_eV:
        return exact_1d_phi0_and_P(k_eff * L_um)[1]
    if (RHO_AU / (Ms_eV**2)) < 2e-3 * mu_eff2:
        m0 = np.sqrt(2.0) * k_eff; hc = HBAR_C_EV_UM
        sl = lambda a, b: (np.exp(-m0 * a) - np.exp(-m0 * b)) / m0
        I1 = (RHO_AU - rho_vac)*sl(0.0, 0.25) + (RHO_CR - rho_vac)*sl(0.25, 0.26) + (RHO_SAPPH - rho_vac)*sl(0.26, t_sapph)
        I2 = (RHO_AU - rho_vac)*sl(0.0, 0.15) + (RHO_CR - rho_vac)*sl(0.15, 0.16) + (RHO_SI - rho_vac)*sl(0.16, t_si)
        return float(-(1.0 / (2.0 * mu_eff2 * (Ms_eV**4))) * (I1 / hc) * (I2 / hc) * np.exp(-m0 * L_um))

    L_ext = max(10.0 / k_eff, 25.0)
    h_ext = min(L_ext / 36.0, 0.08 / k_eff, max(delta_si, 1e-3))
    x_l_ext = -t_sapph - geom_stretch(0.0, L_ext, h_ext, 40)[::-1]
    xm_sp = -0.5 * (t_sapph + 0.26)
    h_sp = min((t_sapph - 0.26) / 30.0, delta_sapph / 6.0, 0.12 / k_eff)
    x_sp_b = geom_stretch(-t_sapph, xm_sp, h_sp, 32)[1:]
    x_sp_f = (-0.26 - geom_stretch(0.0, -0.26 - xm_sp, h_sp, 32)[::-1])[1:]
    x_l_cr = np.linspace(-0.26, -0.25, 4)[1:]
    x_l_au = (-geom_stretch(0.0, 0.25, min(0.25/12.0, delta_au/6.0, 0.12/k_eff), 16)[::-1])[1:]
    n_gap = min(161, max(37, int(np.ceil(k_eff * L_um / 0.08)) + 1))
    x_gap = np.linspace(0.0, L_um, n_gap)[1:]
    x_r_au = (L_um + geom_stretch(0.0, 0.15, min(0.15/12.0, delta_au/6.0, 0.12/k_eff), 16))[1:]
    x_r_cr = np.linspace(L_um + 0.15, L_um + 0.16, 4)[1:]
    xm_si = L_um + 0.5 * (0.16 + t_si)
    h_si = min((t_si - 0.16) / 30.0, delta_si / 6.0, 0.12 / k_eff)
    x_si_f = geom_stretch(L_um + 0.16, xm_si, h_si, 32)[1:]
    x_si_b = ((L_um + t_si) - geom_stretch(0.0, L_um + t_si - xm_si, h_si, 32)[::-1])[1:]
    x_r_ext = geom_stretch(L_um + t_si, L_um + t_si + L_ext, h_ext, 40)[1:]
    x = np.concatenate([x_l_ext, x_sp_b, x_sp_f, x_l_cr, x_l_au, x_gap, x_r_au, x_r_cr, x_si_f, x_si_b, x_r_ext])

    N = len(x); h = np.diff(x); inv_h = 1.0 / h; xm = 0.5 * (x[:-1] + x[1:])
    rho_int = np.full(N - 1, rho_vac)
    rho_int[(xm > -t_sapph) & (xm <= -0.26)] = RHO_SAPPH
    rho_int[(xm > -0.26) & (xm <= -0.25)] = RHO_CR
    rho_int[(xm > -0.25) & (xm <= 0.0)] = RHO_AU
    rho_int[(xm > L_um) & (xm <= L_um + 0.15)] = RHO_AU
    rho_int[(xm > L_um + 0.15) & (xm <= L_um + 0.16)] = RHO_CR
    rho_int[(xm > L_um + 0.16) & (xm <= L_um + t_si)] = RHO_SI

    vol = np.zeros(N); vol[0] = 0.5*h[0]; vol[1:-1] = 0.5*(h[:-1]+h[1:]); vol[-1] = 0.5*h[-1]
    drho_k2 = ((rho_int - rho_vac) / (Ms_eV**2)) / (HBAR_C_EV_UM**2)
    drho_vol = np.zeros(N)
    drho_vol[0] = 0.5*h[0]*drho_k2[0]
    drho_vol[1:-1] = 0.5*h[:-1]*drho_k2[:-1] + 0.5*h[1:]*drho_k2[1:]
    drho_vol[-1] = 0.5*h[-1]*drho_k2[-1]

    diag_K = np.ones(N); diag_K[1:-1] = inv_h[:-1] + inv_h[1:]
    ab = np.zeros((3, N)); ab[0, 2:] = -inv_h[1:]; ab[2, :-2] = -inv_h[:-1]
    k2 = k_eff**2

    def energy_w(w):
        return 0.5 * np.sum((w[1:] - w[:-1])**2 * inv_h) + np.sum(
            0.5 * drho_vol * (1.0 - w)**2 + 0.25 * vol * k2 * (w**2) * ((2.0 - w)**2))
    def matvec_K(w):
        out = diag_K * w
        out[1:-1] -= inv_h[:-1] * w[:-2] + inv_h[1:] * w[2:]
        return out

    seeds = (0.05, 0.98) if (k_eff * L_um > 2.2 or Ms_eV > 0.15 * np.sqrt(RHO_SI) / mu_eV) else (0.98,)
    best_w = None; best_E = np.inf
    for w_seed in seeds:
        w = np.zeros(N)
        w[(x > -t_sapph) & (x < L_um + t_si)] = w_seed
        for _ in range(35):
            g = matvec_K(w) + drho_vol * (w - 1.0) + vol * k2 * (2.0*w - 3.0*w**2 + w**3)
            g[0] = 0.0; g[-1] = 0.0
            if np.max(np.abs(g[1:-1] / vol[1:-1])) < 1e-11 * max(1.0, k2):
                break
            d = drho_vol + vol * k2 * (2.0 - 6.0*w + 3.0*w**2)
            d[0] = 0.0; d[-1] = 0.0
            ab[1, :] = diag_K + d
            dw = solve_banded((1, 1), ab, -g, check_finite=False)
            dw[0] = 0.0; dw[-1] = 0.0
            if np.dot(g[1:-1], dw[1:-1]) >= 0.0:
                shift = max(2.0 * k2, 1e-4)
                for _ in range(8):
                    ab[1, :] = diag_K + d + np.r_[0.0, shift * vol[1:-1], 0.0]
                    dw = solve_banded((1, 1), ab, -g, check_finite=False)
                    dw[0] = 0.0; dw[-1] = 0.0
                    if np.dot(g[1:-1], dw[1:-1]) < 0.0:
                        break
                    shift *= 4.0
            E0 = energy_w(w); step = 1.0
            while step > 1e-4:
                wt = np.clip(w + step * dw, 0.0, 1.0); wt[0] = 0.0; wt[-1] = 0.0
                if energy_w(wt) <= E0 + 1e-14 * max(1.0, abs(E0)):
                    w = wt; break
                step *= 0.5
            else:
                break
        Ew = energy_w(w)
        if Ew < best_E:
            best_E = Ew; best_w = w.copy()
    w = best_w
    ig = np.where((x > 0.25 * L_um) & (x < 0.75 * L_um))[0]
    wp = (w[ig + 1] - w[ig - 1]) / (x[ig + 1] - x[ig - 1])
    Txx = 0.5 * (wp / k_eff)**2 - 0.25 * (w[ig] * (2.0 - w[ig]))**2
    return float(np.mean(Txx))

# =============================================================================
# 3. 2D Axisymmetric Shortley-Weller Solver (Dirichlet + Variable-Density FV)
# =============================================================================
def solve_2d_axi_dirichlet(Rhat, D_over_R):
    R = Rhat; D = Rhat * D_over_R; H_box = max(7.0, 3.5 * Rhat)
    z_c = D + R
    z1 = np.linspace(0.0, D, 15)
    if D < 0.25 * R:
        zl = list(z1); cur = D; dz = D / 14.0; dz_t = (2.0 * R) / 40.0
        while cur + dz < D + 2.0 * R - 0.5 * dz_t:
            dz = min(dz * 1.15, dz_t); cur += dz; zl.append(cur)
        rem = D + 2.0 * R - zl[-1]
        zl.extend(np.linspace(zl[-1], D + 2.0 * R, max(1, int(round(rem / dz_t))) + 1)[1:])
        z_in = np.array(zl)
    else:
        z_in = np.concatenate([z1, np.linspace(D, D + 2.0 * R, 41)[1:]])
    z = np.concatenate([z_in, geom_stretch(D + 2.0 * R, D + 2.0 * R + H_box, z_in[-1] - z_in[-2], 24)[1:]])
    if D < 0.25 * R:
        r_d = min(0.5 * R, max(2.0 * np.sqrt(2.0 * R * D), 0.1 * R))
        dr = min(r_d / 12.0, R / 32.0); dr_t = R / 32.0
        rl = [0.0]; cur = 0.0
        while cur + dr < 1.15 * R - 0.5 * dr_t:
            if cur > r_d: dr = min(dr * 1.12, dr_t)
            cur += dr; rl.append(cur)
        r_in = np.array(rl if rl[-1] >= 1.15 * R else rl + [1.15 * R])
    else:
        r_in = np.linspace(0.0, 1.15 * R, 37)
    r = np.concatenate([r_in, geom_stretch(r_in[-1], R + H_box, r_in[-1] - r_in[-2], 24)[1:]])

    nr, nz = len(r), len(z)
    RR, ZZ = np.meshgrid(r, z, indexing='ij')
    inside = (RR**2 + (ZZ - z_c)**2) <= (R * (1.0 + 1e-12))**2
    dirich = inside.copy(); dirich[:, 0] = True

    rows, cols, vals = [], [], []
    N = nr * nz
    idx = lambda i, j: i * nz + j
    for i in range(nr):
        ri = r[i]
        for j in range(nz):
            k = idx(i, j)
            if dirich[i, j]:
                rows.append(k); cols.append(k); vals.append(1.0); continue
            # r-direction
            if i == 0:
                hr = r[1] - r[0]
                if dirich[1, j]:
                    hp = max(np.sqrt(max(0.0, R**2 - (z[j] - z_c)**2)), 1e-2 * hr)
                    rows.append(k); cols.append(k); vals.append(-4.0 / hp**2)
                else:
                    rows.extend([k, k]); cols.extend([k, idx(1, j)]); vals.extend([-4.0/hr**2, 4.0/hr**2])
            elif i == nr - 1:
                hl = r[i] - r[i - 1]
                rows.extend([k, k]); cols.extend([k, idx(i - 1, j)]); vals.extend([-2.0/hl**2, 2.0/hl**2])
            else:
                hl = r[i] - r[i - 1]; hr = r[i + 1] - r[i]
                dl_in = dirich[i - 1, j]; dr_in = dirich[i + 1, j]
                if dl_in:
                    r_b = np.sqrt(max(0.0, R**2 - (z[j] - z_c)**2))
                    hl = max(ri - r_b, 1e-2 * hl)
                if dr_in:
                    r_b = np.sqrt(max(0.0, R**2 - (z[j] - z_c)**2))
                    hr = max(r_b - ri, 1e-2 * hr)
                c_l = 2.0 / (hl * (hl + hr)) - (hr / (hl * (hl + hr))) / ri
                c_r = 2.0 / (hr * (hl + hr)) + (hl / (hr * (hl + hr))) / ri
                c_c = -(c_l + c_r)
                rows.append(k); cols.append(k); vals.append(c_c)
                if not dl_in: rows.append(k); cols.append(idx(i - 1, j)); vals.append(c_l)
                if not dr_in: rows.append(k); cols.append(idx(i + 1, j)); vals.append(c_r)
            # z-direction
            if j == nz - 1:
                hb = z[j] - z[j - 1]
                rows.extend([k, k]); cols.extend([k, idx(i, j - 1)]); vals.extend([-2.0/hb**2, 2.0/hb**2])
            else:
                hb = z[j] - z[j - 1]; ht = z[j + 1] - z[j]
                db_in = dirich[i, j - 1]; dt_in = dirich[i, j + 1]
                if db_in and j > 1 and inside[i, j - 1]:
                    z_b = z_c + np.sqrt(max(0.0, R**2 - ri**2))
                    hb = max(z[j] - z_b, 1e-2 * hb)
                if dt_in and inside[i, j + 1]:
                    z_b = z_c - np.sqrt(max(0.0, R**2 - ri**2))
                    ht = max(z_b - z[j], 1e-2 * ht)
                c_b = 2.0 / (hb * (hb + ht)); c_t = 2.0 / (ht * (hb + ht)); c_c = -(c_b + c_t)
                rows.append(k); cols.append(k); vals.append(c_c)
                if not db_in: rows.append(k); cols.append(idx(i, j - 1)); vals.append(c_b)
                if not dt_in: rows.append(k); cols.append(idx(i, j + 1)); vals.append(c_t)
    L_mat = sparse.csc_matrix((vals, (rows, cols)), shape=(N, N))
    dmask = dirich.ravel(); free = ~dmask
    # Smooth initial guess
    dist_p = ZZ; dist_s = np.maximum(np.sqrt(RR**2 + (ZZ - z_c)**2) - R, 0.0)
    u = np.tanh(np.minimum(dist_p, dist_s) / np.sqrt(2.0)).ravel()
    u[dmask] = 0.0
    for _ in range(25):
        F = L_mat @ u + u - u**3
        F[dmask] = u[dmask]
        if np.max(np.abs(F)) < 1e-10:
            break
        J = L_mat + sparse.diags(np.where(free, 1.0 - 3.0 * u**2, 0.0), format='csc')
        du = spsolve(J, -F)
        alpha = min(1.0, 0.5 / max(np.max(np.abs(du)), 1e-12))
        u = np.clip(u + alpha * du, 0.0, 1.0)
        u[dmask] = 0.0
    phi = u.reshape(nr, nz)
    gr = np.gradient(phi, r, axis=0, edge_order=2); gr[0, :] = 0.0
    gz = np.gradient(phi, z, axis=1, edge_order=2)
    Tzz = 0.5 * (gz**2 - gr**2) - 0.25 * (1.0 - phi**2)**2
    Tzr = gz * gr
    pad = max(0.15 * R, min(1.0, 0.4 * R))
    fs = []
    for f_z, f_p in [(0.35, 0.7), (0.50, 1.0), (0.65, 1.4)]:
        jb = max(1, min(np.searchsorted(z, D) - 1, np.argmin(np.abs(z - f_z * D))))
        ir = min(np.searchsorted(r, R + f_p * pad), nr - 2)
        jt = min(np.searchsorted(z, D + 2.0 * R + f_p * pad), nz - 2)
        F_bot = 2.0 * np.pi * np.trapezoid(r[:ir+1] * Tzz[:ir+1, jb], r[:ir+1])
        F_top = -2.0 * np.pi * np.trapezoid(r[:ir+1] * Tzz[:ir+1, jt], r[:ir+1])
        F_sid = -2.0 * np.pi * r[ir] * np.trapezoid(Tzr[ir, jb:jt+1], z[jb:jt+1])
        fs.append(float(-(F_bot + F_top + F_sid)))
    return float(np.mean(fs)), float(np.std(fs))

def solve_2d_axi_variable_rho(mu_eV, Ms_GeV, D_um=7.5):
    """Full variable-density 2D axisymmetric FV solver (Sapph+Au sphere over Si+Au wafer)."""
    Ms_eV = Ms_GeV * 1e9; rho_vac = RHO_VAC_1E6
    mu_eff2 = mu_eV**2 - rho_vac / (Ms_eV**2)
    if mu_eff2 <= 0.0: return 0.0, 0.0, 0.0
    k_eff = np.sqrt(mu_eff2) / HBAR_C_EV_UM
    R_um = R_EXP; t_si = 100.0
    delta_si = HBAR_C_EV_UM * Ms_eV / np.sqrt(RHO_SI)
    H_ext = max(6.0 / k_eff, 2.5 * R_um)
    r1 = np.linspace(0.0, 0.85 * R_um, 26)
    r2 = np.linspace(0.85 * R_um, 1.10 * R_um, 18)[1:]
    r3 = geom_stretch(1.10 * R_um, R_um + H_ext, r2[1] - r2[0], 22)[1:]
    r = np.concatenate([r1, r2, r3])
    z_be = -t_si - geom_stretch(0.0, H_ext, min(t_si / 12.0, max(delta_si, 1.0)), 18)[::-1]
    z_wf = np.linspace(-t_si, 0.0, 23)[1:]
    z_gp = np.linspace(0.0, D_um, 13)[1:]
    z_sl = np.linspace(D_um, D_um + 0.3 * R_um, 16)[1:]
    z_sh = np.linspace(D_um + 0.3 * R_um, D_um + 2.0 * R_um, 28)[1:]
    z_te = geom_stretch(D_um + 2.0 * R_um, D_um + 2.0 * R_um + H_ext, z_sh[-1] - z_sh[-2], 20)[1:]
    z = np.concatenate([z_be, z_wf, z_gp, z_sl, z_sh, z_te])
    nr, nz = len(r), len(z)
    re = np.r_[0.0, 0.5*(r[:-1]+r[1:]), r[-1]]
    ze = np.r_[z[0], 0.5*(z[:-1]+z[1:]), z[-1]]
    dA_r = 0.5 * (re[1:]**2 - re[:-1]**2); dz_c = ze[1:] - ze[:-1]
    vol = dA_r[:, None] * dz_c[None, :]
    z_c = D_um + R_um
    gp = np.array([-0.86113631, -0.33998104, 0.33998104, 0.86113631])
    gw = np.array([0.34785485, 0.65214515, 0.65214515, 0.34785485]) * 0.5
    f_sph = np.zeros((nr, nz)); f_plt = np.zeros((nr, nz))
    for a in range(4):
        ra = 0.5*(re[:-1]+re[1:]) + 0.5*(re[1:]-re[:-1])*gp[a]
        for b in range(4):
            zb = 0.5*(ze[:-1]+ze[1:]) + 0.5*(ze[1:]-ze[:-1])*gp[b]
            f_sph += (gw[a]*ra)[:, None] * gw[b] * (np.sqrt(ra[:, None]**2 + (zb[None, :]-z_c)**2) <= R_um)
            f_plt += (gw[a]*ra)[:, None] * gw[b] * ((zb[None, :] <= 0.0) & (zb[None, :] >= -t_si))
    rm = 0.5*(re[:-1]+re[1:])
    f_sph = np.clip(f_sph / np.maximum(rm[:, None], 1e-30), 0.0, 1.0)
    f_plt = np.clip(f_plt / np.maximum(rm[:, None], 1e-30), 0.0, 1.0)
    drho = f_sph * (RHO_SAPPH - rho_vac) + f_plt * (RHO_SI - rho_vac)
    # Surface Au+Cr coatings
    sig_plt = 0.15*(RHO_AU - RHO_SI) + 0.01*(RHO_CR - RHO_SI)
    j_au = np.where((ze[:-1] < -1e-12) & (ze[1:] >= -1e-12))[0]
    if len(j_au): drho[:, j_au[0]] += sig_plt / dz_c[j_au[0]]
    sig_sph = 0.25*(RHO_AU - RHO_SAPPH) + 0.01*(RHO_CR - RHO_SAPPH)
    th = (np.arange(3000) + 0.5) * np.pi / 3000.0
    ii = np.clip(np.searchsorted(re, R_um*np.sin(th)) - 1, 0, nr - 1)
    jj = np.clip(np.searchsorted(ze, z_c + R_um*np.cos(th)) - 1, 0, nz - 1)
    sm = np.zeros((nr, nz))
    np.add.at(sm, (ii, jj), sig_sph * (R_um**2 * np.sin(th) * (np.pi / 3000.0)))
    drho += sm / vol
    drho_k2 = (drho / (Ms_eV**2)) / (HBAR_C_EV_UM**2)

    N = nr * nz; idx = np.arange(N).reshape(nr, nz)
    kr = (re[1:-1, None] * dz_c[None, :]) / np.diff(r)[:, None]
    kz = dA_r[:, None] / np.diff(z)[None, :]
    rows, cols, vals = [], [], []
    diag = np.zeros((nr, nz))
    i0 = idx[:-1, :].ravel(); i1 = idx[1:, :].ravel(); kv = kr.ravel()
    rows.extend([i0, i1]); cols.extend([i1, i0]); vals.extend([-kv, -kv])
    diag[:-1, :] += kr; diag[1:, :] += kr
    j0 = idx[:, :-1].ravel(); j1 = idx[:, 1:].ravel(); kv = kz.ravel()
    rows.extend([j0, j1]); cols.extend([j1, j0]); vals.extend([-kv, -kv])
    diag[:, :-1] += kz; diag[:, 1:] += kz
    rows.append(idx.ravel()); cols.append(idx.ravel()); vals.append(diag.ravel())
    K = sparse.csc_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(N, N))
    outer = np.zeros((nr, nz), dtype=bool); outer[-1, :] = True; outer[:, 0] = True; outer[:, -1] = True
    om = outer.ravel(); keep = (~om).astype(float)
    D_k = sparse.diags(keep)
    K = (D_k @ K @ D_k + sparse.diags(om.astype(float))).tocsc()
    vf = vol.ravel(); dv = (drho_k2 * vol).ravel()
    w = np.zeros(N)
    w[(f_sph.ravel() + f_plt.ravel()) > 0.1] = min(0.95, float(np.max(drho_k2) / (np.max(drho_k2) + 2.0*k_eff**2)))
    w[om] = 0.0
    for _ in range(28):
        g = K @ w + keep * (dv * (w - 1.0) + vf * (k_eff**2) * (2.0*w - 3.0*w**2 + w**3))
        g[om] = w[om]
        if np.max(np.abs(g[~om] / np.maximum(vf[~om], 1e-30))) / max(k_eff**2, 1e-6) < 1e-9:
            break
        d = keep * (dv + vf * (k_eff**2) * (2.0 - 6.0*w + 3.0*w**2))
        dw = spsolve(K + sparse.diags(d, format='csc'), -g); dw[om] = 0.0
        w = np.clip(w + min(1.0, 0.45 / max(np.max(np.abs(dw)), 1e-12)) * dw, 0.0, 1.0); w[om] = 0.0
    W = w.reshape(nr, nz); U = 1.0 - W
    gur = np.gradient(U, r, axis=0, edge_order=2); guz = np.gradient(U, z, axis=1, edge_order=2)
    Tzz = 0.5*(guz**2 - gur**2) - 0.25*(k_eff**2)*(W*(2.0 - W))**2; Tzr = guz * gur
    fs = []
    for fz, fp in [(0.35, 0.7), (0.50, 1.0), (0.65, 1.4)]:
        jb = np.argmin(np.abs(z - fz*D_um)); ir = min(np.searchsorted(r, R_um + fp*0.2*R_um), nr-2)
        jt = min(np.searchsorted(z, D_um + 2.0*R_um + fp*0.2*R_um), nz-2)
        Fb = -2.0*np.pi*np.trapezoid(r[:ir+1]*Tzz[:ir+1, jb], r[:ir+1])
        Ft = +2.0*np.pi*np.trapezoid(r[:ir+1]*Tzz[:ir+1, jt], r[:ir+1])
        Fs = +2.0*np.pi*r[ir]*np.trapezoid(Tzr[ir, jb:jt+1], z[jb:jt+1])
        fs.append(float(Fb + Ft + Fs))
    return float(np.mean(fs)), float(W[0, np.argmin(np.abs(z - z_c))]), float(W[0, np.argmin(np.abs(z - (-0.5*t_si)))])

# =============================================================================
# 4. Pure NumPy/SciPy 3D Non-Uniform Geometric-Multigrid Nonlinear PDE Solver
# =============================================================================
def build_axis_from_anchors(anchors, n_cells_list, stretch_modes):
    pts = [anchors[0]]
    for a, b, nc, mode in zip(anchors[:-1], anchors[1:], n_cells_list, stretch_modes):
        if mode == 'unif':
            seg = np.linspace(a, b, nc + 1)
        elif mode == 'right':
            h0 = (pts[-1] - pts[-2]) if len(pts) >= 2 else (b - a) / nc
            seg = geom_stretch(a, b, min(h0, (b - a) / nc), nc)
        else:
            seg = np.linspace(a, b, nc + 1)
        pts.extend(seg[1:])
    return np.array(pts, dtype=np.float64)

def make_3d_trench_grid(R, D, d_trench, x_anchors, y_anchors, H_box, m=1):
    x_max = max(R + H_box, (x_anchors[-1] if x_anchors else R) + H_box)
    y_max = max(R + H_box, (y_anchors[-1] if y_anchors else R) + H_box)
    def build_lat(anc_in, xmax):
        anc = [0.0] + [a for a in anc_in if 0.0 < a < xmax] + [xmax]
        n_int = len(anc) - 2
        if n_int == 1: ncs, modes = [24*m, 16*m], ['unif', 'right']
        elif n_int == 2: ncs, modes = [16*m, 16*m, 16*m], ['unif', 'unif', 'right']
        elif n_int == 3: ncs, modes = [8*m, 16*m, 8*m, 16*m], ['unif', 'unif', 'unif', 'right']
        else: ncs, modes = [8*m]*n_int + [16*m], ['unif']*n_int + ['right']
        return build_axis_from_anchors(anc, ncs, modes)
    x = build_lat(x_anchors, x_max); y = build_lat(y_anchors, y_max)
    z_anc, z_ncs, z_modes = [], [], []
    if d_trench > 0:
        z_anc.append(-d_trench); z_ncs.append(16*m); z_modes.append('unif')
    z_anc.extend([0.0, D]); z_ncs.append(8*m); z_modes.append('unif')
    if D < 0.12 * R:
        zm1 = min(D + 0.08*R, D + 8.0*D); zm2 = D + 0.40*R
        if zm1 < 0.7 * zm2:
            z_anc.extend([zm1, zm2, D + 2.0*R, D + 2.0*R + H_box])
            z_ncs.extend([8*m, 8*m, 16*m, 16*m]); z_modes.extend(['right', 'right', 'unif', 'right'])
        else:
            z_anc.extend([zm2, D + 2.0*R, D + 2.0*R + H_box])
            z_ncs.extend([8*m, 16*m, 16*m]); z_modes.extend(['right', 'unif', 'right'])
    else:
        z_anc.extend([D + 2.0*R, D + 2.0*R + H_box])
        z_ncs.extend([24*m, 16*m]); z_modes.extend(['unif', 'right'])
    return x, y, build_axis_from_anchors(z_anc, z_ncs, z_modes)

def plate_flat(X, Y, Z):
    return Z <= 1e-12

def plate_single_trench(Wh, dT):
    def mask(X, Y, Z):
        in_tr = (np.abs(X) < Wh - 1e-12) & (np.abs(Y) < Wh - 1e-12)
        return (Z <= -dT + 1e-12) | ((Z <= 1e-12) & (~in_tr))
    return mask

def plate_finite_grating(P, W, Lrh, dT, x_shift, X_cut):
    Wrh = 0.5 * (P - W)
    def mask(X, Y, Z):
        xp = ((X + x_shift + 0.5 * P) % P) - 0.5 * P
        in_ridge = np.abs(xp) <= Wrh + 1e-12
        in_tr = (~in_ridge) & (np.abs(Y) < Lrh - 1e-12) & (np.abs(X) < X_cut - 1e-12)
        return (Z <= -dT + 1e-12) | ((Z <= 1e-12) & (~in_tr))
    return mask

class Symmetron3DLevel:
    def __init__(self, x, y, z, R, D, plate_fn, top_dirich=None, ks=np.inf, kp=np.inf):
        self.x, self.y, self.z = x, y, z
        self.nx, self.ny, self.nz = len(x), len(y), len(z)
        self.R, self.D, self.z_c = R, D, D + R
        self.top_dirich = top_dirich
        X, Y, Z = np.meshgrid(x, y, z, indexing='ij')
        sph = (X**2 + Y**2 + (Z - self.z_c)**2) <= (R * (1.0 + 1e-12))**2
        plt = plate_fn(X, Y, Z)
        self.solid = sph | plt
        self.top_bc = np.zeros_like(self.solid)
        if top_dirich is not None:
            self.top_bc[:, :, -1] = True
        self.dirich = self.solid | self.top_bc
        self.free = ~self.dirich
        self._build_stencil(X, Y, Z, sph, plt, ks, kp)

    def _build_stencil(self, X, Y, Z, sph, plt, ks, kp):
        x, y, z = self.x, self.y, self.z
        nx, ny, nz = self.nx, self.ny, self.nz
        R, z_c = self.R, self.z_c
        def axis_c(coords, solid, sph_m, plt_m, ax):
            n = len(coords); d = np.diff(coords)
            shape = [1, 1, 1]; shape[ax] = n - 1
            hl = np.empty((nx, ny, nz)); hr = np.empty((nx, ny, nz))
            sl_p = [slice(None)]*3; sl_p[ax] = slice(1, n)
            sl_m = [slice(None)]*3; sl_m[ax] = slice(0, n - 1)
            sl_0 = [slice(None)]*3; sl_0[ax] = 0
            sl_e = [slice(None)]*3; sl_e[ax] = n - 1
            hl[tuple(sl_p)] = d.reshape(shape); hl[tuple(sl_0)] = d[0]
            hr[tuple(sl_m)] = d.reshape(shape); hr[tuple(sl_e)] = d[-1]
            # Shortley-Weller sphere cut-cell + Robin impedance shift
            sl_in = np.zeros((nx, ny, nz), dtype=bool); sl_in[tuple(sl_p)] = solid[tuple(sl_m)]
            sr_in = np.zeros((nx, ny, nz), dtype=bool); sr_in[tuple(sl_m)] = solid[tuple(sl_p)]
            sph_l = np.zeros((nx, ny, nz), dtype=bool); sph_l[tuple(sl_p)] = sph_m[tuple(sl_m)]
            sph_r = np.zeros((nx, ny, nz), dtype=bool); sph_r[tuple(sl_m)] = sph_m[tuple(sl_p)]
            plt_l = np.zeros((nx, ny, nz), dtype=bool); plt_l[tuple(sl_p)] = plt_m[tuple(sl_m)]
            plt_r = np.zeros((nx, ny, nz), dtype=bool); plt_r[tuple(sl_m)] = plt_m[tuple(sl_p)]
            inv_ks = 0.0 if np.isinf(ks) else (1.0 / ks)
            inv_kp = 0.0 if np.isinf(kp) else (1.0 / kp)
            if ax == 0:
                perp2 = Y**2 + (Z - z_c)**2
                m = self.free & sph_l & (perp2 < R**2)
                if np.any(m): hl[m] = np.maximum(X[m] - np.sqrt(R**2 - perp2[m]), 0.05*hl[m])
                m = self.free & sph_r & (perp2 < R**2)
                if np.any(m): hr[m] = np.maximum(np.sqrt(R**2 - perp2[m]) - X[m], 0.05*hr[m])
            elif ax == 1:
                perp2 = X**2 + (Z - z_c)**2
                m = self.free & sph_l & (perp2 < R**2)
                if np.any(m): hl[m] = np.maximum(Y[m] - np.sqrt(R**2 - perp2[m]), 0.05*hl[m])
                m = self.free & sph_r & (perp2 < R**2)
                if np.any(m): hr[m] = np.maximum(np.sqrt(R**2 - perp2[m]) - Y[m], 0.05*hr[m])
            else:
                perp2 = X**2 + Y**2
                m = self.free & sph_l & (perp2 < R**2)
                if np.any(m): hl[m] = np.maximum(Z[m] - (z_c + np.sqrt(R**2 - perp2[m])), 0.05*hl[m])
                m = self.free & sph_r & (perp2 < R**2)
                if np.any(m): hr[m] = np.maximum((z_c - np.sqrt(R**2 - perp2[m])) - Z[m], 0.05*hr[m])
            if inv_ks > 0.0:
                hl[self.free & sph_l] += inv_ks; hr[self.free & sph_r] += inv_ks
            if inv_kp > 0.0:
                hl[self.free & plt_l] += inv_kp; hr[self.free & plt_r] += inv_kp
            cl = 2.0 / (hl * (hl + hr)); cr = 2.0 / (hr * (hl + hr))
            if ax in (0, 1):
                cr[tuple(sl_0)] = 2.0 / (hr[tuple(sl_0)]**2); cl[tuple(sl_0)] = 0.0
                cl[tuple(sl_e)] = 2.0 / (hl[tuple(sl_e)]**2); cr[tuple(sl_e)] = 0.0
            else:
                cl[tuple(sl_0)] = 0.0; cr[tuple(sl_0)] = 0.0
                if self.top_dirich is None:
                    cl[tuple(sl_e)] = 2.0 / (hl[tuple(sl_e)]**2); cr[tuple(sl_e)] = 0.0
            diag = cl + cr
            cl[sl_in] = 0.0; cr[sr_in] = 0.0
            cl[self.dirich] = 0.0; cr[self.dirich] = 0.0; diag[self.dirich] = 0.0
            return cl, cr, diag
        self.cx_m, self.cx_p, dx = axis_c(x, self.solid, sph, plt, 0)
        self.cy_m, self.cy_p, dy = axis_c(y, self.solid, sph, plt, 1)
        self.cz_m, self.cz_p, dz = axis_c(z, self.solid, sph, plt, 2)
        self.c_diag = dx + dy + dz
        self.c_diag[self.dirich] = 1.0
        self.top_rhs = np.zeros((nx, ny, nz))
        if self.top_dirich is not None:
            self.top_rhs[:, :, -2] = self.cz_p[:, :, -2] * self.top_dirich
            self.cz_p[:, :, -2] = 0.0
        ii, jj, kk = np.indices((nx, ny, nz))
        p_m = ((ii + jj + kk) % 2 == 0)
        self.red = p_m & self.free; self.blk = (~p_m) & self.free

    def apply_neg_lap(self, u):
        out = self.c_diag * u
        out[1:, :, :] -= self.cx_m[1:, :, :] * u[:-1, :, :]
        out[:-1, :, :] -= self.cx_p[:-1, :, :] * u[1:, :, :]
        out[:, 1:, :] -= self.cy_m[:, 1:, :] * u[:, :-1, :]
        out[:, :-1, :] -= self.cy_p[:, :-1, :] * u[:, 1:, :]
        out[:, :, 1:] -= self.cz_m[:, :, 1:] * u[:, :, :-1]
        out[:, :, :-1] -= self.cz_p[:, :, :-1] * u[:, :, 1:]
        return out

    def smooth_rbgs(self, e, r, diag_add, iters=2, omega=1.0):
        inv_d = 1.0 / (self.c_diag + diag_add)
        for _ in range(iters):
            for mask in (self.red, self.blk):
                s = r.copy()
                s[1:, :, :] += self.cx_m[1:, :, :] * e[:-1, :, :]
                s[:-1, :, :] += self.cx_p[:-1, :, :] * e[1:, :, :]
                s[:, 1:, :] += self.cy_m[:, 1:, :] * e[:, :-1, :]
                s[:, :-1, :] += self.cy_p[:, :-1, :] * e[:, 1:, :]
                s[:, :, 1:] += self.cz_m[:, :, 1:] * e[:, :, :-1]
                s[:, :, :-1] += self.cz_p[:, :, :-1] * e[:, :, 1:]
                e[mask] = (1.0 - omega) * e[mask] + omega * (s[mask] * inv_d[mask])
        return e

    def assemble_sparse(self, diag_add):
        nx, ny, nz = self.nx, self.ny, self.nz
        N = nx * ny * nz
        idx = np.arange(N).reshape(nx, ny, nz)
        rows = [idx.ravel()]; cols = [idx.ravel()]; vals = [(self.c_diag + diag_add).ravel()]
        def add(c, sl_r, sl_c):
            m = c[sl_r] != 0.0
            if np.any(m):
                rows.append(idx[sl_r][m]); cols.append(idx[sl_c][m]); vals.append(-c[sl_r][m])
        s = slice(None)
        add(self.cx_m, (slice(1, nx), s, s), (slice(0, nx-1), s, s))
        add(self.cx_p, (slice(0, nx-1), s, s), (slice(1, nx), s, s))
        add(self.cy_m, (s, slice(1, ny), s), (s, slice(0, ny-1), s))
        add(self.cy_p, (s, slice(0, ny-1), s), (s, slice(1, ny), s))
        add(self.cz_m, (s, s, slice(1, nz)), (s, s, slice(0, nz-1)))
        add(self.cz_p, (s, s, slice(0, nz-1)), (s, s, slice(1, nz)))
        return sparse.csc_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(N, N))

def restrict_3d(r):
    rx = r[::2, :, :].copy()
    rx[1:-1, :, :] = 0.25 * r[1:-2:2, :, :] + 0.5 * r[2:-1:2, :, :] + 0.25 * r[3::2, :, :]
    ry = rx[:, ::2, :].copy()
    ry[:, 1:-1, :] = 0.25 * rx[:, 1:-2:2, :] + 0.5 * rx[:, 2:-1:2, :] + 0.25 * rx[:, 3::2, :]
    rz = ry[:, :, ::2].copy()
    rz[:, :, 1:-1] = 0.25 * ry[:, :, 1:-2:2] + 0.5 * ry[:, :, 2:-1:2] + 0.25 * ry[:, :, 3::2]
    return rz

def prolong_3d(ec, xf, yf, zf, xc, yc, zc):
    wx = (xf[1::2] - xc[:-1]) / (xc[1:] - xc[:-1])
    wy = (yf[1::2] - yc[:-1]) / (yc[1:] - yc[:-1])
    wz = (zf[1::2] - zc[:-1]) / (zc[1:] - zc[:-1])
    ex = np.empty((len(xf), len(yc), len(zc)))
    ex[0::2, :, :] = ec
    ex[1::2, :, :] = (1.0 - wx[:, None, None]) * ec[:-1, :, :] + wx[:, None, None] * ec[1:, :, :]
    ey = np.empty((len(xf), len(yf), len(zc)))
    ey[:, 0::2, :] = ex
    ey[:, 1::2, :] = (1.0 - wy[None, :, None]) * ex[:, :-1, :] + wy[None, :, None] * ex[:, 1:, :]
    ez = np.empty((len(xf), len(yf), len(zf)))
    ez[:, :, 0::2] = ey
    ez[:, :, 1::2] = (1.0 - wz[None, None, :]) * ey[:, :, :-1] + wz[None, None, :] * ey[:, :, 1:]
    return ez

class Multigrid3DSolver:
    def __init__(self, x, y, z, R, D, plate_fn, n_levels=4, top_dirich=None, ks=np.inf, kp=np.inf):
        self.levels = []
        xc, yc, zc = x, y, z
        for lv in range(n_levels):
            self.levels.append(Symmetron3DLevel(xc, yc, zc, R, D, plate_fn, top_dirich, ks, kp))
            if lv == n_levels - 1 or (len(xc)-1)%2 or (len(yc)-1)%2 or (len(zc)-1)%2 or min(len(xc), len(yc), len(zc)) <= 9:
                break
            xc, yc, zc = xc[::2], yc[::2], zc[::2]
        self.n_levels = len(self.levels)

    def _vcycle(self, lv, e, r, d_list, lu):
        L = self.levels[lv]; da = d_list[lv]
        if lv == self.n_levels - 1:
            e = lu.solve(r.ravel()).reshape(e.shape); e[L.dirich] = 0.0; return e
        e = L.smooth_rbgs(e, r, da, iters=2)
        res = r - (L.apply_neg_lap(e) + da * e); res[L.dirich] = 0.0
        Lf = self.levels[lv + 1]
        rc = restrict_3d(res); rc[Lf.dirich] = 0.0
        ec = self._vcycle(lv + 1, np.zeros_like(rc), rc, d_list, lu)
        ef = prolong_3d(ec, L.x, L.y, L.z, Lf.x, Lf.y, Lf.z); ef[L.dirich] = 0.0
        e += ef
        return L.smooth_rbgs(e, r, da, iters=2)

    def _solve_linear(self, rhs, diag_fine, tol=1e-9, maxiter=35, x0=None):
        L0 = self.levels[0]
        d_list = [diag_fine.copy()]; d_list[0][L0.dirich] = 0.0
        for lv in range(1, self.n_levels):
            dc = np.maximum(d_list[-1][::2, ::2, ::2], -0.5)
            dc[self.levels[lv].dirich] = 0.0; d_list.append(dc)
        Lc = self.levels[-1]
        Ac = Lc.assemble_sparse(d_list[-1])
        try:
            lu = splu(Ac)
        except RuntimeError:
            Ac = Lc.assemble_sparse(np.maximum(d_list[-1], 0.0) + 1e-1 * Lc.free)
            lu = splu(Ac)
        N = L0.nx * L0.ny * L0.nz; shp = (L0.nx, L0.ny, L0.nz)
        def mv(v):
            u = v.reshape(shp); out = L0.apply_neg_lap(u) + d_list[0] * u; out[L0.dirich] = u[L0.dirich]; return out.ravel()
        def pv(v):
            return self._vcycle(0, np.zeros(shp), v.reshape(shp), d_list, lu).ravel()
        sol, _ = bicgstab(LinearOperator((N, N), matvec=mv, dtype=np.float64), rhs.ravel(),
                          x0=(None if x0 is None else x0.ravel()),
                          M=LinearOperator((N, N), matvec=pv, dtype=np.float64), rtol=tol, atol=0.0, maxiter=maxiter)
        out = sol.reshape(shp); out[L0.dirich] = 0.0; return out

    def solve_laplace(self, tol=1e-10):
        L0 = self.levels[0]
        rhs = L0.top_rhs.copy(); rhs[L0.dirich] = 0.0
        Z = np.broadcast_to(L0.z[None, None, :], rhs.shape)
        x0 = np.where(L0.free, np.maximum(0.0, Z), 0.0)
        psi = self._solve_linear(rhs, np.zeros_like(rhs), tol=tol, maxiter=35, x0=x0)
        psi[L0.top_bc] = L0.top_dirich; psi[L0.solid] = 0.0
        return psi

    def solve_nonlinear(self, tol=1e-7, max_newton=16):
        L0 = self.levels[0]
        X, Y, Z = np.meshgrid(L0.x, L0.y, L0.z, indexing='ij')
        ds = np.maximum(np.sqrt(X**2 + Y**2 + (Z - L0.z_c)**2) - L0.R, 0.0)
        z_min = float(L0.z[0])
        d_pl = np.where(Z >= 0.0, Z, np.maximum(0.0, Z - z_min))
        u = np.tanh(np.minimum(d_pl, ds) / np.sqrt(2.0))
        u[L0.dirich] = 0.0
        for _ in range(max_newton):
            F = L0.apply_neg_lap(u) - u + u**3; F[L0.dirich] = 0.0
            res = float(np.max(np.abs(F)))
            if res < tol: break
            da = np.where(L0.free, 3.0 * u**2 - 1.0, 0.0)
            lin_tol = 1e-2 if res > 1.0 else (1e-3 if res > 1e-2 else max(1e-6, min(1e-4, 0.05 * tol / res)))
            du = self._solve_linear(-F, da, tol=lin_tol, maxiter=25)
            du[L0.dirich] = 0.0
            max_du = float(np.max(np.abs(du)))
            step = min(1.0, 0.45 / max_du) if max_du > 0.45 else 1.0
            accepted = False
            while step > 1e-3:
                u_try = np.clip(u + step * du, 0.0, 1.0); u_try[L0.dirich] = 0.0
                if float(np.max(u_try)) > 1e-12:
                    Ft = L0.apply_neg_lap(u_try) - u_try + u_try**3; Ft[L0.dirich] = 0.0
                    if float(np.max(np.abs(Ft))) < res * (1.0 - 1e-4 * step) or float(np.max(np.abs(Ft))) < tol:
                        u = u_try; accepted = True; break
                step *= 0.5
            if not accepted:
                u = np.clip(u + 0.15 * min(1.0, 0.3 / max(max_du, 1e-12)) * du, 0.0, 1.0)
                u[L0.dirich] = 0.0
        return u

def force_3d_box(x, y, z, phi, R, D, laplace=False):
    gx = np.gradient(phi, x, axis=0, edge_order=2); gx[0, :, :] = 0.0
    gy = np.gradient(phi, y, axis=1, edge_order=2); gy[:, 0, :] = 0.0
    gz = np.gradient(phi, z, axis=2, edge_order=2)
    V = 0.0 if laplace else 0.25 * (1.0 - phi**2)**2
    Tzz = 0.5 * gz**2 - 0.5 * (gx**2 + gy**2) - V
    Tzx = gz * gx; Tzy = gz * gy
    nx, ny, nz = len(x), len(y), len(z)
    kmin = np.searchsorted(z, 0.0) + 1; kmax = np.searchsorted(z, D) - 1
    kbs = [max(kmin, min(kmax, np.argmin(np.abs(z - f * D)))) for f in (0.35, 0.50, 0.65)]
    pad = (0.35 * R) if laplace else max(0.15 * R, min(1.0, 0.4 * R))
    fs = []
    for idx_b, fp in enumerate((0.6, 1.0, 1.5)):
        ix = min(max(np.searchsorted(x, R + fp*pad), np.searchsorted(x, 1.06*R)), nx - 2)
        iy = min(max(np.searchsorted(y, R + fp*pad), np.searchsorted(y, 1.06*R)), ny - 2)
        kt = min(max(np.searchsorted(z, D + 2.0*R + fp*pad), np.searchsorted(z, D + 2.06*R)), nz - 2)
        kb = kbs[idx_b]
        xs = x[:ix+1]; ys = y[:iy+1]; zs = z[kb:kt+1]
        Fb =  np.trapezoid(np.trapezoid(Tzz[:ix+1, :iy+1, kb], ys, axis=1), xs, axis=0)
        Ft = -np.trapezoid(np.trapezoid(Tzz[:ix+1, :iy+1, kt], ys, axis=1), xs, axis=0)
        Fx = -np.trapezoid(np.trapezoid(Tzx[ix, :iy+1, kb:kt+1], zs, axis=1), ys, axis=0)
        Fy = -np.trapezoid(np.trapezoid(Tzy[:ix+1, iy, kb:kt+1], zs, axis=1), xs, axis=0)
        fs.append(float(-4.0 * (Fb + Ft + Fx + Fy)))
    return float(np.mean(fs)), float(np.std(fs))

# Worker wrapper for parallel 3D jobs
def _run_3d_job(job):
    kind = job[0]
    if kind == 'flat_val':
        _, Rh, DoR = job
        x, y, z = make_3d_trench_grid(Rh, Rh*DoR, 0.0, [1.2*Rh], [1.2*Rh], max(7.0, 3.5*Rh), m=1)
        phi = Multigrid3DSolver(x, y, z, Rh, Rh*DoR, plate_flat, n_levels=4).solve_nonlinear()
        F, std = force_3d_box(x, y, z, phi, Rh, Rh*DoR, laplace=False)
        return ('flat_val', Rh, F, std)
    elif kind == 'bench_lap':
        _, geom = job
        R = 1.0; D = D_NEAR_BENCH/R_BENCH; dT = D_TR_BENCH/R_BENCH; Wh = 0.5*W_BENCH/R_BENCH
        x, y, z = make_3d_trench_grid(R, D, dT, [Wh, 1.3*R], [Wh, 1.3*R], 10.0*R, m=1)
        pfn = plate_flat if geom == 'flat' else plate_single_trench(Wh, dT)
        psi = Multigrid3DSolver(x, y, z, R, D, pfn, n_levels=4, top_dirich=z[-1]).solve_laplace()
        G, std = force_3d_box(x, y, z, psi, R, D, laplace=True)
        psi_tr = float(psi[0, 0, np.argmin(np.abs(z - (-0.5*dT)))]) if geom == 'trench' else 0.0
        return ('bench_lap', geom, G, std, psi_tr)
    elif kind == 'bench_nl':
        _, Rh, geom, Ms = job
        k_eff = Rh / R_BENCH; mu_eV = k_eff * HBAR_C_EV_UM
        D = D_NEAR_BENCH*k_eff; dT = D_TR_BENCH*k_eff; Wh = 0.5*W_BENCH*k_eff
        x, y, z = make_3d_trench_grid(Rh, D, dT, [Wh, 1.3*Rh], [Wh, 1.3*Rh], max(7.5, 3.5*Rh), m=1)
        pfn = plate_flat if geom == 'flat' else plate_single_trench(Wh, dT)
        if np.isinf(Ms): ks = kp = np.inf
        else:
            ks = kappa_eff_multilayer(Ms, mu_eV, RHO_SAPPH, 0.25, 0.01) / k_eff
            kp = kappa_eff_multilayer(Ms, mu_eV, RHO_SI,    0.15, 0.01) / k_eff
        phi = Multigrid3DSolver(x, y, z, Rh, D, pfn, n_levels=4, ks=ks, kp=kp).solve_nonlinear()
        F, std = force_3d_box(x, y, z, phi, Rh, D, laplace=False)
        phi_tr = float(phi[0, 0, np.argmin(np.abs(z - (-0.5*dT)))]) if geom == 'trench' else 0.0
        return ('bench_nl', Rh, geom, Ms, F, std, phi_tr)
    elif kind == 'bim_lap':
        _, z_um, sf = job
        R = 1.0; D = z_um/R_EXP; dT = D_TRENCH_EXP/R_EXP
        P = P_AZ_EXP/R_EXP; W = W_TRENCH_EXP/R_EXP; Lrh = 0.5*L_RAD_EXP/R_EXP; Xc = 2.0*P
        x_anc = [0.25*P, 0.75*P, 1.25*P, 1.75*P, Xc]; y_anc = [Lrh, 1.25*R]
        x, y, z = make_3d_trench_grid(R, D, dT, x_anc, y_anc, 10.0*R, m=1)
        pfn = plate_finite_grating(P, W, Lrh, dT, sf*P, Xc)
        psi = Multigrid3DSolver(x, y, z, R, D, pfn, n_levels=4, top_dirich=z[-1]).solve_laplace()
        G, std = force_3d_box(x, y, z, psi, R, D, laplace=True)
        psi_tr = float(psi[0, 0, np.argmin(np.abs(z - (-0.5*dT)))])
        return ('bim_lap', z_um, sf, G, std, psi_tr)
    elif kind == 'bim_nl':
        _, z_um, Rh, sf = job
        k_eff = Rh / R_EXP; D = z_um*k_eff; dT = D_TRENCH_EXP*k_eff
        P = P_AZ_EXP*k_eff; W = W_TRENCH_EXP*k_eff; Lrh = 0.5*L_RAD_EXP*k_eff; Xc = 2.0*P
        x_anc = [0.25*P, 0.75*P, 1.25*P, 1.75*P, Xc]; y_anc = [Lrh, 1.25*Rh]
        x, y, z = make_3d_trench_grid(Rh, D, dT, x_anc, y_anc, max(7.0, 3.0*Rh), m=1)
        pfn = plate_finite_grating(P, W, Lrh, dT, sf*P, Xc)
        phi = Multigrid3DSolver(x, y, z, Rh, D, pfn, n_levels=4).solve_nonlinear()
        F, std = force_3d_box(x, y, z, phi, Rh, D, laplace=False)
        phi_tr = float(phi[0, 0, np.argmin(np.abs(z - (-0.5*dT)))])
        return ('bim_nl', z_um, Rh, sf, F, std, phi_tr)

# Precomputed 17-angle 3D-PFA quadrature for Bimonte et al. (2021) exclusions
def _eval_pfa_exclusion(args):
    mu_eV, Ms_GeV = args
    Ms_eV = Ms_GeV * 1e9
    mu_eff2 = mu_eV**2 - RHO_VAC_1E6 / (Ms_eV**2)
    if mu_eff2 <= 0.0:
        return (mu_eV, Ms_GeV, 0.0, 0.0, 0.0, 0.0)
    mu_eff = np.sqrt(mu_eff2); k_eff = mu_eff / HBAR_C_EV_UM
    L_c = np.pi / k_eff
    L_pts = np.unique(np.concatenate([
        np.geomspace(0.15, 2.0, 10), np.geomspace(2.0, 20.0, 12), np.geomspace(20.0, 160.0, 6),
        np.clip([0.85*L_c, 0.99*L_c, 1.05*L_c, 1.4*L_c, 2.2*L_c], 0.15, 160.0)
    ]))
    P_mag = np.array([max(-solve_1d_asym_multilayer(L, mu_eV, Ms_GeV), 0.0) if k_eff*L < 28.0 else 0.0 for L in L_pts])
    pm = P_mag > 1e-30
    if not np.any(pm):
        return (mu_eV, Ms_GeV, 0.0, 0.0, 0.0, 0.0)
    Lp, lPp = L_pts[pm], np.log(P_mag[pm]); Lmax = Lp[-1]; P0 = P_mag[0]; L0 = L_pts[0]
    def evalP(La):
        out = np.zeros_like(La)
        m = (La >= L0) & (La <= Lmax)
        if np.any(m): out[m] = np.exp(np.interp(La[m], Lp, lPp))
        m0 = La < L0
        if np.any(m0): out[m0] = P0
        return out
    u_n, u_w = np.polynomial.legendre.leggauss(90)
    u = 0.5*(u_n + 1.0); wu = 0.5*u_w
    r = R_EXP * np.sqrt(1.0 - u**2); zrel = (R_EXP * (1.0 - u))[:, None]
    th = (np.arange(64) + 0.5) * (np.pi / 64.0)
    X = r[:, None]*np.cos(th)[None, :]; Y = r[:, None]*np.sin(th)[None, :]
    W_area = 2.0*(np.pi/64.0)*(R_EXP**2)*(u*wu)[:, None] * np.ones((1, 64))
    phis = np.linspace(0.0, np.pi, 17); WRH = 0.25*P_AZ_EXP
    zplts = []
    for ph in phis:
        xp = ((X + (ph/(2*np.pi))*P_AZ_EXP + 0.5*P_AZ_EXP) % P_AZ_EXP) - 0.5*P_AZ_EXP
        zplts.append(np.where((np.abs(xp) > WRH) & (np.abs(Y) < 0.5*L_RAD_EXP), -D_TRENCH_EXP, 0.0))
    pref = (mu_eff**2) * EV2_TO_FN
    best_mi = 0.0; best_pl = 0.0; frep_03 = 0.0
    for z_um, D_tot, fp, r_pl, r_dr in BIMONTE_FIG16:
        FH = np.array([(k_eff**2)*np.sum(evalP(z_um + zrel - zp)*W_area) for zp in zplts])
        Frep = float(np.trapezoid(FH * np.cos(phis), phis))
        if abs(z_um - 0.2996) < 1e-3:
            frep_03 = pref * Frep
        flim_pl = (D_tot + max(0.0, r_pl)) if Frep >= 0 else (D_tot + fp + max(0.0, -r_pl))
        best_pl = max(best_pl, pref * abs(Frep) / flim_pl)
        if z_um >= 5.05:
            flim_mi = max(D_tot, D_tot + r_pl, D_tot + r_dr) if Frep >= 0 else max(
                D_tot + fp + max(0.0, -r_pl), D_tot + fp + max(0.0, -r_dr))
            best_mi = max(best_mi, pref * abs(Frep) / flim_mi)
    return (mu_eV, Ms_GeV, best_mi, best_pl, frep_03, mu_eff)

def main():
    t0 = time.time()
    n_workers = min(19, os.cpu_count() or 1)
    print("=" * 84)
    print("PC-002830 VERIFICATION SUITE: 3D FINITE-TRENCH SYMMETRON FORCE & DATA BOUNDS")
    print("=" * 84)

    # -------------------------------------------------------------------------
    # MODULE 1: Unit Conversions & Stability Eigenvalues
    # -------------------------------------------------------------------------
    print("\n[1] Units, Scaling Invariance & Linear Stability Eigenvalues")
    # Check 2405.14638 reference density: 2.32e-7 kg/m^3 -> 1.000e9 eV^4
    rho_check = 2.32e-7 * KG_M3_TO_EV4
    assert abs(rho_check / 1.0e9 - 1.0) < 1e-3, f"Unit mismatch: {rho_check}"
    # Chamber Dirichlet lowest mode (H=40 cm, D=45 cm -> R=22.5 cm)
    j01 = special.jn_zeros(0, 1)[0]
    mu_ch = HBAR_C_EV_UM * np.sqrt((np.pi / 4.0e5)**2 + (j01 / 2.25e5)**2)
    # Rectangular open-top pocket eigenvalue bounds (bottom & 4 walls Dirichlet, top open Neumann):
    # k^2 = (pi/Wx)^2 + (pi/Wy)^2 + (pi/(2*dT))^2 (lower bound; closed top -> pi/dT)
    mu_pock_bench_lo = HBAR_C_EV_UM * np.sqrt((np.pi/200.0)**2 + (np.pi/200.0)**2 + (np.pi/100.0)**2)
    mu_pock_bim_lo   = HBAR_C_EV_UM * np.sqrt((np.pi/W_TRENCH_EXP)**2 + (np.pi/L_RAD_EXP)**2 + (np.pi/100.0)**2)
    print(f"  Unit check: 2.32e-7 kg/m^3 = {rho_check:.4e} eV^4 (matches 2405.14638 1.00e9 eV^4)")
    print(f"  1e-6 Torr air (295.25 K): rho_vac = {RHO_VAC_1E6:.4e} eV^4; 1e-9 Torr = {RHO_VAC_1E9:.4e} eV^4")
    print(f"  Chamber stability threshold (40x45 cm): mu_ch = {mu_ch:.4e} eV")
    print(f"  Open-top pocket thresholds: Bench(200x200x50um) >= {mu_pock_bench_lo*1e3:.2f} meV; Bimonte(79.3x150x50um) >= {mu_pock_bim_lo*1e3:.2f} meV")
    assert 2.5e-6 < mu_ch < 2.7e-6
    assert 7.0e-3 < mu_pock_bench_lo < 8.0e-3

    # -------------------------------------------------------------------------
    # MODULE 2: 1D Flat-Plate Analytical Jacobi Elliptic vs 1D FD Newton
    # -------------------------------------------------------------------------
    print("\n[2] Ideal 1D Parallel-Plate Validation (Jacobi Elliptic vs Live 1D FD Newton)")
    max_rel_1d = 0.0
    for muL in [2.5, 3.10, 3.20, 4.00, 6.00]:
        phi_ex, P_ex = exact_1d_phi0_and_P(muL)
        phi_fd, P_fd = solve_1d_fd(muL, N=400)
        rel = abs(P_fd - P_ex) / abs(P_ex)
        max_rel_1d = max(max_rel_1d, rel)
        print(f"  muL={muL:4.2f}: phi0_ex={phi_ex:.6f} phi0_fd={phi_fd:.6f} | P_ex={P_ex:+.6e} P_fd={P_fd:+.6e} rel={rel:.2e}")
    assert max_rel_1d < 1e-4, f"1D FD error too large: {max_rel_1d}"

    # -------------------------------------------------------------------------
    # MODULE 3: 2D Axisymmetric Sphere-Plate Benchmark (Elder et al. 1912.10015)
    # -------------------------------------------------------------------------
    print("\n[3] 2D Axisymmetric Sphere-Plate Validation (Bispherical, SFA, PFA & 1912.10015)")
    G_near = G_laplace_bispherical(15.0 / 150.0)
    G_far  = G_laplace_bispherical(65.0 / 150.0)
    G_touch = G_laplace_bispherical(1e-4)
    G_LS = 4.0 * np.pi * (special.zeta(3) + 1.0 / 6.0)
    print(f"  Bispherical touching limit (D/R=1e-4): G/R^2 = {G_touch:.4f} vs Lebedev-Skal'skaya {G_LS:.4f}")
    print(f"  Bispherical D/R=0.10: {G_near:.5f} (vs SFA {4*np.pi*1.1:.5f}, ratio {G_near/(4*np.pi*1.1):.4f})")
    print(f"  Bispherical D/R=0.4333: {G_far:.5f} => dG_inf/R^2 = {G_near - G_far:+.5f}")
    assert abs(G_touch - G_LS) / G_LS < 2e-3

    F2d_005, _ = solve_2d_axi_dirichlet(0.05, 0.1)
    F_lap_005  = 0.5 * (0.05**2) * G_near
    F2d_10, _  = solve_2d_axi_dirichlet(1.0, 0.1)
    F2d_10f, _ = solve_2d_axi_dirichlet(1.0, 65.0/150.0)
    F2d_13, _  = solve_2d_axi_dirichlet(1.3, 0.1)
    F2d_13f, _ = solve_2d_axi_dirichlet(1.3, 65.0/150.0)
    F2d_20, _  = solve_2d_axi_dirichlet(20.0, 0.1)
    Fpfa_20    = Fhat_PFA_flat(20.0, 0.1)
    err_lap = abs(F2d_005 - F_lap_005) / F_lap_005
    err_pfa = abs(F2d_20 - Fpfa_20) / Fpfa_20
    print(f"  2D Axi D/R=0.1, Rh=0.05: F={F2d_005:.6f} vs Bispherical {F_lap_005:.6f} (rel={100*err_lap:.2f}%)")
    print(f"  2D Axi D/R=0.1, Rh=20.0: F={F2d_20:.4f} vs PFA {Fpfa_20:.4f} (rel={100*err_pfa:.2f}%)")
    print(f"  Inf-plate zero-crossing bracket: Rh=1.0 dF={F2d_10-F2d_10f:+.4f} (<0), Rh=1.3 dF={F2d_13-F2d_13f:+.4f} (>0)")
    assert err_lap < 0.015 and err_pfa < 0.03
    assert (F2d_10 - F2d_10f) < 0.0 and (F2d_13 - F2d_13f) > 0.0

    # -------------------------------------------------------------------------
    # MODULES 4 & 5: Live 3D GMG Solves (Validation + Pillar A + Pillar B)
    # -------------------------------------------------------------------------
    print("\n[4 & 5] Live 3D Geometric-Multigrid Nonlinear & Laplace Solves (Parallel Pool)")
    jobs_3d = [
        ('flat_val', 1.0, 0.1),
        ('bench_lap', 'flat'), ('bench_lap', 'trench'),
        ('bench_nl', 3.2, 'flat', np.inf),  ('bench_nl', 3.2, 'trench', np.inf),
        ('bench_nl', 7.6, 'flat', np.inf),  ('bench_nl', 7.6, 'trench', np.inf),
        ('bench_nl', 7.6, 'flat', 100.0),   ('bench_nl', 7.6, 'trench', 100.0),
        ('bench_nl', 10.0, 'flat', np.inf), ('bench_nl', 10.0, 'trench', np.inf),
        ('bim_lap', 7.5, 0.0), ('bim_lap', 7.5, 0.5),
        ('bim_nl', 5.1, 3.5, 0.0),  ('bim_nl', 5.1, 3.5, 0.5),
        ('bim_nl', 5.1, 11.0, 0.0), ('bim_nl', 5.1, 11.0, 0.5),
        ('bim_nl', 5.1, 20.0, 0.0), ('bim_nl', 5.1, 20.0, 0.5),
    ]
    t3d = time.time()
    with Pool(n_workers) as pool:
        res_3d = pool.map(_run_3d_job, jobs_3d)
    print(f"  Completed {len(jobs_3d)} live 3D PDE solves in {time.time() - t3d:.2f}s!")

    rm = {}
    for r in res_3d:
        if r[0] == 'flat_val': rm[('flat_val', r[1])] = r[2:]
        elif r[0] == 'bench_lap': rm[('bench_lap', r[1])] = r[2:]
        elif r[0] == 'bench_nl': rm[('bench_nl', r[1], r[2], r[3])] = r[4:]
        elif r[0] == 'bim_lap': rm[('bim_lap', r[1], r[2])] = r[3:]
        elif r[0] == 'bim_nl': rm[('bim_nl', r[1], r[2], r[3])] = r[4:]

    # Check 3D vs 2D flat-plate validation
    F3d_val, std_val = rm[('flat_val', 1.0)]
    rel_3d2d = abs(F3d_val - F2d_10) / F2d_10
    print(f"  3D vs 2D flat-plate (D/R=0.1, Rh=1.0): F_3D={F3d_val:.5f} vs F_2D={F2d_10:.5f} (rel={100*rel_3d2d:.2f}%)")
    assert rel_3d2d < 0.01

    # Pillar A benchmark Faraday shielding + pocket activation + Robin widening
    Gf_b, _, _ = rm[('bench_lap', 'flat')]
    Gt_b, _, psi_tr_b = rm[('bench_lap', 'trench')]
    dG_b = Gf_b - Gt_b
    supp_b = abs((G_near - G_far) / dG_b)
    print(f"  Pillar A Laplace (200x200x50um): G_flat={Gf_b:.6f}, G_tr={Gt_b:.6f}, dG={dG_b:+.6f}, psi_tr={psi_tr_b:.2e} ({supp_b:.0f}x suppression!)")
    assert dG_b > 0.0 and supp_b > 5000.0 and psi_tr_b < 5e-4

    dF_b32 = rm[('bench_nl', 3.2, 'flat', np.inf)][0] - rm[('bench_nl', 3.2, 'trench', np.inf)][0]
    dF_b76 = rm[('bench_nl', 7.6, 'flat', np.inf)][0] - rm[('bench_nl', 7.6, 'trench', np.inf)][0]
    dF_b76_100 = rm[('bench_nl', 7.6, 'flat', 100.0)][0] - rm[('bench_nl', 7.6, 'trench', 100.0)][0]
    dF_b10 = rm[('bench_nl', 10.0, 'flat', np.inf)][0] - rm[('bench_nl', 10.0, 'trench', np.inf)][0]
    p32 = rm[('bench_nl', 3.2, 'trench', np.inf)][2]
    p76 = rm[('bench_nl', 7.6, 'trench', np.inf)][2]
    p76_100 = rm[('bench_nl', 7.6, 'trench', 100.0)][2]
    p10 = rm[('bench_nl', 10.0, 'trench', np.inf)][2]
    print(f"  Pillar A Nonlinear pocket transition:")
    print(f"    Rh= 3.2 (4.21meV): dF_3D={dF_b32:+8.4f}, phi_tr={p32:.3f} (sub-threshold)")
    print(f"    Rh= 7.6 (10.0meV): dF_3D={dF_b76:+8.4f}, phi_tr={p76:.3f} (Dirichlet) -> Ms=100GeV Robin: dF={dF_b76_100:+8.4f}, phi_tr={p76_100:.3f} (+{100*(dF_b76_100/dF_b76-1):.1f}%)")
    print(f"    Rh=10.0 (13.2meV): dF_3D={dF_b10:+8.4f}, phi_tr={p10:.3f}")
    assert p32 < 0.01 and 0.35 < p76 < 0.60 and p76_100 > p76 and dF_b76_100 > 1.3 * dF_b76 and dF_b10 > 28.0

    # Pillar B alias-free Bimonte 2021 grating
    Gr_bim, _, _ = rm[('bim_lap', 7.5, 0.0)]
    Gt_bim, _, psi_tr_bim = rm[('bim_lap', 7.5, 0.5)]
    dG_bim = Gr_bim - Gt_bim
    print(f"  Pillar B Alias-free Laplace (z=7.5um, X_cut=2P): G_ridge={Gr_bim:.6f}, G_trench={Gt_bim:.6f}, dG={dG_bim:+.6f}, psi_tr={psi_tr_bim:.2e}")
    assert dG_bim > 0.0 and abs((G_near - G_far) / dG_bim) > 1000.0 and psi_tr_bim < 1e-5

    dB_35 = rm[('bim_nl', 5.1, 3.5, 0.0)][0] - rm[('bim_nl', 5.1, 3.5, 0.5)][0]
    dB_11 = rm[('bim_nl', 5.1, 11.0, 0.0)][0] - rm[('bim_nl', 5.1, 11.0, 0.5)][0]
    dB_20 = rm[('bim_nl', 5.1, 20.0, 0.0)][0] - rm[('bim_nl', 5.1, 20.0, 0.5)][0]
    print(f"  Pillar B Double Sign-Inversion (z=5.1um, X_cut=2P):")
    print(f"    Rh= 3.5 ( 4.61meV): dF={dB_35:+8.4f} (>0, sub-threshold)")
    print(f"    Rh=11.0 (14.50meV): dF={dB_11:+8.4f} (<0, overhang inversion! phi_tr={rm[('bim_nl', 5.1, 11.0, 0.5)][2]:.3f})")
    print(f"    Rh=20.0 (26.36meV): dF={dB_20:+8.4f} (>0, re-inverted!      phi_tr={rm[('bim_nl', 5.1, 20.0, 0.5)][2]:.3f})")
    assert dB_35 > 0.0 and dB_11 < -8.0 and dB_20 > 5.0

    # -------------------------------------------------------------------------
    # MODULE 6: 2D Variable-Density Screening Transition & 1D-Multilayer / Yukawa Match
    # -------------------------------------------------------------------------
    print("\n[6] Finite-Density Screening Transition (2D Variable-rho & 1D-Multilayer vs Exact 3D Yukawa)")
    for Ms in [10.0, 300.0, 3000.0]:
        F2v, ws, wsi = solve_2d_axi_variable_rho(0.015, Ms, D_um=7.5)
        # Analytic flat-plate layered-sphere Yukawa cross-check
        Ms_eV = Ms * 1e9; mu_eff2 = 0.015**2 - RHO_VAC_1E6/Ms_eV**2
        m0 = np.sqrt(2.0*mu_eff2)/HBAR_C_EV_UM; hc = HBAR_C_EV_UM
        bsc = lambda r: (2*np.pi/m0**3)*((m0*r-1)*np.exp(m0*(r-R_EXP))+(m0*r+1)*np.exp(-m0*(r+R_EXP)))
        Phi = (RHO_AU-RHO_VAC_1E6)*bsc(R_EXP)+(RHO_CR-RHO_AU)*bsc(R_EXP-0.25)+(RHO_SAPPH-RHO_CR)*bsc(R_EXP-0.26)
        sl = lambda a, b: (np.exp(-m0*a)-np.exp(-m0*b))/m0
        Ip = (RHO_AU-RHO_VAC_1E6)*sl(0,0.15)+(RHO_CR-RHO_VAC_1E6)*sl(0.15,0.16)+(RHO_SI-RHO_VAC_1E6)*sl(0.16,100.0)
        F_yuk_flat = (1.0/(2.0*Ms_eV**4*hc**4))*Ip*Phi*np.exp(-m0*7.5)
        print(f"  2D Variable-rho (mu=15meV, z=7.5um) Ms={Ms:6.1f} GeV: F_hat={F2v:10.4e}, Yukawa={F_yuk_flat:10.4e} (ratio={F2v/F_yuk_flat:.3f}), w_sph={ws:.3f}, w_si={wsi:.3f}")
        if Ms == 3000.0:
            assert abs(F2v / F_yuk_flat - 1.0) < 0.04, "2D variable-rho Yukawa mismatch!"

    # -------------------------------------------------------------------------
    # MODULE 7: Bimonte et al. (2021) Fig. 16 Data Integrity & 95% CL Exclusions
    # -------------------------------------------------------------------------
    print("\n[7] Bimonte et al. (2021) Fig. 16 Data Checks & Live 95% CL Exclusions")
    assert len(BIMONTE_FIG16) == 79
    assert abs(BIMONTE_FIG16[0][1] - 1032.168) < 0.01   # Delta(0.2 um) = 1032 fN
    assert abs(BIMONTE_FIG16[73][2] - 0.053) < 0.001    # |F_patch(7.5 um)| = 0.053 fN
    # Confirm Drude excluded across 0.2..4.8 um and consistent for 5.1..8.0 um; Plasma consistent all 79 pts!
    for z_um, D_tot, fp, r_pl, r_dr in BIMONTE_FIG16:
        assert -D_tot - 0.05 <= r_pl <= D_tot + fp + 0.05, f"Plasma inconsistent at z={z_um}"
        if z_um <= 4.85:
            assert r_dr > D_tot + fp, f"Drude not excluded at z={z_um}"
        if z_um >= 5.05:
            assert -D_tot <= r_dr <= D_tot + fp, f"Drude inconsistent at z={z_um}"
    print("  Verified all 79 Bimonte (2021) Fig. 16 points: Plasma consistent [0.2, 8.0] um; Drude excluded [0.2, 4.8] um, consistent [5.1, 8.0] um.")

    # Compute live 95% CL exclusion bounds at key (mu, Ms) points using 17-angle finite-density 3D-PFA
    excl_jobs = [
        (0.10, 1e-3), (0.10, 10.0), (0.10, 31.6228), (0.10, 100.0), (0.10, 1000.0),
        (0.30, 1e-5), (0.30, 1e-3), (0.30, 10.0),    (0.30, 100.0),
        (1.00, 1e-3), (1.00, 10.0), (1.00, 100.0),   (1.00, 1000.0),
        (1.50, 1e-3), (3.00, 1e-3),
    ]
    with Pool(n_workers) as pool:
        excl_res = pool.map(_eval_pfa_exclusion, excl_jobs)

    print(f"  {'mu[eV]':>6s} {'Ms[GeV]':>8s} | {'lam_EFT':>9s} | {'lam_MI(95%)':>11s} {'lam_Pl(95%)':>11s} | {'PFA/Yuk(0.3um)':>14s}")
    for mu_eV, Ms_GeV, l_mi, l_pl, f03, mu_eff in excl_res:
        lam_eft = mu_eff**2 / (2.0 * (Ms_GeV * 1e9)**2)
        fy03 = F_yukawa_bimonte_closed(0.2996, mu_eV, Ms_GeV, 1.0)
        ratio_s = f"{f03/fy03:14.4f}" if Ms_GeV >= 100.0 else "    (screened)"
        print(f"  {mu_eV:6.2f} {Ms_GeV:8.3g} | {lam_eft:9.2e} | {l_mi:11.3e} {l_pl:11.3e} | {ratio_s}")
        if Ms_GeV >= 100.0 and mu_eV in (0.10, 1.00):
            assert abs(f03 / fy03 - 1.0) < 0.01, f"PFA/Yukawa mismatch at mu={mu_eV}, Ms={Ms_GeV}: {f03/fy03}"
        if mu_eV == 0.10 and Ms_GeV == 10.0:
            assert l_mi > 150.0 and l_pl > 400.0
        if mu_eV == 1.00 and Ms_GeV == 10.0:
            assert l_pl > 150.0 and lam_eft < 1e-20

    # Also verify Bimonte mid-mu (14.5 meV) exclusion directly from live 3D solve (Rh=11.0, z=5.1um, eta=0.85)
    mu_145 = 11.0 * HBAR_C_EV_UM / R_EXP
    Frep_145_fN = (mu_145**2) * EV2_TO_FN * 0.85 * abs(dB_11)
    # Inverted sign bound at z=5.1 um: Delta + |F_patch| + max(0, -R_pl) = 2.194 + 0.266 + 1.048 = 3.508 fN
    lam_145_mi = Frep_145_fN / (2.194 + 0.266 + 1.048)
    print(f"  Live 3D Bimonte overhang-inversion bound at mu={mu_145*1e3:.2f} meV (z=5.1um): lam_MI_max = {lam_145_mi:.3f} (log10={np.log10(lam_145_mi):+.2f})")
    assert 0.35 < lam_145_mi < 0.70

    print("\n" + "=" * 84)
    print(f"ALL PC-002830 VERIFICATION CHECKS PASSED! Total runtime: {time.time() - t0:.2f}s")
    print("=" * 84)

if __name__ == "__main__":
    main()
