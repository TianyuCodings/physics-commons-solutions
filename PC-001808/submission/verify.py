#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-001808 (PC-1808):
Experimental bounds and surviving viable windows for colored and dissipative
CSL and Diósi-Penrose (DP) collapse models.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Expected runtime: < 20 seconds. Exits 0 iff all calibrations, analytical
identities, and phase-diagram assertions pass.
"""
import math
import time
import numpy as np
from scipy import integrate, optimize, special

# ==============================================================================
# 0. SI PHYSICAL CONSTANTS (CODATA 2018 / 2022) & XENON ATOMIC ORBITAL DATA
# ==============================================================================
HBAR = 1.054571817e-34      # J s
C = 2.99792458e8            # m/s
E_CHG = 1.602176634e-19     # C
EPS0 = 8.8541878128e-12     # F/m
KB = 1.380649e-23           # J/K
M0 = 1.66053906660e-27      # kg (atomic mass unit / nucleon reference mass)
G_N = 6.67430e-11           # m^3 kg^-1 s^-2
KEV = 1.0e3 * E_CHG         # J per keV
YEAR = 365.25 * 86400.0     # s per Julian year
EIGHT_PI = 8.0 * np.pi
EIGHT_PI_CBRT = EIGHT_PI ** (1.0 / 3.0)

# Xenon (Z=54, A=131.293) DFT orbital radii from XENONnT 2026 (arXiv:2506.05507 Supp. Mat. Table S1; framework of Piscicchia et al. arXiv:2301.09920)
# Format: (electron occupation N_i, average distance from nucleus rho_i [m])
XE_ORBITALS = [
    (2, 0.015e-10),   # 1s
    (2, 0.064e-10),   # 2s
    (6, 0.055e-10),   # 2p
    (2, 0.170e-10),   # 3s
    (6, 0.165e-10),   # 3p
    (10, 0.149e-10),  # 3d
    (2, 0.395e-10),   # 4s
    (6, 0.412e-10),   # 4p
    (10, 0.461e-10),  # 4d
    (2, 1.024e-10),   # 5s
    (6, 1.231e-10),   # 5p
]
XE_NP = 54
XE_NE = 54
XE_ALPHA = 1.25
XE_BETA = 1.04
assert sum(n for n, _ in XE_ORBITALS) == XE_NE
N_XE_PER_TONNE = 1.0e3 / (131.293 * M0)

# Experimental device constants (all taken directly from primary sources)
M_DAN, R_DAN_189, R_DAN_150 = 4.3e-17, 150.0e-9 * (2.0 ** (1.0 / 3.0)), 150.0e-9
G_DAN_69 = 2.0 * np.pi * 69.0e-9
G_DAN_80 = 2.0 * np.pi * 80.0e-9
G_DAN_113 = 2.0 * np.pi * 113.0e-9  # conservative 95% CL upper bound (69 + 2*22 nHz)
M_VIN, R_VIN, G_VIN = 6.1e-10, 27.0e-6, 2.0 * np.pi * 9.0e-6
M_PON, R_PON, G_PON = 9.6e-17, 225.5e-9, 2.0 * np.pi * 48.0e-6
M_NUC_SIO2 = ((28.0**2 + 2.0 * 16.0**2) / (28.0 + 32.0)) * M0  # 21.6 m0
M_NUC_NDFEB = 64.0 * M0
M_NUC_C = 12.0 * M0


# ==============================================================================
# SHARED HELPER FUNCTIONS
# ==============================================================================
def _sinc_phys(x):
    """Unnormalized sin(x)/x."""
    return np.sinc(np.asarray(x, dtype=float) / np.pi)


def f_tilde_OU(omega, Omega0):
    """Normalized Ornstein-Uhlenbeck (exponential) power spectrum f_tilde(0)=1."""
    if np.isinf(Omega0):
        return np.ones_like(omega, dtype=float) if np.ndim(omega) else 1.0
    x = np.asarray(omega, dtype=float) / Omega0
    return 1.0 / (1.0 + x * x)


def f_tilde_Gauss(omega, Omega0):
    """Normalized Gaussian power spectrum f_tilde(0)=1."""
    if np.isinf(Omega0):
        return np.ones_like(omega, dtype=float) if np.ndim(omega) else 1.0
    x = np.asarray(omega, dtype=float) / Omega0
    return np.exp(-np.minimum(x * x, 700.0))


def g_over_t_OU(t, Omega0):
    """Exact all-orders non-Markovian collapse factor g(t; Omega0)/t for OU spectrum:
    g(t) = (1/2) int_0^t ds int_0^t ds' Omega0 exp(-Omega0 |s-s'|) = t - (1 - e^{-Omega0 t})/Omega0."""
    if np.isinf(Omega0):
        return 1.0
    u = Omega0 * t
    if u < 1e-4:
        return 0.5 * u - (u * u) / 6.0 + (u**3) / 24.0 - (u**4) / 120.0
    return 1.0 + np.expm1(-u) / u


def g_over_t_Gauss(t, Omega0):
    """Exact all-orders non-Markovian collapse factor g(t; Omega0)/t for Gaussian spectrum:
    f(tau) = (Omega0 / (2 sqrt(pi))) exp(-Omega0^2 tau^2 / 4),
    g(t)/t = erf(z) - (1 - exp(-z^2)) / (sqrt(pi) z), z = Omega0 t / 2."""
    if np.isinf(Omega0):
        return 1.0
    z = 0.5 * Omega0 * t
    if z < 1e-4:
        return (z / np.sqrt(np.pi)) * (1.0 - (z * z) / 6.0 + (z**4) / 30.0)
    return float(special.erf(z) + np.expm1(-z * z) / (np.sqrt(np.pi) * z))


def K_sphere(y):
    """Exact sphere geometry factor K(y) = 1 - 2/y^2 + exp(-y^2)(1 + 2/y^2)."""
    y = np.asarray(y, dtype=float)
    scalar = (y.ndim == 0)
    y = np.atleast_1d(y)
    out = np.empty_like(y)
    small = y < 0.08
    if np.any(small):
        y2 = y[small] ** 2
        out[small] = (y2**2) * (1.0 / 6.0 - y2 / 12.0 + (y2**2) / 40.0 - (y2**3) / 180.0)
    if np.any(~small):
        yl = y[~small]
        y2 = yl * yl
        out[~small] = 1.0 - 2.0 / y2 + np.exp(-np.minimum(y2, 700.0)) * (1.0 + 2.0 / y2)
    return float(out[0]) if scalar else out


def I_DP_sphere(y):
    """Exact DP continuum-sphere factor I(y) = sqrt(pi) erf(y) + (e^{-y^2} - 3)/y + 2(1 - e^{-y^2})/y^3."""
    y = np.asarray(y, dtype=float)
    scalar = (y.ndim == 0)
    y = np.atleast_1d(y)
    out = np.empty_like(y)
    small = y < 0.08
    if np.any(small):
        ys = y[small]
        y2 = ys * ys
        out[small] = (ys**3) * (1.0 / 6.0 - y2 / 20.0 + (3.0 / 280.0) * (y2**2) - (y2**3) / 540.0)
    if np.any(~small):
        yl = y[~small]
        y2 = yl * yl
        em = np.exp(-np.minimum(y2, 700.0))
        out[~small] = np.sqrt(np.pi) * special.erf(yl) + (em - 3.0) / yl + 2.0 * (1.0 - em) / (yl * y2)
    return float(out[0]) if scalar else out


# ==============================================================================
# CSL GEOMETRY FACTORS & EXPERIMENTAL BOUNDS
# ==============================================================================
def lambda_min_graphene_white(rC, r_s=1e-5, r_a=1e-10, n_a=1e10, m_a_amu=12.0, t_obs=1e-2):
    """Toroš & Bassi (arXiv:1601.02931) graphene-disk lower bound for white-noise CSL."""
    rC = np.asarray(rC, dtype=float)
    r_d = r_s  # spatial superposition separation d = r_s = 10 um
    n_c = np.where(rC > r_a, np.minimum(n_a, n_a * (rC / r_s) ** 2), 1.0)
    n_c = np.maximum(1.0, n_c)
    N_eff = n_a * n_c * (m_a_amu**2)
    supp = 1.0 - np.exp(-0.25 * (r_d / rC) ** 2)
    # Guard against numerical underflow in 1 - exp(-x) for very large rC
    small_x = (0.25 * (r_d / rC) ** 2) < 1e-6
    if np.any(small_x):
        x = 0.25 * (r_d / rC) ** 2
        supp = np.where(small_x, -np.expm1(-x), supp)
    return 1.0 / (t_obs * N_eff * supp)


def lambda_min_graphene_colored(rC, Omega0, model="OU", t_obs=1e-2):
    """All-orders non-Markovian colored CSL graphene-disk lower bound."""
    fac = g_over_t_OU(t_obs, Omega0) if model == "OU" else g_over_t_Gauss(t_obs, Omega0)
    return lambda_min_graphene_white(rC, t_obs=t_obs) / fac


def eta_bar_sphere(rC, M, R):
    """CSL white-noise eta / lambda [m^-2] for a homogeneous sphere of mass M, radius R."""
    rC = np.asarray(rC, dtype=float)
    return (3.0 * (M**2) * (rC**2) / ((M0**2) * (R**4))) * K_sphere(R / rC)


def eta_bar_cube(rC, M, L):
    """CSL white-noise eta / lambda [m^-2] for a homogeneous cube of mass M, side L (1606.04581)."""
    rC = np.asarray(rC, dtype=float)
    y = L / (2.0 * rC)
    # Exact 1D factor: I_perp(y) = (1/y^2) [sqrt(pi) y erf(y) - (1 - exp(-y^2))],
    #                  I_par(y)  = (1 - exp(-y^2)) / y^2.
    # eta_bar = (M/m0)^2 * (1 / (2 rC^2)) * I_par(y) * I_perp(y)^2 (check limit y<<1: I_par->1, I_perp->1 -> M^2/(2 m0^2 rC^2)!)
    scalar = (rC.ndim == 0)
    y = np.atleast_1d(y)
    rC1 = np.atleast_1d(rC)
    I_par = np.empty_like(y)
    I_perp = np.empty_like(y)
    small = y < 0.05
    if np.any(small):
        y2 = y[small] ** 2
        I_par[small] = 1.0 - 0.5 * y2 + (y2**2) / 6.0 - (y2**3) / 24.0
        I_perp[small] = 1.0 - y2 / 6.0 + (y2**2) / 30.0 - (y2**3) / 168.0
    if np.any(~small):
        yl = y[~small]
        y2 = yl * yl
        om = -np.expm1(-np.minimum(y2, 700.0))
        I_par[~small] = om / y2
        I_perp[~small] = (np.sqrt(np.pi) * yl * special.erf(yl) - om) / y2
    out = ((M / M0) ** 2) * (1.0 / (2.0 * rC1**2)) * I_par * (I_perp**2)
    return float(out[0]) if scalar else out


def eta_bar_LPF(rC):
    """LISA Pathfinder 2018 relative eta_bar = (eta_1 - sigma)/lambda (1606.04581 Eqs. (11), (12b), (13)).
    Two Au-Pt cubes: M = 1.928 kg, L = 4.6 cm, center-to-center separation D = 37.6 cm."""
    M, L, D = 1.928, 0.046, 0.376
    scalar = (np.ndim(rC) == 0)
    rC = np.atleast_1d(np.asarray(rC, dtype=float))
    eta1 = eta_bar_cube(rC, M, L)
    # Cross term sigma: replace I_par(L/(2rC)) by cross integral along separation D
    y = L / (2.0 * rC)
    # Transverse factor I_perp(y)^2 is identical; longitudinal factor for cross correlation:
    # I_cross = [2 exp(-D^2/(4rC^2)) - exp(-(D+L)^2/(4rC^2)) - exp(-(D-L)^2/(4rC^2))] / (2 y^2)
    # Check limit rC >> D: exp(-a^2/4rC^2) ~ 1 - a^2/(4rC^2) => numerator ~ [(D+L)^2 + (D-L)^2 - 2D^2]/(4rC^2) = 2 L^2/(4rC^2) = 2 y^2 => I_cross -> 1!
    # So eta1 - sigma cancels as (D/rC)^2 at rC >> D!
    u0 = D / (2.0 * rC)
    up = (D + L) / (2.0 * rC)
    um = (D - L) / (2.0 * rC)
    # Exact difference I_par - I_cross = [1 - exp(-y^2) - exp(-u0^2) + 0.5*(exp(-up^2) + exp(-um^2))] / y^2
    # Wait: verify! For a single cube along x: int dk k^2 sinc^2(kL/2) e^{-rC^2 k^2} (1 - cos(kD))
    #   = (1/L^2) int dk (2 - 2 cos(kL)) (1 - cos(kD)) e^{-rC^2 k^2}
    #   2(1-cos(kL))(1-cos(kD)) = 2 - 2 cos(kL) - 2 cos(kD) + cos(k(D+L)) + cos(k(D-L))
    # Dividing by 2 gives: 1 - e^{-y^2} - e^{-u0^2} + 0.5 e^{-up^2} + 0.5 e^{-um^2}! EXACT!
    small = up < 0.08
    I_diff = np.empty_like(y)
    I_perp = np.empty_like(y)
    if np.any(small):
        # Exact Taylor expansion for small u = (D+L)/(2rC):
        # (1 - e^{-y^2}) - (e^{-u0^2} - 0.5 e^{-up^2} - 0.5 e^{-um^2})
        # Let's expand e^{-x} = sum (-1)^n x^n / n! up to n=4:
        # n=1: y^2 - (-u0^2 + 0.5(u0+y)^2 + 0.5(u0-y)^2) = y^2 - y^2 = 0!
        # n=2: -y^4/2 - (u0^4/2 - 0.5((u0+y)^4 + (u0-y)^4)/2) = -y^4/2 - (-3 u0^2 y^2 - y^4/2) = 3 u0^2 y^2!
        # n=3: y^6/6 - (-u0^6/6 + 0.5((u0+y)^6 + (u0-y)^6)/6) = - (15 u0^4 y^2 + 15 u0^2 y^4)/6 = -2.5 u0^2 y^2 (u0^2 + y^2)
        ys = y[small]
        u0s = u0[small]
        y2 = ys * ys
        u2 = u0s * u0s
        I_diff[small] = 3.0 * u2 - 2.5 * u2 * (u2 + y2) + (7.0 / 6.0) * u2 * (u2**2 + (10.0 / 3.0) * u2 * y2 + y2**2)
        I_perp[small] = 1.0 - y2 / 6.0 + (y2**2) / 30.0
    if np.any(~small):
        yl = y[~small]
        y2 = yl * yl
        om = -np.expm1(-np.minimum(y2, 700.0))
        I_diff[~small] = (
            om - np.exp(-np.minimum(u0[~small]**2, 700.0))
            + 0.5 * np.exp(-np.minimum(up[~small]**2, 700.0))
            + 0.5 * np.exp(-np.minimum(um[~small]**2, 700.0))
        ) / y2
        I_perp[~small] = (np.sqrt(np.pi) * yl * special.erf(yl) - om) / y2
    out = ((M / M0) ** 2) * (1.0 / (2.0 * rC**2)) * I_diff * (I_perp**2)
    return float(out[0]) if scalar else out


def eta_bar_LIGO_rel(rC):
    """LIGO mirror relative eta_bar (M=40 kg, R=17 cm, H=20 cm cylinder along axis, arm D=4 km)."""
    M, R, H, D = 40.0, 0.17, 0.20, 4000.0
    scalar = (np.ndim(rC) == 0)
    rC = np.atleast_1d(np.asarray(rC, dtype=float))
    y = H / (2.0 * rC)
    z = R / rC
    # Axial factor along beam (same 1D slab formula as cube along separation D)
    u0, up, um = D / (2.0 * rC), (D + H) / (2.0 * rC), (D - H) / (2.0 * rC)
    small_a = up < 0.08
    I_diff = np.empty_like(y)
    if np.any(small_a):
        y2, u2 = y[small_a]**2, u0[small_a]**2
        I_diff[small_a] = 3.0 * u2 - 2.5 * u2 * (u2 + y2)
    if np.any(~small_a):
        y2 = y[~small_a]**2
        I_diff[~small_a] = (
            -np.expm1(-np.minimum(y2, 700.0)) - np.exp(-np.minimum(u0[~small_a]**2, 700.0))
            + 0.5 * np.exp(-np.minimum(up[~small_a]**2, 700.0))
            + 0.5 * np.exp(-np.minimum(um[~small_a]**2, 700.0))
        ) / y2
    # Transverse disk factor: (2 / z^2) * [1 - exp(-z^2/2) * (I0(z^2/2) + I1(z^2/2))]
    # Wait: check exact Bessel integral int_0^inf (2 J1(kR)/(kR))^2 e^{-rC^2 k^2} k dk * 2 rC^2:
    # Let t = z^2/2 = R^2/(2 rC^2): exact formula = (2/t) [1 - e^{-t}(I0(t) + I1(t))]?
    # Check small t: I0(t)=1+t^2/4, I1(t)=t/2+t^3/16, e^{-t}(I0+I1)=1-t/2+t^2/4-t^3/16 -> (2/t)(t/2 - t^2/4)=1-t/2.
    # Check exact: int_0^inf 4 J1(u)^2/u e^{-u^2/z^2} du * (2/z^2) = 2 * [1 - e^{-t}(I0(t)+I1(t))] / t!
    # Wait: at large t: (2/t) = 4 rC^2 / R^2 -> eta_bar_single = (M/m0)^2 * (1/(2rC^2)) * (4rC^2/H^2)*(4rC^2/R^2) = 8 M^2 rC^2 / (m0^2 H^2 R^2)?
    # Check sphere: 3 M^2 rC^2 / (m0^2 R^4) = 4 pi/3 rho * ...; for cylinder of area A=pi R^2, rho=M/(pi R^2 H):
    # Surface area of two flat faces = 2 pi R^2; surface formula eta_bar = (rC^2/m0^2) * 2 sqrt(pi)? No:
    # In 1606.04581 Eq. (12a): for cylinder along axis, transverse disk factor is (2/t)[1 - ive(0,t) - ive(1,t)].
    t = 0.5 * (z * z)
    t_safe = np.minimum(t, 1e6)
    I_disk = np.where(
        t < 1e-4,
        1.0 - 0.5 * t + (t**2) / 6.0,
        np.where(
            t > 1e6,
            (2.0 / t) * (1.0 - np.sqrt(2.0 / (np.pi * t))),
            (2.0 / t) * (1.0 - special.ive(0, t_safe) - special.ive(1, t_safe)),
        ),
    )
    # 1606.04581 Eq. (12a) includes factor 2 for 2 arms; one-sided conversion (p. 4) adds another factor 2 -> 2 * hbar^2 * eta_bar_LIGO_rel.
    out = ((M / M0) ** 2) * (1.0 / (2.0 * rC**2)) * I_diff * I_disk
    return float(out[0]) if scalar else out


def lmax_AURIGA_white(rC):
    """AURIGA resonant-bar CSL upper bound (1606.04581 Eq. (14) x 2 for one-sided spectrum;
    Al cylinder M=2300 kg, R=0.3 m, L=3.0 m, f=931 Hz, S_F=(12 pN/sqrt(Hz))^2=1.44e-22 N^2/Hz)."""
    M, R, L = 2300.0, 0.3, 3.0
    S_F_aur = 1.44e-22
    scalar = (np.ndim(rC) == 0)
    rC = np.atleast_1d(np.asarray(rC, dtype=float))
    y = L / (2.0 * rC)
    t = 0.5 * (R / rC) ** 2
    t_safe = np.minimum(t, 1e6)
    I_bess = np.where(
        t < 1e-4,
        0.5 * t - 0.25 * (t**2) + (t**3) / 12.0,
        np.where(
            t > 1e6,
            1.0 - np.sqrt(2.0 / (np.pi * t)),
            1.0 - special.ive(0, t_safe) - special.ive(1, t_safe),
        ),
    )
    long_fac = np.where(
        y < 1e-3,
        0.75 * (y**2) - (9.0 / 32.0) * (y**4),
        1.5 - 0.5 * np.exp(-np.minimum(y**2, 700.0)) - np.exp(-np.minimum(0.25 * y**2, 700.0)),
    )
    S_unit = (8.0 * (HBAR**2) * (M**2) / ((L**2) * (M0**2))) * ((rC / R) ** 2) * long_fac * I_bess
    out = S_F_aur / S_unit
    return float(out[0]) if scalar else out


def eta_bar_multilayer_vinante2020(rC):
    """Vinante et al. 2020 PRL (arXiv:2002.09782, 1805.11037) multilayer test mass + NdFeB microsphere.
    47 alternating layers (24 WO3 rho1=7170 kg/m^3, 23 SiO2 rho2=2200 kg/m^3, layer thickness d=370 nm,
    lateral size L1=113 um, L2=82 um) plus NdFeB sphere (R=15.5 um, rho=7430 kg/m^3)."""
    scalar = (np.ndim(rC) == 0)
    rC_arr = np.atleast_1d(np.asarray(rC, dtype=float))
    d = 370.0e-9
    L1, L2 = 113.0e-6, 82.0e-6
    rho1, rho2 = 7170.0, 2200.0
    R_sph = 15.5e-6
    M_sph = (4.0 / 3.0) * np.pi * (R_sph**3) * 7430.0

    def f_trans(L, rc):
        u = L / (2.0 * rc)
        if u < 0.05:
            return 2.0 * np.pi * L * (u - (u**3) / 6.0 + (u**5) / 30.0) / np.sqrt(np.pi)
        return 2.0 * np.pi * L * (special.erf(u) - (-np.expm1(-min(u * u, 700.0))) / (np.sqrt(np.pi) * u))

    eta_out = np.empty_like(rC_arr)
    for idx, rc in enumerate(rC_arr):
        if rc < 2.0e-8:
            I_z = (np.sqrt(np.pi) / rc) * (2.0 * (rho1**2) + 46.0 * ((rho1 - rho2) ** 2))
        else:
            t_max = 6.5
            n_pts = max(800, min(12000, int(24 * t_max * 24 * d / (np.pi * rc)) + 800))
            t = np.linspace(0.0, t_max, n_pts)
            kd = (t / rc) * d
            sin_kd = np.sin(kd)
            near_pi = np.abs(sin_kd) < 1e-9
            m_int = np.round(kd / np.pi)
            r24 = np.where(near_pi, 24.0 * ((-1.0) ** (m_int * 23)), np.sin(24.0 * kd) / np.where(near_pi, 1.0, sin_kd))
            r23 = np.where(near_pi, 23.0 * ((-1.0) ** (m_int * 22)), np.sin(23.0 * kd) / np.where(near_pi, 1.0, sin_kd))
            integrand = 4.0 * (np.sin(0.5 * kd) ** 2) * ((rho1 * r24 + rho2 * r23) ** 2) * np.exp(-t * t)
            I_z = (2.0 / rc) * float(np.trapezoid(integrand, t))
        I_x = f_trans(L1, rc)
        I_y = f_trans(L2, rc)
        eta_multi = ((rc**3) / ((np.pi**1.5) * (M0**2))) * I_z * I_x * I_y
        eta_sph = float(eta_bar_sphere(rc, M_sph, R_sph))
        eta_out[idx] = eta_multi + eta_sph
    return float(eta_out[0]) if scalar else eta_out


# ==============================================================================
# XENONnT 2026 SPONTANEOUS RADIATION (CSL & DP, Diósi convention)
# ==============================================================================
_E_GRID_XE = np.geomspace(1.0 * KEV, 140.0 * KEV, 1500)


def xenon_csl_dGamma_dE_unit(E_J, rC=np.inf):
    """Exact CSL spontaneous radiation rate dGamma/dE [s^-1 J^-1 per Xe atom] for (lambda/rC^2) = 1 s^-1 m^-2.
    From Piscicchia et al. (2301.09920 Eq. (3)), used by XENONnT 2026 (2506.05507 Supp. Mat. Eq. (S1))."""
    E_J = np.asarray(E_J, dtype=float)
    pref = (E_CHG**2 * HBAR) / (12.0 * np.pi**2 * EPS0 * M0**2 * C**3 * E_J)

    def f_r(d):
        if np.isinf(rC):
            return 3.0
        u2 = (d * d) / (4.0 * rC * rC)
        return np.exp(-u2) * (3.0 - 2.0 * u2)

    bracket = np.full_like(E_J, 3.0 * float(XE_NP**2 + XE_NE), dtype=float)
    n_orb = len(XE_ORBITALS)
    for i in range(n_orb):
        Ni, rho_i = XE_ORBITALS[i]
        bracket -= 2.0 * XE_NP * Ni * _sinc_phys(rho_i * E_J / (HBAR * C)) * f_r(rho_i)
        d_same = XE_ALPHA * rho_i
        bracket += Ni * (Ni - 1) * _sinc_phys(d_same * E_J / (HBAR * C)) * f_r(d_same)
        for j in range(i + 1, n_orb):
            Nj, rho_j = XE_ORBITALS[j]
            d_ij = XE_BETA * abs(rho_i - rho_j)
            bracket += 2.0 * Ni * Nj * _sinc_phys(d_ij * E_J / (HBAR * C)) * f_r(d_ij)
    return pref * bracket


def xenon_dp_dGamma_dE_Diosi(E_J, R0):
    """Exact DP spontaneous radiation rate dGamma/dE [s^-1 J^-1 per Xe atom] in Diósi convention
    (Piscicchia et al. 2301.09920 Eq. (10), used by XENONnT 2506.05507)."""
    E_J = np.asarray(E_J, dtype=float)
    pref = (G_N * E_CHG**2) / (12.0 * (np.pi**2.5) * EPS0 * C**3 * (R0**3) * E_J)
    bracket = np.full_like(E_J, float(XE_NP**2 + XE_NE), dtype=float)
    inv_4R02 = 1.0 / (4.0 * R0 * R0)
    n_orb = len(XE_ORBITALS)
    for i in range(n_orb):
        Ni, rho_i = XE_ORBITALS[i]
        bracket -= 2.0 * XE_NP * Ni * _sinc_phys(rho_i * E_J / (HBAR * C)) * np.exp(-(rho_i**2) * inv_4R02)
        d_same = XE_ALPHA * rho_i
        bracket += Ni * (Ni - 1) * _sinc_phys(d_same * E_J / (HBAR * C)) * np.exp(-(d_same**2) * inv_4R02)
        for j in range(i + 1, n_orb):
            Nj, rho_j = XE_ORBITALS[j]
            d_ij = XE_BETA * abs(rho_i - rho_j)
            bracket += 2.0 * Ni * Nj * _sinc_phys(d_ij * E_J / (HBAR * C)) * np.exp(-(d_ij**2) * inv_4R02)
    return pref * bracket


_XE_CSL_SPEC_INF = xenon_csl_dGamma_dE_unit(_E_GRID_XE, np.inf)
_XE_CSL_INT_INF = float(np.trapezoid(_XE_CSL_SPEC_INF, _E_GRID_XE))
XENONNT_CSL_95CL = 3.7e-3   # s^-1 m^-2 (2506.05507)
XENONNT_DP_R0_95CL = 4.5e-10  # m, Diósi convention (2506.05507)
_XE_DP_RATE_LIMIT = float(np.trapezoid(xenon_dp_dGamma_dE_Diosi(_E_GRID_XE, XENONNT_DP_R0_95CL), _E_GRID_XE))


# ==============================================================================
# COLD ATOMS (EXACT FREE & 3-STAGE KOVACHY 2015 / BILARDELLO 2016)
# ==============================================================================
def cold_atom_free_cCSL_exact(t, Omega0, model="OU"):
    """Exact dimensionless variance ratio <Delta x^2>_cCSL / <Delta x^2>_white for free expansion
    of duration t:  (3 / t^3) * int_0^t ds int_0^t ds' (t - s)(t - s') f(s - s')."""
    if np.isinf(Omega0):
        return 1.0
    if model == "OU":
        u = Omega0 * t
        if u < 1e-3:
            # Exact series: int_0^t int_0^t (t-s)(t-s') (Omega0/2)(1 - Omega0|s-s'| + ...) ds ds'
            # = (Omega0/2) * (t^4/4 - Omega0 t^5/15 + ...) -> * (3/t^3) = (3/8) u - (1/10) u^2 + ...
            return (3.0 / 8.0) * u - 0.1 * (u**2) + (u**3) / 40.0 - (u**4) / 210.0
        # Exact closed form derived by double integration:
        # 1 - 3/u + 6/u^2 - 6(1 - e^{-u})/u^3  ? Wait: verify!
        # Let's check: int_0^t ds int_0^t ds' (t-s)(t-s') (Om/2) e^{-Om|s-s'|}
        # Change to x=t-s, y=t-s' in [0,t]: = Om int_0^t dx x e^{-Om x} int_0^x dy y e^{Om y}
        # int_0^x y e^{Om y} dy = (Om x - 1) e^{Om x}/Om^2 + 1/Om^2
        # Multiply by Om x e^{-Om x} and integrate 0..t:
        #   = (1/Om) int_0^t [Om x^2 - x + x e^{-Om x}] dx
        #   = (1/Om) [Om t^3/3 - t^2/2 + (1 - (1 + Om t) e^{-Om t})/Om^2]
        # Multiply by 3/t^3 (with u = Om t):
        #   = 1 - 3/(2u) + 3*(1 - (1 + u) e^{-u}) / u^3 !!
        # CHECK SMALL u: 1 - (1+u)(1 - u + u^2/2 - u^3/6 + u^4/24 - u^5/120)
        #   = 1 - (1 - u^2/2 + u^3/3 - u^4/8 + u^5/30)
        #   = u^2/2 - u^3/3 + u^4/8 - u^5/30
        # Multiply by 3/u^3: 3/(2u) - 1 + 3u/8 - u^2/10 !!
        # Add 1 - 3/(2u): gives (3/8) u - (1/10) u^2 !! EXACT!!
        return 1.0 - 1.5 / u + 3.0 * (1.0 - (1.0 + u) * np.exp(-u)) / (u**3)
    else:
        # Gaussian f(tau) = (Om/(2 sqrt(pi))) exp(-Om^2 tau^2/4), z = Om t / 2
        z = 0.5 * Omega0 * t
        if z < 1e-3:
            return (3.0 / (4.0 * np.sqrt(np.pi))) * z * (1.0 - (z**2) / 5.0 + (z**4) / 28.0)
        # Exact closed form via x=t-s, y=t-s':
        # int_0^t int_0^t x y (Om/(2 sqrt(pi))) e^{-Om^2 (x-y)^2/4} dx dy
        # Set tau = x - y in [0, t], sum = (x+y)/2:
        # int_0^t dtau f(tau) * 2 int_tau^t dx x (x - tau) = 2 int_0^t dtau f(tau) [t^3/3 - t^2 tau/2 + tau^3/6]
        # Multiply by 3/t^3: int_0^t (2 f(tau)) [1 - (3/2)(tau/t) + (1/2)(tau/t)^3] dtau
        # Let v = Om tau / 2 in [0, z], 2 f(tau) dtau = (2/sqrt(pi)) e^{-v^2} dv:
        #   I0 = erf(z)
        #   I1 = (1/sqrt(pi)) (1 - e^{-z^2})
        #   I3 = (1/sqrt(pi)) (1 - (1 + z^2) e^{-z^2})
        # Result = erf(z) - (3 / (2 sqrt(pi) z)) (1 - e^{-z^2}) + (1 / (2 sqrt(pi) z^3)) (1 - (1 + z^2) e^{-z^2})
        # Wait: check small z!
        #   erf(z) = (2/sqrt(pi)) (z - z^3/3 + z^5/10)
        #   -(3/(2z))(z^2 - z^4/2 + z^6/6) / sqrt(pi) = (1/sqrt(pi)) (-3z/2 + 3z^3/4 - z^5/4)
        #   +(1/(2z^3))(z^4/2 - z^6/3 + z^8/8) / sqrt(pi) = (1/sqrt(pi)) (z/4 - z^3/6 + z^5/16)
        #   Wait: z coeff = (2 - 3/2 + 1/4) = +3/4 !!
        #   z^3 coeff = (-2/3 + 3/4 - 1/6) = (-8 + 9 - 2)/12 = -1/12 ? Wait: int_0^1 (1 - 3/2 r + r^3/2) r^2 dr = 1/3 - 3/8 + 1/12 = (8-9+2)/24 = +1/24 -> *(2/sqrt(pi))*(-z^2) = -z^3/(12 sqrt(pi))? Wait let's check sign!
        #   Wait: 1 - (1+z^2)e^{-z^2} = z^4/2 - z^6/3 + z^8/8!
        #   Let's check I3 = (2/sqrt(pi)) int_0^z v^3 e^{-v^2} dv = (1/sqrt(pi)) int_0^{z^2} w e^{-w} dw = (1/sqrt(pi))(1 - (1+z^2)e^{-z^2})!
        #   So (1/2) I3 / z^3 = (1/(2 sqrt(pi) z^3))(1 - (1+z^2) e^{-z^2})!
        em = np.exp(-z * z)
        return float(
            special.erf(z)
            - 1.5 * (1.0 - em) / (np.sqrt(np.pi) * z)
            + 0.5 * (1.0 - (1.0 + z * z) * em) / (np.sqrt(np.pi) * (z**3))
        )


def cold_atom_3stage_green(s, t1=1.1, dt2=0.035, dt3=1.8, omega=6.7):
    """Exact momentum-to-final-position Green's function G(s) for Kovachy 2015 3-stage delta-kick cooling."""
    t2 = t1 + dt2
    T_tot = t2 + dt3
    s = np.asarray(s, dtype=float)
    G = np.zeros_like(s)
    # Stage 3: free expansion from t2 to T_tot -> G(s) = T_tot - s
    m3 = (s >= t2) & (s <= T_tot)
    G[m3] = T_tot - s[m3]
    # Stage 2: harmonic lens [t1, t2] of frequency omega -> map (x(s), v(s)) through lens then free dt3
    # Impulse dv=1 at s in [t1, t2] gives dx(t2) = sin(w(t2-s))/w, dv(t2) = cos(w(t2-s))
    # -> dx(T_tot) = sin(w(t2-s))/w + dt3 * cos(w(t2-s))
    m2 = (s >= t1) & (s < t2)
    tau2 = t2 - s[m2]
    G[m2] = np.sin(omega * tau2) / omega + dt3 * np.cos(omega * tau2)
    # Stage 1: free expansion [0, t1], then full lens dt2, then free dt3
    # Impulse dv=1 at s < t1 gives dx(t1) = t1 - s, dv(t1) = 1
    # Through lens dt2: dx(t2) = (t1-s)cos(w dt2) + sin(w dt2)/w, dv(t2) = -w(t1-s)sin(w dt2) + cos(w dt2)
    # Free dt3: dx(T_tot) = dx(t2) + dt3 * dv(t2)
    m1 = (s >= 0.0) & (s < t1)
    c2, s2 = np.cos(omega * dt2), np.sin(omega * dt2)
    tau1 = t1 - s[m1]
    G[m1] = tau1 * (c2 - omega * dt3 * s2) + (s2 / omega + dt3 * c2)
    return G


# Precompute 3-stage autocorrelation R_G(tau) = int_0^{T-tau} G(s) G(s+tau) ds once
_CA_T_TOT = 1.1 + 0.035 + 1.8
_CA_N = 1500
_CA_S = np.linspace(0.0, _CA_T_TOT, _CA_N + 1)
_CA_DS = _CA_T_TOT / _CA_N
_CA_G = cold_atom_3stage_green(_CA_S)
_CA_I_WHITE = float(np.trapezoid(_CA_G * _CA_G, _CA_S))
_CA_AUTOCORR = np.correlate(_CA_G, _CA_G, mode="full")[_CA_N:] * _CA_DS
_CA_TAU = np.arange(_CA_N + 1) * _CA_DS


def cold_atom_3stage_I(Omega0, model="OU"):
    """Exact double integral I(Omega0) = int_0^T ds int_0^T ds' G(s) G(s') f(s-s') [s^3]."""
    if np.isinf(Omega0):
        return _CA_I_WHITE
    if model == "OU":
        if Omega0 * _CA_DS > 0.2:
            # Fine analytic weighting when correlation time is short compared to grid spacing
            # Approximate R_G(tau) piecewise linearly on [0, T]
            # Even cleaner: use exact Fourier transform |G_hat(w)|^2!
            w = np.linspace(0.0, 200.0, 4001)
            # Wait: for Omega0 > 200 rad/s, I(Omega0) is within 0.01% of I_white!
            if Omega0 > 500.0:
                return _CA_I_WHITE
            # Direct dense quadrature on [0, min(T, 20/Omega0)]
            t_max = min(_CA_T_TOT, 20.0 / Omega0)
            tau_fine = np.linspace(0.0, t_max, 2001)
            R_fine = np.interp(tau_fine, _CA_TAU, _CA_AUTOCORR)
            return float(np.trapezoid(R_fine * Omega0 * np.exp(-Omega0 * tau_fine), tau_fine))
        return float(np.trapezoid(_CA_AUTOCORR * Omega0 * np.exp(-Omega0 * _CA_TAU), _CA_TAU))
    else:
        if Omega0 > 500.0:
            return _CA_I_WHITE
        t_max = min(_CA_T_TOT, 12.0 / Omega0)
        tau_fine = np.linspace(0.0, t_max, 2001)
        R_fine = np.interp(tau_fine, _CA_TAU, _CA_AUTOCORR)
        return float(np.trapezoid(R_fine * (Omega0 / np.sqrt(np.pi)) * np.exp(-0.25 * (Omega0 * tau_fine) ** 2), tau_fine))


# ==============================================================================
# COLORED BULK HEATING (CSL & DP)
# ==============================================================================
def phonon_suppression_cCSL(rC, Omega0, v_s=3000.0, omega_D=None, model="OU"):
    """Colored suppression factor for CSL bulk heating:
    Phi_CSL = (4 / (3 sqrt(pi))) * int_0^inf u^4 e^{-u^2} f_tilde(omega(u/rC)) du."""
    if np.isinf(Omega0):
        return 1.0
    u = np.linspace(0.0, 8.0, 1001)
    q = u / rC
    om = v_s * q if omega_D is None else np.minimum(v_s * q, omega_D)
    filt = f_tilde_OU(om, Omega0) if model == "OU" else f_tilde_Gauss(om, Omega0)
    return float((4.0 / (3.0 * np.sqrt(np.pi))) * np.trapezoid((u**4) * np.exp(-u * u) * filt, u))


def phi_dp_heating(R0, Omega0, v_s=3000.0, omega_D=4.49e13, m_atom=63.546 * M0, a_lat=3.61e-10,
                   disp_mode="debye_recoil", model="OU"):
    """Exact colored-DP solid-state heating suppression factor:
    Phi_DP(R0, Omega0) = (4 / sqrt(pi)) * int_0^inf u^2 e^{-u^2} f_tilde(omega_eff(u/R0)) du."""
    if np.isinf(Omega0):
        return 1.0
    if disp_mode == "linear" and model == "OU":
        a = R0 * Omega0 / v_s
        if a > 30.0:
            return 1.0 - 1.5 / (a * a) + 3.75 / (a**4)
        if a < 1e-4:
            return 2.0 * a * a * (1.0 - np.sqrt(np.pi) * a)
        return float(2.0 * a * a * (1.0 - np.sqrt(np.pi) * a * special.erfcx(a)))
    u = np.linspace(0.0, 8.0, 1201)
    q = u / R0
    if disp_mode == "linear":
        om = v_s * q
    elif disp_mode == "debye_cap":
        om = np.minimum(v_s * q, omega_D)
    else:  # 'debye_recoil'
        q_bz = np.pi / a_lat
        om_ac = np.minimum(v_s * q, omega_D)
        om_rec = np.maximum(omega_D, HBAR * (q * q) / (2.0 * m_atom))
        om = np.where(q <= q_bz, om_ac, om_rec)
    filt = f_tilde_OU(om, Omega0) if model == "OU" else f_tilde_Gauss(om, Omega0)
    return float((4.0 / np.sqrt(np.pi)) * np.trapezoid((u * u) * np.exp(-u * u) * filt, u))


# ==============================================================================
# DIÓSI-PENROSE GRAVITATIONAL SELF-ENERGY (1D SCHWINGER FACTORIZATION)
# ==============================================================================
def _F_1d(a, s):
    x = a / s
    return np.pi * a * special.erf(x) + np.sqrt(np.pi) * s * np.exp(-np.minimum(x * x, 700.0))


def _I_1d(L, d, u):
    s = 2.0 * np.sqrt(u)
    if d == 0.0:
        x = L / s
        small = x < 0.05
        out = np.empty_like(x)
        if np.any(small):
            xs = x[small]
            x2 = xs * xs
            out[small] = 2.0 * np.sqrt(np.pi) * L * (xs - xs * x2 / 6.0 + xs * (x2**2) / 30.0 - xs * (x2**3) / 168.0)
        if np.any(~small):
            xl = x[~small]
            out[~small] = 2.0 * np.pi * L * special.erf(xl) - 2.0 * np.sqrt(np.pi) * s[~small] * (-np.expm1(-np.minimum(xl * xl, 700.0)))
        return out
    return _F_1d(d + L, s) - 2.0 * _F_1d(d, s) + _F_1d(d - L, s)


def _dI_1d(L, d, u):
    s = 2.0 * np.sqrt(u)
    xd, xL = d / s, L / s
    small = (xd + xL) < 0.15
    out = np.empty_like(u)
    if np.any(small):
        a2, b2 = xL[small] ** 2, xd[small] ** 2
        out[small] = (L * L) * np.sqrt(np.pi / u[small]) * b2 * (
            1.0 - 0.5 * (a2 + b2) + (a2 * a2 + b2 * b2) / 6.0 + (5.0 / 12.0) * a2 * b2
        )
    if np.any(~small):
        ul = u[~small]
        out[~small] = _I_1d(L, 0.0, ul) - _I_1d(L, d, ul)
    return out


def deltaE_DP_cube_Diosi(R0, L, d=None, rho=2270.0, m_atom=M_NUC_C, include_discrete=True):
    """Exact 1D Schwinger-factorized Delta E^D(d; R_0) [J] (Diósi convention) for a 3D cube of side L."""
    if d is None:
        d = 4.0 * L
    M = rho * (L**3)
    N = M / m_atom
    u_min = R0 * R0
    u_max = max(u_min * 1e12, (20.0 * d) ** 2)
    z = np.linspace(0.0, np.log(u_max / u_min), 1200)
    u = u_min * np.exp(z)
    Ip = _I_1d(L, 0.0, u)
    dI = _dI_1d(L, d, u)
    val_cont = (G_N * (rho**2) / (2.0 * np.pi**2)) * float(np.trapezoid(u * (Ip**2) * dI, z))
    val_cont += G_N * (M**2) * (d**2) / (12.0 * np.sqrt(np.pi) * (u_max**1.5))
    val_disc = 0.0
    if include_discrete:
        a_ws = (3.0 / (4.0 * np.pi * (rho / m_atom))) ** (1.0 / 3.0)
        if R0 < a_ws:
            val_disc = G_N * N * (m_atom**2) * (1.0 / (np.sqrt(np.pi) * R0) - 1.0 / (np.sqrt(np.pi) * a_ws))
    return val_cont + val_disc


def deltaE_DP_plate2D_Diosi(R0, L, d=None, m_atom=M_NUC_C):
    """Exact 1D Schwinger-factorized Delta E^D(d; R_0) [J] (Diósi conv.) for a 2D graphene square plate."""
    if d is None:
        d = 4.0 * L
    a_gr = 2.46e-10
    n_areal = 2.0 / (0.5 * np.sqrt(3.0) * a_gr**2)
    sigma_mass = n_areal * m_atom
    M = sigma_mass * (L**2)
    N = M / m_atom
    u_min = R0 * R0
    u_max = max(u_min * 1e12, (20.0 * d) ** 2)
    z = np.linspace(0.0, np.log(u_max / u_min), 1200)
    u = u_min * np.exp(z)
    Ip = _I_1d(L, 0.0, u)
    dI = _dI_1d(L, d, u)
    Iz = np.sqrt(np.pi / u)
    val_cont = (G_N * (sigma_mass**2) / (2.0 * np.pi**2)) * float(np.trapezoid(u * Iz * Ip * dI, z))
    val_cont += G_N * (M**2) * (d**2) / (12.0 * np.sqrt(np.pi) * (u_max**1.5))
    a_ws2 = 1.0 / np.sqrt(np.pi * n_areal)
    val_disc = 0.0
    if R0 < a_ws2:
        val_disc = G_N * N * (m_atom**2) * (1.0 / (np.sqrt(np.pi) * R0) - 1.0 / (np.sqrt(np.pi) * a_ws2))
    return val_cont + val_disc


def R0_max_macro_cDP(Omega0, L=10e-6, dim=3, model="OU", convention="Diosi", t_obs=1e-2):
    """Exact non-Markovian DP macroscopicity upper bound R_0^{max}(Omega0):
    Collapse requires (Delta E / hbar) * g(t_obs; Omega0) >= 1."""
    conv_fac = 1.0 if convention == "Diosi" else EIGHT_PI
    g_fac = (g_over_t_OU(t_obs, Omega0) if model == "OU" else g_over_t_Gauss(t_obs, Omega0)) * t_obs
    eval_dE = (lambda R: deltaE_DP_cube_Diosi(R, L)) if dim == 3 else (lambda R: deltaE_DP_plate2D_Diosi(R, L))
    # Plateau collapse time at R0 = 1e-11 m (well below L, above nuclear self-energy)
    tau_plat = HBAR / (conv_fac * eval_dE(1e-11))
    # Check if even R0 = 1e-15 m collapses within t_obs
    val_lo = (conv_fac * eval_dE(1e-15) / HBAR) * g_fac
    if val_lo < 1.0:
        return 0.0, tau_plat
    logR = optimize.brentq(lambda lr: np.log((conv_fac * eval_dE(10.0**lr) / HBAR) * g_fac), -15.0, -1.0, xtol=1e-6)
    return 10.0**logR, tau_plat


# ==============================================================================
# DISSIPATIVE CSL & DP FORMULAS
# ==============================================================================
def chi_cd(r_len, T0, m_a):
    if np.isinf(T0):
        return np.zeros_like(r_len, dtype=float) if np.ndim(r_len) else 0.0
    return HBAR**2 / (8.0 * m_a * KB * T0 * np.asarray(r_len, dtype=float) ** 2)


def lambda_min_graphene_CD(rC, T0, m_a_disk=M0, t_obs=1e-2):
    """Exact T_0-dependent CD-dCSL graphene-disk lower bound (1408.6446 Eqs. (40)-(43) & 1808.01143 Eqs. (9)-(10))."""
    rC_arr = np.asarray(rC, dtype=float)
    c = chi_cd(rC_arr, T0, m_a_disk)
    return ((1.0 + c) ** 3) * lambda_min_graphene_white(rC_arr * (1.0 + c), t_obs=t_obs)


def lambda_max_damping_CD(rC, T0, M, R, gamma_exp, m_a):
    """CD-dCSL mechanical damping bound (exact Eq. (5) x Eq. (7) of 2008.06245, fixing printed Eq. (8) extraneous-m_a typo)."""
    if np.isinf(T0):
        return np.full_like(rC, np.inf, dtype=float) if np.ndim(rC) else np.inf
    rC_arr = np.asarray(rC, dtype=float)
    c = chi_cd(rC_arr, T0, m_a)
    K_val = K_sphere(R / (rC_arr * (1.0 + c)))
    return (2.0 * KB * T0 * (M0**2) * (R**4) * gamma_exp) / (3.0 * (HBAR**2) * M * (rC_arr**2) * K_val)


def J4_CSL_unit(rC):
    """Exact many-body O(beta^2 k^4) anti-damping integral J_4^{CSL} / lambda = (1/3) int d^3k/(2pi)^3 (D_k/lambda) k^4
    = 5 hbar^2 / (4 m0^2 rC^4) [kg^0 m^2 s^-2 * m^-4 / ... -> units of (hbar^2 beta^2 / 16) * J_4 = s^-1]."""
    return 5.0 * (HBAR**2) / (4.0 * (M0**2) * (np.asarray(rC, dtype=float) ** 4))


def lambda_max_damping_LF(rC, T_beta, M, R, gamma_exp, include_exact_beta2=False):
    """LF-dCSL mechanical damping bound (2401.04665 Eq. (23) + exact many-body O(beta^2 k^4) anti-damping).
    From exact N-body adjoint Lindbladian (2301.07661 Eq. (27)):
      Gamma_CM^exact = (hbar^2 beta / (2 M)) * eta_tot - (hbar^2 beta^2 / 16) * J_4^CSL,
      where J_4^CSL / lambda = 5 hbar^2 / (4 m0^2 rC^4)."""
    if np.isinf(T_beta):
        return np.full_like(rC, np.inf, dtype=float) if np.ndim(rC) else np.inf
    rC_arr = np.atleast_1d(np.asarray(rC, dtype=float))
    eb = eta_bar_sphere(rC_arr, M, R)
    fac = np.ones_like(rC_arr)
    if include_exact_beta2:
        # Exact ratio: [(hbar^2 beta^2 / 16) * J4_unit] / [(hbar^2 beta / (2 M)) * eb] = (M / (8 k_B T_beta)) * J4_unit / eb
        fac = 1.0 - (M / (8.0 * KB * T_beta)) * J4_CSL_unit(rC_arr) / eb
    out = np.where(fac > 0.0, (2.0 * M * KB * T_beta * gamma_exp) / ((HBAR**2) * eb * np.where(fac > 0, fac, 1.0)), np.inf)
    return float(out[0]) if np.ndim(rC) == 0 else out


def eta_DP_sphere_cont(R0, M, R):
    """Continuum homogeneous-sphere DP momentum diffusion eta_DP [m^-2 s^-1] (Diósi conv.)."""
    return (G_N * (M**2) / (HBAR * np.sqrt(np.pi) * (R**3))) * I_DP_sphere(R / np.asarray(R0, dtype=float))


def J4_DP_exact(R0):
    """Exact many-body O(beta^2 k^4) anti-damping integral J_4^{DP} = (1/3) int d^3k/(2pi)^3 D_k^{DP} k^4
    = hbar G / (4 sqrt(pi) R0^5), independent of M, R, and internal structure."""
    return HBAR * G_N / (4.0 * np.sqrt(np.pi) * (np.asarray(R0, dtype=float) ** 5))


def Gamma_CM_LF_DP_exact(R0, T_beta, M, R, m_atom=M_NUC_SIO2, include_granular=False):
    """Exact non-truncated many-body CM friction rate Gamma_CM^exact = Gamma_lead - Gamma_anti for LF-dDP
    derived directly from 2301.07661 Eq. (27) without rigid-body pre-projection inside L_k:
      Gamma_lead = (hbar^2 beta / (2 M)) * eta_DP^tot,
      Gamma_anti = (hbar^2 beta^2 / 16) * J_4^DP = hbar^3 beta^2 G / (64 sqrt(pi) R0^5).
    In the granular regime (R0 < a_ws), the exact diagonal a=b sum in <|mu_k|^2> contributes
    eta_gran = G M m_eff / (6 sqrt(pi) hbar R0^3) with zero Debye-Waller suppression on a=b."""
    eta_c = float(eta_DP_sphere_cont(R0, M, R))
    if include_granular:
        rho = M / ((4.0 / 3.0) * np.pi * (R**3))
        m_eff = M0 if R0 < 3.0e-15 else m_atom
        a_ws = (3.0 / (4.0 * np.pi * (rho / m_atom))) ** (1.0 / 3.0)
        eta_g = G_N * M * m_eff / (6.0 * np.sqrt(np.pi) * HBAR * (R0**3))
        eta_cav = (G_N * M * m_eff / (HBAR * np.sqrt(np.pi) * (a_ws**3))) * float(I_DP_sphere(a_ws / R0))
        eta_tot = eta_c + max(0.0, eta_g - eta_cav)
    else:
        eta_tot = eta_c
    beta = 1.0 / (KB * T_beta)
    g_lead = (HBAR**2 * beta / (2.0 * M)) * eta_tot
    g_anti = (HBAR**2 * (beta**2) / 16.0) * float(J4_DP_exact(R0))
    return g_lead - g_anti, g_lead, g_anti


def gamma_CD_DP_pontin_single(R0, T_DP, M):
    """CD-dDP damping rate under Pontin 2020 single-particle CM prescription m_a = M (1907.06046 Sec. II / Methods)."""
    chi = HBAR**2 / (8.0 * M * KB * T_DP * (R0**2))
    R0p = R0 * (1.0 + chi)
    eta = G_N * (M**2) / (6.0 * np.sqrt(np.pi) * HBAR * (R0p**3))
    return (HBAR**2 / (2.0 * M * KB * T_DP)) * eta * (1.0 + chi)


def verify_exact_nbody_LF_operator():
    """Matrix-free exact finite-dimensional 2-particle quantum operator test of the many-body LF adjoint
    Lindbladian (2301.07661 Eq. (27)) on a 1D discrete momentum grid with unequal masses (m1 != m2)
    and destructive form-factor interference (|mu_k|^2 / M^2 << 1).
    Proves to machine precision (~1e-15):
      (i)   Term 1 of D^dag(P_CM) = 0,
      (ii)  Term 2 of D^dag(P_CM) = -(beta / (2 M)) * (2 k^2 <|mu_k|^2>) * <P_CM>,
      (iii) Term 3 of D^dag(P_CM) = +(hbar^2 beta^2 / 16) * (2 k^4) * <P_CM> (EXACT N-body, NO |mu_k|^2/M^2!),
      (iv)  Full Lindblad D^dag(P_CM) (without absorbing H_ct) == T1 + T2 + T3 (proving [H_ct, P_CM] = 0),
      (v)   D^dag_diss(X_CM) = 0 identically (vanishes by k -> -k antisymmetry)."""
    hbar, k0, beta = 1.0, 0.5, 0.37
    m1, m2 = 1.7, 2.3
    M = m1 + m2
    Nmax = 42
    n_vals = np.arange(-Nmax, Nmax + 1, dtype=float)
    dim = len(n_vals)
    p1 = (n_vals[:, None]) * (hbar * k0)
    p2 = (n_vals[None, :]) * (hbar * k0)
    P_CM = p1 + p2
    dk = 4
    k = dk * k0

    # Prepare tightly bound 2-particle wavepacket with <P_CM> = P0 and r0 = pi/k (|mu_k|^2 << M^2)
    P0 = 2.0
    r0 = np.pi / k
    sig_P, sig_q = 1.5, 2.0
    q_rel = (m2 * p1 - m1 * p2) / M
    psi = (
        np.exp(-((P_CM - P0) ** 2) / (4.0 * sig_P**2))
        * np.exp(-(q_rel**2) / (4.0 * sig_q**2))
        * np.exp(-1j * r0 * q_rel / hbar)
    )
    psi /= np.linalg.norm(psi)

    def shift1(arr, s):
        out = np.zeros_like(arr)
        if s > 0:
            out[s:, :] = arr[:-s, :]
        elif s < 0:
            out[:s, :] = arr[-s:, :]
        else:
            out[:] = arr
        return out

    def shift2(arr, s):
        out = np.zeros_like(arr)
        if s > 0:
            out[:, s:] = arr[:, :-s]
        elif s < 0:
            out[:, :s] = arr[:, -s:]
        else:
            out[:] = arr
        return out

    def apply_rho(arr, s):
        return m1 * shift1(arr, s) + m2 * shift2(arr, s)

    def apply_J(arr, s):
        return 0.5 * (p1 * shift1(arr, s) + shift1(p1 * arr, s)) + 0.5 * (p2 * shift2(arr, s) + shift2(p2 * arr, s))

    def apply_L(arr, s, k_s):
        # Exact FT of L(r) = rho(r) - i (hbar beta / 4) div J(r) is L_k = rho_k - (hbar beta / 4) k J_k
        return apply_rho(arr, s) - (hbar * beta / 4.0) * k_s * apply_J(arr, s)

    def apply_Ldag(arr, s, k_s):
        # (rho_k)^dag = rho_{-k}, (k J_k)^dag = k J_{-k}
        return apply_rho(arr, -s) - (hbar * beta / 4.0) * k_s * apply_J(arr, -s)

    def apply_P(arr):
        return P_CM * arr

    def comm_apply(A, B, arr):
        return A(B(arr)) - B(A(arr))

    def acomm_apply(A, B, arr):
        return A(B(arr)) + B(A(arr))

    exp_P = float(np.vdot(psi, apply_P(psi)).real)
    exp_mu2 = float(np.vdot(psi, apply_rho(apply_rho(psi, dk), -dk)).real)

    # Evaluate T1, T2, T3 summed over q in {+k, -k} (D_{+k} = D_{-k} = 1)
    T1_psi = np.zeros_like(psi)
    T2_psi = np.zeros_like(psi)
    T3_psi = np.zeros_like(psi)
    Dfull_psi = np.zeros_like(psi)
    for s, ks in [(dk, k), (-dk, -k)]:
        rho_q = lambda a, s=s: apply_rho(a, s)
        rho_mq = lambda a, s=s: apply_rho(a, -s)
        kJ_q = lambda a, s=s, ks=ks: ks * apply_J(a, s)
        kJ_mq = lambda a, s=s, ks=ks: ks * apply_J(a, -s)
        T1_psi += -(1.0 / (2.0 * hbar**2)) * comm_apply(rho_mq, lambda a: comm_apply(rho_q, apply_P, a), psi)
        T2_psi += -(1.0 / (2.0 * hbar**2)) * (hbar * beta / 2.0) * acomm_apply(kJ_q, lambda a: comm_apply(rho_mq, apply_P, a), psi)
        T3_psi += -(1.0 / (2.0 * hbar**2)) * (hbar**2 * beta**2 / 16.0) * comm_apply(kJ_mq, lambda a: comm_apply(kJ_q, apply_P, a), psi)
        # Unmodified Lindbladian L_q^dag P L_q - 0.5 {L_q^dag L_q, P}
        Lq = lambda a, s=s, ks=ks: apply_L(a, s, ks)
        Lqdag = lambda a, s=s, ks=ks: apply_Ldag(a, s, ks)
        Dfull_psi += (1.0 / (hbar**2)) * (
            Lqdag(apply_P(Lq(psi))) - 0.5 * (Lqdag(Lq(apply_P(psi))) + apply_P(Lqdag(Lq(psi))))
        )

    eT1 = float(np.vdot(psi, T1_psi).real)
    eT2 = float(np.vdot(psi, T2_psi).real)
    eT3 = float(np.vdot(psi, T3_psi).real)
    eFull = float(np.vdot(psi, Dfull_psi).real)

    pred_T2 = -(beta / (2.0 * M)) * (2.0 * k**2 * exp_mu2) * exp_P
    pred_T3_exact = +(hbar**2 * beta**2 / 16.0) * (2.0 * k**4) * exp_P
    pred_T3_rigid = +(hbar**2 * beta**2 / (16.0 * M**2)) * (2.0 * k**4 * exp_mu2) * exp_P

    # Also verify exact operator identity D^dag_diss(X_CM) = 0 using exact spectral derivative X = i hbar (m1/M d/dp1 + m2/M d/dp2)
    # Since psi is exponentially localized away from grid edges (<1e-15 at |n|=Nmax), FFT derivative is exact to machine precision!
    x_freq = 2.0 * np.pi * np.fft.fftfreq(dim, d=hbar * k0)  # conjugate coordinate x (in units where e^{i x p / hbar} -> x / hbar)

    def apply_X(arr):
        # d/dp1 of f(p1) -> ifft(1j * freq * fft(f)), so i hbar d/dp1 -> -hbar * ifft(freq * fft(f))
        x1_arr = -hbar * np.fft.ifft(x_freq[:, None] * np.fft.fft(arr, axis=0), axis=0)
        x2_arr = -hbar * np.fft.ifft(x_freq[None, :] * np.fft.fft(arr, axis=1), axis=1)
        return (m1 / M) * x1_arr + (m2 / M) * x2_arr

    X1_psi = np.zeros_like(psi)
    X2_psi = np.zeros_like(psi)
    X3_psi = np.zeros_like(psi)
    for s, ks in [(dk, k), (-dk, -k)]:
        rho_q = lambda a, s=s: apply_rho(a, s)
        rho_mq = lambda a, s=s: apply_rho(a, -s)
        kJ_q = lambda a, s=s, ks=ks: ks * apply_J(a, s)
        kJ_mq = lambda a, s=s, ks=ks: ks * apply_J(a, -s)
        X1_psi += -(1.0 / (2.0 * hbar**2)) * comm_apply(rho_mq, lambda a: comm_apply(rho_q, apply_X, a), psi)
        X2_psi += -(1.0 / (2.0 * hbar**2)) * (hbar * beta / 2.0) * acomm_apply(kJ_q, lambda a: comm_apply(rho_mq, apply_X, a), psi)
        X3_psi += -(1.0 / (2.0 * hbar**2)) * (hbar**2 * beta**2 / 16.0) * comm_apply(kJ_mq, lambda a: comm_apply(kJ_q, apply_X, a), psi)
    eX_tot = abs(np.vdot(psi, X1_psi + X2_psi + X3_psi))

    return {
        "mu2_ratio": exp_mu2 / (M**2),
        "err_T1": abs(eT1),
        "err_T2": abs(eT2 - pred_T2) / abs(pred_T2),
        "err_T3_exact": abs(eT3 - pred_T3_exact) / abs(pred_T3_exact),
        "rigid_wrong_factor": pred_T3_exact / pred_T3_rigid,
        "err_full_vs_sum": abs(eFull - (eT1 + eT2 + eT3)),
        "err_DX": float(eX_tot),
    }


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    t0 = time.perf_counter()
    print("=" * 84)
    print("PHYSICS COMMONS PC-001808 — FULL VERIFICATION SUITE")
    print("=" * 84)

    # --------------------------------------------------------------------------
    # SECTION 1: CALIBRATION BENCHMARKS AGAINST PRIMARY PUBLISHED PAPERS
    # --------------------------------------------------------------------------
    print("\n[SECTION 1] CALIBRATION BENCHMARKS AGAINST PRIMARY LITERATURE")

    # 1.1 Toroš-Bassi graphene disk (1601.02931)
    lm_1e7 = float(lambda_min_graphene_white(1e-7))
    lm_1e5 = float(lambda_min_graphene_white(1e-5))
    lm_1e0 = float(lambda_min_graphene_white(1.0))
    print(f"  1.1 Toroš-Bassi disk: lambda_min(1e-7 m)={lm_1e7:.3e}, (1e-5 m)={lm_1e5:.3e}, (1 m)={lm_1e0:.3e} s^-1")
    assert abs(lm_1e7 - 6.94e-17) / 6.94e-17 < 0.02
    assert abs(lm_1e5 - 3.14e-20) / 3.14e-20 < 0.02
    assert abs(lm_1e0 - 2.78e-10) / 2.78e-10 < 0.02

    # 1.2 Vinante 2020 multilayer cantilever (2002.09782 Fig. 4)
    S_F_cant = 2.07e-36  # one-sided 95% CL upper bound (N^2/Hz)
    lv_1e7 = S_F_cant / (2.0 * HBAR**2 * eta_bar_multilayer_vinante2020(1e-7))
    lv_1e5 = S_F_cant / (2.0 * HBAR**2 * eta_bar_multilayer_vinante2020(1e-5))
    print(f"  1.2 Vinante 2020 cantilever: lambda_max(1e-7 m)={lv_1e7:.3e}, (1e-5 m)={lv_1e5:.3e} s^-1")
    assert 1.7e-10 < lv_1e7 < 2.1e-10
    assert 0.95e-12 < lv_1e5 < 1.25e-12

    # 1.3 LISA Pathfinder 2018 (1606.04581 Eqs. (11)-(13) + 2203.04231)
    S_F_lpf = 3.15e-30  # one-sided relative force PSD at 1 mHz (N^2/Hz)
    llpf_1e7 = S_F_lpf / (HBAR**2 * eta_bar_LPF(1e-7))
    llpf_2cm = S_F_lpf / (HBAR**2 * eta_bar_LPF(2e-2))
    print(f"  1.3 LISA Pathfinder 2018: lambda_max(1e-7 m)={llpf_1e7:.3e}, (2 cm)={llpf_2cm:.3e} s^-1")
    assert abs(llpf_1e7 - 3.74e-9) / 3.74e-9 < 0.03
    assert abs(llpf_2cm - 4.44e-19) / 4.44e-19 < 0.03

    # 1.4 XENONnT 2026 (2506.05507 + 2301.09920) CSL vs DP cross-model rate calibration
    rate_csl_tyr = XENONNT_CSL_95CL * _XE_CSL_INT_INF * N_XE_PER_TONNE * YEAR
    rate_dp_tyr = _XE_DP_RATE_LIMIT * N_XE_PER_TONNE * YEAR
    rel_xe = abs(rate_csl_tyr - rate_dp_tyr) / rate_csl_tyr
    print(f"  1.4 XENONnT 2026 95% CL rate: CSL={rate_csl_tyr:.1f}, DP={rate_dp_tyr:.1f} events/(t*yr) (diff={100*rel_xe:.2f}%)")
    assert rel_xe < 0.03

    # 1.5 Bulk heating: Cu cryostat (2109.14980) & Moon 3sigma (2406.04463)
    # CSL: P/M = (3 hbar^2 / (4 m0^2)) * (lambda / rC^2)
    csl_cu = 1e-11 / (3.0 * HBAR**2 / (4.0 * M0**2))
    csl_moon = 2.884e-12 / (3.0 * HBAR**2 / (4.0 * M0**2))
    # DP (Diósi): P/M = G hbar / (4 sqrt(pi) R0^3)
    dp_cu = (G_N * HBAR / (4.0 * np.sqrt(np.pi) * 1e-11)) ** (1.0 / 3.0)
    dp_moon = (G_N * HBAR / (4.0 * np.sqrt(np.pi) * 2.884e-12)) ** (1.0 / 3.0)
    print(f"  1.5 Bulk heating: Moon CSL<{csl_moon:.3e} s^-1 m^-2; Cu DP R0>{dp_cu:.3e} m, Moon DP R0>{dp_moon:.3e} m")
    assert abs(csl_moon - 9.533e2) / 9.533e2 < 0.005
    assert abs(dp_cu - 4.63e-12) / 4.63e-12 < 0.01

    # 1.6 Cold atoms (1605.01891 Eq. (26) Kovachy 2015 3-stage delta-kick)
    # Velocity diffusion D_v = (hbar^2 / (2 m0^2)) * (lambda / rC^2) (atomic mass cancels in 87Rb!).
    # Matching 1605.01891 white-noise bound: lambda/rC^2 <= (2 m0^2 / hbar^2) * (<Delta x^2>_exp / I_white)
    # with sigma_x = 1.71e-4 m (50 pK Kovachy 2015 cloud) -> 4.683e6 s^-1 m^-2.
    sigma_x_kovachy = 1.71e-4  # m (Kovachy et al. 2015 PRL 114, 143004 50 pK cloud waist after 3-stage sequence)
    csl_ca_white = (2.0 * (M0**2) / (HBAR**2)) * (sigma_x_kovachy**2) / _CA_I_WHITE
    print(f"  1.6 Cold atoms (Kovachy 2015): I_white={_CA_I_WHITE:.5f} s^3 -> lambda/rC^2 < {csl_ca_white:.3e} s^-1 m^-2")
    assert abs(_CA_I_WHITE - 3.09657) < 0.002
    assert 4.4e6 < csl_ca_white < 5.0e6

    # 1.7 Figurato et al. 2024 DP macroscopicity (2406.18494) & 8*pi convention audit
    R0_2d_25_P, tau_2d_25_P = R0_max_macro_cDP(np.inf, L=25e-6, dim=2, convention="Penrose")
    R0_2d_246_P, tau_2d_246_P = R0_max_macro_cDP(np.inf, L=246e-6, dim=2, convention="Penrose")
    R0_2d_246_D, tau_2d_246_D = R0_max_macro_cDP(np.inf, L=246e-6, dim=2, convention="Diosi")
    R0_3d_1_P, tau_3d_1_P = R0_max_macro_cDP(np.inf, L=1e-6, dim=3, convention="Penrose")
    R0_3d_1_D, tau_3d_1_D = R0_max_macro_cDP(np.inf, L=1e-6, dim=3, convention="Diosi")
    R0_3d_10_P, tau_3d_10_P = R0_max_macro_cDP(np.inf, L=10e-6, dim=3, convention="Penrose")
    R0_3d_10_D, tau_3d_10_D = R0_max_macro_cDP(np.inf, L=10e-6, dim=3, convention="Diosi")
    # Critical cube side L_min for collapse within 10 ms in Diósi convention: tau_plat^D = 1.88e-1 * (1e-6 / L)^5 = 1e-2 s
    L_min_cube_D = optimize.brentq(lambda L: HBAR / deltaE_DP_cube_Diosi(1e-11, L) - 1e-2, 1e-6, 5e-6)
    print(f"  1.7 Figurato 2024 (Penrose): 2D 25um tau={tau_2d_25_P:.2f} s; 2D 246um R0_max={R0_2d_246_P:.3e} m")
    print(f"      3D 1um cube: Penrose tau={tau_3d_1_P:.2e} s, R0_max={R0_3d_1_P:.3e} m | Diósi tau={tau_3d_1_D:.3e} s (CLOSED! need L>{L_min_cube_D*1e6:.3f} um)")
    print(f"      3D 10um cube: Penrose R0_max={R0_3d_10_P:.4e} m | Diósi R0_max={R0_3d_10_D:.4e} m (ratio={R0_3d_10_P/R0_3d_10_D:.4f}, (8pi)^1/3={EIGHT_PI_CBRT:.4f})")
    assert 2.0 < tau_2d_25_P < 3.2
    assert 0.9e-4 < R0_2d_246_P < 1.6e-4
    assert R0_2d_246_D == 0.0 and R0_3d_1_D == 0.0  # Neither collapses in 10 ms under Diósi conv.!
    assert 2.0e-7 < R0_3d_1_P < 3.0e-7
    assert abs(R0_3d_10_D - 1.345e-4) / 1.345e-4 < 0.01
    assert abs((R0_3d_10_P / R0_3d_10_D) - EIGHT_PI_CBRT) < 0.03

    # 1.8 Vinante 2020 CD-dCSL calibration (2008.06245 Fig. 5, fixing Eq. (8) extraneous-m_a typo)
    l_vin_16um = float(lambda_max_damping_CD(16e-6, 1e-9, M_VIN, R_VIN, G_VIN, M_NUC_NDFEB))
    l_vin_1mm = float(lambda_max_damping_CD(1e-3, 1.0, M_VIN, R_VIN, G_VIN, M_NUC_NDFEB))
    print(f"  1.8 Vinante 2020 CD-dCSL: (16um, 1nK)->{l_vin_16um:.3e} s^-1; (1mm, 1K)->{l_vin_1mm:.3e} s^-1")
    assert 1.0e-21 < l_vin_16um < 1.25e-21
    assert 1.15e-9 < l_vin_1mm < 1.40e-9

    # 1.9 Di Bartolomeo & Carlesso 2024 LF-dCSL & LF-dDP calibration (2401.04665)
    rCs_cal = np.logspace(-10, -2, 2001)
    lmin_cal = lambda_min_graphene_white(rCs_cal)
    # T_beta_crit where max_rC [lambda_max_LF(rC, T) / lambda_min(rC)] = 1 (linear in T!)
    lmax_vin_1K = lambda_max_damping_LF(rCs_cal, 1.0, M_VIN, R_VIN, G_VIN)
    lmax_dan_1K_95 = lambda_max_damping_LF(rCs_cal, 1.0, M_DAN, R_DAN_189, G_DAN_113)
    lmax_dan_1K_2401 = lambda_max_damping_LF(rCs_cal, 1.0, M_DAN, R_DAN_150, G_DAN_80)
    T_crit_LF_95 = 1.0 / float(np.max(np.minimum(lmax_vin_1K, lmax_dan_1K_95) / lmin_cal))
    T_crit_LF_2401 = 1.0 / float(np.max(np.minimum(lmax_vin_1K, lmax_dan_1K_2401) / lmin_cal))
    rC_bn_LF = float(rCs_cal[np.argmax(np.minimum(lmax_vin_1K, lmax_dan_1K_95) / lmin_cal)])
    # LF-dDP continuum plateaus
    T_plat_dan_2401 = G_N * M_DAN * HBAR / (2.0 * KB * (R_DAN_150**3) * G_DAN_80)
    T_plat_dan_95 = G_N * M_DAN * HBAR / (2.0 * KB * (R_DAN_189**3) * G_DAN_113)
    T_plat_vin = G_N * M_VIN * HBAR / (2.0 * KB * (R_VIN**3) * G_VIN)
    print(f"  1.9 LF-dCSL closure: T_beta^crit={T_crit_LF_95:.3e} K (2401 params: {T_crit_LF_2401:.3e} K, bottleneck rC={rC_bn_LF:.3e} m)")
    print(f"      LF-dDP plateaus: Dania(2401)={T_plat_dan_2401:.2e} K, Dania(95%CL)={T_plat_dan_95:.2e} K, Vinante={T_plat_vin:.2e} K")
    assert abs(T_crit_LF_95 - 6.121e-9) / 6.121e-9 < 0.005
    assert abs(T_crit_LF_95 - T_crit_LF_2401) / T_crit_LF_95 < 1e-6  # Bottleneck is purely Vinante 2020!
    assert abs(T_plat_dan_2401 - 6.47e-12) / 6.47e-12 < 0.01
    assert abs(T_plat_vin - 1.40e-13) / 1.40e-13 < 0.01

    # --------------------------------------------------------------------------
    # SECTION 2: INDEPENDENT VERIFICATION OF ANALYTICAL IDENTITIES
    # --------------------------------------------------------------------------
    print("\n[SECTION 2] ANALYTICAL IDENTITIES VERIFIED BY DIRECT QUADRATURE")

    # 2.1 Non-Markovian factor g(t; Omega0)/t vs 2D dblquad (split triangle s'<=s to avoid |s-s'| cusp)
    t_test, Om_test = 1.0, 1.7
    q_ou, _ = integrate.dblquad(lambda sp, s: Om_test * np.exp(-Om_test * (s - sp)), 0.0, t_test, 0.0, lambda s: s)
    q_ga, _ = integrate.dblquad(lambda sp, s: (Om_test / np.sqrt(np.pi)) * np.exp(-0.25 * (Om_test * (s - sp))**2),
                                0.0, t_test, 0.0, lambda s: s)
    err_g_ou = abs(g_over_t_OU(t_test, Om_test) - q_ou / t_test) / (q_ou / t_test)
    err_g_ga = abs(g_over_t_Gauss(t_test, Om_test) - q_ga / t_test) / (q_ga / t_test)
    print(f"  2.1 g(t;Omega0)/t vs dblquad: OU rel_err={err_g_ou:.2e}, Gauss rel_err={err_g_ga:.2e}")
    assert err_g_ou < 1e-12 and err_g_ga < 1e-12

    # 2.2 Exact free cCSL variance vs 2D dblquad (+ verifying exact verbatim printed typos in 1605.01891 Eq. (55) & 1805.10100 Sec. 5 fn. 2)
    q_ca_ou, _ = integrate.dblquad(
        lambda sp, s: (3.0 / t_test**3) * (t_test - s) * (t_test - sp) * Om_test * np.exp(-Om_test * (s - sp)),
        0.0, t_test, 0.0, lambda s: s,
    )
    q_ca_ga, _ = integrate.dblquad(
        lambda sp, s: (3.0 / t_test**3) * (t_test - s) * (t_test - sp) * (Om_test / np.sqrt(np.pi)) * np.exp(-0.25 * (Om_test * (s - sp))**2),
        0.0, t_test, 0.0, lambda s: s,
    )
    f_ex_ou = cold_atom_free_cCSL_exact(t_test, Om_test, "OU")
    f_ex_ga = cold_atom_free_cCSL_exact(t_test, Om_test, "Gauss")
    err_ca_ou = abs(f_ex_ou - q_ca_ou) / q_ca_ou
    err_ca_ga = abs(f_ex_ga - q_ca_ga) / q_ca_ga
    # Verbatim printed formulas in dimensionless ratio (normalized to white-noise t^3/3):
    # - Exact bracket in 1805.10100 Sec. 5 fn. 2 normalization: [t^3/3 - t^2 tau/2 + tau^2 (tau - (t+tau)e^{-t/tau})] / (t^3/3) = f_ex_ou.
    # - 1805.10100 Sec. 5 fn. 2 printed: [t^3/2 - t^2 tau/2 + tau^2 (tau - (t+tau)e^{-t/tau})] / (t^3/3) = f_ex_ou + 0.5 (misprinted t^3/2 for t^3/3!).
    # - 1605.01891 Eq. (55) printed: [t^3/6 - (t tau/2)(1/2 + e^{-t/tau}) + (tau^3/2)(1 - e^{-t/tau})] (dimensionally inconsistent middle term t*tau [s^2] vs t^3 [s^3]!).
    u_t = Om_test * t_test
    tau_t = 1.0 / Om_test
    f_car_fn2_ratio = (0.5 * t_test**3 - 0.5 * t_test**2 * tau_t + (tau_t**2) * (tau_t - (t_test + tau_t) * np.exp(-u_t))) / (t_test**3 / 3.0)
    # Dimensionally inconsistent check on 1605.01891 Eq. (55): evaluating numerically in SI (t=1 s) vs t=10 s changes the dimensionless ratio!
    def _bil55_raw_ratio(t_val, u_val):
        tau_val = t_val / u_val
        bracket = (t_val**3) / 6.0 - 0.5 * t_val * tau_val * (0.5 + np.exp(-u_val)) + 0.5 * (tau_val**3) * (1.0 - np.exp(-u_val))
        return bracket / ((t_val**3) / 6.0)
    f_bil_1s = _bil55_raw_ratio(1.0, u_t)
    f_bil_10s = _bil55_raw_ratio(10.0, u_t)
    print(f"  2.2 Free cCSL variance vs dblquad: OU rel_err={err_ca_ou:.2e}, Gauss rel_err={err_ca_ga:.2e}")
    print(f"      At u=1.7: exact={f_ex_ou:.5f} | 1805.10100 fn.2={f_car_fn2_ratio:.5f} (exact+0.5!) | 1605.01891 Eq.(55) dim-broken: t=1s->{f_bil_1s:.4f}, t=10s->{f_bil_10s:.4f}")
    assert err_ca_ou < 1e-8 and err_ca_ga < 1e-8
    assert abs((f_car_fn2_ratio - f_ex_ou) - 0.5) < 1e-14
    assert abs(f_bil_1s - f_bil_10s) > 0.5  # confirms dimensional inconsistency of 1605.01891 Eq. (55)!

    # 2.3 Exact pinch-and-rebound minimum of cCSL margin vs minimize_scalar
    w_lpf = 2.0 * np.pi * 1.0e-3
    t_obs = 1.0e-2
    res_ou = optimize.minimize_scalar(lambda lo: np.log(g_over_t_OU(t_obs, 10.0**lo) / f_tilde_OU(w_lpf, 10.0**lo)),
                                      bounds=(-5.0, 2.0), method="bounded")
    res_ga = optimize.minimize_scalar(lambda lo: np.log(g_over_t_Gauss(t_obs, 10.0**lo) / f_tilde_Gauss(w_lpf, 10.0**lo)),
                                      bounds=(-5.0, 2.0), method="bounded")
    Om_pinch_ou_num, min_fac_ou_num = 10.0**res_ou.x, np.exp(res_ou.fun)
    Om_pinch_ga_num, min_fac_ga_num = 10.0**res_ga.x, np.exp(res_ga.fun)
    Om_pinch_ou_an, min_fac_ou_an = w_lpf, w_lpf * t_obs  # leading exact for w_lpf*t_obs << 1
    Om_pinch_ga_an, min_fac_ga_an = np.sqrt(2.0) * w_lpf, np.sqrt(np.e / (2.0 * np.pi)) * w_lpf * t_obs
    print(f"  2.3 Pinch-and-rebound: OU Om*={Om_pinch_ou_num:.4e} (an:{Om_pinch_ou_an:.4e}), fac={min_fac_ou_num:.4e} (an:{min_fac_ou_an:.4e})")
    print(f"      Gauss Om*={Om_pinch_ga_num:.4e} (an:{Om_pinch_ga_an:.4e}), fac={min_fac_ga_num:.4e} (an:{min_fac_ga_an:.4e})")
    assert abs(Om_pinch_ou_num - Om_pinch_ou_an) / Om_pinch_ou_an < 2e-4
    assert abs(min_fac_ou_num - min_fac_ou_an) / min_fac_ou_an < 2e-4
    assert abs(Om_pinch_ga_num - Om_pinch_ga_an) / Om_pinch_ga_an < 2e-4
    assert abs(min_fac_ga_num - min_fac_ga_an) / min_fac_ga_an < 2e-4

    # 2.4 Direct finite-dimensional N-body operator proof of exact LF O(beta^2 k^4) CM friction
    #     AND numerical quadrature check of J_4^DP and J_4^CSL!
    op_res = verify_exact_nbody_LF_operator()
    # Direct 1D k-quadrature check of J_4^DP = (1/3) int d^3k/(2pi)^3 (4pi hbar G / k^2) e^{-R0^2 k^2} k^4 = hbar G / (4 sqrt(pi) R0^5)
    # and J_4^CSL / lambda = (1/3) int d^3k/(2pi)^3 (hbar^2 (4pi)^{3/2} rC^3 / m0^2) e^{-rC^2 k^2} k^4 = 5 hbar^2 / (4 m0^2 rC^4)
    q_j4_dp, _ = integrate.quad(lambda u: (u**4) * np.exp(-u * u), 0.0, 12.0)
    q_j4_csl, _ = integrate.quad(lambda u: (u**6) * np.exp(-u * u), 0.0, 12.0)
    j4_dp_num = (4.0 * np.pi / (3.0 * (2.0 * np.pi**2))) * q_j4_dp   # coeff of hbar G / R0^5
    j4_dp_ex = 1.0 / (4.0 * np.sqrt(np.pi))
    j4_csl_num = ((4.0 * np.pi) ** 1.5 / (3.0 * (2.0 * np.pi**2))) * q_j4_csl  # coeff of hbar^2 lambda / (m0^2 rC^4)
    j4_csl_ex = 5.0 / 4.0
    print(f"  2.4 Exact finite-dim N-body LF operator proof (m1!=m2, |mu_k|^2/M^2={op_res['mu2_ratio']:.4f}):")
    print(f"      |T1|={op_res['err_T1']:.1e}, T2 rel_err={op_res['err_T2']:.1e}, T3(exact N-body) rel_err={op_res['err_T3_exact']:.1e}, |D_full-sum|={op_res['err_full_vs_sum']:.1e}, |D_diss(X)|={op_res['err_DX']:.1e}")
    print(f"      (Rigid pre-projection inside L_k would underestimate T3 by {op_res['rigid_wrong_factor']:.2f}x!)")
    print(f"      J_4 quad check: DP rel_err={abs(j4_dp_num-j4_dp_ex)/j4_dp_ex:.2e}, CSL rel_err={abs(j4_csl_num-j4_csl_ex)/j4_csl_ex:.2e}")
    assert op_res["err_T1"] < 1e-13 and op_res["err_T2"] < 1e-13 and op_res["err_T3_exact"] < 1e-13
    assert op_res["err_full_vs_sum"] < 1e-13 and op_res["err_DX"] < 1e-12
    assert abs(j4_dp_num - j4_dp_ex) / j4_dp_ex < 1e-12 and abs(j4_csl_num - j4_csl_ex) / j4_csl_ex < 1e-12

    # 2.5 Exact CD-dDP microscopic-m_a universal damping ceiling C_* = (4/sqrt(pi)) max_y I(y)/y^2
    res_y = optimize.minimize_scalar(lambda y: -I_DP_sphere(y) / (y * y), bounds=(0.1, 10.0), method="bounded")
    y_star_cd = res_y.x
    C_star_cd = (4.0 / np.sqrt(np.pi)) * (-res_y.fun)
    gmax_vin_an = C_star_cd * G_N * M_VIN * M_NUC_NDFEB / (HBAR * R_VIN)
    gmax_dan_an = C_star_cd * G_N * M_DAN * M_NUC_SIO2 / (HBAR * R_DAN_189)
    print(f"  2.5 CD-dDP universal ceiling: C_*={C_star_cd:.5f} at y_*={y_star_cd:.4f} -> Vin/g_exp={gmax_vin_an/G_VIN:.3e}, Dan/g_exp={gmax_dan_an/G_DAN_113:.3e}")
    assert abs(C_star_cd - 0.31375) < 1e-4
    assert abs(gmax_vin_an / G_VIN - 8.431e-3) / 8.431e-3 < 1e-3
    assert abs(gmax_dan_an / G_DAN_113 - 2.282e-6) / 2.282e-6 < 1e-3

    # 2.6 Exact LF-dCSL (2/7) and LF-dDP (2/5) injection floors & exact net-heating thermal/ZPE cooling criterion!
    # From 2301.07661 Eqs. (44)-(48), with c = x_beta^2 / 4 = hbar^2 beta / (8 m sigma^2) and r = k_B T_mat / E_sigma = 4 m k_B T_mat sigma^2 / hbar^2:
    #   LF-dCSL: P_net(c)/P_white = (1 - 5 c + 35/4 c^2) - 2 r c (1 - 15/4 c) -> min_{c>0} = (10 + 10 r - 4 r^2)/(35 + 30 r), > 0 iff r < (5+sqrt(65))/4 = 3.2656.
    #   LF-dDP:  P_net(c)/P_white = (1 - 3 c + 15/4 c^2) - 2 r c (1 -  9/4 c) -> min_{c>0} = ( 6 +  6 r - 4 r^2)/(15 + 18 r), > 0 iff r < (3+sqrt(33))/4 = 2.1861.
    min_csl_floor = optimize.minimize_scalar(lambda c: 1.0 - 5.0 * c + 8.75 * c * c).fun
    min_dp_floor = optimize.minimize_scalar(lambda c: 1.0 - 3.0 * c + 3.75 * c * c).fun
    r_crit_csl = 0.25 * (5.0 + np.sqrt(65.0))
    r_crit_dp = 0.25 * (3.0 + np.sqrt(33.0))
    # Cross-check against T_eff^min / (E_sig/k_B) from 2301.07661 Eqs. (47)-(48):
    r_teff_dp = optimize.minimize_scalar(lambda y: (1.0 / y) * (1.0 - 1.5 * y + (15.0 / 16.0) * y**2) / (1.0 - (9.0 / 8.0) * y), bounds=(1e-4, 8.0 / 9.0 - 1e-4), method="bounded").fun
    r_teff_csl = optimize.minimize_scalar(lambda y: (1.0 / y) * (1.0 - 2.5 * y + (35.0 / 16.0) * y**2) / (1.0 - (15.0 / 8.0) * y), bounds=(1e-4, 8.0 / 15.0 - 1e-4), method="bounded").fun
    print(f"  2.6 LF heating floors (c=hbar^2 beta/(8 m sigma^2)): CSL min={min_csl_floor:.6f} (2/7), DP min={min_dp_floor:.6f} (2/5)")
    print(f"      Net-heating positivity ceiling T_mat/(E_sig/k_B): CSL < {r_crit_csl:.4f} (T_eff_min={r_teff_csl:.4f}), DP < {r_crit_dp:.4f} (T_eff_min={r_teff_dp:.4f})")
    assert abs(min_csl_floor - 2.0 / 7.0) < 1e-12 and abs(min_dp_floor - 0.4) < 1e-12
    assert abs(r_crit_dp - r_teff_dp) < 1e-6 and abs(r_crit_csl - r_teff_csl) < 1e-6

    # 2.7 Exact 1D Schwinger-factorized Delta E_cube vs direct 3D Fourier quadrature (dimensionless L=1, d=4, R0=0.5)
    # Direct 3D Fourier: (1 / (2 pi^2)) * int_{R^3} (d^3k / k^2) * sinc_1(kx/2)^2 * sinc_1(ky/2)^2 * sinc_1(kz/2)^2 * (1 - cos(4 kx)) * exp(-R0^2 k^2)
    # (where sinc_1(u) = 2 sin(u)/u -> at k->0, equals 1^3 = L^3, and prefactor G rho^2 / (2 pi^2)!)
    L_t, d_t, R0_t = 1.0, 4.0, 0.5
    # 1D Schwinger (dimensionless, G=rho=1):
    u_g = R0_t**2 * np.exp(np.linspace(0.0, np.log((20.0 * d_t)**2 / R0_t**2), 1200))
    z_g = np.log(u_g / R0_t**2)
    val_1d_schw = (1.0 / (2.0 * np.pi**2)) * float(np.trapezoid(u_g * (_I_1d(L_t, 0.0, u_g) ** 2) * _dI_1d(L_t, d_t, u_g), z_g))
    val_1d_schw += (L_t**6 * d_t**2) / (12.0 * np.sqrt(np.pi) * (20.0 * d_t)**3)
    # Direct 3D spherical-coordinate Fourier integral in (k, theta, phi) using Gauss-Legendre on [0, pi/2]x[0, pi/2]
    # Symmetry in all 8 octants -> 8 * int_0^inf dk int_0^{pi/2} sin(th) dth int_0^{pi/2} dphi ...
    k_g = np.linspace(1e-5, 10.0 / R0_t, 240)
    th_x, th_w = np.polynomial.legendre.leggauss(28)
    th = 0.25 * np.pi * (th_x + 1.0)
    w_th = 0.25 * np.pi * th_w
    ph_x, ph_w = np.polynomial.legendre.leggauss(28)
    ph = 0.25 * np.pi * (ph_x + 1.0)
    w_ph = 0.25 * np.pi * ph_w
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    W_ang = np.outer(w_th * np.sin(th), w_ph)
    ux, uy, uz = np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)
    ang_int = np.empty_like(k_g)
    for idx_k, kk in enumerate(k_g):
        kx, ky, kz = kk * ux, kk * uy, kk * uz
        ff2 = (_sinc_phys(0.5 * kx * L_t) * _sinc_phys(0.5 * ky * L_t) * _sinc_phys(0.5 * kz * L_t)) ** 2
        ang_int[idx_k] = 8.0 * float(np.sum(W_ang * ff2 * (1.0 - np.cos(d_t * kx))))
    # Notice k^2 dk / k^2 = dk! Prefactor = 1 / (2 pi^2) (Wait: (4 pi G)/(2 pi)^3 = G/(2 pi^2)!)
    val_3d_fourier = (1.0 / (2.0 * np.pi**2)) * float(np.trapezoid(ang_int * np.exp(-(R0_t * k_g) ** 2), k_g))
    err_schw = abs(val_1d_schw - val_3d_fourier) / val_3d_fourier
    print(f"  2.7 1D Schwinger Delta E_cube vs 3D Fourier (L=1,d=4,R0=0.5): 1D={val_1d_schw:.7f}, 3D={val_3d_fourier:.7f}, rel_err={err_schw:.2e}")
    assert err_schw < 1e-5

    # --------------------------------------------------------------------------
    # SECTION 3: PHASE DIAGRAM 1 — COLORED CSL (cCSL) IN (r_C, lambda, Omega_0)
    # --------------------------------------------------------------------------
    print("\n[SECTION 3] PHASE DIAGRAM 1: COLORED CSL (cCSL) IN (r_C, lambda, Omega_0)")
    rCs = np.logspace(-10, -2, 801)
    log_rCs = np.log10(rCs)
    lmin_w = lambda_min_graphene_white(rCs)
    eb_cant = eta_bar_multilayer_vinante2020(rCs)
    eb_lpf = eta_bar_LPF(rCs)
    eb_ligo = eta_bar_LIGO_rel(rCs)
    eb_dan = eta_bar_sphere(rCs, M_DAN, R_DAN_189)
    # Precompute white-noise XENONnT finite-rC spectrum grid ONCE (makes Omega_0 loop < 0.2 s!)
    rC_xe_nodes = np.geomspace(1e-10, 1e-8, 35)
    xe_csl_specs = np.array([xenon_csl_dGamma_dE_unit(_E_GRID_XE, rc) for rc in rC_xe_nodes])  # (35, N_E)
    w_xe = _E_GRID_XE / HBAR
    w_cant = 2.0 * np.pi * 3532.7
    w_lpf_v = 2.0 * np.pi * 1.0e-3
    w_ligo = 2.0 * np.pi * 32.5
    w_dan = 2.0 * np.pi * 1280.0  # Dania 2024 PRL (2304.02408): f_z = 1.28 kHz
    S_F_dan = 4.0e-42             # one-sided force noise S_ff = 4e-42 N^2/Hz
    l_aur_w = lmax_AURIGA_white(rCs)
    w_aur = 2.0 * np.pi * 931.0   # AURIGA (1606.04581): f = 931 Hz

    def eval_cCSL_slice(Om, model="OU"):
        ft = f_tilde_OU if model == "OU" else f_tilde_Gauss
        lmin = lambda_min_graphene_colored(rCs, Om, model=model)
        # Mechanical bounds (all scale as 1 / f_tilde(omega_exp; Om))
        with np.errstate(divide="ignore", over="ignore"):
            fc_cant = ft(w_cant, Om)
            fc_lpf = ft(w_lpf_v, Om)
            fc_ligo = ft(w_ligo, Om)
            fc_dan = ft(w_dan, Om)
            l_cant = np.inf if fc_cant == 0.0 else S_F_cant / (2.0 * HBAR**2 * eb_cant * fc_cant)
            l_lpf = np.inf if fc_lpf == 0.0 else S_F_lpf / (HBAR**2 * eb_lpf * fc_lpf)
            l_ligo = np.inf if fc_ligo == 0.0 else 9.0e-27 / (2.0 * HBAR**2 * eb_ligo * fc_ligo)
            l_dan = np.inf if fc_dan == 0.0 else S_F_dan / (2.0 * HBAR**2 * eb_dan * fc_dan)
        # XENONnT 2026
        filt_xe = ft(w_xe, Om)
        int_inf = float(np.trapezoid(_XE_CSL_SPEC_INF * filt_xe, _E_GRID_XE))
        if int_inf <= 1e-300:
            l_xe = np.full_like(rCs, np.inf)
        else:
            ints_nodes = np.trapezoid(xe_csl_specs * filt_xe[None, :], _E_GRID_XE, axis=1)
            # Interpolate log(int_rC / int_inf) for rC <= 1e-8
            ratio_nodes = np.maximum(ints_nodes / int_inf, 1e-300)
            ratio_rC = np.where(rCs < 1e-8, np.exp(np.interp(log_rCs, np.log10(rC_xe_nodes), np.log(ratio_nodes))), 1.0)
            l_xe = XENONNT_CSL_95CL * (rCs**2) * (_XE_CSL_INT_INF / (int_inf * ratio_rC))
        # Bulk heating (Moon 3sigma conservative; also Cu cryostat 10 pW/kg)
        # Moon: v_s ~ 4000 m/s, omega_D ~ 6e13 rad/s
        phi_moon = np.array([phonon_suppression_cCSL(rc, Om, v_s=4000.0, omega_D=6.0e13, model=model) for rc in rCs])
        with np.errstate(divide="ignore"):
            l_moon = np.where(phi_moon > 1e-300, csl_moon * (rCs**2) / phi_moon, np.inf)
        # Cold atoms (3-stage Kovachy 2015, enforcing Bilardello 1605.01891 Eqs. (37)-(38) / (57)-(58) recoil/Doppler validity)
        I_ca = cold_atom_3stage_I(Om, model=model)
        l_ca = (csl_ca_white * (_CA_I_WHITE / I_ca)) * (rCs**2) if I_ca > 1e-300 else np.full_like(rCs, np.inf)
        if not np.isinf(Om):
            ca_invalid = (rCs < 1e-4) & (Om < np.maximum(1e-3 / rCs, 1e-9 / (rCs**2)))
            l_ca = np.where(ca_invalid, np.inf, l_ca)
        # AURIGA (1606.04581 Eq. (14)): verify it is strictly subdominant across all rC & Omega0
        with np.errstate(divide="ignore", over="ignore"):
            fc_aur = ft(w_aur, Om)
            l_aur = np.inf if fc_aur == 0.0 else l_aur_w / fc_aur
        lmax = np.minimum.reduce([l_cant, l_lpf, l_ligo, l_dan, l_aur, l_xe, l_moon, l_ca])
        with np.errstate(divide="ignore", over="ignore"):
            ratio = lmax / lmin
        ok = ratio > 1.0
        area = float(np.trapezoid(np.maximum(0.0, np.log10(np.maximum(ratio, 1e-300))), log_rCs))
        i_pk = int(np.argmax(ratio))
        return {
            "open": bool(np.any(ok)),
            "r_lo": float(rCs[ok][0]) if np.any(ok) else np.nan,
            "r_hi": float(rCs[ok][-1]) if np.any(ok) else np.nan,
            "peak": float(ratio[i_pk]),
            "r_pk": float(rCs[i_pk]),
            "area": area,
            "l_lpf_1e7": float(l_lpf[np.argmin(np.abs(rCs - 1e-7))]) if np.ndim(l_lpf) else float(l_lpf),
        }

    # White-noise reference
    s_w = eval_cCSL_slice(np.inf, "OU")
    print(f"  White noise (Omega0=inf): rC in [{s_w['r_lo']:.2e}, {s_w['r_hi']:.2e}] m | peak={s_w['peak']:.2e} @ {s_w['r_pk']:.2e} m | area={s_w['area']:.2f} dec^2")
    assert 1.1e-7 < s_w["r_lo"] < 1.3e-7 and 5.8e-4 < s_w["r_hi"] < 6.4e-4
    assert 1.1e7 < s_w["peak"] < 1.25e7 and 13.0 < s_w["area"] < 14.5

    for model_lbl in ["OU", "Gauss"]:
        Om_pinch = w_lpf_v if model_lbl == "OU" else np.sqrt(2.0) * w_lpf_v
        print(f"  --- cCSL ({model_lbl}) key regimes ---")
        for Om in [1e18, 1e12, 1e4, 3e3, 1.0, Om_pinch, 1e-3, 1e-4]:
            st = eval_cCSL_slice(Om, model_lbl)
            tag = " [PINCH]" if abs(Om - Om_pinch) / Om_pinch < 1e-6 else ""
            print(f"    Om={Om:9.3e} rad/s{tag:8s}: rC in [{st['r_lo']:.2e}, {st['r_hi']:.2e}] m | peak={st['peak']:.3e} | area={st['area']:5.2f} dec^2")
            assert st["open"]  # Viable window NEVER closes for any Omega_0 > 0!
        st_pinch = eval_cCSL_slice(Om_pinch, model_lbl)
        st_esc = eval_cCSL_slice(3e3, model_lbl)
        if model_lbl == "OU":
            assert 3.2e3 < st_pinch["peak"] < 3.6e3 and 4.8e-5 < st_pinch["r_hi"] < 5.8e-5
            assert 5.0e7 < st_esc["peak"] < 5.5e7 and 44.0 < st_esc["area"] < 46.0
        else:
            assert 2.1e3 < st_pinch["peak"] < 2.4e3 and 4.4e-5 < st_pinch["r_hi"] < 5.2e-5
            assert 5.0e7 < st_esc["peak"] < 5.5e7 and 44.0 < st_esc["area"] < 46.0

    # Check AURIGA subdominance & Fein et al. (2019) matter-wave interferometry low-Omega_0 rebound ceiling:
    assert not np.any(l_aur_w < np.minimum.reduce([S_F_cant / (2.0 * HBAR**2 * eb_cant), S_F_lpf / (HBAR**2 * eb_lpf), 9.0e-27 / (2.0 * HBAR**2 * eb_ligo)]))
    # Fein et al. (2019, Nat. Phys. 15, 1242; m~2.5e4 amu, t_Fein~7.6 ms, lambda_max^white(1e-7 m) ~ 1e-7 s^-1):
    # Static upper bound on low-Omega_0 decoherence scales as 1/g(t_Fein; Om) ~ Om^-1, matching graphene disk (t_obs=10 ms),
    # capping the deep Omega_0 -> 0 rebound at a finite margin >= (1e-7 / 6.944e-17)*(10/7.6) = 1.89e9 (or ~1e16 w/ v_z=260 m/s Doppler).
    fein_ceil_static = (1.0e-7 / lm_1e7) * (10.0 / 7.6)
    print(f"  AURIGA strictly subdominant everywhere; Fein 2019 caps Om->0 cCSL rebound at finite margin >= {fein_ceil_static:.2e} (at 1e-7 m)")
    assert fein_ceil_static > 1.0e9

    # Adler central point (1e-7 m, 1e-8 s^-1) reopening threshold in cCSL (set by LPF!)
    # LPF at 1e-7 m is 3.74e-9 s^-1 < 1e-8 s^-1 -> reopens when 3.74e-9 / f_tilde(w_lpf, Om) = 1e-8!
    Om_adler_ou = w_lpf_v / np.sqrt(1e-8 / llpf_1e7 - 1.0)
    Om_adler_ga = w_lpf_v / np.sqrt(np.log(1e-8 / llpf_1e7))
    print(f"  Adler point (1e-7 m, 1e-8 s^-1) reopens in cCSL below Om = {Om_adler_ou:.3e} (OU) / {Om_adler_ga:.3e} rad/s (Gauss)")
    assert 4.5e-3 < Om_adler_ou < 5.2e-3 and 6.0e-3 < Om_adler_ga < 6.8e-3

    # --------------------------------------------------------------------------
    # SECTION 4: PHASE DIAGRAM 2 — DISSIPATIVE CSL (CD-dCSL & LF-dCSL)
    # --------------------------------------------------------------------------
    print("\n[SECTION 4] PHASE DIAGRAM 2: DISSIPATIVE CSL (CD-dCSL & LF-dCSL)")

    # 4A. CD-dCSL complete-exclusion temperatures under Conv I (m_a=m0) and Conv II (m_a=m_nuc)
    rCs_d = np.logspace(-11, -1, 1501)
    rCs_ext = np.logspace(-11, 3, 1401)
    log_r_ext = np.log10(rCs_ext)
    lmax_lpf_ext = S_F_lpf / (HBAR**2 * eta_bar_LPF(rCs_ext))
    lmax_ligo_ext = 9.0e-27 / (2.0 * HBAR**2 * eta_bar_LIGO_rel(rCs_ext))
    lmax_cant_ext = S_F_cant / (2.0 * HBAR**2 * eta_bar_multilayer_vinante2020(rCs_ext))

    def cd_dcsl_max_ratio(T0, conv="I", include_noise=True):
        ma_disk = M0 if conv == "I" else M_NUC_C
        ma_dan = M0 if conv == "I" else M_NUC_SIO2
        ma_vin = M0 if conv == "I" else M_NUC_NDFEB
        lmin = lambda_min_graphene_CD(rCs_d, T0, m_a_disk=ma_disk)
        lmax_d = np.minimum(
            lambda_max_damping_CD(rCs_d, T0, M_DAN, R_DAN_189, G_DAN_113, ma_dan),
            lambda_max_damping_CD(rCs_d, T0, M_VIN, R_VIN, G_VIN, ma_vin),
        )
        if include_noise:
            # Exact CD scaling for LPF & LIGO: lambda_max^CD(rC) = (1+chi)^3 * lambda_max^white(rC*(1+chi))
            ma_lpf = M0 if conv == "I" else 196.0 * M0  # Au-Pt average ~ 196 amu
            c_lpf = chi_cd(rCs_d, T0, ma_lpf)
            rp_lpf = rCs_d * (1.0 + c_lpf)
            kap_lpf = 0.0 if np.isinf(T0) else (HBAR / (4.0 * KB * T0)) * (1.0 + c_lpf)
            enh_lpf = 1.0 + (kap_lpf * w_lpf_v) ** 2
            lmax_lpf = ((1.0 + c_lpf) ** 3) * (10.0 ** np.interp(np.log10(rp_lpf), log_r_ext, np.log10(lmax_lpf_ext))) / enh_lpf
            lmax_lpf = np.where(rp_lpf > rCs_ext[-1], np.inf, lmax_lpf)
            lmax = np.minimum(lmax_d, lmax_lpf)
            if T0 >= 10.0:
                c_cant = chi_cd(rCs_d, T0, M0 if conv == "I" else M_NUC_NDFEB)
                rp_cant = rCs_d * (1.0 + c_cant)
                lmax_cant = ((1.0 + c_cant) ** 3) * (10.0 ** np.interp(np.log10(rp_cant), log_r_ext, np.log10(lmax_cant_ext)))
                lmax = np.minimum(lmax, lmax_cant)
        else:
            lmax = lmax_d
        with np.errstate(divide="ignore", over="ignore"):
            ratio = lmax / lmin
        i_pk = int(np.argmax(ratio))
        return float(ratio[i_pk]), float(rCs_d[i_pk]), ratio

    T_crit_CD_I = 10.0 ** optimize.brentq(lambda lt: np.log(cd_dcsl_max_ratio(10.0**lt, "I")[0]), -10.0, -6.0, xtol=1e-6)
    _, rC_bn_CD_I, _ = cd_dcsl_max_ratio(T_crit_CD_I, "I")
    T_crit_CD_II = 10.0 ** optimize.brentq(lambda lt: np.log(cd_dcsl_max_ratio(10.0**lt, "II")[0]), -10.0, -6.0, xtol=1e-6)
    _, rC_bn_CD_II, _ = cd_dcsl_max_ratio(T_crit_CD_II, "II")

    # Asymptotic rC -> inf closure temperature for Vinante 2020 micromagnet:
    # As rC -> inf: lambda_max_vin(rC) ~ (12 k_B T0 m0^2 rC^4) / (3 hbar^2 M_vin),
    #               lambda_min_disk(rC) ~ 4 rC^2 / (t_obs * n_a^2 * 144 * r_s^2) -> Wait:
    # Check exact rC -> inf scaling! Both lambda_max_vin and lambda_min_disk scale as rC^2 as rC -> inf!!
    # Check: K(R/rC) ~ (R/rC)^4 / 6 => lambda_max_vin ~ (12 k_B T0 m0^2 rC^4) / (3 hbar^2 M rC^2) = (4 k_B T0 m0^2 / (hbar^2 M)) * rC^2!
    #        lambda_min_disk ~ (4 / (t_obs * N_disk^2 * r_s^2)) * rC^2  (where N_disk = n_a * 12 = 1.2e11)!
    # EXACT ANALYTICAL RATIO AT rC -> inf (independent of rC AND independent of m_a since chi -> 0!):
    #   T_inf^crit = hbar^2 M_vin / (k_B m0^2 t_obs * (12 * n_a)^2 * r_s^2)
    T_inf_crit_vin = (HBAR**2 * M_VIN) / (KB * (M0**2) * G_VIN * 1e-2 * ((12.0 * 1e10) ** 2) * (1e-5**2))
    print(f"  4.1 CD-dCSL complete closure (all rC in (0,inf)):")
    print(f"      Conv I  (m_a = m_0):   T_0^crit = {T_crit_CD_I:.4e} K (bottleneck rC = {rC_bn_CD_I:.3e} m)")
    print(f"      Conv II (m_a = m_nuc): T_0^crit = {T_crit_CD_II:.4e} K (bottleneck rC = {rC_bn_CD_II:.3e} m)")
    print(f"      Exact rC -> inf closure (Vinante 2020 alone, both CD & LF): T_0 < {T_inf_crit_vin:.3e} K")
    assert abs(T_crit_CD_I - 1.240e-8) / 1.240e-8 < 0.01
    assert abs(T_crit_CD_II - 7.04e-9) / 7.04e-9 < 0.015
    assert abs(T_inf_crit_vin - 2.19e-7) / 2.19e-7 < 0.01

    # Verify low-T0 multilayer cantilever cooling bound (1808.01143 Eq. (35)) is subdominant to Vinante 2020 at bottleneck:
    M_cant_eff = 0.43 / (w_cant**2)
    S_cool_lim = 5.05e-36  # |-1.51 - 2*1.77|e-36 N^2/Hz (95% CL negative residual in 2002.09782)
    c_bn = chi_cd(rC_bn_CD_I, T_crit_CD_I, M0)
    eb_cant_bn = float(eta_bar_multilayer_vinante2020(rC_bn_CD_I * (1.0 + c_bn))) / ((1.0 + c_bn) ** 3)
    gbar_cant_bn = (HBAR**2 * eb_cant_bn * (1.0 + c_bn)) / (2.0 * M_cant_eff * KB * T_crit_CD_I)
    lmax_cant_cool_bn = S_cool_lim / (4.0 * KB * 0.1 * M_cant_eff * gbar_cant_bn)
    lmin_bn_I = float(lambda_min_graphene_CD(rC_bn_CD_I, T_crit_CD_I, M0))
    print(f"      Low-T0 cantilever cooling check @ Conv-I bottleneck: lmax_cant_cool={lmax_cant_cool_bn:.2e} vs lmin_disk={lmin_bn_I:.2e} s^-1 ({lmax_cant_cool_bn/lmin_bn_I:.1f}x weaker)")
    assert lmax_cant_cool_bn > 5.0 * lmin_bn_I

    # 4B. LF-dCSL complete closure: raw vs microscopic stability constraint (2301.07661 Eq. (45))
    # Stability requires T_beta > 15 hbar^2 / (32 m0 k_B rC^2) <==> rC > rC_stab(T_beta) = sqrt(15 hbar^2 / (32 m0 k_B T_beta))
    def lf_dcsl_stab_max_ratio(T_beta):
        r_stab = np.sqrt(15.0 * (HBAR**2) / (32.0 * M0 * KB * T_beta))
        mask = rCs_d >= r_stab
        lmin = lambda_min_graphene_white(rCs_d[mask])
        lmax_d = np.minimum(
            lambda_max_damping_LF(rCs_d[mask], T_beta, M_DAN, R_DAN_189, G_DAN_113, include_exact_beta2=True),
            lambda_max_damping_LF(rCs_d[mask], T_beta, M_VIN, R_VIN, G_VIN, include_exact_beta2=True),
        )
        ratio = lmax_d / lmin
        i_pk = int(np.argmax(ratio))
        return float(ratio[i_pk]), float(rCs_d[mask][i_pk])

    T_crit_LF_stab = 10.0 ** optimize.brentq(lambda lt: np.log(lf_dcsl_stab_max_ratio(10.0**lt)[0]), -10.0, -7.0, xtol=1e-6)
    _, rC_bn_LF_stab = lf_dcsl_stab_max_ratio(T_crit_LF_stab)
    # Exact many-body O(beta^2 k^4) CM friction positivity audit in LF-dCSL:
    def _T_cm_flip_csl(rC_val, M_s, R_s):
        return (M_s / (8.0 * KB)) * float(J4_CSL_unit(rC_val)) / float(eta_bar_sphere(rC_val, M_s, R_s))
    T_cm_flip_vin_2um = _T_cm_flip_csl(rC_bn_LF, M_VIN, R_VIN)
    T_cm_flip_dan_1e7 = _T_cm_flip_csl(1e-7, M_DAN, R_DAN_189)
    rC_flip_dan_6nK = 10.0 ** optimize.brentq(lambda lr: np.log(_T_cm_flip_csl(10.0**lr, M_DAN, R_DAN_189) / T_crit_LF_95), -10.0, -5.0)
    rC_flip_vin_6nK = 10.0 ** optimize.brentq(lambda lr: np.log(_T_cm_flip_csl(10.0**lr, M_VIN, R_VIN) / T_crit_LF_95), -10.0, -5.0)
    # Injection-floor heating benchmarks (exact for T_beta >> T_mat and for unstable T_beta <= T_instab; cooling applies for T_instab < T_beta < T_mat!):
    rC_floor_csl_cu = (6.94444e-31 / (3.5 * csl_cu)) ** 0.25
    rC_floor_csl_mn = (6.94444e-31 / (3.5 * csl_moon)) ** 0.25
    print(f"  4.2 LF-dCSL complete closure: raw T_beta < {T_crit_LF_95:.4e} K -> +micro stability T_beta < {T_crit_LF_stab:.4e} K (+{100*(T_crit_LF_stab/T_crit_LF_95 - 1):.1f}%, rC*={rC_bn_LF_stab:.3e} m)")
    print(f"      Exact many-body LF-dCSL CM friction check: T_flip(Vin @ 1.98um)={T_cm_flip_vin_2um:.2e} K, T_flip(Dan @ 0.1um)={T_cm_flip_dan_1e7:.2e} K;")
    print(f"      (flips above 6.12 nK only for rC < {rC_flip_dan_6nK:.2e} m [Dan] / {rC_flip_vin_6nK:.2e} m [Vin], deep inside rC_stab=5.01 um!)")
    print(f"      2/7 LF-dCSL injection-floor benchmark (T_beta >> T_mat or T_beta <= T_instab): Cu rC > {rC_floor_csl_cu:.2e} m | Moon 3sig rC > {rC_floor_csl_mn:.2e} m")
    assert abs(T_crit_LF_stab - 9.123e-9) / 9.123e-9 < 0.01
    assert T_cm_flip_vin_2um < 1e-20 and T_cm_flip_dan_1e7 < 1e-14
    assert rC_flip_dan_6nK < 1e-8 and rC_flip_vin_6nK < 2e-8
    assert 2.6e-9 < rC_floor_csl_cu < 3.0e-9 and 3.6e-9 < rC_floor_csl_mn < 4.0e-9

    # 4C. GRW point (1e-7 m, 1e-16 s^-1) exact exclusion temperatures in LF-dCSL & CD-dCSL
    T_grw_LF = 1e-16 / lambda_max_damping_LF(1e-7, 1.0, M_DAN, R_DAN_189, G_DAN_113)
    T_grw_LF_stab = 15.0 * (HBAR**2) / (32.0 * M0 * KB * (1e-7**2))
    T_grw_CD_I_macro = 10.0 ** optimize.brentq(lambda x: np.log10(lambda_min_graphene_CD(1e-7, 10.0**x, M0)) + 16.0, -12.0, -2.0)
    T_grw_CD_II_macro = 10.0 ** optimize.brentq(lambda x: np.log10(lambda_min_graphene_CD(1e-7, 10.0**x, M_NUC_C)) + 16.0, -12.0, -2.0)
    T_grw_CD_II_dan_hi = 10.0 ** optimize.brentq(lambda x: np.log10(lambda_max_damping_CD(1e-7, 10.0**x, M_DAN, R_DAN_189, G_DAN_113, M_NUC_SIO2)) + 16.0, -6.5, -3.0)
    T_grw_CD_II_dan_lo = 10.0 ** optimize.brentq(lambda x: np.log10(lambda_max_damping_CD(1e-7, 10.0**x, M_DAN, R_DAN_189, G_DAN_113, M_NUC_SIO2)) + 16.0, -9.0, -6.5)
    print(f"  4.3 GRW point (1e-7 m, 1e-16 s^-1) closure:")
    print(f"      LF-dCSL: T < {T_grw_LF:.3e} K (Dania 95%CL) | T < {T_grw_LF_stab:.3e} K (+micro stab)")
    print(f"      CD-dCSL Conv I:  T < {T_grw_CD_I_macro:.3e} K (macroscopicity alone!)")
    print(f"      CD-dCSL Conv II: T < {T_grw_CD_II_dan_hi:.3e} K (Dania [{T_grw_CD_II_dan_lo:.2e}, {T_grw_CD_II_dan_hi:.2e}] + macro < {T_grw_CD_II_macro:.2e} K)")
    assert abs(T_grw_LF - 1.007e-5) / 1.007e-5 < 0.01
    assert T_grw_CD_II_dan_lo < T_grw_CD_II_macro  # Overlap seals GRW continuously down to T=0!

    # 4D. Surviving viable windows at benchmark temperatures T_0 = 1e-7, 1e-4, 1.0, 2.7 K (mechanical-only)
    print("  4.4 Surviving mechanical viable windows at benchmark T_0 (CD-I, CD-II, LF+stab):")
    for T_chk in [1e-7, 1e-4, 1.0, 2.7]:
        _, _, rat_I = cd_dcsl_max_ratio(T_chk, "I")
        _, _, rat_II = cd_dcsl_max_ratio(T_chk, "II")
        r_st = np.sqrt(15.0 * (HBAR**2) / (32.0 * M0 * KB * T_chk))
        lmax_lf_d = np.minimum(
            lambda_max_damping_LF(rCs_d, T_chk, M_DAN, R_DAN_189, G_DAN_113, True),
            lambda_max_damping_LF(rCs_d, T_chk, M_VIN, R_VIN, G_VIN, True),
        )
        lmax_lf_n = S_F_lpf / (HBAR**2 * eta_bar_LPF(rCs_d))
        if T_chk >= 10.0:
            lmax_lf_n = np.minimum(lmax_lf_n, S_F_cant / (2.0 * HBAR**2 * eta_bar_multilayer_vinante2020(rCs_d)))
        rat_lf = np.minimum(lmax_lf_d, lmax_lf_n) / lambda_min_graphene_white(rCs_d)
        ok_I, ok_II, ok_lf = rat_I > 1.0, rat_II > 1.0, (rat_lf > 1.0) & (rCs_d >= r_st)
        print(f"      T0={T_chk:7.1e} K | CD-I:[{rCs_d[ok_I][0]:.2e},{rCs_d[ok_I][-1]:.2e}] pk={np.max(rat_I):.2e} | "
              f"CD-II:[{rCs_d[ok_II][0]:.2e},{rCs_d[ok_II][-1]:.2e}] pk={np.max(rat_II):.2e} | "
              f"LF+stab:[{rCs_d[ok_lf][0]:.2e},{rCs_d[ok_lf][-1]:.2e}] pk={np.max(rat_lf[ok_lf]):.2e}")

    # --------------------------------------------------------------------------
    # SECTION 5: PHASE DIAGRAM 3 — COLORED DP (cDP) IN (R_0, Omega_0)
    # --------------------------------------------------------------------------
    print("\n[SECTION 5] PHASE DIAGRAM 3: COLORED DP (cDP) IN (R_0, Omega_0)")

    # 5.1 Complete low-Omega_0 exclusion thresholds Omega_0^crit (closing all R_0 >= 1e-15 m!)
    def find_Om_crit_cDP(L, model="OU", convention="Diosi"):
        # Closes when (conv_fac * Delta E(R0=1e-15 m) / hbar) * g(t_obs; Om) = 1
        conv_fac = 1.0 if convention == "Diosi" else EIGHT_PI
        rate_15 = conv_fac * deltaE_DP_cube_Diosi(1e-15, L) / HBAR
        if rate_15 * 1e-2 < 1.0:
            return np.inf  # Already closed at white noise!
        gf = g_over_t_OU if model == "OU" else g_over_t_Gauss
        return 10.0 ** optimize.brentq(lambda lo: np.log(rate_15 * 1e-2 * gf(1e-2, 10.0**lo)), -8.0, 10.0, xtol=1e-7)

    Om_c_10_D_ou = find_Om_crit_cDP(10e-6, "OU", "Diosi")
    Om_c_10_D_ga = find_Om_crit_cDP(10e-6, "Gauss", "Diosi")
    Om_c_10_P_ou = find_Om_crit_cDP(10e-6, "OU", "Penrose")
    Om_c_10_P_ga = find_Om_crit_cDP(10e-6, "Gauss", "Penrose")
    Om_c_2_D_ou = find_Om_crit_cDP(2e-6, "OU", "Diosi")
    Om_c_2_D_ga = find_Om_crit_cDP(2e-6, "Gauss", "Diosi")
    Om_c_1_P_ou = find_Om_crit_cDP(1e-6, "OU", "Penrose")
    Om_c_1_P_ga = find_Om_crit_cDP(1e-6, "Gauss", "Penrose")
    print("  5.1 Exact complete-exclusion thresholds Omega_0^crit (all R_0 >= 1e-15 m closed for Omega_0 < Omega_0^crit):")
    print(f"      L=10 um cube (Diósi):   OU < {Om_c_10_D_ou:.3e} rad/s | Gauss < {Om_c_10_D_ga:.3e} rad/s")
    print(f"      L=10 um cube (Penrose): OU < {Om_c_10_P_ou:.3e} rad/s | Gauss < {Om_c_10_P_ga:.3e} rad/s")
    print(f"      L=2.0 um cube (Diósi):  OU < {Om_c_2_D_ou:.3e} rad/s | Gauss < {Om_c_2_D_ga:.3e} rad/s")
    print(f"      L=1.0 um cube (Penrose):OU < {Om_c_1_P_ou:.3e} rad/s | Gauss < {Om_c_1_P_ga:.3e} rad/s  (Diósi: ALREADY CLOSED at Om=inf!)")
    assert abs(Om_c_10_D_ou - 3.76e-2) / 3.76e-2 < 0.01
    assert abs(Om_c_10_D_ga - 6.66e-2) / 6.66e-2 < 0.01
    assert abs(Om_c_10_P_ou - 1.49e-3) / 1.49e-3 < 0.01
    assert abs(Om_c_2_D_ou - 2.14e2) / 2.14e2 < 0.015
    assert abs(Om_c_1_P_ou - 3.88e2) / 3.88e2 < 0.015

    # 5.2 Colored XENONnT + Bulk Heating + Mechanical DP lower bounds R_0^{min}(Omega_0) (Diósi conv.)
    def R0_min_xe_cDP(Om, model="OU"):
        if np.isinf(Om):
            return XENONNT_DP_R0_95CL
        filt = f_tilde_OU(w_xe, Om) if model == "OU" else f_tilde_Gauss(w_xe, Om)
        if np.max(filt) < 1e-300:
            return 0.0
        def res(lr):
            rate = float(np.trapezoid(xenon_dp_dGamma_dE_Diosi(_E_GRID_XE, 10.0**lr) * filt, _E_GRID_XE))
            return np.log(max(rate, 1e-300) / _XE_DP_RATE_LIMIT)
        if res(-15.5) < 0.0:
            return 0.0
        return 10.0 ** optimize.brentq(res, -15.5, -8.5, xtol=1e-5)

    def R0_min_heat_cDP(Om, PM, v_s, om_D, m_a, a_lat, disp="debye_recoil", model="OU"):
        """Return largest R0 excluded by bulk heating (note: with recoil dispersion, P/M is unimodal in R0!)."""
        R0_w = (G_N * HBAR / (4.0 * np.sqrt(np.pi) * PM)) ** (1.0 / 3.0)
        if np.isinf(Om):
            return R0_w
        lrs = np.linspace(-15.5, -9.0, 261)
        vals = np.array([
            (G_N * HBAR / (4.0 * np.sqrt(np.pi) * (10.0**lr) ** 3))
            * phi_dp_heating(10.0**lr, Om, v_s=v_s, omega_D=om_D, m_atom=m_a, a_lat=a_lat, disp_mode=disp, model=model)
            for lr in lrs
        ])
        exc = vals >= PM
        if not np.any(exc):
            return 0.0
        i_hi = int(np.where(exc)[0][-1])
        if i_hi == len(lrs) - 1:
            return 10.0 ** lrs[-1]
        def res(lr):
            R = 10.0**lr
            phi = phi_dp_heating(R, Om, v_s=v_s, omega_D=om_D, m_atom=m_a, a_lat=a_lat, disp_mode=disp, model=model)
            return np.log(max((G_N * HBAR / (4.0 * np.sqrt(np.pi) * R**3)) * phi, 1e-300) / PM)
        return 10.0 ** optimize.brentq(res, lrs[i_hi], lrs[i_hi + 1], xtol=1e-6)

    # Granular LPF 2018 & Vinante 2020 cantilever DP lower bounds (Diósi conv.):
    # For R0 << a_lat: eta_DP^gran = G M m_a / (6 sqrt(pi) hbar R0^3).
    # LPF: S_F_rel = mu^2 S_a = (M^2/4) * (2 S_F1 / M^2) = (1/2) S_F1 = hbar^2 eta_1 (one-sided) = 3.15e-30 N^2/Hz.
    # Single-atom m_a = 196 m0 gives 50.9 fm (Helou 1606.03637 Eq. (11) used 4-atom FCC cell -> 80.8 fm).
    R0_lpf_w = (G_N * HBAR * 1.928 * (196.0 * M0) / (6.0 * np.sqrt(np.pi) * S_F_lpf)) ** (1.0 / 3.0)
    R0_lpf_helou_fcc = (4.0 ** (1.0 / 3.0)) * R0_lpf_w
    M_cant_sph = (4.0 / 3.0) * np.pi * (15.5e-6**3) * 7430.0
    R0_cant_w = (2.0 * G_N * HBAR * M_cant_sph * M_NUC_NDFEB / (6.0 * np.sqrt(np.pi) * S_F_cant)) ** (1.0 / 3.0)
    print(f"  5.2 Mechanical granular white-noise DP limits (Diósi): LPF R0>{R0_lpf_w:.2e} m (1-atom) / {R0_lpf_helou_fcc:.2e} m (Helou 4-atom FCC), Cantilever R0>{R0_cant_w:.2e} m")
    assert 4.8e-14 < R0_lpf_w < 5.4e-14 and 7.8e-14 < R0_lpf_helou_fcc < 8.4e-14

    print("  5.3 Surviving cDP viable window [R0_min, R0_max] (Diósi conv., L=10 um cube, OU):")
    for Om in [np.inf, 1e18, 1e15, 1e14, 1e13, 1e10, 1e3, 1.0, 0.1, 0.03]:
        r_xe = R0_min_xe_cDP(Om, "OU")
        r_cu = R0_min_heat_cDP(Om, 1e-11, 3000.0, 4.49e13, 63.546 * M0, 3.61e-10, "debye_recoil", "OU")
        r_mn = R0_min_heat_cDP(Om, 2.884e-12, 4000.0, 6.0e13, 22.0 * M0, 3.0e-10, "debye_recoil", "OU")
        r_lpf = R0_lpf_w * (f_tilde_OU(w_lpf_v, Om) ** (1.0 / 3.0))
        r_min = max(r_xe, r_cu, r_mn, r_lpf, 1e-15)
        r_max, _ = R0_max_macro_cDP(Om, L=10e-6, dim=3, model="OU", convention="Diosi")
        if r_max > r_min:
            dec = np.log10(r_max / r_min)
            print(f"      Om={Om:9.2e} rad/s: [{r_min:.2e}, {r_max:.2e}] m ({dec:4.2f} dec) | xe={r_xe:.1e}, mn={r_mn:.1e}, lpf={r_lpf:.1e}")
        else:
            print(f"      Om={Om:9.2e} rad/s: COMPLETELY CLOSED (r_max={r_max:.2e} <= r_min={r_min:.2e})")

    # 5.4 Exact Penrose nuclear-spread surviving window (R0 = 5.0e-12 m and 4.3e-12 m, Diósi conv.)
    def penrose_Om_max(R0_pen, mode="moon", model="OU"):
        P_w = G_N * HBAR / (4.0 * np.sqrt(np.pi) * (R0_pen**3))
        if mode == "moon":
            target = 2.884e-12 / P_w
            return 10.0 ** optimize.brentq(lambda lo: phi_dp_heating(R0_pen, 10.0**lo, 4000.0, 6.0e13, 22.0 * M0, 3.0e-10, "debye_recoil", model) - target, 10.0, 18.0, xtol=1e-6)
        elif mode == "cu":
            target = 1.0e-11 / P_w
            return 10.0 ** optimize.brentq(lambda lo: phi_dp_heating(R0_pen, 10.0**lo, 3000.0, 4.49e13, 63.546 * M0, 3.61e-10, "debye_recoil", model) - target, 10.0, 18.0, xtol=1e-6)
        else:
            spec_pen = xenon_dp_dGamma_dE_Diosi(_E_GRID_XE, R0_pen)
            ft = f_tilde_OU if model == "OU" else f_tilde_Gauss
            return 10.0 ** optimize.brentq(lambda lo: float(np.trapezoid(spec_pen * ft(w_xe, 10.0**lo), _E_GRID_XE)) - _XE_DP_RATE_LIMIT, 12.0, 19.0, xtol=1e-6)

    Om_pen_50_mn_ou = penrose_Om_max(5.0e-12, "moon", "OU")
    Om_pen_50_xe_ou = penrose_Om_max(5.0e-12, "xe", "OU")
    Om_pen_43_cu_ou = penrose_Om_max(4.3e-12, "cu", "OU")
    Om_pen_50_mn_ga = penrose_Om_max(5.0e-12, "moon", "Gauss")
    print(f"  5.4 Penrose nuclear-spread surviving window (Diósi conv., L=10 um cube):")
    print(f"      R0=5.0e-12 m (OU):    [{Om_c_10_D_ou:.2e}, {Om_pen_50_mn_ou:.2e}] rad/s (w/ Moon 3sig) | up to {Om_pen_50_xe_ou:.2e} rad/s (XENONnT alone)")
    print(f"      R0=5.0e-12 m (Gauss): [{Om_c_10_D_ga:.2e}, {Om_pen_50_mn_ga:.2e}] rad/s (w/ Moon 3sig)")
    print(f"      R0=4.3e-12 m (OU):    [{Om_c_10_D_ou:.2e}, {Om_pen_43_cu_ou:.2e}] rad/s (w/ Cu cryostat)")
    assert 5.0e13 < Om_pen_50_mn_ou < 7.5e13
    assert 3.5e15 < Om_pen_50_xe_ou < 5.0e15
    assert 0.9e14 < Om_pen_43_cu_ou < 1.35e14

    # --------------------------------------------------------------------------
    # SECTION 6: PHASE DIAGRAM 4 — DISSIPATIVE DP (CD-dDP & LF-dDP) IN (R_0, T_0)
    # --------------------------------------------------------------------------
    print("\n[SECTION 6] PHASE DIAGRAM 4: DISSIPATIVE DP (CD-dDP & LF-dDP) IN (R_0, T_0)")

    # 6A. CD-dDP exact macroscopicity closure (microscopic m_a) & Pontin single-particle m_a=M Dania improvement
    T_cd_dp_m0_D = HBAR**2 / (2.0 * M0 * KB * (R0_3d_10_D**2))
    T_cd_dp_12_D = HBAR**2 / (2.0 * M_NUC_C * KB * (R0_3d_10_D**2))
    T_cd_dp_m0_P = HBAR**2 / (2.0 * M0 * KB * (R0_3d_10_P**2))
    T_cd_dp_12_P = HBAR**2 / (2.0 * M_NUC_C * KB * (R0_3d_10_P**2))
    print("  6.1 CD-dDP exact macroscopicity closure T_DP^{crit,macro} = hbar^2 / (2 m_a k_B (R0_max)^2):")
    print(f"      m_a = m_0:    Diósi < {T_cd_dp_m0_D:.3e} K | Penrose < {T_cd_dp_m0_P:.3e} K")
    print(f"      m_a = 12 m_0: Diósi < {T_cd_dp_12_D:.3e} K | Penrose < {T_cd_dp_12_P:.3e} K")
    # Check Pontin single-particle (m_a=M) at T = 2.7 K (CMB): Dania vs Pontin vs Vinante
    r_pon_cmb = 10.0 ** optimize.brentq(lambda lr: gamma_CD_DP_pontin_single(10.0**lr, 2.7, M_PON) - G_PON, -15.0, -6.0)
    r_dan_cmb = 10.0 ** optimize.brentq(lambda lr: gamma_CD_DP_pontin_single(10.0**lr, 2.7, M_DAN) - G_DAN_113, -15.0, -6.0)
    r_vin_cmb = 10.0 ** optimize.brentq(lambda lr: gamma_CD_DP_pontin_single(10.0**lr, 2.7, M_VIN) - G_VIN, -15.0, -6.0)
    print(f"      CD-dDP (Pontin m_a=M, T=2.7 K CMB): Pontin R0<{r_pon_cmb:.2e} m, Dania R0<{r_dan_cmb:.2e} m ({r_dan_cmb/r_pon_cmb:.1f}x better), Vinante R0<{r_vin_cmb:.2e} m")
    assert abs(T_cd_dp_m0_D - 1.34e-11) / 1.34e-11 < 0.015
    assert abs(T_cd_dp_12_D - 1.12e-12) / 1.12e-12 < 0.015
    assert r_dan_cmb > 5.0 * r_pon_cmb

    # 6B. LF-dDP exact non-truncated many-body O(beta^2 k^4) CM friction sign-flip audit on 2401.04665!
    # Exact N-body identity: Gamma_CM^exact = (hbar^2 beta / (2M)) * eta_DP^tot - hbar^3 beta^2 G / (64 sqrt(pi) R0^5).
    # In the continuum sphere regime (a_ws << R0 << R): T_CM,flip^cont(R0) = 3 hbar^2 / (128 pi^{3/2} rho k_B R0^5), depending ONLY on mass density rho!
    # In the granular limit (R0 << a_ws): T_CM,flip^gran(R0) = 3 hbar^2 / (16 m_eff k_B R0^2) = (2/3) * T_instab^micro(R0; m_eff)!
    def _T_flip_dp_cont(R0_val, M_s, R_s):
        return (HBAR * G_N * M_s) / (32.0 * np.sqrt(np.pi) * KB * (R0_val**5) * float(eta_DP_sphere_cont(R0_val, M_s, R_s)))

    def _find_R0_cross_dp(M_s, R_s, G_s):
        def res(lr):
            R0 = 10.0**lr
            eta = float(eta_DP_sphere_cont(R0, M_s, R_s))
            T_fl = (HBAR * G_N * M_s) / (32.0 * np.sqrt(np.pi) * KB * (R0**5) * eta)
            T_ld = (HBAR**2 * eta) / (2.0 * M_s * KB * G_s)
            return np.log(T_fl / T_ld)
        return 10.0 ** optimize.brentq(res, -11.0, -5.0, xtol=1e-8)

    rho_dan_95 = M_DAN / ((4.0 / 3.0) * np.pi * (R_DAN_189**3))
    rho_vin = M_VIN / ((4.0 / 3.0) * np.pi * (R_VIN**3))
    C_rho_dan = 3.0 * (HBAR**2) / (128.0 * (np.pi**1.5) * rho_dan_95 * KB)
    C_rho_vin = 3.0 * (HBAR**2) / (128.0 * (np.pi**1.5) * rho_vin * KB)
    R0_cross_dan_95 = _find_R0_cross_dp(M_DAN, R_DAN_189, G_DAN_113)
    R0_cross_dan_2401 = _find_R0_cross_dp(M_DAN, R_DAN_150, G_DAN_80)
    R0_cross_vin = _find_R0_cross_dp(M_VIN, R_VIN, G_VIN)
    # Granular exact T_CM,flip at R0 = 1e-15 m (m_eff=m0) and 1e-12 m (m_eff=m_nuc):
    _, g_ld_15, g_an_15 = Gamma_CM_LF_DP_exact(1e-15, 1.0, M_DAN, R_DAN_189, m_atom=M_NUC_SIO2, include_granular=True)
    T_flip_gran_15 = g_an_15 / g_ld_15
    _, g_ld_12_d, g_an_12_d = Gamma_CM_LF_DP_exact(1e-12, 1.0, M_DAN, R_DAN_189, m_atom=M_NUC_SIO2, include_granular=True)
    T_flip_gran_12_d = g_an_12_d / g_ld_12_d
    _, g_ld_12_v, g_an_12_v = Gamma_CM_LF_DP_exact(1e-12, 1.0, M_VIN, R_VIN, m_atom=M_NUC_NDFEB, include_granular=True)
    T_flip_gran_12_v = g_an_12_v / g_ld_12_v
    # Pure leading-order Vinante mechanical threshold at R0_max = 1.3455e-4 m (note: exact CM friction flips negative below R0=84.8 nm at this T!)
    T_vin_mech_close_10um = HBAR**2 * eta_DP_sphere_cont(R0_3d_10_D, M_VIN, R_VIN) / (2.0 * M_VIN * KB * G_VIN)
    R0_vin_flip_at_16 = 10.0 ** optimize.brentq(lambda lr: np.log(_T_flip_dp_cont(10.0**lr, M_VIN, R_VIN) / T_vin_mech_close_10um), -11.0, -4.0)
    print("  6.2 LF-dDP exact many-body O(beta^2 k^4) CM friction sign-flip audit (omitted in 2401.04665):")
    print(f"      Continuum density law T_CM,flip(R0) = 3 hbar^2 / (128 pi^{3/2} rho k_B R0^5):")
    print(f"        Dania 2024 (95% CL, rho={rho_dan_95:.0f} kg/m^3): flips ABOVE T_lead={T_plat_dan_95:.2e} K for ALL R0 < {R0_cross_dan_95:.3e} m (2401 params: < {R0_cross_dan_2401:.3e} m)!")
    print(f"        Vinante 2020 (rho={rho_vin:.0f} kg/m^3):        flips ABOVE T_lead={T_plat_vin:.2e} K for ALL R0 < {R0_cross_vin:.3e} m!")
    print(f"      Granular limit (exact a=b): T_CM,flip(1e-15 m, m0)={T_flip_gran_15:.3e} K (=2/3 T_instab); (1e-12 m): {T_flip_gran_12_d:.2e} K [Dan] / {T_flip_gran_12_v:.2e} K [Vin]")
    print(f"      Vinante positive-damping closure at R0_max={R0_3d_10_D:.2e} m: T_beta < {T_vin_mech_close_10um:.3e} K (CM friction flips <0 for R0 < {R0_vin_flip_at_16:.2e} m)")
    assert abs(R0_cross_dan_95 - 1.683e-8) / 1.683e-8 < 0.01
    assert abs(R0_cross_dan_2401 - 1.181e-8) / 1.181e-8 < 0.01
    assert abs(R0_cross_vin - 2.011e-8) / 2.011e-8 < 0.01
    assert abs(T_flip_gran_15 - (2.0 / 3.0) * 9.0 * HBAR**2 / (32.0 * M0 * KB * 1e-30)) / T_flip_gran_15 < 1e-3
    assert 8.0e-17 < T_vin_mech_close_10um < 2.0e-16

    # 6C. LF-dDP microscopic thermalization instability (2301.07661 Eq. (44)), Diósi+CMB falsification & universal net bulk-heating floor!
    C_micro_dp = 9.0 * (HBAR**2) / (32.0 * M0 * KB)
    T_diosi_cmb_instab = C_micro_dp / (1e-15**2)
    T_penrose_instab = C_micro_dp / (5e-12**2)
    T_lf_dp_close_m0 = C_micro_dp / (R0_3d_10_D**2)
    T_lf_dp_close_12 = C_micro_dp / (12.0 * (R0_3d_10_D**2))
    R0_floor_cu = (0.4 ** (1.0 / 3.0)) * dp_cu
    R0_floor_moon = (0.4 ** (1.0 / 3.0)) * dp_moon
    # Exact universal net bulk-heating floor INCLUDING -Gamma <H> thermal/ZPE cooling across ALL T_beta > 0:
    def _find_net_dp_floor(PM, m_eff, T_mat):
        def res(lr):
            R0 = 10.0**lr
            r_val = 4.0 * m_eff * KB * T_mat * (R0**2) / (HBAR**2)
            mr = (6.0 + 6.0 * r_val - 4.0 * r_val**2) / (15.0 + 18.0 * r_val)
            return (G_N * HBAR / (4.0 * np.sqrt(np.pi) * (R0**3))) * mr - PM
        return 10.0 ** optimize.brentq(res, -14.0, -10.0, xtol=1e-10)
    R0_floor_cu_zpe_m0 = _find_net_dp_floor(1e-11, M0, 129.0)
    R0_floor_cu_zpe_Cu = _find_net_dp_floor(1e-11, 63.546 * M0, 129.0)
    R0_floor_mn_1200_m0 = _find_net_dp_floor(2.884e-12, M0, 1200.0)
    R0_floor_mn_1200_nuc = _find_net_dp_floor(2.884e-12, 22.0 * M0, 1200.0)
    print("  6.3 LF-dDP microscopic thermalization instability & universal net bulk-heating floor (ALL T_beta > 0):")
    print(f"      Diósi+CMB (1e-15 m, 3 K): T_instab = {T_diosi_cmb_instab:.3e} K -> falsified by {T_diosi_cmb_instab/3.0:.2e}x!")
    print(f"      Penrose (5e-12 m): unstable for ALL T_beta < {T_penrose_instab:.3e} K")
    print(f"      Complete LF-dDP L=10 um cube closure (Diósi): T_beta < {T_lf_dp_close_m0:.3e} K (m_0) | < {T_lf_dp_close_12:.3e} K (12 m_0)")
    print(f"      Universal net-heating floor (ALL T_beta > 0):")
    print(f"        Cu (10 pW/kg):  T=0 -> R0>{R0_floor_cu:.3e} m | T_ZPE=129 K -> {R0_floor_cu_zpe_m0:.3e} m (m0) / {R0_floor_cu_zpe_Cu:.3e} m (63.5 m0)")
    print(f"        Moon (2.88 pW): T=0 -> R0>{R0_floor_moon:.3e} m | T=1200 K    -> {R0_floor_mn_1200_m0:.3e} m (m0) / {R0_floor_mn_1200_nuc:.3e} m (22 m0)")
    assert abs(T_diosi_cmb_instab - 1.364e11) / 1.364e11 < 0.01
    assert abs(T_lf_dp_close_m0 - 7.536e-12) / 7.536e-12 < 0.015
    assert abs(R0_floor_cu - 3.412e-12) / 3.412e-12 < 0.01
    assert abs(R0_floor_cu_zpe_Cu - 3.120e-12) / 3.120e-12 < 0.01
    assert abs(R0_floor_mn_1200_m0 - 5.039e-12) / 5.039e-12 < 0.01
    assert abs(R0_floor_mn_1200_nuc - 2.911e-12) / 2.911e-12 < 0.01

    print("  6.4 Surviving LF-dDP viable window [R0_min, R0_max] (Diósi conv., L=10 um cube, w/ heating floor + micro stab):")
    for T_b in [1e3, 3.0, 1e-3, 1e-6, 1e-9, 1e-11, 7e-12]:
        r_inst = np.sqrt(C_micro_dp / T_b)
        r_lo_lab = max(R0_floor_cu, r_inst)
        r_lo_mn = max(R0_floor_moon, r_inst)
        if r_lo_lab < R0_3d_10_D:
            print(f"      T_beta={T_b:7.1e} K: lab [{r_lo_lab:.2e}, {R0_3d_10_D:.2e}] m ({np.log10(R0_3d_10_D/r_lo_lab):.2f} dec) | +Moon [{r_lo_mn:.2e}, {R0_3d_10_D:.2e}] m")
        else:
            print(f"      T_beta={T_b:7.1e} K: COMPLETELY CLOSED (r_inst={r_inst:.2e} m >= R0_max={R0_3d_10_D:.2e} m)")

    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 84)
    print(f"ALL VERIFICATION ASSERTIONS PASSED CLEANLY in {elapsed:.2f} s!")
    print("=" * 84)


if __name__ == "__main__":
    main()
